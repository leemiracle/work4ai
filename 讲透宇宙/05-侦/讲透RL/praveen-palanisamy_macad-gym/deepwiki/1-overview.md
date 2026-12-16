<!-- source: DeepWiki mcp.deepwiki.com · repo praveen-palanisamy/macad-gym · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [README.md](README.md)
- [conda_env.yml](conda_env.yml)
- [examples/basic_agent.py](examples/basic_agent.py)
- [setup.py](setup.py)
- [src/macad_gym/__init__.py](src/macad_gym/__init__.py)
- [src/macad_gym/envs/__init__.py](src/macad_gym/envs/__init__.py)
- [src/macad_gym/envs/intersection/__init__.py](src/macad_gym/envs/intersection/__init__.py)

</details>



## Purpose and Scope

This document provides a high-level introduction to MACAD-Gym, a multi-agent reinforcement learning platform for autonomous driving built on CARLA Simulator. It covers the system's purpose, architecture, core components, and how they interact to provide OpenAI Gym-compatible learning environments for multi-agent autonomous driving scenarios.

For installation and setup instructions, see [Installation and Setup](#2.1). For detailed API documentation, see [API Reference](#14).

**Sources:** [README.md:1-224]()

## What is MACAD-Gym?

MACAD-Gym (Multi-Agent Connected Autonomous Driving Gym) is a training platform that provides OpenAI Gym-compatible learning environments for training Deep Reinforcement Learning algorithms in autonomous driving scenarios. The platform supports:

- **Multi-agent settings**: Multiple autonomous agents operating simultaneously
- **Heterogeneous actors**: Different vehicle types (cars, bikes, pedestrians)
- **Communication modes**: Communicating and non-communicating agents
- **Observation models**: Partial observability (PO) and full observability (FO)
- **Various scenarios**: Intersections with traffic lights, stop signs, urban environments

The platform is built on top of CARLA Simulator (version 0.9.x and above) and provides a standard OpenAI Gym interface, making it compatible with existing RL libraries such as Ray RLlib, PyTorch, and TensorFlow.

**Sources:** [README.md:2-8](), [setup.py:23-24](), [CITATION.cff:3-4]()

## System Architecture

```mermaid
graph TB
    subgraph UserLayer["User Layer"]
        RLResearcher["RL Researcher/Developer"]
        GymAPI["gym.make()<br/>reset()<br/>step()<br/>render()"]
    end
    
    subgraph MACADGymPackage["MACAD-Gym Package (macad_gym)"]
        InitModule["__init__.py<br/>_AVAILABLE_ENVS<br/>register()"]
        
        subgraph EnvLayer["Environment Layer"]
            MultiCarlaEnv["MultiCarlaEnv<br/>Core orchestrator"]
            ConcreteEnvs["Concrete Environments<br/>StopSign3CarTown03<br/>TrafficLightSignal1B2C1PTown03"]
        end
        
        subgraph ConfigLayer["Configuration Layer"]
            Scenarios["Scenarios<br/>SSUI3C_TOWN3<br/>DEFAULT_SCENARIO_TOWN1"]
            Configs["DEFAULT_MULTIENV_CONFIG<br/>JSON configs"]
        end
        
        subgraph SensorLayer["Sensor & Observation"]
            CameraManager["CameraManager<br/>RGB/Depth/Semseg"]
            CollisionSensor["CollisionSensor"]
            LaneInvasionSensor["LaneInvasionSensor"]
        end
        
        subgraph ControlLayer["Control & Navigation"]
            PathTracker["PathTracker<br/>GlobalRoutePlanner"]
            KeyboardControl["KeyboardControl"]
        end
        
        subgraph RewardLayer["Reward & Termination"]
            RewardPolicies["Reward.compute_reward()<br/>corl2017<br/>lane_keep"]
        end
        
        subgraph VisualizationLayer["Visualization"]
            Render["Render.multi_view_render()"]
            HUD["HUD"]
        end
    end
    
    subgraph CARLALayer["CARLA Simulator"]
        CARLAServer["CarlaUE4.sh<br/>CARLA Server"]
        CARLAPythonAPI["carla.Client<br/>carla.World"]
        TrafficManager["TrafficManager"]
    end
    
    RLResearcher -->|"defines agents"| GymAPI
    GymAPI -->|"gym.make(env_id)"| InitModule
    InitModule -->|"instantiates"| ConcreteEnvs
    ConcreteEnvs -->|"inherits from"| MultiCarlaEnv
    
    MultiCarlaEnv -->|"loads"| Scenarios
    MultiCarlaEnv -->|"uses"| Configs
    MultiCarlaEnv -->|"manages"| CameraManager
    MultiCarlaEnv -->|"manages"| CollisionSensor
    MultiCarlaEnv -->|"manages"| LaneInvasionSensor
    MultiCarlaEnv -->|"uses"| PathTracker
    MultiCarlaEnv -->|"optional"| KeyboardControl
    MultiCarlaEnv -->|"computes"| RewardPolicies
    MultiCarlaEnv -->|"renders via"| Render
    
    MultiCarlaEnv <-->|"client.connect()"| CARLAPythonAPI
    CARLAPythonAPI <-->|"RPC"| CARLAServer
    CARLAPythonAPI -->|"controls"| TrafficManager
    
    CameraManager -->|"sensor callbacks"| CARLAPythonAPI
    CollisionSensor -->|"event callbacks"| CARLAPythonAPI
    LaneInvasionSensor -->|"event callbacks"| CARLAPythonAPI
```

**MACAD-Gym System Architecture**

The system follows a layered architecture with clear separation of concerns:

1. **User Layer**: RL researchers interact through the standard OpenAI Gym API (`gym.make()`, `reset()`, `step()`, `render()`)
2. **MACAD-Gym Package**: Core platform implementing multi-agent orchestration, sensors, navigation, and rewards
3. **CARLA Layer**: Underlying simulation engine providing physics, rendering, and actor control

The `MultiCarlaEnv` class serves as the central orchestrator, managing all subsystems and coordinating between the Gym interface and CARLA simulator.

**Sources:** [README.md:1-52](), [src/macad_gym/__init__.py:1-52](), [src/macad_gym/envs/__init__.py:1-20]()

## Core Components

### Environment Registry and Discovery

MACAD-Gym registers environments with OpenAI Gym during package import. The `_AVAILABLE_ENVS` dictionary in [`src/macad_gym/__init__.py:21-39`]() defines all available environments with their entry points and descriptions.

```mermaid
graph LR
    Import["import macad_gym"]
    InitPy["__init__.py"]
    AvailableEnvs["_AVAILABLE_ENVS<br/>{env_id: {entry_point, description}}"]
    RegLoop["for env_id, val in _AVAILABLE_ENVS.items()"]
    GymRegister["gym.envs.registration.register()"]
    GymRegistry["OpenAI Gym Registry"]
    GymMake["gym.make(env_id)"]
    EnvInstance["Environment Instance"]
    
    Import --> InitPy
    InitPy --> AvailableEnvs
    AvailableEnvs --> RegLoop
    RegLoop --> GymRegister
    GymRegister --> GymRegistry
    GymRegistry --> GymMake
    GymMake --> EnvInstance
```

**Environment Registration Process**

Users can list available environments using `macad_gym.list_available_envs()` function defined at [`src/macad_gym/__init__.py:45-51`]().

**Sources:** [src/macad_gym/__init__.py:1-52]()

### MultiCarlaEnv - Central Orchestrator

`MultiCarlaEnv` is the core class that:
- Manages CARLA server lifecycle and connections
- Spawns and destroys actors (vehicles, pedestrians)
- Attaches and manages sensors (cameras, collision, lane invasion)
- Processes observations and computes rewards
- Handles synchronous/asynchronous simulation modes
- Provides rendering capabilities

For detailed information about `MultiCarlaEnv`, see [MultiCarlaEnv - The Core Environment](#3.1).

**Sources:** [src/macad_gym/envs/__init__.py:1-20]()

### Configuration System

MACAD-Gym uses a flexible hierarchical configuration system that merges:
1. **Default configurations**: `DEFAULT_MULTIENV_CONFIG` providing base settings
2. **Scenario configurations**: Predefined scenarios from `Scenarios` class
3. **JSON configurations**: Custom per-environment settings
4. **Runtime parameters**: Command-line arguments and environment variables

Configuration parameters control:
- Server settings (map, synchronous mode, time step)
- Actor properties (type, sensors, spawn points, reward functions)
- Environment behavior (discrete vs continuous actions, rendering, recording)

For comprehensive configuration documentation, see [Configuration System](#4).

**Sources:** [README.md:84-143](), [examples/basic_agent.py:6-8]()

### Scenario System

The `Scenarios` class provides predefined driving scenarios with pre-configured actor positions, routes, and objectives. Key scenarios include:

| Scenario | Description | Actors | Map |
|----------|-------------|--------|-----|
| `SSUI3C_TOWN3` | Stop Sign Urban Intersection | 3 Cars | Town03 |
| `SUI3C_TOWN3` | Signal Urban Intersection | 3 Cars | Town03 |
| `DEFAULT_SCENARIO_TOWN1` | Basic scenario | Configurable | Town01 |
| `CoRL2017` scenarios | Research benchmark tasks | Varies | Town01 |

Scenarios use `nodeid_coord_map` to translate integer node IDs to world coordinates for spawn and goal positions.

For details on scenario creation, see [Scenarios and Maps](#5).

**Sources:** [README.md:84-143]()

## Key Features

### Multi-Agent Support

```mermaid
graph LR
    ActionDict["action_dict<br/>{car1: action1,<br/>car2: action2,<br/>car3: action3}"]
    Step["env.step(action_dict)"]
    ObsDict["obs_dict<br/>{car1: obs1,<br/>car2: obs2,<br/>car3: obs3}"]
    RewardDict["reward_dict<br/>{car1: r1,<br/>car2: r2,<br/>car3: r3}"]
    DoneDict["done_dict<br/>{car1: d1,<br/>car2: d2,<br/>car3: d3,<br/>__all__: bool}"]
    
    ActionDict --> Step
    Step --> ObsDict
    Step --> RewardDict
    Step --> DoneDict
```

**Multi-Agent Dictionary Interface**

MACAD-Gym extends the standard Gym interface to support multiple agents through dictionary-based action and observation spaces. Each agent is identified by a unique `actor_id` (e.g., `"car1"`, `"car2"`). The `__all__` key in `done_dict` indicates episode termination.

**Sources:** [README.md:144-195](), [examples/basic_agent.py:1-42]()

### OpenAI Gym Compatibility

MACAD-Gym environments implement the standard OpenAI Gym interface:

```python
import gym
import macad_gym

env = gym.make("HomoNcomIndePOIntrxMASS3CTWN3-v0")
obs = env.reset()
obs, reward, done, info = env.step(action)
env.render()
env.close()
```

This compatibility allows seamless integration with existing RL frameworks and training pipelines.

**Sources:** [README.md:104-108](), [examples/basic_agent.py:3-5]()

### Environment Naming Convention

Environment IDs follow a structured naming convention that encodes scenario characteristics:

```
HomoNcomIndePOIntrxMASS3CTWN3-v0
 │   │    │   │  │    │  │ │  │  │
 │   │    │   │  │    │  │ │  │  └─ Version
 │   │    │   │  │    │  │ │  └──── Town/Map (Town3)
 │   │    │   │  │    │  │ └─────── Actor count (3 Cars)
 │   │    │   │  │    │  └────────── Scenario type (Stop Sign)
 │   │    │   │  │    └───────────── Multi-Agent (MA)
 │   │    │   │  └────────────────── Intersection (Intrx)
 │   │    │   └───────────────────── Partial Observability (PO)
 │   │    └───────────────────────── Independent agents (Inde)
 │   └────────────────────────────── Non-communicating (Ncom)
 └────────────────────────────────── Homogeneous agents (Homo)
```

For complete naming convention details, see [Environment Naming Convention](#10.4).

**Sources:** [README.md:88-94](), [src/macad_gym/__init__.py:22-38]()

### Multi-GPU Support

MACAD-Gym automatically selects the least-loaded GPU for CARLA server instances, enabling parallel training across multiple GPUs. The system uses `GPUtil` to monitor GPU utilization and the `DISPLAY` environment variable for GPU selection.

**Sources:** [README.md:218-220](), [setup.py:34]()

## Integration Points

### OpenAI Gym Integration

```mermaid
sequenceDiagram
    participant User
    participant GymRegistry as "gym.envs.registration"
    participant InitModule as "__init__.py"
    participant MultiCarlaEnv
    participant CARLA as "CARLA Server"
    
    User->>InitModule: import macad_gym
    InitModule->>GymRegistry: register(id, entry_point)
    Note over GymRegistry: Environments now discoverable
    
    User->>GymRegistry: gym.make("HomoNcomIndePOIntrxMASS3CTWN3-v0")
    GymRegistry->>MultiCarlaEnv: __init__(configs)
    MultiCarlaEnv->>CARLA: Connect & initialize
    MultiCarlaEnv-->>GymRegistry: env instance
    GymRegistry-->>User: env instance
    
    User->>MultiCarlaEnv: reset()
    MultiCarlaEnv-->>User: observations
    
    User->>MultiCarlaEnv: step(actions)
    MultiCarlaEnv-->>User: obs, rewards, dones, info
```

**Gym Integration Flow**

The registration happens automatically during `import macad_gym` at [`src/macad_gym/__init__.py:41-42`](), making all environments discoverable through `gym.make()`.

**Sources:** [src/macad_gym/__init__.py:5-42](), [examples/basic_agent.py:2-3]()

### CARLA Simulator Integration

MACAD-Gym communicates with CARLA through the CARLA Python API. The integration involves:

1. **Server Management**: Starting/stopping CARLA server processes
2. **Client Connection**: Establishing RPC connection via `carla.Client`
3. **World Control**: Loading maps, setting synchronous mode, managing time steps
4. **Actor Control**: Spawning vehicles/pedestrians, applying controls
5. **Sensor Data**: Receiving camera images and sensor events through callbacks
6. **Traffic Management**: Spawning NPC vehicles through `TrafficManager`

The CARLA Python API path is automatically added to `sys.path` at [`src/macad_gym/__init__.py:16-18`]() during package import.

**Sources:** [src/macad_gym/__init__.py:16-18](), [README.md:60-82]()

## Typical Usage Workflow

```mermaid
graph TB
    Start["Start"]
    ImportLibs["import gym<br/>import macad_gym"]
    CreateEnv["env = gym.make(env_id)"]
    GetConfigs["configs = env.configs"]
    CreateAgent["agent = Agent(configs)"]
    Reset["obs = env.reset()"]
    
    CheckDone{"done['__all__']?"}
    GetAction["action = agent.get_action(obs)"]
    Step["obs, reward, done, info = env.step(action)"]
    Train["agent.train(obs, reward, done)"]
    
    Close["env.close()"]
    End["End"]
    
    Start --> ImportLibs
    ImportLibs --> CreateEnv
    CreateEnv --> GetConfigs
    GetConfigs --> CreateAgent
    CreateAgent --> Reset
    Reset --> CheckDone
    CheckDone -->|"No"| GetAction
    GetAction --> Step
    Step --> Train
    Train --> CheckDone
    CheckDone -->|"Yes"| Close
    Close --> End
```

**Standard Training Loop Workflow**

A typical training workflow involves:

1. **Import**: Import gym and macad_gym packages
2. **Environment Creation**: Use `gym.make()` with environment ID
3. **Agent Initialization**: Create agent using environment configs
4. **Episode Loop**: Repeatedly reset environment and run step loop
5. **Action-Observation Cycle**: Agent produces actions, environment returns observations and rewards
6. **Cleanup**: Close environment to release resources

A complete example is provided at [`examples/basic_agent.py:1-42`]().

**Sources:** [examples/basic_agent.py:1-42](), [README.md:149-195]()

## Package Structure

MACAD-Gym follows a hierarchical package structure:

```
macad_gym/
├── __init__.py              # Package initialization, registration
├── carla/                   # CARLA integration modules
│   └── multi_env.py        # MultiCarlaEnv implementation
├── core/                    # Core utilities
│   ├── sensors/            # Sensor implementations
│   ├── controllers/        # Control logic
│   └── maps/               # Map utilities
└── envs/                    # Concrete environment definitions
    ├── homo/               # Homogeneous scenarios
    ├── hete/               # Heterogeneous scenarios
    └── intersection/       # Intersection scenarios
```

For detailed package structure documentation, see [Package Structure](#13.1).

**Sources:** [src/macad_gym/__init__.py:1-52](), [src/macad_gym/envs/__init__.py:1-20]()

## Dependencies

Core dependencies (specified in [`setup.py:33-35`]() and [`conda_env.yml:30-114`]()):

| Dependency | Purpose |
|------------|---------|
| `gym` | OpenAI Gym API |
| `carla>=0.9.3` | CARLA Python API client |
| `GPUtil` | GPU utilization monitoring |
| `pygame` | Rendering and keyboard input |
| `opencv-python` | Image processing |
| `networkx` | Graph algorithms for path planning |

Optional dependencies for training:
- Ray RLlib (distributed RL training)
- PyTorch / TensorFlow (deep learning backends)

**Sources:** [setup.py:33-35](), [conda_env.yml:30-114]()

## Documentation Structure

This documentation is organized into the following sections:

- **[Getting Started](#2)**: Installation, quick start, environment discovery
- **[Core Architecture](#3)**: Deep dive into system components and interactions
- **[Configuration System](#4)**: Environment and actor configuration
- **[Scenarios and Maps](#5)**: Predefined scenarios and map utilities
- **[Observation System](#6)**: Sensor management and observation processing
- **[Action System](#7)**: Action spaces and control modes
- **[Rewards and Termination](#8)**: Reward functions and episode termination
- **[Visualization and Rendering](#9)**: Display and recording capabilities
- **[Predefined Environments](#10)**: Reference for built-in environments
- **[Creating Custom Environments](#11)**: Guide for extending MACAD-Gym
- **[Advanced Topics](#12)**: Multi-GPU, synchronization, error handling
- **[Development Guide](#13)**: Contributing to MACAD-Gym
- **[API Reference](#14)**: Comprehensive API documentation

**Sources:** [README.md:1-224]()

## Citation

MACAD-Gym is documented in the following publications:

**Conference Paper:**
```
Palanisamy, P. (2020). MACAD-Gym: Multi-Agent Reinforcement Learning 
for Connected Autonomous Driving. 2020 International Joint Conference 
on Neural Networks (IJCNN). IEEE. DOI: 10.1109/IJCNN48605.2020.9207663
```

**arXiv Preprint:**
```
Palanisamy, P. (2019). Multi-Agent Connected Autonomous Driving using 
Deep Reinforcement Learning. arXiv preprint arXiv:1911.04175.
```

For complete citation information, see [`CITATION.cff:1-26`]() and [`README.md:197-216`]().

**Sources:** [CITATION.cff:1-26](), [README.md:197-216]()

---

