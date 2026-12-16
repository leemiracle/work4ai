<!-- source: DeepWiki mcp.deepwiki.com · repo zfw1226/gym-unrealcv · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/EnvLists.md](doc/EnvLists.md)
- [doc/config_env.md](doc/config_env.md)
- [doc/run_docker.md](doc/run_docker.md)
- [gym_unrealcv/__init__.py](gym_unrealcv/__init__.py)
- [gym_unrealcv/envs/__init__.py](gym_unrealcv/envs/__init__.py)
- [gym_unrealcv/envs/navigation/interaction.py](gym_unrealcv/envs/navigation/interaction.py)
- [gym_unrealcv/envs/tracking/__init__.py](gym_unrealcv/envs/tracking/__init__.py)
- [gym_unrealcv/envs/tracking/interaction.py](gym_unrealcv/envs/tracking/interaction.py)
- [gym_unrealcv/envs/tracking/reward.py](gym_unrealcv/envs/tracking/reward.py)
- [gym_unrealcv/envs/unrealcv_tracking_1vn.py](gym_unrealcv/envs/unrealcv_tracking_1vn.py)
- [gym_unrealcv/envs/utils/unrealcv_basic.py](gym_unrealcv/envs/utils/unrealcv_basic.py)

</details>



## Purpose and Scope

Gym-UnrealCV is a Python framework that integrates Unreal Engine with OpenAI Gym to create realistic virtual world environments for visual reinforcement learning research. The system provides a standardized interface for training and evaluating reinforcement learning agents in photorealistic 3D environments across three primary task categories: object searching, active object tracking, and robotic arm control.

The framework handles the complexity of connecting Python-based RL algorithms to Unreal Engine simulations through the UnrealCV plugin, enabling researchers to focus on algorithm development rather than environment setup and communication protocols.

