<!-- source: DeepWiki mcp.deepwiki.com · repo bulletphysics/bullet3 · page 3 Client-Server Architecture · fetched 2026-11-13 -->

# Client-Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [build3/findOpenGLGlewGlut.lua](build3/findOpenGLGlewGlut.lua)
- [build3/premake4.lua](build3/premake4.lua)
- [examples/ExampleBrowser/CMakeLists.txt](examples/ExampleBrowser/CMakeLists.txt)
- [examples/ExampleBrowser/ExampleEntries.cpp](examples/ExampleBrowser/ExampleEntries.cpp)
- [examples/ExampleBrowser/premake4.lua](examples/ExampleBrowser/premake4.lua)
- [examples/SharedMemory/CMakeLists.txt](examples/SharedMemory/CMakeLists.txt)
- [examples/SharedMemory/PhysicsClient.h](examples/SharedMemory/PhysicsClient.h)
- [examples/SharedMemory/PhysicsClientC_API.cpp](examples/SharedMemory/PhysicsClientC_API.cpp)
- [examples/SharedMemory/PhysicsClientC_API.h](examples/SharedMemory/PhysicsClientC_API.h)
- [examples/SharedMemory/PhysicsClientExample.cpp](examples/SharedMemory/PhysicsClientExample.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.cpp](examples/SharedMemory/PhysicsClientSharedMemory.cpp)
- [examples/SharedMemory/PhysicsClientSharedMemory.h](examples/SharedMemory/PhysicsClientSharedMemory.h)
- [examples/SharedMemory/PhysicsDirect.cpp](examples/SharedMemory/PhysicsDirect.cpp)
- [examples/SharedMemory/PhysicsDirect.h](examples/SharedMemory/PhysicsDirect.h)
- [examples/SharedMemory/PhysicsLoopBack.cpp](examples/SharedMemory/PhysicsLoopBack.cpp)
- [examples/SharedMemory/PhysicsLoopBack.h](examples/SharedMemory/PhysicsLoopBack.h)
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp](examples/SharedMemory/PhysicsServerCommandProcessor.cpp)
- [examples/SharedMemory/PhysicsServerCommandProcessor.h](examples/SharedMemory/PhysicsServerCommandProcessor.h)
- [examples/SharedMemory/PhysicsServerExample.cpp](examples/SharedMemory/PhysicsServerExample.cpp)
- [examples/SharedMemory/SharedMemoryCommands.h](examples/SharedMemory/SharedMemoryCommands.h)
- [examples/SharedMemory/SharedMemoryPublic.h](examples/SharedMemory/SharedMemoryPublic.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h](examples/SharedMemory/b3RobotSimulatorClientAPI_InternalData.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.cpp)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h](examples/SharedMemory/b3RobotSimulatorClientAPI_NoDirect.h)
- [examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp](examples/SharedMemory/b3RobotSimulatorClientAPI_NoGUI.cpp)
- [examples/SharedMemory/premake4.lua](examples/SharedMemory/premake4.lua)
- [examples/SharedMemory/tcp/premake4.lua](examples/SharedMemory/tcp/premake4.lua)
- [examples/SharedMemory/udp/premake4.lua](examples/SharedMemory/udp/premake4.lua)
- [examples/pybullet/examples/video_sync_mp4.py](examples/pybullet/examples/video_sync_mp4.py)
- [examples/pybullet/premake4.lua](examples/pybullet/premake4.lua)
- [examples/pybullet/pybullet.c](examples/pybullet/pybullet.c)
- [test/SharedMemory/CMakeLists.txt](test/SharedMemory/CMakeLists.txt)
- [test/SharedMemory/premake4.lua](test/SharedMemory/premake4.lua)
- [test/SharedMemory/test.c](test/SharedMemory/test.c)

</details>



## Purpose and Scope

This document provides a technical overview of the Bullet Physics client-server architecture. This design enables flexible physics simulation by decoupling the core engine from application code, allowing interaction across different processes, languages (C++ and Python), and network boundaries.

