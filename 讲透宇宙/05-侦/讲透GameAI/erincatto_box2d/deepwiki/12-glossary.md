<!-- source: DeepWiki mcp.deepwiki.com · repo erincatto/box2d · page 12 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- README.md
- build.zig
- build.zig.zon
- include/box2d/base.h
- include/box2d/box2d.h
- include/box2d/collision.h
- shared/benchmarks.c
- src/body.c
- src/body.h
- src/core.h
- src/distance_joint.c
- src/dynamic_tree.c
- src/joint.c
- src/prismatic_joint.c
- src/revolute_joint.c
- src/solver_set.c
- src/wheel_joint.c

</details>



This glossary defines technical terms, domain-specific jargon, and architectural concepts used throughout the Box2D codebase. It serves as a reference for engineers to map physical concepts to their programmatic implementations.

## Core Simulation Terms

### World
The `b2World` is the primary container for a physics simulation. It manages the lifecycle of bodies, joints, and contacts, and coordinates the multithreaded simulation steps.
*   **Implementation**: Defined as `b2World` in `src/physics_world.h`.
*   **API**: Created via `b2CreateWorld()` [include/box2d/box2d.h:37-37]() and stepped via `b2World_Step()` [include/box2d/box2d.h:51-51]().

### Body
A rigid body representing an object in the simulation. Box2D uses a split architecture for bodies to optimize memory access and multithreading.
*   **b2Body**: Organizational data (names, user data, linked lists of joints/contacts) [src/body.h:69-125]().
*   **b2BodySim**: Simulation data used for integration (mass, inertia, force, damping) [src/body.h:175-209]().
*   **b2BodyState**: Fast-access state for the solver (velocities, delta positions) [src/body.h:153-169]().

### Solver Set
A mechanism to group bodies based on their simulation state to minimize work during a time step.
*   **Awake Set**: Bodies currently being simulated.
*   **Static Set**: Bodies with zero mass that do not move.
*   **Disabled Set**: Bodies removed from simulation.
*   **Sleeping Sets**: Groups of bodies that have come to rest and are stored in separate sets to avoid processing.
*   **Code Pointer**: `b2SolverSet` in `src/solver_set.h`. `b2WakeSolverSet` [src/solver_set.c:35-177]() demonstrates the movement of bodies and contacts between sets.

### Island
A group of bodies that are connected via contacts or joints. Box2D performs "Island based sleep," meaning an entire island sleeps or wakes as a single unit [README.md:31-31]().
*   **Code Pointer**: `b2Island` in `src/island.h`. `b2TrySleepIsland` [src/solver_set.c:181-200]() manages the sleeping process for islands.

Sources: [include/box2d/box2d.h:37-37](), [include/box2d/box2d.h:51-51](), [src/body.h:69-125](), [src/body.h:153-169](), [src/body.h:175-209](), [src/solver_set.c:35-177](), [src/solver_set.c:181-200](), [README.md:31-31]()

## Collision Terms

### Broad-phase
The first stage of collision detection that quickly identifies pairs of shapes that *might* be colliding using Axis-Aligned Bounding Boxes (AABBs).
*   **Implementation**: Uses a `b2DynamicTree` [src/dynamic_tree.c:65-109]().

### Narrow-phase
The second stage of collision detection that performs exact geometric tests between shape pairs (e.g., Circle vs. Polygon) to generate contact points.
*   **Code Pointer**: `src/contact_solver.h`. `b2PrepareContacts_Overflow` [src/contact_solver.c:25-186]() is an example of contact preparation.

### TOI (Time of Impact)
A calculation used in Continuous Collision Detection (CCD) to determine the exact moment two fast-moving objects collide, preventing "tunneling" (passing through each other) [README.md:19-19]().
*   **Code Pointer**: `b2TimeOfImpact` in `include/box2d/collision.h`.

### Shape Proxy
A simplified representation of a shape (point cloud and radius) used by the GJK algorithm for distance and collision queries [include/box2d/collision.h:43-53]().

Sources: [src/dynamic_tree.c:65-109](), [src/contact_solver.c:25-186](), [include/box2d/collision.h:43-53](), [README.md:19-19]()

## Constraint and Solver Terms

### Soft Step
The specific numerical integrator used in Box2D v3. It provides high stability for stacks and joints by treating constraints as having some "softness" or springiness.

### Warm Starting
A technique where the impulses calculated in the previous time step are used as an initial guess for the current step, significantly improving stability and convergence speed. `b2WarmStartContacts_Overflow` [src/contact_solver.c:188-210]() is an example of warm starting for contacts.

