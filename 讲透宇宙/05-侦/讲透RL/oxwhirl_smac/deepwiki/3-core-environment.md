<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 3 Core Environment · fetched 2026-11-13 -->

# Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [pyproject.toml](pyproject.toml)
- [smac/env/__init__.py](smac/env/__init__.py)
- [smac/env/multiagentenv.py](smac/env/multiagentenv.py)
- [smac/env/starcraft2/__init__.py](smac/env/starcraft2/__init__.py)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



The Core Environment in SMAC (StarCraft Multi-Agent Challenge) provides the foundation for creating and interacting with multi-agent reinforcement learning scenarios in StarCraft II. This page documents the architecture and implementation of the core environment components, explaining how they interface with the StarCraft II game and provide the necessary abstractions for reinforcement learning algorithms.

For information about specific maps and scenarios, see [Maps and Scenarios](#4). For framework integrations like PettingZoo and RLlib, see [Framework Integrations](#5).

## Architecture Overview

The core environment architecture consists of an abstract `MultiAgentEnv` interface and its concrete implementation `StarCraft2Env`, which establishes communication with the StarCraft II game and manages the environment state, observations, actions, and rewards.

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +reset()
        +render()
        +close()
        +save_replay()
        +get_env_info()
    }
    
    class StarCraft2Env {
        -map_name: str
        -n_agents: int
        -n_enemies: int
        -episode_limit: int
        -agents: dict
        -enemies: dict
        -_controller: SC2 Controller
        -_obs: SC2 Observation
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +reward_battle()
        +get_agent_action(a_id, action)
        +init_units()
        +update_units()
        +save_replay()
    }
    
    MultiAgentEnv <|-- StarCraft2Env
```

Sources: [smac/env/multiagentenv.py:6-68](), [smac/env/starcraft2/starcraft2.py:61-1007]()

## MultiAgentEnv Interface

The `MultiAgentEnv` abstract class defines the core interface that all multi-agent environments in SMAC must implement. It establishes the contract for environment interaction, regardless of the specific game or scenario.

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions): reward, terminated, info
        +get_obs(): list
        +get_obs_agent(agent_id): observation
        +get_obs_size(): int
        +get_state(): state
        +get_state_size(): int
        +get_avail_actions(): list
        +get_avail_agent_actions(agent_id): list
        +get_total_actions(): int
        +reset(): observations, state
        +render()
        +close()
        +seed()
        +save_replay()
        +get_env_info(): dict
    }
```

Sources: [smac/env/multiagentenv.py:6-68]()

The `MultiAgentEnv` interface provides methods for:

- **Environment Control**: `reset()`, `step()`, `close()`, and `seed()`
- **Observation and State Access**: `get_obs()`, `get_obs_agent()`, `get_state()`
- **Action Space Handling**: `get_avail_actions()`, `get_avail_agent_actions()`, `get_total_actions()`
- **Environment Information**: `get_env_info()`
- **Visualization**: `render()`, `save_replay()`

This interface ensures a consistent API for all multi-agent environments, allowing algorithms to be developed independently of the specific environment implementation.

## StarCraft2Env Implementation

The `StarCraft2Env` class provides a concrete implementation of the `MultiAgentEnv` interface for StarCraft II scenarios. It handles the communication with the StarCraft II game, manages the environment state, and implements the reinforcement learning environment logic.

### Initialization and Configuration

The `StarCraft2Env` constructor takes numerous parameters to configure the environment:

```mermaid
flowchart LR
    subgraph "StarCraft2Env Configuration"
        MapParams["Map Parameters:
        - map_name
        - step_mul
        - move_amount
        - difficulty"]
        
        ObsParams["Observation Parameters:
        - obs_all_health
        - obs_own_health
        - obs_last_action
        - obs_pathing_grid
        - obs_terrain_height
        - obs_timestep_number"]
        
        StateParams["State Parameters:
        - obs_instead_of_state
        - state_last_action
        - state_timestep_number"]
        
        RewardParams["Reward Parameters:
        - reward_sparse
        - reward_only_positive
        - reward_death_value
        - reward_win
        - reward_defeat
        - reward_scale"]
        
        OtherParams["Other Parameters:
        - replay_dir
        - window_size
        - heuristic_ai
        - debug"]
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:66-195]()

The environment can be extensively configured through these parameters, allowing for customization of:
- Map selection and difficulty
- Observation and state representation
- Reward structure and scaling
- Debugging and replay functionality
- Visualization options

### Environment Lifecycle

The following diagram illustrates the lifecycle of the `StarCraft2Env`:

```mermaid
sequenceDiagram
    participant Client as "RL Agent/Algorithm"
    participant Env as "StarCraft2Env"
    participant SC2 as "StarCraft II Game"
    
    Client->>Env: __init__(map_name, ...)
    
    Client->>Env: reset()
    Env->>SC2: _launch() or _restart()
    Env->>SC2: init_units()
    SC2-->>Env: Initial game state
    Env-->>Client: observations, state
    
    loop Until episode ends
        Client->>Env: step(actions)
        Env->>Env: get_agent_action(a_id, action)
        Env->>SC2: Execute actions via controller
        SC2-->>Env: New game state
        Env->>Env: update_units()
        Env->>Env: reward_battle()
        Env-->>Client: reward, terminated, info
    end
    
    Client->>Env: close()
    Env->>SC2: Close StarCraft II process
