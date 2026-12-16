<!-- source: DeepWiki mcp.deepwiki.com · repo bulletphysics/bullet3 · page 1 Bullet Physics Overview · fetched 2026-11-13 -->

# Bullet Physics Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMakeLists.txt](CMakeLists.txt)
- [README.md](README.md)
- [VERSION](VERSION)
- [build3/Android/jni/Android.mk](build3/Android/jni/Android.mk)
- [build3/Android/jni/Application.mk](build3/Android/jni/Application.mk)
- [examples/CMakeLists.txt](examples/CMakeLists.txt)
- [examples/ExtendedTutorials/InclinedPlane.h](examples/ExtendedTutorials/InclinedPlane.h)
- [examples/ExtendedTutorials/MultiPendulum.h](examples/ExtendedTutorials/MultiPendulum.h)
- [examples/ExtendedTutorials/NewtonsCradle.h](examples/ExtendedTutorials/NewtonsCradle.h)
- [examples/ExtendedTutorials/NewtonsRopeCradle.h](examples/ExtendedTutorials/NewtonsRopeCradle.h)
- [examples/pybullet/CMakeLists.txt](examples/pybullet/CMakeLists.txt)
- [examples/pybullet/examples/loadingBench.py](examples/pybullet/examples/loadingBench.py)
- [setup.py](setup.py)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.cpp](src/BulletCollision/CollisionDispatch/btCollisionObject.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionObject.h](src/BulletCollision/CollisionDispatch/btCollisionObject.h)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.h](src/BulletCollision/CollisionDispatch/btCollisionWorld.h)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.cpp)
- [src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h](src/BulletCollision/CollisionDispatch/btSimulationIslandManager.h)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.cpp)
- [src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h](src/BulletCollision/NarrowPhaseCollision/btRaycastCallback.h)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btDynamicsWorld.h](src/BulletDynamics/Dynamics/btDynamicsWorld.h)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp](src/BulletDynamics/Dynamics/btRigidBody.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.h](src/BulletDynamics/Dynamics/btRigidBody.h)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.cpp)
- [src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h](src/BulletDynamics/Dynamics/btSimpleDynamicsWorld.h)
- [src/LinearMath/btAabbUtil2.h](src/LinearMath/btAabbUtil2.h)
- [src/LinearMath/btScalar.h](src/LinearMath/btScalar.h)
- [src/LinearMath/btSerializer.h](src/LinearMath/btSerializer.h)

</details>



Bullet Physics is a professional open-source physics engine providing 3D collision detection, rigid body dynamics, soft body simulation, and multi-body dynamics for games, visual effects, robotics, and machine learning. This overview introduces the core architecture, repository structure, and the interaction between major components.

## Purpose and Scope

This document provides a high-level explanation of the Bullet Physics library architecture and its primary simulation pipeline. It serves as the entry point for technical users to understand the system's modular design and the relationships between its core libraries.

