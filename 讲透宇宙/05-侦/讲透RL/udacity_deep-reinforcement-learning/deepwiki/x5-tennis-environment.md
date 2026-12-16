<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · extra page Tennis Environment · fetched 2026-11-13 -->

# Tennis Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p3_collab-compet/README.md](p3_collab-compet/README.md)
- [p3_collab-compet/Tennis.ipynb](p3_collab-compet/Tennis.ipynb)

</details>



This page documents the Tennis environment used in Project 3: Collaboration and Competition of the Deep Reinforcement Learning repository. It describes the technical specifications, interfaces, and usage patterns for this multi-agent Unity ML-Agents environment where two agents compete in a tennis match.

For information about other multi-agent environments like Soccer, see [Soccer Environment](#3.2.2).

## Overview

The Tennis environment provides a simulated tennis court where two agents control rackets to bounce a ball over a net. This environment demonstrates principles of multi-agent reinforcement learning with continuous action spaces and serves as a testbed for implementing algorithms that can learn cooperative-competitive behaviors.

```mermaid
graph TD
    subgraph "Tennis Environment"
        Environment["Unity Tennis Environment"]
        Agent1["Agent 1 (Racket 1)"]
        Agent2["Agent 2 (Racket 2)"]
        Ball["Ball"]
        Net["Net"]
        
        Environment --> Agent1
        Environment --> Agent2
        Environment --> Ball
        Environment --> Net
        
        Agent1 -.-> Ball
        Agent2 -.-> Ball
        Ball -.-> Net
    end
```

Sources: [p3_collab-compet/README.md:11-17](), [p3_collab-compet/Tennis.ipynb:79-83]()

## Environment Specifications

### Agents and Task

The environment consists of two racket-wielding agents that play tennis across a net. The objective for each agent is to keep the ball in play by hitting it over the net. The task is episodic, meaning it has distinct endpoints when certain conditions are met (such as the ball going out of bounds or hitting the ground).

### Observation Space

Each agent receives its own local observation consisting of 8 variables that represent:
- Position of the racket
- Velocity of the racket
- Position of the ball
- Velocity of the ball

The observation is a vector with 8 continuous values provided to each agent at every time step.

### Action Space

Each agent can perform 2 continuous actions:
1. Movement toward or away from the net (horizontal movement)
2. Jumping (vertical movement)

All action values must be in the range [-1, 1].

### Reward Structure

The reward system incentivizes agents to keep the ball in play:
- +0.1 reward when an agent hits the ball over the net
- -0.01 reward when an agent lets the ball hit the ground or hits it out of bounds

```mermaid
flowchart TD
    Start["Agent Action"] --> Decision{"Ball State?"}
    Decision -->|"Hit over net"| Reward1["Reward +0.1"]
    Decision -->|"Hit ground or out of bounds"| Reward2["Reward -0.01"]
    Reward1 --> NextState["Next State"]
    Reward2 --> NextState
```

Sources: [p3_collab-compet/README.md:15-17](), [p3_collab-compet/Tennis.ipynb:81-83]()

## Environment Interface

The Tennis environment is implemented using Unity ML-Agents and follows the standard interface for Unity environments in this repository.

### Initialization

To use the environment, first initialize it with the appropriate binary file for your operating system:

```mermaid
sequenceDiagram
    participant P as "Python Script"
    participant E as "UnityEnvironment"
    participant B as "Brain"
    participant A as "Agents"
    
    P->>E: "Initialize(file_name=Tennis.app)"
    E->>P: "Return environment instance"
    P->>E: "Get brain_name = env.brain_names[0]"
    P->>E: "Get brain = env.brains[brain_name]"
    P->>E: "Reset(train_mode=True)[brain_name]"
    E->>A: "Reset state"
    A->>P: "Return initial state observations"
```

Sources: [p3_collab-compet/Tennis.ipynb:23-25](), [p3_collab-compet/Tennis.ipynb:70-72]()

### Core Methods and Properties

The environment provides these key methods and properties:

| Method/Property | Description |
|-----------------|-------------|
| `reset(train_mode=True)` | Resets the environment and returns the initial state |
| `step(actions)` | Takes a step using the provided actions and returns the results |
| `close()` | Closes the environment |
| `brain_names` | List of available brain names in the environment |
| `brains` | Dictionary of brains, accessed by brain name |

### Environment Information Structure

When resetting or stepping through the environment, it returns an `env_info` object with these properties:

| Property | Description |
|----------|-------------|
| `vector_observations` | State observations for each agent |
| `rewards` | Rewards received by each agent |
| `local_done` | Boolean flags indicating if episode is done for each agent |
| `agents` | List of agent IDs |

Sources: [p3_collab-compet/Tennis.ipynb:94-109](), [p3_collab-compet/Tennis.ipynb:131-146]()

## Agent-Environment Interaction

The following diagram illustrates how agents interact with the Tennis environment:

```mermaid
flowchart TD
    subgraph "Agent-Environment Loop"
        Init["Initialize Environment"] --> Reset["Reset Environment"]
        Reset --> State["Receive Initial States"]
        State --> SelectAction["Select Actions\nactions = model(states)"]
        SelectAction --> ClipAction["Clip Actions to [-1,1]"]
        ClipAction --> Step["Environment Step\nenv_info = env.step(actions)"]
        Step --> NextState["Receive Next States\nnext_states = env_info.vector_observations"]
        NextState --> Reward["Receive Rewards\nrewards = env_info.rewards"]
        NextState --> Done["Check if Done\ndones = env_info.local_done"]
        Done -->|"Not Done"| UpdateState["Set states = next_states"]
        UpdateState --> SelectAction
        Done -->|"Done"| End["End Episode"]
    end
```

Sources: [p3_collab-compet/Tennis.ipynb:131-146]()

## Solving the Environment

The Tennis environment is considered solved when the agents achieve an average score of +0.5 over 100 consecutive episodes.

### Scoring Mechanism

1. After each episode, sum the rewards each agent received (without discounting)
2. Take the maximum of these two sums as the episode score
3. Calculate the average of these episode scores over the last 100 episodes
4. When this average reaches +0.5 or higher, the environment is considered solved

```mermaid
flowchart LR
    subgraph "Scoring System"
        R1["Agent 1 Rewards"]
        R2["Agent 2 Rewards"]
        Sum1["Sum Agent 1 Rewards"]
        Sum2["Sum Agent 2 Rewards"]
        Max["Max(Sum1, Sum2)"]
        Avg["Average over 100 episodes"]
        Goal["Goal: Average ≥ 0.5"]
        
        R1 --> Sum1
        R2 --> Sum2
        Sum1 --> Max
        Sum2 --> Max
        Max --> Avg
        Avg --> Goal
    end
```

Sources: [p3_collab-compet/README.md:19-24]()

## Using the Environment in Code

This section demonstrates the basic pattern for interacting with the Tennis environment:

### Basic Interaction Loop

```python
# Initialize environment
env = UnityEnvironment(file_name="Tennis.app")
brain_name = env.brain_names[0]
brain = env.brains[brain_name]

# Reset environment
env_info = env.reset(train_mode=True)[brain_name]
states = env_info.vector_observations
num_agents = len(env_info.agents)
action_size = brain.vector_action_space_size
scores = np.zeros(num_agents)

# Action-observation loop
while True:
    actions = np.random.randn(num_agents, action_size)  # Replace with your agent's policy
    actions = np.clip(actions, -1, 1)                   # All actions between -1 and 1
    env_info = env.step(actions)[brain_name]            # Send actions to environment
    next_states = env_info.vector_observations          # Get next states
    rewards = env_info.rewards                          # Get rewards
    dones = env_info.local_done                         # Check if episode is done
    scores += rewards                                   # Update scores
    states = next_states                                # Update states
    
    if np.any(dones):                                   # Exit loop if episode is done
        break
```

Sources: [p3_collab-compet/Tennis.ipynb:131-146]()

## Additional Resources

The Tennis environment is part of the Unity ML-Agents toolkit's example environments. It can be downloaded from the repository for different operating systems:

- Linux: `Tennis_Linux.zip`
- Mac OSX: `Tennis.app.zip`
- Windows (32-bit): `Tennis_Windows_x86.zip`
- Windows (64-bit): `Tennis_Windows_x86_64.zip`

There is also a headless version available for training on cloud platforms without visualization requirements.

Sources: [p3_collab-compet/README.md:28-38]()

---

