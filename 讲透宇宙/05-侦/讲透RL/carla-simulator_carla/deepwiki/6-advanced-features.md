<!-- source: DeepWiki mcp.deepwiki.com · repo carla-simulator/carla · page 6 Advanced Features · fetched 2026-11-13 -->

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

