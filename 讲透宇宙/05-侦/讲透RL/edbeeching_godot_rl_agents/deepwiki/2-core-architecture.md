<!-- source: DeepWiki mcp.deepwiki.com · repo edbeeching/godot_rl_agents · page 2 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/clean_rl_pqn_example.py](examples/clean_rl_pqn_example.py)
- [examples/stable_baselines3_example.py](examples/stable_baselines3_example.py)
- [godot_rl/core/godot_env.py](godot_rl/core/godot_env.py)
- [godot_rl/core/utils.py](godot_rl/core/utils.py)
- [godot_rl/main.py](godot_rl/main.py)
- [godot_rl/wrappers/ray_wrapper.py](godot_rl/wrappers/ray_wrapper.py)
- [godot_rl/wrappers/sample_factory_wrapper.py](godot_rl/wrappers/sample_factory_wrapper.py)
- [godot_rl/wrappers/stable_baselines_wrapper.py](godot_rl/wrappers/stable_baselines_wrapper.py)

</details>



## Purpose and Scope

This document explains the fundamental architecture of Godot RL Agents, focusing on the core components that enable communication between Godot game environments and Python-based reinforcement learning frameworks. It covers the primary interfaces, data flow patterns, and integration points that form the foundation of the system.

For detailed information about the GodotEnv class specifically, see [GodotEnv Class](#2.1). For information about the Godot-side integration components, see [AIController3D and Godot Integration](#2.2). For details on the communication protocol, see [Communication System](#2.3).

## System Overview

The core architecture of Godot RL Agents centers around bridging two distinct environments: the Godot game engine (where environments are created) and Python (where reinforcement learning algorithms run). This design allows developers to build custom environments in Godot while leveraging existing Python RL frameworks for training agents.

```mermaid
flowchart TB
    subgraph "Godot Engine"
        GodotEnvironment["Game Environment"]
        AIController["AIController3D\nNode"]
    end
    
    subgraph "Python Environment"
        GodotEnv["GodotEnv Class\n(Core Interface)"]
        
        subgraph "Framework Wrappers"
            SB3["StableBaselinesGodotEnv"]
            Ray["RayVectorGodotEnv"]
            SF["SampleFactoryEnvWrapper"]
            CRL["CleanRLGodotEnv"]
        end
    end
    
    GodotEnvironment <--> |"TCP/IP\nSocket Communication"| AIController
    AIController <--> |"Observations,\nActions,\nRewards"| GodotEnv
    
    GodotEnv --> SB3
    GodotEnv --> Ray
    GodotEnv --> SF
    GodotEnv --> CRL
```

Sources:
- [godot_rl/core/godot_env.py:18-494]()
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-153]()
- [godot_rl/wrappers/ray_wrapper.py:15-51]()
- [godot_rl/wrappers/sample_factory_wrapper.py:15-72]()

## The GodotEnv Class

At the core of Godot RL Agents is the `GodotEnv` class, which serves as the primary interface between Godot game environments and reinforcement learning algorithms. This class is responsible for:

1. Launching the Godot environment (optional)
2. Establishing socket communication with the Godot process
3. Handling the exchange of observations, actions, and rewards
4. Processing and converting action and observation spaces

```mermaid
classDiagram
    class GodotEnv {
        +MAJOR_VERSION: String
        +MINOR_VERSION: String
        +DEFAULT_PORT: int
        +DEFAULT_TIMEOUT: int
        -connection
        -num_envs: int
        -action_spaces: List
        -observation_spaces: List
        -action_space_processor: ActionSpaceProcessor
        +__init__(env_path, port, show_window, seed, framerate, etc)
        +step(action, order_ij): Tuple
        +step_send(action, order_ij): void
        +step_recv(): Tuple
        +reset(seed): Tuple
        +close(): void
        +call(method): Any
        -_handshake(): void
        -_get_env_info(): void
        -_launch_env(env_path, port, etc): void
        -_start_server(): connection
        -_send_as_json(dictionary): void
        -_get_json_dict(): dict
    }
```

