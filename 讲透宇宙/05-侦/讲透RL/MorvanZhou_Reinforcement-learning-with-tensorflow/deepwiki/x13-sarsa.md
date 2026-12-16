<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page SARSA · fetched 2026-11-13 -->

# SARSA

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/3_Sarsa_maze/RL_brain.py](contents/3_Sarsa_maze/RL_brain.py)

</details>



SARSA (State-Action-Reward-State-Action) is an on-policy reinforcement learning algorithm that learns to make decisions by directly experiencing the environment. This page documents the SARSA implementation in the Reinforcement Learning with TensorFlow repository.

For information about Q-Learning, see [Q-Learning](#2.1.1). For SARSA with eligibility traces, see [SARSA(λ)](#2.1.3).

## Purpose

SARSA is designed to learn action-value functions from interaction with the environment. As an on-policy method, SARSA learns the value of the policy being followed, including exploratory actions. This contrasts with off-policy methods like Q-Learning, which learn about the optimal policy regardless of the actions being taken.

## Algorithm Overview

SARSA derives its name from the quintuple (S, A, R, S', A') that forms the core of the algorithm:
- S: Current state
- A: Current action
- R: Reward received
- S': Next state
- A': Next action

The key update rule for SARSA is:

```
Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]
```

Where:
- Q(s,a) is the estimated value of taking action a in state s
- α (alpha) is the learning rate
- r is the reward received
- γ (gamma) is the discount factor for future rewards
- s' is the next state
- a' is the next action (selected using the current policy)

### SARSA vs Q-Learning

SARSA differs from Q-Learning primarily in how it updates the Q-values:

```mermaid
graph TB
    subgraph "SARSA (On-Policy)"
        SA1["State (s)"] -->|"Action (a)"| SA2["Reward (r)"]
        SA2 --> SA3["Next State (s')"]
        SA3 -->|"Next Action (a')"| SA4["Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    end
    
    subgraph "Q-Learning (Off-Policy)"
        QL1["State (s)"] -->|"Action (a)"| QL2["Reward (r)"]
        QL2 --> QL3["Next State (s')"]
        QL3 -->|"max Q(s',a')"| QL4["Q(s,a) ← Q(s,a) + α[r + γ max_a' Q(s',a') - Q(s,a)]"]
    end
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:49-77]()

## Implementation Details

In this repository, SARSA is implemented as the `SarsaTable` class in the `RL_brain.py` file, which inherits from a base `RL` class.

```mermaid
classDiagram
    RL <|-- SarsaTable
    RL <|-- QLearningTable
    
    class RL {
        +q_table : DataFrame
        +actions : list
        +lr : float
        +gamma : float
        +epsilon : float
        +__init__(action_space, learning_rate, reward_decay, e_greedy)
        +check_state_exist(state)
        +choose_action(observation)
        +learn(*args)
    }
    
    class SarsaTable {
        +__init__(actions, learning_rate, reward_decay, e_greedy)
        +learn(s, a, r, s_, a_)
    }
    
    class QLearningTable {
        +__init__(actions, learning_rate, reward_decay, e_greedy)
        +learn(s, a, r, s_)
    }
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:12-47](), [contents/3_Sarsa_maze/RL_brain.py:65-77]()

### Class Components

#### RL Base Class

The `RL` base class provides common functionality for reinforcement learning algorithms:

1. **Initialization**: Sets up the Q-table and learning parameters
   - `actions`: List of possible actions
   - `lr`: Learning rate (default: 0.01)
   - `gamma`: Reward decay/discount factor (default: 0.9)
   - `epsilon`: Exploration rate (default: 0.9)

2. **Q-Table**: Implemented as a pandas DataFrame with actions as columns and states as indices

3. **Action Selection**: The `choose_action` method implements ε-greedy policy:
   - With probability `epsilon`, choose the action with highest value
   - With probability `1-epsilon`, choose a random action

4. **State Management**: The `check_state_exist` method ensures new states are added to the Q-table

Sources: [contents/3_Sarsa_maze/RL_brain.py:12-46]()

