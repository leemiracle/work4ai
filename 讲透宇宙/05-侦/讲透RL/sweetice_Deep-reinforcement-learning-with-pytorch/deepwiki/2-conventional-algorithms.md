<!-- source: DeepWiki mcp.deepwiki.com · repo sweetice/Deep-reinforcement-learning-with-pytorch · page 2 Conventional Algorithms · fetched 2026-12-07 -->

# Conventional Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char00 Conventional Algorithms/Q-learning.py](Char00 Conventional Algorithms/Q-learning.py)
- [Char00 Conventional Algorithms/Sarsa.py](Char00 Conventional Algorithms/Sarsa.py)
- [Char00 Conventional Algorithms/gridworld.py](Char00 Conventional Algorithms/gridworld.py)

</details>



## Purpose and Scope

This document covers the implementation of conventional reinforcement learning algorithms in the repository. These algorithms are tabular methods that form the foundation of more complex deep reinforcement learning approaches. They include Q-learning and SARSA, implemented in a simple gridworld environment. For information about more advanced deep reinforcement learning techniques, see [Deep Q-Networks (DQN)](#3).

## Overview of Tabular Reinforcement Learning Methods

Conventional reinforcement learning algorithms represent value functions using tables (arrays) rather than neural networks. These tabular methods are simpler to implement and understand, making them excellent starting points for learning reinforcement learning concepts.

The repository implements two key tabular methods:
- **Q-learning**: An off-policy temporal-difference learning algorithm
- **SARSA**: An on-policy temporal-difference learning algorithm

Both algorithms interact with a custom GridWorld environment to demonstrate fundamental RL concepts.

```mermaid
flowchart TD
    subgraph "Conventional Algorithms"
        direction TB
        qlearning["Q-learning"]
        sarsa["SARSA"]
        grid["GridWorld Environment"]
        
        qlearning -->|"interacts with"| grid
        sarsa -->|"interacts with"| grid
    end
    
    subgraph "Common Components"
        direction TB
        qtable["Q-table"]
        policy["Epsilon-Greedy Policy"]
        update["TD Update Rules"]
    end
    
    qlearning -->|"uses"| qtable
    qlearning -->|"uses"| policy
    qlearning -->|"applies"| update
    
    sarsa -->|"uses"| qtable
    sarsa -->|"uses"| policy
    sarsa -->|"applies"| update
```

Sources: [Char00 Conventional Algorithms/Q-learning.py](Char00 Conventional Algorithms/Q-learning.py), [Char00 Conventional Algorithms/Sarsa.py](Char00 Conventional Algorithms/Sarsa.py), [Char00 Conventional Algorithms/gridworld.py](Char00 Conventional Algorithms/gridworld.py)

## Common Implementation Components

### Q-Table Structure

Both Q-learning and SARSA use a Q-table to store action-value functions. The Q-table is represented as a Pandas DataFrame where:
- Rows correspond to states
- Columns correspond to actions
- Values represent expected future rewards

```mermaid
graph TD
    subgraph "build_q_table Function"
        direction TB
        input["Inputs:
        n_state: Number of states
        actions: List of possible actions"]
        
        process["Create DataFrame with:
        - Zeros matrix of size n_state × len(actions)
        - Row indices: state numbers
        - Column indices: action names"]
        
        output["Output:
        q_table: DataFrame containing Q-values"]
        
        input --> process --> output
    end
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:14-20](Char00 Conventional Algorithms/Q-learning.py), [Char00 Conventional Algorithms/Sarsa.py:15-21](Char00 Conventional Algorithms/Sarsa.py)

### Epsilon-Greedy Policy

Both algorithms implement an epsilon-greedy policy to balance exploration and exploitation:
- With probability ε (EPSILON): Choose the action with the highest Q-value (exploitation)
- With probability 1-ε: Choose a random action (exploration)
- If all Q-values for a state are 0, a random action is chosen

```mermaid
flowchart TD
    start["choose_action(state, q_table)"]
    get_q["Get Q-values for current state"]
    random["Generate random value between 0 and 1"]
    check["Is random value > EPSILON OR all Q-values = 0?"]
    explore["Choose random action (Exploration)"]
    exploit["Choose action with highest Q-value (Exploitation)"]
    return["Return selected action"]
    
    start --> get_q --> random --> check
    check -->|"Yes"| explore --> return
    check -->|"No"| exploit --> return
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:22-29](Char00 Conventional Algorithms/Q-learning.py), [Char00 Conventional Algorithms/Sarsa.py:23-30](Char00 Conventional Algorithms/Sarsa.py)

