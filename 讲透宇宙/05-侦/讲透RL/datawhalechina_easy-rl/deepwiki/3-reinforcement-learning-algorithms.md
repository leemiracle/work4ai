<!-- source: DeepWiki mcp.deepwiki.com · repo datawhalechina/easy-rl · page 3 Reinforcement Learning Algorithms · fetched 2026-11-13 -->

# Reinforcement Learning Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/chapter1/RL_example.py](docs/chapter1/RL_example.py)
- [docs/chapter1/chapter1.md](docs/chapter1/chapter1.md)
- [docs/chapter2/chapter2.md](docs/chapter2/chapter2.md)
- [docs/chapter2/chapter2_questions&keywords.md](docs/chapter2/chapter2_questions&keywords.md)
- [docs/chapter3/chapter3.md](docs/chapter3/chapter3.md)
- [docs/chapter4/chapter4.md](docs/chapter4/chapter4.md)
- [docs/chapter5/chapter5.md](docs/chapter5/chapter5.md)
- [docs/chapter6/chapter6.md](docs/chapter6/chapter6.md)
- [docs/chapter7/chapter7.md](docs/chapter7/chapter7.md)
- [notebooks/A2C.ipynb](notebooks/A2C.ipynb)
- [notebooks/DDPG.ipynb](notebooks/DDPG.ipynb)
- [notebooks/DQN.ipynb](notebooks/DQN.ipynb)
- [notebooks/DoubleDQN.ipynb](notebooks/DoubleDQN.ipynb)
- [notebooks/DuelingDQN.ipynb](notebooks/DuelingDQN.ipynb)
- [notebooks/MonteCarlo.ipynb](notebooks/MonteCarlo.ipynb)
- [notebooks/NoisyDQN.ipynb](notebooks/NoisyDQN.ipynb)
- [notebooks/PER_DQN.ipynb](notebooks/PER_DQN.ipynb)
- [notebooks/PPO.ipynb](notebooks/PPO.ipynb)
- [notebooks/PolicyGradient.ipynb](notebooks/PolicyGradient.ipynb)
- [notebooks/common/multiprocessing_env.py](notebooks/common/multiprocessing_env.py)

</details>



## Purpose and Scope

This document provides an overview of reinforcement learning algorithms implemented in the EasyRL repository. It explains the taxonomy of reinforcement learning algorithms, describes their key principles, and provides information about their implementation. The focus is on both fundamental tabular methods and advanced deep reinforcement learning techniques.

