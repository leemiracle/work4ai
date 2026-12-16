<!-- source: DeepWiki mcp.deepwiki.com · repo Lauqz/Drone-Swarm-RL-airsim-sb3 · page 3 System Architecture · fetched 2026-12-07 -->

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [multi_agent/airsim/config.yml](multi_agent/airsim/config.yml)
- [multi_agent/airsim/scripts/__init__.py](multi_agent/airsim/scripts/__init__.py)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the system architecture for the Drone Swarm RL repository. It covers the high-level architectural components, their interactions, and the key design patterns that enable multi-agent reinforcement learning with AirSim simulation. The architecture supports both single-agent and multi-agent training modes through a configuration-driven approach.

For detailed information about specific components, see [Multi-Agent Environment](#3.1), [Neural Network Architectures](#3.2), and [AirSim Integration](#3.3). For configuration options, see [Configuration](#5).

## High-Level System Architecture

The system follows a layered architecture pattern with clear separation between configuration, environment management, simulation integration, and training components.

### Overall Architecture Diagram

```mermaid
graph TB
    subgraph ConfigLayer["Configuration Layer"]
        ConfigYML["config.yml"]
        EnvYML["environment.yml"]
        SettingsJSON["settings.json"]
    end
    
    subgraph EnvironmentLayer["Environment Layer"]
        EnvInit["__init__.py"]
        AirSimDroneEnv["AirSimDroneEnv"]
        GymRegister["gymnasium.register()"]
    end
    
    subgraph SimulationLayer["AirSim Integration Layer"]
        AirSimClient["airsim.MultirotorClient"]
        AirSimTypes["airsim.types"]
        AirSimUtils["airsim.utils"]
    end
    
    subgraph TrainingLayer["Training Layer"]
        TrainScript["train.py"]
        EvalScript["evaluate.py"]
        PPOAgent["PPO Agent"]
        NeuralNets["CNN Architectures"]
    end
    
    subgraph ExternalSystems["External Systems"]
        UE4["Unreal Engine 4"]
        AirSimSim["AirSim Simulator"]
        StableBaselines3["Stable-Baselines3"]
        PettingZoo["PettingZoo"]
    end
    
    ConfigYML --> AirSimDroneEnv
    ConfigYML --> TrainScript
    ConfigYML --> EvalScript
    
    EnvInit --> GymRegister
    GymRegister --> AirSimDroneEnv
    
    AirSimDroneEnv --> AirSimClient
    AirSimDroneEnv --> PettingZoo
    
    TrainScript --> PPOAgent
    TrainScript --> StableBaselines3
    EvalScript --> PPOAgent
    
    PPOAgent --> NeuralNets
    
    AirSimClient --> AirSimSim
    AirSimSim --> UE4
    
    SettingsJSON --> AirSimSim
    EnvYML --> TrainingLayer
```

Sources: [README.md:1-153](), [multi_agent/airsim/config.yml:1-6](), [multi_agent/airsim/scripts/__init__.py:1-8]()

## Core Architectural Components

The system is built around five core architectural components that work together to enable multi-agent drone training.

### Component Interaction Matrix

| Component | Configuration | Environment | Simulation | Training | External |
|-----------|--------------|-------------|------------|----------|----------|
| **Configuration** | config.yml, settings.json | ✓ Controls env setup | ✓ AirSim settings | ✓ Training params | - |
| **Environment** | ✓ Reads config | AirSimDroneEnv core | ✓ Client integration | ✓ Obs/action space | ✓ Gymnasium API |
| **Simulation** | ✓ Uses settings | ✓ Provides data | AirSim client libs | - | ✓ UE4 integration |
| **Training** | ✓ Uses config | ✓ Env interaction | - | PPO, CNNs | ✓ SB3, PettingZoo |
| **External** | - | ✓ Standards compliance | ✓ Physics engine | ✓ RL algorithms | API definitions |

## Configuration-Driven Architecture

The system uses a configuration-driven approach where behavior is controlled through YAML and JSON configuration files rather than hardcoded values.

### Configuration Flow Diagram

```mermaid
flowchart TD
    subgraph ConfigFiles["Configuration Files"]
        ConfigYML["config.yml<br/>train_mode: single_rgb<br/>test_mode: single_rgb<br/>num_drones: 5"]
        EnvYML["environment.yml<br/>Python dependencies<br/>Conda environment"]
        SettingsJSON["settings.json<br/>AirSim drone spawn<br/>positions and settings"]
    end
    
    subgraph RuntimeConfig["Runtime Configuration"]
        TrainMode["train_mode selection"]
        TestMode["test_mode selection"] 
        DroneCount["num_drones parameter"]
    end
    
    subgraph SystemBehavior["System Behavior"]
        EnvCreation["AirSimDroneEnv instantiation"]
        ObservationSpace["Observation space setup<br/>(RGB/depth/multi-camera)"]
        ActionSpace["Action space configuration"]
        DroneSpawn["Multiple drone spawning"]
    end
    
    ConfigYML --> TrainMode
    ConfigYML --> TestMode
    ConfigYML --> DroneCount
    
    TrainMode --> ObservationSpace
    TestMode --> ObservationSpace
    DroneCount --> DroneSpawn
    DroneCount --> EnvCreation
    
    SettingsJSON --> DroneSpawn
    EnvYML --> EnvCreation
    
    ObservationSpace --> EnvCreation
    ActionSpace --> EnvCreation
```

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:40-41](), [README.md:83-84]()

