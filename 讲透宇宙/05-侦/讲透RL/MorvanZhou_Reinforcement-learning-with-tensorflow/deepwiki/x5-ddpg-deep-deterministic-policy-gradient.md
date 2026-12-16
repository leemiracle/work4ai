<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page DDPG: Deep Deterministic Policy Gradient · fetched 2026-11-13 -->

# DDPG: Deep Deterministic Policy Gradient

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py)
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py)
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py](contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py)

</details>



## Purpose and Scope

Deep Deterministic Policy Gradient (DDPG) is an actor-critic reinforcement learning algorithm designed for environments with continuous action spaces. This document explains the DDPG implementation in this repository, including its architecture, components, and usage examples.

DDPG addresses the limitation of traditional value-based methods like DQN which cannot be directly applied to continuous action spaces. For information about basic actor-critic methods, see [Actor-Critic Methods](#2.3.1).

## Algorithm Overview

DDPG combines ideas from Deep Q-Networks and policy gradient methods to learn deterministic policies in continuous action domains. It employs four neural networks: an actor, a critic, and target versions of each to stabilize training.

### DDPG Architecture

```mermaid
graph TD
    subgraph "Actor-Critic Architecture"
        S["State s"] --> Actor["Actor μ(s|θμ)"]
        Actor --> A["Action a"]
        S --> Critic["Critic Q(s,a|θQ)"]
        A --> Critic
        Critic --> Q["Q-value"]
        
        S_["State s'"] --> TargetActor["Target Actor μ'(s|θμ')"]
        TargetActor --> A_["Next Action a'"]
        S_ --> TargetCritic["Target Critic Q'(s,a|θQ')"]
        A_ --> TargetCritic
        TargetCritic --> Q_["Next Q-value"]
    end
    
    subgraph "Learning Process"
        Q --> TD["TD Error = r + γQ' - Q"]
        Q_ --> TD
        TD --> CriticUpdate["Update Critic"]
        
        Critic --> PolicyGrad["∇aQ(s,a) * ∇θμ(s)"]
        PolicyGrad --> ActorUpdate["Update Actor"]
    end
    
    SoftUpdate["Soft Update: θ' ← τθ + (1-τ)θ'"]
    ActorUpdate --> SoftUpdate
    CriticUpdate --> SoftUpdate
```

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:43-106]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:111-173]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:35-111]()

## Implementation Variations

The repository contains three implementations of DDPG, each with different design approaches:

### Implementation Structure Comparison

| Implementation | Actor-Critic Structure | Target Network Update | Optimization Focus |
|----------------|----------------------|---------------------|------------------|
| `DDPG.py` | Separate classes | Soft/hard replacement options | Clarity and flexibility |
| `DDPG_update.py` | Single DDPG class | Soft replacement only | Compact code |
| `DDPG_update2.py` | Single DDPG class | ExponentialMovingAverage | Performance (20% speedup) |

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py:1-15]()

## Key Components

### Actor Network

The actor outputs deterministic actions for a given state and is trained to maximize expected Q-values.

```mermaid
graph LR
    S["State Input"] --> FC1["_build_a: Dense Layer (30 units)"]
    FC1 --> ReLU["ReLU Activation"]
    ReLU --> FC2["Dense Layer (a_dim units)"]
    FC2 --> Tanh["Tanh Activation"]
    Tanh --> Scale["Scale to action_bound"]
    Scale --> A["Action Output"]
```

The actor network is defined in `_build_a` (or `_build_net` in `DDPG.py`). It receives state as input and outputs actions scaled to the action bounds of the environment.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:69-80]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:98-102]()

### Critic Network

The critic evaluates state-action pairs by estimating Q-values, training to minimize temporal difference error.

```mermaid
graph LR
    S["State Input"] --> WS["_build_c: State Weights w1_s"]
    A["Action Input"] --> WA["Action Weights w1_a"]
    WS --> Add["Addition + Bias b1"]
    WA --> Add
    Add --> ReLU["ReLU Activation"]
    ReLU --> FC["Dense Layer (1 unit)"]
    FC --> Q["Q-value Output"]
```

The critic network is defined in `_build_c` (or `_build_net` in `DDPG.py`). A key design feature is that state and action are processed separately before combination, allowing the network to better model their interaction.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:150-164]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:104-111]()

### Experience Replay

DDPG stores transitions in a replay buffer to break correlations between consecutive training samples.

```mermaid
graph TD
    subgraph "Memory Class"
        Store["store_transition(s,a,r,s')"]
        Sample["sample(batch_size)"]
        Buffer["data: MEMORY_CAPACITY × (s_dim*2+a_dim+1)"]
    end
    
    Env["Environment Step"] --> |"s,a,r,s'"|Store
    Store --> Buffer
    Buffer --> Sample
    Sample --> |"Random Batch"|Learn["learn()"]
    Learn --> Critic["Critic update"]
    Learn --> Actor["Actor update"]
```

The `Memory` class (in `DDPG.py`) or the memory buffer within the `DDPG` class (in other implementations) handles experience storage and batch sampling.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:178-193]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:37,92-96]()

### Target Networks

Target networks are slowly-updated copies of the actor and critic, used to compute stable training targets.

