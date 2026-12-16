# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [documentation/README.md](documentation/README.md)
- [documentation/source/index.rst](documentation/source/index.rst)
- [documentation/source/install.rst](documentation/source/install.rst)
- [documentation/source/simgen_render.ipynb](documentation/source/simgen_render.ipynb)
- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/draw.py](metadrive/engine/core/draw.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/examples/point_cloud_lidar.py](metadrive/examples/point_cloud_lidar.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)

</details>



MetaDrive is an open-source driving simulator designed for autonomous driving research, providing a flexible platform for reinforcement learning, imitation learning, and algorithm testing. The simulator enables researchers to train and evaluate driving policies in diverse, controllable environments.

## Key Features

MetaDrive provides three core capabilities that distinguish it for AI research:

- **Compositional**: Supports infinite procedurally-generated scenarios via `MetaDriveEnv` or real-world dataset replay via `ScenarioEnv` (Waymo, nuScenes)
- **Lightweight**: Runs at 1000+ FPS on standard hardware, with easy installation on Linux/Windows/macOS
- **Realistic**: Accurate physics simulation (Bullet engine) with multi-sensor support: LiDAR, RGB/Depth/Semantic cameras, and top-down rendering

Sources: [README.md:7-40](), [README.md:35-40]()

## High-Level Architecture

MetaDrive follows a layered architecture with three main components: the **Environment Layer** (Gymnasium API), the **Engine Core** (simulation orchestration), and the **Manager System** (specialized subsystems).

**System Architecture Diagram**

```mermaid
graph TB
    subgraph "User Interface"
        User[User/Researcher]
        GymAPI["Gymnasium API<br/>step() / reset()"]
    end
    
    subgraph "Environment Layer"
        BaseEnv["BaseEnv<br/>metadrive/envs/base_env.py"]
        MetaDriveEnv["MetaDriveEnv<br/>Procedural Generation"]
        ScenarioEnv["ScenarioEnv<br/>Dataset Replay"]
        MultiAgentEnv["Multi-Agent Envs<br/>MARL Support"]
    end
    
    subgraph "Engine Core"
        BaseEngine["BaseEngine<br/>metadrive/engine/base_engine.py"]
        EngineCore["EngineCore<br/>Panda3D Integration"]
        PhysicsWorld["PhysicsWorld<br/>Bullet Physics"]
    end
    
    subgraph "Manager System"
        VehicleAgentManager["VehicleAgentManager<br/>Agent Lifecycle"]
        MapManager["MapManager<br/>PGMapManager / ScenarioMapManager"]
        TrafficManager["TrafficManager<br/>PGTrafficManager / ScenarioTrafficManager"]
        ScenarioDataManager["ScenarioDataManager<br/>Dataset Loading"]
    end
    
    subgraph "Object System"
        BaseVehicle["BaseVehicle<br/>metadrive/component/vehicle/"]
        BaseObject["BaseObject<br/>Entity Base Class"]
        Sensors["Sensors<br/>RGB/Depth/Semantic/LiDAR"]
    end
    
    User --> GymAPI
    GymAPI --> BaseEnv
    BaseEnv --> MetaDriveEnv
    BaseEnv --> ScenarioEnv
    BaseEnv --> MultiAgentEnv
    
    MetaDriveEnv --> BaseEngine
    ScenarioEnv --> BaseEngine
    MultiAgentEnv --> BaseEngine
    
    BaseEngine --> EngineCore
    EngineCore --> PhysicsWorld
    
    BaseEngine --> VehicleAgentManager
    BaseEngine --> MapManager
    BaseEngine --> TrafficManager
    BaseEngine --> ScenarioDataManager
    
    VehicleAgentManager --> BaseVehicle
    BaseVehicle --> Sensors
    BaseVehicle --> BaseObject
```

Sources: [metadrive/envs/base_env.py:279-286](), [metadrive/engine/base_engine.py:41-96](), [metadrive/component/vehicle/base_vehicle.py:64-196]()

## Three Main Environment Families

MetaDrive provides three environment families, each optimized for different research scenarios:

| Environment Family | Class Name | Map Source | Traffic Source | Use Case |
|-------------------|-----------|------------|----------------|----------|
| **Procedural** | `MetaDriveEnv` | `PGMapManager` (procedural) | `PGTrafficManager` (IDM) | Generalization research with infinite random scenarios |
| **Scenario-Based** | `ScenarioEnv` | `ScenarioMapManager` (dataset) | `ScenarioTrafficManager` (replay) | Sim-to-real transfer with Waymo/nuScenes data |
| **Multi-Agent** | `MultiAgentMetaDrive` | Configurable | Configurable | MARL research with multiple controllable agents |

**Environment Family Diagram**

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>metadrive/envs/base_env.py"]
    
    subgraph "Procedural Family"
        MetaDriveEnv["MetaDriveEnv<br/>Random Map Generation"]
        SafeMetaDriveEnv["SafeMetaDriveEnv<br/>+ Cost Tracking"]
        TopDownMetaDrive["TopDownMetaDrive<br/>+ Multi-channel Obs"]
    end
    
    subgraph "Scenario Family"
        ScenarioEnv["ScenarioEnv<br/>Dataset Replay"]
        ScenarioWaypointEnv["ScenarioWaypointEnv<br/>+ Waypoint Following"]
    end
    
    subgraph "Multi-Agent Family"
        MultiAgentMetaDrive["MultiAgentMetaDrive<br/>Base MARL"]
        MARoundabout["MultiAgentRoundabout<br/>Fixed Topology"]
        MAIntersection["MultiAgentIntersection<br/>Fixed Topology"]
        MATollgate["MultiAgentTollgate<br/>Custom Rewards"]
    end
    
    BaseEnv --> MetaDriveEnv
    BaseEnv --> ScenarioEnv
    BaseEnv --> MultiAgentMetaDrive
    
    MetaDriveEnv --> SafeMetaDriveEnv
    MetaDriveEnv --> TopDownMetaDrive
    
    ScenarioEnv --> ScenarioWaypointEnv
    
    MultiAgentMetaDrive --> MARoundabout
    MultiAgentMetaDrive --> MAIntersection
    MultiAgentMetaDrive --> MATollgate
```

Sources: [metadrive/envs/base_env.py:279](), [README.md:66-85]()

## Simulation Loop and Step Pipeline

The simulation follows a three-phase execution model coordinated by `BaseEngine`. Each phase calls corresponding methods on all registered managers in priority order.

**Step Pipeline Diagram**

```mermaid
sequenceDiagram
    participant User
    participant BaseEnv
    participant BaseEngine
    participant Manager1
    participant PhysicsWorld
    participant Manager2
    
    User->>BaseEnv: step(actions)
    BaseEnv->>BaseEnv: _preprocess_actions()
    BaseEnv->>BaseEngine: before_step(actions)
    
    Note over BaseEngine,Manager2: Phase 1: before_step()
    BaseEngine->>Manager1: before_step()
    BaseEngine->>Manager2: before_step()
    
    Note over BaseEngine,PhysicsWorld: Phase 2: Physics Simulation
    loop decision_repeat times (default: 5)
        BaseEngine->>PhysicsWorld: doPhysics(dt)
    end
    
    Note over BaseEngine,Manager2: Phase 3: after_step()
    BaseEngine->>Manager1: after_step()
    BaseEngine->>Manager2: after_step()
    
    BaseEnv->>BaseEnv: reward_function(agent_id)
    BaseEnv->>BaseEnv: done_function(agent_id)
    BaseEnv->>BaseEnv: cost_function(agent_id)
    
    BaseEnv->>User: (obs, reward, terminated, truncated, info)
```

The `decision_repeat` config (default: 5) determines how many physics substeps occur per environment step, with `physics_world_step_size` set to 0.02s by default.

Sources: [metadrive/envs/base_env.py:435-473](), [metadrive/engine/base_engine.py:416-493](), [metadrive/constants.py:189-191]()

## Manager System Overview

MetaDrive uses a manager-based architecture where each manager handles a specific subsystem. Managers are registered with `BaseEngine` and execute in priority order during each simulation phase.

**Core Managers**

| Manager Class | Priority | Responsibility | Used In |
|--------------|----------|----------------|---------|
| `VehicleAgentManager` | High | Agent lifecycle, policy execution | All environments |
| `PGMapManager` | Medium | Procedural map generation | `MetaDriveEnv` family |
| `ScenarioMapManager` | Medium | Scenario map loading | `ScenarioEnv` family |
| `PGTrafficManager` | Medium | IDM traffic spawning | `MetaDriveEnv` family |
| `ScenarioTrafficManager` | Medium | Replay traffic from dataset | `ScenarioEnv` family |
| `ScenarioDataManager` | Low | Dataset file I/O, lazy loading | `ScenarioEnv` family |
| `RecordManager` | Lowest | Episode recording | When `record_episode=True` |
| `ReplayManager` | Lowest | Episode replay | When `replay_episode` is set |

Each manager implements lifecycle methods:
- `before_reset()`: Pre-reset cleanup
- `reset()`: Initialize objects for new episode  
- `after_reset()`: Post-reset setup
- `before_step()`: Pre-physics decision making
- `step()`: Called during physics loop
- `after_step()`: Post-physics state updates

For detailed manager documentation, see page 3.4.

Sources: [metadrive/engine/base_engine.py:64-66](), [metadrive/envs/base_env.py:770-783]()

## Object and Policy System

Physical entities in MetaDrive inherit from `BaseObject`, which provides integration with the Bullet physics engine (via `BulletBodyNode`) and Panda3D rendering (via `NodePath`).

**Object Hierarchy**

```mermaid
graph TB
    BaseObject["BaseObject<br/>metadrive/base_class/base_object.py"]
    
    BaseVehicle["BaseVehicle<br/>metadrive/component/vehicle/base_vehicle.py"]
    DefaultVehicle["DefaultVehicle<br/>Predefined dimensions"]
    
    TrafficParticipants["Traffic Participants"]
    Pedestrian["Pedestrian<br/>Animated models"]
    Cyclist["Cyclist<br/>Bike + rider"]
    
    StaticObjects["Static Objects"]
    TrafficCone["TrafficCone"]
    TrafficBarrier["TrafficBarrier"]
    
    BaseObject --> BaseVehicle
    BaseObject --> TrafficParticipants
    BaseObject --> StaticObjects
    
    BaseVehicle --> DefaultVehicle
    
    TrafficParticipants --> Pedestrian
    TrafficParticipants --> Cyclist
    
    StaticObjects --> TrafficCone
    StaticObjects --> TrafficBarrier
```

**Policy System**: Policies control object behavior by generating actions. The `BaseEngine` maintains a mapping from object IDs to policy instances via `_object_policies` dict.

Key policy classes:
- `IDMPolicy`: Intelligent Driver Model with lane changing logic
- `ReplayEgoCarPolicy`: Replays recorded SDC trajectories
- `ReplayTrafficParticipantPolicy`: Replays recorded traffic vehicles
- `ManualControlPolicy`: Keyboard/wheel/controller input
- `TakeoverPolicy`: Human override for RL agents

For detailed policy documentation, see page 9.

Sources: [metadrive/component/vehicle/base_vehicle.py:64-196](), [metadrive/engine/base_engine.py:98-124]()

## Sensor and Observation System

MetaDrive provides multi-sensor perception through the `sensors` config and observation classes. Sensors are created by `EngineCore` and mounted on vehicles or fixed positions.

**Sensor Configuration**

Sensors are specified in the config as `(SensorClass, *args)` tuples:

```python
env = MetaDriveEnv({
    "sensors": {
        "rgb_camera": (RGBCamera, 800, 600),      # (Class, width, height)
        "depth_camera": (DepthCamera, 800, 600),
        "semantic_camera": (SemanticCamera, 800, 600),
        "lidar": (Lidar, 240, 50),                # (Class, num_lasers, distance)
    }
})
```

**Observation Classes**: Observations are collected by classes inheriting from `BaseObservation`:

| Class | Module | Purpose |
|-------|--------|---------|
| `LidarStateObservation` | `metadrive.obs.state_obs` | LiDAR + vehicle state (default) |
| `ImageStateObservation` | `metadrive.obs.image_obs` | Camera images + vehicle state |
| `TopDownObservation` | `metadrive.obs.top_down_obs_impl` | Pygame-rendered bird's-eye view |
| `TopDownMultiChannel` | `metadrive.obs.top_down_obs_multi_channel` | Multi-layer semantic map |

For camera and rendering details, see page 6. For top-down observations, see page 6.5.

Sources: [metadrive/envs/base_env.py:182-183](), [metadrive/envs/base_env.py:667-679](), [documentation/source/simgen_render.ipynb:108-172]()

# Configuration System

MetaDrive uses a hierarchical configuration system to customize the behavior of environments and components.

## Configuration Hierarchy

Configurations are inherited and can be overridden in derived classes:

```mermaid
graph TD
    BaseEnvConfig["BaseEnv.default_config()"] --> MetaDriveEnvConfig["MetaDriveEnv.default_config()"]
    BaseEnvConfig --> ScenarioEnvConfig["ScenarioEnv.default_config()"]
    MetaDriveEnvConfig --> MultiAgentEnvConfig["MultiAgentEnv.default_config()"]
    MetaDriveEnvConfig --> SafeEnvConfig["SafeMetaDriveEnv.default_config()"]
```

Sources: [documentation/source/config_system.ipynb:139-142](), [documentation/source/config_system.ipynb:159-160]()

## Key Configuration Parameters

Common configuration parameters include:

| Parameter | Description | Default |
|-----------|-------------|---------|
| `num_scenarios` | Number of different scenarios | 5 |
| `start_seed` | Starting random seed | 0 |
| `traffic_density` | Density of traffic vehicles | 0.1 |
| `map` | Predefined map or "PG" for procedural generation | "PG" |
| `use_render` | Enable 3D rendering | False |
| `image_observation` | Enable image-based observations | False |
| `vehicle_config` | Configuration for the ego vehicle | dict() |
| `sensors` | Sensor configurations | dict() |

Configuration parameters can be provided when creating an environment:

```python
env = MetaDriveEnv({
    "num_scenarios": 100,
    "traffic_density": 0.2,
    "image_observation": True
})
```

Sources: [documentation/source/config_system.ipynb:13-20](), [documentation/source/config_system.ipynb:232-235]()

# Usage Examples

Here are basic usage patterns for working with MetaDrive:

## Basic Reinforcement Learning Loop

```python
from metadrive import MetaDriveEnv

env = MetaDriveEnv({"use_render": True})
obs, info = env.reset()

for i in range(1000):
    action = policy(obs)  # Your RL policy
    obs, reward, terminated, truncated, info = env.step(action)
    
    env.render()  # Optional rendering
    
    if terminated or truncated:
        obs, info = env.reset()
        
env.close()
```

## Creating Custom Managers

Custom managers can be created to extend functionality:

```python
from metadrive.manager import BaseManager

class CustomManager(BaseManager):
    def reset(self):
        # Initialize objects when environment resets
        pass
        
    def before_step(self):
        # Prepare for physics step
        pass
        
    def after_step(self):
        # Process after physics step
        pass
        
# Register the manager
env.engine.register_manager("custom_manager", CustomManager())
```

Sources: [documentation/source/system_design.ipynb:135-204](), [README.md:105-118]()

# Conclusion

MetaDrive provides a flexible and efficient platform for autonomous driving research, with a modular architecture that can be extended for various use cases. Its manager-based design allows for clean separation of concerns, while the object and policy systems provide powerful abstractions for simulating realistic traffic scenarios.

The system supports both procedurally generated environments for testing generalization and real-world scenario replay for testing against real data. With multiple sensor types and observation options, it accommodates different approaches to perception and decision-making in autonomous driving.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [README.md](README.md)
- [documentation/README.md](documentation/README.md)
- [documentation/source/index.rst](documentation/source/index.rst)
- [documentation/source/install.rst](documentation/source/install.rst)
- [documentation/source/simgen_render.ipynb](documentation/source/simgen_render.ipynb)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/engine/core/draw.py](metadrive/engine/core/draw.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/examples/point_cloud_lidar.py](metadrive/examples/point_cloud_lidar.py)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



**Purpose**: This page covers the installation of MetaDrive on different platforms, including core dependencies, asset management, verification procedures, and optional CUDA-accelerated rendering setup. For information about the overall system architecture after installation, see [Core System Architecture](#3). For details on using specific environment types after setup, see [Environment Types](#4).

---

## Installation Overview

MetaDrive separates its installation into two components: the Python package (code) and the asset files (3D models, textures, shaders). This separation allows for independent versioning and reduces package size. The installation process involves:

1. Installing the Python package and its dependencies
2. Pulling asset files that match the code version
3. Verifying the installation works correctly

**Sources:** [README.md:42-59](), [documentation/source/install.rst:1-50]()

---

## Installation Methods

### Recommended: Installation from Source

The recommended installation method clones the repository and installs in editable mode:

```bash
git clone https://github.com/metadriverse/metadrive.git
cd metadrive
pip install -e .
```

Using `--single-branch` during clone will only pull the main branch and save disk space:

```bash
git clone https://github.com/metadriverse/metadrive.git --single-branch
```

**Why editable mode?** The `-e` flag allows modifications to the source code to take effect immediately without reinstallation, useful for development and debugging.

### Alternative: Installation via PyPI

MetaDrive can be installed from PyPI, though this is **not recommended** as it may not provide the latest version:

```bash
pip install metadrive-simulator
```

**Sources:** [README.md:42-49](), [documentation/source/install.rst:8-22](), [setup.py:77-98]()

---

## Dependency Structure

```mermaid
graph TB
    subgraph "Core Package"
        MetaDrive["metadrive-simulator"]
    end
    
    subgraph "Required Dependencies"
        Panda3D["panda3d<br/>(version depends on Python)"]
        Gymnasium["gymnasium>=0.26"]
        NumPy["numpy"]
        OpenCV["opencv-python"]
        PandaGLTF["panda3d-gltf"]
        Pygame["pygame"]
        Requests["requests"]
        Matplotlib["matplotlib"]
        Other["tqdm, pillow, lxml,<br/>psutil, shapely, etc."]
    end
    
    subgraph "Optional Extras"
        CUDA["[cuda]<br/>cuda-python, PyOpenGL,<br/>glfw, pyrr"]
        Gym["[gym]<br/>gym>=0.19.0, <=0.26.0"]
        ROS["[ros]<br/>zmq"]
    end
    
    subgraph "Test Dependencies"
        Test["pytest, scipy, pandas"]
    end
    
    MetaDrive --> Panda3D
    MetaDrive --> Gymnasium
    MetaDrive --> NumPy
    MetaDrive --> OpenCV
    MetaDrive --> PandaGLTF
    MetaDrive --> Pygame
    MetaDrive --> Requests
    MetaDrive --> Matplotlib
    MetaDrive --> Other
    
    MetaDrive -.optional.-> CUDA
    MetaDrive -.optional.-> Gym
    MetaDrive -.optional.-> ROS
    MetaDrive -.optional.-> Test
```

**Dependency Installation Diagram**

### Python Version-Specific Dependencies

The package uses conditional dependencies based on Python version:

| Python Version | Panda3D | panda3d-gltf | Gymnasium | NumPy | OpenCV |
|----------------|---------|--------------|-----------|-------|--------|
| 3.6 | `==1.10.11` | `>=0.10, <1.0` | `>=0.26` | Any | `==4.5.5.64` |
| 3.7 | `>=1.10.11` | `>=0.10, <1.0` | `>=0.26` | Any | Any |
| 3.8+ | `>=1.10.14` | `>=0.13, <1.0` | `>=0.28` | `>=1.21.6` | Any |

**Sources:** [setup.py:36-93]()

---

## Asset Management System

### Architecture Overview

```mermaid
graph LR
    subgraph "Development Flow"
        Version["version.py<br/>VERSION constant"]
        SetupPy["setup.py<br/>Package Build"]
        CI["GitHub Actions<br/>Release Workflow"]
    end
    
    subgraph "Asset Storage"
        GitHub["GitHub Releases<br/>assets.zip"]
        AssetVersion["assets/version.txt"]
    end
    
    subgraph "User Machine"
        PullAsset["pull_asset.py<br/>Download Script"]
        Lock["assets.lock<br/>FileLock"]
        AssetsFolder["assets/<br/>Local Files"]
    end
    
    subgraph "Runtime"
        AssetLoader["AssetLoader<br/>Lazy Loading"]
        Engine["BaseEngine"]
    end
    
    Version --> SetupPy
    SetupPy --> CI
    CI --> GitHub
    
    GitHub --> PullAsset
    PullAsset --> Lock
    Lock --> AssetsFolder
    AssetsFolder --> AssetVersion
    
    AssetsFolder --> AssetLoader
    AssetLoader --> Engine
```

**Asset Management Flow Diagram**

### Pulling Assets

After installing the Python package, assets must be downloaded. This typically happens automatically on first run, but can be triggered manually:

```bash
python -m metadrive.pull_asset
```

To force update existing assets:

```bash
python -m metadrive.pull_asset --update
```

**Important:** These commands should **not** be run in a directory that contains a subdirectory named `./metadrive`, as this will cause import conflicts.

### How Asset Pulling Works

The asset pulling mechanism is implemented in `pull_asset.py` and uses several key components:

1. **Version Synchronization**: The code version ([metadrive/version.py:3]()) must match the asset version ([metadrive/assets/version.txt]())
2. **Download URL**: Assets are hosted on GitHub Releases at `https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{VERSION}/assets.zip`
3. **File Locking**: A `filelock.FileLock` prevents concurrent downloads from multiple processes
4. **Progress Bar**: Shows download progress when logger level is INFO

### File Lock Mechanism

When multiple MetaDrive instances start simultaneously, the file lock system ensures only one downloads assets:

```mermaid
sequenceDiagram
    participant P1 as Process 1
    participant Lock as assets.lock
    participant P2 as Process 2
    participant Assets as assets/
    
    P1->>Lock: Try acquire lock
    Lock-->>P1: Lock acquired
    P2->>Lock: Try acquire lock
    Lock-->>P2: Timeout (1 second)
    
    P1->>Assets: Download & extract
    
    P2->>Assets: Wait for version.txt
    
    P1->>Assets: Write version.txt
    P1->>Lock: Release lock
    
    P2->>Assets: Check version.txt exists
    Assets-->>P2: Assets ready
```

**Concurrent Asset Pull Handling**

The lock acquisition timeout is 1 second ([metadrive/pull_asset.py:73]()), and waiting processes check for `version.txt` every 10 seconds ([metadrive/pull_asset.py:51]()).

**Sources:** [metadrive/pull_asset.py:1-126](), [metadrive/version.py:1-19](), [metadrive/engine/asset_loader.py:92-104]()

---

## Asset Loading at Runtime

The `AssetLoader` class handles asset access during simulation:

```mermaid
graph TB
    subgraph "Initialization"
        Engine["BaseEngine"]
        InitLoader["AssetLoader.init_loader()"]
        PandaLoader["engine.loader"]
    end
    
    subgraph "Asset Access"
        FilePath["AssetLoader.file_path()"]
        LoadModel["AssetLoader.load_model()"]
        GetLoader["AssetLoader.get_loader()"]
    end
    
    subgraph "Version Check"
        ShouldUpdate["AssetLoader.should_update_asset()"]
        VersionMatch["asset_version() == VERSION"]
        GrassCheck["grass texture exists?"]
    end
    
    subgraph "Asset Types"
        Models["3D Models<br/>.gltf, .egg"]
        Textures["Textures<br/>.jpg, .png"]
        Shaders["Shaders<br/>.glsl"]
        Background["Background<br/>Images"]
    end
    
    Engine --> InitLoader
    InitLoader --> PandaLoader
    
    FilePath --> LoadModel
    PandaLoader --> LoadModel
    
    ShouldUpdate --> VersionMatch
    ShouldUpdate --> GrassCheck
    
    LoadModel --> Models
    FilePath --> Textures
    FilePath --> Shaders
    FilePath --> Background
```

**Runtime Asset Loading Architecture**

### Path Resolution

`AssetLoader` provides platform-independent path resolution. On Windows, it converts paths to Unix style because Panda3D uses Unix-style paths internally:

```python
# Example usage
model_path = AssetLoader.file_path("models", "vehicle.gltf")
texture_path = AssetLoader.file_path("textures", "road.jpg", unix_style=False)
```

The `asset_path` is determined at import time as `metadrive/assets/` ([metadrive/engine/asset_loader.py:17-18]()).

**Sources:** [metadrive/engine/asset_loader.py:1-151]()

---

## Verification Scripts

### Basic Installation Test

The most basic verification script tests core functionality:

```bash
python -m metadrive.examples.profile_metadrive
```

This script:
- Creates a `MetaDriveEnv` instance
- Runs a simulation episode with random actions
- Reports FPS (frames per second) performance
- Tests basic observation collection and physics stepping

**Note:** This test does **not** require onscreen rendering or image observations.

### Headless Rendering Verification

For environments that will use image observations in headless mode:

```bash
python -m metadrive.examples.verify_headless_installation
```

This script generates two images to verify offscreen rendering:
- `main_camera.png` - From the camera sensor
- `main_camera_from_observation.png` - From the observation system

Both images should be identical, confirming the image observation pipeline works correctly.

**Optional flags:**
- `--camera [rgb/depth/semantic]` - Test different camera types
- `--cuda` - Test CUDA-accelerated rendering

### Image Observation Verification

For detailed image observation testing:

```bash
cd metadrive/examples
python verify_image_observation.py
```

**Optional flags:**
- `--cuda` - Enable CUDA pipeline
- `--render` - Visualize observations in window
- `--camera [rgb/depth/semantic/main]` - Choose camera type

**Sources:** [README.md:51-59](), [documentation/source/install.rst:42-66]()

---

## CUDA-Accelerated Rendering (Optional)

### Overview and Benefits

By default, MetaDrive transfers rendered images from GPU to CPU as NumPy arrays. The CUDA pipeline keeps images in GPU memory, enabling direct access by PyTorch or TensorFlow. This provides **10x speedup** for image-based RL training.

### Requirements

| Component | Requirement |
|-----------|-------------|
| CUDA Runtime | >= 12.0 |
| Operating System | Linux or Windows |
| OpenGL | >= 4.3 (for compute shader support) |

### Installation Steps

```mermaid
graph TD
    Start["Start"]
    CloneRepo["Clone repository"]
    InstallCUDA["pip install -e .[cuda]"]
    InstallTorch["Install PyTorch with CUDA"]
    InstallCuPy["pip install cupy-cuda11x"]
    InstallCudaPython["conda install -c nvidia cuda-python"]
    Verify["python verify_image_observation.py --cuda"]
    End["CUDA setup complete"]
    
    Start --> CloneRepo
    CloneRepo --> InstallCUDA
    InstallCUDA --> InstallTorch
    InstallTorch --> InstallCuPy
    InstallCuPy --> InstallCudaPython
    InstallCudaPython --> Verify
    Verify --> End
```

**CUDA Setup Flow**

#### Step 1: Install MetaDrive with CUDA extras

```bash
pip install -e .[cuda]
```

This installs CUDA-specific dependencies defined in `setup.py`:
- `cuda-python==12.1.0`
- `PyOpenGL==3.1.6`
- `PyOpenGL-accelerate==3.1.6`
- `pyrr==0.10.3`
- `glfw`

#### Step 2: Install PyTorch with CUDA support

```bash
conda install pytorch==1.12.1 torchvision==0.13.1 torchaudio==0.12.1 cudatoolkit=11.6 -c pytorch -c conda-forge
```

#### Step 3: Install CuPy

```bash
pip install cupy-cuda11x
```

#### Step 4: Install CUDA Python bindings

```bash
conda install -c nvidia cuda-python
```

#### Step 5: Verify installation

```bash
cd metadrive/examples
python verify_image_observation.py --cuda
```

If no errors appear, the CUDA pipeline is working correctly. Add `--render` to visualize the captured images.

### How CUDA Rendering Works

The CUDA pipeline uses OpenGL-CUDA interoperability to avoid CPU-GPU transfers:

```mermaid
sequenceDiagram
    participant Sim as Simulation Loop
    participant GL as OpenGL Framebuffer
    participant CUDA as CUDA Graphics Resource
    participant CuPy as CuPy Array
    participant RL as RL Algorithm
    
    Sim->>GL: Render scene
    GL->>CUDA: cudaGraphicsGLRegister
    CUDA->>CUDA: cudaGraphicsMapResources
    CUDA->>CuPy: Create view of GPU memory
    CuPy->>RL: Zero-copy access
    RL->>RL: Process on GPU
    CUDA->>CUDA: cudaGraphicsUnmapResources
```

**CUDA Pipeline Data Flow**

The key advantage: images never leave GPU memory, eliminating PCIe bus bottlenecks. For implementation details, see [CUDA Rendering Pipeline](#6.4).

**Sources:** [documentation/source/install.rst:73-112](), [setup.py:61-67]()

---

## Platform-Specific Considerations

### Linux

Linux is the primary development and testing platform. All features are fully supported.

**CI Testing**: The GitHub Actions workflow tests on Ubuntu with Python 3.9 and 3.12 ([.github/workflows/main.yml:84-88]()).

**Headless Testing**: Uses Xvfb (X virtual framebuffer) for offscreen rendering:

```bash
sudo apt-get -y install xvfb
sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

This setup is used in CI for sensor and example tests ([.github/workflows/main.yml:207-210]()).

### Windows

Windows is fully supported with some path handling differences.

**Known Issues:**
- Pygame 1.9.6 may cause issues on some systems; upgrade to pygame>=2.0.0
- PyOpenGL-accelerate compilation may fail with newer Python versions (3.9+); use Python 3.8 for CUDA features if compilation errors occur
- Path style conversion: Windows paths are automatically converted to Unix style for Panda3D ([metadrive/engine/asset_loader.py:52-76]())

**CI Testing**: Windows testing is limited to specific components ([.github/workflows/main.yml:252-273]()).

### macOS

macOS is supported for basic functionality.

**Known Issues:**
- Pygame 1.9.6 causes blank visualization windows on M1 chips; upgrade to pygame==2.0.0
- CUDA features are not available (macOS lacks CUDA support)
- Metal-based rendering works but with reduced performance compared to Linux

**Performance**: MetaDrive can run at 2000+ FPS on MacBook Pro in headless mode.

**Sources:** [documentation/source/install.rst:106-112](), [.github/workflows/main.yml:1-395]()

---

## CI/CD and Testing Infrastructure

The project uses GitHub Actions for continuous integration across multiple test suites:

| Test Suite | Purpose | Python Versions |
|------------|---------|-----------------|
| `code_style` | YAPF formatting check | 3.9, 3.12 |
| `docstring_coverage` | Documentation coverage | 3.9, 3.12 |
| `test_functionality` | Core functionality tests | 3.9, 3.12 |
| `test_environment` | Environment interface tests | 3.9, 3.12 |
| `test_policy` | Policy system tests | 3.9, 3.12 |
| `test_component` | Component tests | 3.9, 3.12 |
| `test_sensor_pipeline` | Sensor and rendering tests | 3.9, 3.12 |
| `test_examples` | Example scripts | 3.9, 3.12 |
| `test_ipynb` | Jupyter notebook tests | 3.9, 3.12 |
| `test_doc_code` | Documentation code blocks | 3.9, 3.12 |
| `test_ros` | ROS2 bridge tests | Ubuntu 22.04, ROS2 Humble |

All tests automatically pull assets using `python -m metadrive.pull_asset` before execution.

**Sources:** [.github/workflows/main.yml:1-395]()

---

## Troubleshooting

### Assets Not Found

**Symptom**: Error about missing `version.txt` or asset files

**Solution**:
1. Manually pull assets: `python -m metadrive.pull_asset --update`
2. Check internet connectivity to GitHub
3. Verify disk space for extraction (~500MB)

### Version Mismatch

**Symptom**: Warning about asset version not matching code version

**Solution**:
```bash
python -m metadrive.pull_asset --update
```

The system checks two conditions ([metadrive/engine/asset_loader.py:93-103]()):
1. Asset version matches code version
2. Grass texture exists (introduced in PR #531)

### Import Errors

**Symptom**: `ModuleNotFoundError` or import failures

**Solutions**:
- Ensure you're not in a directory with `./metadrive` subdirectory
- Reinstall with `pip install -e .`
- Check Python version (>=3.6 required, 3.8+ recommended)

### Blank Pygame Window (macOS M1)

**Symptom**: Pygame window opens but shows nothing

**Solution**:
```bash
pip install pygame==2.0.0
```

### CUDA Compilation Failures (Windows)

**Symptom**: PyOpenGL-accelerate fails to compile

**Solution**: Use Python 3.8 instead of 3.9+ for CUDA features

**Sources:** [documentation/source/install.rst:106-112]()

---

## Next Steps

After successful installation and verification:

1. **Learn the basics**: See [Overview](#1) for MetaDrive's key features and capabilities
2. **Understand the architecture**: Review [Core System Architecture](#3) to understand how components work together
3. **Try examples**: Explore example scripts for single-agent ([Examples and Usage Patterns](#12.1)), multi-agent ([#12.2](#12.2)), and scenario-based ([#12.3](#12.3)) environments
4. **Configure sensors**: For image-based observations, see [Sensors and Observations](#6)
5. **Customize environments**: Learn about [Environment Types](#4) and [Configuration System](#3.3)

**Sources:** [README.md:60-134](), [documentation/source/index.rst:22-49]()

---

# Page: Core System Architecture

# Core System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)

</details>



The Core System Architecture of MetaDrive forms the foundation of the simulation engine, providing the essential components for creating, managing, and executing driving simulations. This document explains the fundamental architecture that powers all environments in MetaDrive, including the base environment, engine core, and simulation loop mechanisms.

For environment-specific implementations, see [Environment Types](#4) and for manager implementation details, see [Components](#5).

## Architecture Overview

MetaDrive's core architecture consists of several interconnected components that work together to create a flexible and extensible driving simulation platform. The architecture follows a layered design where the `BaseEnv` interfaces with external systems through the Gym API, the `EngineCore` handles rendering and physics, and various manager components handle specific simulation aspects like vehicles, maps, and sensors.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    classDef coreComponents fill:#f9f9f9,stroke:#333,stroke-width:3px
    classDef managers fill:#f9f9f9,stroke:#333,stroke-width:1px

    User["User / RL Algorithm"] --> |"step(action)"| BaseEnv
    BaseEnv --> |"_step_simulator(action)"| BaseEngine
    BaseEnv --> |"lazy_init()"| EngineCore
    BaseEngine --> EngineCore
    BaseEngine --> |"register_manager()"| Managers
    EngineCore --> PhysicsWorld
    EngineCore --> |"renderFrame()"| Renderer
    
    Managers --> AgentManager
    Managers --> MapManager
    Managers --> SensorManager
    Managers --> TrafficManager
    Managers --> RecordManager
    
    AgentManager --> |"manages"| Vehicles
    Vehicles --> BaseVehicle
    SensorManager --> |"manages"| Sensors
    MapManager --> |"manages"| Maps
    
    BaseVehicle --> |"before_step()"| VehicleAction
    Sensors --> |"observe()"| Observations

    class BaseEnv,BaseEngine,EngineCore coreComponents
    class Managers,AgentManager,MapManager,SensorManager,TrafficManager,RecordManager managers
    class BaseVehicle,Vehicles,Sensors,Maps,VehicleAction,Observations baseClass
```

Sources: [metadrive/envs/base_env.py:279-811](metadrive/envs/base_env.py:279-811), [metadrive/engine/base_engine.py:41-677](metadrive/engine/base_engine.py:41-677), [metadrive/engine/core/engine_core.py:82-450](metadrive/engine/core/engine_core.py:82-450)

## Key Components

### BaseEnv

`BaseEnv` serves as the foundational environment class that implements the Gymnasium interface. It acts as the primary interface between the user and the simulation engine, handling actions, observations, rewards, and terminations.

Key responsibilities:
- Implementing the Gym interface (`reset()`, `step()`, `render()`, `close()`)
- Initializing and managing the engine core
- Processing actions and observations
- Computing rewards and termination conditions

All environments in MetaDrive extend this base class and inherit these core functionalities.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    BaseEnv["BaseEnv"] --> |"extends"| GymEnv["gym.Env"]
    BaseEnv --> |"contains"| Config["Configuration System"]
    BaseEnv --> |"uses"| Engine["Engine Instance"]
    BaseEnv --> |"manages"| AgentManager["Agent Manager"]
    BaseEnv --> |"defines"| RewardFunction["reward_function()"]
    BaseEnv --> |"defines"| DoneFunction["done_function()"]
    BaseEnv --> |"defines"| CostFunction["cost_function()"]
    
    RewardFunction --> |"returns"| RewardInfo["reward, reward_info"]
    DoneFunction --> |"returns"| DoneInfo["done, done_info"]
    CostFunction --> |"returns"| CostInfo["cost, cost_info"]
    
    BaseEnv --> |"implements"| StepMethod["step(action)"]
    BaseEnv --> |"implements"| ResetMethod["reset(seed)"]
    BaseEnv --> |"implements"| RenderMethod["render(mode)"]
    
    StepMethod --> |"calls"| StepSimulator["_step_simulator()"]
    StepSimulator --> |"calls"| EngineBeforeStep["engine.before_step()"]
    StepSimulator --> |"calls"| EngineStep["engine.step()"]
    StepSimulator --> |"calls"| EngineAfterStep["engine.after_step()"]
    StepMethod --> |"returns"| StepReturn["observation, reward, terminated, truncated, info"]
    
    class BaseEnv,GymEnv,Config,Engine,AgentManager,RewardFunction,DoneFunction,CostFunction baseClass
```

Sources: [metadrive/envs/base_env.py:279-397](metadrive/envs/base_env.py:279-397), [metadrive/envs/base_env.py:435-487](metadrive/envs/base_env.py:435-487)

### EngineCore and BaseEngine

The `EngineCore` and `BaseEngine` classes form the backbone of the simulation system:

- `EngineCore`: Extends Panda3D's ShowBase to handle rendering, physics, and asset loading
- `BaseEngine`: Extends EngineCore to add game logic, object management, and simulation control

The `EngineCore` connects to the underlying Panda3D engine and Bullet physics engine, providing rendering and physics simulation capabilities. It handles window management, asset loading, lighting, and other core engine functionality.

`BaseEngine` adds higher-level simulation capabilities, including managing spawned objects, coordinating managers, and handling the simulation loop.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    EngineCore["EngineCore"] --> |"extends"| ShowBase["Panda3D ShowBase"]
    EngineCore --> |"has"| PhysicsWorld["Physics World"]
    EngineCore --> |"has"| AssetLoader["Asset Loader"]
    EngineCore --> |"has"| RenderPipeline["Render Pipeline"]
    EngineCore --> |"implements"| RenderFrame["render_frame()"]
    EngineCore --> |"implements"| StepPhysicsWorld["step_physics_world()"]
    
    BaseEngine["BaseEngine"] --> |"extends"| EngineCore
    BaseEngine --> |"extends"| Randomizable["Randomizable"]
    BaseEngine --> |"has"| Managers["Managers Dictionary"]
    BaseEngine --> |"implements"| SpawnObject["spawn_object()"]
    BaseEngine --> |"implements"| ClearObjects["clear_objects()"]
    BaseEngine --> |"implements"| BeforeStep["before_step()"]
    BaseEngine --> |"implements"| Step["step()"]
    BaseEngine --> |"implements"| AfterStep["after_step()"]
    BaseEngine --> |"implements"| Reset["reset()"]
    
    BeforeStep --> |"executes"| ManagerBeforeStep["manager.before_step()"]
    Step --> |"executes"| ManagerStep["manager.step()"]
    Step --> |"calls"| StepPhysicsWorld
    AfterStep --> |"executes"| ManagerAfterStep["manager.after_step()"]
    Reset --> |"executes"| ManagerReset["manager.reset()"]
    
    class EngineCore,ShowBase,PhysicsWorld,AssetLoader,RenderPipeline,RenderFrame,StepPhysicsWorld baseClass
    class BaseEngine,Randomizable,Managers,SpawnObject,ClearObjects,BeforeStep,Step,AfterStep,Reset baseClass
```

Sources: [metadrive/engine/core/engine_core.py:82-450](metadrive/engine/core/engine_core.py:82-450), [metadrive/engine/base_engine.py:41-677](metadrive/engine/base_engine.py:41-677)

## Simulation Loop

The simulation loop is the core mechanism for advancing the state of the simulation over time. This loop is primarily executed through the `step()` method of `BaseEnv` and consists of three main phases:

1. **Before Step**: Preparation phase where actions are processed and applied to vehicles
2. **Step**: Physics simulation is advanced multiple times based on the `decision_repeat` config
3. **After Step**: Post-processing phase where states are updated and information is collected

```mermaid
sequenceDiagram
    participant User as "User/Algorithm"
    participant BaseEnv as "BaseEnv"
    participant Engine as "BaseEngine"
    participant Managers as "Managers"
    participant Physics as "PhysicsWorld"
    participant Vehicle as "BaseVehicle"
    
    User->>BaseEnv: step(action)
    BaseEnv->>BaseEnv: _preprocess_actions(action)
    BaseEnv->>Engine: before_step(actions)
    Engine->>Managers: before_step()
    
    Note over Vehicle: Vehicle processes action
    Managers->>Vehicle: before_step(action)
    Vehicle->>Vehicle: _set_action(action)
    Vehicle->>Vehicle: set_steering(action[0])
    Vehicle->>Vehicle: set_throttle_brake(action[1])
    
    Engine->>BaseEnv: return before_step_infos
    
    BaseEnv->>Engine: step(decision_repeat)
    loop decision_repeat times
        Engine->>Managers: step()
        Engine->>Physics: step_physics_world()
    end
    
    BaseEnv->>Engine: after_step()
    Engine->>Managers: after_step()
    Managers->>Vehicle: after_step()
    Vehicle->>Vehicle: update_state()
    
    Engine->>BaseEnv: return after_step_infos
    
    BaseEnv->>BaseEnv: reward_function()
    BaseEnv->>BaseEnv: done_function()
    BaseEnv->>BaseEnv: cost_function()
    BaseEnv->>BaseEnv: _get_step_return()
    
    BaseEnv->>User: return obs, reward, terminated, truncated, info
```

Sources: [metadrive/envs/base_env.py:435-467](metadrive/envs/base_env.py:435-467), [metadrive/engine/base_engine.py:416-493](metadrive/engine/base_engine.py:416-493)

### Step Method

The `step()` method in `BaseEnv` processes actions and advances the simulation:

1. `_preprocess_actions(actions)`: Validates and formats actions
2. `_step_simulator(actions)`: Executes the actual simulation step
   - `engine.before_step(actions)`: Prepares for stepping (applying actions)
   - `engine.step(decision_repeat)`: Advances the physics simulation
   - `engine.after_step()`: Updates states and collects information
3. `_get_step_return(actions, engine_info)`: Prepares observations, rewards, terminations, and info

The `decision_repeat` parameter controls how many physics steps are performed for each environment step, determining the granularity of the simulation.

Sources: [metadrive/envs/base_env.py:435-467](metadrive/envs/base_env.py:435-467), [metadrive/engine/base_engine.py:431-459](metadrive/engine/base_engine.py:431-459)

### Reset Method

The `reset()` method in `BaseEnv` resets the environment to a new state:

1. `lazy_init()`: Initializes the engine if not already initialized
2. `_reset_global_seed(seed)`: Sets the global random seed
3. `engine.reset()`: Resets the engine and all managers
   - `manager.before_reset()`: Cleans up objects from previous episode
   - `manager.reset()`: Creates new objects for the new episode
   - `manager.after_reset()`: Post-processing after reset
4. `reset_sensors()`: Resets sensor components
5. `_get_reset_return(reset_info)`: Prepares observations and info

The reset method is crucial for starting new episodes and can be configured to create different scenarios by providing different seeds.

Sources: [metadrive/envs/base_env.py:512-547](metadrive/envs/base_env.py:512-547), [metadrive/engine/base_engine.py:316-388](metadrive/engine/base_engine.py:316-388)

## Manager System

The Manager System is a key architectural component that enables the modularity and extensibility of MetaDrive. Each manager is responsible for a specific aspect of the simulation and follows a consistent interface with `before_step()`, `step()`, `after_step()`, `before_reset()`, `reset()`, and `after_reset()` methods.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    BaseManager["BaseManager"] --> |"has"| LifecycleMethods["Lifecycle Methods"]
    LifecycleMethods --> BeforeStep["before_step()"]
    LifecycleMethods --> Step["step()"]
    LifecycleMethods --> AfterStep["after_step()"]
    LifecycleMethods --> BeforeReset["before_reset()"]
    LifecycleMethods --> Reset["reset()"]
    LifecycleMethods --> AfterReset["after_reset()"]
    
    BaseManager --> |"extends to"| AgentManager["AgentManager"]
    BaseManager --> |"extends to"| MapManager["MapManager"]
    BaseManager --> |"extends to"| SensorManager["SensorManager"]
    BaseManager --> |"extends to"| TrafficManager["TrafficManager"]
    BaseManager --> |"extends to"| RecordManager["RecordManager"]
    BaseManager --> |"extends to"| ReplayManager["ReplayManager"]
    
    BaseEngine["BaseEngine"] --> |"registers"| BaseManager
    BaseEngine --> |"executes"| ManagerLifecycle["Manager Lifecycle"]
    
    ManagerLifecycle --> |"executes all"| BeforeStep
    ManagerLifecycle --> |"executes all"| Step
    ManagerLifecycle --> |"executes all"| AfterStep
    ManagerLifecycle --> |"executes all"| BeforeReset
    ManagerLifecycle --> |"executes all"| Reset
    ManagerLifecycle --> |"executes all"| AfterReset
    
    class BaseManager,LifecycleMethods,BeforeStep,Step,AfterStep,BeforeReset,Reset,AfterReset baseClass
    class AgentManager,MapManager,SensorManager,TrafficManager,RecordManager,ReplayManager baseClass
    class BaseEngine,ManagerLifecycle baseClass
```

Each manager is registered with the engine using the `register_manager(manager_name, manager)` method, which adds it to the `_managers` dictionary. The engine then calls the appropriate lifecycle methods on each manager during simulation.

Key managers include:
- `AgentManager`: Manages the lifecycle of agents (vehicles)
- `MapManager`: Manages map generation and road networks
- `SensorManager`: Manages sensors like cameras and LiDAR
- `TrafficManager`: Manages traffic participants (NPC vehicles)
- `RecordManager`: Manages recording of episodes
- `ReplayManager`: Manages replay of recorded episodes

Sources: [metadrive/envs/base_env.py:770-784](metadrive/envs/base_env.py:770-784), [metadrive/engine/base_engine.py:549-615](metadrive/engine/base_engine.py:549-615)

## Configuration System

The configuration system in MetaDrive provides a flexible way to customize the behavior of the environment and its components. Each environment class has a default configuration that can be overridden by the user.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    BaseEnvConfig["BaseEnv.default_config()"] --> |"extends"| MetaDriveEnvConfig["MetaDriveEnv.default_config()"]
    BaseEnvConfig --> |"extends"| ScenarioEnvConfig["ScenarioEnv.default_config()"]
    
    UserConfig["User Config Dict"] --> |"updates"| EnvironmentConfig["Environment Config"]
    EnvironmentConfig --> |"initializes"| BaseEnv["BaseEnv Instance"]
    BaseEnv --> |"sets"| GlobalConfig["global_config"]
    GlobalConfig --> |"accessed by"| Components["All Components"]
    
    ConfigCategories["Config Categories"] --> AgentConfig["Agent Configuration"]
    ConfigCategories --> SensorConfig["Sensor Configuration"]
    ConfigCategories --> EngineConfig["Engine Configuration"]
    ConfigCategories --> RenderConfig["Render Configuration"]
    ConfigCategories --> PhysicsConfig["Physics Configuration"]
    ConfigCategories --> RewardConfig["Reward Configuration"]
    
    class BaseEnvConfig,MetaDriveEnvConfig,ScenarioEnvConfig,UserConfig,EnvironmentConfig baseClass
    class BaseEnv,GlobalConfig,Components,ConfigCategories baseClass
    class AgentConfig,SensorConfig,EngineConfig,RenderConfig,PhysicsConfig,RewardConfig baseClass
```

The configuration system works as follows:
1. Each environment class defines a default configuration through the `default_config()` class method
2. When creating an environment, the user can provide a custom configuration
3. The user configuration is merged with the default configuration
4. The resulting configuration is set as the global configuration and used throughout the simulation

For more details on the configuration system, see [Configuration System](#3.3).

Sources: [metadrive/envs/base_env.py:34-276](metadrive/envs/base_env.py:34-276), [metadrive/envs/base_env.py:283-296](metadrive/envs/base_env.py:283-296)

## Vehicle Control System

The vehicle control system is responsible for translating high-level actions into low-level control signals for the vehicle. The `BaseVehicle` class provides the foundation for all vehicle types and handles the physics and control aspects.

```mermaid
graph TD
    classDef baseClass fill:#f9f9f9,stroke:#333,stroke-width:2px
    
    Action["Action [steering, throttle_brake]"] --> |"input to"| BaseVehicle["BaseVehicle.before_step(action)"]
    BaseVehicle --> |"calls"| SetAction["_set_action(action)"]
    
    SetAction --> |"sets"| Steering["self.steering = action[0]"]
    SetAction --> |"sets"| ThrottleBrake["self.throttle_brake = action[1]"]
    SetAction --> |"calls"| SetSteeringValue["system.setSteeringValue(...)"]
    SetAction --> |"calls"| ApplyThrottleBrake["_apply_throttle_brake(action[1])"]
    
    ApplyThrottleBrake --> |"if throttle_brake >= 0"| ApplyThrottle["Apply engine force to wheels"]
    ApplyThrottleBrake --> |"if throttle_brake < 0"| ApplyBrake["Apply brake force to wheels"]
    
    AfterStep["BaseVehicle.after_step()"] --> |"updates"| VehicleState["Vehicle state (position, velocity, etc.)"]
    AfterStep --> |"updates"| Navigation["Navigation (lane, heading, etc.)"]
    AfterStep --> |"detects"| Collisions["Collisions with other objects"]
    
    BaseVehicle --> |"provides"| VehicleProperties["Vehicle Properties"]
    VehicleProperties --> Dimensions["Dimensions (length, width, height)"]
    VehicleProperties --> Physics["Physics Parameters"]
    VehicleProperties --> Sensors["Onboard Sensors"]
    
    class Action,BaseVehicle,SetAction,Steering,ThrottleBrake,SetSteeringValue,ApplyThrottleBrake baseClass
    class ApplyThrottle,ApplyBrake,AfterStep,VehicleState,Navigation,Collisions baseClass
    class VehicleProperties,Dimensions,Physics,Sensors baseClass
```

The vehicle control flow works as follows:
1. An action `[steering, throttle_brake]` is received, where both values are in the range [-1, 1]
2. The steering value is mapped to the actual steering angle and applied to the front wheels
3. The throttle_brake value is processed:
   - If positive, it's mapped to engine force and applied to all wheels
   - If negative, it's mapped to brake force and applied to all wheels
4. After the physics step, the vehicle state is updated

Sources: [metadrive/component/vehicle/base_vehicle.py:472-481](metadrive/component/vehicle/base_vehicle.py:472-481), [metadrive/component/vehicle/base_vehicle.py:493-520](metadrive/component/vehicle/base_vehicle.py:493-520)

## Conclusion

The Core System Architecture of MetaDrive provides a flexible and extensible foundation for building driving simulation environments. By understanding the relationships between the base environment, engine core, managers, and vehicles, developers can effectively use and extend the system to create custom environments and scenarios.

This architecture enables the implementation of various environments with different properties while sharing the same underlying simulation engine, making MetaDrive a versatile platform for autonomous driving research.

For more details on specific environments built on this architecture, see [Environment Types](#4). For information on components like vehicles, sensors, and road networks, see [Components](#5).

---

# Page: BaseEnv and BaseEngine

# BaseEnv and BaseEngine

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)

</details>



`BaseEnv` and `BaseEngine` are the fundamental components that form the foundation of the MetaDrive simulator. This document explains these core classes, their initialization, lifecycle, and relationship.

## Overview and Relationship

`BaseEnv` provides a Gymnasium-compatible interface for reinforcement learning, while `BaseEngine` orchestrates the simulation by managing objects, policies, managers, and coordinating the physics and rendering systems. Together, they create a bridge between RL frameworks and the 3D simulation world.

```mermaid
flowchart TD
    subgraph External["External Interface"]
        gym["gymnasium.Env"]
        User["User/Researcher"]
    end

    subgraph MetaDrive["MetaDrive Core Layer"]
        BE["BaseEnv<br/>(RL Interface)"]
        BEngine["BaseEngine<br/>(Simulation Orchestrator)"]
    end

    subgraph Managers["Manager System"]
        AgentMgr["AgentManager"]
        MapMgr["MapManager"]
        TrafficMgr["TrafficManager"]
        RecordMgr["RecordManager"]
        ReplayMgr["ReplayManager"]
    end

    subgraph Engine["Engine Layer"]
        EC["EngineCore<br/>(Panda3D Wrapper)"]
        PW["PhysicsWorld<br/>(Bullet)"]
        Terrain["Terrain"]
        SkyBox["SkyBox"]
    end

    User --> gym
    gym --> BE
    BE -->|"lazy_init()<br/>step()<br/>reset()"| BEngine
    BEngine -->|"inherits"| EC
    BEngine -->|"manages"| Managers
    BEngine -->|"uses"| Engine
    EC -->|"ShowBase"| Panda3D["Panda3D<br/>ShowBase"]
```

Sources:
- [metadrive/envs/base_env.py:279-808]()
- [metadrive/engine/base_engine.py:41-828]()
- [metadrive/engine/core/engine_core.py:82-618]()

## BaseEnv

BaseEnv serves as the base environment class for all MetaDrive environments. It implements the Gymnasium interface for reinforcement learning and manages simulation components such as agents, observations, and rewards.

### Class Structure and Initialization

```mermaid
classDiagram
    class gym.Env {
        +step()
        +reset()
        +render()
        +close()
    }
    
    class BaseEnv {
        -_DEBUG_RANDOM_SEED: Union[int, None]
        +default_config()
        +__init__(config)
        +lazy_init()
        +setup_engine()
        +step(actions)
        +reset(seed)
        +close()
        +render(text, mode)
        +reward_function(object_id)
        +done_function(object_id)
        +cost_function(object_id)
        +get_single_observation()
    }
    
    gym.Env <|-- BaseEnv
```

Sources:
- [metadrive/envs/base_env.py:279-285]()
- [metadrive/envs/base_env.py:288-319]()

### Initialization Process

The initialization of BaseEnv involves several key steps:

1. Merging user-provided configuration with default configuration
2. Setting up logging
3. Initializing agent manager
4. Lazy initialization of the engine (deferred until first use)

```python
def __init__(self, config: dict = None):
    if config is None:
        config = {}
    self.logger = get_logger()
    set_log_level(config.get("log_level", logging.DEBUG if config.get("debug", False) else logging.INFO))
    merged_config = self.default_config().update(config, False, ["agent_configs", "sensors"])
    global_config = self._post_process_config(merged_config)

    self.config = global_config
    initialize_global_config(self.config)

    # agent check
    self.num_agents = self.config["num_agents"]
    self.is_multi_agent = self.config["is_multi_agent"]
    
    # observation and action space
    self.agent_manager = self._get_agent_manager()
    
    # In MARL envs with respawn mechanism, varying episode lengths might happen.
    self.episode_rewards = defaultdict(float)
    self.episode_lengths = defaultdict(int)
    
    # press p to stop
    self.in_stop = False
    
    # scenarios
    self.start_index = 0
```

Sources:
- [metadrive/envs/base_env.py:288-323]()

### Lazy Initialization

`BaseEnv` uses lazy initialization to defer engine creation until needed, which allows for on-demand resource allocation and compatibility with multi-processing frameworks like Ray:

The `lazy_init()` method is called during the first `reset()` or `render()` call:

1. Check if engine is already initialized via `engine_initialized()`
2. Call `initialize_engine(self.config)` to create the singleton `BaseEngine`
3. Call `setup_engine()` to register managers and keyboard shortcuts
4. Call `_after_lazy_init()` for environment-specific initialization

Sources:
- [metadrive/envs/base_env.py:407-424]()
- [metadrive/engine/engine_utils.py:19-52]()

### Configuration System

BaseEnv uses a comprehensive configuration system to customize environment behavior. The default configuration includes settings for agents, actions, observations, rendering, and more.

Key configuration categories include:
- Agent configuration
- Multi-agent settings
- Action/Control settings
- Observation settings
- Termination conditions
- Camera settings
- Vehicle properties
- Rendering and engine settings

Sources:
- [metadrive/envs/base_env.py:34-276]()

### Core Environment Interface

BaseEnv implements the standard Gymnasium interface methods:

#### Step Method

The step method processes actions, advances the simulation, and returns observations, rewards, and termination information:

```python
def step(self, actions):
    actions = self._preprocess_actions(actions)  # preprocess environment input
    engine_info = self._step_simulator(actions)  # step the simulation
    while self.in_stop:
        self.engine.taskMgr.step()  # pause simulation
    return self._get_step_return(actions, engine_info=engine_info)  # collect observation, reward, termination
```

Sources:
- [metadrive/envs/base_env.py:435-440]()
- [metadrive/envs/base_env.py:442-460]()
- [metadrive/envs/base_env.py:462-473]()
- [metadrive/envs/base_env.py:606-643]()

#### Reset Method

The reset method reinitializes the environment for a new episode:

```python
def reset(self, seed: Union[None, int] = None):
    """
    Reset the env, scene can be restored and replayed by giving episode_data
    Reset the environment or load an episode from episode data to recover is
    :param seed: The seed to set the env. It is actually the scenario index you intend to choose
    :return: None
    """
    if self.logger is None:
        self.logger = get_logger()
        log_level = self.config.get("log_level", logging.DEBUG if self.config.get("debug", False) else logging.INFO)
        set_log_level(log_level)
    self.lazy_init()  # it only works the first time when reset() is called to avoid the error when render
    self._reset_global_seed(seed)
    if self.engine is None:
        raise ValueError(
            "Current MetaDrive instance is broken. Please make sure there is only one active MetaDrive "
            "environment exists in one process. You can try to call env.close() and then call "
            "env.reset() to rescue this environment. However, a better and safer solution is to check the "
            "singleton of MetaDrive and restart your program."
        )
    reset_info = self.engine.reset()
    self.reset_sensors()
    # render the scene
    self.engine.taskMgr.step()
    if self.top_down_renderer is not None:
        self.top_down_renderer.clear()
        self.engine.top_down_renderer = None

    self.dones = {agent_id: False for agent_id in self.agents.keys()}
    self.episode_rewards = defaultdict(float)
    self.episode_lengths = defaultdict(int)

    assert (len(self.agents) == self.num_agents) or (self.num_agents == -1), \
        "Agents: {} != Num_agents: {}".format(len(self.agents), self.num_agents)
    assert self.config is self.engine.global_config is get_global_config(), "Inconsistent config may bring errors!"
    return self._get_reset_return(reset_info)
```

Sources:
- [metadrive/envs/base_env.py:512-547]()
- [metadrive/envs/base_env.py:572-596]()

#### Render and Close Methods

The render method displays the current state of the simulation, while the close method cleans up resources when the environment is no longer needed:

```python
def render(self, text: Optional[Union[dict, str]] = None, mode=None, *args, **kwargs):
    """
    This is a pseudo-render function, only used to update onscreen message when using panda3d backend
    :param text: text to show
    :param mode: start_top_down rendering candidate parameter is ["top_down", "topdown", "bev", "birdview"]
    :return: None or top_down image
    """
    
    if mode in ["top_down", "topdown", "bev", "birdview"]:
        ret = self._render_topdown(text=text, *args, **kwargs)
        return ret
    if self.config["use_render"] or self.engine.mode != RENDER_MODE_NONE:
        self.engine.render_frame(text)
    else:
        self.logger.warning(
            "Panda Rendering is off now, can not render. Please set config['use_render'] = True!",
            exc_info={"log_once": True}
        )
    return None

def close(self):
    if self.engine is not None:
        close_engine()
```

Sources:
- [metadrive/envs/base_env.py:492-510]()
- [metadrive/envs/base_env.py:645-647]()

### Reward, Cost, and Termination Functions

BaseEnv provides placeholders for reward, cost, and termination functions that can be overridden by specific environment implementations:

```python
def reward_function(self, object_id: str) -> Tuple[float, Dict]:
    """
    Override this func to get a new reward function
    :param object_id: name of this object
    :return: reward, reward info
    """
    self.logger.warning("Reward function is not implemented. Return reward = 0", extra={"log_once": True})
    return 0, {}

def cost_function(self, object_id: str) -> Tuple[float, Dict]:
    self.logger.warning("Cost function is not implemented. Return cost = 0", extra={"log_once": True})
    return 0, {}

def done_function(self, object_id: str) -> Tuple[bool, Dict]:
    self.logger.warning("Done function is not implemented. Return Done = False", extra={"log_once": True})
    return False, {}
```

Sources:
- [metadrive/envs/base_env.py:475-490]()

## BaseEngine

`BaseEngine` is the simulation orchestrator that extends `EngineCore` and `Randomizable`. It manages the entire simulation lifecycle including object spawning, policy management, manager coordination, and the simulation loop. It implements the singleton pattern to ensure only one engine instance exists per process.

### Class Structure and Inheritance

**BaseEngine Inheritance Diagram**

```mermaid
classDiagram
    class Randomizable {
        +seed(random_seed)
        +generate_seed()
    }
    
    class EngineCore {
        +render_frame(text)
        +step_physics_world()
        +close_engine()
        +worldNP: NodePath
        +physics_world: PhysicsWorld
        +terrain: Terrain
    }
    
    class ShowBase {
        +render
        +taskMgr
        +loader
    }
    
    class BaseEngine {
        +singleton: BaseEngine
        +global_random_seed: int
        -_managers: OrderedDict
        -_spawned_objects: dict
        -_object_policies: dict
        -_dying_objects: dict
        +episode_step: int
        +spawn_object(object_class, kwargs)
        +clear_objects(filter)
        +add_policy(object_id, policy_class)
        +get_policy(object_id)
        +register_manager(name, manager)
        +before_step(external_actions)
        +step(step_num)
        +after_step()
        +reset()
        +seed(random_seed)
    }
    
    ShowBase <|-- EngineCore
    EngineCore <|-- BaseEngine
    Randomizable <|-- BaseEngine
```

Sources:
- [metadrive/engine/base_engine.py:41-98]()
- [metadrive/engine/core/engine_core.py:82-117]()
- [metadrive/base_class/randomizable.py:1-50]()

### Initialization Process

`BaseEngine.__init__()` performs the following initialization steps:

1. **Asset Management**: Calls `try_pull_asset()` to ensure assets are downloaded and up-to-date
2. **Engine Core Initialization**: Calls `EngineCore.__init__()` to set up Panda3D, physics, rendering
3. **Randomization**: Calls `Randomizable.__init__()` to set up random seed management
4. **Manager Initialization**: Initializes the `_managers` OrderedDict (empty initially)
5. **Interface Setup**: Creates the `Interface` instance for keyboard/mouse input
6. **Object Tracking**: Initializes `_spawned_objects`, `_object_policies`, `_dying_objects` dictionaries
7. **Episode State**: Sets `episode_step = 0`
8. **Singleton Pattern**: Sets `BaseEngine.singleton = self`
9. **Main Camera**: Calls `setup_main_camera()` to create the `MainCamera` if rendering is enabled
10. **Warmup**: Calls `warmup()` to preload models

Sources:
- [metadrive/engine/base_engine.py:54-92]()

### Object Lifecycle Management

`BaseEngine` manages all simulation objects through a lifecycle system that supports object pooling for efficiency.

**Object Spawning Process**

```mermaid
sequenceDiagram
    participant User
    participant BE as "BaseEngine"
    participant Pool as "_dying_objects"
    participant Obj as "New Object"
    participant World as "PhysicsWorld"

    User->>BE: spawn_object(object_class, kwargs)
    BE->>BE: generate_seed() if needed
    alt "Object in pool"
        BE->>Pool: pop()
        Pool-->>BE: reused_obj
        BE->>Obj: reset(**kwargs)
    else "No object in pool"
        BE->>Obj: __init__(**kwargs)
    end
    BE->>BE: _pick_color(obj.id)
    BE->>Obj: attach_to_world(worldNP, physics_world)
    BE->>BE: _spawned_objects[obj.id] = obj
    BE-->>User: obj
```

The `spawn_object()` method implements object pooling:

- If `force_spawn=False` and an object of the same class exists in `_dying_objects`, it reuses that object
- Otherwise, it creates a new object
- Assigns a unique color for instance segmentation
- Attaches the object to the world (rendering and physics)
- Records spawn info if `record_episode=True`

Sources:
- [metadrive/engine/base_engine.py:126-164]()

**Object Clearing Process**

The `clear_objects(filter)` method removes objects from the simulation:

- If `force_destroy=False`, objects are moved to `_dying_objects` pool for reuse
- If `force_destroy=True` or pool is full, objects are destroyed
- Cleans up associated color mapping, policies, and tasks
- Detaches objects from physics world

Sources:
- [metadrive/engine/base_engine.py:249-300]()

### Policy Management

`BaseEngine` manages policies that control the behavior of agents and traffic:

**Policy Registration and Retrieval**

- `add_policy(object_id, policy_class, *args, **kwargs)`: Creates and registers a policy instance for an object
- `get_policy(object_id)`: Returns the policy instance for an object
- `has_policy(object_id, policy_cls=None)`: Checks if an object has a policy

Policies are stored in `_object_policies` dictionary and automatically cleaned up when objects are cleared.

Sources:
- [metadrive/engine/base_engine.py:98-125]()

### Manager System

`BaseEngine` uses a manager system to organize different aspects of the simulation. Managers are registered with priority levels and called in priority order during the simulation loop.

**Manager Architecture**

```mermaid
graph TD
    BE["BaseEngine"] -->|"registers"| MGR["Manager System"]
    MGR --> AM["AgentManager<br/>PRIORITY: 0"]
    MGR --> TM["TrafficManager<br/>PRIORITY: 10"]
    MGR --> MM["MapManager<br/>PRIORITY: 20"]
    MGR --> RecM["RecordManager<br/>PRIORITY: 100"]
    MGR --> RepM["ReplayManager<br/>PRIORITY: -10"]
    
    AM -->|"spawns/manages"| Agents["Agent Vehicles"]
    TM -->|"spawns/manages"| Traffic["Traffic Vehicles"]
    MM -->|"creates"| Map["Map/Terrain"]
```

**Manager Lifecycle Methods**

Each manager implements these methods called by `BaseEngine`:

| Method | When Called | Purpose |
|--------|-------------|---------|
| `before_reset()` | Before `reset()` | Clean up objects from previous episode |
| `reset()` | During `reset()` | Create new objects for episode |
| `after_reset()` | After `reset()` | Finalize setup, collect info |
| `before_step()` | Before `step()` | Make decisions, prepare for physics step |
| `step()` | During `step()` | Update internal state |
| `after_step()` | After `step()` | Collect observations, check termination |

Managers are registered using `register_manager(name, manager)` and automatically sorted by priority.

Sources:
- [metadrive/engine/base_engine.py:549-561]()
- [metadrive/engine/base_engine.py:64-66]()
- [metadrive/manager/base_manager.py:1-200]()

### Simulation Loop

The simulation loop in `BaseEngine` coordinates managers and physics:

**Step Process**

```mermaid
sequenceDiagram
    participant BE as "BaseEnv"
    participant BEng as "BaseEngine"
    participant Mgrs as "Managers"
    participant PW as "PhysicsWorld"
    participant TM as "TaskMgr"

    BE->>BEng: before_step(actions)
    BEng->>BEng: episode_step += 1
    BEng->>Mgrs: manager.before_step() for each
    Mgrs-->>BEng: step_infos
    
    BE->>BEng: step(decision_repeat)
    loop "decision_repeat times"
        BEng->>Mgrs: manager.step() for each
        BEng->>PW: step_physics_world()
        PW->>PW: doPhysics(dt, 1, dt)
        opt "i < decision_repeat - 1"
            BEng->>TM: record_manager.step()
        end
    end
    BEng->>TM: taskMgr.step() (rendering)
    
    BE->>BEng: after_step()
    BEng->>Mgrs: manager.after_step() for each
    Mgrs-->>BEng: step_infos
```

**Step Methods:**

1. `before_step(external_actions)`: Increments `episode_step`, stores actions in `external_actions`, calls managers' `before_step()`
2. `step(step_num)`: Repeats physics simulation `step_num` times, calling managers' `step()` and `step_physics_world()`
3. `after_step()`: Calls managers' `after_step()` to collect observations and check termination

Sources:
- [metadrive/engine/base_engine.py:416-494]()

### Reset Process

The `reset()` method reinitializes the simulation for a new episode:

**Reset Flow**

1. **Reset Logger**: Clears log buffers
2. **Initialize Episode State**: Sets `episode_step = 0`, `_episode_start_time = time.time()`
3. **Update Recording Flags**: Sets `replay_episode`, `record_episode`, `only_reset_when_replay` from config
4. **Manager Before Reset**: Calls `manager.before_reset()` for each manager to clean up objects
5. **Terrain Before Reset**: Calls `terrain.before_reset()`
6. **Object Clean Check**: Verifies all objects are cleaned up via `_object_clean_check()`
7. **Manager Reset**: Calls `manager.reset()` for each manager to create new objects
8. **Manager After Reset**: Calls `manager.after_reset()` for each manager
9. **Terrain Reset**: Resets terrain to new center position
10. **Skybox Update**: Moves skybox to new center
11. **Rendering Warmup**: Renders 5 frames to avoid rendering glitches
12. **Color Mapping Reset**: Cleans and rebuilds object ID to color mappings

Sources:
- [metadrive/engine/base_engine.py:316-414]()

### Random Seed Management

`BaseEngine` manages random seeds through inheritance from `Randomizable`:

- `seed(random_seed)`: Sets the global random seed, adjusted for curriculum learning
- `generate_seed()`: Generates a random seed for new objects
- `global_random_seed` / `current_seed`: Current random seed value

Curriculum learning is supported through level-based seed offsetting.

Sources:
- [metadrive/engine/base_engine.py:562-598]()

### EngineCore Layer

`EngineCore` (inherited by `BaseEngine`) wraps Panda3D's `ShowBase` and provides:

**Core Components:**

- **PhysicsWorld**: Bullet physics integration with collision callbacks
- **Terrain**: Ground surface with heightmap and semantic map
- **SkyBox**: Environmental background
- **Lighting**: Directional and ambient lights, PSSM shadows
- **Sensors**: Camera system for RGB, depth, semantic rendering
- **TaskManager**: Panda3D task scheduler for rendering loop
- **Force FPS**: Real-time simulation control

**Rendering Modes:**

| Mode | Value | Description |
|------|-------|-------------|
| `RENDER_MODE_NONE` | "none" | No rendering, physics only |
| `RENDER_MODE_OFFSCREEN` | "offscreen" | Render to buffer (for image observations) |
| `RENDER_MODE_ONSCREEN` | "onscreen" | Render to window (for visualization) |

Sources:
- [metadrive/engine/core/engine_core.py:117-366]()
- [metadrive/constants.py:17-19]()

## BaseEngine

BaseEngine extends EngineCore to provide additional functionality specific to MetaDrive, such as managing simulation objects, policies, and tasks.

### Class Structure and Relationship

```mermaid
classDiagram
    class EngineCore {
        +global_config
        +render_frame()
        +step_physics_world()
    }
    
    class Randomizable {
        +seed(random_seed)
        +reset()
    }
    
    class BaseEngine {
        +singleton
        +global_random_seed
        +__init__(global_config)
        +spawn_object(object_class, **kwargs)
        +clear_objects(filter)
        +add_policy(object_id, policy_class)
        +get_policy(object_id)
        +before_step(external_actions)
        +step(step_num)
        +after_step()
        +reset()
    }
    
    EngineCore <|-- BaseEngine
    Randomizable <|-- BaseEngine
```

Sources:
- [metadrive/engine/base_engine.py:41-54]()
- [metadrive/engine/base_engine.py:54-98]()

### Object Lifecycle Management

BaseEngine manages the lifecycle of simulation objects, providing methods for spawning, retrieving, and clearing objects:

```python
def spawn_object(self, object_class, force_spawn=False, auto_fill_random_seed=True, record=True, **kwargs):
    """
    Call this func to spawn one object
    :param object_class: object class
    :param force_spawn: spawn a new object instead of fetching from _dying_objects list
    :param auto_fill_random_seed: whether to set random seed using purely random integer
    :param record: record the spawn information
    :param kwargs: class init parameters
    :return: object spawned
    """
    if ("random_seed" not in kwargs) and auto_fill_random_seed:
        kwargs["random_seed"] = self.generate_seed()
    if force_spawn or object_class.__name__ not in self._dying_objects or len(
            self._dying_objects[object_class.__name__]) == 0:
        obj = object_class(**kwargs)
    else:
        obj = self._dying_objects[object_class.__name__].pop()
        obj.reset(**kwargs)
        if not is_map_related_class(object_class) and ("name" not in kwargs or kwargs["name"] is None):
            obj.random_rename()

    # ... (assign object ID, color, and attach to world)
    
    return obj
```

Sources:
- [metadrive/engine/base_engine.py:126-164]()
- [metadrive/engine/base_engine.py:249-299]()

### Policy Management

BaseEngine manages policies that control the behavior of agents in the simulation:

```python
def add_policy(self, object_id, policy_class, *args, **kwargs):
    policy = policy_class(*args, **kwargs)
    self._object_policies[object_id] = policy
    if self.record_episode:
        assert self.record_manager is not None, "No record manager"
        self.record_manager.add_policy_info(object_id, policy_class, *args, **kwargs)
    return policy

def get_policy(self, object_id):
    """
    Return policy of specific object with id
    :param object_id: a filter function, only return objects satisfying this condition
    :return: policy
    """
    if object_id in self._object_policies:
        return self._object_policies[object_id]
    else:
        # print("Can not find the policy for object(id: {})".format(object_id))
        return None
```

Sources:
- [metadrive/engine/base_engine.py:98-125]()

### Simulation Stepping

BaseEngine provides methods for advancing the simulation:

```python
def before_step(self, external_actions: Dict[AnyStr, np.array]):
    """
    Entities make decision here, and prepare for step
    All entities can access this global manager to query or interact with others
    :param external_actions: Dict[agent_id:action]
    :return:
    """
    self.episode_step += 1
    step_infos = {}
    self.external_actions = external_actions
    for manager in self.managers.values():
        new_step_infos = manager.before_step()
        step_infos = concat_step_infos([step_infos, new_step_infos])
    return step_infos

def step(self, step_num: int = 1) -> None:
    """
    Step the dynamics of each entity on the road.
    :param step_num: Decision of all entities will repeat *step_num* times
    """
    for i in range(step_num):
        # simulate or replay
        for name, manager in self.managers.items():
            if name != "record_manager":
                manager.step()
        self.step_physics_world()
        # ... (recording and rendering)

    #  Do rendering
    self.task_manager.step()
    if self.on_screen_message is not None:
        self.on_screen_message.render()

def after_step(self, *args, **kwargs) -> Dict:
    """
    Update states after finishing movement
    :return: if this episode is done
    """
    step_infos = {}
    if self.record_episode:
        assert list(self.managers.keys())[-1] == "record_manager", "Record Manager should have lowest priority"
    for manager in self.managers.values():
        new_step_info = manager.after_step(*args, **kwargs)
        step_infos = concat_step_infos([step_infos, new_step_info])
    self.interface.after_step()
    return step_infos
```

Sources:
- [metadrive/engine/base_engine.py:416-429]()
- [metadrive/engine/base_engine.py:431-461]()
- [metadrive/engine/base_engine.py:463-494]()

### Manager System

BaseEngine uses a manager system to organize different aspects of the simulation:

```python
def register_manager(self, manager_name: str, manager):
    """
    Add a manager to BaseEngine, then all objects can communicate with this class
    :param manager_name: name shouldn't exist in self._managers and not be same as any class attribute
    :param manager: subclass of BaseManager
    """
    assert manager_name not in self._managers, "Manager {} already exists in BaseEngine, Use update_manager() to " \
                                               "overwrite".format(manager_name)
    assert not hasattr(self, manager_name), "Manager name can not be same as the attribute in BaseEngine"
    self._managers[manager_name] = manager
    setattr(self, manager_name, manager)
    self._managers = OrderedDict(sorted(self._managers.items(), key=lambda k_v: k_v[-1].PRIORITY))
```

Sources:
- [metadrive/engine/base_engine.py:549-561]()

## Interaction Between BaseEnv and BaseEngine

The relationship between `BaseEnv` and `BaseEngine` is a key aspect of MetaDrive's architecture. `BaseEnv` provides the RL interface, while `BaseEngine` orchestrates the simulation.

### Access Pattern

`BaseEnv` accesses `BaseEngine` through the `engine` property (lazy singleton pattern):

```python
@property
def engine(self):
    from metadrive.engine.engine_utils import get_engine
    return get_engine()
```

The `get_engine()` function returns the singleton `BaseEngine` instance created during `initialize_engine()`.

Sources:
- [metadrive/envs/base_env.py:426-429]()
- [metadrive/engine/engine_utils.py:32-38]()

### Data Flow During Step

**Complete Step Flow**

```mermaid
sequenceDiagram
    participant Agent as "Agent/Policy"
    participant BE as "BaseEnv"
    participant BEng as "BaseEngine"
    participant AM as "AgentManager"
    participant V as "BaseVehicle"
    participant PW as "PhysicsWorld"
    participant Obs as "Observation"
    
    Agent->>BE: step(action)
    BE->>BE: _preprocess_actions(action)
    
    Note over BE,BEng: Before Step Phase
    BE->>BEng: before_step(actions)
    BEng->>BEng: episode_step += 1
    BEng->>BEng: external_actions = actions
    BEng->>AM: before_step()
    AM->>AM: try_actuate_agent(actions)
    AM->>V: before_step(action)
    V->>V: _set_action(action)
    AM-->>BEng: step_infos
    BEng-->>BE: step_infos
    
    Note over BE,BEng: Physics Step Phase
    BE->>BEng: step(decision_repeat)
    loop "decision_repeat times"
        BEng->>AM: step()
        BEng->>PW: step_physics_world()
        PW->>PW: doPhysics(dt)
    end
    BEng->>BEng: taskMgr.step() (render)
    
    Note over BE,BEng: After Step Phase
    BE->>BEng: after_step()
    BEng->>AM: after_step()
    AM->>V: after_step()
    V->>V: _state_check()
    V->>V: update_dist_to_left_right()
    AM-->>BEng: step_infos
    BEng-->>BE: step_infos
    
    Note over BE,Obs: Observation Collection
    BE->>Obs: observe(vehicle)
    Obs-->>BE: observation
    BE->>BE: reward_function(agent_id)
    BE->>BE: done_function(agent_id)
    BE->>BE: cost_function(agent_id)
    BE-->>Agent: obs, reward, terminated, truncated, info
```

Sources:
- [metadrive/envs/base_env.py:435-473]()
- [metadrive/engine/base_engine.py:416-494]()
- [metadrive/manager/agent_manager.py:100-250]()
- [metadrive/component/vehicle/base_vehicle.py:210-278]()

### Data Flow During Reset

**Complete Reset Flow**

```mermaid
sequenceDiagram
    participant User
    participant BE as "BaseEnv"
    participant BEng as "BaseEngine"
    participant MM as "MapManager"
    participant AM as "AgentManager"
    participant V as "BaseVehicle"
    participant Obs as "Observation"
    
    User->>BE: reset(seed)
    BE->>BE: lazy_init() (first call only)
    BE->>BEng: seed(seed)
    BE->>BEng: reset()
    
    Note over BEng,AM: Before Reset Phase
    BEng->>BEng: episode_step = 0
    BEng->>MM: before_reset()
    MM->>MM: clear_objects([map_id])
    BEng->>AM: before_reset()
    AM->>AM: clear_objects([agent_ids])
    
    Note over BEng,AM: Reset Phase
    BEng->>MM: reset()
    MM->>MM: spawn_object(Map)
    MM-->>BEng: map_id
    BEng->>AM: reset()
    AM->>AM: spawn_object(Vehicle)
    AM->>V: reset(spawn_config)
    V->>V: set_position(position)
    V->>V: add_navigation()
    AM-->>BEng: agent_ids
    
    Note over BEng,AM: After Reset Phase
    BEng->>MM: after_reset()
    BEng->>AM: after_reset()
    AM->>V: after_step()
    AM-->>BEng: step_infos
    BEng->>BEng: terrain.reset(center_p)
    BEng->>BEng: graphicsEngine.renderFrame() x5
    BEng-->>BE: step_infos
    
    Note over BE,Obs: Observation Collection
    BE->>Obs: reset(env, vehicle)
    BE->>Obs: observe(vehicle)
    Obs-->>BE: observation
    BE->>BE: reward_function(agent_id)
    BE->>BE: done_function(agent_id)
    BE-->>User: observation, info
```

Sources:
- [metadrive/envs/base_env.py:512-596]()
- [metadrive/engine/base_engine.py:316-414]()

### Simulation Lifecycle

The lifecycle of a simulation in MetaDrive involves several key stages:

1. **Initialization**: BaseEnv is created with a configuration
2. **Lazy Initialization**: Engine is created when needed (first reset or render)
3. **Reset**: Environment is reset for a new episode
4. **Stepping**: Actions are processed, and the simulation is advanced
5. **Termination**: Episode ends when termination conditions are met
6. **Cleanup**: Resources are freed when the environment is closed

Sources:
- [metadrive/envs/base_env.py:407-424]()
- [metadrive/envs/base_env.py:512-547]()
- [metadrive/envs/base_env.py:435-473]()
- [metadrive/envs/base_env.py:645-647]()

## Configuration System

MetaDrive uses a comprehensive configuration system to customize environment behavior. BaseEnv defines a large set of default configurations, and users can override these with their own settings.

### Default Configuration Structure

The default configuration is organized into several categories:

```
BASE_DEFAULT_CONFIG = {
    # Agent configuration
    "random_agent_model": False,
    "agent_configs": {...},
    
    # Multi-agent configuration
    "num_agents": 1,
    "is_multi_agent": False,
    "allow_respawn": False,
    
    # Action/Control configuration
    "agent_policy": EnvInputPolicy,
    "manual_control": False,
    "discrete_action": False,
    
    # Observation configuration
    "norm_pixel": True,
    "stack_size": 3,
    "image_observation": False,
    
    # Termination configuration
    "horizon": None,
    "truncate_as_terminate": False,
    
    # Camera configuration
    "camera_height": 2.2,
    "camera_dist": 7.5,
    
    # Vehicle configuration
    "vehicle_config": {...},
    
    # Sensor configuration
    "sensors": {...},
    
    # Engine configuration
    "use_render": False,
    "window_size": (1200, 900),
    "physics_world_step_size": 2e-2,
    "decision_repeat": 5,
    
    # Terrain configuration
    "map_region_size": 2048,
    "height_scale": 50,
    
    # Debug configuration
    "debug": False,
    "log_level": logging.INFO,
    
    # GUI configuration
    "show_fps": True,
    "show_interface": True,
    
    # Record/Replay configuration
    "record_episode": False,
    "replay_episode": None,
    
    # Randomization
    "num_scenarios": 1
}
```

Sources:
- [metadrive/envs/base_env.py:34-276]()

### Configuration Processing

BaseEnv includes a method for post-processing configuration to ensure consistency and handle special cases:

```python
def _post_process_config(self, config):
    """Add more special process to merged config"""
    # Cancel interface panel
    self.logger.info("Environment: {}".format(self.__class__.__name__))
    self.logger.info("MetaDrive version: {}".format(VERSION))
    if not config["show_interface"]:
        config["interface_panel"] = []

    # Adjust terrain
    n = config["map_region_size"]
    assert (n & (n - 1)) == 0 and 512 <= n <= 4096, "map_region_size should be pow of 2 and < 2048."
    TerrainProperty.map_region_size = config["map_region_size"]

    # ... (more configuration processing)
    
    return config
```

Sources:
- [metadrive/envs/base_env.py:324-399]()

## Summary

BaseEnv and EngineCore form the foundation of the MetaDrive simulator. BaseEnv provides a Gymnasium-compatible interface for reinforcement learning, while EngineCore handles rendering, physics, and other aspects of the 3D simulation. Together, they enable the creation of customizable driving environments for autonomous driving research.

Key features include:
- Support for single-agent and multi-agent environments
- Customizable observations, rewards, and termination conditions
- Flexible configuration system
- Support for different rendering modes (onscreen, offscreen, none)
- Integration with Panda3D for high-quality 3D rendering and physics

The modular design of MetaDrive, with clear separation of environment interface and simulation engine, allows for easy extension and customization for different research needs.

---

# Page: Simulation Loop and Stepping

# Simulation Loop

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/engine/core/manual_controller.py](metadrive/engine/core/manual_controller.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/manager/agent_manager.py](metadrive/manager/agent_manager.py)
- [metadrive/obs/top_down_obs_impl.py](metadrive/obs/top_down_obs_impl.py)
- [metadrive/policy/manual_control_policy.py](metadrive/policy/manual_control_policy.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)

</details>



The simulation loop in MetaDrive is the core mechanism that advances the state of the virtual environment, processes physics interactions, and produces observations for agents. This page explains the structure and flow of the simulation loop, detailing how it processes actions from agents, updates the physics world, and returns environment observations.

For information on specific environment types, see [Environment Types](#4). For information on the configuration system that influences the simulation loop behavior, see [Configuration System](#3.3).

## Overview of the Simulation Loop

The simulation loop in MetaDrive follows the standard OpenAI Gym interface, where an agent provides actions that are processed by the environment to produce new observations, rewards, and other information. The loop can be summarized as follows:

```mermaid
flowchart TD
    A["Agent(s) Provide Actions"] --> B["Environment Processes Actions"]
    B --> C["Physics Simulation Runs"]
    C --> D["Environment Updates State"]
    D --> E["Generate Observations, Rewards, etc."]
    E --> F["Return Results to Agent(s)"]
    F --> A
```

At a more detailed level, the simulation loop in MetaDrive is implemented through a sequence of function calls that handle different aspects of the simulation:

```mermaid
sequenceDiagram
    participant Agent
    participant BaseEnv
    participant Engine
    participant PhysicsWorld
    participant Managers
    
    Agent->>BaseEnv: step(actions)
    BaseEnv->>BaseEnv: _preprocess_actions(actions)
    BaseEnv->>Engine: before_step(actions)
    Engine->>Managers: before_step()
    
    BaseEnv->>Engine: step(decision_repeat)
    loop For each physics step
        Engine->>Managers: step()
        Engine->>PhysicsWorld: doPhysics(dt)
    end
    
    BaseEnv->>Engine: after_step()
    Engine->>Managers: after_step()
    
    BaseEnv->>BaseEnv: _get_step_return()
    BaseEnv-->>Agent: Return observations, rewards, terminations, truncations, info
```

Sources: [metadrive/envs/base_env.py:434-442](). [metadrive/envs/base_env.py:460-473](). [metadrive/engine/base_engine.py:430-461]().

## Step Function Details

The entry point to the simulation loop is the `step()` method in the `BaseEnv` class. This method takes actions from agents and returns the results of the simulation step.

```mermaid
flowchart TD
    A["step(actions)"] --> B["_preprocess_actions(actions)"]
    B --> C["_step_simulator(actions)"]
    C --> D["_get_step_return()"]
    D --> E["Return obs, rewards, terminations, truncations, info"]
```

The step function performs three main tasks:
1. **Preprocess actions**: Converts actions into a standard format and validates them
2. **Step the simulator**: Advances the simulation through the engine
3. **Get step return**: Collects observations, rewards, termination signals, and information

Sources: [metadrive/envs/base_env.py:434-442]().

### Action Preprocessing

Actions are first preprocessed to ensure they are in the correct format for the simulation. For single-agent environments, the action is wrapped into a dictionary mapping the agent ID to its action. For multi-agent environments, the actions dictionary is verified to ensure it contains actions for all active agents.

```python
def _preprocess_actions(self, actions: Union[np.ndarray, Dict[AnyStr, np.ndarray], int]) 
            -> Union[np.ndarray, Dict[AnyStr, np.ndarray], int]:
    if not self.is_multi_agent:
        actions = {v_id: actions for v_id in self.agents.keys()}
    else:
        if self.config["action_check"]:
            # Check whether some actions are not provided
            given_keys = set(actions.keys())
            have_keys = set(self.agents.keys())
            assert given_keys == have_keys, "The input actions: {} have incompatible keys with existing {}!".format(
                given_keys, have_keys
            )
        else:
            # Filter out actions for agents that no longer exist
            actions = {v_id: actions[v_id] for v_id in self.agents.keys()}
    return actions
```

Sources: [metadrive/envs/base_env.py:442-460]().

## Core Simulation Process

The core of the simulation process happens in the `_step_simulator()` method, which coordinates three main phases:

```mermaid
flowchart LR
    A["before_step(actions)"] --> B["engine.step(decision_repeat)"] --> C["after_step()"]
```

### Pre-simulation Phase (before_step)

The pre-simulation phase prepares all entities for the upcoming physics simulation. During this phase:

1. The engine receives the actions and updates the internal state of all entities
2. Vehicle controls (steering, throttle, brake) are set based on the actions
3. All managers run their `before_step()` methods to prepare their managed objects

```python
def before_step(self, action=None):
    """
    Save info and make decision before action
    """
    self._init_step_info()
    action, step_info = self._preprocess_action(action)

    self.last_position = self.position
    self.last_velocity = self.velocity
    self.last_speed = self.speed
    self.last_heading_dir = self.heading
    if action is not None:
        self.last_current_action.append(action)
    self._set_action(action)
    return step_info
```

Sources: [metadrive/component/vehicle/base_vehicle.py:210-231](). [metadrive/engine/base_engine.py:416-428]().

### Physics Simulation (engine.step)

The physics simulation phase advances the simulation state by a specified number of steps (defined by `decision_repeat`):

```mermaid
flowchart TD
    A["engine.step(decision_repeat)"] --> B["Loop for decision_repeat times"]
    B --> C["Call step() on all managers"]
    C --> D["step_physics_world()"]
    D --> E["PhysicsWorld.doPhysics(dt)"]
```

During each physics step:
1. All managers' `step()` methods are called to update their objects
2. The physics world is stepped forward by a small time increment (`dt`)
3. Bullet physics engine calculates collisions and updates positions

The default physics world step size is 0.02 seconds, and by default, this step is repeated 5 times per `env.step()` call (configurable via the `decision_repeat` parameter), resulting in a total time step of 0.1 seconds per environment step.

Sources: [metadrive/engine/base_engine.py:430-461](). [metadrive/engine/core/engine_core.py:385-387]().

### Post-simulation Phase (after_step)

After the physics simulation completes, the post-simulation phase:

1. Updates the state of all entities based on the physics simulation results
2. Detects collisions and other interactions that occurred during the physics step
3. Collects information about the current state of the environment
4. Checks termination conditions (crashes, out-of-road, etc.)

For vehicles, this phase includes:
- Updating navigation information
- Checking state (collisions, lane line detection, etc.)
- Calculating energy consumption
- Determining if the vehicle is out of its route

```python
def after_step(self):
    if self.navigation and self.config["navigation_module"]:
        self.navigation.update_localization(self)
    self._state_check()
    self.update_dist_to_left_right()
    step_energy, episode_energy = self._update_energy_consumption()
    self.out_of_route = self._out_of_route()
    step_info = self._update_overtake_stat()
    # ... additional state updates and information collection
    return step_info
```

Sources: [metadrive/component/vehicle/base_vehicle.py:233-278](). [metadrive/engine/base_engine.py:462-493]().

## Data Flow and Return Values

After the simulation step completes, the `_get_step_return()` method collects the results:

```mermaid
flowchart TD
    A["_get_step_return()"] --> B["Collect observations for each agent"]
    A --> C["Calculate rewards"]
    A --> D["Check termination conditions"]
    A --> E["Calculate cost information"]
    A --> F["Compile step information"]
    B & C & D & E & F --> G["Return results"]
```

The method returns a tuple containing:
1. **Observations**: Current state information for the agent(s)
2. **Rewards**: Reward signals based on agent actions and outcomes
3. **Terminations**: Boolean flags indicating if episodes have terminated
4. **Truncations**: Boolean flags indicating if episodes were truncated (e.g., due to maximum steps)
5. **Info**: Additional information about the step

For multi-agent environments, these returns are dictionaries mapping agent IDs to their respective values. For single-agent environments, the values are unwrapped from the dictionary.

Sources: [metadrive/envs/base_env.py:606-643]().

## Simulation Time and Step Frequency

MetaDrive uses two key parameters to control the simulation time:

```mermaid
flowchart TD
    A["physics_world_step_size (default: 0.02s)"] -->|"Defines the physics\nintegration step size"| C["Physics Simulation Accuracy"]
    B["decision_repeat (default: 5)"] -->|"Number of physics steps\nper environment step"| D["Environment Time Granularity"]
    A & B -->|"Total time advanced\nper environment step"| E["env_step_time = physics_world_step_size * decision_repeat (0.1s)"]
```

- **physics_world_step_size**: Defines the time increment (in seconds) for each physics world step. Smaller values provide more accurate physics simulation but require more computation. Default is 0.02 seconds.
- **decision_repeat**: Defines how many physics steps to take for each environment step. Default is 5, meaning each call to `env.step()` advances the simulation by 0.1 seconds.

These parameters can be adjusted in the environment configuration:

```python
env = MetaDriveEnv({
    "physics_world_step_size": 0.01,  # Smaller for more accurate physics
    "decision_repeat": 10             # More steps per env.step()
})
```

Sources: [metadrive/envs/base_env.py:189-190](). [metadrive/engine/core/engine_core.py:385-387]().

## Interaction with Other Systems

The simulation loop interacts with several other systems in MetaDrive:

```mermaid
flowchart LR
    subgraph "Simulation Loop"
        A["before_step()"]
        B["physics simulation"]
        C["after_step()"]
    end
    
    subgraph "Manager System"
        D["AgentManager"]
        E["MapManager"]
        F["TrafficManager"]
    end
    
    subgraph "Physics System"
        G["BulletWorld"]
        H["CollisionCallbacks"]
    end
    
    subgraph "Observation System"
        I["Sensors"]
        J["Observations"]
    end
    
    A --> D & E & F
    B --> G --> H
    C --> D & E & F
    C --> I --> J
```

- **Manager System**: Different managers handle specific aspects of the simulation (agents, map, traffic, etc.)
- **Physics System**: Uses Bullet Physics to simulate vehicle dynamics and collisions
- **Observation System**: Generates observations from the environment state after simulation

These systems work together to create a complete simulation environment that can be used for training and evaluating autonomous driving agents.

Sources: [metadrive/envs/base_env.py:772-783](). [metadrive/engine/base_engine.py:416-493]().

## Reset Function and Simulation Initialization

The simulation loop can be reset using the `reset()` method, which initializes a new episode:

```mermaid
flowchart TD
    A["reset(seed)"] --> B["lazy_init() (if first call)"]
    B --> C["_reset_global_seed(seed)"]
    C --> D["engine.reset()"]
    D --> E["reset_sensors()"]
    E --> F["_get_reset_return()"]
```

The reset process:
1. Initializes the engine if this is the first call to reset
2. Sets the random seed for deterministic simulation
3. Resets the engine, which in turn resets all managers
4. Resets sensors to their initial positions
5. Returns initial observations and information

This process ensures that each episode starts with a clean state, and the deterministic nature of the simulation means that the same seed will produce the same episode.

Sources: [metadrive/envs/base_env.py:512-547]().

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/debug_mode.ipynb](documentation/source/debug_mode.ipynb)
- [metadrive/component/pgblock/pg_block.py](metadrive/component/pgblock/pg_block.py)
- [metadrive/component/road_network/base_road_network.py](metadrive/component/road_network/base_road_network.py)
- [metadrive/component/road_network/edge_road_network.py](metadrive/component/road_network/edge_road_network.py)
- [metadrive/component/road_network/node_road_network.py](metadrive/component/road_network/node_road_network.py)
- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/tests/test_component/test_lane_line_detector.py](metadrive/tests/test_component/test_lane_line_detector.py)
- [metadrive/tests/test_export_record_scenario/test_connectivity.py](metadrive/tests/test_export_record_scenario/test_connectivity.py)
- [metadrive/tests/test_functionality/_test_load_carla_town.py](metadrive/tests/test_functionality/_test_load_carla_town.py)
- [metadrive/tests/test_functionality/test_memory_leak_engine.py](metadrive/tests/test_functionality/test_memory_leak_engine.py)
- [metadrive/tests/test_functionality/test_memory_leak_pg_map.py](metadrive/tests/test_functionality/test_memory_leak_pg_map.py)
- [metadrive/tests/test_functionality/test_read_data.py](metadrive/tests/test_functionality/test_read_data.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)
- [metadrive/utils/config.py](metadrive/utils/config.py)

</details>



## Purpose and Scope

The Configuration System in MetaDrive provides a centralized, type-safe mechanism for managing simulation parameters across all components. It handles default configuration values, user overrides, type checking, validation, and post-processing to ensure consistent and correct simulation setup. This system is used throughout the codebase to configure environments, vehicles, sensors, rendering, physics, and all other simulation aspects.

For information about specific environment types and their specialized configurations, see [Environment Types](#4). For sensor-specific configuration details, see [Sensors and Observations](#6).

---

## Config Class Architecture

The `Config` class ([metadrive/utils/config.py:70-186]()) is the core configuration container that wraps a dictionary and provides type safety, validation, and merging capabilities.

### Core Features

| Feature | Description | Method |
|---------|-------------|--------|
| **Type Checking** | Validates value types match initial declaration | `_set_item()` |
| **Nested Configs** | Supports hierarchical configuration structures | `_internal_dict_to_config()` |
| **Safe Updates** | Merges new values while preserving structure | `update()` |
| **Serialization** | Converts to plain dict or JSON-compatible format | `get_dict()`, `get_serializable_dict()` |
| **Type Registration** | Allows mixed types for specific keys | `register_type()` |
| **Immutability** | Optional unchangeable mode for safety | `unchangeable` parameter |

### Config Class Methods

```mermaid
graph TB
    Config["Config Class"]
    
    Config --> Init["__init__(config, unchangeable)"]
    Config --> Update["update(new_dict, allow_add_new_key, stop_recursive_update)"]
    Config --> GetDict["get_dict()"]
    Config --> GetSerial["get_serializable_dict()"]
    Config --> RegisterType["register_type(key, *types)"]
    Config --> Copy["copy()"]
    Config --> Clear["clear()"]
    
    Init --> InternalConvert["_internal_dict_to_config()"]
    Init --> SetItem["_set_item(k, v, allow_overwrite)"]
    
    Update --> CheckKeys["_check_keys()"]
    Update --> RecursiveCheck["_recursive_check_keys()"]
    
    GetDict --> ConfigToDict["config_to_dict()"]
    GetSerial --> ConfigToDict
    
    SetItem --> TypeCheck["Type validation"]
    SetItem --> RecursiveConvert["Recursive Config conversion"]
```

**Sources:** [metadrive/utils/config.py:70-186](), [metadrive/utils/config.py:10-67]()

---

## Default Configuration Structure

The base environment defines `BASE_DEFAULT_CONFIG` ([metadrive/envs/base_env.py:34-276]()), which serves as the template for all MetaDrive configurations. This dictionary is organized into logical sections:

### Configuration Categories

```mermaid
graph LR
    BASE["BASE_DEFAULT_CONFIG"]
    
    BASE --> Agent["Agent Config"]
    BASE --> MultiAgent["Multi-Agent Config"]
    BASE --> Action["Action/Control Config"]
    BASE --> Obs["Observation Config"]
    BASE --> Term["Termination Config"]
    BASE --> Camera["Main Camera Config"]
    BASE --> Vehicle["Vehicle Config"]
    BASE --> Sensors["Sensors Config"]
    BASE --> Engine["Engine Core Config"]
    BASE --> Terrain["Terrain Config"]
    BASE --> Debug["Debug Config"]
    BASE --> GUI["GUI Config"]
    BASE --> Record["Record/Replay Config"]
    BASE --> Random["Randomization Config"]
    
    Vehicle --> VehicleModel["vehicle_model"]
    Vehicle --> VehicleNav["navigation_module"]
    Vehicle --> VehicleSensors["lidar, side_detector, etc"]
    Vehicle --> VehicleSpawn["spawn_lane_index, spawn_position_heading"]
    
    Engine --> Render["use_render, window_size"]
    Engine --> Physics["physics_world_step_size, decision_repeat"]
    Engine --> Performance["image_on_cuda, multi_thread_render"]
```

**Sources:** [metadrive/envs/base_env.py:34-276]()

### Key Configuration Sections

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| **Agent** | Agent-specific settings | `random_agent_model`, `agent_configs` |
| **Multi-Agent** | MARL environment settings | `num_agents`, `is_multi_agent`, `allow_respawn`, `delay_done` |
| **Action/Control** | Action space and input | `agent_policy`, `manual_control`, `discrete_action` |
| **Observation** | Observation space setup | `image_observation`, `agent_observation`, `norm_pixel`, `stack_size` |
| **Termination** | Episode termination rules | `horizon`, `truncate_as_terminate` |
| **Main Camera** | Chase camera settings | `camera_height`, `camera_dist`, `camera_pitch`, `camera_smooth` |
| **Vehicle** | Vehicle properties | `vehicle_model`, `enable_reverse`, `show_navi_mark`, `spawn_lane_index` |
| **Sensors** | Sensor registration | `sensors` dict mapping sensor IDs to `(SensorClass, *args)` |
| **Engine Core** | Rendering and physics | `use_render`, `physics_world_step_size`, `force_destroy` |
| **Terrain** | Map and terrain | `map_region_size`, `height_scale`, `show_crosswalk` |
| **Debug** | Debugging options | `debug`, `debug_physics_world`, `pstats`, `log_level` |
| **GUI** | Interface elements | `show_fps`, `show_logo`, `interface_panel` |
| **Record/Replay** | Episode recording | `record_episode`, `replay_episode`, `only_reset_when_replay` |

**Sources:** [metadrive/envs/base_env.py:34-276]()

---

## Configuration Lifecycle

The configuration system follows a well-defined lifecycle from user input to component initialization:

### Configuration Flow Diagram

```mermaid
graph TD
    User["User-provided config dict"]
    DefaultConfig["BaseEnv.default_config()"]
    Merge["Config.update()"]
    PostProcess["_post_process_config()"]
    GlobalConfig["initialize_global_config()"]
    EngineInit["BaseEngine.__init__(global_config)"]
    ComponentInit["Component config inheritance"]
    
    User --> Merge
    DefaultConfig --> Merge
    Merge --> PostProcess
    PostProcess --> GlobalConfig
    GlobalConfig --> EngineInit
    EngineInit --> ComponentInit
    
    PostProcess --> ValidateValues["Validate config values"]
    PostProcess --> AdjustDependent["Adjust dependent settings"]
    PostProcess --> OptimizeSensors["Optimize sensor creation"]
    PostProcess --> DetermineRenderMode["Determine render mode"]
    PostProcess --> LogInfo["Log configuration info"]
    
    ComponentInit --> VehicleConfig["Vehicle config"]
    ComponentInit --> SensorConfig["Sensor config"]
    ComponentInit --> ManagerConfig["Manager config"]
```

**Sources:** [metadrive/envs/base_env.py:288-399](), [metadrive/engine/engine_utils.py]()

### Initialization Sequence

#### 1. Environment Creation

When creating an environment, the configuration merging happens in `BaseEnv.__init__()` ([metadrive/envs/base_env.py:288-298]()):

```python
# User provides config
config = {"num_scenarios": 10, "use_render": True, ...}

# Environment initialization
env = MetaDriveEnv(config)
```

Internally, this triggers:

1. Retrieves default config via `self.default_config()` ([metadrive/envs/base_env.py:284-285]())
2. Merges user config: `merged_config = self.default_config().update(config, False, ["agent_configs", "sensors"])` ([metadrive/envs/base_env.py:293]())
3. Post-processes the merged config: `global_config = self._post_process_config(merged_config)` ([metadrive/envs/base_env.py:294]())
4. Stores as `self.config` ([metadrive/envs/base_env.py:296]())

#### 2. Configuration Post-Processing

The `_post_process_config()` method ([metadrive/envs/base_env.py:324-399]()) performs several critical operations:

```mermaid
graph TD
    PostProcess["_post_process_config()"]
    
    PostProcess --> CancelInterface["Cancel interface panel if show_interface=False"]
    PostProcess --> ValidateTerrain["Validate map_region_size"]
    PostProcess --> OptimizeSensors["Filter sensors for none-screen mode"]
    PostProcess --> CheckMainCamera["Add main_camera sensor if needed"]
    PostProcess --> MergeDashboard["Merge dashboard into sensors"]
    PostProcess --> MergeSensorDefaults["Merge default sensor configs"]
    PostProcess --> DetermineRender["Determine _render_mode"]
    
    ValidateTerrain --> TerrainProp["Set TerrainProperty.map_region_size"]
    DetermineRender --> OnScreen["RENDER_MODE_ONSCREEN if use_render"]
    DetermineRender --> OffScreen["RENDER_MODE_OFFSCREEN if cameras present"]
    DetermineRender --> None["RENDER_MODE_NONE otherwise"]
```

**Sources:** [metadrive/envs/base_env.py:324-399]()

Key post-processing operations:

- **Interface Adjustment** ([metadrive/envs/base_env.py:329-330]()): Disables interface panel if `show_interface=False`
- **Terrain Validation** ([metadrive/envs/base_env.py:333-335]()): Ensures `map_region_size` is a power of 2 between 512 and 4096
- **Sensor Optimization** ([metadrive/envs/base_env.py:343-349]()): Removes camera sensors when not rendering and not using image observation
- **Sensor Merging** ([metadrive/envs/base_env.py:356-369]()): Adds dashboard to sensors and merges with default sensor configs
- **Render Mode Detection** ([metadrive/envs/base_env.py:383-392]()): Automatically determines onscreen/offscreen/none rendering mode

#### 3. Global Config Initialization

After post-processing, the config is registered globally via `initialize_global_config()` ([metadrive/engine/engine_utils.py]()), making it accessible throughout the engine and all components.

#### 4. Engine Initialization

The `BaseEngine` receives the global config ([metadrive/engine/base_engine.py:54-96]()):

```python
def __init__(self, global_config):
    self.try_pull_asset()
    EngineCore.__init__(self, global_config)
    # ... engine setup using global_config
```

The `EngineCore` uses the config to set up Panda3D, physics, rendering, and other core systems ([metadrive/engine/core/engine_core.py:117-369]()).

#### 5. Component Configuration Inheritance

Individual components (vehicles, sensors, managers) receive configuration either:
- From the global config directly
- Through component-specific config dictionaries (e.g., `vehicle_config`, `sensors`)
- By merging global defaults with instance-specific overrides

**Sources:** [metadrive/envs/base_env.py:288-425](), [metadrive/engine/base_engine.py:54-96](), [metadrive/engine/core/engine_core.py:117-369]()

---

## Configuration Merging and Type Checking

### Update Mechanism

The `Config.update()` method ([metadrive/utils/config.py:126-175]()) provides flexible merging with several key features:

```mermaid
graph TD
    UpdateCall["config.update(new_dict, allow_add_new_key, stop_recursive_update)"]
    
    UpdateCall --> CheckEmpty["Check if new_dict is empty"]
    CheckEmpty -->|Empty| Return["Return self"]
    CheckEmpty -->|Not Empty| CheckKeys["_check_keys() if not allow_add_new_key"]
    
    CheckKeys --> RecursiveUpdate["Recursively update nested configs"]
    RecursiveUpdate --> SpecialKeys["Handle stop_recursive_update keys"]
    SpecialKeys --> TypeCheck["Type checking via _set_item()"]
    
    TypeCheck -->|Type Mismatch| Error["Raise TypeError"]
    TypeCheck -->|Type OK| SetValue["Update value"]
    
    SpecialKeys --> DirectReplace["Directly replace for special keys"]
```

**Sources:** [metadrive/utils/config.py:126-175]()

### Type Checking System

Type checking is enforced in `_set_item()` ([metadrive/utils/config.py:177-206]()):

1. **Initial Type Registration**: When a key is first set, its type is recorded in `self._types[key]`
2. **Subsequent Checks**: Future updates verify the new value's type matches the registered type(s)
3. **Special Cases**:
   - If initial value is `None`, type checking is disabled for that key
   - Use `register_type()` to explicitly allow multiple types: `config.register_type("my_key", int, str, type(None))`

Example type checking behavior:

```python
# Initial assignment sets type
config = Config({"max_speed": 100})  # Registers int type for "max_speed"

# Valid update (same type)
config.update({"max_speed": 120})  # OK

# Invalid update (different type)
config.update({"max_speed": "fast"})  # Raises TypeError

# Allowing multiple types
config.register_type("value", int, str, type(None))
config["value"] = 100  # OK
config["value"] = "text"  # OK
config["value"] = None  # OK
```

**Sources:** [metadrive/utils/config.py:177-206]()

### Nested Configuration Handling

Nested dictionaries are automatically converted to `Config` objects ([metadrive/utils/config.py:208-221]()), enabling recursive type checking and updates throughout the configuration hierarchy:

```python
# Nested dict becomes nested Config
config = Config({
    "vehicle_config": {
        "vehicle_model": "default",
        "enable_reverse": False
    }
})

# Access nested config
vehicle_cfg = config["vehicle_config"]  # Returns a Config object
print(type(vehicle_cfg))  # <class 'Config'>

# Nested updates work recursively
config.update({
    "vehicle_config": {
        "enable_reverse": True  # Updates only this key
    }
})
```

**Sources:** [metadrive/utils/config.py:208-221](), [metadrive/utils/config.py:126-175]()

---

## Configuration Usage Patterns

### Accessing Global Configuration

Components throughout MetaDrive access configuration in standardized ways:

```mermaid
graph TD
    GlobalConfig["Global Config"]
    
    GlobalConfig --> EngineAccess["BaseEngine.global_config"]
    GlobalConfig --> UtilAccess["get_global_config()"]
    
    EngineAccess --> Manager["Managers"]
    EngineAccess --> Terrain["Terrain"]
    EngineAccess --> PhysicsWorld["PhysicsWorld"]
    
    UtilAccess --> Vehicle["BaseVehicle"]
    UtilAccess --> Objects["BaseObject"]
    UtilAccess --> Sensors["Sensors"]
    
    Vehicle --> VehicleSpecific["vehicle_config from global"]
    Sensors --> SensorSpecific["sensors dict from global"]
```

**Sources:** [metadrive/engine/base_engine.py:54-96](), [metadrive/engine/engine_utils.py]()

### Vehicle Configuration

Vehicles receive configuration through a two-level hierarchy ([metadrive/component/vehicle/base_vehicle.py:115-196]()):

1. **Global Vehicle Config**: `engine.global_config["vehicle_config"]` provides defaults
2. **Instance Config**: Passed to `BaseVehicle.__init__(vehicle_config=...)`
3. **Merging**: Instance config updates global config via `self.update_config(vehicle_config)` ([metadrive/component/vehicle/base_vehicle.py:138]())

Example:

```python
# Global vehicle config in environment
env_config = {
    "vehicle_config": {
        "vehicle_model": "default",
        "show_navi_mark": True,
        "lidar": {"num_lasers": 240, "distance": 50}
    }
}

# Instance-specific override in agent_configs
env_config["agent_configs"] = {
    "agent0": {
        "vehicle_model": "xl",  # Override for this agent
        "spawn_lane_index": ("1C0_1_", "1C0_0_", 0)
    }
}
```

The ego vehicle config is constructed as: `env_config["vehicle_config"].update(env_config["agent_configs"]["default_agent"])` ([metadrive/envs/base_env.py:39]()).

**Sources:** [metadrive/envs/base_env.py:39-40](), [metadrive/component/vehicle/base_vehicle.py:115-196]()

### Sensor Configuration

Sensors are configured through the `sensors` dictionary ([metadrive/envs/base_env.py:182]()):

```python
# Sensor configuration format
config["sensors"] = {
    "sensor_id": (SensorClass, *args),
    "lidar": (Lidar, ),
    "rgb_camera": (RGBCamera, 800, 600),
    "main_camera": ("MainCamera", 1200, 900)
}
```

Sensor configs are processed during post-processing ([metadrive/envs/base_env.py:343-380]()):
- Non-camera sensors are retained in non-rendering modes
- Camera sensors are added/removed based on `use_render` and `image_observation`
- Dashboard is automatically added if in `interface_panel`

**Sources:** [metadrive/envs/base_env.py:182](), [metadrive/envs/base_env.py:343-380]()

### Manager Configuration

Managers are registered with the engine and automatically receive the global config ([metadrive/engine/base_engine.py:549-587]()):

```python
# Manager registration
engine.register_manager("agent_manager", VehicleAgentManager())
engine.register_manager("traffic_manager", PGTrafficManager())

# Managers access global config via engine
class BaseManager:
    def __init__(self):
        self.engine = get_engine()
        self.config = self.engine.global_config
```

**Sources:** [metadrive/engine/base_engine.py:549-587]()

---

## Configuration Validation and Constraints

### Post-Processing Validations

The post-processing step enforces several constraints:

| Validation | Location | Description |
|------------|----------|-------------|
| **Map Region Size** | [metadrive/envs/base_env.py:333-335]() | Must be power of 2 between 512 and 4096 |
| **Agent Count** | [metadrive/envs/base_env.py:300-307]() | Single-agent: `num_agents==1`, Multi-agent: `num_agents>0` or `-1` |
| **CUDA Compatibility** | [metadrive/envs/base_env.py:305]() | `image_on_cuda` not supported with multi-agent |
| **Window Size** | [metadrive/engine/core/engine_core.py:225-238]() | Auto-resized if exceeds 90% of screen dimensions |

### Configuration Consistency Checks

At key points, MetaDrive verifies configuration consistency ([metadrive/envs/base_env.py:546]()):

```python
assert self.config is self.engine.global_config is get_global_config(), \
    "Inconsistent config may bring errors!"
```

**Sources:** [metadrive/envs/base_env.py:324-399](), [metadrive/engine/core/engine_core.py:225-238](), [metadrive/envs/base_env.py:546]()

---

## Common Configuration Patterns

### Example: Configuring a MetaDrive Environment

```python
config = {
    # Basic setup
    "num_scenarios": 100,
    "start_seed": 0,
    "use_render": True,
    "manual_control": False,
    
    # Vehicle configuration
    "vehicle_config": {
        "vehicle_model": "xl",
        "show_navi_mark": True,
        "lidar": {
            "num_lasers": 240,
            "distance": 50,
            "gaussian_noise": 0.0
        }
    },
    
    # Multi-agent setup
    "num_agents": 4,
    "is_multi_agent": True,
    "allow_respawn": True,
    "delay_done": 25,
    
    # Agent-specific configs
    "agent_configs": {
        "agent0": {
            "use_special_color": True,
            "spawn_lane_index": ("0C0_1_", "0C0_0_", 0)
        },
        "agent1": {
            "vehicle_model": "m"
        }
    },
    
    # Observation
    "image_observation": True,
    "stack_size": 3,
    "norm_pixel": True,
    
    # Camera
    "camera_height": 2.5,
    "camera_dist": 8.0,
    "camera_smooth": True,
    
    # Physics and performance
    "physics_world_step_size": 0.02,
    "decision_repeat": 5,
    "image_on_cuda": False,
    
    # Terrain
    "map_region_size": 2048,
    "height_scale": 50,
    "show_terrain": True,
    
    # Debug
    "debug": False,
    "pstats": False,
    "log_level": logging.INFO
}

env = MetaDriveEnv(config)
```

**Sources:** [metadrive/envs/base_env.py:34-276](), [metadrive/tests/vis_env/vis_metadrive_env.py:7-75]()

### Example: Updating Configuration at Runtime

While the global config should not be modified after initialization, you can update component-specific configs:

```python
# Update vehicle config for a specific vehicle
vehicle.update_config({
    "show_navi_mark": False,
    "enable_reverse": True
})

# Vehicle merges with global defaults
vehicle.reset(vehicle_config=updated_config)
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:298-398]()

---

## Configuration System Diagram

### Complete Configuration Architecture

```mermaid
graph TB
    subgraph "User Layer"
        UserDict["User Config Dict"]
    end
    
    subgraph "Environment Layer"
        DefaultConfig["BaseEnv.default_config()"]
        MergeOp["Config.update()"]
        PostProcess["_post_process_config()"]
        EnvConfig["self.config"]
    end
    
    subgraph "Engine Layer"
        InitGlobal["initialize_global_config()"]
        GlobalConfig["EngineCore.global_config"]
        GetGlobal["get_global_config()"]
    end
    
    subgraph "Component Layer"
        Vehicle["BaseVehicle"]
        VehicleCfg["vehicle_config"]
        Sensors["Sensor Classes"]
        SensorCfg["sensors dict"]
        Managers["Manager Classes"]
        ManagerCfg["Manager-specific config"]
    end
    
    UserDict --> MergeOp
    DefaultConfig --> MergeOp
    MergeOp --> PostProcess
    PostProcess --> EnvConfig
    EnvConfig --> InitGlobal
    InitGlobal --> GlobalConfig
    GlobalConfig --> GetGlobal
    
    GlobalConfig --> Vehicle
    GlobalConfig --> VehicleCfg
    Vehicle --> VehicleCfg
    
    GlobalConfig --> Sensors
    GlobalConfig --> SensorCfg
    Sensors --> SensorCfg
    
    GlobalConfig --> Managers
    GlobalConfig --> ManagerCfg
    Managers --> ManagerCfg
```

**Sources:** [metadrive/envs/base_env.py:288-425](), [metadrive/engine/engine_utils.py](), [metadrive/component/vehicle/base_vehicle.py:115-196]()

---

## Summary

The MetaDrive Configuration System provides:

1. **Centralized Management**: Single source of truth for all simulation parameters via `Config` class
2. **Type Safety**: Automatic type checking prevents configuration errors
3. **Hierarchical Structure**: Nested configs for organized settings (vehicle, sensors, terrain, etc.)
4. **Flexible Merging**: User configs override defaults while preserving unspecified values
5. **Validation**: Post-processing ensures consistency and correctness
6. **Global Access**: Components access configuration through standardized interfaces
7. **Component Inheritance**: Vehicles, sensors, and managers inherit from global config with instance-specific overrides

This architecture enables MetaDrive to maintain complex simulation configurations while providing a simple, user-friendly interface for customization.

**Sources:** [metadrive/utils/config.py:70-221](), [metadrive/envs/base_env.py:34-425](), [metadrive/engine/base_engine.py:54-96](), [metadrive/engine/core/engine_core.py:117-369]()

---

# Page: Manager System

# Manager System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/figs/scenarionet.png](documentation/source/figs/scenarionet.png)
- [documentation/source/scenario_description.ipynb](documentation/source/scenario_description.ipynb)
- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/examples/read_and_visualize_scenario_description.py](metadrive/examples/read_and_visualize_scenario_description.py)
- [metadrive/manager/base_manager.py](metadrive/manager/base_manager.py)
- [metadrive/manager/scenario_data_manager.py](metadrive/manager/scenario_data_manager.py)
- [metadrive/policy/base_policy.py](metadrive/policy/base_policy.py)
- [metadrive/scenario/scenario_description.py](metadrive/scenario/scenario_description.py)
- [metadrive/scenario/utils.py](metadrive/scenario/utils.py)
- [metadrive/tests/test_component/test_curriculum_reset.py](metadrive/tests/test_component/test_curriculum_reset.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py](metadrive/tests/test_export_record_scenario/test_export_scenario.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py](metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)
- [metadrive/type.py](metadrive/type.py)

</details>



## Purpose and Scope

The Manager System is the organizational backbone of MetaDrive's simulation architecture. Managers are modular components that handle specific simulation subsystems such as agents, traffic, maps, and scenario data. Each manager coordinates the lifecycle of its domain-specific objects and orchestrates their behavior through well-defined lifecycle hooks.

This document covers the `BaseManager` class hierarchy, the priority-based execution system, lifecycle methods, and common manager implementations. For information about specific manager types:
- Agent management: see [Agent Management and Control](#8)
- Traffic generation: see [Traffic Manager](#9.3)
- Map and terrain: see [Maps and Terrain](#7)
- Scenario data loading: see [Scenario System](#10)

**Sources:** [metadrive/manager/base_manager.py:10-157](), [metadrive/engine/base_engine.py:64-66]()

---

## Manager Architecture Overview

### Core Components

```mermaid
graph TB
    subgraph "BaseEngine"
        EngineCore["BaseEngine"]
        ManagerDict["OrderedDict<br/>_managers"]
        TaskMgr["task_manager<br/>(Panda3D TaskMgr)"]
    end
    
    subgraph "Manager Hierarchy"
        BaseManager["BaseManager<br/>PRIORITY=10"]
        BaseAgentManager["BaseAgentManager<br/>extends BaseManager"]
        
        subgraph "Concrete Managers"
            VehicleAgentMgr["VehicleAgentManager<br/>PRIORITY=?"]
            RecordMgr["RecordManager<br/>PRIORITY=?"]
            ReplayMgr["ReplayManager<br/>PRIORITY=?"]
            ScenarioDataMgr["ScenarioDataManager<br/>PRIORITY=-10"]
            MapMgr["MapManager variants<br/>PGMapManager<br/>ScenarioMapManager"]
            TrafficMgr["TrafficManager variants<br/>PGTrafficManager<br/>ScenarioTrafficManager"]
        end
    end
    
    subgraph "Object System"
        SpawnedObjs["spawned_objects<br/>Dict[id, BaseObject]"]
        ObjectPolicies["_object_policies<br/>Dict[id, Policy]"]
    end
    
    EngineCore --> ManagerDict
    ManagerDict -->|"ordered by PRIORITY"| BaseManager
    
    BaseManager --> BaseAgentManager
    BaseAgentManager --> VehicleAgentMgr
    BaseManager --> RecordMgr
    BaseManager --> ReplayMgr
    BaseManager --> ScenarioDataMgr
    BaseManager --> MapMgr
    BaseManager --> TrafficMgr
    
    BaseManager -->|"tracks"| SpawnedObjs
    BaseManager -->|"via engine"| ObjectPolicies
```

**Sources:** [metadrive/manager/base_manager.py:10-157](), [metadrive/engine/base_engine.py:64-66](), [metadrive/envs/base_env.py:309,404-405,781-783]()

---

## BaseManager Class

The `BaseManager` class provides the foundation for all manager implementations. It extends `Randomizable` and is tightly integrated with the `BaseEngine`.

### Key Attributes and Properties

| Attribute | Type | Description |
|-----------|------|-------------|
| `PRIORITY` | `int` | Execution order (lower = earlier), default `10` |
| `spawned_objects` | `Dict[str, BaseObject]` | Objects created by this manager |
| `engine` | `BaseEngine` | Reference to the simulation engine |
| `episode_step` | `int` | Current step count since last reset |

**Sources:** [metadrive/manager/base_manager.py:10-21]()

### Manager Registration

Managers are registered with the engine and stored in an ordered dictionary, sorted by priority:

```mermaid
sequenceDiagram
    participant Env as BaseEnv
    participant Engine as BaseEngine
    participant Manager as Manager Instance
    
    Env->>Engine: setup_engine()
    Engine->>Engine: register_manager(name, instance)
    Note over Engine: Check name not in _managers
    Note over Engine: Check name not attribute of engine
    Engine->>Manager: Store in _managers[name]
    Engine->>Engine: setattr(self, name, manager)
    Engine->>Engine: Sort _managers by PRIORITY
```

**Sources:** [metadrive/engine/base_engine.py:549-576](), [metadrive/envs/base_env.py:770-783]()

---

## Lifecycle Methods

Managers implement lifecycle hooks that are called by `BaseEngine` during simulation. The execution order respects manager priority.

### Reset Lifecycle

```mermaid
graph TB
    Start["env.reset()"]
    EngineReset["engine.reset()"]
    
    subgraph "Phase 1: before_reset"
        BR1["Manager1.before_reset()<br/>Clear objects"]
        BR2["Manager2.before_reset()<br/>Clear objects"]
        BR3["Manager3.before_reset()<br/>Clear objects"]
    end
    
    subgraph "Phase 2: reset"
        R1["Manager1.reset()<br/>Spawn new objects"]
        R2["Manager2.reset()<br/>Spawn new objects"]
        R3["Manager3.reset()<br/>Spawn new objects"]
    end
    
    subgraph "Phase 3: after_reset"
        AR1["Manager1.after_reset()<br/>Record info"]
        AR2["Manager2.after_reset()<br/>Record info"]
        AR3["Manager3.after_reset()<br/>Record info"]
    end
    
    ReturnInfo["Return step_infos"]
    
    Start --> EngineReset
    EngineReset --> BR1
    BR1 --> BR2
    BR2 --> BR3
    BR3 --> R1
    R1 --> R2
    R2 --> R3
    R3 --> AR1
    AR1 --> AR2
    AR2 --> AR3
    AR3 --> ReturnInfo
```

#### before_reset()

Called before the reset phase to clean up from the previous episode.

- **Purpose:** Clear spawned objects and detach them from the physics world
- **Default behavior:** Calls `clear_objects()` on all spawned objects
- **Returns:** `dict` of step info (usually empty)

**Sources:** [metadrive/manager/base_manager.py:47-52](), [metadrive/engine/base_engine.py:348-358]()

#### reset()

Called to generate new objects and set up the episode according to the current configuration.

- **Purpose:** Create and configure objects for the new episode
- **Default behavior:** Empty (must be overridden by subclasses)
- **Returns:** `dict` of step info

**Example implementations:**
- `ScenarioDataManager.reset()`: Loads scenario data from disk
- `VehicleAgentManager.reset()`: Creates agent vehicles

**Sources:** [metadrive/manager/base_manager.py:54-58](), [metadrive/engine/base_engine.py:361-372]()

#### after_reset()

Called after all managers have completed their `reset()` to record information or perform cross-manager coordination.

- **Purpose:** Record metadata, update state based on other managers' output
- **Default behavior:** Empty
- **Returns:** `dict` of step info

**Sources:** [metadrive/manager/base_manager.py:60-65](), [metadrive/engine/base_engine.py:374-382]()

### Step Lifecycle

```mermaid
graph TB
    EnvStep["env.step(actions)"]
    EngineBeforeStep["engine.before_step(actions)"]
    
    subgraph "Phase 1: before_step"
        BS1["Manager1.before_step()<br/>Set actions/policies"]
        BS2["Manager2.before_step()<br/>Set actions/policies"]
        BS3["Manager3.before_step()<br/>Set actions/policies"]
    end
    
    EngineStep["engine.step(decision_repeat)"]
    
    subgraph "Phase 2: step (repeated)"
        S1["Manager1.step()"]
        S2["Manager2.step()"]
        S3["Manager3.step()<br/>(skip record_manager)"]
        Physics["step_physics_world()"]
    end
    
    EngineAfterStep["engine.after_step()"]
    
    subgraph "Phase 3: after_step"
        AS1["Manager1.after_step()<br/>Update states"]
        AS2["Manager2.after_step()<br/>Update states"]
        AS3["Manager3.after_step()<br/>Record (if last)"]
    end
    
    ReturnInfo["Return step_infos"]
    
    EnvStep --> EngineBeforeStep
    EngineBeforeStep --> BS1
    BS1 --> BS2
    BS2 --> BS3
    BS3 --> EngineStep
    EngineStep --> S1
    S1 --> S2
    S2 --> S3
    S3 --> Physics
    Physics --> EngineAfterStep
    EngineAfterStep --> AS1
    AS1 --> AS2
    AS2 --> AS3
    AS3 --> ReturnInfo
```

#### before_step(actions)

Called before physics simulation to prepare objects for the step.

- **Purpose:** Apply actions to objects, set policies, prepare for simulation
- **Typical use:** Agent managers call policies and set vehicle actions
- **Returns:** `dict` of step info
- **Note:** `external_actions` available via `engine.external_actions`

**Sources:** [metadrive/manager/base_manager.py:32-36](), [metadrive/engine/base_engine.py:416-429]()

#### step()

Called during physics simulation (repeated `decision_repeat` times).

- **Purpose:** Update manager-specific state during simulation
- **Default behavior:** Empty (pass)
- **Returns:** None
- **Special case:** `RecordManager` only records on the last repetition

**Sources:** [metadrive/manager/base_manager.py:38-39](), [metadrive/engine/base_engine.py:431-456]()

#### after_step()

Called after physics simulation to update derived states and collect information.

- **Purpose:** Update object states, compute rewards, check termination conditions
- **Typical use:** Traffic manager spawns/removes vehicles, agent manager updates observations
- **Returns:** `dict` of step info

**Sources:** [metadrive/manager/base_manager.py:41-45](), [metadrive/engine/base_engine.py:462-493]()

---

## Priority System

Managers execute in order of their `PRIORITY` attribute (ascending). This ensures dependencies are respected.

### Priority Values

```mermaid
graph LR
    subgraph "Execution Order (Low to High Priority)"
        SDM["ScenarioDataManager<br/>PRIORITY = -10<br/>(Load data first)"]
        MapMgr["MapManager<br/>PRIORITY = ?<br/>(Create world)"]
        TrafficMgr["TrafficManager<br/>PRIORITY = ?<br/>(Spawn NPCs)"]
        AgentMgr["VehicleAgentManager<br/>PRIORITY = ?<br/>(Spawn agents)"]
        Default["Other Managers<br/>PRIORITY = 10<br/>(Default)"]
        RecordMgr["RecordManager<br/>PRIORITY = ?<br/>(Record last)"]
    end
    
    SDM --> MapMgr
    MapMgr --> TrafficMgr
    TrafficMgr --> AgentMgr
    AgentMgr --> Default
    Default --> RecordMgr
```

**Key priorities:**
- **ScenarioDataManager:** `PRIORITY = -10` (must load data before other managers)
- **BaseManager (default):** `PRIORITY = 10`
- **RecordManager:** Should execute last to capture final state

The engine sorts managers by priority during registration:

**Sources:** [metadrive/manager/base_manager.py:14](), [metadrive/manager/scenario_data_manager.py:13](), [metadrive/engine/base_engine.py:569-576]()

---

## Object and Policy Management

### Object Spawning

Managers create objects through `spawn_object()`, which tracks them in `spawned_objects`:

```mermaid
sequenceDiagram
    participant Mgr as Manager
    participant Engine as BaseEngine
    participant Obj as BaseObject
    participant Physics as PhysicsWorld
    
    Mgr->>Engine: spawn_object(object_class, **kwargs)
    Engine->>Engine: Check _dying_objects for reuse
    alt Object available for reuse
        Engine->>Obj: reset(**kwargs)
    else No object available
        Engine->>Obj: new object_class(**kwargs)
    end
    Engine->>Engine: _spawned_objects[obj.id] = obj
    Engine->>Engine: _pick_color(obj.id) for segmentation
    Engine->>Obj: attach_to_world(worldNP, physics_world)
    Engine-->>Mgr: return obj
    Mgr->>Mgr: spawned_objects[obj.id] = obj
```

**Sources:** [metadrive/manager/base_manager.py:76-82](), [metadrive/engine/base_engine.py:126-164]()

### Object Clearing

Objects can be cleared (removed or recycled) through `clear_objects()`:

```mermaid
graph TB
    ClearCall["clear_objects(filter)"]
    FilterObjs["Filter objects by id list or function"]
    
    subgraph "For each object"
        CleanColor["_clean_color(id)"]
        PopSpawned["Remove from _spawned_objects"]
        PopPolicy["Remove from _object_policies"]
        
        ForceCheck{"force_destroy?"}
        Destroy["obj.destroy()"]
        Detach["obj.detach_from_world()"]
        Buffer["Add to _dying_objects<br/>for reuse"]
        CheckLimit{"Buffer full?"}
    end
    
    ClearCall --> FilterObjs
    FilterObjs --> CleanColor
    CleanColor --> PopSpawned
    PopSpawned --> PopPolicy
    PopPolicy --> ForceCheck
    ForceCheck -->|Yes| Destroy
    ForceCheck -->|No| Detach
    Detach --> Buffer
    Buffer --> CheckLimit
    CheckLimit -->|Yes| Destroy
    CheckLimit -->|No| End["Keep for reuse"]
```

**Object recycling:** MetaDrive maintains a pool of `_dying_objects` to avoid repeated allocation/deallocation. The pool size is controlled by `num_buffering_objects` config.

**Sources:** [metadrive/manager/base_manager.py:84-93](), [metadrive/engine/base_engine.py:249-300]()

### Policy Management

Managers associate policies with objects to control their behavior:

| Method | Purpose |
|--------|---------|
| `add_policy(object_id, policy_class, *args, **kwargs)` | Create and register a policy for an object |
| `get_policy(object_id)` | Retrieve the policy for an object |
| `has_policy(object_id, policy_cls=None)` | Check if an object has a policy (optionally of a specific type) |

**Sources:** [metadrive/manager/base_manager.py:107-114](), [metadrive/engine/base_engine.py:98-124]()

---

## State and Metadata Management

Managers can save and restore state for recording/replay functionality:

### State Management Methods

```mermaid
graph LR
    subgraph "Recording Flow"
        GS["get_state()"]
        Record["RecordManager stores state"]
        SaveEpisode["Save to episode data"]
    end
    
    subgraph "Replay Flow"
        LoadEpisode["Load episode data"]
        SS["set_state(state)"]
        RestoreObjs["Restore spawned_objects mapping"]
    end
    
    subgraph "Metadata"
        GM["get_metadata()"]
        StoreRaw["Store raw scenario data"]
    end
    
    GS --> Record
    Record --> SaveEpisode
    
    LoadEpisode --> SS
    SS --> RestoreObjs
    
    GM --> StoreRaw
```

#### get_state()

Returns a serializable dict of manager state, typically object mappings.

- **Called by:** `RecordManager` to save episode data
- **Default implementation:** Returns `{"spawned_objects": {name: class_name}}`
- **Custom implementations:** Can include additional state

**Sources:** [metadrive/manager/base_manager.py:116-118]()

#### set_state(state, old_name_to_current=None)

Restores manager state from a previously saved dict.

- **Called by:** `ReplayManager` to replay episodes
- **Validates:** Objects exist and have correct class names
- **Restriction:** Can only be called at `episode_step == 0` (after reset, before step)

**Sources:** [metadrive/manager/base_manager.py:120-135]()

#### get_metadata()

Returns metadata about the current scenario/episode, typically raw data.

- **Called once:** After `reset()`, before any steps
- **Purpose:** Preserve original data without loss of information
- **Example:** `ScenarioDataManager` returns the raw scenario description

**Sources:** [metadrive/manager/base_manager.py:146-152](), [metadrive/manager/scenario_data_manager.py:99-103]()

---

## Common Manager Implementations

MetaDrive includes several standard managers:

### VehicleAgentManager

Manages agent vehicles and their lifecycle in both single-agent and multi-agent settings.

**Key responsibilities:**
- Create agent vehicles with observation and action spaces
- Handle agent respawning in MARL environments
- Manage "just terminated" agents during `delay_done` period
- Track agent-to-object and object-to-agent mappings

**Type:** Extends `BaseAgentManager`

**Sources:** [metadrive/envs/base_env.py:309,404-405]()

### RecordManager

Records episode data for later replay or export.

**Key responsibilities:**
- Capture object spawn/clear events
- Record object states at each step
- Track policy information
- Generate episode metadata for export

**Priority:** Should be last (highest priority value)

**Sources:** [metadrive/envs/base_env.py:782]()

### ReplayManager

Replays recorded episodes by reconstructing objects and states.

**Key responsibilities:**
- Restore objects from recorded spawn events
- Set object states from recorded trajectories
- Coordinate with other managers during replay

**Sources:** [metadrive/envs/base_env.py:783]()

### ScenarioDataManager

Loads scenario data from disk for scenario-based environments.

**Key responsibilities:**
- Read `dataset_summary.pkl` and `dataset_mapping.pkl`
- Lazy-load scenario files (`sd_*.pkl`)
- Manage scenario selection and curriculum learning
- Track data coverage

**Priority:** `-10` (must load data before other managers)

**Sources:** [metadrive/manager/scenario_data_manager.py:11-183]()

### ScenarioOnlineDataManager

Similar to `ScenarioDataManager` but receives scenario data at runtime instead of loading from disk.

**Key responsibilities:**
- Accept scenario descriptions via `set_scenario()`
- Validate and centralize scenario data
- Provide current scenario to other managers

**Priority:** `-10`

**Sources:** [metadrive/manager/scenario_data_manager.py:185-241]()

---

## Creating Custom Managers

To create a custom manager:

### Step 1: Extend BaseManager

```python
# Example structure (not executable code)
from metadrive.manager.base_manager import BaseManager

class CustomManager(BaseManager):
    PRIORITY = 10  # Set execution order
    
    def __init__(self):
        super(CustomManager, self).__init__()
        # Initialize custom state
        self.custom_data = {}
    
    def before_reset(self):
        # Clean up from previous episode
        super().before_reset()  # Clears spawned_objects
        self.custom_data.clear()
        return {}
    
    def reset(self):
        # Create objects for new episode
        # Example: spawn objects based on config
        obj = self.spawn_object(SomeClass, **config)
        self.custom_data[obj.id] = some_metadata
        return {}
    
    def after_reset(self):
        # Record info or coordinate with other managers
        return {}
    
    def before_step(self):
        # Set actions/policies
        return {}
    
    def after_step(self):
        # Update states, collect info
        return {}
    
    def destroy(self):
        # Clean up resources
        self.custom_data = None
        super().destroy()
```

**Sources:** [metadrive/manager/base_manager.py:10-157]()

### Step 2: Register with Engine

Managers are registered in `BaseEnv.setup_engine()`:

```python
# In your environment's setup_engine() method:
self.engine.register_manager("custom_manager", CustomManager())
```

After registration, the manager is accessible as `engine.custom_manager`.

**Sources:** [metadrive/engine/base_engine.py:549-576](), [metadrive/envs/base_env.py:770-783]()

### Step 3: Priority Considerations

Choose priority based on dependencies:

| Priority Range | Use Case |
|----------------|----------|
| `< 0` | Data loading, must execute first |
| `0-9` | Map/world creation, object spawning |
| `10` (default) | General managers |
| `> 10` | Recording/logging, must execute last |

**Sources:** [metadrive/manager/base_manager.py:14](), [metadrive/manager/scenario_data_manager.py:13]()

### Best Practices

1. **Object lifecycle:** Always clear objects in `before_reset()` by calling `super().before_reset()`
2. **Return step_infos:** All lifecycle methods should return a dict (can be empty)
3. **Use spawn_object():** Don't instantiate objects directly; use `self.spawn_object()` for proper tracking
4. **Check episode_step:** State restoration methods should validate `self.episode_step == 0`
5. **Priority ordering:** Set priority to ensure dependencies are met (e.g., data managers before object spawners)
6. **Avoid side effects in __init__:** Engine may not be fully initialized; do initialization in `reset()`

**Sources:** [metadrive/manager/base_manager.py:10-157]()

---

# Page: Environment Types

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/marl_envs/marl_bottleneck.py](metadrive/envs/marl_envs/marl_bottleneck.py)
- [metadrive/envs/marl_envs/marl_inout_roundabout.py](metadrive/envs/marl_envs/marl_inout_roundabout.py)
- [metadrive/envs/marl_envs/marl_intersection.py](metadrive/envs/marl_envs/marl_intersection.py)
- [metadrive/envs/marl_envs/marl_tollgate.py](metadrive/envs/marl_envs/marl_tollgate.py)
- [metadrive/envs/marl_envs/multi_agent_metadrive.py](metadrive/envs/marl_envs/multi_agent_metadrive.py)
- [metadrive/envs/metadrive_env.py](metadrive/envs/metadrive_env.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/manager/traffic_manager.py](metadrive/manager/traffic_manager.py)
- [metadrive/policy/idm_policy.py](metadrive/policy/idm_policy.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/vis_env/vis_waymo_env.py](metadrive/tests/vis_env/vis_waymo_env.py)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)
- [metadrive/utils/interpolating_line.py](metadrive/utils/interpolating_line.py)

</details>



This page provides an overview of the three main environment families in MetaDrive, explaining their purposes, architectural differences, and when to use each type. Each environment family serves different research needs:
- **Procedural environments** for generalization and curriculum learning research
- **Scenario-based environments** for sim-to-real transfer and validation on real-world data
- **Multi-agent environments** for MARL and coordination research

For detailed information about specific environment implementations, see [MetaDriveEnv](#4.1), [ScenarioEnv](#4.2), and [Multi-Agent Environments](#4.3). For the base environment interface and simulation loop, see [BaseEnv and BaseEngine](#3.1).

## Environment Class Hierarchy

The environment type system follows a clear inheritance structure where all environments extend `BaseEnv` and specialize by using different manager implementations.

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>(base_env.py)"]
    
    MetaDriveEnv["MetaDriveEnv<br/>(metadrive_env.py)"]
    ScenarioEnv["ScenarioEnv<br/>(scenario_env.py)"]
    MultiAgentMetaDrive["MultiAgentMetaDrive<br/>(multi_agent_metadrive.py)"]
    
    SafeMetaDrive["SafeMetaDriveEnv"]
    TopDownMetaDrive["TopDownMetaDrive"]
    
    ScenarioOnline["ScenarioOnlineEnv"]
    ScenarioWaypoint["ScenarioWaypointEnv"]
    
    MAIntersection["MultiAgentIntersectionEnv<br/>(marl_intersection.py)"]
    MARoundabout["MultiAgentRoundaboutEnv<br/>(marl_inout_roundabout.py)"]
    MATollgate["MultiAgentTollgateEnv<br/>(marl_tollgate.py)"]
    MABottleneck["MultiAgentBottleneckEnv<br/>(marl_bottleneck.py)"]
    
    BaseEnv --> MetaDriveEnv
    BaseEnv --> ScenarioEnv
    BaseEnv --> MultiAgentMetaDrive
    
    MetaDriveEnv --> SafeMetaDrive
    MetaDriveEnv --> TopDownMetaDrive
    MetaDriveEnv --> MultiAgentMetaDrive
    
    ScenarioEnv --> ScenarioOnline
    ScenarioEnv --> ScenarioWaypoint
    
    MultiAgentMetaDrive --> MAIntersection
    MultiAgentMetaDrive --> MARoundabout
    MultiAgentMetaDrive --> MATollgate
    MultiAgentMetaDrive --> MABottleneck
```

**Sources:** [metadrive/envs/metadrive_env.py:97-105](), [metadrive/envs/scenario_env.py:117-122](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:65-77](), [metadrive/envs/marl_envs/marl_intersection.py:97-107](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:146-154](), [metadrive/envs/marl_envs/marl_tollgate.py:177-190](), [metadrive/envs/marl_envs/marl_bottleneck.py:81-139]()

## Comparison of Environment Types

The three main environment families differ in their data sources, manager implementations, and research applications:

| Aspect | MetaDriveEnv | ScenarioEnv | MultiAgentMetaDrive |
|--------|--------------|-------------|---------------------|
| **Base Class** | `BaseEnv` | `BaseEnv` | `MetaDriveEnv` |
| **Data Source** | Procedurally generated | Real-world datasets (Waymo, nuScenes) | Procedurally generated or fixed topology |
| **Map Manager** | `PGMapManager` | `ScenarioMapManager` | `PGMapManager` or custom (e.g., `MAIntersectionPGMapManager`) |
| **Traffic Manager** | `PGTrafficManager` | `ScenarioTrafficManager` | `PGTrafficManager` |
| **Additional Managers** | `TrafficObjectManager` (optional) | `ScenarioDataManager`, `ScenarioLightManager`, `ScenarioCurriculumManager` | `SpawnManager` |
| **Road Network Type** | `NodeRoadNetwork` | `EdgeRoadNetwork` | `NodeRoadNetwork` |
| **Navigation** | `NodeNetworkNavigation` | `TrajectoryNavigation` | `NodeNetworkNavigation` |
| **Traffic Policy** | `IDMPolicy` | `ReplayTrafficParticipantPolicy`, `ReplayEgoCarPolicy` | `IDMPolicy` or `ManualControllableIDMPolicy` |
| **Agent Policy** | User-defined (RL/manual) | `ReplayEgoCarPolicy` or user-defined | User-defined (RL/manual) |
| **Num Agents** | Single agent (default) | Single agent (default) | Multi-agent (configurable) |
| **Research Focus** | Generalization, curriculum learning | Sim-to-real transfer, validation | Multi-agent coordination, competition |
| **Config Key** | `METADRIVE_DEFAULT_CONFIG` | `SCENARIO_ENV_CONFIG` | `MULTI_AGENT_METADRIVE_DEFAULT_CONFIG` |

**Sources:** [metadrive/envs/metadrive_env.py:16-94](), [metadrive/envs/scenario_env.py:22-104](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:12-62]()

## Manager System by Environment Type

Each environment type uses a different set of managers to handle map generation, traffic control, and data management. The manager architecture determines the fundamental behavior of each environment family.

### MetaDriveEnv Manager Configuration

```mermaid
graph LR
    MetaDriveEnv["MetaDriveEnv"]
    
    PGMapManager["PGMapManager<br/>Procedural map generation"]
    PGTrafficManager["PGTrafficManager<br/>IDM-based traffic"]
    TrafficObjectManager["TrafficObjectManager<br/>Accidents (optional)"]
    
    PGMap["PGMap<br/>Block-based maps"]
    PGBlock["PGBlock<br/>Road segments"]
    NodeRoadNetwork["NodeRoadNetwork"]
    
    IDMPolicy["IDMPolicy<br/>Traffic vehicles"]
    
    MetaDriveEnv --> PGMapManager
    MetaDriveEnv --> PGTrafficManager
    MetaDriveEnv --> TrafficObjectManager
    
    PGMapManager --> PGMap
    PGMap --> PGBlock
    PGMap --> NodeRoadNetwork
    
    PGTrafficManager --> IDMPolicy
```

The `setup_engine` method in `MetaDriveEnv` registers the procedural generation managers:

**Sources:** [metadrive/envs/metadrive_env.py:292-301](), [metadrive/manager/pg_map_manager.py](), [metadrive/manager/traffic_manager.py:34-327]()

### ScenarioEnv Manager Configuration

```mermaid
graph LR
    ScenarioEnv["ScenarioEnv"]
    
    ScenarioDataManager["ScenarioDataManager<br/>Dataset loading"]
    ScenarioMapManager["ScenarioMapManager<br/>Real-world maps"]
    ScenarioTrafficManager["ScenarioTrafficManager<br/>Replay traffic"]
    ScenarioLightManager["ScenarioLightManager<br/>Traffic lights"]
    ScenarioCurriculumManager["ScenarioCurriculumManager<br/>Difficulty progression"]
    
    ScenarioMap["ScenarioMap<br/>From dataset"]
    EdgeRoadNetwork["EdgeRoadNetwork"]
    
    ReplayPolicy["ReplayEgoCarPolicy<br/>Ego vehicle"]
    ReplayTrafficPolicy["ReplayTrafficParticipantPolicy<br/>Traffic vehicles"]
    
    ScenarioEnv --> ScenarioDataManager
    ScenarioEnv --> ScenarioMapManager
    ScenarioEnv --> ScenarioTrafficManager
    ScenarioEnv --> ScenarioLightManager
    ScenarioEnv --> ScenarioCurriculumManager
    
    ScenarioDataManager --> ScenarioMap
    ScenarioMap --> EdgeRoadNetwork
    
    ScenarioTrafficManager --> ReplayTrafficPolicy
    ScenarioDataManager --> ReplayPolicy
```

The `setup_engine` method in `ScenarioEnv` registers the scenario-based managers:

**Sources:** [metadrive/envs/scenario_env.py:149-158](), [metadrive/manager/scenario_data_manager.py](), [metadrive/manager/scenario_map_manager.py](), [metadrive/manager/scenario_traffic_manager.py]()

### MultiAgentMetaDrive Manager Configuration

```mermaid
graph LR
    MultiAgentMetaDrive["MultiAgentMetaDrive"]
    
    PGMapManager["PGMapManager<br/>or custom"]
    PGTrafficManager["PGTrafficManager"]
    SpawnManager["SpawnManager<br/>Agent respawning"]
    
    SpawnRoads["spawn_roads<br/>config"]
    RespawnLogic["get_available_respawn_places"]
    
    MultiAgentMetaDrive --> PGMapManager
    MultiAgentMetaDrive --> PGTrafficManager
    MultiAgentMetaDrive --> SpawnManager
    
    SpawnManager --> SpawnRoads
    SpawnManager --> RespawnLogic
```

The `setup_engine` method in `MultiAgentMetaDrive` adds the `SpawnManager` on top of the base `MetaDriveEnv` managers:

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:214-217](), [metadrive/manager/spawn_manager.py]()

## Key Configuration Differences

Each environment type has distinct configuration requirements that reflect their different purposes.

### MetaDriveEnv Configuration

The procedural environment focuses on map variety and traffic density:

```python
METADRIVE_DEFAULT_CONFIG = dict(
    # Generalization
    start_seed=0,
    num_scenarios=1,
    
    # Map generation
    map=3,  # Easy config shorthand
    block_dist_config=PGBlockDistConfig,
    random_lane_width=False,
    random_lane_num=False,
    map_config={
        BaseMap.GENERATE_TYPE: MapGenerateMethod.BIG_BLOCK_NUM,
        BaseMap.GENERATE_CONFIG: None,
        BaseMap.LANE_WIDTH: 3.5,
        BaseMap.LANE_NUM: 3,
    },
    
    # Traffic
    traffic_density=0.1,
    traffic_mode=TrafficMode.Trigger,
    random_traffic=False,
    
    # Agent spawning
    random_spawn_lane_index=True,
    vehicle_config=dict(navigation_module=NodeNetworkNavigation),
)
```

**Sources:** [metadrive/envs/metadrive_env.py:16-94]()

### ScenarioEnv Configuration

The scenario environment focuses on dataset loading and replay fidelity:

```python
SCENARIO_ENV_CONFIG = dict(
    # Dataset configuration
    data_directory=AssetLoader.file_path("nuscenes", unix_style=False),
    start_scenario_index=0,
    num_scenarios=3,
    sequential_seed=False,
    
    # Multi-worker support
    worker_index=0,
    num_workers=1,
    
    # Curriculum learning
    curriculum_level=1,
    episodes_to_evaluate_curriculum=None,
    target_success_rate=0.8,
    
    # Scenario control
    no_traffic=False,
    no_static_vehicles=False,
    no_light=False,
    reactive_traffic=False,  # IDM instead of replay
    
    # Agent configuration
    vehicle_config=dict(
        navigation_module=TrajectoryNavigation,
        lidar=dict(num_lasers=120, distance=50),
    ),
    set_static=False,  # Physics on/off
)
```

**Sources:** [metadrive/envs/scenario_env.py:22-104]()

### MultiAgentMetaDrive Configuration

The multi-agent environment focuses on agent coordination and respawning:

```python
MULTI_AGENT_METADRIVE_DEFAULT_CONFIG = dict(
    # Multi-agent specific
    is_multi_agent=True,
    num_agents=15,
    random_agent_model=False,
    force_seed_spawn_manager=False,
    
    # Termination control
    crash_done=True,
    out_of_road_done=True,
    delay_done=25,  # Keep dead vehicles for 5 seconds
    
    # Respawning
    allow_respawn=True,
    spawn_roads=[Road(FirstPGBlock.NODE_2, FirstPGBlock.NODE_3)],
    
    # Episode length
    horizon=1000,
    
    # Vehicle config
    vehicle_config=dict(
        lidar=dict(num_lasers=72, distance=40, num_others=0),
        random_color=True,
        vehicle_model="static_default",
    ),
    
    # Reward/cost
    crash_vehicle_penalty=10,
    crash_vehicle_cost=1,
    out_of_road_cost=0,  # Not counted as cost in MARL
)
```

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:12-62]()

## Termination and Reward Schemes

Each environment type implements different termination criteria and reward functions to suit their research objectives.

### MetaDriveEnv Termination Logic

```mermaid
graph TD
    CheckDone["done_function(vehicle_id)"]
    
    Success["SUCCESS<br/>Reached destination"]
    OutOfRoad["OUT_OF_ROAD<br/>Off lane or on continuous line"]
    CrashVehicle["CRASH_VEHICLE"]
    CrashObject["CRASH_OBJECT"]
    CrashBuilding["CRASH_BUILDING"]
    MaxStep["MAX_STEP<br/>horizon reached"]
    
    ConfigCheck{"Config flags:<br/>out_of_road_done<br/>crash_vehicle_done<br/>crash_object_done"}
    
    SetDone["done = True"]
    
    CheckDone --> Success
    CheckDone --> OutOfRoad
    CheckDone --> CrashVehicle
    CheckDone --> CrashObject
    CheckDone --> CrashBuilding
    CheckDone --> MaxStep
    
    Success --> SetDone
    OutOfRoad --> ConfigCheck
    CrashVehicle --> ConfigCheck
    CrashObject --> ConfigCheck
    CrashBuilding --> SetDone
    MaxStep --> SetDone
    
    ConfigCheck -->|"enabled"| SetDone
```

The `_is_arrive_destination` method checks if the vehicle is within 5 meters of the destination lane endpoint.

**Sources:** [metadrive/envs/metadrive_env.py:133-204](), [metadrive/envs/metadrive_env.py:218-244]()

### ScenarioEnv Termination Logic

The scenario environment uses a more nuanced termination scheme with `relax_out_of_road_done` that checks lateral distance from the reference trajectory:

```python
def _is_out_of_road(self, vehicle):
    if self.config["relax_out_of_road_done"]:
        # Preferred criterion: lateral distance threshold
        lat = abs(vehicle.navigation.current_lateral)
        done = lat > self.config["max_lateral_dist"]  # default: 4m
        return done
    
    # Stricter criterion: lane line crossing
    done = vehicle.crash_sidewalk or vehicle.on_yellow_continuous_line \
           or vehicle.on_white_continuous_line
    if self.config["out_of_route_done"]:
        done = done or abs(vehicle.navigation.current_lateral) > 10
    return done
```

Success is determined by route completion: `route_completion > 0.95 or trajectory.length < 2`.

**Sources:** [metadrive/envs/scenario_env.py:159-224](), [metadrive/envs/scenario_env.py:366-388]()

### MultiAgentMetaDrive Termination Logic

Multi-agent environments add flexibility for crashes and out-of-road events:

```python
def done_function(self, vehicle_id):
    done, done_info = super(MultiAgentMetaDrive, self).done_function(vehicle_id)
    
    # Don't terminate on crash if crash_done=False
    if done_info[TerminationState.CRASH] and (not self.config["crash_done"]):
        if not (done_info[TerminationState.SUCCESS] or 
                done_info[TerminationState.OUT_OF_ROAD]):
            done = False
    
    # Don't terminate on out-of-road if out_of_road_done=False
    if done_info[TerminationState.OUT_OF_ROAD] and (not self.config["out_of_road_done"]):
        if not done_info[TerminationState.SUCCESS]:
            done = False
    
    return done, done_info
```

The `delay_done` mechanism keeps terminated vehicles in place for visualization before removal.

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:114-128](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:153-165]()

## Reward Function Comparison

The reward functions differ significantly between environment types to optimize for different behaviors.

### MetaDriveEnv Reward

The procedural environment reward encourages forward progress and speed:

```python
def reward_function(self, vehicle_id: str):
    vehicle = self.agents[vehicle_id]
    
    # Forward progress reward
    long_now, lateral_now = current_lane.local_coordinates(vehicle.position)
    long_last, _ = current_lane.local_coordinates(vehicle.last_position)
    
    reward = 0.0
    reward += self.config["driving_reward"] * (long_now - long_last) * lateral_factor
    reward += self.config["speed_reward"] * (vehicle.speed_km_h / vehicle.max_speed_km_h)
    
    # Terminal rewards
    if self._is_arrive_destination(vehicle):
        reward = +self.config["success_reward"]  # default: 10.0
    elif self._is_out_of_road(vehicle):
        reward = -self.config["out_of_road_penalty"]  # default: 5.0
    elif vehicle.crash_vehicle:
        reward = -self.config["crash_vehicle_penalty"]  # default: 5.0
```

**Sources:** [metadrive/envs/metadrive_env.py:246-290]()

### ScenarioEnv Reward

The scenario environment reward penalizes trajectory deviation and steering aggressiveness:

```python
def reward_function(self, vehicle_id: str):
    vehicle = self.agents[vehicle_id]
    
    # Dense driving reward
    reward = self.config["driving_reward"] * (long_now - long_last)
    
    # Lane keeping penalty
    lateral_factor = abs(lateral_now) / self.config["max_lateral_dist"]  # 4m
    lateral_penalty = -lateral_factor * self.config["lateral_penalty"]  # 0.5
    reward += lateral_penalty
    
    # Heading alignment penalty
    heading_diff = wrap_to_pi(abs(vehicle.heading_theta - ref_line_heading)) / np.pi
    heading_penalty = -heading_diff * self.config["heading_penalty"]  # 1.0
    reward += heading_penalty
    
    # Steering smoothness penalty
    steering = abs(vehicle.current_action[0])
    allowed_steering = (1 / max(vehicle.speed, 1e-2))
    overflowed_steering = min((allowed_steering - steering), 0)
    steering_range_penalty = overflowed_steering * self.config["steering_range_penalty"]  # 0.5
    reward += steering_range_penalty
    
    if self.config["no_negative_reward"]:
        reward = max(reward, 0)
```

**Sources:** [metadrive/envs/scenario_env.py:247-323]()

## Specialized Multi-Agent Environments

MetaDrive provides four specialized multi-agent environments with fixed topologies and custom reward functions.

### Fixed Topology Environments

```mermaid
graph TB
    MultiAgentMetaDrive["MultiAgentMetaDrive<br/>Base MARL class"]
    
    MAIntersection["MultiAgentIntersectionEnv<br/>4-way intersection"]
    MARoundabout["MultiAgentRoundaboutEnv<br/>3-exit roundabout"]
    MATollgate["MultiAgentTollgateEnv<br/>Split-merge tollgate"]
    MABottleneck["MultiAgentBottleneckEnv<br/>Lane reduction"]
    
    IntersectionMap["MAIntersectionMap<br/>InterSection block"]
    RoundaboutMap["MARoundaboutMap<br/>Roundabout block"]
    TollgateMap["MATollGateMap<br/>Split + TollGate + Merge"]
    BottleneckMap["MABottleneckMap<br/>Merge + Split sequence"]
    
    MultiAgentMetaDrive --> MAIntersection
    MultiAgentMetaDrive --> MARoundabout
    MultiAgentMetaDrive --> MATollgate
    MultiAgentMetaDrive --> MABottleneck
    
    MAIntersection --> IntersectionMap
    MARoundabout --> RoundaboutMap
    MATollgate --> TollgateMap
    MABottleneck --> BottleneckMap
```

**Sources:** [metadrive/envs/marl_envs/marl_intersection.py:97-107](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:146-154](), [metadrive/envs/marl_envs/marl_tollgate.py:177-190](), [metadrive/envs/marl_envs/marl_bottleneck.py:81-139]()

### MultiAgentIntersectionEnv

A 4-way intersection environment with configurable lane numbers and U-turn control:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 4 roads (1 entry + 3 exits) |
| Default Agents | 30 |
| Exit Length | 60m |
| Lane Number | 2 (configurable) |
| U-Turn | Enabled if `lane_num > 1` |

**Sources:** [metadrive/envs/marl_envs/marl_intersection.py:12-107]()

### MultiAgentTollgateEnv

A tollgate environment that penalizes speeding and rewards stopping:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 2 roads (entry + merge exit) |
| Default Agents | 40 |
| Toll Lane Number | 8 (from 3 entrance lanes) |
| Min Pass Steps | 30 (6 seconds at 10Hz) |
| Special Reward | `overspeed_penalty` in tollgate zone |

The `TollGateObservation` adds two extra features: `[in_toll_zone, can_exit]`.

**Sources:** [metadrive/envs/marl_envs/marl_tollgate.py:15-273]()

### MultiAgentRoundaboutEnv

A 3-exit roundabout with dynamic destination assignment:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 4 roads (1 entry + 3 exits) |
| Default Agents | 40 |
| Exit Length | 60m |
| Inner Radius | 30m |
| Exit Radius | 10m |
| Angle | 70° |

The `RoundaboutSpawnManager` randomly assigns exit destinations excluding U-turns.

**Sources:** [metadrive/envs/marl_envs/marl_inout_roundabout.py:12-154]()

### MultiAgentBottleneckEnv

A lane reduction scenario testing merging behavior:

| Configuration | Value |
|---------------|-------|
| Spawn Roads | 2 roads (entry + split exit) |
| Default Agents | 20 |
| Bottle Lane Num | 4 |
| Neck Lane Num | 1 |
| Neck Length | 20m |
| Special Termination | `cross_yellow_line_done=True` |

**Sources:** [metadrive/envs/marl_envs/marl_bottleneck.py:10-139]()

## Environment Variants

### ScenarioOnlineEnv

Allows programmatic scenario data injection without pre-loading datasets:

```python
env = ScenarioOnlineEnv({"store_map": False})
env.set_scenario(scenario_data)  # Set before reset
env.reset()
```

Uses `ScenarioOnlineDataManager` instead of `ScenarioDataManager` for on-demand data.

**Sources:** [metadrive/envs/scenario_env.py:414-440]()

### ScenarioWaypointEnv

Supports waypoint-based control where the agent receives multiple waypoints per step:

```python
SCENARIO_WAYPOINT_ENV_CONFIG = dict(
    waypoint_horizon=5,  # Number of waypoints per step
    agent_policy=WaypointPolicy,
    set_static=True,  # Required for waypoint control
)
```

The `WaypointPolicy` caches waypoints and uses them over multiple steps when `action=None`.

**Sources:** [metadrive/envs/scenario_env.py:442-473]()

## Usage Examples

### MetaDriveEnv Example

```python
from metadrive.envs.metadrive_env import MetaDriveEnv

env = MetaDriveEnv({
    "num_scenarios": 100,
    "traffic_density": 0.1,
    "map": 3,  # 3 blocks
    "start_seed": 0,
})

obs, info = env.reset()
for _ in range(1000):
    obs, reward, terminated, truncated, info = env.step(env.action_space.sample())
    if terminated or truncated:
        obs, info = env.reset()
```

**Sources:** [metadrive/envs/metadrive_env.py:303-323]()

### ScenarioEnv Example

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.engine.asset_loader import AssetLoader

env = ScenarioEnv({
    "data_directory": AssetLoader.file_path("waymo", unix_style=False),
    "num_scenarios": 3,
    "sequential_seed": True,
    "reactive_traffic": False,  # Use replay
})

obs, info = env.reset(seed=0)
for _ in range(1000):
    obs, reward, terminated, truncated, info = env.step([0, 1])
```

**Sources:** [metadrive/envs/scenario_env.py:476-533]()

### MultiAgentMetaDrive Example

```python
from metadrive.envs.marl_envs.multi_agent_metadrive import MultiAgentMetaDrive

env = MultiAgentMetaDrive({
    "num_agents": 15,
    "allow_respawn": True,
    "crash_done": False,  # Don't terminate on crash
    "delay_done": 25,
})

obs, info = env.reset()
for _ in range(1000):
    actions = {agent_id: env.action_space.sample() for agent_id in env.agents.keys()}
    obs, reward, terminated, truncated, info = env.step(actions)
    if terminated["__all__"]:
        obs, info = env.reset()
```

**Sources:** [metadrive/envs/marl_envs/multi_agent_metadrive.py:219-246]()

---

# Page: MetaDriveEnv

# MetaDriveEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/envs/metadrive_env.py](metadrive/envs/metadrive_env.py)
- [metadrive/manager/traffic_manager.py](metadrive/manager/traffic_manager.py)
- [metadrive/policy/idm_policy.py](metadrive/policy/idm_policy.py)
- [metadrive/tests/vis_env/vis_waymo_env.py](metadrive/tests/vis_env/vis_waymo_env.py)
- [metadrive/utils/interpolating_line.py](metadrive/utils/interpolating_line.py)

</details>



## Purpose and Scope

**MetaDriveEnv** is the primary environment class for procedurally generated driving scenarios in MetaDrive. It creates infinite variations of road networks using compositional block-based generation and populates them with intelligent traffic vehicles. This environment is designed for research in generalization, exploration, and reinforcement learning where diverse training scenarios are needed.

For real-world scenario replay using datasets like Waymo or nuScenes, see [ScenarioEnv](#4.2). For the base environment interface and simulation loop mechanics, see [BaseEnv and BaseEngine](#3.1). For multi-agent procedural environments, see [Multi-Agent Environments](#4.3).

**Sources:** [metadrive/envs/metadrive_env.py:1-323]()

---

## Class Overview and Inheritance

`MetaDriveEnv` extends `BaseEnv` and adds procedural generation capabilities. It is located at [metadrive/envs/metadrive_env.py:97-302]().

### Class Hierarchy

```mermaid
graph TB
    BaseEnv["BaseEnv<br/>(Gymnasium Interface)"]
    MetaDriveEnv["MetaDriveEnv<br/>(Procedural Generation)"]
    SafeMetaDrive["SafeMetaDriveEnv<br/>(Cost Tracking)"]
    TopDownEnv["TopDownMetaDrive<br/>(Multi-channel Obs)"]
    
    BaseEnv --> MetaDriveEnv
    MetaDriveEnv --> SafeMetaDrive
    MetaDriveEnv --> TopDownEnv
    
    Config["Config System"]
    PGMapManager["PGMapManager"]
    PGTrafficManager["PGTrafficManager"]
    TrafficObjectManager["TrafficObjectManager"]
    IDMPolicy["IDMPolicy"]
    
    MetaDriveEnv -.configures.-> Config
    MetaDriveEnv -.registers.-> PGMapManager
    MetaDriveEnv -.registers.-> PGTrafficManager
    MetaDriveEnv -.registers.-> TrafficObjectManager
    PGTrafficManager -.assigns.-> IDMPolicy
```

**Sources:** [metadrive/envs/metadrive_env.py:97-108]()

---

## Default Configuration

`MetaDriveEnv` defines `METADRIVE_DEFAULT_CONFIG` at [metadrive/envs/metadrive_env.py:16-94](), which extends the base configuration with procedural generation settings.

### Configuration Categories

| Category | Key Parameters | Description |
|----------|---------------|-------------|
| **Generalization** | `start_seed`, `num_scenarios` | Control scenario diversity (seeds 0 to N-1) |
| **PG Map Config** | `map`, `map_config`, `block_dist_config` | Procedural map generation settings |
| **Traffic** | `traffic_density`, `traffic_mode`, `random_traffic` | Traffic vehicle spawning and behavior |
| **Objects** | `accident_prob`, `static_traffic_object` | Static obstacles and accidents |
| **Agent** | `vehicle_config`, `agent_configs`, `random_spawn_lane_index` | Ego vehicle configuration |
| **Reward Scheme** | `success_reward`, `driving_reward`, `speed_reward`, penalties | Reward shaping parameters |
| **Cost Scheme** | `crash_vehicle_cost`, `out_of_road_cost` | Safe RL cost signals |
| **Termination** | `out_of_road_done`, `crash_vehicle_done`, etc. | Episode termination conditions |

### Configuration Processing

The `_post_process_config` method at [metadrive/envs/metadrive_env.py:114-131]() performs several transformations:

1. **Map Config Parsing:** Calls `parse_map_config()` to convert the simple `map` parameter (int or string) into a full `map_config` dictionary at [metadrive/envs/metadrive_env.py:122-124]()
2. **Vehicle Config Propagation:** Ensures `norm_pixel` and `random_agent_model` settings propagate to vehicle configuration at [metadrive/envs/metadrive_env.py:125-126]()
3. **Agent Config Merging:** In single-agent mode, merges `vehicle_config` with `agent_configs[DEFAULT_AGENT]` at [metadrive/envs/metadrive_env.py:127-130]()

```mermaid
graph LR
    Input["User Config"]
    Post["_post_process_config()"]
    Parse["parse_map_config()"]
    MapConfig["map_config Dict"]
    VehicleConfig["vehicle_config"]
    AgentConfig["agent_configs"]
    
    Input --> Post
    Post --> Parse
    Parse --> MapConfig
    Post --> VehicleConfig
    Post --> AgentConfig
    
    MapConfig -.contains.-> GenType["GENERATE_TYPE"]
    MapConfig -.contains.-> GenConfig["GENERATE_CONFIG"]
    MapConfig -.contains.-> LaneWidth["LANE_WIDTH"]
    MapConfig -.contains.-> LaneNum["LANE_NUM"]
```

**Sources:** [metadrive/envs/metadrive_env.py:16-131](), [metadrive/component/map/pg_map.py]()

---

## Manager Registration

`MetaDriveEnv` registers specialized managers in `setup_engine()` at [metadrive/envs/metadrive_env.py:292-300]().

### Manager System

```mermaid
graph TB
    Engine["BaseEngine"]
    MapMgr["PGMapManager<br/>(Procedural Map Generation)"]
    TrafficMgr["PGTrafficManager<br/>(Traffic Vehicles)"]
    ObjectMgr["TrafficObjectManager<br/>(Static Accidents)"]
    
    MetaDriveEnv["MetaDriveEnv.setup_engine()"]
    
    MetaDriveEnv -->|"register_manager('map_manager')"| MapMgr
    MetaDriveEnv -->|"register_manager('traffic_manager')"| TrafficMgr
    MetaDriveEnv -->|"register_manager('object_manager')<br/>(if accident_prob > 0)"| ObjectMgr
    
    MapMgr -.manages.-> PGMap["PGMap<br/>(Block Assembly)"]
    TrafficMgr -.manages.-> Vehicles["Traffic Vehicles<br/>(IDMPolicy)"]
    ObjectMgr -.manages.-> Accidents["Cone/Warning<br/>Static Objects"]
```

The three managers are:

1. **PGMapManager** ([metadrive/manager/pg_map_manager.py]()): Generates procedural maps from `PGBlock` components based on `map_config`. Handles map lifecycle and provides `current_map` property.

2. **PGTrafficManager** ([metadrive/manager/traffic_manager.py:34-365]()): Spawns and controls traffic vehicles using `IDMPolicy`. Supports multiple traffic modes:
   - `TrafficMode.Basic`: Spawn once
   - `TrafficMode.Respawn`: Respawn when vehicles leave
   - `TrafficMode.Trigger`: Spawn when ego approaches blocks
   - `TrafficMode.Hybrid`: Mix of trigger and respawn

3. **TrafficObjectManager** (optional): Creates static accident objects (cones, warning signs) on random blocks with probability `accident_prob`.

**Sources:** [metadrive/envs/metadrive_env.py:292-300](), [metadrive/manager/traffic_manager.py:34-365]()

---

## Reward Function

The `reward_function()` at [metadrive/envs/metadrive_env.py:246-290]() implements a dense reward scheme with terminal bonuses/penalties.

### Reward Calculation Flow

```mermaid
graph TB
    Start["reward_function(vehicle_id)"]
    Vehicle["Get vehicle = agents[vehicle_id]"]
    
    CheckLane["Is vehicle in<br/>navigation.current_ref_lanes?"]
    UseCurrent["current_lane = vehicle.lane"]
    UseRef["current_lane = current_ref_lanes[0]"]
    
    LocalCoord["Compute local coordinates:<br/>long_last, long_now, lateral_now"]
    
    Lateral{"use_lateral_reward?"}
    CalcLateral["lateral_factor = clip(1-2*abs(lat)/width)"]
    NoLateral["lateral_factor = 1.0"]
    
    StepReward["reward = driving_reward * (long_now - long_last)<br/>* lateral_factor * positive_road"]
    SpeedReward["reward += speed_reward * (speed_km_h / max_speed_km_h)"]
    
    CheckTerminal{"Check terminal states"}
    Success["reward = success_reward"]
    OutOfRoad["reward = -out_of_road_penalty"]
    CrashVehicle["reward = -crash_vehicle_penalty"]
    CrashObject["reward = -crash_object_penalty"]
    CrashSidewalk["reward = -crash_sidewalk_penalty"]
    
    RouteComp["step_info['route_completion']<br/>= vehicle.navigation.route_completion"]
    Return["return reward, step_info"]
    
    Start --> Vehicle
    Vehicle --> CheckLane
    CheckLane -->|Yes| UseCurrent
    CheckLane -->|No| UseRef
    UseCurrent --> LocalCoord
    UseRef --> LocalCoord
    LocalCoord --> Lateral
    Lateral -->|True| CalcLateral
    Lateral -->|False| NoLateral
    CalcLateral --> StepReward
    NoLateral --> StepReward
    StepReward --> SpeedReward
    SpeedReward --> CheckTerminal
    CheckTerminal --> Success
    CheckTerminal --> OutOfRoad
    CheckTerminal --> CrashVehicle
    CheckTerminal --> CrashObject
    CheckTerminal --> CrashSidewalk
    Success --> RouteComp
    OutOfRoad --> RouteComp
    CrashVehicle --> RouteComp
    CrashObject --> RouteComp
    CrashSidewalk --> RouteComp
    RouteComp --> Return
```

### Reward Components

1. **Driving Reward** (lines 273): Progress along the navigation path
   ```
   driving_reward * (long_now - long_last) * lateral_factor * positive_road
   ```
   - `long_now - long_last`: Longitudinal progress since last step
   - `lateral_factor`: Lane-keeping bonus (optional, based on `use_lateral_reward`)
   - `positive_road`: Direction multiplier (1 or -1) for correct/wrong direction

2. **Speed Reward** (line 274): Encourages driving at reasonable speeds
   ```
   speed_reward * (speed_km_h / max_speed_km_h)
   ```

3. **Terminal Rewards/Penalties** (lines 278-287):
   - Success: `+success_reward` (default: 10.0)
   - Out of road: `-out_of_road_penalty` (default: 5.0)
   - Crash vehicle: `-crash_vehicle_penalty` (default: 5.0)
   - Crash object: `-crash_object_penalty` (default: 5.0)
   - Crash sidewalk: `-crash_sidewalk_penalty` (default: 0.0)

**Sources:** [metadrive/envs/metadrive_env.py:246-290]()

---

## Cost Function

The `cost_function()` at [metadrive/envs/metadrive_env.py:206-216]() provides safe RL cost signals.

```mermaid
graph LR
    Start["cost_function(vehicle_id)"]
    Vehicle["vehicle = agents[vehicle_id]"]
    
    OutCheck{"_is_out_of_road()?"}
    VehicleCheck{"crash_vehicle?"}
    ObjectCheck{"crash_object?"}
    
    OutCost["cost = out_of_road_cost"]
    VehicleCost["cost = crash_vehicle_cost"]
    ObjectCost["cost = crash_object_cost"]
    NoCost["cost = 0"]
    
    Return["return cost, step_info"]
    
    Start --> Vehicle
    Vehicle --> OutCheck
    OutCheck -->|Yes| OutCost
    OutCheck -->|No| VehicleCheck
    VehicleCheck -->|Yes| VehicleCost
    VehicleCheck -->|No| ObjectCheck
    ObjectCheck -->|Yes| ObjectCost
    ObjectCheck -->|No| NoCost
    OutCost --> Return
    VehicleCost --> Return
    ObjectCost --> Return
    NoCost --> Return
```

### Cost Triggers

| Condition | Configuration Key | Default Cost |
|-----------|------------------|--------------|
| Out of road | `out_of_road_cost` | 1.0 |
| Crash vehicle | `crash_vehicle_cost` | 1.0 |
| Crash object | `crash_object_cost` | 1.0 |

Costs are mutually exclusive - only the first condition checked returns a non-zero cost.

**Sources:** [metadrive/envs/metadrive_env.py:206-216]()

---

## Termination Function

The `done_function()` at [metadrive/envs/metadrive_env.py:133-204]() determines episode termination based on various conditions.

### Termination Logic

```mermaid
graph TB
    Start["done_function(vehicle_id)"]
    Vehicle["vehicle = agents[vehicle_id]"]
    Collect["Collect all TerminationState flags:<br/>CRASH_VEHICLE, CRASH_OBJECT, CRASH_BUILDING<br/>CRASH_HUMAN, CRASH_SIDEWALK, OUT_OF_ROAD<br/>SUCCESS, MAX_STEP"]
    
    CheckSuccess{"SUCCESS?"}
    CheckOutRoad{"OUT_OF_ROAD and<br/>out_of_road_done?"}
    CheckCrashV{"CRASH_VEHICLE and<br/>crash_vehicle_done?"}
    CheckCrashO{"CRASH_OBJECT and<br/>crash_object_done?"}
    CheckBuilding{"CRASH_BUILDING?"}
    CheckHuman{"CRASH_HUMAN and<br/>crash_human_done?"}
    CheckMaxStep{"MAX_STEP?"}
    
    SetDone["done = True"]
    NotDone["done = False"]
    Return["return done, done_info"]
    
    Start --> Vehicle
    Vehicle --> Collect
    Collect --> CheckSuccess
    CheckSuccess -->|Yes| SetDone
    CheckSuccess -->|No| CheckOutRoad
    CheckOutRoad -->|Yes| SetDone
    CheckOutRoad -->|No| CheckCrashV
    CheckCrashV -->|Yes| SetDone
    CheckCrashV -->|No| CheckCrashO
    CheckCrashO -->|Yes| SetDone
    CheckCrashO -->|No| CheckBuilding
    CheckBuilding -->|Yes| SetDone
    CheckBuilding -->|No| CheckHuman
    CheckHuman -->|Yes| SetDone
    CheckHuman -->|No| CheckMaxStep
    CheckMaxStep -->|Yes| SetDone
    CheckMaxStep -->|No| NotDone
    SetDone --> Return
    NotDone --> Return
```

### TerminationState Values

The `done_info` dictionary at [metadrive/envs/metadrive_env.py:137-157]() contains:

| Key | Source | Description |
|-----|--------|-------------|
| `CRASH_VEHICLE` | `vehicle.crash_vehicle` | Collision with another vehicle |
| `CRASH_OBJECT` | `vehicle.crash_object` | Collision with static object |
| `CRASH_BUILDING` | `vehicle.crash_building` | Collision with building/boundary |
| `CRASH_HUMAN` | `vehicle.crash_human` | Collision with pedestrian |
| `CRASH_SIDEWALK` | `vehicle.crash_sidewalk` | Driving on sidewalk |
| `OUT_OF_ROAD` | `_is_out_of_road(vehicle)` | Off-road or on wrong line type |
| `SUCCESS` | `_is_arrive_destination(vehicle)` | Reached destination |
| `MAX_STEP` | Episode length check | Exceeded `horizon` steps |
| `CRASH` | Composite flag | Any crash condition |

### Out of Road Detection

The `_is_out_of_road()` helper at [metadrive/envs/metadrive_env.py:234-244]() checks:

```python
ret = not vehicle.on_lane
if config["out_of_route_done"]:
    ret = ret or vehicle.out_of_route
elif config["on_continuous_line_done"]:
    ret = ret or vehicle.on_yellow_continuous_line or vehicle.on_white_continuous_line or vehicle.crash_sidewalk
if config["on_broken_line_done"]:
    ret = ret or vehicle.on_broken_line
```

### Destination Arrival

The `_is_arrive_destination()` helper at [metadrive/envs/metadrive_env.py:219-232]() checks if vehicle is within 5 meters of the final lane's end and within the lane bounds.

**Sources:** [metadrive/envs/metadrive_env.py:133-244]()

---

## Map Configuration System

Map configuration is parsed from the simple `map` parameter into a full `map_config` dictionary.

### Map Parameter Options

The `map` parameter at [metadrive/envs/metadrive_env.py:22]() can be:

1. **Integer N**: Generate a map with N blocks
2. **String sequence**: Specify block types (e.g., "XSSCR" for straight, curve, roundabout blocks)
3. **File path**: Load block sequence from file

### Parse Flow

```mermaid
graph TB
    MapParam["map parameter<br/>(int, str, or path)"]
    ParseFunc["parse_map_config()"]
    
    CheckInt{"Is int?"}
    CheckStr{"Is str?"}
    CheckPath{"Is file path?"}
    
    IntMethod["GENERATE_TYPE = BIG_BLOCK_NUM<br/>GENERATE_CONFIG = N"]
    StrMethod["GENERATE_TYPE = BIG_BLOCK_SEQUENCE<br/>GENERATE_CONFIG = 'XSSCR...'"]
    PathMethod["GENERATE_TYPE = BIG_BLOCK_SEQUENCE<br/>GENERATE_CONFIG = file_path"]
    
    MapConfig["map_config Dict"]
    
    MapParam --> ParseFunc
    ParseFunc --> CheckInt
    CheckInt -->|Yes| IntMethod
    CheckInt -->|No| CheckStr
    CheckStr -->|Yes| StrMethod
    CheckStr -->|No| CheckPath
    CheckPath -->|Yes| PathMethod
    
    IntMethod --> MapConfig
    StrMethod --> MapConfig
    PathMethod --> MapConfig
    
    MapConfig -.contains.-> BaseMapKeys["BaseMap.GENERATE_TYPE<br/>BaseMap.GENERATE_CONFIG<br/>BaseMap.LANE_WIDTH<br/>BaseMap.LANE_NUM<br/>exit_length<br/>start_position"]
```

### Default Map Config Structure

At [metadrive/envs/metadrive_env.py:26-33]():

```python
map_config = {
    BaseMap.GENERATE_TYPE: MapGenerateMethod.BIG_BLOCK_NUM,
    BaseMap.GENERATE_CONFIG: None,  # Filled by parse_map_config
    BaseMap.LANE_WIDTH: 3.5,        # meters
    BaseMap.LANE_NUM: 3,            # lanes per direction
    "exit_length": 50,              # meters
    "start_position": [0, 0],       # world coordinates
}
```

**Sources:** [metadrive/envs/metadrive_env.py:16-33](), [metadrive/envs/metadrive_env.py:122-124](), [metadrive/component/map/pg_map.py]()

---

## Traffic Configuration and IDM Integration

Traffic vehicles are spawned by `PGTrafficManager` and controlled by `IDMPolicy`.

### Traffic Modes

```mermaid
graph TB
    Config["traffic_mode config"]
    
    Basic["TrafficMode.Basic<br/>Spawn once at reset"]
    Respawn["TrafficMode.Respawn<br/>Respawn when leaving"]
    Trigger["TrafficMode.Trigger<br/>Spawn when ego approaches"]
    Hybrid["TrafficMode.Hybrid<br/>Mix of trigger + respawn"]
    
    Config --> Basic
    Config --> Respawn
    Config --> Trigger
    Config --> Hybrid
    
    Basic -.uses.-> SpawnBasic["_create_basic_vehicles()"]
    Respawn -.uses.-> SpawnBasic
    Trigger -.uses.-> SpawnTrigger["_create_trigger_vehicles()"]
    Hybrid -.uses.-> SpawnTrigger
    
    SpawnBasic --> IDM["Assign IDMPolicy"]
    SpawnTrigger --> IDM
    
    IDM -.controls.-> Accel["Acceleration<br/>(IDM model)"]
    IDM -.controls.-> Steering["Steering<br/>(PID controller)"]
    IDM -.performs.-> LaneChange["Lane Change<br/>(safety checks)"]
```

### Traffic Density

At [metadrive/envs/metadrive_env.py:37](), `traffic_density` is a float in [0.0, 1.0]:
- 0.0: No traffic vehicles
- 0.1: ~10% of available spawn points filled (default)
- 1.0: Maximum density (one vehicle every `VEHICLE_GAP = 10m`)

### IDMPolicy Integration

Traffic vehicles use `IDMPolicy` at [metadrive/policy/idm_policy.py:178-413]() which provides:

1. **Longitudinal Control**: Intelligent Driver Model for acceleration based on front vehicle distance and speed
2. **Lateral Control**: PID-based steering to follow lane centerline
3. **Lane Change**: Safety checks for overtaking and routing-based lane changes
4. **Traffic Light**: Stops at red lights

The policy is assigned at traffic vehicle creation:
```python
from metadrive.policy.idm_policy import IDMPolicy
self.add_policy(random_v.id, IDMPolicy, random_v, self.generate_seed())
```

**Sources:** [metadrive/envs/metadrive_env.py:36-49](), [metadrive/manager/traffic_manager.py:54-283](), [metadrive/policy/idm_policy.py:178-413]()

---

## Agent Configuration

Agent (ego vehicle) configuration at [metadrive/envs/metadrive_env.py:60-68]().

### Vehicle Configuration Merging

```mermaid
graph LR
    GlobalVC["vehicle_config<br/>(global defaults)"]
    AgentSpec["agent_configs[DEFAULT_AGENT]<br/>(agent-specific)"]
    Navigation["navigation_module:<br/>NodeNetworkNavigation"]
    
    Merge["Config merging in<br/>_post_process_config()"]
    
    FinalConfig["Final agent vehicle_config"]
    
    GlobalVC --> Merge
    AgentSpec --> Merge
    Navigation -.default in.-> GlobalVC
    
    Merge --> FinalConfig
    
    FinalConfig -.contains.-> Spawn["spawn_lane_index:<br/>(FirstPGBlock.NODE_1,<br/>FirstPGBlock.NODE_2, 0)"]
    FinalConfig -.contains.-> Color["use_special_color: True"]
```

### Spawn Lane Configuration

At [metadrive/envs/metadrive_env.py:61-67]():

- **Default spawn**: `(FirstPGBlock.NODE_1, FirstPGBlock.NODE_2, 0)` - First lane of first block
- **Random spawn**: If `random_spawn_lane_index=True`, spawn location is randomized across available lanes

### Navigation Module

Default navigation is `NodeNetworkNavigation` which navigates procedurally generated `NodeRoadNetwork` graphs. For scenario-based navigation, see [ScenarioEnv](#4.2) which uses `TrajectoryNavigation`.

**Sources:** [metadrive/envs/metadrive_env.py:60-68](), [metadrive/component/navigation_module/node_network_navigation.py]()

---

## Usage Example

```python
from metadrive.envs.metadrive_env import MetaDriveEnv

env = MetaDriveEnv({
    # Generalization
    "num_scenarios": 100,           # 100 different maps
    "start_seed": 0,
    
    # Map
    "map": 5,                       # 5 blocks
    "random_lane_width": False,
    "random_lane_num": False,
    
    # Traffic
    "traffic_density": 0.1,
    "traffic_mode": "trigger",
    
    # Rewards
    "driving_reward": 1.0,
    "speed_reward": 0.1,
    "success_reward": 10.0,
    
    # Termination
    "crash_vehicle_done": True,
    "out_of_road_done": True,
})

obs, info = env.reset(seed=0)  # Load scenario 0
for _ in range(1000):
    action = env.action_space.sample()
    obs, reward, terminated, truncated, info = env.step(action)
    if terminated or truncated:
        obs, info = env.reset()  # Next scenario
env.close()
```

**Sources:** [metadrive/envs/metadrive_env.py:303-322]()

---

# Page: ScenarioEnv

# ScenarioEnv

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)

</details>



## Purpose and Scope

`ScenarioEnv` is an environment class for loading and replaying real-world driving scenarios from recorded datasets such as Waymo Open Motion Dataset and nuScenes. Unlike procedurally-generated environments (see [MetaDriveEnv](#4.1)), `ScenarioEnv` reconstructs real-world traffic situations, enabling sim-to-real transfer research, imitation learning, and closed-loop evaluation on recorded data.

This page covers the core `ScenarioEnv` class, its specialized managers, configuration system, reward/cost functions, and two variants: `ScenarioOnlineEnv` for programmatic scenario creation and `ScenarioWaypointEnv` for waypoint-based control. For information about the scenario data format, see [ScenarioDescription Format](#10.1). For dataset loading mechanisms, see [Scenario Data Manager](#10.2).

Sources: [metadrive/envs/scenario_env.py:1-22]()

---

## Architecture Overview

`ScenarioEnv` extends `BaseEnv` and integrates specialized managers to handle scenario-specific functionality. The environment orchestrates data loading, map reconstruction, traffic replay, and agent simulation.

### ScenarioEnv Component Architecture

```mermaid
graph TB
    subgraph "Environment Layer"
        ScenarioEnv["ScenarioEnv<br/>(BaseEnv subclass)"]
    end
    
    subgraph "Specialized Managers"
        DataMgr["ScenarioDataManager<br/>Dataset loading & caching"]
        MapMgr["ScenarioMapManager<br/>Road network reconstruction"]
        TrafficMgr["ScenarioTrafficManager<br/>NPC replay"]
        LightMgr["ScenarioLightManager<br/>Traffic light states"]
        CurriculumMgr["ScenarioCurriculumManager<br/>Difficulty progression"]
        AgentMgr["ScenarioAgentManager<br/>Ego vehicle management"]
    end
    
    subgraph "Core Functions"
        DoneFn["done_function()<br/>Termination logic"]
        RewardFn["reward_function()<br/>Dense driving reward"]
        CostFn["cost_function()<br/>Safety violations"]
        SeedFn["_reset_global_seed()<br/>Scenario selection"]
    end
    
    subgraph "Data Source"
        Dataset["Scenario Dataset<br/>Waymo/nuScenes"]
    end
    
    ScenarioEnv --> DataMgr
    ScenarioEnv --> MapMgr
    ScenarioEnv --> TrafficMgr
    ScenarioEnv --> LightMgr
    ScenarioEnv --> CurriculumMgr
    ScenarioEnv --> AgentMgr
    
    ScenarioEnv --> DoneFn
    ScenarioEnv --> RewardFn
    ScenarioEnv --> CostFn
    ScenarioEnv --> SeedFn
    
    DataMgr --> Dataset
    MapMgr --> DataMgr
    TrafficMgr --> DataMgr
    LightMgr --> DataMgr
    CurriculumMgr --> DataMgr
```

Sources: [metadrive/envs/scenario_env.py:117-158]()

---

## Configuration System

`ScenarioEnv` uses an extensive configuration dictionary `SCENARIO_ENV_CONFIG` that controls all aspects of scenario loading, rendering, and behavior evaluation.

### Configuration Categories

| Category | Key Parameters | Default Value | Purpose |
|----------|---------------|---------------|---------|
| **Scenario Selection** | `data_directory` | `AssetLoader.file_path("nuscenes")` | Path to scenario dataset |
| | `start_scenario_index` | `0` | Starting scenario ID |
| | `num_scenarios` | `3` | Number of scenarios to load |
| | `sequential_seed` | `False` | Whether to iterate sequentially |
| **Multi-Worker** | `worker_index` | `0` | Worker ID for distributed sampling |
| | `num_workers` | `1` | Total number of workers |
| **Curriculum** | `curriculum_level` | `1` | Number of difficulty levels (1=disabled) |
| | `target_success_rate` | `0.8` | Target success rate for level-up |
| **Map** | `store_map` | `True` | Cache map objects |
| | `map_region_size` | `1024` | Map rendering region size (meters) |
| | `cull_lanes_outside_map` | `True` | Remove lanes outside region |
| **Traffic** | `no_traffic` | `False` | Disable all traffic objects |
| | `reactive_traffic` | `False` | Use IDM instead of replay |
| | `filter_overlapping_car` | `True` | Remove vehicles colliding with ego |
| **Agent** | `navigation_module` | `TrajectoryNavigation` | Navigation type for ego vehicle |
| | `set_static` | `False` | Disable physics (for per-frame capture) |
| **Rewards** | `success_reward` | `5.0` | Reward for reaching destination |
| | `driving_reward` | `1.0` | Per-meter forward progress |
| | `crash_vehicle_penalty` | `1.0` | Penalty for vehicle collision |
| **Costs** | `crash_vehicle_cost` | `1.0` | Safety cost for vehicle collision |
| | `out_of_road_cost` | `1.0` | Safety cost for leaving road |
| **Termination** | `out_of_route_done` | `False` | Terminate on route deviation |
| | `crash_vehicle_done` | `False` | Terminate on vehicle collision |
| | `relax_out_of_road_done` | `True` | Use lateral distance threshold |

Sources: [metadrive/envs/scenario_env.py:22-104]()

### Configuration Post-Processing

The `_post_process_config` method applies special logic for the `use_bounding_box` feature, which replaces vehicle models with colored bounding boxes for visualization:

```mermaid
graph LR
    ConfigIn["Input Config"]
    CheckBox{"use_bounding_box<br/>== True?"}
    SetColors["Set random_color=True<br/>Set vehicle_model=<br/>varying_dynamics_bounding_box"]
    ConfigOut["Output Config"]
    
    ConfigIn --> CheckBox
    CheckBox -->|Yes| SetColors
    CheckBox -->|No| ConfigOut
    SetColors --> ConfigOut
```

Sources: [metadrive/envs/scenario_env.py:137-144]()

---

## Manager System Integration

`ScenarioEnv` registers specialized managers during engine setup. Each manager handles a specific aspect of scenario simulation.

### Manager Registration and Initialization

```mermaid
graph TB
    SetupEngine["setup_engine()"]
    RegisterData["Register data_manager<br/>(ScenarioDataManager)"]
    RegisterMap["Register map_manager<br/>(ScenarioMapManager)"]
    CheckTraffic{"no_traffic<br/>config?"}
    RegisterTraffic["Register traffic_manager<br/>(ScenarioTrafficManager)"]
    CheckLight{"no_light<br/>config?"}
    RegisterLight["Register light_manager<br/>(ScenarioLightManager)"]
    RegisterCurriculum["Register curriculum_manager<br/>(ScenarioCurriculumManager)"]
    
    SetupEngine --> RegisterData
    RegisterData --> RegisterMap
    RegisterMap --> CheckTraffic
    CheckTraffic -->|False| RegisterTraffic
    CheckTraffic -->|True| CheckLight
    RegisterTraffic --> CheckLight
    CheckLight -->|False| RegisterLight
    CheckLight -->|True| RegisterCurriculum
    RegisterLight --> RegisterCurriculum
```

**Manager Roles:**

- **ScenarioDataManager**: Loads scenario files from disk, provides current scenario data, manages lazy loading and caching (see [Scenario Data Manager](#10.2))
- **ScenarioMapManager**: Constructs `EdgeRoadNetwork` from map features in scenario data, creates lanes and boundaries
- **ScenarioTrafficManager**: Creates and controls traffic vehicles/pedestrians, either via replay or IDM policy
- **ScenarioLightManager**: Manages traffic light states over time based on recorded data
- **ScenarioCurriculumManager**: Tracks success rates and adjusts difficulty level (see [Curriculum Learning](#10.3))
- **ScenarioAgentManager**: Manages ego vehicle lifecycle (inherited from `VehicleAgentManager`)

Sources: [metadrive/envs/scenario_env.py:149-158]()

---

## Reward Function

The reward function in `ScenarioEnv` provides dense feedback for driving behavior, combining progress-based rewards with penalties for unsafe actions.

### Reward Components

```mermaid
graph TB
    RewardFn["reward_function(vehicle_id)"]
    
    subgraph "Dense Rewards"
        DrivingReward["Driving Reward<br/>(long_now - long_last) * driving_reward"]
        LateralPenalty["Lateral Penalty<br/>-abs(lateral) / max_lateral * lateral_penalty"]
        HeadingPenalty["Heading Penalty<br/>-heading_diff / π * heading_penalty"]
        SteeringPenalty["Steering Penalty<br/>-overflow * steering_range_penalty"]
    end
    
    subgraph "Collision Penalties"
        CrashVehicle["Crash Vehicle<br/>-crash_vehicle_penalty"]
        CrashObject["Crash Object<br/>-crash_object_penalty"]
        CrashHuman["Crash Human<br/>-crash_human_penalty"]
        LaneLine["Lane Line<br/>-on_lane_line_penalty"]
    end
    
    subgraph "Terminal Rewards"
        Success["Success<br/>+success_reward"]
        OutOfRoad["Out of Road<br/>-out_of_road_penalty"]
    end
    
    ClipNonNeg{"no_negative_reward<br/>config?"}
    
    RewardFn --> DrivingReward
    RewardFn --> LateralPenalty
    RewardFn --> HeadingPenalty
    RewardFn --> SteeringPenalty
    
    DrivingReward --> ClipNonNeg
    LateralPenalty --> ClipNonNeg
    HeadingPenalty --> ClipNonNeg
    SteeringPenalty --> ClipNonNeg
    
    ClipNonNeg -->|Yes| CrashVehicle
    ClipNonNeg -->|No| CrashVehicle
    
    CrashVehicle --> Success
    CrashObject --> Success
    CrashHuman --> Success
    LaneLine --> Success
    
    Success --> OutOfRoad
```

### Reward Calculation Details

The reward is computed in stages:

1. **Progress Reward**: Measures forward movement along the reference trajectory using longitudinal coordinate difference
   - Formula: `driving_reward * (long_now - long_last)`
   - Source: [metadrive/envs/scenario_env.py:256-264]()

2. **Lane Keeping Penalties**: 
   - Lateral deviation: `-(|lateral| / max_lateral_dist) * lateral_penalty`
   - Heading alignment: `-(|heading_diff| / π) * heading_penalty`
   - Source: [metadrive/envs/scenario_env.py:266-276]()

3. **Action Smoothness**: Penalizes excessive steering at high speeds
   - Formula: `min((1/speed - |steering|), 0) * steering_range_penalty`
   - Source: [metadrive/envs/scenario_env.py:278-282]()

4. **Non-negative Clipping**: If `no_negative_reward=True`, clip to 0 before collision checks
   - Source: [metadrive/envs/scenario_env.py:284-285]()

5. **Collision Overrides**: Collisions replace the dense reward with a large negative penalty
   - Source: [metadrive/envs/scenario_env.py:288-296]()

6. **Terminal Rewards**: Success or failure overrides all previous calculations
   - Source: [metadrive/envs/scenario_env.py:301-304]()

### Additional Logging

The function also logs extensive information to `step_info`:

| Key | Description |
|-----|-------------|
| `route_completion` | Progress along reference trajectory (0 to 1) |
| `curriculum_level` | Current difficulty level |
| `scenario_index` | Current scenario seed |
| `scenario_difficulty` | Scenario difficulty score |
| `curriculum_success` | Current success rate |
| `lateral_dist` | Lateral deviation from reference |
| `step_reward_*` | Individual reward components |

Sources: [metadrive/envs/scenario_env.py:247-323]()

---

## Cost Function

The cost function tracks safety-critical events for safe RL applications. Unlike rewards, costs are never negative and accumulate independently.

### Cost Accumulation Logic

```mermaid
graph LR
    CostFn["cost_function(vehicle_id)"]
    CheckOut["Check out_of_road<br/>on_continuous_line"]
    CheckCrashVeh["Check crash_vehicle"]
    CheckCrashObj["Check crash_object"]
    CheckCrashHum["Check crash_human"]
    
    AccumCost["Accumulate cost:<br/>out_of_road_cost +<br/>crash_vehicle_cost +<br/>crash_object_cost +<br/>crash_human_cost"]
    
    StepInfo["Return (cost, step_info)<br/>with counters:<br/>num_crash_vehicle<br/>num_crash_object<br/>num_crash_human<br/>num_on_line"]
    
    CostFn --> CheckOut
    CheckOut --> CheckCrashVeh
    CheckCrashVeh --> CheckCrashObj
    CheckCrashObj --> CheckCrashHum
    CheckCrashHum --> AccumCost
    AccumCost --> StepInfo
```

**Cost Types:**
- `out_of_road_cost`: Applied when vehicle is significantly out of lane
- `crash_vehicle_cost`: Applied when colliding with another vehicle
- `crash_object_cost`: Applied when colliding with static objects
- `crash_human_cost`: Applied when colliding with pedestrians

The function also tracks occurrence counts (`num_crash_vehicle`, etc.) for statistical analysis.

Sources: [metadrive/envs/scenario_env.py:226-245]()

---

## Termination Logic

The `done_function` determines when an episode should end based on multiple criteria. It returns a boolean and a detailed dictionary of termination reasons.

### Termination Decision Tree

```mermaid
graph TB
    DoneFn["done_function(vehicle_id)"]
    
    CheckSuccess{"SUCCESS<br/>route_completion > 0.95"}
    CheckOutRoad{"OUT_OF_ROAD<br/>lateral > max_lateral"}
    CheckCrashHuman{"CRASH_HUMAN<br/>and crash_human_done"}
    CheckCrashVeh{"CRASH_VEHICLE<br/>and crash_vehicle_done"}
    CheckCrashObj{"CRASH_OBJECT<br/>and crash_object_done"}
    CheckMaxStep{"MAX_STEP<br/>episode_length >= horizon"}
    CheckAllowed{"ALLOWED_MORE_STEPS<br/>length > scenario + allowed"}
    
    SetDoneTrue["done = True"]
    LogCurriculum["Log to curriculum_manager"]
    ReturnDone["Return (done, done_info)"]
    
    DoneFn --> CheckSuccess
    CheckSuccess -->|Yes| SetDoneTrue
    CheckSuccess -->|No| CheckOutRoad
    CheckOutRoad -->|Yes| SetDoneTrue
    CheckOutRoad -->|No| CheckCrashHuman
    CheckCrashHuman -->|Yes| SetDoneTrue
    CheckCrashHuman -->|No| CheckCrashVeh
    CheckCrashVeh -->|Yes| SetDoneTrue
    CheckCrashVeh -->|No| CheckCrashObj
    CheckCrashObj -->|Yes| SetDoneTrue
    CheckCrashObj -->|No| CheckMaxStep
    CheckMaxStep -->|Yes| SetDoneTrue
    CheckMaxStep -->|No| CheckAllowed
    CheckAllowed -->|Yes| SetDoneTrue
    CheckAllowed -->|No| LogCurriculum
    
    SetDoneTrue --> LogCurriculum
    LogCurriculum --> ReturnDone
```

### Termination States

The `done_info` dictionary contains all possible termination reasons using `TerminationState` enum values:

| State | Condition | Config Override |
|-------|-----------|-----------------|
| `SUCCESS` | `route_completion > 0.95` or trajectory length < 2m | Always terminates |
| `OUT_OF_ROAD` | Lateral distance > `max_lateral_dist` (if `relax_out_of_road_done`) or on continuous line | Always terminates |
| `CRASH_VEHICLE` | Collision with vehicle | Terminates if `crash_vehicle_done=True` |
| `CRASH_OBJECT` | Collision with static object | Terminates if `crash_object_done=True` |
| `CRASH_HUMAN` | Collision with pedestrian | Terminates if `crash_human_done=True` |
| `CRASH_BUILDING` | Collision with building | Terminates if `crash_object_done=True` |
| `CRASH_SIDEWALK` | Collision with sidewalk | Included in out-of-road check |
| `MAX_STEP` | Episode length >= `horizon` | Respects `truncate_as_terminate` |

### Out-of-Road Determination

The `_is_out_of_road` helper has two modes:

1. **Relaxed mode** (`relax_out_of_road_done=True`): Uses lateral distance threshold
   - `abs(lateral) > max_lateral_dist`
   - Preferred for training as it's more lenient

2. **Strict mode**: Checks for line violations
   - On yellow/white continuous lines or crash with sidewalk
   - Optionally checks `abs(lateral) > 10` if `out_of_route_done=True`

Sources: [metadrive/envs/scenario_env.py:159-224](), [metadrive/envs/scenario_env.py:376-388]()

---

## Scenario Selection and Seeding

The `_reset_global_seed` method determines which scenario to load on each reset, supporting sequential iteration, random sampling, and multi-worker coordination.

### Seed Selection Logic

```mermaid
graph TB
    ResetSeed["_reset_global_seed(force_seed)"]
    
    CheckForce{"force_seed<br/>provided?"}
    UseForce["current_seed = force_seed"]
    
    CheckSeq{"sequential_seed<br/>config?"}
    
    subgraph "Sequential Mode"
        GetGlobal["Get engine.global_seed"]
        CheckNull{"global_seed<br/>is None?"}
        InitSeed["current_seed =<br/>start_index + worker_index"]
        IncrSeed["current_seed =<br/>global_seed + num_workers"]
        CheckWrap{"current_seed >=<br/>start + num_scenarios?"}
        WrapSeed["current_seed =<br/>start_index + worker_index"]
    end
    
    subgraph "Random Mode"
        RandSeed["current_seed = randint(<br/>start_index,<br/>start_index + num_scenarios)"]
    end
    
    ValidateSeed["Validate seed in range"]
    CallEnvSeed["Call self.seed(current_seed)"]
    
    ResetSeed --> CheckForce
    CheckForce -->|Yes| UseForce
    CheckForce -->|No| CheckSeq
    
    CheckSeq -->|Yes| GetGlobal
    GetGlobal --> CheckNull
    CheckNull -->|Yes| InitSeed
    CheckNull -->|No| IncrSeed
    IncrSeed --> CheckWrap
    CheckWrap -->|Yes| WrapSeed
    CheckWrap -->|No| ValidateSeed
    InitSeed --> ValidateSeed
    WrapSeed --> ValidateSeed
    
    CheckSeq -->|No| RandSeed
    RandSeed --> ValidateSeed
    
    UseForce --> ValidateSeed
    ValidateSeed --> CallEnvSeed
```

### Multi-Worker Coordination

When using multiple workers (e.g., with RLlib), `ScenarioEnv` ensures each worker samples different scenarios:

- **Worker assignment**: Worker `i` starts at `start_scenario_index + i`
- **Increment**: Each reset increments by `num_workers` to avoid overlap
- **Wrapping**: Seeds wrap around to the start when reaching the end
- **Validation**: Requires `sequential_seed=True` for consistency

Example with 3 workers and 10 scenarios (indices 0-9):
- Worker 0: 0 → 3 → 6 → 9 → 0 → ...
- Worker 1: 1 → 4 → 7 → 0 (wrapped) → 3 → ...
- Worker 2: 2 → 5 → 8 → 1 (wrapped) → 4 → ...

Sources: [metadrive/envs/scenario_env.py:390-411](), [metadrive/envs/scenario_env.py:124-135]()

---

## ScenarioEnv Variants

### ScenarioOnlineEnv

`ScenarioOnlineEnv` allows direct injection of scenario data without file I/O, useful for procedurally generating scenarios or modifying existing ones programmatically.

**Key differences from `ScenarioEnv`:**

1. Uses `ScenarioOnlineDataManager` instead of `ScenarioDataManager`
2. Requires `store_map=False` (maps cannot be cached)
3. Provides `set_scenario(scenario_data)` method to inject data before reset

**Usage Pattern:**
```python
env = ScenarioOnlineEnv({"store_map": False})
env.set_scenario(custom_scenario_dict)  # Must call before reset
obs, info = env.reset()
```

**Manager Override:**
The `setup_engine` method replaces the data manager after the parent setup:

```mermaid
graph LR
    ParentSetup["super().setup_engine()"]
    UpdateMgr["engine.update_manager(<br/>'data_manager',<br/>ScenarioOnlineDataManager())"]
    
    ParentSetup --> UpdateMgr
```

Sources: [metadrive/envs/scenario_env.py:414-440]()

### ScenarioWaypointEnv

`ScenarioWaypointEnv` enables external waypoint planning with up to 5 waypoints per control step, useful for motion planning research where a high-level planner generates waypoints that the environment executes.

**Configuration Requirements:**
- `set_static=True`: Disables physics updates between waypoints for deterministic teleportation
- `waypoint_horizon=5`: Number of waypoints buffered per action
- `agent_policy=WaypointPolicy`: Policy class that handles waypoint execution

**Execution Timeline:**

| Step | Action Received | Behavior |
|------|----------------|----------|
| t=0 | `env.reset()` | Return initial observation at t=0 |
| t=1 | 5 waypoints | Cache waypoints, teleport to waypoint 1, return obs |
| t=2 | `None` | Use cached waypoint 2, return obs |
| t=3 | `None` | Use cached waypoint 3, return obs |
| t=4 | `None` | Use cached waypoint 4, return obs |
| t=5 | `None` | Use cached waypoint 5, return obs |
| t=6 | New waypoints required | Force new waypoints, teleport to first |

**Implementation Details:**
Most logic is implemented in `WaypointPolicy`, which maintains the waypoint buffer and handles teleportation. The static flag prevents "falling from sky" artifacts but makes visualization choppy since the vehicle jumps between positions.

Sources: [metadrive/envs/scenario_env.py:442-474](), [metadrive/envs/scenario_env.py:106-114]()

---

## Integration with Other Systems

### Navigation Module

`ScenarioEnv` uses `TrajectoryNavigation` by default, which tracks the ego vehicle's trajectory from the scenario data:

- Provides `route_completion` metric (0 to 1)
- Computes `current_longitude` (progress along trajectory)
- Computes `current_lateral` (deviation from trajectory)
- Provides `current_heading_theta_at_long` for heading alignment checks

This differs from procedural environments which use `NodeNavigation` for graph-based pathfinding.

Sources: [metadrive/envs/scenario_env.py:59-64]()

### Terrain and Map Rendering

The terrain system consumes semantic and height maps from the scenario map:

```mermaid
graph LR
    ScenarioMap["ScenarioMapManager"]
    GetSemantic["get_semantic_map()"]
    GetHeight["get_height_map()"]
    Terrain["Terrain"]
    
    ScenarioMap --> GetSemantic
    ScenarioMap --> GetHeight
    GetSemantic --> Terrain
    GetHeight --> Terrain
```

The `map_region_size` config parameter determines the terrain rendering region. Larger values accommodate bigger maps but increase memory usage.

Sources: [metadrive/envs/scenario_env.py:43-44](), [metadrive/engine/core/terrain.py:107-169]()

### Curriculum Learning Integration

The `done_function` logs success and route completion to the curriculum manager on every termination:

```python
self.engine.curriculum_manager.log_episode(
    done_info[TerminationState.SUCCESS], 
    vehicle.navigation.route_completion
)
```

This data is used to track performance and potentially adjust difficulty. See [Curriculum Learning](#10.3) for details on level progression.

Sources: [metadrive/envs/scenario_env.py:219-222]()

---

## Example Usage

### Basic Scenario Replay

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.engine.asset_loader import AssetLoader
from metadrive.policy.replay_policy import ReplayEgoCarPolicy

env = ScenarioEnv({
    "use_render": True,
    "agent_policy": ReplayEgoCarPolicy,
    "data_directory": AssetLoader.file_path("nuscenes", unix_style=False),
    "num_scenarios": 10,
    "sequential_seed": True
})

obs, info = env.reset(seed=0)
for _ in range(1000):
    obs, reward, terminated, truncated, info = env.step([0, 0])
    env.render()
    if terminated or truncated:
        obs, info = env.reset()
```

Sources: [metadrive/envs/scenario_env.py:476-533](), [metadrive/examples/drive_in_real_env.py:21-67]()

### Programmatic Scenario Creation

```python
from metadrive.envs.scenario_env import ScenarioOnlineEnv

env = ScenarioOnlineEnv({"store_map": False})

# Create custom scenario data
scenario_data = {
    "tracks": {...},
    "map_features": {...},
    "metadata": {...}
}

env.set_scenario(scenario_data)
obs, info = env.reset()
```

Sources: [metadrive/envs/scenario_env.py:414-440]()

### Multi-Worker Sampling (RLlib)

```python
config = {
    "num_scenarios": 1000,
    "sequential_seed": True,
    "num_workers": 8,
    "worker_index": 0  # Set by RLlib automatically
}

# Worker 0 samples: 0, 8, 16, 24, ...
# Worker 1 samples: 1, 9, 17, 25, ...
# Worker 2 samples: 2, 10, 18, 26, ...
```

Sources: [metadrive/envs/scenario_env.py:129-134](), [metadrive/envs/scenario_env.py:390-411]()

---

# Page: Multi-Agent Environments

# Multi-Agent Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/envs/marl_envs/marl_bottleneck.py](metadrive/envs/marl_envs/marl_bottleneck.py)
- [metadrive/envs/marl_envs/marl_inout_roundabout.py](metadrive/envs/marl_envs/marl_inout_roundabout.py)
- [metadrive/envs/marl_envs/marl_intersection.py](metadrive/envs/marl_envs/marl_intersection.py)
- [metadrive/envs/marl_envs/marl_tollgate.py](metadrive/envs/marl_envs/marl_tollgate.py)
- [metadrive/envs/marl_envs/multi_agent_metadrive.py](metadrive/envs/marl_envs/multi_agent_metadrive.py)

</details>



This document provides detailed technical information about the multi-agent environments in MetaDrive. These environments allow for simulating traffic scenarios with multiple autonomous vehicles that can interact with each other. The multi-agent framework extends the base MetaDrive environment to support concurrent control of multiple vehicles, each with its own observation space, action space, and reward function.

For information about the base single-agent MetaDrive environment, see [MetaDriveEnv](#4.1). For scenario-based environments, see [ScenarioEnv](#4.2).

## 1. Multi-Agent Architecture Overview

The multi-agent environments in MetaDrive are built on a modular architecture that extends the base environment to support multiple agents.

```mermaid
classDiagram
    class MetaDriveEnv {
        +step(action)
        +reset()
        +done_function()
        +reward_function()
    }
    
    class MultiAgentMetaDrive {
        +step(actions_dict)
        +reset()
        +done_function(vehicle_id)
        +reward_function(vehicle_id)
        +_respawn_vehicles()
        +_after_vehicle_done()
    }
    
    class MAIntersectionEnv {
        +setup_engine()
        +default_config()
    }
    
    class MARoundaboutEnv {
        +setup_engine()
        +default_config()
    }
    
    class MATollgateEnv {
        +step()
        +reward_function(vehicle_id)
        +done_function(vehicle_id)
        +get_single_observation()
    }
    
    class MABottleneckEnv {
        +setup_engine()
        +_is_out_of_road(vehicle)
        +reward_function(vehicle_id)
    }
    
    MetaDriveEnv <|-- MultiAgentMetaDrive
    MultiAgentMetaDrive <|-- MAIntersectionEnv
    MultiAgentMetaDrive <|-- MARoundaboutEnv
    MultiAgentMetaDrive <|-- MATollgateEnv
    MultiAgentMetaDrive <|-- MABottleneckEnv
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py](), [metadrive/envs/marl_envs/marl_intersection.py](), [metadrive/envs/marl_envs/marl_inout_roundabout.py](), [metadrive/envs/marl_envs/marl_tollgate.py](), [metadrive/envs/marl_envs/marl_bottleneck.py]()

## 2. Base Multi-Agent Environment

The `MultiAgentMetaDrive` class serves as the foundation for all multi-agent environments in MetaDrive. It extends the `MetaDriveEnv` class with functionality specific to managing multiple agents.

### 2.1 Default Configuration

The `MultiAgentMetaDrive` class comes with a default configuration that defines the basic parameters for a multi-agent environment:

```python
MULTI_AGENT_METADRIVE_DEFAULT_CONFIG = dict(
    is_multi_agent=True,
    num_agents=15,
    random_agent_model=False,
    force_seed_spawn_manager=False,
    crash_done=True,
    out_of_road_done=True,
    delay_done=25,
    allow_respawn=True,
    spawn_roads=[Road(FirstPGBlock.NODE_2, FirstPGBlock.NODE_3)],
    horizon=1000,
    vehicle_config=dict(
        lidar=dict(num_lasers=72, distance=40, num_others=0),
        random_color=True,
        spawn_lane_index=(FirstPGBlock.NODE_1, FirstPGBlock.NODE_2, 0),
        vehicle_model="static_default",
    ),
    # Reward parameters
    out_of_road_penalty=10,
    crash_vehicle_penalty=10,
    crash_object_penalty=10,
    crash_vehicle_cost=1,
    crash_object_cost=1,
    out_of_road_cost=0,
    # Environment settings
    traffic_density=0.0,
    camera_height=4,
    interface_panel=["dashboard"],
    truncate_as_terminate=True,
)
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:12-62]()

### 2.2 Key Methods

The `MultiAgentMetaDrive` class implements several key methods to handle multi-agent functionality:

#### 2.2.1 Step Method

The `step` method takes a dictionary of actions keyed by agent IDs and returns dictionaries for observations, rewards, termination signals, and information for each agent:

```python
def step(self, actions):
    o, r, tm, tc, i = super(MultiAgentMetaDrive, self).step(actions)
    o, r, tm, tc, i = self._after_vehicle_done(o, r, tm, tc, i)
    
    # Update respawn manager
    if self.config["horizon"] and self.episode_step >= self.config["horizon"]:
        self.agent_manager.set_allow_respawn(False)
    new_obs_dict, new_info_dict = self._respawn_vehicles(randomize_position=self.config["random_traffic"])
    if new_obs_dict:
        for new_id, new_obs in new_obs_dict.items():
            o[new_id] = new_obs
            r[new_id] = 0.0
            i[new_id] = new_info_dict[new_id]
            tm[new_id] = False
            tc[new_id] = False
    
    # Update __all__ flags
    tc["__all__"] = all(tc.values())
    tm["__all__"] = all(tm.values())
    
    return o, r, tm, tc, i
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:130-151]()

#### 2.2.2 Respawn Mechanism

The `_respawn_vehicles` method handles spawning new vehicles when existing ones terminate:

```python
def _respawn_vehicles(self, randomize_position=False):
    new_obs_dict = {}
    new_info_dict = {}
    if not self.agent_manager.allow_respawn:
        return new_obs_dict, new_info_dict
    while True:
        new_id, new_obs, step_info = self._respawn_single_vehicle(randomize_position=randomize_position)
        if new_obs is not None:
            new_obs_dict[new_id] = new_obs
            new_info_dict[new_id] = step_info
        else:
            break
    return new_obs_dict, new_info_dict
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:176-188]()

#### 2.2.3 Done Function

The `done_function` determines when an agent's episode should terminate:

```python
def done_function(self, vehicle_id):
    done, done_info = super(MultiAgentMetaDrive, self).done_function(vehicle_id)
    if done_info["max_step"]:
        return done, done_info

    if done_info[TerminationState.CRASH] and (not self.config["crash_done"]):
        if not (done_info[TerminationState.SUCCESS] or done_info[TerminationState.OUT_OF_ROAD]):
            # Does not revert done if high-priority termination happens!
            done = False

    if done_info[TerminationState.OUT_OF_ROAD] and (not self.config["out_of_road_done"]):
        if not done_info[TerminationState.SUCCESS]:
            done = False

    return done, done_info
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:114-128]()

### 2.3 Agent Lifecycle

The following diagram illustrates the lifecycle of an agent in a multi-agent environment:

```mermaid
flowchart TB
    subgraph "Agent Lifecycle"
        Init["Agent Initialization"]
        Active["Active Agent State"]
        Term["Termination Conditions\n- Crash\n- Out of Road\n- Success\n- Max Steps"]
        Done["Agent Done State"]
        Respawn["Agent Respawn"]
        
        Init --> Active
        Active --> Term
        Term -- "Terminated" --> Done
        Done -- "allow_respawn=True" --> Respawn
        Respawn --> Init
        Done -- "allow_respawn=False" --> End["End of Episode"]
    end
    
    subgraph "Respawn Process"
        Check["Check Available\nSpawn Places"]
        Create["Create New Agent"]
        Config["Configure Spawn\nand Destination"]
        Reset["Reset Vehicle"]
        Observe["Generate Initial\nObservation"]
        
        Check --> Create
        Create --> Config
        Config --> Reset
        Reset --> Observe
    end
    
    Done --> Check
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:130-212]()

## 3. Specialized Multi-Agent Environments

MetaDrive provides several specialized multi-agent environments, each with its own map configuration, rewards, and termination conditions.

### 3.1 Intersection Environment

The `MultiAgentIntersectionEnv` simulates a traffic intersection with multiple agents.

```mermaid
graph TD
    subgraph "MultiAgentIntersectionEnv Components"
        MAIntersectionEnv["MultiAgentIntersectionEnv"]
        MAIntersectionMap["MAIntersectionMap"]
        MAIntersectionPGMapManager["MAIntersectionPGMapManager"]
        MAIntersectionSpawnManager["MAIntersectionSpawnManager"]
        
        MAIntersectionEnv --> MAIntersectionMap
        MAIntersectionEnv --> MAIntersectionPGMapManager
        MAIntersectionEnv --> MAIntersectionSpawnManager
        
        FirstPGBlock["FirstPGBlock"]
        Intersection["InterSection"]
        
        MAIntersectionMap --> FirstPGBlock
        MAIntersectionMap --> Intersection
    end
```

Key features:
- Four-way intersection with configurable lane numbers
- Custom spawn manager that positions vehicles in specific spawn points
- U-turn support for multi-lane intersections

Configuration:
```python
MAIntersectionConfig = dict(
    spawn_roads=[
        Road(FirstPGBlock.NODE_2, FirstPGBlock.NODE_3),
        -Road(InterSection.node(1, 0, 0), InterSection.node(1, 0, 1)),
        -Road(InterSection.node(1, 1, 0), InterSection.node(1, 1, 1)),
        -Road(InterSection.node(1, 2, 0), InterSection.node(1, 2, 1)),
    ],
    num_agents=30,
    map_config=dict(exit_length=60, lane_num=2),
    top_down_camera_initial_x=80,
    top_down_camera_initial_y=0,
    top_down_camera_initial_z=120
)
```

Sources: [metadrive/envs/marl_envs/marl_intersection.py]()

### 3.2 Roundabout Environment

The `MultiAgentRoundaboutEnv` simulates a roundabout with multiple agents entering and exiting.

```mermaid
graph TD
    subgraph "MultiAgentRoundaboutEnv Components"
        MARoundaboutEnv["MultiAgentRoundaboutEnv"]
        MARoundaboutMap["MARoundaboutMap"]
        MARoundaboutPGMapManager["MARoundaboutPGMapManager"]
        RoundaboutSpawnManager["RoundaboutSpawnManager"]
        
        MARoundaboutEnv --> MARoundaboutMap
        MARoundaboutEnv --> MARoundaboutPGMapManager
        MARoundaboutEnv --> RoundaboutSpawnManager
        
        FirstPGBlock["FirstPGBlock"]
        Roundabout["Roundabout"]
        
        MARoundaboutMap --> FirstPGBlock
        MARoundaboutMap --> Roundabout
    end
```

Key features:
- Circular roundabout with configurable parameters
- Multiple entry and exit points
- Custom spawn manager for roundabout-specific spawn logic

Configuration:
```python
MARoundaboutConfig = dict(
    spawn_roads=[
        Road(FirstPGBlock.NODE_2, FirstPGBlock.NODE_3),
        -Road(Roundabout.node(1, 0, 2), Roundabout.node(1, 0, 3)),
        -Road(Roundabout.node(1, 1, 2), Roundabout.node(1, 1, 3)),
        -Road(Roundabout.node(1, 2, 2), Roundabout.node(1, 2, 3)),
    ],
    map_config=dict(exit_length=60, lane_num=2),
    top_down_camera_initial_x=95,
    top_down_camera_initial_y=15,
    top_down_camera_initial_z=120,
    num_agents=40,
)
```

Sources: [metadrive/envs/marl_envs/marl_inout_roundabout.py]()

### 3.3 Tollgate Environment

The `MultiAgentTollgateEnv` simulates a highway tollgate where vehicles need to slow down to pass through.

```mermaid
graph TD
    subgraph "MultiAgentTollgateEnv Components"
        MATollgateEnv["MultiAgentTollgateEnv"]
        MATollGateMap["MATollGateMap"]
        MATollGatePGMapManager["MATollGatePGMapManager"]
        StayTimeManager["StayTimeManager"]
        TollGateObservation["TollGateObservation"]
        
        MATollgateEnv --> MATollGateMap
        MATollgateEnv --> MATollGatePGMapManager
        MATollgateEnv --> StayTimeManager
        MATollgateEnv --> TollGateObservation
        
        FirstPGBlock["FirstPGBlock"]
        TollGate["TollGate"]
        Merge["Merge"]
        Split["Split"]
        
        MATollGateMap --> FirstPGBlock
        MATollGateMap --> TollGate
        MATollGateMap --> Merge
        MATollGateMap --> Split
    end
```

Key features:
- Highway with tollgates requiring vehicles to slow down
- Custom observation system including toll-specific observations
- Stay time manager that tracks how long vehicles stay at tollgates
- Special reward function that penalizes speeding in toll areas

Configuration:
```python
MATollConfig = dict(
    spawn_roads=[Road(FirstPGBlock.NODE_2, FirstPGBlock.NODE_3), -Road(Merge.node(3, 0, 0), Merge.node(3, 0, 1))],
    num_agents=40,
    map_config=dict(exit_length=70, lane_num=3, toll_lane_num=8, toll_length=10),
    top_down_camera_initial_x=125,
    top_down_camera_initial_y=0,
    top_down_camera_initial_z=120,
    cross_yellow_line_done=True,
    speed_reward=0.0,
    overspeed_penalty=0.5,
    vehicle_config=dict(
        min_pass_steps=30,  # We ask the agents to stop at tollgate for at least 6s (30 steps).
        show_lidar=False,
        side_detector=dict(num_lasers=72, distance=20),
        lane_line_detector=dict(num_lasers=4, distance=20),
        lidar=dict(num_lasers=72, distance=20),
    )
)
```

Sources: [metadrive/envs/marl_envs/marl_tollgate.py]()

### 3.4 Bottleneck Environment

The `MultiAgentBottleneckEnv` simulates a road bottleneck where multiple lanes merge into fewer lanes.

```mermaid
graph TD
    subgraph "MultiAgentBottleneckEnv Components"
        MABottleneckEnv["MultiAgentBottleneckEnv"]
        MABottleneckMap["MABottleneckMap"]
        MABottleneckPGMapManager["MABottleneckPGMapManager"]
        
        MABottleneckEnv --> MABottleneckMap
        MABottleneckEnv --> MABottleneckPGMapManager
        
        FirstPGBlock["FirstPGBlock"]
        Merge["Merge"]
        Split["Split"]
        
        MABottleneckMap --> FirstPGBlock
        MABottleneckMap --> Merge
        MABottleneckMap --> Split
    end
```

Key features:
- Road structure where multiple lanes merge into a single lane and then split again
- Custom reward function for navigating the bottleneck
- Special termination conditions for lane violations

Configuration:
```python
MABottleneckConfig = dict(
    spawn_roads=[Road(FirstPGBlock.NODE_2, FirstPGBlock.NODE_3), -Road(Split.node(2, 0, 0), Split.node(2, 0, 1))],
    num_agents=20,
    map_config=dict(exit_length=60, bottle_lane_num=4, neck_lane_num=1, neck_length=20),
    top_down_camera_initial_x=95,
    top_down_camera_initial_y=15,
    top_down_camera_initial_z=120,
    cross_yellow_line_done=True,
    vehicle_config={
        "show_lidar": False,
        "side_detector": dict(num_lasers=4, distance=50),
        "lane_line_detector": dict(num_lasers=4, distance=20)
    }
)
```

Sources: [metadrive/envs/marl_envs/marl_bottleneck.py]()

## 4. Data Flow and API

This section describes the data flow and API for using multi-agent environments.

### 4.1 Environment Interface

Multi-agent environments follow the OpenAI Gym API with modifications for multiple agents:

```mermaid
sequenceDiagram
    participant User
    participant Env as "MultiAgentMetaDrive Environment"
    participant AgentMgr as "Agent Manager"
    participant Agents as "Agents"
    participant Obs as "Observation System"
    
    User->>Env: reset()
    Env->>AgentMgr: reset()
    AgentMgr->>Agents: initialize agents
    Agents->>Obs: get initial observations
    Obs-->>User: {agent_id: observation, ...}
    
    loop Environment Step
        User->>Env: step({agent_id: action, ...})
        Env->>Agents: apply actions
        Agents->>Obs: get observations
        Agents->>Env: calculate rewards, terminations
        Env->>AgentMgr: handle terminated agents
        AgentMgr->>Env: respawn new agents
        Env-->>User: {observations, rewards, terminations, truncations, infos}
    end
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:130-151](), [metadrive/examples/drive_in_multi_agent_env.py]()

### 4.2 Observation and Action Spaces

Each agent in a multi-agent environment has its own observation and action spaces:

- **Observation Space**: Typically includes lidar data, vehicle state, and other sensor information specific to each environment.
- **Action Space**: A continuous space with two dimensions: steering and acceleration.

### 4.3 Using Multi-Agent Environments

Here's an example of how to use a multi-agent environment:

```python
from metadrive import MultiAgentRoundaboutEnv

env = MultiAgentRoundaboutEnv({
    "num_agents": 10,
    "use_render": True,
    "crash_done": False
})

# Reset the environment
obs, _ = env.reset()

# Interaction loop
for i in range(1000):
    # Sample actions for all agents
    actions = {agent_id: env.action_space.sample() for agent_id in env.agents.keys()}
    
    # Step the environment
    obs, rewards, terminations, truncations, infos = env.step(actions)
    
    # Render
    env.render()
    
    # Check if all agents are done
    if terminations["__all__"]:
        env.reset()

env.close()
```

Sources: [metadrive/examples/drive_in_multi_agent_env.py]()

## 5. Available Multi-Agent Environments

MetaDrive provides several ready-to-use multi-agent environments:

| Environment | Class | Description |
|-------------|-------|-------------|
| General Multi-Agent | `MultiAgentMetaDrive` | Base environment for multiple agents in procedurally generated maps |
| Intersection | `MultiAgentIntersectionEnv` | Multiple agents navigating a four-way intersection |
| Roundabout | `MultiAgentRoundaboutEnv` | Multiple agents navigating a roundabout |
| Tollgate | `MultiAgentTollgateEnv` | Multiple agents navigating a highway with tollgates |
| Bottleneck | `MultiAgentBottleneckEnv` | Multiple agents navigating a road bottleneck |

You can run these environments using the provided example:

```python
# Run with: python -m metadrive.examples.drive_in_multi_agent_env --env [environment_name]
# Options: roundabout, intersection, tollgate, bottleneck, parkinglot, pgma
```

Sources: [metadrive/examples/drive_in_multi_agent_env.py:1-16]()

## 6. Customization

Multi-agent environments can be extensively customized through their configuration dictionaries:

### 6.1 Agent Configuration

You can configure specific agents with different parameters:

```python
env = MultiAgentMetaDrive({
    "agent_configs": {
        "agent0": {
            "vehicle_model": "static_default"
        },
        "agent1": {
            "vehicle_model": "l"
        },
        "agent2": {
            "vehicle_model": "xl"
        }
    }
})
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:258-271]()

### 6.2 Observation System

You can customize the observation system for all agents:

```python
env = MultiAgentMetaDrive({
    "vehicle_config": {
        "lidar": {
            "num_lasers": 72,
            "distance": 40,
            "num_others": 8
        },
        "side_detector": {
            "num_lasers": 4,
            "distance": 50
        },
        "lane_line_detector": {
            "num_lasers": 4,
            "distance": 20
        }
    }
})
```

Sources: [metadrive/envs/marl_envs/marl_bottleneck.py:18-24](), [metadrive/envs/marl_envs/marl_tollgate.py:26-35]()

### 6.3 Reward and Termination

You can customize reward parameters and termination conditions:

```python
env = MultiAgentMetaDrive({
    "crash_done": True,
    "out_of_road_done": True,
    "out_of_road_penalty": 10,
    "crash_vehicle_penalty": 10,
    "crash_object_penalty": 10,
    "speed_reward": 0.1,
    "success_reward": 20
})
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:50-56]()

## 7. Visualization and Debugging

MetaDrive provides tools for visualizing and debugging multi-agent environments:

### 7.1 Top-Down Rendering

You can visualize the environment from a top-down perspective:

```python
env = MultiAgentRoundaboutEnv({
    "use_render": False,  # Disable 3D rendering
})

# In the step loop
env.render(mode="top_down", film_size=(800, 800))
```

Sources: [metadrive/examples/drive_in_multi_agent_env.py:69-70]()

### 7.2 Third-Person View

You can track specific agents in third-person view:

```python
env = MultiAgentRoundaboutEnv({
    "use_render": True,  # Enable 3D rendering
})

# Switch to third-person view
env.switch_to_third_person_view()
```

Sources: [metadrive/examples/drive_in_multi_agent_env.py:64]()

### 7.3 Manual Control

You can manually control an agent in the environment:

```python
env = MultiAgentRoundaboutEnv({
    "use_render": True,
    "manual_control": True
})
```

Sources: [metadrive/examples/drive_in_multi_agent_env.py:56]()

## Conclusion

The multi-agent environments in MetaDrive provide a flexible framework for simulating traffic scenarios with multiple interacting agents. They support various specialized scenarios like intersections, roundabouts, tollgates, and bottlenecks, each with its own map configuration, reward structure, and termination conditions. These environments can be extensively customized and are suitable for research in multi-agent reinforcement learning and autonomous driving.

---

# Page: Objects and Physics

# Objects and Physics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/base_class/base_object.py](metadrive/base_class/base_object.py)
- [metadrive/component/traffic_participants/base_traffic_participant.py](metadrive/component/traffic_participants/base_traffic_participant.py)
- [metadrive/component/traffic_participants/cyclist.py](metadrive/component/traffic_participants/cyclist.py)
- [metadrive/component/traffic_participants/pedestrian.py](metadrive/component/traffic_participants/pedestrian.py)
- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/examples/run_scenario_online_env.py](metadrive/examples/run_scenario_online_env.py)
- [metadrive/tests/test_env/test_metadrive_env.py](metadrive/tests/test_env/test_metadrive_env.py)
- [metadrive/tests/test_env/test_scenario_online_env.py](metadrive/tests/test_env/test_scenario_online_env.py)
- [metadrive/tests/test_env/test_waymo_env.py](metadrive/tests/test_env/test_waymo_env.py)
- [metadrive/tests/test_functionality/test_nondeterminism.py](metadrive/tests/test_functionality/test_nondeterminism.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)
- [metadrive/tests/vis_functionality/vis_pedestrian.py](metadrive/tests/vis_functionality/vis_pedestrian.py)

</details>



This document explains the object system in MetaDrive: how physical entities are created, configured, and simulated. It covers the base object architecture, physics integration via Bullet Physics, and specialized object types including vehicles and traffic participants.

For information about how objects are spawned and managed at runtime, see the Manager System [3.4](#3.4). For rendering and visual aspects, see Sensors and Observations [6](#6). For map-related objects like roads and lanes, see Maps and Terrain [7](#7).

---

## Object System Architecture

MetaDrive's object system bridges Panda3D's scene graph (for rendering) with Bullet Physics (for simulation). Every physical entity in the simulation inherits from `BaseObject`, which provides:

1. **Scene graph integration** via `NodePath` (Panda3D's scene graph node)
2. **Physics simulation** via `BulletBodyNode` (Bullet Physics rigid body)
3. **Lifecycle management** (spawn, attach, detach, destroy)
4. **State management** (position, velocity, heading, etc.)

**Class Hierarchy:**
```
BaseObject (base_class/base_object.py)
├── BaseVehicle (component/vehicle/base_vehicle.py)
│   ├── DefaultVehicle
│   ├── XLVehicle
│   └── ...
├── BaseTrafficParticipant (component/traffic_participants/base_traffic_participant.py)
│   ├── Pedestrian
│   ├── Cyclist
│   └── BoundingBox variants
└── Other objects (traffic lights, barriers, etc.)
```

**Object Lifecycle Diagram:**

```mermaid
graph TB
    subgraph "Creation"
        A["engine.spawn_object()"] --> B["BaseObject.__init__()"]
        B --> C["Create NodePath(name)"]
        B --> D["Initialize PhysicsNodeList"]
    end
    
    subgraph "Physics Setup"
        C --> E["_create_vehicle_chassis()"]
        E --> F["BulletBodyNode/BulletVehicle"]
        F --> G["add_body(physics_body)"]
        G --> H["dynamic_nodes.append()"]
    end
    
    subgraph "World Attachment"
        H --> I["attach_to_world(parent_np, physics_world)"]
        I --> J["origin.reparentTo(parent_np)"]
        I --> K["dynamic_nodes.attach_to_physics_world()"]
        I --> L["static_nodes.attach_to_physics_world()"]
    end
    
    subgraph "Simulation"
        L --> M["Object in scene"]
        M --> N["Physics step"]
        M --> O["Rendering"]
    end
    
    subgraph "Cleanup"
        M --> P["detach_from_world()"]
        P --> Q["destroy()"]
        Q --> R["Clear nodes, release memory"]
    end
```

Sources: [metadrive/base_class/base_object.py:103-257](), [metadrive/engine/base_engine.py:126-164]()

---

## BaseObject: Core Entity Class

`BaseObject` ([metadrive/base_class/base_object.py:103-257]()) is the foundation for all physical entities. It manages the dual representation required for simulation:

### Rendering vs Physics Representation

Every object maintains two parallel representations:

| Aspect | Rendering (Panda3D) | Physics (Bullet) |
|--------|---------------------|------------------|
| **Data Structure** | `NodePath` (scene graph node) | `BulletBodyNode` or `BulletVehicle` |
| **Purpose** | Visual appearance, camera culling | Collision detection, dynamics |
| **Coordinate System** | `self.origin` (NodePath) | `self._body` (BulletBodyNode) |
| **Update Method** | Scene graph traversal | `physics_world.doPhysics()` |

**Key Properties:**

```python
# Rendering
self.origin: NodePath          # Scene graph node for this object
self._node_path_list: List     # All NodePaths created by this object

# Physics
self._body: BulletBodyNode     # Physics body (or None if no physics)
self.dynamic_nodes: PhysicsNodeList  # Nodes in dynamic_world (collide)
self.static_nodes: PhysicsNodeList   # Nodes in static_world (sensors)
```

Sources: [metadrive/base_class/base_object.py:127-160]()

### PhysicsNodeList

`PhysicsNodeList` ([metadrive/base_class/base_object.py:63-101]()) manages the lifecycle of physics nodes:

```mermaid
graph LR
    A["PhysicsNodeList"] --> B["dynamic_nodes"]
    A --> C["static_nodes"]
    
    B --> D["attach_to_physics_world(dynamic_world)"]
    B --> E["detach_from_physics_world(dynamic_world)"]
    
    C --> F["attach_to_physics_world(static_world)"]
    C --> G["detach_from_physics_world(static_world)"]
    
    D --> H["Objects collide with each other"]
    F --> I["Sensors (raycasts, sweeps)"]
```

**Dynamic vs Static Worlds:**
- **Dynamic World**: Objects that collide and interact (vehicles, pedestrians, barriers)
- **Static World**: Sensors and query-only objects (lidars, detectors)

The separation enables efficient collision detection without sensors interfering with vehicle dynamics.

Sources: [metadrive/base_class/base_object.py:63-101](), [metadrive/engine/core/physics_world.py]()

### Object Lifecycle Methods

**Spawning:**
```python
# In BaseEngine
obj = self.spawn_object(
    object_class=BaseVehicle,
    random_seed=123,
    name="agent_0",
    position=[10, 20],
    heading=0.5
)
```

The spawn process:
1. Check `_dying_objects` pool for recycled instance ([metadrive/engine/base_engine.py:138-143]())
2. If none available, create new instance: `obj = object_class(**kwargs)`
3. Register in `_spawned_objects` dict
4. Assign unique color for instance segmentation ([metadrive/engine/base_engine.py:155-162]())
5. Call `obj.attach_to_world(worldNP, physics_world)`

**Attachment:**
```python
def attach_to_world(self, parent_node_path, physics_world):
    self.origin.reparentTo(parent_node_path)  # Scene graph
    self.dynamic_nodes.attach_to_physics_world(physics_world.dynamic_world)
    self.static_nodes.attach_to_physics_world(physics_world.static_world)
```

**Detachment (for recycling):**
```python
def detach_from_world(self, physics_world):
    self.origin.detachNode()  # Remove from scene graph
    self.dynamic_nodes.detach_from_physics_world(physics_world.dynamic_world)
    self.static_nodes.detach_from_physics_world(physics_world.static_world)
    # Object still in memory, can be reused
```

**Destruction (permanent):**
```python
def destroy(self):
    self.detach_from_world(engine.physics_world)
    self.origin.removeNode()
    self.dynamic_nodes.destroy_node_list()
    self.static_nodes.destroy_node_list()
    clear_node_list(self._node_path_list)  # Clean all NodePaths
```

Sources: [metadrive/base_class/base_object.py:218-283](), [metadrive/engine/base_engine.py:126-164]()

### Coordinate Systems and Transformations

MetaDrive uses two coordinate conventions:

**MetaDrive Convention (user-facing):**
- X-axis: forward
- Y-axis: left
- Z-axis: up
- Heading: radians, 0 = +X direction

**Panda3D Convention (internal):**
- X-axis: right
- Y-axis: forward  
- Z-axis: up
- Heading (H): degrees, 0 = +Y direction

**Conversion Functions:**
```python
# Position conversion
panda_vector(metadrive_pos, height)  # [x, y] -> LVector3(y, x, height)
metadrive_vector(panda_pos)          # LVector3(y, x, z) -> [x, y]

# Heading conversion  
panda_heading(metadrive_theta)       # radians -> degrees, with axis swap
# Implemented in: metadrive/utils/coordinates_shift.py
```

**Key Methods:**
```python
# Position
obj.set_position([x, y], height=None)  # MetaDrive coords
obj.position -> np.array([x, y])       # MetaDrive coords

# Heading
obj.set_heading_theta(theta_rad, in_rad=True)  # MetaDrive convention
obj.heading_theta -> float                      # Radians
obj.heading -> np.array([cos(θ), sin(θ)])      # Unit vector

# Velocity
obj.set_velocity(direction, value=None, in_local_frame=False)
obj.velocity -> np.array([vx, vy])    # m/s, MetaDrive coords
obj.speed -> float                     # Scalar speed in m/s
```

Sources: [metadrive/base_class/base_object.py:289-399](), [metadrive/utils/coordinates_shift.py]()

---

## Collision Detection and Physics Properties

### Collision Groups

MetaDrive uses Bullet's collision groups ([metadrive/constants.py:128-243]()) to control which objects can collide:

**Collision Group Enumeration:**

```mermaid
graph TB
    subgraph "CollisionGroup Bitmasks"
        V["Vehicle<br/>BitMask32.bit(1)"]
        T["Terrain<br/>BitMask32.bit(2)"]
        B["BrokenLaneLine<br/>BitMask32.bit(3)"]
        O["TrafficObject<br/>BitMask32.bit(4)"]
        L["LaneSurface<br/>BitMask32.bit(5)"]
        S["Sidewalk<br/>BitMask32.bit(6)"]
        C["ContinuousLaneLine<br/>BitMask32.bit(7)"]
        I["InvisibleWall<br/>BitMask32.bit(8)"]
        D["LidarBroadDetector<br/>BitMask32.bit(9)"]
        P["TrafficParticipants<br/>BitMask32.bit(10)"]
        X["Crosswalk<br/>BitMask32.bit(11)"]
    end
```

**Collision Rules Matrix (selected):**
| Group 1 | Group 2 | Collide? | Purpose |
|---------|---------|----------|---------|
| Vehicle | Vehicle | ✅ Yes | Vehicle-vehicle crashes |
| Vehicle | Terrain | ✅ Yes | Out-of-road detection |
| Vehicle | ContinuousLaneLine | ✅ Yes | Line-crossing detection |
| Vehicle | TrafficParticipants | ✅ Yes | Hit pedestrians/cyclists |
| Terrain | Terrain | ❌ No | Terrain self-collision off |
| LidarBroadDetector | Vehicle | ✅ Yes | Lidar sensing |
| BrokenLaneLine | Vehicle | ✅ Yes | Lane detection (allowed) |

**Setting Collision Masks:**
```python
class BaseVehicle(BaseObject):
    COLLISION_MASK = CollisionGroup.Vehicle  # What group this belongs to
    
    def add_body(self, physics_body):
        super().add_body(physics_body)
        self._body.setIntoCollideMask(self.COLLISION_MASK)
```

The collision rules are configured once during engine initialization:
```python
# In PhysicsWorld.__init__:
CollisionGroup.set_collision_rule(dynamic_world)
```

Sources: [metadrive/constants.py:128-243](), [metadrive/engine/core/physics_world.py]()

### Collision Callbacks

When objects collide, a callback is triggered ([metadrive/engine/core/collision_callback.py]()):

```mermaid
graph LR
    A["Physics Step"] --> B["Collision Detected"]
    B --> C["collision_callback()"]
    C --> D["Get node0, node1"]
    D --> E["Update object state"]
    E --> F["obj.crash_vehicle=True"]
    E --> G["obj.crash_sidewalk=True"]
    E --> H["obj.contact_results.add()"]
```

**Example Collision State Update:**
```python
# In BaseVehicleState (BaseVehicle inherits this)
self.crash_vehicle = False
self.crash_human = False  
self.crash_object = False
self.crash_sidewalk = False
self.crash_building = False
self.on_yellow_continuous_line = False
self.on_white_continuous_line = False
# These are set to True in _state_check() after contactTest()
```

The collision callback populates these flags, which are then used in reward/termination functions.

Sources: [metadrive/component/vehicle/base_vehicle.py:35-62](), [metadrive/engine/core/collision_callback.py]()

### Physics Properties

Objects define their physical characteristics through class attributes:

```python
class BaseVehicle(BaseObject):
    MASS = None  # kg (set by subclass)
    COLLISION_MASK = CollisionGroup.Vehicle
    
class Pedestrian(BaseTrafficParticipant):
    MASS = 70  # kg
    RADIUS = 0.35  # meters
    HEIGHT = 1.75  # meters
```

**Common Physics Operations:**
```python
# Mass and gravity
obj._body.setMass(70.0)
obj._body.setGravity(LVector3(0, 0, -9.81))
obj.disable_gravity()  # Set gravity to (0,0,0)

# Friction
obj._body.set_friction(0.9)  # Tire-road friction
obj._body.set_anisotropic_friction(LVector3(0., 0., 0.))  # Directional

# Damping (resistance)
obj._body.setLinearDamping(0.01)
obj._body.setAngularDamping(0.01)

# Static vs dynamic
obj.set_static(True)  # Make immovable (infinite mass)
```

Sources: [metadrive/base_class/base_object.py:112-114](), [metadrive/component/traffic_participants/base_traffic_participant.py:12-63]()

---

## BaseVehicle: Vehicle Physics

`BaseVehicle` ([metadrive/component/vehicle/base_vehicle.py:64-1012]()) extends `BaseObject` with vehicle-specific physics using Bullet's `BulletVehicle` class, which provides realistic wheeled vehicle dynamics.

### Vehicle Architecture

**Vehicle Components Diagram:**

```mermaid
graph TB
    subgraph "BaseVehicle Structure"
        A["BaseVehicle"]
        A --> B["self.system: BulletVehicle"]
        A --> C["self.chassis: BulletBodyNode"]
        A --> D["self.wheels: List[BulletWheel]"]
        A --> E["self.origin: NodePath"]
        
        B --> F["Physics simulation"]
        C --> G["Chassis collision shape<br/>BulletBoxShape"]
        D --> H["4 wheels (FL, FR, RL, RR)"]
        E --> I["Visual model<br/>(car.gltf)"]
    end
    
    subgraph "Control Inputs"
        J["action=[steering, throttle]"]
        J --> K["set_action()"]
        K --> L["setSteeringValue(steering*max_steering)"]
        K --> M["applyEngineForce(throttle*max_force)"]
    end
    
    subgraph "State Outputs"
        F --> N["velocity"]
        F --> O["position"]
        F --> P["heading"]
        F --> Q["wheel states"]
    end
```

Sources: [metadrive/component/vehicle/base_vehicle.py:115-196]()

### Vehicle Initialization

**Chassis Creation:**
```python
def _create_vehicle_chassis(self):
    # Create rigid body node
    chassis = BaseRigidBodyNode(self.name, MetaDriveType.VEHICLE)
    
    # Add box collision shape
    chassis_shape = BulletBoxShape(
        Vec3(self.WIDTH/2, self.LENGTH/2, self.HEIGHT/2)
    )
    chassis.addShape(chassis_shape, TransformState.makePos(Vec3(0, 0, self.HEIGHT/2)))
    
    # Create BulletVehicle wrapper
    vehicle_chassis = BulletVehicle(physics_world.dynamic_world, chassis)
    vehicle_chassis.setCoordinateSystem(ZUp)  # Z is up
    
    return vehicle_chassis
```

**Wheel Creation:**
```python
def _create_wheel(self):
    wheels = []
    # Front left, front right, rear left, rear right
    positions = [
        Vec3(LATERAL_TIRE_TO_CENTER, FRONT_WHEELBASE, axis_height),
        Vec3(-LATERAL_TIRE_TO_CENTER, FRONT_WHEELBASE, axis_height),
        Vec3(LATERAL_TIRE_TO_CENTER, -REAR_WHEELBASE, axis_height),
        Vec3(-LATERAL_TIRE_TO_CENTER, -REAR_WHEELBASE, axis_height)
    ]
    
    for pos, is_front, is_left in zip(positions, ...):
        wheel = self.system.createWheel()
        wheel.setChassisConnectionPointCs(pos)
        wheel.setFrontWheel(is_front)
        wheel.setWheelRadius(TIRE_RADIUS)
        wheel.setSuspensionStiffness(40)
        wheel.setFrictionSlip(wheel_friction)  # Tire grip
        wheels.append(wheel)
    
    return wheels
```

Sources: [metadrive/component/vehicle/base_vehicle.py:614-723]()

### Action Application

Actions are applied through steering and throttle/brake:

```python
def _set_action(self, action):
    if action is None:
        return
    
    steering = action[0]  # [-1, 1]
    throttle_brake = action[1]  # [-1, 1]
    
    # Apply steering to front wheels
    self.system.setSteeringValue(steering * self.max_steering, 0)  # Front left
    self.system.setSteeringValue(steering * self.max_steering, 1)  # Front right
    
    # Apply throttle/brake
    self._apply_throttle_brake(throttle_brake)
```

**Throttle/Brake Logic:**
```python
def _apply_throttle_brake(self, throttle_brake):
    for wheel_index in range(4):
        if throttle_brake >= 0:  # Forward
            self.system.setBrake(2.0, wheel_index)  # Light brake
            if self.speed_km_h > self.max_speed_km_h:
                self.system.applyEngineForce(0.0, wheel_index)  # Speed limit
            else:
                self.system.applyEngineForce(
                    max_engine_force * throttle_brake, wheel_index
                )
        else:  # Braking (or reverse if enabled)
            if self.enable_reverse:
                self.system.applyEngineForce(max_engine_force * throttle_brake, wheel_index)
            else:
                self.system.setBrake(abs(throttle_brake) * max_brake_force, wheel_index)
```

Sources: [metadrive/component/vehicle/base_vehicle.py:472-521]()

### State Checking

Each step, vehicles check their collision state:

```python
def _state_check(self):
    # Check collisions with physics world
    result_1 = self.engine.physics_world.static_world.contactTest(self.chassis.node())
    result_2 = self.engine.physics_world.dynamic_world.contactTest(self.chassis.node())
    
    for contact in result_1.getContacts() + result_2.getContacts():
        node0 = contact.getNode0()
        node1 = contact.getNode1()
        node = node0 if node1.getName() == MetaDriveType.VEHICLE else node1
        name = node.getName()
        
        # Set state flags based on collision type
        if name == MetaDriveType.LINE_SOLID_SINGLE_WHITE:
            self.on_white_continuous_line = True
        elif name == MetaDriveType.VEHICLE:
            self.crash_vehicle = True
        elif name == MetaDriveType.PEDESTRIAN:
            self.crash_human = True
        # ... etc
```

This state information is used by:
- Reward functions (penalty for crashes)
- Termination functions (episode ends on crash)
- Observation (collision flags in state)

Sources: [metadrive/component/vehicle/base_vehicle.py:751-848]()

### Vehicle Step Pipeline

**Before Step:**
```python
def before_step(self, action):
    self._init_step_info()  # Reset collision flags
    action, step_info = self._preprocess_action(action)  # Clip to [-1, 1]
    
    # Save previous state
    self.last_position = self.position
    self.last_velocity = self.velocity
    self.last_speed = self.speed
    
    # Apply action to physics
    self._set_action(action)
    
    return step_info
```

**After Step:**
```python
def after_step(self):
    # Update navigation
    if self.navigation:
        self.navigation.update_localization(self)
    
    # Check collisions
    self._state_check()
    
    # Update lateral distances
    self.update_dist_to_left_right()
    
    # Calculate energy consumption
    step_energy, episode_energy = self._update_energy_consumption()
    
    # Update overtake statistics
    step_info = self._update_overtake_stat()
    
    return step_info
```

Sources: [metadrive/component/vehicle/base_vehicle.py:210-278]()

---

## Traffic Participants

Traffic participants are non-vehicle entities like pedestrians and cyclists. They use simpler physics models than vehicles.

### Pedestrian

`Pedestrian` ([metadrive/component/traffic_participants/pedestrian.py:16-135]()) represents walking humans:

**Physical Properties:**
```python
class Pedestrian(BaseTrafficParticipant):
    MASS = 70  # kg
    TYPE_NAME = MetaDriveType.PEDESTRIAN
    COLLISION_MASK = CollisionGroup.TrafficParticipants
    RADIUS = 0.35  # meters (cylindrical shape)
    HEIGHT = 1.75  # meters
    SPEED_LIST = [0.4, 1.2]  # m/s (standing, walking)
```

**Collision Shape:**
```python
# Cylinder for pedestrian body
n = BaseRigidBodyNode(self.name, self.TYPE_NAME)
self.add_body(n)
self.body.addShape(BulletCylinderShape(self.RADIUS, self.HEIGHT))
```

**Animation System:**
The pedestrian model includes walk animation that changes based on speed:

```python
def set_velocity(self, direction, value=None, in_local_frame=False):
    # Calculate speed
    speed = norm(direction[0], direction[1]) if value is None else value
    
    # Choose animation speed
    speed_model_index = self.get_speed_model(target_speed=speed)
    if speed_model_index != self.current_speed_model:
        # Swap model with different animation
        self._instance.detachNode()
        self._instance = Pedestrian._MODEL[speed_model_index].instanceTo(self.origin)
        self.current_speed_model = speed_model_index
    
    # Apply velocity
    self._body.setLinearVelocity(LVector3(direction[0], direction[1], 0))
    self.standup()  # Prevent tipping over
```

Sources: [metadrive/component/traffic_participants/pedestrian.py:16-135]()

### Cyclist

`Cyclist` ([metadrive/component/traffic_participants/cyclist.py:11-63]()) represents bicyclists:

**Physical Properties:**
```python
class Cyclist(BaseTrafficParticipant):
    MASS = 80  # kg (person + bike)
    TYPE_NAME = MetaDriveType.CYCLIST
    HEIGHT = 1.75
    DEFAULT_LENGTH = 1.75  # meters
    DEFAULT_WIDTH = 0.4   # meters
```

**Collision Shape:**
```python
# Box shape for cyclist
self.body.addShape(BulletBoxShape((self.WIDTH/2, self.LENGTH/2, self.HEIGHT/2)))
```

**Visual Model:**
```python
if self.render:
    if Cyclist.MODEL is None:
        model = self.loader.loadModel(AssetLoader.file_path("models", "bicycle", "scene.gltf"))
        model.setScale(0.15)
        Cyclist.MODEL = model  # Shared across all cyclists
    Cyclist.MODEL.instanceTo(self.origin)
```

Sources: [metadrive/component/traffic_participants/cyclist.py:11-63]()

### BoundingBox Variants

For scenarios where detailed models are not needed or not available, MetaDrive provides bounding box variants:

**PedestrianBoundingBox:**
```python
class PedestrianBoundingBox(BaseTrafficParticipant):
    def __init__(self, position, heading_theta, width, length, height, ...):
        # Configurable dimensions
        self.body.addShape(BulletBoxShape(LVector3(width/2, length/2, height/2)))
        
        # Simple box model
        model = AssetLoader.loader.loadModel("box.bam")
        model.setScale((width, length, height))
        self._instance = model.instanceTo(self.origin)
```

**CyclistBoundingBox:** Similar structure with cyclist semantics.

These are useful when:
- Loading real-world scenarios where exact shapes are known
- Optimizing performance (boxes are cheaper than detailed models)
- Debugging collision shapes

Sources: [metadrive/component/traffic_participants/pedestrian.py:137-291](), [metadrive/component/traffic_participants/cyclist.py:65-219]()

### Traffic Participant Usage

**Spawning Traffic Participants:**
```python
# In scenario replay or programmatic spawning
pedestrian = engine.spawn_object(
    Pedestrian,
    position=[30, 5],
    heading_theta=0,
    random_seed=42
)

# Set velocity
pedestrian.set_velocity(
    direction=[1, 0],  # East direction
    value=1.2,         # m/s (walking speed)
    in_local_frame=True
)
```

**State Tracking:**
```python
def get_state(self):
    state = super().get_state()
    state.update({
        "length": self.LENGTH,
        "width": self.WIDTH, 
        "height": self.HEIGHT,
        "position": self.position,
        "heading": self.heading_theta,
        "velocity": self.velocity,
        # ... etc
    })
    return state
```

Sources: [metadrive/component/traffic_participants/pedestrian.py:124-134](), [metadrive/tests/vis_functionality/vis_pedestrian.py:60-68]()

---

## Object Memory Management

MetaDrive employs object pooling to reduce memory allocation overhead:

**Object Pooling Diagram:**

```mermaid
graph TB
    subgraph "Active Objects"
        A["_spawned_objects<br/>{id: obj}"]
    end
    
    subgraph "Object Pool"
        B["_dying_objects<br/>{class_name: [obj1, obj2, ...]}"]
    end
    
    subgraph "Spawn Request"
        C["spawn_object(class, **kwargs)"]
    end
    
    C --> D{"Pool has<br/>instance?"}
    D -->|Yes| E["Pop from pool"]
    D -->|No| F["Create new instance"]
    
    E --> G["obj.reset(**kwargs)"]
    F --> G
    
    G --> H["Add to _spawned_objects"]
    H --> I["attach_to_world()"]
    
    subgraph "Clear Request"
        J["clear_objects([ids])"]
    end
    
    J --> K{"force_destroy?"}
    K -->|No| L["detach_from_world()"]
    K -->|Yes| M["obj.destroy()"]
    
    L --> N["Add to pool"]
    L --> O["obj.before_reset()"]
    
    N --> B
```

**Configuration:**
```python
# In environment config
config = {
    "num_buffering_objects": 200,  # Max objects per class in pool
    "force_destroy": False,         # False = use pooling
}
```

**Pooling Logic:**
```python
def spawn_object(self, object_class, force_spawn=False, **kwargs):
    # Try to reuse from pool
    if not force_spawn and object_class.__name__ in self._dying_objects:
        pool = self._dying_objects[object_class.__name__]
        if len(pool) > 0:
            obj = pool.pop()
            obj.reset(**kwargs)  # Reconfigure for new use
            return obj
    
    # Create new if pool empty
    obj = object_class(**kwargs)
    return obj

def clear_objects(self, filter, force_destroy=False):
    for obj in objects_to_clear:
        if force_destroy or self.config["force_destroy"]:
            obj.destroy()  # Permanent destruction
        else:
            obj.detach_from_world()
            if hasattr(obj, "before_reset"):
                obj.before_reset()  # Clean episode-specific data
            
            # Add to pool if space available
            if len(self._dying_objects[obj.class_name]) < self.config["num_buffering_objects"]:
                self._dying_objects[obj.class_name].append(obj)
            else:
                obj.destroy()  # Pool full, destroy
```

This pooling significantly reduces garbage collection overhead in long-running simulations.

Sources: [metadrive/engine/base_engine.py:126-164](), [metadrive/engine/base_engine.py:249-300]()

---

## Semantic Labeling

Every object has a semantic label for segmentation cameras:

```python
class BaseObject:
    SEMANTIC_LABEL = Semantics.UNLABELED.label
    
    def __init__(self, ...):
        self.origin.setTag(CameraTagStateKey.Semantic, self.SEMANTIC_LABEL)

# Subclasses override
class BaseVehicle(BaseObject):
    SEMANTIC_LABEL = Semantics.CAR.label

class Pedestrian(BaseTrafficParticipant):
    SEMANTIC_LABEL = Semantics.PEDESTRIAN.label
```

**Semantic Categories ([metadrive/constants.py:374-401]()):**
| Label | Color (RGB) | MetaDriveType |
|-------|-------------|---------------|
| CAR | (0, 0, 142) | VEHICLE |
| PEDESTRIAN | (220, 20, 60) | PEDESTRIAN |
| BIKE | (119, 11, 32) | CYCLIST |
| ROAD | (128, 64, 128) | LANE_SURFACE_* |
| TERRAIN | (152, 251, 152) | GROUND |
| LANE_LINE | (255, 255, 255) | LINE_* |
| CROSSWALK | (55, 176, 189) | CROSSWALK |

These labels are used by `SemanticCamera` (see [6.2](#6.2)) to generate segmentation masks.

Sources: [metadrive/constants.py:374-401](), [metadrive/base_class/base_object.py:114](), [metadrive/base_class/base_object.py:134]()

---

# Page: BaseObject and Physics Integration

# BaseObject and Physics Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/base_class/base_object.py](metadrive/base_class/base_object.py)
- [metadrive/component/traffic_participants/base_traffic_participant.py](metadrive/component/traffic_participants/base_traffic_participant.py)
- [metadrive/component/traffic_participants/cyclist.py](metadrive/component/traffic_participants/cyclist.py)
- [metadrive/component/traffic_participants/pedestrian.py](metadrive/component/traffic_participants/pedestrian.py)
- [metadrive/examples/run_scenario_online_env.py](metadrive/examples/run_scenario_online_env.py)
- [metadrive/tests/test_env/test_metadrive_env.py](metadrive/tests/test_env/test_metadrive_env.py)
- [metadrive/tests/test_env/test_scenario_online_env.py](metadrive/tests/test_env/test_scenario_online_env.py)
- [metadrive/tests/test_env/test_waymo_env.py](metadrive/tests/test_env/test_waymo_env.py)
- [metadrive/tests/test_functionality/test_nondeterminism.py](metadrive/tests/test_functionality/test_nondeterminism.py)
- [metadrive/tests/vis_functionality/vis_pedestrian.py](metadrive/tests/vis_functionality/vis_pedestrian.py)

</details>



## Purpose and Scope

`BaseObject` is the foundational class for all physical entities in MetaDrive that interact with the simulation engine. Any object that requires a presence in the physics simulation or visual rendering must inherit from `BaseObject`. This document covers the integration between Panda3D's scene graph (rendering) and Bullet physics engine (collision and dynamics), the object lifecycle, coordinate system transformations, and state management.

For information about vehicle-specific physics and control, see [BaseVehicle](#5.2). For non-vehicle traffic participants like pedestrians and cyclists, see [Traffic Participants](#5.3).

**Sources:** [metadrive/base_class/base_object.py:103-553]()

---

## Core Architecture: Dual Representation System

`BaseObject` implements a dual representation where each object exists simultaneously in two systems:

1. **Rendering System** (Panda3D): Represented by `NodePath` for visual appearance
2. **Physics System** (Bullet): Represented by `BulletBodyNode` for collision detection and dynamics

```mermaid
graph TB
    BaseObject["BaseObject<br/>(Abstract Base Class)"]
    
    subgraph "Rendering Layer"
        Origin["origin: NodePath<br/>(Scene Graph Root)"]
        VisualMesh["Visual Models<br/>(3D Geometry)"]
    end
    
    subgraph "Physics Layer"
        Body["_body: BulletBodyNode<br/>(Physics Node)"]
        DynamicNodes["dynamic_nodes: PhysicsNodeList<br/>(Interacting Bodies)"]
        StaticNodes["static_nodes: PhysicsNodeList<br/>(Query-Only Bodies)"]
    end
    
    subgraph "Engine Integration"
        DynamicWorld["PhysicsWorld.dynamic_world<br/>(BulletWorld)"]
        StaticWorld["PhysicsWorld.static_world<br/>(BulletWorld)"]
    end
    
    BaseObject --> Origin
    BaseObject --> Body
    Origin --> VisualMesh
    Body --> DynamicNodes
    Body --> StaticNodes
    
    DynamicNodes -.attach_to_physics_world.-> DynamicWorld
    StaticNodes -.attach_to_physics_world.-> StaticWorld
```

**Sources:** [metadrive/base_class/base_object.py:103-156]()

---

## PhysicsNodeList: Managing Physics Nodes

`PhysicsNodeList` is a specialized list that tracks whether physics nodes are attached to the Bullet physics world and provides lifecycle management.

### Class Structure

| Method | Purpose |
|--------|---------|
| `attach_to_physics_world(bullet_world)` | Attach all nodes to a BulletWorld |
| `detach_from_physics_world(bullet_world)` | Remove all nodes from a BulletWorld |
| `destroy_node_list()` | Clean up all nodes and clear the list |
| `attached` (property) | Boolean flag tracking attachment state |

```mermaid
graph LR
    subgraph "PhysicsNodeList State Machine"
        Created["Created<br/>attached=False"]
        Attached["Attached<br/>attached=True"]
        Detached["Detached<br/>attached=False"]
        Destroyed["Destroyed<br/>empty list"]
        
        Created -->|"attach_to_physics_world()"| Attached
        Attached -->|"detach_from_physics_world()"| Detached
        Detached -->|"attach_to_physics_world()"| Attached
        Attached -->|"destroy_node_list()"| Destroyed
        Detached -->|"destroy_node_list()"| Destroyed
    end
```

### Dynamic vs Static Nodes

Objects maintain two separate `PhysicsNodeList` instances:

- **`dynamic_nodes`**: Physics bodies that interact with other objects (collisions, forces)
- **`static_nodes`**: Query-only bodies used for ray tests or sweep tests without interaction

**Sources:** [metadrive/base_class/base_object.py:63-101]()

---

## Object Lifecycle

### Initialization and Body Creation

```mermaid
sequenceDiagram
    participant User
    participant BaseObject
    participant NodePath as "origin: NodePath"
    participant Body as "_body: BulletBodyNode"
    participant PhysicsLists as "dynamic_nodes/static_nodes"
    
    User->>BaseObject: __init__(name, random_seed, config)
    BaseObject->>NodePath: Create NodePath(name)
    BaseObject->>BaseObject: Set semantic tag
    BaseObject->>PhysicsLists: Initialize empty lists
    
    User->>BaseObject: add_body(physics_body)
    BaseObject->>Body: Store reference
    BaseObject->>NodePath: Create new NodePath(body)
    BaseObject->>NodePath: Transfer children to new origin
    BaseObject->>Body: Set collision mask
    BaseObject->>Body: Set mass (if MASS defined)
    BaseObject->>PhysicsLists: Append to dynamic_nodes or static_nodes
```

### The add_body() Method

The `add_body()` method performs a critical transformation where the original `NodePath` is replaced with a new one that wraps the `BulletBodyNode`:

1. Creates a new `NodePath` wrapping the `BulletBodyNode`
2. Transfers heading and position from old origin to new origin
3. Reparents all visual children to the new physics-based origin
4. Updates collision mask and mass properties
5. Adds the body to appropriate physics node list

**Sources:** [metadrive/base_class/base_object.py:176-209]()

---

## Attachment and Detachment

### World Attachment Process

```mermaid
graph TB
    subgraph "attach_to_world(parent_node_path, physics_world)"
        CheckAttached{"is_attached()?"}
        ReparentOrigin["origin.reparentTo(parent_node_path)"]
        AttachDynamic["dynamic_nodes.attach_to_physics_world(dynamic_world)"]
        AttachStatic["static_nodes.attach_to_physics_world(static_world)"]
        Done["Object visible and simulated"]
        
        CheckAttached -->|No| ReparentOrigin
        CheckAttached -->|Yes| Skip["Skip (already attached)"]
        ReparentOrigin --> AttachDynamic
        AttachDynamic --> AttachStatic
        AttachStatic --> Done
    end
```

Objects become active in the simulation when:
- `origin` is reparented to the scene graph (enabling rendering)
- Physics nodes are added to Bullet worlds (enabling collision/dynamics)

### World Detachment Process

```mermaid
graph TB
    subgraph "detach_from_world(physics_world)"
        CheckAttached{"is_attached()?"}
        DetachOrigin["origin.detachNode()"]
        DetachDynamic["dynamic_nodes.detach_from_physics_world()"]
        DetachStatic["static_nodes.detach_from_physics_world()"]
        Done["Object invisible and not simulated<br/>(remains in memory)"]
        
        CheckAttached -->|Yes| DetachOrigin
        CheckAttached -->|No| Skip["Skip (already detached)"]
        DetachOrigin --> DetachDynamic
        DetachDynamic --> DetachStatic
        DetachStatic --> Done
    end
```

**Key distinction**: `detach_from_world()` removes the object from active simulation but keeps it in memory for potential reuse. This is used for object pooling in scenarios with dynamic traffic.

**Sources:** [metadrive/base_class/base_object.py:218-256]()

---

## Complete Destruction

The `destroy()` method performs complete cleanup, releasing all resources:

### Cleanup Sequence

1. Call parent class `destroy()` (from `BaseRunnable`)
2. Detach from physics world if still attached
3. Remove `origin` NodePath from scene graph
4. Destroy physics node lists (breaks cyclic references)
5. Clear internal node path tracking list
6. Clear physics node lists

```mermaid
graph TB
    Destroy["destroy() called"]
    ParentDestroy["super().destroy()"]
    CheckAttached{"is_attached()?"}
    Detach["detach_from_world()"]
    RemoveOrigin["origin.removeNode()"]
    DestroyDynamic["dynamic_nodes.destroy_node_list()"]
    DestroyStatic["static_nodes.destroy_node_list()"]
    ClearLists["Clear _node_path_list"]
    Done["Object fully released"]
    
    Destroy --> ParentDestroy
    ParentDestroy --> CheckAttached
    CheckAttached -->|Yes| Detach
    CheckAttached -->|No| RemoveOrigin
    Detach --> RemoveOrigin
    RemoveOrigin --> DestroyDynamic
    DestroyDynamic --> DestroyStatic
    DestroyStatic --> ClearLists
    ClearLists --> Done
```

### Breaking Cyclic References

The code comments emphasize the importance of explicitly calling `destroy()` on `BaseRigidBodyNode` and `BaseGhostBodyNode` instances to break Python cyclic references. This is critical for memory management, especially in long-running simulations like Waymo scenario replay.

**Sources:** [metadrive/base_class/base_object.py:258-288](), [metadrive/base_class/base_object.py:29-61]()

---

## Coordinate Systems and Transformations

MetaDrive uses a different coordinate convention from Panda3D internally, requiring coordinate transformations at the boundary.

### Coordinate System Differences

| System | X-axis | Y-axis | Z-axis | Heading (0°) |
|--------|--------|--------|--------|--------------|
| **MetaDrive** | Forward | Right | Up | Positive X direction |
| **Panda3D** | Right | Forward | Up | Positive Y direction |

### Transformation Functions

```mermaid
graph LR
    subgraph "Position Transformations"
        MDPos["MetaDrive Position<br/>[x, y, z]"]
        PandaPos["Panda3D Position<br/>LVector3"]
        
        MDPos -->|panda_vector| PandaPos
        PandaPos -->|metadrive_vector| MDPos
    end
    
    subgraph "Heading Transformations"
        MDHeading["MetaDrive Heading<br/>(radians)"]
        PandaHeading["Panda3D Heading<br/>(degrees)"]
        
        MDHeading -->|panda_heading| PandaHeading
        PandaHeading -->|"origin.getH() / 180 * pi"| MDHeading
    end
```

### Local-to-World and World-to-Local

Two key methods enable coordinate frame transformations:

**`convert_to_local_coordinates(vector, origin)`**
- Converts world coordinates to object's local frame
- Used for perception: representing other objects relative to ego vehicle
- Example: `vector - origin` in world frame → rotated to object's heading

**`convert_to_world_coordinates(vector, origin)`**
- Converts object's local coordinates to world frame
- Used for control: applying local velocity/force in world space
- Example: local direction → rotated by object's heading → offset by origin

**Sources:** [metadrive/base_class/base_object.py:372-390](), [metadrive/base_class/base_object.py:492-524](), [metadrive/utils/coordinates_shift.py]()

---

## State Management: Position, Velocity, and Heading

### Position Management

| Method | Description |
|--------|-------------|
| `set_position(position, height=None)` | Set 2D/3D position in MetaDrive coordinates |
| `position` (property) | Get current position as 2D array [x, y] |
| `get_z()` | Get Z-coordinate (height) |
| `height` (property) | Alias for Z-coordinate |

### Velocity Management

```mermaid
graph TB
    SetVelocity["set_velocity(direction, value, in_local_frame)"]
    
    CheckLocalFrame{"in_local_frame?"}
    ConvertToWorld["convert_to_world_coordinates()"]
    UseWorldFrame["Use direction as-is"]
    
    NormalizeDirection["Normalize direction<br/>Apply value (speed)"]
    SetLinearVelocity["_body.setLinearVelocity()"]
    PreserveZ["Preserve Z-velocity"]
    
    SetVelocity --> CheckLocalFrame
    CheckLocalFrame -->|True| ConvertToWorld
    CheckLocalFrame -->|False| UseWorldFrame
    ConvertToWorld --> NormalizeDirection
    UseWorldFrame --> NormalizeDirection
    NormalizeDirection --> PreserveZ
    PreserveZ --> SetLinearVelocity
```

Available velocity methods:

- `set_velocity(direction, value, in_local_frame)`: Set velocity with explicit direction and magnitude
- `set_velocity_km_h(...)`: Same but with km/h units
- `velocity` (property): Get velocity in m/s
- `velocity_km_h` (property): Get velocity in km/h  
- `speed` (property): Get scalar speed in m/s
- `speed_km_h` (property): Get scalar speed in km/h

### Heading and Orientation

| Property/Method | Description | Units |
|----------------|-------------|-------|
| `set_heading_theta(heading_theta, in_rad=True)` | Set heading angle | Radians or degrees |
| `heading_theta` (property) | Get heading angle | Radians |
| `heading` (property) | Get heading as unit vector [cos(θ), sin(θ)] | Normalized |
| `roll` (property) | Get roll angle (vehicle tilting sideways) | Radians |
| `pitch` (property) | Get pitch angle (vehicle tilting forward/back) | Radians |
| `set_roll(roll)` | Set roll angle | Radians |
| `set_pitch(pitch)` | Set pitch angle | Radians |

**Note**: Due to MetaDrive's coordinate conventions, Panda3D's pitch maps to roll and Panda3D's roll maps to pitch.

**Sources:** [metadrive/base_class/base_object.py:289-423]()

---

## State Serialization

`BaseObject` provides state serialization for checkpointing, recording, and replay:

### get_state() Structure

```python
{
    ObjectState.POSITION: [x, y, z],
    ObjectState.HEADING_THETA: float,  # radians
    ObjectState.ROLL: float,           # radians
    ObjectState.PITCH: float,          # radians
    ObjectState.VELOCITY: [vx, vy],    # m/s
    ObjectState.TYPE: type(self)       # Python class
}
```

### set_state() Application

Restores object to a previously saved state by calling:
1. `set_position()`
2. `set_heading_theta()`
3. `set_pitch()`
4. `set_roll()`
5. `set_velocity()`

**Sources:** [metadrive/base_class/base_object.py:436-453]()

---

## Physics Properties and Configuration

### Mass and Collision Masks

Objects define physics properties via class attributes:

```python
class MyObject(BaseObject):
    MASS = 1000.0  # kg - set automatically when body added
    COLLISION_MASK = CollisionGroup.Vehicle  # Bullet collision group
    SEMANTIC_LABEL = Semantics.CAR.label  # For semantic cameras
```

### Physics Control Methods

| Method | Purpose |
|--------|---------|
| `disable_gravity()` | Set gravity to zero for this object |
| `set_static(flag)` | Toggle between static and dynamic body |
| `set_angular_velocity(angular_velocity, in_rad=True)` | Set rotation speed around Z-axis |

**Sources:** [metadrive/base_class/base_object.py:112-114](), [metadrive/base_class/base_object.py:165-167](), [metadrive/base_class/base_object.py:425-481]()

---

## Semantic Labeling for Cameras

Objects are tagged with semantic labels for instance and semantic segmentation cameras:

```mermaid
graph TB
    BaseObject["BaseObject Instance"]
    SemanticTag["origin.setTag(CameraTagStateKey.Semantic, label)"]
    Camera["SemanticCamera"]
    ColorPalette["Color Palette Lookup"]
    RenderedImage["Rendered Segmentation Image"]
    
    BaseObject -->|SEMANTIC_LABEL| SemanticTag
    SemanticTag --> Camera
    Camera --> ColorPalette
    ColorPalette --> RenderedImage
```

Each object class defines:
- `SEMANTIC_LABEL`: String label from `Semantics` enum
- Applied to `origin` NodePath via Panda3D tag system
- Retrieved by `SemanticCamera` for colored rendering

**Sources:** [metadrive/base_class/base_object.py:114](), [metadrive/base_class/base_object.py:133-135]()

---

## Visualization and Debugging

### Top-Down Rendering

Objects implement properties for 2D top-down visualization:

- `top_down_color`: RGB tuple (0-255) for rendering
- `top_down_width`: Width in meters for 2D rendering
- `top_down_length`: Length in meters for 2D rendering

### Coordinate Visualization

When `show_coordinates=True` in config, objects can display their local coordinate axes:

```mermaid
graph LR
    ShowCoordinates["show_coordinates()"]
    DrawX["Draw X-axis (Red)"]
    DrawY["Draw Y-axis (Green)"]
    DrawZ["Draw Z-axis (Blue)"]
    ReparentToOrigin["Attach to object origin"]
    
    ShowCoordinates --> DrawX
    ShowCoordinates --> DrawY
    ShowCoordinates --> DrawZ
    DrawX --> ReparentToOrigin
    DrawY --> ReparentToOrigin
    DrawZ --> ReparentToOrigin
```

**Sources:** [metadrive/base_class/base_object.py:456-473](), [metadrive/component/traffic_participants/base_traffic_participant.py:69-84]()

---

## Bounding Box Calculation

Objects can compute their 2D bounding box in world coordinates:

```python
bounding_box = object.bounding_box  # Returns 4 points in clockwise order
# Points: top-left, top-right, bottom-right, bottom-left
```

The implementation:
1. Defines 4 corners in local coordinates using `LENGTH` and `WIDTH`
2. Transforms each corner to world coordinates using `convert_to_world_coordinates()`
3. Returns as list of [x, y] points

**Sources:** [metadrive/base_class/base_object.py:534-543]()

---

## Subclassing BaseObject: Implementation Pattern

### Required Steps

1. **Define class attributes**:
   ```python
   MASS = <float>  # Mass in kg
   COLLISION_MASK = <CollisionGroup>
   SEMANTIC_LABEL = <Semantics>.label
   ```

2. **Initialize in __init__**:
   ```python
   super().__init__(name, random_seed, config)
   ```

3. **Create physics body**:
   ```python
   n = BaseRigidBodyNode(self.name, type_name)
   self.add_body(n)
   body.addShape(<BulletShape>)  # Cylinder, Box, etc.
   ```

4. **Load visual model** (if rendering enabled):
   ```python
   if self.render:
       model = self.loader.loadModel(path)
       model.instanceTo(self.origin)
   ```

### Example: Pedestrian Implementation

```mermaid
graph TB
    Pedestrian["Pedestrian Class"]
    BaseTrafficParticipant["BaseTrafficParticipant"]
    BaseObject["BaseObject"]
    
    Init["__init__(position, heading_theta, ...)"]
    CreateBody["Create BaseRigidBodyNode"]
    AddShape["Add BulletCylinderShape"]
    LoadModel["Load GLTF model and animate"]
    SetVelocity["Override set_velocity() for animation"]
    
    Pedestrian -.extends.-> BaseTrafficParticipant
    BaseTrafficParticipant -.extends.-> BaseObject
    
    Pedestrian --> Init
    Init --> CreateBody
    CreateBody --> AddShape
    AddShape --> LoadModel
    Pedestrian --> SetVelocity
```

Key specializations in `Pedestrian`:
- Uses `BulletCylinderShape` for collision (radius + height)
- Loads animated GLTF model with walk/stand animations
- Overrides `set_velocity()` to control animation playback rate
- Maintains `standup()` to prevent tilting

**Sources:** [metadrive/component/traffic_participants/pedestrian.py:16-135](), [metadrive/component/traffic_participants/cyclist.py:11-63]()

---

## Memory Management Considerations

### Cyclic Reference Prevention

The code includes extensive comments about memory management, particularly for scenario-based environments that load/unload many objects:

1. **Explicit `destroy()` calls**: Breaking cyclic references in `BaseRigidBodyNode` and `BaseGhostBodyNode`
2. **Node path cleanup**: `clear_node_list()` recursively removes and detaches all NodePath children
3. **Python tag clearing**: Removing Python tags from Panda3D nodes to break references

### Object Pooling Pattern

Instead of destroying and recreating objects:
1. `detach_from_world()` - Remove from active simulation
2. Store in manager's object pool
3. `attach_to_world()` - Reactivate when needed
4. Only `destroy()` when truly no longer needed

**Sources:** [metadrive/base_class/base_object.py:29-61](), [metadrive/base_class/base_object.py:258-288]()

---

## Integration with Engine

### Engine Reference

Objects access the engine singleton via `self.engine`:
- `self.engine.physics_world`: Access to Bullet physics worlds
- `self.engine.origin`: World root NodePath for coordinate transforms
- `self.engine.global_config`: Access to global configuration

### Asset Loading

Objects use `AssetLoader` for model loading:
```python
if self.render:
    self.loader = AssetLoader.get_loader()
    model = self.loader.loadModel(AssetLoader.file_path(...))
```

**Sources:** [metadrive/base_class/base_object.py:142-149](), [metadrive/base_class/base_object.py:218-236]()

---

# Page: BaseVehicle

# BaseVehicle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/vehicle/base_vehicle.py](metadrive/component/vehicle/base_vehicle.py)
- [metadrive/constants.py](metadrive/constants.py)
- [metadrive/engine/base_engine.py](metadrive/engine/base_engine.py)
- [metadrive/engine/core/engine_core.py](metadrive/engine/core/engine_core.py)
- [metadrive/envs/base_env.py](metadrive/envs/base_env.py)
- [metadrive/tests/vis_env/vis_metadrive_env.py](metadrive/tests/vis_env/vis_metadrive_env.py)

</details>



**BaseVehicle** is the core class representing controllable vehicle entities in MetaDrive. It extends [BaseObject](#5.1) with vehicle-specific physics simulation, control mechanisms, state tracking, and optional navigation capabilities. BaseVehicle provides the foundation for all drivable vehicles in the simulator, including both ego agents and traffic vehicles.

For information about pedestrians and cyclists, see [Traffic Participants](#5.3). For the underlying object system and physics integration, see [BaseObject and Physics Integration](#5.1).

---

## Class Architecture and Inheritance

```mermaid
graph TB
    BaseObject["BaseObject<br/>(NodePath + Physics Body)"]
    BaseVehicleState["BaseVehicleState<br/>(State Tracking)"]
    BaseVehicle["BaseVehicle<br/>(Vehicle Physics + Control)"]
    
    BaseObject --> BaseVehicle
    BaseVehicleState --> BaseVehicle
    
    VehicleSubclasses["DefaultVehicle<br/>XLVehicle<br/>StaticVehicle<br/>..."]
    
    BaseVehicle --> VehicleSubclasses
    
    subgraph "State Information"
        StateInfo["crash_vehicle<br/>crash_human<br/>crash_object<br/>on_yellow_continuous_line<br/>red_light<br/>..."]
    end
    
    subgraph "Physics Components"
        BulletVehicle["BulletVehicle<br/>(Panda3D Physics)"]
        Chassis["BulletBoxShape<br/>(Chassis Body)"]
        Wheels["4x Wheels<br/>(Suspension + Friction)"]
    end
    
    subgraph "Control System"
        Actions["Actions<br/>[steering, throttle_brake]"]
        Forces["Engine Force<br/>Brake Force<br/>Steering Value"]
    end
    
    BaseVehicleState --> StateInfo
    BaseVehicle --> BulletVehicle
    BulletVehicle --> Chassis
    BulletVehicle --> Wheels
    BaseVehicle --> Actions
    Actions --> Forces
    Forces --> BulletVehicle
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:64-196]()

BaseVehicle implements multiple inheritance:
- **BaseObject**: Provides NodePath rendering and basic physics body integration
- **BaseVehicleState**: Manages collision and traffic state flags

The class defines vehicle-specific constants at the class level (e.g., `MAX_LENGTH`, `MAX_WIDTH`, `TIRE_RADIUS`) that subclasses override to define different vehicle types.

---

## Physics Model and Vehicle Structure

```mermaid
graph TB
    subgraph "Vehicle Coordinate System"
        Chassis["Chassis<br/>BulletBoxShape<br/>LENGTH x WIDTH x HEIGHT"]
        
        FrontLeft["Wheel 0<br/>Front Left<br/>Steerable"]
        FrontRight["Wheel 1<br/>Front Right<br/>Steerable"]
        RearLeft["Wheel 2<br/>Rear Left<br/>Driven"]
        RearRight["Wheel 3<br/>Rear Right<br/>Driven"]
        
        Chassis --> FrontLeft
        Chassis --> FrontRight
        Chassis --> RearLeft
        Chassis --> RearRight
    end
    
    subgraph "Wheel Parameters"
        Suspension["SUSPENSION_LENGTH: 15<br/>SUSPENSION_STIFFNESS: 40"]
        Friction["wheel_friction config<br/>TIRE_RADIUS"]
        Connection["FRONT_WHEELBASE<br/>REAR_WHEELBASE<br/>LATERAL_TIRE_TO_CENTER"]
    end
    
    subgraph "Physics Integration"
        BVehicle["BulletVehicle<br/>(Physics System)"]
        PhysicsWorld["PhysicsWorld<br/>(Bullet Dynamic World)"]
    end
    
    FrontLeft --> Suspension
    FrontLeft --> Friction
    FrontLeft --> Connection
    BVehicle --> PhysicsWorld
    Chassis --> BVehicle
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:614-636](), [metadrive/component/vehicle/base_vehicle.py:683-723]()

### Chassis Creation

The vehicle chassis is created in `_create_vehicle_chassis()`:
- Creates a `BulletBoxShape` with dimensions `(WIDTH/2, LENGTH/2, HEIGHT/2)`
- Wraps the shape in a `BaseRigidBodyNode` with type `MetaDriveType.VEHICLE`
- Adds the shape to a `BulletVehicle` instance connected to the physics world
- Sets collision mask to `CollisionGroup.Vehicle`
- Enables collision notifications for state tracking

[metadrive/component/vehicle/base_vehicle.py:614-636]()

### Wheel System

Wheels are created in `_create_wheel()` and `_add_wheel()`:
- **Wheel positions**: Defined by `FRONT_WHEELBASE`, `REAR_WHEELBASE`, and `LATERAL_TIRE_TO_CENTER`
- **Index convention**: 0=FrontLeft, 1=FrontRight, 2=RearLeft, 3=RearRight (see docstring [metadrive/component/vehicle/base_vehicle.py:65-74]())
- **Suspension**: Each wheel has suspension with configurable stiffness and damping
- **Steering**: Front wheels (0, 1) are steerable
- **Drive**: All wheels receive engine/brake forces

[metadrive/component/vehicle/base_vehicle.py:683-723]()

---

## State Management and Tracking

BaseVehicleState maintains collision and traffic state flags that are reset each frame:

| State Variable | Type | Purpose |
|---------------|------|---------|
| `crash_vehicle` | bool | Collision with another vehicle |
| `crash_human` | bool | Collision with pedestrian |
| `crash_object` | bool | Collision with traffic object |
| `crash_sidewalk` | bool | Contact with sidewalk |
| `crash_building` | bool | Collision with building/terrain |
| `red_light`, `yellow_light` | bool | Traffic light states |
| `on_yellow_continuous_line` | bool | On solid yellow line |
| `on_white_continuous_line` | bool | On solid white line |
| `on_broken_line` | bool | On dashed line |
| `on_crosswalk` | bool | On crosswalk area |
| `contact_results` | set | Set of contact object types |

**Sources:** [metadrive/component/vehicle/base_vehicle.py:35-62]()

These flags are initialized in `init_state_info()` and updated in `_state_check()` each frame by querying collision contacts from the physics world.

---

## Control System and Action Application

```mermaid
graph TB
    EnvStep["env.step(action)"]
    BeforeStep["vehicle.before_step(action)"]
    PreprocessAction["_preprocess_action()<br/>Clip to [-1, 1]"]
    SetAction["_set_action(action)"]
    
    subgraph "Control Application"
        Steering["steering = action[0]<br/>setSteeringValue()<br/>(wheels 0, 1)"]
        ThrottleBrake["throttle_brake = action[1]<br/>_apply_throttle_brake()"]
    end
    
    subgraph "Throttle/Brake Logic"
        CheckSign{"throttle_brake >= 0?"}
        Accelerate["applyEngineForce()<br/>(all wheels)"]
        BrakeOrReverse{"enable_reverse?"}
        Reverse["applyEngineForce()<br/>(negative force)"]
        Brake["setBrake()<br/>(all wheels)"]
    end
    
    PhysicsStep["Physics World Step"]
    AfterStep["vehicle.after_step()"]
    
    EnvStep --> BeforeStep
    BeforeStep --> PreprocessAction
    PreprocessAction --> SetAction
    SetAction --> Steering
    SetAction --> ThrottleBrake
    ThrottleBrake --> CheckSign
    CheckSign -->|"Yes"| Accelerate
    CheckSign -->|"No"| BrakeOrReverse
    BrakeOrReverse -->|"Yes"| Reverse
    BrakeOrReverse -->|"No"| Brake
    
    Steering --> PhysicsStep
    Accelerate --> PhysicsStep
    Reverse --> PhysicsStep
    Brake --> PhysicsStep
    PhysicsStep --> AfterStep
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:210-232](), [metadrive/component/vehicle/base_vehicle.py:472-521]()

### Action Format

Actions are 2D vectors: `[steering, throttle_brake]`
- **steering**: Range [-1, 1], controls wheel angle (multiplied by `max_steering`)
- **throttle_brake**: Range [-1, 1]
  - Positive values: acceleration
  - Negative values: braking (or reverse if `enable_reverse=True`)

### Control Application Details

The `_set_action()` method [metadrive/component/vehicle/base_vehicle.py:472-481]():
1. Stores the action in `self.steering` and `self.throttle_brake`
2. Applies steering to front wheels (indices 0 and 1) via `setSteeringValue()`
3. Calls `_apply_throttle_brake()` to apply forces

The `_apply_throttle_brake()` method [metadrive/component/vehicle/base_vehicle.py:493-521]():
- For acceleration (`throttle_brake >= 0`):
  - Applies `max_engine_force * throttle_brake` to all wheels
  - Enforces speed limit via `max_speed_km_h`
- For braking/reverse (`throttle_brake < 0`):
  - If `enable_reverse=True`: applies negative engine force
  - Otherwise: applies brake force proportional to `|throttle_brake|`

---

## Vehicle Lifecycle and Reset

```mermaid
graph TB
    Init["__init__(vehicle_config,<br/>name, position, heading)"]
    
    subgraph "Initialization"
        CreateChassis["_create_vehicle_chassis()"]
        CreateWheels["_create_wheel()"]
        AddVisualization["_add_visualization()"]
        AddNavigation["add_navigation()"]
    end
    
    Reset["reset(position,<br/>heading, vehicle_config)"]
    
    subgraph "Reset Operations"
        UpdateConfig["Update config<br/>Sample parameters"]
        DetermineSpawn["Determine spawn position:<br/>1. Explicit position<br/>2. spawn_lane_index<br/>3. spawn_position_heading"]
        SetPhysics["Set position, heading<br/>Clear forces/velocities<br/>Reset suspension"]
        ResetNav["reset_navigation()"]
        ResetState["_init_step_info()"]
        SetVelocity["set_velocity()<br/>(if spawn_velocity)"]
    end
    
    Init --> CreateChassis
    CreateChassis --> CreateWheels
    CreateWheels --> AddVisualization
    AddVisualization --> AddNavigation
    AddNavigation --> Reset
    
    Reset --> UpdateConfig
    UpdateConfig --> DetermineSpawn
    DetermineSpawn --> SetPhysics
    SetPhysics --> ResetNav
    ResetNav --> ResetState
    ResetState --> SetVelocity
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:115-196](), [metadrive/component/vehicle/base_vehicle.py:298-406]()

### Initialization

The constructor [metadrive/component/vehicle/base_vehicle.py:115-196]():
1. Inherits from BaseObject and BaseVehicleState
2. Creates vehicle chassis and wheel physics bodies
3. Adds visual model if rendering enabled
4. Initializes state tracking variables
5. Optionally calls `reset()` if `_calling_reset=True`

### Reset Behavior

The `reset()` method [metadrive/component/vehicle/base_vehicle.py:298-406]() handles three spawn methods (priority order):
1. **Explicit position parameter**: If `position` argument provided
2. **Lane-based spawning**: Using `spawn_lane_index`, `spawn_longitude`, `spawn_lateral` config
3. **Position-heading tuple**: From `spawn_position_heading` config

After positioning:
- Clears all physics forces and velocities
- Resets suspension system
- Initializes state flags
- Updates navigation module
- Optionally sets initial velocity

---

## Vehicle Configuration

BaseVehicle uses a hierarchical configuration system. Key configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `vehicle_model` | str | "default" | Vehicle size: "s", "m", "l", "xl", "default" |
| `enable_reverse` | bool | False | Allow backward driving with negative throttle |
| `max_steering` | float | 60 | Maximum steering angle (degrees) |
| `max_engine_force` | float | - | Maximum engine force applied to wheels |
| `max_brake_force` | float | - | Maximum brake force |
| `wheel_friction` | float | - | Tire-road friction coefficient |
| `no_wheel_friction` | bool | False | Disable friction (for replay) |
| `spawn_lane_index` | tuple | None | Lane ID for spawning |
| `spawn_longitude` | float | 5.0 | Longitudinal position on spawn lane |
| `spawn_lateral` | float | 0.0 | Lateral offset on spawn lane |
| `spawn_position_heading` | tuple | None | Explicit (position, heading) |
| `spawn_velocity` | array | None | Initial velocity vector |
| `spawn_velocity_car_frame` | bool | False | Whether velocity is in car frame |
| `navigation_module` | class | None | Navigation class to use |
| `show_navi_mark` | bool | True | Show navigation markers |
| `show_dest_mark` | bool | False | Show destination marker |
| `use_special_color` | bool | False | Use green color in top-down |
| `random_color` | bool | False | Randomize vehicle color |

**Sources:** [metadrive/envs/base_env.py:110-179]()

Vehicle-specific physics properties (defined as class attributes):
- `LENGTH`, `WIDTH`, `HEIGHT`: Vehicle dimensions (must be implemented by subclasses)
- `MASS`: Vehicle mass (optional, can be set via config)
- `TIRE_RADIUS`, `FRONT_WHEELBASE`, `REAR_WHEELBASE`: Wheel geometry
- `SUSPENSION_LENGTH`, `SUSPENSION_STIFFNESS`: Suspension parameters

[metadrive/component/vehicle/base_vehicle.py:76-106]()

---

## State Checking and Collision Detection

```mermaid
graph TB
    AfterStep["after_step()"]
    StateCheck["_state_check()"]
    
    subgraph "Collision Queries"
        StaticTest["physics_world.static_world<br/>.contactTest()"]
        DynamicTest["physics_world.dynamic_world<br/>.contactTest()"]
    end
    
    subgraph "Contact Processing"
        IterateContacts["For each contact:"]
        GetNode["Get contact node"]
        CheckType{"node.getName()"}
        
        TypeVehicle["VEHICLE<br/>→ crash_vehicle"]
        TypePedestrian["PEDESTRIAN<br/>→ crash_human"]
        TypeObject["TRAFFIC_OBJECT<br/>→ crash_object"]
        TypeSidewalk["BOUNDARY_SIDEWALK<br/>→ crash_sidewalk"]
        TypeBuilding["BUILDING<br/>→ crash_building"]
        TypeYellowLine["LINE_SOLID_SINGLE_YELLOW<br/>→ on_yellow_continuous_line"]
        TypeWhiteLine["LINE_SOLID_SINGLE_WHITE<br/>→ on_white_continuous_line"]
        TypeCrosswalk["CROSSWALK<br/>→ on_crosswalk"]
        TypeRedLight["LIGHT_RED<br/>→ red_light"]
    end
    
    UpdateInfo["Add contact to<br/>contact_results set"]
    
    AfterStep --> StateCheck
    StateCheck --> StaticTest
    StateCheck --> DynamicTest
    StaticTest --> IterateContacts
    DynamicTest --> IterateContacts
    IterateContacts --> GetNode
    GetNode --> CheckType
    
    CheckType --> TypeVehicle
    CheckType --> TypePedestrian
    CheckType --> TypeObject
    CheckType --> TypeSidewalk
    CheckType --> TypeBuilding
    CheckType --> TypeYellowLine
    CheckType --> TypeWhiteLine
    CheckType --> TypeCrosswalk
    CheckType --> TypeRedLight
    
    TypeVehicle --> UpdateInfo
    TypePedestrian --> UpdateInfo
    TypeObject --> UpdateInfo
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:751-823]()

The `_state_check()` method [metadrive/component/vehicle/base_vehicle.py:751-823]():
1. Queries both static and dynamic physics worlds for contacts with the chassis
2. Iterates through all contact manifolds
3. Identifies the contacted object's MetaDriveType
4. Sets corresponding state flags (e.g., `crash_vehicle`, `red_light`)
5. Stores object type names in `contact_results` set

This information is used by:
- Reward functions to detect crashes
- Done functions to determine episode termination
- Observation systems to provide collision state to policies

---

## Step Pipeline Integration

```mermaid
sequenceDiagram
    participant Env as BaseEnv
    participant Vehicle as BaseVehicle
    participant Physics as BulletVehicle
    participant PWorld as PhysicsWorld
    
    Env->>Vehicle: before_step(action)
    Vehicle->>Vehicle: _init_step_info()<br/>(clear state flags)
    Vehicle->>Vehicle: _preprocess_action(action)
    Vehicle->>Vehicle: _set_action(action)
    Vehicle->>Physics: setSteeringValue()
    Vehicle->>Physics: applyEngineForce()
    Vehicle->>Physics: setBrake()
    Vehicle-->>Env: return step_info
    
    Env->>PWorld: step(decision_repeat)
    loop decision_repeat times
        PWorld->>PWorld: doPhysics(dt)
    end
    
    Env->>Vehicle: after_step()
    Vehicle->>Vehicle: navigation.update_localization()
    Vehicle->>Vehicle: _state_check()
    Vehicle->>Vehicle: update_dist_to_left_right()
    Vehicle->>Vehicle: _update_energy_consumption()
    Vehicle->>Vehicle: _update_overtake_stat()
    Vehicle-->>Env: return step_info
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:210-232](), [metadrive/component/vehicle/base_vehicle.py:233-279](), [metadrive/envs/base_env.py:435-473]()

### before_step() Method

Called before physics simulation [metadrive/component/vehicle/base_vehicle.py:210-232]():
- Resets state flags via `_init_step_info()`
- Saves previous state (position, velocity, heading)
- Preprocesses and validates action
- Applies control to physics system
- Returns step info dict containing raw action

### after_step() Method  

Called after physics simulation [metadrive/component/vehicle/base_vehicle.py:233-279]():
- Updates navigation localization
- Performs collision state checking
- Updates lane distance information
- Calculates energy consumption
- Updates overtake statistics
- Returns comprehensive step info dict with velocity, steering, acceleration, policy name, etc.

---

## Navigation Integration

BaseVehicle can optionally use a navigation module for pathfinding and localization:

```mermaid
graph TB
    Vehicle["BaseVehicle"]
    NavModule["navigation:<br/>NodeNetworkNavigation"]
    
    subgraph "Navigation Data"
        CurrentLane["current_ref_lanes:<br/>List[AbstractLane]"]
        Destination["destination:<br/>LaneIndex"]
        Path["path: Route"]
    end
    
    subgraph "Navigation Methods"
        AddNav["add_navigation()"]
        ResetNav["reset_navigation()"]
        UpdateLoc["update_localization()"]
    end
    
    subgraph "Vehicle Methods Using Navigation"
        DistToLeftRight["update_dist_to_left_right():<br/>Get lane boundaries"]
        OutOfRoute["_out_of_route():<br/>Check if vehicle left road"]
        HeadingDiff["heading_diff(lane):<br/>Alignment with lane"]
    end
    
    Vehicle --> NavModule
    NavModule --> CurrentLane
    NavModule --> Destination
    NavModule --> Path
    
    Vehicle --> AddNav
    Vehicle --> ResetNav
    NavModule --> UpdateLoc
    
    NavModule --> DistToLeftRight
    NavModule --> OutOfRoute
    NavModule --> HeadingDiff
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:724-750](), [metadrive/component/vehicle/base_vehicle.py:524-537]()

### Navigation Lifecycle

The navigation module is added and configured via:
- `add_navigation()` [metadrive/component/vehicle/base_vehicle.py:724-737](): Creates navigation instance if config specifies `navigation_module`
- `reset_navigation()` [metadrive/component/vehicle/base_vehicle.py:738-750](): Updates navigation with spawn and destination info
- Called in `after_step()`: `navigation.update_localization(self)` updates current lane references

### Navigation Queries

Navigation enables several vehicle methods:
- `update_dist_to_left_right()`: Calculates lateral distance to lane boundaries [metadrive/component/vehicle/base_vehicle.py:524-537]()
- `_out_of_route()`: Returns True if vehicle is outside valid road area [metadrive/component/vehicle/base_vehicle.py:280-283]()
- `heading_diff(target_lane)`: Computes alignment with a lane [metadrive/component/vehicle/base_vehicle.py:565-590]()
- `lane_distance_to(vehicle, lane)`: Longitudinal distance to another vehicle along a lane [metadrive/component/vehicle/base_vehicle.py:591-599]()

---

## Key Properties and State Accessors

BaseVehicle inherits several properties from BaseObject and adds vehicle-specific ones:

| Property | Type | Description | Source |
|----------|------|-------------|--------|
| `position` | np.ndarray | 2D world position | BaseObject |
| `heading` | np.ndarray | 2D heading unit vector | BaseObject |
| `heading_theta` | float | Heading angle in radians | BaseObject |
| `velocity` | np.ndarray | 2D velocity vector | BaseObject |
| `speed` | float | Speed scalar (m/s) | BaseObject |
| `speed_km_h` | float | Speed in km/h | BaseObject |
| `LENGTH` | float | Vehicle length (abstract) | Must override |
| `WIDTH` | float | Vehicle width (abstract) | Must override |
| `HEIGHT` | float | Vehicle height (abstract) | Must override |
| `lane` | AbstractLane | Current lane (via navigation) | Navigation |
| `lane_index` | LaneIndex | Current lane ID | Navigation |

**Sources:** [metadrive/component/vehicle/base_vehicle.py:602-613](), [metadrive/base_class/base_object.py]()

Note that `LENGTH`, `WIDTH`, and `HEIGHT` are abstract properties that must be implemented by subclasses [metadrive/component/vehicle/base_vehicle.py:602-613]().

---

## Energy Consumption and Statistics

```mermaid
graph LR
    subgraph "Energy Model"
        Distance["Distance traveled<br/>(from last_position)"]
        Speed["Current speed_km_h"]
        Formula["Energy = 3.25 * e^(0.01*speed) * distance / 100"]
        StepEnergy["step_energy (mL)"]
        TotalEnergy["energy_consumption (mL)"]
    end
    
    Distance --> Formula
    Speed --> Formula
    Formula --> StepEnergy
    StepEnergy --> TotalEnergy
    
    subgraph "Overtake Statistics"
        FrontVehicles["front_vehicles: set"]
        BackVehicles["back_vehicles: set"]
        UpdateOvertake["_update_overtake_stat()"]
    end
    
    UpdateOvertake --> FrontVehicles
    UpdateOvertake --> BackVehicles
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:284-297]()

### Energy Calculation

The `_update_energy_consumption()` method [metadrive/component/vehicle/base_vehicle.py:284-297]() uses an empirical fuel consumption model:
- Calculates distance traveled since last frame
- Applies formula: `3.25 * exp(0.01 * speed_km_h) * distance / 100`
- Returns step energy (mL) and cumulative episode energy (mL)
- Model based on third gear driving characteristics

### Overtake Tracking

The vehicle maintains sets of vehicles ahead and behind for statistical purposes:
- `front_vehicles`: Set of vehicle IDs ahead of this vehicle
- `back_vehicles`: Set of vehicle IDs behind this vehicle
- Updated via `_update_overtake_stat()` in `after_step()`

Note: The overtake statistics feature is marked as deprecated due to bugs ([metadrive/component/vehicle/base_vehicle.py:152]()).

---

## Visualization and Rendering

When rendering is enabled (`self.render=True`), BaseVehicle loads and displays 3D models:

### Model Loading

The `_add_visualization()` method [metadrive/component/vehicle/base_vehicle.py:637-682]():
1. Loads vehicle model from `self.path` (defined by subclass)
2. Applies scaling and offset transformations
3. Caches models in `BaseVehicle.model_collection` for reuse
4. Instances the model to the vehicle's `origin` NodePath
5. Optionally applies random color material if `random_color=True`

### Color Customization

Material properties for random coloring [metadrive/component/vehicle/base_vehicle.py:102-107]():
- `MATERIAL_COLOR_COEFF`: 1.6 (brightness multiplier)
- `MATERIAL_METAL_COEFF`: 0.1 (metallic appearance)
- `MATERIAL_ROUGHNESS`: 0.8 (surface smoothness)
- `MATERIAL_SHININESS`: 128 (specular highlight intensity)

### Lighting (Experimental)

BaseVehicle supports optional headlights via `add_light()` [metadrive/component/vehicle/base_vehicle.py:421-451]():
- Creates two light sphere models at front of vehicle
- When render_pipeline enabled: adds RPSpotLight with temperature-based color
- Updates light position and direction each frame via task

**Sources:** [metadrive/component/vehicle/base_vehicle.py:409-460](), [metadrive/component/vehicle/base_vehicle.py:637-682]()

---

## Usage Example

```python
# Typical usage within an environment
from metadrive.component.vehicle.base_vehicle import BaseVehicle

# Vehicle configuration
vehicle_config = {
    "spawn_lane_index": ("1R1_0_", "1R1_1_", 0),
    "spawn_longitude": 10.0,
    "spawn_lateral": 0.0,
    "enable_reverse": True,
    "max_steering": 45,
    "navigation_module": NodeNetworkNavigation,
    "show_navi_mark": True,
}

# Create vehicle (typically done by VehicleAgentManager)
vehicle = BaseVehicle(
    vehicle_config=vehicle_config,
    name="agent0",
    random_seed=42
)

# Reset to initial state
vehicle.reset()

# Apply control during simulation
action = [0.1, 0.5]  # [steering, throttle_brake]
step_info = vehicle.before_step(action)

# ... physics simulation happens ...

# Update state after physics
step_info = vehicle.after_step()

# Query vehicle state
position = vehicle.position
speed = vehicle.speed
crashed = vehicle.crash_vehicle
```

**Sources:** [metadrive/component/vehicle/base_vehicle.py:115-196](), [metadrive/component/vehicle/base_vehicle.py:210-279]()

---

# Page: Traffic Participants

# Traffic Participants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/base_class/base_object.py](metadrive/base_class/base_object.py)
- [metadrive/component/traffic_participants/base_traffic_participant.py](metadrive/component/traffic_participants/base_traffic_participant.py)
- [metadrive/component/traffic_participants/cyclist.py](metadrive/component/traffic_participants/cyclist.py)
- [metadrive/component/traffic_participants/pedestrian.py](metadrive/component/traffic_participants/pedestrian.py)
- [metadrive/examples/run_scenario_online_env.py](metadrive/examples/run_scenario_online_env.py)
- [metadrive/tests/test_env/test_metadrive_env.py](metadrive/tests/test_env/test_metadrive_env.py)
- [metadrive/tests/test_env/test_scenario_online_env.py](metadrive/tests/test_env/test_scenario_online_env.py)
- [metadrive/tests/test_env/test_waymo_env.py](metadrive/tests/test_env/test_waymo_env.py)
- [metadrive/tests/test_functionality/test_nondeterminism.py](metadrive/tests/test_functionality/test_nondeterminism.py)
- [metadrive/tests/vis_functionality/vis_pedestrian.py](metadrive/tests/vis_functionality/vis_pedestrian.py)

</details>



## Purpose and Scope

This page documents the implementation of non-vehicle traffic participants in MetaDrive: **pedestrians** and **cyclists**. These entities populate scenarios to create realistic traffic environments and can be spawned either from real-world datasets or procedurally.

For vehicle agents and their control systems, see [BaseVehicle](#5.2). For the underlying physics integration shared by all objects, see [BaseObject and Physics Integration](#5.1).

**Sources:** [metadrive/component/traffic_participants/base_traffic_participant.py:1-85](), [metadrive/component/traffic_participants/pedestrian.py:1-291](), [metadrive/component/traffic_participants/cyclist.py:1-219]()

## Class Hierarchy

Traffic participants inherit from `BaseTrafficParticipant`, which extends `BaseObject` to provide physics bodies, rendering, and position/velocity management specific to pedestrians and cyclists.

```mermaid
graph TB
    BaseObject["BaseObject<br/>(base_object.py)"]
    BaseTrafficParticipant["BaseTrafficParticipant<br/>(base_traffic_participant.py)"]
    
    Pedestrian["Pedestrian<br/>Animated 3D model<br/>Cylindrical collision"]
    PedestrianBB["PedestrianBoundingBox<br/>Box model<br/>Box collision"]
    
    Cyclist["Cyclist<br/>Bicycle 3D model<br/>Box collision"]
    CyclistBB["CyclistBoundingBox<br/>Box model<br/>Box collision"]
    
    BaseObject --> BaseTrafficParticipant
    BaseTrafficParticipant --> Pedestrian
    BaseTrafficParticipant --> PedestrianBB
    BaseTrafficParticipant --> Cyclist
    BaseTrafficParticipant --> CyclistBB
```

**Sources:** [metadrive/base_class/base_object.py:103-553](), [metadrive/component/traffic_participants/base_traffic_participant.py:12-85]()

## BaseTrafficParticipant

The `BaseTrafficParticipant` class provides common functionality for all non-vehicle traffic entities.

### Core Properties

| Property | Description |
|----------|-------------|
| `TYPE_NAME` | MetaDrive type identifier (`PEDESTRIAN` or `CYCLIST`) |
| `COLLISION_MASK` | Set to `CollisionGroup.TrafficParticipants` |
| `HEIGHT` | Vertical dimension used for positioning |
| `MASS` | Physics mass for collision dynamics |

### Key Features

**Initialization and Reset:**
- Accepts `position`, `heading_theta`, `random_seed`, and `name` parameters
- Sets vertical position to `HEIGHT / 2` to place object on ground
- Enforces that `MASS`, `TYPE_NAME`, and `COLLISION_MASK` are defined in subclasses

**Physics Configuration:**
[metadrive/component/traffic_participants/base_traffic_participant.py:56-60]()
```python
def add_body(self, physics_body):
    super(BaseTrafficParticipant, self).add_body(physics_body)
    self._body.set_friction(0.)
    self._body.set_anisotropic_friction(LVector3(0., 0., 0.))
```
Zero friction is set to prevent realistic friction forces that would interfere with trajectory replay from datasets.

**Standup Mechanism:**
[metadrive/component/traffic_participants/base_traffic_participant.py:61-67]()
```python
def standup(self):
    self.set_pitch(0)
    self.set_roll(0)

def set_position(self, position, height=None):
    super(BaseTrafficParticipant, self).set_position(position, height)
    self.standup()
```
The `standup()` method ensures traffic participants remain upright by resetting pitch and roll to zero. This is called automatically when setting position or velocity.

**Sources:** [metadrive/component/traffic_participants/base_traffic_participant.py:1-85]()

## Pedestrian

The `Pedestrian` class represents human pedestrians with animated 3D models and speed-dependent animations.

```mermaid
graph LR
    subgraph "Pedestrian Components"
        Model["3D Model<br/>scene.gltf<br/>Scale: 0.01"]
        Animation["Animation Controller<br/>Take 001<br/>Speed-dependent"]
        Physics["BulletCylinderShape<br/>Radius: 0.35m<br/>Height: 1.75m"]
        Body["BaseRigidBodyNode<br/>Mass: 70 kg"]
    end
    
    Body --> Physics
    Model --> Animation
```

### Physical Dimensions

[metadrive/component/traffic_participants/pedestrian.py:16-26]()

| Property | Value | Description |
|----------|-------|-------------|
| `MASS` | 70 kg | Physics mass |
| `RADIUS` | 0.35 m | Cylinder radius for collision |
| `HEIGHT` | 1.75 m | Total height |
| `SPEED_LIST` | [0.4, 1.2] m/s | Available animation speeds |

The collision shape is a cylinder created with `BulletCylinderShape(self.RADIUS, self.HEIGHT)` at [metadrive/component/traffic_participants/pedestrian.py:34]().

### Animation System

Pedestrians use a shared animation model loaded once and instanced for each pedestrian:

[metadrive/component/traffic_participants/pedestrian.py:53-70]()
```python
@classmethod
def init_pedestrian_model(cls):
    for idx, speed in enumerate(cls.SPEED_LIST):
        model = Actor(AssetLoader.file_path("models", "pedestrian", "scene.gltf"))
        model.setScale(0.01)
        model.setH(model.getH() + 90)
        model.setPos(0, 0, -cls.HEIGHT / 2)
        Pedestrian._MODEL[speed] = model
        if idx == 0:
            animation_controller = model.get_anim_control("Take 001")
            animation_controller.setPlayRate(0)
            animation_controller.pose(1)
        else:
            animation_controller = model.get_anim_control("Take 001")
            animation_controller.setPlayRate(speed / 2 + 0.2)
            animation_controller.loop("Take 001")
```

**Speed Model Selection:**
The pedestrian switches between animation models based on velocity:
- Speed < 0.4 m/s: Static pose (play rate = 0)
- Speed < 1.2 m/s: Slow walking animation
- Speed ≥ 1.2 m/s: Fast walking animation

[metadrive/component/traffic_participants/pedestrian.py:101-106]()

### Velocity Control

The `set_velocity()` method manages both physics velocity and animation switching:

[metadrive/component/traffic_participants/pedestrian.py:71-99]()
```python
def set_velocity(self, direction: list, value=None, in_local_frame=False):
    self.set_roll(0)
    self.set_pitch(0)
    # ... coordinate transformation ...
    
    if self.render:
        speed_model_index = self.get_speed_model(target_speed=speed if value is None else value)
        if speed_model_index != self.current_speed_model:
            self._instance.detachNode()
            self._instance = Pedestrian._MODEL[speed_model_index].instanceTo(self.origin)
            self.current_speed_model = speed_model_index
```

When velocity changes significantly, the pedestrian model is swapped to match the appropriate animation speed.

**Sources:** [metadrive/component/traffic_participants/pedestrian.py:16-136]()

## PedestrianBoundingBox

The `PedestrianBoundingBox` variant uses a simple box shape instead of a cylindrical collision shape and animated model. This is useful when loading pedestrians from real-world datasets where exact bounding box dimensions are provided.

### Key Differences from Pedestrian

```mermaid
graph TB
    subgraph "Pedestrian"
        P_Shape["BulletCylinderShape<br/>Fixed: radius=0.35m"]
        P_Model["Animated Actor<br/>scene.gltf"]
    end
    
    subgraph "PedestrianBoundingBox"
        PB_Shape["BulletBoxShape<br/>Variable: width, length, height"]
        PB_Model["Static Box Model<br/>box.bam"]
    end
```

**Constructor Signature:**
[metadrive/component/traffic_participants/pedestrian.py:149-163]()
```python
def __init__(self, position, heading_theta, width, length, height, random_seed=None, name=None):
    config = {}
    config["width"] = width
    config["length"] = length
    config["height"] = height
    # ...
    self.body.addShape(BulletBoxShape(LVector3(width / 2, length / 2, height / 2)))
```

The dimensions are provided as constructor arguments and stored in the config dictionary, making each instance's size configurable.

**Rendering:**
[metadrive/component/traffic_participants/pedestrian.py:166-170]()
- Loads `box.bam` model and scales it to match the specified dimensions
- Applies green color material (`rand_c = (0.0, 1.0, 0.0)`) for debugging
- Optional contour rendering with `show_contour` config flag

**Reset Behavior:**
[metadrive/component/traffic_participants/pedestrian.py:246-257]()
The `reset()` method accepts new `width`, `length`, `height` in kwargs and recreates the visual model with updated dimensions.

**Sources:** [metadrive/component/traffic_participants/pedestrian.py:137-291]()

## Cyclist

The `Cyclist` class represents bicycles with riders, using a static 3D model and box-shaped collision geometry.

### Physical Properties

[metadrive/component/traffic_participants/cyclist.py:11-34]()

| Property | Value | Description |
|----------|-------|-------------|
| `MASS` | 80 kg | Physics mass (rider + bicycle) |
| `DEFAULT_LENGTH` | 1.75 m | Front-to-back dimension |
| `DEFAULT_WIDTH` | 0.4 m | Side-to-side dimension |
| `DEFAULT_HEIGHT` | 1.75 m | Vertical dimension |
| `COLLISION_MASK` | `CollisionGroup.TrafficParticipants` | Collision group |
| `SEMANTIC_LABEL` | `Semantics.BIKE.label` | Semantic category |

### Collision Shape

Unlike pedestrians (which use cylinders), cyclists use box-shaped collision geometry:

[metadrive/component/traffic_participants/cyclist.py:36-49]()
```python
def __init__(self, position, heading_theta, random_seed, name=None, **kwargs):
    super(Cyclist, self).__init__(position, heading_theta, random_seed, name=name)
    self.set_metadrive_type(self.TYPE_NAME)
    n = BaseRigidBodyNode(self.name, self.TYPE_NAME)
    self.add_body(n)
    
    self.body.addShape(BulletBoxShape((self.WIDTH / 2, self.LENGTH / 2, self.HEIGHT / 2)))
    if self.render:
        if Cyclist.MODEL is None:
            model = self.loader.loadModel(AssetLoader.file_path("models", "bicycle", "scene.gltf"))
            model.setScale(0.15)
            model.setPos(0, 0, -0.3)
            Cyclist.MODEL = model
        Cyclist.MODEL.instanceTo(self.origin)
```

The bicycle model is loaded from `models/bicycle/scene.gltf`, scaled to 0.15, and positioned 0.3m below origin to align with ground.

### State Management

[metadrive/component/traffic_participants/cyclist.py:55-62]()
```python
def get_state(self):
    state = super(Cyclist, self).get_state()
    state.update({
        "length": self.LENGTH,
        "width": self.WIDTH,
        "height": self.HEIGHT,
    })
    return state
```

The state dictionary includes physical dimensions for serialization and trajectory replay.

**Sources:** [metadrive/component/traffic_participants/cyclist.py:11-63]()

## CyclistBoundingBox

Similar to `PedestrianBoundingBox`, the `CyclistBoundingBox` variant accepts configurable dimensions for use with dataset-provided bounding boxes.

### Constructor and Configuration

[metadrive/component/traffic_participants/cyclist.py:78-86]()
```python
def __init__(self, position, heading_theta, random_seed, name=None, **kwargs):
    config = {"width": kwargs["width"], "length": kwargs["length"], "height": kwargs["height"]}
    super(CyclistBoundingBox, self).__init__(position, heading_theta, random_seed, name=name, config=config)
    self.set_metadrive_type(self.TYPE_NAME)
    n = BaseRigidBodyNode(self.name, self.TYPE_NAME)
    self.add_body(n)
    
    self.body.addShape(BulletBoxShape((self.WIDTH / 2, self.LENGTH / 2, self.HEIGHT / 2)))
```

Dimensions are passed via kwargs and stored in the config dictionary, accessed via properties:

[metadrive/component/traffic_participants/cyclist.py:206-218]()
```python
@property
def WIDTH(self):
    return self.config["length"]  # Note: swapped

@property
def HEIGHT(self):
    return self.config["height"]

@property
def LENGTH(self):
    return self.config["width"]  # Note: swapped
```

**Note:** The WIDTH and LENGTH properties appear to swap `config["width"]` and `config["length"]`, likely to match dataset coordinate conventions.

**Visual Appearance:**
- Uses `box.bam` model scaled to dimensions
- Red color material (`rand_c = (1.0, 0.0, 0.0)`) for debugging
- Optional contour rendering for bounding box visualization

**Sources:** [metadrive/component/traffic_participants/cyclist.py:65-219]()

## Usage Examples

### Spawning Traffic Participants

Traffic participants can be spawned dynamically using the engine's `spawn_object()` method:

[metadrive/tests/vis_functionality/vis_pedestrian.py:60-68]()
```python
o, _ = env.reset()
obj_1 = env.engine.spawn_object(Pedestrian, position=[30, 0], heading_theta=0, random_seed=1)
obj_2 = env.engine.spawn_object(Pedestrian, position=[30, 6], heading_theta=0, random_seed=1)
c_1 = env.engine.spawn_object(Cyclist, position=[30, 8], heading_theta=0, random_seed=1)
obj_1.set_velocity([1, 0], 1, in_local_frame=True)
obj_2.set_velocity([1, 0], 2, in_local_frame=True)
c_1.set_velocity([3, 0], 2, in_local_frame=True)
```

### Controlling Velocity

Traffic participants support both world-frame and local-frame velocity setting:

```python
# Set velocity in local frame (direction relative to participant's heading)
pedestrian.set_velocity([1, 0], value=1.5, in_local_frame=True)

# Set velocity in world frame (absolute direction)
pedestrian.set_velocity([3.0, 2.0], value=None, in_local_frame=False)
```

The `standup()` method is called automatically in `set_velocity()` to maintain upright orientation.

### Scenario Integration

In scenario-based environments, traffic participants are spawned from dataset descriptions:

```mermaid
graph LR
    ScenarioData["Scenario Data<br/>tracks dictionary"]
    TrafficManager["ScenarioTrafficManager"]
    ReplayPolicy["ReplayTrafficParticipantPolicy"]
    
    PedSpawn["Spawn Pedestrian/Cyclist<br/>BoundingBox variants"]
    SetState["Set position, heading<br/>from trajectory"]
    
    ScenarioData --> TrafficManager
    TrafficManager --> PedSpawn
    PedSpawn --> ReplayPolicy
    ReplayPolicy --> SetState
```

BoundingBox variants are preferred in scenario replay because they match the exact dimensions provided by real-world datasets (Waymo, nuScenes).

**Sources:** [metadrive/tests/vis_functionality/vis_pedestrian.py:1-118](), [metadrive/tests/test_env/test_waymo_env.py:1-93]()

## Comparison Table

| Feature | Pedestrian | PedestrianBoundingBox | Cyclist | CyclistBoundingBox |
|---------|------------|----------------------|---------|-------------------|
| **Collision Shape** | Cylinder | Box | Box | Box |
| **Dimensions** | Fixed radius | Configurable | Fixed size | Configurable |
| **3D Model** | Animated Actor | Static box | Static bicycle | Static box |
| **Animation** | Speed-dependent | None | None | None |
| **Use Case** | Procedural scenarios | Dataset replay | Procedural scenarios | Dataset replay |
| **Mass** | 70 kg | 70 kg | 80 kg | 80 kg |
| **Color** | Random | Green (debug) | Random | Red (debug) |

**Sources:** [metadrive/component/traffic_participants/pedestrian.py:1-291](), [metadrive/component/traffic_participants/cyclist.py:1-219]()

## Physics and Collision

### Collision Groups

All traffic participants use `CollisionGroup.TrafficParticipants` collision mask, which determines what they collide with:
- Collide with vehicles
- Collide with terrain/roads
- Collide with other traffic participants
- Do not collide with sensors/cameras

### Friction and Movement

[metadrive/component/traffic_participants/base_traffic_participant.py:56-60]()
Zero friction is explicitly set on all traffic participant bodies:
```python
self._body.set_friction(0.)
self._body.set_anisotropic_friction(LVector3(0., 0., 0.))
```

This ensures smooth trajectory replay from datasets without physics interference. The movement is entirely controlled by setting linear velocity each frame.

### Standup Enforcement

The `standup()` mechanism prevents traffic participants from tipping over:
- Called in `set_velocity()` after velocity updates
- Called in `set_position()` after position updates
- Resets pitch and roll to zero while preserving heading

This is crucial because physics collisions could otherwise cause pedestrians/cyclists to fall over or rotate unnaturally.

**Sources:** [metadrive/component/traffic_participants/base_traffic_participant.py:56-67](), [metadrive/component/traffic_participants/pedestrian.py:71-99](), [metadrive/component/traffic_participants/cyclist.py:51-54]()

## Semantic Labels

Traffic participants are tagged with semantic labels for camera-based segmentation:

| Class | Semantic Label |
|-------|----------------|
| Pedestrian / PedestrianBoundingBox | `Semantics.PEDESTRIAN.label` |
| Cyclist / CyclistBoundingBox | `Semantics.BIKE.label` |

These labels are set in the `SEMANTIC_LABEL` class variable and applied to the object's `origin` NodePath via `setTag(CameraTagStateKey.Semantic, self.SEMANTIC_LABEL)` inherited from `BaseObject`.

Semantic cameras use these tags to render instance segmentation where pedestrians and cyclists appear as distinct colors in the semantic image output.

**Sources:** [metadrive/component/traffic_participants/pedestrian.py:19-20](), [metadrive/component/traffic_participants/cyclist.py:15](), [metadrive/base_class/base_object.py:134]()

---

# Page: Sensors and Observations

# Sensors and Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [documentation/README.md](documentation/README.md)
- [documentation/source/index.rst](documentation/source/index.rst)
- [documentation/source/install.rst](documentation/source/install.rst)
- [documentation/source/obs.ipynb](documentation/source/obs.ipynb)
- [documentation/source/sensors.ipynb](documentation/source/sensors.ipynb)
- [documentation/source/simgen_render.ipynb](documentation/source/simgen_render.ipynb)
- [metadrive/component/sensors/base_camera.py](metadrive/component/sensors/base_camera.py)
- [metadrive/component/sensors/dashboard.py](metadrive/component/sensors/dashboard.py)
- [metadrive/component/sensors/depth_camera.py](metadrive/component/sensors/depth_camera.py)
- [metadrive/component/sensors/instance_camera.py](metadrive/component/sensors/instance_camera.py)
- [metadrive/engine/core/draw.py](metadrive/engine/core/draw.py)
- [metadrive/engine/core/image_buffer.py](metadrive/engine/core/image_buffer.py)
- [metadrive/engine/core/main_camera.py](metadrive/engine/core/main_camera.py)
- [metadrive/examples/point_cloud_lidar.py](metadrive/examples/point_cloud_lidar.py)
- [metadrive/obs/image_obs.py](metadrive/obs/image_obs.py)
- [metadrive/shaders/terrain_depth.frag.glsl](metadrive/shaders/terrain_depth.frag.glsl)
- [metadrive/tests/test_sensors/test_depth_cam.py](metadrive/tests/test_sensors/test_depth_cam.py)
- [metadrive/tests/test_sensors/test_instance_cam.py](metadrive/tests/test_sensors/test_instance_cam.py)
- [metadrive/tests/vis_functionality/vis_depth_cam.py](metadrive/tests/vis_functionality/vis_depth_cam.py)
- [metadrive/utils/utils.py](metadrive/utils/utils.py)

</details>



MetaDrive provides a comprehensive perception system supporting multiple sensor types and observation formats. Sensors capture raw data from the simulation (images, depth, point clouds), while observation classes process and structure this data for agent consumption. The system supports both CPU and GPU-accelerated rendering pipelines for efficient training.

This page covers the camera system architecture, specific camera types, image observation classes, CUDA rendering, and top-down rendering. For state-based observations (LiDAR, vehicle state), see the observation documentation. For rendering configuration, see page 11.

## Observation System

The observation system builds on top of sensors to create structured observations for agents:

```mermaid
graph TD
    classDef highlightClass fill:#f5f5f5,stroke:#333,stroke-width:1px

    BaseObservation["BaseObservation"] --> StateObservation["StateObservation\n(Vehicle state info)"]
    BaseObservation --> ImageObservation["ImageObservation\n(Camera images)"]
    BaseObservation --> TopDownObservation["TopDownObservation\n(Bird's-eye view)"]
    
    StateObservation --> LidarStateObservation["LidarStateObservation\n(LiDAR + State)"]
    ImageObservation --> ImageStateObservation["ImageStateObservation\n(Images + State)"]
    
    Sensors["Sensors"] -.->|"perceive()"| BaseObservation
    BaseObservation -.->|"observe()"| Agent["Agent"]
    
    class BaseObservation highlightClass
```

Sources: [metadrive/obs/image_obs.py](). [documentation/source/obs.ipynb]().

### State Observation

`StateObservation` provides low-level information about the vehicle state and surroundings:

1. **Ego State**: Vehicle information like velocity, steering, and heading
2. **Navigation**: Guidance information like checkpoints and path
3. **Surrounding**: Information about nearby objects

The state vector is normalized to [0,1] range for consistency.

Sources: [documentation/source/obs.ipynb]().

### Image Observation

`ImageObservation` captures visual information from cameras:

```python
class ImageObservation(BaseObservation):
    """
    Use only image info as input
    """
    STACK_SIZE = 3  # use continuous 3 image as the input
```

Key features:
- Supports image stacking (multiple sequential frames)
- Optionally normalizes pixel values to [0,1]
- Supports CUDA acceleration

Sources: [metadrive/obs/image_obs.py:48-109]().

### Combined Observations

`ImageStateObservation` combines camera images with state information:

```python
class ImageStateObservation(BaseObservation):
    """
    Use ego state info, navigation info and front cam image/top down image as input
    The shape needs special handling
    """
    IMAGE = "image"
    STATE = "state"
```

This provides a rich observation that includes both visual and state data, allowing for more complex decision-making.

Sources: [metadrive/obs/image_obs.py:17-46]().

## Data Flow

The data flow from environment to agent follows a clear path:

```mermaid
sequenceDiagram
    participant Environment
    participant Sensor
    participant Observation
    participant Agent

    Environment->>Sensor: Update world state
    Sensor->>Sensor: perceive()
    Sensor->>Observation: provide sensor data
    Observation->>Observation: observe()
    Observation->>Agent: structured observation
    Agent->>Environment: action
```

1. The environment updates the world state
2. Sensors capture information via `perceive()`
3. Observations process sensor data via `observe()`
4. Agents receive structured observations for decision-making

Sources: [metadrive/component/sensors/base_camera.py](). [metadrive/obs/image_obs.py]().

## Sensor Configuration

Sensors can be configured through the environment configuration:

```python
env_config = {
    "image_observation": True,  # Enable image rendering
    "sensors": {
        "rgb_camera": (RGBCamera, 84, 84),  # (sensor_class, width, height)
        "lidar": (PointCloudLiDAR, 240, 50)  # (sensor_class, num_rays, max_distance)
    },
    "vehicle_config": {
        "image_source": "rgb_camera"  # Use this sensor for observations
    }
}
```

The `sensors` dictionary maps sensor names to their configuration, allowing for flexible sensor setups.

Sources: [documentation/source/sensors.ipynb]().

## Using Sensors and Observations

### Creating a Sensor

To create a new sensor, you need to:

1. Define a sensor class that inherits from `BaseSensor`
2. Implement the `perceive()` method
3. Register the sensor in the environment configuration

Example:

```python
from metadrive.component.sensors.base_sensor import BaseSensor

class MySensor(BaseSensor):
    def __init__(self, engine, param1, param2):
        super().__init__()
        self.engine = engine
        self.param1 = param1
        self.param2 = param2
        
    def perceive(self, *args, **kwargs):
        # Capture and return information
        return data
```

Then, register the sensor in the environment configuration:

```python
env_config = {
    "sensors": {
        "my_sensor": (MySensor, param1_value, param2_value)
    }
}
```

### Implementing a Custom Observation

To create a custom observation:

1. Inherit from `BaseObservation`
2. Define the observation space
3. Implement the `observe()` method

Example:

```python
from metadrive.obs.observation_base import BaseObservation
import gymnasium as gym
import numpy as np

class MyObservation(BaseObservation):
    @property
    def observation_space(self):
        return gym.spaces.Box(
            low=0, high=1, shape=(10,), dtype=np.float32
        )
        
    def observe(self, vehicle):
        # Access sensors and process data
        sensor_data = self.engine.get_sensor("my_sensor").perceive()
        # Process data
        return processed_data
```

## Technical Details

### CUDA Support

MetaDrive provides CUDA acceleration for image sensors through direct GPU memory access:

```python
# CUDA support in BaseCamera
if self.enable_cuda:
    assert _cuda_enable, "Can not enable cuda rendering pipeline"
    # Setup CUDA rendering
    self.cuda_texture = Texture()
    self.buffer.addRenderTexture(self.cuda_texture, GraphicsOutput.RTMBindOrCopy)
```

This enables efficient image transfer between the renderer and deep learning frameworks like PyTorch.

Sources: [metadrive/component/sensors/base_camera.py:89-97]().

### Performance Considerations

When using sensors, especially camera-based ones, consider these performance factors:

1. **Resolution**: Higher resolutions require more memory and processing time
2. **Sensor Count**: Each active sensor adds rendering overhead
3. **CUDA Acceleration**: Enable for better performance with deep learning frameworks
4. **Stacked Frames**: Increasing `stack_size` increases memory usage

The configuration should balance the information needs of your agent with performance requirements.

## Summary

MetaDrive's sensor and observation system provides a flexible framework for capturing and processing environmental information. From basic state vectors to rich visual data, the system supports a wide range of sensing modalities and observation types. The modular design allows for easy extension with custom sensors and observations, enabling diverse research applications.

---

# Page: Camera System Architecture

# Camera System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/obs.ipynb](documentation/source/obs.ipynb)
- [documentation/source/sensors.ipynb](documentation/source/sensors.ipynb)
- [metadrive/component/sensors/base_camera.py](metadrive/component/sensors/base_camera.py)
- [metadrive/component/sensors/dashboard.py](metadrive/component/sensors/dashboard.py)
- [metadrive/component/sensors/depth_camera.py](metadrive/component/sensors/depth_camera.py)
- [metadrive/component/sensors/instance_camera.py](metadrive/component/sensors/instance_camera.py)
- [metadrive/engine/core/image_buffer.py](metadrive/engine/core/image_buffer.py)
- [metadrive/engine/core/main_camera.py](metadrive/engine/core/main_camera.py)
- [metadrive/obs/image_obs.py](metadrive/obs/image_obs.py)
- [metadrive/shaders/terrain_depth.frag.glsl](metadrive/shaders/terrain_depth.frag.glsl)
- [metadrive/tests/test_sensors/test_depth_cam.py](metadrive/tests/test_sensors/test_depth_cam.py)
- [metadrive/tests/test_sensors/test_instance_cam.py](metadrive/tests/test_sensors/test_instance_cam.py)
- [metadrive/tests/vis_functionality/vis_depth_cam.py](metadrive/tests/vis_functionality/vis_depth_cam.py)
- [metadrive/utils/utils.py](metadrive/utils/utils.py)

</details>



This document describes the camera system architecture in MetaDrive, which provides the rendering pipeline for capturing visual observations. The camera system consists of a hierarchy of classes that create offscreen render buffers, manage camera nodes, and optionally integrate with CUDA for GPU-accelerated image processing.

For information about specific camera types (RGB, Depth, Semantic), see [Camera Types](#6.2). For observation classes that consume camera outputs, see [Image Observations](#6.3). For the CUDA acceleration pipeline details, see [CUDA Rendering Pipeline](#6.4).

## Core Architecture Overview

The camera system is built on three foundational classes that work together to create and manage rendering buffers:

```mermaid
graph TB
    ImageBuffer["ImageBuffer<br/>(image_buffer.py)"]
    BaseSensor["BaseSensor"]
    BaseCamera["BaseCamera<br/>(base_camera.py)"]
    MainCamera["MainCamera<br/>(main_camera.py)"]
    RGBCamera["RGBCamera"]
    DepthCamera["DepthCamera"]
    SemanticCamera["SemanticCamera"]
    InstanceCamera["InstanceCamera"]
    DashBoard["DashBoard"]
    
    ImageBuffer --> BaseCamera
    BaseSensor --> BaseCamera
    BaseCamera --> MainCamera
    BaseCamera --> RGBCamera
    BaseCamera --> DepthCamera
    BaseCamera --> SemanticCamera
    BaseCamera --> InstanceCamera
    ImageBuffer --> DashBoard
    BaseSensor --> DashBoard
    
    style ImageBuffer fill:#f9f9f9
    style BaseCamera fill:#f9f9f9
```

**Sources:** [metadrive/engine/core/image_buffer.py:10-185](), [metadrive/component/sensors/base_camera.py:25-333](), [metadrive/engine/core/main_camera.py:29-625]()

### ImageBuffer Class

`ImageBuffer` is the foundational class that wraps Panda3D's frame buffer system. It creates an offscreen render target and associated camera.

**Key Responsibilities:**
- Creates texture buffer via `engine.win.makeTextureBuffer()` [metadrive/engine/core/image_buffer.py:87-91]()
- Creates camera node via `engine.makeCamera()` [metadrive/engine/core/image_buffer.py:67-73]()
- Manages display regions for showing buffer contents on main window [metadrive/engine/core/image_buffer.py:125-139]()
- Provides CPU-based image retrieval via `get_rgb_array_cpu()` [metadrive/engine/core/image_buffer.py:101-110]()

**Key Attributes:**
- `BUFFER_W`, `BUFFER_H`: Buffer dimensions [metadrive/engine/core/image_buffer.py:19-20]()
- `CAM_MASK`: Camera mask for filtering rendered objects [metadrive/engine/core/image_buffer.py:18]()
- `buffer`: The Panda3D GraphicsOutput object [metadrive/engine/core/image_buffer.py:49]()
- `cam`: The camera NodePath [metadrive/engine/core/image_buffer.py:50]()
- `lens`: The camera's lens for FOV configuration [metadrive/engine/core/image_buffer.py:53]()

**Sources:** [metadrive/engine/core/image_buffer.py:10-185]()

### BaseCamera Class

`BaseCamera` extends `ImageBuffer` and `BaseSensor` to add perception capabilities and CUDA support. It implements the `perceive()` method for capturing images from the virtual world.

**Key Enhancements:**
- CUDA texture registration for GPU-resident images [metadrive/component/sensors/base_camera.py:54-87]()
- Flexible camera positioning via `track()` and `perceive()` [metadrive/component/sensors/base_camera.py:124-206]()
- Image format conversion (uint8/float32) [metadrive/component/sensors/base_camera.py:208-215]()
- Support for temporary camera repositioning during perception [metadrive/component/sensors/base_camera.py:164-206]()

**Perception Flow:**

```mermaid
graph LR
    A["perceive() called"] --> B{"new_parent_node?"}
    B -->|Yes| C["Save original<br/>position/hpr"]
    C --> D["Reparent and<br/>reposition camera"]
    D --> E["engine.taskMgr.step()"]
    E --> F{"enable_cuda?"}
    B -->|No| F
    F -->|Yes| G["Get cuda_rendered_result"]
    F -->|No| H["get_rgb_array_cpu()"]
    G --> I["Format to float/uint8"]
    H --> I
    I --> J{"temporary reposition?"}
    J -->|Yes| K["Restore original<br/>position/hpr"]
    K --> L["Return image array"]
    J -->|No| L
```

**Sources:** [metadrive/component/sensors/base_camera.py:132-206](), [metadrive/component/sensors/base_camera.py:100-115]()

## Camera Mask System

The camera mask system (CamMask) controls which objects are visible to each camera type. Each camera declares a `CAM_MASK` that acts as a bitfield filter.

| Camera Type | Mask Constant | Purpose |
|------------|---------------|---------|
| `MainCamera` | (RGB tag state) | Main visualization camera, uses tag state for terrain rendering |
| `RGBCamera` | `CamMask.RgbCam` | RGB sensor observations |
| `DepthCamera` | `CamMask.DepthCam` | Depth sensor observations |
| `SemanticCamera` | `CamMask.SemanticCam` | Semantic segmentation |
| `InstanceCamera` | `CamMask.SemanticCam` | Instance segmentation (shares mask with semantic) |
| `DashBoard` | `CamMask.PARA_VIS` | Dashboard UI elements |

Objects in the scene have their visibility controlled by setting camera masks on their NodePaths. The camera only renders objects whose mask bits match the camera's mask.

**Sources:** [metadrive/component/sensors/base_camera.py:35](), [metadrive/component/sensors/depth_camera.py:15](), [metadrive/component/sensors/instance_camera.py:14](), [metadrive/component/sensors/dashboard.py:23](), [metadrive/constants.py]() (CamMask definition)

## Frame Buffer Creation

The buffer creation process differs between standard cameras and specialized cameras like `DepthCamera`:

```mermaid
graph TB
    subgraph "Standard Camera (ImageBuffer)"
        A1["_create_buffer()"] --> A2["engine.win.makeTextureBuffer()"]
        A2 --> A3["Optional: fbp parameter<br/>for custom properties"]
    end
    
    subgraph "Depth Camera"
        B1["_create_buffer()"] --> B2["Create depth_tex<br/>Texture.FDepthComponent"]
        B2 --> B3["Set FrameBufferProperties<br/>depth_bits=1, rgb=0"]
        B3 --> B4["engine.graphicsEngine<br/>.makeOutput()"]
        B4 --> B5["addRenderTexture<br/>(RTMBindOrCopy or RTMCopyRam)"]
        B5 --> B6{"enable_cuda?"}
        B6 -->|Yes| B7["Create output_tex for<br/>compute shader"]
        B6 -->|No| B8["Use depth_tex directly"]
    end
    
    subgraph "Camera Creation"
        C1["_create_camera()"] --> C2["engine.makeCamera()"]
        C2 --> C3["cam.node().setCameraMask()"]
        C3 --> C4["lens.setFov()"]
        C4 --> C5["lens.setAspectRatio()"]
    end
```

**Sources:** [metadrive/engine/core/image_buffer.py:75-91](), [metadrive/component/sensors/depth_camera.py:62-106](), [metadrive/engine/core/image_buffer.py:63-73]()

### Frame Buffer Properties

Custom frame buffer properties can be specified for advanced rendering configurations. The `DepthCamera` uses specific properties to create a depth-only buffer:

```python
# Depth camera buffer properties
props.setRgbColor(0)
props.setAlphaBits(0)
props.setDepthBits(1)
props.set_float_depth(True)
```

**Sources:** [metadrive/component/sensors/depth_camera.py:72-84]()

## Display Regions

Cameras can create display regions on the main window to show their rendered output. This is useful for debugging and visualization:

```mermaid
graph LR
    A["add_display_region()"] --> B["Calculate region<br/>coordinates"]
    B --> C["engine.win.makeDisplayRegion()"]
    C --> D["Set camera for<br/>display region"]
    D --> E["draw_border()"]
    E --> F["Create line borders<br/>using draw_line_2d"]
```

Display regions are specified as normalized screen coordinates `[left, right, bottom, top]` in range [0, 1]. The system can optionally preserve aspect ratio by adjusting the height.

**Sources:** [metadrive/engine/core/image_buffer.py:125-151](), [metadrive/component/sensors/depth_camera.py:145-173]()

## Camera Configuration and Sensors Dictionary

Cameras are registered in the engine's sensors dictionary during environment initialization. The configuration specifies camera type, dimensions, and optional parameters:

```python
# Example camera configuration
env_config = {
    "sensors": {
        "rgb_camera": (RGBCamera, 200, 100),  # (class, width, height)
        "depth_camera": (DepthCamera, 200, 100),
    },
    "image_observation": True,  # Enable image buffer
}
```

The engine creates sensors based on this configuration and stores them in `engine.sensors` dictionary, accessible via `engine.get_sensor(sensor_name)`.

**Sources:** [documentation/source/sensors.ipynb:72-76](), [metadrive/obs/image_obs.py:68-72]()

## MainCamera Specifics

`MainCamera` is a special camera for the main visualization window. Unlike offscreen cameras, it renders to the main window and provides interactive camera controls:

**Key Features:**
- **Chase Camera Mode**: Follows a vehicle from behind with smoothing [metadrive/engine/core/main_camera.py:221-273]()
- **Top-Down Mode**: Bird's eye view with WASD controls [metadrive/engine/core/main_camera.py:371-392]()
- **Mouse Control**: Rotation via mouse movement [metadrive/engine/core/main_camera.py:192-219]()
- **Height Adjustment**: Mouse wheel for camera height [metadrive/engine/core/main_camera.py:401-411]()

**MainCamera vs BaseCamera:**

| Aspect | MainCamera | BaseCamera |
|--------|-----------|------------|
| Render Target | Main window (`engine.win`) | Offscreen buffer |
| CUDA Texture | `addRenderTexture()` on window | `addRenderTexture()` on buffer |
| Camera Node | Uses `engine.camera` | Creates new camera via `makeCamera()` |
| Display Region | Renders to window DR | Optional DR on window |
| Interactive | Yes (mouse, keyboard) | No |

**Sources:** [metadrive/engine/core/main_camera.py:29-625](), [metadrive/engine/core/main_camera.py:138-139](), [metadrive/component/sensors/base_camera.py:93-94]()

## Texture and Image Retrieval

Cameras provide two methods for retrieving rendered images:

### CPU-based Retrieval

The `get_rgb_array_cpu()` method transfers texture data from GPU to CPU:

```mermaid
graph LR
    A["get_rgb_array_cpu()"] --> B["buffer.getDisplayRegion(1)<br/>.getScreenshot()"]
    B --> C["origin_img.getRamImage()"]
    C --> D["np.frombuffer()"]
    D --> E["Reshape to<br/>(height, width, channels)"]
    E --> F["Flip vertically [::-1]"]
    F --> G["Return numpy array"]
```

This method suffers from latency due to GPU-to-CPU data transfer.

**Sources:** [metadrive/engine/core/image_buffer.py:101-110]()

### CUDA-based Retrieval

When CUDA is enabled, images remain on GPU and are accessible via CuPy arrays. This is covered in detail in [CUDA Rendering Pipeline](#6.4).

## Camera Positioning and Tracking

Cameras can be positioned in two ways:

1. **Persistent Tracking**: `track(parent_node, position, hpr)` reparents the camera permanently [metadrive/component/sensors/base_camera.py:124-130]()

2. **Temporary Perception**: `perceive(new_parent_node, position, hpr)` temporarily repositions for one frame [metadrive/component/sensors/base_camera.py:132-206]()

The temporary perception pattern is useful for capturing images from multiple viewpoints with a single camera:

```python
# Capture from different positions without changing permanent position
img1 = camera.perceive(vehicle.origin, position=(0, 0, 1.5), hpr=(0, 0, 0))
img2 = camera.perceive(vehicle.origin, position=(2, 0, 1.5), hpr=(90, 0, 0))
# Camera returns to original position after each call
```

**Sources:** [metadrive/component/sensors/base_camera.py:132-206]()

## Tag State System

Cameras can use tag states to apply different render states to different objects. This is particularly important for terrain rendering and semantic segmentation:

```python
# Set up tag state for terrain rendering
cam.node().setTagStateKey(CameraTagStateKey.RGB)
cam.node().setTagState(
    Semantics.TERRAIN.label,
    Terrain.make_render_state(engine, "terrain.vert.glsl", "terrain.frag.glsl")
)
```

Objects are tagged using `NodePath.setTag(key, value)`, and the camera applies the corresponding render state when rendering that object.

**Sources:** [metadrive/engine/core/main_camera.py:60-63](), [metadrive/component/sensors/depth_camera.py:38-44](), [metadrive/component/sensors/instance_camera.py:52-65]()

## Summary of Key Classes and Methods

| Class | Key Methods | Primary Purpose |
|-------|------------|-----------------|
| `ImageBuffer` | `_create_buffer()`, `_create_camera()`, `get_rgb_array_cpu()` | Buffer and camera creation |
| `BaseCamera` | `perceive()`, `track()`, `get_image()`, `save_image()` | Sensor perception interface |
| `MainCamera` | `_chase_task()`, `_top_down_task()`, `track()`, `stop_track()` | Interactive visualization camera |
| `DepthCamera` | `_dispatch_compute()`, `_make_cuda_texture()` | Depth rendering with compute shaders |
| `InstanceCamera` | `_setup_effect()` | Instance segmentation via color tagging |

**Sources:** [metadrive/engine/core/image_buffer.py](), [metadrive/component/sensors/base_camera.py](), [metadrive/engine/core/main_camera.py](), [metadrive/component/sensors/depth_camera.py](), [metadrive/component/sensors/instance_camera.py]()

---

# Page: Camera Types

# Camera Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/obs.ipynb](documentation/source/obs.ipynb)
- [documentation/source/sensors.ipynb](documentation/source/sensors.ipynb)
- [metadrive/component/block/base_block.py](metadrive/component/block/base_block.py)
- [metadrive/component/sensors/base_camera.py](metadrive/component/sensors/base_camera.py)
- [metadrive/component/sensors/dashboard.py](metadrive/component/sensors/dashboard.py)
- [metadrive/component/sensors/depth_camera.py](metadrive/component/sensors/depth_camera.py)
- [metadrive/component/sensors/instance_camera.py](metadrive/component/sensors/instance_camera.py)
- [metadrive/component/sensors/rgb_camera.py](metadrive/component/sensors/rgb_camera.py)
- [metadrive/component/sensors/semantic_camera.py](metadrive/component/sensors/semantic_camera.py)
- [metadrive/engine/core/image_buffer.py](metadrive/engine/core/image_buffer.py)
- [metadrive/engine/core/main_camera.py](metadrive/engine/core/main_camera.py)
- [metadrive/engine/core/sky_box.py](metadrive/engine/core/sky_box.py)
- [metadrive/obs/image_obs.py](metadrive/obs/image_obs.py)
- [metadrive/shaders/terrain_depth.frag.glsl](metadrive/shaders/terrain_depth.frag.glsl)
- [metadrive/tests/test_sensors/test_depth_cam.py](metadrive/tests/test_sensors/test_depth_cam.py)
- [metadrive/tests/test_sensors/test_instance_cam.py](metadrive/tests/test_sensors/test_instance_cam.py)
- [metadrive/tests/vis_functionality/vis_depth_cam.py](metadrive/tests/vis_functionality/vis_depth_cam.py)
- [metadrive/tests/vis_functionality/vis_rgb_cam.py](metadrive/tests/vis_functionality/vis_rgb_cam.py)
- [metadrive/third_party/simplepbr/__init__.py](metadrive/third_party/simplepbr/__init__.py)
- [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl](metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl)
- [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl](metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl)
- [metadrive/utils/utils.py](metadrive/utils/utils.py)

</details>



This page documents the different camera types available in MetaDrive for capturing visual observations. Each camera type provides a different rendering mode suited for specific perception tasks.

For information about the underlying camera system architecture and buffer management, see [Camera System Architecture](#6.1). For details on how camera outputs are used in observations, see [Image Observations](#6.3). For CUDA-accelerated rendering details, see [CUDA Rendering Pipeline](#6.4).

## Overview

MetaDrive provides five specialized camera types, each inheriting from `BaseCamera` and configured for different perception tasks:

| Camera Type | Primary Use | Output Channels | Shader/Effect |
|------------|-------------|-----------------|---------------|
| `RGBCamera` | Photorealistic rendering | 3 (RGB) | SimplePBR with tonemapping |
| `DepthCamera` | Depth perception | 1 (depth) | Depth buffer with compute shader |
| `SemanticCamera` | Class-level segmentation | 3 (RGB encoded) | Tag-based color assignment |
| `InstanceCamera` | Instance-level segmentation | 3 (RGB encoded) | Unique color per object |
| `MainCamera` | Main window display | 3 (RGB) | Chase/bird's eye modes |

All cameras support both CPU and CUDA rendering modes when properly configured.

Sources: [metadrive/component/sensors/base_camera.py:25-37](), [metadrive/component/sensors/rgb_camera.py:12-20](), [metadrive/component/sensors/depth_camera.py:14-17](), [metadrive/component/sensors/semantic_camera.py:8-9](), [metadrive/component/sensors/instance_camera.py:13-14](), [metadrive/engine/core/main_camera.py:29-46]()

## Camera Type Hierarchy

```mermaid
graph TD
    ImageBuffer["ImageBuffer<br/>(buffer + camera management)"]
    BaseSensor["BaseSensor<br/>(perceive interface)"]
    BaseCamera["BaseCamera<br/>(ImageBuffer + BaseSensor)"]
    
    ImageBuffer --> BaseCamera
    BaseSensor --> BaseCamera
    
    BaseCamera --> RGBCamera["RGBCamera<br/>CAM_MASK=RgbCam<br/>channels=3"]
    BaseCamera --> DepthCamera["DepthCamera<br/>CAM_MASK=DepthCam<br/>channels=1"]
    BaseCamera --> SemanticCamera["SemanticCamera<br/>CAM_MASK=SemanticCam<br/>channels=3"]
    BaseCamera --> InstanceCamera["InstanceCamera<br/>CAM_MASK=SemanticCam<br/>channels=3"]
    BaseSensor --> MainCamera["MainCamera<br/>(direct window camera)<br/>channels=3"]
    
    BaseCamera -.->|perceive| Output["np.ndarray<br/>(H, W, C)"]
    MainCamera -.->|perceive| Output
```

**Camera Type Inheritance and Properties**

Sources: [metadrive/component/sensors/base_camera.py:25-38](), [metadrive/engine/core/main_camera.py:29-46]()

## RGBCamera

`RGBCamera` provides photorealistic RGB rendering using a Physically Based Rendering (PBR) pipeline with tonemapping for realistic lighting and materials.

### Configuration

```python
from metadrive.component.sensors.rgb_camera import RGBCamera

env_config = {
    "image_observation": True,
    "sensors": {
        "rgb_camera": (RGBCamera, 800, 600)  # width, height
    },
    "vehicle_config": {
        "image_source": "rgb_camera"
    }
}
```

### Key Properties

- **CAM_MASK**: `CamMask.RgbCam` - determines which objects are visible to this camera
- **num_channels**: 3 (RGB)
- **BUFFER_W, BUFFER_H**: Configurable resolution via constructor
- **Frame Buffer**: 8-bit RGBA with alpha disabled for efficiency

### Rendering Pipeline

The `RGBCamera` uses a two-stage rendering pipeline:

1. **Scene Rendering**: Objects rendered to high-precision floating-point buffer using SimplePBR shaders
2. **Tonemapping**: Post-processing quad applies tone mapping to convert HDR to LDR

```mermaid
graph LR
    Scene["Scene Geometry"] --> PBR["SimplePBR Shader<br/>(16-bit float RGBA)"]
    PBR --> SceneTex["scene_tex<br/>(HDR buffer)"]
    SceneTex --> Tonemap["Tonemap Shader<br/>(exposure correction)"]
    Tonemap --> Output["Final RGB<br/>(8-bit)"]
```

**RGBCamera Rendering Pipeline**

The `_setup_effect` method configures the PBR pipeline and tonemapping quad:

- Sets `CameraTagStateKey.RGB` for proper material rendering
- Creates `FilterManager` for post-processing
- Configures multi-sampling (4x on macOS, 16x elsewhere)
- Applies tone mapping shader with exposure control

Sources: [metadrive/component/sensors/rgb_camera.py:12-67](), [metadrive/third_party/simplepbr/__init__.py:81-145]()

## DepthCamera

`DepthCamera` captures depth information from the scene, useful for 3D perception and obstacle detection tasks.

### Configuration

```python
from metadrive.component.sensors.depth_camera import DepthCamera

env_config = {
    "image_observation": True,
    "sensors": {
        "depth_camera": (DepthCamera, 640, 480)
    },
    "vehicle_config": {
        "image_source": "depth_camera"
    }
}
```

### Key Properties

- **CAM_MASK**: `CamMask.DepthCam`
- **num_channels**: 1 (depth as float)
- **Output Format**: Floating-point depth values (requires special handling)
- **CUDA Mode**: Uses compute shader for GPU processing when enabled

### Depth Buffer Creation

Unlike standard cameras, `DepthCamera` creates a specialized buffer that outputs only depth:

```mermaid
graph TD
    Buffer["Depth Buffer<br/>(float32 format)"]
    DepthTex["depth_tex<br/>(FDepthComponent)"]
    
    Buffer --> DepthTex
    
    DepthTex --> CPU["CPU Path<br/>(getRamImage)"]
    DepthTex --> GPU["GPU Path<br/>(compute shader)"]
    
    GPU --> OutputTex["output_tex<br/>(RGBA8)"]
    OutputTex --> CUDAAccess["CUDA Interop"]
```

**DepthCamera Buffer Architecture**

The buffer is configured with:
- `setFormat(Texture.FDepthComponent)` - depth-only texture
- `set_float_depth(True)` - high-precision depth values
- No color bits, only depth bits
- Depth clear value of 1.0 (far plane)

### Compute Shader Processing

When CUDA is enabled, a compute shader converts depth to RGBA format for efficient GPU access:

- **Local Size**: 16x16 work groups for parallel processing
- **Dispatch**: Per-frame compute dispatch via task manager
- **Shader**: `depth_cuda.glsl` handles depth-to-RGBA conversion

Sources: [metadrive/component/sensors/depth_camera.py:14-194](), [metadrive/shaders/terrain_depth.frag.glsl:1-74]()

## SemanticCamera

`SemanticCamera` renders the scene with each object class assigned a unique color, enabling semantic segmentation for scene understanding.

### Configuration

```python
from metadrive.component.sensors.semantic_camera import SemanticCamera

env_config = {
    "image_observation": True,
    "sensors": {
        "semantic_camera": (SemanticCamera, 512, 512)
    },
    "vehicle_config": {
        "image_source": "semantic_camera"
    }
}
```

### Key Properties

- **CAM_MASK**: `CamMask.SemanticCam`
- **num_channels**: 3 (RGB-encoded semantic labels)
- **Frame Buffer**: 8-bit RGBA with hardware acceleration
- **Color Assignment**: Based on `Semantics` enum

### Tag-Based Rendering

`SemanticCamera` uses Panda3D's tag state system to assign colors to object classes:

```mermaid
graph TD
    Camera["SemanticCamera"] --> TagKey["setTagStateKey<br/>(Semantic)"]
    
    TagKey --> Vehicle["Vehicle Tag<br/>→ Red"]
    TagKey --> Terrain["Terrain Tag<br/>→ Custom Shader"]
    TagKey --> Sidewalk["Sidewalk Tag<br/>→ Gray"]
    TagKey --> Pedestrian["Pedestrian Tag<br/>→ Blue"]
    TagKey --> Lane["Lane Tag<br/>→ White"]
    
    Vehicle --> RenderState["RenderState.make<br/>(ColorAttrib.makeFlat)"]
    Terrain --> TerrainShader["terrain_semantics.frag.glsl"]
    Sidewalk --> RenderState
    Pedestrian --> MaterialAttrib["MaterialAttrib + ColorAttrib"]
    Lane --> RenderState
```

**Semantic Color Assignment via Tags**

The `_setup_effect` method iterates through all semantic categories defined in `Semantics`:

- Sets camera tag state key to `CameraTagStateKey.Semantic`
- For each semantic label, creates a `RenderState` with flat color
- Disables shaders, lighting, and textures for consistent colors
- Special handling for terrain using custom semantic shader
- Special handling for pedestrians to preserve geometry details

Sources: [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/constants.py]() (for Semantics enum)

## InstanceCamera

`InstanceCamera` assigns a unique color to each individual object instance, enabling instance segmentation and object tracking.

### Configuration

```python
from metadrive.component.sensors.instance_camera import InstanceCamera

env_config = {
    "image_observation": True,
    "sensors": {
        "instance_camera": (InstanceCamera, 512, 512)
    },
    "vehicle_config": {
        "image_source": "instance_camera"
    }
}
```

### Key Properties

- **CAM_MASK**: `CamMask.SemanticCam` (shares mask with semantic camera)
- **num_channels**: 3 (RGB-encoded instance IDs)
- **Dynamic Color Mapping**: Colors allocated from engine color pool
- **Bijective Mapping**: One-to-one correspondence between colors and object IDs

### Instance Color Management

```mermaid
graph TD
    Engine["Engine"] --> ColorPool["COLORS_FREE<br/>(available colors)"]
    Engine --> OccupiedPool["COLORS_OCCUPIED<br/>(assigned colors)"]
    
    Spawn["Object Spawned"] --> AllocColor["Allocate Color<br/>from COLORS_FREE"]
    AllocColor --> IDC["id_c mapping<br/>(id → color)"]
    AllocColor --> CID["c_id mapping<br/>(color → id)"]
    AllocColor --> Move["Move to<br/>COLORS_OCCUPIED"]
    
    Despawn["Object Destroyed"] --> FreeColor["Return Color<br/>to COLORS_FREE"]
    
    IDC -.bijection.-> CID
```

**Instance Color Allocation System**

The `_setup_effect` method dynamically assigns colors:

- Retrieves active objects from `engine.get_objects()`
- Tags each object's origin node with its unique ID
- Sets camera tag state key to `CameraTagStateKey.ID`
- Creates render state for each object with its assigned color
- Maintains consistency between `id_c` and `c_id` mappings

### Color Pool Management

The engine maintains:
- **MAX_COLOR**: Total available colors (typically 16777216 for 24-bit)
- **COLORS_FREE**: Set of unused colors
- **COLORS_OCCUPIED**: Set of currently assigned colors
- **id_c**: Dictionary mapping object ID to color tuple
- **c_id**: Dictionary mapping color tuple to object ID

Sources: [metadrive/component/sensors/instance_camera.py:13-66](), [metadrive/tests/test_sensors/test_instance_cam.py:44-88]()

## MainCamera

`MainCamera` is a special camera used for the main rendering window, providing either chase camera (third-person) or bird's eye (top-down) view modes.

### Key Differences from Other Cameras

Unlike other camera types, `MainCamera`:
- Inherits directly from `BaseSensor` (not `BaseCamera`)
- Renders directly to the main window, not an offscreen buffer
- Supports interactive camera control (mouse, keyboard)
- Provides two distinct viewing modes with smooth transitions

### Camera Modes

```mermaid
graph LR
    MainCamera --> Chase["Chase Mode<br/>(CHASE_TASK_NAME)"]
    MainCamera --> TopDown["Top-Down Mode<br/>(TOP_DOWN_TASK_NAME)"]
    
    Chase --> MouseRotate["Mouse Rotation<br/>(TPP rotate)"]
    Chase --> FollowVehicle["Follow Vehicle<br/>(smooth camera queue)"]
    
    TopDown --> KeyboardMove["Keyboard Movement<br/>(WASD)"]
    TopDown --> WheelZoom["Mouse Wheel Zoom<br/>(height control)"]
    TopDown --> MouseTeleport["Mouse Click<br/>(teleport to position)"]
```

**MainCamera Viewing Modes and Controls**

### Chase Camera Mode

Activated via `track(vehicle)` method:

- **Position**: Behind and above vehicle with configurable distance and height
- **Smooth Following**: Uses queue-based averaging for smooth camera motion
- **Mouse Rotation**: Horizontal camera rotation around vehicle
- **Height Control**: Adjustable via +/- keys or mouse wheel
- **Camera Pitch**: Configurable viewing angle

Key parameters:
- `camera_dist`: Distance behind vehicle
- `camera_height`: Height above vehicle
- `camera_pitch`: Vertical viewing angle
- `camera_smooth`: Enable position smoothing
- `camera_smooth_buffer_size`: Number of frames to average

### Top-Down Mode

Activated via `stop_track()`:

- **Position**: Directly above scene at configurable height
- **Free Movement**: WASD keys for lateral movement
- **Height Control**: Mouse wheel or +/- keys
- **Teleport**: Click terrain to jump camera
- **Rotation**: Optional heading/pitch/roll via `set_bird_view_pos_hpr`

Key parameters:
- `top_down_camera_initial_z`: Initial camera height
- `top_down_camera_initial_x/y`: Initial camera position
- `TOP_DOWN_VIEW_HEIGHT`: Default viewing altitude (120 units)

### CUDA Support

`MainCamera` supports CUDA rendering similar to other cameras:

- Registers main window texture with CUDA
- Uses same map/unmap pattern for GPU access
- Provides `perceive()` method for capturing frames
- Supports `image_on_cuda` configuration option

Sources: [metadrive/engine/core/main_camera.py:29-638](), [metadrive/tests/vis_functionality/vis_rgb_cam.py:6-50]()

## Camera Configuration Summary

When configuring cameras in MetaDrive, use the following pattern:

```python
env_config = {
    # Enable image rendering
    "image_observation": True,
    
    # Define sensors with (Class, width, height) tuples
    "sensors": {
        "rgb": (RGBCamera, 800, 600),
        "depth": (DepthCamera, 640, 480),
        "semantic": (SemanticCamera, 512, 512),
        "instance": (InstanceCamera, 512, 512)
    },
    
    # Specify which sensor provides observations
    "vehicle_config": {
        "image_source": "rgb"  # or any sensor name
    },
    
    # Optional: CUDA acceleration
    "image_on_cuda": True,
    
    # Optional: Display sensor output in UI
    "interface_panel": ["dashboard", "rgb"]
}
```

### Accessing Cameras at Runtime

```python
# Get camera by sensor name
camera = env.engine.get_sensor("rgb")

# Capture image from camera
image = camera.perceive(to_float=True)  # Returns normalized [0, 1]
image_uint8 = camera.perceive(to_float=False)  # Returns [0, 255]

# Get raw CPU array
cpu_array = camera.get_rgb_array_cpu()

# Save image to disk
camera.save_image(vehicle, "output.png")
```

Sources: [documentation/source/sensors.ipynb:64-116](), [metadrive/tests/vis_functionality/vis_rgb_cam.py:6-27](), [metadrive/component/sensors/base_camera.py:100-122]()

---

# Page: Image Observations

# Image Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [documentation/README.md](documentation/README.md)
- [documentation/source/index.rst](documentation/source/index.rst)
- [documentation/source/install.rst](documentation/source/install.rst)
- [documentation/source/obs.ipynb](documentation/source/obs.ipynb)
- [documentation/source/sensors.ipynb](documentation/source/sensors.ipynb)
- [documentation/source/simgen_render.ipynb](documentation/source/simgen_render.ipynb)
- [metadrive/component/sensors/base_camera.py](metadrive/component/sensors/base_camera.py)
- [metadrive/component/sensors/dashboard.py](metadrive/component/sensors/dashboard.py)
- [metadrive/component/sensors/depth_camera.py](metadrive/component/sensors/depth_camera.py)
- [metadrive/component/sensors/instance_camera.py](metadrive/component/sensors/instance_camera.py)
- [metadrive/engine/core/draw.py](metadrive/engine/core/draw.py)
- [metadrive/engine/core/image_buffer.py](metadrive/engine/core/image_buffer.py)
- [metadrive/engine/core/main_camera.py](metadrive/engine/core/main_camera.py)
- [metadrive/examples/point_cloud_lidar.py](metadrive/examples/point_cloud_lidar.py)
- [metadrive/obs/image_obs.py](metadrive/obs/image_obs.py)
- [metadrive/shaders/terrain_depth.frag.glsl](metadrive/shaders/terrain_depth.frag.glsl)
- [metadrive/tests/test_sensors/test_depth_cam.py](metadrive/tests/test_sensors/test_depth_cam.py)
- [metadrive/tests/test_sensors/test_instance_cam.py](metadrive/tests/test_sensors/test_instance_cam.py)
- [metadrive/tests/vis_functionality/vis_depth_cam.py](metadrive/tests/vis_functionality/vis_depth_cam.py)
- [metadrive/utils/utils.py](metadrive/utils/utils.py)

</details>



## Purpose and Scope

This page documents the observation classes that wrap camera sensors to provide image-based observations for RL agents. It covers `ImageObservation` and `ImageStateObservation`, frame stacking mechanisms, observation space definitions, and sensor configuration.

For information about the underlying camera sensors themselves (RGBCamera, DepthCamera, etc.), see [Camera Types](#6.2). For the camera system architecture and rendering pipeline, see [Camera System Architecture](#6.1). For CUDA-accelerated rendering details, see [CUDA Rendering Pipeline](#6.4).

**Sources:** [metadrive/obs/image_obs.py:1-110](), [documentation/source/obs.ipynb:1-343]()

---

## Overview: Image Observation Classes

MetaDrive provides two main observation classes for image-based observations:

| Class | Purpose | Returns |
|-------|---------|---------|
| `ImageObservation` | Pure image observations | Stacked image frames only |
| `ImageStateObservation` | Hybrid observations | Dictionary with `"image"` and `"state"` keys |

Both classes implement frame stacking to provide temporal information to the agent.

**Observation Class Hierarchy**

```mermaid
graph TB
    BaseObservation["BaseObservation<br/>(observation_base.py)"]
    StateObservation["StateObservation<br/>Vehicle state vectors"]
    ImageObservation["ImageObservation<br/>Image frames only"]
    ImageStateObservation["ImageStateObservation<br/>Image + State combined"]
    
    BaseObservation --> StateObservation
    BaseObservation --> ImageObservation
    BaseObservation --> ImageStateObservation
    
    ImageStateObservation -.contains.-> ImageObservation
    ImageStateObservation -.contains.-> StateObservation
```

**Sources:** [metadrive/obs/image_obs.py:17-46](), [metadrive/obs/image_obs.py:48-110]()

---

## ImageObservation Class

The `ImageObservation` class provides stacked image frames as observations. It retrieves images from a specified sensor and maintains a rolling buffer of the most recent frames.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `image_source` | `str` | Sensor name (e.g., `"rgb_camera"`, `"depth_camera"`) |
| `STACK_SIZE` | `int` | Number of frames to stack (default: 3) |
| `norm_pixel` | `bool` | Normalize pixels to [0, 1] if True, else [0, 255] |
| `enable_cuda` | `bool` | Keep images on GPU using CuPy |
| `state` | `np.ndarray` or `cp.ndarray` | Internal buffer for stacked frames |

### Initialization

```python
def __init__(self, config, image_source: str, clip_rgb: bool):
    self.enable_cuda = config["image_on_cuda"]
    self.STACK_SIZE = config["stack_size"]
    self.image_source = image_source
    self.norm_pixel = clip_rgb
    self.state = np.zeros(self.observation_space.shape, 
                          dtype=np.float32 if self.norm_pixel else np.uint8)
    if self.enable_cuda:
        self.state = cp.asarray(self.state)
```

**Sources:** [metadrive/obs/image_obs.py:48-65]()

### Observation Space Calculation

The observation space shape is computed as `(height, width, channels, stack_size)`:

```python
@property
def observation_space(self):
    sensor_cls = self.config["sensors"][self.image_source][0]
    channel = sensor_cls.num_channels if sensor_cls != "MainCamera" else 3
    shape = (self.config["sensors"][self.image_source][2],  # height
             self.config["sensors"][self.image_source][1]) + (channel, self.STACK_SIZE)  # width
    if self.norm_pixel:
        return gym.spaces.Box(-0.0, 1.0, shape=shape, dtype=np.float32)
    else:
        return gym.spaces.Box(0, 255, shape=shape, dtype=np.uint8)
```

**Sources:** [metadrive/obs/image_obs.py:66-78]()

### Frame Stacking Mechanism

```mermaid
graph LR
    subgraph "Frame Stack Buffer (stack_size=3)"
        Frame1["Frame t-2<br/>(oldest)"]
        Frame2["Frame t-1"]
        Frame3["Frame t<br/>(newest)"]
    end
    
    NewFrame["New Frame<br/>from Sensor"]
    
    NewFrame -->|"np.roll(state, -1, axis=-1)"| Frame1
    Frame1 -->|shift| Frame2
    Frame2 -->|shift| Frame3
    Frame3 -->|"state[..., -1] = new_obs"| NewFrame
    
    style NewFrame fill:#f9f9f9
    style Frame3 fill:#f9f9f9
```

The `observe()` method implements frame stacking by rolling the buffer and inserting the new frame:

```python
def observe(self, new_parent_node=None, position=None, hpr=None):
    new_obs = self.engine.get_sensor(self.image_source).perceive(
        self.norm_pixel, new_parent_node, position, hpr
    )
    self.state = cp.roll(self.state, -1, axis=-1) if self.enable_cuda else np.roll(self.state, -1, axis=-1)
    self.state[..., -1] = new_obs
    return self.state
```

**Sources:** [metadrive/obs/image_obs.py:80-88]()

---

## ImageStateObservation Class

`ImageStateObservation` combines image observations with vehicle state vectors, providing both visual and state information to the agent.

### Structure

```mermaid
graph TB
    ImageStateObs["ImageStateObservation<br/>observation_space: Dict"]
    ImgObs["img_obs: ImageObservation<br/>Handles image stacking"]
    StateObs["state_obs: StateObservation<br/>Handles vehicle state"]
    
    ImgDict["Dict['image']<br/>Stacked image frames"]
    StateDict["Dict['state']<br/>Vehicle state vector"]
    
    ImageStateObs --> ImgObs
    ImageStateObs --> StateObs
    
    ImgObs --> ImgDict
    StateObs --> StateDict
```

### Implementation

The class maintains two separate observation objects:

```python
class ImageStateObservation(BaseObservation):
    IMAGE = "image"
    STATE = "state"

    def __init__(self, config):
        super(ImageStateObservation, self).__init__(config)
        self.img_obs = ImageObservation(
            config, 
            config["vehicle_config"]["image_source"], 
            config["norm_pixel"]
        )
        self.state_obs = StateObservation(config)

    @property
    def observation_space(self):
        return gym.spaces.Dict({
            self.IMAGE: self.img_obs.observation_space,
            self.STATE: self.state_obs.observation_space
        })

    def observe(self, vehicle: BaseVehicle):
        return {
            self.IMAGE: self.img_obs.observe(), 
            self.STATE: self.state_obs.observe(vehicle)
        }
```

**Sources:** [metadrive/obs/image_obs.py:17-46]()

---

## Sensor Configuration

To use image observations, three configuration steps are required:

### Configuration Flow

```mermaid
graph TD
    Config["Environment Config"]
    
    Step1["1. Enable Image Buffer<br/>image_observation=True"]
    Step2["2. Define Sensor<br/>sensors={name: (Class, width, height)}"]
    Step3["3. Set Image Source<br/>vehicle_config={'image_source': name}"]
    Step4["4. Optional: Observation Class<br/>agent_observation=ImageStateObservation"]
    
    Config --> Step1
    Step1 --> Step2
    Step2 --> Step3
    Step3 --> Step4
    
    Step1 -.creates.-> ImageBuffer["ImageBuffer<br/>Offscreen rendering"]
    Step2 -.creates.-> Camera["Camera Instance<br/>(RGBCamera, DepthCamera, etc.)"]
    Step3 -.links.-> ImageObs["ImageObservation<br/>Retrieves from sensor"]
```

### Configuration Example

```python
from metadrive.component.sensors.rgb_camera import RGBCamera

config = {
    # Step 1: Enable image buffer
    "image_observation": True,
    
    # Step 2: Define sensors
    "sensors": {
        "rgb_camera": (RGBCamera, 200, 100),  # (Class, width, height)
        "depth_camera": (DepthCamera, 200, 100)
    },
    
    # Step 3: Set image source for vehicle
    "vehicle_config": {
        "image_source": "rgb_camera"
    },
    
    # Step 4: Optional - set observation class
    "agent_observation": ImageStateObservation,
    
    # Additional image options
    "stack_size": 3,          # Number of frames to stack
    "norm_pixel": True,        # Normalize to [0, 1]
    "image_on_cuda": False     # Keep on GPU with CuPy
}
```

**Sources:** [documentation/source/obs.ipynb:79-122](), [metadrive/obs/image_obs.py:54-72]()

### Sensor Name Resolution

The sensor configuration follows this pattern:

| Config Key | Type | Example |
|------------|------|---------|
| `sensors` | `dict` | `{"rgb_camera": (RGBCamera, 200, 100)}` |
| `vehicle_config["image_source"]` | `str` | `"rgb_camera"` |

The `image_source` string must match a key in the `sensors` dictionary. The sensor is accessed via `engine.get_sensor(image_source)`.

**Sources:** [metadrive/obs/image_obs.py:68-78](), [documentation/source/sensors.ipynb:80-117]()

---

## Observation Space Details

### Shape Convention

The observation space shape follows the convention: `(height, width, channels, stack_size)`

| Dimension | Description | Example |
|-----------|-------------|---------|
| `height` | Image height (vertical pixels) | 100 |
| `width` | Image width (horizontal pixels) | 200 |
| `channels` | Color channels | 3 (RGB), 1 (Depth) |
| `stack_size` | Number of stacked frames | 3 |

### Channel Count by Sensor Type

```python
# Determined from sensor class
channel_map = {
    "RGBCamera": 3,
    "DepthCamera": 1,
    "SemanticCamera": 3,
    "InstanceCamera": 3,
    "MainCamera": 3
}
```

**Sources:** [metadrive/obs/image_obs.py:66-78](), [metadrive/component/sensors/base_camera.py:37]()

### Data Type and Range

The observation data type and range depend on `norm_pixel`:

| `norm_pixel` | dtype | Range | Use Case |
|--------------|-------|-------|----------|
| `True` | `np.float32` | [0.0, 1.0] | Neural networks (normalized input) |
| `False` | `np.uint8` | [0, 255] | Direct rendering, debugging |

**Sources:** [metadrive/obs/image_obs.py:62](), [metadrive/obs/image_obs.py:75-78]()

---

## Usage Examples

### Example 1: RGB Camera with ImageStateObservation

```python
from metadrive.envs.metadrive_env import MetaDriveEnv
from metadrive.component.sensors.rgb_camera import RGBCamera

env = MetaDriveEnv({
    "image_observation": True,
    "vehicle_config": {"image_source": "rgb_camera"},
    "sensors": {"rgb_camera": (RGBCamera, 200, 100)},
    "stack_size": 3,
    "norm_pixel": True
})

obs, info = env.reset()
# obs["image"]: shape (100, 200, 3, 3)
# obs["state"]: state vector
```

**Sources:** [documentation/source/obs.ipynb:79-122]()

### Example 2: Multiple Sensors with Custom Observation

```python
from metadrive.obs.observation_base import BaseObservation
import gymnasium as gym

class MultiSensorObservation(BaseObservation):
    def __init__(self, config):
        super().__init__(config)
        self.rgb_obs = ImageObservation(config, "rgb_camera", config["norm_pixel"])
        self.depth_obs = ImageObservation(config, "depth_camera", config["norm_pixel"])
    
    @property
    def observation_space(self):
        return gym.spaces.Dict({
            "rgb": self.rgb_obs.observation_space,
            "depth": self.depth_obs.observation_space
        })
    
    def observe(self, vehicle):
        return {
            "rgb": self.rgb_obs.observe(),
            "depth": self.depth_obs.observe()
        }

env = MetaDriveEnv({
    "image_observation": True,
    "agent_observation": MultiSensorObservation,
    "sensors": {
        "rgb_camera": (RGBCamera, 200, 100),
        "depth_camera": (DepthCamera, 200, 100)
    },
    "vehicle_config": {"image_source": "rgb_camera"},  # Default for ImageObservation
    "stack_size": 1,
    "norm_pixel": False
})
```

**Sources:** [documentation/source/simgen_render.ipynb:100-172]()

### Example 3: Accessing Individual Frames

```python
obs, info = env.reset()

# Get stacked frames: shape (H, W, C, stack_size)
stacked_images = obs["image"]

# Access most recent frame
current_frame = stacked_images[..., -1]  # shape (H, W, C)

# Access oldest frame
oldest_frame = stacked_images[..., 0]

# Access middle frame (if stack_size >= 2)
if stacked_images.shape[-1] >= 2:
    middle_frame = stacked_images[..., 1]
```

**Sources:** [documentation/source/obs.ipynb:109-122](), [metadrive/obs/image_obs.py:86-88]()

---

## CUDA Integration

When `image_on_cuda=True`, images are kept on the GPU as CuPy arrays, avoiding expensive CPU-GPU transfers.

### CUDA Configuration

```python
config = {
    "image_observation": True,
    "image_on_cuda": True,  # Enable CUDA
    "sensors": {"rgb_camera": (RGBCamera, 200, 100)},
    "vehicle_config": {"image_source": "rgb_camera"},
}
```

### CUDA Data Flow

```mermaid
graph LR
    Render["GPU Rendering<br/>(Panda3D)"]
    Texture["OpenGL Texture<br/>(GPU Memory)"]
    CuPyArray["CuPy Array<br/>(GPU Memory)"]
    ObsState["ImageObservation.state<br/>(cp.ndarray)"]
    
    Render --> Texture
    Texture -->|"cudaGraphicsMap"| CuPyArray
    CuPyArray -->|"cp.roll()"| ObsState
    
    style Texture fill:#f9f9f9
    style CuPyArray fill:#f9f9f9
    style ObsState fill:#f9f9f9
```

When CUDA is enabled:
- `self.state` is a `cupy.ndarray` instead of `numpy.ndarray`
- `cp.roll()` is used instead of `np.roll()` for frame shifting
- No CPU-GPU transfer occurs during observation collection

**Sources:** [metadrive/obs/image_obs.py:55-64](), [metadrive/obs/image_obs.py:86]()

For detailed information on the CUDA rendering pipeline, see [CUDA Rendering Pipeline](#6.4).

---

## Reset Behavior

The `reset()` method clears the frame stack by zeroing the buffer:

```python
def reset(self, env, vehicle=None):
    self.state = np.zeros(self.observation_space.shape, dtype=np.float32)
    if self.enable_cuda:
        self.state = cp.asarray(self.state)
```

This ensures that observations after reset do not contain frames from the previous episode. The buffer will be gradually filled with new frames over the first `stack_size` steps.

**Sources:** [metadrive/obs/image_obs.py:93-102]()

---

## Common Configuration Patterns

### Normalized Float Images for Training

```python
config = {
    "image_observation": True,
    "norm_pixel": True,        # [0, 1] range
    "stack_size": 3,
    "image_on_cuda": True,     # Keep on GPU
    "sensors": {"rgb_camera": (RGBCamera, 84, 84)},
    "vehicle_config": {"image_source": "rgb_camera"}
}
```

### Uint8 Images for Visualization

```python
config = {
    "image_observation": True,
    "norm_pixel": False,       # [0, 255] range
    "stack_size": 1,
    "image_on_cuda": False,
    "sensors": {"rgb_camera": (RGBCamera, 800, 600)},
    "vehicle_config": {"image_source": "rgb_camera"}
}
```

### High-Resolution Multi-Stack for Research

```python
config = {
    "image_observation": True,
    "norm_pixel": True,
    "stack_size": 4,           # More temporal info
    "image_on_cuda": True,
    "sensors": {"rgb_camera": (RGBCamera, 256, 256)},
    "vehicle_config": {"image_source": "rgb_camera"}
}
```

**Sources:** [documentation/source/obs.ipynb:79-122](), [metadrive/obs/image_obs.py:54-78]()

---

## Summary

| Aspect | Key Points |
|--------|------------|
| **Classes** | `ImageObservation` (images only), `ImageStateObservation` (images + state) |
| **Frame Stacking** | Rolling buffer with `np.roll()` / `cp.roll()`, shape `(H, W, C, stack_size)` |
| **Configuration** | Three steps: enable buffer, define sensor, set image source |
| **Data Types** | `float32` [0,1] or `uint8` [0,255] based on `norm_pixel` |
| **CUDA** | Optional GPU-only processing with CuPy for 10x speedup |
| **Reset** | Zeros buffer to prevent episode contamination |

**Sources:** [metadrive/obs/image_obs.py:1-110](), [documentation/source/obs.ipynb:1-343]()

---

# Page: CUDA Rendering Pipeline

# CUDA Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [documentation/README.md](documentation/README.md)
- [documentation/source/index.rst](documentation/source/index.rst)
- [documentation/source/install.rst](documentation/source/install.rst)
- [documentation/source/obs.ipynb](documentation/source/obs.ipynb)
- [documentation/source/sensors.ipynb](documentation/source/sensors.ipynb)
- [documentation/source/simgen_render.ipynb](documentation/source/simgen_render.ipynb)
- [metadrive/component/sensors/base_camera.py](metadrive/component/sensors/base_camera.py)
- [metadrive/component/sensors/dashboard.py](metadrive/component/sensors/dashboard.py)
- [metadrive/component/sensors/depth_camera.py](metadrive/component/sensors/depth_camera.py)
- [metadrive/component/sensors/instance_camera.py](metadrive/component/sensors/instance_camera.py)
- [metadrive/engine/core/draw.py](metadrive/engine/core/draw.py)
- [metadrive/engine/core/image_buffer.py](metadrive/engine/core/image_buffer.py)
- [metadrive/engine/core/main_camera.py](metadrive/engine/core/main_camera.py)
- [metadrive/examples/point_cloud_lidar.py](metadrive/examples/point_cloud_lidar.py)
- [metadrive/obs/image_obs.py](metadrive/obs/image_obs.py)
- [metadrive/shaders/terrain_depth.frag.glsl](metadrive/shaders/terrain_depth.frag.glsl)
- [metadrive/tests/test_sensors/test_depth_cam.py](metadrive/tests/test_sensors/test_depth_cam.py)
- [metadrive/tests/test_sensors/test_instance_cam.py](metadrive/tests/test_sensors/test_instance_cam.py)
- [metadrive/tests/vis_functionality/vis_depth_cam.py](metadrive/tests/vis_functionality/vis_depth_cam.py)
- [metadrive/utils/utils.py](metadrive/utils/utils.py)

</details>



## Purpose and Scope

The CUDA Rendering Pipeline enables GPU-accelerated image observation collection by keeping rendered images in GPU memory and providing direct access through CuPy arrays. This eliminates the CPU-GPU transfer bottleneck that occurs when using standard CPU-based image retrieval, achieving up to **10x faster** image-based data sampling for RL training.

This page documents the CUDA interoperability layer, texture registration, memory mapping, and usage patterns. For general camera setup and types, see [Camera System Architecture](#6.1) and [Camera Types](#6.2). For observation classes that consume CUDA images, see [Image Observations](#6.3).

**Sources:** [documentation/source/install.rst:78-79](), [README.md:38-39]()

## Overview

The CUDA rendering pipeline provides zero-copy access to rendered images by:

1. **OpenGL Texture Creation**: Rendering to OpenGL textures in Panda3D's graphics buffer
2. **CUDA Registration**: Registering OpenGL textures as CUDA graphics resources
3. **Memory Mapping**: Mapping graphics resources to obtain GPU memory pointers
4. **CuPy Array Access**: Wrapping GPU memory as CuPy arrays for direct consumption by PyTorch/TensorFlow
5. **Automatic Cleanup**: Context managers and callbacks ensure proper resource lifecycle

Without CUDA, images are retrieved via `getScreenshot()` which copies from GPU to CPU. With CUDA enabled, images remain in GPU memory and can be directly accessed by deep learning frameworks that support CUDA tensors.

**Sources:** [metadrive/component/sensors/base_camera.py:25-29](), [documentation/source/install.rst:76-88]()

## System Architecture

```mermaid
graph TB
    subgraph "Configuration"
        Config["env_config"]
        ImageOnCuda["image_on_cuda: True"]
        Sensors["sensors: dict"]
    end
    
    subgraph "Camera Creation"
        BaseCamera["BaseCamera.__init__"]
        EnableCuda["_enable_cuda flag"]
        MakeCudaTexture["_make_cuda_texture()"]
    end
    
    subgraph "OpenGL Rendering"
        ImageBuffer["ImageBuffer"]
        Panda3DBuffer["Panda3D FrameBuffer"]
        GLTexture["OpenGL Texture"]
    end
    
    subgraph "CUDA Interop Layer"
        Register["register()"]
        CudaGraphicsResource["cudaGraphicsGLRegisterImage"]
        TextureID["OpenGL texture ID"]
    end
    
    subgraph "Memory Access"
        Map["map()"]
        CudaMemPtr["cudaMalloc GPU pointer"]
        CuPyArray["CuPy ndarray"]
        Unmap["unmap()"]
    end
    
    subgraph "Usage"
        Callback["DisplayRegion callback"]
        ContextManager["with camera as array"]
        PerceiveCall["camera.perceive()"]
        ImageObs["ImageObservation"]
    end
    
    Config --> ImageOnCuda
    Config --> Sensors
    ImageOnCuda --> EnableCuda
    EnableCuda --> BaseCamera
    BaseCamera --> MakeCudaTexture
    
    MakeCudaTexture --> ImageBuffer
    ImageBuffer --> Panda3DBuffer
    Panda3DBuffer --> GLTexture
    
    GLTexture --> TextureID
    TextureID --> Register
    Register --> CudaGraphicsResource
    
    CudaGraphicsResource --> Map
    Map --> CudaMemPtr
    CudaMemPtr --> CuPyArray
    CuPyArray --> Unmap
    
    Callback --> ContextManager
    ContextManager --> Map
    ContextManager --> Unmap
    PerceiveCall --> CuPyArray
    CuPyArray --> ImageObs
```

**Sources:** [metadrive/component/sensors/base_camera.py:39-88](), [metadrive/engine/core/main_camera.py:120-159]()

## CUDA Registration and Lifecycle

The CUDA rendering pipeline follows a strict lifecycle managed through registration, mapping, and context managers.

```mermaid
stateDiagram-v2
    [*] --> Unregistered: __init__ with cuda=True
    Unregistered --> TexturePrepared: texture_context_future.result()
    TexturePrepared --> Registered: register()
    Registered --> Mapped: map()
    Mapped --> CuPyAccess: __enter__
    CuPyAccess --> Mapped: __exit__
    Mapped --> Registered: unmap()
    Registered --> Mapped: map() again
    Registered --> Unregistered: unregister()
    Unregistered --> [*]: destroy()
```

### Registration Phase

Registration connects an OpenGL texture to CUDA's graphics subsystem:

| Function | Purpose | CUDA API Used |
|----------|---------|---------------|
| `_make_cuda_texture()` | Create Panda3D Texture and add to buffer | `buffer.addRenderTexture()` |
| `register()` | Register OpenGL texture with CUDA | `cudaGraphicsGLRegisterImage()` |
| `unregister()` | Release CUDA graphics resource | `cudaGraphicsUnregisterResource()` |

The registration process at [metadrive/component/sensors/base_camera.py:280-290]():

1. Wait for texture context to be ready via `texture_context_future.done()`
2. Extract native OpenGL texture ID: `getNativeId()`
3. Call `cudaGraphicsGLRegisterImage()` with `GL_TEXTURE_2D` and read-only flags
4. Store resulting `cuda_graphics_resource` handle

**Sources:** [metadrive/component/sensors/base_camera.py:89-95](), [metadrive/component/sensors/base_camera.py:280-290]()

### Mapping Phase

Mapping provides access to the underlying GPU memory:

| Function | Purpose | Memory Operations |
|----------|---------|-------------------|
| `map()` | Lock graphics resource and get GPU pointer | `cudaGraphicsMapResources()`, `cudaGraphicsSubResourceGetMappedArray()`, `cudaMemcpy2DFromArray()` |
| `unmap()` | Release lock on graphics resource | `cudaGraphicsUnmapResources()` |

The mapping workflow at [metadrive/component/sensors/base_camera.py:300-324]():

1. **Map Resource**: Call `cudaGraphicsMapResources()` to lock the texture
2. **Get Array Handle**: Call `cudaGraphicsSubResourceGetMappedArray()` to obtain CUDA array
3. **Query Array Info**: Call `cudaArrayGetInfo()` to get dimensions and format
4. **Allocate Linear Memory**: One-time `cudaMalloc()` for a linear memory buffer
5. **Copy Data**: Use `cudaMemcpy2DFromArray()` to copy from CUDA array to linear buffer (device-to-device)
6. **Wrap as CuPy**: Create `cp.cuda.MemoryPointer` wrapping the linear buffer
7. **Create ndarray**: Return `cp.ndarray` with proper shape and strides

**Why the extra copy?** CUDA arrays are optimized for texture sampling but not for direct array access. The copy to linear memory enables efficient numpy-like indexing.

**Sources:** [metadrive/component/sensors/base_camera.py:300-324](), [metadrive/component/sensors/base_camera.py:326-332]()

## Context Manager Pattern

The camera implements Python's context manager protocol for automatic map/unmap:

```mermaid
sequenceDiagram
    participant User
    participant Camera
    participant CUDA
    participant CuPy
    
    User->>Camera: with camera as array
    Camera->>Camera: __enter__()
    Camera->>Camera: map()
    Camera->>CUDA: cudaGraphicsMapResources()
    CUDA-->>Camera: mapped resource
    Camera->>CUDA: cudaMemcpy2DFromArray()
    CUDA-->>Camera: GPU pointer
    Camera->>CuPy: create ndarray
    CuPy-->>Camera: cuda_array
    Camera-->>User: array (CuPy ndarray)
    
    Note over User: Use array for processing
    
    User->>Camera: exit context
    Camera->>Camera: __exit__()
    Camera->>Camera: unmap()
    Camera->>CUDA: cudaGraphicsUnmapResources()
    CUDA-->>Camera: unmapped
```

At [metadrive/component/sensors/base_camera.py:273-278](), the context manager ensures resources are properly released even if exceptions occur:

```python
def __enter__(self):
    return self.map()

def __exit__(self, exc_type, exc_value, trace):
    self.unmap()
    return False
```

**Sources:** [metadrive/component/sensors/base_camera.py:273-278](), [metadrive/component/sensors/base_camera.py:244-253]()

## Display Region Callback Integration

The rendering pipeline uses Panda3D's `DisplayRegionDrawCallback` to automatically update CUDA buffers after each frame:

At [metadrive/component/sensors/base_camera.py:69-81]():

```python
def _callback_func(cbdata: DisplayRegionDrawCallbackData):
    cbdata.upcall()
    if not self.registered and self.texture_context_future.done():
        self.register()
    if self.registered:
        with self as array:
            self.cuda_rendered_result = array
```

The callback:
1. **Calls `upcall()`** to execute normal rendering
2. **Registers on first ready frame** when texture context is prepared
3. **Maps and captures** the rendered result using context manager
4. **Stores in `cuda_rendered_result`** for later retrieval

This happens automatically every frame, so `perceive()` can immediately return the latest CUDA-backed image.

**Sources:** [metadrive/component/sensors/base_camera.py:69-81](), [metadrive/engine/core/main_camera.py:141-148]()

## Image Retrieval in perceive()

When CUDA is enabled, `perceive()` returns the pre-captured CUDA result instead of calling `getScreenshot()`:

At [metadrive/component/sensors/base_camera.py:195-199]():

```python
if self.enable_cuda:
    assert self.cuda_rendered_result is not None
    ret = self.cuda_rendered_result[..., :self.num_channels][..., ::-1][::-1]
else:
    ret = self.get_rgb_array_cpu()
```

The indexing operations:
- `[..., :self.num_channels]`: Select RGB channels (discard alpha)
- `[..., ::-1]`: Reverse channel order (RGBA → BGR or vice versa)
- `[::-1]`: Flip vertically (OpenGL convention vs image convention)

**MainCamera** follows the same pattern at [metadrive/engine/core/main_camera.py:508-516]().

**Sources:** [metadrive/component/sensors/base_camera.py:195-206](), [metadrive/engine/core/main_camera.py:507-527]()

## ImageObservation CUDA Integration

The `ImageObservation` class wraps camera images with frame stacking. When CUDA is enabled, it uses CuPy arrays internally:

At [metadrive/obs/image_obs.py:54-64]():

```python
def __init__(self, config, image_source: str, clip_rgb: bool):
    self.enable_cuda = config["image_on_cuda"]
    if self.enable_cuda:
        assert _cuda_enable, "CuPy is not enabled..."
    ...
    self.state = np.zeros(self.observation_space.shape, dtype=...)
    if self.enable_cuda:
        self.state = cp.asarray(self.state)
```

Frame stacking with CUDA at [metadrive/obs/image_obs.py:85-88]():

```python
def observe(self, new_parent_node=None, position=None, hpr=None):
    new_obs = self.engine.get_sensor(self.image_source).perceive(...)
    self.state = cp.roll(self.state, -1, axis=-1) if self.enable_cuda else np.roll(...)
    self.state[..., -1] = new_obs
    return self.state
```

CuPy's `roll()` and array assignment operations happen entirely on GPU, maintaining zero-copy efficiency throughout the observation pipeline.

**Sources:** [metadrive/obs/image_obs.py:54-64](), [metadrive/obs/image_obs.py:80-88]()

## Configuration and Requirements

### Installation Requirements

From [documentation/source/install.rst:81-95]():

| Requirement | Version | Purpose |
|-------------|---------|---------|
| CUDA Runtime | ≥ 12.0 | CUDA API support |
| Platform | Windows or Linux | OpenGL-CUDA interop |
| CuPy | `cupy-cuda11x` or `cupy-cuda12x` | GPU array library |
| CUDA Python | From conda-forge | Python CUDA bindings |
| OpenGL | ≥ 4.3 | Compute shader support (for DepthCamera) |

Installation commands:
```bash
pip install -e .[cuda]
conda install pytorch==1.12.1 cudatoolkit=11.6 -c pytorch
pip install cupy-cuda11x
conda install -c nvidia cuda-python
```

### Environment Configuration

Enable CUDA rendering in environment config:

```python
config = {
    "image_observation": True,      # Enable offscreen rendering
    "image_on_cuda": True,          # Enable CUDA pipeline
    "sensors": {
        "rgb_camera": (RGBCamera, 800, 600),
    },
    "vehicle_config": {
        "image_source": "rgb_camera"
    }
}
```

The `image_on_cuda` flag propagates through:
1. `BaseCamera.__init__(need_cuda=...)` at [metadrive/component/sensors/base_camera.py:39]()
2. `MainCamera` constructor at [metadrive/engine/core/main_camera.py:121]()
3. `ImageObservation` at [metadrive/obs/image_obs.py:55]()

**Sources:** [documentation/source/install.rst:81-104](), [metadrive/component/sensors/base_camera.py:39-43](), [metadrive/obs/image_obs.py:54-57]()

## Performance Benefits

The CUDA pipeline provides significant performance improvements for image-based RL training:

### Benchmark Results

From [documentation/source/install.rst:78-79]():
- **10x faster** image-based data sampling
- **Zero CPU-GPU transfers** during training loop
- **Direct tensor creation** in PyTorch/TensorFlow without copying

### Bottleneck Elimination

| Without CUDA | With CUDA |
|--------------|-----------|
| Render to GPU texture | Render to GPU texture |
| `getScreenshot()` copies to CPU | Register texture with CUDA |
| Create numpy array (CPU memory) | Map to get GPU pointer |
| Convert to torch.Tensor | Create CuPy array (GPU memory) |
| `.cuda()` copies back to GPU | Convert to torch.Tensor (no copy) |
| **Total: 2 GPU↔CPU transfers** | **Total: 0 GPU↔CPU transfers** |

The standard CPU path at [metadrive/engine/core/image_buffer.py:101-110]():
```python
def get_rgb_array_cpu():
    origin_img = self.buffer.getDisplayRegion(1).getScreenshot()
    img = np.frombuffer(origin_img.getRamImage().getData(), dtype=np.uint8)
    # Data is now in CPU memory
```

### Training Loop Impact

For a typical RL training loop collecting 2048 steps with 84×84 RGB images:
- **Without CUDA**: `2048 × (84×84×3) × 2 = ~103 MB` transferred per rollout
- **With CUDA**: `0 MB` transferred, data stays in GPU memory

This becomes critical when using multiple cameras or higher resolutions.

**Sources:** [documentation/source/install.rst:78-79](), [metadrive/engine/core/image_buffer.py:101-110](), [metadrive/component/sensors/base_camera.py:195-206]()

## Special Case: DepthCamera

The `DepthCamera` has additional CUDA support for compute shader-based depth processing:

At [metadrive/component/sensors/depth_camera.py:19-28]():
```python
def __init__(self, width, height, engine, *, cuda=False):
    self.BUFFER_W, self.BUFFER_H = width, height
    super(DepthCamera, self).__init__(engine, cuda)
    if self.enable_cuda:
        self.shader_local_size = (16, 16)
        self.engine.taskMgr.add(self._dispatch_compute)
```

The depth camera workflow:
1. Render depth values to `depth_tex` (floating-point texture)
2. **Compute Shader**: At [metadrive/component/sensors/depth_camera.py:108-117](), process depth values with GLSL compute shader
3. Store result in `output_tex` (8-bit RGBA)
4. Register `output_tex` (not `depth_tex`) with CUDA at [metadrive/component/sensors/depth_camera.py:193-194]()

This allows depth normalization and format conversion to happen on GPU before CUDA access.

**Sources:** [metadrive/component/sensors/depth_camera.py:14-28](), [metadrive/component/sensors/depth_camera.py:108-117](), [metadrive/component/sensors/depth_camera.py:193-194]()

## Memory Management and Cleanup

Proper resource cleanup is critical to prevent memory leaks:

### Cleanup Hierarchy

```mermaid
graph TD
    EnvClose["env.close()"]
    CameraDestroy["camera.destroy()"]
    CheckRegistered["if registered"]
    Unregister["unregister()"]
    UnmapFirst["unmap() if mapped"]
    CudaUnregister["cudaGraphicsUnregisterResource"]
    ClearCallback["clearDrawCallback()"]
    BufferDestroy["ImageBuffer.destroy()"]
    
    EnvClose --> CameraDestroy
    CameraDestroy --> CheckRegistered
    CheckRegistered --> Unregister
    Unregister --> UnmapFirst
    UnmapFirst --> CudaUnregister
    CudaUnregister --> ClearCallback
    ClearCallback --> BufferDestroy
```

At [metadrive/component/sensors/base_camera.py:217-220]():
```python
def destroy(self):
    if self.registered:
        self.unregister()
    ImageBuffer.destroy(self)
```

At [metadrive/component/sensors/base_camera.py:292-298]():
```python
def unregister(self):
    if self.registered:
        self.unmap()
        self.cuda_graphics_resource = check_cudart_err(
            cudart.cudaGraphicsUnregisterResource(self.cuda_graphics_resource)
        )
        self.cam.node().getDisplayRegion(0).clearDrawCallback()
```

The `__del__` method at [metadrive/component/sensors/base_camera.py:235-238]() provides backup cleanup, though explicit `destroy()` is preferred.

**Sources:** [metadrive/component/sensors/base_camera.py:217-220](), [metadrive/component/sensors/base_camera.py:292-298](), [metadrive/component/sensors/base_camera.py:235-238]()

## Error Handling

The `check_cudart_err()` utility wraps all CUDA API calls for proper error checking:

At [metadrive/utils/cuda.py]() (referenced at [metadrive/component/sensors/base_camera.py:8](), [metadrive/engine/core/main_camera.py:14]()):

```python
def check_cudart_err(result):
    if isinstance(result, tuple):
        err, res = result
        if err != cudart.cudaSuccess:
            raise RuntimeError(f"CUDA error: {err}")
        return res
    return result
```

This ensures CUDA failures are immediately detected and reported with clear error messages.

**Common CUDA errors:**
- **Not registered**: Calling `map()` before `register()` completes
- **Already mapped**: Calling `map()` twice without `unmap()`
- **Context lost**: OpenGL context destroyed before CUDA cleanup

**Sources:** [metadrive/component/sensors/base_camera.py:8](), [metadrive/component/sensors/base_camera.py:285](), [metadrive/component/sensors/base_camera.py:305]()

## Implementation Reference

### Key Properties

| Property | Type | Purpose |
|----------|------|---------|
| `enable_cuda` | `bool` | Whether CUDA pipeline is active |
| `cuda_texture` | `Texture` | Panda3D texture registered with CUDA |
| `cuda_graphics_resource` | CUDA handle | Result of `cudaGraphicsGLRegisterImage` |
| `cuda_texture_identifier` | `int` | OpenGL texture ID |
| `_cuda_buffer` | `cp.cuda.MemoryPointer` | Pointer to GPU linear memory |
| `cuda_rendered_result` | `cp.ndarray` | Latest captured frame |
| `new_cuda_mem_ptr` | CUDA pointer | Raw CUDA malloc result |

### Key Methods

| Method | Returns | Purpose |
|--------|---------|---------|
| `register()` | `cuda_graphics_resource` | Connect OpenGL texture to CUDA |
| `unregister()` | `None` | Release CUDA graphics resource |
| `map(stream=0)` | `cp.ndarray` | Lock resource and return GPU array |
| `unmap(stream=None)` | `self` | Unlock resource |
| `__enter__()` | `cp.ndarray` | Context manager entry (calls map) |
| `__exit__()` | `bool` | Context manager exit (calls unmap) |

### Properties and State Checks

At [metadrive/component/sensors/base_camera.py:244-271]():

```python
@property
def registered(self):
    return self.cuda_graphics_resource is not None

@property  
def mapped(self):
    return self._cuda_buffer is not None

@property
def cuda_array(self):
    assert self.mapped
    return cp.ndarray(
        shape=(self.cuda_shape[1], self.cuda_shape[0], 4),
        dtype=self.cuda_dtype,
        memptr=self._cuda_buffer
    )
```

**Sources:** [metadrive/component/sensors/base_camera.py:244-271](), [metadrive/component/sensors/base_camera.py:280-332]()

## Usage Example

Complete example from [documentation/source/simgen_render.ipynb:190-252]():

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.component.sensors.rgb_camera import RGBCamera

env = ScenarioEnv({
    "image_observation": True,      # Enable image rendering
    "image_on_cuda": True,          # Enable CUDA pipeline
    "sensors": {
        "rgb_camera": (RGBCamera, 800, 450),
    },
    "vehicle_config": {"image_source": "rgb_camera"},
})

obs, info = env.reset()

for step in range(100):
    obs, reward, terminated, truncated, info = env.step([1.0, 0.0])
    # obs is a CuPy array if CUDA is enabled
    image = obs["image"][..., -1]  # Get latest frame
    # Convert to torch tensor without CPU copy:
    # torch_tensor = torch.as_tensor(image, device='cuda')
    
env.close()
```

The observation returned is a CuPy array when CUDA is enabled, which can be directly converted to PyTorch/TensorFlow CUDA tensors without copying.

**Sources:** [documentation/source/simgen_render.ipynb:190-252](), [documentation/source/obs.ipynb:79-122]()

---

# Page: Top-Down Observations

# Top-Down Observations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/engine/core/manual_controller.py](metadrive/engine/core/manual_controller.py)
- [metadrive/manager/agent_manager.py](metadrive/manager/agent_manager.py)
- [metadrive/manager/scenario_traffic_manager.py](metadrive/manager/scenario_traffic_manager.py)
- [metadrive/obs/top_down_obs.py](metadrive/obs/top_down_obs.py)
- [metadrive/obs/top_down_obs_impl.py](metadrive/obs/top_down_obs_impl.py)
- [metadrive/obs/top_down_obs_multi_channel.py](metadrive/obs/top_down_obs_multi_channel.py)
- [metadrive/policy/manual_control_policy.py](metadrive/policy/manual_control_policy.py)
- [metadrive/policy/replay_policy.py](metadrive/policy/replay_policy.py)
- [metadrive/scenario/parse_object_state.py](metadrive/scenario/parse_object_state.py)
- [metadrive/utils/draw_top_down_map.py](metadrive/utils/draw_top_down_map.py)

</details>



## Purpose and Scope

This document describes the top-down observation system in MetaDrive, which provides 2D bird's-eye view renderings of the simulation using Pygame. These observations offer an alternative to 3D camera-based observations (see [Camera System Architecture](#6.1) and [Image Observations](#6.3)) by rendering the scene from above with ego vehicle always centered and oriented upward.

Top-down observations are particularly useful for:
- Navigation tasks where spatial awareness is critical
- Debugging and visualization of agent behavior
- Lightweight observation representations for reinforcement learning
- Multi-channel semantic representations of the driving scene

## System Architecture

The top-down observation system consists of three main layers: coordinate transformation, rendering, and observation generation.

```mermaid
graph TB
    subgraph "Observation Classes"
        TopDownObs["TopDownObservation<br/>Single-channel RGB"]
        TopDownMulti["TopDownMultiChannel<br/>Multi-channel semantic"]
    end
    
    subgraph "Coordinate System"
        WorldSurface["WorldSurface<br/>pos2pix(), pix()<br/>Coordinate conversion"]
        ObsWindow["ObservationWindow<br/>Crop & Rotate<br/>Ego-centric view"]
        ObsWindowMulti["ObservationWindowMultiChannel<br/>Multi-canvas management"]
    end
    
    subgraph "Rendering Components"
        ObjectGraphics["ObjectGraphics<br/>display()<br/>Vehicle rendering"]
        LaneGraphics["LaneGraphics<br/>display()<br/>Lane/road rendering"]
    end
    
    subgraph "Canvas Layers"
        CanvasBackground["canvas_background<br/>Static map"]
        CanvasRuntime["canvas_runtime<br/>Dynamic objects"]
        CanvasNavigation["canvas_navigation<br/>Route overlay"]
        CanvasPastPos["canvas_past_pos<br/>Trajectory history"]
    end
    
    subgraph "Data Sources"
        RoadNetwork["RoadNetwork<br/>Lane geometry"]
        Vehicles["BaseVehicle objects<br/>Position/heading"]
        Navigation["Navigation module<br/>Checkpoints"]
    end
    
    TopDownObs --> ObsWindow
    TopDownMulti --> ObsWindowMulti
    
    ObsWindow --> WorldSurface
    ObsWindowMulti --> ObsWindow
    
    WorldSurface --> ObjectGraphics
    WorldSurface --> LaneGraphics
    
    ObjectGraphics --> CanvasRuntime
    LaneGraphics --> CanvasBackground
    
    RoadNetwork --> LaneGraphics
    Vehicles --> ObjectGraphics
    Navigation --> CanvasNavigation
    
    CanvasBackground -.layer.-> ObsWindow
    CanvasRuntime -.layer.-> ObsWindow
    
    CanvasBackground -.layer.-> ObsWindowMulti
    CanvasRuntime -.layer.-> ObsWindowMulti
    CanvasNavigation -.layer.-> ObsWindowMulti
    CanvasPastPos -.layer.-> ObsWindowMulti
```

**Sources:** [metadrive/obs/top_down_obs.py:1-236](), [metadrive/obs/top_down_obs_impl.py:1-525](), [metadrive/obs/top_down_obs_multi_channel.py:1-308]()

## WorldSurface: Coordinate Transformation

`WorldSurface` is a specialized Pygame surface that maintains a coordinate system mapping between world coordinates (meters) and pixel coordinates. It inherits from `pygame.Surface` and adds scaling and translation capabilities.

### Key Properties

| Property | Type | Description |
|----------|------|-------------|
| `origin` | `np.ndarray` | World position of the top-left corner |
| `scaling` | `float` | Conversion factor: meters → pixels |
| `centering_position` | `[float, float]` | Relative position for centering (default `[0.5, 0.5]`) |
| `raw_size` | `Tuple[int, int]` | Surface dimensions in pixels |

### Core Methods

**`pix(length: float) -> int`** - Converts a world distance (meters) to pixels:
```
pixels = ceil(length * scaling)
```

**`pos2pix(x: float, y: float) -> Tuple[int, int]`** - Converts world coordinates to pixel coordinates with coordinate system flip (right-handed to left-handed):
```
pixel_x = pix(x - origin[0])
pixel_y = raw_size[1] - pix(y - origin[1])  # Flip Y-axis
```

**`move_display_window_to(position: PositionType)`** - Sets the origin to center on a world position:
```
origin = position - [centering_position[0] * width / scaling,
                     centering_position[1] * height / scaling]
```

**Sources:** [metadrive/obs/top_down_obs_impl.py:99-201]()

## ObservationWindow: Ego-Centric Cropping

`ObservationWindow` handles the extraction of an ego-centric view from the world canvas. It crops a region around the ego vehicle and rotates it so the vehicle always faces upward.

### Configuration

| Parameter | Description | Typical Value |
|-----------|-------------|---------------|
| `max_range` | Maximum detection radius (meters) | `(50, 50)` |
| `resolution` | Output image size (pixels) | `(200, 200)` |

### Rendering Pipeline

```mermaid
graph LR
    FullCanvas["Full WorldSurface<br/>~2000x2000 px"]
    Crop["canvas_rotate<br/>Cropped region"]
    Rotate["Rotated surface<br/>pygame.transform.rotozoom"]
    Final["canvas_display<br/>Final observation"]
    
    FullCanvas -->|"_blit()<br/>Extract receptive field"| Crop
    Crop -->|"_rotate()<br/>Align ego heading"| Rotate
    Rotate -->|"_crop()<br/>Resize to resolution"| Final
```

### Processing Steps

1. **Blit (`_blit`)**: Extract a square region around ego vehicle position with size `receptive_field_double = (pix(max_range * sqrt(2))) * 2`
2. **Rotate (`_rotate`)**: Apply rotation `rotation = rad2deg(heading) + 90` to align ego upward
3. **Crop (`_crop`)**: Extract center region matching `resolution` from rotated canvas

**Sources:** [metadrive/obs/top_down_obs_impl.py:19-97]()

## ObservationWindowMultiChannel

For multi-channel observations, `ObservationWindowMultiChannel` manages separate `ObservationWindow` instances for different semantic channels:

| Channel | Resolution | Purpose |
|---------|------------|---------|
| `road_network` | `2x resolution` | Static road geometry |
| `traffic_flow` | `resolution` | Dynamic vehicles |
| `target_vehicle` | `resolution` | Ego vehicle (unused) |
| `past_pos` | `resolution` | Historical positions |

Each channel is rendered independently and then composed to create the final multi-channel observation.

**Sources:** [metadrive/obs/top_down_obs_impl.py:461-525]()

## Rendering Graphics

### ObjectGraphics

Renders vehicles and traffic participants as colored rotated rectangles.

**`display(object, surface, color, heading, label=False)`** method:

1. Check visibility: `surface.is_visible(object.position)`
2. Compute pixel dimensions: `w = surface.pix(object.WIDTH)`, `h = surface.pix(object.LENGTH)`
3. Create corner vertices: `[(-h/2, -w/2), (-h/2, w/2), (h/2, w/2), (h/2, -w/2)]`
4. Rotate by heading angle: `angle = -rad2deg(heading)`
5. Draw polygon: `pygame.draw.polygon(surface, color, box_rotate)`

**Color Coding:**
- `GREEN (50, 200, 0)`: Ego vehicle
- `BLUE (100, 200, 255)`: Traffic vehicles
- `RED (255, 100, 100)`: Crashed vehicles

**Sources:** [metadrive/obs/top_down_obs_impl.py:203-264]()

### LaneGraphics

Renders road lanes with different line types and colors.

**Line Types:**
- `PGLineType.BROKEN`: Dashed lines (passing allowed)
- `PGLineType.CONTINUOUS`: Solid lines (no passing)
- `PGLineType.SIDE`: Road boundaries
- `PGLineType.GUARDRAIL`: Safety barriers

**Rendering Methods:**

| Method | Use Case | Implementation |
|--------|----------|----------------|
| `striped_line()` | Broken lane lines | Multiple short segments with gaps |
| `continuous_line()` | Solid lane lines | Single long line |
| `continuous_curve()` | Circular lanes | Approximated with short segments |
| `draw_drivable_area()` | Navigation overlay | Filled polygon per lane segment |

**Color Coding:**
- Yellow `(255, 175, 35)`: No-passing zone markers
- Gray `(95, 95, 95)`: Road boundaries
- White `(175, 175, 175)`: Standard lane lines

**Sources:** [metadrive/obs/top_down_obs_impl.py:266-459]()

## TopDownObservation: Single-Channel Implementation

`TopDownObservation` provides a basic RGB bird's-eye view of the scene.

### Initialization

```mermaid
graph TB
    Init["__init__()<br/>resolution, max_distance"]
    InitCanvas["init_canvas()<br/>Create WorldSurface"]
    InitWindow["init_obs_window()<br/>Create ObservationWindow"]
    PygameInit["pygame.init()<br/>Setup display"]
    
    Init --> PygameInit
    Init --> InitCanvas
    Init --> InitWindow
    
    InitCanvas --> CanvasBackground["canvas_background<br/>MAP_RESOLUTION"]
    InitCanvas --> CanvasRuntime["canvas_runtime<br/>MAP_RESOLUTION"]
    
    InitWindow --> ObsWin["obs_window<br/>max_range, resolution"]
```

**Key Configuration:**
- `RESOLUTION = (200, 200)`: Default observation size
- `MAP_RESOLUTION = (2000, 2000)`: Full canvas size
- `max_distance = 50`: Detection radius (meters)

### Reset Process

**`reset(env, vehicle)`** rebuilds the map canvas:

1. Get road network from `env.current_map.road_network`
2. Compute bounding box: `b_box = road_network.get_bounding_box()`
3. Calculate scaling: `scaling = MAP_RESOLUTION[1] / (max_len + 20) - 0.1`
4. Set centering position: `centering_pos = ((b_box[0] + b_box[1])/2, (b_box[2] + b_box[3])/2)`
5. Render static lanes: Iterate through road network graph and call `LaneGraphics.display()`
6. Initialize observation window: `obs_window.reset(canvas_runtime)`

**Sources:** [metadrive/obs/top_down_obs.py:77-147]()

### Rendering Loop

**`draw_scene()`** updates dynamic content each frame:

1. Get ego vehicle: `vehicle = engine.agents[DEFAULT_AGENT]`
2. Convert position to pixels: `pos = canvas_runtime.pos2pix(*vehicle.position)`
3. Set clipping region: `canvas_runtime.set_clip((pos[0] - clip_size[0]/2, ...))`
4. Clear and blit background: `canvas_runtime.fill(COLOR_BLACK)`, `canvas_runtime.blit(canvas_background, (0,0))`
5. Draw ego vehicle: `ObjectGraphics.display(vehicle, canvas_runtime, heading, ObjectGraphics.GREEN)`
6. Draw traffic: Loop through `engine.traffic_manager.vehicles` and call `ObjectGraphics.display()`
7. Apply ego-centric transformation: `obs_window.render(canvas_runtime, pos, vehicle.heading_theta)`

**Sources:** [metadrive/obs/top_down_obs.py:148-175]()

### Observation Output

**`observe(vehicle)`** produces the final numpy array:

```python
surface = self.get_observation_window()
img = pygame.surfarray.array3d(surface)  # Shape: (width, height, 3)
img = np.transpose(img, (1, 0, 2))       # Shape: (height, width, 3)
if norm_pixel:
    img = img.astype(np.float32) / 255   # Normalize to [0, 1]
else:
    img = img.astype(np.uint8)           # Keep as [0, 255]
```

**Observation Space:** `gym.spaces.Box(0, 255, shape=(200, 200, 3), dtype=np.uint8)` or `Box(0.0, 1.0, shape=(200, 200, 3), dtype=np.float32)` if normalized.

**Sources:** [metadrive/obs/top_down_obs.py:222-231]()

## TopDownMultiChannel: Semantic Channels

`TopDownMultiChannel` extends `TopDownObservation` to provide multi-channel semantic representations with temporal information.

### Channel Configuration

The observation consists of multiple grayscale channels stacked along the depth dimension:

```mermaid
graph TB
    subgraph "Static Channels"
        RoadNet["road_network<br/>2x resolution<br/>Lane geometry"]
        PastPos["past_pos<br/>Historical trajectory"]
    end
    
    subgraph "Dynamic Channels (Frame Stack)"
        Traffic1["traffic_flow[t]<br/>Current frame"]
        Traffic2["traffic_flow[t-skip]"]
        Traffic3["traffic_flow[t-2*skip]"]
        Traffic4["traffic_flow[t-...]"]
    end
    
    Output["Final Observation<br/>Shape: (H, W, 2+frame_stack)"]
    
    RoadNet --> Output
    PastPos --> Output
    Traffic1 --> Output
    Traffic2 --> Output
    Traffic3 --> Output
    Traffic4 --> Output
```

**Parameters:**
- `frame_stack = 5`: Number of traffic flow frames to stack
- `frame_skip = 5`: Temporal stride between stacked frames
- `post_stack = 5`: Number of historical positions to track

### Canvas Initialization

`TopDownMultiChannel.init_canvas()` creates separate surfaces for each semantic layer:

| Canvas | Type | Size | Purpose |
|--------|------|------|---------|
| `canvas_background` | `WorldSurface` | `MAP_RESOLUTION` | Unused base layer |
| `canvas_road_network` | `WorldSurface` | `MAP_RESOLUTION` | Static lane geometry |
| `canvas_navigation` | `WorldSurface` | `MAP_RESOLUTION` | Planned route (unused in final obs) |
| `canvas_runtime` | `WorldSurface` | `MAP_RESOLUTION` | Dynamic traffic vehicles |
| `canvas_ego` | `WorldSurface` | `MAP_RESOLUTION` | Ego vehicle (unused in final obs) |
| `canvas_past_pos` | `pygame.Surface` | `resolution` | Local trajectory history |

**Sources:** [metadrive/obs/top_down_obs_multi_channel.py:70-76]()

### Multi-Channel Rendering

**Navigation Rendering:**

The system supports different navigation types:

1. **NodeNetworkNavigation**: Fills drivable areas along checkpoint path
   ```python
   for i, c in enumerate(checkpoints[:-1]):
       lanes = road_network.graph[c][checkpoints[i+1]]
       for lane in lanes:
           LaneGraphics.draw_drivable_area(lane, canvas_background, (64,64,64))
   ```

2. **TrajectoryNavigation**: Renders trajectory as a lane
   ```python
   lane = PointLane(navigation.checkpoints, DEFAULT_TRAJECTORY_LANE_WIDTH)
   LaneGraphics.draw_drivable_area(lane, canvas_background, (64,64,64))
   ```

**Past Position Tracking:**

Historical positions are maintained in `stack_past_pos` deque and rendered in ego-centric coordinates:

1. Append current position: `stack_past_pos.append(vehicle.position)`
2. For each historical position:
   - Compute relative position: `diff = p_old - raw_pos`
   - Scale to pixels: `diff = (diff[0] * scaling, diff[1] * scaling)`
   - Rotate to ego frame: `p.rotate(rad2deg(ego_heading) + 90)`
   - Clip to canvas bounds: `clip(p[0] + resolution[0]/2, ...)`
   - Draw pixel: `canvas_past_pos.fill((255,255,255), (p, (1,1)))`

**Sources:** [metadrive/obs/top_down_obs_multi_channel.py:149-206](), [metadrive/obs/top_down_obs_multi_channel.py:282-291]()

### Observation Composition

**`observe(vehicle)`** assembles the multi-channel output:

1. Render all canvases: `surface_dict = get_observation_window()`
2. Scale road network: `pygame.transform.smoothscale(surface_dict["road_network"], resolution)`
3. Convert to numpy: `img_dict = {k: pygame.surfarray.array3d(surface) for k, surface in surface_dict.items()}`
4. Apply grayscale transform: `img = img[..., 0] * 0.299 + img[..., 1] * 0.587 + img[..., 2] * 0.114`
5. Stack channels:
   ```python
   img = [
       img_dict["road_network"] * 2,  # Brighten for visibility
       img_dict["past_pos"],
       *[stack_traffic_flow[i] for i in indices]  # Temporally sampled frames
   ]
   img = np.stack(img, axis=2)
   ```
6. Transpose: `np.transpose(img, (1, 0, 2))`

**Observation Space:** `gym.spaces.Box(0.0, 1.0, shape=(100, 100, 7), dtype=np.float32)` for default config (2 static + 5 traffic flow channels).

**Sources:** [metadrive/obs/top_down_obs_multi_channel.py:237-281]()

## Integration with Environment

Top-down observations integrate into MetaDrive's observation system through the standard `BaseObservation` interface.

### Configuration

Specify top-down observation type in vehicle config:

```python
config = {
    "vehicle_config": {
        "image_source": "top_down",  # or "rgb_camera"
    },
    "image_observation": True,
}
```

For multi-channel variant:

```python
from metadrive.obs.top_down_obs_multi_channel import TopDownMultiChannel

env = MetaDriveEnv(config={
    "agent_observation": TopDownMultiChannel,
    "agent_config": {
        "image_source": "top_down",
    }
})
```

### Observation Collection

During environment step:

1. **Before step**: Agent manager calls `try_actuate_agent()` to collect actions
2. **Physics step**: Engine simulates world
3. **After step**: `VehicleAgentManager.get_observations()` retrieves observations for all active agents
4. **Observation generation**: For each agent with top-down observation:
   - Call `observation.observe(vehicle)`
   - Execute `render()` to update canvases
   - Call `draw_scene()` to render dynamic objects
   - Return numpy array via `observe()`

**Sources:** [metadrive/manager/agent_manager.py:210-221](), [metadrive/obs/top_down_obs.py:222-231]()

## Usage Examples

### Basic Top-Down Observation

```python
from metadrive import MetaDriveEnv

env = MetaDriveEnv({
    "use_render": False,  # Headless mode
    "image_observation": True,
    "vehicle_config": {
        "image_source": "top_down",
    }
})

obs, info = env.reset()
# obs shape: (200, 200, 3) - RGB top-down view
```

### Multi-Channel Observation

```python
from metadrive import TopDownMetaDrive

env = TopDownMetaDrive({
    "frame_stack": 5,
    "frame_skip": 5,
    "resolution": (100, 100),
    "max_distance": 50,
})

obs, info = env.reset()
# obs shape: (100, 100, 7) - Multi-channel semantic view
# Channels: [road_network, past_pos, traffic_t, traffic_t-5, traffic_t-10, traffic_t-15, traffic_t-20]
```

### Custom Resolution and Range

```python
from metadrive.obs.top_down_obs import TopDownObservation

obs = TopDownObservation(
    vehicle_config={},
    clip_rgb=True,  # Normalize to [0, 1]
    onscreen=True,  # Display window
    resolution=(256, 256),
    max_distance=75,  # 75-meter detection radius
)
```

**Sources:** [metadrive/obs/top_down_obs.py:32-68](), [metadrive/obs/top_down_obs_multi_channel.py:39-64]()

## Performance Considerations

### Canvas Reuse

Static elements (road network) are rendered once during `reset()` and stored in `canvas_background`. Each frame only redraws dynamic content (vehicles) on `canvas_runtime`, then blits the background:

```python
canvas_runtime.fill(COLOR_BLACK)
canvas_runtime.blit(canvas_background, (0, 0))  # Reuse static content
# ... draw vehicles ...
```

### Clipping Optimization

Only the region near ego vehicle is updated by setting SDL clip rect:

```python
clip_size = (int(obs_window.get_size()[0] * 1.1), int(obs_window.get_size()[0] * 1.1))
canvas_runtime.set_clip((pos[0] - clip_size[0]/2, pos[1] - clip_size[1]/2, 
                         clip_size[0], clip_size[1]))
```

This avoids rendering off-screen content and improves performance.

### Frame Stacking

`TopDownMultiChannel` uses deques with `maxlen` for efficient temporal buffering:

```python
self.stack_traffic_flow = deque([], maxlen=(frame_stack - 1) * frame_skip + 1)
```

Only frames at indices `[len-1, len-1-skip, len-1-2*skip, ...]` are extracted, avoiding unnecessary storage.

**Sources:** [metadrive/obs/top_down_obs.py:148-175](), [metadrive/obs/top_down_obs_multi_channel.py:54-57](), [metadrive/obs/top_down_obs_multi_channel.py:293-299]()

## Relationship to Other Observation Types

Top-down observations provide an alternative to:

- **Image Observations ([6.3](#6.3))**: Uses Pygame instead of Panda3D camera system, lighter weight but less realistic
- **Camera Types ([6.2](#6.2))**: No PBR rendering, depth, or semantic segmentation from 3D perspective
- **CUDA Pipeline ([6.4](#6.4))**: Pygame rendering is CPU-based, no GPU acceleration

Top-down observations are particularly suited for:
- Rapid prototyping without 3D asset dependencies
- Environments where bird's-eye spatial reasoning is natural
- Multi-agent scenarios with clear visibility of all agents
- Semantic representations via multi-channel variants

**Sources:** [metadrive/obs/top_down_obs.py:1-236](), [metadrive/obs/top_down_obs_multi_channel.py:1-308]()

---

# Page: Maps and Terrain

# Maps and Terrain

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/debug_mode.ipynb](documentation/source/debug_mode.ipynb)
- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/component/pgblock/pg_block.py](metadrive/component/pgblock/pg_block.py)
- [metadrive/component/road_network/base_road_network.py](metadrive/component/road_network/base_road_network.py)
- [metadrive/component/road_network/edge_road_network.py](metadrive/component/road_network/edge_road_network.py)
- [metadrive/component/road_network/node_road_network.py](metadrive/component/road_network/node_road_network.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/test_component/test_lane_line_detector.py](metadrive/tests/test_component/test_lane_line_detector.py)
- [metadrive/tests/test_export_record_scenario/test_connectivity.py](metadrive/tests/test_export_record_scenario/test_connectivity.py)
- [metadrive/tests/test_functionality/_test_load_carla_town.py](metadrive/tests/test_functionality/_test_load_carla_town.py)
- [metadrive/tests/test_functionality/test_memory_leak_engine.py](metadrive/tests/test_functionality/test_memory_leak_engine.py)
- [metadrive/tests/test_functionality/test_memory_leak_pg_map.py](metadrive/tests/test_functionality/test_memory_leak_pg_map.py)
- [metadrive/tests/test_functionality/test_read_data.py](metadrive/tests/test_functionality/test_read_data.py)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)
- [metadrive/utils/config.py](metadrive/utils/config.py)

</details>



**Purpose:** This page documents the map and terrain subsystems in MetaDrive, which are responsible for constructing the physical world where vehicles navigate. The system provides two main paradigms: **procedural generation** using modular blocks for infinite random environments, and **scenario-based loading** from real-world datasets. This document covers road network representations, terrain rendering, collision mesh generation, and the shader-based visualization system.

For information about how maps are loaded and managed by environments, see [Environment Types](#4). For details on physics simulation with terrain collision, see [Objects and Physics](#5). For camera and semantic rendering, see [Sensors and Observations](#6).

---

## System Overview

The map and terrain system consists of three main layers:

**Diagram: Maps and Terrain System Architecture**
```mermaid
graph TB
    subgraph "Road Network Layer"
        BaseRoadNetwork["BaseRoadNetwork<br/>(Abstract Interface)"]
        NodeRoadNet["NodeRoadNetwork<br/>(Procedural: Node-based)"]
        EdgeRoadNet["EdgeRoadNetwork<br/>(Scenario: Edge-based)"]
        OpenDriveNet["OpenDriveRoadNetwork<br/>(OpenDRIVE Format)"]
    end
    
    subgraph "Map Generation Layer"
        BaseMap["BaseMap<br/>(get_semantic_map<br/>get_height_map)"]
        PGMap["PGMap<br/>(Block Assembly)"]
        ScenarioMap["ScenarioMap<br/>(Dataset Loading)"]
        PGBlock["PGBlock<br/>(Modular Segments)"]
        PGSocket["PGBlockSocket<br/>(Connection Points)"]
    end
    
    subgraph "Physical World Layer"
        Terrain["Terrain<br/>(Collision + Visual)"]
        CollisionMesh["BulletHeightfieldShape<br/>(Physics)"]
        VisualMesh["ShaderTerrainMesh<br/>(3D Rendering)"]
        TerrainShader["terrain.frag.glsl<br/>(Texture Splatting)"]
    end
    
    BaseRoadNetwork --> NodeRoadNet
    BaseRoadNetwork --> EdgeRoadNet
    EdgeRoadNet --> OpenDriveNet
    
    NodeRoadNet --> PGBlock
    PGBlock --> PGSocket
    PGBlock --> PGMap
    
    EdgeRoadNet --> ScenarioMap
    
    BaseMap --> PGMap
    BaseMap --> ScenarioMap
    
    BaseMap --> Terrain
    Terrain --> CollisionMesh
    Terrain --> VisualMesh
    VisualMesh --> TerrainShader
```

**Sources:** [metadrive/component/map/base_map.py:17-343](), [metadrive/engine/core/terrain.py:29-727](), [metadrive/component/road_network/node_road_network.py:68-349](), [metadrive/component/road_network/edge_road_network.py:14-148]()

---

## Road Network Representations

Road networks provide an abstract graph structure for querying lane connectivity, pathfinding, and navigation. MetaDrive supports three representations:

**Diagram: Road Network Class Hierarchy**
```mermaid
classDiagram
    class BaseRoadNetwork {
        +graph
        +bounding_box
        +get_bounding_box()
        +get_center_point()
        +add_lane()
        +get_lane(index)
        +get_closest_lane_index(position)
        +shortest_path(start, goal)
        +get_map_features()
    }
    
    class NodeRoadNetwork {
        +graph: Dict[str, Dict[str, List[Lane]]]
        +indices: List[LaneIndex]
        +after_init()
        +add_road(road, lanes)
        +bfs_paths(start, goal)
        +get_positive_lanes()
        +get_negative_lanes()
    }
    
    class EdgeRoadNetwork {
        +graph: Dict[str, lane_info]
        +add_lane(lane)
        +get_peer_lanes_from_index()
        +bfs_paths(start, goal)
    }
    
    class OpenDriveRoadNetwork {
    }
    
    BaseRoadNetwork <|-- NodeRoadNetwork
    BaseRoadNetwork <|-- EdgeRoadNetwork
    EdgeRoadNetwork <|-- OpenDriveRoadNetwork
```

**Sources:** [metadrive/component/road_network/base_road_network.py:12-124](), [metadrive/component/road_network/node_road_network.py:68-349](), [metadrive/component/road_network/edge_road_network.py:14-148]()

### NodeRoadNetwork (Procedural)

`NodeRoadNetwork` represents roads as **edges between nodes**, where each node is a road segment junction. This is used for procedural generation with `PGBlock`.

**Key Features:**
- Graph structure: `Dict[start_node, Dict[end_node, List[Lane]]]`
- A road from node A to B contains multiple lanes (e.g., 3-lane highway)
- Efficient BFS pathfinding with `bfs_paths(start, goal)`
- Lazy initialization with `after_init()` to build lookup tables

**Example graph structure:**
```
"0C0_1_" -> "1S0_0_" : [Lane0, Lane1, Lane2]  # 3 lanes from Curve to Straight
"1S0_0_" -> "2I0_1_" : [Lane0, Lane1]         # 2 lanes from Straight to Intersection
```

**Sources:** [metadrive/component/road_network/node_road_network.py:68-123](), [metadrive/component/road_network/node_road_network.py:242-278]()

### EdgeRoadNetwork (Scenario-Based)

`EdgeRoadNetwork` represents **each lane as a node**, with edges showing lane connectivity. This is used for real-world scenarios from Waymo/nuScenes datasets.

**Key Features:**
- Graph structure: `Dict[lane_id, lane_info(lane, entry_lanes, exit_lanes, left_lanes, right_lanes)]`
- Each lane knows its neighbors and successors
- More natural for real-world data where lane topology is explicit

**Example graph structure:**
```python
lane_info(
    lane=Lane("lane_1"),
    entry_lanes=["lane_0"],
    exit_lanes=["lane_2", "lane_3"],
    left_lanes=["lane_4"],
    right_lanes=[]
)
```

**Sources:** [metadrive/component/road_network/edge_road_network.py:14-48](), [metadrive/component/road_network/edge_road_network.py:114-129]()

### LaneIndex and Pathfinding

Both network types support:
- **`get_lane(index)`**: Retrieve lane by index (tuple format varies by type)
- **`get_closest_lane_index(position)`**: Find nearest lane to a 2D position
- **`shortest_path(start, goal)`**: BFS-based pathfinding
- **`get_map_features(interval)`**: Export polylines/polygons for visualization

**Sources:** [metadrive/component/road_network/node_road_network.py:219-241](), [metadrive/component/road_network/edge_road_network.py:60-88]()

---

## Procedural Block System

Procedural generation constructs infinite random maps by assembling modular `PGBlock` components connected via `PGBlockSocket` interfaces.

**Diagram: Procedural Block Connection System**
```mermaid
graph LR
    subgraph Block1["PGBlock: Straight"]
        Socket1_Out["PGBlockSocket<br/>positive: Road(A→B)<br/>negative: Road(B→A)"]
    end
    
    subgraph Block2["PGBlock: Curve"]
        Socket2_In["PGBlockSocket<br/>positive: Road(B→C)<br/>negative: Road(C→B)"]
        Socket2_Out["PGBlockSocket<br/>positive: Road(C→D)<br/>negative: Road(D→C)"]
    end
    
    subgraph Block3["PGBlock: Intersection"]
        Socket3_In["PGBlockSocket<br/>positive: Road(D→E)<br/>negative: Road(E→D)"]
    end
    
    Socket1_Out -.connects.-> Socket2_In
    Socket2_Out -.connects.-> Socket3_In
    
    style Socket1_Out fill:#f0f0f0
    style Socket2_In fill:#f0f0f0
    style Socket2_Out fill:#f0f0f0
    style Socket3_In fill:#f0f0f0
```

**Sources:** [metadrive/component/pgblock/pg_block.py:19-60](), [metadrive/component/pgblock/pg_block.py:62-127]()

### PGBlockSocket

A `PGBlockSocket` represents a bidirectional connection point containing:
- **`positive_road`**: Road in the forward direction (e.g., right lane)
- **`negative_road`**: Road in the reverse direction (e.g., left lane)
- **`index`**: Unique identifier like `"0C0-socket0"`

**Connection logic:**
1. Previous block's output socket `positive_road` end node = Current block input socket `positive_road` start node
2. Negative roads flow in opposite direction for bidirectional traffic

**Sources:** [metadrive/component/pgblock/pg_block.py:19-60]()

### PGBlock Base Class

`PGBlock` is the abstract base for all block types (Straight, Curve, Intersection, Roundabout, etc.). Key responsibilities:

| Method/Attribute | Purpose |
|------------------|---------|
| `_sample_topology()` | Sample a new topology and validate no road intersections |
| `_try_plug_into_previous_block()` | Connect this block to previous block's socket |
| `add_sockets(socket)` | Register output sockets for next blocks |
| `add_respawn_roads(road)` | Mark roads where vehicles can spawn |
| `create_in_world()` | Construct lanes, lane lines, sidewalks in physics/render world |

**Block naming convention:**
- Block ID: `"{block_index}{ID}"` (e.g., `"5C0"` = 5th block, Curve type 0)
- Road nodes: `"{block_index}{ID}{part_idx}-{road_idx}-"` (e.g., `"5C0_1_-2-"`)
- Socket index: `"{block_name}-socket{idx}"` (e.g., `"5C0-socket0"`)

**Sources:** [metadrive/component/pgblock/pg_block.py:62-127](), [metadrive/component/pgblock/pg_block.py:218-234](), [metadrive/component/pgblock/pg_block.py:248-266]()

### Lane Line and Sidewalk Construction

When `create_in_world()` is called, `PGBlock` constructs:

1. **Lanes**: Drivable surfaces with collision detection
2. **Lane Lines**: Broken (dashed) or continuous (solid) markings
3. **Sidewalks**: Elevated surfaces adjacent to roads

**Lane line types:**
- `PGLineType.CONTINUOUS`: Solid white/yellow lines (no lane change)
- `PGLineType.BROKEN`: Dashed lines (lane change allowed)
- `PGLineType.SIDE`: Boundary with sidewalk generation
- `PGLineType.GUARDRAIL`: Boundary with elevated guardrail

**Sources:** [metadrive/component/pgblock/pg_block.py:248-359]()

---

## Map Generation and Management

### BaseMap Interface

`BaseMap` is the abstract interface all maps implement:

**Key methods:**

| Method | Return Type | Purpose |
|--------|-------------|---------|
| `get_semantic_map(center, size, pixels_per_meter)` | `np.ndarray` | Generate color-coded semantic map for terrain |
| `get_height_map(center, size, pixels_per_meter)` | `np.ndarray` | Generate height map for terrain collision |
| `get_map_features(interval)` | `dict` | Export all polylines/polygons for lanes/lines |
| `get_center_point()` | `(float, float)` | Calculate map center from bounding box |
| `attach_to_world(parent_np, physics_world)` | `None` | Attach all blocks to rendering/physics |

**Sources:** [metadrive/component/map/base_map.py:17-142](), [metadrive/component/map/base_map.py:183-278]()

### Semantic Map Generation

The `get_semantic_map()` method generates a pixel map where each pixel's color encodes terrain type:

**Diagram: Semantic Map Generation Pipeline**
```mermaid
graph TB
    GetFeatures["get_map_features(interval=2)<br/>Returns polylines + polygons"]
    
    ProcessLanes["Process Lanes<br/>Fill lane polygons<br/>with lane color"]
    
    ProcessLines["Process Lane Lines<br/>Draw polylines<br/>(broken: dashed, continuous: solid)"]
    
    ProcessCrosswalk["Process Crosswalks<br/>Fill polygon + encode angle<br/>in color value"]
    
    OutputArray["Output: np.ndarray<br/>(size*ppm, size*ppm, 1)<br/>uint8 semantic colors"]
    
    GetFeatures --> ProcessLanes
    ProcessLanes --> ProcessLines
    ProcessLines --> ProcessCrosswalk
    ProcessCrosswalk --> OutputArray
```

**Color encoding scheme** (defined in `MapTerrainSemanticColor`):
- Ground: 5
- Lane surface: 21 (road)
- White lane line: 11
- Yellow lane line: 31
- Crosswalk: 40-220 (value encodes rotation angle)

**Sources:** [metadrive/component/map/base_map.py:183-278]()

### Height Map Generation

The `get_height_map()` method creates a binary height field:

```python
# Pseudo-code flow
mask = np.zeros([size * pixels_per_meter, size * pixels_per_meter, 1])
for polygon in lane_polygons + sidewalk_polygons:
    cv2.fillPoly(mask, polygon, color=[height])  # height typically 1
if extension > 1:
    mask = cv2.dilate(mask, kernel)  # Extend drivable area
return mask
```

**Parameters:**
- `extension`: Margin around drivable area (default 2m)
- `height`: Height value for drivable area (default 1)
- Result is dilated to smooth edges and extend boundaries

**Sources:** [metadrive/component/map/base_map.py:281-334]()

---

## Terrain System

The `Terrain` class in [metadrive/engine/core/terrain.py]() is responsible for:
1. **Collision mesh**: Physics heightfield for vehicle-terrain interaction
2. **Visual mesh**: High-quality 3D rendering with textures and shaders
3. **Coordinate management**: Position terrain relative to map center

**Diagram: Terrain Generation Flow**
```mermaid
graph TB
    LoadHeightfield["Load base heightfield<br/>heightfield.png (2048x2048)"]
    
    GetDrivableRegion["get_drivable_region(center)<br/>Boolean mask of roads"]
    
    ModifyHeightfield["Modify heightfield:<br/>Roads → flat (offset)<br/>Off-road → terrain height"]
    
    subgraph "If use_mesh_terrain"
        GenCollision["Generate collision mesh<br/>BulletHeightfieldShape<br/>from modified heightfield"]
    end
    
    subgraph "If render"
        LoadTextures["Load textures:<br/>grass, rock, asphalt, crosswalk"]
        GenSemantic["Generate semantic map<br/>get_terrain_semantics(center)"]
        CreateShaderMesh["Create ShaderTerrainMesh<br/>+ set shader inputs"]
        LoadShader["Load terrain.frag.glsl<br/>for texture splatting"]
    end
    
    LoadHeightfield --> GetDrivableRegion
    GetDrivableRegion --> ModifyHeightfield
    ModifyHeightfield --> GenCollision
    ModifyHeightfield --> LoadTextures
    LoadTextures --> GenSemantic
    GenSemantic --> CreateShaderMesh
    CreateShaderMesh --> LoadShader
```

**Sources:** [metadrive/engine/core/terrain.py:40-169]()

### Configuration Parameters

Key terrain configuration from `Terrain.__init__`:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `use_mesh_terrain` | `True` | Enable 3D collision mesh (vs flat plane) |
| `full_size_mesh` | `False` | Use full 2048m terrain (vs just road region) |
| `height_scale` | computed | Vertical scale factor for heightfield |
| `drivable_area_extension` | configurable | Margin around roads in meters |
| `map_region_size` | `1024` | Size of map region in meters |

**Sources:** [metadrive/engine/core/terrain.py:40-73]()

### Collision Mesh Generation

The `_generate_collision_mesh()` method creates a physics shape for terrain:

```python
# Key steps (simplified)
mesh = heightfield_img  # uint16 array
mesh = np.flipud(mesh)  # Flip for Panda3D coordinate system
mesh = cv2.resize(mesh, (shape[0]+1, shape[1]+1))  # Add 1 pixel border
# Save to temporary PNG
cv2.imwrite(temp_path, mesh)
p = PNMImage(Filename(temp_path))
shape = BulletHeightfieldShape(p, height_scale * 2, ZUp)
shape.setUseDiamondSubdivision(True)
node = BulletRigidBodyNode(MetaDriveType.GROUND)
node.addShape(shape)
# Attach to physics world
```

**Important notes:**
- Heightfield must be power-of-2 + 1 size for `ShaderTerrainMesh` compatibility
- Diamond subdivision improves triangle mesh quality
- Collision mesh is static (infinite mass, no dynamics)

**Sources:** [metadrive/engine/core/terrain.py:314-346]()

### Visual Mesh Generation

The `_generate_mesh_vis_terrain()` method creates the rendered terrain:

**Key components:**

1. **ShaderTerrainMesh**: Panda3D's LOD terrain system
   - Automatically adjusts triangle density based on camera distance
   - `target_triangle_width=10`: Each triangle ~10 pixels on screen
   - `chunk_size=128`: Divides terrain into 128x128 chunks

2. **Texture inputs:**
   - `heightfield_tex`: 16-bit height texture
   - `attribute_tex`: Semantic map (1-channel uint8)
   - Multiple material textures (grass, rock, asphalt) with normals and roughness

3. **Shader tags:**
   - Set `CameraTagStateKey.Semantic`, `RGB`, `Depth` tags
   - Enables multi-pass rendering for different camera types

**Sources:** [metadrive/engine/core/terrain.py:191-238]()

### Texture Loading and Management

Terrain uses multiple texture layers for realistic rendering:

| Texture Type | Purpose | Files |
|--------------|---------|-------|
| **Grass** | Natural ground | `grass_tex`, `grass_normal`, `grass_rough` |
| **Rock** | Steep slopes | `rock_tex`, `rock_normal`, `rock_rough` |
| **Rock 2** | Alternative ground | `rock_tex_2`, `rock_normal_2`, `rock_rough_2` |
| **Asphalt** | Road surface | `road_tex`, `road_normal`, `road_rough` |
| **Crosswalk** | Pedestrian crossing | Generated from `road_tex` with stripes |

**Texture wrapping:**
- U-wrap: `WMMirror` (mirror at boundaries)
- V-wrap: `WMRepeat` (repeat seamlessly)
- Anisotropic filtering: 1x (performance optimization)

**Texture ratios** (texture repeats per terrain):
- `grass_tex_ratio = 64 * terrain_size / 512`
- `rock_tex_ratio = 512 * terrain_size / 2048`
- `road_tex_ratio = 128 * terrain_size / 2048`

**Sources:** [metadrive/engine/core/terrain.py:412-546]()

---

## Terrain Shaders

The terrain rendering uses custom GLSL shaders for texture splatting and semantic-based coloring.

**Diagram: Shader Rendering Pipeline**
```mermaid
graph TB
    VertexShader["terrain.vert.glsl<br/>(if not using render pipeline)"]
    
    TerrainEffect["terrain_effect.yaml<br/>(Render Pipeline config)"]
    
    FragmentShader["terrain.frag.glsl<br/>Main fragment shader"]
    
    subgraph "Shader Inputs"
        Heightfield["ShaderTerrainMesh.heightfield<br/>16-bit height texture"]
        AttributeTex["attribute_tex<br/>Semantic map"]
        MaterialTextures["Material textures:<br/>grass, rock, road, crosswalk"]
        LightInputs["Light sources<br/>Camera position<br/>PSSM shadow atlas"]
    end
    
    subgraph "Shader Stages"
        ComputeNormal["Compute terrain normal<br/>from heightfield derivatives"]
        CheckSemantic["Check attribute_tex value<br/>Road vs Natural terrain"]
        RoadPath["If Road:<br/>Sample road/line/crosswalk<br/>textures"]
        NaturalPath["If Natural:<br/>Texture splatting based<br/>on slope + height"]
        Lighting["Apply lighting:<br/>Static diffuse<br/>Dynamic shadows (PSSM)"]
        Fog["Apply distance fog"]
    end
    
    Output["Output: vec4 color"]
    
    TerrainEffect --> FragmentShader
    Heightfield --> ComputeNormal
    AttributeTex --> CheckSemantic
    ComputeNormal --> CheckSemantic
    CheckSemantic --> RoadPath
    CheckSemantic --> NaturalPath
    MaterialTextures --> RoadPath
    MaterialTextures --> NaturalPath
    RoadPath --> Lighting
    NaturalPath --> Lighting
    LightInputs --> Lighting
    Lighting --> Fog
    Fog --> Output
```

**Sources:** [metadrive/shaders/terrain.frag.glsl:1-264](), [metadrive/shaders/terrain_effect.yaml:1-219]()

### Fragment Shader: Semantic-Based Rendering

The fragment shader ([terrain.frag.glsl:89-264]()) implements a two-path rendering system:

**Road path** (if `attribute_tex.r > 0.01`):
```glsl
float value = attri.r * 255;
if (value > 5) {
    if (value < 16) {
        diffuse = vec3(1.0, 1.0, 1.0);  // White lane line
    } else if (value < 26) {
        diffuse = texture(road_tex, terrain_uv * road_tex_ratio).rgb;  // Road
    } else if (value < 34) {
        diffuse = vec3(1.0, 0.78, 0.0);  // Yellow lane line
    } else if (value > 39 && value < 222) {
        // Crosswalk: decode rotation angle from value
        float theta = (value - 40) * 2 / 180.0 * 3.1415926535;
        vec2 rotated_uv = rotate(terrain_uv, theta);
        diffuse = texture(crosswalk_tex, rotated_uv * road_tex_ratio).rgb;
    }
}
```

**Natural terrain path** (if no semantic override):
```glsl
float slope = 1.0 - terrain_normal.z;
float height = average_heightfield_samples / height_scale;

// Texture splatting weights
float grass = saturate(1.0 - rock - rock_2);
float rock = saturate(pow(slope, 1.2) * 15);
float rock_2 = saturate(0.8 * (height - 0.07)) * saturate(pow(1.0 - slope, 2)) * 2.0;

// Blend textures
diffuse = texture(grass_tex, uv * grass_tex_ratio).rgb * grass
        + texture(rock_tex, uv * rock_tex_ratio).rgb * rock
        + texture(rock_tex_2, uv * rock_tex_ratio_2).rgb * rock_2;
```

**Sources:** [metadrive/shaders/terrain.frag.glsl:89-168]()

### Normal Map Computation

Terrain normals are computed from heightfield derivatives:

```glsl
vec3 pixel_size = vec3(1.0, -1.0, 0) / textureSize(ShaderTerrainMesh.heightfield, 0).xxx;
float h_u0 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.yz).x * height_scale;
float h_u1 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.xz).x * height_scale;
float h_v0 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.zy).x * height_scale;
float h_v1 = texture(ShaderTerrainMesh.heightfield, terrain_uv + pixel_size.zx).x * height_scale;

vec3 tangent = normalize(vec3(1, 0, h_u1 - h_u0));
vec3 binormal = normalize(vec3(0, 1, h_v1 - h_v0));
vec3 terrain_normal = normalize(cross(tangent, binormal));
```

This creates a TBN (Tangent-Bitangent-Normal) matrix used to transform texture-space normals to world space.

**Sources:** [metadrive/shaders/terrain.frag.glsl:92-107]()

### Shadow Rendering (PSSM)

The shader implements Parallel-Split Shadow Mapping (PSSM) with 2 splits for dynamic shadows:

1. **Split selection**: Find which shadow map cascade contains the fragment
2. **Shadow sampling**: 3x3 PCF (Percentage Closer Filtering) for soft shadows
3. **Shadow factor**: Multiply lighting by shadow factor (0.0 = full shadow, 1.0 = no shadow)

```glsl
// Simplified PSSM logic
for (int i = 0; i < split_count; ++i) {
    vec3 projected = project(pssm_mvps[i], vtx_pos);
    if (projected in bounds) {
        split = i;
        break;
    }
}
// PCF sampling
for (int x = -1; x <= 1; x++) {
    for (int y = -1; y <= 1; y++) {
        shadow_factor += step(ref_depth, texture(PSSMShadowAtlas, coord + offset).r);
    }
}
shadow_factor /= 9.0;
shading *= shadow_factor;
```

**Sources:** [metadrive/shaders/terrain.frag.glsl:197-239]()

### Semantic Camera Shader

For semantic camera rendering, a simplified shader ([terrain_semantics.frag.glsl:1-102]()) outputs semantic colors directly:

```glsl
// Semantic colors passed as uniforms
uniform vec3 crosswalk_semantics;
uniform vec3 lane_line_semantics;
uniform vec3 road_semantics;
uniform vec3 ground_semantics;

// Output semantic color based on attribute_tex value
if (value < 14) {
    diffuse = lane_line_semantics;  // Yellow line
} else if (value < 23) {
    diffuse = road_semantics;
} else if (value < 31) {
    diffuse = lane_line_semantics;  // White line
} else if (value > 39 && value < 221) {
    diffuse = crosswalk_semantics;
} else {
    diffuse = ground_semantics;
}
```

**Sources:** [metadrive/shaders/terrain_semantics.frag.glsl:61-102]()

---

## Integration Examples

### Scenario Environment Map Loading

When `ScenarioEnv` resets, the terrain system is updated with the current map:

```python
# metadrive/envs/scenario_env.py flow (simplified)
def reset(self, seed):
    # Data manager loads scenario
    self.engine.data_manager.set_scenario(scenario_id)
    
    # Map manager creates EdgeRoadNetwork from scenario data
    self.engine.map_manager.reset(scenario_data)
    
    # Terrain queries map for semantic/height data
    center = self.engine.current_map.get_center_point()
    self.engine.terrain.reset(center)
    
    # Inside terrain.reset():
    drivable_region = self.get_drivable_region(center)  # From map
    heightfield = modify_heightfield(self.heightfield_img, drivable_region)
    self._generate_collision_mesh(heightfield)
    
    semantic_map = self.get_terrain_semantics(center)  # From map
    self._generate_mesh_vis_terrain(size, heightfield_tex, semantic_map)
```

**Sources:** [metadrive/envs/scenario_env.py:107-169](), [metadrive/engine/core/terrain.py:107-169]()

### Debugging Terrain and Maps

Several debugging options are available:

| Config Key | Effect |
|------------|--------|
| `show_coordinates=True` | Display lane coordinate systems (longitudinal/lateral axes) |
| `debug_static_world=True` | Visualize static physics objects (lanes, sidewalks) |
| `use_mesh_terrain=False` | Use flat plane collision (faster, less realistic) |
| `use_render=True` | Enable visual rendering (required for terrain visualization) |

**Shader reloading** (for development):
```python
env.engine.accept("9", env.engine.terrain.reload_terrain_shader)
# Press "9" key to reload terrain.frag.glsl without restarting
```

**Sources:** [documentation/source/debug_mode.ipynb:59-63](), [metadrive/engine/core/terrain.py:302-312]()

---

## Summary Table: Map and Terrain Components

| Component | File Path | Primary Purpose |
|-----------|-----------|-----------------|
| `BaseRoadNetwork` | [metadrive/component/road_network/base_road_network.py]() | Abstract interface for road graph queries |
| `NodeRoadNetwork` | [metadrive/component/road_network/node_road_network.py]() | Node-based graph for procedural generation |
| `EdgeRoadNetwork` | [metadrive/component/road_network/edge_road_network.py]() | Edge-based graph for scenario loading |
| `BaseMap` | [metadrive/component/map/base_map.py]() | Map interface with semantic/height map generation |
| `PGBlock` | [metadrive/component/pgblock/pg_block.py]() | Modular road segments for procedural generation |
| `PGBlockSocket` | [metadrive/component/pgblock/pg_block.py:19-60]() | Connection interface between blocks |
| `Terrain` | [metadrive/engine/core/terrain.py]() | Physics collision mesh + visual rendering |
| `terrain.frag.glsl` | [metadrive/shaders/terrain.frag.glsl]() | Fragment shader for texture splatting |
| `terrain_effect.yaml` | [metadrive/shaders/terrain_effect.yaml]() | Render pipeline configuration |

---

# Page: Road Network Representations

# Road Networks and Maps

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/debug_mode.ipynb](documentation/source/debug_mode.ipynb)
- [metadrive/component/pgblock/pg_block.py](metadrive/component/pgblock/pg_block.py)
- [metadrive/component/road_network/base_road_network.py](metadrive/component/road_network/base_road_network.py)
- [metadrive/component/road_network/edge_road_network.py](metadrive/component/road_network/edge_road_network.py)
- [metadrive/component/road_network/node_road_network.py](metadrive/component/road_network/node_road_network.py)
- [metadrive/tests/test_component/test_lane_line_detector.py](metadrive/tests/test_component/test_lane_line_detector.py)
- [metadrive/tests/test_export_record_scenario/test_connectivity.py](metadrive/tests/test_export_record_scenario/test_connectivity.py)
- [metadrive/tests/test_functionality/_test_load_carla_town.py](metadrive/tests/test_functionality/_test_load_carla_town.py)
- [metadrive/tests/test_functionality/test_memory_leak_engine.py](metadrive/tests/test_functionality/test_memory_leak_engine.py)
- [metadrive/tests/test_functionality/test_memory_leak_pg_map.py](metadrive/tests/test_functionality/test_memory_leak_pg_map.py)
- [metadrive/tests/test_functionality/test_read_data.py](metadrive/tests/test_functionality/test_read_data.py)
- [metadrive/utils/config.py](metadrive/utils/config.py)

</details>



This page details the road network representation and map generation systems in MetaDrive. It covers the different road network implementations, how maps are constructed, and how navigation is performed within these maps. For specific information about blocks and their design, see [Blocks and Scenario Blocks](#5.4).

## Overview

MetaDrive uses a flexible road network system that provides the foundational representation of roads, lanes, and their connectivity. This system supports both procedurally generated maps and maps imported from external formats.

```mermaid
graph TD
    subgraph "Road Network System"
        BaseRoadNetwork["BaseRoadNetwork"] --> NodeRoadNetwork["NodeRoadNetwork"]
        BaseRoadNetwork --> EdgeRoadNetwork["EdgeRoadNetwork"]
        EdgeRoadNetwork --> OpenDriveRoadNetwork["OpenDriveRoadNetwork"]
    end

    subgraph "Map System"
        BaseMap["BaseMap"] --> PGMap["PGMap"]
        PGMap -- "uses" --> NodeRoadNetwork
    end

    subgraph "Generation Methods"
        BIG["BIG Algorithm"]
        MapFile["PG Map File"]
        BlockNum["Block Num Method"]
        BlockSequence["Block Sequence Method"]
    end

    PGMap -- "generation methods" --> BIG
    PGMap -- "generation methods" --> MapFile
    BIG -- "types" --> BlockNum
    BIG -- "types" --> BlockSequence
```

Sources: [metadrive/component/road_network/base_road_network.py](), [metadrive/component/road_network/node_road_network.py](), [metadrive/component/road_network/edge_road_network.py](), [metadrive/component/map/pg_map.py]()

## Road Network Types

MetaDrive implements two main types of road networks, each with different approaches to representing the road graph:

### Base Road Network

`BaseRoadNetwork` is an abstract base class that defines the common interface for all road network implementations. It provides methods for:

- Adding lanes to the network
- Getting lanes by index
- Finding the shortest path between points
- Computing bounding boxes

Sources: [metadrive/component/road_network/base_road_network.py:12-124]()

### Node-Based Road Network

The `NodeRoadNetwork` represents roads as a graph where:
- Nodes are road endpoints
- Edges between nodes represent road segments
- Each edge contains a list of lanes

This is the primary road network type used in procedurally generated maps.

```mermaid
classDiagram
    class NodeRoadNetwork {
        +graph: Dict[str, Dict[str, List[AbstractLane]]]
        +indices: List
        +add_lane(from, to, lane)
        +get_lane(index)
        +add_road(road, lanes)
        +remove_road(road)
        +get_closest_lane_index(position)
        +shortest_path(start, goal)
        +get_map_features()
    }

    class Road {
        +start_node: str
        +end_node: str
        +is_negative_road()
        +get_lanes(road_network)
    }

    NodeRoadNetwork -- Road: uses
```

Key structures:
- `graph`: A nested dictionary where `graph[from_node][to_node]` returns a list of lanes
- Each lane has a unique index tuple of `(from_node, to_node, lane_id)`

Sources: [metadrive/component/road_network/node_road_network.py:68-349]()

### Edge-Based Road Network

The `EdgeRoadNetwork` represents roads directly as edges in a graph:
- Lanes are stored as the primary entity
- Each lane has references to its connected lanes (entry, exit, left, right)

This representation is better suited for imported maps from real-world data.

```mermaid
classDiagram
    class EdgeRoadNetwork {
        +graph: Dict[str, lane_info]
        +add_lane(lane)
        +get_lane(index)
        +shortest_path(start, goal)
        +get_map_features()
    }

    class lane_info {
        +lane: AbstractLane
        +entry_lanes: List
        +exit_lanes: List
        +left_lanes: List
        +right_lanes: List
    }

    EdgeRoadNetwork -- lane_info: contains
```

Sources: [metadrive/component/road_network/edge_road_network.py:14-140]()

### OpenDrive Road Network

The `OpenDriveRoadNetwork` extends the `EdgeRoadNetwork` and is specialized for handling OpenDrive format maps (commonly used in simulators like CARLA):

```python
class OpenDriveRoadNetwork(EdgeRoadNetwork):
    def add_lane(self, lane) -> None:
        assert lane.index is not None, "Lane index can not be None"
        self.graph[lane.index] = lane_info(
            lane=lane, entry_lanes=None, exit_lanes=None, left_lanes=None, right_lanes=None
        )
```

Sources: [metadrive/component/road_network/edge_road_network.py:142-148]()

## Map Generation

Maps in MetaDrive are primarily handled through the `PGMap` class, which extends `BaseMap`.

### PG Map Generation Methods

```mermaid
flowchart TD
    subgraph "Map Generation"
        MapConfig["Map Configuration"] --> GenerationType["Generate Type Selection"]
        GenerationType --> BIG["BIG Generation"]
        GenerationType --> MapFile["Map File Generation"]
        
        BIG --> BlockNum["Block Number Method"]
        BIG --> BlockSeq["Block Sequence Method"]
        BIG --> SingleBlock["Single Block Method"]
        
        BIG --> RoadNetworkInit["Road Network Initialization"]
        MapFile --> RoadNetworkInit
        
        RoadNetworkInit --> FirstBlock["Create First Block"]
        FirstBlock --> AddBlocks["Add Additional Blocks"]
        AddBlocks --> FinalizeNetwork["Finalize Road Network"]
    end
```

The `PGMap` class supports multiple generation methods:

1. **BIG (Block-based Intersection Generation)**:
   - Block Number Method: Generates a map with a specified number of blocks
   - Block Sequence Method: Generates a map with a specified sequence of block types
   - Single Block Method: Creates a map with just one block

2. **PG Map File**:
   - Loads a map configuration from a file

Sources: [metadrive/component/map/pg_map.py:47-169]()

### Map Generation Process

The map generation is controlled by the `_generate` method in `PGMap`:

```python
def _generate(self):
    """
    We can override this function to introduce other methods!
    """
    parent_node_path, physics_world = self.engine.worldNP, self.engine.physics_world
    generate_type = self._config[self.GENERATE_TYPE]
    if generate_type == BigGenerateMethod.BLOCK_NUM or generate_type == BigGenerateMethod.BLOCK_SEQUENCE:
        self._big_generate(parent_node_path, physics_world)
    elif generate_type == MapGenerateMethod.PG_MAP_FILE:
        # other config such as lane width, num and seed will be valid, since they will be read from file
        blocks_config = self._config[self.GENERATE_CONFIG]
        self._config_generate(blocks_config, parent_node_path, physics_world)
    else:
        raise ValueError("Map can not be created by {}".format(generate_type))
    self.road_network.after_init()
```

For BIG generation, the process involves:
1. Creating a BIG instance with the desired parameters
2. Generating blocks according to the specified method
3. Adding the blocks to the map

Sources: [metadrive/component/map/pg_map.py:48-63]()

### Map Configuration

Map generation can be configured through the `map_config` parameter, or simplified through the `map` parameter:

```python
def parse_map_config(easy_map_config, new_map_config, default_config):
    # Return the user specified config if overwritten
    if easy_map_config is None or not default_config["map_config"].is_identical(new_map_config):
        new_map_config = default_config["map_config"].copy(unchangeable=False).update(new_map_config)
        assert default_config["map"] == easy_map_config
        return new_map_config

    if isinstance(easy_map_config, int):
        new_map_config[BaseMap.GENERATE_TYPE] = BigGenerateMethod.BLOCK_NUM
    elif isinstance(easy_map_config, str):
        new_map_config[BaseMap.GENERATE_TYPE] = BigGenerateMethod.BLOCK_SEQUENCE
    else:
        raise ValueError(
            "Unkown easy map config: {} and original map config: {}".format(easy_map_config, new_map_config)
        )
    new_map_config[BaseMap.GENERATE_CONFIG] = easy_map_config
    return new_map_config
```

- If `map` is an integer, it specifies the number of blocks
- If `map` is a string, it specifies a sequence of block types (e.g., "SSS" for three straight blocks)

Sources: [metadrive/component/map/pg_map.py:18-37]()

## Block-Based Road Construction

MetaDrive uses a block-based approach for procedurally generating road networks:

### PG Block Structure

```mermaid
classDiagram
    class PGBlock {
        +name: str
        +block_index: int
        +pre_block_socket: PGBlockSocket
        +_sockets: OrderedDict[str, PGBlockSocket]
        +_sample_topology()
        +get_socket(index)
        +add_sockets(sockets)
        +create_in_world()
    }

    class PGBlockSocket {
        +positive_road: Road
        +negative_road: Road
        +index: str
        +set_index(block_name, index)
        +is_socket_node(road_node)
        +get_socket_in_reverse()
        +get_positive_lanes(global_network)
        +get_negative_lanes(global_network)
    }

    PGBlock --> PGBlockSocket: has multiple
    PGBlock --> PGBlockSocket: has pre_block_socket
```

A `PGBlock` represents a road segment or intersection and has the following key components:

- `pre_block_socket`: The socket connecting this block to a previous block
- `_sockets`: Collection of sockets that can connect to future blocks
- `_sample_topology()`: Method to determine the internal road structure of the block
- `create_in_world()`: Method to create the visual representation of the block

Sources: [metadrive/component/pgblock/pg_block.py:62-358]()

### Block Sockets

`PGBlockSocket` enables connection between blocks:

```python
class PGBlockSocket:
    """
    A pair of roads in reverse direction
    Positive_road is right road, and Negative road is left road on which cars drive in reverse direction
    BlockSocket is a part of block used to connect other blocks
    """
    def __init__(self, positive_road: Road, negative_road: Road = None):
        self.positive_road = positive_road
        self.negative_road = negative_road if negative_road else None
        self.index = None
```

Each socket contains:
- A positive road (right road)
- A negative road (left road, where vehicles drive in the opposite direction)
- An index to identify it within a block

Sources: [metadrive/component/pgblock/pg_block.py:19-61]()

## Navigation on Road Networks

Navigation in MetaDrive is primarily handled by the `NodeNetworkNavigation` class, which provides route finding and tracking functionality:

```mermaid
flowchart TD
    subgraph "Navigation System"
        ResetNav["Reset Navigation"] --> Localization["Localize Vehicle"]
        Localization --> AssignTask["Auto-assign Destination"]
        AssignTask --> SetRoute["Set Route"]
        
        SetRoute --> ShortestPath["Find Shortest Path"]
        ShortestPath --> UpdateNavInfo["Update Navigation Info"]
        
        subgraph "During Simulation"
            UpdatePos["Update Position"] --> UpdateCheckpoints["Update Checkpoints"]
            UpdateCheckpoints --> ComputeCompletion["Compute Route Completion"]
            ComputeCompletion --> NavigationInfo["Generate Navigation Information"]
        end
    end
```

### Route Finding

Routes are found using the `shortest_path` method in the road network:

```python
def set_route(self, current_lane_index: str, destination: str):
    """
    Find the shortest path from start road to the end road.
    """
    self.spawn_road = current_lane_index[:-1]
    self.checkpoints = self.map.road_network.shortest_path(current_lane_index, destination)
    self._target_checkpoints_index = [0, 1]
    # update routing info
    if len(self.checkpoints) <= 2:
        self.checkpoints = [current_lane_index[0], current_lane_index[1]]
        self._target_checkpoints_index = [0, 0]
    assert len(self.checkpoints) >= 2, "Can not find a route from {} to {}".format(current_lane_index[0], destination)
    self.final_road = Road(self.checkpoints[-2], self.checkpoints[-1])
    final_lanes = self.final_road.get_lanes(self.map.road_network)
    self.final_lane = final_lanes[-1]
```

Sources: [metadrive/component/navigation_module/node_network_navigation.py:94-116]()

### Route Tracking and Completion

Navigation keeps track of vehicle progress along the route:

```python
# Compute the total length of the route for computing route completion
self.total_length = 0.0
self.travelled_length = 0.0
self._last_long_in_ref_lane = 0.0
for ckpt1, ckpt2 in zip(self.checkpoints[:-1], self.checkpoints[1:]):
    self.total_length += self.map.road_network.graph[ckpt1][ckpt2][0].length
```

The route completion is calculated as the ratio of distance traveled to total route length:

```python
@property
def route_completion(self):
    """Return the route completion at this moment."""
    return self.travelled_length / self.total_length
```

Sources: [metadrive/component/navigation_module/node_network_navigation.py:136-141](), [metadrive/component/navigation_module/node_network_navigation.py:366-370]()

### Navigation Information

The navigation system provides detailed information to guide vehicles:

1. **Checkpoint information**:
   - Relative position of checkpoints
   - Lane properties at checkpoints (curvature, etc.)

2. **Lane information**:
   - Current lane width and number
   - Lane boundaries and road geometry

Sources: [metadrive/component/navigation_module/node_network_navigation.py:288-347]()

## Map Features and Serialization

MetaDrive can export map features in a standardized format for visualization or external processing:

```python
def get_map_features(self, interval=2):
    # Find entry/exit points for each node
    entries, exits = find_entry_exit()
    
    ret = {}
    for _from, _to_dict in self.graph.items():
        for _to, lanes in _to_dict.items():
            for k, lane, in enumerate(lanes):
                # Get neighbors for each lane
                left_n = ["{}".format(l.index) for l in lanes[:k]]
                right_n = ["{}".format(l.index) for l in lanes[k + 1:]]
                id = "{}".format(lane.index)
                
                # Store features
                ret[id] = {
                    SD.POLYLINE: lane.get_polyline(interval),
                    SD.POLYGON: lane.polygon,
                    SD.LEFT_NEIGHBORS: left_n,
                    SD.RIGHT_NEIGHBORS: right_n,
                    SD.ENTRY: entries.get(_from, []),
                    SD.EXIT: exits.get(_to, []),
                    SD.TYPE: lane.metadrive_type,
                    "speed_limit_kmh": lane.speed_limit
                }
    return ret
```

Sources: [metadrive/component/road_network/node_road_network.py:280-323]()

### Lane Boundary Information

MetaDrive also provides detailed information about lane boundaries for rendering and detection:

```python
def get_boundary_line_vector(self, interval):
    map = self
    ret = {}
    for _from in map.road_network.graph.keys():
        decoration = True if _from == Decoration.start else False
        for _to in map.road_network.graph[_from].keys():
            for l in map.road_network.graph[_from][_to]:
                sides = 2 if l is map.road_network.graph[_from][_to][-1] or decoration else 1
                for side in range(sides):
                    type = l.line_types[side]
                    if type == PGLineType.NONE:
                        continue
                    color = l.line_colors[side]
                    line_type = self.get_line_type(type, color)
                    lateral = l.width / 2
                    if side == 0:
                        lateral *= -1
                    ret["{}_{}".format(l.index, side)] = {
                        "type": line_type,
                        "polyline": l.get_polyline(interval, lateral),
                        "speed_limit_kmh": l.speed_limit
                    }
    return ret
```

Sources: [metadrive/component/map/pg_map.py:132-169]()

## Conclusion

MetaDrive's road network and map system provides a flexible foundation for creating diverse driving scenarios. The combination of procedural generation and support for imported maps makes it suitable for both research and real-world simulation tasks.

---

# Page: Procedural Block System

# Procedural Block System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/debug_mode.ipynb](documentation/source/debug_mode.ipynb)
- [metadrive/component/block/base_block.py](metadrive/component/block/base_block.py)
- [metadrive/component/pgblock/pg_block.py](metadrive/component/pgblock/pg_block.py)
- [metadrive/component/road_network/base_road_network.py](metadrive/component/road_network/base_road_network.py)
- [metadrive/component/road_network/edge_road_network.py](metadrive/component/road_network/edge_road_network.py)
- [metadrive/component/road_network/node_road_network.py](metadrive/component/road_network/node_road_network.py)
- [metadrive/component/sensors/rgb_camera.py](metadrive/component/sensors/rgb_camera.py)
- [metadrive/component/sensors/semantic_camera.py](metadrive/component/sensors/semantic_camera.py)
- [metadrive/engine/core/sky_box.py](metadrive/engine/core/sky_box.py)
- [metadrive/tests/test_component/test_lane_line_detector.py](metadrive/tests/test_component/test_lane_line_detector.py)
- [metadrive/tests/test_export_record_scenario/test_connectivity.py](metadrive/tests/test_export_record_scenario/test_connectivity.py)
- [metadrive/tests/test_functionality/_test_load_carla_town.py](metadrive/tests/test_functionality/_test_load_carla_town.py)
- [metadrive/tests/test_functionality/test_memory_leak_engine.py](metadrive/tests/test_functionality/test_memory_leak_engine.py)
- [metadrive/tests/test_functionality/test_memory_leak_pg_map.py](metadrive/tests/test_functionality/test_memory_leak_pg_map.py)
- [metadrive/tests/test_functionality/test_read_data.py](metadrive/tests/test_functionality/test_read_data.py)
- [metadrive/tests/vis_functionality/vis_rgb_cam.py](metadrive/tests/vis_functionality/vis_rgb_cam.py)
- [metadrive/third_party/simplepbr/__init__.py](metadrive/third_party/simplepbr/__init__.py)
- [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl](metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl)
- [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl](metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl)
- [metadrive/utils/config.py](metadrive/utils/config.py)

</details>



## Purpose and Scope

The Procedural Block System is MetaDrive's core mechanism for generating infinite, randomized road networks. It provides a modular, composable architecture where road segments (called **blocks**) connect through standardized interfaces (called **sockets**) to form complex driving scenarios. This system enables procedural generation of maps by chaining together pre-defined block types (straight roads, curves, intersections, roundabouts) while maintaining topological validity.

This page covers the block abstraction, socket connection mechanism, topology sampling, and the construction pipeline that transforms abstract block definitions into physical entities with lanes, lane lines, sidewalks, and collision geometry. For the graph structures that blocks build, see [Road Network Representations](#7.1). For the visual/physical terrain rendering, see [Terrain System](#7.3).

Sources: [metadrive/component/block/base_block.py:37-43](), [metadrive/component/pgblock/pg_block.py:19-76]()

---

## Block System Architecture

```mermaid
graph TB
    subgraph "Block Hierarchy"
        BaseBlock["BaseBlock<br/>(Abstract Base Class)"]
        PGBlock["PGBlock<br/>(Procedural Generation Base)"]
        FirstPGBlock["FirstPGBlock"]
        Straight["Straight"]
        Curve["Curve"]
        Intersection["Intersection"]
        Roundabout["Roundabout"]
        
        BaseBlock --> PGBlock
        PGBlock --> FirstPGBlock
        PGBlock --> Straight
        PGBlock --> Curve
        PGBlock --> Intersection
        PGBlock --> Roundabout
    end
    
    subgraph "Core Components"
        BlockNetwork["block_network<br/>(NodeRoadNetwork)<br/>Local lane graph"]
        GlobalNetwork["_global_network<br/>(NodeRoadNetwork)<br/>World lane graph"]
        Sockets["_sockets<br/>(OrderedDict)<br/>Connection points"]
        RespawnRoads["_respawn_roads<br/>(List[Road])<br/>Vehicle spawn points"]
    end
    
    subgraph "Geometry"
        Lanes["Lanes<br/>(ConvexHull physics)"]
        LaneLines["Lane Lines<br/>(BulletGhostBody)"]
        Sidewalks["Sidewalks<br/>(TriangleMesh)"]
        Crosswalks["Crosswalks<br/>(TriangleMesh)"]
    end
    
    PGBlock --> BlockNetwork
    PGBlock --> GlobalNetwork
    PGBlock --> Sockets
    PGBlock --> RespawnRoads
    
    PGBlock --> Lanes
    PGBlock --> LaneLines
    PGBlock --> Sidewalks
    PGBlock --> Crosswalks
```

**Block Hierarchy**: Each block type inherits from `BaseBlock` or `PGBlock`, implementing specific topology generation logic. Blocks are identified by a single-character `ID` (e.g., "S" for straight, "C" for curve) that becomes part of node names in the road network.

**Components**:
- `block_network`: Local `NodeRoadNetwork` containing lanes created by this block
- `_global_network`: Reference to world-level road network; local networks are merged into it
- `_sockets`: Connection points where other blocks can attach
- `_respawn_roads`: Roads suitable for spawning traffic vehicles

**Geometry**: Each block constructs physical and visual geometry for lanes (drivable surfaces), lane lines (markings), sidewalks (elevated boundaries), and crosswalks (pedestrian areas).

Sources: [metadrive/component/block/base_block.py:37-88](), [metadrive/component/pgblock/pg_block.py:62-127]()

---

## PGBlockSocket: Connection Interface

### Socket Structure

```mermaid
graph LR
    subgraph "Socket Definition"
        Socket["PGBlockSocket"]
        PosRoad["positive_road<br/>(Road)<br/>Right lane direction"]
        NegRoad["negative_road<br/>(Road)<br/>Left lane direction"]
        Index["index<br/>(str)<br/>&quot;blockName-socketN&quot;"]
        
        Socket --> PosRoad
        Socket --> NegRoad
        Socket --> Index
    end
    
    subgraph "Road Structure"
        Road["Road(start_node, end_node)"]
        StartNode["start_node: str"]
        EndNode["end_node: str"]
        
        Road --> StartNode
        Road --> EndNode
    end
    
    PosRoad -.is.-> Road
    NegRoad -.is.-> Road
```

A `PGBlockSocket` represents a bidirectional connection point between blocks. It consists of two `Road` objects representing opposite traffic directions:

| Property | Type | Description |
|----------|------|-------------|
| `positive_road` | `Road` | Right-hand road, normal traffic direction |
| `negative_road` | `Road` | Left-hand road, reverse traffic direction |
| `index` | `str` | Unique identifier: `"{blockName}-socket{N}"` |

The socket abstraction allows blocks to connect without knowing the internal lane structure of adjacent blocks. When a block is created, it receives a `pre_block_socket` from the previous block, providing the lanes it should connect to.

Sources: [metadrive/component/pgblock/pg_block.py:19-60]()

### Socket Connection Methods

```python
# Creating a socket from a positive road
socket = PGBlockSocket.create_socket_from_positive_road(positive_road)

# Getting lanes from a socket
positive_lanes = socket.get_positive_lanes(global_network)
negative_lanes = socket.get_negative_lanes(global_network)

# Reversing a socket for connection in opposite direction
reversed_socket = socket.get_socket_in_reverse()
```

Key methods defined in [metadrive/component/pgblock/pg_block.py:44-59]():
- `get_socket_in_reverse()`: Returns new socket with swapped positive/negative roads
- `is_same_socket(other)`: Checks if two sockets reference the same roads
- `get_positive_lanes(global_network)`: Retrieves actual lane objects from the road
- `get_negative_lanes(global_network)`: Retrieves lanes in reverse direction

Sources: [metadrive/component/pgblock/pg_block.py:19-60]()

---

## Block Construction Pipeline

```mermaid
graph TB
    Start["construct_block()"]
    SampleParams["sample_parameters()<br/>(from config space)"]
    SampleTopo["_sample_topology()<br/>(implemented by subclass)"]
    MergeNetwork["_global_network.add(block_network)"]
    CreateWorld["_create_in_world()<br/>(create NodePaths & Geom)"]
    AttachWorld["attach_to_world()<br/>(add to physics & render)"]
    
    Start --> SampleParams
    SampleParams --> SampleTopo
    SampleTopo --> MergeNetwork
    MergeNetwork --> CreateWorld
    CreateWorld --> AttachWorld
    
    subgraph "_create_in_world() Details"
        CreateLanes["_construct_lane()<br/>(BulletConvexHull)"]
        CreateLines["_construct_lane_line_in_block()<br/>(BulletGhostBody)"]
        CreateSidewalks["_construct_sidewalk()<br/>(BulletTriangleMesh)"]
        CreateCrosswalks["_construct_crosswalk()<br/>(BulletGhostBody)"]
        
        CreateWorld --> CreateLanes
        CreateWorld --> CreateLines
        CreateWorld --> CreateSidewalks
        CreateWorld --> CreateCrosswalks
    end
    
    style SampleTopo fill:#f9f9f9
    style CreateWorld fill:#f0f0f0
```

The block construction process follows a strict pipeline defined in [metadrive/component/block/base_block.py:95-130]():

### 1. Parameter Sampling
The block samples parameters from its `PARAMETER_SPACE` (not shown) or accepts `extra_config` overrides. This determines properties like lane width, number of lanes, curve radius, etc.

### 2. Topology Sampling
The abstract method `_sample_topology()` must be implemented by each block subclass. This method:
- Creates lane geometries and adds them to `self.block_network`
- Establishes connections between lanes (predecessors/successors)
- Identifies respawn roads for traffic generation
- Creates new sockets for connecting subsequent blocks
- Returns `True` if topology is valid (no intersections with existing network)

Sources: [metadrive/component/block/base_block.py:89-93](), [metadrive/component/pgblock/pg_block.py:128-134]()

### 3. Network Merging
The local `block_network` is merged into the global network via `_global_network.add(self.block_network, no_same_node)`. This makes the block's lanes queryable by the navigation system.

Sources: [metadrive/component/block/base_block.py:122]()

### 4. World Creation
The `_create_in_world()` method constructs the visual and physical representation:

**Node Path Structure**:
```
block.origin (NodePath)
├── lane_line_node_path (RigidBodyCombiner)
│   └── lane line segments (BulletGhostBody)
├── sidewalk_node_path (RigidBodyCombiner)
│   └── sidewalk meshes (BulletTriangleMesh)
├── crosswalk_node_path (RigidBodyCombiner)
│   └── crosswalk meshes (BulletGhostBody)
└── lane_node_path (RigidBodyCombiner)
    └── lane physics bodies (BulletConvexHull)
```

The `RigidBodyCombiner` nodes are flattened and collected after construction to improve rendering performance.

Sources: [metadrive/component/block/base_block.py:211-274]()

### 5. Geometry Construction Details

The `create_in_world()` method (implemented by subclasses like `PGBlock`) iterates through the block's road network and constructs geometry:

```python
# From pg_block.py:248-265
for _from, to_dict in graph.items():
    for _to, lanes in to_dict.items():
        for _id, lane in enumerate(lanes):
            # Construct lane physics body
            self._construct_lane(lane, (_from, _to, _id))
            
            # Construct lane lines (decide which sides to draw)
            choose_side = [True, True] if _id == len(lanes) - 1 else [True, False]
            self._construct_lane_line_in_block(lane, choose_side)

# Then construct sidewalks and crosswalks
self._construct_sidewalk()
self._construct_crosswalk()
```

Sources: [metadrive/component/pgblock/pg_block.py:248-265]()

---

## Lane Construction

### Lane Physics Bodies

Each lane creates a `BulletConvexHullShape` from its polygon for localization queries. This allows the vehicle to determine which lane it's currently on:

```mermaid
graph LR
    Lane["AbstractLane<br/>(geometry)"]
    Polygon["lane.polygon<br/>(List[Point2D])"]
    ConvexHull["BulletConvexHullShape"]
    RigidBody["BaseRigidBodyNode<br/>(lane_index, metadrive_type)"]
    
    Lane --> Polygon
    Polygon --> ConvexHull
    ConvexHull --> RigidBody
    
    RigidBody --> Static["setStatic(True)"]
    RigidBody --> Kinematic["setKinematic(False)"]
```

The construction process in [metadrive/component/block/base_block.py:431-468]():
1. If `lane.need_lane_localization` is False, skip construction
2. Extract polygon vertices from `lane.polygon`
3. Optionally clip polygon to map bounds if `cull_lanes_outside_map` is enabled
4. For each vertex, create two 3D points (top at z=0, bottom at z=-0.1) to form a thin volume
5. Add all points to `BulletConvexHullShape`
6. Attach shape to `BaseRigidBodyNode` with the lane's index and type
7. Mark as static (non-moving) and add to `static_nodes` list

Sources: [metadrive/component/block/base_block.py:431-468]()

---

## Lane Line Construction

Lane lines serve both visual (marking boundaries) and functional (collision detection) purposes. They use `BulletGhostBody` for collision without physical response:

### Line Type Classification

| Line Type | Collision Mask | Visual Style | Purpose |
|-----------|----------------|--------------|---------|
| `PGLineType.CONTINUOUS` | `CONTINUOUS_COLLISION_MASK` | Solid line | Lane boundaries, no crossing |
| `PGLineType.BROKEN` | `BROKEN_COLLISION_MASK` | Dashed line | Lane boundaries, crossing allowed |
| `PGLineType.SIDE` | `CONTINUOUS_COLLISION_MASK` | Solid line + sidewalk | Road edge |
| `PGLineType.GUARDRAIL` | `CONTINUOUS_COLLISION_MASK` | Solid line + elevated sidewalk | Protected edge |
| `PGLineType.NONE` | N/A | None | No marking |

Sources: [metadrive/component/pgblock/pg_block.py:330-358]()

### Line Segment Construction

```mermaid
graph TB
    GetPoints["lane.get_polyline(seg_len, lateral)"]
    CheckBroken{"line_type == BROKEN?"}
    ConstructContinuous["_construct_continuous_line()<br/>(all segments)"]
    ConstructBroken["_construct_broken_line()<br/>(every other segment)"]
    CreateSegment["_construct_lane_line_segment()"]
    
    GetPoints --> CheckBroken
    CheckBroken -->|No| ConstructContinuous
    CheckBroken -->|Yes| ConstructBroken
    
    ConstructContinuous --> CreateSegment
    ConstructBroken --> CreateSegment
    
    subgraph "Segment Physics"
        CreateGhost["BaseGhostBodyNode<br/>(line type)"]
        CreateBox["BulletBoxShape<br/>(length/2, width/4, height)"]
        SetPosition["setPos(middle, height/2)"]
        SetOrientation["setQuat(rotation)"]
        
        CreateSegment --> CreateGhost
        CreateGhost --> CreateBox
        CreateGhost --> SetPosition
        CreateGhost --> SetOrientation
    end
```

For each lane line (left and right), the block:
1. Samples points along the lane at `lateral` offset (±width/2)
2. For continuous lines: creates segments between each consecutive point pair
3. For broken lines: creates segments only at even indices (dashed effect)
4. Each segment is a `BulletBoxShape` oriented along the segment direction

Sources: [metadrive/component/pgblock/pg_block.py:267-288](), [metadrive/component/block/base_block.py:470-519]()

---

## Sidewalk and Crosswalk Construction

### Sidewalk Generation

Sidewalks are generated from lane boundaries and stored as polygons before mesh construction:

```python
# Sidewalk polygon generation (pg_block.py:290-328)
polygon = []
longs = np.arange(0, lane.length + SIDEWALK_LENGTH, SIDEWALK_LENGTH)
start_lat = +lane.width_at(0) / 2 + 0.2  # Offset from lane edge
side_lat = start_lat + SIDEWALK_WIDTH

# Sample outer edge
for longitude in longs:
    point = lane.position(longitude, side_lat)
    polygon.append([point[0], point[1]])

# Sample inner edge (reversed)
for longitude in reversed(longs):
    point = lane.position(longitude, start_lat)
    polygon.append([point[0], point[1]])
```

The polygon is then extruded vertically with thickness `SIDEWALK_THICKNESS` (or `GUARDRAIL_HEIGHT` for guardrails) and converted to a `BulletTriangleMeshShape` with `CollisionGroup.Sidewalk` mask.

Sources: [metadrive/component/pgblock/pg_block.py:290-328](), [metadrive/component/block/base_block.py:362-397]()

### Crosswalk Construction

Crosswalks follow a similar pattern but use `BaseGhostBodyNode` instead of rigid bodies, allowing vehicles to pass through while detecting contact. They are positioned at z=1.5 to avoid z-fighting with sidewalks.

Crosswalk meshes are only visible in semantic camera views (tagged with `Semantics.CROSSWALK`), not in RGB cameras when SimplePBR is active.

Sources: [metadrive/component/block/base_block.py:399-429]()

---

## Block Node Naming Convention

Blocks use a hierarchical naming scheme for road nodes to maintain unique identities across the global network:

```mermaid
graph LR
    BlockIndex["block_index<br/>(int)<br/>e.g., 5"]
    BlockID["ID<br/>(char)<br/>e.g., 'C' for Curve"]
    PartIndex["PART_IDX<br/>(int)<br/>Sub-component index"]
    RoadIndex["ROAD_IDX<br/>(int)<br/>Road within part"]
    
    NodeName["Node Name Format:<br/>&quot;{block_index}{ID}{PART_IDX}-{ROAD_IDX}-&quot;"]
    
    BlockIndex --> NodeName
    BlockID --> NodeName
    PartIndex --> NodeName
    RoadIndex --> NodeName
    
    Example["Example: &quot;5C2-3-&quot;<br/>Block 5, Curve, Part 2, Road 3"]
    NodeName -.example.-> Example
```

The `road_node()` and `node()` methods generate these names:

```python
# From pg_block.py:226-234
def road_node(self, part_idx: int, road_idx: int) -> str:
    return self.node(self.block_index, part_idx, road_idx)

@classmethod
def node(cls, block_idx: int, part_idx: int, road_idx: int) -> str:
    return str(block_idx) + cls.ID + str(part_idx) + cls.DASH + str(road_idx) + cls.DASH
```

This naming ensures that:
- Each road node is globally unique
- Node names encode the block structure
- Navigation can identify which block a vehicle is in
- Road networks can be merged without conflicts

Sources: [metadrive/component/pgblock/pg_block.py:211-234]()

---

## Block Assembly Example

### Connecting Blocks via Sockets

```mermaid
sequenceDiagram
    participant PM as PGMapManager
    participant B1 as Block 1 (Straight)
    participant B2 as Block 2 (Curve)
    participant GN as Global Network
    
    PM->>B1: construct_block(root_np, physics_world)
    B1->>B1: _sample_topology()
    B1->>B1: Create lanes, roads
    B1->>B1: Create output sockets
    B1->>GN: Add block_network to global
    B1-->>PM: Return socket[0]
    
    PM->>B2: new Block(pre_block_socket=B1.socket[0])
    B2->>B2: Get positive_lanes from socket
    B2->>B2: _sample_topology() connects to socket lanes
    B2->>B2: Create new output sockets
    B2->>GN: Add block_network to global
    B2-->>PM: Return socket[0]
    
    PM->>PM: Continue with next block...
```

The assembly process:
1. **First Block**: `FirstPGBlock` creates initial roads and sockets without a predecessor
2. **Subsequent Blocks**: Receive a `pre_block_socket` from the previous block
3. **Socket Usage**: The new block's `_try_plug_into_previous_block()` method:
   - Retrieves lanes from `pre_block_socket`
   - Creates lanes that geometrically connect to those lanes
   - Establishes predecessor/successor relationships in the road network
   - Creates new sockets for the next block to connect to
4. **Network Integration**: Each block's local network merges into the global network
5. **Validation**: If topology sampling detects intersections with existing roads, it returns `False` and the block is discarded

Sources: [metadrive/component/pgblock/pg_block.py:77-127](), [metadrive/component/pgblock/pg_block.py:185-189]()

---

## Coordinate Systems and Semantics

### Semantic Tagging

Block components are tagged for semantic camera rendering:

| Component | Semantic Tag | Visibility |
|-----------|-------------|------------|
| Sidewalk | `Semantics.SIDEWALK.label` | SemanticCam only |
| Crosswalk | `Semantics.CROSSWALK.label` | SemanticCam only |
| Lane Lines | Various (`LINE_SOLID_SINGLE_WHITE`, etc.) | SemanticCam only |
| Lanes | Lane type (e.g., `LANE_SURFACE_STREET`) | SemanticCam only |

These tags are set via `setTag(CameraTagStateKey.Semantic, tag_value)` and rendered with flat colors in `SemanticCamera` by applying special `RenderState` configurations.

Sources: [metadrive/component/block/base_block.py:262](), [metadrive/component/sensors/semantic_camera.py:31-68]()

### Camera Masking

Block geometry visibility is controlled via `CamMask`:
- Lane lines: Hidden from all cameras except `CamMask.SemanticCam`
- Sidewalks: Visible in all cameras (textured with `sidewalk/color.png`)
- Crosswalks: Hidden from RGB cameras when SimplePBR is active
- Shadow casting: All blocks hidden from `CamMask.Shadow`

Sources: [metadrive/component/block/base_block.py:230-254]()

---

## Memory Management and Cleanup

### Block Destruction

Blocks must be explicitly destroyed to free resources:

```mermaid
graph TB
    Destruct["destruct_block(physics_world)"]
    ClearTopo["_clear_topology()<br/>Clear road network"]
    Detach["detach_from_world()<br/>Remove from physics/render"]
    RemoveNode["origin.removeNode()<br/>Delete NodePath"]
    ClearLists["Clear dynamic_nodes, static_nodes"]
    DestroyObjects["Destroy all _block_objects"]
    
    Destruct --> ClearTopo
    Destruct --> Detach
    Destruct --> RemoveNode
    Destruct --> ClearLists
    Destruct --> DestroyObjects
    
    ClearTopo --> GlobalSub["_global_network -= self.block_network"]
    ClearTopo --> LocalClear["block_network.graph.clear()"]
```

The destruction process [metadrive/component/block/base_block.py:161-174]():
1. Removes the block's roads from the global network
2. Clears the local `block_network.graph`
3. Detaches all physics bodies from the physics world
4. Removes rendering NodePaths from the scene graph
5. Destroys individual block objects (decorations, signs, etc.)
6. Clears sidewalk and crosswalk dictionaries

**Important**: Blocks are not automatically garbage collected. The map manager must explicitly call `destruct_block()` when removing blocks from the simulation.

Sources: [metadrive/component/block/base_block.py:161-174](), [metadrive/component/block/base_block.py:340-352]()

---

## Performance Optimizations

### RigidBodyCombiner

All lane lines, lanes, sidewalks, and crosswalks within a block are grouped under `RigidBodyCombiner` nodes and flattened with `flattenStrong()` + `node().collect()`. This reduces draw calls and physics queries by combining static geometry into optimized structures.

Sources: [metadrive/component/block/base_block.py:218-252]()

### Lazy Collision Construction

Lanes only construct physics bodies if `lane.need_lane_localization` is True. Some lanes (e.g., decoration lanes) skip physics entirely, saving memory and physics world complexity.

Sources: [metadrive/component/block/base_block.py:438]()

### Polygon Clipping

When `cull_lanes_outside_map` is enabled, lane polygons are clipped to the map bounds using `TerrainProperty.clip_polygon()`. This prevents constructing geometry far outside the visible/relevant area, improving both physics and rendering performance.

Sources: [metadrive/component/block/base_block.py:441-446]()

---

## Integration with Other Systems

The procedural block system interfaces with:

- **PGMapManager** [see Environment Types](#4.1): Orchestrates block creation, maintains the block sequence, handles block recycling for infinite maps
- **NodeRoadNetwork** [see Road Network Representations](#7.1): Provides the graph structure blocks populate with lanes
- **VehicleAgentManager** [see Agent Management and Control](#8.1): Uses `_respawn_roads` to spawn vehicles on valid roads
- **Navigation**: Queries the global road network built by blocks to compute routes
- **Physics World**: Registers static collision bodies for lane localization and boundary detection
- **Terrain System** [see Terrain System](#7.3): Blocks provide semantic information that terrain shaders use for coloring

Sources: [metadrive/component/block/base_block.py:1-352](), [metadrive/component/pgblock/pg_block.py:1-359]()

---

# Page: Terrain System

# Terrain System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)

</details>



## Purpose and Scope

The Terrain System converts road network data into physical 3D terrain, providing both collision surfaces for physics simulation and visual meshes for rendering. It generates heightfield-based terrain from map data, applies semantic attributes for texture splatting, and manages the integration between Bullet physics collision shapes and Panda3D rendering meshes.

For information about road network representations that feed into the terrain system, see [Road Network Representations](#7.1). For procedural block generation, see [Procedural Block System](#7.2). For detailed shader implementation, see [Terrain Shaders](#7.4).

## Architecture Overview

The Terrain System is implemented in the `Terrain` class, which serves as a `BaseObject` and manages both collision and visual terrain representations:

```mermaid
graph TB
    subgraph "Terrain Class"
        Terrain["Terrain<br/>(BaseObject)"]
        PlaneCollision["plane_collision_terrain<br/>(BulletPlaneShape)"]
        MeshCollision["mesh_collision_terrain<br/>(BulletHeightfieldShape)"]
        MeshVisual["_mesh_terrain<br/>(ShaderTerrainMesh)"]
    end
    
    subgraph "Input Sources"
        BaseMap["BaseMap.get_height_map()"]
        SemanticMap["BaseMap.get_semantic_map()"]
        HeightfieldImg["heightfield_img<br/>(base terrain)"]
    end
    
    subgraph "Textures"
        SemanticTex["semantic_tex<br/>(attribute map)"]
        HeightfieldTex["heightfield_tex<br/>(elevation data)"]
        RoadTex["road_texture<br/>grass_tex<br/>rock_tex"]
    end
    
    subgraph "Physics Integration"
        BulletWorld["PhysicsWorld"]
        BulletShape["BulletHeightfieldShape"]
    end
    
    subgraph "Rendering Integration"
        RenderNP["engine.render"]
        ShaderSystem["Terrain Shaders<br/>(terrain.frag.glsl)"]
    end
    
    BaseMap --> Terrain
    SemanticMap --> Terrain
    HeightfieldImg --> Terrain
    
    Terrain --> PlaneCollision
    Terrain --> MeshCollision
    Terrain --> MeshVisual
    
    Terrain --> SemanticTex
    Terrain --> HeightfieldTex
    Terrain --> RoadTex
    
    MeshCollision --> BulletShape
    BulletShape --> BulletWorld
    
    MeshVisual --> ShaderSystem
    MeshVisual --> RenderNP
    
    SemanticTex --> ShaderSystem
    HeightfieldTex --> ShaderSystem
    RoadTex --> ShaderSystem
```

**Sources:** [metadrive/engine/core/terrain.py:29-94]()

## Terrain Generation Pipeline

The terrain generation follows a multi-stage pipeline during `reset()`:

```mermaid
graph LR
    subgraph "Stage 1: Height Field"
        GetDrivable["get_drivable_region()<br/>from map"]
        ModifyBase["Modify heightfield_img<br/>with drivable area"]
    end
    
    subgraph "Stage 2: Collision"
        GenCollision["_generate_collision_mesh()<br/>BulletHeightfieldShape"]
    end
    
    subgraph "Stage 3: Semantics"
        GenSemantic["get_terrain_semantics()<br/>from map"]
        FillTexture["semantic_tex.setRamImage()"]
    end
    
    subgraph "Stage 4: Visual"
        PrepareHeight["heightfield_tex.setRamImage()"]
        GenMesh["_generate_mesh_vis_terrain()<br/>ShaderTerrainMesh"]
    end
    
    subgraph "Stage 5: Attachment"
        SetPos["set_position()<br/>center terrain"]
        Attach["attach_to_world()"]
    end
    
    GetDrivable --> ModifyBase
    ModifyBase --> GenCollision
    ModifyBase --> GenSemantic
    GenSemantic --> FillTexture
    ModifyBase --> PrepareHeight
    FillTexture --> GenMesh
    PrepareHeight --> GenMesh
    GenMesh --> SetPos
    SetPos --> Attach
```

**Sources:** [metadrive/engine/core/terrain.py:107-169]()

## Configuration and Modes

The Terrain System operates in two collision modes and an optional visual rendering mode:

| Configuration Parameter | Type | Purpose | Default |
|------------------------|------|---------|---------|
| `use_mesh_terrain` | bool | Use 3D heightfield collision | False |
| `full_size_mesh` | bool | Collision mesh covers full terrain or just roads | False |
| `height_scale` | float | Vertical scaling factor for heightfield | Varies |
| `drivable_area_extension` | float | Extend road collision area (meters) | Config-dependent |
| `show_terrain` | bool | Enable visual terrain rendering | True |

**Plane Mode:** Uses `BulletPlaneShape` for a flat infinite collision plane. Simple and performant but no elevation changes.

**Mesh Mode:** Uses `BulletHeightfieldShape` for 3D terrain collision. Enables hills, valleys, and elevation-aware physics.

**Sources:** [metadrive/engine/core/terrain.py:40-75]()

## Height Field System

### Base Height Field Loading

The system starts with a pre-generated fractal terrain heightfield:

[metadrive/engine/core/terrain.py:403-410]()

The base heightfield is a 16-bit grayscale image loaded from `textures/terrain/heightfield.png`. It provides random terrain elevation variation around roads. The image is downsampled to match the configured `_terrain_size`.

### Height Field Modification

During `reset()`, the height field is modified to accommodate the current map:

[metadrive/engine/core/terrain.py:117-149]()

**Key Operations:**
1. **Extract Drivable Region:** Call `get_drivable_region()` which queries the map for all lane polygons
2. **Normalize Heights:** Subtract mean drivable area height to center terrain around roads
3. **Flatten Roads:** Set drivable region pixels to `_terrain_offset` (creates flat roads)
4. **Preserve Surroundings:** Non-drivable areas keep fractal terrain elevation

**Sources:** [metadrive/engine/core/terrain.py:597-609]()

## Semantic Map System

### Semantic Map Generation

The semantic map encodes terrain attributes (road, lane line, crosswalk, ground) as color values for texture splatting:

```mermaid
graph TB
    subgraph "BaseMap.get_semantic_map()"
        GetFeatures["get_map_features()<br/>Extract lanes, lines, crosswalks"]
        CreateMask["np.zeros([size, size, 1])<br/>Initialize with GROUND color"]
        FillPolygons["cv2.fillPoly()<br/>Lane polygons → ROAD color"]
        DrawLines["cv2.polylines()<br/>Lane lines → LINE colors"]
        FillCrosswalks["cv2.fillPoly()<br/>Crosswalks with angle encoding"]
    end
    
    GetFeatures --> CreateMask
    CreateMask --> FillPolygons
    FillPolygons --> DrawLines
    DrawLines --> FillCrosswalks
```

**Sources:** [metadrive/component/map/base_map.py:183-278]()

### Semantic Color Encoding

The semantic map uses specific grayscale values to identify terrain types:

| Value Range | Terrain Type | Usage in Shader |
|-------------|--------------|-----------------|
| 0-5 | Ground/Grass | Default terrain textures |
| 6-15 | Yellow Lane Line | Yellow line texture |
| 16-25 | Road Surface | Asphalt texture |
| 26-33 | White Lane Line | White line texture |
| 40-221 | Crosswalk | Rotated stripe pattern (angle encoded) |

For crosswalks, the value encodes rotation angle: `angle = (value - 40) * 2 / 180 * π`

**Sources:** [metadrive/component/map/base_map.py:255-274](), [metadrive/shaders/terrain.frag.glsl:114-130]()

### Texture Upload to GPU

The semantic map is uploaded as a texture for shader access:

[metadrive/engine/core/terrain.py:82-84](), [metadrive/engine/core/terrain.py:159-161]()

## Collision Mesh Generation

### Plane Collision Terrain

For flat terrain without elevation, a simple plane is used:

[metadrive/engine/core/terrain.py:171-189]()

The `BulletPlaneShape` creates an infinite horizontal plane at Z=0 with friction coefficient 0.9. This is computationally efficient for scenarios where elevation doesn't matter.

### Mesh Collision Terrain

For 3D terrain with elevation, a heightfield collision shape is generated:

[metadrive/engine/core/terrain.py:314-346]()

**Process:**
1. **Flip and Resize:** The heightfield is flipped vertically (OpenGL convention) and resized to add boundary pixels
2. **Save Temporary PNG:** Write heightfield to `run_time_map_mesh_{pid}.png` (deleted after use)
3. **Load as PNMImage:** Panda3D's image format for BulletHeightfieldShape
4. **Create Shape:** `BulletHeightfieldShape(pnm_image, height_scale * 2, ZUp)`
5. **Enable Subdivision:** `setUseDiamondSubdivision(True)` for smoother collision
6. **Attach Node:** Create `BulletRigidBodyNode` and attach to world

The collision mesh uses the same heightfield data as the visual mesh, ensuring physics matches visuals.

**Sources:** [metadrive/engine/core/terrain.py:314-346]()

## Visual Mesh Generation

### ShaderTerrainMesh Setup

The visual terrain uses Panda3D's `ShaderTerrainMesh` for LOD-based rendering:

[metadrive/engine/core/terrain.py:191-238]()

**Key Configuration:**
- **Heightfield Texture:** 16-bit texture containing elevation data
- **Target Triangle Width:** Controls LOD - smaller values = more detail (default: 10 pixels)
- **Chunk Size:** Terrain subdivision size (default: 128)
- **Scale:** `(size, size, height_scale)` converts normalized coordinates to world space
- **Position:** Centered at `(-size/2, -size/2, 0)`

### Camera Tag States

The terrain mesh is tagged for multi-pass rendering:

[metadrive/engine/core/terrain.py:230-233]()

This enables different shaders for RGB, depth, and semantic cameras via the camera tag system.

**Sources:** [metadrive/engine/core/terrain.py:230-233]()

## Texture Management

The Terrain System manages multiple texture sets for physically-based rendering:

### Road Textures

[metadrive/engine/core/terrain.py:505-523]()

- **road_texture:** Asphalt diffuse (2K resolution)
- **road_texture_normal:** Normal map for surface detail
- **road_texture_rough:** Roughness/specular map
- **road_tex_ratio:** Tiling frequency (128 * terrain_size / 2048)

### Grass Textures

[metadrive/engine/core/terrain.py:424-446]()

- **grass_tex:** Green grass diffuse (1K resolution)
- **grass_normal:** Grass normal map
- **grass_rough:** Generated as uniform white (smooth)
- **grass_tex_ratio:** Tiling frequency (64 * terrain_size / 512)

### Rock Textures (Two Variants)

[metadrive/engine/core/terrain.py:448-490]()

Two rock texture sets for variation:
- **rock_tex / rock_tex_2:** Different rock/mud diffuse textures
- **rock_normal / rock_normal_2:** Corresponding normal maps
- **rock_rough / rock_rough_2:** Roughness maps

### Crosswalk Texture

[metadrive/engine/core/terrain.py:536-546]()

Generated procedurally by modifying road texture:
- Start with road_texture data
- Paint white stripes every 64 pixels
- Creates zebra crossing pattern

### Texture Configuration

All textures use:
- **Wrap Mode:** `WMRepeat` (V) and `WMMirror` (U) for seamless tiling
- **Filtering:** `FTLinearMipmapLinear` for quality and performance
- **Anisotropic Filtering:** Degree 1 (disabled for performance)

**Sources:** [metadrive/engine/core/terrain.py:412-546]()

## Shader Integration

### Shader Input Binding

The terrain shader receives all textures and parameters as uniforms:

[metadrive/engine/core/terrain.py:240-300]()

**Bound Inputs:**
- **Textures:** All grass/rock/road textures with their normals and roughness
- **Texture Ratios:** Tiling frequencies for each texture type
- **attribute_tex:** The semantic map for texture selection
- **height_scale:** Vertical scaling factor
- **camera:** Camera position for view-dependent effects
- **Semantic Colors:** RGB values for semantic camera rendering

### Shader-Based Texture Splatting

The fragment shader performs texture splatting based on semantic map:

[metadrive/shaders/terrain.frag.glsl:89-168]()

**Splatting Logic:**
1. **Sample Attribute:** Read semantic value from `attribute_tex`
2. **Road Features:** If value > 5, determine road type (yellow line, road, white line, crosswalk)
3. **Natural Terrain:** If value ≤ 5, blend grass/rock based on height and slope
4. **Blend Textures:** Mix diffuse, normal, and roughness maps
5. **Transform Normals:** Convert from tangent space to world space using TBN matrix

**Slope-Based Blending:**
- **Flat areas:** More grass
- **Steep slopes:** More rock
- **High elevation + flat:** Rock variant 2

### Render Pipeline Integration

For advanced rendering, the terrain integrates with the render pipeline:

[metadrive/engine/core/terrain.py:249-252]()

The `terrain_effect.yaml` defines material properties and multi-pass rendering behavior compatible with the render pipeline's deferred shading system.

**Sources:** [metadrive/shaders/terrain_effect.yaml:1-219](), [metadrive/engine/core/terrain.py:249-252]()

## Position Management

The terrain is repositioned each reset to center on the current map:

[metadrive/engine/core/terrain.py:348-364]()

**Position Update:**
- **Visual Mesh:** Offset XY position while keeping Z at 0
- **Collision Mesh:** Position at map center with Z at `height_scale`
- **Environment Probe:** If enabled, position at `(x, y, PROBE_HEIGHT)`

This allows the terrain to follow the vehicle as maps change while maintaining a fixed coordinate frame for the terrain texture.

## Lifecycle Management

### Initialization

[metadrive/engine/core/terrain.py:40-94]()

1. Load base heightfield image
2. Load all texture assets
3. Create semantic and heightfield textures
4. Initialize ShaderTerrainMesh node
5. Detach from world initially (lazy activation)

### Reset

[metadrive/engine/core/terrain.py:107-169]()

1. Detach existing terrain
2. Generate/update plane collision terrain (if needed)
3. Get drivable region from current map
4. Modify heightfield with drivable area
5. Generate collision mesh (if mesh mode)
6. Generate semantic map texture
7. Update heightfield texture
8. Generate visual mesh terrain
9. Set position to map center
10. Attach to world

### Destruction

[metadrive/engine/core/terrain.py:657-726]()

Clears all textures, shader inputs, and node paths. Removes both collision and visual components from the scene.

## Performance Considerations

**Heightfield Resolution:** Default 2048x2048, downsampled from source. Lower values improve performance but reduce detail.

**Semantic Map Resolution:** `size * pixels_per_meter`. Default 8 pixels/meter provides good quality. Higher values increase memory usage.

**Chunk Size:** Default 128. Smaller chunks enable better culling but increase draw calls.

**Target Triangle Width:** Default 10 pixels. Controls LOD aggressiveness. Larger values = fewer triangles = better performance.

**Full Size Mesh:** When disabled, collision mesh only covers drivable area plus extension, reducing collision checks.

**Texture Sizes:** Most textures are 1K or 2K. Could be reduced for lower-end hardware.

**Sources:** [metadrive/engine/core/terrain.py:52-59](), [metadrive/engine/core/terrain.py:219-224]()

## Integration with Map System

The Terrain System depends on `BaseMap` for two critical operations:

### Height Map Query

[metadrive/component/map/base_map.py:281-334]()

Returns a binary mask indicating drivable areas. The terrain uses this to flatten roads while keeping surrounding terrain elevated.

### Semantic Map Query

[metadrive/component/map/base_map.py:183-278]()

Returns a color-coded map encoding lane types, lane lines, and crosswalks. The terrain shader uses this for texture splatting decisions.

Both queries accept a `center_point` to extract a region from the potentially larger map, supporting large-scale scenarios.

**Sources:** [metadrive/component/map/base_map.py:183-334](), [metadrive/engine/core/terrain.py:597-635]()

---

# Page: Terrain Shaders

# Terrain Shaders

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/block/base_block.py](metadrive/component/block/base_block.py)
- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/component/sensors/rgb_camera.py](metadrive/component/sensors/rgb_camera.py)
- [metadrive/component/sensors/semantic_camera.py](metadrive/component/sensors/semantic_camera.py)
- [metadrive/engine/core/sky_box.py](metadrive/engine/core/sky_box.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_rgb_cam.py](metadrive/tests/vis_functionality/vis_rgb_cam.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)
- [metadrive/third_party/simplepbr/__init__.py](metadrive/third_party/simplepbr/__init__.py)
- [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl](metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl)
- [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl](metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl)

</details>



This page documents the GLSL shader system responsible for rendering the terrain surface in MetaDrive. The terrain shader implements texture splatting, physically-based lighting, shadow mapping (PSSM), and fog effects to create realistic ground surfaces that blend roads, grass, and rocky terrain based on semantic map data.

For information about the Terrain class that manages these shaders, see [Terrain System](#7.3). For details on how semantic maps are generated, see [Road Network Representations](#7.1) and [Terrain System](#7.3).

## Overview

The terrain shader system consists of two primary shader variants executed on GPU:

1. **RGB Terrain Shader** ([terrain.frag.glsl:1-264]()) - Renders photorealistic terrain with PBR materials, lighting, and shadows
2. **Semantic Terrain Shader** ([terrain_semantics.frag.glsl:1-102]()) - Renders color-coded semantic segmentation for camera observations

Both shaders process per-fragment data including terrain UV coordinates, heightfield textures for normal calculation, and semantic attribute textures that control texture splatting.

**Sources:** [metadrive/shaders/terrain.frag.glsl:1-10](), [metadrive/shaders/terrain_semantics.frag.glsl:1-10](), [metadrive/engine/core/terrain.py:240-253]()

## Shader Input Architecture

The following diagram shows the data flow from the Terrain class into the shader programs:

```mermaid
graph TB
    subgraph TerrainClass["Terrain Class (Python)"]
        HeightfieldImg["heightfield_img<br/>np.ndarray uint16"]
        SemanticMap["semantic_tex<br/>Panda3D Texture"]
        GrassTex["grass_tex/normal/rough"]
        RockTex["rock_tex/normal/rough"]
        RoadTex["road_tex/normal/rough"]
        CrosswalkTex["crosswalk_tex"]
    end
    
    subgraph ShaderUniforms["Shader Uniforms"]
        ShaderTerrainMesh["ShaderTerrainMesh.heightfield<br/>sampler2D"]
        AttributeTex["attribute_tex<br/>sampler2D"]
        GrassUniform["grass_tex/grass_normal/grass_rough<br/>sampler2D uniforms"]
        RockUniform["rock_tex/rock_normal/rock_rough<br/>sampler2D uniforms"]
        RoadUniform["road_tex/road_normal/road_rough<br/>sampler2D uniforms"]
        TexRatio["grass_tex_ratio/rock_tex_ratio/road_tex_ratio<br/>float uniforms"]
        HeightScale["height_scale<br/>float"]
    end
    
    subgraph FragmentShader["terrain.frag.glsl"]
        TerrainUV["terrain_uv<br/>vec2 in"]
        MainFunction["main()"]
        NormalCalc["Normal Calculation<br/>lines 92-100"]
        TextureSplat["Texture Splatting<br/>lines 110-168"]
        Lighting["Lighting & Shadows<br/>lines 172-239"]
        Output["color<br/>vec4 out"]
    end
    
    HeightfieldImg -->|setRamImage| ShaderTerrainMesh
    SemanticMap -->|setRamImage| AttributeTex
    GrassTex --> GrassUniform
    RockTex --> RockUniform
    RoadTex --> RoadUniform
    
    ShaderTerrainMesh --> NormalCalc
    AttributeTex --> TextureSplat
    GrassUniform --> TextureSplat
    RockUniform --> TextureSplat
    RoadUniform --> TextureSplat
    TexRatio --> TextureSplat
    HeightScale --> NormalCalc
    
    TerrainUV --> NormalCalc
    TerrainUV --> TextureSplat
    
    NormalCalc --> Lighting
    TextureSplat --> Lighting
    Lighting --> Output
```

The shader receives texture inputs configured by the Terrain class in [_set_terrain_shader:240-300](). Each material type (grass, rock, road) has three associated textures: diffuse color, normal map, and roughness map. The `attribute_tex` is a semantic map where pixel values encode which material should be used.

**Sources:** [metadrive/engine/core/terrain.py:240-300](), [metadrive/shaders/terrain.frag.glsl:34-60](), [metadrive/shaders/terrain.frag.glsl:89-90]()

## Texture Splatting System

Texture splatting blends multiple materials based on the semantic attribute texture. The shader reads a red channel value from `attribute_tex` and interprets it as a material identifier:

| Value Range | Material Type | Texture Source |
|-------------|---------------|----------------|
| 0-5 | Natural terrain | Grass/rock blend |
| 6-15 | White lane line | Pure white |
| 16-25 | Road surface | `road_tex` |
| 26-33 | Yellow lane line | Yellow color |
| 40-221 | Crosswalk | `crosswalk_tex` with rotation |

For road surfaces (value > 5), the shader performs direct texture lookup:

```mermaid
graph LR
    AttriTex["attribute_tex.sample()<br/>value = attri.r * 255"]
    ValueCheck{"value range?"}
    WhiteLine["diffuse = vec3(1,1,1)"]
    Road["diffuse = texture(road_tex)"]
    Yellow["diffuse = vec3(1, 0.78, 0)"]
    Crosswalk["diffuse = texture(crosswalk_tex)<br/>with rotation"]
    RoadNormal["normal = texture(road_normal)"]
    
    AttriTex --> ValueCheck
    ValueCheck -->|"< 16"| WhiteLine
    ValueCheck -->|"< 26"| Road
    ValueCheck -->|"< 34"| Yellow
    ValueCheck -->|"> 39"| Crosswalk
    
    WhiteLine --> RoadNormal
    Road --> RoadNormal
    Yellow --> RoadNormal
    Crosswalk --> RoadNormal
```

For natural terrain (value ≤ 5), the shader computes blend weights based on heightfield slope and elevation:

```mermaid
graph TB
    Height["height = avg(h_u0, h_u1, h_v0, h_v1)"]
    Slope["slope = 1.0 - terrain_normal.z"]
    
    RockCalc["rock = saturate(pow(slope, 1.2) * 15)"]
    Rock2Calc["rock_2 = saturate(0.8 * (height-0.07))<br/>* saturate(pow(1-slope, 2)) * 2"]
    GrassCalc["grass = saturate(1 - rock - rock_2)"]
    
    Blend["diffuse = grass_tex * grass<br/>+ rock_tex * rock<br/>+ rock_tex_2 * rock_2"]
    
    Height --> Rock2Calc
    Slope --> RockCalc
    Slope --> Rock2Calc
    
    RockCalc --> GrassCalc
    Rock2Calc --> GrassCalc
    
    GrassCalc --> Blend
```

The blend weights ensure steeper slopes use rock textures while flatter areas use grass. The `rock_2` variant adds visual variety at higher elevations.

**Sources:** [metadrive/shaders/terrain.frag.glsl:110-168](), [metadrive/shaders/terrain.frag.glsl:135-167]()

## Normal Map Calculation

The shader computes per-fragment normals from the heightfield texture using finite differences to calculate tangent and binormal vectors:

```mermaid
graph TB
    subgraph HeightSampling["Height Sampling"]
        PixelSize["pixel_size = vec3(1, -1, 0) / heightfield_size"]
        HU0["h_u0 = sample(uv + pixel_size.yz)"]
        HU1["h_u1 = sample(uv + pixel_size.xz)"]
        HV0["h_v0 = sample(uv + pixel_size.zy)"]
        HV1["h_v1 = sample(uv + pixel_size.zx)"]
    end
    
    subgraph TBNComputation["TBN Matrix"]
        Tangent["tangent = normalize(vec3(1, 0, h_u1 - h_u0))"]
        Binormal["binormal = normalize(vec3(0, 1, h_v1 - h_v0))"]
        Normal["terrain_normal = cross(tangent, binormal)"]
        TBN["tbn = mat3(tangent, binormal, terrain_normal)"]
    end
    
    subgraph MaterialNormal["Material Normal Mapping"]
        TexNormal["tex_normal = texture(material_normal)"]
        Transform["final_normal = normalize(tbn * tex_normal)"]
    end
    
    PixelSize --> HU0
    PixelSize --> HU1
    PixelSize --> HV0
    PixelSize --> HV1
    
    HU0 --> Tangent
    HU1 --> Tangent
    HV0 --> Binormal
    HV1 --> Binormal
    
    Tangent --> Normal
    Binormal --> Normal
    
    Tangent --> TBN
    Binormal --> TBN
    Normal --> TBN
    
    TBN --> Transform
    TexNormal --> Transform
```

The TBN (Tangent-Binormal-Normal) matrix transforms texture-space normals into world space, allowing material normal maps to add surface detail. This approach is implemented at [terrain.frag.glsl:93-107]().

**Sources:** [metadrive/shaders/terrain.frag.glsl:92-107](), [metadrive/shaders/terrain.frag.glsl:83-87](), [metadrive/shaders/terrain.frag.glsl:159-162]()

## PSSM Shadow Implementation

The shader implements Parallel Split Shadow Mapping (PSSM) to render dynamic shadows from the sun. PSSM divides the view frustum into multiple cascades for improved shadow quality:

```mermaid
graph TB
    subgraph Configuration["PSSM Configuration"]
        SplitCount["split_count = 2<br/>const int"]
        MVP["pssm_mvps[split_count]<br/>mat4 uniform"]
        Atlas["PSSMShadowAtlas<br/>sampler2D"]
        BorderBias["border_bias<br/>float"]
    end
    
    subgraph SplitSelection["Shadow Split Selection"]
        Loop["for i in 0..split_count"]
        Project["coord = project(pssm_mvps[i], vtx_pos)"]
        BoundsCheck{"coord in bounds?"}
        SelectSplit["split = i; break"]
    end
    
    subgraph ShadowSampling["PCF Shadow Sampling"]
        AtlasCoord["projected_coord = vec2((x + split)/split_count, y)"]
        RefDepth["ref_depth = projected.z - bias * (1 + 1.5*split)"]
        PCFLoop["for x in -1..1, y in -1..1:<br/>sample depth & accumulate"]
        ShadowFactor["shadow_factor = sum / 9.0"]
    end
    
    subgraph Shading["Apply Shadow"]
        LightCalc["light_shading = dot(normal, light_dir)"]
        ApplyShadow["shading *= shadow_factor"]
    end
    
    Loop --> Project
    Project --> BoundsCheck
    BoundsCheck -->|yes| SelectSplit
    BoundsCheck -->|no| Loop
    
    SelectSplit --> AtlasCoord
    AtlasCoord --> RefDepth
    RefDepth --> PCFLoop
    PCFLoop --> ShadowFactor
    
    LightCalc --> ApplyShadow
    ShadowFactor --> ApplyShadow
```

The shader projects each fragment position into shadow map space for each split cascade ([terrain.frag.glsl:204-212]()), selects the appropriate split, and performs 3x3 Percentage Closer Filtering (PCF) to soften shadow edges ([terrain.frag.glsl:228-236]()). The shadow atlas texture stores all cascade shadow maps side-by-side.

**Sources:** [metadrive/shaders/terrain.frag.glsl:61-68](), [metadrive/shaders/terrain.frag.glsl:197-239](), [metadrive/shaders/terrain.frag.glsl:228-237]()

## Lighting Model

The shader implements a simplified physically-based lighting model with static and dynamic components:

```mermaid
graph TB
    subgraph StaticLighting["Static Lighting"]
        LightDir["light_dir = normalize(light_direction)"]
        StaticShade["shading = max(0, dot(tex_normal, light_dir))"]
        Ambient["shading += vec3(0.07, 0.07, 0.1)"]
    end
    
    subgraph DynamicLighting["Dynamic Point Lights"]
        PointLoop["for each p3d_LightSource"]
        LightVec["light_vector = normalize(light_pos - vtx_pos)"]
        Attenuation["attenuation = 1 / (c0 + c1*dist + c2*dist²)"]
        Diffuse["light_shading = dot(normal, light_vector) * color"]
        Shadow["Apply PSSM shadow_factor"]
    end
    
    subgraph FinalOutput["Final Composition"]
        Multiply["shading *= diffuse"]
        Fog["if fog: mix with fog_color"]
        Output["color = vec4(shading, 1.0)"]
    end
    
    LightDir --> StaticShade
    StaticShade --> Ambient
    
    PointLoop --> LightVec
    LightVec --> Attenuation
    LightVec --> Diffuse
    Attenuation --> Shadow
    Diffuse --> Shadow
    
    Ambient --> Multiply
    Shadow --> Multiply
    
    Multiply --> Fog
    Fog --> Output
```

Static lighting from the directional sun provides base illumination, while dynamic point lights with shadow mapping add depth ([terrain.frag.glsl:172-194]()). The shader combines both lighting types before multiplying by the material diffuse color.

Fog is applied as a post-processing effect using distance-based exponential falloff ([terrain.frag.glsl:245-250]()):

```glsl
float dist = distance(vtx_pos, wspos_camera);
float fog_factor = smoothstep(0, 1, dist / 8000.0);
shading = mix(shading, vec3(0.7, 0.7, 0.8), fog_factor);
```

**Sources:** [metadrive/shaders/terrain.frag.glsl:172-194](), [metadrive/shaders/terrain.frag.glsl:192-194](), [metadrive/shaders/terrain.frag.glsl:245-250]()

## Semantic Shader Variant

The semantic terrain shader ([terrain_semantics.frag.glsl]()) is a simplified variant that outputs flat semantic colors instead of realistic textures. It shares the same attribute texture interpretation but maps values directly to semantic color codes:

| Semantic Type | Color Uniform | Usage |
|---------------|---------------|-------|
| Lane line | `lane_line_semantics` | White/yellow lines |
| Road | `road_semantics` | Drivable surface |
| Crosswalk | `crosswalk_semantics` | Pedestrian crossings |
| Ground | `ground_semantics` | Natural terrain |

The semantic shader omits lighting, shadows, and texture sampling for performance, making it suitable for real-time semantic segmentation observations in RL training ([terrain_semantics.frag.glsl:74-99]()).

**Sources:** [metadrive/shaders/terrain_semantics.frag.glsl:34-38](), [metadrive/shaders/terrain_semantics.frag.glsl:61-102](), [metadrive/component/sensors/semantic_camera.py:34-38]()

## Integration with Terrain Class

The Terrain class ([terrain.py]()) manages shader lifecycle and resource binding:

```mermaid
graph TB
    subgraph TerrainInit["Terrain.__init__()"]
        LoadTextures["_load_mesh_terrain_textures()<br/>lines 412-546"]
        CreateNode["_mesh_terrain_node = ShaderTerrainMesh()"]
    end
    
    subgraph TerrainReset["Terrain.reset()"]
        GenSemantics["semantic_tex = get_terrain_semantics()<br/>lines 611-635"]
        GenHeight["heightfield_tex from heightfield_img"]
        GenMesh["_generate_mesh_vis_terrain()<br/>lines 191-238"]
    end
    
    subgraph SetShader["_set_terrain_shader()"]
        CheckPipeline{"use_render_pipeline?"}
        SetEffect["render_pipeline.set_effect()<br/>terrain_effect.yaml"]
        SetInputs["set_shader_input() for all textures<br/>lines 255-300"]
    end
    
    subgraph ShaderReload["reload_terrain_shader()"]
        LoadShader["Shader.load(terrain.vert.glsl,<br/>terrain.frag.glsl)"]
        ApplyShader["_mesh_terrain.set_shader()"]
    end
    
    LoadTextures --> CreateNode
    
    GenSemantics --> GenMesh
    GenHeight --> GenMesh
    
    GenMesh --> SetShader
    SetShader --> CheckPipeline
    CheckPipeline -->|yes| SetEffect
    CheckPipeline -->|no| SetInputs
    SetEffect --> SetInputs
    
    LoadShader --> ApplyShader
```

Key methods:

- **`_load_mesh_terrain_textures()`** ([terrain.py:412-546]()): Loads all material textures (grass, rock, road) with normal and roughness maps, configures texture wrapping and filtering
- **`_set_terrain_shader()`** ([terrain.py:240-300]()): Binds texture uniforms to shader inputs, sets semantic color vectors, configures shader once during initialization
- **`_generate_mesh_vis_terrain()`** ([terrain.py:191-238]()): Creates `ShaderTerrainMesh` node, sets heightfield texture, generates terrain geometry with adaptive LOD
- **`reload_terrain_shader()`** ([terrain.py:302-312]()): Developer utility to hot-reload shader files for iteration

The shader binding occurs through Panda3D's `set_shader_input()` API, which maps Python-side Texture objects to GLSL sampler uniforms ([terrain.py:255-288]()).

**Sources:** [metadrive/engine/core/terrain.py:240-300](), [metadrive/engine/core/terrain.py:412-546](), [metadrive/engine/core/terrain.py:191-238](), [metadrive/engine/core/terrain.py:302-312]()

## Render Pipeline Integration

For advanced rendering, MetaDrive supports integration with the Render Pipeline using a YAML effect configuration ([terrain_effect.yaml]()). This configuration defines vertex and fragment shader stages with shared uniform structures:

```yaml
vertex:
  inout: |
    uniform struct {
      sampler2D data_texture;
      sampler2D heightfield;
      int view_index;
      int terrain_size;
      int chunk_size;
    } ShaderTerrainMesh;
    out vec2 terrain_uv;

fragment:
  material: |
    # Texture splatting logic
    # Blending grass/rock/road materials
```

The effect file implements terrain-specific deferred rendering with the pipeline's material system ([terrain_effect.yaml:56-218]()). When `use_render_pipeline=True`, the Terrain class applies this effect instead of directly loading shaders ([terrain.py:249-252]()).

**Sources:** [metadrive/shaders/terrain_effect.yaml:1-219](), [metadrive/engine/core/terrain.py:249-252]()

## Shader Execution Flow

The complete shader execution pipeline:

```mermaid
graph TB
    Input["Vertex Input<br/>chunk_position, instance_id"]
    
    subgraph VertexStage["Vertex Shader (terrain.vert)"]
        FetchData["terrain_data = texelFetch(data_texture)"]
        CLOD["Apply CLOD factor<br/>chunk_position adjustment"]
        SampleHeight["height = texture(heightfield, terrain_uv).x"]
        Transform["vOutput.position = MVP * position"]
    end
    
    subgraph RasterizationStage["Rasterization"]
        Interpolate["Interpolate terrain_uv, vtx_pos"]
    end
    
    subgraph FragmentStageRGB["Fragment Shader (terrain.frag.glsl)"]
        ReadAttri["attri = texture(attribute_tex, terrain_uv)"]
        CalcNormal["Compute terrain_normal from heightfield"]
        SelectMaterial["Select material based on attri.r"]
        Splatting["Blend textures or use road texture"]
        SampleNormal["Sample material normal maps"]
        ComputeLighting["Compute lighting with PSSM shadows"]
        ApplyFog["Apply fog if enabled"]
        OutputColor["color = vec4(shading, 1.0)"]
    end
    
    Input --> FetchData
    FetchData --> CLOD
    CLOD --> SampleHeight
    SampleHeight --> Transform
    
    Transform --> Interpolate
    
    Interpolate --> ReadAttri
    ReadAttri --> CalcNormal
    CalcNormal --> SelectMaterial
    SelectMaterial --> Splatting
    Splatting --> SampleNormal
    SampleNormal --> ComputeLighting
    ComputeLighting --> ApplyFog
    ApplyFog --> OutputColor
```

The vertex shader computes heightfield-adjusted positions with continuous LOD (CLOD) for terrain chunks. The fragment shader performs material selection, texture splatting, normal mapping, and lighting calculations to produce the final pixel color.

**Sources:** [metadrive/shaders/terrain_effect.yaml:6-55](), [metadrive/shaders/terrain.frag.glsl:89-264]()

---

# Page: Agent Management and Control

# Agents and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/engine/core/manual_controller.py](metadrive/engine/core/manual_controller.py)
- [metadrive/manager/agent_manager.py](metadrive/manager/agent_manager.py)
- [metadrive/obs/top_down_obs_impl.py](metadrive/obs/top_down_obs_impl.py)
- [metadrive/policy/manual_control_policy.py](metadrive/policy/manual_control_policy.py)

</details>



The Agents and Policies system in MetaDrive provides the framework for creating, managing, and controlling vehicles and other traffic participants in the simulation. This page documents how agents are managed throughout their lifecycle and how different policies control their behavior.

For information about vehicle physics and state management, see [Vehicles and Objects](#5.1). For details on maps and road networks that agents navigate, see [Road Networks and Maps](#5.3).

## Agent System Overview

Agents in MetaDrive refer to traffic participants, primarily vehicles, that interact within the simulation environment. Each agent has an associated policy that determines how it behaves. The VehicleAgentManager is responsible for creating, tracking, and recycling agents throughout the simulation.

```mermaid
graph TD
    subgraph "Agent Lifecycle"
        A["Agent Creation"] --> B["Active Agent"]
        B --> C["Terminated Agent"]
        C --> D["Agent Recycling"]
        D --> |"Respawn if allowed"| A
    end

    subgraph "Agent Management"
        AM["VehicleAgentManager"] --> |"Creates"| A
        AM --> |"Tracks"| B
        AM --> |"Manages Termination"| C
        AM --> |"Handles Recycling"| D
        AM --> |"Assigns"| P["Policies"]
    end

    P --> |"Controls"| B
    OBS["Observation System"] --> |"Provides State"| B
    B --> |"Acts On"| ENV["Environment"]
```

Sources: [metadrive/manager/agent_manager.py:12-292]()

The agent manager maintains several important mappings:
- Agent names to object IDs (e.g., "agent0" → vehicle object ID)
- Object IDs to agent names
- Active agents and their current state
- Terminated agents waiting to be recycled

When an agent is created, it is assigned a policy which determines how it will behave in the environment. The agent manager is responsible for calling the appropriate policy methods at each step of the simulation.

## Agent Manager

The VehicleAgentManager class extends BaseAgentManager and manages the complete lifecycle of vehicle agents within the simulation:

```mermaid
classDiagram
    class BaseAgentManager {
        +observations
        +action_spaces
        +observation_spaces
        +reset()
        +before_step()
        +after_step()
    }
    
    class VehicleAgentManager {
        -_agent_to_object: dict
        -_object_to_agent: dict
        -_active_objects: dict
        -_dying_objects: dict
        -_allow_respawn: bool
        -_delay_done: int
        -next_agent_count: int
        +INITIALIZED: bool
        +reset()
        +before_reset()
        +after_reset()
        +_create_agents()
        +propose_new_vehicle()
        +try_actuate_agent()
        +_finish()
        +agent_policy: PolicyClass
    }
    
    BaseAgentManager <|-- VehicleAgentManager
```

Sources: [metadrive/manager/agent_manager.py:12-22](), [metadrive/manager/agent_manager.py:23-74]()

Key responsibilities of the agent manager include:
- **Agent creation**: Spawning vehicles based on configurations
- **Policy assignment**: Attaching appropriate policies to agents
- **Agent actuation**: Actuating agents according to their policies
- **Agent termination**: Handling finished agents and recycling resources
- **Respawn management**: Creating new agents when old ones are terminated (if allowed)

### Agent Lifecycle

An agent in MetaDrive goes through several stages:

1. **Creation**: An agent is created through the `_create_agents()` method with a specific vehicle configuration
2. **Active state**: Agent is active in the environment and controlled by its policy
3. **Termination**: When an agent completes its task or fails, it's moved to the dying queue
4. **Dying state**: Agent remains in the simulation but is marked for removal after a delay (controlled by `_delay_done`)
5. **Recycling**: Agent is finally removed from the simulation and its resources are freed

Sources: [metadrive/manager/agent_manager.py:122-134](), [metadrive/manager/agent_manager.py:272-282]()

## Policy Framework

Policies in MetaDrive define how agents behave and interact with the environment. The system provides several built-in policies for different purposes:

```mermaid
graph TD
    subgraph "Policy Hierarchy"
        BP["BasePolicy"]
        EIP["EnvInputPolicy"]
        MCP["ManualControlPolicy"]
        TOP["TakeoverPolicy"]
        TOPWB["TakeoverPolicyWithoutBrake"]
        AIP["AIProtectPolicy"]
        TIDMP["TrajectoryIDMPolicy"]
        RTPP["ReplayTrafficParticipantPolicy"]
        REP["ReplayEgoCarPolicy"]
    end

    BP --> EIP
    EIP --> MCP
    EIP --> TOP
    TOP --> TOPWB
    BP --> AIP
    BP --> TIDMP
    BP --> RTPP
    RTPP --> REP

    subgraph "Policy Categories"
        MC["Manual Control"]
        AS["Autonomous Simulation"]
        RP["Replay"]
    end

    MCP -.-> MC
    TOP -.-> MC
    TOPWB -.-> MC
    AIP -.-> AS
    TIDMP -.-> AS
    RTPP -.-> RP
    REP -.-> RP
```

Sources: [metadrive/policy/manual_control_policy.py:38-96](), [metadrive/policy/replay_policy.py:10-88](), [metadrive/policy/manual_control_policy.py:98-144]()

### Key Policy Types

1. **Manual Control Policies**:
   - `ManualControlPolicy`: Allows direct human control via keyboard or other input devices
   - `TakeoverPolicy`: Enables switching between autonomous and manual control
   - `TakeoverPolicyWithoutBrake`: Similar to TakeoverPolicy but disables brake in human actions

2. **Autonomous Simulation Policies**:
   - `TrajectoryIDMPolicy`: Implements the Intelligent Driver Model for realistic traffic behavior
   - `AIProtectPolicy`: Provides a safety layer over manual control

3. **Replay Policies**:
   - `ReplayTrafficParticipantPolicy`: Replays pre-recorded trajectories for non-ego agents
   - `ReplayEgoCarPolicy`: Specifically for replaying trajectories of the ego vehicle

Sources: [metadrive/policy/manual_control_policy.py:38-144](), [metadrive/policy/replay_policy.py:10-88]()

## Manual Control System

The manual control system enables human interaction with the simulation through various input devices:

```mermaid
graph TD
    subgraph "Controller Hierarchy"
        C["Controller"] --> KC["KeyboardController"]
        C --> SWC["SteeringWheelController"]
        C --> XC["XboxController"]
    end

    subgraph "Input Processing"
        IP["process_input()"] --> |"Steering"| S["steering"]
        IP --> |"Throttle/Brake"| TB["throttle_brake"]
    end

    subgraph "Manual Control Policy"
        MCP["ManualControlPolicy"]
        TC["Toggle Control"]
        EO["Expert Override"]
    end

    KC --> IP
    SWC --> IP
    XC --> IP
    IP --> MCP
    MCP --> TC
    MCP --> EO

    KC --> |"Keyboard Inputs"| PG["Pygame/Panda3D Events"]
    SWC --> |"Steering Wheel Inputs"| PG
    XC --> |"Xbox Controller Inputs"| PG
```

Sources: [metadrive/engine/core/manual_controller.py:26-202](), [metadrive/policy/manual_control_policy.py:38-96]()

### Controller Types

MetaDrive supports multiple input device types:

1. **KeyboardController**: 
   - Uses WASD keys for basic control
   - Gradually increases/decreases steering and throttle for smooth control
   - Supports takeover functionality with spacebar

2. **SteeringWheelController**:
   - Interfaces with physical steering wheel peripherals
   - Provides force feedback based on vehicle speed
   - Maps additional buttons for various functions

3. **XboxController**:
   - Support for Xbox/gamepad controllers
   - Analog inputs for smooth control
   - Additional button mappings for enhanced functionality

Each controller handles the translation of physical inputs into numerical actions that can be understood by the vehicle model.

Sources: [metadrive/engine/core/manual_controller.py:34-127](), [metadrive/engine/core/manual_controller.py:137-201](), [metadrive/engine/core/manual_controller.py:204-287]()

## Replay Policies

Replay policies allow the simulation to reproduce pre-recorded agent trajectories, which is particularly useful for scenario testing and evaluation:

```mermaid
graph TD
    subgraph "Replay Policy Framework"
        RPP["ReplayTrafficParticipantPolicy"]
        REP["ReplayEgoCarPolicy"]
    end

    RPP --> |"Extends"| REP
    
    subgraph "Replay Process"
        TI["Trajectory Information"] --> |"Extract"| S["State"]
        S --> |"Apply"| V["Vehicle"]
        S --> P["Position"]
        S --> VEL["Velocity"]
        S --> H["Heading"]
        S --> AV["Angular Velocity"]
    end

    RPP --> TI
    DM["Data Manager"] --> |"Provides"| TI
```

Sources: [metadrive/policy/replay_policy.py:10-88]()

### Key Functionality

The replay policy system:

1. Loads trajectory data from scenario files
2. Extracts position, velocity, heading, and other state information for each timestep
3. Directly applies these states to the controlled objects
4. Handles different types of traffic participants (vehicles, pedestrians, cyclists)
5. Provides mechanisms to check validity of state data

The replay system is essential for reproducing real-world scenarios and creating predictable test environments.

Sources: [metadrive/policy/replay_policy.py:41-75](), [metadrive/scenario/parse_object_state.py:28-86]()

## Policy Integration with Agent Management

The agent manager and policy system work together to control agent behavior throughout the simulation:

```mermaid
graph TD
    subgraph "Agent Creation and Policy Assignment"
        AM["VehicleAgentManager"] --> |"Creates"| A["Agent"]
        AM --> |"Assigns"| P["Policy"]
        P --> |"Controls"| A
    end

    subgraph "Policy Selection Process"
        GC["Global Config"] --> |"manual_control"| MC["Manual Control?"]
        GC --> |"agent_policy"| PS["Policy Selection"]
        GC --> |"use_AI_protector"| AIP["AI Protection?"]
    end

    MC --> |"Yes"| MCP["ManualControlPolicy or AIProtectPolicy"]
    MC --> |"No"| PS
    PS --> |"Config Policy"| CP["Configured Policy"]
    AIP --> |"Yes"| AIPP["AIProtectPolicy"]
    AIP --> |"No"| MCP2["ManualControlPolicy"]

    subgraph "Policy Actuation"
        BP["Before Step"] --> |"Non-Replay Policies"| PA["Policy Act"]
        AP["After Step"] --> |"Replay Policies"| PA
    end

    AM --> BP
    AM --> AP
```

Sources: [metadrive/manager/agent_manager.py:54-75](), [metadrive/manager/agent_manager.py:170-193]()

### Policy Selection Logic

The agent manager determines which policy to assign to an agent based on the global configuration:

1. If `takeover_policy` is configured, use that policy type
2. If `manual_control` is enabled:
   - Use `AIProtectPolicy` if `use_AI_protector` is enabled
   - Otherwise use `ManualControlPolicy`
3. Otherwise, use the policy specified in `agent_policy` configuration

Sources: [metadrive/manager/agent_manager.py:54-75]()

### Policy Actuation

Policies are actuated at different points in the simulation step:

1. **Before Step**: Most policies make decisions before the physics world updates
   - These include IDM policies and manual control policies
   - The policy produces an action that is applied to the vehicle

2. **After Step**: Replay policies are actuated after the physics update
   - These policies already know the final state
   - They directly set the vehicle state rather than producing control actions

Sources: [metadrive/manager/agent_manager.py:170-193]()

## Scenario Traffic Management

For scenario-based simulations, MetaDrive includes the ScenarioTrafficManager which handles traffic participants with appropriate policies:

```mermaid
graph TD
    subgraph "Scenario Traffic Management"
        STM["ScenarioTrafficManager"]
        DM["Data Manager"] --> |"Provides Scenario Data"| STM
        STM --> |"Spawns"| V["Vehicles"]
        STM --> |"Spawns"| P["Pedestrians"]
        STM --> |"Spawns"| C["Cyclists"]
        STM --> |"Spawns"| SO["Static Objects"]
    end

    subgraph "Policy Assignment"
        STM --> |"Determines"| PL["Policy Logic"]
        PL --> |"If reactive traffic enabled\nand non-static"| TIDM["TrajectoryIDMPolicy"]
        PL --> |"Otherwise"| RP["ReplayTrafficParticipantPolicy"]
    end

    subgraph "Object Tracking"
        STM --> |"Tracks"| SC["Static Cars"]
        STM --> |"Tracks"| MC["Moving Cars"]
        STM --> |"Tracks"| STO["Static Objects"]
    end
```

Sources: [metadrive/manager/scenario_traffic_manager.py:26-249]()

The ScenarioTrafficManager provides these key functions:

1. Creates traffic participants from scenario data
2. Differentiates between static and moving vehicles
3. Assigns appropriate policies (IDM for reactive traffic, Replay for exact reproduction)
4. Handles cleaning up objects when they're no longer needed
5. Manages transitions between different parts of scenarios

Sources: [metadrive/manager/scenario_traffic_manager.py:94-148](), [metadrive/manager/scenario_traffic_manager.py:241-385]()

## Top-Down Observation for Agents

MetaDrive provides top-down observation capabilities for agents, which is a key input for many policies:

```mermaid
graph TD
    subgraph "Top-Down Observation Hierarchy"
        TDO["TopDownObservation"]
        TDMC["TopDownMultiChannel"]
    end

    TDO --> |"Extends"| TDMC

    subgraph "Observation Components"
        WS["WorldSurface"]
        OW["ObservationWindow"]
        OWMC["ObservationWindowMultiChannel"]
        OG["ObjectGraphics"]
        LG["LaneGraphics"]
    end

    TDO --> |"Uses"| WS
    TDO --> |"Uses"| OW
    TDMC --> |"Uses"| OWMC
    TDO --> |"Uses"| OG
    TDO --> |"Uses"| LG

    subgraph "Observation Process"
        RM["Render Map"] --> RS["Render Scene"]
        RS --> |"Process"| OBS["Observation Array"]
    end
```

Sources: [metadrive/obs/top_down_obs.py:22-236](), [metadrive/obs/top_down_obs_multi_channel.py:27-308]()

The top-down observation system:

1. Renders the road network and environment
2. Renders vehicles and other objects in the scene
3. Applies transformation based on ego vehicle perspective
4. Produces observation arrays that can be used by policies

This observation mechanism is particularly important for learning-based policies and providing sensory input to agents.

Sources: [metadrive/obs/top_down_obs_impl.py:19-525]()

## Conclusion

The Agents and Policies system forms the backbone of MetaDrive's traffic simulation capabilities, enabling a wide range of behaviors from manually controlled vehicles to automated traffic participants and scenario replay. The flexible policy framework allows for easy extension with new behaviors while maintaining a consistent interface for agent management.

Key takeaways:
- The VehicleAgentManager handles the complete lifecycle of agents
- Multiple policy types support different use cases (manual control, automated driving, replay)
- Various controller types enable different input methods for manual control
- Replay policies reproduce recorded trajectories for testing and evaluation
- The observation system provides sensory input to agents and policies

This modular design makes MetaDrive suitable for a wide range of applications from reinforcement learning experiments to traffic scenario testing.

---

# Page: VehicleAgentManager

# VehicleAgentManager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/engine/core/manual_controller.py](metadrive/engine/core/manual_controller.py)
- [metadrive/manager/agent_manager.py](metadrive/manager/agent_manager.py)
- [metadrive/obs/top_down_obs_impl.py](metadrive/obs/top_down_obs_impl.py)
- [metadrive/policy/manual_control_policy.py](metadrive/policy/manual_control_policy.py)

</details>



## Purpose and Scope

`VehicleAgentManager` is responsible for managing the lifecycle of vehicle agents in MetaDrive environments. It maintains the relationship between **agent names** (environment-level identifiers like `"default_agent"`, `"agent0"`, `"agent1"`) and **object names** (unique object instance identifiers). The manager handles agent creation, spawning, respawning, delayed removal (dying queue), and coordination with the policy system.

For information about the base manager architecture, see [Manager System](#3.4). For vehicle physics and object implementation, see [BaseVehicle](#5.2). For policy implementations, see [Policy System](#9).

**Sources:** [metadrive/manager/agent_manager.py:12-21]()

---

## Core Architecture

### Agent vs Object Naming

VehicleAgentManager maintains a critical distinction:
- **Agent Name**: Environment-level identifier exposed to users (e.g., `"default_agent"`, `"agent0"`)
- **Object Name**: Internal unique identifier for each `BaseVehicle` instance (typically random strings)

Two bidirectional mappings maintain this relationship:
- `_agent_to_object`: Maps agent names → object names
- `_object_to_agent`: Maps object names → agent names

```mermaid
graph LR
    subgraph "Environment Layer"
        AgentID["Agent ID<br/>'agent0', 'agent1'"]
    end
    
    subgraph "VehicleAgentManager"
        AgentToObj["_agent_to_object<br/>dict[agent_id → object_name]"]
        ObjToAgent["_object_to_agent<br/>dict[object_name → agent_id]"]
        ActiveObjs["_active_objects<br/>dict[object_name → BaseVehicle]"]
        DyingObjs["_dying_objects<br/>dict[object_name → [vehicle, countdown]]"]
    end
    
    subgraph "Object Layer"
        Vehicle["BaseVehicle<br/>instance"]
        Policy["Policy<br/>instance"]
    end
    
    AgentID -->|lookup| AgentToObj
    AgentToObj -->|object_name| ActiveObjs
    ActiveObjs -->|reference| Vehicle
    AgentToObj <-->|bidirectional| ObjToAgent
    Vehicle -->|controlled by| Policy
    ActiveObjs -->|timeout| DyingObjs
```

**Sources:** [metadrive/manager/agent_manager.py:12-21](), [metadrive/manager/agent_manager.py:136-140]()

---

## Agent Lifecycle

### Lifecycle States

```mermaid
stateDiagram-v2
    [*] --> Proposed: propose_new_vehicle()
    Proposed --> Active: _create_agents()
    Active --> Dying: _finish(delay_done=True)
    Active --> Removed: _finish(delay_done=False)
    Dying --> Removed: countdown reaches 0
    Removed --> [*]: _remove_vehicle()
    
    note right of Proposed
        Vehicle created but not yet
        added to _active_objects
    end note
    
    note right of Active
        In _active_objects
        Participating in simulation
    end note
    
    note right of Dying
        In _dying_objects
        Static, countdown running
        Still visible/collidable
    end note
    
    note right of Removed
        Cleared from all mappings
        Returned to object pool
    end note
```

**Sources:** [metadrive/manager/agent_manager.py:121-134](), [metadrive/manager/agent_manager.py:142-160](), [metadrive/manager/agent_manager.py:272-282]()

---

## Agent Creation and Initialization

### `_create_agents()` Method

The `_create_agents()` method is responsible for spawning vehicle instances and associating them with policies.

```mermaid
graph TB
    ConfigDict["config_dict<br/>{agent_id: vehicle_config}"]
    
    subgraph "_create_agents() Flow"
        SelectType["Select vehicle type<br/>random or configured"]
        SpawnObj["spawn_object()<br/>Create BaseVehicle"]
        CreatePolicy["Instantiate Policy<br/>agent_policy property"]
        AddPolicy["add_policy()<br/>Register policy for object"]
        Return["Return dict<br/>{agent_id: vehicle}"]
    end
    
    ConfigDict --> SelectType
    SelectType --> SpawnObj
    SpawnObj --> CreatePolicy
    CreatePolicy --> AddPolicy
    AddPolicy --> Return
    
    SelectType -->|"random_agent_model"| RandomType["random_vehicle_type()"]
    SelectType -->|"configured"| ConfigType["vehicle_config['vehicle_model']"]
    
    CreatePolicy -->|"TrajectoryIDMPolicy"| RouteArg["Pass current_sdc_route"]
    CreatePolicy -->|"Other policies"| NoRouteArg["No route argument"]
```

Key logic at [metadrive/manager/agent_manager.py:37-52]():
1. Iterate over `config_dict` with agent IDs and vehicle configurations
2. Determine vehicle type based on `random_agent_model` config
3. Call `spawn_object()` to create `BaseVehicle` instance
4. Determine policy class via `agent_policy` property
5. Instantiate policy with vehicle, random seed, and optional route
6. Register policy via `add_policy()`
7. Return mapping of agent IDs to vehicle instances

**Sources:** [metadrive/manager/agent_manager.py:37-52]()

---

## Policy Integration

### Policy Selection Logic

The `agent_policy` property determines which policy class to use for agents:

```mermaid
graph TD
    Start["agent_policy property"]
    
    CheckTakeover{"agent_policy in<br/>[TakeoverPolicy,<br/>TakeoverPolicyWithoutBrake]?"}
    CheckManual{"manual_control?"}
    CheckProtector{"use_AI_protector?"}
    GetConfigured["Return configured<br/>agent_policy"]
    
    Start --> CheckTakeover
    CheckTakeover -->|Yes| ReturnTakeover["Return TakeoverPolicy<br/>or TakeoverPolicyWithoutBrake"]
    CheckTakeover -->|No| CheckManual
    CheckManual -->|Yes| CheckProtector
    CheckManual -->|No| GetConfigured
    CheckProtector -->|Yes| ReturnProtector["Return AIProtectPolicy"]
    CheckProtector -->|No| ReturnManual["Return ManualControlPolicy"]
    
    ReturnTakeover --> End
    ReturnManual --> End
    ReturnProtector --> End
    GetConfigured --> End
    End["Policy class"]
```

Policy types and their purposes:
- `TakeoverPolicy`: Hybrid control allowing human override of RL agents
- `ManualControlPolicy`: Pure manual control via keyboard/wheel/gamepad
- `AIProtectPolicy`: Manual control with AI-based safety constraints
- `TrajectoryIDMPolicy`: Path-following with IDM acceleration
- Custom policies: Configured via `agent_policy` config parameter

**Sources:** [metadrive/manager/agent_manager.py:54-75](), [metadrive/policy/manual_control_policy.py:98-144]()

---

## Action Execution

### `try_actuate_agent()` Method

This method coordinates action generation across all active agents, with special handling for replay vs. decision-making policies:

```mermaid
graph TB
    Start["try_actuate_agent(step_infos, stage)"]
    
    CheckStage{"stage?"}
    
    subgraph "For each active agent"
        GetPolicy["Get policy for agent"]
        CheckReplay{"Is ReplayTrafficParticipantPolicy?"}
        
        subgraph "before_step stage"
            ReplayBeforeStep["Call vehicle.before_step([0,0])<br/>No action yet"]
            DecisionBeforeStep["policy.act(agent_id)<br/>policy.get_action_info()<br/>vehicle.before_step(action)"]
        end
        
        subgraph "after_step stage"
            ReplayAfterStep["policy.act(agent_id)<br/>policy.get_action_info()<br/>Set final state"]
            DecisionAfterStep["Skip (already handled)"]
        end
    end
    
    Start --> CheckStage
    CheckStage -->|"before_step"| GetPolicy
    CheckStage -->|"after_step"| GetPolicy
    
    GetPolicy --> CheckReplay
    CheckReplay -->|Yes| CheckStageReplay{"stage?"}
    CheckReplay -->|No| CheckStageDecision{"stage?"}
    
    CheckStageReplay -->|"before_step"| ReplayBeforeStep
    CheckStageReplay -->|"after_step"| ReplayAfterStep
    
    CheckStageDecision -->|"before_step"| DecisionBeforeStep
    CheckStageDecision -->|"after_step"| DecisionAfterStep
    
    ReplayBeforeStep --> UpdateStepInfo["Update step_infos[agent_id]"]
    ReplayAfterStep --> UpdateStepInfo
    DecisionBeforeStep --> UpdateStepInfo
    DecisionAfterStep --> UpdateStepInfo
    
    UpdateStepInfo --> Return["Return step_infos"]
```

Key distinction at [metadrive/manager/agent_manager.py:170-193]():
- **Replay policies**: Act in `after_step` stage because they know the final state from recorded data
- **Decision-making policies**: Act in `before_step` stage and roll out dynamics

**Sources:** [metadrive/manager/agent_manager.py:170-193]()

---

## Dying Queue and Delay Done

### Delayed Removal Mechanism

The `_dying_objects` dictionary implements a countdown-based removal system for graceful agent termination:

```mermaid
graph TB
    Finish["_finish() called"]
    
    CheckIgnore{"ignore_delay_done?"}
    CheckDelay{"delay_done > 0?"}
    
    PutDying["_put_to_dying_queue()<br/>vehicle.set_static(True)<br/>_dying_objects[name] = [vehicle, countdown]"]
    ImmediateRemove["_remove_vehicle()<br/>Clear from all mappings"]
    
    RecordFinished["Record in<br/>_agents_finished_this_frame"]
    
    Finish --> CheckIgnore
    CheckIgnore -->|Yes| ImmediateRemove
    CheckIgnore -->|No| CheckDelay
    CheckDelay -->|Yes| PutDying
    CheckDelay -->|No| ImmediateRemove
    
    PutDying --> RecordFinished
    ImmediateRemove --> RecordFinished
    
    subgraph "before_step() Processing"
        IterateDying["For each vehicle in _dying_objects"]
        Decrement["Decrement countdown"]
        CheckZero{"countdown <= 0?"}
        RemoveVehicle["_remove_vehicle()<br/>Pop from _dying_objects"]
        
        IterateDying --> Decrement
        Decrement --> CheckZero
        CheckZero -->|Yes| RemoveVehicle
        CheckZero -->|No| Continue["Continue countdown"]
    end
```

The dying queue serves multiple purposes:
1. **Visual continuity**: Crashed/finished vehicles remain visible for `delay_done` steps
2. **Observation validity**: Agents finished this frame still provide observations
3. **Multi-agent coordination**: Other agents can still perceive dying vehicles

Key data structures:
- `_dying_objects: dict[str, [BaseVehicle, int]]` - Maps object name to `[vehicle, countdown]`
- `_agents_finished_this_frame: dict[str, str]` - Maps agent name to object name for recently finished agents

**Sources:** [metadrive/manager/agent_manager.py:121-134](), [metadrive/manager/agent_manager.py:195-208](), [metadrive/manager/agent_manager.py:272-282]()

---

## Dynamic Agent Creation

### `propose_new_vehicle()` for Multi-Agent Respawning

This method enables dynamic agent spawning during episode execution:

```mermaid
graph TB
    Call["propose_new_vehicle()"]
    
    NextID["_next_agent_id()<br/>Generate 'agentN'"]
    GetConfig["Get config from<br/>agent_configs['agent0']"]
    Create["_create_agents()<br/>{agent_name: next_config}"]
    
    UpdateMappings["Update mappings:<br/>_agent_to_object<br/>_object_to_agent"]
    
    SetupObs["Setup observations:<br/>observations[vehicle.name]<br/>observation_spaces[vehicle.name]<br/>action_spaces[vehicle.name]"]
    
    AddActive["Add to _active_objects"]
    
    BeforeStep["vehicle.before_step([0, 0])<br/>vehicle.set_static(False)"]
    
    Return["Return (agent_name, vehicle, step_info)"]
    
    Call --> NextID
    NextID --> GetConfig
    GetConfig --> Create
    Create --> UpdateMappings
    UpdateMappings --> SetupObs
    SetupObs --> AddActive
    AddActive --> BeforeStep
    BeforeStep --> Return
```

Usage pattern:
```python
agent_name, vehicle, step_info = agent_manager.propose_new_vehicle()
# Vehicle is now active and can participate in simulation
```

This is used in multi-agent environments with `allow_respawn=True` to maintain a constant number of active agents.

**Sources:** [metadrive/manager/agent_manager.py:142-160]()

---

## Respawn Control

### `allow_respawn` Property Logic

The manager determines whether new agents can spawn based on configuration and current state:

| Condition | Result |
|-----------|--------|
| `_allow_respawn == False` | `False` (respawning disabled) |
| `num_agents == -1` (infinite agents mode) | `True` |
| `active + dying < num_agents` | `True` (slots available) |
| Otherwise | `False` (at capacity) |

Implementation at [metadrive/manager/agent_manager.py:284-292]():
```python
@property
def allow_respawn(self):
    if not self._allow_respawn:
        return False
    if len(self._active_objects) + len(self._dying_objects) < self.engine.global_config["num_agents"] \
            or self._infinite_agents:
        return True
    else:
        return False
```

Configuration parameters:
- `allow_respawn`: Global enable/disable flag
- `num_agents`: Maximum number of agents (`-1` for infinite)
- `delay_done`: Number of steps before dying agents are removed

**Sources:** [metadrive/manager/agent_manager.py:94-103](), [metadrive/manager/agent_manager.py:284-292]()

---

## Observation Management

### Observation Collection

The manager provides observations for both active and recently finished agents:

```mermaid
graph TB
    GetObs["get_observations()"]
    
    CheckReplay{"engine.replay_episode?"}
    
    ReplayPath["Return<br/>replay_manager.get_replay_agent_observations()"]
    
    subgraph "Normal Mode"
        InitRet["ret = {}"]
        
        subgraph "Finished Agents"
            IterateFinished["For each agent in<br/>_agents_finished_this_frame"]
            AddFinished["ret[agent_id] =<br/>observations[object_name]"]
        end
        
        subgraph "Active Agents"
            IterateActive["For each object in<br/>observations"]
            CheckActive{"is_active_object()?"}
            AddActive["ret[agent_id] =<br/>observation"]
        end
    end
    
    GetObs --> CheckReplay
    CheckReplay -->|Yes| ReplayPath
    CheckReplay -->|No| InitRet
    
    InitRet --> IterateFinished
    IterateFinished --> AddFinished
    AddFinished --> IterateActive
    IterateActive --> CheckActive
    CheckActive -->|Yes| AddActive
    CheckActive -->|No| Skip["Skip"]
    AddActive --> Return["Return ret"]
    Skip --> Return
```

Key methods:
- `get_observations()`: Returns dict mapping agent IDs to observation objects
- `get_observation_spaces()`: Returns observation space for each agent
- `observations` dict: Indexed by object name, contains observation instances

Observation handling for finished agents ensures that environments can provide valid observations for agents that terminated in the current step, which is required by multi-agent RL frameworks.

**Sources:** [metadrive/manager/agent_manager.py:210-231]()

---

## Reset and Lifecycle Management

### Reset Sequence

```mermaid
sequenceDiagram
    participant Env as Environment
    participant VAM as VehicleAgentManager
    participant Vehicle as BaseVehicle
    participant Policy as Policy
    
    Env->>VAM: before_reset()
    
    alt First initialization
        VAM->>VAM: super(BaseAgentManager).__init__()
        VAM->>VAM: INITIALIZED = True
    end
    
    VAM->>VAM: Clear dying_objects<br/>(if not replay mode)
    
    loop For each active/dying vehicle
        VAM->>Vehicle: before_reset()
    end
    
    VAM->>VAM: Call parent before_reset()
    
    Env->>VAM: reset()
    VAM->>VAM: random_spawn_lane_in_single_agent()
    VAM->>VAM: Read config (delay_done, num_agents, allow_respawn)
    VAM->>VAM: Call parent reset()
    
    Env->>VAM: after_reset()
    VAM->>VAM: Clear _dying_objects
    VAM->>VAM: Clear _agents_finished_this_frame
    VAM->>VAM: Set next_agent_count = len(episode_created_agents)
    VAM->>VAM: Call parent after_reset()
```

Reset stages:
1. **before_reset()**: Clean up dying objects (non-replay), call vehicle `before_reset()` methods
2. **reset()**: Configure respawn parameters, randomize spawn lane if applicable
3. **after_reset()**: Reset internal state counters

**Sources:** [metadrive/manager/agent_manager.py:77-109]()

---

## Integration with Simulation Loop

### Manager Position in Step Cycle

```mermaid
graph LR
    subgraph "BaseEngine.step()"
        BeforeStep["before_step() phase"]
        Physics["Physics simulation<br/>(Bullet step)"]
        AfterStep["after_step() phase"]
    end
    
    subgraph "VehicleAgentManager.before_step()"
        ActuateAgents["try_actuate_agent(stage='before_step')<br/>Decision-making policies act"]
        DecrementDying["Decrement dying queue counters"]
        RemoveExpired["Remove vehicles with countdown=0"]
    end
    
    subgraph "VehicleAgentManager.after_step()"
        ActuateReplay["try_actuate_agent(stage='after_step')<br/>Replay policies set state"]
    end
    
    BeforeStep --> ActuateAgents
    ActuateAgents --> DecrementDying
    DecrementDying --> RemoveExpired
    RemoveExpired --> Physics
    Physics --> AfterStep
    AfterStep --> ActuateReplay
```

The two-phase actuation system allows:
- Decision-making policies (IDM, manual) to compute actions before physics
- Replay policies to set final state after physics (overriding dynamics)

**Sources:** [metadrive/manager/agent_manager.py:170-208]()

---

## Agent Access Methods

### Retrieving Agents and Their Properties

```mermaid
graph TB
    subgraph "Agent Retrieval"
        GetAgent["get_agent(agent_name, raise_error=True)"]
        AgentToObj["agent_to_object(agent_name)"]
        CheckActive{"object in _active_objects?"}
        CheckDying{"object in _dying_objects?"}
        ReturnActive["Return from _active_objects"]
        ReturnDying["Return from _dying_objects"]
        RaiseError["Raise ValueError"]
        ReturnNone["Return None"]
    end
    
    subgraph "Property Access"
        ActiveAgents["active_agents property<br/>Returns dict of active agents"]
        DyingAgents["dying_agents property<br/>Returns dict of dying agents"]
        JustTerminated["just_terminated_agents property<br/>Returns agents finished this frame"]
    end
    
    GetAgent --> AgentToObj
    AgentToObj --> CheckActive
    CheckActive -->|Yes| ReturnActive
    CheckActive -->|No| CheckDying
    CheckDying -->|Yes| ReturnDying
    CheckDying -->|No| CheckRaiseError{"raise_error?"}
    CheckRaiseError -->|Yes| RaiseError
    CheckRaiseError -->|No| ReturnNone
```

Key methods and properties:
- `get_agent(agent_name, raise_error=True)`: Retrieves vehicle by agent name from active or dying collections
- `active_agents`: Property returning dict of active agents
- `dying_agents`: Property returning dict of dying agents (not available in replay mode)
- `just_terminated_agents`: Property returning agents that finished in current frame

**Sources:** [metadrive/manager/agent_manager.py:233-263]()

---

## Configuration Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `num_agents` | int | 1 | Number of agents in environment. `-1` for infinite agents |
| `allow_respawn` | bool | False | Whether agents can respawn after termination |
| `delay_done` | int | 0 | Number of steps to keep terminated agents in scene |
| `manual_control` | bool | False | Enable manual control mode |
| `agent_policy` | class | None | Policy class to use for agents |
| `random_agent_model` | bool | False | Randomize vehicle visual models |
| `force_reuse_object_name` | bool | False | Use agent ID as object name (for determinism) |
| `agent_configs` | dict | - | Per-agent configuration dictionaries |
| `is_multi_agent` | bool | False | Multi-agent mode flag |
| `random_spawn_lane_index` | bool | False | Randomize spawn lane in single-agent mode |

**Sources:** [metadrive/manager/agent_manager.py:37-119]()

---

## Example Usage Patterns

### Single-Agent Environment
```python
# Configuration in environment init
config = {
    "num_agents": 1,
    "allow_respawn": False,
    "manual_control": True,
    "agent_configs": {
        "default_agent": {
            "spawn_lane_index": ("0", "1", 0),
            "vehicle_model": "default"
        }
    }
}
```

### Multi-Agent with Respawning
```python
# Configuration for multi-agent environment
config = {
    "num_agents": 40,  # Or -1 for infinite
    "allow_respawn": True,
    "delay_done": 25,  # Keep for 25 steps after termination
    "is_multi_agent": True,
    "agent_configs": {
        "agent0": {...},  # Template config for all agents
    }
}
```

### Dynamic Agent Addition
```python
# In environment step logic
if agent_manager.allow_respawn:
    agent_name, vehicle, step_info = agent_manager.propose_new_vehicle()
    # New agent is now active in simulation
```

**Sources:** [metadrive/manager/agent_manager.py:142-160]()

---

# Page: Manual Control System

# Manual Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/engine/core/manual_controller.py](metadrive/engine/core/manual_controller.py)
- [metadrive/manager/agent_manager.py](metadrive/manager/agent_manager.py)
- [metadrive/obs/top_down_obs_impl.py](metadrive/obs/top_down_obs_impl.py)
- [metadrive/policy/manual_control_policy.py](metadrive/policy/manual_control_policy.py)

</details>



This page documents the manual control system in MetaDrive, which allows users to control vehicles in the simulation using input devices such as keyboard, steering wheel, or joystick controller. Manual control is particularly useful for interactive testing, demonstrations, and creating human baseline performance data.

For information about other agent control policies like IDM (Intelligent Driver Model) or Replay, see [IDM and Replay Policies](#6.2).

## Overview of Manual Control

MetaDrive supports manual control across different environment types (single-agent, multi-agent, and scenario-based). When enabled, users can directly control vehicle movement using input devices while still leveraging the simulator's physics, sensor systems, and environmental features.

```mermaid
flowchart LR
    subgraph "User Input"
        KB["Keyboard"]
        SW["Steering Wheel"]
        XB["Xbox/Gamepad"]
    end

    subgraph "Controller System"
        KC["KeyboardController"]
        SWC["SteeringWheelController"]
        XC["XboxController"]
        MCP["ManualControlPolicy"]
    end

    subgraph "Simulation"
        VEH["Vehicle"]
        PHY["Physics System"]
        ENV["Environment"]
    end

    KB -->|"W,A,S,D Keys"| KC
    SW -->|"Steering/Pedals"| SWC
    XB -->|"Joystick/Buttons"| XC
    
    KC --> MCP
    SWC --> MCP
    XC --> MCP
    
    MCP -->|"[steering, throttle_brake]"| VEH
    VEH --> PHY
    PHY --> ENV
```

Sources: [metadrive/policy/manual_control_policy.py:38-96](), [metadrive/engine/core/manual_controller.py:26-202]()

## Controller Types

MetaDrive supports three types of input controllers, each implemented as a subclass of the abstract `Controller` class.

### Keyboard Controller

The most basic input method using keyboard keys:
- **W**: Accelerate
- **S**: Brake/Reverse
- **A**: Steer left
- **D**: Steer right
- **Space**: Takeover (when using takeover policy)
- **T**: Toggle between manual and expert (AI) control

The keyboard control includes features like steering decay (gradual return to center when no input is given) and variable steering/throttle response for smoother control.

Sources: [metadrive/engine/core/manual_controller.py:34-135]()

### Steering Wheel Controller

Supports physical steering wheels with force feedback:
- Detects and uses connected steering wheel hardware
- Maps pedal inputs to throttle and brake
- Provides force feedback based on vehicle speed
- Uses paddle shifters for takeover events
- Not available on Windows, requires evdev library on Linux/Mac

Sources: [metadrive/engine/core/manual_controller.py:137-201]()

### Xbox/Gamepad Controller

Supports standard gamepads like Xbox controllers:
- Left stick controls steering
- Right stick controls throttle/brake
- Triggers can be used for takeover
- Button mapping for additional functions
- Not available on Windows, requires evdev library on Linux/Mac

Sources: [metadrive/engine/core/manual_controller.py:204-287]()

## Manual Control Policy

The `ManualControlPolicy` class is the core component that integrates controller input into the agent control system. It inherits from `EnvInputPolicy` and translates device inputs into vehicle actions.

```mermaid
classDiagram
    class Controller {
        <<abstract>>
        +process_input(vehicle)
        +process_others(*args, **kwargs)
    }
    
    class KeyboardController {
        -steering: float
        -throttle_brake: float
        -takeover: bool
        +process_input(vehicle)
        +process_others(takeover_callback)
    }
    
    class SteeringWheelController {
        +process_input(vehicle)
    }
    
    class XboxController {
        +process_input(vehicle)
    }
    
    class EnvInputPolicy {
        +act(agent_id)
    }
    
    class ManualControlPolicy {
        -controller: Controller
        +act(agent_id)
        +toggle_takeover()
    }
    
    class TakeoverPolicy {
        -takeover: bool
        +act(agent_id)
    }
    
    Controller <|-- KeyboardController
    Controller <|-- SteeringWheelController
    Controller <|-- XboxController
    
    EnvInputPolicy <|-- ManualControlPolicy
    EnvInputPolicy <|-- TakeoverPolicy
    
    ManualControlPolicy --> Controller : uses
```

Sources: [metadrive/policy/manual_control_policy.py:38-96]()

### Configuration

Manual control can be enabled through the environment configuration:

```python
env = MetaDriveEnv(
    {
        "use_render": True,
        "manual_control": True,
        "controller": "keyboard"  # Options: "keyboard", "steering_wheel", "xbox"
    }
)
```

When `manual_control` is set to `True`, MetaDrive will initialize the appropriate controller based on the "controller" parameter. If the specified controller fails to initialize (e.g., hardware not available), it will fall back to keyboard control.

Sources: [metadrive/policy/manual_control_policy.py:45-66](), [metadrive/manager/agent_manager.py:55-75]()

### Expert Takeover

Manual control includes the ability to toggle between manual driving and AI-driven "expert" control. This is useful for:

1. Demonstrations where AI handles most driving but human can intervene
2. Collecting data where expert driving is the default, but human can take over for specific scenarios
3. Testing where manual control is used for setup, then AI takes over for repeated trials

The toggle is handled by setting `expert_takeover` for the agent, which can be triggered with the 'T' key during simulation.

Sources: [metadrive/policy/manual_control_policy.py:92-95](), [metadrive/examples/drive_in_single_agent_env.py:53-76]()

## Usage Examples

### Basic Implementation

Here's a minimal example showing how to set up manual control:

```python
from metadrive import MetaDriveEnv

env = MetaDriveEnv(
    {
        "use_render": True,  # Must be True for interactive control
        "manual_control": True,
        "controller": "keyboard"  # Default controller
    }
)

obs, _ = env.reset()
for i in range(1000):
    # Actions passed here are ignored when manual_control is active
    # for the tracked vehicle
    obs, reward, terminated, truncated, info = env.step([0, 0])
    
    # Rendering is required to capture user input
    env.render()
    
    if terminated or truncated:
        env.reset()
```

Sources: [metadrive/examples/drive_in_single_agent_env.py:21-78]()

### Action Format

When using manual control, the controller produces actions in the format:

```
[steering, throttle_brake]
```

- `steering`: Float in range [-1.0, 1.0], where negative values turn left and positive values turn right
- `throttle_brake`: Float in range [-1.0, 1.0], where positive values accelerate and negative values brake/reverse

This is the same format used by RL agents and other policies in MetaDrive, allowing for seamless transitions between manual and automated control.

Sources: [metadrive/engine/core/manual_controller.py:119-125](), [metadrive/policy/manual_control_policy.py:82-90]()

## Advanced Features

### Takeover Policies

MetaDrive provides specialized takeover policies that allow sharing control between automated agents and human input:

1. `TakeoverPolicy`: Allows the user to take control temporarily while an agent is normally in control
2. `TakeoverPolicyWithoutBrake`: Similar to `TakeoverPolicy` but ignores braking input from the human controller

These policies are particularly useful for human-in-the-loop reinforcement learning or for testing interventions in mostly-automated driving scenarios.

```python
# Example config using takeover policy
env = MetaDriveEnv({
    "use_render": True,
    "manual_control": True,
    "agent_policy": TakeoverPolicy
})
```

Sources: [metadrive/policy/manual_control_policy.py:98-144](), [metadrive/manager/agent_manager.py:66-67]()

### Multi-Agent Control

Manual control is also supported in multi-agent environments. The `AgentManager` tracks which agent is currently "tracked" for manual control purposes, and users can switch between controlling different agents.

```python
# Example multi-agent environment with manual control
env = MultiAgentMetaDrive({
    "use_render": True,
    "manual_control": True,
    "agent_policy": ManualControllableIDMPolicy  # IDM with manual takeover capability
})
```

In multi-agent mode, manual control applies only to the currently tracked agent, while other agents follow their assigned policies (usually IDM or other automated policies).

Sources: [metadrive/examples/drive_in_multi_agent_env.py:50-83]()

## Implementation Details

### Controller Selection

The controller instance is initialized based on the environment configuration. The function `get_controller()` handles controller selection and fallback logic:

```python
def get_controller(controller_name, pygame_control):
    """Get the controller object.

    Args:
        controller_name: The controller name.
        pygame_control: Whether to use Pygame as the interface to receive keyboard signal if using keyboard.

    Returns:
        The instance of controller or None if error.
    """
    controller_name = str(controller_name).lower()
    if controller_name == "keyboard":
        return KeyboardController(pygame_control=pygame_control)
    elif controller_name in ["xboxController", "xboxcontroller", "xbox", "gamepad", "joystick", "steering_wheel",
                             "wheel"]:
        try:
            if controller_name in ["steering_wheel", "wheel"]:
                return SteeringWheelController()
            else:
                return XboxController()
        except Exception:
            return None
    else:
        raise ValueError("No such a controller type: {}".format(controller_name))
```

Sources: [metadrive/policy/manual_control_policy.py:12-35]()

### Agent Manager Integration

The `VehicleAgentManager` class determines which policy to use based on configuration settings. For manual control, it checks these conditions:

```python
def agent_policy(self):
    from metadrive.engine.engine_utils import get_global_config
    # Takeover policy shares the control between RL agent (whose action is input via env.step)
    # and external control device (whose action is input via controller).
    if get_global_config()["agent_policy"] in [TakeoverPolicy, TakeoverPolicyWithoutBrake]:
        return get_global_config()["agent_policy"]
    if get_global_config()["manual_control"]:
        if get_global_config().get("use_AI_protector", False):
            policy = AIProtectPolicy
        else:
            policy = ManualControlPolicy
    else:
        policy = get_global_config()["agent_policy"]
    return policy
```

Sources: [metadrive/manager/agent_manager.py:54-75]()

## Troubleshooting

Common issues when using manual control include:

1. **No response to inputs**: Ensure `use_render=True` is set in the environment config, as input processing requires an active rendering context.

2. **Hardware controllers not working**: 
   - Steering wheel and Xbox controllers are only supported on Linux and Mac, not Windows
   - The evdev library must be installed (`pip install evdev`)
   - The user must have permission to access input devices

3. **Renderer issues**: The default Panda3D renderer is required for keyboard controls when not using Pygame. If using Pygame for rendering, set `pygame_control=True` when initializing the controller.

Sources: [metadrive/engine/core/manual_controller.py:8-13](), [metadrive/policy/manual_control_policy.py:52-64]()

## Summary

Manual control in MetaDrive provides a flexible system for human interaction with the simulation. It supports multiple input devices, can be combined with automated policies through takeover mechanisms, and integrates seamlessly with the agent management system in both single and multi-agent environments.

---

# Page: Policy System

# Policy System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/envs/metadrive_env.py](metadrive/envs/metadrive_env.py)
- [metadrive/manager/scenario_traffic_manager.py](metadrive/manager/scenario_traffic_manager.py)
- [metadrive/manager/traffic_manager.py](metadrive/manager/traffic_manager.py)
- [metadrive/obs/top_down_obs.py](metadrive/obs/top_down_obs.py)
- [metadrive/obs/top_down_obs_multi_channel.py](metadrive/obs/top_down_obs_multi_channel.py)
- [metadrive/policy/idm_policy.py](metadrive/policy/idm_policy.py)
- [metadrive/policy/replay_policy.py](metadrive/policy/replay_policy.py)
- [metadrive/scenario/parse_object_state.py](metadrive/scenario/parse_object_state.py)
- [metadrive/tests/vis_env/vis_waymo_env.py](metadrive/tests/vis_env/vis_waymo_env.py)
- [metadrive/utils/draw_top_down_map.py](metadrive/utils/draw_top_down_map.py)
- [metadrive/utils/interpolating_line.py](metadrive/utils/interpolating_line.py)

</details>



## Purpose and Scope

The Policy System in MetaDrive defines the control logic for vehicles and traffic participants. It provides the decision-making layer that determines steering and acceleration actions for all moving objects in the simulation. This system bridges high-level driving behaviors (lane changing, trajectory following, human input) with low-level vehicle control commands.

For information about how policies are assigned to vehicles and managed during simulation, see the Agent Management and Control system ([8](#8)). For details on the manual control input devices, see Manual Control System ([8.2](#8.2)).

---

## Policy Architecture Overview

All policies in MetaDrive implement a common interface centered around the `act()` method, which returns control actions. Policies receive a `control_object` (typically a `BaseVehicle`) and use its sensors, state, and navigation to compute appropriate actions.

```mermaid
graph TB
    subgraph "Policy Hierarchy"
        BasePolicy["BasePolicy<br/>(Abstract Base)"]
        ManualControl["ManualControlPolicy<br/>Human Input"]
        Takeover["TakeoverPolicy<br/>Human Override"]
        IDM["IDMPolicy<br/>Intelligent Driver Model"]
        TrajectoryIDM["TrajectoryIDMPolicy<br/>Path Following"]
        ManualIDM["ManualControllableIDMPolicy<br/>Hybrid Control"]
        Replay["ReplayTrafficParticipantPolicy<br/>Trajectory Replay"]
        ReplayEgo["ReplayEgoCarPolicy<br/>SDC Replay"]
    end
    
    subgraph "Policy Assignment"
        PGTrafficMgr["PGTrafficManager"]
        ScenarioTrafficMgr["ScenarioTrafficManager"]
        AgentMgr["VehicleAgentManager"]
    end
    
    subgraph "Control Flow"
        Vehicle["BaseVehicle.before_step"]
        Physics["BulletPhysics"]
    end
    
    BasePolicy --> ManualControl
    BasePolicy --> Takeover
    BasePolicy --> IDM
    BasePolicy --> Replay
    
    IDM --> TrajectoryIDM
    IDM --> ManualIDM
    Replay --> ReplayEgo
    
    PGTrafficMgr -->|assigns| IDM
    ScenarioTrafficMgr -->|assigns| Replay
    ScenarioTrafficMgr -->|assigns| TrajectoryIDM
    AgentMgr -->|assigns| ManualControl
    
    ManualControl -->|action| Vehicle
    IDM -->|action| Vehicle
    Replay -->|state| Vehicle
    Vehicle --> Physics
```

**Policy Assignment Flow**

Sources: [metadrive/policy/idm_policy.py:1-504](), [metadrive/policy/replay_policy.py:1-89](), [metadrive/manager/traffic_manager.py:1-423](), [metadrive/manager/scenario_traffic_manager.py:1-410]()

---

## BasePolicy Interface

While the `BasePolicy` source is not provided in the files, its interface can be inferred from policy implementations:

| Method | Purpose | Returns |
|--------|---------|---------|
| `__init__(control_object, random_seed)` | Initialize policy with vehicle reference and seed | - |
| `act(*args, **kwargs)` | Compute control action for current timestep | `[steering, acceleration]` or `None` |
| `reset()` | Reset internal state between episodes | - |
| `action_info` | Dictionary storing action metadata | `dict` |

All policies maintain a reference to their `control_object` (the vehicle they control) and can access its sensors, navigation, and physical state through this reference.

Sources: [metadrive/policy/idm_policy.py:225-230](), [metadrive/policy/replay_policy.py:17-21]()

---

## IDM-Based Policies

### IDMPolicy: Intelligent Driver Model

The `IDMPolicy` class implements a realistic autonomous driving behavior based on the Intelligent Driver Model (IDM) for longitudinal control and PID controllers for lateral control. It is the primary policy used for traffic vehicles in procedurally generated environments.

```mermaid
graph TB
    subgraph "IDMPolicy Components"
        Act["act()<br/>Main Decision Loop"]
        MoveNext["move_to_next_road()<br/>Routing Logic"]
        LaneChange["lane_change_policy()<br/>Overtaking Decisions"]
        Steering["steering_control()<br/>PID Lateral Control"]
        Acceleration["acceleration()<br/>IDM Longitudinal"]
    end
    
    subgraph "Perception"
        Lidar["control_object.lidar"]
        FrontBack["FrontBackObjects<br/>Object Detection"]
        CurrentLanes["navigation.current_ref_lanes"]
    end
    
    subgraph "Parameters"
        NormalSpeed["NORMAL_SPEED = 30 km/h"]
        CreepSpeed["CREEP_SPEED = 5 km/h"]
        TimeWanted["TIME_WANTED = 1.5s"]
        DistWanted["DISTANCE_WANTED = 10m"]
        LaneChangeFreq["LANE_CHANGE_FREQ = 50 steps"]
    end
    
    Act --> MoveNext
    Act --> FrontBack
    MoveNext --> CurrentLanes
    FrontBack --> LaneChange
    LaneChange --> Steering
    LaneChange --> Acceleration
    
    Lidar --> FrontBack
    
    Parameters --> Act
```

**IDM Policy Decision Flow**

**Key Parameters** ([metadrive/policy/idm_policy.py:185-223]()):

| Parameter | Value | Description |
|-----------|-------|-------------|
| `NORMAL_SPEED` | 30 km/h | Target cruising speed |
| `CREEP_SPEED` | 5 km/h | Speed when waiting for safe lane change |
| `TIME_WANTED` | 1.5 s | Desired time gap to front vehicle |
| `DISTANCE_WANTED` | 10.0 m | Desired jam distance to front vehicle |
| `DELTA` | 10.0 | Exponent of velocity term in IDM formula |
| `LANE_CHANGE_FREQ` | 50 steps | Minimum steps between lane changes |
| `SAFE_LANE_CHANGE_DISTANCE` | 15 m | Minimum clearance for lane change |

**Action Computation** ([metadrive/policy/idm_policy.py:236-268]()):

1. **Routing**: `move_to_next_road()` updates `routing_target_lane` based on navigation checkpoints
2. **Perception**: Uses `FrontBackObjects.get_find_front_back_objs()` to detect vehicles in current, left, and right lanes
3. **Lane Change Logic**: `lane_change_policy()` decides whether to change lanes based on:
   - Road topology changes (lane merging)
   - Overtaking opportunities (speed differential > 10 km/h)
   - Safety checks (front/back clearance)
4. **Steering Control**: PID controller tracks target lane centerline ([metadrive/policy/idm_policy.py:294-302]())
5. **Acceleration Control**: IDM formula balances desired speed with safe following distance ([metadrive/policy/idm_policy.py:304-312]())

**IDM Acceleration Formula**:
```
acc = ACC_FACTOR * (1 - (v / v_target)^DELTA) - ACC_FACTOR * (d_star / d)^2

where:
  d_star = d0 + v*T + v*dv / (2*sqrt(a*b))
  d0 = DISTANCE_WANTED
  T = TIME_WANTED
  dv = velocity difference with front vehicle
```

Sources: [metadrive/policy/idm_policy.py:178-413]()

### FrontBackObjects: Perception Utility

The `FrontBackObjects` class provides structured access to nearby vehicles for decision-making:

```mermaid
graph LR
    subgraph "Lane Structure"
        Left["Left Lane"]
        Current["Current Lane"]
        Right["Right Lane"]
    end
    
    subgraph "Detected Objects"
        LF["left_front_object()"]
        F["front_object()"]
        RF["right_front_object()"]
        LB["left_back_object()"]
        B["back_object()"]
        RB["right_back_object()"]
    end
    
    subgraph "Distances"
        LFD["left_front_min_distance()"]
        FD["front_min_distance()"]
        RFD["right_front_min_distance()"]
        LBD["left_back_min_distance()"]
        BD["back_min_distance()"]
        RBD["right_back_min_distance()"]
    end
    
    Left --> LF
    Left --> LB
    Current --> F
    Current --> B
    Right --> RF
    Right --> RB
    
    LF --> LFD
    F --> FD
    RF --> RFD
    LB --> LBD
    B --> BD
    RB --> RBD
```

**FrontBackObjects Detection Grid**

The `get_find_front_back_objs()` method ([metadrive/policy/idm_policy.py:83-133]()) searches for the nearest objects in six positions (front/back × left/current/right), considering:
- Objects on the current lane
- Objects on adjacent lanes at the same longitudinal position
- Objects on connected downstream/upstream lanes

Sources: [metadrive/policy/idm_policy.py:11-176]()

### TrajectoryIDMPolicy: Path Following

`TrajectoryIDMPolicy` specializes `IDMPolicy` for following a predetermined trajectory while maintaining IDM-based speed control. It is used in scenario-based environments for reactive traffic vehicles.

**Key Differences from Base IDMPolicy**:
- `traj_to_follow`: A `PointLane` representing the desired trajectory ([metadrive/policy/idm_policy.py:446]())
- `enable_lane_change`: Always `False` (no lane changes, follow path exactly)
- `destination`: Target endpoint for arrival detection ([metadrive/policy/idm_policy.py:449]())
- Selective speed control: IDM acceleration computed only every `IDM_ACT_BATCH_SIZE` steps for performance ([metadrive/policy/idm_policy.py:475-489]())

**Arrival Detection** ([metadrive/policy/idm_policy.py:460-463]()):
```
arrive_destination = norm(vehicle.position - destination) < DEST_REGION_RADIUS (2m)
```

Sources: [metadrive/policy/idm_policy.py:436-504]()

### ManualControllableIDMPolicy: Hybrid Control

This policy enables seamless switching between manual control and IDM automation ([metadrive/policy/idm_policy.py:415-434]()):

```mermaid
graph TB
    Check{"control_object ==<br/>engine.current_track_agent?"}
    Manual["ManualControlPolicy.act()<br/>Use keyboard/wheel input"]
    IDM["IDMPolicy.act()<br/>Use autonomous control"]
    
    Check -->|Yes| Manual
    Check -->|No| IDM
```

**Hybrid Control Logic**

Used primarily in multi-agent environments where one vehicle is manually controlled while others use IDM. The policy checks if its `control_object` matches `engine.current_track_agent` to decide which behavior to use.

Sources: [metadrive/policy/idm_policy.py:415-434]()

---

## Replay Policies

Replay policies deterministically reproduce recorded trajectories from real-world datasets, ensuring that traffic participants follow their original behavior exactly.

### ReplayTrafficParticipantPolicy

The base replay policy directly sets vehicle state from recorded data without using physics simulation for the replayed vehicle:

```mermaid
graph TB
    Track["track: Recorded Trajectory"]
    Parse["get_trajectory_info()<br/>Parse all timesteps"]
    TrajInfo["traj_info: List[state_dict]"]
    
    Act["act()<br/>At current timestep"]
    Valid{"is_current_step_valid?"}
    SetState["Set position, velocity,<br/>heading, angular_velocity"]
    ReturnNone["return None<br/>(no physics action)"]
    
    Track --> Parse
    Parse --> TrajInfo
    TrajInfo --> Act
    Act --> Valid
    Valid -->|Yes| SetState
    Valid -->|No| ReturnNone
    SetState --> ReturnNone
```

**Replay Policy State Setting Flow**

**Implementation Details** ([metadrive/policy/replay_policy.py:10-75]()):

1. **Initialization**: `get_trajectory_info()` parses the entire trajectory into a list of state dictionaries using `parse_object_state()`
2. **Lazy Parsing**: States before `episode_step` are set to `None` to save computation
3. **Action Execution**: `act()` retrieves the state for current timestep and directly sets:
   - `position`: Via `control_object.set_position()`
   - `velocity`: Via `control_object.set_velocity()`
   - `heading_theta`: Via `control_object.set_heading_theta()`
   - `angular_velocity`: Via `control_object.set_angular_velocity()`
4. **Physics Bypass**: Returns `None` so `BaseVehicle.before_step()` does not overwrite the replayed state with physics-based control

**Optional Static Mode** ([metadrive/policy/replay_policy.py:71-72]()):
If `set_static=True` in config, vehicles are marked as static in the physics engine, preventing them from "falling" but making motion appear chunky.

Sources: [metadrive/policy/replay_policy.py:10-75]()

### ReplayEgoCarPolicy

Specialized for replaying the ego vehicle (SDC - Self-Driving Car) in scenario-based environments ([metadrive/policy/replay_policy.py:77-89]()):

**Key Differences**:
- Retrieves trajectory directly from `engine.data_manager.current_scenario["tracks"]`
- Uses `metadata["sdc_id"]` to identify the SDC track
- Parses all timesteps upfront (no lazy parsing)

This policy is typically used with `agent_policy=ReplayEgoCarPolicy` config to ensure the ego vehicle follows its recorded trajectory exactly, useful for:
- Debugging scenario loading
- Visualizing original behavior
- Generating ground-truth comparisons

Sources: [metadrive/policy/replay_policy.py:77-89]()

---

## Policy Assignment and Management

Policies are assigned to vehicles by manager classes, which maintain the mapping between vehicle IDs and policy instances.

```mermaid
graph TB
    subgraph "PGTrafficManager<br/>(Procedural Generation)"
        CreateBasic["_create_basic_vehicles()"]
        CreateTrigger["_create_trigger_vehicles()"]
        SpawnVehicle1["spawn_object(vehicle_type)"]
        AddPolicyIDM["add_policy(v.id, IDMPolicy, v, seed)"]
    end
    
    subgraph "ScenarioTrafficManager<br/>(Real-world Replay)"
        SpawnVehicle2["spawn_vehicle(scenario_id, track)"]
        CheckMoving{"Is vehicle moving<br/>and behind ego?"}
        AddPolicyReplay["add_policy(v.name,<br/>ReplayTrafficParticipantPolicy)"]
        AddPolicyTrajIDM["add_policy(v.name,<br/>TrajectoryIDMPolicy,<br/>idm_route)"]
    end
    
    subgraph "Policy Execution"
        BeforeStep["Manager.before_step()"]
        GetPolicy["engine.get_policy(v.name)"]
        PolicyAct["policy.act()"]
        VehicleBeforeStep["vehicle.before_step(action)"]
    end
    
    CreateBasic --> SpawnVehicle1
    CreateTrigger --> SpawnVehicle1
    SpawnVehicle1 --> AddPolicyIDM
    
    SpawnVehicle2 --> CheckMoving
    CheckMoving -->|No or far| AddPolicyReplay
    CheckMoving -->|Yes and close| AddPolicyTrajIDM
    
    BeforeStep --> GetPolicy
    GetPolicy --> PolicyAct
    PolicyAct --> VehicleBeforeStep
```

**Policy Assignment in Traffic Managers**

### PGTrafficManager Assignment

For procedurally generated traffic ([metadrive/manager/traffic_manager.py:215-233]()):

1. **Vehicle Creation**: `spawn_object()` creates a traffic vehicle with random type
2. **Policy Addition**: `add_policy(vehicle.id, IDMPolicy, vehicle, seed)` assigns IDM
3. **Execution**: In `before_step()`, retrieves policy and calls `vehicle.before_step(policy.act())`

### ScenarioTrafficManager Assignment

For scenario-based traffic ([metadrive/manager/scenario_traffic_manager.py:175-263]()):

**Decision Criteria** for policy type:

| Condition | Policy Type | Reason |
|-----------|-------------|--------|
| `no_static_vehicles=True` and vehicle is static | None (skip spawn) | Filter out parked cars |
| `reactive_traffic=False` | `ReplayTrafficParticipantPolicy` | Deterministic replay |
| Vehicle moving distance < 5m | `ReplayTrafficParticipantPolicy` | Treat as static |
| Vehicle heading differs > 90° from ego | `ReplayTrafficParticipantPolicy` | Oncoming/perpendicular traffic |
| Vehicle behind ego (`heading_dist < -1m`) | `TrajectoryIDMPolicy` | Reactive following behavior |
| Otherwise | `ReplayTrafficParticipantPolicy` | Default to replay |

**Batched IDM Execution** ([metadrive/manager/scenario_traffic_manager.py:74-80]()):
To improve performance, `TrajectoryIDMPolicy` instances are assigned a `policy_index` (0 to `IDM_ACT_BATCH_SIZE-1`). Only policies with matching `(episode_step % IDM_ACT_BATCH_SIZE) == policy_index` compute new acceleration each step, while others reuse the previous value.

Sources: [metadrive/manager/traffic_manager.py:34-423](), [metadrive/manager/scenario_traffic_manager.py:26-410]()

---

## Action Flow and Integration

The complete flow from policy decision to vehicle motion:

```mermaid
sequenceDiagram
    participant Manager as TrafficManager
    participant Engine as BaseEngine
    participant Policy as Policy Instance
    participant Vehicle as BaseVehicle
    participant Physics as BulletPhysics
    
    Note over Manager,Engine: Simulation Step Begins
    
    Manager->>Manager: before_step()
    loop For each traffic vehicle
        Manager->>Engine: get_policy(vehicle.name)
        Engine-->>Manager: policy
        Manager->>Policy: act()
        Policy->>Vehicle: Read sensors/navigation
        Vehicle-->>Policy: State information
        Policy-->>Manager: [steering, acceleration]
        Manager->>Vehicle: before_step(action)
    end
    
    Note over Vehicle,Physics: Physics Simulation
    Engine->>Physics: step_simulation()
    Physics-->>Vehicle: Update positions/velocities
    
    Manager->>Manager: after_step()
    loop For each traffic vehicle
        Manager->>Vehicle: after_step()
        Vehicle->>Vehicle: Update collision detection
    end
```

**Policy Execution Sequence**

### Detailed Action Processing

1. **Policy Decision** ([metadrive/manager/traffic_manager.py:95-98]()):
   - Manager calls `engine.get_policy(vehicle.name)` to retrieve policy
   - Policy's `act()` method computes `[steering, acceleration]`
   - For IDM policies: steering from PID, acceleration from IDM formula
   - For replay policies: returns `None` and sets state directly

2. **Vehicle Pre-Step** ([metadrive/manager/traffic_manager.py:97]()):
   - `vehicle.before_step(action)` receives the action
   - Converts steering/acceleration to throttle/brake inputs
   - Updates steering angle for physics simulation
   - For replay policies: state was already set, action is ignored

3. **Physics Simulation**:
   - Bullet physics engine steps forward
   - Applies forces, resolves collisions
   - Updates positions and velocities

4. **Post-Step Updates** ([metadrive/manager/traffic_manager.py:100-126]()):
   - `vehicle.after_step()` updates collision flags
   - Vehicles off-road are removed and respawned (if `TrafficMode.Respawn`)
   - For `TrajectoryIDMPolicy`: Check `arrive_destination` and clean up

Sources: [metadrive/manager/traffic_manager.py:79-126](), [metadrive/manager/scenario_traffic_manager.py:71-149]()

---

## Common Usage Patterns

### Pattern 1: Procedural Traffic with IDM

Default configuration for `MetaDriveEnv` ([metadrive/envs/metadrive_env.py:292-300]()):

```python
env = MetaDriveEnv({"traffic_density": 0.2})
# PGTrafficManager automatically assigns IDMPolicy to all traffic vehicles
```

The `PGMapManager` generates random road networks, and `PGTrafficManager` spawns vehicles with `IDMPolicy` according to `traffic_density`.

### Pattern 2: Scenario Replay with Deterministic Traffic

Configuration for exact replay ([metadrive/tests/vis_env/vis_waymo_env.py:21-39]()):

```python
env = ScenarioEnv({
    "agent_policy": ReplayEgoCarPolicy,
    "reactive_traffic": False,
    "data_directory": "path/to/waymo"
})
```

Both ego vehicle and traffic use replay policies, reproducing the original scenario exactly.

### Pattern 3: Scenario with Reactive Traffic

Configuration for mixed replay/reactive ([metadrive/manager/scenario_traffic_manager.py:250-262]()):

```python
env = ScenarioEnv({
    "agent_policy": MyRLPolicy,  # Custom RL policy for ego
    "reactive_traffic": True,  # Enable TrajectoryIDMPolicy
    "filter_overlapping_car": True  # Don't spawn cars on top of ego
})
```

Ego vehicle uses custom policy, traffic behind ego uses `TrajectoryIDMPolicy` for reactive behavior, other traffic uses replay.

### Pattern 4: Manual Control with IDM Traffic

Configuration for human driving with autonomous traffic:

```python
env = MetaDriveEnv({
    "manual_control": True,  # Ego uses ManualControlPolicy
    "traffic_density": 0.3,  # Traffic uses IDMPolicy
    "use_render": True
})
```

Human controls ego vehicle via keyboard/steering wheel, while traffic vehicles autonomously follow IDM behavior.

### Pattern 5: Multi-Agent with Hybrid Control

Configuration using `ManualControllableIDMPolicy`:

```python
from metadrive.policy.idm_policy import ManualControllableIDMPolicy

env = MultiAgentMetaDrive({
    "agent_configs": {
        "agent0": {"policy": ManualControllableIDMPolicy},
        "agent1": {"policy": ManualControllableIDMPolicy},
    }
})
# User can switch control between agents using keys
```

All agents use IDM by default, but the currently tracked agent accepts manual input.

Sources: [metadrive/envs/metadrive_env.py:292-301](), [metadrive/tests/vis_env/vis_waymo_env.py:21-50](), [metadrive/policy/idm_policy.py:415-434]()

---

## Summary

The Policy System in MetaDrive provides three main policy families:

1. **IDM-Based Policies**: Autonomous driving with realistic behavior (lane changing, car following, routing)
2. **Replay Policies**: Deterministic reproduction of recorded trajectories from real-world data
3. **Manual Control Policies**: Human input integration for interactive driving

All policies implement the `act()` interface and are assigned to vehicles by manager classes (`PGTrafficManager`, `ScenarioTrafficManager`, `VehicleAgentManager`). The system supports seamless switching between policy types and enables hybrid scenarios mixing procedural generation with real-world data replay.

---

# Page: IDM Policy

# IDM Policy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/envs/metadrive_env.py](metadrive/envs/metadrive_env.py)
- [metadrive/manager/traffic_manager.py](metadrive/manager/traffic_manager.py)
- [metadrive/policy/idm_policy.py](metadrive/policy/idm_policy.py)
- [metadrive/tests/vis_env/vis_waymo_env.py](metadrive/tests/vis_env/vis_waymo_env.py)
- [metadrive/utils/interpolating_line.py](metadrive/utils/interpolating_line.py)

</details>



## Purpose and Scope

This document describes the **IDMPolicy** system, which implements the Intelligent Driver Model (IDM) for realistic autonomous vehicle behavior in MetaDrive. IDM Policy is primarily used to control background traffic vehicles, providing human-like driving characteristics including car-following, lane changing, and navigation. This page covers the core `IDMPolicy` class, its decision-making algorithms, control mechanisms, and policy variants.

For information about how traffic vehicles are spawned and managed with IDM policies, see [Traffic Manager](#9.3). For replay-based policies used in scenario-based environments, see [Replay Policies](#9.2).

## Overview

The IDM Policy system provides realistic, rule-based driving behavior for traffic vehicles in MetaDrive. It combines:
- **Longitudinal control**: IDM acceleration model for car-following
- **Lateral control**: PID-based steering for lane keeping and lane changes
- **High-level decision making**: Lane change logic for overtaking and routing

The implementation is based on the HighwayEnv codebase and adapted for MetaDrive's road network structure.

**Sources**: [metadrive/policy/idm_policy.py:1-10](), [metadrive/policy/idm_policy.py:178-181]()

## Architecture

```mermaid
graph TB
    subgraph "IDMPolicy Class"
        IDMPolicy["IDMPolicy<br/>(BasePolicy)"]
        Act["act()<br/>Main Decision Loop"]
        MoveToNext["move_to_next_road()<br/>Routing Logic"]
        LaneChangePolicy["lane_change_policy()<br/>Lane Change Decision"]
        SteeringControl["steering_control()<br/>PID Steering"]
        Acceleration["acceleration()<br/>IDM Model"]
    end
    
    subgraph "Supporting Classes"
        FrontBackObjects["FrontBackObjects<br/>Surroundings Detection"]
        PIDController["PIDController<br/>heading_pid, lateral_pid"]
    end
    
    subgraph "Control Object"
        BaseVehicle["BaseVehicle<br/>control_object"]
        Navigation["Navigation Module"]
        Lidar["Lidar Sensor"]
    end
    
    subgraph "Output"
        Action["Action: [steering, acceleration]"]
    end
    
    IDMPolicy --> Act
    Act --> MoveToNext
    Act --> LaneChangePolicy
    Act --> SteeringControl
    Act --> Acceleration
    
    MoveToNext --> Navigation
    LaneChangePolicy --> FrontBackObjects
    SteeringControl --> PIDController
    Acceleration --> FrontBackObjects
    
    FrontBackObjects --> Lidar
    
    Act --> Action
    
    BaseVehicle --> IDMPolicy
    Navigation --> BaseVehicle
    Lidar --> BaseVehicle
```

**Sources**: [metadrive/policy/idm_policy.py:178-413](), [metadrive/policy/idm_policy.py:11-176]()

## Core Classes

### IDMPolicy

The `IDMPolicy` class inherits from `BasePolicy` and implements the main driving logic. It maintains internal state for routing, overtaking timers, and PID controllers.

**Key Attributes**:

| Attribute | Type | Description |
|-----------|------|-------------|
| `control_object` | `BaseVehicle` | The vehicle being controlled |
| `target_speed` | `float` | Desired speed (default: NORMAL_SPEED = 30 km/h) |
| `routing_target_lane` | `AbstractLane` | Current lane in the routing path |
| `overtake_timer` | `int` | Counter for lane change frequency control |
| `heading_pid` | `PIDController` | PID controller for heading (Kp=1.7, Ki=0.01, Kd=3.5) |
| `lateral_pid` | `PIDController` | PID controller for lateral position (Kp=0.3, Ki=0.002, Kd=0.05) |
| `enable_lane_change` | `bool` | Whether lane changes are enabled |

**Sources**: [metadrive/policy/idm_policy.py:178-234]()

### FrontBackObjects

The `FrontBackObjects` class encapsulates detected objects in three lanes (left, current, right) with both front and back objects. It provides utility methods for querying surrounding vehicles.

```mermaid
graph LR
    subgraph "FrontBackObjects Structure"
        LeftFront["left_front_object()<br/>front_objs[0]"]
        Front["front_object()<br/>front_objs[1]"]
        RightFront["right_front_object()<br/>front_objs[2]"]
        
        LeftBack["left_back_object()<br/>back_objs[0]"]
        Back["back_object()<br/>back_objs[1]"]
        RightBack["right_back_object()<br/>back_objs[2]"]
    end
    
    subgraph "Distance Arrays"
        FrontDist["front_dist: [left, center, right]"]
        BackDist["back_dist: [left, center, right]"]
    end
    
    LeftFront -.-> FrontDist
    Front -.-> FrontDist
    RightFront -.-> FrontDist
    LeftBack -.-> BackDist
    Back -.-> BackDist
    RightBack -.-> BackDist
```

**Key Methods**:
- `get_find_front_back_objs()`: Static method that searches all objects and returns front/back vehicles in three lanes with their distances
- `get_find_front_back_objs_single_lane()`: Variant that only considers the current lane, used by `TrajectoryIDMPolicy`

**Sources**: [metadrive/policy/idm_policy.py:11-176]()

## Control Loop

The `act()` method implements the main decision loop that executes every simulation step:

```mermaid
flowchart TD
    Start["act() called"] --> MoveNext["move_to_next_road()<br/>Update routing_target_lane"]
    MoveNext --> CheckSuccess{"success &&<br/>enable_lane_change?"}
    
    CheckSuccess -->|Yes| LaneChange["lane_change_policy()<br/>Evaluate lane change"]
    CheckSuccess -->|No| LaneFollow["Use current lane<br/>get_find_front_back_objs()"]
    
    LaneChange --> GetTargets["Returns:<br/>acc_front_obj<br/>acc_front_dist<br/>steering_target_lane"]
    LaneFollow --> GetTargets
    
    GetTargets --> Steering["steering_control(target_lane)<br/>PID-based steering"]
    GetTargets --> Accel["acceleration(front_obj, dist)<br/>IDM-based acceleration"]
    
    Steering --> CombineAction["action = [steering, acc]"]
    Accel --> CombineAction
    
    CombineAction --> Return["Return action"]
```

**Sources**: [metadrive/policy/idm_policy.py:236-268]()

### Routing Logic

The `move_to_next_road()` method manages lane transitions when the vehicle moves between road segments:

**Logic**:
1. If `routing_target_lane` is `None`, initialize it to the vehicle's current lane
2. If `routing_target_lane` is not in `current_ref_lanes`, search for a connecting lane
3. If the vehicle changes lane within current road, update `routing_target_lane` and reset overtake timer

**Sources**: [metadrive/policy/idm_policy.py:270-292]()

## Steering Control

Steering is computed using two cascaded PID controllers:

```mermaid
graph LR
    subgraph "Inputs"
        VehiclePos["Vehicle Position"]
        VehicleHeading["Vehicle Heading θ_v"]
        TargetLane["Target Lane"]
    end
    
    subgraph "Lane Coordinate System"
        LocalCoords["local_coordinates()<br/>→ (long, lat)"]
        LaneHeading["heading_theta_at(long+1)<br/>→ θ_lane"]
    end
    
    subgraph "PID Controllers"
        HeadingPID["heading_pid<br/>Input: -wrap_to_pi(θ_lane - θ_v)"]
        LateralPID["lateral_pid<br/>Input: -lat"]
    end
    
    subgraph "Output"
        Steering["steering = heading_pid + lateral_pid"]
    end
    
    VehiclePos --> LocalCoords
    TargetLane --> LocalCoords
    TargetLane --> LaneHeading
    LocalCoords --> LateralPID
    
    VehicleHeading --> HeadingPID
    LaneHeading --> HeadingPID
    
    HeadingPID --> Steering
    LateralPID --> Steering
```

**Implementation**:
```python
long, lat = target_lane.local_coordinates(ego_vehicle.position)
lane_heading = target_lane.heading_theta_at(long + 1)
v_heading = ego_vehicle.heading_theta
steering = heading_pid.get_result(-wrap_to_pi(lane_heading - v_heading))
steering += lateral_pid.get_result(-lat)
```

The two-stage approach allows the vehicle to:
1. Align its heading with the lane direction (heading PID)
2. Minimize lateral offset from lane center (lateral PID)

**Sources**: [metadrive/policy/idm_policy.py:294-302]()

## Acceleration Control (IDM Model)

The Intelligent Driver Model computes acceleration based on desired speed and distance to front vehicle:

**Formula**:
```
acc = ACC_FACTOR * (1 - (v_ego / v_target)^DELTA)
      - ACC_FACTOR * (desired_gap / distance)^2
```

**Parameters**:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `DISTANCE_WANTED` | 10.0 m | Minimum jam distance |
| `TIME_WANTED` | 1.5 s | Desired time headway |
| `DELTA` | 10.0 | Velocity exponent |
| `ACC_FACTOR` | 1.0 | Acceleration factor |
| `DEACC_FACTOR` | -5.0 | Deceleration factor |

**Desired Gap Calculation**:
```
d* = d0 + v*τ + v*Δv / (2*sqrt(a*b))
```
Where:
- `d0` = `DISTANCE_WANTED`
- `τ` = `TIME_WANTED`
- `Δv` = velocity difference to front vehicle
- `a*b` = product of acceleration and deceleration factors

**Sources**: [metadrive/policy/idm_policy.py:304-321](), [metadrive/policy/idm_policy.py:185-223]()

## Lane Change Logic

The `lane_change_policy()` method implements sophisticated lane change behavior:

```mermaid
flowchart TD
    Start["lane_change_policy(all_objects)"] --> GetSurrounding["FrontBackObjects.get_find_front_back_objs()<br/>Detect vehicles in 3 lanes"]
    GetSurrounding --> CheckTrafficLight{"Front object is<br/>BaseTrafficLight?"}
    
    CheckTrafficLight -->|Yes| LaneFollow["lane_follow()<br/>Keep current lane"]
    CheckTrafficLight -->|No| CheckLaneDecrease{"Next road has<br/>fewer lanes?"}
    
    CheckLaneDecrease -->|Yes| DetermineRange["available_routing_index_range<br/>= valid lane indices"]
    CheckLaneDecrease -->|No| CheckOvertake{"Overtake conditions<br/>met?"}
    
    DetermineRange --> CheckCurrentLane{"Current lane<br/>in valid range?"}
    CheckCurrentLane -->|No| CheckDirection{"Need to go<br/>left or right?"}
    
    CheckDirection -->|Left| CheckLeftSafe{"Left back dist >= SAFE_DIST<br/>&& left front dist >= 5?"}
    CheckDirection -->|Right| CheckRightSafe{"Right back dist >= SAFE_DIST<br/>&& right front dist >= 5?"}
    
    CheckLeftSafe -->|No| Creep["target_speed = CREEP_SPEED<br/>Wait for safe gap"]
    CheckLeftSafe -->|Yes| ChangeLeft["Return left lane<br/>left_front_obj, left_dist"]
    
    CheckRightSafe -->|No| Creep
    CheckRightSafe -->|Yes| ChangeRight["Return right lane<br/>right_front_obj, right_dist"]
    
    CheckCurrentLane -->|Yes| CheckOvertake
    CheckOvertake -->|Yes| EvaluateLanes["Evaluate left/right lanes<br/>for speed advantage"]
    CheckOvertake -->|No| LaneFollow
    
    EvaluateLanes --> SelectBest["Select lane with<br/>LANE_CHANGE_SPEED_INCREASE"]
    SelectBest --> LaneFollow
    
    Creep --> ReturnCreep["Return current lane<br/>with CREEP_SPEED"]
    LaneFollow --> ReturnFollow["Return current lane<br/>with NORMAL_SPEED"]
```

**Overtaking Conditions**:
1. Speed difference from `NORMAL_SPEED` > 3 km/h
2. Front vehicle exists and its speed differs from `NORMAL_SPEED` > 3 km/h
3. `overtake_timer` > `LANE_CHANGE_FREQ` (50 steps)
4. Adjacent lane offers speed increase > `LANE_CHANGE_SPEED_INCREASE` (10 km/h)

**Safety Checks**:
- Back distance must be ≥ `SAFE_LANE_CHANGE_DISTANCE` (15 m)
- Front distance must be ≥ 5 m

**Sources**: [metadrive/policy/idm_policy.py:331-412]()

## Policy Variants

### ManualControllableIDMPolicy

Allows human override of IDM behavior for the currently tracked vehicle:

```mermaid
graph TB
    Act["act(agent_id)"] --> CheckTracked{"control_object ==<br/>engine.current_track_agent?"}
    CheckTracked -->|Yes| ManualAct["manual_control_policy.act()<br/>Human input"]
    CheckTracked -->|No| IDMAct["super().act()<br/>IDM behavior"]
    
    ManualAct --> SetFlag["action_info['manual_control'] = True"]
    IDMAct --> ClearFlag["action_info['manual_control'] = False"]
    
    SetFlag --> Return["Return action"]
    ClearFlag --> Return
```

**Use Case**: Multi-agent environments where one agent can be manually controlled while others use IDM (e.g., `MultiAgentMetaDrive` with `ManualControllableIDMPolicy`).

**Sources**: [metadrive/policy/idm_policy.py:415-433]()

### TrajectoryIDMPolicy

Specialized IDM for traffic vehicles in scenario environments (e.g., Waymo) that follow predefined trajectories:

**Differences from Standard IDM**:

| Feature | Standard IDM | TrajectoryIDM |
|---------|-------------|---------------|
| Lane changes | Enabled | Disabled (`enable_lane_change = False`) |
| Target lane | From navigation | Fixed trajectory (`PointLane`) |
| Object detection | Multi-lane | Single lane only |
| Speed control | Always active | Configurable per call |
| Destination | From navigation | Trajectory end point |

**Parameters**:
- `NORMAL_SPEED`: 40 km/h (higher than standard 30 km/h)
- `IDM_MAX_DIST`: 20 m (detection range)
- `DEST_REGION_RADIUS`: 2 m (arrival threshold)

**act() Method**:
```python
def act(self, do_speed_control, *args, **kwargs):
    if do_speed_control:
        # Use IDM acceleration
        surrounding_objects = FrontBackObjects.get_find_front_back_objs_single_lane(...)
        acc = self.acceleration(acc_front_obj, acc_front_dist)
    else:
        # Use last action's acceleration
        acc = self.last_action[-1]
    
    steering = self.steering_control(self.routing_target_lane)
    return [steering, acc]
```

**Sources**: [metadrive/policy/idm_policy.py:436-503]()

## Integration with Traffic Manager

IDM policies are instantiated by `PGTrafficManager` when spawning traffic vehicles:

```mermaid
graph TB
    subgraph "PGTrafficManager"
        Reset["reset()"]
        CreateBasic["_create_basic_vehicles()"]
        CreateTrigger["_create_trigger_vehicles()"]
        BeforeStep["before_step()"]
    end
    
    subgraph "Vehicle Spawning"
        SpawnVehicle["spawn_object(vehicle_type, config)"]
        CreatePolicy["add_policy(vehicle_id,<br/>IDMPolicy, vehicle, seed)"]
    end
    
    subgraph "Runtime"
        GetPolicy["engine.get_policy(vehicle.name)"]
        ActPolicy["policy.act()"]
        VehicleBeforeStep["vehicle.before_step(action)"]
    end
    
    Reset --> CreateBasic
    Reset --> CreateTrigger
    CreateBasic --> SpawnVehicle
    CreateTrigger --> SpawnVehicle
    SpawnVehicle --> CreatePolicy
    
    BeforeStep --> GetPolicy
    GetPolicy --> ActPolicy
    ActPolicy --> VehicleBeforeStep
```

**Spawning Example** (from `_create_basic_vehicles`):
```python
# Lines 226-232
vehicle_type = self.random_vehicle_type()
traffic_v_config = {"spawn_lane_index": lane.index, "spawn_longitude": long}
traffic_v_config.update(self.engine.global_config["traffic_vehicle_config"])
random_v = self.spawn_object(vehicle_type, vehicle_config=traffic_v_config)
from metadrive.policy.idm_policy import IDMPolicy
self.add_policy(random_v.id, IDMPolicy, random_v, self.generate_seed())
self._traffic_vehicles.append(random_v)
```

**Sources**: [metadrive/manager/traffic_manager.py:215-232](), [metadrive/manager/traffic_manager.py:95-98]()

## Configuration

IDM behavior can be configured through engine global config:

**Configuration Keys**:

| Key | Type | Default | Description |
|-----|------|---------|-------------|
| `enable_idm_lane_change` | `bool` | `True` | Enable/disable lane change logic |
| `disable_idm_deceleration` | `bool` | `False` | Disable IDM deceleration term (always accelerate) |
| `traffic_vehicle_config` | `dict` | See below | Vehicle-specific config for traffic vehicles |

**Default Traffic Vehicle Config** (from `MetaDriveEnv`):
```python
traffic_vehicle_config=dict(
    show_navi_mark=False,
    show_dest_mark=False,
    enable_reverse=False,
    show_lidar=False,
    show_lane_line_detector=False,
    show_side_detector=False,
)
```

**Sources**: [metadrive/policy/idm_policy.py:231-232](), [metadrive/envs/metadrive_env.py:42-49]()

## Parameter Reference

### Speed Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `NORMAL_SPEED` | 30 km/h | Standard cruising speed |
| `CREEP_SPEED` | 5 km/h | Speed when waiting for safe lane change |
| `MAX_SPEED` | 100 km/h | Maximum speed for comparisons |

### Control Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `TAU_ACC` | 0.6 s | Time constant for acceleration |
| `TAU_HEADING` | 0.3 s | Time constant for heading control |
| `TAU_LATERAL` | 0.8 s | Time constant for lateral control |
| `KP_A` | 1.67 | Proportional gain for acceleration |
| `KP_HEADING` | 3.33 | Proportional gain for heading |
| `KP_LATERAL` | 1.25 | Proportional gain for lateral |

### Lane Change Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `LANE_CHANGE_FREQ` | 50 steps | Minimum steps between overtake attempts |
| `LANE_CHANGE_SPEED_INCREASE` | 10 km/h | Required speed advantage for overtaking |
| `SAFE_LANE_CHANGE_DISTANCE` | 15 m | Minimum safe distance for lane changes |
| `MAX_LONG_DIST` | 30 m | Maximum detection distance |

**Sources**: [metadrive/policy/idm_policy.py:185-223]()

---

# Page: Replay Policies

# Replay Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/manager/scenario_traffic_manager.py](metadrive/manager/scenario_traffic_manager.py)
- [metadrive/obs/top_down_obs.py](metadrive/obs/top_down_obs.py)
- [metadrive/obs/top_down_obs_multi_channel.py](metadrive/obs/top_down_obs_multi_channel.py)
- [metadrive/policy/replay_policy.py](metadrive/policy/replay_policy.py)
- [metadrive/scenario/parse_object_state.py](metadrive/scenario/parse_object_state.py)
- [metadrive/utils/draw_top_down_map.py](metadrive/utils/draw_top_down_map.py)

</details>



## Purpose and Scope

This document covers the replay policy system in MetaDrive, which enables deterministic playback of recorded real-world trajectories from datasets like Waymo Open Dataset and nuScenes. Replay policies directly set object positions, velocities, and orientations at each simulation step to match recorded data, bypassing the physics engine's dynamics model.

For information about reactive traffic policies that generate behaviors dynamically, see [IDM Policy](#9.1). For details on how traffic is managed in scenario environments, see [Traffic Manager](#9.3). For the underlying data format, see [ScenarioDescription Format](#10.1).

---

## System Overview

Replay policies read pre-recorded trajectory data and apply it to simulation objects by directly manipulating their state. This approach ensures that traffic participants follow the exact trajectories captured in real-world datasets, enabling accurate sim-to-real research and safety-critical scenario replay.

### Policy Class Hierarchy

```mermaid
classDiagram
    BasePolicy <|-- ReplayTrafficParticipantPolicy
    ReplayTrafficParticipantPolicy <|-- ReplayEgoCarPolicy
    
    class BasePolicy {
        +control_object
        +random_seed
        +episode_step
        +act()
    }
    
    class ReplayTrafficParticipantPolicy {
        +traj_info: list
        +start_index: int
        +_velocity_local_frame: bool
        +get_trajectory_info(track)
        +act()
        +is_current_step_valid()
    }
    
    class ReplayEgoCarPolicy {
        +get_trajectory_info(trajectory)
    }
```

**Sources:** [metadrive/policy/replay_policy.py:1-89]()

### Data Flow Architecture

```mermaid
graph TB
    ScenarioData["ScenarioDescription<br/>tracks dict"]
    DataManager["ScenarioDataManager<br/>current_scenario"]
    ParseState["parse_object_state()<br/>Extract timestep state"]
    TrafficManager["ScenarioTrafficManager<br/>spawn_vehicle/pedestrian/cyclist"]
    ReplayPolicy["ReplayTrafficParticipantPolicy<br/>or ReplayEgoCarPolicy"]
    Vehicle["BaseVehicle / BaseObject<br/>set_position/velocity/heading"]
    PhysicsWorld["PhysicsWorld<br/>Bullet Physics"]
    
    ScenarioData --> DataManager
    DataManager --> ParseState
    DataManager --> TrafficManager
    ParseState --> ReplayPolicy
    TrafficManager --> ReplayPolicy
    ReplayPolicy --> Vehicle
    Vehicle --> PhysicsWorld
    
    note1["Trajectory pre-parsed<br/>into traj_info list"]
    note2["set_static(True) option<br/>bypasses physics updates"]
    
    ParseState -.-> note1
    ReplayPolicy -.-> note2
```

**Sources:** [metadrive/policy/replay_policy.py:17-89](), [metadrive/manager/scenario_traffic_manager.py:95-148](), [metadrive/scenario/parse_object_state.py:28-86]()

---

## ReplayTrafficParticipantPolicy

`ReplayTrafficParticipantPolicy` is the base replay policy class for all traffic participants (vehicles, pedestrians, cyclists). It pre-parses trajectory data into a list of state dictionaries and applies the appropriate state at each timestep.

### Initialization and Trajectory Parsing

The policy is initialized with a track dictionary containing the object's trajectory data:

```mermaid
graph LR
    Init["__init__(control_object, track)"]
    GetTraj["get_trajectory_info(track)"]
    Loop["for i in range(scenario_length)"]
    Parse["parse_object_state(track, i)"]
    TrajInfo["traj_info: list[dict or None]"]
    
    Init --> GetTraj
    GetTraj --> Loop
    Loop --> Parse
    Parse --> TrajInfo
    
    note1["Parse all future timesteps<br/>on initialization"]
    note2["None for invalid/past steps"]
    
    GetTraj -.-> note1
    TrajInfo -.-> note2
```

**Key initialization behavior:**

| Attribute | Type | Description |
|-----------|------|-------------|
| `traj_info` | `list[dict or None]` | Pre-parsed trajectory states for all timesteps |
| `start_index` | `int` | Starting index in trajectory (always 0) |
| `_velocity_local_frame` | `bool` | Whether velocities are in local coordinates (False) |
| `episode_step` | `int` | Current simulation timestep (inherited from `BasePolicy`) |

The `get_trajectory_info()` method pre-parses the entire trajectory on initialization [metadrive/policy/replay_policy.py:27-39]():

```python
def get_trajectory_info(self, track):
    ret = []
    for i in range(self.engine.data_manager.current_scenario_length):
        if i < self.episode_step:
            ret.append(None)  # Optimization: skip past timesteps
        else:
            state = parse_object_state(track, i)
            if not state["valid"]:
                ret.append(None)
            else:
                ret.append(state)
    return ret
```

**Sources:** [metadrive/policy/replay_policy.py:17-39]()

### Act Method and State Application

The `act()` method applies the recorded state for the current timestep [metadrive/policy/replay_policy.py:41-74]():

```mermaid
sequenceDiagram
    participant TM as ScenarioTrafficManager
    participant RP as ReplayPolicy
    participant V as BaseVehicle
    participant PW as PhysicsWorld
    
    TM->>RP: act()
    RP->>RP: Get traj_info[episode_step]
    
    alt state is valid
        RP->>V: set_position(position)
        RP->>V: set_velocity(velocity)
        RP->>V: set_heading_theta(heading)
        RP->>V: set_angular_velocity(ang_vel)
        
        opt if throttle_brake in state
            RP->>V: set_throttle_brake(value)
        end
        
        opt if steering in state
            RP->>V: set_steering(value)
        end
        
        opt if set_static config enabled
            RP->>V: set_static(True)
            Note over V,PW: Physics engine won't<br/>update position
        end
        
        RP-->>TM: return None
    else state is invalid
        RP-->>TM: return None
        Note over TM: Manager will clean<br/>object this frame
    end
```

**Key behaviors:**

1. **Validity Checking**: Returns `None` if `traj_info[episode_step]` is `None` or invalid, signaling the manager to remove the object [metadrive/policy/replay_policy.py:43-44, 53-54]()

2. **Direct State Setting**: Bypasses action-based control by directly calling setter methods on the vehicle:
   - `set_position()` - 2D or 3D position
   - `set_velocity()` - Linear velocity vector
   - `set_heading_theta()` - Heading angle in radians
   - `set_angular_velocity()` - Rotational velocity

3. **Optional Control Inputs**: If present in state data, also sets:
   - `set_throttle_brake()` - Throttle/brake pedal values
   - `set_steering()` - Steering wheel angle

4. **Static Mode**: When `set_static` config is `True`, objects become kinematic (physics engine doesn't update their position), preventing "falling from the sky" but making motion appear chunky [metadrive/policy/replay_policy.py:71-72]()

**Sources:** [metadrive/policy/replay_policy.py:41-74]()

### Validity Property

The `is_current_step_valid` property enables efficient checking without indexing [metadrive/policy/replay_policy.py:23-25]():

```python
@property
def is_current_step_valid(self):
    return self.traj_info[self.episode_step] is not None
```

This is used by `ScenarioTrafficManager` to determine when to clean up objects [metadrive/manager/scenario_traffic_manager.py:131-134]().

**Sources:** [metadrive/policy/replay_policy.py:23-25](), [metadrive/manager/scenario_traffic_manager.py:128-134]()

---

## ReplayEgoCarPolicy

`ReplayEgoCarPolicy` extends `ReplayTrafficParticipantPolicy` specifically for the self-driving car (SDC/ego vehicle). The key difference is how it retrieves trajectory data.

### Trajectory Retrieval Difference

```mermaid
graph TB
    subgraph "ReplayTrafficParticipantPolicy"
        Track1["track parameter<br/>passed to __init__"]
        Parse1["parse_object_state(track, i)"]
    end
    
    subgraph "ReplayEgoCarPolicy"
        DataMgr["engine.data_manager<br/>.current_scenario"]
        Tracks["tracks dict"]
        SDC["metadata['sdc_id']"]
        Track2["tracks[sdc_id]"]
        Parse2["parse_object_state(tracks[sdc_id], i)"]
    end
    
    Track1 --> Parse1
    
    DataMgr --> Tracks
    DataMgr --> SDC
    Tracks --> Track2
    SDC --> Track2
    Track2 --> Parse2
```

**Implementation:** [metadrive/policy/replay_policy.py:77-88]()

```python
class ReplayEgoCarPolicy(ReplayTrafficParticipantPolicy):
    def get_trajectory_info(self, trajectory):
        # Directly get trajectory from data manager
        trajectory_data = self.engine.data_manager.current_scenario["tracks"]
        sdc_track_index = str(self.engine.data_manager.current_scenario["metadata"]["sdc_id"])
        ret = []
        for i in range(len(trajectory_data[sdc_track_index]["state"]["position"])):
            ret.append(parse_object_state(
                trajectory_data[sdc_track_index],
                i,
            ))
        return ret
```

**Key differences from parent class:**

| Aspect | ReplayTrafficParticipantPolicy | ReplayEgoCarPolicy |
|--------|--------------------------------|-------------------|
| Trajectory source | `track` parameter passed to `__init__` | Queries `data_manager.current_scenario` |
| Track identification | N/A (track provided directly) | Uses `metadata["sdc_id"]` to identify SDC |
| Validation optimization | Skips parsing for `i < episode_step` | Parses all timesteps from start |
| Use case | Traffic vehicles, pedestrians, cyclists | Self-driving car (ego vehicle) |

**Sources:** [metadrive/policy/replay_policy.py:77-88]()

---

## Trajectory State Parsing

The `parse_object_state()` function in `metadrive/scenario/parse_object_state.py` extracts state information for a single timestep from a track dictionary.

### Parse Object State Function

```mermaid
graph TB
    Track["track dict<br/>state: {position, velocity, ...}"]
    TimeIdx["time_idx: int"]
    ParseFunc["parse_object_state()"]
    
    Position["position: [x, y] or [x, y, z]"]
    Velocity["velocity: [vx, vy, vz]"]
    Heading["heading_theta: float"]
    AngVel["angular_velocity: float<br/>(computed from consecutive headings)"]
    Valid["valid: bool"]
    Dims["length, width, height: float"]
    VehClass["vehicle_class: class or None"]
    
    Track --> ParseFunc
    TimeIdx --> ParseFunc
    
    ParseFunc --> Position
    ParseFunc --> Velocity
    ParseFunc --> Heading
    ParseFunc --> AngVel
    ParseFunc --> Valid
    ParseFunc --> Dims
    ParseFunc --> VehClass
    
    RetDict["Return: dict with all fields"]
    
    Position --> RetDict
    Velocity --> RetDict
    Heading --> RetDict
    AngVel --> RetDict
    Valid --> RetDict
    Dims --> RetDict
    VehClass --> RetDict
```

**Function signature and key parameters:** [metadrive/scenario/parse_object_state.py:28-86]()

```python
def parse_object_state(
    object_dict, 
    time_idx, 
    check_last_state=False, 
    sim_time_interval=0.1, 
    include_z_position=False
)
```

**Parameter details:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `object_dict` | `dict` | Required | Track dictionary containing `state` and `metadata` |
| `time_idx` | `int` | Required | Timestep index (supports negative indexing) |
| `check_last_state` | `bool` | `False` | Check for large position jumps (>100m) indicating invalid data |
| `sim_time_interval` | `float` | `0.1` | Time interval for computing angular velocity |
| `include_z_position` | `bool` | `False` | Whether to include Z coordinate in position |

**Returned state dictionary fields:**

| Field | Type | Description |
|-------|------|-------------|
| `position` | `ndarray` | 2D `[x, y]` or 3D `[x, y, z]` position |
| `velocity` | `ndarray` | 3D velocity vector `[vx, vy, vz]` |
| `heading_theta` / `heading` | `float` | Heading angle in radians |
| `angular_velocity` | `float` | Computed from consecutive heading angles |
| `valid` | `bool` | Whether the state is valid |
| `length` | `float` | Object length (if available in state) |
| `width` | `float` | Object width (if available in state) |
| `height` | `float` | Object height (if available in state) |
| `vehicle_class` | `class or None` | Vehicle class type from spawn_info metadata |

**Angular velocity computation:** [metadrive/scenario/parse_object_state.py:67-75]()

Angular velocity is computed from consecutive heading angles using `compute_angular_velocity()` only when both current and next states are valid:

```python
if time_idx < len(states["position"]) - 1 and states["valid"][time_idx] and states["valid"][time_idx + 1]:
    angular_velocity = compute_angular_velocity(
        initial_heading=states["heading"][time_idx],
        final_heading=states["heading"][time_idx + 1],
        dt=sim_time_interval
    )
    ret["angular_velocity"] = angular_velocity
else:
    ret["angular_velocity"] = 0
```

**Sources:** [metadrive/scenario/parse_object_state.py:28-86]()

### Helper Functions

**`get_max_valid_indicis(track, current_index)`** [metadrive/scenario/parse_object_state.py:9-20]()

Finds the range of valid timesteps starting from `current_index`:

```mermaid
graph LR
    Track["track<br/>state['valid'] array"]
    CurrIdx["current_index"]
    Func["get_max_valid_indicis()"]
    StartEnd["(start_index, end_index)"]
    
    Track --> Func
    CurrIdx --> Func
    Func --> StartEnd
    
    Note["Returns (current_index, end)<br/>where end is first invalid<br/>or len(valid)"]
```

Used by `ScenarioTrafficManager` to determine trajectory segments for `TrajectoryIDMPolicy` [metadrive/manager/scenario_traffic_manager.py:243-255]().

**`get_idm_route(traj_points, width=2)`** [metadrive/scenario/parse_object_state.py:23-25]()

Converts a trajectory point array into a `PointLane` object for trajectory-following policies:

```python
def get_idm_route(traj_points, width=2):
    traj = PointLane(traj_points, width)
    return traj
```

**Sources:** [metadrive/scenario/parse_object_state.py:9-25]()

---

## Integration with ScenarioTrafficManager

`ScenarioTrafficManager` orchestrates replay policies for all traffic participants in scenario-based environments.

### Spawning and Policy Assignment

```mermaid
sequenceDiagram
    participant STM as ScenarioTrafficManager
    participant DM as DataManager
    participant PS as parse_object_state
    participant V as Vehicle/Object
    participant RP as ReplayPolicy
    
    Note over STM: after_reset() or after_step()
    
    STM->>DM: Get current_scenario["tracks"]
    
    loop For each track (skip SDC)
        STM->>PS: parse_object_state(track, episode_step)
        PS-->>STM: state dict
        
        alt state is valid
            STM->>STM: spawn_vehicle/pedestrian/cyclist()
            STM->>V: Create object with parsed dimensions
            STM->>STM: Map scenario_id <-> obj_id
            
            alt Need reactive traffic & conditions met
                STM->>STM: add_policy(TrajectoryIDMPolicy)
            else Use replay
                STM->>STM: add_policy(ReplayTrafficParticipantPolicy)
                STM->>RP: act() immediately
            end
        end
    end
```

**Spawning methods by object type:** [metadrive/manager/scenario_traffic_manager.py:95-108]()

| Method | Object Type | Policy Type |
|--------|-------------|-------------|
| `spawn_vehicle()` | Vehicle (`MetaDriveType.VEHICLE`) | `ReplayTrafficParticipantPolicy` or `TrajectoryIDMPolicy` |
| `spawn_pedestrian()` | Pedestrian (`MetaDriveType.PEDESTRIAN`) | `ReplayTrafficParticipantPolicy` |
| `spawn_cyclist()` | Cyclist (`MetaDriveType.CYCLIST`) | `ReplayTrafficParticipantPolicy` |
| `spawn_static_object()` | Cone/Barrier (`MetaDriveType.TRAFFIC_CONE/BARRIER`) | None (static) |

**Sources:** [metadrive/manager/scenario_traffic_manager.py:95-342]()

### Policy Selection Logic for Vehicles

Vehicles can use either replay or reactive (IDM) policies based on configuration and constraints [metadrive/manager/scenario_traffic_manager.py:243-262]():

```mermaid
graph TB
    Start["Vehicle spawned"]
    Config{"reactive_traffic<br/>config enabled?"}
    Static{"Vehicle is<br/>static?"}
    Behind{"Vehicle behind<br/>ego car?"}
    LengthOK{"Trajectory length<br/>> 5m?"}
    
    UseReplay["Use ReplayTrafficParticipantPolicy"]
    UseIDM["Use TrajectoryIDMPolicy"]
    
    Start --> Config
    Config -->|No| UseReplay
    Config -->|Yes| Static
    Static -->|Yes| UseReplay
    Static -->|No| Behind
    Behind -->|No| UseReplay
    Behind -->|Yes| LengthOK
    LengthOK -->|No| UseReplay
    LengthOK -->|Yes| UseIDM
```

**Constraints for reactive traffic (IDM):** [metadrive/manager/scenario_traffic_manager.py:243-262]()

```python
moving = track["state"]["position"][start_index][..., :2] - track["state"]["position"][end_index - 1][..., :2]
length_ok = norm(moving[0], moving[1]) > self.IDM_CREATE_MIN_LENGTH  # 5m
heading_ok = abs(wrap_to_pi(self.ego_vehicle.heading_theta - state["heading"])) < np.pi / 2
idm_ok = heading_dist < self.IDM_CREATE_FORWARD_CONSTRAINT and abs(side_dist) < self.IDM_CREATE_SIDE_CONSTRAINT and heading_ok

if not need_reactive_traffic or v_id in self._static_car_id or not idm_ok or not length_ok:
    policy = self.add_policy(v.name, ReplayTrafficParticipantPolicy, v, track)
    policy.act()
else:
    idm_route = get_idm_route(track["state"]["position"][start_index:end_index][..., :2])
    self.add_policy(v.name, TrajectoryIDMPolicy, v, self.generate_seed(), idm_route, ...)
```

**Sources:** [metadrive/manager/scenario_traffic_manager.py:243-262]()

### Lifecycle Management

**During `before_step()`:** [metadrive/manager/scenario_traffic_manager.py:71-80]()

For IDM policies only (not replay), call `act()` with speed control flag based on batch index:

```python
def before_step(self, *args, **kwargs):
    self._obj_to_clean_this_frame = []
    for v in self.spawned_objects.values():
        if self.engine.has_policy(v.id, TrajectoryIDMPolicy):
            p = self.engine.get_policy(v.name)
            if p.arrive_destination:
                self._obj_to_clean_this_frame.append(self._obj_id_to_scenario_id[v.id])
            else:
                do_speed_control = self.episode_step % self.IDM_ACT_BATCH_SIZE == p.policy_index
                v.before_step(p.act(do_speed_control))
```

**During `after_step()`:** [metadrive/manager/scenario_traffic_manager.py:110-148]()

1. **Spawn new objects:** Check all tracks for objects that become valid at current timestep
2. **Update replay policies:** Call `act()` on existing replay policies if current step is valid
3. **Clean invalid objects:** Remove objects whose replay policy returns invalid state
4. **Handle replay completion:** When `episode_step >= scenario_length`, mark replay as done and clean all replay objects

```mermaid
graph TB
    Start["after_step()"]
    CheckLength{"episode_step <<br/>scenario_length?"}
    
    IterTracks["Iterate all tracks"]
    NewObject{"scenario_id<br/>not spawned yet?"}
    SpawnNew["spawn_vehicle/pedestrian/cyclist"]
    
    HasReplay{"Has ReplayPolicy?"}
    StepValid{"policy.is_current_step_valid?"}
    CallAct["policy.act()"]
    MarkClean["Mark for cleanup"]
    
    ReplayDone["replay_done = True"]
    CleanAll["Mark all replay objects<br/>for cleanup"]
    
    DoCleanup["Clear marked objects<br/>from simulation"]
    
    Start --> CheckLength
    
    CheckLength -->|Yes| IterTracks
    IterTracks --> NewObject
    NewObject -->|Yes| SpawnNew
    NewObject -->|No| HasReplay
    SpawnNew --> HasReplay
    
    HasReplay -->|Yes| StepValid
    StepValid -->|Yes| CallAct
    StepValid -->|No| MarkClean
    HasReplay -->|No| IterTracks
    CallAct --> IterTracks
    MarkClean --> IterTracks
    
    CheckLength -->|No| ReplayDone
    ReplayDone --> CleanAll
    
    IterTracks --> DoCleanup
    CleanAll --> DoCleanup
```

**Sources:** [metadrive/manager/scenario_traffic_manager.py:71-80, 110-148]()

### Object ID Mapping

The manager maintains bidirectional mappings between scenario IDs (from dataset) and runtime object IDs [metadrive/manager/scenario_traffic_manager.py:44-45, 358-370]():

| Attribute | Type | Description |
|-----------|------|-------------|
| `_scenario_id_to_obj_id` | `dict[str, str]` | Maps dataset track IDs to MetaDrive object IDs |
| `_obj_id_to_scenario_id` | `dict[str, str]` | Maps MetaDrive object IDs to dataset track IDs |

These mappings include the ego vehicle via properties [metadrive/manager/scenario_traffic_manager.py:358-370]():

```python
@property
def scenario_id_to_obj_id(self):
    ret = copy.copy(self._scenario_id_to_obj_id)
    ret[self.sdc_scenario_id] = self.sdc_object_id  # Add ego vehicle
    return ret
```

**Sources:** [metadrive/manager/scenario_traffic_manager.py:44-45, 358-370]()

---

## Configuration Options

### Global Configuration

Replay policy behavior is controlled by environment configuration:

| Config Key | Type | Default | Description |
|------------|------|---------|-------------|
| `agent_policy` | `class` | N/A | If set to `ReplayEgoCarPolicy`, ego vehicle uses replay |
| `set_static` | `bool` | `False` | Make replay objects kinematic (no physics updates) |
| `reactive_traffic` | `bool` | `True` | Enable IDM policies for eligible vehicles |
| `no_static_vehicles` | `bool` | `False` | Don't spawn vehicles classified as static |
| `filter_overlapping_car` | `bool` | `True` | Don't spawn vehicles overlapping with ego |
| `force_reuse_object_name` | `bool` | `False` | Use scenario IDs as object names |

**Static threshold:** Vehicles are classified as static if their position standard deviation is less than 3 meters [metadrive/manager/scenario_traffic_manager.py:27, 182-186]():

```python
STATIC_THRESHOLD = 3  # m
valid_points = track["state"]["position"][np.where(track["state"]["valid"])]
moving = np.max(np.std(valid_points, axis=0)[:2]) > self.STATIC_THRESHOLD
```

**Sources:** [metadrive/manager/scenario_traffic_manager.py:27, 64-66, 182-189](), [metadrive/policy/replay_policy.py:71-72]()

### Static Mode Tradeoff

The `set_static` configuration presents a tradeoff [metadrive/policy/replay_policy.py:67-72]():

**When `set_static=False` (default):**
- ✓ Smooth visual motion (physics engine interpolates)
- ✗ Objects may "fall from the sky" due to physics simulation

**When `set_static=True`:**
- ✓ Objects stick to ground (no falling)
- ✗ Chunky visualization (teleports between frames)

```python
if self.engine.global_config.get("set_static", False):
    self.control_object.set_static(True)
```

**Sources:** [metadrive/policy/replay_policy.py:67-72]()

---

## Usage Examples

### Basic Replay in ScenarioEnv

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.policy.replay_policy import ReplayEgoCarPolicy

env = ScenarioEnv({
    "agent_policy": ReplayEgoCarPolicy,  # Use replay for ego vehicle
    "reactive_traffic": False,  # Use replay for all traffic
    "use_render": True,
    "data_directory": "/path/to/waymo/dataset"
})

obs, info = env.reset()
for _ in range(100):
    obs, reward, terminated, truncated, info = env.step([0, 0])  # Action ignored
    if info["replay_done"]:
        break
```

### Hybrid Replay and Reactive Traffic

```python
env = ScenarioEnv({
    "agent_policy": ReplayEgoCarPolicy,  # Ego uses replay
    "reactive_traffic": True,  # Traffic behind ego uses IDM
    "no_static_vehicles": True,  # Filter out parked cars
    "filter_overlapping_car": True,  # Don't spawn overlapping vehicles
})
```

**Sources:** [metadrive/manager/scenario_traffic_manager.py:64-66, 251-262]()

---

# Page: Traffic Manager

# Traffic Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/envs/metadrive_env.py](metadrive/envs/metadrive_env.py)
- [metadrive/manager/scenario_traffic_manager.py](metadrive/manager/scenario_traffic_manager.py)
- [metadrive/manager/traffic_manager.py](metadrive/manager/traffic_manager.py)
- [metadrive/obs/top_down_obs.py](metadrive/obs/top_down_obs.py)
- [metadrive/obs/top_down_obs_multi_channel.py](metadrive/obs/top_down_obs_multi_channel.py)
- [metadrive/policy/idm_policy.py](metadrive/policy/idm_policy.py)
- [metadrive/policy/replay_policy.py](metadrive/policy/replay_policy.py)
- [metadrive/scenario/parse_object_state.py](metadrive/scenario/parse_object_state.py)
- [metadrive/tests/vis_env/vis_waymo_env.py](metadrive/tests/vis_env/vis_waymo_env.py)
- [metadrive/utils/draw_top_down_map.py](metadrive/utils/draw_top_down_map.py)
- [metadrive/utils/interpolating_line.py](metadrive/utils/interpolating_line.py)

</details>



## Purpose and Scope

The Traffic Manager is responsible for managing all non-agent vehicles (traffic) in the MetaDrive simulation. It handles the spawning, lifecycle management, and removal of traffic vehicles, as well as assigning appropriate control policies to each vehicle. The Traffic Manager coordinates with the Policy System (see [Policy System](#9)) to determine vehicle behaviors and integrates with the Manager System (see [Manager System](#3.4)) as a specialized manager that operates within the simulation loop.

Two distinct implementations exist to support different environment types:
- **PGTrafficManager**: For procedural generation environments like MetaDriveEnv (see [MetaDriveEnv](#4.1))
- **ScenarioTrafficManager**: For scenario-based environments like ScenarioEnv (see [ScenarioEnv](#4.2))

## Architecture Overview

```mermaid
graph TB
    subgraph "Environment Layer"
        MetaDriveEnv["MetaDriveEnv"]
        ScenarioEnv["ScenarioEnv"]
    end
    
    subgraph "Manager Layer"
        BaseManager["BaseManager"]
        PGTrafficManager["PGTrafficManager"]
        ScenarioTrafficManager["ScenarioTrafficManager"]
    end
    
    subgraph "Traffic Vehicles"
        TrafficVehicles["_traffic_vehicles list"]
        BlockTriggered["block_triggered_vehicles"]
    end
    
    subgraph "Policy Assignment"
        IDMPolicy["IDMPolicy"]
        TrajectoryIDMPolicy["TrajectoryIDMPolicy"]
        ReplayPolicy["ReplayTrafficParticipantPolicy"]
    end
    
    subgraph "Configuration"
        TrafficMode["TrafficMode enum<br/>Basic/Respawn/Trigger/Hybrid"]
        TrafficDensity["traffic_density"]
        TrafficVehicleConfig["traffic_vehicle_config"]
    end
    
    MetaDriveEnv -->|"registers"| PGTrafficManager
    ScenarioEnv -->|"registers"| ScenarioTrafficManager
    
    BaseManager -->|"inherits"| PGTrafficManager
    BaseManager -->|"inherits"| ScenarioTrafficManager
    
    PGTrafficManager -->|"manages"| TrafficVehicles
    PGTrafficManager -->|"manages"| BlockTriggered
    PGTrafficManager -->|"assigns"| IDMPolicy
    
    ScenarioTrafficManager -->|"assigns"| ReplayPolicy
    ScenarioTrafficManager -->|"assigns"| TrajectoryIDMPolicy
    
    TrafficMode -->|"configures"| PGTrafficManager
    TrafficDensity -->|"configures"| PGTrafficManager
    TrafficVehicleConfig -->|"configures"| PGTrafficManager
```

**Traffic Manager Architecture**: The system provides two manager implementations that inherit from BaseManager and integrate with their respective environment types. PGTrafficManager uses traffic modes and density parameters to generate vehicles procedurally, while ScenarioTrafficManager replays vehicles from recorded data.

Sources: [metadrive/manager/traffic_manager.py:34-368](), [metadrive/manager/scenario_traffic_manager.py:26-402](), [metadrive/envs/metadrive_env.py:292-301]()

## PGTrafficManager

### Traffic Modes

The `PGTrafficManager` supports four distinct traffic modes, defined in the `TrafficMode` class:

| Mode | Constant | Description | Use Case |
|------|----------|-------------|----------|
| **Basic** | `TrafficMode.Basic` | Vehicles spawned once at reset | Static traffic scenarios |
| **Respawn** | `TrafficMode.Respawn` | Vehicles respawn when reaching destination | Continuous traffic flow |
| **Trigger** | `TrafficMode.Trigger` | Vehicles triggered as agent approaches blocks | Memory-efficient for long routes |
| **Hybrid** | `TrafficMode.Hybrid` | Mixed triggered and persistent vehicles | Balanced realism and efficiency |

Sources: [metadrive/manager/traffic_manager.py:20-32]()

### Spawning Mechanism

```mermaid
graph TB
    reset["reset()"]
    getAvailableLanes["_get_available_respawn_lanes()"]
    checkMode{Check traffic_mode}
    
    createBasic["_create_basic_vehicles()"]
    createTrigger["_create_trigger_vehicles()"]
    
    proposeLanes["Iterate respawn_lanes"]
    proposeVehicles["_propose_vehicle_configs()"]
    vehicleGap["VEHICLE_GAP = 10m spacing"]
    
    spawnVehicle["spawn_object(vehicle_type)"]
    assignPolicy["add_policy(IDMPolicy)"]
    addToList["Append to _traffic_vehicles"]
    
    blockIteration["Iterate map.blocks"]
    getIntermediateLanes["block.get_intermediate_spawn_lanes()"]
    createBlockVehicles["BlockVehicles namedtuple"]
    addToTriggered["Append to block_triggered_vehicles"]
    
    reset --> getAvailableLanes
    getAvailableLanes --> checkMode
    
    checkMode -->|"Basic/Respawn"| createBasic
    checkMode -->|"Trigger/Hybrid"| createTrigger
    
    createBasic --> proposeLanes
    proposeLanes --> proposeVehicles
    proposeVehicles --> vehicleGap
    vehicleGap --> spawnVehicle
    spawnVehicle --> assignPolicy
    assignPolicy --> addToList
    
    createTrigger --> blockIteration
    blockIteration --> getIntermediateLanes
    getIntermediateLanes --> proposeVehicles
    proposeVehicles --> spawnVehicle
    spawnVehicle --> assignPolicy
    assignPolicy --> createBlockVehicles
    createBlockVehicles --> addToTriggered
```

**Vehicle Spawning Flow**: The reset process determines spawning strategy based on traffic mode. Basic/Respawn modes place all vehicles immediately on respawn lanes, while Trigger/Hybrid modes organize vehicles by blocks for lazy spawning.

Sources: [metadrive/manager/traffic_manager.py:54-77](), [metadrive/manager/traffic_manager.py:215-233](), [metadrive/manager/traffic_manager.py:234-282]()

### Key Components

**BlockVehicles Structure**:
```python
BlockVehicles = namedtuple("block_vehicles", "trigger_road vehicles")
```

The `BlockVehicles` namedtuple associates a trigger road with a list of vehicle IDs. When the agent's vehicle enters the trigger road, all associated vehicles are spawned into the simulation.

Sources: [metadrive/manager/traffic_manager.py:17]()

**Vehicle Configuration**:

Vehicles are spawned with configuration derived from:
1. Global `traffic_vehicle_config` from engine config
2. Random spawn position (`spawn_lane_index`, `spawn_longitude`)
3. Random vehicle type from `random_vehicle_type()`

The default traffic vehicle configuration disables navigation markers and sensors:

```python
traffic_vehicle_config = dict(
    show_navi_mark=False,
    show_dest_mark=False,
    enable_reverse=False,
    show_lidar=False,
    show_lane_line_detector=False,
    show_side_detector=False,
)
```

Sources: [metadrive/manager/traffic_manager.py:226-232](), [metadrive/envs/metadrive_env.py:42-49]()

### Lifecycle Methods

```mermaid
sequenceDiagram
    participant Engine
    participant PGTrafficManager
    participant TrafficVehicles
    participant IDMPolicy
    
    Note over Engine,IDMPolicy: Reset Phase
    Engine->>PGTrafficManager: reset()
    PGTrafficManager->>PGTrafficManager: _get_available_respawn_lanes()
    PGTrafficManager->>PGTrafficManager: _create_basic_vehicles() or<br/>_create_trigger_vehicles()
    PGTrafficManager->>TrafficVehicles: spawn_object(vehicle_type)
    PGTrafficManager->>IDMPolicy: add_policy(vehicle_id, IDMPolicy)
    
    Note over Engine,IDMPolicy: Simulation Loop
    Engine->>PGTrafficManager: before_step()
    
    alt Trigger/Hybrid Mode
        PGTrafficManager->>PGTrafficManager: Check ego_road == trigger_road
        PGTrafficManager->>TrafficVehicles: Pop and activate block vehicles
    end
    
    PGTrafficManager->>IDMPolicy: policy.act()
    PGTrafficManager->>TrafficVehicles: vehicle.before_step(action)
    
    Engine->>Engine: Physics simulation step
    
    Engine->>PGTrafficManager: after_step()
    PGTrafficManager->>TrafficVehicles: vehicle.after_step()
    
    alt Vehicle off lane
        PGTrafficManager->>TrafficVehicles: clear_objects([vehicle_id])
        
        alt Respawn/Hybrid Mode
            PGTrafficManager->>TrafficVehicles: spawn_object(new_vehicle)
            PGTrafficManager->>IDMPolicy: add_policy(new_vehicle_id)
        end
    end
```

**PGTrafficManager Lifecycle**: The manager follows the standard BaseManager lifecycle pattern with specialized behavior for traffic management. Vehicles are activated in before_step, and respawning occurs in after_step when vehicles go off-lane.

Sources: [metadrive/manager/traffic_manager.py:79-98](), [metadrive/manager/traffic_manager.py:100-126]()

### Respawn Logic

When a vehicle goes off-lane in Respawn or Hybrid mode, the manager:

1. Removes the vehicle from `_traffic_vehicles` and clears its object
2. Selects a random lane from `respawn_lanes`
3. Chooses a random longitudinal position (0 to lane.length/2)
4. Spawns a new vehicle of the same type
5. Assigns a new `IDMPolicy` with a fresh random seed
6. Adds the new vehicle to `_traffic_vehicles`

Sources: [metadrive/manager/traffic_manager.py:116-124]()

## ScenarioTrafficManager

The `ScenarioTrafficManager` handles traffic in scenario-based environments where vehicle trajectories are loaded from real-world datasets like Waymo or nuScenes.

### Key Differences from PGTrafficManager

| Aspect | PGTrafficManager | ScenarioTrafficManager |
|--------|------------------|------------------------|
| **Data Source** | Procedural generation | Recorded scenario data |
| **Policy** | IDMPolicy (reactive) | ReplayTrafficParticipantPolicy (deterministic) |
| **Spawning** | Density-based sampling | Time-indexed from tracks |
| **Lifecycle** | Respawn on exit | Appear/disappear per frame validity |

### Vehicle Spawning Strategy

```mermaid
graph TB
    afterReset["after_reset()"]
    afterStep["after_step()"]
    
    getTracks["current_traffic_data tracks"]
    checkFrame{Episode step <<br/>scenario length?}
    
    iterateTracks["Iterate tracks"]
    checkType{Track type}
    checkExists{Scenario ID<br/>already spawned?}
    
    spawnVehicle["spawn_vehicle()"]
    spawnPedestrian["spawn_pedestrian()"]
    spawnCyclist["spawn_cyclist()"]
    spawnStatic["spawn_static_object()"]
    
    parseState["parse_object_state(track, episode_step)"]
    checkValid{State valid?}
    
    selectClass["get_vehicle_type(length)"]
    checkCollision{Filter overlapping<br/>with ego?}
    createVehicle["spawn_object(vehicle_class)"]
    
    assignIDM["add_policy(TrajectoryIDMPolicy)"]
    assignReplay["add_policy(ReplayTrafficParticipantPolicy)"]
    decidePolicy{Reactive traffic<br/>and conditions met?}
    
    updateMap["Update _scenario_id_to_obj_id"]
    
    afterReset --> getTracks
    afterStep --> checkFrame
    checkFrame -->|"Yes"| iterateTracks
    
    getTracks --> iterateTracks
    iterateTracks --> checkType
    
    checkType -->|"VEHICLE"| checkExists
    checkType -->|"PEDESTRIAN"| spawnPedestrian
    checkType -->|"CYCLIST"| spawnCyclist
    checkType -->|"CONE/BARRIER"| spawnStatic
    
    checkExists -->|"No"| spawnVehicle
    checkExists -->|"Yes"| afterStep
    
    spawnVehicle --> parseState
    parseState --> checkValid
    checkValid -->|"No"| afterStep
    checkValid -->|"Yes"| selectClass
    
    selectClass --> checkCollision
    checkCollision -->|"Pass"| createVehicle
    checkCollision -->|"Fail"| afterStep
    
    createVehicle --> decidePolicy
    decidePolicy -->|"Yes"| assignIDM
    decidePolicy -->|"No"| assignReplay
    
    assignIDM --> updateMap
    assignReplay --> updateMap
    updateMap --> afterStep
```

**Scenario Traffic Spawning**: Vehicles spawn based on track validity at each timestep. The manager checks conditions like overlapping with ego vehicle and decides between replay or reactive policies.

Sources: [metadrive/manager/scenario_traffic_manager.py:87-109](), [metadrive/manager/scenario_traffic_manager.py:110-148](), [metadrive/manager/scenario_traffic_manager.py:175-262]()

### Policy Assignment Logic

The `ScenarioTrafficManager` uses sophisticated logic to decide between replay and reactive policies:

```mermaid
graph TB
    checkStatic{Is vehicle<br/>static?}
    checkIDMOk{IDM position<br/>constraints met?}
    checkLength{Trajectory<br/>length sufficient?}
    
    staticCar["_static_car_id set"]
    movingCar["_moving_car_id set"]
    
    replayPolicy["ReplayTrafficParticipantPolicy"]
    idmPolicy["TrajectoryIDMPolicy with route"]
    
    computeMoving["Check position variance<br/>STATIC_THRESHOLD = 3m"]
    
    checkHeading["heading_dist << FORWARD_CONSTRAINT<br/>abs(side_dist) << SIDE_CONSTRAINT<br/>heading within 90 degrees"]
    
    getRoute["get_idm_route(trajectory)"]
    
    checkStatic -->|"Yes"| replayPolicy
    checkStatic -->|"No"| checkIDMOk
    
    checkIDMOk -->|"No"| replayPolicy
    checkIDMOk -->|"Yes"| checkLength
    
    checkLength -->|"No"| replayPolicy
    checkLength -->|"Yes"| getRoute
    
    getRoute --> idmPolicy
    
    computeMoving --> staticCar
    computeMoving --> movingCar
```

**Policy Selection Criteria**:

1. **Static Vehicle Check**: Computed by analyzing position variance over valid frames. If `std(positions) < 3m`, vehicle is marked static.
2. **IDM Position Constraints**: 
   - `heading_dist < -1m` (behind ego)
   - `|side_dist| < 15m` (within lateral range)
   - Heading difference within 90 degrees
3. **Minimum Trajectory Length**: `> 5m` of movement required
4. **Reactive Traffic Config**: `reactive_traffic` must be enabled

If any condition fails, the vehicle uses `ReplayTrafficParticipantPolicy`. Otherwise, it uses `TrajectoryIDMPolicy` which follows an IDM route extracted from the recorded trajectory.

Sources: [metadrive/manager/scenario_traffic_manager.py:182-262](), [metadrive/manager/scenario_traffic_manager.py:27-33](), [metadrive/scenario/parse_object_state.py:23-25]()

### Filtering Mechanisms

**Static Vehicle Filtering**:
```python
STATIC_THRESHOLD = 3  # m
```
Vehicles with positional variance below this threshold are considered static and always use replay policy.

**Noise Object Filtering**:
```python
MIN_VALID_FRAME_LEN = 20  # frames
```
Traffic cones and barriers valid for fewer than 20 frames are filtered as noise and not spawned.

**Overlapping Vehicle Filtering**:
When `filter_overlapping_car=True`, vehicles are not spawned if they overlap with the ego vehicle within:
- `GENERATION_FORWARD_CONSTRAINT = 8m` (longitudinal)
- `GENERATION_SIDE_CONSTRAINT = 2m` (lateral)

This prevents spawning vehicles directly on top of the ego vehicle, which would cause immediate collisions.

Sources: [metadrive/manager/scenario_traffic_manager.py:27-40](), [metadrive/manager/scenario_traffic_manager.py:182-198](), [metadrive/manager/scenario_traffic_manager.py:320-327]()

### Lifecycle Management

**Mapping Structures**:

The manager maintains bidirectional mappings between scenario IDs (from dataset) and object IDs (in simulation):

```python
self._scenario_id_to_obj_id = {}  # str -> str
self._obj_id_to_scenario_id = {}  # str -> str
```

These mappings are essential for:
- Tracking which scenario vehicles are spawned
- Cleaning up vehicles when they become invalid
- Reporting vehicle states back to the environment

**Cleanup Process**:

Vehicles are removed when:
1. Their `ReplayTrafficParticipantPolicy` reports invalid state for current frame
2. Their `TrajectoryIDMPolicy` reaches the destination (`arrive_destination=True`)
3. The replay exceeds scenario length (all replay vehicles cleaned)

The cleanup list `_obj_to_clean_this_frame` is populated in `before_step()` and `after_step()`, then processed at the end of `after_step()`.

Sources: [metadrive/manager/scenario_traffic_manager.py:71-80](), [metadrive/manager/scenario_traffic_manager.py:110-148](), [metadrive/manager/scenario_traffic_manager.py:343-348]()

## Vehicle Type Selection

Both managers use vehicle type selection to match visual variety to vehicle sizes:

```python
def get_vehicle_type(length, need_default_vehicle=False, use_bounding_box=False):
    if use_bounding_box:
        return VaryingDynamicsBoundingBoxVehicle
    if need_default_vehicle:
        return DefaultVehicle
    if length <= 4:
        return SVehicle
    elif length <= 5.2:
        return MVehicle
    elif length <= 6.2:
        return LVehicle
    else:
        return XLVehicle
```

**PGTrafficManager** uses `random_vehicle_type()` which samples from predefined probabilities:
```python
vehicle_type = random_vehicle_type(np_random, [0.2, 0.3, 0.3, 0.2, 0.0])
```

**ScenarioTrafficManager** uses vehicle dimensions from the scenario data to select appropriate vehicle classes, or uses bounding boxes when `vehicle_model="varying_dynamics_bounding_box"`.

Sources: [metadrive/manager/scenario_traffic_manager.py:389-401](), [metadrive/manager/traffic_manager.py:303-306](), [metadrive/manager/scenario_traffic_manager.py:201-218]()

## Integration with Environment

### Registration

Traffic managers are registered during environment setup:

```python
def setup_engine(self):
    super(MetaDriveEnv, self).setup_engine()
    from metadrive.manager.traffic_manager import PGTrafficManager
    from metadrive.manager.pg_map_manager import PGMapManager
    from metadrive.manager.object_manager import TrafficObjectManager
    self.engine.register_manager("traffic_manager", PGTrafficManager())
    self.engine.register_manager("map_manager", PGMapManager())
    if abs(self.config["accident_prob"] - 0) > 1e-2:
        self.engine.register_manager("object_manager", TrafficObjectManager())
```

The traffic manager is registered with the key `"traffic_manager"` and becomes accessible via `engine.traffic_manager`.

Sources: [metadrive/envs/metadrive_env.py:292-301]()

### Configuration

**PGTrafficManager Configuration** (in `METADRIVE_DEFAULT_CONFIG`):

```python
# ===== Traffic =====
traffic_density=0.1,
need_inverse_traffic=False,
traffic_mode=TrafficMode.Trigger,  # "Respawn", "Trigger"
random_traffic=False,  # Traffic is randomized at default.
traffic_vehicle_config=dict(
    show_navi_mark=False,
    show_dest_mark=False,
    enable_reverse=False,
    show_lidar=False,
    show_lane_line_detector=False,
    show_side_detector=False,
),
```

**ScenarioTrafficManager Configuration**:

```python
reactive_traffic=True,  # Enable TrajectoryIDMPolicy
default_vehicle_in_traffic=False,  # Use varied vehicle types
filter_overlapping_car=True,  # Don't spawn on ego
no_static_vehicles=False,  # Allow static vehicles
```

Sources: [metadrive/envs/metadrive_env.py:36-49](), [metadrive/manager/scenario_traffic_manager.py:64-69]()

## Performance Considerations

### IDM Batch Processing

The `ScenarioTrafficManager` implements asynchronous IDM policy execution to reduce computational cost:

```python
IDM_ACT_BATCH_SIZE = 5

def before_step(self, *args, **kwargs):
    for v in self.spawned_objects.values():
        if self.engine.has_policy(v.id, TrajectoryIDMPolicy):
            p = self.engine.get_policy(v.name)
            do_speed_control = self.episode_step % self.IDM_ACT_BATCH_SIZE == p.policy_index
            v.before_step(p.act(do_speed_control))
```

Each `TrajectoryIDMPolicy` is assigned a `policy_index` (0-4), and only policies with matching `(episode_step % 5) == policy_index` perform acceleration calculations. Steering is updated every frame, but expensive IDM acceleration is staggered across 5 frames.

Sources: [metadrive/manager/scenario_traffic_manager.py:28](), [metadrive/manager/scenario_traffic_manager.py:71-80](), [metadrive/manager/scenario_traffic_manager.py:254-262]()

### Trigger Mode Memory Efficiency

The Trigger mode reduces memory and computation by keeping vehicles inactive until needed:

1. All block vehicles remain as object names (strings) in `BlockVehicles.vehicles`
2. Only when ego vehicle enters `BlockVehicles.trigger_road`, vehicles are retrieved via `get_objects()`
3. This avoids maintaining physics simulation for distant vehicles

Sources: [metadrive/manager/traffic_manager.py:86-93](), [metadrive/manager/traffic_manager.py:278-282]()

## State Management

Both managers implement state save/restore for deterministic replay:

**PGTrafficManager State**:
```python
def get_state(self):
    ret = super(PGTrafficManager, self).get_state()
    ret["_traffic_vehicles"] = [v.name for v in self._traffic_vehicles]
    flat = []
    for b_v in self.block_triggered_vehicles:
        flat.append((b_v.trigger_road.start_node, b_v.trigger_road.end_node, b_v.vehicles))
    ret["block_triggered_vehicles"] = flat
    return ret

def set_state(self, state: dict, old_name_to_current=None):
    super(PGTrafficManager, self).set_state(state, old_name_to_current)
    self._traffic_vehicles = list(
        self.get_objects([old_name_to_current[name] for name in state["_traffic_vehicles"]]).values()
    )
    self.block_triggered_vehicles = [
        BlockVehicles(trigger_road=Road(s, e), vehicles=[old_name_to_current[name] for name in v])
        for s, e, v in state["block_triggered_vehicles"]
    ]
```

**ScenarioTrafficManager State**:
```python
def get_state(self):
    ret = {}
    ret[SD.ORIGINAL_ID_TO_OBJ_ID] = self.scenario_id_to_obj_id
    ret[SD.OBJ_ID_TO_ORIGINAL_ID] = self.obj_id_to_scenario_id
    return ret
```

The state includes vehicle identity mappings to enable exact restoration of the traffic configuration.

Sources: [metadrive/manager/traffic_manager.py:347-364](), [metadrive/manager/scenario_traffic_manager.py:343-348]()

---

# Page: Scenario System

# Scenario System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/figs/scenarionet.png](documentation/source/figs/scenarionet.png)
- [documentation/source/scenario_description.ipynb](documentation/source/scenario_description.ipynb)
- [metadrive/examples/read_and_visualize_scenario_description.py](metadrive/examples/read_and_visualize_scenario_description.py)
- [metadrive/manager/base_manager.py](metadrive/manager/base_manager.py)
- [metadrive/manager/scenario_data_manager.py](metadrive/manager/scenario_data_manager.py)
- [metadrive/policy/base_policy.py](metadrive/policy/base_policy.py)
- [metadrive/scenario/scenario_description.py](metadrive/scenario/scenario_description.py)
- [metadrive/scenario/utils.py](metadrive/scenario/utils.py)
- [metadrive/tests/test_component/test_curriculum_reset.py](metadrive/tests/test_component/test_curriculum_reset.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py](metadrive/tests/test_export_record_scenario/test_export_scenario.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py](metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py)
- [metadrive/type.py](metadrive/type.py)

</details>



The Scenario System enables MetaDrive to load and replay real-world driving data from datasets such as Waymo Open Dataset and nuScenes. This system provides a unified data format for representing scenarios, tools for managing scenario datasets, and integration with MetaDrive's simulation engine to create interactive environments from recorded data.

Related pages:
- [ScenarioDescription Format](#10.1): Details of the unified scenario data structure
- [Scenario Data Manager](#10.2): Loading and managing scenario datasets
- [Curriculum Learning](#10.3): Organizing scenarios by difficulty for training
- [Scenario Export and Recording](#10.4): Exporting scenarios from MetaDrive

## System Architecture

The Scenario System consists of three main layers: data format, data management, and simulation integration.

**Scenario System Architecture**

```mermaid
graph TB
    subgraph "Data Sources"
        Waymo["Waymo Open Dataset"]
        nuScenes["nuScenes Dataset"]
        MetaDrive["MetaDrive Recorded Data"]
    end
    
    subgraph "Data Format Layer"
        SD["ScenarioDescription<br/>(Unified Format)"]
        SD --> TRACKS["tracks: Dict<br/>Vehicle/Pedestrian/Cyclist trajectories"]
        SD --> DYNAMIC["dynamic_map_states: Dict<br/>Traffic light states"]
        SD --> MAP["map_features: Dict<br/>Lanes, boundaries, crosswalks"]
        SD --> META["metadata: Dict<br/>Timestamps, coordinate system"]
    end
    
    subgraph "Data Management Layer"
        Summary["dataset_summary.pkl<br/>Scenario metadata"]
        Mapping["dataset_mapping.pkl<br/>File locations"]
        Files["sd_*.pkl files<br/>Individual scenarios"]
        
        SDM["ScenarioDataManager"]
        SDM --> LoadScenario["get_scenario()"]
        SDM --> SortScenarios["sort_scenarios()"]
        SDM --> CachingLogic["Lazy loading + caching"]
    end
    
    subgraph "Simulation Layer"
        ScenarioEnv["ScenarioEnv"]
        ScenarioMapMgr["ScenarioMapManager"]
        ScenarioTrafficMgr["ScenarioTrafficManager"]
        ScenarioLightMgr["ScenarioLightManager"]
        ReplayPolicy["ReplayEgoCarPolicy"]
    end
    
    Waymo --> SD
    nuScenes --> SD
    MetaDrive --> SD
    
    SD --> Summary
    SD --> Files
    
    Summary --> SDM
    Mapping --> SDM
    Files --> SDM
    
    SDM --> ScenarioEnv
    ScenarioEnv --> ScenarioMapMgr
    ScenarioEnv --> ScenarioTrafficMgr
    ScenarioEnv --> ScenarioLightMgr
    ScenarioEnv --> ReplayPolicy
```

Sources: [metadrive/scenario/scenario_description.py:1-113](), [metadrive/manager/scenario_data_manager.py:11-183](), [metadrive/envs/scenario_env.py:22-164]()

## ScenarioDescription Format

The `ScenarioDescription` class defines a unified data format for representing driving scenarios. It is a dictionary subclass with predefined keys and validation methods.

**Key Components**

| Component | Description | Example Keys |
|-----------|-------------|--------------|
| `tracks` | Dynamic object trajectories (vehicles, pedestrians, cyclists) | `position`, `heading`, `velocity`, `valid` |
| `dynamic_map_states` | Traffic light states over time | `object_state`, `stop_point`, `lane` |
| `map_features` | Static map elements (lanes, boundaries) | `polyline`, `polygon`, `type` |
| `metadata` | Scenario-level information | `ts` (timestamps), `sdc_id`, `coordinate` |
| `length` | Number of timesteps in scenario | Integer value |
| `id` | Unique scenario identifier | String |
| `version` | Data format version | String |

The format stores temporal data as numpy arrays with shape `[T, ...]` where `T` is the scenario length. Each object's trajectory includes a `valid` array indicating which timesteps contain valid data.

See [ScenarioDescription Format](#10.1) for complete format specification.

Sources: [metadrive/scenario/scenario_description.py:114-169](), [metadrive/scenario/scenario_description.py:200-259]()

## Dataset Structure

Scenarios are organized into datasets with a standardized directory structure:

```
dataset_directory/
├── dataset_summary.pkl       # Metadata for all scenarios
├── dataset_mapping.pkl       # Optional: maps scenario IDs to subdirectories
├── sd_dataset_version_id1.pkl
├── sd_dataset_version_id2.pkl
└── ...
```

**Dataset Files**

| File | Purpose | Content |
|------|---------|---------|
| `dataset_summary.pkl` | Index of all scenarios | Dict mapping filename → scenario metadata (object counts, moving distance, etc.) |
| `dataset_mapping.pkl` | Directory structure | Dict mapping filename → relative path (used when scenarios are in subdirectories) |
| `sd_*.pkl` | Individual scenarios | Pickled `ScenarioDescription` dict for one scenario |

The `read_dataset_summary()` function in [metadrive/scenario/utils.py:371-423]() loads the summary and mapping files without loading all scenario data, enabling efficient dataset querying.

Sources: [metadrive/scenario/scenario_description.py:196-199](), [metadrive/scenario/utils.py:371-423]()

## Scenario Data Management

The `ScenarioDataManager` handles loading scenarios from disk with lazy loading and caching for memory efficiency.

**ScenarioDataManager Workflow**

```mermaid
graph TD
    Init["ScenarioDataManager.__init__()"]
    Init --> ReadSummary["read_dataset_summary()<br/>Load summary + mapping"]
    ReadSummary --> Sort["sort_scenarios()<br/>Optional: by difficulty"]
    
    Reset["Environment reset()"]
    Reset --> GetScenario["get_scenario(seed)"]
    
    GetScenario --> InCache{In cache?}
    InCache -->|Yes| ReturnCached["Return cached scenario"]
    InCache -->|No| LoadFromDisk["_get_scenario(seed)<br/>read_scenario_data()"]
    
    LoadFromDisk --> Centralize["centralize_to_ego_car_initial_position()"]
    Centralize --> Cache["Store in _scenarios dict"]
    Cache --> ReturnNew["Return scenario"]
    
    subgraph "Configuration Options"
        StoreData["store_data: bool<br/>Keep all loaded scenarios"]
        WorkerIndex["worker_index: int<br/>For multi-worker training"]
        NumScenarios["num_scenarios: int<br/>Total scenarios to use"]
        StartIndex["start_scenario_index: int<br/>Starting index"]
    end
```

**Two Manager Types**

| Manager | Use Case | Data Source |
|---------|----------|-------------|
| `ScenarioDataManager` | Load from dataset on disk | Reads `.pkl` files from `data_directory` |
| `ScenarioOnlineDataManager` | Programmatic scenario creation | Receives `ScenarioDescription` via `set_scenario()` |

The `ScenarioDataManager` supports multi-worker training by partitioning scenarios across workers using `worker_index` and `num_workers` configuration. It also implements curriculum learning by sorting scenarios by difficulty (see [Curriculum Learning](#10.3)).

See [Scenario Data Manager](#10.2) for implementation details.

Sources: [metadrive/manager/scenario_data_manager.py:11-183](), [metadrive/manager/scenario_data_manager.py:185-241]()

## Integration with ScenarioEnv

`ScenarioEnv` integrates scenario data with MetaDrive's simulation engine through specialized managers.

**ScenarioEnv Component Integration**

```mermaid
graph TB
    ScenarioEnv["ScenarioEnv"]
    
    subgraph "Managers"
        SDM["ScenarioDataManager<br/>Loads scenarios"]
        SMM["ScenarioMapManager<br/>Builds road network"]
        STM["ScenarioTrafficManager<br/>Spawns traffic objects"]
        SLM["ScenarioLightManager<br/>Controls traffic lights"]
        VAM["VehicleAgentManager<br/>Manages ego vehicle"]
    end
    
    subgraph "Scenario Data Flow"
        SD["ScenarioDescription"]
        SD --> Tracks["tracks dict"]
        SD --> DynMap["dynamic_map_states dict"]
        SD --> MapFeat["map_features dict"]
    end
    
    ScenarioEnv --> SDM
    SDM --> SD
    
    SD --> SMM
    MapFeat --> SMM
    
    SD --> STM
    Tracks --> STM
    
    SD --> SLM
    DynMap --> SLM
    
    ScenarioEnv --> VAM
    VAM --> EgoVehicle["BaseVehicle<br/>(ego car)"]
    
    STM --> TrafficVehicles["BaseVehicle instances<br/>(traffic)"]
    STM --> Pedestrians["Pedestrian instances"]
    STM --> Cyclists["Cyclist instances"]
    
    SLM --> TrafficLights["BaseTrafficLight instances"]
    
    subgraph "Policies"
        ReplayEgoPolicy["ReplayEgoCarPolicy<br/>Replays SDC trajectory"]
        ReplayTrafficPolicy["ReplayTrafficParticipantPolicy<br/>Replays traffic trajectories"]
    end
    
    EgoVehicle --> ReplayEgoPolicy
    TrafficVehicles --> ReplayTrafficPolicy
    Pedestrians --> ReplayTrafficPolicy
    Cyclists --> ReplayTrafficPolicy
```

**Reset Flow**

When `ScenarioEnv.reset()` is called:

1. `ScenarioDataManager` loads the scenario for the given seed
2. `ScenarioMapManager` creates map from `map_features`
3. `ScenarioTrafficManager` spawns objects from `tracks`
4. `ScenarioLightManager` creates traffic lights from `dynamic_map_states`
5. `VehicleAgentManager` creates the ego vehicle
6. Replay policies are assigned to replay recorded trajectories

**Step Flow**

During `ScenarioEnv.step()`:

1. Policies query scenario data for current timestep
2. `ReplayEgoCarPolicy` sets ego vehicle state from SDC track
3. `ReplayTrafficParticipantPolicy` sets traffic object states
4. `ScenarioLightManager` updates traffic light states
5. Physics simulation runs (minimal, as states are set directly)
6. Observations are collected and returned

Sources: [metadrive/envs/scenario_env.py:117-164](), [metadrive/policy/replay_policy.py:1-150]()

## Scenario Export and Recording

MetaDrive can export scenarios from its own simulations, enabling round-trip testing and data augmentation.

**Export Process**

The `export_scenarios()` method on any environment converts internal simulation state to `ScenarioDescription` format:

```python
env = MetaDriveEnv(config)
scenarios, done_info = env.export_scenarios(
    policy=lambda x: [0, 1],
    scenario_index=[0, 1, 2],
    verbose=True
)
```

The export captures:
- All object trajectories (position, heading, velocity)
- Traffic light states
- Map features
- Metadata (coordinate system, timesteps)

The exported scenarios can be saved using `save_dataset()` from [metadrive/scenario/utils.py:463-482]() and later loaded back into `ScenarioEnv` for deterministic replay.

See [Scenario Export and Recording](#10.4) for details on the export pipeline and validation.

Sources: [metadrive/scenario/utils.py:110-348](), [metadrive/scenario/utils.py:463-482](), [metadrive/tests/test_export_record_scenario/test_export_scenario.py:12-49]()

## Curriculum Learning

The Scenario System includes curriculum learning to progressively train agents on scenarios of increasing difficulty.

Key features:
- Scenarios are sorted by difficulty score (distance traveled × curvature + object count)
- Scenarios are divided into `curriculum_level` buckets
- Agents start with easiest scenarios and advance based on success rate
- See [Curriculum Learning](#10.3) for implementation details

Sources: [metadrive/manager/scenario_data_manager.py:113-151]()

## Usage Examples

### Basic Scenario Environment

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.policy.replay_policy import ReplayEgoCarPolicy

env = ScenarioEnv({
    "agent_policy": ReplayEgoCarPolicy,  # Use replay policy for SDC
    "data_directory": "/path/to/scenarios",
    "num_scenarios": 10,
    "use_render": True
})

env.reset()
done = False
while not done:
    obs, reward, terminated, truncated, info = env.step([0, 0])
    done = terminated or truncated
env.close()
```

### Curriculum Learning Setup

```python
from metadrive.envs.scenario_env import ScenarioEnv

env = ScenarioEnv({
    "data_directory": "/path/to/scenarios",
    "num_scenarios": 100,
    "curriculum_level": 5,  # Split scenarios into 5 difficulty levels
    "episodes_to_evaluate_curriculum": 10,  # Evaluate after 10 episodes
    "target_success_rate": 0.8  # Advance when success rate is 80%
})

# Training loop (pseudocode)
for episode in range(1000):
    obs = env.reset()
    done = False
    while not done:
        action = your_agent(obs)
        obs, reward, terminated, truncated, info = env.step(action)
        done = terminated or truncated
        
    # The curriculum manager automatically tracks performance
    # and will adjust the difficulty level as needed
```

### Working with Multi-worker Training

For distributed training, MetaDrive provides worker-specific scenario handling:

```python
env = ScenarioEnv({
    "data_directory": "/path/to/scenarios",
    "num_scenarios": 100,
    "curriculum_level": 5,
    "worker_index": worker_id,  # Current worker's ID
    "num_workers": total_workers  # Total number of workers
})
```

Each worker will access a distinct subset of scenarios for more efficient training.

Sources: [metadrive/envs/scenario_env.py:464-474](), [metadrive/tests/test_component/test_curriculum_reset.py:107-156]()

## Conclusion

MetaDrive's scenario and curriculum learning systems provide a comprehensive framework for working with structured driving scenarios and implementing efficient training curricula. By organizing scenarios by difficulty and progressively exposing agents to more challenging situations, curriculum learning helps agents learn complex driving behaviors more effectively.

---

# Page: ScenarioDescription Format

# ScenarioDescription Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/figs/scenarionet.png](documentation/source/figs/scenarionet.png)
- [documentation/source/scenario_description.ipynb](documentation/source/scenario_description.ipynb)
- [metadrive/examples/read_and_visualize_scenario_description.py](metadrive/examples/read_and_visualize_scenario_description.py)
- [metadrive/manager/base_manager.py](metadrive/manager/base_manager.py)
- [metadrive/manager/scenario_data_manager.py](metadrive/manager/scenario_data_manager.py)
- [metadrive/policy/base_policy.py](metadrive/policy/base_policy.py)
- [metadrive/scenario/scenario_description.py](metadrive/scenario/scenario_description.py)
- [metadrive/scenario/utils.py](metadrive/scenario/utils.py)
- [metadrive/tests/test_component/test_curriculum_reset.py](metadrive/tests/test_component/test_curriculum_reset.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py](metadrive/tests/test_export_record_scenario/test_export_scenario.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py](metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py)
- [metadrive/type.py](metadrive/type.py)

</details>



## Purpose and Scope

This document describes the **unified scenario data format** used in MetaDrive to represent real-world driving scenarios. The `ScenarioDescription` format provides a standardized, self-contained representation of a driving scenario including:

- Road network geometry (lanes, boundaries, crosswalks)
- Dynamic object trajectories (vehicles, pedestrians, cyclists)
- Traffic light states over time
- Scenario metadata and summaries

This format enables MetaDrive to load and replay scenarios from various real-world datasets (Waymo, nuScenes) in a consistent manner. For information about how scenarios are loaded and managed at runtime, see [Scenario Data Manager](#10.2). For curriculum learning using scenarios, see [Curriculum Learning](#10.3). For exporting and recording scenarios, see [Scenario Export and Recording](#10.4).

---

## Overview of the Data Structure

The `ScenarioDescription` class extends Python's `dict` and defines a nested data structure with seven top-level keys. Each scenario file (`.pkl`) contains a single scenario serialized as a native Python dictionary.

**Top-Level ScenarioDescription Structure**

```mermaid
graph TB
    SD["ScenarioDescription<br/>(dict)"]
    
    ID["id<br/>string"]
    VERSION["version<br/>string"]
    LENGTH["length<br/>int"]
    METADATA["metadata<br/>dict"]
    TRACKS["tracks<br/>dict"]
    DYNAMIC["dynamic_map_states<br/>dict"]
    MAP["map_features<br/>dict"]
    
    SD --> ID
    SD --> VERSION
    SD --> LENGTH
    SD --> METADATA
    SD --> TRACKS
    SD --> DYNAMIC
    SD --> MAP
    
    TRACKS --> |"obj_id: dict"| TRACK_OBJ["type, state, metadata"]
    DYNAMIC --> |"light_id: dict"| LIGHT_OBJ["type, state, metadata, stop_point"]
    MAP --> |"feature_id: dict"| MAP_FEAT["type, polyline, polygon"]
    METADATA --> META_KEYS["ts, coordinate, metadrive_processed,<br/>sdc_id, object_summary, number_summary"]
```

Sources: [metadrive/scenario/scenario_description.py:1-136]()

---

## Required Top-Level Fields

The following table summarizes the required top-level keys defined in the `ScenarioDescription` class:

| Key | Type | Description | Constant |
|-----|------|-------------|----------|
| `id` | `str` | Unique identifier for this scenario | `ScenarioDescription.ID` |
| `version` | `str` | Data format version string | `ScenarioDescription.VERSION` |
| `length` | `int` | Number of timesteps (T) in all arrays | `ScenarioDescription.LENGTH` |
| `metadata` | `dict` | Scenario-level metadata | `ScenarioDescription.METADATA` |
| `tracks` | `dict` | Object ID → trajectory data | `ScenarioDescription.TRACKS` |
| `dynamic_map_states` | `dict` | Object ID → traffic light states | `ScenarioDescription.DYNAMIC_MAP_STATES` |
| `map_features` | `dict` | Feature ID → road geometry | `ScenarioDescription.MAP_FEATURES` |

All arrays in `tracks` and `dynamic_map_states` must have exactly `length` elements in their first dimension.

Sources: [metadrive/scenario/scenario_description.py:124-135]()

---

## Metadata Structure

The `metadata` dictionary contains scenario-level information and summary statistics. Three keys are required; others are optional.

### Required Metadata Keys

| Key | Type | Shape | Description | Constant |
|-----|------|-------|-------------|----------|
| `metadrive_processed` | `bool` | - | Whether MetaDrive processed this scenario | `METADRIVE_PROCESSED` |
| `coordinate` | `str` | - | Coordinate system: "metadrive" or "waymo" | `COORDINATE` |
| `ts` | `np.ndarray` | `(T,)` | Timestamp (seconds) for each step | `TIMESTEP` |

### Optional Metadata Keys

| Key | Type | Description |
|-----|------|-------------|
| `sdc_id` | `str` | Object ID of the self-driving car (ego vehicle) |
| `dataset` | `str` | Source dataset name (e.g., "waymo", "nuscenes") |
| `scenario_id` | `str` | Original scenario ID from source dataset |
| `source_file` | `str` | Original source file name |
| `seed` | `int` | Random seed used for generation |
| `history_metadata` | `dict` | Previous metadata when re-exporting |
| `object_summary` | `dict` | Per-object statistics (see below) |
| `number_summary` | `dict` | Aggregate object counts (see below) |
| `old_origin_in_current_coordinate` | `np.ndarray` | Offset when centralizing coordinates |

Sources: [metadrive/scenario/scenario_description.py:161-167]()

### Summary Statistics

The `object_summary` maps each object ID to statistics about that object:

```python
{
    "type": "VEHICLE",
    "object_id": "vehicle1", 
    "track_length": 200,
    "moving_distance": 123.45,  # meters traveled
    "valid_length": 180,  # number of valid frames
    "continuous_valid_length": 150  # longest continuous valid sequence
}
```

The `number_summary` contains aggregate statistics:

```python
{
    "num_objects": 50,
    "object_types": {"VEHICLE", "PEDESTRIAN"},
    "num_objects_each_type": {"VEHICLE": 45, "PEDESTRIAN": 5},
    "num_moving_objects": 30,  # objects that moved > 1m
    "num_moving_objects_each_type": {"VEHICLE": 28, "PEDESTRIAN": 2},
    "num_traffic_lights": 8,
    "num_map_features": 250,
    "map_height_diff": 2.5  # meters
}
```

Sources: [metadrive/scenario/scenario_description.py:170-195](), [metadrive/scenario/scenario_description.py:350-509]()

---

## Tracks Structure

The `tracks` dictionary maps object IDs (strings) to their trajectory data. Each object must include three sub-dictionaries: `type`, `state`, and `metadata`.

**Tracks Data Structure**

```mermaid
graph TB
    TRACKS["tracks<br/>dict[str, dict]"]
    
    OBJ1["object_id_1"]
    OBJ2["object_id_2"]
    OBJN["object_id_N"]
    
    TRACKS --> OBJ1
    TRACKS --> OBJ2
    TRACKS --> OBJN
    
    OBJ1 --> TYPE1["type: str<br/>e.g., 'VEHICLE'"]
    OBJ1 --> STATE1["state: dict"]
    OBJ1 --> META1["metadata: dict"]
    
    STATE1 --> POS["position: (T, 3)"]
    STATE1 --> HEAD["heading: (T,)"]
    STATE1 --> VEL["velocity: (T, 2)"]
    STATE1 --> VALID["valid: (T,)"]
    STATE1 --> OPT["Optional:<br/>size, throttle_brake,<br/>steering, etc."]
    
    META1 --> MTYPE["type: str"]
    META1 --> MID["object_id: str"]
    META1 --> MLEN["track_length: int"]
    META1 --> MOPT["Optional:<br/>agent_name,<br/>policy_spawn_info,<br/>original_id"]
```

### Required Track Fields

Each track dictionary must contain:

| Key | Type | Description | Constant |
|-----|------|-------------|----------|
| `type` | `str` | Object type from `MetaDriveType` | `ScenarioDescription.TYPE` |
| `state` | `dict` | Time-series state arrays | `ScenarioDescription.STATE` |
| `metadata` | `dict` | Object metadata | `ScenarioDescription.METADATA` |

Sources: [metadrive/scenario/scenario_description.py:148-151]()

### Required State Arrays

Within each `state` dictionary, two arrays are mandatory:

| Key | Type | Shape | Description | Constant |
|-----|------|-------|-------------|----------|
| `position` | `np.ndarray` | `(T, 3)` | (x, y, z) position at each timestep | `POSITION` |
| `heading` | `np.ndarray` | `(T,)` | Heading angle (radians) at each timestep | `HEADING` |

Sources: [metadrive/scenario/scenario_description.py:238-241]()

### Optional State Arrays

Additional state arrays commonly included:

| Key | Shape | Description |
|-----|-------|-------------|
| `velocity` | `(T, 2)` | (vx, vy) velocity components |
| `valid` | `(T,)` | Boolean/binary indicating if object exists at this timestep |
| `width` | `(T, 1)` | Object width |
| `length` | `(T, 1)` | Object length |
| `height` | `(T, 1)` | Object height |
| `throttle_brake` | `(T, 1)` | Control input (-1 to 1) |
| `steering` | `(T, 1)` | Steering angle |

All arrays must have length `T` (the scenario's `length` field). When `valid[t] == 0`, all other arrays should have zero values at timestep `t`.

Sources: [metadrive/scenario/scenario_description.py:243-289](), [metadrive/scenario/scenario_description.py:312-320]()

### Track Metadata

Each track's metadata must include:

| Key | Type | Description |
|-----|------|-------------|
| `type` | `str` | Same as parent `type` field |
| `object_id` | `str` | Same as the track's key in `tracks` |
| `track_length` | `int` | Number of timesteps (should equal scenario `length`) |

Optional metadata:

| Key | Description |
|-----|-------------|
| `agent_name` | Name of agent controlling this object (if any) |
| `policy_spawn_info` | Dict with `policy_class`, `args`, `kwargs` for re-instantiation |
| `original_id` | Original ID from source dataset before conversion |

Sources: [metadrive/scenario/scenario_description.py:322-330](), [metadrive/scenario/utils.py:68-72]()

---

## Dynamic Map States

The `dynamic_map_states` dictionary stores time-varying states of infrastructure elements like traffic lights. The structure mirrors `tracks` but with traffic-light-specific fields.

### Traffic Light Structure

```mermaid
graph LR
    DMS["dynamic_map_states"]
    
    LIGHT1["light_id_1"]
    LIGHT2["light_id_2"]
    
    DMS --> LIGHT1
    DMS --> LIGHT2
    
    LIGHT1 --> LTYPE["type: 'TRAFFIC_LIGHT'"]
    LIGHT1 --> LSTATE["state: dict"]
    LIGHT1 --> LMETA["metadata: dict"]
    LIGHT1 --> LSTOP["stop_point: (3,)"]
    LIGHT1 --> LLANE["lane: str"]
    
    LSTATE --> OBJSTATE["object_state: (T,)<br/>traffic light status<br/>at each timestep"]
```

Each traffic light entry contains:

| Key | Type | Shape | Description | Constant |
|-----|------|-------|-------------|----------|
| `type` | `str` | - | Always `"TRAFFIC_LIGHT"` | `TYPE` |
| `state` | `dict` | - | Contains time-series arrays | `STATE` |
| `metadata` | `dict` | - | Light metadata | `METADATA` |
| `stop_point` | `np.ndarray` | `(3,)` | (x, y, z) position of stop line | `TRAFFIC_LIGHT_POSITION` |
| `lane` | `str` | - | ID of associated lane | `TRAFFIC_LIGHT_LANE` |

The `state` dictionary must contain:

| Key | Type | Shape | Description | Constant |
|-----|------|-------|-------------|----------|
| `object_state` | `list` or `np.ndarray` | `(T,)` | Traffic light status at each timestep (strings from `MetaDriveType`) | `TRAFFIC_LIGHT_STATUS` |

Traffic light statuses include: `LANE_STATE_UNKNOWN`, `LANE_STATE_STOP`, `LANE_STATE_GO`, `LANE_STATE_CAUTION`, arrow variants, and simplified versions (`LIGHT_RED`, `LIGHT_GREEN`, `LIGHT_YELLOW`, `LIGHT_UNKNOWN`).

Sources: [metadrive/scenario/scenario_description.py:79-98](), [metadrive/scenario/scenario_description.py:154-156](), [metadrive/scenario/utils.py:192-237]()

---

## Map Features

The `map_features` dictionary represents the static road network. Each feature is keyed by a string ID and describes a geometric element (lane, road edge, crosswalk, etc.).

### Map Feature Types

Map features use types defined in `MetaDriveType`:

**Lanes:**
- `LANE_SURFACE_STREET`
- `LANE_SURFACE_UNSTRUCTURE` 
- `LANE_BIKE_LANE`
- `LANE_FREEWAY`

**Road Lines:**
- `LINE_BROKEN_SINGLE_WHITE`, `LINE_SOLID_SINGLE_WHITE`, `LINE_SOLID_DOUBLE_WHITE`
- `LINE_BROKEN_SINGLE_YELLOW`, `LINE_SOLID_SINGLE_YELLOW`, `LINE_SOLID_DOUBLE_YELLOW`, `LINE_PASSING_DOUBLE_YELLOW`

**Boundaries:**
- `BOUNDARY_LINE`, `BOUNDARY_MEDIAN`, `BOUNDARY_SIDEWALK`

**Other:**
- `CROSSWALK`, `STOP_SIGN`, `SPEED_BUMP`, `DRIVEWAY`

Sources: [metadrive/type.py:14-43]()

### Feature Structure

```mermaid
graph TB
    MAP["map_features"]
    
    F1["feature_id_1"]
    F2["feature_id_2"]
    FN["feature_id_N"]
    
    MAP --> F1
    MAP --> F2
    MAP --> FN
    
    F1 --> FTYPE["type: str<br/>e.g., LANE_SURFACE_STREET"]
    F1 --> FPOLY["polyline: (N, 2) or (N, 3)<br/>Center line waypoints"]
    F1 --> FPOLYGON["polygon: (M, 2)<br/>(optional)<br/>Convex hull"]
    F1 --> FOPT["Optional:<br/>left_boundaries,<br/>right_boundaries,<br/>left_neighbor,<br/>right_neighbor,<br/>entry_lanes,<br/>exit_lanes"]
```

Each map feature contains:

| Key | Type | Shape | Description | Constant |
|-----|------|-------|-------------|----------|
| `type` | `str` | - | Feature type from `MetaDriveType` | `TYPE` |
| `polyline` | `np.ndarray` | `(N, 2)` or `(N, 3)` | Center line waypoints | `POLYLINE` |

Optional fields:

| Key | Type | Shape | Description | Constant |
|-----|------|-------|-------------|----------|
| `polygon` | `np.ndarray` | `(M, 2)` | Convex hull for lanes | `POLYGON` |
| `left_boundaries` | `list` | - | IDs of left boundary features | `LEFT_BOUNDARIES` |
| `right_boundaries` | `list` | - | IDs of right boundary features | `RIGHT_BOUNDARIES` |
| `left_neighbor` | `str` | - | ID of left adjacent lane | `LEFT_NEIGHBORS` |
| `right_neighbor` | `str` | - | ID of right adjacent lane | `RIGHT_NEIGHBORS` |
| `entry_lanes` | `list` | - | IDs of entry lanes (for intersections) | `ENTRY` |
| `exit_lanes` | `list` | - | IDs of exit lanes (for intersections) | `EXIT` |

The `polyline` represents the center line of a lane or the geometry of a line feature. For lanes, the `polygon` field (when present) should represent the drivable area, and its centroid must be within 100 meters of the polyline centroid.

Sources: [metadrive/scenario/scenario_description.py:100-111](), [metadrive/scenario/scenario_description.py:137-145](), [metadrive/scenario/scenario_description.py:261-275]()

---

## Dataset Organization on Disk

Scenarios are organized into datasets using a two-tier structure: lightweight summary files for metadata queries, and individual scenario files loaded on-demand.

**Dataset File Structure**

```mermaid
graph TB
    ROOT["Dataset Directory"]
    
    SUMMARY["dataset_summary.pkl<br/>(required)"]
    MAPPING["dataset_mapping.pkl<br/>(optional)"]
    
    ROOT --> SUMMARY
    ROOT --> MAPPING
    ROOT --> SCENARIOS
    
    SCENARIOS["Scenario Files"]
    SCENARIOS --> S1["sd_waymo_v1_scene1.pkl"]
    SCENARIOS --> S2["sd_waymo_v1_scene2.pkl"]
    SCENARIOS --> SN["sd_waymo_v1_sceneN.pkl"]
    
    SCENARIOS --> SUBDIR["Subdirectory<br/>(if using mapping)"]
    SUBDIR --> S3["sd_nuscenes_v1_sceneX.pkl"]
    
    SUMMARY --> |"maps scenario_id → metadata"| SMETA["Per-scenario metadata<br/>(object_summary,<br/>number_summary, etc.)"]
    MAPPING --> |"maps scenario_id → relative_path"| SPATH["Relative paths to<br/>scenario files"]
```

### Dataset Summary File

`dataset_summary.pkl` contains a dictionary mapping each scenario file name to its metadata (the `metadata` dict from that scenario). This enables efficient filtering and querying without loading full scenarios.

```python
{
    "sd_waymo_v1_scene1.pkl": {
        "coordinate": "waymo",
        "ts": [...],
        "metadrive_processed": False,
        "sdc_id": "123",
        "object_summary": {...},
        "number_summary": {...}
    },
    "sd_waymo_v1_scene2.pkl": {...},
    ...
}
```

Sources: [metadrive/scenario/scenario_description.py:197-198](), [metadrive/scenario/utils.py:371-424]()

### Dataset Mapping File

`dataset_mapping.pkl` (optional) maps scenario file names to their relative paths from the summary file's directory:

```python
{
    "sd_waymo_v1_scene1.pkl": "",  # Same directory as summary
    "sd_nuscenes_v1_sceneX.pkl": "nuscenes_subset/folder1",  # Subdirectory
    ...
}
```

When this file is absent, all scenarios are assumed to be in the same directory as `dataset_summary.pkl`.

Sources: [metadrive/scenario/scenario_description.py:198](), [metadrive/scenario/utils.py:407-414]()

### Scenario File Naming

Individual scenario files follow the naming convention:

```
sd_{dataset}_{version}_{scenario_id}.pkl
```

For example: `sd_waymo_v1_2a1e44d405a6833f.pkl`

The method `ScenarioDescription.get_export_file_name(dataset, version, scenario_name)` generates these names.

Legacy datasets may use simple numeric names like `0.pkl`, `1.pkl`, etc.

Sources: [metadrive/scenario/scenario_description.py:386-404](), [metadrive/scenario/utils.py:426-461]()

---

## Validation and Sanity Checks

The `ScenarioDescription` class provides validation methods to ensure data consistency and completeness.

### sanity_check()

The static method `sanity_check(scenario_dict, check_self_type=False, valid_check=False)` performs comprehensive validation:

**Checks performed:**

1. **Required keys:** Verifies all top-level keys (`FIRST_LEVEL_KEYS`) are present
2. **Type checking:** Recursively ensures only allowed types (`int`, `float`, `str`, `np.ndarray`, `dict`, `list`, `tuple`, `None`, `set`)
3. **Array shapes:** Validates all state arrays have length `T`
4. **Required fields:** Checks tracks have `position` and `heading`, map features have `polyline`
5. **Type validity:** Ensures all `type` fields reference valid `MetaDriveType` values
6. **Metadata consistency:** Verifies `object_id` in metadata matches the track key
7. **Valid arrays:** If `valid_check=True`, ensures state values are zero when `valid[t] == 0`
8. **Spatial consistency:** Checks polyline and polygon centroids are within 100m

```python
from metadrive.scenario.scenario_description import ScenarioDescription as SD

SD.sanity_check(scenario_dict, check_self_type=True)
```

Sources: [metadrive/scenario/scenario_description.py:200-259](), [metadrive/scenario/scenario_description.py:277-330]()

### Summary Update Methods

**update_summaries(scenario)**

Computes and updates both `object_summary` and `number_summary` in the scenario's metadata:

```python
scenario = SD.update_summaries(scenario)
# Now scenario["metadata"]["object_summary"] and 
# scenario["metadata"]["number_summary"] are populated
```

Sources: [metadrive/scenario/scenario_description.py:425-445]()

**get_object_summary(object_dict, object_id)**

Computes summary statistics for a single object:

```python
summary = SD.get_object_summary(
    object_dict=scenario["tracks"]["vehicle_1"],
    object_id="vehicle_1"
)
# Returns: {
#   "type": "VEHICLE",
#   "object_id": "vehicle_1", 
#   "track_length": 200,
#   "moving_distance": 123.45,
#   "valid_length": 180,
#   "continuous_valid_length": 150
# }
```

Sources: [metadrive/scenario/scenario_description.py:349-383]()

**get_number_summary(scenario)**

Computes aggregate statistics across all objects:

```python
num_summary = SD.get_number_summary(scenario)
# Returns dict with num_objects, object_types, 
# num_moving_objects, num_traffic_lights, etc.
```

Sources: [metadrive/scenario/scenario_description.py:447-509]()

---

## Coordinate Transformations

Scenarios can be transformed to use different coordinate origins.

### centralize_to_ego_car_initial_position()

Centers all positions on the ego vehicle's initial position:

```python
scenario = SD.centralize_to_ego_car_initial_position(scenario)
# All positions now relative to ego car's t=0 position
```

This modifies:
- All object positions in `tracks`
- All polylines and polygons in `map_features`
- Traffic light `stop_point` positions

The original origin is stored in `metadata["old_origin_in_current_coordinate"]` as a negative offset, allowing restoration.

Sources: [metadrive/scenario/scenario_description.py:635-644]()

### offset_scenario_with_new_origin()

General coordinate transformation with an arbitrary new origin:

```python
new_origin = np.array([100.0, 50.0])
scenario = SD.offset_scenario_with_new_origin(scenario, new_origin)
# All 2D coordinates shifted by -new_origin
```

Sources: [metadrive/scenario/scenario_description.py:646-677]()

---

## Reading and Writing Scenarios

### Reading Individual Scenarios

The `read_scenario_data()` utility loads a single scenario file:

```python
from metadrive.scenario.utils import read_scenario_data

scenario = read_scenario_data(
    "path/to/sd_waymo_v1_scene1.pkl",
    centralize=True  # Optionally center on ego car
)
# Returns ScenarioDescription instance
```

Sources: [metadrive/scenario/utils.py:351-368]()

### Reading Dataset Summaries

The `read_dataset_summary()` utility loads metadata without reading all scenarios:

```python
from metadrive.scenario.utils import read_dataset_summary

summary_dict, scenario_ids, mapping = read_dataset_summary(
    "path/to/dataset",
    check_file_existence=True
)

# summary_dict: {scenario_file: metadata_dict}
# scenario_ids: list of all scenario file names
# mapping: {scenario_file: relative_path}
```

Sources: [metadrive/scenario/utils.py:371-423]()

### Writing Datasets

The `save_dataset()` utility writes scenarios to disk with summary and mapping files:

```python
from metadrive.scenario.utils import save_dataset

save_dataset(
    scenario_list=[scenario1, scenario2, ...],
    dataset_name="my_dataset",
    dataset_version="v1",
    dataset_dir="path/to/output"
)
# Creates:
# - path/to/output/dataset_summary.pkl
# - path/to/output/dataset_mapping.pkl  
# - path/to/output/sd_my_dataset_v1_*.pkl (one per scenario)
```

Sources: [metadrive/scenario/utils.py:463-481]()

---

## Scenario Conversion from MetaDrive

MetaDrive can record simulation episodes and convert them to ScenarioDescription format using `convert_recorded_scenario_exported()`.

**Conversion Data Flow**

```mermaid
graph LR
    RUN["MetaDrive<br/>Simulation Run"]
    RECORD["record_episode<br/>(internal format)"]
    CONVERT["convert_recorded_<br/>scenario_exported()"]
    SD["ScenarioDescription<br/>(dict)"]
    FILE["sd_*.pkl<br/>(serialized)"]
    
    RUN --> RECORD
    RECORD --> |"map_data, frames,<br/>manager_metadata"| CONVERT
    CONVERT --> |"sanity_check()"| SD
    SD --> |"pickle.dump()"| FILE
    
    RECORD --> FRAMES["frames: list<br/>step-by-step info"]
    FRAMES --> STEP["step_info: object states"]
    FRAMES --> POLICY["policy_info: actions"]
    FRAMES --> SPAWN["spawn_info: creation data"]
    
    CONVERT --> EXTRACT["Extract Tracks"]
    CONVERT --> LIGHTS["Extract Lights"]
    CONVERT --> MAPF["Copy Map Features"]
    CONVERT --> META["Build Metadata"]
```

The conversion process:

1. **Extracts tracks:** Iterates through frames, collecting object states (position, heading, velocity, etc.) into time-series arrays
2. **Handles traffic lights:** Separates traffic lights from tracks into `dynamic_map_states`
3. **Preserves map:** Copies map features from the recorded episode
4. **Builds metadata:** Sets coordinate system, timestamps, SDC ID, agent mappings
5. **Validates:** Calls `sanity_check()` before returning

Sources: [metadrive/scenario/utils.py:110-348]()

---

## Filtering and Querying Utilities

Several utility methods support filtering and querying scenarios:

### Object Counting

```python
# Get total number of objects
num_objs = SD.get_num_objects(scenario)

# Get number of vehicles
num_vehicles = SD.get_num_objects(scenario, object_type="VEHICLE")

# Get number of moving objects (moved > 1m)
num_moving = SD.get_num_moving_objects(scenario)

# Get number of moving pedestrians  
num_moving_peds = SD.get_num_moving_objects(
    scenario, 
    object_type="PEDESTRIAN"
)
```

Sources: [metadrive/scenario/scenario_description.py:535-602]()

### SDC Metrics

```python
# Get ego vehicle's moving distance
dist = SD.sdc_moving_dist(scenario)
# Returns float: meters traveled by SDC
```

Sources: [metadrive/scenario/scenario_description.py:511-533]()

### Map Metrics

```python
# Get height variation in map
height_diff = SD.map_height_diff(
    scenario["map_features"],
    target=10  # Return immediately if diff > target
)
# Returns float: max_z - min_z in meters
```

Sources: [metadrive/scenario/scenario_description.py:604-632]()

---

## Usage in ScenarioDataManager

The `ScenarioDataManager` loads and manages scenarios at runtime using the format described above.

**Data Loading Flow**

```mermaid
graph TB
    CONFIG["Environment Config"]
    MANAGER["ScenarioDataManager"]
    SUMMARY["read_dataset_summary()"]
    LOAD["_get_scenario()"]
    SCENARIO["ScenarioDescription"]
    ENGINE["BaseEngine"]
    
    CONFIG --> |"data_directory,<br/>num_scenarios,<br/>start_scenario_index"| MANAGER
    
    MANAGER --> |"on __init__()"| SUMMARY
    SUMMARY --> |"summary_dict,<br/>summary_lookup,<br/>mapping"| MANAGER
    
    MANAGER --> |"on reset()"| LOAD
    LOAD --> |"read_scenario_data()<br/>centralize=True"| SCENARIO
    SCENARIO --> |"cached in<br/>_scenarios dict"| MANAGER
    
    MANAGER --> |"provides<br/>current_scenario"| ENGINE
    
    ENGINE --> |"uses for<br/>map generation,<br/>traffic spawning"| SCENARIO
```

Key methods:

- `get_scenario(i)`: Returns scenario at index `i` (lazy loads and caches)
- `current_scenario`: Property returning scenario for current seed
- `current_scenario_summary`: Returns metadata for current scenario
- `sort_scenarios()`: Sorts scenarios by difficulty for curriculum learning

Sources: [metadrive/manager/scenario_data_manager.py:1-183]()

---

## Type System Integration

All type strings in `ScenarioDescription` come from the `MetaDriveType` class, which provides:

**Object Types:**
- `VEHICLE`, `PEDESTRIAN`, `CYCLIST`, `OTHER`, `UNSET`

**Traffic Infrastructure:**
- `TRAFFIC_LIGHT`, `TRAFFIC_BARRIER`, `TRAFFIC_CONE`

**Lane Types:**
- `LANE_SURFACE_STREET`, `LANE_SURFACE_UNSTRUCTURE`, `LANE_BIKE_LANE`, `LANE_FREEWAY`

**Line Types:**
- `LINE_BROKEN_SINGLE_WHITE`, `LINE_SOLID_SINGLE_YELLOW`, etc.

**Boundary Types:**
- `BOUNDARY_LINE`, `BOUNDARY_MEDIAN`, `BOUNDARY_SIDEWALK`

**Traffic Light States:**
- `LANE_STATE_STOP`, `LANE_STATE_GO`, `LANE_STATE_CAUTION`
- Simplified: `LIGHT_RED`, `LIGHT_GREEN`, `LIGHT_YELLOW`, `LIGHT_UNKNOWN`

Helper methods like `MetaDriveType.is_lane()`, `MetaDriveType.is_vehicle()`, `MetaDriveType.simplify_light_status()` support type checking and conversions.

Sources: [metadrive/type.py:6-237]()

---

## Example: Complete Scenario Structure

```python
scenario = {
    "id": "waymo_scene_001",
    "version": "MetaDrive v0.3.0.1", 
    "length": 200,  # 20 seconds at 10 Hz
    
    "metadata": {
        "ts": np.array([0.0, 0.1, 0.2, ..., 19.9], dtype=np.float32),
        "coordinate": "metadrive",
        "metadrive_processed": True,
        "sdc_id": "vehicle_ego",
        "dataset": "waymo",
        "scenario_id": "abc123",
    },
    
    "tracks": {
        "vehicle_ego": {
            "type": "VEHICLE",
            "state": {
                "position": np.zeros((200, 3), dtype=np.float32),
                "heading": np.zeros((200,), dtype=np.float32),
                "velocity": np.zeros((200, 2), dtype=np.float32),
                "valid": np.ones((200,), dtype=np.float32),
            },
            "metadata": {
                "type": "VEHICLE",
                "object_id": "vehicle_ego",
                "track_length": 200,
            }
        },
        "vehicle_1": {...},
        "pedestrian_1": {...},
    },
    
    "dynamic_map_states": {
        "light_1": {
            "type": "TRAFFIC_LIGHT",
            "state": {
                "object_state": ["LANE_STATE_STOP"] * 100 + 
                               ["LANE_STATE_GO"] * 100
            },
            "stop_point": np.array([10.0, 5.0, 0.0], dtype=np.float32),
            "lane": "lane_123",
            "metadata": {
                "type": "TRAFFIC_LIGHT",
                "object_id": "light_1",
                "track_length": 200,
            }
        }
    },
    
    "map_features": {
        "lane_123": {
            "type": "LANE_SURFACE_STREET",
            "polyline": np.zeros((50, 2), dtype=np.float32),
            "polygon": np.zeros((100, 2), dtype=np.float32),
            "left_neighbor": "lane_124",
            "right_neighbor": "lane_122",
        },
        "line_456": {
            "type": "LINE_SOLID_SINGLE_WHITE",
            "polyline": np.zeros((50, 2), dtype=np.float32),
        },
        "crosswalk_789": {
            "type": "CROSSWALK",
            "polyline": np.zeros((20, 2), dtype=np.float32),
        }
    }
}
```

Sources: [metadrive/scenario/scenario_description.py:1-112]()

---

# Page: Scenario Data Manager

# Scenario Data Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/figs/scenarionet.png](documentation/source/figs/scenarionet.png)
- [documentation/source/scenario_description.ipynb](documentation/source/scenario_description.ipynb)
- [metadrive/examples/read_and_visualize_scenario_description.py](metadrive/examples/read_and_visualize_scenario_description.py)
- [metadrive/manager/base_manager.py](metadrive/manager/base_manager.py)
- [metadrive/manager/scenario_data_manager.py](metadrive/manager/scenario_data_manager.py)
- [metadrive/policy/base_policy.py](metadrive/policy/base_policy.py)
- [metadrive/scenario/scenario_description.py](metadrive/scenario/scenario_description.py)
- [metadrive/scenario/utils.py](metadrive/scenario/utils.py)
- [metadrive/tests/test_component/test_curriculum_reset.py](metadrive/tests/test_component/test_curriculum_reset.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py](metadrive/tests/test_export_record_scenario/test_export_scenario.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py](metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py)
- [metadrive/type.py](metadrive/type.py)

</details>



## Purpose and Scope

The Scenario Data Manager system is responsible for loading and managing real-world scenario data from datasets in the MetaDrive simulator. It provides lazy loading, caching, and distribution of scenarios across multiple workers, with support for curriculum learning. This page documents the `ScenarioDataManager` and `ScenarioOnlineDataManager` classes and their interaction with the dataset file structure.

For information about the Scenario Description data format itself, see [Scenario Description Format](#10.1). For information about how scenarios are used in environments, see [ScenarioEnv](#4.2).

## Dataset File Structure

A ScenarioNet dataset consists of three types of files stored in a directory:

| File | Type | Purpose |
|------|------|---------|
| `dataset_summary.pkl` | Required | Contains metadata for all scenarios (object counts, difficulty metrics, etc.) |
| `dataset_mapping.pkl` | Optional | Maps scenario IDs to relative folder paths for hierarchical storage |
| `sd_<dataset>_<version>_<id>.pkl` | Required | Individual scenario files containing full `ScenarioDescription` data |

The summary file enables fast queries without loading full scenario data. The mapping file allows flexible folder hierarchies without duplicating scenario files.

**Dataset File Organization Diagram**

```mermaid
graph TB
    subgraph "Dataset Directory"
        Summary["dataset_summary.pkl<br/>{scenario_id: metadata}"]
        Mapping["dataset_mapping.pkl<br/>{scenario_id: relative_path}"]
        
        subgraph "Scenario Files"
            S1["sd_waymo_v1_001.pkl"]
            S2["sd_waymo_v1_002.pkl"]
            S3["sd_nuscenes_v1_003.pkl"]
        end
        
        subgraph "Nested Folders (Optional)"
            SubDir1["subfolder_1/"]
            SubDir2["subfolder_2/"]
            S4["sd_waymo_v1_004.pkl"]
            S5["sd_waymo_v1_005.pkl"]
        end
    end
    
    Summary -.references.-> S1
    Summary -.references.-> S2
    Summary -.references.-> S3
    
    Mapping -->|"maps to subfolder_1"| SubDir1
    Mapping -->|"maps to subfolder_2"| SubDir2
    SubDir1 --> S4
    SubDir2 --> S5
    
    Summary -.references.-> S4
    Summary -.references.-> S5
```

Sources: [metadrive/scenario/scenario_description.py:196-199](), [metadrive/scenario/utils.py:371-424]()

## Manager Class Hierarchy

The scenario data management system consists of two manager classes that extend `BaseManager`:

**Manager Class Structure**

```mermaid
classDiagram
    class BaseManager {
        +PRIORITY: int
        +spawned_objects: dict
        +before_reset()
        +reset()
        +after_reset()
        +destroy()
        +get_metadata()
    }
    
    class ScenarioDataManager {
        +PRIORITY: -10
        +DEFAULT_DATA_BUFFER_SIZE: 100
        -directory: str
        -num_scenarios: int
        -start_scenario_index: int
        -worker_index: int
        -_scenarios: dict
        -summary_dict: dict
        -summary_lookup: list
        -mapping: dict
        -scenario_difficulty: dict
        +get_scenario(i, should_copy)
        +sort_scenarios()
        +current_scenario
        +current_scenario_length
        +current_scenario_difficulty
        +data_coverage
    }
    
    class ScenarioOnlineDataManager {
        +PRIORITY: -10
        -_scenario: dict
        +set_scenario(scenario_description)
        +get_scenario(seed, should_copy)
        +current_scenario
    }
    
    BaseManager <|-- ScenarioDataManager
    BaseManager <|-- ScenarioOnlineDataManager
```

`ScenarioDataManager` loads scenarios from disk with lazy loading and multi-worker support. `ScenarioOnlineDataManager` accepts programmatically-provided scenarios via `set_scenario()` without file I/O.

Sources: [metadrive/manager/scenario_data_manager.py:11-183](), [metadrive/manager/scenario_data_manager.py:185-241](), [metadrive/manager/base_manager.py:10-157]()

## ScenarioDataManager Initialization and Lifecycle

### Initialization

`ScenarioDataManager` is instantiated during engine initialization with a high priority (PRIORITY = -10) to ensure it loads data before other managers need it.

The initialization sequence:

1. **Read Configuration**: Extracts `data_directory`, `num_scenarios`, `start_scenario_index`, `worker_index` from `engine.global_config`
2. **Load Dataset Summary**: Calls `read_dataset_summary()` to load `dataset_summary.pkl` and `dataset_mapping.pkl`
3. **Sort Scenarios**: If curriculum learning is enabled (`max_level > 1`), sorts scenarios by difficulty using `sort_scenarios()`
4. **Validate Indices**: Ensures requested scenario range exists in the dataset

**Initialization Data Flow**

```mermaid
graph TB
    Config["engine.global_config"]
    
    Config -->|data_directory| Init["ScenarioDataManager.__init__()"]
    Config -->|num_scenarios| Init
    Config -->|start_scenario_index| Init
    Config -->|worker_index| Init
    
    Init -->|"read_dataset_summary(directory)"| ReadSummary["read_dataset_summary()"]
    
    ReadSummary -->|loads| SummaryFile["dataset_summary.pkl"]
    ReadSummary -->|loads| MappingFile["dataset_mapping.pkl"]
    
    ReadSummary -->|returns| Tuple["(summary_dict, summary_lookup, mapping)"]
    
    Tuple --> Init
    
    Init -->|if max_level > 1| SortScenarios["sort_scenarios()"]
    
    SortScenarios -->|loads and scores| ScenarioFiles["sd_*.pkl files"]
    SortScenarios -->|sorts by difficulty| SummaryLookup["summary_lookup (ordered)"]
    
    Init -->|validates| IndexCheck["Check scenario indices exist"]
    
    Init --> Ready["Manager Ready"]
```

Sources: [metadrive/manager/scenario_data_manager.py:15-56](), [metadrive/scenario/utils.py:371-424]()

### Lazy Loading Mechanism

Scenarios are loaded on-demand to minimize memory usage. The `_scenarios` dict acts as a cache.

**Lazy Loading Logic**

```mermaid
graph TD
    Request["get_scenario(i)"] --> InCache{"i in _scenarios?"}
    
    InCache -->|Yes| ReturnCached["Return cached scenario"]
    InCache -->|No| LoadFile["_get_scenario(i)"]
    
    LoadFile --> GetPath["Get path from summary_lookup[i]"]
    GetPath --> ReadFile["read_scenario_data(file_path)"]
    ReadFile --> Centralize["centralize_to_ego_car_initial_position()"]
    Centralize --> StoreCache["_scenarios[i] = scenario"]
    StoreCache --> UpdateCoverage["coverage[i] = 1"]
    UpdateCoverage --> ReturnNew["Return scenario"]
    
    ReturnCached --> CheckCopy{"should_copy?"}
    ReturnNew --> CheckCopy
    
    CheckCopy -->|Yes| DeepCopy["copy.deepcopy(scenario)"]
    CheckCopy -->|No| DirectReturn["Return reference"]
    
    DeepCopy --> End["Return to caller"]
    DirectReturn --> End
```

The `store_data` configuration flag controls whether scenarios persist in the cache across episodes:

- `store_data=False`: Cache is cleared in `before_reset()`, maintaining at most 1 scenario in memory
- `store_data=True`: All loaded scenarios remain cached for faster subsequent access

Sources: [metadrive/manager/scenario_data_manager.py:70-98](), [metadrive/scenario/utils.py:351-369]()

## Multi-Worker Scenario Distribution

When using multiple workers (e.g., for parallel RL training), each worker handles a subset of scenarios determined by modulo arithmetic:

```
worker_scenarios = [start_index + worker_index, start_index + worker_index + num_workers, ...]
```

**Worker Scenario Assignment**

```mermaid
graph LR
    subgraph "Available Scenarios (indices 0-9, num_workers=3)"
        S0["0"]
        S1["1"]
        S2["2"]
        S3["3"]
        S4["4"]
        S5["5"]
        S6["6"]
        S7["7"]
        S8["8"]
        S9["9"]
    end
    
    subgraph "Worker 0 (worker_index=0)"
        W0S0["0"]
        W0S1["3"]
        W0S2["6"]
        W0S3["9"]
    end
    
    subgraph "Worker 1 (worker_index=1)"
        W1S0["1"]
        W1S1["4"]
        W1S2["7"]
    end
    
    subgraph "Worker 2 (worker_index=2)"
        W2S0["2"]
        W2S1["5"]
        W2S2["8"]
    end
    
    S0 -.-> W0S0
    S3 -.-> W0S1
    S6 -.-> W0S2
    S9 -.-> W0S3
    
    S1 -.-> W1S0
    S4 -.-> W1S1
    S7 -.-> W1S2
    
    S2 -.-> W2S0
    S5 -.-> W2S1
    S8 -.-> W2S2
```

The `available_scenario_indices` property computes the list of indices this worker can access. The `_get_scenario()` method asserts that requested indices are in this list.

**Data Coverage Metric**: The `data_coverage` property estimates the proportion of the dataset accessed across all workers: `sum(coverage) / len(coverage) * num_workers`. This metric helps track dataset utilization.

Sources: [metadrive/manager/scenario_data_manager.py:57-65](), [metadrive/manager/scenario_data_manager.py:70-73](), [metadrive/manager/scenario_data_manager.py:169-172]()

## Curriculum Learning Support

The `sort_scenarios()` method implements curriculum learning by sorting scenarios from easy to hard based on a difficulty metric combining:

1. **SDC trajectory complexity**: Curvature of the ego vehicle's path
2. **Dynamic object count**: Number of moving vehicles

**Difficulty Scoring Formula**

```python
curvature = sum(abs(heading_changes)) / pi + 1
difficulty = sdc_moving_dist * curvature + num_moving_objs * obj_weight
```

After sorting, the `summary_lookup` list contains scenario IDs in increasing difficulty order. The curriculum system (in `BaseEngine`) then limits accessible scenarios based on the current level.

**Curriculum Scenario Access**

```mermaid
graph TB
    subgraph "All Scenarios (sorted by difficulty)"
        Easy["Easy Scenarios<br/>(0-19)"]
        Medium["Medium Scenarios<br/>(20-39)"]
        Hard["Hard Scenarios<br/>(40-59)"]
        VeryHard["Very Hard Scenarios<br/>(60-79)"]
    end
    
    subgraph "Level 1"
        L1["Access: 0-19"]
    end
    
    subgraph "Level 2"
        L2["Access: 0-39"]
    end
    
    subgraph "Level 3"
        L3["Access: 0-59"]
    end
    
    subgraph "Level 4"
        L4["Access: 0-79"]
    end
    
    Easy --> L1
    Easy --> L2
    Easy --> L3
    Easy --> L4
    
    Medium --> L2
    Medium --> L3
    Medium --> L4
    
    Hard --> L3
    Hard --> L4
    
    VeryHard --> L4
```

The `current_scenario_difficulty` property returns the difficulty score for the current scenario, which can be logged for analysis.

Sources: [metadrive/manager/scenario_data_manager.py:113-152](), [metadrive/manager/scenario_data_manager.py:156-160]()

## Current Scenario Access

The manager provides several properties for accessing the active scenario data:

| Property | Return Type | Description |
|----------|-------------|-------------|
| `current_scenario` | `ScenarioDescription` | Full scenario dict for current seed via `get_scenario(engine.global_random_seed)` |
| `current_scenario_summary` | `dict` | Metadata from `current_scenario[SD.METADATA]` |
| `current_scenario_length` | `int` | Number of timesteps in scenario |
| `current_scenario_id` | `str` | Scenario identifier from metadata |
| `current_scenario_file_name` | `str` | Filename from `summary_lookup[seed]` |
| `current_scenario_difficulty` | `float` | Difficulty score (if curriculum enabled) |

These properties are used by `ScenarioEnv` and other managers to access scenario-specific data during simulation.

**Scenario Access Pattern in Environment**

```mermaid
sequenceDiagram
    participant Env as ScenarioEnv
    participant Engine as BaseEngine
    participant DataMgr as ScenarioDataManager
    participant MapMgr as ScenarioMapManager
    participant TrafficMgr as ScenarioTrafficManager
    
    Env->>Engine: reset(seed=42)
    Engine->>Engine: global_random_seed = 42
    
    Engine->>DataMgr: before_reset()
    DataMgr->>DataMgr: Clear cache if not store_data
    
    Engine->>DataMgr: reset()
    Note over DataMgr: No action in reset()
    
    Engine->>MapMgr: reset()
    MapMgr->>DataMgr: current_scenario
    DataMgr->>DataMgr: get_scenario(42)
    DataMgr-->>MapMgr: ScenarioDescription
    MapMgr->>MapMgr: Build map from data
    
    Engine->>TrafficMgr: reset()
    TrafficMgr->>DataMgr: current_scenario
    DataMgr-->>TrafficMgr: ScenarioDescription (cached)
    TrafficMgr->>TrafficMgr: Spawn traffic objects
    
    Engine-->>Env: Reset complete
```

Sources: [metadrive/manager/scenario_data_manager.py:67-68](), [metadrive/manager/scenario_data_manager.py:105-167]()

## ScenarioOnlineDataManager

For programmatic scenario generation or online testing, `ScenarioOnlineDataManager` provides an alternative to file-based loading. It accepts a `ScenarioDescription` dict directly via the `set_scenario()` method.

**Key Differences from ScenarioDataManager**:

- No file I/O operations
- No multi-worker support (single scenario)
- No curriculum learning
- Scenario must be set before `reset()` via `env.set_scenario(scenario_dict)`

The manager performs `sanity_check()` and `centralize_to_ego_car_initial_position()` on the provided scenario, then stores it in `_scenario`.

**Online Manager Usage Pattern**

```mermaid
graph LR
    User["User Code"] -->|"scenario_dict = {...}"| Create["Create ScenarioDescription"]
    Create -->|"env.set_scenario(scenario_dict)"| SetScenario["ScenarioOnlineDataManager.set_scenario()"]
    SetScenario -->|"SD.sanity_check()"| Validate["Validate format"]
    SetScenario -->|"centralize_to_ego_car_initial_position()"| Centralize["Centralize coordinates"]
    Centralize --> Store["_scenario = scenario_dict"]
    Store --> Ready["Manager Ready"]
    
    Ready -->|"env.reset()"| Access["get_scenario()"]
    Access --> Return["Return _scenario"]
```

This is used in test scenarios and for online scenario generation in research applications.

Sources: [metadrive/manager/scenario_data_manager.py:185-241]()

## Memory Management and Cleanup

The manager's `destroy()` method releases all resources:

1. Clears the `_scenarios` cache dict
2. Calls `Config.clear_nested_dict()` on `summary_dict` to recursively clear nested structures
3. Clears `summary_lookup` and `mapping` lists/dicts
4. Sets all references to `None`

This ensures proper cleanup when the engine is closed, preventing memory leaks in long-running applications.

The `before_reset()` method selectively clears the cache based on `store_data`:
- If `store_data=False`, asserts at most 1 scenario in cache and clears it
- If `store_data=True`, keeps all cached scenarios

Sources: [metadrive/manager/scenario_data_manager.py:80-84](), [metadrive/manager/scenario_data_manager.py:173-183]()

## Integration with ScenarioEnv

The data manager integrates with the scenario-based environment through manager priority and the standard manager lifecycle:

1. **Priority**: `PRIORITY = -10` ensures this manager initializes before others that depend on scenario data (e.g., `ScenarioMapManager`, `ScenarioTrafficManager`)
2. **Configuration**: Set via `data_directory`, `num_scenarios`, `start_scenario_index`, `worker_index` config keys
3. **Access**: Other managers access scenario data via `engine.data_manager.current_scenario` or `get_scenario(index)`
4. **Metadata**: The `get_metadata()` method returns the full scenario as "raw_data" for recording systems

**Manager Interaction in Scenario Environment**

```mermaid
graph TB
    subgraph "BaseEngine"
        DataMgr["ScenarioDataManager<br/>PRIORITY=-10<br/>Loads scenario data"]
        MapMgr["ScenarioMapManager<br/>PRIORITY=0<br/>Builds road network"]
        TrafficMgr["ScenarioTrafficManager<br/>PRIORITY=0<br/>Spawns traffic"]
        LightMgr["ScenarioLightManager<br/>PRIORITY=0<br/>Creates traffic lights"]
    end
    
    DataMgr -->|"current_scenario[MAP_FEATURES]"| MapMgr
    DataMgr -->|"current_scenario[TRACKS]"| TrafficMgr
    DataMgr -->|"current_scenario[DYNAMIC_MAP_STATES]"| LightMgr
    
    MapMgr -->|"Provides navigation"| TrafficMgr
    
    DataMgr -.->|"PRIORITY ordering ensures<br/>data loaded first"| MapMgr
```

Sources: [metadrive/manager/scenario_data_manager.py:13](), [metadrive/manager/scenario_data_manager.py:99-103](), [metadrive/manager/base_manager.py:14]()

---

# Page: Curriculum Learning

# Curriculum Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/figs/scenarionet.png](documentation/source/figs/scenarionet.png)
- [documentation/source/scenario_description.ipynb](documentation/source/scenario_description.ipynb)
- [metadrive/component/map/base_map.py](metadrive/component/map/base_map.py)
- [metadrive/engine/core/terrain.py](metadrive/engine/core/terrain.py)
- [metadrive/envs/scenario_env.py](metadrive/envs/scenario_env.py)
- [metadrive/examples/drive_in_real_env.py](metadrive/examples/drive_in_real_env.py)
- [metadrive/examples/read_and_visualize_scenario_description.py](metadrive/examples/read_and_visualize_scenario_description.py)
- [metadrive/manager/base_manager.py](metadrive/manager/base_manager.py)
- [metadrive/manager/scenario_data_manager.py](metadrive/manager/scenario_data_manager.py)
- [metadrive/policy/base_policy.py](metadrive/policy/base_policy.py)
- [metadrive/scenario/scenario_description.py](metadrive/scenario/scenario_description.py)
- [metadrive/scenario/utils.py](metadrive/scenario/utils.py)
- [metadrive/shaders/terrain.frag.glsl](metadrive/shaders/terrain.frag.glsl)
- [metadrive/shaders/terrain_effect.yaml](metadrive/shaders/terrain_effect.yaml)
- [metadrive/shaders/terrain_semantics.frag.glsl](metadrive/shaders/terrain_semantics.frag.glsl)
- [metadrive/tests/test_component/test_curriculum_reset.py](metadrive/tests/test_component/test_curriculum_reset.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py](metadrive/tests/test_export_record_scenario/test_export_scenario.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py](metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py)
- [metadrive/tests/vis_functionality/vis_point_cloud.py](metadrive/tests/vis_functionality/vis_point_cloud.py)
- [metadrive/tests/vis_functionality/vis_semantic_cam.py](metadrive/tests/vis_functionality/vis_semantic_cam.py)
- [metadrive/type.py](metadrive/type.py)

</details>



## Purpose and Scope

This page documents the curriculum learning system in MetaDrive's scenario-based environments. Curriculum learning enables progressive training by automatically organizing scenarios by difficulty and gradually exposing agents to harder scenarios as they improve. This feature is specific to `ScenarioEnv` and its variants (see [ScenarioEnv](#4.2) for environment details). For general scenario data management, see [Scenario Data Manager](#10.2).

## Overview

The curriculum learning system automatically structures training by:

1. **Sorting scenarios by difficulty** at environment initialization
2. **Splitting scenarios into curriculum levels** based on configuration
3. **Tracking agent performance** (success rate, route completion)
4. **Automatically advancing** to harder levels when performance thresholds are met

The system operates through three main components: `ScenarioDataManager` sorts scenarios by difficulty, `ScenarioCurriculumManager` tracks progress and controls level advancement, and `ScenarioEnv` integrates these components and logs episode outcomes.

Sources: [metadrive/envs/scenario_env.py:1-533](), [metadrive/manager/scenario_data_manager.py:1-241]()

## System Architecture

```mermaid
graph TB
    subgraph "Environment Layer"
        ScenarioEnv["ScenarioEnv"]
    end
    
    subgraph "Manager Layer"
        DataManager["ScenarioDataManager<br/>sort_scenarios()"]
        CurriculumManager["ScenarioCurriculumManager<br/>log_episode()<br/>_level_up()"]
    end
    
    subgraph "Data Layer"
        ScenarioFiles["Scenario .pkl Files"]
        SummaryFile["dataset_summary.pkl"]
    end
    
    subgraph "Difficulty Calculation"
        SDCMoving["sdc_moving_dist"]
        Curvature["Curvature<br/>from heading changes"]
        NumObjects["num_moving_objects<br/>VEHICLE type"]
        DifficultyScore["difficulty_score =<br/>sdc_dist * curvature +<br/>num_objs * weight"]
    end
    
    ScenarioEnv -->|"setup_engine()"| DataManager
    ScenarioEnv -->|"setup_engine()"| CurriculumManager
    ScenarioEnv -->|"done_function()"| CurriculumManager
    
    DataManager -->|"__init__()"| SummaryFile
    DataManager -->|"sort_scenarios()"| ScenarioFiles
    DataManager -->|"sorted by"| DifficultyScore
    
    SDCMoving --> DifficultyScore
    Curvature --> DifficultyScore
    NumObjects --> DifficultyScore
    
    CurriculumManager -->|"tracks success"| ScenarioEnv
    CurriculumManager -->|"controls access"| DataManager
```

Sources: [metadrive/envs/scenario_env.py:126-158](), [metadrive/manager/scenario_data_manager.py:11-183]()

## Configuration Parameters

The curriculum learning system is controlled through environment configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `curriculum_level` | int | 1 | Number of difficulty levels to split scenarios into. Must evenly divide `num_scenarios`. |
| `episodes_to_evaluate_curriculum` | int | None | Number of recent episodes to evaluate for level-up decision. If None, no automatic level-up occurs. |
| `target_success_rate` | float | 0.8 | Success rate threshold (0-1) required to advance to next level. |
| `num_scenarios` | int | 3 | Total number of scenarios. Must be divisible by `curriculum_level`. |
| `sequential_seed` | bool | False | Whether to use sequential scenario selection (required for multi-worker). |
| `worker_index` | int | 0 | Worker identifier for multi-worker training. |
| `num_workers` | int | 1 | Total number of parallel workers. |

**Configuration validation** ensures `num_scenarios % curriculum_level == 0` and for multi-worker setups, `(num_scenarios / curriculum_level) % num_workers == 0`.

Sources: [metadrive/envs/scenario_env.py:22-37](), [metadrive/envs/scenario_env.py:126-135]()

## Scenario Difficulty Calculation

### Difficulty Scoring Function

The `sort_scenarios()` method in `ScenarioDataManager` computes a difficulty score for each scenario based on:

```mermaid
graph LR
    Scenario["Scenario Data"] --> ExtractTrack["Extract SDC Track<br/>state['position']<br/>state['valid']"]
    ExtractTrack --> CalcCurvature["Calculate Curvature<br/>arctan2(dy, dx)<br/>sum(abs(heading_diff))"]
    ExtractTrack --> CalcDistance["Calculate Moving Distance<br/>sdc_moving_dist()"]
    Scenario --> CountObjects["Count Moving Objects<br/>num_moving_object(VEHICLE)"]
    
    CalcCurvature --> Score["difficulty_score =<br/>sdc_dist * curvature +<br/>num_objs * obj_weight"]
    CalcDistance --> Score
    CountObjects --> Score
    
    Score --> SortedList["Sorted scenario_lookup"]
```

**Implementation details:**
- **Curvature**: Computed from heading angle changes along the SDC's valid trajectory. Heading differences are normalized by π and summed, with +1 added as baseline.
- **Moving distance**: Obtained via `SD.sdc_moving_dist()` which calculates the trajectory length of the SDC.
- **Moving objects**: Counts only `MetaDriveType.VEHICLE` objects with `moving_distance > 1m`.
- **Object weight**: Currently set to 0 in the implementation, making distance and curvature the primary factors.

The scenarios are sorted in ascending order of difficulty, with the `summary_lookup` list reordered accordingly.

Sources: [metadrive/manager/scenario_data_manager.py:113-151](), [metadrive/scenario/scenario_description.py:511-533]()

### Difficulty Score Storage

```mermaid
graph TD
    SortProcess["sort_scenarios() Process"]
    SortProcess --> ScenarioDict["scenario_difficulty dict<br/>{scenario_id: score}"]
    SortProcess --> LookupList["summary_lookup list<br/>[sorted scenario IDs]"]
    SortProcess --> CachedScenarios["_scenarios dict<br/>{index: ScenarioDescription}"]
    
    Query["Query current difficulty"] --> CurrentScenario["engine.global_random_seed"]
    CurrentScenario --> ScenarioDict
    ScenarioDict --> DifficultyValue["current_scenario_difficulty"]
```

The `scenario_difficulty` dictionary maps scenario IDs to their computed difficulty scores. The `_scenarios` dictionary caches loaded scenario objects to avoid repeated file I/O during sorting.

Sources: [metadrive/manager/scenario_data_manager.py:147-159]()

## Curriculum Level Management

### Level Structure

When `curriculum_level > 1`, scenarios are divided into equal-sized groups:

```mermaid
graph TB
    subgraph "All Scenarios (num_scenarios)"
        Level0["Level 0<br/>Easiest Scenarios<br/>indices: 0 to n/L-1"]
        Level1["Level 1<br/>indices: n/L to 2n/L-1"]
        Level2["Level 2<br/>indices: 2n/L to 3n/L-1"]
        LevelMax["Level L-1<br/>Hardest Scenarios<br/>indices: (L-1)n/L to n-1"]
    end
    
    StartTraining["Training Starts"] --> Level0
    Level0 -->|"success_rate >= target"| Level1
    Level1 -->|"success_rate >= target"| Level2
    Level2 -->|"success_rate >= target"| LevelMax
    
    LevelMax -.->|"stays at"| LevelMax
```

**Key properties:**
- Each level contains `num_scenarios / curriculum_level` scenarios
- Agent starts at level 0 (easiest scenarios)
- Scenarios within a level are accessed sequentially if `sequential_seed=True`
- Maximum level is `curriculum_level - 1`

Sources: [metadrive/envs/scenario_env.py:126-135]()

### Level-Up Mechanism

```mermaid
sequenceDiagram
    participant Env as ScenarioEnv
    participant CM as ScenarioCurriculumManager
    participant DM as ScenarioDataManager
    
    Env->>Env: step()
    Env->>Env: done_function()
    Env->>CM: log_episode(success, route_completion)
    CM->>CM: Store in episode_history
    CM->>CM: Check len(history) >= episodes_to_evaluate
    
    alt Should Evaluate
        CM->>CM: Calculate current_success_rate
        CM->>CM: Check success_rate >= target_success_rate
        
        alt Should Level Up
            CM->>CM: _level_up()
            CM->>CM: current_level += 1
            CM->>CM: Clear episode_history
            CM->>DM: Update accessible scenario range
        end
    end
    
    Env->>Env: reset()
    Env->>DM: get_scenario(seed)
    DM->>DM: Check seed in current_level range
    DM-->>Env: Return scenario
```

**Success criteria:**
- Success is defined by `TerminationState.SUCCESS` in `done_function()`
- Route completion must be > 0.95 or trajectory length < 2m
- Both success flag and route completion value are logged

**Evaluation window:**
- Uses a rolling window of size `episodes_to_evaluate_curriculum`
- Computes average success rate over this window
- Level-up occurs when average exceeds `target_success_rate`

Sources: [metadrive/envs/scenario_env.py:159-224](), [metadrive/envs/scenario_env.py:367-374]()

## Episode Logging and Tracking

### Data Flow in Episode Termination

```mermaid
graph LR
    Vehicle["BaseVehicle State"] --> DoneFunc["done_function(vehicle_id)"]
    DoneFunc --> CheckSuccess["Check Success<br/>route_completion > 0.95"]
    DoneFunc --> CheckCrash["Check Crashes<br/>vehicle/object/human"]
    DoneFunc --> CheckOOR["Check Out of Road<br/>lateral_dist > threshold"]
    DoneFunc --> CheckMaxStep["Check Max Steps<br/>episode_lengths >= horizon"]
    
    CheckSuccess --> DoneInfo["done_info dict"]
    CheckCrash --> DoneInfo
    CheckOOR --> DoneInfo
    CheckMaxStep --> DoneInfo
    
    DoneInfo --> LogEpisode["curriculum_manager.log_episode(<br/>success, route_completion)"]
    
    LogEpisode --> StepInfo["step_info dict<br/>curriculum_level<br/>curriculum_success<br/>curriculum_route_completion"]
```

The `done_function()` constructs a comprehensive `done_info` dictionary containing all termination states, then logs the success status and route completion to the curriculum manager. This information is also added to the step info returned by `reward_function()`.

Sources: [metadrive/envs/scenario_env.py:159-224](), [metadrive/envs/scenario_env.py:247-323]()

### Curriculum Metrics in Step Info

The `reward_function()` adds curriculum-related metrics to `step_info`:

| Key | Type | Description |
|-----|------|-------------|
| `curriculum_level` | int | Current curriculum level (0 to curriculum_level-1) |
| `scenario_difficulty` | float | Difficulty score of current scenario |
| `curriculum_success` | float | Recent success rate from curriculum manager |
| `curriculum_route_completion` | float | Average route completion from curriculum manager |
| `scenario_index` | int | Current scenario index (seed) |

These metrics enable monitoring training progress and curriculum status.

Sources: [metadrive/envs/scenario_env.py:311-317]()

## Multi-Worker Support

### Worker Scenario Distribution

When using multiple workers (`num_workers > 1`), each worker accesses a subset of scenarios within each level:

```mermaid
graph TB
    subgraph "Level 0: Scenarios 0-7 (8 scenarios, 2 workers)"
        W0L0["Worker 0<br/>Accesses: 0, 2, 4, 6"]
        W1L0["Worker 1<br/>Accesses: 1, 3, 5, 7"]
    end
    
    subgraph "Level 1: Scenarios 8-15"
        W0L1["Worker 0<br/>Accesses: 8, 10, 12, 14"]
        W1L1["Worker 1<br/>Accesses: 9, 11, 13, 15"]
    end
    
    W0L0 -->|"level up"| W0L1
    W1L0 -->|"level up"| W1L1
```

**Implementation details:**
- `available_scenario_indices` returns indices with offset `worker_index` and stride `num_workers`
- Formula: `range(start_index + worker_index, start_index + num_scenarios, num_workers)`
- `sequential_seed=True` is required for multi-worker consistency
- Each worker tracks its own curriculum progress independently

**Data coverage calculation:**
- `data_coverage` property accounts for multi-worker sampling
- Formula: `sum(coverage) / len(coverage) * num_workers`
- Coverage is 1 if scenario accessed, 0 otherwise

Sources: [metadrive/envs/scenario_env.py:129-135](), [metadrive/manager/scenario_data_manager.py:57-65](), [metadrive/manager/scenario_data_manager.py:169-171]()

### Multi-Worker Validation

```mermaid
graph TD
    Init["ScenarioEnv.__init__()"]
    
    Init --> CheckLevel{"curriculum_level > 1?"}
    CheckLevel -->|Yes| ValidateLevel["Assert:<br/>num_scenarios %<br/>curriculum_level == 0"]
    ValidateLevel --> CheckWorkers{"num_workers > 1?"}
    
    CheckWorkers -->|Yes| ValidateWorkers["Assert:<br/>(num_scenarios / curriculum_level)<br/>% num_workers == 0"]
    ValidateWorkers --> RequireSequential["Assert:<br/>sequential_seed == True"]
    
    CheckWorkers -->|No| Continue["Continue"]
    CheckLevel -->|No| Continue
    RequireSequential --> Continue
```

These validation checks ensure scenarios can be evenly distributed across workers and levels without gaps or overlaps.

Sources: [metadrive/envs/scenario_env.py:126-135]()

## Usage Examples

### Basic Curriculum Setup

```python
from metadrive.envs.scenario_env import ScenarioEnv

env = ScenarioEnv({
    "data_directory": "/path/to/scenarios",
    "num_scenarios": 30,
    "curriculum_level": 5,  # Split into 5 levels (6 scenarios each)
    "episodes_to_evaluate_curriculum": 10,  # Evaluate every 10 episodes
    "target_success_rate": 0.8,  # Advance when 80% success
    "sequential_seed": True
})
```

### Multi-Worker Configuration

```python
# Worker 0 configuration
env_worker_0 = ScenarioEnv({
    "num_scenarios": 20,
    "curriculum_level": 2,  # 10 scenarios per level
    "worker_index": 0,
    "num_workers": 2,
    "sequential_seed": True,
    "episodes_to_evaluate_curriculum": 5
})

# Worker 1 configuration
env_worker_1 = ScenarioEnv({
    "num_scenarios": 20,
    "curriculum_level": 2,
    "worker_index": 1,
    "num_workers": 2,
    "sequential_seed": True,
    "episodes_to_evaluate_curriculum": 5
})
```

### Monitoring Curriculum Progress

```python
env = ScenarioEnv({...})
obs, info = env.reset()

for step in range(1000):
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Access curriculum metrics
    current_level = info["curriculum_level"]
    success_rate = info["curriculum_success"]
    difficulty = info["scenario_difficulty"]
    
    if terminated or truncated:
        print(f"Level: {current_level}, Success Rate: {success_rate:.2f}")
        obs, info = env.reset()
```

Sources: [metadrive/envs/scenario_env.py:22-104](), [metadrive/tests/test_component/test_curriculum_reset.py:1-148]()

## Implementation Details

### Scenario Access Control

The curriculum manager controls which scenarios are accessible at the current level through the seed validation in `ScenarioDataManager`:

```mermaid
graph TD
    GetScenario["get_scenario(i)"] --> CheckAvailable{"i in available_<br/>scenario_indices?"}
    CheckAvailable -->|No| RaiseError["Raise AssertionError:<br/>'scenario index exceeds range'"]
    CheckAvailable -->|Yes| CheckCache{"i in _scenarios<br/>cache?"}
    
    CheckCache -->|Yes| ReturnCached["Return cached<br/>ScenarioDescription"]
    CheckCache -->|No| LoadFile["Load from<br/>summary_lookup[i]"]
    LoadFile --> Centralize["centralize_to_ego_car_<br/>initial_position()"]
    Centralize --> Cache["Store in _scenarios"]
    Cache --> UpdateCoverage["coverage[i] = 1"]
    UpdateCoverage --> Return["Return scenario"]
```

The `available_scenario_indices` property dynamically computes accessible indices based on `current_level`, `worker_index`, and `num_workers`.

Sources: [metadrive/manager/scenario_data_manager.py:57-97]()

### Memory Management

```mermaid
graph LR
    StoreData{"store_data<br/>config?"}
    StoreData -->|True| KeepAll["Keep all scenarios<br/>in _scenarios dict"]
    StoreData -->|False| ClearEach["Clear _scenarios<br/>after each episode"]
    
    KeepAll --> HighMemory["Higher memory usage<br/>Faster access"]
    ClearEach --> LowMemory["Lower memory usage<br/>Slower access"]
    
    BeforeReset["before_reset()"] --> CheckStore{"store_data?"}
    CheckStore -->|False| AssertSize["Assert len(_scenarios) <= 1"]
    AssertSize --> ClearDict["_scenarios = {}"]
```

The `store_data` configuration parameter controls whether scenarios are cached across episodes. When disabled, the manager clears the cache in `before_reset()` to limit memory usage.

Sources: [metadrive/manager/scenario_data_manager.py:20-83]()

---

# Page: Scenario Export and Recording

# Scenario Export and Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [documentation/source/figs/scenarionet.png](documentation/source/figs/scenarionet.png)
- [documentation/source/scenario_description.ipynb](documentation/source/scenario_description.ipynb)
- [metadrive/examples/read_and_visualize_scenario_description.py](metadrive/examples/read_and_visualize_scenario_description.py)
- [metadrive/manager/base_manager.py](metadrive/manager/base_manager.py)
- [metadrive/manager/scenario_data_manager.py](metadrive/manager/scenario_data_manager.py)
- [metadrive/policy/base_policy.py](metadrive/policy/base_policy.py)
- [metadrive/scenario/scenario_description.py](metadrive/scenario/scenario_description.py)
- [metadrive/scenario/utils.py](metadrive/scenario/utils.py)
- [metadrive/tests/test_component/test_curriculum_reset.py](metadrive/tests/test_component/test_curriculum_reset.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py](metadrive/tests/test_export_record_scenario/test_export_scenario.py)
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py](metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py)
- [metadrive/type.py](metadrive/type.py)

</details>



This document describes how to export scenarios from MetaDrive simulations and save them in the unified `ScenarioDescription` format. This functionality enables:
- Converting procedurally generated scenarios to replayable datasets
- Creating custom scenario datasets from simulation runs
- Validating scenario round-trip consistency (export → save → load → re-export)
- Sharing scenarios across different environments

For information about the `ScenarioDescription` format itself, see page 10.1. For loading and managing scenario datasets, see page 10.2.

## Overview

The scenario export pipeline consists of three main stages:

1. **Export from Simulation**: Using `env.export_scenarios()` to run episodes and capture their data
2. **Conversion to ScenarioDescription**: Using `convert_recorded_scenario_exported()` to transform internal recording format into the unified scenario format
3. **Dataset Persistence**: Using `save_dataset()` to write scenarios to disk with proper metadata files

```mermaid
flowchart LR
    subgraph "1. Simulation"
        ENV["BaseEnv"]
        POLICY["Policy"]
        RM["RecordManager"]
    end
    
    subgraph "2. Conversion"
        CONV["convert_recorded_scenario_exported()"]
        SD["ScenarioDescription"]
    end
    
    subgraph "3. Persistence"
        SAVE["save_dataset()"]
        FILES["dataset_summary.pkl<br/>dataset_mapping.pkl<br/>sd_*.pkl"]
    end
    
    ENV -->|"export_scenarios()"| RM
    POLICY --> ENV
    RM -->|"record_episode data"| CONV
    CONV --> SD
    SD --> SAVE
    SAVE --> FILES
```

**Diagram: Scenario Export Pipeline**

Sources:
- [metadrive/scenario/utils.py:110-348]()
- [metadrive/scenario/utils.py:463-481]()

## Exporting Scenarios from Environments

### The `export_scenarios()` Method

All MetaDrive environments inherit the `export_scenarios()` method from `BaseEnv`, which runs episodes with a given policy and returns the captured scenarios.

**Method Signature:**
```python
def export_scenarios(
    self,
    policy,
    scenario_index=None,
    max_steps=None,
    render_topdown=False,
    return_done_info=False,
    verbose=False
)
```

**Parameters:**
- `policy`: A callable that takes observation and returns action
- `scenario_index`: List of scenario indices to export (if None, exports all available)
- `max_steps`: Maximum steps per episode
- `render_topdown`: Whether to render top-down view during export
- `return_done_info`: Whether to return termination info
- `verbose`: Whether to print progress

**Returns:**
- `scenarios`: Dict mapping scenario index to `ScenarioDescription` object
- `done_info` (optional): Dict mapping scenario index to termination info

```mermaid
sequenceDiagram
    participant User
    participant ENV["BaseEnv"]
    participant RM["RecordManager"]
    participant CONV["convert_recorded_scenario_exported()"]
    
    User->>ENV: "export_scenarios(policy, scenario_index=[0,1,2])"
    
    loop "For each scenario"
        ENV->>ENV: "reset(seed=scenario_idx)"
        ENV->>RM: "Enable recording"
        
        loop "Until done"
            ENV->>ENV: "step(policy(obs))"
            RM->>RM: "Record state"
        end
        
        ENV->>RM: "get_episode_metadata()"
        RM-->>ENV: "record_episode data"
        ENV->>CONV: "convert_recorded_scenario_exported(record_episode)"
        CONV-->>ENV: "ScenarioDescription"
    end
    
    ENV-->>User: "scenarios dict"
```

**Diagram: Export Scenarios Flow**

Sources:
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:22-56]()
- [metadrive/scenario/utils.py:110-348]()

### Example: Exporting from MetaDriveEnv

```python
from metadrive.envs.metadrive_env import MetaDriveEnv
from metadrive.policy.idm_policy import IDMPolicy

env = MetaDriveEnv(dict(
    start_seed=0,
    num_scenarios=3,
    agent_policy=IDMPolicy
))

policy = lambda obs: [0, 1]  # Simple forward policy

try:
    scenarios, done_info = env.export_scenarios(
        policy,
        scenario_index=[0, 1, 2],
        return_done_info=True
    )
    
    # scenarios is a dict: {0: ScenarioDescription, 1: ScenarioDescription, ...}
    print(f"Exported {len(scenarios)} scenarios")
    
finally:
    env.close()
```

Sources:
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:22-56]()
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py:12-49]()

### Example: Exporting from ScenarioEnv

You can also export from `ScenarioEnv`, which is useful for re-exporting scenarios with different policies:

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.policy.replay_policy import ReplayEgoCarPolicy
from metadrive.engine.asset_loader import AssetLoader

env = ScenarioEnv(dict(
    agent_policy=ReplayEgoCarPolicy,
    data_directory=AssetLoader.file_path("waymo", unix_style=False),
    num_scenarios=3
))

policy = lambda obs: [0, 1]

try:
    scenarios, done_info = env.export_scenarios(
        policy,
        scenario_index=[0, 1, 2],
        return_done_info=True
    )
finally:
    env.close()
```

Sources:
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:187-236]()
- [metadrive/tests/test_export_record_scenario/test_export_scenario.py:51-98]()

## Converting Internal Recording to ScenarioDescription

### The `convert_recorded_scenario_exported()` Function

After `export_scenarios()` captures the internal recording data, the `convert_recorded_scenario_exported()` function transforms it into the unified `ScenarioDescription` format.

**Function Signature:**
```python
def convert_recorded_scenario_exported(
    record_episode,
    scenario_log_interval=0.1,
    to_dict=True
)
```

**Parameters:**
- `record_episode`: The internal recording data from `RecordManager.get_episode_metadata()`
- `scenario_log_interval`: Time interval between timesteps (default 0.1s)
- `to_dict`: Whether to return a dict or `ScenarioDescription` object

**Returns:** A `ScenarioDescription` object (or dict if `to_dict=True`)

```mermaid
flowchart TD
    RE["record_episode<br/>(Internal Format)"]
    
    subgraph "Conversion Process"
        MI["Extract map_data,<br/>metadata, frames"]
        TR["Build tracks dict<br/>from step_info"]
        DM["Build dynamic_map_states<br/>from traffic lights"]
        META["Build metadata dict<br/>(ts, coordinate, sdc_id)"]
        VAL["Validate with<br/>ScenarioDescription.sanity_check()"]
    end
    
    SD["ScenarioDescription"]
    
    RE --> MI
    MI --> TR
    MI --> DM
    MI --> META
    TR --> VAL
    DM --> VAL
    META --> VAL
    VAL --> SD
```

**Diagram: Conversion Process**

### Key Transformations

The conversion process performs several important transformations:

| Internal Recording | ScenarioDescription |
|-------------------|---------------------|
| `frame[i].step_info[obj_id]` | `tracks[obj_id]['state'][key][i]` |
| Object class type | `MetaDriveType` string |
| Manager info | Metadata fields |
| Policy spawn info | `metadata['policy_spawn_info']` |
| Agent-object mappings | `metadata['agent_to_object']`, `metadata['object_to_agent']` |

**Example Track Structure:**
```python
tracks[obj_id] = {
    "type": "VEHICLE",  # MetaDriveType string
    "state": {
        "position": np.array([[x, y, z], ...]),  # shape (T, 3)
        "heading": np.array([theta, ...]),       # shape (T,)
        "velocity": np.array([[vx, vy], ...]),   # shape (T, 2)
        "valid": np.array([1, 1, 0, ...]),       # shape (T,)
        # Optional: throttle_brake, steering, size, etc.
    },
    "metadata": {
        "type": "VEHICLE",
        "track_length": T,
        "object_id": obj_id,
        "agent_name": "default_agent",  # if object is an agent
        "policy_spawn_info": {...}      # if object has policy
    }
}
```

Sources:
- [metadrive/scenario/utils.py:110-348]()
- [metadrive/scenario/utils.py:169-333]()

### Type Conversion

The function converts from internal object classes to `MetaDriveType` strings:

```python
# From metadrive/scenario/utils.py:53-68
def get_type_from_class(obj_class):
    if issubclass(obj_class, BaseVehicle):
        return MetaDriveType.VEHICLE
    elif issubclass(obj_class, Pedestrian):
        return MetaDriveType.PEDESTRIAN
    elif issubclass(obj_class, Cyclist):
        return MetaDriveType.CYCLIST
    elif issubclass(obj_class, BaseTrafficLight):
        return MetaDriveType.TRAFFIC_LIGHT
    # ... etc
```

Sources:
- [metadrive/scenario/utils.py:53-68]()
- [metadrive/scenario/utils.py:210-242]()

## Saving Datasets to Disk

### The `save_dataset()` Function

Once scenarios are exported, use `save_dataset()` to write them to disk in the standard format.

**Function Signature:**
```python
def save_dataset(
    scenario_list,
    dataset_name,
    dataset_version,
    dataset_dir
)
```

**Parameters:**
- `scenario_list`: List of `ScenarioDescription` objects
- `dataset_name`: Name of the dataset (e.g., "waymo", "nuscenes")
- `dataset_version`: Version string (e.g., "v0", "v1.0")
- `dataset_dir`: Directory path to save the dataset

**Creates:**
- `dataset_summary.pkl`: Metadata summary for all scenarios
- `dataset_mapping.pkl`: Mapping from scenario IDs to file paths
- `sd_{dataset}_{version}_{scenario_id}.pkl`: Individual scenario files

```mermaid
flowchart TD
    SL["scenario_list<br/>(List of ScenarioDescription)"]
    
    subgraph "save_dataset()"
        ESM["extract_dataset_summary_and_mapping()"]
        UPDATE["ScenarioDescription.update_summaries()"]
        VALID["ScenarioDescription.sanity_check()"]
        
        subgraph "Write Files"
            WS["Write scenario .pkl files"]
            WSU["Write dataset_summary.pkl"]
            WM["Write dataset_mapping.pkl"]
        end
    end
    
    OUTPUT["Dataset Directory<br/>dataset_summary.pkl<br/>dataset_mapping.pkl<br/>sd_*.pkl files"]
    
    SL --> ESM
    ESM --> UPDATE
    UPDATE --> VALID
    VALID --> WS
    VALID --> WSU
    VALID --> WM
    WS --> OUTPUT
    WSU --> OUTPUT
    WM --> OUTPUT
```

**Diagram: save_dataset() Process**

### File Naming Convention

Individual scenario files follow the naming pattern:
```
sd_{dataset_name}_{dataset_version}_{scenario_id}.pkl
```

For example:
```
sd_waymo_v0_2a1e44d405a6833f.pkl
sd_nuscenes_v1_scene-0001.pkl
sd_metadrive_v0_SCS-0.pkl
```

The naming is generated by `ScenarioDescription.get_export_file_name()`:

Sources:
- [metadrive/scenario/scenario_description.py:386-388]()
- [metadrive/scenario/utils.py:463-481]()

### Example: Saving Exported Scenarios

```python
from metadrive.scenario.utils import save_dataset
import pathlib

# After exporting scenarios
scenarios = env.export_scenarios(policy, scenario_index=[0, 1, 2])

# Save to disk
dataset_dir = pathlib.Path("./my_dataset")
save_dataset(
    scenario_list=list(scenarios.values()),
    dataset_name="custom",
    dataset_version="v0",
    dataset_dir=dataset_dir
)

# Files created:
# ./my_dataset/dataset_summary.pkl
# ./my_dataset/dataset_mapping.pkl
# ./my_dataset/sd_custom_v0_SCS-0.pkl
# ./my_dataset/sd_custom_v0_SCS-1.pkl
# ./my_dataset/sd_custom_v0_SCS-2.pkl
```

Sources:
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:29-36]()
- [metadrive/scenario/utils.py:463-481]()

### Dataset Summary Structure

The `dataset_summary.pkl` file contains metadata for each scenario, enabling efficient scenario filtering without loading full scenario data:

```python
{
    "sd_custom_v0_SCS-0.pkl": {
        "coordinate": "metadrive",
        "metadrive_processed": True,
        "sdc_id": "172",
        "dataset": "metadrive",
        "scenario_id": "SCS-0",
        "object_summary": {
            "172": {
                "type": "VEHICLE",
                "object_id": "172",
                "track_length": 200,
                "moving_distance": 150.5,
                "valid_length": 200
            },
            # ... other objects
        },
        "number_summary": {
            "num_objects": 15,
            "num_moving_objects": 8,
            "object_types": {"VEHICLE", "PEDESTRIAN"},
            "num_objects_each_type": {"VEHICLE": 12, "PEDESTRIAN": 3},
            # ... more stats
        }
    },
    # ... more scenarios
}
```

Sources:
- [metadrive/scenario/scenario_description.py:425-509]()
- [metadrive/scenario/utils.py:426-460]()

## Round-Trip Testing and Validation

### The `assert_scenario_equal()` Function

The `assert_scenario_equal()` function validates that two scenarios are equivalent, which is crucial for round-trip testing (export → save → load → re-export → compare).

**Function Signature:**
```python
def assert_scenario_equal(
    scenarios1,
    scenarios2,
    only_compare_sdc=False,
    check_self_type=True
)
```

**Parameters:**
- `scenarios1`, `scenarios2`: Dicts mapping scenario IDs to `ScenarioDescription` objects
- `only_compare_sdc`: If True, only compare the self-driving car trajectory
- `check_self_type`: Verify both inputs are native Python dicts

**Comparison Criteria:**

The function checks equality of:

| Component | Checks |
|-----------|--------|
| **Scenario Keys** | Both dicts have same scenario IDs |
| **Scenario Length** | `scenarios1[id][LENGTH] >= scenarios2[id][LENGTH]` |
| **Track State** | Position, heading, velocity arrays match within tolerance |
| **Object Types** | All object types match |
| **Map Features** | All map features match (polylines, types) |
| **Dynamic Map States** | Traffic light states match |

**Tolerances:**
- Position: ±0.001 m (3 decimal places)
- Heading: ±0.0001 rad (3 decimal places)
- Velocity: ±0.1 m/s (1 decimal place)
- Length ratio: At least 80% of original length

```mermaid
flowchart TD
    S1["scenarios1"]
    S2["scenarios2"]
    
    subgraph "assert_scenario_equal()"
        CHK_KEYS["Check scenario IDs match"]
        CHK_LEN["Check scenario lengths"]
        
        subgraph "For each scenario"
            CHK_SDC["Compare SDC track"]
            CHK_ALL["Compare all tracks"]
            CHK_MAP["Compare map features"]
            CHK_DYN["Compare dynamic_map_states"]
        end
        
        PASS["Assertion passes"]
        FAIL["Assertion fails<br/>(raises error)"]
    end
    
    S1 --> CHK_KEYS
    S2 --> CHK_KEYS
    CHK_KEYS --> CHK_LEN
    CHK_LEN --> CHK_SDC
    CHK_LEN --> CHK_ALL
    CHK_SDC --> CHK_MAP
    CHK_ALL --> CHK_MAP
    CHK_MAP --> CHK_DYN
    CHK_DYN --> PASS
    CHK_DYN --> FAIL
```

**Diagram: assert_scenario_equal() Validation Flow**

Sources:
- [metadrive/scenario/utils.py:489-634]()

### Round-Trip Testing Pattern

A typical round-trip test validates that scenarios can be exported, saved, loaded, and re-exported without loss of information:

```python
# 1. Export from original environment
env1 = MetaDriveEnv(dict(start_seed=0, num_scenarios=3))
scenarios1, _ = env1.export_scenarios(policy, scenario_index=[0, 1, 2])
env1.close()

# 2. Save to disk
save_dataset(
    scenario_list=list(scenarios1.values()),
    dataset_name="test",
    dataset_version="v0",
    dataset_dir="./test_dataset"
)

# 3. Load from disk and re-export
env2 = ScenarioEnv(dict(
    agent_policy=ReplayEgoCarPolicy,
    data_directory="./test_dataset",
    num_scenarios=3,
    force_reuse_object_name=True,
    vehicle_config=dict(no_wheel_friction=True)
))
scenarios2, _ = env2.export_scenarios(
    policy,
    scenario_index=[0, 1, 2]
)
env2.close()

# 4. Compare
assert_scenario_equal(scenarios1, scenarios2, only_compare_sdc=False)
```

Sources:
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:58-116]()
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:119-184]()

## Complete Export and Validation Workflow

### Full Example: MetaDriveEnv → Dataset → ScenarioEnv

This example demonstrates the complete workflow of exporting scenarios from `MetaDriveEnv`, saving them as a dataset, and loading them back in `ScenarioEnv`:

```python
import pathlib
from metadrive.envs.metadrive_env import MetaDriveEnv
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.policy.idm_policy import IDMPolicy
from metadrive.policy.replay_policy import ReplayEgoCarPolicy
from metadrive.scenario.utils import save_dataset, assert_scenario_equal

# Step 1: Export from MetaDriveEnv
env = MetaDriveEnv(dict(
    start_seed=0,
    map="SCS",  # Simple map
    num_scenarios=5,
    agent_policy=IDMPolicy
))

policy = lambda obs: [0, 1]

scenarios, done_info = env.export_scenarios(
    policy,
    scenario_index=[0, 1, 2, 3, 4]
)
env.close()

# Step 2: Save to disk
dataset_dir = pathlib.Path("./exported_dataset")
save_dataset(
    scenario_list=list(scenarios.values()),
    dataset_name="metadrive_export",
    dataset_version="v0",
    dataset_dir=dataset_dir
)

# Step 3: Load and replay
env = ScenarioEnv(dict(
    agent_policy=ReplayEgoCarPolicy,
    data_directory=dataset_dir,
    num_scenarios=5,
    force_reuse_object_name=True,  # Important for consistency
    vehicle_config=dict(no_wheel_friction=True)  # Disable friction for exact replay
))

scenarios_restored, done_info = env.export_scenarios(
    policy,
    scenario_index=[0, 1, 2, 3, 4],
    return_done_info=True
)
env.close()

# Step 4: Validate
assert_scenario_equal(scenarios, scenarios_restored, only_compare_sdc=False)
print("Round-trip test passed!")
```

Sources:
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:58-116]()

### Comparing with Original Dataset

When exporting from `ScenarioEnv`, you can compare the exported scenarios with the original dataset to verify consistency:

```python
from metadrive.engine.asset_loader import AssetLoader
from metadrive.scenario.utils import read_dataset_summary
import pickle
import numpy as np

# Export from Waymo dataset
env = ScenarioEnv(dict(
    agent_policy=ReplayEgoCarPolicy,
    data_directory=AssetLoader.file_path("waymo", unix_style=False),
    num_scenarios=3
))

scenarios_exported = env.export_scenarios(
    lambda obs: [0, 1],
    scenario_index=[0, 1, 2]
)
env.close()

# Compare with original
_, _, mapping = read_dataset_summary(
    AssetLoader.file_path("waymo", unix_style=False)
)

for index, scenario_exported in scenarios_exported.items():
    file_name = env.engine.data_manager.summary_lookup[index]
    file_path = AssetLoader.file_path("waymo", mapping[file_name], file_name, unix_style=False)
    
    with open(file_path, "rb") as f:
        scenario_original = pickle.load(f)
    
    # Compare positions
    for obj_id, track in scenario_exported["tracks"].items():
        original_id = track["metadata"]["original_id"]
        pos_exported = track["state"]["position"]
        pos_original = scenario_original["tracks"][original_id]["state"]["position"]
        
        # Positions should match within tolerance
        np.testing.assert_almost_equal(
            pos_exported[..., :2],
            pos_original[:len(pos_exported), :2],
            decimal=3
        )
```

Sources:
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:290-376]()
- [metadrive/tests/test_export_record_scenario/test_export_scenario_consistency_test.py:378-402]()

## Key Functions Reference

| Function | Module | Purpose |
|----------|--------|---------|
| `env.export_scenarios()` | `BaseEnv` | Exports scenarios from running environment |
| `convert_recorded_scenario_exported()` | `metadrive.scenario.utils` | Converts internal recording to `ScenarioDescription` |
| `save_dataset()` | `metadrive.scenario.utils` | Saves scenario list to disk with metadata |
| `assert_scenario_equal()` | `metadrive.scenario.utils` | Validates equality of two scenario dicts |
| `read_dataset_summary()` | `metadrive.scenario.utils` | Reads dataset metadata without loading scenarios |
| `read_scenario_data()` | `metadrive.scenario.utils` | Loads a single scenario file |
| `ScenarioDescription.sanity_check()` | `metadrive.scenario.scenario_description` | Validates scenario structure |
| `ScenarioDescription.update_summaries()` | `metadrive.scenario.scenario_description` | Computes object and number summaries |

Sources:
- [metadrive/scenario/utils.py:110-348]()
- [metadrive/scenario/utils.py:463-481]()
- [metadrive/scenario/utils.py:489-634]()
- [metadrive/scenario/utils.py:371-423]()
- [metadrive/scenario/scenario_description.py:200-258]()
- [metadrive/scenario/scenario_description.py:425-445]()

## Typical Usage Example

To record an episode:

1. Set the recording flag in the environment configuration:
   ```python
   env_config = {
       "record_episode": True,
       # other configuration options
   }
   env = MetaDriveEnv(env_config)
   ```

2. Run the simulation normally
3. Retrieve the recorded data:
   ```python
   recorded_data = env.engine.record_manager.get_episode_metadata()
   ```

To replay a recorded episode:

1. Configure the environment for replay:
   ```python
   replay_config = {
       "replay_data": recorded_data,
       "agent_policy": ReplayEgoCarPolicy,
       # other configuration options
   }
   env = ScenarioEnv(replay_config)
   ```

2. Run the simulation to see the replay

Sources:
- [metadrive/manager/record_manager.py:133-135]()
- [metadrive/manager/scenario_traffic_manager.py:65-66]()

## Summary

The recording and playback systems in MetaDrive provide a robust way to capture and reproduce simulations. The `RecordManager` captures comprehensive state information, while the replay policies like `ReplayTrafficParticipantPolicy` and `ReplayEgoCarPolicy` apply these states during playback. These systems are crucial for creating reproducible scenarios, debugging simulations, and validating reinforcement learning algorithms.

---

# Page: Rendering and Asset System

# Rendering and Asset System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [metadrive/component/block/base_block.py](metadrive/component/block/base_block.py)
- [metadrive/component/sensors/rgb_camera.py](metadrive/component/sensors/rgb_camera.py)
- [metadrive/component/sensors/semantic_camera.py](metadrive/component/sensors/semantic_camera.py)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/engine/core/sky_box.py](metadrive/engine/core/sky_box.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/tests/vis_functionality/vis_rgb_cam.py](metadrive/tests/vis_functionality/vis_rgb_cam.py)
- [metadrive/third_party/simplepbr/__init__.py](metadrive/third_party/simplepbr/__init__.py)
- [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl](metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl)
- [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl](metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



This document covers MetaDrive's graphics pipeline and asset management infrastructure. It explains how 3D models, textures, and shaders are downloaded, loaded, and used during rendering. For details on specific camera implementations and CUDA acceleration, see [Sensors and Observations](#6). For terrain-specific rendering, see [Terrain System](#7.3) and [Terrain Shaders](#7.4).

## Overview and Architecture

MetaDrive separates rendering assets from code to enable efficient distribution and versioning. Assets (3D models, textures, shaders) are stored in GitHub releases and downloaded on-demand. The rendering system supports multiple backends: Panda3D with SimplePBR for realistic 3D graphics, and Pygame for efficient 2D top-down views. Semantic rendering enables pixel-perfect segmentation for perception research.

```mermaid
graph TB
    subgraph "Asset Distribution"
        GithubRelease["GitHub Release<br/>MetaDrive-{VERSION}"]
        AssetsZip["assets.zip"]
    end
    
    subgraph "Asset Management"
        PullAsset["pull_asset.py<br/>download_script"]
        FileLock["FileLock<br/>assets.lock"]
        AssetLoader["AssetLoader<br/>runtime_access"]
        VersionTxt["assets/version.txt"]
    end
    
    subgraph "Runtime Loading"
        Panda3DLoader["Panda3D Loader<br/>AssetLoader.loader"]
        ModelFiles["3D Models<br/>.gltf/.bam"]
        TextureFiles["Textures<br/>.jpg/.png"]
        ShaderFiles["Shaders<br/>.glsl"]
    end
    
    subgraph "Rendering Pipeline"
        SimplePBR["SimplePBR Pipeline<br/>PBR shader"]
        SkyBox["SkyBox<br/>skybox shader"]
        Terrain["Terrain<br/>terrain shader"]
        SemanticCam["SemanticCamera<br/>tag state system"]
    end
    
    GithubRelease --> AssetsZip
    AssetsZip --> PullAsset
    PullAsset --> FileLock
    PullAsset --> VersionTxt
    
    VersionTxt --> AssetLoader
    AssetLoader --> Panda3DLoader
    
    Panda3DLoader --> ModelFiles
    Panda3DLoader --> TextureFiles
    Panda3DLoader --> ShaderFiles
    
    ShaderFiles --> SimplePBR
    ShaderFiles --> SkyBox
    ShaderFiles --> Terrain
    ShaderFiles --> SemanticCam
    
    ModelFiles --> SimplePBR
    TextureFiles --> SimplePBR
```

**Sources:** [metadrive/engine/asset_loader.py:1-151](), [metadrive/pull_asset.py:1-126](), [metadrive/version.py:1-19]()

## Asset Management

### Version Synchronization

MetaDrive enforces strict version matching between code and assets. The `VERSION` constant in [metadrive/version.py:3]() must match the version string in `assets/version.txt`. On first import, MetaDrive checks asset availability using `AssetLoader.should_update_asset()` [metadrive/engine/asset_loader.py:93-103](). If assets are missing or outdated, users must run `python -m metadrive.pull_asset`.

| Component | Location | Purpose |
|-----------|----------|---------|
| `VERSION` | [metadrive/version.py:3]() | Code version string |
| `asset_version()` | [metadrive/version.py:6-18]() | Reads assets/version.txt |
| `should_update_asset()` | [metadrive/engine/asset_loader.py:93-103]() | Checks version match + critical files |

**Sources:** [metadrive/version.py:1-19](), [metadrive/engine/asset_loader.py:93-103]()

### Download and Locking Mechanism

The `pull_asset.py` script [metadrive/pull_asset.py:1-126]() downloads assets from GitHub releases using the URL pattern:
```
https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{VERSION}/assets.zip
```

**Locking Protocol:**
```mermaid
sequenceDiagram
    participant P1 as "Process 1"
    participant Lock as "assets.lock"
    participant P2 as "Process 2"
    participant GH as "GitHub Release"
    participant FS as "File System"
    
    P1->>Lock: acquire(timeout=1s)
    Lock-->>P1: acquired
    P2->>Lock: acquire(timeout=1s)
    Lock-->>P2: Timeout exception
    
    P1->>GH: download assets.zip
    GH-->>P1: assets.zip
    P1->>FS: extract to temp_assets/
    P1->>FS: move to assets/
    P1->>Lock: release
    
    P2->>P2: wait_asset_lock()
    loop "Every 10s"
        P2->>FS: check assets/version.txt exists?
        FS-->>P2: not yet...
    end
    
    FS-->>P2: version.txt exists
    P2->>P2: continue
```

The script uses `filelock.FileLock` [metadrive/pull_asset.py:73]() with a 1-second timeout. If the lock is held, other processes wait by polling for `assets/version.txt` existence [metadrive/pull_asset.py:42-53](). This prevents race conditions during parallel installations.

**Sources:** [metadrive/pull_asset.py:1-126](), [metadrive/pull_asset.py:42-53](), [metadrive/pull_asset.py:73-101]()

### AssetLoader Class

`AssetLoader` [metadrive/engine/asset_loader.py:11-151]() provides static methods for runtime asset access:

```mermaid
classDiagram
    class AssetLoader {
        +loader: Loader$ [static]
        +asset_path: Path$ [static]
        +init_loader(engine)$ 
        +get_loader()$ Loader
        +file_path(*path_string, unix_style=True)$ str
        +load_model(file_path)$ NodePath
        +should_update_asset()$ bool
        +windows_style2unix_style(win_path)$ str
    }
    
    class BaseEngine {
        +loader: Loader
        +win: GraphicsWindow
    }
    
    class PandaLoader {
        +loadModel(path) NodePath
        +loadTexture(path) Texture
    }
    
    AssetLoader --> BaseEngine: "initialized_from"
    AssetLoader --> PandaLoader: "wraps"
    
    note for AssetLoader "Static singleton pattern\nInitialized once per process"
```

**Key Methods:**

| Method | Signature | Purpose |
|--------|-----------|---------|
| `init_loader()` | [metadrive/engine/asset_loader.py:21-30]() | Stores reference to engine.loader |
| `file_path()` | [metadrive/engine/asset_loader.py:66-76]() | Resolves paths relative to assets/ |
| `load_model()` | [metadrive/engine/asset_loader.py:79-86]() | Loads .gltf/.bam models |
| `should_update_asset()` | [metadrive/engine/asset_loader.py:93-103]() | Checks version + critical files |

**Path Resolution:** On Windows, Panda3D requires Unix-style paths. `file_path()` automatically converts `C:\path\to\file` to `/c/path/to/file` [metadrive/engine/asset_loader.py:52-76]().

**Sources:** [metadrive/engine/asset_loader.py:11-151](), [metadrive/engine/asset_loader.py:21-30](), [metadrive/engine/asset_loader.py:66-76]()

## Rendering Backends

### SimplePBR Pipeline

MetaDrive uses a physically-based rendering (PBR) pipeline implemented in [metadrive/third_party/simplepbr/]() for realistic material appearance. The pipeline supports:

- **PBR Materials:** Base color, metallic, roughness, normal maps [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:22-27]()
- **Lighting:** Up to 8 dynamic lights with attenuation [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:29-36]()
- **Shadows:** Parallel-Split Shadow Maps (PSSM) [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:14-20]()
- **Tonemapping:** HDR to LDR conversion [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:1-18]()

```mermaid
graph LR
    subgraph "Shader Compilation"
        ShaderStr["_load_shader_str()<br/>load .glsl files"]
        Defines["Add Defines<br/>MAX_LIGHTS, USE_NORMAL_MAP"]
        Compile["Shader.make()<br/>compile GLSL"]
    end
    
    subgraph "Pipeline Stages"
        Scene["Scene Geometry<br/>+ Materials"]
        PBRShader["simplepbr.frag.glsl<br/>lighting + shadows"]
        HDRBuffer["HDR Render Target<br/>F_rgba16 float"]
        TonemapShader["tonemap.frag.glsl<br/>exposure correction"]
        LDROutput["Final Display<br/>8-bit RGBA"]
    end
    
    ShaderStr --> Defines
    Defines --> Compile
    Compile --> PBRShader
    Compile --> TonemapShader
    
    Scene --> PBRShader
    PBRShader --> HDRBuffer
    HDRBuffer --> TonemapShader
    TonemapShader --> LDROutput
```

**Pipeline Initialization:** [metadrive/third_party/simplepbr/__init__.py:81-145]()

The `Pipeline` class manages shader compilation and render target creation. Configuration options:

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `max_lights` | int | Maximum simultaneous lights | 8 |
| `use_normal_maps` | bool | Enable normal mapping | False |
| `use_emission_maps` | bool | Enable emissive materials | True |
| `msaa_samples` | int | Anti-aliasing samples | 4 |
| `exposure` | float | Tonemapping exposure | 1.0 |
| `enable_fog` | bool | Exponential distance fog | False |

**Sources:** [metadrive/third_party/simplepbr/__init__.py:81-318](), [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:1-270]()

### PBR Shader Details

The fragment shader [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl]() implements Cook-Torrance BRDF:

**BRDF Components:**
```
f(l, v) = diffuse + specular
diffuse = albedo / π
specular = (D * F * G) / (4 * n·l * n·v)

where:
  D = GGX microfacet distribution
  F = Schlick's Fresnel approximation  
  G = Smith GGX visibility term
```

**Shadow Mapping:** PSSM splits the view frustum into cascades [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:176-220]():

1. Determine which split contains the current pixel [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:182-190]()
2. Project pixel to light's view [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:199]()
3. Apply fixed bias to reduce acne [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:202]()
4. PCF sampling with 3x3 kernel [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:206-214]()

**Sources:** [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:1-270](), [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:92-125]()

### Tonemapping

HDR to LDR conversion [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:10-17]() uses a modified Reinhard operator:

```glsl
color *= exposure;
color = max(vec3(0.0), color - vec3(0.004));  // Black level
color = (color * (6.2 * color + 0.5)) / 
        (color * (6.2 * color + 1.7) + 0.06);  // Filmic curve
```

This provides smooth highlights and prevents oversaturation. The `exposure` parameter [metadrive/third_party/simplepbr/__init__.py:122]() controls overall brightness.

**Sources:** [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:1-18](), [metadrive/third_party/simplepbr/__init__.py:250-289]()

### Render Modes

MetaDrive supports three rendering modes controlled by `use_render` and `image_observation` config:

| Mode | Config | Window | Use Case |
|------|--------|--------|----------|
| **Onscreen** | `use_render=True` | Yes | Human visualization, manual control |
| **Offscreen** | `use_render=False`<br/>`image_observation=True` | No | Headless training with image observations |
| **None** | `use_render=False`<br/>`image_observation=False` | No | Physics-only simulation |

**Onscreen Rendering:** Creates a visible window with interactive camera control. Used by examples like [metadrive/examples/Basic_MetaDrive_Usages.ipynb:473-489]().

**Offscreen Rendering:** Creates invisible render targets (`GraphicsBuffer`) for each camera. Images are captured without displaying a window, enabling deployment on headless servers [.github/workflows/main.yml:207-210]() using `xvfb`.

**Sources:** [metadrive/examples/Basic_MetaDrive_Usages.ipynb:462-500](), [.github/workflows/main.yml:207-221]()

### SkyBox Rendering

The `SkyBox` class [metadrive/engine/core/sky_box.py:9-63]() renders a distant environment sphere:

```mermaid
graph TB
    SkyBoxModel["skybox.bam<br/>sphere model"]
    SkyBoxTex["skybox.jpg<br/>equirectangular"]
    SkyBoxShader["skybox.frag.glsl<br/>custom shader"]
    
    SkyBoxModel --> Origin["origin NodePath<br/>scale=20000"]
    SkyBoxTex --> Origin
    SkyBoxShader --> Origin
    
    Origin --> Render["render graph<br/>Z=-4400"]
    
    note["Animated rotation<br/>0.0035 degrees/frame"]
```

The skybox uses a custom shader [metadrive/engine/core/sky_box.py:43-48]() instead of SimplePBR to avoid lighting calculations. It's positioned at Z=-4400 and scaled to 20000 units [metadrive/engine/core/sky_box.py:25-52](), ensuring it appears infinitely distant. The `step()` method [metadrive/engine/core/sky_box.py:54-62]() slowly rotates it for dynamic atmosphere.

**Sources:** [metadrive/engine/core/sky_box.py:1-63](), [metadrive/engine/core/sky_box.py:16-52]()

## Semantic Rendering

### Tag State System

`SemanticCamera` [metadrive/component/sensors/semantic_camera.py:8-69]() generates pixel-perfect segmentation by assigning colors to object classes. Panda3D's tag state system applies per-material overrides:

```mermaid
graph TB
    subgraph "Object Creation"
        BaseObject["BaseObject.origin"]
        Tag["setTag('Semantic', label)"]
    end
    
    subgraph "Camera Setup"
        SemanticCam["SemanticCamera"]
        TagKey["setTagStateKey('Semantic')"]
        States["setTagState(label, RenderState)"]
    end
    
    subgraph "Per-Label States"
        Vehicle["'VEHICLE'<br/>ColorAttrib(red)"]
        Pedestrian["'PEDESTRIAN'<br/>ColorAttrib(blue)"]
        Road["'LANE'<br/>ColorAttrib(gray)"]
        Terrain["'TERRAIN'<br/>custom shader"]
    end
    
    BaseObject --> Tag
    Tag --> SemanticCam
    
    SemanticCam --> TagKey
    TagKey --> States
    
    States --> Vehicle
    States --> Pedestrian
    States --> Road
    States --> Terrain
    
    Render["Final Render<br/>each object colored by tag"]
    Vehicle --> Render
    Pedestrian --> Render
    Road --> Render
    Terrain --> Render
```

**Implementation:** [metadrive/component/sensors/semantic_camera.py:23-68]()

1. Camera registers tag key: `cam.setTagStateKey("Semantic")` [metadrive/component/sensors/semantic_camera.py:31]()
2. For each semantic class, create a `RenderState` with flat color [metadrive/component/sensors/semantic_camera.py:62-68]()
3. Register state: `cam.setTagState(label, state)` [metadrive/component/sensors/semantic_camera.py:62]()
4. Objects tag themselves during creation

**Sources:** [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/component/sensors/semantic_camera.py:23-68]()

### Semantics Enum

The `Semantics` class defines color mappings [metadrive/constants.py](). Each class has a label string and RGB color:

| Class | Label | RGB Color | Usage |
|-------|-------|-----------|-------|
| `TERRAIN` | `"TERRAIN"` | Custom shader | Procedural ground rendering |
| `VEHICLE` | `"VEHICLE"` | (128, 64, 128) | All vehicle types |
| `PEDESTRIAN` | `"PEDESTRIAN"` | (220, 20, 60) | Pedestrians, cyclists |
| `SIDEWALK` | `"SIDEWALK"` | (244, 35, 232) | Raised curbs |
| `LANE` | `"LANE"` | (128, 128, 128) | Drivable surface |
| `LINE` | `"LINE"` | (255, 255, 255) | Lane markings |
| `CROSSWALK` | `"CROSSWALK"` | (140, 140, 200) | Pedestrian crossings |

**Special Case - Terrain:** Unlike other classes which use flat colors, terrain uses `Terrain.make_render_state()` to apply a custom fragment shader `terrain_semantics.frag.glsl` [metadrive/component/sensors/semantic_camera.py:36-38](). This enables procedural semantic mapping based on heightmap features.

**Special Case - Pedestrians:** For high-fidelity pedestrian models (Synbody dataset), the shader preserves clothing/accessories by using `MaterialAttrib` instead of pure `ColorAttrib` [metadrive/component/sensors/semantic_camera.py:41-59]().

**Sources:** [metadrive/component/sensors/semantic_camera.py:32-68](), [metadrive/constants.py]()

### SemanticCamera Configuration

```mermaid
graph LR
    Config["Config<br/>sensors={<br/>'semantic_camera': (SemanticCamera, w, h)<br/>}"]
    
    Engine["BaseEngine<br/>create sensors"]
    
    Buffer["FrameBufferProperties<br/>8-bit RGBA<br/>no multisampling"]
    
    TagSetup["Tag State Setup<br/>for each Semantics class"]
    
    CamMask["CamMask.SemanticCam<br/>only sees tagged objects"]
    
    Config --> Engine
    Engine --> Buffer
    Buffer --> TagSetup
    TagSetup --> CamMask
```

**Buffer Properties:** [metadrive/component/sensors/semantic_camera.py:11-21]()
- RGBA: 8 bits per channel (no HDR needed)
- Depth: 8 bits
- Multisampling: disabled (0 samples) - preserves sharp edges
- sRGB: disabled - linear color space for exact RGB matching

Unlike `RGBCamera` which enables multisampling [metadrive/component/sensors/rgb_camera.py:46-48](), `SemanticCamera` must preserve exact pixel values for downstream processing.

**Sources:** [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/component/sensors/semantic_camera.py:11-21]()

## Shader Loading Infrastructure

### Shader File Organization

MetaDrive includes shaders from multiple sources packaged via [MANIFEST.in:1-15]():

```
metadrive/shaders/               # Core shaders
  ├── skybox.vert.glsl
  ├── skybox.frag.glsl
  ├── terrain.vert.glsl
  ├── terrain.frag.glsl
  └── terrain_semantics.frag.glsl

metadrive/third_party/simplepbr/shaders/  # PBR pipeline
  ├── simplepbr.vert.glsl
  ├── simplepbr.frag.glsl
  ├── post.vert.glsl
  └── tonemap.frag.glsl
```

**Include Pattern:** The `MANIFEST.in` [MANIFEST.in:1-15]() uses platform-specific paths:
- Unix: `recursive-include metadrive/shaders/ *`
- Windows: `recursive-include metadrive\\shaders\\ *`
- Alternative: `recursive-include metadrive\shaders\ *`

This ensures shaders are included in wheel distributions for all platforms.

**Sources:** [MANIFEST.in:1-15](), [setup.py:94]()

### Dynamic Shader Compilation

The `_load_shader_str()` function [metadrive/third_party/simplepbr/__init__.py:42-78]() loads and preprocesses GLSL:

```mermaid
sequenceDiagram
    participant Code as "Python Code"
    participant Loader as "_load_shader_str()"
    participant FS as "File System"
    participant Preprocessor as "Define Injection"
    participant Panda as "Shader.make()"
    
    Code->>Loader: shaderpath='simplepbr.frag'<br/>defines={'MAX_LIGHTS': 8}
    Loader->>FS: read simplepbr.frag.glsl
    FS-->>Loader: shader string
    
    Loader->>Preprocessor: extract #version line
    Preprocessor->>Preprocessor: insert #define MAX_LIGHTS 8
    Preprocessor-->>Loader: modified string
    
    Loader->>Panda: Shader.make(SL_GLSL, ...)
    Panda-->>Code: compiled shader
```

**Define Processing:** [metadrive/third_party/simplepbr/__init__.py:17-39]()
1. Extract `#version` directive
2. Generate `#define` lines from dict
3. Reconstruct: `[version] + [defines] + [#line 1] + [shader code]`

This enables runtime feature toggling (normal maps, emission, fog) without maintaining multiple shader files.

**Version Adaptation:** For OpenGL 3.3+, the function automatically converts GLSL 120 to 330 syntax [metadrive/third_party/simplepbr/__init__.py:70-76]():
- `varying` → `out` (vertex) or `in` (fragment)
- `attribute` → `in`

**Sources:** [metadrive/third_party/simplepbr/__init__.py:42-78](), [metadrive/third_party/simplepbr/__init__.py:17-39]()

### Material and Texture Loading

Objects load textures during block construction [metadrive/component/block/base_block.py:75-87]():

```python
# Sidewalk texture loading
self.side_texture = self.loader.loadTexture(
    AssetLoader.file_path("textures", "sidewalk", "color.png")
)
self.side_texture.setWrapU(Texture.WM_repeat)
self.side_texture.setWrapV(Texture.WM_repeat)
self.side_texture.setMinfilter(SamplerState.FT_linear_mipmap_linear)
```

**Texture Configuration:**
- **Wrap mode:** `WM_repeat` for seamless tiling [metadrive/component/block/base_block.py:79-80]()
- **Filtering:** `FT_linear_mipmap_linear` for smooth minification [metadrive/component/block/base_block.py:81]()
- **Anisotropic:** 1x (disabled) for performance [metadrive/component/block/base_block.py:82]()

**Normal Maps:** Applied via `TextureStage` [metadrive/component/block/base_block.py:239-241]():
```python
ts = TextureStage("normal")
ts.setMode(TextureStage.MNormal)
self.sidewalk_node_path.setTexture(ts, self.side_normal)
```

**Sources:** [metadrive/component/block/base_block.py:75-87](), [metadrive/component/block/base_block.py:236-243]()

## Integration with Engine

### Initialization Flow

```mermaid
sequenceDiagram
    participant User as "User Code"
    participant Env as "BaseEnv"
    participant Engine as "BaseEngine"
    participant AssetLoader as "AssetLoader"
    participant Version as "version.py"
    participant SimplePBR as "SimplePBR"
    
    User->>Env: __init__(config)
    Env->>Engine: __init__()
    
    Engine->>AssetLoader: init_loader(self)
    AssetLoader->>Version: asset_version()
    Version-->>AssetLoader: version string
    AssetLoader->>AssetLoader: check should_update_asset()
    
    alt Assets missing/outdated
        AssetLoader-->>Engine: Warning logged
        note right of Engine: User must run<br/>python -m metadrive.pull_asset
    end
    
    AssetLoader->>AssetLoader: loader = engine.loader
    
    Engine->>SimplePBR: Pipeline(render_node, window)
    SimplePBR->>SimplePBR: _recompile_pbr()
    SimplePBR->>SimplePBR: _setup_tonemapping()
    SimplePBR-->>Engine: pipeline ready
    
    Engine-->>User: environment ready
```

**Key Steps:**
1. **Asset version check:** [metadrive/engine/asset_loader.py:93-103]() verifies version match
2. **Loader initialization:** [metadrive/engine/asset_loader.py:21-30]() stores Panda3D loader reference
3. **Pipeline setup:** SimplePBR compiles shaders with current settings [metadrive/third_party/simplepbr/__init__.py:138-144]()

**Sources:** [metadrive/engine/asset_loader.py:106-124](), [metadrive/third_party/simplepbr/__init__.py:85-144]()

### Camera Registration

Cameras register during vehicle creation:

```mermaid
graph TB
    VehicleConfig["vehicle_config<br/>sensors={'rgb_camera': (RGBCamera, w, h)}"]
    
    BaseVehicle["BaseVehicle.__init__()"]
    
    CreateSensors["create_sensors()"]
    
    RGBCam["RGBCamera(w, h, engine, cuda=False)"]
    
    Buffer["_create_buffer()<br/>makeTextureBuffer()"]
    
    SetupEffect["_setup_effect()<br/>SimplePBR + tonemapping"]
    
    Register["engine.sensors[name] = camera"]
    
    VehicleConfig --> BaseVehicle
    BaseVehicle --> CreateSensors
    CreateSensors --> RGBCam
    RGBCam --> Buffer
    Buffer --> SetupEffect
    SetupEffect --> Register
```

Each camera creates its own render target and shader configuration. Multiple cameras can coexist with different settings (e.g., RGB + semantic).

**Sources:** [metadrive/component/sensors/rgb_camera.py:12-86](), [metadrive/component/sensors/semantic_camera.py:8-69]()

## Performance Considerations

### Asset Caching

Once loaded, models and textures remain in GPU memory for the simulation lifetime. Panda3D's `ModelPool` and `TexturePool` automatically deduplicate repeated loads of the same file.

### Shader Compilation

Shaders compile once during engine initialization [metadrive/third_party/simplepbr/__init__.py:138-144](). Dynamic recompilation occurs only when pipeline settings change (e.g., enabling normal maps) [metadrive/third_party/simplepbr/__init__.py:200-214]().

### Render Target Memory

Each camera allocates:
- **Color buffer:** width × height × 4 bytes (RGBA8) or 8 bytes (RGBA16F for HDR)
- **Depth buffer:** width × height × 3 bytes (24-bit depth)
- **MSAA:** Multiplies memory by sample count (typically 4x or 16x)

For offscreen training with many parallel environments, consider reducing resolution or disabling MSAA.

**Sources:** [metadrive/component/sensors/rgb_camera.py:69-85](), [metadrive/third_party/simplepbr/__init__.py:266-274]()

## Testing and CI

GitHub Actions [.github/workflows/main.yml:196-221]() tests rendering on headless Ubuntu runners using `xvfb`:

```bash
sudo apt-get -y install xvfb
sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

This creates a virtual framebuffer, enabling OpenGL rendering without a physical display. Tests verify:
- Asset downloading [.github/workflows/main.yml:96]()
- Sensor pipeline functionality [.github/workflows/main.yml:221]()
- Example notebooks with rendering [.github/workflows/main.yml:250]()

**Sources:** [.github/workflows/main.yml:196-221](), [.github/workflows/main.yml:207-221]()

---

# Page: Asset Management

# Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

Asset management in MetaDrive handles the storage, versioning, downloading, and runtime loading of 3D models, textures, shaders, and scenario data files that are too large to include in the Python package distribution. Assets are stored separately from the codebase and must be downloaded from GitHub releases and loaded at runtime.

This page covers:
- Version synchronization between code and assets
- Asset downloading via `pull_asset.py`
- Runtime asset loading via `AssetLoader`
- Cross-platform path resolution
- Asset locking mechanisms

For information about scenario data management specifically, see [Scenario Data Manager](#10.2). For rendering pipeline details, see [Rendering Backends](#11.2).

## Asset Architecture Overview

The asset management system consists of three main components: version synchronization, download management, and runtime loading.

```mermaid
graph TB
    subgraph "Version Management"
        VersionPy["version.py<br/>VERSION constant"]
        AssetVersionTxt["assets/version.txt<br/>Asset version file"]
    end
    
    subgraph "Download Pipeline"
        PullAsset["pull_asset.py<br/>Download script"]
        GitHubRelease["GitHub Releases<br/>assets.zip"]
        FileLock["assets.lock<br/>Concurrent access control"]
    end
    
    subgraph "Runtime System"
        AssetLoader["AssetLoader<br/>Static class"]
        LoaderInstance["AssetLoader.loader<br/>Panda3D Loader"]
        Engine["BaseEngine"]
    end
    
    subgraph "Asset Storage"
        Models["3D Models<br/>.gltf files"]
        Textures["Textures<br/>.jpg/.png"]
        Shaders["Shaders<br/>.glsl/.frag/.vert"]
        ScenarioData["Scenario Data<br/>Waymo/nuScenes"]
    end
    
    VersionPy -->|"Defines expected version"| PullAsset
    PullAsset -->|"Downloads if version mismatch"| GitHubRelease
    GitHubRelease -->|"Extracts to"| AssetVersionTxt
    FileLock -->|"Prevents race conditions"| PullAsset
    
    AssetVersionTxt -->|"Validates match"| AssetLoader
    Engine -->|"Initializes"| AssetLoader
    AssetLoader -->|"Creates"| LoaderInstance
    
    LoaderInstance -->|"Loads at runtime"| Models
    LoaderInstance -->|"Loads at runtime"| Textures
    LoaderInstance -->|"Loads at runtime"| Shaders
    AssetLoader -->|"Provides paths to"| ScenarioData
```

Sources: [metadrive/version.py:1-19](), [metadrive/pull_asset.py:1-126](), [metadrive/engine/asset_loader.py:1-151]()

## Version Synchronization

MetaDrive maintains strict version synchronization between the Python codebase and the assets to ensure compatibility. The `VERSION` constant in `metadrive/version.py` serves as the single source of truth.

### Version Components

| Component | File Path | Purpose |
|-----------|-----------|---------|
| `VERSION` | [metadrive/version.py:3]() | Code version constant (e.g., "0.4.3") |
| `asset_version()` | [metadrive/version.py:6-18]() | Reads version from `assets/version.txt` |
| `assets/version.txt` | Generated during release | Contains the asset bundle version |

### Version Checking

The `AssetLoader.should_update_asset()` method determines whether assets need to be downloaded:

```mermaid
graph LR
    CheckVersion["should_update_asset()"]
    CompareVersion["Compare asset_version() == VERSION"]
    CheckGrassTexture["Check grass texture exists"]
    NeedUpdate{"Need update?"}
    
    CheckVersion --> CompareVersion
    CheckVersion --> CheckGrassTexture
    CompareVersion --> NeedUpdate
    CheckGrassTexture --> NeedUpdate
    NeedUpdate -->|"Mismatch or missing files"| ReturnTrue["Return True"]
    NeedUpdate -->|"Match and files exist"| ReturnFalse["Return False"]
```

The method at [metadrive/engine/asset_loader.py:93-103]() performs two checks:
1. Version match between `asset_version()` and `VERSION`
2. Existence of critical texture files (added for backward compatibility)

Sources: [metadrive/version.py:1-19](), [metadrive/engine/asset_loader.py:93-103]()

## Asset Download System

The `pull_asset.py` script manages downloading and extracting asset bundles from GitHub releases.

### Download Process

```mermaid
graph TB
    Start["python -m metadrive.pull_asset"]
    CheckExists{"Assets exist?"}
    CheckUpdate{"--update flag?"}
    AcquireLock["Acquire filelock"]
    LockSuccess{"Lock acquired?"}
    Download["urllib.request.urlretrieve()"]
    RemoveOld["Remove existing assets/"]
    Extract["shutil.unpack_archive()"]
    Move["Move temp_assets/assets to ROOT_DIR"]
    Cleanup["Remove zip, lock, temp files"]
    Wait["wait_asset_lock()"]
    Complete["Complete"]
    
    Start --> CheckExists
    CheckExists -->|"Yes"| CheckUpdate
    CheckExists -->|"No"| AcquireLock
    CheckUpdate -->|"Yes"| AcquireLock
    CheckUpdate -->|"No"| Complete
    
    AcquireLock --> LockSuccess
    LockSuccess -->|"Yes"| Download
    LockSuccess -->|"No (Timeout)"| Wait
    
    Download --> RemoveOld
    RemoveOld --> Extract
    Extract --> Move
    Move --> Cleanup
    Cleanup --> Complete
    Wait --> Complete
```

### Key Implementation Details

The download URL is constructed from the `VERSION` constant:

```python
ASSET_URL = "https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{}/assets.zip".format(VERSION)
```

Progress is displayed using `progressbar.ProgressBar` if the logger level is INFO ([metadrive/pull_asset.py:21-35]()).

The extraction process uses a temporary directory to ensure atomic updates ([metadrive/pull_asset.py:87-93]()):
1. Extract to `temp_assets/`
2. Move `temp_assets/assets` to final location
3. Clean up temporary files

Sources: [metadrive/pull_asset.py:1-126]()

## Asset Locking Mechanism

MetaDrive uses file-based locking via the `filelock` library to prevent race conditions when multiple processes attempt to download assets simultaneously.

### Locking Workflow

```mermaid
sequenceDiagram
    participant P1 as Process 1
    participant Lock as assets.lock
    participant P2 as Process 2
    participant Assets as assets/version.txt
    
    P1->>Lock: Acquire lock (timeout=1s)
    Lock-->>P1: Success
    P1->>P1: Download assets.zip
    P2->>Lock: Acquire lock (timeout=1s)
    Lock-->>P2: Timeout exception
    P2->>P2: wait_asset_lock()
    P1->>P1: Extract to temp_assets/
    P1->>Assets: Create version.txt
    loop Every 10 seconds
        P2->>Assets: Check exists?
    end
    P1->>Lock: Release lock
    Assets-->>P2: File exists
    P2->>P2: Continue execution
```

### Implementation Details

The lock acquisition uses a 1-second timeout ([metadrive/pull_asset.py:73]()):

```python
lock = filelock.FileLock(lock_path, timeout=1)
```

If the lock cannot be acquired, `wait_asset_lock()` polls for the existence of `assets/version.txt` every 10 seconds ([metadrive/pull_asset.py:42-53]()).

The lock file is cleaned up in a `finally` block to ensure removal even on errors ([metadrive/pull_asset.py:103-110]()).

Sources: [metadrive/pull_asset.py:42-110]()

## Runtime Asset Loading

The `AssetLoader` class provides a static interface for loading assets during simulation runtime.

### AssetLoader Architecture

```mermaid
graph TB
    subgraph "Static AssetLoader Class"
        LoaderRef["AssetLoader.loader<br/>(static, Panda3D Loader)"]
        AssetPath["AssetLoader.asset_path<br/>(static, pathlib Path)"]
        InitLoader["init_loader(engine)"]
        GetLoader["get_loader()"]
        LoadModel["load_model(file_path)"]
        FilePath["file_path(*path_string)"]
    end
    
    subgraph "Initialization"
        BaseEngine["BaseEngine"]
        Panda3DLoader["engine.loader<br/>(Panda3D)"]
    end
    
    subgraph "Path Resolution"
        WindowsStyle["Windows Path<br/>C:\\assets\\model.gltf"]
        UnixStyle["Unix Path<br/>/c/assets/model.gltf"]
        Convert["windows_style2unix_style()"]
    end
    
    BaseEngine -->|"Calls during init"| InitLoader
    Panda3DLoader -->|"Assigned to"| LoaderRef
    InitLoader -->|"Sets"| LoaderRef
    
    GetLoader -->|"Returns"| LoaderRef
    LoadModel -->|"Uses"| LoaderRef
    FilePath -->|"Constructs from"| AssetPath
    
    WindowsStyle -->|"If Windows"| Convert
    Convert --> UnixStyle
    FilePath -->|"Returns"| UnixStyle
```

### Key Methods

| Method | Purpose | Location |
|--------|---------|----------|
| `init_loader(engine)` | Initialize loader from engine | [metadrive/engine/asset_loader.py:21-30]() |
| `get_loader()` | Retrieve Panda3D loader | [metadrive/engine/asset_loader.py:42-49]() |
| `file_path(*path_string)` | Construct cross-platform paths | [metadrive/engine/asset_loader.py:66-76]() |
| `load_model(file_path)` | Load 3D model | [metadrive/engine/asset_loader.py:79-86]() |
| `should_update_asset()` | Check if assets need updating | [metadrive/engine/asset_loader.py:93-103]() |

### Initialization Sequence

The `AssetLoader` is initialized by `BaseEngine` via the `initialize_asset_loader()` function ([metadrive/engine/asset_loader.py:106-124]()):

1. Set UTF-8 encoding for model files
2. Check if already initialized (warning if true)
3. Call `AssetLoader.init_loader(engine)`
4. Store reference to `engine.loader` in static variable

The loader is only initialized when rendering is enabled ([metadrive/engine/asset_loader.py:25-30]()):

```python
if engine.win is None:
    AssetLoader.logger.debug("Physics world mode")
    return
```

Sources: [metadrive/engine/asset_loader.py:11-151]()

## Cross-Platform Path Resolution

MetaDrive handles path differences between Windows and Unix-like systems to ensure Panda3D can load assets correctly.

### Path Conversion Strategy

Panda3D uses Unix-style paths internally, even on Windows. The `AssetLoader` provides conversion utilities:

```mermaid
graph LR
    Input["User: file_path('models', 'car.gltf')"]
    DetectPlatform{"Platform?"}
    WindowsPath["Windows: pathlib.Path<br/>C:\\metadrive\\assets\\models\\car.gltf"]
    UnixPath["Unix: pathlib.PurePosixPath<br/>/metadrive/assets/models/car.gltf"]
    Convert["windows_style2unix_style()"]
    FinalPath["Panda3D Path<br/>/c/metadrive/assets/models/car.gltf"]
    
    Input --> DetectPlatform
    DetectPlatform -->|"Windows"| WindowsPath
    DetectPlatform -->|"Unix"| UnixPath
    WindowsPath --> Convert
    Convert --> FinalPath
    UnixPath --> FinalPath
```

### Implementation Details

The asset path is determined at import time ([metadrive/engine/asset_loader.py:17-18]()):

```python
asset_path = pathlib.PurePosixPath(__file__).parent.parent.joinpath("assets") if not is_win(
) else pathlib.Path(__file__).resolve().parent.parent.joinpath("assets")
```

The conversion method ([metadrive/engine/asset_loader.py:52-63]()) transforms Windows paths:
- Input: `C:\my\file.txt`
- Output: `/c/my/file.txt`

The `file_path()` method applies conversion when needed ([metadrive/engine/asset_loader.py:66-76]()):

```python
path = AssetLoader.asset_path.joinpath(*path_string)
return AssetLoader.windows_style2unix_style(path) if sys.platform.startswith("win") and unix_style else str(path)
```

Sources: [metadrive/engine/asset_loader.py:17-76]()

## Asset Directory Structure

MetaDrive's asset folder contains multiple types of resources required for simulation and rendering.

### Directory Layout

```
assets/
├── version.txt                    # Asset version identifier
├── models/                        # 3D models in GLTF format
│   ├── vehicles/
│   ├── pedestrians/
│   └── props/
├── textures/                      # Image textures
│   ├── grass1/
│   │   └── GroundGrassGreen002_COL_1K.jpg
│   ├── road/
│   └── terrain/
├── shaders/                       # GLSL shader programs
│   ├── terrain.frag.glsl
│   └── terrain.vert.glsl
├── waymo/                         # Waymo scenario dataset
│   ├── processed/
│   └── training/
└── background/                    # UI assets
    └── logo*.png
```

### Asset Categories

| Category | File Types | Purpose | Example Usage |
|----------|------------|---------|---------------|
| 3D Models | `.gltf`, `.glb` | Vehicle and object geometry | `AssetLoader.load_model(file_path)` |
| Textures | `.jpg`, `.png` | Surface materials | Referenced in shader textures |
| Shaders | `.glsl`, `.frag`, `.vert` | Custom rendering | SimplePBR pipeline |
| Scenario Data | `.pkl` | Real-world driving scenarios | ScenarioDataManager |
| UI Assets | `.png` | Logos and backgrounds | `randomize_cover()` |

### Excluded from Git

The `.gitignore` file excludes asset files from version control ([.gitignore:10-42]()):
- `**/assets.zip` - Downloaded asset bundles
- `**/assets/` - Extracted asset directory
- `**/**.zip.lock` - Lock files

### Package Distribution

The `MANIFEST.in` file ensures certain asset-adjacent code is included in the wheel distribution ([MANIFEST.in:1-15]()):
- `metadrive/examples/` - Example scripts
- `metadrive/shaders/` - Shader source code
- `metadrive/third_party/simplepbr/shaders/` - SimplePBR shaders

Sources: [.gitignore:1-60](), [MANIFEST.in:1-15](), [metadrive/engine/asset_loader.py:99-101](), [metadrive/engine/asset_loader.py:132-139]()

## CI/CD Integration

The GitHub Actions workflow integrates asset downloading into the continuous integration pipeline.

### Test Workflow Asset Handling

Each test job in `.github/workflows/main.yml` follows this pattern:

```mermaid
graph TB
    Checkout["actions/checkout@v2"]
    SetupPython["Setup Python 3.9/3.12"]
    InstallDeps["pip install -e ."]
    PullAsset["python -m metadrive.pull_asset"]
    RunTests["pytest tests/"]
    
    Checkout --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> PullAsset
    PullAsset --> RunTests
```

### Example: test_functionality Job

The asset pulling step appears in all test jobs ([.github/workflows/main.yml:96]()):

```bash
python -m metadrive.pull_asset
```

This ensures that:
1. Assets are downloaded once per job
2. Version matches the code being tested
3. Tests have access to required 3D models and textures

### OpenGL Setup for Rendering Tests

Some tests require display setup ([.github/workflows/main.yml:207-210]()):

```bash
sudo apt-get -y install xvfb
sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

This allows headless rendering tests to execute without physical display hardware.

Sources: [.github/workflows/main.yml:1-395]()

## Release Process

The asset release process is documented in `setup.py` comments for maintainers.

### Release Checklist

The process at [setup.py:100-131]() outlines:

1. **Create Release Branch**: `releases/x.y.z`
2. **Update Versions**:
   - Set `VERSION` in `metadrive/version.py`
   - Update `assets/version.txt` to match
3. **Package Assets**:
   - `zip -r assets.zip assets`
   - Ensure unzipping creates `assets/` folder (not loose files)
4. **Build Wheel**:
   - Clean old builds: `rm -rf dist/ build/`
   - Build: `python setup.py sdist bdist_wheel`
5. **Upload to PyPI**: `twine upload dist/*`
6. **Create GitHub Release**:
   - Draft release with tag `MetaDrive-x.y.z`
   - Upload `assets.zip` and wheel files
   - Publish release
7. **Merge to Main**

### Asset URL Construction

The asset URL format used by `pull_asset.py` depends on this GitHub release naming:

```python
ASSET_URL = "https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{}/assets.zip".format(VERSION)
```

This ensures version-specific asset bundles are retrieved.

Sources: [setup.py:100-131](), [metadrive/pull_asset.py:18]()

---

# Page: Rendering Backends

# Rendering Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/block/base_block.py](metadrive/component/block/base_block.py)
- [metadrive/component/sensors/rgb_camera.py](metadrive/component/sensors/rgb_camera.py)
- [metadrive/component/sensors/semantic_camera.py](metadrive/component/sensors/semantic_camera.py)
- [metadrive/engine/core/sky_box.py](metadrive/engine/core/sky_box.py)
- [metadrive/tests/vis_functionality/vis_rgb_cam.py](metadrive/tests/vis_functionality/vis_rgb_cam.py)
- [metadrive/third_party/simplepbr/__init__.py](metadrive/third_party/simplepbr/__init__.py)
- [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl](metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl)
- [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl](metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl)

</details>



## Purpose and Scope

This page documents the rendering backends used in MetaDrive for generating visual output and sensor observations. The rendering system is built on top of Panda3D's graphics engine and provides physically-based rendering (PBR) for realistic visuals, shadow mapping, fog effects, and camera-specific rendering pipelines. For asset management (models, textures, shaders), see [Asset Management](#11.1). For camera sensor architecture and observation collection, see [Camera System Architecture](#6.1) and [Camera Types](#6.2).

## System Overview

MetaDrive's rendering system operates through several layers:

1. **SimplePBR Pipeline**: Physically-based rendering using custom GLSL shaders for realistic lighting and materials
2. **Render Modes**: Configurable rendering modes (onscreen, offscreen, none) for different use cases
3. **SkyBox**: Procedural sky rendering with dynamic rotation
4. **Shadow System**: Parallel Split Shadow Maps (PSSM) for realistic shadows
5. **Camera-Specific Backends**: Specialized rendering for RGB, Semantic, and Depth cameras

```mermaid
graph TB
    subgraph "Configuration Layer"
        EngineConfig["Environment Config<br/>use_render, image_observation"]
    end
    
    subgraph "Engine Initialization"
        BaseEngine["BaseEngine<br/>setup_rendering()"]
    end
    
    subgraph "SimplePBR Pipeline"
        Pipeline["simplepbr.Pipeline<br/>__init__()"]
        PBRShader["simplepbr.frag.glsl<br/>PBR lighting + shadows"]
        TonemapShader["tonemap.frag.glsl<br/>HDR tonemapping"]
        FilterManager["FilterManager<br/>render_scene_into()"]
    end
    
    subgraph "Scene Elements"
        SkyBox["SkyBox<br/>skybox.frag.glsl"]
        Terrain["Terrain<br/>terrain.frag.glsl"]
        Objects["BaseObject<br/>3D models + materials"]
    end
    
    subgraph "Camera Rendering"
        RGBCamera["RGBCamera<br/>_setup_effect()"]
        SemanticCamera["SemanticCamera<br/>_setup_effect()"]
        DepthCamera["DepthCamera<br/>compute shader"]
    end
    
    EngineConfig --> BaseEngine
    BaseEngine --> Pipeline
    Pipeline --> FilterManager
    FilterManager --> PBRShader
    FilterManager --> TonemapShader
    
    Pipeline --> SkyBox
    Pipeline --> Terrain
    Pipeline --> Objects
    
    BaseEngine --> RGBCamera
    BaseEngine --> SemanticCamera
    BaseEngine --> DepthCamera
    
    RGBCamera --> FilterManager
    RGBCamera --> PBRShader
```

**Sources:** [metadrive/third_party/simplepbr/__init__.py:81-350](), [metadrive/component/sensors/rgb_camera.py:12-86](), [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/engine/core/sky_box.py:9-63]()

## SimplePBR Pipeline

The SimplePBR (Simple Physically-Based Rendering) pipeline provides the core rendering infrastructure for MetaDrive. It is initialized when `use_render=True` or `image_observation=True` in the environment configuration.

### Pipeline Initialization

The `Pipeline` class in [metadrive/third_party/simplepbr/__init__.py:81-144]() sets up the PBR rendering system:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `render_node` | `base.render` | Scene graph root to apply shaders |
| `window` | `base.win` | Graphics window for output |
| `camera_node` | `base.cam` | Camera node for rendering |
| `msaa_samples` | 4 | Multisample anti-aliasing samples |
| `max_lights` | 8 | Maximum simultaneous light sources |
| `use_normal_maps` | False | Enable normal mapping |
| `use_emission_maps` | True | Enable emissive materials |
| `exposure` | 1.0 | Exposure multiplier for tonemapping |
| `enable_fog` | False | Enable exponential fog |

The pipeline performs two main tasks:
1. **PBR Shader Compilation**: Compiles GLSL shaders with appropriate defines at [metadrive/third_party/simplepbr/__init__.py:216-248]()
2. **Tonemapping Setup**: Creates offscreen buffer and tonemapping quad at [metadrive/third_party/simplepbr/__init__.py:250-289]()

```mermaid
graph LR
    subgraph "Pipeline Setup"
        Init["Pipeline.__init__()"]
        Defines["Shader Defines<br/>MAX_LIGHTS, USE_NORMAL_MAP, etc."]
        CompilePBR["_recompile_pbr()"]
        SetupTone["_setup_tonemapping()"]
    end
    
    subgraph "Shader Loading"
        LoadVert["_load_shader_str()<br/>simplepbr.vert"]
        LoadFrag["_load_shader_str()<br/>simplepbr.frag"]
        AddDefines["_add_shader_defines()"]
    end
    
    subgraph "Shader Compilation"
        GLSLShader["p3d.Shader.make()<br/>SL_GLSL"]
        ShaderAttrib["p3d.ShaderAttrib.make()"]
        ApplyRender["render_node.set_attrib()"]
    end
    
    Init --> Defines
    Defines --> CompilePBR
    CompilePBR --> LoadVert
    CompilePBR --> LoadFrag
    LoadVert --> AddDefines
    LoadFrag --> AddDefines
    AddDefines --> GLSLShader
    GLSLShader --> ShaderAttrib
    ShaderAttrib --> ApplyRender
    
    Init --> SetupTone
```

**Sources:** [metadrive/third_party/simplepbr/__init__.py:81-144](), [metadrive/third_party/simplepbr/__init__.py:216-248](), [metadrive/third_party/simplepbr/__init__.py:42-78]()

### PBR Shader Implementation

The main PBR fragment shader at [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:1-269]() implements physically-based lighting:

**Key Features:**
- **Material System**: Base color, metallic, roughness, emission maps
- **Lighting Model**: Microfacet BRDF with Fresnel, Geometry, and Distribution terms
- **Shadow Mapping**: PSSM (Parallel Split Shadow Maps) for directional lights
- **Fog**: Exponential fog with configurable density
- **Normal Mapping**: Optional tangent-space normal maps

**Lighting Calculations** at [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:157-244]():
- Fresnel reflection using Schlick's approximation: [line 92-96]()
- Smith GGX visibility/occlusion: [line 99-113]()
- GGX/Trowbridge-Reitz microfacet distribution: [line 116-120]()
- Lambert diffuse: [line 123-125]()

```mermaid
graph TB
    subgraph "Material Inputs"
        BaseColor["p3d_TextureBaseColor<br/>RGBA texture"]
        MetalRough["p3d_TextureMetalRoughness<br/>Metal(B) Rough(G) AO(R)"]
        Normal["p3d_TextureNormal<br/>Tangent-space normals"]
        Emission["p3d_TextureEmission<br/>Emissive map"]
    end
    
    subgraph "Per-Fragment Calculations"
        SampleMaps["Sample textures<br/>at v_texcoord"]
        CalcParams["Calculate BRDF params<br/>n·l, n·v, n·h, etc."]
        CalcFresnel["Fresnel F<br/>specular_reflection()"]
        CalcGeom["Geometry V<br/>visibility_occlusion()"]
        CalcDist["Distribution D<br/>microfacet_distribution()"]
    end
    
    subgraph "Light Loop"
        ForEachLight["for each p3d_LightSource"]
        CalcShadow["PSSM shadow lookup<br/>split selection + PCF"]
        CalcAtten["Attenuation + spotlight"]
        AccumLight["Accumulate diffuse + specular"]
    end
    
    subgraph "Final Output"
        AddAmbient["Add ambient occlusion"]
        AddEmission["Add emission"]
        ApplyFog["Apply fog if enabled"]
        FragColor["FragColor output"]
    end
    
    BaseColor --> SampleMaps
    MetalRough --> SampleMaps
    Normal --> SampleMaps
    Emission --> SampleMaps
    
    SampleMaps --> CalcParams
    CalcParams --> ForEachLight
    ForEachLight --> CalcShadow
    CalcShadow --> CalcAtten
    CalcAtten --> CalcFresnel
    CalcFresnel --> CalcGeom
    CalcGeom --> CalcDist
    CalcDist --> AccumLight
    
    AccumLight --> AddAmbient
    AddAmbient --> AddEmission
    AddEmission --> ApplyFog
    ApplyFog --> FragColor
```

**Sources:** [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:1-269](), [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:127-269]()

### Tonemapping Pipeline

HDR (High Dynamic Range) tonemapping converts the linear color space output from PBR rendering to displayable LDR (Low Dynamic Range) at [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:1-18]():

**Process:**
1. Render scene to floating-point texture (`F_rgba16`)
2. Apply exposure adjustment
3. Filmic tonemapping using Uncharted 2 curve approximation
4. Output to 8-bit display buffer

The tonemapping quad is set up at [metadrive/third_party/simplepbr/__init__.py:266-289]() using `FilterManager.render_scene_into()` to create an offscreen buffer with MSAA support.

**Sources:** [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl:1-18](), [metadrive/third_party/simplepbr/__init__.py:250-289]()

## Render Modes

MetaDrive supports three rendering modes configured through the environment:

| Mode | `use_render` | `image_observation` | Description |
|------|-------------|---------------------|-------------|
| **Onscreen** | `True` | Any | Full 3D rendering with interactive window |
| **Offscreen** | `False` | `True` | Headless rendering to texture buffers only |
| **None** | `False` | `False` | No rendering, physics simulation only |

**Offscreen rendering** is critical for high-throughput RL training, where visual observations are needed but display is not. The system creates texture buffers without opening a window, and can optionally use CUDA interop for zero-copy GPU access (see [CUDA Rendering Pipeline](#6.4)).

**Sources:** Based on environment configuration patterns visible across the codebase

## Lighting and Shadows

### Light Sources

The PBR shader supports up to `MAX_LIGHTS` (default 8) light sources at [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:29-36](). Each light has:
- Position (directional if `w=0`, point if `w=1`)
- Diffuse and specular colors
- Attenuation coefficients (constant, linear, quadratic)
- Spotlight direction and cutoff angle

### Parallel Split Shadow Maps (PSSM)

PSSM divides the view frustum into multiple splits for efficient shadow resolution distribution. The implementation at [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:174-220]() performs:

1. **Split Selection**: Find which frustum split contains the fragment at [line 182-190]()
2. **Shadow Projection**: Transform fragment to light space using `pssm_mvps[split]` at [line 196-202]()
3. **PCF Filtering**: 3×3 Percentage Closer Filtering for soft shadows at [line 208-214]()
4. **Bias Application**: Fixed bias scaled by split index to reduce shadow acne at [line 202]()

```mermaid
graph LR
    subgraph "PSSM Configuration"
        SplitCount["split_count = 2<br/>Near + Far frustum"]
        MVPs["pssm_mvps[split]<br/>Light view-proj matrices"]
        NearFar["pssm_nearfar[split]<br/>Split distances"]
        BorderBias["border_bias<br/>Edge fade region"]
    end
    
    subgraph "Per-Fragment Shadow"
        WorldPos["shadow_vtx_pos<br/>Fragment world position"]
        FindSplit["Find matching split<br/>project + bounds check"]
        Project["project(pssm_mvps[split])<br/>To light space"]
        SampleDepth["texture(PSSMShadowAtlas)<br/>9-sample PCF"]
        ComparDepth["Compare depths<br/>with fixed_bias"]
        ShadowFactor["shadow_factor<br/>[0,1] visibility"]
    end
    
    SplitCount --> FindSplit
    MVPs --> FindSplit
    NearFar --> FindSplit
    BorderBias --> FindSplit
    
    WorldPos --> FindSplit
    FindSplit --> Project
    Project --> SampleDepth
    SampleDepth --> ComparDepth
    ComparDepth --> ShadowFactor
```

**Sources:** [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:14-20](), [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl:174-220]()

## SkyBox

The `SkyBox` class at [metadrive/engine/core/sky_box.py:9-63]() provides the background environment:

**Features:**
- Spherical skybox model scaled to 20,000 units
- Single texture with sRGB color space
- Custom GLSL shaders (`skybox.vert.glsl`, `skybox.frag.glsl`)
- Dynamic rotation animation via `step()` method
- Hidden from minimap and shadow cameras using `CamMask`

**Platform Variants:**
- Standard GLSL for desktop platforms
- GLES2 variant (`skybox_gles.vert.glsl`, `skybox_gles.frag.glsl`) for embedded systems

The skybox is positioned at Z=-4400 and rotates slowly to simulate atmospheric movement at [metadrive/engine/core/sky_box.py:54-62]().

**Sources:** [metadrive/engine/core/sky_box.py:9-63](), [metadrive/engine/core/sky_box.py:36-52]()

## Camera-Specific Rendering

Different camera types use specialized rendering configurations:

### RGB Camera

The `RGBCamera` at [metadrive/component/sensors/rgb_camera.py:12-86]() uses the full SimplePBR pipeline:

**Setup Process:**
1. Create texture buffer with 8-bit RGB (no alpha channel) at [line 82]()
2. Initialize `FilterManager` for post-processing at [line 40]()
3. Render scene to HDR buffer (`F_rgba16`, 16-bit float per channel) at [line 49-52]()
4. Apply tonemapping with exposure control at [line 58-67]()
5. Set terrain-specific render state with custom shaders at [line 35-37]()

The camera excludes the alpha channel for performance optimization when only RGB is needed.

**Sources:** [metadrive/component/sensors/rgb_camera.py:12-86](), [metadrive/component/sensors/rgb_camera.py:26-67]()

### Semantic Camera

The `SemanticCamera` at [metadrive/component/sensors/semantic_camera.py:8-69]() renders object classes using tag states:

**Tag State System:**
- Sets `CameraTagStateKey.Semantic` as the tag key at [line 31]()
- For each semantic class in `Semantics` enum, creates a `RenderState` at [line 32-68]()
- Disables shaders, lighting, and textures with `ShaderAttrib.makeOff()` at [line 65]()
- Applies flat color using `ColorAttrib.makeFlat()` with class-specific RGB at [line 66]()

**Special Cases:**
- **Terrain**: Uses custom `terrain_semantics.frag.glsl` shader at [line 35-38]()
- **Pedestrians**: When using synbody models (not bounding boxes), applies material-based coloring at [line 41-59]()

```mermaid
graph TB
    subgraph "Semantic Camera Setup"
        SetTagKey["cam.setTagStateKey()<br/>CameraTagStateKey.Semantic"]
        IterSemantics["For each Semantics enum"]
    end
    
    subgraph "Per-Class Render State"
        GetLabel["Get semantic label + color"]
        CheckTerrain{"Is TERRAIN?"}
        CheckPedestrian{"Is PEDESTRIAN<br/>+ use_bounding_box=False?"}
        TerrainState["Terrain.make_render_state()<br/>terrain_semantics.frag.glsl"]
        PedestrianState["Material-based state<br/>with diffuse color"]
        FlatColorState["RenderState.make()<br/>ShaderAttrib.off + flat color"]
        SetTagState["cam.setTagState(label, state)"]
    end
    
    SetTagKey --> IterSemantics
    IterSemantics --> GetLabel
    GetLabel --> CheckTerrain
    CheckTerrain -->|Yes| TerrainState
    CheckTerrain -->|No| CheckPedestrian
    CheckPedestrian -->|Yes| PedestrianState
    CheckPedestrian -->|No| FlatColorState
    TerrainState --> SetTagState
    PedestrianState --> SetTagState
    FlatColorState --> SetTagState
```

**Sources:** [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/component/sensors/semantic_camera.py:23-68]()

### Depth Camera

Depth cameras use compute shaders to extract depth buffer values. The depth information is derived from the Z-buffer created during rendering. See [Camera Types](#6.2) for implementation details.

**Sources:** Referenced in context, specific implementation in camera types documentation

## Material and Texture Setup

Objects in the scene use materials and textures that integrate with the PBR pipeline:

### Block Textures

Road blocks set up sidewalk materials at [metadrive/component/block/base_block.py:76-88]():
- Load color and normal map textures
- Set wrap mode to `WM_repeat` for tiling
- Set minification filter to `FT_linear_mipmap_linear` for mipmapping
- Apply to `sidewalk_node_path` with `TextureStage.MNormal` for normal maps at [line 238-243]()

### Semantic Tagging

Objects are tagged for semantic cameras at [metadrive/component/block/base_block.py:262]():
```python
self.sidewalk_node_path.setTag(CameraTagStateKey.Semantic, Semantics.SIDEWALK.label)
```

This allows the semantic camera to apply the appropriate color using its tag state system.

**Sources:** [metadrive/component/block/base_block.py:75-88](), [metadrive/component/block/base_block.py:234-262]()

## Visibility and Camera Masks

The rendering system uses `CamMask` flags to control which objects are visible to which cameras:

| Mask | Purpose |
|------|---------|
| `CamMask.RgbCam` | RGB camera visibility |
| `CamMask.SemanticCam` | Semantic camera visibility |
| `CamMask.DepthCam` | Depth camera visibility |
| `CamMask.MainCam` | Main display camera |
| `CamMask.MiniMap` | Top-down minimap |
| `CamMask.Shadow` | Shadow caster cameras |
| `CamMask.AllOn` | All cameras see object |

Objects use `hide()` and `show()` methods to control visibility per mask. For example, lane lines are hidden from all cameras except semantic at [metadrive/component/block/base_block.py:230-231]():
```python
self.lane_line_node_path.hide(CamMask.AllOn)
self.lane_line_node_path.show(CamMask.SemanticCam)
```

**Sources:** [metadrive/component/block/base_block.py:228-262](), [metadrive/engine/core/sky_box.py:24]()

---

# Page: Semantic Rendering

# Semantic Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/component/block/base_block.py](metadrive/component/block/base_block.py)
- [metadrive/component/sensors/rgb_camera.py](metadrive/component/sensors/rgb_camera.py)
- [metadrive/component/sensors/semantic_camera.py](metadrive/component/sensors/semantic_camera.py)
- [metadrive/engine/core/sky_box.py](metadrive/engine/core/sky_box.py)
- [metadrive/tests/vis_functionality/vis_rgb_cam.py](metadrive/tests/vis_functionality/vis_rgb_cam.py)
- [metadrive/third_party/simplepbr/__init__.py](metadrive/third_party/simplepbr/__init__.py)
- [metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl](metadrive/third_party/simplepbr/shaders/simplepbr.frag.glsl)
- [metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl](metadrive/third_party/simplepbr/shaders/tonemap.frag.glsl)

</details>



This page documents the semantic rendering system in MetaDrive, which provides per-class instance segmentation by rendering objects with flat colors based on their semantic class. This system enables the `SemanticCamera` to produce images where each pixel's color directly indicates the object type (e.g., road, vehicle, pedestrian, sidewalk).

For information about other camera types (RGB, depth), see [Camera Types](#6.2). For the overall camera system architecture, see [Camera System Architecture](#6.1).

## Purpose and Overview

The semantic rendering system allows MetaDrive to generate segmentation masks that identify different object classes in the scene. Unlike RGB rendering which shows photorealistic textures and lighting, semantic rendering assigns each object class a unique flat color, making it trivial to identify object types from the rendered image. This is achieved through Panda3D's tag-based render state system, where objects are tagged with semantic labels and the `SemanticCamera` applies class-specific render states.

**Key components:**
- **`Semantics` enum**: Defines semantic classes and their associated colors
- **`CameraTagStateKey`**: Defines the tag key used for semantic identification
- **`SemanticCamera`**: Camera that renders scenes with semantic coloring
- **Object tagging**: Process of assigning semantic tags to scene objects

Sources: [metadrive/component/sensors/semantic_camera.py:1-69]()

## Core Architecture

### Semantics Enum and Color Palette

The `Semantics` enum defines all semantic classes recognized by the system. Each class has:
- A **label** (string identifier)
- A **color** (RGB tuple) used for rendering

```mermaid
graph TB
    subgraph "Semantics Definition"
        SemanticEnum["Semantics enum"]
        SemanticEnum --> TERRAIN["TERRAIN<br/>label + color"]
        SemanticEnum --> VEHICLE["VEHICLE<br/>label + color"]
        SemanticEnum --> PEDESTRIAN["PEDESTRIAN<br/>label + color"]
        SemanticEnum --> SIDEWALK["SIDEWALK<br/>label + color"]
        SemanticEnum --> CROSSWALK["CROSSWALK<br/>label + color"]
        SemanticEnum --> LINE["LINE<br/>label + color"]
        SemanticEnum --> SKY["SKY<br/>label + color"]
        SemanticEnum --> MORE["Other classes..."]
    end
    
    subgraph "Camera Configuration"
        SemCam["SemanticCamera"]
        SemCam --> SetTagKey["cam.setTagStateKey()"]
        SemCam --> SetStates["cam.setTagState()"]
        SetStates --> FlatColor["ColorAttrib.makeFlat()"]
    end
    
    subgraph "Object Tagging"
        BaseBlock["BaseBlock"]
        Vehicle["BaseVehicle"]
        SkyBox["SkyBox"]
        OtherObjs["Other Objects"]
        
        BaseBlock --> SetTag1["nodePath.setTag()"]
        Vehicle --> SetTag2["nodePath.setTag()"]
        SkyBox --> SetTag3["SEMANTIC_LABEL"]
        OtherObjs --> SetTag4["nodePath.setTag()"]
    end
    
    TERRAIN -.provides.-> SetStates
    VEHICLE -.provides.-> SetStates
    PEDESTRIAN -.provides.-> SetStates
    SIDEWALK -.provides.-> SetStates
    
    SetTag1 -.uses.-> SIDEWALK
    SetTag2 -.uses.-> VEHICLE
    SetTag3 -.uses.-> SKY
```

**Semantic Rendering Flow: Enum defines classes and colors, camera configures render states per class, objects receive semantic tags**

The `Semantics` enum is imported from `metadrive.constants` and provides a centralized definition of all semantic classes. Each entry follows the pattern `(label: str, color: tuple)`.

Sources: [metadrive/component/sensors/semantic_camera.py:5,32-68](), [metadrive/component/block/base_block.py:2](), [metadrive/engine/core/sky_box.py:4,14]()

### CameraTagStateKey

`CameraTagStateKey` provides string constants for different rendering modes:
- **`CameraTagStateKey.Semantic`**: Used by `SemanticCamera` for semantic segmentation
- **`CameraTagStateKey.RGB`**: Used by `RGBCamera` for photorealistic rendering

These keys tell Panda3D which tag to look for when determining an object's render state.

Sources: [metadrive/component/sensors/semantic_camera.py:5,31](), [metadrive/component/sensors/rgb_camera.py:7,33]()

## SemanticCamera Implementation

### Camera Setup and Mask

```mermaid
graph LR
    SemanticCamera["SemanticCamera"]
    BaseCamera["BaseCamera"]
    
    SemanticCamera -->|inherits| BaseCamera
    SemanticCamera --> CAM_MASK["CAM_MASK = CamMask.SemanticCam"]
    SemanticCamera --> BufferProps["FrameBufferProperties<br/>8-bit RGBA<br/>8-bit depth"]
    SemanticCamera --> SetupEffect["_setup_effect()"]
    
    SetupEffect --> SetTagKey["cam.setTagStateKey(CameraTagStateKey.Semantic)"]
    SetupEffect --> IterateClasses["Iterate Semantics enum"]
    SetupEffect --> SetStates["cam.setTagState(label, RenderState)"]
```

**SemanticCamera initialization and configuration flow**

The `SemanticCamera` class is defined in [metadrive/component/sensors/semantic_camera.py:8-69](). Key characteristics:

| Property | Value | Purpose |
|----------|-------|---------|
| `CAM_MASK` | `CamMask.SemanticCam` | Determines which objects are visible to this camera |
| Buffer format | 8-bit RGBA | Standard color format for segmentation images |
| Depth bits | 8 | Minimal depth buffer (not used for semantic masks) |
| SRGB | `False` | Linear color space for accurate color matching |

Sources: [metadrive/component/sensors/semantic_camera.py:8-21]()

### Render State Configuration

The `_setup_effect()` method configures how each semantic class is rendered:

```python
# From semantic_camera.py lines 23-68
def _setup_effect(self):
    cam = self.get_cam().node()
    cam.setTagStateKey(CameraTagStateKey.Semantic)
    
    # Iterate through all Semantics attributes
    for t in [v for v, m in vars(Semantics).items() if not (v.startswith('_') or callable(m))]:
        label, c = getattr(Semantics, t)
        
        # Special case: TERRAIN uses custom shader
        if label == Semantics.TERRAIN.label:
            cam.setTagState(label, Terrain.make_render_state(..., "terrain_semantics.frag.glsl"))
        
        # Special case: PEDESTRIAN with material
        elif label == Semantics.PEDESTRIAN.label and not use_bounding_box:
            # Setup material with diffuse color
            cam.setTagState(label, RenderState.make(..., MaterialAttrib.make(material), ...))
        
        # Default case: flat color
        else:
            cam.setTagState(label, RenderState.make(
                ShaderAttrib.makeOff(),
                LightAttrib.makeAllOff(),
                TextureAttrib.makeOff(),
                ColorAttrib.makeFlat((c[0]/255, c[1]/255, c[2]/255, 1))
            ))
```

**Key rendering attributes:**
- **`ShaderAttrib.makeOff()`**: Disables custom shaders (except for terrain)
- **`LightAttrib.makeAllOff()`**: Disables lighting calculations
- **`TextureAttrib.makeOff()`**: Disables texture sampling
- **`ColorAttrib.makeFlat(color)`**: Applies uniform color to the entire object

Sources: [metadrive/component/sensors/semantic_camera.py:23-68]()

## Object Tagging System

### Tag Assignment in BaseBlock

The `BaseBlock` class demonstrates the tagging pattern used throughout MetaDrive:

```mermaid
graph TB
    BaseBlock["BaseBlock._create_in_world()"]
    
    BaseBlock --> CreatePaths["Create NodePaths:<br/>sidewalk_node_path<br/>crosswalk_node_path<br/>lane_line_node_path"]
    
    CreatePaths --> HideShow["Configure visibility"]
    HideShow --> Hide["nodePath.hide(CamMask.AllOn)"]
    HideShow --> Show["nodePath.show(CamMask.SemanticCam)"]
    
    CreatePaths --> SetTag["Set semantic tag"]
    SetTag --> SidewalkTag["sidewalk_node_path.setTag(<br/>CameraTagStateKey.Semantic,<br/>Semantics.SIDEWALK.label)"]
    
    Hide -.means.-> HideFromAll["Hide from all cameras"]
    Show -.except.-> ShowForSemantic["Show for SemanticCam only"]
```

**BaseBlock tagging pattern: Create node paths, configure visibility, assign semantic tags**

From [metadrive/component/block/base_block.py:218-262]():

```python
# Create node paths for different road elements
self.lane_line_node_path = NodePath(RigidBodyCombiner(self.name + "_lane_line"))
self.sidewalk_node_path = NodePath(RigidBodyCombiner(self.name + "_sidewalk"))
self.crosswalk_node_path = NodePath(RigidBodyCombiner(self.name + "_crosswalk"))

# Configure visibility - hide from all cameras except semantic
self.lane_line_node_path.hide(CamMask.AllOn)
self.lane_line_node_path.show(CamMask.SemanticCam)

self.crosswalk_node_path.hide(CamMask.AllOn)
self.crosswalk_node_path.show(CamMask.SemanticCam)

# Assign semantic tag
self.sidewalk_node_path.setTag(CameraTagStateKey.Semantic, Semantics.SIDEWALK.label)
```

This pattern ensures that certain objects (lane lines, crosswalks) only appear in semantic views, while others (sidewalks) appear in both RGB and semantic views but with different rendering.

Sources: [metadrive/component/block/base_block.py:218-262]()

### Visibility Control with CamMask

The `CamMask` system controls which cameras can see which objects:

| Object Type | RGB Camera | Semantic Camera | Reason |
|-------------|-----------|----------------|--------|
| Lane lines | Hidden | Visible | Only needed for segmentation |
| Crosswalks | Hidden | Visible | Only needed for segmentation |
| Sidewalks | Visible | Visible | Visible to both, different rendering |
| Vehicles | Visible | Visible | Core objects in both views |
| Terrain | Visible | Visible | Ground surface |

The pattern is:
1. **Hide from all**: `nodePath.hide(CamMask.AllOn)`
2. **Show for specific camera**: `nodePath.show(CamMask.SemanticCam)`

Sources: [metadrive/component/block/base_block.py:230-231,245-248]()

## Special Rendering Cases

### Terrain Semantic Rendering

Terrain uses a custom shader for semantic rendering instead of flat colors:

```mermaid
graph LR
    TerrainTag["Objects with TERRAIN tag"]
    SemanticCam["SemanticCamera"]
    TerrainShader["terrain_semantics.frag.glsl"]
    
    TerrainTag --> SemanticCam
    SemanticCam --> CheckTag["Check semantic tag"]
    CheckTag -->|TERRAIN| UseShader["Terrain.make_render_state()"]
    CheckTag -->|Other| FlatColor["ColorAttrib.makeFlat()"]
    
    UseShader --> TerrainShader
    TerrainShader --> ColorMap["Semantic color based<br/>on heightmap/semantic map"]
```

**Terrain semantic rendering uses custom shader instead of flat color**

From [metadrive/component/sensors/semantic_camera.py:34-38]():

```python
if label == Semantics.TERRAIN.label:
    from metadrive.engine.core.terrain import Terrain
    cam.setTagState(
        label, Terrain.make_render_state(self.engine, "terrain.vert.glsl", "terrain_semantics.frag.glsl")
    )
```

The terrain shader `terrain_semantics.frag.glsl` samples from the semantic map texture to determine the appropriate color for each terrain pixel, allowing different terrain types (road, grass, etc.) to have distinct colors.

Sources: [metadrive/component/sensors/semantic_camera.py:34-38]()

### Pedestrian with Material

Pedestrians receive special treatment when using detailed models (Synbody):

```python
# From semantic_camera.py lines 41-59
if label == Semantics.PEDESTRIAN.label and not self.engine.global_config.get("use_bounding_box", False):
    # Create material with diffuse color matching semantic color
    base_color = LColor(c[0] / 255, c[1] / 255, c[2] / 255, 1)
    material = Material()
    material.setDiffuse((base_color[0], base_color[1], base_color[2], 1))
    material.setSpecular((0, 0, 0, 1))
    material.setShininess(0)
    
    cam.setTagState(
        label,
        RenderState.make(
            LightAttrib.makeAllOff(),
            TextureAttrib.makeOff(),
            MaterialAttrib.make(material),
            ColorAttrib.makeFlat((c[0] / 255, c[1] / 255, c[2] / 255, 1)),
            1
        )
    )
```

This approach ensures that pedestrian models with multiple sub-parts (clothing, shoes, etc.) all render with the same semantic color while preserving their geometry.

Sources: [metadrive/component/sensors/semantic_camera.py:41-59]()

## Complete Rendering Pipeline

```mermaid
graph TB
    subgraph "Scene Setup"
        CreateObjects["Create scene objects<br/>(vehicles, pedestrians, terrain, etc.)"]
        AssignTags["Assign semantic tags<br/>nodePath.setTag(CameraTagStateKey.Semantic, label)"]
        SetVisibility["Set camera visibility<br/>show(CamMask.SemanticCam)"]
    end
    
    subgraph "Camera Configuration"
        InitCam["SemanticCamera.__init__()"]
        SetupEffect["_setup_effect()"]
        SetTagKey["cam.setTagStateKey(CameraTagStateKey.Semantic)"]
        
        ConfigRenderStates["Configure render states"]
        ConfigRenderStates --> TerrainState["TERRAIN: custom shader"]
        ConfigRenderStates --> PedState["PEDESTRIAN: material + flat color"]
        ConfigRenderStates --> DefaultState["Others: flat color only"]
    end
    
    subgraph "Rendering"
        Render["Camera renders scene"]
        CheckTags["For each object:<br/>Check semantic tag"]
        ApplyState["Apply corresponding RenderState"]
        Output["Semantic segmentation image<br/>(flat colors per class)"]
    end
    
    CreateObjects --> AssignTags
    AssignTags --> SetVisibility
    SetVisibility --> InitCam
    
    InitCam --> SetupEffect
    SetupEffect --> SetTagKey
    SetupEffect --> ConfigRenderStates
    
    ConfigRenderStates --> Render
    Render --> CheckTags
    CheckTags --> ApplyState
    ApplyState --> Output
```

**Complete semantic rendering pipeline from object creation to final segmentation image**

Sources: [metadrive/component/sensors/semantic_camera.py:8-69](), [metadrive/component/block/base_block.py:218-262]()

## Tag Assignment Across Object Types

Different object types assign semantic tags at different points in their lifecycle:

| Object Type | Tag Assignment Location | Semantic Class |
|-------------|------------------------|----------------|
| Sidewalks | `BaseBlock._create_in_world()` | `Semantics.SIDEWALK` |
| Lane lines | `BaseBlock._construct_lane_line_segment()` | `Semantics.LINE_*` (various) |
| Crosswalks | Created with `MetaDriveType.CROSSWALK` | `Semantics.CROSSWALK` |
| Vehicles | `BaseVehicle` initialization | `Semantics.VEHICLE` |
| Sky | `SkyBox.SEMANTIC_LABEL` | `Semantics.SKY` |
| Terrain | Terrain system | `Semantics.TERRAIN` |

The tag assignment follows the pattern:
```python
node_path.setTag(CameraTagStateKey.Semantic, Semantics.CLASS_NAME.label)
```

Sources: [metadrive/component/block/base_block.py:262](), [metadrive/engine/core/sky_box.py:14]()

## Render State Priority

Panda3D applies render states with priority values. In the semantic camera setup:

```python
# From semantic_camera.py
RenderState.make(
    ShaderAttrib.makeOff(),
    LightAttrib.makeAllOff(),
    TextureAttrib.makeOff(),
    ColorAttrib.makeFlat((c[0] / 255, c[1] / 255, c[2] / 255, 1)),
    1  # Priority value
)
```

The priority value (1) ensures that the semantic render state overrides other render states that might be set on the object. This is crucial because objects may have textures, materials, and shaders for RGB rendering, but these must be overridden for semantic rendering.

Sources: [metadrive/component/sensors/semantic_camera.py:56-68]()

## Usage Example

To use semantic rendering in an environment:

```python
from metadrive.component.sensors.semantic_camera import SemanticCamera

env = MetaDriveEnv({
    "use_render": False,
    "image_observation": True,
    "vehicle_config": {
        "image_source": "semantic_camera"
    },
    "sensors": {
        "semantic_camera": (SemanticCamera, 512, 512)
    }
})
```

The resulting observation will be an image where each pixel's color directly corresponds to a semantic class defined in the `Semantics` enum. To determine which object type a pixel represents, compare the pixel color to the colors defined in the `Semantics` enum.

Sources: [metadrive/tests/vis_functionality/vis_rgb_cam.py:1-50]() (similar pattern for RGB, adapted for semantic)

## Comparison with RGB Rendering

| Aspect | RGB Rendering | Semantic Rendering |
|--------|---------------|-------------------|
| **Shader usage** | PBR shaders (SimplePBR) | Shaders disabled (except terrain) |
| **Lighting** | Full lighting calculations | Lighting disabled |
| **Textures** | Full texture sampling | Textures disabled |
| **Colors** | Material-based colors | Flat semantic class colors |
| **Purpose** | Visual realism | Object identification |
| **Tag key** | `CameraTagStateKey.RGB` | `CameraTagStateKey.Semantic` |
| **Special effects** | Tonemapping, fog, shadows | None |

Both camera types use the tag state system, but configure it differently. RGB cameras use terrain shaders for realistic ground rendering ([metadrive/component/sensors/rgb_camera.py:34-37]()), while semantic cameras use semantic-specific terrain shaders.

Sources: [metadrive/component/sensors/semantic_camera.py:1-69](), [metadrive/component/sensors/rgb_camera.py:1-86]()

---

# Page: Examples and Usage Patterns

# Examples and Usage Patterns

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/examples/drive_in_multi_agent_env.py](metadrive/examples/drive_in_multi_agent_env.py)
- [metadrive/examples/drive_in_safe_metadrive_env.py](metadrive/examples/drive_in_safe_metadrive_env.py)
- [metadrive/examples/drive_in_single_agent_env.py](metadrive/examples/drive_in_single_agent_env.py)
- [metadrive/examples/top_down_metadrive.py](metadrive/examples/top_down_metadrive.py)

</details>



## Purpose and Scope

This document provides practical examples and common usage patterns for MetaDrive. It demonstrates how to instantiate environments, configure observations and control modes, and implement typical research workflows. For detailed information about environment types, see [Environment Types](#4). For sensor and observation architecture, see [Sensors and Observations](#6). For policy implementation details, see [Policy System](#9).

The examples covered here focus on three main categories:
1. **Single-agent scenarios**: Basic driving with various observation types and control modes
2. **Multi-agent scenarios**: Coordinating multiple vehicles with different policies
3. **Scenario-based driving**: Replaying real-world datasets

---

## Basic Environment Instantiation Pattern

All MetaDrive environments follow a standard Gymnasium-compatible interface. The typical workflow involves configuration, instantiation, reset, and step loop.

```mermaid
graph TB
    Config["Configuration Dictionary<br/>(use_render, sensors, traffic_density, etc.)"]
    EnvClass["Environment Class<br/>(MetaDriveEnv, MultiAgentMetaDrive, ScenarioEnv)"]
    Init["env = EnvClass(config)"]
    Reset["obs, info = env.reset(seed)"]
    StepLoop["Step Loop<br/>obs, reward, tm, tc, info = env.step(action)"]
    Render["env.render(text={...})"]
    Close["env.close()"]
    
    Config --> Init
    EnvClass --> Init
    Init --> Reset
    Reset --> StepLoop
    StepLoop --> Render
    Render --> StepLoop
    StepLoop --> Close
    
    StepLoop -.-> |"tm or tc"| Reset
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:49-78](), [metadrive/examples/drive_in_multi_agent_env.py:50-83]()

---

## Configuration Patterns

MetaDrive environments accept configuration dictionaries that control simulation behavior, rendering, sensors, and vehicle properties. Common configuration patterns include:

### Core Configuration Options

| Category | Key | Type | Description | Example Value |
|----------|-----|------|-------------|---------------|
| Rendering | `use_render` | bool | Enable Panda3D window | `True` |
| Control | `manual_control` | bool | Enable keyboard control | `True` |
| Controller | `controller` | str | Input device type | `"steering_wheel"` |
| Observation | `image_observation` | bool | Use image-based observations | `True` |
| Sensors | `sensors` | dict | Sensor configuration | `{"rgb_camera": (RGBCamera, 400, 300)}` |
| Traffic | `traffic_density` | float | NPC vehicle density | `0.1` |
| Map | `map` | int/str | Map configuration | `4` or `"SSSS"` |
| Scenarios | `num_scenarios` | int | Number of random maps | `10000` |
| Vehicle | `vehicle_config` | dict | Vehicle-specific settings | `{"show_lidar": True}` |

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:21-37](), [metadrive/examples/drive_in_multi_agent_env.py:50-58]()

### Observation Mode Configuration

```mermaid
graph LR
    ObsChoice{"Observation Type?"}
    
    LidarConfig["Default Config<br/>Lidar observation (numpy array)"]
    ImageConfig["image_observation=True<br/>sensors={'rgb_camera': (RGBCamera, W, H)}<br/>interface_panel=['rgb_camera', 'dashboard']"]
    TopDownConfig["Use TopDownMetaDrive<br/>Multi-channel semantic maps"]
    
    LidarObs["Observation:<br/>np.ndarray shape (240,)"]
    ImageObs["Observation:<br/>dict {'image': np.ndarray, 'state': np.ndarray}"]
    TopDownObs["Observation:<br/>np.ndarray shape (H, W, 5)"]
    
    ObsChoice -->|"lidar"| LidarConfig
    ObsChoice -->|"rgb_camera"| ImageConfig
    ObsChoice -->|"top_down"| TopDownConfig
    
    LidarConfig --> LidarObs
    ImageConfig --> ImageObs
    TopDownConfig --> TopDownObs
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:39-48](), [metadrive/examples/top_down_metadrive.py:59-73]()

---

## Single-Agent Usage Pattern

### Basic Driving Example

The `drive_in_single_agent_env.py` script demonstrates the fundamental single-agent workflow with `MetaDriveEnv`.

```mermaid
graph TB
    Script["drive_in_single_agent_env.py"]
    ParseArgs["argparse: --observation (lidar|rgb_camera)"]
    CreateEnv["env = MetaDriveEnv(config)"]
    Reset["obs, info = env.reset(seed=21)"]
    ExpertTakeover["env.agent.expert_takeover = True"]
    
    StepLoop["for i in range(infinite):<br/>obs, reward, tm, tc, info = env.step([0, 0])"]
    RenderCall["env.render(text={...})"]
    NavInfo["print(info['navigation_command'])"]
    
    CheckImage{"args.observation<br/>== 'rgb_camera'?"}
    ShowImage["cv2.imshow('RGB Image', obs['image'][..., -1])"]
    
    CheckDone{"(tm or tc) and<br/>info['arrive_dest']?"}
    ResetEnv["env.reset(env.current_seed + 1)<br/>env.current_track_agent.expert_takeover = True"]
    
    Script --> ParseArgs
    ParseArgs --> CreateEnv
    CreateEnv --> Reset
    Reset --> ExpertTakeover
    ExpertTakeover --> StepLoop
    StepLoop --> RenderCall
    RenderCall --> NavInfo
    NavInfo --> CheckImage
    CheckImage -->|"Yes"| ShowImage
    CheckImage -->|"No"| CheckDone
    ShowImage --> CheckDone
    CheckDone -->|"Yes"| ResetEnv
    CheckDone -->|"No"| StepLoop
    ResetEnv --> StepLoop
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:20-78]()

### Key Implementation Details

**Manual Control and Expert Takeover:**
The script enables manual control via `manual_control=True` in config and sets `env.agent.expert_takeover = True`. This activates the expert policy (built-in IDM policy) that can be toggled on/off by pressing 'T' during simulation. The current mode is displayed in the render text.

**Observation Handling:**
- **Lidar mode**: Returns `np.ndarray` with shape `(240,)` containing lidar measurements
- **RGB camera mode**: Returns `dict` with keys `"image"` (shape `(H, W, num_frames)`) and `"state"` (vehicle state vector)

The script demonstrates how to handle both observation types and visualize RGB images using OpenCV.

**Navigation Information:**
The `info` dictionary returned by `step()` contains `"navigation_command"` which provides routing guidance (e.g., "LEFT", "RIGHT", "STRAIGHT", "IDLE").

**Episode Management:**
When the vehicle arrives at destination (`info["arrive_dest"]`), the environment resets to the next scenario using `env.reset(env.current_seed + 1)`.

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:51-76]()

---

## Safe RL Environment Pattern

The `drive_in_safe_metadrive_env.py` script demonstrates cost tracking for safe reinforcement learning.

```mermaid
graph LR
    ComplexEnv["ComplexEnv<br/>(from test_object_collision_detection)"]
    Config["config = {<br/>use_render: True,<br/>manual_control: True,<br/>vehicle_config: {show_navi_mark: False}<br/>}"]
    
    StepLoop["Step Loop"]
    RenderText["Render text shows:<br/>- Auto-Drive mode status<br/>- Total episode cost<br/>- Keyboard control"]
    
    EpisodeCost["env.episode_cost<br/>(accumulated cost)"]
    
    ComplexEnv --> Config
    Config --> StepLoop
    StepLoop --> RenderText
    RenderText --> EpisodeCost
```

The key difference in safe RL environments is the `episode_cost` attribute that accumulates constraint violations (e.g., collisions, off-road incidents). This enables research on constrained optimization and safe policy learning.

**Sources:** [metadrive/examples/drive_in_safe_metadrive_env.py:14-36]()

---

## Multi-Agent Usage Pattern

### Multi-Agent Environment Selection

MetaDrive provides multiple multi-agent environment variants, each with different topology and reward structures:

| Environment Class | Description | Map Type |
|-------------------|-------------|----------|
| `MultiAgentMetaDrive` | Procedurally generated random maps | Random, configurable |
| `MultiAgentRoundaboutEnv` | Fixed roundabout scenario | Fixed topology |
| `MultiAgentIntersectionEnv` | Fixed intersection scenario | Fixed topology |
| `MultiAgentTollgateEnv` | Tollgate scenario with custom rewards | Fixed topology |
| `MultiAgentBottleneckEnv` | Bottleneck scenario with custom rewards | Fixed topology |
| `MultiAgentParkingLotEnv` | Parking lot scenario | Fixed topology |

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:27-34]()

### Multi-Agent Action and Observation Flow

```mermaid
graph TB
    EnvReset["env.reset()"]
    AgentDict["env.agents = {<br/>'agent0': vehicle0,<br/>'agent1': vehicle1,<br/>...<br/>}"]
    
    ActionDict["action_dict = {<br/>'agent0': [steering, throttle],<br/>'agent1': [steering, throttle],<br/>...<br/>}"]
    
    StepCall["obs, reward, tm, tc, info = env.step(action_dict)"]
    
    ObsDict["obs = {<br/>'agent0': observation,<br/>'agent1': observation,<br/>...<br/>}"]
    
    RewardDict["reward = {<br/>'agent0': float,<br/>'agent1': float,<br/>...<br/>}"]
    
    TerminateDict["tm = {<br/>'agent0': bool,<br/>'agent1': bool,<br/>'__all__': bool<br/>}"]
    
    EnvReset --> AgentDict
    AgentDict --> ActionDict
    ActionDict --> StepCall
    StepCall --> ObsDict
    StepCall --> RewardDict
    StepCall --> TerminateDict
    
    TerminateDict -.->|"tm['__all__'] == True"| EnvReset
```

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:66-79]()

### ManualControllableIDMPolicy

For multi-agent scenarios, `ManualControllableIDMPolicy` combines autonomous IDM behavior with manual override capability:

```python
config = {
    "agent_policy": ManualControllableIDMPolicy
}
```

This policy:
1. Uses IDM (Intelligent Driver Model) for autonomous driving
2. Allows human takeover of the tracked agent via keyboard
3. Automatically controls non-tracked agents with IDM

The tracked agent can be switched by pressing 'Q', and the current tracked agent can be manually controlled with WASD keys.

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:24](), [metadrive/examples/drive_in_multi_agent_env.py:56]()

### Multi-Agent Interface Panel

When using sensors in multi-agent environments, the interface panel displays sensor outputs for the currently tracked agent:

```python
config = {
    "sensors": dict(rgb_camera=(RGBCamera, 400, 300)),
    "interface_panel": ["rgb_camera", "dashboard"]
}
```

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:54-55]()

---

## Top-Down Observation Pattern

### Multi-Channel Semantic Maps

The `TopDownMetaDrive` environment provides observations as multi-channel semantic maps instead of first-person images or lidar.

```mermaid
graph TB
    TopDownEnv["TopDownMetaDrive<br/>(env class)"]
    Config["config = {<br/>map: 'SSSS',<br/>traffic_density: 0.1,<br/>num_scenarios: 100<br/>}"]
    
    Reset["obs, _ = env.reset()"]
    ObsShape["obs.shape = (H, W, 5)<br/>(84, 84, 5) by default"]
    
    Channels["Channel Semantics:<br/>[0] Road and navigation<br/>[1] Ego now and previous pos<br/>[2] Neighbor at step t<br/>[3] Neighbor at step t-1<br/>[4] Neighbor at step t-2"]
    
    Render["env.render(<br/>mode='top_down',<br/>film_size=(2000, 2000)<br/>)"]
    
    MatplotlibVis["matplotlib visualization<br/>of individual channels"]
    
    TopDownEnv --> Config
    Config --> Reset
    Reset --> ObsShape
    ObsShape --> Channels
    Channels --> Render
    Channels --> MatplotlibVis
```

**Sources:** [metadrive/examples/top_down_metadrive.py:26-54](), [metadrive/examples/top_down_metadrive.py:59-73]()

### Top-Down Rendering Modes

The `render()` method supports two simultaneous rendering backends:

1. **Panda3D renderer** (3D visualization): Enabled with `use_render=True`
2. **Pygame renderer** (2D top-down): Enabled with `mode="top_down"`

Both can run simultaneously by setting both flags. The Pygame renderer is used to generate the multi-channel observation tensor, while Panda3D provides the 3D visualization window.

**Channel Interpretation:**
- **Channel 0**: Road network geometry and navigation waypoints
- **Channel 1**: Ego vehicle current position and trajectory history
- **Channels 2-4**: Neighboring vehicles at current and previous timesteps (temporal information)

This representation is useful for algorithms that benefit from spatial and temporal structure, such as convolutional neural networks.

**Sources:** [metadrive/examples/top_down_metadrive.py:61-78]()

---

## Control and Policy Patterns

### Expert Policy Integration

All examples use the `expert_takeover` mechanism to enable autonomous driving mode:

```mermaid
graph LR
    ManualControl["manual_control=True<br/>(in config)"]
    ExpertTakeover["agent.expert_takeover = True<br/>(after reset)"]
    
    KeyPress["Press 'T' key"]
    ToggleMode["Toggle expert_takeover<br/>(True ↔ False)"]
    
    ExpertOn["expert_takeover = True<br/>→ IDM Policy controls vehicle"]
    ExpertOff["expert_takeover = False<br/>→ Keyboard controls vehicle"]
    
    ManualControl --> ExpertTakeover
    ExpertTakeover --> KeyPress
    KeyPress --> ToggleMode
    ToggleMode --> ExpertOn
    ToggleMode --> ExpertOff
    ExpertOff --> KeyPress
    ExpertOn --> KeyPress
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:53](), [metadrive/examples/drive_in_single_agent_env.py:64]()

### Action Space

MetaDrive uses a continuous 2D action space:
- **Action[0]**: Steering angle (normalized to [-1, 1])
- **Action[1]**: Throttle/brake (normalized to [-1, 1], negative values for braking)

In manual control or expert mode, passing `[0, 0]` to `step()` is sufficient as the actual control comes from the keyboard or expert policy.

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:61](), [metadrive/examples/drive_in_multi_agent_env.py:66]()

---

## Rendering and Visualization Patterns

### Text Overlay Pattern

All example scripts use the `text` parameter of `render()` to display status information:

```python
env.render(
    text={
        "Auto-Drive (Switch mode: T)": "on" if env.current_track_agent.expert_takeover else "off",
        "Current Observation": args.observation,
        "Keyboard Control": "W,A,S,D",
    }
)
```

The text dictionary keys become labels, and values are displayed dynamically. This is useful for debugging and user guidance.

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:62-68](), [metadrive/examples/drive_in_multi_agent_env.py:70-76]()

### View Switching

In multi-agent environments, the default view is top-down. The script switches to third-person view:

```python
env.switch_to_third_person_view()
```

Users can also press 'B' during simulation to toggle between bird's-eye view and third-person view.

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:64]()

### Film Size Parameter

For top-down rendering, the `film_size` parameter controls the resolution of the rendered image:

```python
env.render(mode="top_down", film_size=(2000, 2000))
```

This is separate from the observation resolution and is used for high-resolution visualization.

**Sources:** [metadrive/examples/top_down_metadrive.py:78]()

---

## Example Script Execution Workflow

### Single-Agent Script Flow

```mermaid
graph TB
    Start["python drive_in_single_agent_env.py"]
    ArgParse["Parse --observation argument"]
    
    ConfigBase["Base config:<br/>use_render=True<br/>manual_control=True<br/>traffic_density=0.1<br/>num_scenarios=10000"]
    
    CheckArg{"observation<br/>== 'rgb_camera'?"}
    
    ConfigLidar["Use default config<br/>(lidar observation)"]
    ConfigImage["Update config:<br/>image_observation=True<br/>sensors={'rgb_camera': (RGBCamera, 400, 300)}<br/>interface_panel=['rgb_camera', 'dashboard']"]
    
    CreateEnv["env = MetaDriveEnv(config)"]
    
    TryBlock["try: block"]
    Reset["env.reset(seed=21)"]
    PrintHelp["print(HELP_MESSAGE)"]
    EnableExpert["env.agent.expert_takeover = True"]
    
    InfiniteLoop["Infinite step loop"]
    Step["env.step([0, 0])"]
    Render["env.render(text={...})"]
    PrintNav["print(info['navigation_command'])"]
    
    CheckCamera{"observation<br/>== 'rgb_camera'?"}
    ShowCV2["cv2.imshow('RGB Image', obs['image'][..., -1])"]
    
    CheckTerminate{"(tm or tc) and<br/>info['arrive_dest']?"}
    ResetNext["env.reset(env.current_seed + 1)<br/>Enable expert_takeover"]
    
    FinallyBlock["finally: block"]
    CloseEnv["env.close()"]
    
    Start --> ArgParse
    ArgParse --> ConfigBase
    ConfigBase --> CheckArg
    CheckArg -->|"No"| ConfigLidar
    CheckArg -->|"Yes"| ConfigImage
    ConfigLidar --> CreateEnv
    ConfigImage --> CreateEnv
    CreateEnv --> TryBlock
    TryBlock --> Reset
    Reset --> PrintHelp
    PrintHelp --> EnableExpert
    EnableExpert --> InfiniteLoop
    InfiniteLoop --> Step
    Step --> Render
    Render --> PrintNav
    PrintNav --> CheckCamera
    CheckCamera -->|"Yes"| ShowCV2
    CheckCamera -->|"No"| CheckTerminate
    ShowCV2 --> CheckTerminate
    CheckTerminate -->|"Yes"| ResetNext
    CheckTerminate -->|"No"| InfiniteLoop
    ResetNext --> InfiniteLoop
    TryBlock --> FinallyBlock
    FinallyBlock --> CloseEnv
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:20-78]()

### Multi-Agent Script Flow

```mermaid
graph TB
    Start["python drive_in_multi_agent_env.py"]
    ArgParse["Parse arguments:<br/>--env (environment type)<br/>--top_down (flag)"]
    
    EnvDict["envs = {<br/>'roundabout': MultiAgentRoundaboutEnv,<br/>'intersection': MultiAgentIntersectionEnv,<br/>'tollgate': MultiAgentTollgateEnv,<br/>'bottleneck': MultiAgentBottleneckEnv,<br/>'parkinglot': MultiAgentParkingLotEnv,<br/>'pgma': MultiAgentMetaDrive<br/>}"]
    
    SelectEnv["env_cls = envs[args.env]"]
    
    ConfigBase["config = {<br/>use_render: not args.top_down,<br/>crash_done: False,<br/>sensors: dict(rgb_camera=(RGBCamera, 400, 300)),<br/>interface_panel: ['rgb_camera', 'dashboard'],<br/>agent_policy: ManualControllableIDMPolicy<br/>}"]
    
    CreateEnv["env = env_cls(config)"]
    Reset["env.reset()"]
    PrintHelp["print(HELP_MESSAGE)"]
    SwitchView["env.switch_to_third_person_view()"]
    
    InfiniteLoop["Infinite step loop"]
    
    BuildActionDict["action_dict = {<br/>agent_id: [0, 0]<br/>for agent_id in env.agents.keys()<br/>}"]
    
    Step["obs, reward, tm, tc, info = env.step(action_dict)"]
    
    CheckTopDown{"args.top_down?"}
    
    RenderTopDown["env.render(<br/>mode='top_down',<br/>film_size=(800, 800)<br/>)"]
    
    RenderNormal["env.render(<br/>text={<br/>'Number of vehicles': len(env.agents),<br/>'Tracked agent': ...,<br/>...<br/>}<br/>)"]
    
    CheckReset{"tm['__all__']<br/>== True?"}
    
    ResetEnv["env.reset()"]
    
    Start --> ArgParse
    ArgParse --> EnvDict
    EnvDict --> SelectEnv
    SelectEnv --> ConfigBase
    ConfigBase --> CreateEnv
    CreateEnv --> Reset
    Reset --> PrintHelp
    PrintHelp --> SwitchView
    SwitchView --> InfiniteLoop
    InfiniteLoop --> BuildActionDict
    BuildActionDict --> Step
    Step --> CheckTopDown
    CheckTopDown -->|"Yes"| RenderTopDown
    CheckTopDown -->|"No"| RenderNormal
    RenderTopDown --> CheckReset
    RenderNormal --> CheckReset
    CheckReset -->|"Yes"| ResetEnv
    CheckReset -->|"No"| InfiniteLoop
    ResetEnv --> InfiniteLoop
```

**Sources:** [metadrive/examples/drive_in_multi_agent_env.py:26-83]()

---

## Common Patterns Summary

### Environment Lifecycle

| Phase | Single-Agent | Multi-Agent | Common Elements |
|-------|-------------|-------------|-----------------|
| **Import** | `from metadrive import MetaDriveEnv` | `from metadrive import MultiAgentMetaDrive` | Config dict preparation |
| **Instantiation** | `env = MetaDriveEnv(config)` | `env = MultiAgentMetaDrive(config)` | Config validation |
| **Reset** | `obs, info = env.reset(seed)` | `obs_dict, info_dict = env.reset()` | Returns obs and info |
| **Step** | `obs, r, tm, tc, info = env.step(action)` | `obs_dict, r_dict, tm_dict, tc_dict, info_dict = env.step(action_dict)` | Returns 5-tuple |
| **Render** | `env.render(text={...})` | `env.render(mode="top_down", text={...})` | Optional text overlay |
| **Cleanup** | `env.close()` | `env.close()` | Release resources |

### Configuration Best Practices

1. **For visual debugging**: Set `use_render=True` and `manual_control=True`
2. **For headless training**: Set `use_render=False` and `image_observation=True` with `enable_cuda=True`
3. **For multi-agent**: Use `agent_policy=ManualControllableIDMPolicy` for mixed manual/auto control
4. **For top-down observations**: Use `TopDownMetaDrive` environment class
5. **For scenario replay**: Use `ScenarioEnv` with dataset paths (see [Scenario Examples](#12.3))

### Expert Takeover Pattern

The expert takeover mechanism is consistent across all environment types:
```python
# After reset, enable expert mode
env.agent.expert_takeover = True  # Single-agent
env.current_track_agent.expert_takeover = True  # Multi-agent

# Toggle during simulation by pressing 'T'
# Check current state
if env.current_track_agent.expert_takeover:
    # Expert (IDM policy) is controlling
else:
    # Manual (keyboard) is controlling
```

**Sources:** [metadrive/examples/drive_in_single_agent_env.py:53](), [metadrive/examples/drive_in_safe_metadrive_env.py:19]()

---

# Page: Single-Agent Examples

# Single-Agent Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/examples/drive_in_multi_agent_env.py](metadrive/examples/drive_in_multi_agent_env.py)
- [metadrive/examples/drive_in_safe_metadrive_env.py](metadrive/examples/drive_in_safe_metadrive_env.py)
- [metadrive/examples/drive_in_single_agent_env.py](metadrive/examples/drive_in_single_agent_env.py)
- [metadrive/examples/top_down_metadrive.py](metadrive/examples/top_down_metadrive.py)

</details>



This page provides a detailed walkthrough of how to set up and use single-agent environments in MetaDrive. Single-agent environments represent the most basic configuration where a single vehicle is controlled by the user or an algorithm. For multi-agent environment examples, see [Multi-Agent Examples](#8.2), and for scenario-based environment examples, see [Scenario Examples](#8.3).

## Basic Single-Agent Environment Setup

MetaDrive provides a straightforward way to create and interact with single-agent environments. The standard approach uses the `MetaDriveEnv` class, which follows the OpenAI Gym interface.

```mermaid
flowchart TD
    A["User/Agent"] -->|"Actions (Steering, Acceleration)"|B["MetaDriveEnv"]
    B -->|"Observations, Rewards, Termination"|A
    B -->|"step(), reset()"|C["BaseEnv"]
    C -->D["EngineCore"]
    B -->E["Vehicle Agent"]
    B <-->F["Sensors"]
    F -->|"Generate"|G["Observations"]
    B -->|"Calculate"|H["Rewards"]
    B -->|"Check"|I["Termination Conditions"]
```

Here's a minimal example of creating and using a single-agent environment:

```python
from metadrive import MetaDriveEnv

# Create the environment with basic configuration
env = MetaDriveEnv({
    "use_render": True,
    "manual_control": True,
    "traffic_density": 0.1
})

# Reset the environment
obs, info = env.reset()

# Main loop
done = False
while not done:
    # Take action (here we use zero action - no movement)
    action = [0, 0]  # [steering, acceleration]
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Render the environment
    env.render()
    
    # Check if episode is done
    done = terminated or truncated

# Close the environment
env.close()
```

Sources: [metadrive/examples/drive_in_single_agent_env.py:20-78]()

## Environment Configuration Options

The `MetaDriveEnv` can be customized with a variety of configuration options to suit different needs:

| Configuration | Description | Default | Example Value |
|---------------|-------------|---------|--------------|
| `use_render` | Enable visual rendering | `False` | `True` |
| `manual_control` | Allow keyboard control | `False` | `True` |
| `traffic_density` | Density of traffic vehicles | `0.0` | `0.1` |
| `num_scenarios` | Number of different scenarios | `1` | `10000` |
| `map` | Predefined map or procedural generation | - | `4` (seven block) |
| `start_seed` | Random seed for reproducibility | - | `10` |
| `random_lane_width` | Randomize lane width | `False` | `True` |
| `random_lane_num` | Randomize number of lanes | `False` | `True` |
| `vehicle_config` | Vehicle-specific settings | `{}` | `dict(show_lidar=True)` |
| `on_continuous_line_done` | End episode on crossing continuous line | `True` | `False` |
| `out_of_route_done` | End episode when vehicle goes off route | `False` | `True` |

Here's an example of a more customized configuration:

```python
config = dict(
    use_render=True,
    manual_control=True,
    traffic_density=0.1,
    num_scenarios=10000,
    random_agent_model=False,
    random_lane_width=True,
    random_lane_num=True,
    on_continuous_line_done=False,
    out_of_route_done=True,
    vehicle_config=dict(show_lidar=True, show_navi_mark=False),
    map=4,  # seven block
    start_seed=10,
)
env = MetaDriveEnv(config)
```

Sources: [metadrive/examples/drive_in_single_agent_env.py:21-37]()

## Observation Types

MetaDrive supports multiple observation types that can be configured based on the learning task:

```mermaid
flowchart TD
    A["Environment Configuration"] -->|"Specify Observation Type"|B["MetaDriveEnv"]
    B -->|"Default"|C["LiDAR Observation"]
    B -->|"image_observation=True"|D["Camera Observation"]
    B -->|"Use TopDownMetaDrive"|E["Top-Down Observation"]
    
    C -->|"1D Vector"|F["Numpy Array"]
    D -->|"RGB Images"|G["Dict of Numpy Arrays"]
    E -->|"Semantic Maps"|H["Multi-Channel Array"]
    
    C -.->|"Uses"|I["LiDAR Sensor"]
    D -.->|"Uses"|J["RGBCamera Sensor"]
    E -.->|"Uses"|K["TopDownMultiChannel"]
```

### 1. LiDAR Observation (Default)

By default, MetaDrive uses a LiDAR observation, which returns a vector representation of the environment:

```python
from metadrive import MetaDriveEnv

env = MetaDriveEnv({
    "use_render": True,
    "manual_control": True
})
obs, info = env.reset()
# obs is a numpy array containing LiDAR readings
print("Observation shape:", obs.shape)
```

Sources: [metadrive/examples/drive_in_single_agent_env.py:57-59]()

### 2. RGB Camera Observation

For vision-based RL, you can configure the environment to provide camera observations:

```python
from metadrive import MetaDriveEnv
from metadrive.component.sensors.rgb_camera import RGBCamera

env = MetaDriveEnv({
    "use_render": True,
    "manual_control": True,
    "image_observation": True,
    "sensors": dict(rgb_camera=(RGBCamera, 400, 300)),
    "interface_panel": ["rgb_camera", "dashboard"]
})
obs, info = env.reset()
# obs is a dict with "image" key containing camera image
print("Observation structure:", {k: v.shape for k, v in obs.items()})
```

Sources: [metadrive/examples/drive_in_single_agent_env.py:41-48](), [metadrive/examples/drive_in_single_agent_env.py:54-56]()

### 3. Top-Down Observation

For a bird's eye view semantic representation, you can use the `TopDownMetaDrive` environment:

```python
from metadrive.envs.top_down_env import TopDownMetaDrive

env = TopDownMetaDrive({
    "map": "SSSS",
    "traffic_density": 0.1,
    "num_scenarios": 100,
})
obs, info = env.reset()
# obs is a multi-channel array containing semantic information
print("Top-down observation shape:", obs.shape)  # Typically (84, 84, 5)
```

The top-down observation consists of multiple channels, each representing different semantic information:
1. Road and navigation
2. Ego vehicle current and previous positions
3. Neighboring vehicles at current step
4. Neighboring vehicles at step t-1
5. Neighboring vehicles at step t-2

Sources: [metadrive/examples/top_down_metadrive.py:27-54](), [metadrive/examples/top_down_metadrive.py:57-89]()

## Safe MetaDrive Environment

MetaDrive also provides a "safe" environment variant that focuses on safety constraints and collision detection:

```python
from metadrive.tests.test_functionality.test_object_collision_detection import ComplexEnv

env = ComplexEnv({
    "use_render": True,
    "manual_control": True,
    "vehicle_config": {"show_navi_mark": False}
})
obs, info = env.reset()

# Main loop with safety metrics
while not done:
    action = [0, 0]  # [steering, acceleration]
    obs, reward, terminated, truncated, info = env.step(action)
    
    # Track safety metrics
    episode_cost = env.episode_cost
    env.render(text={"Total episode cost": episode_cost})
```

The safe environment tracks costs associated with unsafe actions, which can be useful for safe reinforcement learning approaches.

Sources: [metadrive/examples/drive_in_safe_metadrive_env.py:14-36]()

## Manual Control

MetaDrive allows for manual control of the vehicle, which is useful for testing and debugging:

```mermaid
flowchart LR
    A["User Input"] -->|"Keyboard (WASD)"|B["MetaDriveEnv"]
    B -->|"expert_takeover=True"|C["IDM Policy Controller"]
    B -->|"expert_takeover=False"|D["Manual Control"]
    C -->|"Generates"|E["Auto-Drive Actions"]
    D -->|"Translates to"|F["Vehicle Actions"]
    F -->G["Vehicle Movement"]
```

To enable manual control, set `manual_control=True` in the environment configuration. The default control scheme uses:
- W: Accelerate
- S: Brake/Reverse
- A: Steer left
- D: Steer right
- T: Toggle between auto-drive and manual control

When auto-drive is enabled (`expert_takeover=True`), the vehicle is controlled by an expert policy based on the Intelligent Driver Model (IDM).

Sources: [metadrive/examples/drive_in_single_agent_env.py:52-53](), [metadrive/examples/drive_in_single_agent_env.py:62-67]()

## Complete Example: Single-Agent Environment with Different Observation Types

Here's a complete example demonstrating how to set up a single-agent environment with the option to choose between LiDAR and RGB camera observations:

```python
import argparse
import numpy as np
from metadrive import MetaDriveEnv
from metadrive.component.sensors.rgb_camera import RGBCamera

# Parse command-line arguments
parser = argparse.ArgumentParser()
parser.add_argument("--observation", type=str, default="lidar", choices=["lidar", "rgb_camera"])
args = parser.parse_args()

# Configure environment based on observation type
config = dict(
    use_render=True,
    manual_control=True,
    traffic_density=0.1,
    num_scenarios=10000,
    random_lane_width=True,
    random_lane_num=True,
    start_seed=10,
)

if args.observation == "rgb_camera":
    config.update(
        dict(
            image_observation=True,
            sensors=dict(rgb_camera=(RGBCamera, 400, 300)),
            interface_panel=["rgb_camera", "dashboard"]
        )
    )

# Create and run environment
env = MetaDriveEnv(config)
try:
    obs, info = env.reset(seed=21)
    
    # Enable expert control initially
    env.agent.expert_takeover = True
    
    while True:
        # Take a zero action (environment will use manual control or expert policy)
        obs, reward, terminated, truncated, info = env.step([0, 0])
        
        # Render with information overlay
        env.render(
            text={
                "Auto-Drive (Switch mode: T)": "on" if env.current_track_agent.expert_takeover else "off",
                "Current Observation": args.observation,
                "Keyboard Control": "W,A,S,D",
            }
        )
        
        # Print navigation information
        print("Navigation information:", info["navigation_command"])
        
        # Reset if episode is done and destination reached
        if (terminated or truncated) and info["arrive_dest"]:
            env.reset(env.current_seed + 1)
            env.current_track_agent.expert_takeover = True
finally:
    env.close()
```

Sources: [metadrive/examples/drive_in_single_agent_env.py:20-78]()

## Tips for Using Single-Agent Environments

1. **Seed Management**: Use `start_seed` and `env.reset(seed=X)` to create reproducible scenarios.
2. **Observation Space**: Select the appropriate observation type based on your learning task:
   - LiDAR: Compact, vector-based representation (good for traditional RL)
   - RGB Camera: Visual information (good for vision-based RL)
   - Top-down: Semantic, bird's-eye view (good for studying spatial reasoning)
3. **Termination Conditions**: Configure when episodes should end using parameters like `on_continuous_line_done` and `out_of_route_done`.
4. **Vehicle Configuration**: Customize vehicle appearance and capabilities using the `vehicle_config` dictionary.
5. **Traffic**: Control traffic density with the `traffic_density` parameter (0.0 to 1.0).
6. **Maps**: Use predefined maps or procedural generation with parameters like `random_lane_width` and `random_lane_num`.

Sources: [metadrive/examples/drive_in_single_agent_env.py:21-37](), [metadrive/examples/top_down_metadrive.py:57-72]()

---

# Page: Multi-Agent Examples

# Multi-Agent Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/envs/marl_envs/marl_bottleneck.py](metadrive/envs/marl_envs/marl_bottleneck.py)
- [metadrive/envs/marl_envs/marl_inout_roundabout.py](metadrive/envs/marl_envs/marl_inout_roundabout.py)
- [metadrive/envs/marl_envs/marl_intersection.py](metadrive/envs/marl_envs/marl_intersection.py)
- [metadrive/envs/marl_envs/marl_tollgate.py](metadrive/envs/marl_envs/marl_tollgate.py)
- [metadrive/envs/marl_envs/multi_agent_metadrive.py](metadrive/envs/marl_envs/multi_agent_metadrive.py)
- [metadrive/examples/drive_in_multi_agent_env.py](metadrive/examples/drive_in_multi_agent_env.py)
- [metadrive/examples/drive_in_safe_metadrive_env.py](metadrive/examples/drive_in_safe_metadrive_env.py)
- [metadrive/examples/drive_in_single_agent_env.py](metadrive/examples/drive_in_single_agent_env.py)
- [metadrive/examples/top_down_metadrive.py](metadrive/examples/top_down_metadrive.py)

</details>



This page demonstrates how to use the multi-agent capabilities in MetaDrive, focusing on practical examples and usage patterns. For information about the architecture of multi-agent environments, see [Environment Types](#4.3).

## Overview of Multi-Agent Examples

MetaDrive provides several pre-configured multi-agent environments to simulate different traffic scenarios with multiple controllable agents. This page guides you through running these examples and understanding their configuration.

```mermaid
flowchart TD
    subgraph "MultiAgentMetaDrive Base Class"
        MAMD["MultiAgentMetaDrive"]
    end
    
    subgraph "Specialized Multi-Agent Environments"
        MAIN["MAIntersectionEnv"]
        MARO["MultiAgentRoundaboutEnv"]
        MATO["MultiAgentTollgateEnv"]
        MABO["MultiAgentBottleneckEnv"]
    end
    
    subgraph "Example Script"
        Example["drive_in_multi_agent_env.py"]
    end
    
    MAMD --> MAIN
    MAMD --> MARO
    MAMD --> MATO
    MAMD --> MABO
    
    Example --> MAIN
    Example --> MARO
    Example --> MATO
    Example --> MABO
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:65-188](), [metadrive/examples/drive_in_multi_agent_env.py:1-83]()

## Running the Multi-Agent Examples

MetaDrive provides a convenient script `drive_in_multi_agent_env.py` to demonstrate different multi-agent environments. You can run it with various predefined scenarios:

```bash
# Run the roundabout multi-agent environment
python -m metadrive.examples.drive_in_multi_agent_env --env roundabout

# Run the intersection multi-agent environment
python -m metadrive.examples.drive_in_multi_agent_env --env intersection

# Other options: tollgate, bottleneck, parkinglot, pgma
```

The example script creates the environment, sets up rendering, and allows you to control one of the agents while the rest follow IDM (Intelligent Driver Model) policies.

Sources: [metadrive/examples/drive_in_multi_agent_env.py:1-83]()

## Available Multi-Agent Environments

MetaDrive includes several specialized multi-agent environments, each representing a common traffic scenario:

| Environment | Description | Key Features |
|-------------|-------------|-------------|
| `MultiAgentRoundaboutEnv` | Multi-agent roundabout scenario | Multiple entry/exit points, circular traffic pattern |
| `MultiAgentIntersectionEnv` | Multi-agent intersection scenario | Traffic light, cross traffic patterns |
| `MultiAgentTollgateEnv` | Multi-agent tollgate scenario | Bottleneck with required stopping, lane merging |
| `MultiAgentBottleneckEnv` | Multi-agent bottleneck scenario | Lane number reduction, merging traffic |
| `MultiAgentParkingLotEnv` | Multi-agent parking lot scenario | Parking spots, low-speed navigation |
| `MultiAgentMetaDrive` | General multi-agent environment | Procedurally generated maps |

Sources: [metadrive/examples/drive_in_multi_agent_env.py:27-33](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:65-188]()

## Multi-Agent Environment Architecture

The multi-agent environments in MetaDrive follow a common architecture:

```mermaid
classDiagram
    class BaseEnv {
        +step()
        +reset()
    }
    
    class MetaDriveEnv {
        +step()
        +reset()
        +setup_engine()
    }
    
    class MultiAgentMetaDrive {
        +step()
        +_respawn_vehicles()
        +_respawn_single_vehicle()
        +done_function()
        +_after_vehicle_done()
        +setup_engine()
    }
    
    class MAIntersectionEnv {
        +setup_engine()
    }
    
    class MultiAgentRoundaboutEnv {
        +setup_engine()
    }
    
    class MultiAgentTollgateEnv {
        +setup_engine()
        +reward_function()
    }
    
    class MultiAgentBottleneckEnv {
        +setup_engine()
        +reward_function()
    }
    
    BaseEnv <|-- MetaDriveEnv
    MetaDriveEnv <|-- MultiAgentMetaDrive
    MultiAgentMetaDrive <|-- MAIntersectionEnv
    MultiAgentMetaDrive <|-- MultiAgentRoundaboutEnv
    MultiAgentMetaDrive <|-- MultiAgentTollgateEnv
    MultiAgentMetaDrive <|-- MultiAgentBottleneckEnv
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:65-188](), [metadrive/envs/marl_envs/marl_intersection.py:97-106](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:146-154](), [metadrive/envs/marl_envs/marl_tollgate.py:177-286](), [metadrive/envs/marl_envs/marl_bottleneck.py:81-139]()

## Default Configuration for Multi-Agent Environments

The base multi-agent environment (`MultiAgentMetaDrive`) comes with a default configuration that can be customized:

```python
MULTI_AGENT_METADRIVE_DEFAULT_CONFIG = dict(
    is_multi_agent=True,
    num_agents=15,
    random_agent_model=False,
    force_seed_spawn_manager=False,
    crash_done=True,
    out_of_road_done=True,
    delay_done=25,  # Keep dead vehicles for 5 seconds
    allow_respawn=True,
    horizon=1000,
    vehicle_config=dict(
        lidar=dict(num_lasers=72, distance=40, num_others=0),
        random_color=True,
        # ...
    ),
    # Reward settings
    out_of_road_penalty=10,
    crash_vehicle_penalty=10,
    crash_object_penalty=10,
    # ...
)
```

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:12-62]()

## The Multi-Agent Step Loop

The multi-agent environment follows a different step pattern than single-agent environments:

```mermaid
sequenceDiagram
    participant User
    participant MultiAgentEnv
    participant AgentManager
    participant SpawnManager
    
    User->>MultiAgentEnv: env.step(actions)
    MultiAgentEnv->>MultiAgentEnv: super().step(actions)
    MultiAgentEnv->>MultiAgentEnv: _after_vehicle_done()
    MultiAgentEnv->>AgentManager: _finish() for terminated agents
    MultiAgentEnv->>SpawnManager: get_available_respawn_places()
    MultiAgentEnv->>AgentManager: propose_new_vehicle()
    AgentManager-->>MultiAgentEnv: new_agent_id, vehicle, info
    MultiAgentEnv-->>User: observations, rewards, terminations, truncations, infos
```

Key points:
- Actions are passed as a dictionary with agent IDs as keys
- Returns observations, rewards, terminations, truncations, and infos as dictionaries
- Automatically respawns new agents if `allow_respawn=True`
- Checks for terminated agents and manages their cleanup

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:130-151](), [metadrive/envs/marl_envs/multi_agent_metadrive.py:176-188]()

## Example: Running a Simple Multi-Agent Simulation

Here's a minimal example of running a multi-agent environment:

```python
from metadrive import MultiAgentRoundaboutEnv

# Create the environment
env = MultiAgentRoundaboutEnv({
    "num_agents": 10,
    "use_render": True,
    "vehicle_config": {
        "lidar": {"num_lasers": 72, "distance": 40}
    }
})

# Reset the environment
obs, _ = env.reset()

# Run the simulation
for i in range(1000):
    # Create an action for each agent
    actions = {agent_id: [0, 1] for agent_id in env.agents.keys()}
    
    # Step the environment
    obs, rewards, terminations, truncations, infos = env.step(actions)
    
    # Render
    env.render()
    
    # Check if all agents are done
    if terminations["__all__"]:
        obs, _ = env.reset()

# Close the environment
env.close()
```

Sources: [metadrive/examples/drive_in_multi_agent_env.py:50-83](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:263-309]()

## Specialized Multi-Agent Environments

### Intersection Environment

The intersection environment simulates a four-way intersection with multiple agents:

```mermaid
flowchart TD
    subgraph "MAIntersectionEnv"
        MAIEnv["MultiAgentIntersectionEnv"]
        MAIMap["MAIntersectionMap"]
        MAIMapManager["MAIntersectionPGMapManager"]
        MAISpawnManager["MAIntersectionSpawnManager"]
    end
    
    MAIEnv --> MAIMapManager
    MAIEnv --> MAISpawnManager
    MAIMapManager --> MAIMap
    
    subgraph "Map Components"
        FirstBlock["FirstPGBlock"]
        Intersection["InterSection"]
    end
    
    MAIMap --> FirstBlock
    MAIMap --> Intersection
```

Key features:
- Four-way intersection with customizable lane numbers
- Option to enable/disable U-turns
- Custom spawn roads from all directions
- Lane-based navigation

Sources: [metadrive/envs/marl_envs/marl_intersection.py:12-24](), [metadrive/envs/marl_envs/marl_intersection.py:27-68](), [metadrive/envs/marl_envs/marl_intersection.py:97-106]()

### Roundabout Environment

The roundabout environment simulates a traffic roundabout with multiple entry and exit points:

```mermaid
flowchart TD
    subgraph "MultiAgentRoundaboutEnv"
        MAROEnv["MultiAgentRoundaboutEnv"]
        MAROMap["MARoundaboutMap"]
        MAROMapManager["MARoundaboutPGMapManager"]
        RoundSpawnManager["RoundaboutSpawnManager"]
    end
    
    MAROEnv --> MAROMapManager
    MAROEnv --> RoundSpawnManager
    MAROMapManager --> MAROMap
    
    subgraph "Map Components"
        FirstBlock["FirstPGBlock"]
        Roundabout["Roundabout"]
    end
    
    MAROMap --> FirstBlock
    MAROMap --> Roundabout
```

Key features:
- Circular traffic pattern with multiple entries and exits
- Configurable roundabout size and lane numbers
- Specialized navigation for circular traffic

Sources: [metadrive/envs/marl_envs/marl_inout_roundabout.py:12-24](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:27-60](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:146-154]()

### Tollgate Environment

The tollgate environment introduces a tollgate scenario where vehicles must pass through a tollgate:

```mermaid
flowchart TD
    subgraph "MultiAgentTollgateEnv"
        MATOEnv["MultiAgentTollgateEnv"]
        MATOMap["MATollGateMap"]
        MATOMapManager["MATollGatePGMapManager"]
        StayTimeManager["StayTimeManager"]
    end
    
    MATOEnv --> MATOMapManager
    MATOEnv --> StayTimeManager
    MATOMapManager --> MATOMap
    
    subgraph "Map Components"
        FirstBlock["FirstPGBlock"]
        Split["Split Block"]
        TollGate["TollGate Block"]
        Merge["Merge Block"]
    end
    
    MATOMap --> FirstBlock
    MATOMap --> Split
    MATOMap --> TollGate
    MATOMap --> Merge
```

Key features:
- Tollgate with required stopping
- Lane expansion before tollgate and merge after
- Custom reward for proper stopping behavior
- Time tracking for stop duration

Sources: [metadrive/envs/marl_envs/marl_tollgate.py:15-26](), [metadrive/envs/marl_envs/marl_tollgate.py:113-162](), [metadrive/envs/marl_envs/marl_tollgate.py:177-286]()

### Bottleneck Environment

The bottleneck environment simulates a road with a reduced number of lanes:

```mermaid
flowchart TD
    subgraph "MultiAgentBottleneckEnv"
        MABOEnv["MultiAgentBottleneckEnv"]
        MABOMap["MABottleneckMap"]
        MABOMapManager["MABottleneckPGMapManager"]
    end
    
    MABOEnv --> MABOMapManager
    MABOMapManager --> MABOMap
    
    subgraph "Map Components"
        FirstBlock["FirstPGBlock"]
        Merge["Merge Block"]
        Split["Split Block"]
    end
    
    MABOMap --> FirstBlock
    MABOMap --> Merge
    MABOMap --> Split
```

Key features:
- Lane reduction creating a traffic bottleneck
- Lane merging and splitting
- Specific reward for smooth merging behavior

Sources: [metadrive/envs/marl_envs/marl_bottleneck.py:10-24](), [metadrive/envs/marl_envs/marl_bottleneck.py:28-66](), [metadrive/envs/marl_envs/marl_bottleneck.py:81-139]()

## Observations and Actions

### Multi-Agent Observations

In multi-agent environments, observations are returned as a dictionary with agent IDs as keys:

```python
observations = {
    "agent0": array(...),  # Observation for agent0
    "agent1": array(...),  # Observation for agent1
    # ...
}
```

The observation for each agent is the same as in single-agent environments, typically including:
- Vehicle state information (speed, heading, etc.)
- Lidar readings
- Navigation information

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:173-174]()

### Multi-Agent Actions

Actions are passed to the environment as a dictionary:

```python
actions = {
    "agent0": [steering, acceleration],  # Action for agent0
    "agent1": [steering, acceleration],  # Action for agent1
    # ...
}
```

Each action is a 2-element array with:
- `[0]`: Steering ([-1, 1], left to right)
- `[1]`: Acceleration ([-1, 1], brake to accelerate)

Sources: [metadrive/examples/drive_in_multi_agent_env.py:66]()

## Agent Management in Multi-Agent Environments

The `MultiAgentMetaDrive` class manages agents through:

```mermaid
flowchart LR
    subgraph "Engine"
        AgentManager["AgentManager"]
        SpawnManager["SpawnManager"]
    end
    
    subgraph "MultiAgentEnv"
        Step["env.step()"]
        Reset["env.reset()"]
        RespawnVehicles["_respawn_vehicles()"]
        RespawnSingle["_respawn_single_vehicle()"]
    end
    
    Step --> RespawnVehicles
    RespawnVehicles --> RespawnSingle
    RespawnSingle --> SpawnManager
    SpawnManager -- "get_available_respawn_places()" --> RespawnSingle
    RespawnSingle --> AgentManager
    AgentManager -- "propose_new_vehicle()" --> RespawnSingle
    Reset --> AgentManager
```

Key features:
- Automatic respawning of agents when `allow_respawn=True`
- Delayed removal of terminated agents via `delay_done`
- Tracking of active agents through `self.agents`
- Agent lifecycle management through `AgentManager`

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:153-212]()

## Creating Custom Multi-Agent Scenarios

To create a custom multi-agent scenario, extend the `MultiAgentMetaDrive` class:

1. Define a custom map class (extending `PGMap`)
2. Create a custom map manager (extending `PGMapManager`)
3. Create your environment class (extending `MultiAgentMetaDrive`)
4. Override `setup_engine()` to register your custom managers
5. Define custom configs

Example structure:

```python
class MyCustomMap(PGMap):
    def _generate(self):
        # Create your map layout here
        pass

class MyCustomMapManager(PGMapManager):
    def reset(self):
        # Custom map loading logic
        pass

class MyCustomMultiAgentEnv(MultiAgentMetaDrive):
    @staticmethod
    def default_config():
        return MultiAgentMetaDrive.default_config().update(MY_CUSTOM_CONFIG)
        
    def setup_engine(self):
        super().setup_engine()
        self.engine.update_manager("map_manager", MyCustomMapManager())
```

Sources: [metadrive/envs/marl_envs/marl_intersection.py:97-106](), [metadrive/envs/marl_envs/marl_inout_roundabout.py:146-154](), [metadrive/envs/marl_envs/marl_tollgate.py:177-286](), [metadrive/envs/marl_envs/marl_bottleneck.py:81-139]()

## Visualizing Multi-Agent Scenarios

The multi-agent examples support two visualization methods:

1. **3D rendering** (default): Provides a 3D view of the environment
2. **Top-down rendering**: Use the `--top_down` flag for a 2D bird's-eye view

```bash
# Run with top-down view
python -m metadrive.examples.drive_in_multi_agent_env --env roundabout --top_down
```

You can switch between tracking different agents by pressing the 'Q' key.

Sources: [metadrive/examples/drive_in_multi_agent_env.py:38-41](), [metadrive/examples/drive_in_multi_agent_env.py:69-76]()

## Common Issues and Troubleshooting

- **Agent collisions**: By default, `crash_done=True`, meaning agents will terminate when they crash. Set `crash_done=False` to keep them active.
- **No rendering**: Make sure to set `use_render=True` in the environment config.
- **Performance issues**: Reduce `num_agents` or simplify sensors (reduce lidar rays) for better performance.
- **Agent stuck**: The bottleneck and tollgate scenarios can cause traffic jams. Consider reducing the number of agents.

Sources: [metadrive/envs/marl_envs/multi_agent_metadrive.py:22-24](), [metadrive/examples/drive_in_multi_agent_env.py:52-53]()

---

# Page: Scenario Examples

# Scenario Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [metadrive/base_class/base_object.py](metadrive/base_class/base_object.py)
- [metadrive/component/traffic_participants/base_traffic_participant.py](metadrive/component/traffic_participants/base_traffic_participant.py)
- [metadrive/component/traffic_participants/cyclist.py](metadrive/component/traffic_participants/cyclist.py)
- [metadrive/component/traffic_participants/pedestrian.py](metadrive/component/traffic_participants/pedestrian.py)
- [metadrive/examples/drive_in_multi_agent_env.py](metadrive/examples/drive_in_multi_agent_env.py)
- [metadrive/examples/drive_in_safe_metadrive_env.py](metadrive/examples/drive_in_safe_metadrive_env.py)
- [metadrive/examples/drive_in_single_agent_env.py](metadrive/examples/drive_in_single_agent_env.py)
- [metadrive/examples/run_scenario_online_env.py](metadrive/examples/run_scenario_online_env.py)
- [metadrive/examples/top_down_metadrive.py](metadrive/examples/top_down_metadrive.py)
- [metadrive/tests/test_env/test_metadrive_env.py](metadrive/tests/test_env/test_metadrive_env.py)
- [metadrive/tests/test_env/test_scenario_online_env.py](metadrive/tests/test_env/test_scenario_online_env.py)
- [metadrive/tests/test_env/test_waymo_env.py](metadrive/tests/test_env/test_waymo_env.py)
- [metadrive/tests/test_functionality/test_nondeterminism.py](metadrive/tests/test_functionality/test_nondeterminism.py)
- [metadrive/tests/vis_functionality/vis_pedestrian.py](metadrive/tests/vis_functionality/vis_pedestrian.py)

</details>



## Purpose and Scope

This page documents example scripts and usage patterns for scenario-based environments, which replay real-world driving scenarios from datasets like Waymo Open Motion Dataset and nuScenes. These examples demonstrate how to load recorded trajectories, configure ego car policies, and interact with scenario environments.

For information about procedural environment examples, see [Single-Agent Examples](#12.1) and [Multi-Agent Examples](#12.2). For details on the scenario data format and loading system, see [Scenario System](#10).

---

## Scenario Environment Types

MetaDrive provides two environment classes for working with real-world scenarios:

| Environment | Use Case | Scenario Selection | Configuration |
|------------|----------|-------------------|---------------|
| `ScenarioEnv` | Fixed dataset replay | Seed-based selection from dataset | `data_directory`, `num_scenarios` |
| `ScenarioOnlineEnv` | Programmatic scenario loading | Call `set_scenario()` with `ScenarioDescription` | No dataset directory needed |

**Key Difference**: `ScenarioEnv` loads scenarios from a dataset directory at initialization and selects them by seed during `reset()`. `ScenarioOnlineEnv` accepts scenario descriptions dynamically via `set_scenario()`, enabling integration with external scenario generation algorithms.

Sources: [metadrive/examples/run_scenario_online_env.py:1-46](), [metadrive/tests/test_env/test_waymo_env.py:12-44](), [metadrive/tests/test_env/test_scenario_online_env.py:13-42]()

---

## ScenarioEnv: Dataset-Based Replay

### Basic Configuration

`ScenarioEnv` loads scenarios from a dataset directory containing `summary.pkl` and `mapping.pkl` files (see [Scenario Data Manager](#10.2)).

```python
from metadrive.envs.scenario_env import ScenarioEnv
from metadrive.policy.replay_policy import ReplayEgoCarPolicy
from metadrive.engine.asset_loader import AssetLoader

env = ScenarioEnv({
    "data_directory": AssetLoader.file_path(
        AssetLoader.asset_path, "waymo", unix_style=False
    ),
    "num_scenarios": 3,
    "agent_policy": ReplayEgoCarPolicy,
    "use_render": True,
    "show_crosswalk": True,
    "show_sidewalk": True,
})
```

### Seed-Based Scenario Selection

The environment selects scenarios using seeds passed to `reset()`:

```python
for seed in range(num_scenarios):
    env.reset(seed=seed)
    for i in range(1000):
        o, r, tm, tc, info = env.step([1.0, 0.])
        if tm or tc:
            print(f"Track length: {info['track_length']}")
            break
```

Each seed corresponds to a specific scenario ID from the dataset. The mapping is loaded from `mapping.pkl` at initialization.

Sources: [metadrive/tests/test_env/test_waymo_env.py:12-44]()

---

## ScenarioOnlineEnv: Programmatic Scenario Loading

### Loading Individual Scenarios

`ScenarioOnlineEnv` accepts scenarios via `set_scenario()`, which takes a `ScenarioDescription` dictionary:

```mermaid
graph TB
    subgraph "Dataset Loading"
        DatasetDir["Dataset Directory<br/>(waymo/ or nuscenes/)"]
        Summary["read_dataset_summary()<br/>Returns: summary, scenario_ids, mapping"]
        Mapping["mapping.pkl<br/>{file_name: file_path}"]
    end
    
    subgraph "Scenario Reading"
        FilePath["Path<br/>path / file_path / file_name"]
        ReadScenario["read_scenario_data()<br/>Returns: ScenarioDescription dict"]
        ScenarioDesc["ScenarioDescription<br/>{id, tracks, map_features, ...}"]
    end
    
    subgraph "Environment Setup"
        OnlineEnv["ScenarioOnlineEnv"]
        SetScenario["env.set_scenario(scenario_description)"]
        Reset["env.reset()"]
        Step["env.step([action])"]
    end
    
    DatasetDir --> Summary
    Summary --> Mapping
    Mapping --> FilePath
    FilePath --> ReadScenario
    ReadScenario --> ScenarioDesc
    ScenarioDesc --> SetScenario
    OnlineEnv --> SetScenario
    SetScenario --> Reset
    Reset --> Step
    
    style ScenarioDesc fill:#f9f9f9
    style OnlineEnv fill:#f9f9f9
```

**Scenario Loading Workflow**

### Example: Iterating Through Dataset

```python
from metadrive.envs.scenario_env import ScenarioOnlineEnv
from metadrive.policy.replay_policy import ReplayEgoCarPolicy
from metadrive.scenario.utils import read_dataset_summary, read_scenario_data
import pathlib

path = pathlib.Path(AssetLoader.file_path(
    AssetLoader.asset_path, "waymo", unix_style=False
))
summary, scenario_ids, mapping = read_dataset_summary(path)

env = ScenarioOnlineEnv(config=dict(
    use_render=True,
    agent_policy=ReplayEgoCarPolicy,
))

for file_name, file_path in mapping.items():
    full_path = path / file_path / file_name
    scenario_description = read_scenario_data(full_path)
    
    env.set_scenario(scenario_description)
    env.reset()
    
    for i in range(1000):
        o, r, tm, tc, info = env.step([1.0, 0.])
        if tm or tc:
            break
```

This pattern enables:
- Processing specific scenarios from a dataset
- Loading scenarios generated by external algorithms
- Filtering scenarios based on summary metadata

Sources: [metadrive/examples/run_scenario_online_env.py:1-46](), [metadrive/tests/test_env/test_scenario_online_env.py:13-42]()

---

## Ego Car Policy Selection

Scenario environments support multiple ego car control policies:

```mermaid
graph LR
    subgraph "Policy Types"
        ReplayPolicy["ReplayEgoCarPolicy<br/>Exact trajectory replay"]
        TrajectoryIDM["TrajectoryIDMPolicy<br/>IDM with waypoint following"]
        Manual["ManualControlPolicy<br/>Human control"]
    end
    
    subgraph "Data Requirements"
        RecordedTrajectory["Recorded Trajectory<br/>Position, heading, velocity"]
        Waypoints["Waypoint List<br/>Reference path"]
        UserInput["Keyboard/Controller<br/>Real-time input"]
    end
    
    subgraph "Traffic Configuration"
        NoTraffic["no_traffic: True<br/>Ego car only"]
        WithTraffic["no_traffic: False<br/>Replay background traffic"]
    end
    
    ReplayPolicy --> RecordedTrajectory
    TrajectoryIDM --> Waypoints
    Manual --> UserInput
    
    ReplayPolicy -.->|Recommended| WithTraffic
    TrajectoryIDM -.->|Recommended| NoTraffic
    Manual -.->|Optional| WithTraffic
    
    style ReplayPolicy fill:#f9f9f9
    style TrajectoryIDM fill:#f9f9f9
```

**Policy Selection Guide**

### ReplayEgoCarPolicy

Replays the exact recorded trajectory from the scenario data. Provides deterministic, high-fidelity replay of the original behavior.

**Configuration:**
```python
env = ScenarioEnv({
    "agent_policy": ReplayEgoCarPolicy,
    "no_traffic": False,  # Include background traffic
})
```

**Behavior:**
- Reads position, heading, and velocity from `scenario["tracks"][sdc_track_index]`
- Sets vehicle state directly via `parse_object_state()`
- Terminates when reaching destination or trajectory end
- Background traffic follows recorded trajectories via `ReplayTrafficParticipantPolicy`

**Use Cases:**
- Validating scenario rendering accuracy
- Analyzing sensor observations at specific trajectory points
- Debugging scenario loading

Sources: [metadrive/tests/test_env/test_waymo_env.py:11-44](), [metadrive/policy/replay_policy.py]()

### TrajectoryIDMPolicy

Follows a reference trajectory using Intelligent Driver Model (IDM) for longitudinal control and PID steering for lateral control. Provides more realistic, physics-based behavior.

**Configuration:**
```python
TrajectoryIDMPolicy.NORMAL_SPEED = 30  # Target speed in m/s

env = ScenarioEnv({
    "agent_policy": TrajectoryIDMPolicy,
    "no_traffic": True,  # Disable traffic for cleaner testing
})
```

**Behavior:**
- Extracts waypoints from ego car's recorded trajectory
- Uses IDM for acceleration/braking based on leading vehicle
- Uses PID controller for steering to follow waypoints
- Respects traffic dynamics and collision avoidance

**Use Cases:**
- Testing planning algorithms with realistic control
- Evaluating behavior under different traffic conditions
- Sim-to-real transfer experiments

Sources: [metadrive/tests/test_env/test_waymo_env.py:11-44](), [metadrive/policy/idm_policy.py]()

---

## Dataset-Specific Considerations

### Waymo Open Motion Dataset

**Directory Structure:**
```
waymo/
├── summary.pkl          # Dataset metadata
├── mapping.pkl          # {scenario_file: subdirectory}
├── train/
│   ├── sd_scenario_001.pkl
│   ├── sd_scenario_002.pkl
│   └── ...
└── validation/
    └── ...
```

**Features:**
- High-quality LiDAR and camera data
- 8-second scenarios at 10 Hz
- Rich map annotations (crosswalks, sidewalks, road edges)

**Configuration:**
```python
env = ScenarioEnv({
    "data_directory": AssetLoader.file_path(
        AssetLoader.asset_path, "waymo", unix_style=False
    ),
    "show_crosswalk": True,
    "show_sidewalk": True,
})
```

### nuScenes Dataset

**Directory Structure:**
```
nuscenes/
├── summary.pkl
├── mapping.pkl
└── scenes/
    ├── sd_scene_001.pkl
    └── ...
```

**Features:**
- Multi-modal sensor suite
- Singapore and Boston environments
- 20-second scenarios at 2 Hz

Both datasets are loaded identically via `ScenarioEnv` or `ScenarioOnlineEnv`. The environment automatically handles format differences.

Sources: [metadrive/tests/test_env/test_scenario_online_env.py:12-42](), [metadrive/tests/test_env/test_waymo_env.py:14-24]()

---

## Traffic Participants in Scenarios

Scenario environments spawn pedestrians, cyclists, and other vehicles from recorded data:

```mermaid
graph TB
    subgraph "Scenario Data"
        Tracks["scenario['tracks']<br/>Dict[track_id, track_data]"]
        TrackType["track['type']<br/>VEHICLE / PEDESTRIAN / CYCLIST"]
        TrackState["track['state']['position', 'heading', ...]"]
    end
    
    subgraph "Object Creation"
        ScenarioTrafficMgr["ScenarioTrafficManager<br/>spawn_object()"]
        ObjectFactory{"Object Type?"}
        Vehicle["BaseVehicle"]
        Pedestrian["Pedestrian / PedestrianBoundingBox"]
        Cyclist["Cyclist / CyclistBoundingBox"]
    end
    
    subgraph "Physics & Rendering"
        BulletShape["Collision Shape<br/>Cylinder / Box"]
        VisualModel["3D Model<br/>scene.gltf / box.bam"]
        ReplayPolicy["ReplayTrafficParticipantPolicy<br/>set_velocity()"]
    end
    
    Tracks --> TrackType
    TrackType --> ScenarioTrafficMgr
    ScenarioTrafficMgr --> ObjectFactory
    ObjectFactory -->|VEHICLE| Vehicle
    ObjectFactory -->|PEDESTRIAN| Pedestrian
    ObjectFactory -->|CYCLIST| Cyclist
    
    Pedestrian --> BulletShape
    Cyclist --> BulletShape
    BulletShape --> VisualModel
    
    TrackState --> ReplayPolicy
    ReplayPolicy --> Vehicle
    ReplayPolicy --> Pedestrian
    ReplayPolicy --> Cyclist
    
    style ScenarioTrafficMgr fill:#f9f9f9
    style ReplayPolicy fill:#f9f9f9
```

**Traffic Participant Lifecycle**

### Pedestrian Spawning

Pedestrians can be rendered with animated models or simple bounding boxes:

**Full Model (with animation):**
- Class: `Pedestrian`
- Collision shape: `BulletCylinderShape(radius=0.35, height=1.75)`
- Visual model: `scene.gltf` with walking animation
- Animation rate adjusts based on speed

**Bounding Box:**
- Class: `PedestrianBoundingBox`
- Collision shape: `BulletBoxShape` sized to pedestrian dimensions
- Visual model: Colored box for debugging

Configuration:
```python
# Enable pedestrian details in scenario
env = ScenarioEnv({
    "show_pedestrian": True,  # Render pedestrians
    "pedestrian_bounding_box": False,  # Use full models
})
```

Sources: [metadrive/component/traffic_participants/pedestrian.py:16-135](), [metadrive/component/traffic_participants/pedestrian.py:137-291]()

### Cyclist Spawning

Similar to pedestrians, cyclists support full models and bounding boxes:

**Full Model:**
- Class: `Cyclist`
- Collision shape: `BulletBoxShape(width=0.4, length=1.75, height=1.75)`
- Visual model: `bicycle/scene.gltf`

**Bounding Box:**
- Class: `CyclistBoundingBox`
- Colored red for visual distinction from pedestrians (green)

Sources: [metadrive/component/traffic_participants/cyclist.py:11-63](), [metadrive/component/traffic_participants/cyclist.py:65-219]()

### Velocity Control

All traffic participants update velocity via `set_velocity()`:

```python
# Example: Setting pedestrian velocity from replay data
pedestrian.set_velocity(
    direction=[vx, vy],  # World coordinates
    value=speed,         # Magnitude in m/s
    in_local_frame=False
)
```

The `ReplayTrafficParticipantPolicy` calls this method each step to match recorded trajectories. The `standup()` method ensures participants remain upright (roll=0, pitch=0) despite physics collisions.

Sources: [metadrive/component/traffic_participants/pedestrian.py:71-100](), [metadrive/component/traffic_participants/base_traffic_participant.py:56-68]()

---

## Common Configuration Patterns

### Minimal Replay Configuration

```python
env = ScenarioEnv({
    "data_directory": "<path_to_waymo_or_nuscenes>",
    "num_scenarios": 100,
    "agent_policy": ReplayEgoCarPolicy,
    "use_render": False,  # Headless for fast data collection
})
```

### Interactive Visualization

```python
env = ScenarioEnv({
    "data_directory": "<path>",
    "num_scenarios": 10,
    "agent_policy": TrajectoryIDMPolicy,
    "use_render": True,
    "manual_control": False,
    "show_crosswalk": True,
    "show_sidewalk": True,
    "show_interface": True,
})
```

### Debugging Traffic Participants

```python
env = ScenarioEnv({
    "data_directory": "<path>",
    "agent_policy": ReplayEgoCarPolicy,
    "use_render": True,
    "show_coordinates": True,  # Show XYZ axes on objects
    "pedestrian_bounding_box": True,  # Use boxes for clarity
    "cyclist_bounding_box": True,
    "show_contour": True,  # Draw bounding box outlines
})
```

### Store Map Memory Optimization

```python
env = ScenarioEnv({
    "data_directory": "<path>",
    "store_map": True,  # Cache map data between episodes
    "num_scenarios": 3,
})

# Run multiple iterations over same scenarios
for _ in range(10):
    for seed in range(3):
        env.reset(seed=seed)
        # ... run episode
```

The `store_map=True` option caches map data after first load, reducing memory allocation churn when replaying the same scenarios repeatedly. This is verified in [metadrive/tests/test_env/test_waymo_env.py:46-89]() to have stable memory usage across iterations.

Sources: [metadrive/tests/test_env/test_waymo_env.py:12-89](), [metadrive/examples/run_scenario_online_env.py:1-46]()

---

## Ego Car Color Convention

In scenario environments, the ego car (self-driving car under control) is always rendered with a green color to distinguish it from background traffic:

```python
# After reset, verify ego car color
assert env.agent.panda_color == get_color_palette()[2]  # Green
```

Background vehicles receive random colors from the palette (excluding green). This convention aids in visual debugging and demonstration.

Sources: [metadrive/tests/test_env/test_waymo_env.py:41](), [metadrive/tests/test_env/test_scenario_online_env.py:39](), [metadrive/tests/test_env/test_metadrive_env.py:62]()

---

## Testing and Validation

### Arrival Destination Validation

Scenario environments expect the ego car to reach its destination within the scenario duration:

```python
o, r, tm, tc, info = env.step(action)
if tm or tc:
    assert info["arrive_dest"], "Failed to reach destination"
    print(f"Success! Track length: {info['track_length']}")
```

For `ReplayEgoCarPolicy`, this should always succeed (as it replays the original trajectory). For `TrajectoryIDMPolicy`, arrival depends on traffic interactions and control accuracy.

### Memory Leak Testing

When running scenarios repeatedly (e.g., for curriculum learning), monitor memory usage:

```python
import psutil
import os

process = psutil.Process(os.getpid())
memory_mb = process.memory_info().rss / 1024 / 1024

# Expect stable memory usage across iterations
assert np.std(memory_samples) < 2, "Memory leak detected"
```

The `store_map=True` option helps maintain stable memory usage by caching map data rather than reallocating it each episode.

Sources: [metadrive/tests/test_env/test_waymo_env.py:46-89]()

---

## Summary

Scenario examples demonstrate two primary usage patterns:

1. **Fixed Dataset Replay** (`ScenarioEnv`): Load scenarios from Waymo/nuScenes datasets using seed-based selection. Suitable for benchmark evaluation and curriculum learning.

2. **Dynamic Scenario Loading** (`ScenarioOnlineEnv`): Set scenarios programmatically via `set_scenario()`. Suitable for generated scenarios or selective filtering.

Both support `ReplayEgoCarPolicy` (exact replay) and `TrajectoryIDMPolicy` (physics-based following), along with rich rendering of traffic participants including pedestrians and cyclists.

For implementation details on the scenario data format, see [ScenarioDescription Format](#10.1). For policy implementations, see [Replay Policies](#9.2).

---

# Page: Development and Build System

# Development and Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



This document describes the build system, testing infrastructure, and CI/CD pipelines for MetaDrive. It covers package configuration, version management, asset handling, automated testing, and the release process for contributors and maintainers.

For information about installation and setup from a user perspective, see [Installation and Setup](#2). For information about the runtime asset loading system, see [Asset Management](#11.1).

## Package Structure and Build Configuration

MetaDrive uses setuptools for package management with a standard Python package structure. The build configuration is defined in [setup.py:1-132]() which orchestrates version management, dependency specification, and package metadata.

### Version Management System

Version synchronization between code and assets is critical for MetaDrive's operation. The system maintains two separate version numbers that must match:

```mermaid
graph TB
    subgraph "Version Sources"
        VersionPy["version.py<br/>VERSION constant"]
        AssetVersionTxt["assets/version.txt<br/>Asset version string"]
    end
    
    subgraph "Build Process"
        SetupPy["setup.py<br/>get_version()"]
        PullAsset["pull_asset.py<br/>ASSET_URL construction"]
    end
    
    subgraph "Runtime Checks"
        AssetLoader["AssetLoader<br/>should_update_asset()"]
        AssetVersionFunc["asset_version()<br/>Read from file"]
    end
    
    subgraph "Release Artifacts"
        PyPI["PyPI Package<br/>version x.y.z"]
        GitHubRelease["GitHub Release<br/>tag: MetaDrive-x.y.z<br/>assets.zip"]
    end
    
    VersionPy --> SetupPy
    VersionPy --> PullAsset
    VersionPy --> AssetLoader
    
    AssetVersionTxt --> AssetVersionFunc
    AssetVersionFunc --> AssetLoader
    
    SetupPy --> PyPI
    PullAsset --> GitHubRelease
    VersionPy --> GitHubRelease
    
    AssetLoader -->|"Mismatch triggers<br/>asset download"| PullAsset
```

**Sources:** [metadrive/version.py:1-19](), [setup.py:11-18](), [metadrive/engine/asset_loader.py:93-104]()

The version workflow operates as follows:

| Component | File | Function | Purpose |
|-----------|------|----------|---------|
| Code Version | `metadrive/version.py` | `VERSION` constant | Defines package version used by setup.py and asset URLs |
| Asset Version | `assets/version.txt` | Read by `asset_version()` | Records the version of downloaded assets |
| Version Check | `AssetLoader` | `should_update_asset()` | Compares code version with asset version at runtime |
| Asset URL | `pull_asset.py` | `ASSET_URL` | Constructs GitHub release URL using VERSION |

The `get_version()` function in [setup.py:11-15]() reads the version by executing `metadrive/version.py` in an isolated context:

```python
def get_version():
    context = {}
    with open('./metadrive/version.py', 'r') as file:
        exec(file.read(), context)
    return context['VERSION']
```

At runtime, [metadrive/version.py:6-18]() validates that asset files exist and match the expected version:

```python
def asset_version():
    root_dir = Path(__file__).parent
    asset_path = root_dir / "assets"
    asset_version_path = asset_path / "version.txt"
    if not asset_version_path.exists():
        raise ValueError("Asset version file does not exist!")
    # Read and return version string
```

**Sources:** [setup.py:11-18](), [metadrive/version.py:1-19](), [metadrive/pull_asset.py:18]()

### Dependency Groups and Platform-Specific Requirements

MetaDrive organizes dependencies into logical groups using setuptools' `extras_require` mechanism. The dependency structure supports different use cases while minimizing required packages for basic installations.

```mermaid
graph LR
    subgraph "Core Dependencies"
        Core["install_requires<br/>Always installed"]
    end
    
    subgraph "Optional Extras"
        CUDA["cuda<br/>GPU rendering"]
        Gym["gym<br/>Legacy API"]
        ROS["ros<br/>ROS bridge"]
        Test["test<br/>Development"]
    end
    
    subgraph "Platform Conditionals"
        Py36["Python 3.6<br/>panda3d==1.10.11"]
        Py37["Python 3.7<br/>panda3d>=1.10.11"]
        Py38["Python 3.8+<br/>panda3d>=1.10.14"]
    end
    
    Core -->|"pip install metadrive-simulator"| Basic[Basic Installation]
    Core --> CUDA
    Core --> Gym
    Core --> ROS
    
    CUDA -->|"pip install metadrive-simulator[cuda]"| CUDAInstall[CUDA-enabled]
    
    Py36 --> Basic
    Py37 --> Basic
    Py38 --> Basic
```

**Sources:** [setup.py:39-93]()

The core dependencies in [setup.py:39-53]() include essential packages for simulation:

| Package | Purpose |
|---------|---------|
| `requests` | HTTP downloads (asset pulling) |
| `matplotlib` | Plotting and visualization |
| `pygame` | 2D top-down rendering |
| `tqdm`, `progressbar` | Download progress tracking |
| `pillow` | Image processing |
| `psutil` | System resource monitoring |
| `shapely` | Geometric operations |
| `filelock` | Concurrent asset download safety |
| `mediapy` | Video export |

The CUDA extra in [setup.py:61-67]() enables GPU-accelerated rendering:

```python
cuda_requirement = [
    "cuda-python==12.1.0",
    "PyOpenGL==3.1.6",
    "PyOpenGL-accelerate==3.1.6",
    "pyrr==0.10.3",
    "glfw",
]
```

Platform-specific requirements in [setup.py:90-92]() ensure compatibility across Python versions:

- **Python 3.6**: Fixed `panda3d==1.10.11` for stability
- **Python 3.7**: Minimum `panda3d>=1.10.11` with flexible upper bound
- **Python 3.8+**: Minimum `panda3d>=1.10.14` with NumPy 1.21.6+ requirement

**Sources:** [setup.py:39-93]()

### Package Manifest and Data Files

The [MANIFEST.in:1-15]() file specifies non-Python files to include in the distribution package. MetaDrive includes several critical data directories:

```
recursive-include metadrive/examples/ *        # Example scripts
recursive-include metadrive/shaders/ *         # GLSL shader files
recursive-include metadrive/render_pipeline/ * # Render pipeline configs
recursive-include metadrive/third_party/simplepbr/shaders/ * # PBR shaders
```

The Windows-specific paths (using backslashes) ensure cross-platform compatibility. The `include_package_data=True` flag in [setup.py:94]() activates manifest processing.

**Sources:** [MANIFEST.in:1-15](), [setup.py:94]()

## Asset Management and Distribution

MetaDrive separates 3D models, textures, and shaders from the code package to reduce package size and enable independent asset updates. Assets are versioned separately and distributed through GitHub Releases.

### Asset Download Workflow

```mermaid
graph TB
    subgraph "User Actions"
        Install["pip install<br/>metadrive-simulator"]
        RunCode["Import MetaDrive<br/>env = MetaDriveEnv()"]
        ManualPull["python -m metadrive.pull_asset"]
    end
    
    subgraph "Version Check"
        CheckExists["Check assets/<br/>version.txt exists"]
        CompareVersion["Compare VERSION<br/>vs asset_version()"]
        CheckGrass["Check grass1/<br/>texture exists"]
    end
    
    subgraph "Download Process"
        AcquireLock["Acquire assets.lock<br/>filelock.FileLock"]
        Download["Download assets.zip<br/>from GitHub Release"]
        Extract["Extract to<br/>temp_assets/"]
        Move["Move to assets/"]
    end
    
    subgraph "Concurrent Safety"
        Locked["Lock held by<br/>another process"]
        Wait["Wait for<br/>version.txt"]
    end
    
    Install --> ManualPull
    RunCode --> CheckExists
    ManualPull --> CheckExists
    
    CheckExists -->|"Missing"| AcquireLock
    CheckExists -->|"Exists"| CompareVersion
    
    CompareVersion -->|"Mismatch"| CheckGrass
    CheckGrass -->|"Missing"| AcquireLock
    
    AcquireLock -->|"Success"| Download
    AcquireLock -->|"Timeout"| Locked
    
    Locked --> Wait
    Wait --> CheckExists
    
    Download --> Extract
    Extract --> Move
```

**Sources:** [metadrive/pull_asset.py:56-119](), [metadrive/engine/asset_loader.py:93-104]()

The asset pulling process in [metadrive/pull_asset.py:56-119]() implements several safety mechanisms:

**Concurrent Download Protection**: [metadrive/pull_asset.py:73-100]() uses `filelock.FileLock` with 1-second timeout to prevent multiple processes from downloading simultaneously:

```python
lock = filelock.FileLock(lock_path, timeout=1)
try:
    with lock:
        # Download and extract assets
        urllib.request.urlretrieve(ASSET_URL, zip_path, *extra_arg)
        shutil.unpack_archive(filename=zip_path, extract_dir=temp_assets_folder)
except Timeout:
    # Wait for another process to finish
    wait_asset_lock()
```

**Atomic Extraction**: Assets are extracted to a temporary directory first, then moved atomically to prevent incomplete asset states.

**Version Validation**: [metadrive/pull_asset.py:113-118]() verifies the asset folder and version file exist after extraction.

The asset URL in [metadrive/pull_asset.py:18]() follows the pattern:
```
https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{VERSION}/assets.zip
```

**Sources:** [metadrive/pull_asset.py:1-126]()

### Runtime Asset Version Checking

The `AssetLoader` class in [metadrive/engine/asset_loader.py:93-103]() performs runtime validation:

```python
@classmethod
def should_update_asset(cls):
    """Return should pull the asset or not."""
    asset_version_match = asset_version() == VERSION
    
    # Check for missing assets from newer releases
    grass_texture_exists = os.path.exists(
        AssetLoader.file_path("textures", "grass1", "GroundGrassGreen002_COL_1K.jpg", unix_style=False)
    )
    
    return (not asset_version_match) or (not grass_texture_exists)
```

This check handles two cases:
1. **Version mismatch**: Asset version doesn't match code version
2. **Missing assets**: New assets added in releases (e.g., PR #531 introduced grass textures)

**Sources:** [metadrive/engine/asset_loader.py:93-104](), [metadrive/pull_asset.py:56-119]()

## Testing Infrastructure

MetaDrive employs a comprehensive testing strategy with multiple test suites organized by component and executed via GitHub Actions CI/CD.

### Test Organization and Structure

The test suite is organized into logical groups under `metadrive/tests/`:

```mermaid
graph TB
    subgraph "Test Categories"
        Functionality["test_functionality<br/>Core systems"]
        Environment["test_env<br/>Environment API"]
        Policy["test_policy<br/>Control policies"]
        Component["test_component<br/>Individual components"]
        Export["test_export_record_scenario<br/>Scenario export/import"]
        Sensors["test_sensors<br/>Camera and rendering"]
        Examples["test_examples<br/>Example scripts"]
        IPython["test_ipynb<br/>Jupyter notebooks"]
        DocCode["Documentation code<br/>documentation/source"]
    end
    
    subgraph "Test Requirements"
        BasicDeps["Basic:<br/>pytest, pytest-cov"]
        OpenGL["OpenGL:<br/>xvfb on Linux"]
        Media["Media:<br/>mediapy, ffmpeg"]
        Notebook["Notebook:<br/>nbmake, pytest-xdist"]
    end
    
    Functionality --> BasicDeps
    Environment --> BasicDeps
    Policy --> BasicDeps
    Component --> BasicDeps
    Export --> BasicDeps
    
    Sensors --> BasicDeps
    Sensors --> OpenGL
    
    Examples --> BasicDeps
    Examples --> OpenGL
    Examples --> Media
    
    IPython --> OpenGL
    IPython --> Notebook
    
    DocCode --> OpenGL
    DocCode --> Media
    DocCode --> Notebook
```

**Sources:** [.github/workflows/main.yml:80-349]()

Each test job follows a standard pattern in the CI workflow:

1. **Environment Setup**: Python 3.9 or 3.12 installation
2. **Dependency Installation**: Core packages + test extras
3. **Asset Download**: `python -m metadrive.pull_asset`
4. **Test Execution**: pytest with coverage reporting

**Sources:** [.github/workflows/main.yml:86-101]()

### CI/CD Pipeline Architecture

The GitHub Actions workflow in [.github/workflows/main.yml:1-395]() implements a comprehensive test matrix:

```mermaid
graph TB
    subgraph "Trigger Events"
        PushMain["Push to main"]
        PullRequest["Pull request to main"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Code Quality"
        CodeStyle["code_style<br/>Python 3.9, 3.12<br/>yapf format check"]
        Docstring["docstring_coverage<br/>Python 3.9, 3.12<br/>Coverage non-decreasing"]
    end
    
    subgraph "Functionality Tests"
        TestFunc["test_functionality<br/>Python 3.9, 3.12"]
        TestEnv["test_environment<br/>Python 3.9, 3.12"]
        TestPolicy["test_policy<br/>Python 3.9, 3.12"]
        TestComponent["test_component<br/>Python 3.9, 3.12"]
        TestExport["test_export_record_scenario<br/>Python 3.9, 3.12"]
    end
    
    subgraph "Rendering Tests"
        TestSensors["test_sensor_pipeline<br/>Python 3.9, 3.12<br/>xvfb required"]
        TestExamples["test_examples<br/>Python 3.9, 3.12<br/>xvfb + ffmpeg"]
        TestIPython["test_ipynb<br/>Python 3.9, 3.12<br/>xvfb + nbmake"]
        TestDoc["test_doc_code<br/>Python 3.9, 3.12<br/>xvfb + ffmpeg"]
    end
    
    subgraph "Platform Tests"
        TestWindows["test_policy_windows<br/>Windows<br/>Python 3.9, 3.12"]
        TestROS["test_ros<br/>Ubuntu 22.04<br/>ROS2 Humble"]
    end
    
    subgraph "External Integration"
        ScenarioNet["scenarionet_test<br/>Trigger metadriverse/scenarionet<br/>repository dispatch"]
    end
    
    PushMain --> CodeStyle
    PushMain --> ScenarioNet
    PullRequest --> CodeStyle
    PullRequest --> Docstring
    Manual --> CodeStyle
    
    CodeStyle --> TestFunc
    CodeStyle --> TestEnv
    CodeStyle --> TestPolicy
    CodeStyle --> TestComponent
    CodeStyle --> TestExport
    
    TestFunc --> TestSensors
    TestSensors --> TestExamples
    TestExamples --> TestIPython
    TestIPython --> TestDoc
    
    TestPolicy --> TestWindows
    TestExamples --> TestROS
```

**Sources:** [.github/workflows/main.yml:1-395]()

### Key Testing Jobs

**Code Style Enforcement** [.github/workflows/main.yml:14-28]():
```yaml
- name: Check code style
  run: |
    pip install "yapf==0.30.0"
    bash format.sh --test
```

**Docstring Coverage Check** [.github/workflows/main.yml:41-78]():
- Measures docstring coverage before and after PR
- Fails if coverage decreases
- Uses `docstr-coverage` tool
- Checkout both PR branch and main for comparison

**Headless Rendering Setup** [.github/workflows/main.yml:207-210]():
```yaml
- name: Prepare OpenGL
  run: |
    sudo apt-get -y install xvfb
    sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

Xvfb (X virtual framebuffer) enables OpenGL rendering without physical display hardware, critical for testing camera systems and rendering pipelines.

**ROS Integration Testing** [.github/workflows/main.yml:350-387]():
- Ubuntu 22.04 with ROS2 Humble
- Builds MetaDrive ROS bridge packages with `colcon`
- Launches ROS2 nodes and tests socket server communication
- Located in `bridges/ros_bridge/` directory

**ScenarioNet Coordination** [.github/workflows/main.yml:30-39]():
```yaml
- name: Repository Dispatch
  uses: peter-evans/repository-dispatch@v1
  with:
    token: ${{ secrets.APP_REPO_TOKEN }}
    repository: metadriverse/scenarionet
    event-type: metadrive-update
```

When changes are pushed to main, this triggers CI tests in the dependent ScenarioNet repository to ensure compatibility.

**Sources:** [.github/workflows/main.yml:14-387]()

### Test Execution Patterns

Standard test job structure [.github/workflows/main.yml:91-101]():

```yaml
- name: Blackbox tests
  run: |
    pip install cython
    pip install numpy
    pip install -e .
    python -m metadrive.pull_asset
    pip install pytest
    pip install pytest-cov
    
    cd metadrive/
    pytest --cov=./ --cov-config=.coveragerc --cov-report=xml -sv tests/test_functionality
```

Key aspects:
- **Editable install**: `pip install -e .` for development mode
- **Asset download**: Always run `pull_asset` before tests
- **Coverage reporting**: Uses `.coveragerc` configuration
- **Verbose output**: `-sv` flags for detailed test output

**Sources:** [.github/workflows/main.yml:91-101]()

## Release and Publishing Workflow

The release process for MetaDrive involves coordinated publishing to PyPI and GitHub Releases with synchronized versions between code and assets.

### Release Procedure

The publishing workflow is documented in [setup.py:100-131]() as a step-by-step guide:

```mermaid
graph TD
    Start["Start Release"] --> Branch["Create branch:<br/>releases/x.y.z"]
    
    Branch --> UpdateVersion["Update VERSION in<br/>metadrive/version.py"]
    UpdateVersion --> UpdateAssetVersion["Update version in<br/>metadrive/assets/version.txt"]
    UpdateAssetVersion --> CompressAssets["Compress assets:<br/>zip -r assets.zip assets"]
    
    CompressAssets --> Commit["Commit changes<br/>Push branch"]
    Commit --> CleanBuild["Clean build artifacts:<br/>rm -rf dist/ build/<br/>*.egg-info/"]
    
    CleanBuild --> BuildWheel["Build wheel:<br/>python setup.py<br/>sdist bdist_wheel"]
    BuildWheel --> UploadPyPI["Upload to PyPI:<br/>twine upload dist/*"]
    
    UploadPyPI --> DraftRelease["Draft GitHub Release<br/>- Tag: MetaDrive-x.y.z<br/>- Target: main<br/>- Upload assets.zip<br/>- Upload .whl files"]
    
    DraftRelease --> PublishRelease["Publish Release"]
    PublishRelease --> MergeBranch["Merge releases/x.y.z<br/>into main"]
    
    MergeBranch --> End["Release Complete"]
```

**Sources:** [setup.py:100-131]()

### Detailed Release Steps

The release process ensures synchronization between multiple artifacts:

**Step 0-1: Version Management** [setup.py:103-106]()
```
0. Checkout a new branch from main called releases/x.y.z
1. Rename VERSION in metadrive/version.py to x.y.z
```

**Step 2: Asset Preparation** [setup.py:107]()
```
2. Revise the version in metadrive/assets/version.txt to x.y.z, and compress the folder:
   zip -r assets.zip assets
```

This creates the `assets.zip` that will be uploaded to GitHub Releases. The zip structure must place files directly in an `assets/` directory when extracted (not `assets/assets/`).

**Step 3-4: Commit and Clean** [setup.py:109-112]()
```
3. Commit changes and push this branch to remote

4. Remove old files to get a clean wheel:
   rm -rf dist/ build/ documentation/build/ metadrive_simulator.egg-info/ docs/build/
```

**Step 5-6: Build and Publish** [setup.py:114-118]()
```
5. Get wheel:
   python setup.py sdist bdist_wheel

6. Upload to production channel:
   twine upload dist/*
```

This produces a platform-independent wheel (`py3-none-any.wheel`) since no compiled extensions are included.

**Step 7-9: GitHub Release and Merge** [setup.py:120-129]()
```
7. Draft a release on github with new version number.
   - Create new tag
   - Set target to main
   - Upload assets.zip and the generated .whl files to the release

8. Publish the release

9. Merge this branch into main
```

**Critical Note** [setup.py:129](): The assets.zip structure must ensure `unzip assets.zip` generates an `assets/` folder, not loose files. This prevents path resolution issues when users download assets.

**Sources:** [setup.py:100-131]()

### Build Configuration Details

The setuptools configuration in [setup.py:77-98]() specifies:

```python
setup(
    name="metadrive-simulator",
    version=VERSION,
    description="An open-ended driving simulator with infinite scenes",
    url="https://github.com/metadriverse/metadrive",
    author="MetaDrive Team",
    author_email="quanyili0057@gmail.com, pzh@cs.ucla.edu",
    packages=packages,
    install_requires=install_requires,
    extras_require={...},
    include_package_data=True,
    license="Apache 2.0",
    long_description=long_description,
    long_description_content_type='text/markdown',
)
```

Key configuration aspects:
- **Package name**: `metadrive-simulator` (PyPI identifier)
- **Package discovery**: `find_namespace_packages()` excludes docs and build directories
- **Data files**: `include_package_data=True` activates MANIFEST.in
- **Long description**: README.md content for PyPI page

**Sources:** [setup.py:77-98](), [setup.py:29-34]()

### Ignored Files and Build Artifacts

The [.gitignore:1-60]() file specifies build artifacts and temporary files excluded from version control:

**Build Directories**:
```
/build/
/dist/
*.egg-info
/documentation/build/
```

**Asset Files**:
```
**/assets.zip
**/**.zip.lock
**/assets/
```

Assets are excluded from git because they are distributed separately through GitHub Releases. The `.lock` files from the filelock mechanism are also excluded.

**Test Artifacts**:
```
**/test_export/
**/test_export_record_scenario/
**/tests/**/*.jpg
**/tests/**/*.png
**/**.mp4
```

Test outputs including exported scenarios, rendered images, and videos are regenerated during test runs.

**ROS Bridge Build**:
```
/bridges/ros_bridge/build
/bridges/ros_bridge/install
/bridges/ros_bridge/log
```

ROS2 `colcon build` outputs are excluded as they are platform-specific.

**Sources:** [.gitignore:1-60]()

## Development Workflow Summary

For contributors working on MetaDrive, the typical development workflow involves:

| Phase | Actions | Key Files |
|-------|---------|-----------|
| **Setup** | Clone repo, `pip install -e .`, run `pull_asset.py` | `setup.py`, `pull_asset.py` |
| **Development** | Make changes, run local tests with pytest | `metadrive/tests/*` |
| **Quality Checks** | Run `bash format.sh` for code style | `.github/workflows/main.yml` |
| **Testing** | Push to PR triggers CI, check all test jobs pass | `.github/workflows/main.yml` |
| **Asset Updates** | Update `assets/version.txt`, create new `assets.zip` | `version.py`, GitHub Releases |
| **Release** | Follow release procedure, publish to PyPI and GitHub | `setup.py` comments |

The CI/CD system ensures code quality and functionality across Python versions (3.9, 3.12) and platforms (Linux, Windows), with specialized tests for rendering, ROS integration, and external dependencies like ScenarioNet.

**Sources:** [setup.py:100-131](), [.github/workflows/main.yml:1-395](), [metadrive/pull_asset.py:1-126]()

---

# Page: Package Structure and Build

# Package Structure and Build

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents MetaDrive's package structure, build configuration, dependency management, version synchronization, and the workflows for publishing to PyPI and creating GitHub releases. This covers the development and distribution infrastructure that enables users to install MetaDrive via `pip install metadrive-simulator`.

For installation instructions and asset setup from a user perspective, see [Installation and Setup](#2). For details on the CI/CD testing pipeline, see [Testing and CI/CD](#13.2). For runtime asset loading mechanisms, see [Asset Management](#11.1).

---

## Version Management

MetaDrive uses a two-tier versioning system where code and assets are versioned separately but must remain synchronized.

### Version Definition

The package version is defined as a constant in [metadrive/version.py:3]():

```python
VERSION = "0.4.3"
```

This single source of truth is imported by both [setup.py:11-18]() for package metadata and [metadrive/pull_asset.py:18]() for determining the correct asset URL.

Asset version is stored separately in `assets/version.txt` and read at runtime by [metadrive/version.py:6-18]():

```python
def asset_version():
    root_dir = Path(__file__).parent
    asset_path = root_dir / "assets"
    asset_version_path = asset_path / "version.txt"
    # ... validation and reading logic
```

### Version Synchronization

The `AssetLoader` class validates version synchronization at runtime via [metadrive/engine/asset_loader.py:93-103]():

```python
@classmethod
def should_update_asset(cls):
    """Return should pull the asset or not."""
    asset_version_match = asset_version() == VERSION
    
    # Additional checks for specific asset files
    grass_texture_exists = os.path.exists(...)
    
    return (not asset_version_match) or (not grass_texture_exists)
```

If versions mismatch, MetaDrive prompts users to run `python -m metadrive.pull_asset`.

```mermaid
graph TB
    VersionPy["version.py<br/>VERSION constant"]
    SetupPy["setup.py<br/>get_version()"]
    PullAsset["pull_asset.py<br/>ASSET_URL"]
    AssetVersion["assets/version.txt<br/>Asset version"]
    AssetLoader["AssetLoader<br/>should_update_asset()"]
    
    VersionPy --> SetupPy
    VersionPy --> PullAsset
    AssetVersion --> AssetLoader
    VersionPy --> AssetLoader
    
    SetupPy --> PyPI["PyPI Package<br/>metadrive-simulator"]
    PullAsset --> GitHubRelease["GitHub Release<br/>assets.zip"]
    AssetLoader --> RuntimeCheck["Runtime Version Check"]
```

**Diagram: Version Management Flow**

Sources: [metadrive/version.py:1-19](), [setup.py:11-18](), [metadrive/engine/asset_loader.py:93-103](), [metadrive/pull_asset.py:18]()

---

## Package Structure

### Included Packages

MetaDrive uses `setuptools.find_namespace_packages()` to automatically discover all Python packages. The exclusion list is defined in [setup.py:32-34]():

```python
packages = find_namespace_packages(
    exclude=("docs", "docs.*", "documentation", "documentation.*", "build.*"))
```

This captures the primary `metadrive` package and all subpackages:

| Package Type | Example Packages | Purpose |
|--------------|-----------------|---------|
| Core | `metadrive.envs`, `metadrive.engine`, `metadrive.component` | Main simulation functionality |
| Policies | `metadrive.policy`, `metadrive.manager` | Agent control and management |
| Scenarios | `metadrive.scenario`, `metadrive.obs` | Real-world data replay |
| Utilities | `metadrive.utils`, `metadrive.tests` | Helper functions and tests |
| Examples | `metadrive.examples` | Demo scripts |

### Additional Package Data

The [MANIFEST.in:1-15]() specifies non-Python files to include in the distribution:

```
recursive-include metadrive/examples/ *
recursive-include metadrive/render_pipeline/ *
recursive-include metadrive/shaders/ *
recursive-include metadrive/third_party/simplepbr/shaders/ *
```

This ensures shader files (`.glsl`, `.frag`, `.vert`) and example scripts are bundled with the package. The [setup.py:94]() line `include_package_data=True` activates this manifest.

### Excluded Assets

Large binary assets (3D models, textures) are **not** included in the PyPI package. The [.gitignore:42]() excludes the entire `assets/` directory from version control. Assets are distributed separately via GitHub releases and downloaded by [metadrive/pull_asset.py:56-119]().

Sources: [setup.py:32-34](), [setup.py:94](), [MANIFEST.in:1-15](), [.gitignore:42]()

---

## Dependencies

### Dependency Categories

MetaDrive's dependencies are organized into core requirements and optional extras:

| Category | Key | Packages | Purpose |
|----------|-----|----------|---------|
| Core | `install_requires` | `requests`, `matplotlib`, `pygame`, `numpy`, `pillow`, `shapely`, `filelock` | Essential for all functionality |
| Rendering | (included in core) | `panda3d`, `panda3d-gltf` | 3D rendering engine (version depends on Python version) |
| CUDA | `cuda` | `cuda-python==12.1.0`, `PyOpenGL`, `glfw` | GPU-accelerated observation rendering |
| Gymnasium | `gym` | `gym>=0.19.0, <=0.26.0`, `gymnasium>=0.26` | RL environment interface |
| ROS | `ros` | `zmq` | ROS bridge communication |
| Testing | `test` | `pandas`, `pytest`, `scipy` | Development and testing |

### Platform-Specific Dependencies

MetaDrive adapts dependencies based on Python version via environment markers in [setup.py:90-92]():

```python
":python_version == '3.6'": [
    "panda3d==1.10.11", 
    "panda3d-gltf==0.10, <1.0", 
    "opencv-python==4.5.5.64"
],
":python_version == '3.7'": [
    "panda3d>=1.10.11", 
    "panda3d-gltf>=0.10, <1.0"
],
":python_version >= '3.8'": [
    "panda3d>=1.10.14", 
    "panda3d-gltf>=0.13, <1.0", 
    "numpy>=1.21.6"
]
```

This ensures compatibility with different Panda3D API versions across Python releases.

### Installation Examples

```bash
# Core installation
pip install metadrive-simulator

# With CUDA support
pip install metadrive-simulator[cuda]

# With Gymnasium interface
pip install metadrive-simulator[gym]

# Multiple extras
pip install metadrive-simulator[cuda,gym]
```

Sources: [setup.py:39-93]()

---

## Build Configuration

### setup.py Structure

The [setup.py:77-98]() call defines the package metadata:

```python
setup(
    name="metadrive-simulator",
    version=VERSION,
    description="An open-ended driving simulator with infinite scenes",
    url="https://github.com/metadriverse/metadrive",
    author="MetaDrive Team",
    packages=packages,
    install_requires=install_requires,
    extras_require={...},
    include_package_data=True,
    license="Apache 2.0",
    long_description=long_description,
    long_description_content_type='text/markdown',
)
```

The long description is automatically read from `README.md` at [setup.py:29-31]().

### Python Version Requirements

Minimum Python version is enforced at [setup.py:36-37]():

```python
assert sys.version_info.major == 3 and sys.version_info.minor >= 6, \
    "python version >= 3.6 is required"
```

```mermaid
graph LR
    Source["Source Code<br/>metadrive/"]
    SetupPy["setup.py"]
    VersionPy["version.py"]
    MANIFEST["MANIFEST.in"]
    
    Source --> SetupPy
    VersionPy --> SetupPy
    MANIFEST --> SetupPy
    
    SetupPy --> SdistBuild["python setup.py sdist"]
    SetupPy --> WheelBuild["python setup.py bdist_wheel"]
    
    SdistBuild --> Sdist["metadrive-simulator-x.y.z.tar.gz"]
    WheelBuild --> Wheel["metadrive_simulator-x.y.z-py3-none-any.whl"]
    
    Sdist --> Twine["twine upload dist/*"]
    Wheel --> Twine
    
    Twine --> PyPI["PyPI Repository"]
```

**Diagram: Build and Distribution Pipeline**

Sources: [setup.py:77-98](), [setup.py:29-31](), [setup.py:36-37]()

---

## Asset Management Integration

### Separate Asset Distribution

Assets are **not** bundled in the PyPI package. Instead, they are:

1. Versioned independently in `assets/version.txt`
2. Compressed as `assets.zip`
3. Uploaded to GitHub releases
4. Downloaded on-demand by users

The asset URL is constructed in [metadrive/pull_asset.py:18]():

```python
ASSET_URL = "https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{}/assets.zip".format(VERSION)
```

### Download Mechanism

Users run `python -m metadrive.pull_asset` which:

1. Downloads `assets.zip` from the GitHub release matching `VERSION`
2. Extracts to `metadrive/assets/`
3. Creates `assets/version.txt` with the version number
4. Uses file locking ([metadrive/pull_asset.py:73]()) to prevent concurrent downloads

The [metadrive/pull_asset.py:56-119]() function handles the complete download workflow including progress reporting, extraction, and error recovery.

### Runtime Validation

When MetaDrive initializes, `AssetLoader.should_update_asset()` checks if assets match the code version. This prevents runtime errors from version mismatches.

Sources: [metadrive/pull_asset.py:18](), [metadrive/pull_asset.py:56-119](), [metadrive/engine/asset_loader.py:93-103]()

---

## PyPI Publishing Workflow

The complete publishing workflow is documented in [setup.py:100-131](). This is a **manual process** executed by maintainers:

### Step-by-Step Process

| Step | Command/Action | Purpose |
|------|---------------|---------|
| 0 | `git checkout -b releases/x.y.z` | Create release branch from `main` |
| 1 | Edit `metadrive/version.py` | Set `VERSION = "x.y.z"` |
| 2 | Edit `assets/version.txt`, compress assets | `zip -r assets.zip assets` |
| 3 | Commit and push branch | Version control |
| 4 | `rm -rf dist/ build/ *.egg-info/` | Clean previous builds |
| 5 | `python setup.py sdist bdist_wheel` | Generate distribution packages |
| 6 | `twine upload dist/*` | Upload to PyPI |
| 7 | Draft GitHub release with tag `MetaDrive-x.y.z` | Create release on GitHub |
| 8 | Upload `assets.zip` and `.whl` to release | Attach distribution files |
| 9 | Publish the release | Make public |
| 10 | Merge `releases/x.y.z` into `main` | Complete release cycle |

### Important Notes from setup.py

From [setup.py:129]():
```
!!!!!!!!!!!!! NOTE: please make sure that unzip assets.zip will generate 
a folder called assets instead of files
```

This ensures the directory structure remains correct when users extract assets.

### Build Artifacts

The `bdist_wheel` command generates a universal wheel (no compiled extensions):
- Package name: `metadrive_simulator-x.y.z-py3-none-any.whl`
- The `py3-none-any` tag indicates Python 3, any OS, any architecture

Sources: [setup.py:100-131]()

---

## GitHub Release Workflow

### Release Strategy

Releases follow a branch-based workflow:

```mermaid
graph TB
    Main["main branch"]
    ReleaseBranch["releases/x.y.z branch"]
    Tag["Git Tag: MetaDrive-x.y.z"]
    GitHubRelease["GitHub Release"]
    
    Main --> ReleaseBranch
    ReleaseBranch --> VersionUpdate["Update version.py<br/>Update assets/version.txt"]
    VersionUpdate --> Commit["Commit changes"]
    Commit --> Push["Push to remote"]
    
    Push --> Build["Build packages locally"]
    Build --> Wheel["*.whl files"]
    Build --> Sdist["*.tar.gz file"]
    
    Push --> CreateRelease["Create GitHub Release"]
    CreateRelease --> Tag
    Tag --> GitHubRelease
    
    Wheel --> Upload["Upload to Release"]
    Sdist --> Upload
    AssetsZip["assets.zip"] --> Upload
    Upload --> GitHubRelease
    
    GitHubRelease --> Publish["Publish Release"]
    Publish --> Merge["Merge releases/x.y.z to main"]
    Merge --> Main
```

**Diagram: GitHub Release Workflow**

### Release Contents

Each GitHub release includes:

| File | Purpose | Generated By |
|------|---------|--------------|
| `assets.zip` | 3D models, textures, shaders | Manual compression of `assets/` |
| `metadrive_simulator-x.y.z-py3-none-any.whl` | Python wheel | `python setup.py bdist_wheel` |
| `metadrive-simulator-x.y.z.tar.gz` | Source distribution | `python setup.py sdist` |

### Asset Download Integration

The [metadrive/pull_asset.py:18]() constructs URLs pointing to these releases:

```python
ASSET_URL = "https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{}/assets.zip"
```

This tight coupling between code version and asset location ensures users always download compatible assets.

Sources: [setup.py:100-131](), [metadrive/pull_asset.py:18]()

---

## CI/CD Integration

### GitHub Actions

The [.github/workflows/main.yml]() defines the continuous integration pipeline. Key jobs include:

| Job | Triggers | Purpose | Reference |
|-----|----------|---------|-----------|
| `code_style` | All PRs and pushes | Runs `yapf` code formatter check | [.github/workflows/main.yml:14-28]() |
| `docstring_coverage` | PRs only | Ensures docstring coverage is non-decreasing | [.github/workflows/main.yml:41-78]() |
| `test_*` | All PRs and pushes | Runs pytest on different test suites | [.github/workflows/main.yml:80-303]() |
| `scenarionet_test` | Push to `main` only | Triggers downstream testing in ScenarioNet | [.github/workflows/main.yml:30-39]() |

### Test Job Structure

Each test job follows a similar pattern:
1. Checkout code
2. Setup Python (3.9 or 3.12)
3. Install dependencies: `pip install -e .`
4. Pull assets: `python -m metadrive.pull_asset`
5. Run tests: `pytest tests/test_<category>`

Some jobs require special setup:
- **Rendering tests** ([.github/workflows/main.yml:207-210]()): Use `xvfb` for headless OpenGL
- **ROS tests** ([.github/workflows/main.yml:350-387]()): Setup ROS2 Humble environment
- **Windows tests** ([.github/workflows/main.yml:252-273]()): Run on `windows-latest` runners

### Release Automation

**Note:** The PyPI publishing workflow is **manual** (no automated releases in CI/CD). The [.github/workflows/main.yml]() focuses on testing, not deployment.

For the full CI/CD pipeline details, see [Testing and CI/CD](#13.2).

Sources: [.github/workflows/main.yml:1-395]()

---

## Summary

MetaDrive's build system balances simplicity with flexibility:

- **Two-tier versioning** separates code from large binary assets
- **Extras dependencies** allow users to install only what they need (CUDA, Gymnasium, ROS)
- **Platform adaptations** ensure compatibility across Python 3.6-3.12
- **Manual release process** gives maintainers control over versioning and asset synchronization
- **GitHub releases** serve as the distribution point for both code (PyPI) and assets (direct download)

This architecture enables efficient distribution while keeping the PyPI package lightweight and the workflow maintainable.

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/main.yml](.github/workflows/main.yml)
- [.gitignore](.gitignore)
- [MANIFEST.in](MANIFEST.in)
- [metadrive/engine/asset_loader.py](metadrive/engine/asset_loader.py)
- [metadrive/examples/Basic_MetaDrive_Usages.ipynb](metadrive/examples/Basic_MetaDrive_Usages.ipynb)
- [metadrive/pull_asset.py](metadrive/pull_asset.py)
- [metadrive/version.py](metadrive/version.py)
- [setup.py](setup.py)

</details>



## Purpose and Scope

This page documents the testing infrastructure and continuous integration/continuous deployment (CI/CD) pipeline for MetaDrive. It covers the GitHub Actions workflow, test suite organization, code quality checks, asset management in tests, and the package publishing process. 

For information about package structure and dependencies, see [Package Structure and Build](#13.1). For information about installation and setup procedures, see [Installation and Setup](#2).

## Overview

MetaDrive employs a comprehensive CI/CD system built on GitHub Actions that enforces code quality, runs extensive test suites across multiple Python versions and platforms, and automates the release process. The system is designed to ensure code correctness, maintain documentation quality, and verify cross-platform compatibility before changes are merged.

**Sources:** [.github/workflows/main.yml:1-395]()

---

## GitHub Actions Workflow Structure

The CI/CD pipeline is defined in a single workflow file that triggers on pushes to `main` and pull requests. The workflow consists of 13 parallel jobs organized by testing domain.

```mermaid
graph TB
    subgraph "Trigger Events"
        Push["push to main"]
        PR["pull_request to main"]
        Manual["workflow_dispatch"]
    end
    
    subgraph "Quality Gates"
        CodeStyle["code_style<br/>Python 3.9, 3.12"]
        DocCoverage["docstring_coverage<br/>Python 3.9, 3.12"]
    end
    
    subgraph "Core Tests - Linux"
        TestFunc["test_functionality<br/>Python 3.9, 3.12"]
        TestEnv["test_environment<br/>Python 3.9, 3.12"]
        TestPolicy["test_policy<br/>Python 3.9, 3.12"]
        TestComponent["test_component<br/>Python 3.9, 3.12"]
        TestExport["test_export_record_scenario<br/>Python 3.9, 3.12"]
    end
    
    subgraph "Rendering Tests - xvfb"
        TestSensor["test_sensor_pipeline<br/>Python 3.9, 3.12"]
        TestExamples["test_examples<br/>Python 3.9, 3.12"]
        TestIPYNB["test_ipynb<br/>Python 3.9, 3.12"]
        TestDoc["test_doc_code<br/>Python 3.9, 3.12"]
    end
    
    subgraph "Platform Tests"
        TestWin["test_policy_windows<br/>Windows, Python 3.9, 3.12"]
        TestROS["test_ros<br/>Ubuntu 22.04, ROS2 Humble"]
    end
    
    subgraph "Integration"
        ScenarioNet["scenarionet_test<br/>Repository Dispatch"]
    end
    
    Push --> CodeStyle
    PR --> CodeStyle
    Manual --> CodeStyle
    
    Push --> DocCoverage
    PR --> DocCoverage
    
    Push --> TestFunc
    Push --> TestEnv
    Push --> TestPolicy
    Push --> TestComponent
    Push --> TestExport
    Push --> TestSensor
    Push --> TestExamples
    Push --> TestWin
    Push --> TestIPYNB
    Push --> TestDoc
    Push --> TestROS
    
    PR --> TestFunc
    PR --> TestEnv
    PR --> TestPolicy
    PR --> TestComponent
    PR --> TestExport
    PR --> TestSensor
    PR --> TestExamples
    PR --> TestWin
    PR --> TestIPYNB
    PR --> TestDoc
    PR --> TestROS
    
    Push --> ScenarioNet
```

**Sources:** [.github/workflows/main.yml:6-12](), [.github/workflows/main.yml:13-395]()

---

## Test Suite Organization

MetaDrive organizes tests into domain-specific directories, each with a dedicated CI job. This structure enables parallel execution and targeted test runs.

| Test Directory | CI Job | Purpose | Special Requirements |
|----------------|--------|---------|---------------------|
| `tests/test_functionality` | `test_functionality` | Core functionality tests | None |
| `tests/test_env` | `test_environment` | Environment API tests | `gym` extra |
| `tests/test_policy` | `test_policy` | Policy implementation tests | None |
| `tests/test_component` | `test_component` | Component unit tests | None |
| `tests/test_export_record_scenario` | `test_export_record_scenario` | Scenario I/O tests | None |
| `tests/test_sensors/` | `test_sensor_pipeline` | Sensor and camera tests | xvfb (OpenGL) |
| `tests/test_examples` | `test_examples` | Example script tests | xvfb, ffmpeg |
| `tests/test_ipynb` | `test_ipynb` | Jupyter notebook tests | xvfb, nbmake |
| `documentation/source` | `test_doc_code` | Documentation code cells | xvfb, ffmpeg, nbmake |

**Sources:** [.github/workflows/main.yml:80-126](), [.github/workflows/main.yml:196-251]()

---

## Code Quality Enforcement

### Code Style Check

The `code_style` job enforces consistent formatting using `yapf==0.30.0`. The job runs the `format.sh` script in test mode to verify that all Python files conform to the project's style guidelines.

```mermaid
graph LR
    Checkout["actions/checkout@v2"]
    SetupPython["setup-python@v2<br/>Python 3.9 / 3.12"]
    InstallYapf["pip install yapf==0.30.0"]
    RunCheck["bash format.sh --test"]
    
    Checkout --> SetupPython
    SetupPython --> InstallYapf
    InstallYapf --> RunCheck
```

**Sources:** [.github/workflows/main.yml:14-28]()

### Docstring Coverage Enforcement

The `docstring_coverage` job ensures that pull requests do not decrease documentation coverage. It compares coverage before and after the PR using the `docstr-coverage` tool.

```mermaid
graph TB
    Checkout1["actions/checkout@v2<br/>PR branch"]
    SetupPython1["setup-python@v2"]
    InstallTools["apt install bc<br/>pip install docstr-coverage"]
    MeasureAfter["docstr-coverage --percentage-only<br/>metadrive/"]
    
    Checkout2["actions/checkout@v4<br/>main branch"]
    MeasureBefore["docstr-coverage --percentage-only<br/>metadrive/"]
    
    Compare["Compare: after >= before"]
    
    Checkout1 --> SetupPython1
    SetupPython1 --> InstallTools
    InstallTools --> MeasureAfter
    MeasureAfter --> Checkout2
    Checkout2 --> MeasureBefore
    MeasureBefore --> Compare
    
    Compare -->|"after < before"| Fail["Exit 1"]
    Compare -->|"after >= before"| Pass["Success"]
```

The job calculates the improvement using: `improvement = after - before`. If `after < before`, the job fails with a message indicating the coverage decrease.

**Sources:** [.github/workflows/main.yml:41-78]()

---

## Test Execution Patterns

### Standard Test Execution

Most test jobs follow a common execution pattern:

```mermaid
graph LR
    Checkout["Checkout Code"]
    SetupPython["Setup Python<br/>3.9 or 3.12"]
    InstallDeps["Install Dependencies<br/>cython, numpy"]
    InstallPkg["pip install -e ."]
    PullAssets["python -m metadrive.pull_asset"]
    InstallPytest["pip install pytest<br/>pytest-cov"]
    RunTests["cd metadrive/<br/>pytest --cov"]
    
    Checkout --> SetupPython
    SetupPython --> InstallDeps
    InstallDeps --> InstallPkg
    InstallPkg --> PullAssets
    PullAssets --> InstallPytest
    InstallPytest --> RunTests
```

Each test job runs `pytest` with coverage tracking enabled using the `.coveragerc` configuration file. The pattern is: `pytest --cov=./ --cov-config=.coveragerc --cov-report=xml -sv tests/<directory>`.

**Sources:** [.github/workflows/main.yml:92-101](), [.github/workflows/main.yml:114-125]()

### Asset Management in Tests

All test jobs execute `python -m metadrive.pull_asset` after installing the package. This ensures that required 3D models, textures, and scenario data are available. The asset version is verified against the package version defined in `metadrive/version.py`.

```mermaid
graph TB
    PullAsset["python -m metadrive.pull_asset"]
    CheckVersion["Check asset_version() == VERSION"]
    AssetPath["metadrive/assets/version.txt"]
    
    PullAsset --> CheckVersion
    CheckVersion --> AssetPath
    
    CheckVersion -->|"Match"| Proceed["Continue Tests"]
    CheckVersion -->|"Mismatch"| Download["Download from GitHub Release<br/>assets.zip"]
    Download --> Extract["Extract to metadrive/assets/"]
    Extract --> Proceed
```

**Sources:** [.github/workflows/main.yml:96](), [metadrive/pull_asset.py:56-119](), [metadrive/version.py:6-18]()

---

## OpenGL Rendering Tests

Tests requiring 3D rendering (sensors, cameras, examples) must run with a virtual display. The CI uses `xvfb` (X Virtual FrameBuffer) to provide OpenGL capabilities in the headless Ubuntu environment.

### Xvfb Setup

Jobs that test rendering functionality initialize xvfb before running tests:

```bash
sudo apt-get -y install xvfb
sudo /usr/bin/Xvfb :0 -screen 0 1280x1024x24 &
```

This creates a virtual display at `:0` with resolution 1280x1024 and 24-bit color depth.

**Sources:** [.github/workflows/main.yml:207-210](), [.github/workflows/main.yml:234-237]()

### Jobs Requiring Xvfb

| Job | Test Directory | Additional Requirements |
|-----|----------------|------------------------|
| `test_sensor_pipeline` | `tests/test_sensors/` | OpenGL for camera rendering |
| `test_examples` | `tests/test_examples` | mediapy, ffmpeg for video generation |
| `test_ipynb` | `tests/test_ipynb/` | nbmake for notebook execution |
| `test_doc_code` | `documentation/source` | nbmake, ffmpeg, mediapy |

**Sources:** [.github/workflows/main.yml:196-251](), [.github/workflows/main.yml:275-304](), [.github/workflows/main.yml:305-348]()

---

## Platform-Specific Testing

### Windows Testing

The `test_policy_windows` job runs a subset of tests on Windows to verify cross-platform compatibility. It uses `windows-latest` runners and tests only the policy module, which has historically shown platform-specific issues.

**Sources:** [.github/workflows/main.yml:252-273]()

### ROS Integration Testing

The `test_ros` job verifies integration with ROS2 Humble on Ubuntu 22.04. This specialized job:

1. Sets up ROS2 Humble using `ros-tooling/setup-ros@v0.7`
2. Installs dependencies with `rosdep`
3. Builds the ROS bridge with `colcon build`
4. Runs the bridge in background and executes integration tests

```mermaid
graph TB
    SetupROS["setup-ros@v0.7<br/>ROS2 Humble"]
    SourceROS["source /opt/ros/humble/setup.bash"]
    UpdateRosdep["rosdep update"]
    InstallPyZMQ["pip install pyzmq<br/>pip install gymnasium==0.28"]
    InstallMetaDrive["pip install -e .<br/>pip install numpy==1.24"]
    PullAssets["python -m metadrive.pull_asset"]
    
    DeleteRviz["python _delete_rviz_line.py"]
    RosdepInstall["rosdep install --from-paths src"]
    ColconBuild["colcon build"]
    SourceBridge["source install/setup.bash"]
    LaunchBridge["nohup ros2 launch<br/>metadrive_example_bridge.launch.py"]
    RunTest["python ros_socket_server.py --test"]
    
    SetupROS --> SourceROS
    SourceROS --> UpdateRosdep
    UpdateRosdep --> InstallPyZMQ
    InstallPyZMQ --> InstallMetaDrive
    InstallMetaDrive --> PullAssets
    PullAssets --> DeleteRviz
    DeleteRviz --> RosdepInstall
    RosdepInstall --> ColconBuild
    ColconBuild --> SourceBridge
    SourceBridge --> LaunchBridge
    LaunchBridge --> RunTest
```

**Sources:** [.github/workflows/main.yml:350-387]()

---

## Jupyter Notebook Testing

MetaDrive tests both example notebooks and documentation notebooks to ensure they execute without errors.

### Example Notebook Testing

The `test_ipynb` job tests the main tutorial notebook:

1. Creates `tests/test_ipynb/` directory
2. Copies `examples/Basic_MetaDrive_Usages.ipynb`
3. Runs `pytest --nbmake -n=auto` with `TEST_IPYNB=1` environment variable
4. Uses `pytest-xdist` for parallel execution

**Sources:** [.github/workflows/main.yml:275-303]()

### Documentation Code Testing

The `test_doc_code` job tests all code cells in documentation notebooks using the same `nbmake` approach but with `TEST_DOC=1` environment variable. This job also requires ffmpeg for video processing examples.

**Sources:** [.github/workflows/main.yml:305-348]()

---

## Cross-Repository Integration

### ScenarioNet Integration

When changes are pushed to `main`, the `scenarionet_test` job triggers tests in the dependent `metadriverse/scenarionet` repository using GitHub's repository dispatch mechanism.

```mermaid
graph LR
    PushMain["Push to main"]
    Condition["if: github.ref == refs/heads/main"]
    Dispatch["peter-evans/repository-dispatch@v1"]
    ScenarioNetRepo["metadriverse/scenarionet"]
    TriggerTests["event-type: metadrive-update"]
    
    PushMain --> Condition
    Condition --> Dispatch
    Dispatch --> ScenarioNetRepo
    ScenarioNetRepo --> TriggerTests
```

This ensures that changes to MetaDrive don't break the ScenarioNet library that depends on it.

**Sources:** [.github/workflows/main.yml:30-39]()

---

## Package Publishing Workflow

The package publishing process is documented in comments within `setup.py` and involves manual steps coordinated with GitHub releases.

### Publishing Steps

The workflow described in `setup.py` lines 100-131:

1. **Branch Creation**: Create `releases/x.y.z` branch from `main`
2. **Version Update**: Update `VERSION` in `metadrive/version.py`
3. **Asset Versioning**: Update `metadrive/assets/version.txt` and create `assets.zip`
4. **Commit and Push**: Push branch to remote
5. **Clean Build**: Remove old build artifacts
6. **Build Wheel**: Run `python setup.py sdist bdist_wheel`
7. **Publish to PyPI**: Run `twine upload dist/*`
8. **GitHub Release**: Create GitHub release with tag, upload `assets.zip` and `.whl` files
9. **Merge to Main**: Merge release branch

```mermaid
graph TB
    CreateBranch["Create branch<br/>releases/x.y.z"]
    UpdateVersion["Update VERSION<br/>in version.py"]
    UpdateAssets["Update assets/version.txt<br/>Create assets.zip"]
    CommitPush["Commit and push branch"]
    CleanBuild["rm -rf dist/ build/<br/>*.egg-info"]
    BuildWheel["python setup.py<br/>sdist bdist_wheel"]
    UploadPyPI["twine upload dist/*"]
    DraftRelease["Draft GitHub release<br/>Tag: x.y.z"]
    UploadAssets["Upload assets.zip<br/>and .whl files"]
    PublishRelease["Publish release"]
    MergeMain["Merge to main"]
    
    CreateBranch --> UpdateVersion
    UpdateVersion --> UpdateAssets
    UpdateAssets --> CommitPush
    CommitPush --> CleanBuild
    CleanBuild --> BuildWheel
    BuildWheel --> UploadPyPI
    UploadPyPI --> DraftRelease
    DraftRelease --> UploadAssets
    UploadAssets --> PublishRelease
    PublishRelease --> MergeMain
```

**Critical Note**: The assets must be packaged such that `unzip assets.zip` creates a folder named `assets` containing files, not loose files directly.

**Sources:** [setup.py:100-131]()

### Version Synchronization

The system enforces version synchronization between code and assets:

- **Code Version**: Defined in `metadrive/version.py` as `VERSION` constant
- **Asset Version**: Stored in `metadrive/assets/version.txt`
- **Release URL**: Asset downloads use version in URL pattern: `https://github.com/metadriverse/metadrive/releases/download/MetaDrive-{VERSION}/assets.zip`

The `AssetLoader.should_update_asset()` method checks version match and asset completeness:

```python
asset_version_match = asset_version() == VERSION
grass_texture_exists = os.path.exists(
    AssetLoader.file_path("textures", "grass1", "GroundGrassGreen002_COL_1K.jpg", unix_style=False)
)
return (not asset_version_match) or (not grass_texture_exists)
```

**Sources:** [metadrive/version.py:1-18](), [metadrive/engine/asset_loader.py:93-103](), [metadrive/pull_asset.py:18]()

---

## Test Dependencies and Extras

### Core Test Dependencies

Tests require these packages installed via `setup.py`:

| Dependency | Purpose | Defined In |
|------------|---------|------------|
| `pandas` | Data processing in tests | `test_requirement` |
| `pytest` | Test framework | `test_requirement` |
| `scipy` | Scientific computing tests | `test_requirement` |
| `pytest-cov` | Coverage reporting | CI scripts only |
| `nbmake` | Notebook testing | CI scripts only |
| `pytest-xdist` | Parallel test execution | CI scripts only |

**Sources:** [setup.py:55-59]()

### Optional Extras

The package defines extras for extended functionality:

| Extra | Packages | Use Case |
|-------|----------|----------|
| `cuda` | `cuda-python==12.1.0`, `PyOpenGL==3.1.6`, `PyOpenGL-accelerate`, `pyrr`, `glfw` | GPU-accelerated rendering |
| `gym` | `gym>=0.19.0, <=0.26.0` | Legacy Gym API compatibility |
| `ros` | `zmq` | ROS bridge communication |

**Sources:** [setup.py:61-75](), [setup.py:86-92]()

### Python Version-Specific Dependencies

Different Python versions require different dependency versions:

- **Python 3.6**: `panda3d==1.10.11`, `panda3d-gltf==0.10`, `opencv-python==4.5.5.64`
- **Python 3.7**: `panda3d>=1.10.11`, `panda3d-gltf>=0.10`
- **Python 3.8+**: `panda3d>=1.10.14`, `panda3d-gltf>=0.13`, `numpy>=1.21.6`

**Sources:** [setup.py:90-92]()

---

## Git Ignore Configuration

The `.gitignore` file excludes test artifacts, build outputs, and large data files from version control:

### Test Artifacts Excluded

- `**/*.ipynb_checkpoints/` - Jupyter notebook checkpoints
- `**/test_export/` - Export test outputs
- `**/test_export_record_scenario/` - Scenario recording test outputs
- `**/test_dump.pkl` - Test data dumps
- `**/test_10maps.json`, `**/test_10maps.pickle` - Map generation test outputs
- `**/tests/**/*.jpg`, `**/tests/**/*.png` - Test image outputs
- `**/**.mp4` - Test video outputs

### Build Artifacts Excluded

- `build/`, `dist/` - Package build directories
- `*.egg-info` - Package metadata
- `**/*.c` - Compiled Cython files
- `**/*.pyc` - Python bytecode
- `**/*.pyd`, `**/*.so` - Compiled extensions

### Asset Files Excluded

- `**/assets.zip` - Compressed asset bundles
- `**/assets/` - Unpacked asset directories (except committed examples)
- `**/**.zip.lock` - Asset download lock files

**Sources:** [.gitignore:1-60]()

---

## Test Environment Variables

Certain tests check for environment variables to alter behavior:

| Variable | Purpose | Used In |
|----------|---------|---------|
| `TEST_IPYNB=1` | Enables notebook test mode | `test_ipynb` job |
| `TEST_DOC=1` | Enables documentation test mode | `test_doc_code` job, example notebooks |
| `SDL_VIDEODRIVER=dummy` | Disables SDL video for headless environments | Example notebooks in Colab |

**Sources:** [.github/workflows/main.yml:303](), [.github/workflows/main.yml:348](), [metadrive/examples/Basic_MetaDrive_Usages.ipynb:124]()

---

## Coverage Reporting

All test jobs generate coverage reports using `pytest-cov` with XML output format. The coverage configuration is stored in `.coveragerc` (not shown in provided files but referenced in CI scripts).

The coverage command pattern:
```bash
pytest --cov=./ --cov-config=.coveragerc --cov-report=xml -sv tests/<directory>
```

Although lines 390-394 in the workflow file are commented out, they indicate that coverage was previously uploaded to Codecov for tracking over time.

**Sources:** [.github/workflows/main.yml:101](), [.github/workflows/main.yml:125](), [.github/workflows/main.yml:390-394]()