Sources:
- [godot_rl/core/godot_env.py:18-69]()
- [godot_rl/core/godot_env.py:174-224]()
- [godot_rl/core/godot_env.py:242-258]()
- [godot_rl/core/godot_env.py:349-426]()

### Initialization and Environment Management

The `GodotEnv` class can operate in two modes:
1. **Debug/Editor Mode**: When no environment path is provided, the class assumes that the Godot editor is running and will connect to it.
2. **Standalone Mode**: When an environment path is provided, the class launches the Godot executable.

During initialization, the class:
1. Launches the Godot environment (if a path is provided)
2. Establishes a TCP socket connection
3. Performs a handshake to verify version compatibility
4. Retrieves environment information, including action and observation spaces

```python
# Example initialization
env = GodotEnv(
    env_path="path/to/godot/executable",  # Optional
    port=11008,                           # Default port
    show_window=False,                    # Whether to show Godot window
    seed=0,                               # Environment seed
    framerate=None,                       # Optional framerate cap
    speedup=None                          # Optional physics speedup
)
```

Sources:
- [godot_rl/core/godot_env.py:24-94]()
- [godot_rl/core/godot_env.py:293-326]()
- [godot_rl/core/godot_env.py:328-347]()

### Communication Protocol

The communication between Python and Godot uses a TCP/IP socket with a custom protocol:

1. Each message has a 4-byte header indicating the message length
2. The message body is a JSON-serialized string
3. Different message types include: handshake, env_info, action, reset, and close

```mermaid
sequenceDiagram
    participant Python as "Python (GodotEnv)"
    participant Godot as "Godot (AIController3D)"
    
    Python->>Python: _start_server()
    Python->>Godot: Wait for connection
    Godot->>Python: Connect
    
    Python->>Godot: "handshake" message with version
    Godot->>Python: Handshake response
    
    Python->>Godot: "env_info" request
    Godot->>Python: Environment information (action/observation spaces)
    
    Python->>Godot: "reset" message
    Godot->>Python: Initial observations
    
    loop Training Loop
        Python->>Godot: "action" message with agent actions
        Godot->>Python: Observations, rewards, done flags, info
    end
    
    Python->>Godot: "close" message
    Python->>Python: Close connection
```

Sources:
- [godot_rl/core/godot_env.py:328-347]()
- [godot_rl/core/godot_env.py:434-494]()
- [godot_rl/core/godot_env.py:174-224]()
- [godot_rl/core/godot_env.py:259-281]()

### Action and Observation Space Management

The `GodotEnv` class is responsible for processing and converting action and observation spaces between Godot and Python RL frameworks. It supports:

1. **Discrete action spaces**: Integer values representing distinct actions
2. **Continuous action spaces**: Float values typically in the range [-1.0, 1.0]
3. **Dictionary observation spaces**: Key-value pairs of different observation components
4. **2D observation spaces**: For image-based observations like camera views

```mermaid
flowchart TD
    subgraph "Action Space Processing"
        GodotAction["Godot Action Format\n(Dictionary)"]
        PythonAction["Python Action Format\n(Framework-specific)"]
        ActionProcessor["ActionSpaceProcessor"]
        
        PythonAction --> |"to_original_dist()"| ActionProcessor
        ActionProcessor --> |"Convert to Dict"| GodotAction
        
        GodotAction --> |"from_numpy()"| ActionProcessor
        ActionProcessor --> |"Convert to Array"| PythonAction
    end
    
    subgraph "Observation Space Processing"
        GodotObs["Godot Observation\n(Dictionary)"]
        PythonObs["Python Observation\n(Framework-specific)"]
        
        GodotObs --> |"_process_obs()"| PythonObs
        GodotObs --> |"decode_2d_obs_from_string()"| PythonObs
    end
```

Sources:
- [godot_rl/core/godot_env.py:145-172]()
- [godot_rl/core/godot_env.py:225-240]()
- [godot_rl/core/godot_env.py:358-426]()
- [godot_rl/core/utils.py:31-133]()

## Framework Wrappers