```mermaid
graph TD
    subgraph "Target Network Updates"
        SoftUpdate["soft_replace"]
        HardUpdate["hard_replace"]
        EMA["ExponentialMovingAverage"]
    end
    
    ANet["Actor Network θμ"] --> |"DDPG.py"|SoftUpdate
    ANet --> |"DDPG.py"|HardUpdate
    ANet --> |"DDPG_update2.py"|EMA
    
    CNet["Critic Network θQ"] --> |"DDPG.py"|SoftUpdate
    CNet --> |"DDPG.py"|HardUpdate
    CNet --> |"DDPG_update2.py"|EMA
    
    SoftUpdate --> TANet["Target Actor θμ'"]
    HardUpdate --> TANet
    EMA --> TANet
    
    SoftUpdate --> TCNet["Target Critic θQ'"]
    HardUpdate --> TCNet
    EMA --> TCNet
```

The repository implements three methods for target network updates:
1. Soft replacement: weighted average of networks (`τ * θ + (1-τ) * θ'`)
2. Hard replacement: periodic copying of networks
3. ExponentialMovingAverage: TensorFlow's optimized implementation (fastest)

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:62-67,85-90,144-148]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:62-63,80]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update2.py:56-63]()

### Exploration Strategy

DDPG uses Gaussian noise added to the deterministic actions to encourage exploration.

```mermaid
graph LR
    S["State s"] --> ChooseAction["choose_action(s)"]
    ChooseAction --> DeterministicA["Deterministic Action a"]
    Noise["Gaussian Noise ~ N(0,var)"] --> AddNoise["np.random.normal(a,var)"]
    DeterministicA --> AddNoise
    AddNoise --> ClippedA["np.clip(a+noise, -2, 2)"]
    ClippedA --> Environment["env.step(a)"]
    var["var *= 0.9995"] --> |"Noise Decay"|Noise
```

The noise parameter `var` starts high to encourage exploration and decays over time as the agent learns more about the environment.

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:242-248]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:136-142]()

## Training Process

The training loop for DDPG follows these steps:

```mermaid
graph TD
    Start["Initialize DDPG Agent"] --> Episode["for i in range(MAX_EPISODES)"]
    Episode --> Reset["s = env.reset()"]
    Reset --> Steps["for j in range(MAX_EP_STEPS)"]
    Steps --> Action["a = choose_action(s)"]
    Action --> Noise["Add exploration noise"]
    Noise --> Step["s_, r, done, info = env.step(a)"]
    Step --> Store["store_transition(s,a,r/10,s_)"]
    Store --> CheckMemory["Memory filled?"]
    CheckMemory --> |"Yes"|DecayVar["var *= 0.9995"]
    DecayVar --> Sample["Sample batch from memory"]
    Sample --> Update["Update networks"]
    CheckMemory --> |"No"|NextStep["s = s_"]
    Update --> NextStep
    NextStep --> Steps
```

The agent gradually improves by repeatedly:
1. Selecting actions according to current policy
2. Adding noise for exploration
3. Storing experiences
4. Learning from random batches of past experiences

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:230-266]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:127-150]()

## Hyperparameters

The DDPG implementation uses these key hyperparameters:

| Hyperparameter | Value | Description |
|----------------|-------|-------------|
| `MAX_EPISODES` | 200 | Maximum number of training episodes |
| `MAX_EP_STEPS` | 200 | Maximum steps per episode |
| `LR_A` | 0.001 | Learning rate for actor |
| `LR_C` | 0.001/0.002 | Learning rate for critic |
| `GAMMA` | 0.9 | Reward discount factor |
| `TAU` | 0.01 | Soft replacement factor |
| `MEMORY_CAPACITY` | 10000 | Size of replay buffer |
| `BATCH_SIZE` | 32 | Number of transitions per update |

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:22-38]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:19-32]()

## Usage Example: Pendulum-v0

All three implementations include an example of solving the Pendulum-v0 environment from OpenAI Gym. This environment requires applying appropriate torque to keep a pendulum upright.

### Code Structure Overview

```mermaid
graph TD
    DDPG["DDPG Class"] --> Actor["Actor Component"]
    DDPG --> Critic["Critic Component"]
    DDPG --> Memory["Experience Replay"]
    DDPG --> learn["learn() Method"]
    DDPG --> choose_action["choose_action() Method"]
    
    TrainingLoop["Training Loop"] --> DDPG
    TrainingLoop --> Environment["OpenAI Gym Environment"]
    
    Environment --> |"State, Reward"|TrainingLoop
    TrainingLoop --> |"Action"|Environment
    TrainingLoop --> |"Transitions"|Memory
    Memory --> |"Batches"|learn
```

This environment is well-suited for DDPG because it has:
1. A continuous action space (torque applied to pendulum)
2. Continuous state space (angle and angular velocity)
3. Clear reward signal (keeping pendulum upright)

Sources:
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG.py:196-209]()
- [contents/9_Deep_Deterministic_Policy_Gradient_DDPG/DDPG_update.py:115-123]()

## Related Algorithms

DDPG is part of the actor-critic family of reinforcement learning algorithms in this repository:

| Algorithm | Key Difference from DDPG |
|-----------|--------------------------|
| Basic Actor-Critic ([#2.3.1](#2.3.1)) | Uses stochastic policy, no experience replay or target networks |
| A3C ([#2.3.2](#2.3.2)) | Asynchronous parallel workers, advantage function, on-policy |
| PPO ([#2.3.5](#2.3.5)) | Trust region constraint, clipped surrogate objective, on-policy |

DDPG is particularly well-suited for continuous control tasks in robotics, autonomous vehicles, and other domains with real-valued action spaces.

---

