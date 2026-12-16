<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 8 API Reference · fetched 2026-11-13 -->

# API Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [smac/__init__.py](smac/__init__.py)
- [smac/bin/__init__.py](smac/bin/__init__.py)
- [smac/env/__init__.py](smac/env/__init__.py)
- [smac/env/starcraft2/starcraft2.py](smac/env/starcraft2/starcraft2.py)

</details>



## Purpose and Scope

This API reference provides comprehensive documentation for the SMAC (StarCraft Multi-Agent Challenge) programming interface. It covers the core environment classes, their methods, and integration with reinforcement learning frameworks. This page focuses on the technical details of the API for developers who want to use or extend SMAC.

For information about installation and setup, see [Installation and Setup](#2). For detailed explanation of the core environment, see [Core Environment](#3).

## Core API Components

```mermaid
classDiagram
    class MultiAgentEnv {
        <<abstract>>
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
    }
    
    class StarCraft2Env {
        -env: SC2Process
        -agents: dict
        -enemies: dict
        +reset()
        +step(actions)
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
        +init_units()
        +update_units()
        +reward_battle()
        +save_replay()
    }
    
    MultiAgentEnv <|-- StarCraft2Env
```

Sources: [smac/env/__init__.py:1-9](), [smac/env/starcraft2/starcraft2.py:61-1566]()

### MultiAgentEnv

`MultiAgentEnv` is an abstract base class that defines the interface for multi-agent environments in SMAC. It provides the core methods that any multi-agent environment should implement.

#### Key Methods

| Method | Description |
|--------|-------------|
| `step(actions)` | Execute actions and return reward, done state, and info |
| `reset()` | Reset the environment to initial state and return observations and state |
| `get_obs()` | Return current observations for all agents |
| `get_state()` | Return global state information |
| `get_avail_actions()` | Return the actions available to each agent |
| `close()` | Close the environment and release resources |

Sources: [smac/env/__init__.py:5]()

### StarCraft2Env

`StarCraft2Env` is the main SMAC environment class that implements the `MultiAgentEnv` interface for StarCraft II micromanagement scenarios. It handles the interaction with the StarCraft II game, processes observations and rewards, and manages the environment state.

#### Constructor Parameters

The `StarCraft2Env` constructor accepts many parameters for configuring the environment:

```python
def __init__(
    self,
    map_name="8m",
    step_mul=8,
    move_amount=2,
    difficulty="7",
    game_version=None,
    seed=None,
    continuing_episode=False,
    obs_all_health=True,
    obs_own_health=True,
    obs_last_action=False,
    obs_pathing_grid=False,
    obs_terrain_height=False,
    obs_instead_of_state=False,
    obs_timestep_number=False,
    state_last_action=True,
    state_timestep_number=False,
    reward_sparse=False,
    reward_only_positive=True,
    reward_death_value=10,
    reward_win=200,
    reward_defeat=0,
    reward_negative_scale=0.5,
    reward_scale=True,
    reward_scale_rate=20,
    replay_dir="",
    replay_prefix="",
    window_size_x=1920,
    window_size_y=1200,
    heuristic_ai=False,
    heuristic_rest=False,
    debug=False,
)
```

The key parameters include:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `map_name` | str | "8m" | Name of the StarCraft II map to play |
| `step_mul` | int | 8 | Number of game steps per agent step |
| `move_amount` | float | 2 | Distance units move per step |
| `difficulty` | str | "7" | AI bot difficulty level (1-9, A) |
| `obs_all_health` | bool | True | Include health of all units in observations |
| `reward_sparse` | bool | False | Use sparse rewards (1/-1 for win/loss) |
| `reward_death_value` | float | 10 | Reward for killing an enemy unit |
| `reward_win` | float | 200 | Reward for winning an episode |

Sources: [smac/env/starcraft2/starcraft2.py:66-195]()

#### Core Methods

##### Environment Management

| Method | Description |
|--------|-------------|
| `reset()` | Initialize or restart the environment and return initial observations and state |
| `_launch()` | Launch the StarCraft II game process |
| `_restart()` | Restart the episode by killing all units |
| `full_restart()` | Fully restart by closing and relaunching the SC2 process |
| `close()` | Close the environment and free resources |

Sources: [smac/env/starcraft2/starcraft2.py:316-450]()

##### Environment Interaction

| Method | Description |
|--------|-------------|
| `step(actions)` | Execute actions and return reward, terminated status, and info |
| `get_agent_action(a_id, action)` | Construct a StarCraft II action for an agent |
| `get_agent_action_heuristic(a_id, action)` | Construct a heuristic action for an agent |
| `update_units()` | Update unit information after executing actions |
| `reward_battle()` | Calculate reward based on battle outcomes |

Sources: [smac/env/starcraft2/starcraft2.py:452-829]()

##### Observation and State

| Method | Description |
|--------|-------------|
| `get_obs()` | Return observations for all agents |
| `get_obs_agent(agent_id)` | Return observation for a specific agent |
| `get_state()` | Return the global state information |
| `get_state_dict()` | Return the global state as a dictionary |
| `get_avail_agent_actions(agent_id)` | Return available actions for an agent |
| `get_avail_actions()` | Return available actions for all agents |

Sources: [smac/env/starcraft2/starcraft2.py:946-1133](), [smac/env/starcraft2/starcraft2.py:1172-1566]()

##### Utility Methods

| Method | Description |
|--------|-------------|
| `save_replay()` | Save a replay of the current episode |
| `distance(x1, y1, x2, y2)` | Calculate distance between two points |
| `unit_shoot_range(agent_id)` | Return shooting range for an agent |
| `unit_sight_range(agent_id)` | Return sight range for an agent |
| `can_move(unit, direction)` | Check if a unit can move in a direction |

Sources: [smac/env/starcraft2/starcraft2.py:836-898](), [smac/env/starcraft2/starcraft2.py:864-873]()

## Environment Interaction Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Env as "StarCraft2Env"
    participant SC2 as "StarCraft II Game"
    
    Agent->>Env: env = StarCraft2Env(map_name="8m")
    Agent->>Env: obs, state = env.reset()
    Env->>SC2: _launch() & initialize game
    SC2-->>Env: initial game state
    Env-->>Agent: observations & state
    
    loop Until episode ends
        Agent->>Env: actions = [select_action(obs[i]) for i in range(n_agents)]
        Agent->>Env: reward, terminated, info = env.step(actions)
        Env->>SC2: Execute SC2 actions
        SC2-->>Env: New game state
        Env->>Env: update_units() & reward_battle()
        Env-->>Agent: reward, terminated, info
        Agent->>Env: obs = env.get_obs()
    end
    
    Agent->>Env: env.close()
    Env->>SC2: Close game instance
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433](), [smac/env/starcraft2/starcraft2.py:452-546]()

