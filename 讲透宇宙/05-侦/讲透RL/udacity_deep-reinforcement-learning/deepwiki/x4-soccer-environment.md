<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · extra page Soccer Environment · fetched 2026-11-13 -->

# Soccer Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p3_collab-compet/README.md](p3_collab-compet/README.md)
- [p3_collab-compet/Soccer.ipynb](p3_collab-compet/Soccer.ipynb)

</details>



## Purpose and Overview

This document details the Soccer environment, an advanced multi-agent reinforcement learning environment in the deep reinforcement learning repository. The Soccer environment is included as an optional challenge within Project 3: Collaboration and Competition, providing a more complex scenario beyond the Tennis environment.

The Soccer environment simulates a simplified soccer game where agents must learn both competitive and collaborative behaviors. If you're looking for information about other multi-agent environments like the Tennis environment, see [Tennis Environment](#3.2.1).

Sources: [p3_collab-compet/README.md:44-52]()

## Environment Description

The Soccer environment consists of a simulated soccer field where two teams compete against each other. Each team has both striker and goalie agents that must learn different strategies based on their roles. The environment is built using Unity ML-Agents, which provides a flexible framework for training intelligent agents.

### Environment Structure

```mermaid
graph TD
    subgraph "Soccer Environment Structure"
        Environment["SoccerEnvironment"]
        
        Environment --> Brains["Brain Types"]
        Environment --> Field["Soccer Field"]
        Environment --> Teams["Teams"]
        
        Brains --> GoalieBrain["GoalieBrain"]
        Brains --> StrikerBrain["StrikerBrain"]
        
        Teams --> BlueTeam["BlueTeam"]
        Teams --> PurpleTeam["PurpleTeam"]
        
        BlueTeam --> BlueGoalies["BlueGoalies"]
        BlueTeam --> BlueStrikers["BlueStrikers"]
        
        PurpleTeam --> PurpleGoalies["PurpleGoalies"]
        PurpleTeam --> PurpleStrikers["PurpleStrikers"]
    end
```

The Soccer environment is structured with two distinct "brain" types that control different types of agents:

1. **Goalie Brain**: Controls agents whose primary objective is to defend their goal
2. **Striker Brain**: Controls agents whose primary objective is to score goals

Each agent receives observations about the environment and must learn appropriate actions based on these observations to maximize team performance.

Sources: [p3_collab-compet/Soccer.ipynb:61-79]()

## State and Action Spaces

The Soccer environment features different state and action spaces for the goalie and striker agents, reflecting their distinct roles in the game.

### State Spaces

Each agent receives a unique observation vector that contains information about its position, the positions of other agents, and the ball. These observations are structured as continuous vector states.

```mermaid
graph LR
    subgraph "Soccer Environment State Spaces"
        State["State Observation"]
        
        State --> GState["Goalie State Vector"]
        State --> SState["Striker State Vector"]
        
        GState --> GPosVel["Position & Velocity"]
        GState --> GBallInfo["Ball Information"]
        GState --> GOtherAgents["Other Agents Information"]
        
        SState --> SPosVel["Position & Velocity"]
        SState --> SBallInfo["Ball Information"]
        SState --> SOtherAgents["Other Agents Information"]
    end
```

The exact state size for each agent type can be determined at runtime using the following code:

- Goalie state size: [p3_collab-compet/Soccer.ipynb:113-115]()
- Striker state size: [p3_collab-compet/Soccer.ipynb:116-118]()

### Action Spaces

Both agent types can perform continuous actions, but the action space sizes may differ:

| Agent Type | Action Space | Description |
|------------|--------------|-------------|
| Goalie     | Continuous   | Actions likely include movement and blocking behaviors |
| Striker    | Continuous   | Actions likely include movement and ball control behaviors |

The action space sizes can be queried programmatically as shown in the notebook:

- Goalie action size: [p3_collab-compet/Soccer.ipynb:107-108]()
- Striker action size: [p3_collab-compet/Soccer.ipynb:109-110]()

Sources: [p3_collab-compet/Soccer.ipynb:97-118]()

## Agent Interaction and Environment Dynamics

The Soccer environment represents a complex multi-agent scenario with both cooperative and competitive elements. The interaction flow in the environment follows the standard reinforcement learning loop, with some adaptations for the multi-agent setting.

