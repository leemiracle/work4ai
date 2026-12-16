<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Q-Learning Implementation · fetched 2026-12-07 -->

# Q-Learning Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/policy_iteration.py](1-grid-world/1-policy-iteration/policy_iteration.py)
- [1-grid-world/2-value-iteration/value_iteration.py](1-grid-world/2-value-iteration/value_iteration.py)
- [1-grid-world/4-sarsa/.python-version](1-grid-world/4-sarsa/.python-version)
- [1-grid-world/5-q-learning/.python-version](1-grid-world/5-q-learning/.python-version)
- [1-grid-world/5-q-learning/q_learning_agent.py](1-grid-world/5-q-learning/q_learning_agent.py)

</details>



## Purpose and Scope

This document explains the implementation of Q-Learning in the Grid World environment. Q-Learning is a value-based, model-free reinforcement learning algorithm that learns optimal action-value functions (Q-values) through interaction with the environment. This page focuses on the tabular Q-Learning implementation found in the Grid World section of the repository. For information about other variants like Deep Q-Networks, see [DQN for CartPole](#5.1).

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:1-70]()

## Q-Learning Algorithm Overview

Q-Learning is a temporal difference learning algorithm that directly approximates the optimal action-value function, regardless of the policy being followed. It learns from experience tuples in the form of `(state, action, reward, next_state)` and updates its estimates using the Bellman Optimality Equation.

### Q-Learning Update Rule

The core of Q-Learning is the following update rule:

```
Q(s, a) = Q(s, a) + α [r + γ * max_a' Q(s', a') - Q(s, a)]
```

Where:
- `Q(s, a)` is the estimated value of taking action `a` in state `s`
- `α` is the learning rate
- `r` is the reward received
- `γ` is the discount factor
- `max_a' Q(s', a')` is the maximum Q-value for the next state `s'` across all actions

This update rule directly approximates the optimal action-value function independent of the agent's actual behavior, making Q-Learning an off-policy learning algorithm.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:15-20]()

## Q-Learning Algorithm Flow

```mermaid
flowchart TD
    A["Initialize Q-table"] --> B["Choose action using ε-greedy policy"]
    B --> C["Execute action, observe reward and next state"]
    C --> D["Update Q-value using Q-Learning update rule"]
    D --> E["Current state = Next state"]
    E --> F{"Terminal state reached?"}
    F -->|"No"| B
    F -->|"Yes"| G["End episode"]
    G --> H{"Maximum episodes reached?"}
    H -->|"No"| I["Reset environment"]
    I --> B
    H -->|"Yes"| J["End training"]

```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:47-69]()

## Implementation Details

### Q-Learning Agent Class

The implementation is centered around the `QLearningAgent` class, which maintains and updates the Q-table.

```mermaid
classDiagram
    class QLearningAgent {
        -actions
        -learning_rate
        -discount_factor
        -epsilon
        -q_table
        +learn(state, action, reward, next_state)
        +get_action(state)
        +arg_max(state_action)
    }
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:6-45]()

### Key Components

#### 1. Agent Initialization

The `QLearningAgent` initializes with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| actions | [0, 1, 2, 3] | List of available actions (up, down, left, right) |
| learning_rate | 0.01 | Rate at which Q-values are updated |
| discount_factor | 0.9 | Weight given to future rewards |
| epsilon | 0.1 | Probability of taking a random action (exploration) |
| q_table | defaultdict | Dictionary mapping states to action values |

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:7-13]()

#### 2. Learning Mechanism

The `learn` method implements the Q-Learning update rule:

```python
def learn(self, state, action, reward, next_state):
    current_q = self.q_table[state][action]
    # using Bellman Optimality Equation to update q function
    new_q = reward + self.discount_factor * max(self.q_table[next_state])
    self.q_table[state][action] += self.learning_rate * (new_q - current_q)
```

Notice the use of `max(self.q_table[next_state])` to find the maximum Q-value for the next state, which implements the off-policy nature of Q-Learning.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:16-20]()

#### 3. Action Selection

The `get_action` method implements the ε-greedy policy:

```mermaid
flowchart TD
    A["get_action(state)"] --> B{"Random value < epsilon?"}
    B -->|"Yes"| C["Select random action"]
    B -->|"No"| D["Get Q-values for current state"]
    D --> E["Select action with highest Q-value"]
    E --> F["Break ties randomly"]
    C --> G["Return action"]
    F --> G
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:23-32]()