For detailed implementation of the server-side command processing, see [Physics Server](#3.1). For information on the Python interface, see [Python Bindings (pybullet)](#3.2).

## Overview

Separating the physics simulation (Server) from the application logic (Client) provides modularity and allows for diverse deployment scenarios, such as remote high-performance computing for physics or local real-time robotics control.

### System Architecture

The following diagram illustrates how the client APIs interact with the server through various transport layers.

```mermaid
graph TD
    subgraph "Client Layer"
        "pybullet.c"["pybullet.c"]
        "PhysicsClientC_API.cpp"["PhysicsClientC_API.cpp"]
    end

    subgraph "Transport Layer"
        "PhysicsDirect.cpp"["PhysicsDirect.cpp"]
        "PhysicsClientSharedMemory.cpp"["PhysicsClientSharedMemory.cpp"]
        "PhysicsClientUDP_C_API"["PhysicsClientUDP_C_API"]
        "PhysicsClientTCP_C_API"["PhysicsClientTCP_C_API"]
    end

    subgraph "Server Layer"
        "PhysicsServerCommandProcessor"["PhysicsServerCommandProcessor"]
        "b3PluginManager"["b3PluginManager"]
        "btMultiBodyDynamicsWorld"["btMultiBodyDynamicsWorld"]
    end

    "pybullet.c" -->|calls| "PhysicsClientC_API.cpp"
    "PhysicsClientC_API.cpp" -->|selects| "Transport Layer"
    
    "PhysicsDirect.cpp" -->|direct call| "PhysicsServerCommandProcessor"
    "PhysicsClientSharedMemory.cpp" -->|IPC| "PhysicsServerCommandProcessor"
    "PhysicsClientUDP_C_API" -->|Network| "PhysicsServerCommandProcessor"
    
    "PhysicsServerCommandProcessor" -->|manages| "btMultiBodyDynamicsWorld"
    "PhysicsServerCommandProcessor" -->|loads| "b3PluginManager"
```

Sources:
- [examples/pybullet/pybullet.c:3-28]()
- [examples/SharedMemory/PhysicsClientC_API.cpp:1-12]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:129-130]()
- [examples/SharedMemory/b3PluginManager.h:1-10]()

## Connection Methods

Bullet supports several connection protocols, defined by the `EnumSharedMemoryClientCommand` and handled via specialized client implementations.

### Transport Mechanisms

| Method | Implementation Class | Description |
| :--- | :--- | :--- |
| **Direct** | `PhysicsDirect` | Runs server and client in the same process. No serialization overhead. [examples/SharedMemory/PhysicsDirect.cpp:110-118]() |
| **Shared Memory** | `PhysicsClientSharedMemory` | High-speed IPC using a memory buffer. Default key is `12347`. [examples/SharedMemory/PhysicsClientSharedMemory.cpp:235-246]() |
| **UDP/TCP** | `PhysicsClientUDP`/`TCP` | Network-based communication for remote simulation. [examples/SharedMemory/PhysicsClientC_API.h:30-36]() |
| **In-Process** | `SharedMemoryInProcessPhysicsC_API` | Similar to Direct, but mimics the shared memory protocol. [examples/pybullet/pybullet.c:5]() |

### Connection Logic in Code

The association between connection types and code entities is managed primarily in the C API layer:

```mermaid
graph LR
    subgraph "C API Entry Points"
        "b3ConnectPhysicsDirect"["b3ConnectPhysicsDirect()"]
        "b3ConnectSharedMemory"["b3ConnectSharedMemory()"]
        "b3ConnectPhysicsTCP"["b3ConnectPhysicsTCP()"]
    end

    subgraph "Internal Handlers"
        "PhysicsDirect"["PhysicsDirect Class"]
        "PhysicsClientSharedMemory"["PhysicsClientSharedMemory Class"]
        "SharedMemoryBlock"["SharedMemoryBlock Structure"]
    end

    "b3ConnectPhysicsDirect" --> "PhysicsDirect"
    "b3ConnectSharedMemory" --> "PhysicsClientSharedMemory"
    "PhysicsClientSharedMemory" --> "SharedMemoryBlock"
```

