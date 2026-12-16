<!-- source: DeepWiki mcp.deepwiki.com · repo PaddlePaddle/PARL · page 5 Tutorial Examples · fetched 2026-11-13 -->

# Tutorial Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/DDPG/mujoco_agent.py](examples/DDPG/mujoco_agent.py)
- [examples/DDPG/mujoco_model.py](examples/DDPG/mujoco_model.py)
- [examples/DDPG/train.py](examples/DDPG/train.py)
- [examples/DQN/train.py](examples/DQN/train.py)
- [examples/OAC/train.py](examples/OAC/train.py)
- [examples/QuickStart/train.py](examples/QuickStart/train.py)
- [examples/SAC/train.py](examples/SAC/train.py)
- [examples/TD3/train.py](examples/TD3/train.py)
- [examples/tutorials/README.md](examples/tutorials/README.md)
- [examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py](examples/tutorials/homework/lesson2/q_learning_frozenlake/train.py)
- [examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py](examples/tutorials/homework/lesson2/sarsa_frozenlake/train.py)
- [examples/tutorials/homework/lesson3/dqn_mountaincar/train.py](examples/tutorials/homework/lesson3/dqn_mountaincar/train.py)
- [examples/tutorials/homework/lesson4/policy_gradient_pong/train.py](examples/tutorials/homework/lesson4/policy_gradient_pong/train.py)
- [examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py](examples/tutorials/homework/lesson5/ddpg_quadrotor/train.py)
- [examples/tutorials/lesson1/gridworld.py](examples/tutorials/lesson1/gridworld.py)
- [examples/tutorials/lesson2/q_learning/train.py](examples/tutorials/lesson2/q_learning/train.py)
- [examples/tutorials/lesson2/sarsa/train.py](examples/tutorials/lesson2/sarsa/train.py)
- [examples/tutorials/lesson3/dqn/train.py](examples/tutorials/lesson3/dqn/train.py)
- [examples/tutorials/lesson4/policy_gradient/train.py](examples/tutorials/lesson4/policy_gradient/train.py)
- [examples/tutorials/lesson5/ddpg/train.py](examples/tutorials/lesson5/ddpg/train.py)
- [examples/tutorials/parl2_dygraph/README.md](examples/tutorials/parl2_dygraph/README.md)
- [examples/tutorials/parl2_dygraph/requirements.txt](examples/tutorials/parl2_dygraph/requirements.txt)
- [examples/tutorials/requirements.txt](examples/tutorials/requirements.txt)
- [parl/algorithms/__init__.py](parl/algorithms/__init__.py)

</details>



## Purpose and Scope

The Tutorial Examples are a structured collection of reinforcement learning implementations designed to help practitioners gain hands-on experience with the PARL framework. These examples progress from basic tabular methods to complex deep reinforcement learning algorithms, serving as both educational material and practical reference implementations.

