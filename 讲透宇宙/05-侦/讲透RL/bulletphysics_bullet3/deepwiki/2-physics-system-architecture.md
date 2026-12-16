<!-- source: DeepWiki mcp.deepwiki.com · repo bulletphysics/bullet3 · page 2 Physics System Architecture · fetched 2026-11-13 -->

# Physics System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/BulletCollision/CollisionDispatch/btCollisionObject.cpp](src/BulletCollision/CollisionDispatch/btCollisionObject.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h](src/BulletCollision/CollisionDispatch/btCollisionObject.h)
- [src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h](src/BulletCollision/CollisionDispatch/btCollisionObjectWrapper.h)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.h](src/BulletCollision/CollisionDispatch/btCollisionWorld.h)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.cpp)
- [src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h](src/BulletCollision/CollisionDispatch/btCompoundCollisionAlgorithm.h)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h)
- [src/BulletCollision/CollisionShapes/btCompoundShape.cpp](src/BulletCollision/CollisionShapes/btCompoundShape.cpp)
- [src/BulletCollision/CollisionShapes/btCompoundShape.h](src/BulletCollision/CollisionShapes/btCompoundShape.h)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h)
- [src/BulletDynamics/ConstraintSolver/btConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h](src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp)
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h](src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h)
- [src/BulletDynamics/ConstraintSolver/btSolverBody.h](src/BulletDynamics/ConstraintSolver/btSolverBody.h)
- [src/BulletDynamics/ConstraintSolver/btSolverConstraint.h](src/BulletDynamics/ConstraintSolver/btSolverConstraint.h)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btDynamicsWorld.h](src/BulletDynamics/Dynamics/btDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp](src/BulletDynamics/Dynamics/btRigidBody.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.h](src/BulletDynamics/Dynamics/btRigidBody.h)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h)
- [src/LinearMath/btAabbUtil2.h](src/LinearMath/btAabbUtil2.h)
- [src/LinearMath/btMatrix3x3.h](src/LinearMath/btMatrix3x3.h)
- [src/LinearMath/btQuadWord.h](src/LinearMath/btQuadWord.h)
- [src/LinearMath/btQuaternion.h](src/LinearMath/btQuaternion.h)
- [src/LinearMath/btTransform.h](src/LinearMath/btTransform.h)
- [src/LinearMath/btTransformUtil.h](src/LinearMath/btTransformUtil.h)
- [src/LinearMath/btVector3.h](src/LinearMath/btVector3.h)
- [src/btBulletDynamicsCommon.h](src/btBulletDynamicsCommon.h)

</details>



This page describes the overall architecture of the Bullet Physics engine, explaining how the core systems interact to provide physics simulation capabilities. It covers the fundamental components and processing pipeline for rigid body dynamics.

## Overview

Bullet Physics is designed as a modular system with several key components working together to simulate physics. The engine follows a discrete time-stepping approach where each simulation step is broken down into distinct phases: collision detection, constraint solving, and integration of motion.

```mermaid
graph TD
    subgraph "Physics System Core Architecture"
        direction TB
        
        Math["LinearMath Library\n(btVector3, btMatrix3x3)"] --> Collision
        Collision["BulletCollision\n(btCollisionWorld)"] --> Dynamics
        Dynamics["BulletDynamics\n(btDiscreteDynamicsWorld)"] --> World
        World["Simulation World"] --> Step["stepSimulation()"]
        
        subgraph "Simulation Step (internalSingleStepSimulation)"
            direction TB
            Step --> ApplyForces["applyGravity()"]
            ApplyForces --> PredictMotion["predictUnconstraintMotion()"]
            PredictMotion --> DetectCollisions["performDiscreteCollisionDetection()"]
            DetectCollisions --> SolveConstraints["solveConstraints()"]
            SolveConstraints --> IntegrateTransforms["integrateTransforms()"]
        end
    end
```

Sources:
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:452-497]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h:37-39]()
- [src/LinearMath/btVector3.h:80-82]()

## Core Components

The physics system is built around several key components that work together to provide rigid body dynamics simulation:

| Component | Description | Main Class |
|-----------|-------------|------------|
| **Collision Detection** | Identifies colliding objects and generates contact manifolds. | `btCollisionWorld` [src/BulletCollision/CollisionDispatch/btCollisionWorld.h:85-86]() |
| **Rigid Body Dynamics** | Handles physical properties (mass, inertia) and motion. | `btRigidBody` [src/BulletDynamics/Dynamics/btRigidBody.h:59-60]() |
| **Constraint Solver** | Resolves contacts and joints using Sequential Impulse (LCP). | `btSequentialImpulseConstraintSolver` [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h:50-51]() |
| **Dynamics World** | Manages the simulation loop, gravity, and island management. | `btDiscreteDynamicsWorld` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h:37-38]() |
| **Simulation Island Manager** | Groups connected objects for efficient, potentially parallel solving. | `btSimulationIslandManager` [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h:26-27]() |

