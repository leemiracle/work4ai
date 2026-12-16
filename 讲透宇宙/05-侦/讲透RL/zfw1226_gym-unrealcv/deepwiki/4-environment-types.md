<!-- source: DeepWiki mcp.deepwiki.com · repo zfw1226/gym-unrealcv · page 4 Environment Types · fetched 2026-12-07 -->

# Environment Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/random/keyboard.py](example/random/keyboard.py)
- [gym_unrealcv/envs/navigation/reset_point.py](gym_unrealcv/envs/navigation/reset_point.py)
- [gym_unrealcv/envs/robotarm/interaction.py](gym_unrealcv/envs/robotarm/interaction.py)
- [gym_unrealcv/envs/setting/tracking/general/BrassGardens.json](gym_unrealcv/envs/setting/tracking/general/BrassGardens.json)
- [gym_unrealcv/envs/setting/tracking/general/DesertRuins.json](gym_unrealcv/envs/setting/tracking/general/DesertRuins.json)
- [gym_unrealcv/envs/setting/tracking/general/EFGus.json](gym_unrealcv/envs/setting/tracking/general/EFGus.json)
- [gym_unrealcv/envs/setting/tracking/general/Garage.json](gym_unrealcv/envs/setting/tracking/general/Garage.json)
- [gym_unrealcv/envs/setting/tracking/general/UrbanCity.json](gym_unrealcv/envs/setting/tracking/general/UrbanCity.json)
- [gym_unrealcv/envs/setting/tracking/general/UrbanRoad.json](gym_unrealcv/envs/setting/tracking/general/UrbanRoad.json)
- [gym_unrealcv/envs/unrealcv_search_base.py](gym_unrealcv/envs/unrealcv_search_base.py)
- [gym_unrealcv/envs/unrealcv_tracking_general.py](gym_unrealcv/envs/unrealcv_tracking_general.py)
- [gym_unrealcv/envs/utils/env_unreal.py](gym_unrealcv/envs/utils/env_unreal.py)
- [gym_unrealcv/envs/utils/run_docker.py](gym_unrealcv/envs/utils/run_docker.py)
- [gym_unrealcv/envs/wrappers/__init__.py](gym_unrealcv/envs/wrappers/__init__.py)

</details>



This document provides a comprehensive overview of the different categories of reinforcement learning environments available in gym-unrealcv. The system supports three primary task categories: object searching, active object tracking, and robotic manipulation. Each category contains multiple specialized environments with different configurations and complexity levels.

For implementation details of specific environment categories, see [Search Environments](#4.1), [Tracking Environments](#4.2), and [Robot Arm Environments](#4.3). For training examples using these environments, see [Training Examples](#5).

## Environment Categories Overview

The gym-unrealcv framework organizes environments into three main task categories based on the type of reinforcement learning problem they address:

### Environment Category Taxonomy

```mermaid
graph TB
    subgraph "Task Categories"
        SEARCH_CAT["Object Search Tasks<br/>UnrealCvSearch_base"]
        TRACK_CAT["Active Tracking Tasks<br/>UnrealCvTracking_general"]
        ARM_CAT["Robot Manipulation Tasks<br/>Robotarm"]
    end
    
    subgraph "Search Implementations"
        REALISTIC["RealisticRoom Environment<br/>Target: Door, Couch, Plant"]
        ARCH["Arch1 Environment<br/>Architectural scenes"]
    end
    
    subgraph "Tracking Implementations"
        TRACK_1V1["1v1 Tracking<br/>Single tracker vs target"]
        TRACK_1VN["1vN Tracking<br/>Multi-target scenarios"]
        TRACK_SPLINE["Spline Tracking<br/>Predefined target paths"]
        TRACK_RANDOM["Random Tracking<br/>Random target movement"]
        TRACK_MC["Multi-Camera Tracking<br/>Coordinated cameras"]
        TRACK_GENERAL["General Tracking<br/>UnrealCvTracking_general"]
    end
    
    subgraph "Robot Arm Implementations"
        ARM_REACH["Arm Reach Task<br/>Position control"]
    end
    
    SEARCH_CAT --> REALISTIC
    SEARCH_CAT --> ARCH
    
    TRACK_CAT --> TRACK_1V1
    TRACK_CAT --> TRACK_1VN
    TRACK_CAT --> TRACK_SPLINE
    TRACK_CAT --> TRACK_RANDOM
    TRACK_CAT --> TRACK_MC
    TRACK_CAT --> TRACK_GENERAL
    
    ARM_CAT --> ARM_REACH
```

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:21](), [gym_unrealcv/envs/unrealcv_tracking_general.py:23](), [gym_unrealcv/envs/robotarm/interaction.py:7]()