## Environment Registration and Initialization

The system uses Gymnasium's environment registration pattern to make the custom AirSim environment available for training frameworks.

### Environment Registration Flow

```mermaid
sequenceDiagram
    participant Init as "__init__.py"
    participant Gym as "gymnasium.register()"
    participant Factory as "Environment Factory"
    participant AirSimEnv as "AirSimDroneEnv"
    participant AirSimClient as "airsim.MultirotorClient"
    
    Init->>Gym: register(id="airsim-env-v0")
    Init->>Gym: entry_point="scripts:AirSimDroneEnv"
    
    note over Factory: Training script calls gym.make()
    Factory->>AirSimEnv: Instantiate environment
    AirSimEnv->>AirSimClient: Connect to simulator
    AirSimClient-->>AirSimEnv: Connection established
    AirSimEnv-->>Factory: Environment ready
    Factory-->>Init: Return configured environment
```

Sources: [multi_agent/airsim/scripts/__init__.py:1-8]()

## Data Flow Architecture

The system implements a multi-agent data flow where observations, actions, and rewards flow between multiple drones and the central training algorithm.

### Multi-Agent Data Flow Diagram

```mermaid
graph LR
    subgraph DroneAgents["Drone Agents"]
        Drone0["drone_0"]
        Drone1["drone_1"] 
        DroneN["drone_n"]
    end
    
    subgraph ObservationProcessing["Observation Processing"]
        RGBCapture["RGB Image Capture"]
        DepthCapture["Depth Image Capture"]
        StateInfo["Position/Velocity State"]
        ObsDict["Observation Dictionary"]
    end
    
    subgraph ActionProcessing["Action Processing"]
        ActionDict["Action Dictionary"]
        VelocityCommands["Velocity Commands"]
        MovementExecution["Movement Execution"]
    end
    
    subgraph RewardSystem["Reward System"]
        CollisionCheck["Collision Detection"]
        GoalReward["Goal Achievement"]
        RewardDict["Reward Dictionary"]
    end
    
    Drone0 --> RGBCapture
    Drone1 --> RGBCapture  
    DroneN --> RGBCapture
    
    Drone0 --> DepthCapture
    Drone1 --> DepthCapture
    DroneN --> DepthCapture
    
    Drone0 --> StateInfo
    Drone1 --> StateInfo
    DroneN --> StateInfo
    
    RGBCapture --> ObsDict
    DepthCapture --> ObsDict
    StateInfo --> ObsDict
    
    ObsDict --> ActionDict
    ActionDict --> VelocityCommands
    VelocityCommands --> MovementExecution
    
    MovementExecution --> CollisionCheck
    MovementExecution --> GoalReward
    CollisionCheck --> RewardDict
    GoalReward --> RewardDict
    
    MovementExecution --> Drone0
    MovementExecution --> Drone1
    MovementExecution --> DroneN
```

Sources: [multi_agent/airsim/config.yml:1-6](), [README.md:7-10]()

## System Integration Points

The architecture defines several key integration points where different layers interact:

### Integration Point Summary

| Integration Point | Source Component | Target Component | Interface Type | Purpose |
|------------------|------------------|------------------|----------------|---------|
| **Environment Registration** | `__init__.py` | Gymnasium | Python API | Custom env availability |
| **Configuration Loading** | `config.yml` | `AirSimDroneEnv` | YAML parsing | Runtime behavior control |
| **Simulation Communication** | `AirSimDroneEnv` | AirSim Simulator | RPC/TCP | Drone control and sensing |
| **Training Integration** | Training scripts | Stable-Baselines3 | SB3 API | RL algorithm execution |
| **Multi-Agent Support** | `AirSimDroneEnv` | PettingZoo | PettingZoo API | Multi-agent training |

The architecture provides flexibility through its configuration-driven design while maintaining clear separation of concerns between simulation, environment management, and training components. This design enables both single-agent and multi-agent training modes with minimal code changes, controlled primarily through configuration parameters.

Sources: [multi_agent/airsim/scripts/__init__.py:1-8](), [multi_agent/airsim/config.yml:1-6](), [README.md:1-153]()

---