For specific environment configuration details, see [Configuration and Customization](#6). For training examples and baseline implementations, see [Training Examples](#5).

## System Architecture

The gym-unrealcv system follows a layered architecture that bridges the gap between OpenAI Gym's standardized RL interface and Unreal Engine's simulation capabilities:

```mermaid
graph TB
    subgraph "Python RL Layer"
        Agent["RL Agent<br/>(DQN, DDPG, etc.)"]
        GymEnv["OpenAI Gym Environment<br/>step(), reset(), render()"]
    end
    
    subgraph "Gym-UnrealCV Core"
        EnvReg["Environment Registration<br/>gym_unrealcv.__init__.register()"]
        EnvClasses["Environment Classes<br/>UnrealCvSearch_base<br/>UnrealCvTracking_1vn<br/>UnrealCvRobotArm_reach"]
        WrapperSystem["Wrapper System<br/>NavAgents, TimeDilation<br/>EarlyDone, Monitor"]
    end
    
    subgraph "Communication Layer"
        InteractionClasses["Interaction Classes<br/>Navigation, Tracking"]
        UnrealCvBasic["UnrealCv Base Class<br/>unrealcv_basic.UnrealCv"]
        UnrealCvClient["UnrealCV Python Client<br/>TCP/Unix Socket"]
    end
    
    subgraph "Unreal Engine Layer"
        UnrealRunner["Unreal Binary Runner<br/>env_unreal.RunUnreal"]
        UnrealCvPlugin["UnrealCV Plugin<br/>TCP Server"]
        UnrealBinaries["Environment Binaries<br/>RealisticRoom, UrbanCity<br/>SplineCharacter, etc."]
    end
    
    Agent --> GymEnv
    GymEnv --> EnvReg
    EnvReg --> EnvClasses
    EnvClasses --> WrapperSystem
    WrapperSystem --> InteractionClasses
    InteractionClasses --> UnrealCvBasic
    UnrealCvBasic --> UnrealCvClient
    UnrealCvClient --> UnrealCvPlugin
    UnrealCvPlugin --> UnrealBinaries
    UnrealRunner --> UnrealBinaries
```

Sources: [gym_unrealcv/__init__.py:1-201](), [gym_unrealcv/envs/__init__.py:1-9](), [gym_unrealcv/envs/utils/unrealcv_basic.py:12-23](), [README.md:53-58]()

## Core Components

### Environment Registration System

The system automatically registers hundreds of environment variants through a programmatic registration process in the main initialization file. Each environment is registered with specific combinations of:

- **Scene types**: `RealisticRoom`, `Arch1`, `City1`, `City2`, `DuelingRoom`, etc.
- **Action spaces**: `Discrete` or `Continuous` 
- **Observation types**: `Color`, `Depth`, `Rgbd`, `Gray`, `Pose`, `Mask`
- **Reset strategies**: `random`, `waypoint`, `testpoint`, `Static`, `Random`
- **Task-specific parameters**: target objects, navigation behaviors, multi-agent configurations

```mermaid
graph LR
    subgraph "Environment Registration Process"
        InitFile["gym_unrealcv.__init__.py"]
        RegisterFunc["gym.envs.registration.register()"]
        LoadEnvSetting["load_env_setting()"]
        JSONConfig["JSON Configuration Files<br/>searching/*.json<br/>tracking/*.json<br/>robotarm/*.json"]
    end
    
    subgraph "Generated Environment IDs"
        SearchEnvs["UnrealSearch-{env}{category}-{action}{obs}-v{reset}"]
        TrackEnvs["UnrealTrack-{env}{target}-{action}{obs}-v{reset}"]
        ArmEnvs["UnrealArm-{action}{obs}-v{version}"]
    end
    
    InitFile --> RegisterFunc
    InitFile --> LoadEnvSetting
    LoadEnvSetting --> JSONConfig
    RegisterFunc --> SearchEnvs
    RegisterFunc --> TrackEnvs
    RegisterFunc --> ArmEnvs
```

Sources: [gym_unrealcv/__init__.py:7-201](), [gym_unrealcv/envs/utils/misc.py]()

### Communication Architecture

The communication system implements a client-server architecture where Python environments communicate with Unreal Engine through TCP sockets and the UnrealCV plugin:

```mermaid
graph TB
    subgraph "Python Process"
        EnvInstance["Environment Instance<br/>UnrealCvTracking_1vn"]
        InteractionLayer["Interaction Layer<br/>Tracking(Navigation)"]
        UnrealCvBase["UnrealCv Base<br/>unrealcv_basic.UnrealCv"]
        PythonClient["unrealcv.Client<br/>(TCP/Unix Socket)"]
    end
    
    subgraph "Communication Protocol"
        Commands["UnrealCV Commands<br/>vget /camera/{id}/{viewmode}<br/>vset /camera/{id}/pose<br/>vbp {target} set_move"]
        Responses["Response Data<br/>Images (PNG/BMP)<br/>Poses, Status<br/>Depth (NPY)"]
    end
    
    subgraph "Unreal Engine Process"
        UnrealCvServer["UnrealCV Plugin Server<br/>TCP Server + Command Parser"]
        UnrealEngine["Unreal Engine Runtime<br/>Physics, Rendering, AI"]
        GameObjects["Game Objects<br/>Cameras, Characters<br/>Environment Assets"]
    end
    
    EnvInstance --> InteractionLayer
    InteractionLayer --> UnrealCvBase
    UnrealCvBase --> PythonClient
    PythonClient -->|"Send"| Commands
    Commands --> UnrealCvServer
    UnrealCvServer --> UnrealEngine
    UnrealEngine --> GameObjects
    GameObjects --> UnrealEngine
    UnrealEngine --> UnrealCvServer
    UnrealCvServer -->|"Return"| Responses
    Responses --> PythonClient
```

Sources: [gym_unrealcv/envs/utils/unrealcv_basic.py:12-42](), [gym_unrealcv/envs/tracking/interaction.py:7-11](), [gym_unrealcv/envs/navigation/interaction.py:9-12]()

## Environment Type Hierarchy

The system supports three main categories of reinforcement learning environments, each with specialized classes and interaction patterns:

| Environment Type | Base Class | Interaction Class | Primary Use Case |
|------------------|------------|-------------------|------------------|
| Object Searching | `UnrealCvSearch_base` | `Navigation` | Navigation and object detection |
| Active Tracking | `UnrealCvTracking_1vn`<br/>`UnrealCvTracking_1v1`<br/>`UnrealCvMC` | `Tracking` | Following moving targets |
| Robot Arm Control | `UnrealCvRobotArm_reach` | `Navigation` | Manipulation and pose control |

### Class Inheritance Structure

```mermaid
graph TB
    UnrealCvBase["UnrealCv<br/>(unrealcv_basic.py)"]
    
    NavigationClass["Navigation<br/>(navigation/interaction.py)"]
    TrackingClass["Tracking<br/>(tracking/interaction.py)"]
    
    SearchEnv["UnrealCvSearch_base"]
    ArmEnv["UnrealCvRobotArm_reach"]
    
    Track1v1["UnrealCvTracking_1v1"]
    Track1vn["UnrealCvTracking_1vn"]
    TrackMC["UnrealCvMC"]
    TrackGeneral["UnrealCvTracking_general"]
    
    UnrealCvBase --> NavigationClass
    NavigationClass --> TrackingClass
    NavigationClass --> SearchEnv
    NavigationClass --> ArmEnv
    TrackingClass --> Track1v1
    TrackingClass --> Track1vn
    TrackingClass --> TrackMC
    TrackingClass --> TrackGeneral
```

Sources: [gym_unrealcv/envs/__init__.py:1-9](), [gym_unrealcv/envs/utils/unrealcv_basic.py:12](), [gym_unrealcv/envs/navigation/interaction.py:9](), [gym_unrealcv/envs/tracking/interaction.py:7]()

## Binary Management and Deployment

The system manages Unreal Engine binary execution through the `env_unreal.RunUnreal` class, supporting both direct execution and Docker containerization:

```mermaid
graph LR
    subgraph "Binary Management"
        LoadEnv["load_env.py<br/>Download & Setup"]
        RunUnreal["env_unreal.RunUnreal<br/>Binary Execution"]
        DockerSupport["Docker Integration<br/>nvidia-docker"]
    end
    
    subgraph "Environment Binaries"
        RealisticRoom["RealisticRoom<br/>(Object Search)"]
        UrbanCity["UrbanCity<br/>(Multi-Agent Tracking)"]
        SplineChar["SplineCharacter<br/>(Path Following)"]
        ArmBinary["Arm<br/>(Robot Control)"]
    end
    
    LoadEnv --> RealisticRoom
    LoadEnv --> UrbanCity
    LoadEnv --> SplineChar
    LoadEnv --> ArmBinary
    
    RunUnreal --> RealisticRoom
    RunUnreal --> UrbanCity
    RunUnreal --> SplineChar
    RunUnreal --> ArmBinary
    
    DockerSupport --> RunUnreal
```

The framework provides 28 Linux environment binaries and 5 Windows environment binaries, each optimized for specific research tasks and supporting different combinations of agents, targets, and environmental conditions.

Sources: [load_env.py](), [gym_unrealcv/envs/utils/env_unreal.py](), [README.md:93-103](), [doc/EnvLists.md:10-161]()

---

