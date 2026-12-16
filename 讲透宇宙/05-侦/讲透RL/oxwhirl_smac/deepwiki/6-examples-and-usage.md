<!-- source: DeepWiki mcp.deepwiki.com · repo oxwhirl/smac · page 6 Examples and Usage · fetched 2026-11-13 -->

# Examples and Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [LICENSE](LICENSE)
- [README.md](README.md)
- [smac/examples/random_agents.py](smac/examples/random_agents.py)

</details>



This document provides practical examples and tutorials for using the SMAC (StarCraft Multi-Agent Challenge) environment in different scenarios. It covers basic usage with random agents, PettingZoo integration, RLlib integration, and related usage patterns. For detailed information about the core environment, see [Core Environment](#3), and for installation instructions, see [Installation and Setup](#2).

## Basic Usage with Random Agents

The most basic way to use SMAC is with random agents, which is a good starting point to understand the environment interface.

### Environment Initialization and Basic Loop

The following workflow illustrates how to initialize a SMAC environment and run episodes with random agents:

```mermaid
flowchart TD
    subgraph "Environment Setup"
        A["Initialize StarCraft2Env"] --> B["Get environment information"]
        B --> C["Extract n_actions and n_agents"]
    end
    
    subgraph "Episode Loop"
        D["Reset environment"] --> E["Get observations and state"]
        E --> F["Select random actions"]
        F --> G["Execute step"]
        G --> H["Accumulate rewards"]
        H --> I{"Terminated?"}
        I -->|"No"| E
        I -->|"Yes"| J["End episode"]
        J --> K{"More episodes?"}
        K -->|"Yes"| D
        K -->|"No"| L["Close environment"]
    end
    
    C --> D
```

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

### Implementation Example

Here's a breakdown of the key steps for using SMAC with random agents:

1. **Initialize the environment** with a specified map
2. **Get environment information** to determine the number of actions and agents
3. **Run episodes** by resetting the environment and executing the action-observation loop

The basic API calls follow this pattern:

| Step | API Call | Description |
|------|----------|-------------|
| Initialize environment | `env = StarCraft2Env(map_name="8m")` | Creates environment with 8 Marines map |
| Get environment info | `env_info = env.get_env_info()` | Retrieves number of actions, agents, etc. |
| Reset environment | `env.reset()` | Starts a new episode |
| Get observations | `obs = env.get_obs()` | Gets agent-specific observations |
| Get global state | `state = env.get_state()` | Gets global state information |
| Get available actions | `avail_actions = env.get_avail_agent_actions(agent_id)` | Gets valid actions for an agent |
| Execute actions | `reward, terminated, _ = env.step(actions)` | Executes actions and returns results |
| Close environment | `env.close()` | Cleans up resources |

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

### Agent-Environment Interaction Sequence

The following diagram illustrates the interaction sequence between agents and the SMAC environment:

```mermaid
sequenceDiagram
    participant "Agent(s)" as Agent
    participant "StarCraft2Env" as Env
    participant "SC2 Game" as SC2
    
    Agent->>Env: Initialize(map_name="8m")
    Env->>SC2: Launch StarCraft II
    SC2-->>Env: Connection established
    
    Agent->>Env: reset()
    Env->>SC2: Reset game state
    SC2-->>Env: Initial state
    Env-->>Agent: Initial observations
    
    loop Until terminated
        Agent->>Env: get_obs()
        Env-->>Agent: Current observations
        
        Agent->>Env: get_avail_agent_actions(agent_id)
        Env-->>Agent: Available actions
        
        Agent->>Env: step(actions)
        Env->>SC2: Execute actions
        SC2-->>Env: New state
        Env->>Env: Calculate rewards
        Env-->>Agent: reward, terminated, info
    end
    
    Agent->>Env: close()
    Env->>SC2: Close game instance
```

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

## PettingZoo Integration Examples

SMAC provides integration with the PettingZoo multi-agent environment API, which allows SMAC to be used with libraries compatible with the PettingZoo interface.

### PettingZoo Wrapper Architecture

The following diagram illustrates how SMAC integrates with the PettingZoo API:

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "PettingZoo Integration"
        PZWrapper["StarCraft2PZEnv"]
        PZAPI["PettingZoo API"]
    end
    
    subgraph "User Code"
        PZAgents["PettingZoo-compatible Agents"]
    end
    
    SC2Env --> PZWrapper
    PZWrapper --> PZAPI
    PZAPI --> PZAgents
```

Sources: [README.md:195-197]()

### Using SMAC with PettingZoo

The PettingZoo integration allows you to:

1. Use the standardized PettingZoo API with SMAC environments
2. Leverage PettingZoo-compatible reinforcement learning libraries
3. Use PyGame-based environment rendering for visualization

To use SMAC with PettingZoo:

1. Import the `StarCraft2PZEnv` wrapper
2. Create an environment using the PettingZoo API
3. Interact with the environment using the PettingZoo interface

The workflow typically follows the AEC (Agent-Environment Cycle) pattern used by PettingZoo, where agents take turns interacting with the environment.

Sources: [README.md:195-197]()

## RLlib Integration Examples

SMAC provides integration with RLlib, a scalable reinforcement learning library that includes implementations of algorithms like PPO and IMPALA.

### RLlib Integration Architecture

The following diagram illustrates how SMAC integrates with RLlib:

```mermaid
flowchart TD
    subgraph "SMAC Core"
        SC2Env["StarCraft2Env"]
    end
    
    subgraph "RLlib Integration"
        RLWrapper["RLlibStarCraft2Env"]
        MaskedModel["MaskedActionsModel"]
    end
    
    subgraph "RLlib Algorithms"
        QMIX["QMIX Algorithm"]
        PPO["PPO Algorithm"]
        IMPALA["IMPALA Algorithm"]
    end
    
    SC2Env --> RLWrapper
    RLWrapper --> MaskedModel
    MaskedModel --> QMIX
    MaskedModel --> PPO
    MaskedModel --> IMPALA
```

Sources: [README.md:191-193]()

### Using SMAC with RLlib

The RLlib integration allows you to:

1. Use scalable RL algorithms with SMAC environments
2. Leverage distributed training capabilities
3. Use RLlib's built-in logging and visualization tools

The typical workflow for using SMAC with RLlib involves:

1. Creating an RLlib-compatible environment from SMAC
2. Configuring an RLlib algorithm like PPO or QMIX
3. Training the algorithm on the SMAC environment
4. Evaluating and testing the trained policy

RLlib integration is particularly useful for multi-agent algorithms like QMIX which are specifically designed for cooperative multi-agent scenarios like those in SMAC.

Sources: [README.md:191-193]()

## Saving and Watching Replays

SMAC allows you to save and watch replays of episodes, which is useful for debugging and visualizing agent behavior. For detailed information on this topic, see [Saving and Watching Replays](#7).

### Saving Replays Basic Workflow

```mermaid
flowchart TD
    A["Initialize StarCraft2Env"] --> B["Run episodes"]
    B --> C["Call env.save_replay()"]
    C --> D["Replay saved to SC2 Replays directory"]
    D --> E["Watch replay using SC2 client<br>or pysc2.bin.play"]
```

Sources: [README.md:95-117]()

## Putting It All Together

The following diagram shows the relationships between different usage patterns and integrations in SMAC:

```mermaid
flowchart TD
    subgraph "Core SMAC"
        SC2Env["StarCraft2Env"]
        RandomAgents["Random Agents Example"]
    end
    
    subgraph "Framework Integrations"
        PZ["PettingZoo Integration<br>StarCraft2PZEnv"]
        RL["RLlib Integration<br>RLlibStarCraft2Env"]
    end
    
    subgraph "External Frameworks"
        PyMARL["PyMARL<br>QMIX, COMA, etc."]
        OtherRL["Other RL Libraries"]
    end
    
    SC2Env --> RandomAgents
    SC2Env --> PZ
    SC2Env --> RL
    SC2Env --> PyMARL
    PZ --> OtherRL
    RL --> OtherRL
```

Sources: [README.md:17-19](), [README.md:146-149](), [README.md:191-197]()

## Summary of Key API Methods

The following table summarizes the key API methods available in SMAC:

| Method | Description | Usage |
|--------|-------------|-------|
| `StarCraft2Env(map_name)` | Initialize environment | Create a new SMAC environment with specified map |
| `env.reset()` | Reset environment | Start a new episode |
| `env.get_obs()` | Get observations | Retrieve agent-specific observations |
| `env.get_state()` | Get global state | Retrieve global state information |
| `env.get_avail_agent_actions(agent_id)` | Get available actions | Get valid actions for a specific agent |
| `env.step(actions)` | Execute actions | Take actions and get rewards, termination status |
| `env.close()` | Close environment | Clean up resources |
| `env.save_replay()` | Save replay | Save a replay of the current episode |
| `env.render()` | Render environment | Visualize the current environment state |

Sources: [smac/examples/random_agents.py:9-41](), [README.md:151-188]()

---