#### 4. Breaking Ties

The `arg_max` method handles situations where multiple actions have the same maximum Q-value:

```python
@staticmethod
def arg_max(state_action):
    max_index_list = []
    max_value = state_action[0]
    for index, value in enumerate(state_action):
        if value > max_value:
            max_index_list.clear()
            max_value = value
            max_index_list.append(index)
        elif value == max_value:
            max_index_list.append(index)
    return random.choice(max_index_list)
```

This method ensures that ties are broken randomly, which is important for exploration and avoiding biases in the learning process.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:34-45]()

## Training Process

```mermaid
sequenceDiagram
    participant Agent as "QLearningAgent"
    participant Env as "Grid World Environment"
    
    Note over Agent, Env: Training Loop (1000 episodes)
    
    Agent->>Env: reset()
    Env-->>Agent: initial state
    
    loop Until episode ends
        Agent->>Agent: get_action(state)
        Agent->>Env: step(action)
        Env-->>Agent: next_state, reward, done
        Agent->>Agent: learn(state, action, reward, next_state)
        Note over Agent: Update state = next_state
        Env->>Env: print_value_all(q_table)
        
        alt If done == True
            Note over Agent, Env: Break loop, end episode
        end
    end
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:47-69]()

## Comparison with Other Algorithms

### Q-Learning vs. SARSA

Q-Learning differs from SARSA (State-Action-Reward-State-Action) in how it updates the Q-values:

```mermaid
flowchart LR
    subgraph "SARSA (On-Policy)"
        S1[("s, a")] --> R1["r"]
        R1 --> S2[("s', a'")]
        S2 --> U1["Update Q(s,a) using a' chosen by policy"]
    end
    
    subgraph "Q-Learning (Off-Policy)"
        S3[("s, a")] --> R2["r"]
        R2 --> S4[("s'")]
        S4 --> U2["Update Q(s,a) using max Q(s',a')"]
    end
```

| Algorithm | Update Rule | Policy |
|-----------|-------------|--------|
| SARSA | Q(s,a) += α[r + γQ(s',a') - Q(s,a)] | On-Policy (uses policy's next action) |
| Q-Learning | Q(s,a) += α[r + γmax<sub>a'</sub>Q(s',a') - Q(s,a)] | Off-Policy (uses best possible next action) |

While SARSA takes into account the agent's policy when updating Q-values, Q-Learning directly approximates the optimal Q-function regardless of the policy being followed.

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:16-20](), [1-grid-world/4-sarsa/.python-version:1-2]()

## Q-Learning in the Repository Context

Q-Learning serves as a bridge between basic temporal difference methods like SARSA and more advanced deep reinforcement learning algorithms like DQN.

```mermaid
graph LR
    subgraph "Grid World"
        PI["Policy Iteration"] --> VI["Value Iteration"]
        VI --> MC["Monte Carlo"]
        MC --> SARSA["SARSA"]
        SARSA --> QL["Q-Learning"]
        QL --> DS["Deep SARSA"]
        DS --> PG["REINFORCE"]
    end
    
    subgraph "Advanced Environments"
        QL -.-> DQN["DQN (CartPole)"]
        DQN --> DDQN["Double DQN"]
    end
```

Sources: [1-grid-world/5-q-learning/q_learning_agent.py:1-70](), [1-grid-world/2-value-iteration/value_iteration.py:1-64](), [1-grid-world/1-policy-iteration/policy_iteration.py:1-103]()

## Conclusion

The Q-Learning implementation in this repository provides a clean, tabular version of the algorithm applied to the Grid World environment. It demonstrates the fundamental principles of Q-Learning:

1. Off-policy learning by using the maximum possible future Q-value
2. Balancing exploration and exploitation through an ε-greedy policy
3. Iterative improvement of Q-value estimates through temporal difference learning

This implementation serves as a foundation for understanding more complex reinforcement learning algorithms in the repository, particularly those that extend Q-Learning to accommodate deep neural networks and more challenging environments.

---

