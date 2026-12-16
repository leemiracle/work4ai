<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 6 Continuous Collision Detection · fetched 2026-11-12 -->

# Continuous Collision Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- samples/sample_continuous.cpp
- samples/sample_shapes.cpp
- src/distance.c
- src/solver.c

</details>



Continuous Collision Detection (CCD) in Box2D is a mechanism designed to prevent fast-moving objects from "tunneling" (passing through) other objects between simulation steps. This is achieved by calculating the exact time of impact (TOI) during a body's trajectory.

## The Tunneling Problem

In discrete simulation, objects move in jumps. If an object is moving fast enough or an obstacle is thin enough, the object may be on one side of the obstacle at time $t$ and on the other side at $t + \Delta t$ without ever overlapping.

```mermaid
sequenceDiagram
    title "Discrete vs Continuous Collision"
    participant "Fast Object" as obj
    participant "Thin Obstacle" as wall
    
    Note over obj,wall: Discrete Step: Frame 1 (Before)
    Note over obj,wall: Discrete Step: Frame 2 (After)
    Note over obj,wall: Result: Tunneling (No Collision)
    
    rect rgb(240, 240, 240)
    Note over obj,wall: CCD Step: Calculate Sweep
    obj->>wall: Intersection at TOI 0.5
    Note over obj,wall: Result: Collision detected at wall surface
    end
```

Sources:
- [include/box2d/types.h:119-121]()
- [src/solver.c:385-502]()

## Core Mechanisms

Box2D v3 employs several strategies to handle continuous motion effectively while maintaining performance.

### 1. Speculative Collision
While traditional CCD performs sub-stepping, Box2D also utilizes speculative collision in the solver. By increasing the AABB of moving bodies, the engine can create contact constraints for objects that *might* collide, allowing the solver to push them apart before tunneling occurs.

### 2. Time of Impact (TOI) Solver
The TOI solver computes the fraction of the time step $[0, 1]$ at which two shapes first touch. This is handled by `b2TimeOfImpact` using a combination of the GJK algorithm and a root-finding method (Secant or Newton's method).

```mermaid
flowchart LR
    subgraph "TOI Logic Space"
        A["b2Sweep"] --> B["b2ShapeDistance"]
        B --> C["b2SeparatingFunction"]
        C --> D["Root Finder"]
        D --> E["b2TOIOutput"]
    end

    subgraph "Code Entity Space"
        direction TB
        F["b2TimeOfImpact()"]
        G["b2Distance()"]
        H["b2SimplexCache"]
        
        F -.-> G
        G -.-> H
    end
```

Sources:
- [src/distance.c:660-700]()
- [src/distance.c:833-850]()
- [include/box2d/collision.h:373-394]()

### 3. Bullet Bodies
By default, dynamic bodies only perform CCD against static geometry to save performance. Marking a body as a "bullet" via `b2BodyDef.isBullet` enables CCD against other dynamic and kinematic bodies.

```c
typedef struct b2BodyDef
{
    // ...
    /// Is this a fast moving body that should be prevented from tunneling through
    /// other moving bodies? 
    bool isBullet;
    // ...
} b2BodyDef;
```

Sources:
- [include/box2d/types.h:230-234]()
- [src/solver.c:622-644]()
- [samples/sample_continuous.cpp:89]()

## Fast Rotation Handling
Fast rotation can cause tunneling even if linear velocity is low. Box2D accounts for angular velocity by including it in the `b2Sweep` structure, which tracks both linear centers (`c1`, `c2`) and rotations (`q1`, `q2`) across a time step. The `b2BodyDef::allowFastRotation` flag can be set to disable angular speed capping for specific bodies, allowing them to spin faster without being clamped, which is useful for shapes like circles that don't exhibit tunneling due to rotation. [samples/sample_continuous.cpp:92]()

```mermaid
classDiagram
    class b2Sweep {
        +b2Vec2 localCenter
        +b2Vec2 c1, c2
        +b2Rot q1, q2
    }
    class b2TOIInput {
        +b2ShapeProxy proxyA
        +b2ShapeProxy proxyB
        +b2Sweep sweepA
        +b2Sweep sweepB
        +float tMax
    }
    b2Sweep --* b2TOIInput
```

Sources:
- [include/box2d/collision.h:358-371]()
- [src/distance.c:14-30]()
- [src/solver.c:148-153]()

## Ghost Bump Avoidance (Chain Shapes)
When a body slides along a `b2ChainShape`, it may hit the internal junctions between segments—a phenomenon known as "ghost bumps." Box2D addresses this using `b2ChainSegment`, which stores "ghost vertices" (`ghost1`, `ghost2`) to inform the collision algorithm about adjacent segments, ensuring the contact normal is consistent across transitions.

```c
typedef struct b2ChainSegment
{
	/// The tail ghost vertex
	b2Vec2 ghost1;
	/// The line segment
	b2Segment segment;
	/// The head ghost vertex
	b2Vec2 ghost2;
    // ...
} b2ChainSegment;
```

Sources:
- [include/box2d/collision.h:184-198]()
- [src/solver.c:279-301]()
- [samples/sample_shapes.cpp:113-118]()

## Implementation Data Flow

The CCD process is triggered during the `b2World_Step` after the discrete solver has finished.

1.  **Identification**: The solver identifies "fast" bodies where the movement exceeds a threshold (typically half the shape's extent).
2.  **Broad Phase Query**: A swept AABB is used to find potential obstacles in the `b2DynamicTree`.
3.  **TOI Calculation**: `b2TimeOfImpact` determines the first hit.
4.  **Sub-stepping/Clamping**: The body is moved to the TOI, and the remaining time step may be discarded or solved to prevent further tunneling.

```mermaid
flowchart TD
    Start["b2World_Step()"] --> Integrate["Integrate Velocities (b2IntegrateVelocitiesTask)"]
    Integrate --> IntegratePositions["Integrate Positions (b2IntegratePositionsTask)"]
    IntegratePositions --> FastCheck{"Is Body Fast or Bullet?"}
    FastCheck -- "Yes" --> SweptAABB["Compute b2AABB for Sweep"]
    SweptAABB --> TreeQuery["b2DynamicTree_Query (b2ContinuousQueryCallback)"]
    TreeQuery --> TOI["b2TimeOfImpact()"]
    TOI --> Hit{"Hit Detected?"}
    Hit -- "Yes" --> Advance["Advance Body to TOI"]
    Hit -- "No" --> Finalize["Finalize Transform"]
    Advance --> Finalize
```

Sources:
- [src/solver.c:66-111]()
- [src/solver.c:114-162]()
- [src/solver.c:385-537]()
- [src/dynamic_tree.c:164-240]()
- [src/solver.c:183-225]()

## Configuration Summary

| Property | Structure | Description |
| :--- | :--- | :--- |
| `enableContinuous` | `b2WorldDef` | Global toggle for the CCD sub-system. |
| `isBullet` | `b2BodyDef` | Enables CCD against other dynamic bodies. |
| `maximumLinearSpeed` | `b2WorldDef` | Caps velocity to prevent extreme sweeps that stall the TOI solver. |
| `allowFastRotation` | `b2BodyDef` | Allows a body to exceed the maximum angular speed without capping, useful for shapes like circles that don't tunnel due to rotation. |

Sources:
- [include/box2d/types.h:107-123]()
- [include/box2d/types.h:230-234]()
- [include/box2d/types.h:235-237]()

---

