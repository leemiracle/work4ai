# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.dockerignore](.dockerignore)
- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/docker-nightly.yml](.github/workflows/docker-nightly.yml)
- [README.md](README.md)
- [docker/Dockerfile.base](docker/Dockerfile.base)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [docker/README.md](docker/README.md)
- [docker/build.bash](docker/build.bash)
- [docker/run.bash](docker/run.bash)
- [docker/scripts/entrypoint.sh](docker/scripts/entrypoint.sh)
- [docker/scripts/install_common_deps.sh](docker/scripts/install_common_deps.sh)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [src/cmd/CMakeLists.txt](src/cmd/CMakeLists.txt)
- [src/cmd/ModelCommandAPI.cc](src/cmd/ModelCommandAPI.cc)
- [src/cmd/ModelCommandAPI.hh](src/cmd/ModelCommandAPI.hh)
- [src/cmd/ModelCommandAPI_TEST.cc](src/cmd/ModelCommandAPI_TEST.cc)
- [src/cmd/cmdmodel.rb.in](src/cmd/cmdmodel.rb.in)
- [src/cmd/cmdsim.rb.in](src/cmd/cmdsim.rb.in)
- [src/cmd/gui_main.cc](src/cmd/gui_main.cc)
- [src/cmd/gz.cc](src/cmd/gz.cc)
- [src/cmd/gz.hh](src/cmd/gz.hh)
- [src/cmd/gz_TEST.cc](src/cmd/gz_TEST.cc)
- [src/cmd/sim_main.cc](src/cmd/sim_main.cc)
- [test/benchmark/README.md](test/benchmark/README.md)
- [test/integration/hydrodynamics.cc](test/integration/hydrodynamics.cc)
- [tutorials/install.md](tutorials/install.md)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)
- [tutorials/model_command.md](tutorials/model_command.md)

</details>



This page guides users through installation options, basic usage of the `gz sim` CLI, and running a first simulation world. `gz-sim` is an open-source robotics simulator providing high-fidelity physics, rendering, and sensor models through a plugin-based architecture.

---

## Version Information

Gazebo Sim uses Semantic Versioning and is released as part of a Gazebo Distribution (e.g., Garden, Harmonic, Ionic).

| Attribute | Value |
|---|---|
| Package name | `gz-sim` |
| Repository | `gazebosim/gz-sim` |
| Language | C++17 |
| Build System | CMake (primary), Bazel (experimental) |

Sources: [README.md:1-21](), [README.md:165-167](), [CMakeLists.txt:1-50]()

---

## Installation

### Binary Install

Binary packages are distributed for Ubuntu (via OSRF repositories), macOS (Homebrew), and Windows (Conda).

#### Ubuntu
Users can install stable releases using the following pattern:
```bash
sudo apt-get install libgz-sim<#>-dev
```
Replace `<#>` with the major version number (e.g., `libgz-sim9-dev`).

#### Windows
On Windows, `gz sim` (running both server and GUI in one command) is not yet supported. Users must run the server and GUI in separate terminals:
1. **Terminal 1 (Server):** `gz sim -s <world_file>`
2. **Terminal 2 (GUI):** `gz sim -g`

Sources: [README.md:79-82](), [README.md:111-116](), [.github/ci/packages.apt:1-52]()

---

### Source Install

Source installation is required for contributors or users needing the latest features from the `main` branch.

#### Dependencies
The project depends on the Gazebo library suite. Core dependencies include:
* `gz-cmake`, `gz-common`, `gz-math`, `gz-transport`, `gz-msgs`, `gz-physics`, `gz-sensors`, `gz-rendering`, `gz-gui`, `gz-fuel_tools`, and `sdformat`.

#### Build Process
The standard CMake workflow is used. Note that the GUI can be disabled using `-DENABLE_GUI=OFF` for headless environments.

```bash
mkdir build && cd build
cmake .. -DCMAKE_BUILD_TYPE=RelWithDebInfo
make -j$(nproc)
```

Sources: [README.md:127-153](), [.github/workflows/ci.yml:34-35](), [docker/Dockerfile.nightly:12-28](), [src/cmd/CMakeLists.txt:24-28]()

---

## CLI Overview

The `gz sim` command is the primary entry point. It is backed by `src/cmd/sim_main.cc`, which parses arguments into a `SimOptions` struct and orchestrates the launch of the `gz::sim::Server` and/or the GUI process.

**CLI invocation to Code Entity mapping:**

```mermaid
flowchart TD
    subgraph "CLI_Space"
        cmd["gz sim [file.sdf]"]
    end

    subgraph "Code_Entity_Space"
        sim_main["src/cmd/sim_main.cc"]
        SimOptions["struct SimOptions"]
        ServerConfig["gz::sim::ServerConfig"]
        Server["gz::sim::Server"]
        launchProcess["launchProcess()"]
        GUI_EXE["gz-sim-gui-client"]
    end

    cmd --> sim_main
    sim_main --> SimOptions
    SimOptions --> ServerConfig
    ServerConfig --> Server
    SimOptions -- "if launchGui" --> launchProcess
    launchProcess --> GUI_EXE
```
Sources: [src/cmd/sim_main.cc:43-133](), [src/cmd/sim_main.cc:138-186](), [src/cmd/sim_main.cc:229-270]()

**Common CLI Options:**

| Flag | `SimOptions` Member | Description |
|---|---|---|
| `-s` | `launchServer` | Run only the server (headless). |
| `-g` | `launchGui` | Run only the GUI client. |
| `-r` | `runOnStart` | Run simulation immediately on start. |
| `-v` | `verbosity` | Set console verbosity (0-4). |
| `--iterations` | `iterations` | Number of iterations to execute. |
| `--physics-engine` | `physicsEngine` | Path to a specific physics engine plugin. |
| `--levels` | `levels` | Enable the level system for large-scale worlds. |

Sources: [src/cmd/sim_main.cc:43-133](), [src/cmd/sim_main.cc:229-300]()

---

## Running Your First Simulation

### Launching a World
Run a simulation by providing an SDF file. Gazebo Sim ships with example worlds in `examples/worlds`.

```bash
gz sim shapes.sdf
```

### Server-GUI Architecture
Gazebo Sim uses a client-server architecture. The server (`gz-sim-server`) handles physics and logic, while the GUI (`gz-sim-gui-client`) handles rendering. They communicate via `gz-transport` topics and services.

```mermaid
sequenceDiagram
    participant CLI as "gz sim CLI (sim_main.cc)"
    participant Srv as "gz::sim::Server"
    participant GUI as "gz-sim-gui-client (gui_main.cc)"
    
    CLI->>Srv: Initialize with ServerConfig
    CLI->>GUI: Fork/Exec via launchProcess()
    Note over Srv,GUI: Communication via gz-transport
    Srv->>GUI: Broadcast Scene State (/world/<name>/state)
    GUI->>Srv: Send UserCommands (e.g., /world/<name>/create)
```
Sources: [src/cmd/sim_main.cc:138-186](), [src/cmd/CMakeLists.txt:30-77](), [README.md:17-19](), [src/cmd/gui_main.cc:1-50]()

---

## Repository Folder Structure

The repository separates public headers, internal implementation, and plugins.

| Directory | Content Description |
|---|---|
| `include/gz/sim` | Public C++ headers (e.g., `Server.hh`, `System.hh`). |
| `src` | Core implementation files. |
| `src/systems` | Built-in system plugins (Physics, Sensors, etc.). |
| `src/gui` | GUI framework and QML/C++ plugins. |
| `examples/worlds` | Sample SDF files for testing and learning. |
| `examples/standalone` | Examples using `gz-sim` as a library (e.g., `keyboard`, `joystick`). |

Sources: [README.md:127-153](), [src/cmd/CMakeLists.txt:1-22](), [examples/standalone/keyboard/CMakeLists.txt:1-22]()

---

## Troubleshooting Mixed Installs

A common issue occurs when mixing Debian-installed Gazebo with source-built versions. This can break command-line tool discovery because the YAML configuration files for `gz-tools` cannot be located.

**Workaround:**
Define `GZ_CONFIG_PATH` to point to the `share/gz` directories of all installation prefixes.

```bash
export GZ_CONFIG_PATH=/usr/local/share/gz:$HOME/ws/install/share/gz
```

Sources: [README.md:97-110]()

---

## Next Steps

| Topic | Description |
|---|---|
| **Core Concepts** | Learn about the Entity-Component-System (ECS) architecture. |
| **System Plugins** | Implement `ISystemPreUpdate` and `ISystemPostUpdate` to control logic. |
| **Migration** | Guide for moving from Gazebo Classic (e.g., `ModelPlugin` to `System`). |

Sources: [tutorials/migrating_ardupilot_plugin.md:102-114](), [README.md:127-153]()

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Migration.md](Migration.md)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)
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



This page explains the fundamental architecture and concepts of Gazebo Sim. Understanding these concepts is essential for effectively working with Gazebo Sim, whether you're using it as an end-user or extending it as a developer.

## Entity-Component-System (ECS) Architecture

Gazebo Sim is built on the Entity-Component-System (ECS) architectural pattern, which provides a flexible and efficient way to represent and simulate complex physical systems.

### What is ECS?

In an ECS architecture:

- **Entities** are lightweight identifiers or containers (represented as `Entity`, which is a `uint64_t`).
- **Components** contain data/state but no behavior (derived from `BaseComponent`).
- **Systems** implement behavior that operates on entities with specific component sets (derived from `System`).

This separation of data (components) from behavior (systems) allows for cache-friendly data layouts and better flexibility through composition rather than inheritance.

### ECS Structure in Gazebo Sim

The `EntityComponentManager` (ECM) is the central authority for managing the simulation state. It maintains the `EntityGraph` and provides query methods to systems.

```mermaid
classDiagram
    class Entity {
        <<uint64_t ID>>
    }
    
    class BaseComponent {
        <<interface>>
        +TypeId() ComponentTypeId
        +Clone() BaseComponent*
        +Serialize(ostream)
        +Deserialize(istream)
    }
    
    class Component~T~ {
        +Data() T
        +SetData(value T) bool
    }
    
    class System {
        <<interface>>
    }
    
    class ISystemConfigure {
        +Configure(Entity, sdf::Element, EntityComponentManager, EventManager)
    }
    
    class ISystemPreUpdate {
        +PreUpdate(UpdateInfo, EntityComponentManager)
    }
    
    class ISystemUpdate {
        +Update(UpdateInfo, EntityComponentManager)
    }
    
    class ISystemPostUpdate {
        +PostUpdate(UpdateInfo, EntityComponentManager)
    }
    
    class EntityComponentManager {
        -EntityGraph entities
        +CreateEntity() Entity
        +CreateComponent~T~(Entity, Component) Component*
        +Component~T~(Entity) Component*
        +Each~T~(function) void
        +SetState(SerializedState)
    }
    
    BaseComponent <|-- Component~T~
    System <|-- ISystemConfigure
    System <|-- ISystemPreUpdate
    System <|-- ISystemUpdate
    System <|-- ISystemPostUpdate
    EntityComponentManager o-- Entity : manages
    EntityComponentManager o-- BaseComponent : stores
```

Sources: [src/EntityComponentManager.cc:148-163](), [src/Component_TEST.cc:185-225](), [src/EntityComponentManager.cc:51-92]()

### Examples of Entities and Components

The simulation world is represented as a collection of entities. The ECM organizes these into an `EntityGraph` based on parenting.

| Entity Type | Example Components |
|-------------|-------------------|
| World | `components::World`, `components::Name` |
| Model | `components::Model`, `components::Name`, `components::Pose` |
| Link | `components::Link`, `components::Name`, `components::Inertial` |
| Joint | `components::Joint`, `components::ParentLinkName`, `components::ChildLinkName` |
| Sensor | `components::Sensor`, `components::Name`, `components::Pose` |

Sources: [src/EntityComponentManager.cc:35-46](), [src/EntityComponentManager_TEST.cc:27-36](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:57-86]()

## System Plugins and Simulation Lifecycle

Systems implement the behavior of the simulation and operate on entities by querying their components via the ECM.

### System Interfaces

Systems hook into the simulation loop by implementing specific interfaces. The `SimulationRunner` calls these in a deterministic order.

| Interface | Phase | Description |
|-----------|-------|-------------|
| `ISystemConfigure` | Initialization | Called once when the system is loaded. Used to parse SDF. |
| `ISystemPreUpdate` | Pre-Physics | Called before physics. Used for applying control inputs/forces. |
| `ISystemUpdate` | Physics | Main simulation operations. Physics engines typically run here. |
| `ISystemPostUpdate` | Post-Physics | Read-only access to state. Used for sensors and broadcasting. |

```mermaid
flowchart TD
    subgraph "SimulationRunner Loop"
        direction LR
        Start["Start Iteration"]
        Pre["PreUpdate Phase"]
        Upd["Update Phase"]
        Post["PostUpdate Phase"]
        End["End Iteration"]
        
        Start --> Pre
        Pre --> Upd
        Upd --> Post
        Post --> End
    end
    
    subgraph "Code Entities"
        ISysPre["ISystemPreUpdate::PreUpdate()"]
        ISysUpd["ISystemUpdate::Update()"]
        ISysPost["ISystemPostUpdate::PostUpdate()"]
    end
    
    Pre -.-> ISysPre
    Upd -.-> ISysUpd
    Post -.-> ISysPost
```

Sources: [tutorials/migrating_ardupilot_plugin.md:108-163](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:104-185]()

## EntityComponentManager (ECM) State Management

The ECM tracks the state of all entities and components. It manages the lifecycle of entities (creation/removal) and monitors component changes.

### Change Tracking
The ECM maintains sets of modified components to optimize state synchronization:
- `newlyCreatedEntities`: Entities created in the current step. [src/EntityComponentManager.cc:163-163]()
- `toRemoveEntities`: Entities queued for deletion. [src/EntityComponentManager.cc:166-166]()
- `periodicChangedComponents`: Components updated every step. [src/EntityComponentManager.cc:153-154]()
- `oneTimeChangedComponents`: Components updated once (e.g., configuration changes). [src/EntityComponentManager.cc:159-160]()

### State Serialization
The simulation state can be serialized into messages for logging, playback, or network broadcasting.
- **Scene Broadcasting**: The `SceneBroadcaster` system captures ECM changes and provides them via transport services like `StateService`. [src/systems/scene_broadcaster/SceneBroadcaster.cc:124-127]()
- **Entity Removal**: The ECM handles deferred removal of entities via `ProcessRemoveEntityRequests`. [src/EntityComponentManager_TEST.cc:98-101]()

Sources: [src/EntityComponentManager.cc:143-170](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:133-140](), [src/EntityComponentManager_TEST.cc:92-122]()

## Simulation Execution Flow

The sequence below illustrates how the simulation infrastructure coordinates between the ECM and Systems.

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant ECM as "EntityComponentManager"
    participant Phys as "Physics System"
    participant Broadcaster as "SceneBroadcaster"
    
    SR->>ECM: ProcessRemoveEntityRequests()
    SR->>SR: Execute PreUpdate() on Systems
    SR->>Phys: Update(info, ECM)
    Note over Phys, ECM: Physics engine steps and updates Poses
    SR->>SR: Execute Update() on Systems
    SR->>Broadcaster: PostUpdate(info, ECM)
    Broadcaster->>ECM: Query Changed Components
    Broadcaster->>SR: Publish /world/state
    SR->>ECM: SetAllComponentsUnchanged()
```

Sources: [src/EntityComponentManager_TEST.cc:92-122](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:133-149](), [src/EntityComponentManager.cc:112-117]()

## Component Factory

The `components::Factory` is a singleton that manages the registration of component types. This allows the simulation to instantiate components by their `ComponentTypeId` at runtime, which is critical for loading SDF files and deserializing network messages.

- **Registration**: Performed via the `GZ_SIM_REGISTER_COMPONENT` macro, which is now mandatory. [Migration.md:113-117](), [src/Component_TEST.cc:48-48]()
- **Instantiation**: The factory can create new component instances using `New(typeId)`. [src/ComponentFactory_TEST.cc:62-87]()
- **Runtime Metadata**: The factory maintains mappings between `ComponentTypeId` and string names. [src/ComponentFactory_TEST.cc:47-59]()

Sources: [src/ComponentFactory_TEST.cc:42-59](), [src/ComponentFactory_TEST.cc:62-109](), [Migration.md:113-117]()

---

# Page: Architecture Overview

# Architecture Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [doc/architecture_design.md](doc/architecture_design.md)
- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Server.cc](src/Server.cc)
- [src/ServerConfig.cc](src/ServerConfig.cc)
- [src/ServerPrivate.cc](src/ServerPrivate.cc)
- [src/ServerPrivate.hh](src/ServerPrivate.hh)
- [src/Server_TEST.cc](src/Server_TEST.cc)
- [src/SimulationRunner.cc](src/SimulationRunner.cc)
- [src/SimulationRunner.hh](src/SimulationRunner.hh)
- [src/SimulationRunner_TEST.cc](src/SimulationRunner_TEST.cc)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



## Purpose and Scope

This document provides a detailed technical overview of the Gazebo Sim architecture, explaining how major components are organized and interact at runtime. It bridges high-level architectural concepts to concrete code entities (classes, files, and interfaces) within the codebase.

**Related pages:**
- For the Entity-Component-System pattern details, see [Core Concepts](1.2)
- For building and dependencies, see [Build System and Configuration](2)
- For the server execution model, see [Server Architecture](3)
- For plugin development, see [System Plugins](7)

---

## System Layers

Gazebo Sim follows a layered architecture with clear separation of concerns:

```mermaid
graph TB
    subgraph "User Interface Layer"
        CLI["Command Line Interface<br/>gz sim executable"]
        API["C++ API<br/>Server class"]
    end
    
    subgraph "Core Simulation Engine"
        Server["Server<br/>Orchestrates SimulationRunners"]
        ServerPrivate["ServerPrivate<br/>Internal implementation"]
        SimRunner["SimulationRunner<br/>Per-world execution loop"]
        ECM["EntityComponentManager<br/>ECS data store"]
        SysMgr["SystemManager<br/>System lifecycle"]
        SysLoader["SystemLoader<br/>Plugin loading"]
    end
    
    subgraph "Extension Points"
        ISystem["ISystemConfigure<br/>ISystemPreUpdate<br/>ISystemUpdate<br/>ISystemPostUpdate"]
        Plugins["System Plugins<br/>Physics, Sensors, UserCommands, etc."]
    end
    
    subgraph "Infrastructure"
        EventMgr["EventManager<br/>Event bus"]
        Transport["gz-transport<br/>Pub/Sub messaging"]
        LevelMgr["LevelManager<br/>Spatial optimization"]
    end
    
    CLI --> Server
    API --> Server
    Server --> ServerPrivate
    ServerPrivate --> SimRunner
    SimRunner --> ECM
    SimRunner --> SysMgr
    SimRunner --> EventMgr
    SysMgr --> SysLoader
    SysLoader --> Plugins
    Plugins --> ISystem
    Plugins --> ECM
    SimRunner --> LevelMgr
    SimRunner --> Transport
```

**Sources:** [src/CMakeLists.txt:1-248](), [src/Server.cc:43-141](), [src/SimulationRunner.hh:76-327](), [src/ServerPrivate.hh:63-185]()

---

## Core Components

### Server and ServerPrivate

The `Server` class ([src/Server.cc:43-141]()) is the main entry point for running simulations. It provides a public API while delegating implementation details to `ServerPrivate` ([src/ServerPrivate.hh:63-185]()).

**Key responsibilities:**

| Component | File | Responsibilities |
|-----------|------|------------------|
| `Server` | [src/Server.cc]() | Public API, lifecycle control (`Run()`, `SetPaused()`), plugin management via `AddSystem()` |
| `ServerPrivate` | [src/ServerPrivate.cc:95-230]() | SDF loading, asset downloading, signal handling, transport setup, simulation runner management |

```mermaid
graph LR
    User["User Code"] --> Server["Server"]
    Server --> ServerPrivate["ServerPrivate"]
    ServerPrivate --> SimRunner1["SimulationRunner<br/>World 1"]
    ServerPrivate --> SimRunner2["SimulationRunner<br/>World 2"]
    ServerPrivate --> SystemLoader["SystemLoader"]
    ServerPrivate --> FuelClient["fuel_tools::FuelClient"]
    ServerPrivate --> TransportNode["transport::Node"]
    
    SimRunner1 --> ECM1["EntityComponentManager"]
    SimRunner2 --> ECM2["EntityComponentManager"]
```

The `Server` constructor ([src/Server.cc:43-141]()) performs:
1. Initializes Python interpreter if pybind11 is available ([src/Server.cc:46-62]())
2. Configures `fuel_tools::FuelClient` for asset downloads ([src/Server.cc:66-70]())
3. Loads SDF via `ServerPrivate::LoadSdfRootHelper()` ([src/ServerPrivate.cc:576-742]())
4. Creates one `SimulationRunner` per world via `ServerPrivate::CreateSimulationRunners()` ([src/ServerPrivate.cc:324-348]())
5. Sets up transport services via `ServerPrivate::SetupTransport()` ([src/ServerPrivate.cc:351-433]())
6. Downloads assets asynchronously via `ServerPrivate::DownloadAssets()` ([src/ServerPrivate.cc:744-867]())

**Sources:** [src/Server.cc:43-141](), [src/ServerPrivate.cc:95-230](), [src/ServerPrivate.hh:63-185]()

---

### SimulationRunner

Each world gets its own `SimulationRunner` instance ([src/SimulationRunner.cc:147-319]()), which implements the core simulation loop.

```mermaid
graph TB
    SimRunner["SimulationRunner"]
    
    SimRunner --> ECM["EntityComponentManager<br/>Entity/component storage"]
    SimRunner --> SystemMgr["SystemManager<br/>Manages system plugins"]
    SimRunner --> EventMgr["EventManager<br/>Event bus"]
    SimRunner --> LevelMgr["LevelManager<br/>Level loading/unloading"]
    SimRunner --> NetworkMgr["NetworkManager<br/>Distributed simulation"]
    SimRunner --> TransportNode["transport::Node<br/>World control services"]
    
    SystemMgr --> PreUpdateSys["PreUpdate Systems<br/>priority-ordered map"]
    SystemMgr --> UpdateSys["Update Systems<br/>priority-ordered map"]
    SystemMgr --> PostUpdateSys["PostUpdate Systems<br/>parallel execution"]
```

**Key data members:**

| Member | Type | Purpose |
|--------|------|---------|
| `entityCompMgr` | `EntityComponentManager` | Central ECS data store ([src/SimulationRunner.hh:191]()) |
| `systemMgr` | `std::unique_ptr<SystemManager>` | Manages system plugin lifecycle ([src/SimulationRunner.hh:58]()) |
| `eventMgr` | `EventManager` | Publishes/subscribes to simulation events ([src/SimulationRunner.hh:50]()) |
| `levelMgr` | `std::unique_ptr<LevelManager>` | Handles level-based entity loading ([src/SimulationRunner.hh:57]()) |
| `currentInfo` | `UpdateInfo` | Current simulation time, iteration count ([src/SimulationRunner.hh:112]()) |
| `stepSize` | `std::chrono::steady_clock::duration` | Physics step size ([src/SimulationRunner.cc:178-180]()) |
| `updatePeriod` | `std::chrono::steady_clock::duration` | Real-time update period ([src/SimulationRunner.cc:210-216]()) |

The runner maintains several worker threads for parallel PostUpdate execution if configured via `parallelPostUpdates` ([src/SimulationRunner.cc:232-237]()).

**Sources:** [src/SimulationRunner.cc:147-319](), [src/SimulationRunner.hh:17-327]()

---

### EntityComponentManager (ECS Core)

The `EntityComponentManager` ([src/EntityComponentManager.cc:75]()) implements the Entity-Component-System pattern, which is the foundation of Gazebo Sim's data model.

```mermaid
graph TB
    ECM["EntityComponentManager"]
    
    subgraph "Entity Management"
        EntityGraph["entities<br/>math::graph::DirectedGraph"]
        EntityCount["entityCount<br/>uint64_t counter"]
        NewEntities["newlyCreatedEntities<br/>unordered_set"]
        RemoveEntities["toRemoveEntities<br/>unordered_set"]
    end
    
    subgraph "Component Storage"
        ComponentStorage["componentStorage<br/>map: Entity → vector<BaseComponent>"]
        ComponentTypeIndex["componentTypeIndex<br/>map: Entity → map: TypeId → index"]
        RemovedComponents["removedComponents<br/>map: Entity → set<TypeId>"]
    end
    
    subgraph "Views and Queries"
        Views["views<br/>map: ComponentTypeKey → BaseView"]
        DescendantCache["descendantCache<br/>map: Entity → set<Entity>"]
    end
    
    subgraph "Change Tracking"
        PeriodicChanged["periodicChangedComponents<br/>map: TypeId → set<Entity>"]
        OneTimeChanged["oneTimeChangedComponents<br/>map: TypeId → set<Entity>"]
        ModifiedComponents["modifiedComponents<br/>set<Entity>"]
    end
    
    ECM --> EntityGraph
    ECM --> EntityCount
    ECM --> NewEntities
    ECM --> RemoveEntities
    ECM --> ComponentStorage
    ECM --> ComponentTypeIndex
    ECM --> RemovedComponents
    ECM --> Views
    ECM --> DescendantCache
    ECM --> PeriodicChanged
    ECM --> OneTimeChanged
    ECM --> ModifiedComponents
```

**Core APIs:**

| Method | Purpose | Reference |
|--------|---------|----------------|
| `CreateEntity()` | Allocate new entity ID | [src/EntityComponentManager.cc:75]() |
| `CreateComponent<T>()` | Add component to entity | [src/EntityComponentManager.cc:75]() |
| `Component<T>()` | Query component by type | [src/EntityComponentManager.cc:75]() |
| `RemoveComponent<T>()` | Mark component for removal | [src/EntityComponentManager.cc:75]() |
| `Each<Components...>()` | Iterate entities with specific components | [src/SimulationRunner_TEST.cc:163-178]() |
| `SetChanged()` | Mark component as changed | [src/EntityComponentManager.cc:75]() |

**Sources:** [src/EntityComponentManager.cc:75-76](), [src/SimulationRunner_TEST.cc:128-154]()

---

### SystemManager and SystemLoader

System plugins extend simulation functionality. The `SystemLoader` ([src/SystemLoader.cc:92]()) discovers and loads plugins, while `SystemManager` ([src/SystemManager.cc:93]()) manages their lifecycle.

```mermaid
graph LR
    SDF["SDF Plugin<br/>Elements"] --> SystemLoader["SystemLoader<br/>gz-plugin based"]
    ServerConfig["ServerConfig<br/>Plugin paths"] --> SystemLoader
    
    SystemLoader --> PluginRegistry["gz::plugin::Loader<br/>Shared library loading"]
    
    SystemLoader --> SystemMgr["SystemManager"]
    
    SystemMgr --> PendingSystems["pendingSystems<br/>Queue of systems to add"]
    SystemMgr --> PreUpdateSys["systemsPreupdate<br/>map: priority → systems"]
    SystemMgr --> UpdateSys["systemsUpdate<br/>map: priority → systems"]
    SystemMgr --> PostUpdateSys["systemsPostupdate<br/>vector of systems"]
    
    PreUpdateSys --> ISystemPreUpdate["ISystemPreUpdate<br/>interface"]
    UpdateSys --> ISystemUpdate["ISystemUpdate<br/>interface"]
    PostUpdateSys --> ISystemPostUpdate["ISystemPostUpdate<br/>interface"]
```

**System interfaces** ([include/gz/sim/System.hh]()):
- `ISystemConfigure`: One-time initialization with SDF.
- `ISystemPreUpdate`: Write commands before physics.
- `ISystemUpdate`: Physics/computation step.
- `ISystemPostUpdate`: Read results after physics (runs in parallel).
- `ISystemReset`: Handle simulation reset.

**Sources:** [src/SystemLoader.cc:92](), [src/SystemManager.cc:93](), [src/SimulationRunner.cc:147-150]()

---

### Simulation Execution Flow

The simulation loop is implemented in `SimulationRunner::Run()` ([src/SimulationRunner.cc:703]()) and follows a strict three-phase pattern:

```mermaid
sequenceDiagram
    participant Runner as SimulationRunner
    participant ECM as EntityComponentManager
    participant SysMgr as SystemManager
    participant Systems as System Plugins
    
    Note over Runner: Iteration Start
    
    Runner->>Runner: UpdateCurrentInfo()<br/>Update sim time, dt
    
    Note over Runner,Systems: PreUpdate Phase
    Runner->>SysMgr: Call PreUpdate systems<br/>by priority order
    loop For each priority level
        SysMgr->>Systems: PreUpdate(UpdateInfo, ECM)
    end
    
    Note over Runner,Systems: Update Phase
    Runner->>SysMgr: Call Update systems<br/>by priority order
    loop For each priority level
        SysMgr->>Systems: Update(UpdateInfo, ECM)
    end
    
    Note over Runner,Systems: PostUpdate Phase (Parallel)
    par Parallel Execution
        Systems->>ECM: Read simulation state
        Systems->>Systems: Publish sensor data
    end
    
    Note over Runner,ECM: Housekeeping
    Runner->>ECM: Process entity removal
    Runner->>ECM: Clear changes
    
    Runner->>Runner: PublishStats()
```

**Phase details:**

| Phase | Purpose | Execution |
|-------|---------|-----------|
| **PreUpdate** | Systems write commands | Sequential, priority-ordered |
| **Update** | Physics computes dynamics | Sequential, priority-ordered |
| **PostUpdate** | Systems read results | Parallel worker threads |

Worker threads for PostUpdate are joined during simulation runner shutdown ([src/SimulationRunner.cc:99-100]()).

**Sources:** [src/SimulationRunner.cc:112-143](), [src/SimulationRunner.cc:703-705]()

---

### Event System

The `EventManager` ([include/gz/sim/EventManager.hh]()) provides a type-safe publish-subscribe mechanism for simulation events:

```mermaid
graph TB
    EventMgr["EventManager"]
    
    EventMgr --> PauseEvent["events::Pause<br/>bool paused"]
    EventMgr --> StopEvent["events::Stop"]
    
    SimRunner["SimulationRunner"] --> |"Connect"| EventMgr
    Systems["System Plugins"] --> |"Connect"| EventMgr
    
    EventMgr --> |"Emit"| Callbacks["std::function callbacks"]
```

Common events include:
- `events::Pause`: Pause/unpause simulation.
- `events::Stop`: Stop simulation ([src/SimulationRunner.cc:94-97]()).

**Sources:** [src/SimulationRunner.cc:61](), [src/SimulationRunner.hh:50]()

---

### Transport Integration

Gazebo Sim uses `gz-transport` for communication:

```mermaid
graph TB
    subgraph "World-Specific Topics"
        WorldStats["/world/{name}/stats<br/>msgs::WorldStatistics"]
        Clock["/world/{name}/clock<br/>msgs::Clock"]
    end
    
    subgraph "Global Services"
        Worlds["/gazebo/worlds<br/>msgs::StringMsg_V"]
        ServerControl["/server_control<br/>msgs::ServerControl"]
    end
    
    SimRunner["SimulationRunner"] --> WorldStats
    SimRunner --> Clock
    
    ServerPrivate["ServerPrivate"] --> Worlds
    ServerPrivate --> ServerControl
```

**Statistics publisher** ([src/SimulationRunner.cc:146](), [src/SimulationRunner.hh:146]()):
- Topic: `/world/{name}/stats`
- Message: `msgs::WorldStatistics`

**Sources:** [src/SimulationRunner.cc:146-165](), [src/ServerPrivate.cc:351-433](), [src/ServerPrivate.hh:130-172]()

---

### Level Management

The `LevelManager` ([src/LevelManager.cc:79]()) implements spatial optimization for large worlds by loading/unloading entities based on performer proximity.

**Key operations:**
- Update levels state based on performers ([src/SimulationRunner.cc:109]()).
- Load/unload entities as performers move between levels.

**Sources:** [src/LevelManager.cc:79](), [src/SimulationRunner.hh:57]()

---

### Build Structure

The project follows a modular CMake structure:

```mermaid
graph TB
    Root["Root CMakeLists.txt"]
    
    Root --> LibSim["libgz-sim<br/>Core library"]
    Root --> LibGui["libgz-sim-gui<br/>GUI components"]
    Root --> Systems["src/systems/<br/>System plugins"]
    
    LibSim --> Sources["Core sources<br/>Server, SimulationRunner, ECM"]
    LibSim --> GzDeps["Gazebo dependencies<br/>gz-transport, gz-math, etc."]
```

**Core libraries** ([src/CMakeLists.txt:167-201]()):
- `libgz-sim`: Simulation engine (Server, SimulationRunner, ECM, etc.).
- `libgz-sim-gui`: GUI support (optional, enabled with `ENABLE_GUI`) ([src/CMakeLists.txt:3-5]()).

**Sources:** [src/CMakeLists.txt:1-248]()

---

# Page: Build System and Configuration

# Build System and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [.gitignore](.gitignore)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [MODULE.bazel](MODULE.bazel)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/gz_sim_system_libraries.bzl](bazel/gz_sim_system_libraries.bzl)
- [include/gz/sim/components/Performer.hh](include/gz/sim/components/Performer.hh)
- [include/gz/sim/rendering/MarkerManager.hh](include/gz/sim/rendering/MarkerManager.hh)
- [package.xml](package.xml)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/bazel/InstallationDirectories.cc](src/bazel/InstallationDirectories.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/dvl/DopplerVelocityLogSystem.cc](src/systems/dvl/DopplerVelocityLogSystem.cc)
- [src/systems/environmental_sensor_system/TransformTypes.hh](src/systems/environmental_sensor_system/TransformTypes.hh)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [test/BUILD.bazel](test/BUILD.bazel)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/load_physics_system_static_registry.cc](test/integration/load_physics_system_static_registry.cc)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)

</details>



This page documents the CMake build system, configurable build options, required and optional dependencies, plugin install paths, and versioning for `gz-sim`. For per-topic deep dives, see:
- [CMake Build System](#2.1) — detailed `CMakeLists.txt` structure and `gz-cmake` macro reference.
- [Dependencies and Packages](#2.2) — per-package documentation.
- [Versioning and Migration](#2.3) — full migration notes between major versions.

---

## Project Identity

The project is declared at the top of [CMakeLists.txt:6-7]():

```cmake
project(gz-sim VERSION 11.0.0)
set(GZ_DISTRIBUTION "Rotary")
```

`GZ_DISTRIBUTION` identifies the named Gazebo suite release to which this version belongs. Semantic versioning (`MAJOR.MINOR.PATCH`) is used for the project version. The minimum required CMake version is 3.22.1 [CMakeLists.txt:1]().

---

## CMake Build Flow

The top-level [CMakeLists.txt]() follows the standard `gz-cmake` project layout. The key operations occur in a fixed sequence.

**Figure 1 — CMakeLists.txt build sequence (macro-level view)**

```mermaid
flowchart TD
    A["project(gz-sim VERSION 11.0.0)"] --> B["find_package(gz-cmake REQUIRED)"]
    B --> C["gz_configure_project(VERSION_SUFFIX pre1)"]
    C --> D["CMAKE_CXX_STANDARD = 17"]
    D --> E["Declare build options: ENABLE_GUI, ENABLE_PROFILER, SKIP_PYBIND11, ..."]
    E --> F["gz_find_package() -- required packages"]
    F --> G{"ENABLE_GUI=ON?"}
    G -->|"Yes"| H["gz_find_package(gz-gui) + gz_find_package(Qt6)"]
    G -->|"No"| I["Skip GUI packages"]
    H --> J["gz_configure_build(QUIT_IF_BUILD_ERRORS)"]
    I --> J
    J --> K["add_subdirectory(examples)"]
    J --> L["gz_create_packages()"]
    J --> M{"pybind11 found and SKIP_PYBIND11=OFF?"}
    M -->|"Yes"| N["add_subdirectory(python)"]
    M -->|"No"| O["Skip Python bindings"]
    L --> P["gz_create_docs(API_MAINPAGE_MD, TUTORIALS_MAINPAGE_MD, ...)"]
```

Sources: [CMakeLists.txt:1-300]()

### gz-cmake Macros

The build relies on macros provided by `gz-cmake`. These are the key call sites:

| Macro | Call Site | Purpose |
|---|---|---|
| `gz_configure_project(VERSION_SUFFIX)` | [CMakeLists.txt:21]() | Initializes project settings and prepares export configuration. |
| `gz_find_package(...)` | [CMakeLists.txt:87–222]() | Locates Gazebo and system packages with version enforcement. |
| `gz_configure_build(QUIT_IF_BUILD_ERRORS)` | [CMakeLists.txt:273]() | Configures all targets; aborts configure if required packages are missing. |
| `gz_create_packages()` | [CMakeLists.txt:280]() | Generates downstream CMake config files. |
| `gz_create_docs(...)` | [CMakeLists.txt:293–307]() | Generates Doxygen documentation targeting `src/systems` and `src/gui/plugins`. |

`QUIT_IF_BUILD_ERRORS` causes the configure step to stop immediately when a required package is missing, rather than proceeding with broken targets.

Sources: [CMakeLists.txt:13–310]()

---

## Build Options

All options are declared at [CMakeLists.txt:27–72]().

| Option | Default | Description |
|---|---|---|
| `ENABLE_GUI` | `ON` | Adds `gz-gui` and Qt6 as required dependencies. When `OFF`, all GUI targets and plugins are excluded. |
| `ENABLE_PROFILER` | `FALSE` | Adds compile definition `-DGZ_PROFILER_ENABLE=1` (or `0` when `FALSE`). Controls profiling instrumentation [CMakeLists.txt:27–33](). |
| `SKIP_PYBIND11` | `OFF` (auto `ON` on MSVC) | Disables Python binding generation via `pybind11`. Defaults to `ON` on MSVC [CMakeLists.txt:53–60](). |
| `USE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION` | `OFF` | Installs Python modules to standard system paths. Only available when `SKIP_PYBIND11=OFF`. |
| `USE_DIST_PACKAGES_FOR_PYTHON` | `OFF` | Uses `dist-packages` instead of `site-packages`. Only available when `SKIP_PYBIND11=OFF`. |

`USE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION` and `USE_DIST_PACKAGES_FOR_PYTHON` are declared as `cmake_dependent_option` [CMakeLists.txt:66–72]().

---

## C++ Standard

[CMakeLists.txt:18–19]() enforces C++17:

```cmake
set(CMAKE_CXX_STANDARD 17)
set(CMAKE_CXX_STANDARD_REQUIRED ON)
```

---

## Dependencies

### Required Dependencies

All packages listed below must be present; `gz_configure_build(QUIT_IF_BUILD_ERRORS)` will abort if any are missing.

| Package | Required Components |
|---|---|
| `gz-cmake` | — |
| `sdformat` | — |
| `gz-plugin` | `loader`, `register` |
| `gz-transport` | `log`, `parameters` |
| `gz-msgs` | — |
| `gz-common` | `av`, `events`, `graphics`, `io`, `profiler`, `testing` |
| `gz-fuel_tools` | — |
| `gz-physics` | `heightmap`, `mesh`, `sdf` |
| `gz-sensors` | See sensor components table below |
| `gz-rendering` | — |
| `gz-math` | `eigen3` |
| `gz-utils` | `cli` |
| `GzProtobuf` | `all` |

Sources: [CMakeLists.txt:87–222]()

#### gz-sensors Component Order

`gz-sensors` components are declared in a specific order because rendering-dependent sensor components must be listed after their rendering dependencies [CMakeLists.txt:152–180]():

| Category | Components |
|---|---|
| Non-rendering | `air_pressure`, `air_speed`, `altimeter`, `cpu_lidar`, `imu`, `force_torque`, `logical_camera`, `magnetometer`, `navsat` |
| Rendering-dependent | `dvl`, `rendering`, `lidar`, `gpu_lidar` |
| Cameras | `camera`, `boundingbox_camera`, `segmentation_camera`, `depth_camera`, `rgbd_camera`, `thermal_camera`, `wide_angle_camera` |

### Optional Dependencies

| Package | Condition | Effect when Absent |
|---|---|---|
| `gz-gui` | `ENABLE_GUI=ON` | GUI targets not built [CMakeLists.txt:125](). |
| Qt6 ≥ 6.4 | `ENABLE_GUI=ON` | GUI targets not built [CMakeLists.txt:130](). |
| `libwebsockets` | `NOT WIN32` | `websocket_server` system plugin not built [CMakeLists.txt:210–215](). |
| `Python3` | `SKIP_PYBIND11=OFF` | Python bindings not generated [CMakeLists.txt:230–235](). |

---

## Package Dependency Map

**Figure 2 — gz-sim package dependencies (matches CMakeLists.txt gz_find_package calls)**

```mermaid
graph TD
    gzsim["gz-sim 11.0.0"] --> gzcmake["gz-cmake"]
    gzsim --> sdformat["sdformat"]
    gzsim --> gzplugin["gz-plugin (loader, register)"]
    gzsim --> gztransport["gz-transport (log, parameters)"]
    gzsim --> gzmsgs["gz-msgs"]
    gzsim --> gzcommon["gz-common (av, events, graphics, io, profiler, testing)"]
    gzsim --> gzfueltools["gz-fuel_tools"]
    gzsim --> gzphysics["gz-physics (heightmap, mesh, sdf)"]
    gzsim --> gzsensors["gz-sensors (18 components)"]
    gzsim --> gzrendering["gz-rendering"]
    gzsim --> gzmath["gz-math (eigen3)"]
    gzsim --> gzutils["gz-utils (cli)"]
    gzsim --> protobuf["GzProtobuf (all)"]
    gzsim -.->|"ENABLE_GUI=ON"| gzgui["gz-gui"]
    gzsim -.->|"ENABLE_GUI=ON"| qt6["Qt6 6.4+ (Core, Quick, QuickControls2)"]
    gzsim -.->|"not WIN32"| websockets["libwebsockets"]
    gzsim -.->|"SKIP_PYBIND11=OFF"| python3["Python3"]
```

Sources: [CMakeLists.txt:87–240](), [package.xml:13–51]()

---

## Plugin Install Paths

CMake variables define plugin installation locations [CMakeLists.txt:257–268]():

| Variable | Value |
|---|---|
| `GZ_SIM_PLUGIN_RELATIVE_INSTALL_DIR` | `<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins` |
| `GZ_SIM_PLUGIN_INSTALL_DIR` | `<CMAKE_INSTALL_PREFIX>/<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins` |
| `GZ_SIM_GUI_PLUGIN_RELATIVE_INSTALL_DIR` | `<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins/gui` |
| `GZ_SIM_GUI_PLUGIN_INSTALL_DIR` | `<CMAKE_INSTALL_PREFIX>/<GZ_LIB_INSTALL_DIR>/gz-sim-<MAJOR>/plugins/gui` |

For a system install with `CMAKE_INSTALL_PREFIX=/usr`, system plugins are placed in `/usr/lib/gz-sim-11/plugins/`.

**Figure 3 — Plugin target creation (gz_add_system macro flow)**

```mermaid
graph LR
    subgraph gz_add_system["gz_add_system(system_name)"]
        A["gz_add_component(${system_name}-system)"] --> B["target_link_libraries(${system_target})"]
        B --> C["install(TARGETS ${system_target} DESTINATION ${GZ_SIM_PLUGIN_RELATIVE_INSTALL_DIR})"]
    end
```

Sources: [src/systems/CMakeLists.txt:20–76]()

---

## Versioning

`gz-sim` uses semantic versioning (`MAJOR.MINOR.PATCH`). Major versions align with named Gazebo suite distributions.

| gz-sim Major | `GZ_DISTRIBUTION` | Highlights |
|---|---|---|
| 11 | Rotary | Current development branch [CMakeLists.txt:6–7](). |
| 10 | Jetty | RTF stability improvements, occupancy grid export, wheel slip tutorials [Changelog.md:5–169](). |

The project version is set to `11.0.0` [CMakeLists.txt:6]().

For complete API removal lists and step-by-step migration instructions, see [Versioning and Migration](#2.3).

Sources: [CMakeLists.txt:6–7](), [Changelog.md:1–113]()

---

## Bazel Support

In addition to CMake, the codebase provides a `MODULE.bazel` for the Bazel build system [MODULE.bazel:1–28](). The `BUILD.bazel` file defines the core `gz-sim` library and its dependencies [BUILD.bazel:125–166](). Bazel builds are verified via GitHub Actions [ .github/workflows/bazel.yml:1–27]().

**Figure 4 — Bazel Library Dependencies**

```mermaid
graph TD
    gz_sim_bazel["cc_library: gz-sim"] --> gz_common_bazel["@gz-common"]
    gz_sim_bazel --> gz_math_bazel["@gz-math"]
    gz_sim_bazel --> gz_physics_bazel["@gz-physics"]
    gz_sim_bazel --> gz_transport_bazel["@gz-transport"]
    gz_sim_bazel --> sdformat_bazel["@sdformat"]
    gz_sim_bazel --> protobuf_bazel["@com_google_protobuf"]
```

Sources: [BUILD.bazel:125–166](), [MODULE.bazel:1–28](), [.github/workflows/bazel.yml:1–27]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.bazelversion](.bazelversion)
- [.bcr/metadata.template.json](.bcr/metadata.template.json)
- [.bcr/presubmit.yml](.bcr/presubmit.yml)
- [.bcr/source.template.json](.bcr/source.template.json)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [.github/workflows/publish.yaml](.github/workflows/publish.yaml)
- [.gitignore](.gitignore)
- [BUILD.bazel](BUILD.bazel)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [MODULE.bazel](MODULE.bazel)
- [bazel/BUILD.bazel](bazel/BUILD.bazel)
- [bazel/gz_sim_system_libraries.bzl](bazel/gz_sim_system_libraries.bzl)
- [include/gz/sim/components/Performer.hh](include/gz/sim/components/Performer.hh)
- [include/gz/sim/rendering/MarkerManager.hh](include/gz/sim/rendering/MarkerManager.hh)
- [package.xml](package.xml)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/bazel/InstallationDirectories.cc](src/bazel/InstallationDirectories.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/dvl/DopplerVelocityLogSystem.cc](src/systems/dvl/DopplerVelocityLogSystem.cc)
- [src/systems/environmental_sensor_system/TransformTypes.hh](src/systems/environmental_sensor_system/TransformTypes.hh)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [test/BUILD.bazel](test/BUILD.bazel)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/load_physics_system_static_registry.cc](test/integration/load_physics_system_static_registry.cc)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)

</details>



This page documents the structure of the `CMakeLists.txt` build script, all user-facing build options, the `gz-cmake` macro conventions, dependency discovery, and how standalone examples are built. It also covers the Bazel build support and the Bazel Central Registry (BCR) publishing workflow.

---

## Project Declaration

The top-level [CMakeLists.txt:1-21]() declares the project with its full semver string and the distribution codename:

```cmake
project(gz-sim VERSION 11.0.0)
set(GZ_DISTRIBUTION "Rotary")
```

The minimum required CMake version is **3.22.1** [CMakeLists.txt:1](). The C++ standard is set to **C++17** and marked as required [CMakeLists.txt:18-19]().

Sources: [CMakeLists.txt:1-21]()

---

## gz-cmake Bootstrap

All Gazebo libraries use `gz-cmake` as their build-system foundation. It must be found before anything else [CMakeLists.txt:13]():

```cmake
find_package(gz-cmake REQUIRED)
```

Several macros from `gz-cmake` wrap the standard CMake lifecycle:

| Macro | Location in file | Purpose |
|---|---|---|
| `gz_configure_project` | [CMakeLists.txt:21]() | Sets up install dirs, compiler flags, and version metadata. |
| `gz_find_package` | throughout | Wraps `find_package` with Gazebo-specific error reporting and component handling. |

Sources: [CMakeLists.txt:13-21]()

---

## Build Options

**Overall CMake build options flow:**

Title: Build Option Dependency Flow
```mermaid
graph TD
    A["cmake -D<option>=<value>"]
    A --> B["ENABLE_GUI"]
    A --> C["ENABLE_PROFILER"]
    A --> D["SKIP_PYBIND11"]

    B -->|"ON (default)"| E["gz_find_package(gz-gui REQUIRED)"]
    B -->|"ON"| F["gz_find_package(Qt6 Core Quick QuickControls2)"]
    B -->|"OFF"| G["GUI targets skipped"]

    C -->|"ON"| H["add_definitions(-DGZ_PROFILER_ENABLE=1)"]
    C -->|"OFF (default)"| I["add_definitions(-DGZ_PROFILER_ENABLE=0)"]

    D -->|"OFF (default)"| J["find_package(Python3)"]
    D -->|"ON (MSVC default)"| K["Python bindings skipped"]

    D --> M["cmake_dependent_option:\nUSE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION"]
    D --> N["cmake_dependent_option:\nUSE_DIST_PACKAGES_FOR_PYTHON"]
```

### Option Reference Table

| CMake Option | Default | Condition | Effect |
|---|---|---|---|
| `ENABLE_GUI` | `ON` | — | Includes `gz-gui` and Qt6 dependencies [CMakeLists.txt:122-138](). |
| `ENABLE_PROFILER` | `OFF` | — | Defines `GZ_PROFILER_ENABLE=1` preprocessor macro [CMakeLists.txt:27-33](). |
| `SKIP_PYBIND11` | `OFF` (`ON` on MSVC) | — | Skips Python binding generation [CMakeLists.txt:53-60](). |
| `USE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION` | `OFF` | `NOT SKIP_PYBIND11` | Installs Python modules to standard system paths [CMakeLists.txt:66-68](). |
| `USE_DIST_PACKAGES_FOR_PYTHON` | `OFF` | `NOT SKIP_PYBIND11` | Uses `dist-packages` for Python module install [CMakeLists.txt:70-72](). |

Sources: [CMakeLists.txt:27-72](), [CMakeLists.txt:122-138]()

---

## Dependency Discovery

Dependencies are discovered via `gz_find_package`.

Title: gz-sim Dependency Graph
```mermaid
graph LR
    subgraph "Required"
        sdformat["sdformat"]
        gzplugin["gz-plugin\n(loader, register)"]
        gztransport["gz-transport\n(log, parameters)"]
        gzmsgs["gz-msgs"]
        gzcommon["gz-common\n(av, events, graphics,\nio, profiler, testing)"]
        gzfuel["gz-fuel_tools"]
        gzphysics["gz-physics\n(heightmap, mesh, sdf)"]
        gzsensors["gz-sensors\n(all sensor types)"]
        gzrendering["gz-rendering"]
        gzmath["gz-math\n(eigen3)"]
        gzutils["gz-utils\n(cli)"]
        protobuf["GzProtobuf"]
    end

    subgraph "Conditional"
        gzgui["gz-gui\n(requires ENABLE_GUI=ON)"]
        qt6["Qt6 Core Quick QuickControls2\n(requires ENABLE_GUI=ON)"]
        libws["libwebsockets\n(skipped on Windows)"]
        python3["Python3\n(skipped if SKIP_PYBIND11=ON)"]
    end

    gzsim["gz-sim"]

    sdformat --> gzsim
    gzplugin --> gzsim
    gztransport --> gzsim
    gzmsgs --> gzsim
    gzcommon --> gzsim
    gzfuel --> gzsim
    gzphysics --> gzsim
    gzsensors --> gzsim
    gzrendering --> gzsim
    gzmath --> gzsim
    gzutils --> gzsim
    protobuf --> gzsim
    gzgui --> gzsim
    qt6 --> gzsim
    libws --> gzsim
    python3 --> gzsim
```

Sources: [CMakeLists.txt:87-235]()

### libwebsockets
`libwebsockets` is used for the `websocket_server` system. It is disabled on Windows due to linking issues [CMakeLists.txt:208-215]().

### Qt6 Version Pin
When `ENABLE_GUI` is `ON`, the build requires Qt 6.4 [CMakeLists.txt:128-129]().

---

## Protobuf Configuration

Protobuf is configured with `protobuf_MODULE_COMPATIBLE` set to `TRUE` to ensure compatibility with `PROTOBUF_GENERATE_CPP` [CMakeLists.txt:85](). The `Protobuf_IMPORT_DIRS` are explicitly set to include `gz-msgs` paths [CMakeLists.txt:223]().

Sources: [CMakeLists.txt:78-85](), [CMakeLists.txt:219-223]()

---

## System Plugin Build Macro

The project provides a helper function `gz_add_system` in [src/systems/CMakeLists.txt:20-76]() to standardize the creation of simulation systems.

| Parameter | Purpose |
|---|---|
| `SOURCES` | C++ source files for the system. |
| `PUBLIC_LINK_LIBS` | Libraries to link publicly. |
| `PRIVATE_LINK_LIBS` | Libraries to link privately (e.g., `gz-plugin::register`). |
| `PRIVATE_COMPILE_DEFS` | Compile-time definitions. |

The macro automatically appends `-system` to the provided name and installs the target to `GZ_SIM_PLUGIN_RELATIVE_INSTALL_DIR` [src/systems/CMakeLists.txt:34, 75]().

Sources: [src/systems/CMakeLists.txt:20-76]()

---

## Test Support

The build utilizes `backward-cpp` for stack trace support during crashes [CMakeLists.txt:40](). On Unix systems, `stdc++fs` is added to `EXTRA_TEST_LIB_DEPS` [CMakeLists.txt:45-46](). Integration tests are defined using `gz_build_tests` [test/integration/CMakeLists.txt:176-185]().

Title: Integration Test Entity Mapping
```mermaid
classDiagram
    class INTEGRATION_physics_system {
        +PhysicsSystemFixture
        +FallingObject_TEST()
        +CreatePhysicsWorld_TEST()
    }
    class PhysicsSystemPlugin {
        +gz::sim::systems::Physics
        +Configure()
        +Update()
    }
    INTEGRATION_physics_system ..> PhysicsSystemPlugin : tests
```

Sources: [CMakeLists.txt:36-50](), [test/integration/CMakeLists.txt:176-185](), [test/integration/physics_system.cc:115-132]()

---

## Bazel Build Support

In addition to CMake, `gz-sim` supports the Bazel build system.

### Core Bazel Files
*   `BUILD.bazel`: Defines the main `gz-sim` C++ library [BUILD.bazel:125-166](), proto libraries [BUILD.bazel:53-79](), and test targets.
*   `MODULE.bazel`: Manages external dependencies via Bzlmod [MODULE.bazel:1-28](). It uses `archive_override` to pull Gazebo dependencies from their `main` branches for CI [MODULE.bazel:32-96]().
*   `.bazelrc`: Contains common build flags and configurations.

### Bazel Central Registry (BCR) Workflow
Releases are published to the BCR via a GitHub Action [ .github/workflows/publish.yaml:1-60]().

Title: Bazel Publishing Workflow
```mermaid
sequenceDiagram
    participant Dev as Developer
    participant Git as GitHub Repo
    participant CI as GitHub Actions (publish.yaml)
    participant BCR as Bazel Central Registry

    Dev->>Git: Push Tag (gz-sim11_11.0.0)
    Git->>CI: Trigger Workflow
    CI->>CI: extract_tag_prefix (Extract "gz-sim11_")
    CI->>BCR: Open Pull Request (via publish-to-bcr)
```

The `.bcr/` directory contains templates for the registry metadata:
*   `.bcr/metadata.template.json`: Metadata for the BCR entry.
*   `.bcr/source.template.json`: Source information for the release.

Sources: [BUILD.bazel:1-166](), [MODULE.bazel:1-96](), [.github/workflows/publish.yaml:1-60](), [.github/workflows/bazel.yml:1-27]()

---

# Page: Dependencies and Packages

# Dependencies and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [package.xml](package.xml)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)

</details>



This document catalogs all external libraries and packages that `gz-sim` depends on, how they are configured in the build system, and their purposes. This page focuses on package-level dependencies and their roles. For information about the CMake build configuration that manages these dependencies, see page 2.1 (CMake Build System). For managing version compatibility across dependencies, see page 2.3 (Versioning and Migration).

## Overview

`gz-sim` has a complex dependency tree spanning multiple categories:
- **Core Gazebo libraries**: Other libraries in the Gazebo ecosystem (`gz-math`, `gz-physics`, etc.)
- **External required dependencies**: Third-party libraries needed for all builds.
- **Optional dependencies**: Libraries that enable specific features when present (e.g., `libwebsockets`).
- **GUI dependencies**: Qt6 and related libraries, controlled by the `ENABLE_GUI` CMake option.
- **Python dependencies**: Required only when building Python bindings.

All dependencies are discovered at CMake configuration time using `find_package` or `gz_find_package` (a wrapper from `gz-cmake`) [[CMakeLists.txt:13-203]]().

## Core Gazebo Library Dependencies

`gz-sim` requires the following Gazebo libraries, which form the foundation of the simulation architecture:

| Library | Components | Purpose |
|---------|-----------|---------|
| `gz-cmake` | (core) | Build system utilities and macros [[CMakeLists.txt:13]]() |
| `gz-common` | `av`, `events`, `graphics`, `io`, `profiler`, `testing` | Common utilities, media handling, event system [[CMakeLists.txt:104-113]]() |
| `gz-math` | `eigen3` | Mathematical operations, 3D geometry with Eigen integration [[CMakeLists.txt:188]]() |
| `gz-msgs` | (core) | Protobuf message definitions for communication [[CMakeLists.txt:99]]() |
| `gz-transport` | `log`, `parameters` | Inter-process communication, logging [[CMakeLists.txt:95]]() |
| `gz-plugin` | `loader`, `register` | Dynamic plugin loading system [[CMakeLists.txt:91]]() |
| `gz-physics` | `heightmap`, `mesh`, `sdf` | Physics engine abstraction layer [[CMakeLists.txt:142-148]]() |
| `gz-rendering` | (core) | Rendering engine abstraction layer [[CMakeLists.txt:184]]() |
| `gz-sensors` | Multiple sensor components | Sensor simulation implementations [[CMakeLists.txt:152-180]]() |
| `gz-fuel_tools` | (core) | Model repository client [[CMakeLists.txt:119]]() |
| `gz-utils` | `cli` | Command-line utilities and helpers [[CMakeLists.txt:203]]() |

**Sources:** [[CMakeLists.txt:13-203]](), [[README.md:43-78]]()

### Gazebo Library Version Requirements

`gz-sim` 11 (Rotary distribution) requires specific major versions of each Gazebo library. The naming convention in package management reflects the distribution name `rotary` [[CMakeLists.txt:7]](), [[.github/ci/packages.apt:8-20]]().

```mermaid
graph TB
    subgraph "gz-sim 11.x (Rotary Distribution)"
        SIM["gz-sim 11"]
    end
    
    subgraph "Required Gazebo Libraries"
        CMAKE["gz-cmake 5"]
        COMMON["gz-common 7"]
        MATH["gz-math 9"]
        MSGS["gz-msgs 12"]
        TRANSPORT["gz-transport 15"]
        PLUGIN["gz-plugin 4"]
        PHYSICS["gz-physics 9"]
        RENDERING["gz-rendering 10"]
        SENSORS["gz-sensors 10"]
        FUEL["gz-fuel_tools 11"]
        GUI["gz-gui 10"]
        UTILS["gz-utils 4"]
    end
    
    SIM --> CMAKE
    SIM --> COMMON
    SIM --> MATH
    SIM --> MSGS
    SIM --> TRANSPORT
    SIM --> PLUGIN
    SIM --> PHYSICS
    SIM --> RENDERING
    SIM --> SENSORS
    SIM --> FUEL
    SIM --> GUI
    SIM --> UTILS
```

**Sources:** [[CMakeLists.txt:6-7]](), [[.github/ci/packages.apt:8-20]](), [[package.xml:16-28]]()

### Sensor Component Dependencies

The `gz-sensors` library requires specific components to be requested. The order in `gz_find_package` is significant for initialization.

```mermaid
graph TB
    subgraph "gz-sensors Component Groups"
        subgraph "Non-rendering Sensors"
            AIRP["air_pressure"]
            AIRS["air_speed"]
            ALT["altimeter"]
            IMU["imu"]
            FT["force_torque"]
            LC["logical_camera"]
            MAG["magnetometer"]
            NAV["navsat"]
        end
        
        subgraph "Rendering Sensors"
            DVL["dvl"]
            REND["rendering"]
            LIDAR["lidar"]
            GPUL["gpu_lidar"]
        end
        
        subgraph "Camera Sensors"
            CAM["camera"]
            BBOX["boundingbox_camera"]
            SEG["segmentation_camera"]
            DEPTH["depth_camera"]
            RGBD["rgbd_camera"]
            THERM["thermal_camera"]
            WIDE["wide_angle_camera"]
        end
    end
    
    SIM["gz-sim"] --> AIRP
    SIM --> AIRS
    SIM --> ALT
    SIM --> IMU
    SIM --> FT
    SIM --> LC
    SIM --> MAG
    SIM --> NAV
    
    SIM --> DVL
    SIM --> REND
    SIM --> LIDAR
    SIM --> GPUL
    
    SIM --> CAM
    SIM --> BBOX
    SIM --> SEG
    SIM --> DEPTH
    SIM --> RGBD
    SIM --> THERM
    SIM --> WIDE
```

**Sources:** [[CMakeLists.txt:152-180]]()

## External Required Dependencies

These third-party libraries are required for all `gz-sim` builds:

| Dependency | Package Name | Purpose |
|------------|--------------|---------|
| SDFormat | `sdformat` / `libsdformat16-dev` | SDF world file parsing [[CMakeLists.txt:87]]() |
| Protobuf | `GzProtobuf` / `protobuf-dev` | Message serialization [[CMakeLists.txt:219-222]]() |
| Backward-cpp | (vendored) | Stack trace support for debugging [[CMakeLists.txt:40]]() |
| TinyXML2 | `TINYXML2` | XML parsing, primarily for GUI/SDF [[CMakeLists.txt:126]]() |

### Protobuf Configuration

Protobuf configuration requires special handling for CMake compatibility. The build system sets `protobuf_MODULE_COMPATIBLE=TRUE` at [[CMakeLists.txt:85]]() to enable the `PROTOBUF_GENERATE_CPP` macro. The Protobuf import directories are augmented with `gz-msgs` include paths at [[CMakeLists.txt:223]]().

**Sources:** [[CMakeLists.txt:78-85]](), [[CMakeLists.txt:219-223]]()

### Backward-cpp for Stack Traces

`Backward-cpp` is integrated from the source tree at `vendor/backward-cpp` [[CMakeLists.txt:40]](). On non-Apple Unix systems, it adds `stdc++fs` and `backward_object` to `EXTRA_TEST_LIB_DEPS` [[CMakeLists.txt:45-46]](). This is used extensively for crash reporting in CI and development environments.

**Sources:** [[CMakeLists.txt:36-49]]()

## Optional Dependencies

### libwebsockets

Enables the `websocket_server` system plugin. It is explicitly disabled on Windows due to linking issues with `websockets_shared` [[CMakeLists.txt:210-211]](). If not found on other platforms, a build warning is issued, and the `websocket_server` subdirectory is skipped [[CMakeLists.txt:213-214]](), [[src/systems/CMakeLists.txt:155-157]]().

**Sources:** [[CMakeLists.txt:207-216]](), [[src/systems/CMakeLists.txt:155-157]]()

### GZ_TOOLS_PROGRAM

The build system searches for the `gz` executable [[CMakeLists.txt:192]](). If found, CLI tests are enabled [[CMakeLists.txt:194]](). Note that CLI files are installed regardless of whether the dependency is available during build time [[CMakeLists.txt:198-199]]().

**Sources:** [[CMakeLists.txt:192-200]]()

## GUI Dependencies

GUI support is controlled by the `ENABLE_GUI` option (ON by default) [[CMakeLists.txt:122]](). When enabled, it requires `gz-gui`, `TINYXML2`, and `Qt6` (minimum version 6.4) [[CMakeLists.txt:125-137]]().

```mermaid
graph TB
    subgraph "GUI Dependency Chain"
        ENABLE["ENABLE_GUI=ON"]
        
        subgraph "Gazebo GUI Library"
            GZGUI["gz-gui 10"]
        end
        
        subgraph "Qt6 Framework"
            QT6["Qt6 6.4+"]
            QTCORE["Qt6::Core"]
            QTQUICK["Qt6::Quick"]
            QTQC["Qt6::QuickControls2"]
        end
        
        ENABLE --> GZGUI
        ENABLE --> QT6
        QT6 --> QTCORE
        QT6 --> QTQUICK
        QT6 --> QTQC
    end
```

**Sources:** [[CMakeLists.txt:122-138]](), [[package.xml:38-48]]()

## Python Binding Dependencies

Python bindings are optional and controlled by `SKIP_PYBIND11` [[CMakeLists.txt:58]](). It defaults to ON on Windows/MSVC because of CI limitations [[CMakeLists.txt:54-55]](). When enabled, it searches for `Python3` interpreter and development headers [[CMakeLists.txt:230]]().

```mermaid
graph TB
    subgraph "Python Binding Dependencies"
        SKIP["SKIP_PYBIND11=OFF"]
        
        PY3["Python3 Interpreter + Dev"]
        PYBIND["pybind11 2.9+"]
        
        SKIP --> PY3
        PY3 --> PYBIND
    end
```

**Sources:** [[CMakeLists.txt:53-72]](), [[CMakeLists.txt:227-253]]()

## Physics Engine Dependencies

The `Physics` system plugin [[src/systems/physics/Physics.cc:18]]() acts as a bridge to `gz-physics`. It requires a `MinimumFeatureList` to be implemented by any physics engine plugin [[src/systems/physics/Physics.cc:177-188]]().

| Feature Class | Purpose |
|---------------|---------|
| `physics::ForwardStep` | Advances the physics state by a time step [[src/systems/physics/Physics.cc:182]]() |
| `physics::sdf::ConstructSdfWorld` | Creates a physics world from an SDF object [[src/systems/physics/Physics.cc:185]]() |
| `physics::FindFreeGroupFeature` | Identifies unconstrained link groups for pose setting [[src/systems/physics/Physics.cc:178]]() |

**Sources:** [[src/systems/physics/Physics.cc:171-196]]()

## Package Management

### Debian/Ubuntu Packages
The `package.xml` file defines dependencies for the ROS/Ament ecosystem [[package.xml:1-60]](). The CI system utilizes a specific list of apt packages including development headers for all Gazebo libraries and Qt6 modules [[.github/ci/packages.apt:1-53]]().

### CMake Dependency Resolution Sequence

The configuration phase follows a specific sequence to find and validate dependencies. Failure at any "REQUIRED" step halts the build.

```mermaid
graph TB
    subgraph "CMake Configuration Phase (gz-sim)"
        START["cmake ."]
        
        GZCMAKE["find_package(gz-cmake REQUIRED)"]
        CONFIGURE["gz_configure_project()"]
        
        subgraph "Mandatory Dependencies"
            SDF["gz_find_package(sdformat REQUIRED)"]
            PLUGIN["gz_find_package(gz-plugin REQUIRED)"]
            TRANSPORT["gz_find_package(gz-transport REQUIRED)"]
            MSGS["gz_find_package(gz-msgs REQUIRED)"]
            COMMON["gz_find_package(gz-common REQUIRED)"]
            PHYSICS["gz_find_package(gz-physics REQUIRED)"]
            MATH["gz_find_package(gz-math REQUIRED)"]
        end
        
        subgraph "Conditional Dependencies"
            GUI_DEP["gz_find_package(gz-gui) if ENABLE_GUI"]
            PY_DEP["find_package(Python3) if NOT SKIP_PYBIND11"]
            WEBSOCKET["gz_find_package(libwebsockets)"]
        end
        
        START --> GZCMAKE
        GZCMAKE --> CONFIGURE
        CONFIGURE --> SDF
        SDF --> PLUGIN
        PLUGIN --> TRANSPORT
        TRANSPORT --> MSGS
        MSGS --> COMMON
        COMMON --> PHYSICS
        PHYSICS --> MATH
        MATH --> GUI_DEP
        GUI_DEP --> PY_DEP
        PY_DEP --> WEBSOCKET
    end
```

**Sources:** [[CMakeLists.txt:10-253]]()

## Dependency Testing

Integration tests link against a common set of test dependencies defined in `EXTRA_TEST_LIB_DEPS`, which includes `gz-common::testing` [[CMakeLists.txt:115]](). Certain tests are conditionally built based on dependency availability, such as `DART` for physics testing [[test/integration/CMakeLists.txt:195-200]]() and `libwebsockets` for server testing [[test/integration/CMakeLists.txt:103-105]]().

**Sources:** [[CMakeLists.txt:115]](), [[test/integration/CMakeLists.txt:175-249]]()

---

# Page: Versioning and Migration

# Versioning and Migration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [Migration.md](Migration.md)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [package.xml](package.xml)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)

</details>



This page covers the gz-sim version numbering scheme, the named Gazebo distribution releases, and the step-by-step API migration notes for each major version. It is intended for library users and plugin authors who need to understand what changed between releases and how to update their code.

For migration from Gazebo Classic (pre-gz-sim), see page [10.1](). For CMake build configuration details, see page [2.1]().

---

## Version Scheme

gz-sim uses [Semantic Versioning](https://semver.org/): `MAJOR.MINOR.PATCH`.

- **MAJOR** — Breaking or significant API changes. Each major version is paired with a named Gazebo distribution.
- **MINOR** — Backward-compatible new features. Deprecated symbols are introduced here.
- **PATCH** — Backward-compatible bug fixes only.

The version is declared in [CMakeLists.txt:6]() via the CMake `project()` call, and is reflected in `package.xml` [package.xml:5]().

```cmake
project(gz-sim VERSION 11.0.0)
```

The current development version is **11.0.0** (distribution: **Rotary**).

Sources: [CMakeLists.txt:6](), [package.xml:5](), [Changelog.md:1-3]()

---

## Distribution Names

Each major version of gz-sim corresponds to a named Gazebo distribution. The distribution name is set in [CMakeLists.txt:7]() as `GZ_DISTRIBUTION` and is used in documentation and package metadata.

| gz-sim Major | `GZ_DISTRIBUTION` | Status     |
|:------------:|:-----------------:|:----------:|
| 11           | Rotary            | Development|
| 10           | Jetty             | Current    |
| 9            | Ionic             | Supported  |
| 8            | Harmonic          | Supported  |
| 7            | Garden            | EOL        |

Sources: [CMakeLists.txt:6-7](), [Changelog.md:1-113]()

---

## Dependency Version Matrix

Each major version of gz-sim requires specific versions of its dependencies. The following table reflects the requirements declared in [CMakeLists.txt:87-203]() for gz-sim **11** (Rotary):

| Dependency         | Requirement Type | Components/Notes |
|:-------------------|:----------------:|:-----------------|
| `gz-cmake`         | REQUIRED         | Build system |
| `sdformat`         | REQUIRED         | SDF parsing |
| `gz-plugin`        | REQUIRED         | loader, register |
| `gz-transport`     | REQUIRED         | log, parameters |
| `gz-msgs`          | REQUIRED         | Protobuf msgs |
| `gz-common`        | REQUIRED         | av, events, graphics, io, profiler, testing |
| `gz-fuel_tools`    | REQUIRED         | Asset management |
| `gz-gui`           | OPTIONAL         | Required for GUI [CMakeLists.txt:122-138]() |
| `gz-physics`       | REQUIRED         | heightmap, mesh, sdf |
| `gz-sensors`       | REQUIRED         | rendering and non-rendering sensors |
| `gz-rendering`     | REQUIRED         | Rendering engine abstraction |
| `gz-math`          | REQUIRED         | eigen3 |
| `gz-utils`         | REQUIRED         | cli |

Sources: [CMakeLists.txt:87-203](), [package.xml:13-51]()

---

## Tick-Tock Deprecation Cycle

gz-sim uses a **tick-tock** strategy for deprecations. Deprecated symbols produce compile-time warnings and are removed in the *following* major release.

**Tick (deprecation in release N):** A symbol is marked deprecated. Code continues to compile with a warning.

**Tock (removal in release N+1):** The deprecated symbol is removed. Code that did not migrate will fail to compile.

This policy is stated at the top of [Migration.md:1-7]().

**Tick-Tock cycle diagram:**

```mermaid
sequenceDiagram
    participant "Release N" as "ReleaseN"
    participant "Release N+1" as "ReleaseN+1"
    participant "Release N+2" as "ReleaseN+2"

    "ReleaseN"->>"ReleaseN": "API_X_introduced"
    "ReleaseN+1"->>"ReleaseN+1": "API_X_deprecated_warning"
    "ReleaseN+1"->>"ReleaseN+1": "API_Y_introduced_as_replacement"
    "ReleaseN+2"->>"ReleaseN+2": "API_X_removed"
    "ReleaseN+2"->>"ReleaseN+2": "Only_API_Y_exists"
```

Sources: [Migration.md:1-7]()

---

## Migration Notes by Major Version

### gz-sim 10.x → 11.0 (Rotary)

Sources: [Migration.md:8-118]()

**Hydrodynamics System Changes**
- **Removed**: The `<water_density>` SDF parameter was removed as it was unused [Migration.md:11-15]().
- **Deprecated**: Plugin-based added mass parameters (`<xDotU>`, etc.) are deprecated when using **DART**. Users should migrate to the native SDFormat `<fluid_added_mass>` tag within the link's `<inertial>` element [Migration.md:30-44]().
- **Breaking**: `SdfEntityCreator` behavior change: Entities spawned at runtime now correctly resolve the world entity as root during `System::Configure`. This changes scoped names for spawned models from `/<model_name>/pose` to `/model/<model_name>/pose` [Migration.md:101-112]().

**Component Registration**
- **Breaking**: `ComponentTypeId` is now `constexpr`. It is not allowed to change it at runtime [Migration.md:113-114]().
- **Breaking**: Registration is strictly enforced via `GZ_SIM_REGISTER_COMPONENT` macro and must occur before instantiation [Migration.md:115-118]().

### gz-sim 9.x → 10.0 (Jetty)

Sources: [Migration.md:119-156]()

**GUI Framework: Qt5 → Qt6**
- All built-in plugins migrated to Qt6. Custom plugins must be ported using the Qt6 migration guide [Migration.md:121-125]().

**Macro Removals in `config.hh`**
The following macros were removed in favor of functional equivalents [Migration.md:129-147]():
- `GZ_SIM_GUI_CONFIG_PATH` → `gz::sim::getGUIConfigPath()`
- `GZ_SIM_SYSTEM_CONFIG_PATH` → `gz::sim::getSystemConfigPath()`
- `GZ_SIM_SERVER_CONFIG_PATH` → `gz::sim::getServerConfigPath()`
- `GZ_SIM_PLUGIN_INSTALL_DIR` → `gz::sim::getPluginInstallDir()`

### gz-sim 8.x → 9.0 (Harmonic)

Sources: [Migration.md:157-191]()

- **`*VelocityCmd` Lifecycle**: Components like `LinearVelocityCmd` and `AngularVelocityCmd` are now deleted by the `Physics` system after each step rather than zeroed [Migration.md:160-163]().
- **System Priority**: `Physics` and `UserCommands` now have explicit default priorities to ensure deterministic execution order [Migration.md:164-168]().

---

## Implementation: Component Versioning

The `EntityComponentManager` (ECM) and the `Factory` handle component type registration and versioning.

**Natural Language to Code Entity Mapping:**

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CS["Component System"]
        VS["Versioning Policy"]
        RT["Runtime Registration"]
    end

    subgraph "Code_Entity_Space"
        GSRC["GZ_SIM_REGISTER_COMPONENT macro"]
        CF["gz::sim::components::Factory"]
        ECM["gz::sim::EntityComponentManager"]
        CTI["ComponentTypeId (constexpr)"]
    end

    CS --> GSRC
    CS --> CF
    VS --> CTI
    RT --> CF
    RT --> ECM
```

Sources: [include/gz/sim/components/Component.hh:1-100](), [include/gz/sim/components/Factory.hh:1-150](), [src/EntityComponentManager.cc:51-168]()

---

## Migration Flow: Hydrodynamics (DART)

The following diagram illustrates the migration path for hydrodynamics parameters from the system plugin to the native physics engine features.

```mermaid
graph LR
    subgraph "Legacy_Plugin-based"
        P1["gz-sim-hydrodynamics-system"]
        P2["<xDotU>-4.8</xDotU>"]
    end

    subgraph "Modern_Native_DART"
        S1["SDF Link <inertial>"]
        S2["<fluid_added_mass>"]
        S3["<xx>4.8</xx>"]
    end

    P1 -- "Migrate to" --> S1
    P2 -- "Sign Flip & Move" --> S3
    S1 --> S2
```

Sources: [Migration.md:50-86](), [src/systems/physics/Physics.cc:171-196]()

---

## Changelog Highlights

The `Changelog.md` tracks significant changes per release.

| Version | Highlight | Source |
|:---|:---|:---|
| 10.1.1 | Fixed regression in Server behavior with bad SDF files | [Changelog.md:12-13]() |
| 10.1.0 | Improved RTF (Real Time Factor) Stability and Precision | [Changelog.md:20-21]() |
| 10.0.0 | Baseline for Jetty; Parallel asset download support | [Changelog.md:113-163]() |
| 9.3.0  | EnvironmentPreload system and EntitySemantics system | [Changelog.md:165-170]() |

Sources: [Changelog.md:1-200]()

---

# Page: Server Architecture

# Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Barrier.cc](src/Barrier.cc)
- [src/Barrier.hh](src/Barrier.hh)
- [src/Barrier_TEST.cc](src/Barrier_TEST.cc)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Server.cc](src/Server.cc)
- [src/ServerConfig.cc](src/ServerConfig.cc)
- [src/ServerPrivate.cc](src/ServerPrivate.cc)
- [src/ServerPrivate.hh](src/ServerPrivate.hh)
- [src/Server_TEST.cc](src/Server_TEST.cc)
- [src/SimulationRunner.cc](src/SimulationRunner.cc)
- [src/SimulationRunner.hh](src/SimulationRunner.hh)
- [src/SimulationRunner_TEST.cc](src/SimulationRunner_TEST.cc)
- [src/SystemInternal.hh](src/SystemInternal.hh)
- [src/SystemManager.cc](src/SystemManager.cc)
- [src/SystemManager.hh](src/SystemManager.hh)
- [src/SystemManager_TEST.cc](src/SystemManager_TEST.cc)
- [tutorials/server_config.md](tutorials/server_config.md)

</details>



This page documents the server-side architecture of gz-sim: specifically the `Server`, `ServerConfig`, `ServerPrivate`, `SimulationRunner`, and `SystemManager` classes, and how they coordinate the simulation lifecycle. It covers startup, SDF loading, asset download, transport setup, the main run loop, and system execution ordering.

For the Entity-Component-System concepts that these classes operate on, see page [Core Concepts](#1.2). For the detailed per-step simulation loop and system priority ordering, see [Simulation Loop and Systems](#3.3). For the `SystemManager` and `SystemLoader` plugin internals, see [System Plugin Loading](#3.4). For the physics integration and level loading, see [Physics System](#4).

---

## Class Ownership

The server side of gz-sim is structured around three major ownership layers. The public-facing `Server` class owns a `ServerPrivate` (via PIMPL), which owns a vector of `SimulationRunner` objects—one per SDF world. Each `SimulationRunner` directly owns the `EntityComponentManager`, `EventManager`, `SystemManager`, and `LevelManager` for its world.

**Server object ownership diagram**

```mermaid
graph TD
    Server["Server\n(src/Server.cc)"]
    ServerPrivate["ServerPrivate\n(src/ServerPrivate.hh)"]
    SystemLoader["SystemLoader\n(shared_ptr)"]
    SimRunner1["SimulationRunner\n(world 0)"]
    SimRunnerN["SimulationRunner\n(world N)"]
    ECM["EntityComponentManager"]
    InitECM["initialEntityCompMgr\n(snapshot for reset)"]
    EventMgr["EventManager"]
    SystemMgr["SystemManager"]
    LevelMgr["LevelManager"]
    NetworkMgr["NetworkManager\n(optional)"]
    ParamsReg["ParametersRegistry"]
    TransportNode["transport::Node\n(namespaced /world/W)"]

    Server -->|"unique_ptr (PIMPL)"| ServerPrivate
    ServerPrivate -->|"shared_ptr"| SystemLoader
    ServerPrivate -->|"unique_ptr vector"| SimRunner1
    ServerPrivate -->|"unique_ptr vector"| SimRunnerN

    SimRunner1 --> ECM
    SimRunner1 --> InitECM
    SimRunner1 --> EventMgr
    SimRunner1 -->|"unique_ptr"| SystemMgr
    SimRunner1 -->|"unique_ptr"| LevelMgr
    SimRunner1 -->|"unique_ptr"| NetworkMgr
    SimRunner1 -->|"unique_ptr"| ParamsReg
    SimRunner1 -->|"unique_ptr"| TransportNode

    SystemMgr -->|"borrows ptr"| ECM
    SystemMgr -->|"borrows ptr"| EventMgr
    LevelMgr -->|"borrows ptr"| SimRunner1
```

Sources: [src/SimulationRunner.hh:73-597](), [src/ServerPrivate.hh:63-260](), [src/Server.cc:43-141]()

---

## ServerConfig

`ServerConfig` ([src/ServerConfig.cc]()) is a plain configuration value object passed to the `Server` constructor. It has no behavior of its own; it just holds settings that drive startup.

| Setting | Method | Default | Purpose |
|---|---|---|---|
| SDF file path | `SetSdfFile` / `SdfFile` | `""` | Load world from `.sdf` file |
| SDF string | `SetSdfString` / `SdfString` | `""` | Load world from inline SDF |
| SDF root object | `SetSdfRoot` / `SdfRoot` | `nullopt` | Load from pre-parsed `sdf::Root` |
| Update rate (Hz) | `SetUpdateRate` / `UpdateRate` | unset | Override physics RTF-based period |
| Initial sim time | `SetInitialSimTime` | `0` | Epoch offset in seconds |
| Use levels | `SetUseLevels` | `false` | Enable dynamic level loading |
| Log record | `SetUseLogRecord` | `false` | Enable state recording |
| Log record path | `SetLogRecordPath` | `~/.gz/sim/log/<timestamp>` | Record output directory |
| Log playback path | `SetLogPlaybackPath` | `""` | Playback from directory |
| Log record compress | `SetLogRecordCompressPath` | `""` | Compress output to `.zip` |
| Physics engine | `SetPhysicsEngine` | `""` (DART) | Plugin filename override |
| Render engine server | `SetRenderEngineServer` | `""` (OGRE2) | Plugin filename override |
| Network role | `SetNetworkRole` | `""` | `primary` or `secondary` for distributed sim |
| Network secondaries | `SetNetworkSecondaries` | `0` | Expected secondary count |
| Resource cache | `SetResourceCache` | `""` | Local Fuel cache directory |
| Plugins | `AddPlugin` | `{}` | Extra plugins to attach to named entities |
| Seed | `SetSeed` | `0` | Random seed |
| Wait for assets | `SetWaitForAssets` | `true` | Block until Fuel downloads complete |
| SDF error behavior | `SetBehaviorOnSdfErrors` | `EXIT_IMMEDIATELY` | `EXIT_IMMEDIATELY` or `CONTINUE_LOADING` |

`ServerConfig::PluginInfo` stores `(entityName, entityType, sdf::Plugin)`. It is used by `SimulationRunner::LoadServerPlugins` to match loaded entities by name/type and attach extra system plugins defined outside the SDF.

Sources: [src/ServerConfig.cc:161-309](), [src/Server_TEST.cc:63-97]()

---

## Server Startup Sequence

**Server construction sequence**

```mermaid
sequenceDiagram
    participant Caller
    participant Server as "Server\n(Server.cc)"
    participant SP as "ServerPrivate\n(ServerPrivate.cc)"
    participant SDF as "sdf::Root"
    participant SR as "SimulationRunner"

    Caller->>Server: "Server(ServerConfig)"
    Server->>SP: "construct ServerPrivate"
    Server->>SP: "LoadSdfRootHelper(cfg, sdfRoot)"
    Note over SP: "Parses kSdfFile, kSdfString,\nkSdfRoot, or kNone (empty world)"
    SP-->>Server: "sdf::Root"

    Server->>SP: "AddRecordPlugin (if UseLogRecord)"
    Note over SP: "Removes any existing log plugin\nfrom SDF, re-adds from config"

    Server->>SP: "Clear models/actors/lights from sdfRoot\n(so initial runners are empty)"
    Server->>SP: "CreateSimulationRunners(sdfRoot)"
    Note over SP: "One SimulationRunner per world\n_createEntities=false"

    SP->>SR: "SimulationRunner(world, systemLoader, config, false)"
    Note over SR: "Sets up transport, SystemManager,\nLevelManager. No entities yet."

    Server->>SP: "SetupTransport()"
    Note over SP: "Advertises /gazebo/worlds,\nresource_paths services,\n/server_control"

    Server->>SP: "DownloadAssets(config)"
    Note over SP: "Background thread re-parses SDF\nwith Fuel downloads enabled.\nCalls runner->SetWorldSdf() and\nrunner->SetCreateEntities()"
    Note over SP: "If WaitForAssets=true, blocks here\nand calls runner->CreateEntities()"
```

Sources: [src/Server.cc:43-141](), [src/ServerPrivate.cc:324-348](), [src/ServerPrivate.cc:351-433](), [src/ServerPrivate.cc:769-858]()

### SDF Source Resolution

`ServerPrivate::LoadSdfRootHelper` handles four source types from `ServerConfig::SourceType`:

- `kSdfRoot` — clones the pre-built `sdf::Root` directly.
- `kSdfString` — calls `sdf::Root::LoadSdfString`.
- `kSdfFile` — calls `sdf::Root::Load`. If the file contains only a model (not a world), it wraps it in a default `"default"` world.
- `kNone` — creates an empty `"default"` world.

In all cases, `sdf::Root::ResolveAutoInertials` is called after load, and a custom `MeshInertiaCalculator` is registered for mesh-based inertia computation.

Sources: [src/ServerPrivate.cc:639-766]()

---

## SimulationRunner Construction

Each `SimulationRunner` is constructed with an `sdf::World`, a shared `SystemLoaderPtr`, and a `ServerConfig`. The constructor performs the following setup in order:

1.  **World name validation** — converts the world name to a valid transport topic string. [src/SimulationRunner.cc:154-160]()
2.  **Physics parameters** — reads `MaxStepSize` and `RealTimeFactor` from the first `sdf::Physics` profile to set `stepSize` and `updatePeriod`. [src/SimulationRunner.cc:168-216]()
3.  **ParametersRegistry** — creates a `gz::transport::parameters::ParametersRegistry` namespaced under `world/<worldName>`. [src/SimulationRunner.cc:163-166]()
4.  **Transport node** — creates a `transport::Node` with namespace `/world/<worldName>` (or prefixed by `networkMgr->Namespace()` in distributed mode). [src/SimulationRunner.cc:264-274]()
5.  **SystemManager** — instantiated with the shared `SystemLoader`, pointers to `entityCompMgr` and `eventMgr`, the namespace, and the parameters registry. [src/SimulationRunner.cc:218-225]()
6.  **Event connections** — connects `events::Pause`, `events::Stop`, and `events::LoadSdfPlugins` to member callbacks. [src/SimulationRunner.cc:329-349]()
7.  **NetworkManager** — if `ServerConfig::UseDistributedSimulation()` is true, calls `NetworkManager::Create(...)`. [src/SimulationRunner.cc:227-262]()
8.  **LevelManager** — created with `ServerConfig::UseLevels()`. [src/SimulationRunner.cc:321-327]()
9.  **Entity creation** — if `_createEntities=true`, calls `SetWorldSdf`, `SetCreateEntities`, and `CreateEntities`. When called from `ServerPrivate::CreateSimulationRunners`, `_createEntities=false` to defer entity creation until after asset download. [src/SimulationRunner.cc:351-360]()
10. **Transport advertisement** — advertises `control`, `control/state`, `playback/control`, `gui/info`, and `generate_world_sdf` services. [src/SimulationRunner.cc:276-319]()

For more details, see [Server and SimulationRunner](#3.1).

Sources: [src/SimulationRunner.cc:108-320]()

### RTF and Update Period Calculation

The update period is derived as `period = stepSize / desiredRtf`. This wall-clock period governs how frequently `Run` ticks the simulation. If `desiredRtf < 1e-9`, `updatePeriod` is set to `0ms` (run as fast as possible).

```
RTF = sim_time / real_time
    = (step_size * sim_iterations) / (period * iterations)
    = step_size / period    (when not paused)
→ period = step_size / RTF
```

Sources: [src/SimulationRunner.cc:136-177]()

---

## Transport Services and Topics

### Server-Level (ServerPrivate)

| Topic / Service | Direction | Handler | Message Type |
|---|---|---|---|
| `/gazebo/worlds` | service | `WorldsService` | `msgs::StringMsg_V` |
| `/gazebo/resource_paths/add` | service | `AddResourcePathsService` | `msgs::StringMsg_V` |
| `/gazebo/resource_paths/get` | service | `ResourcePathsService` | `msgs::StringMsg_V` |
| `/gazebo/resource_paths/resolve` | service | `ResourcePathsResolveService` | `msgs::StringMsg → msgs::StringMsg` |
| `/gazebo/resource_paths` | publisher | (path notifications) | `msgs::StringMsg_V` |
| `/server_control` | service | `ServerControlService` | `msgs::ServerControl → msgs::Boolean` |

Sources: [src/ServerPrivate.cc:351-433]()

### World-Level (SimulationRunner)

All topics are under the namespace `/world/<worldName>/` unless prefixed by a network namespace.

| Topic / Service | Direction | Handler | Message Type |
|---|---|---|---|
| `control` | service | `OnWorldControl` | `msgs::WorldControl → msgs::Boolean` |
| `control/state` | service | `OnWorldControlState` | `msgs::WorldControlState → msgs::Boolean` |
| `playback/control` | service | `OnPlaybackControl` | `msgs::LogPlaybackControl → msgs::Boolean` |
| `gui/info` | service | `GuiInfoService` | `msgs::GUI` |
| `generate_world_sdf` | service | `GenerateWorldSdf` | `msgs::SdfGeneratorConfig → msgs::StringMsg` |
| `stats` | publisher (10 Hz) | `PublishStats` | `msgs::WorldStatistics` |
| `/stats` | publisher (fallback) | `PublishStats` | `msgs::WorldStatistics` |
| `clock` | publisher | `PublishStats` | `msgs::Clock` |
| `/clock` | publisher (fallback) | `PublishStats` | `msgs::Clock` |

Sources: [src/SimulationRunner.cc:276-319]()

### SystemManager-Level

| Topic / Service | Direction | Handler | Message Type |
|---|---|---|---|
| `entity/system/add` | service | `EntitySystemAddService` | dynamic plugin load |
| `system/info` | service | `EntitySystemInfoService` | plugin info query |

Sources: [src/SystemManager.cc:37-60]()

---

## The Run Loop

`Server::Run(blocking, iterations, paused)` sets the initial pause state on all runners, then calls `ServerPrivate::Run`. For a single-world simulation, it calls `runner->Run(iterations)` directly. For multiple worlds, it uses a `common::WorkerPool` to run each `SimulationRunner::Run` in parallel.

**SimulationRunner::Run main loop**

```mermaid
flowchart TD
    A["Run(iterations)"]
    B["Initialize NetworkManager\n(if distributed)"]
    C["Secondary? → sleep until stop"]
    D["Start realTimeWatch"]
    E["Advertise stats, clock publishers"]
    F["Wait for entity creation\n(if iterations > 0)"]
    G["Loop: running && iterations not reached"]
    H["CreateEntities()\n(if createEntities flag set)"]
    I["UpdatePhysicsParams()\n(apply PhysicsCmd component)"]
    J["UpdateCurrentInfo()\n(advance simTime, compute RTF)"]
    K["ResetTo(initialEntityCompMgr)\n(if resetInitiated)"]
    L["Step(currentInfo)"]
    M["Sleep / busy-wait\nto meet updatePeriod"]
    N["running = false"]

    A --> B
    B -->|"IsSecondary"| C
    B -->|"IsPrimary or no network"| D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
    J --> K
    K --> L
    L --> M
    M --> G
    G -->|"done"| N
```

For more details, see [Server and SimulationRunner](#3.1).

Sources: [src/SimulationRunner.cc:704-958]()

### Timing Strategy

The run loop uses a hybrid sleep/busy-wait strategy. For each iteration when not paused:

1.  A `sleepTarget = nextUpdateTime - 200µs` threshold is computed.
2.  `std::this_thread::sleep_until(sleepTarget)` covers the bulk of the wait.
3.  A spin loop handles the final 200µs for precision, avoiding CPU C-state wake-up latency.
4.  `nextUpdateTime` is advanced by `updatePeriod`; if it falls behind `now`, it resets to `now + updatePeriod`.

When paused, the loop sleeps for 1ms per iteration and reschedules `nextUpdateTime` to the near future to avoid RTF spike on unpause.

Sources: [src/SimulationRunner.cc:904-952]()

---

## The Step Function

`SimulationRunner::Step(UpdateInfo)` is the single-step entry point called each iteration. It sequences all per-step operations in a fixed order.

**Step sequence**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner::Step"
    participant SR2 as "SimulationRunner"
    participant LM as "LevelManager"
    participant SM as "SystemManager"
    participant ECM as "EntityComponentManager"

    SR->>SR2: "ProcessNewWorldControlState()"
    SR->>SR2: "PublishStats()"
    SR->>LM: "UpdateLevelsState()"
    SR->>SR2: "ProcessSystemQueue()\n(ActivatePendingSystems + rebuild worker threads)"
    SR->>SR2: "ProcessRecreateEntitiesRemove()"
    SR->>SM: "ProcessPendingEntitySystems()"
    SR->>SR2: "UpdateSystems()"
    Note over SR2: "PreUpdate → Update → PostUpdate\n(see below)"
    SR->>SR2: "Check run-to-time / pendingSimIterations\n→ SetPaused if needed"
    SR->>SR2: "ProcessMessages()\n(apply buffered WorldControl msgs)"
    SR->>ECM: "ClearNewlyCreatedEntities()"
    SR->>SR2: "ProcessRecreateEntitiesCreate()"
    SR->>SM: "ProcessRemovedEntities(ecm, threadsNeedCleanUp)"
    SR->>ECM: "ProcessRemoveEntityRequests()"
    SR->>ECM: "ClearRemovedComponents()"
    SR->>ECM: "SetAllComponentsUnchanged()\n(if no networkMgr)"
```

For more details, see [Simulation Loop and Systems](#3.3).

Sources: [src/SimulationRunner.cc:961-1043]()

### System Execution and PostUpdate Threading

`SimulationRunner::UpdateSystems` runs the three system phases. If `resetInitiated` is true, it delegates entirely to `SystemManager::Reset`.

**System phases in UpdateSystems**

```mermaid
flowchart TD
    US["UpdateSystems()"]
    R["SystemManager::Reset(info, ecm)\n(if resetInitiated)"]
    PRE["PreUpdate phase\nfor each priority in systemsPreupdate\n  for each system: PreUpdate(info, ecm)"]
    UPD["Update phase\nfor each priority in systemsUpdate\n  for each system: Update(info, ecm)"]
    LOCK["entityCompMgr.LockAddingEntitiesToViews(true)"]
    POST["PostUpdate (parallel)\npostUpdateStartBarrier->Wait()\npostUpdateStopBarrier->Wait()"]
    UNLOCK["entityCompMgr.LockAddingEntitiesToViews(false)"]

    US -->|"resetInitiated"| R
    US -->|"normal"| PRE
    PRE --> UPD
    UPD --> LOCK
    LOCK --> POST
    POST --> UNLOCK
```

### PostUpdate Worker Threads

Each system implementing `ISystemPostUpdate` gets a dedicated worker thread, created in `SimulationRunner::ProcessSystemQueue`. The main thread and all worker threads synchronize on two `Barrier` objects:

-   `postUpdateStartBarrier` — released after PreUpdate+Update finishes; unblocks workers.
-   `postUpdateStopBarrier` — blocks the main thread until all PostUpdate threads complete.

This allows all `PostUpdate` calls to execute in parallel. The main thread releases the Python GIL (if pybind11 is active) before waiting on the start barrier.

When pending systems are added (or systems are removed), `ProcessSystemQueue` tears down existing worker threads, calls `ActivatePendingSystems()`, then rebuilds the thread pool. The thread count is `SystemsPostUpdate().size() + 1` (the +1 accounts for the main thread participating in the barriers).

Sources: [src/SimulationRunner.cc:562-612](), [src/SimulationRunner.cc:615-669]()

### System Priority

`PreUpdate` and `Update` systems are stored in `PrioritizedSystems` — a `std::map<PriorityType, std::vector<S>>` keyed by priority. Systems are iterated in ascending map order (lower priority value = earlier execution). `PostUpdate` is not priority-ordered; all PostUpdate systems run concurrently.

Priority is determined at `ActivatePendingSystems` time in order of preference:

1.  The `<gz:system_priority>` SDF element inside the plugin tag.
2.  The return value of `ISystemConfigurePriority::ConfigurePriority()`.
3.  `System::kDefaultPriority` (0).

Predefined priority constants from [include/gz/sim/System.hh]():

| Constant | Value | Used By |
|---|---|---|
| `kUserCommandsPriority` | -16384 | UserCommands system |
| `kPrePhysicsPriority` | -128 | Controllers before physics |
| `kPhysicsPriority` | -64 | Physics system |
| `kPostPhysicsSensorPriority` | -32 | Sensor systems after physics |
| `kDefaultPriority` | 0 | Most systems |

Sources: [src/SystemManager.cc:105-162](), [include/gz/sim/System.hh:84-130]()

---

## SystemManager

`SystemManager` ([src/SystemManager.hh](), [src/SystemManager.cc]()) manages the lifecycle of all systems attached to a world. It is owned by `SimulationRunner`.

**SystemManager internal state**

```mermaid
graph TD
    SM["SystemManager"]
    pending["pendingSystems\n(list of SystemInternal)\nprotected by pendingSystemsMutex"]
    active["systems\n(vector of SystemInternal)"]
    configure["systemsConfigure\n(vector of ISystemConfigure*)"]
    preupdate["systemsPreupdate\n(map priority→vector ISystemPreUpdate*)"]
    update["systemsUpdate\n(map priority→vector ISystemUpdate*)"]
    postupdate["systemsPostupdate\n(vector of ISystemPostUpdate*)"]
    reset["systemsReset\n(vector of ISystemReset*)"]
    configparam["systemsConfigureParameters\n(vector of ISystemConfigureParameters*)"]

    SM --> pending
    SM --> active
    active --> configure
    active --> preupdate
    active --> update
    active --> postupdate
    active --> reset
    active --> configparam
```

The `AddSystem` methods place a new `SystemInternal` into `pendingSystems`. `ActivatePendingSystems` moves them to `systems` and populates the per-interface vectors. This two-stage design allows new systems to be queued thread-safely between steps.

`SystemInternal` ([src/SystemInternal.hh]()) wraps either a `SystemPluginPtr` (plugin-loaded) or a `shared_ptr<System>` (programmatically added). It caches raw interface pointers (`configure`, `preupdate`, `update`, `postupdate`, `reset`, `configurePriority`, `configureParameters`) obtained via `QueryInterface` or `dynamic_cast`.

For more details, see [System Plugin Loading](#3.4).

Sources: [src/SystemManager.hh:49-270](), [src/SystemInternal.hh:39-145](), [src/SystemManager.cc:244-340]()

### System Configure Call

When `AddSystemImpl` is called and `entityCompMgr` and `eventMgr` are available, the system's `ISystemConfigure::Configure(entity, sdf, ecm, eventMgr)` is called immediately (before the system moves to the pending queue). `ISystemConfigureParameters::ConfigureParameters(registry, ecm)` is also called at that point if implemented.

Sources: [src/SystemManager.cc:261-340]()

---

## Multi-World Support

`ServerPrivate` creates one `SimulationRunner` per world found in the `sdf::Root`. For a single runner, `ServerPrivate::Run` calls `runner->Run()` directly on the calling thread. For multiple runners, it uses a `common::WorkerPool` initialized with 2 threads, submitting each runner as a work item and blocking until all complete.

Each runner advertises its own namespaced transport services under `/world/<worldName>/…`, so multiple worlds coexist without topic collision. The `/gazebo/worlds` service returns all world names.

Sources: [src/ServerPrivate.cc:155-230](), [src/ServerPrivate.cc:324-348]()

---

## Reset

`SimulationRunner::Reset` triggers a simulation reset in two ways depending on depth:

1.  **ECM reset** — `currentInfo` is rewound and `resetInitiated` is set to `true`. On the next call to `UpdateSystems`, `SystemManager::Reset(info, ecm)` is called instead of the normal phase sequence. The ECM is restored to `initialEntityCompMgr` (the snapshot captured right after the first `CreateEntities()`). [src/SimulationRunner.cc:329-349](), [src/SimulationRunner.cc:869-874]()

2.  **System reset** — For each system in `SystemManager`:
    -   If it implements `ISystemReset`, its `Reset(info, ecm)` method is called and the system is re-added to `pendingSystems`.
    -   Otherwise, if it was loaded from a plugin, the plugin is reloaded fresh.
    -   In-memory systems (not from a plugin) without `ISystemReset` are left unchanged and a warning is emitted.

Sources: [src/SystemManager.cc:177-241]()

---

## Distributed Simulation

When `ServerConfig::UseDistributedSimulation()` returns true (i.e., `networkRole` is non-empty), `SimulationRunner` creates a `NetworkManager` via `NetworkManager::Create(...)`.

-   A **primary** runner drives simulation steps by calling `NetworkManagerPrimary::Step(currentInfo)` instead of `this->Step(currentInfo)` directly.
-   **Secondary** runners call `networkMgr->Handshake()`, then sleep in a `while(!stopReceived)` loop; the primary drives them via transport messages.

The `namespace` prefix for all transport topics on a secondary is prepended with `networkMgr->Namespace()` to avoid collision with the primary.

For full details see page [Distributed Simulation](#3.5).

Sources: [src/SimulationRunner.cc:227-262](), [src/SimulationRunner.cc:720-738](), [src/SimulationRunner.cc:879-889]()

---

# Page: Server and SimulationRunner

# Server and SimulationRunner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Server.cc](src/Server.cc)
- [src/ServerConfig.cc](src/ServerConfig.cc)
- [src/ServerPrivate.cc](src/ServerPrivate.cc)
- [src/ServerPrivate.hh](src/ServerPrivate.hh)
- [src/Server_TEST.cc](src/Server_TEST.cc)
- [src/SimulationRunner.cc](src/SimulationRunner.cc)
- [src/SimulationRunner.hh](src/SimulationRunner.hh)
- [src/SimulationRunner_TEST.cc](src/SimulationRunner_TEST.cc)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



## Purpose and Scope

This document describes the `Server` and `SimulationRunner` classes, which form the core execution layer of Gazebo Sim. The `Server` provides the public API for starting and controlling simulations, while `SimulationRunner` orchestrates the per-world execution of the Entity-Component-System (ECS) architecture.

For information about the Entity-Component-System pattern and data management, see [Entity-Component Manager](3.2). For details on the three-phase update cycle and system execution, see [Simulation Loop and Systems](3.3). For plugin loading mechanisms, see [System Plugin Loading](3.4).

---

## Architecture Overview

The `Server` and `SimulationRunner` classes work together to manage simulation execution. The `Server` acts as a facade that creates and coordinates one or more `SimulationRunner` instances (one per world), while each `SimulationRunner` handles the actual step-by-step simulation of a single world.

### Server and SimulationRunner Relationship

```mermaid
graph TB
    User["User Application"]
    Server["Server<br/>src/Server.cc"]
    ServerPrivate["ServerPrivate<br/>src/ServerPrivate.cc"]
    ServerConfig["ServerConfig<br/>Configuration"]
    
    Runner1["SimulationRunner<br/>World 1<br/>src/SimulationRunner.cc"]
    Runner2["SimulationRunner<br/>World 2<br/>src/SimulationRunner.cc"]
    
    SystemLoader["SystemLoader<br/>Plugin Loader"]
    
    ECM1["EntityComponentManager<br/>World 1 State"]
    ECM2["EntityComponentManager<br/>World 2 State"]
    
    EventMgr1["EventManager<br/>World 1 Events"]
    EventMgr2["EventManager<br/>World 2 Events"]
    
    SystemMgr1["SystemManager<br/>World 1 Systems"]
    SystemMgr2["SystemManager<br/>World 2 Systems"]
    
    User --> |"Server::Run()"| Server
    Server --> ServerPrivate
    ServerPrivate --> |"stores vector"| Runner1
    ServerPrivate --> |"stores vector"| Runner2
    
    ServerConfig --> |"configures"| Server
    SystemLoader --> |"shared across"| Runner1
    SystemLoader --> |"shared across"| Runner2
    
    Runner1 --> ECM1
    Runner1 --> EventMgr1
    Runner1 --> SystemMgr1
    
    Runner2 --> ECM2
    Runner2 --> EventMgr2
    Runner2 --> SystemMgr2
```

**Sources:** [src/Server.cc:43-141](), [src/ServerPrivate.hh:63-182](), [src/SimulationRunner.hh:76-143]()

---

## Server Class

The `Server` class ([src/Server.cc]()) is the primary public interface for creating and controlling simulations. It handles initialization, configuration, and provides methods to start, stop, and query simulation state.

### Key Responsibilities

| Responsibility | Methods | Description |
|----------------|---------|-------------|
| **Initialization** | `Server(const ServerConfig &)` | Loads SDF, creates `SimulationRunner` instances, sets up transport |
| **Execution Control** | `Run()`, `RunOnce()`, `Stop()` | Start, step, and stop simulation |
| **State Queries** | `Running()`, `Paused()`, `IterationCount()` | Query simulation state per world |
| **Entity Management** | `HasEntity()`, `EntityByName()`, `RequestRemoveEntity()` | Query and manipulate entities |
| **System Management** | `AddSystem()` | Add systems to specific worlds |
| **Configuration** | `SetUpdatePeriod()`, `SetPaused()` | Configure runtime behavior |

**Sources:** [include/gz/sim/Server.hh:116-200](), [src/Server.cc:154-205]()

### Server Initialization Flow

The `Server` constructor initializes the simulation environment, including Python interpreter initialization if `pybind11` is enabled [src/Server.cc:46-62](). It configures a `fuel_tools::FuelClient` for asset management [src/Server.cc:67-70]() and sets up SDF callbacks to resolve resources from Gazebo Fuel [src/Server.cc:78-81]().

```mermaid
sequenceDiagram
    participant User
    participant Server
    participant ServerPrivate
    participant SdfParser["sdf::Root"]
    participant FuelClient["fuel_tools::FuelClient"]
    participant Runner["SimulationRunner"]
    
    User->>Server: Server(ServerConfig)
    Server->>ServerPrivate: Create ServerPrivate
    
    Server->>FuelClient: Configure fuel client
    Server->>SdfParser: setFindCallback(FetchResource)
    
    Note over Server,SdfParser: Initial SDF load (no downloads)
    Server->>ServerPrivate: LoadSdfRootHelper(config, sdfRoot)
    ServerPrivate->>SdfParser: Load SDF file/string
    
    Note over Server,Runner: Create runners without entities
    Server->>ServerPrivate: CreateSimulationRunners(sdfRoot)
    loop For each world in sdfRoot
        ServerPrivate->>Runner: new SimulationRunner(world)
    end
    
    Server->>ServerPrivate: SetupTransport()
    ServerPrivate->>ServerPrivate: Advertise services
    
    Note over Server,FuelClient: Background asset download
    Server->>ServerPrivate: DownloadAssets(config)
    ServerPrivate->>FuelClient: Fetch models/resources
    ServerPrivate->>Runner: SetWorldSdf(updated world)
    ServerPrivate->>Runner: SetCreateEntities()
```

**Sources:** [src/Server.cc:43-141](), [src/ServerPrivate.cc:639-766](), [src/ServerPrivate.cc:324-348](), [src/ServerPrivate.cc:769-844]()

### Server Configuration

The `ServerConfig` class configures the `Server`'s behavior:
- **Source**: SDF file via `SetSdfFile` or SDF string via `SetSdfString` [src/ServerConfig.cc:220-232]().
- **Update Rate**: Target iteration frequency [src/ServerConfig.cc:245-257]().
- **Logging**: Record and playback paths via `SetLogRecordPath` and `SetLogPlaybackPath` [src/ServerConfig.cc:294-331]().
- **Plugins**: System plugins to load at the server level [src/ServerConfig.cc:421-434]().
- **Distributed Simulation**: Network role and secondary counts [src/ServerConfig.cc:437-463]().

**Sources:** [src/ServerConfig.cc:161-530](), [include/gz/sim/ServerConfig.hh]()

---

## SimulationRunner Class

The `SimulationRunner` class ([src/SimulationRunner.cc]()) executes the simulation for a single world. It orchestrates the `EntityComponentManager`, `EventManager`, `SystemManager`, and manages the simulation loop.

### Core Components Managed

```mermaid
graph TB
    SimRunner["SimulationRunner<br/>src/SimulationRunner.cc"]
    
    subgraph "State Management"
        ECM["entityCompMgr<br/>EntityComponentManager"]
        InitialECM["initialEntityCompMgr<br/>Backup for Reset"]
    end
    
    subgraph "Execution Management"
        SysMgr["systemMgr<br/>SystemManager"]
        EventMgr["eventMgr<br/>EventManager"]
        UpdateInfo["currentInfo<br/>UpdateInfo"]
    end
    
    subgraph "Specialized Managers"
        LevelMgr["levelMgr<br/>LevelManager"]
        NetworkMgr["networkMgr<br/>NetworkManager"]
    end
    
    subgraph "Transport"
        Node["node<br/>transport::Node"]
        StatsPub["statsPub<br/>WorldStatistics"]
        ClockPub["clockPub<br/>Clock"]
    end
    
    subgraph "Threading"
        PostThreads["postUpdateThreads<br/>vector<thread>"]
        StartBarrier["postUpdateStartBarrier<br/>Barrier"]
        StopBarrier["postUpdateStopBarrier<br/>Barrier"]
    end
    
    SimRunner --> ECM
    SimRunner --> InitialECM
    SimRunner --> SysMgr
    SimRunner --> EventMgr
    SimRunner --> UpdateInfo
    SimRunner --> LevelMgr
    SimRunner --> NetworkMgr
    SimRunner --> Node
    SimRunner --> StatsPub
    SimRunner --> ClockPub
    SimRunner --> PostThreads
    SimRunner --> StartBarrier
    SimRunner --> StopBarrier
```

**Sources:** [src/SimulationRunner.hh:421-588](), [src/SimulationRunner.cc:107-319]()

### SimulationRunner Initialization

The `SimulationRunner` constructor performs the following steps:
1. **World Configuration**: Extracts world name and physics parameters like `MaxStepSize` and `RealTimeFactor` [src/SimulationRunner.cc:154-183]().
2. **Component Managers**: Creates `EntityComponentManager`, `EventManager`, and `ParametersRegistry` [src/SimulationRunner.cc:163-165]().
3. **System Management**: Creates `SystemManager` with a `SystemLoader` [src/SimulationRunner.cc:230]().
4. **Network Setup**: Initializes `NetworkManagerPrimary` if distributed simulation is enabled [src/SimulationRunner.cc:252-258]().
5. **Level Management**: Creates `LevelManager` for spatial optimization [src/SimulationRunner.cc:245]().
6. **Entity Creation**: Creates world, models, and links from SDF via `SdfEntityCreator` [src/SimulationRunner.cc:219-228]().

**Sources:** [src/SimulationRunner.cc:147-319]()

---

## Simulation Loop Execution

The simulation loop is the heart of `SimulationRunner`, executing systems and advancing simulation time.

### Run Method Architecture

The `Run` method executes a specified number of iterations. If zero, it runs indefinitely until stopped [src/SimulationRunner.cc:703-705]().

```mermaid
graph TB
    Start["SimulationRunner::Run(iterations)"]
    
    Init["Initialize<br/>- Start real time watch<br/>- Create publishers"]
    
    Loop["Main Loop<br/>while running && iterations"]
    
    CreateEnt["CreateEntities()<br/>if pending"]
    
    UpdatePhys["UpdatePhysicsParams()<br/>Handle dynamic physics changes"]
    
    Sleep["Sleep Calculation<br/>- Compute sleep time<br/>- Match update period<br/>- Track offset"]
    
    UpdateInfo["UpdateCurrentInfo()<br/>- Advance sim time<br/>- Update iteration count<br/>- Calculate RTF"]
    
    Network{"Network?"}
    
    NetStep["NetworkManagerPrimary::Step()"]
    DirectStep["SimulationRunner::Step()"]
    
    End["Return true"]
    
    Start --> Init
    Init --> Loop
    Loop --> CreateEnt
    CreateEnt --> UpdatePhys
    UpdatePhys --> Sleep
    Sleep --> UpdateInfo
    UpdateInfo --> Network
    Network -->|Yes| NetStep
    Network -->|No| DirectStep
    NetStep --> Loop
    DirectStep --> Loop
    Loop -->|Done| End
```

**Sources:** [src/SimulationRunner.cc:703-927]()

### Step Method Execution

The `Step()` method executes a single simulation iteration [src/SimulationRunner.cc:930]().

```mermaid
sequenceDiagram
    participant Caller
    participant Runner as SimulationRunner::Step
    participant ECM as EntityComponentManager
    participant LevelMgr as LevelManager
    participant SysMgr as SystemManager
    participant Systems
    
    Caller->>Runner: Step(UpdateInfo)
    
    Note over Runner: Process new world state
    Runner->>Runner: ProcessNewWorldControlState()
    
    Note over Runner: Publish statistics
    Runner->>Runner: PublishStats()
    
    Note over Runner: Update level state
    Runner->>LevelMgr: UpdateLevelsState()
    
    Note over Runner: Handle pending systems
    Runner->>Runner: ProcessSystemQueue()
    Runner->>Runner: ProcessRecreateEntitiesRemove()
    Runner->>SysMgr: ProcessPendingEntitySystems()
    
    Note over Runner,Systems: Execute systems
    Runner->>Runner: UpdateSystems()
    Runner->>SysMgr: SystemsPreUpdate()
    loop For each PreUpdate system
        SysMgr->>Systems: PreUpdate(info, ecm)
    end
    Runner->>SysMgr: SystemsUpdate()
    loop For each Update system
        SysMgr->>Systems: Update(info, ecm)
    end
    Runner->>SysMgr: SystemsPostUpdate()
    Note over Runner: Parallel execution in threads
    loop For each PostUpdate system
        SysMgr->>Systems: PostUpdate(info, ecm)
    end
    
    Note over Runner: Process messages
    Runner->>Runner: ProcessMessages()
    
    Note over Runner: Cleanup
    Runner->>ECM: ClearNewlyCreatedEntities()
    Runner->>Runner: ProcessRecreateEntitiesCreate()
    Runner->>SysMgr: ProcessRemovedEntities()
    Runner->>ECM: ProcessRemoveEntityRequests()
    Runner->>ECM: ClearRemovedComponents()
    Runner->>ECM: SetAllComponentsUnchanged()
```

**Sources:** [src/SimulationRunner.cc:930-1016]()

---

## System Management

`SimulationRunner` delegates system management to the `SystemManager` class but provides interfaces for adding systems dynamically.

### Adding Systems at Runtime

Systems can be added to a running simulation via `AddSystem` [src/SimulationRunner.cc:540-559](). These are queued and activated at the beginning of the next simulation cycle [src/SimulationRunner.cc:561-611]().

### PostUpdate Thread Management

`SimulationRunner` uses worker threads for parallel `PostUpdate` execution to improve performance [src/SimulationRunner.cc:576-611]().

**Thread Synchronization**:
`SimulationRunner` uses `Barrier` objects to synchronize the main thread with `PostUpdate` worker threads [src/SimulationRunner.cc:652-667]().

**Sources:** [src/SimulationRunner.cc:561-611](), [src/SimulationRunner.cc:652-667]()

---

## Multi-World Support

The `Server` can manage multiple worlds simultaneously, creating one `SimulationRunner` per world [src/ServerPrivate.cc:84-88]().

### Multi-Runner Execution

If multiple worlds are present, the `Server` uses a `common::WorkerPool` to run them in parallel [src/ServerPrivate.cc:206-224]().

```mermaid
graph TB
    ServerRun["ServerPrivate::Run(iterations)"]
    
    CheckRunners{"simRunners.size()"}
    
    SingleRunner["Single Runner Path<br/>simRunners[0]->Run(iterations)"]
    
    MultiRunner["Multi-Runner Path<br/>Use WorkerPool"]
    
    InitPool["workerPool.emplace(2)"]
    
    AddWork["For each runner:<br/>workerPool->AddWork(runner->Run)"]
    
    Wait["workerPool->WaitForResults()"]
    
    ServerRun --> CheckRunners
    CheckRunners -->|"== 1"| SingleRunner
    CheckRunners -->|"> 1"| MultiRunner
    
    MultiRunner --> InitPool
    InitPool --> AddWork
    AddWork --> Wait
```

**Sources:** [src/ServerPrivate.cc:200-230]()

---

## Transport and Services

`SimulationRunner` advertises several transport topics and services for runtime control and monitoring.

### Published Topics

| Topic | Message Type | Purpose |
|-------|--------------|---------|
| `/world/{world}/stats` | `msgs::WorldStatistics` | Simulation statistics (RTF, iterations, time) [src/SimulationRunner.cc:743-774]() |
| `/world/{world}/clock` | `msgs::Clock` | Simulation and real time [src/SimulationRunner.cc:776-800]() |

### Advertised Services

| Service | Request | Response | Purpose |
|---------|---------|----------|---------|
| `/world/{world}/control` | `msgs::WorldControl` | `msgs::Boolean` | Play, pause, step, reset [src/SimulationRunner.cc:275-279]() |
| `/world/{world}/generate_world_sdf` | `msgs::SdfGeneratorConfig` | `msgs::StringMsg` | Generate SDF from state [src/SimulationRunner.cc:314-318]() |

**Sources:** [src/SimulationRunner.cc:275-318](), [src/SimulationRunner.cc:743-819]()

---

## Time Management

`SimulationRunner` manages simulation time advancement and wall-clock synchronization.

### Time Tracking Components

| Component | Type | Purpose |
|-----------|------|---------|
| `currentInfo.simTime` | `chrono::duration` | Current simulation time [src/SimulationRunner.cc:221]() |
| `stepSize` | `chrono::duration` | Sim time per step [src/SimulationRunner.cc:178-180]() |
| `updatePeriod` | `chrono::duration` | Target wall-clock time between steps [src/SimulationRunner.cc:214-216]() |

**Sources:** [src/SimulationRunner.cc:154-221](), [src/SimulationRunner.hh:456-526]()

### RTF Calculation

The real-time factor (RTF) is calculated by comparing the simulation time advancement against the wall-clock time elapsed during a step [src/SimulationRunner.cc:328-401]().

**Sources:** [src/SimulationRunner.cc:328-401]()

---

# Page: Entity-Component Manager

# Entity-Component Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Migration.md](Migration.md)
- [include/gz/sim/Joint.hh](include/gz/sim/Joint.hh)
- [include/gz/sim/Light.hh](include/gz/sim/Light.hh)
- [include/gz/sim/System.hh](include/gz/sim/System.hh)
- [include/gz/sim/World.hh](include/gz/sim/World.hh)
- [include/gz/sim/comms/MsgManager.hh](include/gz/sim/comms/MsgManager.hh)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [include/gz/sim/components/Model.hh](include/gz/sim/components/Model.hh)
- [include/gz/sim/components/World.hh](include/gz/sim/components/World.hh)
- [include/gz/sim/detail/EntityComponentManager.hh](include/gz/sim/detail/EntityComponentManager.hh)
- [include/gz/sim/gui/Gui.hh](include/gz/sim/gui/Gui.hh)
- [python/src/gz/sim/Joint.cc](python/src/gz/sim/Joint.cc)
- [python/src/gz/sim/Joint.hh](python/src/gz/sim/Joint.hh)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/Joint.cc](src/Joint.cc)
- [src/Joint_TEST.cc](src/Joint_TEST.cc)
- [src/World.cc](src/World.cc)
- [src/gui/plugins/plotting/Plotting.cc](src/gui/plugins/plotting/Plotting.cc)
- [src/gui/plugins/plotting/Plotting.hh](src/gui/plugins/plotting/Plotting.hh)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)
- [test/worlds/gpu_lidar.sdf](test/worlds/gpu_lidar.sdf)

</details>



The `EntityComponentManager` class (defined in [src/EntityComponentManager.cc:51-51]()) is the core implementation of the Entity-Component-System (ECS) architecture in Gazebo Simulator. It manages all simulation data through a centralized data structure that stores entities, components, and their relationships.

## Class Structure and Internal Data

The `EntityComponentManager` uses a private implementation pattern with `EntityComponentManagerPrivate` containing the actual data structures:

**EntityComponentManager Internal Data Structures**
```mermaid
graph TB
    ECM["EntityComponentManager"] --> DataPtr["EntityComponentManagerPrivate<br>dataPtr"]
    
    DataPtr --> EntityData["Entity Management"]
    DataPtr --> ComponentData["Component Storage"]
    DataPtr --> ChangeTracking["Change Tracking"]
    DataPtr --> ViewSystem["View System"]
    
    EntityData --> entities["entities: EntityGraph<br>Parent-child relationships"]
    EntityData --> entityCount["entityCount: uint64_t<br>Counter for entity IDs"]
    EntityData --> newlyCreatedEntities["newlyCreatedEntities<br>unordered_set&lt;Entity&gt;"]
    EntityData --> toRemoveEntities["toRemoveEntities<br>unordered_set&lt;Entity&gt;"]
    
    ComponentData --> componentStorage["componentStorage<br>map&lt;Entity, vector&lt;BaseComponent*&gt;&gt;"]
    ComponentData --> componentTypeIndex["componentTypeIndex<br>map&lt;Entity, map&lt;TypeId, size_t&gt;&gt;"]
    ComponentData --> createdCompTypes["createdCompTypes<br>unordered_set&lt;ComponentTypeId&gt;"]
    
    ChangeTracking --> oneTimeChangedComponents["oneTimeChangedComponents<br>unordered_map&lt;TypeId, unordered_set&lt;Entity&gt;&gt;"]
    ChangeTracking --> periodicChangedComponents["periodicChangedComponents<br>unordered_map&lt;TypeId, unordered_set&lt;Entity&gt;&gt;"]
    ChangeTracking --> modifiedComponents["modifiedComponents<br>unordered_set&lt;Entity&gt;"]
    
    ViewSystem --> views["views<br>map&lt;ComponentTypeKey, BaseView*&gt;"]
    ViewSystem --> descendantCache["descendantCache<br>map&lt;Entity, set&lt;Entity&gt;&gt;"]
```

Sources:
- [src/EntityComponentManager.cc:51-165]()
- [src/EntityComponentManager.cc:153-160]()

## Entity Management

Entities are represented as `uint64_t` identifiers (defined as `Entity` type). They are lightweight keys with no inherent behavior or data. The `EntityGraph` (defined in [src/EntityComponentManager.cc:148-148]()) maintains the hierarchy of these entities.

### Entity Creation

The `CreateEntity()` method creates a new entity through the following process:

**Entity Creation Flow**
```mermaid
sequenceDiagram
    participant API as "Client Code"
    participant ECM as "EntityComponentManager"
    participant Priv as "EntityComponentManagerPrivate"
    participant Graph as "entities: EntityGraph"
    
    API->>ECM: CreateEntity()
    ECM->>Priv: ++entityCount
    Note over Priv: entityCount = new entity ID
    ECM->>Priv: CreateEntityImplementation(entity)
    
    Priv->>Graph: AddVertex(entity_name, entity, entity)
    Priv->>Priv: Lock entityCreatedMutex
    Priv->>Priv: newlyCreatedEntities.insert(entity)
    Priv->>Priv: componentStorage[entity] = empty vector
    Priv->>Priv: componentTypeIndex[entity] = empty map
    
    ECM-->>API: Return entity ID
```

Sources:
- [src/EntityComponentManager.cc:57-57]()
- [src/EntityComponentManager.cc:148-148]()
- [src/EntityComponentManager.cc:163-163]()

### Entity Removal

Entity removal is a two-phase process to maintain consistency during the simulation loop. Systems request removal via `RequestRemoveEntity`, and the ECM processes these requests at specific synchronization points.

**Entity Removal Process**
```mermaid
sequenceDiagram
    participant Sys as "System Plugin"
    participant ECM as "EntityComponentManager"
    participant Priv as "EntityComponentManagerPrivate"
    
    Note over Sys,Priv: Phase 1: Request Removal
    Sys->>ECM: RequestRemoveEntity(entity, recursive)
    
    alt recursive == true
        ECM->>Priv: InsertEntityRecursive(entity, tmpSet)
        Note over Priv: Recursively add entity<br>and all descendants
    else recursive == false
        ECM->>Priv: tmpSet.insert(entity)
    end
    
    ECM->>Priv: Lock entityRemoveMutex
    ECM->>Priv: toRemoveEntities.insert(tmpSet)
    
    Note over Sys,Priv: Phase 2: Process Removals
    ECM->>ECM: ProcessRemoveEntityRequests()
    
    loop For each entity in toRemoveEntities
        ECM->>Priv: entities.RemoveVertex(entity)
        ECM->>Priv: componentStorage.erase(entity)
    end
    
    ECM->>Priv: toRemoveEntities.clear()
```

Sources:
- [src/EntityComponentManager.cc:63-71]()
- [src/EntityComponentManager.cc:166-166]()
- [src/EntityComponentManager_TEST.cc:98-101]()

## Component Storage Architecture

Components are stored using a two-level indexing system for efficient access. The primary storage uses a map of entities to vectors of base component pointers, while a type index maps component type IDs to their positions in those vectors. Components are registered via the `GZ_SIM_REGISTER_COMPONENT` macro [src/EntityComponentManager_TEST.cc:53-54]().

### Component Creation

Components are instantiated via the `components::Factory` [include/gz/sim/components/Factory.hh:47-61]().

**CreateComponent Method Flow**
```mermaid
sequenceDiagram
    participant API as "Client Code"
    participant ECM as "EntityComponentManager"
    participant Factory as "components::Factory"
    participant Storage as "componentStorage"
    
    API->>ECM: CreateComponent&lt;T&gt;(entity, data)
    
    ECM->>ECM: Check HasEntity(entity)
    
    ECM->>Factory: Instance()->New(typeId)
    
    alt Component already exists
        ECM->>ECM: Update existing component
    else New component
        ECM->>Storage: componentStorage[entity].push_back(component)
        ECM->>ECM: createdCompTypes.insert(typeId)
        ECM->>ECM: AddModifiedComponent(entity)
    end
```

Sources:
- [src/EntityComponentManager.cc:143-145]()
- [include/gz/sim/detail/EntityComponentManager.hh:93-112]()
- [src/EntityComponentManager_TEST.cc:162-173]()

### Component Access and Modification

The ECM provides template methods for accessing component data. The `Component<T>` method returns a pointer to the component, while `ComponentData<T>` returns an optional of the underlying data type.

| Method | Purpose | Return Type |
|--------|---------|-------------|
| `Component<T>(Entity)` | Get component pointer | `const T*` or `T*` |
| `ComponentData<T>(Entity)` | Get component data | `std::optional<T>` |
| `SetComponentData<T>(Entity, data)` | Update component data | `bool` |

Sources:
- [include/gz/sim/detail/EntityComponentManager.hh:115-135]()
- [include/gz/sim/detail/EntityComponentManager.hh:152-161]()
- [include/gz/sim/detail/EntityComponentManager.hh:164-177]()

## Component State Tracking

The ECM tracks component changes to optimize synchronization (e.g., for `SceneBroadcaster`) and logging.

### Component State Enum

Components are tracked based on their modification frequency:
- **NoChange**: The component has not been modified since the last clear.
- **OneTimeChange**: The component was modified once (e.g., a Name or Static property).
- **PeriodicChange**: The component is modified frequently (e.g., WorldPose).

Sources:
- [src/EntityComponentManager.cc:153-160]()
- [src/EntityComponentManager.cc:115-117]()

### Tracking Maps

| Map | Description |
|-----|-------------|
| `oneTimeChangedComponents` | `unordered_map` of Type IDs to sets of Entities with one-time changes. |
| `periodicChangedComponents` | `unordered_map` of Type IDs to sets of Entities with periodic changes. |
| `modifiedComponents` | `unordered_set` of Entities that have had any component modified. |

Sources:
- [src/EntityComponentManager.cc:153-160]()
- [src/EntityComponentManager.cc:115-117]()

## Views and Iteration

Views provide an efficient way to iterate over entities that possess a specific set of components. The ECM caches these views to avoid repeated graph traversals.

### Iteration Methods

- `Each<Components...>(callback)`: Iterates over all entities matching the component signature.
- `EachNew<Components...>(callback)`: Iterates only over entities created in the current step.
- `EachRemoved<Components...>(callback)`: Iterates over entities marked for removal.

Sources:
- [include/gz/sim/detail/EntityComponentManager.hh:201-224]()
- [src/EntityComponentManager.cc:163-165]()

## Entity Cloning

The `Clone` method creates a deep copy of an entity hierarchy. It handles special component types like joints and links to ensure the new hierarchy is self-consistent, specifically updating link names in joints.

**Cloning Logic**
```mermaid
sequenceDiagram
    participant API as "Client Code"
    participant ECM as "EntityComponentManager"
    participant Priv as "EntityComponentManagerPrivate"
    
    API->>ECM: Clone(originalEntity, ...)
    ECM->>ECM: Recursively create entities
    ECM->>ECM: Clone components
    
    Note over ECM,Priv: Special handling for Joint Link Names
    ECM->>Priv: ClonedJointLinkName&lt;ParentLinkName&gt;(...)
    ECM->>Priv: ClonedJointLinkName&lt;ChildLinkName&gt;(...)
```

Sources:
- [src/EntityComponentManager.cc:139-142]()
- [src/EntityComponentManager.cc:43-45]()

## State Serialization

The ECM supports serializing its state into protobuf messages for network broadcasting and logging. This is primarily used by the `SceneBroadcaster` system.

### Serialization Formats

- `msgs::SerializedStateMap`: A map-based representation of simulation state used for state updates [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-127]().
- `msgs::SerializedEntity`: Individual entity data including components [src/EntityComponentManager.cc:99-101]().

Sources:
- [src/EntityComponentManager.cc:99-110]()
- [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-127]()

## Thread Safety

The ECM uses mutexes to protect internal data structures during concurrent access, specifically for entity creation and removal.

| Mutex | Protected Data |
|-------|----------------|
| `entityCreatedMutex` | `newlyCreatedEntities` |
| `entityRemoveMutex` | `toRemoveEntities` |

Sources:
- [src/EntityComponentManager.cc:169-169]()
- [src/EntityComponentManager.cc:180-180]()

---

# Page: Simulation Loop and Systems

# Simulation Loop and Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [src/Barrier.cc](src/Barrier.cc)
- [src/Barrier.hh](src/Barrier.hh)
- [src/Barrier_TEST.cc](src/Barrier_TEST.cc)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/Server.cc](src/Server.cc)
- [src/ServerConfig.cc](src/ServerConfig.cc)
- [src/ServerPrivate.cc](src/ServerPrivate.cc)
- [src/ServerPrivate.hh](src/ServerPrivate.hh)
- [src/Server_TEST.cc](src/Server_TEST.cc)
- [src/SimulationRunner.cc](src/SimulationRunner.cc)
- [src/SimulationRunner.hh](src/SimulationRunner.hh)
- [src/SimulationRunner_TEST.cc](src/SimulationRunner_TEST.cc)
- [src/SystemInternal.hh](src/SystemInternal.hh)
- [src/SystemManager.cc](src/SystemManager.cc)
- [src/SystemManager.hh](src/SystemManager.hh)
- [src/SystemManager_TEST.cc](src/SystemManager_TEST.cc)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/server_config.md](tutorials/server_config.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



This page explains the core simulation execution cycle in Gazebo and how systems integrate with it. The simulation loop is responsible for advancing simulation time, executing physics, and running all system plugins at the appropriate times. Systems are the primary extension points that implement simulation functionality such as physics, sensors, and custom behaviors.

For information about the `EntityComponentManager` that systems operate on, see page 3.2. For the plugin loading mechanism (`SystemManager`, `SystemLoader`), see page 3.4. For specific built-in systems such as physics, see page 4.1.

## Simulation Cycle Overview

The simulation cycle in Gazebo follows a structured pattern that advances simulation time and maintains a desired real-time factor. Each cycle includes executing all active systems in a well-defined order, processing entity creation and removal, and handling user commands.

### Execution Sequence

The `SimulationRunner::Step` function is the main entry point for a single simulation iteration. It orchestrates the flow between the `EntityComponentManager` (ECM) and the `SystemManager`.

Title: Simulation Step Sequence
```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant ECM as "EntityComponentManager"
    participant SM as "SystemManager"
    participant Sys as "Systems"
    
    SR->>SR: UpdateCurrentInfo()
    Note over SR: Update sim time, RTF
    SR->>SR: UpdatePhysicsParams()
    Note over SR: Update step size if needed
    SR->>SR: PublishStats()
    Note over SR: Publish clock and stats
    
    SR->>SR: ProcessSystemQueue()
    Note over SR: Load pending plugins
    
    SR->>SM: SystemsPreUpdate()
    SM->>Sys: PreUpdate()
    Sys->>ECM: Read/Write Components
    
    SR->>SM: SystemsUpdate()
    SM->>Sys: Update()
    Sys->>ECM: Read/Write Components
    
    SR->>SR: LockAddingEntitiesToViews(true)
    SR->>SM: SystemsPostUpdate()
    SM->>Sys: PostUpdate()
    Sys->>ECM: Read/Write Components
    SR->>SR: LockAddingEntitiesToViews(false)
    
    SR->>ECM: ClearNewlyCreatedEntities()
    SR->>SR: ProcessRecreateEntitiesCreate()
    SR->>ECM: ProcessRemoveEntityRequests()
    SR->>ECM: ClearRemovedComponents()
    SR->>ECM: SetAllComponentsUnchanged()
```

Sources: [src/SimulationRunner.cc:674-948](), [src/SimulationRunner.hh:112-112]()

### Timing and Real-Time Factor

The simulation maintains a strict timing mechanism to achieve the desired real-time factor (RTF), which is the ratio of simulation time to wall clock time. The simulation cycle calculates the appropriate sleep duration between iterations to maintain the target RTF.

Title: Real-Time Factor Control Loop
```mermaid
flowchart TD
    A["Start Run()"] --> B["Calculate sleep time"]
    B --> C["Sleep if needed"]
    C --> D["UpdateCurrentInfo()"]
    D --> E["Update sim time based on step size"]
    E --> F["Measure real time elapsed"]
    F --> G["Calculate RTF = simTimeDiff / realTimeDiff"]
    G --> H["Step() - Run systems"]
    H --> B
```

The key timing variables include:
- **Step Size**: The duration of simulation time advanced in each step, derived from the SDF physics profile [src/SimulationRunner.cc:168-181]().
- **Update Period**: The target wall clock time between updates, calculated as `stepSize / desiredRtf` [src/SimulationRunner.cc:205-216]().
- **Real Time Factor**: The ratio of simulation time to wall clock time [src/SimulationRunner.cc:183-207]().

Sources: [src/SimulationRunner.cc:168-216](), [src/SimulationRunner.cc:807-830]()

## System Architecture

Systems in Gazebo implement the simulation logic and are executed during the simulation loop. They follow an interface-based architecture that allows systems to hook into different phases of the simulation cycle.

### System Interfaces

Title: ISystem Interface Hierarchy
```mermaid
classDiagram
    class System {
        <<interface>>
    }
    
    class ISystemConfigure {
        <<interface>>
        +Configure(Entity, sdf::Element, EntityComponentManager, EventManager)
    }
    
    class ISystemPreUpdate {
        <<interface>>
        +PreUpdate(UpdateInfo, EntityComponentManager)
    }
    
    class ISystemUpdate {
        <<interface>>
        +Update(UpdateInfo, EntityComponentManager)
    }
    
    class ISystemPostUpdate {
        <<interface>>
        +PostUpdate(UpdateInfo, EntityComponentManager)
    }
    
    class ISystemReset {
        <<interface>>
        +Reset(UpdateInfo, EntityComponentManager)
    }

    class ISystemConfigurePriority {
        <<interface>>
        +ConfigurePriority() PriorityType
    }
    
    System <|-- ISystemConfigure
    System <|-- ISystemPreUpdate
    System <|-- ISystemUpdate
    System <|-- ISystemPostUpdate
    System <|-- ISystemReset
    System <|-- ISystemConfigurePriority
```

Systems implement one or more of these interfaces to hook into different phases of the simulation cycle:

| Interface | Purpose | Typical Use Cases |
|-----------|---------|-------------------|
| `ISystemConfigure` | Initial setup with SDF parameters | Reading parameters, creating resources |
| `ISystemPreUpdate` | Executed before physics update | Setting physics commands, preparing for physics |
| `ISystemUpdate` | Main update, includes physics | Physics calculations, direct state manipulation |
| `ISystemPostUpdate` | Executed after physics | Reading results, publishing sensor data, rendering |
| `ISystemReset` | Called when simulation is reset | Restoring initial state |
| `ISystemConfigurePriority` | Defines execution order | Ensuring Physics runs after controllers |

Sources: [src/SystemManager.cc:115-158](), [src/SystemManager.hh:126-152]()

### System Priority Ordering

Execution order within the `PreUpdate` and `Update` phases is determined by priority. The `SystemManager` stores these systems in a `PrioritizedSystems` map, which is a `std::map<PriorityType, std::vector<S>>` [src/SystemManager.hh:53-56]().

1.  **SDF Priority**: If the `<plugin>` element contains a `<priority>` tag, this value is used [src/SystemManager.cc:120-131]().
2.  **Code Priority**: If no SDF tag is present, the system's `ConfigurePriority()` implementation is called [src/SystemManager.cc:116-119]().
3.  **Default**: If neither is present, `System::kDefaultPriority` (0) is used [src/SystemManager.cc:115-115]().

Sources: [src/SystemManager.cc:105-162](), [src/SystemManager.hh:51-56]()

## System Management

Systems are loaded and managed by the `SystemManager` which is responsible for adding systems to the correct phase and executing them in the right order.

### SimulationRunner driving SystemManager

The `SimulationRunner` holds an instance of `SystemManager` [src/SimulationRunner.hh:204-204](). During each `Step`, it calls `UpdateSystems()` which orchestrates the calls to the `SystemManager`'s prioritized collections.

Title: SimulationRunner to SystemManager Data Flow
```mermaid
flowchart TD
    subgraph SimulationRunner_Step["SimulationRunner::Step"]
        A["UpdateCurrentInfo()"] --> B["ProcessSystemQueue()"]
        B --> C["UpdateSystems()"]
    end

    subgraph UpdateSystems_Flow["SimulationRunner::UpdateSystems"]
        C1["SM::SystemsPreUpdate()"] --> C2["SM::SystemsUpdate()"]
        C2 --> C3["SM::SystemsPostUpdate()"]
    end

    subgraph SystemManager_Entities["SystemManager Internal Maps"]
        D1["systemsPreUpdate: PrioritizedSystems"]
        D2["systemsUpdate: PrioritizedSystems"]
        D3["systemsPostupdate: std::vector"]
    end

    C1 -.-> D1
    C2 -.-> D2
    C3 -.-> D3
```

Sources: [src/SimulationRunner.cc:585-639](), [src/SystemManager.cc:105-162](), [src/SystemManager.hh:126-152]()

### Parallelization of PostUpdate

Gazebo optimizes performance by executing `PostUpdate` systems in parallel if configured via world policies (`parallel_postupdates`) [src/SimulationRunner.cc:232-237](). Sequential execution is used for `PreUpdate` and `Update` to ensure deterministic behavior.

The parallelization is implemented using `common::WorkerPool` and a `Barrier` to synchronize threads before the next step begins [src/SimulationRunner.cc:532-582]().

Sources: [src/SimulationRunner.cc:532-582](), [src/SimulationRunner.cc:623-639]()

## ECM State Cleanup and Lifecycle

Between simulation phases and steps, the `EntityComponentManager` (ECM) state is managed to ensure consistency:

1.  **Component State**: After the `PostUpdate` phase, all components are set to `Unchanged` state via `ECM::SetAllComponentsUnchanged` [src/SimulationRunner.cc:948-948]().
2.  **Removal Processing**: Entity and component removal requests are processed at the end of the step via `ECM::ProcessRemoveEntityRequests` and `ECM::ClearRemovedComponents` [src/SimulationRunner.cc:943-947]().
3.  **View Locking**: During `PostUpdate`, the runner calls `LockAddingEntitiesToViews(true)` to prevent race conditions during parallel execution [src/SimulationRunner.cc:623-639]().

Sources: [src/SimulationRunner.cc:623-639](), [src/SimulationRunner.cc:943-948]()

## Reset Logic

When a simulation reset is triggered, the `SystemManager::Reset` function is called [src/SystemManager.cc:178-180]().

-   If a system implements `ISystemReset`, its `Reset` method is called directly [src/SystemManager.cc:194-205]().
-   If it does not implement `ISystemReset` but was loaded from a plugin, the plugin is destroyed and reloaded from its SDF configuration [src/SystemManager.cc:207-224]().
-   In-memory systems without `ISystemReset` cannot be reset and will persist in their current state [src/SystemManager.cc:210-217]().

Sources: [src/SystemManager.cc:178-258]()

---

# Page: System Plugin Loading

# System Plugin Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gz/sim/Util.hh](include/gz/sim/Util.hh)
- [src/Barrier.cc](src/Barrier.cc)
- [src/Barrier.hh](src/Barrier.hh)
- [src/Barrier_TEST.cc](src/Barrier_TEST.cc)
- [src/SystemInternal.hh](src/SystemInternal.hh)
- [src/SystemLoader.cc](src/SystemLoader.cc)
- [src/SystemLoader_TEST.cc](src/SystemLoader_TEST.cc)
- [src/SystemManager.cc](src/SystemManager.cc)
- [src/SystemManager.hh](src/SystemManager.hh)
- [src/SystemManager_TEST.cc](src/SystemManager_TEST.cc)
- [src/Util.cc](src/Util.cc)
- [src/Util_TEST.cc](src/Util_TEST.cc)
- [test/integration/legacy_default_plugins.cc](test/integration/legacy_default_plugins.cc)
- [tutorials/server_config.md](tutorials/server_config.md)

</details>



This page documents the internals of system plugin loading and lifecycle management in `gz-sim`: specifically how `SystemLoader` discovers and instantiates shared libraries, how `SystemManager` tracks active and pending systems, how the pending-to-active promotion flow resolves execution priorities, and how systems can be loaded at runtime via a transport service. For the broader simulation update loop and what happens once systems are active, see [Simulation Loop and Systems](#3.3). For how to implement a new system plugin, see [Creating System Plugins](#7.7).

---

## Key Classes

| Class | File | Role |
|---|---|---|
| `SystemLoader` | [src/SystemLoader.cc:24-40]() | Discovers shared libraries, instantiates `gz::plugin::PluginPtr` objects |
| `SystemManager` | [src/SystemManager.hh:49-50](), [src/SystemManager.cc:37-60]() | Tracks all systems (pending + active), drives lifecycle, exposes transport services |
| `SystemInternal` | [src/SystemInternal.hh:39-141]() | Wraps a loaded plugin and caches raw pointers to each system interface it implements |
| `System` | [include/gz/sim/System.hh:1-200]() | Base class and all `ISystem*` interface definitions |

**Class Relationship Diagram**

Title: System Plugin Architecture Relationships
```mermaid
graph TD
    SL["SystemLoader\nsrc/SystemLoader.cc"]
    SM["SystemManager\nsrc/SystemManager.hh"]
    SI["SystemInternal\nsrc/SystemInternal.hh"]
    SYS["System\ninclude/gz/sim/System.hh"]
    PL["gz::plugin::Loader\ngz-plugin"]

    SL -->|"uses"| PL
    SL -->|"returns SystemPluginPtr"| SM
    SM -->|"wraps each plugin in"| SI
    SI -->|"holds raw interface ptrs:\nconfigure, preupdate,\nupdate, postupdate, reset"| SYS
```

Sources: [src/SystemLoader.cc:1-305](), [src/SystemManager.hh:1-200](), [src/SystemInternal.hh:1-145](), [include/gz/sim/System.hh:1-200]()

---

## `SystemLoader`: Plugin Discovery and Instantiation

`SystemLoader` (declared in `include/gz/sim/SystemLoader.hh`, implemented in `src/SystemLoader.cc`) is responsible for resolving a plugin filename to a shared library on disk, loading it, and returning a `SystemPluginPtr` (`gz::plugin::PluginPtr`).

### Plugin Search Path Resolution

When `LoadPlugin(const sdf::Plugin &_plugin)` is called, the private helper `InstantiateSystemPlugin` builds a search path list from the following sources in order:

| Source | Detail |
|---|---|
| `GZ_SIM_SYSTEM_PLUGIN_PATH` env var | Set via `pluginPathEnv` field; default value is `"GZ_SIM_SYSTEM_PLUGIN_PATH"` |
| Explicitly added paths | Added via `SystemLoader::AddSystemPluginPath()` |
| `~/.gz/sim/plugins` | User's home directory plugins |
| `gz::sim::getPluginInstallDir()` | The installed plugin directory |

[src/SystemLoader.cc:48-63]()

### Static vs. Dynamic Plugin Loading

`InstantiateSystemPlugin` distinguishes two loading modes based on the `filename` field of the `sdf::Plugin`:

- **Dynamic (shared library):** Uses `common::SystemPaths::FindSharedLibrary` to locate the library, then calls `loader.LoadLib(pathToLib)` followed by `loader.Instantiate(pluginToInstantiate)` on the `gz::plugin::Loader` instance. [src/SystemLoader.cc:137-190]()
- **Static (registry):** If the filename is identified as a static plugin (via `isStaticPlugin(filename)`), the function calls `InstantiateStaticSystemPlugin` which triggers `loader.Instantiate(pluginToInstantiate)` directly against the static plugin registry. [src/SystemLoader.cc:79-116]()

After instantiation, the loader validates that the plugin implements the `System` interface via `HasInterface<System>()` before returning it. [src/SystemLoader.cc:100-113]()

### Deprecated Plugin Name Normalization

`FixDeprecatedPluginName` translates `ignition::gazebo` prefixes to `gz::sim` [src/SystemLoader.cc:66-76](), and `normalizePluginFilename` translates `ignition-gazebo` library names to `gz-sim` [src/Util.cc:205-220](). This ensures backwards compatibility with pre-migration plugin names.

**Plugin Loading Flow**

Title: Plugin Instantiation Logic
```mermaid
flowchart TD
    A["SystemLoader::LoadPlugin\n(sdf::Plugin)"]
    B{"isStaticPlugin\n(filename)?"}
    C["InstantiateStaticSystemPlugin\nloader.Instantiate(name)"]
    D["SystemPaths::FindSharedLibrary\n(filename)"]
    E["loader.LoadLib(pathToLib)"]
    F["loader.Instantiate(pluginName)"]
    G{"HasInterface\n<System>?"}
    H["return SystemPluginPtr"]
    ERR["log error, return nullopt"]

    A --> B
    B -- yes --> C
    B -- no --> D
    D --> E
    E --> F
    C --> G
    F --> G
    G -- yes --> H
    G -- no --> ERR
```

Sources: [src/SystemLoader.cc:66-200](), [src/Util.cc:188-220]()

---

## `SystemInternal`: System Interface Cache

`SystemInternal` (defined in `src/SystemInternal.hh`) wraps either a `SystemPluginPtr` (plugin-loaded) or a `std::shared_ptr<System>` (in-memory). Its constructor uses `QueryInterface` or `dynamic_cast` to detect and cache raw pointers for each interface a system implements.

| Field | Interface | Notes |
|---|---|---|
| `configure` | `ISystemConfigure*` | Called once on startup/add [src/SystemInternal.hh:48]() |
| `configureParameters` | `ISystemConfigureParameters*` | For parameter registry integration [src/SystemInternal.hh:49-50]() |
| `configurePriority` | `ISystemConfigurePriority*` | Provides preferred execution priority [src/SystemInternal.hh:51-52]() |
| `reset` | `ISystemReset*` | Enables optimized simulation resets [src/SystemInternal.hh:53]() |
| `preupdate` | `ISystemPreUpdate*` | Priority-ordered in `systemsPreupdate` [src/SystemInternal.hh:54]() |
| `update` | `ISystemUpdate*` | Priority-ordered in `systemsUpdate` [src/SystemInternal.hh:55]() |
| `postupdate` | `ISystemPostUpdate*` | Not priority-ordered; appended in order [src/SystemInternal.hh:56]() |

Additionally, `SystemInternal` records the `parentEntity` [src/SystemInternal.hh:125]() and the `configureSdf` [src/SystemInternal.hh:137]().

Sources: [src/SystemInternal.hh:39-145]()

---

## `SystemManager`: Lifecycle Management

`SystemManager` (declared in `src/SystemManager.hh`) owns two primary collections:

- **`systems`** — the active list of `SystemInternal` objects. [src/SystemManager.hh:113]()
- **`pendingSystems`** — a staging area protected by `pendingSystemsMutex`. [src/SystemManager.cc:100-102]()

It also maintains phase-specific iterables populated from `systems`:

Title: SystemManager Internal Collections
```mermaid
graph LR
    systems["systems\n(std::vector&lt;SystemInternal&gt;)"]
    cfg["systemsConfigure\n(std::vector&lt;ISystemConfigure*&gt;)"]
    cfgp["systemsConfigureParameters\n(std::vector&lt;ISystemConfigureParameters*&gt;)"]
    rst["systemsReset\n(std::vector&lt;ISystemReset*&gt;)"]
    pre["systemsPreupdate\nPrioritizedSystems&lt;ISystemPreUpdate*&gt;"]
    upd["systemsUpdate\nPrioritizedSystems&lt;ISystemUpdate*&gt;"]
    post["systemsPostupdate\n(std::vector&lt;ISystemPostUpdate*&gt;)"]

    systems --> cfg
    systems --> cfgp
    systems --> rst
    systems --> pre
    systems --> upd
    systems --> post
```

`PrioritizedSystems<S>` is a `std::map<PriorityType, std::vector<S>>` [src/SystemManager.hh:54-56](). This map ordering ensures lower priority values execute first.

Sources: [src/SystemManager.hh:49-160](), [src/SystemManager.cc:105-162]()

---

## Adding a System: `AddSystem` and `AddSystemImpl`

`AddSystem` overloads allow adding systems via `SystemPluginPtr` [src/SystemManager.cc:244-249]() or `std::shared_ptr<System>` [src/SystemManager.cc:252-258]().

Both delegate to `AddSystemImpl`, which:

1. Updates the `components::SystemPluginInfo` component on the entity in the ECM. [src/SystemManager.cc:265-286]()
2. If the system implements `ISystemConfigure`, calls `Configure(entity, sdf, ecm, eventMgr)` **immediately**. [src/SystemManager.cc:290-293]()
3. If the system implements `ISystemConfigureParameters`, calls `ConfigureParameters(registry, ecm)`. [src/SystemManager.cc:296-300]()
4. Appends the `SystemInternal` to `pendingSystems` under `pendingSystemsMutex`. [src/SystemManager.cc:304-308]()

`LoadPlugin` (used during world loading) calls `systemLoader->LoadPlugin(_plugin)` and, if successful, constructs a `SystemInternal` and calls `AddSystemImpl`. [src/SystemManager.cc:63-83]()

---

## `ActivatePendingSystems`: Pending → Active Promotion

`ActivatePendingSystems()` is called by `SimulationRunner` before update steps to move systems from the staging area to the active execution lists. [src/SystemManager.cc:105-162]()

**Priority Resolution Logic:**

1. Default is `System::kDefaultPriority` (0). [src/SystemManager.cc:115]()
2. If the system implements `ISystemConfigurePriority`, `p = system.configurePriority->ConfigurePriority()`. [src/SystemManager.cc:118]()
3. If the plugin's SDF contains `<gz:system_priority>`, it overrides the value. [src/SystemManager.cc:122-131]()

**Activation Flow Diagram**

Title: Pending System Activation Flow
```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant SM as "SystemManager"
    participant SI as "SystemInternal"

    SR->>SM: "ActivatePendingSystems()"
    loop "for each system in pendingSystems"
        SM->>SM: "systems.push_back(system)"
        SM->>SI: "check configurePriority"
        alt "implements ISystemConfigurePriority"
            SI-->>SM: "p = ConfigurePriority()"
        else
            SM->>SM: "p = System::kDefaultPriority"
        end
        SM->>SM: "check configureSdf for kPriorityElementName"
        alt "SDF has gz:system_priority"
            SM->>SM: "p = sdf->Get<PriorityType>()"
        end
        SM->>SM: "insert into systemsPreupdate[p] / systemsUpdate[p]"
        SM->>SM: "append to systemsPostupdate"
    end
    SM->>SM: "pendingSystems.clear()"
    SM-->>SR: "return count"
```

Sources: [src/SystemManager.cc:105-162]()

---

## Dynamic Runtime Loading via Transport

`SystemManager` advertises the following services on a namespaced `gz::transport::Node`:

| Service | Full path | Message types | Purpose |
|---|---|---|---|
| `entity/system/add` | `/world/<W>/entity/system/add` | `msgs::EntityPlugin_V` → `msgs::Boolean` | Load plugins at runtime [src/SystemManager.cc:51-53]() |
| `system/info` | `/world/<W>/system/info` | `msgs::Empty` → `msgs::EntityPlugin_V` | List plugins [src/SystemManager.cc:57-59]() |

The `EntitySystemAddService` enqueues the request into `systemsToAdd` [src/SystemManager.cc:367-379](). The actual loading happens during `ProcessPendingEntitySystems()`, which iterates through the queue and calls `LoadPlugin` for each valid entity. [src/SystemManager.cc:312-348]()

---

## Simulation Reset Behavior

`SystemManager::Reset(const UpdateInfo &_info, EntityComponentManager &_ecm)` handles world resets:

1. Clears `pendingSystems` and all phase-specific lists. [src/SystemManager.cc:181-190]()
2. For each system in `systems`:
   - **If** it implements `ISystemReset`: calls `Reset(_info, _ecm)` and adds to `pendingSystems`. [src/SystemManager.cc:196-204]()
   - **If not**, and it was loaded from a plugin: stores plugin info for reload. [src/SystemManager.cc:219-222]()
3. Clears `systems`. [src/SystemManager.cc:227]()
4. Reloads plugins that didn't implement `Reset` by calling `LoadPlugin`. [src/SystemManager.cc:233-240]()

Sources: [src/SystemManager.cc:178-241]()

---

## System Removal on Entity Deletion

`ProcessRemovedEntities` is called to cleanup systems when their parent entities are deleted from the ECM. It iterates through the active systems and removes any where the `parentEntity` matches an entity marked for removal in the ECM. [src/SystemManager.cc:382-458]()

**Dynamic Add Flow**

Title: Dynamic Plugin Loading Sequence
```mermaid
sequenceDiagram
    participant Client as "External Client\n(transport)"
    participant SM as "SystemManager\n(EntitySystemAddService)"
    participant SR as "SimulationRunner"
    participant SL as "SystemLoader"

    Client->>SM: "/world/W/entity/system/add\n(msgs::EntityPlugin_V)"
    SM->>SM: "systemsToAdd.push_back(req)"
    SM-->>Client: "msgs::Boolean {true}"

    SR->>SM: "ProcessPendingEntitySystems()"
    SM->>SM: "for each req in systemsToAdd"
    SM->>SL: "LoadPlugin(entity, sdf::Plugin)"
    SL-->>SM: "SystemPluginPtr"
    SM->>SM: "AddSystemImpl → pendingSystems"
    SR->>SM: "ActivatePendingSystems()"
```

Sources: [src/SystemManager.cc:312-348](), [src/SystemManager.cc:367-379]()

---

# Page: Distributed Simulation

# Distributed Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/distributed/primary.sh](examples/scripts/distributed/primary.sh)
- [examples/scripts/distributed/secondary.sh](examples/scripts/distributed/secondary.sh)
- [examples/scripts/distributed/standalone.sh](examples/scripts/distributed/standalone.sh)
- [examples/scripts/distributed_levels/primary.sh](examples/scripts/distributed_levels/primary.sh)
- [examples/scripts/distributed_levels/secondary.sh](examples/scripts/distributed_levels/secondary.sh)
- [examples/scripts/distributed_levels/standalone.sh](examples/scripts/distributed_levels/standalone.sh)
- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [src/network/NetworkConfig.cc](src/network/NetworkConfig.cc)
- [src/network/NetworkConfig.hh](src/network/NetworkConfig.hh)
- [src/network/NetworkConfig_TEST.cc](src/network/NetworkConfig_TEST.cc)
- [src/network/NetworkManager.cc](src/network/NetworkManager.cc)
- [src/network/NetworkManager.hh](src/network/NetworkManager.hh)
- [src/network/NetworkManagerPrimary.cc](src/network/NetworkManagerPrimary.cc)
- [src/network/NetworkManagerPrimary.hh](src/network/NetworkManagerPrimary.hh)
- [src/network/NetworkManagerPrivate.hh](src/network/NetworkManagerPrivate.hh)
- [src/network/NetworkManagerSecondary.cc](src/network/NetworkManagerSecondary.cc)
- [src/network/NetworkManagerSecondary.hh](src/network/NetworkManagerSecondary.hh)
- [src/network/NetworkManager_TEST.cc](src/network/NetworkManager_TEST.cc)
- [src/network/NetworkRole.hh](src/network/NetworkRole.hh)
- [src/network/PeerInfo.cc](src/network/PeerInfo.cc)
- [src/network/PeerInfo.hh](src/network/PeerInfo.hh)
- [src/network/PeerTracker.cc](src/network/PeerTracker.cc)
- [src/network/PeerTracker.hh](src/network/PeerTracker.hh)
- [src/network/PeerTracker_TEST.cc](src/network/PeerTracker_TEST.cc)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [test/integration/network_handshake.cc](test/integration/network_handshake.cc)
- [test/test_config.hh.in](test/test_config.hh.in)
- [tools/clang_tidy.sh](tools/clang_tidy.sh)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



This page documents the distributed simulation feature in gz-sim, which allows a single simulation world to be split across multiple processes. It covers the `NetworkManager` class hierarchy, the primary/secondary roles, peer discovery via `PeerTracker`, the `step`/`step_ack` transport protocol, and performer affinity assignment.

For general simulation loop and system execution concepts, see [Section 3.3](). For ECM state serialization used in the state-sync messages, see [Section 6.3](). For level management and performers, see [Section 4.3]().

---

## Overview

Distributed simulation splits one world across multiple server processes. One process runs as the **primary** and owns the full simulation loop. One or more processes run as **secondaries**, each responsible for stepping a subset of performers. After each simulation step, secondaries send their updated state back to the primary, which merges it into the master ECM.

The feature is implemented entirely in `src/network/` and is inactive unless the process is launched with an appropriate `NetworkConfig`.

| Role | Class | Condition to be "ready" |
|------|-------|------------------------|
| `SimulationPrimary` | `NetworkManagerPrimary` | Detected secondaries == `numSecondariesExpected` |
| `SimulationSecondary` | `NetworkManagerSecondary` | Exactly one primary detected |
| `ReadOnly` | *(not implemented)* | N/A |
| `None` | *(null — no network)* | N/A |

Sources: [src/network/NetworkManager.cc:36-92](), [src/network/NetworkManager_TEST.cc:35-90](), [src/network/NetworkManagerPrimary.cc:106-112](), [src/network/NetworkManagerSecondary.cc:70-75]()

---

## Class Hierarchy

**NetworkManager class relationships**

```mermaid
classDiagram
    class NetworkManager {
        +Create(stepFunction, ecm, eventMgr, config, options) NetworkManager*
        +IsPrimary() bool
        +IsSecondary() bool
        +IsReadOnly() bool
        +Ready() bool
        +Handshake()
        +Namespace() string
        +Role() NetworkRole
        #dataPtr NetworkManagerPrivate*
    }

    class NetworkManagerPrivate {
        +config NetworkConfig
        +peerInfo PeerInfo
        +eventMgr EventManager*
        +tracker PeerTracker
        +stepFunction function
        +ecm EntityComponentManager*
        +stopReceived atomic_bool
    }

    class NetworkManagerPrimary {
        +Handshake()
        +Ready() bool
        +Step(info) bool
        +Namespace() string
        +Secondaries() map
        -OnStepAck(msg)
        -SecondariesCanStep() bool
        -PopulateAffinities(msg)
        -SetAffinity(performer, secondary, msg)
        -secondaries map
        -simStepPub Publisher
        -secondaryStates vector
        -secondaryStatesPromise promise
    }

    class NetworkManagerSecondary {
        +Ready() bool
        +Handshake()
        +Namespace() string
        +OnControl(req, resp) bool
        -OnStep(msg)
        -enableSim atomic_bool
        -stepAckPub Publisher
        -performers unordered_set
    }

    class SecondaryControl {
        +ready atomic_bool
        +id string
        +prefix string
    }

    NetworkManager <|-- NetworkManagerPrimary
    NetworkManager <|-- NetworkManagerSecondary
    NetworkManager *-- NetworkManagerPrivate
    NetworkManagerPrimary *-- SecondaryControl
```

Sources: [src/network/NetworkManager.cc:58-92](), [src/network/NetworkManagerPrimary.hh:44-131](), [src/network/NetworkManagerSecondary.hh:43-89](), [src/network/NetworkManagerPrivate.hh:38-75]()

---

## Configuration: `NetworkConfig` and `NetworkRole`

`NetworkManager::Create` is the sole factory entry point [src/network/NetworkManager.cc:58-63](). It validates the supplied `NetworkConfig` and returns a concrete subclass, or `nullptr` if the configuration is invalid.

Validation rules [src/network/NetworkManager.cc:35-55]():

- `SimulationPrimary` requires `numSecondariesExpected > 0`.
- `SimulationSecondary` has no additional requirements.
- `ReadOnly` and `None` always produce `nullptr` (or return `nullptr` after a warning).

`NetworkConfig` can be constructed from strings (e.g., from environment variables or CLI) using `NetworkConfig::FromValues` [src/network/NetworkConfig.cc:28-30]().

Sources: [src/network/NetworkManager.cc:35-92](), [src/network/NetworkConfig.cc:28-78]()

---

## Peer Discovery: `PeerTracker`

Each `NetworkManager` owns a `PeerTracker` (stored in `NetworkManagerPrivate::tracker`) [src/network/NetworkManager.cc:106-107](). `PeerTracker` broadcasts presence information via heartbeats and listens for other peers over `gz-transport` [src/network/PeerTracker.hh:51-56](). It emits events into the `EventManager`:

| Event | Trigger |
|-------|---------|
| `PeerAdded` | A peer announces itself or is detected via heartbeat [src/network/PeerTracker.hh:43-43]() |
| `PeerRemoved` | A previously-known peer has cleanly disconnected [src/network/PeerTracker.hh:46-46]() |
| `PeerStale` | A peer missed its heartbeat deadline [src/network/PeerTracker.hh:49-49]() |

Both `PeerRemoved` and `PeerStale` cause the `NetworkManager` to emit `events::Stop` [src/network/NetworkManager.cc:117-137](), which shuts down the simulation. This ensures any peer failure terminates the distributed run.

`NetworkManagerPrimary::Ready()` delegates to `tracker->NumSecondary()` and compares against `config.numSecondariesExpected` [src/network/NetworkManagerPrimary.cc:110-111](). `NetworkManagerSecondary::Ready()` delegates to `tracker->NumPrimary()` and checks for exactly `1` [src/network/NetworkManagerSecondary.cc:73-74]().

Sources: [src/network/NetworkManager.cc:106-143](), [src/network/NetworkManagerPrimary.cc:106-112](), [src/network/NetworkManagerSecondary.cc:70-75](), [src/network/PeerTracker.hh:41-56]()

---

## Handshake Protocol

Before stepping begins, both sides must complete a handshake.

**Primary side** (`NetworkManagerPrimary::Handshake` [src/network/NetworkManagerPrimary.cc:63-64]()):

For each secondary discovered by `PeerTracker`, the primary makes a synchronous `Request` to `{prefix}/control` with a `private_msgs::PeerControl` message setting `enable_sim = true` [src/network/NetworkManagerPrimary.cc:69-80](). On success, `SecondaryControl::ready` is set to `true` [src/network/NetworkManagerPrimary.cc:87-87]().

**Secondary side** (`NetworkManagerSecondary::Handshake` [src/network/NetworkManagerSecondary.cc:78-79]()):

The secondary polls `enableSim` in a loop (10 ms sleep) until it becomes `true` [src/network/NetworkManagerSecondary.cc:80-83](). `enableSim` is set inside `OnControl` [src/network/NetworkManagerSecondary.cc:96-96](), the handler for the `{Namespace()}/control` service [src/network/NetworkManagerSecondary.cc:52-53]().

**Secondary namespace:** The first 8 characters of the secondary's UUID [src/network/NetworkManagerSecondary.cc:89-90]().

**Handshake sequence**

```mermaid
sequenceDiagram
    participant PT as "PeerTracker"
    participant P as "NetworkManagerPrimary"
    participant S as "NetworkManagerSecondary"

    PT-->>P: "SecondaryPeers() list available"
    P->>S: "Request({prefix}/control, PeerControl{enable_sim=true})"
    S-->>P: "Response PeerControl{enable_sim=true}"
    Note over S: "enableSim = true"
    Note over P: "SecondaryControl::ready = true"
    Note over P: "Handshake() returns"
    Note over S: "Handshake() loop exits"
```

Sources: [src/network/NetworkManagerPrimary.cc:63-103](), [src/network/NetworkManagerSecondary.cc:78-98]()

---

## Step Protocol

The step protocol synchronizes simulation iterations. Only the primary drives the clock.

**Transport topics used:**

| Topic | Publisher | Subscriber | Message Type |
|-------|-----------|------------|--------------|
| `step` | Primary | Secondaries | `private_msgs::SimulationStep` |
| `step_ack` | Secondaries | Primary | `msgs::SerializedStateMap` |
| `{prefix}/control` | — (service) | Secondary advertises | `private_msgs::PeerControl` |

**Primary step sequence (`NetworkManagerPrimary::Step` [src/network/NetworkManagerPrimary.cc:115-116]()):**

1. Verify all `SecondaryControl::ready` flags are true [src/network/NetworkManagerPrimary.cc:120-124]().
2. Build a `SimulationStep` message containing `WorldStatistics` [src/network/NetworkManagerPrimary.cc:134-135]() and current affinity assignments [src/network/NetworkManagerPrimary.cc:138-138]().
3. Publish on `step` [src/network/NetworkManagerPrimary.cc:151-151]().
4. Block on `secondaryStatesPromise` for up to **10 seconds** [src/network/NetworkManagerPrimary.cc:157-167]().
5. On timeout: emit `events::Stop` [src/network/NetworkManagerPrimary.cc:165-165]().
6. On success: call `ECM::SetState` for each received `SerializedStateMap` [src/network/NetworkManagerPrimary.cc:175-175]().
7. Call `stepFunction` (runs primary systems) [src/network/NetworkManagerPrimary.cc:181-181]().

**Secondary step sequence (`NetworkManagerSecondary::OnStep` [src/network/NetworkManagerSecondary.cc:102-103]()):**

1. Parse affinity list. For each performer not assigned to this secondary, request removal of its parent model from the ECM [src/network/NetworkManagerSecondary.cc:131-136]().
2. Convert stats to `UpdateInfo` [src/network/NetworkManagerSecondary.cc:149-149]().
3. Call `stepFunction` (runs secondary systems) [src/network/NetworkManagerSecondary.cc:152-152]().
4. Collect all entity descendants of each assigned performer model [src/network/NetworkManagerSecondary.cc:155-170]().
5. Call `ECM::State(stateMsg, entities)` to serialize them [src/network/NetworkManagerSecondary.cc:174-174]().
6. Publish `SerializedStateMap` on `step_ack` [src/network/NetworkManagerSecondary.cc:178-178]().

**Step protocol flow**

```mermaid
sequenceDiagram
    participant P as "NetworkManagerPrimary"
    participant ECM_P as "Primary ECM"
    participant S1 as "NetworkManagerSecondary[0]"
    participant S2 as "NetworkManagerSecondary[1]"
    participant ECM_S as "Secondary ECM(s)"

    P->>P: "PopulateAffinities(step msg)"
    P->>S1: "Publish step (SimulationStep)"
    P->>S2: "Publish step (SimulationStep)"
    P->>P: "Wait on secondaryStatesPromise (10s timeout)"

    S1->>ECM_S: "stepFunction(info) -- run systems"
    S1->>ECM_S: "State(stateMsg, performer entities)"
    S1->>P: "Publish step_ack (SerializedStateMap)"

    S2->>ECM_S: "stepFunction(info) -- run systems"
    S2->>ECM_S: "State(stateMsg, performer entities)"
    S2->>P: "Publish step_ack (SerializedStateMap)"

    Note over P: "OnStepAck x2 → promise resolved"
    P->>ECM_P: "SetState(secondaryStates)"
    P->>ECM_P: "stepFunction(info) -- run systems"
    P->>ECM_P: "SetAllComponentsUnchanged()"
```

Sources: [src/network/NetworkManagerPrimary.cc:115-186](), [src/network/NetworkManagerSecondary.cc:101-181]()

---

## Performer Affinity Assignment

Performer affinity determines which secondary is responsible for simulating a given performer. The assignment is stored in the `components::PerformerAffinity` component [src/network/NetworkManagerPrimary.cc:35-35]() and communicated in `SimulationStep` messages.

### Initial Assignment (`PopulateAffinities` [src/network/NetworkManagerPrimary.cc:222-223]())

On the first step (when previous mapping is empty), the primary:
1. Iterates entities with `components::PerformerLevels` [src/network/NetworkManagerPrimary.cc:252-253]().
2. Assigns performers to secondaries in **round-robin** order [src/network/NetworkManagerPrimary.cc:286-302]().

Each assignment calls `SetAffinity`, which:
- Removes any existing `PerformerAffinity` component [src/network/NetworkManagerPrimary.cc:331-333]().
- Creates a new `PerformerAffinity` component with the secondary's prefix [src/network/NetworkManagerPrimary.cc:335-336]().
- Adds a `PerformerAffinity` entry to the `SimulationStep` proto [src/network/NetworkManagerPrimary.cc:338-340]().

**Affinity assignment flow**

```mermaid
flowchart TD
    A["PopulateAffinities(SimulationStep)"] --> B{"pToSPrevious empty?"}
    B -- "Yes (first step)" --> C["Iterate lToPNew (level→performer map)"]
    C --> D["Round-robin over secondaries map"]
    D --> E["SetAffinity(performer, prefix, msg)"]
    E --> F["Remove old PerformerAffinity component"]
    F --> G["Create new PerformerAffinity(prefix) component"]
    G --> H["Add PerformerAffinity proto to SimulationStep"]
    B -- "No" --> I["TODO: process level changes"]
```

### Secondary Response to Affinity Messages

On each `OnStep`, a secondary reads the affinity list [src/network/NetworkManagerSecondary.cc:115-117]():
- If `secondary_prefix == this->Namespace()`: add performer to local `performers` set [src/network/NetworkManagerSecondary.cc:120-122]().
- Otherwise: if previously tracked, request removal of its parent model from the ECM [src/network/NetworkManagerSecondary.cc:131-136]() and erase from `performers` [src/network/NetworkManagerSecondary.cc:144-144]().

Sources: [src/network/NetworkManagerPrimary.cc:222-322](), [src/network/NetworkManagerSecondary.cc:113-146]()

---

## Summary of Key Symbols

| Symbol | File | Role |
|--------|------|------|
| `NetworkManager::Create` | `NetworkManager.cc` | Factory; returns Primary or Secondary instance |
| `NetworkManagerPrimary` | `NetworkManagerPrimary.hh` | Drives the clock, publishes `step`, merges secondary state |
| `NetworkManagerSecondary` | `NetworkManagerSecondary.hh` | Executes systems for assigned performers, publishes `step_ack` |
| `NetworkManagerPrivate` | `NetworkManagerPrivate.hh` | Shared state: `PeerTracker`, `ECM*`, `stepFunction`, `config` |
| `SecondaryControl` | `NetworkManagerPrimary.hh` | Per-secondary readiness and namespace prefix tracking |
| `PeerTracker` | `PeerTracker.hh` | Peer discovery and stale detection |
| `NetworkConfig` | `NetworkConfig.hh` | `role`, `numSecondariesExpected` |
| `NetworkRole` | `NetworkRole.hh` | Enum: `SimulationPrimary`, `SimulationSecondary`, `ReadOnly`, `None` |
| `components::PerformerAffinity` | `PerformerAffinity.hh` | Stores which secondary owns a performer |
| `private_msgs::SimulationStep` | proto | Primary→Secondary: step trigger + affinity list |
| `msgs::SerializedStateMap` | proto | Secondary→Primary: serialized ECM state |

Sources: [src/network/NetworkManager.hh](), [src/network/NetworkManagerPrimary.hh](), [src/network/NetworkManagerSecondary.hh](), [src/network/PeerTracker.hh](), [src/network/NetworkConfig.hh](), [src/network/NetworkRole.hh]()

---

# Page: Physics System

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [package.xml](package.xml)
- [src/LevelManager.cc](src/LevelManager.cc)
- [src/LevelManager.hh](src/LevelManager.hh)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/level_manager.cc](test/integration/level_manager.cc)
- [test/integration/level_manager_runtime_performers.cc](test/integration/level_manager_runtime_performers.cc)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)

</details>



The Physics System is a core system in `gz-sim` that handles physical interactions between entities in a simulation. It integrates with physics engine plugins to simulate gravity, collisions, joints, forces, and other physical phenomena. This system bridges the `EntityComponentManager`'s representation of a simulated world with an underlying physics engine that performs the actual physics calculations.

This section covers three related subsystems:

- **Physics Integration** (page 4.1) — The `Physics` system plugin: engine loading, feature detection, and the per-step update loop.
- **SDF Entity Creation** (page 4.2) — `SdfEntityCreator`: translating SDF descriptions into ECM entities and components.
- **Level Manager** (page 4.3) — `LevelManager`: dynamic loading and unloading of simulation levels as performers move through the world.

## Architecture Overview

The Physics System is physics-engine agnostic, using a plugin-based architecture. It uses a feature-based approach (`gz::physics::FeatureList`) to define capabilities required from physics engines, with both minimum required features and optional extended features.

**Component relationships:**

```mermaid
classDiagram
    class Physics["gz::sim::systems::Physics"] {
        "+Configure(entity, sdf, ecm, eventMgr)"
        "+ConfigurePriority() PriorityType"
        "+Reset(info, ecm)"
        "+Update(info, ecm)"
    }
    class PhysicsPrivate["gz::sim::systems::PhysicsPrivate"] {
        "+MinimumFeatureList"
        "+engine EnginePtrType"
        "+entityWorldMap WorldEntityMap"
        "+entityModelMap ModelEntityMap"
        "+entityLinkMap EntityLinkMap"
        "+entityJointMap EntityJointMap"
        "+entityCollisionMap EntityCollisionMap"
        "+entityFreeGroupMap EntityFreeGroupMap"
        "+CreatePhysicsEntities(ecm)"
        "+UpdatePhysics(ecm)"
        "+Step(dt)"
        "+UpdateSim(ecm, linkFrameData)"
        "+RemovePhysicsEntities(ecm)"
    }
    class SdfEntityCreator["gz::sim::SdfEntityCreator"] {
        "+CreateEntities(world)"
        "+CreateEntities(model)"
        "+CreateEntities(link)"
        "+CreateEntities(joint)"
        "+CreateEntities(actor)"
        "+CreateEntities(light)"
        "+CreateEntities(sensor)"
        "+CreateEntities(collision)"
    }
    class LevelManager["gz::sim::LevelManager"] {
        "+ReadLevelPerformerInfo(world)"
        "+ConfigureDefaultLevel()"
        "+UpdateLevelsState()"
    }
    class EntityComponentManager["gz::sim::EntityComponentManager"] {
    }
    class PhysicsEnginePlugin["gz-physics-plugin"] {
        "<<gz-physics>>"
        "e.g. gz-physics-dartsim-plugin"
    }
    Physics *-- PhysicsPrivate
    Physics --> EntityComponentManager : "reads/writes components"
    PhysicsPrivate --> PhysicsEnginePlugin : "loads via gz::plugin::Loader"
    PhysicsPrivate --> EntityComponentManager : "maps ECM entities to physics entities"
    SdfEntityCreator --> EntityComponentManager : "creates entities and components"
    LevelManager --> SdfEntityCreator : "uses to load/unload entities"
    LevelManager --> EntityComponentManager : "reads performer positions"
```

Sources: [src/systems/physics/Physics.cc:171-200](), [src/LevelManager.hh:77-183](), [src/LevelManager.cc:69-91]()

## Physics Engine Integration

The `Physics` system loads a physics engine plugin at runtime based on configuration. By default, it uses the DART physics engine (`gz-physics-dartsim-plugin`), but this can be overridden via SDF or command line. Plugin loading is done through `gz::plugin::Loader` [src/systems/physics/Physics.cc:82](), with search paths from the `GZ_SIM_PHYSICS_ENGINE_PATH` environment variable.

### Required Features

All physics engine plugins must implement the `MinimumFeatureList` defined in `PhysicsPrivate` [src/systems/physics/Physics.cc:177-188]():

| Feature | Purpose |
|---|---|
| `FindFreeGroupFeature` | Locate free-moving groups of links |
| `SetFreeGroupWorldPose` | Teleport free groups to a world pose |
| `FreeGroupFrameSemantics` | Frame math for free groups |
| `LinkFrameSemantics` | Frame math for links |
| `ForwardStep` | Step the simulation forward in time |
| `RemoveModelFromWorld` | Remove models from the physics world |
| `sdf::ConstructSdfModel` | Create a model from an SDF description |
| `sdf::ConstructSdfWorld` | Create a world from an SDF description |
| `GetLinkFromModel` | Access links belonging to a model |
| `GetShapeFromLink` | Access collision shapes of a link |

For details, see [Physics Integration](#4.1).

Sources: [src/systems/physics/Physics.cc:177-188]()

## Entity Mapping

`PhysicsPrivate` maintains internal maps that associate ECM `Entity` IDs with their counterpart objects in the physics engine. These maps allow the system to synchronize state between the ECS and the physics engine.

**ECM-to-physics entity maps:**

| Member in `PhysicsPrivate` | Physics object type |
|---|---|
| `entityWorldMap` | `physics::World` |
| `entityModelMap` | `physics::Model` |
| `entityLinkMap` | `physics::Link` |
| `entityJointMap` | `physics::Joint` |
| `entityCollisionMap` | `physics::Shape` |
| `entityFreeGroupMap` | `physics::FreeGroup` |

Sources: [src/systems/physics/Physics.cc:161-200]()

## Physics Update Cycle

The `Update(info, ecm)` method is called once per simulation step by `SimulationRunner`. It implements a specific sequence to synchronize the ECM with the physics engine state.

**Physics::Update() step sequence:**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant Phys as "gz::sim::systems::Physics::Update()"
    participant Priv as "gz::sim::systems::PhysicsPrivate"
    participant PE as "gz-physics::Engine"

    SR->>Phys: "Update(info, ecm)"
    Phys->>Priv: "CreatePhysicsEntities(ecm)"
    Note over Priv: "Creates physics engine objects\nfor new ECM entities"
    Phys->>Priv: "UpdatePhysics(ecm)"
    Note over Priv: "Applies PoseCmd, JointForceCmd, etc.\nfrom ECM to physics engine"
    Phys->>Priv: "Step(dt)"
    Priv->>PE: "world->Step(input, state, output)"
    PE-->>Priv: "ForwardStep::Output"
    Phys->>Priv: "UpdateSim(ecm, linkFrameData)"
    Note over Priv: "Writes WorldPose, Velocities,\nand Contacts back to ECM"
    Phys->>Priv: "RemovePhysicsEntities(ecm)"
    Note over Priv: "Removes physics objects for\ndeleted ECM entities"
```

For details on the loop implementation, see [Physics Integration](#4.1).

Sources: [src/systems/physics/Physics.cc:171-200]()

## SDF Entity Creation

The `SdfEntityCreator` class [src/SdfEntityCreator.cc]() is responsible for the translation of SDFormat objects into ECM entities and components. It is used during world initialization and when the `LevelManager` loads new entities into the simulation.

Key responsibilities:
- Parsing `sdf::World`, `sdf::Model`, `sdf::Link`, and `sdf::Joint` descriptions.
- Creating the hierarchical entity structure in the `EntityComponentManager`.
- Attaching fundamental components like `components::Pose`, `components::Name`, and `components::Inertial`.

For details, see [SDF Entity Creation](#4.2).

Sources: [src/SdfEntityCreator.cc:29-100](), [src/LevelManager.cc:78-81]()

## Level Manager

The `LevelManager` [src/LevelManager.cc]() handles dynamic level loading and unloading to support large-scale simulations. It monitors "performers" (entities that trigger level loading) and determines which "levels" (spatial regions) should be active based on proximity and buffer zones.

**`LevelManager` logic flow:**

```mermaid
flowchart TD
    Update["LevelManager::UpdateLevelsState()"]
    ReadPos["Read Performer Positions\n(components::Pose)"]
    CheckInt["Check Intersections with Levels\n(components::Level / components::LevelBuffer)"]
    MarkLoad["Mark Entities for Loading\n(activeLevels set)"]
    MarkUnload["Mark Entities for Unloading"]
    Load["LoadActiveEntities()\nvia SdfEntityCreator"]
    Unload["UnloadInactiveEntities()\nvia ecm.RequestErase()"]

    Update --> ReadPos --> CheckInt --> CheckDiff{"State Changed?"}
    CheckDiff -- "Yes" --> MarkLoad --> Load --> MarkUnload --> Unload
    CheckDiff -- "No" --> End["Done"]
```

For details, see [Level Manager](#4.3).

Sources: [src/LevelManager.cc:89-118](), [src/LevelManager.hh:85-98]()

## Configuration

The `Physics` system is configured via SDF. The system can be prioritized using `ISystemConfigurePriority` to ensure physics calculations occur before other system updates.

**Engine plugin selection priority:**

```mermaid
flowchart TD
    A["Physics::Configure()"]
    B{"components::PhysicsEnginePlugin\nexists on world entity?"}
    C["Use plugin from component\n(ServerConfig/CLI)"]
    D{"SDF has <engine><filename>?"}
    E["Use plugin from SDF element"]
    F["Use default: gz-physics-dartsim-plugin"]
    G["Load via gz::plugin::Loader"]

    A --> B
    B -- "yes" --> C
    B -- "no" --> D
    D -- "yes" --> E
    D -- "no" --> F
    C --> G
    E --> G
    F --> G
```

Sources: [src/systems/physics/Physics.cc:82-155](), [src/systems/physics/Physics.cc:171-200]()

---

# Page: Physics Integration

# Physics Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [examples/worlds/conveyor.sdf](examples/worlds/conveyor.sdf)
- [examples/worlds/plot_3d.sdf](examples/worlds/plot_3d.sdf)
- [examples/worlds/tracked_vehicle_simple.sdf](examples/worlds/tracked_vehicle_simple.sdf)
- [include/gz/sim/Primitives.hh](include/gz/sim/Primitives.hh)
- [package.xml](package.xml)
- [src/Primitives.cc](src/Primitives.cc)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/gui/plugins/component_inspector_editor/ModelEditor.cc](src/gui/plugins/component_inspector_editor/ModelEditor.cc)
- [src/gui/plugins/shapes/Shapes.qml](src/gui/plugins/shapes/Shapes.qml)
- [src/gui/plugins/shapes/Shapes.qrc](src/gui/plugins/shapes/Shapes.qrc)
- [src/gui/plugins/shapes/cone.png](src/gui/plugins/shapes/cone.png)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/EntityFeatureMap.hh](src/systems/physics/EntityFeatureMap.hh)
- [src/systems/physics/EntityFeatureMap_TEST.cc](src/systems/physics/EntityFeatureMap_TEST.cc)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [src/systems/physics/Physics.hh](src/systems/physics/Physics.hh)
- [src/systems/track_controller/CMakeLists.txt](src/systems/track_controller/CMakeLists.txt)
- [src/systems/track_controller/TrackController.cc](src/systems/track_controller/TrackController.cc)
- [src/systems/track_controller/TrackController.hh](src/systems/track_controller/TrackController.hh)
- [src/systems/tracked_vehicle/CMakeLists.txt](src/systems/tracked_vehicle/CMakeLists.txt)
- [src/systems/tracked_vehicle/TrackedVehicle.hh](src/systems/tracked_vehicle/TrackedVehicle.hh)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/integration/tracked_vehicle_system.cc](test/integration/tracked_vehicle_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)
- [test/worlds/conveyor.sdf](test/worlds/conveyor.sdf)
- [test/worlds/tracked_vehicle_simple.sdf](test/worlds/tracked_vehicle_simple.sdf)
- [test/worlds/wind_effects.sdf](test/worlds/wind_effects.sdf)

</details>



## Purpose and Scope

This document explains how the Physics system integrates `gz-physics` engines with `gz-sim`'s Entity-Component-System architecture. It covers physics engine loading, entity mapping between the EntityComponentManager (ECM) and physics worlds, the update pipeline, and the feature system that enables optional capabilities.

For details on parsing SDF to create simulation entities, see [SDF Entity Creation](#4.2). For level management and spatial optimization, see [Level Manager](#4.3). For the overall simulation loop and system lifecycle, see [Simulation Loop and Systems](#3.3).

---

## Architecture Overview

The `Physics` class bridges `gz-sim`'s ECS and the `gz-physics` library. It maintains a parallel set of physics objects mapped to simulation entities in the `EntityComponentManager` and advances the physics engine one step per simulation iteration.

### System Interfaces

`Physics` implements the following system interfaces, declared in `Physics.hh`:

| Interface | Method | Purpose |
|-----------|--------|---------|
| `ISystemConfigure` | `Configure` | Load physics engine plugin, parse SDF parameters, and store event manager. |
| `ISystemConfigurePriority` | `ConfigurePriority` | Returns `kPhysicsPriority` to ensure Physics runs before other `Update`-phase systems. |
| `ISystemUpdate` | `Update` | Each iteration: create entities, apply commands, step engine, and write results to ECM. |
| `ISystemReset` | `Reset` | Restores all physics entities to their initial state. |

Sources: [src/systems/physics/Physics.hh:96-102](), [src/systems/physics/Physics.cc:821-1230]()

**Physics Integration Architecture — class and entity relationships**

```mermaid
graph TB
    subgraph "gz-sim ECS (EntityComponentManager)"
        ECM["EntityComponentManager"]
        WorldEnt["components::World"]
        ModelEnt["components::Model"]
        LinkEnt["components::Link"]
        JointEnt["components::Joint"]
        CollisionEnt["components::Collision"]
    end

    subgraph "Physics System (Physics.cc / PhysicsPrivate)"
        PhysicsSys["class Physics\n(ISystemUpdate)"]
        PhysicsPrivate["class PhysicsPrivate"]
        entityWorldMap["entityWorldMap\n(EntityFeatureMap3d)"]
        entityModelMap["entityModelMap\n(EntityFeatureMap3d)"]
        entityLinkMap["entityLinkMap\n(EntityFeatureMap3d)"]
        entityJointMap["entityJointMap\n(EntityFeatureMap3d)"]
        entityCollisionMap["entityCollisionMap\n(EntityFeatureMap3d)"]
    end

    subgraph "gz-physics Engine"
        engine["gz::physics::EnginePtr"]
        PhysWorld["gz::physics::WorldPtr"]
        PhysModel["gz::physics::ModelPtr"]
        PhysLink["gz::physics::LinkPtr"]
        PhysJoint["gz::physics::JointPtr"]
        PhysShape["gz::physics::ShapePtr"]
    end

    ECM --> PhysicsSys
    PhysicsSys --> PhysicsPrivate

    PhysicsPrivate --> entityWorldMap
    PhysicsPrivate --> entityModelMap
    PhysicsPrivate --> entityLinkMap
    PhysicsPrivate --> entityJointMap
    PhysicsPrivate --> entityCollisionMap

    WorldEnt -.-> entityWorldMap
    ModelEnt -.-> entityModelMap
    LinkEnt -.-> entityLinkMap
    JointEnt -.-> entityJointMap
    CollisionEnt -.-> entityCollisionMap

    entityWorldMap --> PhysWorld
    entityModelMap --> PhysModel
    entityLinkMap --> PhysLink
    entityJointMap --> PhysJoint
    entityCollisionMap --> PhysShape

    PhysWorld --> engine
    PhysModel --> engine
    PhysLink --> engine
    PhysJoint --> engine
    PhysShape --> engine
```

Sources: [src/systems/physics/Physics.cc:171-250](), [src/systems/physics/Physics.hh:96-102](), [src/systems/physics/EntityFeatureMap.hh:35-50]()

---

## Physics Engine Loading

The Physics system loads a physics engine plugin during the `Configure` phase using the `gz::plugin::Loader`. The engine selection follows this priority order:

1. `components::PhysicsEnginePlugin` component (set via command line or `ServerConfig`).
2. `<engine><filename>` element in the world SDF.
3. Default: `gz-physics-dartsim-plugin`.

**Engine Loading Process**

```mermaid
sequenceDiagram
    participant SC as ServerConfig
    participant P as Physics::Configure
    participant ECM as EntityComponentManager
    participant PL as gz::plugin::Loader
    participant RE as gz::physics::RequestEngine
    
    SC->>P: Configure(_entity, _sdf, _ecm)
    P->>ECM: ComponentData<components::PhysicsEnginePlugin>
    alt Component exists
        ECM-->>P: Return plugin library name
    else Check SDF
        P->>P: Parse <engine><filename>
    else Use default
        P->>P: Use "gz-physics-dartsim-plugin"
    end
    
    P->>PL: LoadLib(pathToLib)
    PL-->>P: plugin
    P->>RE: RequestEngine<FeaturePolicy3d, MinimumFeatureList>
    RE-->>P: EnginePtrType
    
    P->>ECM: CreateComponent(PhysicsEnginePlugin)
```

Sources: [src/systems/physics/Physics.cc:828-936](), [src/systems/physics/Physics.cc:171-193]()

### Engine Configuration

The `Configure` method processes SDF parameters. The Physics system supports the following parameters in its plugin block:

| SDF Parameter | Internal Field | Purpose |
|---------------|-------------------|---------|
| `<contacts><include_entity_names>` | `contactsEntityNames` | If false, names of colliding entities are not populated in contacts. |
| `<enforce_fixed_constraint>` | `enforceFixedConstraint` | Enforces child-parent weld for fixed joints (Bullet-featherstone only). |

Sources: [src/systems/physics/Physics.cc:866-878](), [src/systems/physics/Physics.hh:71-82]()

---

## EntityFeatureMap System

`EntityFeatureMap3d` (defined in `EntityFeatureMap.hh`) maps ECM entity IDs to typed `gz-physics` object pointers. Each entity category (World, Model, Link, Joint, Collision) has its own map instance inside `PhysicsPrivate`, templated on the base physics type and feature lists.

Sources: [src/systems/physics/Physics.cc:698-786](), [src/systems/physics/EntityFeatureMap.hh:35-50]()

### Feature Lists

Feature lists define capabilities required or optionally supported by physics engines.

**`MinimumFeatureList`** — Required by every physics engine. A plugin that does not implement these cannot be loaded:

| Feature | Purpose |
|---------|---------|
| `FindFreeGroupFeature` | Locate the free group (unconstrained body) for a model. |
| `SetFreeGroupWorldPose` | Teleport a model by setting its world pose. |
| `FreeGroupFrameSemantics` | Frame operations on free groups. |
| `LinkFrameSemantics` | Query link pose/velocity in world frame. |
| `ForwardStep` | Advance simulation by a time step. |
| `RemoveModelFromWorld` | Delete a physics model at runtime. |
| `sdf::ConstructSdfModel` | Build a physics model from an SDF description. |
| `sdf::ConstructSdfWorld` | Build a physics world from an SDF description. |
| `GetLinkFromModel` | Retrieve a link object from its parent model. |
| `GetShapeFromLink` | Retrieve a collision shape from a link. |

Sources: [src/systems/physics/Physics.cc:172-187]()

---

## Physics Update Pipeline

The Physics system operates within the simulation update cycle, performing entity management, command application, and simulation stepping.

**Physics Update Loop**

```mermaid
sequenceDiagram
    participant SR as SimulationRunner
    participant P as Physics::Update
    participant CPE as CreatePhysicsEntities
    participant UP as UpdatePhysics
    participant FS as gz::physics::ForwardStep
    participant US as UpdateSim
    participant RPE as RemovePhysicsEntities
    
    SR->>P: Update(info, ecm)
    
    Note over P: 1. Entity Lifecycle
    P->>CPE: CreatePhysicsEntities(ecm)
    P->>RPE: RemovePhysicsEntities(ecm)
    
    Note over P: 2. Apply Commands
    P->>UP: UpdatePhysics(ecm)
    UP->>UP: Apply JointForceCmd, PoseCmd, etc.
    
    Note over P: 3. Advance Engine
    P->>FS: Step(dt)
    
    Note over P: 4. Sync State
    P->>US: UpdateSim(ecm, output)
    US->>US: Write Pose, Velocity, JointPosition to ECM
```

Sources: [src/systems/physics/Physics.cc:1231-1444]()

### Key Update Functions

1.  **`CreatePhysicsEntities`**: Iterates through new ECM entities and constructs corresponding physics objects using `gz-physics` SDF construction features (e.g., `ConstructSdfWorld`, `ConstructSdfModel`).
    *   Sources: [src/systems/physics/Physics.cc:1479-1520]()
2.  **`UpdatePhysics`**: Translates ECM components into physics engine commands. It handles:
    *   `components::JointForceCmd`: Applies forces to joints.
    *   `components::ExternalWorldWrenchCmd`: Applies wrenches to links.
    *   `components::PoseCmd`: Teleports models using `SetFreeGroupWorldPose`.
    *   `components::JointVelocityCmd`: Sets joint velocities for engines supporting velocity control.
    *   Sources: [src/systems/physics/Physics.cc:2990-3100]()
3.  **`Step`**: Calls the `ForwardStep` feature of the loaded engine.
    *   Sources: [src/systems/physics/Physics.cc:3590-3617]()
4.  **`UpdateSim`**: Synchronizes physics results back to the ECM. It updates `Pose`, `LinearVelocity`, `AngularVelocity`, and `JointPosition` components.
    *   Sources: [src/systems/physics/Physics.cc:3989-4100]()

---

## Configuration and Priority

The Physics system uses `ConfigurePriority` to ensure it runs at the correct stage of the simulation loop. It returns `kPhysicsPriority`, which typically places it after `PreUpdate` systems (like controllers) but before other `Update` systems that might depend on the latest physics state.

Sources: [src/systems/physics/Physics.cc:821-825](), [src/systems/physics/Physics.hh:116-117]()

---

## Performance Considerations

*   **Canonical Links**: To optimize pose updates, the system identifies the "canonical link" of a model. The model's pose is updated based on this link's world pose to maintain hierarchy consistency.
    *   Sources: [src/systems/physics/Physics.cc:375](), [src/systems/physics/Physics.cc:3783-3800]()
*   **Static Entities**: Entities marked with the `components::Static` component are skipped during velocity and acceleration updates to save computation.
    *   Sources: [src/systems/physics/Physics.cc:364-365](), [src/systems/physics/Physics.cc:4120-4130]()

Sources:
- [src/systems/physics/Physics.hh:17-134]()
- [src/systems/physics/Physics.cc:1-2074]()
- [src/systems/physics/EntityFeatureMap.hh:1-187]()
- [src/systems/physics/Physics.cc:2990-4387]()
- [src/systems/physics/Physics.cc:1479-2074]()

---

# Page: SDF Entity Creation

# SDF Entity Creation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [package.xml](package.xml)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/SdfEntityCreator_TEST.cc](src/SdfEntityCreator_TEST.cc)
- [src/SdfGenerator.cc](src/SdfGenerator.cc)
- [src/SdfGenerator.hh](src/SdfGenerator.hh)
- [src/SdfGenerator_TEST.cc](src/SdfGenerator_TEST.cc)
- [src/gui/GuiFileHandler.cc](src/gui/GuiFileHandler.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [test/helpers/Util.hh](test/helpers/Util.hh)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/integration/recreate_entities.cc](test/integration/recreate_entities.cc)
- [test/integration/save_world.cc](test/integration/save_world.cc)
- [test/integration/velocity_control_system.cc](test/integration/velocity_control_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)
- [test/worlds/mesh.sdf.in](test/worlds/mesh.sdf.in)
- [test/worlds/model_nested_include.sdf](test/worlds/model_nested_include.sdf)
- [test/worlds/models/scheme_resource_uri/model.sdf](test/worlds/models/scheme_resource_uri/model.sdf)
- [test/worlds/models/scheme_resource_uri/scheme_resource_uri.urdf](test/worlds/models/scheme_resource_uri/scheme_resource_uri.urdf)

</details>



This document describes the `SdfEntityCreator` class and how it parses SDF (Simulation Description Format) files to create entities, populate components, and prepare objects for physics simulation. For information about how the Physics system integrates with gz-physics engines, see [Physics Integration](#4.1). For details on level-based entity loading, see [Level Manager](#4.3).

## Overview

The `SdfEntityCreator` class is responsible for converting SDF descriptions into the Entity-Component-System (ECS) representation used by gz-sim. It creates entities for worlds, models, links, joints, collisions, visuals, sensors, lights, and actors, then populates them with appropriate components that store their properties. This class serves as the bridge between the declarative SDF format and the runtime ECS data structures.

**Sources:** [src/SdfEntityCreator.cc:1-100](), [src/SdfEntityCreator.cc:103-125]()

## SdfEntityCreator Class

```mermaid
classDiagram
    class SdfEntityCreator {
        -SdfEntityCreatorPrivate* dataPtr
        -EntityComponentManager* ecm
        -EventManager* eventManager
        -MaterialParser materialParser
        +SdfEntityCreator(ecm, eventMgr)
        +CreateEntities(sdf::World*) Entity
        +CreateEntities(sdf::Model*) Entity
        +CreateEntities(sdf::Actor*) Entity
        +CreateEntities(sdf::Link*) Entity
        +CreateEntities(sdf::Joint*) Entity
        +CreateEntities(sdf::Visual*) Entity
        +CreateEntities(sdf::Collision*) Entity
        +CreateEntities(sdf::Sensor*) Entity
        +CreateEntities(sdf::Light*) Entity
        +SetParent(child, parent)
        +RequestRemoveEntity(entity)
    }
    
    class SdfEntityCreatorPrivate {
        +EntityComponentManager* ecm
        +EventManager* eventManager
        +map~Entity,sdf::Plugins~ newSensors
        +map~Entity,sdf::Plugins~ newModels
        +map~Entity,sdf::Plugins~ newVisuals
        +MaterialParser materialParser
    }
    
    class EntityComponentManager {
        +CreateEntity() Entity
        +CreateComponent(entity, component)
        +SetParentEntity(child, parent)
    }
    
    class EventManager {
        +Emit~LoadSdfPlugins~(entity, plugins)
    }
    
    SdfEntityCreator --> SdfEntityCreatorPrivate
    SdfEntityCreator --> EntityComponentManager
    SdfEntityCreator --> EventManager
```

**Diagram: SdfEntityCreator Class Structure**

The `SdfEntityCreator` maintains pointers to the `EntityComponentManager` and `EventManager`, which it uses to create entities and emit plugin loading events. It tracks newly created models, sensors, and visuals to defer plugin loading until their scoped names are available.

**Sources:** [src/SdfEntityCreator.cc:103-125](), [src/SdfEntityCreator.cc:1355-1360]()

## Entity Creation Flow

```mermaid
flowchart TD
    Start["sdf::World or sdf::Model"] --> Creator["SdfEntityCreator::CreateEntities()"]
    Creator --> CreateEntity["ECM->CreateEntity()"]
    CreateEntity --> AddComponents["Add Type-Specific Components"]
    AddComponents --> Children{"Has Children?"}
    Children -->|Yes| Recurse["Recursively Create Child Entities"]
    Children -->|No| SetParent["SetParent(entity, parent)"]
    Recurse --> SetParent
    SetParent --> TrackPlugins["Track Plugins for Deferred Loading"]
    TrackPlugins --> Return["Return Entity ID"]
```

**Diagram: Entity Creation Process Flow**

The creation process follows a hierarchical pattern: create the entity, populate its components, recursively create children, establish parent-child relationships, and defer plugin loading until scoped names are available.

**Sources:** [src/SdfEntityCreator.cc:252-466](), [src/SdfEntityCreator.cc:506-625]()

## World Entity Creation

When creating a world entity from an `sdf::World` object, `SdfEntityCreator` performs the following operations:

| Component | Source | Description |
|-----------|--------|-------------|
| `components::World` | World marker | Identifies entity as a world [src/SdfEntityCreator.cc:257]() |
| `components::Name` | `_world->Name()` | World name [src/SdfEntityCreator.cc:262]() |
| `components::Gravity` | `_world->Gravity()` | Gravity vector [src/SdfEntityCreator.cc:267]() |
| `components::MagneticField` | `_world->MagneticField()` | Magnetic field vector [src/SdfEntityCreator.cc:272]() |
| `components::Wind` | `_world->WindLinearVelocity()` | Wind velocity (separate entity) [src/SdfEntityCreator.cc:277-296]() |
| `components::Scene` | `_world->Scene()` | Scene description [src/SdfEntityCreator.cc:304-309]() |
| `components::Atmosphere` | `_world->Atmosphere()` | Atmosphere model [src/SdfEntityCreator.cc:314-319]() |
| `components::SphericalCoordinates` | `_world->SphericalCoordinates()` | Geodetic coordinates [src/SdfEntityCreator.cc:324-329]() |
| `components::Physics` | `_world->PhysicsByIndex(0)` | Physics configuration [src/SdfEntityCreator.cc:334-343]() |

The method iterates through all models, actors, and lights defined in the world, creating entities for each. Level-based loading is supported by checking entity names against level entity lists.

**Sources:** [src/SdfEntityCreator.cc:252-466]()

## Model Entity Creation

```mermaid
graph TD
    Model["CreateEntities(sdf::Model*)"] --> ModelEntity["Create Model Entity"]
    ModelEntity --> ModelComps["Add Model Components"]
    ModelComps --> Links["Create Link Entities"]
    Links --> Joints["Create Joint Entities"]
    Joints --> Nested["Create Nested Model Entities"]
    Nested --> Canonical["Find & Store Canonical Link"]
    Canonical --> StoreSdf["Store ModelSdf Component"]
    StoreSdf --> TrackPlugins["Track Plugins in newModels map"]
    
    ModelComps --> CompList["components::Model<br/>components::Pose<br/>components::Name<br/>components::Static<br/>components::WindMode<br/>components::SelfCollide<br/>components::SourceFilePath"]
```

**Diagram: Model Entity Creation Process**

Model creation is recursive, supporting nested models. The canonical link is identified and stored, which is critical for physics simulation. The `isStatic` property propagates to nested models.

**Sources:** [src/SdfEntityCreator.cc:506-625]()

### Link Entity Creation

Links are created with the following components:

```cpp
// Created components for each link
components::Link              // Type marker [src/SdfEntityCreator.cc:700]()
components::Pose             // Relative to parent model [src/SdfEntityCreator.cc:705]()
components::Name             // Link name [src/SdfEntityCreator.cc:710]()
components::Inertial         // Mass and inertia properties [src/SdfEntityCreator.cc:715]()
components::WindMode         // Inherits from model if not overridden [src/SdfEntityCreator.cc:725]()
components::GravityEnabled   // If gravity is disabled [src/SdfEntityCreator.cc:734]()
```

Links contain child entities for visuals, collisions, sensors, lights, particle emitters, and projectors. Each child type has its own `CreateEntities` method.

**Sources:** [src/SdfEntityCreator.cc:694-786]()

### Joint Entity Creation

Joints connect two links and require name resolution for parent and child links:

| Operation | Details |
|-----------|---------|
| Entity Creation | `ecm->CreateEntity()` [src/SdfEntityCreator.cc:796]() |
| Type Component | `components::Joint()` with `components::JointType` [src/SdfEntityCreator.cc:801-806]() |
| Axis Components | `components::JointAxis` and `components::JointAxis2` (if applicable) [src/SdfEntityCreator.cc:811-835]() |
| Pose | `ResolveSdfPose(_joint->SemanticPose())` [src/SdfEntityCreator.cc:840]() |
| Link Resolution | `ResolveParentLink()` and `ResolveChildLink()` [src/SdfEntityCreator.cc:853-874]() |
| Name Storage | `components::ParentLinkName` and `components::ChildLinkName` [src/SdfEntityCreator.cc:880-885]() |
| Thread Pitch | `components::ThreadPitch` for screw joints [src/SdfEntityCreator.cc:895-900]() |

The joint axes undergo resolution to transform them from their expressed-in frame to a resolved frame with empty `xyz_expressed_in`.

**Sources:** [src/SdfEntityCreator.cc:789-908](), [src/SdfEntityCreator.cc:145-168]()

## Visual and Collision Creation

### Visual Entities

Visual entities represent renderable geometry:

```mermaid
graph LR
    Visual["sdf::Visual"] --> Entity["Visual Entity"]
    Entity --> BaseComps["components::Visual<br/>components::Pose<br/>components::Name<br/>components::CastShadows<br/>components::Transparency<br/>components::VisibilityFlags"]
    Entity --> Geom["components::Geometry"]
    Entity --> Mat["components::Material<br/>(with material parsing)"]
    Entity --> Optional["components::LaserRetro<br/>(if specified)"]
```

**Diagram: Visual Entity Component Population**

The material parser handles both standard SDF materials and Gazebo-specific material scripts, converting them into gz-sim's material representation.

**Sources:** [src/SdfEntityCreator.cc:911-1007](), [src/SdfEntityCreator.cc:124]()

### Collision Entities

Collision entities define physical interaction boundaries:

```cpp
components::Collision        // Type marker [src/SdfEntityCreator.cc:1016]()
components::Pose            // Relative to link [src/SdfEntityCreator.cc:1021]()
components::Name            // Collision name [src/SdfEntityCreator.cc:1026]()
components::Geometry        // Collision geometry [src/SdfEntityCreator.cc:1031]()
components::CollisionElement // Complete sdf::Collision object [src/SdfEntityCreator.cc:1041]()
```

The `components::CollisionElement` stores the complete SDF collision description, which the Physics system uses to construct physics engine collision shapes.

**Sources:** [src/SdfEntityCreator.cc:1010-1048]()

## Sensor and Light Creation

### Sensor Entities

Sensors are created from `sdf::Sensor` objects and require type-specific components:

| Sensor Type | Component Type | File Reference |
|-------------|----------------|-----------------|
| Camera | `components::Camera` | [src/SdfEntityCreator.cc:1063]() |
| DepthCamera | `components::DepthCamera` | [src/SdfEntityCreator.cc:1083]() |
| GpuLidar | `components::GpuLidar` | [src/SdfEntityCreator.cc:1113]() |
| IMU | `components::Imu` | [src/SdfEntityCreator.cc:1133]() |
| Magnetometer | `components::Magnetometer` | [src/SdfEntityCreator.cc:1143]() |
| Altimeter | `components::Altimeter` | [src/SdfEntityCreator.cc:1153]() |
| ForceTorque | `components::ForceTorque` | [src/SdfEntityCreator.cc:1183]() |
| ContactSensor | `components::ContactSensor` | [src/SdfEntityCreator.cc:1193]() |

Sensor plugins are tracked in the `newSensors` map for deferred loading after the scoped name is established.

**Sources:** [src/SdfEntityCreator.cc:1051-1225]()

### Light Entities

Light entities represent illumination sources:

```cpp
components::Light           // Complete sdf::Light object [src/SdfEntityCreator.cc:666]()
components::Pose           // Light position/orientation [src/SdfEntityCreator.cc:671]()
components::Name           // Light name [src/SdfEntityCreator.cc:676]()
components::LightType      // Directional/Point/Spot [src/SdfEntityCreator.cc:681]()
```

A child visual entity is automatically created for each light to enable rendering system visualization.

**Sources:** [src/SdfEntityCreator.cc:660-691]()

## Parent-Child Relationships

The `SetParent` method establishes entity hierarchy:

```cpp
void SdfEntityCreator::SetParent(Entity _child, Entity _parent)
{
  this->dataPtr->ecm->SetParentEntity(_child, _parent);
  this->dataPtr->ecm->CreateComponent(_child, 
      components::ParentEntity(_parent));
}
```

This dual approach ensures:
1. The ECM's internal parent-child graph is updated.
2. A queryable `ParentEntity` component is created for systems to access.

**Sources:** [src/SdfEntityCreator.cc:1355-1360]()

## Deferred Plugin Loading

```mermaid
sequenceDiagram
    participant Creator as SdfEntityCreator
    participant Maps as newModels/newSensors/newVisuals
    participant EM as EventManager
    participant SysLoader as SystemLoader
    
    Creator->>Creator: CreateEntities(model/sensor)
    Creator->>Maps: Store entity + plugins
    Note over Creator,Maps: Plugins not loaded yet<br/>(scoped name not available)
    
    Creator->>Creator: LoadModelPlugins()
    Creator->>Maps: Iterate stored entries
    Maps-->>Creator: entity, plugins
    Creator->>EM: Emit<LoadSdfPlugins>(entity, plugins)
    EM->>SysLoader: Load and instantiate plugins
    Creator->>Maps: Clear maps
```

**Diagram: Deferred Plugin Loading Sequence**

Plugins are not loaded immediately during entity creation because the full scoped name is only available after the entire hierarchy is built. The creator maintains maps of entities awaiting plugin loading:

- `newModels`: Model entities with plugins [src/SdfEntityCreator.cc:117]()
- `newSensors`: Sensor entities with plugins [src/SdfEntityCreator.cc:113]()
- `newVisuals`: Visual entities with plugins [src/SdfEntityCreator.cc:121]()

The `LoadModelPlugins()` method emits `LoadSdfPlugins` events for all tracked entities, then clears the maps.

**Sources:** [src/SdfEntityCreator.cc:482-503](), [src/SdfEntityCreator.cc:619-622]()

## Helper Functions

### Pose Resolution

The `ResolveSdfPose` function resolves relative poses using the SDFormat DOM:

```cpp
static math::Pose3d ResolveSdfPose(const sdf::SemanticPose &_semPose)
{
  math::Pose3d pose;
  ::sdf::Errors errors = _semPose.Resolve(pose);
  if (!errors.empty())
  {
    pose = _semPose.RawPose();
  }
  return pose;
}
```

**Sources:** [src/SdfEntityCreator.cc:133-143]()

### Joint Axis Resolution

Joint axes are resolved to transform from their expressed-in frame to their parent link frame:

```cpp
static std::optional<sdf::JointAxis> ResolveJointAxis(
    const sdf::JointAxis &_unresolvedAxis)
{
  math::Vector3d axisXyz;
  const sdf::Errors resolveAxisErrors = _unresolvedAxis.ResolveXyz(axisXyz);
  if (!resolveAxisErrors.empty())
  {
    gzerr << "Failed to resolve axis" << std::endl;
    return std::nullopt;
  }
  // ...
  resolvedAxis.SetXyzExpressedIn("");
  return resolvedAxis;
}
```

**Sources:** [src/SdfEntityCreator.cc:146-168]()

### Descendent Link Finding

The `FindDescendentLinkEntityByName` function locates link entities in nested model hierarchies by recursively parsing scope delimiters:

```cpp
static Entity FindDescendentLinkEntityByName(const std::string &_name,
                                             const Entity &_model,
                                             const EntityComponentManager &_ecm)
{
  auto ind = _name.find(sdf::kScopeDelimiter);
  // ... logic to recurse through nested models ...
}
```

**Sources:** [src/SdfEntityCreator.cc:178-205]()

## Usage Example Pattern

Typical usage pattern in simulation initialization (e.g., in `SimulationRunner`):

```cpp
// In SimulationRunner
EntityComponentManager ecm;
EventManager eventMgr;

SdfEntityCreator creator(ecm, eventMgr);

// Load world from SDF
sdf::Root root;
root.Load("world.sdf");
const sdf::World *world = root.WorldByIndex(0);

// Create all entities from world
Entity worldEntity = creator.CreateEntities(world);
```

For runtime entity creation (e.g., spawning models via `UserCommands`):

```cpp
// Create model entity hierarchy
Entity modelEntity = creator.CreateEntities(modelSdf);

// Set parent to world
creator.SetParent(modelEntity, worldEntity);

// Load plugins once hierarchy is complete
creator.LoadModelPlugins();
```

**Sources:** [src/SdfEntityCreator.cc:252-466](), [src/SdfEntityCreator.cc:1355-1360](), [src/SdfEntityCreator.cc:482-503]()

---

**Summary**: `SdfEntityCreator` is the foundational class for converting SDF descriptions into ECS entities and components. It handles hierarchical entity creation, component population, parent-child relationships, and deferred plugin loading. The Physics system and Level Manager both depend on this class to instantiate simulation objects at initialization and runtime.

---

# Page: Level Manager

# Level Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [src/LevelManager.cc](src/LevelManager.cc)
- [src/LevelManager.hh](src/LevelManager.hh)
- [test/integration/level_manager.cc](test/integration/level_manager.cc)
- [test/integration/level_manager_runtime_performers.cc](test/integration/level_manager_runtime_performers.cc)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



The Level Manager provides spatial partitioning and dynamic loading/unloading of simulation entities for large worlds. It tracks "performers" (entities like models or actors) as they move through the world, loading only the simulation entities near active performers and unloading distant ones. This enables efficient simulation of large environments by keeping memory usage and computational costs proportional to the currently relevant portion of the world.

For information about the physics system that processes loaded entities, see [Physics Integration](#4.1). For details on entity creation from SDF, see [SDF Entity Creation](#4.2).

## Purpose and Scope

The Level Manager divides a world into spatial regions called "levels," each containing a set of entities (models, actors, lights, joints). As performers move through the world, the Level Manager:

- Detects when performers enter or exit level volumes.
- Loads entities belonging to newly active levels.
- Unloads entities from levels no longer occupied by performers.
- Maintains a default level for entities not assigned to specific levels.
- Provides runtime services to designate new performers.

This system is primarily used for distributed simulation and memory optimization in large-scale environments.

**Sources:** [src/LevelManager.hh:51-78](), [src/LevelManager.cc:68-91]()

## Core Concepts

### Levels

A level is a spatial volume (axis-aligned box) containing a set of named entities. Each level is represented as an entity in the ECM with the following components:

| Component | Purpose |
|-----------|---------|
| `components::Level` | Marks the entity as a level [src/LevelManager.cc:46](). |
| `components::Pose` | Position and orientation of the level volume [src/LevelManager.cc:58](). |
| `components::Geometry` | Box shape defining the level's spatial extent [src/LevelManager.cc:43](). |
| `components::LevelEntityNames` | Set of entity names belonging to this level [src/LevelManager.cc:48](). |
| `components::LevelBuffer` | Additional buffer distance around the level [src/LevelManager.cc:47](). |

**Sources:** [src/LevelManager.cc:274-334](), [src/LevelManager.cc:41-61]()

### Performers

Performers are entities that trigger level loading. A performer has a bounding volume (currently a box) and tracks which levels it currently intersects. Performer entities include:

| Component | Purpose |
|-----------|---------|
| `components::Performer` | Marks the entity as a performer [src/LevelManager.cc:55](). |
| `components::PerformerRef` | Name of the model/actor this performer tracks [src/LevelManager.cc:160](). |
| `components::PerformerLevels` | Set of level entities this performer currently occupies [src/LevelManager.cc:56](). |
| `components::Geometry` | Box shape defining the performer's volume [src/LevelManager.cc:165](). |
| `components::ParentEntity` | The model/actor entity being tracked [src/LevelManager.cc:54](). |

Performers are children of the models or actors they track in the entity hierarchy [src/LevelManager.hh:57-69]().

**Sources:** [src/LevelManager.cc:121-180](), [src/LevelManager.hh:51-69]()

### Default Level

The default level is a special level that contains all entities not explicitly assigned to other levels [src/LevelManager.hh:54-55](). It is always active and loaded. Entities spawned at runtime are automatically added to the default level [src/LevelManager.hh:75]().

**Sources:** [src/LevelManager.cc:338-446](), [src/LevelManager.hh:96-98]()

### Level Buffers

Each level has a buffer zone extending beyond its defined volume. When a performer exits a level but remains within the buffer, the level stays loaded. The level only unloads when the performer exits both the level volume and the buffer [tutorials/levels.md:74-75](). However, entering a level through its buffer zone does not trigger loading—the performer must enter the actual level volume [tutorials/levels.md:12-15]().

**Sources:** [src/LevelManager.cc:540-570](), [tutorials/levels.md:12-15]()

## Architecture Overview

### Entity Hierarchy

```mermaid
graph TB
    World["World Entity<br/>(components::World)"]
    DefaultLevel["Default Level Entity<br/>(components::DefaultLevel,<br/>components::Level)"]
    Level1["Level Entity<br/>(components::Level,<br/>components::LevelEntityNames)"]
    Level2["Level Entity<br/>(components::Level)"]
    
    Model1["Model Entity<br/>(components::Model)"]
    Performer1["Performer Entity<br/>(components::Performer,<br/>components::PerformerRef)"]
    
    Model2["Model Entity<br/>(in default level)"]
    Model3["Model Entity<br/>(in level1)"]
    
    Actor1["Actor Entity<br/>(components::Actor)"]
    Light1["Light Entity<br/>(components::Light)"]
    
    World --> DefaultLevel
    World --> Level1
    World --> Level2
    World --> Model1
    World --> Model2
    World --> Model3
    World --> Actor1
    World --> Light1
    
    Model1 --> Performer1
```

**Hierarchy Characteristics:**
- Level entities are direct children of the world entity [src/LevelManager.hh:57-61]().
- Performer entities are direct children of their associated model/actor entities [src/LevelManager.hh:57-61]().
- The default level entity exists but does not parent any entities [src/LevelManager.hh:54-55]().
- Models, actors, lights, and joints are children of the world entity [src/LevelManager.hh:61-68]().

**Sources:** [src/LevelManager.hh:51-69](), [src/LevelManager.cc:338-350]()

### LevelManager Class Structure

```mermaid
classDiagram
    class LevelManager {
        -SimulationRunner* runner
        -unique_ptr~SdfEntityCreator~ entityCreator
        -set~Entity~ activeLevels
        -set~string~ activeEntityNames
        -unordered_map~string,Entity~ performerMap
        -set~string~ entityNamesInLevels
        -bool useLevels
        -transport::Node node
        
        +LevelManager(SimulationRunner* runner, bool useLevels)
        +UpdateLevelsState()
        +ReadLevelPerformerInfo(sdf::World world)
        +ConfigureDefaultLevel()
        -ReadPerformers(sdf::Plugin plugin)
        -ReadLevels(sdf::Plugin plugin)
        -LoadActiveEntities(set~string~ namesToLoad)
        -UnloadInactiveEntities(set~string~ namesToUnload)
        -OnSetPerformer(msgs::StringMsg req, msgs::Boolean rep)
        -CreatePerformerEntity(string name, sdf::Geometry geom)
        -IsLevelActive(Entity entity)
        -UnloadLevel(Entity entity)
    }
    
    class SimulationRunner {
        +EntityComponentManager entityCompMgr
        +EventManager eventMgr
        +sdf::World sdfWorld
    }
    
    class SdfEntityCreator {
        +CreateEntities(sdf::Model model)
        +RequestRemoveEntity(Entity entity)
    }
    
    LevelManager --> SimulationRunner : "uses runner->entityCompMgr"
    LevelManager --> SdfEntityCreator : "manages entity lifecycle"
```

**Sources:** [src/LevelManager.hh:77-178](), [src/LevelManager.cc:69-91]()

## Level Loading and Unloading Pipeline

### Update Cycle Flowchart

```mermaid
flowchart TD
    Start["UpdateLevelsState()"]
    ProcessPerformers["Process pending<br/>performersToAdd queue"]
    CreatePerf["CreatePerformerEntity()"]
    
    LoadDefault["Check default level:<br/>always mark for loading"]
    
    EachPerformer["For each performer with<br/>components::PerformerLevels"]
    GetPose["Get performer parent pose<br/>(model/actor pose)"]
    CalcVolume["Calculate performer<br/>AxisAlignedBox volume"]
    
    EachLevel["For each level entity"]
    CalcLevelVolume["Calculate level volume<br/>and buffer volume"]
    CheckIntersect{"Performer intersects<br/>level volume?"}
    
    MarkLoad["Add level to levelsToLoad<br/>Add to performer's active levels"]
    CheckActive{"Level currently<br/>active?"}
    CheckBuffer{"Performer in<br/>buffer zone?"}
    MarkUnload["Add level to levelsToUnload"]
    
    FilterUnload["Remove levels from<br/>levelsToUnload if in levelsToLoad"]
    DetermineNames["Build entityNamesToLoad:<br/>names in levelsToLoad<br/>not in activeEntityNames"]
    
    UnloadEntities["UnloadInactiveEntities():<br/>Remove entity via<br/>SdfEntityCreator"]
    LoadEntities["LoadActiveEntities():<br/>Create entities via<br/>SdfEntityCreator"]
    
    UpdateActive["Update activeLevels set<br/>Update activeEntityNames set"]
    End["End"]
    
    Start --> ProcessPerformers
    ProcessPerformers --> CreatePerf
    CreatePerf --> LoadDefault
    LoadDefault --> EachPerformer
    
    EachPerformer --> GetPose
    GetPose --> CalcVolume
    CalcVolume --> EachLevel
    
    EachLevel --> CalcLevelVolume
    CalcLevelVolume --> CheckIntersect
    
    CheckIntersect -->|Yes| MarkLoad
    CheckIntersect -->|No| CheckActive
    
    CheckActive -->|Yes| CheckBuffer
    CheckActive -->|No| EachLevel
    
    CheckBuffer -->|In buffer| MarkLoad
    CheckBuffer -->|Outside buffer| MarkUnload
    
    MarkLoad --> EachLevel
    MarkUnload --> EachLevel
    
    EachLevel -->|More levels| CalcLevelVolume
    EachLevel -->|Done| EachPerformer
    
    EachPerformer -->|More performers| GetPose
    EachPerformer -->|Done| FilterUnload
    
    FilterUnload --> DetermineNames
    DetermineNames --> UnloadEntities
    UnloadEntities --> LoadEntities
    LoadEntities --> UpdateActive
    UpdateActive --> End
```

**Sources:** [src/LevelManager.cc:449-650]()

### Intersection Detection Algorithm

The system uses axis-aligned bounding box (AABB) intersection to determine when a performer enters or exits a level:

**Level Volume Calculation:**
```cpp
// Logic from src/LevelManager.cc:513-571
center = level.pose.position;
size = level.geometry.box.size;
levelRegion = AABB(center - size/2, center + size/2);
bufferRegion = AABB(center - (size/2 + buffer), center + (size/2 + buffer));
```

**Performer Volume Calculation:**
```cpp
// Logic from src/LevelManager.cc:513-571
center = performer.parent.pose.position;
size = performer.geometry.box.size;
performerVolume = AABB(center - size/2, center + size/2);
```

**Intersection Logic:**
1. If `performerVolume.Intersects(levelRegion)` → Load level, add to active [src/LevelManager.cc:540-545]().
2. Else if level is active AND `performerVolume.Intersects(bufferRegion)` → Keep level loaded [src/LevelManager.cc:551-556]().
3. Else if level is active → Unload level [src/LevelManager.cc:564-569]().

**Sources:** [src/LevelManager.cc:513-571]()

## Component Data Flow

```mermaid
graph LR
    subgraph "SDF Definition"
        SdfPlugin["sdf::Plugin<br/>'gz::sim'<br/>with level/performer tags"]
    end
    
    subgraph "Reading Phase"
        ReadInfo["ReadLevelPerformerInfo()"]
        ReadPerf["ReadPerformers()"]
        ReadLvl["ReadLevels()"]
        ConfigDefault["ConfigureDefaultLevel()"]
    end
    
    subgraph "ECM Components"
        PerfEnt["Performer Entity:<br/>components::Performer<br/>components::PerformerRef<br/>components::PerformerLevels<br/>components::Geometry"]
        
        LevelEnt["Level Entity:<br/>components::Level<br/>components::LevelEntityNames<br/>components::LevelBuffer<br/>components::Geometry"]
        
        DefaultEnt["Default Level Entity:<br/>components::DefaultLevel<br/>components::LevelEntityNames"]
    end
    
    subgraph "Runtime Update"
        UpdateState["UpdateLevelsState()"]
        LoadEnt["LoadActiveEntities()"]
        UnloadEnt["UnloadInactiveEntities()"]
    end
    
    subgraph "Entity Creation"
        SdfCreator["SdfEntityCreator:<br/>CreateEntities()<br/>RequestRemoveEntity()"]
    end
    
    SdfPlugin --> ReadInfo
    ReadInfo --> ReadPerf
    ReadInfo --> ReadLvl
    ReadInfo --> ConfigDefault
    
    ReadPerf --> PerfEnt
    ReadLvl --> LevelEnt
    ConfigDefault --> DefaultEnt
    
    PerfEnt --> UpdateState
    LevelEnt --> UpdateState
    DefaultEnt --> UpdateState
    
    UpdateState --> LoadEnt
    UpdateState --> UnloadEnt
    
    LoadEnt --> SdfCreator
    UnloadEnt --> SdfCreator
```

**Sources:** [src/LevelManager.cc:94-118](), [src/LevelManager.cc:449-650]()

## SDF Configuration

### Level Definition

Levels are defined in the world's `gz::sim` plugin element [src/LevelManager.cc:98-102]():

```xml
<sdf>
  <world name="example">
    <plugin filename="gz-sim" name="gz::sim">
      <!-- Level definition -->
      <level name="level1">
        <pose>40 0 0 0 0 0</pose>
        <geometry>
          <box>
            <size>20 20 10</size>
          </box>
        </geometry>
        <buffer>5.0</buffer>
        <ref>tile_1</ref>
        <ref>tile_2</ref>
      </level>
    </plugin>
  </world>
</sdf>
```

**Level Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Unique identifier for the level [src/LevelManager.cc:274](). |
| `pose` | Pose3d | Center position and orientation of level volume [src/LevelManager.cc:289](). |
| `geometry/box/size` | Vector3d | Dimensions of the level's bounding box [src/LevelManager.cc:304](). |
| `buffer` | double | Additional buffer distance (must be ≥ 0) [src/LevelManager.cc:317](). |
| `ref` | string(s) | Names of entities in this level [src/LevelManager.cc:323](). |

**Sources:** [src/LevelManager.cc:261-335]()

### Performer Definition

```xml
<performer name="camera_performer">
  <ref>camera_model</ref>
  <geometry>
    <box>
      <size>1 1 1</size>
    </box>
  </geometry>
</performer>
```

**Performer Parameters:**

| Parameter | Type | Description |
|-----------|------|-------------|
| `name` | string | Unique identifier for the performer [src/LevelManager.cc:135](). |
| `ref` | string | Name of existing model or actor to track [src/LevelManager.cc:139](). |
| `geometry/box/size` | Vector3d | Dimensions of the performer's bounding volume [src/LevelManager.cc:155](). |

**Sources:** [src/LevelManager.cc:121-180]()

## Runtime Performer Management

### Service Interface

Performers can be added at runtime via the gz-transport service [src/LevelManager.cc:82-90]():

**Service:** `/world/{world_name}/level/set_performer`

**Request Type:** `gz::msgs::StringMsg`
- `data`: Name of an existing model to designate as a performer [src/LevelManager.cc:197]().

**Response Type:** `gz::msgs::Boolean`
- `data`: `true` if performer was created successfully, `false` otherwise [src/LevelManager.cc:198]().

**Implementation Flow:**

```mermaid
sequenceDiagram
    participant Client
    participant Service["OnSetPerformer()"]
    participant Queue["performersToAdd"]
    participant Update["UpdateLevelsState()"]
    participant Creator["CreatePerformerEntity()"]
    participant ECM["EntityComponentManager"]
    
    Client->>Service: StringMsg(model_name)
    Service->>Queue: Add (name, default_geometry)
    Service-->>Client: Boolean(true)
    
    Note over Update: Next simulation cycle
    Update->>Queue: Process pending performers
    Update->>Creator: CreatePerformerEntity(name, geom)
    Creator->>ECM: Find model by name
    Creator->>ECM: Create performer entity
    Creator->>ECM: Set parent to model
```

**Thread Safety:** The service callback uses `performerToAddMutex` to safely queue performers for creation in the main simulation thread [src/LevelManager.cc:211-213]().

**Sources:** [src/LevelManager.cc:183-258](), [src/LevelManager.hh:130-131]()

## Entity Loading and Unloading

### LoadActiveEntities

Loads entities for newly active levels by iterating through the world's SDF and creating entities that match the requested names [src/LevelManager.cc:653-654]():

**Algorithm:**
- For each entity type (Model, Actor, Light, Joint) [src/LevelManager.cc:660-716]():
    - For each entity in `sdfWorld`:
        - If `entity.name` in `namesToLoad` AND not already loaded:
            - `entityCreator->CreateEntities(entity)` [src/LevelManager.cc:671]().
            - `entityCreator->SetParent(entity, worldEntity)` [src/LevelManager.cc:672]().

**Sources:** [src/LevelManager.cc:653-727]()

### UnloadInactiveEntities

Removes entities from the ECM when their levels become inactive [src/LevelManager.cc:730-731]():

**Algorithm:**
- For each entity type (Model, Actor, Light, Joint) [src/LevelManager.cc:734-768]():
    - For each entity in ECM with `components::<Type>`, `components::Name`:
        - If `entity.name` in `namesToUnload`:
            - `entityCreator->RequestRemoveEntity(entity, recursive=true)` [src/LevelManager.cc:745]().

**Removal Timing:** Entity removal requests are processed in the next simulation iteration, requiring multiple update cycles to fully unload a level [test/integration/level_manager.cc:164-165]().

**Sources:** [src/LevelManager.cc:730-774](), [test/integration/level_manager.cc:162-171]()

## Integration with SimulationRunner

The LevelManager is instantiated by `SimulationRunner` and called during world initialization and updates:

**Initialization Sequence:**
1. `SimulationRunner` creates `LevelManager` with `useLevels` flag from `ServerConfig` [src/LevelManager.cc:69-70]().
2. `LevelManager::ReadLevelPerformerInfo(sdfWorld)` parses level/performer definitions [src/LevelManager.cc:94-95]().
3. `LevelManager::ConfigureDefaultLevel()` sets up the default level [src/LevelManager.hh:98]().

**Update Sequence:**
- `UpdateLevelsState()` is called each simulation cycle before physics update [src/LevelManager.hh:85-89]().
- Performers' poses are read from ECM [src/LevelManager.cc:494]().
- Level intersection calculations determine active levels [src/LevelManager.cc:540-571]().

**Sources:** [src/LevelManager.hh:83](), [src/LevelManager.cc:69-91]()

## Assumptions and Limitations

### Current Assumptions

1. **Static Level Entities:** Entities assigned to levels should not be modified during simulation. Component changes are not preserved when levels reload [src/LevelManager.hh:72-74]().
2. **No Deletion:** Level entities should not be deleted during simulation [src/LevelManager.hh:74]().
3. **Box Geometry Only:** Level volumes must be axis-aligned boxes [src/LevelManager.cc:282-287]().
4. **Runtime Spawns to Default:** Entities spawned during simulation are added to the default level only [src/LevelManager.hh:75]().

**Sources:** [src/LevelManager.hh:70-76](), [src/LevelManager.cc:282-287]()

---

# Page: Rendering and Visualization

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/standalone/marker/CMakeLists.txt](examples/standalone/marker/CMakeLists.txt)
- [examples/standalone/marker/README.md](examples/standalone/marker/README.md)
- [examples/standalone/marker/marker.cc](examples/standalone/marker/marker.cc)
- [examples/worlds/advanced_lift_drag_system.sdf](examples/worlds/advanced_lift_drag_system.sdf)
- [include/gz/sim/rendering/SceneManager.hh](include/gz/sim/rendering/SceneManager.hh)
- [src/Conversions.cc](src/Conversions.cc)
- [src/Conversions_TEST.cc](src/Conversions_TEST.cc)
- [src/rendering/CMakeLists.txt](src/rendering/CMakeLists.txt)
- [src/rendering/MarkerManager.cc](src/rendering/MarkerManager.cc)
- [src/rendering/RenderUtil.cc](src/rendering/RenderUtil.cc)
- [src/rendering/SceneManager.cc](src/rendering/SceneManager.cc)
- [src/systems/advanced_lift_drag/AdvancedLiftDrag.cc](src/systems/advanced_lift_drag/AdvancedLiftDrag.cc)
- [src/systems/advanced_lift_drag/AdvancedLiftDrag.hh](src/systems/advanced_lift_drag/AdvancedLiftDrag.hh)
- [src/systems/advanced_lift_drag/CMakeLists.txt](src/systems/advanced_lift_drag/CMakeLists.txt)
- [src/systems/sensors/CMakeLists.txt](src/systems/sensors/CMakeLists.txt)
- [src/systems/sensors/Sensors.cc](src/systems/sensors/Sensors.cc)
- [src/systems/sensors/Sensors.hh](src/systems/sensors/Sensors.hh)
- [test/integration/added_mass.cc](test/integration/added_mass.cc)
- [test/integration/components.cc](test/integration/components.cc)

</details>



This page documents the rendering and visualization architecture in Gazebo Sim. It covers how simulation state is transformed into rendered visuals for sensors and GUI displays, including the separation between headless rendering (for sensors) and GUI visualization, the multi-threaded rendering pipeline, and scene state synchronization mechanisms.

The four main subsystems are each documented in a child page: **page 5.1** covers `RenderUtil` and `SceneManager`, **page 5.2** covers the `Sensors` system and render thread, **page 5.3** covers `SceneBroadcaster`, and **page 5.4** covers `MarkerManager`. For GUI plugin development, see page 8.4.

---

## Overview

The rendering and visualization system in Gazebo Sim is designed with several key architectural principles:

- **Decoupled rendering**: The simulation core (ECM) is independent of rendering, allowing headless operation.
- **Multi-threaded execution**: Rendering occurs in a separate thread to avoid blocking simulation.
- **Dual rendering modes**: Sensors render on the server side; GUI can connect locally or remotely.
- **Lazy synchronization**: Visual state updates only when changes occur in the ECM.
- **Multiple backends**: Support for different rendering engines (OGRE2, etc.) via `gz-rendering`.

The system consists of three major subsystems: the **RenderUtil** (coordination layer), the **SceneManager** (scene graph management), and the **Sensors System** (render thread orchestration).

Sources: [src/rendering/RenderUtil.cc:111-146](), [src/systems/sensors/Sensors.cc:133-210]()

---

## Architecture Overview

Title: Rendering and Visualization Architecture
```mermaid
graph TB
    subgraph "Simulation Core"
        ECM["EntityComponentManager<br/>(ECS data)"]
        SimRunner["SimulationRunner<br/>(main simulation loop)"]
    end
    
    subgraph "Rendering Coordination Layer"
        RenderUtil["RenderUtil<br/>UpdateFromECM()<br/>Update()"]
        UpdateMutex["updateMutex<br/>(protects rendering data)"]
    end
    
    subgraph "Scene Management"
        SceneManager["SceneManager<br/>CreateVisual()<br/>CreateModel()"]
        Scene["rendering::ScenePtr<br/>(gz-rendering scene)"]
        Visuals["std::unordered_map<br/>Entity → VisualPtr"]
    end
    
    subgraph "Sensors System (Separate Thread)"
        SensorsSystem["Sensors System<br/>PostUpdate()"]
        RenderThread["RenderThread<br/>RunOnce()"]
        SensorManager["sensors::Manager<br/>RunOnce()"]
        RenderCv["renderCv<br/>(condition variable)"]
    end
    
    subgraph "gz-rendering Backend"
        RenderingScene["rendering::Scene<br/>PreRender() / PostRender()"]
        OGRE2["OGRE2 Engine<br/>(GPU rendering)"]
    end
    
    SimRunner --> ECM
    ECM --> |"UpdateFromECM()"| RenderUtil
    RenderUtil --> UpdateMutex
    UpdateMutex --> SceneManager
    SceneManager --> Scene
    SceneManager --> Visuals
    
    SensorsSystem --> |"signals"| RenderCv
    RenderCv --> RenderThread
    RenderThread --> |"Update()"| RenderUtil
    RenderThread --> SensorManager
    RenderThread --> RenderingScene
    
    Scene --> RenderingScene
    RenderingScene --> OGRE2
```

**Rendering Architecture Flow**

The diagram shows the flow of data from the simulation's `EntityComponentManager` through the rendering coordination layer to the final GPU rendering. The key separation is between the main simulation thread (which updates `RenderUtil` via `UpdateFromECM()`) and the render thread (which calls `Update()` to apply changes to the scene).

Sources: [src/rendering/RenderUtil.cc:111-146](), [src/systems/sensors/Sensors.cc:133-210](), [src/rendering/SceneManager.cc:86-150]()

---

## Core Rendering Components

> Complete documentation for `RenderUtil` and `SceneManager`—including all entity creation flows, pose update mechanics, and `UpdateECM` write-back—is in **page 5.1**.

### RenderUtil

The `RenderUtil` class serves as the bridge between the Entity-Component-System (ECM) and the rendering scene. It operates in two phases:

**Phase 1: Collect Changes from ECM (main thread)**
- `CreateRenderingEntities()` is called to handle initial and runtime entity creation via `_ecm.Each` and `_ecm.EachNew`. [src/rendering/RenderUtil.cc:120-137]()
- Gathers new/modified/removed entities from the ECM. [src/rendering/RenderUtil.cc:139-142]()
- Stores pending changes in thread-safe containers.

**Phase 2: Apply Changes to Scene (render thread)**
- `UpdateRenderingEntities()` is called from the render thread. [src/rendering/RenderUtil.cc:145-146]()
- Creates/updates/removes rendering objects in the scene graph. [src/rendering/RenderUtil.cc:139-141]()
- Delegates to `SceneManager` for actual scene modifications.

Sources: [src/rendering/RenderUtil.cc:111-146]()

### SceneManager

The `SceneManager` maintains the mapping between simulation entities and rendering objects. It provides factory methods for creating visual elements and manages the scene graph hierarchy.

**Core Responsibilities:**
- Create rendering visuals, lights, actors, and other scene objects. [src/rendering/SceneManager.cc:97-120]()
- Maintain entity-to-visual mappings (`std::unordered_map<Entity, rendering::VisualPtr> visuals`). [src/rendering/SceneManager.cc:97-98]()
- Handle geometry loading (boxes, spheres, meshes, heightmaps, etc.). [src/rendering/SceneManager.cc:24-35]()
- Manage parent-child relationships in the scene graph. [src/rendering/SceneManager.cc:203-213]()

**Key Methods:**

| Method | Returns | Purpose |
|--------|---------|---------|
| `CreateModel()` | `rendering::VisualPtr` | Create a model visual node [src/rendering/SceneManager.cc:187-213]() |
| `CreateLink()` | `rendering::VisualPtr` | Create a link visual node |
| `CreateVisual()` | `rendering::VisualPtr` | Create a visual with geometry |
| `CreateLight()` | `rendering::LightPtr` | Create a light source [src/rendering/SceneManager.cc:109-110]() |

Sources: [src/rendering/SceneManager.cc:86-123](), [src/rendering/SceneManager.cc:187-213]()

---

## Sensor Rendering System

> See **page 5.2** for complete documentation of the `Sensors` system including all supported sensor types, battery integration, and SDF configuration parameters.

### Render Thread Architecture

The `Sensors` system runs rendering in a dedicated thread (`renderThread`) to prevent blocking the main simulation loop. This architecture allows sensors to render asynchronously at their own update rates.

Title: Sensor Render Thread Synchronization
```mermaid
sequenceDiagram
    participant Main as Main Thread<br/>(Simulation)
    participant Sensors as Sensors::PostUpdate()
    participant RT as Render Thread<br/>(renderThread)
    participant Scene as rendering::Scene
    participant SM as sensors::Manager

    Note over Main: Simulation step completes
    Main->>Sensors: PostUpdate()
    
    Sensors->>Sensors: Lock renderMutex
    
    alt Render not in progress
        Sensors->>Sensors: updateAvailable = true
        Sensors->>RT: notify renderCv
        Note over Sensors: Returns immediately
    else Render in progress
        Sensors->>Sensors: Wait on renderCv
        Sensors->>Sensors: updateAvailable = true
        Sensors->>RT: notify renderCv
    end
    
    Note over RT: Wait on renderCv
    RT->>RT: Lock renderUtilMutex
    RT->>RT: renderUtil.Update()
    RT->>RT: Unlock renderUtilMutex
    
    RT->>SM: RunOnce()
    Note over SM: Sensors capture data
    
    RT->>RT: Lock renderMutex
    RT->>RT: updateAvailable = false
    RT->>Sensors: notify renderCv
    RT->>RT: Unlock renderMutex
```

Sources: [src/systems/sensors/Sensors.cc:183-210](), [src/systems/sensors/Sensors.cc:133-137]()

---

## Scene State Synchronization

### SceneBroadcaster System

The `SceneBroadcaster` system publishes simulation state changes over `gz-transport` each `PostUpdate`, enabling remote visualization and monitoring. GUI clients subscribe to these topics and apply the serialized state to their local ECM copy. For complete documentation of all topics, services, and state formats, see **page 5.3**.

### Marker Manager

The `MarkerManager` class (`src/rendering/MarkerManager.cc`) manages runtime marker visualization—transient visual elements (arrows, boxes, spheres, cylinders, lines, text) that external processes can create or delete over `gz-transport` at runtime. It is owned by `RenderUtil` and receives the current simulation time each frame via `SetSimTime()`. [src/rendering/MarkerManager.cc:216-220]()

| Transport endpoint | Message type | Purpose |
|--------------------|--------------|---------|
| `/marker` | `gz.msgs.Marker` | Add, modify, or delete a single marker [src/rendering/MarkerManager.cc:188-193]() |
| `/marker_array` | `gz.msgs.Marker_V` | Batch marker operations [src/rendering/MarkerManager.cc:196-201]() |
| `/marker/list` | `gz.msgs.Marker_V` | List all active markers [src/rendering/MarkerManager.cc:180-185]() |

Each marker has an optional `lifetime`. A lifetime of zero means the marker persists indefinitely until explicitly deleted. [src/rendering/MarkerManager.cc:101-104]()

For complete documentation of marker actions, geometry types, and the `gz.msgs.Marker` message format, see **page 5.4**.

Sources: [src/rendering/MarkerManager.cc:48-133](), [src/rendering/MarkerManager.cc:163-207]()

---

## Data Management and Conversions

Gazebo Sim provides a robust conversion system to bridge between SDF, Gazebo Messages, and Rendering types. This is heavily utilized in `SceneManager` and `RenderUtil` to translate ECM components into rendering objects.

| From Type | To Type | Source |
|-----------|---------|--------|
| `sdf::Collision` | `msgs::Collision` | [src/Conversions.cc:141-151]() |
| `sdf::Geometry` | `msgs::Geometry` | [src/Conversions.cc:166-230]() |
| `msgs::Pose` | `math::Pose3d` | [src/Conversions.cc:124-138]() |
| `std::string` | `msgs::Entity_Type` | [src/Conversions.cc:86-121]() |

Sources: [src/Conversions.cc:1-230]()

---

# Page: Rendering Architecture

# Rendering Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/nested_model.sdf](examples/worlds/nested_model.sdf)
- [examples/worlds/particle_emitter.sdf](examples/worlds/particle_emitter.sdf)
- [src/Conversions.cc](src/Conversions.cc)
- [src/Conversions_TEST.cc](src/Conversions_TEST.cc)
- [src/rendering/CMakeLists.txt](src/rendering/CMakeLists.txt)
- [src/rendering/RenderUtil.cc](src/rendering/RenderUtil.cc)
- [src/rendering/SceneManager.cc](src/rendering/SceneManager.cc)
- [src/systems/particle_emitter/ParticleEmitter.cc](src/systems/particle_emitter/ParticleEmitter.cc)
- [src/systems/particle_emitter/ParticleEmitter.hh](src/systems/particle_emitter/ParticleEmitter.hh)
- [src/systems/sensors/CMakeLists.txt](src/systems/sensors/CMakeLists.txt)
- [src/systems/sensors/Sensors.cc](src/systems/sensors/Sensors.cc)
- [src/systems/sensors/Sensors.hh](src/systems/sensors/Sensors.hh)
- [test/integration/components.cc](test/integration/components.cc)
- [test/integration/particle_emitter.cc](test/integration/particle_emitter.cc)
- [test/worlds/nested_model.sdf](test/worlds/nested_model.sdf)
- [test/worlds/particle_emitter.sdf](test/worlds/particle_emitter.sdf)

</details>



This page describes how gz-sim translates simulation state from the `EntityComponentManager` (ECM) into renderable scene objects managed by `gz-rendering`. It covers the `RenderUtil` and `SceneManager` classes, the two-phase ECM↔rendering data flow, and the handling of models, links, visuals, lights, actors, and particle emitters.

---

## Overview

Rendering in gz-sim operates in two independent contexts that each maintain a separate `gz-rendering` scene:

| Context | Owner | Purpose |
|---|---|---|
| **Server-side** | `Sensors` system | GPU rendering for sensor data (cameras, lidars, etc.) |
| **GUI-side** | `GzSceneManager` / 3D scene GUI plugin | Interactive 3D viewport in the GUI process |

Both contexts use the same `RenderUtil` and `SceneManager` classes. `RenderUtil` acts as the bridge between the ECM and the rendering scene. It is not a system itself; it is a helper class instantiated and driven by the systems that need rendering, such as the `Sensors` system [src/systems/sensors/Sensors.cc:143]().

---

## Key Classes

### `RenderUtil`

Defined in [src/rendering/RenderUtil.cc:112](), declared in `gz/sim/rendering/RenderUtil.hh`.

`RenderUtil` owns a `SceneManager` and a `MarkerManager`. Its responsibilities are:

- **`UpdateFromECM`** — called each simulation step on the simulation thread. Reads ECM state and queues scene modifications (creations, updates, removals) into staging data structures.
- **`Update`** — called on the render thread. Drains the staging queues and applies all pending changes to the live `gz-rendering` scene via `SceneManager`.
- **`UpdateECM`** — writes render-side results back to the ECM (actor world poses, sensor topic names, command component cleanup).

The class uses the pimpl pattern; all state lives in `RenderUtilPrivate` [src/rendering/RenderUtil.cc:112]().

### `SceneManager`

Defined in [src/rendering/SceneManager.cc:154](), declared in `gz/sim/rendering/SceneManager.hh`.

`SceneManager` maintains a pointer to the `gz-rendering` scene and maps each ECM `Entity` ID to a corresponding rendering object. It provides factory methods for creating all renderable types and owns the entity-to-object maps.

**Entity-to-object maps inside `SceneManagerPrivate`:**

| Map field | Key type | Value type |
|---|---|---|
| `visuals` | `Entity` | `rendering::VisualPtr` |
| `actors` | `Entity` | `rendering::MeshPtr` |
| `lights` | `Entity` | `rendering::LightPtr` |
| `particleEmitters` | `Entity` | `rendering::ParticleEmitterPtr` |
| `projectors` | `Entity` | `rendering::ProjectorPtr` |
| `sensors` | `Entity` | `rendering::SensorPtr` |
| `actorSkeletons` | `Entity` | `common::SkeletonPtr` |
| `actorTrajectories` | `Entity` | `vector<common::TrajectoryInfo>` |

Sources: [src/rendering/SceneManager.cc:86-150]()

---

## Architecture Diagram

**Diagram: RenderUtil and SceneManager relationships**

```mermaid
graph TD
    subgraph "Simulation Thread"
        ECM["EntityComponentManager"]
        SensSystem["Sensors System\n(ISystemPostUpdate)"]
        RU_UFE["RenderUtil::UpdateFromECM()"]
        RU_UE["RenderUtil::UpdateECM()"]
    end

    subgraph "RenderUtilPrivate (staging buffers)"
        NM["newModels\nnewLinks\nnewVisuals\nnewActors\nnewLights\nnewSensors\nnewParticleEmitters\nnewProjectors"]
        RM["removeEntities"]
        UP["entityPoses\nentityLights\nentityVisuals\nactorTransforms\nactorAnimationData"]
        MX["updateMutex"]
    end

    subgraph "Render Thread"
        RU_UP["RenderUtil::Update()"]
        SM["SceneManager"]
        GZR["gz-rendering Scene"]
    end

    ECM -->|"reads component state"| RU_UFE
    RU_UFE -->|"lock updateMutex"| NM
    RU_UFE -->|"lock updateMutex"| RM
    RU_UFE -->|"lock updateMutex"| UP
    RU_UE -->|"writes WorldPose\nSensorTopic\nremoves Cmd components"| ECM

    RU_UP -->|"lock updateMutex, drain queues"| SM
    SM -->|"CreateModel, CreateLink\nCreateVisual, CreateLight\nCreateActor, etc."| GZR

    SensSystem -->|"calls"| RU_UFE
    SensSystem -->|"calls"| RU_UP
    SensSystem -->|"calls"| RU_UE
```

Sources: [src/rendering/RenderUtil.cc:112-192](), [src/rendering/SceneManager.cc:86-150]()

---

## Data Flow: ECM → Rendering Scene

**Diagram: UpdateFromECM internal dispatch**

```mermaid
sequenceDiagram
    participant SYS as "Sensors/GUI System"
    participant RU as "RenderUtil"
    participant RUP as "RenderUtilPrivate"
    participant ECM as "EntityComponentManager"
    participant SM as "SceneManager"
    participant GZR as "gz-rendering Scene"

    SYS->>RU: "UpdateFromECM(info, ecm)"
    RU->>RUP: "lock updateMutex"
    RUP->>ECM: "CreateRenderingEntities()\n→ EachNew<Model/Link/Visual/Light/Actor/Sensor/ParticleEmitter/Projector>"
    ECM-->>RUP: "queues into newModels, newLinks, etc."
    RUP->>ECM: "UpdateRenderingEntities()\n→ Each<Pose, WorldPose, LightCmd, VisualCmd, ActorAnimations>"
    ECM-->>RUP: "queues into entityPoses, entityLights, etc."
    RUP->>ECM: "RemoveRenderingEntities()\n→ EachRemoved<>"
    ECM-->>RUP: "queues into removeEntities"

    Note over RUP: "updateMutex released"

    SYS->>RU: "Update() [render thread]"
    RU->>SM: "CreateModel(id, sdf::Model, parentId)"
    RU->>SM: "CreateLink(id, sdf::Link, parentId)"
    RU->>SM: "CreateVisual(id, sdf::Visual, parentId)"
    RU->>SM: "CreateLight(id, sdf::Light, parentId)"
    RU->>SM: "CreateActor(id, sdf::Actor, parentId)"
    SM->>GZR: "scene->CreateVisual / CreateMesh / CreateLight / etc."
    RU->>SM: "RemoveVisualById(id)"
    RU->>SM: "UpdatePose(id, pose)"
```

Sources: [src/rendering/RenderUtil.cc:120-146](), [src/rendering/SceneManager.cc:187-213]()

### First Update vs. Runtime

`CreateRenderingEntities` distinguishes two phases:

- **`CreateEntitiesFirstUpdate`** — called once on the first simulation step. Uses `_ecm.Each<...>()` to iterate all existing entities. This populates the scene with pre-existing world content [src/rendering/RenderUtil.cc:128-129]().
- **`CreateEntitiesRuntime`** — called every subsequent step. Uses `_ecm.EachNew<...>()` to pick up only newly created entities [src/rendering/RenderUtil.cc:136-137]().

---

## Data Flow: Rendering → ECM

`RenderUtil::UpdateECM` runs on the simulation thread and writes render-side state back to the ECM. This handles synchronization of dynamic properties and cleanup of command components.

| Source (render side) | Target (ECM component) | Trigger |
|---|---|---|
| `newSensorTopics` map | `components::SensorTopic` | Sensor creation callback |
| `actorWorldPoses` map | `components::WorldPose` | Actor animation update |
| `LightCmd` component | `components::Light` updated | User command on light |
| `VisualCmd` component | `components::Material` updated | User command on visual |
| `ParticleEmitterCmd` | `components::ParticleEmitter` | User command on emitter |

Sources: [src/rendering/RenderUtil.cc:146](), [src/systems/particle_emitter/ParticleEmitter.cc:204-215]()

---

## Entity Type Mapping

`SceneManager` creates different `gz-rendering` object types depending on the ECM entity type and its associated components.

**Diagram: ECM entity → gz-rendering object type**

```mermaid
graph LR
    subgraph "ECM Entity + Component"
        ME["components::Model\n+ sdf::Model"]
        LE["components::Link\n+ sdf::Link"]
        VE["components::Visual\n+ sdf::Visual"]
        LTE["components::Light\n+ sdf::Light"]
        AE["components::Actor\n+ sdf::Actor"]
        PE["components::ParticleEmitter\n+ msgs::ParticleEmitter"]
        PJE["components::Projector\n+ sdf::Projector"]
        SE["components::Sensor\n+ sdf::Sensor"]
    end

    subgraph "SceneManager method"
        CM["CreateModel()"]
        CL["CreateLink()"]
        CV["CreateVisual()"]
        CLT["CreateLight()"]
        CA["CreateActor()"]
        CPE["CreateParticleEmitter()"]
        CPJ["CreateProjector()"]
    end

    subgraph "gz-rendering object"
        RV["rendering::VisualPtr\n(in visuals map)"]
        RM["rendering::MeshPtr\n(in actors map)"]
        RL["rendering::LightPtr\n(in lights map)"]
        RPE["rendering::ParticleEmitterPtr\n(in particleEmitters map)"]
        RPJ["rendering::ProjectorPtr\n(in projectors map)"]
        RS["rendering::SensorPtr\n(in sensors map)"]
    end

    ME --> CM --> RV
    LE --> CL --> RV
    VE --> CV --> RV
    LTE --> CLT --> RL
    AE --> CA --> RM
    PE --> CPE --> RPE
    PJE --> CPJ --> RPJ
    SE -->|"sensor callback"| RS
```

Sources: [src/rendering/SceneManager.cc:187-639](), [src/rendering/RenderUtil.cc:154-191]()

### Model and Link Visuals

Models and links are represented as empty `rendering::VisualPtr` containers in the rendering scene. Their purpose is to establish the scene graph hierarchy. Visuals (leaf nodes) are parented to links, which are parented to models.

Each rendering visual stores the ECM entity ID as user data: `modelVis->SetUserData("gazebo-entity", _id)` [src/rendering/SceneManager.cc:229]().

### Geometry and Material Loading

`SceneManager` translates SDF descriptions into rendering objects:

- **Geometry**: `SceneManager::LoadGeometry` converts `sdf::Geometry` (Box, Sphere, Cylinder, Mesh, Heightmap, etc.) into `rendering::GeometryPtr` [src/rendering/SceneManager.cc:649-825]().
- **Materials**: `SceneManager::LoadMaterial` translates `sdf::Material` to `rendering::MaterialPtr`, handling PBR, textures, and basic color properties [src/rendering/SceneManager.cc:827-930]().

### Particle Emitters

Particle emitters are managed via `components::ParticleEmitter`. The `ParticleEmitter` system [src/systems/particle_emitter/ParticleEmitter.cc:102]() handles the logic and transport, while `RenderUtil` translates these into `rendering::ParticleEmitterPtr` objects [src/rendering/SceneManager.cc:114-115](). Commands to modify emitters at runtime are passed via `components::ParticleEmitterCmd` [src/systems/particle_emitter/ParticleEmitter.cc:204]().

---

## Actor Animation

Actors (skinned meshes with skeleton animations) have a dedicated update path in `SceneManager`:

1. **Creation**: `CreateActor` loads the skeleton and trajectory data from `sdf::Actor`, populating `actorSkeletons` and `actorTrajectories` [src/rendering/SceneManager.cc:99-107]().
2. **Trajectory Calculation**: `ActorTrajectoryAt` computes the interpolation for a given simulation time [src/rendering/SceneManager.cc:135-136]().
3. **Skeleton Update**: Skeleton bone transforms are updated based on animation data received from the ECM or calculated from trajectories.

---

## Thread Safety

`RenderUtil` is designed to be used across two threads:

1. **Simulation Thread**: Executes `UpdateFromECM` and `UpdateECM`. It reads from the ECM and populates staging buffers [src/rendering/RenderUtil.cc:120-146]().
2. **Render Thread**: Executes `Update`. It drains the staging buffers and applies changes to the `gz-rendering` scene [src/rendering/RenderUtil.cc:144]().

Access to shared staging data (like `newModels`, `entityPoses`, etc.) is protected by a mutex inside `RenderUtilPrivate`.

Sources: [src/rendering/RenderUtil.cc:112-146](), [src/systems/sensors/Sensors.cc:195-209]()

---

# Page: Sensors System

# Sensors System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/python_system_loader.sdf](examples/worlds/python_system_loader.sdf)
- [include/gz/sim/EventManager.hh](include/gz/sim/EventManager.hh)
- [src/Conversions.cc](src/Conversions.cc)
- [src/Conversions_TEST.cc](src/Conversions_TEST.cc)
- [src/EventManager_TEST.cc](src/EventManager_TEST.cc)
- [src/rendering/CMakeLists.txt](src/rendering/CMakeLists.txt)
- [src/rendering/RenderUtil.cc](src/rendering/RenderUtil.cc)
- [src/rendering/SceneManager.cc](src/rendering/SceneManager.cc)
- [src/systems/air_pressure/AirPressure.cc](src/systems/air_pressure/AirPressure.cc)
- [src/systems/altimeter/Altimeter.cc](src/systems/altimeter/Altimeter.cc)
- [src/systems/imu/CMakeLists.txt](src/systems/imu/CMakeLists.txt)
- [src/systems/imu/Imu.cc](src/systems/imu/Imu.cc)
- [src/systems/imu/Imu.hh](src/systems/imu/Imu.hh)
- [src/systems/logical_camera/CMakeLists.txt](src/systems/logical_camera/CMakeLists.txt)
- [src/systems/logical_camera/LogicalCamera.cc](src/systems/logical_camera/LogicalCamera.cc)
- [src/systems/logical_camera/LogicalCamera.hh](src/systems/logical_camera/LogicalCamera.hh)
- [src/systems/magnetometer/Magnetometer.cc](src/systems/magnetometer/Magnetometer.cc)
- [src/systems/sensors/CMakeLists.txt](src/systems/sensors/CMakeLists.txt)
- [src/systems/sensors/Sensors.cc](src/systems/sensors/Sensors.cc)
- [src/systems/sensors/Sensors.hh](src/systems/sensors/Sensors.hh)
- [test/integration/actor_trajectory.cc](test/integration/actor_trajectory.cc)
- [test/integration/air_pressure_system.cc](test/integration/air_pressure_system.cc)
- [test/integration/altimeter_system.cc](test/integration/altimeter_system.cc)
- [test/integration/camera_sensor_background_from_scene.cc](test/integration/camera_sensor_background_from_scene.cc)
- [test/integration/components.cc](test/integration/components.cc)
- [test/integration/depth_camera.cc](test/integration/depth_camera.cc)
- [test/integration/gpu_lidar.cc](test/integration/gpu_lidar.cc)
- [test/integration/imu_system.cc](test/integration/imu_system.cc)
- [test/integration/logical_camera_system.cc](test/integration/logical_camera_system.cc)
- [test/integration/magnetometer_system.cc](test/integration/magnetometer_system.cc)
- [test/integration/rgbd_camera.cc](test/integration/rgbd_camera.cc)
- [test/integration/sensors_system.cc](test/integration/sensors_system.cc)
- [test/integration/sensors_system_battery.cc](test/integration/sensors_system_battery.cc)
- [test/integration/sensors_system_update_rate.cc](test/integration/sensors_system_update_rate.cc)
- [test/performance/level_manager.cc](test/performance/level_manager.cc)
- [test/worlds/camera_sensor_scene_background.sdf](test/worlds/camera_sensor_scene_background.sdf)
- [test/worlds/depth_camera_sensor.sdf](test/worlds/depth_camera_sensor.sdf)
- [test/worlds/gpu_lidar_sensor.sdf](test/worlds/gpu_lidar_sensor.sdf)
- [test/worlds/imu.sdf](test/worlds/imu.sdf)
- [test/worlds/logical_camera_sensor.sdf](test/worlds/logical_camera_sensor.sdf)
- [test/worlds/rgbd_camera_sensor.sdf](test/worlds/rgbd_camera_sensor.sdf)
- [test/worlds/sensor.sdf](test/worlds/sensor.sdf)

</details>



Sensor simulation in Gazebo Sim is handled by a collection of system plugins. The primary plugin — `gz::sim::systems::Sensors` — manages all rendering-based sensors (cameras, lidar, etc.) through an asynchronous render thread backed by `gz-rendering` and `gz-sensors`. A separate family of lightweight plugins (IMU, Altimeter, Magnetometer, AirPressure, LogicalCamera) handle physics-derived sensors that do not require GPU rendering.

For related information, see [Rendering Architecture](5.1) for `RenderUtil` and `SceneManager` internals.

## Sensor Plugin Categories

**Sensor type map: ECM component → system plugin → gz-sensors class**

| Sensor type | ECM component | System plugin | gz-sensors class |
|---|---|---|---|
| RGB camera | `components::Camera` | `gz-sim-sensors-system` | `sensors::CameraSensor` |
| Depth camera | `components::DepthCamera` | `gz-sim-sensors-system` | `sensors::DepthCameraSensor` |
| GPU lidar | `components::GpuLidar` | `gz-sim-sensors-system` | `sensors::GpuLidarSensor` |
| RGBD camera | `components::RgbdCamera` | `gz-sim-sensors-system` | `sensors::RgbdCameraSensor` |
| Thermal camera | `components::ThermalCamera` | `gz-sim-sensors-system` | `sensors::ThermalCameraSensor` |
| Segmentation camera | `components::SegmentationCamera` | `gz-sim-sensors-system` | `sensors::SegmentationCameraSensor` |
| Bounding box camera | `components::BoundingBoxCamera` | `gz-sim-sensors-system` | `sensors::BoundingBoxCameraSensor` |
| Wide angle camera | `components::WideAngleCamera` | `gz-sim-sensors-system` | `sensors::WideAngleCameraSensor` |
| IMU | `components::Imu` | `gz-sim-imu-system` | `sensors::ImuSensor` |
| Magnetometer | `components::Magnetometer` | `gz-sim-magnetometer-system` | `sensors::MagnetometerSensor` |
| Altimeter | `components::Altimeter` | `gz-sim-altimeter-system` | `sensors::AltimeterSensor` |
| Air pressure | `components::AirPressureSensor` | `gz-sim-air-pressure-system` | `sensors::AirPressureSensor` |
| Logical camera | `components::LogicalCamera` | `gz-sim-logical-camera-system` | `sensors::LogicalCameraSensor` |

**System plugin relationships**

Title: Sensors System Class Architecture
```mermaid
graph TD
    ECM["EntityComponentManager"]

    subgraph "gz-sim-sensors-system (Sensors)"
        SP["SensorsPrivate"]
        SM["sensors::Manager\n(sensorManager)"]
        RU["RenderUtil\n(renderUtil)"]
        RT["std::thread\n(renderThread)"]
        SP --> SM
        SP --> RU
        SP --> RT
    end

    subgraph "Non-rendering sensor systems"
        Imu["Imu system\n(ImuPrivate)"]
        Mag["Magnetometer system\n(MagnetometerPrivate)"]
        Alt["Altimeter system\n(AltimeterPrivate)"]
        Air["AirPressure system\n(AirPressurePrivate)"]
        LC["LogicalCamera system\n(LogicalCameraPrivate)"]
    end

    ECM --> |"Camera/GpuLidar/etc components"| SP
    ECM --> |"Imu component"| Imu
    ECM --> |"Magnetometer component"| Mag
    ECM --> |"Altimeter component"| Alt
    ECM --> |"AirPressureSensor component"| Air
    ECM --> |"LogicalCamera component"| LC

    SM --> |"publishes via gz-transport"| T["gz-transport topics"]
    Imu --> T
    Mag --> T
    Alt --> T
    Air --> T
    LC --> T
```

Sources:
- [src/systems/sensors/Sensors.cc:35-45]()
- [src/systems/sensors/Sensors.hh:56-102]()
- [src/systems/imu/Imu.cc:52-97]()
- [src/systems/altimeter/Altimeter.cc:53-93]()

## The `Sensors` System Plugin (Rendering-based)

The `Sensors` class ([src/systems/sensors/Sensors.hh:56-102]()) implements `ISystemConfigure`, `ISystemReset`, `ISystemUpdate`, and `ISystemPostUpdate`. All internal state lives in `SensorsPrivate`.

### `SensorsPrivate` Data Class

`SensorsPrivate` ([src/systems/sensors/Sensors.cc:133-330]()) contains the primary objects:

| Member | Type | Purpose |
|---|---|---|
| `sensorManager` | `sensors::Manager` | Owns and runs all gz-sensors sensor objects [src/systems/sensors/Sensors.cc:137]() |
| `renderUtil` | `RenderUtil` | Translates ECM state into the gz-rendering scene [src/systems/sensors/Sensors.cc:143]() |
| `renderThread` | `std::thread` | Dedicated thread for GPU rendering [src/systems/sensors/Sensors.cc:196]() |
| `initialized` | `std::atomic<bool>` | Set after initialization completes [src/systems/sensors/Sensors.cc:140]() |
| `running` | `std::atomic<bool>` | Controls the render thread loop [src/systems/sensors/Sensors.cc:184]() |
| `updateAvailable` | `std::atomic<bool>` | Signal: PostUpdate has new data ready [src/systems/sensors/Sensors.cc:190]() |
| `forceUpdate` | `std::atomic<bool>` | Forces a render even without active sensors [src/systems/sensors/Sensors.cc:193]() |
| `renderCv` | `std::condition_variable` | Synchronizes PostUpdate ↔ render thread [src/systems/sensors/Sensors.cc:209]() |
| `entityToIdMap` | `unordered_map<Entity, SensorId>` | Maps ECM entity to gz-sensors sensor ID [src/systems/sensors/Sensors.cc:181]() |
| `sensorIds` | `set<SensorId>` | All active sensor IDs [src/systems/sensors/Sensors.cc:146]() |

Sources: [src/systems/sensors/Sensors.cc:133-210]()

### SDF Configuration Parameters

The `Sensors` system reads these parameters from its `<plugin>` element in the world SDF:

| SDF element | Default | Description |
|---|---|---|
| `<render_engine>` | `"ogre2"` | Render engine name [src/systems/sensors/Sensors.hh:43]() |
| `<render_engine_api_backend>` | `""` | API backend (e.g., `"metal"` on macOS) |
| `<background_color>` | — | Override scene background color for sensors [src/systems/sensors/Sensors.hh:44]() |
| `<ambient_light>` | — | Override ambient light for sensors [src/systems/sensors/Sensors.hh:47]() |
| `<disable_on_drained_battery>` | `false` | Disable sensors when parent model battery depletes [src/systems/sensors/Sensors.hh:50]() |
| `<global_illumination type="vct">` | — | VCT global illumination parameters [src/systems/sensors/Sensors.cc:102-130]() |

Sources: [src/systems/sensors/Sensors.hh:41-55](), [src/systems/sensors/Sensors.cc:73-130]()

### Asynchronous `RenderThread`

Rendering runs entirely on a dedicated thread to avoid stalling `PostUpdate`. The thread lifecycle has two phases:

**Phase 1 — Initialization**
Blocks on `renderCv` until `doInit` is set. `PostUpdate` sets `doInit = true` when any rendering sensor component is first detected in the ECM. During init, `renderUtil.Init()` is called to create the render context and scene.

**Phase 2 — Steady state loop**
The thread waits for `updateAvailable` from `PostUpdate`. Once signaled, it applies scene changes via `renderUtil.Update()`, then calls `sensorManager.RunOnce()` to generate and publish sensor data.

Title: Render Thread Lifecycle
```mermaid
stateDiagram-v2
    [*] --> WaitForInit
    WaitForInit --> InitializingContext : "doInit == true"
    InitializingContext --> RunOnceLoop : "renderUtil.Init() done"
    RunOnceLoop --> RunOnceLoop : "running && updateAvailable"
    RunOnceLoop --> Teardown : "running == false"
    Teardown --> [*]
```

Sources: [src/systems/sensors/Sensors.cc:183-210](), [src/systems/sensors/Sensors.cc:333-552]()

### `PostUpdate` → Render Thread Synchronization

`Sensors::PostUpdate()` is the bridge between the simulation loop and the render thread:

1. If not yet initialized and a rendering sensor component exists → sets `doInit = true` and notifies `renderCv`.
2. Calls `renderUtil.UpdateFromECM(_info, _ecm)` to queue scene mutations.
3. If any sensor is due, sets `updateAvailable = true` and notifies `renderCv`.

Title: PostUpdate to RenderThread Data Flow
```mermaid
sequenceDiagram
    participant PU as "Sensors::PostUpdate"
    participant RU as "RenderUtil"
    participant RT as "SensorsPrivate::renderThread"
    participant SM as "sensors::Manager"

    PU->>RU: "UpdateFromECM(info, ecm)"
    PU->>RT: "Set updateAvailable=true, notify_one()"
    RT->>RU: "Update() apply scene changes"
    RT->>SM: "RunOnce(simTime)"
    SM-->>SM: "Publish via gz-transport"
    RT->>PU: "Notify update completed"
```

Sources: [src/systems/sensors/Sensors.cc:183-210](), [src/rendering/RenderUtil.cc:111-146]()

### `CreateSensor` and `RemoveSensor`

`Sensors::CreateSensor` ([src/systems/sensors/Sensors.hh:92-94]()) handles the instantiation of gz-sensors objects.

**`CreateSensor(entity, sdf, parentName)`**:
- Calls `sensorManager.CreateSensor<T>(sdf)` for the appropriate sensor type.
- For thermal cameras, it initializes ambient temperature using `ambientTemperature` and `ambientTemperatureGradient` from the `SensorsPrivate` state [src/systems/sensors/Sensors.cc:163-171]().
- Adds the new sensor ID to `sensorIds` and `entityToIdMap`.

**`RemoveSensor(entity)`**:
- Looks up `entityToIdMap` to find the sensor ID.
- Calls `sensorManager.Remove(id)`.
- Cleans up internal maps and sets.

Sources: [src/systems/sensors/Sensors.cc:133-181](), [src/systems/sensors/Sensors.hh:92-98]()

### Battery-Based Sensor Disabling

If `<disable_on_drained_battery>` is true, the system monitors `components::BatterySoC` ([src/systems/sensors/Sensors.cc:48]()). If a model's battery charge reaches zero, all associated sensors are disabled in the `sensorManager`.

Sources: [src/systems/sensors/Sensors.hh:50-52](), [src/systems/sensors/Sensors.cc:48]()

## Supported Sensor Types

The system supports a wide range of rendering and non-rendering sensors:

| Type | SDF Type | Implementation File |
|---|---|---|
| Camera | `camera` | `gz/sensors/CameraSensor.hh` |
| Depth Camera | `depth_camera` | `gz/sensors/DepthCameraSensor.hh` |
| GPU Lidar | `gpu_lidar` | `gz/sensors/GpuLidarSensor.hh` |
| RGBD Camera | `rgbd_camera` | `gz/sensors/RgbdCameraSensor.hh` |
| Thermal Camera | `thermal_camera` | `gz/sensors/ThermalCameraSensor.hh` |
| IMU | `imu` | `src/systems/imu/Imu.cc` |
| Altimeter | `altimeter` | `src/systems/altimeter/Altimeter.cc` |
| Magnetometer | `magnetometer` | `src/systems/magnetometer/Magnetometer.cc` |
| Air Pressure | `air_pressure` | `src/systems/air_pressure/AirPressure.cc` |
| Logical Camera | `logical_camera` | `src/systems/logical_camera/LogicalCamera.cc` |

Sources: [src/systems/sensors/Sensors.cc:35-45](), [src/systems/imu/Imu.cc:32](), [src/systems/altimeter/Altimeter.cc:36]()

## Physics-Derived Sensor Lifecycle (IMU Example)

Physics-derived sensors follow a lifecycle that interacts with the ECM in `PreUpdate` and `PostUpdate`.

1. **Detection**: `PostUpdate` calls `CreateSensors(_ecm)` to find new `components::Imu` entities [src/systems/imu/Imu.cc:143]().
2. **Factory Creation**: `ImuPrivate::AddSensor` uses `sensors::SensorFactory` to instantiate the `gz-sensors` object [src/systems/imu/Imu.cc:204]().
3. **Component Sync**: In the following `PreUpdate`, the system creates a `components::SensorTopic` in the ECM so other systems can discover the publication topic [src/systems/imu/Imu.cc:124]().
4. **Data Injection**: `PostUpdate` calls `Update(_ecm)`, which pulls physics data (e.g., `components::WorldPose`, `components::AngularVelocity`) from the ECM and injects it into the sensor object [src/systems/imu/Imu.cc:225-240]().

Title: IMU Sensor Implementation Logic
```mermaid
graph LR
    subgraph "gz-sim-imu-system"
        IP["ImuPrivate"]
        SF["sensors::SensorFactory"]
        IMUS["sensors::ImuSensor"]
    end

    subgraph "ECM Entities"
        E["Entity"]
        C_IMU["components::Imu"]
        C_AV["components::AngularVelocity"]
        C_LA["components::LinearAcceleration"]
    end

    E --> C_IMU
    IP --> SF
    SF --> |"CreateSensor"| IMUS
    C_AV --> |"Update"| IMUS
    C_LA --> |"Update"| IMUS
```

Sources: [src/systems/imu/Imu.cc:52-97](), [src/systems/imu/Imu.cc:108-176]()

---

# Page: Scene Broadcasting

# Scene Broadcasting

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Migration.md](Migration.md)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)

</details>



The `SceneBroadcaster` system is a core Gazebo Sim system responsible for synchronizing the simulation state from the server to external clients, primarily the GUI. It monitors the `EntityComponentManager` (ECM) for changes and broadcasts them via Gazebo Transport using specialized message formats like `msgs::SerializedStepMap`.

## Architecture Overview

The `SceneBroadcaster` acts as a bridge between the internal ECM state and the external transport layer. It maintains a local `SceneGraphType` to track the hierarchy and handles both periodic updates (poses) and event-driven updates (entity creation/deletion).

### Code Entity Map
The following diagram maps high-level broadcasting concepts to their internal implementation classes and data structures.

```mermaid
graph TD
    subgraph "Natural Language Space"
        S1["Scene Graph"]
        S2["State Serialization"]
        S3["Transport Layer"]
    end

    subgraph "Code Entity Space"
        C1["SceneBroadcasterPrivate::SceneGraphType"]
        C2["msgs::SerializedStepMap"]
        C3["gz::transport::Node"]
        C4["EntityComponentManagerPrivate::periodicChangedComponents"]
    end

    S1 --- C1
    S2 --- C2
    S3 --- C3
    S2 --- C4
```
Sources: [src/systems/scene_broadcaster/SceneBroadcaster.cc:100-110](), [src/EntityComponentManager.cc:153-154]()

## Transport Topics and Services

The system advertises several services and topics to allow clients to synchronize their local state with the server.

### Services
| Service | Message Type | Purpose |
|---------|--------------|---------|
| `/world/<world_name>/scene/info` | `msgs::Scene` | Returns the complete visual scene description (models, links, visuals, lights). |
| `/world/<world_name>/state` | `msgs::SerializedStepMap` | Returns the current full state of the ECM. |
| `/world/<world_name>/scene/graph` | `msgs::StringMsg` | Returns a DOT representation of the scene hierarchy. |
| `/world/<world_name>/state_async` | `msgs::StringMsg` | Triggers an asynchronous state publication. |

Sources: [src/systems/scene_broadcaster/SceneBroadcaster.cc:114-131]()

### Topics
| Topic | Message Type | Frequency | Purpose |
|-------|--------------|-----------|---------|
| `/world/<world_name>/pose/info` | `msgs::Pose_V` | Every step | Poses of all non-static entities. |
| `/world/<world_name>/dynamic_pose/info` | `msgs::Pose_V` | Configurable | Poses of entities marked as dynamic. |
| `/world/<world_name>/scene/info` | `msgs::Scene` | On Change | Published when new entities (models/lights) are added. |
| `/world/<world_name>/scene/deletion` | `msgs::UInt32_V` | On Change | IDs of entities removed in the current step. |
| `/world/<world_name>/state` | `msgs::SerializedStepMap` | Configurable | Delta or full state updates of components. |

Sources: [src/systems/scene_broadcaster/SceneBroadcaster.cc:110-112](), [test/integration/scene_broadcaster_system.cc:81-102]()

## State Serialization and Step Maps

The ECM state is serialized into a `SerializedStepMap` format. This format distinguishes between different types of component changes to optimize bandwidth.

### Component Change Tracking
The `EntityComponentManager` tracks component state using three primary categories to facilitate efficient broadcasting:
1. **Periodic Changes**: Components that change almost every step (e.g., `Pose`).
2. **One-Time Changes**: Components that change infrequently (e.g., `Name`).
3. **Newly Created**: Entities and components added in the current iteration.

```mermaid
graph LR
    ECM["EntityComponentManagerPrivate"] --> PC["periodicChangedComponents"]
    ECM --> OTC["oneTimeChangedComponents"]
    ECM --> NCE["newlyCreatedEntities"]
    
    PC --> SSM["msgs::SerializedStepMap"]
    OTC --> SSM
    NCE --> SSM
```
Sources: [src/EntityComponentManager.cc:153-164](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-128]()

## Implementation and Data Flow

The `SceneBroadcaster` operates primarily in the `PostUpdate` phase of the simulation loop.

### SceneBroadcaster Internal Logic
The following diagram illustrates the sequence of operations during a single simulation step within the system.

```mermaid
sequenceDiagram
    participant ECM as EntityComponentManager
    participant SB as SceneBroadcasterPrivate
    participant Trans as gz::transport::Node

    SB->>SB: SceneGraphAddEntities(ECM)
    Note right of SB: Uses math::graph::DirectedGraph
    SB->>SB: SceneGraphRemoveEntities(ECM)
    
    SB->>ECM: State()
    ECM-->>SB: msgs::SerializedStepMap
    
    SB->>Trans: Publish /world/W/pose/info
    SB->>Trans: Publish /world/W/state
    
    opt New Entities Detected
        SB->>Trans: Publish /world/W/scene/info
    end
    
    opt Entities Deleted
        SB->>Trans: Publish /world/W/scene/deletion
    end
```
Sources: [src/systems/scene_broadcaster/SceneBroadcaster.cc:107-108](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:134-139]()

### Key Functions and Classes
- `SceneBroadcasterPrivate::SceneGraphType`: A `math::graph::DirectedGraph` used to store the hierarchy of protobuf messages representing the scene. [src/systems/scene_broadcaster/SceneBroadcaster.cc:107-108]()
- `SceneGraphAddEntities`: Iterates through the ECM to populate the internal graph with `msgs::Model`, `msgs::Link`, `msgs::Visual`, and `msgs::Sensor` data. [src/systems/scene_broadcaster/SceneBroadcaster.cc:134-135]()
- `StateService`: Provides a full snapshot of the simulation state by returning a `msgs::SerializedStepMap`. [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-128]()
- `AddModels` / `AddLinks` / `AddVisuals`: Static helper templates that traverse the `SceneGraphType` to build complex scene messages. [src/systems/scene_broadcaster/SceneBroadcaster.cc:147-175]()

## Component Serialization
Components are serialized using the `serializers::DefaultSerializer`. This system checks if a component type is "streamable" (has `operator<<` and `operator>>`) or if it uses a custom message-based serializer.

- **DefaultSerializer**: Handles standard types and `std::shared_ptr` wrapping streamable data. [include/gz/sim/components/Component.hh:108-152]()
- **MsgSerializer**: Used for components that wrap Protobuf messages directly. [include/gz/sim/components/Component.hh:85-88]()

Sources: [include/gz/sim/components/Component.hh:108-198](), [src/Component_TEST.cc:85-88]()

---

# Page: Marker Manager

# Marker Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/standalone/marker/CMakeLists.txt](examples/standalone/marker/CMakeLists.txt)
- [examples/standalone/marker/README.md](examples/standalone/marker/README.md)
- [examples/standalone/marker/marker.cc](examples/standalone/marker/marker.cc)
- [examples/worlds/advanced_lift_drag_system.sdf](examples/worlds/advanced_lift_drag_system.sdf)
- [include/gz/sim/rendering/SceneManager.hh](include/gz/sim/rendering/SceneManager.hh)
- [src/rendering/MarkerManager.cc](src/rendering/MarkerManager.cc)
- [src/systems/advanced_lift_drag/AdvancedLiftDrag.cc](src/systems/advanced_lift_drag/AdvancedLiftDrag.cc)
- [src/systems/advanced_lift_drag/AdvancedLiftDrag.hh](src/systems/advanced_lift_drag/AdvancedLiftDrag.hh)
- [src/systems/advanced_lift_drag/CMakeLists.txt](src/systems/advanced_lift_drag/CMakeLists.txt)
- [test/integration/added_mass.cc](test/integration/added_mass.cc)

</details>



The `MarkerManager` provides a transport-driven API for adding, modifying, and removing visualization primitives — called *markers* — directly into the rendering scene at runtime. It is part of the rendering subsystem and operates entirely on the GUI/render side; it has no connection to the physics simulation or the ECM.

For documentation on how the rendering scene itself is structured and populated from ECM data, see the Rendering Architecture page ([Rendering Architecture](#5.1)). For the Sensors system that also interacts with the render scene, see [Sensors System](#5.2).

---

## Architecture Overview

`MarkerManager` is declared in `include/gz/sim/rendering/MarkerManager.hh` and implemented in `src/rendering/MarkerManager.cc`. It uses the pimpl pattern: all implementation details are contained in `MarkerManagerPrivate` [src/rendering/MarkerManager.cc:48-133]().

**Class and data-flow diagram:**

```mermaid
graph TD
    subgraph "gz::sim::MarkerManager (public API)"
        Init["Init(ScenePtr)"]
        Update["Update()"]
        SetSimTime["SetSimTime(duration)"]
        SetTopic["SetTopic(string)"]
    end

    subgraph "MarkerManagerPrivate"
        OnMarkerMsg["OnMarkerMsg(Marker)"]
        OnMarkerMsgArray["OnMarkerMsgArray(Marker_V, Boolean)"]
        OnList["OnList(Marker_V)"]
        ProcessMarkerMsg["ProcessMarkerMsg(Marker)"]
        SetVisual["SetVisual(Marker, VisualPtr)"]
        SetMarker["SetMarker(Marker, MarkerPtr)"]
        MsgToType["MsgToType(Marker)"]
        MsgToMaterial["MsgToMaterial(Marker)"]
        markerMsgs["markerMsgs: list<msgs::Marker>"]
        visuals["visuals: map<string, map<uint64, VisualPtr>>"]
    end

    subgraph "gz-rendering"
        Scene["rendering::Scene"]
        VisualPtr["rendering::Visual"]
        MarkerPtr["rendering::Marker"]
        MaterialPtr["rendering::Material"]
    end

    subgraph "gz-transport"
        NodeMarker["/marker service"]
        NodeArray["/marker_array service"]
        NodeList["/marker/list service"]
        MarkerPub["/marker publisher"]
    end

    Init --> NodeMarker
    Init --> NodeArray
    Init --> NodeList
    Init --> MarkerPub

    NodeMarker --> OnMarkerMsg
    NodeArray --> OnMarkerMsgArray
    NodeList --> OnList

    OnMarkerMsg --> markerMsgs
    OnMarkerMsgArray --> markerMsgs

    Update --> ProcessMarkerMsg
    ProcessMarkerMsg --> SetVisual
    ProcessMarkerMsg --> SetMarker
    SetMarker --> MsgToType
    SetMarker --> MsgToMaterial
    SetVisual --> VisualPtr
    SetMarker --> MarkerPtr
    MsgToMaterial --> MaterialPtr

    ProcessMarkerMsg --> visuals
    Update --> visuals

    visuals --> Scene
```

**Sources:** [src/rendering/MarkerManager.cc:48-133](), [src/rendering/MarkerManager.cc:136-161]()

---

## Initialization

`MarkerManager::Init` must be called with a valid `rendering::ScenePtr` before any markers can be processed [src/rendering/MarkerManager.cc:163-169](). It advertises three transport endpoints and creates a publisher, all rooted at a configurable base topic (default: `/marker`) [src/rendering/MarkerManager.cc:129](), [src/rendering/MarkerManager.cc:180-204]().

```mermaid
sequenceDiagram
    participant Caller
    participant MM as "MarkerManager::Init"
    participant Node as "transport::Node"

    Caller->>MM: "Init(scene)"
    MM->>Node: "Advertise /marker/list → OnList"
    MM->>Node: "Advertise /marker → OnMarkerMsg"
    MM->>Node: "Advertise /marker_array → OnMarkerMsgArray"
    MM->>Node: "Advertise publisher on /marker"
    MM-->>Caller: "true (success)"
```

The base topic name can be changed before `Init` is called via `MarkerManager::SetTopic` [src/rendering/MarkerManager.cc:210-213]().

**Sources:** [src/rendering/MarkerManager.cc:163-207](), [src/rendering/MarkerManager.cc:210-213]()

---

## Transport Interface

| Endpoint | Direction | Message Type | Description |
|---|---|---|---|
| `/marker` | Request (one-way) | `gz.msgs.Marker` | Add, modify, or delete a single marker [src/rendering/MarkerManager.cc:188]() |
| `/marker_array` | Request/Response | `gz.msgs.Marker_V` → `gz.msgs.Boolean` | Submit multiple marker messages atomically [src/rendering/MarkerManager.cc:196]() |
| `/marker/list` | Service (read-only) | → `gz.msgs.Marker_V` | Return all currently active markers (ns + id only) [src/rendering/MarkerManager.cc:180]() |
| `/marker` | Publisher | `gz.msgs.Marker` | Echoes each processed marker message back to subscribers [src/rendering/MarkerManager.cc:203]() |

The `/marker` and `/marker_array` endpoints are non-blocking from the caller's perspective: messages are enqueued into `MarkerManagerPrivate::markerMsgs` under a mutex [src/rendering/MarkerManager.cc:632-648]() and processed on the next call to `MarkerManager::Update()` [src/rendering/MarkerManager.cc:224-235]().

**Sources:** [src/rendering/MarkerManager.cc:179-204](), [src/rendering/MarkerManager.cc:632-648]()

---

## The `gz.msgs.Marker` Message

The following fields of `gz.msgs.Marker` are consumed by `MarkerManager`:

| Field | Type | Description |
|---|---|---|
| `ns` | `string` | Namespace for grouping markers [src/rendering/MarkerManager.cc:453]() |
| `id` | `uint64` | Unique ID within the namespace [src/rendering/MarkerManager.cc:464]() |
| `action` | `Marker.Action` | One of `ADD_MODIFY`, `DELETE_MARKER`, `DELETE_ALL` [src/rendering/MarkerManager.cc:452]() |
| `type` | `Marker.Type` | Geometry shape (BOX, SPHERE, LINE_LIST, etc.) [src/rendering/MarkerManager.cc:374]() |
| `pose` | `gz.msgs.Pose` | Local pose of the visual in the scene [src/rendering/MarkerManager.cc:343]() |
| `scale` | `gz.msgs.Vector3d` | Scale applied to the visual [src/rendering/MarkerManager.cc:349]() |
| `lifetime` | `gz.msgs.Duration` | How long the marker lives. `0` = permanent [src/rendering/MarkerManager.cc:320]() |
| `material` | `gz.msgs.Material` | Ambient, diffuse, specular, emissive colors [src/rendering/MarkerManager.cc:417]() |
| `point` | repeated `gz.msgs.Vector3d` | Point list for line/triangle/point geometry types [src/rendering/MarkerManager.cc:355]() |
| `parent` | `string` | Name of a scene visual to attach this marker to as a child [src/rendering/MarkerManager.cc:284]() |
| `layer` | `int32` | Render layer assigned to the marker [src/rendering/MarkerManager.cc:315]() |

**Sources:** [src/rendering/MarkerManager.cc:281-372](), [src/rendering/MarkerManager.cc:452-609]()

---

## Marker Actions

`ProcessMarkerMsg` dispatches on `_msg.action()` [src/rendering/MarkerManager.cc:452]():

```mermaid
flowchart TD
    A["ProcessMarkerMsg(msg)"] --> B{"msg.action()"}
    B -->|"ADD_MODIFY"| C{"namespace+id exists?"}
    C -->|"Yes"| D["Retrieve existing VisualPtr<br/>Remove geometry<br/>SetVisual + SetMarker<br/>Re-add geometry"]
    C -->|"No"| E["CreateVisual(name)<br/>CreateMarker()<br/>SetVisual + SetMarker<br/>AddGeometry<br/>Store in visuals[ns][id]"]
    B -->|"DELETE_MARKER"| F{"namespace+id exists?"}
    F -->|"Yes"| G["scene->DestroyVisual<br/>Erase from visuals[ns][id]"]
    B -->|"DELETE_ALL"| I{"ns specified?"}
    I -->|"Yes"| J["Destroy all in ns<br/>Erase ns"]
    I -->|"No"| L["Destroy ALL visuals<br/>Clear map"]
```

Visual names created internally follow the pattern `__GZ_MARKER_VISUAL_<ns>_<id>` [src/rendering/MarkerManager.cc:494]().

**Sources:** [src/rendering/MarkerManager.cc:452-609]()

---

## Marker Geometry Types

`MsgToType` maps `msgs::Marker::Type` enum values to `rendering::MarkerType` [src/rendering/MarkerManager.cc:374]():

| `msgs::Marker::Type` | `rendering::MarkerType` | Description |
|---|---|---|
| `BOX` | `MT_BOX` | Solid box |
| `CYLINDER` | `MT_CYLINDER` | Cylinder |
| `LINE_STRIP` | `MT_LINE_STRIP` | Connected line segments |
| `LINE_LIST` | `MT_LINE_LIST` | Disconnected line segments |
| `POINTS` | `MT_POINTS` | Point cloud |
| `SPHERE` | `MT_SPHERE` | Sphere |
| `TEXT` | `MT_TEXT` | Text label |
| `TRIANGLE_FAN` | `MT_TRIANGLE_FAN` | Triangle fan |
| `TRIANGLE_LIST` | `MT_TRIANGLE_LIST` | Explicit triangle list |

For geometry types using point lists, existing points are cleared via `ClearPoints()` before new ones are added [src/rendering/MarkerManager.cc:358-371]().

**Sources:** [src/rendering/MarkerManager.cc:374-415](), [src/rendering/MarkerManager.cc:355-371]()

---

## Lifetime Management

Marker lifetime is managed in `MarkerManagerPrivate::Update()` [src/rendering/MarkerManager.cc:224-270]().

- A `lifetime` of zero means the marker is **permanent** [src/rendering/MarkerManager.cc:320]().
- A non-zero `lifetime` is stored as an **absolute simulation time**: `requested_duration + current_sim_time` [src/rendering/MarkerManager.cc:328]().
- During `Update()`, the manager calls `scene->DestroyVisual()` for any markers whose stored lifetime is ≤ the current `simTime` [src/rendering/MarkerManager.cc:250-258]().
- If `simTime` goes backward (e.g., simulation reset), all timed markers are expired [src/rendering/MarkerManager.cc:240-247]().

**Sources:** [src/rendering/MarkerManager.cc:223-270](), [src/rendering/MarkerManager.cc:320-335]()

---

## Standalone Usage Example

The example at `examples/standalone/marker/marker.cc` demonstrates how to interact with the Marker Manager using `gz-transport` [examples/standalone/marker/marker.cc:28]().

**Example: adding a sphere with a 2-second lifetime**

```cpp
// [examples/standalone/marker/marker.cc:31-61]
gz::msgs::Marker markerMsg;
markerMsg.set_ns("default");
markerMsg.set_id(0);
markerMsg.set_action(gz::msgs::Marker::ADD_MODIFY);
markerMsg.set_type(gz::msgs::Marker::SPHERE);
markerMsg.mutable_lifetime()->set_sec(2);
node.Request("/marker", markerMsg);
```

**Example: atomic batch update via `/marker_array`**

```cpp
// [examples/standalone/marker/marker.cc:232-308]
gz::msgs::Marker_V markerMsgs;
// ... populate markerMsgs.add_marker() ...
node.Request("/marker_array", markerMsgs);
```

**Sources:** [examples/standalone/marker/marker.cc:26-314](), [examples/standalone/marker/CMakeLists.txt:12-17]()

---

## Rendering Pipeline Integration

`MarkerManager` is not a simulation system; it is managed by the GUI/Render thread (e.g., via `GzSceneManager`).

```mermaid
graph LR
    GzSceneManager["GzSceneManager<br/>(GUI Plugin)"] -->|"Init(scene)"| MM["MarkerManager"]
    GzSceneManager -->|"SetSimTime(t)"| MM
    GzSceneManager -->|"Update()"| MM
    MM -->|"CreateVisual<br/>DestroyVisual"| Scene["rendering::Scene"]
    ExternalNode["External<br/>gz::transport::Node"] -->|"/marker"| MM
```

The `Update()` function [src/rendering/MarkerManager.cc:224]() must be called periodically to:
1. Process the `markerMsgs` queue [src/rendering/MarkerManager.cc:231]().
2. Expire markers based on `simTime` [src/rendering/MarkerManager.cc:250]().
3. Update `lastSimTime` to track resets [src/rendering/MarkerManager.cc:269]().

**Sources:** [src/rendering/MarkerManager.cc:136-213](), [src/rendering/MarkerManager.cc:223-270]()

---

# Page: Logging and Playback

# Logging and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/systems/log/CMakeLists.txt](src/systems/log/CMakeLists.txt)
- [src/systems/log/LogPlayback.cc](src/systems/log/LogPlayback.cc)
- [src/systems/log/LogPlayback.hh](src/systems/log/LogPlayback.hh)
- [src/systems/log/LogRecord.cc](src/systems/log/LogRecord.cc)
- [src/systems/log/LogRecord.hh](src/systems/log/LogRecord.hh)
- [test/helpers/EnvTestFixture.hh](test/helpers/EnvTestFixture.hh)
- [test/integration/log_system.cc](test/integration/log_system.cc)
- [test/worlds/log_playback.sdf](test/worlds/log_playback.sdf)
- [test/worlds/log_record_dbl_pendulum.sdf](test/worlds/log_record_dbl_pendulum.sdf)

</details>



This page covers the two system plugins that implement simulation state recording and replaying: `LogRecord` and `LogPlayback`. It also covers the file formats, transport topics, and path resolution rules involved.

For details on how the serialized state format (`SerializedStateMap`, `SerializedStepMap`) is structured, see [State Serialization](#6.3). For the `SceneBroadcaster` system that publishes live state to the GUI, see [Scene Broadcasting](#5.3).

---

## Overview

gz-sim supports recording a full simulation run to disk and replaying it later without re-running physics. Recording is handled by the `LogRecord` system plugin; playback is handled by `LogPlayback`. Both are implemented in `src/systems/log/` and linked via the `gz-sim-log-system` shared library [src/systems/log/CMakeLists.txt:1-7]().

**Recording** subscribes to `gz-transport` topics that carry simulation state and writes them to a SQLite-backed `.tlog` file via `gz::transport::log::Recorder` [src/systems/log/LogRecord.cc:116](). **Playback** reads that file back using `gz::transport::log::Log`, deserializes each message, and injects it into the `EntityComponentManager` every update step [src/systems/log/LogPlayback.cc:92]().

Neither system interacts with the physics engine during playback. The physics system is not loaded at all when a log is played back; `LogPlayback` drives the ECM directly.

---

## System Plugin Reference

### Code Entities

| Class | File | System Interfaces |
|---|---|---|
| `LogRecord` | [src/systems/log/LogRecord.hh:38-43]() | `ISystemConfigure`, `ISystemPreUpdate`, `ISystemPostUpdate` |
| `LogRecordPrivate` | [src/systems/log/LogRecord.cc:68-166]() | Internal data / logic |
| `LogPlayback` | [src/systems/log/LogPlayback.hh:40-45]() | `ISystemConfigure`, `ISystemReset`, `ISystemUpdate` |
| `LogPlaybackPrivate` | [src/systems/log/LogPlayback.cc:55-118]() | Internal data / logic |

Both plugins are registered with `GZ_ADD_PLUGIN` and `GZ_ADD_PLUGIN_ALIAS`:
- `gz::sim::systems::LogRecord` [src/systems/log/LogRecord.cc:36]()
- `gz::sim::systems::LogPlayback` [src/systems/log/LogPlayback.cc:31]()

---

## Log Recording

For details, see [Log Recording](#6.1).

### Activation

`LogRecord` can be activated in two ways:
1.  **SDF plugin element** — add `gz::sim::systems::LogRecord` as a plugin to the world in your SDF file [test/worlds/log_record_dbl_pendulum.sdf:28-30]().
2.  **ServerConfig API** — call `ServerConfig::SetUseLogRecord(true)` and `ServerConfig::SetLogRecordPath(path)`. The server will inject the plugin automatically.

### SDF Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `record_path` | string | `""` | Output directory [src/systems/log/LogRecord.cc:234](). |
| `record_resources` | bool | `false` | Copy mesh and texture files into the log directory [src/systems/log/LogRecord.cc:153](). |
| `record_period` | duration | `0` | Minimum time between state snapshots [src/systems/log/LogRecord.cc:162](). |
| `compress` | bool | `false` | Zip the log directory on shutdown [src/systems/log/LogRecord.cc:156](). |
| `record_topic` | string | — | Additional topics to record [src/systems/log/LogRecord.cc:343](). |

Sources: [src/systems/log/LogRecord.cc:207-246]()

### Output Directory Layout

When recording with `record_path = /path/to/mylog`:
```
/path/to/mylog/
  state.tlog           # SQLite database of all recorded messages
  <model_path>/        # Only present when record_resources=true
    meshes/
```
Sources: [src/systems/log/LogRecord.cc:272-330](), [test/integration/log_system.cc:324-415]()

### What Gets Recorded

`LogRecord::Start()` subscribes two default topics via `gz::transport::log::Recorder`:

| Topic | Message Type | Content |
|---|---|---|
| `/<logdir_basename>/sdf` | `gz.msgs.StringMsg` | Full world SDF string [src/systems/log/LogRecord.cc:326](). |
| `/world/<worldname>/changed_state` | `gz.msgs.SerializedStateMap` | Changed ECM state [src/systems/log/LogRecord.cc:315](). |

Sources: [src/systems/log/LogRecord.cc:296-360]()

### Recording Lifecycle

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant LR as "LogRecord"
    participant Clock as "NetworkClock"
    participant SDF as "sdfPub"
    participant State as "statePub"
    participant Rec as "transport::log::Recorder"

    SR->>LR: "PreUpdate(_info, ecm)"
    LR->>Clock: "SetTime(_info.simTime)"

    SR->>LR: "PostUpdate(_info, ecm)"
    LR->>SDF: "Publish(sdfMsg) [once only]"
    LR->>LR: "Check recordPeriod"
    LR->>State: "Publish(stateMsg)"
    State-->>Rec: "captured by Recorder"
    Rec->>Rec: "Write to state.tlog"
```
Sources: [src/systems/log/LogRecord.cc:648-735]()

---

## Log Playback

For details, see [Log Playback](#6.2).

### Activation

Set `ServerConfig::SetLogPlaybackPath(path)` before constructing `Server`. The server injects `LogPlayback` automatically. CLI equivalent: `gz sim --playback /path/to/logdir`.

### Supported Input Formats

- **Directory**: must contain `state.tlog` [src/systems/log/LogPlayback.cc:217]().
- **`.zip` file**: extracted to a temporary directory [src/systems/log/LogPlayback.cc:172-186]().

### Playback Lifecycle

**Initialization (`Configure`):**
1. Resolve `playback_path` from SDF [src/systems/log/LogPlayback.cc:159]().
2. If input is a `.zip`, call `ExtractStateAndResources()` [src/systems/log/LogPlayback.cc:181]().
3. Call `LogPlaybackPrivate::Start(_ecm)` [src/systems/log/LogPlayback.cc:191]().

**`Start(_ecm)`:**
1. Open `state.tlog` via `transport::log::Log::Open()` [src/systems/log/LogPlayback.cc:224]().
2. Establish initial world state using `_ecm.SetState()` [src/systems/log/LogPlayback.cc:262]().
3. Update `components::LogPlaybackStatistics` on the world entity [src/systems/log/LogPlayback.cc:272]().

Sources: [src/systems/log/LogPlayback.cc:200-296]()

### Update Loop

On every `Update()` call, `LogPlayback` queries the `.tlog` for messages and calls `_ecm.SetState()` [src/systems/log/LogPlayback.cc:467-620]().

```mermaid
flowchart TD
    U["LogPlayback::Update(_info, ecm)"]
    CheckDt{"_info.dt < 0?"}
    SeekBack["SeekRewind: remove current entities"]
    QueryBatch["log->QueryMessages(timeRange)"]
    ParseState["ecm.SetState(SerializedStateMap)"]
    CheckEnd{"simTime >= log->EndTime()?"}
    PauseEvent["eventManager->Emit<events::Pause>(true)"]

    U --> CheckDt
    CheckDt -- "yes" --> SeekBack
    CheckDt -- "no" --> QueryBatch
    SeekBack --> QueryBatch
    QueryBatch --> ParseState
    ParseState --> CheckEnd
    CheckEnd -- "yes" --> PauseEvent
```
Sources: [src/systems/log/LogPlayback.cc:467-620]()

---

## Transport Topics and Services

| Topic / Service | Direction | Message Type | Purpose |
|---|---|---|---|
| `/world/<W>/changed_state` | Published | `gz.msgs.SerializedStateMap` | Recorded state [src/systems/log/LogRecord.cc:315](). |
| `/world/<W>/playback/control` | Service | `gz.msgs.LogPlaybackControl` | Seek/rewind control [src/systems/log/LogPlayback.cc:245](). |

Sources: [src/systems/log/LogRecord.cc:308-337](), [src/systems/log/LogPlayback.cc:262-290]()

---

## Single-Instance Enforcement

Both `LogRecord` and `LogPlayback` enforce that only one instance is active per process using a `static bool started` member [src/systems/log/LogRecord.cc:110](), [src/systems/log/LogPlayback.cc:120]().

---

## Relationship to Other Subsystems

```mermaid
flowchart TD
    ECM["EntityComponentManager\necm.ChangedState()"]
    LR["LogRecord\n(ISystemPostUpdate)"]
    LP["LogPlayback\n(ISystemUpdate)"]
    TLOG["state.tlog\n(SQLite)"]
    REC["transport::log::Recorder"]

    ECM -- "read" --> LR
    LR -- "publish" --> REC
    REC -- "write" --> TLOG
    TLOG -- "read" --> LP
    LP -- "SetState()" --> ECM
```
Sources: [src/systems/log/LogRecord.cc:309-315](), [src/systems/log/LogPlayback.cc:140-151]()

---

# Page: Log Recording

# Log Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/log_record_dbl_pendulum.sdf](examples/worlds/log_record_dbl_pendulum.sdf)
- [examples/worlds/log_record_keyboard.sdf](examples/worlds/log_record_keyboard.sdf)
- [examples/worlds/log_record_shapes.sdf](examples/worlds/log_record_shapes.sdf)
- [src/systems/log/CMakeLists.txt](src/systems/log/CMakeLists.txt)
- [src/systems/log/LogPlayback.cc](src/systems/log/LogPlayback.cc)
- [src/systems/log/LogPlayback.hh](src/systems/log/LogPlayback.hh)
- [src/systems/log/LogRecord.cc](src/systems/log/LogRecord.cc)
- [src/systems/log/LogRecord.hh](src/systems/log/LogRecord.hh)
- [test/helpers/EnvTestFixture.hh](test/helpers/EnvTestFixture.hh)
- [test/integration/log_system.cc](test/integration/log_system.cc)
- [test/worlds/log_playback.sdf](test/worlds/log_playback.sdf)
- [test/worlds/log_record_dbl_pendulum.sdf](test/worlds/log_record_dbl_pendulum.sdf)

</details>



This page documents the `LogRecord` system plugin, which records simulation state to disk for later playback. It covers the plugin's SDF configuration, the transport topics it uses, the file format and directory structure it produces, and how recording is activated from both the C++ API and the command line.

For information on replaying recorded logs, see [Log Playback](#6.2). For details on the serialized state format used by the recorded messages, see [State Serialization](#6.3).

---

## Overview

`LogRecord` is a `gz-sim` system plugin that captures simulation state at each step and writes it to a gz-transport log file (`state.tlog`). It does this by publishing two transport topics — one with the world SDF and one with changed entity state — and configuring a `transport::log::Recorder` to subscribe to and persist those topics.

Only one `LogRecord` instance may be active at a time. The `LogRecordPrivate::started` static flag enforces this.

**Plugin identity:**

| Field | Value |
|---|---|
| Filename | `gz-sim-log-system` |
| Class alias | `gz::sim::systems::LogRecord` |
| Source file | `src/systems/log/LogRecord.cc` |
| Header file | `src/systems/log/LogRecord.hh` |

**System interfaces implemented:**

| Interface | Purpose |
|---|---|
| `ISystemConfigure` | Parse SDF parameters, initialize recorder |
| `ISystemPreUpdate` | Advance the sim-time clock |
| `ISystemPostUpdate` | Publish SDF and changed state to transport |

Sources: [src/systems/log/LogRecord.hh:38-67](), [src/systems/log/LogRecord.cc:184-204]()

---

## Architecture

The diagram below maps the major code entities involved in log recording.

**LogRecord system architecture**

```mermaid
graph TD
    subgraph "ServerProcess"
        SM["SystemManager"]
        LR["LogRecord\n(ISystemConfigure,\nISystemPreUpdate,\nISystemPostUpdate)"]
        LRP["LogRecordPrivate"]
        ECM["EntityComponentManager"]
        SM -->|"calls Configure / PreUpdate / PostUpdate"| LR
        LR --> LRP
        LRP -->|"ChangedState(stateMsg)"| ECM
    end

    subgraph "gz-transport"
        REC["transport::log::Recorder"]
        CLK["transport::NetworkClock\n/world/W/log/clock"]
        SDFPUB["Node::Publisher\n/<logdir>/sdf"]
        STATEPUB["Node::Publisher\n/world/W/changed_state"]
        REC -->|"subscribes to"| SDFPUB
        REC -->|"subscribes to"| STATEPUB
        REC -->|"synced with"| CLK
    end

    subgraph "Filesystem"
        DIR["<record_path>/"]
        TLOG["state.tlog\n(SQLite)"]
        MODELS["<model dirs>\n(if record_resources)"]
        ZIP["<compress_path>.zip\n(if compress)"]
        DIR --> TLOG
        DIR --> MODELS
    end

    LRP --> REC
    LRP --> CLK
    LRP --> SDFPUB
    LRP --> STATEPUB
    LRP -->|"Recorder::Start(dbPath)"| TLOG
    LRP -->|"Zip::Compress on stop"| ZIP
```

Sources: [src/systems/log/LogRecord.cc:68-166](), [src/systems/log/LogRecord.cc:648-735]()

---

## SDF Configuration Parameters

The plugin is added as a world-level plugin in an SDF file. All parameters are optional.

```xml
<plugin
  filename="gz-sim-log-system"
  name="gz::sim::systems::LogRecord">
  <record_path>/path/to/log/dir</record_path>
  <record_resources>true</record_resources>
  <record_period>0.05</record_period>
  <compress>true</compress>
  <compress_path>/path/to/output.zip</compress_path>
  <record_topic>/my/custom/topic</record_topic>
  <record_topic>.*sensor.*</record_topic>
</plugin>
```

| Parameter | Type | Default | Description |
|---|---|---|---|
| `record_path` | string | `""` | Directory to write log files. If empty, falls back to `gzLogDirectory()`. |
| `record_resources` | bool | `false` | Copy model mesh and material files into the log directory alongside `state.tlog`. |
| `record_period` | double (seconds) | `0.0` | Minimum time between state snapshots. `0` means every step is recorded. |
| `compress` | bool | `false` | Compress the entire log directory to a `.zip` file when recording stops. |
| `compress_path` | string | `""` | Destination path for the `.zip` file. |
| `record_topic` | string (repeatable) | — | Additional transport topics to include in the recording. |

Sources: [src/systems/log/LogRecord.cc:211-285](), [examples/worlds/log_record_shapes.sdf:36-38]()

---

## Activating Recording

### Via C++ API (`ServerConfig`)

Recording can be enabled programmatically by configuring the `ServerConfig` object before instantiating the `Server`.

```cpp
ServerConfig config;
config.SetUseLogRecord(true);
config.SetLogRecordPath("/path/to/logs");

Server server(config);
```

### Via Command Line

The `gz sim` command line tool provides flags to trigger recording without modifying SDF files.

```bash
# Record to the default timestamped directory (~/.gz/sim/log)
gz sim --record my_world.sdf

# Record to a specific path
gz sim --record-path /path/to/logs my_world.sdf
```

Sources: [test/integration/log_system.cc:70-73](), [examples/worlds/log_record_shapes.sdf:13-15]()

---

## Transport Topics

`LogRecord` uses two publishers and a clock to interface with `gz-transport`. The `transport::log::Recorder` handles the actual writing to the database.

| Topic | Message Type | Published When |
|---|---|---|
| `/<logdir_basename>/sdf` | `gz.msgs.StringMsg` | Once, on the first `PostUpdate` |
| `/world/<worldname>/changed_state` | `gz.msgs.SerializedStateMap` | Every step (subject to `record_period`) |
| `/world/<worldname>/log/clock` | (NetworkClock) | Every `PreUpdate` |

Sources: [src/systems/log/LogRecord.cc:296-368](), [src/systems/log/LogRecord.cc:678-685]()

---

## Recording Sequence

The following diagram illustrates the interaction between the `SimulationRunner`, the `LogRecord` system, and the underlying `gz-transport` logging infrastructure during a single simulation step.

**Per-step recording flow**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant LR as "LogRecord"
    participant CLK as "NetworkClock"
    participant ECM as "EntityComponentManager"
    participant PUB as "statePub\n(/world/W/changed_state)"
    participant REC as "transport::log::Recorder"
    participant DB as "state.tlog"

    SR->>LR: "PreUpdate(_info, ecm)"
    LR->>CLK: "SetTime(_info.simTime)"

    SR->>LR: "PostUpdate(_info, ecm)"
    alt "first iteration"
        LR->>ECM: "Component<WorldSdf>(worldEntity)"
        LR->>PUB: "sdfPub.Publish(sdfMsg)"
    end
    LR->>ECM: "ChangedState(stateMsg)"
    LR->>PUB: "statePub.Publish(stateMsg)"
    REC-->>PUB: "(subscribed, receives msg)"
    REC->>DB: "write message with sim timestamp"
```

Sources: [src/systems/log/LogRecord.cc:648-675](), [src/systems/log/LogRecord.cc:687-735]()

---

## Log Directory Structure

### Default Structure

By default, the recording creates a directory containing a single SQLite database file.

```
<record_path>/
└── state.tlog          # gz-transport SQLite log database
```

### With `record_resources`

If `record_resources` is enabled, the system copies meshes and materials into the directory to ensure the log is self-contained.

```
<record_path>/
├── state.tlog
└── /absolute/path/to/model/   # mirrored directory structure
    ├── model.sdf
    └── meshes/
        └── mesh.dae
```

Sources: [src/systems/log/LogRecord.cc:622-645](), [test/integration/log_system.cc:100-125]()

---

## `record_period` and Change Detection

The `record_period` parameter allows for downsampling the recorded state.

- If `record_period` is `0`, every simulation step is recorded.
- If `record_period > 0`, a snapshot is recorded only if `simTime - lastRecordSimTime >= record_period`.
- Regardless of the period, a snapshot is **always** forced if `_ecm.HasOneTimeComponentChanges()` is true, ensuring critical state transitions (like entity creation/deletion) are never missed.

Sources: [src/systems/log/LogRecord.cc:703-730]()

---

## Resource Recording (`record_resources`)

When `record_resources` is enabled, the system performs the following during `PostUpdate`:

1. Iterates through new geometry components using `_ecm.EachNew<components::Geometry>()`.
2. Identifies the source model using `topLevelModel()`.
3. Retrieves the model's filesystem path via the `components::SourceFilePath` component.
4. Copies the model's resources to the log directory using `LogRecordPrivate::SaveModels`.

Sources: [src/systems/log/LogRecord.cc:394-443](), [src/systems/log/LogRecord.cc:446-618]()

---

## Compression

If the `compress` SDF parameter is set to `true`, the `LogRecord` destructor triggers `CompressStateAndResources()`. This function:

1. Stops the `transport::log::Recorder`.
2. Uses `gz::fuel_tools::Zip::Compress` to create a ZIP archive of the entire log directory.
3. Deletes the original uncompressed directory upon successful completion.

Sources: [src/systems/log/LogRecord.cc:192-203](), [src/systems/log/LogRecord.cc:622-645]()

---

## Single-Instance Constraint

The system enforces a singleton pattern for recording within a process. `LogRecordPrivate::started` is a `static bool` that is set to `true` when the first instance starts and cleared in the destructor. Subsequent attempts to load the plugin will result in a warning, and the second instance will remain inactive.

Sources: [src/systems/log/LogRecord.cc:168](), [src/systems/log/LogRecord.cc:228-245]()

---

## Contents of `state.tlog`

The `state.tlog` file is a standard `gz-transport` log file. It can be inspected using `gz transport log` tools.

| Topic | Message Type | Usage |
|---|---|---|
| `/<logdir>/sdf` | `gz.msgs.StringMsg` | Stores the initial world configuration. |
| `/world/<worldname>/changed_state` | `gz.msgs.SerializedStateMap` | Stores the delta-encoded ECM state for each recorded step. |

Sources: [test/integration/log_system.cc:730-757]()

---

## Example SDF Worlds

The following example worlds demonstrate how to include the log recording plugin:

| File | Description |
|---|---|
| `examples/worlds/log_record_shapes.sdf` | Records a simple world with falling shapes. |
| `examples/worlds/log_record_dbl_pendulum.sdf` | Records a double pendulum simulation. |
| `examples/worlds/log_record_keyboard.sdf` | Records a world with keyboard-controlled vehicles. |

Sources: [examples/worlds/log_record_shapes.sdf:36-38](), [examples/worlds/log_record_dbl_pendulum.sdf:35-38](), [examples/worlds/log_record_keyboard.sdf:28-31]()

---

# Page: Log Playback

# Log Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/systems/log/CMakeLists.txt](src/systems/log/CMakeLists.txt)
- [src/systems/log/LogPlayback.cc](src/systems/log/LogPlayback.cc)
- [src/systems/log/LogPlayback.hh](src/systems/log/LogPlayback.hh)
- [src/systems/log/LogRecord.cc](src/systems/log/LogRecord.cc)
- [src/systems/log/LogRecord.hh](src/systems/log/LogRecord.hh)
- [test/helpers/EnvTestFixture.hh](test/helpers/EnvTestFixture.hh)
- [test/integration/log_system.cc](test/integration/log_system.cc)
- [test/worlds/log_playback.sdf](test/worlds/log_playback.sdf)
- [test/worlds/log_record_dbl_pendulum.sdf](test/worlds/log_record_dbl_pendulum.sdf)

</details>



This page documents the `LogPlayback` system plugin: how it loads a recorded log, applies serialized state to the ECM each step, handles compressed archives, and supports time seeking and rewinding. For information about how logs are recorded in the first place, see [Log Recording](#6.1). For details on the `SerializedStateMap` wire format that both systems use, see [State Serialization](#6.3).

---

## Overview

`LogPlayback` is a server-side system plugin located in [src/systems/log/LogPlayback.cc:18-118]() and [src/systems/log/LogPlayback.hh:17-74](). It replaces live physics simulation with pre-recorded simulation state: each step, it reads the next batch of `SerializedStateMap` or `SerializedState` messages from a `.tlog` file and calls `EntityComponentManager::SetState()` to overwrite ECM contents.

The plugin is registered under the alias `gz::sim::systems::LogPlayback` [src/systems/log/LogPlayback.cc:31]() and is loaded either explicitly via SDF or automatically when `ServerConfig::SetLogPlaybackPath()` is called.

Only one `LogPlayback` instance may run at a time; this is enforced by the static flag `LogPlaybackPrivate::started` [src/systems/log/LogPlayback.cc:95]().

---

## System Interface

**Class diagram: LogPlayback and its private implementation**

```mermaid
classDiagram
    class LogPlayback {
        +Configure(Entity, sdf_Element, ECM, EventManager)
        +Reset(UpdateInfo, ECM)
        +Update(UpdateInfo, ECM)
        -dataPtr : LogPlaybackPrivate
    }
    class LogPlaybackPrivate {
        +batch : transport_log_Batch
        +log : unique_ptr~transport_log_Log~
        +logPath : string
        +extDest : string
        +instStarted : bool
        +eventManager : EventManager*
        +doReplaceResourceURIs : bool
        +prevParticleEmitterCmds : unordered_map~Entity,bool~
        +started$ : bool
        +Start(ECM) bool
        +ExtractStateAndResources() bool
        +ReplaceResourceURIs(ECM)
        +PrependLogPath(uri) string
        +Parse(ECM, SerializedState)
        +Parse(ECM, SerializedStateMap)
    }
    LogPlayback --> LogPlaybackPrivate
    LogPlayback ..|> ISystemConfigure
    LogPlayback ..|> ISystemReset
    LogPlayback ..|> ISystemUpdate
```

Sources: [src/systems/log/LogPlayback.hh:40-68](), [src/systems/log/LogPlayback.cc:55-118]()

---

## SDF Configuration

The plugin is configured via a single SDF parameter:

| Parameter | Type | Description |
|---|---|---|
| `playback_path` | `string` | Path to a directory containing `state.tlog`, or a path to a `.zip` archive |

**Example SDF plugin declaration:**

```xml
<plugin
  filename="gz-sim-log-system"
  name="gz::sim::systems::LogPlayback">
  <playback_path>/path/to/log/directory</playback_path>
</plugin>
```

In practice, the path is usually not set in SDF directly. Instead, `ServerConfig::SetLogPlaybackPath()` is called from application code, and the `Server` injects the plugin automatically. From the CLI:

```bash
gz sim --playback ~/.gz/sim/log/<timestamp>
```

Sources: [src/systems/log/LogPlayback.cc:154-198](), [test/integration/log_system.cc:759-764]()

---

## Initialization: `Configure` and `Start`

**Sequence diagram: LogPlayback startup**

```mermaid
sequenceDiagram
    participant Srv as "Server"
    participant LP as "LogPlayback::Configure"
    participant LPP as "LogPlaybackPrivate::Start"
    participant TLog as "transport::log::Log"
    participant ECM as "EntityComponentManager"

    Srv->>LP: "Configure(entity, sdf, ecm, eventMgr)"
    LP->>LP: "Read playback_path from SDF"
    LP->>LP: "common::absPath(logPath)"
    LP->>ECM: "SetEntityCreateOffset(MAX_I64/2)"
    alt "path is a .zip file"
        LP->>LPP: "ExtractStateAndResources()"
        LPP->>LPP: "fuel_tools::Zip::Extract(..., extDest)"
        LPP-->>LP: "logPath updated to extracted dir"
    end
    LP->>LPP: "Start(ecm)"
    LPP->>TLog: "Open(logPath/state.tlog)"
    LPP->>TLog: "QueryMessages() -> batch"
    LPP->>LPP: "Scan batch for first SerializedState or SerializedStateMap"
    LPP->>ECM: "SetState(initialStateMsg)"
    LPP->>ECM: "CreateComponent(worldEntity, LogPlaybackStatistics)"
    LPP->>LPP: "ReplaceResourceURIs(ecm)"
    LPP-->>LP: "instStarted = true, started = true"
```

Sources: [src/systems/log/LogPlayback.cc:154-296]()

### Entity ID Offset

Before any state is applied, `Configure` calls `_ecm.SetEntityCreateOffset(math::MAX_I64 / 2)` [src/systems/log/LogPlayback.cc:168](). This ensures that entity IDs created during playback (from the recorded log) do not collide with entity IDs created by the SDF world loader for the playback world itself.

### Initial State

`Start` scans the entire batch from the beginning for the first message of type `gz.msgs.SerializedState` or `gz.msgs.SerializedStateMap` [src/systems/log/LogPlayback.cc:234-261](). This message is used to populate the ECM with the world's initial state. All messages before it (typically a `gz.msgs.StringMsg` containing the SDF) are skipped.

### `LogPlaybackStatistics` Component

After loading the initial state, `Start` creates a `components::LogPlaybackStatistics` component on the world entity [src/systems/log/LogPlayback.cc:263-295](). This component stores the `start_time` and `end_time` of the log, derived from `transport::log::Log::StartTime()` and `EndTime()`. Other systems or test code can query this component to find the log's time bounds.

Sources: [src/systems/log/LogPlayback.cc:263-295](), [test/integration/log_system.cc:273-320]()

---

## Compressed Archive Support

If `playback_path` points to a file (not a directory), `LogPlayback` assumes it is a `.zip` archive [src/systems/log/LogPlayback.cc:172-186](). `ExtractStateAndResources` uses `gz::fuel_tools::Zip::Extract` to unpack it into a temporary directory named `<archive-basename>_extracted` [src/systems/log/LogPlayback.cc:427-454](). The `logPath` member is then updated to point inside the extracted directory.

On destruction, if `extDest` is non-empty, `common::removeAll(this->dataPtr->extDest)` cleans up the temporary extraction [src/systems/log/LogPlayback.cc:131-134]().

| Input path type | Behavior |
|---|---|
| Directory | Used directly; must contain `state.tlog` |
| `.zip` file | Extracted to `<name>_extracted/`, then treated as a directory |
| Other file extension | Error logged, playback aborted |

Sources: [src/systems/log/LogPlayback.cc:127-137](), [src/systems/log/LogPlayback.cc:427-454]()

---

## Per-Step Update Loop

Each simulation step, `LogPlayback::Update` is called with the current `UpdateInfo` (containing `simTime` and `dt`).

**Sequence diagram: LogPlayback::Update per step (forward playback)**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant LP as "LogPlayback::Update"
    participant TLog as "transport::log::Log"
    participant ECM as "EntityComponentManager"
    participant EvMgr as "EventManager"

    SR->>LP: "Update(info, ecm)"
    LP->>LP: "startTime = simTime - dt"
    LP->>LP: "endTime = simTime"
    LP->>TLog: "QueryMessages(AllTopics({startTime, endTime}))"
    TLog-->>LP: "batch (iterator)"
    loop "for each message in batch"
        alt "gz.msgs.SerializedStateMap"
            LP->>ECM: "SetState(SerializedStateMap)"
        else "gz.msgs.SerializedState"
            LP->>ECM: "SetState(SerializedState)"
        else "gz.msgs.StringMsg"
            LP->>LP: "skip (SDF string)"
        end
        LP->>LP: "ReplaceResourceURIs(ecm)"
    end
    LP->>ECM: "Each<ParticleEmitterCmd>(...)"
    alt "simTime >= log->EndTime()"
        LP->>EvMgr: "Emit<events::Pause>(true)"
    end
```

Sources: [src/systems/log/LogPlayback.cc:467-620]()

Steps with `dt == 0` (paused simulation) are skipped immediately [src/systems/log/LogPlayback.cc:472-475]().

---

## Time Seeking and Rewinding

Because the log stores *incremental* `ChangedState` messages (not absolute keyframes), seeking backward in time requires replaying the entire log from the beginning up to the target time. This is handled within `Update` when a negative `dt` is detected [src/systems/log/LogPlayback.cc:484-609]().

**Sequence diagram: Seeking backward / rewind**

```mermaid
sequenceDiagram
    participant Client as "gz::transport::Node"
    participant SR as "SimulationRunner"
    participant LP as "LogPlayback::Update"
    participant TLog as "transport::log::Log"
    participant ECM as "EntityComponentManager"

    Client->>SR: "Request /world/W/playback/control (LogPlaybackControl)"
    Note over SR: "Sets simTime back in time (negative dt on next step)"

    SR->>LP: "Update(info) where info.dt < 0"
    LP->>ECM: "Entities().Vertices() -> entitiesToRemove (all current)"
    LP->>LP: "startTime = duration::zero()"
    LP->>LP: "endTime = info.simTime"
    LP->>TLog: "QueryMessages(AllTopics({0, endTime}))"
    loop "for each message from t=0 to endTime"
        LP->>LP: "Track entity removals/additions in entitiesToRemove set"
        LP->>ECM: "SetState(msg)"
    end
    loop "for entity in entitiesToRemove"
        LP->>ECM: "RequestRemoveEntity(entity)"
    end
```

Sources: [src/systems/log/LogPlayback.cc:484-609](), [test/integration/log_system.cc:854-971]()

The `entitiesToRemove` set starts as all current entities [src/systems/log/LogPlayback.cc:489](). As the log is replayed from t=0, entities that appear are tracked. After all messages are processed, any entity still in `entitiesToRemove` is removed from the ECM via `RequestRemoveEntity` [src/systems/log/LogPlayback.cc:546-549]().

### Playback Control Transport Service

The service `/world/<world_name>/playback/control` accepts a `gz::msgs::LogPlaybackControl` request.

| Field | Effect |
|---|---|
| `seek` (`msgs::Time`) | Jump to the specified simulation time |
| `rewind` (bool) | Jump back to the start of the log |

Sources: [test/integration/log_system.cc:907-970]()

---

## Resource URI Handling

When `record_resources` was enabled during recording, model meshes and textures are stored inside the log directory. At playback time, `ReplaceResourceURIs` patches the `components::Geometry` and `components::Material` components in the ECM so that `file://` URIs point inside the log directory [src/systems/log/LogPlayback.cc:299-424]().

`PrependLogPath` applies the following logic:
1. If the URI starts with `file://` and the path portion does not already start with `logPath`, prepend `logPath` [src/systems/log/LogPlayback.cc:411-417]().
2. If the resulting absolute path does not exist on disk, set `doReplaceResourceURIs = false` [src/systems/log/LogPlayback.cc:362-366]().

Sources: [src/systems/log/LogPlayback.cc:299-424]()

---

## `Reset` Implementation

`LogPlayback` implements `ISystemReset` but `Reset` is intentionally a no-op [src/systems/log/LogPlayback.cc:457-464](). Arbitrary time jumps are handled internally by the `Update` loop.

---

## Summary of Key Symbols

| Symbol | File | Role |
|---|---|---|
| `LogPlayback` | [src/systems/log/LogPlayback.hh:40]() | Public system class |
| `LogPlaybackPrivate` | [src/systems/log/LogPlayback.cc:55]() | Internal state and logic |
| `LogPlaybackPrivate::started` | [src/systems/log/LogPlayback.cc:120]() | Static singleton guard |
| `LogPlaybackPrivate::Start` | [src/systems/log/LogPlayback.cc:201]() | Opens `.tlog`, seeds ECM |
| `LogPlaybackPrivate::ExtractStateAndResources` | [src/systems/log/LogPlayback.cc:427]() | Decompresses `.zip` |
| `LogPlaybackPrivate::Parse` | [src/systems/log/LogPlayback.cc:140]() | Calls `ECM::SetState()` |
| `LogPlaybackPrivate::ReplaceResourceURIs` | [src/systems/log/LogPlayback.cc:299]() | Patches mesh/material URIs |
| `components::LogPlaybackStatistics` | [src/systems/log/LogPlayback.cc:44]() | World component with log time bounds |
| `transport::log::Log` | [src/systems/log/LogPlayback.cc:92]() | SQLite `.tlog` reader |
| `transport::log::Batch` | [src/systems/log/LogPlayback.cc:89]() | Iterable query result |

Sources: [src/systems/log/LogPlayback.cc:1-620](), [src/systems/log/LogPlayback.hh:1-74](), [src/systems/log/CMakeLists.txt:1-8]()

---

# Page: State Serialization

# State Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Migration.md](Migration.md)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/systems/log/CMakeLists.txt](src/systems/log/CMakeLists.txt)
- [src/systems/log/LogPlayback.cc](src/systems/log/LogPlayback.cc)
- [src/systems/log/LogPlayback.hh](src/systems/log/LogPlayback.hh)
- [src/systems/log/LogRecord.cc](src/systems/log/LogRecord.cc)
- [src/systems/log/LogRecord.hh](src/systems/log/LogRecord.hh)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/helpers/EnvTestFixture.hh](test/helpers/EnvTestFixture.hh)
- [test/integration/log_system.cc](test/integration/log_system.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)
- [test/worlds/log_playback.sdf](test/worlds/log_playback.sdf)
- [test/worlds/log_record_dbl_pendulum.sdf](test/worlds/log_record_dbl_pendulum.sdf)

</details>



## Purpose and Scope

This page documents the data formats and code paths used to convert `EntityComponentManager` (ECM) state into protobuf messages and back. This serialization layer is the shared foundation for log recording, log playback, scene broadcasting to the GUI, and distributed simulation.

- For log **recording** configuration and topics, see [6.1]().
- For log **playback** mechanics and compressed archive loading, see [6.2]().
- For how `SceneBroadcaster` uses state messages to drive the GUI, see [5.3]().

---

## Protobuf Message Format

State is encoded in a hierarchy of protobuf messages defined in `gz-msgs`. These are binary-serialized via `SerializeToString` / `ParseFromString` and transported by `gz-transport`.

**State Message Hierarchy**

```mermaid
graph TD
    SSM["msgs::SerializedStepMap\n(per-step envelope with header timestamp)"]
    StatMap["msgs::SerializedStateMap\n(map keyed by entity ID)"]
    StatSeq["msgs::SerializedState\n(ordered list — legacy format)"]
    SE["msgs::SerializedEntity\n(id, remove flag, component map)"]
    SC["msgs::SerializedComponent\n(type ID, binary data, remove flag)"]

    SSM -->|"contains state field"| StatMap
    StatMap -->|"entities() map<uint64, SerializedEntity>"| SE
    StatSeq -->|"entities() repeated SerializedEntity"| SE
    SE -->|"components() map<uint64, SerializedComponent>"| SC
```

| Message | Key field(s) | Description |
|---|---|---|
| `SerializedStepMap` | `state` (`SerializedStateMap`) | Step-level envelope; used by `SceneBroadcaster` for `/world/W/state` |
| `SerializedStateMap` | `entities` (`map<uint64, SerializedEntity>`) | Current format; entity ID is the map key |
| `SerializedState` | `entities` (`repeated SerializedEntity`) | Legacy ordered-list format; still supported in log playback |
| `SerializedEntity` | `id`, `remove`, `components` | One entity; `remove = true` signals deletion |
| `SerializedComponent` | `type` (`ComponentTypeId`), `component` (bytes), `remove` | One component's serialized value |

`SerializedStateMap` is the active format. `SerializedState` is retained for backward compatibility when reading older `state.tlog` files.

Sources: [test/integration/log_system.cc:25-25](), [src/systems/log/LogPlayback.cc:140-151](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-127]()

---

## Component Serialization

Each component's value is serialized into the `component` bytes field of `SerializedComponent`. The mechanism is defined on `components::BaseComponent` and dispatched by the `Component<T, Tag, Serializer>` template.

**Component Serialization Dispatch**

```mermaid
graph TD
    AddEnt["AddEntityToMessage()"]
    BaseComp["BaseComponent::Serialize(std::ostream&)"]
    StreamOp["T has operator<<\n→ writes via stream"]
    MsgSer["serializers::MsgSerializer\n→ SerializeToString() for gz::msgs types"]
    CustomSer["Subclass overrides\nSerialize() / Deserialize()"]
    Empty["No operator defined\n→ empty string + warning"]
    SC["SerializedComponent::component (bytes)"]

    AddEnt --> BaseComp
    BaseComp --> StreamOp
    BaseComp --> MsgSer
    BaseComp --> CustomSer
    BaseComp --> Empty
    StreamOp --> SC
    MsgSer --> SC
    CustomSer --> SC
```

The three supported serialization strategies:

1. **Stream operator**: If the held type `T` defines `operator<<` and `operator>>`, the default `Component<T>` template uses those to serialize/deserialize. This covers most built-in types like `gz::math::Pose3d` and `std::string`. [src/Component_TEST.cc:135-145]()

2. **`MsgSerializer`**: Components holding `gz::msgs` protobuf types declare `serializers::MsgSerializer` as their serializer template argument. This calls `data.SerializeToString()` / `data.ParseFromString()`. [src/Component_TEST.cc:85-88]()

3. **Override**: A component subclass can override `Serialize(std::ostream&)` and `Deserialize(std::istream&)` on `BaseComponent` directly for custom behavior. [src/Component_TEST.cc:200-211]()

If none of the above apply, `Serialize` writes nothing and logs a warning; the component data will not survive a round-trip.

Sources: [src/Component_TEST.cc:135-211](), [include/gz/sim/components/Component.hh:1-100](), [src/ComponentFactory_TEST.cc:92-99]()

---

## ECM State Serialization Methods

All state serialization logic lives in `EntityComponentManager`.

| Method | Output | Content |
|---|---|---|
| `State()` | `msgs::SerializedStepMap` | All entities and all components (full snapshot) |
| `ChangedState()` | `msgs::SerializedStepMap` | Only entities/components with a change flag, plus newly created and removed entities |
| `SetState(const msgs::SerializedStateMap&)` | _(mutates ECM)_ | Applies map-format state |
| `SetState(const msgs::SerializedState&)` | _(mutates ECM)_ | Applies legacy list-format state |

Internally, `State()` and `ChangedState()` both call `AddEntityToMessage()` for each qualifying entity. `CalculateStateThreadLoad()` pre-divides the workload across worker threads to parallelize the serialization of large worlds. [src/EntityComponentManager.cc:75-75]()

### Component Change States

The ECM tracks which components changed since the last step. These states control what `ChangedState()` includes:

| `ComponentState` enum | Tracked in (`EntityComponentManagerPrivate`) | Included in `ChangedState()` |
|---|---|---|
| `NoChange` | (not tracked) | No |
| `OneTimeChange` | `oneTimeChangedComponents` | Always |
| `PeriodicChange` | `periodicChangedComponents` | When periodic publication is enabled |

Sources: [src/EntityComponentManager.cc:153-160]()

### Entity-Level State Flags

In addition to per-component states, the ECM tracks entity-level events that affect what is serialized:

| Collection | Populated by | Serialization effect |
|---|---|---|
| `newlyCreatedEntities` | `CreateEntity()` | Entity and all its components always included |
| `toRemoveEntities` | `RequestRemoveEntity()` | Entity serialized with `remove = true` |
| `modifiedComponents` | `AddModifiedComponent()` | Entity included in `ChangedState()` |

Sources: [src/EntityComponentManager.cc:162-168](), [src/EntityComponentManager.cc:116-116]()

`SetRemovedComponentsMsgs()` has two overloads: one for `msgs::SerializedEntity*` and one for `msgs::SerializedStateMap&`, to support both the per-entity and batch-serialization code paths. [src/EntityComponentManager.cc:99-110]()

---

## Serialization Data Flow

**End-to-End State Serialization Flow**

```mermaid
sequenceDiagram
    participant ECM as "EntityComponentManager"
    participant SB as "SceneBroadcaster\n(PostUpdate)"
    participant LR as "LogRecord\n(PostUpdate)"
    participant TLog as "state.tlog\n(gz-transport Recorder)"
    participant LP as "LogPlayback\n(Update)"
    participant GUI as "GuiRunner\n(GUI-side ECM)"

    ECM->>SB: "ChangedState() → SerializedStepMap"
    SB->>GUI: "publish /world/W/state (SerializedStepMap)"
    GUI->>GUI: "SetState(SerializedStateMap)"

    ECM->>LR: "ChangedState() → SerializedStateMap"
    LR->>TLog: "publish /world/W/changed_state\n→ recorded to state.tlog"

    TLog->>LP: "replay SerializedStateMap\nor SerializedState per step"
    LP->>ECM: "SetState(SerializedStateMap)\nor SetState(SerializedState)"
```

Sources: [src/systems/log/LogRecord.cc:143-145](), [src/systems/log/LogPlayback.cc:140-151](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-132]()

---

## Usage in LogRecord

`LogRecord::PostUpdate` publishes topics that `gz-transport`'s `Recorder` writes into `state.tlog`:

| Topic | Message type | When published |
|---|---|---|
| `/{logDirBasename}/sdf` | `gz.msgs.StringMsg` | Once on first `PostUpdate` |
| `/world/{worldName}/changed_state` | `gz.msgs.SerializedStateMap` | Every step (or at `record_period` rate) |

Sources: [src/systems/log/LogRecord.cc:140-150](), [src/systems/log/LogRecord.cc:162-166]()

Because `ChangedState()` is used rather than `State()`, each recorded message is **differential** — it only contains what changed in that step. The first message after startup is effectively a full snapshot because all entities are newly created at step zero.

The `record_period` SDF parameter throttles how often `changed_state` is published. When set, `LogRecord::PostUpdate` compares `_info.simTime - lastRecordSimTime` against the period before publishing. [src/systems/log/LogRecord.cc:162-166]()

---

## Usage in LogPlayback

`LogPlayback` reads messages from `state.tlog` and applies them to the ECM each step. The two `Parse` overloads delegate directly to `SetState`:

```cpp
LogPlaybackPrivate::Parse(EntityComponentManager&, const msgs::SerializedStateMap&)
    → _ecm.SetState(_msg)

LogPlaybackPrivate::Parse(EntityComponentManager&, const msgs::SerializedState&)
    → _ecm.SetState(_msg)
```

Sources: [src/systems/log/LogPlayback.cc:140-151]()

On startup, `LogPlaybackPrivate::Start()` scans the batch from the beginning and applies the first `SerializedState` or `SerializedStateMap` it finds as the initial world state. [src/systems/log/LogPlayback.cc:201-218]()

During each `Update`, `LogPlayback` queries the log for messages and applies each state message in order. [src/systems/log/LogPlayback.cc:79-86]()

---

## Usage in SceneBroadcaster

`SceneBroadcaster` uses `msgs::SerializedStepMap` as the wire format for:

- The `/world/W/state` publish topic (periodically throttled)
- The `/world/W/state` service response (on-demand full snapshot)

On every `PostUpdate`, `SceneBroadcaster` calls `ChangedState()`. [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-128]()

Publication is triggered based on time intervals or immediate entity changes. `SceneBroadcasterPrivate::StateService` provides a full snapshot via `msgs::SerializedStepMap`. [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-128]()

---

## Usage in Distributed Simulation

In the primary-secondary distributed simulation architecture (see [3.5]()), `SerializedStateMap` is the wire format for synchronizing ECM state between the primary and secondary simulation instances. The same `SetState()` / `State()` API is reused; only the transport mechanism differs.

---

## Key Code Entity Map

**Key Code Entities for State Serialization**

```mermaid
graph LR
    subgraph "EntityComponentManager.cc"
        State["State()"]
        ChangedState["ChangedState()"]
        SetStateMap["SetState(SerializedStateMap&)"]
        SetStateSeq["SetState(SerializedState&)"]
        AddEnt["AddEntityToMessage()"]
        SetRemoved["SetRemovedComponentsMsgs()"]
        CalcLoad["CalculateStateThreadLoad()"]
    end

    subgraph "components/Component.hh"
        Ser["Serialize(std::ostream&)"]
        Deser["Deserialize(std::istream&)"]
        MsgSer["serializers::MsgSerializer"]
    end

    subgraph "LogRecord.cc"
        LR_Post["PostUpdate()"]
        statePub["statePub\n(SerializedStateMap publisher)"]
    end

    subgraph "LogPlayback.cc"
        Parse1["Parse(ecm, SerializedStateMap&)"]
        Parse2["Parse(ecm, SerializedState&)"]
        LP_Start["Start()"]
    end

    subgraph "SceneBroadcaster.cc"
        SB_StateService["StateService()"]
    end

    State --> AddEnt
    ChangedState --> AddEnt
    AddEnt --> Ser
    AddEnt --> SetRemoved
    AddEnt --> CalcLoad
    SetStateMap --> Deser
    SetStateSeq --> Deser

    LR_Post --> ChangedState
    LR_Post --> statePub

    LP_Start --> Parse1
    LP_Start --> Parse2
    Parse1 --> SetStateMap
    Parse2 --> SetStateSeq

    SB_StateService --> State
```

Sources: [src/EntityComponentManager.cc:75-110](), [src/systems/log/LogRecord.cc:140-145](), [src/systems/log/LogPlayback.cc:140-151](), [src/systems/scene_broadcaster/SceneBroadcaster.cc:127-128]()

---

# Page: System Plugins

# System Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/lift_drag_battery.sdf](examples/worlds/lift_drag_battery.sdf)
- [examples/worlds/linear_battery_demo.sdf](examples/worlds/linear_battery_demo.sdf)
- [src/systems/battery_plugin/CMakeLists.txt](src/systems/battery_plugin/CMakeLists.txt)
- [src/systems/battery_plugin/LinearBatteryPlugin.cc](src/systems/battery_plugin/LinearBatteryPlugin.cc)
- [src/systems/battery_plugin/LinearBatteryPlugin.hh](src/systems/battery_plugin/LinearBatteryPlugin.hh)
- [src/systems/user_commands/UserCommands.cc](src/systems/user_commands/UserCommands.cc)
- [test/integration/battery_plugin.cc](test/integration/battery_plugin.cc)
- [test/integration/user_commands.cc](test/integration/user_commands.cc)
- [test/worlds/battery.sdf](test/worlds/battery.sdf)
- [test/worlds/battery_thruster_consumer.sdf](test/worlds/battery_thruster_consumer.sdf)
- [tutorials/battery.md](tutorials/battery.md)

</details>



System plugins are the primary mechanism for extending simulation logic in Gazebo. They operate on entities and components within the Entity-Component-System (ECS) framework, providing functionality ranging from physics integration and sensor simulation to complex robot controllers.

Built-in systems are located in the `src/systems/` directory and are loaded as shared libraries at runtime.

## Core Built-in Systems

The following diagrams illustrate the relationship between high-level simulation concepts and the underlying code entities for major built-in systems.

### Control and Kinematics Mapping
This diagram bridges natural language concepts of vehicle control to the specific C++ classes and components used in the codebase.

```mermaid
graph TD
    subgraph "Natural Language Concepts"
        DDRIVE["Differential Drive"]
        BATTERY["Battery Management"]
        USER_CMD["User Interaction"]
    end

    subgraph "Code Entity Space (gz-sim)"
        direction LR
        class_DD["gz::sim::systems::DiffDrive"]
        class_BAT["gz::sim::systems::LinearBatteryPlugin"]
        class_UC["gz::sim::systems::UserCommands"]
        
        comp_VEL["components::JointVelocityCmd"]
        comp_SOC["components::BatterySoC"]
        comp_LOAD["components::BatteryPowerLoad"]
        
        func_EXE["UserCommandBase::Execute()"]
        func_CRE["CreateCommand::CreateFromMsg()"]
    end

    DDRIVE -.-> class_DD
    BATTERY -.-> class_BAT
    USER_CMD -.-> class_UC

    class_UC --> func_EXE
    func_EXE --> func_CRE
    
    class_BAT --> comp_SOC
    class_BAT --> comp_LOAD
```
Sources: [src/systems/user_commands/UserCommands.cc:108-180](), [src/systems/battery_plugin/LinearBatteryPlugin.cc:56-187]()

### System Interface Implementation
How built-in systems map to the simulation lifecycle interfaces.

```mermaid
graph TD
    subgraph "ISystem Interfaces"
        ISC["ISystemConfigure"]
        ISPU["ISystemPreUpdate"]
        ISU["ISystemUpdate"]
        ISPO["ISystemPostUpdate"]
        ISR["ISystemReset"]
    end

    subgraph "System Implementations"
        UC["UserCommands"]
        BAT["LinearBatteryPlugin"]
    end

    UC --- ISC
    UC --- ISPU

    BAT --- ISC
    BAT --- ISPU
    BAT --- ISU
    BAT --- ISPO
    BAT --- ISR
```
Sources: [src/systems/user_commands/UserCommands.hh:44-75](), [src/systems/battery_plugin/LinearBatteryPlugin.hh:73-118]()

---

## Detailed System Categories

### User Commands System
The `UserCommands` system provides a transport-based API for modifying the simulation world at runtime. It utilizes a command queue pattern where requests like `CreateCommand` [src/systems/user_commands/UserCommands.cc:160-180]() or `RemoveCommand` [src/systems/user_commands/UserCommands.cc:183-193]() are executed during the simulation update loop. It supports both asynchronous and blocking variants for services such as `/create`, `/remove`, and `/set_pose`.

For details, see [User Commands System](#7.1).

### Battery Simulation
The `LinearBatteryPlugin` tracks the State of Charge (SoC) using an open-circuit voltage model [src/systems/battery_plugin/LinearBatteryPlugin.cc:103-130](). It interacts with `BatteryPowerLoad` components to calculate discharge rates based on consumer requirements. When the SoC reaches zero, the system can automatically disable model joints by setting their forces to zero [tutorials/battery.md:5-7]().
* **Key Component**: `components::BatterySoC` [src/systems/battery_plugin/LinearBatteryPlugin.cc:43]()
* **Interface**: Supports recharging via `OnEnableRecharge` [src/systems/battery_plugin/LinearBatteryPlugin.cc:67]() and `OnDisableRecharge` [src/systems/battery_plugin/LinearBatteryPlugin.cc:71]().

For details, see [Battery Plugin](#7.2).

### Vehicle Controllers
Gazebo ships with several standard vehicle controllers:
* **Differential Drive**: Controls models with two or more wheels using `Twist` messages. It calculates odometry and can publish transforms (TF).
* **Multicopter Systems**: Includes `MulticopterMotorModel` for rotor physics and `MulticopterVelocityControl` for high-level flight control using Lee velocity controllers.

For details, see [Differential Drive](#7.3) and [Multicopter Systems](#7.4).

### State and Data Publication
Systems dedicated to streaming simulation data to external tools or other plugins:
* **Pose Publisher**: Periodically publishes the poses of selected entities (links, models, etc.) over Gazebo Transport using the `Pose` or `Pose_V` message types.
* **Scene Broadcaster**: Essential for GUI synchronization, broadcasting the entire state of the world to the `/world/<name>/scene/info` and `/world/<name>/state` topics.

For details, see [Pose Publisher](#7.5).

### Specialized Physics and Sensors
This category covers environmental effects and non-rendering sensors:
* **Environmental**: `Buoyancy`, `Hydrodynamics`, `LiftDrag`, and `WindEffects`.
* **Sensors**: `Imu`, `Altimeter`, `Magnetometer`, and `AirPressure`. These operate as non-rendering sensors within the ECS.
* **Mechanisms**: `DetachableJoint`, `TriggeredPublisher`, and `Breadcrumbs` for deploying entities during simulation.

For details, see [Additional System Plugins](#7.6).

### Custom Plugin Development
Developers can implement the `ISystem` interfaces (such as `ISystemConfigure`, `ISystemPreUpdate`, etc.) to create domain-specific logic. This involves using the `GZ_ADD_PLUGIN` macro to register the class [src/systems/battery_plugin/LinearBatteryPlugin.cc:34]().

For details, see [Creating System Plugins](#7.7).

Sources: [src/systems/user_commands/UserCommands.cc:132-157](), [src/systems/battery_plugin/LinearBatteryPlugin.hh:40-71](), [tutorials/battery.md:1-11](), [src/systems/battery_plugin/CMakeLists.txt:1-6]()

---

# Page: User Commands System

# User Commands System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/systems/user_commands/UserCommands.cc](src/systems/user_commands/UserCommands.cc)
- [test/integration/user_commands.cc](test/integration/user_commands.cc)

</details>



The `UserCommands` system is the server-side plugin that receives external requests to mutate simulation state — spawning entities, teleporting models, modifying lights, changing physics parameters, and more. It bridges the `gz-transport` service/topic layer to the `EntityComponentManager` (ECM).

This page covers the internal architecture of the system, all transport endpoints it exposes, and the command queue pattern it uses to defer mutations to the simulation's `PreUpdate` phase. For details on how the ECM stores and tracks component changes after mutation, see [Entity-Component Manager](#3.2). For how GUI plugins trigger these commands (e.g. dragging a model in the 3D view), see [Component Inspector](#8.2) and [Entity Tree and Scene Interaction](#8.3).

---

## Plugin Registration

The system is registered as `gz::sim::systems::UserCommands` [src/systems/user_commands/UserCommands.cc:1034-1035]() and loaded from the shared library `gz-sim-user-commands-system`. It is typically included in world SDF files alongside the `Physics` and `SceneBroadcaster` systems.

The system implements the `ISystemPreUpdate` interface to process commands and `ISystemConfigurePriority` to ensure correct execution ordering relative to other systems [src/systems/user_commands/UserCommands.cc:577-581]().

Sources: [src/systems/user_commands/UserCommands.cc:577-581](), [src/systems/user_commands/UserCommands.cc:1034-1035]()

---

## Class Structure

The system uses a command pattern where each transport request is encapsulated in a class derived from `UserCommandBase` [src/systems/user_commands/UserCommands.cc:132-157](). These commands are stored in a queue and executed during the simulation's `PreUpdate` phase.

**Class hierarchy diagram for UserCommands**

```mermaid
classDiagram
    class UserCommands {
        +Configure(entity, sdf, ecm, eventMgr)
        +PreUpdate(info, ecm)
        +ConfigurePriority() PriorityType
        -dataPtr: UserCommandsPrivate
    }
    class UserCommandsPrivate {
        +pendingCmds: vector~unique_ptr~UserCommandBase~~
        +pendingMutex: mutex
        +node: transport::Node
        +iface: shared_ptr~UserCommandsInterface~
        +kServiceHandlerTimeoutMs: unsigned int
        +ServiceHandler~CommandT,InputT~(req, res) bool
        +BlockingServiceHandler~CommandT,InputT~(req, res) bool
        +AdvertiseService~CommandT,InputT~(topic, name)
        +OnCmdLight(msg)
        +OnCmdMaterialColor(msg)
    }
    class UserCommandsInterface {
        +ecm: EntityComponentManager*
        +creator: unique_ptr~SdfEntityCreator~
        +worldEntity: Entity
        +setAllLightEntities: bool
        +HasContactSensor(collision) bool
    }
    class UserCommandBase {
        +promise: promise~bool~
        +Execute() bool
        #msg: protobuf::Message*
        #iface: shared_ptr~UserCommandsInterface~
    }
    class CreateCommand
    class RemoveCommand
    class LightCommand
    class PoseCommand
    class PoseVectorCommand
    class PhysicsCommand
    class SphericalCoordinatesCommand
    class EnableCollisionCommand
    class DisableCollisionCommand
    class VisualCommand
    class WheelSlipCommand

    UserCommands --> UserCommandsPrivate
    UserCommandsPrivate --> UserCommandsInterface
    UserCommandsPrivate --> UserCommandBase
    UserCommandBase <|-- CreateCommand
    UserCommandBase <|-- RemoveCommand
    UserCommandBase <|-- LightCommand
    UserCommandBase <|-- PoseCommand
    UserCommandBase <|-- PoseVectorCommand
    UserCommandBase <|-- PhysicsCommand
    UserCommandBase <|-- SphericalCoordinatesCommand
    UserCommandBase <|-- EnableCollisionCommand
    UserCommandBase <|-- DisableCollisionCommand
    UserCommandBase <|-- VisualCommand
    UserCommandBase <|-- WheelSlipCommand
```

Sources: [src/systems/user_commands/UserCommands.cc:108-448](), [src/systems/user_commands/UserCommands.cc:453-507]()

---

## Transport Endpoints

`Configure()` reads the world name from the ECM and advertises all services under the prefix `/world/<world_name>/` [src/systems/user_commands/UserCommands.cc:607-673]().

**Transport service and topic map**

```mermaid
graph LR
    subgraph "gz-transport"
        S1["/world/W/create"]
        S2["/world/W/create_multiple"]
        S3["/world/W/remove"]
        S4["/world/W/set_pose"]
        S5["/world/W/set_pose_vector"]
        S6["/world/W/light_config"]
        S7["/world/W/set_physics"]
        S8["/world/W/set_spherical_coordinates"]
        S9["/world/W/enable_collision"]
        S10["/world/W/disable_collision"]
        S11["/world/W/visual_config"]
        S12["/world/W/wheel_slip"]
        T1["/world/W/light_config (topic)"]
        T2["/world/W/material_color (topic)"]
    end

    subgraph "UserCommandsPrivate"
        SH["ServiceHandler~CommandT,InputT~"]
        BSH["BlockingServiceHandler~CommandT,InputT~"]
        OCL["OnCmdLight"]
        OCM["OnCmdMaterialColor"]
    end

    S1 --> SH
    S1 --> BSH
    S2 --> SH
    S2 --> BSH
    S3 --> SH
    S3 --> BSH
    S4 --> SH
    S4 --> BSH
    S5 --> SH
    S5 --> BSH
    S6 --> SH
    S6 --> BSH
    S7 --> SH
    S7 --> BSH
    S8 --> SH
    S8 --> BSH
    S9 --> SH
    S9 --> BSH
    S10 --> SH
    S10 --> BSH
    S11 --> SH
    S11 --> BSH
    S12 --> SH
    S12 --> BSH
    T1 --> OCL
    T2 --> OCM
```

Sources: [src/systems/user_commands/UserCommands.cc:607-673](), [src/systems/user_commands/UserCommands.cc:739-757]()

### Full Service Reference

Every service also has a `/blocking` variant (e.g. `/world/W/create/blocking`) that waits until the command has actually been executed before returning [src/systems/user_commands/UserCommands.cc:759-800](). The timeout for blocking calls is 5000 ms [src/systems/user_commands/UserCommands.cc:460]().

| Service topic | Request type | Command class | Notes |
|---|---|---|---|
| `/world/W/create` | `msgs::EntityFactory` | `CreateCommand` | Spawn one entity [src/systems/user_commands/UserCommands.cc:644]() |
| `/world/W/create_multiple` | `msgs::EntityFactory_V` | `CreateCommand` | Spawn a batch of entities [src/systems/user_commands/UserCommands.cc:647]() |
| `/world/W/remove` | `msgs::Entity` | `RemoveCommand` | Remove a model or light [src/systems/user_commands/UserCommands.cc:650]() |
| `/world/W/set_pose` | `msgs::Pose` | `PoseCommand` | Teleport one entity [src/systems/user_commands/UserCommands.cc:653]() |
| `/world/W/set_pose_vector` | `msgs::Pose_V` | `PoseVectorCommand` | Teleport multiple entities [src/systems/user_commands/UserCommands.cc:656]() |
| `/world/W/light_config` | `msgs::Light` | `LightCommand` | Modify light parameters [src/systems/user_commands/UserCommands.cc:659]() |
| `/world/W/set_physics` | `msgs::Physics` | `PhysicsCommand` | Change step size, real-time factor, etc. [src/systems/user_commands/UserCommands.cc:662]() |
| `/world/W/set_spherical_coordinates` | `msgs::SphericalCoordinates` | `SphericalCoordinatesCommand` | Set world GPS reference [src/systems/user_commands/UserCommands.cc:665]() |
| `/world/W/enable_collision` | `msgs::Entity` | `EnableCollisionCommand` | Re-enable a collision shape [src/systems/user_commands/UserCommands.cc:668]() |
| `/world/W/disable_collision` | `msgs::Entity` | `DisableCollisionCommand` | Disable a collision shape [src/systems/user_commands/UserCommands.cc:671]() |
| `/world/W/visual_config` | `msgs::Visual` | `VisualCommand` | Modify visual material [src/systems/user_commands/UserCommands.cc:740]() |
| `/world/W/wheel_slip` | `msgs::WheelSlipParametersCmd` | `WheelSlipCommand` | Change wheel slip compliance [src/systems/user_commands/UserCommands.cc:752]() |

Sources: [src/systems/user_commands/UserCommands.cc:607-673](), [src/systems/user_commands/UserCommands.cc:739-800]()

---

## Command Queue Pattern

Service handlers and topic callbacks never execute commands directly. Instead, they enqueue a command object and return. `PreUpdate()` drains the queue each simulation step [src/systems/user_commands/UserCommands.cc:676-709]().

**Command lifecycle sequence diagram**

```mermaid
sequenceDiagram
    participant C as "Caller (gz-transport)"
    participant SH as "ServiceHandler / OnCmdLight"
    participant Q as "pendingCmds (mutex-guarded)"
    participant PU as "UserCommands::PreUpdate"
    participant CMD as "UserCommandBase::Execute"
    participant ECM as "EntityComponentManager"

    C->>SH: "Request (e.g. msgs::Pose)"
    SH->>SH: "Copy message, construct CommandT"
    SH->>Q: "lock + push_back(cmd)"
    SH->>C: "return true (async) OR wait on future (blocking)"

    Note over C,SH: "Blocking variant holds here via future.wait_for(5000ms)"

    PU->>Q: "lock + move pendingCmds to local vector"
    loop "for each cmd in local vector"
        PU->>CMD: "cmd->Execute()"
        CMD->>ECM: "Create/remove/modify entities & components"
        CMD->>PU: "result bool"
        PU->>SH: "cmd->promise.set_value(result)"
    end
```

Sources: [src/systems/user_commands/UserCommands.cc:676-709](), [src/systems/user_commands/UserCommands.cc:759-800]()

---

## Command Implementations

### `CreateCommand`
Handles both single and batch entity creation [src/systems/user_commands/UserCommands.cc:160-180](). It supports creating entities from SDF strings, files, `msgs::Light` messages, or cloning existing entities [src/systems/user_commands/UserCommands.cc:843-918](). It uses `SdfEntityCreator` to instantiate the entities within the ECM [src/systems/user_commands/UserCommands.cc:114]().

### `RemoveCommand`
Resolves target entities by ID or name/type and calls `ecm->RequestRemoveEntity(entity)` [src/systems/user_commands/UserCommands.cc:183-193]().

### `PoseCommand` and `PoseVectorCommand`
Writes `components::PoseCmd` on entities, which is later consumed by the Physics system to update the entity's state [src/systems/user_commands/UserCommands.cc:76](), [src/systems/user_commands/UserCommands.cc:521-527]().

### `LightCommand`
Modifies light parameters by writing a `components::LightCmd` component [src/systems/user_commands/UserCommands.cc:70](). It can be configured to update all matching light entities via the `set_all_light_entities` SDF parameter [src/systems/user_commands/UserCommands.cc:127]().

### `PhysicsCommand`
Updates simulation physics parameters (like step size or gravity) by writing to `components::PhysicsCmd` on the world entity [src/systems/user_commands/UserCommands.cc:77]().

### `VisualCommand`
Modifies visual properties, such as material colors or transparency, by writing `components::VisualCmd` [src/systems/user_commands/UserCommands.cc:91]().

---

## ECM Components Written

The following components are primarily used as "Command Components" to signal desired state changes to other systems:

| Component | Written by | Consumed by |
|---|---|---|
| `components::PoseCmd` | `PoseCommand` | Physics system |
| `components::LightCmd` | `LightCommand` | Rendering / SceneBroadcaster |
| `components::PhysicsCmd` | `PhysicsCommand` | Physics system |
| `components::VisualCmd` | `VisualCommand` | Rendering / SceneBroadcaster |
| `components::WheelSlipCmd` | `WheelSlipCommand` | Physics system |

Sources: [src/systems/user_commands/UserCommands.cc:67-92]()

---

## GUI Integration

The **Component Inspector** GUI plugin allows users to trigger these commands via the UI. When a user modifies a value in the inspector (e.g., a Pose or Light color), the plugin sends the corresponding transport message to the `UserCommands` system.

**Interaction between GUI and UserCommands**

```mermaid
sequenceDiagram
    participant UI as "ComponentInspector (QML)"
    participant CI as "ComponentInspector (C++)"
    participant T as "gz-transport"
    participant UC as "UserCommands System"

    UI->>CI: "onPose(x, y, z, r, p, y)"
    CI->>T: "Request /world/W/set_pose (msgs::Pose)"
    T->>UC: "Enqueues PoseCommand"
    Note over UC: "PreUpdate: executes command and updates ECM"
```

Sources: [test/integration/user_commands.cc:169-171](), [src/systems/user_commands/UserCommands.cc:739-757]()

---

## SDF Configuration

| Parameter | Type | Default | Description |
|---|---|---|---|
| `set_all_light_entities` | `bool` | `false` | If true, light commands apply to all entities matching the name [src/systems/user_commands/UserCommands.cc:634-641](). |

Sources: [src/systems/user_commands/UserCommands.cc:634-641]()

---

# Page: Battery Plugin

# Battery Plugin

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/lift_drag_battery.sdf](examples/worlds/lift_drag_battery.sdf)
- [examples/worlds/linear_battery_demo.sdf](examples/worlds/linear_battery_demo.sdf)
- [src/systems/battery_plugin/CMakeLists.txt](src/systems/battery_plugin/CMakeLists.txt)
- [src/systems/battery_plugin/LinearBatteryPlugin.cc](src/systems/battery_plugin/LinearBatteryPlugin.cc)
- [src/systems/battery_plugin/LinearBatteryPlugin.hh](src/systems/battery_plugin/LinearBatteryPlugin.hh)
- [test/integration/battery_plugin.cc](test/integration/battery_plugin.cc)
- [test/worlds/battery.sdf](test/worlds/battery.sdf)
- [test/worlds/battery_thruster_consumer.sdf](test/worlds/battery_thruster_consumer.sdf)
- [tutorials/battery.md](tutorials/battery.md)

</details>



This page documents the `LinearBatteryPlugin` system, which simulates battery energy consumption and charging on robot models in gz-sim. It covers the voltage model, SDF configuration parameters, the `BatteryPowerLoad` consumer interface, transport topics and services, and how external systems can register as battery consumers.

For information about how the Sensors system disables sensors when battery is depleted, see [5.2](). For the general system plugin interface pattern, see [3.3]().

---

## Overview

The battery plugin tracks charge level, computes terminal voltage via a linear open-circuit model, and exposes state over gz-transport. When charge reaches zero, all joint forces on the model are zeroed. The plugin is registered as `gz::sim::systems::LinearBatteryPlugin` and loaded as a model-level plugin.

**Source files:**
- [src/systems/battery_plugin/LinearBatteryPlugin.hh]()
- [src/systems/battery_plugin/LinearBatteryPlugin.cc]()
- [src/systems/battery_plugin/CMakeLists.txt]()

---

## Class Structure

**Class hierarchy diagram:**

```mermaid
classDiagram
    class "gz::sim::System" {
    }
    class "ISystemConfigure" {
        +Configure()
    }
    class "ISystemPreUpdate" {
        +PreUpdate()
    }
    class "ISystemUpdate" {
        +Update()
    }
    class "ISystemPostUpdate" {
        +PostUpdate()
    }
    class "LinearBatteryPlugin" {
        +Configure()
        +PreUpdate()
        +Update()
        +PostUpdate()
        -OnUpdateVoltage()
        -dataPtr: LinearBatteryPluginPrivate
    }
    class "LinearBatteryPluginPrivate" {
        +e0: double
        +e1: double
        +q: double
        +c: double
        +r: double
        +tau: double
        +iraw: double
        +ismooth: double
        +soc: double
        +tCharge: double
        +startDraining: atomic_bool
        +startCharging: atomic_bool
        +battery: common::BatteryPtr
        +batteryEntity: Entity
        +statePub: Node::Publisher
        +consumerId: int32_t
        +Reset()
        +StateOfCharge()
        +OnEnableRecharge()
        +OnDisableRecharge()
        +OnBatteryDrainingMsg()
        +OnBatteryStopDrainingMsg()
    }
    class "gz::common::Battery" {
        +Init()
        +Update()
        +SetUpdateFunc()
        +AddConsumer()
        +SetPowerLoad()
        +RemoveConsumer()
        +Voltage()
        +PowerLoads()
    }

    "gz::sim::System" <|-- "LinearBatteryPlugin"
    "ISystemConfigure" <|-- "LinearBatteryPlugin"
    "ISystemPreUpdate" <|-- "LinearBatteryPlugin"
    "ISystemUpdate" <|-- "LinearBatteryPlugin"
    "ISystemPostUpdate" <|-- "LinearBatteryPlugin"
    "LinearBatteryPlugin" *-- "LinearBatteryPluginPrivate"
    "LinearBatteryPluginPrivate" *-- "gz::common::Battery"
```

Sources: [src/systems/battery_plugin/LinearBatteryPlugin.hh:73-113](), [src/systems/battery_plugin/LinearBatteryPlugin.cc:56-187]()

---

## ECM Components

The plugin creates and maintains two component types on ECM entities:

| Component | Header | Carrier Entity | Data Type | Description |
|---|---|---|---|---|
| `components::BatterySoC` | `gz/sim/components/BatterySoC.hh` | battery entity | `double` | State of charge in `[0.0, 1.0]` |
| `components::BatteryPowerLoad` | `gz/sim/components/BatteryPowerLoad.hh` | consumer entity | `BatteryPowerLoadInfo` | Power draw in Watts + target battery entity ID |

`BatteryPowerLoadInfo` is a struct with two fields:
- `batteryId` — the `Entity` ID of the battery (used to route consumption to the correct battery)
- `batteryPowerLoad` — power draw in Watts

**Component and entity relationships:**

```mermaid
graph TD
    subgraph "ECM Entities"
        ME["model entity\n(LinearBatteryPlugin attached here)"]
        BE["battery entity\n(created by plugin in Configure)"]
        CE["consumer entity\n(created by external system)"]
    end

    subgraph "Components on battery entity"
        NAM["components::Name\n(battery_name)"]
        SOC["components::BatterySoC\n(soc: double)"]
    end

    subgraph "Components on consumer entity"
        BPL["components::BatteryPowerLoad\n(BatteryPowerLoadInfo{batteryId, watts})"]
    end

    ME -->|"SetParentEntity"| BE
    CE -->|"SetParentEntity"| BE
    BE --- NAM
    BE --- SOC
    CE --- BPL
```

Sources: [src/systems/battery_plugin/LinearBatteryPlugin.cc:288-298](), [src/systems/battery_plugin/LinearBatteryPlugin.cc:415-418]()

---

## Voltage and Charge Model

The plugin implements a linear open-circuit voltage (OCV) model. The terminal voltage at each time step is:

```
E(t) = e0 + e1 * (1 - q/c) - r * ismooth
```

Where:
- `e0` = `open_circuit_voltage_constant_coef` — voltage at full charge (V)
- `e1` = `open_circuit_voltage_linear_coef` — voltage drop at zero charge (V, typically negative)
- `q` = instantaneous charge (Ah)
- `c` = capacity (Ah)
- `r` = internal resistance (Ohm)
- `ismooth` = low-pass filtered current (A)

**Current smoothing** uses a first-order IIR filter with characteristic time `tau`:

```
k = dt / tau
ismooth = ismooth + k * (iraw - ismooth)
```

**Charge update** (dt in seconds, converts to hours):

```
q = q - (dt * ismooth) / 3600.0
```

**State of charge** (requires `<fix_issue_225>true</fix_issue_225>`):

```
soc = q / c
```

> **Note on `fix_issue_225`:** Without this flag the SoC is accumulated from a rolling window of `ismooth` values, which causes the battery to drain approximately 100× faster than real time. The corrected formula (`soc = q / c`) is recommended for all new models.

Sources: [src/systems/battery_plugin/LinearBatteryPlugin.cc:658-746]()

---

## Update Loop

**Simulation step sequence:**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant LBP as "LinearBatteryPlugin"
    participant ECM as "EntityComponentManager"
    participant BAT as "gz::common::Battery"
    participant PUB as "gz-transport publisher"

    SR->>LBP: "PreUpdate(info, ecm)"
    LBP->>ECM: "Each<BatteryPowerLoad> — sum power loads"
    LBP->>BAT: "SetPowerLoad(consumerId, total)"
    LBP->>ECM: "ChildrenByComponents<Joint> — check cmd velocity/force"
    Note over LBP: "Sets startDraining if\njoint commands are non-zero"

    SR->>LBP: "Update(info, ecm)"
    Note over LBP: "Skip if paused or\nnot draining/charging"
    LBP->>BAT: "Update() → triggers OnUpdateVoltage()"
    BAT-->>LBP: "returns new voltage"
    LBP->>ECM: "Component<BatterySoC>->Data() = soc"

    SR->>LBP: "PostUpdate(info, ecm)"
    LBP->>PUB: "Publish(BatteryState msg)"
```

### PreUpdate

[src/systems/battery_plugin/LinearBatteryPlugin.cc:484-551]()

1. Iterates over all `components::BatteryPowerLoad` entities; those whose `batteryId` matches `dataPtr->batteryEntity` are summed into `total_power_load`.
2. Adds `initialPowerLoad` (set by the plugin's own `<power_load>` parameter) to the total.
3. Calls `battery->SetPowerLoad(consumerId, total_power_load)`.
4. If `startDraining` is still false, scans all child joints for non-zero `JointVelocityCmd` or `JointForceCmd` and sets `startDraining = true` if any are found.

### Update

[src/systems/battery_plugin/LinearBatteryPlugin.cc:554-615]()

- Skips if `paused`, or if neither `startDraining` nor `startCharging` is set.
- Validates that `tau >= dt`.
- Calls `battery->Update()`, which calls back into `OnUpdateVoltage()`.
- Writes the updated `soc` to the `BatterySoC` component.

### PostUpdate

[src/systems/battery_plugin/LinearBatteryPlugin.cc:617-655]()

- Publishes a `gz::msgs::BatteryState` message with voltage, current, charge, capacity, percentage, and power supply status.
- Status values: `CHARGING`, `DISCHARGING`, `FULL` (soc > 0.9), `NOT_CHARGING`.

Sources: [src/systems/battery_plugin/LinearBatteryPlugin.cc:484-655]()

---

## SDF Parameters

The plugin is attached at the model level with filename `gz-sim-linearbatteryplugin-system`.

### Required Parameters

| Parameter | Type | Description |
|---|---|---|
| `<battery_name>` | string | Unique name for the battery |
| `<voltage>` | double | Initial battery voltage (V) |
| `<power_load>` | double | Baseline power draw from this plugin consumer (W) |
| `<capacity>` | double | Total charge capacity (Ah) |

### Voltage Model Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `<open_circuit_voltage_constant_coef>` | double | 0.0 | `e0`: voltage at full charge (V) |
| `<open_circuit_voltage_linear_coef>` | double | 0.0 | `e1`: voltage drop at zero charge (V) |
| `<initial_charge>` | double | `capacity` | Starting charge (Ah); clamped to `[0, capacity]` |
| `<resistance>` | double | 0.0 | Internal resistance (Ohm) |
| `<smooth_current_tau>` | double | 1.0 | Low-pass filter time constant (s); must be `>= dt` |

### Drain Control Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `<start_draining>` | bool | false | Begin draining immediately at simulation start |
| `<power_draining_topic>` | string | — | Topic that starts draining on any message; may appear multiple times |
| `<stop_power_draining_topic>` | string | — | Topic that stops draining on any message; may appear multiple times |

### Charging Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `<enable_recharge>` | bool | false | Allow recharging |
| `<charging_time>` | double | — | Hours for full charge (required if `enable_recharge` is true) |
| `<recharge_by_topic>` | bool | false | Subscribe to recharge topics in addition to services |

### Compatibility

| Parameter | Type | Default | Description |
|---|---|---|---|
| `<fix_issue_225>` | bool | false | Use corrected SoC formula; recommended for all new worlds |
| `<invert_current_sign>` | bool | false | Negate the published current value |

Sources: [src/systems/battery_plugin/LinearBatteryPlugin.cc:213-436](), [src/systems/battery_plugin/LinearBatteryPlugin.hh:43-72](), [tutorials/battery.md:46-107]()

---

## Transport Interface

**Topics and services diagram:**

```mermaid
graph LR
    subgraph "LinearBatteryPlugin"
        CB1["OnEnableRecharge()"]
        CB2["OnDisableRecharge()"]
        CB3["OnBatteryDrainingMsg()"]
        CB4["OnBatteryStopDrainingMsg()"]
        PUB["statePub\n(Node::Publisher)"]
    end

    S1["/model/NAME/battery/BAT/recharge/start\n(service, gz.msgs.Boolean)"] -->|"advertised service"| CB1
    S2["/model/NAME/battery/BAT/recharge/stop\n(service, gz.msgs.Boolean)"] -->|"advertised service"| CB2
    T1["/model/NAME/battery/BAT/recharge/start\n(topic, if recharge_by_topic)"] -->|"subscribe"| CB1
    T2["/model/NAME/battery/BAT/recharge/stop\n(topic, if recharge_by_topic)"] -->|"subscribe"| CB2
    T3["<power_draining_topic>\n(raw, any msg type)"] -->|"SubscribeRaw"| CB3
    T4["<stop_power_draining_topic>\n(raw, any msg type)"] -->|"SubscribeRaw"| CB4
    PUB -->|"50 Hz, gz.msgs.BatteryState"| OUT["/model/NAME/battery/BAT/state"]
```

| Direction | Topic / Service | Message Type | Notes |
|---|---|---|---|
| Published | `/model/<model>/battery/<bat>/state` | `gz::msgs::BatteryState` | 50 msgs/sec |
| Service (advertised) | `/model/<model>/battery/<bat>/recharge/start` | `gz::msgs::Boolean` | Enables `startCharging` |
| Service (advertised) | `/model/<model>/battery/<bat>/recharge/stop` | `gz::msgs::Boolean` | Disables `startCharging` |
| Subscribed (optional) | Same recharge topics as above | `gz::msgs::Boolean` | Only if `<recharge_by_topic>true` |
| Subscribed (optional) | `<power_draining_topic>` value(s) | Any | Sets `startDraining = true` |
| Subscribed (optional) | `<stop_power_draining_topic>` value(s) | Any | Sets `startDraining = false` |

Sources: [src/systems/battery_plugin/LinearBatteryPlugin.cc:308-435](), [tutorials/battery.md:125-132]()

---

## BatteryPowerLoad Consumer Interface

External system plugins can register as battery consumers by creating an ECM entity with a `components::BatteryPowerLoad` component. The `LinearBatteryPlugin` scans for these each `PreUpdate` step.

**Steps to register a consumer (e.g., Thruster system pattern):**

1. **Configure step** — read `<power_load>` and `<battery_name>` from SDF. [tutorials/battery.md:186-198]()
2. **First PreUpdate step** — locate the battery entity using `ecm.Each<components::BatterySoC, components::Name>`, matching by name. [tutorials/battery.md:214-232]()
3. **Create consumer entity:** [tutorials/battery.md:234-248]()

```cpp
consumerEntity = ecm.CreateEntity();
ecm.CreateComponent(consumerEntity,
    components::BatteryPowerLoad({batteryEntity, powerLoad_watts}));
ecm.SetParentEntity(consumerEntity, batteryEntity);
```

4. **Modify or remove** — update `batteryPowerLoad` in the component, set it to 0.0, or delete the entity to stop consuming.

The `LinearBatteryPlugin` accumulates all matching `BatteryPowerLoad` values:

[src/systems/battery_plugin/LinearBatteryPlugin.cc:494-510]()

> Battery lookup by name is the conventional approach. Developers must ensure battery names are unique within the system to avoid ambiguous matches. [tutorials/battery.md:177-179]()

**Consumer lifecycle:**

```mermaid
sequenceDiagram
    participant ES as "External System\n(e.g., Thruster)"
    participant ECM as "EntityComponentManager"
    participant LBP as "LinearBatteryPlugin::PreUpdate"

    ES->>ECM: "Configure: read power_load + battery_name"
    Note over ES: "first PreUpdate call"
    ES->>ECM: "Each<BatterySoC, Name> — find batteryEntity"
    ES->>ECM: "CreateEntity() → consumerEntity"
    ES->>ECM: "CreateComponent(consumerEntity,\nBatteryPowerLoad{batteryEntity, watts})"
    ES->>ECM: "SetParentEntity(consumerEntity, batteryEntity)"

    loop "every simulation step"
        LBP->>ECM: "Each<BatteryPowerLoad> — sum loads\nfor this battery"
        LBP->>ECM: "battery->SetPowerLoad(consumerId, total)"
    end

    Note over ES: "to change load"
    ES->>ECM: "Component<BatteryPowerLoad>->Data().batteryPowerLoad = newValue"
```

Sources: [tutorials/battery.md:161-293](), [test/integration/battery_plugin.cc:234-248]()

---

## Charging Model

Charging is active when `startCharging == true` and `soc < 0.9`. The charging current added is:

```
iCharge = c / tCharge     (Ah / h = A)
```

This is subtracted from `iraw` (negative current = charge flowing in):

```
iraw -= iCharge
```

Charging stops automatically when `soc >= 0.9`. The plugin does not re-enable charging automatically; the external system must send another recharge/start message. [src/systems/battery_plugin/LinearBatteryPlugin.cc:684-692]()

Approximate battery runtime (with `fix_issue_225`, no charging):

```
runtime (hours) = capacity * voltage / power_load
```

Sources: [src/systems/battery_plugin/LinearBatteryPlugin.cc:684-692](), [tutorials/battery.md:116-119](), [tutorials/battery.md:80-90]()

---

## Minimal SDF Example

The following is a minimal configuration for a model-level battery with a fixed power load:

```xml
<plugin filename="gz-sim-linearbatteryplugin-system"
        name="gz::sim::systems::LinearBatteryPlugin">
  <battery_name>main_battery</battery_name>
  <voltage>12.6</voltage>
  <open_circuit_voltage_constant_coef>12.694</open_circuit_voltage_constant_coef>
  <open_circuit_voltage_linear_coef>-3.1424</open_circuit_voltage_linear_coef>
  <initial_charge>1.2</initial_charge>
  <capacity>1.2</capacity>
  <resistance>0.062</resistance>
  <smooth_current_tau>1.95</smooth_current_tau>
  <power_load>10.0</power_load>
  <start_draining>true</start_draining>
  <fix_issue_225>true</fix_issue_225>
</plugin>
```

A rechargeable variant with topic-based control:

```xml
<plugin filename="gz-sim-linearbatteryplugin-system"
        name="gz::sim::systems::LinearBatteryPlugin">
  <battery_name>linear_battery</battery_name>
  <voltage>4.2</voltage>
  <open_circuit_voltage_constant_coef>4.2</open_circuit_voltage_constant_coef>
  <open_circuit_voltage_linear_coef>-2.0</open_circuit_voltage_linear_coef>
  <initial_charge>2.5</initial_charge>
  <capacity>2.5</capacity>
  <resistance>0.07</resistance>
  <smooth_current_tau>2.0</smooth_current_tau>
  <enable_recharge>true</enable_recharge>
  <charging_time>3.0</charging_time>
  <recharge_by_topic>true</recharge_by_topic>
  <power_load>2.1</power_load>
  <fix_issue_225>true</fix_issue_225>
</plugin>
```

Sources: [examples/worlds/linear_battery_demo.sdf:273-293](), [test/worlds/battery.sdf:45-58]()

---

## Demo World

A ready-made demo world is available at [examples/worlds/linear_battery_demo.sdf](). It contains two vehicles: one with a rechargeable battery (`vehicle_green`) and one without recharging (`vehicle_blue`). Run it with:

```
gz sim -v 4 linear_battery_demo.sdf -z 1000000
```

Listen to battery state:

```
gz topic -e -t /model/vehicle_blue/battery/linear_battery/state
```

Trigger recharge via service:

```
gz service -s /model/vehicle_blue/battery/linear_battery/recharge/start \
  --reqtype gz.msgs.Boolean --reptype gz.msgs.Empty \
  --req 'data:true' --timeout 1000
```

Sources: [examples/worlds/linear_battery_demo.sdf:1-36]()

---

## Known Limitations

- One battery per model is the current design constraint. The plugin attaches to the model entity directly and creates a single battery entity as a child. [src/systems/battery_plugin/LinearBatteryPlugin.cc:222-298]()
- Power consumption is not automatically modulated by mechanical load (e.g., torque against gravity). The developer must compute and supply the correct wattage through the `BatteryPowerLoad` mechanism. [tutorials/battery.md:167-173]()
- Without `<fix_issue_225>true</fix_issue_225>`, the SoC is computed from a rolling window that causes approximately 100× faster drain. Legacy worlds that omit this flag will see incorrect drain rates. [tutorials/battery.md:86-90]()
- `smooth_current_tau` must be `>= dt`. The plugin clamps it to `dt` and logs an error if the configured value is smaller. [src/systems/battery_plugin/LinearBatteryPlugin.cc:595-603]()

Sources: [tutorials/battery.md:84-90](), [tutorials/battery.md:296-298](), [src/systems/battery_plugin/LinearBatteryPlugin.cc:595-603]()

---

# Page: Differential Drive

# Differential Drive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/diff_drive_skid.sdf](examples/worlds/diff_drive_skid.sdf)
- [examples/worlds/track_drive.sdf](examples/worlds/track_drive.sdf)
- [src/systems/diff_drive/CMakeLists.txt](src/systems/diff_drive/CMakeLists.txt)
- [src/systems/diff_drive/DiffDrive.cc](src/systems/diff_drive/DiffDrive.cc)
- [src/systems/diff_drive/DiffDrive.hh](src/systems/diff_drive/DiffDrive.hh)
- [src/systems/odometry_publisher/OdometryPublisher.cc](src/systems/odometry_publisher/OdometryPublisher.cc)
- [src/systems/odometry_publisher/OdometryPublisher.hh](src/systems/odometry_publisher/OdometryPublisher.hh)
- [test/integration/diff_drive_system.cc](test/integration/diff_drive_system.cc)
- [test/integration/follow_actor_system.cc](test/integration/follow_actor_system.cc)
- [test/integration/fuel_cached_server.cc](test/integration/fuel_cached_server.cc)
- [test/integration/halt_motion.cc](test/integration/halt_motion.cc)
- [test/integration/joint_trajectory_controller_system.cc](test/integration/joint_trajectory_controller_system.cc)
- [test/integration/multiple_servers.cc](test/integration/multiple_servers.cc)
- [test/integration/odometry_publisher.cc](test/integration/odometry_publisher.cc)
- [test/integration/optical_tactile_plugin.cc](test/integration/optical_tactile_plugin.cc)
- [test/regression/3830_odometry_angular_velocity_continuity.cc](test/regression/3830_odometry_angular_velocity_continuity.cc)
- [test/worlds/diff_drive.sdf](test/worlds/diff_drive.sdf)
- [test/worlds/diff_drive_custom_tf_topic.sdf](test/worlds/diff_drive_custom_tf_topic.sdf)
- [test/worlds/diff_drive_custom_topics.sdf](test/worlds/diff_drive_custom_topics.sdf)
- [test/worlds/diff_drive_skid.sdf](test/worlds/diff_drive_skid.sdf)
- [test/worlds/follow_actor.sdf](test/worlds/follow_actor.sdf)
- [test/worlds/imu_no_orientation.sdf](test/worlds/imu_no_orientation.sdf)
- [test/worlds/magnetometer.sdf](test/worlds/magnetometer.sdf)
- [test/worlds/odometry_offset.sdf](test/worlds/odometry_offset.sdf)
- [test/worlds/odometry_publisher_3d_singularity.sdf](test/worlds/odometry_publisher_3d_singularity.sdf)

</details>



The `DiffDrive` system plugin implements a velocity-controlled differential drive kinematic controller for wheeled robots. It accepts `gz.msgs.Twist` commands, converts them to individual wheel joint velocity commands, and publishes odometry estimates over `gz-transport`. This page documents the internal mechanics, SDF configuration, transport interface, and the update loop phases.

For background on how system plugins are structured and loaded, see [System Plugins](#7) and [Creating System Plugins](#7.7). For the broader simulation update loop that drives `PreUpdate` and `PostUpdate`, see [Simulation Loop and Systems](#3.3).

---

## Plugin Identity

| Attribute | Value |
|---|---|
| Shared library filename | `gz-sim-diff-drive-system` |
| C++ class | `gz::sim::systems::DiffDrive` |
| Plugin alias | `gz::sim::systems::DiffDrive` |
| Header | `src/systems/diff_drive/DiffDrive.hh` |
| Source | `src/systems/diff_drive/DiffDrive.cc` |
| System interfaces | `ISystemConfigure`, `ISystemPreUpdate`, `ISystemPostUpdate` |

The plugin is registered via `GZ_ADD_PLUGIN` in [src/systems/diff_drive/DiffDrive.cc:659-665]().

**Minimal SDF attachment:**

```xml
<plugin
  filename="gz-sim-diff-drive-system"
  name="gz::sim::systems::DiffDrive">
  <left_joint>left_wheel_joint</left_joint>
  <right_joint>right_wheel_joint</right_joint>
  <wheel_separation>1.25</wheel_separation>
  <wheel_radius>0.3</wheel_radius>
</plugin>
```

The plugin must be attached to a model entity. It will error and abort if attached to any other entity type [src/systems/diff_drive/DiffDrive.cc:183-188]().

---

## System Architecture

**Diagram: DiffDrive class structure and ECS interaction**

```mermaid
graph TD
    subgraph "gz::sim::systems"
        DD["DiffDrive\n(ISystemConfigure,\nISystemPreUpdate,\nISystemPostUpdate)"]
        DDP["DiffDrivePrivate"]
        DD -->|"dataPtr"| DDP
    end

    subgraph "DiffDrivePrivate members"
        SL1["limiterLin\n(gz::math::SpeedLimiter)"]
        SL2["limiterAng\n(gz::math::SpeedLimiter)"]
        ODO["odom\n(gz::math::DiffDriveOdometry)"]
        PUB1["odomPub\n(transport::Node::Publisher)"]
        PUB2["tfPub\n(transport::Node::Publisher)"]
        NODE["node\n(transport::Node)"]
        DDP --> SL1
        DDP --> SL2
        DDP --> ODO
        DDP --> PUB1
        DDP --> PUB2
        DDP --> NODE
    end

    subgraph "ECM components written"
        JVC["components::JointVelocityCmd"]
        JP["components::JointPosition"]
    end

    subgraph "ECM components read"
        JP2["components::JointPosition"]
        CL["components::CanonicalLink"]
    end

    DD -->|"PreUpdate: writes"| JVC
    DD -->|"PreUpdate: creates"| JP
    DD -->|"PostUpdate: reads"| JP2
    DD -->|"Configure: reads"| CL
```

Sources: [src/systems/diff_drive/DiffDrive.hh:132-162](), [src/systems/diff_drive/DiffDrive.cc:63-161]()

---

## SDF Parameters

### Required Parameters

| Element | Type | Description |
|---|---|---|
| `<left_joint>` | `string` | Name of a joint controlling a left-side wheel. Repeatable; at least one required. |
| `<right_joint>` | `string` | Name of a joint controlling a right-side wheel. Repeatable; at least one required. |

Multiple `<left_joint>` and `<right_joint>` elements may appear to support skid-steer configurations with more than one driven wheel per side [src/systems/diff_drive/DiffDrive.cc:191-202]().

### Geometry Parameters

| Element | Type | Default | Description |
|---|---|---|---|
| `<wheel_separation>` | `double` | `1.0` | Center-to-center lateral distance between wheels, in meters. |
| `<wheel_radius>` | `double` | `0.2` | Radius of all wheels, in meters. |

Both values are used for both kinematic conversion and odometry. They are set on the `gz::math::DiffDriveOdometry` instance via `SetWheelParams` at [src/systems/diff_drive/DiffDrive.cc:332-333]().

### Topic Parameters

| Element | Type | Default | Description |
|---|---|---|---|
| `<topic>` | `string` | `/model/{name}/cmd_vel` | Topic for `gz.msgs.Twist` velocity commands. |
| `<odom_topic>` | `string` | `/model/{name}/odometry` | Topic for `gz.msgs.Odometry` messages. |
| `<tf_topic>` | `string` | `/model/{name}/tf` | Topic for `gz.msgs.Pose_V` transform messages. |
| `<frame_id>` | `string` | `{name}/odom` | `frame_id` header field in messages. |
| `<child_frame_id>` | `string` | `{name}/{canonical_link}` | `child_frame_id` header field in messages. |
| `<odom_publish_frequency>` | `double` | `50` | Frequency in Hz for odometry publication. |

Topic selection logic uses `validTopic()` so that the `<topic>` element takes priority over the model-name default [src/systems/diff_drive/DiffDrive.cc:336-345]().

### Speed Limiter Parameters

The system instantiates two `gz::math::SpeedLimiter` objects: one for linear velocity (`limiterLin`) and one for angular velocity (`limiterAng`).

**Shorthand parameters** (apply to both linear and angular):
`<min_velocity>`, `<max_velocity>`, `<min_acceleration>`, `<max_acceleration>`, `<min_jerk>`, `<max_jerk>`.

**Axis-specific parameters** (override shorthand):
`<min_linear_velocity>`, `<max_linear_velocity>`, `<min_angular_velocity>`, `<max_angular_velocity>`, etc.

Parsing is performed in `DiffDrive::Configure` [src/systems/diff_drive/DiffDrive.cc:214-321]().

---

## Transport Interface

**Diagram: Transport topics and message types**

```mermaid
graph LR
    subgraph "External Publishers"
        CMD["cmd_vel publisher\n(gz.msgs.Twist)"]
        ENA["enable publisher\n(gz.msgs.Boolean)"]
    end

    subgraph "DiffDrivePrivate"
        ONCMD["OnCmdVel()\ncallback"]
        ONENA["OnEnable()\ncallback"]
        OPUB["odomPub\n(msgs::Odometry)"]
        TFPUB["tfPub\n(msgs::Pose_V)"]
    end

    subgraph "Subscribers"
        ODOM_SUB["odometry subscriber"]
        TF_SUB["tf subscriber"]
    end

    CMD -->|"topic: /model/{name}/cmd_vel"| ONCMD
    ENA -->|"topic: /model/{name}/enable"| ONENA
    OPUB -->|"topic: /model/{name}/odometry"| ODOM_SUB
    TFPUB -->|"topic: /model/{name}/tf"| TF_SUB
```

Sources: [src/systems/diff_drive/DiffDrive.cc:336-377](), [src/systems/diff_drive/DiffDrive.cc:636-657]()

---

## Update Loop

**Diagram: Per-step execution flow**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant DD as "DiffDrive::PreUpdate"
    participant DDP as "DiffDrivePrivate::PostUpdate"
    participant ECM as "EntityComponentManager"
    participant PH as "Physics System"

    SR->>DD: "PreUpdate(info, ecm)"
    DD->>ECM: "JointByName() — resolve left/right joints"
    DD->>ECM: "SetComponentData<JointVelocityCmd>(leftJoints, leftJointSpeed)"
    DD->>ECM: "SetComponentData<JointVelocityCmd>(rightJoints, rightJointSpeed)"
    DD->>ECM: "CreateComponent<JointPosition>() if not present"

    SR->>PH: "Update() — step physics, fill JointPosition"

    SR->>DDP: "PostUpdate(info, const ecm)"
    DDP->>DDP: "UpdateVelocity() — run SpeedLimiter, compute wheel speeds"
    DDP->>ECM: "Read JointPosition for left/right first joint"
    DDP->>DDP: "UpdateOdometry() — DiffDriveOdometry::Update()"
    DDP->>DDP: "Publish msgs::Odometry and msgs::Pose_V (throttled)"
```

Sources: [src/systems/diff_drive/DiffDrive.cc:390-507]()

### PreUpdate Phase
- **Joint resolution**: On the first step, calls `model.JointByName(_ecm, name)` for each named joint [src/systems/diff_drive/DiffDrive.cc:401-446]().
- **Velocity command**: Writes `leftJointSpeed` and `rightJointSpeed` into `components::JointVelocityCmd` for every joint entity [src/systems/diff_drive/DiffDrive.cc:455-475]().

### PostUpdate Phase
1. **`UpdateVelocity`**: reads `targetVel`, passes values to `limiterLin->Limit()` and `limiterAng->Limit()`, then updates wheel speeds based on differential kinematics [src/systems/diff_drive/DiffDrive.cc:604-634]().
2. **`UpdateOdometry`**: reads `components::JointPosition`, calls `odom.Update()`, and publishes `msgs::Odometry` and `msgs::Pose_V` [src/systems/diff_drive/DiffDrive.cc:510-601]().

---

## Related Drive Systems

While `DiffDrive` is the primary system for two-wheeled and skid-steer robots, Gazebo Sim provides other specialized controllers:

### Odometry Publisher
The `OdometryPublisher` system periodically publishes 2D or 3D odometry data for any entity, using `gz::sim::components::Pose` to calculate velocity and position [src/systems/odometry_publisher/OdometryPublisher.hh:35-37](). It supports adding Gaussian noise and coordinate offsets [src/systems/odometry_publisher/OdometryPublisher.hh:68-79]().

### Mecanum Drive and Ackermann Steering
These systems provide kinematic control for omnidirectional wheels and car-like steering, respectively, using a similar `cmd_vel` and joint command pattern.

Sources: [src/systems/odometry_publisher/OdometryPublisher.cc:49-122](), [src/systems/odometry_publisher/OdometryPublisher.hh:86-117]()

---

# Page: Multicopter Systems

# Multicopter Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/log_video_recorder/README.md](examples/scripts/log_video_recorder/README.md)
- [examples/scripts/websocket_server/README.md](examples/scripts/websocket_server/README.md)
- [examples/worlds/multicopter_velocity_control.sdf](examples/worlds/multicopter_velocity_control.sdf)
- [examples/worlds/quadcopter.sdf](examples/worlds/quadcopter.sdf)
- [include/gz/sim/Conversions.hh](include/gz/sim/Conversions.hh)
- [include/gz/sim/ServerConfig.hh](include/gz/sim/ServerConfig.hh)
- [src/systems/ackermann_steering/AckermannSteering.cc](src/systems/ackermann_steering/AckermannSteering.cc)
- [src/systems/ackermann_steering/AckermannSteering.hh](src/systems/ackermann_steering/AckermannSteering.hh)
- [src/systems/ackermann_steering/CMakeLists.txt](src/systems/ackermann_steering/CMakeLists.txt)
- [src/systems/multicopter_control/CMakeLists.txt](src/systems/multicopter_control/CMakeLists.txt)
- [src/systems/multicopter_control/Common.cc](src/systems/multicopter_control/Common.cc)
- [src/systems/multicopter_control/Common.hh](src/systems/multicopter_control/Common.hh)
- [src/systems/multicopter_control/LeeVelocityController.cc](src/systems/multicopter_control/LeeVelocityController.cc)
- [src/systems/multicopter_control/LeeVelocityController.hh](src/systems/multicopter_control/LeeVelocityController.hh)
- [src/systems/multicopter_control/MulticopterVelocityControl.cc](src/systems/multicopter_control/MulticopterVelocityControl.cc)
- [src/systems/multicopter_control/MulticopterVelocityControl.hh](src/systems/multicopter_control/MulticopterVelocityControl.hh)
- [src/systems/multicopter_control/Parameters.hh](src/systems/multicopter_control/Parameters.hh)
- [src/systems/multicopter_motor_model/MulticopterMotorModel.cc](src/systems/multicopter_motor_model/MulticopterMotorModel.cc)
- [src/systems/spacecraft_thruster_model/SpacecraftThrusterModel.cc](src/systems/spacecraft_thruster_model/SpacecraftThrusterModel.cc)
- [test/integration/ackermann_steering_system.cc](test/integration/ackermann_steering_system.cc)
- [test/integration/multicopter.cc](test/integration/multicopter.cc)
- [test/worlds/ackermann_steering_only.sdf](test/worlds/ackermann_steering_only.sdf)
- [test/worlds/ackermann_steering_only_actuators.sdf](test/worlds/ackermann_steering_only_actuators.sdf)
- [test/worlds/ackermann_steering_only_custom_sub_topics.sdf](test/worlds/ackermann_steering_only_custom_sub_topics.sdf)
- [test/worlds/odometry_publisher_3d.sdf](test/worlds/odometry_publisher_3d.sdf)
- [test/worlds/quadcopter_velocity_control_nested.sdf](test/worlds/quadcopter_velocity_control_nested.sdf)
- [tutorials/hpc_clusters.md](tutorials/hpc_clusters.md)

</details>



This page documents two system plugins that together enable multirotor UAV simulation: **`MulticopterMotorModel`**, which models the physics of a single rotor, and **`MulticopterVelocityControl`**, which provides vehicle-level velocity control over all rotors. Both plugins are found under `src/systems/multicopter_motor_model/` and `src/systems/multicopter_control/` respectively.

For background on the ECS pattern used by all system plugins, see [Core Concepts](#1.2). For information on writing your own system plugins, see [Creating System Plugins](#7.7).

---

## Architecture Overview

The two systems work together in a layered fashion. `MulticopterVelocityControl` computes desired rotor speeds from a body-frame twist command and writes them into the ECM via the `components::Actuators` component. Each `MulticopterMotorModel` instance reads from that component and applies the corresponding forces and torques to the physics simulation.

**Multicopter system data flow**

```mermaid
flowchart TD
    ext_twist["External cmd_vel\n(gz.msgs.Twist)"] --> MVC
    ext_enable["External enable\n(gz.msgs.Boolean)"] --> MVC
    ext_actuators["External motor speed\n(gz.msgs.Actuators)"] --> MMM

    subgraph "MulticopterVelocityControl (one per model)"
        MVC["MulticopterVelocityControl::PreUpdate"]
        Lee["LeeVelocityController::CalculateRotorVelocities"]
        MVC --> Lee
    end

    Lee -->|"components::Actuators\n(on model entity)"| ECM_A["ECM"]

    subgraph "MulticopterMotorModel (one per rotor)"
        MMM["MulticopterMotorModel::PreUpdate"]
        UFM["MulticopterMotorModelPrivate::UpdateForcesAndMoments"]
        MMM --> UFM
    end

    ECM_A -->|"reads Actuators component\nor transport msg"| MMM

    UFM -->|"Link::AddWorldForce (thrust)"| Physics["Physics Engine"]
    UFM -->|"Link::AddWorldForce (air drag)"| Physics
    UFM -->|"components::ExternalWorldWrenchCmd (drag torque)"| Physics
    UFM -->|"components::JointVelocityCmd (filtered speed)"| Physics
```

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:492-683](), [src/systems/multicopter_control/MulticopterVelocityControl.cc:337-411]()

---

## MulticopterMotorModel

**Plugin filename:** `gz-sim-multicopter-motor-model-system`  
**Plugin name:** `gz::sim::systems::MulticopterMotorModel`  
**Source:** [src/systems/multicopter_motor_model/MulticopterMotorModel.cc]()  
**Interfaces:** `ISystemConfigure`, `ISystemPreUpdate`

One instance of this plugin is attached per rotor. It reads a commanded rotor velocity, applies a first-order filter, and computes and applies all resulting forces and torques to the link and its parent.

### Motor Physics Model

The physics computations are implemented in `MulticopterMotorModelPrivate::UpdateForcesAndMoments`. For `MotorType::kVelocity` (the only supported type), each step:

1. **Thrust** is computed from the filtered rotor speed and applied as a world-frame force on the rotor link:
   `thrust = turningDirection × sign(ω_real) × ω_real² × motorConstant` [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:586-590]()

2. **Air drag** is applied as a world-frame force opposing velocity perpendicular to the rotor axis:
   `airDrag = -|ω_real| × rotorDragCoefficient × v_perp` [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:605-618]()

3. **Drag torque** (reaction torque) is applied as a wrench on the *parent* link:
   `dragTorque = (0, 0, -turningDirection × thrust × momentConstant)` [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:625-635]()

4. **Rolling moment** is also applied to the parent link:
   `rollingMoment = -|ω_real| × rollingMomentCoefficient × v_perp` [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:637-646]()

5. The **filtered joint velocity command** is written via `components::JointVelocityCmd`. The filter uses different time constants for acceleration vs. deceleration. [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:673-682]()

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:540-682]()

### First-Order Velocity Filter

The `FirstOrderFilter<double>` class implements a discrete-time first-order lag with separate time constants for increasing and decreasing inputs. [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:68-102]()

> `x(k+1) = exp(-dt/τ) × x(k) + (1 - exp(-dt/τ)) × u(k)` [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:67-67]()

The filter is created during `Configure` and updated each `PreUpdate` call.

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:68-102](), [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:673-681]()

### Actuator Command Input

Commands reach the motor model through one of two paths, with the ECM component taking precedence:

1. **`components::Actuators` on the model entity** — written by `MulticopterVelocityControl` when both systems are co-deployed. [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:497-511]()
2. **Transport subscription** — the topic `<robotNamespace>/<commandSubTopic>` carrying `gz.msgs.Actuators`. [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:522-538]()

The `actuator_number` SDF parameter selects which index of the `Actuators.velocity` array this motor reads. [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:161-161]()

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:497-538]()

### `MulticopterMotorModel` SDF Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `robotNamespace` | string | model name | Prefix for all transport topics [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:252-257]() |
| `jointName` | string | *(required)* | Name of the rotor's revolute joint [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:259-265]() |
| `linkName` | string | *(required)* | Name of the rotor link [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:272-278]() |
| `actuator_number` | int | *(required)* | Index into the `Actuators.velocity` array [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:285-290]() |
| `turningDirection` | `cw`/`ccw` | *(required)* | Clockwise or counter-clockwise rotation [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:292-302]() |
| `motorType` | `velocity`/`position`/`force` | `velocity` | Only `velocity` is implemented [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:304-320]() |
| `commandSubTopic` | string | `""` | Transport topic suffix for direct actuator commands [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:322-327]() |
| `maxRotVelocity` | double | `838.0` rad/s | Velocity command clamp [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:335-340]() |
| `motorConstant` | double | `8.54858e-06` N/(rad/s)² | Thrust coefficient [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:349-354]() |
| `momentConstant` | double | `0.016` m | Drag torque / thrust ratio [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:342-347]() |
| `rotorDragCoefficient` | double | `1.0e-4` N/(m/s)² | Lateral drag force coefficient [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:363-368]() |
| `rollingMomentCoefficient` | double | `1.0e-6` N·m/(m/s)² | Rolling moment coefficient [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:356-361]() |
| `rotorVelocitySlowdownSim` | double | `10.0` | Physics joint velocity divisor (avoids aliasing) [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:370-375]() |
| `timeConstantUp` | double | `1/80` s | Filter time constant for acceleration [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:384-389]() |
| `timeConstantDown` | double | `1/40` s | Filter time constant for deceleration [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:377-382]() |

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:245-389]()

### `MulticopterMotorModel` Update Sequence

**PreUpdate steps for a single rotor**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant MMM as "MulticopterMotorModel::PreUpdate"
    participant ECM as "EntityComponentManager"
    participant Link as "Link (rotor)"
    participant Parent as "Link (parent)"

    SR->>MMM: "PreUpdate(info, ecm)"
    MMM->>ECM: "resolve jointEntity, linkEntity, parentLinkEntity"
    MMM->>ECM: "ensure JointVelocity, WorldPose, WorldLinearVelocity components exist"
    MMM->>MMM: "UpdateForcesAndMoments(ecm)"
    MMM->>ECM: "read Actuators component (or transport msg)"
    MMM->>MMM: "compute refMotorInput from Actuators.velocity[actuatorNumber]"
    MMM->>ECM: "read JointVelocity → motorRotVel"
    MMM->>MMM: "realMotorVelocity = motorRotVel × rotorVelocitySlowdownSim"
    MMM->>MMM: "thrust = turningDirection × sign × ω² × motorConstant"
    MMM->>Link: "AddWorldForce(thrust in world frame)"
    MMM->>MMM: "airDrag = -|ω| × rotorDragCoefficient × v_perp"
    MMM->>Link: "AddWorldForce(airDrag)"
    MMM->>MMM: "dragTorque + rollingMoment → parentWorldTorque"
    MMM->>Parent: "CreateComponent / update ExternalWorldWrenchCmd"
    MMM->>MMM: "refMotorRotVel = Filter.UpdateFilter(refMotorInput, dt)"
    MMM->>ECM: "SetComponentData JointVelocityCmd"
```

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:393-481](), [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:492-683]()

---

## MulticopterVelocityControl

**Plugin filename:** `gz-sim-multicopter-control-system`  
**Plugin name:** `gz::sim::systems::MulticopterVelocityControl`  
**Source:** [src/systems/multicopter_control/MulticopterVelocityControl.cc](), [src/systems/multicopter_control/MulticopterVelocityControl.hh]()  
**Interfaces:** `ISystemConfigure`, `ISystemPreUpdate`

One instance of this plugin is attached per model. It accepts body-frame twist commands and computes the rotor speed for every rotor using the `LeeVelocityController`. Results are written into the `components::Actuators` component on the model entity. [src/systems/multicopter_control/MulticopterVelocityControl.hh:44-53]()

### Internal Class Structure

```mermaid
classDiagram
    class MulticopterVelocityControl {
        +Configure(entity, sdf, ecm, eventMgr)
        +PreUpdate(info, ecm)
        -OnTwist(msg Twist)
        -OnEnable(msg Boolean)
        -PublishRotorVelocities(ecm, vels)
        -VehicleInertial(ecm, entity) Inertiald
        -velocityController LeeVelocityController
        -noiseParameters NoiseParameters
        -rotorVelocities VectorXd
        -cmdVelMsg optional~Twist~
        -controllerActive atomic~bool~
    }

    class LeeVelocityController {
        +MakeController(controllerParams, vehicleParams) unique_ptr
        +CalculateRotorVelocities(frameData, cmdVel, rotorVelocities)
        -ComputeDesiredAcceleration(frameData, cmdVel) Vector3d
        -ComputeDesiredAngularAcc(frameData, cmdVel, acceleration) Vector3d
        -InitializeParameters() bool
        -normalizedAttitudeGain Vector3d
        -normalizedAngularRateGain Vector3d
        -angularAccToRotorVelocities MatrixXd
    }

    class LeeVelocityControllerParameters {
        +velocityGain Vector3d
        +attitudeGain Vector3d
        +angularRateGain Vector3d
        +maxLinearAcceleration Vector3d
    }

    class VehicleParameters {
        +mass double
        +inertia Matrix3d
        +gravity Vector3d
        +rotorConfiguration RotorConfiguration
    }

    class NoiseParameters {
        +linearVelocityMean Vector3d
        +linearVelocityStdDev Vector3d
        +angularVelocityMean Vector3d
        +angularVelocityStdDev Vector3d
    }

    class Rotor {
        +angle double
        +armLength double
        +forceConstant double
        +momentConstant double
        +direction int
    }

    MulticopterVelocityControl --> LeeVelocityController : "owns"
    MulticopterVelocityControl --> NoiseParameters : "holds"
    LeeVelocityController --> LeeVelocityControllerParameters : "uses"
    LeeVelocityController --> VehicleParameters : "uses"
    VehicleParameters --> Rotor : "RotorConfiguration = vector of"
```

Sources: [src/systems/multicopter_control/MulticopterVelocityControl.hh](), [src/systems/multicopter_control/LeeVelocityController.hh](), [src/systems/multicopter_control/Parameters.hh]()

### LeeVelocityController

`LeeVelocityController` is based on the Lee position controller from ETH Zurich's RotorS simulator. It computes rotor velocities using geometric methods on SE(3). [src/systems/multicopter_control/MulticopterVelocityControl.hh:55-56]()

**Initialization (`InitializeParameters`):**

1. Calls `calculateAllocationMatrix()` to build a 4×N allocation matrix mapping rotor speeds to `[roll_torque, pitch_torque, yaw_torque, thrust]`. [src/systems/multicopter_control/Common.cc:170-208]()
2. Normalizes attitude and angular rate gains by the inverse of the inertia matrix. [src/systems/multicopter_control/LeeVelocityController.cc:113-130]()
3. Computes `angularAccToRotorVelocities` as the pseudo-inverse of the allocation matrix multiplied by the inertia matrix. [src/systems/multicopter_control/LeeVelocityController.cc:133-146]()

**Each control step (`CalculateRotorVelocities`):**

1. `ComputeDesiredAcceleration` — proportional control on linear velocity error, clamped to `maxLinearAcceleration`, plus gravity compensation. [src/systems/multicopter_control/LeeVelocityController.cc:184-222]()
2. `ComputeDesiredAngularAcc` — geometric attitude error plus yaw rate tracking, normalized by inertia. [src/systems/multicopter_control/LeeVelocityController.cc:225-284]()
3. Combine angular acceleration and thrust into a 4-vector, multiply by `angularAccToRotorVelocities`, clamp negatives to zero, then take element-wise square root to get rotor speeds. [src/systems/multicopter_control/LeeVelocityController.cc:150-181]()

Sources: [src/systems/multicopter_control/LeeVelocityController.cc]()

### Rotor Geometry Auto-Detection

During `Configure`, `loadRotorConfiguration()` automatically computes the `armLength` and `angle` for each rotor by reading joint and link poses from the ECM. It projects the joint position relative to the COM link onto the XY plane. [src/systems/multicopter_control/Common.cc:47-166]()

Sources: [src/systems/multicopter_control/Common.cc:47-166]()

### Noise Simulation

`getFrameData()` reads ground truth linear and angular velocity from the ECM, then optionally adds per-axis Gaussian noise using `gz::math::Rand::DblNormal` if standard deviations are non-zero. [src/systems/multicopter_control/Common.cc:234-287]()

Sources: [src/systems/multicopter_control/Common.cc:234-287]()

### Transport Interface

| Topic | Direction | Message Type | Default Name |
|---|---|---|---|
| `<robotNamespace>/<commandSubTopic>` | Subscribe | `gz.msgs.Twist` | `<ns>/cmd_vel` [src/systems/multicopter_control/MulticopterVelocityControl.hh:77-78]() |
| `<robotNamespace>/<enableSubTopic>` | Subscribe | `gz.msgs.Boolean` | `<ns>/enable` [src/systems/multicopter_control/MulticopterVelocityControl.hh:80-84]() |

Sources: [src/systems/multicopter_control/MulticopterVelocityControl.cc:286-297](), [src/systems/multicopter_control/MulticopterVelocityControl.cc:362-376]()

### `MulticopterVelocityControl` SDF Parameters

| Parameter | Type | Required | Description |
|---|---|---|---|
| `robotNamespace` | string | Yes | Topic prefix [src/systems/multicopter_control/MulticopterVelocityControl.hh:74-75]() |
| `comLinkName` | string | Yes | Base link for pose/velocity measurement [src/systems/multicopter_control/MulticopterVelocityControl.hh:86-90]() |
| `velocityGain` | Vector3 | Yes | Proportional gain on linear velocity error [src/systems/multicopter_control/MulticopterVelocityControl.hh:92-92]() |
| `attitudeGain` | Vector3 | Yes | Proportional gain on attitude error [src/systems/multicopter_control/MulticopterVelocityControl.hh:93-97]() |
| `angularRateGain` | Vector3 | Yes | Proportional gain on angular rate error [src/systems/multicopter_control/MulticopterVelocityControl.hh:99-105]() |
| `rotorConfiguration` | element | Yes | List of `<rotor>` elements containing `jointName`, `forceConstant`, `momentConstant`, and `direction` [src/systems/multicopter_control/MulticopterVelocityControl.hh:132-148]() |
| `linearVelocityNoiseStdDev`| Vector3 | No | Standard deviation for linear velocity noise [src/systems/multicopter_control/MulticopterVelocityControl.hh:119-122]() |
| `angularVelocityNoiseStdDev`| Vector3 | No | Standard deviation for angular velocity noise [src/systems/multicopter_control/MulticopterVelocityControl.hh:127-130]() |

Sources: [src/systems/multicopter_control/MulticopterVelocityControl.cc:54-306](), [src/systems/multicopter_control/MulticopterVelocityControl.hh:74-151]()

---

## Interaction Between the Two Systems

When both plugins are present, `MulticopterVelocityControl` creates a `components::Actuators` component on the model entity. `MulticopterMotorModel` checks for this component first; if present, it uses it exclusively. [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:497-511]()

**Priority resolution in `UpdateForcesAndMoments`:**

```mermaid
flowchart TD
    A["UpdateForcesAndMoments called"] --> B{"Actuators component\non model entity?"}
    B -- "Yes" --> C["Use component data\n(written by MulticopterVelocityControl)"]
    B -- "No" --> D{"recvdActuatorsMsg\nhas value?"}
    D -- "Yes" --> E["Use transport message\n(direct motor speed command)"]
    D -- "No" --> F["Keep previous refMotorInput"]
    C --> G["Compute thrust, drag, torques"]
    E --> G
    F --> G
```

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:497-538](), [src/systems/multicopter_control/MulticopterVelocityControl.cc:429-463]()

---

## Example: Quadcopter with Direct Motor Speed Control

The simplest configuration uses only `MulticopterMotorModel` per rotor. Users can send raw rotor speed commands directly via transport. [examples/worlds/quadcopter.sdf:7-13]()

```bash
gz topic -t /X3/gazebo/command/motor_speed --msgtype gz.msgs.Actuators \
  -p 'velocity:[700, 700, 700, 700]'
```

Sources: [examples/worlds/quadcopter.sdf]()

---

## Key ECM Components Used

| Component | Entity | Read by | Written by |
|---|---|---|---|
| `components::Actuators` | Model | `MulticopterMotorModel` | `MulticopterVelocityControl` [src/systems/multicopter_control/MulticopterVelocityControl.cc:35-35]() |
| `components::JointVelocity` | Joint | `MulticopterMotorModel` | Physics system [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:47-47]() |
| `components::JointVelocityCmd` | Joint | Physics system | `MulticopterMotorModel` [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:48-48]() |
| `components::ExternalWorldWrenchCmd` | Parent link | Physics system | `MulticopterMotorModel` [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:45-45]() |
| `components::LinearVelocity` | Link | `MulticopterVelocityControl` | Physics system [src/systems/multicopter_control/MulticopterVelocityControl.cc:33-33]() |
| `components::AngularVelocity` | Link | `MulticopterVelocityControl` | Physics system [src/systems/multicopter_control/Common.cc:34-34]() |

Sources: [src/systems/multicopter_motor_model/MulticopterMotorModel.cc:44-55](), [src/systems/multicopter_control/MulticopterVelocityControl.cc:35-44](), [src/systems/multicopter_control/Common.cc:26-34]()

---

# Page: Pose Publisher

# Pose Publisher

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/systems/logical_audio_sensor_plugin/LogicalAudioSensorPlugin.cc](src/systems/logical_audio_sensor_plugin/LogicalAudioSensorPlugin.cc)
- [src/systems/pose_publisher/PosePublisher.cc](src/systems/pose_publisher/PosePublisher.cc)
- [src/systems/pose_publisher/PosePublisher.hh](src/systems/pose_publisher/PosePublisher.hh)
- [test/integration/pose_publisher_system.cc](test/integration/pose_publisher_system.cc)
- [test/worlds/pose_publisher.sdf](test/worlds/pose_publisher.sdf)

</details>



This page documents the `PosePublisher` system plugin (`gz::sim::systems::PosePublisher`), which publishes the transforms of a model's child entities over `gz-transport`. It covers all SDF configuration parameters, published topics, message formats, and the static/dynamic pose separation mechanism.

For the broader scene pose broadcasting that the server does for the GUI, see [Scene Broadcasting](#5.3). For the ECM components that supply the pose data consumed here, see [Entity-Component Manager](#3.2).

---

## Overview

`PosePublisher` attaches to a **model entity** and, during each `PostUpdate` step, reads `components::Pose` from the ECM for selected child entity types and publishes them via `gz-transport`. It is the standard mechanism for external nodes (e.g., ROS bridges, loggers, controllers) to receive per-entity pose data at a configurable rate.

The plugin is implemented in two classes:

| Class | Role |
|---|---|
| `PosePublisher` | Public system interface: `ISystemConfigure`, `ISystemPostUpdate` [src/systems/pose_publisher/PosePublisher.hh:62-66]() |
| `PosePublisherPrivate` | Holds all state, publishers, caches, and helper methods [src/systems/pose_publisher/PosePublisher.cc:62-176]() |

Sources: [src/systems/pose_publisher/PosePublisher.hh:62-86](), [src/systems/pose_publisher/PosePublisher.cc:62-176]()

---

## Plugin Registration

The plugin is registered using the `GZ_ADD_PLUGIN` macro:

- Filename: `gz-sim-pose-publisher-system`
- Alias: `gz::sim::systems::PosePublisher`

**SDF attachment example:**

```xml
<plugin
  filename="gz-sim-pose-publisher-system"
  name="gz::sim::systems::PosePublisher">
  <publish_link_pose>true</publish_link_pose>
  <publish_sensor_pose>true</publish_sensor_pose>
  <publish_collision_pose>false</publish_collision_pose>
  <publish_visual_pose>false</publish_visual_pose>
  <publish_nested_model_pose>false</publish_nested_model_pose>
</plugin>
```

The plugin must be placed inside a `<model>` element. If it is attached to a non-model entity, `Configure` logs an error and returns early [src/systems/pose_publisher/PosePublisher.cc:192-197]().

Sources: [src/systems/pose_publisher/PosePublisher.cc:604-610](), [src/systems/pose_publisher/PosePublisher.cc:185-198]()

---

## SDF Parameters

### Entity type selection

| Parameter | Type | Default | Description |
|---|---|---|---|
| `publish_link_pose` | `bool` | `true` | Publish link poses [src/systems/pose_publisher/PosePublisher.cc:200-201]() |
| `publish_visual_pose` | `bool` | `false` | Publish visual poses [src/systems/pose_publisher/PosePublisher.cc:202-203]() |
| `publish_collision_pose` | `bool` | `false` | Publish collision poses [src/systems/pose_publisher/PosePublisher.cc:204-205]() |
| `publish_sensor_pose` | `bool` | `false` | Publish sensor poses [src/systems/pose_publisher/PosePublisher.cc:206-207]() |
| `publish_nested_model_pose` | `bool` | `false` | Publish poses of models nested inside the host model [src/systems/pose_publisher/PosePublisher.cc:215-216]() |
| `publish_model_pose` | `bool` | *(same as `publish_nested_model_pose`)* | Publish the pose of the host model itself. If not specified, defaults to the value of `publish_nested_model_pose` [src/systems/pose_publisher/PosePublisher.cc:208-214]() |

### Publishing rate

| Parameter | Type | Default | Description |
|---|---|---|---|
| `update_frequency` | `double` | `-1` | Publish rate in Hz for the main pose topic. A negative value publishes every simulation step [src/systems/pose_publisher/PosePublisher.cc:218-226]() |
| `static_update_frequency` | `double` | *(same as `update_frequency`)* | Publish rate in Hz for the static pose topic. Only used when `static_publisher` is `true` [src/systems/pose_publisher/PosePublisher.cc:227-235]() |

### Static/dynamic separation

| Parameter | Type | Default | Description |
|---|---|---|---|
| `static_publisher` | `bool` | `false` | When `true`, publishes static transforms to a separate `_static` topic [src/systems/pose_publisher/PosePublisher.cc:237-238]() |

### Message format and topic

| Parameter | Type | Default | Description |
|---|---|---|---|
| `use_pose_vector_msg` | `bool` | `false` | When `true`, publishes a single `gz::msgs::Pose_V` instead of multiple `gz::msgs::Pose` [src/systems/pose_publisher/PosePublisher.cc:240-241]() |
| `topic` | `string` | *(auto-generated)* | Override the default topic name [src/systems/pose_publisher/PosePublisher.cc:243-257]() |

Sources: [src/systems/pose_publisher/PosePublisher.cc:199-306](), [src/systems/pose_publisher/PosePublisher.hh:42-61]()

---

## Published Topics

### Default topic naming

When no `<topic>` element is provided, the pose topic is derived by calling `topicFromScopedName(_entity, _ecm, true)` on the model entity and appending `/pose` [src/systems/pose_publisher/PosePublisher.cc:284-288]():

```
/world/<world_name>/model/<model_name>/pose
```

The static topic, when enabled, is the pose topic with `_static` appended [src/systems/pose_publisher/PosePublisher.cc:303-305]():

```
/world/<world_name>/model/<model_name>/pose_static
```

### Topic summary

| Topic | Message Type (`use_pose_vector_msg=false`) | Message Type (`use_pose_vector_msg=true`) | Condition |
|---|---|---|---|
| `<pose_topic>` | `gz::msgs::Pose` | `gz::msgs::Pose_V` | Always published [src/systems/pose_publisher/PosePublisher.cc:357-387]() |
| `<pose_topic>_static` | `gz::msgs::Pose` | `gz::msgs::Pose_V` | Only when `static_publisher=true` [src/systems/pose_publisher/PosePublisher.cc:366-374]() |

Sources: [src/systems/pose_publisher/PosePublisher.cc:259-306](), [src/systems/pose_publisher/PosePublisher.cc:357-387]()

---

## Message Format

Each `gz::msgs::Pose` message carries:

| Field | Value |
|---|---|
| `header.stamp` | Simulation time associated with published poses [src/systems/pose_publisher/PosePublisher.cc:576]() |
| `header.data[0].key` | `"frame_id"` [src/systems/pose_publisher/PosePublisher.cc:579]() |
| `header.data[0].value[0]` | Scoped name of the **parent** entity [src/systems/pose_publisher/PosePublisher.cc:580]() |
| `header.data[1].key` | `"child_frame_id"` [src/systems/pose_publisher/PosePublisher.cc:583]() |
| `header.data[1].value[0]` | Scoped name of the **entity** [src/systems/pose_publisher/PosePublisher.cc:584]() |
| `name` | Same as `child_frame_id` [src/systems/pose_publisher/PosePublisher.cc:587]() |
| `position`, `orientation` | Transform from `frame_id` to `child_frame_id` [src/systems/pose_publisher/PosePublisher.cc:588-589]() |

The scoped name delimiter is `::` [test/integration/pose_publisher_system.cc:123]().

Sources: [src/systems/pose_publisher/PosePublisher.cc:572-596](), [test/integration/pose_publisher_system.cc:260-293]()

---

## System Architecture

### Class and data flow diagram

**PosePublisher Internal Structure**

```mermaid
graph TD
    ECM["EntityComponentManager"]
    PP["PosePublisher\n(ISystemConfigure, ISystemPostUpdate)"]
    PPD["PosePublisherPrivate"]
    INIT["InitializeEntitiesToPublish()"]
    FILL["FillPoses()"]
    PUB["PublishPoses()"]
    NODE["transport::Node"]
    POSEPUB["posePub\n(Pose or Pose_V)"]
    STATICPUB["poseStaticPub\n(Pose or Pose_V)"]

    PP --> PPD
    PPD --> INIT
    PPD --> FILL
    PPD --> PUB
    PPD --> NODE
    NODE --> POSEPUB
    NODE --> STATICPUB
    INIT -->|"reads entity graph\nand components"| ECM
    FILL -->|"reads components::Pose"| ECM
    PUB --> POSEPUB
    PUB --> STATICPUB
```

Sources: [src/systems/pose_publisher/PosePublisher.cc:62-176](), [src/systems/pose_publisher/PosePublisher.hh:62-86]()

---

## Initialization: Entity Cache

Entity selection is performed on the first `PostUpdate` call. The method `PosePublisherPrivate::InitializeEntitiesToPublish` performs a depth-first traversal of the entity tree [src/systems/pose_publisher/PosePublisher.cc:391-518]().

**Entity traversal and classification**

```mermaid
flowchart TD
    START["Push model entity onto stack"]
    POP["Pop entity from stack"]
    CHECK["Check components:\ncomponents::Link\ncomponents::Visual\ncomponents::Collision\ncomponents::Sensor\ncomponents::Model"]
    FILLPOSE{"fillPose?"}
    RECORD["Record in entitiesToPublish\nmap with frame_id and child_frame_id"]
    JOINT{"Is entity a Joint?\n(static_publisher=true)"}
    NONFIXED{"Joint type != FIXED\nand != INVALID?"}
    DYNAMIC["Add parent+child link\nto dynamicEntities set"]
    CHILDREN["Push child entities\nonto stack"]
    DONE{"Stack empty?"}
    END["Reserve poses/staticPoses\nvectors"]

    START --> POP
    POP --> CHECK
    CHECK --> FILLPOSE
    FILLPOSE -->|"yes"| RECORD
    FILLPOSE -->|"no"| JOINT
    RECORD --> JOINT
    JOINT -->|"yes"| NONFIXED
    JOINT -->|"no"| CHILDREN
    NONFIXED -->|"yes"| DYNAMIC
    NONFIXED -->|"no"| CHILDREN
    DYNAMIC --> CHILDREN
    CHILDREN --> DONE
    DONE -->|"no"| POP
    DONE -->|"yes"| END
```

The `entitiesToPublish` map stores `Entity -> (frame_id, child_frame_id)` pairs [src/systems/pose_publisher/PosePublisher.cc:143-144](). The `dynamicEntities` set stores entities whose poses change over time [src/systems/pose_publisher/PosePublisher.cc:148]().

Sources: [src/systems/pose_publisher/PosePublisher.cc:391-518]()

---

## PostUpdate Loop

Each call to `PosePublisher::PostUpdate` follows this logic:

**PostUpdate decision flow**

```mermaid
flowchart TD
    A["PostUpdate called"]
    PAUSED{"_info.paused?"}
    SKIP["return early"]
    RATE{"simTime - lastPosePubTime\n>= updatePeriod?"}
    STATIC{"static_publisher\nenabled?"}
    STATICRATE{"simTime - lastStaticPosePubTime\n>= staticUpdatePeriod?"}
    INIT{"initialized?"}
    DOINIT["InitializeEntitiesToPublish()"]
    FILLSTATIC["FillPoses(ecm, staticPoses, static=true)\nPublishPoses(staticPoses, poseStaticPub)"]
    FILLDYN["FillPoses(ecm, poses, static=false)\nPublishPoses(poses, posePub)"]
    FILLALL["FillPoses(ecm, poses, static=true)\nFillPoses(ecm, poses, static=false)\nPublishPoses(poses, posePub)"]

    A --> PAUSED
    PAUSED -->|"yes"| SKIP
    PAUSED -->|"no"| RATE
    RATE -->|"no publish needed"| SKIP
    RATE -->|"publish due"| INIT
    INIT -->|"no"| DOINIT
    DOINIT --> STATIC
    INIT -->|"yes"| STATIC
    STATIC -->|"true"| STATICRATE
    STATICRATE -->|"static due"| FILLSTATIC
    FILLSTATIC --> FILLDYN
    STATIC -->|"false"| FILLALL
```

Sources: [src/systems/pose_publisher/PosePublisher.cc:310-388]()

---

## Static vs. Dynamic Classification

When `static_publisher` is `true`, the system distinguishes between entities based on the presence of non-fixed joints:

- **Dynamic**: Links connected by non-fixed, non-invalid joints [src/systems/pose_publisher/PosePublisher.cc:462-476]().
- **Static**: All other entities in `entitiesToPublish` (e.g., base links fixed to world, sensors, visuals) [src/systems/pose_publisher/PosePublisher.cc:521-538]().

Canonical links are not added to `dynamicEntities` by default unless they are children of a joint [src/systems/pose_publisher/PosePublisher.cc:462-476]().

Sources: [src/systems/pose_publisher/PosePublisher.cc:451-477](), [src/systems/pose_publisher/PosePublisher.cc:521-538]()

---

## Performance Notes

`PosePublisherPrivate` pre-allocates vectors and messages as member variables to avoid per-step heap allocation:
- `poses` and `staticPoses` [src/systems/pose_publisher/PosePublisher.cc:153-158]()
- `poseMsg` and `arena` for `Pose_V` [src/systems/pose_publisher/PosePublisher.cc:163-168]()

The `google::protobuf::Arena` is used to allocate `Pose_V` messages efficiently, with `Reset()` called after each publish to reuse memory blocks [src/systems/pose_publisher/PosePublisher.cc:165-168]().

Sources: [src/systems/pose_publisher/PosePublisher.cc:143-176](), [src/systems/pose_publisher/PosePublisher.cc:506-517]()

---

## Behavior Notes

- The system returns early if simulation is paused [src/systems/pose_publisher/PosePublisher.cc:315-316]().
- Topic validation ensures the `<topic>` parameter is a valid transport topic [src/systems/pose_publisher/PosePublisher.cc:260-268]().
- Frame names are determined using `scopedName` utilities [src/systems/pose_publisher/PosePublisher.cc:40-55]().

Sources: [src/systems/pose_publisher/PosePublisher.cc:315-336](), [src/systems/pose_publisher/PosePublisher.cc:260-281]()

---

# Page: Additional System Plugins

# Additional System Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.clang-tidy](.clang-tidy)
- [examples/scripts/log_video_recorder/log_video_recorder.sdf](examples/scripts/log_video_recorder/log_video_recorder.sdf)
- [examples/scripts/log_video_recorder/record_one_run.bash](examples/scripts/log_video_recorder/record_one_run.bash)
- [examples/worlds/CMakeLists.txt](examples/worlds/CMakeLists.txt)
- [examples/worlds/acoustic_comms_packet_collision.sdf](examples/worlds/acoustic_comms_packet_collision.sdf)
- [examples/worlds/acoustic_comms_propagation.sdf](examples/worlds/acoustic_comms_propagation.sdf)
- [examples/worlds/contact_sensor.sdf](examples/worlds/contact_sensor.sdf)
- [examples/worlds/conveyor.sdf](examples/worlds/conveyor.sdf)
- [examples/worlds/detachable_joint.sdf](examples/worlds/detachable_joint.sdf)
- [examples/worlds/environmental_data.csv](examples/worlds/environmental_data.csv)
- [examples/worlds/environmental_sensor.sdf](examples/worlds/environmental_sensor.sdf)
- [examples/worlds/graded_buoyancy.sdf](examples/worlds/graded_buoyancy.sdf)
- [examples/worlds/grid.sdf](examples/worlds/grid.sdf)
- [examples/worlds/joint_controller.sdf](examples/worlds/joint_controller.sdf)
- [examples/worlds/kinetic_energy_monitor.sdf](examples/worlds/kinetic_energy_monitor.sdf)
- [examples/worlds/lift_drag_nested.sdf](examples/worlds/lift_drag_nested.sdf)
- [examples/worlds/model_photo_shoot.sdf](examples/worlds/model_photo_shoot.sdf)
- [examples/worlds/nested_model_joint_positions.sdf](examples/worlds/nested_model_joint_positions.sdf)
- [examples/worlds/optical_tactile_sensor_plugin.sdf](examples/worlds/optical_tactile_sensor_plugin.sdf)
- [examples/worlds/performer_detector.sdf](examples/worlds/performer_detector.sdf)
- [examples/worlds/plot_3d.sdf](examples/worlds/plot_3d.sdf)
- [examples/worlds/segmentation_camera.sdf](examples/worlds/segmentation_camera.sdf)
- [examples/worlds/shapes_bitmask.sdf](examples/worlds/shapes_bitmask.sdf)
- [examples/worlds/thermal_camera.sdf](examples/worlds/thermal_camera.sdf)
- [examples/worlds/touch_plugin.sdf](examples/worlds/touch_plugin.sdf)
- [examples/worlds/tracked_vehicle_simple.sdf](examples/worlds/tracked_vehicle_simple.sdf)
- [examples/worlds/triggered_publisher.sdf](examples/worlds/triggered_publisher.sdf)
- [examples/worlds/velocity_control.sdf](examples/worlds/velocity_control.sdf)
- [include/gz/sim/components/DetachableJoint.hh](include/gz/sim/components/DetachableJoint.hh)
- [include/gz/sim/components/Environment.hh](include/gz/sim/components/Environment.hh)
- [include/gz/sim/components/SemanticDescription.hh](include/gz/sim/components/SemanticDescription.hh)
- [include/gz/sim/components/SemanticTags.hh](include/gz/sim/components/SemanticTags.hh)
- [include/gz/sim/components/Serialization.hh](include/gz/sim/components/Serialization.hh)
- [include/gz/sim/components/WrenchMeasured.hh](include/gz/sim/components/WrenchMeasured.hh)
- [include/gz/sim/rendering/Events.hh](include/gz/sim/rendering/Events.hh)
- [include/gz/sim/rendering/RenderUtil.hh](include/gz/sim/rendering/RenderUtil.hh)
- [python/test/joint_test.sdf](python/test/joint_test.sdf)
- [python/test/sensor_TEST.py](python/test/sensor_TEST.py)
- [src/gui/AboutDialogHandler.hh](src/gui/AboutDialogHandler.hh)
- [src/gui/plugins/environment_loader/EnvironmentLoader.cc](src/gui/plugins/environment_loader/EnvironmentLoader.cc)
- [src/gui/plugins/environment_loader/EnvironmentLoader.hh](src/gui/plugins/environment_loader/EnvironmentLoader.hh)
- [src/gui/plugins/environment_loader/EnvironmentLoader.qml](src/gui/plugins/environment_loader/EnvironmentLoader.qml)
- [src/gui/plugins/environment_visualization/CMakeLists.txt](src/gui/plugins/environment_visualization/CMakeLists.txt)
- [src/gui/plugins/environment_visualization/EnvironmentVisualization.cc](src/gui/plugins/environment_visualization/EnvironmentVisualization.cc)
- [src/gui/plugins/environment_visualization/EnvironmentVisualization.hh](src/gui/plugins/environment_visualization/EnvironmentVisualization.hh)
- [src/gui/plugins/joint_position_controller/JointPositionController.cc](src/gui/plugins/joint_position_controller/JointPositionController.cc)
- [src/systems/acoustic_comms/AcousticComms.cc](src/systems/acoustic_comms/AcousticComms.cc)
- [src/systems/acoustic_comms/AcousticComms.hh](src/systems/acoustic_comms/AcousticComms.hh)
- [src/systems/air_pressure/AirPressure.cc](src/systems/air_pressure/AirPressure.cc)
- [src/systems/altimeter/Altimeter.cc](src/systems/altimeter/Altimeter.cc)
- [src/systems/altimeter/Altimeter.hh](src/systems/altimeter/Altimeter.hh)
- [src/systems/altimeter/CMakeLists.txt](src/systems/altimeter/CMakeLists.txt)
- [src/systems/apply_joint_force/ApplyJointForce.cc](src/systems/apply_joint_force/ApplyJointForce.cc)
- [src/systems/apply_joint_force/ApplyJointForce.hh](src/systems/apply_joint_force/ApplyJointForce.hh)
- [src/systems/apply_link_wrench/ApplyLinkWrench.hh](src/systems/apply_link_wrench/ApplyLinkWrench.hh)
- [src/systems/breadcrumbs/Breadcrumbs.cc](src/systems/breadcrumbs/Breadcrumbs.cc)
- [src/systems/breadcrumbs/Breadcrumbs.hh](src/systems/breadcrumbs/Breadcrumbs.hh)
- [src/systems/buoyancy/Buoyancy.cc](src/systems/buoyancy/Buoyancy.cc)
- [src/systems/buoyancy/Buoyancy.hh](src/systems/buoyancy/Buoyancy.hh)
- [src/systems/collada_world_exporter/ColladaWorldExporter.cc](src/systems/collada_world_exporter/ColladaWorldExporter.cc)
- [src/systems/contact/CMakeLists.txt](src/systems/contact/CMakeLists.txt)
- [src/systems/contact/Contact.cc](src/systems/contact/Contact.cc)
- [src/systems/contact/Contact.hh](src/systems/contact/Contact.hh)
- [src/systems/detachable_joint/CMakeLists.txt](src/systems/detachable_joint/CMakeLists.txt)
- [src/systems/detachable_joint/DetachableJoint.cc](src/systems/detachable_joint/DetachableJoint.cc)
- [src/systems/detachable_joint/DetachableJoint.hh](src/systems/detachable_joint/DetachableJoint.hh)
- [src/systems/entity_semantics/EntitySemantics.hh](src/systems/entity_semantics/EntitySemantics.hh)
- [src/systems/environment_preload/CMakeLists.txt](src/systems/environment_preload/CMakeLists.txt)
- [src/systems/environment_preload/EnvironmentPreload.cc](src/systems/environment_preload/EnvironmentPreload.cc)
- [src/systems/environment_preload/VisualizationTool.cc](src/systems/environment_preload/VisualizationTool.cc)
- [src/systems/environment_preload/VisualizationTool.hh](src/systems/environment_preload/VisualizationTool.hh)
- [src/systems/force_torque/ForceTorque.cc](src/systems/force_torque/ForceTorque.cc)
- [src/systems/force_torque/ForceTorque.hh](src/systems/force_torque/ForceTorque.hh)
- [src/systems/free_space_explorer/FreeSpaceExplorer.hh](src/systems/free_space_explorer/FreeSpaceExplorer.hh)
- [src/systems/hydrodynamics/CMakeLists.txt](src/systems/hydrodynamics/CMakeLists.txt)
- [src/systems/hydrodynamics/Hydrodynamics.cc](src/systems/hydrodynamics/Hydrodynamics.cc)
- [src/systems/hydrodynamics/Hydrodynamics.hh](src/systems/hydrodynamics/Hydrodynamics.hh)
- [src/systems/hydrodynamics/HydrodynamicsUtils.hh](src/systems/hydrodynamics/HydrodynamicsUtils.hh)
- [src/systems/hydrodynamics/Hydrodynamics_TEST.cc](src/systems/hydrodynamics/Hydrodynamics_TEST.cc)
- [src/systems/imu/CMakeLists.txt](src/systems/imu/CMakeLists.txt)
- [src/systems/imu/Imu.cc](src/systems/imu/Imu.cc)
- [src/systems/imu/Imu.hh](src/systems/imu/Imu.hh)
- [src/systems/joint_controller/JointController.cc](src/systems/joint_controller/JointController.cc)
- [src/systems/joint_controller/JointController.hh](src/systems/joint_controller/JointController.hh)
- [src/systems/joint_position_controller/JointPositionController.cc](src/systems/joint_position_controller/JointPositionController.cc)
- [src/systems/joint_position_controller/JointPositionController.hh](src/systems/joint_position_controller/JointPositionController.hh)
- [src/systems/joint_traj_control/JointTrajectoryController.cc](src/systems/joint_traj_control/JointTrajectoryController.cc)
- [src/systems/kinetic_energy_monitor/CMakeLists.txt](src/systems/kinetic_energy_monitor/CMakeLists.txt)
- [src/systems/kinetic_energy_monitor/KineticEnergyMonitor.cc](src/systems/kinetic_energy_monitor/KineticEnergyMonitor.cc)
- [src/systems/kinetic_energy_monitor/KineticEnergyMonitor.hh](src/systems/kinetic_energy_monitor/KineticEnergyMonitor.hh)
- [src/systems/lift_drag/CMakeLists.txt](src/systems/lift_drag/CMakeLists.txt)
- [src/systems/lift_drag/LiftDrag.cc](src/systems/lift_drag/LiftDrag.cc)
- [src/systems/lift_drag/LiftDrag.hh](src/systems/lift_drag/LiftDrag.hh)
- [src/systems/log_video_recorder/CMakeLists.txt](src/systems/log_video_recorder/CMakeLists.txt)
- [src/systems/log_video_recorder/LogVideoRecorder.cc](src/systems/log_video_recorder/LogVideoRecorder.cc)
- [src/systems/log_video_recorder/LogVideoRecorder.hh](src/systems/log_video_recorder/LogVideoRecorder.hh)
- [src/systems/logical_camera/CMakeLists.txt](src/systems/logical_camera/CMakeLists.txt)
- [src/systems/logical_camera/LogicalCamera.cc](src/systems/logical_camera/LogicalCamera.cc)
- [src/systems/logical_camera/LogicalCamera.hh](src/systems/logical_camera/LogicalCamera.hh)
- [src/systems/magnetometer/CMakeLists.txt](src/systems/magnetometer/CMakeLists.txt)
- [src/systems/magnetometer/Magnetometer.cc](src/systems/magnetometer/Magnetometer.cc)
- [src/systems/magnetometer/Magnetometer.hh](src/systems/magnetometer/Magnetometer.hh)
- [src/systems/mecanum_drive/MecanumDrive.cc](src/systems/mecanum_drive/MecanumDrive.cc)
- [src/systems/model_photo_shoot/CMakeLists.txt](src/systems/model_photo_shoot/CMakeLists.txt)
- [src/systems/model_photo_shoot/ModelPhotoShoot.cc](src/systems/model_photo_shoot/ModelPhotoShoot.cc)
- [src/systems/model_photo_shoot/ModelPhotoShoot.hh](src/systems/model_photo_shoot/ModelPhotoShoot.hh)
- [src/systems/optical_tactile_plugin/CMakeLists.txt](src/systems/optical_tactile_plugin/CMakeLists.txt)
- [src/systems/optical_tactile_plugin/OpticalTactilePlugin.cc](src/systems/optical_tactile_plugin/OpticalTactilePlugin.cc)
- [src/systems/optical_tactile_plugin/OpticalTactilePlugin.hh](src/systems/optical_tactile_plugin/OpticalTactilePlugin.hh)
- [src/systems/optical_tactile_plugin/Visualization.cc](src/systems/optical_tactile_plugin/Visualization.cc)
- [src/systems/optical_tactile_plugin/Visualization.hh](src/systems/optical_tactile_plugin/Visualization.hh)
- [src/systems/performer_detector/CMakeLists.txt](src/systems/performer_detector/CMakeLists.txt)
- [src/systems/performer_detector/PerformerDetector.cc](src/systems/performer_detector/PerformerDetector.cc)
- [src/systems/performer_detector/PerformerDetector.hh](src/systems/performer_detector/PerformerDetector.hh)
- [src/systems/physics/EntityFeatureMap.hh](src/systems/physics/EntityFeatureMap.hh)
- [src/systems/physics/EntityFeatureMap_TEST.cc](src/systems/physics/EntityFeatureMap_TEST.cc)
- [src/systems/python_system_loader/PythonSystemLoader.hh](src/systems/python_system_loader/PythonSystemLoader.hh)
- [src/systems/rf_comms/RFComms.hh](src/systems/rf_comms/RFComms.hh)
- [src/systems/scene_broadcaster/SceneBroadcaster.hh](src/systems/scene_broadcaster/SceneBroadcaster.hh)
- [src/systems/shader_param/ShaderParam.cc](src/systems/shader_param/ShaderParam.cc)
- [src/systems/shader_param/ShaderParam.hh](src/systems/shader_param/ShaderParam.hh)
- [src/systems/thermal/CMakeLists.txt](src/systems/thermal/CMakeLists.txt)
- [src/systems/thermal/Thermal.cc](src/systems/thermal/Thermal.cc)
- [src/systems/thermal/Thermal.hh](src/systems/thermal/Thermal.hh)
- [src/systems/thermal/ThermalSensor.cc](src/systems/thermal/ThermalSensor.cc)
- [src/systems/thermal/ThermalSensor.hh](src/systems/thermal/ThermalSensor.hh)
- [src/systems/thruster/Thruster.cc](src/systems/thruster/Thruster.cc)
- [src/systems/thruster/Thruster.hh](src/systems/thruster/Thruster.hh)
- [src/systems/touch_plugin/CMakeLists.txt](src/systems/touch_plugin/CMakeLists.txt)
- [src/systems/touch_plugin/TouchPlugin.cc](src/systems/touch_plugin/TouchPlugin.cc)
- [src/systems/touch_plugin/TouchPlugin.hh](src/systems/touch_plugin/TouchPlugin.hh)
- [src/systems/track_controller/CMakeLists.txt](src/systems/track_controller/CMakeLists.txt)
- [src/systems/track_controller/TrackController.cc](src/systems/track_controller/TrackController.cc)
- [src/systems/track_controller/TrackController.hh](src/systems/track_controller/TrackController.hh)
- [src/systems/tracked_vehicle/CMakeLists.txt](src/systems/tracked_vehicle/CMakeLists.txt)
- [src/systems/tracked_vehicle/TrackedVehicle.cc](src/systems/tracked_vehicle/TrackedVehicle.cc)
- [src/systems/tracked_vehicle/TrackedVehicle.hh](src/systems/tracked_vehicle/TrackedVehicle.hh)
- [src/systems/trajectory_follower/TrajectoryFollower.hh](src/systems/trajectory_follower/TrajectoryFollower.hh)
- [src/systems/triggered_publisher/CMakeLists.txt](src/systems/triggered_publisher/CMakeLists.txt)
- [src/systems/triggered_publisher/TriggeredPublisher.cc](src/systems/triggered_publisher/TriggeredPublisher.cc)
- [src/systems/triggered_publisher/TriggeredPublisher.hh](src/systems/triggered_publisher/TriggeredPublisher.hh)
- [src/systems/user_commands/UserCommands.hh](src/systems/user_commands/UserCommands.hh)
- [src/systems/velocity_control/VelocityControl.cc](src/systems/velocity_control/VelocityControl.cc)
- [src/systems/velocity_control/VelocityControl.hh](src/systems/velocity_control/VelocityControl.hh)
- [src/systems/wind_effects/WindEffects.cc](src/systems/wind_effects/WindEffects.cc)
- [src/systems/wind_effects/WindEffects.hh](src/systems/wind_effects/WindEffects.hh)
- [test/integration/ModelPhotoShootTest.hh](test/integration/ModelPhotoShootTest.hh)
- [test/integration/acoustic_comms.cc](test/integration/acoustic_comms.cc)
- [test/integration/air_pressure_system.cc](test/integration/air_pressure_system.cc)
- [test/integration/altimeter_system.cc](test/integration/altimeter_system.cc)
- [test/integration/apply_joint_force_system.cc](test/integration/apply_joint_force_system.cc)
- [test/integration/breadcrumbs.cc](test/integration/breadcrumbs.cc)
- [test/integration/buoyancy.cc](test/integration/buoyancy.cc)
- [test/integration/collada_world_exporter.cc](test/integration/collada_world_exporter.cc)
- [test/integration/contact_system.cc](test/integration/contact_system.cc)
- [test/integration/detachable_joint.cc](test/integration/detachable_joint.cc)
- [test/integration/each_new_removed.cc](test/integration/each_new_removed.cc)
- [test/integration/environment_preload_system.cc](test/integration/environment_preload_system.cc)
- [test/integration/examples_build.cc](test/integration/examples_build.cc)
- [test/integration/force_torque_system.cc](test/integration/force_torque_system.cc)
- [test/integration/hydrodynamics_flags.cc](test/integration/hydrodynamics_flags.cc)
- [test/integration/imu_system.cc](test/integration/imu_system.cc)
- [test/integration/joint.cc](test/integration/joint.cc)
- [test/integration/joint_controller_system.cc](test/integration/joint_controller_system.cc)
- [test/integration/joint_position_controller_system.cc](test/integration/joint_position_controller_system.cc)
- [test/integration/kinetic_energy_monitor_system.cc](test/integration/kinetic_energy_monitor_system.cc)
- [test/integration/lift_drag_system.cc](test/integration/lift_drag_system.cc)
- [test/integration/logical_audio_sensor_plugin.cc](test/integration/logical_audio_sensor_plugin.cc)
- [test/integration/logical_camera_system.cc](test/integration/logical_camera_system.cc)
- [test/integration/magnetometer_system.cc](test/integration/magnetometer_system.cc)
- [test/integration/model.cc](test/integration/model.cc)
- [test/integration/model_photo_shoot_default_joints.cc](test/integration/model_photo_shoot_default_joints.cc)
- [test/integration/model_photo_shoot_random_joints.cc](test/integration/model_photo_shoot_random_joints.cc)
- [test/integration/model_photo_shoot_reset.cc](test/integration/model_photo_shoot_reset.cc)
- [test/integration/perfect_comms.cc](test/integration/perfect_comms.cc)
- [test/integration/performer_detector.cc](test/integration/performer_detector.cc)
- [test/integration/rf_comms.cc](test/integration/rf_comms.cc)
- [test/integration/sdf_frame_semantics.cc](test/integration/sdf_frame_semantics.cc)
- [test/integration/sdf_include.cc](test/integration/sdf_include.cc)
- [test/integration/thermal_sensor_system.cc](test/integration/thermal_sensor_system.cc)
- [test/integration/thermal_system.cc](test/integration/thermal_system.cc)
- [test/integration/thruster.cc](test/integration/thruster.cc)
- [test/integration/touch_plugin.cc](test/integration/touch_plugin.cc)
- [test/integration/tracked_vehicle_system.cc](test/integration/tracked_vehicle_system.cc)
- [test/integration/triggered_publisher.cc](test/integration/triggered_publisher.cc)
- [test/integration/wind_effects.cc](test/integration/wind_effects.cc)
- [test/worlds/altimeter.sdf](test/worlds/altimeter.sdf)
- [test/worlds/breadcrumbs.sdf](test/worlds/breadcrumbs.sdf)
- [test/worlds/buoyancy_graded_divide_by_zero.sdf](test/worlds/buoyancy_graded_divide_by_zero.sdf)
- [test/worlds/buoyancy_graded_restoring_moments.sdf](test/worlds/buoyancy_graded_restoring_moments.sdf)
- [test/worlds/buoyancy_graded_sdf_order.sdf](test/worlds/buoyancy_graded_sdf_order.sdf)
- [test/worlds/buoyancy_shapes.sdf](test/worlds/buoyancy_shapes.sdf)
- [test/worlds/buoyancy_uniform_restoring_moments.sdf](test/worlds/buoyancy_uniform_restoring_moments.sdf)
- [test/worlds/center_of_volume.sdf](test/worlds/center_of_volume.sdf)
- [test/worlds/center_of_volume_graded.sdf](test/worlds/center_of_volume_graded.sdf)
- [test/worlds/collada_world_exporter_lights.sdf](test/worlds/collada_world_exporter_lights.sdf)
- [test/worlds/collada_world_exporter_submesh.sdf](test/worlds/collada_world_exporter_submesh.sdf)
- [test/worlds/contact.sdf](test/worlds/contact.sdf)
- [test/worlds/contact_extra_data.sdf](test/worlds/contact_extra_data.sdf)
- [test/worlds/conveyor.sdf](test/worlds/conveyor.sdf)
- [test/worlds/detachable_joint.sdf](test/worlds/detachable_joint.sdf)
- [test/worlds/detachable_joint_child.sdf](test/worlds/detachable_joint_child.sdf)
- [test/worlds/detachable_joint_enforce.sdf](test/worlds/detachable_joint_enforce.sdf)
- [test/worlds/force_torque.sdf](test/worlds/force_torque.sdf)
- [test/worlds/graded_buoyancy.sdf](test/worlds/graded_buoyancy.sdf)
- [test/worlds/hydrodynamics_flags.sdf](test/worlds/hydrodynamics_flags.sdf)
- [test/worlds/imu.sdf](test/worlds/imu.sdf)
- [test/worlds/include.sdf](test/worlds/include.sdf)
- [test/worlds/joint_controller.sdf](test/worlds/joint_controller.sdf)
- [test/worlds/joint_controller_invalid.sdf](test/worlds/joint_controller_invalid.sdf)
- [test/worlds/joint_position_controller_actuators.sdf](test/worlds/joint_position_controller_actuators.sdf)
- [test/worlds/joint_position_controller_nested_models.sdf](test/worlds/joint_position_controller_nested_models.sdf)
- [test/worlds/joint_position_controller_velocity.sdf](test/worlds/joint_position_controller_velocity.sdf)
- [test/worlds/lift_drag_nested_model.sdf](test/worlds/lift_drag_nested_model.sdf)
- [test/worlds/log_record_resources.sdf](test/worlds/log_record_resources.sdf)
- [test/worlds/logical_camera_sensor.sdf](test/worlds/logical_camera_sensor.sdf)
- [test/worlds/model_photo_shoot_random_joints.sdf](test/worlds/model_photo_shoot_random_joints.sdf)
- [test/worlds/models/lift_drag_wing/model.config](test/worlds/models/lift_drag_wing/model.config)
- [test/worlds/models/lift_drag_wing/model.sdf](test/worlds/models/lift_drag_wing/model.sdf)
- [test/worlds/models/mesh_with_submeshes/materials/textures/cordless_drill.png](test/worlds/models/mesh_with_submeshes/materials/textures/cordless_drill.png)
- [test/worlds/models/mesh_with_submeshes/meshes/mesh_with_submeshes.dae](test/worlds/models/mesh_with_submeshes/meshes/mesh_with_submeshes.dae)
- [test/worlds/models/mesh_with_submeshes/model.config](test/worlds/models/mesh_with_submeshes/model.config)
- [test/worlds/models/mesh_with_submeshes/model.sdf](test/worlds/models/mesh_with_submeshes/model.sdf)
- [test/worlds/performer_detector.sdf](test/worlds/performer_detector.sdf)
- [test/worlds/save_world.sdf](test/worlds/save_world.sdf)
- [test/worlds/sea_storm_effects.sdf](test/worlds/sea_storm_effects.sdf)
- [test/worlds/thermal_invalid.sdf](test/worlds/thermal_invalid.sdf)
- [test/worlds/thrust_coefficient.sdf](test/worlds/thrust_coefficient.sdf)
- [test/worlds/thruster_ang_vel_cmd.sdf](test/worlds/thruster_ang_vel_cmd.sdf)
- [test/worlds/thruster_battery.sdf](test/worlds/thruster_battery.sdf)
- [test/worlds/thruster_deadband.sdf](test/worlds/thruster_deadband.sdf)
- [test/worlds/thruster_pid.sdf](test/worlds/thruster_pid.sdf)
- [test/worlds/thruster_vel_cmd.sdf](test/worlds/thruster_vel_cmd.sdf)
- [test/worlds/touch_plugin.sdf](test/worlds/touch_plugin.sdf)
- [test/worlds/tracked_vehicle_simple.sdf](test/worlds/tracked_vehicle_simple.sdf)
- [test/worlds/triggered_publisher.sdf](test/worlds/triggered_publisher.sdf)
- [test/worlds/velocity_control.sdf](test/worlds/velocity_control.sdf)
- [test/worlds/wind_effects.sdf](test/worlds/wind_effects.sdf)
- [tutorials/adding_system_plugins.md](tutorials/adding_system_plugins.md)
- [tutorials/adding_visuals.md](tutorials/adding_visuals.md)
- [tutorials/component_jointforcecmd.md](tutorials/component_jointforcecmd.md)
- [tutorials/component_pose.md](tutorials/component_pose.md)
- [tutorials/create_vehicle.md](tutorials/create_vehicle.md)
- [tutorials/erb_template.md](tutorials/erb_template.md)
- [tutorials/files/surface_vehicles/gz_maritime_ws.zip](tutorials/files/surface_vehicles/gz_maritime_ws.zip)
- [tutorials/frame_reference.md](tutorials/frame_reference.md)
- [tutorials/global_illumination.md](tutorials/global_illumination.md)
- [tutorials/joint_controller.md](tutorials/joint_controller.md)
- [tutorials/lander.md](tutorials/lander.md)
- [tutorials/rendering_plugins.md](tutorials/rendering_plugins.md)
- [tutorials/surface_vehicles.md](tutorials/surface_vehicles.md)
- [tutorials/theory_buoyancy.md](tutorials/theory_buoyancy.md)
- [tutorials/theory_hydrodynamics.md](tutorials/theory_hydrodynamics.md)
- [tutorials/triggered_publisher.md](tutorials/triggered_publisher.md)
- [tutorials/underwater_vehicles.md](tutorials/underwater_vehicles.md)
- [tutorials/using_components.md](tutorials/using_components.md)

</details>



This page documents the remaining built-in simulation system plugins shipped with `gz-sim` that are not covered in earlier sections. Specifically, it covers:

- **Non-rendering sensor systems** (`Imu`, `Altimeter`, `Magnetometer`, `AirPressure`, `LogicalCamera`) — lightweight sensor bridges that read physics-derived components and drive `gz-sensors` objects to publish sensor data, without requiring the GPU rendering pipeline.
- **Breadcrumbs** — a model-deployment system that spawns template models at a vehicle's position on demand.
- **OpticalTactilePlugin** — a tactile sensor system combining a depth camera and contact sensor to compute and optionally visualize surface normal forces.
- **Actuator and Joint Control** (`JointController`, `JointPositionController`, `Thruster`) — specialized systems for driving model degrees of freedom via transport.
- **Environmental Physics** (`Buoyancy`, `Hydrodynamics`, `LiftDrag`, `Contact`, `DetachableJoint`) — systems that apply forces/constraints based on entity state and environment.

---

## Non-Rendering Sensor Systems

These five systems share a common structural pattern: they own a map of entity→`gz-sensors` sensor object, drive sensor updates using ECM-derived physics data, and publish on `gz-transport` topics. None of them require GPU rendering or the separate rendering thread used by the `Sensors` system.

### Common Lifecycle Pattern

All five systems implement `ISystemPreUpdate` and `ISystemPostUpdate`. `ISystemConfigure` is additionally implemented by `Magnetometer`.

**Sensor System Lifecycle**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant SYS as "Sensor System\n(e.g. Imu)"
    participant ECM as "EntityComponentManager"
    participant GZS as "gz::sensors::XxxSensor"
    participant TR as "gz-transport"

    SR->>SYS: "PreUpdate(info, ecm)"
    SYS->>ECM: "CreateComponent(entity, SensorTopic(...))\nfor newly created sensors"

    SR->>SYS: "PostUpdate(info, const ecm)"
    SYS->>ECM: "Each/EachNew<components::Xxx, ParentEntity>\n→ AddSensor() for new entities"
    SYS->>ECM: "Each<components::Xxx, WorldPose, ...>\n→ feed physics data to sensor"
    SYS->>GZS: "sensor->Update(simTime, false)"
    GZS->>TR: "Publish(sensorMsg)"
    SYS->>ECM: "EachRemoved<components::Xxx>\n→ erase from entitySensorMap"
```

Sources: [src/systems/imu/Imu.cc:108-176](), [src/systems/altimeter/Altimeter.cc:104-172](), [src/systems/magnetometer/Magnetometer.cc:275-342](), [src/systems/air_pressure/AirPressure.cc:103-172](), [src/systems/logical_camera/LogicalCamera.cc:106-175]()

---

**Sensor System Class-to-Component Map**

```mermaid
graph TD
    subgraph "gz::sim::systems (src/systems/)"
        Imu["Imu\nimu/Imu.cc"]
        Altimeter["Altimeter\naltimeter/Altimeter.cc"]
        Magnetometer["Magnetometer\nmagnetometer/Magnetometer.cc"]
        AirPressure["AirPressure\nair_pressure/AirPressure.cc"]
        LogicalCamera["LogicalCamera\nlogical_camera/LogicalCamera.cc"]
    end

    subgraph "ECM Components queried"
        CImu["components::Imu\ncomponents::WorldPose\ncomponents::AngularVelocity\ncomponents::LinearAcceleration\ncomponents::Gravity"]
        CAlt["components::Altimeter\ncomponents::WorldPose\ncomponents::LinearVelocity"]
        CMag["components::Magnetometer\ncomponents::WorldPose\ncomponents::MagneticField"]
        CAP["components::AirPressureSensor\ncomponents::WorldPose"]
        CLC["components::LogicalCamera\ncomponents::WorldPose\ncomponents::Model (all models)"]
    end

    subgraph "gz::sensors objects created"
        SImu["sensors::ImuSensor"]
        SAlt["sensors::AltimeterSensor"]
        SMag["sensors::MagnetometerSensor"]
        SAP["sensors::AirPressureSensor"]
        SLC["sensors::LogicalCameraSensor"]
    end

    Imu -->|"reads"| CImu
    Imu -->|"owns"| SImu
    Altimeter -->|"reads"| CAlt
    Altimeter -->|"owns"| SAlt
    Magnetometer -->|"reads"| CMag
    Magnetometer -->|"owns"| SMag
    AirPressure -->|"reads"| CAP
    AirPressure -->|"owns"| SAP
    LogicalCamera -->|"reads"| CLC
    LogicalCamera -->|"owns"| SLC
```

Sources: [src/systems/imu/Imu.cc:52-97](), [src/systems/altimeter/Altimeter.cc:52-93](), [src/systems/magnetometer/Magnetometer.cc:119-240](), [src/systems/air_pressure/AirPressure.cc:50-91](), [src/systems/logical_camera/LogicalCamera.cc:53-94]()

---

### IMU

| Item | Value |
|------|-------|
| Source file | `src/systems/imu/Imu.cc` |
| Class | `gz::sim::systems::Imu` (private: `ImuPrivate`) |
| Plugin alias | `gz::sim::systems::Imu` |
| Interfaces | `ISystemPreUpdate`, `ISystemPostUpdate` |
| Sensor object | `sensors::ImuSensor` |
| Default topic | `<scoped_entity_name>/imu` |

**ECM components read per update:**
- `components::Imu` — SDF sensor description [src/systems/imu/Imu.cc:36-44]()
- `components::WorldPose` — current pose [src/systems/imu/Imu.cc:40]()
- `components::AngularVelocity` — from physics (local frame) [src/systems/imu/Imu.cc:35]()
- `components::LinearAcceleration` — from physics (local frame) [src/systems/imu/Imu.cc:38]()
- `components::Gravity` — from world entity [src/systems/imu/Imu.cc:37]()

Sources: [src/systems/imu/Imu.cc:178-259](), [src/systems/imu/Imu.cc:303-346]()

---

### Magnetometer

**Lookup tables:** The `MagnetometerPrivate` class embeds static `declination_table`, `inclination_table`, and `strength_table` arrays (13×37 grids, 10° resolution, ±60° latitude, ±180° longitude). Bilinear interpolation is applied via `get_table_data`.

Sources: [src/systems/magnetometer/Magnetometer.cc:66-117](), [src/systems/magnetometer/Magnetometer.cc:252-272]()

---

## Breadcrumbs

The `Breadcrumbs` system deploys copies of a template SDF model at the pose of the model it is attached to, triggered by `gz-transport` messages.

| Item | Value |
|------|-------|
| Source files | `src/systems/breadcrumbs/Breadcrumbs.cc`, `src/systems/breadcrumbs/Breadcrumbs.hh` |
| Class | `gz::sim::systems::Breadcrumbs` |
| Plugin alias | `gz::sim::systems::Breadcrumbs` |
| Interfaces | `ISystemConfigure`, `ISystemPreUpdate` |

### SDF Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `<breadcrumb><sdf>` | SDF model | required | Template model to deploy [src/systems/breadcrumbs/Breadcrumbs.cc:93-117]() |
| `<max_deployments>` | int | -1 | Maximum deployments [src/systems/breadcrumbs/Breadcrumbs.cc:57-66]() |
| `<disable_physics_time>` | double | 0 | Seconds before a deployed model is made static [src/systems/breadcrumbs/Breadcrumbs.cc:68-72]() |
| `<performer_volume>` | SDF | — | Deployed models become level performers [src/systems/breadcrumbs/Breadcrumbs.cc:118-133]() |

Sources: [src/systems/breadcrumbs/Breadcrumbs.cc:52-172]()

---

## OpticalTactilePlugin

Simulates an optical tactile sensor by combining a contact sensor and a depth camera on a single link.

### Required Model Structure

The plugin enforces the following model constraints:
- The model must have **exactly 1 link** [src/systems/optical_tactile_plugin/OpticalTactilePlugin.cc:190-197]().
- One collision must have `components::ContactSensorData` and be a **box** [src/systems/optical_tactile_plugin/OpticalTactilePlugin.cc:500-550]().
- The link must have exactly 1 depth camera and 1 contact sensor [src/systems/optical_tactile_plugin/OpticalTactilePlugin.cc:550-600]().

### Normal Force Computation

`ComputeNormalForces` iterates over the point cloud grid, skipping by `visualizationResolution` pixels. It computes partial derivatives `dxdi` and `dxdj` from neighboring points to determine the surface normal direction.

Sources: [src/systems/optical_tactile_plugin/OpticalTactilePlugin.cc:750-845](), [src/systems/optical_tactile_plugin/OpticalTactilePlugin.cc:721-748]()

---

## Actuator and Joint Control

### JointController
Controls a joint's velocity using either direct velocity commands or force commands via a PID controller.
- **Velocity Mode**: Uses `components::JointVelocityCmd` [src/systems/joint_controller/JointController.cc:175]().
- **Force Mode**: Uses `math::PID` to compute `components::JointForceCmd` [src/systems/joint_controller/JointController.cc:140-154]().
- **Actuator Integration**: Supports `gz.msgs.Actuators` messages via `actuator_number` [src/systems/joint_controller/JointController.cc:178-192]().

### JointPositionController
Achieves a target joint position using PID or absolute positioning.
- **PID Mode**: Computes force or velocity commands to reach a setpoint [src/systems/joint_position_controller/JointPositionController.cc:196]().
- **Dynamic Parameters**: Uses `ParameterProxy` to expose PID gains to the `gz-transport` parameter registry [src/systems/joint_position_controller/JointPositionController.cc:55-131]().

Sources: [src/systems/joint_controller/JointController.cc:98-210](), [src/systems/joint_position_controller/JointPositionController.cc:226-300]()

---

## Environmental and Specialized Physics

### LiftDrag
Applies aerodynamic forces (lift, drag, and moment) to a link based on its velocity relative to the air (including wind).
- **Physics Model**: Computes forces using coefficients $C_L$, $C_D$, $C_M$ and dynamic pressure $q = 0.5 \cdot \rho \cdot v^2$ [src/systems/lift_drag/LiftDrag.cc:64-77]().
- **Stall**: Supports post-stall behavior using `alpha_stall` and stall coefficients [src/systems/lift_drag/LiftDrag.cc:165-168]().
- **Control Surfaces**: Can link $C_L$ changes to a joint's position via `control_joint_rad_to_cl` [src/systems/lift_drag/LiftDrag.cc:188-190]().

### DetachableJoint
Allows creating or breaking a fixed joint between two links at runtime via transport messages.
- **Topics**: Subscribes to `detach_topic` and `attach_topic` [src/systems/detachable_joint/DetachableJoint.cc:98-178]().
- **Implementation**: Uses `components::DetachableJoint` to signal the physics engine to create/destroy a constraint [src/systems/detachable_joint/DetachableJoint.cc:27]().

### Buoyancy and Hydrodynamics
- **Buoyancy**: Computes the volume of displaced fluid for a link and applies an upward force at the center of buoyancy [src/systems/buoyancy/Buoyancy.cc:1-100]().
- **Hydrodynamics**: Implements Fossen's equations for marine vehicles, applying added mass, linear damping, and quadratic damping forces [src/systems/hydrodynamics/Hydrodynamics.cc:1-100]().

Sources: [src/systems/lift_drag/LiftDrag.cc:50-150](), [src/systems/detachable_joint/DetachableJoint.cc:43-215](), [src/systems/thruster/Thruster.cc:1-100]()

---

# Page: Creating System Plugins

# Creating System Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/plugin/command_actor/CMakeLists.txt](examples/plugin/command_actor/CMakeLists.txt)
- [examples/plugin/custom_component/CMakeLists.txt](examples/plugin/custom_component/CMakeLists.txt)
- [examples/plugin/custom_sensor_system/CMakeLists.txt](examples/plugin/custom_sensor_system/CMakeLists.txt)
- [examples/plugin/gui_system_plugin/CMakeLists.txt](examples/plugin/gui_system_plugin/CMakeLists.txt)
- [examples/plugin/hello_world/CMakeLists.txt](examples/plugin/hello_world/CMakeLists.txt)
- [examples/plugin/rendering_plugins/CMakeLists.txt](examples/plugin/rendering_plugins/CMakeLists.txt)
- [examples/plugin/system_plugin/CMakeLists.txt](examples/plugin/system_plugin/CMakeLists.txt)
- [examples/plugin/system_plugin/SampleSystem.cc](examples/plugin/system_plugin/SampleSystem.cc)
- [examples/plugin/system_plugin/SampleSystem.hh](examples/plugin/system_plugin/SampleSystem.hh)
- [examples/plugin/system_plugin/SampleSystem2.cc](examples/plugin/system_plugin/SampleSystem2.cc)
- [examples/plugin/system_plugin/sample_system.sdf](examples/plugin/system_plugin/sample_system.sdf)
- [examples/standalone/custom_server/CMakeLists.txt](examples/standalone/custom_server/CMakeLists.txt)
- [examples/standalone/each_performance/CMakeLists.txt](examples/standalone/each_performance/CMakeLists.txt)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/external_ecm/CMakeLists.txt](examples/standalone/external_ecm/CMakeLists.txt)
- [examples/standalone/gtest_setup/CMakeLists.txt](examples/standalone/gtest_setup/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/light_control/CMakeLists.txt](examples/standalone/light_control/CMakeLists.txt)
- [examples/standalone/multi_lrauv_race/CMakeLists.txt](examples/standalone/multi_lrauv_race/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [tutorials/create_system_plugins.md](tutorials/create_system_plugins.md)
- [tutorials/files/reset_simulation/reset_button.gif](tutorials/files/reset_simulation/reset_button.gif)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)

</details>



This page provides a guide for developing custom system plugins for Gazebo Sim. System plugins are an essential part of Gazebo's Entity-Component-System (ECS) architecture, allowing developers to extend the simulator with custom behavior and functionality.

## What are System Plugins?

System plugins are shared libraries that implement one or more of the `ISystem*` interfaces defined in `gz/sim/System.hh`. They operate on entities and components managed by the `EntityComponentManager` to implement simulation behaviors. Systems can be attached to **World**, **Model**, **Sensor**, or **Actor** entities [tutorials/create_system_plugins.md:3-11]().

**System Plugin Integration**

```mermaid
graph TB
    subgraph "Core Classes"
        SR["SimulationRunner"]
        SM["SystemManager"]
        ECM["EntityComponentManager"]
        SL["SystemLoader"]
    end
    
    subgraph "System Plugin Library (.so/.dll)"
        Plugin["MySystem<br/>(ISystemConfigure,<br/>ISystemPreUpdate)"]
        Registration["GZ_ADD_PLUGIN<br/>macro"]
    end
    
    SL -->|"LoadPlugin()"| Plugin
    Plugin -.->|"registered via"| Registration
    SM -->|"manages"| Plugin
    SR -->|"calls Configure()"| Plugin
    SR -->|"calls PreUpdate()"| Plugin
    Plugin -->|"queries/modifies"| ECM
```

Sources: [tutorials/create_system_plugins.md:3-13]()

## System Plugin Interfaces

The first step of implementing a system plugin is to determine the subset of available interfaces to implement [tutorials/create_system_plugins.md:17-19]().

**Interface Hierarchy**

```mermaid
classDiagram
    class System {
    }
    class ISystemConfigure {
        <<interface>>
        +Configure(Entity, shared_ptr~sdf_Element~, EntityComponentManager_ref, EventManager_ref)
    }
    class ISystemPreUpdate {
        <<interface>>
        +PreUpdate(UpdateInfo_ref, EntityComponentManager_ref)
    }
    class ISystemUpdate {
        <<interface>>
        +Update(UpdateInfo_ref, EntityComponentManager_ref)
    }
    class ISystemPostUpdate {
        <<interface>>
        +PostUpdate(UpdateInfo_ref, const_EntityComponentManager_ref)
    }
    class ISystemReset {
        <<interface>>
        +Reset(UpdateInfo_ref, EntityComponentManager_ref)
    }
    System <|-- ISystemConfigure
    System <|-- ISystemPreUpdate
    System <|-- ISystemUpdate
    System <|-- ISystemPostUpdate
    System <|-- ISystemReset
```

### Interface Details

| Interface | Method | Purpose | ECM Access |
|-----------|--------|---------|------------|
| `ISystemConfigure` | `Configure` | Executed once when plugin is loaded. Used for SDF parsing and event registration [tutorials/create_system_plugins.md:21-25](). | Read/Write |
| `ISystemPreUpdate` | `PreUpdate` | Modify state before physics runs (e.g., control signals, network sync) [tutorials/create_system_plugins.md:26-29](). | Read/Write |
| `ISystemUpdate` | `Update` | Used for the physics simulation step itself [tutorials/create_system_plugins.md:30-32](). | Read/Write |
| `ISystemPostUpdate` | `PostUpdate` | Read-only access to results at the end of a step for sensors or controllers [tutorials/create_system_plugins.md:33-36](). | Read-only |
| `ISystemReset` | `Reset` | Executed once the moment the plugin is reset [tutorials/create_system_plugins.md:37-39](). | Read/Write |

**Note on Simulation Time:** `gz::sim::UpdateInfo::simTime` refers to the time reached *after* the `PreUpdate` and `Update` calls have finished [tutorials/create_system_plugins.md:41-44]().

Sources: [tutorials/create_system_plugins.md:15-55]()

## Creating a Basic System Plugin

### Implementation Header

Your System object should inherit from `gz::sim::System` as well as from any interfaces it provides [tutorials/create_system_plugins.md:60-62]().

```cpp
#include <gz/sim/System.hh>

namespace sample_system {
  class SampleSystem :
    public gz::sim::System,
    public gz::sim::ISystemConfigure,
    public gz::sim::ISystemPreUpdate
  {
    public: void Configure(const gz::sim::Entity &_entity,
                           const std::shared_ptr<const sdf::Element> &_sdf,
                           gz::sim::EntityComponentManager &_ecm,
                           gz::sim::EventManager &_eventMgr) override;

    public: void PreUpdate(const gz::sim::UpdateInfo &_info,
                           gz::sim::EntityComponentManager &_ecm) override;
  };
}
```

### Registering the Plugin

Plugins must be registered using macros to be discoverable. If the library contains only one plugin, use `GZ_ADD_PLUGIN` [tutorials/create_system_plugins.md:68-71](). For multiple plugins, use `GZ_ADD_PLUGIN` for the first and `GZ_ADD_PLUGIN_ALIAS` or additional registration macros for others [tutorials/create_system_plugins.md:72-76]().

```cpp
#include <gz/plugin/Register.hh>

// Example registration
GZ_ADD_PLUGIN(sample_system::SampleSystem,
              gz::sim::System,
              sample_system::SampleSystem::ISystemConfigure,
              sample_system::SampleSystem::ISystemPreUpdate)

GZ_ADD_PLUGIN_ALIAS(sample_system::SampleSystem, "sample_system::SampleSystem")
```

Sources: [tutorials/create_system_plugins.md:56-77](), [examples/plugin/system_plugin/SampleSystem.cc:1-10]()

## SDF Parameter Parsing

In the `Configure` method, you can access the plugin's SDF configuration via the `_sdf` parameter [tutorials/create_system_plugins.md:24-25]().

```cpp
void SampleSystem::Configure(const Entity &_entity,
    const std::shared_ptr<const sdf::Element> &_sdf,
    EntityComponentManager &_ecm,
    EventManager &/*_eventMgr*/)
{
  if (_sdf->HasElement("joint_name"))
  {
    std::string jointName = _sdf->Get<std::string>("joint_name");
  }
}
```

Sources: [tutorials/create_system_plugins.md:129-135](), [tutorials/migrating_ardupilot_plugin.md:130-135]()

## Build System Setup

To build your plugin, use `find_package` for `gz-plugin` and `gz-sim`, and then create a shared library [tutorials/create_system_plugins.md:85-96]().

**CMakeLists.txt Example:**
```cmake
find_package(gz-plugin REQUIRED COMPONENTS register)
find_package(gz-sim REQUIRED)

add_library(SampleSystem SHARED SampleSystem.cc)
set_property(TARGET SampleSystem PROPERTY CXX_STANDARD 17)
target_link_libraries(SampleSystem
  PRIVATE gz-plugin::gz-plugin
  PRIVATE gz-sim::gz-sim)
```

For more complex plugins (e.g., those using sensors), you may need `gz-sensors` and `gz-cmake` [examples/plugin/custom_sensor_system/CMakeLists.txt:1-11]().

Sources: [examples/plugin/system_plugin/CMakeLists.txt:1-15](), [examples/plugin/custom_sensor_system/CMakeLists.txt:1-11]()

## Loading and Discovery

### SDF Usage
Add the `<plugin>` tag to the appropriate entity in your SDF file [tutorials/create_system_plugins.md:100-115]().

```xml
<model name="my_model">
  <plugin
    filename="SampleSystem"
    name="sample_system::SampleSystem">
    <joint_name>rotor_joint</joint_name>
  </plugin>
</model>
```

### Plugin Discovery Path
Gazebo looks for system plugins using the `GZ_SIM_SYSTEM_PLUGIN_PATH` environment variable [tutorials/create_system_plugins.md:116-118]().

Sources: [tutorials/create_system_plugins.md:98-119]()

## Migrating from Gazebo Classic

When migrating from Gazebo classic (e.g., a `ModelPlugin`), the primary shift is moving from direct pointer access to the Entity-Component-System (ECS) pattern [tutorials/migrating_ardupilot_plugin.md:3-8]().

| Feature | Gazebo Classic | Gazebo Sim |
|---------|----------------|------------|
| **Base Class** | `gazebo::ModelPlugin` | `gz::sim::System` + `ISystem*` interfaces [tutorials/migrating_ardupilot_plugin.md:95-114]() |
| **Initialization** | `Load(physics::ModelPtr, sdf::ElementPtr)` | `Configure(Entity, sdf::ElementPtr, ECM&, EventManager&)` [tutorials/migrating_ardupilot_plugin.md:118-135]() |
| **Update Loop** | `OnUpdate()` | `PreUpdate()` or `PostUpdate()` [tutorials/migrating_ardupilot_plugin.md:137-155]() |
| **State Storage** | Member variables in physics objects | **Components** in the `EntityComponentManager` [tutorials/migrating_ardupilot_plugin.md:205-215]() |

**Example: Entity Access**
In Gazebo Classic, you might use a `physics::ModelPtr`. In Gazebo Sim, you receive an `Entity` ID and use the `EntityComponentManager` to interact with simulation state [tutorials/migrating_ardupilot_plugin.md:130-135]().

Sources: [tutorials/migrating_ardupilot_plugin.md:1-163]()

---

# Page: GUI Framework

# GUI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/CMakeLists.txt](src/gui/CMakeLists.txt)
- [src/gui/Gui.cc](src/gui/Gui.cc)
- [src/gui/GuiFileHandler.hh](src/gui/GuiFileHandler.hh)
- [src/gui/GuiRunner.cc](src/gui/GuiRunner.cc)
- [src/gui/GuiRunner.hh](src/gui/GuiRunner.hh)
- [src/gui/plugins/CMakeLists.txt](src/gui/plugins/CMakeLists.txt)
- [src/gui/plugins/component_inspector/Boolean.qml](src/gui/plugins/component_inspector/Boolean.qml)
- [src/gui/plugins/component_inspector/ComponentInspector.cc](src/gui/plugins/component_inspector/ComponentInspector.cc)
- [src/gui/plugins/component_inspector/ComponentInspector.hh](src/gui/plugins/component_inspector/ComponentInspector.hh)
- [src/gui/plugins/component_inspector/ComponentInspector.qml](src/gui/plugins/component_inspector/ComponentInspector.qml)
- [src/gui/plugins/component_inspector/ComponentInspector.qrc](src/gui/plugins/component_inspector/ComponentInspector.qrc)
- [src/gui/plugins/component_inspector/Float.qml](src/gui/plugins/component_inspector/Float.qml)
- [src/gui/plugins/component_inspector/Gravity.qml](src/gui/plugins/component_inspector/Gravity.qml)
- [src/gui/plugins/component_inspector/Integer.qml](src/gui/plugins/component_inspector/Integer.qml)
- [src/gui/plugins/component_inspector/Pose3d.cc](src/gui/plugins/component_inspector/Pose3d.cc)
- [src/gui/plugins/component_inspector/Pose3d.hh](src/gui/plugins/component_inspector/Pose3d.hh)
- [src/gui/plugins/component_inspector/Pose3d.qml](src/gui/plugins/component_inspector/Pose3d.qml)
- [src/gui/plugins/component_inspector/String.qml](src/gui/plugins/component_inspector/String.qml)
- [src/gui/plugins/component_inspector/TypeHeader.qml](src/gui/plugins/component_inspector/TypeHeader.qml)
- [src/gui/plugins/component_inspector/Types.hh](src/gui/plugins/component_inspector/Types.hh)
- [src/gui/plugins/component_inspector/Vector3d.qml](src/gui/plugins/component_inspector/Vector3d.qml)

</details>



The GUI Framework provides the graphical user interface for Gazebo Sim. It is built on **gz-gui** (which uses Qt/QML) and operates as a client that connects to the simulation server via **gz-transport**. The framework receives simulation state updates, displays them to users, and sends control commands back to the server.

## Architecture Overview

The GUI framework consists of three main components: the GUI application (`gz::gui::Application`), the `GuiRunner` for state synchronization, and the plugin system for extensibility.

**Core GUI Components**

```mermaid
graph TB
    createGui["createGui()"] --> Application["gz::gui::Application"]
    Application --> MainWindow["gz::gui::MainWindow"]
    Application --> AboutDialogHandler["AboutDialogHandler"]
    Application --> GuiFileHandler["GuiFileHandler"]
    Application --> PathManager["PathManager"]
    
    createGui --> GuiRunner["GuiRunner(worldName)"]
    
    GuiRunner --> ECM["EntityComponentManager<br/>(GUI-side copy)"]
    GuiRunner --> TransportNode["transport::Node"]
    GuiRunner --> EventManager["EventManager"]
    GuiRunner --> SystemLoader["SystemLoader"]
    
    TransportNode -->|"/world/{name}/state"| ServerState["Server State Updates"]
    TransportNode -->|"/world/{name}/control/state"| ServerControl["Server Control"]
    
    MainWindow --> LoadedPlugins["Loaded GUI Plugins"]
    LoadedPlugins --> GuiSystem["GuiSystem plugins"]
    LoadedPlugins --> StandardPlugins["gz::gui::Plugin"]
    
    GuiSystem --> ECM
    ECM -->|"Update()"| GuiSystem
```

Sources: [src/gui/Gui.cc:315-667](), [src/gui/GuiRunner.cc:53-106]()

The framework follows a client-server model where:
- The **GUI application** manages the main window and UI components.
- **GuiRunner** synchronizes simulation state from the server to the GUI.
- **Plugins** extend functionality and visualize/control simulation entities.

For details on entry points and startup, see [GUI Application and Runner](#8.1).

## GUI Application and Runner

The GUI application is created through `createGui()` and executed via `runGui()`. These functions handle initialization, world discovery, plugin loading, and event loop execution. `GuiRunner` is responsible for synchronizing a specific world's state from the server to the GUI by maintaining a GUI-side copy of the `EntityComponentManager` (ECM).

**GUI Initialization Sequence**

```mermaid
sequenceDiagram
    participant CLI as "Command Line"
    participant createGui as "createGui()"
    participant Application as "gz::gui::Application"
    participant Node as "transport::Node"
    participant Server as "gz-sim-server"
    participant GuiRunner as "GuiRunner"
    
    CLI->>createGui: runGui(argc, argv)
    createGui->>createGui: defaultGuiConfigFile()
    createGui->>Application: new Application(argc, argv)
    
    createGui->>Node: Request("/gazebo/worlds")
    Node->>Server: Request world names
    Server-->>Node: msgs::StringMsg_V
    Node-->>createGui: worldsMsg.data()
    
    loop For each world name
        createGui->>GuiRunner: new GuiRunner(worldName)
        createGui->>Node: Request("/world/{name}/gui/info")
        Server-->>Node: msgs::GUI (plugin config)
        createGui->>createGui: parseDefaultPlugins()
        createGui->>Application: LoadPlugin(filename, pluginElem)
    end
    
    createGui->>Application: exec()
```

Sources: [src/gui/Gui.cc:315-667](), [src/gui/GuiRunner.cc:109-163]()

### Key State Synchronization
- **ECM Offset**: To avoid ID conflicts, the GUI ECM starts entity IDs at an offset of `math::MAX_I32 / 2` [src/gui/GuiRunner.cc:116-128]().
- **Thread Safety**: State updates arrive on a transport thread and are moved to the Qt thread via `OnStateQt()` using `QMetaObject::invokeMethod` [src/gui/GuiRunner.cc:112-112](), [src/gui/GuiRunner.cc:270-306]().
- **Update Loop**: A `QTimer` triggers `UpdatePlugins()` every 33ms, which calls `Update()` on all `GuiSystem` plugins [src/gui/GuiRunner.cc:154-157](), [src/gui/GuiRunner.cc:309-324]().
- **World Saving**: `GuiFileHandler` provides `SaveWorldAs` to trigger SDF generation via transport [src/gui/GuiFileHandler.hh:47-48]().

For details, see [GUI Application and Runner](#8.1).

## Component Inspector

The **Component Inspector** is a GUI plugin that allows users to view and modify components of a selected entity. It uses a `ComponentsModel` to manage data and specialized QML delegates to render different component types.

- **Data Model**: `ComponentsModel` (derived from `QStandardItemModel`) manages the list of components and their roles (e.g., `dataType`, `shortName`) [src/gui/plugins/component_inspector/ComponentInspector.hh:139-169]().
- **Type Handling**: The inspector uses specialized `setData` templates for types like `math::Vector3d`, `msgs::Light`, and `math::Pose3d` to prepare data for QML [src/gui/plugins/component_inspector/ComponentInspector.cc:175-220]().
- **QML Delegates**: Each component type has a corresponding QML file (e.g., `Pose3d.qml`, `Vector3d.qml`, `Boolean.qml`) mapped via `ComponentInspector.qml` [src/gui/plugins/component_inspector/ComponentInspector.qml:74-79](), [src/gui/plugins/component_inspector/ComponentInspector.qrc:1-22]().
- **State Modification**: User inputs are forwarded to C++ methods like `OnPose` or `OnLight` which typically use transport to update the simulation [src/gui/plugins/component_inspector/ComponentInspector.qml:93-112]().

For details, see [Component Inspector](#8.2).

## Entity Tree and Scene Interaction

The **Entity Tree** and related plugins provide a hierarchical view and interactive tools for the 3D scene.

- **Entity Selection**: The GUI coordinates selection via `gui::events::EntitiesSelected`. The `ComponentInspector` listens for these events to update the inspected entity [src/gui/plugins/component_inspector/ComponentInspector.cc:90-94]().
- **Contextual Actions**: `EntityContextMenu` provides entity-specific operations like wireframe toggling or removal.
- **Scene Tools**: A suite of plugins like `TransformControl`, `AlignTool`, and `ViewAngle` allow for direct manipulation of the simulation environment.

For details, see [Entity Tree and Scene Interaction](#8.3).

## Creating GUI Plugins

The GUI is highly extensible through the `GuiSystem` interface, which adds a simulation-aware `Update` loop to standard `gz::gui::Plugin` objects.

**GuiSystem Inheritance**

```mermaid
classDiagram
    class GzGuiPlugin["gz::gui::Plugin"] {
        +Configure()
    }
    class GuiSystem["gz::sim::GuiSystem"] {
        +Update(UpdateInfo, ECM)
    }
    class ComponentInspector {
        +Update(UpdateInfo, ECM)
        +LoadConfig(XMLElement)
    }
    GzGuiPlugin <|-- GuiSystem
    GuiSystem <|-- ComponentInspector
```

Sources: [src/gui/plugins/component_inspector/ComponentInspector.hh:175-236](), [src/gui/CMakeLists.txt:29-31]()

### Build System
The framework provides CMake macros to simplify plugin development:
- `gz_add_gui_library`: Handles MOC and resource compilation for GUI libraries [src/gui/plugins/CMakeLists.txt:19-53]().
- `gz_add_gui_plugin`: Wraps library creation and handles installation to the relative plugin directory [src/gui/plugins/CMakeLists.txt:76-128]().

For a guide on implementing your own plugins, see [Creating GUI Plugins](#8.4).

---

# Page: GUI Application and Runner

# GUI Application and Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/CMakeLists.txt](src/gui/CMakeLists.txt)
- [src/gui/Gui.cc](src/gui/Gui.cc)
- [src/gui/GuiFileHandler.hh](src/gui/GuiFileHandler.hh)
- [src/gui/GuiRunner.cc](src/gui/GuiRunner.cc)
- [src/gui/GuiRunner.hh](src/gui/GuiRunner.hh)
- [src/gui/Gui_TEST.cc](src/gui/Gui_TEST.cc)
- [src/gui/QuickStartHandler.cc](src/gui/QuickStartHandler.cc)
- [src/gui/QuickStartHandler.hh](src/gui/QuickStartHandler.hh)
- [src/gui/plugins/CMakeLists.txt](src/gui/plugins/CMakeLists.txt)
- [src/gui/plugins/joint_position_controller/CMakeLists.txt](src/gui/plugins/joint_position_controller/CMakeLists.txt)
- [src/gui/plugins/joint_position_controller/Joint.qml](src/gui/plugins/joint_position_controller/Joint.qml)
- [src/gui/plugins/joint_position_controller/JointPositionController.hh](src/gui/plugins/joint_position_controller/JointPositionController.hh)
- [src/gui/plugins/joint_position_controller/JointPositionController.qml](src/gui/plugins/joint_position_controller/JointPositionController.qml)
- [src/gui/plugins/joint_position_controller/JointPositionController.qrc](src/gui/plugins/joint_position_controller/JointPositionController.qrc)
- [src/gui/plugins/joint_position_controller/JointPositionController_TEST.cc](src/gui/plugins/joint_position_controller/JointPositionController_TEST.cc)
- [src/gui/plugins/plot_3d/CMakeLists.txt](src/gui/plugins/plot_3d/CMakeLists.txt)
- [src/gui/plugins/plot_3d/Plot3D.cc](src/gui/plugins/plot_3d/Plot3D.cc)
- [src/gui/plugins/plot_3d/Plot3D.hh](src/gui/plugins/plot_3d/Plot3D.hh)
- [src/gui/plugins/plot_3d/Plot3D.qml](src/gui/plugins/plot_3d/Plot3D.qml)
- [src/gui/plugins/plot_3d/Plot3D.qrc](src/gui/plugins/plot_3d/Plot3D.qrc)
- [src/gui/plugins/plot_3d/Plot3D_TEST.cc](src/gui/plugins/plot_3d/Plot3D_TEST.cc)
- [src/gui/plugins/spawn/Spawn.qml](src/gui/plugins/spawn/Spawn.qml)
- [src/gui/resources/GazeboDrawer.qml](src/gui/resources/GazeboDrawer.qml)
- [test/integration/apply_link_wrench_system.cc](test/integration/apply_link_wrench_system.cc)

</details>



The GUI Application and Runner infrastructure provides the entry points for the Gazebo graphical interface, managing the simulation lifecycle on the client side. It orchestrates the synchronization of the Entity-Component Manager (ECM) between the server and the GUI, handles plugin discovery, and manages high-level application states like HiDPI scaling and world saving.

## GUI Application Entry Points

The GUI is initialized via `createGui` and executed via `runGui`. These functions handle the transition from command-line arguments to a fully functional `gz::gui::Application`.

### createGui
`createGui` is responsible for setting up the environment, including:
*   **Wayland/HiDPI Handling**: Configuring Qt attributes for scaling and platform-specific backends. It sets `Qt::AA_EnableHighDpiScaling` and `Qt::AA_UseHighDpiPixmaps` [src/gui/Gui.cc:283-305]().
*   **Plugin Discovery**: Initializing the `PathManager` to find GUI plugins and setting up resource paths via `gz::sim::gui::PathManager::Init` [src/gui/Gui.cc:328-335]().
*   **Default Configuration**: Copying and loading the default `gui.config` or `playback_gui.config` from the installation directory to the user's home folder if no custom config is provided [src/gui/Gui.cc:175-223]().

### runGui
`runGui` starts the Qt event loop. It handles the "Quick Start" dialog logic, which allows users to select worlds or see distribution information before the main window appears. It also handles the logic for showing the main window only after a world has been selected or a server is detected [src/gui/Gui.cc:633-668]().

**Title: GUI Initialization and Execution Flow**
```mermaid
graph TD
    Main["main()"] --> CG["createGui()"]
    CG --> PM["PathManager::Init()"]
    CG --> App["gz::gui::App() Created"]
    App --> Policies["Parse gz:policies"]
    Policies --> Plugins["Combine User & Default Plugins"]
    CG --> RG["runGui()"]
    RG --> QS["QuickStartHandler"]
    QS --> Loop["Qt Event Loop (app->exec)"]
```
Sources: [src/gui/Gui.cc:283-305](), [src/gui/Gui.cc:328-335](), [src/gui/Gui.cc:489-620](), [src/gui/Gui.cc:633-668]()

## GuiRunner: ECM Synchronization

The `GuiRunner` class is the bridge between `gz-transport` and the GUI's local `EntityComponentManager`. Each world in simulation has a corresponding `GuiRunner` instance [src/gui/GuiRunner.cc:109-133]().

### State Synchronization
The `GuiRunner` maintains a GUI-side ECM that mirrors the server state. It subscribes to the `/world/<world_name>/state` topic [src/gui/GuiRunner.cc:135-136]().
*   **Initial State**: On startup, it calls `RequestState()` to fetch the full world state using a service request to the server [src/gui/GuiRunner.cc:152-153]().
*   **Periodic Updates**: Updates are received via `OnState` and processed in `OnStateQt` on the main GUI thread via `QMetaObject::invokeMethod` to ensure thread safety with Qt/QML components [src/gui/GuiRunner.cc:276-305]().
*   **Entity ID Offsets**: To prevent collisions between GUI-created entities and server entities, the GUI ECM uses an offset of `math::MAX_I32 / 2` [src/gui/GuiRunner.cc:128]().

**Title: GuiRunner State Synchronization**
```mermaid
sequenceDiagram
    participant Server as "Simulation Server"
    participant Transport as "gz-transport"
    participant Runner as "GuiRunner"
    participant ECM as "GUI ECM"

    Runner->>Transport: RequestState()
    Transport->>Server: /world/W/state (Service)
    Server-->>Runner: SerializedStepMap
    Note over Runner: QMetaObject::invokeMethod("OnStateQt")
    Runner->>ECM: SetState(msg.state())
    
    loop Every Simulation Step
        Server->>Transport: /world/W/state (Topic)
        Transport-->>Runner: OnState(msg)
        Runner->>ECM: SetState(msg.state())
    end
```
Sources: [src/gui/GuiRunner.cc:109-136](), [src/gui/GuiRunner.cc:276-305](), [src/gui/GuiRunner.hh:39-86]()

## GUI Plugin Discovery and Loading

GUI plugins are loaded based on a combination of default configurations and SDF-provided plugin tags.

1.  **Default Plugins**: The system parses `gui.config` via `parseDefaultPlugins` to identify mandatory plugins (e.g., Scene 3D, World Control) [src/gui/Gui.cc:56-82]().
2.  **SDF Plugins**: If the world SDF contains `<gui>` tags with plugins, these are merged with the defaults using `combineUserAndDefaultPlugins`. The system can be configured via `gz:policies` to either include or skip default plugins [src/gui/Gui.cc:84-128](), [src/gui/Gui.cc:131-165]().
3.  **Visual Plugins**: `GuiRunner` specifically handles "Visual Plugins" (systems that run on the GUI side for rendering effects) via the `VisualPlugins` event filter [src/gui/GuiRunner.cc:200-218]().

### Build System Support
The `gz_add_gui_plugin` CMake function in `src/gui/plugins/CMakeLists.txt` automates the creation of GUI plugins. It handles:
*   Qt MOC'ing for headers via `QT_WRAP_CPP` [src/gui/plugins/CMakeLists.txt:26]().
*   Resource compilation (`.qrc`) via `QT_ADD_RESOURCES` [src/gui/plugins/CMakeLists.txt:27]().
*   Installation to `GZ_SIM_GUI_PLUGIN_RELATIVE_INSTALL_DIR` [src/gui/plugins/CMakeLists.txt:127]().

Sources: [src/gui/Gui.cc:56-165](), [src/gui/plugins/CMakeLists.txt:19-53](), [src/gui/plugins/CMakeLists.txt:76-128]()

## GuiFileHandler: Saving Worlds

The `GuiFileHandler` allows users to save the current state of the simulation as an SDF file. This is exposed to QML via `Q_INVOKABLE` methods [src/gui/GuiFileHandler.hh:39-57]().

*   **Mechanism**: It calls the `/world/<world_name>/generate_world_sdf` service on the server to retrieve the current world state in SDFormat [src/gui/GuiFileHandler.cc:65-66]().
*   **Options**: It supports `expand_include_tags` (inlining all included models) and `save_fuel_model_version` through the `msgs::SdfGeneratorConfig` message [src/gui/GuiFileHandler.cc:70-74]().
*   **QML Integration**: `GazeboDrawer.qml` provides the UI for these actions, triggering `_GuiFileHandler.SaveWorldAs` from the "Save world" and "Save world as..." menu items [src/gui/resources/GazeboDrawer.qml:49-57](), [src/gui/resources/GazeboDrawer.qml:187]().

Sources: [src/gui/GuiFileHandler.cc:36-116](), [src/gui/GuiFileHandler.hh:39-57](), [src/gui/resources/GazeboDrawer.qml:175-241]()

## Quick-Start Dialog

The Quick-Start dialog is the first window shown if no world is specified at the command line. It is managed by the `QuickStartHandler` class [src/gui/QuickStartHandler.hh:41-84]().

*   **Capabilities**: It detects if a simulation server is already running by checking for the `/gazebo/worlds` service [src/gui/Gui.cc:360-370]().
*   **Information**: It provides the Gazebo distribution name (e.g., "Citadel", "Harmonic") and simulation version to the UI [src/gui/QuickStartHandler.cc:52-61]().
*   **Navigation**: It provides the path to installed example worlds via `WorldsPath()` [src/gui/QuickStartHandler.cc:39-44]().
*   **World Selection**: Users can select a world, which triggers `SetStartingWorld` to notify the application which SDF to load [src/gui/QuickStartHandler.cc:64-70]().

Sources: [src/gui/QuickStartHandler.cc:27-88](), [src/gui/QuickStartHandler.hh:41-84](), [src/gui/Gui.cc:633-668]()

## Summary of Key Functions and Classes

| Entity | Role | File |
| :--- | :--- | :--- |
| `createGui` | Main entry point for GUI setup, HiDPI scaling, and path management | [src/gui/Gui.cc:283]() |
| `GuiRunner` | Synchronizes server ECM to GUI ECM and drives GUI system updates | [src/gui/GuiRunner.cc:109]() |
| `GuiFileHandler` | Saves world state via transport service and SDF generation | [src/gui/GuiFileHandler.cc:36]() |
| `QuickStartHandler` | Manages the initial world selection dialog and distribution info | [src/gui/QuickStartHandler.cc:27]() |
| `PathManager` | Manages resource, plugin, and media search paths for the GUI | [src/gui/PathManager.cc]() |
| `gz_add_gui_plugin` | CMake function for building and installing GUI plugins | [src/gui/plugins/CMakeLists.txt:76]() |

Sources: [src/gui/Gui.cc:283-305](), [src/gui/GuiRunner.cc:109-133](), [src/gui/GuiFileHandler.cc:36-116](), [src/gui/QuickStartHandler.cc:27-88](), [src/gui/plugins/CMakeLists.txt:76-128]()

---

# Page: Component Inspector

# Component Inspector

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/gui/plugins/component_inspector/Boolean.qml](src/gui/plugins/component_inspector/Boolean.qml)
- [src/gui/plugins/component_inspector/ComponentInspector.cc](src/gui/plugins/component_inspector/ComponentInspector.cc)
- [src/gui/plugins/component_inspector/ComponentInspector.hh](src/gui/plugins/component_inspector/ComponentInspector.hh)
- [src/gui/plugins/component_inspector/ComponentInspector.qml](src/gui/plugins/component_inspector/ComponentInspector.qml)
- [src/gui/plugins/component_inspector/ComponentInspector.qrc](src/gui/plugins/component_inspector/ComponentInspector.qrc)
- [src/gui/plugins/component_inspector/ExpandingTypeHeader.qml](src/gui/plugins/component_inspector/ExpandingTypeHeader.qml)
- [src/gui/plugins/component_inspector/Float.qml](src/gui/plugins/component_inspector/Float.qml)
- [src/gui/plugins/component_inspector/Gravity.qml](src/gui/plugins/component_inspector/Gravity.qml)
- [src/gui/plugins/component_inspector/Integer.qml](src/gui/plugins/component_inspector/Integer.qml)
- [src/gui/plugins/component_inspector/Light.qml](src/gui/plugins/component_inspector/Light.qml)
- [src/gui/plugins/component_inspector/Material.qml](src/gui/plugins/component_inspector/Material.qml)
- [src/gui/plugins/component_inspector/Physics.qml](src/gui/plugins/component_inspector/Physics.qml)
- [src/gui/plugins/component_inspector/Pose3d.cc](src/gui/plugins/component_inspector/Pose3d.cc)
- [src/gui/plugins/component_inspector/Pose3d.hh](src/gui/plugins/component_inspector/Pose3d.hh)
- [src/gui/plugins/component_inspector/Pose3d.qml](src/gui/plugins/component_inspector/Pose3d.qml)
- [src/gui/plugins/component_inspector/SphericalCoordinates.qml](src/gui/plugins/component_inspector/SphericalCoordinates.qml)
- [src/gui/plugins/component_inspector/String.qml](src/gui/plugins/component_inspector/String.qml)
- [src/gui/plugins/component_inspector/SystemPluginInfo.cc](src/gui/plugins/component_inspector/SystemPluginInfo.cc)
- [src/gui/plugins/component_inspector/SystemPluginInfo.qml](src/gui/plugins/component_inspector/SystemPluginInfo.qml)
- [src/gui/plugins/component_inspector/TypeHeader.qml](src/gui/plugins/component_inspector/TypeHeader.qml)
- [src/gui/plugins/component_inspector/Types.hh](src/gui/plugins/component_inspector/Types.hh)
- [src/gui/plugins/component_inspector/Vector3d.qml](src/gui/plugins/component_inspector/Vector3d.qml)
- [src/gui/plugins/component_inspector_editor/Pose3d.qml](src/gui/plugins/component_inspector_editor/Pose3d.qml)

</details>



## Purpose and Scope

This page documents the **Component Inspector** GUI plugin, located in `src/gui/plugins/component_inspector/`. It is a `GuiSystem` that displays all ECS components attached to a selected simulation entity and allows the user to modify a subset of them by sending requests over `gz-transport`.

This page covers the C++ data model, the QML delegate dispatch mechanism, the editable component callbacks, and the system plugin management dialog. For information about the GUI plugin loading infrastructure that hosts this plugin, see [8.1](). For the entity tree that drives entity selection events consumed here, see [8.3]().

---

## Architecture Overview

The plugin bridges the server-side ECM (accessed via the `GuiSystem::Update` callback) to a QML `ListView` using a `QStandardItemModel` subclass. Each entry in the list corresponds to one component type on the inspected entity.

**Component Inspector: subsystem relationships**

```mermaid
graph TD
    subgraph "Server Process"
        ECM["EntityComponentManager"]
    end

    subgraph "GUI Process (ComponentInspector)"
        GuiSystem["ComponentInspector\n(GuiSystem::Update)"]
        PrivData["ComponentInspectorPrivate"]
        CModel["ComponentsModel\n(QStandardItemModel)"]
        Pose3dHandler["inspector::Pose3d"]
        InertialHandler["inspector::Inertial"]
        SysInfoHandler["inspector::SystemPluginInfo"]
        TransportNode["transport::Node"]
    end

    subgraph "QML Layer"
        QMLRoot["ComponentInspector.qml"]
        ListView["ListView\n(ComponentsModel)"]
        Delegates["QML Delegates\n(Pose3d, Vector3d, Boolean, …)"]
    end

    subgraph "gz-transport services"
        SetPhysics["/world/W/set_physics"]
        LightConfig["/world/W/light_config"]
        VisualConfig["/world/W/visual_config"]
        SpherCoord["/world/W/set_spherical_coordinates"]
        AddSystem["/world/W/entity/system/add"]
    end

    ECM -->|"ComponentTypes(entity)\n+ Component<T>(entity)"| GuiSystem
    GuiSystem --> PrivData
    PrivData --> CModel
    PrivData --> Pose3dHandler
    PrivData --> InertialHandler
    PrivData --> SysInfoHandler
    CModel -->|"context property\nComponentsModel"| QMLRoot
    QMLRoot --> ListView
    ListView -->|"delegateQml(model.dataType)"| Delegates
    GuiSystem -->|"Q_INVOKABLE callbacks"| TransportNode
    TransportNode --> SetPhysics
    TransportNode --> LightConfig
    TransportNode --> VisualConfig
    TransportNode --> SpherCoord
    TransportNode --> AddSystem
```

Sources: [src/gui/plugins/component_inspector/ComponentInspector.hh:96-148](), [src/gui/plugins/component_inspector/ComponentInspector.cc:96-149](), [src/gui/plugins/component_inspector/ComponentInspector.qml:74-112]()

---

## Class Structure

### `ComponentsModel`

[src/gui/plugins/component_inspector/ComponentInspector.hh:139-170]()

`ComponentsModel` extends `QStandardItemModel`. Each row in the model represents one component type present on the currently selected entity. It maintains an internal map from `ComponentTypeId` to `QStandardItem*` for O(1) lookup and update.

| Role ID | Role Name   | Description |
|---------|-------------|-------------|
| 100     | `typeName`  | Fully-qualified component type name (e.g. `gz.sim.components.WorldPose`) |
| 101     | `typeId`    | Numeric `ComponentTypeId` as a string |
| 102     | `shortName` | Human-readable name derived by splitting CamelCase (e.g. `World Pose`) |
| 103     | `dataType`  | String key used to select the QML delegate file (e.g. `"Pose3d"`) |
| 104     | `unit`      | Optional unit string for display (e.g. `"m/s"`, `"rad/s²"`) |
| 105     | `data`      | The actual payload; type varies by `dataType` |
| 106     | `entity`    | Entity ID as a string |

Methods:

- `AddComponentType(ComponentTypeId _typeId)` — inserts a new `QStandardItem` row if one does not already exist, returns the item [src/gui/plugins/component_inspector/ComponentInspector.hh:159-160]().
- `RemoveComponentType(ComponentTypeId _typeId)` — removes the row and erases from the internal map [src/gui/plugins/component_inspector/ComponentInspector.hh:164-165]().

Sources: [src/gui/plugins/component_inspector/ComponentInspector.hh:139-170](), [src/gui/plugins/component_inspector/ComponentInspector.cc:403-471]()

### `ComponentInspector`

[src/gui/plugins/component_inspector/ComponentInspector.hh:175-413]()

The main plugin class. It inherits `gz::sim::GuiSystem` and implements `LoadConfig` and `Update`.

| Q_PROPERTY      | C++ accessor pair                  | Notifier              |
|-----------------|------------------------------------|-----------------------|
| `entity`        | `GetEntity()` / `SetEntity()`      | `EntityChanged()`     |
| `type`          | `Type()` / `SetType()`             | `TypeChanged()`       |
| `locked`        | `Locked()` / `SetLocked()`         | `LockedChanged()`     |
| `paused`        | `Paused()` / `SetPaused()`         | `PausedChanged()`     |
| `nestedModel`   | `NestedModel()`                    | `NestedModelChanged()`|
| `systemNameList`| `SystemNameList()` / `SetSystemNameList()` | `SystemNameListChanged()` |

### `ComponentInspectorPrivate`

[src/gui/plugins/component_inspector/ComponentInspector.cc:98-148]()

The private implementation struct holds all mutable state:

- `componentsModel` — the `ComponentsModel` instance exposed to QML [src/gui/plugins/component_inspector/ComponentInspector.cc:101]().
- `entity`, `worldEntity` — currently inspected entity and the world entity [src/gui/plugins/component_inspector/ComponentInspector.cc:104-107]().
- `worldName`, `entityName` — cached names used when building transport service paths [src/gui/plugins/component_inspector/ComponentInspector.cc:110-113]().
- `type` — string like `"model"`, `"link"`, `"world"`, etc [src/gui/plugins/component_inspector/ComponentInspector.cc:116]().
- `locked`, `paused` — UI state flags [src/gui/plugins/component_inspector/ComponentInspector.cc:122-125]().
- `node` — `transport::Node` used for all outgoing service calls [src/gui/plugins/component_inspector/ComponentInspector.cc:128]().
- `updateViewCbs` — `std::map<ComponentTypeId, inspector::UpdateViewCb>` for externally registered update callbacks [src/gui/plugins/component_inspector/ComponentInspector.cc:131-132]().
- `inertial`, `pose3d`, `systemInfo` — sub-handlers for complex component types [src/gui/plugins/component_inspector/ComponentInspector.cc:135-141]().

Sources: [src/gui/plugins/component_inspector/ComponentInspector.cc:98-148]()

---

## Initialization (`LoadConfig`)

[src/gui/plugins/component_inspector/ComponentInspector.cc:485-502]()

During `LoadConfig`:

1. The plugin installs itself as a `QObject` event filter on `gz::gui::MainWindow` to intercept entity selection events.
2. `ComponentsModel` is exposed to QML via `Context()->setContextProperty("ComponentsModel", &dataPtr->componentsModel)`.
3. The three sub-handler objects — `inspector::Inertial`, `inspector::Pose3d`, and `inspector::SystemPluginInfo` — are constructed with a pointer to `this`, allowing them to call `AddUpdateViewCb` to register their own component-type callbacks.

---

## The Update Loop

`ComponentInspector::Update` is called every simulation step with the GUI-side `EntityComponentManager`.

**Update loop data flow**

```mermaid
flowchart TD
    A["ComponentInspector::Update\n(UpdateInfo, ECM)"] --> B{"paused?"}
    B -->|"yes"| Z["return early"]
    B -->|"no"| C["ECM.ComponentTypes(entity)"]
    C --> D["For each typeId in componentTypes"]
    D --> E{"type-marker\n(World, Model, Link…)?"}
    E -->|"yes"| F["SetType(…)\nset worldEntity, nestedModel"]
    E -->|"no"| G["AddComponentType(typeId)\nor retrieve existing item"]
    G --> H["setData(item, comp->Data())\nsetUnit(item, unit)"]
    H --> I["updateViewCbs[typeId](ecm, item)\n(if registered)"]
    D --> J["Remove items no longer\nin componentTypes"]
```

Sources: [src/gui/plugins/component_inspector/ComponentInspector.cc:505-960]()

The entity type (stored in `dataPtr->type`) is derived by checking for type-marker components such as `components::World`, `components::Model`, `components::Link`, etc. These are skipped from the item list itself — they only update the `type` property [src/gui/plugins/component_inspector/ComponentInspector.cc:550-600]().

---

## `setData` Template Specializations

The free function template `setData(QStandardItem*, const DataType&)` is specialized for each supported C++ type. It sets the `dataType` role (which drives delegate selection) and the `data` role on the item.

**`setData` specializations and their `dataType` strings**

```mermaid
graph LR
    subgraph "C++ type → dataType string"
        A["math::Vector3d"] --> A2["\"Vector3d\""]
        B["std::string"] --> B2["\"String\""]
        C["std::ostringstream"] --> C2["\"Raw\""]
        D["bool"] --> D2["\"Boolean\""]
        E["int"] --> E2["\"Integer\""]
        F["double"] --> F2["\"Float\""]
        G["sdf::Physics"] --> G2["\"Physics\""]
        H["sdf::Material"] --> H2["\"Material\""]
        I["math::SphericalCoordinates"] --> I2["\"SphericalCoordinates\""]
        J["msgs::Light"] --> J2["\"Light\""]
        K["math::Vector3d (gravity)"] --> K2["\"Gravity\""]
    end
```

The generic fallback [src/gui/plugins/component_inspector/ComponentInspector.hh:53-69]() uses `std::ostream` streaming if available, producing a `"String"` typed entry. If streaming is not available, a warning is logged.

Sources: [src/gui/plugins/component_inspector/ComponentInspector.hh:50-133](), [src/gui/plugins/component_inspector/ComponentInspector.cc:175-387]()

---

## QML Delegate Dispatch

`ComponentInspector.qml` contains a `ListView` backed by the `ComponentsModel` context property. Each row uses a `Loader` whose `source` is determined by:

```qml
function delegateQml(_model) {
  if (_model === null || _model.dataType == undefined)
    return 'NoData.qml'

  return _model.dataType + '.qml'
}
```

[src/gui/plugins/component_inspector/ComponentInspector.qml:74-79]()

All delegate QML files are compiled into the resource system under the `ComponentInspector/` prefix. The complete set is declared in `ComponentInspector.qrc`.

**`dataType` string → QML delegate file mapping**

| `dataType` string     | QML file                  | Read-only? | Notes |
|-----------------------|---------------------------|------------|-------|
| `Pose3d`              | `Pose3d.qml`              | Mostly     | Editable only for non-nested models [src/gui/plugins/component_inspector/Pose3d.qml:120-122]() |
| `Vector3d`            | `Vector3d.qml`            | Yes        | Display-only `GzVector3` [src/gui/plugins/component_inspector/Vector3d.qml:97-109]() |
| `Gravity`             | `Gravity.qml`             | No         | Editable `GzVector3`, calls `onGravity` |
| `Boolean`             | `Boolean.qml`             | Yes        | Switch widget, `enabled: false` [src/gui/plugins/component_inspector/Boolean.qml:68]() |
| `String`              | `String.qml`              | Yes        | Text label with tooltip [src/gui/plugins/component_inspector/String.qml:61-82]() |
| `Float`               | `Float.qml`               | Yes        | Respects `unit` role |
| `Integer`             | `Integer.qml`             | Yes        | Respects `unit` role |
| `Raw`                 | `String.qml` (effectively)| Yes        | Streamed output |
| `Light`               | `Light.qml`               | No         | Full light property editor [src/gui/plugins/component_inspector/Light.qml:97-124]() |
| `Inertial`            | `Inertial.qml`            | No         | Mass and inertia tensor |
| `Physics`             | `Physics.qml`             | No         | Step size and RTF |
| `Material`            | `Material.qml`            | No         | RGBA color pickers |
| `SphericalCoordinates`| `SphericalCoordinates.qml`| No         | Lat/lon/elevation/heading |
| `SystemPluginInfo`    | `SystemPluginInfo.qml`    | Display    | List of attached plugins |
| *(undefined)*         | `NoData.qml`              | Yes        | Fallback |

Sources: [src/gui/plugins/component_inspector/ComponentInspector.qrc:1-22](), [src/gui/plugins/component_inspector/ComponentInspector.qml:74-79](), [src/gui/plugins/component_inspector/Boolean.qml:1-111](), [src/gui/plugins/component_inspector/String.qml:1-89](), [src/gui/plugins/component_inspector/Pose3d.qml:1-169](), [src/gui/plugins/component_inspector/Vector3d.qml:1-118]()

---

## Q_INVOKABLE Callbacks and Transport Services

When a user edits a component value in the QML UI, the delegate calls a forwarding function defined in `ComponentInspector.qml`, which in turn calls a `Q_INVOKABLE` method on the C++ `ComponentInspector` object. Each method constructs a protobuf request and calls `dataPtr->node.Request(service, req, cb)`.

**Q_INVOKABLE methods and their transport service targets**

```mermaid
graph LR
    subgraph "QML delegate signals"
        G["Gravity.qml\nonGzVectorSet"]
        L["Light.qml\nsendLight()"]
        P["Physics.qml\nonPhysics"]
        M["Material.qml\nonMaterialColor"]
        S["SphericalCoordinates.qml\nonSphericalCoordinates"]
        Pose["Pose3d.qml\nsendPose() → _Pose3dImpl.OnPose"]
    end

    subgraph "ComponentInspector Q_INVOKABLE"
        OG["OnGravity(x, y, z)"]
        OL["OnLight(…23 params…)"]
        OP["OnPhysics(stepSize, rtf)"]
        OM["OnMaterialColor(…17 params…)"]
        OS["OnSphericalCoordinates(surface, lat, lon, elev, heading)"]
        OPose["inspector::Pose3d::OnPose(…)"]
    end

    subgraph "gz-transport services (msgs)"
        SvP["/world/W/set_physics\n(msgs::Physics)"]
        SvL["/world/W/light_config\n(msgs::Light)"]
        SvV["/world/W/visual_config\n(msgs::Visual)"]
        SvSC["/world/W/set_spherical_coordinates\n(msgs::SphericalCoordinates)"]
        SvPose["/world/W/set_pose\n(msgs::Pose)"]
    end

    G --> OG --> SvP
    L --> OL --> SvL
    P --> OP --> SvP
    M --> OM --> SvV
    S --> OS --> SvSC
    Pose --> OPose --> SvPose
```

Sources: [src/gui/plugins/component_inspector/ComponentInspector.cc:1059-1265](), [src/gui/plugins/component_inspector/ComponentInspector.hh:267-325](), [src/gui/plugins/component_inspector/ComponentInspector.qml:93-149]()

### Service Path Construction

Service paths are built at call time using the cached `worldName` [src/gui/plugins/component_inspector/ComponentInspector.cc:1115-1117]():

```
/world/<worldName>/set_physics
/world/<worldName>/light_config
/world/<worldName>/visual_config
/world/<worldName>/set_spherical_coordinates
```

Each path is validated through `transport::TopicUtils::AsValidTopic`. An empty result causes the call to abort with an error log [src/gui/plugins/component_inspector/ComponentInspector.cc:1119-1124]().

---

## Entity Selection

`ComponentInspector` implements `eventFilter` to respond to two `gz::gui` events:

- `gui::events::EntitiesSelected` — updates the inspected entity to `event->Data().front()` [src/gui/plugins/component_inspector/ComponentInspector.cc:970-985]().
- `gui::events::DeselectAllEntities` — resets the inspected entity to `worldEntity` [src/gui/plugins/component_inspector/ComponentInspector.cc:986-996]().

Both events are ignored while `locked == true`. When the entity changes, `componentsModel` is reconciled on the next `Update` call by adding new components and removing those no longer present.

---

## Lock and Pause Controls

The QML header bar provides two toggle buttons that bind to the `locked` and `paused` Q_PROPERTYs:

- **Lock** (`lockButton`) — when `locked == true`, selection events are ignored [src/gui/plugins/component_inspector/ComponentInspector.qml:202]().
- **Pause** (`pauseButton`) — when `paused == true`, the `Update` method returns early, freezing values [src/gui/plugins/component_inspector/ComponentInspector.qml:221]().

Sources: [src/gui/plugins/component_inspector/ComponentInspector.qml:184-223](), [src/gui/plugins/component_inspector/ComponentInspector.cc:507-510]()

---

## Adding System Plugins to Entities

A `+` button in the QML header opens `addSystemDialog` [src/gui/plugins/component_inspector/ComponentInspector.qml:226]().

**System plugin dialog flow**

```mermaid
sequenceDiagram
    participant QML as "ComponentInspector.qml"
    participant CPP as "ComponentInspector (C++)"
    participant Transport as "gz-transport"

    QML->>CPP: "QuerySystems()"
    Note over CPP: "Scans plugin search paths\nfor available system plugins"
    CPP-->>QML: "SystemNameListChanged()\n(populates filenameCB)"
    QML->>QML: "User selects filename,\noptional name + inner XML"
    QML->>CPP: "OnAddSystem(name, filename, innerxml)"
    CPP->>Transport: "Request /world/W/entity/system/add\n(msgs::EntityPlugin_V)"
    Transport-->>CPP: "msgs::Boolean response"
```

`OnAddSystem` [src/gui/plugins/component_inspector/ComponentInspector.cc:1270-1317]() constructs a `msgs::EntityPlugin_V` message and calls the `/world/<worldName>/entity/system/add` service.

Sources: [src/gui/plugins/component_inspector/ComponentInspector.qml:226-358](), [src/gui/plugins/component_inspector/ComponentInspector.hh:388-408]()

---

## Sub-Handlers: Pose3d, Inertial, SystemPluginInfo

Complex component types delegate to dedicated handler objects registered via `AddUpdateViewCb`.

```mermaid
graph TD
    CI["ComponentInspector"]
    CI -->|"constructs"| P3["inspector::Pose3d\n(Pose3d.hh/cc)"]
    CI -->|"constructs"| IN["inspector::Inertial\n(Inertial.hh/cc)"]
    CI -->|"constructs"| SI["inspector::SystemPluginInfo\n(SystemPluginInfo.hh/cc)"]

    P3 -->|"AddUpdateViewCb(WorldPose::typeId, …)"| CI
    P3 -->|"AddUpdateViewCb(Pose::typeId, …)"| CI
    IN -->|"AddUpdateViewCb(Inertial::typeId, …)"| CI
    SI -->|"AddUpdateViewCb(SystemPluginInfo::typeId, …)"| CI
```

Sources: [src/gui/plugins/component_inspector/ComponentInspector.cc:485-502](), [src/gui/plugins/component_inspector/ComponentInspector.cc:963-967]()

---

## Summary of Component Types Displayed

The following table lists the component types handled explicitly in `ComponentInspector::Update`.

| Component                          | `setData` type               | `dataType`             | Editable |
|------------------------------------|------------------------------|------------------------|----------|
| `components::AngularAcceleration`  | `math::Vector3d`             | `Vector3d`             | No       |
| `components::AngularVelocity`      | `math::Vector3d`             | `Vector3d`             | No       |
| `components::BatterySoC`           | `double`                     | `Float`                | No       |
| `components::CastShadows`          | `bool`                       | `Boolean`              | No       |
| `components::Gravity`              | custom (`Gravity` block)     | `Gravity`              | Yes      |
| `components::Light`                | `msgs::Light`                | `Light`                | Yes      |
| `components::Material`             | `sdf::Material`              | `Material`             | Yes      |
| `components::Physics`              | `sdf::Physics`               | `Physics`              | Yes      |
| `components::SphericalCoordinates` | `math::SphericalCoordinates` | `SphericalCoordinates` | Yes      |
| `components::WorldPose`            | via `inspector::Pose3d`      | `Pose3d`               | Partial  |
| `components::Inertial`             | via `inspector::Inertial`    | `Inertial`             | Yes      |
| `components::SystemPluginInfo`     | via `inspector::SystemPluginInfo` | `SystemPluginInfo` | Display  |

Sources: [src/gui/plugins/component_inspector/ComponentInspector.cc:613-942]()

---

# Page: Entity Tree and Scene Interaction

# Entity Tree and Scene Interaction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/worlds/empty_gui.sdf](examples/worlds/empty_gui.sdf)
- [examples/worlds/minimal_scene.sdf](examples/worlds/minimal_scene.sdf)
- [examples/worlds/video_record_dbl_pendulum.sdf](examples/worlds/video_record_dbl_pendulum.sdf)
- [examples/worlds/visualize_lidar.sdf](examples/worlds/visualize_lidar.sdf)
- [include/gz/sim/rendering/WrenchVisualizer.hh](include/gz/sim/rendering/WrenchVisualizer.hh)
- [src/gui/GuiEvents.cc](src/gui/GuiEvents.cc)
- [src/gui/GuiEvents_TEST.cc](src/gui/GuiEvents_TEST.cc)
- [src/gui/gui.config](src/gui/gui.config)
- [src/gui/plugins/align_tool/AlignTool.cc](src/gui/plugins/align_tool/AlignTool.cc)
- [src/gui/plugins/align_tool/AlignTool.hh](src/gui/plugins/align_tool/AlignTool.hh)
- [src/gui/plugins/align_tool/AlignTool.qml](src/gui/plugins/align_tool/AlignTool.qml)
- [src/gui/plugins/align_tool/AlignTool.qrc](src/gui/plugins/align_tool/AlignTool.qrc)
- [src/gui/plugins/align_tool/x_max.png](src/gui/plugins/align_tool/x_max.png)
- [src/gui/plugins/align_tool/x_min.png](src/gui/plugins/align_tool/x_min.png)
- [src/gui/plugins/align_tool/y_max.png](src/gui/plugins/align_tool/y_max.png)
- [src/gui/plugins/align_tool/y_min.png](src/gui/plugins/align_tool/y_min.png)
- [src/gui/plugins/align_tool/z_max.png](src/gui/plugins/align_tool/z_max.png)
- [src/gui/plugins/align_tool/z_min.png](src/gui/plugins/align_tool/z_min.png)
- [src/gui/plugins/apply_force_torque/ApplyForceTorque.cc](src/gui/plugins/apply_force_torque/ApplyForceTorque.cc)
- [src/gui/plugins/apply_force_torque/ApplyForceTorque.hh](src/gui/plugins/apply_force_torque/ApplyForceTorque.hh)
- [src/gui/plugins/apply_force_torque/ApplyForceTorque.qml](src/gui/plugins/apply_force_torque/ApplyForceTorque.qml)
- [src/gui/plugins/apply_force_torque/ApplyForceTorque.qrc](src/gui/plugins/apply_force_torque/ApplyForceTorque.qrc)
- [src/gui/plugins/apply_force_torque/CMakeLists.txt](src/gui/plugins/apply_force_torque/CMakeLists.txt)
- [src/gui/plugins/component_inspector_editor/ComponentInspectorEditor.cc](src/gui/plugins/component_inspector_editor/ComponentInspectorEditor.cc)
- [src/gui/plugins/component_inspector_editor/ComponentInspectorEditor.hh](src/gui/plugins/component_inspector_editor/ComponentInspectorEditor.hh)
- [src/gui/plugins/component_inspector_editor/ComponentInspectorEditor.qml](src/gui/plugins/component_inspector_editor/ComponentInspectorEditor.qml)
- [src/gui/plugins/component_inspector_editor/JointType.hh](src/gui/plugins/component_inspector_editor/JointType.hh)
- [src/gui/plugins/entity_context_menu/EntityContextMenuPlugin.cc](src/gui/plugins/entity_context_menu/EntityContextMenuPlugin.cc)
- [src/gui/plugins/entity_context_menu/EntityContextMenuPlugin.hh](src/gui/plugins/entity_context_menu/EntityContextMenuPlugin.hh)
- [src/gui/plugins/entity_context_menu/EntityContextMenuPlugin.qml](src/gui/plugins/entity_context_menu/EntityContextMenuPlugin.qml)
- [src/gui/plugins/entity_tree/EntityTree.cc](src/gui/plugins/entity_tree/EntityTree.cc)
- [src/gui/plugins/entity_tree/EntityTree.hh](src/gui/plugins/entity_tree/EntityTree.hh)
- [src/gui/plugins/entity_tree/EntityTree.qml](src/gui/plugins/entity_tree/EntityTree.qml)
- [src/gui/plugins/global_illumination_civct/CMakeLists.txt](src/gui/plugins/global_illumination_civct/CMakeLists.txt)
- [src/gui/plugins/global_illumination_civct/CiVctCascadePrivate.cc](src/gui/plugins/global_illumination_civct/CiVctCascadePrivate.cc)
- [src/gui/plugins/global_illumination_civct/CiVctCascadePrivate.hh](src/gui/plugins/global_illumination_civct/CiVctCascadePrivate.hh)
- [src/gui/plugins/global_illumination_civct/CiVctCascadePrivate.qml](src/gui/plugins/global_illumination_civct/CiVctCascadePrivate.qml)
- [src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.cc](src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.cc)
- [src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.hh](src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.hh)
- [src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.qml](src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.qml)
- [src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.qrc](src/gui/plugins/global_illumination_civct/GlobalIlluminationCiVct.qrc)
- [src/gui/plugins/global_illumination_civct/Tsa.hh](src/gui/plugins/global_illumination_civct/Tsa.hh)
- [src/gui/plugins/global_illumination_vct/CMakeLists.txt](src/gui/plugins/global_illumination_vct/CMakeLists.txt)
- [src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.cc](src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.cc)
- [src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.hh](src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.hh)
- [src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.qml](src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.qml)
- [src/gui/plugins/modules/EntityContextMenu.cc](src/gui/plugins/modules/EntityContextMenu.cc)
- [src/gui/plugins/modules/EntityContextMenu.hh](src/gui/plugins/modules/EntityContextMenu.hh)
- [src/gui/plugins/modules/EntityContextMenu.qml](src/gui/plugins/modules/EntityContextMenu.qml)
- [src/gui/plugins/modules/TypeIcon.qml](src/gui/plugins/modules/TypeIcon.qml)
- [src/gui/plugins/mouse_drag/CMakeLists.txt](src/gui/plugins/mouse_drag/CMakeLists.txt)
- [src/gui/plugins/mouse_drag/MouseDrag.cc](src/gui/plugins/mouse_drag/MouseDrag.cc)
- [src/gui/plugins/mouse_drag/MouseDrag.hh](src/gui/plugins/mouse_drag/MouseDrag.hh)
- [src/gui/plugins/mouse_drag/MouseDrag.qml](src/gui/plugins/mouse_drag/MouseDrag.qml)
- [src/gui/plugins/mouse_drag/MouseDrag.qrc](src/gui/plugins/mouse_drag/MouseDrag.qrc)
- [src/gui/plugins/resource_spawner/CMakeLists.txt](src/gui/plugins/resource_spawner/CMakeLists.txt)
- [src/gui/plugins/resource_spawner/CloudDownload.png](src/gui/plugins/resource_spawner/CloudDownload.png)
- [src/gui/plugins/resource_spawner/DownloadToUse.png](src/gui/plugins/resource_spawner/DownloadToUse.png)
- [src/gui/plugins/resource_spawner/NoThumbnail.png](src/gui/plugins/resource_spawner/NoThumbnail.png)
- [src/gui/plugins/resource_spawner/ResourceSpawner.cc](src/gui/plugins/resource_spawner/ResourceSpawner.cc)
- [src/gui/plugins/resource_spawner/ResourceSpawner.hh](src/gui/plugins/resource_spawner/ResourceSpawner.hh)
- [src/gui/plugins/resource_spawner/ResourceSpawner.qml](src/gui/plugins/resource_spawner/ResourceSpawner.qml)
- [src/gui/plugins/resource_spawner/ResourceSpawner.qrc](src/gui/plugins/resource_spawner/ResourceSpawner.qrc)
- [src/gui/plugins/resource_spawner/folder_closed.png](src/gui/plugins/resource_spawner/folder_closed.png)
- [src/gui/plugins/resource_spawner/folder_open.png](src/gui/plugins/resource_spawner/folder_open.png)
- [src/gui/plugins/scene_manager/CMakeLists.txt](src/gui/plugins/scene_manager/CMakeLists.txt)
- [src/gui/plugins/scene_manager/GzSceneManager.cc](src/gui/plugins/scene_manager/GzSceneManager.cc)
- [src/gui/plugins/scene_manager/GzSceneManager.hh](src/gui/plugins/scene_manager/GzSceneManager.hh)
- [src/gui/plugins/scene_manager/GzSceneManager.qml](src/gui/plugins/scene_manager/GzSceneManager.qml)
- [src/gui/plugins/scene_manager/GzSceneManager.qrc](src/gui/plugins/scene_manager/GzSceneManager.qrc)
- [src/gui/plugins/select_entities/SelectEntities.cc](src/gui/plugins/select_entities/SelectEntities.cc)
- [src/gui/plugins/select_entities/SelectEntities.qml](src/gui/plugins/select_entities/SelectEntities.qml)
- [src/gui/plugins/spawn/Spawn.cc](src/gui/plugins/spawn/Spawn.cc)
- [src/gui/plugins/spawn/Spawn.hh](src/gui/plugins/spawn/Spawn.hh)
- [src/gui/plugins/transform_control/CMakeLists.txt](src/gui/plugins/transform_control/CMakeLists.txt)
- [src/gui/plugins/transform_control/TransformControl.cc](src/gui/plugins/transform_control/TransformControl.cc)
- [src/gui/plugins/transform_control/TransformControl.hh](src/gui/plugins/transform_control/TransformControl.hh)
- [src/gui/plugins/transform_control/TransformControl.qml](src/gui/plugins/transform_control/TransformControl.qml)
- [src/gui/plugins/transform_control/TransformControl.qrc](src/gui/plugins/transform_control/TransformControl.qrc)
- [src/gui/plugins/transform_control/snap.png](src/gui/plugins/transform_control/snap.png)
- [src/gui/plugins/transform_control/snap_to_grid.png](src/gui/plugins/transform_control/snap_to_grid.png)
- [src/gui/plugins/video_recorder/CMakeLists.txt](src/gui/plugins/video_recorder/CMakeLists.txt)
- [src/gui/plugins/video_recorder/VideoRecorder.cc](src/gui/plugins/video_recorder/VideoRecorder.cc)
- [src/gui/plugins/video_recorder/VideoRecorder.hh](src/gui/plugins/video_recorder/VideoRecorder.hh)
- [src/gui/plugins/video_recorder/VideoRecorder.qml](src/gui/plugins/video_recorder/VideoRecorder.qml)
- [src/gui/plugins/video_recorder/VideoRecorder.qrc](src/gui/plugins/video_recorder/VideoRecorder.qrc)
- [src/gui/plugins/video_recorder/video_camera.svg](src/gui/plugins/video_recorder/video_camera.svg)
- [src/gui/plugins/view_angle/CMakeLists.txt](src/gui/plugins/view_angle/CMakeLists.txt)
- [src/gui/plugins/view_angle/ViewAngle.cc](src/gui/plugins/view_angle/ViewAngle.cc)
- [src/gui/plugins/view_angle/ViewAngle.hh](src/gui/plugins/view_angle/ViewAngle.hh)
- [src/gui/plugins/view_angle/ViewAngle.qml](src/gui/plugins/view_angle/ViewAngle.qml)
- [src/gui/plugins/view_angle/ViewAngle.qrc](src/gui/plugins/view_angle/ViewAngle.qrc)
- [src/gui/plugins/visualization_capabilities/VisualizationCapabilities.cc](src/gui/plugins/visualization_capabilities/VisualizationCapabilities.cc)
- [src/gui/plugins/visualization_capabilities/VisualizationCapabilities.qml](src/gui/plugins/visualization_capabilities/VisualizationCapabilities.qml)
- [src/gui/plugins/visualize_lidar/CMakeLists.txt](src/gui/plugins/visualize_lidar/CMakeLists.txt)
- [src/gui/plugins/visualize_lidar/VisualizeLidar.cc](src/gui/plugins/visualize_lidar/VisualizeLidar.cc)
- [src/gui/plugins/visualize_lidar/VisualizeLidar.hh](src/gui/plugins/visualize_lidar/VisualizeLidar.hh)
- [src/gui/plugins/visualize_lidar/VisualizeLidar.qml](src/gui/plugins/visualize_lidar/VisualizeLidar.qml)
- [src/gui/plugins/visualize_lidar/VisualizeLidar.qrc](src/gui/plugins/visualize_lidar/VisualizeLidar.qrc)
- [src/rendering/WrenchVisualizer.cc](src/rendering/WrenchVisualizer.cc)
- [src/systems/apply_link_wrench/ApplyLinkWrench.cc](src/systems/apply_link_wrench/ApplyLinkWrench.cc)
- [test/performance/README.md](test/performance/README.md)
- [test/performance/sdf_runner.cc](test/performance/sdf_runner.cc)
- [tutorials/files/move_camera_to_model/box_20.png](tutorials/files/move_camera_to_model/box_20.png)
- [tutorials/files/move_camera_to_model/box_5.png](tutorials/files/move_camera_to_model/box_5.png)
- [tutorials/files/move_camera_to_model/move_to_model.gif](tutorials/files/move_camera_to_model/move_to_model.gif)
- [tutorials/files/pause_run_simulation/gui_pause_run.png](tutorials/files/pause_run_simulation/gui_pause_run.png)
- [tutorials/move_camera_to_model.md](tutorials/move_camera_to_model.md)

</details>



## Purpose and Scope

This page documents the **Entity Tree** GUI plugin and related scene interaction components. The Entity Tree provides a hierarchical display of all entities in the simulation world (models, links, joints, visuals, lights, sensors) and enables user interaction. It coordinates with the **EntityContextMenu** for entity manipulation and several other interaction plugins like **TransformControl**, **AlignTool**, and **ViewAngle**.

This page covers:
- The `EntityTree` GUI plugin architecture and hierarchy synchronization.
- The `EntityContextMenu` for performing actions on entities via transport services.
- Coordination via GUI events (`EntitiesSelected`, `DeselectAllEntities`).
- Scene interaction plugins: `TransformControl`, `AlignTool`, `ViewAngle`, `VisualizationCapabilities`, `VideoRecorder`, and `GlobalIlluminationVct`.

## Plugin Architecture

The Entity Tree plugin synchronizes the Entity-Component Manager (ECM) state with a Qt-based tree view.

### Component Relationship Diagram
This diagram maps the high-level interaction systems to their specific C++ and QML implementation files.

```mermaid
graph TB
    subgraph "Entity Tree Plugin"
        EntityTree["EntityTree (GuiSystem)<br/>src/gui/plugins/entity_tree/EntityTree.cc"]
        TreeModel["TreeModel (QStandardItemModel)<br/>src/gui/plugins/entity_tree/EntityTree.cc"]
        QML["EntityTree.qml"]
    end
    
    subgraph "Interaction Modules"
        ContextMenu["EntityContextMenu<br/>src/gui/plugins/modules/EntityContextMenu.cc"]
        Transform["TransformControl<br/>src/gui/plugins/transform_control/TransformControl.cc"]
        Align["AlignTool<br/>src/gui/plugins/align_tool/AlignTool.cc"]
        ViewAngle["ViewAngle<br/>src/gui/plugins/view_angle/ViewAngle.cc"]
    end
    
    subgraph "Data & Events"
        ECM["EntityComponentManager"]
        GuiEvents["GuiEvents (EntitiesSelected)"]
    end
    
    ECM --> |"Update() loop"| EntityTree
    EntityTree --> |"Queued Connection"| TreeModel
    TreeModel --> |"Data Binding"| QML
    QML --> |"User Selection"| EntityTree
    EntityTree --> |"Emit event"| GuiEvents
    
    GuiEvents --> |"Filter event"| Transform
    GuiEvents --> |"Filter event"| Align
    QML --> |"Right-Click"| ContextMenu
```

**Sources:** [src/gui/plugins/entity_tree/EntityTree.hh:110-149](), [src/gui/plugins/entity_tree/EntityTree.cc:58-78](), [src/gui/plugins/modules/EntityContextMenu.cc:128-175]()

### TreeModel Class
The `TreeModel` extends `QStandardItemModel` to map simulation entities to UI items. It maintains a `std::map<Entity, QStandardItem *>` for O(1) lookups during updates.

| Function | Role |
| :--- | :--- |
| `AddEntity` | Adds entity to tree; if parent is missing, stores in `pendingEntities`. |
| `RemoveEntity` | Removes entity and recursively removes all children from the map. |
| `EntityType` | Checks components (Model, Link, Joint, etc.) to return a string type. |

**Sources:** [src/gui/plugins/entity_tree/EntityTree.hh:35-104](), [src/gui/plugins/entity_tree/EntityTree.cc:137-242]()

## Entity Hierarchy and Synchronization

The `EntityTree` plugin implements `Update` to reflect ECM changes in the UI. It uses `QMetaObject::invokeMethod` with `Qt::QueuedConnection` to safely update the UI thread from the ECM thread.

### Hierarchy Logic
- **World Entity**: Entities whose parent is the World entity are added as top-level items in the tree [src/gui/plugins/entity_tree/EntityTree.cc:151-154]().
- **Pending Entities**: If a child entity is discovered before its parent (due to component update ordering), it is queued in `pendingEntities` and attached once the parent arrives [src/gui/plugins/entity_tree/EntityTree.cc:165-170]().

### Type Detection
Entity types are resolved in the `entityType` helper function by checking for specific components:
- `components::Model` -> "model" [src/gui/plugins/entity_tree/EntityTree.cc:88-89]()
- `components::Link` -> "link" [src/gui/plugins/entity_tree/EntityTree.cc:91-92]()
- `components::Visual` -> "visual" [src/gui/plugins/entity_tree/EntityTree.cc:100-101]()
- `components::Collision` -> "collision" [src/gui/plugins/entity_tree/EntityTree.cc:97-98]()
- `components::Sensor` -> "sensor" [src/gui/plugins/entity_tree/EntityTree.cc:113-114]()

## Entity Context Menu

The `EntityContextMenu` provides a unified interface for entity-specific actions via `gz-transport`.

### Transport Services
The context menu interacts with simulation systems through the following advertised and subscribed topics:

| Action | Service / Topic | Message Type |
| :--- | :--- | :--- |
| Move To | `/gui/move_to` | `gz::msgs::Entity` |
| Follow | `/gui/track` | `gz::msgs::CameraTrack` |
| Remove | `/world/<name>/remove` | `gz::msgs::Entity` |
| View Mode | `/gui/view/<mode>` | `gz::msgs::StringMsg` |

**Sources:** [src/gui/plugins/modules/EntityContextMenu.cc:138-175](), [src/gui/plugins/modules/EntityContextMenu.cc:218-220]()

### Tracking State
The menu subscribes to `/gui/currently_tracked` to toggle the "Following" state in the UI [src/gui/plugins/modules/EntityContextMenu.cc:131-133]().

## Scene Interaction Plugins

### Transform Control
The `TransformControl` plugin manages 3D transformation gizmos.
- **Gizmo Logic**: Uses `rendering::TransformController` to handle mouse interactions [src/gui/plugins/transform_control/TransformControl.cc:127-128]().
- **Snapping**: Implements `SnapValue` and `SnapPoint` to align transformations to grid intervals [src/gui/plugins/transform_control/TransformControl.cc:69-86]().
- **Modes**: Supports `TM_TRANSLATION`, `TM_ROTATION`, and `TM_SCALE` [src/gui/plugins/transform_control/TransformControl.cc:118-121]().

### Align Tool
The `AlignTool` allows aligning multiple selected entities along X, Y, or Z axes [src/gui/plugins/align_tool/AlignTool.cc:67-68]().
- **Reference**: Can align to the `first` or `last` selected entity [src/gui/plugins/align_tool/AlignTool.cc:221-228]().
- **Configuration**: Supports `ALIGN_MIN`, `ALIGN_MID`, and `ALIGN_MAX` configurations [src/gui/plugins/align_tool/AlignTool.cc:155-166]().

### View Angle
Provides preset camera orientations and view control settings.
- **Preset Angles**: Handles Top, Home, Left, Front, Right, Back, and Bottom views via `OnAngleMode` [src/gui/plugins/view_angle/ViewAngle.qml:44-191]().
- **Projection**: Toggles between `Orbit` and `Orthographic` view controls [src/gui/plugins/view_angle/ViewAngle.qml:195-208]().
- **Clipping**: Allows adjustment of Near and Far clipping distances [src/gui/plugins/view_angle/ViewAngle.cc:185-189]().

### Visualization Capabilities
Handles complex rendering toggles for debugging.
- **Wireframes**: Toggles wireframe mode for specific visual entities [src/gui/plugins/visualization_capabilities/VisualizationCapabilities.cc:191-192]().
- **Inertia/COM**: Dynamically creates `InertiaVisual` and `COMVisual` objects based on `components::Inertial` data [src/gui/plugins/visualization_capabilities/VisualizationCapabilities.cc:139-142]().
- **Collisions**: Generates visuals representing collision geometry [src/gui/plugins/visualization_capabilities/VisualizationCapabilities.cc:155-158]().

### Video Recorder
Captures video from the user camera in the rendering thread.
- **Encoder**: Uses `common::VideoEncoder` to process frames [src/gui/plugins/video_recorder/VideoRecorder.cc:65]().
- **Lockstep**: Optionally synchronizes GUI rendering with simulation time during recording [src/gui/plugins/video_recorder/VideoRecorder.cc:81]().
- **Stats**: Publishes recording duration to `/gui/record_video/stats` [src/gui/plugins/video_recorder/VideoRecorder.cc:93]().

### Global Illumination VCT
Manages Voxel Cone Tracing for global illumination in the scene.
- **Configuration**: Allows setting `resolution`, `bounceCount`, `highQuality`, and `anisotropic` parameters [src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.cc:98-110]().
- **Debug Mode**: Provides visualization modes like `DVM_None`, `DVM_VoxelOpacity`, and `DVM_VoxelLighting` [src/gui/plugins/global_illumination_vct/GlobalIlluminationVct.cc:119-122]().

## GUI Event Coordination

Interaction between plugins is primarily handled via the `gz::gui::events` and `gz::sim::gui::events` systems.

### Event Flow Diagram
This diagram shows how a user interaction in the 3D scene propagates to the Entity Tree and other plugins.

```mermaid
sequenceDiagram
    participant User
    participant Scene as 3D Scene
    participant ET as EntityTree
    participant CI as ComponentInspector
    
    User->>Scene: Clicks Model
    Scene->>Scene: Identifies Entity ID
    Scene->>ET: Emit EntitiesSelected(ID)
    ET->>ET: eventFilter() catches kType
    ET->>ET: QML selectFromCpp(ID)
    ET->>ET: Highlights row in TreeView
    
    Scene->>CI: Emit EntitiesSelected(ID)
    CI->>CI: Loads components for ID
```

**Key Events:**
- `gui::events::EntitiesSelected`: Broadcasts a list of selected entities [src/gui/plugins/view_angle/ViewAngle.cc:202-208]().
- `gui::events::DeselectAllEntities`: Clears the current selection across all plugins [src/gui/plugins/align_tool/AlignTool.cc:108-111]().
- `gui::events::Render`: Triggered every frame to allow plugins to perform rendering thread calls [src/gui/plugins/transform_control/TransformControl.cc:201-203]().

**Sources:** [src/gui/plugins/entity_tree/EntityTree.cc:539-557](), [src/gui/plugins/transform_control/TransformControl.cc:201-203](), [src/gui/plugins/view_angle/ViewAngle.cc:178-200]()

## Entity Creation and Spawning

The `EntityTree` allows inserting primitives and meshes.
- **Primitives**: Inserts "box", "capsule", "cone", "cylinder", "ellipsoid", or "sphere" [src/gui/plugins/entity_tree/EntityTree.qml:187-239]().
- **Mesh Loading**: Opens a `FileDialog` for supported formats (.dae, .fbx, .obj, etc.) and calls `OnLoadMesh` [src/gui/plugins/entity_tree/EntityTree.qml:164-173]().
- **Implementation**: `OnInsertEntity` generates an SDF string and uses `gui::events::SpawnFromDescription` to request the server to create the entity [src/gui/plugins/entity_tree/EntityTree.cc:487-536]().

**Sources:** [src/gui/plugins/entity_tree/EntityTree.cc:487-536](), [src/gui/plugins/entity_tree/EntityTree.qml:164-173]()

---

# Page: Creating GUI Plugins

# Creating GUI Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/plugin/command_actor/CMakeLists.txt](examples/plugin/command_actor/CMakeLists.txt)
- [examples/plugin/custom_component/CMakeLists.txt](examples/plugin/custom_component/CMakeLists.txt)
- [examples/plugin/custom_sensor_system/CMakeLists.txt](examples/plugin/custom_sensor_system/CMakeLists.txt)
- [examples/plugin/gui_system_plugin/CMakeLists.txt](examples/plugin/gui_system_plugin/CMakeLists.txt)
- [examples/plugin/hello_world/CMakeLists.txt](examples/plugin/hello_world/CMakeLists.txt)
- [examples/plugin/rendering_plugins/CMakeLists.txt](examples/plugin/rendering_plugins/CMakeLists.txt)
- [examples/plugin/system_plugin/CMakeLists.txt](examples/plugin/system_plugin/CMakeLists.txt)
- [examples/standalone/custom_server/CMakeLists.txt](examples/standalone/custom_server/CMakeLists.txt)
- [examples/standalone/each_performance/CMakeLists.txt](examples/standalone/each_performance/CMakeLists.txt)
- [examples/standalone/external_ecm/CMakeLists.txt](examples/standalone/external_ecm/CMakeLists.txt)
- [examples/standalone/gtest_setup/CMakeLists.txt](examples/standalone/gtest_setup/CMakeLists.txt)
- [examples/standalone/light_control/CMakeLists.txt](examples/standalone/light_control/CMakeLists.txt)
- [examples/standalone/multi_lrauv_race/CMakeLists.txt](examples/standalone/multi_lrauv_race/CMakeLists.txt)
- [src/gui/CMakeLists.txt](src/gui/CMakeLists.txt)
- [src/gui/Gui.cc](src/gui/Gui.cc)
- [src/gui/GuiFileHandler.hh](src/gui/GuiFileHandler.hh)
- [src/gui/GuiRunner.cc](src/gui/GuiRunner.cc)
- [src/gui/GuiRunner.hh](src/gui/GuiRunner.hh)
- [src/gui/plugins/CMakeLists.txt](src/gui/plugins/CMakeLists.txt)

</details>



This page is a guide for implementing custom GUI plugins for gz-sim. It covers the `GuiSystem` interface, the `gz_add_gui_plugin` and `gz_add_gui_library` CMake functions, QML/C++ integration patterns, how plugins access simulation state through `GuiRunner`, and the overall plugin lifecycle.

For a description of how the GUI application and `GuiRunner` work at a system level, see page **8.1**. For documentation of specific built-in GUI plugins such as `ComponentInspector` and `EntityTree`, see pages **8.2** and **8.3**. For writing server-side system plugins (which run in the simulation process rather than the GUI process), see page **7.7**.

---

## GUI Plugin Architecture Overview

GUI plugins run in the **GUI process**, separate from the simulation server. They receive simulation state updates from the server through the `GuiRunner`, which subscribes to `/world/<world_name>/state` via `gz-transport` and maintains a GUI-side `EntityComponentManager`. The `GuiRunner` then calls each loaded `GuiSystem`'s `Update()` method on every state cycle.

**GUI Plugin Lifecycle**

```mermaid
sequenceDiagram
    participant Server as "Server Process"
    participant GR as "gz::sim::GuiRunner"
    participant App as "gz::gui::Application"
    participant Plugin as "gz::sim::GuiSystem (your plugin)"

    Server->>GR: "Publishes /world/W/state (SerializedStepMap)"
    GR->>GR: "OnStateQt(): ecm.SetState()"
    GR->>GR: "UpdatePlugins()"
    GR->>App: "findChildren<GuiSystem*>()"
    App-->>GR: "list of loaded plugins"
    GR->>Plugin: "Update(updateInfo, ecm)"
    Plugin->>Plugin: "Read ECM, emit signals to QML"
    Plugin->>Server: "(optional) gz-transport service call"
```

Sources: [src/gui/GuiRunner.cc:135-157](), [src/gui/GuiRunner.cc:295-323]()

---

## The `GuiSystem` Interface

A `gz-sim` GUI plugin implements the `gz::sim::GuiSystem` interface. `GuiSystem` inherits from `gz::gui::Plugin`, which itself inherits from `QObject`. This means it participates in both the Qt object tree and the `gz-gui` plugin system.

| Class | Role |
|---|---|
| `gz::gui::Plugin` | Base class for all `gz-gui` plugins; handles QML loading, plugin configuration |
| `gz::sim::GuiSystem` | Adds `Update(const UpdateInfo &, EntityComponentManager &)` called each state cycle |
| `QObject` | Required ancestor for Qt signals/slots and `findChildren` discovery |

The single method to implement is:

```cpp
virtual void Update(const UpdateInfo &_info, EntityComponentManager &_ecm) = 0;
```

`_info` carries simulation time and step information. `_ecm` is the GUI-side ECM, populated from server state snapshots. It supports the same query API as the server ECM (e.g. `Each<>`, `Component<>`) but is read-only by convention — state changes are typically sent back to the server via `gz-transport` service calls.

`GuiRunner` discovers all loaded `GuiSystem` instances using Qt's `findChildren<GuiSystem *>()` mechanism on the `gz::gui::Application` object. This means no explicit registration with `GuiRunner` is needed beyond loading the plugin into the application.

Sources: [src/gui/GuiRunner.cc:309-323](), [src/gui/CMakeLists.txt:29-31]()

---

## CMake Setup

Two CMake functions are defined in `src/gui/plugins/CMakeLists.txt` for building GUI components.

### `gz_add_gui_library`

Defined at [src/gui/plugins/CMakeLists.txt:19-53](). Creates a shared library suitable for use as a supporting library (not a top-level loadable plugin on its own).

**Parameters:**

| Parameter | Description |
|---|---|
| `library_name` | Name of the CMake target and output library |
| `SOURCES` | C++ source files |
| `QT_HEADERS` | Qt headers that require MOC processing (`QT_WRAP_CPP` is called automatically) |
| `PUBLIC_LINK_LIBS` | Libraries linked publicly |
| `PRIVATE_LINK_LIBS` | Libraries linked privately |

Automatically links against:
- `${PROJECT_LIBRARY_TARGET_NAME}` (the main `gz-sim` library)
- `TINYXML2::TINYXML2`
- `gz-sim-gui` (privately)

It also calls `QT_ADD_RESOURCES(${library_name}_RCC ${library_name}.qrc)` — every library target must have a matching `.qrc` resource file.

### `gz_add_gui_plugin`

Defined at [src/gui/plugins/CMakeLists.txt:76-128](). This is the primary function for creating a loadable GUI plugin. It calls `gz_add_gui_library` internally and additionally:

- Links `gz-plugin::register` (required for the `GZ_ADD_PLUGIN` macro)
- Optionally builds unit tests from `TEST_SOURCES`
- **Installs the plugin** to the relative plugin install directory `GZ_SIM_GUI_PLUGIN_RELATIVE_INSTALL_DIR`.

**Example CMakeLists.txt for a plugin:**

```cmake
gz_add_gui_plugin(MyPlugin
  SOURCES
    MyPlugin.cc
  QT_HEADERS
    MyPlugin.hh
  PUBLIC_LINK_LIBS
    gz-transport::gz-transport
)
```

Sources: [src/gui/plugins/CMakeLists.txt:19-128](), [examples/plugin/gui_system_plugin/CMakeLists.txt:11-24]()

---

## Plugin File Structure

Each plugin consists of at minimum:

| File | Purpose |
|---|---|
| `MyPlugin.hh` | Class declaration; must include `Q_OBJECT` macro |
| `MyPlugin.cc` | Class implementation, `GZ_ADD_PLUGIN` registration |
| `MyPlugin.qrc` | Qt resource file listing QML files |
| `MyPlugin.qml` | QML UI definition |

**`MyPlugin.cc` — plugin registration:**

```cpp
#include <gz/plugin/Register.hh>
GZ_ADD_PLUGIN(gz::sim::gui::MyPlugin,
              gz::gui::Plugin)
```

`GZ_ADD_PLUGIN` is from `gz-plugin` and makes the plugin discoverable by the `gz-plugin` loader. The second argument is `gz::gui::Plugin`, the abstract base that `gz-gui` loads.

Sources: [src/gui/plugins/CMakeLists.txt:102](), [src/gui/CMakeLists.txt:29-31]()

---

## QML/C++ Integration Patterns

Qt's model-view architecture connects C++ plugin logic to QML UI. The following patterns appear throughout the built-in plugins.

**Code-entity diagram for QML/C++ bridge:**

```mermaid
graph TD
    subgraph "C++ (MyPlugin.cc)"
        Prop["Q_PROPERTY(...)"]
        Invok["Q_INVOKABLE void myMethod()"]
        Sig["signals: void mySignal()"]
        Update["Update(UpdateInfo, ECM)"]
    end

    subgraph "QML (MyPlugin.qml)"
        Binding["property binding: plugin.myProperty"]
        Call["onClicked: MyPlugin.myMethod()"]
        Conn["Connections { onMySignal: ... }"]
    end

    Update -->|"emit signal or setProperty"| Sig
    Sig --> Conn
    Prop --> Binding
    Invok --> Call
```

### Exposing Properties to QML

```cpp
Q_PROPERTY(QString status READ Status NOTIFY StatusChanged)
```

Qt's MOC system generates the glue. The property is accessible in QML as `MyPlugin.status`.

### Q_INVOKABLE Methods

Methods declared `Q_INVOKABLE` can be called directly from QML event handlers. They are the standard way for QML to trigger C++ logic, such as sending a `gz-transport` service call.

Sources: [src/gui/CMakeLists.txt:22-31](), [src/gui/plugins/CMakeLists.txt:26-27]()

---

## Accessing Simulation State

### Reading from the ECM

`GuiRunner` maintains a GUI-side `EntityComponentManager`. Each time a new `SerializedStepMap` arrives from the server, it updates the ECM and then invokes `Update(updateInfo, ecm)` on all loaded `GuiSystem` plugins.

Within `Update()`, you can use standard ECM query methods:

```cpp
_ecm.Each<components::Name, components::Pose>(
  [](const Entity &_entity,
     const components::Name *_name,
     const components::Pose *_pose) -> bool
  {
    // inspect entities
    return true;
  });
```

ECM mutations made inside `Update()` are **local to the GUI process**. They do not propagate to the server automatically. `GuiRunner` sets an entity creation offset `math::MAX_I32 / 2` to avoid ID conflicts with the server.

### Sending Commands to the Server

To change simulation state, plugins call `gz-transport` services. `GuiRunner` also filters `WorldControl` events to share the GUI's local ECM state with the server when Play or Step is pressed.

```cpp
// Example within a GuiSystem plugin
gz::transport::Node node;
gz::msgs::WorldControlState req;
req.mutable_world_control()->set_pause(false);
node.Request("/world/default/control/state", req, callback);
```

Sources: [src/gui/GuiRunner.cc:112-128](), [src/gui/GuiRunner.cc:169-199](), [src/gui/GuiRunner.cc:309-323]()

---

## Plugin Loading and Discovery

**How GUI plugins are found at runtime:**

```mermaid
flowchart TD
    A["gz sim -g (or runGui)"]
    B["gz::gui::Application created"]
    C["app->AddPluginPath(...)"]
    D["Search paths: GZ_GUI_PLUGIN_PATH, ~/.gz/sim/GZ_SIM_MAJOR_VERSION_STR/gui.config"]
    E["SDF or config file <plugin filename='MyPlugin'>"]
    F["gz::gui::Application::LoadPlugin(filename)"]
    G["gz-plugin::Loader resolves shared library"]
    H["MyPlugin instantiated, LoadConfig() called"]
    I["GuiRunner::UpdatePlugins() — findChildren<GuiSystem*>()"]

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

Sources: [src/gui/Gui.cc:175-197](), [src/gui/GuiRunner.cc:309-323]()

### Loading from an SDF World File

GUI plugins are declared in the `<gui>` section of an SDF world:

```xml
<gui>
  <plugin filename="MyPlugin" name="My Plugin">
    <!-- plugin-specific SDF parameters -->
  </plugin>
</gui>
```

### Loading from a GUI Config File

The default config file is `gui.config`. You can specify a custom config with `gz sim -g --gui-config /path/to/config`. The `Gui` module handles merging user-specified plugins with default plugins.

Sources: [src/gui/Gui.cc:175-222](), [src/gui/Gui.cc:84-128]()

---

## Minimal Worked Example

A GUI plugin requires a C++ class and a QML resource.

**`MyPlugin.hh`:**
```cpp
#include <gz/sim/gui/GuiSystem.hh>

namespace gz::sim::gui {
  class MyPlugin : public GuiSystem {
    Q_OBJECT
  public:
    void Update(const UpdateInfo &_info, EntityComponentManager &_ecm) override;
  };
}
```

**`MyPlugin.cc`:**
```cpp
#include "MyPlugin.hh"
#include <gz/plugin/Register.hh>

using namespace gz::sim::gui;

void MyPlugin::Update(const UpdateInfo &, EntityComponentManager &_ecm) {
  // Logic to read _ecm and update internal state
}

GZ_ADD_PLUGIN(gz::sim::gui::MyPlugin, gz::gui::Plugin)
```

**`CMakeLists.txt`:**
```cmake
gz_add_gui_plugin(MyPlugin
  SOURCES MyPlugin.cc
  QT_HEADERS MyPlugin.hh
)
```

Sources: [src/gui/plugins/CMakeLists.txt:76-128](), [examples/plugin/gui_system_plugin/CMakeLists.txt:1-25]()

---

## Relationship Between GUI Plugins and System Plugins

GUI plugins and server system plugins live in separate processes.

| Aspect | GUI Plugin (`GuiSystem`) | Server System Plugin (`ISystem*`) |
|---|---|---|
| Process | GUI process | Server process |
| Base class | `gz::sim::GuiSystem` | `gz::sim::System` |
| CMake function | `gz_add_gui_plugin` | `gz_add_plugin` |
| ECM access | Read-only snapshot | Full read/write |
| Registration macro | `GZ_ADD_PLUGIN(X, gz::gui::Plugin)` | `GZ_ADD_PLUGIN(X, gz::sim::System, ...)` |

Sources: [src/gui/GuiRunner.cc:326-365](), [examples/plugin/system_plugin/CMakeLists.txt:10-14]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gz/sim/Link.hh](include/gz/sim/Link.hh)
- [include/gz/sim/Model.hh](include/gz/sim/Model.hh)
- [include/gz/sim/Util.hh](include/gz/sim/Util.hh)
- [include/gz/sim/components/Collision.hh](include/gz/sim/components/Collision.hh)
- [include/gz/sim/components/Gravity.hh](include/gz/sim/components/Gravity.hh)
- [include/gz/sim/components/Static.hh](include/gz/sim/components/Static.hh)
- [python/src/gz/sim/Link.cc](python/src/gz/sim/Link.cc)
- [python/test/link_TEST.py](python/test/link_TEST.py)
- [src/Link.cc](src/Link.cc)
- [src/Link_TEST.cc](src/Link_TEST.cc)
- [src/Model.cc](src/Model.cc)
- [src/Model_TEST.cc](src/Model_TEST.cc)
- [src/SystemLoader.cc](src/SystemLoader.cc)
- [src/SystemLoader_TEST.cc](src/SystemLoader_TEST.cc)
- [src/Util.cc](src/Util.cc)
- [src/Util_TEST.cc](src/Util_TEST.cc)
- [test/integration/legacy_default_plugins.cc](test/integration/legacy_default_plugins.cc)
- [test/integration/link.cc](test/integration/link.cc)

</details>



Data Management in `gz-sim` encompasses the utilities and APIs used to manipulate simulation entities, convert between different data formats (SDF, Messages, Math), and generate world descriptions. This layer abstracts the raw `EntityComponentManager` (ECM) into high-level, human-readable interfaces.

## 9.1 Type Conversions

The conversion system provides template specializations of `gz::sim::convert` to translate data between three primary domains: **SDF** (specification), **Messages** (transport), and **Math** (computation).

| Domain | Library/Namespace | Role |
| :--- | :--- | :--- |
| **SDF** | `sdf::*` | Persistent world and model descriptions. |
| **Messages** | `gz::msgs::*` | Data serialization for transport and GUI updates. |
| **Math** | `gz::math::*` | Geometric and algebraic calculations. |

Key specializations include geometry types (Box, Cylinder, Mesh), materials (colors, PBR workflows), lights, and time representations (`std::chrono` to `gz::msgs::Time`).

For details, see [Type Conversions](#9.1).

## 9.2 Utility Functions

The `gz::sim::Util` namespace provides a collection of free functions that simplify common ECM operations. These functions handle the traversal of the entity tree and component lookups.

### Key Logic: Scoped Names and World Poses
The utility layer bridges the gap between raw entity IDs and the hierarchical structure of a simulation world.

Title: Utility Mapping from Strings to Entities
```mermaid
graph TD
    subgraph "Natural Language Space"
        SN["'model_A::link_B'"]
        WP["'Global Position'"]
        TV["'Entity Type String'"]
    end

    subgraph "Code Entity Space (gz::sim::Util)"
        ESN["entitiesFromScopedName()"]
        WPF["worldPose()"]
        STV["entityTypeStrView()"]
        NPN["normalizePluginName()"]
    end

    SN --> ESN
    WP --> WPF
    TV --> STV
    ESN -->|"Traverses components::ParentEntity"| ECM["EntityComponentManager"]
    WPF -->|"Multiplies components::Pose"| ECM
    STV -->|"Checks type-defining components"| ECM
    NPN -->|"Maps ignition::gazebo to gz::sim"| STV
```
Sources: [src/Util.cc:71-97](), [src/Util.cc:139-185](), [src/Util.cc:207-221](), [include/gz/sim/Util.hh:52-142]()

*   **`worldPose`**: Recursively calculates an entity's pose by multiplying its local `components::Pose` with all `components::ParentEntity` poses until the world root is reached [src/Util.cc:71-97]().
*   **`scopedName`**: Constructs a string like `world/default/model/robot/link/base` by climbing the parent tree and appending type prefixes [src/Util.cc:139-185]().
*   **`entityTypeId`**: Identifies if an entity is a Model, Link, Sensor, etc., by checking for the presence of specific type-defining components like `components::Model` or `components::Link` [src/Util.cc:258-305]().
*   **`normalizePluginName`**: A migration utility that replaces deprecated `ignition::gazebo` namespaces with `gz::sim` [src/Util.cc:207-221]().

For details, see [Utility Functions](#9.2).

## 9.3 Link API

The `gz::sim::Link` class is a "facade" or "wrapper" around an `Entity`. It provides a clean, object-oriented API for interacting with links without manually querying the ECM for components.

### Facade Pattern Example
Instead of manually fetching a `components::Name`, a developer uses the wrapper:
```cpp
// Direct ECM usage
auto name = ecm.Component<components::Name>(entity)->Data();

// Link API usage
Link link(entity);
auto name = link.Name(ecm);
```
Sources: [include/gz/sim/Link.hh:48-66](), [src/Link.cc:84-88]()

Title: Link API Facade Structure
```mermaid
classDiagram
    class Entity {
        uint64_t id
    }
    class Link {
        +Entity() Entity
        +Name(ECM) string
        +WorldPose(ECM) Pose3d
        +SetLinearVelocity(ECM, Vector3d)
        +Valid(ECM) bool
    }
    class Model {
        +Name(ECM) string
        +LinkByName(ECM, string) Entity
    }
    Link --> Entity : wraps
    Link ..> Model : ParentModel()
    Link ..> ECM : queries
```
Sources: [include/gz/sim/Link.hh:67-115](), [src/Link.cc:59-81]()

Similar facade classes exist for `Model`, `Joint`, `World`, `Actor`, `Light`, and `Sensor` [include/gz/sim/Model.hh:60-122](). These classes are also bound to Python via `pybind11`, allowing identical logic in C++ and Python scripts [python/src/gz/sim/Link.cc:32-155]().

For details, see [Link API](#9.3).

## 9.4 SDF World Generation

SDF World Generation handles the serialization of the current simulation state back into an SDF file or string. This is primarily used by the GUI for "Save World As" functionality.

### World Generation Flow
The `SdfGenerator` utility gathers components from the ECM and updates an underlying `sdf::Element` tree.

Title: SDF Serialization Sequence
```mermaid
sequenceDiagram
    participant G as GuiFileHandler
    participant S as SdfGenerator
    participant E as EntityComponentManager
    participant T as Transport Service

    G->>T: Request /world/<W>/generate_world_sdf
    T->>S: generateWorld(ecm)
    S->>E: Query all Entities/Components
    E-->>S: Return Pose, Name, Geometry, etc.
    S->>S: updateWorldElement()
    S-->>G: Return SDF String
    G->>G: Save to Disk
```
Sources: [src/Model.cc:124-131](), [src/Link.cc:213-218]()

*   **`generateWorld`**: The entry point for creating a complete world description from the ECM state.
*   **Include Expansion**: The generator can optionally expand `<include>` tags into full model descriptions using `IncludeUriMap`.
*   **Command Serialization**: The system also handles commands like `SetWorldPoseCmd` and `SetStatic` which are reflected in the generated SDF [src/Model.cc:184-219]().

For details, see [SDF World Generation](#9.4).

---

# Page: Type Conversions

# Type Conversions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/Conversions.cc](src/Conversions.cc)
- [src/Conversions_TEST.cc](src/Conversions_TEST.cc)
- [src/rendering/CMakeLists.txt](src/rendering/CMakeLists.txt)
- [src/rendering/RenderUtil.cc](src/rendering/RenderUtil.cc)
- [src/rendering/SceneManager.cc](src/rendering/SceneManager.cc)
- [src/systems/sensors/CMakeLists.txt](src/systems/sensors/CMakeLists.txt)
- [src/systems/sensors/Sensors.cc](src/systems/sensors/Sensors.cc)
- [src/systems/sensors/Sensors.hh](src/systems/sensors/Sensors.hh)
- [test/integration/components.cc](test/integration/components.cc)

</details>



## Purpose and Scope

This page documents the `gz::sim::convert<>` template function and its specializations, along with related `gz::sim::set()` helper functions, all declared in `gz/sim/Conversions.hh` and implemented in [src/Conversions.cc](). These utilities bridge four type systems used across the Gazebo Sim ecosystem:

- **`sdf::`** types — parsed from SDF world description files by [src/SdfEntityCreator.cc]().
- **`gz::msgs::`** types — Protobuf message types used over gz-transport for scene broadcasting and user commands.
- **`gz::math::`** types — math primitives such as poses, vectors, and inertial properties.
- **`std::chrono`** types — simulation time durations and timestamps.

These conversions are used extensively by [SDF Entity Creation](#4.2) (SDF→ECM), [Scene Broadcasting](#5.3) (ECM→transport messages), [User Commands System](#7.1) (transport→ECM), and the [Logging and Playback](#6) (ECM→serialization). For documentation of the component types that store these converted values in the ECM, see [Entity-Component Manager](#3.2).

---

## API Overview

The primary interface is a single function template with explicit specializations:

```cpp
namespace gz::sim {
  template<typename Out, typename In>
  Out convert(const In &_in);
}
```

Because the return type cannot be inferred, the output type must always be specified explicitly:

```cpp
msgs::Light lightMsg = gz::sim::convert<msgs::Light>(sdfLight);
sdf::Light sdfLight  = gz::sim::convert<sdf::Light>(lightMsg);
```

There are also two non-template `convert` overloads for `sdf::LightType` ↔ `std::string`, and a family of `gz::sim::set()` functions that write into an existing message rather than constructing a new one.

Sources: [src/Conversions.cc:86-121](), [src/Conversions_TEST.cc:174-183]()

---

## Conversion Map

The following diagram shows all explicitly defined conversion paths.

**Conversion paths in `gz::sim::convert<>`**

```mermaid
graph LR
  subgraph "sdf::Types"
    sdfCollision["sdf::Collision"]
    sdfGeometry["sdf::Geometry"]
    sdfMaterial["sdf::Material"]
    sdfActor["sdf::Actor"]
    sdfLight["sdf::Light"]
    sdfGui["sdf::Gui"]
    sdfJointAxis["sdf::JointAxis"]
    sdfScene["sdf::Scene"]
    sdfAtmosphere["sdf::Atmosphere"]
    sdfPhysics["sdf::Physics"]
    sdfNoise["sdf::Noise"]
    sdfSensor["sdf::Sensor"]
    sdfPlugin["sdf::Plugin / sdf::Element"]
    sdfParticle["sdf::ParticleEmitter"]
    sdfProjector["sdf::Projector"]
  end

  subgraph "gz::msgs::Types"
    msgsCollision["msgs::Collision"]
    msgsGeometry["msgs::Geometry"]
    msgsMaterial["msgs::Material"]
    msgsActor["msgs::Actor"]
    msgsLight["msgs::Light"]
    msgsGUI["msgs::GUI"]
    msgsPose["msgs::Pose"]
    msgsAxis["msgs::Axis"]
    msgsScene["msgs::Scene"]
    msgsAtmosphere["msgs::Atmosphere"]
    msgsPhysics["msgs::Physics"]
    msgsSensorNoise["msgs::SensorNoise"]
    msgsSensor["msgs::Sensor"]
    msgsTime["msgs::Time"]
    msgsInertial["msgs::Inertial"]
    msgsPlugin["msgs::Plugin / msgs::Plugin_V"]
    msgsParticle["msgs::ParticleEmitter"]
    msgsProjector["msgs::Projector"]
    msgsEntityType["msgs::Entity_Type"]
    msgsAABB["msgs::AxisAlignedBox"]
  end

  subgraph "gz::math::Types"
    mathPose3d["math::Pose3d"]
    mathInertiald["math::Inertiald"]
    mathAABB["math::AxisAlignedBox"]
  end

  subgraph "std::Types"
    chronoDuration["chrono::steady_clock::duration"]
    stdString["std::string"]
  end

  sdfCollision <--> msgsCollision
  sdfGeometry <--> msgsGeometry
  sdfMaterial <--> msgsMaterial
  sdfActor <--> msgsActor
  sdfLight <--> msgsLight
  sdfGui --> msgsGUI
  sdfJointAxis <--> msgsAxis
  sdfScene <--> msgsScene
  sdfAtmosphere <--> msgsAtmosphere
  sdfPhysics <--> msgsPhysics
  sdfNoise <--> msgsSensorNoise
  sdfSensor <--> msgsSensor
  sdfPlugin --> msgsPlugin
  sdfParticle <--> msgsParticle
  sdfProjector <--> msgsProjector
  msgsPose --> mathPose3d
  msgsInertial <--> mathInertiald
  msgsAABB <--> mathAABB
  chronoDuration <--> msgsTime
  stdString --> msgsEntityType
```

Sources: [src/Conversions.cc:86-1600]()

---

## Complete Conversion Reference

### Geometry Types

`sdf::Geometry` ↔ `msgs::Geometry` maps each `sdf::GeometryType` enum value to the corresponding Protobuf oneof field.

| `sdf::GeometryType` | `msgs::Geometry` type field | Converted sub-fields |
|---|---|---|
| `BOX` | `BOX` | `size` (Vector3) |
| `CAPSULE` | `CAPSULE` | `radius`, `length` |
| `CONE` | `CONE` | `radius`, `length` |
| `CYLINDER` | `CYLINDER` | `radius`, `length` |
| `ELLIPSOID` | `ELLIPSOID` | `radii` (Vector3) |
| `PLANE` | `PLANE` | `normal`, `size` |
| `SPHERE` | `SPHERE` | `radius` |
| `MESH` | `MESH` | `scale`, `filename`, `submesh`, `center_submesh`, header `optimization`, `max_convex_hulls`, `voxel_resolution` |
| `HEIGHTMAP` | `HEIGHTMAP` | `filename`, `size`, `origin`, `use_terrain_paging`, `sampling`, textures, blends |
| `POLYLINE` | `POLYLINE` | `height`, repeated `point` |
| `EMPTY` | `EMPTY` | — |

Mesh URIs are resolved to full paths via `asFullPath()` from `gz/sim/Util.hh` when converting SDF→msgs [src/Conversions.cc:221]().

Sources: [src/Conversions.cc:168-464](), [src/Conversions_TEST.cc:341-629]()

---

### Material and PBR

`sdf::Material` ↔ `msgs::Material` includes Physically Based Rendering (PBR) workflow data. Both METAL and SPECULAR workflow types are handled [src/Conversions.cc:536-559]().

| Field | `sdf::Material` accessor | `msgs::Material` field |
|---|---|---|
| Ambient color | `Ambient()` | `ambient` |
| Diffuse color | `Diffuse()` | `diffuse` |
| Specular color | `Specular()` | `specular` |
| Emissive color | `Emissive()` | `emissive` |
| Shininess | `Shininess()` | `shininess` |
| Render order | `RenderOrder()` | `render_order` |
| Lighting | `Lighting()` | `lighting` |
| Double-sided | `DoubleSided()` | `double_sided` |
| PBR workflow | `PbrMaterial()` → `Workflow()` | `pbr` (nested `Material_PBR`) |

Sources: [src/Conversions.cc:469-569](), [src/Conversions_TEST.cc:247-339]()

---

### Light Types

`sdf::Light` ↔ `msgs::Light` converts all attenuation, color, direction, and spotlight parameters.

The non-template overloads convert `sdf::LightType` ↔ `std::string` (case-insensitive on input):

```
sdf::LightType::POINT       ↔  "point"
sdf::LightType::DIRECTIONAL ↔  "directional"
sdf::LightType::SPOT        ↔  "spot"
sdf::LightType::INVALID     →  ""  (no reverse)
```

Sources: [src/Conversions.cc:657-716](), [src/Conversions.cc:1003-1037](), [src/Conversions_TEST.cc:53-129]()

---

### Sensor Types

`sdf::Sensor` ↔ `msgs::Sensor` dispatches on `sdf::SensorType` to populate the appropriate nested message. Common fields like `name`, `type`, `update_rate`, `topic`, and `pose` are always converted [src/Conversions.cc:1078-1087]().

**Sensor type dispatch in `convert<msgs::Sensor>(sdf::Sensor)`**

```mermaid
flowchart TD
  A["convert(sdf::Sensor)"]
  A --> common["Set name, type, update_rate, topic, pose"]
  common --> B{"sdf::SensorType?"}
  B --> MAG["MAGNETOMETER\n→ msgs::MagnetometerSensor\nX/Y/Z noise"]
  B --> CAM["CAMERA / DEPTH_CAMERA\nRGBD_CAMERA / THERMAL_CAMERA\n→ msgs::CameraSensor\nfov, image_size, clip, pixel_format, distortion"]
  B --> NAVSAT["GPS / NAVSAT\n→ msgs::NavSatSensor\nposition/velocity noise"]
  B --> ALT["ALTIMETER\n→ msgs::AltimeterSensor\nvertical position/velocity noise"]
  B --> AP["AIR_PRESSURE\n→ msgs::AirPressureSensor\npressure noise, reference_altitude"]
  B --> AS["AIR_SPEED\n→ msgs::AirSpeedSensor\npressure noise"]
  B --> IMU["IMU\n→ msgs::IMUSensor\nlinear_accel noise x/y/z\nangular_vel noise x/y/z\norientation_ref_frame"]
  B --> LIDAR["LIDAR / GPU_LIDAR\n→ msgs::LidarSensor\nhorizontal/vertical scan params\nrange params, noise"]
```

Sources: [src/Conversions.cc:1076-1346](), [src/Conversions_TEST.cc:790-867]()

---

### Time and UpdateInfo

| Conversion | Function |
|---|---|
| `std::chrono::steady_clock::duration` → `msgs::Time` | `convert<msgs::Time>(duration)` |
| `msgs::Time` → `std::chrono::steady_clock::duration` | `convert<std::chrono::steady_clock::duration>(msg)` |
| `std::chrono::steady_clock::duration` → `msgs::Time*` | `set(msgs::Time*, duration)` — mutating |
| `gz::sim::UpdateInfo` → `msgs::WorldStatistics*` | `set(msgs::WorldStatistics*, UpdateInfo)` |
| `gz::sim::UpdateInfo` → `msgs::WorldStatistics` | `convert<msgs::WorldStatistics>(UpdateInfo)` |

Sources: [src/Conversions.cc:745-765](), [src/Conversions.cc:934-951](), [src/Conversions_TEST.cc:870-903]()

---

### Physics

`sdf::Physics` ↔ `msgs::Physics` maps the fundamental simulation step parameters:

| `sdf::Physics` accessor | `msgs::Physics` field |
|---|---|
| `MaxStepSize()` | `max_step_size` |
| `RealTimeFactor()` | `real_time_factor` |

Sources: [src/Conversions.cc:956-973](), [src/Conversions_TEST.cc:186-205]()

---

### Actor

`sdf::Actor` ↔ `msgs::Actor` handles complex skinning and trajectory data:
- **Skin**: Filename and scale [src/Conversions.cc:583-584]().
- **Animations**: Maps `sdf::Animation` (name, filename, scale) to `msgs::Actor::Animation` [src/Conversions.cc:604-614]().
- **Trajectories**: Maps `sdf::Trajectory` (id, type) and its waypoints to `msgs::Actor::Trajectory` [src/Conversions.cc:618-644]().

Sources: [src/Conversions.cc:574-652](), [src/Conversions_TEST.cc:928-1010]()

---

### The `set()` Helper Functions

The `set()` functions are non-template helpers that mutate an existing message pointer. They are used primarily in the `PostUpdate` phase of systems like [Scene Broadcasting](#5.3) to update periodic messages without re-allocation.

| Signature | Writes |
|---|---|
| `set(msgs::Time*, chrono::duration)` | `sec`, `nsec` [src/Conversions.cc:934-940]() |
| `set(msgs::WorldStatistics*, UpdateInfo)` | `sim_time`, `real_time`, `step_size`, `iterations`, `paused` [src/Conversions.cc:943-951]() |
| `set(msgs::SensorNoise*, sdf::Noise)` | `type`, `mean`, `stddev`, `bias_mean`, `bias_stddev`, `precision` [src/Conversions.cc:984-1000]() |

Sources: [src/Conversions.cc:934-1000]()

---

## Where Conversions Are Called

The conversion functions are central to the data flow between the Entity-Component Manager and external interfaces.

**Data flow with conversion call sites**

```mermaid
graph TD
  subgraph "ServerSideLogic"
    SdfEC["SdfEntityCreator\n(src/SdfEntityCreator.cc)"]
    Physics["Physics System\n(src/systems/physics/Physics.cc)"]
    SceneBcast["SceneBroadcaster\n(src/systems/scene_broadcaster/SceneBroadcaster.cc)"]
    UserCmds["UserCommands\n(src/systems/user_commands/UserCommands.cc)"]
    LogRec["LogRecord\n(src/systems/log/LogRecord.cc)"]
  end

  SdfEC -->|"convert sdf::* to ECM components"| ECM["EntityComponentManager"]
  SceneBcast -->|"convert ECM components to msgs::*"| Transport["gz-transport"]
  UserCmds -->|"convert msgs::* to sdf::*"| ECM
  LogRec -->|"convert ECM to serialized msgs::*"| Disk["Log Storage"]
```

Sources: [src/rendering/RenderUtil.cc:154-191](), [src/Conversions.cc:79-81]()

---

## Known Limitations

Several conversions are partial due to gaps between the SDF and Protobuf schemas:

- **GUI Camera**: `sdf::Gui` camera sub-element (`<gui><camera>`) is not converted; a warning is emitted [src/Conversions.cc:734-737]().
- **Atmosphere**: Mass density and temperature gradient fields are currently omitted during conversion [src/Conversions.cc:909-924]().
- **Joint Axis**: Spring reference and stiffness fields are not present in `msgs::Axis` [src/Conversions.cc:798-808]().

Sources: [src/Conversions.cc:720-931]()

---

# Page: Utility Functions

# Utility Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/gz/sim/Util.hh](include/gz/sim/Util.hh)
- [src/SystemLoader.cc](src/SystemLoader.cc)
- [src/SystemLoader_TEST.cc](src/SystemLoader_TEST.cc)
- [src/Util.cc](src/Util.cc)
- [src/Util_TEST.cc](src/Util_TEST.cc)
- [test/integration/legacy_default_plugins.cc](test/integration/legacy_default_plugins.cc)

</details>



This page documents the free functions in the `gz::sim` namespace declared in [include/gz/sim/Util.hh]() and implemented in [src/Util.cc](). These are general-purpose helpers used throughout the simulation server, GUI, and system plugins whenever code needs to query entity relationships, build topic names, manage resource paths, or bridge between entity IDs and transport messages.

This page is about stateless free functions. For the `Link` facade class, which wraps ECM interactions for a single entity type, see [9.3](). For type conversion functions between SDF/msgs/math types, see [9.1]().

---

## Functional Groups

The utility functions fall into five groups:

| Group | Functions |
|---|---|
| **Pose & Velocity** | `worldPose`, `relativeVel` |
| **Entity Naming** | `scopedName`, `entitiesFromScopedName`, `entityTypeId`, `entityTypeStr`, `removeParentScope` |
| **Entity Navigation** | `worldEntity`, `topLevelModel` |
| **Transport Topics** | `topicFromScopedName`, `validTopic` |
| **Component Toggle** | `enableComponent` |
| **Message / Coordinates** | `entityFromMsg`, `sphericalCoordinates`, `getGridFieldCoordinates` |
| **Resource Paths** | `resourcePaths`, `addResourcePaths`, `resolveSdfWorldFile`, `asFullPath` |
| **Mesh Utilities** | `loadMesh`, `optimizeMesh`, `meshAxisAlignedBox`, `transformAxisAlignedBox` |
| **Plugin Utilities** | `normalizePluginName`, `normalizePluginFilename`, `staticPluginPrefixStr`, `isStaticPlugin` |

Sources: [include/gz/sim/Util.hh:48-390]()

---

## Pose and Velocity

### `worldPose`

```cpp
math::Pose3d worldPose(const Entity &_entity, const EntityComponentManager &_ecm)
```

Computes the pose of `_entity` in the world frame by walking up the `ParentEntity` chain and composing `components::Pose` values. Each parent's pose is multiplied on the left: `worldPose = parent.pose * child.pose * ... * entity.pose` [src/Util.cc:83-96]().

Returns `math::Pose3d()` (identity) and emits a warning if the entity has no `components::Pose` component [src/Util.cc:75-80]().

**Diagram: worldPose traversal**

```mermaid
flowchart TD
    E["Entity (_entity)"]
    P1["components::Pose(_entity)"]
    ParEnt["components::ParentEntity(_entity)"]
    E --> P1
    E --> ParEnt
    ParEnt -->|"parent entity id"| E2["Parent Entity"]
    E2 --> P2["components::Pose(parent)"]
    E2 --> ParEnt2["components::ParentEntity(parent)"]
    ParEnt2 -->|"grandparent id"| E3["..."]
    P1 & P2 -->|"compose: parentPose * pose"| Result["math::Pose3d (world frame)"]
```

Sources: [src/Util.cc:71-97](), [include/gz/sim/Util.hh:52-53]()

### `relativeVel`

```cpp
math::Vector3d relativeVel(const Entity &_entity, const EntityComponentManager &_ecm)
```

Returns the linear velocity expressed in the entity's own frame by first computing the world pose (same traversal as `worldPose`), then rotating the `components::WorldLinearVelocity` back into the body frame via `pose.Rot().RotateVectorReverse(vel)` [src/Util.cc:135-136]().

Sources: [src/Util.cc:100-136](), [include/gz/sim/Util.hh:59-60]()

---

## Entity Naming

### `scopedName`

```cpp
std::string scopedName(const Entity &_entity, const EntityComponentManager &_ecm,
                       const std::string &_delim = "/", bool _includePrefix = true)
```

Generates a fully qualified name by walking from the entity up to the root, concatenating `entityTypeStr + delim + entityName` segments at each level [src/Util.cc:149-180](). The `_includePrefix` flag controls whether type prefixes (e.g., `model`, `link`) are included [src/Util.cc:170-173]().

Example output for a sensor with `_includePrefix = true` and `_delim = "/"`:
`world/world_name/model/modelB_name/link/linkB_name/sensor/sensorB_name` [src/Util_TEST.cc:174-175]()

Sources: [src/Util.cc:139-204](), [src/Util_TEST.cc:60-239]()

### `entitiesFromScopedName`

```cpp
std::unordered_set<Entity> entitiesFromScopedName(
    const std::string &_scopedName, const EntityComponentManager &_ecm,
    Entity _relativeTo = kNullEntity, const std::string &_delim = "::")
```

Reverse of `scopedName`. Splits `_scopedName` on `_delim` and performs an iterative search through the ECM hierarchy.

- If `_relativeTo` is provided, the search starts from that entity's children [include/gz/sim/Util.hh:88-90]().
- Returns an empty set if no match is found at any level.
- The scope may start at any level (e.g., `link_name` alone will find all entities named `link_name`) [include/gz/sim/Util.hh:72-84]().

Sources: [include/gz/sim/Util.hh:95-98](), [src/Util_TEST.cc:243-321]()

### `entityTypeId` and `entityTypeStr`

Both functions determine an entity's high-level type by probing for type-marker components in a fixed priority order [src/Util.cc:280-385]().

| Probe order | `entityTypeStr` result | `entityTypeId` result |
|---|---|---|
| `components::World` | `"world"` | `components::World::typeId` |
| `components::Model` | `"model"` | `components::Model::typeId` |
| `components::Light` | `"light"` | `components::Light::typeId` |
| `components::Link` | `"link"` | `components::Link::typeId` |
| `components::Collision` | `"collision"` | `components::Collision::typeId` |
| `components::Visual` | `"visual"` | `components::Visual::typeId` |
| `components::Joint` | `"joint"` | `components::Joint::typeId` |
| `components::Sensor` | `"sensor"` | `components::Sensor::typeId` |
| `components::Actor` | `"actor"` | `components::Actor::typeId` |

Sources: [src/Util.cc:280-385](), [src/Util_TEST.cc:324-427]()

---

## Entity Navigation

### `worldEntity`

Two overloads:
1. `Entity worldEntity(const Entity &_entity, const EntityComponentManager &_ecm)`: Walks up the `ParentEntity` chain until it finds an entity with a `components::World` component [src/Util.cc:388-403]().
2. `Entity worldEntity(const EntityComponentManager &_ecm)`: Returns the first world entity found via `_ecm.EntityByComponents(components::World())` [src/Util.cc:406-410]().

Sources: [src/Util.cc:388-410](), [include/gz/sim/Util.hh:169-176]()

---

## Transport Topics

### `topicFromScopedName`

```cpp
std::string topicFromScopedName(const Entity &_entity, const EntityComponentManager &_ecm, bool _excludeWorld = true)
```

Builds a valid transport topic from an entity's scoped name. If `_excludeWorld` is true, it strips the `world/WORLD_NAME` prefix using `removeParentScope` twice [src/Util.cc:622-626]().

Sources: [src/Util.cc:616-630](), [include/gz/sim/Util.hh:238-241]()

### `validTopic`

```cpp
std::string validTopic(const std::vector<std::string> &_topics)
```

Iterates over candidate strings and returns the first result that `gz::transport::TopicUtils::AsValidTopic` confirms is valid [src/Util.cc:633-651]().

Sources: [src/Util.cc:633-651](), [src/Util_TEST.cc:597-619]()

---

## Component Toggle

### `enableComponent`

```cpp
template <class ComponentType>
bool enableComponent(EntityComponentManager &_ecm, Entity _entity, bool _enable = true, const ComponentType &_comp = ComponentType())
```

A template helper that creates or removes a component based on a boolean flag [include/gz/sim/Util.hh:272-292](). Return value is `true` if a change occurred in the ECM.

Sources: [include/gz/sim/Util.hh:272-292](), [src/Util_TEST.cc:712-743]()

---

## Message and Coordinate Helpers

### `entityFromMsg`

```cpp
Entity entityFromMsg(const EntityComponentManager &_ecm, const msgs::Entity &_msg)
```

Resolves a `gz::msgs::Entity` message to an `Entity` ID. It prioritizes `_msg.id()` if set, otherwise falls back to matching the scoped name and type [src/Util.cc:654-731]().

Sources: [src/Util.cc:654-731](), [include/gz/sim/Util.hh:311-312]()

### `sphericalCoordinates`

```cpp
std::optional<math::Vector3d> sphericalCoordinates(Entity _entity, const EntityComponentManager &_ecm)
```

Converts an entity's Cartesian position to geographic coordinates (Lat/Lon/Elev) using the world's `components::SphericalCoordinates` component [src/Util.cc:734-758]().

Sources: [src/Util.cc:734-758](), [include/gz/sim/Util.hh:320-321]()

---

## Plugin and Resource Utilities

### `normalizePluginName` and `normalizePluginFilename`

Handles backward-compatibility by replacing `ignition::gazebo` with `gz::sim` and `ignition-gazebo` with `gz-sim` [src/Util.cc:188-219](). These are used by the `SystemLoader` to handle legacy SDF files [src/SystemLoader.cc:68-124]().

**Diagram: Plugin Name Normalization**

```mermaid
flowchart LR
    SDF["sdf::Plugin"] -->|"_sdfPlugin.Name()"| PL_NAME["'ignition::gazebo::systems::Physics'"]
    SDF -->|"_sdfPlugin.Filename()"| PL_FILE["'ignition-gazebo-physics-system'"]
    
    PL_NAME -->|"normalizePluginName"| NORM_NAME["'gz::sim::systems::Physics'"]
    PL_FILE -->|"normalizePluginFilename"| NORM_FILE["'gz-sim-physics-system'"]
    
    NORM_NAME & NORM_FILE --> SL["SystemLoader::LoadPlugin"]
```

Sources: [src/Util.cc:188-219](), [src/SystemLoader.cc:66-76](), [src/SystemLoader.cc:123-124]()

### `resourcePaths` and `addResourcePaths`

Manages the search paths for simulation resources. `addResourcePaths` updates the `GZ_SIM_RESOURCE_PATH` environment variable and internal search paths simultaneously [src/Util.cc:521-588]().

Sources: [src/Util.cc:507-518](), [src/Util.cc:521-588]()

---

## Overall Function Map

The diagram below maps utility functions to the ECM components they interact with.

**Diagram: Util.hh function → ECM component dependencies**

```mermaid
flowchart LR
    subgraph "ECM Components"
        Pose["components::Pose"]
        ParentEntity["components::ParentEntity"]
        Name["components::Name"]
        World["components::World"]
        Model["components::Model"]
        SpherCoords["components::SphericalCoordinates"]
        WorldLinVel["components::WorldLinearVelocity"]
    end

    subgraph "gz::sim free functions (Util.hh)"
        worldPose["worldPose()"]
        relativeVel["relativeVel()"]
        scopedName["scopedName()"]
        entitiesFromScopedName["entitiesFromScopedName()"]
        entityTypeId["entityTypeId() / entityTypeStr()"]
        worldEntity["worldEntity()"]
        topLevelModel["topLevelModel()"]
        topicFromScopedName["topicFromScopedName()"]
        sphericalCoordinates["sphericalCoordinates()"]
        entityFromMsg["entityFromMsg()"]
        enableComponent["enableComponent()"]
    end

    worldPose --> Pose
    worldPose --> ParentEntity
    relativeVel --> Pose
    relativeVel --> ParentEntity
    relativeVel --> WorldLinVel
    scopedName --> Name
    scopedName --> ParentEntity
    entitiesFromScopedName --> Name
    entitiesFromScopedName --> ParentEntity
    entityTypeId --> World
    entityTypeId --> Model
    worldEntity --> World
    worldEntity --> ParentEntity
    topLevelModel --> Model
    topLevelModel --> ParentEntity
    topicFromScopedName --> scopedName
    sphericalCoordinates --> SpherCoords
    sphericalCoordinates --> worldPose
    entityFromMsg --> entitiesFromScopedName
    enableComponent -->|"creates/removes"| AnyComp["any ComponentType"]
```

Sources: [include/gz/sim/Util.hh:48-390](), [src/Util.cc:71-1073]()

---

# Page: Link API

# Link API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/scripts/python_api/systems/test_system.py](examples/scripts/python_api/systems/test_system.py)
- [examples/scripts/python_api/testFixture.py](examples/scripts/python_api/testFixture.py)
- [include/gz/sim/Joint.hh](include/gz/sim/Joint.hh)
- [include/gz/sim/Link.hh](include/gz/sim/Link.hh)
- [include/gz/sim/Model.hh](include/gz/sim/Model.hh)
- [include/gz/sim/World.hh](include/gz/sim/World.hh)
- [include/gz/sim/components/Collision.hh](include/gz/sim/components/Collision.hh)
- [include/gz/sim/components/Gravity.hh](include/gz/sim/components/Gravity.hh)
- [include/gz/sim/components/Static.hh](include/gz/sim/components/Static.hh)
- [include/gz/sim/detail/EntityComponentManager.hh](include/gz/sim/detail/EntityComponentManager.hh)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/src/gz/common/_gz_common_pybind11.cc](python/src/gz/common/_gz_common_pybind11.cc)
- [python/src/gz/sim/Joint.cc](python/src/gz/sim/Joint.cc)
- [python/src/gz/sim/Joint.hh](python/src/gz/sim/Joint.hh)
- [python/src/gz/sim/Link.cc](python/src/gz/sim/Link.cc)
- [python/src/gz/sim/_gz_sim_pybind11.cc](python/src/gz/sim/_gz_sim_pybind11.cc)
- [python/test/actor_TEST.py](python/test/actor_TEST.py)
- [python/test/joint_TEST.py](python/test/joint_TEST.py)
- [python/test/link_TEST.py](python/test/link_TEST.py)
- [python/test/model_TEST.py](python/test/model_TEST.py)
- [python/test/testFixture_TEST.py](python/test/testFixture_TEST.py)
- [python/test/world_TEST.py](python/test/world_TEST.py)
- [src/Joint.cc](src/Joint.cc)
- [src/Joint_TEST.cc](src/Joint_TEST.cc)
- [src/Link.cc](src/Link.cc)
- [src/Link_TEST.cc](src/Link_TEST.cc)
- [src/Model.cc](src/Model.cc)
- [src/Model_TEST.cc](src/Model_TEST.cc)
- [src/World.cc](src/World.cc)
- [test/integration/link.cc](test/integration/link.cc)
- [tutorials/python_interfaces.md](tutorials/python_interfaces.md)

</details>



## Purpose and Scope

The `Link` class provides a high-level wrapper around link entities in Gazebo Sim, offering convenient methods to query and modify link properties without directly interacting with the `EntityComponentManager` (ECM). This API simplifies common operations such as accessing link pose, velocity, inertial properties, applying forces, and computing bounding boxes.

For information about the underlying Entity-Component-System architecture, see [Core Concepts](#1.2). For utility functions that operate on entities more generally, see [Utility Functions](#9.2). For type conversions between SDF and message types, see [Type Conversions](#9.1).

## Link Class Overview

The `Link` class is defined in [include/gz/sim/Link.hh:67-422]() and implemented in [src/Link.cc](). It wraps a single `Entity` ID and provides member functions that internally query or modify components through the ECM.

### Basic Structure

```mermaid
classDiagram
    class Link {
        -unique_ptr~Implementation~ dataPtr
        +Link(Entity)
        +Entity() Entity
        +ResetEntity(Entity)
        +Valid(ECM) bool
        +Name(ECM) optional~string~
        +ParentModel(ECM) optional~Model~
        +IsCanonical(ECM) bool
        +WindMode(ECM) bool
    }
    
    class Implementation {
        +Entity id
    }
    
    class EntityComponentManager {
        +Component(Entity)
        +ComponentData(Entity)
        +CreateComponent(Entity, Component)
        +SetComponentData(Entity, Data)
    }
    
    Link --> Implementation : contains
    Link ..> EntityComponentManager : queries/modifies
    Link ..> Entity : wraps
```

**Sources:** [include/gz/sim/Link.hh:67-422](), [src/Link.cc:49-53]()

## Link Entity and Validation

### Construction and Identity

The `Link` class stores an entity ID and provides methods to access and validate it:

| Method | Description | Returns |
|--------|-------------|---------|
| `Link(Entity)` | Constructor taking a link entity ID | N/A |
| `Entity()` | Get the wrapped entity ID | `Entity` |
| `ResetEntity(Entity)` | Change the wrapped entity to a new one | `void` |
| `Valid(ECM)` | Check if the entity has a `components::Link` | `bool` |

The `Valid()` method checks for the presence of a `components::Link` component to verify that the entity is actually a link [src/Link.cc:78-81]().

```mermaid
flowchart LR
    A["Link::Valid(ecm)"] --> B{"ecm has<br/>components::Link?"}
    B -->|Yes| C["return true"]
    B -->|No| D["return false"]
```

**Sources:** [include/gz/sim/Link.hh:71-106](), [src/Link.cc:59-81](), [test/integration/link.cc:69-94]()

## Querying Link Properties

### Basic Properties

The `Link` class provides methods to query basic link properties stored in components:

```mermaid
graph TD
    Link["Link Class"] --> Name["Name(ecm)"]
    Link --> ParentModel["ParentModel(ecm)"]
    Link --> IsCanonical["IsCanonical(ecm)"]
    Link --> WindMode["WindMode(ecm)"]
    Link --> GravityEnabled["GravityEnabled(ecm)"]
    
    Name --> NameComp["components::Name"]
    ParentModel --> ParentComp["components::ParentEntity"]
    IsCanonical --> CanonicalComp["components::CanonicalLink"]
    WindMode --> WindComp["components::WindMode"]
    GravityEnabled --> GravityComp["components::GravityEnabled"]
```

**Implementation Details:**

- `Name()` returns `optional<string>` from `components::Name` [src/Link.cc:84-87]()
- `ParentModel()` returns `optional<Model>` by querying `components::ParentEntity` [src/Link.cc:90-98]()
- `IsCanonical()` checks for existence of `components::CanonicalLink` [src/Link.cc:167-171]()
- `WindMode()` returns the value from `components::WindMode` or `false` if absent [src/Link.cc:174-181]()
- `GravityEnabled()` returns `optional<bool>` from `components::GravityEnabled` [src/Link.cc:184-188]()

**Sources:** [include/gz/sim/Link.hh:108-130](), [src/Link.cc:84-188]()

## Accessing Child Entities

### Child Entity Queries

Links contain child entities including collisions, sensors, and visuals. The `Link` class provides methods to access these children:

| Method | Description | Return Type |
|--------|-------------|-------------|
| `CollisionByName(ecm, name)` | Find collision by name | `Entity` |
| `SensorByName(ecm, name)` | Find sensor by name | `Entity` |
| `VisualByName(ecm, name)` | Find visual by name | `Entity` |
| `Collisions(ecm)` | Get all collision entities | `vector<Entity>` |
| `Sensors(ecm)` | Get all sensor entities | `vector<Entity>` |
| `Visuals(ecm)` | Get all visual entities | `vector<Entity>` |
| `CollisionCount(ecm)` | Count collisions | `uint64_t` |
| `SensorCount(ecm)` | Count sensors | `uint64_t` |
| `VisualCount(ecm)` | Count visuals | `uint64_t` |

**Query Pattern:** All "ByName" methods use `EntityByComponents()` with:
- `components::ParentEntity(linkEntity)`
- `components::Name(searchName)`
- Entity type component (e.g., `components::Collision`) [src/Link.cc:101-128]()

**Sources:** [include/gz/sim/Link.hh:117-175](), [src/Link.cc:101-164]()

## Pose and Inertial Properties

### World Frame Transformations

The `Link` class provides methods to query link properties in the world coordinate frame:

```mermaid
graph TD
    subgraph "Pose Methods"
        WP["WorldPose(ecm)"] --> |components::WorldPose| WPComp["or compute via<br/>worldPose(entity, ecm)"]
    end
    
    subgraph "Inertial Methods"
        WI["WorldInertial(ecm)"] --> |components::Inertial +<br/>components::WorldPose| WICalc["Transform inertial<br/>to world frame"]
        WIP["WorldInertialPose(ecm)"] --> WICalc
        WIM["WorldInertiaMatrix(ecm)"] --> WICalc
    end
```

### Inertial Transformations

The world inertial properties are computed by transforming the link-frame inertial data:

- **WorldInertial:** Returns `math::Inertiald` with the mass matrix and world-frame COM pose [src/Link.cc:199-213]()
- **WorldInertialPose:** Returns just the world-frame COM pose [src/Link.cc:216-227]()
- **WorldInertiaMatrix:** Returns the inertia matrix (MOI) transformed to world frame using rotation matrices [src/Link.cc:370-384]()

The transformation applies the link's world pose and the inertial frame's relative pose within the link.

**Sources:** [include/gz/sim/Link.hh:177-309](), [src/Link.cc:191-227](), [src/Link.cc:370-384]()

## Velocity Control and Queries

### Velocity Component Management

Velocities are not computed by default for performance reasons. The `EnableVelocityChecks()` method creates the necessary components [src/Link.cc:265-299]():

```mermaid
flowchart TD
    A["EnableVelocityChecks(ecm, enable)"] --> B{enable?}
    B -->|true| C["Create/enable components"]
    B -->|false| D["Remove components"]
    
    C --> C1["components::LinearVelocity"]
    C --> C2["components::AngularVelocity"]
    C --> C3["components::WorldPose"]
    C --> C4["components::WorldLinearVelocity"]
    C --> C5["components::WorldAngularVelocity"]
```

### Velocity Query Methods

| Method | Description | Returns |
|--------|-------------|---------|
| `WorldLinearVelocity(ecm)` | Linear velocity at link origin in world frame | `optional<Vector3d>` |
| `WorldLinearVelocity(ecm, offset)` | Linear velocity at offset point in world frame | `optional<Vector3d>` |
| `WorldAngularVelocity(ecm)` | Angular velocity in world frame | `optional<Vector3d>` |

The offset version accounts for the angular velocity contribution: `v_point = v_com + ω × r_offset` [src/Link.cc:237-254]()

### Velocity Command Methods

- `SetLinearVelocity(ecm, vel)`: Creates/updates `components::LinearVelocityCmd` [src/Link.cc:302-318]()
- `SetAngularVelocity(ecm, vel)`: Creates/updates `components::AngularVelocityCmd` [src/Link.cc:321-337]()

These command components override physics forces for one time step.

**Sources:** [include/gz/sim/Link.hh:214-267](), [src/Link.cc:230-337]()

## Force and Wrench Application

### Force Application Coordinate Frames

The `Link` class provides multiple methods for applying forces, each using different coordinate frames:

```mermaid
graph TD
    subgraph "Force Application Methods"
        AWF1["AddWorldForce(ecm, force)"]
        AWF2["AddWorldForce(ecm, force, position)"]
        AFIF1["AddForceInInertialFrame(ecm, force)"]
        AFIF2["AddForceInInertialFrame(ecm, force, position)"]
        AWW1["AddWorldWrench(ecm, force, torque)"]
    end
    
    AWF1 --> |Applied at COM| Wrench["components::ExternalWorldWrenchCmd"]
    AWF2 --> |Applied at offset<br/>from COM| Wrench
    AFIF1 --> |Inertial frame| Transform["Transform to<br/>world frame"]
    AFIF2 --> |Inertial frame| Transform
    Transform --> Wrench
    AWW1 --> |Direct wrench| Wrench
```

### Force Transformation Details

**World Frame Forces:**
1. `AddWorldForce(force)`: Applies force at COM, computing torque as `r_com × F` [src/Link.cc:424-444]()
2. `AddWorldForce(force, position)`: Applies force at position (link frame), computing torque as `(position + r_com) × F` [src/Link.cc:447-468]()

**Inertial Frame Forces:**
1. `AddForceInInertialFrame(force)`: Transforms force from inertial frame to world frame via link frame [src/Link.cc:471-494]()
2. `AddForceInInertialFrame(force, position)`: Additionally transforms position offset [src/Link.cc:497-529]()

**Sources:** [include/gz/sim/Link.hh:320-378](), [src/Link.cc:424-578]()

## Bounding Box Computation

### Axis-Aligned Bounding Box (AABB) System

The link's AABB can be enabled, queried, and computed [src/Link.cc:581-656]():

```mermaid
flowchart TD
    A["EnableBoundingBoxChecks(ecm, true)"] --> B["Call ComputeAxisAlignedBox()"]
    B --> C["Get all collision entities"]
    C --> D["For each collision"]
    D --> E["Get collision geometry"]
    E --> F["Compute geometry AABB"]
    F --> G["Transform to link frame<br/>using collision pose"]
    G --> H["Merge into link AABB"]
```

**Sources:** [include/gz/sim/Link.hh:380-418](), [src/Link.cc:581-656]()

## Broader API Patterns

The `Link` class is part of a broader pattern of facade classes in `gz-sim` that provide entity-specific helpers. Similar classes exist for other entity types:

- **Model:** Wraps model entities to manage links, joints, and nested models [include/gz/sim/Model.hh:60-244](), [src/Model.cc]().
- **Joint:** Wraps joint entities to manage positions, velocities, and forces [include/gz/sim/Joint.hh]().
- **World:** Wraps the world entity to manage gravity, models, and physics settings [include/gz/sim/World.hh]().
- **Actor, Light, Sensor:** Similar wrappers for actors, lights, and sensors [python/CMakeLists.txt:31-44]().

### Python Bindings

The Link API is exposed to Python via pybind11 in the `gz.sim` module [python/src/gz/sim/Link.cc:30-246](). This allows writing simulation logic in Python that mirrors the C++ API.

**Example Usage (from tests):**
```python
from gz.sim import Link, Model
# Inside a system update callback
m = Model(model_entity)
link = Link(m.link_by_name(ecm, 'link_test'))
if link.valid(ecm):
    name = link.name(ecm)
    link.enable_velocity_checks(ecm, True)
    v = link.world_linear_velocity(ecm)
```

**Sources:** [python/src/gz/sim/Link.cc:32-246](), [python/test/link_TEST.py:43-111](), [tutorials/python_interfaces.md:98-128]()

### Integration with ECM

The `Link` class follows a consistent pattern for accessing ECM data:

```mermaid
sequenceDiagram
    participant User
    participant Link
    participant ECM
    participant Component
    
    User->>Link: WorldPose(ecm)
    Link->>ECM: ComponentData<components::WorldPose>(entity)
    ECM->>Component: Get data
    Component-->>ECM: Return data or nullopt
    ECM-->>Link: Return optional data
    alt Data not found
        Link->>Link: Compute via worldPose(entity, ecm)
    end
    Link-->>User: Return optional<Pose3d>
```

**Sources:** [src/Link.cc:191-197](), [include/gz/sim/detail/EntityComponentManager.hh:152-161]()

---

# Page: SDF World Generation

# SDF World Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/SdfEntityCreator_TEST.cc](src/SdfEntityCreator_TEST.cc)
- [src/SdfGenerator.cc](src/SdfGenerator.cc)
- [src/SdfGenerator.hh](src/SdfGenerator.hh)
- [src/SdfGenerator_TEST.cc](src/SdfGenerator_TEST.cc)
- [src/gui/GuiFileHandler.cc](src/gui/GuiFileHandler.cc)
- [test/helpers/Util.hh](test/helpers/Util.hh)
- [test/integration/recreate_entities.cc](test/integration/recreate_entities.cc)
- [test/integration/save_world.cc](test/integration/save_world.cc)
- [test/integration/velocity_control_system.cc](test/integration/velocity_control_system.cc)
- [test/worlds/mesh.sdf.in](test/worlds/mesh.sdf.in)
- [test/worlds/model_nested_include.sdf](test/worlds/model_nested_include.sdf)
- [test/worlds/models/scheme_resource_uri/model.sdf](test/worlds/models/scheme_resource_uri/model.sdf)
- [test/worlds/models/scheme_resource_uri/scheme_resource_uri.urdf](test/worlds/models/scheme_resource_uri/scheme_resource_uri.urdf)

</details>



This page documents the `gz::sim::sdf_generator` subsystem, which reconstructs a valid SDFormat world description from live ECM state. It covers the public API functions in `SdfGenerator.hh`/`SdfGenerator.cc`, the `IncludeUriMap` type, the `msgs::SdfGeneratorConfig` configuration message, the `/world/<W>/generate_world_sdf` transport service, and how `GuiFileHandler` uses these pieces to implement the "Save World" GUI flow.

For information on how entities and components are initially *created* from an SDF file, see page [4.2](). For the transport service infrastructure used to expose this functionality, see page [5.3]().

---

## Overview

When a simulation is running, the canonical representation of the world lives in the `EntityComponentManager` (ECM). Components may have been modified by the physics engine, user commands, or spawned entities that did not exist in the original file. The `sdf_generator` functions reconstruct a coherent SDF document by reading component data back out of the ECM and assembling it into a `sdf::Element` tree. The resulting string is usable as a stand-alone `.sdf` file.

A key design challenge is preserving the distinction between *inline* models (fully specified in the world file) and *included* models (referenced via an `<include>` tag pointing to a Fuel URI or local path). The `IncludeUriMap` and the `expand_include_tags` configuration option control how this distinction is handled in the output.

---

## Public API

All public symbols live under the `gz::sim::sdf_generator` namespace, defined in [src/SdfGenerator.hh]().

### `IncludeUriMap`

```cpp
using IncludeUriMap = std::unordered_map<std::string, std::string>;
```

Maps a **local model directory path** (the key) to the **original URI** that was used to include the model (the value). This map is used to reconstruct `<include>` tags for Fuel-hosted models. It is populated by the Fuel download callback registered at startup; the callback stores the local cache path → Fuel URI association whenever a model is fetched.

Sources: [src/SdfGenerator.hh:38-38]()

---

### `generateWorld`

```cpp
std::optional<std::string> generateWorld(
    const EntityComponentManager &_ecm,
    const Entity &_entity,
    const IncludeUriMap &_includeUriMap = {},
    const msgs::SdfGeneratorConfig &_config = {});
```

Top-level entry point. Creates a root `sdf::Element`, delegates to `updateWorldElement`, and serializes the result to a string using `_worldElem->ToString()`. Returns `std::nullopt` if the world entity has no `WorldSdf` component.

Sources: [src/SdfGenerator.cc:271-283]()

---

### `updateWorldElement`

```cpp
bool updateWorldElement(
    sdf::ElementPtr _elem,
    const EntityComponentManager &_ecm,
    const Entity &_entity,
    const IncludeUriMap &_includeUriMap = {},
    const msgs::SdfGeneratorConfig &_config = {});
```

Populates a pre-initialized `world.sdf` element:

1. Copies the stored `WorldSdf` component as the base using `copySdf`.
2. Removes all `<model>` and `<light>` child elements to ensure re-emission from live ECM state.
3. Iterates models via `_ecm.Each<components::Model, components::ModelSdf>`, skipping nested models by checking if the parent is the world.
4. For each top-level model, decides whether to emit `<model>` (expanded) or `<include>` based on `isModelFromInclude`, `expand_include_tags`, and `IncludeUriMap` membership.
5. Iterates lights with `_ecm.Each<components::Light, components::ParentEntity>` and emits `<light>` elements.

Sources: [src/SdfGenerator.cc:286-438]()

---

### `updateModelElement`

```cpp
bool updateModelElement(const sdf::ElementPtr &_elem,
                        const EntityComponentManager &_ecm,
                        const Entity &_entity);
```

Copies the `ModelSdf` component as the base, then overwrites specific fields from ECM components:

| ECM Component | SDF element / attribute updated |
|---|---|
| `components::Name` | `name` attribute |
| `components::Pose` | `<pose>` element (attributes `relative_to`, `degrees`, `rotation_format` are reset) |
| `components::Static` | `<static>` element |
| `components::SelfCollide` | `<self_collide>` element |
| `components::SourceFilePath` | Used for `relativeToAbsoluteUri` expansion |

Also recursively calls `updateLinkElement` for each `<link>` and `updateJointElement` for each `<joint>`.

Sources: [src/SdfGenerator.cc:441-526]()

---

### `updateLinkElement`

```cpp
bool updateLinkElement(const sdf::ElementPtr &_elem,
                       const EntityComponentManager &_ecm,
                       const Entity &_entity);
```

Updates `<name>`, `<pose>`, `<inertial>`, and `<enable_wind>` from corresponding ECM components. Also iterates `<sensor>` and `<light>` children, delegating to `updateSensorElement` and `updateLightElement`.

Sources: [src/SdfGenerator.cc:529-616]()

---

### `updateSensorElement`

```cpp
bool updateSensorElement(sdf::ElementPtr _elem,
                         const EntityComponentManager &_ecm,
                         const Entity &_entity);
```

For each known sensor type (camera, depth camera, GPU lidar, RGBD, thermal, IMU, altimeter, magnetometer, air pressure, force-torque, contact, logical camera), copies the sensor SDF from its type-specific component (e.g., `components::Camera`, `components::Imu`). Name and pose are then overwritten from ECM `Name` and `Pose` components.

Sources: [src/SdfGenerator.cc:619-700]()

---

### `updateIncludeElement`

```cpp
bool updateIncludeElement(const sdf::ElementPtr &_elem,
                          const EntityComponentManager &_ecm,
                          const Entity &_entity,
                          const std::string &_uri);
```

Populates an `<include>` element with `<uri>`, `<name>`, and `<pose>` from ECM components.

Sources: [src/SdfGenerator.cc:703-727]()

---

### `updateModelElementWithNestedInclude`

```cpp
void updateModelElementWithNestedInclude(
    sdf::ElementPtr &_elem,
    const bool _saveFuelVersion,
    const IncludeUriMap &_includeUriMap);
```

Used when `expand_include_tags` is **disabled** but a model itself contains nested `<include>` tags (e.g. a model that includes a Fuel sub-model). Restores those inner `<include>` elements rather than emitting expanded sub-model content.

Sources: [src/SdfGenerator.cc:730-798]()

---

## Configuration: `msgs::SdfGeneratorConfig`

The generator is controlled by the `msgs::SdfGeneratorConfig` protobuf message.

| Field | Description |
|---|---|
| `global_entity_gen_config` | Applies to all entities unless overridden |
| `override_entity_gen_configs` | Key is scoped model name (e.g. `"save_world::backpack2"`). Override values take precedence over global. |
| `expand_include_tags` | If `true`, emit full `<model>` XML. If `false`, emit compact `<include>` tags. |
| `save_fuel_version` | If `true`, append the version number to the Fuel URI in the `<include>` tag. |

### Config merging: `mergeWithOverride`

Neither protobuf `MergeFrom` nor `CopyFrom` provide the semantics needed for per-entity overrides. The internal helper `mergeWithOverride` iterates fields of the override config and copies only fields that are **explicitly set**, leaving unset fields in the initial config unchanged.

Sources: [src/SdfGenerator.cc:208-228]()

---

## Model Include Detection: `isModelFromInclude`

The internal function `isModelFromInclude(modelDir, worldDir)` determines whether a model was loaded from an `<include>` tag or inlined in the world file by comparing the directory of the model SDF file against the directory of the world SDF file:

| `modelDir` | `worldDir` | Result |
|---|---|---|
| `""` | `""` | `false` — both loaded from string |
| `"/some/path"` | `""` | `true` — world from string, model from file |
| `""` | `"/some/path"` | `false` — model spawned dynamically via `UserCommands` |
| `"/path/A"` | `"/path/A"` | `false` — model is inline in the world file |
| `"/path/A"` | `"/path/B"` | `true` — model from a different file |

Sources: [src/SdfGenerator.cc:128-162]()

---

## Fuel URI Version Handling

When `save_fuel_version = true`, the version number is appended to the URI using the basename of the local model directory (which is the version number for Fuel cache layouts). When `save_fuel_version = false`, any existing version number is stripped from the URI by `removeVersionFromUri`. URIs with `http`/`https` schemes are subject to version stripping; non-Fuel URIs (e.g. `file://`) are emitted unchanged.

Sources: [src/SdfGenerator.cc:95-119](), [src/SdfGenerator.cc:372-408]()

---

## Data Flow Diagram

**Title:** `generateWorld` data flow from ECM to SDF string

```mermaid
flowchart TD
    A["Caller / Transport service\n/world/W/generate_world_sdf"] --> B["generateWorld(\n  ecm, entity,\n  includeUriMap, config)"]
    B --> C["updateWorldElement(\n  worldElem, ecm, entity,\n  includeUriMap, config)"]
    C --> D["copySdf(WorldSdf component)"]
    C --> E["ECM::Each<Model, ModelSdf>"]
    E --> F{"isModelFromInclude?\nexpand_include_tags?"}
    F -->|"inline or expand=true"| G["updateModelElement()\nupdateLinkElement()\nupdateSensorElement()"]
    F -->|"include + in IncludeUriMap"| H["updateIncludeElement()\nwith Fuel URI\n± version stripping"]
    F -->|"include + not in map"| I["updateIncludeElement()\nwith file:// URI"]
    C --> J["ECM::Each<Light>"]
    J --> K["updateLightElement()"]
    B --> L["elem->ToString()"]
    L --> M["std::optional<std::string>"]
```

Sources: [src/SdfGenerator.cc:271-438](), [src/SdfGenerator.hh:49-101]()

---

## Component-to-SDF Mapping Diagram

**Title:** ECM components read during SDF generation

```mermaid
graph LR
    subgraph "World_Entity"
        WS["components::WorldSdf"]
    end

    subgraph "Model_Entity"
        MN["components::Name"]
        MP["components::Pose"]
        MS["components::Static"]
        MSC["components::SelfCollide"]
        MSDF["components::ModelSdf"]
        MSFP["components::SourceFilePath"]
        MPE["components::ParentEntity"]
    end

    subgraph "Link_Entity"
        LN["components::Name"]
        LP["components::Pose"]
        LI["components::Inertial"]
        LW["components::WindMode"]
    end

    subgraph "Sensor_Entity"
        SC["components::Camera\ncomponents::Imu\ncomponents::Altimeter\n... (per type)"]
        SN["components::Name"]
        SP["components::Pose"]
    end

    WS --> UWE["updateWorldElement()"]
    MN --> UME["updateModelElement()"]
    MP --> UME
    MS --> UME
    MSC --> UME
    MSDF --> UME
    MSFP --> UME
    MPE --> UME

    LN --> ULE["updateLinkElement()"]
    LP --> ULE
    LI --> ULE
    LW --> ULE

    SC --> USE["updateSensorElement()"]
    SN --> USE
    SP --> USE

    UWE --> SDFOut["sdf::Element tree\n→ toString()"]
    UME --> SDFOut
    ULE --> SDFOut
    USE --> SDFOut
```

Sources: [src/SdfGenerator.cc:441-616](), [src/SdfGenerator.hh:49-134]()

---

## Transport Service

The simulation exposes the following transport service:

| Service | Request type | Response type |
|---|---|---|
| `/world/<world_name>/generate_world_sdf` | `msgs::SdfGeneratorConfig` | `msgs::StringMsg` |

The response `data` field contains the full SDF XML string, or is empty if generation failed.

Sources: [test/integration/save_world.cc:103-116]()

---

## GuiFileHandler Save Flow

`GuiFileHandler::SaveWorldAs` in [src/gui/GuiFileHandler.cc]() is the GUI-side entry point for "File → Save world":

**Title:** GuiFileHandler save world sequence

```mermaid
sequenceDiagram
    participant UI as "GUI (QML)"
    participant GFH as "GuiFileHandler::SaveWorldAs()"
    participant T1 as "/gazebo/worlds service"
    participant T2 as "/world/W/generate_world_sdf service"
    participant FS as "std::ofstream"

    UI->>GFH: "SaveWorldAs(fileUrl, config)"
    GFH->>T1: "Request world name list"
    T1-->>GFH: "StringMsg_V (world names)"
    GFH->>T2: "Request(SdfGeneratorConfig)"
    Note over GFH: "Reads expandIncludeTags\nand saveFuelModelVersion\nfrom QObject config"
    T2-->>GFH: "StringMsg (SDF string)"
    GFH->>FS: "Write SDF to localPath"
    GFH-->>UI: "emit newSaveWorldStatus()"
```

The `config` QObject properties consumed are `expandIncludeTags` and `saveFuelModelVersion`.

Sources: [src/gui/GuiFileHandler.cc:36-116]()

---

## Model Handling Decision Logic

**Title:** Per-model output decision tree in `updateWorldElement`

```mermaid
flowchart TD
    A["For each top-level Model entity"] --> B["Compute modelConfig\n= merge(globalConfig, overrideConfig)"]
    B --> C{"modelConfig\n.expand_include_tags\n== true\nOR\nisModelFromInclude == false?"}
    C -->|"Yes (emit full XML)"| D["_elem->AddElement('model')\nupdateModelElement()"]
    D --> E{"modelConfig\n.expand_include_tags\n== false?"}
    E -->|"Yes (has nested includes)"| F["updateModelElementWithNestedInclude()"]
    E -->|"No"| G["Done - full model XML emitted"]
    C -->|"No (try to preserve include)"| H{"modelDir in\nIncludeUriMap?"}
    H -->|"Yes (Fuel model)"| I{"modelConfig\n.save_fuel_version?"}
    I -->|"true"| J["Append version to URI\nupdateIncludeElement()"]
    I -->|"false"| K["Strip version from URI\nupdateIncludeElement()"]
    H -->|"No (local file)"| L["URI = 'file://' + modelDir\nupdateIncludeElement()"]
```

Sources: [src/SdfGenerator.cc:329-420]()

---

## Spawned Models

Models spawned at runtime via the `UserCommands` system have no corresponding source file path and therefore are not in the `IncludeUriMap`. For such models:

- If spawned from an SDF string: `modelDir` is empty, `isModelFromInclude` returns `false`, so the full expanded XML is emitted regardless of `expand_include_tags`.
- If spawned from a Fuel URI: the Fuel callback fires during spawn, so `modelDir` → Fuel URI is inserted into the map and an `<include>` tag is emitted.

Sources: [test/integration/save_world.cc:123-247]()

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [NEWS](NEWS)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [docker/scripts/upload_json_benchmark.sh](docker/scripts/upload_json_benchmark.sh)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)

</details>



This guide provides comprehensive documentation for developers working on `gz-sim` or creating plugins and extensions. It covers the build system, development workflow, testing infrastructure, plugin creation patterns, and migration between versions.

**Scope**: This page focuses on the practical aspects of developing with and for `gz-sim`. For specific topics:
- For API changes between versions, see [Migration Guide](#10.1)
- For detailed testing practices and infrastructure, see [Testing Infrastructure](#10.2)
- For advanced ECS patterns and performance optimization, see [Advanced Plugin Patterns](#10.3)
- For a tutorial on migrating complex plugins, see [tutorials/migrating_ardupilot_plugin.md:1-50]()

## Development Environment Setup

### Prerequisites

The project requires:
- CMake 3.22.1 or higher [CMakeLists.txt:1]()
- C++17 standard
- Gazebo library dependencies (gz-cmake, gz-common, gz-math, gz-msgs, gz-transport, gz-plugin, gz-physics, gz-rendering, gz-sensors, gz-gui, gz-fuel_tools) [.github/ci/packages.apt:8-19]()
- SDFormat library [.github/ci/packages.apt:25]()
- Qt6 for GUI development [.github/ci/packages.apt:45-48]()
- Python 3 and pybind11 for Python bindings [.github/ci/packages.apt:30-34]()

### Build Configuration Options

Key CMake options:

| Option | Default | Purpose |
|--------|---------|---------|
| `ENABLE_GUI` | ON | Build with GUI support [CMakeLists.txt:122]() |
| `ENABLE_PROFILER` | FALSE | Enable Gazebo Profiler [CMakeLists.txt:27-33]() |
| `SKIP_PYBIND11` | OFF (ON on Windows) | Skip Python bindings [CMakeLists.txt:58-60]() |
| `USE_SYSTEM_PATHS_FOR_PYTHON_INSTALLATION` | OFF | Install Python modules to system paths [CMakeLists.txt:66-68]() |

Sources: [CMakeLists.txt:1-315](), [.github/ci/packages.apt:1-53]()

## Build System Architecture

### CMake Project Structure

```mermaid
graph TB
    Root["Root CMakeLists.txt<br/>gz-sim project"]
    
    Root --> Configure["gz_configure_project<br/>from gz-cmake"]
    Root --> FindDeps["Find Dependencies<br/>gz_find_package calls"]
    Root --> BuildConfig["gz_configure_build<br/>Configure compilation"]
    Root --> Subdirs["add_subdirectory calls"]
    
    Subdirs --> Examples["examples/<br/>Standalone examples"]
    Subdirs --> Python["python/<br/>Python bindings"]
    Subdirs --> SrcLib["src/<br/>Core library & systems"]
    
    SrcLib --> CoreLib["libgz-sim<br/>Core simulation library"]
    SrcLib --> GuiLib["libgz-sim-gui<br/>GUI library"]
    SrcLib --> Systems["src/systems/<br/>System plugins"]
    
    Examples --> Standalone["examples/standalone/<br/>Executable examples"]
    Standalone --> JoyTwist["joy_to_twist"]
    Standalone --> Keyboard["keyboard"]
```

Sources: [CMakeLists.txt:1-315](), [examples/standalone/keyboard/CMakeLists.txt:1-23](), [examples/standalone/joy_to_twist/CMakeLists.txt:1-14]()

### Standalone Examples

The codebase provides standalone examples that link against `gz-transport`, `sdformat`, and `gz-msgs` to demonstrate external interaction with the simulator [examples/standalone/keyboard/CMakeLists.txt:14-21](). These typically use `gz-transport::core` to communicate with a running `gz-sim` instance [examples/standalone/scene_requester/CMakeLists.txt:8-9]().

## Plugin Development Lifecycle

### System Plugin Workflow

In Gazebo, all systems are loaded as plugins at runtime. Migration from Gazebo Classic involves changing the base class from `ModelPlugin` to `gz::sim::System` and implementing ECS-compatible interfaces [tutorials/migrating_ardupilot_plugin.md:95-114]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        S1["Configure the Plugin"]
        S2["Apply Forces"]
        S3["Read State"]
    end

    subgraph "Code Entity Space"
        C1["ISystemConfigure::Configure"]
        C2["ISystemPreUpdate::PreUpdate"]
        C3["ISystemPostUpdate::PostUpdate"]
    end

    S1 --> C1
    S2 --> C2
    S3 --> C3
```

Sources: [tutorials/migrating_ardupilot_plugin.md:108-155](), [README.md:59-60]()

### System Interfaces

Developers must choose which subset of interfaces to implement based on the plugin's purpose. For example, a physics-based plugin like ArduPilot uses `PreUpdate` to apply motor forces and `PostUpdate` to read IMU data [tutorials/migrating_ardupilot_plugin.md:157-163]().

| Interface | Access | Purpose |
|-----------|--------|---------|
| `ISystemConfigure` | Read-Write | Executed once on load; replaces `Load()` [tutorials/migrating_ardupilot_plugin.md:127-135]() |
| `ISystemPreUpdate` | Read-Write | Applied before physics; used for `JointForceCmd` [tutorials/migrating_ardupilot_plugin.md:149-152]() |
| `ISystemPostUpdate`| Read-Only | Captures results after the step; used for reading sensors [tutorials/migrating_ardupilot_plugin.md:153-155]() |

Sources: [tutorials/migrating_ardupilot_plugin.md:108-163]()

## Testing Infrastructure Overview

### CI and Automated Testing

The project uses GitHub Actions for Continuous Integration, testing against multiple Ubuntu distributions including Noble [github/workflows/ci.yml:18-20]().

```mermaid
graph TD
    CI["GitHub Actions Workflow"]
    CI --> Noble["Ubuntu Noble CI"]
    CI --> NobleNoGui["Noble CI (GUI disabled)"]
    
    Noble --> GzCI["gazebo-tooling/action-gz-ci"]
    GzCI --> CMake["cmake -DENABLE_GUI=ON"]
    
    NobleNoGui --> GzCI_NG["gazebo-tooling/action-gz-ci"]
    GzCI_NG --> CMake_NG["cmake -DENABLE_GUI=OFF"]
```

**Key Testing Components**:
- **Xvfb**: Used in headless environments to provide a virtual frame buffer for GUI tests [.github/ci/packages.apt:50]().
- **Benchmarks**: Performance is tracked using scripts that upload JSON results to a central database [docker/scripts/upload_json_benchmark.sh:12]().
- **Integration Tests**: Located in `test/integration`, these verify system-wide behavior [README.md:144]().

Sources: [github/workflows/ci.yml:1-87](), [docker/scripts/upload_json_benchmark.sh:1-13](), [README.md:143-148]()

## Version Management and Migration

### Version Information

Current versioning follows Semantic Versioning [README.md:166](). Major version changes typically involve namespace updates and library renames (e.g., from `ignition-gazebo` to `gz-sim`) [tutorials/migrating_ardupilot_plugin.md:69-72]().

**Major Version 10 (Noble/Jetty)**:
- Full support for Ubuntu Noble 24.04 [.github/workflows/ci.yml:18]().
- Migration to Qt6 for GUI components [.github/ci/packages.apt:45-48]().

Sources: [CMakeLists.txt:1-10](), [README.md:165-167](), [tutorials/migrating_ardupilot_plugin.md:1-40]()

## Related Documentation

For detailed information on specific development topics:
- [Migration Guide](#10.1): API changes, namespace updates, and a case study on ArduPilot migration.
- [Testing Infrastructure](#10.2): GitHub Actions CI, headless setup with Xvfb, and benchmark reporting.
- [Advanced Plugin Patterns](#10.3): Execution ordering with priorities and dynamic system loading.

Sources: [README.md:117-126](), [tutorials/migrating_ardupilot_plugin.md:1-50]()

---

# Page: Migration Guide

# Migration Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [Migration.md](Migration.md)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/light_control/light_control.cc](examples/standalone/light_control/light_control.cc)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)
- [test/worlds/actor_trajectory.sdf](test/worlds/actor_trajectory.sdf)
- [tutorials/entity_creation.md](tutorials/entity_creation.md)
- [tutorials/files/video_recorder/video_recorder.gif](tutorials/files/video_recorder/video_recorder.gif)
- [tutorials/files/video_recorder/video_recorder.png](tutorials/files/video_recorder/video_recorder.png)
- [tutorials/gui_config.md](tutorials/gui_config.md)
- [tutorials/light_config.md](tutorials/light_config.md)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)
- [tutorials/migration_actor_api.md](tutorials/migration_actor_api.md)
- [tutorials/migration_joint_api.md](tutorials/migration_joint_api.md)
- [tutorials/migration_light_api.md](tutorials/migration_light_api.md)
- [tutorials/migration_link_api.md](tutorials/migration_link_api.md)
- [tutorials/migration_model_api.md](tutorials/migration_model_api.md)
- [tutorials/migration_world_api.md](tutorials/migration_world_api.md)
- [tutorials/model_photo_shoot.md](tutorials/model_photo_shoot.md)
- [tutorials/physics.md](tutorials/physics.md)
- [tutorials/video_recorder.md](tutorials/video_recorder.md)

</details>



## Purpose and Scope

This document provides technical guidance for migrating custom code and plugins between major versions of Gazebo Sim (`gz-sim`). It documents API changes, namespace rebranding, component lifecycle modifications, and provides a case study for migrating legacy Gazebo classic plugins.

For information about creating system plugins, see page 7.7 (Creating System Plugins). For testing infrastructure, see page 10.2 (Testing Infrastructure).

---

## Deprecation Policy

Gazebo Sim follows a **tick-tock release cycle** to ensure stable API evolution:

- **Tick (Deprecation)**: Obsolete code is marked as deprecated for one major release. This produces compile-time warnings to notify users. [Migration.md:1-4]()
- **Tock (Removal)**: The subsequent major release removes the deprecated code entirely. [Migration.md:5-6]()

**Deprecation Lifecycle Diagram**
```mermaid
graph LR
    V8["Version 8.x<br/>Feature X active"]
    V9["Version 9.x<br/>Feature X deprecated<br/>(warnings only)"]
    V10["Version 10.x<br/>Feature X removed"]
    
    V8 -->|"Tick cycle"| V9
    V9 -->|"Tock cycle"| V10
```

Sources: [Migration.md:1-6]()

---

## Gazebo Sim 10.x to 11.0 Migration

### Hydrodynamics Changes
The `<water_density>` SDF parameter has been removed as it was redundant; stability derivatives already incorporate fluid density. [Migration.md:10-15]()

**DART Physics Engine Migration**:
Plugin-based added mass parameters (e.g., `<xDotU>`, `<yDotV>`) are deprecated when using the DART physics engine. Users should migrate to the native SDFormat `<fluid_added_mass>` tag within the link's `<inertial>` element for unconditional stability. [Migration.md:17-32]()

| Feature | Legacy Plugin Param | New SDF Element |
|---------|---------------------|-----------------|
| Added Mass | `<xDotU>` (Negative) | `<xx>` (Positive) |
| Added Mass | `<mDotQ>` (Negative) | `<qq>` (Positive) |

Sources: [Migration.md:8-84]()

### Entity Wrapper Classes
Classes such as `Model`, `Link`, and `World` now use `gz::utils::ImplPtr` for private data management. This constitutes an **ABI break**, though the public API remains consistent. Notably, `Model` and `World` destructors are no longer `virtual`, as they are intended as lightweight value handles rather than polymorphic bases. [Migration.md:17-27]()

### Scoped Names and Spawning
A behavior change in `System::Configure` allows plugins for spawned entities to correctly identify the world entity as the root. This affects `scopedName` results; for example, a spawned model's pose topic changes from `/<model_name>/pose` to `/model/<model_name>/pose` to maintain consistency with pre-existing models. [Migration.md:100-112]()

### Component Registration
Component `typeId` is now `constexpr`. Registration is strictly enforced via the `GZ_SIM_REGISTER_COMPONENT` macro before instantiation. [Migration.md:113-117](), [src/Component_TEST.cc:48-88]()

Sources: [Migration.md:8-117](), [src/Component_TEST.cc:48-88]()

---

## Gazebo Sim 9.x to 10.0 Migration

### Qt6 Framework Upgrade
The GUI framework migrated from Qt5 to Qt6. All custom GUI plugins must be ported using the `gz-gui` migration guides. [Migration.md:121-125]()

### Configuration API
Macros in `config.hh` have been replaced by functional accessors to improve encapsulation: [Migration.md:129-147]()

| Removed Macro | Replacement Function |
|--------------|---------------------|
| `GZ_SIM_GUI_CONFIG_PATH` | `gz::sim::getGUIConfigPath()` |
| `GZ_SIM_SYSTEM_CONFIG_PATH` | `gz::sim::getSystemConfigPath()` |
| `GZ_SIM_SERVER_CONFIG_PATH` | `gz::sim::getServerConfigPath()` |
| `GZ_SIM_PLUGIN_INSTALL_DIR` | `gz::sim::getPluginInstallDir()` |
| `GZ_SIM_GUI_PLUGIN_INSTALL_DIR` | `gz::sim::getGUIPluginInstallDir()` |
| `GZ_SIM_WORLD_INSTALL_DIR` | `gz::sim::getWorldInstallDir()` |

### Factory API Changes
The `Factory::Register` and `Factory::Unregister` methods now require `RegistrationObjectId` for safety. [Migration.md:148-155]()

Sources: [Migration.md:119-155]()

---

## Case Study: ArduPilot Plugin Migration

Migrating a Gazebo classic `ModelPlugin` to a `gz-sim` System involves shifting from a callback-based architecture to the Entity-Component-System (ECS) pattern. [tutorials/migrating_ardupilot_plugin.md:3-8]()

### 1. Header and Namespace Changes
Legacy Gazebo headers (e.g., `gazebo/physics/physics.hh`) are replaced by `gz/sim/System.hh`. The plugin must now reside in the `gz::sim::systems` namespace and inherit from specific `ISystem` interfaces. [tutorials/migrating_ardupilot_plugin.md:65-114]()

**ArduPilot Plugin Inheritance Mapping**
```mermaid
classDiagram
    class ModelPlugin {
        <<Legacy>>
        +Load(ModelPtr, ElementPtr)
        +OnUpdate()
    }
    class ArduPilotPlugin {
        +Configure(Entity, Element, ECM, EventMgr)
        +PreUpdate(UpdateInfo, ECM)
        +PostUpdate(UpdateInfo, ECM)
    }
    class ISystemConfigure { <<interface>> }
    class ISystemPreUpdate { <<interface>> }
    class ISystemPostUpdate { <<interface>> }

    ISystemConfigure <|-- ArduPilotPlugin
    ISystemPreUpdate <|-- ArduPilotPlugin
    ISystemPostUpdate <|-- ArduPilotPlugin
```

### 2. Implementation Mapping
- **Load** → **Configure**: Used for SDF parsing and initial entity discovery. [tutorials/migrating_ardupilot_plugin.md:118-135]()
- **OnUpdate** → **PreUpdate/PostUpdate**: Split into "Write" (PreUpdate) and "Read" (PostUpdate) phases. [tutorials/migrating_ardupilot_plugin.md:137-164]()

### 3. Data Access (ECS Pattern)
Instead of calling `model->GetWorldPose()`, plugins query the `EntityComponentManager` (ECM) for specific components like `components::Pose` or `components::AngularVelocity`. [tutorials/migrating_ardupilot_plugin.md:208-215]()

Sources: [tutorials/migrating_ardupilot_plugin.md:1-220]()

---

## Rebranding: Ignition to Gazebo

Version 7.0 introduced the major rebranding from `ignition-gazebo` to `gz-sim`.

### Namespace and Library Mapping
| Category | Old (Ignition) | New (Gazebo) |
|----------|----------------|--------------|
| C++ Namespace | `ignition::gazebo` | `gz::sim` |
| Python Module | `ignition.gazebo` | `gz.sim7` (or current version) |
| CMake Package | `ignition-gazebo7` | `gz-sim7` |
| Env Var | `IGN_GAZEBO_RESOURCE_PATH` | `GZ_SIM_RESOURCE_PATH` |

### Python Migration
Python scripts must update imports to include the major version suffix:
```python
# Old
from ignition.gazebo import SimpleSystem
# New
from gz.sim7 import SimpleSystem
```

---

## Component Factory Migration

The `gz::sim::components::Factory` manages the lifecycle and instantiation of all simulation components. [include/gz/sim/components/Factory.hh:45-50]()

### Registration and Creation Flow
Modern registration requires the `GZ_SIM_REGISTER_COMPONENT` macro which associates a string name with a component type and assigns a unique `ComponentTypeId`. [src/Component_TEST.cc:48-51]()

**Component Lifecycle Data Flow**
```mermaid
sequenceDiagram
    participant App as Plugin/System
    participant Factory as gz::sim::components::Factory
    participant ECM as gz::sim::EntityComponentManager

    App->>Factory: GZ_SIM_REGISTER_COMPONENT("gz_sim_components.MyComp")
    Note over Factory: Assigns unique ComponentTypeId
    App->>ECM: CreateComponent(entity, MyComp(data))
    ECM->>Factory: New(ComponentTypeId, data)
    Factory-->>ECM: std::unique_ptr<BaseComponent>
    ECM->>ECM: Store in EntityComponentManagerPrivate::components
```

Sources: [src/ComponentFactory_TEST.cc:43-59](), [include/gz/sim/components/Factory.hh:80-100](), [src/EntityComponentManager.cc:51-168]()

---

## Summary of Breaking Changes by Version

| Version | Change | Impact |
|---------|--------|--------|
| **11.0** | `Model`/`World` Destructors | No longer virtual; cannot delete via base pointer. [Migration.md:23-28]() |
| **10.0** | Qt6 Upgrade | Requires porting of all GUI plugins. [Migration.md:121-125]() |
| **9.0** | `*VelocityCmd` deletion | Commands are cleared each step and must be reapplied. [Migration.md:162-166]() |
| **9.0** | System Priority | Core systems (Physics, UserCommands) have explicit priorities. [Migration.md:167-170]() |
| **6.0** | ECM Performance | `CreateComponent` returns pointers instead of keys. [Migration.md:178-203]() |

Sources: [Migration.md:1-212]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/CODEOWNERS](.github/CODEOWNERS)
- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-collection-labeler.yml](.github/workflows/pr-collection-labeler.yml)
- [.github/workflows/triage.yml](.github/workflows/triage.yml)
- [README.md](README.md)
- [codecov.yml](codecov.yml)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [include/gz/sim/EntityComponentManager.hh](include/gz/sim/EntityComponentManager.hh)
- [src/systems/joint_state_publisher/JointStatePublisher.cc](src/systems/joint_state_publisher/JointStatePublisher.cc)
- [src/systems/joint_state_publisher/JointStatePublisher.hh](src/systems/joint_state_publisher/JointStatePublisher.hh)
- [test/CMakeLists.txt](test/CMakeLists.txt)
- [test/benchmark/CMakeLists.txt](test/benchmark/CMakeLists.txt)
- [test/benchmark/each.cc](test/benchmark/each.cc)
- [test/benchmark/ecm_serialize.cc](test/benchmark/ecm_serialize.cc)
- [test/benchmark/server_run.cc](test/benchmark/server_run.cc)
- [test/benchmark/utils_benchmark.cc](test/benchmark/utils_benchmark.cc)
- [test/helpers/ResetUtils.hh](test/helpers/ResetUtils.hh)
- [test/helpers/Subscription.hh](test/helpers/Subscription.hh)
- [test/helpers/TestFixture.hh](test/helpers/TestFixture.hh)
- [test/integration/cpu_lidar_system.cc](test/integration/cpu_lidar_system.cc)
- [test/integration/reset.cc](test/integration/reset.cc)
- [test/integration/reset_detachable_joint.cc](test/integration/reset_detachable_joint.cc)
- [test/integration/reset_sensors.cc](test/integration/reset_sensors.cc)
- [test/worlds/3k_shapes.sdf](test/worlds/3k_shapes.sdf)
- [test/worlds/reset.sdf](test/worlds/reset.sdf)
- [tools/gl-test.py](tools/gl-test.py)
- [tutorials/migrating_ardupilot_plugin.md](tutorials/migrating_ardupilot_plugin.md)

</details>



This page documents the testing setup for `gz-sim`, covering the GitHub Actions CI configuration, test categories, benchmark infrastructure, headless rendering setup, and specialized test helper utilities.

## Continuous Integration

CI is primarily driven by GitHub Actions, with workflows defined in [.github/workflows/ci.yml:1-87](). The infrastructure is designed to validate the codebase across multiple Ubuntu distributions (Noble and Resolute) and configurations.

### CI Workflows and Jobs

| Job | Name | Trigger | Key Flags / Characteristics |
|---|---|---|---|
| `noble-ci` | Ubuntu Noble CI | PR / Push | Uses `action-gz-ci@noble`. Standard build with GUI enabled. [.github/workflows/ci.yml:18-35]() |
| `noble-ci-disable-gui` | Ubuntu Noble CI (GUI disabled) | PR / Push | `-DENABLE_GUI=OFF`. Runs `cppcheck` and `cpplint`. [.github/workflows/ci.yml:36-52]() |
| `resolute-ci` | Ubuntu Resolute CI | PR / Push | Validates compatibility with the Resolute distribution. [.github/workflows/ci.yml:53-70]() |
| `resolute-ci-disable-gui` | Ubuntu Resolute CI (GUI disabled) | PR / Push | Headless variant for Resolute. [.github/workflows/ci.yml:71-87]() |

**Diagram: CI Pipeline and Build Matrix**

```mermaid
flowchart TD
    subgraph "GitHub Actions Trigger"
        PR["Pull Request"]
        PUSH["Push to Main/Branch"]
    end

    PR --> JOBS
    PUSH --> JOBS

    subgraph JOBS ["CI Jobs"]
        N_GUI["noble-ci\n(Full Build)"]
        N_NOGUI["noble-ci-disable-gui\n(Headless + Linting)"]
        R_GUI["resolute-ci\n(Distro Check)"]
        R_NOGUI["resolute-ci-disable-gui\n(Headless Check)"]
    end

    subgraph "noble-ci Steps"
        S1["Checkout"]
        S2["Setup Python"]
        S3["Pre-commit hooks"]
        S4["Compile & Test\n(RelWithDebInfo)"]
    end

    N_GUI --> S1
    S1 --> S2 --> S3 --> S4
```

Sources: [.github/workflows/ci.yml:1-87]()

### Headless Rendering and Xvfb

Because many integration tests involve rendering (sensors and GUI), a display environment is required even in headless CI.

1.  **`before_cmake.sh`**: This script initializes a virtual framebuffer using `Xvfb`. It exports `DISPLAY=:1.0`, sets `RENDER_ENGINE_VALUES=ogre2`, and overrides the Mesa GL version to 3.3 to ensure compatibility with `gz-rendering`. [.github/ci/before_cmake.sh:1-10]()
2.  **`packages.apt`**: Lists the required system dependencies for testing, including `xvfb`, `mesa-utils`, `x11-utils`, and various `libgz` rotary components. [.github/ci/packages.apt:1-53]()

Sources: [.github/ci/before_cmake.sh:1-10](), [.github/ci/packages.apt:50-52]()

## Test Directory Structure

The repository organizes tests by scope and purpose within the `test/` directory. [test/CMakeLists.txt:1-15]() manages these subdirectories:

*   **`integration/`**: Full system tests involving the `Server`, `SimulationRunner`, and multiple plugins. [test/CMakeLists.txt:10]()
*   **`performance/`**: Tests focusing on execution timing and throughput. [test/CMakeLists.txt:11]()
*   **`benchmark/`**: Micro-benchmarks using the Google Benchmark framework. [test/CMakeLists.txt:9]()
*   **`regression/`**: Targeted tests created to ensure previously fixed bugs do not reappear. [test/CMakeLists.txt:13]()
*   **`plugins/`**: Source code for mock plugins used specifically for testing (e.g., `MockSystem`). [test/CMakeLists.txt:12]()

Sources: [test/CMakeLists.txt:1-15](), [README.md:143-148]()

## Benchmark Infrastructure

The `test/benchmark/` directory contains performance benchmarks that measure the efficiency of core components like the `EntityComponentManager` (ECM) and `Server`.

### ECM Benchmarks
Benchmarks such as `each.cc` measure the overhead of iterating through entities with specific components using `Each` (cached) vs `EachNoCache`. [test/benchmark/each.cc:75-123](). 
*   **`EntityComponentManagerFixture`**: Sets up a manager populated with a configurable number of matching and non-matching entities. [test/benchmark/each.cc:45-73]()
*   **`ManyComponentFixture`**: Evaluates the performance impact of entity complexity by attaching up to 10 components per entity. [test/benchmark/each.cc:125-153]()

### Serialization Benchmarks
`ecm_serialize.cc` evaluates the time and size cost of serializing simulation state to Protobuf messages. [test/benchmark/ecm_serialize.cc:74-149]()
*   Tests measure serialization for varying entity counts (10 to 1000) and component counts (1 to 5). [test/benchmark/ecm_serialize.cc:134-149]()

Sources: [test/benchmark/CMakeLists.txt:1-20](), [test/benchmark/each.cc:45-214](), [test/benchmark/ecm_serialize.cc:74-149]()

## Test Helper Utilities

`gz-sim` provides several helper classes to simplify writing robust integration tests. These are located in `test/helpers/`.

### `InternalFixture<T>` and Environment Setup

The `InternalFixture` (defined in `EnvTestFixture.hh`) ensures that the environment is correctly configured before the simulation starts. It handles:
*   Setting `GZ_SIM_SYSTEM_PLUGIN_PATH` to find test plugins.
*   Setting `GZ_SIM_RESOURCE_PATH` to find test worlds.

Sources: [test/integration/reset_sensors.cc:57-77]()

### `Subscription<MessageT>`

A templated helper that simplifies checking asynchronous transport messages. It wraps `gz::transport::Node::Subscribe` and provides a mechanism to track message counts and store the latest received data. [test/helpers/Subscription.hh:35-167]()

**Key Functions:**
*   `Subscribe()`: Connects to a `gz-transport` topic. [test/helpers/Subscription.hh:54-72]()
*   `Count()`: Returns the number of messages received since subscription. [test/helpers/Subscription.hh:113-116]()
*   `Last()`: Retrieves the most recent message received. [test/helpers/Subscription.hh:101-104]()

Sources: [test/helpers/Subscription.hh:35-167](), [test/integration/reset_sensors.cc:122-123]()

### `MockSystem`

The `MockSystem` is a versatile plugin used to inspect the simulation loop from the inside. It exposes counters and callbacks for all `ISystem` interfaces (`Configure`, `PreUpdate`, `Update`, `PostUpdate`, `Reset`).

**Usage Example:**
```cpp
this->mockSystem->resetCallback = [](const sim::UpdateInfo &_info, sim::EntityComponentManager &) {
    EXPECT_EQ(0u, _info.iterations);
    EXPECT_EQ(std::chrono::steady_clock::duration{0}, _info.simTime);
};
```
Sources: [test/integration/reset_sensors.cc:138-144](), [test/integration/reset_sensors.cc:69-71]()

**Diagram: Test Infrastructure Code Entities**

```mermaid
classDiagram
    class Server {
        +Run(paused, iterations)
        +AddSystem(system)
        +IterationCount()
    }
    class MockSystem {
        +preUpdateCallCount : uint64
        +resetCallCount : uint64
        +configureCallback : function
        +resetCallback : function
    }
    class Subscription~T~ {
        +Subscribe(node, topic)
        +Count() uint64
        +Last() T
    }
    class EntityComponentManager {
        +Each(callable)
        +State() msgs::SerializedState
        +CreateEntity()
    }

    Server --> MockSystem : "updates"
    MockSystem --|> System : "implements"
    Subscription --> "gz-transport" : "uses"
    MockSystem --> EntityComponentManager : "accesses in callbacks"
```

Sources: [test/integration/reset_sensors.cc:115-146](), [test/helpers/Subscription.hh:35-167](), [test/benchmark/each.cc:45-73]()

## Crash Reporting and Debugging

The build system utilizes `backward-cpp` to provide detailed stack traces in the event of a test crash. This is supported by system libraries including `binutils-dev`, `libdw-dev`, and `libdwarf-dev`. [.github/ci/packages.apt:1-5]()

### Crash Reporting Library
The repository includes `backward-cpp` as a vendor dependency (often referenced in build scripts) to ensure that even in non-interactive CI environments, developers receive actionable debugging information from segmentation faults or aborts.

Sources: [.github/ci/packages.apt:1-5](), [README.md:121-126]()

---

# Page: Advanced Plugin Patterns

# Advanced Plugin Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/plugin/command_actor/CMakeLists.txt](examples/plugin/command_actor/CMakeLists.txt)
- [examples/plugin/custom_component/CMakeLists.txt](examples/plugin/custom_component/CMakeLists.txt)
- [examples/plugin/custom_sensor_system/CMakeLists.txt](examples/plugin/custom_sensor_system/CMakeLists.txt)
- [examples/plugin/gui_system_plugin/CMakeLists.txt](examples/plugin/gui_system_plugin/CMakeLists.txt)
- [examples/plugin/hello_world/CMakeLists.txt](examples/plugin/hello_world/CMakeLists.txt)
- [examples/plugin/rendering_plugins/CMakeLists.txt](examples/plugin/rendering_plugins/CMakeLists.txt)
- [examples/plugin/system_plugin/CMakeLists.txt](examples/plugin/system_plugin/CMakeLists.txt)
- [examples/scripts/python_api/systems/test_system.py](examples/scripts/python_api/systems/test_system.py)
- [examples/scripts/python_api/testFixture.py](examples/scripts/python_api/testFixture.py)
- [examples/scripts/reinforcement_learning/simple_cart_pole/README.md](examples/scripts/reinforcement_learning/simple_cart_pole/README.md)
- [examples/scripts/reinforcement_learning/simple_cart_pole/cart_pole.sdf](examples/scripts/reinforcement_learning/simple_cart_pole/cart_pole.sdf)
- [examples/scripts/reinforcement_learning/simple_cart_pole/cart_pole_env.py](examples/scripts/reinforcement_learning/simple_cart_pole/cart_pole_env.py)
- [examples/standalone/custom_server/CMakeLists.txt](examples/standalone/custom_server/CMakeLists.txt)
- [examples/standalone/each_performance/CMakeLists.txt](examples/standalone/each_performance/CMakeLists.txt)
- [examples/standalone/external_ecm/CMakeLists.txt](examples/standalone/external_ecm/CMakeLists.txt)
- [examples/standalone/gtest_setup/CMakeLists.txt](examples/standalone/gtest_setup/CMakeLists.txt)
- [examples/standalone/light_control/CMakeLists.txt](examples/standalone/light_control/CMakeLists.txt)
- [examples/standalone/multi_lrauv_race/CMakeLists.txt](examples/standalone/multi_lrauv_race/CMakeLists.txt)
- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [python/CMakeLists.txt](python/CMakeLists.txt)
- [python/src/gz/common/_gz_common_pybind11.cc](python/src/gz/common/_gz_common_pybind11.cc)
- [python/src/gz/sim/InstallationDirectories.cc](python/src/gz/sim/InstallationDirectories.cc)
- [python/src/gz/sim/InstallationDirectories.hh](python/src/gz/sim/InstallationDirectories.hh)
- [python/src/gz/sim/_gz_sim_pybind11.cc](python/src/gz/sim/_gz_sim_pybind11.cc)
- [python/test/actor_TEST.py](python/test/actor_TEST.py)
- [python/test/joint_TEST.py](python/test/joint_TEST.py)
- [python/test/model_TEST.py](python/test/model_TEST.py)
- [python/test/testFixture_TEST.py](python/test/testFixture_TEST.py)
- [python/test/world_TEST.py](python/test/world_TEST.py)
- [src/cmd/model_main.cc](src/cmd/model_main.cc)
- [src/gui/PathManager.cc](src/gui/PathManager.cc)
- [src/systems/websocket_server/CMakeLists.txt](src/systems/websocket_server/CMakeLists.txt)
- [src/systems/websocket_server/WebsocketServer.cc](src/systems/websocket_server/WebsocketServer.cc)
- [src/systems/websocket_server/WebsocketServer.hh](src/systems/websocket_server/WebsocketServer.hh)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [test/integration/websocket_server.cc](test/integration/websocket_server.cc)
- [tools/.codespell_ignore_words](tools/.codespell_ignore_words)
- [tools/pyproject.toml](tools/pyproject.toml)
- [tutorials.md.in](tutorials.md.in)
- [tutorials/detachable_joints.md](tutorials/detachable_joints.md)
- [tutorials/distributed_simulation.md](tutorials/distributed_simulation.md)
- [tutorials/levels.md](tutorials/levels.md)
- [tutorials/log.md](tutorials/log.md)
- [tutorials/migration_plugins.md](tutorials/migration_plugins.md)
- [tutorials/migration_sdf.md](tutorials/migration_sdf.md)
- [tutorials/pause_run_simulation.md](tutorials/pause_run_simulation.md)
- [tutorials/python_interfaces.md](tutorials/python_interfaces.md)
- [tutorials/reset_simulation.md](tutorials/reset_simulation.md)
- [tutorials/resources.md](tutorials/resources.md)
- [tutorials/terminology.md](tutorials/terminology.md)

</details>



This page documents the advanced system plugin interfaces in `gz-sim` that go beyond the core update loop callbacks. It covers `ISystemReset` for optimized simulation reset handling, `ISystemConfigurePriority` for controlling execution order, `ISystemConfigureParameters` for integration with the `gz-transport` parameter registry, dynamic runtime loading of systems via transport services, and patterns for Python-based system plugins.

For the basic plugin creation guide (CMake setup, `GZ_ADD_PLUGIN`, SDF parsing in `Configure`), see [Creating System Plugins](#7.7). For a description of the standard `PreUpdate` / `Update` / `PostUpdate` loop phases, see [Simulation Loop and Systems](#3.3). For internals of how `SystemLoader` and `SystemManager` load and activate systems, see [System Plugin Loading](#3.4).

---

## System Interface Architecture

All system plugin interfaces are declared in `include/gz/sim/System.hh`. A plugin class inherits from `gz::sim::System` plus one or more `ISystem*` interfaces; each interface corresponds to a distinct callback invoked by simulation management classes.

**System Interfaces and Their Invocation Points**

```mermaid
classDiagram
    class "gz::sim::System" {
        +PriorityType kDefaultPriority$
        +typedef int32_t PriorityType
    }
    class "ISystemConfigure" {
        <<interface>>
        +Configure(Entity, sdf_Element, ECM, EventManager)
    }
    class "ISystemConfigurePriority" {
        <<interface>>
        +ConfigurePriority() PriorityType
    }
    class "ISystemConfigureParameters" {
        <<interface>>
        +ConfigureParameters(ParametersRegistry, ECM)
    }
    class "ISystemPreUpdate" {
        <<interface>>
        +PreUpdate(UpdateInfo, ECM)
    }
    class "ISystemUpdate" {
        <<interface>>
        +Update(UpdateInfo, ECM)
    }
    class "ISystemPostUpdate" {
        <<interface>>
        +PostUpdate(UpdateInfo, const ECM)
    }
    class "ISystemReset" {
        <<interface>>
        +Reset(UpdateInfo, ECM)
    }
    "gz::sim::System" <|-- "ISystemConfigure"
    "gz::sim::System" <|-- "ISystemConfigurePriority"
    "gz::sim::System" <|-- "ISystemConfigureParameters"
    "gz::sim::System" <|-- "ISystemPreUpdate"
    "gz::sim::System" <|-- "ISystemUpdate"
    "gz::sim::System" <|-- "ISystemPostUpdate"
    "gz::sim::System" <|-- "ISystemReset"
```

Sources: [tutorials/create_system_plugins.md:15-40]()

The table below maps each interface to where it is invoked in the codebase:

| Interface | Required method | Invoked by |
|---|---|---|
| `ISystemConfigure` | `Configure(...)` | `SystemManager::AddSystemImpl` |
| `ISystemConfigurePriority` | `ConfigurePriority()` | `SystemManager::ActivatePendingSystems` |
| `ISystemConfigureParameters` | `ConfigureParameters(...)` | `SystemManager::ActivatePendingSystems` |
| `ISystemPreUpdate` | `PreUpdate(...)` | `SimulationRunner::UpdateSystems` |
| `ISystemUpdate` | `Update(...)` | `SimulationRunner::UpdateSystems` |
| `ISystemPostUpdate` | `PostUpdate(...)` | per-system worker threads |
| `ISystemReset` | `Reset(...)` | `SystemManager::Reset` |

Sources: [tutorials/create_system_plugins.md:15-40]()

---

## `ISystemConfigurePriority` — Execution Ordering

### Purpose
By default all systems share `System::kDefaultPriority`. Implementing `ISystemConfigurePriority` lets a plugin declare a fixed `PriorityType` (`int32_t`) so that `SystemManager` inserts it into the correct bucket in the priority-ordered map it maintains for each phase. Lower numeric values execute first.

### How it works
When `SystemManager::ActivatePendingSystems()` processes a system that exposes `ISystemConfigurePriority`, it calls `ConfigurePriority()` and uses the returned value as the map key. Additionally, the priority can be overridden via the `<priority>` element in the plugin's SDF configuration.

**Priority Ordering in System Activation**

```mermaid
sequenceDiagram
    participant SM as "SystemManager::ActivatePendingSystems"
    participant ICP as "ISystemConfigurePriority"
    participant SDF as "sdf::Element (Plugin Config)"
    participant Map as "PrioritizedSystems Map"

    SM->>ICP: "ConfigurePriority()"
    ICP-->>SM: "returns kPriority (e.g. 64)"
    SM->>SDF: "HasElement('priority')?"
    SDF-->>SM: "yes, value is 10"
    Note over SM: "Override priority to 10"
    SM->>Map: "map[10].push_back(system)"
```

Sources: [tutorials/create_system_plugins.md:56-64]()

---

## `ISystemReset` — Simulation Reset Handling

### Purpose
When the simulation is reset (e.g., via the `/world/<world_name>/control` service), `SystemManager::Reset(...)` is called. If a system implements `ISystemReset`, its `Reset` method is invoked. This allows the plugin to perform optimized re-initialization of internal state without requiring the system to be fully reloaded from the shared library.

### Reset Trigger Flow
If a system does **not** implement `ISystemReset`, `SystemManager` will attempt to reload the plugin from its library using the stored SDF configuration. Systems created in-memory (without a backing plugin library) that do not implement `Reset` cannot be reloaded.

**SystemManager::Reset Call Chain**

```mermaid
sequenceDiagram
    participant SR as "SimulationRunner"
    participant SM as "SystemManager"
    participant SysR as "ISystemReset"
    participant SL as "SystemLoader"

    SR->>SM: "Reset(info, ecm)"
    SM->>SM: "Clear active interface vectors"
    loop "For each system in manager"
        alt "Implements ISystemReset"
            SM->>SysR: "Reset(info, ecm)"
            SM->>SM: "Move to pendingSystems"
        else "Does NOT implement ISystemReset"
            SM->>SM: "Store PluginInfo (name, fname, sdf)"
            SM->>SL: "LoadPlugin(pluginInfo)"
            Note over SM: "System is re-instantiated"
        end
    end
```

Sources: [tutorials/create_system_plugins.md:37-40](), [tutorials/reset_simulation.md:1-20]()

---

## Dynamic Runtime Loading via Transport

Systems can be loaded at runtime without restarting the simulation. This is facilitated by `SystemManager` advertising transport services:

- **Service**: `/world/<world_name>/entity/system/add`
- **Request Type**: `gz::msgs::EntityPlugin_V`
- **Purpose**: Dynamically attaches a plugin to an entity (world, model, or sensor).

### Loading flow
When the service is called, `SystemManager` uses `SystemLoader` to resolve the shared library and instantiate the plugin. The system is then placed in a `pendingSystems` queue and activated at the start of the next simulation step.

**Dynamic Loading Flow**

```mermaid
flowchart TD
    A["transport::Node::Advertise('entity/system/add')"] --> B["SystemManager::EntitySystemAddService"]
    B --> C["SystemLoader::LoadPlugin(sdf::Plugin)"]
    C --> D["AddSystemImpl(...)"]
    D --> E["pendingSystems.push_back(system)"]
    E --> F["ActivatePendingSystems() (Next Step)"]
    F --> G["ISystemConfigure::Configure()"]
```

Sources: [tutorials/resources.md:25-36](), [tutorials/entity_creation.md:1-20]()

---

## Python System Plugins

Gazebo provides a mechanism to write full simulation systems in Python using the `PythonSystemLoader`.

### Implementation
A Python system is a class that implements methods corresponding to the C++ interfaces (e.g., `configure`, `pre_update`). The module must provide a `get_system()` function that returns an instance of this class.

[tutorials/python_interfaces.md:98-128]()

### Integration in SDF
To load a Python system, use the `gz-sim-python-system-loader-system` C++ plugin, providing the module name:

```xml
<plugin filename="gz-sim-python-system-loader-system"
        name="gz::sim::systems::PythonSystemLoader">
    <module_name>my_python_module</module_name>
</plugin>
```

[tutorials/python_interfaces.md:133-143]()

### Reinforcement Learning Example
The Python API is extensively used for Reinforcement Learning (RL). The `TestFixture` class allows a Python script to drive simulation steps and read/write ECM state, facilitating integration with frameworks like `gymnasium`.

[examples/scripts/reinforcement_learning/simple_cart_pole/cart_pole_env.py:31-107]()

**RL Data Flow**

```mermaid
graph LR
    subgraph "Python Process"
        RL["RL Agent (PPO)"] -- "Action" --> Env["GzRewardScorer (Python)"]
        Env -- "Step(5)" --> TF["TestFixture (pybind11)"]
        TF -- "Observation/Reward" --> Env
        Env -- "State" --> RL
    end
    subgraph "gz-sim Server"
        TF -- "RunOnce" --> SR["SimulationRunner"]
        SR -- "Update" --> ECM["EntityComponentManager"]
    end
```

Sources: [examples/scripts/reinforcement_learning/simple_cart_pole/cart_pole_env.py:121-143](), [python/CMakeLists.txt:28-46]()

---

## Multi-Interface Plugin Implementation

A single plugin class can implement any combination of `ISystem*` interfaces. The `GZ_ADD_PLUGIN` macro is used to register these interfaces so that the `SystemLoader` can correctly cast the loaded object.

### Registration Example
```cpp
GZ_ADD_PLUGIN(MySystem,
              gz::sim::System,
              gz::sim::ISystemConfigure,
              gz::sim::ISystemPreUpdate,
              gz::sim::ISystemReset)
```

Sources: [tutorials/create_system_plugins.md:66-76]()

### Interface Logic Recommendations
- **Controllers**: Implement `ISystemPreUpdate` to apply forces/commands before physics: [tutorials/create_system_plugins.md:51-54]().
- **Sensors**: Implement `ISystemPostUpdate` to read the state after physics has settled: [tutorials/create_system_plugins.md:45-46]().
- **Physics**: The core physics engine integration is typically the only user of `ISystemUpdate`: [tutorials/create_system_plugins.md:48-49]().

Sources: [tutorials/create_system_plugins.md:15-54]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ci/after_make.sh](.github/ci/after_make.sh)
- [.github/ci/before_cmake.sh](.github/ci/before_cmake.sh)
- [.github/ci/packages.apt](.github/ci/packages.apt)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/package_xml.yml](.github/workflows/package_xml.yml)
- [CMakeLists.txt](CMakeLists.txt)
- [Changelog.md](Changelog.md)
- [Migration.md](Migration.md)
- [README.md](README.md)
- [docker/Dockerfile.nightly](docker/Dockerfile.nightly)
- [examples/standalone/entity_creation/CMakeLists.txt](examples/standalone/entity_creation/CMakeLists.txt)
- [examples/standalone/joy_to_twist/CMakeLists.txt](examples/standalone/joy_to_twist/CMakeLists.txt)
- [examples/standalone/joystick/CMakeLists.txt](examples/standalone/joystick/CMakeLists.txt)
- [examples/standalone/keyboard/CMakeLists.txt](examples/standalone/keyboard/CMakeLists.txt)
- [examples/standalone/scene_requester/CMakeLists.txt](examples/standalone/scene_requester/CMakeLists.txt)
- [include/gz/sim/Server.hh](include/gz/sim/Server.hh)
- [include/gz/sim/comms/Broker.hh](include/gz/sim/comms/Broker.hh)
- [include/gz/sim/comms/ICommsModel.hh](include/gz/sim/comms/ICommsModel.hh)
- [include/gz/sim/components/Component.hh](include/gz/sim/components/Component.hh)
- [include/gz/sim/components/Factory.hh](include/gz/sim/components/Factory.hh)
- [package.xml](package.xml)
- [src/CMakeLists.txt](src/CMakeLists.txt)
- [src/ComponentFactory.cc](src/ComponentFactory.cc)
- [src/ComponentFactory_TEST.cc](src/ComponentFactory_TEST.cc)
- [src/Component_TEST.cc](src/Component_TEST.cc)
- [src/EntityComponentManager.cc](src/EntityComponentManager.cc)
- [src/EntityComponentManager_TEST.cc](src/EntityComponentManager_TEST.cc)
- [src/SdfEntityCreator.cc](src/SdfEntityCreator.cc)
- [src/Server.cc](src/Server.cc)
- [src/ServerConfig.cc](src/ServerConfig.cc)
- [src/ServerPrivate.cc](src/ServerPrivate.cc)
- [src/ServerPrivate.hh](src/ServerPrivate.hh)
- [src/Server_TEST.cc](src/Server_TEST.cc)
- [src/SimulationRunner.cc](src/SimulationRunner.cc)
- [src/SimulationRunner.hh](src/SimulationRunner.hh)
- [src/SimulationRunner_TEST.cc](src/SimulationRunner_TEST.cc)
- [src/systems/CMakeLists.txt](src/systems/CMakeLists.txt)
- [src/systems/physics/Physics.cc](src/systems/physics/Physics.cc)
- [src/systems/scene_broadcaster/SceneBroadcaster.cc](src/systems/scene_broadcaster/SceneBroadcaster.cc)
- [test/integration/CMakeLists.txt](test/integration/CMakeLists.txt)
- [test/integration/mesh_uri.cc](test/integration/mesh_uri.cc)
- [test/integration/physics_system.cc](test/integration/physics_system.cc)
- [test/integration/scene_broadcaster_system.cc](test/integration/scene_broadcaster_system.cc)
- [test/worlds/CMakeLists.txt](test/worlds/CMakeLists.txt)
- [test/worlds/bounding_boxes.sdf.in](test/worlds/bounding_boxes.sdf.in)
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



This glossary defines codebase-specific terms, jargon, and abbreviations used within `gz-sim`. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the simulation engine.

## Core Simulation Entities

### Entity
The fundamental unit in the simulation, represented as a unique 64-bit integer. Entities represent physical or logical objects like worlds, models, links, joints, and sensors.
*   **Implementation**: `gz::sim::Entity` (alias for `uint64_t`).
*   **Management**: Handled by the `EntityComponentManager` [src/EntityComponentManager.cc:148-166]().

### Component
A data structure attached to an entity that stores specific state or properties (e.g., `Pose`, `Name`, `Inertial`).
*   **Implementation**: Classes inheriting from `gz::sim::components::Component` [src/EntityComponentManager_TEST.cc:50-87]().
*   **Storage**: Managed by the ECM, which tracks created component types and their values [src/EntityComponentManager.cc:143-145]().

### System
A class that implements simulation logic by operating on entities and their components. Systems are categorized into `PreUpdate`, `Update`, and `PostUpdate` phases.
*   **Implementation**: `gz::sim::systems::System` [src/systems/physics/Physics.cc:100-101]().
*   **Lifecycle**: Loaded by `SystemLoader` [src/SimulationRunner.cc:148-151]() and managed by `SystemManager` [src/SimulationRunner.hh:58-59]().

### ECM (Entity-Component Manager)
The central repository for all simulation state. It tracks entity hierarchies, component values, and state changes (one-time vs. periodic).
*   **Key Class**: `gz::sim::EntityComponentManager` [src/EntityComponentManager.cc:51-170]().
*   **Key Method**: `Each<...>()` used to iterate over entities matching a specific component signature.

## Simulation Infrastructure

### SimulationRunner
The class responsible for driving the simulation loop for a single world. It orchestrates system updates, physics stepping, and state synchronization.
*   **Implementation**: `gz::sim::SimulationRunner` [src/SimulationRunner.cc:147-152]().
*   **Data Flow**: Owns the `EntityComponentManager`, `SystemManager`, and `LevelManager` for its world [src/SimulationRunner.hh:49-58]().

### Server
The top-level entry point that manages multiple `SimulationRunner` instances (one per world).
*   **Implementation**: `gz::sim::Server` [src/Server.cc:43-45]().
*   **Configuration**: Uses `ServerConfig` to define initial worlds and plugin loading [src/Server.cc:64-70]().

### Physics System
A system plugin that bridges `gz-sim` with the `gz-physics` library. It translates ECM entities into physics engine objects and steps the world forward.
*   **Implementation**: `gz::sim::systems::Physics` [src/systems/physics/Physics.cc:171-195]().
*   **Features**: Requires a `MinimumFeatureList` including `ForwardStep` and `ConstructSdfWorld` [src/systems/physics/Physics.cc:177-188]().

## Architecture Diagrams

### From Natural Language to Code Entity Space: Simulation Loop
The following diagram maps high-level simulation concepts to the specific C++ classes and functions that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["'The Simulation Loop'"]
        B["'Loading a World'"]
        C["'Running Physics'"]
    end

    subgraph "CodeEntitySpace"
        A --> Runner["SimulationRunner::Step()"]
        Runner --> Pre["ISystemPreUpdate"]
        Runner --> Up["ISystemUpdate"]
        Runner --> Post["ISystemPostUpdate"]
        
        B --> Server["Server::Run()"]
        Server --> SPrivate["ServerPrivate::Run()"]
        SPrivate --> SRunner["SimulationRunner::Run()"]
        
        C --> Phys["systems::Physics::Update()"]
        Phys --> Step["gz::physics::ForwardStep::Step()"]
    end
```
**Sources**: [src/SimulationRunner.cc:112-113](), [src/systems/physics/Physics.cc:177-188](), [src/ServerPrivate.cc:155-205](), [src/Server.cc:154-185]()

### State Management and Synchronization
This diagram illustrates how data flows from the internal ECM to external observers like the GUI or loggers.

```mermaid
graph LR
    subgraph "InternalState"
        ECM["EntityComponentManager"]
        Runner["SimulationRunner"]
    end

    subgraph "CommunicationLayer"
        Broadcaster["SceneBroadcaster"]
        Transport["gz-transport"]
    end

    subgraph "Consumers"
        GUI["gz-sim-gui"]
        Recorder["LogRecord"]
    end

    ECM -- "SerializedStateMap" --> Broadcaster
    Broadcaster -- "gz-transport" --> Transport
    Transport -- "Topic: /world/.../state" --> GUI
    Transport -- "Topic: /world/.../changed_state" --> Recorder
```
**Sources**: [src/EntityComponentManager.cc:108-111](), [src/ServerPrivate.cc:69-84](), [src/SimulationRunner.cc:146-147]()

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **RTF** | Real Time Factor. Ratio of simulation time to real-world time. | [src/SimulationRunner.cc:183-207]() |
| **SDF** | Simulation Description Format. XML format used to describe worlds and models. | [src/SimulationRunner.cc:147-151]() |
| **Step Size** | The fixed time increment for each simulation iteration. | [src/SimulationRunner.cc:175-181]() |
| **Periodic Change** | A component change that happens every step (e.g., Pose). | [src/EntityComponentManager.cc:153-155]() |
| **One-Time Change** | A component change that happens once or infrequently (e.g., Name). | [src/EntityComponentManager.cc:159-161]() |
| **GZ_DISTRIBUTION** | The release name for the current Gazebo distribution (e.g., "Rotary"). | [CMakeLists.txt:7-7]() |
| **Performer** | An entity (usually a model) that triggers level loading in large-scale worlds. | [src/SimulationRunner.cc:67-68]() |

## Data Serialization Formats

### SerializedStateMap
A protobuf message format used to transmit the delta or full state of the ECM over the network.
*   **Usage**: Primary format for state synchronization.
*   **Code Reference**: `gz::msgs::SerializedStateMap` [src/EntityComponentManager.cc:108-111]().

### SerializedEntity
A sub-message within the state map containing all components and their data for a specific entity.
*   **Code Reference**: `gz::msgs::SerializedEntity` [src/EntityComponentManager.cc:94-96]().

**Sources**:
*   `SimulationRunner`: [src/SimulationRunner.cc:147-220](), [src/SimulationRunner.hh:76-143]()
*   `EntityComponentManager`: [src/EntityComponentManager.cc:51-170]()
*   `Physics System`: [src/systems/physics/Physics.cc:170-195]()
*   `Server`: [src/Server.cc:43-141](), [src/ServerPrivate.cc:95-152]()
*   `Build System`: [CMakeLists.txt:1-60]()