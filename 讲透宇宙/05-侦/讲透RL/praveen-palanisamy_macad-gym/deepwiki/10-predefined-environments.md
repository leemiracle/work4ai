<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 10 Predefined Environments · fetched 2026-12-07 -->

# Predefined Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [setup.py](setup.py)
- [src/macad_gym/__init__.py](src/macad_gym/__init__.py)
- [src/macad_gym/envs/__init__.py](src/macad_gym/envs/__init__.py)
- [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py](src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py)
- [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py](src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py)
- [src/macad_gym/envs/intersection/__init__.py](src/macad_gym/envs/intersection/__init__.py)
- [src/macad_gym/envs/intersection/urban_2_car_1_ped.json](src/macad_gym/envs/intersection/urban_2_car_1_ped.json)
- [src/macad_gym/envs/intersection/urban_2_car_1_ped.py](src/macad_gym/envs/intersection/urban_2_car_1_ped.py)
- [src/macad_gym/envs/intersection/urban_signal_intersection_3c.json](src/macad_gym/envs/intersection/urban_signal_intersection_3c.json)
- [src/macad_gym/envs/intersection/urban_signal_intersection_3c.py](src/macad_gym/envs/intersection/urban_signal_intersection_3c.py)
- [src/macad_gym/envs/urban_2car.py](src/macad_gym/envs/urban_2car.py)

</details>



This page documents the built-in multi-agent driving environments provided by MACAD-Gym. These environments are ready-to-use scenarios designed for multi-agent reinforcement learning research in autonomous driving contexts.

