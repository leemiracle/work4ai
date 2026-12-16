<!-- source: DeepWiki mcp.deepwiki.com · repo carla-simulator/carla · page 1 Overview · fetched 2026-11-19 -->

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