For information about reinforcement learning fundamentals, please refer to [Reinforcement Learning Fundamentals](#2). For details on practical implementations of these algorithms, see [Practical Implementations](#4).

## Taxonomy of Reinforcement Learning Algorithms

Reinforcement learning algorithms can be classified along several dimensions:

```mermaid
flowchart TD
    RL["Reinforcement Learning\nAlgorithms"]
    RL --> ValueBased["Value-Based Methods"]
    RL --> PolicyBased["Policy-Based Methods"]
    RL --> ActorCritic["Actor-Critic Methods"]
    
    ValueBased --> Tabular["Tabular Methods"]
    ValueBased --> Function["Function Approximation"]
    
    Tabular --> MC["Monte Carlo"]
    Tabular --> TD["Temporal Difference"]
    Tabular --> DP["Dynamic Programming"]
    
    TD --> QL["Q-Learning"]
    TD --> SARSA["SARSA"]
    
    Function --> DQN["Deep Q-Network"]
    Function --> DoubleDQN["Double DQN"]
    Function --> DuelingDQN["Dueling DQN"]
    
    PolicyBased --> REINFORCE["REINFORCE"]
    PolicyBased --> PG["Policy Gradient"]
    
    ActorCritic --> A2C["Advantage Actor-Critic"]
    ActorCritic --> PPO["Proximal Policy Optimization"]
    
    RL --> ModelFree["Model-Free"]
    RL --> ModelBased["Model-Based"]
    
    ModelFree --> OnPolicy["On-Policy"]
    ModelFree --> OffPolicy["Off-Policy"]
    
    OnPolicy --> SARSA
    OnPolicy --> MC
    
    OffPolicy --> QL
    OffPolicy --> DQN
```

**Reinforcement Learning Algorithm Taxonomy**

Sources: [docs/chapter1/chapter1.md:324-370](). [docs/chapter2/chapter2.md:15-61](). [docs/chapter3/chapter3.md:316-322]().

### Value-Based vs Policy-Based vs Actor-Critic Methods

- **Value-Based Methods**: Learn a value function that predicts how good a state or state-action pair is. Examples include Q-learning and DQN.
- **Policy-Based Methods**: Directly learn the policy that maps states to actions. Examples include REINFORCE and Policy Gradient.
- **Actor-Critic Methods**: Combine both policy-based and value-based approaches. Examples include A2C and PPO.

### Model-Based vs Model-Free Methods

- **Model-Based Methods**: Build a model of the environment and use it for planning.
- **Model-Free Methods**: Learn directly from experience without explicitly modeling the environment. Most algorithms in this repository are model-free.

Sources: [docs/chapter1/chapter1.md:316-347](). [docs/chapter3/chapter3.md:18-38]().

## Tabular Methods

Tabular methods are the simplest form of reinforcement learning algorithms where the state and action spaces are small enough that value functions can be represented as tables. These methods form the foundation of reinforcement learning theory.

### Q-Learning

Q-Learning is an off-policy temporal difference learning algorithm that learns the action-value function Q(s,a).

```mermaid
flowchart LR
    Start["Start"] --> Initialize["Initialize Q(s,a)"]
    Initialize --> Observe["Observe state s"]
    Observe --> SelectAction["Select action a using\nε-greedy policy"]
    SelectAction --> TakeAction["Take action a\nObserve r, s'"]
    TakeAction --> UpdateQ["Update Q(s,a):\nQ(s,a) ← Q(s,a) + α[r + γ·max_a' Q(s',a') - Q(s,a)]"]
    UpdateQ --> Update["s ← s'"]
    Update --> CheckTermination{"Is episode\nterminated?"}
    CheckTermination -- "No" --> SelectAction
    CheckTermination -- "Yes" --> End["End"]
```

**Q-Learning Algorithm Flow**

Key characteristics:
- Off-policy: Learns about the optimal policy while following an exploration policy
- Uses maximum Q-value for next state in the update rule
- Guaranteed to converge to the optimal action-value function

Sources: [docs/chapter3/chapter3.md:260-316](). [docs/chapter1/chapter1.md:263-278]().

### SARSA

SARSA (State-Action-Reward-State-Action) is an on-policy temporal difference learning algorithm.

```mermaid
flowchart LR
    Start["Start"] --> Initialize["Initialize Q(s,a)"]
    Initialize --> Observe["Observe state s"]
    Observe --> SelectAction["Select action a using\nε-greedy policy"]
    SelectAction --> TakeAction["Take action a\nObserve r, s'"]
    TakeAction --> SelectNextAction["Select action a' for s'\nusing ε-greedy policy"]
    SelectNextAction --> UpdateQ["Update Q(s,a):\nQ(s,a) ← Q(s,a) + α[r + γ·Q(s',a') - Q(s,a)]"]
    UpdateQ --> Update["s ← s'\na ← a'"]
    Update --> CheckTermination{"Is episode\nterminated?"}
    CheckTermination -- "No" --> TakeAction
    CheckTermination -- "Yes" --> End["End"]
```

**SARSA Algorithm Flow**

Key characteristics:
- On-policy: Learns about the policy being followed
- Uses the Q-value of the actually selected next action in the update rule
- More conservative than Q-learning in some environments

Sources: [docs/chapter3/chapter3.md:260-316]().

### Monte Carlo Methods

Monte Carlo methods learn from complete episodes of experience.

Key characteristics:
- Learn from complete episodes (no bootstrapping)
- Updates are based on actual returns
- Simple conceptually but require complete episodes
- Can handle environments with unknown dynamics

The update rule for Monte Carlo methods is:

V(s) ← V(s) + α[G - V(s)]

where G is the actual return (sum of rewards) from state s to the end of the episode.

Sources: [docs/chapter3/chapter3.md:143-213](). [docs/chapter2/chapter2.md:252-262]().

### Temporal Difference Learning

Temporal Difference (TD) learning combines ideas from Monte Carlo and dynamic programming.

Key characteristics:
- Learn from partial episodes (bootstrapping)
- Updates are based on estimated returns
- More efficient than Monte Carlo methods
- Works in continuing environments

The update rule for TD learning (specifically TD(0)) is:

V(s) ← V(s) + α[r + γV(s') - V(s)]

Sources: [docs/chapter3/chapter3.md:234-257](). [docs/chapter2/chapter2.md:250-270]().

## Q Table Representation

The Q table is a fundamental structure in tabular reinforcement learning, particularly for algorithms like Q-learning and SARSA.

```mermaid
flowchart TD
    Qt["Q Table"] --> States["States (rows)"]
    Qt --> Actions["Actions (columns)"]
    Qt --> Values["Q-Values (cell contents)"]
    
    subgraph "Example Q Table"
        direction TB
        S1["State 1"] --- A1["Action 1: Q(s1,a1)"]
        S1 --- A2["Action 2: Q(s1,a2)"]
        S1 --- A3["Action 3: Q(s1,a3)"]
        S2["State 2"] --- A4["Action 1: Q(s2,a1)"]
        S2 --- A5["Action 2: Q(s2,a2)"]
        S2 --- A6["Action 3: Q(s2,a3)"]
    end
```

**Q Table Structure**

The Q table stores the expected future rewards for each state-action pair. The agent uses this table to select actions that maximize expected future rewards.

Sources: [docs/chapter3/chapter3.md:67-91]().

## Deep Reinforcement Learning Algorithms

Deep reinforcement learning combines reinforcement learning with deep neural networks to handle high-dimensional state spaces.

### Deep Q-Network (DQN)

DQN extends Q-learning by using a neural network to approximate the Q-function.

```mermaid
flowchart TB
    subgraph "DQN Architecture"
        direction TB
        Input["Input State"] --> NN["Deep Neural Network"]
        NN --> QValues["Q-Values for Actions"]
        QValues --> ActionSelection["Action Selection\n(ε-greedy)"]
    end
    
    subgraph "Training Process"
        direction TB
        Experience["Experience\n(s, a, r, s')"] --> Store["Store in\nReplay Buffer"]
        Store --> Sample["Sample Batch"]
        Sample --> ComputeTarget["Compute Target:\nr + γ·max_a' Q(s',a'; θ-)"]
        ComputeTarget --> Loss["Compute Loss:\n(Target - Q(s,a; θ))²"]
        Loss --> UpdateNetwork["Update Network\nParameters θ"]
        UpdateNetwork --> UpdateTarget["Periodically Update\nTarget Network θ-"]
    end
```

**DQN Architecture and Training Process**

Key innovations in DQN:
1. **Experience Replay**: Stores experiences in a replay buffer and samples randomly to break correlations between consecutive samples
2. **Target Network**: Uses a separate network for generating targets to improve stability
3. **Deep Neural Network**: Employs a deep neural network to approximate the Q-function

Sources: [docs/chapter6/chapter6.md:1-24](). [docs/chapter6/chapter6.md:145-172]().

### Double DQN (DDQN)

Double DQN addresses the overestimation bias in standard DQN by decoupling action selection and evaluation.

The target calculation in Double DQN is:
```
y_j = r_j + γ·Q(s', argmax_a Q(s', a; θ); θ-)
```

Instead of:
```
y_j = r_j + γ·max_a Q(s', a; θ-)
```

This reduces the overestimation of Q-values and improves performance.

Sources: [docs/chapter7/chapter7.md:1-54](). [notebooks/DoubleDQN.ipynb]().

### Policy Gradient Methods

Policy gradient methods directly optimize the policy without using a value function as an intermediary.

```mermaid
flowchart TB
    subgraph "Policy Gradient Architecture"
        direction TB
        Input["Input State"] --> PolicyNetwork["Policy Network\nπ(a|s; θ)"]
        PolicyNetwork --> ActionProbabilities["Action Probabilities"]
        ActionProbabilities --> SampleAction["Sample Action"]
    end
    
    subgraph "REINFORCE Algorithm"
        direction TB
        CollectTrajectories["Collect Trajectories\nunder policy π"] --> ComputeReturns["Compute Returns\nG_t"]
        ComputeReturns --> UpdatePolicy["Update Policy:\nθ ← θ + α·G_t·∇θlog π(a_t|s_t; θ)"]
    end
```

**Policy Gradient Architecture and REINFORCE Algorithm**

Key characteristics:
- Directly optimize the policy without requiring a value function
- Can naturally handle continuous action spaces
- Often have high variance in gradient estimates
- Can incorporate baseline functions to reduce variance

Sources: [docs/chapter4/chapter4.md:1-74](). [docs/chapter4/chapter4.md:75-160]().

### Proximal Policy Optimization (PPO)

PPO is a policy gradient method that aims to improve training stability by limiting the size of policy updates.

```mermaid
flowchart TB
    subgraph "PPO Architecture"
        direction TB
        Input["Input State"] --> PolicyNetwork["Policy Network\nπ(a|s; θ)"]
        Input --> ValueNetwork["Value Network\nV(s; φ)"]
        PolicyNetwork --> ActionProbabilities["Action Probabilities"]
        ValueNetwork --> StateValue["State Value"]
    end
    
    subgraph "PPO Algorithm"
        direction TB
        CollectData["Collect Data\nunder policy π_θ_old"] --> ComputeAdvantage["Compute Advantage\nEstimates A_t"]
        ComputeAdvantage --> OptimizeClipped["Optimize Clipped\nSurrogate Objective"]
        OptimizeClipped --> UpdatePolicy["Update Policy\nand Value Function"]
    end
```

**PPO Architecture and Algorithm**

Key characteristics:
- Uses clipped probability ratio to constrain policy updates
- Stable and reliable performance across various tasks
- Strikes a balance between sample complexity and implementation simplicity
- Often uses a shared network for both policy and value functions

The clipped surrogate objective in PPO is:
```
L^CLIP(θ) = E_t[min(r_t(θ)·A_t, clip(r_t(θ), 1-ε, 1+ε)·A_t)]
```

where r_t(θ) is the probability ratio r_t(θ) = π_θ(a_t|s_t) / π_θ_old(a_t|s_t)

Sources: [docs/chapter5/chapter5.md:1-87](). [docs/chapter5/chapter5.md:88-173]().

### Actor-Critic Methods

Actor-Critic methods combine policy-based (actor) and value-based (critic) approaches.

```mermaid
flowchart TB
    subgraph "Actor-Critic Architecture"
        direction TB
        Input["Input State"] --> Actor["Actor (Policy Network)\nπ(a|s; θ)"]
        Input --> Critic["Critic (Value Network)\nV(s; w)"]
        Actor --> ActionProbabilities["Action Probabilities"]
        Critic --> StateValue["State Value"]
        ActionProbabilities --> SampleAction["Sample Action"]
        StateValue --> ComputeTDError["Compute TD Error:\nδ = r + γV(s'; w) - V(s; w)"]
        ComputeTDError --> UpdateActor["Update Actor:\nθ ← θ + α·δ·∇θlog π(a|s; θ)"]
        ComputeTDError --> UpdateCritic["Update Critic:\nw ← w + β·δ·∇wV(s; w)"]
    end
```

**Actor-Critic Architecture**

Key characteristics:
- Combines policy optimization with value function approximation
- Reduces variance in policy gradient estimates
- Can be on-policy or off-policy
- Often more sample-efficient than pure policy gradient methods

Sources: [docs/chapter1/chapter1.md:311-314](). [notebooks/A2C.ipynb]().

## Implementation Examples

The repository contains several notebook implementations of reinforcement learning algorithms:

1. **DQN**: Basic implementation of Deep Q-Network
   - File: [notebooks/DQN.ipynb]()

2. **Double DQN**: Implementation of Double DQN to address overestimation bias
   - File: [notebooks/DoubleDQN.ipynb]()

3. **A2C (Advantage Actor-Critic)**: Implementation of the A2C algorithm
   - File: [notebooks/A2C.ipynb]()

Additionally, the repository includes example code for simple environments like the Mountain Car problem:
   - File: [docs/chapter1/RL_example.py:5-37]()

Sources: [notebooks/DQN.ipynb](). [notebooks/DoubleDQN.ipynb](). [notebooks/A2C.ipynb](). [docs/chapter1/RL_example.py]().

## Comparison of Algorithms

Here's a comparative analysis of the major reinforcement learning algorithms covered in this repository:

| Algorithm | Type | On/Off-Policy | Continuous Actions | Sample Efficiency | Stability | Key Advantage |
|-----------|------|---------------|-------------------|-------------------|-----------|--------------|
| Q-Learning | Value-Based | Off-Policy | No | Medium | Medium | Simple implementation |
| SARSA | Value-Based | On-Policy | No | Medium | High | Safety in training |
| DQN | Value-Based | Off-Policy | No | Medium | Medium | Handles complex states |
| Double DQN | Value-Based | Off-Policy | No | Medium | High | Reduces overestimation |
| Policy Gradient | Policy-Based | On-Policy | Yes | Low | Low | Handles continuous actions |
| PPO | Policy-Based | On-Policy | Yes | High | High | Stable training |
| A2C | Actor-Critic | On-Policy | Yes | Medium | Medium | Good balance of stability and efficiency |

Sources: [docs/chapter1/chapter1.md:316-347](). [docs/chapter3/chapter3.md:302-321](). [docs/chapter6/chapter6.md:1-24](). [docs/chapter7/chapter7.md:1-54]().

## Learning Resources

The repository provides a structured approach to learning reinforcement learning algorithms:

1. Start with understanding the fundamentals of reinforcement learning (Chapter 1)
2. Learn about Markov Decision Processes (Chapter 2)
3. Study tabular methods (Chapter 3)
4. Progress to policy gradient methods (Chapter 4)
5. Explore PPO (Chapter 5)
6. Learn about DQN (Chapter 6)
7. Study advanced DQN techniques (Chapter 7)

Each chapter includes theoretical explanations, mathematical formulations, and practical examples to help build a comprehensive understanding of reinforcement learning algorithms.

Sources: [docs/chapter1/chapter1.md:642-658]().

---

