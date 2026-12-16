<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page Q-Learning · fetched 2026-11-13 -->

# Q-Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/1_command_line_reinforcement_learning/treasure_on_right.py](contents/1_command_line_reinforcement_learning/treasure_on_right.py)
- [contents/2_Q_Learning_maze/RL_brain.py](contents/2_Q_Learning_maze/RL_brain.py)
- [contents/2_Q_Learning_maze/maze_env.py](contents/2_Q_Learning_maze/maze_env.py)

</details>



## Purpose and Scope

This document describes the Q-Learning algorithm implementation in the Reinforcement Learning with TensorFlow repository. Q-Learning is a fundamental value-based reinforcement learning method that learns optimal action values (Q-values) for each state-action pair. This page focuses on the tabular Q-Learning implementation used primarily for discrete state and action spaces. For advanced value-based methods using neural networks, see [Deep Q-Network (DQN) Family](#2.2).

## Algorithm Overview

Q-Learning is an off-policy temporal difference learning algorithm that learns the value of actions in specific states without requiring a model of the environment. It maintains a table of Q-values for each state-action pair and updates these values based on observed rewards and estimated future returns.

```mermaid
flowchart TD
    S["State (s)"] --> A["Choose Action (a)"]
    A --> E["Execute Action in Environment"]
    E --> R["Get Reward (r)"]
    E --> NS["Observe Next State (s')"]
    R --> U["Update Q-Table:
    Q(s,a) ← Q(s,a) + α[r + γ·max_a'Q(s',a') - Q(s,a)]"]
    NS --> U
    U --> D{"Is s' terminal?"}
    D -->|"No"| S
    D -->|"Yes"| END["End Episode"]
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:33-40](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:77-101]()

### The Q-Learning Update Equation

The core of Q-Learning is the value update equation:

Q(s,a) ← Q(s,a) + α [r + γ · max<sub>a'</sub> Q(s',a') - Q(s,a)]

Where:
- Q(s,a) is the current Q-value for state s and action a
- α (alpha) is the learning rate
- r is the reward received
- γ (gamma) is the discount factor
- max<sub>a'</sub> Q(s',a') is the maximum Q-value for the next state s'
- [r + γ · max<sub>a'</sub> Q(s',a') - Q(s,a)] represents the temporal difference error

Sources: [contents/2_Q_Learning_maze/RL_brain.py:33-40](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:89-96]()

### Exploration vs. Exploitation

Q-Learning uses an epsilon-greedy strategy to balance exploration and exploitation:

```mermaid
flowchart TD
    Start --> Random["Generate random number"]
    Random --> Compare{"random < epsilon?"}
    Compare -->|"Yes (exploitation)"| Best["Choose action with highest Q-value 
    (break ties randomly)"]
    Compare -->|"No (exploration)"| Random_Action["Choose random action"]
    Best --> Execute["Execute chosen action"]
    Random_Action --> Execute
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:20-31](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:34-41]()

## Implementation Details

### Q-Table Structure

The Q-table is implemented as a pandas DataFrame with:
- Rows representing states
- Columns representing actions
- Cell values representing Q-values

```mermaid
graph TD
    subgraph "QLearningTable Class"
        init["__init__(actions, learning_rate, reward_decay, e_greedy)"]
        choose["choose_action(observation)"]
        learn["learn(s, a, r, s_)"]
        check["check_state_exist(state)"]
    end

    init --> choose
    choose --> learn
    learn --> check
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51]()

### Key Components

The `QLearningTable` class implements:

1. **Initialization**: Sets up the Q-table and parameters
   ```python
   def __init__(self, actions, learning_rate=0.01, reward_decay=0.9, e_greedy=0.9):
       self.actions = actions  # Available actions list
       self.lr = learning_rate  # Alpha (learning rate)
       self.gamma = reward_decay  # Gamma (discount factor)
       self.epsilon = e_greedy  # Epsilon for exploration
       self.q_table = pd.DataFrame(columns=self.actions, dtype=np.float64)
   ```

2. **Action Selection**: Chooses actions using epsilon-greedy strategy
   ```python
   def choose_action(self, observation):
       # Choose best action with probability epsilon
       # Choose random action with probability (1-epsilon)
   ```

3. **Learning Process**: Updates Q-values based on experience
   ```python
   def learn(self, s, a, r, s_):
       # Update Q-value using the Q-learning formula
   ```

4. **State Management**: Dynamically adds new states to the Q-table
   ```python
   def check_state_exist(self, state):
       # Add new state to Q-table if not already present
   ```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51]()

## Example Applications

### 1D Treasure Hunt

A simple one-dimensional environment where an agent must navigate to a treasure.

```mermaid
graph LR
    subgraph "1D Treasure Hunt Environment"
        S0["State 0"] --> S1["State 1"]
        S1 --> S2["State 2"]
        S2 --> S3["State 3"]
        S3 --> S4["State 4"]
        S4 --> S5["State 5 (Treasure)"]
    end
```

Key parameters:
- **States**: 6 positions along a line
- **Actions**: 'left', 'right'
- **Rewards**: 1 for reaching treasure, 0 otherwise
- **Learning parameters**: ε=0.9, α=0.1, γ=0.9

Sources: [contents/1_command_line_reinforcement_learning/treasure_on_right.py:16-22]()

### 2D Maze Navigation

A more complex environment where an agent navigates a 4x4 grid maze with obstacles.

```mermaid
graph TD
    subgraph "2D Maze Environment"
        direction TB
        A["Start (0,0)"] --"navigate"--> G["Goal (2,2)"]
        A --"avoid"--> H1["Hell (2,1)"]
        A --"avoid"--> H2["Hell (1,2)"]
    end
```

Key components:
- **States**: Coordinates in the maze (x, y)
- **Actions**: 'u' (up), 'd' (down), 'l' (left), 'r' (right)
- **Rewards**: 1 for reaching goal, -1 for hitting obstacles, 0 otherwise

Sources: [contents/2_Q_Learning_maze/maze_env.py:29-133]()

## Interaction Between Components

```mermaid
sequenceDiagram
    participant Agent as "QLearningTable (Agent)"
    participant Env as "Environment (Maze/1D World)"
    
    Agent->>Agent: Initialize Q-table
    loop For each episode
        Env->>Agent: Provide initial state s
        loop Until terminal state
            Agent->>Agent: choose_action(s) using ε-greedy
            Agent->>Env: Execute action a
            Env->>Agent: Return next state s', reward r, done
            Agent->>Agent: learn(s, a, r, s')
            Agent->>Agent: s = s'
        end
    end
    Agent->>Agent: Return learned Q-table
```

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:77-101]()

## Implementation Example

Here's how Q-Learning is implemented in the repository:

1. **Q-Table Initialization**:
   - Create empty pandas DataFrame with actions as columns
   - New states are added dynamically when encountered

2. **Action Selection (Epsilon-Greedy)**:
   - With probability ε, choose action with highest Q-value
   - With probability 1-ε, choose random action

3. **Q-Value Update**:
   - For non-terminal states: Q(s,a) += α * [r + γ * max<sub>a'</sub>Q(s',a') - Q(s,a)]
   - For terminal states: Q(s,a) += α * [r - Q(s,a)]

4. **Learning Loop**:
   - Initialize state
   - Choose action using epsilon-greedy
   - Take action, observe reward and next state
   - Update Q-value
   - Transition to next state
   - Repeat until terminal state

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:77-101]()

## Comparison with Other Value-Based Methods

Q-Learning is the foundation for more advanced algorithms in this repository:

```mermaid
graph TD
    QL["Q-Learning"] --> S["SARSA"]
    QL --> DQ["Dyna-Q"]
    S --> SL["SARSA-λ"]
    QL --> DQN["Deep Q-Network"]
    DQN --> DDQN["Double DQN"]
    DQN --> DuelDQN["Dueling DQN"]
    DQN --> PrioDQN["Prioritized Experience DQN"]
```

Key differences:
- **Q-Learning vs. SARSA**: Q-Learning is off-policy (learns optimal policy regardless of followed policy), while SARSA is on-policy (learns policy based on actual behavior).
- **Q-Learning vs. DQN**: Q-Learning uses a table for discrete state spaces, while DQN uses neural networks to approximate Q-values for continuous or high-dimensional state spaces.

Sources: [contents/2_Q_Learning_maze/RL_brain.py:12-51]()

## Key Parameters

| Parameter | Description | Typical Value | Impact |
|-----------|-------------|---------------|--------|
| Learning Rate (α) | Controls how much new information overrides old information | 0.01-0.1 | Higher values lead to faster learning but potential instability |
| Discount Factor (γ) | Determines importance of future rewards | 0.9-0.99 | Higher values emphasize long-term rewards |
| Exploration Rate (ε) | Controls exploration vs. exploitation | 0.9 (decreasing over time) | Higher values favor exploitation over exploration |

Sources: [contents/2_Q_Learning_maze/RL_brain.py:13-17](), [contents/1_command_line_reinforcement_learning/treasure_on_right.py:18-20]()

---

