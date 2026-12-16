# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/EnvLists.md](doc/EnvLists.md)
- [doc/config_env.md](doc/config_env.md)
- [doc/run_docker.md](doc/run_docker.md)
- [example/random/random_agent.py](example/random/random_agent.py)
- [example/random/random_agent_multi.py](example/random/random_agent_multi.py)
- [load_env.py](load_env.py)
- [setup.py](setup.py)

</details>



This document guides you through installing gym-unrealcv, downloading environment binaries, and running your first reinforcement learning environment. It covers the essential setup steps needed to begin using gym-unrealcv for visual reinforcement learning tasks.

For detailed information about the underlying system architecture, see [Core Architecture](#3). For comprehensive environment configuration options, see [Configuration and Customization](#6).

## Prerequisites and Dependencies

Gym-unrealcv requires Python with several key dependencies for visual processing, reinforcement learning, and Unreal Engine communication.

### Core Dependencies

The following packages are automatically installed when you install gym-unrealcv:

| Package | Purpose | Version Requirement |
|---------|---------|-------------------|
| `gym` | OpenAI Gym interface | 0.10.9 |
| `unrealcv` | Communication with Unreal Engine | Latest |
| `numpy` | Numerical computations | Latest |
| `matplotlib` | Visualization and plotting | Latest |
| `opencv-python` | Image processing | Latest |
| `wget` | Binary download utility | Latest |

### Optional Dependencies

| Package | Purpose | Installation |
|---------|---------|-------------|
| `docker` | Containerized environments | `pip install docker>=2.2` |
| `nvidia-docker` | GPU acceleration in containers | System-specific installation |
| `modelscope` | Alternative binary download | `pip install modelscope` |

Sources: [setup.py:5](), [README.md:62-92]()

## Installation Process

### Step 1: Clone and Install

```bash
git clone https://github.com/zfw1226/gym-unrealcv.git
cd gym-unrealcv
pip install -e .
```

The `-e` flag installs in development mode, allowing you to modify the source code.

### Step 2: Install OpenCV

Since OpenCV requires special installation, install it separately:

```bash
# Using conda (recommended)
conda update conda
conda install --channel menpo opencv

# Or using pip
pip install opencv-python
```

Sources: [README.md:73-91]()

## Environment Binary Provisioning

### Binary Download System

Before running any environment, you must download the corresponding Unreal Engine binary. The `load_env.py` script manages this process automatically.

**Binary Download Flow**

```mermaid
graph TB
    USER["User runs load_env.py"] --> PARSE["Parse command arguments"]
    PARSE --> PLATFORM["Detect platform (Linux/Windows)"]
    PLATFORM --> SELECT["Select binary from dictionary"]
    SELECT --> CLOUD{"Choose download source"}
    
    CLOUD -->|modelscope| MS["Download via modelscope"]
    CLOUD -->|aliyun| ALI["Download via wget from aliyun"]
    
    MS --> EXTRACT["Extract ZIP file"]
    ALI --> EXTRACT
    EXTRACT --> MOVE["Move to gym_unrealcv/envs/UnrealEnv"]
    MOVE --> CLEANUP["Remove ZIP file"]
    
    subgraph "Binary Dictionaries"
        LINUX["binary_linux dict<br/>28 environments"]
        WIN["binary_win dict<br/>5 environments"]
    end
    
    PLATFORM --> LINUX
    PLATFORM --> WIN
```

### Available Environment Binaries

The system maintains separate binary collections for different platforms:

**Linux Binaries (28 environments)**
- **Search Tasks**: `RealisticRoom`, `Arch1`
- **Tracking Tasks**: `UrbanCity`, `SnowForest`, `Garage`, `Garden`
- **Training Environments**: `RandomRoom`, `DuelingRoom`, `FlexibleRoom`
- **Multi-Camera**: `UrbanTree`, `MCRoom`
- **Spline Tracking**: `SplineCharacterA`, `SplineCharacterF`
- **Robot Arm**: `Arm`
- **Utilities**: `Textures`

**Windows Binaries (5 environments)**
- `FlexibleRoom`, `UrbanCity`, `Garage`, `Garden`, `Textures`

### Downloading Your First Binary

```bash
# Download RealisticRoom for object searching
python load_env.py -e RealisticRoom

# Download with alternative cloud provider
python load_env.py -e RealisticRoom -cloud aliyun

# Download textures for environment augmentation
python load_env.py -e Textures
```

The script automatically:
1. Detects your platform (Linux/Windows)
2. Downloads the appropriate binary
3. Extracts it to `gym_unrealcv/envs/UnrealEnv/`
4. Cleans up temporary files

Sources: [load_env.py:7-41](), [load_env.py:42-81](), [README.md:93-103]()

## Running Your First Environment

### Basic Random Agent Example

The simplest way to verify your installation is running a random agent in a search environment:

```bash
cd example/random
python random_agent.py -e UnrealSearch-RealisticRoomDoor-DiscreteColor-v0
```

This command launches a `RandomAgent` that:
- Moves randomly through a realistic room environment
- Searches for a door target
- Uses discrete actions (forward, turn left/right, etc.)
- Receives color image observations

### Understanding the Random Agent

**Random Agent Execution Flow**

```mermaid
graph TB
    START["python random_agent.py"] --> PARSE["Parse arguments<br/>env_id, render flags"]
    PARSE --> MAKE["gym.make(env_id)"]
    MAKE --> AGENT["RandomAgent(env.action_space)"]
    
    AGENT --> EPISODE["Start episode loop"]
    EPISODE --> RESET["env.reset()"]
    RESET --> STEP["env.step(action)"]
    STEP --> RENDER{"Render enabled?"}
    
    RENDER -->|Yes| SHOW["cv2.imshow('show', img)"]
    RENDER -->|No| CHECK["Check if done"]
    SHOW --> CHECK
    
    CHECK -->|Not done| ACTION["agent.act(obs, reward, done)"]
    ACTION --> STEP
    CHECK -->|Done| STATS["Print FPS statistics"]
    STATS --> EPISODE
    
    subgraph "RandomAgent Class"
        ACT["act(observation, reward, done)<br/>return action_space.sample()"]
    end
    
    ACTION --> ACT
```

### Environment Naming Convention

Environment names follow a structured pattern:
- `UnrealSearch-RealisticRoomDoor-DiscreteColor-v0`
  - `UnrealSearch`: Task type (Search/Track/Arm)
  - `RealisticRoomDoor`: Scene and target object
  - `Discrete`: Action space type
  - `Color`: Observation type
  - `v0`: Version

Sources: [example/random/random_agent.py:17-55](), [README.md:106-117]()

## Multi-Agent Environment Example

For more advanced scenarios, try a multi-agent tracking environment:

```bash
cd example/random
python random_agent_multi.py -e UnrealTrackingMPRoom-DiscreteColor-v2 -r
```

This demonstrates:
- Multiple agents coordinating in the same environment
- Wrapper system usage (`TimeDilationWrapper`, `EarlyDoneWrapper`, etc.)
- Real-time rendering with OpenCV

### Multi-Agent Wrapper System

**Wrapper Application Chain**

```mermaid
graph TB
    BASE["Base Gym Environment"] --> TIME["TimeDilationWrapper<br/>Control simulation speed"]
    TIME --> EARLY["EarlyDoneWrapper<br/>Early episode termination"]
    EARLY --> MONITOR["DisplayWrapper<br/>Automatic monitoring"]
    MONITOR --> AUG["RandomPopulationWrapper<br/>Dynamic population"]
    AUG --> AGENTS["Multi-agent coordination"]
    
    subgraph "Wrapper Configuration"
        TDIL["time_dilation=10<br/>Keep stable FPS"]
        EDONE["early_done=100<br/>Max lost steps"]
        MON["monitor=True<br/>Auto display"]
    end
    
    TIME --> TDIL
    EARLY --> EDONE
    MONITOR --> MON
```

Sources: [example/random/random_agent_multi.py:8](), [example/random/random_agent_multi.py:32-38]()

## Verification and Troubleshooting

### Successful Installation Indicators

1. **No import errors** when running `import gym_unrealcv`
2. **Environment launches** without connection errors
3. **Agent moves** and receives observations
4. **FPS reported** at episode completion

### Common Issues and Solutions

| Issue | Symptom | Solution |
|-------|---------|----------|
| Missing binary | "Binary not found" error | Run `python load_env.py -e {ENV_NAME}` |
| UnrealCV connection | Connection timeout | Check firewall settings, try different port |
| OpenCV missing | Import error for cv2 | Install opencv-python separately |
| Docker permission | Permission denied | Add user to docker group, restart |

### Next Steps

Once your installation is verified:

1. **Explore Environment Types**: See [Environment Types](#4) for available tasks
2. **Try Training Examples**: See [Training Examples](#5) for DQN/DDPG implementations  
3. **Customize Environments**: See [Configuration and Customization](#6) for JSON settings
4. **Advanced Features**: See [Advanced Features](#7) for multi-agent systems and interactive control

Sources: [README.md:118-134](), [doc/EnvLists.md:1-23]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_unrealcv/__init__.py](gym_unrealcv/__init__.py)
- [gym_unrealcv/envs/__init__.py](gym_unrealcv/envs/__init__.py)
- [gym_unrealcv/envs/navigation/interaction.py](gym_unrealcv/envs/navigation/interaction.py)
- [gym_unrealcv/envs/tracking/__init__.py](gym_unrealcv/envs/tracking/__init__.py)
- [gym_unrealcv/envs/tracking/interaction.py](gym_unrealcv/envs/tracking/interaction.py)
- [gym_unrealcv/envs/tracking/reward.py](gym_unrealcv/envs/tracking/reward.py)
- [gym_unrealcv/envs/unrealcv_tracking_1vn.py](gym_unrealcv/envs/unrealcv_tracking_1vn.py)
- [gym_unrealcv/envs/utils/unrealcv_basic.py](gym_unrealcv/envs/utils/unrealcv_basic.py)

</details>



This document explains the fundamental system architecture of gym-unrealcv, including how environments are registered with OpenAI Gym, how communication with Unreal Engine is abstracted, and how the various system components interact. 

For information about specific environment types and their implementations, see [Environment Types](#4). For details about training examples and usage patterns, see [Training Examples](#5). For configuration and customization options, see [Configuration and Customization](#6).

## System Overview

The gym-unrealcv system follows a layered architecture that bridges OpenAI Gym's reinforcement learning interface with Unreal Engine's 3D simulation capabilities. The architecture consists of four main layers:

```mermaid
graph TB
    subgraph "OpenAI Gym Interface Layer"
        GYM_ENV["OpenAI Gym Environment"]
        STEP["step()"]
        RESET["reset()"]
        RENDER["render()"]
    end
    
    subgraph "Environment Implementation Layer"
        SEARCH_ENV["UnrealCvSearch_base"]
        TRACK_ENV["UnrealCvTracking_1vn"]
        ARM_ENV["UnrealCvRobotArm_reach"]
        MC_ENV["UnrealCvMC"]
    end
    
    subgraph "Communication Abstraction Layer"
        NAV_CLASS["Navigation"]
        TRACK_CLASS["Tracking"]
        UNREALCV_BASE["UnrealCv"]
    end
    
    subgraph "UnrealCV Protocol Layer"
        CLIENT["unrealcv.Client"]
        COMMANDS["UnrealCV Commands"]
        SOCKET["TCP/Unix Socket"]
    end
    
    subgraph "Unreal Engine Process"
        UE_APP["Unreal Engine Application"]
        UNREALCV_PLUGIN["UnrealCV Plugin"]
        SCENE["3D Scene"]
    end
    
    GYM_ENV --> STEP
    GYM_ENV --> RESET
    GYM_ENV --> RENDER
    
    STEP --> SEARCH_ENV
    STEP --> TRACK_ENV
    STEP --> ARM_ENV
    STEP --> MC_ENV
    
    SEARCH_ENV --> NAV_CLASS
    TRACK_ENV --> TRACK_CLASS
    ARM_ENV --> NAV_CLASS
    MC_ENV --> TRACK_CLASS
    
    NAV_CLASS --> UNREALCV_BASE
    TRACK_CLASS --> NAV_CLASS
    
    UNREALCV_BASE --> CLIENT
    CLIENT --> COMMANDS
    COMMANDS --> SOCKET
    
    SOCKET --> UNREALCV_PLUGIN
    UNREALCV_PLUGIN --> UE_APP
    UE_APP --> SCENE
```

**Core Architecture Layers**

Sources: [gym_unrealcv/__init__.py:1-201](), [gym_unrealcv/envs/utils/unrealcv_basic.py:12-514](), [gym_unrealcv/envs/navigation/interaction.py:9-109](), [gym_unrealcv/envs/tracking/interaction.py:7-332]()

## Environment Registration System

The environment registration system in `gym_unrealcv/__init__.py` automatically generates and registers hundreds of environment variants with OpenAI Gym. This system creates a combinatorial matrix of environment configurations across multiple dimensions.

### Registration Pattern

```mermaid
graph TB
    subgraph "Configuration Dimensions"
        ENV_TYPES["Environment Types<br/>RealisticRoom, Arch1, City1, etc."]
        ACTION_TYPES["Action Types<br/>Discrete, Continuous"]
        OBS_TYPES["Observation Types<br/>Color, Depth, Rgbd, Gray, Mask"]
        RESET_TYPES["Reset Types<br/>random, waypoint, testpoint"]
        TARGETS["Targets/Categories<br/>Door, Couch, Plant, etc."]
    end
    
    subgraph "Registration Process"
        LOAD_SETTINGS["load_env_setting()"]
        GENERATE_COMBOS["Generate Combinations"]
        REGISTER_CALL["gym.register()"]
    end
    
    subgraph "Registered Environment IDs"
        SEARCH_IDS["UnrealSearch-{env}{category}-{action}{obs}-v{reset}"]
        TRACK_IDS["UnrealTrack-{env}{target}{path}-{action}{obs}-v{reset}"]
        ARM_IDS["UnrealArm-{action}{obs}-v{version}"]
    end
    
    ENV_TYPES --> GENERATE_COMBOS
    ACTION_TYPES --> GENERATE_COMBOS
    OBS_TYPES --> GENERATE_COMBOS
    RESET_TYPES --> GENERATE_COMBOS
    TARGETS --> GENERATE_COMBOS
    
    LOAD_SETTINGS --> GENERATE_COMBOS
    GENERATE_COMBOS --> REGISTER_CALL
    REGISTER_CALL --> SEARCH_IDS
    REGISTER_CALL --> TRACK_IDS
    REGISTER_CALL --> ARM_IDS
```

**Environment Registration Pattern**

The registration follows this pattern for each environment category:

| Environment Category | ID Pattern | Entry Point | Key Parameters |
|---------------------|------------|-------------|----------------|
| Search | `UnrealSearch-{env}{category}-{action}{obs}-v{reset}` | `UnrealCvSearch_base` | `setting_file`, `category`, `reset_type`, `action_type`, `observation_type` |
| Tracking (Spline) | `UnrealTrack-{env}{target}{path}-{action}{obs}-v{reset}` | `UnrealCvTracking_spline` | `setting_file`, `reset_type`, `action_type`, `observation_type` |
| Tracking (1v1) | `UnrealTrack-{env}{target}-{action}{obs}-v{reset}` | `UnrealCvTracking_1v1` | `setting_file`, `reset_type`, `action_type`, `observation_type`, `target` |
| Robot Arm | `UnrealArm-{action}{obs}-v{version}` | `UnrealCvRobotArm_reach` | `setting_file`, `action_type`, `observation_type`, `version` |

Sources: [gym_unrealcv/__init__.py:9-28](), [gym_unrealcv/__init__.py:33-46](), [gym_unrealcv/__init__.py:51-71](), [gym_unrealcv/__init__.py:94-114]()

## Communication Layer Hierarchy

The communication system uses a three-tier inheritance hierarchy that progressively adds functionality for different types of interactions with Unreal Engine.

```mermaid
graph TB
    subgraph "UnrealCv Base Class"
        UNREALCV_INIT["__init__(port, ip, env, cam_id, resolution)"]
        CLIENT_MGMT["client: unrealcv.Client"]
        BASIC_CMDS["Basic Commands<br/>read_image(), get_pose(), set_pose()"]
        DECODE_FUNCS["Image Decoders<br/>decode_png(), decode_bmp(), decode_depth()"]
    end
    
    subgraph "Navigation Class (extends UnrealCv)"
        NAV_INIT["__init__(env, cam_id, port, ip, targets, resolution)"]
        OBS_METHODS["Observation Methods<br/>get_observation(), define_observation()"]
        TEXTURE_FUNCS["Texture & Lighting<br/>set_texture(), set_light(), set_skylight()"]
        TARGET_MGMT["Target Management<br/>targets, color_dict"]
    end
    
    subgraph "Tracking Class (extends Navigation)"
        TRACK_INIT["__init__(env, cam_id, port, ip, resolution)"]
        CHAR_CONTROL["Character Control<br/>set_speed(), set_acceleration(), start_walking()"]
        MOVE_FUNCS["Movement Functions<br/>set_move(), set_move_batch()"]
        SCENE_MGMT["Scene Management<br/>random_texture(), random_obstacles()"]
    end
    
    UNREALCV_INIT --> NAV_INIT
    CLIENT_MGMT --> NAV_INIT
    BASIC_CMDS --> NAV_INIT
    DECODE_FUNCS --> NAV_INIT
    
    NAV_INIT --> TRACK_INIT
    OBS_METHODS --> TRACK_INIT
    TEXTURE_FUNCS --> TRACK_INIT
    TARGET_MGMT --> TRACK_INIT
    
    TRACK_INIT --> CHAR_CONTROL
    TRACK_INIT --> MOVE_FUNCS
    TRACK_INIT --> SCENE_MGMT
```

**Communication Layer Class Hierarchy**

### Core Communication Features by Layer

**UnrealCv Base Layer** - Essential communication primitives
- Socket connection management (TCP/Unix)
- Image capture (`read_image()`, `read_depth()`, `get_img_batch()`)
- Camera control (`set_pose()`, `get_pose()`, `set_fov()`)
- Object manipulation (`set_obj_location()`, `get_obj_bounds()`)
- Image decoding for different formats (PNG, BMP, NPY)

**Navigation Layer** - Adds navigation and observation abstractions  
- OpenAI Gym observation space definitions
- Multi-modal observation support (Color, Depth, RGBD, Mask)
- Environment texture and lighting control
- Target object management and color coding

**Tracking Layer** - Adds character animation and scene dynamics
- Character movement and behavior control
- Multi-agent coordination (`set_move_batch()`)
- Dynamic scene randomization (textures, obstacles, lighting)
- Physics simulation control

Sources: [gym_unrealcv/envs/utils/unrealcv_basic.py:12-47](), [gym_unrealcv/envs/navigation/interaction.py:9-24](), [gym_unrealcv/envs/tracking/interaction.py:7-11]()

## Environment Lifecycle Management

Each environment follows a standardized lifecycle that manages both the Unreal Engine process and the communication session.

```mermaid
graph TB
    subgraph "Environment Initialization"
        LOAD_CONFIG["Load JSON Configuration<br/>misc.load_env_setting()"]
        START_UNREAL["Start Unreal Engine<br/>env_unreal.RunUnreal()"]
        CONNECT_CLIENT["Connect UnrealCV Client<br/>unrealcv.Client()"]
        INIT_SCENE["Initialize Scene<br/>set resolution, disable messages"]
    end
    
    subgraph "Episode Lifecycle"
        RESET_CALL["reset()"]
        RESET_SCENE["Reset Scene State<br/>positions, textures, lighting"]
        GET_INITIAL_OBS["Get Initial Observation<br/>get_pose_img_batch()"]
        
        STEP_CALL["step(actions)"]
        EXECUTE_ACTIONS["Execute Actions<br/>set_move_batch()"]
        GET_OBS["Get New Observations<br/>images, poses, masks"]
        COMPUTE_REWARD["Compute Rewards<br/>distance, collision metrics"]
        CHECK_DONE["Check Done Conditions<br/>max_steps, early_stop"]
    end
    
    subgraph "Cleanup"
        CLOSE_CLIENT["unrealcv.client.disconnect()"]
        STOP_UNREAL["unreal.close()"]
    end
    
    LOAD_CONFIG --> START_UNREAL
    START_UNREAL --> CONNECT_CLIENT
    CONNECT_CLIENT --> INIT_SCENE
    
    INIT_SCENE --> RESET_CALL
    RESET_CALL --> RESET_SCENE
    RESET_SCENE --> GET_INITIAL_OBS
    
    GET_INITIAL_OBS --> STEP_CALL
    STEP_CALL --> EXECUTE_ACTIONS
    EXECUTE_ACTIONS --> GET_OBS
    GET_OBS --> COMPUTE_REWARD
    COMPUTE_REWARD --> CHECK_DONE
    CHECK_DONE --> STEP_CALL
    CHECK_DONE --> RESET_CALL
    
    CHECK_DONE --> CLOSE_CLIENT
    CLOSE_CLIENT --> STOP_UNREAL
```

**Environment Lifecycle Flow**

### Key Lifecycle Components

**Initialization Phase**
- JSON configuration loading via `misc.load_env_setting()`
- Unreal Engine binary execution via `env_unreal.RunUnreal`
- Socket connection establishment (TCP or Unix domain socket)
- Scene initialization (resolution, quality settings, camera setup)

**Episode Management**
- Scene randomization during `reset()` (positions, appearances, lighting)
- Action execution through batch commands to minimize latency
- Multi-modal observation collection (images, poses, masks, depth)
- Reward computation based on environment-specific metrics

**Resource Management**
- Graceful client disconnection
- Unreal Engine process termination
- Temporary file cleanup

Sources: [gym_unrealcv/envs/unrealcv_tracking_1vn.py:82-92](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:281-447](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:449-451]()

## Communication Protocol Architecture

The system uses the UnrealCV protocol to communicate between Python and Unreal Engine processes through a standardized command interface.

```mermaid
graph LR
    subgraph "Python Process"
        ENV_STEP["env.step(action)"]
        UNREALCV_METHOD["unrealcv.set_move_batch()"]
        CLIENT_REQUEST["client.request(cmd_list)"]
    end
    
    subgraph "Communication Protocol"
        TCP_SOCKET["TCP Socket<br/>Port 9000-9999"]
        UNIX_SOCKET["Unix Socket<br/>/tmp/unrealcv_port.socket"]
        CMD_FORMAT["Command Format<br/>'vget /camera/0/lit png'<br/>'vset /camera/0/pose x y z p y r'"]
    end
    
    subgraph "Unreal Engine Process"
        UNREALCV_SERVER["UnrealCV Plugin Server"]
        BLUEPRINT_FUNCS["Blueprint Functions<br/>vbp {object} {function} {params}"]
        SCENE_RESPONSE["Scene Response<br/>Images, Poses, Status"]
    end
    
    ENV_STEP --> UNREALCV_METHOD
    UNREALCV_METHOD --> CLIENT_REQUEST
    
    CLIENT_REQUEST --> TCP_SOCKET
    CLIENT_REQUEST --> UNIX_SOCKET
    TCP_SOCKET --> CMD_FORMAT
    UNIX_SOCKET --> CMD_FORMAT
    
    CMD_FORMAT --> UNREALCV_SERVER
    UNREALCV_SERVER --> BLUEPRINT_FUNCS
    BLUEPRINT_FUNCS --> SCENE_RESPONSE
    
    SCENE_RESPONSE --> CMD_FORMAT
    CMD_FORMAT --> CLIENT_REQUEST
    CLIENT_REQUEST --> UNREALCV_METHOD
    UNREALCV_METHOD --> ENV_STEP
```

**UnrealCV Protocol Communication Flow**

### Command Categories

| Command Type | Pattern | Purpose | Example |
|-------------|---------|---------|---------|
| Camera Control | `vget/vset /camera/{id}/{property}` | Get/set camera properties | `vset /camera/0/pose 100 200 300 0 90 0` |
| Image Capture | `vget /camera/{id}/{viewmode} {format}` | Capture images | `vget /camera/0/lit png` |
| Object Control | `vget/vset /object/{name}/{property}` | Get/set object properties | `vset /object/target/location 0 0 100` |
| Blueprint Functions | `vbp {object} {function} {params}` | Call custom blueprint functions | `vbp Character1 set_move 45 100` |
| System Commands | `vrun {command}` | Engine console commands | `vrun setres 320x240w` |

### Connection Management

The system handles connection setup automatically, with special handling for Linux systems:

- **Windows/Docker**: Uses TCP socket connection on specified port
- **Linux**: Attempts Unix domain socket for better performance, falls back to TCP
- **Connection resilience**: Automatic reconnection and retry logic for critical commands

Sources: [gym_unrealcv/envs/utils/unrealcv_basic.py:13-33](), [gym_unrealcv/envs/utils/unrealcv_basic.py:79-99](), [gym_unrealcv/envs/tracking/interaction.py:149-186]()

---

# Page: Environment Registration System

# Environment Registration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_unrealcv/__init__.py](gym_unrealcv/__init__.py)
- [gym_unrealcv/envs/__init__.py](gym_unrealcv/envs/__init__.py)

</details>



## Purpose and Scope

The Environment Registration System is responsible for automatically registering all available gym-unrealcv environments with OpenAI Gym. This system generates hundreds of environment variants by systematically combining different parameter configurations including environment types, action spaces, observation types, and reset mechanisms. The registration process occurs during package import and makes all environments available for instantiation via `gym.make()`.

For information about the actual environment implementations, see [Environment Types](#4). For details about configuration files used during registration, see [Configuration and Customization](#6).

## Registration Process Overview

The registration system operates through a centralized registration process in `gym_unrealcv/__init__.py` that iterates through predefined parameter combinations to create environment variants. The system uses OpenAI Gym's `register()` function to make environments discoverable and instantiable.

### Registration Flow

```mermaid
flowchart TD
    IMPORT["Package Import<br/>import gym_unrealcv"] --> LOAD_SETTINGS["load_env_setting()<br/>Load JSON configurations"]
    LOAD_SETTINGS --> PARAM_LOOPS["Parameter Combination Loops<br/>Environment × Action × Observation × Reset"]
    PARAM_LOOPS --> GENERATE_ID["Generate Environment ID<br/>Following naming conventions"]
    GENERATE_ID --> REGISTER_CALL["gym.register()<br/>Register with OpenAI Gym"]
    REGISTER_CALL --> ENTRY_POINT["Set entry_point<br/>Map to environment class"]
    ENTRY_POINT --> KWARGS["Configure kwargs<br/>Pass parameters to constructor"]
    KWARGS --> MAX_STEPS["Set max_episode_steps<br/>Define episode limits"]
    MAX_STEPS --> NEXT_VARIANT["Next Parameter Combination"]
    NEXT_VARIANT --> PARAM_LOOPS
    MAX_STEPS --> COMPLETE["Registration Complete<br/>Environments available via gym.make()"]
```

Sources: [gym_unrealcv/__init__.py:1-201]()

## Environment Categories and Entry Points

The registration system organizes environments into distinct categories, each mapped to specific entry point classes. The system maintains a clear separation between environment types while providing consistent parameter interfaces.

### Entry Point Mapping

```mermaid
flowchart LR
    subgraph "Environment Categories"
        SEARCH["Search/Navigation<br/>Object finding tasks"]
        ARM["Robot Arm<br/>Manipulation tasks"] 
        TRACK_SPLINE["Spline Tracking<br/>Predefined path following"]
        TRACK_RANDOM["Random Tracking<br/>Random target movement"]
        TRACK_1V1["1v1 Tracking<br/>Single tracker vs target"]
        TRACK_MC["Multi-Camera<br/>Coordinated tracking"]
        TRACK_1VN["1vN Tracking<br/>Multiple target tracking"]
        TRACK_GENERAL["General Tracking<br/>Configurable scenarios"]
    end
    
    subgraph "Entry Point Classes"
        SEARCH_CLASS["UnrealCvSearch_base"]
        ARM_CLASS["UnrealCvRobotArm_reach"]
        SPLINE_CLASS["UnrealCvTracking_spline"]
        RANDOM_CLASS["UnrealCvTracking_random"]
        V1_CLASS["UnrealCvTracking_1v1"]
        MC_CLASS["UnrealCvMC<br/>UnrealCvMultiCam"]
        VN_CLASS["UnrealCvTracking_1vn"]
        GENERAL_CLASS["UnrealCvTracking_general"]
    end
    
    SEARCH --> SEARCH_CLASS
    ARM --> ARM_CLASS
    TRACK_SPLINE --> SPLINE_CLASS
    TRACK_RANDOM --> RANDOM_CLASS
    TRACK_1V1 --> V1_CLASS
    TRACK_MC --> MC_CLASS
    TRACK_1VN --> VN_CLASS
    TRACK_GENERAL --> GENERAL_CLASS
```

Sources: [gym_unrealcv/__init__.py:16-201](), [gym_unrealcv/envs/__init__.py:1-9]()

## Environment Naming Conventions

The registration system follows systematic naming conventions that encode environment parameters directly in the environment ID. This allows users to identify environment characteristics from the name alone.

### Naming Pattern Structure

| Environment Type | Naming Pattern | Example |
|------------------|----------------|---------|
| Search | `UnrealSearch-{env}{category}-{action}{obs}-v{reset}` | `UnrealSearch-RealisticRoomPlant-DiscreteColor-v0` |
| Robot Arm | `UnrealArm-{action}{obs}-v{version}` | `UnrealArm-ContinuousRgbd-v1` |
| Spline Tracking | `UnrealTrack-{env}{target}{path}-{action}{obs}-v{reset}` | `UnrealTrack-City1MalcomPath1-DiscreteColor-v0` |
| Random Tracking | `UnrealTrack-{env}-{action}{obs}-v{reset}` | `UnrealTrack-RandomRoom-ContinuousDepth-v2` |
| 1v1 Tracking | `UnrealTrack-{env}{target}-{action}{obs}-v{reset}` | `UnrealTrack-DuelingRoomRam-DiscreteRgbd-v0` |
| Multi-Camera | `Unreal{env}-{action}{obs}{nav}-v{reset}` | `UnrealMCRoom-DiscreteColorRandom-v3` |
| 1vN Tracking | `UnrealTrackMulti-{env}{target}-{action}{obs}-v{reset}` | `UnrealTrackMulti-FlexibleRoomNav-ContinuousGray-v1` |
| General Tracking | `UnrealTrackGeneral-{env}-{action}{obs}-v{reset}` | `UnrealTrackGeneral-UrbanCity-DiscreteColor-v0` |

Sources: [gym_unrealcv/__init__.py:17-201]()

## Parameter Combination System

The registration system generates environment variants through systematic parameter combinations. Each environment category supports different parameter sets, allowing for comprehensive coverage of configuration options.

### Parameter Categories

```mermaid
flowchart TD
    subgraph "Action Types"
        DISCRETE["Discrete<br/>Discrete action spaces"]
        CONTINUOUS["Continuous<br/>Continuous action spaces"]
    end
    
    subgraph "Observation Types"
        COLOR["Color<br/>RGB images"]
        DEPTH["Depth<br/>Depth maps"]
        RGBD["Rgbd<br/>RGB + depth"]
        GRAY["Gray<br/>Grayscale images"]
        POSE["Pose<br/>Position/orientation"]
        MASK["Mask<br/>Segmentation masks"]
        CG["CG<br/>Combined grayscale"]
    end
    
    subgraph "Reset Types"
        RANDOM_RESET["Random<br/>Random spawn positions"]
        WAYPOINT["Waypoint<br/>Predefined waypoints"]
        TESTPOINT["Testpoint<br/>Test-specific points"]
        STATIC["Static<br/>Fixed positions"]
        NUMBERED["Numbered<br/>0-6 variants"]
    end
    
    subgraph "Environment-Specific"
        TARGETS["Target Objects<br/>Plant, Door, Couch"]
        CHARACTERS["Characters<br/>Malcom, Stefani, Ram"]
        PATHS["Movement Paths<br/>Path1, Path2"]
        NAV_MODES["Navigation Modes<br/>Random, Goal, Internal"]
    end
```

Sources: [gym_unrealcv/__init__.py:12-200]()

## Registration Configuration Details

Each environment registration includes specific configuration parameters that control environment behavior, episode limits, and initialization options.

### Registration Parameters

| Parameter | Purpose | Example Values |
|-----------|---------|----------------|
| `id` | Unique environment identifier | `UnrealSearch-RealisticRoomPlant-DiscreteColor-v0` |
| `entry_point` | Python class to instantiate | `gym_unrealcv.envs:UnrealCvSearch_base` |
| `kwargs.setting_file` | JSON configuration file path | `searching/RealisticRoom.json` |
| `kwargs.action_type` | Action space type | `Discrete`, `Continuous` |
| `kwargs.observation_type` | Observation format | `Color`, `Depth`, `Rgbd` |
| `kwargs.reset_type` | Reset behavior | `random`, `waypoint`, `testpoint` |
| `kwargs.reward_type` | Reward calculation method | `bbox_distance`, `distance` |
| `kwargs.docker` | Docker execution flag | `True`, `False` |
| `max_episode_steps` | Episode length limit | `200`, `500`, `3000` |

### Docker Integration

The registration system includes a global `use_docker` flag that controls whether environments should use Docker containers for Unreal Engine execution. This flag is passed to all registered environments through the `docker` parameter.

```python
use_docker = False  # Configuration at module level
```

Sources: [gym_unrealcv/__init__.py:5](), [gym_unrealcv/__init__.py:25](), [gym_unrealcv/__init__.py:42]()

## Environment Class Loading

The registration system relies on environment classes imported through the `gym_unrealcv.envs` module. The `__init__.py` file in the envs package ensures all environment classes are available for registration.

### Available Environment Classes

- `UnrealCvSearch_base` - Base search environment
- `UnrealCvRobotArm_reach` - Robot arm manipulation
- `UnrealCvTracking_spline` - Spline-based tracking
- `UnrealCvTracking_random` - Random target tracking  
- `UnrealCvTracking_1v1` - Single tracker vs single target
- `UnrealCvMC` - Multi-camera coordination
- `UnrealCvMultiCam` - Multi-camera detection
- `UnrealCvTracking_1vn` - Single tracker vs multiple targets
- `UnrealCvTracking_general` - General purpose tracking

Sources: [gym_unrealcv/envs/__init__.py:1-9]()

---

# Page: UnrealCV Communication Layer

# UnrealCV Communication Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_unrealcv/envs/navigation/interaction.py](gym_unrealcv/envs/navigation/interaction.py)
- [gym_unrealcv/envs/tracking/__init__.py](gym_unrealcv/envs/tracking/__init__.py)
- [gym_unrealcv/envs/tracking/interaction.py](gym_unrealcv/envs/tracking/interaction.py)
- [gym_unrealcv/envs/tracking/reward.py](gym_unrealcv/envs/tracking/reward.py)
- [gym_unrealcv/envs/unrealcv_tracking_1vn.py](gym_unrealcv/envs/unrealcv_tracking_1vn.py)
- [gym_unrealcv/envs/utils/unrealcv_basic.py](gym_unrealcv/envs/utils/unrealcv_basic.py)

</details>



This document covers the communication layer that enables Python-based reinforcement learning environments to interact with Unreal Engine through the UnrealCV plugin. The communication layer provides a hierarchical set of classes that abstract low-level socket communication, command protocols, and data exchange operations.

For information about how environments are registered and configured, see [Environment Registration System](#3.1). For details about environment wrappers that modify behavior, see [Environment Wrappers](#3.3).

## Architecture Overview

The communication layer is structured as an inheritance hierarchy where each level adds specialized functionality for different types of reinforcement learning tasks.

### Class Inheritance Hierarchy

```mermaid
classDiagram
    class UnrealCv {
        +client: unrealcv.Client
        +cam: dict
        +resolution: tuple
        +__init__(port, ip, env, cam_id, resolution)
        +read_image(cam_id, viewmode, mode)
        +read_depth(cam_id, inverse)
        +get_pose(cam_id, mode)
        +set_pose(cam_id, pose)
        +get_objects()
        +set_obj_location(obj, loc)
        +set_obj_rotation(obj, rot)
        +moveto(cam_id, loc)
        +move_2d(cam_id, angle, length)
    }
    
    class Navigation {
        +targets: list
        +color_dict: dict
        +img_color: ndarray
        +img_depth: ndarray
        +get_observation(cam_id, observation_type, mode)
        +define_observation(cam_id, observation_type, mode)
        +set_texture(target, color, param, picpath, tiling, e_num)
        +set_light(target, direction, intensity, color)
        +open_door()
    }
    
    class Tracking {
        +obstacles: list
        +random_texture(backgrounds, img_dirs, num)
        +set_speed(target, speed)
        +set_acceleration(target, acc)
        +start_walking(target)
        +set_move(target, angle, velocity)
        +set_move_batch(objs_list, action_list)
        +get_hit(target)
        +random_obstacles(objects, img_dirs, num, area, start_area, texture)
        +new_obj(obj_class_name, obj_name, loc, rot)
    }
    
    UnrealCv <|-- Navigation
    Navigation <|-- Tracking
```

**Sources:** [gym_unrealcv/envs/utils/unrealcv_basic.py:12-514](), [gym_unrealcv/envs/navigation/interaction.py:9-109](), [gym_unrealcv/envs/tracking/interaction.py:7-332]()

## Connection Management

The communication layer establishes and manages connections between Python environments and Unreal Engine processes through TCP sockets or Unix domain sockets.

### Connection Types and Setup

```mermaid
graph TB
    subgraph "Python Environment Process"
        PythonEnv["Python Environment"]
        UnrealCvClient["UnrealCv Client"]
    end
    
    subgraph "Connection Layer"
        TCPSocket["TCP Socket<br/>(ip:port)"]
        UnixSocket["Unix Domain Socket<br/>(/tmp/unrealcv_port.socket)"]
        ConnectionLogic["Connection Logic<br/>check_connection()"]
    end
    
    subgraph "Unreal Engine Process"
        UnrealEngine["Unreal Engine"]
        UnrealCVPlugin["UnrealCV Plugin Server"]
    end
    
    PythonEnv --> UnrealCvClient
    UnrealCvClient --> ConnectionLogic
    ConnectionLogic --> TCPSocket
    ConnectionLogic --> UnixSocket
    TCPSocket --> UnrealCVPlugin
    UnixSocket --> UnrealCVPlugin
    UnrealCVPlugin --> UnrealEngine
    
    UnrealCvClient -.->|"self.client = unrealcv.Client((ip, port))"| TCPSocket
    UnrealCvClient -.->|"self.client = unrealcv.Client(unix_socket_path, 'unix')"| UnixSocket
```

The connection initialization follows a specific protocol for different platforms:

| Platform | Primary Connection | Fallback |
|----------|-------------------|----------|
| Linux | Unix Domain Socket | TCP Socket |
| Windows | TCP Socket | TCP Socket |
| Docker | TCP Socket | TCP Socket |

**Sources:** [gym_unrealcv/envs/utils/unrealcv_basic.py:13-33](), [gym_unrealcv/envs/utils/unrealcv_basic.py:65-69]()

## Command Protocol System

The communication layer uses a structured command protocol to interact with Unreal Engine through three main command categories.

### Command Types and Usage

```mermaid
graph LR
    subgraph "Command Categories"
        VGet["vget Commands<br/>Data Retrieval"]
        VSet["vset Commands<br/>State Modification"]
        VBP["vbp Commands<br/>Blueprint Functions"]
    end
    
    subgraph "VGet Operations"
        GetImage["vget /camera/{id}/{viewmode}"]
        GetPose["vget /camera/{id}/pose"]
        GetLocation["vget /camera/{id}/location"]
        GetObjects["vget /objects"]
        GetObjLocation["vget /object/{obj}/location"]
    end
    
    subgraph "VSet Operations"
        SetPose["vset /camera/{id}/pose"]
        SetLocation["vset /camera/{id}/location"]
        SetObjLocation["vset /object/{obj}/location"]
        SetResolution["vrun setres {w}x{h}w"]
    end
    
    subgraph "VBP Operations"
        SetSpeed["vbp {target} set_speed {speed}"]
        SetMove["vbp {target} set_move {angle} {velocity}"]
        SetTexture["vbp {target} set_mat {params}"]
        SetLight["vbp {target} set_light {params}"]
    end
    
    VGet --> GetImage
    VGet --> GetPose
    VGet --> GetLocation
    VGet --> GetObjects
    VGet --> GetObjLocation
    
    VSet --> SetPose
    VSet --> SetLocation
    VSet --> SetObjLocation
    VSet --> SetResolution
    
    VBP --> SetSpeed
    VBP --> SetMove
    VBP --> SetTexture
    VBP --> SetLight
```

**Sources:** [gym_unrealcv/envs/utils/unrealcv_basic.py:79-99](), [gym_unrealcv/envs/utils/unrealcv_basic.py:227-286](), [gym_unrealcv/envs/tracking/interaction.py:38-50]()

## Data Acquisition Layer

The communication layer provides sophisticated data acquisition capabilities for multiple data types and camera configurations.

### Image and Sensor Data Pipeline

```mermaid
graph TB
    subgraph "Data Types"
        ColorImg["Color Images<br/>viewmode='lit'"]
        DepthImg["Depth Images<br/>viewmode='depth'"]
        MaskImg["Object Masks<br/>viewmode='object_mask'"]
        NormalImg["Normal Maps<br/>viewmode='normal'"]
    end
    
    subgraph "Acquisition Modes"
        DirectMode["Direct Mode<br/>PNG/BMP in memory"]
        FileMode["File Mode<br/>Save to disk"]
        FastMode["Fast Mode<br/>BMP format"]
        NPYMode["NPY Mode<br/>Depth as numpy"]
    end
    
    subgraph "Processing Pipeline"
        Decode["decode_png()<br/>decode_bmp()<br/>decode_depth()"]
        Batch["get_img_batch()<br/>Multi-camera"]
        RGBD["get_rgbd()<br/>Combined RGB+Depth"]
    end
    
    subgraph "Output Formats"
        SingleImg["Single Image<br/>ndarray"]
        BatchImg["Image Batch<br/>list[ndarray]"]
        CombinedImg["RGBD<br/>4-channel ndarray"]
    end
    
    ColorImg --> DirectMode
    DepthImg --> NPYMode
    MaskImg --> FastMode
    
    DirectMode --> Decode
    FileMode --> Decode
    FastMode --> Decode
    NPYMode --> Decode
    
    Decode --> Batch
    Decode --> RGBD
    
    Batch --> BatchImg
    RGBD --> CombinedImg
    Decode --> SingleImg
```

**Sources:** [gym_unrealcv/envs/utils/unrealcv_basic.py:79-149](), [gym_unrealcv/envs/utils/unrealcv_basic.py:111-131](), [gym_unrealcv/envs/navigation/interaction.py:26-44]()

## Camera and Object Manipulation

The communication layer provides comprehensive control over cameras and scene objects for dynamic environment configuration.

### Camera Control Interface

| Function | Purpose | Command Template |
|----------|---------|------------------|
| `set_pose(cam_id, pose)` | Set camera position and orientation | `vset /camera/{cam_id}/pose {x} {y} {z} {pitch} {yaw} {roll}` |
| `get_pose(cam_id, mode)` | Get camera pose with soft/hard modes | `vget /camera/{cam_id}/pose` |
| `set_fov(cam_id, fov)` | Set field of view | `vset /camera/{cam_id}/fov {fov}` |
| `moveto(cam_id, loc)` | Move with physics simulation | `vset /camera/{cam_id}/moveto {x} {y} {z}` |
| `move_2d(cam_id, angle, length)` | 2D plane movement for mobile robots | Calculated motion with rotation |

### Object Manipulation Interface

| Function | Purpose | Command Template |
|----------|---------|------------------|
| `set_obj_location(obj, loc)` | Set object position | `vset /object/{obj}/location {x} {y} {z}` |
| `set_obj_rotation(obj, rot)` | Set object rotation | `vset /object/{obj}/rotation {pitch} {yaw} {roll}` |
| `set_obj_scale(obj, scale)` | Set object scale | `vset /object/{obj}/scale {x} {y} {z}` |
| `hide_obj(obj)` | Make object invisible | `vset /object/{obj}/hide` |
| `destroy_obj(obj)` | Remove object from scene | `vset /object/{obj}/destroy` |

**Sources:** [gym_unrealcv/envs/utils/unrealcv_basic.py:227-286](), [gym_unrealcv/envs/utils/unrealcv_basic.py:355-488]()

## Multi-Agent Coordination

The tracking layer extends the communication system to support multi-agent scenarios with coordinated movement and batch operations.

### Batch Operation System

```mermaid
graph TB
    subgraph "Multi-Agent Commands"
        BatchMove["set_move_batch(objs_list, action_list)"]
        BatchPose["get_pose_img_batch(objs_list, cam_ids, img_flag)"]
        BatchCamera["set_move_with_cam_batch(objs, actions, cams, rots)"]
    end
    
    subgraph "Command Generation"
        CmdBuilder["Command List Builder"]
        ParallelExec["Parallel Execution<br/>self.client.request(cmd_list, -1)"]
    end
    
    subgraph "Agent Control"
        SpeedControl["set_speed(target, speed)"]
        AccControl["set_acceleration(target, acc)"]
        MovementControl["set_move(target, angle, velocity)"]
        RandomControl["set_random(target, value)"]
    end
    
    subgraph "Environment Dynamics"
        Physics["Physics Simulation<br/>set_phy(obj, state)"]
        Navigation["Goal Navigation<br/>move_to(obj, loc)"]
        Collision["Collision Detection<br/>get_hit(target)"]
    end
    
    BatchMove --> CmdBuilder
    BatchPose --> CmdBuilder
    BatchCamera --> CmdBuilder
    
    CmdBuilder --> ParallelExec
    
    SpeedControl --> MovementControl
    AccControl --> MovementControl
    MovementControl --> Physics
    
    Physics --> Navigation
    Navigation --> Collision
```

**Sources:** [gym_unrealcv/envs/tracking/interaction.py:167-186](), [gym_unrealcv/envs/tracking/interaction.py:167-225](), [gym_unrealcv/envs/tracking/interaction.py:38-57]()

## Integration with Environments

The communication layer integrates with gym environments through specific initialization and operational patterns.

### Environment Integration Pattern

```mermaid
sequenceDiagram
    participant Env as "Gym Environment"
    participant Comm as "Communication Layer"
    participant UE as "Unreal Engine"
    
    Note over Env,UE: Initialization Phase
    Env->>Comm: __init__(env, port, ip, cam_id, resolution)
    Comm->>UE: Connect via TCP/Unix socket
    Comm->>UE: init_unrealcv(cam_id, resolution)
    UE-->>Comm: Connection established
    
    Note over Env,UE: Environment Reset
    Env->>Comm: set_obj_location(target, random_position)
    Env->>Comm: set_appearance(target, appearance_id)
    Env->>Comm: random_texture(backgrounds, textures)
    Comm->>UE: Execute setup commands
    
    Note over Env,UE: Step Execution
    Env->>Comm: set_move_batch(agents, actions)
    Env->>Comm: get_pose_img_batch(agents, cam_ids, flags)
    Comm->>UE: Batch command execution
    UE-->>Comm: Return poses and images
    Comm-->>Env: Processed observations
    
    Note over Env,UE: Cleanup
    Env->>Comm: close()
    Comm->>UE: client.disconnect()
```

**Sources:** [gym_unrealcv/envs/unrealcv_tracking_1vn.py:88-92](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:183-192](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:449-451]()

---

# Page: Environment Wrappers

# Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_unrealcv/envs/setting/tracking/general/City.json](gym_unrealcv/envs/setting/tracking/general/City.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json)
- [gym_unrealcv/envs/utils/misc.py](gym_unrealcv/envs/utils/misc.py)
- [gym_unrealcv/envs/wrappers/agents.py](gym_unrealcv/envs/wrappers/agents.py)
- [gym_unrealcv/envs/wrappers/early_done.py](gym_unrealcv/envs/wrappers/early_done.py)
- [gym_unrealcv/envs/wrappers/monitor.py](gym_unrealcv/envs/wrappers/monitor.py)
- [gym_unrealcv/envs/wrappers/time_dilation.py](gym_unrealcv/envs/wrappers/time_dilation.py)

</details>



Environment wrappers in gym-unrealcv provide a flexible system for modifying and extending environment behavior without changing the core environment implementations. These wrappers implement the standard OpenAI Gym wrapper pattern, allowing for modular composition of features like multi-agent coordination, performance optimization, early termination conditions, and visual monitoring.

For information about the underlying environment implementations, see [Environment Types](#4). For details about the communication layer that wrappers interact with, see [UnrealCV Communication Layer](#3.2).

## Wrapper Architecture Overview

The wrapper system follows the standard Gym wrapper pattern, where each wrapper inherits from `gym.Wrapper` and can be composed in chains to combine multiple behaviors:

```mermaid
graph TB
    subgraph "Wrapper Chain Composition"
        RL_AGENT["RL Agent"]
        OUTER_WRAPPER["Outermost Wrapper"]
        MIDDLE_WRAPPER["Middle Wrapper"]
        INNER_WRAPPER["Innermost Wrapper"]
        BASE_ENV["Base Environment"]
    end
    
    subgraph "Available Wrappers"
        NAV_AGENTS["NavAgents<br/>Multi-agent coordination"]
        TIME_DILATION["TimeDilationWrapper<br/>Performance optimization"]
        EARLY_DONE["EarlyDoneWrapper<br/>Early termination"]
        DISPLAY["DisplayWrapper<br/>Visual monitoring"]
    end
    
    subgraph "Wrapper Methods"
        STEP["step(action)"]
        RESET["reset(**kwargs)"]
        RENDER["render()"]
    end
    
    RL_AGENT --> OUTER_WRAPPER
    OUTER_WRAPPER --> MIDDLE_WRAPPER
    MIDDLE_WRAPPER --> INNER_WRAPPER
    INNER_WRAPPER --> BASE_ENV
    
    NAV_AGENTS -.-> OUTER_WRAPPER
    TIME_DILATION -.-> MIDDLE_WRAPPER
    EARLY_DONE -.-> MIDDLE_WRAPPER
    DISPLAY -.-> INNER_WRAPPER
    
    OUTER_WRAPPER --> STEP
    OUTER_WRAPPER --> RESET
    OUTER_WRAPPER --> RENDER
    
    style NAV_AGENTS fill:#f9f9f9
    style TIME_DILATION fill:#f9f9f9
    style EARLY_DONE fill:#f9f9f9
    style DISPLAY fill:#f9f9f9
```

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:8-89](), [gym_unrealcv/envs/wrappers/time_dilation.py:5-30](), [gym_unrealcv/envs/wrappers/early_done.py:5-28](), [gym_unrealcv/envs/wrappers/monitor.py:6-50]()

## Multi-Agent Coordination Wrapper

The `NavAgents` wrapper enables sophisticated multi-agent environments by automatically managing different agent behaviors and navigation modes:

```mermaid
graph TB
    subgraph "NavAgents Wrapper Flow"
        ACTION_INPUT["action (list)"]
        CONFIG_NAV["config_nav_mode()"]
        NAV_LIST["nav_list<br/>[-1, 0, 1, 2, ...]"]
        
        subgraph "Navigation Modes"
            MODE_NEG1["-1: Direct Control<br/>Pass action to RL agent"]
            MODE_0["0: Random<br/>RandomAgent"]
            MODE_1["1: Internal Navigation<br/>InternalNavAgent"]
            MODE_2["2: Goal Navigation<br/>Nav2GoalAgent"]
        end
        
        BASELINE_AGENTS["Baseline Agents<br/>act(obj_poses)"]
        ACTION_PROCESSING["Action Processing<br/>new_action list"]
        ENV_STEP["env.step(new_action)"]
        
        subgraph "Agent Masking"
            MASK_OBS["Mask Observations<br/>Only RL agents"]
            MASK_REWARD["Mask Rewards<br/>Only RL agents"]
            MASK_SPACES["Update Action/Obs Spaces"]
        end
    end
    
    ACTION_INPUT --> CONFIG_NAV
    CONFIG_NAV --> NAV_LIST
    NAV_LIST --> MODE_NEG1
    NAV_LIST --> MODE_0
    NAV_LIST --> MODE_1
    NAV_LIST --> MODE_2
    
    MODE_0 --> BASELINE_AGENTS
    MODE_1 --> BASELINE_AGENTS
    MODE_2 --> BASELINE_AGENTS
    
    BASELINE_AGENTS --> ACTION_PROCESSING
    MODE_NEG1 --> ACTION_PROCESSING
    ACTION_PROCESSING --> ENV_STEP
    
    ENV_STEP --> MASK_OBS
    ENV_STEP --> MASK_REWARD
    ENV_STEP --> MASK_SPACES
```

### Navigation Mode Configuration

The wrapper automatically configures navigation modes based on agent types and environment settings:

| Agent Type | Navigation Mode | Behavior |
|------------|----------------|----------|
| `tracker_id` | -1 | Direct RL control |
| `car` with `internal_nav: true` | 1 | Internal navigation system |
| `car` with `internal_nav: false` | 2 | Goal-based navigation |
| `drone` | 0 | Random movement |
| `player` | 2 | Goal-based navigation |
| `animal` | 2 | Goal-based navigation |

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:66-89](), [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:24-112]()

## Performance Optimization Wrapper

The `TimeDilationWrapper` maintains consistent simulation timing by dynamically adjusting Unreal Engine's time dilation:

```mermaid
graph TB
    subgraph "TimeDilationWrapper Logic"
        STEP_START["step(action)"]
        COUNT_STEPS["count_steps += 1"]
        CHECK_UPDATE["count_steps % update_steps == 0"]
        
        subgraph "FPS Calculation"
            CALC_FPS["fps = count_steps / elapsed_time"]
            CALC_DILATION["dilation_factor_new = fps / reference_fps"]
            CHECK_THRESHOLD["Change > 10% threshold?"]
        end
        
        subgraph "Dilation Update"
            UPDATE_FACTOR["self.dilation_factor = dilation_factor_new"]
            SET_DILATION["unrealcv.set_global_time_dilation()"]
        end
        
        RETURN_RESULTS["Return obs, reward, done, info"]
    end
    
    STEP_START --> COUNT_STEPS
    COUNT_STEPS --> CHECK_UPDATE
    CHECK_UPDATE -->|Yes| CALC_FPS
    CHECK_UPDATE -->|No| RETURN_RESULTS
    
    CALC_FPS --> CALC_DILATION
    CALC_DILATION --> CHECK_THRESHOLD
    CHECK_THRESHOLD -->|Yes| UPDATE_FACTOR
    CHECK_THRESHOLD -->|No| RETURN_RESULTS
    
    UPDATE_FACTOR --> SET_DILATION
    SET_DILATION --> RETURN_RESULTS
```

### Configuration Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `reference_fps` | 10 | Target FPS for simulation |
| `update_steps` | 10 | Steps between dilation updates |
| `update_dilation` | True | Enable/disable dilation adjustment |

**Sources:** [gym_unrealcv/envs/wrappers/time_dilation.py:6-30]()

## Early Termination Wrapper

The `EarlyDoneWrapper` provides task-specific termination conditions for tracking environments:

```mermaid
graph TB
    subgraph "EarlyDoneWrapper Logic"
        STEP_INPUT["step(action)"]
        ENV_STEP["env.step(action)"]
        CHECK_TARGET["info['metrics']['target_viewed']"]
        
        subgraph "Lost Target Tracking"
            INCREMENT_LOST["count_lost += 1"]
            RESET_LOST["count_lost = 0"]
            CHECK_THRESHOLD["count_lost > max_lost_steps"]
        end
        
        SET_DONE["done = True<br/>info['Done'] = True"]
        RETURN_RESULTS["Return obs, reward, done, info"]
    end
    
    STEP_INPUT --> ENV_STEP
    ENV_STEP --> CHECK_TARGET
    CHECK_TARGET -->|False| INCREMENT_LOST
    CHECK_TARGET -->|True| RESET_LOST
    
    INCREMENT_LOST --> CHECK_THRESHOLD
    RESET_LOST --> RETURN_RESULTS
    CHECK_THRESHOLD -->|Yes| SET_DONE
    CHECK_THRESHOLD -->|No| RETURN_RESULTS
    SET_DONE --> RETURN_RESULTS
```

**Sources:** [gym_unrealcv/envs/wrappers/early_done.py:10-21]()

## Visual Monitoring Wrapper

The `DisplayWrapper` provides real-time visualization and debugging capabilities:

```mermaid
graph TB
    subgraph "DisplayWrapper Features"
        STEP_INPUT["step(action)"]
        ENV_STEP["env.step(action)"]
        
        subgraph "Top-Down Camera"
            DYNAMIC_TOPDOWN["dynamic_top_down"]
            SET_TOPVIEW["set_topview(info['Pose'])"]
            FIX_CAMERA["fix_camera positioning"]
        end
        
        subgraph "Bounding Box Display"
            GET_BBOX["get_bbox enabled"]
            READ_MASK["read_image('object_mask')"]
            EXTRACT_BBOX["unrealcv.get_bbox()"]
            SHOW_BBOX["cv2.rectangle() + cv2.imshow()"]
        end
        
        RETURN_RESULTS["Return obs, reward, done, info"]
    end
    
    STEP_INPUT --> ENV_STEP
    ENV_STEP --> DYNAMIC_TOPDOWN
    ENV_STEP --> GET_BBOX
    
    DYNAMIC_TOPDOWN -->|True| SET_TOPVIEW
    DYNAMIC_TOPDOWN -->|False| RETURN_RESULTS
    
    GET_BBOX -->|True| READ_MASK
    GET_BBOX -->|False| RETURN_RESULTS
    
    READ_MASK --> EXTRACT_BBOX
    EXTRACT_BBOX --> SHOW_BBOX
    SHOW_BBOX --> RETURN_RESULTS
    SET_TOPVIEW --> RETURN_RESULTS
```

### Display Configuration

| Parameter | Default | Description |
|-----------|---------|-------------|
| `dynamic_top_down` | True | Follow agent with top-down camera |
| `fix_camera` | True | Set fixed camera position on reset |
| `get_bbox` | True | Extract and display bounding boxes |

**Sources:** [gym_unrealcv/envs/wrappers/monitor.py:7-50]()

## Wrapper Composition Patterns

Wrappers are typically composed in specific orders to ensure proper functionality:

```mermaid
graph TB
    subgraph "Typical Wrapper Stack"
        RL_AGENT["RL Training Algorithm"]
        DISPLAY_W["DisplayWrapper<br/>(Outermost)"]
        TIME_W["TimeDilationWrapper"]
        EARLY_W["EarlyDoneWrapper"]
        NAV_W["NavAgents<br/>(Innermost for multi-agent)"]
        BASE_ENV["Base Tracking Environment"]
    end
    
    subgraph "Data Flow"
        ACTION_FLOW["Action Flow →"]
        OBS_FLOW["← Observation Flow"]
    end
    
    RL_AGENT --> DISPLAY_W
    DISPLAY_W --> TIME_W
    TIME_W --> EARLY_W
    EARLY_W --> NAV_W
    NAV_W --> BASE_ENV
    
    BASE_ENV -.-> OBS_FLOW
    RL_AGENT -.-> ACTION_FLOW
```

### Common Composition Rules

1. **NavAgents** should be closest to the base environment to handle multi-agent action/observation processing
2. **EarlyDoneWrapper** should be applied before performance wrappers to ensure termination conditions are checked
3. **TimeDilationWrapper** should be applied after task logic but before display wrappers
4. **DisplayWrapper** should be outermost to capture final processed observations

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:8-89](), [gym_unrealcv/envs/wrappers/time_dilation.py:5-30](), [gym_unrealcv/envs/wrappers/early_done.py:5-28](), [gym_unrealcv/envs/wrappers/monitor.py:6-50]()

---

# Page: Environment Types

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

# Page: Search Environments

# Search Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/random/keyboard.py](example/random/keyboard.py)
- [gym_unrealcv/envs/navigation/reset_point.py](gym_unrealcv/envs/navigation/reset_point.py)
- [gym_unrealcv/envs/unrealcv_search_base.py](gym_unrealcv/envs/unrealcv_search_base.py)
- [gym_unrealcv/envs/utils/env_unreal.py](gym_unrealcv/envs/utils/env_unreal.py)
- [gym_unrealcv/envs/utils/run_docker.py](gym_unrealcv/envs/utils/run_docker.py)

</details>



This document covers the search environment implementations in gym-unrealcv, which provide reinforcement learning tasks focused on object searching and navigation. Search environments challenge agents to find target objects in 3D scenes while avoiding obstacles and collisions.

For tracking moving objects, see [Tracking Environments](#4.2). For robotic manipulation tasks, see [Robot Arm Environments](#4.3).

## Overview and Purpose

Search environments implement visual navigation tasks where agents must explore 3D environments to locate specific target objects. The primary learning objective is to develop navigation policies that can efficiently search for objects while avoiding collisions with obstacles in the environment.

```mermaid
graph TB
    subgraph "Search Environment Components"
        BASE["UnrealCvSearch_base<br/>Main Environment Class"]
        NAV["Navigation<br/>UnrealCV Interface"]
        RESET["ResetPoint<br/>Reset Logic"]
        REWARD["Reward<br/>Reward Calculation"]
        ENV_UNREAL["RunUnreal<br/>Engine Management"]
    end
    
    subgraph "Task Definition"
        TARGETS["Target Objects<br/>Door, Couch, Plant, etc."]
        ACTIONS["Action Space<br/>Move, Rotate, Trigger"]
        OBS["Observation Space<br/>RGB, Depth, RGBD"]
        REWARDS["Reward Types<br/>Distance, BBox, Collision"]
    end
    
    subgraph "Environment Types"
        REALISTIC["RealisticRoom<br/>Indoor Navigation"]
        ARCH["Arch1<br/>Architectural Scenes"]
    end
    
    BASE --> NAV
    BASE --> RESET
    BASE --> REWARD
    BASE --> ENV_UNREAL
    BASE --> TARGETS
    BASE --> ACTIONS
    BASE --> OBS
    BASE --> REWARDS
    
    TARGETS --> REALISTIC
    TARGETS --> ARCH
    
    style BASE fill:#f9f,stroke:#333,stroke-width:2px
```

**Core Search Environment Architecture**

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:21-32]()

## Core Architecture

The `UnrealCvSearch_base` class serves as the foundation for all search environments, implementing the OpenAI Gym interface while managing communication with Unreal Engine through UnrealCV.

### Class Structure and Initialization

```mermaid
graph TB
    subgraph "UnrealCvSearch_base Initialization"
        INIT["__init__()"]
        SETTINGS["Load Environment Settings<br/>misc.load_env_setting()"]
        UNREAL_START["Start Unreal Engine<br/>env_unreal.RunUnreal()"]
        UNREALCV_CONNECT["Connect UnrealCV<br/>Navigation()"]
        SPACES["Define Action/Observation Spaces"]
        TARGET_BUILD["Build Target Position Dictionary"]
        RESET_MODULE["Initialize Reset Module<br/>reset_point.ResetPoint()"]
    end
    
    subgraph "Key Configuration Parameters"
        CAM_ID["cam_id<br/>Camera identifier"]
        TARGET_LIST["target_list<br/>Target object names"]
        TRIGGER_TH["trigger_th<br/>Detection threshold"]
        HEIGHT["height<br/>Agent height"]
        PITCH["pitch<br/>Camera pitch angle"]
        ACTIONS_DEF["discrete_actions<br/>continous_actions"]
    end
    
    INIT --> SETTINGS
    SETTINGS --> UNREAL_START
    UNREAL_START --> UNREALCV_CONNECT
    UNREALCV_CONNECT --> SPACES
    SPACES --> TARGET_BUILD
    TARGET_BUILD --> RESET_MODULE
    
    SETTINGS --> CAM_ID
    SETTINGS --> TARGET_LIST
    SETTINGS --> TRIGGER_TH
    SETTINGS --> HEIGHT
    SETTINGS --> PITCH
    SETTINGS --> ACTIONS_DEF
```

**Search Environment Initialization Process**

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:22-92]()

### Action and Observation Spaces

The search environments support both discrete and continuous action spaces, with configurable observation modalities.

| Component | Discrete Actions | Continuous Actions |
|-----------|------------------|-------------------|
| **Linear Velocity** | Predefined values | Continuous range |
| **Angular Velocity** | Predefined angles | Continuous range |
| **Trigger** | Binary decision | Continuous probability |

| Observation Type | Description | Shape |
|-----------------|-------------|--------|
| **Color** | RGB images | (H, W, 3) |
| **Depth** | Depth maps | (H, W, 1) |
| **Rgbd** | Combined RGB-D | (H, W, 4) |

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:60-74]()

## Step Function and Episode Logic

The `step()` method implements the core environment dynamics, handling agent actions, reward calculation, and termination conditions.

```mermaid
graph TB
    subgraph "Step Function Flow"
        ACTION_IN["Action Input"]
        ACTION_PARSE["Parse Action<br/>Discrete/Continuous"]
        MOVE["Execute Movement<br/>unrealcv.move_2d()"]
        TRIGGER_CHECK["Check Trigger<br/>trigger > trigger_th"]
        REWARD_CALC["Calculate Reward"]
        DONE_CHECK["Check Done Condition"]
        OBS_UPDATE["Update Observation"]
        TRAJ_UPDATE["Update Trajectory"]
    end
    
    subgraph "Reward Calculation Branches"
        BBOX_REWARD["Bounding Box Reward<br/>Object detection success"]
        DISTANCE_REWARD["Distance Reward<br/>Progress toward target"]
        COLLISION_PENALTY["Collision Penalty<br/>-1 reward"]
    end
    
    subgraph "Termination Conditions"
        SUCCESS["Target Found<br/>Positive reward"]
        MAX_TRIGGERS["Max False Triggers<br/>trigger_count > 3"]
        COLLISION["Collision Detected<br/>Obstacle hit"]
    end
    
    ACTION_IN --> ACTION_PARSE
    ACTION_PARSE --> MOVE
    MOVE --> TRIGGER_CHECK
    TRIGGER_CHECK --> REWARD_CALC
    REWARD_CALC --> DONE_CHECK
    DONE_CHECK --> OBS_UPDATE
    OBS_UPDATE --> TRAJ_UPDATE
    
    TRIGGER_CHECK --> BBOX_REWARD
    REWARD_CALC --> DISTANCE_REWARD
    MOVE --> COLLISION_PENALTY
    
    BBOX_REWARD --> SUCCESS
    MAX_TRIGGERS --> SUCCESS
    COLLISION_PENALTY --> COLLISION
```

**Step Function Logic Flow**

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:93-169]()

### Reward System Implementation

The search environments implement multiple reward mechanisms that can be combined or used independently:

| Reward Type | Calculation Method | Purpose |
|-------------|-------------------|---------|
| **bbox** | Object detection bounding box size | Reward successful target identification |
| **distance** | Euclidean distance to nearest target | Guide exploration toward targets |
| **bbox_distance** | Combined bbox and distance | Balanced exploration and detection |

```mermaid
graph LR
    subgraph "Target Selection Logic"
        CURRENT_POS["Current Position<br/>agent coordinates"]
        TARGET_DICT["targets_pos<br/>Target position dictionary"]
        DISTANCE_CALC["Distance Calculation<br/>select_target_by_distance()"]
        NEAREST_TARGET["Nearest Target<br/>target_id, distance"]
    end
    
    CURRENT_POS --> DISTANCE_CALC
    TARGET_DICT --> DISTANCE_CALC
    DISTANCE_CALC --> NEAREST_TARGET
```

**Target Selection and Distance Calculation**

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:205-214](), [gym_unrealcv/envs/unrealcv_search_base.py:140-149]()

## Reset Mechanisms

Search environments implement sophisticated reset strategies to improve training efficiency and coverage of the environment space.

### Reset Types and Strategies

```mermaid
graph TB
    subgraph "Reset Type Selection"
        RESET_TYPE["reset_type parameter"]
        WAYPOINT["waypoint<br/>Learning-based reset"]
        RANDOM["random<br/>Uniform random reset"]
        TESTPOINT["testpoint<br/>Predefined positions"]
    end
    
    subgraph "Waypoint Reset Logic"
        WAYPOINT_MODULE["ResetPoint module"]
        EXPLORATION_DATA["Exploration trajectory data"]
        COLLISION_AVOIDANCE["Collision point tracking"]
        ADAPTIVE_SELECTION["Adaptive position selection"]
    end
    
    subgraph "Reset Validation"
        COLLISION_CHECK["Collision Check<br/>move_2d(0, 100)"]
        RETRY_LOOP["Retry Loop<br/>until valid position"]
        FINAL_POSE["Final Reset Pose"]
    end
    
    RESET_TYPE --> WAYPOINT
    RESET_TYPE --> RANDOM
    RESET_TYPE --> TESTPOINT
    
    WAYPOINT --> WAYPOINT_MODULE
    WAYPOINT_MODULE --> EXPLORATION_DATA
    WAYPOINT_MODULE --> COLLISION_AVOIDANCE
    WAYPOINT_MODULE --> ADAPTIVE_SELECTION
    
    ADAPTIVE_SELECTION --> COLLISION_CHECK
    COLLISION_CHECK --> RETRY_LOOP
    RETRY_LOOP --> FINAL_POSE
```

**Reset Mechanism Architecture**

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:171-188](), [gym_unrealcv/envs/navigation/reset_point.py:27-55]()