Sources:
- [examples/SharedMemory/PhysicsClientC_API.h:25-29]()
- [examples/SharedMemory/PhysicsDirect.cpp:1-10]()
- [examples/SharedMemory/SharedMemoryBlock.h:1-20]()

## Command-Buffer Protocol

Communication relies on a command-response loop. The client submits a `SharedMemoryCommand` and receives a `SharedMemoryStatus`.

### Protocol Flow

1.  **Initialize Command**: The client calls an init function (e.g., `b3LoadUrdfCommandInit`) which populates a `SharedMemoryCommand` structure. [examples/SharedMemory/PhysicsClientC_API.cpp:219-232]()
2.  **Submit Command**: The client sends the command via `b3SubmitClientCommandAndWaitStatus`. [examples/SharedMemory/PhysicsClientC_API.h:50]()
3.  **Server Processing**: `PhysicsServerCommandProcessor` parses the `m_type` and executes logic. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp]()
4.  **Status Return**: The server populates a `SharedMemoryStatus` indicating success or failure (e.g., `CMD_URDF_LOADING_COMPLETED`). [examples/SharedMemory/SharedMemoryPublic.h:137]()

### Core Command Types

| Enum Value | Purpose |
| :--- | :--- |
| `CMD_LOAD_URDF` | Imports a robot from URDF. [examples/SharedMemory/SharedMemoryPublic.h:47]() |
| `CMD_STEP_FORWARD_SIMULATION` | Advances the physics world. [examples/SharedMemory/SharedMemoryPublic.h:64]() |
| `CMD_REQUEST_ACTUAL_STATE` | Queries joint positions/velocities. [examples/SharedMemory/SharedMemoryPublic.h:60]() |
| `CMD_CALCULATE_INVERSE_KINEMATICS` | Solves IK for a given target. [examples/SharedMemory/SharedMemoryPublic.h:72]() |

Sources:
- [examples/SharedMemory/SharedMemoryPublic.h:43-125]()
- [examples/SharedMemory/SharedMemoryCommands.h:1-100]()

## Plugin System

The server can be extended via plugins managed by `b3PluginManager`. This allows for custom collision filters, specialized controllers, or alternative renderers without recompiling the main engine.

*   **Plugin Manager**: Dispatches commands to loaded dynamic libraries. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:61]()
*   **Static Plugins**: Often included for performance, such as `tinyRendererPlugin` or `pdControlPlugin`. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:88-94]()

For details on how the server processes these, see [Physics Server](#3.1).

## Python Integration (pybullet)

The `pybullet` module is a thin wrapper around the `PhysicsClientC_API`. It translates Python calls into the C command structures.

```python
import pybullet as p
# This call eventually triggers b3ConnectPhysicsDirect or b3ConnectSharedMemory
p.connect(p.GUI) 
# This call populates CMD_LOAD_URDF
p.loadURDF("r2d2.urdf") 
```

For a deep dive into the binding layer, see [Python Bindings (pybullet)](#3.2).

Sources:
- [examples/pybullet/pybullet.c:72-94]()
- [examples/SharedMemory/PhysicsClientC_API.h:13-15]()

## Threading and Synchronization

The architecture supports multi-threaded environments through critical sections and thread support interfaces.

*   **Critical Sections**: `b3CriticalSection` is used to protect shared memory access during command submission. [examples/SharedMemory/PhysicsServerExample.cpp:206-209]()
*   **Thread Support**: The server can utilize `btThreadSupportInterface` for parallel task execution. [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:64]()

Sources:
- [examples/SharedMemory/PhysicsServerExample.cpp:146-167]()
- [examples/SharedMemory/PhysicsServerCommandProcessor.cpp:146-192]()

---

