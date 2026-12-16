<!-- source: DeepWiki mcp.deepwiki.com · repo vmayoral/basic_reinforcement_learning · page 6 Technical Reference · fetched 2026-12-07 -->

# Technical Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [tutorial1/cellular.pyc](tutorial1/cellular.pyc)
- [tutorial1/qlearn_mod_random.pyc](tutorial1/qlearn_mod_random.pyc)
- [tutorial1/temp.ppm](tutorial1/temp.ppm)
- [tutorial11/tex/04711cfefe190f73bf126d25ef03f334.svg](tutorial11/tex/04711cfefe190f73bf126d25ef03f334.svg)
- [tutorial11/tex/13002125e23ccdf053bad55834ad7ef0.svg](tutorial11/tex/13002125e23ccdf053bad55834ad7ef0.svg)
- [tutorial11/tex/16862aac8de6ddad99cb3038bd6e07cc.svg](tutorial11/tex/16862aac8de6ddad99cb3038bd6e07cc.svg)
- [tutorial11/tex/23776aad854f2d33e83e4f4cad44e1b9.svg](tutorial11/tex/23776aad854f2d33e83e4f4cad44e1b9.svg)
- [tutorial11/tex/39522195af502cac4f9d3a41f3e0f2ca.svg](tutorial11/tex/39522195af502cac4f9d3a41f3e0f2ca.svg)
- [tutorial11/tex/3d8ffa401194f5dd501f31d670397efd.svg](tutorial11/tex/3d8ffa401194f5dd501f31d670397efd.svg)
- [tutorial11/tex/6cc7c111e4cb13cdefe9189eff1df02d.svg](tutorial11/tex/6cc7c111e4cb13cdefe9189eff1df02d.svg)
- [tutorial11/tex/8062ab43096502933fcef299185ecec3.svg](tutorial11/tex/8062ab43096502933fcef299185ecec3.svg)
- [tutorial11/tex/9789555e5d8fa5de21171cc40c86d2cd.svg](tutorial11/tex/9789555e5d8fa5de21171cc40c86d2cd.svg)
- [tutorial11/tex/c76990ee30392ab418de29891d278910.svg](tutorial11/tex/c76990ee30392ab418de29891d278910.svg)
- [tutorial12/tex/18b8346d537952cea47e65c1bf0f2b12.svg](tutorial12/tex/18b8346d537952cea47e65c1bf0f2b12.svg)
- [tutorial12/tex/278878512269e8ec072ffd7106474c1b.svg](tutorial12/tex/278878512269e8ec072ffd7106474c1b.svg)
- [tutorial12/tex/71baaea0aa6ae52b03a297979e77926d.svg](tutorial12/tex/71baaea0aa6ae52b03a297979e77926d.svg)
- [tutorial12/tex/7759cb428e2d3ec6006c12264042547c.svg](tutorial12/tex/7759cb428e2d3ec6006c12264042547c.svg)
- [tutorial12/tex/7a444da55d1ce5fffbe31d3b30422081.svg](tutorial12/tex/7a444da55d1ce5fffbe31d3b30422081.svg)
- [tutorial12/tex/a75d3f76675eb9c964afc4a6bc7c57b9.svg](tutorial12/tex/a75d3f76675eb9c964afc4a6bc7c57b9.svg)
- [tutorial12/tex/ab0ae96fa3c555e144140b7d738508a1.svg](tutorial12/tex/ab0ae96fa3c555e144140b7d738508a1.svg)
- [tutorial2/cellular.pyc](tutorial2/cellular.pyc)
- [tutorial2/qlearn.pyc](tutorial2/qlearn.pyc)
- [tutorial8/gym/doom/vizdoom.ini](tutorial8/gym/doom/vizdoom.ini)

</details>



This document provides detailed technical specifications, mathematical formulations, and implementation details for the reinforcement learning algorithms and systems in this repository. It covers the core mathematical foundations, algorithm implementations, environment interfaces, and training infrastructure.