```

Sources: [smac/env/starcraft2/starcraft2.py:396-434](), [smac/env/starcraft2/starcraft2.py:452-546]()

Key lifecycle methods:
- `__init__`: Sets up configuration parameters
- `_launch`: Starts the StarCraft II process and establishes connection
- `reset`: Initializes or restarts the environment for a new episode
- `step`: Executes agent actions and advances the environment
- `close`: Cleans up resources and closes the SC2 process

### Observations and Actions

The environment provides rich observations and a discrete action space for each agent:

#### Observation Space

```mermaid
flowchart TD
    subgraph "Agent Observation"
        ObsComp["get_obs_agent(agent_id)"]
        
        subgraph "Movement Features"
            MoveF["- Available movement actions
            - Pathing grid (optional)
            - Terrain height (optional)"]
        end
        
        subgraph "Unit Features"
            AllyF["Ally Features:
            - Health
            - Shield (if Protoss)
            - Position (relative)
            - Unit type bits"]
            
            EnemyF["Enemy Features:
            - Health
            - Shield (if Protoss)
            - Position (relative)
            - Unit type bits"]
            
            OwnF["Own Features:
            - Health
            - Shield (if Protoss)
            - Unit type bits"]
        end
        
        ObsComp --> MoveF
        ObsComp --> AllyF
        ObsComp --> EnemyF
        ObsComp --> OwnF
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:946-1007]()

#### Action Space

```mermaid
flowchart LR
    subgraph "Agent Actions"
        NoOp["0: no-op (dead units)"]
        Stop["1: stop"]
        Move["2-5: move (N,S,E,W)"]
        Attack["6+: attack/heal target"]
    end
    
    subgraph "Action Processing"
        GetAction["get_agent_action(a_id, action)"]
        SC2Command["StarCraft II Command"]
    end
    
    NoOp --> GetAction
    Stop --> GetAction
    Move --> GetAction
    Attack --> GetAction
    
    GetAction --> SC2Command
```

Sources: [smac/env/starcraft2/starcraft2.py:548-655]()

The action space consists of:
- No-op (only valid for dead units)
- Stop
- Move in four cardinal directions
- Attack/heal specific enemy/ally units

### Reward System

The `StarCraft2Env` provides a flexible reward system that can be configured through various parameters:

```mermaid
flowchart TD
    subgraph "Reward Calculation"
        RewardBattle["reward_battle()"]
        
        SparseReward["Sparse Reward:
        +1 for win
        -1 for loss"]
        
        DenseReward["Dense Reward:
        + Enemy damage dealt
        + reward_death_value per enemy killed
        + reward_win for victory
        - Ally damage received (optional)
        - reward_death_value per ally death (optional)
        - reward_defeat for defeat"]
        
        Scaling["Reward Scaling:
        reward / (max_reward / scale_rate)"]
        
        RewardBattle --> SparseReward
        RewardBattle --> DenseReward
        DenseReward --> Scaling
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:774-829]()

The reward function can be configured to:
- Provide sparse rewards (only victory/defeat signals)
- Provide dense rewards based on damage dealt/received and units killed
- Include negative rewards for agent damage/deaths
- Scale rewards to a specific range

## StarCraft II Integration

The `StarCraft2Env` uses the PySC2 API to communicate with the StarCraft II game. This integration is handled through several key components:

```mermaid
flowchart TD
    subgraph "StarCraft II Integration"
        RunConfig["_run_config"]
        SC2Process["_sc2_proc"]
        Controller["_controller"]
        Observer["_obs"]
        
        LaunchFunc["_launch()"]
        ResetFunc["reset()"]
        StepFunc["step(actions)"]
        
        LaunchFunc --> RunConfig
        RunConfig --> SC2Process
        SC2Process --> Controller
        Controller --> Observer
        
        ResetFunc --> Controller
        StepFunc --> Controller
    end
```

Sources: [smac/env/starcraft2/starcraft2.py:316-393]()

The integration involves:
1. Starting the StarCraft II process
2. Creating a game with the specified map and configuration
3. Joining the game as a participant
4. Interacting with the game through observation and action requests
5. Translating between SMAC actions and StarCraft II commands

## Summary

The Core Environment in SMAC provides a comprehensive framework for creating and interacting with multi-agent reinforcement learning scenarios in StarCraft II. The `MultiAgentEnv` interface defines the API contract, while the `StarCraft2Env` implementation handles the actual interaction with the StarCraft II game and implements the reinforcement learning environment logic.

| Component | Purpose |
|-----------|---------|
| `MultiAgentEnv` | Abstract interface defining the API contract for multi-agent environments |
| `StarCraft2Env` | Concrete implementation for StarCraft II scenarios |
| Environment Lifecycle | Initialization, reset, step, and close operations |
| Observation Space | Rich agent-centric observations including unit, ally, and enemy features |
| Action Space | Discrete actions for movement, attack, and special abilities |
| Reward System | Configurable reward function based on battle outcomes and unit health |
| StarCraft II Integration | Communication with the StarCraft II game through the PySC2 API |

Sources: [smac/env/__init__.py:1-8](), [smac/env/multiagentenv.py:6-68](), [smac/env/starcraft2/starcraft2.py:61-1007]()

---