For detailed information about specific environment categories, see:
- Homogeneous environments: [Homogeneous Environments](#10.1)
- Heterogeneous environments: [Heterogeneous Environments](#10.2)
- Intersection-specific environments: [Intersection Environments](#10.3)
- Understanding environment naming conventions: [Environment Naming Convention](#10.4)

For information about creating custom environments, see [Creating Custom Environments](#11).

## Overview

MACAD-Gym provides a collection of predefined multi-agent driving scenarios that are registered with OpenAI Gym during package initialization. These environments are organized by scenario type and complexity, ranging from simple homogeneous vehicle scenarios to complex heterogeneous scenarios involving vehicles, pedestrians, and bicycles at signalized intersections.

All predefined environments extend the `MultiCarlaEnv` base class (see [MultiCarlaEnv - The Core Environment](#3.1)) and are automatically registered with the OpenAI Gym registry on import, making them accessible via the standard `gym.make()` interface.

## Environment Registration System

### Registration Process

When the `macad_gym` package is imported, all predefined environments are registered with OpenAI Gym through the `_AVAILABLE_ENVS` dictionary defined in [src/macad_gym/__init__.py:21-39]().

```mermaid
graph TB
    Import["import macad_gym"]
    InitPy["src/macad_gym/__init__.py"]
    AvailableEnvs["_AVAILABLE_ENVS<br/>Dictionary"]
    RegLoop["Registration Loop<br/>lines 41-42"]
    GymRegister["gym.envs.registration.register"]
    GymRegistry["OpenAI Gym<br/>Global Registry"]
    
    Import --> InitPy
    InitPy --> AvailableEnvs
    AvailableEnvs --> RegLoop
    RegLoop --> GymRegister
    GymRegister --> GymRegistry
    
    subgraph "Environment Classes"
        EnvInit["src/macad_gym/envs/__init__.py"]
        HomoEnv["HomoNcomIndePOIntrxMASS3CTWN3<br/>StopSign3CarTown03"]
        HeteEnv["HeteNcomIndePOIntrxMATLS1B2C1PTWN3<br/>TrafficLightSignal1B2C1PTown03"]
        IntersectionEnvs["UrbanSignalIntersection3Car<br/>UrbanSignalIntersection2Car1Ped1Bike"]
    end
    
    InitPy -.imports.-> EnvInit
    EnvInit -.defines.-> HomoEnv
    EnvInit -.defines.-> HeteEnv
    EnvInit -.defines.-> IntersectionEnvs
    
    GymRegistry --> GymMake["gym.make('env-id')"]
    GymMake -.instantiates.-> HomoEnv
    GymMake -.instantiates.-> HeteEnv
    GymMake -.instantiates.-> IntersectionEnvs
```

**Diagram: Environment Registration and Discovery Flow**

Sources: [src/macad_gym/__init__.py:1-52](), [src/macad_gym/envs/__init__.py:1-20]()

### _AVAILABLE_ENVS Structure

The `_AVAILABLE_ENVS` dictionary maps environment IDs to their configuration. Each entry contains:
- `entry_point`: The Python path to the environment class
- `description`: A human-readable description of the scenario

**Example entries:**

| Environment ID | Entry Point | Description |
|----------------|-------------|-------------|
| `HomoNcomIndePOIntrxMASS3CTWN3-v0` | `macad_gym.envs:HomoNcomIndePOIntrxMASS3CTWN3` | Homogeneous, Non-communicating, Independent, Partially-Observable Intersection Multi-Agent scenario with Stop-Sign, 3 Cars in Town3, version 0 |
| `HeteNcomIndePOIntrxMATLS1B2C1PTWN3-v0` | `macad_gym.envs:HeteNcomIndePOIntrxMATLS1B2C1PTWN3` | Heterogeneous, Non-communicating, Independent, Partially-Observable Intersection Multi-Agent scenario with Traffic-Light Signal, 1-Bike, 2-Car, 1-Pedestrian in Town3, version 0 |

Sources: [src/macad_gym/__init__.py:21-39]()

### Listing Available Environments

The `list_available_envs()` utility function prints all registered environments with their descriptions:

```python
import macad_gym
macad_gym.list_available_envs()
```

This function is defined at [src/macad_gym/__init__.py:45-51]() and uses `pprint` to display the `_AVAILABLE_ENVS` dictionary in a readable format.

Sources: [src/macad_gym/__init__.py:45-51]()

## Environment Class Hierarchy

```mermaid
graph TB
    MultiCarlaEnv["MultiCarlaEnv<br/>Base Implementation<br/>macad_gym.carla.multi_env"]
    
    subgraph "Homogeneous Environments"
        StopSign3Car["StopSign3CarTown03<br/>Class Name: HomoNcomIndePOIntrxMASS3CTWN3<br/>File: homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py"]
    end
    
    subgraph "Heterogeneous Environments"
        TrafficLight1B2C1P["TrafficLightSignal1B2C1PTown03<br/>Class Name: HeteNcomIndePOIntrxMATLS1B2C1PTWN3<br/>File: hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py"]
    end
    
    subgraph "Intersection Environments"
        USI3C["UrbanSignalIntersection3Car<br/>File: intersection/urban_signal_intersection_3c.py"]
        USI2C1P1B["UrbanSignalIntersection2Car1Ped1Bike<br/>File: intersection/urban_2_car_1_ped.py"]
    end
    
    MultiCarlaEnv --> StopSign3Car
    MultiCarlaEnv --> TrafficLight1B2C1P
    MultiCarlaEnv --> USI3C
    MultiCarlaEnv --> USI2C1P1B
```

**Diagram: Predefined Environment Class Inheritance**

All predefined environments follow the same pattern:
1. Extend `MultiCarlaEnv`
2. Define a `configs` dictionary in `__init__`
3. Call `super().__init__(self.configs)`

Sources: [src/macad_gym/envs/__init__.py:1-20](), [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:7-93](), [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py:7-118](), [src/macad_gym/envs/intersection/urban_signal_intersection_3c.py:101-105](), [src/macad_gym/envs/intersection/urban_2_car_1_ped.py:115-120]()

## Environment Categories

Predefined environments are organized into three main categories based on their directory structure and characteristics:

### Homogeneous Environments

Located in `src/macad_gym/envs/homo/`, these environments feature identical agent types with similar configurations. They are designed for studying cooperative or competitive behaviors among homogeneous agents.

**Example:** `StopSign3CarTown03` features three identical 4-wheel vehicles at a stop-sign intersection.

See [Homogeneous Environments](#10.1) for detailed documentation.

### Heterogeneous Environments

Located in `src/macad_gym/envs/hete/`, these environments contain diverse agent types (vehicles, pedestrians, bicycles) with different capabilities and control modes.

**Example:** `TrafficLightSignal1B2C1PTown03` includes 1 bicycle, 2 cars, and 1 pedestrian.

See [Heterogeneous Environments](#10.2) for detailed documentation.

### Intersection Environments

Located in `src/macad_gym/envs/intersection/`, these environments focus specifically on intersection navigation scenarios, often with traffic signals.

**Examples:** `UrbanSignalIntersection3Car`, `UrbanSignalIntersection2Car1Ped1Bike`

See [Intersection Environments](#10.3) for detailed documentation.

Sources: [src/macad_gym/envs/__init__.py:1-20](), directory structure analysis

## Common Configuration Structure

All predefined environments follow a standard configuration structure with two main sections:

### Environment-Level Configuration

Defined under the `"env"` key, these settings apply to the entire simulation:

| Parameter | Common Value | Description |
|-----------|--------------|-------------|
| `server_map` | `/Game/Carla/Maps/Town03` | CARLA map to load |
| `render` | `True` | Enable visualization |
| `render_x_res` / `render_y_res` | `800 x 600` | Display resolution |
| `x_res` / `y_res` | `168 x 168` or `84 x 84` | Observation image resolution |
| `framestack` | `1` | Number of frames to stack |
| `discrete_actions` | `True` | Use discrete action space |
| `sync_server` | `True` | Synchronous simulation mode |
| `fixed_delta_seconds` | `0.05` | Fixed time step (20 Hz) |
| `spectator_loc` | `[x, y, z]` | Camera viewpoint position |

### Actor-Level Configuration

Defined under the `"actors"` key, these settings are specific to each agent:

| Parameter | Common Value | Description |
|-----------|--------------|-------------|
| `type` | `vehicle_4W`, `vehicle_2W`, `pedestrian` | Actor type |
| `enable_planner` | `True` / `False` | Enable path planning |
| `reward_function` | `corl2017` | Reward computation method |
| `camera_type` | `rgb` | Camera sensor type |
| `collision_sensor` | `on` | Enable collision detection |
| `lane_sensor` | `on` | Enable lane invasion detection |
| `manual_control` | `False` | Enable keyboard control |
| `auto_control` | `True` / `False` | Enable CARLA autopilot |
| `early_terminate_on_collision` | `True` | End episode on collision |

Sources: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:10-92](), [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py:11-117](), [src/macad_gym/envs/intersection/urban_signal_intersection_3c.py:11-98]()

## Scenario References

Most predefined environments reference predefined scenarios from the `Scenarios` class (see [Scenario System Overview](#5.1)). These scenarios define actor positions, routes, and other spatial parameters.

```mermaid
graph LR
    EnvClass["Environment Class"]
    ConfigDict["configs Dictionary"]
    ScenarioKey["scenarios Key"]
    ScenariosClass["Scenarios.local_map"]
    
    EnvClass --> ConfigDict
    ConfigDict --> ScenarioKey
    
    subgraph "Scenario References"
        SSUI3C["SSUI3C_TOWN3"]
        SUI1B2C1P["SUI1B2C1P_TOWN3"]
        SUIC3["SUIC3_TOWN3"]
        INTERSECTION["INTERSECTION_TOWN3_CAR1/2/PED1/BIKE1"]
    end
    
    ScenarioKey -.resolves to.-> ScenariosClass
    ScenariosClass --> SSUI3C
    ScenariosClass --> SUI1B2C1P
    ScenariosClass --> SUIC3
    ScenariosClass --> INTERSECTION
```

**Diagram: Environment to Scenario Mapping**

**Example scenario references:**
- `StopSign3CarTown03` uses `"SSUI3C_TOWN3"` for environment-level and actor-specific scenarios like `"SSUI3C_TOWN3_CAR1"`
- `TrafficLightSignal1B2C1PTown03` uses `"SUI1B2C1P_TOWN3"`
- `UrbanSignalIntersection3Car` uses `"SUIC3_TOWN3_CAR1"`, `"SUIC3_TOWN3_CAR2"`, `"SUIC3_TOWN3_CAR3"`

Sources: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:11](), [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:37](), [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py:12](), [src/macad_gym/envs/intersection/urban_signal_intersection_3c.py:37]()

## JSON Configuration Files

Some environments provide alternative JSON-based configuration files alongside their Python definitions. These JSON files contain the same configuration structure and can be used for external configuration management.

**Available JSON configurations:**
- [src/macad_gym/envs/intersection/urban_signal_intersection_3c.json:1-90]()
- [src/macad_gym/envs/intersection/urban_2_car_1_ped.json:1-114]()

The JSON format mirrors the Python dictionary structure:
```json
{
    "scenarios": "SUIC3_TOWN3",
    "env": { ... },
    "actors": {
        "car1": { ... },
        "car2": { ... }
    }
}
```

Sources: [src/macad_gym/envs/intersection/urban_signal_intersection_3c.json:1-90](), [src/macad_gym/envs/intersection/urban_2_car_1_ped.json:1-114]()

## Usage Pattern

All predefined environments follow the standard OpenAI Gym usage pattern:

```python
import gym
import macad_gym

# Create environment using registered ID
env = gym.make('HomoNcomIndePOIntrxMASS3CTWN3-v0')

# Standard gym interface
obs = env.reset()
action_dict = {actor_id: action for actor_id in env.configs["actors"].keys()}
obs, reward, done, info = env.step(action_dict)
env.close()
```

Each predefined environment class also includes a `__main__` block with example usage demonstrating the step loop pattern. These can be executed directly:

```bash
python -m macad_gym.envs.homo.ncom.inde.po.intrx.ma.stop_sign_3c_town03
```

Sources: [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:96-131](), [src/macad_gym/envs/hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py:121-158]()

## Environment Instantiation Workflow

```mermaid
sequenceDiagram
    participant User
    participant GymMake as "gym.make()"
    participant Registry as "Gym Registry"
    participant EnvClass as "Environment Class<br/>(e.g., StopSign3CarTown03)"
    participant MultiCarlaEnv as "MultiCarlaEnv"
    
    User->>GymMake: gym.make('HomoNcomIndePOIntrxMASS3CTWN3-v0')
    GymMake->>Registry: lookup('HomoNcomIndePOIntrxMASS3CTWN3-v0')
    Registry-->>GymMake: entry_point: macad_gym.envs:HomoNcomIndePOIntrxMASS3CTWN3
    GymMake->>EnvClass: __init__()
    EnvClass->>EnvClass: Define self.configs dictionary
    EnvClass->>MultiCarlaEnv: super().__init__(self.configs)
    MultiCarlaEnv->>MultiCarlaEnv: Parse and validate configs
    MultiCarlaEnv->>MultiCarlaEnv: Initialize action/observation spaces
    MultiCarlaEnv-->>EnvClass: Environment initialized
    EnvClass-->>GymMake: Instance ready
    GymMake-->>User: Environment instance
```

**Diagram: Environment Instantiation Sequence**

Sources: [src/macad_gym/__init__.py:41-42](), [src/macad_gym/envs/homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py:9-93]()

## Summary Table of Registered Environments

Based on the code analysis, the following environments are explicitly registered:

| Environment ID | Class Name | File Location | Agent Types | Map |
|----------------|------------|---------------|-------------|-----|
| `HomoNcomIndePOIntrxMASS3CTWN3-v0` | `StopSign3CarTown03` | `homo/ncom/inde/po/intrx/ma/stop_sign_3c_town03.py` | 3 x vehicle_4W | Town03 |
| `HeteNcomIndePOIntrxMATLS1B2C1PTWN3-v0` | `TrafficLightSignal1B2C1PTown03` | `hete/ncom/inde/po/intrx/ma/traffic_light_signal_1b2c1p_town03.py` | 2 x vehicle_4W, 1 x vehicle_2W, 1 x pedestrian | Town03 |

Additional environment classes available but not explicitly shown in registration:

| Class Name | File Location | Agent Types | Map |
|------------|---------------|-------------|-----|
| `UrbanSignalIntersection3Car` | `intersection/urban_signal_intersection_3c.py` | 3 x vehicle_4W | Town03 |
| `UrbanSignalIntersection2Car1Ped1Bike` | `intersection/urban_2_car_1_ped.py` | 2 x vehicle_4W, 1 x pedestrian, 1 x vehicle_2W | Town03 |

**Note:** The `_AVAILABLE_ENVS` dictionary shown in [src/macad_gym/__init__.py:21-39]() contains only 2 entries in the provided code. The documentation mentions "34 registered environments" in the high-level diagrams, suggesting additional environments may exist in the full codebase but are not shown in the provided files.

Sources: [src/macad_gym/__init__.py:21-39](), [src/macad_gym/envs/__init__.py:1-20]()

## Next Steps

For detailed information about specific environment types:
- [Homogeneous Environments](#10.1) - Environments with identical agent types
- [Heterogeneous Environments](#10.2) - Environments with mixed agent types
- [Intersection Environments](#10.3) - Intersection-focused scenarios
- [Environment Naming Convention](#10.4) - Understanding the naming scheme

To create your own custom environments, see [Creating Custom Environments](#11).

---