## Physics Simulation Pipeline

The physics simulation follows a well-defined pipeline for each time step within `btDiscreteDynamicsWorld::stepSimulation` [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:382-450]().

### 1. Collision Detection System
For details, see [Collision Detection Pipeline](#2.1).

Bullet uses a multi-phase collision detection system to efficiently find contacts. `btCollisionWorld` maintains a collection of `btCollisionObject` [src/BulletCollision/CollisionDispatch/btCollisionObject.h:50-51](), each with a `btCollisionShape`.

1.  **Broadphase**: Quickly identifies potentially colliding pairs (e.g., using `btDbvtBroadphase`).
2.  **Narrowphase**: Uses algorithms like GJK/EPA to generate `btPersistentManifold` [src/BulletCollision/NarrowPhaseCollision/btPersistentManifold.h:43-44]() containing contact points.

### 2. Constraint Solver System
For details, see [Constraint Solver System](#2.2).

The constraint solver resolves contacts and joints. The default implementation is `btSequentialImpulseConstraintSolver`, which implements a Projected Gauss-Seidel method. It iterates over `btSolverConstraint` [src/BulletDynamics/ConstraintSolver/btSolverConstraint.h:32-33]() structures created from manifolds and joints.

```mermaid
graph TB
    subgraph "Constraint Solver Entity Mapping"
        direction TB
        SI["btSequentialImpulseConstraintSolver"] -- "manages" --> Pool["btSolverBody pool"]
        SI -- "solves" --> Rows["btSolverConstraint rows"]
        
        Rows --- Manifold["btPersistentManifold\n(Contact Data)"]
        Rows --- Joint["btTypedConstraint\n(Joint Data)"]
        
        SI -- "uses" --> SIMD["gResolveSingleConstraintRowGeneric_sse2"]
    end
```

Sources:
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:150-160]()
- [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.h:56-60]()

### 3. Rigid Body System

The `btRigidBody` class [src/BulletDynamics/Dynamics/btRigidBody.h:59-60]() is the primary entity for dynamic objects. It inherits from `btCollisionObject` and adds dynamics properties:

*   **Mass and Inertia**: Managed via `m_inverseMass` and `m_invInertiaLocal` [src/BulletDynamics/Dynamics/btRigidBody.h:64-69]().
*   **Velocity**: Linear and angular velocities [src/BulletDynamics/Dynamics/btRigidBody.h:62-63]().
*   **MotionState**: `btMotionState` [src/LinearMath/btMotionState.h:23-24]() allows the engine to synchronize world transforms with the host application's rendering or logic nodes.

## Advanced Dynamics Modules

Bullet supports more complex physical simulations beyond simple rigid bodies:

*   **Soft Body Physics**: For details, see [Soft Body Physics](#2.3). Simulates deformable meshes (cloth, rope) using `btSoftBody` and `btSoftRigidDynamicsWorld`.
*   **Reduced Deformable Bodies**: For details, see [Reduced Deformable Bodies](#2.4). High-performance soft body simulation using modal analysis (`btReducedDeformableBody`).
*   **Multi-Body Dynamics**: For details, see [Multi-Body Dynamics](#2.5). Uses Featherstone's algorithm for articulated link structures via `btMultiBody` [src/BulletDynamics/Featherstone/btMultiBody.h:100-110]().

## Simulation Island System

For performance, Bullet groups connected objects into simulation islands using `btSimulationIslandManager` [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp:123-130](). This allows:
*   **Parallelism**: Independent islands can be solved on different threads.
*   **Sleeping**: Inactive islands (where all bodies are below the `m_linearSleepingThreshold` [src/BulletDynamics/Dynamics/btRigidBody.h:82]()) are skipped to save CPU cycles.

Sources:
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp:273-280]()
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:709-754]()

## Performance and SIMD

Bullet utilizes SIMD (SSE, NEON) extensively, particularly in the LinearMath library and the constraint solver.
*   **btVector3**: Uses 16-byte alignment to support SIMD vectors [src/LinearMath/btVector3.h:80-82]().
*   **Solver SIMD**: The Sequential Impulse solver provides optimized SSE2 and SSE4 paths for solving constraint rows [src/BulletDynamics/ConstraintSolver/btSequentialImpulseConstraintSolver.cpp:150-160]().

Sources:
- [src/LinearMath/btVector3.h:97-101]()
- [src/BulletDynamics/ConstraintSolver/btContactSolverInfo.h:30-35]()

---

