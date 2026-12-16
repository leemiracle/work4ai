<!-- source: DeepWiki mcp.deepwiki.com · repo Phoenix-Shen/ReinforcementLearning · page 2 Value-Based Methods · fetched 2026-12-07 -->

# Value-Based Methods

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [DuelingDQN/models.py](DuelingDQN/models.py)
- [DuelingDQN/readme.md](DuelingDQN/readme.md)
- [ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png](ProximalPolicyOptimization(PPO)/lossBipedalWalker-v3.png)
- [ProximalPolicyOptimization(PPO)/readme.md](ProximalPolicyOptimization(PPO)/readme.md)
- [readme.md](readme.md)

</details>



Value-based methods are a fundamental family of reinforcement learning (RL) algorithms that focus on estimating the expected return (cumulative future rewards) from being in a particular state or taking a specific action in a state. These methods learn a value function, from which a policy can be derived. This page documents the implementation of various value-based methods in the reinforcement learning repository, focusing on their theory, implementation details, and architectural components.

For information about policy-based methods, see [Policy-Based Methods](#3). For actor-critic methods that combine both value-based and policy-based approaches, see [Actor-Critic Methods](#4).

## Core Concepts

Value-based methods estimate how good it is for an agent to be in a given state (state-value function) or how good it is to perform a specific action in a given state (action-value function).

### State-Value vs. Action-Value Functions

Value functions are central to value-based methods:

| Function | Symbol | Definition | Purpose |
|----------|--------|------------|---------|
| State-Value Function | V(s) | Expected return from state s | Evaluates the overall "goodness" of states |
| Action-Value Function | Q(s,a) | Expected return from taking action a in state s | Determines the relative value of different actions |
| Advantage Function | A(s,a) | Q(s,a) - V(s) | Measures how much better an action is compared to the average action |

### Bellman Equation

The Bellman equation forms the mathematical foundation of value-based methods:

For Q-values: Q(s,a) = r + γ * max<sub>a'</sub> Q(s',a')

Where:
- r is the immediate reward
- γ is the discount factor
- s' is the next state
- a' is the next action

Sources: [readme.md:176-200]()

### TD Learning

Temporal Difference (TD) learning is a key concept in value-based methods that combines ideas from Monte Carlo methods and dynamic programming. TD learning updates value estimates based on other value estimates without waiting for the final outcome.

```mermaid
flowchart LR
    subgraph "TD Learning Process"
        direction LR
        S["State (s)"] --> A["Action (a)"]
        A --> R["Reward (r)"]
        R --> S_["Next State (s')"]
        S_ --> TD["Calculate TD Target: r + γ·max Q(s',a')"]
        TD --> ERR["Calculate TD Error: Q(s,a) - TD Target"]
        ERR --> UP["Update Q-value"]
    end
```

Sources: [readme.md:188-199]()

## Key Value-Based Algorithms

### Q-Learning

Q-Learning is an off-policy TD control algorithm that learns the optimal action-value function independently of the agent's current policy.

#### Algorithm Steps

1. Observe state s<sub>t</sub>
2. Choose action a<sub>t</sub> using ε-greedy policy
3. Execute a<sub>t</sub>, observe reward r<sub>t</sub> and next state s<sub>t+1</sub>
4. Calculate TD target: y<sub>t</sub> = r<sub>t</sub> + γ · max<sub>a</sub> Q*(s<sub>t+1</sub>, a)
5. Update Q-values: Q*(s<sub>t</sub>, a<sub>t</sub>) ← Q*(s<sub>t</sub>, a<sub>t</sub>) - α · (Q*(s<sub>t</sub>, a<sub>t</sub>) - y<sub>t</sub>)
6. Repeat

Sources: [readme.md:244-253]()

### SARSA

SARSA (State-Action-Reward-State-Action) is an on-policy TD control algorithm that learns the action-value function for the policy being followed.

#### Differences from Q-Learning

- Q-Learning is off-policy (learns about the optimal policy while following an exploratory policy)
- SARSA is on-policy (learns about the policy it's currently following)
- Q-Learning uses max<sub>a</sub> Q(s<sub>t+1</sub>, a) in its update rule
- SARSA uses Q(s<sub>t+1</sub>, a<sub>t+1</sub>) where a<sub>t+1</sub> is the action actually taken

#### Algorithm Steps

1. Observe state s<sub>t</sub> and choose action a<sub>t</sub>
2. Execute a<sub>t</sub>, observe reward r<sub>t</sub> and next state s<sub>t+1</sub>
3. Choose next action a<sub>t+1</sub> according to policy
4. Calculate TD target: y<sub>t</sub> = r<sub>t</sub> + γ · Q(s<sub>t+1</sub>, a<sub>t+1</sub>)
5. Update Q-values: Q(s<sub>t</sub>, a<sub>t</sub>) ← Q(s<sub>t</sub>, a<sub>t</sub>) - α · (Q(s<sub>t</sub>, a<sub>t</sub>) - y<sub>t</sub>)
6. Repeat

Sources: [readme.md:254-297]()

### Evolution of Value-Based Methods

```mermaid
flowchart TD
    subgraph "Value-Based Methods Evolution"
        direction LR
        Q["Q-Learning"] --> S["SARSA"]
        S --> DQN["Deep Q-Network"]
        DQN --> DDQN["Double DQN"]
        DQN --> DuelingDQN["Dueling DQN"]
        DQN --> PER["DQN with PER"]
    end

    subgraph "Key Improvements"
        direction TB
        NN["Neural Networks"] -.-> DQN
        ER["Experience Replay"] -.-> DQN
        FQT["Fixed Q-targets"] -.-> DQN
        OE["Overestimation Fix"] -.-> DDQN
        AD["Advantage Decomposition"] -.-> DuelingDQN
        PS["Priority Sampling"] -.-> PER
    end
```

Sources: [readme.md:176-199](), [readme.md:320-333]()

## Deep Q-Network (DQN)

DQN extends Q-learning by using a neural network to approximate the Q-function, addressing the limitations of tabular methods in environments with large state spaces.

### Key Features

1. **Neural Network Approximation** - Uses neural networks to estimate Q-values instead of storing them in a table
2. **Experience Replay** - Stores experiences in a replay buffer and samples randomly to break correlations between consecutive samples
3. **Fixed Q-targets** - Uses a separate target network to generate TD targets, stabilizing training

### DQN Architecture and Process

```mermaid
flowchart TB
    subgraph "DQN Components"
        direction TB
        State["State Input"] --> NN["Q-Network: Q(s,a;θ)"]
        NN --> QValues["Q-Values for All Actions"]
        Action["Action Selection (ε-greedy)"] --> Env["Environment"]
        QValues --> Action
        Env --> R["Reward"]
        Env --> NextState["Next State"]
        
        State & Action & R & NextState --> Memory["Experience Replay Buffer"]
        Memory --> |"Sample Batch"| Training
        
        TargetNN["Target Q-Network: Q(s,a;θ⁻)"] --> |"Calculate TD Targets"| Training["Training Update"]
        Training --> |"Update Weights"| NN
        Training --> |"Periodic Copy"| TargetNN
    end
```

Sources: [readme.md:318-337](), [readme.md:391-413]()

### Double DQN

Double DQN addresses the overestimation bias in standard DQN by decoupling action selection and evaluation.

#### The Overestimation Problem

DQN tends to overestimate Q-values due to the max operation in the TD target. This is particularly problematic when the estimates have noise.

#### Solution

Double DQN uses the main network to select the best action and the target network to evaluate it:

1. a* = argmax<sub>a</sub> Q(s<sub>t+1</sub>, a; θ)
2. y<sub>t</sub> = r<sub>t</sub> + γ · Q(s<sub>t+1</sub>, a*; θ<sup>-</sup>)

This reduces overestimation because the errors in the two networks are not perfectly correlated.

Sources: [readme.md:332-350](), [readme.md:376-398]()

### Dueling DQN

Dueling DQN decomposes the Q-function into two components: a state-value function and an advantage function.

#### Architecture

```mermaid
flowchart LR
    subgraph "Dueling DQN Network Architecture"
        direction LR
        Input["State Input"] --> Feature["Feature Layer"]
        Feature --> Value["Value Stream: V(s)"]
        Feature --> Advantage["Advantage Stream: A(s,a)"]
        Value & Advantage --> Combine["Q(s,a) = V(s) + A(s,a) - mean(A(s))"]
        Combine --> Output["Q-Values"]
    end
```

#### Mathematical Formulation

Q(s,a) = V(s) + A(s,a) - mean(A(s,·))

Where:
- V(s) estimates the value of being in state s
- A(s,a) estimates the advantage of taking action a in state s
- Subtracting the mean advantage helps with identifiability

Sources: [readme.md:430-476](), [DuelingDQN/models.py:123-144]()

### Prioritized Experience Replay (PER)

PER improves experience replay by prioritizing transitions with high TD-errors, focusing learning on more informative experiences.

#### Key Components

1. **Priority Assignment** - Transitions with higher TD-errors are given higher priority
2. **SumTree Data Structure** - Efficient storage and sampling of prioritized experiences
3. **Importance Sampling** - Corrects the bias introduced by non-uniform sampling

```mermaid
flowchart TD
    subgraph "Prioritized Experience Replay System"
        direction TB
        Exp["Experience (s,a,r,s')"] --> TDE["TD Error Calculation"]
        TDE --> Priority["Priority Assignment"]
        Priority --> SumTree["SumTree Data Structure"]
        SumTree --> Sampling["Priority-Based Sampling"]
        Sampling --> Update["Network Update"]
        Update --> |"New TD Errors"| Priority
    end

    subgraph "SumTree Implementation"
        direction TB
        Root["Root Node (Total Priority)"] --> Left["Left Subtree"]
        Root --> Right["Right Subtree"]
        Left --> LL["Left Leaves"]
        Left --> LR["Right Leaves"]
        Right --> RL["Left Leaves"]
        Right --> RR["Right Leaves"]
        LL & LR & RL & RR --> |"Store"| Data["Experience Data Array"]
    end
```

#### Implementation

The repository implements PER using a SumTree data structure, which allows efficient storage and retrieval of experiences based on their priorities. The SumTree class maintains a binary tree where leaf nodes contain the priorities and a separate array stores the actual experience data.

Key operations:
- `add` - Adds a new experience with a given priority
- `update` - Updates the priority of an existing experience
- `get_leaf` - Samples experiences based on their priorities
- `batch_update` - Updates priorities for a batch of experiences after learning

Sources: [DuelingDQN/models.py:12-116](), [readme.md:502-520]()

## Implementation Details

### DuelingDQN with PER

The repository implements a complete DuelingDQN with Prioritized Experience Replay. The main components are:

1. `SumTree` - Data structure for efficient priority-based sampling
2. `MEMORY_BUFFER_PER` - Memory buffer that uses SumTree for prioritized experience replay
3. `_DQN` - Neural network with separate value and advantage streams
4. `DuelingDQN` - Main class that brings everything together

#### Network Architecture

The Dueling DQN architecture splits the network into two streams after a common feature layer:

```python
def forward(self, x: t.Tensor) -> t.Tensor:
    feature1 = F.relu(self.feature_layer(x))
    feature2 = F.relu(self.feature_layer(x))
    # value
    value = self.value_layer(feature1)
    # advantage
    advantage = self.advantage_layer(feature2)
    # advantage satisfies sum(advantage)=0
    return value+advantage-advantage.mean(dim=1, keepdim=True)
```

Sources: [DuelingDQN/models.py:135-144]()

#### Training Process

The training process follows these steps:

1. Choose actions using ε-greedy policy
2. Store transitions (s,a,r,s') in the prioritized replay buffer
3. Sample a batch of transitions based on their priorities
4. Calculate TD-targets using the target network
5. Update the main network using the sampled batch
6. Periodically update the target network
7. Update priorities in the replay buffer based on new TD-errors

Sources: [DuelingDQN/models.py:178-226]()

## Comparison of Value-Based Methods

| Method | Key Feature | Advantage | Limitation |
|--------|-------------|-----------|------------|
| Q-Learning | Off-policy TD learning | Simple, works with discrete action spaces | Tabular method, limited to small state spaces |
| SARSA | On-policy TD learning | More conservative, better in risky environments | Tabular method, limited to small state spaces |
| DQN | Neural network approximation | Handles large state spaces | Overestimation bias, training instability |
| Double DQN | Decoupled action selection/evaluation | Reduces overestimation | Slightly more complex implementation |
| Dueling DQN | Value/Advantage decomposition | Better policy evaluation | More parameters to learn |
| DQN with PER | Priority-based sampling | More efficient learning | Implementation complexity, additional hyperparameters |

Sources: [readme.md:320-520]()

## When to Use Value-Based Methods

Value-based methods are most suitable when:

1. The environment has a discrete action space
2. The optimal policy is deterministic
3. The goal is to find the optimal action for each state

For continuous action spaces or when stochastic policies are needed, consider using [Policy-Based Methods](#3) or [Actor-Critic Methods](#4) instead.

Sources: [readme.md:522-570]()

---