Godot RL Agents provides wrapper classes for various reinforcement learning frameworks, each extending the functionality of the `GodotEnv` class to meet the specific requirements of each framework.

```mermaid
classDiagram
    class GodotEnv {
        +step(action, order_ij)
        +reset(seed)
        +close()
        +observation_space
        +action_space
    }
    
    class StableBaselinesGodotEnv {
        -envs: List[GodotEnv]
        -n_parallel: int
        +step(action)
        +reset()
        +close()
        +observation_space
        +action_space
        +num_envs
    }
    
    class RayVectorGodotEnv {
        -_env: GodotEnv
        +vector_reset(seeds, options)
        +vector_step(actions)
        +get_unwrapped()
    }
    
    class SampleFactoryEnvWrapper {
        +reset(seed, options)
        +step(action)
        +unwrapped
        +num_agents
    }
    
    GodotEnv <|-- StableBaselinesGodotEnv
    GodotEnv <|-- RayVectorGodotEnv
    GodotEnv <|-- SampleFactoryEnvWrapper
```

Sources:
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-153]()
- [godot_rl/wrappers/ray_wrapper.py:15-51]()
- [godot_rl/wrappers/sample_factory_wrapper.py:15-72]()

### StableBaselinesGodotEnv

The `StableBaselinesGodotEnv` class provides integration with the Stable Baselines3 framework:

- Implements the VecEnv interface required by Stable Baselines3
- Supports parallel environments for faster training
- Handles the conversion between Stable Baselines3's action format and GodotEnv's format

Key features include:
- Support for dictionary observation spaces
- Management of multiple parallel environments
- Automatic conversion of action spaces for compatibility

Sources:
- [godot_rl/wrappers/stable_baselines_wrapper.py:13-153]()
- [examples/stable_baselines3_example.py:160-163]()

### RayVectorGodotEnv

The `RayVectorGodotEnv` class provides integration with Ray RLlib:

- Implements the VectorEnv interface required by RLlib
- Supports multi-agent training with RLlib
- Handles the conversion between RLlib's action format and GodotEnv's format

Sources:
- [godot_rl/wrappers/ray_wrapper.py:15-51]()

### SampleFactoryEnvWrapper

The `SampleFactoryEnvWrapper` provides integration with the Sample Factory framework:

- Comes in two variants: batched and non-batched
- Supports Sample Factory's specific training patterns
- Handles the conversion between Sample Factory's action format and GodotEnv's format

Sources:
- [godot_rl/wrappers/sample_factory_wrapper.py:15-72]()

## Entry Points and Usage

Godot RL Agents provides several entry points for training reinforcement learning agents with different frameworks:

```mermaid
flowchart LR
    subgraph "Entry Points"
        CLI["Command Line Interface\ngdrl"]
        Examples["Example Scripts"]
    end
    
    subgraph "Framework Selection"
        SB3Train["stable_baselines_training()"]
        RLlibTrain["rllib_training()"]
        SFTrain["sample_factory_training()"]
    end
    
    subgraph "Environment Setup"
        GodotEnv["GodotEnv Creation"]
        Wrappers["Framework-specific Wrappers"]
    end
    
    CLI --> |"--trainer sb3"| SB3Train
    CLI --> |"--trainer rllib"| RLlibTrain
    CLI --> |"--trainer sf"| SFTrain
    
    Examples --> SB3Train
    Examples --> RLlibTrain
    Examples --> SFTrain
    
    SB3Train --> GodotEnv
    RLlibTrain --> GodotEnv
    SFTrain --> GodotEnv
    
    GodotEnv --> Wrappers
```

Sources:
- [godot_rl/main.py:97-116]()
- [examples/stable_baselines3_example.py:160-226]()

### Command Line Interface

The package provides a command-line interface through the `gdrl` command, which supports common training parameters:

- `--trainer`: Framework to use (sb3, rllib, sf)
- `--env_path`: Path to the Godot executable
- `--viz`: Whether to show visualization
- `--speedup`: Factor to speed up physics simulation
- `--experiment_dir` and `--experiment_name`: For logging and checkpoints

