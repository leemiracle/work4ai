<!-- source: DeepWiki mcp.deepwiki.com · repo gazebosim/gz-sim · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [doc/architecture_design.md](doc/architecture_design.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



This page introduces `gz-sim`, describes its purpose, documents the repository structure and major capabilities, and directs readers to the detailed subsections of this wiki. For step-by-step installation and first-run instructions see [Getting Started](#1.1). For a full explanation of the Entity-Component-System design pattern see [Core Concepts](#1.2). For a detailed map of all subsystems and how they connect see [Architecture Overview](#1.3).

---

## What is gz-sim

`gz-sim` (package name `gz-sim`, library `libgz-sim`) is an open-source robotics simulator derived from Gazebo Classic. It is the simulation runtime component of the [Gazebo project](https://gazebosim.org).

The simulator is structured around three design goals:

1. **Separation of concerns** — simulation physics, sensor rendering, GUI, and user logic are all independent plugins. None of them are compiled into the core library.
2. **Entity-Component-System (ECS)** — all simulation state lives in the `EntityComponentManager` (ECM). Systems read and write components; they never hold persistent simulation state themselves.
3. **Transport-first interoperability** — the server process and the GUI process communicate exclusively through `gz-transport`, which means either can run on a separate machine.

Sources: [README.md:1-20](), [README.md:165-167]()

---

## Key Capabilities

| Capability | Underlying library | Entry point in gz-sim |
|---|---|---|
| Rigid-body physics | `gz-physics` | `src/systems/physics/` |
| 3D rendering (OGRE2) | `gz-rendering` | `src/rendering/` |
| Sensor simulation | `gz-sensors` | `src/systems/sensors/` |
| Message passing / services | `gz-transport` | Used throughout |
| SDF world description | `sdformat` | `src/SdfEntityCreator.cc` |
| GUI framework (Qt6) | `gz-gui` | `src/gui/` |
| Fuel model assets | `gz-fuel_tools` | `src/systems/` |
| Python bindings | `pybind11` | `python/` |
| Log record / playback | `gz-transport log` | `src/systems/log_record/` |
| Distributed simulation | internal | `src/network/` |

Sources: [README.md:43-77](), [README.md:128-153](), [.github/ci/packages.apt:1-49]()

---

## Process Architecture

gz-sim runs as two separate OS processes that communicate via `gz-transport`. The **server process** owns the simulation loop and all physics. The **GUI process** renders the 3D viewport and provides user interaction. Either process can be omitted; the server can run headless, and the GUI can connect to an already-running server.

**Diagram: Top-level process split and key class mapping**

```mermaid
graph TD
    ["gz sim CLI"] -->|"-s flag"| [SP]
    ["gz sim CLI"] -->|"-g flag"| [GP]

    subgraph SP ["Server Process"]
        [Server] --> [ServerConfig]
        [Server] --> [SimRunner]
        [SimRunner] --> [SystemMgr]
        [SimRunner] --> [ECM]
        [SimRunner] --> [EventMgr]
        [SimRunner] --> [LevelMgr]
        [SimRunner] --> [SdfCreator]
        [SdfCreator] -->|"populates"| [ECM]
        [SystemMgr] -->|"runs systems against"| [ECM]
    end

    subgraph GP ["GUI Process"]
        [GuiApp] --> [GuiRunner]
        [GuiRunner] --> [GuiECM]
        [GuiRunner] --> [GuiPlugins]
    end

    [SimRunner] <-->|"gz-transport\n/world/W/state\n/world/W/control"| [GuiRunner]

    style [Server] stroke-dasharray: 5 5
    style [SimRunner] stroke-dasharray: 5 5
    style [ECM] stroke-dasharray: 5 5
```

Sources: [README.md:83-115](), [doc/architecture_design.md:1-41](), [README.md:128-153](), [include/gz/sim/Server.hh:45-50]()

---

## Entity-Component-System Pattern

Every object in a simulation world — a world itself, a model, a link, a joint, a sensor, a light — is represented as an integer **Entity**. Data associated with that entity is stored in typed **Components** (e.g., `AngularVelocity`, `Imu`, `JointForceCmd`). **Systems** are plugins that iterate over entities with specific component combinations to advance simulation state.

This design is covered in full in [Core Concepts](#1.2).

**Diagram: ECS class relationships in the codebase**

```mermaid
graph LR
    subgraph ECMInternals ["gz::sim::EntityComponentManager"]
        [EntityGraph]
        [ComponentStorage]
    end

    subgraph SystemInterfaces ["System plugin interfaces"]
        [ISystemConfigure]
        [ISystemPreUpdate]
        [ISystemUpdate]
        [ISystemPostUpdate]
    end

    subgraph BuiltinSystems ["Selected built-in systems"]
        [PhysicsSystem]
        [SensorsSystem]
        [UserCmds]
    end

    [PhysicsSystem] -->|"implements"| [ISystemUpdate]
    [PhysicsSystem] -->|"implements"| [ISystemPreUpdate]
    [SensorsSystem] -->|"implements"| [ISystemPostUpdate]
    [UserCmds] -->|"implements"| [ISystemPreUpdate]

    [PhysicsSystem] -->|"writes"| [ComponentStorage]
    [UserCmds] -->|"modifies"| [EntityGraph]
```

Sources: [tutorials/migrating_ardupilot_plugin.md:100-230](), [README.md:140-143](), [include/gz/sim/System.hh:100-200]()

---

## Simulation Update Loop

Each simulation step follows a fixed sequence managed by the `SimulationRunner`. Systems are sorted by declared priority within each phase.

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant LM as "LevelManager"
    participant SM as "SystemManager"
    participant ECM as "EntityComponentManager"

    SR->>LM: "UpdateLevelsState()"
    SR->>SM: "PreUpdate(UpdateInfo, ecm)"
    Note over SM: "ISystemPreUpdate systems run"
    SR->>SM: "Update(UpdateInfo, ecm)"
    Note over SM: "ISystemUpdate systems run (Physics)"
    SR->>ECM: "ClearNewlyCreatedEntities()"
    SR->>ECM: "ProcessRemoveEntityRequests()"
    SR->>SM: "PostUpdate(UpdateInfo, const ecm)"
    Note over SM: "ISystemPostUpdate systems run (Sensors)"
```

Sources: [doc/architecture_design.md:6-101](), [tutorials/migrating_ardupilot_plugin.md:144-163](), [tutorials/levels.md:65-76]()

---

## Repository Structure

```
gz-sim/
├── include/gz/sim/          # Public C++ headers
│   └── detail/              # Private template implementations
├── src/                     # Core library source
│   ├── gui/                 # GUI application and GUI plugins
│   └── systems/             # Simulation system plugins
│       ├── physics/
│       ├── sensors/
│       ├── scene_broadcaster/
│       └── user_commands/
├── python/                  # pybind11 Python bindings
├── examples/
│   ├── plugin/              # Example system plugins
│   ├── standalone/          # Programs using gz-sim as a library
│   └── worlds/              # Example SDF world files
├── test/
│   ├── integration/
│   ├── performance/
│   ├── plugins/
│   └── regression/
├── tutorials/               # Markdown tutorials
├── CMakeLists.txt
├── Changelog.md
└── Migration.md
```

Sources: [README.md:128-153]()

---

## Versioning

gz-sim follows [Semantic Versioning](https://semver.org/). The Gazebo project releases sets of compatible libraries under distribution codenames.

| gz-sim version | Distribution | Qt version | Key dependency versions |
|---|---|---|---|
| 10.x | Jetty | Qt 6 | gz-physics 9, gz-sensors 10, gz-rendering 10, sdformat 16 |
| 9.x | Ionic | Qt 5 | gz-physics 8, gz-sensors 9, gz-rendering 9, sdformat 15 |

Sources: [README.md:165-167](), [docker/Dockerfile.nightly:14-26](), [.github/ci/packages.apt:37-48]()

---

## Navigating This Wiki

| Topic | Wiki section |
|---|---|
| Installation, CLI usage, first simulation | [Getting Started](#1.1) |
| Entities, components, systems, ECM | [Core Concepts](#1.2) |
| Server, SimulationRunner, transport layout | [Architecture Overview](#1.3) |
| CMake options, dependencies | [Build System and Configuration](#2) |
| `Server`, `SimulationRunner`, SDF loading | [Server and SimulationRunner](#3.1) |
| `EntityComponentManager` API | [Entity-Component Manager](#3.2) |
| Update loop phases, system priority | [Simulation Loop and Systems](#3.3) |
| Physics engine integration | [Physics Integration](#4.1) |
| Rendering pipeline, `RenderUtil` | [Rendering Architecture](#5.1) |
| Sensor systems | [Sensors System](#5.2) |
| Log recording and playback | [Logging and Playback](#6) |
| Built-in system plugins reference | [System Plugins](#7) |
| GUI framework, `GuiRunner` | [GUI Framework](#8) |
| Migration from Gazebo classic | [Migration Guide](#10.1) |

Sources: [README.md:21-42](), [tutorials.md.in:7-120]()

---

