<!-- source: DeepWiki mcp.deepwiki.com · repo dimforge/rapier · page 3 Collision Detection · fetched 2026-11-12 -->

# Collision Detection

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



Collision detection is the subsystem responsible for identifying which colliders in the simulation are intersecting or touching. This page provides an overview of Rapier's two-phase collision detection architecture, which consists of a broad phase for quickly filtering out distant pairs and a narrow phase for computing precise contact geometry.

For information about configuring which colliders can interact, see [Collision Filtering and Interaction Groups](#2.3). For details on how collision results are used to resolve forces, see [Constraints and Dynamics](#4). For controlling the overall physics step that orchestrates collision detection, see [Physics Pipeline Orchestration](#2.4).

## Purpose and Scope

This page covers:

- The two-phase collision detection architecture (broad phase → narrow phase)
- How collision pairs are managed through interaction graphs
- The distinction between contact detection (solid colliders) and intersection testing (sensors)
- Continuous collision detection (CCD) for fast-moving objects
- The query pipeline for raycasts and spatial queries

Detailed implementations and usage are covered in child pages: [Broad Phase and BVH](#3.1), [Narrow Phase and Contact Manifolds](#3.2), [Continuous Collision Detection (CCD)](#3.3), and [Query Pipeline and Scene Queries](#3.4).

---

## Two-Phase Collision Detection Architecture

Rapier uses a classical two-phase approach to collision detection, balancing performance with accuracy:

- **Broad Phase (3.1):** Quickly identifies potentially colliding pairs by maintaining a spatial acceleration structure (BVH) that filters out distant objects that definitely do not overlap.
- **Narrow Phase (3.2):** Performs accurate geometric computations between potential pairs to detect real contacts or overlaps, generating contact manifolds for solid colliders or intersection states for sensors.

Downstream, the results feed into the collision events system and the constraint solver.

### Collision Detection Stack Diagram

```mermaid
graph TB
    subgraph "Input_Data"
        RBS["RigidBodySet"]
        CS["ColliderSet"]
    end
    
    subgraph "Broad_Phase_3.1"
        BPH["BroadPhaseBvh"]
        AABB["AABB Tree (BVH)"]
        BP_EVENTS["BroadPhasePairEvent[]<br/>AddPair / DeletePair"]
    end
    
    subgraph "Narrow_Phase_3.2"
        NP["NarrowPhase"]
        CONTACT_GRAPH["contact_graph<br/>InteractionGraph&lt;ContactPair&gt;"]
        INTERSECT_GRAPH["intersection_graph<br/>InteractionGraph&lt;IntersectionPair&gt;"]
    end
    
    subgraph "CCD_Solver_3.3"
        CCD["CCDSolver"]
        TOI["Time-of-Impact<br/>Predictions"]
    end
    
    subgraph "Query_Pipeline_3.4"
        QP["QueryPipeline"]
        QUERIES["Raycasts<br/>Shape Casts<br/>Point Queries"]
    end
    
    subgraph "Output_Results"
        EVENTS["CollisionEvent[]<br/>ContactPair[]"]
        MANIFOLDS["ContactManifold[]"]
    end
    
    RBS --> BPH
    CS --> BPH
    
    BPH --> AABB
    AABB --> BP_EVENTS
    
    BP_EVENTS --> NP
    CS --> NP
    RBS --> NP
    
    NP --> CONTACT_GRAPH
    NP --> INTERSECT_GRAPH
    
    CONTACT_GRAPH --> EVENTS
    CONTACT_GRAPH --> MANIFOLDS
    INTERSECT_GRAPH --> EVENTS
    
    BPH --> QP
    CS --> QP
    RBS --> QP
    
    RBS --> CCD
    CS --> CCD
    BPH --> CCD
    NP --> CCD
    
    CCD --> TOI
    TOI --> RBS
    
    QP --> QUERIES
```

**Explanation:**  
- The broad phase organizes collider AABBs in a BVH and outputs pair events as colliders move or change.  
- The narrow phase takes these pairs and produces precise contact or intersection data.  
- The CCD solver predicts and handles fast motion to prevent tunneling.  
- The query pipeline allows user-driven raycasts, shape casts, and intersection queries.  
- Contact manifolds and collision events are emitted for use in physics or game logic.

Sources: [src/geometry/narrow_phase.rs:51-74](), [src/geometry/mod.rs:1-130](), [src/dynamics/ccd/ccd_solver.rs:56-80]()

---

## Core Components and Data Structures

### BroadPhaseBvh: Spatial Acceleration and Pair Management

The **`BroadPhaseBvh`** maintains an efficient bounding volume hierarchy (BVH) over all colliders' axis-aligned bounding boxes (AABBs). This spatial structure accelerates overlap queries and quickly identifies pairs of colliders whose AABBs overlap, signaling potential collisions.

When colliders move or their states change, the BVH is incrementally updated using the updated collider AABBs from the `ColliderSet` and associated `RigidBodySet` (for positions).

These updates generate a list of **`BroadPhasePairEvent`** events, indicating newly added or removed potentially overlapping pairs (`AddPair` / `DeletePair`). This event list is consumed by the narrow phase for further processing.

| Component             | Type              | Purpose                                |
|-----------------------|-------------------|--------------------------------------|
| `BroadPhaseBvh`       | Struct            | Spatial acceleration structure (BVH) |
| `BroadPhasePairEvent` | Enum              | Notifications of added/removed pairs |
| `ColliderPair`        | Struct            | Identifies two possibly colliding colliders |

The broad phase does not compute actual contact geometry—it only filters pairs. Strategy and optimization options are detailed in the [Broad Phase and BVH](#3.1) page.

Sources: [src/geometry/mod.rs:4-6](), [src/pipeline/query_pipeline.rs:133-149]()

---

### NarrowPhase: Precise Contact and Intersection Detection

The **`NarrowPhase`** subsystem receives pairs of potential collisions from the broad phase and executes detailed geometric tests to produce precise contact information.

It manages two separate **interaction graphs**:

- The **Contact Graph**, which stores instances of `ContactPair` representing contact data between solid colliders (non-sensors). Each `ContactPair` contains one or more `ContactManifold` objects capturing the contact points, normals, and penetration depths.

- The **Intersection Graph**, which tracks `IntersectionPair` data for sensor colliders, storing a boolean intersection state (whether colliders overlap). No contact forces are generated for sensors.

An internal **query dispatcher** (from the Parry library) selects and runs low-level geometric algorithms specialized per shape pair.

### NarrowPhase Entity Mapping Diagram

```mermaid
graph LR
    subgraph "NarrowPhase"
        NP["NarrowPhase"]
        
        subgraph "Contact_Graph_Solid"
            CG["contact_graph:<br/>InteractionGraph&lt;ContactPair&gt;"]
            CP["ContactPair[]"]
            CM["ContactManifold[]<br/>per ContactPair"]
            CONTACTS["Contact[]<br/>per manifold"]
        end
        
        subgraph "Intersection_Graph_Sensors"
            IG["intersection_graph:<br/>InteractionGraph&lt;IntersectionPair&gt;"]
            IP["IntersectionPair[]"]
            BOOL["intersecting: bool"]
        end
        
        QD["query_dispatcher:<br/>PersistentQueryDispatcher"]
        GI["graph_indices:<br/>Coarena&lt;ColliderGraphIndices&gt;"]
    end
    
    NP --> CG
    NP --> IG
    NP --> QD
    NP --> GI
    
    CG --> CP
    CP --> CM
    CM --> CONTACTS
    
    IG --> IP
    IP --> BOOL
    
    GI -.-> CG
    GI -.-> IG
```

This design supports efficient incremental updates, contact reporting, and event generation.

Sources: [src/geometry/narrow_phase.rs:65-74](), [src/geometry/narrow_phase.rs:112-119]()

---

## Collision Detection Data Flow Overview

The following sequence illustrates the general collision detection workflow integrated in a physics step:

```mermaid
sequenceDiagram
    participant PP as PhysicsPipeline
    participant BP as BroadPhaseBvh
    participant NP as NarrowPhase
    participant CCD as CCDSolver
    participant Events as EventHandler
    
    Note over PP: Physics step begins
    
    PP->>BP: handle_user_changes()
    Note over BP: Update AABBs for moved/modified colliders
    
    PP->>BP: compute_broad_phase_pairs()
    BP->>BP: Update internal BVH structure
    BP-->>PP: BroadPhasePairEvent[] for new/removed pairs
    
    PP->>NP: register_pairs(events)
    Note over NP: Add/remove pairs to contact and intersection graphs
    NP->>Events: Emit CollisionEvent::Started/Stopped
    
    alt CCD Enabled
        PP->>CCD: update_ccd_active_flags()
        Note over CCD: Mark fast-moving bodies that need CCD
        
        PP->>CCD: find_first_impact()
        CCD->>BP: Sweep queries for predicted positions
        CCD-->>PP: TOI (Time of Impact) predictions
        
        PP->>CCD: clamp_motions(impacts)
        Note over CCD: Modify body motions to avoid tunneling
    end
    
    PP->>NP: compute_contacts()
    Note over NP: Generate ContactManifold details
    
    PP->>NP: compute_intersections()
    Note over NP: Compute sensor overlap states
    
    Note over PP: Collision detection results ready for solver and game logic
```

Sources: [src/geometry/narrow_phase.rs:51-60](), [src/dynamics/ccd/ccd_solver.rs:149-159](), [src/dynamics/ccd/ccd_solver.rs:91-114]()

---

## Contact vs Intersection Detection

The narrow phase distinguishes based on collider sensor status:

- **Contact Detection (Non-Sensors):**  
  The narrow phase computes detailed contact manifolds when neither collider is a sensor. These manifolds contain contact points, normals, penetration depths, and are recorded in the contact graph (`ContactPair`).

- **Intersection Testing (Sensors):**  
  When at least one collider is flagged as a sensor, the narrow phase performs simpler overlap tests to track only whether colliders intersect, without generating physical contact forces. These states are stored in the intersection graph (`IntersectionPair`).

This separation allows efficient processing and correct event generation depending on collider roles.

Sources: [src/geometry/narrow_phase.rs:179-183](), [src/geometry/contact_pair.rs:56-72]()

---

## Collision Events

Rapier emits `CollisionEvent` notifications whenever collider overlap state changes:

| Event                   | Trigger                                   | Purpose                                |
|-------------------------|-------------------------------------------|---------------------------------------|
| `CollisionEvent::Started` | Two colliders begin touching              | Notify game logic of new contacts     |
| `CollisionEvent::Stopped` | Two colliders cease touching              | Notify game logic contacts lost       |

Events only fire if at least one collider has **collision events enabled** (`ActiveEvents::COLLISION_EVENTS`). Event flags provide additional info on sensor involvement and removal.

Sources: [src/geometry/mod.rs:119-148](), [src/geometry/mod.rs:80-92]()

---

## Contact Manifolds and Contact Data Structures

The narrow phase represents contacts between pairs of colliders with a hierarchy of data:

- **`ContactPair`:** Represents contacts between two colliders; contains multiple manifolds if complex geometry requires.
- **`ContactManifold`:** Represents a cohesive set of contacts sharing a common normal.
- **`Contact`:** Contains individual contact point info: location, penetration depth, impulse accumulators.

Typical fields:
- Contact normal in world space.
- Contact points array.
- Warmstarting impulses for solver efficiency.

These contact manifolds feed directly into the constraint solver.

Sources: [src/geometry/contact_pair.rs:150-162](), [src/geometry/mod.rs:63-66]()

---

## Continuous Collision Detection (CCD)

Discrete collision detection can miss collisions for fast-moving objects—this is called "tunneling." Rapier's **`CCDSolver`** addresses this by:

1. **Activation:** Marking bodies as CCD active based on velocity thresholds (`update_ccd_active_flags`).
2. **Impact Prediction:** Sweeping shapes through space and querying the broad phase for earliest time of impact (`find_first_impact`).
3. **Motion Clamping:** Adjusting body motion to stop at or before the predicted impact time (`clamp_motions`).

CCD is opt-in for each rigid body via builder settings.

This improves robustness for bullets, fast projectiles, or small objects moving quickly.

For algorithmic details, see the [Continuous Collision Detection (CCD)](#3.3) child page.

Sources: [src/dynamics/ccd/ccd_solver.rs:56-77](), [src/dynamics/ccd/ccd_solver.rs:119-145]()

---

## Query Pipeline and Scene Queries

Beyond the built-in collision detection, Rapier provides the **`QueryPipeline`** to perform user-driven spatial queries at arbitrary times on the colliders and rigid bodies:

- **Ray Casting:** `cast_ray()` to find the closest hit collider intersected by a ray.
- **Shape Casting:** `cast_shape()` to sweep a shape through space detecting collisions.
- **Point Projection:** Find the closest point on colliders to a query point.
- **Intersection Tests:** Find colliders overlapping a given AABB or shape.

The query pipeline internally reuses the broad phase BVH for efficient lookups, applying filtering rules through `QueryFilter`.

This is useful for gameplay queries like line-of-sight, picking, AI sensing, or custom collision tests.

Usage and detailed API are documented in the [Query Pipeline and Scene Queries](#3.4) page.

Sources: [src/pipeline/query_pipeline.rs:12-55](), [src/pipeline/query_pipeline.rs:179-195]()

---

## Code Entity Reference for Collision Detection

| Entity                    | Defined In                        | Purpose/Role                                           |
|---------------------------|---------------------------------|--------------------------------------------------------|
| `BroadPhaseBvh`           | `src/geometry/mod.rs:4-6`        | The broad phase BVH spatial acceleration structure      |
| `BroadPhasePairEvent`     | `src/geometry/mod.rs:7`           | Event enum for pairs added/removed                       |
| `ColliderPair`            | `src/geometry/mod.rs:7`           | Struct identifying two colliders                         |
| `NarrowPhase`             | `src/geometry/narrow_phase.rs:65`| Core narrow phase system                                 |
| `ContactPair`             | `src/geometry/contact_pair.rs:56`| Contact data between two colliders                       |
| `ContactManifold`          | `src/geometry/mod.rs:63-66`       | Group of contact points sharing a normal                 |
| `IntersectionPair`        | `src/geometry/contact_pair.rs:111`| Intersection overlap state for sensors                   |
| `CollisionEvent`          | `src/geometry/mod.rs:125-148`     | Collision start/stop notifications                        |
| `CCDSolver`               | `src/dynamics/ccd/ccd_solver.rs:56`| Continuous collision detection subsystem                  |
| `QueryPipeline`           | `src/pipeline/query_pipeline.rs:44`| Scene queries API (raycasts, shape casts, intersections) |

This mapping links high-level collision detection components with their core code entities.

Sources: [src/geometry/narrow_phase.rs:65-74](), [src/geometry/mod.rs:1-130](), [src/pipeline/query_pipeline.rs:44-55](), [src/geometry/contact_pair.rs:1-166](), [src/dynamics/ccd/ccd_solver.rs:56-80]()

---

# Further Reading

For detailed design and usage of each collision detection subsystem, see the following child pages:

- **[Broad Phase and BVH](#3.1)** — Implementation of `BroadPhaseBvh`, AABB maintenance, pair event production, BVH optimization strategies.

- **[Narrow Phase and Contact Manifolds](#3.2)** — Management of narrow phase graphs (`contact_graph`, `intersection_graph`), detailed contact and intersection data, pair registration, and narrow phase queries.

- **[Continuous Collision Detection (CCD)](#3.3)** — Handling tunneling via CCD, sweeps, caching, and configuration options.

- **[Query Pipeline and Scene Queries](#3.4)** — User-facing API for ray casts, shape casts, projections, intersection tests, and filters.

---

This architecture allows Rapier to efficiently compute and report collision states while supporting robust physics simulation and interactive scene queries.

# End of Section 3: Collision Detection

---