For high-level algorithm overviews, see [Core Algorithms](#2). For practical implementation guidance, see [Implementation Guide](#4). For tutorial-based learning paths, see [Tutorials](#3).

## Mathematical Foundations

The repository implements several families of reinforcement learning algorithms with their core mathematical formulations.

### Value-Based Methods

**Q-Learning Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ max Q(s',a') - Q(s,a)]
```

The Q-learning implementation uses temporal difference learning with the Bellman equation. The core update is implemented in the `learnQ` method of the `QLearn` class.

**SARSA Update Rule:**
```
Q(s,a) ← Q(s,a) + α[r + γ Q(s',a') - Q(s,a)]
```

### Policy-Based Methods

**Policy Gradient Theorem:**
```
∇θ J(πθ) = E[∇θ log πθ(at|st) Qπ(st,at)]
```

**Actor-Critic Update:**
```
δt = rt+1 + γV(st+1) - V(st)
∇θ log πθ(at|st) δt
```

Sources: [tutorial11/tex/04711cfefe190f73bf126d25ef03f334.svg](), [tutorial11/tex/3d8ffa401194f5dd501f31d670397efd.svg](), [tutorial12/tex/71baaea0aa6ae52b03a297979e77926d.svg]()

## Core Implementation Architecture

The repository follows a modular architecture with distinct components for algorithms, environments, and training infrastructure.

```mermaid
graph TB
    subgraph "Algorithm Layer"
        QLearn["QLearn"]
        PolicyGradient["VPG/REINFORCE"]
        ActorCritic["Actor-Critic"]
        DDPG["DDPG"]
    end
    
    subgraph "Environment Layer" 
        Cell["Cell"]
        Agent["Agent"]
        World["World"]
        GymEnv["OpenAI Gym"]
        ROSGazebo["ROS/Gazebo"]
    end
    
    subgraph "Training Infrastructure"
        TrainVPG["train_vpg.py"]
        TrainPPO["train_ppo1.py"]
        TrainDQN["train_cartpole_dqn.py"]
        EvalScripts["enjoy_*.py"]
    end
    
    QLearn --> World
    PolicyGradient --> GymEnv
    DDPG --> ROSGazebo
    TrainVPG --> PolicyGradient
    TrainPPO --> ActorCritic
    TrainDQN --> QLearn
```

Sources: [tutorial1/qlearn_mod_random.pyc](), [tutorial1/cellular.pyc](), [tutorial2/qlearn.pyc]()

## Algorithm Implementation Details

### Q-Learning Implementation

The `QLearn` class provides the core tabular Q-learning functionality:

```mermaid
classDiagram
    class QLearn {
        +dict q
        +float epsilon
        +float alpha  
        +float gamma
        +list actions
        +__init__(actions, epsilon, alpha, gamma)
        +getQ(state, action)
        +learnQ(state1, action1, reward, state2)
        +chooseAction(state, return_q)
    }
```

**Key Parameters:**
- `epsilon`: Exploration rate for ε-greedy action selection
- `alpha`: Learning rate for Q-value updates  
- `gamma`: Discount factor for future rewards
- `q`: Dictionary storing Q-values as `(state, action)` pairs

**Action Selection:**
The `chooseAction` method implements ε-greedy exploration with random action selection when Q-values are equal or when exploring.

Sources: [tutorial1/qlearn_mod_random.pyc:1-50]()

### Environment System Architecture

The cellular world environment provides a grid-based simulation framework:

```mermaid
classDiagram
    class World {
        +int width
        +int height
        +list grid
        +list agents
        +int age
        +__init__(width, height, directions, filename)
        +getCell(x, y)
        +getWrappedCell(x, y)
        +reset()
        +makeCell(x, y)
    }
    
    class Agent {
        +World world
        +Cell cell
        +int direction
        +turn(amount)
        +goForward()
        +chooseAction(state, return_q)
        +goTowards(target)
    }
    
    class Cell {
        +World world
        +int x
        +int y
        +list agents
        +getPointInDirection(direction)
    }
    
    World --> Cell
    World --> Agent
    Agent --> Cell
