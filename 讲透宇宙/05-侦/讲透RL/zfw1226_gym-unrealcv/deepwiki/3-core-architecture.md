<!-- source: DeepWiki mcp.deepwiki.com · repo zfw1226/gym-unrealcv · page 3 Core Architecture · fetched 2026-12-07 -->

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