#### SarsaTable Class

The `SarsaTable` class extends the `RL` class and implements the SARSA-specific functionality:

1. **Constructor**: Inherits from the `RL` base class
   ```python
   def __init__(self, actions, learning_rate=0.01, reward_decay=0.9, e_greedy=0.9):
       super(SarsaTable, self).__init__(actions, learning_rate, reward_decay, e_greedy)
   ```

2. **Learning Method**: Implements the SARSA update rule
   ```python
   def learn(self, s, a, r, s_, a_):
       self.check_state_exist(s_)
       q_predict = self.q_table.loc[s, a]
       if s_ != 'terminal':
           q_target = r + self.gamma * self.q_table.loc[s_, a_]  # next state is not terminal
       else:
           q_target = r  # next state is terminal
       self.q_table.loc[s, a] += self.lr * (q_target - q_predict)  # update
   ```

The key distinction from Q-Learning is that SARSA uses the actual next action (`a_`) selected by the policy, whereas Q-Learning would use the best possible next action.

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Algorithm Workflow

The SARSA algorithm follows this workflow:

```mermaid
graph TD
    Start["Initialize Q-table"] --> EpisodeLoop["For each episode:"]
    EpisodeLoop --> InitState["Initialize state s"]
    InitState --> ChooseA["Choose action a from s using policy (e.g., ε-greedy)"]
    ChooseA --> StepLoop["For each step of episode:"]
    StepLoop --> TakeA["Take action a, observe r, s'"]
    TakeA --> ChooseNextA["Choose a' from s' using policy"]
    ChooseNextA --> UpdateQ["Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    UpdateQ --> StateUpdate["s ← s', a ← a'"]
    StateUpdate --> StepLoop
    StateUpdate -- "if episode ends" --> EpisodeLoop
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Usage Example

To use the SARSA implementation in this repository, you typically follow these steps:

1. Initialize the SARSA agent:
   ```python
   sarsa = SarsaTable(actions=list(range(n_actions)))
   ```

2. In each episode:
   - Initialize the environment and get the starting state
   - Choose an action using the ε-greedy policy
   - For each step:
     - Take the action and get the reward and next state
     - Choose the next action using the same policy
     - Update the Q-values using the `learn` method
     - Update the current state and action

Here's a pseudocode example of the usage pattern:

```python
# Initialize SARSA agent
sarsa = SarsaTable(actions=list(range(n_actions)))

# Training loop
for episode in range(n_episodes):
    # Get initial state
    state = env.reset()
    
    # Choose action using epsilon-greedy
    action = sarsa.choose_action(str(state))
    
    while True:
        # Take action, observe next state and reward
        next_state, reward, done = env.step(action)
        
        # Choose next action using same policy
        next_action = sarsa.choose_action(str(next_state))
        
        # Learn from this transition
        sarsa.learn(str(state), action, reward, str(next_state), next_action)
        
        # Update state and action
        state = next_state
        action = next_action
        
        # Check if episode is done
        if done:
            break
```

Sources: [contents/3_Sarsa_maze/RL_brain.py:32-43](), [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Key Characteristics

1. **On-policy Learning**: SARSA learns the value of the policy being followed, including exploratory actions.

2. **Safe Learning**: Because SARSA considers the actual next action (including exploratory ones), it tends to be more conservative and can avoid risky states during training.

3. **Q-table Implementation**: The current implementation uses a tabular method (pandas DataFrame) to store Q-values, which works well for environments with discrete state and action spaces.

4. **Exploration vs. Exploitation**: The implementation uses an ε-greedy policy to balance exploration (trying new actions) and exploitation (choosing the best-known action).

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

## Conclusion

SARSA is a fundamental on-policy reinforcement learning algorithm that learns by directly experiencing the environment. It tends to find safer policies compared to off-policy methods like Q-Learning, especially in environments where exploration might lead to negative outcomes.

The implementation in this repository provides a clean, educational example of SARSA that makes it easy to understand the core concepts of the algorithm.

Sources: [contents/3_Sarsa_maze/RL_brain.py:65-77]()

---

