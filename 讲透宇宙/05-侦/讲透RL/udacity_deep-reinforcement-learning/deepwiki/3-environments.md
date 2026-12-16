<!-- source: DeepWiki mcp.deepwiki.com · repo udacity/deep-reinforcement-learning · page 3 Environments · fetched 2026-11-13 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Overview

This document provides a technical overview of the various environments used for training reinforcement learning agents in the Udacity Deep Reinforcement Learning repository. In reinforcement learning, an environment represents the simulated space where agents learn by taking actions, receiving observations (states), and earning rewards.

The environments in this repository come from two primary sources:
1. **Unity ML-Agents**: Used for the main projects and complex simulation environments
2. **OpenAI Gym**: Used in tutorials and benchmark implementations

For information about the specific reinforcement learning algorithms that interact with these environments, see [Reinforcement Learning Algorithms](#2).

## Environment Classification

```mermaid
graph TD
    Environments["Reinforcement Learning Environments"]
    Environments --> UnityEnvironments["Unity ML-Agents Environments"]
    Environments --> GymEnvironments["OpenAI Gym Environments"]
    
    UnityEnvironments --> ContinuousControl["Continuous Control"]
    UnityEnvironments --> MultiAgent["Multi-Agent"]
    
    ContinuousControl --> Reacher["Reacher Environment"]
    ContinuousControl --> Crawler["Crawler Environment"]
    
    MultiAgent --> Tennis["Tennis Environment"]
    MultiAgent --> Soccer["Soccer Environment"]
    
    GymEnvironments --> ClassicControl["Classic Control"]
    GymEnvironments --> Box2d["Box2d"]
    GymEnvironments --> ToyText["Toy Text"]
    
    ClassicControl --> Acrobot["Acrobot-v1"]
    ClassicControl --> Cartpole["Cartpole-v0"]
    ClassicControl --> MountainCar["MountainCar-v0"]
    ClassicControl --> Pendulum["Pendulum-v0"]
    
    Box2d --> BipedalWalker["BipedalWalker-v2"]
    Box2d --> CarRacing["CarRacing-v0"]
    Box2d --> LunarLander["LunarLander-v2"]
    
    ToyText --> FrozenLake["FrozenLake-v0"]
    ToyText --> Blackjack["Blackjack-v0"]
    ToyText --> CliffWalking["CliffWalking-v0"]
```

Sources: [README.md:14-66]()

## Environment Interfaces

The diagram below shows the typical interaction pattern between an agent and an environment:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Agent->>Environment: reset()
    Environment->>Agent: initial_state
    
    loop Training
        Agent->>Environment: action
        Environment->>Environment: internal dynamics
        Environment->>Agent: next_state, reward, done, info
        
        alt if done
            Agent->>Environment: reset()
            Environment->>Agent: initial_state
        end
    end
```

### Interface Implementations

Different environment platforms implement slightly different interfaces:

```mermaid
classDiagram
    class Environment {
        +reset() state
        +step(action) state, reward, done, info
        +render()
        +close()
    }
    
    class GymEnvironment {
        +observation_space
        +action_space
        +reset() observation
        +step(action) observation, reward, done, info
    }
    
    class UnityEnvironment {
        +brain_names
        +reset(train_mode) info
        +step(action) info
    }
    
    Environment <|-- GymEnvironment
    Environment <|-- UnityEnvironment
    
    class BrainInfo {
        +vector_observations
        +rewards
        +local_done
    }
    
    class Brain {
        +vector_observation_space_size
        +vector_action_space_size
        +vector_action_descriptions
    }
    
    UnityEnvironment --> Brain
    UnityEnvironment --> BrainInfo
```

Sources: [README.md:83-89]()

## Unity ML-Agents Environments

Unity ML-Agents is a toolkit for creating reinforcement learning environments using the Unity game engine. These environments offer rich visual scenes and complex physics simulations.

### Continuous Control Environments

#### Reacher Environment

The Reacher environment features a double-jointed arm where the agent must move the arm's hand to target locations.

- **State Space**: 33 variables including position, rotation, velocity, and angular velocities
- **Action Space**: Vector of 4 continuous values representing torque applied to joints
- **Reward**: +0.1 for each step the agent's hand is in the target location
- **Goal**: The agent must maintain its position at the target location for as many time steps as possible.

#### Crawler Environment

The Crawler environment features a four-legged creature that must learn to walk forward without falling.

- **State Space**: 117 variables including position, rotation, velocity, and angular velocities of joints
- **Action Space**: Vector of 12 continuous values representing target rotations for the joints
- **Reward**: Function of forward velocity and penalties for inefficient movements
- **Goal**: The agent must walk forward as quickly and efficiently as possible.

### Multi-Agent Environments

#### Tennis Environment

The Tennis environment consists of two agents controlling rackets to bounce a ball over a net.

- **State Space**: 8 variables per agent, including position and velocity of the ball and racket
- **Action Space**: Vector of 2 continuous values representing movement toward the net and jumping
- **Reward**: +0.1 when an agent hits the ball over the net, -0.01 when an agent lets the ball hit the ground or hits it out of bounds
- **Goal**: The agents must keep the ball in play for as long as possible.

#### Soccer Environment

The Soccer environment consists of a small team of strikers and goalies competing against each other.

- **State Space**: Vector of observations per agent, including position, velocity, and orientation
- **Action Space**: Discrete set of actions for movement and shooting/blocking
- **Reward**: Customizable based on competition objectives (e.g., +1 for scoring a goal)
- **Goal**: Strikers try to score goals while goalies try to prevent goals.

Sources: [README.md:36-41]()

## OpenAI Gym Environments

OpenAI Gym provides a standardized interface for reinforcement learning environments. This repository uses several Gym environments for teaching fundamental RL concepts.

### Environment Categories

| Category | Description | Key Environments |
|----------|-------------|-----------------|
| **Classic Control** | Classic problems from control theory | Acrobot, Cartpole, MountainCar, Pendulum |
| **Box2d** | More complex physics using Box2D engine | BipedalWalker, CarRacing, LunarLander |
| **Toy Text** | Simple text-based environments | FrozenLake, Blackjack, CliffWalking |

### Notable Gym Environments

| Environment | Category | State Space | Action Space | Goal |
|-------------|----------|------------|--------------|------|
| Cartpole-v0 | Classic Control | 4 variables (position, velocity, angle, rotation) | 1 discrete value (left/right) | Balance a pole on a moving cart |
| MountainCar-v0 | Classic Control | 2 variables (position, velocity) | 1 discrete value (left, right, neutral) | Drive up a mountain |
| Pendulum-v0 | Classic Control | 3 variables (angle, angular velocity) | 1 continuous value (torque) | Keep pendulum upright |
| BipedalWalker-v2 | Box2d | 24 variables (lidar, joints, etc.) | 4 continuous values (joint torques) | Walk forward without falling |
| LunarLander-v2 | Box2d | 8 variables (position, velocity, angle, etc.) | 4 discrete values (engine thrusters) | Land safely on a landing pad |

Sources: [README.md:47-65]()

## Environment Usage in the Repository

The repository uses these environments in different contexts:

```mermaid
graph TD
    subgraph "Repository Structure"
        Tutorials["Tutorials"]
        Projects["Projects/Labs"]
        Benchmarks["OpenAI Gym Benchmarks"]
    end
    
    subgraph "Environment Usage"
        GymEnvs["OpenAI Gym Environments"]
        UnityEnvs["Unity ML-Agents Environments"]
    end
    
    Tutorials -->|"Uses for teaching algorithms"| GymEnvs
    Projects -->|"Uses for applied projects"| UnityEnvs
    Benchmarks -->|"Uses for performance comparison"| GymEnvs
    
    subgraph "Algorithms"
        BasicAlgs["Basic RL Algorithms"]
        DeepAlgs["Deep RL Algorithms"]
    end
    
    BasicAlgs -->|"Tested on"| GymEnvs
    DeepAlgs -->|"Tested on"| GymEnvs
    DeepAlgs -->|"Applied to"| UnityEnvs
```

Sources: [README.md:14-41]()

## Environment Setup and Usage

Setting up and using environments follows different patterns depending on the platform:

### OpenAI Gym Setup

```python
# Standard Gym setup pattern
import gym
env = gym.make('CartPole-v0')
state = env.reset()

# Training loop
for episode in range(num_episodes):
    state = env.reset()
    done = False
    while not done:
        action = agent.act(state)
        next_state, reward, done, info = env.step(action)
        agent.learn(state, action, reward, next_state, done)
        state = next_state
```

### Unity ML-Agents Setup

```python
# Unity ML-Agents setup pattern
from unityagents import UnityEnvironment
env = UnityEnvironment(file_name="Reacher.app")
brain_name = env.brain_names[0]
brain = env.brains[brain_name]

# Training loop
for episode in range(num_episodes):
    env_info = env.reset(train_mode=True)[brain_name]
    states = env_info.vector_observations
    scores = np.zeros(len(env_info.agents))
    while True:
        actions = agent.act(states)
        env_info = env.step(actions)[brain_name]
        next_states = env_info.vector_observations
        rewards = env_info.rewards
        dones = env_info.local_done
        agent.learn(states, actions, rewards, next_states, dones)
        states = next_states
        scores += rewards
        if np.any(dones):
            break
```

Sources: [README.md:67-103]()

## Environment Properties Summary

| Environment | Source | Type | State Space | Action Space | Multi-Agent? |
|-------------|--------|------|------------|--------------|--------------|
| Reacher | Unity ML-Agents | Continuous Control | 33 variables | 4 continuous values | Optional (1 or 20 agents) |
| Crawler | Unity ML-Agents | Continuous Control | 117 variables | 12 continuous values | No |
| Tennis | Unity ML-Agents | Competitive | 8 variables per agent | 2 continuous values | Yes (2 agents) |
| Soccer | Unity ML-Agents | Competitive | Variable | Discrete actions | Yes (multiple agents) |
| Cartpole-v0 | OpenAI Gym | Classic Control | 4 variables | 1 discrete value | No |
| Pendulum-v0 | OpenAI Gym | Classic Control | 3 variables | 1 continuous value | No |
| BipedalWalker-v2 | OpenAI Gym | Box2d | 24 variables | 4 continuous values | No |
| LunarLander-v2 | OpenAI Gym | Box2d | 8 variables | 4 discrete values | No |

Sources: [README.md:36-65]()

## Installation and Dependencies

To use the environments, specific dependencies must be installed:

1. For OpenAI Gym environments:
   - Install OpenAI Gym with `pip install gym`
   - Install the classic control and box2d environment groups

2. For Unity ML-Agents environments:
   - Download the pre-compiled environment binaries from the Udacity course resources
   - Place these binaries in the appropriate project directories

For detailed installation instructions, see [Setup and Resources](#5).

Sources: [README.md:67-103]()

---

