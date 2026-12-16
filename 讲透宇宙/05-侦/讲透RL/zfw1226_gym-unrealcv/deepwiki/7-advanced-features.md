<!-- source: DeepWiki mcp.deepwiki.com · repo zfw1226/gym-unrealcv · page 7 Advanced Features · fetched 2026-12-07 -->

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

