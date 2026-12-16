<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE](LICENSE)
- [README.md](README.md)
- [docs/smac.md](docs/smac.md)

</details>



SMAC (StarCraft Multi-Agent Challenge) is a research environment designed for cooperative multi-agent reinforcement learning (MARL) based on Blizzard's StarCraft II RTS game. Developed by WhiRL (Whiteson Research Lab) at the University of Oxford, SMAC provides a versatile testbed for evaluating MARL algorithms in scenarios requiring coordination and teamwork.

Unlike the full StarCraft II learning environment (SC2LE), SMAC focuses specifically on decentralized micromanagement challenges, where each unit is controlled by an independent reinforcement learning agent. These agents must learn to work together to defeat enemy units controlled by the built-in StarCraft II AI. For information about installation and setup, see [Installation and Setup](#2).

Sources: [README.md:11-13](), [docs/smac.md:38-40]()

## System Architecture

SMAC is organized into several key components that work together to provide a comprehensive environment for multi-agent reinforcement learning research.

```mermaid
classDiagram
    class "MultiAgentEnv" {
        <<abstract>>
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_actions()
        +close()
    }
    
    class "StarCraft2Env" {
        -_episode_count: int
        -_episode_steps: int
        -_battle_won: bool
        -_sc2: SC2Process
        +step(actions)
        +reset()
        +get_obs()
        +get_state()
        +get_avail_agent_actions(agent_id)
        +save_replay()
        #_init_ally_unit_types()
        #_update_units()
        #_reward_battle()
    }
    
    class "StarCraft2PZEnv" {
        -env: StarCraft2Env
        -agents: list
        +reset()
        +step(actions)
        +observation_space(agent)
        +action_space(agent)
    }
    
    class "RLlibStarCraft2Env" {
        -_env: StarCraft2Env
        +observation_space: Dict
        +action_space: Discrete
        +reset()
        +step(action_dict)
    }
    
    MultiAgentEnv <|-- StarCraft2Env
    StarCraft2Env <.. StarCraft2PZEnv: wraps
    StarCraft2Env <.. RLlibStarCraft2Env: wraps
```

The core component is the `StarCraft2Env` class that inherits from the abstract `MultiAgentEnv` interface. This environment communicates with the StarCraft II game engine using the SC2 API. SMAC provides framework-specific wrappers (`StarCraft2PZEnv` for PettingZoo and `RLlibStarCraft2Env` for RLlib) to facilitate integration with popular reinforcement learning frameworks.

Sources: [README.md:13-15](), [docs/smac.md:128-130]()

## Environment Interaction Flow

The following diagram illustrates how agents interact with the SMAC environment:

```mermaid
sequenceDiagram
    participant "Agent" as Agent
    participant "StarCraft2Env" as Env
    participant "StarCraft II Game" as SC2
    
    Agent->>Env: reset()
    Env->>SC2: Initialize game state
    SC2-->>Env: Initial state
    Env-->>Agent: get_obs(), get_state(), get_avail_actions()
    
    loop Until episode ends
        Agent->>Env: step(actions)
        Env->>SC2: Execute actions
        SC2-->>Env: New game state
        Env->>Env: Calculate rewards
        Env-->>Agent: observations, rewards, done
    end
    
    Agent->>Env: close()
    Env->>SC2: Terminate game
```

A typical interaction begins with resetting the environment, which initializes the game state in StarCraft II. Then, in each step, agents:
1. Receive observations about their local view
2. Select actions from their available action set
3. Submit actions to the environment
4. Receive rewards and new observations

This cycle continues until the episode terminates, either when all units of one army are defeated or when the time limit is reached.

Sources: [README.md:151-189](), [docs/smac.md:99-119]()

## State and Observation Space

SMAC provides both local observations for each agent and a global state for centralized training approaches:

```mermaid
flowchart TD
    subgraph "Agent Observation Space"
        direction TB
        LocalObs["Local Observation"]
        UnitFeatures["Unit Features:
        - distance
        - relative x, y
        - health, shield
        - unit_type"]
        TerrainFeatures["Terrain Features:
        - height
        - walkability"]
        LastActions["Last Actions of
        Visible Allies"]
        
        LocalObs --> UnitFeatures
        LocalObs --> TerrainFeatures
        LocalObs --> LastActions
    end
    
    subgraph "Global State"
        direction TB
        State["Global State"]
        AllUnits["All Units:
        - coordinates
        - unit features"]
        UnitAttributes["Unit Attributes:
        - energy (Medivacs)
        - cooldown (others)"]
        AllActions["Last Actions of
        All Agents"]
        
        State --> AllUnits
        State --> UnitAttributes
        State --> AllActions
    end
```

Each agent receives observations limited to its sight range (9 units), creating partial observability. This includes information about visible allies and enemies, terrain features, and recent actions of visible allies. The global state, available only during centralized training, contains information about all units on the map.

Sources: [docs/smac.md:99-108]()

## Action Space

The action space in SMAC is discrete and consists of:
- Movement commands in four directions (north, south, east, west)
- Attack commands targeting specific enemy units
- Stop command
- No-operation (mandatory for dead agents)
- Heal commands for Medivac units

Agents can only attack enemies within their shooting range (6 units), which is smaller than their sight range. This constraint enforces movement before engagement and creates interesting strategic challenges.

Sources: [docs/smac.md:112-118]()

## Reward System

SMAC supports two reward structures:

| Reward Type | Description |
|-------------|-------------|
| Sparse | +1 for winning, -1 for losing an episode |
| Shaped (default) | Rewards based on damage dealt/received, units killed/lost, and battle outcome |

The shaped reward system encourages agents to learn effective combat tactics, while the sparse reward option provides a more challenging learning environment.

Sources: [docs/smac.md:120-124]()

## Scenarios and Maps

SMAC includes various combat scenarios designed to test different aspects of multi-agent coordination:

```mermaid
flowchart TD
    subgraph "SMAC Scenarios"
        direction TB
        Symmetric["Symmetric Scenarios"]
        Asymmetric["Asymmetric Scenarios"]
        MicroTrick["Micro-Trick Scenarios"]
        
        Symmetric --> Homogeneous["Homogeneous (e.g., 3m, 8m)
        - Same unit type on both sides"]
        Symmetric --> Heterogeneous["Heterogeneous (e.g., 2s3z, MMM)
        - Mixed unit types"]
        
        Asymmetric --> OutnumberedAllies["Outnumbered Allied Army
        (e.g., 5m_vs_6m, MMM2)"]
        
        MicroTrick --> FocusFire["Focus Fire (e.g., 6h_vs_8z)"]
        MicroTrick --> Kiting["Kiting (e.g., 3s_vs_5z)"]
        MicroTrick --> Positioning["Positioning (e.g., corridor)"]
    end
```

Each scenario requires different coordination strategies to succeed. Maps range from simple symmetric confrontations to complex scenarios requiring specialized micro-techniques such as focus fire, kiting, and optimal positioning.

Sources: [docs/smac.md:42-96]()

## Framework Integrations

SMAC provides integrations with popular reinforcement learning frameworks:

```mermaid
flowchart TD
    subgraph "Core SMAC"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "Framework Integrations"
        direction TB
        PZ["PettingZoo Integration
        (StarCraft2PZEnv)"]
        RL["RLlib Integration
        (RLlibStarCraft2Env)"]
    end
    
    subgraph "Example Applications"
        direction TB
        Random["Random Agents Example"]
        PZDemo["PettingZoo Examples"]
        RLlibQMIX["RLlib QMIX Example"]
        RLlibPPO["RLlib PPO Example"]
    end
    
    SC2Env --> PZ
    SC2Env --> RL
    SC2Env --> Random
    PZ --> PZDemo
    RL --> RLlibQMIX
    RL --> RLlibPPO
```

### PettingZoo Integration
The `StarCraft2PZEnv` class provides compatibility with the PettingZoo API, allowing SMAC to be used with PettingZoo-compatible algorithms and visualized with PyGame rendering.

### RLlib Integration
The `RLlibStarCraft2Env` adapter enables SMAC to work with RLlib, supporting scalable algorithms like PPO and QMIX.

Sources: [README.md:191-197]()

## Basic Usage Example

Here's how to use SMAC's core functionality:

1. Import the environment and create an instance:
```python
from smac.env import StarCraft2Env
env = StarCraft2Env(map_name="8m")
```

2. Get environment information:
```python
env_info = env.get_env_info()
n_actions = env_info["n_actions"]
n_agents = env_info["n_agents"]
```

3. Reset the environment to start an episode:
```python
env.reset()
```

4. In each step:
   - Get observations and available actions
   - Select actions for each agent
   - Execute actions and receive rewards

5. Close the environment when done:
```python
env.close()
```

For more advanced usage patterns, including framework-specific examples, see [Examples and Usage](#6).

Sources: [README.md:151-189]()

---

