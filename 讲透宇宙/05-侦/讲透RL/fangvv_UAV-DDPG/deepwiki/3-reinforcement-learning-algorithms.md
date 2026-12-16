<!-- source: DeepWiki mcp.deepwiki.com · repo fangvv/UAV-DDPG · page 3 Reinforcement Learning Algorithms · fetched 2026-12-07 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Actor Critc/ac_algo.py](Actor Critc/ac_algo.py)
- [DDPG/ddpg_algo.py](DDPG/ddpg_algo.py)
- [DQN/dqn_algo.py](DQN/dqn_algo.py)
- [README.md](README.md)

</details>



## Purpose and Scope

This document provides a comprehensive overview of the reinforcement learning (RL) algorithms implemented in the UAV-DDPG repository. The repository focuses on computation offloading optimization for UAV-assisted Mobile Edge Computing systems using various RL approaches. This page covers the general architecture and implementation details of three key algorithms:

1. Deep Deterministic Policy Gradient (DDPG)
2. Deep Q-Network (DQN)
3. Actor-Critic (AC)

For information about the UAV environment model used with these algorithms, see [UAV Environment](#2). For details on state normalization techniques used across implementations, see [State Normalization](#4).

## Overview of Reinforcement Learning Algorithms

The UAV-DDPG repository implements reinforcement learning algorithms to solve the computation offloading optimization problem, which involves determining optimal user equipment (UE) selection, task offloading ratios, and UAV flight parameters to minimize processing delay.

```mermaid
flowchart TB
    subgraph "Reinforcement Learning Framework"
        UAVEnv["UAVEnv Class"]
        Agent["RL Agent"]
        SN["StateNormalization"]
        
        UAVEnv -- "State" --> SN
        SN -- "Normalized State" --> Agent
        Agent -- "Action" --> UAVEnv
        UAVEnv -- "Reward" --> Agent
    end
    
    subgraph "Algorithm Implementations"
        Agent --- DDPG["DDPG Class"]
        Agent --- DQN["DeepQNetwork Class"]
        Agent --- AC["Actor & Critic Classes"]
    end
```

Sources: [DDPG/ddpg_algo.py](), [DQN/dqn_algo.py](), [Actor Critc/ac_algo.py]()

### Common Architecture and Components

All three algorithm implementations share a similar structure for interacting with the UAV environment:

```mermaid
flowchart LR
    subgraph "UAV Environment"
        UAVEnv["UAVEnv Class"]
    end
    
    subgraph "Preprocessing"
        StateNorm["StateNormalization Class"]
    end
    
    subgraph "Training Process"
        Memory["Experience Replay"]
        NNs["Neural Networks"]
        Learning["Learning Process"]
    end
    
    UAVEnv -- "s, r, is_terminal" --> StateNorm
    StateNorm -- "Normalized State" --> NNs
    NNs -- "a" --> UAVEnv
    UAVEnv -- "s, a, r, s'" --> Memory
    Memory -- "Batch Samples" --> Learning
    Learning -- "Update Weights" --> NNs
```

Sources: [DDPG/ddpg_algo.py:61-147](), [DQN/dqn_algo.py:24-167](), [Actor Critc/ac_algo.py:20-158]()

## Deep Deterministic Policy Gradient (DDPG)

DDPG is the primary algorithm in this repository, specially designed to handle the continuous action space required for UAV control and offloading optimization.

### DDPG Architecture

```mermaid
classDiagram
    class DDPG {
        +memory
        +pointer
        +sess
        +a_dim
        +s_dim
        +a_bound
        +choose_action()
        +learn()
        +store_transition()
        -_build_a()
        -_build_c()
    }
    
    class ActorNetwork {
        +s [Input]
        +a [Output]
        +400 units [Layer 1]
        +300 units [Layer 2]
        +10 units [Layer 3]
        +tanh activation
    }
    
    class CriticNetwork {
        +s, a [Input]
        +q [Output]
        +400 units [Layer 1]
        +300 units [Layer 2]
        +10 units [Layer 3]
    }
    
    DDPG -- ActorNetwork : Creates
    DDPG -- CriticNetwork : Creates
```

Sources: [DDPG/ddpg_algo.py:63-146]()

### DDPG Data Flow

The DDPG algorithm follows a specific data flow pattern for training:

```mermaid
flowchart TD
    S["Raw State"] --> SN["State Normalization"]
    SN --> NS["Normalized State"]
    NS --> AN["Actor Network"]
    NS --> CN["Critic Network"]
    
    AN --> A["Action"]
    A --> EN["Exploration Noise"]
    EN --> FA["Final Action"]
    
    FA --> ENV["UAV Environment"]
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    
    NS2 --> SN2["State Normalization"]
    SN2 --> NNS["Normalized Next State"]
    
    subgraph "Experience Replay"
        NS & A & R & NNS --> ER["Memory Buffer"]
        ER --> B["Batch Samples"]
    end
    
    subgraph "Target Networks"
        B --> TAN["Target Actor Network"]
        B --> TCN["Target Critic Network"]
    end
    
    TAN & TCN --> TD["TD Error Calculation"]
    TD --> CU["Critic Update"]
    CU --> CN
    
    B & CN --> PG["Policy Gradient"]
    PG --> AU["Actor Update"]
    AU --> AN
    
    CN -- "Soft Update" --> TCN
    AN -- "Soft Update" --> TAN
```

Sources: [DDPG/ddpg_algo.py:89-120]()

### Key DDPG Implementation Details

The DDPG implementation has the following key components:

1. **Neural Network Architecture**:
   - Actor Network: 400 → 300 → 10 → action_dim units
   - Critic Network: 400 → 300 → 10 → 1 units

2. **Hyperparameters**:
   - Learning rates: Actor (0.001), Critic (0.002)
   - Discount factor (GAMMA): 0.001
   - Soft update parameter (TAU): 0.01
   - Replay buffer size: 10000
   - Batch size: 64

3. **Exploration Strategy**:
   - Gaussian noise added to actions
   - Noise variance: 0.01

Sources: [DDPG/ddpg_algo.py:21-36](), [DDPG/ddpg_algo.py:129-146]()

## Deep Q-Network (DQN)

DQN is implemented to handle discrete action spaces in the UAV environment.

### DQN Architecture

```mermaid
classDiagram
    class DeepQNetwork {
        +n_actions
        +n_features
        +lr
        +gamma
        +epsilon_max
        +replace_target_iter
        +memory_size
        +batch_size
        +epsilon
        +choose_action()
        +learn()
        +store_transition()
        -_build_net()
    }
    
    class EvalNetwork {
        +s [Input]
        +q_eval [Output]
        +100 units [Layer 1]
        +20 units [Layer 2]
        +softmax activation
    }
    
    class TargetNetwork {
        +s_ [Input]
        +q_next [Output]
        +100 units [Layer 1]
        +20 units [Layer 2]
        +softmax activation
    }
    
    DeepQNetwork -- EvalNetwork : Creates
    DeepQNetwork -- TargetNetwork : Creates
```

Sources: [DQN/dqn_algo.py:24-119]()

### DQN Data Flow

```mermaid
flowchart TD
    S["Raw State"] --> SN["State Normalization"]
    SN --> NS["Normalized State"]
    
    subgraph "Action Selection"
        NS --> EP{"Epsilon Greedy"}
        EP -- "Exploit" --> QVAL["Q-Value Calculation"]
        EP -- "Explore" --> RAND["Random Action"]
        QVAL --> AMAX["argmax(Q)"]
        AMAX --> ACT["Selected Action"]
        RAND --> ACT
    end
    
    ACT --> ENV["UAV Environment"]
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    NS2 --> SN2["State Normalization"]
    SN2 --> NNS["Normalized Next State"]
    
    subgraph "Experience Replay"
        NS & ACT & R & NNS --> ER["Memory Buffer"]
        ER --> B["Batch Samples"]
    end
    
    B --> EVAL["Evaluation Network"]
    B --> TARG["Target Network"]
    
    TARG --> QNEXT["max(Q_next)"]
    R & QNEXT --> QT["Q-Target = r + γ·max(Q_next)"]
    QT & EVAL --> TD["TD Error"]
    TD --> UP["Network Update"]
    
    subgraph "Periodic Update"
        UP --> CNT["Counter"]
        CNT --> RPC["Replace Target Network"]
        RPC --> TARG
    end
```

Sources: [DQN/dqn_algo.py:120-167]()

### Key DQN Implementation Details

The DQN implementation has the following key components:

1. **Neural Network Architecture**:
   - Evaluation Network: 100 → 20 → n_actions units
   - Target Network: 100 → 20 → n_actions units

2. **Hyperparameters**:
   - Learning rate: 0.1
   - Discount factor (gamma): 0.001
   - Exploration rate (epsilon): 0.99
   - Target network update frequency: 200 steps
   - Replay buffer size: 10000
   - Batch size: 64

3. **Exploration Strategy**:
   - Epsilon-greedy policy with fixed epsilon value

Sources: [DQN/dqn_algo.py:19-36](), [DQN/dqn_algo.py:77-106]()

## Actor-Critic

The Actor-Critic algorithm is implemented with separate Actor and Critic classes.

### Actor-Critic Architecture

```mermaid
classDiagram
    class Actor {
        +sess
        +s
        +a
        +td_error
        +learn()
        +choose_action()
    }
    
    class Critic {
        +sess
        +s
        +v_
        +r
        +learn()
    }
    
    class ActorNetwork {
        +s [Input]
        +a [Output]
        +400 units [Layer 1]
        +10 units [Layer 2]
        +tanh activation
    }
    
    class CriticNetwork {
        +s [Input]
        +v [Output]
        +400 units [Layer 1]
        +10 units [Layer 2]
    }
    
    Actor -- ActorNetwork : Creates
    Critic -- CriticNetwork : Creates
```

Sources: [Actor Critc/ac_algo.py:20-158]()

### Actor-Critic Data Flow

```mermaid
flowchart TD
    S["Raw State"] --> SN["State Normalization"]
    SN --> NS["Normalized State"]
    
    NS --> AN["Actor Network"]
    AN --> MU["Mean (μ)"]
    AN --> SIGMA["Standard Deviation (σ)"]
    
    MU & SIGMA --> DIST["Normal Distribution"]
    DIST --> A["Action"]
    A --> ENV["UAV Environment"]
    
    ENV --> R["Reward"]
    ENV --> NS2["Next State"]
    NS2 --> SN2["State Normalization"]
    SN2 --> NNS["Normalized Next State"]
    
    NNS --> CN2["Critic Network"]
    CN2 --> V2["V(s')"]
    
    NS --> CN["Critic Network"]
    CN --> V["V(s)"]
    
    R & V2 --> TD["TD Error = r + γ·V(s') - V(s)"]
    
    TD --> CU["Critic Update"]
    CU --> CN
    
    TD & A --> AU["Actor Update"]
    AU --> AN
```

Sources: [Actor Critc/ac_algo.py:94-106](), [Actor Critc/ac_algo.py:154-205]()

### Key Actor-Critic Implementation Details

The Actor-Critic implementation has the following key components:

1. **Neural Network Architecture**:
   - Actor Network: 400 → 10 → action_dim units (mean and std outputs)
   - Critic Network: 400 → 10 → 1 units

2. **Hyperparameters**:
   - Learning rates: Actor (0.001), Critic (0.01)
   - Discount factor (GAMMA): 0.001

3. **Action Sampling**:
   - Normal distribution parameterized by mean and standard deviation
   - Actions clipped to action bounds
   - Entropy regularization (0.01) to encourage exploration

Sources: [Actor Critc/ac_algo.py:52-83](), [Actor Critc/ac_algo.py:139-146](), [Actor Critc/ac_algo.py:161-164]()

## Algorithm Comparison

The following table compares the key features of the three reinforcement learning algorithms implemented in the repository:

| Feature | DDPG | DQN | Actor-Critic |
|---------|------|-----|-------------|
| Action Space | Continuous | Discrete | Continuous |
| State Space | Continuous | Continuous | Continuous |
| Network Architecture | Actor: 400→300→10→a_dim<br>Critic: 400→300→10→1 | Eval & Target: 100→20→n_actions | Actor: 400→10→a_dim<br>Critic: 400→10→1 |
| Experience Replay | Yes (10000) | Yes (10000) | No |
| Target Networks | Yes (soft update) | Yes (hard update) | No |
| Exploration Strategy | Gaussian noise | Epsilon-greedy | Normal distribution sampling |
| Learning Rate | Actor: 0.001<br>Critic: 0.002 | 0.1 | Actor: 0.001<br>Critic: 0.01 |
| Discount Factor | 0.001 | 0.001 | 0.001 |

Sources: [DDPG/ddpg_algo.py:21-36](), [DQN/dqn_algo.py:19-36](), [Actor Critc/ac_algo.py:161-164]()

## Training Process

The training process for all three algorithms follows a similar pattern:

```mermaid
flowchart LR
    subgraph "Environment Reset"
        RESET["env.reset()"]
    end
    
    subgraph "Episode Loop"
        STEP["Step Environment"]
        STORE["Store Experience"]
        LEARN["Algorithm Learning"]
        UPDATE["Update State"]
    end
    
    RESET --> STEP
    STEP --> STORE
    STORE --> LEARN
    LEARN --> UPDATE
    UPDATE --> STEP
```

Sources: [DDPG/ddpg_algo.py:166-199](), [DQN/dqn_algo.py:182-219](), [Actor Critc/ac_algo.py:186-206]()

### Training Hyperparameters

| Algorithm | Maximum Episodes | Steps per Episode | Stopping Criteria |
|-----------|------------------|-------------------|-------------------|
| DDPG | 1000 | env.slot_num | Max steps or terminal state |
| DQN | 1000 | env.slot_num | Max steps or terminal state |
| Actor-Critic | 1000 | env.slot_num | Max steps or terminal state |

Sources: [DDPG/ddpg_algo.py:22-23](), [DQN/dqn_algo.py:19](), [Actor Critc/ac_algo.py:162]()

## Integration with UAV Environment

All three algorithms interact with the UAV environment through the `UAVEnv` class and use state normalization through the `StateNormalization` class.

```mermaid
classDiagram
    class UAVEnv {
        +state_dim
        +action_dim
        +action_bound
        +slot_num
        +reset()
        +step()
    }
    
    class StateNormalization {
        +state_normal()
    }
    
    class DDPG {
        +choose_action()
        +learn()
        +store_transition()
    }
    
    class DeepQNetwork {
        +choose_action()
        +learn()
        +store_transition()
    }
    
    class Actor {
        +choose_action()
        +learn()
    }
    
    class Critic {
        +learn()
    }
    
    DDPG --> UAVEnv : interacts with
    DDPG --> StateNormalization : uses
    
    DeepQNetwork --> UAVEnv : interacts with
    DeepQNetwork --> StateNormalization : uses
    
    Actor --> UAVEnv : interacts with
    Critic --> UAVEnv : interacts with
    Actor --> StateNormalization : uses
    Critic --> StateNormalization : uses
```

Sources: [DDPG/ddpg_algo.py:165-173](), [DQN/dqn_algo.py:172-173](), [Actor Critc/ac_algo.py:168-169]()

For more detailed information about the specific implementations, please refer to the corresponding algorithm wiki pages:
- [DDPG (Deep Deterministic Policy Gradient)](#3.1)
- [DQN (Deep Q-Network)](#3.2)
- [Actor-Critic](#3.3)

---