```mermaid
sequenceDiagram
    participant G as "Goalie Agents"
    participant S as "Striker Agents"
    participant E as "Environment"
    
    E->>G: Initial State (g_states)
    E->>S: Initial State (s_states)
    
    loop Each Time Step
        G->>G: Select Actions (g_actions)
        S->>S: Select Actions (s_actions)
        
        G->>E: Submit Actions
        S->>E: Submit Actions
        
        E->>E: Update Environment
        
        E->>G: Next States (g_next_states)
        E->>S: Next States (s_next_states)
        
        E->>G: Rewards (g_rewards)
        E->>S: Rewards (s_rewards)
        
        E->>G: Done Signal
        E->>S: Done Signal
    end
```

### Reward Structure

The reward structure in the Soccer environment is designed to encourage appropriate behaviors for both goalie and striker agents:

- Goalies receive positive rewards for blocking shots and negative rewards for allowing goals
- Strikers receive positive rewards for scoring goals and may receive negative rewards for missing shots or losing possession

The exact reward calculations are handled internally by the Unity environment. The rewards can be accessed as shown in:
[p3_collab-compet/Soccer.ipynb:159-162]()

Sources: [p3_collab-compet/Soccer.ipynb:140-174]()

## Using the Environment

### Environment Setup

To use the Soccer environment, you first need to download the appropriate version for your operating system and properly initialize it:

```mermaid
graph TB
    subgraph "Soccer Environment Setup Process"
        Download["Download Environment"]
        Install["Install Dependencies"]
        Initialize["Initialize Environment"]
        Setup["Setup Brain Names"]
        
        Download --> Install
        Install --> Initialize
        Initialize --> Setup
        
        Setup --> GetGoalieBrain["Get Goalie Brain"]
        Setup --> GetStrikerBrain["Get Striker Brain"]
    end
```

The environment can be downloaded from the links provided in:
[p3_collab-compet/README.md:54-59]()

### Initializing the Environment

The environment is initialized using the UnityEnvironment class:

```python
from unityagents import UnityEnvironment
env = UnityEnvironment(file_name="path/to/Soccer_environment")
```

After initialization, you need to set up the brain names and access the brain objects:

```python
# Print the brain names
print(env.brain_names)

# Set the goalie brain
g_brain_name = env.brain_names[0]
g_brain = env.brains[g_brain_name]

# Set the striker brain
s_brain_name = env.brain_names[1]
s_brain = env.brains[s_brain_name]
```

Sources: [p3_collab-compet/Soccer.ipynb:24-79]()

### Interacting with the Environment

To interact with the environment, you follow these steps:

1. Reset the environment to get initial states
2. Select actions for both goalie and striker agents
3. Send actions to the environment
4. Receive next states, rewards, and done signals
5. Repeat until episode is complete

Example code for interacting with the environment is demonstrated in:
[p3_collab-compet/Soccer.ipynb:140-174]()

### Training Considerations

When training agents in this environment:

- Set `train_mode=True` when resetting the environment for training
- You'll likely need to implement a multi-agent reinforcement learning algorithm such as MADDPG (Multi-Agent Deep Deterministic Policy Gradient)
- Consider the challenge of balancing exploration vs. exploitation in a competitive multi-agent setting
- The environment is considered solved when your agents demonstrate effective soccer playing strategies

Sources: [p3_collab-compet/Soccer.ipynb:197-202]()

## Implementation Considerations

When implementing a solution for the Soccer environment, several factors should be considered:

1. **Algorithm Selection**: The complex multi-agent nature of this environment typically requires advanced algorithms like MADDPG or other multi-agent RL approaches
2. **Agent Architecture**: Different network architectures may be appropriate for goalie vs. striker agents due to their different roles
3. **Training Strategy**: Consider curriculum learning approaches, starting with simple behaviors before tackling the full complexity of the game
4. **Experience Replay**: Using shared or separate replay buffers for different agent types can impact learning
5. **Reward Shaping**: You may need to augment the environment's rewards with additional shaped rewards to guide learning

This environment represents an advanced challenge in multi-agent reinforcement learning, building on concepts explored in other environments within the repository.

Sources: [p3_collab-compet/README.md:49-52](), [p3_collab-compet/Soccer.ipynb:197-202]()

---