Sources:
- [godot_rl/main.py:58-94]()

## Action Space Processing

The `ActionSpaceProcessor` handles the conversion between different action space formats, which is crucial for compatibility between Godot and various RL frameworks.

```mermaid
classDiagram
    class ActionSpaceProcessor {
        -_original_action_space: gym.spaces.Tuple
        -_convert: bool
        -_all_actions_discrete: bool
        -_only_one_action_space: bool
        -converted_action_space: gym.Space
        +action_space: gym.Space
        +to_original_dist(action): List
    }
```

Key functionalities include:
- Converting tuple action spaces to Box spaces for frameworks that require it
- Converting discrete actions to/from continuous representations
- Handling mixed action types (discrete and continuous)

Sources:
- [godot_rl/core/utils.py:31-133]()

## Data Flow Architecture

The following diagram illustrates the complete data flow during the reinforcement learning training process:

```mermaid
flowchart TD
    subgraph "Godot Game Environment"
        Game["Game Scene"]
        AIController["AIController3D\nNode"]
        
        Game --> |"Physics Update"| AIController
        AIController --> |"Apply Action"| Game
    end
    
    subgraph "GodotEnv Interface"
        Socket["TCP Socket"]
        GodotEnv["GodotEnv Class"]
        ActionProcessor["ActionSpaceProcessor"]
        
        Socket <--> |"JSON Messages"| GodotEnv
        GodotEnv <--> |"Action Conversion"| ActionProcessor
    end
    
    subgraph "RL Framework"
        Wrapper["Framework Wrapper"]
        RLAlgorithm["RL Algorithm\n(PPO, SAC, etc.)"]
        
        Wrapper <--> RLAlgorithm
    end
    
    AIController <--> Socket
    GodotEnv <--> Wrapper
```

Sources:
- [godot_rl/core/godot_env.py:174-224]()
- [godot_rl/core/godot_env.py:434-494]()
- [godot_rl/wrappers/stable_baselines_wrapper.py:57-90]()

## Multi-Agent Support

Godot RL Agents supports training multiple agents within a single environment:

- The `GodotEnv` class tracks the number of agents through `num_envs`
- Action and observation spaces are managed separately for each agent
- Allows for different agent policies using the `agent_policy_names` attribute

```mermaid
flowchart TD
    subgraph "Godot Environment"
        Env["Godot Game Scene"]
        Agent1["AIController3D #1"]
        Agent2["AIController3D #2"]
        AgentN["AIController3D #N"]
        
        Env --- Agent1
        Env --- Agent2
        Env --- AgentN
    end
    
    subgraph "GodotEnv Interface"
        GodotEnv["GodotEnv Class"]
        ObsSpaces["observation_spaces[0...N]"]
        ActionSpaces["action_spaces[0...N]"]
        
        GodotEnv --- ObsSpaces
        GodotEnv --- ActionSpaces
    end
    
    subgraph "RL Framework"
        RLlibMultiAgent["RLlib Multi-Agent"]
    end
    
    Agent1 ---|"Obs/Action for Agent #1"| GodotEnv
    Agent2 ---|"Obs/Action for Agent #2"| GodotEnv
    AgentN ---|"Obs/Action for Agent #N"| GodotEnv
    
    GodotEnv --- RLlibMultiAgent
```

Sources:
- [godot_rl/core/godot_env.py:72-92]()
- [godot_rl/core/godot_env.py:358-426]()

## Summary

The core architecture of Godot RL Agents is built around the `GodotEnv` class, which serves as the bridge between Godot game environments and Python-based reinforcement learning frameworks. The system uses TCP/IP socket communication to exchange actions, observations, and rewards between the two environments.

Framework-specific wrappers extend the functionality of `GodotEnv` to ensure compatibility with different RL libraries, while the `ActionSpaceProcessor` handles the conversion of different action space formats to ensure seamless integration.

This architecture allows game developers to create custom environments in Godot and train reinforcement learning agents using established Python frameworks, combining the strengths of both ecosystems.

---