## API Usage Example

Below is a simplified example of how to use the SMAC API:

```python
from smac.env import StarCraft2Env

# Initialize environment
env = StarCraft2Env(map_name="8m", reward_sparse=False)

# Reset environment
obs, state = env.reset()

# Run an episode
terminated = False
episode_reward = 0

while not terminated:
    # Random actions (for demonstration)
    actions = []
    for agent_id in range(env.n_agents):
        avail_actions = env.get_avail_agent_actions(agent_id)
        valid_actions = [idx for idx, val in enumerate(avail_actions) if val == 1]
        # Choose random action from valid actions
        action = np.random.choice(valid_actions)
        actions.append(action)
    
    # Take step in environment
    reward, terminated, info = env.step(actions)
    episode_reward += reward
    
    # Get new observations
    obs = env.get_obs()

# Close environment
env.close()
```

Sources: [smac/env/starcraft2/starcraft2.py:396-433](), [smac/env/starcraft2/starcraft2.py:452-546]()

## Observation and Action Space

```mermaid
flowchart TD
    subgraph "Agent Observation"
        Obs["get_obs()"]
        ObsAgent["get_obs_agent(agent_id)"]
        MoveFeat["Movement Features"]
        EnemyFeat["Enemy Features"]
        AllyFeat["Ally Features"]
        OwnFeat["Own Features"]
        
        Obs --> ObsAgent
        ObsAgent --> MoveFeat
        ObsAgent --> EnemyFeat
        ObsAgent --> AllyFeat
        ObsAgent --> OwnFeat
    end
    
    subgraph "Agent Actions"
        Actions["Agent Actions"]
        NoOp["No-op"]
        Stop["Stop"]
        Move["Move (N/S/E/W)"]
        Attack["Attack/Heal"]
        
        Actions --> NoOp
        Actions --> Stop
        Actions --> Move
        Actions --> Attack
    end
    
    subgraph "Available Actions"
        AvailActions["get_avail_actions()"]
        AvailAgentActions["get_avail_agent_actions(agent_id)"]
        ActionMask["Action Mask (Binary)"]
        
        AvailActions --> AvailAgentActions
        AvailAgentActions --> ActionMask
    end
    
    Obs -.-> Agent
    AvailActions -.-> Agent
    Agent["Agent Policy"] --> Actions
```

