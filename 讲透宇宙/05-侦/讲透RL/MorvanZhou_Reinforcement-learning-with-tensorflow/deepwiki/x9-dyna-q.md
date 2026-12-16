<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page Dyna-Q · fetched 2026-11-13 -->

# Dyna-Q

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/11_Dyna_Q/RL_brain.py](contents/11_Dyna_Q/RL_brain.py)

</details>



## Purpose and Overview

This page documents the Dyna-Q algorithm implementation in the repository. Dyna-Q is a model-based reinforcement learning algorithm that combines direct learning from real experiences with planning from simulated experiences. Unlike basic value-based methods like [Q-Learning](#2.1.1) or [SARSA](#2.1.2), Dyna-Q enhances learning efficiency by leveraging a model of the environment to simulate additional experiences.

## Algorithm Concept

Dyna-Q extends Q-learning by adding a planning phase that uses a model of the environment to generate simulated experiences. This approach allows the agent to learn from both real and simulated experiences, often leading to faster convergence.

The algorithm follows these key steps:
1. Collect a real experience by interacting with the environment
2. Update the Q-table based on this real experience (direct RL)
3. Update the environment model with this real experience
4. Perform multiple planning steps by simulating experiences using the model and updating the Q-table accordingly

```mermaid
flowchart TD
    subgraph "Dyna-Q Algorithm"
        A["Choose action using\nε-greedy policy"] --> B["Execute action in\nreal environment"]
        B --> C["Observe reward and\nnext state"]
        C --> D["Update Q-table\n(Direct RL)"]
        D --> E["Update environment\nmodel"]
        E --> F["Perform n planning steps"]
        F --> A
        
        subgraph "Planning Loop"
            G["Sample state-action\nfrom model"] --> H["Get predicted reward\nand next state"]
            H --> I["Update Q-table using\nsimulated experience"]
            I --> J["Repeat n times"]
            J -.-> G
        end
        
        F --- G
    end
```

Sources: [contents/11_Dyna_Q/RL_brain.py:1-87]()

## Implementation Components

The Dyna-Q implementation consists of two main classes:

1. `QLearningTable`: Handles the standard Q-learning functionality
2. `EnvModel`: Stores and retrieves past experiences for planning

### Class Structure

```mermaid
classDiagram
    class QLearningTable {
        +DataFrame q_table
        +list actions
        +float lr
        +float gamma
        +float epsilon
        +choose_action(observation)
        +learn(s, a, r, s_)
        +check_state_exist(state)
    }
    
    class EnvModel {
        +DataFrame database
        +list actions
        +store_transition(s, a, r, s_)
        +sample_s_a()
        +get_r_s_(s, a)
    }
    
    QLearningTable -- EnvModel : uses for planning
```

Sources: [contents/11_Dyna_Q/RL_brain.py:12-87]()

## QLearningTable Class

The `QLearningTable` class implements the standard Q-learning algorithm with an epsilon-greedy policy:

### Key Methods:

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `__init__` | Initialize parameters | Sets learning rate, discount factor, exploration probability, and creates empty Q-table |
| `choose_action` | Select action using ε-greedy policy | With probability ε, chooses best action; otherwise chooses random action |
| `learn` | Update Q-value based on experience | Applies Q-learning update rule: Q(s,a) ← Q(s,a) + α[r + γ·max_a'Q(s',a') - Q(s,a)] |
| `check_state_exist` | Ensure state exists in Q-table | Adds new state to Q-table if not already present |

Sources: [contents/11_Dyna_Q/RL_brain.py:12-59]()

## EnvModel Class

The `EnvModel` class acts as a memory buffer that stores past experiences and enables the planning phase of Dyna-Q by allowing the agent to sample from these experiences:

```mermaid
flowchart LR
    subgraph "EnvModel"
        A["store_transition(s, a, r, s_)"] --> B["database\n(Pandas DataFrame)"]
        B --> C["sample_s_a()"]
        B --> D["get_r_s_(s, a)"]
        C --> E["Random state-action pair"]
        D --> F["Reward and next state"]
    end
```

### Key Methods:

| Method | Purpose | Implementation Details |
|--------|---------|------------------------|
| `__init__` | Initialize database | Creates empty DataFrame to store transitions |
| `store_transition` | Record experience | Stores (reward, next_state) for a given (state, action) in the database |
| `sample_s_a` | Sample experience | Randomly selects a state-action pair from stored experiences |
| `get_r_s_` | Retrieve outcome | Returns reward and next state for a given state-action pair |

Sources: [contents/11_Dyna_Q/RL_brain.py:62-87]()

## Data Flow and Execution

The Dyna-Q algorithm integrates direct learning and planning through the following data flow:

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant QL as "QLearningTable"
    participant EM as "EnvModel"
    participant Env as "Environment"
    
    note over Agent,Env: Direct Learning Phase
    Agent->>QL: Get action for current state
    QL-->>Agent: Action (from choose_action)
    Agent->>Env: Execute action
    Env-->>Agent: Reward, next state
    Agent->>QL: learn(state, action, reward, next_state)
    Agent->>EM: store_transition(state, action, reward, next_state)
    
    note over Agent,EM: Planning Phase
    loop n times
        Agent->>EM: sample_s_a()
        EM-->>Agent: sampled state, action
        Agent->>EM: get_r_s_(state, action)
        EM-->>Agent: reward, next_state
        Agent->>QL: learn(state, action, reward, next_state)
    end
```

Sources: [contents/11_Dyna_Q/RL_brain.py:12-87]()

## Implementation Details

### Environment Model Implementation

The environment model in this implementation is a simple memory buffer that stores past transitions rather than a predictive model that generalizes to unseen states. The comment in the code explains this approach:

```
"the simplest case is to think about the model is a memory which has all past transition information"
```

Each transition is stored in a pandas DataFrame where:
- Rows represent states
- Columns represent actions
- Cell values contain tuples of (reward, next_state)

Sources: [contents/11_Dyna_Q/RL_brain.py:62-87]()

### Q-Learning Implementation

The Q-learning component follows the standard algorithm with these specifics:

1. Q-values are stored in a pandas DataFrame
2. Action selection uses epsilon-greedy with random tie-breaking:
   ```python
   state_action = state_action.reindex(np.random.permutation(state_action.index))
   ```
3. Q-value updates follow the standard formula:
   ```python
   self.q_table.loc[s, a] += self.lr * (q_target - q_predict)
   ```

Sources: [contents/11_Dyna_Q/RL_brain.py:12-59]()

## Differences from Standard Q-Learning

Dyna-Q enhances standard Q-learning in several important ways:

| Feature | Q-Learning | Dyna-Q |
|---------|------------|--------|
| Experience Source | Real environment only | Real environment + simulated experiences |
| Model Usage | No model | Maintains a model of environment transitions |
| Learning Updates | One update per real step | One update from real experience + n updates from simulated experiences |
| Sample Efficiency | Lower | Higher (learns more from each real experience) |
| Computational Cost | Lower | Higher (additional planning computations) |

Sources: [contents/11_Dyna_Q/RL_brain.py:1-87]()

## Practical Considerations

When using the Dyna-Q implementation, consider the following:

1. The number of planning steps determines the balance between:
   - Additional learning from simulated experiences
   - Computational cost

2. The environment model quality affects planning effectiveness:
   - In this implementation, the model is perfect for visited state-action pairs
   - No generalization to unseen states (only replays past experiences)

3. Early in learning, the model has few experiences to sample from, making planning less effective

4. As learning progresses and more experiences are collected, planning becomes more valuable

Sources: [contents/11_Dyna_Q/RL_brain.py:1-87]()

---