### Waypoint Learning System

The waypoint system implements adaptive curriculum learning by tracking successful and unsuccessful exploration trajectories.

| Waypoint Attribute | Purpose | Update Logic |
|-------------------|---------|--------------|
| **pose** | 6DOF position | Updated when better position found |
| **successed** | Success count | Incremented on successful episodes |
| **selected** | Selection count | Incremented on each reset |
| **dis2collision** | Distance to collision | Minimum distance to known obstacles |
| **steps2target** | Steps to success | Performance metric tracking |

Sources: [gym_unrealcv/envs/navigation/reset_point.py:65-72](), [gym_unrealcv/envs/navigation/reset_point.py:108-110]()

## Environment Execution and Integration

Search environments integrate with Unreal Engine through a layered architecture that handles process management, communication, and rendering.

```mermaid
graph TB
    subgraph "Environment Execution Stack"
        PYTHON_ENV["Python Environment<br/>UnrealCvSearch_base"]
        NAVIGATION["Navigation Interface<br/>UnrealCV communication"]
        ENV_RUNNER["Environment Runner<br/>RunUnreal class"]
        UE_PROCESS["Unreal Engine Process<br/>Binary execution"]
    end
    
    subgraph "Deployment Options"
        DIRECT["Direct Execution<br/>Local process"]
        DOCKER["Docker Execution<br/>GPU containerization"]
    end
    
    subgraph "Communication Protocol"
        TCP_SOCKET["TCP Socket Connection"]
        UNREALCV_COMMANDS["UnrealCV Command Protocol<br/>vget, vset, vbp"]
        IMAGE_DATA["Image and Pose Data"]
    end
    
    PYTHON_ENV --> NAVIGATION
    NAVIGATION --> ENV_RUNNER
    ENV_RUNNER --> UE_PROCESS
    
    ENV_RUNNER --> DIRECT
    ENV_RUNNER --> DOCKER
    
    NAVIGATION --> TCP_SOCKET
    TCP_SOCKET --> UNREALCV_COMMANDS
    UNREALCV_COMMANDS --> IMAGE_DATA
```

