# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Docs/build_carla.md](Docs/build_carla.md)
- [Docs/build_devcontainer.md](Docs/build_devcontainer.md)
- [Docs/build_linux_ue5.md](Docs/build_linux_ue5.md)
- [Docs/build_windows_ue5.md](Docs/build_windows_ue5.md)
- [Docs/camera_postprocess_presets.md](Docs/camera_postprocess_presets.md)
- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/download.md](Docs/download.md)
- [Docs/index.md](Docs/index.md)
- [README.md](README.md)
- [Util/ContentVersions.txt](Util/ContentVersions.txt)
- [Util/Docker/.gitignore](Util/Docker/.gitignore)
- [Util/Docker/Base.Dockerfile](Util/Docker/Base.Dockerfile)
- [Util/Docker/Development.Dockerfile](Util/Docker/Development.Dockerfile)
- [Util/Docker/build.sh](Util/Docker/build.sh)
- [Util/Docker/run.sh](Util/Docker/run.sh)
- [mkdocs.yml](mkdocs.yml)

</details>



CARLA is an open-source simulator for autonomous driving research built on Unreal Engine 5.5. It provides a complete platform for developing, training, and validating autonomous driving systems through high-fidelity 3D simulation. CARLA operates as a distributed system with a client-server architecture, where the server runs the Unreal Engine simulation and clients control it via RPC and streaming protocols.

This page provides a high-level overview of CARLA's architecture, core components, and development ecosystem. For detailed information about specific subsystems, refer to the linked sections:
- For architecture details, see [System Architecture](#1.1)
- For release notes and UE5 migration, see [Release and Version History](#1.2)
- For asset distribution, see [Content Management](#1.3)

---

## System Architecture

CARLA employs a three-tier client-server architecture separating simulation logic (Unreal Engine server), communication layer (LibCarla), and user interface (Python API).

**Architecture: Client-Server Communication Flow**

```mermaid
graph TB
    subgraph "User Space (Python)"
        PY_SCRIPTS["Python Scripts<br/>(manual_control.py)"]
        PY_API["carla.so / carla.pyd<br/>(Boost.Python bindings)"]
    end
    
    subgraph "LibCarla Client (C++)"
        CLIENT["carla::client::Client"]
        WORLD["carla::client::World"]
        RPC_CLIENT["rpclib::client"]
        STREAM_CLIENT["carla::streaming::Client"]
    end
    
    subgraph "Network Layer"
        RPC["RPC (Port 2000)<br/>Commands/Queries"]
        TCP["TCP (Port 2001+)<br/>Sensor Streams"]
    end
    
    subgraph "LibCarla Server (Unreal Plugin)"
        CARLA_SERVER["FTheNewCarlaServer"]
        EPISODE["FCarlaEpisode"]
        WORLD_OBS["FWorldObserver"]
    end
    
    subgraph "Unreal Engine 5.5"
        UE_WORLD["UWorld"]
        ACTORS["AActor Hierarchy<br/>(ACarlaWheeledVehicle)"]
        CHAOS["Chaos Physics"]
        RENDERER["Nanite/Lumen"]
    end
    
    PY_SCRIPTS --> PY_API
    PY_API --> CLIENT
    CLIENT --> RPC_CLIENT
    RPC_CLIENT --> RPC
    RPC --> CARLA_SERVER
    CARLA_SERVER --> EPISODE
    EPISODE --> UE_WORLD
    UE_WORLD --> ACTORS
    ACTORS --> CHAOS
    ACTORS --> RENDERER
    WORLD_OBS --> TCP
    TCP --> STREAM_CLIENT
```

The system separates concerns into distinct layers:
- **Python API Layer**: User-facing interface exposed through the `carla` Python module [Docs/index.md:39-41]().
- **LibCarla Client**: C++ library implementing communication protocols [Docs/core_world.md:46-48]().
- **Network Layer**: Dual-channel communication using `rpclib` for synchronous commands and TCP streaming for asynchronous sensor data [Docs/core_world.md:31-36]().
- **Unreal Engine**: Native simulation environment managing actors, physics (Chaos), and rendering (Nanite/Lumen) [CHANGELOG.md:15-19]().

For details, see [System Architecture](#1.1).

**Sources**: [README.md:12-15](), [Docs/index.md:6-12](), [CHANGELOG.md:13-19](), [Docs/core_world.md:20-48]()

---

## Core Subsystems

**Subsystems: Major Functional Components**

```mermaid
graph LR
    subgraph "Simulation Core"
        SERVER["LibCarla Server"]
        MAP["Map System<br/>(carla::road::Map)"]
        ACTORS["Actor Registry<br/>(FCarlaEpisode)"]
    end
    
    subgraph "Vehicle Systems"
        VEHICLE["Vehicle Physics<br/>(ACarlaWheeledVehicle)"]
        TM["Traffic Manager<br/>(carla::traffic_manager)"]
    end
    
    subgraph "Navigation"
        OPENDRIVE["OpenDRIVE Parser<br/>(carla::opendrive)"]
        WAYPOINT["Waypoint API<br/>(carla.Waypoint)"]
    end
    
    subgraph "Data Collection"
        SENSORS["Sensor Framework<br/>(carla.Sensor)"]
        RGB["RGB Camera"]
        SEMANTIC["Semantic Segmentation"]
    end
    
    SERVER --> MAP
    SERVER --> ACTORS
    ACTORS --> VEHICLE
    ACTORS --> TM
    MAP --> OPENDRIVE
    OPENDRIVE --> WAYPOINT
    ACTORS --> SENSORS
    SENSORS --> RGB
    SENSORS --> SEMANTIC
```

### LibCarla Server and Actors
The server component runs as an Unreal Engine plugin. It manages the episode lifecycle, actor spawning, and destruction [Docs/core_actors.md:67-75](). Actors include vehicles (`ACarlaWheeledVehicle`), walkers, and sensors [Docs/core_actors.md:1-5]().

### Map and Navigation
CARLA uses the OpenDRIVE 1.4 standard for road definitions [Docs/core_map.md:18-21](). The API provides `carla.Map` and `carla.Waypoint` classes to query road topology, lane markings, and junctions [Docs/core_map.md:57-65]().

### Sensors and Data
Sensors are specialized actors that retrieve data (Images, Lidar, etc.) from the environment [Docs/core_sensors.md:1-5](). They use a `listen()` callback mechanism to stream data to the client [Docs/core_sensors.md:63-66]().

**Sources**: [Docs/core_actors.md:1-18](), [Docs/core_map.md:18-21](), [Docs/core_sensors.md:21-26](), [Docs/core_world.md:87-97]()

---

## Development and Build System

CARLA uses a CMake-based build system to manage its complex dependencies across Linux and Windows [CHANGELOG.md:36]().

| Feature | Description |
|---------|-------------|
| **Build Tool** | CMake 3.28+ with Ninja generator [Docs/build_linux_ue5.md:75-76]() |
| **Compiler** | Clang (via UE5 toolchain) on Linux; MSVC 2022 on Windows [Docs/build_windows_ue5.md:42-46]() |
| **Scripts** | `CarlaSetup.sh` (Linux) and `CarlaSetup.bat` (Windows) for environment prep [README.md:94-135]() |
| **Presets** | `Linux-Debug`, `Linux-Development`, `Linux-Release` [Docs/build_linux_ue5.md:137-152]() |

### Build Targets
- **carla-python-api-install**: Compiles and installs the Python bindings [Docs/build_linux_ue5.md:97-99]().
- **launch**: Compiles the server and opens the Unreal Editor [Docs/build_linux_ue5.md:101-105]().
- **package**: Creates a standalone distribution of the simulator [Docs/build_linux_ue5.md:109-111]().

**Sources**: [README.md:81-150](), [Docs/build_linux_ue5.md:1-111](), [Docs/build_windows_ue5.md:1-74]()

---

## Content and Release Management

CARLA maintains a separation between the source code and heavy binary assets (maps, vehicle meshes).

- **UE5 Migration**: Version 0.10.0 moved the platform to Unreal Engine 5.5, enabling Nanite and Lumen [CHANGELOG.md:13-19]().
- **Asset Distribution**: Large assets are hosted on AWS S3 and Google Drive [Util/ContentVersions.txt:1-28]().
- **Version Tracking**: `Util/ContentVersions.txt` maps code releases to specific asset bundles [Util/ContentVersions.txt:30-41]().

For details, see [Content Management](#1.3) and [Release and Version History](#1.2).

**Sources**: [CHANGELOG.md:1-36](), [Util/ContentVersions.txt:1-42](), [README.md:19-21]()

---

## Documentation and Ecosystem

The documentation is built using MkDocs and hosted on ReadTheDocs [README.md:33-35](). It covers:
- **Foundations**: Core concepts of world and client [Docs/index.md:31-33]().
- **Python API Reference**: Detailed method and class descriptions [Docs/index.md:39-41]().
- **Ecosystem**: Integrations with ROS2, Scenic, MathWorks RoadRunner, and InvertedAI [README.md:44-56](), [Docs/index.md:45-52]().

**Sources**: [mkdocs.yml:1-64](), [Docs/index.md:1-58](), [README.md:4-10]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMake/Common.cmake](CMake/Common.cmake)
- [CMake/Dependencies.cmake](CMake/Dependencies.cmake)
- [CMake/Options.cmake](CMake/Options.cmake)
- [CMake/Util.cmake](CMake/Util.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/index.md](Docs/index.md)
- [LibCarla/CMakeLists.txt](LibCarla/CMakeLists.txt)
- [LibCarla/source/carla/client/Actor.cpp](LibCarla/source/carla/client/Actor.cpp)
- [LibCarla/source/carla/client/Actor.h](LibCarla/source/carla/client/Actor.h)
- [LibCarla/source/carla/client/Client.h](LibCarla/source/carla/client/Client.h)
- [LibCarla/source/carla/client/Vehicle.cpp](LibCarla/source/carla/client/Vehicle.cpp)
- [LibCarla/source/carla/client/Vehicle.h](LibCarla/source/carla/client/Vehicle.h)
- [LibCarla/source/carla/client/World.cpp](LibCarla/source/carla/client/World.cpp)
- [LibCarla/source/carla/client/World.h](LibCarla/source/carla/client/World.h)
- [LibCarla/source/carla/client/detail/Client.cpp](LibCarla/source/carla/client/detail/Client.cpp)
- [LibCarla/source/carla/client/detail/Client.h](LibCarla/source/carla/client/detail/Client.h)
- [LibCarla/source/carla/client/detail/Simulator.cpp](LibCarla/source/carla/client/detail/Simulator.cpp)
- [LibCarla/source/carla/client/detail/Simulator.h](LibCarla/source/carla/client/detail/Simulator.h)
- [LibCarla/source/carla/rpc/Command.h](LibCarla/source/carla/rpc/Command.h)
- [PythonAPI/CMakeLists.txt](PythonAPI/CMakeLists.txt)
- [PythonAPI/carla/CMakeLists.txt.in](PythonAPI/carla/CMakeLists.txt.in)
- [Ros2Native/CMakeLists.txt](Ros2Native/CMakeLists.txt)
- [Ros2Native/LibCarlaRos2Native/CMakeLists.txt](Ros2Native/LibCarlaRos2Native/CMakeLists.txt)
- [Unreal/CMakeLists.txt](Unreal/CMakeLists.txt)
- [mkdocs.yml](mkdocs.yml)

</details>



## Purpose and Scope

This document describes the overall architecture of the CARLA simulator, including its client-server model, Unreal Engine 5.5 foundation, major subsystems, and data flow. It explains how the different layers interact and how the codebase is organized to support autonomous driving research.

For information about building CARLA from source, see [Building from Source](). For details about the Python API specifically, see [Python API Architecture](). For sensor-specific architecture, see [Sensor Framework]().

---

## High-Level Architecture

CARLA follows a **client-server architecture** where the server runs the simulation (built on Unreal Engine 5.5) and clients connect to control and observe the simulation state.

### Architecture Overview Diagram
This diagram bridges the conceptual "Natural Language Space" to the "Code Entity Space" by mapping system components to their respective classes and files.

```mermaid
graph TB
    subgraph "Client Space (Python/C++)"
        PythonAPI["carla.Client (Python)"]
        LibCarlaClient["carla::client::detail::Client (C++)"]
        Simulator["carla::client::detail::Simulator"]
        Episode["carla::client::detail::Episode"]
    end
    
    subgraph "Communication Layer (Networking)"
        RPCClient["rpc::client (Port 2000)"]
        StreamingClient["carla::streaming::Client (Port 2001)"]
    end
    
    subgraph "Server Space (Unreal Engine 5.5)"
        CarlaServer["LibCarla-Server"]
        UE5["UnrealEditor (UE5.5)"]
        StreamingServer["carla::streaming::Server"]
        TM["carla::traffic_manager::TrafficManager"]
    end
    
    PythonAPI --> LibCarlaClient
    LibCarlaClient --> RPCClient
    LibCarlaClient --> StreamingClient
    
    RPCClient -->|Commands/Queries| CarlaServer
    CarlaServer --> UE5
    
    StreamingServer -->|Binary Sensor Data| StreamingClient
    UE5 --> StreamingServer
    
    Simulator --> Episode
    Episode --> LibCarlaClient
```

**Sources**: [LibCarla/source/carla/client/detail/Client.h:69-97](), [LibCarla/source/carla/client/detail/Client.cpp:48-58](), [LibCarla/source/carla/client/detail/Simulator.h:49-105]()

---

## Core Architectural Layers

### Layer 1: Unreal Engine 5.5 Foundation
The simulation runs inside an Unreal Engine 5.5 process. This layer handles physics (Chaos), rendering, and asset management. The project is defined as `CarlaUnreal`.

- **Project Path**: `Unreal/CarlaUnreal/CarlaUnreal.uproject` [Unreal/CMakeLists.txt:43-45]()
- **Plugins**: CARLA functionality is extended via Unreal Plugins located in `Unreal/CarlaUnreal/Plugins/Carla` [Unreal/CMakeLists.txt:28-30]().

### Layer 2: LibCarla
`LibCarla` is the core C++ library divided into `client` and `server` components. It is compiled as a standalone library and linked into both the Unreal Engine plugin and the Python API.

- **Client**: Provides the API to control the simulator [LibCarla/source/carla/client/detail/Client.h:69-75]().
- **Server**: Receives commands and manages the simulation state.

**Sources**: [LibCarla/source/carla/client/detail/Client.h:67-69](), [CMakeLists.txt:87-89]()

### Layer 3: RPC and Streaming Communication
CARLA uses two distinct communication channels:

1.  **RPC (Remote Procedure Call)**: Uses the `rpc` library for synchronous commands (e.g., spawning actors, changing weather).
    - `CallAndWait<T>`: Blocking call that returns a response [LibCarla/source/carla/client/detail/Client.cpp:69-78]().
    - `AsyncCall`: Non-blocking fire-and-forget command [LibCarla/source/carla/client/detail/Client.cpp:80-84]().
2.  **Streaming**: Optimized for high-throughput sensor data (e.g., Camera images, Lidar point clouds).
    - Handled by `carla::streaming::Client` [LibCarla/source/carla/client/detail/Client.cpp:54-58]().

**Sources**: [LibCarla/source/carla/client/detail/Client.cpp:48-97](), [LibCarla/source/carla/client/detail/Client.h:67-69]()

---

## Episode and World Management

CARLA organizes simulation state around **Episodes**. Every time a map is loaded or reloaded, a new episode is created with a unique ID.

### Episode Lifecycle Diagram

```mermaid
graph LR
    Client["carla::client::detail::Client"]
    Sim["carla::client::detail::Simulator"]
    Ep["carla::client::detail::Episode"]
    
    Sim -->|"LoadEpisode()"| Client
    Client -->|"load_new_episode"| RPC["RPC Server"]
    RPC -->|"New Episode ID"| Client
    Client -->|"Update"| Ep
    Ep -->|"Listen()"| Stream["Streaming Server"]
```

- **World**: A high-level proxy to the current episode. `carla::client::World` uses an `EpisodeProxy` to interact with the simulator [LibCarla/source/carla/client/World.h:45-48]().
- **Reloading**: `ReloadEpisode` resets settings and restarts the current map [LibCarla/source/carla/client/detail/Simulator.h:72-74]().
- **Snapshots**: The `WorldSnapshot` class provides a consistent view of all actors in a single frame [LibCarla/source/carla/client/World.cpp:98-100]().

**Sources**: [LibCarla/source/carla/client/detail/Simulator.cpp:88-114](), [LibCarla/source/carla/client/World.cpp:24-161](), [LibCarla/source/carla/client/detail/Simulator.h:105-115]()

---

## Actor System Architecture

Actors are the fundamental entities in CARLA. This includes vehicles, walkers, sensors, and traffic lights.

### Actor Entity Mapping

| Code Entity | Purpose | Implementation File |
| :--- | :--- | :--- |
| `carla::client::Actor` | Base class for all simulation entities | [LibCarla/source/carla/client/Actor.h]() |
| `carla::client::Vehicle` | Specialized actor for cars/trucks | [LibCarla/source/carla/client/Vehicle.h]() |
| `carla::client::Walker` | Specialized actor for pedestrians | [LibCarla/source/carla/client/Walker.h]() |
| `carla::client::Sensor` | Base for data-producing actors | [LibCarla/source/carla/client/detail/Simulator.h:42]() |

- **Spawning**: Actors are spawned via `World::SpawnActor` which takes an `ActorBlueprint` and a `Transform` [LibCarla/source/carla/client/World.cpp:122-128]().
- **ID Tracking**: Every actor has a unique `ActorId` used for RPC calls like `SetActorLocation` [LibCarla/source/carla/client/detail/Client.h:200-203]().

**Sources**: [LibCarla/source/carla/client/World.h:111-126](), [LibCarla/source/carla/client/detail/Client.h:188-210]()

---

## Data Flow and Synchronization

### Synchronous vs Asynchronous Mode
CARLA can run in two modes controlled via `rpc::EpisodeSettings` [LibCarla/source/carla/client/World.cpp:52-84]().

- **Asynchronous (Default)**: The server updates as fast as possible. Clients receive data as it arrives.
- **Synchronous**: The server waits for a "tick cue" from the client before advancing the simulation [LibCarla/source/carla/client/detail/Simulator.cpp:103-104]().

### Frame Synchronization Loop
The `Simulator` ensures the client is synchronized with the server frame using `SynchronizeFrame` [LibCarla/source/carla/client/detail/Simulator.cpp:50-67]().

```mermaid
sequenceDiagram
    participant C as carla::client::World
    participant S as carla::client::detail::Simulator
    participant E as carla::client::detail::Episode
    participant SRV as Server
    
    C->>S: Tick()
    S->>SRV: Send Tick Cue
    SRV-->>E: Update State (Frame N)
    S->>S: SynchronizeFrame(N)
    Note over S: Wait until Episode Frame >= N
    S-->>C: Return Frame ID
```

**Sources**: [LibCarla/source/carla/client/detail/Simulator.cpp:50-67](), [LibCarla/source/carla/client/World.cpp:157-161]()

---

## Build System Architecture

CARLA uses a unified CMake build system to manage its complex dependencies and subprojects.

- **Root Project**: Defined in the top-level `CMakeLists.txt` [CMakeLists.txt:40-52]().
- **Options**: Global build toggles (e.g., `BUILD_PYTHON_API`, `ENABLE_ROS2`) are defined in `CMake/Options.cmake` [CMake/Options.cmake:17-69]().
- **Unreal Integration**: The `carla-unreal` target handles the compilation of the Unreal Engine project and its plugins [Unreal/CMakeLists.txt:330-340]().
- **Dependencies**: Key dependencies include `Boost` (Asio, Python, Geometry), `Eigen`, and `rpc` [Unreal/CMakeLists.txt:70-82]().

**Sources**: [CMakeLists.txt:87-105](), [Unreal/CMakeLists.txt:17-45](), [CMake/Options.cmake:149-181]()

---

# Page: Release and Version History

# Release and Version History

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Docs/download.md](Docs/download.md)
- [Util/ContentVersions.txt](Util/ContentVersions.txt)

</details>



This page documents CARLA's version history, release milestones, and distribution mechanisms. It covers the evolution from version 0.5.4 through the current 0.10.0 release, including the major migration from Unreal Engine 4.26 to Unreal Engine 5.5.

---

## Overview

CARLA follows a semantic versioning scheme for its releases. The project currently maintains two primary development tracks:

- **`ue5-dev`**: The current development branch targeting Unreal Engine 5.5 [Docs/download.md:9-10]().
- **`ue4-dev`**: The legacy maintenance branch for the Unreal Engine 4.26 version [Docs/download.md:18-18]().

The most significant transition in CARLA's history occurred with version 0.10.0, which migrated the engine foundation from UE4.26 to UE5.5, introducing breaking changes in physics (PhysX to Chaos), rendering (Lumen/Nanite), and build systems (Make to CMake) [CHANGELOG.md:15-19, 36-36]().

**Sources:** [CHANGELOG.md:1-19](), [Docs/download.md:1-18]()

---

## Version Timeline and Major Milestones

The following diagram illustrates CARLA's release progression and key technological transitions:

```mermaid
timeline
    title CARLA Release Timeline
    section Early Development
        2017-2018 : 0.5.4 - Initial public release
                  : Google Drive distribution begins
    section UE4 Era (0.6.0 - 0.9.15)
        2018 : 0.6.0, 0.7.0, 0.7.1
        2019 : 0.8.0, 0.8.1, 0.8.2, 0.8.3, 0.8.4
             : 0.9.0, 0.9.1, 0.9.2, 0.9.3, 0.9.4
             : Content migrates to AWS S3 (0.9.5+)
        2020 : 0.9.5, 0.9.6, 0.9.7, 0.9.8, 0.9.9, 0.9.10
        2021 : 0.9.11, 0.9.12
        2022 : 0.9.13, 0.9.14
        2023 : 0.9.15 (Final UE4 Release)
    section UE5 Era (0.10.0+)
        2024-Present : 0.10.0 - UE 5.5 Migration
                     : Physics: PhysX -> Chaos
                     : Rendering: Lumen + Nanite
                     : CMake build system
                     : Native ROS2 support
                     : Python 3.8 - 3.12 support
```

**Sources:** [CHANGELOG.md:13-65](), [Util/ContentVersions.txt:9-41]()

---

## CARLA 0.10.0 - Unreal Engine 5.5 Migration

Version 0.10.0 represents a complete architectural overhaul. This release is not backward compatible with 0.9.x assets or scripts that rely on removed APIs.

### Key Changes

| Category | Previous (0.9.x) | Current (0.10.0) |
|----------|------------------|------------------|
| **Unreal Engine** | 4.26 | 5.5 [CHANGELOG.md:15-15]() |
| **Physics Engine** | PhysX | Chaos [CHANGELOG.md:19-19]() |
| **Rendering** | Traditional pipeline | Lumen (Illumination) + Nanite (Geometry) [CHANGELOG.md:16-17]() |
| **Build System** | Make-based | CMake [CHANGELOG.md:36-36]() |
| **Python Support** | 3.7 and below | 3.8, 3.9, 3.10, 3.11, 3.12 [CHANGELOG.md:60-60]() |
| **ROS Integration** | External bridge | Native ROS2 server support [CHANGELOG.md:37-37]() |

### Major Features and Refactors

- **Town 10 Remodel**: Full Nanite support and realistic illumination via Lumen [CHANGELOG.md:16-17, 20-22]().
- **Vehicle Updates**: 13 vehicles remodeled with high detail, including the Nissan Patrol, Dodge Charger, and various utility vehicles [CHANGELOG.md:23-35]().
- **Sensor Refactor**: Semantic and instance segmentation sensors refactored; semantic segmentation now supports visualization in the UE editor but requires Nanite-enabled meshes [CHANGELOG.md:38-40]().
- **New Integrations**: Support for Scenic 3.0 and data-driven traffic via InvertedAI [CHANGELOG.md:41-41, 62-62]().

### Breaking Changes and Removals

- **Python 3.7**: Support dropped [CHANGELOG.md:61-61]().
- **Light Manager**: Removed from API and documentation [CHANGELOG.md:64-64]().
- **RSS**: Functionality removed from documentation [CHANGELOG.md:63-63]().
- **Motion Blur**: Disabled below 1080p resolution to prevent artifacts [CHANGELOG.md:59-59]().

**Sources:** [CHANGELOG.md:13-65]()

---

## Release Channels and Distribution

CARLA provides several channels for accessing the simulator, ranging from stable binaries to experimental nightly builds.

```mermaid
graph TB
    subgraph "Release Sources"
        GH["GitHub Releases"]
        BB["Backblaze S3 (Nightly)"]
        DH["DockerHub"]
    end

    subgraph "Artifact Types"
        Bin["Binary Packages (Linux/Windows)"]
        Whl["Python Wheels (.whl)"]
        Img["Docker Images"]
    end

    GH -->|"Stable"| Bin
    GH -->|"Stable"| Whl
    BB -->|"Experimental"| Bin
    DH -->|"Containerized"| Img

    subgraph "Code Branches"
        UE5Dev["branch: ue5-dev"]
        UE4Dev["branch: ue4-dev"]
    end

    UE5Dev --> GH
    UE5Dev --> BB
    UE4Dev --> GH
```

### 1. Stable Releases
Stable releases are tagged on GitHub. The current stable version is **0.10.0** [Docs/download.md:5-5]().

### 2. Nightly Builds
Automated builds from the `ue5-dev` branch are provided for Linux. These contain the latest features but are considered experimental [Docs/download.md:9-13]().
- **Linux URL**: `https://s3.us-east-005.backblazeb2.com/carla-releases/Linux/Dev/CARLA_UE5_Latest.tar.gz` [Docs/download.md:13-13]()

### 3. Docker Images
Images are available on DockerHub under `carlasim/carla`. Users can pull specific versions or the `latest` tag [Docs/download.md:20-30]().
```sh
docker pull carlasim/carla:0.10.0
docker pull carlasim/carla:latest
```

**Sources:** [Docs/download.md:1-33]()

---

## Content Versioning System

CARLA separates the simulator code from heavy assets (maps, vehicles, props). The mapping between code versions and asset packages is maintained in `Util/ContentVersions.txt`.

### Evolution of Content Storage
- **Google Drive (Legacy)**: Used for versions 0.5.4 through 0.9.4 [Util/ContentVersions.txt:9-22]().
- **AWS S3 (Current)**: Used for versions 0.9.5 and later [Util/ContentVersions.txt:30-41]().

### Content Version Mapping Table (Excerpts)

| CARLA Version | Content Identifier (AWS/GDrive) |
|---------------|---------------------------------|
| **0.10.0 (Latest)** | `20231108_c5101a5` [Util/ContentVersions.txt:41-41]() |
| 0.9.15 | `20231108_c5101a5` [Util/ContentVersions.txt:40-40]() |
| 0.9.5 | `20190404_c7b464a` [Util/ContentVersions.txt:30-30]() |
| 0.9.4 | `10Tc0DMXpfH7W28zwagXsVTjpkhGx3Klz` [Util/ContentVersions.txt:22-22]() |

### Code-to-Content Data Flow
The `ContentVersions.txt` file is the source of truth for setup scripts that automate asset downloads.

```mermaid
graph LR
    subgraph "Local Workspace"
        CV["Util/ContentVersions.txt"]
        CS["CarlaSetup.sh / .bat"]
    end

    subgraph "Remote Storage"
        AWS["carla-assets.s3.amazonaws.com"]
        GD["drive.google.com"]
    end

    CV -->|"Provides ID"| CS
    CS -->|"Fetch if >= 0.9.5"| AWS
    CS -->|"Fetch if < 0.9.5"| GD
    AWS -->|"Extract to"| LocalContent["Unreal/CarlaUnreal/Content/Carla"]
```

**Sources:** [Util/ContentVersions.txt:1-42]()

---

## Latest Maintenance and Fixes (Post-0.10.0)

Recent updates following the 0.10.0 release have focused on hardware compatibility and stability, including:
- **NVIDIA Blackwell Support**: Added support for RTX 50 series with driver 570+ [CHANGELOG.md:3-3]().
- **Compiler Hardening**: Fixed warnings across 20 `LibCarla` files related to signed/unsigned conversions and pessimizing moves [CHANGELOG.md:4-4]().
- **Bug Fixes**: 
    - Resolved RPC server deadlocks on shutdown [CHANGELOG.md:6-6]().
    - Fixed pedestrian bounding boxes using skeletal mesh bounds [CHANGELOG.md:5-5]().
    - Corrected OpenDrive lane width calculations for center lanes [CHANGELOG.md:6-6]().

**Sources:** [CHANGELOG.md:1-11]()

---

# Page: Content Management

# Content Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Docs/download.md](Docs/download.md)
- [Import/README.md](Import/README.md)
- [Util/ContentVersions.txt](Util/ContentVersions.txt)
- [Util/DockerUtils/fbx/src/FBX2OBJ.cpp](Util/DockerUtils/fbx/src/FBX2OBJ.cpp)
- [Util/ImportAssets.sh](Util/ImportAssets.sh)

</details>



## Purpose and Scope

Content Management in CARLA refers to the system for storing, versioning, and distributing large binary assets (maps, vehicles, textures, 3D models) separately from the source code repository. This separation is necessary because CARLA's content assets exceed multiple gigabytes in size, making them impractical to store in the main GitHub repository. This document explains how CARLA manages content versioning, download mechanisms via AWS/Google Drive, and the `ContentVersions.txt` mapping system.

---

## Content Repository Architecture

CARLA maintains a strict separation between code and content assets. The code repository contains logic and build scripts, while the content is hosted on external storage or specialized repositories.

```mermaid
graph TB
    subgraph "Code Management (GitHub)"
        GITHUB["carla-simulator/carla<br/>Branch: ue5-dev"]
        VERSIONS["Util/ContentVersions.txt<br/>Version → Asset ID mapping"]
    end
    
    subgraph "Content Storage & Distribution"
        S3["AWS S3 Bucket<br/>carla-assets.s3.amazonaws.com"]
        GDRIVE["Google Drive<br/>Legacy versions 0.5.4-0.9.4"]
        BACKBLAZE["Backblaze B2<br/>Nightly builds"]
    end
    
    subgraph "Local Workspace"
        IMPORT_DIR["Import/<br/>External package landing"]
        CONTENT_DIR["Unreal/CarlaUnreal/Content/Carla<br/>Target for assets"]
    end
    
    GITHUB --> VERSIONS
    VERSIONS -->|"Maps version to S3 ID"| S3
    VERSIONS -->|"Legacy mapping"| GDRIVE
    S3 -->|"Downloaded .tar.gz"| IMPORT_DIR
    BACKBLAZE -->|"Nightly .tar.gz"| CONTENT_DIR
```

**Content Version Mapping Schema**

The `ContentVersions.txt` file uses two formats depending on the CARLA version:

| CARLA Version | Storage Location | ID Format | Download URL Pattern |
|--------------|------------------|-----------|---------------------|
| 0.5.4 - 0.9.4 | Google Drive | Base64-like ID | `https://drive.google.com/open?id={ID}` |
| 0.9.5 - 0.9.15| AWS S3 | Date + commit hash | `http://carla-assets.s3.amazonaws.com/{ID}.tar.gz` |
| Nightly (UE5) | Backblaze B2 | Filename | `s3.us-east-005.backblazeb2.com/carla-releases/...` |

Sources: [Util/ContentVersions.txt:1-42](), [Docs/download.md:13-18]()

---

## Content Acquisition Mechanisms

### The ContentVersions.txt System

The file `Util/ContentVersions.txt` acts as the single source of truth for which asset package corresponds to a specific CARLA release. 

[Util/ContentVersions.txt:1-3]() states:
> "Here we keep a list of the Google Drive id's of the Content files. The last id in the list it's picked up by the Setup.sh script to download the last version of the contents."

**Key Entries in ContentVersions.txt**:
- **Legacy (Google Drive)**: `0.9.4: 10Tc0DMXpfH7W28zwagXsVTjpkhGx3Klz` [Util/ContentVersions.txt:22-22]()
- **Modern (AWS S3)**: `0.9.15: 20231108_c5101a5` [Util/ContentVersions.txt:40-40]()
- **Latest Pointer**: `Latest: 20231108_c5101a5` [Util/ContentVersions.txt:41-41]()

### Import and Unpacking Workflow

For standalone asset packages or manual imports, CARLA provides a specific directory structure and utility scripts to integrate assets into the Unreal project.

```mermaid
graph LR
    subgraph "Natural Language Space"
        USER_ACT["User places .tar.gz in Import/"]
        RUN_SCRIPT["User runs ImportAssets.sh"]
    end

    subgraph "Code Entity Space"
        IMPORT_PATH["Import/README.md"]
        SCRIPT_EXEC["Util/ImportAssets.sh"]
        UNPACK["tar -xvf"]
    end

    USER_ACT -.-> IMPORT_PATH
    RUN_SCRIPT -.-> SCRIPT_EXEC
    SCRIPT_EXEC -->|"Iterates over"| IMPORT_PATH
    SCRIPT_EXEC -->|"Executes"| UNPACK
```

**Import Procedure**:
1. Users place compressed packages in the `Import/` folder [Import/README.md:4-4]().
2. The `Util/ImportAssets.sh` script parses arguments (like `--dir` for output) [Util/ImportAssets.sh:13-32]().
3. The script searches for all `*.tar.gz` files in `Import/` and extracts them using `tar --keep-newer-files -xvf` [Util/ImportAssets.sh:35-37]().

Sources: [Util/ImportAssets.sh:1-39](), [Import/README.md:1-5]()

---

## Content Evolution (UE4 to UE5)

With the release of CARLA 0.10.0, the content management system underwent significant changes to support Unreal Engine 5.5 features.

### Major Content Changes in 0.10.0
- **Nanite & Lumen**: Content was updated to support Nanite (enabled for Town 10) and Lumen global illumination [CHANGELOG.md:15-17]().
- **Physics Migration**: Assets were migrated from the legacy PhysX engine to the **Chaos** physics engine [CHANGELOG.md:19-19]().
- **Remodeled Assets**: 13 vehicles were completely remodeled with higher detail, including the Nissan Patrol, Dodge Charger, and various utility vehicles like the Firetruck and Ambulance [CHANGELOG.md:23-35]().
- **New Maps**: Addition of `Mine01`, an off-road mining map [CHANGELOG.md:65-65]().

### Semantic Segmentation Visualization
The content pipeline now allows semantic segmentation to be visualized directly within the Unreal Editor for debugging, though this specifically requires meshes with **Nanite** enabled [CHANGELOG.md:38-40]().

Sources: [CHANGELOG.md:13-65]()

---

## Distribution and Nightly Builds

CARLA uses GitHub Actions and external S3-compatible storage to distribute the latest content builds.

```mermaid
graph TB
    subgraph "GitHub Actions"
        WF["ue5_dev.yml"]
        BUILD["Automated Build Process"]
    end

    subgraph "Distribution"
        DOCKER["DockerHub<br/>carlasim/carla:latest"]
        NIGHTLY_S3["Backblaze B2<br/>CARLA_UE5_Latest.tar.gz"]
    end

    WF --> BUILD
    BUILD -->|"Push Image"| DOCKER
    BUILD -->|"Upload Archive"| NIGHTLY_S3
```

- **Nightly Builds**: Automated builds from the `ue5-dev` branch are hosted on Backblaze B2 [Docs/download.md:9-13]().
- **Docker Distribution**: Official releases and the latest development versions are available via DockerHub using `docker pull carlasim/carla:latest` [Docs/download.md:22-32]().
- **Version History**: The `CHANGELOG.md` tracks major content milestones, such as the transition to UE5 and the addition of specialized hardware support like NVIDIA RTX 50 series [CHANGELOG.md:1-15]().

Sources: [Docs/download.md:1-32](), [CHANGELOG.md:1-15]()

---

## Technical Utilities for Content

### FBX to OBJ Conversion
For asset processing, CARLA includes utilities like `FBX2OBJ.cpp` which utilizes the Autodesk FBX SDK to convert and prepare meshes.

- **Material Mapping**: The utility maps FBX node names to specific CARLA materials (Road, Sidewalk, Crosswalk, Grass) based on naming conventions (e.g., "Road_Road", "Road_Marking") [Util/DockerUtils/fbx/src/FBX2OBJ.cpp:64-79]().
- **Coordinate Transformation**: It applies a -90 degree rotation on the X-axis to the root node to align with CARLA's coordinate system during export [Util/DockerUtils/fbx/src/FBX2OBJ.cpp:196-196]().

Sources: [Util/DockerUtils/fbx/src/FBX2OBJ.cpp:12-208]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMake/Toolchain.cmake](CMake/Toolchain.cmake)
- [CMakePresets.json](CMakePresets.json)
- [CarlaSetup.bat](CarlaSetup.bat)
- [CarlaSetup.sh](CarlaSetup.sh)
- [Docs/adv_recorder.md](Docs/adv_recorder.md)
- [Docs/adv_rendering_options.md](Docs/adv_rendering_options.md)
- [Docs/adv_synchrony_timestep.md](Docs/adv_synchrony_timestep.md)
- [Docs/adv_traffic_manager.md](Docs/adv_traffic_manager.md)
- [Docs/build_carla.md](Docs/build_carla.md)
- [Docs/build_devcontainer.md](Docs/build_devcontainer.md)
- [Docs/build_docker.md](Docs/build_docker.md)
- [Docs/build_linux_ue5.md](Docs/build_linux_ue5.md)
- [Docs/build_windows_ue5.md](Docs/build_windows_ue5.md)
- [Docs/camera_postprocess_presets.md](Docs/camera_postprocess_presets.md)
- [Docs/img/map_customization/BP_Weather.jpg](Docs/img/map_customization/BP_Weather.jpg)
- [Docs/img/vehicle_telemetry.png](Docs/img/vehicle_telemetry.png)
- [Docs/ros_documentation.md](Docs/ros_documentation.md)
- [Docs/start_quickstart.md](Docs/start_quickstart.md)
- [Docs/tuto_D_contribute_assets.md](Docs/tuto_D_contribute_assets.md)
- [Docs/tuto_G_control_vehicle_physics.md](Docs/tuto_G_control_vehicle_physics.md)
- [README.md](README.md)
- [Util/Docker/.gitignore](Util/Docker/.gitignore)
- [Util/Docker/Base.Dockerfile](Util/Docker/Base.Dockerfile)
- [Util/Docker/Development.Dockerfile](Util/Docker/Development.Dockerfile)
- [Util/Docker/build.sh](Util/Docker/build.sh)
- [Util/Docker/run.sh](Util/Docker/run.sh)
- [Util/SetupUtils/InstallPrerequisites.bat](Util/SetupUtils/InstallPrerequisites.bat)
- [Util/SetupUtils/InstallPrerequisites.sh](Util/SetupUtils/InstallPrerequisites.sh)

</details>



This document provides comprehensive instructions for installing and setting up CARLA Simulator from source on Linux and Windows platforms. It covers system requirements, prerequisites, environment configuration, build processes, and common setup workflows.

For information about the CMake build system architecture and build targets, see [CMake Build System](#2.3). For building from source after initial setup, see [Building from Source](#2.2).

---

## System Requirements

CARLA Simulator built on Unreal Engine 5.5 has specific minimum hardware and software requirements that must be met for successful installation and operation.

### Minimum Hardware Requirements

| Component | Requirement |
|-----------|-------------|
| **CPU** | Intel i7 gen 9-11 / Intel i9 gen 9-11 / AMD Ryzen 7 / AMD Ryzen 9 |
| **RAM** | 32 GB minimum |
| **GPU** | NVIDIA RTX 3070/3080/3090/4090 or better |
| **VRAM** | 16 GB minimum |
| **Disk Space** | 130 GB+ (Packaged) / 225 GB+ (Source Build) |

### Operating System Requirements

| Platform | Version | Notes |
|----------|---------|-------|
| **Linux** | Ubuntu 22.04 | Earlier versions not supported |
| **Windows** | Windows 11 | Windows 10 and earlier not supported; Developer Mode must be enabled |

**Important Constraints:**
- CARLA cannot be built on external disks due to OS permission limitations [Docs/build_linux_ue5.md:65-65]().
- Windows Developer Mode must be active for successful builds [Docs/build_windows_ue5.md:31-31]().
- NVIDIA drivers version **550+ (Linux)** or **560+ (Windows)** are required [Docs/start_quickstart.md:19-19]().

Sources: [README.md:22-31](), [Docs/build_windows_ue5.md:31-32](), [Docs/build_linux_ue5.md:3-4](), [Docs/start_quickstart.md:16-20]()

---

## Prerequisites and Dependencies

### Overview of Required Software

```mermaid
graph TB
    subgraph "Core Build Tools"
        CMake["CMake 3.28+"]
        Ninja["Ninja Build System"]
        Git["Git + Git LFS"]
    end
    
    subgraph "Compilers and SDKs"
        VS["Visual Studio 2022<br/>(Windows only)"]
        Clang["Clang/LLVM<br/>(from UE5 sysroot)"]
    end
    
    subgraph "Runtime Dependencies"
        Python["Python 3.8/3.9/3.10"]
        UE5["Unreal Engine 5.5<br/>(CARLA fork)"]
        Content["Content Assets<br/>(Bitbucket ue5-dev)"]
    end
    
    subgraph "Platform Libraries"
        VulkanLib["libvulkan1"]
        PNGLib["libpng-dev"]
        TIFFLib["libtiff5-dev"]
        XMLLib["libxml2-dev"]
    end
    
    CMake --> Ninja
    Ninja --> VS
    Ninja --> Clang
    Python --> Content
    UE5 --> Content
    Git --> UE5
    Git --> Content
    
    VulkanLib --> UE5
    PNGLib --> UE5
    TIFFLib --> UE5
    XMLLib --> UE5
```

### Linux Prerequisites

The `InstallPrerequisites.sh` script installs all required packages on Ubuntu 22.04:

**System Packages** (via apt-get):
- `build-essential`, `make`, `ninja-build` [Util/SetupUtils/InstallPrerequisites.sh:34-36]()
- `libvulkan1`, `libpng-dev`, `libtiff5-dev`, `libjpeg-dev` [Util/SetupUtils/InstallPrerequisites.sh:37-40]()
- `libxml2-dev`, `git`, `git-lfs` [Util/SetupUtils/InstallPrerequisites.sh:46-48]()
- `libnss3-dev`, `libatk-bridge2.0-dev`, `libxkbcommon-dev` [Util/SetupUtils/InstallPrerequisites.sh:49-51]()
- `python3`, `python3-dev`, `python3-pip` [Util/SetupUtils/InstallPrerequisites.sh:58-60]()

**CMake Installation:**
The script checks for CMake >= 3.28.0 and downloads CMake 3.28.3 if not found [Util/SetupUtils/InstallPrerequisites.sh:94-100]().

Sources: [Util/SetupUtils/InstallPrerequisites.sh:33-109]()

### Windows Prerequisites

The `InstallPrerequisites.bat` script handles Windows-specific setup:

**Visual Studio 2022:**
Requires VS 2022 with C++ Desktop Development and Game Development workloads [Util/SetupUtils/InstallPrerequisites.bat:9-21]().

**Python:**
CARLA supports Python 3.8, 3.9, and 3.10 on Windows [Docs/build_windows_ue5.md:25-25]().

Sources: [Util/SetupUtils/InstallPrerequisites.bat:9-108](), [Docs/build_windows_ue5.md:25-25]()

---

## Environment Configuration

### Critical Environment Variables

CARLA requires specific environment variables to locate dependencies:

| Variable | Purpose | Set By |
|----------|---------|--------|
| `CARLA_UNREAL_ENGINE_PATH` | Location of CARLA's UE5 fork | `CarlaSetup.sh/bat` [CarlaSetup.sh:115-116]() |
| `GIT_LOCAL_CREDENTIALS` | GitHub credentials for unattended setup | User [CarlaSetup.sh:110-110]() |

**Linux Example** (.bashrc):
```bash
export CARLA_UNREAL_ENGINE_PATH=/home/user/UnrealEngine5_carla
export GIT_LOCAL_CREDENTIALS=username@github_token
```

Sources: [CarlaSetup.sh:110-116](), [CarlaSetup.bat:112-113]()

### Toolchain Configuration

```mermaid
graph LR
    subgraph "CMake Toolchain Resolution"
        EnvVar["$CARLA_UNREAL_ENGINE_PATH"]
        Fallback["$UE_ROOT"]
        CMakeVar["CARLA_UNREAL_ENGINE_PATH<br/>(CMake variable)"]
        
        EnvVar --> Toolchain
        Fallback --> Toolchain
        CMakeVar --> Toolchain
    end
    
    Toolchain["CMake/Toolchain.cmake"]
    
    subgraph "Derived Paths"
        Sysroot["UE_SYSROOT<br/>(Clang toolchain)"]
        ThirdParty["UE_THIRD_PARTY<br/>(Engine/Source/ThirdParty)"]
    end
    
    Toolchain --> Sysroot
    Toolchain --> ThirdParty
```

Sources: [CMake/Toolchain.cmake:13-26]()

---

## Setup Workflow

### Automated Setup Process

The setup scripts automate content cloning, Unreal Engine installation, and CARLA compilation.

```mermaid
flowchart TD
    Start["Run CarlaSetup.sh/bat"]
    Prereq["Install Prerequisites<br/>InstallPrerequisites.*"]
    CloneContent["Clone CARLA Content<br/>bitbucket.org/carla-simulator/carla-content.git"]
    CloneUE5["Clone UE5 Fork<br/>github.com/CarlaUnreal/UnrealEngine.git"]
    BuildUE5["Build UE5 Engine<br/>Setup.sh/bat & GenerateProjectFiles.sh/bat"]
    BuildCarla["Build CARLA & Python API<br/>cmake --build Build"]
    
    Start --> Prereq
    Prereq --> CloneContent
    CloneContent --> CloneUE5
    CloneUE5 --> BuildUE5
    BuildUE5 --> BuildCarla
```

Sources: [CarlaSetup.sh:1-148](), [CarlaSetup.bat:1-148]()

---

## Build Presets

CARLA uses CMake presets for standardized configurations [CMakePresets.json:9-48]().

| Preset | Build Type | Purpose |
|--------|------------|---------|
| `Debug` | Debug | Full debug symbols, no optimization [CMakePresets.json:40-47]() |
| `Development` | RelWithDebInfo | Optimized with symbols [CMakePresets.json:23-30]() |
| `Release` | Release | Maximum optimization [CMakePresets.json:32-38]() |

**Usage:**
```bash
cmake --preset Linux-Development
cmake --build Build/Linux-Development --target launch
```

Sources: [CMakePresets.json:1-49](), [Docs/build_linux_ue5.md:137-152]()

---

## Troubleshooting

- **UE5 Access:** You must link your GitHub account to Epic Games to clone the UE5 repository [README.md:90-91]().
- **External Disks:** Build will fail on external disks due to lack of execution permissions [Docs/build_linux_ue5.md:65-65]().
- **Python Version:** Use `--python-root` if targeting a specific virtual environment [CarlaSetup.sh:103-104]().

Sources: [README.md:90-104](), [Docs/build_linux_ue5.md:65-65]()

---

# Page: Prerequisites and Environment

# Prerequisites and Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CMake/Toolchain.cmake](CMake/Toolchain.cmake)
- [CMakePresets.json](CMakePresets.json)
- [CarlaSetup.bat](CarlaSetup.bat)
- [CarlaSetup.sh](CarlaSetup.sh)
- [Docs/adv_recorder.md](Docs/adv_recorder.md)
- [Docs/adv_rendering_options.md](Docs/adv_rendering_options.md)
- [Docs/adv_synchrony_timestep.md](Docs/adv_synchrony_timestep.md)
- [Docs/adv_traffic_manager.md](Docs/adv_traffic_manager.md)
- [Docs/build_docker.md](Docs/build_docker.md)
- [Docs/img/map_customization/BP_Weather.jpg](Docs/img/map_customization/BP_Weather.jpg)
- [Docs/img/vehicle_telemetry.png](Docs/img/vehicle_telemetry.png)
- [Docs/ros_documentation.md](Docs/ros_documentation.md)
- [Docs/start_quickstart.md](Docs/start_quickstart.md)
- [Docs/tuto_D_contribute_assets.md](Docs/tuto_D_contribute_assets.md)
- [Docs/tuto_G_control_vehicle_physics.md](Docs/tuto_G_control_vehicle_physics.md)
- [PythonAPI/carla/.gitignore](PythonAPI/carla/.gitignore)
- [PythonAPI/carla/requirements.txt](PythonAPI/carla/requirements.txt)
- [PythonAPI/carla/src/PythonAPI.cpp](PythonAPI/carla/src/PythonAPI.cpp)
- [PythonAPI/examples/invertedai_traffic.py](PythonAPI/examples/invertedai_traffic.py)
- [PythonAPI/examples/requirements.txt](PythonAPI/examples/requirements.txt)
- [PythonAPI/util/requirements.txt](PythonAPI/util/requirements.txt)
- [Util/SetupUtils/InstallPrerequisites.bat](Util/SetupUtils/InstallPrerequisites.bat)
- [Util/SetupUtils/InstallPrerequisites.sh](Util/SetupUtils/InstallPrerequisites.sh)
- [requirements.txt](requirements.txt)

</details>



## Purpose and Scope

This page details the system requirements, software dependencies, and environment configuration necessary to build and run CARLA from source or as a packaged release. It covers hardware recommendations, operating system requirements, required toolchains, and environment variable setup like `CARLA_UNREAL_ENGINE_PATH`. For instructions on the actual build process, see [Building from Source](2.2). For details on the CMake build system configuration, see [CMake Build System](2.3).

---

## System Requirements

### Hardware Recommendations

CARLA with Unreal Engine 5.5 requires substantial computational resources for both compilation and realistic simulation performance.

| Component | Minimum Specification | Recommended Specification |
|-----------|----------------------|---------------------------|
| **CPU** | Intel i7/i9 9th-11th Gen / AMD Ryzen 7/9 | Multi-core processor (3.0 GHz or better) |
| **RAM** | 32 GB | 64 GB or more |
| **GPU** | NVIDIA RTX 3000 series (16 GB VRAM) | NVIDIA RTX 4090 / 50 series (Blackwell) |
| **VRAM** | 16 GB | 24 GB or more |
| **Disk Space** | 130 GB (Package) / 225 GB (Source) | SSD with high read/write speeds |

**Note on GPUs**: NVIDIA RTX driver release **550 or later** is required for Ubuntu, and **560 or later** for Windows. For Blackwell (50 series) GPUs, driver **570 or later** is required.

Sources: [Docs/start_quickstart.md:16-20](), [CarlaSetup.sh:124-126]()

### Operating System Requirements

**Critical**: CARLA UE5 versions require modern operating systems. Earlier versions (e.g., Ubuntu 20.04 or Windows 10) are **not supported**.

| Platform | Required Version |
|----------|-----------------|
| **Linux** | Ubuntu 22.04 |
| **Windows** | Windows 11 |

Sources: [Docs/start_quickstart.md:17-18]()

---

## Core Build System Dependencies

### CMake Build System

CARLA uses a CMake-based build system to manage its C++ core and Unreal Engine integration.

**CMake Version**: CARLA requires CMake **3.27.2** or higher. The setup scripts (`CarlaSetup.sh` / `CarlaSetup.bat`) automatically verify the version and can install CMake 3.28.3 if the system version is insufficient.

**Configuration Command Example**:
```bash
cmake -G Ninja -S . -B Build --toolchain=$PWD/CMake/Toolchain.cmake -DCMAKE_BUILD_TYPE=Release
```

Sources: [CMakePresets.json:3-8](), [Util/SetupUtils/InstallPrerequisites.sh:94-109](), [CarlaSetup.sh:128-135]()

### Build System Generator: Ninja

CARLA utilizes **Ninja** for fast incremental builds. It is the mandatory generator defined in the `CMakePresets.json` and setup scripts.

Sources: [CMakePresets.json:13](), [CarlaSetup.sh:128](), [CarlaSetup.bat:129]()

---

## Compiler Toolchains

### Linux: Clang Toolchain (UE5 Bundled)

On Linux, CARLA uses the Clang toolchain provided by the Unreal Engine 5.5 root to ensure ABI compatibility.

**Key Components**:
- **Clang/Clang++**: Detected via the `CARLA_UNREAL_ENGINE_PATH`.
- **Standard Library**: Uses Unreal's `libc++` instead of the system `libstdc++`.

Sources: [CMake/Toolchain.cmake:11-36](), [Util/SetupUtils/InstallPrerequisites.sh:33-54]()

### Windows: Visual Studio 2022

Windows builds require **Visual Studio 2022** (Community, Professional, or Enterprise).

**Required Components**:
- C++ Desktop Development workload.
- Windows 11 SDK.
- x64 Native Tools Command Prompt (activated via `vcvars64.bat`).

The `CarlaSetup.bat` script automatically searches for the installation path and calls the environment activation script.

Sources: [CarlaSetup.bat:80-97](), [Docs/start_quickstart.md:37-38]()

---

## Python Environment

### Version and Package Requirements

Python is the primary scripting interface for CARLA. The Python API is built using Boost.Python bindings.

- **Supported Versions**: Python 3.8, 3.9, and 3.10.
- **Pip Version**: 20.3 or higher is required.

**Critical Dependency: NumPy**:
NumPy must be **< 2.0** (specifically `>= 1.24.4`). Versions 2.0+ are currently incompatible with the API build process.

Sources: [Docs/start_quickstart.md:21-30](), [requirements.txt:5](), [PythonAPI/carla/requirements.txt:2]()

### Dependency Installation

Required packages for the Python API and example scripts are found in `requirements.txt`.

```bash
pip3 install --user pygame numpy<2.0
pip3 install -r PythonAPI/examples/requirements.txt
```

Sources: [Docs/start_quickstart.md:40-48](), [PythonAPI/examples/requirements.txt:1-4]()

---

## Unreal Engine 5.5 (CARLA Fork)

### Repository and Access

Building CARLA from source requires a specific fork of Unreal Engine 5.5.

- **Repository**: `https://github.com/CarlaUnreal/UnrealEngine.git`
- **Branch**: `ue5-dev-carla`
- **Access**: Users must have their GitHub account linked to an Epic Games account to access this private repository.

Sources: [CarlaSetup.sh:106-113](), [CarlaSetup.bat:107-110]()

### Environment Variable: CARLA_UNREAL_ENGINE_PATH

This is the most critical environment variable for the CARLA build system. It must point to the root folder of the CARLA-specific Unreal Engine installation.

**Linux Setup**:
```bash
export CARLA_UNREAL_ENGINE_PATH=~/UnrealEngine5_carla
```

**Windows Setup**:
```batch
setx CARLA_UNREAL_ENGINE_PATH "C:\Path\To\UnrealEngine5_carla"
```

Sources: [CarlaSetup.sh:115-116](), [CarlaSetup.bat:112-113]()

---

## Environment Configuration Flow

The following diagrams illustrate how the setup scripts interact with the system environment and external repositories.

### Setup Logic: Natural Language to Code Entity

This diagram bridges the high-level setup requirements to the specific scripts and variables used in the codebase.

| High-Level Requirement | Code Entity / Script |
|-------------------------|----------------------|
| Install OS Packages | `Util/SetupUtils/InstallPrerequisites.sh` |
| Configure Build Path | `CARLA_UNREAL_ENGINE_PATH` |
| Build Python API | `carla-python-api-install` (CMake target) |
| Launch Simulator | `launch` (CMake target) |

**Environment Initialization Flow**

```mermaid
graph TD
    User["Developer/User"]
    SetupScript["CarlaSetup.sh / .bat"]
    PrereqScript["InstallPrerequisites.sh / .bat"]
    UEPathVar["CARLA_UNREAL_ENGINE_PATH"]
    CMakeConf["CMake Configuration"]
    
    User -->|Executes| SetupScript
    SetupScript -->|Calls| PrereqScript
    PrereqScript -->|Installs| Packages["apt/pip Packages"]
    
    SetupScript -->|Checks| UEPathVar
    UEPathVar -->|Points to| UE5["UnrealEngine5_carla"]
    
    SetupScript -->|Runs| CMakeConf
    CMakeConf -->|Uses| Toolchain["CMake/Toolchain.cmake"]
    CMakeConf -->|Builds| Targets["carla-unreal, carla-python-api"]
```
Sources: [CarlaSetup.sh:77-139](), [CarlaSetup.bat:58-140](), [Util/SetupUtils/InstallPrerequisites.sh:31-70]()

### Dependency Mapping

This diagram maps the external dependencies to the internal components that require them.

```mermaid
graph LR
    subgraph "External Dependencies"
        Py["Python 3.8+"]
        VS["Visual Studio 2022 / Clang"]
        UE["UE5 (ue5-dev-carla)"]
        NP["NumPy < 2.0"]
    end

    subgraph "CARLA Core"
        API["Python API"]
        SRV["CarlaUnreal (Server)"]
        TM["Traffic Manager"]
    end

    Py --> API
    NP --> API
    VS --> SRV
    VS --> TM
    UE --> SRV
    
    SRV -->|RPC| API
```
Sources: [Docs/start_quickstart.md:16-48](), [Docs/adv_traffic_manager.md:50-54](), [PythonAPI/carla/requirements.txt:1-3]()

---

## Verification and Network

### TCP Ports
CARLA requires two open TCP ports for communication between the server (Unreal Engine) and the client (Python API).
- **Default Ports**: 2000 and 2001.
- Ensure these are not blocked by firewalls.

Sources: [Docs/start_quickstart.md:32]()

### Docker Environment (Linux Only)
For users who cannot meet the local software requirements, a Docker image is provided.
- **Image**: `carlasim/carla:0.10.0`
- **Requirement**: NVIDIA Container Toolkit v2 with CDI support configured.

Sources: [Docs/start_quickstart.md:120-131](), [Docs/build_docker.md:11-20]()

---

# Page: Building from Source

# Building from Source

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/adv_recorder.md](Docs/adv_recorder.md)
- [Docs/adv_rendering_options.md](Docs/adv_rendering_options.md)
- [Docs/adv_synchrony_timestep.md](Docs/adv_synchrony_timestep.md)
- [Docs/adv_traffic_manager.md](Docs/adv_traffic_manager.md)
- [Docs/build_carla.md](Docs/build_carla.md)
- [Docs/build_devcontainer.md](Docs/build_devcontainer.md)
- [Docs/build_docker.md](Docs/build_docker.md)
- [Docs/build_linux_ue5.md](Docs/build_linux_ue5.md)
- [Docs/build_windows_ue5.md](Docs/build_windows_ue5.md)
- [Docs/camera_postprocess_presets.md](Docs/camera_postprocess_presets.md)
- [Docs/img/map_customization/BP_Weather.jpg](Docs/img/map_customization/BP_Weather.jpg)
- [Docs/img/vehicle_telemetry.png](Docs/img/vehicle_telemetry.png)
- [Docs/ros_documentation.md](Docs/ros_documentation.md)
- [Docs/start_quickstart.md](Docs/start_quickstart.md)
- [Docs/tuto_D_contribute_assets.md](Docs/tuto_D_contribute_assets.md)
- [Docs/tuto_G_control_vehicle_physics.md](Docs/tuto_G_control_vehicle_physics.md)
- [Jenkinsfile](Jenkinsfile)
- [README.md](README.md)
- [Util/CARLA.sublime-project](Util/CARLA.sublime-project)
- [Util/Docker/.gitignore](Util/Docker/.gitignore)
- [Util/Docker/Base.Dockerfile](Util/Docker/Base.Dockerfile)
- [Util/Docker/Development.Dockerfile](Util/Docker/Development.Dockerfile)
- [Util/Docker/build.sh](Util/Docker/build.sh)
- [Util/Docker/run.sh](Util/Docker/run.sh)

</details>



This document provides step-by-step instructions for building CARLA from source code on Linux and Windows. Building from source enables development work, custom modifications, and use of the Unreal Editor for content creation.

For information about system requirements and prerequisite software, see [Prerequisites and Environment](#2.1). For detailed information about the CMake build system, configuration options, and advanced build scenarios, see [CMake Build System](#2.3). For information about downloading and managing content assets, see [Content Management](#1.3).

---

## Overview

CARLA's build system orchestrates several major components that must be built in sequence:

1.  **Unreal Engine 5.5** - A customized fork maintained by the CARLA team.
2.  **CARLA Content** - Large binary assets (maps, vehicles, textures) stored separately.
3.  **LibCarla C++ Libraries** - Client and server libraries.
4.  **Python API** - Python bindings to the C++ client library.
5.  **Unreal Editor Targets** - The simulator executable and editor binaries.

The build process is automated through platform-specific setup scripts that handle all steps, or can be executed manually for greater control.

Title: CARLA Build Pipeline Architecture
```mermaid
graph TB
    subgraph "Initial Setup"
        CLONE["git clone<br/>carla repository"]
        SETUP_SCRIPT["CarlaSetup.sh/bat"]
    end
    
    subgraph "Dependency Setup"
        PREREQ["Install Prerequisites<br/>InstallPrerequisites.sh/bat"]
        UE5_CLONE["Clone Unreal Engine 5.5<br/>CarlaUnreal/UnrealEngine"]
        UE5_BUILD["Build Unreal Engine<br/>Setup.sh + make"]
        CONTENT_CLONE["Clone Content Repository<br/>carla-content"]
    end
    
    subgraph "CARLA Build"
        CMAKE_CFG["cmake -G Ninja -S . -B Build<br/>--toolchain=CMake/Toolchain.cmake"]
        CMAKE_BUILD["cmake --build Build"]
        PY_INSTALL["cmake --build Build<br/>--target carla-python-api-install"]
    end
    
    subgraph "Outputs"
        LIBCARLA["LibCarla Libraries<br/>Build/LibCarla"]
        PYAPI["Python Wheel<br/>PythonAPI/dist/*.whl"]
        UE_EDITOR["Unreal Editor<br/>Build/CarlaUnreal"]
        PACKAGE["Shipping Package<br/>Build/Package"]
    end
    
    CLONE --> SETUP_SCRIPT
    SETUP_SCRIPT --> PREREQ
    PREREQ --> UE5_CLONE
    UE5_CLONE --> UE5_BUILD
    UE5_BUILD --> CONTENT_CLONE
    CONTENT_CLONE --> CMAKE_CFG
    
    CMAKE_CFG --> CMAKE_BUILD
    CMAKE_BUILD --> LIBCARLA
    CMAKE_BUILD --> UE_EDITOR
    
    CMAKE_BUILD --> PY_INSTALL
    PY_INSTALL --> PYAPI
    
    CMAKE_BUILD -.optional.-> PACKAGE
```
Sources: [README.md:81-140](), [Docs/build_linux_ue5.md:9-70](), [Docs/build_windows_ue5.md:6-33]()

---

## Quick Start with Setup Scripts

The fastest way to build CARLA is using the automated setup scripts. These scripts handle all dependencies, configuration, and build steps.

### Linux Quick Start

```bash
# Clone the repository
git clone -b ue5-dev https://github.com/carla-simulator/carla.git CarlaUE5
cd CarlaUE5

# Run setup script (interactive mode)
./CarlaSetup.sh --interactive
```

The `--interactive` flag prompts for sudo password and GitHub credentials as needed [README.md:98-101](). For unattended builds (CI/CD), set credentials as environment variables [README.md:107-118]():

```bash
# Set GitHub credentials for Unreal Engine access
export GIT_LOCAL_CREDENTIALS=username@github_token

# Run unattended setup
sudo -E ./CarlaSetup.sh
```

**Optional Python Configuration**: By default, the script installs Python 3 via apt. To target a specific Python installation, use the `--python-root` argument [README.md:103-104]().

Sources: [README.md:92-127](), [Docs/build_linux_ue5.md:15-57]()

### Windows Quick Start

```batch
REM Clone the repository
git clone -b ue5-dev https://github.com/carla-simulator/carla.git CarlaUE5
cd CarlaUE5

REM Run setup script
CarlaSetup.bat
```

The Windows script requires **Visual Studio 2022** and **Windows Developer Mode** to be active [Docs/build_windows_ue5.md:23-31](). Unattended mode is currently unavailable on Windows [README.md:138]().

Sources: [README.md:129-138](), [Docs/build_windows_ue5.md:6-33]()

---

## Setup Script Architecture

The setup scripts execute a multi-stage build pipeline. Understanding this structure helps when troubleshooting build issues.

Title: Setup Script Internal Logic Flow
```mermaid
graph LR
    subgraph "Entry Point"
        ARGS["Parse Arguments<br/>--interactive<br/>--python-root"]
        CHECK_CREDS["Check Git Credentials<br/>GIT_LOCAL_CREDENTIALS"]
    end
    
    subgraph "Prerequisites"
        APT["apt-get install<br/>build-essential, ninja"]
        CMAKE_INSTALL["Install CMake 3.28+"]
        VS_INSTALL["VS 2022 (Windows)"]
    end
    
    subgraph "Unreal Engine"
        UE_CHECK["Check CARLA_UNREAL_ENGINE_PATH"]
        UE_CLONE["git clone UE 5.5 Fork"]
        UE_BUILD["Setup + GenerateProjectFiles"]
    end
    
    subgraph "Content"
        CONTENT_CLONE["git clone carla-content"]
    end
    
    subgraph "Final Compilation"
        CMAKE_CONFIG["cmake configuration"]
        CMAKE_BUILD_CMD["cmake --build"]
    end
    
    ARGS --> CHECK_CREDS
    CHECK_CREDS --> APT
    APT --> CMAKE_INSTALL
    CMAKE_INSTALL --> VS_INSTALL
    VS_INSTALL --> UE_CHECK
    UE_CHECK --> UE_CLONE
    UE_CLONE --> UE_BUILD
    UE_BUILD --> CONTENT_CLONE
    CONTENT_CLONE --> CMAKE_CONFIG
    CMAKE_CONFIG --> CMAKE_BUILD_CMD
```
Sources: [Docs/build_linux_ue5.md:55-65](), [Docs/build_windows_ue5.md:23-30](), [README.md:92-138]()

### Key Requirements

| Requirement | Platform | Description |
|-----------|-------------|----------------|
| **OS** | Linux | Ubuntu 22.04 or higher [README.md:31]() |
| **OS** | Windows | Windows 11 [README.md:31]() |
| **GPU** | Both | NVIDIA RTX 30-series or better, 16GB VRAM [README.md:26-27]() |
| **UE Version** | Both | CARLA fork of Unreal Engine 5.5 [README.md:90]() |
| **Disk Space** | Both | ~130 GB for package, ~225 GB for source build [Docs/start_quickstart.md:20](), [Docs/build_linux_ue5.md:63]() |

Sources: [README.md:22-32](), [Docs/start_quickstart.md:12-21]()

---

## Unreal Engine 5.5 Build Process

CARLA requires a **customized fork** of Unreal Engine 5.5. Access requires linking your GitHub account to Epic Games [README.md:90]().

### Environment Variables
The build system relies on the `CARLA_UNREAL_ENGINE_PATH` environment variable. If this is not defined, the setup scripts will attempt to download and build UE5 from scratch, which takes significant time and disk space [Docs/build_linux_ue5.md:62-63]().

**Linux Configuration**:
```bash
cmake -G Ninja -S . -B Build --toolchain=$PWD/CMake/Toolchain.cmake -DCMAKE_BUILD_TYPE=Release -DENABLE_ROS2=ON
```
Sources: [Docs/build_linux_ue5.md:76](), [Jenkinsfile:12]()

**Windows Configuration**:
Open the **x64 Native Tools Command Prompt for VS 2022** [README.md:142]():
```batch
cmake -G Ninja -S . -B Build -DCMAKE_BUILD_TYPE=Release
```
Sources: [Docs/build_windows_ue5.md:42-45]()

---

## CMake Build Targets

Once configured, specific components can be built using the `--target` flag.

| Target | Description | Source Reference |
|--------|-------------|------------------|
| `carla-unreal` | Builds the main simulator and plugin | [Jenkinsfile:24]() |
| `carla-python-api-install` | Builds and installs the Python API | [Docs/build_linux_ue5.md:98]() |
| `launch` | Launches the Unreal Editor | [Docs/build_linux_ue5.md:104]() |
| `package` | Creates a shipping distribution | [Docs/build_linux_ue5.md:110]() |
| `package-development` | Creates a package with debug logs | [Docs/build_linux_ue5.md:115]() |

Sources: [Jenkinsfile:15-32](), [Docs/build_linux_ue5.md:89-115](), [Docs/build_windows_ue5.md:56-83]()

---

## Build Presets

CARLA supports CMake presets for managing different build configurations (Debug, Development, Release).

**Usage Example (Linux)**:
```bash
cmake --preset Linux-Development
cmake --build Build/Linux-Development/ --target launch
```
Sources: [Docs/build_linux_ue5.md:137-149]()

**Usage Example (Windows)**:
```batch
cmake --preset Linux-Development
cmake --build Build/Linux-Development/ --target launch
```
*Note: The preset name "Linux-Development" is used in the Windows documentation as a work-in-progress placeholder [Docs/build_windows_ue5.md:107-111]().*

---

## CI/CD Pipeline

The automated build process is defined in the project's `Jenkinsfile`.

Title: Jenkins CI Build Sequence
```mermaid
graph LR
    subgraph "Ubuntu 22.04 Agent"
        CONF["Stage: Configure<br/>cmake -G Ninja"]
        PYAPI["Stage: Build Python API<br/>target: package"]
        CARLA["Stage: Build CARLA<br/>target: carla-unreal"]
        PKG["Stage: Package<br/>target: package"]
    end
    
    CONF --> PYAPI
    PYAPI --> CARLA
    CARLA --> PKG
```
Sources: [Jenkinsfile:1-36]()

---

## Post-Build Verification

After a successful build, the simulator can be launched and tested using example scripts.

1.  **Launch the Simulator**:
    - Linux: `./CarlaUnreal.sh` [Docs/start_quickstart.md:87]()
    - Windows: `CarlaUnreal.exe` [Docs/start_quickstart.md:94]()
2.  **Install Client Library**:
    Navigate to `PythonAPI/dist/` and install the generated `.whl` file [Docs/start_quickstart.md:69-71]().
3.  **Run Examples**:
    ```bash
    python3 generate_traffic.py
    python3 manual_control.py
    ```
    Sources: [Docs/start_quickstart.md:112-117]()

---

# Page: CMake Build System

# CMake Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMake/Common.cmake](CMake/Common.cmake)
- [CMake/Dependencies.cmake](CMake/Dependencies.cmake)
- [CMake/Options.cmake](CMake/Options.cmake)
- [CMake/Toolchain.cmake](CMake/Toolchain.cmake)
- [CMake/Util.cmake](CMake/Util.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [CMakePresets.json](CMakePresets.json)
- [CarlaSetup.bat](CarlaSetup.bat)
- [CarlaSetup.sh](CarlaSetup.sh)
- [LibCarla/CMakeLists.txt](LibCarla/CMakeLists.txt)
- [PythonAPI/CMakeLists.txt](PythonAPI/CMakeLists.txt)
- [PythonAPI/carla/CMakeLists.txt.in](PythonAPI/carla/CMakeLists.txt.in)
- [Ros2Native/CMakeLists.txt](Ros2Native/CMakeLists.txt)
- [Ros2Native/LibCarlaRos2Native/CMakeLists.txt](Ros2Native/LibCarlaRos2Native/CMakeLists.txt)
- [Unreal/CMakeLists.txt](Unreal/CMakeLists.txt)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/CarlaGameInstance.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/CarlaGameInstance.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/CarlaGameInstance.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/CarlaGameInstance.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/MapGen/USDImporterActor.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/MapGen/USDImporterActor.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/MapGen/UncenteredPivotPointMesh.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/MapGen/UncenteredPivotPointMesh.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/MapGen/UncenteredPivotPointMesh.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/MapGen/UncenteredPivotPointMesh.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Math/DVector.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Math/DVector.h)
- [Util/SetupUtils/InstallPrerequisites.bat](Util/SetupUtils/InstallPrerequisites.bat)
- [Util/SetupUtils/InstallPrerequisites.sh](Util/SetupUtils/InstallPrerequisites.sh)

</details>



CARLA uses a CMake-based build system (minimum version 3.27.2) with the Ninja generator to orchestrate compilation, linking, and packaging of all components. The system manages complex dependencies using `FetchContent`, integrates with Unreal Engine 5.5's build tools, and supports multiple build configurations through CMake presets.

## CMake File Organization

The build system follows a hierarchical structure with the root `CMakeLists.txt` including modular CMake scripts and delegating to subdirectory builds.

**CMake File Hierarchy**

```mermaid
graph TD
    Root["CMakeLists.txt<br/>Project: CARLA v0.10.0"] --> Include1["include(CMake/Util.cmake)"]
    Root --> Include2["include(CMake/Options.cmake)"]
    Root --> Include3["include(CMake/Common.cmake)"]
    Root --> Include4["include(CMake/Dependencies.cmake)"]
    
    Root --> SubDir1["add_subdirectory(LibCarla)"]
    Root --> SubDir2["add_subdirectory(PythonAPI)"]
    Root --> SubDir3["add_subdirectory(Unreal)"]
    Root --> SubDir4["add_subdirectory(Ros2Native)"]
    Root --> SubDir5["add_subdirectory(Examples)"]
    
    SubDir1 --> LibCarlaCMake["LibCarla/CMakeLists.txt<br/>carla-server, carla-client"]
    SubDir2 --> PythonAPICMake["PythonAPI/CMakeLists.txt<br/>carla-python-api"]
    SubDir3 --> UnrealCMake["Unreal/CMakeLists.txt<br/>carla-unreal, package targets"]
    SubDir4 --> Ros2CMake["Ros2Native/CMakeLists.txt<br/>carla-ros2-native"]
```

Sources: [CMakeLists.txt:79-109](), [CMakeLists.txt:31-38]()

| CMake File | Primary Responsibility | Key Outputs |
| ---------- | ---------------------- | ----------- |
| `CMakeLists.txt` | Root project configuration, version (0.10.0), workspace paths | `CARLA_VERSION`, `CARLA_WORKSPACE_PATH`, `CARLA_BUILD_PATH` |
| `CMake/Util.cmake` | Custom CMake functions and wrappers | `carla_option()`, `carla_add_library()`, `carla_add_custom_target()` |
| `CMake/Options.cmake` | Declares all configurable build options | `BUILD_CARLA_CLIENT`, `ENABLE_ROS2`, `CARLA_UNREAL_ENGINE_PATH` |
| `CMake/Common.cmake` | Compiler flags, definitions, standards | C++20, exception/RTTI flags, platform definitions |
| `CMake/Dependencies.cmake` | FetchContent declarations for all external deps | Boost, Eigen, rpclib, RecastNavigation, zlib, libpng |
| `LibCarla/CMakeLists.txt` | Builds core C++ libraries | `carla-server`, `carla-client` targets |
| `PythonAPI/CMakeLists.txt` | Builds Python wheel using scikit-build | `carla-python-api`, `carla-python-api-install` targets |
| `Unreal/CMakeLists.txt` | Unreal Engine integration and packaging | `carla-unreal`, `carla-unreal-editor`, package targets, `launch` target |
| `Ros2Native/CMakeLists.txt` | ROS2 FastDDS dependencies | `carla-ros2-native`, `libfastrtps.so` |

Sources: [CMakeLists.txt:31-52](), [CMake/Util.cmake:35-63](), [CMake/Options.cmake:17-87](), [CMake/Common.cmake:1-11](), [LibCarla/CMakeLists.txt:189-230](), [PythonAPI/CMakeLists.txt:161-198](), [Unreal/CMakeLists.txt:330-371](), [Ros2Native/CMakeLists.txt:71-75]()

## Configuration Options

CMake options control component selection, dependency versions, and build behavior. All options are declared using the custom `carla_option()` macro in `CMake/Options.cmake`.

**Option Categories and Key Variables**

```mermaid
graph TD
    Options["CMake/Options.cmake"] --> Component["Component Toggles"]
    Options --> Features["Feature Flags"]
    Options --> Unreal["Unreal Engine Config"]
    Options --> Versions["Dependency Versions"]
    
    Component --> BUILD_CARLA_CLIENT["BUILD_CARLA_CLIENT (ON)"]
    Component --> BUILD_CARLA_SERVER["BUILD_CARLA_SERVER (ON)"]
    Component --> BUILD_PYTHON_API["BUILD_PYTHON_API (ON)"]
    Component --> BUILD_CARLA_UNREAL["BUILD_CARLA_UNREAL (auto)"]
    
    Features --> ENABLE_ROS2["ENABLE_ROS2 (OFF)"]
    Features --> ENABLE_OSM2ODR["ENABLE_OSM2ODR (OFF)"]
    Features --> ENABLE_RSS["ENABLE_RSS (OFF)"]
    Features --> ENABLE_RTTI["ENABLE_RTTI (ON)"]
    Features --> ENABLE_EXCEPTIONS["ENABLE_EXCEPTIONS (ON)"]
    
    Unreal --> CARLA_UNREAL_ENGINE_PATH["CARLA_UNREAL_ENGINE_PATH<br/>from env var"]
    Unreal --> CARLA_UNREAL_RHI["CARLA_UNREAL_RHI<br/>vulkan/d3d12"]
    Unreal --> CARLA_LAUNCH_ARGS["CARLA_LAUNCH_ARGS<br/>UE5 startup flags"]
    Unreal --> CARLA_UNREAL_BUILD_TYPE["CARLA_UNREAL_BUILD_TYPE<br/>Development"]
    
    Versions --> CARLA_BOOST_VERSION["CARLA_BOOST_VERSION: 1.84.0"]
    Versions --> CARLA_EIGEN_VERSION["CARLA_EIGEN_VERSION: 3.4.0"]
    Versions --> CARLA_LIBPNG_VERSION["CARLA_LIBPNG_VERSION: 1.6.40"]
```

Sources: [CMake/Options.cmake:17-141](), [CMake/Options.cmake:163-246](), [CMake/Options.cmake:268-323]()

**Component Build Options**

| Option | Default | Description |
| ------ | ------- | ----------- |
| `BUILD_CARLA_CLIENT` | ON | Build LibCarla client library |
| `BUILD_CARLA_SERVER` | ON | Build LibCarla server library for UE5 plugin |
| `BUILD_PYTHON_API` | ON | Build Python wheel package |
| `BUILD_CARLA_UNREAL` | Auto | Build Unreal project (enabled if `CARLA_UNREAL_ENGINE_PATH` exists) |
| `BUILD_EXAMPLES` | ON | Build CARLA examples |
| `BUILD_LIBCARLA_TESTS` | ON | Build LibCarla unit tests |

Sources: [CMake/Options.cmake:17-51](), [CMake/Options.cmake:177-181]()

**Feature Flags**

| Option | Default | Impact |
| ------ | ------- | ------ |
| `ENABLE_ROS2` | OFF | Builds FastDDS and `carla-ros2-native`, defines `WITH_ROS2` |
| `ENABLE_OSM2ODR` | OFF | Includes PROJ, xerces-c for OpenStreetMap conversion |
| `ENABLE_RSS` | OFF | Includes ad-rss-lib for Responsibility-Sensitive Safety |
| `ENABLE_RTTI` | ON | Controls C++ RTTI (`/GR` or `-frtti`) |
| `ENABLE_EXCEPTIONS` | ON | Controls C++ exceptions (`/EHsc` or `-fexceptions`) |

Sources: [CMake/Options.cmake:53-101](), [CMake/Common.cmake:94-159](), [LibCarla/CMakeLists.txt:163-175]()

**Unreal Engine Configuration**

| Option | Default | Purpose |
| ------ | ------- | ------- |
| `CARLA_UNREAL_ENGINE_PATH` | `$ENV{CARLA_UNREAL_ENGINE_PATH}` | Path to UE5.5 installation root |
| `CARLA_UNREAL_RHI` | vulkan (Linux), d3d12 (Windows) | Rendering Hardware Interface |
| `CARLA_UNREAL_BUILD_TYPE` | Development | UE5 build configuration for editor |
| `CARLA_UNREAL_PACKAGE_BUILD_TYPE` | Auto-mapped from `CMAKE_BUILD_TYPE` | UE5 config for packages (Shipping/Development/Debug) |
| `CARLA_LAUNCH_ARGS` | `-log` if `CARLA_UNREAL_LOG_WINDOW=ON` | Additional UE5 editor arguments |

Sources: [CMake/Options.cmake:163-226](), [CMake/Options.cmake:231-246]()

## Custom CMake Utilities

CARLA extends CMake with custom functions in `CMake/Util.cmake` for consistent target creation and documentation generation.

**Custom Target Functions**

| Function | Purpose | Wrapper For |
| -------- | ------- | ----------- |
| `carla_add_library(NAME DESC ...)` | Create library target with auto-documentation | `add_library()` |
| `carla_add_executable(NAME DESC ...)` | Create executable target with auto-documentation | `add_executable()` |
| `carla_add_custom_target(NAME DESC ...)` | Create custom target with auto-documentation | `add_custom_target()` |
| `carla_option(NAME DESC DEFAULT)` | Declare boolean option with help text | `option()` |
| `carla_string_option(NAME DESC DEFAULT)` | Declare string option with help text | `set()` |
| `carla_two_step_configure_file(DEST SRC)` | Configure file with generator expressions | `configure_file()` + `file(GENERATE)` |

Sources: [CMake/Util.cmake:35-145](), [CMake/Util.cmake:67-75]()

**Example Usage**

```cmake
# Create documented custom target
carla_add_custom_target(
  carla-unreal
  "Build the CarlaUnreal subproject."
  COMMAND ${CARLA_UE_BUILD_COMMAND_PREFIX} CarlaUnreal ...
)
```

These functions populate global properties `CARLA_TARGET_DOCS` and `CARLA_OPTION_DOCS`, which are used to generate `Help.md` at configure time. Users can view available targets and options via the `carla-help` target.

Sources: [CMakeLists.txt:111-134](), [CMake/Util.cmake:84-145](), [Unreal/CMakeLists.txt:330-335]()

## Build Targets

CMake targets define what can be built. CARLA creates library, executable, and custom targets organized by subsystem.

**Target Dependency Graph**

```mermaid
graph TD
    subgraph "LibCarla Targets"
        CarlaServer["carla-server<br/>STATIC library"]
        CarlaClient["carla-client<br/>STATIC library"]
    end
    
    subgraph "Python API Targets"
        PythonAPI["carla-python-api<br/>custom target<br/>builds wheel"]
        PythonInstall["carla-python-api-install<br/>custom target<br/>pip install -e"]
    end
    
    subgraph "Unreal Targets"
        UnrealCfg["carla-unreal-configure<br/>generates .def files"]
        Unreal["carla-unreal<br/>calls Build.bat/sh"]
        Launch["launch<br/>starts UnrealEditor"]
    end
    
    subgraph "Package Targets"
        Package["package<br/>default config"]
        PackageShip["package-shipping"]
    end
    
    subgraph "Optional Targets"
        Ros2["carla-ros2-native<br/>if ENABLE_ROS2"]
    end
    
    CarlaServer --> UnrealCfg
    CarlaClient --> PythonAPI
    UnrealCfg --> Unreal
    Unreal --> Launch
    Unreal --> Package
    Unreal --> PackageShip
    PythonAPI --> PythonInstall
    PythonAPI --> Package
    CarlaServer --> Ros2
```

Sources: [LibCarla/CMakeLists.txt:189-230](), [PythonAPI/CMakeLists.txt:161-198](), [Unreal/CMakeLists.txt:309-371](), [Ros2Native/CMakeLists.txt:71-75]()

**Core Library Targets**

| Target | Type | Source Files | Output | Dependencies |
| ------ | ---- | ------------ | ------ | ------------ |
| `carla-server` | STATIC library | `LibCarla/source/carla/{Buffer,geom,opendrive,road,rpc,sensor,streaming}/*.cpp` | `libcarla-server.a` | Boost, Eigen, rpc, RecastNavigation, png, zlib |
| `carla-client` | STATIC library | `LibCarla/source/carla/{client,image,nav,pointcloud,trafficmanager}/*.cpp` | `libcarla-client.a` | Same as server + client-specific modules |

Sources: [LibCarla/CMakeLists.txt:94-211](), [LibCarla/CMakeLists.txt:236-367]()

**Python API Targets**

| Target | Description | Build Command | Output Location |
| ------ | ----------- | ------------- | --------------- |
| `carla-python-api` | Builds Python wheel using setuptools or PEP 517 | `python -m build` or `setup.py bdist_wheel` | `Build/PythonAPI/dist/carla-0.10.0-*.whl` |
| `carla-python-api-install` | Installs wheel in development mode | `pip install -e` | pip installs to site-packages |

The Python API uses a two-step configuration. The root `PythonAPI/CMakeLists.txt` generates `pyproject.toml` and `CMakeLists.txt` from templates, then invokes the Python build module.

Sources: [PythonAPI/CMakeLists.txt:115-188]()

**Unreal Engine Targets**

| Target | Description | Invokes |
| ------ | ----------- | ------- |
| `carla-unreal-configure` | Generates `Includes.def`, `Libraries.def`, `Options.def`, `Definitions.def` | `file(GENERATE)` and symlinks |
| `carla-unreal` | Builds CarlaUnreal game module | `Build.sh` or `Build.bat` |
| `launch` | Builds and opens UE5 Editor | `UnrealEditor CarlaUnreal.uproject` |

The configure step generates `.def` files that Unreal's build system reads to discover include paths and libraries from CMake targets.

Sources: [Unreal/CMakeLists.txt:98-319](), [Unreal/CMakeLists.txt:330-371]()

## Dependency Management with FetchContent

CARLA uses CMake's `FetchContent` module (wrapped in `CMake/Dependencies.cmake`) to automatically download and build external dependencies.

**Natural Language to Code Entity Space: Dependency Flow**

| Concept | Code Entity | File Location |
| ------- | ----------- | ------------- |
| Dependency Declaration | `carla_dependency_add` | [CMake/Dependencies.cmake:15-57]() |
| Download Method | `PREFER_CLONE` | [CMake/Options.cmake:101-105]() |
| Library Linking | `target_link_libraries` | [LibCarla/CMakeLists.txt:198-211]() |
| Build Options | `carla_dependency_option` | [CMake/Dependencies.cmake:63-66]() |

**Core Dependencies**

| Target | Purpose | Source |
| ------ | ------- | ------ |
| `libsqlite3` | Database for road network queries | [Unreal/CMakeLists.txt:73]() |
| `Boost::asio` | Async I/O for RPC and streaming | [LibCarla/CMakeLists.txt:200]() |
| `Eigen3::Eigen` | Linear algebra | [Unreal/CMakeLists.txt:78]() |
| `rpc` | RPC communication (msgpack-based) | [LibCarla/CMakeLists.txt:210]() |
| `RecastNavigation` | Pedestrian pathfinding | [LibCarla/CMakeLists.txt:205-207]() |

Sources: [LibCarla/CMakeLists.txt:198-211](), [Unreal/CMakeLists.txt:70-82]()

## Unreal Engine Integration

CARLA's Unreal integration involves passing configuration from CMake to Unreal's build system via generated definition files.

**Code Entity Space: Definition File Generation**

```mermaid
graph TB
    subgraph "CMake Generation"
        GenInc["file(GENERATE) OUTPUT Includes.def"]
        GenLib["file(GENERATE) OUTPUT Libraries.def"]
        GenOpt["file(GENERATE) OUTPUT Options.def"]
        GenDef["file(GENERATE) OUTPUT Definitions.def"]
    end
    
    subgraph "Code Entities"
        VarInc["CARLA_UNREAL_INCLUDE_PATHS"]
        VarLib["CARLA_UNREAL_LIBRARIES"]
        VarOpt["CARLA_UNREAL_OPTIONS"]
        VarDef["CARLA_UNREAL_DEFINITIONS"]
    end
    
    VarInc --> GenInc
    VarLib --> GenLib
    VarOpt --> GenOpt
    VarDef --> GenDef
    
    GenInc --> PluginDir["Unreal/CarlaUnreal/Plugins/Carla/"]
    GenLib --> PluginDir
    GenOpt --> PluginDir
    GenDef --> PluginDir
```

Sources: [Unreal/CMakeLists.txt:98-136](), [Unreal/CMakeLists.txt:222-252](), [Unreal/CMakeLists.txt:256-270]()

The `carla-unreal-configure` target ensures these files are symlinked into the Unreal plugin directories before the Unreal build starts.

Sources: [Unreal/CMakeLists.txt:282-313]()

## Platform-Specific Build Details

CARLA supports Linux and Windows with specific compiler requirements.

**Common Definitions and Standards**
- **C++ Standard**: C++20 [CMake/Common.cmake:5-6]()
- **C Standard**: C11 [CMake/Common.cmake:8-9]()
- **Exceptions/RTTI**: Configurable via `ENABLE_EXCEPTIONS` and `ENABLE_RTTI` [CMake/Common.cmake:94-159]()

**Windows Specifics**
- Uses `vcvars64.bat` to activate the environment [CarlaSetup.bat:81-97]()
- Defines `_WIN32_WINNT=0x0601` (Windows 7/10 compatibility) [CMake/Common.cmake:72]()
- Maps `CMAKE_MSVC_RUNTIME_LIBRARY` based on build type [CMake/Common.cmake:26-34]()

**Linux Specifics**
- Uses `Build.sh` for Unreal builds [Unreal/CMakeLists.txt:212]()
- Requires `libfastrtps.so` for ROS2 native support [Ros2Native/LibCarlaRos2Native/CMakeLists.txt:53-56]()

Sources: [CMake/Common.cmake:1-159](), [CarlaSetup.bat:81-97](), [Unreal/CMakeLists.txt:200-218]()

---

# Page: Core Components

# Core Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/index.md](Docs/index.md)
- [LibCarla/source/carla/client/Actor.cpp](LibCarla/source/carla/client/Actor.cpp)
- [LibCarla/source/carla/client/Actor.h](LibCarla/source/carla/client/Actor.h)
- [LibCarla/source/carla/client/Client.h](LibCarla/source/carla/client/Client.h)
- [LibCarla/source/carla/client/Vehicle.cpp](LibCarla/source/carla/client/Vehicle.cpp)
- [LibCarla/source/carla/client/Vehicle.h](LibCarla/source/carla/client/Vehicle.h)
- [LibCarla/source/carla/client/World.cpp](LibCarla/source/carla/client/World.cpp)
- [LibCarla/source/carla/client/World.h](LibCarla/source/carla/client/World.h)
- [LibCarla/source/carla/client/detail/Client.cpp](LibCarla/source/carla/client/detail/Client.cpp)
- [LibCarla/source/carla/client/detail/Client.h](LibCarla/source/carla/client/detail/Client.h)
- [LibCarla/source/carla/client/detail/Simulator.cpp](LibCarla/source/carla/client/detail/Simulator.cpp)
- [LibCarla/source/carla/client/detail/Simulator.h](LibCarla/source/carla/client/detail/Simulator.h)
- [LibCarla/source/carla/rpc/Command.h](LibCarla/source/carla/rpc/Command.h)
- [mkdocs.yml](mkdocs.yml)

</details>



This page documents the fundamental building blocks of the CARLA simulator. These components form the foundation upon which all simulation activities are built: the world environment, actors that populate it, the map defining navigable space, and the physics systems that govern behavior.

The core components covered here include:
- **World and Episode Management**: The simulation container and lifecycle.
- **Actor System**: Vehicles, pedestrians, sensors, and static objects.
- **Blueprint Library**: Templates for spawning actors.
- **Map and Road Network**: OpenDRIVE-based navigation structure.
- **Physics and Control**: Vehicle dynamics and input structures.

For detailed information on specific subsystems, see:
- [Client-Server Architecture](#3.1) — Explain the RPC and streaming communication protocols, episode management, synchronous/asynchronous modes, and batch command system.
- [World, Actors, and Blueprints](#3.2) — Document the World object, actor lifecycle, blueprint library system, spawning mechanisms, and actor management.
- [Map and Road Network](#3.3) — Explain OpenDRIVE map structure, MapBuilder, waypoint navigation, road topology graph, R-tree spatial indexing, and lane marking system.
- [Vehicle Physics and Control](#3.4) — Document vehicle control systems (VehicleControl, VehicleAckermannControl), physics configuration, wheel physics, and sticky control optimization.
- [Traffic and Pedestrian Systems](#3.5) — Explain the Traffic Manager, NPC vehicle behavior, pedestrian AI controllers, navigation mesh, and traffic generation scripts.

---

## Core Component Architecture

The following diagram illustrates the relationship between the primary C++ classes that define the simulation state and its entities.

### Code Entity Relationship
```mermaid
graph TD
    subgraph "Client-Side Logic"
        Client["carla::client::Client"]
        Sim["carla::client::detail::Simulator"]
        EpProxy["carla::client::detail::EpisodeProxy"]
    end

    subgraph "Simulation Entities"
        World["carla::client::World"]
        Map["carla::client::Map"]
        Actor["carla::client::Actor"]
        Vehicle["carla::client::Vehicle"]
        Sensor["carla::client::Sensor"]
    end

    subgraph "State & Data"
        Snapshot["carla::client::WorldSnapshot"]
        BPLib["carla::client::BlueprintLibrary"]
    end

    Client -->|"owns"| Sim
    Sim -->|"manages"| EpProxy
    World -->|"uses"| EpProxy
    World -->|"gets"| Map
    World -->|"spawns"| Actor
    Actor <|-- Vehicle
    Actor <|-- Sensor
    Sim -->|"polls"| Snapshot
    World -->|"queries"| BPLib
```
**Sources:**
- [LibCarla/source/carla/client/Client.h:178-180]()
- [LibCarla/source/carla/client/World.h:45-48]()
- [LibCarla/source/carla/client/detail/Simulator.h:49-52]()
- [LibCarla/source/carla/client/Vehicle.h:32-32]()

---

## World and Episode Management

The `carla::client::World` class is the primary interface for interacting with the simulation [LibCarla/source/carla/client/World.h:45](). It acts as a wrapper around a `carla::client::detail::EpisodeProxy`, which points to the current simulation session or "episode" [LibCarla/source/carla/client/World.h:168-170]().

An episode represents a single run of a map. When a user calls `LoadWorld` or `ReloadWorld` on the `Client`, a new episode is created with a unique ID [LibCarla/source/carla/client/detail/Simulator.cpp:88-114]().

### Key World Functions
| Function | Description |
|----------|-------------|
| `GetMap()` | Returns the `carla::client::Map` based on OpenDRIVE [LibCarla/source/carla/client/World.cpp:24-26](). |
| `GetBlueprintLibrary()` | Provides access to all spawnable actor templates [LibCarla/source/carla/client/World.cpp:36-38](). |
| `Tick()` | Signals the simulator to advance one frame (Synchronous Mode) [LibCarla/source/carla/client/World.cpp:157-161](). |
| `ApplySettings()` | Configures synchronous mode, fixed delta seconds, and substepping [LibCarla/source/carla/client/World.cpp:56-84](). |

**Sources:**
- [LibCarla/source/carla/client/World.cpp:24-161]()
- [LibCarla/source/carla/client/detail/Simulator.cpp:88-114]()

---

## Actor System and Blueprints

Actors are the dynamic objects within the CARLA world. All actors inherit from `carla::client::Actor` [LibCarla/source/carla/client/Actor.h:18-21]().

### Actor Lifecycle
1.  **Discovery**: Retrieve a `carla::client::ActorBlueprint` from the `carla::client::BlueprintLibrary` [LibCarla/source/carla/client/World.cpp:36-38]().
2.  **Spawning**: Call `World::SpawnActor` with a blueprint and a `carla::geom::Transform` [LibCarla/source/carla/client/World.cpp:122-128]().
3.  **Manipulation**: Use methods like `SetLocation`, `SetTargetVelocity`, or `ApplyControl` [LibCarla/source/carla/client/Actor.h:76-85]().
4.  **Destruction**: Call `Actor::Destroy()` to remove the entity from the simulation [LibCarla/source/carla/client/Actor.h:152]().

### Natural Language to Code Entity Mapping
```mermaid
graph LR
    subgraph "Natural Language Concepts"
        A["'The Car'"]
        B["'The Camera'"]
        C["'The Map'"]
        D["'The Rules'"]
    end

    subgraph "Code Entities"
        V["carla::client::Vehicle"]
        S["carla::client::Sensor"]
        M["carla::client::Map"]
        W["carla::rpc::EpisodeSettings"]
    end

    A --- V
    B --- S
    C --- M
    D --- W
```
**Sources:**
- [LibCarla/source/carla/client/Vehicle.h:32]()
- [LibCarla/source/carla/client/Actor.h:18]()
- [LibCarla/source/carla/rpc/EpisodeSettings.h:1-20]()

---

## Physics and Control

CARLA provides granular control over vehicle and pedestrian physics. Vehicles can be controlled via standard `carla::rpc::VehicleControl` (throttle, steer, brake) or the more precise `carla::rpc::VehicleAckermannControl` [LibCarla/source/carla/client/Vehicle.h:35-36]().

### Vehicle Control Comparison
| Feature | `VehicleControl` | `VehicleAckermannControl` |
|---------|------------------|---------------------------|
| **Inputs** | Throttle (0-1), Steer (-1 to 1), Brake (0-1) | Speed (m/s), Steer Angle (rad), Acceleration |
| **Use Case** | General driving, AI, manual control | Precise robotics research, control theory |
| **Physics** | UE5 PhysX/Chaos | Ackermann geometry constraints |

Vehicles also support "sticky control". If enabled, the simulator persists the last received control command until a new one arrives [LibCarla/source/carla/client/Vehicle.cpp:25-32]().

**Sources:**
- [LibCarla/source/carla/client/Vehicle.h:35-78]()
- [LibCarla/source/carla/client/Vehicle.cpp:51-61]()

---

## Simulation State: Snapshots

Because CARLA operates in a distributed client-server environment, the client's view of the world is updated via `carla::client::WorldSnapshot`. This snapshot contains the `carla::client::Timestamp` and the state of every actor in the simulation at a specific frame [LibCarla/source/carla/client/WorldSnapshot.h:17-20]().

Users can access the snapshot through `World::GetSnapshot()` or by waiting for a tick [LibCarla/source/carla/client/World.cpp:98-100]().

**Sources:**
- [LibCarla/source/carla/client/World.cpp:98-100]()
- [LibCarla/source/carla/client/World.h:17-17]()

---

# Page: Client-Server Architecture

# Client-Server Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/Buffer.cpp](LibCarla/source/carla/Buffer.cpp)
- [LibCarla/source/carla/ListView.h](LibCarla/source/carla/ListView.h)
- [LibCarla/source/carla/client/Actor.cpp](LibCarla/source/carla/client/Actor.cpp)
- [LibCarla/source/carla/client/Actor.h](LibCarla/source/carla/client/Actor.h)
- [LibCarla/source/carla/client/Client.h](LibCarla/source/carla/client/Client.h)
- [LibCarla/source/carla/client/Vehicle.cpp](LibCarla/source/carla/client/Vehicle.cpp)
- [LibCarla/source/carla/client/Vehicle.h](LibCarla/source/carla/client/Vehicle.h)
- [LibCarla/source/carla/client/World.cpp](LibCarla/source/carla/client/World.cpp)
- [LibCarla/source/carla/client/World.h](LibCarla/source/carla/client/World.h)
- [LibCarla/source/carla/client/detail/Client.cpp](LibCarla/source/carla/client/detail/Client.cpp)
- [LibCarla/source/carla/client/detail/Client.h](LibCarla/source/carla/client/detail/Client.h)
- [LibCarla/source/carla/client/detail/Simulator.cpp](LibCarla/source/carla/client/detail/Simulator.cpp)
- [LibCarla/source/carla/client/detail/Simulator.h](LibCarla/source/carla/client/detail/Simulator.h)
- [LibCarla/source/carla/rpc/Command.h](LibCarla/source/carla/rpc/Command.h)
- [LibCarla/source/carla/rpc/EpisodeSettings.h](LibCarla/source/carla/rpc/EpisodeSettings.h)
- [LibCarla/source/carla/rpc/Server.h](LibCarla/source/carla/rpc/Server.h)
- [LibCarla/source/carla/streaming/Client.h](LibCarla/source/carla/streaming/Client.h)
- [LibCarla/source/carla/streaming/Server.h](LibCarla/source/carla/streaming/Server.h)
- [LibCarla/source/carla/streaming/Stream.h](LibCarla/source/carla/streaming/Stream.h)
- [LibCarla/source/carla/streaming/detail/Dispatcher.cpp](LibCarla/source/carla/streaming/detail/Dispatcher.cpp)
- [LibCarla/source/carla/streaming/detail/Dispatcher.h](LibCarla/source/carla/streaming/detail/Dispatcher.h)
- [LibCarla/source/carla/streaming/detail/MultiStreamState.h](LibCarla/source/carla/streaming/detail/MultiStreamState.h)
- [LibCarla/source/carla/streaming/detail/Token.cpp](LibCarla/source/carla/streaming/detail/Token.cpp)
- [LibCarla/source/carla/streaming/detail/Token.h](LibCarla/source/carla/streaming/detail/Token.h)
- [LibCarla/source/carla/streaming/detail/Types.h](LibCarla/source/carla/streaming/detail/Types.h)
- [LibCarla/source/carla/streaming/detail/tcp/Client.cpp](LibCarla/source/carla/streaming/detail/tcp/Client.cpp)
- [LibCarla/source/carla/streaming/detail/tcp/Client.h](LibCarla/source/carla/streaming/detail/tcp/Client.h)
- [LibCarla/source/carla/streaming/detail/tcp/Message.h](LibCarla/source/carla/streaming/detail/tcp/Message.h)
- [LibCarla/source/carla/streaming/detail/tcp/Server.cpp](LibCarla/source/carla/streaming/detail/tcp/Server.cpp)
- [LibCarla/source/carla/streaming/detail/tcp/Server.h](LibCarla/source/carla/streaming/detail/tcp/Server.h)
- [LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp](LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp)
- [LibCarla/source/carla/streaming/detail/tcp/ServerSession.h](LibCarla/source/carla/streaming/detail/tcp/ServerSession.h)
- [LibCarla/source/carla/streaming/low_level/Client.h](LibCarla/source/carla/streaming/low_level/Client.h)
- [LibCarla/source/carla/streaming/low_level/Server.h](LibCarla/source/carla/streaming/low_level/Server.h)
- [PythonAPI/examples/.gitignore](PythonAPI/examples/.gitignore)
- [PythonAPI/test/smoke/test_streamming.py](PythonAPI/test/smoke/test_streamming.py)
- [PythonAPI/test/smoke/test_world.py](PythonAPI/test/smoke/test_world.py)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/PixelReader.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/PixelReader.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Settings/CarlaSettings.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Settings/CarlaSettings.cpp)

</details>



This page describes the RPC-based client-server communication architecture that enables Python and C++ clients to control the CARLA simulator. It covers the networking layers, episode management, state synchronization, and command patterns used throughout the system.

For information about sensor data streaming, see [Sensor Framework](#5.1). For details on the Python bindings, see [Python API Architecture](#4.1). For traffic simulation control, see [Traffic and Pedestrian Systems](#3.5).

---

## Overview

CARLA uses a **three-tier architecture** to separate the simulation environment from user applications:

1.  **Server**: Unreal Engine 5.5 plugin (`LibCarla Server`) that runs the simulation.
2.  **Client Library**: C++ library (`LibCarla Client`) that communicates with the server.
3.  **User Applications**: Python scripts or C++ programs that use the client library.

The client and server communicate over two independent channels:
*   **RPC channel**: Synchronous request-response for commands (spawn actors, apply controls, query state).
*   **Streaming channel**: Asynchronous data delivery for sensors and world snapshots.

This separation allows multiple clients to connect simultaneously and enables non-blocking sensor data delivery.

**Sources:** [LibCarla/source/carla/client/detail/Client.h:67-69](), [LibCarla/source/carla/client/detail/Client.cpp:51-58]()

---

## Communication Layers

### RPC Layer: `Client::Pimpl`

The `carla::client::detail::Client` class wraps the `rpc::Client` from rpclib, providing a type-safe interface with error handling. The implementation uses the Pimpl idiom to hide RPC dependencies from client headers.

**Core Communication Architecture**

```mermaid
graph TB
    subgraph "User_Application"
        UserCode["User Code<br/>(Python or C++)"]
    end
    
    subgraph "carla::client"
        ClientAPI["Client<br/>High-level API"]
        Simulator["detail::Simulator<br/>Episode Management"]
    end
    
    subgraph "carla::client::detail"
        DetailClient["Client<br/>RPC Wrapper"]
        ClientPimpl["Client::Pimpl<br/>RPC Implementation"]
    end
    
    subgraph "Network_Layer"
        RpcClient["rpc::Client<br/>msgpack-rpc"]
        StreamClient["streaming::Client<br/>TCP streams"]
    end
    
    subgraph "Server_Unreal_Engine"
        CarlaServer["TheNewCarlaServer<br/>RPC Endpoints"]
        WorldObserver["WorldObserver<br/>State Broadcaster"]
    end
    
    UserCode --> ClientAPI
    ClientAPI --> Simulator
    Simulator --> DetailClient
    DetailClient --> ClientPimpl
    ClientPimpl --> RpcClient
    ClientPimpl --> StreamClient
    
    RpcClient <-->|"Commands"| CarlaServer
    StreamClient <-->|"Sensor Data<br/>World Ticks"| WorldObserver
```

**Sources:** [LibCarla/source/carla/client/detail/Client.cpp:48-97](), [LibCarla/source/carla/client/detail/Client.h:69-75]()

The `Client::Pimpl` inner class manages both RPC and streaming connections:

| Component | Purpose | Configuration |
| :--- | :--- | :--- |
| `rpc::Client rpc_client` | Synchronous RPC calls to server | Default 5000ms timeout |
| `streaming::Client streaming_client` | Asynchronous sensor data | Worker thread pool |
| `std::string endpoint` | Connection identifier | `"host:port"` format |

**Sources:** [LibCarla/source/carla/client/detail/Client.cpp:51-58]()

### Template-Based Call Patterns

The `Pimpl` class provides three call patterns for interacting with the server:

*   **RawCall**: Direct RPC invocation with timeout exception handling. [LibCarla/source/carla/client/detail/Client.cpp:60-67]()
*   **CallAndWait**: Typed synchronous call with error unwrapping. [LibCarla/source/carla/client/detail/Client.cpp:69-78]()
*   **AsyncCall**: Fire-and-forget asynchronous call. [LibCarla/source/carla/client/detail/Client.cpp:80-84]()

---

## Client Class Hierarchy

### User-Facing `carla::client::Client`

The top-level `Client` class provides a simplified API for users. It is initialized with a host and port and manages the underlying `Simulator` instance.

**Key Responsibilities**:
*   Connection management with `SetTimeout()`/`GetTimeout()`. [LibCarla/source/carla/client/Client.h:36-42]()
*   Version checking via `GetClientVersion()`/`GetServerVersion()`. [LibCarla/source/carla/client/Client.h:45-52]()
*   World loading with `LoadWorld()`, `ReloadWorld()`, and `GenerateOpenDriveWorld()`. [LibCarla/source/carla/client/Client.h:70-104]()
*   Batch command execution via `ApplyBatch()` and `ApplyBatchSync()`. [LibCarla/source/carla/client/Client.h:162-176]()

**Sources:** [LibCarla/source/carla/client/Client.h:20-181]()

### Episode Manager `detail::Simulator`

The `Simulator` class bridges the user-facing API and the low-level RPC client. It maintains the lifecycle of the current `Episode`.

**Episode Management Architecture**

```mermaid
graph TB
    subgraph "Simulator_Responsibilities"
        LoadEp["LoadEpisode()<br/>Map switching"]
        GetEp["GetCurrentEpisode()<br/>Episode proxy"]
        SpawnActor["SpawnActor()<br/>Actor creation"]
        Tick["Tick() / WaitForTick()<br/>Synchronization"]
    end
    
    subgraph "Internal_State"
        Client["detail::Client _client<br/>RPC connection"]
        Episode["std::shared_ptr<Episode> _episode<br/>Current episode"]
        CachedMap["SharedPtr<Map> _cached_map<br/>OpenDRIVE data"]
    end
    
    subgraph "Episode_Lifecycle"
        ValidateVer["ValidateVersions()<br/>Client/server match"]
        CreateEp["Episode constructor<br/>Subscribe to stream"]
        Listen["Episode::Listen()<br/>Background updates"]
    end
    
    LoadEp --> Client
    GetEp --> Episode
    SpawnActor --> Client
    Tick --> Client
    
    Episode --> CreateEp
    CreateEp --> ValidateVer
    CreateEp --> Listen
```

**Sources:** [LibCarla/source/carla/client/detail/Simulator.h:49-106](), [LibCarla/source/carla/client/detail/Simulator.cpp:73-82]()

### Low-Level `detail::Client`

The `detail::Client` provides a thin wrapper over RPC calls, exposing methods that correspond to server endpoints:

| Category | Example Methods | Call Pattern |
| :--- | :--- | :--- |
| Episode Control | `LoadEpisode()`, `GetEpisodeInfo()` | Synchronous |
| Actor Management | `SpawnActor()`, `DestroyActor()` | Synchronous |
| Actor Commands | `ApplyControlToVehicle()`, `SetActorLocation()` | Asynchronous |
| State Queries | `GetActorsById()`, `GetVehiclePhysicsControl()` | Synchronous |

**Sources:** [LibCarla/source/carla/client/detail/Client.h:69-454]()

---

## Episode Management and State Synchronization

### Episode Lifecycle

An **Episode** represents a single simulation session with a loaded map. Episodes are identified by a unique 64-bit ID. When a map is loaded via `LoadEpisode()`, the simulator polls for an episode ID change to ensure the new world is ready.

**Sources:** [LibCarla/source/carla/client/detail/Simulator.cpp:88-114]()

### Version Validation

On first episode access, CARLA validates that the client and server versions match using `ValidateVersions()`. If they differ, a warning is logged to signal potential incompatibility.

**Sources:** [LibCarla/source/carla/client/detail/Simulator.cpp:38-48]()

### Synchronous Mode and Tick Management

CARLA supports two tick modes configured via `rpc::EpisodeSettings`:

*   **Asynchronous** (default): Server ticks as fast as possible or at a fixed frame rate.
*   **Synchronous**: Server waits for a `Tick()` command from the client.

In synchronous mode, the client uses `SynchronizeFrame()` to block until the server confirms it has reached the requested frame ID.

```cpp
static bool SynchronizeFrame(uint64_t frame, const Episode &episode, time_duration timeout) {
  bool result = true;
  auto start = std::chrono::system_clock::now();
  while (frame > episode.GetState()->GetTimestamp().frame) {
    std::this_thread::sleep_for(std::chrono::microseconds(100));
    auto end = std::chrono::system_clock::now();
    auto diff = std::chrono::duration_cast<std::chrono::milliseconds>(end-start);
    if(timeout.to_chrono() < diff) {
      result = false;
      break;
    }
  }
  // ...
  return result;
}
```

**Sources:** [LibCarla/source/carla/client/detail/Simulator.cpp:50-67](), [LibCarla/source/carla/client/detail/Simulator.cpp:204-204]()

---

## Command and Batch System

### Batch Command System

Batch operations allow sending multiple commands (like spawning 100 vehicles) in a single RPC call, significantly reducing overhead.

| Method | Behavior | Return Value |
| :--- | :--- | :--- |
| `ApplyBatch()` | Asynchronous | `void` |
| `ApplyBatchSync()` | Synchronous | `std::vector<rpc::CommandResponse>` |

**Batch Command Flow**

```mermaid
graph TB
    subgraph "Client_Side"
        Commands["std::vector<rpc::Command>"]
        Batch["ApplyBatchSync(commands)"]
    end
    
    subgraph "Single_RPC_Call"
        Pack["Serialize command vector"]
        Send["RPC: apply_batch"]
    end
    
    subgraph "Server_Side"
        Unpack["Deserialize commands"]
        Execute["Execute in order"]
        Collect["Collect responses"]
    end
    
    Commands --> Batch
    Batch --> Pack
    Pack --> Send
    Send --> Unpack
    Unpack --> Execute
    Execute --> Collect
```

**Sources:** [LibCarla/source/carla/client/Client.h:162-176](), [LibCarla/source/carla/rpc/Command.h:41-67]()

### Command Types

The `carla::rpc::Command` class uses a variant-like structure to encapsulate different simulation actions:
*   `SpawnActor`: Spawns a new actor. [LibCarla/source/carla/rpc/Command.h:53-67]()
*   `DestroyActor`: Removes an actor. [LibCarla/source/carla/rpc/Command.h:69-75]()
*   `ApplyVehicleControl`: Applies throttle, steer, etc. [LibCarla/source/carla/rpc/Command.h:77-85]()
*   `SetSimulatePhysics`: Enables/disables physics. [LibCarla/source/carla/rpc/Command.h:206-214]()

---

## Network Configuration

### Timeout Management

The client timeout controls how long RPC calls wait for responses. It is managed by `Client::Pimpl` and can be adjusted via the high-level `Client` API.

**Sources:** [LibCarla/source/carla/client/detail/Client.cpp:55-55](), [LibCarla/source/carla/client/Client.h:36-38]()

### Worker Thread Configuration

The `streaming::Client` uses a thread pool for asynchronous sensor callbacks. The number of threads can be specified during `Client` construction; if set to 0, it defaults to the system's hardware concurrency.

**Sources:** [LibCarla/source/carla/client/detail/Client.cpp:56-58]()

---

# Page: World, Actors, and Blueprints

# World, Actors, and Blueprints

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/Iterator.h](LibCarla/source/carla/Iterator.h)
- [LibCarla/source/carla/StringUtil.cpp](LibCarla/source/carla/StringUtil.cpp)
- [LibCarla/source/carla/StringUtil.h](LibCarla/source/carla/StringUtil.h)
- [LibCarla/source/carla/client/ActorAttribute.cpp](LibCarla/source/carla/client/ActorAttribute.cpp)
- [LibCarla/source/carla/client/ActorAttribute.h](LibCarla/source/carla/client/ActorAttribute.h)
- [LibCarla/source/carla/client/ActorBlueprint.cpp](LibCarla/source/carla/client/ActorBlueprint.cpp)
- [LibCarla/source/carla/client/ActorBlueprint.h](LibCarla/source/carla/client/ActorBlueprint.h)
- [LibCarla/source/carla/client/ActorList.cpp](LibCarla/source/carla/client/ActorList.cpp)
- [LibCarla/source/carla/client/ActorList.h](LibCarla/source/carla/client/ActorList.h)
- [LibCarla/source/carla/client/BlueprintLibrary.cpp](LibCarla/source/carla/client/BlueprintLibrary.cpp)
- [LibCarla/source/carla/client/BlueprintLibrary.h](LibCarla/source/carla/client/BlueprintLibrary.h)
- [LibCarla/source/carla/client/detail/ActorFactory.cpp](LibCarla/source/carla/client/detail/ActorFactory.cpp)
- [LibCarla/source/carla/client/detail/ActorFactory.h](LibCarla/source/carla/client/detail/ActorFactory.h)
- [LibCarla/source/carla/client/detail/ActorState.cpp](LibCarla/source/carla/client/detail/ActorState.cpp)
- [LibCarla/source/carla/client/detail/ActorState.h](LibCarla/source/carla/client/detail/ActorState.h)
- [LibCarla/source/carla/client/detail/ActorVariant.cpp](LibCarla/source/carla/client/detail/ActorVariant.cpp)
- [LibCarla/source/carla/client/detail/ActorVariant.h](LibCarla/source/carla/client/detail/ActorVariant.h)
- [LibCarla/source/carla/client/detail/CachedActorList.h](LibCarla/source/carla/client/detail/CachedActorList.h)
- [LibCarla/source/carla/sensor/s11n/GnssSerializer.cpp](LibCarla/source/carla/sensor/s11n/GnssSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/IMUSerializer.h](LibCarla/source/carla/sensor/s11n/IMUSerializer.h)
- [LibCarla/source/carla/sensor/s11n/RadarSerializer.cpp](LibCarla/source/carla/sensor/s11n/RadarSerializer.cpp)

</details>



This page documents CARLA's core simulation components: the `World` object that acts as the simulation container, the `Actor` lifecycle and hierarchy, and the `Blueprint` system used for spawning and configuring entities.

## System Overview

CARLA's simulation architecture is built around the interaction between the client-side proxy objects and the server-side Unreal Engine entities. The `World` serves as the entry point to the simulation state, providing access to the `BlueprintLibrary` for actor definitions and the `ActorList` for managing active entities.

**System Architecture: World, Actors, and Blueprints**
```mermaid
graph TD
    subgraph ClientSide["Client Side (LibCarla)"]
        Client["carla::client::Client"]
        World["carla::client::World"]
        BlueprintLib["carla::client::BlueprintLibrary"]
        ActorList["carla::client::ActorList"]
        ActorFactory["carla::client::detail::ActorFactory"]
    end
    
    subgraph InternalState["Internal State"]
        ActorState["carla::client::detail::ActorState"]
        EpisodeProxy["carla::client::detail::EpisodeProxy"]
    end
    
    subgraph ActorEntities["Actor Entities"]
        Vehicle["carla::client::Vehicle"]
        Walker["carla::client::Walker"]
        Sensor["carla::client::Sensor"]
    end
    
    Client -->|"GetWorld()"| World
    World -->|"GetBlueprintLibrary()"| BlueprintLib
    World -->|"GetActors()"| ActorList
    
    ActorList -->|"Uses"| ActorFactory
    ActorFactory -->|"Creates"| ActorEntities
    ActorEntities --|>|"Inherits"| ActorState
    ActorState -->|"Wraps"| EpisodeProxy
    
    BlueprintLib -->|"Find(id)"| ActorBlueprint["carla::client::ActorBlueprint"]
    ActorBlueprint -->|"Template for"| ActorFactory
```

Sources:
- [LibCarla/source/carla/client/detail/ActorState.h:21-87]()
- [LibCarla/source/carla/client/detail/ActorFactory.cpp:73-98]()
- [LibCarla/source/carla/client/BlueprintLibrary.h:24-85]()
- [LibCarla/source/carla/client/ActorList.h:18-69]()

## World Component

The `carla::client::World` class is the primary interface for interacting with a simulation episode. It is initialized with an `EpisodeProxy`, which maintains a weak reference to the underlying simulation session.

### Episode Management
The World is tied to a specific "Episode" (a single run of a map). When a new map is loaded, a new episode is created, and previous World objects become invalid. The internal `ActorState` class uses `EpisodeProxy` to ensure that actor commands are only sent to the correct simulation instance [LibCarla/source/carla/client/detail/ActorState.h:47-49]().

Sources:
- [LibCarla/source/carla/client/detail/ActorState.h:47-49]()
- [LibCarla/source/carla/client/detail/ActorState.cpp:16-29]()

## Blueprint System

Blueprints are the templates used to instantiate actors. They contain the metadata and default attributes required by the server to spawn an `AActor` in Unreal Engine.

### Blueprint Library
The `BlueprintLibrary` acts as a container for `ActorBlueprint` objects. It is constructed from a vector of `rpc::ActorDefinition` received from the server [LibCarla/source/carla/client/BlueprintLibrary.cpp:17-23]().

- **Filtering**: The library supports filtering by wildcard patterns (matching IDs or tags) [LibCarla/source/carla/client/BlueprintLibrary.cpp:25-34]() and by specific attribute values [LibCarla/source/carla/client/BlueprintLibrary.cpp:36-65]().
- **Access**: Blueprints can be retrieved by ID via `Find()` or `at()` [LibCarla/source/carla/client/BlueprintLibrary.cpp:67-79]().

### Actor Attributes
Each blueprint has a set of `ActorAttribute` objects. These represent parameters like vehicle color, camera resolution, or walker speed.

| Class | Role | Key Functionality |
| :--- | :--- | :--- |
| `ActorAttributeValueAccess` | Base Interface | Provides type-safe casting via `As<T>()` [LibCarla/source/carla/client/ActorAttribute.h:47-87]() |
| `ActorAttributeValue` | Read-only | Represents a fixed value assigned to an existing actor [LibCarla/source/carla/client/ActorAttribute.h:141-176]() |
| `ActorAttribute` | Modifiable | Template attribute that can be modified before spawning [LibCarla/source/carla/client/ActorAttribute.h:184-230]() |

Attributes support several types: `Bool`, `Int`, `Float`, `String`, and `RGBColor` [LibCarla/source/carla/client/ActorAttribute.cpp:91-101](). Attempting to cast to the wrong type throws a `BadAttributeCast` exception [LibCarla/source/carla/client/ActorAttribute.cpp:17-20]().

Sources:
- [LibCarla/source/carla/client/BlueprintLibrary.cpp:17-79]()
- [LibCarla/source/carla/client/ActorAttribute.h:47-230]()
- [LibCarla/source/carla/client/ActorAttribute.cpp:91-101]()
- [LibCarla/source/carla/client/ActorBlueprint.cpp:26-31]()

## Actor System

Actors are the core entities of the simulation. In the C++ API, they are managed through a hierarchy that mirrors their functional roles.

### Actor Factory and Lifecycle
The `ActorFactory` is the central mechanism for instantiating client-side actor proxies. It maps server-side type IDs to specific C++ classes [LibCarla/source/carla/client/detail/ActorFactory.cpp:73-98]().

**Actor Spawning and Factory Logic**
```mermaid
graph TD
    Server["CARLA Server"]
    RPC["rpc::Actor (Description)"]
    Factory["ActorFactory::MakeActor"]
    
    Server -->|"Sends"| RPC
    RPC --> Factory
    
    Factory -->|"id starts with 'vehicle.'"| Vehicle["carla::client::Vehicle"]
    Factory -->|"id starts with 'walker.'"| Walker["carla::client::Walker"]
    Factory -->|"id: 'sensor.other.lane_invasion'"| LISensor["carla::client::LaneInvasionSensor"]
    Factory -->|"HasAStream() == true"| SSSensor["carla::client::ServerSideSensor"]
    Factory -->|"id starts with 'traffic.'"| Traffic["carla::client::TrafficSign/Light"]
    Factory -->|"Default"| BaseActor["carla::client::Actor"]
```

### Garbage Collection
CARLA implements an optional garbage collection policy for actors. If `GarbageCollectionPolicy::Enabled` is used, the `ActorFactory` attaches a `GarbageCollector` deleter to the `SharedPtr<Actor>` [LibCarla/source/carla/client/detail/ActorFactory.cpp:64-71]().
- **Automatic Destruction**: When the last `SharedPtr` to an actor is destroyed, the `GarbageCollector` automatically calls `ptr->Destroy()` to remove the entity from the simulation [LibCarla/source/carla/client/detail/ActorFactory.cpp:36-62]().
- **Error Handling**: The collector handles RPC timeouts and exceptions during the destruction phase to prevent crashes during cleanup [LibCarla/source/carla/client/detail/ActorFactory.cpp:42-59]().

Sources:
- [LibCarla/source/carla/client/detail/ActorFactory.cpp:36-98]()
- [LibCarla/source/carla/client/detail/ActorState.h:91-99]()

## Actor Management

### Actor List and Caching
The `ActorList` provides a snapshot of actors currently in the simulation. It uses `ActorVariant` to lazily instantiate actor objects only when accessed [LibCarla/source/carla/client/ActorList.h:18-69]().

To optimize performance and reduce RPC overhead, CARLA uses a `CachedActorList`. This component stores `rpc::Actor` descriptions locally [LibCarla/source/carla/client/detail/CachedActorList.h:30-60]().
- **Insert/Update**: Actors are added to the cache when discovered [LibCarla/source/carla/client/detail/CachedActorList.h:66-83]().
- **Retrieval**: The client checks the cache before requesting actor details from the server [LibCarla/source/carla/client/detail/CachedActorList.h:86-117]().

### Actor State Properties
Every actor proxy maintains an internal `ActorState` containing:
- **ID**: The unique `ActorId` within the current episode [LibCarla/source/carla/client/detail/ActorState.h:25-27]().
- **Parentage**: Actors can be attached to others (e.g., a sensor on a vehicle). `GetParentId()` and `GetParent()` manage this hierarchy [LibCarla/source/carla/client/detail/ActorState.h:37-45]().
- **Semantic Tags**: Used by segmentation sensors for classification [LibCarla/source/carla/client/detail/ActorState.h:41-43]().
- **Attributes**: The specific attribute values assigned to this instance [LibCarla/source/carla/client/detail/ActorState.h:51-54]().

Sources:
- [LibCarla/source/carla/client/ActorList.cpp:17-41]()
- [LibCarla/source/carla/client/detail/ActorState.h:21-87]()
- [LibCarla/source/carla/client/detail/CachedActorList.h:30-120]()
- [LibCarla/source/carla/client/detail/ActorVariant.cpp:16-21]()

---

# Page: Map and Road Network

# Map and Road Network

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/StopWatch.h](LibCarla/source/carla/StopWatch.h)
- [LibCarla/source/carla/Time.h](LibCarla/source/carla/Time.h)
- [LibCarla/source/carla/client/Landmark.h](LibCarla/source/carla/client/Landmark.h)
- [LibCarla/source/carla/client/Map.cpp](LibCarla/source/carla/client/Map.cpp)
- [LibCarla/source/carla/client/Map.h](LibCarla/source/carla/client/Map.h)
- [LibCarla/source/carla/client/Waypoint.cpp](LibCarla/source/carla/client/Waypoint.cpp)
- [LibCarla/source/carla/client/Waypoint.h](LibCarla/source/carla/client/Waypoint.h)
- [LibCarla/source/carla/opendrive/OpenDriveParser.cpp](LibCarla/source/carla/opendrive/OpenDriveParser.cpp)
- [LibCarla/source/carla/opendrive/parser/ControllerParser.cpp](LibCarla/source/carla/opendrive/parser/ControllerParser.cpp)
- [LibCarla/source/carla/opendrive/parser/GeometryParser.cpp](LibCarla/source/carla/opendrive/parser/GeometryParser.cpp)
- [LibCarla/source/carla/opendrive/parser/GeometryParser.h](LibCarla/source/carla/opendrive/parser/GeometryParser.h)
- [LibCarla/source/carla/opendrive/parser/JunctionParser.cpp](LibCarla/source/carla/opendrive/parser/JunctionParser.cpp)
- [LibCarla/source/carla/opendrive/parser/JunctionParser.h](LibCarla/source/carla/opendrive/parser/JunctionParser.h)
- [LibCarla/source/carla/opendrive/parser/LaneParser.cpp](LibCarla/source/carla/opendrive/parser/LaneParser.cpp)
- [LibCarla/source/carla/opendrive/parser/LaneParser.h](LibCarla/source/carla/opendrive/parser/LaneParser.h)
- [LibCarla/source/carla/opendrive/parser/ObjectParser.cpp](LibCarla/source/carla/opendrive/parser/ObjectParser.cpp)
- [LibCarla/source/carla/opendrive/parser/ObjectParser.h](LibCarla/source/carla/opendrive/parser/ObjectParser.h)
- [LibCarla/source/carla/opendrive/parser/ProfilesParser.cpp](LibCarla/source/carla/opendrive/parser/ProfilesParser.cpp)
- [LibCarla/source/carla/opendrive/parser/ProfilesParser.h](LibCarla/source/carla/opendrive/parser/ProfilesParser.h)
- [LibCarla/source/carla/opendrive/parser/RoadParser.cpp](LibCarla/source/carla/opendrive/parser/RoadParser.cpp)
- [LibCarla/source/carla/opendrive/parser/SignalParser.cpp](LibCarla/source/carla/opendrive/parser/SignalParser.cpp)
- [LibCarla/source/carla/opendrive/parser/SignalParser.h](LibCarla/source/carla/opendrive/parser/SignalParser.h)
- [LibCarla/source/carla/opendrive/parser/TrafficGroupParser.cpp](LibCarla/source/carla/opendrive/parser/TrafficGroupParser.cpp)
- [LibCarla/source/carla/profiler/Profiler.h](LibCarla/source/carla/profiler/Profiler.h)
- [LibCarla/source/carla/road/Controller.h](LibCarla/source/carla/road/Controller.h)
- [LibCarla/source/carla/road/Junction.h](LibCarla/source/carla/road/Junction.h)
- [LibCarla/source/carla/road/Lane.cpp](LibCarla/source/carla/road/Lane.cpp)
- [LibCarla/source/carla/road/Lane.h](LibCarla/source/carla/road/Lane.h)
- [LibCarla/source/carla/road/LaneSection.cpp](LibCarla/source/carla/road/LaneSection.cpp)
- [LibCarla/source/carla/road/LaneSection.h](LibCarla/source/carla/road/LaneSection.h)
- [LibCarla/source/carla/road/Map.cpp](LibCarla/source/carla/road/Map.cpp)
- [LibCarla/source/carla/road/Map.h](LibCarla/source/carla/road/Map.h)
- [LibCarla/source/carla/road/MapBuilder.cpp](LibCarla/source/carla/road/MapBuilder.cpp)
- [LibCarla/source/carla/road/MapBuilder.h](LibCarla/source/carla/road/MapBuilder.h)
- [LibCarla/source/carla/road/MapData.cpp](LibCarla/source/carla/road/MapData.cpp)
- [LibCarla/source/carla/road/MapData.h](LibCarla/source/carla/road/MapData.h)
- [LibCarla/source/carla/road/Object.h](LibCarla/source/carla/road/Object.h)
- [LibCarla/source/carla/road/Road.cpp](LibCarla/source/carla/road/Road.cpp)
- [LibCarla/source/carla/road/Road.h](LibCarla/source/carla/road/Road.h)
- [LibCarla/source/carla/road/RoadTypes.h](LibCarla/source/carla/road/RoadTypes.h)
- [LibCarla/source/carla/road/Signal.h](LibCarla/source/carla/road/Signal.h)
- [LibCarla/source/carla/road/SignalType.cpp](LibCarla/source/carla/road/SignalType.cpp)
- [LibCarla/source/carla/road/SignalType.h](LibCarla/source/carla/road/SignalType.h)
- [LibCarla/source/carla/road/element/Geometry.h](LibCarla/source/carla/road/element/Geometry.h)
- [LibCarla/source/carla/road/element/LaneCrossingCalculator.cpp](LibCarla/source/carla/road/element/LaneCrossingCalculator.cpp)
- [LibCarla/source/carla/road/element/LaneMarking.cpp](LibCarla/source/carla/road/element/LaneMarking.cpp)
- [LibCarla/source/carla/road/element/LaneMarking.h](LibCarla/source/carla/road/element/LaneMarking.h)
- [LibCarla/source/carla/road/element/RoadInfo.h](LibCarla/source/carla/road/element/RoadInfo.h)
- [LibCarla/source/carla/road/element/RoadInfoVisitor.h](LibCarla/source/carla/road/element/RoadInfoVisitor.h)
- [LibCarla/source/carla/road/element/Waypoint.cpp](LibCarla/source/carla/road/element/Waypoint.cpp)
- [LibCarla/source/carla/road/element/Waypoint.h](LibCarla/source/carla/road/element/Waypoint.h)
- [wheel_config.ini](wheel_config.ini)

</details>



The Map and Road Network system in CARLA provides a comprehensive representation of roads, lanes, junctions, and other road-related elements. Based on the ASAM OpenDRIVE format, it forms the foundation for vehicle navigation, traffic simulation, and sensor-based ground truth in the CARLA simulator.

## Purpose and Scope

This document explains the technical implementation of the road network components in `LibCarla`. It covers the hierarchical organization of roads, the `MapBuilder` lifecycle, spatial indexing using R-trees, and the waypoint navigation system.

## Road Network Architecture

The road network is organized in a hierarchical structure with the `carla::road::Map` class as the central entry point. The underlying data is stored in `MapData`, which contains the raw road and junction definitions.

### System Entity Map
The following diagram bridges the conceptual road elements to their specific C++ class implementations.

```mermaid
graph TD
    subgraph "Logic & API"
        Map["carla::road::Map"]
        WP["carla::road::element::Waypoint"]
    end

    subgraph "Data Storage"
        MapData["carla::road::MapData"]
        Road["carla::road::Road"]
        LS["carla::road::LaneSection"]
        Lane["carla::road::Lane"]
        Junc["carla::road::Junction"]
    end

    subgraph "Information Elements"
        RI["carla::road::element::RoadInfo"]
        RIG["carla::road::element::RoadInfoGeometry"]
        RIW["carla::road::element::RoadInfoLaneWidth"]
        RIE["carla::road::element::RoadInfoElevation"]
    end

    Map --> MapData
    MapData --> Road
    MapData --> Junc
    Road --> LS
    LS --> Lane
    Lane --> RI
    RI -- inheritance --> RIG
    RI -- inheritance --> RIW
    RI -- inheritance --> RIE
    WP -- references --> Road
```

Sources: [LibCarla/source/carla/road/Map.h:29-32](), [LibCarla/source/carla/road/MapData.h:25-30](), [LibCarla/source/carla/road/Road.h:32-35](), [LibCarla/source/carla/road/element/RoadInfo.h:20-25]()

## Map Construction and MapBuilder

The `MapBuilder` class is responsible for assembling the `Map` object from parsed OpenDRIVE data. It manages the temporal containers for road information before finalizing the object.

### Build Lifecycle
The `Build()` function performs several critical post-processing steps after parsing:
1.  **Pointer Creation**: Connects road segments via `CreatePointersBetweenRoadSegments()` [LibCarla/source/carla/road/MapBuilder.cpp:40-40]().
2.  **Information Assignment**: Moves temporal road and lane info from `_temp_road_info_container` and `_temp_lane_info_container` into the final `InformationSet` [LibCarla/source/carla/road/MapBuilder.cpp:43-51]().
3.  **Signal Resolution**: Solves signal references and calculates their global transforms [LibCarla/source/carla/road/MapBuilder.cpp:54-54]().
4.  **Junction Processing**: Computes junction bounding boxes and identifies road conflicts [LibCarla/source/carla/road/MapBuilder.cpp:66-67]().

Sources: [LibCarla/source/carla/road/MapBuilder.cpp:38-71](), [LibCarla/source/carla/road/MapBuilder.h:20-23]()

## Spatial Indexing with R-tree

To enable high-performance spatial queries (e.g., finding the nearest waypoint to a vehicle), CARLA uses a Boost-based R-tree spatial index.

### Implementation
The `Map` class maintains an `_rtree` member [LibCarla/source/carla/road/Map.h:231-231](). During map initialization, `CreateRtree()` populates the index with `BSegment` objects representing small chunks of lanes [LibCarla/source/carla/road/Map.cpp:887-995]().

Key functions utilizing the R-tree:
-   `GetClosestWaypointOnRoad()`: Searches the R-tree for the nearest segment and projects the point onto it [LibCarla/source/carla/road/Map.cpp:165-210]().
-   `GetWaypoint()`: Similar to above, but returns a result only if the point is within the lane's actual boundaries [LibCarla/source/carla/road/Map.cpp:212-254]().

Sources: [LibCarla/source/carla/road/Map.cpp:165-254](), [LibCarla/source/carla/road/Map.h:54-60]()

## Road Information System

CARLA uses an extensible `RoadInfo` system to store properties that vary along the road's `s` (longitudinal) coordinate.

### Geometry Types
Roads are defined by a reference line composed of various `Geometry` types:
-   **Line**: Straight segments [LibCarla/source/carla/road/element/Geometry.h:100-125]().
-   **Arc**: Constant curvature [LibCarla/source/carla/road/element/Geometry.h:127-162]().
-   **Spiral**: Linearly changing curvature (Clothoids) [LibCarla/source/carla/road/element/Geometry.h:164-194]().
-   **Poly3 / ParamPoly3**: Cubic polynomials for complex shapes [LibCarla/source/carla/road/element/Geometry.h:196-271]().

### Elevation and Width
Vertical profiles and lane widths are evaluated using cubic polynomials stored in `RoadInfoElevation` and `RoadInfoLaneWidth` [LibCarla/source/carla/road/MapBuilder.cpp:74-84](), [LibCarla/source/carla/road/MapBuilder.cpp:164-173]().

Sources: [LibCarla/source/carla/road/element/Geometry.h:18-24](), [LibCarla/source/carla/road/Road.cpp:184-204]()

## Waypoint Navigation System

The `Waypoint` is a lightweight handle used to traverse the map topology without loading full road meshes.

### Navigation Logic
Waypoints provide methods to explore connectivity:
-   `GetNext(distance)`: Moves forward along the lane, handling road/section transitions [LibCarla/source/carla/road/Map.cpp:554-586]().
-   `GetSuccessors()`: Returns the first waypoint of all connecting lanes at the end of the current road [LibCarla/source/carla/road/Map.cpp:518-534]().
-   `GetRight()` / `GetLeft()`: Switches to adjacent lanes by checking the `LaneSection` map [LibCarla/source/carla/road/Map.cpp:625-646]().

### Waypoint Traversal Data Flow
```mermaid
sequenceDiagram
    participant User
    participant WP as "carla::client::Waypoint"
    participant Map as "carla::road::Map"
    participant Road as "carla::road::Road"

    User->>WP: GetNext(distance)
    WP->>Map: GetNext(internal_wp, distance)
    Map->>Road: GetLaneByDistance(s, lane_id)
    Road-->>Map: Lane Object
    Map->>Map: Calculate new 's' coordinate
    Note over Map: If s > road_length, follow Successors
    Map-->>WP: std::vector<road::element::Waypoint>
    WP-->>User: std::vector<SharedPtr<Waypoint>>
```

Sources: [LibCarla/source/carla/road/Map.cpp:554-646](), [LibCarla/source/carla/client/Waypoint.cpp:50-58](), [LibCarla/source/carla/road/Road.cpp:51-60]()

## Lane Marking System

The `RoadInfoMarkRecord` defines the visual and physical properties of lane boundaries [LibCarla/source/carla/road/MapBuilder.cpp:175-206]().

### Lane Marking Attributes
-   **Type**: Solid, broken, double, etc. [LibCarla/source/carla/road/element/LaneMarking.h:35-50]().
-   **Lane Change**: Defines if a vehicle can cross the line (None, Increase, Decrease, Both) [LibCarla/source/carla/road/element/LaneMarking.h:24-30]().
-   **Crossing Calculator**: The `LaneCrossingCalculator` uses these records to detect when an actor moves from one lane to another [LibCarla/source/carla/road/element/LaneCrossingCalculator.cpp:60-107]().

Sources: [LibCarla/source/carla/road/element/LaneMarking.h:18-86](), [LibCarla/source/carla/road/Map.cpp:322-340]()

## Summary of Key Classes

| Class | Role |
| :--- | :--- |
| `carla::road::Map` | Main API for spatial queries and navigation. |
| `carla::road::MapBuilder` | Factory for creating the Map from OpenDRIVE. |
| `carla::road::Road` | Represents a single road segment with its own coordinate system. |
| `carla::road::Lane` | Contains geometry and type info for a specific driving path. |
| `carla::road::element::Waypoint` | Lightweight handle for longitudinal navigation. |

Sources: [LibCarla/source/carla/road/Map.h:29-32](), [LibCarla/source/carla/road/MapBuilder.h:20-23](), [LibCarla/source/carla/road/Road.h:32-35](), [LibCarla/source/carla/road/element/Waypoint.h:20-25]()

---

# Page: Vehicle Physics and Control

# Vehicle Physics and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/geom/Location.h](LibCarla/source/carla/geom/Location.h)
- [LibCarla/source/carla/geom/Math.cpp](LibCarla/source/carla/geom/Math.cpp)
- [LibCarla/source/carla/geom/Math.h](LibCarla/source/carla/geom/Math.h)
- [LibCarla/source/carla/geom/Rotation.h](LibCarla/source/carla/geom/Rotation.h)
- [LibCarla/source/carla/geom/Transform.h](LibCarla/source/carla/geom/Transform.h)
- [LibCarla/source/carla/geom/Vector2D.h](LibCarla/source/carla/geom/Vector2D.h)
- [LibCarla/source/carla/geom/Vector3D.h](LibCarla/source/carla/geom/Vector3D.h)
- [LibCarla/source/carla/road/element/LaneCrossingCalculator.h](LibCarla/source/carla/road/element/LaneCrossingCalculator.h)
- [LibCarla/source/carla/rpc/VehiclePhysicsControl.h](LibCarla/source/carla/rpc/VehiclePhysicsControl.h)
- [LibCarla/source/carla/rpc/WheelPhysicsControl.h](LibCarla/source/carla/rpc/WheelPhysicsControl.h)
- [PythonAPI/carla/include/PythonAPI.h](PythonAPI/carla/include/PythonAPI.h)
- [PythonAPI/carla/src/Control.cpp](PythonAPI/carla/src/Control.cpp)
- [PythonAPI/carla/src/Geometry.cpp](PythonAPI/carla/src/Geometry.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Actor/CarlaActor.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Actor/CarlaActor.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/WheelPhysicsControl.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/WheelPhysicsControl.h)

</details>



This page documents the vehicle physics and control systems in CARLA. It covers the simulation of realistic vehicle dynamics—including engine, transmission, and suspension—as well as the control interfaces (`VehicleControl` and `VehicleAckermannControl`) used by clients to drive vehicles.

## Overview

CARLA's vehicle physics are built upon Unreal Engine's **Chaos Physics** engine. The system bridges high-level control inputs (throttle, steer) to low-level physical simulations (torque curves, tire friction, and suspension forces).

### System Architecture: Control to Physics

The following diagram illustrates the data flow from a control command (Python API) to the internal physical simulation components.

**Diagram: Control and Physics Entity Mapping**
```mermaid
flowchart TD
    subgraph "Client Space (Python/C++ API)"
        VC["carla.VehicleControl"]
        VAC["carla.VehicleAckermannControl"]
        VPC["carla.VehiclePhysicsControl"]
    end

    subgraph "Server Space (Unreal Engine)"
        CV["ACarlaWheeledVehicle"]
        AC["FAckermannController"]
        CVC["UChaosWheeledVehicleMovementComponent"]
        BMC["UBaseCarlaMovementComponent"]
    end

    VC -->|"ApplyVehicleControl()"| CV
    VAC -->|"ApplyVehicleAckermannControl()"| CV
    CV -->|"Update()"| AC
    AC -->|"Apply physics inputs"| CVC
    VPC -->|"ApplyVehiclePhysicsControl()"| CV
    CV -->|"Setup physics"| CVC
    CVC -->|"Physics Ticks"| BMC
```
Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h:77-118](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp:41-56]()

---

## Vehicle Control Interfaces

CARLA provides two primary methods for controlling a vehicle: standard input-based control and Ackermann steering geometry control.

### 1. Standard Vehicle Control (`VehicleControl`)
This represents the raw inputs typically found in a car (throttle, steer, brake).
- **Throttle**: [0.0, 1.0]
- **Steer**: [-1.0, 1.0]
- **Brake**: [0.0, 1.0]
- **Handbrake**: Boolean
- **Reverse**: Boolean
- **Manual Gear Shift**: Boolean + Gear index

### 2. Ackermann Control (`VehicleAckermannControl`)
Designed for robotics and precise path following, this interface allows controlling the vehicle via physical targets:
- **Steer Angle**: Target angle of the wheels in degrees.
- **Speed**: Target speed in m/s.
- **Acceleration**: Target acceleration in m/s².
- **Jerk**: Rate of change of acceleration.

The `FAckermannController` class inside `ACarlaWheeledVehicle` translates these targets into throttle, steer, and brake values based on the vehicle's current physics profile.

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h:107-117](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp:161-162]()

---

## Physics Configuration

Vehicle behavior is defined by two primary RPC structures: `VehiclePhysicsControl` (the vehicle body and engine) and `WheelPhysicsControl` (individual wheel properties).

### Vehicle Physics Control
The `carla::rpc::VehiclePhysicsControl` struct defines the global properties of the vehicle.

| Category | Key Members | Description |
| :--- | :--- | :--- |
| **Engine** | `torque_curve`, `max_rpm`, `idle_rpm` | Defines the power delivery of the motor. |
| **Transmission** | `forward_gear_ratios`, `final_ratio`, `gear_change_time` | Configures the gearbox and shift speeds. |
| **Mass/Drag** | `mass`, `drag_coefficient`, `center_of_mass` | Influences inertia, aerodynamics, and stability. |
| **Steering** | `steering_curve` | Maps vehicle speed to maximum steering effectiveness. |

Sources: [LibCarla/source/carla/rpc/VehiclePhysicsControl.h:20-66](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp:178-181]()

### Wheel Physics Control
Each wheel can be configured independently via `carla::rpc::WheelPhysicsControl`.

**Diagram: Wheel Physics Data Structure**
```mermaid
classDiagram
    class WheelPhysicsControl {
        +float wheel_radius
        +float wheel_width
        +float wheel_mass
        +float cornering_stiffness
        +float friction_force_multiplier
        +Vector3D suspension_axis
        +float spring_rate
        +float damping_ratio
        +float max_steer_angle
        +bool abs_enabled
    }
```
Sources: [LibCarla/source/carla/rpc/WheelPhysicsControl.h:19-59](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp:120-134]()

---

## Advanced Physics Features

### Sticky Control Optimization
To optimize network traffic and simulation stability, CARLA implements "sticky" controls. When a client sends a control command, the server maintains that state until a new command is received or a timeout occurs. This prevents the vehicle from flickering between active control and idle states during network jitter.

### Wheel Friction and Triggers
Vehicle friction is not static. It is initialized with a default `FrictionScale` (typically 3.5f) but can be dynamically modified by `AFrictionTrigger` actors in the map.
- **Initialization**: During `BeginPlay()`, the `ACarlaWheeledVehicle` resets wheel friction to default values.
- **Dynamic Updates**: The vehicle checks for overlapping `AFrictionTrigger` actors to update the `FrictionScale` (e.g., simulating icy or wet roads).

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp:120-146]()

### Center of Mass and Stability
The Center of Mass (CoM) is critical for rollover simulation. Users can offset the CoM via `VehiclePhysicsControl`.
- **Function**: `SetCenterOfMass` updates the `UChaosWheeledVehicleMovementComponent` with the new offset.
- **Rollover Detection**: CARLA monitors the vehicle orientation; if the vehicle exceeds stability limits, it can trigger a `VehicleFailureState::Rollover`.

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h:180-195](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp:948-951]()

---

## Geometry and Math Utilities

Vehicle physics relies heavily on the `carla::geom` library for coordinate transformations.

- **Vector3D**: Used for velocity, acceleration, and location. Includes methods for unit conversion (meters to centimeters for Unreal). [LibCarla/source/carla/geom/Vector3D.h:175-184]()
- **Transform**: Handles the conversion between local vehicle space and global world space. [LibCarla/source/carla/geom/Transform.h:67-88]()
- **Math Utilities**: Provides `GetForwardVector`, `GetRightVector`, and `GetUpVector` based on vehicle rotation (Pitch/Yaw/Roll). [LibCarla/source/carla/geom/Math.cpp:117-149]()

### Coordinate Systems
CARLA uses a **Right-Handed System** (X-forward, Y-right, Z-up) in the API, but Unreal Engine uses a **Left-Handed System**. The `Location` and `Rotation` classes handle these conversions automatically when `LIBCARLA_INCLUDED_FROM_UE4` is defined.

Sources: [LibCarla/source/carla/geom/Location.h:82-89](), [LibCarla/source/carla/geom/Rotation.h:100-127]()

---

## Recording Physics Data
The `CarlaRecorder` system captures physics states per frame to allow for high-fidelity replays. This includes:
- **Transform**: Position and rotation.
- **Velocity**: Linear velocity of the chassis.
- **Physics Controls**: The active `VehiclePhysicsControl` state.

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:263-270](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp:15-51]()

---

# Page: Traffic and Pedestrian Systems

# Traffic and Pedestrian Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/client/WalkerAIController.cpp](LibCarla/source/carla/client/WalkerAIController.cpp)
- [LibCarla/source/carla/client/WalkerAIController.h](LibCarla/source/carla/client/WalkerAIController.h)
- [LibCarla/source/carla/client/detail/WalkerNavigation.cpp](LibCarla/source/carla/client/detail/WalkerNavigation.cpp)
- [LibCarla/source/carla/client/detail/WalkerNavigation.h](LibCarla/source/carla/client/detail/WalkerNavigation.h)
- [LibCarla/source/carla/nav/Navigation.cpp](LibCarla/source/carla/nav/Navigation.cpp)
- [LibCarla/source/carla/nav/Navigation.h](LibCarla/source/carla/nav/Navigation.h)
- [LibCarla/source/carla/nav/WalkerEvent.cpp](LibCarla/source/carla/nav/WalkerEvent.cpp)
- [LibCarla/source/carla/nav/WalkerEvent.h](LibCarla/source/carla/nav/WalkerEvent.h)
- [LibCarla/source/carla/nav/WalkerManager.cpp](LibCarla/source/carla/nav/WalkerManager.cpp)
- [LibCarla/source/carla/nav/WalkerManager.h](LibCarla/source/carla/nav/WalkerManager.h)
- [LibCarla/source/carla/trafficmanager/ALSM.cpp](LibCarla/source/carla/trafficmanager/ALSM.cpp)
- [LibCarla/source/carla/trafficmanager/ALSM.h](LibCarla/source/carla/trafficmanager/ALSM.h)
- [LibCarla/source/carla/trafficmanager/CollisionStage.cpp](LibCarla/source/carla/trafficmanager/CollisionStage.cpp)
- [LibCarla/source/carla/trafficmanager/CollisionStage.h](LibCarla/source/carla/trafficmanager/CollisionStage.h)
- [LibCarla/source/carla/trafficmanager/Constants.h](LibCarla/source/carla/trafficmanager/Constants.h)
- [LibCarla/source/carla/trafficmanager/DataStructures.h](LibCarla/source/carla/trafficmanager/DataStructures.h)
- [LibCarla/source/carla/trafficmanager/InMemoryMap.cpp](LibCarla/source/carla/trafficmanager/InMemoryMap.cpp)
- [LibCarla/source/carla/trafficmanager/InMemoryMap.h](LibCarla/source/carla/trafficmanager/InMemoryMap.h)
- [LibCarla/source/carla/trafficmanager/LocalizationStage.cpp](LibCarla/source/carla/trafficmanager/LocalizationStage.cpp)
- [LibCarla/source/carla/trafficmanager/LocalizationStage.h](LibCarla/source/carla/trafficmanager/LocalizationStage.h)
- [LibCarla/source/carla/trafficmanager/LocalizationUtils.cpp](LibCarla/source/carla/trafficmanager/LocalizationUtils.cpp)
- [LibCarla/source/carla/trafficmanager/LocalizationUtils.h](LibCarla/source/carla/trafficmanager/LocalizationUtils.h)
- [LibCarla/source/carla/trafficmanager/MotionPlanStage.cpp](LibCarla/source/carla/trafficmanager/MotionPlanStage.cpp)
- [LibCarla/source/carla/trafficmanager/MotionPlanStage.h](LibCarla/source/carla/trafficmanager/MotionPlanStage.h)
- [LibCarla/source/carla/trafficmanager/PIDController.h](LibCarla/source/carla/trafficmanager/PIDController.h)
- [LibCarla/source/carla/trafficmanager/Parameters.cpp](LibCarla/source/carla/trafficmanager/Parameters.cpp)
- [LibCarla/source/carla/trafficmanager/Parameters.h](LibCarla/source/carla/trafficmanager/Parameters.h)
- [LibCarla/source/carla/trafficmanager/SimpleWaypoint.cpp](LibCarla/source/carla/trafficmanager/SimpleWaypoint.cpp)
- [LibCarla/source/carla/trafficmanager/SimpleWaypoint.h](LibCarla/source/carla/trafficmanager/SimpleWaypoint.h)
- [LibCarla/source/carla/trafficmanager/TrafficLightStage.cpp](LibCarla/source/carla/trafficmanager/TrafficLightStage.cpp)
- [LibCarla/source/carla/trafficmanager/TrafficLightStage.h](LibCarla/source/carla/trafficmanager/TrafficLightStage.h)
- [LibCarla/source/carla/trafficmanager/TrafficManager.cpp](LibCarla/source/carla/trafficmanager/TrafficManager.cpp)
- [LibCarla/source/carla/trafficmanager/TrafficManager.h](LibCarla/source/carla/trafficmanager/TrafficManager.h)
- [LibCarla/source/carla/trafficmanager/TrafficManagerBase.h](LibCarla/source/carla/trafficmanager/TrafficManagerBase.h)
- [LibCarla/source/carla/trafficmanager/TrafficManagerClient.h](LibCarla/source/carla/trafficmanager/TrafficManagerClient.h)
- [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.cpp](LibCarla/source/carla/trafficmanager/TrafficManagerLocal.cpp)
- [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.h](LibCarla/source/carla/trafficmanager/TrafficManagerLocal.h)
- [LibCarla/source/carla/trafficmanager/TrafficManagerRemote.cpp](LibCarla/source/carla/trafficmanager/TrafficManagerRemote.cpp)
- [LibCarla/source/carla/trafficmanager/TrafficManagerRemote.h](LibCarla/source/carla/trafficmanager/TrafficManagerRemote.h)
- [LibCarla/source/carla/trafficmanager/TrafficManagerServer.h](LibCarla/source/carla/trafficmanager/TrafficManagerServer.h)

</details>



CARLA provides systems for populating simulations with autonomous actors to create realistic urban traffic scenarios. The primary components are:

- **Traffic Manager**: A C++ module controlling vehicles in autopilot mode through a multi-stage pipeline, exposed via RPC.
- **Pedestrian Navigation**: A system utilizing the Recast & Detour library to manage walker crowds and pathfinding on a navigation mesh.
- **In-Memory Map**: A discretized representation of the road network used for efficient vehicle localization and routing.

## Traffic Manager Architecture

The Traffic Manager (TM) is a server-side module designed with a modular architecture that processes vehicles through several stages during each simulation step. It operates on a client-server model where multiple clients can connect to a single Traffic Manager instance via a dedicated RPC port.

### Code Entity Map: Traffic Manager Core
The following diagram maps high-level functional concepts to the specific C++ classes and data structures implemented in `LibCarla`.

```mermaid
graph TD
    subgraph "LibCarla Traffic Manager"
        TM["TrafficManagerLocal"]
        ALSM["ALSM (Agent Lifecycle)"]
        SS["SimulationState"]
        TT["TrackTraffic"]
        IMM["InMemoryMap"]
        PARAMS["Parameters"]
        
        subgraph "Pipeline Stages"
            LS["LocalizationStage"]
            CS["CollisionStage"]
            TLS["TrafficLightStage"]
            MPS["MotionPlanStage"]
            VLS["VehicleLightStage"]
        end

        TM -->|owns| ALSM
        TM -->|owns| LS
        TM -->|owns| CS
        TM -->|owns| TLS
        TM -->|owns| MPS
        
        ALSM -->|updates| SS
        ALSM -->|updates| TT
        LS -->|queries| IMM
        LS -->|queries| PARAMS
        CS -->|queries| SS
        CS -->|queries| TT
    end
```
Sources: [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.h:20-98](), [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.cpp:37-100]()

## Processing Stages

The Traffic Manager processes vehicles through five sequential stages to determine their movement and behavior. Each stage inherits from a base `Stage` class and implements an `Update` method.

### 1. Localization Stage
The `LocalizationStage` defines the near-future path for each vehicle. It maintains a `BufferMap` [LibCarla/source/carla/trafficmanager/LocalizationStage.h:35]() which stores a `deque` of `SimpleWaypoint` objects for every registered vehicle.

- **Horizon Calculation**: It calculates a look-ahead horizon based on `vehicle_speed * HORIZON_RATE` [LibCarla/source/carla/trafficmanager/LocalizationStage.cpp:45]().
- **Lane Changes**: Decisions are made based on `Parameters` (e.g., `perc_keep_slow`, `perc_random_leftlanechange`) [LibCarla/source/carla/trafficmanager/LocalizationStage.cpp:120-130]().
- **Junction Handling**: It detects junction entrances by looking ahead in the buffer [LibCarla/source/carla/trafficmanager/LocalizationStage.cpp:80-83]().

Sources: [LibCarla/source/carla/trafficmanager/LocalizationStage.cpp:36-160](), [LibCarla/source/carla/trafficmanager/LocalizationStage.h:32-89]()

### 2. Collision Stage
The `CollisionStage` handles spatial negotiation between actors. It utilizes `boost::geometry` to perform intersection checks between vehicle "geodesic boundaries".

- **Bounding Box Extension**: Vehicle bounding boxes are extended forward based on velocity using `VEL_EXT_FACTOR` [LibCarla/source/carla/trafficmanager/CollisionStage.cpp:122-126]().
- **Negotiation**: The `NegotiateCollision` method determines which vehicle should yield based on proximity and path overlap [LibCarla/source/carla/trafficmanager/CollisionStage.cpp:89-100]().
- **Hazard Detection**: If a collision is imminent, it sets a `collision_hazard` flag in the `CollisionFrame` [LibCarla/source/carla/trafficmanager/CollisionStage.cpp:108]().

Sources: [LibCarla/source/carla/trafficmanager/CollisionStage.cpp:34-110](), [LibCarla/source/carla/trafficmanager/CollisionStage.h:52-110]()

### 3. Traffic Light Stage
The `TrafficLightStage` governs behavior at controlled and uncontrolled intersections.

- **Signalized Junctions**: It checks the `TrafficLightState` from the `SimulationState`. If red/yellow, it checks `GetPercentageRunningLight` to decide if the vehicle ignores the signal [LibCarla/source/carla/trafficmanager/TrafficLightStage.cpp:50-59]().
- **Unsignalized Junctions**: Implements a priority system using `entering_vehicles_map` [LibCarla/source/carla/trafficmanager/TrafficLightStage.cpp:85-91](). Vehicles must stop for at least `MINIMUM_STOP_TIME` before entering [LibCarla/source/carla/trafficmanager/TrafficLightStage.cpp:121]().

Sources: [LibCarla/source/carla/trafficmanager/TrafficLightStage.cpp:31-80](), [LibCarla/source/carla/trafficmanager/Constants.h:111-114]()

### 4. Motion Plan Stage
The `MotionPlanStage` translates the high-level decisions into low-level `VehicleControl` signals (throttle, brake, steer). It uses PID controllers defined in `PIDController.h`.

- **Target Velocity**: Adjusted based on speed limits and `percentage_speed_difference` parameters [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.cpp:102]().
- **Constants**: Uses physics constants like `GRAVITY` (9.81f) and `FRICTION` (0.6f) for stopping distance calculations [LibCarla/source/carla/trafficmanager/Constants.h:128-129]().

Sources: [LibCarla/source/carla/trafficmanager/MotionPlanStage.h:20-50](), [LibCarla/source/carla/trafficmanager/Constants.h:116-133]()

## Pedestrian Navigation System

Pedestrians in CARLA are managed by the `Navigation` class, which wraps the **Recast & Detour** library.

### Code Entity Map: Pedestrian AI
The following diagram illustrates the relationship between the client-side controllers and the navigation backend.

```mermaid
graph LR
    subgraph "Client Space"
        WAI["WalkerAIController"]
        WN["WalkerNavigation"]
    end

    subgraph "Nav Subsystem (LibCarla)"
        NAV["Navigation"]
        WM["WalkerManager"]
        DT["DetourCrowd"]
        NM["dtNavMesh"]
    end

    WAI -->|requests| WN
    WN -->|updates| NAV
    NAV -->|manages| WM
    NAV -->|owns| DT
    NAV -->|queries| NM
```
Sources: [LibCarla/source/carla/nav/Navigation.h:57-153](), [LibCarla/source/carla/client/detail/WalkerNavigation.cpp:24-31]()

### Navigation Mesh and Crowd Management
- **NavMesh Loading**: The `Navigation::Load` function parses binary `.bin` files containing the navigation mesh tiles [LibCarla/source/carla/nav/Navigation.cpp:100-180]().
- **Crowd Manager**: `dtAllocCrowd` is used to initialize a crowd manager that handles local avoidance and steering for up to `MAX_AGENTS` (default 500) [LibCarla/source/carla/nav/Navigation.cpp:34, 211]().
- **Area Costs**: Different costs are assigned to areas like `CARLA_AREA_ROAD` (cost 10.0) and `CARLA_AREA_GRASS` (cost 1.0) to influence pathfinding [LibCarla/source/carla/nav/Navigation.cpp:43-44, 223]().
- **Vehicle Avoidance**: Vehicles are added to the crowd as obstacles via `Navigation::UpdateVehicles`, which takes `VehicleCollisionInfo` (transform and bounding box) to ensure pedestrians avoid them [LibCarla/source/carla/nav/Navigation.h:47-51, 87]().

Sources: [LibCarla/source/carla/nav/Navigation.cpp:51-230](), [LibCarla/source/carla/nav/Navigation.h:26-44]()

## Execution Modes

### Synchronous Mode
In synchronous mode, the Traffic Manager waits for a trigger from the client before executing a cycle. This is controlled via `step_begin_trigger` and `step_execution_mutex` [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.cpp:156-160]().

### Hybrid Physics Mode
To optimize performance, the TM can run in Hybrid Physics Mode. Vehicles within a `PHYSICS_RADIUS` (default 50.0m) [LibCarla/source/carla/trafficmanager/Constants.h:37]() are calculated with full Unreal Engine physics, while those outside are moved via simple teleportation based on the `MotionPlanStage` output [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.cpp:163-171]().

Sources: [LibCarla/source/carla/trafficmanager/TrafficManagerLocal.cpp:149-185](), [LibCarla/source/carla/trafficmanager/Constants.h:33-38]()

---

# Page: Python API

# Python API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/index.md](Docs/index.md)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)
- [mkdocs.yml](mkdocs.yml)

</details>



The Python API provides the primary interface for users to interact with the CARLA simulator. It exposes a comprehensive set of classes and methods that wrap the underlying C++ LibCarla Client library through Boost.Python bindings. This API enables users to control simulation parameters, spawn and manage actors, collect sensor data, and query world state from Python scripts.

This document covers the architecture, structure, and implementation of the Python API binding layer. For detailed technical documentation on specific subsystems, refer to the child pages listed below.

## Child Pages

*   **[Python API Architecture](#4.1)** — Detailed explanation of the Boost.Python binding architecture, the `BOOST_PYTHON_MODULE` structure, and how C++ memory management and types are exposed to Python.
*   **[API Reference](#4.2)** — Comprehensive reference for core classes: `Client`, `World`, `Actor`, `Vehicle`, `Walker`, `Map`, `Sensor`, and `Blueprint`.
*   **[Example Scripts](#4.3)** — Documentation of provided utility and demonstration scripts such as `manual_control.py`, `generate_traffic.py`, and `no_rendering_mode.py`.
*   **[Agent Framework](#4.4)** — Overview of the autonomous driving agent classes (`BasicAgent`, `BehaviorAgent`) used for high-level navigation and behavior simulation.

---

## Boost.Python Binding Architecture

The Python API is implemented as a Boost.Python module that creates Python bindings for selected C++ classes from LibCarla Client. This binding layer translates Python calls into C++ method invocations and handles data type conversions.

### Module Initialization Structure

```mermaid
graph TB
    subgraph "Python Space"
        USER["User Script<br/>my_simulation.py"]
        CARLA_MOD["carla module<br/>import carla"]
    end
    
    subgraph "Boost.Python Layer"
        MODULE["BOOST_PYTHON_MODULE(carla)<br/>PythonAPI.cpp:31"]
        EXPORT_FUNCS["Export Functions<br/>export_client()<br/>export_world()<br/>export_actor()..."]
    end
    
    subgraph "C++ Binding Implementations"
        CLIENT_PY["Client.cpp<br/>Boost.Python bindings"]
        WORLD_PY["World.cpp<br/>Boost.Python bindings"]
        ACTOR_PY["Actor.cpp<br/>Boost.Python bindings"]
        SENSOR_PY["Sensor.cpp<br/>Boost.Python bindings"]
    end
    
    subgraph "LibCarla Client (C++)"
        CPP_CLIENT["carla::client::Client"]
        CPP_WORLD["carla::client::World"]
        CPP_ACTOR["carla::client::Actor"]
        CPP_SENSOR["carla::client::Sensor"]
    end
    
    USER --> CARLA_MOD
    CARLA_MOD --> MODULE
    MODULE --> EXPORT_FUNCS
    EXPORT_FUNCS --> CLIENT_PY
    EXPORT_FUNCS --> WORLD_PY
    EXPORT_FUNCS --> ACTOR_PY
    EXPORT_FUNCS --> SENSOR_PY
    
    CLIENT_PY --> CPP_CLIENT
    WORLD_PY --> CPP_WORLD
    ACTOR_PY --> CPP_ACTOR
    SENSOR_PY --> CPP_SENSOR
```

**Sources:** [PythonAPI/carla/src/PythonAPI.cpp:1-58]()

The module initialization occurs in [PythonAPI/carla/src/PythonAPI.cpp:31]() where `BOOST_PYTHON_MODULE(carla)` defines the Python module entry point. This function calls a series of `export_*()` functions that register C++ classes and their methods with the Python interpreter.

For details, see [Python API Architecture](#4.1).

---

## API Documentation System

The Python API documentation is generated from YAML specification files that define the structure and docstrings for all exposed classes and methods. This ensures consistency between the source code and the reference.

### Documentation Generation Pipeline

```mermaid
graph LR
    subgraph "Source Files"
        CLIENT_YML["client.yml<br/>Client & TM specs"]
        WORLD_YML["world.yml<br/>World & Settings"]
        ACTOR_YML["actor.yml<br/>Actor hierarchy"]
        SENSOR_YML["sensor.yml<br/>Sensor classes"]
        DATA_YML["sensor_data.yml<br/>SensorData types"]
        MAP_YML["map.yml<br/>Map & Waypoint"]
        CONTROL_YML["control.yml<br/>Control classes"]
    end
    
    subgraph "Generator Script"
        DOC_GEN["doc_gen.py<br/>Python script"]
        YAML_PARSER["yaml.safe_load()<br/>Parse YAML"]
        MD_GEN["MarkdownFile class<br/>Generate markdown"]
    end
    
    subgraph "Generated Output"
        API_MD["python_api.md<br/>Comprehensive reference"]
    end
    
    CLIENT_YML --> YAML_PARSER
    WORLD_YML --> YAML_PARSER
    ACTOR_YML --> YAML_PARSER
    SENSOR_YML --> YAML_PARSER
    DATA_YML --> YAML_PARSER
    MAP_YML --> YAML_PARSER
    CONTROL_YML --> YAML_PARSER
    
    YAML_PARSER --> DOC_GEN
    DOC_GEN --> MD_GEN
    MD_GEN --> API_MD
```

**Sources:** [PythonAPI/docs/doc_gen.py:1-658](), [PythonAPI/docs/client.yml:1-8](), [PythonAPI/docs/world.yml:1-8]()

The generator script [PythonAPI/docs/doc_gen.py]() processes files in `PythonAPI/docs/` to produce the final reference. Each YAML file defines `classes`, `methods`, `instance_variables`, and their corresponding `doc` strings.

For details, see [API Reference](#4.2).

---

## Core API Classes

The Python API exposes several primary classes for simulation control:

### Client and World
*   **`carla.Client`**: Connects to the server. Manages world loading and the recorder [PythonAPI/docs/client.yml:7-344]().
*   **`carla.World`**: The main simulation object. Handles actor spawning, weather, and the simulation tick [PythonAPI/docs/world.yml:454-816]().
*   **`carla.WorldSettings`**: Configures `synchronous_mode`, `fixed_delta_seconds`, and rendering options [PythonAPI/docs/world.yml:107-236]().

### Actors and Blueprints
*   **`carla.Actor`**: Base class for all entities. Provides `get_transform()`, `set_location()`, and physics methods [PythonAPI/docs/actor.yml:5-199]().
*   **`carla.Vehicle`**: Extends Actor with driving controls like `apply_control()` and `set_autopilot()` [PythonAPI/docs/actor.yml:251-677]().
*   **`carla.BlueprintLibrary`**: A collection of `carla.ActorBlueprint` objects used to spawn specific models [PythonAPI/docs/blueprint.yml:337-371]().

### Sensors and Data
*   **`carla.Sensor`**: Actors that produce data. They use the `listen(callback)` method to stream data to Python [PythonAPI/docs/sensor.yml:33-62]().
*   **`carla.SensorData`**: Base class for all sensor outputs, such as `carla.Image` (Cameras), `carla.LidarMeasurement`, and `carla.GnssMeasurement` [PythonAPI/docs/sensor_data.yml:5-17]().

### Map and Navigation
*   **`carla.Map`**: Provides the road topology and OpenDRIVE information [PythonAPI/docs/map.yml:129-288]().
*   **`carla.Waypoint`**: Represents a specific point on a lane, allowing for navigation via `next(distance)` [PythonAPI/docs/map.yml:323-440]().

---

## API Usage Patterns

### Synchronous vs Asynchronous Mode
By default, CARLA runs in **Asynchronous mode**, where the server steps as fast as possible. In **Synchronous mode**, the client controls the simulation step using `world.tick()`. This is configured via `carla.WorldSettings` [PythonAPI/docs/world.yml:113-117]().

### Batch Commands
For high-performance operations (like spawning 100 vehicles), the API provides the `carla.command` module. Commands like `SpawnActor` or `DestroyActor` can be grouped and sent to the server in a single packet using `client.apply_batch()` [PythonAPI/docs/commands.yml:1-338](), [PythonAPI/docs/client.yml:38-61]().

### Example Scripts and Utilities
CARLA includes a suite of example scripts in the `PythonAPI/examples` directory to demonstrate these patterns. These include `manual_control.py` for human driving and `generate_traffic.py` for populating maps with NPC vehicles.

For details, see [Example Scripts](#4.3).

**Sources:** [Docs/python_api.md:1-100](), [PythonAPI/docs/client.yml:1-100](), [PythonAPI/docs/world.yml:1-100](), [PythonAPI/docs/actor.yml:1-100]()

---

# Page: Python API Architecture

# Python API Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [LibCarla/source/carla/Iterator.h](LibCarla/source/carla/Iterator.h)
- [LibCarla/source/carla/StringUtil.cpp](LibCarla/source/carla/StringUtil.cpp)
- [LibCarla/source/carla/StringUtil.h](LibCarla/source/carla/StringUtil.h)
- [LibCarla/source/carla/client/ActorAttribute.cpp](LibCarla/source/carla/client/ActorAttribute.cpp)
- [LibCarla/source/carla/client/ActorAttribute.h](LibCarla/source/carla/client/ActorAttribute.h)
- [LibCarla/source/carla/client/ActorBlueprint.cpp](LibCarla/source/carla/client/ActorBlueprint.cpp)
- [LibCarla/source/carla/client/ActorBlueprint.h](LibCarla/source/carla/client/ActorBlueprint.h)
- [LibCarla/source/carla/client/BlueprintLibrary.cpp](LibCarla/source/carla/client/BlueprintLibrary.cpp)
- [LibCarla/source/carla/client/BlueprintLibrary.h](LibCarla/source/carla/client/BlueprintLibrary.h)
- [LibCarla/source/carla/sensor/SensorRegistry.h](LibCarla/source/carla/sensor/SensorRegistry.h)
- [LibCarla/source/carla/sensor/data/Color.h](LibCarla/source/carla/sensor/data/Color.h)
- [LibCarla/source/carla/sensor/data/DVSEventArray.h](LibCarla/source/carla/sensor/data/DVSEventArray.h)
- [LibCarla/source/carla/sensor/data/Image.h](LibCarla/source/carla/sensor/data/Image.h)
- [LibCarla/source/carla/sensor/data/ImageTmpl.h](LibCarla/source/carla/sensor/data/ImageTmpl.h)
- [LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.cpp](LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.h](LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.h)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)

</details>



## Purpose and Scope

This document describes the architecture of CARLA's Python API, focusing on how C++ code in `LibCarla` is exposed to Python through Boost.Python bindings, the module structure, and the build system that produces the `carla` Python package. The Python API provides a scriptable interface to CARLA's simulation capabilities, implemented as a native extension module that wraps the C++ `LibCarla-Client` library.

---

## Architecture Overview

The Python API follows a layered structure that bridges the gap between high-level Python scripts and the low-level C++ simulation client.

### Layered Architecture

```mermaid
graph TB
    subgraph "Python User Space"
        UserScript["User Python Scripts<br/>(manual_control.py, etc)"]
    end
    
    subgraph "Python API Module (carla)"
        PythonClasses["Python Classes<br/>Client, World, Actor, etc"]
    end
    
    subgraph "Boost.Python Binding Layer"
        BoostBindings["BOOST_PYTHON_MODULE(carla)<br/>Wrapper Functions"]
        TypeConversions["Type Converters<br/>C++ ↔ Python"]
    end
    
    subgraph "LibCarla-Client (C++)"
        ClientLib["carla::client::*<br/>C++ Classes"]
        RPCClient["RPC Client<br/>rpc::Client"]
        StreamClient["Streaming Client<br/>streaming::Client"]
    end
    
    subgraph "Network Layer"
        TCP["RPC Socket<br/>Port 2000"]
        StreamTCP["Streaming Socket<br/>Port 2001"]
    end
    
    UserScript --> PythonClasses
    PythonClasses --> BoostBindings
    BoostBindings --> TypeConversions
    TypeConversions --> ClientLib
    ClientLib --> RPCClient
    ClientLib --> StreamClient
    RPCClient --> TCP
    StreamClient --> StreamTCP
```

**Sources:** [PythonAPI/docs/client.yml:10-12](), [PythonAPI/docs/doc_gen.py:15-21](), [Docs/python_api.md:1-2]()

The architecture is divided into:
1.  **User Script Layer**: Scripts like `manual_control.py` or `generate_traffic.py` [Docs/python_api.md:46-46]().
2.  **Python Module Layer**: The `carla` package containing classes like `carla.Client` [PythonAPI/docs/client.yml:7-7]() and `carla.World` [PythonAPI/docs/world.yml:107-107]().
3.  **Boost.Python Binding Layer**: C++ code using `BOOST_PYTHON_MODULE` to expose LibCarla.
4.  **LibCarla-Client Layer**: The underlying C++ library managing the simulation state and networking.

---

## Boost.Python Binding System

The API uses **Boost.Python** to create bindings. The C++ classes in `LibCarla` are mapped to Python classes, allowing Python to call C++ methods and access C++ properties directly.

### BOOST_PYTHON_MODULE Structure

The module is organized into several exported subsystems. Each subsystem handles a specific part of the CARLA ecosystem.

```mermaid
graph TB
    subgraph "BOOST_PYTHON_MODULE(carla)"
        ExportClient["export_client()<br/>Client, ClientSideSensor"]
        ExportWorld["export_world()<br/>World, WorldSettings, Timestamp"]
        ExportActor["export_actor()<br/>Actor, Vehicle, Walker"]
        ExportSensor["export_sensor()<br/>Sensor, SensorData"]
        ExportMap["export_map()<br/>Map, Waypoint, LaneType"]
        ExportGeom["export_geom()<br/>Vector3D, Transform, Location"]
        ExportControl["export_control()<br/>VehicleControl, WalkerControl"]
    end
    
    ExportClient --> ClientEntity["carla.Client"]
    ExportWorld --> WorldEntity["carla.World"]
    ExportActor --> ActorEntity["carla.Actor"]
    ExportSensor --> SensorEntity["carla.Sensor"]
    ExportMap --> MapEntity["carla.Map"]
    ExportGeom --> GeomEntity["carla.Vector3D"]
```

**Sources:** [PythonAPI/docs/client.yml:2-7](), [PythonAPI/docs/world.yml:2-107](), [PythonAPI/docs/actor.yml:2-5](), [PythonAPI/docs/sensor.yml:2-5](), [PythonAPI/docs/map.yml:2-129]()

### Type Conversion and Data Flow

Boost.Python handles the conversion between Python types (like `float`, `str`, `list`) and C++ types (like `double`, `std::string`, `std::vector`).

| Python Type | C++ Type | Used In |
| :--- | :--- | :--- |
| `carla.Vector3D` | `carla::geom::Vector3D` | Coordinates, velocities [PythonAPI/docs/geom.yml:89-106]() |
| `carla.Transform` | `carla::geom::Transform` | Actor placement [PythonAPI/docs/actor.yml:137-140]() |
| `list(carla.Actor)` | `std::vector<SharedPtr<Actor>>` | `World.get_actors()` [PythonAPI/docs/world.yml:62-65]() |
| `dict` | `std::map<std::string, std::string>` | Actor attributes [PythonAPI/docs/actor.yml:11-14]() |

**Sources:** [PythonAPI/docs/geom.yml:89-106](), [PythonAPI/docs/actor.yml:11-14](), [PythonAPI/docs/world.yml:62-65]()

---

## Module Organization

The API is organized around core classes that manage simulation entities and data.

### Core API Classes

| Class | Purpose | Key Methods/Variables |
| :--- | :--- | :--- |
| `carla.Client` | Primary connection to the CARLA server [PythonAPI/docs/client.yml:7-10](). | `load_world()`, `apply_batch()` [PythonAPI/docs/client.yml:38-108]() |
| `carla.World` | Manages the simulation state, actors, and weather [PythonAPI/docs/world.yml:107-110](). | `spawn_actor()`, `get_map()`, `tick()` [PythonAPI/docs/world.yml:107-160]() |
| `carla.Actor` | Base class for everything in the simulation [PythonAPI/docs/actor.yml:5-8](). | `get_location()`, `set_transform()`, `destroy()` [PythonAPI/docs/actor.yml:94-153]() |
| `carla.Vehicle` | Specialized actor for cars and trucks [Docs/python_api.md:39-40](). | `apply_control()`, `get_physics_control()` [PythonAPI/docs/commands.yml:120-144]() |
| `carla.Sensor` | Specialized actor that streams data [PythonAPI/docs/sensor_data.yml:5-8](). | `listen(callback)`, `stop()` [Docs/ref_sensors.md:1-17]() |

**Sources:** [PythonAPI/docs/client.yml:7-108](), [PythonAPI/docs/world.yml:107-160](), [PythonAPI/docs/actor.yml:5-153](), [PythonAPI/docs/commands.yml:120-144](), [Docs/ref_sensors.md:1-17]()

### Sensor Data Hierarchy

Sensors produce specific data types that inherit from `carla.SensorData` [PythonAPI/docs/sensor_data.yml:5-17]().

```mermaid
graph TD
    SensorData["carla.SensorData"]
    Image["carla.Image (Cameras)"]
    Lidar["carla.LidarMeasurement"]
    Collision["carla.CollisionEvent"]
    Gnss["carla.GnssMeasurement"]
    Imu["carla.IMUMeasurement"]
    
    SensorData --> Image
    SensorData --> Lidar
    SensorData --> Collision
    SensorData --> Gnss
    SensorData --> Imu
```

**Sources:** [PythonAPI/docs/sensor_data.yml:5-17](), [Docs/ref_sensors.md:22-130]()

---

## API Documentation Generation

The documentation for the Python API is generated using a custom script, `doc_gen.py`, which parses YAML files describing the classes and methods.

### Documentation Pipeline

1.  **YAML Definitions**: Files like `client.yml`, `world.yml`, and `actor.yml` define the API structure [PythonAPI/docs/doc_gen.py:156-163]().
2.  **Validation**: The script ensures all classes and methods have documentation and correct types [PythonAPI/docs/doc_gen.py:165-214]().
3.  **Markdown Generation**: The script produces `python_api.md` with HTML anchors for easy linking [PythonAPI/docs/doc_gen.py:76-91]().

**Sources:** [PythonAPI/docs/doc_gen.py:76-214](), [PythonAPI/docs/client.yml:1-2](), [PythonAPI/docs/world.yml:1-2]()

---

## Control and Physics Integration

The Python API exposes complex control structures to interact with the physics engine (PhysX) inside Unreal Engine.

### Control Data Flow

```mermaid
graph LR
    subgraph "Python Script"
        Control["carla.VehicleControl"]
    end
    
    subgraph "RPC Command"
        ApplyControl["command.ApplyVehicleControl"]
    end
    
    subgraph "C++ Backend"
        PhysX["PhysX Engine / Unreal Vehicle"]
    end
    
    Control -- "throttle, steer, brake" --> ApplyControl
    ApplyControl -- "RPC call" --> PhysX
```

**Sources:** [PythonAPI/docs/control.yml:6-45](), [PythonAPI/docs/commands.yml:120-144]()

### Ackermann Controller
For advanced control, the API provides `carla.VehicleAckermannControl` [PythonAPI/docs/control.yml:89-118]() and `carla.AckermannControllerSettings` [PythonAPI/docs/control.yml:152-186](), allowing for PID-based speed and acceleration control.

**Sources:** [PythonAPI/docs/control.yml:89-186](), [Docs/python_api.md:4-19]()

---

## Summary of Exported Subsystems

The following table summarizes how C++ subsystems are mapped to the Python `carla` module:

| Subsystem | C++ Base | Python Classes | Purpose |
| :--- | :--- | :--- | :--- |
| **Geom** | `carla::geom` | `Vector3D`, `Transform`, `Location` | Spatial math and positioning [PythonAPI/docs/geom.yml:4-243]() |
| **Traffic** | `carla::traffic_manager` | `TrafficManager` | NPC vehicle behavior management |
| **Command** | `carla::rpc::Command` | `command.SpawnActor`, `command.DestroyActor` | Batching operations for performance [PythonAPI/docs/commands.yml:29-91]() |
| **Sensor Data** | `carla::sensor::data` | `Image`, `LidarMeasurement`, `ColorConverter` | Handling raw data from simulation [PythonAPI/docs/sensor_data.yml:35-152]() |
| **Weather** | `carla::rpc::WeatherParameters` | `WeatherParameters` | Controlling sun, rain, and fog [PythonAPI/docs/weather.yml:6-84]() |

**Sources:** [PythonAPI/docs/geom.yml:4-243](), [PythonAPI/docs/commands.yml:29-91](), [PythonAPI/docs/sensor_data.yml:35-152](), [PythonAPI/docs/weather.yml:6-84]()

---

# Page: API Reference

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/index.md](Docs/index.md)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [LibCarla/source/carla/client/Actor.cpp](LibCarla/source/carla/client/Actor.cpp)
- [LibCarla/source/carla/client/Actor.h](LibCarla/source/carla/client/Actor.h)
- [LibCarla/source/carla/client/Client.h](LibCarla/source/carla/client/Client.h)
- [LibCarla/source/carla/client/Vehicle.cpp](LibCarla/source/carla/client/Vehicle.cpp)
- [LibCarla/source/carla/client/Vehicle.h](LibCarla/source/carla/client/Vehicle.h)
- [LibCarla/source/carla/client/World.cpp](LibCarla/source/carla/client/World.cpp)
- [LibCarla/source/carla/client/World.h](LibCarla/source/carla/client/World.h)
- [LibCarla/source/carla/client/detail/Client.cpp](LibCarla/source/carla/client/detail/Client.cpp)
- [LibCarla/source/carla/client/detail/Client.h](LibCarla/source/carla/client/detail/Client.h)
- [LibCarla/source/carla/client/detail/Simulator.cpp](LibCarla/source/carla/client/detail/Simulator.cpp)
- [LibCarla/source/carla/client/detail/Simulator.h](LibCarla/source/carla/client/detail/Simulator.h)
- [LibCarla/source/carla/rpc/Command.h](LibCarla/source/carla/rpc/Command.h)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)
- [mkdocs.yml](mkdocs.yml)

</details>



This document provides a comprehensive reference for the CARLA Python API, serving as the primary interface for programmatically interacting with the CARLA simulator. It covers the key classes, methods, and attributes available to developers for controlling the simulation, spawning actors, managing sensors, and processing simulation data.

## Core API Structure

The CARLA Python API is organized around a client-server architecture, where your Python script runs as a client connecting to the CARLA simulation server. The underlying implementation relies on `libcarla` to handle RPC (Remote Procedure Call) and data streaming.

### Code Entity Relationship Diagram

This diagram maps the high-level Python API concepts to the internal C++ classes in `LibCarla` that handle the logic.

```mermaid
flowchart TD
    subgraph "Python API (Natural Language Space)"
        PyClient["carla.Client"]
        PyWorld["carla.World"]
        PyActor["carla.Actor"]
        PySensor["carla.Sensor"]
    end

    subgraph "C++ Implementation (Code Entity Space)"
        CppClient["carla::client::detail::Client"]
        CppSim["carla::client::detail::Simulator"]
        CppEpisode["carla::client::detail::Episode"]
        CppActor["carla::client::Actor"]
    end

    PyClient -- "wraps" --> CppClient
    PyWorld -- "interacts with" --> CppSim
    CppSim -- "manages" --> CppEpisode
    PyActor -- "proxies" --> CppActor
    CppClient -- "RPC Call" --> Server["CARLA Server (Unreal Engine)"]
```

Sources: [LibCarla/source/carla/client/detail/Client.h:69-75](), [LibCarla/source/carla/client/detail/Simulator.h:49-64](), [LibCarla/source/carla/client/detail/Episode.h:1-20](), [PythonAPI/docs/client.yml:7-10]()

## Client Connection

The `carla.Client` class connects CARLA to the server. Both server and client contain `libcarla` with differences that allow communication.

### Client Methods

| Method | Description |
| ------ | ----------- |
| `__init__(host, port, worker_threads=0)` | Constructor. Default host is `127.0.0.1`, port `2000`. `worker_threads` defines background concurrency [PythonAPI/docs/client.yml:17-34](). |
| `get_world()` | Returns the current active world object. |
| `load_world(map_name, reset_settings=True)` | Loads a new map. `map_layers` can be specified for "Opt" maps [PythonAPI/docs/client.yml:85-107](). |
| `reload_world()` | Reloads the current world using the same map [PythonAPI/docs/client.yml:109-121](). |
| `apply_batch(commands)` | Executes a list of commands in batch without waiting for response [PythonAPI/docs/client.yml:38-46](). |
| `apply_batch_sync(commands)` | Executes commands in batch and returns a list of `command.Response` [PythonAPI/docs/client.yml:48-61](). |
| `generate_opendrive_world(opendrive, parameters)` | Generates a 3D topology from an OpenDRIVE string [PythonAPI/docs/client.yml:63-83](). |

Sources: [PythonAPI/docs/client.yml:7-140](), [LibCarla/source/carla/client/detail/Client.cpp:103-150]()

## World

The `carla.World` class represents the simulation. It is the main gateway to interact with the environment, weather, and actors.

### World Settings

The `carla.WorldSettings` class controls advanced simulation parameters.

| Property | Type | Description |
| -------- | ---- | ----------- |
| `synchronous_mode` | bool | If True, server waits for client `tick()` [PythonAPI/docs/world.yml:113-116](). |
| `fixed_delta_seconds` | float | Fixed time step. Set to `0.0` for variable [PythonAPI/docs/world.yml:121-124](). |
| `substepping` | bool | Enables physics substepping for better stability [PythonAPI/docs/world.yml:125-128](). |
| `max_substeps` | int | Max physics substeps allowed (default 10) [PythonAPI/docs/world.yml:133-136](). |
| `tile_stream_distance` | float | Max distance for streaming tiled maps in Large Maps [PythonAPI/docs/world.yml:147-150](). |

Sources: [PythonAPI/docs/world.yml:107-160](), [LibCarla/source/carla/client/World.h:1-50]()

## Actors

Actors are anything that plays a role in the simulation. This includes vehicles, pedestrians, sensors, and traffic lights.

### Actor Lifecycle and Data Flow

```mermaid
sequenceDiagram
    participant Python as Python Script
    participant Simulator as carla::client::detail::Simulator
    participant Server as Unreal Engine Server

    Python->>Simulator: spawn_actor(blueprint, transform)
    Simulator->>Server: RPC: spawn_actor
    Server-->>Simulator: ActorID + Data
    Simulator-->>Python: carla.Actor Instance
    
    Note over Python, Server: Interaction Loop
    
    Python->>Simulator: set_location(new_loc)
    Simulator->>Server: RPC: set_actor_location(ActorID)
    Server-->>Simulator: OK
    
    Python->>Simulator: destroy()
    Simulator->>Server: RPC: destroy_actor(ActorID)
```

Sources: [LibCarla/source/carla/client/detail/Client.cpp:188-207](), [LibCarla/source/carla/client/detail/Simulator.cpp:73-82](), [PythonAPI/docs/actor.yml:5-100]()

### Actor Properties and Methods

- `id`: Unique identifier during the episode [PythonAPI/docs/actor.yml:15-18]().
- `type_id`: Blueprint identifier (e.g., `vehicle.tesla.model3`) [PythonAPI/docs/actor.yml:19-22]().
- `get_location()`: Returns the location received during the last tick [PythonAPI/docs/actor.yml:131-135]().
- `set_target_velocity(vector)`: Sets the actor's velocity [PythonAPI/docs/actor.yml:181-184]().
- `enable_constant_velocity(velocity)`: Maintains a constant velocity, overriding physics/TM [PythonAPI/docs/actor.yml:105-117]().

Sources: [PythonAPI/docs/actor.yml:5-200](), [LibCarla/source/carla/client/Actor.cpp:1-100]()

## Vehicles

The `carla.Vehicle` class provides specialized control for cars and trucks.

- `apply_control(control)`: Applies `carla.VehicleControl` (throttle, steer, brake) [PythonAPI/docs/actor.yml:251-255]().
- `apply_physics_control(physics_control)`: Modifies engine torque, gear ratios, and center of mass [PythonAPI/docs/actor.yml:257-261]().
- `set_light_state(light_state)`: Controls blinkers, high beams, and fog lights [PythonAPI/docs/actor.yml:376-381]().

Sources: [PythonAPI/docs/actor.yml:251-409](), [LibCarla/source/carla/client/Vehicle.cpp:1-50]()

## Sensors

Sensors collect data and stream it back to the client via a dedicated streaming port (usually `2001`).

### Sensor Reference Table

| Sensor | Blueprint | Output Class |
| ------ | --------- | ------------ |
| Collision | `sensor.other.collision` | `carla.CollisionEvent` [Docs/ref_sensors.md:22-25]() |
| Depth Camera | `sensor.camera.depth` | `carla.Image` [Docs/ref_sensors.md:45-48]() |
| GNSS | `sensor.other.gnss` | `carla.GnssMeasurement` [Docs/ref_sensors.md:113-116]() |
| LiDAR | `sensor.lidar.ray_cast` | `carla.LidarMeasurement` [Docs/ref_sensors.md:8]() |

### Data Retrieval

Sensors use a `listen` callback mechanism:
```python
sensor.listen(lambda data: print(f"Frame: {data.frame}"))
```
Data is received as a `carla.SensorData` child class containing `frame`, `timestamp`, and `transform` [PythonAPI/docs/sensor_data.yml:5-32]().

Sources: [PythonAPI/docs/sensor.yml:5-49](), [Docs/ref_sensors.md:1-131](), [PythonAPI/docs/sensor_data.yml:5-110]()

## Map and Navigation

The `carla.Map` class provides road topology and waypoint navigation.

- `get_waypoint(location)`: Returns the nearest `carla.Waypoint` on the road [PythonAPI/docs/map.yml:140-145]().
- `generate_waypoints(distance)`: Returns a list of waypoints separated by `distance` [PythonAPI/docs/map.yml:171-175]().
- `get_topology()`: Returns a list of tuples (waypoint, waypoint) representing road segments [PythonAPI/docs/map.yml:151-155]().

Sources: [PythonAPI/docs/map.yml:129-288](), [Docs/core_map.md:1-50]()

## Blueprint Library

The `carla.BlueprintLibrary` is a list of `carla.ActorBlueprint` objects.

- `filter(wildcard_pattern)`: Filters blueprints by name (e.g., `vehicle.*`) [PythonAPI/docs/world.yml:68-74]().
- `find(id)`: Returns a specific blueprint [PythonAPI/docs/world.yml:76-82]().

Each blueprint has `attributes` (like `color` or `number_of_wheels`) that can be modified before spawning [PythonAPI/docs/actor.yml:11-14]().

Sources: [PythonAPI/docs/world.yml:62-105](), [Docs/bp_library.md:1-78]()

---

# Page: Example Scripts

# Example Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/sensor/data/DVSEvent.h](LibCarla/source/carla/sensor/data/DVSEvent.h)
- [LibCarla/source/carla/sensor/s11n/DVSEventArraySerializer.cpp](LibCarla/source/carla/sensor/s11n/DVSEventArraySerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/DVSEventArraySerializer.h](LibCarla/source/carla/sensor/s11n/DVSEventArraySerializer.h)
- [PythonAPI/carla/agents/__init__.py](PythonAPI/carla/agents/__init__.py)
- [PythonAPI/carla/agents/navigation/__init__.py](PythonAPI/carla/agents/navigation/__init__.py)
- [PythonAPI/carla/agents/navigation/basic_agent.py](PythonAPI/carla/agents/navigation/basic_agent.py)
- [PythonAPI/carla/agents/navigation/behavior_agent.py](PythonAPI/carla/agents/navigation/behavior_agent.py)
- [PythonAPI/carla/agents/navigation/behavior_types.py](PythonAPI/carla/agents/navigation/behavior_types.py)
- [PythonAPI/carla/agents/navigation/constant_velocity_agent.py](PythonAPI/carla/agents/navigation/constant_velocity_agent.py)
- [PythonAPI/carla/agents/navigation/controller.py](PythonAPI/carla/agents/navigation/controller.py)
- [PythonAPI/carla/agents/navigation/global_route_planner.py](PythonAPI/carla/agents/navigation/global_route_planner.py)
- [PythonAPI/carla/agents/navigation/local_planner.py](PythonAPI/carla/agents/navigation/local_planner.py)
- [PythonAPI/carla/agents/tools/__init__.py](PythonAPI/carla/agents/tools/__init__.py)
- [PythonAPI/carla/agents/tools/misc.py](PythonAPI/carla/agents/tools/misc.py)
- [PythonAPI/examples/automatic_control.py](PythonAPI/examples/automatic_control.py)
- [PythonAPI/examples/draw_skeleton.py](PythonAPI/examples/draw_skeleton.py)
- [PythonAPI/examples/generate_traffic.py](PythonAPI/examples/generate_traffic.py)
- [PythonAPI/examples/interpolate_camera.py](PythonAPI/examples/interpolate_camera.py)
- [PythonAPI/examples/lane_explorer.py](PythonAPI/examples/lane_explorer.py)
- [PythonAPI/examples/manual_control.py](PythonAPI/examples/manual_control.py)
- [PythonAPI/examples/no_rendering_mode.py](PythonAPI/examples/no_rendering_mode.py)
- [PythonAPI/examples/recorder_replay.py](PythonAPI/examples/recorder_replay.py)
- [PythonAPI/examples/vehicle_doors_demo.py](PythonAPI/examples/vehicle_doors_demo.py)
- [PythonAPI/examples/vehicle_gallery.py](PythonAPI/examples/vehicle_gallery.py)
- [PythonAPI/examples/vehicle_lights_demo.py](PythonAPI/examples/vehicle_lights_demo.py)

</details>



This page provides an overview of the example scripts included with CARLA. These scripts demonstrate various features and capabilities of the simulator, providing practical implementations that developers can use as a starting point for their own projects.

## Overview of Example Scripts

CARLA comes with a collection of Python example scripts that showcase different aspects of the simulator's functionality. These scripts are located in the `PythonAPI/examples` directory and demonstrate how to interact with the CARLA Python API to control vehicles, spawn traffic, manipulate the environment, collect sensor data, and more.

```mermaid
graph TD
    subgraph "CARLA Example Scripts Categories"
        VehicleControl["Vehicle Control Scripts"]
        TrafficEnv["Traffic & Environment Scripts"]
        SensorData["Sensor & Data Scripts"]
        Visual["Visualization Scripts"]
        Specialized["Specialized Feature Scripts"]
    end
    
    VehicleControl --> |"manual_control.py"| MC["Manual Vehicle Control"]
    VehicleControl --> |"automatic_control.py"| AC["Autonomous Vehicle Control"]
    
    TrafficEnv --> |"generate_traffic.py"| GT["Traffic Generation"]
    
    SensorData --> |"draw_skeleton.py"| DS["Pedestrian Skeleton Visualization"]
    
    Visual --> |"no_rendering_mode.py"| NR["2D Map Visualization"]
    Visual --> |"lane_explorer.py"| LE["Lane Visualization"]
    Visual --> |"vehicle_gallery.py"| VG["Vehicle Catalog Visualization"]
    
    Specialized --> |"vehicle_doors_demo.py"| VD["Vehicle Doors Demo"]
    Specialized --> |"vehicle_lights_demo.py"| VL["Vehicle Lights Demo"]
    Specialized --> |"interpolate_camera.py"| IC["Camera Interpolation"]
    Specialized --> |"recorder_replay.py"| RR["Simulation Replay"]
```

Sources: [PythonAPI/examples/manual_control.py](), [PythonAPI/examples/automatic_control.py](), [PythonAPI/examples/generate_traffic.py](), [PythonAPI/examples/draw_skeleton.py](), [PythonAPI/examples/no_rendering_mode.py](), [PythonAPI/examples/lane_explorer.py](), [PythonAPI/examples/vehicle_gallery.py](), [PythonAPI/examples/vehicle_doors_demo.py](), [PythonAPI/examples/vehicle_lights_demo.py](), [PythonAPI/examples/interpolate_camera.py](), [PythonAPI/examples/recorder_replay.py]()

## Client-Server Connection Pattern

All example scripts follow a common pattern to establish connection with the CARLA server using the `carla.Client` class [PythonAPI/examples/manual_control.py:60-160]().

```mermaid
sequenceDiagram
    participant "PythonScript" as Script
    participant "carla.Client" as Client
    participant "CARLAServer" as Server
    
    Script->>Client: "Create client(host, port)"
    Client->>Server: "Connect"
    Client->>Client: "set_timeout(seconds)"
    Client->>Server: "get_world()"
    Server-->>Client: "carla.World object"
    Client-->>Script: "world"
    
    Script->>Client: "get_blueprint_library()"
    Client-->>Script: "blueprints"
    
    Script->>Script: "Setup simulation params"
    
    loop Simulation Loop
        Script->>Server: "tick() or wait_for_tick()"
        Server-->>Script: "world snapshot"
        Script->>Script: "Process data, update controls"
    end
```

Sources: [PythonAPI/examples/manual_control.py:60-160](), [PythonAPI/examples/automatic_control.py:42-46]()

## Vehicle Control Scripts

### Manual Control

The `manual_control.py` script allows users to control a vehicle using keyboard inputs. It implements a `World` class to manage the simulation state and a `KeyboardControl` class to handle `pygame` events [PythonAPI/examples/manual_control.py:202-307]().

```mermaid
classDiagram
    class World {
        +carla.World world
        +carla.Actor player
        +CameraManager camera_manager
        +CollisionSensor collision_sensor
        +restart()
        +next_weather()
        +tick()
    }
    
    class KeyboardControl {
        +parse_events(client, world, clock, sync_mode)
        +_parse_vehicle_keys(keys, milliseconds)
        +_parse_walker_keys(keys, milliseconds, world)
    }
    
    class HUD {
        +on_world_tick(timestamp)
        +tick(world, clock)
        +render(display)
    }
    
    KeyboardControl --> World : "Applies carla.VehicleControl"
    World --> HUD : "Updates telemetry"
    World --> "carla.Sensor" : "Listen for data"
```

Key features:
- **Vehicle control**: WASD for throttle/steer/brake, Q for reverse, Space for hand-brake [PythonAPI/examples/manual_control.py:16-20]().
- **Camera Management**: TAB to change position, N for next sensor [PythonAPI/examples/manual_control.py:31-32]().
- **Weather Control**: C/Shift+C to cycle weather presets [PythonAPI/examples/manual_control.py:35]().

Sources: [PythonAPI/examples/manual_control.py:1-118](), [PythonAPI/examples/manual_control.py:202-307]()

### Automatic Control

The `automatic_control.py` script demonstrates autonomous vehicle control using the CARLA Agent framework, specifically `BasicAgent`, `BehaviorAgent`, and `ConstantVelocityAgent` [PythonAPI/examples/automatic_control.py:47-49]().

```mermaid
graph TD
    subgraph "automatic_control.py logic"
        Agent["Agent Instance"]
        Planner["LocalPlanner"]
        PID["VehiclePIDController"]
    end
    
    Agent --> |"run_step()"| Control["carla.VehicleControl"]
    Agent --> Planner
    Planner --> PID
    
    subgraph "Navigation Agents"
        BA["BasicAgent: Roams and avoids"]
        BHA["BehaviorAgent: Cautious/Normal/Aggressive"]
        CVA["ConstantVelocityAgent"]
    end
    
    BA --- |"inherits"| BHA
```

Key features:
- **Agent Selection**: Choose between `Basic` or `Behavior` via CLI [PythonAPI/examples/automatic_control.py:47-49]().
- **Behavior Profiles**: Supports `cautious`, `normal`, and `aggressive` driving styles [PythonAPI/carla/agents/navigation/behavior_agent.py:55-63]().

Sources: [PythonAPI/examples/automatic_control.py](), [PythonAPI/carla/agents/navigation/behavior_agent.py:20-63]()

## Traffic and Environment Scripts

### Traffic Generation

The `generate_traffic.py` script uses the `TrafficManager` and `carla.command` batch system to efficiently spawn and control large numbers of actors [PythonAPI/examples/generate_traffic.py:115-171]().

```mermaid
graph TD
    subgraph "Traffic Generation Flow"
        TM["carla.TrafficManager"]
        Batch["carla.command.SpawnActor"]
        Client["carla.Client"]
    end
    
    Client --> |"get_trafficmanager()"| TM
    TM --> |"set_global_distance_to_leading_vehicle()"| TM_Config
    TM --> |"set_synchronous_mode()"| Sync
    
    Batch --> |"client.apply_batch_sync()"| Server["CARLA Server"]
    Server --> |"SetAutopilot"| Vehicles["NPC Vehicles"]
```

Sources: [PythonAPI/examples/generate_traffic.py:115-171](), [PythonAPI/examples/generate_traffic.py:164-166]()

## Visualization Scripts

### 2D Map Visualization (No Rendering Mode)

The `no_rendering_mode.py` script visualizes the road network and actor positions on a 2D `pygame` surface. This is useful when the 3D engine rendering is disabled (`no_rendering_mode = True`) [PythonAPI/examples/no_rendering_mode.py:137-142]().

Key classes:
- `MapImage`: Generates a top-down view of the OpenDRIVE map.
- `Util`: Provides helper methods for vector math and bounding boxes [PythonAPI/examples/no_rendering_mode.py:154-180]().

Sources: [PythonAPI/examples/no_rendering_mode.py]()

## Specialized Feature Scripts

### Vehicle Doors Demo

Demonstrates the `carla.Vehicle.open_door` and `carla.Vehicle.close_door` methods [PythonAPI/examples/vehicle_doors_demo.py:75-97]().

```mermaid
sequenceDiagram
    participant S as Script
    participant V as carla.Vehicle
    S->>V: open_door(carla.VehicleDoor.FR)
    S->>V: open_door(carla.VehicleDoor.RR)
    S->>V: open_door(carla.VehicleDoor.RL)
    S->>V: open_door(carla.VehicleDoor.FL)
    S->>V: open_door(carla.VehicleDoor.All)
```

Sources: [PythonAPI/examples/vehicle_doors_demo.py:70-97]()

### Pedestrian Skeleton Visualization

The `draw_skeleton.py` script visualizes the internal bone structure of pedestrians by projecting 3D bone locations into 2D camera coordinates [PythonAPI/examples/draw_skeleton.py:117-148]().

- **Projection**: Uses `build_projection_matrix` and `get_screen_points` to map bones to pixels [PythonAPI/examples/draw_skeleton.py:86-92]().
- **Sync Mode**: Uses `CarlaSyncMode` to align camera frames with bone data [PythonAPI/examples/draw_skeleton.py:35-83]().

Sources: [PythonAPI/examples/draw_skeleton.py]()

## Utility and Common Patterns

### Blueprint Filtering

Most scripts use a helper function `get_actor_blueprints` to filter the library by pattern and generation (e.g., filtering for "Generation 2" vehicles) [PythonAPI/examples/manual_control.py:172-194]().

### PID Control

The low-level control of vehicles in `automatic_control.py` is handled by `VehiclePIDController`, which combines `PIDLongitudinalController` and `PIDLateralController` [PythonAPI/carla/agents/navigation/controller.py:15-53]().

Sources: [PythonAPI/carla/agents/navigation/controller.py:15-53](), [PythonAPI/carla/agents/navigation/local_planner.py:31-133]()

---

# Page: Agent Framework

# Agent Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [PythonAPI/carla/agents/__init__.py](PythonAPI/carla/agents/__init__.py)
- [PythonAPI/carla/agents/navigation/__init__.py](PythonAPI/carla/agents/navigation/__init__.py)
- [PythonAPI/carla/agents/navigation/basic_agent.py](PythonAPI/carla/agents/navigation/basic_agent.py)
- [PythonAPI/carla/agents/navigation/behavior_agent.py](PythonAPI/carla/agents/navigation/behavior_agent.py)
- [PythonAPI/carla/agents/navigation/behavior_types.py](PythonAPI/carla/agents/navigation/behavior_types.py)
- [PythonAPI/carla/agents/navigation/constant_velocity_agent.py](PythonAPI/carla/agents/navigation/constant_velocity_agent.py)
- [PythonAPI/carla/agents/navigation/controller.py](PythonAPI/carla/agents/navigation/controller.py)
- [PythonAPI/carla/agents/navigation/global_route_planner.py](PythonAPI/carla/agents/navigation/global_route_planner.py)
- [PythonAPI/carla/agents/navigation/local_planner.py](PythonAPI/carla/agents/navigation/local_planner.py)
- [PythonAPI/carla/agents/tools/__init__.py](PythonAPI/carla/agents/tools/__init__.py)
- [PythonAPI/carla/agents/tools/misc.py](PythonAPI/carla/agents/tools/misc.py)
- [PythonAPI/examples/automatic_control.py](PythonAPI/examples/automatic_control.py)
- [PythonAPI/examples/generate_traffic.py](PythonAPI/examples/generate_traffic.py)
- [PythonAPI/examples/manual_control.py](PythonAPI/examples/manual_control.py)

</details>



The Agent Framework provides autonomous vehicle control capabilities for client-side scripting through reusable Python classes that implement path planning, decision-making, and vehicle control logic. This framework sits on top of the Python API and uses CARLA's map and waypoint systems to enable vehicles to navigate from origin to destination while respecting traffic rules and obstacles.

**Scope:** This page documents the agent classes available in `PythonAPI/carla/agents/navigation/`, their behaviors, path planning mechanisms, and integration with the vehicle control system.

---

## Architecture Overview

The Agent Framework implements autonomous driving behaviors by combining map-based path planning with reactive control logic. Agents query the world state each frame and produce `carla.VehicleControl` commands.

### System Component Mapping
The following diagram maps high-level functional concepts to the specific code entities implementing them within the `carla.agents` package.

```mermaid
graph TB
    subgraph "Decision Making (Natural Language Space)"
        PLAN["Route Planning"]
        REAC["Reactive Behavior"]
        CTRL["Low-level Control"]
    end

    subgraph "Code Entity Space (PythonAPI/carla/agents/)"
        BASIC["class BasicAgent<br/>navigation/basic_agent.py"]
        BEHAVIOR["class BehaviorAgent<br/>navigation/behavior_agent.py"]
        LOCAL["class LocalPlanner<br/>navigation/local_planner.py"]
        GLOBAL["class GlobalRoutePlanner<br/>navigation/global_route_planner.py"]
        PID["class VehiclePIDController<br/>navigation/controller.py"]
    end

    PLAN --> GLOBAL
    PLAN --> LOCAL
    REAC --> BASIC
    REAC --> BEHAVIOR
    CTRL --> PID
    
    BASIC -- "uses" --> LOCAL
    BEHAVIOR -- "inherits" --> BASIC
    LOCAL -- "uses" --> PID
    LOCAL -- "queries" --> GLOBAL
```
**Sources:** [PythonAPI/carla/agents/navigation/basic_agent.py:22-30](), [PythonAPI/carla/agents/navigation/behavior_agent.py:20-31](), [PythonAPI/carla/agents/navigation/local_planner.py:31-41]()

---

## Agent Execution Model

Agents operate in a **synchronous per-frame execution model**. The core logic is encapsulated in the `run_step()` method, which must be called every simulation tick.

### Data Flow: From Perception to Actuation
This diagram traces how environmental data (Traffic Lights, Vehicles) flows through the agent's internal planners to result in a `carla.VehicleControl` signal.

```mermaid
graph LR
    subgraph "Perception"
        TL["Traffic Lights<br/>_lights_list"]
        VEH["Nearby Vehicles<br/>_world.get_actors()"]
    end

    subgraph "Agent Logic (run_step)"
        S1["_affected_by_traffic_light()"]
        S2["_vehicle_obstacle_detected()"]
        S3["LocalPlanner.run_step()"]
    end

    subgraph "Actuation"
        VC["carla.VehicleControl"]
    end

    TL --> S1
    VEH --> S2
    S1 --> S3
    S2 --> S3
    S3 --> VC
```
**Sources:** [PythonAPI/carla/agents/navigation/basic_agent.py:102-103](), [PythonAPI/carla/agents/navigation/basic_agent.py:168-185](), [PythonAPI/carla/agents/navigation/basic_agent.py:301-320]()

---

## Agent Types

### BasicAgent
`BasicAgent` implements an agent that roams or follows a specific route while respecting traffic lights and avoiding other vehicles [PythonAPI/carla/agents/navigation/basic_agent.py:22-28](). It uses a `LocalPlanner` to follow waypoints and a `GlobalRoutePlanner` to calculate paths [PythonAPI/carla/agents/navigation/basic_agent.py:91-99]().

**Key Parameters:**
- `target_speed`: Desired speed in km/h (default 20) [PythonAPI/carla/agents/navigation/basic_agent.py:59]().
- `sampling_resolution`: Distance between waypoints (default 2.0m) [PythonAPI/carla/agents/navigation/basic_agent.py:60]().

### BehaviorAgent
`BehaviorAgent` inherits from `BasicAgent` and adds complex decision-making like lane changing, tailgating avoidance, and specific behavior profiles [PythonAPI/carla/agents/navigation/behavior_agent.py:20-31]().

| Profile | Class | Description |
|---|---|---|
| **Cautious** | `Cautious` | Max speed 40 km/h, high proximity thresholds [PythonAPI/carla/agents/navigation/behavior_types.py:7-15](). |
| **Normal** | `Normal` | Max speed 50 km/h, balanced thresholds [PythonAPI/carla/agents/navigation/behavior_types.py:18-26](). |
| **Aggressive** | `Aggressive` | Max speed 70 km/h, small safety buffers [PythonAPI/carla/agents/navigation/behavior_types.py:29-37](). |

### ConstantVelocityAgent
A specialized agent that forces the vehicle to maintain a fixed velocity vector using `enable_constant_velocity` [PythonAPI/carla/agents/navigation/constant_velocity_agent.py:16-22](). It includes a collision sensor that disables the constant velocity upon impact [PythonAPI/carla/agents/navigation/constant_velocity_agent.py:121-124]().

---

## Path Planning System

### GlobalRoutePlanner
This class builds a graph representation of the map topology using the `networkx` library [PythonAPI/carla/agents/navigation/global_route_planner.py:13-19](). It uses A* search to find the shortest path between waypoints [PythonAPI/carla/agents/navigation/global_route_planner.py:36-41]().

- **Topology Building**: Retrieves road segments from `carla.Map.get_topology()` and rounds coordinates to create a clean graph [PythonAPI/carla/agents/navigation/global_route_planner.py:84-122]().
- **Route Tracing**: Returns a list of `(carla.Waypoint, RoadOption)` pairs [PythonAPI/carla/agents/navigation/global_route_planner.py:41-82]().

### LocalPlanner
The `LocalPlanner` manages the immediate trajectory. It maintains a `_waypoints_queue` and uses a `VehiclePIDController` to generate control signals [PythonAPI/carla/agents/navigation/local_planner.py:31-41]().

**RoadOption Enum:**
Defines the maneuver required at a waypoint [PythonAPI/carla/agents/navigation/local_planner.py:17-29]():
- `LANEFOLLOW`, `STRAIGHT`, `LEFT`, `RIGHT`, `CHANGELANELEFT`, `CHANGELANERIGHT`.

---

## Control Logic: VehiclePIDController

The `VehiclePIDController` combines longitudinal and lateral control [PythonAPI/carla/navigation/controller.py:15-20]().

1.  **Longitudinal Control**: A PID controller that adjusts `throttle` and `brake` to reach a `target_speed` [PythonAPI/carla/navigation/controller.py:108-112]().
2.  **Lateral Control**: A PID controller that adjusts `steer` to minimize the displacement from the target waypoint's center line [PythonAPI/carla/navigation/controller.py:174-180]().

**Default PID Values (LocalPlanner):**
- **Lateral**: `K_P=1.95, K_I=0.05, K_D=0.2` [PythonAPI/carla/agents/navigation/local_planner.py:81]().
- **Longitudinal**: `K_P=1.5, K_I=0.05, K_D=0.2` [PythonAPI/carla/agents/navigation/local_planner.py:82]().

---

## Obstacle Detection Mechanisms

Agents use geometric checks to detect hazards.

### Vehicle Detection
The `_vehicle_obstacle_detected` method checks for vehicles within a `max_distance` and specific `up_angle_th` (angle interval) [PythonAPI/carla/agents/navigation/basic_agent.py:322-370](). It utilizes `is_within_distance` for spatial filtering [PythonAPI/carla/agents/tools/misc.py:66-103]().

### Traffic Light Detection
The `_affected_by_traffic_light` method identifies if the ego-vehicle is currently stopped by a red light. It checks the `state` of traffic lights and uses the `trigger_volume` to determine if the light affects the current lane [PythonAPI/carla/agents/navigation/basic_agent.py:372-409]().

**Sources:**
- `PythonAPI/carla/agents/navigation/basic_agent.py`
- `PythonAPI/carla/agents/navigation/behavior_agent.py`
- `PythonAPI/carla/agents/navigation/local_planner.py`
- `PythonAPI/carla/agents/navigation/global_route_planner.py`
- `PythonAPI/carla/agents/navigation/controller.py`
- `PythonAPI/carla/agents/tools/misc.py`

---

# Page: Sensors and Data

# Sensors and Data

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [LibCarla/source/carla/streaming/detail/Stream.h](LibCarla/source/carla/streaming/detail/Stream.h)
- [LibCarla/source/carla/streaming/detail/StreamStateBase.cpp](LibCarla/source/carla/streaming/detail/StreamStateBase.cpp)
- [LibCarla/source/carla/streaming/detail/StreamStateBase.h](LibCarla/source/carla/streaming/detail/StreamStateBase.h)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)

</details>



CARLA sensors are actors that retrieve simulation data at regular intervals or when triggered by events. Sensors inherit from `carla.Sensor` (a subclass of `carla.Actor`) and produce data objects derived from `carla.SensorData`. The sensor system uses an asynchronous streaming architecture to deliver high-bandwidth data (images, point clouds) without blocking simulation ticks.

## Sensor Architecture

Sensors are spawned as child actors attached to parent actors (typically vehicles) using `carla.World.spawn_actor()` with `attach_to` and `attachment_type` parameters. The attachment type determines position update behavior relative to the parent.

### Core Components

**Server-Side (Unreal Engine):**
- `ASensor` — Base C++ class for all sensor actors.
- `ASceneCaptureCamera` — Camera sensor base implementation.
- `ARayCastLidar` — Raycasting LIDAR implementation.
- `carla::sensor::s11n` — Serialization namespace containing sensor-specific serializers.
- `FWorldObserver` — Broadcasts serialized sensor data to clients.
- `carla::streaming::Server` — Manages TCP streaming connections [[LibCarla/source/carla/streaming/detail/Stream.h:1-50]]().

**Client-Side (LibCarla):**
- `carla::client::Sensor` — Client-side sensor handle.
- `carla::streaming::Client` — Asynchronous data receiver with worker threads [[PythonAPI/docs/client.yml:29-34]]().
- `carla.SensorData` — Base class for all sensor measurements [[PythonAPI/docs/sensor_data.yml:5-33]]().
- User-provided callback functions — Invoked with deserialized `SensorData` objects via `listen()`.

### Sensor Data Flow Architecture

The following diagram bridges the high-level data flow with the internal code entities responsible for serialization and transport.

```mermaid
graph TB
    subgraph UnrealEngine["Unreal Engine (Server Space)"]
        ASensor["ASensor (C++)"]
        ASceneCaptureCamera["ASceneCaptureCamera"]
        ARayCastLidar["ARayCastLidar"]
        
        ASensor --> ASceneCaptureCamera
        ASensor --> ARayCastLidar
    end
    
    subgraph ServerProcessing["Server-Side Data Pipeline"]
        RawData["Raw Sensor Data"]
        ImageSerializer["s11n::ImageSerializer"]
        LidarSerializer["s11n::LidarSerializer"]
        StreamingServer["carla::streaming::Server"]
        
        ASceneCaptureCamera --> RawData
        ARayCastLidar --> RawData
        RawData --> ImageSerializer
        RawData --> LidarSerializer
        ImageSerializer --> StreamingServer
        LidarSerializer --> StreamingServer
    end
    
    subgraph ClientSide["Client-Side (LibCarla / Python API)"]
        StreamingClient["carla::streaming::Client"]
        SensorData["carla.SensorData (Python)"]
        UserCallback["User listen() Callback"]
        
        StreamingServer -->|"TCP Port 2001"| StreamingClient
        StreamingClient --> SensorData
        SensorData --> UserCallback
    end
```
Sources: [[PythonAPI/docs/sensor.yml:5-47]](), [[PythonAPI/docs/sensor_data.yml:5-17]](), [[Docs/ref_sensors.md:1-17]]()

### Sensor and Data Class Hierarchy

This diagram maps the Python API classes to their respective roles in the measurement system.

```mermaid
classDiagram
    class carla_Actor["carla.Actor"] {
        +int id
        +str type_id
        +dict attributes
    }
    class carla_Sensor["carla.Sensor"] {
        +listen(callback)
        +stop()
    }
    class carla_SensorData["carla.SensorData"] {
        +int frame
        +float timestamp
        +carla.Transform transform
    }
    class carla_Image["carla.Image"] {
        +int width
        +int height
        +bytes raw_data
        +save_to_disk(path)
    }

    carla_Actor <|-- carla_Sensor
    carla_SensorData <|-- carla_Image
    carla_SensorData <|-- carla_LidarMeasurement["carla.LidarMeasurement"]
    carla_SensorData <|-- carla_GnssMeasurement["carla.GnssMeasurement"]
    carla_SensorData <|-- carla_CollisionEvent["carla.CollisionEvent"]
```
Sources: [[PythonAPI/docs/actor.yml:5-50]](), [[PythonAPI/docs/sensor_data.yml:5-109]](), [[Docs/ref_sensors.md:22-41]]()

## Sensor Operation Modes

Sensors are categorized by how they generate data. For deep technical details on the underlying framework, see [Sensor Framework](#5.1).

### Tick-Based Sensors
These sensors capture data every simulation frame or at a fixed interval defined by the `sensor_tick` attribute [[Docs/ref_sensors.md:80]]().
- **Cameras**: RGB, Depth, Semantic/Instance Segmentation [[Docs/ref_sensors.md:45-112]]().
- **Scanning**: LIDAR (Raycast and Semantic), Radar [[Docs/ref_sensors.md:10-12]]().
- **Navigation**: GNSS, IMU [[Docs/ref_sensors.md:113-132]]().

### Event-Based Sensors
These sensors trigger only when a specific physical event occurs in the Unreal Engine world.
- **Collision Detector**: Fires `carla.CollisionEvent` on impact [[Docs/ref_sensors.md:22-41]]().
- **Lane Invasion**: Fires `carla.LaneInvasionEvent` when crossing road markings [[PythonAPI/docs/sensor_data.yml:13]]().
- **Obstacle Detector**: Fires `carla.ObstacleDetectionEvent` when objects enter a detection frustum [[PythonAPI/docs/sensor_data.yml:15]]().

## Data Types and Measurements

CARLA provides a wide array of measurement types. For a full catalog of attributes and configurations, see [Sensor Types](#5.2).

| Measurement Class | Primary Data | Source Sensor |
|-------------------|--------------|---------------|
| `carla.Image` | 32-bit BGRA pixels [[PythonAPI/docs/sensor_data.yml:108]]() | RGB, Depth, Semantic Cameras |
| `carla.LidarMeasurement` | Point Cloud (XYZI) | `sensor.lidar.ray_cast` |
| `carla.GnssMeasurement` | Lat/Lon/Alt [[Docs/ref_sensors.md:113]]() | `sensor.other.gnss` |
| `carla.IMUMeasurement` | Accel/Gyro/Compass | `sensor.other.imu` |
| `carla.CollisionEvent` | Normal Impulse [[Docs/ref_sensors.md:40]]() | `sensor.other.collision` |

## Data Serialization and Streaming

To maintain high performance, sensor data is serialized server-side using specialized serializers (e.g., `ImageSerializer`, `LidarSerializer`) and streamed via a dedicated TCP port (default 2001).

- **Serialization**: Converts Unreal Engine raw buffers into optimized formats like MsgPack or raw binary streams [[LibCarla/source/carla/streaming/detail/Stream.h:1-40]]().
- **Color Conversion**: The `carla.ColorConverter` class allows post-processing of raw image data into human-readable or machine-learning-ready formats like `LogarithmicDepth` or `CityScapesPalette` [[PythonAPI/docs/sensor_data.yml:35-53]]().

For implementation details on serializers and streaming protocols, see [Data Serialization and Streaming](#5.3).

## Coordinate System

All sensors use the Unreal Engine coordinate system:
- **X**: Forward
- **Y**: Right
- **Z**: Up
Coordinates are typically returned in local space relative to the sensor's parent [[Docs/ref_sensors.md:18-20]]().

Sources: [[Docs/ref_sensors.md:1-20]](), [[PythonAPI/docs/sensor_data.yml:1-34]](), [[LibCarla/source/carla/streaming/detail/Stream.h:1-50]]()

---

# Page: Sensor Framework

# Sensor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/client/TrafficLight.cpp](LibCarla/source/carla/client/TrafficLight.cpp)
- [LibCarla/source/carla/client/TrafficLight.h](LibCarla/source/carla/client/TrafficLight.h)
- [LibCarla/source/carla/client/detail/Episode.cpp](LibCarla/source/carla/client/detail/Episode.cpp)
- [LibCarla/source/carla/client/detail/Episode.h](LibCarla/source/carla/client/detail/Episode.h)
- [LibCarla/source/carla/client/detail/EpisodeState.cpp](LibCarla/source/carla/client/detail/EpisodeState.cpp)
- [LibCarla/source/carla/client/detail/EpisodeState.h](LibCarla/source/carla/client/detail/EpisodeState.h)
- [LibCarla/source/carla/sensor/data/ActorDynamicState.h](LibCarla/source/carla/sensor/data/ActorDynamicState.h)
- [LibCarla/source/carla/sensor/data/RawEpisodeState.h](LibCarla/source/carla/sensor/data/RawEpisodeState.h)
- [LibCarla/source/carla/sensor/s11n/EpisodeStateSerializer.h](LibCarla/source/carla/sensor/s11n/EpisodeStateSerializer.h)
- [LibCarla/source/carla/streaming/detail/Stream.h](LibCarla/source/carla/streaming/detail/Stream.h)
- [LibCarla/source/carla/streaming/detail/StreamStateBase.cpp](LibCarla/source/carla/streaming/detail/StreamStateBase.cpp)
- [LibCarla/source/carla/streaming/detail/StreamStateBase.h](LibCarla/source/carla/streaming/detail/StreamStateBase.h)

</details>



## Purpose and Scope

This document describes CARLA's sensor framework architecture, including sensor lifecycle management, attachment mechanisms, data streaming protocols, and synchronization patterns. For information about specific sensor types and their configuration, see [5.2 Sensor Types](). For details on data serialization formats and protocols, see [5.3 Data Serialization and Streaming]().

The sensor framework provides the infrastructure for all sensor actors in CARLA, enabling virtual sensors to capture simulation data and stream it to client applications for perception, learning, and evaluation tasks.

---

## Sensor Architecture Overview

CARLA sensors are specialized actors that capture simulation data and transmit it to clients through a dedicated streaming channel. Unlike regular actors that communicate state through world snapshots (which are technically a special "Episode State" sensor), high-bandwidth sensors use an asynchronous streaming protocol.

### Core Architecture

```mermaid
graph TB
    subgraph "Client Process [carla::client]"
        PythonAPI["Python API<br/>carla.Sensor"]
        Callback["User Callback<br/>lambda data: process(data)"]
        Deserializer["sensor::Deserializer"]
        StreamingClient["streaming::detail::Client"]
        Episode["detail::Episode"]
    end
    
    subgraph "Network Layer"
        StreamingChannel["Streaming Channel<br/>Binary Data [TCP/UDP]"]
        RPCChannel["RPC Channel<br/>Commands [gRPC/MsgPack]"]
    end
    
    subgraph "Server Process [UE5]"
        SensorActor["Sensor Actor<br/>ASensor subclass"]
        StreamToken["streaming::Token<br/>Unique Stream ID"]
        Capture["Capture Method<br/>ReadData/ProcessImage"]
        StreamingServer["streaming::detail::Stream"]
    end
    
    PythonAPI -->|"sensor.listen(callback)"| RPCChannel
    RPCChannel -->|"Subscribe + Token"| StreamToken
    StreamToken -->|"Register Stream"| StreamingServer
    
    Capture -->|"Buffer"| StreamingServer
    StreamingServer -->|"Write()"| StreamingChannel
    StreamingChannel -->|"Raw Buffer"| StreamingClient
    StreamingClient -->|"Buffer"| Deserializer
    Deserializer -->|"SensorData Object"| Callback
    
    StreamingChannel -.->|"EpisodeState Stream"| Episode
```

**Sources:** [LibCarla/source/carla/client/detail/Episode.cpp:56-62](), [LibCarla/source/carla/streaming/detail/Stream.h:35-55]()

### Key Components

| Component | Location | Purpose |
|-----------|----------|---------|
| `carla.Sensor` | Python API | Client-side sensor proxy object |
| `Episode` | [LibCarla/source/carla/client/detail/Episode.h:34-137]() | Manages the primary state stream (EpisodeState) and user callbacks |
| `EpisodeState` | [LibCarla/source/carla/client/detail/EpisodeState.h:27-116]() | Represents the state of all actors at a given frame |
| `streaming::Token` | [LibCarla/source/carla/streaming/Token.h]() | Unique identifier for sensor data streams |
| `streaming::detail::Stream` | [LibCarla/source/carla/streaming/detail/Stream.h:22-81]() | Server-side interface to push data to clients |
| `RawEpisodeState` | [LibCarla/source/carla/sensor/data/RawEpisodeState.h:19-69]() | Raw container for actor dynamic states before processing |
| `ActorDynamicState` | [LibCarla/source/carla/sensor/data/ActorDynamicState.h:124-143]() | Packed struct containing transform, velocity, and type-specific data |

**Sources:** [LibCarla/source/carla/client/detail/Episode.h:34-137](), [LibCarla/source/carla/sensor/data/ActorDynamicState.h:124-143]()

---

## Sensor Lifecycle and Episode Management

Sensors in CARLA are tied to the lifecycle of an "Episode". When a new map is loaded or the world is reset, a new `Episode` instance is created on the client.

### Episode Data Flow

The `Episode` class acts as the central coordinator for the "World Snapshot" sensor, which is the most critical sensor in the framework. It provides the ground truth state of all actors.

```mermaid
sequenceDiagram
    participant Srv as Server (UE5)
    participant Ep as carla::client::detail::Episode
    participant SD as carla::sensor::Deserializer
    participant ES as carla::client::detail::EpisodeState
    
    Srv->>Ep: Binary Buffer (EpisodeState Stream)
    Ep->>SD: Deserialize(buffer)
    SD-->>Ep: RawEpisodeState Object
    Ep->>ES: Construct EpisodeState(RawEpisodeState)
    Note over ES: Unpacks ActorDynamicState into ActorSnapshots
    Ep->>Ep: Update _state (AtomicSharedPtr)
    Ep->>Ep: Call _on_tick_callbacks
```

**Key Implementation:**
- `Episode::Listen()`: [LibCarla/source/carla/client/detail/Episode.cpp:56-113]()
- `EpisodeState` construction: [LibCarla/source/carla/client/detail/EpisodeState.cpp:13-37]()
- Deserialization: [LibCarla/source/carla/client/detail/Episode.cpp:62]()

**Sources:** [LibCarla/source/carla/client/detail/Episode.cpp:56-113](), [LibCarla/source/carla/client/detail/EpisodeState.cpp:13-37]()

---

## Synchronization and Timing

The framework ensures that sensor data can be correlated with the simulation state using `frame` numbers and `timestamps`.

### EpisodeState Synchronization

The `EpisodeState` provides a consistent view of the world at a specific simulation frame. This state is used by other actors (like `TrafficLight`) to provide "last tick" data without an RPC round-trip.

| Function | Source | Purpose |
|----------|--------|---------|
| `GetFrame()` | [LibCarla/source/carla/client/detail/EpisodeState.h:43-45]() | Returns the simulation frame number |
| `GetTimestamp()` | [LibCarla/source/carla/client/detail/EpisodeState.h:47-49]() | Returns `Timestamp` (delta, game time, platform time) |
| `HasMapChanged()` | [LibCarla/source/carla/client/detail/EpisodeState.h:55-57]() | Checks `SimulationState` flags for map transitions |
| `IsLightUpdatePending()` | [LibCarla/source/carla/client/detail/EpisodeState.h:59-61]() | Checks if traffic light states need refreshing |

**Sources:** [LibCarla/source/carla/client/detail/EpisodeState.h:43-61]()

### Example: Traffic Light State Synchronization

Traffic lights leverage the `EpisodeState` to provide efficient state access. Instead of querying the server, they look up their own state in the most recent `ActorSnapshot` stored in the `Episode`.

```cpp
// From carla/client/TrafficLight.cpp
rpc::TrafficLightState TrafficLight::GetState() const {
  return GetEpisode().Lock()->GetActorSnapshot(*this).state.traffic_light_data.state;
}
```

**Key Structs for Synchronization:**
- `ActorDynamicState`: [LibCarla/source/carla/sensor/data/ActorDynamicState.h:124-143]()
- `TrafficLightData`: [LibCarla/source/carla/sensor/data/ActorDynamicState.h:97-108]()
- `VehicleData`: [LibCarla/source/carla/sensor/data/ActorDynamicState.h:59-68]()

**Sources:** [LibCarla/source/carla/client/TrafficLight.cpp:21-23](), [LibCarla/source/carla/sensor/data/ActorDynamicState.h:124-143]()

---

## Data Streaming Implementation

The streaming layer is designed for high-performance binary transmission.

### Server-Side Streaming (`streaming::detail::Stream`)

The server uses a `BufferPool` to manage memory and avoid frequent allocations when sending large sensor payloads (like LIDAR clouds or high-res images).

1. **Buffer Acquisition**: `MakeBuffer()` pops a buffer from the `BufferPool` [LibCarla/source/carla/streaming/detail/Stream.h:45-48]().
2. **Data Writing**: Data is written into the buffer.
3. **Transmission**: `Write()` flushes the buffer down the stream to all subscribed sessions [LibCarla/source/carla/streaming/detail/Stream.h:51-54]().

**Sources:** [LibCarla/source/carla/streaming/detail/Stream.h:45-54](), [LibCarla/source/carla/streaming/detail/StreamStateBase.cpp:21-24]()

### Client-Side Subscription

Clients subscribe to streams using a `streaming::Token`. For the core simulation state, the `Episode` object manages this subscription:

```cpp
// From carla/client/detail/Episode.cpp
_client.SubscribeToStream(_token, [weak](auto buffer) {
  // Deserialization and state update logic
});
```

**Sources:** [LibCarla/source/carla/client/detail/Episode.cpp:58-112]()

---

## Actor Dynamic State

The `ActorDynamicState` is a packed structure (119 bytes) used to efficiently stream the physics and logic state of every actor in the simulation every frame.

```mermaid
classDiagram
    class ActorDynamicState {
        +ActorId id
        +ActorState actor_state
        +Transform transform
        +Vector3D velocity
        +Vector3D angular_velocity
        +Vector3D acceleration
        +TypeDependentState state
    }
    class TypeDependentState {
        <<union>>
        +TrafficLightData traffic_light_data
        +TrafficSignData traffic_sign_data
        +VehicleData vehicle_data
        +PackedWalkerControl walker_control
    }
    ActorDynamicState --* TypeDependentState
```

**Type-Specific Data:**
- **Vehicles**: Includes `VehicleControl`, speed limit, and `TrafficLightState` [LibCarla/source/carla/sensor/data/ActorDynamicState.h:59-68]().
- **Traffic Lights**: Includes `elapsed_time`, `green_time`, `yellow_time`, `red_time`, and `pole_index` [LibCarla/source/carla/sensor/data/ActorDynamicState.h:97-108]().
- **Walkers**: Includes `direction`, `speed`, and `jump` status [LibCarla/source/carla/sensor/data/ActorDynamicState.h:72-91]().

**Sources:** [LibCarla/source/carla/sensor/data/ActorDynamicState.h:124-152]()

---

## Summary of Framework Capabilities

| Feature | Implementation | Description |
|---------|----------------|-------------|
| **Asynchronous Streaming** | `streaming::detail::Stream` | Optimized binary data flow via TCP/UDP |
| **State Snapshotting** | `EpisodeState` | Deterministic view of all actors at a specific frame |
| **Buffer Management** | `BufferPool` | Reuses memory to minimize allocation overhead for high-bandwidth sensors |
| **Atomic State Updates** | `AtomicSharedPtr` | Ensures thread-safe access to the latest simulation state on the client |
| **Event Callbacks** | `CallbackList` | Supports multiple listeners for ticks, map changes, and light updates |

**Sources:** [LibCarla/source/carla/client/detail/Episode.h:114-126](), [LibCarla/source/carla/streaming/detail/StreamStateBase.h:45-47]()

---

# Page: Sensor Types

# Sensor Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/image/CityScapesPalette.h](LibCarla/source/carla/image/CityScapesPalette.h)
- [LibCarla/source/carla/rpc/ObjectLabel.h](LibCarla/source/carla/rpc/ObjectLabel.h)
- [LibCarla/source/carla/sensor/data/LidarData.h](LibCarla/source/carla/sensor/data/LidarData.h)
- [LibCarla/source/carla/sensor/data/ObstacleDetectionEvent.h](LibCarla/source/carla/sensor/data/ObstacleDetectionEvent.h)
- [LibCarla/source/carla/sensor/data/SemanticLidarData.h](LibCarla/source/carla/sensor/data/SemanticLidarData.h)
- [LibCarla/source/carla/sensor/data/SemanticLidarMeasurement.h](LibCarla/source/carla/sensor/data/SemanticLidarMeasurement.h)
- [LibCarla/source/carla/sensor/s11n/CollisionEventSerializer.cpp](LibCarla/source/carla/sensor/s11n/CollisionEventSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/CollisionEventSerializer.h](LibCarla/source/carla/sensor/s11n/CollisionEventSerializer.h)
- [LibCarla/source/carla/sensor/s11n/EpisodeStateSerializer.cpp](LibCarla/source/carla/sensor/s11n/EpisodeStateSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/GnssSerializer.cpp](LibCarla/source/carla/sensor/s11n/GnssSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/IMUSerializer.h](LibCarla/source/carla/sensor/s11n/IMUSerializer.h)
- [LibCarla/source/carla/sensor/s11n/ImageSerializer.cpp](LibCarla/source/carla/sensor/s11n/ImageSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/ObstacleDetectionEventSerializer.cpp](LibCarla/source/carla/sensor/s11n/ObstacleDetectionEventSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/ObstacleDetectionEventSerializer.h](LibCarla/source/carla/sensor/s11n/ObstacleDetectionEventSerializer.h)
- [LibCarla/source/carla/sensor/s11n/RadarSerializer.cpp](LibCarla/source/carla/sensor/s11n/RadarSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/SemanticLidarSerializer.cpp](LibCarla/source/carla/sensor/s11n/SemanticLidarSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/SemanticLidarSerializer.h](LibCarla/source/carla/sensor/s11n/SemanticLidarSerializer.h)
- [PythonAPI/carla/src/World.cpp](PythonAPI/carla/src/World.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Content/PostProcessingMaterials/GTMaterial.uasset](Unreal/CarlaUnreal/Plugins/Carla/Content/PostProcessingMaterials/GTMaterial.uasset)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Actor/ActorBlueprintFunctionLibrary.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Actor/ActorBlueprintFunctionLibrary.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/BlueprintLibary/PostProcessJsonUtils.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/BlueprintLibary/PostProcessJsonUtils.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/BlueprintLibary/PostProcessJsonUtils.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/BlueprintLibary/PostProcessJsonUtils.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/CarlaGameModeBase.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/CarlaGameModeBase.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/Tagger.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/Tagger.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/Tagger.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/Tagger.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaReplayerHelper.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaReplayerHelper.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/DVSCamera.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/DVSCamera.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/DepthCamera.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/DepthCamera.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/InstanceSegmentationCamera.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/InstanceSegmentationCamera.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/InstanceSegmentationCamera.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/InstanceSegmentationCamera.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/NormalsCamera.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/NormalsCamera.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/OpticalFlowCamera.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/OpticalFlowCamera.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureCamera.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureCamera.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SemanticSegmentationCamera.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SemanticSegmentationCamera.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/Sensor.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/Sensor.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ShaderBasedSensor.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ShaderBasedSensor.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vegetation/VegetationManager.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vegetation/VegetationManager.cpp)

</details>



This page documents all sensor types available in CARLA, their blueprint identifiers, output data formats, and configurable attributes. Sensors are specialized actors that retrieve data from the simulation environment. For information about the sensor framework architecture and lifecycle (spawning, listening, data retrieval), see [Sensor Framework](#5.1). For details on data serialization formats and streaming protocols, see [Data Serialization and Streaming](#5.3).

---

## Sensor Categories

CARLA sensors are organized into three functional categories based on their data collection patterns and purposes:

| Category | Description | Update Pattern | Example Sensors |
|----------|-------------|----------------|-----------------|
| **Cameras** | Image-based sensors that render visual data using `USceneCaptureComponent2D` | Every tick (or `sensor_tick` interval) | RGB, Depth, Semantic Segmentation |
| **Detectors** | Event-driven sensors that trigger on specific occurrences | On event registration | Collision, Lane Invasion, Obstacle |
| **Other** | Physics and positioning sensors | Every tick (or `sensor_tick` interval) | GNSS, IMU, Lidar, Radar |

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.h:121-123](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Actor/ActorBlueprintFunctionLibrary.cpp:201-215]()

---

## Sensor Taxonomy

```mermaid
graph TB
    Sensor["ASensor<br/>(Base C++ Class)"]
    
    subgraph Cameras["Camera Sensors (ASceneCaptureSensor)"]
        RGB["sensor.camera.rgb<br/>→ carla.Image"]
        Depth["sensor.camera.depth<br/>→ carla.Image"]
        Semantic["sensor.camera.semantic_segmentation<br/>→ carla.Image"]
        Instance["sensor.camera.instance_segmentation<br/>→ carla.Image"]
        DVS["sensor.camera.dvs<br/>→ carla.DVSEventArray"]
        OpticalFlow["sensor.camera.optical_flow<br/>→ carla.OpticalFlowImage"]
    end
    
    subgraph Detectors["Event Detectors"]
        Collision["sensor.other.collision<br/>→ carla.CollisionEvent"]
        LaneInvasion["sensor.other.lane_invasion<br/>→ carla.LaneInvasionEvent"]
        Obstacle["sensor.other.obstacle<br/>→ carla.ObstacleDetectionEvent"]
    end
    
    subgraph Other["Physics & Positioning"]
        GNSS["sensor.other.gnss<br/>→ carla.GnssMeasurement"]
        IMU["sensor.other.imu<br/>→ carla.IMUMeasurement"]
        Lidar["sensor.lidar.ray_cast<br/>→ carla.LidarMeasurement"]
        SemanticLidar["sensor.lidar.ray_cast_semantic<br/>→ carla.SemanticLidarMeasurement"]
        Radar["sensor.other.radar<br/>→ carla.RadarMeasurement"]
    end
    
    Sensor --> Cameras
    Sensor --> Detectors
    Sensor --> Other
```

**Diagram: Complete sensor type hierarchy showing blueprint IDs and output data classes**

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/Sensor.h:20-50](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.h:121-125](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Actor/ActorBlueprintFunctionLibrary.cpp:550-650]()

---

## Camera Sensors

Camera sensors render visual information from the simulation. Most cameras inherit from `ASceneCaptureSensor` [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.h:122](), which utilizes a `USceneCaptureComponent2D_CARLA` [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.cpp:62-64]() to capture the scene.

### RGB Camera

**Blueprint ID:** `sensor.camera.rgb`  
**Output:** `carla.Image` (BGRA 32-bit per pixel)  
**Update:** Every tick or at `sensor_tick` interval

Captures standard color imagery. The primary sensor for visual perception tasks. It supports extensive post-processing settings including bloom, exposure, and motion blur [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.cpp:108-210]().

### Depth Camera

**Blueprint ID:** `sensor.camera.depth`  
**Output:** `carla.Image` (RGB-encoded depth values)

Encodes distance from camera to scene elements. It applies a specific post-processing material (`DepthEffectMaterial`) to convert the scene buffer into depth values [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/DepthCamera.cpp:19-27](). 

### Semantic Segmentation Camera

**Blueprint ID:** `sensor.camera.semantic_segmentation`  
**Output:** `carla.Image` (with semantic tags per pixel)

Labels each pixel with a category (e.g., Roads, Vehicles) based on the `CityObjectLabel` enum [LibCarla/source/carla/rpc/ObjectLabel.h:16-51](). It uses `GTMaterial.GTMaterial` for rendering [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SemanticSegmentationCamera.cpp:20-24]().

**Available Labels (Partial List):**
- `Roads = 1u`
- `Buildings = 3u`
- `Pedestrians = 12u`
- `Car = 14u`

Sources: [LibCarla/source/carla/rpc/ObjectLabel.h:16-51](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/Tagger.cpp:28-61]()

### Instance Segmentation Camera

**Blueprint ID:** `sensor.camera.instance_segmentation`  
**Output:** `carla.Image` (with instance IDs per pixel)

Provides unique identifiers for individual actor instances. It utilizes `M_InstanceSegmentationSensorMaterial` [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/InstanceSegmentationCamera.cpp:20-25](). The instance ID and label are encoded into the stencil/custom primitive data [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Game/Tagger.cpp:63-81]().

---

## Event Detector Sensors

### Collision Detector

**Blueprint ID:** `sensor.other.collision`  
**Output:** `carla.CollisionEvent`

Registers collisions using Unreal's physics engine. It reports the impulse and the actors involved.

### Obstacle Detector

**Blueprint ID:** `sensor.other.obstacle`  
**Output:** `carla.ObstacleDetectionEvent`

Projects a capsule shape to detect obstacles ahead. The event data includes the distance and the detected actor [LibCarla/source/carla/sensor/data/ObstacleDetectionEvent.h:20-62]().

Sources: [LibCarla/source/carla/sensor/data/ObstacleDetectionEvent.h:20-62](), [LibCarla/source/carla/sensor/s11n/ObstacleDetectionEventSerializer.h:1-20]()

---

## Physics and Positioning Sensors

### GNSS Sensor

**Blueprint ID:** `sensor.other.gnss`  
**Output:** `carla.GnssMeasurement`

Reports geographic coordinates. Data is serialized via `GnssSerializer` [LibCarla/source/carla/sensor/s11n/GnssSerializer.cpp:1-22]().

### IMU Sensor

**Blueprint ID:** `sensor.other.imu`  
**Output:** `carla.IMUMeasurement`

Provides accelerometer, gyroscope, and compass data. Uses `IMUSerializer` for transmission [LibCarla/source/carla/sensor/s11n/IMUSerializer.h:1-61]().

### LIDAR Sensor

**Blueprint ID:** `sensor.lidar.ray_cast`  
**Output:** `carla.LidarMeasurement`

Simulates a rotating LIDAR using ray-casting. It produces a point cloud with intensity values [LibCarla/source/carla/sensor/data/LidarData.h:1-50]().

---

## Sensor Implementation Architecture

```mermaid
graph TB
    subgraph UnrealEngine["Unreal Engine Space"]
        ASensor["ASensor Class<br/>(Sensor.h)"]
        SceneCapture["ASceneCaptureSensor<br/>(SceneCaptureSensor.h)"]
        CaptureComp["USceneCaptureComponent2D_CARLA"]
        Tagger["ATagger<br/>(Tagger.cpp)"]
    end
    
    subgraph DataFlow["Data Flow Entities"]
        PixelReader["FPixelReader<br/>(PixelReader.h)"]
        Stream["FDataStream<br/>(DataStream.h)"]
        Serializer["Serializer Classes<br/>(e.g., ImageSerializer.cpp)"]
    end
    
    subgraph ClientSpace["Client Space (LibCarla)"]
        SensorData["carla::sensor::SensorData"]
        Image["carla::sensor::data::Image"]
    end
    
    ASensor --> SceneCapture
    SceneCapture --> CaptureComp
    CaptureComp -- "Render Texture" --> PixelReader
    PixelReader -- "Raw Bytes" --> Serializer
    Serializer -- "Encoded Data" --> Stream
    Stream -- "Network" --> SensorData
    SensorData --> Image
    Tagger -- "Stencil/Tags" --> CaptureComp
```

**Diagram: Mapping of Unreal Engine C++ classes to data flow and serialization entities**

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/Sensor.h:20-50](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/SceneCaptureSensor.h:121-130](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/PixelReader.h:1-20](), [LibCarla/source/carla/sensor/s11n/ImageSerializer.cpp:1-30]()

---

## Semantic Tagging and Palettes

CARLA uses a standardized palette for semantic segmentation visualization, primarily following the CityScapes format [LibCarla/source/carla/image/CityScapesPalette.h:20-53]().

| Label | ID | RGB Color (CityScapes) |
|-------|----|------------------------|
| Unlabeled | 0 | (0, 0, 0) |
| Road | 1 | (128, 64, 128) |
| Sidewalk | 2 | (244, 35, 232) |
| Building | 3 | (70, 70, 70) |
| Car | 14 | (0, 0, 142) |

Sources: [LibCarla/source/carla/image/CityScapesPalette.h:20-53](), [LibCarla/source/carla/rpc/ObjectLabel.h:16-51]()

---

# Page: Data Serialization and Streaming

# Data Serialization and Streaming

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LibCarla/source/carla/Buffer.cpp](LibCarla/source/carla/Buffer.cpp)
- [LibCarla/source/carla/ListView.h](LibCarla/source/carla/ListView.h)
- [LibCarla/source/carla/image/BoostGil.h](LibCarla/source/carla/image/BoostGil.h)
- [LibCarla/source/carla/image/ColorConverter.h](LibCarla/source/carla/image/ColorConverter.h)
- [LibCarla/source/carla/image/ImageConverter.h](LibCarla/source/carla/image/ImageConverter.h)
- [LibCarla/source/carla/image/ImageIO.h](LibCarla/source/carla/image/ImageIO.h)
- [LibCarla/source/carla/image/ImageIOConfig.h](LibCarla/source/carla/image/ImageIOConfig.h)
- [LibCarla/source/carla/image/ImageView.h](LibCarla/source/carla/image/ImageView.h)
- [LibCarla/source/carla/pointcloud/PointCloudIO.h](LibCarla/source/carla/pointcloud/PointCloudIO.h)
- [LibCarla/source/carla/rpc/Server.h](LibCarla/source/carla/rpc/Server.h)
- [LibCarla/source/carla/sensor/SensorRegistry.h](LibCarla/source/carla/sensor/SensorRegistry.h)
- [LibCarla/source/carla/sensor/data/Array.h](LibCarla/source/carla/sensor/data/Array.h)
- [LibCarla/source/carla/sensor/data/Color.h](LibCarla/source/carla/sensor/data/Color.h)
- [LibCarla/source/carla/sensor/data/DVSEventArray.h](LibCarla/source/carla/sensor/data/DVSEventArray.h)
- [LibCarla/source/carla/sensor/data/Image.h](LibCarla/source/carla/sensor/data/Image.h)
- [LibCarla/source/carla/sensor/data/ImageTmpl.h](LibCarla/source/carla/sensor/data/ImageTmpl.h)
- [LibCarla/source/carla/sensor/data/LidarMeasurement.h](LibCarla/source/carla/sensor/data/LidarMeasurement.h)
- [LibCarla/source/carla/sensor/data/RadarMeasurement.h](LibCarla/source/carla/sensor/data/RadarMeasurement.h)
- [LibCarla/source/carla/sensor/s11n/LidarSerializer.cpp](LibCarla/source/carla/sensor/s11n/LidarSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/LidarSerializer.h](LibCarla/source/carla/sensor/s11n/LidarSerializer.h)
- [LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.cpp](LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.cpp)
- [LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.h](LibCarla/source/carla/sensor/s11n/OpticalFlowImageSerializer.h)
- [LibCarla/source/carla/sensor/s11n/RadarSerializer.h](LibCarla/source/carla/sensor/s11n/RadarSerializer.h)
- [LibCarla/source/carla/streaming/Client.h](LibCarla/source/carla/streaming/Client.h)
- [LibCarla/source/carla/streaming/Server.h](LibCarla/source/carla/streaming/Server.h)
- [LibCarla/source/carla/streaming/Stream.h](LibCarla/source/carla/streaming/Stream.h)
- [LibCarla/source/carla/streaming/detail/Dispatcher.cpp](LibCarla/source/carla/streaming/detail/Dispatcher.cpp)
- [LibCarla/source/carla/streaming/detail/Dispatcher.h](LibCarla/source/carla/streaming/detail/Dispatcher.h)
- [LibCarla/source/carla/streaming/detail/MultiStreamState.h](LibCarla/source/carla/streaming/detail/MultiStreamState.h)
- [LibCarla/source/carla/streaming/detail/Token.cpp](LibCarla/source/carla/streaming/detail/Token.cpp)
- [LibCarla/source/carla/streaming/detail/Token.h](LibCarla/source/carla/streaming/detail/Token.h)
- [LibCarla/source/carla/streaming/detail/Types.h](LibCarla/source/carla/streaming/detail/Types.h)
- [LibCarla/source/carla/streaming/detail/tcp/Client.cpp](LibCarla/source/carla/streaming/detail/tcp/Client.cpp)
- [LibCarla/source/carla/streaming/detail/tcp/Client.h](LibCarla/source/carla/streaming/detail/tcp/Client.h)
- [LibCarla/source/carla/streaming/detail/tcp/Message.h](LibCarla/source/carla/streaming/detail/tcp/Message.h)
- [LibCarla/source/carla/streaming/detail/tcp/Server.cpp](LibCarla/source/carla/streaming/detail/tcp/Server.cpp)
- [LibCarla/source/carla/streaming/detail/tcp/Server.h](LibCarla/source/carla/streaming/detail/tcp/Server.h)
- [LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp](LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp)
- [LibCarla/source/carla/streaming/detail/tcp/ServerSession.h](LibCarla/source/carla/streaming/detail/tcp/ServerSession.h)
- [LibCarla/source/carla/streaming/low_level/Client.h](LibCarla/source/carla/streaming/low_level/Client.h)
- [LibCarla/source/carla/streaming/low_level/Server.h](LibCarla/source/carla/streaming/low_level/Server.h)
- [PythonAPI/examples/.gitignore](PythonAPI/examples/.gitignore)
- [PythonAPI/test/smoke/test_streamming.py](PythonAPI/test/smoke/test_streamming.py)
- [PythonAPI/test/smoke/test_world.py](PythonAPI/test/smoke/test_world.py)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/PixelReader.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/PixelReader.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Settings/CarlaSettings.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Settings/CarlaSettings.cpp)

</details>



This document explains how CARLA's sensor data is serialized and streamed for efficient transmission between the simulation server (Unreal Engine) and client applications (LibCarla/Python API). It covers the serialization architecture, the `SensorRegistry`, and the underlying TCP streaming protocols.

## Overview

In CARLA, data serialization and streaming are the backbone of the sensor system. The process involves capturing raw data in Unreal Engine, serializing it into a binary format via the `s11n` (serialization) layer, and broadcasting it over TCP/IP to connected clients.

```mermaid
flowchart TD
    subgraph "Unreal Engine (Server)"
        A["ASceneCaptureCamera / ARadar / etc"] --> B["Serializer (s11n::Serializer)"]
        B --> C["Stream (MultiStreamState)"]
        C --> D["ServerSession (TCP)"]
    end
    
    subgraph "Network"
        D -- "Serialized Message" --> E["TCP Socket"]
    end
    
    subgraph "LibCarla (Client)"
        E --> F["streaming::detail::tcp::Client"]
        F --> G["Deserializer"]
        G --> H["SensorData Object"]
        H --> I["User Callback (Python/C++)"]
    end
```
**Diagram: End-to-End Data Flow**

Sources: [LibCarla/source/carla/sensor/SensorRegistry.h:59-64](), [LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp:79-85]()

## Sensor Registry and Serializers

The `SensorRegistry` is a central compile-time mapping that pairs every sensor actor class with its corresponding serializer. This registry is implemented as a `CompositeSerializer`.

### Registration Mechanism
To add a new sensor, it must be registered in `SensorRegistry.h` following a 4-step process:
1. Include the serializer header in `carla/sensor/s11n/`.
2. Forward-declare the sensor class.
3. Add the `std::pair<SensorClass *, SerializerClass>` to the `SensorRegistry` type alias.
4. Include the sensor actor header.

[LibCarla/source/carla/sensor/SensorRegistry.h:13-32]()

### Key Serializers
| Serializer | Associated Sensor | Data Structure |
|------------|-------------------|----------------|
| `ImageSerializer` | `ASceneCaptureCamera`, `ADepthCamera` | `data::Image` |
| `LidarSerializer` | `ARayCastLidar` | `data::LidarMeasurement` |
| `RadarSerializer` | `ARadar` | `data::RadarMeasurement` |
| `GnssSerializer` | `AGnssSensor` | `data::GnssMeasurement` |
| `IMUSerializer` | `AInertialMeasurementUnit` | `data::IMUMeasurement` |

Sources: [LibCarla/source/carla/sensor/SensorRegistry.h:64-84]()

## Streaming Protocol Implementation

CARLA uses a custom streaming protocol built on top of `boost::asio`. The architecture distinguishes between the **Dispatcher**, which manages stream IDs, and the **Server/Client** sessions.

### Server-Side: Dispatcher and Sessions
The `Dispatcher` manages a map of `stream_id` to `MultiStreamState`. When a sensor starts "listening", the dispatcher creates a stream and provides a `token_type` containing the IP and port.

- **MultiStreamState**: Holds multiple `ServerSession` objects, allowing one sensor to broadcast to multiple clients. [LibCarla/source/carla/streaming/detail/MultiStreamState.h:25-33]()
- **ServerSession**: Manages the actual TCP socket. It uses `boost::asio::async_write` to send messages. It also disables Nagle's algorithm (`tcp::no_delay`) to improve performance in synchronous mode. [LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp:48-51]()

### Client-Side: Subscription
The `streaming::low_level::Client` handles connections to the server. When a user calls `sensor.listen(callback)`, the client:
1. Receives the `token_type`.
2. Connects to the specified endpoint.
3. Sends the `stream_id` to the server to identify which data it wants to receive. [LibCarla/source/carla/streaming/detail/tcp/Client.cpp:112-117]()

```mermaid
sequenceDiagram
    participant C as streaming::detail::tcp::Client
    participant S as streaming::detail::tcp::ServerSession
    
    C->>S: Connect (TCP Handshake)
    C->>S: Send stream_id (Subscription)
    Note over S: Validate stream_id via Dispatcher
    S-->>C: [Continuous] Serialized Message Header (Size)
    S-->>C: [Continuous] Serialized Message Body (Data)
    Note over C: Invoke User Callback
```
**Diagram: Streaming Subscription Sequence**

Sources: [LibCarla/source/carla/streaming/detail/tcp/Client.cpp:102-131](), [LibCarla/source/carla/streaming/detail/Dispatcher.cpp:74-89]()

## Message Structure and Buffering

Data is transmitted as a `Message` object. A message consists of a header (size of the payload) followed by the serialized data.

### Buffer Management
To minimize allocations, LibCarla uses a `BufferPool`. The `IncomingMessage` class on the client side pops a buffer from the pool, reads the socket data into it, and passes it to the callback. [LibCarla/source/carla/streaming/detail/tcp/Client.cpp:78-82]()

### Synchronous vs Asynchronous Streaming
The `ServerSession` behaves differently based on the simulation mode:
- **Asynchronous**: If the socket is busy (connection too slow), the message is discarded to prevent the simulation from lagging. [LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp:92-96]()
- **Synchronous**: The server waits (sleeps in increments of 100 microseconds) until the previous message has been sent before sending the next one. [LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp:87-91]()

## Image and Pixel Handling

For camera sensors, the serialization involves reading pixels from the GPU. `ImageUtil.cpp` provides utility functions to decode various Unreal Engine pixel formats (e.g., `PF_B8G8R8A8`, `PF_FloatRGBA`) into CARLA-compatible structures.

Key functions:
- `ImageUtil::DecodePixelsByFormat`: Converts raw RHI surface data to `FColor` or `FLinearColor`. [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.cpp:36-43]()
- `ImageUtil::ReadImageData`: Captures the `UTextureRenderTarget2D` content. [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.cpp:136-145]()

### Image IO Support
CARLA supports saving serialized image data to disk via `Boost.Gil`. Supported formats include PNG, JPEG, and TIFF, depending on the build flags `LIBCARLA_IMAGE_SUPPORT_PNG`, etc. [LibCarla/source/carla/image/ImageIOConfig.h:14-25]()

## RPC vs Streaming
While sensor data uses the streaming protocol described above, commands (like `spawn_actor` or `set_autopilot`) use the **RPC Server**.
- **RPC Server**: Uses `BindSync` and `BindAsync` to map client calls to C++ functions. Synchronous calls are wrapped to run on the Game Thread via an `io_context`. [LibCarla/source/carla/rpc/Server.h:40-50]()

Sources:
- [LibCarla/source/carla/sensor/SensorRegistry.h:64-84]()
- [LibCarla/source/carla/streaming/detail/tcp/ServerSession.cpp:79-116]()
- [LibCarla/source/carla/streaming/detail/tcp/Client.cpp:161-210]()
- [LibCarla/source/carla/rpc/Server.h:114-138]()
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Sensor/ImageUtil.cpp:67-132]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Docs/download.md](Docs/download.md)
- [Util/ContentVersions.txt](Util/ContentVersions.txt)

</details>



This page documents advanced CARLA features that extend core simulation capabilities through optional integrations and specialized systems. These features include native ROS2 support for robotics applications, deterministic recording and replay, machine learning-based vehicle dynamics, and external tool integrations. For core simulation functionality, see [Core Components](#3). For sensor systems, see [Sensors and Data](#5).

## Overview of Optional Features

CARLA 0.10.0 provides compile-time optional features enabled via CMake flags. These features are often disabled by default to minimize build dependencies.

| Feature | CMake Flag | Description | Default |
|---------|-----------|-------------|---------|
| ROS2 Native | `ENABLE_ROS2` | Native FastDDS-based ROS2 integration | OFF |
| ROS2 Demo | `ENABLE_ROS2_DEMO` | Example ROS2 publishers/subscribers | OFF |
| OSM2ODR | `ENABLE_OSM2ODR` | OpenStreetMap to OpenDRIVE conversion | OFF |
| RSS | `ENABLE_RSS` | Intel RSS (Responsibility-Sensitive Safety) | OFF |
| PyTorch | `ENABLE_PYTORCH` | Neural network vehicle dynamics | OFF |

Sources: [CHANGELOG.md:37](), [CHANGELOG.md:62]()

### Build Configuration

Optional features are configured during the CMake generation step. When enabled, additional source files are compiled into `LibCarla` and compile definitions are propagated to the Unreal Engine plugin.

```mermaid
graph TB
    subgraph "Build Configuration Space"
        CMAKE_OPTS["CMake Options"]
        DEF_GEN["Definitions Generator"]
    end

    subgraph "Code Entity Space"
        WITH_ROS2["#define WITH_ROS2"]
        WITH_PYTORCH["#define WITH_PYTORCH"]
        LIBCARLA_ROS2["LibCarla/source/carla/ros2/"]
        UE_PLUGIN["Unreal/CarlaUnreal/Plugins/Carla/"]
    end

    CMAKE_OPTS -- "ENABLE_ROS2=ON" --> DEF_GEN
    DEF_GEN --> WITH_ROS2
    WITH_ROS2 -- "Enables" --> LIBCARLA_ROS2
    LIBCARLA_ROS2 -- "Linked into" --> UE_PLUGIN
    CMAKE_OPTS -- "ENABLE_PYTORCH=ON" --> WITH_PYTORCH
```

Sources: [CHANGELOG.md:36-37]()

## ROS2 Native Integration

CARLA 0.10.0 introduced native ROS2 support using eProsima FastDDS as the middleware. This allows CARLA to act as a ROS2 node directly, publishing sensor data and subscribing to control commands without the overhead of an external bridge.

### Architecture

The integration relies on a native library (`carla-ros2-native`) that handles DDS discovery and message serialization.

```mermaid
graph LR
    subgraph "ROS2 Native Logic"
        ROS2_PUB["carla::ros2::ROS2Publisher"]
        ROS2_SUB["carla::ros2::ROS2Subscriber"]
        DDS_LISTENER["carla::ros2::DDSListener"]
    end

    subgraph "Unreal Sensors"
        RGB_CAM["ASceneCaptureSensor"]
        LIDAR["ARayCastLidar"]
    end

    RGB_CAM -- "Data" --> ROS2_PUB
    LIDAR -- "Data" --> ROS2_PUB
    ROS2_SUB -- "Control" --> VEHICLE["ACarlaWheeledVehicle"]
```

For details, see [ROS2 Integration](#6.1).

Sources: [CHANGELOG.md:37](), [CHANGELOG.md:48]()

## Recorder and Replay System

The recorder system captures the state of every actor in the simulation to a binary file, allowing for exact deterministic replay. This is critical for debugging autonomous agents and analyzing edge cases.

### Key Capabilities
- **Time Control**: Replay can be sped up, slowed down, or jumped to specific timestamps.
- **Analysis**: Tools like `show_recorder_file_info` (accessible via Python API) allow inspection of recorded frames.
- **Comparison**: The `recorder_comparer.py` utility helps identify deviations between simulation runs.

For details, see [Recorder and Replay System](#6.2).

Sources: [CHANGELOG.md:54]()

## Machine Learning Integration

CARLA 0.10.0 integrates PyTorch via LibTorch to support neural network-based models within the simulation loop. This is primarily used for complex vehicle dynamics and terrain physics that are difficult to model with traditional equations.

### Applications
- **Neural Vehicle Dynamics**: Replacing standard physics with a `NeuralModel` class for more realistic tire-ground interaction.
- **Terrain Physics**: Modeling potholes, speed bumps, and uneven surfaces introduced in Town 10 using learned models.
- **Inference**: High-performance inference within the C++ server loop.

For details, see [Machine Learning Integration](#6.3).

Sources: [CHANGELOG.md:15-19](), [CHANGELOG.md:22]()

## External Ecosystem

CARLA integrates with a wide variety of third-party tools to support diverse research workflows.

### Supported Integrations
- **MathWorks RoadRunner**: Support for importing high-fidelity maps and OpenDRIVE networks.
- **Scenic 3.0**: A probabilistic programming language for defining complex traffic scenarios.
- **InvertedAI**: Data-driven realistic traffic generation for human-like NPC behavior.
- **SUMO**: Co-simulation support for macroscopic traffic modeling.
- **SYNKROTRON**: Collaborative features, including the `Mine01` off-road mining map and specialized vehicle models.

### Map Conversion (OSM to OpenDRIVE)
CARLA includes tools to convert OpenStreetMap (`.osm`) data into OpenDRIVE (`.xodr`) format, enabling the simulation of real-world locations.

For details, see [External Ecosystem](#6.4).

Sources: [CHANGELOG.md:35](), [CHANGELOG.md:41](), [CHANGELOG.md:43](), [CHANGELOG.md:62](), [CHANGELOG.md:65]()

## Content Management

CARLA separates the core engine and API from the large binary assets (maps, vehicles, textures). These are managed via versioned packages hosted on AWS and Google Drive.

### Versioning
The `Util/ContentVersions.txt` file tracks the specific asset version required for each CARLA release.

| Release | Content Version (AWS/GDrive ID) |
|---------|---------------------------------|
| 0.9.15  | `20231108_c5101a5`              |
| 0.10.0  | `Latest`                        |

Sources: [Util/ContentVersions.txt:39-41](), [CHANGELOG.md:13-15]()

---

# Page: ROS2 Integration

# ROS2 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CMake/Common.cmake](CMake/Common.cmake)
- [CMake/Dependencies.cmake](CMake/Dependencies.cmake)
- [CMake/Options.cmake](CMake/Options.cmake)
- [CMake/Util.cmake](CMake/Util.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [Docs/adv_recorder.md](Docs/adv_recorder.md)
- [Docs/adv_rendering_options.md](Docs/adv_rendering_options.md)
- [Docs/adv_synchrony_timestep.md](Docs/adv_synchrony_timestep.md)
- [Docs/adv_traffic_manager.md](Docs/adv_traffic_manager.md)
- [Docs/build_docker.md](Docs/build_docker.md)
- [Docs/img/map_customization/BP_Weather.jpg](Docs/img/map_customization/BP_Weather.jpg)
- [Docs/img/vehicle_telemetry.png](Docs/img/vehicle_telemetry.png)
- [Docs/ros_documentation.md](Docs/ros_documentation.md)
- [Docs/start_quickstart.md](Docs/start_quickstart.md)
- [Docs/tuto_D_contribute_assets.md](Docs/tuto_D_contribute_assets.md)
- [Docs/tuto_G_control_vehicle_physics.md](Docs/tuto_G_control_vehicle_physics.md)
- [LibCarla/CMakeLists.txt](LibCarla/CMakeLists.txt)
- [PythonAPI/CMakeLists.txt](PythonAPI/CMakeLists.txt)
- [PythonAPI/carla/CMakeLists.txt.in](PythonAPI/carla/CMakeLists.txt.in)
- [Ros2Native/CMakeLists.txt](Ros2Native/CMakeLists.txt)
- [Ros2Native/LibCarlaRos2Native/CMakeLists.txt](Ros2Native/LibCarlaRos2Native/CMakeLists.txt)
- [Unreal/CMakeLists.txt](Unreal/CMakeLists.txt)

</details>



## Purpose and Scope

This document describes CARLA's **native ROS2 integration**, which provides server-side ROS2 support built directly into the simulator without requiring an external bridge. This integration uses Fast-DDS (eProsima Fast DDS) as the underlying DDS implementation and is compiled as an optional feature at build time. 

Native support allows CARLA to publish simulation data (such as sensor streams) directly to ROS2 topics via the DDS protocol, significantly reducing latency and overhead compared to external bridging solutions.

---

## System Architecture

The native ROS2 integration operates at the CARLA server level, embedded within the Unreal Engine plugin. It leverages a dedicated native library (`carla-ros2-native`) that interfaces with Fast-DDS.

### Component Architecture

**ROS2 Integration Component Diagram**

```mermaid
graph TB
    subgraph "Unreal Engine Plugin"
        UE_PLUGIN["Unreal/CarlaUnreal/Plugins/Carla"]
        CARLA_BINARIES["Binaries/Linux/*.so"]
    end
    
    subgraph "LibCarla Server (carla-server target)"
        LIBCARLA_SERVER["LibCarla/source/carla/"]
        ROS2_SOURCES["ros2/*.cpp<br/>publishers/*.cpp<br/>subscribers/*.cpp<br/>listeners/*.cpp<br/>types/*.cpp"]
        SERVER_COMPILE["WITH_ROS2 definition<br/>WITH_ROS2_DEMO definition"]
    end
    
    subgraph "ROS2 Native Library"
        ROS2_LIB_PROJECT["carla-ros2-native-lib<br/>ExternalProject"]
        ROS2_SHARED_LIB["libcarla-ros2-native.so"]
    end
    
    subgraph "Fast-DDS Middleware"
        FASTDDS_PROJECT["fastdds ExternalProject"]
        FASTRTPS_LIB["libfastrtps.so"]
        FASTCDR_LIB["libfastcdr.so"]
        FOONATHAN_PROJECT["foonathan_memory<br/>ExternalProject"]
    end
    
    subgraph "DDS Network Layer"
        DDS_TOPICS["DDS Domain Topics"]
    end
    
    subgraph "External ROS2 Ecosystem"
        ROS2_NODES["ROS2 Nodes"]
    end
    
    LIBCARLA_SERVER --> ROS2_SOURCES
    SERVER_COMPILE --> ROS2_SOURCES
    
    ROS2_LIB_PROJECT --> ROS2_SHARED_LIB
    FOONATHAN_PROJECT -->|"dependency"| FASTDDS_PROJECT
    FASTDDS_PROJECT --> FASTRTPS_LIB
    FASTDDS_PROJECT --> FASTCDR_LIB
    ROS2_SHARED_LIB --> FASTRTPS_LIB
    
    ROS2_SHARED_LIB --> CARLA_BINARIES
    FASTRTPS_LIB --> CARLA_BINARIES
    FASTCDR_LIB --> CARLA_BINARIES
    
    CARLA_BINARIES --> UE_PLUGIN
    FASTRTPS_LIB --> DDS_TOPICS
    DDS_TOPICS --> ROS2_NODES
```

**Sources**: [CMakeLists.txt:95-97](), [Ros2Native/CMakeLists.txt:12-75](), [LibCarla/CMakeLists.txt:114-125](), [Ros2Native/LibCarlaRos2Native/CMakeLists.txt:33-63]()

### Conditional Compilation

ROS2 support is governed by CMake options that inject preprocessor definitions into the C++ build:

| CMake Variable | Default | Preprocessor Symbol | Build Effect |
|----------------|---------|---------------------|--------------|
| `ENABLE_ROS2` | `OFF` | `WITH_ROS2` | Includes `carla/ros2/*.cpp` in `carla-server` build. |
| `ENABLE_ROS2_DEMO` | `OFF` | `WITH_ROS2_DEMO` | Enables specific ROS2 demonstration logic. |

These definitions are aggregated in `CARLA_ROS2_DEFINITIONS` [LibCarla/CMakeLists.txt:174-179]() and applied to the `carla-server` target [LibCarla/CMakeLists.txt:218-224]().

**Sources**: [CMake/Options.cmake:54-63](), [LibCarla/CMakeLists.txt:114-125](), [LibCarla/CMakeLists.txt:174-179](), [LibCarla/CMakeLists.txt:218-224]()

---

## Build System Configuration

### CMake Build Targets

The ROS2 integration is structured as an external project hierarchy to manage the complexity of DDS dependencies:

```mermaid
graph LR
    ROOT["Root CMakeLists.txt"]
    ROS2_PROJECT["Ros2Native/CMakeLists.txt"]
    FOONATHAN_TARGET["foonathan_memory<br/>ExternalProject"]
    FASTDDS_TARGET["fastdds<br/>ExternalProject"]
    ROS2_LIB_TARGET["carla-ros2-native-lib<br/>ExternalProject"]
    LIBCARLA_SERVER["carla-server target"]
    
    ROOT -->|"if ENABLE_ROS2"| ROS2_PROJECT
    ROS2_PROJECT --> FOONATHAN_TARGET
    FOONATHAN_TARGET -->|"DEPENDS"| FASTDDS_TARGET
    FASTDDS_TARGET -->|"DEPENDS"| ROS2_LIB_TARGET
    
    LIBCARLA_SERVER -->|"add_dependencies"| ROS2_LIB_TARGET
```

**Sources**: [CMakeLists.txt:95-97](), [Ros2Native/CMakeLists.txt:12-56](), [LibCarla/CMakeLists.txt:226-228]()

### Dependency Configuration

The build process uses `ExternalProject_add` to compile the DDS stack from source:

#### foonathan_memory
Required by Fast-DDS for optimized memory management. It is built as a shared library and installed to the local build directory [Ros2Native/CMakeLists.txt:12-21]().

#### Fast-DDS
The core DDS implementation. Configuration includes:
- **Security**: OpenSSL is enabled using Unreal Engine's bundled paths [Ros2Native/CMakeLists.txt:41-44]().
- **Third Party**: Uses forced bundled versions of Asio and FastCDR to ensure compatibility [Ros2Native/CMakeLists.txt:37-38]().

### Library Deployment
Once built, the ROS2 native libraries are copied into the Unreal Engine plugin's binary directory to be loaded at runtime by the simulator:
[Ros2Native/CMakeLists.txt:62-69]()

```cmake
add_custom_command (
  TARGET carla-ros2-native-lib
  POST_BUILD
  COMMAND
    ${CMAKE_COMMAND} -E copy
    ${PROJECT_INSTALL_PATH}/lib/*.so*
    ${CARLA_PLUGIN_BINARY_PATH}
)
```

---

## LibCarla ROS2 Module

### Source Organization
The ROS2 implementation within `LibCarla` is organized by functionality:

- **Publishers**: Logic for broadcasting sensor data (Camera, Lidar, etc.) to ROS2 topics [Ros2Native/LibCarlaRos2Native/CMakeLists.txt:18]().
- **Subscribers**: Logic for receiving control commands or settings from ROS2 [Ros2Native/LibCarlaRos2Native/CMakeLists.txt:19]().
- **Listeners**: DDS-level callbacks for handling network events [Ros2Native/LibCarlaRos2Native/CMakeLists.txt:20]().
- **Types**: Definitions for ROS2 message structures (e.g., `Image`, `PointCloud2`) [Ros2Native/LibCarlaRos2Native/CMakeLists.txt:21]().

### Integration with carla-server
When `ENABLE_ROS2` is active, `LibCarla/CMakeLists.txt` globs all ROS2-related source files and appends them to the `carla-server` library [LibCarla/CMakeLists.txt:114-125](). It also adds a dependency on the `carla-ros2-native` target to ensure the DDS stack is built before the server attempts to link against it [LibCarla/CMakeLists.txt:226-228]().

---

## Unreal Engine Integration

### Build Configuration Propagation
CARLA uses a "two-step" configuration process to inform the Unreal Engine build system (UBT) of the CMake configuration. 

1. **Option Generation**: CMake generates an `Options.def` file containing the string "ROS2" if the feature is enabled [Unreal/CMakeLists.txt:174-180]().
2. **Symlinking**: This file is symlinked into the `Plugins/Carla` directory [Unreal/CMakeLists.txt:282-299]().
3. **UBT Consumption**: The Unreal Engine build scripts read this file to determine whether to enable `WITH_ROS2` preprocessor macros during the C++ compilation of the plugin.

### Launch Arguments
The CMake `launch` target is configured to automatically pass ROS2-related flags to the Unreal Editor:
[Unreal/CMakeLists.txt:529-535]()

```cmake
if (ENABLE_ROS2)
  list (APPEND CARLA_LAUNCH_ARGS --ros2)
endif ()
if (ENABLE_ROS2_DEMO)
  list (APPEND CARLA_LAUNCH_ARGS --ros2-demo)
endif ()
```

---

## Enabling ROS2 Support

To build CARLA with native ROS2 support, use the following CMake configuration:

```bash
cmake -B Build -DENABLE_ROS2=ON -DCMAKE_BUILD_TYPE=Release
cmake --build Build --target carla-unreal
```

### Build Process Flow

```mermaid
graph TB
    CMAKE_CONFIG["cmake -DENABLE_ROS2=ON"]
    CHECK_OPTION["Check ENABLE_ROS2 option"]
    ADD_SUBDIR["add_subdirectory(Ros2Native)"]
    BUILD_FOONATHAN["Build foonathan_memory"]
    BUILD_FASTDDS["Build Fast-DDS"]
    BUILD_ROS2_LIB["Build carla-ros2-native-lib"]
    COPY_LIBS["Copy .so to Plugin/Binaries"]
    BUILD_LIBCARLA["Build carla-server with ROS2 sources"]
    BUILD_UE["Build CarlaUnreal"]
    
    CMAKE_CONFIG --> CHECK_OPTION
    CHECK_OPTION -->|"if ON"| ADD_SUBDIR
    ADD_SUBDIR --> BUILD_FOONATHAN
    BUILD_FOONATHAN --> BUILD_FASTDDS
    BUILD_FASTDDS --> BUILD_ROS2_LIB
    BUILD_ROS2_LIB --> COPY_LIBS
    COPY_LIBS --> BUILD_LIBCARLA
    BUILD_LIBCARLA --> BUILD_UE
```

**Sources**: [CMakeLists.txt:95-97](), [Ros2Native/CMakeLists.txt:12-76](), [LibCarla/CMakeLists.txt:114-228](), [Unreal/CMakeLists.txt:174-188]()

---

## Summary Table: ROS2 Build Components

| Target | Description | Source Directory |
|---|---|---|
| `foonathan_memory` | Memory management for DDS | External (Downloaded) |
| `fastdds` | eProsima Fast-DDS library | External (Downloaded) |
| `carla-ros2-native-lib` | Intermediate glue library | `Ros2Native/LibCarlaRos2Native` |
| `carla-server` | Simulator backend with ROS2 publishers | `LibCarla/source/carla/ros2` |

**Sources**: [Ros2Native/CMakeLists.txt:12-56](), [LibCarla/CMakeLists.txt:114-125](), [Ros2Native/LibCarlaRos2Native/CMakeLists.txt:15-31]()

---

# Page: Recorder and Replay System

# Recorder and Replay System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/img/RecorderFlow2.gif](Docs/img/RecorderFlow2.gif)
- [Docs/img/RecorderTrafficLight.png](Docs/img/RecorderTrafficLight.png)
- [Docs/ref_recorder_binary_file_format.md](Docs/ref_recorder_binary_file_format.md)
- [LibCarla/source/carla/rpc/VehiclePhysicsControl.h](LibCarla/source/carla/rpc/VehiclePhysicsControl.h)
- [LibCarla/source/carla/rpc/WheelPhysicsControl.h](LibCarla/source/carla/rpc/WheelPhysicsControl.h)
- [PythonAPI/carla/include/PythonAPI.h](PythonAPI/carla/include/PythonAPI.h)
- [PythonAPI/carla/src/Control.cpp](PythonAPI/carla/src/Control.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/WheelPhysicsControl.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/WheelPhysicsControl.h)

</details>



The Recorder and Replay system is a specialized framework within CARLA designed to capture the state of every actor in the simulation at every frame. This allows for exact reproduction of complex traffic scenarios, collision analysis, and debugging of autonomous driving stacks. The system operates by serializing simulation delta-states into a custom binary format (`.log` files).

## System Architecture and Data Flow

The recorder is integrated into the CARLA server's ticking logic. It captures data from the `UCarlaEpisode` and `FActorRegistry` during the `TG_PrePhysics` tick group to ensure states are recorded before the current frame's physics integration.

### High-Level Implementation Diagram
This diagram bridges the conceptual "Recording" and "Replaying" actions to the specific C++ classes and functions responsible for execution.

```mermaid
graph TD
    subgraph "Client Space (Python/C++)"
        PyClient["carla.Client"]
        LibClient["carla::client::detail::Client"]
    end

    subgraph "Server Space (Unreal Engine)"
        ARecorder["ACarlaRecorder"]
        AReplayer["CarlaReplayer"]
        AQuery["CarlaRecorderQuery"]
        AEpisode["UCarlaEpisode"]
    end

    PyClient -- "start_recorder()" --> LibClient
    LibClient -- "RPC: StartRecorder" --> ARecorder
    ARecorder -- "Ticking()" --> AEpisode
    AEpisode -- "GetActorRegistry()" --> ARecorder
    ARecorder -- "Write to File" --> LogFile[(".log binary file")]

    PyClient -- "show_recorder_file_info()" --> LibClient
    LibClient -- "RPC: QueryInfo" --> AQuery
    AQuery -- "ReadHeader/ReadValue" --> LogFile

    PyClient -- "replay_file()" --> LibClient
    LibClient -- "RPC: ReplayFile" --> AReplayer
    AReplayer -- "Read & Apply States" --> AEpisode
```
Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:35-46](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:90-156](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:136-161]()

## Recording Functionality

Recording is managed by the `ACarlaRecorder` class. When enabled via `Enable()`, it executes `Ticking()` every frame [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:90-156]().

### Data Captured per Actor Type
The system iterates through the `FActorRegistry` and records specific data based on the `ActorType` [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:107-146]():

| Actor Type | Data Recorded | Code Entity |
| :--- | :--- | :--- |
| **Vehicle** | Transform, Animation (Steer/Throttle/Brake/Gear), Lights, Physics Control | `AddVehicleAnimation`, `AddVehicleLight`, `AddActorPosition` |
| **Walker** | Transform, Animation (Bones/Pose), Kinematics | `AddWalkerAnimation`, `AddActorBones` |
| **Traffic Light** | State (Red/Yellow/Green), Timing | `AddTrafficLightState` |
| **Props/Other** | Global Transform | `AddActorPosition` |

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:111-146](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:184-205]()

### Physics Control Recording
If `bAdditionalData` is enabled, the recorder captures the full `FVehiclePhysicsControl` state [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp:16-51](). This includes:
*   **Engine Setup**: Torque curves, Max RPM, MOI [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h:29-45]().
*   **Transmission**: Gear ratios (forward/reverse), transmission efficiency [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h:56-78]().
*   **Wheel Physics**: Radius, mass, stiffness, and suspension parameters for each wheel [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/WheelPhysicsControl.h:16-58]().

## Replay and Time Control

The replayer (`CarlaReplayer`) reconstructs the scene by reading packets from the binary file and applying them to the `UCarlaEpisode`.

### Time Management
Users can control the flow of time during replay using the following functions:
*   `SetReplayerTimeFactor(double TimeFactor)`: Adjusts playback speed. A factor of 2.0 plays at double speed [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:70-73]().
*   `ReplayFile(...)`: Allows starting at a specific `TimeStart` offset and limiting to a `Duration` [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:63-68]().

### Actor Handling
The replayer provides options to filter which actors are recreated:
*   `SetReplayerIgnoreHero(bool)`: Skips recreating the vehicle marked as "hero" [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:75-78]().
*   `SetReplayerIgnoreSpectator(bool)`: Skips spectator camera movement [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:80-83]().

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp:63-88]()

## Analysis Tools: `CarlaRecorderQuery`

The `CarlaRecorderQuery` class provides a suite of tools to analyze `.log` files without performing a full replay.

### Show Recorder File Info
The `QueryInfo` function parses the binary header and frame packets to generate a human-readable summary [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:136-161]().

**Information provided:**
*   **Header**: Version, Map Name, and Date of recording [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:113-131]().
*   **Frames**: Elapsed time for each frame [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:176-185]().
*   **Events**: Creation and destruction of actors, including blueprint attributes [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:188-208]().
*   **Collisions**: IDs of actors involved and whether they were "hero" actors [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:242-260]().

### Mapping Code Entities to Data Structures
The following diagram shows how the `CarlaRecorderQuery` class interacts with the binary packet IDs and the resulting C++ structs.

```mermaid
graph LR
    subgraph "Binary Packet IDs (CarlaRecorderPacketId)"
        P_Frame["FrameStart"]
        P_EventAdd["EventAdd"]
        P_Collision["Collision"]
        P_Physics["PhysicsControl"]
    end

    subgraph "Query Engine (CarlaRecorderQuery)"
        ReadH["ReadHeader()"]
        Parse["QueryInfo()"]
    end

    subgraph "Internal Data Structs"
        S_Frame["CarlaRecorderFrame"]
        S_Event["CarlaRecorderEventAdd"]
        S_Coll["CarlaRecorderCollision"]
        S_Phys["CarlaRecorderPhysicsControl"]
    end

    ReadH -- "Header.Id" --> Parse
    Parse -- "case FrameStart" --> S_Frame
    Parse -- "case EventAdd" --> S_Event
    Parse -- "case Collision" --> S_Coll
    Parse -- "case PhysicsControl" --> S_Phys
```
Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:89-105](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:173-260](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp:108-132]()

## Binary File Format Summary

The recorder uses a custom binary format for efficiency. Each data block is preceded by a header containing a 1-byte ID and a 4-byte size [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:89-100]().

| Packet ID | Description | Key Data |
| :--- | :--- | :--- |
| `FrameStart` | Beginning of a new frame | Frame ID, Elapsed Time |
| `EventAdd` | Actor spawned | Actor ID, Blueprint, Location, Attributes |
| `EventDel` | Actor destroyed | Actor ID |
| `Collision` | Collision event | Actor IDs, Hero status |
| `Position` | Actor transform | Actor ID, Location, Rotation |
| `PhysicsControl` | Vehicle physics state | Max Torque, Gear Ratios, Wheel Setup |

Sources: [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp:173-264](), [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp:108-118]()

---

# Page: Machine Learning Integration

# Machine Learning Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [Docs/download.md](Docs/download.md)
- [LibCarla/source/carla/pytorch/pytorch.cpp](LibCarla/source/carla/pytorch/pytorch.cpp)
- [LibCarla/source/carla/pytorch/pytorch.h](LibCarla/source/carla/pytorch/pytorch.h)
- [Util/ContentVersions.txt](Util/ContentVersions.txt)

</details>



## Purpose and Scope

This document describes CARLA's PyTorch integration system for neural network-based vehicle dynamics and terrain physics simulation. The system enables real-time inference of wheel-terrain interaction forces using trained neural network models as an alternative to traditional physics-based approaches.

The machine learning integration is specifically designed for **vehicle wheel dynamics** where particle-based terrain simulation interacts with neural networks to compute forces and torques on vehicle wheels. For general vehicle physics and control mechanisms, see [Vehicle Physics and Control](#3.4). For sensor-based machine learning applications, see [Sensor Framework](#5.1).

## System Architecture

The ML integration is implemented in the `carla::learning` namespace and provides a C++ interface to PyTorch (LibTorch) for loading and executing TorchScript models. The system operates within the vehicle physics loop to compute wheel forces based on terrain particle interactions.

### Architecture Overview

Title: Machine Learning Integration Architecture
```mermaid
graph TB
    subgraph "carla::learning Namespace"
        ["NeuralModel"] -- "owns" --> ["NeuralModelImpl"]
        ["Inputs"] -- "passed to" --> ["NeuralModel"]
        ["Outputs"] -- "returned by" --> ["NeuralModel"]
    end
    
    subgraph "PyTorch Backend (LibTorch)"
        ["NeuralModelImpl"] -- "contains" --> ["torch::jit::script::Module"]
        ["at::Tensor"] -- "used for" --> ["Tensor Operations"]
        ["c10::cuda::CUDACachingAllocator"] -- "manages" --> ["GPU Memory"]
    end
    
    subgraph "External Dependencies"
        ["torch::jit::script::Module"] -- "uses" --> ["torchscatter"]
        ["torch::jit::script::Module"] -- "uses" --> ["torchcluster"]
    end
    
    subgraph "Physics System"
        ["Chaos Physics"] -- "provides" --> ["WheelState"]
        ["Chaos Physics"] -- "provides" --> ["ParticleSystem"]
        ["WheelState"] -- "populates" --> ["Inputs"]
        ["ParticleSystem"] -- "populates" --> ["Inputs"]
        ["Outputs"] -- "applies forces to" --> ["Chaos Physics"]
    end
```
**Sources**: [LibCarla/source/carla/pytorch/pytorch.h:11-82](), [LibCarla/source/carla/pytorch/pytorch.cpp:24-125]()

### Core Components

| Component | File Location | Purpose |
|-----------|--------------|---------|
| `NeuralModel` | [LibCarla/source/carla/pytorch/pytorch.h:61-79]() | Public API for model loading and inference |
| `NeuralModelImpl` | [LibCarla/source/carla/pytorch/pytorch.cpp:117-125]() | Private implementation holding `torch::jit::Module` and tensor buffers |
| `WheelInput` | [LibCarla/source/carla/pytorch/pytorch.h:18-27]() | Input data structure for a single wheel's particles and kinematics |
| `WheelOutput` | [LibCarla/source/carla/pytorch/pytorch.h:42-51]() | Output forces/torques for a single wheel and its particles |
| `Inputs` | [LibCarla/source/carla/pytorch/pytorch.h:29-40]() | Aggregated input for all 4 wheels + driver controls (steering, throttle) |
| `Outputs` | [LibCarla/source/carla/pytorch/pytorch.h:52-58]() | Aggregated output for all 4 wheels |

**Sources**: [LibCarla/source/carla/pytorch/pytorch.h:1-83]()

## Data Structures

The system uses a structured input-output model where vehicle and terrain state data is converted to PyTorch tensors for inference.

### Input Data Mapping

Title: Natural Language to Code Entity Space - Inputs
```mermaid
graph LR
    subgraph "Natural Language Concept"
        A["Terrain Particles"]
        B["Wheel Kinematics"]
        C["Driver Input"]
    end

    subgraph "Code Entity Space"
        A1["WheelInput::particles_positions"]
        A2["WheelInput::particles_velocities"]
        B1["WheelInput::wheel_positions"]
        B2["WheelInput::wheel_oritentation"]
        C1["Inputs::steering"]
        C2["Inputs::throttle"]
        C3["Inputs::braking"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2
    C --- C3
```
**Sources**: [LibCarla/source/carla/pytorch/pytorch.h:18-40]()

### Output Data Mapping

Title: Natural Language to Code Entity Space - Outputs
```mermaid
graph LR
    subgraph "Natural Language Concept"
        F["Resultant Forces"]
        T["Resultant Torques"]
        P["Particle Feedback"]
    end

    subgraph "Code Entity Space"
        F1["WheelOutput::wheel_forces_x/y/z"]
        T1["WheelOutput::wheel_torque_x/y/z"]
        P1["WheelOutput::_particle_forces"]
    end

    F --- F1
    T --- T1
    P --- P1
```
**Sources**: [LibCarla/source/carla/pytorch/pytorch.h:42-51]()

## Model Loading and Execution

### Loading TorchScript Models

The `NeuralModel` class loads pre-trained models serialized in TorchScript format. The model file is loaded using `torch::jit::load()` [LibCarla/source/carla/pytorch/pytorch.cpp:167]().

1.  **ABI Configuration**: Both header and source define `_GLIBCXX_USE_CXX11_ABI 0` to ensure compatibility with LibTorch binaries [LibCarla/source/carla/pytorch/pytorch.h:6](), [LibCarla/source/carla/pytorch/pytorch.cpp:5]().
2.  **Optimization**: `torch::jit::setTensorExprFuserEnabled(false)` is called before loading to avoid specific JIT compilation issues [LibCarla/source/carla/pytorch/pytorch.cpp:163]().
3.  **Device Selection**: While `LoadModel` accepts a device ID, the code for moving the module to CUDA is currently present but commented out in the latest source [LibCarla/source/carla/pytorch/pytorch.cpp:168-170]().

### Execution Modes

| Mode | Method | Implementation Detail |
|------|--------|-----------------------|
| **Standard CPU** | `Forward()` | Uses `GetWheelTensorInputs` to create CPU tensors from raw pointers [LibCarla/source/carla/pytorch/pytorch.cpp:182-192](). |
| **Dynamic CPU** | `ForwardDynamic()` | Similar to standard, but uses `GetWheelTensorOutputDynamic` and clears CUDA cache [LibCarla/source/carla/pytorch/pytorch.cpp:215-251](). |
| **CUDA Tensors** | `ForwardCUDATensors()` | Uses `GetWheelTensorInputsCUDA` to move data to GPU memory [LibCarla/source/carla/pytorch/pytorch.cpp:253-264](). |

**Sources**: [LibCarla/source/carla/pytorch/pytorch.cpp:182-284]()

## Tensor Conversion and Data Flow

### Input Tensor Creation
The system converts raw C++ pointers to PyTorch tensors using `torch::from_blob()`. This allows LibTorch to wrap existing memory without an immediate copy for CPU execution [LibCarla/source/carla/pytorch/pytorch.cpp:38-60]().

- `particles_position_tensor`: Shape `{wheel.num_particles, 3}`
- `wheel_oritentation_tensor`: Shape `{4}` (quaternion)
- `wheel_linear_velocity_tensor`: Shape `{3}`

### Output Extraction
After `module.forward()`, the resulting tensors are parsed back into `WheelOutput` structures.

- **Wheel Forces**: Extracted via `wheel_forces.data_ptr<float>()` [LibCarla/source/carla/pytorch/pytorch.cpp:71]().
- **Particle Forces**: The system iterates through the output tensor and populates `_particle_forces` using `emplace_back` [LibCarla/source/carla/pytorch/pytorch.cpp:82-89]().

## Performance and Memory Management

### CUDA Cache Management
In `ForwardDynamic()`, the system explicitly calls `c10::cuda::CUDACachingAllocator::emptyCache()` [LibCarla/source/carla/pytorch/pytorch.cpp:249](). This is intended to release unused memory back to the GPU driver, which is useful in simulations where the number of terrain particles (and thus tensor sizes) fluctuates significantly.

### External Operations
The integration includes headers for `torchscatter` and `torchcluster` [LibCarla/source/carla/pytorch/pytorch.cpp:11-12](). These are typically used for Graph Neural Networks (GNNs) where particle interactions are modeled as edges in a graph, requiring scatter/gather operations.

**Sources**: [LibCarla/source/carla/pytorch/pytorch.cpp:9-14](), [LibCarla/source/carla/pytorch/pytorch.cpp:249]()

---

# Page: External Ecosystem

# External Ecosystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/tuto_G_openstreetmap.md](Docs/tuto_G_openstreetmap.md)
- [PythonAPI/carla/.gitignore](PythonAPI/carla/.gitignore)
- [PythonAPI/carla/requirements.txt](PythonAPI/carla/requirements.txt)
- [PythonAPI/carla/src/PythonAPI.cpp](PythonAPI/carla/src/PythonAPI.cpp)
- [PythonAPI/docs/osm2odr.yml](PythonAPI/docs/osm2odr.yml)
- [PythonAPI/examples/invertedai_traffic.py](PythonAPI/examples/invertedai_traffic.py)
- [PythonAPI/examples/requirements.txt](PythonAPI/examples/requirements.txt)
- [PythonAPI/util/requirements.txt](PythonAPI/util/requirements.txt)
- [requirements.txt](requirements.txt)

</details>



This page documents CARLA's integrations with external tools and platforms that extend the simulator's capabilities. These integrations enable specialized workflows for map authoring, scenario generation, AI-driven traffic simulation, and co-simulation with standard transport engineering tools like SUMO.

---

## Overview of External Integrations

CARLA supports a wide range of external ecosystem integrations categorized by their role in the simulation pipeline:

| Integration | Purpose | Key Files / Classes |
|------------|---------|------------------|
| **OpenStreetMap (OSM)** | Map generation from real-world data | `carla.Osm2Odr`, `carla.Osm2OdrSettings` |
| **InvertedAI** | AI-driven realistic traffic simulation | [PythonAPI/examples/invertedai_traffic.py:1-20]() |
| **MathWorks RoadRunner** | High-fidelity map authoring | External Tool (OpenDRIVE 1.4 output) |
| **Scenic 3.0** | Probabilistic scenario description | External DSL (Python API backend) |
| **SUMO** | Microscopic traffic co-simulation | `Co-Simulation` folder in PythonAPI |

Sources: [Docs/tuto_G_openstreetmap.md:1-15](), [PythonAPI/examples/invertedai_traffic.py:9-19]()

---

## OpenStreetMap to OpenDRIVE Conversion

CARLA provides a built-in conversion engine to transform OpenStreetMap (`.osm`) XML data into OpenDRIVE (`.xodr`) format. This allows users to simulate any real-world location available on OSM.

### Conversion Architecture

The conversion is handled by the `carla.Osm2Odr` class, which takes raw OSM string data and a settings object to produce a valid OpenDRIVE string that can be ingested by `client.generate_opendrive_world()`.

```mermaid
graph TD
    subgraph "Data Input"
        OSM_WEB["OpenStreetMap.org"]
        OSM_FILE["map.osm (XML)"]
    end

    subgraph "Code Entity Space: carla module"
        SETTINGS["carla.Osm2OdrSettings"]
        CONVERTER["carla.Osm2Odr.convert()"]
    end

    subgraph "CARLA Runtime"
        CLIENT["carla.Client"]
        GEN_WORLD["generate_opendrive_world()"]
        WORLD["carla.World (Procedural)"]
    end

    OSM_WEB -->|Export| OSM_FILE
    OSM_FILE -->|Read as String| CONVERTER
    SETTINGS -->|Configure| CONVERTER
    CONVERTER -->|Returns XODR String| GEN_WORLD
    GEN_WORLD -->|Blocks until ready| WORLD
```

### Key Classes and Methods

- **`carla.Osm2Odr`**: Static class containing the `convert(osm_file, settings)` method [PythonAPI/docs/osm2odr.yml:6-30]().
- **`carla.Osm2OdrSettings`**: Configuration helper for the conversion process [PythonAPI/docs/osm2odr.yml:33-36]().
    - `use_offsets`: Enables coordinate offsets to move map origin [PythonAPI/docs/osm2odr.yml:38-41]().
    - `default_lane_width`: Sets the width of generated lanes (default 4.0m) [PythonAPI/docs/osm2odr.yml:52-56]().
    - `generate_traffic_lights`: Enables traffic light generation based on OSM junction data [PythonAPI/docs/osm2odr.yml:70-73]().
    - `set_osm_way_types(way_types)`: Filters which OSM road types (e.g., "motorway", "residential") are imported [PythonAPI/docs/osm2odr.yml:79-86]().

Sources: [Docs/tuto_G_openstreetmap.md:63-90](), [PythonAPI/docs/osm2odr.yml:1-95]()

---

## InvertedAI Traffic Integration

InvertedAI provides a reactive, AI-driven traffic simulation that replaces or augments CARLA's native Traffic Manager. It uses a cloud-based API to compute agent behaviors based on real-world driving distributions.

### Implementation Logic

The integration is implemented as a client-side loop that synchronizes CARLA actor states with the InvertedAI `drive` API.

```mermaid
graph TB
    subgraph "Natural Language: AI Traffic Loop"
        INIT["Initialize IAI Agents"]
        STEP["Simulation Step"]
        UPDATE["Update CARLA Actors"]
    end

    subgraph "Code Entity Space: invertedai_traffic.py"
        IAI_SDK["import invertedai as iai"]
        IAI_INIT["iai.initialize()"]
        IAI_DRIVE["iai.drive()"]
        CARLA_TRANS["actor.get_transform()"]
        CARLA_CTRL["actor.apply_control()"]
    end

    INIT --> IAI_INIT
    IAI_INIT -->|Returns| AGENT_STATES["AgentState List"]
    STEP --> CARLA_TRANS
    CARLA_TRANS -->|Input to| IAI_DRIVE
    IAI_DRIVE -->|Returns| NEW_STATES["AgentState + RecurrentState"]
    UPDATE --> CARLA_CTRL
    NEW_STATES -->|Converted to| CARLA_CTRL
```

### Technical Details
- **Step Length**: InvertedAI requires a fixed delta seconds of `0.1` (10 Hz) [PythonAPI/examples/invertedai_traffic.py:152-163]().
- **State Conversion**: The script maps CARLA's `Location` and `Rotation` to InvertedAI's `AgentState` [PythonAPI/examples/invertedai_traffic.py:191-211]().
- **Asynchronous Calls**: The `iai-async` flag allows calling the behavior model without blocking the client loop [PythonAPI/examples/invertedai_traffic.py:131-134]().

Sources: [PythonAPI/examples/invertedai_traffic.py:1-145](), [PythonAPI/examples/requirements.txt:5]()

---

## MathWorks RoadRunner

**RoadRunner** is the primary tool for high-fidelity map creation in the CARLA ecosystem. It exports two main components required for a CARLA map:
1. **OpenDRIVE (.xodr)**: Defines the logic, lanes, and connectivity.
2. **FBX/Geometry**: Defines the visual meshes and textures.

CARLA's `OpenDriveParser` (in `LibCarla`) is specifically tested against RoadRunner's OpenDRIVE 1.4 export to ensure that junctions and lane offsets are interpreted correctly.

---

## SUMO Co-Simulation

CARLA supports co-simulation with **SUMO** (Simulation of Urban MObility). This integration allows SUMO to manage microscopic traffic logic while CARLA handles the physical simulation and sensor rendering.

### Data Flow
- **Synchronization**: The `sumo_integration` library (located in `PythonAPI/util`) manages the synchronization of timestamps between the two simulators.
- **Actor Mirroring**: Vehicles spawned in SUMO are mirrored as actors in CARLA. Their positions are updated every tick based on SUMO's traffic logic.
- **Blueprints**: Users can map SUMO vehicle types to specific CARLA blueprints via a configuration XML.

---

## SYNKROTRON Integration

SYNKROTRON provides specialized industrial and off-road content. This integration typically involves:
- **Custom Assets**: Specialized vehicle blueprints (e.g., mining equipment) and maps.
- **Physics Materials**: Custom surface friction and terrain definitions for off-road scenarios.
- **Content Distribution**: Assets are delivered via CARLA's content versioning system, referenced in `Util/ContentVersions.txt`.

Sources: [Util/ContentVersions.txt:1-10]()

---

## Installation Requirements

To use these external integrations, specific Python dependencies are required:

| Integration | Requirement | File Reference |
|-------------|-------------|----------------|
| **InvertedAI** | `invertedai` (git) | [PythonAPI/examples/requirements.txt:5]() |
| **OSM Conversion** | `carla` (with OSM2ODR enabled) | [PythonAPI/carla/src/PythonAPI.cpp:27-29]() |
| **SUMO** | `traci` | [PythonAPI/util/requirements.txt:5]() |

Sources: [PythonAPI/examples/requirements.txt:1-6](), [PythonAPI/carla/src/PythonAPI.cpp:54-56]()

---

# Page: Documentation and Contribution

# Documentation and Contribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [Jenkinsfile](Jenkinsfile)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)
- [Util/CARLA.sublime-project](Util/CARLA.sublime-project)

</details>



This page provides an overview of CARLA's documentation infrastructure and contribution processes. It introduces the MkDocs-based documentation system used to generate the project's documentation and outlines the workflow for contributing code, documentation, and assets to CARLA.

For detailed information, see the subsections:
- **[Documentation System](#7.1)** — MkDocs structure, building documentation, and the `doc_gen.py` API reference generation system.
- **[Development Workflow](#7.2)** — Git workflow, CI/CD pipelines (Jenkins and GitHub Actions), and testing procedures.
- **[Coding Standards](#7.3)** — C++ and Python coding conventions, formatting requirements, and best practices.

---

## Documentation System

CARLA's documentation is built using **MkDocs** with the Material theme. The documentation sources are maintained as Markdown files in the `Docs/` directory and automatically deployed to Read the Docs.

### API Reference Generation
A unique aspect of CARLA's documentation is the automated generation of the Python API reference. Since the Python API is a wrapper around the C++ `libcarla` using Boost.Python, the documentation is synchronized using a generator script.

**API Documentation Data Flow**

```mermaid
graph TD
    subgraph "Source Definitions"
        YML["YAML Definitions<br/>PythonAPI/docs/*.yml"]
        SNIP["Code Snippets<br/>doc_gen_snipets.py"]
    end
    
    subgraph "Processing"
        GEN["doc_gen.py<br/>MarkdownFile Class"]
        VAL["YamlFile.validate()"]
    end
    
    subgraph "Output"
        REF_MD["Docs/python_api.md"]
        HTML["MkDocs Build<br/>Static Site"]
    end
    
    YML --> VAL
    VAL --> GEN
    SNIP --> GEN
    GEN --> REF_MD
    REF_MD --> HTML
```

The `doc_gen.py` script utilizes the `MarkdownFile` class to programmatically construct the reference [PythonAPI/docs/doc_gen.py:34-107](). It processes various YAML files (e.g., `actor.yml`, `sensor.yml`, `world.yml`) to ensure the documentation matches the exposed C++ entities [PythonAPI/docs/doc_gen.py:156-215]().

For detailed information on the documentation system and how to run the generator, see **[Documentation System](#7.1)**.

Sources: [PythonAPI/docs/doc_gen.py:1-215](), [Docs/python_api.md:1-50](), [PythonAPI/docs/actor.yml:1-50]()

---

## Contributing to CARLA

Contributing to CARLA involves submitting code, documentation, or assets through GitHub pull requests. The project follows a structured development workflow with continuous integration.

### Continuous Integration (CI/CD)
CARLA uses a multi-stage Jenkins pipeline to validate contributions. The pipeline automates the configuration and building of both the Python API and the Unreal Engine project.

**CI Pipeline Build Targets**

```mermaid
flowchart LR
    subgraph "Jenkins Pipeline"
        CONF["Stage: Configure<br/>cmake -G Ninja"]
        PY_B["Stage: Build Python API<br/>target: package"]
        UE_B["Stage: Build CARLA<br/>target: carla-unreal"]
        PKG["Stage: Package<br/>target: package"]
    end

    CONF --> PY_B
    PY_B --> UE_B
    UE_B --> PKG
```

The `Jenkinsfile` defines these stages, utilizing `CMake` to target specific build outputs like the Python "package" or the "carla-unreal" executable [Jenkinsfile:1-36]().

### Development Branches
- `ue5-dev`: The primary branch for active development on the Unreal Engine 5.5 platform.
- `master`: Stable releases.

For comprehensive information on the pull request workflow and CI/CD, see **[Development Workflow](#7.2)**.

Sources: [Jenkinsfile:1-36](), [PythonAPI/docs/client.yml:46-61]()

---

## Coding Standards

To maintain a high-quality codebase, CARLA enforces strict coding standards for both C++ and Python.

### Core Entities and Namespaces
The project is organized into several key areas, with specific naming conventions for classes and methods exposed to the API.

| Category | Key Code Entities | Role |
|----------|-------------------|------|
| **Simulation** | `carla.World`, `carla.Client` | Manage simulation state and RPC connection [PythonAPI/docs/client.yml:7-10]() |
| **Actors** | `carla.Actor`, `carla.Vehicle` | Entities within the simulation [PythonAPI/docs/actor.yml:5-8]() |
| **Control** | `VehicleControl`, `VehicleAckermannControl` | User/AI input structures [PythonAPI/docs/control.yml:6-92]() |
| **Sensors** | `carla.Sensor`, `carla.Image` | Data acquisition and serialization [PythonAPI/docs/sensor_data.yml:5-90]() |

### Code Style Best Practices
1. **Dunder Methods**: Python API classes should implement standard dunder methods (e.g., `__init__`, `__str__`, `__eq__`) to ensure a "Pythonic" interface [PythonAPI/docs/geom.yml:20-87]().
2. **Deterministic Logic**: Features like `deterministic_ragdolls` are preferred in the core to ensure simulation repeatability [PythonAPI/docs/world.yml:141-146]().
3. **Resource Management**: Actors should be explicitly managed using the `destroy()` method [PythonAPI/docs/actor.yml:94-99]().

For the full set of naming conventions and style requirements, see **[Coding Standards](#7.3)**.

Sources: [PythonAPI/docs/control.yml:1-152](), [PythonAPI/docs/world.yml:107-158](), [PythonAPI/docs/geom.yml:4-87]()

---

## Release Management

CARLA releases are coordinated with content updates. Because simulation assets (maps and vehicles) are large, they are versioned separately from the source code.

### Content Versioning
The `ContentVersions.txt` file is the source of truth for which asset package is compatible with a specific code version. This system allows the build scripts to download the correct assets from cloud storage during the setup process.

### Changelog and Versioning
Version history and breaking changes are tracked in `CHANGELOG.md`. Significant milestones, such as the migration to Unreal Engine 5 and the introduction of the `carla-ros2-native` library, are documented there to assist contributors in understanding the project's evolution.

Sources: [CHANGELOG.md:1-62](), [Util/ContentVersions.txt:1-42]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/catalogue.md](Docs/catalogue.md)
- [Docs/catalogue_vehicles.md](Docs/catalogue_vehicles.md)
- [Docs/core_actors.md](Docs/core_actors.md)
- [Docs/core_concepts.md](Docs/core_concepts.md)
- [Docs/core_map.md](Docs/core_map.md)
- [Docs/core_sensors.md](Docs/core_sensors.md)
- [Docs/core_world.md](Docs/core_world.md)
- [Docs/ext_docs.md](Docs/ext_docs.md)
- [Docs/img/catalogue/maps/maps_montage.webp](Docs/img/catalogue/maps/maps_montage.webp)
- [Docs/img/catalogue/vehicles/vehicle_montage.webp](Docs/img/catalogue/vehicles/vehicle_montage.webp)
- [Docs/img/multigpu-example.png](Docs/img/multigpu-example.png)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/index.md](Docs/index.md)
- [Docs/map_town10.md](Docs/map_town10.md)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [Docs/requirements.txt](Docs/requirements.txt)
- [Docs/tuto_first_steps.md](Docs/tuto_first_steps.md)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)
- [mkdocs.yml](mkdocs.yml)

</details>



This page describes the MkDocs-based documentation system used in CARLA, including its configuration, structure, build process, and the automated `doc_gen.py` system for Python API reference generation.

---

## Overview

CARLA's documentation is built using **MkDocs**, a static site generator that converts Markdown files into a static website. The documentation source files reside in the `Docs/` directory, and the build configuration is defined in `mkdocs.yml`. The generated documentation is published to **Read the Docs**.

The documentation system consists of:
- **Manual documentation pages** written in Markdown [Docs/index.md:1-60]().
- **Auto-generated API reference** extracted from YAML definition files using `doc_gen.py` [PythonAPI/docs/doc_gen.py:1-13]() and [Docs/python_api.md:1-36]().
- **Navigation structure** defined in the MkDocs configuration [mkdocs.yml:10-50]().
- **Custom styling** with CSS and JavaScript extensions [mkdocs.yml:5-6]().

Sources: [mkdocs.yml:1-64](), [Docs/index.md:1-60](), [PythonAPI/docs/doc_gen.py:1-13]()

---

## Documentation Architecture

The following diagram illustrates the documentation workflow, specifically bridging the YAML source definitions to the final Markdown output.

### Data Flow: API Documentation Generation

```mermaid
graph TB
    subgraph "Natural Language & Metadata Space"
        YAML_CLIENT["client.yml"]
        YAML_WORLD["world.yml"]
        YAML_ACTOR["actor.yml"]
        YAML_SENSOR["sensor_data.yml"]
        SNIPPETS["doc_gen_snipets.py"]
    end
    
    subgraph "Code Entity Space (doc_gen.py)"
        PARSER["YamlFile Class<br/>validate()"]
        MD_WRITER["MarkdownFile Class<br/>prettify_doc()"]
        GEN_LOGIC["doc_gen.py Main Loop"]
    end
    
    subgraph "Output Space"
        PY_API_MD["Docs/python_api.md"]
        MKDOCS_BUILD["mkdocs build"]
        SITE["Static HTML Site"]
    end
    
    YAML_CLIENT --> PARSER
    YAML_WORLD --> PARSER
    YAML_ACTOR --> PARSER
    YAML_SENSOR --> PARSER
    
    PARSER --> GEN_LOGIC
    SNIPPETS --> GEN_LOGIC
    GEN_LOGIC --> MD_WRITER
    MD_WRITER --> PY_API_MD
    
    PY_API_MD --> MKDOCS_BUILD
    MKDOCS_BUILD --> SITE
```

Sources: [PythonAPI/docs/doc_gen.py:156-215](), [PythonAPI/docs/client.yml:1-10](), [PythonAPI/docs/world.yml:1-10](), [mkdocs.yml:1-10]()

---

## The doc_gen.py System

Unlike standard MkDocs sites, CARLA's Python API reference [Docs/python_api.md:1-40]() is not written manually. It is generated by `PythonAPI/docs/doc_gen.py`.

### Key Classes and Implementation

1.  **`YamlFile`**: Responsible for loading and validating the documentation source files. It ensures that every class, method, and variable has the required metadata [PythonAPI/docs/doc_gen.py:156-165]().
    -   `validate()`: Checks for empty `module_name`, `class_name`, or missing `var_name` in the input YAML files [PythonAPI/docs/doc_gen.py:165-205]().
2.  **`MarkdownFile`**: A helper class to programmatically build Markdown strings. It manages list depths, indentation, and HTML anchor generation [PythonAPI/docs/doc_gen.py:34-108]().
    -   `list_push()` / `list_pop()`: Manages nested Markdown lists [PythonAPI/docs/doc_gen.py:43-54]().
    -   `title_html()`: Generates HTML headers with specific styling for the ReadTheDocs theme [PythonAPI/docs/doc_gen.py:84-90]().
3.  **Formatting Functions**:
    -   `create_hyperlinks()`: Uses regex `QUERY` to automatically turn strings like `carla.World` into Markdown links `[carla.World](#carla.World)` [PythonAPI/docs/doc_gen.py:21-25]().
    -   `color()`: Wraps text in `<font color="...">` tags for visual distinction of methods (green), parameters (blue), and variables (orange) [PythonAPI/docs/doc_gen.py:148-149]().

### API Source Files (YAML)

The API documentation is split into several YAML files for maintainability:
- **`client.yml`**: Documentation for `carla.Client` and batch command methods [PythonAPI/docs/client.yml:7-10]().
- **`world.yml`**: Documentation for `carla.World`, `carla.WorldSettings`, and `carla.ActorList` [PythonAPI/docs/world.yml:62-110]().
- **`actor.yml`**: Documentation for the base `carla.Actor` class and its physical interaction methods like `add_impulse` [PythonAPI/docs/actor.yml:5-82]().
- **`sensor_data.yml`**: Documentation for `carla.Image`, `carla.LidarMeasurement`, and `carla.ColorConverter` [PythonAPI/docs/sensor_data.yml:5-38]().

Sources: [PythonAPI/docs/doc_gen.py:15-32](), [PythonAPI/docs/client.yml:1-10](), [PythonAPI/docs/world.yml:1-10](), [PythonAPI/docs/actor.yml:1-10]()

---

## Documentation Structure

The documentation follows a hierarchical structure defined in `mkdocs.yml`.

### MkDocs Configuration Details

| Configuration | File/Value | Description |
|--------------|------------|-------------|
| **Theme** | `readthedocs` | Standard technical documentation theme [mkdocs.yml:7](). |
| **Docs Dir** | `Docs` | The folder containing all source `.md` files [mkdocs.yml:3](). |
| **Extensions** | `admonition` | Enables `!!! note` and `!!! warning` blocks [mkdocs.yml:51-52](). |
| **Custom Assets** | `extra.css`, `extra.js` | Applied to every page for custom CARLA styling [mkdocs.yml:5-6](). |

### Navigation Groups

The documentation is organized into logical sections [mkdocs.yml:10-50]():
1.  **Getting Started**: Installation and first steps [Docs/index.md:24-30]().
2.  **CARLA Topics**: Deep dives into Actors, Maps, and Sensors [Docs/index.md:31-37]().
3.  **Resources**: The generated Python API and C++ references [Docs/index.md:38-44]().
4.  **Ecosystem**: Integrations with ROS2, Scenic, and MathWorks [Docs/index.md:45-53]().

Sources: [mkdocs.yml:1-64](), [Docs/index.md:1-60]()

---

## Documentation Standards

### Visual Admonitions
Contributors must use admonition blocks to highlight critical information, especially regarding the UE4/UE5 version split [Docs/index.md:3-4]().

```markdown
!!! note
    There are currently two different flavors of the CARLA simulator... refer to the correct version.
```

### Sensor Reference Standards
The `ref_sensors.md` file serves as the template for documenting new sensors. Every sensor must document [Docs/ref_sensors.md:22-41]():
- **Blueprint ID**: e.g., `sensor.other.collision` [Docs/ref_sensors.md:24]().
- **Output Type**: The specific `carla.SensorData` child class returned [Docs/ref_sensors.md:25]().
- **Attributes**: A table of blueprint attributes (e.g., `fov`, `image_size_x`) [Docs/ref_sensors.md:75-81]().

### Coordinate System
All sensor documentation must specify that CARLA uses the **UE coordinate system** (X-forward, Y-right, Z-up) and returns coordinates in local space [Docs/ref_sensors.md:18-19]().

Sources: [Docs/index.md:3-5](), [Docs/ref_sensors.md:1-41](), [Docs/ref_sensors.md:72-81]()

---

## Building Locally

To build and preview the documentation locally:

1.  **Install Dependencies**: Requires Python and MkDocs.
2.  **Generate API Docs**: Run the generator script to create the API reference file.
    ```bash
    cd PythonAPI/docs
    python3 doc_gen.py
    ```
3.  **Launch MkDocs**:
    ```bash
    mkdocs serve
    ```
4.  **Access Preview**: The site will be available at `http://127.0.0.1:8000`.

### Code Reference Map

```mermaid
classDiagram
    class MarkdownFile {
        +data: str
        +list_push(buf)
        +title(strongness, buf)
        +code_block(buf, language)
        +prettify_doc(doc)
    }
    class YamlFile {
        +path: str
        +data: dict
        +validate()
    }
    class doc_gen {
        +create_hyperlinks(text)
        +snipet(name, class_key)
    }
    doc_gen ..> YamlFile : parses
    doc_gen ..> MarkdownFile : writes
```

Sources: [PythonAPI/docs/doc_gen.py:34-108](), [PythonAPI/docs/doc_gen.py:156-215](), [PythonAPI/docs/doc_gen.py:24-32]()

---

# Page: Development Workflow

# Development Workflow

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/_ci-ubuntu.yml](.github/workflows/_ci-ubuntu.yml)
- [.github/workflows/ue5_dev.yml](.github/workflows/ue5_dev.yml)
- [.github/workflows/ue5_pr.yml](.github/workflows/ue5_pr.yml)
- [.travis.yml](.travis.yml)
- [Docs/cont_coding_standard.md](Docs/cont_coding_standard.md)
- [Examples/CMakeLists.txt](Examples/CMakeLists.txt)
- [Examples/CppClient/main.cpp](Examples/CppClient/main.cpp)
- [Jenkinsfile](Jenkinsfile)
- [PythonAPI/test/smoke/__init__.py](PythonAPI/test/smoke/__init__.py)
- [PythonAPI/test/smoke/test_blueprint.py](PythonAPI/test/smoke/test_blueprint.py)
- [PythonAPI/test/smoke/test_client.py](PythonAPI/test/smoke/test_client.py)
- [PythonAPI/test/smoke/test_collision_determinism.py](PythonAPI/test/smoke/test_collision_determinism.py)
- [PythonAPI/test/smoke/test_collision_sensor.py](PythonAPI/test/smoke/test_collision_sensor.py)
- [PythonAPI/test/smoke/test_determinism.py](PythonAPI/test/smoke/test_determinism.py)
- [PythonAPI/test/smoke/test_lidar.py](PythonAPI/test/smoke/test_lidar.py)
- [PythonAPI/test/smoke/test_map.py](PythonAPI/test/smoke/test_map.py)
- [PythonAPI/test/smoke/test_sensor_determinism.py](PythonAPI/test/smoke/test_sensor_determinism.py)
- [PythonAPI/test/smoke/test_sensor_tick_time.py](PythonAPI/test/smoke/test_sensor_tick_time.py)
- [PythonAPI/test/smoke/test_snapshot.py](PythonAPI/test/smoke/test_snapshot.py)
- [PythonAPI/test/smoke/test_spawnpoints.py](PythonAPI/test/smoke/test_spawnpoints.py)
- [PythonAPI/test/smoke/test_sync.py](PythonAPI/test/smoke/test_sync.py)
- [PythonAPI/test/smoke/test_vehicle_physics.py](PythonAPI/test/smoke/test_vehicle_physics.py)
- [PythonAPI/test/smoke/unittest.cfg](PythonAPI/test/smoke/unittest.cfg)
- [PythonAPI/test/smoke_test_list.txt](PythonAPI/test/smoke_test_list.txt)
- [PythonAPI/test/test_connection.py](PythonAPI/test/test_connection.py)
- [PythonAPI/test/unit/__init__.py](PythonAPI/test/unit/__init__.py)
- [PythonAPI/test/unit/test_client.py](PythonAPI/test/unit/test_client.py)
- [PythonAPI/test/unit/test_transform.py](PythonAPI/test/unit/test_transform.py)
- [PythonAPI/test/unit/test_vehicle.py](PythonAPI/test/unit/test_vehicle.py)
- [PythonAPI/test/unit/unittest.cfg](PythonAPI/test/unit/unittest.cfg)
- [Util/CARLA.sublime-project](Util/CARLA.sublime-project)
- [Util/Docker/Release.Dockerfile](Util/Docker/Release.Dockerfile)
- [Util/Tools/BuildUtilsDocker.sh](Util/Tools/BuildUtilsDocker.sh)
- [Util/Tools/Check.sh](Util/Tools/Check.sh)
- [Util/Tools/Deploy.bat](Util/Tools/Deploy.bat)
- [Util/Tools/Deploy.sh](Util/Tools/Deploy.sh)
- [Util/Tools/Environment.sh](Util/Tools/Environment.sh)
- [Util/Tools/Import.py](Util/Tools/Import.py)
- [Util/Tools/Import.sh](Util/Tools/Import.sh)

</details>



This document describes the development workflow for the CARLA simulator project, covering CI/CD pipelines, build targets, testing procedures, and the pull request workflow.

## CI/CD Pipelines

CARLA utilizes a multi-layered CI/CD strategy involving Jenkins for heavy lifting (Unreal Engine builds) and GitHub Actions/Travis for API and documentation validation.

### Jenkins Pipeline
The primary CI pipeline is defined in the `Jenkinsfile`. It targets Ubuntu 22.04 and orchestrates the full build process using CMake and Ninja [Jenkinsfile:1-7]().

```mermaid
graph TD
    subgraph "Jenkins Pipeline [Jenkinsfile]"
        Start["Start"] --> Config["Configure [cmake -G Ninja]"]
        Config --> BuildPy["Build Python API [--target package]"]
        BuildPy --> BuildCarla["Build CARLA [--target carla-unreal]"]
        BuildCarla --> Package["Package [--target package]"]
    end

    subgraph "Build Configuration [Jenkinsfile:12]"
        direction LR
        ROS["ENABLE_ROS2=ON"]
        UE["BUILD_CARLA_UNREAL=ON"]
        REL["CMAKE_BUILD_TYPE=Release"]
    end

    Config -.-> ROS
    Config -.-> UE
    Config -.-> REL
```
Sources: [Jenkinsfile:1-36]()

### Validation Workflows
In addition to the main pipeline, CARLA uses configuration files for legacy and specific validation tasks:
*   **Unit Testing**: Automated via `.travis.yml` which handles `LibCarla`, `PythonAPI`, and `examples` builds followed by `make check` [ .travis.yml:35-42]().
*   **Linting**: Static analysis for Python is performed using `pylint` for both Python 2 and Python 3 environments [ .travis.yml:46-78]().
*   **Documentation**: Validation of MkDocs and API reference generation [ .travis.yml:80-88]().

Sources: [.travis.yml:1-91]()

## Testing Procedures

CARLA maintains a rigorous testing suite categorized into Unit Tests and Smoke Tests.

### Smoke Tests
Smoke tests are located in `PythonAPI/test/smoke/` and validate high-level system integration, including physics, sensor determinism, and synchronous mode behavior.

| Test File | Target Subsystem | Key Classes/Functions |
|-----------|------------------|-----------------------|
| `test_vehicle_physics.py` | Vehicle Physics | `TestApplyVehiclePhysics`, `change_physics_control` [PythonAPI/test/smoke/test_vehicle_physics.py:66-100]() |
| `test_sync.py` | Synchronous Mode | `TestSynchronousMode`, `world.tick()` [PythonAPI/test/smoke/test_sync.py:22-49]() |
| `test_sensor_determinism.py` | Sensor Data | `Scenario.run_simulation`, `add_lidar_snapshot` [PythonAPI/test/smoke/test_sensor_determinism.py:130-158]() |
| `test_spawnpoints.py` | Map/Actor Spawning | `TestSpawnpoints.test_spawn_points` [PythonAPI/test/smoke/test_spawnpoints.py:13-15]() |

### Test Execution Flow
Tests typically inherit from `SmokeTest` or `SyncSmokeTest` to ensure a clean environment (usually `Town03`) and consistent world settings [PythonAPI/test/smoke/__init__.py:26-65]().

```mermaid
sequenceDiagram
    participant T as Test Runner
    participant C as carla.Client
    participant W as carla.World
    
    T->>C: Connect (localhost, 3654)
    C->>W: get_world()
    Note over T,W: SyncSmokeTest.setUp() [PythonAPI/test/smoke/__init__.py:50]
    T->>W: apply_settings(synchronous_mode=True)
    T->>W: tick()
    Note over T,W: Run Test Logic
    T->>W: destroy_actors() / reload_world()
    Note over T,W: SmokeTest.tearDown() [PythonAPI/test/smoke/__init__.py:34]
```
Sources: [PythonAPI/test/smoke/__init__.py:1-65](), [PythonAPI/test/smoke_test_list.txt:1]()

## Build Targets and Configuration

The CMake-based build system provides specific targets for different development needs.

| Target | Description | Source |
|--------|-------------|--------|
| `carla-unreal` | Builds the Unreal Engine integration and project | [Jenkinsfile:24]() |
| `package` | Packages the Python API (eggs/wheels) and the simulator distribution | [Jenkinsfile:18-30]() |
| `carla-example-client` | Builds the C++ reference client | [Examples/CMakeLists.txt:30-35]() |

### C++ Example Client Data Flow
The `carla-example-client` demonstrates how to link against `carla-client` to interact with the simulator.

```mermaid
graph LR
    subgraph "Example Client [Examples/CMakeLists.txt]"
        SRC["main.cpp"] --> EXE["carla-example-client"]
    end
    
    subgraph "Dependencies"
        LIB["carla-client"]
    end
    
    EXE -- "target_link_libraries" --> LIB
```
Sources: [Examples/CMakeLists.txt:1-42](), [Jenkinsfile:12]()

## Pull Request Workflow

1.  **Environment Setup**: Developers should use the provided `Util/Docker/Release.Dockerfile` or local scripts to ensure a consistent environment [Util/Docker/Release.Dockerfile:1-28]().
2.  **Implementation**: Adhere to the standards defined in `Docs/cont_coding_standard.md`.
3.  **Validation**:
    *   Run `pylint` on all Python scripts [ .travis.yml:60]().
    *   Execute the smoke test suite listed in `PythonAPI/test/smoke_test_list.txt` [PythonAPI/test/smoke_test_list.txt:1]().
4.  **Submission**: Pull requests trigger the `Jenkinsfile` pipeline. A successful build of the `carla-unreal` and `package` targets is required for merging [Jenkinsfile:21-32]().

Sources: [Util/Docker/Release.Dockerfile:1-28](), [Jenkinsfile:1-36](), [PythonAPI/test/smoke_test_list.txt:1]()

---

# Page: Coding Standards

# Coding Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.travis.yml](.travis.yml)
- [CHANGELOG.md](CHANGELOG.md)
- [Docs/cont_coding_standard.md](Docs/cont_coding_standard.md)
- [Docs/download.md](Docs/download.md)
- [Examples/CMakeLists.txt](Examples/CMakeLists.txt)
- [Jenkinsfile](Jenkinsfile)
- [Util/CARLA.sublime-project](Util/CARLA.sublime-project)
- [Util/ContentVersions.txt](Util/ContentVersions.txt)

</details>



This page defines the coding conventions and style requirements for CARLA development. These standards are enforced through automated tooling in the CI/CD pipeline and apply to all contributions to ensure consistency across the C++, Python, and Unreal Engine components of the simulator.

---

## Code Organization

### Module Structure

| Module | Location | Language | Purpose |
|--------|----------|----------|---------|
| **LibCarla** | `LibCarla/source/carla/` | C++ | Main C++ library containing both client and server logic. |
| **Python API** | `PythonAPI/carla/` | C++ / Python | Boost.Python bindings and high-level Python interface. |
| **Unreal Plugin** | `Unreal/CarlaUnreal/Plugins/Carla/` | C++ (UE5) | The core simulator logic integrated into Unreal Engine 5.5. |
| **Examples** | `PythonAPI/examples/` | Python | Reference implementations for users. |
| **Build System** | `CMake/` | CMake | The unified CMake-based build system. |

**Key Directories and Exclusions:**
The project structure uses specific exclusion patterns to maintain a clean workspace, particularly avoiding build artifacts like `Binaries`, `Build`, `Intermediate`, and `DerivedDataCache` [Util/CARLA.sublime-project:34-40]().

**Sources:** [Util/CARLA.sublime-project:26-49](), [CHANGELOG.md:15-36]()

---

## C++ Coding Standards

### General Requirements
*   **Indentation:** Use spaces, not tabs [Docs/cont_coding_standard.md:10]().
*   **Line Length:** Comments should not exceed 80 columns. Code may exceed this limit slightly if it improves clarity [Docs/cont_coding_standard.md:29-30]().
*   **Warnings:** Compilation must be clean. The standard flags are `clang++-8 -Wall -Wextra -std=C++14 -Wno-missing-braces` [Docs/cont_coding_standard.md:31-32](). Recent updates have specifically addressed signed/unsigned conversions and pessimizing moves [CHANGELOG.md:4]().
*   **Exceptions:** The use of `throw` is forbidden; use `carla::throw_exception` instead [Docs/cont_coding_standard.md:33](). `try-catch` blocks in server-side code must be wrapped in `#ifndef LIBCARLA_NO_EXCEPTIONS` [Docs/cont_coding_standard.md:38-39]().

### Style Guides by Component
*   **Unreal C++:** Code within `CarlaUnreal` and the Carla plugin follows the **Unreal Engine Coding Standard**, with the exception of using spaces instead of tabs [Docs/cont_coding_standard.md:34-36]().
*   **LibCarla:** Uses a variation of the **Google C++ Style Guide** [Docs/cont_coding_standard.md:37]().

### Naming Conventions (UE5 Context)
In the Unreal Engine context, the following prefixes are mandatory:
*   `A` for Actors (e.g., `ACarlaGameModeBase`).
*   `U` for UObjects.
*   `F` for plain C++ structs.
*   `E` for Enums.

**Sources:** [Docs/cont_coding_standard.md:1-43](), [CHANGELOG.md:4-6]()

---

## Python Coding Standards

### PEP 8 and Formatting
*   **Compliance:** Python code must follow the **PEP 8** style guide [Docs/cont_coding_standard.md:20]().
*   **Line Length:** Comments are limited to 80 columns; code is limited to 120 columns [Docs/cont_coding_standard.md:16]().
*   **Compatibility:** Code must be compatible with Python 3.8 through 3.12. Support for Python 2.7 and 3.7 has been dropped in recent versions [CHANGELOG.md:60-61](), [Docs/cont_coding_standard.md:17]().

### Static Analysis (Pylint)
Pylint is used to enforce quality. No errors or warnings are allowed, except for specific external libraries like `numpy` or `pygame` as defined in the project's `.pylintrc` [Docs/cont_coding_standard.md:18-19]().

**CI Pylint Execution:**
The CI pipeline runs Pylint with specific flags to ignore Refactoring (R) and Convention (C) reports while strictly enforcing others [Jenkinsfile:1-36](), [.travis.yml:78]().

```bash
# Example CI check command
pylint --disable=R,C --rcfile=PythonAPI/.pylintrc PythonAPI/**/*.py
```

**Sources:** [Docs/cont_coding_standard.md:14-22](), [.travis.yml:62-79](), [CHANGELOG.md:60-61]()

---

## Build System Standards

CARLA has migrated to a **CMake-based build system** [CHANGELOG.md:36]().

### CMake Targets and Naming
The build system defines specific targets for different components of the simulator:

| Target Name | Description |
|-------------|-------------|
| `carla-unreal` | Builds the Unreal Engine 5 simulator [Jenkinsfile:24](). |
| `package` | Packages the Python API and simulator for distribution [Jenkinsfile:18-30](). |
| `carla-client` | The C++ client library used by external applications [Examples/CMakeLists.txt:39](). |
| `carla-example-client` | Reference C++ implementation [Examples/CMakeLists.txt:31](). |

### Build System Flow
The following diagram illustrates how the build system connects high-level targets to their respective code entities.

**Build Target Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        BuildCmd["Build Command"]
        DistPkg["Distribution Package"]
    end

    subgraph "Code Entity Space"
        Target_Unreal["carla-unreal"]
        Target_Pkg["package"]
        Target_Client["carla-client"]
        
        Script_Jenkins["Jenkinsfile"]
        Script_CMake["CMakeLists.txt"]
    end

    BuildCmd --> Script_Jenkins
    Script_Jenkins -->|"cmake --build"| Target_Unreal
    Script_Jenkins -->|"cmake --build"| Target_Pkg
    Target_Pkg --> Target_Client
    Target_Client -->|"target_link_libraries"| Script_CMake
```

**Sources:** [Jenkinsfile:9-32](), [Examples/CMakeLists.txt:8-40](), [CHANGELOG.md:36]()

---

## Documentation Standards

### Markdown and MkDocs
*   **Format:** Documentation is written in Markdown and built using **MkDocs** [.travis.yml:87]().
*   **Reference Generation:** The Python API reference is automatically generated. Contributors must run `make PythonAPI.docs` to update the reference if the API changes [.travis.yml:85-86]().

### Technical Diagrams
Technical diagrams should bridge the gap between abstract concepts and specific code identifiers.

**Simulation Data Flow (Client-Server)**
```mermaid
graph LR
    subgraph "Client Space (Python/C++)"
        PythonAPI["PythonAPI/carla"]
        CppClient["carla-client"]
    end

    subgraph "Server Space (UE5)"
        Plugin["Unreal/CarlaUnreal/Plugins/Carla"]
        Chaos["Chaos Physics"]
    end

    PythonAPI -->|"Boost.Python"| CppClient
    CppClient -->|"RPC/Streaming"| Plugin
    Plugin -->|"UE5 Foundation"| Chaos
```

**Sources:** [CHANGELOG.md:15-19](), [.travis.yml:80-88](), [Docs/cont_coding_standard.md:1-43]()

---

## Quality Assurance and CI/CD

### Automated Testing
CARLA uses a multi-stage CI pipeline (Jenkins and GitHub Actions) to validate standards:
1.  **Configure:** Sets up CMake with the appropriate toolchain (e.g., `LinuxToolchain.cmake`) [Jenkinsfile:12]().
2.  **Linting:** Runs Pylint on Python 3 environments [.travis.yml:78]().
3.  **Unit Tests:** Executed via `make check` with GTest filters [Util/CARLA.sublime-project:178-210](), [.travis.yml:42]().
4.  **Documentation Check:** Ensures the Python API reference matches the current code state [.travis.yml:86]().

### Versioning
*   **Software Version:** Follows semantic versioning (Current: `0.10.0`) [CHANGELOG.md:13]().
*   **Content Version:** Large assets are tracked via `Util/ContentVersions.txt` and downloaded from AWS or Google Drive [Util/ContentVersions.txt:1-41]().

**Sources:** [Jenkinsfile:1-36](), [.travis.yml:11-88](), [Util/ContentVersions.txt:1-42](), [CHANGELOG.md:1-15]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [CHANGELOG.md](CHANGELOG.md)
- [CMake/Common.cmake](CMake/Common.cmake)
- [CMake/Dependencies.cmake](CMake/Dependencies.cmake)
- [CMake/Options.cmake](CMake/Options.cmake)
- [CMake/Util.cmake](CMake/Util.cmake)
- [CMakeLists.txt](CMakeLists.txt)
- [Docs/bp_library.md](Docs/bp_library.md)
- [Docs/download.md](Docs/download.md)
- [Docs/img/rendering_quality_epic.jpg](Docs/img/rendering_quality_epic.jpg)
- [Docs/img/rendering_quality_low.jpg](Docs/img/rendering_quality_low.jpg)
- [Docs/python_api.md](Docs/python_api.md)
- [Docs/ref_sensors.md](Docs/ref_sensors.md)
- [LibCarla/CMakeLists.txt](LibCarla/CMakeLists.txt)
- [LibCarla/source/carla/road/Junction.h](LibCarla/source/carla/road/Junction.h)
- [LibCarla/source/carla/road/Lane.cpp](LibCarla/source/carla/road/Lane.cpp)
- [LibCarla/source/carla/road/Lane.h](LibCarla/source/carla/road/Lane.h)
- [LibCarla/source/carla/road/LaneSection.cpp](LibCarla/source/carla/road/LaneSection.cpp)
- [LibCarla/source/carla/road/LaneSection.h](LibCarla/source/carla/road/LaneSection.h)
- [LibCarla/source/carla/road/Map.cpp](LibCarla/source/carla/road/Map.cpp)
- [LibCarla/source/carla/road/Map.h](LibCarla/source/carla/road/Map.h)
- [LibCarla/source/carla/road/MapBuilder.cpp](LibCarla/source/carla/road/MapBuilder.cpp)
- [LibCarla/source/carla/road/MapBuilder.h](LibCarla/source/carla/road/MapBuilder.h)
- [LibCarla/source/carla/road/MapData.cpp](LibCarla/source/carla/road/MapData.cpp)
- [LibCarla/source/carla/road/MapData.h](LibCarla/source/carla/road/MapData.h)
- [LibCarla/source/carla/road/Road.cpp](LibCarla/source/carla/road/Road.cpp)
- [LibCarla/source/carla/road/Road.h](LibCarla/source/carla/road/Road.h)
- [LibCarla/source/carla/rpc/VehiclePhysicsControl.h](LibCarla/source/carla/rpc/VehiclePhysicsControl.h)
- [LibCarla/source/carla/rpc/WheelPhysicsControl.h](LibCarla/source/carla/rpc/WheelPhysicsControl.h)
- [LibCarla/source/carla/trafficmanager/ALSM.cpp](LibCarla/source/carla/trafficmanager/ALSM.cpp)
- [LibCarla/source/carla/trafficmanager/ALSM.h](LibCarla/source/carla/trafficmanager/ALSM.h)
- [LibCarla/source/carla/trafficmanager/Constants.h](LibCarla/source/carla/trafficmanager/Constants.h)
- [LibCarla/source/carla/trafficmanager/DataStructures.h](LibCarla/source/carla/trafficmanager/DataStructures.h)
- [LibCarla/source/carla/trafficmanager/InMemoryMap.cpp](LibCarla/source/carla/trafficmanager/InMemoryMap.cpp)
- [LibCarla/source/carla/trafficmanager/InMemoryMap.h](LibCarla/source/carla/trafficmanager/InMemoryMap.h)
- [LibCarla/source/carla/trafficmanager/MotionPlanStage.cpp](LibCarla/source/carla/trafficmanager/MotionPlanStage.cpp)
- [LibCarla/source/carla/trafficmanager/MotionPlanStage.h](LibCarla/source/carla/trafficmanager/MotionPlanStage.h)
- [LibCarla/source/carla/trafficmanager/PIDController.h](LibCarla/source/carla/trafficmanager/PIDController.h)
- [LibCarla/source/carla/trafficmanager/SimpleWaypoint.cpp](LibCarla/source/carla/trafficmanager/SimpleWaypoint.cpp)
- [LibCarla/source/carla/trafficmanager/SimpleWaypoint.h](LibCarla/source/carla/trafficmanager/SimpleWaypoint.h)
- [PythonAPI/CMakeLists.txt](PythonAPI/CMakeLists.txt)
- [PythonAPI/carla/CMakeLists.txt.in](PythonAPI/carla/CMakeLists.txt.in)
- [PythonAPI/carla/include/PythonAPI.h](PythonAPI/carla/include/PythonAPI.h)
- [PythonAPI/carla/src/Control.cpp](PythonAPI/carla/src/Control.cpp)
- [PythonAPI/docs/actor.yml](PythonAPI/docs/actor.yml)
- [PythonAPI/docs/blueprint.yml](PythonAPI/docs/blueprint.yml)
- [PythonAPI/docs/bp_doc_gen.py](PythonAPI/docs/bp_doc_gen.py)
- [PythonAPI/docs/client.yml](PythonAPI/docs/client.yml)
- [PythonAPI/docs/commands.yml](PythonAPI/docs/commands.yml)
- [PythonAPI/docs/control.yml](PythonAPI/docs/control.yml)
- [PythonAPI/docs/doc_gen.py](PythonAPI/docs/doc_gen.py)
- [PythonAPI/docs/geom.yml](PythonAPI/docs/geom.yml)
- [PythonAPI/docs/map.yml](PythonAPI/docs/map.yml)
- [PythonAPI/docs/sensor.yml](PythonAPI/docs/sensor.yml)
- [PythonAPI/docs/sensor_data.yml](PythonAPI/docs/sensor_data.yml)
- [PythonAPI/docs/snapshot.yml](PythonAPI/docs/snapshot.yml)
- [PythonAPI/docs/weather.yml](PythonAPI/docs/weather.yml)
- [PythonAPI/docs/world.yml](PythonAPI/docs/world.yml)
- [Ros2Native/CMakeLists.txt](Ros2Native/CMakeLists.txt)
- [Ros2Native/LibCarlaRos2Native/CMakeLists.txt](Ros2Native/LibCarlaRos2Native/CMakeLists.txt)
- [Unreal/CMakeLists.txt](Unreal/CMakeLists.txt)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorder.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderPhysicsControl.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Recorder/CarlaRecorderQuery.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.cpp)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/CarlaWheeledVehicle.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/VehiclePhysicsControl.h)
- [Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/WheelPhysicsControl.h](Unreal/CarlaUnreal/Plugins/Carla/Source/Carla/Vehicle/WheelPhysicsControl.h)
- [Util/ContentVersions.txt](Util/ContentVersions.txt)

</details>



This glossary defines codebase-specific terms, abbreviations, and domain concepts used throughout the CARLA simulator. It serves as a technical reference for onboarding engineers to navigate the relationship between high-level simulation concepts and their implementation in the C++ and Python layers.

## Core Simulation Concepts

### Actor
An **Actor** is the fundamental base entity in CARLA. Anything that moves or plays a role in the simulation—vehicles, pedestrians (walkers), sensors, traffic lights, and traffic signs—is an `Actor`.
*   **Implementation:** Defined in C++ as `carla::client::Actor` and exposed to Python as `carla.Actor` [Docs/python_api.md:38-39]().
*   **Lifecycle:** Actors are spawned via `carla.World` using a `carla.ActorBlueprint` [Docs/python_api.md:39-40]().
*   **State:** Actors can be `Active`, `Dormant` (for optimization in large maps), or `Invalid` [Docs/python_api.md:58-59]().

### Blueprint
A **Blueprint** is a "recipe" or template used to spawn actors. It contains attributes like vehicle model, color, or sensor resolution.
*   **Implementation:** `carla.ActorBlueprint` [Docs/python_api.md:39-40]().
*   **Library:** All available templates are stored in the `carla.BlueprintLibrary` [Docs/python_api.md:39-40]().

### Episode
A single session of a simulation. An episode begins when a map is loaded and ends when the map is changed or reloaded.
*   **Code Pointer:** `carla.Client.load_world()` starts a new episode [PythonAPI/docs/client.yml:85-107]().
*   **ID Persistence:** Actor IDs are unique within a given episode [Docs/python_api.md:44-45]().

### Synchronous Mode
A simulation mode where the server waits for a "tick" signal from the client before advancing the simulation clock by `fixed_delta_seconds`.
*   **Implementation:** Configured via `carla.WorldSettings.synchronous_mode` [PythonAPI/docs/world.yml:113-116]().

---

## Road and Map Infrastructure

### OpenDRIVE (XODR)
An open standard file format (.xodr) for describing road topologies. CARLA uses OpenDRIVE as the ground truth for its road network.
*   **Processing:** The `carla::road::MapBuilder` parses XODR data to construct the internal `Map` object [LibCarla/source/carla/road/MapBuilder.cpp:8-22]().
*   **Generation:** CARLA can generate 3D meshes and road logic directly from an OpenDRIVE string [PythonAPI/docs/client.yml:63-81]().

### Waypoint
A 3D directed point located in a specific lane, used for navigation. Waypoints provide metadata about the road, such as lane width, type, and orientation.
*   **Implementation:** `carla::road::element::Waypoint` [LibCarla/source/carla/road/Map.h:15-15]().
*   **Logic:** `GetNext(distance)` returns waypoints further down the lane [LibCarla/source/carla/road/Map.cpp:197-198]().

### Junction
An area where multiple roads meet and lanes transition between them.
*   **Implementation:** `carla::road::Junction` [LibCarla/source/carla/road/Map.h:148-150]().
*   **Conflicts:** The system can compute overlapping paths within junctions using `ComputeJunctionConflicts` [LibCarla/source/carla/road/Map.cpp:66-67]().

### Map Hierarchy Diagram
This diagram bridges the natural language concepts of a "Map" to the specific classes found in `LibCarla/source/carla/road/`.

Map Entity Space Mapping
```mermaid
graph TD
    subgraph "Natural Language"
        A["Map"]
        B["Road Segment"]
        C["Lane"]
        D["Intersection"]
    end

    subgraph "Code Entity Space (LibCarla)"
        A1["carla::road::Map"]
        B1["carla::road::Road"]
        C1["carla::road::Lane"]
        D1["carla::road::Junction"]
        E1["carla::road::MapBuilder"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    
    E1 -- "Builds" --> A1
    A1 -- "Contains" --> B1
    B1 -- "Contains" --> C1
    A1 -- "Manages" --> D1
```
Sources: [LibCarla/source/carla/road/Map.h:29-32](), [LibCarla/source/carla/road/Road.h:20-25](), [LibCarla/source/carla/road/MapBuilder.h:20-23]().

---

## Technical Jargon & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **TM** | **Traffic Manager**: An agent-based system that controls NPC vehicles to simulate realistic traffic. | `carla::trafficmanager` |
| **RPC** | **Remote Procedure Call**: The protocol used for client-to-server command communication (via `RPCLib`). | [PythonAPI/docs/client.yml:10-11]() |
| **GBC** | **Geo-Boundary Check**: Used in large maps to handle tile streaming and actor dormancy. | [PythonAPI/docs/world.yml:147-154]() |
| **Substepping** | Dividing a single physics step into multiple smaller delta-time updates for increased stability. | [PythonAPI/docs/world.yml:125-133]() |
| **Nanite** | Unreal Engine 5's virtualized geometry system, used for high-detail assets in Town 10. | [CHANGELOG.md:15-16]() |
| **Lumen** | Unreal Engine 5's dynamic global illumination system. | [CHANGELOG.md:17-17]() |

---

## Sensor Subsystem

### Sensor Data Streaming
Sensors (RGB Cameras, LiDAR, etc.) produce data on the server that is serialized and streamed to the client.
*   **Listen Callback:** Clients subscribe to sensor data using `sensor.listen(callback)` [Docs/python_api.md:1-2]().
*   **Coordinate System:** CARLA uses the Unreal coordinate system: **X-forward**, **Y-right**, **Z-up** [Docs/ref_sensors.md:18-19]().

### Sensor Data Flow Diagram
This diagram maps the flow of data from the Unreal Engine sensor component to the Python API.

Sensor Data Pipeline
```mermaid
graph LR
    subgraph "Server Space (Unreal Engine)"
        US["ASensor"]
        SD["SensorData Serialization"]
    end

    subgraph "Communication Layer"
        STR["Data Stream"]
    end

    subgraph "Client Space (Python API)"
        CB["Callback Function"]
        PYD["carla.SensorData"]
    end

    US -- "Capture" --> SD
    SD -- "Serialize" --> STR
    STR -- "TCP/UDP" --> CB
    CB -- "Wraps" --> PYD
```
Sources: [Docs/ref_sensors.md:47-50](), [PythonAPI/docs/client.yml:10-11]().

---

## Build System Terms

### carla-unreal
The CMake target responsible for compiling the Unreal Engine plugin and project.
*   **Definition:** [Unreal/CMakeLists.txt:1-9]()
*   **Dependencies:** Includes `carla-server`, `boost`, `rpc`, and `sqlite3` [Unreal/CMakeLists.txt:70-82]().

### ContentVersions.txt
A configuration file that tracks the IDs for downloading CARLA's binary assets (maps, vehicle meshes) from AWS S3 or Google Drive.
*   **Location:** [Util/ContentVersions.txt:1-42]()

### LibCarla
The core C++ library that contains the road logic, client-server communication, and sensor serialization. It is shared between the Unreal Engine plugin and the Python API.
*   **Definition:** [LibCarla/CMakeLists.txt:87-89]()

Sources: [CHANGELOG.md:1-60](), [Docs/python_api.md:1-61](), [LibCarla/source/carla/road/Map.cpp:1-200](), [Unreal/CMakeLists.txt:1-100](), [LibCarla/source/carla/road/MapBuilder.cpp:1-100](), [CMakeLists.txt:1-50]().