<!-- source: DeepWiki mcp.deepwiki.com · repo metadriverse/metadrive · page 1 Overview · fetched 2026-11-13 -->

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