### Joint
A constraint that limits the degrees of freedom between two bodies [README.md:32-32]().
*   **Revolute**: A hinge joint.
*   **Prismatic**: A slider joint.
*   **Distance**: Maintains a fixed distance between two points.
*   **Code Pointer**: `b2JointSim` in `src/joint.h`.

Sources: [src/contact_solver.c:188-210](), [README.md:32-32]()

## System and Infrastructure

### SIMD (Single Instruction, Multiple Data)
Hardware acceleration used to perform the same math operation on multiple pieces of data simultaneously. Box2D supports SSE2, AVX2, and NEON [README.md:188-190]().
*   **Configuration**: Defined in `src/core.h` [src/core.h:50-75]().

### Task System
The interface Box2D uses to offload simulation work to worker threads. It is designed to be integrated with engine-level task managers (like enkiTS).
*   **Callbacks**: `b2EnqueueTaskCallback` and `b2FinishTaskCallback` [include/box2d/types.h:27-31]().

Sources: [src/core.h:50-75](), [include/box2d/types.h:27-31](), [README.md:188-190]()

---

## Architectural Mapping: Concepts to Entities

### Data Flow: Simulation Step
The following diagram maps the high-level "Step" concept to the specific internal tasks and data structures.

Title: World Step Execution Flow
```mermaid
graph TD
    subgraph "Public API"
        A["b2World_Step()"]
    end

    subgraph "Internal Tasks (src/solver.c)"
        B["b2IntegrateVelocitiesTask"]
        C["Constraint Solving (Sub-stepping)"]
        D["b2IntegratePositionsTask"]
    end

    subgraph "Data Entities"
        E["b2BodySim (Mass/Force)"]
        F["b2BodyState (Velocity/DeltaPos)"]
        G["b2SolverSet (Awake/Static)"]
    end

    A --> B
    B --> C
    C --> D
    
    B -.->|"Reads/Writes"| F
    B -.->|"Reads"| E
    D -.->|"Writes"| F
    G -.->|"Organizes"| E
```
Sources: [include/box2d/box2d.h:51-51](), [src/contact_solver.c:25-186](), [src/contact_solver.c:188-210](), [src/body.h:153-209]()

### Entity Mapping: Bodies and Shapes
The relationship between organizational handles and simulation-ready data.

Title: Body and Shape Entity Relationships
```mermaid
graph BT
    subgraph "User Space (Handles)"
        ID_B["b2BodyId"]
        ID_S["b2ShapeId"]
    end

    subgraph "Code Entity Space (Internal)"
        B["b2Body (Organizational)"]
        BSim["b2BodySim (Physics)"]
        BState["b2BodyState (Solver)"]
        S["b2Shape"]
    end

    ID_B -->|"Indexes into"| B
    ID_S -->|"Indexes into"| S
    B -->|"Owns"| S
    B -.->|"Maps to localIndex in"| BSim
    B -.->|"Maps to localIndex in"| BState
    BSim -->|"References"| B
```
Sources: [src/body.h:69-125](), [src/body.h:153-169](), [src/body.h:175-209]()

## Domain Jargon Table

| Term | Context | Definition | Code Reference |
| :--- | :--- | :--- | :--- |
| **GJK** | Collision | Gilbert-Johnson-Keerthi algorithm; used for distance between convex shapes. | `b2ShapeDistance` |
| **Hertz** | Constraints | Frequency of a spring/soft constraint; higher means stiffer. | `b2WorldDef.contactHertz` [include/box2d/types.h:95-95]() |
| **Impulse** | Solver | The change in momentum applied by the solver to satisfy constraints. | `motorImpulse`, `linearImpulse` |
| **Bullet** | Body | A dynamic body that performs CCD against all other bodies to prevent tunneling. | `b2_isBullet` [src/body.h:29-29]() |
| **Ghost Vertex** | Shapes | Vertices at the start/end of a chain segment used to prevent "ghost collisions" on internal edges. | `b2ChainSegment.ghost1` [include/box2d/collision.h:188-188]() |
| **Cookie** | Validation | A secret constant used to verify that definition structures were properly initialized. | `B2_SECRET_COOKIE` [src/core.h:122-122]() |

Sources: [include/box2d/types.h:95-95](), [src/body.h:29-29](), [include/box2d/collision.h:188-188](), [src/core.h:122-122]()