For information about the PARL Core Architecture that these examples build upon, see [Core Architecture](#2). For details on the distributed computing capabilities used in some advanced examples, see [Distributed Computing with XPARL](#3).

## Tutorial Structure

PARL's tutorial examples are organized as a progressive learning path, structured in five lessons that gradually build in complexity:

```mermaid
flowchart TD
    subgraph "Tutorial Progression"
        direction TB
        L1["Lesson 1: RL Introduction"] --> L2["Lesson 2: Tabular Methods"]
        L2 --> L3["Lesson 3: Neural Network Methods"]
        L3 --> L4["Lesson 4: Policy Gradient Methods"]
        L4 --> L5["Lesson 5: Continuous Action Methods"]
        
        L1 -.- E1["GridWorld Environment"]
        L2 -.- E2["Sarsa & Q-learning<br>CliffWalking/FrozenLake"]
        L3 -.- E3["DQN<br>CartPole/MountainCar"]
        L4 -.- E4["Policy Gradient<br>CartPole/Pong"]
        L5 -.- E5["DDPG<br>Continuous CartPole/Quadrotor"]
    end
```

Sources: [examples/tutorials/README.md:9-22]()

Each lesson contains:
- Core examples demonstrating the main algorithm
- Homework assignments that apply the same algorithm to more challenging environments

## Framework Versions

The tutorial examples are available in two framework versions:

| Version | Description | Required Dependencies |
|---------|-------------|----------------------|
| Static Graph | Original tutorial version | paddlepaddle==1.8.5, parl==1.3.1/1.4 |
| Dynamic Graph | Updated version (lessons 3-5) | paddlepaddle==2.2.0, parl==2.0.3 |

```mermaid
flowchart LR
    subgraph "PARL Versions"
        SG["Static Graph<br>Original Version<br>(All Lessons)"] 
        DG["Dynamic Graph<br>Updated Version<br>(Lessons 3-5)"]
    end
    
    SG --- L1_SG["Lesson 1-2:<br>Tabular Methods<br>(No Neural Networks)"]
    SG --- L3_SG["Lesson 3-5:<br>DQN, PG, DDPG<br>(Static Graph)"]
    
    DG --- L3_DG["Lesson 3-5:<br>DQN, PG, DDPG<br>(Dynamic Graph)"]
    
    L1_SG --- CommonEnv["Common Environments:<br>GridWorld, CartPole, etc."]
    L3_SG --- CommonEnv
    L3_DG --- CommonEnv
```

Sources: [examples/tutorials/README.md:5-6](), [examples/tutorials/parl2_dygraph/README.md:1-13]()

## Example Implementation Structure

Each algorithm example follows a consistent implementation pattern that mirrors PARL's core Model-Algorithm-Agent architecture:

```mermaid
flowchart TB
    subgraph "Example Structure"
        direction TB
        Model["model.py<br>(Neural Network)"] --> Algorithm["algorithm.py<br>(Learning Method)"]
        Algorithm --> Agent["agent.py<br>(Environment Interface)"]
        Agent --> Train["train.py<br>(Main Script)"]
        
        ReplayMemory["replay_memory.py<br>(For Experience Replay)"] --> Train
        Environment["Environment<br>(Gym/Custom)"] --> Train
        
        Train --> Run["run_episode()"]
        Train --> Evaluate["evaluate()"]
    end
```

Sources: [examples/tutorials/lesson3/dqn/train.py:31-35](), [examples/tutorials/lesson4/policy_gradient/train.py:30-32](), [examples/tutorials/lesson5/ddpg/train.py:30-34]()

## Key Examples Overview

### Tabular Methods (Lesson 2)

Lesson 2 introduces fundamental RL algorithms that use tabular representations (Q-tables):

| Algorithm | Example | Environment | Key Features |
|-----------|---------|-------------|-------------|
| Q-learning | lesson2/q_learning | CliffWalking | Off-policy learning |
| Sarsa | lesson2/sarsa | CliffWalking | On-policy learning |
| Q-learning (homework) | homework/lesson2/q_learning_frozenlake | FrozenLake | Different environment |
| Sarsa (homework) | homework/lesson2/sarsa_frozenlake | FrozenLake | Different environment |

The tabular methods follow an episodic training pattern:

```mermaid
sequenceDiagram
    participant Agent
    participant Environment
    
    Agent->>Environment: reset()
    Environment->>Agent: initial observation
    
    loop Until episode ends
        Agent->>Agent: sample(obs) or predict(obs)
        Agent->>Environment: step(action)
        Environment->>Agent: next_obs, reward, done
        Agent->>Agent: learn(obs, action, reward, next_obs, done)
    end
```

Sources: [examples/tutorials/lesson2/q_learning/train.py:24-43](), [examples/tutorials/lesson2/sarsa/train.py:24-45]()

### DQN Examples (Lesson 3)

Lesson 3 introduces Deep Q-Networks (DQN), replacing the Q-table with a neural network:

| Example | Environment | Key Components |
|---------|-------------|----------------|
| lesson3/dqn | CartPole-v0 | ReplayMemory, Model, Algorithm, Agent |
| homework/lesson3/dqn_mountaincar | MountainCar-v0 | Same algorithm with different environment |

The DQN implementation includes:

```mermaid
flowchart TD
    subgraph "DQN Implementation"
        ReplayMemory["ReplayMemory<br>MEMORY_SIZE=20000"] --> Sample["Sample Batch<br>BATCH_SIZE=32"]
        Sample --> Learn["agent.learn()"]
        
        Model["Model<br>Neural Network Q-Function"] --> Algorithm["DQN Algorithm<br>γ=0.99"]
        Algorithm --> Agent["Agent<br>e-greedy Policy"]
        
        Agent --> Sample["sample(obs)<br>Exploration/Exploitation"]
        Agent --> Predict["predict(obs)<br>Greedy Policy"]
        
        Learn --> QUpdate["Update Q-Values<br>Based on TD Target"]
    end
```

Sources: [examples/tutorials/lesson3/dqn/train.py:45-68](), [examples/tutorials/lesson3/dqn/train.py:89-107]()

### Policy Gradient Examples (Lesson 4)

Lesson 4 covers policy gradient methods, which directly optimize the policy:

| Example | Environment | Key Features |
|---------|-------------|--------------|
| lesson4/policy_gradient | CartPole-v0 | Direct policy learning, episodic updates |
| homework/lesson4/policy_gradient_pong | Pong-v0 | Image preprocessing, more complex environment |

The Policy Gradient approach follows this pattern:

```mermaid
flowchart TD
    subgraph "Policy Gradient Process"
        Episode["Run Episode"] --> CollectExp["Collect Experiences<br>(obs_list, action_list, reward_list)"]
        CollectExp --> CalcReward["Calculate reward-to-go<br>γ=0.99"]
        CalcReward --> Learn["agent.learn()<br>Update Policy Parameters"]
        
        Model["Model<br>Neural Network Policy"] --> Algorithm["PolicyGradient<br>Algorithm"]
        Algorithm --> Agent["Agent"]
        
        Agent --> Sample["agent.sample()<br>Stochastic Policy"]
        Agent --> Predict["agent.predict()<br>Deterministic Policy"]
        
        Learn --> GradUpdate["Update Policy<br>Maximize Expected Return"]
    end
```

Sources: [examples/tutorials/lesson4/policy_gradient/train.py:39-53](), [examples/tutorials/lesson4/policy_gradient/train.py:74-79](), [examples/tutorials/lesson4/policy_gradient/train.py:100-116]()

### DDPG Examples (Lesson 5)

Lesson 5 introduces Deep Deterministic Policy Gradient (DDPG) for continuous action spaces:

| Example | Environment | Key Features |
|---------|-------------|--------------|
| lesson5/ddpg | ContinuousCartPoleEnv | Actor-critic architecture, continuous actions |
| homework/lesson5/ddpg_quadrotor | Quadrotor (hovering control) | Complex physics simulation |

The DDPG implementation structure:

```mermaid
flowchart TD
    subgraph "DDPG Architecture"
        RPM["ReplayMemory<br>MEMORY_SIZE=1e6"] --> Sample["Sample Batch<br>BATCH_SIZE=128"]
        
        Model["Model<br>Actor & Critic Networks"] --> Algorithm["DDPG Algorithm<br>γ=0.99, τ=0.001"]
        Algorithm --> Agent["Agent"]
        
        Agent --> Predict["agent.predict()<br>Deterministic Policy"]
        Predict --> AddNoise["Add Exploration Noise<br>NOISE=0.05"]
        AddNoise --> Clip["Clip Actions<br>[-1.0, 1.0]"]
        
        Sample --> Learn["agent.learn()<br>Update Actor & Critic"]
        Learn --> SoftUpdate["Soft Update<br>Target Networks"]
    end
```

Sources: [examples/tutorials/lesson5/ddpg/train.py:48-77](), [examples/tutorials/lesson5/ddpg/train.py:107-117]()

## Running the Examples

All examples follow a consistent execution pattern:

1. Install dependencies:
   ```bash
   # For static graph version
   pip install -r examples/tutorials/requirements.txt
   
   # For dynamic graph version
   pip install -r examples/tutorials/parl2_dygraph/requirements.txt
   ```

2. Navigate to an example directory and run:
   ```bash
   python train.py
   ```

3. The main script will:
   - Initialize the environment
   - Create the agent using the PARL Model-Algorithm-Agent pattern
   - Train for a specified number of episodes
   - Periodically evaluate and display progress
   - Save the final model

Sources: [examples/tutorials/README.md:42-47](), [examples/tutorials/parl2_dygraph/README.md:34-37]()

## Dependencies

Each version requires specific library versions:

### Static Graph Version

```
paddlepaddle==1.8.5
parl==1.3.1 or parl==1.4
gym==0.18.0
atari-py==0.2.6 (for Atari environments in lesson 4 homework)
rlschool==0.3.1 (for Quadrotor environment in lesson 5 homework)
```

### Dynamic Graph Version

```
paddlepaddle==2.2.0
parl==2.0.3
gym==0.18.0
atari-py==0.2.6 (for Atari environments in lesson 4 homework)
rlschool==0.3.1 (for Quadrotor environment in lesson 5 homework)
```

Sources: [examples/tutorials/requirements.txt:1-6](), [examples/tutorials/parl2_dygraph/requirements.txt:1-6]()

The tutorial examples provide a comprehensive path for learning reinforcement learning implementation with PARL, starting from basic tabular methods and progressing to state-of-the-art deep reinforcement learning algorithms for both discrete and continuous action spaces.

---