**Environment Integration Architecture**

Sources: [gym_unrealcv/envs/utils/env_unreal.py:23-66](), [gym_unrealcv/envs/unrealcv_search_base.py:48-58]()

### Configuration Management

Search environments are configured through JSON settings files that define environment parameters, target objects, and behavioral settings.

| Configuration Category | Parameters | Purpose |
|----------------------|------------|---------|
| **Environment Setup** | `env_bin`, `cam_id`, `height`, `pitch` | Basic environment configuration |
| **Action Configuration** | `discrete_actions`, `continous_actions` | Action space definition |
| **Target Configuration** | `targets`, `trigger_th` | Object detection settings |
| **Reset Configuration** | `waypoint_th`, `collision_th`, `reset_area` | Reset behavior parameters |

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:34-41]()

## Interactive Control and Testing

The search environments support interactive control for testing and demonstration purposes through keyboard input.

```mermaid
graph LR
    subgraph "Interactive Control System"
        KEYBOARD["Keyboard Input<br/>pynput listener"]
        ACTION_MAP["Action Mapping<br/>key to action_id"]
        ENV_STEP["Environment Step<br/>env.step(action)"]
        RENDER["Visual Rendering<br/>cv2.imshow()"]
    end
    
    KEYBOARD --> ACTION_MAP
    ACTION_MAP --> ENV_STEP
    ENV_STEP --> RENDER
```

**Interactive Control Flow**

Sources: [example/random/keyboard.py:14-30]()

## Implementation Summary

Search environments in gym-unrealcv provide a comprehensive framework for visual navigation and object search tasks. The `UnrealCvSearch_base` class implements:

- **Flexible Action Spaces**: Both discrete and continuous control modes
- **Multi-modal Observations**: RGB, depth, and combined RGBD observations  
- **Adaptive Reset Systems**: Waypoint-based curriculum learning for improved training
- **Configurable Reward Functions**: Distance-based and detection-based rewards
- **Robust Integration**: Docker and direct execution support with Unreal Engine

The architecture separates concerns between environment logic, UnrealCV communication, and Unreal Engine process management, enabling scalable and maintainable reinforcement learning research platforms.

Sources: [gym_unrealcv/envs/unrealcv_search_base.py:1-216](), [gym_unrealcv/envs/utils/env_unreal.py:1-146](), [gym_unrealcv/envs/navigation/reset_point.py:1-155]()

---

# Page: Tracking Environments

# Tracking Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_unrealcv/envs/navigation/interaction.py](gym_unrealcv/envs/navigation/interaction.py)
- [gym_unrealcv/envs/setting/robotarm/robotarm_reach.json](gym_unrealcv/envs/setting/robotarm/robotarm_reach.json)
- [gym_unrealcv/envs/setting/tracking/general/BrassGardens.json](gym_unrealcv/envs/setting/tracking/general/BrassGardens.json)
- [gym_unrealcv/envs/setting/tracking/general/DesertRuins.json](gym_unrealcv/envs/setting/tracking/general/DesertRuins.json)
- [gym_unrealcv/envs/setting/tracking/general/EFGus.json](gym_unrealcv/envs/setting/tracking/general/EFGus.json)
- [gym_unrealcv/envs/setting/tracking/general/Garage.json](gym_unrealcv/envs/setting/tracking/general/Garage.json)
- [gym_unrealcv/envs/setting/tracking/general/UrbanCity.json](gym_unrealcv/envs/setting/tracking/general/UrbanCity.json)
- [gym_unrealcv/envs/setting/tracking/general/UrbanRoad.json](gym_unrealcv/envs/setting/tracking/general/UrbanRoad.json)
- [gym_unrealcv/envs/tracking/__init__.py](gym_unrealcv/envs/tracking/__init__.py)
- [gym_unrealcv/envs/tracking/interaction.py](gym_unrealcv/envs/tracking/interaction.py)
- [gym_unrealcv/envs/tracking/reward.py](gym_unrealcv/envs/tracking/reward.py)
- [gym_unrealcv/envs/unrealcv_MC.py](gym_unrealcv/envs/unrealcv_MC.py)
- [gym_unrealcv/envs/unrealcv_arm_reach.py](gym_unrealcv/envs/unrealcv_arm_reach.py)
- [gym_unrealcv/envs/unrealcv_tracking_1v1.py](gym_unrealcv/envs/unrealcv_tracking_1v1.py)
- [gym_unrealcv/envs/unrealcv_tracking_1vn.py](gym_unrealcv/envs/unrealcv_tracking_1vn.py)
- [gym_unrealcv/envs/unrealcv_tracking_general.py](gym_unrealcv/envs/unrealcv_tracking_general.py)
- [gym_unrealcv/envs/unrealcv_tracking_multicam.py](gym_unrealcv/envs/unrealcv_tracking_multicam.py)
- [gym_unrealcv/envs/unrealcv_tracking_random.py](gym_unrealcv/envs/unrealcv_tracking_random.py)
- [gym_unrealcv/envs/unrealcv_tracking_spline.py](gym_unrealcv/envs/unrealcv_tracking_spline.py)
- [gym_unrealcv/envs/utils/unrealcv_basic.py](gym_unrealcv/envs/utils/unrealcv_basic.py)
- [gym_unrealcv/envs/wrappers/__init__.py](gym_unrealcv/envs/wrappers/__init__.py)