## Core Environment Classes

The following table summarizes the primary environment base classes and their purposes:

| Class Name | File Location | Purpose | Key Features |
|------------|---------------|---------|--------------|
| `UnrealCvSearch_base` | `unrealcv_search_base.py` | Object searching and navigation | Collision detection, target triggering, waypoint reset |
| `UnrealCvTracking_general` | `unrealcv_tracking_general.py` | Multi-agent active tracking | Dynamic agent management, relative metrics, environment augmentation |
| `Robotarm` | `robotarm/interaction.py` | Robot arm manipulation | Joint pose control, collision detection, multi-modal observations |

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:21-32](), [gym_unrealcv/envs/unrealcv_tracking_general.py:23-32](), [gym_unrealcv/envs/robotarm/interaction.py:7-16]()

## Environment Configuration System

### Binary Management and Execution

```mermaid
graph TB
    subgraph "Environment Binaries"
        UE_BINS["Unreal Engine Binaries<br/>Linux: 28 environments<br/>Windows: 5 environments"]
        REALISTIC_BIN["RealisticRoom Binary<br/>Search environments"]
        URBAN_BIN["UrbanCity Binaries<br/>Tracking environments"]
        SPLINE_BIN["SplineCharacter Binaries<br/>Spline tracking"]
        ARM_BIN["Arm Binary<br/>Manipulation tasks"]
        COLLECTION_BIN["Collection Binary<br/>Multiple maps: desert_ruins, EF_Gus, brass_gardens"]
    end
    
    subgraph "Execution Management"
        ENV_UNREAL["RunUnreal Class<br/>env_unreal.py"]
        DOCKER_RUNNER["RunDocker Class<br/>run_docker.py"]
        DIRECT_EXEC["Direct Execution<br/>Local processes"]
    end
    
    subgraph "Configuration Files"
        JSON_CONFIGS["JSON Settings<br/>Environment parameters"]
        URBAN_CONFIG["UrbanCity.json<br/>Urban tracking setup"]
        GARAGE_CONFIG["Garage.json<br/>Parking lot scenarios"]
        DESERT_CONFIG["DesertRuins.json<br/>Outdoor environments"]
    end
    
    UE_BINS --> ENV_UNREAL
    ENV_UNREAL --> DOCKER_RUNNER
    ENV_UNREAL --> DIRECT_EXEC
    
    JSON_CONFIGS --> URBAN_CONFIG
    JSON_CONFIGS --> GARAGE_CONFIG
    JSON_CONFIGS --> DESERT_CONFIG
    
    URBAN_CONFIG --> URBAN_BIN
    GARAGE_CONFIG --> URBAN_BIN
    DESERT_CONFIG --> COLLECTION_BIN
```

Sources: [gym_unrealcv/envs/utils/env_unreal.py:12-22](), [gym_unrealcv/envs/utils/run_docker.py:7-13](), [gym_unrealcv/envs/setting/tracking/general/UrbanCity.json:1-5](), [gym_unrealcv/envs/setting/tracking/general/DesertRuins.json:1-5]()

### Environment Parameter Configuration

The environment configuration system uses JSON files to define key parameters for each environment type:

