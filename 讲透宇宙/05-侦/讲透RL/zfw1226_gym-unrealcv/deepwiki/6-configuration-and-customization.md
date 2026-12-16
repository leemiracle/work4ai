<!-- source: DeepWiki mcp.deepwiki.com · repo zfw1226/gym-unrealcv · page 6 Configuration and Customization · fetched 2026-12-07 -->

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