Sources: [smac/env/starcraft2/starcraft2.py:946-1126](), [smac/env/starcraft2/starcraft2.py:46-51](), [smac/env/starcraft2/starcraft2.py:548-654]()

### Observation Structure

The observation for each agent is a concatenated vector of features:

1. **Movement Features**: Available movement actions, pathing grid, terrain height
2. **Enemy Features**: Information about visible enemies (health, distance, position)
3. **Ally Features**: Information about other visible allies (health, distance, position)
4. **Own Features**: Agent's own status (health, shield, unit type)

The exact size and content of the observation vector depends on the environment configuration.

Sources: [smac/env/starcraft2/starcraft2.py:946-1126]()

### Action Space

Actions in SMAC are discrete, with the following options:

| Action ID | Description |
|-----------|-------------|
| 0 | No-op (only valid for dead agents) |
| 1 | Stop |
| 2 | Move North |
| 3 | Move South |
| 4 | Move East |
| 5 | Move West |
| 6+ | Attack/Heal enemy/ally unit (target ID = action - n_actions_no_attack) |

Sources: [smac/env/starcraft2/starcraft2.py:46-51](), [smac/env/starcraft2/starcraft2.py:548-654]()

## Global State Structure

The global state in SMAC is a vector containing:

1. **Allied Units**: Health, cooldown, position, shields, unit type
2. **Enemy Units**: Health, position, shields, unit type
3. **Last Actions** (optional): Previously executed actions for each agent
4. **Timestep** (optional): Current timestep normalized by episode limit

This state information is accessed via `get_state()` or `get_state_dict()` methods.

Sources: [smac/env/starcraft2/starcraft2.py:1136-1164](), [smac/env/starcraft2/starcraft2.py:1172-1249]()

## Reward Structure

The default reward function in SMAC (`reward_battle()`) calculates rewards based on:

1. **Damage Dealt**: Positive reward for damage dealt to enemies
2. **Kills**: Reward (`reward_death_value`) for killing enemy units
3. **Win/Loss**: Reward (`reward_win`/`reward_defeat`) for winning/losing
4. **Damage Received** (optional): Negative reward for damage taken by allies

The reward can be configured to be sparse (only win/loss rewards) or dense (including damage and kills).

Sources: [smac/env/starcraft2/starcraft2.py:774-829]()

## Framework Integration Interfaces

SMAC provides integration with popular reinforcement learning frameworks. For detailed information about these integrations, see:

- [PettingZoo Integration](#8.2) for the PettingZoo interface
- [RLlib Integration](#8.3) for the RLlib interface

These integrations provide wrappers around the core `StarCraft2Env` to adapt it to the respective framework's interface.

---