## Q-Learning Implementation

Q-learning is an off-policy TD control algorithm that updates its Q-values using the maximum Q-value of the next state, regardless of the action actually taken.

### Algorithm Flow

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant E as "Environment"
    participant Q as "Q-table"
    
    Note over A,Q: For each episode:
    A->>A: Initialize state = 0
    loop Until terminal state reached
        A->>Q: Look up state's Q-values
        A->>A: Choose action using epsilon-greedy policy
        A->>E: Take action
        E->>A: Return next_state, reward
        
        alt next_state is terminal
            A->>Q: Q-target = reward
        else
            A->>Q: delta = reward + GAMMA * max(next_state_Q_values) - current_Q_value
            A->>Q: Update Q[state,action] += ALPHA * delta
        end
        
        A->>A: state = next_state
    end
```

### Key Functions and Parameters

- **build_q_table**: Initializes the Q-table with zeros
- **choose_action**: Selects actions using an epsilon-greedy policy
- **get_env_feedback**: Simulates the environment's response
- **update_env**: Visualizes the current state of the environment
- **q_learning**: Main algorithm loop

Key parameters:
- `ALPHA` (0.1): Learning rate
- `GAMMA` (0.95): Discount factor
- `EPSILON` (0.9): Exploration-exploitation parameter
- `N_STATE` (20): Number of states in the environment
- `ACTIONS` (['left', 'right']): Available actions
- `MAX_EPISODES` (200): Maximum number of training episodes

Sources: [Char00 Conventional Algorithms/Q-learning.py:62-86](Char00 Conventional Algorithms/Q-learning.py)

## SARSA Implementation

SARSA (State-Action-Reward-State-Action) is an on-policy TD control algorithm. Unlike Q-learning, it updates Q-values based on the action actually taken in the next state.

### Algorithm Flow

```mermaid
sequenceDiagram
    participant A as "Agent"
    participant E as "Environment"
    participant Q as "Q-table"
    
    Note over A,Q: For each episode:
    A->>A: Initialize state = 0
    loop Until terminal state reached
        A->>Q: Look up state's Q-values
        A->>A: Choose action using epsilon-greedy policy
        A->>E: Take action
        E->>A: Return next_state, reward
        
        alt next_state is not terminal
            A->>A: Choose next_action using epsilon-greedy policy
        else
            A->>A: next_action = action
        end
        
        alt next_state is terminal
            A->>Q: Q-target = reward
        else
            A->>Q: delta = reward + GAMMA * Q[next_state,next_action] - Q[state,action]
            A->>Q: Update Q[state,action] += ALPHA * delta
        end
        
        A->>A: state = next_state
    end