| Parameter Category | Key Parameters | Example Values |
|-------------------|----------------|----------------|
| **Environment Setup** | `env_bin`, `env_map`, `height` | `"urbancity/Binaries/Linux/urbancity"`, `130` |
| **Agent Configuration** | `agents`, `max_player_num`, `discrete_action` | Player, animal, drone configurations |
| **Reward System** | `exp_distance`, `max_distance`, `max_direction` | `300`, `600`, `60` |
| **Reset Areas** | `safe_start`, `reset_area`, `random_init` | Coordinate ranges for spawning |
| **Visual Settings** | `resolution`, `third_cam`, `height_top_view` | `(240, 240)`, camera configurations |

Sources: [gym_unrealcv/envs/setting/tracking/general/UrbanCity.json:17-22](), [gym_unrealcv/envs/setting/tracking/general/Garage.json:24-45](), [gym_unrealcv/envs/unrealcv_tracking_general.py:35-68]()

## Observation and Action Spaces

### Observation Types

Each environment supports multiple observation modalities configured through the `observation_type` parameter:

```mermaid
graph LR
    subgraph "Observation Types"
        COLOR["Color<br/>RGB images"]
        DEPTH["Depth<br/>Distance maps"]
        RGBD["Rgbd<br/>Combined RGB + depth"]
        MASK["Mask<br/>Object segmentation"]
        POSE["Pose<br/>Position/orientation data"]
        GRAY["Gray<br/>Grayscale images"]
    end
    
    subgraph "Implementation Classes"
        SEARCH_OBS["UnrealCvSearch_base<br/>define_observation()"]
        TRACK_OBS["UnrealCvTracking_general<br/>prepare_observation()"]
        ARM_OBS["Robotarm<br/>get_observation()"]
    end
    
    COLOR --> SEARCH_OBS
    DEPTH --> SEARCH_OBS
    RGBD --> SEARCH_OBS
    
    COLOR --> TRACK_OBS
    MASK --> TRACK_OBS
    POSE --> TRACK_OBS
    
    RGBD --> ARM_OBS
    POSE --> ARM_OBS
```

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:69-73](), [gym_unrealcv/envs/unrealcv_tracking_general.py:104-107](), [gym_unrealcv/envs/robotarm/interaction.py:99-130]()

### Action Space Configuration

| Environment Type | Action Types | Discrete Actions | Continuous Actions |
|------------------|--------------|------------------|-------------------|
| **Search** | `Discrete`, `Continuous` | Navigation commands | `[velocity, angle, trigger]` |
| **Tracking** | `Discrete`, `Continuous` | Movement commands | `[angular_velocity, linear_velocity]` |
| **Robot Arm** | `Continuous` | N/A | Joint pose increments |

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:60-67](), [gym_unrealcv/envs/unrealcv_tracking_general.py:98-100](), [gym_unrealcv/envs/robotarm/interaction.py:50-68]()

## Environment Lifecycle Management

### Reset and Initialization Process

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    participant UnrealEngine
    participant ResetModule
    
    Agent->>Environment: reset()
    Environment->>UnrealEngine: Launch if not launched
    Environment->>ResetModule: select_resetpoint()
    ResetModule-->>Environment: Reset coordinates
    Environment->>UnrealEngine: set_pose(), set_location()
    Environment->>UnrealEngine: get_observation()
    UnrealEngine-->>Environment: Initial state
    Environment-->>Agent: Initial observation
    
    loop Training Step
        Agent->>Environment: step(action)
        Environment->>UnrealEngine: Execute action
        Environment->>UnrealEngine: Check collision/reward
        Environment-->>Agent: obs, reward, done, info
    end
```

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:171-188](), [gym_unrealcv/envs/unrealcv_tracking_general.py:183-280](), [gym_unrealcv/envs/navigation/reset_point.py:27-34]()

The reset system implements different strategies through the `ResetPoint` class:

- **Waypoint Reset**: Uses previously successful locations
- **Random Reset**: Samples from predefined areas  
- **Testpoint Reset**: Uses fixed test locations

Sources: [gym_unrealcv/envs/navigation/reset_point.py:5-26](), [gym_unrealcv/envs/navigation/reset_point.py:50-55]()

---