```

**Environment Interface:**
- `World.getCell(x, y)`: Retrieves cell at coordinates
- `Agent.goForward()`: Moves agent forward in current direction
- `Agent.turn(amount)`: Rotates agent by specified amount
- Dynamic `neighbours`/`neighbors` property access for adjacent cells

Sources: [tutorial1/cellular.pyc:1-100]()

## Training Pipeline Components

The training infrastructure uses a consistent pattern across different algorithm implementations:

```mermaid
graph LR
    subgraph "Training Scripts"
        TrainVPG["train_vpg.py"]
        TrainPPO1["train_ppo1.py"] 
        TrainPPO2["train_ppo2.py"]
        TrainDDPG["train_ddpg.py"]
        TrainTRPO["train_trpo.py"]
    end
    
    subgraph "Baselines Integration"
        VPG["baselines.vpg"]
        PPO1["baselines.ppo1"]
        PPO2["baselines.ppo2"] 
        DDPG["baselines.ddpg"]
        TRPO["baselines.trpo"]
    end
    
    subgraph "Evaluation"
        EnjoyVPG["enjoy_vpg.py"]
        EnjoyPPO["enjoy_ppo1.py"]
        EnjoyDDPG["enjoy_ddpg.py"]
        Benchmark["algorithm_benchmark.py"]
    end
    
    TrainVPG --> VPG
    TrainPPO1 --> PPO1
    TrainPPO2 --> PPO2
    TrainDDPG --> DDPG
    TrainTRPO --> TRPO
    
    VPG --> EnjoyVPG
    PPO1 --> EnjoyPPO
    DDPG --> EnjoyDDPG
    
    EnjoyVPG --> Benchmark
    EnjoyPPO --> Benchmark
    EnjoyDDPG --> Benchmark
```

### Algorithm Parameter Specifications

| Algorithm | Learning Rate | Discount Factor | Exploration | Network Architecture |
|-----------|---------------|-----------------|-------------|---------------------|
| Q-Learning | α = 0.1-0.9 | γ = 0.9-0.99 | ε = 0.1-0.3 | Tabular |
| DQN | 1e-4 | 0.99 | ε-decay | MLP/CNN |
| VPG/REINFORCE | 3e-4 | 0.99 | Stochastic | MLP Policy |
| PPO | 3e-4 | 0.99 | Clipped | Actor-Critic |
| DDPG | 1e-3 | 0.99 | Ornstein-Uhlenbeck | Actor-Critic |

Sources: [tutorial11/tex/c76990ee30392ab418de29891d278910.svg](), [tutorial11/tex/8062ab43096502933fcef299185ecec3.svg]()

## Implementation Specifications

### State and Action Representations

**Tabular Methods:**
- States: Discrete coordinates `(x, y)` or custom state tuples
- Actions: Discrete integer indices or direction constants
- Q-table: Dictionary with `(state, action)` keys

**Deep Learning Methods:**
- States: Continuous vectors or image observations
- Actions: Discrete or continuous depending on environment
- Networks: PyTorch/TensorFlow implementations via OpenAI Baselines

### Environment Integration Patterns

**OpenAI Gym Interface:**
```python
env = gym.make('CartPole-v0')
obs = env.reset()
action = agent.act(obs)
obs, reward, done, info = env.step(action)
```

**Custom Environment Interface:**
```python
world = World(width, height, directions=4)
agent = Agent()
agent.cell = world.getCell(x, y) 
reward = agent.goForward()
```

Sources: [tutorial1/cellular.pyc:150-200](), [tutorial1/qlearn_mod_random.pyc:20-40]()