For implementation details, building instructions, and directory structures, refer to:
- [Getting Started](#1.1) — Installation, build environments (CMake, vcpkg, pip), and precision/threading configuration.
- [Repository Layout and Data Assets](#1.2) — Detailed breakdown of `src/`, `examples/`, `Extras/`, and the model asset library.

## Key Features

- **Robust Collision Detection**: Support for primitive shapes, convex hulls, and concave triangle meshes [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:54-65]().
- **Articulated Dynamics**: Featherstone-based multi-body system for robotics [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:108-109]().
- **Deformable Physics**: Soft body and cloth simulation [src/BulletSoftBody/CMakeLists.txt:1-10]().
- **Flexible API**: Native C++ API and a feature-rich Python interface (`pybullet`) [examples/pybullet/pybullet.c:1-50]().
- **Cross-Platform Support**: Tested on Windows, Linux, macOS, iOS, and Android [README.md:37-40]().

## High-Level Architecture

Bullet is organized into a layered hierarchy where higher-level dynamics libraries build upon foundational mathematical and collision detection modules.

```mermaid
graph TB
    subgraph "Foundation Layer"
        LinearMath["LinearMath<br/>(btVector3, btTransform, btScalar)"]
    end

    subgraph "Collision Layer"
        BulletCollision["BulletCollision<br/>(Broadphase, Narrowphase, GJK/EPA)"]
    end

    subgraph "Dynamics Layer"
        BulletDynamics["BulletDynamics<br/>(btRigidBody, btTypedConstraint)"]
        BulletSoftBody["BulletSoftBody<br/>(Deformables, Cloth)"]
        BulletInverseDynamics["BulletInverseDynamics<br/>(Articulated Body Algorithms)"]
    end

    subgraph "Application Layer"
        PyBullet["pybullet<br/>(Python Bindings)"]
        ExampleBrowser["Example Browser<br/>(OpenGL Visualization)"]
    end

    LinearMath --> BulletCollision
    BulletCollision --> BulletDynamics
    BulletDynamics --> BulletSoftBody
    BulletDynamics --> BulletInverseDynamics
    BulletDynamics & BulletSoftBody --> PyBullet
    BulletDynamics --> ExampleBrowser
```

Sources:
- [src/btLinearMathAll.cpp:1-10](src/btLinearMathAll.cpp)
- [src/btBulletCollisionAll.cpp:1-10](src/btBulletCollisionAll.cpp)
- [src/btBulletDynamicsAll.cpp:1-10](src/btBulletDynamicsAll.cpp)
- [setup.py:112-114](setup.py)

## Core Library Components

### LinearMath
The foundational library providing SIMD-enabled math primitives and memory utilities. It defines `btScalar`, which can be toggled between `float` and `double` precision via the `BT_USE_DOUBLE_PRECISION` macro [src/LinearMath/btScalar.h:35-42](). It also includes the `btSerializer` for binary state persistence [src/LinearMath/btSerializer.h:65-66]().

### BulletCollision
Manages the collision pipeline. It uses `btCollisionObject` to represent entities in a `btCollisionWorld` [src/BulletCollision/CollisionDispatch/btCollisionObject.h:50-51](). It handles broadphase acceleration structures and narrowphase algorithms like GJK [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:21-29]().

### BulletDynamics
Extends collision objects into `btRigidBody` entities that respond to forces and constraints [src/BulletDynamics/Dynamics/btRigidBody.h:59-60](). It utilizes a `btConstraintSolver` (typically `btSequentialImpulseConstraintSolver`) to resolve contacts and joints [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:29-30]().

## Physics Simulation Pipeline

The `btDiscreteDynamicsWorld` coordinates the simulation step, moving from collision detection to constraint resolution and finally integration.

```mermaid
flowchart TD
    subgraph "Simulation Step (stepSimulation)"
        Predict["Predict Unconstrained Motion<br/>(Apply Gravity/Forces)"]
        Broadphase["Broadphase Collision<br/>(Update AABBs, Find Pairs)"]
        Narrowphase["Narrowphase Collision<br/>(Generate Contact Points)"]
        Islands["Island Management<br/>(Group Connected Bodies)"]
        Solve["Constraint Solver<br/>(Sequential Impulse/MLCP)"]
        Integrate["Integrate Transforms<br/>(Update Positions/Velocities)"]
    end

    Predict --> Broadphase
    Broadphase --> Narrowphase
    Narrowphase --> Islands
    Islands --> Solve
    Solve --> Integrate
```

Sources:
- [src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp:191-210](src/BulletDynamics/Dynamics/btDiscreteDynamicsWorld.cpp)
- [src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp:124-151](src/BulletCollision/CollisionDispatch/btCollisionWorld.cpp)
- [src/BulletDynamics/Dynamics/btRigidBody.cpp:100-103](src/BulletDynamics/Dynamics/btRigidBody.cpp)

## Client-Server Architecture

A defining feature of Bullet (specifically via `pybullet`) is its client-server model. This decouples the physics simulation logic from the user interface or scripting language, allowing the engine to run in a separate process or even on a remote machine.

```mermaid
graph LR
    subgraph "Client Space (Python/C++)"
        ClientAPI["b3RobotSimulatorClientAPI"]
        C_API["PhysicsClientC_API"]
    end

    subgraph "Transport Layer"
        Direct["Direct (In-Process)"]
        SharedMem["Shared Memory"]
        Network["UDP/TCP"]
    end

    subgraph "Server Space (C++)"
        CmdProc["PhysicsServerCommandProcessor"]
        DynWorld["btDiscreteDynamicsWorld"]
    end

    ClientAPI --> C_API
    C_API --> Direct & SharedMem & Network
    Direct & SharedMem & Network --> CmdProc
    CmdProc --> DynWorld
```

Sources:
- [examples/SharedMemory/PhysicsClientC_API.cpp:1-50](examples/SharedMemory/PhysicsClientC_API.cpp)
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:1-50](examples/SharedMemory/PhysicsServerCommandProcessor.cpp)
- [setup.py:127-142](setup.py)

## Licensing and Use Cases

Bullet is released under the **zlib license**, a permissive open-source license that allows for commercial use without requiring the source code of the application to be public [README.md:56-59]().

### Primary Use Cases:
- **Robotics**: Using `btMultiBody` and URDF importers for robot arm and gripper simulation [README.md:13-14]().
- **Machine Learning**: Integration with OpenAI Gym via `pybullet_envs` for reinforcement learning [README.md:18-22]().
- **Games/VR**: Real-time rigid body interaction with support for VR controllers (OpenVR) [CMakeLists.txt:31]().

## Next Steps

To begin working with the library, please see:
- [Getting Started](#1.1) to set up your build environment.
- [Repository Layout and Data Assets](#1.2) to understand where to find example code and 3D models.

Sources:
- [README.md:4-7](README.md)
- [src/LinearMath/btScalar.h:1-13](src/LinearMath/btScalar.h)
- [VERSION:1](VERSION)

---

