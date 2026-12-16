<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · extra page Reacher Environment · fetched 2026-11-13 -->

# Reacher Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [p2_continuous-control/Continuous_Control.ipynb](p2_continuous-control/Continuous_Control.ipynb)
- [p2_continuous-control/README.md](p2_continuous-control/README.md)

</details>



## Purpose and Scope

This document details the Reacher environment used in the deep reinforcement learning repository. The Reacher environment is a continuous control task featuring a double-jointed robotic arm that must reach and maintain position at target locations in 3D space. This page covers the environment specifications, versions, interaction methods, and success criteria. For information about other continuous control environments like the Crawler environment, see [Crawler Environment](#3.1.2).

Sources: [p2_continuous-control/README.md:9-17]()

## Environment Overview

The Reacher environment is a Unity ML-Agents environment that simulates a double-jointed robotic arm. The arm is anchored at its base and can rotate around two joints to position its end effector (hand) in 3D space. A spherical target location appears at random positions around the arm, and the agent's goal is to move the arm's hand to the target location and maintain this position as long as possible.

### Visual Representation

```mermaid
graph TD
    subgraph "Reacher Environment"
        Base["Base (Fixed)"]
        Joint1["Joint 1 (Shoulder)"]
        Joint2["Joint 2 (Elbow)"]
        Hand["End Effector (Hand)"]
        Target["Target Location (Sphere)"]
        
        Base --> Joint1
        Joint1 --> Joint2
        Joint2 --> Hand
        
        Hand -.- Target
    end
```

Sources: [p2_continuous-control/README.md:11-15](), [p2_continuous-control/Continuous_Control.ipynb:78-85]()

## Technical Specifications

### Observation Space
The observation space consists of 33 continuous variables representing:
- Position of the arm segments
- Rotation of the joints
- Velocity of the arm
- Angular velocities of the joints

### Action Space
Each action is a 4-dimensional vector with values between -1 and 1:
- Dimensions 0-1: Torque applied to the first joint (shoulder)
- Dimensions 2-3: Torque applied to the second joint (elbow)

### Reward Structure
The agent receives a reward of +0.1 for each time step that the hand is at the target location. The task is episodic.

### Versions
The environment comes in two versions:
1. **Single-agent version**: Contains one robotic arm
2. **Multi-agent version**: Contains 20 identical, independent robotic arms in the same environment

```mermaid
graph LR
    subgraph "Reacher Environment Versions"
        SingleAgent["Single-Agent Version"]
        MultiAgent["Multi-Agent Version (20 Agents)"]
        
        SingleAgent --> |"Used for"|BasicAlgorithms["Standard RL Algorithms:
        - DDPG
        - Other single-agent methods"]
        
        MultiAgent --> |"Used for"|DistributedAlgorithms["Distributed RL Algorithms:
        - PPO
        - A3C
        - D4PG"]
    end
```

Sources: [p2_continuous-control/README.md:19-25](), [p2_continuous-control/Continuous_Control.ipynb:94-109]()

## Interacting with the Environment

### Initialization
The environment is initialized using the Unity ML-Agents interface. The environment initialization requires specifying the path to the appropriate executable for your operating system.

```python
from unityagents import UnityEnvironment
env = UnityEnvironment(file_name="path/to/Reacher.app")
```

### Environment-Agent Interaction Flow

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant E as "Reacher Environment"
    
    A->>E: Reset Environment
    E->>A: Initial State (33 dimensions)
    
    loop Episode
        A->>A: Select Action (4 dimensions)
        A->>E: Execute Action
        E->>E: Update Arm Position
        E->>E: Calculate Reward
        E->>A: Next State, Reward, Done
        
        alt If Episode Done
            A->>E: Reset Environment
        end
    end
```

### Basic Interaction Example
A basic interaction loop involves:
1. Resetting the environment to get the initial state
2. Choosing an action based on the current state
3. Sending the action to the environment
4. Receiving the next state, reward, and done status
5. Repeating until the episode ends

Sources: [p2_continuous-control/Continuous_Control.ipynb:48-73](), [p2_continuous-control/Continuous_Control.ipynb:124-146]()

## Success Criteria

The environment provides two different criteria for "solving" the task, depending on which version is used:

### Single-Agent Version
To solve the environment with a single agent, the agent must achieve an average score of +30 over 100 consecutive episodes.

### Multi-Agent Version
For the 20-agent version, the success criteria is slightly different:
- After each episode, calculate the average score across all 20 agents
- The environment is considered solved when the average of these average scores over 100 consecutive episodes is at least +30

## Environment Setup and Integration

### Environment Setup Flow

```mermaid
graph TD
    subgraph "Environment Setup"
        Download["Download Environment Binary"]
        Place["Place in p2_continuous-control/ folder"]
        Import["Import UnityEnvironment"]
        Init["Initialize Environment"]
        GetBrain["Get Default Brain"]
        Ready["Ready for Agent Interaction"]
        
        Download --> Place
        Place --> Import
        Import --> Init
        Init --> GetBrain
        GetBrain --> Ready
    end
```

### Integration with Reinforcement Learning Algorithms

The Reacher environment is designed to be used with various reinforcement learning algorithms, particularly those suitable for continuous control tasks:

| Algorithm | Description | Best For |
|-----------|-------------|----------|
| DDPG | Deep Deterministic Policy Gradient | Single-agent version |
| PPO | Proximal Policy Optimization | Multi-agent version |
| A3C | Asynchronous Advantage Actor-Critic | Multi-agent version |
| D4PG | Distributed Distributional DDPG | Multi-agent version |

The environment is part of Project 2 in the Deep Reinforcement Learning repository, focusing on continuous control tasks.

Sources: [p2_continuous-control/README.md:27-41](), [p2_continuous-control/README.md:45-62]()

## Code Interface

The following code shows how to initialize and interact with the Reacher environment:

```python
# Initialization
from unityagents import UnityEnvironment
import numpy as np

# Load the environment
env = UnityEnvironment(file_name="path/to/Reacher.app")

# Get the default brain (decision maker)
brain_name = env.brain_names[0]
brain = env.brains[brain_name]

# Reset the environment
env_info = env.reset(train_mode=True)[brain_name]

# Get environment information
num_agents = len(env_info.agents)
action_size = brain.vector_action_space_size
states = env_info.vector_observations
state_size = states.shape[1]

# Interact with the environment
scores = np.zeros(num_agents)
while True:
    actions = np.random.randn(num_agents, action_size)  # Random actions
    actions = np.clip(actions, -1, 1)                   # Clip to valid range
    env_info = env.step(actions)[brain_name]            # Execute actions
    next_states = env_info.vector_observations          # Get next states
    rewards = env_info.rewards                          # Get rewards
    dones = env_info.local_done                         # Check if episode finished
    scores += rewards                                   # Update scores
    states = next_states                                # Set current states to next states
    if np.any(dones):                                   # Exit if episode finished
        break
```

Sources: [p2_continuous-control/Continuous_Control.ipynb:19-26](), [p2_continuous-control/Continuous_Control.ipynb:65-73](), [p2_continuous-control/Continuous_Control.ipynb:127-146]()

---

