<!-- source: DeepWiki mcp.deepwiki.com · repo andri27-ts/Reinforcement-Learning · page 3 Environments · fetched 2026-12-07 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [images/logo6.png](images/logo6.png)

</details>



This page provides an overview of the various environments used within the repository for testing and evaluating different reinforcement learning algorithms. Each environment presents unique challenges and characteristics, making them suitable for specific learning algorithms as part of the 60-day reinforcement learning challenge curriculum.

For information about the algorithms applied to these environments, see [Algorithms](#2).

## Core Concepts

In reinforcement learning, environments represent the worlds in which agents interact. They define:

1. **State Space**: The set of possible observations an agent can receive
2. **Action Space**: The set of possible actions an agent can take
3. **Reward Function**: How the agent is rewarded or penalized
4. **Transition Dynamics**: How states change based on actions

All environments in this repository follow the OpenAI Gym interface, which provides a standardized way for agents to interact with environments.

## Environment-Agent Interface

The diagram below illustrates the standard interaction pattern between agents and environments:

```mermaid
flowchart LR
    agent["Agent"] -->|"action"| env["Environment"]
    env -->|"state, reward, done, info"| agent
    agent -->|"updates"| policy["Policy/Value Function"]
    policy -->|"action selection"| agent
```

Sources:
- README.md

## Environment Progression

The repository follows a curriculum that pairs specific environments with algorithms in increasing complexity:

```mermaid
flowchart LR
    flake["FrozenLake"] -->|"Week 2: Q-learning"| pong["Atari Pong"]
    pong -->|"Week 3: DQN"| pole["CartPole"]
    pole -->|"Week 4: Policy Gradients"| walker["BipedalWalker"]
    walker -->|"Week 5: PPO"| lander["LunarLander"]
    lander -->|"Week 6: Evolution Strategies"| ant["RoboschoolAnt"]
```

Sources:
- README.md

## Environment Characteristics

Each environment has different characteristics that make it suitable for demonstrating specific reinforcement learning concepts and algorithms:

| Environment    | State Space   | Action Space  | Algorithm Used           | Week |
|----------------|---------------|---------------|--------------------------|------|
| FrozenLake     | Discrete      | Discrete      | Q-Learning               | 2    |
| Atari Pong     | Image (Pixels)| Discrete      | DQN and variants         | 3    |
| CartPole       | Continuous    | Discrete      | REINFORCE & A2C          | 4    |
| BipedalWalker  | Continuous    | Continuous    | PPO                      | 5    |
| LunarLander    | Continuous    | Continuous/Discrete | Evolution Strategies     | 6    |
| RoboschoolAnt  | Continuous    | Continuous    | Model-Based RL           | 7    |

Sources:
- README.md

## Environment Implementation Details

```mermaid
flowchart TD
    subgraph "OpenAI Gym Environments"
        direction LR
        gym["gym.Env Base Class"] --> flake["FrozenLake-v0"]
        gym --> atari["AtariEnv"]
        gym --> pole["CartPole-v0"]
        gym --> walker["BipedalWalker-v2"]
        gym --> lander["LunarLander-v2"]
        gym --> robo["RoboschoolAnt-v1"]
        
        atari --> wrappers["AtariWrappers"]
        wrappers --> pong["PongNoFrameskip-v4"]
    end
    
    subgraph "Repository Implementation"
        direction TB
        qlearn["Q-learning (Week2)"] --> flake
        dqn["DQN (Week3)"] --> pong
        pg["Policy Gradients (Week4)"] --> pole
        ppo["PPO (Week5)"] --> walker
        es["Evolution Strategies (Week6)"] --> lander
        mbrl["Model-Based RL (Week7)"] --> robo
    end
```

Sources:
- README.md

## Environment Details

### FrozenLake

A grid-world environment where the agent must navigate from the start to a goal without falling into holes.

- **State Space**: 16 discrete states (4x4 grid)
- **Action Space**: 4 discrete actions (left, down, right, up)
- **Challenge**: Slippery dynamics make optimal paths difficult
- **Implementation**: Used in Week 2 for demonstrating tabular Q-learning

**For more details, see [FrozenLake (Q-Learning)](#3.1)**

Sources:
- Week2/frozenlake_Qlearning.ipynb

### Atari Games (Pong)

The classic Atari game Pong, where the agent controls a paddle to bounce a ball back to an opponent.

- **State Space**: Raw pixel inputs (preprocessed with wrappers)
- **Action Space**: Discrete game actions
- **Challenge**: Learning directly from high-dimensional visual inputs
- **Implementation**: Used in Week 3 for Deep Q-Network and its variants

**For more details, see [Atari Games (DQN)](#3.2)**

Sources:
- Week3/

### CartPole

A pole balancing on a cart, where the agent must move the cart to keep the pole upright.

- **State Space**: 4 continuous values (cart position, velocity, pole angle, pole angular velocity)
- **Action Space**: 2 discrete actions (move left, move right)
- **Challenge**: Balance the pole for as long as possible
- **Implementation**: Used in Week 4 for REINFORCE and A2C algorithms

**For more details, see [CartPole (Policy Gradients)](#3.3)**

Sources:
- Week4/

### BipedalWalker

A robot with two legs that must learn to walk efficiently.

- **State Space**: Continuous values representing joint positions, velocities, and lidar readings
- **Action Space**: Continuous actions for joint torques
- **Challenge**: Coordinating multiple joints for smooth walking
- **Implementation**: Used in Week 5 for PPO algorithm

**For more details, see [BipedalWalker (PPO)](#3.4)**

Sources:
- Week5/

### LunarLander

A spacecraft that must land safely on a landing pad.

- **State Space**: 8 continuous values (position, velocity, angle, etc.)
- **Action Space**: Continuous or discrete depending on version (main engine, side thrusters)
- **Challenge**: Landing safely with limited fuel and complex physics
- **Implementation**: Used in Week 6 for Evolution Strategies

**For more details, see [LunarLander (ES)](#3.5)**

Sources:
- Week6/

### RoboschoolAnt

A 3D robot with multiple joints that must learn to walk efficiently.

- **State Space**: High-dimensional continuous values (joint positions, velocities, etc.)
- **Action Space**: Continuous actions for joint torques
- **Challenge**: Learning coordinated movement with many degrees of freedom
- **Implementation**: Used in Week 7 for Model-Based Reinforcement Learning

**For more details, see [RoboschoolAnt (Model-Based RL)](#3.6)**

Sources:
- Week7/

## Environment Wrappers

For certain environments, especially Atari games, the repository uses wrappers to preprocess observations, modify rewards, or handle frame skipping. These wrappers help standardize the environment interface and make learning more efficient.

```mermaid
flowchart TD
    env["Original Environment"] --> wrap1["FrameStack Wrapper"]
    wrap1 --> wrap2["Reward Clipping Wrapper"]
    wrap2 --> wrap3["Observation Preprocessing"]
    wrap3 --> agent["Agent"]
    
    subgraph "Example: Atari Wrappers"
        direction LR
        raw["Raw Atari Frames"] --> gray["Grayscale Conversion"]
        gray --> resize["Resize (84x84)"]
        resize --> stack["Stack 4 Frames"]
        stack --> norm["Normalize Values"]
    end
```

Sources:
- README.md

## Using Environments in the Repository

Each environment is integrated with its corresponding algorithm implementation in the weekly project folders. The repository follows a standard pattern for environment initialization and interaction:

1. **Environment Setup**: Create and configure the environment
2. **Agent Initialization**: Initialize the agent with environment parameters
3. **Training Loop**: Run episodes where the agent interacts with the environment
4. **Evaluation**: Test the trained agent's performance

This pattern is consistent across all projects, with environment-specific adaptations where needed.

Sources:
- README.md

---