</details>



This document covers the active object tracking environments in gym-unrealcv, which enable reinforcement learning agents to learn visual tracking behaviors in 3D simulated environments. These environments focus on camera control and movement coordination to maintain visual contact with moving targets.

For object searching and navigation tasks, see [Search Environments](#4.1). For robotic manipulation, see [Robot Arm Environments](#4.3).

## Environment Types and Hierarchy

The tracking environment system provides several specialized tracking scenarios, each implemented as distinct OpenAI Gym environments:

```mermaid
graph TB
    subgraph "Tracking Environment Types"
        Base["Tracking Base Class<br/>gym_unrealcv.envs.tracking.interaction.Tracking"]
        
        SingleTracker["Single Tracker Environments"]
        MultiCam["Multi-Camera Environments"]
        Specialized["Specialized Movement"]
        
        Base --> SingleTracker
        Base --> MultiCam  
        Base --> Specialized
        
        SingleTracker --> T1v1["UnrealCvTracking_1v1<br/>One tracker vs one target"]
        SingleTracker --> T1vN["UnrealCvTracking_1vn<br/>One tracker vs multiple targets"]
        SingleTracker --> TGeneral["UnrealCvTracking_general<br/>Configurable multi-agent"]
        
        MultiCam --> TMC["UnrealCvMultiCam<br/>Multi-camera coordination"]
        MultiCam --> TUMC["UnrealCvMC<br/>Legacy multi-camera"]
        
        Specialized --> TRandom["UnrealCvTracking_random<br/>Random target movement"]
        Specialized --> TSpline["UnrealCvTracking_spline<br/>Spline-based paths"]
    end
    
    subgraph "Configuration Files"
        UrbanCity["UrbanCity.json<br/>Urban environment config"]
        Garage["Garage.json<br/>Parking lot config"] 
        Desert["DesertRuins.json<br/>Desert environment"]
        BrassGarden["BrassGardens.json<br/>Garden environment"]
    end
    
    TGeneral --> UrbanCity
    TGeneral --> Garage
    TGeneral --> Desert
    TGeneral --> BrassGarden
```

**Sources:** [gym_unrealcv/envs/unrealcv_tracking_1v1.py:20-25](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:24-34](), [gym_unrealcv/envs/unrealcv_tracking_general.py:23-32](), [gym_unrealcv/envs/unrealcv_MC.py:21-31](), [gym_unrealcv/envs/tracking/interaction.py:7-11]()

## Core Architecture and Communication Flow

The tracking environments use a layered architecture that extends the base navigation system with tracking-specific functionality:

```mermaid
graph TB
    subgraph "Environment Layer"
        Env1v1["UnrealCvTracking_1v1"]
        Env1vN["UnrealCvTracking_1vn"] 
        EnvGeneral["UnrealCvTracking_general"]
        EnvMC["UnrealCvMultiCam"]
    end
    
    subgraph "Interaction Layer"
        TrackingClass["Tracking Class<br/>tracking.interaction.Tracking"]
        NavClass["Navigation Class<br/>navigation.interaction.Navigation"]
        UnrealCVBasic["UnrealCv Basic<br/>utils.unrealcv_basic.UnrealCv"]
    end
    
    subgraph "Communication Methods"
        SetMove["set_move()<br/>set_move_batch()"]
        GetPose["get_pose_img_batch()<br/>get_obj_pose()"]
        SetAppearance["set_appearance()<br/>random_character()"]
        CamControl["set_rotation()<br/>adjust_fov()"]
    end
    
    subgraph "Unreal Engine Integration"
        UnrealCV["UnrealCV Plugin"]
        Characters["Character Blueprints<br/>Target_C, targetbp"]
        Cameras["Camera Systems<br/>cam_id arrays"]
    end
    
    Env1v1 --> TrackingClass
    Env1vN --> TrackingClass
    EnvGeneral --> TrackingClass
    EnvMC --> TrackingClass
    
    TrackingClass --> NavClass
    NavClass --> UnrealCVBasic
    
    TrackingClass --> SetMove
    TrackingClass --> GetPose
    TrackingClass --> SetAppearance
    TrackingClass --> CamControl
    
    SetMove --> UnrealCV
    GetPose --> UnrealCV
    SetAppearance --> UnrealCV
    CamControl --> UnrealCV
    
    UnrealCV --> Characters
    UnrealCV --> Cameras
```

**Sources:** [gym_unrealcv/envs/tracking/interaction.py:1-11](), [gym_unrealcv/envs/navigation/interaction.py:9-12](), [gym_unrealcv/envs/utils/unrealcv_basic.py:12-23](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:90-92]()

## Configuration System

Tracking environments use JSON configuration files that define agent behaviors, environment settings, and reward parameters:

| Configuration Section | Purpose | Key Parameters |
|----------------------|---------|----------------|
| `agents` | Define agent types and actions | `discrete_action`, `continuous_action`, `cam_id`, `relative_location` |
| `rewards` | Tracking reward parameters | `exp_distance`, `max_distance`, `max_direction` |
| `env` | Environment objects and lighting | `objects`, `backgrounds`, `lights` |
| `safe_start` | Initial spawn positions | Array of `[x, y, z]` coordinates |
| `reset_area` | Valid movement boundaries | `[x_min, x_max, y_min, y_max, z_min, z_max]` |

Example agent configuration from UrbanCity environment:
```json
"agents": {
    "player": {
        "internal_nav": false,
        "cam_id": [1, 2],
        "discrete_action": [
            [0, 100], [0, -100], [15, 50], [-15, 50]
        ],
        "relative_location": [30, 0, 60],
        "relative_rotation": [0, -15, 0]
    }
}
```

**Sources:** [gym_unrealcv/envs/setting/tracking/general/UrbanCity.json:24-46](), [gym_unrealcv/envs/setting/tracking/general/Garage.json:24-46](), [gym_unrealcv/envs/unrealcv_tracking_general.py:39-50]()

## Action and Observation Spaces

### Action Spaces

Tracking environments support both discrete and continuous action spaces:

| Environment | Action Type | Action Format | Description |
|-------------|-------------|---------------|-------------|
| `UnrealCvTracking_1v1` | Discrete/Continuous | `[tracker_action, target_action]` | Two-agent control |
| `UnrealCvTracking_1vn` | Discrete/Continuous | `[action_agent0, action_agent1, ...]` | Multi-agent array |
| `UnrealCvMultiCam` | Discrete/Continuous | `[cam0_rotation, cam1_rotation, ...]` | Camera rotation controls |

**Discrete Actions** typically include movement primitives:
- `[velocity, angle]` pairs for character movement
- `[delta_yaw, delta_pitch]` for camera rotation
- `[delta_yaw, delta_pitch, zoom]` for camera with zoom control

**Sources:** [gym_unrealcv/envs/unrealcv_tracking_1v1.py:66-76](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:94-105](), [gym_unrealcv/envs/unrealcv_MC.py:128-137]()

### Observation Spaces

The observation system supports multiple modalities:

```mermaid
graph LR
    subgraph "Observation Types"
        Color["'Color'<br/>RGB Images"]
        Depth["'Depth'<br/>Depth Maps"] 
        RGBD["'Rgbd'<br/>Combined RGB+Depth"]
        Mask["'Mask'<br/>Object Segmentation"]
        Pose["'Pose'<br/>Position/Rotation"]
    end
    
    subgraph "Processing Methods"
        GetObs["get_observation()"]
        GetStates["get_states()"]
        PrepareObs["prepare_observation()"]
    end
    
    subgraph "Data Sources"
        CamBatch["get_pose_img_batch()"]
        ReadImage["read_image()"]
        GetPoseBatch["get_obj_pose()"]
    end
    
    Color --> GetObs
    Depth --> GetObs
    RGBD --> GetObs
    Mask --> GetObs
    Pose --> GetStates
    
    GetObs --> CamBatch
    GetStates --> GetPoseBatch
    PrepareObs --> ReadImage
```

**Sources:** [gym_unrealcv/envs/unrealcv_tracking_1vn.py:495-507](), [gym_unrealcv/envs/unrealcv_tracking_general.py:319-329](), [gym_unrealcv/envs/navigation/interaction.py:26-44]()

## Target Behavior and Movement

Tracking environments implement various target movement patterns through baseline agents:

### Movement Types

| Movement Type | Class | Description | Configuration |
|---------------|-------|-------------|---------------|
| Random | `RandomAgent` | Random velocity/angle actions | Used with `'Ram'` target type |
| Goal Navigation | `GoalNavAgent` | Navigation to sampled goals | Used with `'Nav'` target type |
| Internal AI | Blueprint AI | Unreal Engine native AI | Used with `'Internal'` target type |

### Character Control Methods

The `Tracking` class provides character control through UnrealCV commands:

```python
# Movement control
self.unrealcv.set_move(target, angle, velocity)
self.unrealcv.set_move_batch(objects_list, actions_list)

# Appearance randomization  
self.unrealcv.set_appearance(target, appearance_id, is_spline)
self.unrealcv.random_character(target)

# Physics and navigation
self.unrealcv.set_phy(obj, physics_enabled)
self.unrealcv.start_walking(target)
```

**Sources:** [gym_unrealcv/envs/tracking/interaction.py:37-77](), [gym_unrealcv/envs/tracking/interaction.py:149-165](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:129-133]()

## Reward Systems and Metrics

### Distance-Based Rewards

The primary reward mechanism uses relative distance and viewing angle between tracker and target:

```python
def reward_distance(self, dis2target_now, direction_error, dis_exp=None):
    direction_error = abs(direction_error)/self.angle_half
    e_dis_relative = abs(dis_exp - dis2target_now) / dis_exp
    reward = 1 - direction_error - e_dis_relative
    return max(reward, -1)
```

### Multi-Agent Metrics

Complex tracking scenarios compute relational metrics between all agents:

| Metric | Purpose | Calculation |
|--------|---------|-------------|
| `collision` | Detect agent collisions | Distance < 100 and angle < 45° |
| `target_viewed` | Target visibility | Target in tracker's field of view |
| `d_in` | Distractor count | Number of distractors visible to tracker |
| `mislead` | Tracker misdirection | Tracker following wrong target |

**Sources:** [gym_unrealcv/envs/tracking/reward.py:19-33](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:520-551](), [gym_unrealcv/envs/unrealcv_tracking_general.py:345-377]()

## Environment Lifecycle

### Reset Process

The reset sequence ensures proper initialization of agents and environment state:

1. **Agent Positioning**: Place target at safe start location
2. **Environment Augmentation**: Randomize appearance, lighting, textures based on `reset_type`
3. **Tracker Initialization**: Position tracker at expected distance from target
4. **Camera Setup**: Configure camera poses and field of view
5. **State Collection**: Gather initial observations and pose data

### Step Execution

Each environment step coordinates multiple agents:

1. **Action Processing**: Convert actions to movement commands
2. **Agent Updates**: Execute movements via `set_move_batch()`
3. **State Collection**: Batch collection of poses and images
4. **Reward Calculation**: Compute tracking quality metrics
5. **Termination Check**: Evaluate done conditions

**Sources:** [gym_unrealcv/envs/unrealcv_tracking_1vn.py:281-447](), [gym_unrealcv/envs/unrealcv_tracking_general.py:183-281](), [gym_unrealcv/envs/unrealcv_tracking_1vn.py:147-279]()

---

# Page: Robot Arm Environments

# Robot Arm Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_unrealcv/envs/robotarm/interaction.py](gym_unrealcv/envs/robotarm/interaction.py)

</details>



Robot Arm environments provide reinforcement learning tasks focused on robotic manipulation and reaching behaviors using a simulated robotic arm within Unreal Engine. These environments enable agents to learn precise pose control, collision avoidance, and multi-modal sensing for robotic manipulation tasks.

This document covers the robotic arm manipulation environments, including pose control mechanisms, collision detection systems, and multi-modal observation capabilities. For object searching tasks, see [4.1](#4.1). For active tracking environments, see [4.2](#4.2).

## Robot Arm Architecture Overview

The robot arm system is built around the `Robotarm` class which extends the core UnrealCV communication framework to provide specialized robotic manipulation capabilities.

```mermaid
graph TB
    subgraph "Robot Arm Environment Structure"
        Robotarm["Robotarm Class<br/>interaction.py"]
        UnrealCv["UnrealCv Base Class<br/>unrealcv_basic.py"]
        GymEnv["OpenAI Gym Environment<br/>UnrealCvRobotArm_reach"]
    end
    
    subgraph "Core Components"
        ArmState["arm dict<br/>pose, state, grip, high, low"]
        MsgBuffer["msgs_buffer<br/>collision messages"]
        Targets["targets list<br/>manipulation objects"]
        ColorDict["color_dict<br/>object identification"]
    end
    
    subgraph "Control Methods"
        SetPose["set_arm_pose()<br/>direct pose control"]
        MoveArm["move_arm()<br/>incremental movement"]
        GetPose["get_arm_pose()<br/>current position"]
        GetTip["get_tip_pose()<br/>end effector position"]
    end
    
    subgraph "Observation System"
        DefineObs["define_observation()<br/>space definition"]
        GetObs["get_observation()<br/>state retrieval"]
        ObsTypes["Color, Depth, Rgbd, Pose"]
    end
    
    subgraph "Safety System"
        CheckCol["check_collision()<br/>collision detection"]
        MsgHandler["message_handler()<br/>event processing"]
        ReadMsg["read_message()<br/>message retrieval"]
    end
    
    GymEnv --> Robotarm
    Robotarm --> UnrealCv
    
    Robotarm --> ArmState
    Robotarm --> MsgBuffer
    Robotarm --> Targets
    Robotarm --> ColorDict
    
    Robotarm --> SetPose
    Robotarm --> MoveArm
    Robotarm --> GetPose
    Robotarm --> GetTip
    
    Robotarm --> DefineObs
    Robotarm --> GetObs
    DefineObs --> ObsTypes
    GetObs --> ObsTypes
    
    Robotarm --> CheckCol
    Robotarm --> MsgHandler
    Robotarm --> ReadMsg
```

Sources: [gym_unrealcv/envs/robotarm/interaction.py:1-139]()

## Pose Control System

The robot arm uses a 5-dimensional pose representation with configurable joint limits and multiple control modes.

### Arm State Representation

The arm state is managed through a dictionary structure containing pose information, joint limits, and gripper state:

| Component | Description | Dimensions |
|-----------|-------------|------------|
| `pose` | Joint angles/positions | 5D numpy array |
| `state` | Extended state information | 8D numpy array |
| `grip` | End effector position | 3D numpy array |
| `high` | Upper joint limits | 5D numpy array |
| `low` | Lower joint limits | 5D numpy array |

```mermaid
graph TB
    subgraph "Pose Control Flow"
        Action["action<br/>joint increments"]
        CurrentPose["arm['pose']<br/>current joint state"]
        PoseTmp["pose_tmp<br/>proposed new pose"]
        Limits["high/low bounds<br/>joint limits"]
        FinalPose["final_pose<br/>clamped to limits"]
    end
    
    subgraph "Control Modes"
        OldMode["'old' mode<br/>vbp armBP setpos"]
        NewMode["'new' mode<br/>vset /arm/RobotArmActor_1/pose"]
        MoveMode["'move' mode<br/>vset /arm/RobotArmActor_1/moveto"]
    end
    
    subgraph "Limit Checking"
        OutMax["out_max<br/>exceeds upper limits"]
        OutMin["out_min<br/>exceeds lower limits"]
        LimitFlag["limit flag<br/>boundary violation"]
    end
    
    Action --> PoseTmp
    CurrentPose --> PoseTmp
    PoseTmp --> OutMax
    PoseTmp --> OutMin
    Limits --> OutMax
    Limits --> OutMin
    
    OutMax --> LimitFlag
    OutMin --> LimitFlag
    OutMax --> FinalPose
    OutMin --> FinalPose
    PoseTmp --> FinalPose
    
    FinalPose --> OldMode
    FinalPose --> NewMode
    FinalPose --> MoveMode
```

Sources: [gym_unrealcv/envs/robotarm/interaction.py:10-16](), [gym_unrealcv/envs/robotarm/interaction.py:50-68]()

### Joint Limit Enforcement

The `move_arm()` method implements safety constraints by clamping joint movements within predefined ranges:

- **Boundary Detection**: Checks if proposed pose exceeds `high` or `low` limits
- **Pose Clamping**: Uses boolean array operations to constrain joints to valid ranges
- **Limit Reporting**: Returns limit violation status for reward calculation

Sources: [gym_unrealcv/envs/robotarm/interaction.py:50-68]()

## Multi-Modal Observation System

The robot arm environment supports four distinct observation types, each providing different sensory modalities for learning.

### Observation Types

```mermaid
graph TB
    subgraph "Observation Types"
        ColorObs["Color Observation<br/>RGB camera image"]
        DepthObs["Depth Observation<br/>distance measurements"]
        RgbdObs["RGBD Observation<br/>combined RGB + depth"]
        PoseObs["Pose Observation<br/>joint + target positions"]
    end
    
    subgraph "Data Sources"
        Camera["Camera System<br/>read_image(), read_depth()"]
        ArmJoints["Arm Joints<br/>arm['pose']"]
        TargetPos["Target Position<br/>target_pose"]
        ActionVec["Action Vector<br/>previous action"]
    end
    
    subgraph "Space Definitions"
        ColorSpace["Box(0, 255, shape)<br/>uint8 RGB values"]
        DepthSpace["Box(0, 100, shape)<br/>float16 distances"]
        RgbdSpace["Box(low, high, shape)<br/>float16 combined"]
        PoseSpace["Box(low, high)<br/>pose + target + action"]
    end
    
    ColorObs --> Camera
    DepthObs --> Camera
    RgbdObs --> Camera
    
    PoseObs --> ArmJoints
    PoseObs --> TargetPos
    PoseObs --> ActionVec
    
    ColorObs --> ColorSpace
    DepthObs --> DepthSpace
    RgbdObs --> RgbdSpace
    PoseObs --> PoseSpace
```

Sources: [gym_unrealcv/envs/robotarm/interaction.py:99-116](), [gym_unrealcv/envs/robotarm/interaction.py:118-130]()

### Observation Space Configuration

The `define_observation()` method creates appropriate Gym spaces based on observation type:

| Observation Type | Space Range | Data Type | Dimensions |
|------------------|-------------|-----------|------------|
| `Color` | [0, 255] | `uint8` | Height × Width × 3 |
| `Depth` | [0, 100] | `float16` | Height × Width × 1 |
| `Rgbd` | Mixed ranges | `float16` | Height × Width × 4 |
| `Pose` | Joint/goal ranges | `float32` | Joint + Target + Action dims |

The pose observation concatenates three components: current arm pose, target position, and previous action vector.

Sources: [gym_unrealcv/envs/robotarm/interaction.py:112-115](), [gym_unrealcv/envs/robotarm/interaction.py:127-129]()

## Collision Detection and Safety

The robot arm environment implements collision detection and message handling for safe operation and reward calculation.

### Collision Monitoring

```mermaid
graph TB
    subgraph "Collision System"
        CheckCol["check_collision()<br/>query collision state"]
        UnrealQuery["vget /arm/RobotArmActor_1/query collision<br/>UnrealCV command"]
        CollisionResult["true/false<br/>collision status"]
    end
    
    subgraph "Message System"
        MsgHandler["message_handler()<br/>event processing"]
        MsgBuffer["msgs_buffer list<br/>collision events"]
        ReadMsg["read_message()<br/>retrieve events"]
        EmptyBuffer["empty_msgs_buffer()<br/>clear events"]
    end
    
    subgraph "Safety Integration"
        RewardCalc["Reward Calculation<br/>collision penalties"]
        EpisodeEnd["Episode Termination<br/>safety violations"]
        StateUpdate["State Updates<br/>limit violations"]
    end
    
    CheckCol --> UnrealQuery
    UnrealQuery --> CollisionResult
    
    MsgHandler --> MsgBuffer
    MsgBuffer --> ReadMsg
    ReadMsg --> EmptyBuffer
    
    CollisionResult --> RewardCalc
    MsgBuffer --> RewardCalc
    CollisionResult --> EpisodeEnd
    CollisionResult --> StateUpdate
```

Sources: [gym_unrealcv/envs/robotarm/interaction.py:132-138](), [gym_unrealcv/envs/robotarm/interaction.py:27-37]()

### Message Handling Pipeline

The environment implements an event-driven message system for processing collision and state events:

1. **Event Reception**: `message_handler()` receives collision events from Unreal Engine
2. **Buffer Management**: Events are stored in `msgs_buffer` for batch processing
3. **Event Retrieval**: `read_message()` returns accumulated events and clears buffer
4. **Safety Response**: Collision events trigger reward penalties and potential episode termination

Sources: [gym_unrealcv/envs/robotarm/interaction.py:27-37]()

## Communication with Unreal Engine

The robot arm environment uses multiple UnrealCV command protocols to interface with the Unreal Engine simulation.

### Command Interface Mapping

| Functionality | Command Pattern | Parameters |
|---------------|-----------------|------------|
| Set Pose (Old) | `vbp armBP setpos {grip} {M3} {M2} {M1} {M0}` | Reversed joint order |
| Set Pose (New) | `vset /arm/RobotArmActor_1/pose {M0} {M1} {M2} {M3} {grip}` | Direct joint order |
| Move To | `vset /arm/RobotArmActor_1/moveto {M0} {M1} {M2} {M3} {grip}` | Smooth movement |
| Get Pose (Old) | `vbp armBP getpos` | Blueprint interface |
| Get Pose (New) | `vget /arm/RobotArmActor_1/pose` | Direct actor query |
| Get Tip Pose | `vget /arm/RobotArmActor_1/tip_pose` | End effector position |
| Check Collision | `vget /arm/RobotArmActor_1/query collision` | Safety monitoring |

The system supports legacy (`'old'`) and modern (`'new'`, `'move'`) command interfaces, allowing compatibility with different Unreal Engine setups.

Sources: [gym_unrealcv/envs/robotarm/interaction.py:39-48](), [gym_unrealcv/envs/robotarm/interaction.py:70-87](), [gym_unrealcv/envs/robotarm/interaction.py:89-97](), [gym_unrealcv/envs/robotarm/interaction.py:132-138]()

---

# Page: Training Examples

# Training Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ddpg/constants.py](example/ddpg/constants.py)
- [example/ddpg/run.py](example/ddpg/run.py)
- [example/dqn/constants.py](example/dqn/constants.py)
- [example/dqn/dqn.py](example/dqn/dqn.py)
- [example/dqn/run.py](example/dqn/run.py)
- [example/random/random_agent.py](example/random/random_agent.py)
- [example/random/random_agent_multi.py](example/random/random_agent_multi.py)
- [example/utils/preprocessing.py](example/utils/preprocessing.py)

</details>



This document provides an overview of the training examples and baseline agents available in gym-unrealcv. These examples demonstrate how to implement reinforcement learning algorithms with the provided environments and serve as starting points for custom training implementations.

For detailed implementation guides of specific algorithms, see [DQN Training Example](#5.1), [DDPG Training Example](#5.2), and [Baseline Agents and Testing](#5.3).

## Available Training Examples

The gym-unrealcv repository includes several categories of training examples designed to demonstrate different reinforcement learning approaches:

| Example Type | Implementation | Environment Compatibility | Key Features |
|--------------|----------------|---------------------------|--------------|
| Random Agents | `RandomAgent` class | All environments | Baseline performance, environment testing |
| DQN Training | Deep Q-Network | Discrete action spaces | Experience replay, target networks, epsilon-greedy |
| DDPG Training | Deep Deterministic Policy Gradient | Continuous action spaces | Actor-critic, continuous control |
| Multi-Agent | Multi-agent random | Multi-agent environments | Coordinated agent control |

## Training Pipeline Architecture

The training examples follow a consistent architecture that integrates with the gym-unrealcv environment system:

```mermaid
graph TB
    subgraph "Configuration Layer"
        CONSTANTS["constants.py<br/>Hyperparameters & Settings"]
        ENV_SETTINGS["Environment Configuration<br/>JSON Settings"]
    end
    
    subgraph "Training Loop"
        MAIN_SCRIPT["run.py<br/>Main Training Script"]
        AGENT_CLASS["Agent Implementation<br/>DQN/DDPG/RandomAgent"]
        MEMORY["Experience Buffer<br/>Memory Management"]
    end
    
    subgraph "Environment Integration"
        GYM_ENV["gym.make(ENV_NAME)<br/>Environment Instance"]
        WRAPPERS["Environment Wrappers<br/>Monitor, Preprocessing"]
        UNREALCV["UnrealCV Communication<br/>Simulation Backend"]
    end
    
    subgraph "Data Processing"
        PREPROCESSING["preprocessing.py<br/>Image Processing"]
        OBSERVATION["Observation Processing<br/>Resize, Grayscale, Normalize"]
        STATE_STACK["State Stacking<br/>Temporal Information"]
    end
    
    subgraph "Model Management"
        NETWORKS["Neural Networks<br/>Q-Network, Actor, Critic"]
        CHECKPOINTS["Model Persistence<br/>Weights, Parameters"]
        LOGGING["Training Metrics<br/>Rewards, Loss, Performance"]
    end
    
    CONSTANTS --> MAIN_SCRIPT
    ENV_SETTINGS --> GYM_ENV
    MAIN_SCRIPT --> AGENT_CLASS
    MAIN_SCRIPT --> GYM_ENV
    
    GYM_ENV --> WRAPPERS
    WRAPPERS --> UNREALCV
    
    AGENT_CLASS --> MEMORY
    AGENT_CLASS --> NETWORKS
    
    GYM_ENV --> PREPROCESSING
    PREPROCESSING --> OBSERVATION
    OBSERVATION --> STATE_STACK
    STATE_STACK --> AGENT_CLASS
    
    AGENT_CLASS --> CHECKPOINTS
    MAIN_SCRIPT --> LOGGING
```

Sources: [example/dqn/run.py:1-155](), [example/ddpg/run.py:1-142](), [example/random/random_agent.py:1-56]()

## Example Organization and Structure

The training examples are organized in a hierarchical structure that separates algorithm implementations, utilities, and configuration:

```mermaid
graph TB
    subgraph "Algorithm Implementations"
        DQN_DIR["example/dqn/<br/>Deep Q-Network"]
        DDPG_DIR["example/ddpg/<br/>DDPG Implementation"]
        RANDOM_DIR["example/random/<br/>Baseline Agents"]
    end
    
    subgraph "DQN Components"
        DQN_RUN["run.py<br/>Training Loop"]
        DQN_AGENT["dqn.py<br/>DeepQ Class"]
        DQN_CONST["constants.py<br/>DQN Hyperparameters"]
    end
    
    subgraph "DDPG Components"
        DDPG_RUN["run.py<br/>Training Loop"]
        DDPG_CONST["constants.py<br/>DDPG Hyperparameters"]
    end
    
    subgraph "Random Agent Components"
        RANDOM_SINGLE["random_agent.py<br/>Single Agent"]
        RANDOM_MULTI["random_agent_multi.py<br/>Multi-Agent"]
    end
    
    subgraph "Shared Utilities"
        UTILS["example/utils/<br/>Shared Components"]
        PREPROCESSING["preprocessing.py<br/>Image Processing"]
        MEMORY["memory.py<br/>Experience Replay"]
        IO_UTIL["io_util.py<br/>Logging & I/O"]
    end
    
    DQN_DIR --> DQN_RUN
    DQN_DIR --> DQN_AGENT
    DQN_DIR --> DQN_CONST
    
    DDPG_DIR --> DDPG_RUN
    DDPG_DIR --> DDPG_CONST
    
    RANDOM_DIR --> RANDOM_SINGLE
    RANDOM_DIR --> RANDOM_MULTI
    
    DQN_RUN --> UTILS
    DDPG_RUN --> UTILS
    
    UTILS --> PREPROCESSING
    UTILS --> MEMORY
    UTILS --> IO_UTIL
```

Sources: [example/dqn/run.py:1-9](), [example/ddpg/run.py:1-11](), [example/random/random_agent.py:1-7](), [example/utils/preprocessing.py:1-57]()

## Configuration System

Training examples use a standardized configuration system through `constants.py` files that define hyperparameters, paths, and training settings:

### Core Configuration Parameters

| Parameter Category | DQN Example | DDPG Example | Purpose |
|-------------------|-------------|--------------|---------|
| Environment | `ENV_NAME` | `ENV_NAME` | Target environment identifier |
| Training Control | `TRAIN`, `CONTINUE` | `TRAIN`, `CONTINUE` | Training mode and resumption |
| Network Architecture | `INPUT_SIZE`, `BATCH_SIZE` | `INPUT_SIZE`, `BATCH_SIZE` | Model dimensions |
| Learning Parameters | `LEARNING_RATE`, `GAMMA` | `LEARNINGRATE_ACTOR`, `LEARNINGRATE_CRITIC` | Optimization settings |
| Exploration | `INITIAL_EPSILON`, `FINAL_EPSILON` | `INITIAL_EPSILON`, `FINAL_EPSILON` | Exploration strategy |
| Memory Management | `MEMORY_SIZE`, `LEARN_START_STEP` | `MEMORY_SIZE`, `LEARN_START_STEP` | Experience replay settings |

### File Path Configuration

Both DQN and DDPG examples use consistent directory structures for model persistence and logging:

- `MODEL_DIR`: Neural network weight storage
- `PARAM_DIR`: Training parameter snapshots  
- `MONITOR_DIR`: OpenAI Gym monitoring data
- `TRA_DIR`: Trajectory data for analysis

Sources: [example/dqn/constants.py:1-37](), [example/ddpg/constants.py:1-42]()

## Data Preprocessing Pipeline

The training examples implement a standardized preprocessing pipeline through the `preprocessing.py` module:

```mermaid
graph LR
    subgraph "Input Processing"
        RAW_OBS["Raw Observation<br/>High-Resolution RGB"]
        RESIZE["cv2.resize()<br/>Target Size (84x84)"]
        GRAYSCALE["cv2.cvtColor()<br/>RGB to Grayscale"]
    end
    
    subgraph "Normalization"
        NORMALIZE["Pixel Normalization<br/>/255.0 or Range Scaling"]
        STACK["Temporal Stacking<br/>Multiple Frames"]
    end
    
    subgraph "Output Format"
        TENSOR_FORMAT["Tensor Formatting<br/>Channel Ordering"]
        BATCH_DIM["Batch Dimension<br/>Network Input Shape"]
    end
    
    RAW_OBS --> RESIZE
    RESIZE --> GRAYSCALE
    GRAYSCALE --> NORMALIZE
    NORMALIZE --> STACK
    STACK --> TENSOR_FORMAT
    TENSOR_FORMAT --> BATCH_DIM
```

### Preprocessing Class Interface

The `preprocessor` class provides standardized image processing with configurable parameters:

- **Initialization**: `preprocessor(observation_space, length=3, size=(84,84))`
- **Processing**: `process_gray(image, reset=False)` for temporal frame stacking
- **Channel Handling**: Automatic Keras backend compatibility (`tf` vs `th` ordering)

Sources: [example/utils/preprocessing.py:5-57](), [example/dqn/run.py:27-28](), [example/ddpg/run.py:26-26]()

## Random Agent Baseline

The random agent implementations provide baseline performance metrics and environment validation:

### Single Agent Implementation

The `RandomAgent` class implements the simplest possible agent for testing and baseline comparison:

```python
# Core interface from random_agent.py
class RandomAgent(object):
    def __init__(self, action_space):
        self.action_space = action_space
    
    def act(self, observation, reward, done):
        return self.action_space.sample()
```

### Multi-Agent Extension  

The multi-agent random example demonstrates coordination between multiple agents in environments that support multi-agent scenarios:

- **Agent Management**: Creates multiple `RandomAgent` instances per environment
- **Action Coordination**: Collects actions from all agents before environment step
- **Reward Tracking**: Maintains separate reward tracking per agent

Sources: [example/random/random_agent.py:8-14](), [example/random/random_agent_multi.py:10-17](), [example/random/random_agent_multi.py:50-57]()

## Getting Started with Training Examples

### Basic Usage Pattern

1. **Environment Selection**: Choose appropriate environment in `constants.py`
2. **Hyperparameter Configuration**: Adjust learning parameters for your task
3. **Training Execution**: Run the main training script
4. **Model Persistence**: Automatic checkpointing and parameter saving
5. **Performance Monitoring**: Built-in logging and visualization support

### Command Line Interface

The random agent examples support command-line configuration:

```bash
# Single agent with rendering
python random_agent.py -e RobotArm-Discrete-v0 -r

# Multi-agent with wrappers
python random_agent_multi.py -e UnrealTrackingMPRoom-DiscreteColor-v2 \
    -t 10 -d 100 -m -r
```

### Integration with Environment Wrappers

Training examples demonstrate integration with the gym-unrealcv wrapper system:

- **Time Dilation**: `TimeDilationWrapper` for simulation speed control
- **Early Termination**: `EarlyDoneWrapper` for training efficiency  
- **Monitoring**: `DisplayWrapper` for visual debugging
- **Population Control**: `RandomPopulationWrapper` for dynamic environments

Sources: [example/random/random_agent_multi.py:32-39](), [example/dqn/run.py:45-45](), [example/ddpg/run.py:43-43]()

---

# Page: DQN Training Example

# DQN Training Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/dqn/constants.py](example/dqn/constants.py)
- [example/dqn/dqn.py](example/dqn/dqn.py)
- [example/dqn/run.py](example/dqn/run.py)
- [example/utils/preprocessing.py](example/utils/preprocessing.py)

</details>



This document provides a detailed walkthrough of the Deep Q-Network (DQN) training implementation in gym-unrealcv. It covers the neural network architecture, experience replay mechanism, training loop structure, and hyperparameter configuration for learning in visual reinforcement learning environments.

For information about other training algorithms, see [DDPG Training Example](#5.2). For environment-specific setup, see [Search Environments](#4.1).

## DQN Implementation Overview

The DQN training example demonstrates how to train a deep reinforcement learning agent using the Deep Q-Network algorithm on gym-unrealcv environments. The implementation follows the standard DQN approach with experience replay, target networks, and epsilon-greedy exploration.

```mermaid
graph TB
    subgraph "Training Script"
        RunPy["run.py<br/>Main Training Loop"]
        ConstantsPy["constants.py<br/>Hyperparameters"]
    end
    
    subgraph "DQN Algorithm"
        DeepQ["DeepQ Class<br/>dqn.py"]
        CreateModel["createModel()<br/>Neural Network"]
        FeedForward["feedforward()<br/>Action Selection"]
        LearnOnMiniBatch["learnOnMiniBatch()<br/>Training Step"]
        AddMemory["addMemory()<br/>Experience Storage"]
    end
    
    subgraph "Support Systems"
        Memory["memory.Memory<br/>Experience Replay Buffer"]
        Preprocessor["preprocessor<br/>Image Processing"]
        Monitor["gym.wrappers.Monitor<br/>Logging"]
    end
    
    subgraph "Environment Interface"
        GymEnv["gym.make(ENV_NAME)<br/>Environment Instance"]
        EnvStep["env.step(action)<br/>Environment Interaction"]
        EnvReset["env.reset()<br/>Episode Reset"]
    end
    
    RunPy --> DeepQ
    ConstantsPy --> RunPy
    DeepQ --> CreateModel
    DeepQ --> FeedForward
    DeepQ --> LearnOnMiniBatch
    DeepQ --> AddMemory
    
    RunPy --> Memory
    RunPy --> Preprocessor
    RunPy --> Monitor
    RunPy --> GymEnv
    
    GymEnv --> EnvStep
    GymEnv --> EnvReset
    
    FeedForward --> EnvStep
    EnvStep --> AddMemory
    AddMemory --> Memory
    Memory --> LearnOnMiniBatch
```

Sources: [example/dqn/run.py:1-155](), [example/dqn/dqn.py:1-194](), [example/dqn/constants.py:1-37]()

## Neural Network Architecture

The `DeepQ` class implements a convolutional neural network designed for processing visual observations from gym-unrealcv environments. The network architecture follows the DQN paper with modifications for the specific input dimensions.

### Network Structure

| Layer Type | Configuration | Output Shape |
|------------|---------------|--------------|
| Convolution2D | 32 filters, 8x8 kernel, ReLU | (batch, 32, 84, 84) |
| Convolution2D | 32 filters, 8x8 kernel, ReLU | (batch, 32, 84, 84) |
| MaxPooling2D | 2x2 pool size | (batch, 32, 42, 42) |
| Dropout | 0.25 rate | (batch, 32, 42, 42) |
| Convolution2D | 32 filters, 4x4 kernel, ReLU | (batch, 32, 42, 42) |
| Convolution2D | 32 filters, 4x4 kernel, ReLU | (batch, 32, 42, 42) |
| MaxPooling2D | 2x2 pool size | (batch, 32, 21, 21) |
| Dropout | 0.25 rate | (batch, 32, 21, 21) |
| Flatten | - | (batch, 14112) |
| Dense | 256 units, ReLU | (batch, 256) |
| Dropout | 0.25 rate | (batch, 256) |
| Dense | 256 units, ReLU | (batch, 256) |
| Dropout | 0.25 rate | (batch, 256) |
| Dense | OUTPUT_SIZE units, Linear | (batch, action_space) |

```mermaid
graph TB
    subgraph "DeepQ Class Structure"
        Init["__init__(outputs, memorySize, discountFactor, learningRate, img_rows, img_cols, img_channels, useTargetNetwork)"]
        InitNetworks["initNetworks()<br/>Initialize main and target models"]
        CreateModel["createModel()<br/>Build CNN architecture"]
        BackupNetwork["backupNetwork(model, backup)<br/>Copy weights between networks"]
        UpdateTargetNetwork["updateTargetNetwork()<br/>Sync target network"]
    end
    
    subgraph "Action Selection"
        GetQValues["getQValues(state)<br/>Forward pass prediction"]
        SelectAction["selectAction(qValues, explorationRate)<br/>Epsilon-greedy selection"]
        FeedForward["feedforward(observation, explorationRate)<br/>Main inference method"]
    end
    
    subgraph "Training Components" 
        AddMemoryMethod["addMemory(state, action, reward, newState, isFinal)<br/>Store experience"]
        LearnOnMiniBatchMethod["learnOnMiniBatch(miniBatchSize)<br/>Update Q-network"]
        SaveModel["saveModel(path)<br/>Persist trained weights"]
        LoadWeights["loadWeights(path)<br/>Restore trained weights"]
    end
    
    Init --> InitNetworks
    InitNetworks --> CreateModel
    CreateModel --> BackupNetwork
    BackupNetwork --> UpdateTargetNetwork
    
    GetQValues --> SelectAction
    SelectAction --> FeedForward
    
    AddMemoryMethod --> LearnOnMiniBatchMethod
    LearnOnMiniBatchMethod --> UpdateTargetNetwork
    LearnOnMiniBatchMethod --> SaveModel
    SaveModel --> LoadWeights
```

Sources: [example/dqn/dqn.py:58-93](), [example/dqn/dqn.py:25-51]()

## Training Loop Structure

The main training loop in `run.py` orchestrates environment interaction, experience collection, and network training. The loop alternates between exploration and evaluation phases based on the `TEST_INTERVAL_EPOCHS` parameter.

### Training Flow

```mermaid
graph TB
    subgraph "Initialization Phase"
        LoadEnv["env = gym.make(ENV_NAME)"]
        CreateAgent["Agent = dqn.DeepQ(...)"]
        SetupMonitor["env = wrappers.Monitor(...)"]
        InitPreprocessor["process_img = preprocessing.preprocessor(...)"]
    end
    
    subgraph "Episode Loop"
        EpisodeReset["obs = env.reset()"]
        ProcessObs["observation = process_img.process_gray(obs, reset=True)"]
        ExploreCheck["if EXPLORE == True"]
        ActionSelect["action = Agent.feedforward(observation, explorationRate)"]
        EnvStep["obs_new, reward, done, info = env.step(action)"]
        ProcessNewObs["newObservation = process_img.process_gray(obs_new)"]
        StoreExperience["Agent.addMemory(observation, action, reward, newObservation, done)"]
        LearnStep["Agent.learnOnMiniBatch(BATCH_SIZE)"]
        UpdateEpsilon["explorationRate -= decay"]
    end
    
    subgraph "Persistence"
        SaveWeights["Agent.saveModel(MODEL_DIR + '/dqn_ep' + str(epoch) + '.h5')"]
        SaveParams["json.dump(parameter_dictionary, outfile)"]
        BackupMonitor["copy_tree(MONITOR_DIR + 'tmp', MONITOR_DIR + str(epoch))"]
    end
    
    LoadEnv --> CreateAgent
    CreateAgent --> SetupMonitor
    SetupMonitor --> InitPreprocessor
    InitPreprocessor --> EpisodeReset
    
    EpisodeReset --> ProcessObs
    ProcessObs --> ExploreCheck
    ExploreCheck --> ActionSelect
    ActionSelect --> EnvStep
    EnvStep --> ProcessNewObs
    ProcessNewObs --> StoreExperience
    StoreExperience --> LearnStep
    LearnStep --> UpdateEpsilon
    
    UpdateEpsilon --> SaveWeights
    SaveWeights --> SaveParams
    SaveParams --> BackupMonitor
```

Sources: [example/dqn/run.py:74-149](), [example/dqn/run.py:12-46]()

## Experience Replay and Exploration

The DQN implementation uses experience replay to stabilize training and epsilon-greedy exploration to balance exploitation and exploration.

### Experience Replay Buffer

The `memory.Memory` class stores experiences as tuples of `(state, action, reward, next_state, done)`. The `learnOnMiniBatch` method samples random batches from this buffer to update the Q-network.

### Epsilon-Greedy Exploration Strategy

| Parameter | Value | Description |
|-----------|-------|-------------|
| `INITIAL_EPSILON` | 1.0 | Starting exploration rate |
| `FINAL_EPSILON` | 0.1 | Minimum exploration rate |
| `MAX_EXPLORE_STEPS` | 50,000 | Steps to decay epsilon |
| `LEARN_START_STEP` | 10,000 | Steps before learning begins |

The exploration rate decays linearly from `INITIAL_EPSILON` to `FINAL_EPSILON` over `MAX_EXPLORE_STEPS` training steps.

```mermaid
graph LR
    subgraph "Exploration Logic"
        RandomFloat["rand = random.random()"]
        EpsilonCheck["rand < explorationRate"]
        RandomAction["action = np.random.randint(0, output_size)"]
        GreedyAction["action = getMaxIndex(qValues)"]
    end
    
    subgraph "Epsilon Decay"
        CheckStep["stepCounter > LEARN_START_STEP"]
        CheckEpsilon["explorationRate > FINAL_EPSILON"]
        DecayEpsilon["explorationRate -= (INITIAL_EPSILON - FINAL_EPSILON) / MAX_EXPLORE_STEPS"]
    end
    
    RandomFloat --> EpsilonCheck
    EpsilonCheck -->|True| RandomAction
    EpsilonCheck -->|False| GreedyAction
    
    CheckStep --> CheckEpsilon
    CheckEpsilon --> DecayEpsilon
```

Sources: [example/dqn/dqn.py:123-129](), [example/dqn/run.py:105-107]()

## Configuration and Hyperparameters

The `constants.py` file centralizes all training hyperparameters and configuration options. Key parameters control network architecture, training schedule, and file paths.

### Core Training Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `ENV_NAME` | 'UnrealSearch-RealisticRoomDoor-DiscreteColor-v0' | Target environment |
| `MAX_EPOCHS` | 10,000 | Maximum training episodes |
| `MEMORY_SIZE` | 50,000 | Experience replay buffer size |
| `BATCH_SIZE` | 32 | Mini-batch size for training |
| `LEARNING_RATE` | 1e-3 | Adam optimizer learning rate |
| `GAMMA` | 0.95 | Discount factor for future rewards |
| `INPUT_SIZE` | 84 | Processed image dimensions (84x84) |
| `USE_TARGET_NETWORK` | True | Enable target network for stability |

### File Management Parameters

| Parameter | Default Value | Description |
|-----------|---------------|-------------|
| `MODEL_DIR` | 'log/model' | Directory for saved model weights |
| `MONITOR_DIR` | 'log/monitor/' | Directory for training logs |
| `PARAM_DIR` | 'log/param' | Directory for hyperparameter snapshots |
| `SAVE_INTERVAL_EPOCHS` | 500 | Episodes between model saves |

Sources: [example/dqn/constants.py:1-37]()

## Image Preprocessing Pipeline

The `preprocessor` class handles conversion of raw environment observations to network-ready inputs. The preprocessing chain resizes images, converts to grayscale, normalizes pixel values, and maintains a frame stack for temporal information.

### Preprocessing Steps

1. **Resize**: Scale images to `INPUT_SIZE` x `INPUT_SIZE` (84x84)
2. **Grayscale Conversion**: Convert RGB to single-channel grayscale
3. **Normalization**: Scale pixel values to [0, 1] range
4. **Frame Stacking**: Maintain sequence of recent frames for temporal context

```mermaid
graph LR
    subgraph "Preprocessing Pipeline"
        RawImage["Raw Environment Observation<br/>(H, W, 3)"]
        Resize["resize(image)<br/>cv2.resize to (84, 84)"]
        Grayscale["color2gray(image)<br/>cv2.cvtColor RGB2GRAY"]
        Normalize["Divide by 255.0<br/>Normalize to [0,1]"]
        FrameStack["Update frame stack<br/>Insert new, remove old"]
        Reshape["Reshape for Keras<br/>Handle TF/Theano ordering"]
    end
    
    RawImage --> Resize
    Resize --> Grayscale
    Grayscale --> Normalize
    Normalize --> FrameStack
    FrameStack --> Reshape
```

Sources: [example/utils/preprocessing.py:33-52](), [example/utils/preprocessing.py:15-31]()

## Model Persistence and Resumption

The training system supports saving and loading trained models, enabling interrupted training sessions to resume and model evaluation on previously trained weights.

### Save/Load Mechanism

- **Model Weights**: Saved as HDF5 files using Keras `model.save()`
- **Training Parameters**: Stored as JSON including `explorationRate`, `current_epoch`, `stepCounter`
- **Monitor Data**: OpenAI Gym monitoring files for episode statistics
- **Automatic Backup**: Creates timestamped copies at regular intervals

The `CONTINUE` flag in constants controls whether to start fresh training or resume from a checkpoint specified by `RESTART_EP`.

Sources: [example/dqn/run.py:49-72](), [example/dqn/dqn.py:172-181](), [example/dqn/run.py:132-145]()

---

# Page: DDPG Training Example

# DDPG Training Example

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/ddpg/ActorNetwork.py](example/ddpg/ActorNetwork.py)
- [example/ddpg/CriticNetwork.py](example/ddpg/CriticNetwork.py)
- [example/ddpg/OU.py](example/ddpg/OU.py)
- [example/ddpg/constants.py](example/ddpg/constants.py)
- [example/ddpg/ddpg.py](example/ddpg/ddpg.py)
- [example/ddpg/run.py](example/ddpg/run.py)

</details>



This document provides a comprehensive guide to the Deep Deterministic Policy Gradient (DDPG) training implementation included with gym-unrealcv. The DDPG example demonstrates how to train continuous control agents for visual navigation tasks using actor-critic methods with experience replay.

The implementation is specifically designed for continuous action environments and uses convolutional neural networks to process visual observations. For discrete action training examples, see [DQN Training Example](#5.1). For basic environment setup and configuration, see [Getting Started](#2).

## Overview and Architecture

The DDPG implementation follows the standard actor-critic architecture with target networks and experience replay. The system is designed to work with gym-unrealcv's continuous action environments, particularly search tasks where agents must navigate using visual input.

### DDPG System Architecture

```mermaid
graph TB
    subgraph "Training Loop"
        MAIN[run.py<br/>"Main Training Script"]
        ENV[gym_unrealcv<br/>"Environment Interface"]
        PREPROCESS[preprocessing<br/>"Image Processing"]
    end
    
    subgraph "DDPG Agent"
        DDPG_CLASS[DDPG<br/>"ddpg.py"]
        ACTOR[ActorNetwork<br/>"ActorNetwork.py"]
        CRITIC[CriticNetwork<br/>"CriticNetwork.py"]
        MEMORY[Memory<br/>"experience replay"]
    end
    
    subgraph "Neural Networks"
        ACTOR_MAIN[Actor Model<br/>"Policy Network"]
        ACTOR_TARGET[Actor Target<br/>"Target Policy"]
        CRITIC_MAIN[Critic Model<br/>"Q-Value Network"]
        CRITIC_TARGET[Critic Target<br/>"Target Q-Network"]
    end
    
    subgraph "Configuration"
        CONSTANTS[constants.py<br/>"Hyperparameters"]
        MONITOR[Monitor<br/>"Training Logs"]
        CHECKPOINTS[Model Saves<br/>"Weights & Parameters"]
    end
    
    MAIN --> ENV
    MAIN --> DDPG_CLASS
    MAIN --> PREPROCESS
    MAIN --> CONSTANTS
    
    DDPG_CLASS --> ACTOR
    DDPG_CLASS --> CRITIC
    DDPG_CLASS --> MEMORY
    
    ACTOR --> ACTOR_MAIN
    ACTOR --> ACTOR_TARGET
    CRITIC --> CRITIC_MAIN
    CRITIC --> CRITIC_TARGET
    
    MAIN --> MONITOR
    MAIN --> CHECKPOINTS
    
    ENV --> PREPROCESS
    PREPROCESS --> DDPG_CLASS
```

Sources: [example/ddpg/run.py:1-142](), [example/ddpg/ddpg.py:17-153](), [example/ddpg/constants.py:1-42]()

## Core Components

### DDPG Agent Class

The `DDPG` class serves as the central coordinator for the training process, managing both actor and critic networks along with experience replay memory.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| Actor Network | Policy function (state → action) | `predict()`, `train()`, `target_train()` |
| Critic Network | Q-value function (state, action → value) | `predict()`, `gradients()`, `target_train()` |
| Memory Buffer | Experience replay storage | `addMemory()`, `getMiniBatch()` |
| Target Networks | Stable learning targets | Soft updates with `TARGET_UPDATE_RATE` |

Sources: [example/ddpg/ddpg.py:17-56]()

### Actor Network Architecture

The actor network processes visual observations through convolutional layers and outputs continuous actions in the range [0,1].

```mermaid
graph TB
    subgraph "Actor Network Flow"
        INPUT[Input<br/>"84x84x3 Image"]
        CONV1[Conv2D<br/>"32 filters, 3x3"]
        CONV2[Conv2D<br/>"32 filters, 3x3"]
        POOL1[MaxPool2D<br/>"2x2"]
        CONV3[Conv2D<br/>"32 filters, 3x3"]
        CONV4[Conv2D<br/>"32 filters, 3x3"]
        POOL2[MaxPool2D<br/>"2x2"]
        FLATTEN[Flatten]
        DENSE1[Dense<br/>"512 units, ReLU"]
        DENSE2[Dense<br/>"256 units, ReLU"]
        OUTPUT[Dense<br/>"action_size, Sigmoid"]
    end
    
    INPUT --> CONV1
    CONV1 --> CONV2
    CONV2 --> POOL1
    POOL1 --> CONV3
    CONV3 --> CONV4
    CONV4 --> POOL2
    POOL2 --> FLATTEN
    FLATTEN --> DENSE1
    DENSE1 --> DENSE2
    DENSE2 --> OUTPUT
```

Sources: [example/ddpg/ActorNetwork.py:43-62]()

### Critic Network Architecture

The critic network takes both state and action as inputs, merging them after initial processing to estimate Q-values.

```mermaid
graph TB
    subgraph "Critic Network Flow"
        STATE_INPUT[State Input<br/>"84x84x3 Image"]
        ACTION_INPUT[Action Input<br/>"Continuous Actions"]
        
        STATE_CONV1[Conv2D<br/>"32 filters, 3x3"]
        STATE_CONV2[Conv2D<br/>"32 filters, 3x3"]
        STATE_POOL1[MaxPool2D<br/>"2x2"]
        STATE_CONV3[Conv2D<br/>"32 filters, 3x3"]
        STATE_CONV4[Conv2D<br/>"32 filters, 3x3"]
        STATE_POOL2[MaxPool2D<br/>"2x2"]
        STATE_FLATTEN[Flatten]
        STATE_DENSE[Dense<br/>"512 units, ReLU"]
        
        ACTION_DENSE[Dense<br/>"512 units, Linear"]
        
        MERGE[Merge<br/>"Sum"]
        DENSE_FINAL[Dense<br/>"256 units, ReLU"]
        OUTPUT[Dense<br/>"action_size, Linear"]
    end
    
    STATE_INPUT --> STATE_CONV1
    STATE_CONV1 --> STATE_CONV2
    STATE_CONV2 --> STATE_POOL1
    STATE_POOL1 --> STATE_CONV3
    STATE_CONV3 --> STATE_CONV4
    STATE_CONV4 --> STATE_POOL2
    STATE_POOL2 --> STATE_FLATTEN
    STATE_FLATTEN --> STATE_DENSE
    
    ACTION_INPUT --> ACTION_DENSE
    
    STATE_DENSE --> MERGE
    ACTION_DENSE --> MERGE
    MERGE --> DENSE_FINAL
    DENSE_FINAL --> OUTPUT
```

Sources: [example/ddpg/CriticNetwork.py:41-62]()

## Training Process

### Training Loop Structure

The training process follows a standard reinforcement learning loop with DDPG-specific components for continuous action spaces.

```mermaid
graph TB
    subgraph "Episode Loop"
        RESET[env.reset<br/>"Initialize Episode"]
        PREPROCESS_OBS[process_img.process_gray<br/>"Process Observation"]
        
        subgraph "Step Loop"
            PREDICT[actor.model.predict<br/>"Get Action"]
            ADD_NOISE[Action_Noise<br/>"Exploration Noise"]
            SCALE_ACTION[Scale to Action Space<br/>"ACTION_LOW to ACTION_HIGH"]
            ENV_STEP[env.step<br/>"Execute Action"]
            PROCESS_NEW[process_img.process_gray<br/>"Process New State"]
            ADD_MEMORY[addMemory<br/>"Store Experience"]
            LEARN_CHECK{stepCounter >= LEARN_START_STEP}
            MINI_BATCH[learnOnMiniBatch<br/>"Update Networks"]
            UPDATE_EXPLORATION[Update explorationRate<br/>"Decay Noise"]
        end
        
        EPISODE_END{done}
        SAVE_CHECK{epoch % SAVE_INTERVAL}
        SAVE_MODEL[saveModel<br/>"Save Networks & Parameters"]
    end
    
    RESET --> PREPROCESS_OBS
    PREPROCESS_OBS --> PREDICT
    PREDICT --> ADD_NOISE
    ADD_NOISE --> SCALE_ACTION
    SCALE_ACTION --> ENV_STEP
    ENV_STEP --> PROCESS_NEW
    PROCESS_NEW --> ADD_MEMORY
    ADD_MEMORY --> LEARN_CHECK
    LEARN_CHECK -->|Yes| MINI_BATCH
    LEARN_CHECK -->|No| PREDICT
    MINI_BATCH --> UPDATE_EXPLORATION
    UPDATE_EXPLORATION --> EPISODE_END
    EPISODE_END -->|No| PREDICT
    EPISODE_END -->|Yes| SAVE_CHECK
    SAVE_CHECK -->|Yes| SAVE_MODEL
    SAVE_CHECK -->|No| RESET
    SAVE_MODEL --> RESET
```

Sources: [example/ddpg/run.py:63-137]()

### Learning Algorithm

The DDPG learning process updates both actor and critic networks using experience replay and target networks.

| Step | Process | Implementation |
|------|---------|----------------|
| Sample | Get mini-batch from memory | `memory.getMiniBatch(BATCH_SIZE)` |
| Target Actions | Generate actions for next states | `actor.target_model.predict_on_batch()` |
| Target Q-Values | Compute target Q-values | `critic.target_model.predict_on_batch()` |
| Critic Update | Train critic with TD targets | `critic.model.train_on_batch()` |
| Actor Update | Train actor with policy gradient | `actor.train()` with critic gradients |
| Target Update | Soft update target networks | `target_train()` with `TARGET_UPDATE_RATE` |

Sources: [example/ddpg/ddpg.py:101-133]()

## Configuration Parameters

### Hyperparameter Configuration

The training configuration is centralized in `constants.py` with key parameters organized by category:

| Category | Parameters | Default Values |
|----------|------------|----------------|
| Environment | `ENV_NAME` | `'Search-RrDoorDiscrete-v0'` |
| Network Architecture | `INPUT_SIZE` | `84` |
| Learning Rates | `LEARNINGRATE_CRITIC`, `LEARNINGRATE_ACTOR` | `0.001`, `0.0001` |
| Training Schedule | `MAX_EPOCHS`, `MAX_STEPS_PER_EPOCH` | `10000`, `10000` |
| Memory | `MEMORY_SIZE`, `BATCH_SIZE` | `50000`, `32` |
| Exploration | `INITIAL_EPSILON`, `FINAL_EPSILON`, `MAX_EXPLORE_STEPS` | `1`, `0.1`, `20000` |
| Target Updates | `TARGET_UPDATE_RATE` | `0.001` |

Sources: [example/ddpg/constants.py:1-42]()

### Directory Structure

The training system creates organized output directories for different types of data:

```
log/
├── monitor/          # OpenAI Gym monitoring data
├── model/           # Neural network weights (.h5 files)
├── param/           # Training parameters (.json files)
└── trajectory.csv   # Episode trajectory data
```

Sources: [example/ddpg/constants.py:31-35]()

## Action Space Handling

### Continuous Action Processing

The DDPG implementation handles continuous actions through a multi-step process:

1. **Network Output**: Actor outputs actions in [0,1] range using sigmoid activation
2. **Noise Addition**: Exploration noise added for training episodes [example/ddpg/ddpg.py:72-87]()
3. **Action Scaling**: Actions scaled to environment's action space bounds [example/ddpg/run.py:83]()

```python
# Action scaling example from run.py:83
action_env = action * (ACTION_HIGH - ACTION_LOW) + ACTION_LOW
```

### Exploration Strategy

The exploration strategy uses additive Gaussian noise with decaying exploration rate:

| Component | Implementation | Purpose |
|-----------|----------------|---------|
| Noise Type | Gaussian noise with mean 0.5, std 0.5 | Exploration around policy |
| Noise Scaling | `explorationRate * noise + (1 - explorationRate) * action` | Balanced exploration/exploitation |
| Decay Schedule | Linear decay over `MAX_EXPLORE_STEPS` | Reduce exploration over time |
| Action Clipping | Clamp actions to [0,1] range | Ensure valid actions |

Sources: [example/ddpg/ddpg.py:72-87](), [example/ddpg/run.py:98-99]()

## Model Persistence and Resume

### Checkpoint System

The training system supports comprehensive checkpointing for long training runs:

| Component | File Format | Content |
|-----------|-------------|---------|
| Actor Weights | `.h5` | Keras model weights |
| Critic Weights | `.h5` | Keras model weights |
| Training Parameters | `.json` | Exploration rate, step counters, timing |
| Monitor Data | Directory | OpenAI Gym episode data |

### Resume Training

To resume training from a checkpoint, set `CONTINUE = True` and specify `RESTART_EP` in constants.py. The system will:

1. Load network weights from specified epoch
2. Restore training parameters (exploration rate, step counter)
3. Copy monitor data to continue logging
4. Resume training from the checkpoint state

Sources: [example/ddpg/constants.py:3-4](), [example/ddpg/run.py:45-56](), [example/ddpg/ddpg.py:138-142]()

## Usage Example

To run the DDPG training:

1. Ensure the target environment is available (default: `Search-RrDoorDiscrete-v0`)
2. Configure hyperparameters in `constants.py`
3. Execute the training script:

```bash
cd example/ddpg
python run.py
```

The system will automatically handle environment creation, agent initialization, training loop execution, and model persistence according to the configured parameters.

Sources: [example/ddpg/run.py:13-142]()

---

# Page: Baseline Agents and Testing

# Baseline Agents and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/random/random_agent.py](example/random/random_agent.py)
- [example/random/random_agent_multi.py](example/random/random_agent_multi.py)
- [example/random/tracking_demo.py](example/random/tracking_demo.py)
- [gym_unrealcv/envs/tracking/baseline.py](gym_unrealcv/envs/tracking/baseline.py)

</details>



This document covers the baseline agents and testing utilities provided in gym-unrealcv for environment validation, performance comparison, and basic functionality testing. These agents serve as reference implementations and comparison baselines for more sophisticated reinforcement learning algorithms.

For training with advanced algorithms like DQN, see [DQN Training Example](#5.1). For DDPG implementation details, see [DDPG Training Example](#5.2).

## Random Agents

The simplest baseline agents implement random action selection for basic environment testing and validation. These agents are essential for verifying environment functionality and establishing minimum performance baselines.

### RandomAgent Class

The `RandomAgent` class provides the most basic agent implementation with optional action persistence to prevent rapid action switching:

```mermaid
classDiagram
    class RandomAgent {
        +action_space
        +step_counter: int
        +keep_steps: int
        +min_steps: int
        +max_steps: int
        +pose_last
        +action
        +act(pose) action
        +reset() void
    }
    
    class ActionSpace {
        +sample() action
    }
    
    RandomAgent --> ActionSpace : uses
```

**Random Agent Behavior Logic**

```mermaid
flowchart TD
    A["act(pose)"] --> B["Calculate movement distance"]
    B --> C{"step_counter > keep_steps OR d_moved < 3?"}
    C -->|Yes| D["Sample new action"]
    D --> E["Set new keep_steps"]
    E --> F["Return action"]
    C -->|No| F
    F --> G["Increment step_counter"]
```

The agent maintains action consistency by keeping the same action for `keep_steps` iterations, with randomized duration between `min_steps` and `max_steps`. Movement detection prevents the agent from getting stuck by sampling new actions when movement distance falls below threshold.

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:7-41](), [example/random/random_agent.py:8-14]()

### Multi-Agent Random Testing

Multi-agent environments require coordinated random agent instantiation and action collection:

```mermaid
sequenceDiagram
    participant Environment
    participant RandomAgentMulti
    participant RandomAgent1
    participant RandomAgent2
    
    Environment->>RandomAgentMulti: obs = env.reset()
    RandomAgentMulti->>RandomAgent1: create agent[0]
    RandomAgentMulti->>RandomAgent2: create agent[1] 
    
    loop Episode Steps
        RandomAgentMulti->>RandomAgent1: act(obs[0])
        RandomAgent1->>RandomAgentMulti: action[0]
        RandomAgentMulti->>RandomAgent2: act(obs[1])
        RandomAgent2->>RandomAgentMulti: action[1]
        RandomAgentMulti->>Environment: step(actions)
        Environment->>RandomAgentMulti: obs, rewards, done
    end
```

The multi-agent setup creates individual `RandomAgent` instances for each agent and collects their actions into a list for environment stepping.

**Sources:** [example/random/random_agent_multi.py:10-18](), [example/random/random_agent_multi.py:48-58]()

## Navigation-Based Baseline Agents

Navigation agents implement more sophisticated baseline behaviors using goal-directed movement and collision avoidance. These agents serve as stronger baselines for navigation and tracking tasks.

### Goal Navigation Agent Architecture

```mermaid
classDiagram
    class GoalNavAgent {
        +action_space: dict
        +goal_area: list
        +velocity_high: float
        +velocity_low: float
        +angle_high: float
        +angle_low: float
        +discrete: bool
        +max_len: int
        +fix: bool
        +goal: array
        +step_counter: int
        +act(pose, ref_goal) action
        +generate_goal(goal_area, fixed) array
        +check_reach(goal, pose) bool
        +reset() void
    }
    
    class Nav2GoalAgent {
        +action_space
        +goal_area: list
        +fix_point: bool
        +random_th: float
        +max_len: int
        +d_move_ave: float
        +act(pose, ref_goal) action
        +generate_goal(goal_area, fixed) array
        +check_reach(goal, pose) bool
        +reset() void
    }
    
    class PoseTracker {
        +action_space
        +expected_distance: float
        +expected_angle: float
        +angle_pid: PID
        +velocity_pid: PID
        +act(pose, target_pose) action
    }
    
    GoalNavAgent --> "misc.get_direction" : uses
    Nav2GoalAgent --> "misc.get_direction" : uses  
    PoseTracker --> "PID" : uses
```

### Goal Generation and Navigation Logic

Navigation agents implement systematic goal generation within defined areas:

```mermaid
flowchart TD
    A["generate_goal(goal_area, fixed)"] --> B{"fixed mode?"}
    B -->|Yes| C["Use predefined corner points"]
    C --> D["goal = goal_list[goal_id % len(goal_list)]"]
    B -->|No| E["Random sampling"]
    E --> F["x = random(goal_area[0], goal_area[1])"]
    F --> G["y = random(goal_area[2], goal_area[3])"]
    G --> H["goal = [x, y]"]
    D --> I["Return goal"]
    H --> I
```

The `check_reach` method determines goal achievement using Euclidean distance with a 50-unit threshold. Navigation behavior adapts based on angle to goal using `misc.get_direction` for yaw calculation.

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:43-156](), [gym_unrealcv/envs/tracking/baseline.py:286-357]()

### PID-Based Pose Tracking

The `PoseTracker` agent implements PID control for maintaining desired distance and angle relationships with target objects:

```mermaid
flowchart TD
    A["act(pose, target_pose)"] --> B["Calculate angle difference"]
    B --> C["angle_pid(-delt_yaw)"]
    C --> D["Clip angle to action bounds"]
    D --> E["Calculate distance difference"]
    E --> F["velocity_pid(-delt_distance)"]
    F --> G["Clip velocity to action bounds"]
    G --> H["Return [angle, velocity]"]
```

PID controllers maintain setpoint of 1.0 with separate tuning for angle and velocity control. The expected distance parameter defines the target following distance.

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:359-380]()

## Testing and Validation Framework

### Environment Validation Pipeline

```mermaid
flowchart TD
    A["Environment Setup"] --> B["Apply Wrappers"]
    B --> C["Initialize Baseline Agent"]
    C --> D["Episode Loop"]
    D --> E["Agent Action Selection"]
    E --> F["Environment Step"]
    F --> G["Performance Logging"]
    G --> H{"Episode Done?"}
    H -->|No| E
    H -->|Yes| I["Calculate FPS & Rewards"]
    I --> J{"More Episodes?"}
    J -->|Yes| D
    J -->|No| K["Environment Cleanup"]
    
    subgraph "Wrapper Stack"
        B1["TimeDilationWrapper"]
        B2["EarlyDoneWrapper"] 
        B3["DisplayWrapper"]
        B4["RandomPopulationWrapper"]
        B5["NavAgents"]
    end
    
    B --> B1
    B1 --> B2
    B2 --> B3
    B3 --> B4
    B4 --> B5
```

### Multi-Agent Testing Configuration

Multi-agent baseline testing requires coordinated agent instantiation based on environment configuration:

| Agent Type | Purpose | Configuration |
|------------|---------|---------------|
| `RandomAgent` | Basic functionality validation | Single action space sampling |
| `PoseTracker` | Tracking behavior baseline | PID-controlled following |
| `Nav2GoalAgent` | Navigation baseline | Goal-directed movement |
| Mixed Coordination | Complex scenario testing | Alternating tracker/target pairs |

**Sources:** [example/random/random_agent_multi.py:20-40](), [example/random/tracking_demo.py:40-62]()

## Demo Scripts and Usage Examples

### Basic Random Agent Testing

The basic random agent script provides environment validation with minimal setup:

```bash
python example/random/random_agent.py -e RobotArm-Discrete-v0 -r
```

Command-line options support environment selection (`-e`), rendering (`-r`), and seeding (`-s`) for reproducible testing.

**Sources:** [example/random/random_agent.py:17-24]()

### Multi-Agent Tracking Demonstration

The tracking demo showcases coordinated multi-agent behavior with baseline agents:

```mermaid
sequenceDiagram
    participant Demo
    participant Environment
    participant TrackerAgents
    participant TargetAgents
    
    Demo->>Environment: Apply wrapper stack
    Demo->>Environment: RandomPopulationWrapper(8, 10)
    Demo->>Environment: NavAgents(mask_agent=True)
    
    loop Episode
        Environment->>Demo: obs = env.reset()
        Demo->>TrackerAgents: Create PoseTracker agents
        Demo->>TargetAgents: Create Nav2GoalAgent agents
        
        loop Steps
            Demo->>Environment: Get obj_poses
            Demo->>TargetAgents: act(obj_poses[target_id])
            Demo->>TrackerAgents: act(tracker_pose, target_pose)
            Demo->>Environment: step(actions)
        end
    end
```

The demo alternates between tracker and target agents, with trackers following targets using PID control while targets navigate using goal-directed behavior.

**Sources:** [example/random/tracking_demo.py:40-75]()

### Performance Monitoring and Metrics

All demo scripts implement consistent performance monitoring:

- **FPS Calculation**: `fps = count_step / (time.time() - t0)`
- **Reward Accumulation**: Per-agent and episode-averaged rewards
- **Step Counting**: Environment interaction frequency measurement

Real-time rendering support enables visual validation of agent behaviors through OpenCV display integration.

**Sources:** [example/random/random_agent.py:30-48](), [example/random/random_agent_multi.py:53-70](), [example/random/tracking_demo.py:48-75]()

---

# Page: Configuration and Customization

# Configuration and Customization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [gym_unrealcv/envs/setting/searching/Arch1.json](gym_unrealcv/envs/setting/searching/Arch1.json)
- [gym_unrealcv/envs/setting/searching/RealisticRoom.json](gym_unrealcv/envs/setting/searching/RealisticRoom.json)
- [gym_unrealcv/envs/setting/tracking/general/City.json](gym_unrealcv/envs/setting/tracking/general/City.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json)
- [gym_unrealcv/envs/utils/misc.py](gym_unrealcv/envs/utils/misc.py)
- [gym_unrealcv/envs/wrappers/agents.py](gym_unrealcv/envs/wrappers/agents.py)
- [gym_unrealcv/envs/wrappers/monitor.py](gym_unrealcv/envs/wrappers/monitor.py)

</details>



This document covers the configuration system in gym-unrealcv, which enables customization of environments, agents, and training parameters through JSON configuration files and runtime wrappers. The system provides extensive configurability for different environment types, agent behaviors, reward structures, and visual settings.

For information about environment registration and initialization, see [Core Architecture](#3). For details about specific environment types and their default configurations, see [Environment Types](#4).

## Configuration System Overview

The gym-unrealcv configuration system operates through a hierarchical structure of JSON files and runtime customization options:

```mermaid
graph TB
    subgraph "Configuration Files"
        JSON_SEARCH["JSON Files (Search)<br/>RealisticRoom.json<br/>Arch1.json"]
        JSON_TRACK["JSON Files (Tracking)<br/>FlexibleRoom.json<br/>City.json"]
        JSON_ARM["JSON Files (Arm)<br/>Arm configurations"]
    end
    
    subgraph "Configuration Loading"
        LOAD_FUNC["load_env_setting()<br/>misc.py:5-13"]
        GET_PATH["get_settingpath()<br/>misc.py:16-19"]
        SETTING_DIR["envs/setting/<br/>Directory Structure"]
    end
    
    subgraph "Runtime Configuration"
        ENV_INIT["Environment Initialization<br/>Parameter Override"]
        WRAPPER_CONFIG["Wrapper Configuration<br/>NavAgents, DisplayWrapper"]
        AGENT_CONFIG["Agent Configuration<br/>config_nav_mode()"]
    end
    
    subgraph "Configuration Parameters"
        ENV_PARAMS["Environment Parameters<br/>env_bin, max_steps, rewards"]
        AGENT_PARAMS["Agent Parameters<br/>actions, nav_mode, cameras"]
        SCENE_PARAMS["Scene Parameters<br/>objects, lights, reset_area"]
    end
    
    JSON_SEARCH --> LOAD_FUNC
    JSON_TRACK --> LOAD_FUNC
    JSON_ARM --> LOAD_FUNC
    
    LOAD_FUNC --> GET_PATH
    GET_PATH --> SETTING_DIR
    
    LOAD_FUNC --> ENV_INIT
    ENV_INIT --> WRAPPER_CONFIG
    WRAPPER_CONFIG --> AGENT_CONFIG
    
    ENV_INIT --> ENV_PARAMS
    ENV_INIT --> AGENT_PARAMS
    ENV_INIT --> SCENE_PARAMS
```

Sources: [gym_unrealcv/envs/utils/misc.py:5-19](), [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:1-137]()

## JSON Configuration Structure

Configuration files follow a standardized JSON schema with environment-specific variations. The core structure includes environment metadata, agent definitions, reward parameters, and scene configurations.

### Core Configuration Schema

```mermaid
graph LR
    subgraph "JSON Configuration Schema"
        ROOT["Configuration Root"]
        
        subgraph "Environment Settings"
            ENV_NAME["env_name"]
            ENV_BIN["env_bin / env_bin_win"]
            MAX_STEPS["max_steps"]
            HEIGHT["height"]
        end
        
        subgraph "Agent Definitions"
            AGENTS["agents{}"]
            AGENT_TYPES["car, drone, player, animal"]
            ACTIONS["discrete_action[], continuous_action{}"]
            CAMERAS["cam_id[], relative_location[]"]
        end
        
        subgraph "Reward Structure"
            REWARDS["rewards{}"]
            MIN_DIST["min_distance"]
            MAX_DIST["max_distance"]
            EXP_DIST["exp_distance"]
        end
        
        subgraph "Scene Configuration"
            RESET_AREA["reset_area[]"]
            SAFE_START["safe_start[]"]
            ENV_OBJECTS["env.objects[]"]
            BACKGROUNDS["backgrounds[]"]
        end
    end
    
    ROOT --> ENV_NAME
    ROOT --> ENV_BIN
    ROOT --> MAX_STEPS
    ROOT --> HEIGHT
    ROOT --> AGENTS
    ROOT --> REWARDS
    ROOT --> RESET_AREA
    ROOT --> SAFE_START
    ROOT --> ENV_OBJECTS
    
    AGENTS --> AGENT_TYPES
    AGENT_TYPES --> ACTIONS
    AGENT_TYPES --> CAMERAS
    
    REWARDS --> MIN_DIST
    REWARDS --> MAX_DIST
    REWARDS --> EXP_DIST
```

Sources: [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:1-137](), [gym_unrealcv/envs/setting/searching/RealisticRoom.json:1-40]()

### Environment Configuration Parameters

| Parameter | Type | Description | Example |
|-----------|------|-------------|---------|
| `env_name` | String | Environment identifier | `"MPRoom"` |
| `env_bin` | String | Linux binary path | `"FlexibleRoom_15/FlexibleRoom/Binaries/Linux/FlexibleRoom"` |
| `env_bin_win` | String | Windows binary path | `"FlexibleRoom_02_WindowsNoEditor\\FlexibleRoom\\Binaries\\Win64\\FlexibleRoom.exe"` |
| `max_steps` | Integer | Maximum episode steps | `500` |
| `height` | Integer | Default agent height | `200` |
| `max_player_num` | Integer | Maximum concurrent agents | `10` |
| `interval` | Integer | Time interval parameter | `2000` |

Sources: [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:2-23]()

## Agent Configuration System

The agent configuration system supports multiple agent types with distinct behavioral patterns, action spaces, and navigation capabilities.

### Agent Type Definitions

```mermaid
graph TB
    subgraph "Agent Configuration Structure"
        AGENT_ROOT["agents{} Configuration"]
        
        subgraph "Car Agents"
            CAR_TYPE["car"]
            CAR_NAV["internal_nav: true"]
            CAR_CAMS["cam_id: [3,4,5,6]"]
            CAR_NAMES["name: ['BP_BaseCar_2', 'Hatchback_BP_Child_2']"]
            CAR_ACTIONS["discrete/continuous actions"]
        end
        
        subgraph "Drone Agents"
            DRONE_TYPE["drone"]
            DRONE_NAV["internal_nav: false"]
            DRONE_CAMS["cam_id: [1]"]
            DRONE_NAMES["name: ['BP_Drone01_2']"]
            DRONE_ACTIONS["4DOF movement actions"]
        end
        
        subgraph "Player Agents"
            PLAYER_TYPE["player"]
            PLAYER_NAV["internal_nav: false"]
            PLAYER_CAMS["cam_id: [2]"]
            PLAYER_NAMES["name: ['target_3']"]
            PLAYER_ACTIONS["movement + rotation"]
        end
        
        subgraph "Animal Agents"
            ANIMAL_TYPE["animal"]
            ANIMAL_NAV["internal_nav: false"]
            ANIMAL_CAMS["cam_id: [-1,-1,...]"]
            ANIMAL_NAMES["name: ['BP_horse_2', 'BP_Domestic_sheep_2']"]
            ANIMAL_ACTIONS["movement behaviors"]
        end
    end
    
    AGENT_ROOT --> CAR_TYPE
    AGENT_ROOT --> DRONE_TYPE
    AGENT_ROOT --> PLAYER_TYPE
    AGENT_ROOT --> ANIMAL_TYPE
    
    CAR_TYPE --> CAR_NAV
    CAR_TYPE --> CAR_CAMS
    CAR_TYPE --> CAR_NAMES
    CAR_TYPE --> CAR_ACTIONS
    
    DRONE_TYPE --> DRONE_NAV
    DRONE_TYPE --> DRONE_CAMS
    DRONE_TYPE --> DRONE_NAMES
    DRONE_TYPE --> DRONE_ACTIONS
    
    PLAYER_TYPE --> PLAYER_NAV
    PLAYER_TYPE --> PLAYER_CAMS
    PLAYER_TYPE --> PLAYER_NAMES
    PLAYER_TYPE --> PLAYER_ACTIONS
    
    ANIMAL_TYPE --> ANIMAL_NAV
    ANIMAL_TYPE --> ANIMAL_CAMS
    ANIMAL_TYPE --> ANIMAL_NAMES
    ANIMAL_TYPE --> ANIMAL_ACTIONS
```

Sources: [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:24-112]()

### Action Space Configuration

Each agent type supports both discrete and continuous action spaces:

| Agent Type | Discrete Actions | Continuous Actions | Navigation |
|------------|-----------------|-------------------|------------|
| Car | `[[1.0, 0], [-0.3, 0], [0.3, 0.1], [0.3, -0.1], [0, 0]]` | `{"high": [1, 1], "low": [-1, -1]}` | Internal |
| Drone | `[[0.5,0,0,0], [-0.5,0,0,0], [0,0.5,0,0], ...]` | `{"high": [1,1,1,1], "low": [-1,-1,-1,-1]}` | Manual |
| Player | `[[0, 100], [0, -100], [15, 50], [-15, 50], ...]` | `{"high": [30, 200], "low": [-30, -200]}` | Manual |

Sources: [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:34-88]()

## Runtime Configuration Through Wrappers

The wrapper system provides runtime customization capabilities that modify environment behavior without changing core configuration files.

### Navigation Agent Configuration

The `NavAgents` wrapper configures agent navigation modes based on agent types and properties:

```mermaid
graph TB
    subgraph "NavAgents Configuration Flow"
        CONFIG_NAV["config_nav_mode()<br/>agents.py:66-89"]
        
        subgraph "Navigation Mode Assignment"
            TRACKER_CHECK["tracker_id == i<br/>Mode: -1 (Direct Control)"]
            INTERNAL_CHECK["internal_nav == true<br/>Mode: 1 (Internal Navigation)"]
            AGENT_TYPE_CHECK["agent_type check<br/>car/player vs drone"]
            DEFAULT_MODE["Mode: 2 (Goal Navigation)<br/>Mode: 0 (Random)"]
        end
        
        subgraph "Agent Initialization"
            RANDOM_AGENT["RandomAgent<br/>Mode 0"]
            INTERNAL_AGENT["InternalNavAgent<br/>Mode 1"]
            GOAL_AGENT["Nav2GoalAgent<br/>Mode 2"]
            DIRECT_CONTROL["Direct Control<br/>Mode -1"]
        end
    end
    
    CONFIG_NAV --> TRACKER_CHECK
    CONFIG_NAV --> INTERNAL_CHECK
    CONFIG_NAV --> AGENT_TYPE_CHECK
    CONFIG_NAV --> DEFAULT_MODE
    
    TRACKER_CHECK --> DIRECT_CONTROL
    INTERNAL_CHECK --> INTERNAL_AGENT
    AGENT_TYPE_CHECK --> GOAL_AGENT
    AGENT_TYPE_CHECK --> RANDOM_AGENT
```

Sources: [gym_unrealcv/envs/wrappers/agents.py:66-89]()

### Display Configuration

The `DisplayWrapper` provides visual customization options:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dynamic_top_down` | Boolean | `True` | Enable dynamic top-down camera |
| `fix_camera` | Boolean | `True` | Fix camera to scene center |
| `get_bbox` | Boolean | `True` | Extract bounding box information |

Sources: [gym_unrealcv/envs/wrappers/monitor.py:6-11]()

## Configuration Loading Mechanism

The configuration loading system provides a centralized mechanism for reading and parsing JSON configuration files:

```mermaid
graph LR
    subgraph "Configuration Loading Process"
        LOAD_CALL["load_env_setting(filename)<br/>misc.py:5"]
        GET_PATH_CALL["get_settingpath(filename)<br/>misc.py:16"]
        PATH_CONSTRUCTION["gympath + 'envs/setting' + filename<br/>misc.py:19"]
        JSON_PARSE["json.load(f)<br/>misc.py:10"]
        RETURN_SETTING["return setting<br/>misc.py:13"]
    end
    
    LOAD_CALL --> GET_PATH_CALL
    GET_PATH_CALL --> PATH_CONSTRUCTION
    PATH_CONSTRUCTION --> JSON_PARSE
    JSON_PARSE --> RETURN_SETTING
```

The `load_env_setting()` function automatically detects JSON files and parses them into Python dictionaries for environment initialization.

Sources: [gym_unrealcv/envs/utils/misc.py:5-13]()

## Environment-Specific Configuration Examples

### Search Environment Configuration

Search environments use simplified configurations focused on navigation and object detection:

```json
{
  "env_name": "RealisticRendering",
  "env_bin": "RealisticRendering_RL_3.10/RealisticRendering/Binaries/Linux/RealisticRendering",
  "cam_id": 0,
  "height": 40,
  "maxsteps": 100,
  "trigger_th": 0.6,
  "reward_th": 0.1,
  "targets": {
    "Door": ["SM_Door_37", "SM_Door_39", "SM_Door_41"],
    "Couch": ["Couch_13", "SM_Couch_1seat_5"]
  }
}
```

Sources: [gym_unrealcv/envs/setting/searching/RealisticRoom.json:1-18]()

### Tracking Environment Configuration

Tracking environments require complex multi-agent configurations with detailed reward structures:

```json
{
  "env_name": "MPRoom",
  "max_player_num": 10,
  "rewards": {
    "min_distance": 150,
    "max_direction": 60,
    "max_distance": 1000,
    "exp_distance": 300
  },
  "agents": {
    "car": {
      "internal_nav": true,
      "cam_id": [3, 4, 5, 6],
      "name": ["BP_BaseCar_2", "Hatchback_BP_Child_2"]
    }
  }
}
```

Sources: [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:2-45]()

## Dictionary Conversion System

The system includes utilities for converting between different configuration formats. The `convert_dict()` function transforms agent group configurations into individual agent configurations:

```mermaid
graph LR
    subgraph "Dictionary Conversion Process"
        OLD_DICT["old_dict<br/>Group-based Structure"]
        CONVERT_FUNC["convert_dict()<br/>misc.py:53-67"]
        NEW_DICT["new_dict<br/>Individual Agent Structure"]
        
        subgraph "Conversion Details"
            EXTRACT_NAMES["Extract agent names<br/>info['name']"]
            CREATE_ENTRIES["Create individual entries<br/>for each agent"]
            COPY_PROPERTIES["Copy shared properties<br/>cam_id, nav, actions"]
        end
    end
    
    OLD_DICT --> CONVERT_FUNC
    CONVERT_FUNC --> EXTRACT_NAMES
    EXTRACT_NAMES --> CREATE_ENTRIES
    CREATE_ENTRIES --> COPY_PROPERTIES
    COPY_PROPERTIES --> NEW_DICT
```

This conversion enables flexible configuration management where agents can be defined in groups but processed individually.

Sources: [gym_unrealcv/envs/utils/misc.py:53-67]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/random/keyboard_agent_continuous.py](example/random/keyboard_agent_continuous.py)
- [gym_unrealcv/envs/setting/tracking/general/City.json](gym_unrealcv/envs/setting/tracking/general/City.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json)
- [gym_unrealcv/envs/utils/misc.py](gym_unrealcv/envs/utils/misc.py)
- [gym_unrealcv/envs/wrappers/agents.py](gym_unrealcv/envs/wrappers/agents.py)
- [gym_unrealcv/envs/wrappers/augmentation.py](gym_unrealcv/envs/wrappers/augmentation.py)
- [gym_unrealcv/envs/wrappers/monitor.py](gym_unrealcv/envs/wrappers/monitor.py)

</details>



This document covers the advanced capabilities of gym-unrealcv that extend beyond basic environment usage. These features enable complex multi-agent scenarios, interactive control for data collection, environment augmentation, and specialized monitoring capabilities. For basic environment usage and training examples, see [Training Examples](#5). For detailed multi-agent implementation, see [Multi-Agent Systems](#7.1). For interactive control specifics, see [Interactive Control and Data Collection](#7.2).

## Advanced Capabilities Overview

The gym-unrealcv framework provides several sophisticated features for complex reinforcement learning scenarios:

| Feature Category | Primary Components | Use Cases |
|------------------|-------------------|-----------|
| Multi-Agent Coordination | `NavAgents` wrapper, baseline agents | Mixed human-AI control, coordinated tracking |
| Interactive Control | Keyboard input, real-time control | Expert demonstration, data collection |
| Environment Augmentation | `RandomPopulationWrapper`, dynamic spawning | Domain randomization, curriculum learning |
| Advanced Monitoring | `DisplayWrapper`, bbox tracking | Research analysis, debugging |

## Multi-Agent Architecture

The system supports complex multi-agent scenarios where different agents can operate under different control paradigms simultaneously. The `NavAgents` wrapper coordinates multiple agents with varying navigation behaviors.

**Multi-Agent Control Flow**

```mermaid
graph TB
    subgraph "Multi-Agent Environment"
        ENV["Environment<br/>UnrealTrackingMultiAgents"]
        AGENTS_WRAPPER["NavAgents Wrapper<br/>gym_unrealcv/envs/wrappers/agents.py"]
        POP_WRAPPER["RandomPopulationWrapper<br/>gym_unrealcv/envs/wrappers/augmentation.py"]
    end
    
    subgraph "Agent Control Modes"
        DIRECT["Direct Control<br/>mode = -1"]
        RANDOM["Random Agent<br/>mode = 0"]
        INTERNAL["Internal Navigation<br/>mode = 1"]
        GOAL["Goal Navigation<br/>mode = 2"]
    end
    
    subgraph "Baseline Agents"
        RANDOM_AGENT["RandomAgent<br/>baseline.py"]
        INTERNAL_AGENT["InternalNavAgent<br/>baseline.py"]
        NAV2GOAL["Nav2GoalAgent<br/>baseline.py"]
    end
    
    subgraph "Agent Types"
        TRACKER["Tracker Agent<br/>Human/AI Controlled"]
        CAR["Car Agents<br/>Internal Navigation"]
        DRONE["Drone Agents<br/>Random Movement"]
        PLAYER["Player Agents<br/>Goal Navigation"]
    end
    
    POP_WRAPPER --> AGENTS_WRAPPER
    AGENTS_WRAPPER --> ENV
    
    AGENTS_WRAPPER --> DIRECT
    AGENTS_WRAPPER --> RANDOM
    AGENTS_WRAPPER --> INTERNAL
    AGENTS_WRAPPER --> GOAL
    
    DIRECT --> TRACKER
    RANDOM --> RANDOM_AGENT
    INTERNAL --> INTERNAL_AGENT
    GOAL --> NAV2GOAL
    
    RANDOM_AGENT --> DRONE
    INTERNAL_AGENT --> CAR
    NAV2GOAL --> PLAYER
```

Sources: [gym_unrealcv/envs/wrappers/agents.py:1-89](), [gym_unrealcv/envs/wrappers/augmentation.py:1-43]()

The `NavAgents` wrapper implements a sophisticated control system that assigns different navigation modes to each agent based on their type and role. The `config_nav_mode` method [gym_unrealcv/envs/wrappers/agents.py:66-89]() determines the appropriate control mode for each agent.

**Agent Control Mode Configuration**

```mermaid
graph TB
    subgraph "Configuration Logic"
        CONFIG["config_nav_mode()<br/>agents.py:66-89"]
        TRACKER_CHECK["is tracker_id?<br/>line 77-78"]
        AGENT_TYPE["Check agent_type<br/>line 79-87"]
        INTERNAL_CHECK["Has internal_nav?<br/>line 80-81"]
    end
    
    subgraph "Mode Assignment"
        MODE_NEG1["mode = -1<br/>Direct Control"]
        MODE_0["mode = 0<br/>Random"]
        MODE_1["mode = 1<br/>Internal Nav"]
        MODE_2["mode = 2<br/>Goal Nav"]
    end
    
    subgraph "Agent Categories"
        TRACKER_AGENT["Tracker Agent"]
        CAR_INTERNAL["Car with internal_nav=true"]
        CAR_EXTERNAL["Car with internal_nav=false"]
        DRONE_AGENT["Drone Agent"]
        OTHER_AGENTS["Other Agent Types"]
    end
    
    CONFIG --> TRACKER_CHECK
    CONFIG --> AGENT_TYPE
    AGENT_TYPE --> INTERNAL_CHECK
    
    TRACKER_CHECK -->|"True"| MODE_NEG1
    INTERNAL_CHECK -->|"car + true"| MODE_1
    INTERNAL_CHECK -->|"car + false"| MODE_2
    AGENT_TYPE -->|"drone"| MODE_0
    AGENT_TYPE -->|"other"| MODE_2
    
    MODE_NEG1 --> TRACKER_AGENT
    MODE_1 --> CAR_INTERNAL
    MODE_2 --> CAR_EXTERNAL
    MODE_0 --> DRONE_AGENT
    MODE_2 --> OTHER_AGENTS
```

Sources: [gym_unrealcv/envs/wrappers/agents.py:66-89]()

## Interactive Control System

The framework supports real-time interactive control through keyboard input, enabling human operators to control agents while others operate autonomously. This is particularly useful for expert demonstration collection and mixed human-AI scenarios.

**Interactive Control Architecture**

```mermaid
graph TB
    subgraph "Input Layer"
        KEYBOARD["Keyboard Input<br/>pynput.keyboard"]
        KEY_LISTENER["Keyboard Listener<br/>keyboard_agent_continuous.py:188"]
        KEY_HANDLERS["Key Press/Release Handlers<br/>on_press, on_release"]
    end
    
    subgraph "Control Processing"
        THREAD_POOL["Threading Pool<br/>Control Threads"]
        SPEED_CONTROL["Speed Control Functions<br/>increase/decrease_*_speed"]
        ANGLE_CONTROL["Angle Control Functions<br/>increase/decrease_*_angle"]
        ACTION_QUEUE["Action Queues<br/>tracker_key_*, target_key_*"]
    end
    
    subgraph "Agent Control"
        TRACKER_CONTROL["Tracker Control<br/>IJKL Keys"]
        TARGET_CONTROL["Target Control<br/>TFGH Keys"]
        ACTION_MERGER["Action Merging<br/>PID + Manual Input"]
    end
    
    subgraph "Environment Interface"
        GYM_ENV["Gym Environment"]
        POSE_TRACKER["PoseTracker<br/>Baseline Agent"]
        STEP_ACTION["env.step(actions)"]
    end
    
    KEYBOARD --> KEY_LISTENER
    KEY_LISTENER --> KEY_HANDLERS
    KEY_HANDLERS --> THREAD_POOL
    
    THREAD_POOL --> SPEED_CONTROL
    THREAD_POOL --> ANGLE_CONTROL
    SPEED_CONTROL --> ACTION_QUEUE
    ANGLE_CONTROL --> ACTION_QUEUE
    
    ACTION_QUEUE --> TRACKER_CONTROL
    ACTION_QUEUE --> TARGET_CONTROL
    TRACKER_CONTROL --> ACTION_MERGER
    TARGET_CONTROL --> ACTION_MERGER
    
    ACTION_MERGER --> POSE_TRACKER
    POSE_TRACKER --> STEP_ACTION
    STEP_ACTION --> GYM_ENV
```

Sources: [example/random/keyboard_agent_continuous.py:17-272]()

The interactive control system uses separate threads for handling different control aspects, with queues for thread-safe communication [example/random/keyboard_agent_continuous.py:26-29](). Key bindings are defined for both tracker and target control [example/random/keyboard_agent_continuous.py:121-138]().

## Environment Augmentation

The `RandomPopulationWrapper` provides dynamic environment modification capabilities, including randomizing the number of agents and their roles during training.

**Population Randomization System**

```mermaid
graph TB
    subgraph "Wrapper Configuration"
        POP_WRAPPER["RandomPopulationWrapper<br/>augmentation.py:5-43"]
        MIN_MAX["num_min, num_max<br/>Agent Count Range"]
        RANDOM_FLAGS["random_target, random_tracker<br/>Role Randomization"]
    end
    
    subgraph "Reset Process"
        RESET_CALL["reset() Called<br/>line 17-43"]
        NUM_AGENTS["Randomize num_agents<br/>line 24-28"]
        ADJUST_AGENTS["adjust_agents()<br/>line 29"]
        SAMPLE_ROLES["Sample Tracker/Target<br/>line 30-38"]
    end
    
    subgraph "Agent Management"
        TRACKER_SAMPLE["sample_tracker()<br/>line 31"]
        TARGET_SAMPLE["sample_target()<br/>line 33"]
        COLOR_UPDATE["Color Dictionary Update<br/>line 35-37"]
        OBJ_COLOR["set_obj_color()<br/>line 37-38"]
    end
    
    subgraph "Environment State"
        AGENT_COUNT["Dynamic Agent Count<br/>2-10 agents"]
        ROLE_ASSIGNMENT["Dynamic Role Assignment<br/>Tracker/Target IDs"]
        VISUAL_MARKERS["Visual Role Markers<br/>Object Coloring"]
    end
    
    POP_WRAPPER --> MIN_MAX
    POP_WRAPPER --> RANDOM_FLAGS
    
    RESET_CALL --> NUM_AGENTS
    NUM_AGENTS --> ADJUST_AGENTS
    RESET_CALL --> SAMPLE_ROLES
    
    SAMPLE_ROLES --> TRACKER_SAMPLE
    SAMPLE_ROLES --> TARGET_SAMPLE
    TARGET_SAMPLE --> COLOR_UPDATE
    COLOR_UPDATE --> OBJ_COLOR
    
    ADJUST_AGENTS --> AGENT_COUNT
    SAMPLE_ROLES --> ROLE_ASSIGNMENT
    OBJ_COLOR --> VISUAL_MARKERS
```

Sources: [gym_unrealcv/envs/wrappers/augmentation.py:1-43]()

## Advanced Monitoring and Data Collection

The `DisplayWrapper` provides sophisticated monitoring capabilities including real-time visualization, bounding box tracking, and dynamic camera control.

**Monitoring System Components**

| Component | Function | Configuration |
|-----------|----------|---------------|
| `dynamic_top_down` | Follows agents with top-down camera | `True`/`False` |
| `fix_camera` | Sets fixed camera position | Center of reset area |
| `get_bbox` | Tracks object bounding boxes | Object mask processing |

The monitoring system integrates with the UnrealCV communication layer to provide real-time feedback [gym_unrealcv/envs/wrappers/monitor.py:19-23]():

```python
mask = env.unrealcv.read_image(env.cam_list[env.tracker_id], 'object_mask', 'fast')
mask, bbox = env.unrealcv.get_bbox(mask, env.player_list[env.target_id], normalize=False)
```

**Data Collection Pipeline**

```mermaid
graph TB
    subgraph "Data Sources"
        OBS["Environment Observations<br/>RGB, Depth, Pose"]
        ACTIONS["Agent Actions<br/>Continuous/Discrete"]
        REWARDS["Reward Signals<br/>Distance, Direction"]
        POSES["Agent Poses<br/>Position, Rotation"]
    end
    
    subgraph "Processing"
        BUFFER["Data Buffers<br/>image, action, reward"]
        FLAGS["Episode Flags<br/>is_first, is_last"]
        DICT_BUILD["Dictionary Construction<br/>Structured Data"]
    end
    
    subgraph "Storage"
        TORCH_SAVE["torch.save()<br/>PyTorch Format"]
        FILE_NAMING["File Naming<br/>expert_480px_v4_XXXX-XXX.pt"]
        SAVE_DIR["Save Directory<br/>Configurable Path"]
    end
    
    OBS --> BUFFER
    ACTIONS --> BUFFER
    REWARDS --> BUFFER
    POSES --> BUFFER
    
    BUFFER --> FLAGS
    FLAGS --> DICT_BUILD
    
    DICT_BUILD --> TORCH_SAVE
    TORCH_SAVE --> FILE_NAMING
    FILE_NAMING --> SAVE_DIR
```

Sources: [example/random/keyboard_agent_continuous.py:247-264](), [gym_unrealcv/envs/wrappers/monitor.py:1-50]()

## Configuration-Driven Advanced Features

Complex multi-agent scenarios are configured through JSON files that define agent types, behaviors, and interaction patterns. The configuration system supports sophisticated agent hierarchies and role definitions.

**Agent Configuration Structure**

```mermaid
graph TB
    subgraph "Configuration Files"
        FLEX_ROOM["FlexibleRoom2.json<br/>Multi-agent Configuration"]
        CITY_CONFIG["City.json<br/>Urban Environment"]
        GENERAL_CONFIG["General Configuration<br/>Agent Definitions"]
    end
    
    subgraph "Agent Types"
        CAR_AGENTS["Car Agents<br/>internal_nav: true"]
        DRONE_AGENTS["Drone Agents<br/>3D Movement"]
        PLAYER_AGENTS["Player Agents<br/>Ground Movement"]
        ANIMAL_AGENTS["Animal Agents<br/>Behavior Simulation"]
    end
    
    subgraph "Action Spaces"
        DISCRETE_ACTIONS["Discrete Actions<br/>Predefined Movement"]
        CONTINUOUS_ACTIONS["Continuous Actions<br/>Range-based Control"]
        INTERNAL_NAV["Internal Navigation<br/>UE4 NavMesh"]
    end
    
    subgraph "Coordination"
        CAM_ASSIGNMENT["Camera ID Assignment<br/>Multi-view Observation"]
        RELATIVE_TRANSFORM["Relative Transforms<br/>Position/Rotation Offsets"]
        CLASS_MAPPING["Class Name Mapping<br/>UE4 Blueprint Classes"]
    end
    
    FLEX_ROOM --> CAR_AGENTS
    FLEX_ROOM --> DRONE_AGENTS
    FLEX_ROOM --> PLAYER_AGENTS
    FLEX_ROOM --> ANIMAL_AGENTS
    
    CAR_AGENTS --> DISCRETE_ACTIONS
    DRONE_AGENTS --> CONTINUOUS_ACTIONS
    PLAYER_AGENTS --> INTERNAL_NAV
    
    CAR_AGENTS --> CAM_ASSIGNMENT
    DRONE_AGENTS --> RELATIVE_TRANSFORM
    PLAYER_AGENTS --> CLASS_MAPPING
```

Sources: [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:1-138](), [gym_unrealcv/envs/setting/tracking/general/City.json:1-112](), [gym_unrealcv/envs/utils/misc.py:53-68]()

The configuration system uses the `convert_dict` function [gym_unrealcv/envs/utils/misc.py:53-68]() to transform hierarchical agent definitions into individual agent configurations, enabling flexible multi-agent scenario definition.

---

# Page: Multi-Agent Systems

# Multi-Agent Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/random/tracking_demo.py](example/random/tracking_demo.py)
- [gym_unrealcv/envs/setting/tracking/general/City.json](gym_unrealcv/envs/setting/tracking/general/City.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom.json)
- [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json](gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json)
- [gym_unrealcv/envs/tracking/baseline.py](gym_unrealcv/envs/tracking/baseline.py)
- [gym_unrealcv/envs/utils/misc.py](gym_unrealcv/envs/utils/misc.py)
- [gym_unrealcv/envs/wrappers/agents.py](gym_unrealcv/envs/wrappers/agents.py)
- [gym_unrealcv/envs/wrappers/monitor.py](gym_unrealcv/envs/wrappers/monitor.py)

</details>



This document covers the multi-agent coordination capabilities in gym-unrealcv, focusing on the `NavAgents` wrapper system and baseline agent implementations. The multi-agent system enables coordination between multiple AI agents, autonomous navigation agents, and externally controlled agents within the same environment.

For information about individual environment types that support multi-agent scenarios, see [Environment Types](#4). For training examples using multi-agent environments, see [Training Examples](#5).

## System Architecture

The multi-agent system in gym-unrealcv consists of three main components: the `NavAgents` wrapper for coordination, baseline agent implementations for autonomous behavior, and JSON configuration files that define agent capabilities and relationships.

```mermaid
graph TB
    subgraph "Multi-Agent Coordination Layer"
        NAVAGENTS["NavAgents Wrapper<br/>agents.py"]
        MASK["Agent Masking<br/>mask_agent parameter"]
        ROUTE["Action Routing<br/>nav_list management"]
    end
    
    subgraph "Agent Navigation Modes"
        DIRECT["Direct Control<br/>mode: -1"]
        RANDOM["Random Navigation<br/>mode: 0"]
        INTERNAL["Internal Navigation<br/>mode: 1"]
        GOAL["Goal Navigation<br/>mode: 2"]
    end
    
    subgraph "Baseline Agent Implementations"
        RANDOM_AGENT["RandomAgent<br/>baseline.py"]
        NAV2GOAL["Nav2GoalAgent<br/>baseline.py"]
        INTERNAL_NAV["InternalNavAgent<br/>baseline.py"]
        POSE_TRACKER["PoseTracker<br/>baseline.py"]
    end
    
    subgraph "Agent Configuration"
        JSON_CONFIG["JSON Configuration Files<br/>FlexibleRoom2.json, City.json"]
        AGENT_TYPES["Agent Type Definitions<br/>car, drone, player, animal"]
        ACTION_SPACES["Action Space Definitions<br/>discrete_action, continuous_action"]
    end
    
    subgraph "Environment Integration"
        MULTI_ENV["Multi-Agent Environments<br/>UnrealTrackingMPRoom-*"]
        UNREALCV["UnrealCV Communication<br/>move_to, set_speed commands"]
    end
    
    NAVAGENTS --> MASK
    NAVAGENTS --> ROUTE
    
    ROUTE --> DIRECT
    ROUTE --> RANDOM
    ROUTE --> INTERNAL
    ROUTE --> GOAL
    
    RANDOM --> RANDOM_AGENT
    INTERNAL --> INTERNAL_NAV
    GOAL --> NAV2GOAL
    
    JSON_CONFIG --> AGENT_TYPES
    JSON_CONFIG --> ACTION_SPACES
    AGENT_TYPES --> NAVAGENTS
    
    NAVAGENTS --> MULTI_ENV
    INTERNAL --> UNREALCV
```

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:1-89](), [gym_unrealcv/envs/tracking/baseline.py:1-380](), [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:1-137]()

## NavAgents Wrapper System

The `NavAgents` class serves as the primary multi-agent coordination wrapper, managing action routing, agent instantiation, and observation filtering for heterogeneous agent teams.

### Core Architecture

```mermaid
graph TB
    subgraph "NavAgents Wrapper Flow"
        STEP_INPUT["step(action)<br/>List of actions"]
        CONFIG_NAV["config_nav_mode()<br/>Determine navigation modes"]
        ACTION_ROUTE["Action Routing<br/>Based on nav_list"]
        AGENT_ACT["Agent Act Methods<br/>Different per mode"]
        ENV_STEP["env.step(new_action)<br/>Execute in environment"]
        FILTER_OBS["Filter Observations<br/>mask_agent=True"]
        STEP_OUTPUT["Return obs, reward, done, info"]
    end
    
    subgraph "Navigation Mode Routing"
        MODE_NEG1["mode == -1<br/>action.pop(0)"]
        MODE_0["mode == 0<br/>agents[idx].act(pose)"]
        MODE_1["mode == 1<br/>unrealcv.move_to(goal)"]
        MODE_2["mode == 2<br/>agents[idx].act(pose)"]
    end
    
    STEP_INPUT --> CONFIG_NAV
    CONFIG_NAV --> ACTION_ROUTE
    ACTION_ROUTE --> MODE_NEG1
    ACTION_ROUTE --> MODE_0
    ACTION_ROUTE --> MODE_1
    ACTION_ROUTE --> MODE_2
    MODE_NEG1 --> AGENT_ACT
    MODE_0 --> AGENT_ACT
    MODE_1 --> AGENT_ACT
    MODE_2 --> AGENT_ACT
    AGENT_ACT --> ENV_STEP
    ENV_STEP --> FILTER_OBS
    FILTER_OBS --> STEP_OUTPUT
```

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:16-42](), [gym_unrealcv/envs/wrappers/agents.py:66-89]()

### Navigation Mode Configuration

The `config_nav_mode` method automatically determines the appropriate navigation mode for each agent based on their type and configuration:

| Navigation Mode | Value | Behavior | Agent Type |
|-----------------|-------|----------|------------|
| Direct Control | -1 | Pass action directly to environment | Tracker agents |
| Random Navigation | 0 | Use `RandomAgent` for movement | Drone agents |
| Internal Navigation | 1 | Use Unreal Engine built-in navigation | Cars and players with `internal_nav: true` |
| Goal Navigation | 2 | Use `Nav2GoalAgent` for goal-seeking | Default for most agent types |

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:66-89]()

### Agent Masking

The `mask_agent` parameter controls whether externally controlled agents are filtered from observations and action spaces:

- `mask_agent=True`: Only autonomous agents appear in `observation_space` and `action_space`
- `mask_agent=False`: All agents appear in spaces, requiring explicit action for each

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:38-42](), [gym_unrealcv/envs/wrappers/agents.py:60-64]()

## Agent Types and Configuration

Multi-agent environments support diverse agent types with distinct capabilities, action spaces, and behavioral parameters defined in JSON configuration files.

### Agent Type Taxonomy

```mermaid
graph TB
    subgraph "Car Agents"
        CAR_TYPE["Agent Type: car<br/>internal_nav: true"]
        CAR_NAMES["Names: BP_BaseCar_2,<br/>Hatchback_BP_Child_2,<br/>Sedane_BP_child_2"]
        CAR_ACTIONS["Actions: throttle, steering<br/>Range: [-1,1] x [-1,1]"]
    end
    
    subgraph "Drone Agents"
        DRONE_TYPE["Agent Type: drone<br/>internal_nav: false"]
        DRONE_NAMES["Names: BP_Drone01_2,<br/>BP_Drone2"]
        DRONE_ACTIONS["Actions: [x,y,z,yaw]<br/>Range: [-1,1] x 4"]
    end
    
    subgraph "Player Agents"
        PLAYER_TYPE["Agent Type: player<br/>internal_nav: configurable"]
        PLAYER_NAMES["Names: target_3,<br/>targetbp, targetbp2"]
        PLAYER_ACTIONS["Actions: [yaw, velocity]<br/>Range: [-30,30] x [-200,200]"]
    end
    
    subgraph "Animal Agents"
        ANIMAL_TYPE["Agent Type: animal<br/>internal_nav: false"]
        ANIMAL_NAMES["Names: BP_horse_2,<br/>BP_Domestic_sheep_2, etc."]
        ANIMAL_ACTIONS["Actions: [yaw, velocity]<br/>Range: [-30,30] x [-200,200]"]
    end
    
    CAR_TYPE --> CAR_NAMES
    CAR_NAMES --> CAR_ACTIONS
    
    DRONE_TYPE --> DRONE_NAMES
    DRONE_NAMES --> DRONE_ACTIONS
    
    PLAYER_TYPE --> PLAYER_NAMES
    PLAYER_NAMES --> PLAYER_ACTIONS
    
    ANIMAL_TYPE --> ANIMAL_NAMES
    ANIMAL_NAMES --> ANIMAL_ACTIONS
```

**Sources:** [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:24-112](), [gym_unrealcv/envs/setting/tracking/general/City.json:25-88]()

### Configuration Structure

Each agent type is defined with the following parameters:

- `internal_nav`: Boolean indicating whether to use Unreal Engine's built-in navigation
- `cam_id`: Array of camera IDs associated with the agent
- `name`: Array of instance names in the Unreal Engine scene
- `class_name`: Array of Unreal Engine Blueprint class names
- `relative_location`: Default spawn position offset `[x, y, z]`
- `relative_rotation`: Default spawn rotation `[pitch, yaw, roll]`
- `discrete_action`: Array of discrete action vectors
- `continuous_action`: Dictionary with `high` and `low` bounds for continuous actions

**Sources:** [gym_unrealcv/envs/setting/tracking/general/FlexibleRoom2.json:25-45]()

## Baseline Agent Implementations

The system provides several pre-implemented agent behaviors for autonomous navigation and control, located in the `baseline.py` module.

### Agent Class Hierarchy

```mermaid
graph TB
    subgraph "Navigation Agents"
        RANDOM_AGENT["RandomAgent<br/>Stochastic movement"]
        GOALNAVENT["GoalNavAgent<br/>Goal-seeking with noise"]
        NAV2GOAL["Nav2GoalAgent<br/>Smooth goal navigation"]
        INTERNAL_NAV["InternalNavAgent<br/>UE4 navigation mesh"]
    end
    
    subgraph "Tracking Agents"
        POSE_TRACKER["PoseTracker<br/>PID-based following"]
        GOALNAVTEST["GoalNavAgentTest<br/>Fixed goal sequence"]
    end
    
    subgraph "Core Behaviors"
        GOAL_GEN["Goal Generation<br/>generate_goal()"]
        REACH_CHECK["Reach Detection<br/>check_reach()"]
        DIRECTION_CALC["Direction Calculation<br/>misc.get_direction()"]
    end
    
    RANDOM_AGENT --> GOAL_GEN
    GOALNAVENT --> GOAL_GEN
    NAV2GOAL --> GOAL_GEN
    INTERNAL_NAV --> GOAL_GEN
    
    GOALNAVENT --> REACH_CHECK
    NAV2GOAL --> REACH_CHECK
    INTERNAL_NAV --> REACH_CHECK
    
    POSE_TRACKER --> DIRECTION_CALC
    GOALNAVENT --> DIRECTION_CALC
    NAV2GOAL --> DIRECTION_CALC
```

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:7-380]()

### Key Agent Implementations

#### RandomAgent
Provides stochastic movement with configurable action persistence:

- **Parameters**: `action_space`, `min_steps`, `max_steps`
- **Behavior**: Samples random actions and maintains them for a random duration
- **Use Case**: Basic autonomous movement for background agents

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:7-41]()

#### Nav2GoalAgent
Implements smooth goal-seeking navigation with obstacle avoidance:

- **Parameters**: `action_space`, `goal_area`, `fix_point`, `random_th`, `max_len`
- **Behavior**: Navigates to goals using proportional control with noise injection
- **Features**: Stuck detection via moving average, goal randomization, velocity modulation

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:286-357]()

#### InternalNavAgent
Leverages Unreal Engine's built-in navigation mesh system:

- **Parameters**: `goal_list`, `goal_area`, `max_len`
- **Behavior**: Uses `unrealcv.move_to()` for pathfinding
- **Advantage**: Handles complex environments with obstacles automatically

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:225-284]()

#### PoseTracker
Implements PID-based tracking for following moving targets:

- **Parameters**: `action_space`, `expected_distance`, `expected_angle`
- **Behavior**: Maintains specified distance and angle relative to target using PID controllers
- **Controllers**: Separate PIDs for angular and linear velocity control

**Sources:** [gym_unrealcv/envs/tracking/baseline.py:359-380]()

## Multi-Agent Coordination Examples

The system supports complex multi-agent scenarios through wrapper composition and configuration. The `tracking_demo.py` demonstrates practical multi-agent coordination patterns.

### Example Usage Pattern

```mermaid
graph TB
    subgraph "Environment Setup"
        ENV_MAKE["gym.make('UnrealTrackingMPRoom-*')"]
        WRAPPER_STACK["Wrapper Stack<br/>TimeDilation + EarlyDone + Monitor"]
        POPULATION["RandomPopulationWrapper<br/>Dynamic agent count"]
        NAVAGENTS_WRAP["NavAgents Wrapper<br/>Agent coordination"]
    end
    
    subgraph "Agent Assignment"
        TRACKER_AGENTS["PoseTracker Agents<br/>Follow targets"]
        TARGET_AGENTS["Nav2GoalAgent Agents<br/>Navigate environment"]
        POSE_QUERY["obj_poses query<br/>Get all agent positions"]
    end
    
    subgraph "Coordination Logic"
        ACTION_SPLIT["Action Assignment<br/>Alternating tracker/target"]
        POSE_TRACKING["Pose-based Tracking<br/>tracker.act(pose, target_pose)"]
        GOAL_NAV["Goal Navigation<br/>target.act(pose)"]
    end
    
    ENV_MAKE --> WRAPPER_STACK
    WRAPPER_STACK --> POPULATION
    POPULATION --> NAVAGENTS_WRAP
    
    NAVAGENTS_WRAP --> TRACKER_AGENTS
    NAVAGENTS_WRAP --> TARGET_AGENTS
    NAVAGENTS_WRAP --> POSE_QUERY
    
    POSE_QUERY --> ACTION_SPLIT
    ACTION_SPLIT --> POSE_TRACKING
    ACTION_SPLIT --> GOAL_NAV
```

**Sources:** [example/random/tracking_demo.py:31-62]()

### Coordination Patterns

The example demonstrates several coordination patterns:

1. **Alternating Roles**: Agents alternate between tracker and target roles based on index parity
2. **Pose Sharing**: All agents access global pose information via `env.unwrapped.obj_poses`
3. **Action Masking**: Only non-autonomous agents require external actions when `mask_agent=True`
4. **Dynamic Population**: Agent count varies per episode using `RandomPopulationWrapper`

**Sources:** [example/random/tracking_demo.py:56-62](), [gym_unrealcv/envs/wrappers/agents.py:38-42]()

### Performance Considerations

Multi-agent environments require careful consideration of:

- **Action Space Dimensionality**: Scales with number of externally controlled agents
- **Observation Filtering**: `mask_agent` parameter affects observation space size
- **Communication Overhead**: Pose queries and UnrealCV commands increase with agent count
- **Synchronization**: All agents step simultaneously in the environment

**Sources:** [gym_unrealcv/envs/wrappers/agents.py:60-64](), [example/random/tracking_demo.py:42-50]()

---

# Page: Interactive Control and Data Collection

# Interactive Control and Data Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [example/random/keyboard_agent_continuous.py](example/random/keyboard_agent_continuous.py)
- [gym_unrealcv/envs/wrappers/augmentation.py](gym_unrealcv/envs/wrappers/augmentation.py)

</details>



This document covers the interactive control capabilities and data collection mechanisms in gym-unrealcv. The system provides keyboard-based manual control of agents within environments, allowing researchers to generate expert demonstrations, test environment behaviors, and collect training data through direct human input.

For information about automated agent training examples, see [Training Examples](#5). For multi-agent coordination systems, see [Multi-Agent Systems](#7.1).

## Purpose and Scope

The interactive control system enables real-time manual control of agents through keyboard input, primarily for:
- Generating expert demonstration data for imitation learning
- Testing and debugging environment behaviors
- Collecting diverse training datasets with human guidance
- Research applications requiring human-in-the-loop data collection

## Keyboard Control Architecture

The interactive control system uses a multi-threaded architecture to handle real-time keyboard input while maintaining environment execution flow.

### Control Input System

```mermaid
graph TB
    subgraph "Input Layer"
        KB["Keyboard Input<br/>pynput.keyboard"]
        KEYS["Global Keys Set<br/>keys = set()"]
        PRESS["on_press()<br/>Key Press Handler"]
        RELEASE["on_release()<br/>Key Release Handler"]
    end
    
    subgraph "Control Functions"
        ITS["increase_tracker_speed()<br/>i key handler"]
        DTS["decrease_tracker_speed()<br/>k key handler"]
        ITA["increase_tracker_angle()<br/>l key handler"]
        DTA["decrease_tracker_angle()<br/>j key handler"]
        ITGS["increase_target_speed()<br/>t key handler"]
        DTGS["decrease_target_speed()<br/>g key handler"]
        ITGA["increase_target_angle()<br/>h key handler"]
        DTGA["decrease_target_angle()<br/>f key handler"]
    end
    
    subgraph "Action Queues"
        TSQ["tracker_key_speed<br/>Queue(5)"]
        TAQ["tracker_key_angle<br/>Queue(5)"]
        TGSQ["target_key_speed<br/>Queue(5)"]
        TGAQ["target_key_angle<br/>Queue(5)"]
    end
    
    subgraph "Control Variables"
        TS["tracker_speed<br/>Global Variable"]
        TA["tracker_angle<br/>Global Variable"]
        TGS["target_speed<br/>Global Variable"]
        TGA["target_angle<br/>Global Variable"]
    end
    
    KB --> PRESS
    KB --> RELEASE
    PRESS --> KEYS
    RELEASE --> KEYS
    
    PRESS --> ITS
    PRESS --> DTS
    PRESS --> ITA
    PRESS --> DTA
    PRESS --> ITGS
    PRESS --> DTGS
    PRESS --> ITGA
    PRESS --> DTGA
    
    ITS --> TS
    ITS --> TSQ
    DTS --> TS
    DTS --> TSQ
    ITA --> TA
    ITA --> TAQ
    DTA --> TA
    DTA --> TAQ
    
    ITGS --> TGS
    ITGS --> TGSQ
    DTGS --> TGS
    DTGS --> TGSQ
    ITGA --> TGA
    ITGA --> TGAQ
    DTGA --> TGA
    DTGA --> TGAQ
```

Sources: [example/random/keyboard_agent_continuous.py:17-159]()

### Key Mapping and Controls

The system provides the following keyboard controls:

| Key | Function | Target | Range |
|-----|----------|--------|-------|
| `i` | Increase Speed | Tracker | 0 to 150 |
| `k` | Decrease Speed | Tracker | -150 to 0 |
| `j` | Decrease Angle | Tracker | -50 to 0 |
| `l` | Increase Angle | Tracker | 0 to 50 |
| `t` | Increase Speed | Target | 0 to 150 |
| `g` | Decrease Speed | Target | -150 to 0 |
| `f` | Decrease Angle | Target | -50 to 0 |
| `h` | Increase Angle | Target | 0 to 50 |

The control system uses threading to handle continuous key presses and implements rate limiting through `time.sleep()` calls to prevent excessive action updates.

Sources: [example/random/keyboard_agent_continuous.py:37-117](), [example/random/keyboard_agent_continuous.py:118-147]()

## Data Collection Pipeline

The system implements a comprehensive data collection mechanism that captures environment interactions for training dataset generation.

### Data Structure and Storage

```mermaid
graph TB
    subgraph "Environment Interaction"
        ENV["gym.make(env_id)<br/>Environment Instance"]
        STEP["env.step(actions)<br/>Environment Step"]
        OBS["obs, rewards, done, info<br/>Step Results"]
    end
    
    subgraph "Data Accumulation"
        IMG["image = []<br/>Observation Buffer"]
        ACT["action = []<br/>Action Buffer"]
        REW["reward = []<br/>Reward Buffer"]
        POS["pos = []<br/>Position Buffer"]
    end
    
    subgraph "Episode Completion"
        FIRST["is_first<br/>Episode Start Marker"]
        LAST["is_last<br/>Episode End Marker"]
        DICT["dict = {<br/>action, image, reward,<br/>is_first, is_last}"]
    end
    
    subgraph "Data Persistence"
        PATH["args.path<br/>Save Directory"]
        SAVE["torch.save(dict, save_dir)<br/>PyTorch Serialization"]
        FILE["expert_480px_v4_XXXX-XXX.pt<br/>Saved Episode File"]
    end
    
    ENV --> STEP
    STEP --> OBS
    OBS --> IMG
    OBS --> REW
    OBS --> POS
    STEP --> ACT
    
    IMG --> DICT
    ACT --> DICT
    REW --> DICT
    POS --> DICT
    FIRST --> DICT
    LAST --> DICT
    
    DICT --> SAVE
    PATH --> SAVE
    SAVE --> FILE
```

Sources: [example/random/keyboard_agent_continuous.py:205-264]()

### Data Collection Configuration

The system accepts several command-line arguments for configuring data collection:

```bash
python keyboard_agent_continuous.py \
    --env_id UnrealTrackingMPRoom-DiscreteColor-v2 \
    --path ./FlexibleRoom_Continuous/expert_480px_v4_Rgbd/ \
    --render \
    --time_dilation 10 \
    --early_done -1 \
    --monitor
```

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `--env_id` | Environment to use | `UnrealTrackingMPRoom-DiscreteColor-v2` |
| `--path` | Data save directory | `./FlexibleRoom_Continuous/expert_480px_v4_Rgbd/` |
| `--render` | Enable visual rendering | False |
| `--time_dilation` | FPS control in simulator | 10 |
| `--early_done` | Early termination steps | -1 (disabled) |
| `--monitor` | Enable monitoring wrapper | False |

Sources: [example/random/keyboard_agent_continuous.py:163-172]()

## Environment Integration

The interactive control system integrates with various environment wrappers and agent systems to provide comprehensive data collection capabilities.

### Wrapper Integration Flow

```mermaid
graph TB
    subgraph "Base Environment"
        MAKE["gym.make(args.env_id)<br/>Environment Creation"]
    end
    
    subgraph "Wrapper Chain"
        TD["TimeDilationWrapper<br/>FPS Control"]
        ED["EarlyDoneWrapper<br/>Episode Termination"]
        MON["DisplayWrapper<br/>Visual Monitoring"]
        AUG["RandomPopulationWrapper<br/>Agent Population Control"]
        NAV["NavAgents<br/>Multi-Agent Navigation"]
    end
    
    subgraph "Agent Configuration"
        AGENTS["env.unwrapped.agents_type<br/>['player', 'animal']"]
        TRACKER["PoseTracker<br/>Baseline Tracking Agent"]
        RANDOM["RandomAgent<br/>Fallback Behavior"]
    end
    
    subgraph "Control Integration"
        KEYS["Keyboard Input<br/>Manual Override"]
        BLEND["Action Blending<br/>Human + AI Control"]
        CLIP["np.clip()<br/>Action Constraint"]
    end
    
    MAKE --> TD
    TD --> ED
    ED --> MON
    MON --> AUG
    AUG --> NAV
    
    NAV --> AGENTS
    AGENTS --> TRACKER
    AGENTS --> RANDOM
    
    TRACKER --> BLEND
    RANDOM --> BLEND
    KEYS --> BLEND
    BLEND --> CLIP
```

Sources: [example/random/keyboard_agent_continuous.py:173-182](), [example/random/keyboard_agent_continuous.py:214-227]()

### Action Blending Mechanism

The system combines automated agent actions with manual keyboard input through action blending:

```python
# Baseline agent action
actions = [tracker.act(obj_poses[tracker_id], obj_poses[target_id])]

# Manual control overlay
actions = [[np.clip(actions[0][0] + angle_tmp, tracker.angle_low, tracker.angle_high),
            np.clip(actions[0][1] + speed_tmp, tracker.velocity_low, tracker.velocity_high)]]
```

This allows for hybrid control where automated agents provide baseline behavior while human input provides fine-tuned corrections or overrides.

Sources: [example/random/keyboard_agent_continuous.py:214-227]()

## Data Augmentation Integration

The system integrates with the `RandomPopulationWrapper` to provide data augmentation capabilities during collection.

### Population Randomization

```mermaid
graph TB
    subgraph "RandomPopulationWrapper"
        INIT["__init__<br/>num_min, num_max, random_target"]
        RESET["reset()<br/>Environment Reset"]
        ADJUST["adjust_agents()<br/>Agent Count Adjustment"]
    end
    
    subgraph "Agent Management"
        NUM["env.num_agents<br/>Randomized Agent Count"]
        SAMPLE_T["sample_target()<br/>Random Target Selection"]
        SAMPLE_TR["sample_tracker()<br/>Random Tracker Selection"]
    end
    
    subgraph "Visual Configuration"
        COLOR["build_color_dic()<br/>Color Dictionary"]
        SET_COLOR["set_obj_color()<br/>Object Color Setting"]
        MASK["mask_agent=True<br/>Agent Masking"]
    end
    
    RESET --> ADJUST
    ADJUST --> NUM
    RESET --> SAMPLE_T
    RESET --> SAMPLE_TR
    
    SAMPLE_T --> COLOR
    COLOR --> SET_COLOR
    INIT --> MASK
```

Sources: [gym_unrealcv/envs/wrappers/augmentation.py:5-43]()

The `RandomPopulationWrapper` enables collection of diverse datasets by:
- Varying the number of agents between episodes (2-10 agents)
- Randomizing target and tracker assignments
- Adjusting visual markers for different agent configurations
- Supporting multi-agent scenarios with dynamic populations

## Usage Examples

### Basic Interactive Data Collection

1. Launch the interactive control script:
```bash
python example/random/keyboard_agent_continuous.py --render --monitor
```

2. Use keyboard controls to guide the tracker agent through the environment
3. Episode data is automatically saved when episodes complete
4. Collected data includes images, actions, rewards, and temporal markers

### Advanced Configuration

For research requiring specific data characteristics:
```bash
python keyboard_agent_continuous.py \
    --env_id UnrealTrackingMPRoom-DiscreteColor-v2 \
    --path ./custom_dataset/ \
    --time_dilation 5 \
    --early_done 1000 \
    --render \
    --monitor
```

This configuration provides:
- Custom save directory for organized data management
- Faster simulation with reduced time dilation
- Episode termination after 1000 steps of target loss
- Visual feedback through rendering and monitoring

Sources: [example/random/keyboard_agent_continuous.py:161-272]()