```

### Key Differences from Q-Learning

The main difference between SARSA and Q-learning lies in the update rule:

- **Q-learning (Off-policy)**: Updates Q-values using the maximum Q-value of the next state
  ```
  Q(s,a) += ALPHA * (reward + GAMMA * max(Q(s')) - Q(s,a))
  ```

- **SARSA (On-policy)**: Updates Q-values using the Q-value of the action actually taken in the next state
  ```
  Q(s,a) += ALPHA * (reward + GAMMA * Q(s',a') - Q(s,a))
  ```

This difference is implemented in the code:
- Q-learning uses `q_table.iloc[next_state,:].max()` [Q-learning.py:78](Char00 Conventional Algorithms/Q-learning.py)
- SARSA uses `q_table.loc[next_state,next_action]` [Sarsa.py:84](Char00 Conventional Algorithms/Sarsa.py)

Sources: [Char00 Conventional Algorithms/Sarsa.py:63-92](Char00 Conventional Algorithms/Sarsa.py)

## GridWorld Environment

The repository includes a simple GridWorld environment for both algorithms, but also uses a more elaborate `GridWorld` class defined in [gridworld.py](Char00 Conventional Algorithms/gridworld.py). 

### Environment Structure

```mermaid
classDiagram
    class GridWorld {
        +int world_row
        +int world_col
        +int action_space_size
        +array transition_matrix
        +array reward_matrix
        +array state_matrix
        +array position
        +setTransitionMatrix()
        +setRewardMatrix()
        +setStateMatrix()
        +setPosition()
        +render()
        +reset()
        +step()
    }
```

### Key Components

1. **State Space**: A grid of cells represented by coordinates (`[row, col]`)
2. **Action Space**: Four possible actions (UP, RIGHT, DOWN, LEFT)
3. **State Matrix**: Defines the grid structure
   - 0: Regular walkable states
   - -1: Obstacle states (not walkable)
   - +1: Terminal states
4. **Reward Matrix**: Defines the reward for each state
5. **Transition Matrix**: Defines the probability of transitioning to each state

### Environment Dynamics

The `step()` method handles the agent's movement:
1. Selects the actual action based on the transition probabilities
2. Calculates the new position based on the action
3. Checks if the new position is valid
4. Returns the new position, reward, and terminal state flag

The simplified environment used in Q-learning.py and Sarsa.py represents a linear path to a terminal state, while the GridWorld class supports more complex scenarios with obstacles and custom reward structures.

Sources: [Char00 Conventional Algorithms/gridworld.py:4-152](Char00 Conventional Algorithms/gridworld.py)

## Implementation Comparison

| Feature | Q-learning | SARSA |
|---------|------------|-------|
| Update Method | Off-policy | On-policy |
| Update Target | max Q-value of next state | Q-value of action taken in next state |
| Exploration | Epsilon-greedy | Epsilon-greedy |
| Default Parameters | ALPHA=0.1, GAMMA=0.95, EPSILON=0.9 | ALPHA=0.1, GAMMA=0.95, EPSILON=0.9 |
| Environment | Linear path (N_STATE=20) | Linear path (N_STATE=6) |

Sources: [Char00 Conventional Algorithms/Q-learning.py](Char00 Conventional Algorithms/Q-learning.py), [Char00 Conventional Algorithms/Sarsa.py](Char00 Conventional Algorithms/Sarsa.py)

## Training and Visualization

Both algorithms include visualization and performance tracking:

1. **Environment Visualization**: A simple text-based representation of the current state
2. **Step Counter**: Tracks the number of steps taken to reach the terminal state
3. **Performance Plotting**: Plots the number of steps per episode to show learning progress

```mermaid
flowchart TD
    subgraph "Training Process"
        initialize["Initialize Q-table with zeros"]
        episode_loop["For each episode"]
        state_init["Initialize state = 0"]
        action_loop["Until terminal state reached"]
        choose["Choose action using epsilon-greedy"]
        step["Take action, get next_state and reward"]
        update["Update Q-value"]
        transition["state = next_state"]
        visualize["Visualize environment"]
        track["Track steps taken"]
        plot["Plot performance metrics"]
        
        initialize --> episode_loop --> state_init --> action_loop
        action_loop --> choose --> step --> update --> transition
        transition --> visualize --> action_loop
        action_loop -->|"Terminal state reached"| track
        episode_loop -->|"All episodes completed"| plot
    end
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:88-98](Char00 Conventional Algorithms/Q-learning.py), [Char00 Conventional Algorithms/Sarsa.py:94-104](Char00 Conventional Algorithms/Sarsa.py)

---

