# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char00 Conventional Algorithms/Q-learning.py](Char00 Conventional Algorithms/Q-learning.py)
- [Char00 Conventional Algorithms/Sarsa.py](Char00 Conventional Algorithms/Sarsa.py)
- [Char01 DQN/DQN.py](Char01 DQN/DQN.py)
- [Char01 DQN/naiveDQN.py](Char01 DQN/naiveDQN.py)

</details>



## Purpose and Scope

The Deep Reinforcement Learning with PyTorch repository provides implementations of reinforcement learning algorithms ranging from conventional tabular methods to deep reinforcement learning approaches. This repository serves as an educational resource for understanding the progression from basic reinforcement learning techniques to more advanced neural network-based implementations using PyTorch.

For detailed information about specific algorithm implementations, refer to [Conventional Algorithms](#2) and [Deep Q-Networks (DQN)](#3).

## Repository Structure

The repository is organized into chapters, each focusing on a specific category of reinforcement learning algorithms:

```mermaid
flowchart TD
    repo["Deep Reinforcement Learning with PyTorch"]
    conventional["Char00 Conventional Algorithms"]
    dqn["Char01 DQN"]
    
    repo --> conventional
    repo --> dqn
    
    conventional --> q_learning["Q-learning.py"]
    conventional --> sarsa["Sarsa.py"]
    conventional --> gridworld["gridworld.py"]
    
    dqn --> dqn_cartpole["DQN.py (CartPole)"]
    dqn --> dqn_cartpolev0["DQN_CartPole-v0.py"]
    dqn --> dqn_mountaincar["DQN_MountainCar-v0.py"]
    dqn --> naive_dqn["naiveDQN.py"]
    dqn --> mountaincarv1["DQN_mountain_car_v1.py"]
```

Sources: 
- [Char00 Conventional Algorithms/Q-learning.py]()
- [Char00 Conventional Algorithms/Sarsa.py]()
- [Char01 DQN/DQN.py]()
- [Char01 DQN/naiveDQN.py]()

## Algorithm Progression

The repository demonstrates the evolution of reinforcement learning techniques:

1. **Conventional Tabular Methods** - Algorithms that store value functions in tabular format
   - Q-learning - Off-policy temporal difference learning algorithm
   - SARSA (State-Action-Reward-State-Action) - On-policy temporal difference learning algorithm

2. **Deep Reinforcement Learning** - Methods that use neural networks to approximate value functions
   - Deep Q-Networks (DQN) - Deep learning extension of Q-learning with experience replay and target networks
   - DQN variants for different environments (CartPole, MountainCar)

```mermaid
flowchart LR
    subgraph "Algorithmic Progression"
        direction LR
        tabular["Tabular Methods"]
        deep["Deep Methods"]
        
        tabular --> deep
        
        subgraph "Tabular Implementations"
            q["Q-learning<br>Q-learning.py"]
            sarsa["SARSA<br>Sarsa.py"]
        end
        
        subgraph "Deep Implementations"
            naive["Basic DQN<br>naiveDQN.py"]
            cartpole["DQN CartPole<br>DQN.py"]
            mountain["DQN MountainCar<br>DQN_MountainCar-v0.py"]
        end
        
        q --> naive
        sarsa --> q
    end
```

Sources:
- [Char00 Conventional Algorithms/Q-learning.py]()
- [Char00 Conventional Algorithms/Sarsa.py]()
- [Char01 DQN/naiveDQN.py]()
- [Char01 DQN/DQN.py]()

## Core Components

Across all implementations, several core components and patterns are consistently used:

```mermaid
graph TD
    subgraph "Reinforcement Learning Architecture"
        agent["Agent"]
        env["Environment"]
        policy["Policy"]
        value["Value Function"]
        memory["Experience Memory"]
        
        agent -- "action" --> env
        env -- "state, reward" --> agent
        agent -- "uses" --> policy
        agent -- "updates" --> value
        agent -- "stores in" --> memory
        
        subgraph "Tabular Implementation"
            q_table["Q-table<br>q_table in Q-learning.py"]
            eps_greedy_tab["Epsilon-Greedy<br>choose_action() in Q-learning.py"]
        end
        
        subgraph "Deep Implementation"
            neural_net["Neural Network<br>Net class in DQN.py"]
            target_net["Target Network<br>target_net in DQN class"]
            replay["Replay Buffer<br>memory in DQN class"]
            eps_greedy_deep["Epsilon-Greedy<br>choose_action() in DQN class"]
        end
        
        value --- q_table
        value --- neural_net
        policy --- eps_greedy_tab
        policy --- eps_greedy_deep
        memory --- replay
        neural_net --- target_net
    end
```

Sources:
- [Char00 Conventional Algorithms/Q-learning.py:14-20]()
- [Char00 Conventional Algorithms/Q-learning.py:22-29]()
- [Char01 DQN/DQN.py:22-40]()
- [Char01 DQN/DQN.py:45-46]()
- [Char01 DQN/DQN.py:49-50]()
- [Char01 DQN/DQN.py:57-65]()

### Common Elements Across Implementations

| Component | Tabular Implementation | Deep Implementation |
|-----------|------------------------|---------------------|
| **Value Function** | Q-table (pandas DataFrame) | Neural network (PyTorch) |
| **Policy** | Epsilon-greedy with Q-table lookup | Epsilon-greedy with network forward pass |
| **Learning Process** | Direct update of Q-values | Gradient-based optimization of neural network |
| **Exploration** | Epsilon parameter (`EPSILION=0.9`) | Epsilon parameter (`EPISILO=0.9`) |
| **Memory** | None (online updates) | Experience replay buffer |

Sources:
- [Char00 Conventional Algorithms/Q-learning.py:6-12]()
- [Char01 DQN/DQN.py:10-15]()

## Environments

The implementations utilize different environments:

1. **Custom Grid Environment** for conventional algorithms
   - A 1D grid world used by both Q-learning and SARSA implementations
   - Terminal state at the end of the grid
   - Actions: move left or right

2. **OpenAI Gym Environments** for DQN implementations
   - CartPole-v0: Balance a pole on a moving cart
   - MountainCar-v0: Drive a car up a mountain

```mermaid
graph TD
    subgraph "Environments"
        grid["GridWorld<br>get_env_feedback() in Q-learning.py/Sarsa.py"]
        openai["OpenAI Gym Environments<br>gym.make() in DQN.py"]
        
        openai --> cartpole["CartPole-v0<br>env = gym.make('CartPole-v0')"]
        openai --> mountain["MountainCar-v0"]
        
        grid -- "Uses" --> custom_env["Custom Environment Logic<br>update_env()"]
        cartpole -- "Uses" --> gym_env["Standard Gym Interface<br>env.step(), env.reset()"]
        mountain -- "Uses" --> gym_env
    end
```

Sources:
- [Char00 Conventional Algorithms/Q-learning.py:31-46]()
- [Char00 Conventional Algorithms/Q-learning.py:48-59]()
- [Char01 DQN/DQN.py:17-18]()
- [Char01 DQN/DQN.py:119-120]()

## DQN Architecture

The DQN implementation features several key components that extend beyond conventional tabular methods:

```mermaid
flowchart TD
    subgraph "DQN Implementation"
        dqn_class["DQN Class"]
        eval_net["Evaluation Network<br>eval_net"]
        target_net["Target Network<br>target_net"]
        memory_buffer["Replay Buffer<br>memory"]
        
        dqn_class --> eval_net
        dqn_class --> target_net
        dqn_class --> memory_buffer
        
        dqn_class --> choose_action["choose_action()<br>Epsilon-greedy policy"]
        dqn_class --> store_transition["store_transition()<br>Memory management"]
        dqn_class --> learn["learn()<br>Network update"]
        
        choose_action -- "Uses" --> eval_net
        learn -- "Updates" --> eval_net
        learn -- "Periodically copies to" --> target_net
        store_transition -- "Adds to" --> memory_buffer
        learn -- "Samples from" --> memory_buffer
    end
```

Sources:
- [Char01 DQN/DQN.py:42-99]()
- [Char01 DQN/naiveDQN.py:41-98]()

## Implementation Notes

### Target Network Update Frequency
In the DQN implementation, the target network is updated periodically to stabilize learning:

```python
if self.learn_step_counter % Q_NETWORK_ITERATION == 0:
    self.target_net.load_state_dict(self.eval_net.state_dict())
```

This update occurs every `Q_NETWORK_ITERATION=100` steps, preventing the moving target problem common in DQN implementations.

Sources:
- [Char01 DQN/DQN.py:78-80]()

### Experience Replay
DQN implementations use experience replay to break correlations between consecutive samples:

```python
def store_transition(self, state, action, reward, next_state):
    transition = np.hstack((state, [action, reward], next_state))
    index = self.memory_counter % MEMORY_CAPACITY
    self.memory[index, :] = transition
    self.memory_counter += 1
```

This enables random sampling of past experiences during the learning phase, improving stability and efficiency.

Sources:
- [Char01 DQN/DQN.py:69-73]()

## Conclusion

This repository provides a comprehensive progression from basic tabular reinforcement learning methods to deep reinforcement learning implementations. By structuring the code into distinct chapters and maintaining consistent patterns across implementations, it offers an educational resource for understanding both the theoretical foundations and practical implementations of reinforcement learning algorithms.

For more detailed information about specific implementations, refer to the dedicated pages for [Conventional Algorithms](#2) and [Deep Q-Networks (DQN)](#3).

---

# Page: Conventional Algorithms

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

# Page: Q-Learning Implementation

# Q-Learning Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char00 Conventional Algorithms/Q-learning.py](Char00 Conventional Algorithms/Q-learning.py)

</details>



## Purpose and Scope

This page documents the Q-Learning algorithm implementation found in the repository. It covers the tabular Q-Learning algorithm, one of the fundamental reinforcement learning methods implemented in the conventional algorithms section of the codebase. This document specifically focuses on the implementation details, data structures, algorithm flow, and visualization techniques used in the Q-Learning implementation. For information about SARSA implementation, see [SARSA Implementation](#2.2), and for the GridWorld environment used by both algorithms, see [GridWorld Environment](#2.3).

## Algorithm Overview

Q-Learning is a model-free reinforcement learning algorithm that learns a policy telling an agent what action to take under specific circumstances. It learns the value of an action in a particular state, known as the Q-value.

```mermaid
flowchart TB
    subgraph "Q-Learning Algorithm"
        A["Initialize Q-table with zeros"]
        B["Choose state s"]
        C["Choose action a using<br>ε-greedy policy"]
        D["Execute action a<br>Observe reward r and new state s'"]
        E["Update Q-value using:<br>Q(s,a) ← Q(s,a) + α[r + γ·max(Q(s',a')) - Q(s,a)]"]
        F["Set s ← s'"]
        G["Is s terminal?"]
        H["End episode"]
        
        A --> B
        B --> C
        C --> D
        D --> E
        E --> F
        F --> G
        G -->|"No"| C
        G -->|"Yes"| H
        H -->|"New episode"| B
    end
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:62-86]()

## Implementation Components

The Q-Learning implementation consists of several key components that work together to implement the algorithm:

```mermaid
classDiagram
    class "Q-Learning Implementation" {
        +Constants
        +Q-Table
        +Action Selection
        +Environment Feedback
        +Environment Visualization
        +Learning Algorithm
        +Main Loop
    }
    
    class "Constants" {
        +ALPHA: Learning rate
        +GAMMA: Discount factor
        +EPSILION: Exploration rate
        +N_STATE: Number of states
        +ACTIONS: Available actions
        +MAX_EPISODES: Training episodes
        +FRESH_TIME: Visualization delay
    }
    
    class "Q-Table" {
        +build_q_table()
    }
    
    class "Action Selection" {
        +choose_action()
    }
    
    class "Environment Feedback" {
        +get_env_feedback()
    }
    
    class "Environment Visualization" {
        +update_env()
    }
    
    class "Learning Algorithm" {
        +q_learning()
    }
    
    class "Main Loop" {
        +main()
    }
    
    "Q-Learning Implementation" --> "Constants"
    "Q-Learning Implementation" --> "Q-Table"
    "Q-Learning Implementation" --> "Action Selection"
    "Q-Learning Implementation" --> "Environment Feedback"
    "Q-Learning Implementation" --> "Environment Visualization"
    "Q-Learning Implementation" --> "Learning Algorithm"
    "Q-Learning Implementation" --> "Main Loop"
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:1-98]()

### Configuration Parameters

The implementation uses several constant parameters that control the algorithm's behavior:

| Parameter | Value | Description |
|-----------|-------|-------------|
| `ALPHA` | 0.1 | Learning rate: controls how much new information overrides old information |
| `GAMMA` | 0.95 | Discount factor: determines the importance of future rewards |
| `EPSILION` | 0.9 | Exploration rate: probability of choosing the best action (exploitation) |
| `N_STATE` | 20 | Number of states in the environment |
| `ACTIONS` | ['left', 'right'] | Available actions the agent can take |
| `MAX_EPISODES` | 200 | Maximum number of training episodes |
| `FRESH_TIME` | 0.1 | Time delay for visualization updates (in seconds) |

Sources: [Char00 Conventional Algorithms/Q-learning.py:6-12]()

## Q-Table Initialization

The Q-table is a fundamental data structure in tabular Q-Learning. It stores the expected utility of taking a specific action in a specific state.

```mermaid
flowchart LR
    subgraph "build_q_table Function"
        A["Input: n_state, actions"]
        B["Create DataFrame with zeros<br>Rows: n_state<br>Columns: actions"]
        C["Return Q-table"]
        
        A --> B --> C
    end
```

The Q-table is implemented as a pandas DataFrame with:
- Rows representing states (0 to n_state-1)
- Columns representing actions ('left', 'right')
- All values initialized to zero

Sources: [Char00 Conventional Algorithms/Q-learning.py:14-20]()

## Action Selection Strategy

The implementation uses an epsilon-greedy policy for action selection, balancing exploration and exploitation:

```mermaid
flowchart TD
    A["choose_action(state, q_table)"]
    B{"Random value > EPSILION<br>OR all Q-values = 0?"}
    C["Select random action<br>(Exploration)"]
    D["Select action with highest Q-value<br>(Exploitation)"]
    E["Return selected action"]
    
    A --> B
    B -->|"Yes"| C
    B -->|"No"| D
    C --> E
    D --> E
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:22-29]()

## Environment Dynamics

The environment models a simple 1D grid world where the agent can move left or right. The function `get_env_feedback` determines the next state and reward based on the current state and action taken.

```mermaid
flowchart TD
    A["get_env_feedback(state, action)"]
    B{"action == 'right'?"}
    
    C{"state == N_STATE-2?"}
    D["next_state = 'terminal'<br>reward = 1"]
    E["next_state = state + 1<br>reward = -0.5"]
    
    F{"state == 0?"}
    G["next_state = 0<br>reward = -0.5"]
    H["next_state = state - 1<br>reward = -0.5"]
    
    I["Return next_state, reward"]
    
    A --> B
    
    B -->|"Yes"| C
    C -->|"Yes"| D
    C -->|"No"| E
    
    B -->|"No"| F
    F -->|"Yes"| G
    F -->|"No"| H
    
    D --> I
    E --> I
    G --> I
    H --> I
```

Environment properties:
- Terminal state is at position N_STATE-1 (represented by 'T')
- Reaching the terminal state gives a reward of 1
- All other moves have a reward of -0.5
- The agent cannot move left from state 0

Sources: [Char00 Conventional Algorithms/Q-learning.py:31-46]()

## Environment Visualization

The `update_env` function provides a visual representation of the environment state:

- The environment is displayed as a string of characters
- The current agent position is marked with '*'
- The terminal state is marked with 'T'
- All other positions are marked with '-'

The function also tracks if the terminal state has been reached and how many steps have been taken.

Sources: [Char00 Conventional Algorithms/Q-learning.py:48-59]()

## The Q-Learning Function

The `q_learning` function implements the core Q-Learning algorithm:

```mermaid
flowchart TD
    A["q_learning()"]
    B["Initialize Q-table"]
    C["For each episode"]
    D["Initialize state = 0"]
    E["Until terminal state"]
    F["Choose action using ε-greedy"]
    G["Get next_state, reward"]
    H{"next_state == 'terminal'?"}
    I["q_target = reward"]
    J["Calculate TD error<br>Update Q-value"]
    K["Update state = next_state"]
    L["Visualize environment"]
    M["Return Q-table and step counts"]
    
    A --> B --> C --> D --> E --> F --> G --> H
    H -->|"Yes"| I
    H -->|"No"| J
    I --> K
    J --> K
    K --> L
    L -->|"Not terminal"| F
    L -->|"Terminal"| C
    C -->|"All episodes completed"| M
```

Key features of the implementation:
1. The Q-table is initialized with zeros
2. Each episode starts at state 0
3. The agent follows an epsilon-greedy policy
4. Q-values are updated using the temporal difference (TD) learning rule
5. The environment is visualized at each step
6. The number of steps per episode is tracked

Sources: [Char00 Conventional Algorithms/Q-learning.py:62-86]()

## Q-Value Update Mechanism

The Q-value update is a critical part of the algorithm. The implementation uses the standard Q-Learning update rule:

```
Q(s,a) ← Q(s,a) + α * [r + γ * max(Q(s',a')) - Q(s,a)]
```

In the code, this is implemented as:
```python
delta = reward + GAMMA * q_table.iloc[next_state,:].max() - q_table.loc[state, action]
q_table.loc[state, action] += ALPHA * delta
```

Where:
- `delta` is the temporal difference error
- `GAMMA` is the discount factor
- `ALPHA` is the learning rate

Sources: [Char00 Conventional Algorithms/Q-learning.py:78-79]()

## Main Function and Visualization

The `main` function runs the Q-Learning algorithm and visualizes the results:

```mermaid
flowchart LR
    A["main()"]
    B["Run q_learning()"]
    C["Print Q-table"]
    D["Plot learning curve<br>(steps per episode)"]
    
    A --> B --> C --> D
```

The visualization includes:
- A plot showing the number of steps required to reach the terminal state in each episode
- This helps visualize the learning progress of the agent

As the agent learns, the number of steps to reach the terminal state should generally decrease, indicating improved performance.

Sources: [Char00 Conventional Algorithms/Q-learning.py:88-98]()

## Code Integration and Flow

The overall integration of the Q-Learning components is illustrated below:

```mermaid
sequenceDiagram
    participant main as "main()"
    participant q_learning as "q_learning()"
    participant build_q_table as "build_q_table()"
    participant choose_action as "choose_action()"
    participant get_env_feedback as "get_env_feedback()"
    participant update_env as "update_env()"
    
    main->>q_learning: Call
    q_learning->>build_q_table: Initialize Q-table
    build_q_table-->>q_learning: Return Q-table
    
    loop For each episode
        q_learning->>q_learning: Initialize state = 0
        q_learning->>update_env: Visualize initial state
        
        loop Until terminal state
            q_learning->>choose_action: Get action
            choose_action-->>q_learning: Return action
            q_learning->>get_env_feedback: Execute action
            get_env_feedback-->>q_learning: Return next_state, reward
            
            q_learning->>q_learning: Update Q-value
            q_learning->>update_env: Visualize new state
            update_env-->>q_learning: Return terminal flag
        end
        
        q_learning->>q_learning: Record steps for episode
    end
    
    q_learning-->>main: Return Q-table, step_counter_times
    main->>main: Print Q-table
    main->>main: Plot learning curve
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:62-98]()

## Performance and Learning Curve

The implementation tracks the number of steps taken in each episode to reach the terminal state. This data is used to visualize the learning progress:

- As the agent learns optimal actions, the number of steps typically decreases
- Plotting the steps per episode creates a learning curve
- The learning curve helps evaluate how quickly the agent is improving

The code uses matplotlib to generate this plot: 
```python
plt.plot(step_counter_times, 'g-')
plt.ylabel("steps")
plt.show()
```

Sources: [Char00 Conventional Algorithms/Q-learning.py:89-95]()

## Summary

This Q-Learning implementation demonstrates:

1. A tabular approach to reinforcement learning
2. Epsilon-greedy exploration strategy
3. TD learning for value function updates
4. Simple 1D grid world environment
5. Visual representation of the learning environment
6. Performance tracking through learning curves

This serves as the foundation for more complex reinforcement learning algorithms in the repository, including the Deep Q-Network implementations described in [Deep Q-Networks (DQN)](#3).

---

# Page: SARSA Implementation

# SARSA Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char00 Conventional Algorithms/Sarsa.py](Char00 Conventional Algorithms/Sarsa.py)

</details>



This document explains the SARSA (State-Action-Reward-State-Action) algorithm implementation in the repository. It covers the algorithm's structure, key components, and how it differs from other reinforcement learning approaches. This implementation demonstrates a tabular reinforcement learning method for solving simple environments.

For information about Q-Learning, another conventional reinforcement learning algorithm, see [Q-Learning Implementation](#2.1). For details about the environment used by both algorithms, see [GridWorld Environment](#2.3).

## Algorithm Overview

SARSA is an on-policy temporal difference (TD) control algorithm for learning a Markov decision process policy. The key characteristic of SARSA is that it updates Q-values based on actions actually taken, following the current policy.

**SARSA Update Rule**
```mermaid
flowchart LR
    state["state"] --> action["action"]
    action --> reward["reward"]
    reward --> next_state["next_state"]
    next_state --> next_action["next_action"]
    
    subgraph "SARSA Update Rule"
        q_update["delta = reward + GAMMA*q_table.loc[next_state,next_action]-q_table.loc[state, action]
        q_table.loc[state, action] += ALPHA*delta"]
    end
    
    state --> q_update
    action --> q_update
    reward --> q_update
    next_state --> q_update
    next_action --> q_update
```

Sources: [Char00 Conventional Algorithms/Sarsa.py:84-85]()

The name "SARSA" comes from the tuple (state, action, reward, next_state, next_action) used in the update rule.

## Implementation Architecture

The SARSA implementation follows this high-level architecture:

```mermaid
flowchart TD
    subgraph "sarsa_learning() Function"
        init["build_q_table(N_STATE, ACTIONS)"]
        loop_episodes["For episode in range(MAX_EPISODES)"]
        init_state["state = 0"]
        choose_act["action = choose_action(state, q_table)"]
        take_act["next_state, reward = get_env_feedback(state, action)"]
        choose_next_act["next_action = choose_action(next_state, q_table)"]
        update_q["Update q_table using SARSA formula"]
        update_state["state = next_state"]
        terminal["Check if is_terminal"]
        end_episode["Append steps to step_counter_times"]
    end
    
    init --> loop_episodes
    loop_episodes --> init_state
    init_state --> choose_act
    choose_act --> take_act
    take_act --> choose_next_act
    choose_next_act --> update_q
    update_q --> update_state
    update_state --> terminal
    terminal -->|"No"| choose_act
    terminal -->|"Yes"| end_episode
    end_episode --> loop_episodes
```

Sources: [Char00 Conventional Algorithms/Sarsa.py:63-92]()

## Code Components

The implementation consists of several key functions working together to implement the SARSA algorithm:

```mermaid
flowchart TD
    main["main()"] --> sarsa_learning["sarsa_learning()"]
    
    sarsa_learning --> build_q_table["build_q_table(N_STATE, ACTIONS)"]
    sarsa_learning --> choose_action["choose_action(state, q_table)"]
    sarsa_learning --> get_env_feedback["get_env_feedback(state, action)"]
    sarsa_learning --> update_env["update_env(state, episode, step_counter)"]
    
    choose_action --> epsilon_greedy["EPSILION-greedy policy"]
    
    subgraph "Data Structures"
        q_table["q_table (pandas DataFrame)"]
        step_counter_times["step_counter_times (list)"]
    end
    
    build_q_table --> q_table
    sarsa_learning --> step_counter_times
    choose_action --> q_table
```

Sources: [Char00 Conventional Algorithms/Sarsa.py:15-92]()

### Configuration Parameters

The implementation uses several configuration parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| ALPHA | 0.1 | Learning rate |
| GAMMA | 0.95 | Discount factor |
| EPSILION | 0.9 | Exploration rate (probability of choosing the greedy action) |
| N_STATE | 6 | Number of states in the environment |
| ACTIONS | ['left', 'right'] | Possible actions |
| MAX_EPISODES | 200 | Maximum number of training episodes |
| FRESH_TIME | 0.1 | Time delay for visualization updates |

Sources: [Char00 Conventional Algorithms/Sarsa.py:7-13]()

### Key Functions

#### Q-table Initialization

The `build_q_table` function creates a pandas DataFrame to store Q-values for each state-action pair. It initializes all Q-values to zero.

Sources: [Char00 Conventional Algorithms/Sarsa.py:15-21]()

#### Action Selection

The `choose_action` function implements the epsilon-greedy policy:

```mermaid
flowchart TD
    start["choose_action(state, q_table)"] --> random_check["np.random.uniform() > EPSILION?"]
    random_check -->|"Yes (Explore)"| random_action["action_name = np.random.choice(ACTIONS)"]
    random_check -->|"No (Exploit)"| zero_check["(state_action == 0).all()?"]
    zero_check -->|"Yes"| random_action
    zero_check -->|"No"| max_action["action_name = state_action.idxmax()"]
    random_action --> return["Return action_name"]
    max_action --> return
```

Sources: [Char00 Conventional Algorithms/Sarsa.py:23-30]()

#### Environment Feedback

The `get_env_feedback` function defines the transition dynamics and rewards of the environment:

| Action | Current State | Next State | Reward |
|--------|--------------|------------|--------|
| 'right' | N_STATE-2 | 'terminal' | 1 |
| 'right' | Other | state+1 | -0.5 |
| 'left' | 0 | 0 | -0.5 |
| 'left' | Other | state-1 | -0.5 |

Sources: [Char00 Conventional Algorithms/Sarsa.py:32-47]()

#### Environment Visualization

The `update_env` function visualizes the current state and checks if the episode has terminated. It displays the environment as a string of dashes with the agent position marked by an asterisk (*) and the terminal state marked by 'T'.

Sources: [Char00 Conventional Algorithms/Sarsa.py:49-60]()

#### SARSA Learning Algorithm

The `sarsa_learning` function implements the core SARSA algorithm:

```mermaid
sequenceDiagram
    participant sarsa_learning as "sarsa_learning()"
    participant choose_action as "choose_action()"
    participant get_env_feedback as "get_env_feedback()"
    participant update_env as "update_env()"
    
    sarsa_learning->>sarsa_learning: q_table = build_q_table(N_STATE, ACTIONS)
    sarsa_learning->>sarsa_learning: step_counter_times = []
    loop For episode in range(MAX_EPISODES)
        sarsa_learning->>sarsa_learning: state = 0
        sarsa_learning->>sarsa_learning: is_terminal = False
        sarsa_learning->>sarsa_learning: step_counter = 0
        sarsa_learning->>update_env: update_env(state, episode, step_counter)
        loop While not is_terminal
            sarsa_learning->>choose_action: action = choose_action(state, q_table)
            sarsa_learning->>get_env_feedback: next_state, reward = get_env_feedback(state, action)
            alt next_state != 'terminal'
                sarsa_learning->>choose_action: next_action = choose_action(next_state, q_table)
            else
                sarsa_learning->>sarsa_learning: next_action = action
            end
            alt next_state == 'terminal'
                sarsa_learning->>sarsa_learning: is_terminal = True
                sarsa_learning->>sarsa_learning: q_target = reward
            else
                sarsa_learning->>sarsa_learning: delta = reward + GAMMA*q_table.loc[next_state,next_action]-q_table.loc[state, action]
                sarsa_learning->>sarsa_learning: q_table.loc[state, action] += ALPHA*delta
            end
            sarsa_learning->>sarsa_learning: state = next_state
            sarsa_learning->>update_env: is_terminal, steps = update_env(state, episode, step_counter+1)
            sarsa_learning->>sarsa_learning: step_counter += 1
            alt is_terminal
                sarsa_learning->>sarsa_learning: step_counter_times.append(steps)
            end
        end
    end
    sarsa_learning->>sarsa_learning: Return q_table, step_counter_times
```

Sources: [Char00 Conventional Algorithms/Sarsa.py:63-92]()

## Key Differences from Q-Learning

The main difference between SARSA and Q-Learning lies in how they update Q-values:

| Algorithm | Update Rule | Policy Type |
|-----------|-------------|-------------|
| SARSA | Q[S,A] ← Q[S,A] + α[R + γQ[S',A'] - Q[S,A]] | On-policy (uses actual next action A') |
| Q-Learning | Q[S,A] ← Q[S,A] + α[R + γ max_a Q[S',a] - Q[S,A]] | Off-policy (uses best possible next action) |

In the SARSA implementation, the next action A' is chosen according to the current policy (lines 75-76), whereas in Q-Learning, the max Q-value for the next state would be used regardless of what action is actually taken.

Sources: [Char00 Conventional Algorithms/Sarsa.py:75-77](), [Char00 Conventional Algorithms/Sarsa.py:84]()

## Usage and Results

To run the SARSA implementation:

1. Execute the Sarsa.py file
2. The algorithm will train for 200 episodes (configurable via MAX_EPISODES)
3. During training, the console will display the agent's progression through the environment
4. After training, the final Q-table will be displayed
5. A plot showing the number of steps per episode will be generated

```mermaid
flowchart TD
    start["Start"] --> run["main()"]
    run --> train["q_table, step_counter_times = sarsa_learning()"]
    train --> display_q["Print final q_table"]
    display_q --> plot["plt.plot(step_counter_times)"]
    plot --> end["End"]
```

Sources: [Char00 Conventional Algorithms/Sarsa.py:94-104]()

The decreasing trend in the number of steps per episode indicates that the agent is learning an optimal policy over time. As training progresses, the agent becomes more efficient at reaching the terminal state.

---

# Page: GridWorld Environment

# GridWorld Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char00 Conventional Algorithms/gridworld.py](Char00 Conventional Algorithms/gridworld.py)

</details>



## Purpose and Overview

The GridWorld environment is a configurable 2D grid-based world designed for reinforcement learning experiments. It serves as a testbed for conventional RL algorithms like Q-learning and SARSA. The environment features walkable states, obstacles, terminal states, and rewards, with support for stochastic action outcomes. For information about how this environment is used with specific algorithms, see [Q-Learning Implementation](#2.1) and [SARSA Implementation](#2.2).

Sources: [Char00 Conventional Algorithms/gridworld.py:4-18]()

## Environment Structure

The GridWorld environment is implemented as the `GridWorld` class in [Char00 Conventional Algorithms/gridworld.py](). It consists of several key components that define the grid layout, rewards, and dynamics.

```mermaid
classDiagram
    class GridWorld {
        +int world_row
        +int world_col
        +int action_space_size
        +np.array transition_matrix
        +np.array reward_matrix
        +np.array state_matrix
        +list position
        +__init__(tot_row, tot_col)
        +setTransitionMatrix(transition_matrix)
        +setRewardMatrix(reward_matrix)
        +setStateMatrix(state_matrix)
        +setPosition(index_row, index_col)
        +render()
        +reset(exploring_starts)
        +step(action)
    }
```

The primary components are:

- **state_matrix**: Defines which cells are walkable, obstacles, or terminal states
- **reward_matrix**: Contains reward values for each cell in the grid
- **transition_matrix**: Controls stochastic action outcomes
- **position**: Current coordinates of the agent [row, col]

Sources: [Char00 Conventional Algorithms/gridworld.py:4-18](), [Char00 Conventional Algorithms/gridworld.py:25-71]()

### State Representation

The state matrix defines the grid layout using the following values:
- **0**: Regular walkable state
- **-1**: Obstacle (not walkable)
- **+1**: Terminal state

Example of a 3x4 state matrix (classic GridWorld setup):

```
[[0,  0,  0, +1]  # Row 0
 [0, -1,  0, +1]  # Row 1
 [0,  0,  0,  0]] # Row 2
```

This represents a grid with:
- Two terminal states at positions (0,3) and (1,3)
- One obstacle at position (1,1)
- Regular walkable states elsewhere

The state matrix is set using the `setStateMatrix()` method.

Sources: [Char00 Conventional Algorithms/gridworld.py:54-70]()

### Reward Matrix

The reward matrix has the same dimensions as the state matrix (rows × columns) and defines the reward value associated with each cell. This allows for flexible reward structures where different states can yield different rewards.

The reward matrix is set using the `setRewardMatrix()` method.

Sources: [Char00 Conventional Algorithms/gridworld.py:46-52]()

### Transition Matrix

The transition matrix introduces stochasticity to the environment by modeling uncertain action outcomes. It has dimensions of (4 × 4), representing the probabilities of executing each possible action when a specific action is commanded.

```mermaid
flowchart LR
    subgraph "Transition Matrix Example"
        command["Commanded Action"] --> actual["Actual Actions"]
        actual --> up["UP: 55%"]
        actual --> right["RIGHT: 25%"]
        actual --> down["DOWN: 10%"]
        actual --> left["LEFT: 10%"]
    end
```

A typical transition matrix might look like:

```
[[0.55, 0.25, 0.10, 0.10]  # When UP (0) is commanded
 [0.25, 0.25, 0.25, 0.25]  # When RIGHT (1) is commanded
 [0.30, 0.20, 0.40, 0.10]  # When DOWN (2) is commanded
 [0.10, 0.20, 0.10, 0.60]] # When LEFT (3) is commanded
```

This matrix is used in the `step()` method to determine the actual action executed after an action is commanded.

Sources: [Char00 Conventional Algorithms/gridworld.py:25-44](), [Char00 Conventional Algorithms/gridworld.py:131]()

## Agent-Environment Interaction

The agent interacts with the GridWorld environment through three primary methods:

1. **reset(exploring_starts)**: Initializes or resets the environment, placing the agent at the starting position
2. **step(action)**: Processes the agent's action and returns the new state, reward, and terminal status
3. **render()**: Visualizes the current state of the environment

```mermaid
sequenceDiagram
    participant Agent
    participant GridWorld
    
    Agent->>GridWorld: reset(exploring_starts)
    GridWorld->>Agent: initial state [row, col]
    
    loop until done is True
        Agent->>GridWorld: step(action)
        Note over GridWorld: Process action through transition matrix
        Note over GridWorld: Calculate new position
        Note over GridWorld: Validate position
        GridWorld->>Agent: [position, reward, done]
        Agent->>GridWorld: render()
        Note over GridWorld: Visualize current state
    end
```

Sources: [Char00 Conventional Algorithms/gridworld.py:100-151](), [Char00 Conventional Algorithms/gridworld.py:79-98]()

### Action Space

The environment supports four discrete actions:
- **0**: UP
- **1**: RIGHT
- **2**: DOWN
- **3**: LEFT

These actions are defined by the `action_space_size` property, which is set to 4 during initialization.

Sources: [Char00 Conventional Algorithms/gridworld.py:7](), [Char00 Conventional Algorithms/gridworld.py:135-138]()

### The Step Function

The `step(action)` method is the core of the environment's dynamics:

```mermaid
flowchart TD
    step["step(action)"] --> validate["Validate action"]
    validate --> transition["Apply transition matrix<br>to determine actual action"]
    transition --> calculate["Calculate new position based on action"]
    calculate --> valid{"Is position valid?<br>(within bounds & not obstacle)"}
    valid -->|"Yes"| update["Update agent position"]
    valid -->|"No"| keep["Keep current position"]
    update --> reward["Get reward for current position"]
    keep --> reward
    reward --> terminal["Check if state is terminal"]
    terminal --> return["Return [position, reward, done]"]
```

The step function performs the following operations:
1. Validates that the action is within the action space (0-3)
2. Applies the transition matrix to determine the actual action executed
3. Calculates the new position based on the actual action
4. Validates the new position (within bounds and not an obstacle)
5. Updates the agent's position if valid
6. Returns the current position, reward, and done status

Sources: [Char00 Conventional Algorithms/gridworld.py:116-151]()

### Environment Visualization

The environment can be visualized using the `render()` method, which displays the grid with:
- **O**: Agent's position (Unicode character ○)
- **-**: Regular walkable state
- **#**: Obstacle
- **\***: Terminal state

Example visualization of a 3x4 grid with the agent at position (2,0):
```
 -  -  -  * 
 -  #  -  * 
 O  -  -  - 
```

Sources: [Char00 Conventional Algorithms/gridworld.py:79-98]()

## Integration with Reinforcement Learning Algorithms

The GridWorld environment is designed to work with conventional reinforcement learning algorithms like Q-learning and SARSA:

```mermaid
graph TD
    subgraph "Reinforcement Learning Pipeline"
        create["Create GridWorld instance"]
        setstate["Set state matrix (obstacles/terminals)"]
        setreward["Set reward matrix"]
        settransition["Set transition matrix (optional)"]
        initagent["Initialize agent (Q-learning/SARSA)"]
        run["Run learning episodes"]
    end
    
    create --> setstate
    setstate --> setreward
    setreward --> settransition
    settransition --> initagent
    initagent --> run
    
    subgraph "Learning Episode"
        reset["Reset environment"]
        choose["Agent chooses action"]
        process["Environment processes step"]
        update["Agent updates policy/value function"]
        repeat["Repeat until terminal state"]
    end
    
    run --> reset
    reset --> choose
    choose --> process
    process --> update
    update --> repeat
    repeat -.-> choose
```

This environment provides a configurable testbed for RL algorithms, offering:
- Customizable grid layouts through the state matrix
- Flexible reward structures through the reward matrix
- Stochastic transitions through the transition matrix
- Terminal states for episodic learning scenarios

Sources: [Char00 Conventional Algorithms/gridworld.py:4-151]()

## Example Usage

A typical usage pattern for the GridWorld environment might look like:

```python
# Create the environment
env = GridWorld(tot_row=3, tot_col=4)

# Set up the grid (obstacles, terminal states)
state_matrix = np.zeros((3, 4))
state_matrix[1, 1] = -1  # Obstacle
state_matrix[0, 3] = 1   # Terminal state
state_matrix[1, 3] = 1   # Terminal state
env.setStateMatrix(state_matrix)

# Set rewards
reward_matrix = np.zeros((3, 4))
reward_matrix[0, 3] = 1  # Positive terminal
reward_matrix[1, 3] = -1 # Negative terminal
env.setRewardMatrix(reward_matrix)

# Optionally set a transition matrix for stochasticity

# Start an episode
state = env.reset()  # reset(exploring_starts=True) for random start

# Interact with the environment
action = 0  # UP
next_state, reward, done = env.step(action)
env.render()  # Visualize the environment
```

This pattern is typically integrated into a learning loop where an agent repeatedly interacts with the environment to learn an optimal policy.

Sources: [Char00 Conventional Algorithms/gridworld.py:6-151]()

---

# Page: Deep Q-Networks (DQN)

# Deep Q-Networks (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char01 DQN/DQN.py](Char01 DQN/DQN.py)
- [Char01 DQN/DQN_CartPole-v0.py](Char01 DQN/DQN_CartPole-v0.py)
- [Char01 DQN/DQN_MountainCar-v0.py](Char01 DQN/DQN_MountainCar-v0.py)
- [Char01 DQN/naiveDQN.py](Char01 DQN/naiveDQN.py)

</details>



## Purpose and Scope

This document explains the Deep Q-Network (DQN) implementations in the repository. DQN represents a significant advancement over conventional reinforcement learning algorithms by using neural networks to approximate Q-values, enabling agents to learn in environments with continuous state spaces. This page covers the common architecture, implementation details, and variations of DQN implemented in this repository. For information about specific environment implementations, see [DQN for CartPole](#3.1) and [DQN for MountainCar](#3.2).

## DQN Architecture Overview

DQN extends traditional Q-learning by replacing the discrete Q-table with a neural network. The repository implements several key innovations that made DQN successful:

1. **Neural network function approximation**: Use of deep networks to estimate Q-values
2. **Experience replay**: Storage and sampling of past experiences to break correlations
3. **Target network**: Separate network for generating target values to stabilize training
4. **Epsilon-greedy exploration**: Balance between exploration and exploitation

### Core Components Diagram

```mermaid
flowchart TD
    subgraph "DQN_Agent["DQN Agent (DQN class)"]
        eval["eval_net (Q-Network)"]
        target["target_net (Target Network)"]
        memory["memory (Experience Replay)"]
        choose_action["choose_action() method"]
        store_transition["store_transition() method"]
        learn["learn() method"]
    end
    
    env["Environment (gym)"]
    
    env -->|"state"| choose_action
    choose_action -->|"action"| env
    env -->|"reward, next_state"| store_transition
    store_transition -->|"store (s,a,r,s')"| memory
    memory -->|"sample batch"| learn
    learn -->|"update"| eval
    eval -.->|"copy weights every\nQ_NETWORK_ITERATION"| target
```

Sources: [Char01 DQN/DQN.py:42-99](), [Char01 DQN/DQN_CartPole-v0.py:42-98](), [Char01 DQN/naiveDQN.py:41-98]()

## Neural Network Architecture

All DQN implementations in this repository use a similar neural network architecture for function approximation, with minor variations:

```mermaid
flowchart LR
    input["Input Layer\n(NUM_STATES)"] --> fc1["fc1\n(Linear 50)"]
    fc1 --> relu1["ReLU"]
    relu1 --> fc2["fc2\n(Linear 30)"]
    fc2 --> relu2["ReLU"]
    relu2 --> out["out\n(Linear NUM_ACTIONS)"]
```

Sources: [Char01 DQN/DQN.py:23-40](), [Char01 DQN/naiveDQN.py:22-39](), [Char01 DQN/DQN_CartPole-v0.py:31-40]()

## Key Mechanisms

### Experience Replay

Experience replay stores transitions as tuples of `(state, action, reward, next_state)` in a fixed-size memory buffer. When the agent learns, it samples random batches from this buffer, breaking the correlation between consecutive experiences and improving training stability.

```mermaid
flowchart LR
    subgraph "Memory Buffer (np.zeros array)"
        t1["Transition 1"]
        t2["Transition 2"]
        t3["..."]
        tn["Transition N"]
    end
    
    agent["DQN Agent"] --> |"store_transition()"| t2
    t1 -.->|"random sampling"| batch["Batch for Training"]
    t2 -.->|"random sampling"| batch
    tn -.->|"random sampling"| batch
    batch -->|"learn()"| agent
```

Sources: [Char01 DQN/DQN.py:69-73](), [Char01 DQN/naiveDQN.py:68-72]()

### Target Network

The target network is a copy of the evaluation network that gets updated less frequently. This separation stabilizes training by providing a consistent target for the Bellman equation updates.

```python
# Update target network periodically
if self.learn_step_counter % Q_NETWORK_ITERATION == 0:
    self.target_net.load_state_dict(self.eval_net.state_dict())
```

Sources: [Char01 DQN/DQN.py:79-80](), [Char01 DQN/naiveDQN.py:78-79]()

### Action Selection

All implementations use an epsilon-greedy policy for action selection:

```mermaid
flowchart TD
    start["Choose Action"] --> random{"Random <= EPSILON?"}
    random -->|"Yes (Exploitation)"| eval["Use eval_net\nto get best action"]
    random -->|"No (Exploration)"| randact["Choose random action"]
    eval --> finish["Return action"]
    randact --> finish
```

Sources: [Char01 DQN/DQN.py:57-66](), [Char01 DQN/naiveDQN.py:56-65](), [Char01 DQN/DQN_CartPole-v0.py:60-67]()

## Implementation Details

### DQN Class

The `DQN` class is the core implementation that manages:
- Neural network models (evaluation and target)
- Experience replay buffer
- Action selection policy
- Learning algorithm

This table compares the key attributes across implementations:

| Component | DQN.py | DQN_CartPole-v0.py | naiveDQN.py |
|-----------|--------|-------------------|-------------|
| Buffer size | 2000 | 8000 | 20000 |
| Batch size | 128 | 256 | 128 |
| Learning rate | 0.01 | 1e-3 | 0.01 |
| Gamma (discount) | 0.9 | 0.995 | 0.9 |
| Target update | Every 100 steps | Every 100 steps | Every 100 steps |
| Exploration rate | 0.9 | 0.9 (varies) | 0.9 |

Sources: [Char01 DQN/DQN.py:10-15](), [Char01 DQN/naiveDQN.py:10-15](), [Char01 DQN/DQN_CartPole-v0.py:44-49]()

### Learning Algorithm

The `learn()` method implements the DQN update algorithm:

```mermaid
sequenceDiagram
    participant DQN
    participant Memory
    participant EvalNet as eval_net
    participant TargetNet as target_net
    
    Note over DQN: learn() called
    
    alt every Q_NETWORK_ITERATION steps
        DQN->>TargetNet: Copy weights from eval_net
    end
    
    DQN->>Memory: Sample batch of transitions
    DQN->>EvalNet: Forward current states
    EvalNet->>DQN: Current Q-values
    DQN->>TargetNet: Forward next states
    TargetNet->>DQN: Next Q-values
    
    Note over DQN: Compute target Q-values using Bellman equation
    Note over DQN: q_target = batch_reward + GAMMA * q_next.max(1)[0]
    
    DQN->>DQN: Compute loss between q_eval and q_target
    DQN->>EvalNet: Update weights with backpropagation
```

Sources: [Char01 DQN/DQN.py:76-99](), [Char01 DQN/naiveDQN.py:75-98]()

## Implementation Variants

The repository contains several DQN variants tailored to different environments:

### Common Implementation (naiveDQN.py)

The `naiveDQN.py` file contains a basic DQN implementation that serves as a foundation. As noted in the file's first comment, this implementation has limitations because "the reward is always 1", which doesn't provide informative learning signals.

Sources: [Char01 DQN/naiveDQN.py:1-2]()

### CartPole Implementation (DQN.py)

`DQN.py` extends the naive implementation by adding a custom reward function for the CartPole environment:

```python
def reward_func(env, x, x_dot, theta, theta_dot):
    r1 = (env.x_threshold - abs(x))/env.x_threshold - 0.5
    r2 = (env.theta_threshold_radians - abs(theta)) / env.theta_threshold_radians - 0.5
    reward = r1 + r2
    return reward
```

This provides a more informative reward signal that encourages the agent to keep the pole balanced.

Sources: [Char01 DQN/DQN.py:101-105]()

### Enhanced CartPole Implementation (DQN_CartPole-v0.py)

`DQN_CartPole-v0.py` further extends the implementation with:
1. TensorBoard visualization for monitoring training progress
2. More sophisticated batch sampling using PyTorch's `BatchSampler` and `SubsetRandomSampler`
3. Reward normalization for improved training stability

```python
# Reward normalization
reward = (reward - reward.mean()) / (reward.std() + 1e-7)
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:82]()

### MountainCar Implementation (DQN_MountainCar-v0.py)

The MountainCar implementation follows the same core structure as the CartPole implementations but is adapted for the different dynamics of the MountainCar environment. The main differences are in the environment initialization and hyperparameters.

Sources: [Char01 DQN/DQN_MountainCar-v0.py:23-27]()

## Training Process

The training loop is similar across all implementations:

```mermaid
sequenceDiagram
    participant Environment
    participant Agent
    participant Memory
    participant Networks
    
    loop for each episode
        Environment->>Environment: Reset environment
        Environment->>Agent: Initial state
        
        loop until episode ends or max steps
            Agent->>Agent: choose_action() (epsilon-greedy)
            Agent->>Environment: Take action
            Environment->>Agent: next_state, reward, done
            Agent->>Memory: store_transition()
            
            alt Memory has enough samples
                Agent->>Networks: learn()
            end
            
            Agent->>Agent: state = next_state
            alt episode is done
                Note over Agent, Environment: Break inner loop
            end
        end
        
        alt Visualization enabled
            Agent->>Agent: Update plots/logs
        end
    end
```

Sources: [Char01 DQN/DQN.py:107-143](), [Char01 DQN/DQN_CartPole-v0.py:99-118](), [Char01 DQN/DQN_MountainCar-v0.py:99-118]()

## Usage Example

To train a DQN agent on the CartPole environment, you can run:

```bash
python Char01\ DQN/DQN.py
```

The training process will display the environment and plot the accumulated rewards. For the enhanced CartPole implementation with TensorBoard visualization, run:

```bash
python Char01\ DQN/DQN_CartPole-v0.py
```

Then view the training metrics using TensorBoard:

```bash
tensorboard --logdir=./DQN/logs
```

Sources: [Char01 DQN/DQN.py:142-143](), [Char01 DQN/DQN_CartPole-v0.py:119-120]()

## Summary

The DQN implementations in this repository demonstrate how to apply deep reinforcement learning to classical control problems. They showcase the key innovations that made DQN successful:
- Neural network function approximation
- Experience replay
- Target networks
- Epsilon-greedy exploration

These implementations provide a foundation for understanding and extending DQN to more complex environments and problems.

---

# Page: DQN for CartPole

# DQN for CartPole

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char01 DQN/DQN.py](Char01 DQN/DQN.py)
- [Char01 DQN/DQN_CartPole-v0.py](Char01 DQN/DQN_CartPole-v0.py)
- [Char01 DQN/naiveDQN.py](Char01 DQN/naiveDQN.py)

</details>



## Purpose

This document details the implementation of Deep Q-Networks (DQN) for solving the CartPole environment within the Deep Reinforcement Learning with PyTorch repository. It covers the neural network architecture, components of the DQN algorithm, and the specific implementation details across multiple variants. For information about DQN implementations for other environments, see [DQN for MountainCar](#3.2).

## CartPole Environment Overview

The CartPole environment is a classic control problem from OpenAI Gym where the agent must balance a pole on a moving cart. The environment is initialized in the code as follows:

```python
env = gym.make("CartPole-v0")
env = env.unwrapped
```

### State and Action Spaces

The CartPole environment has:
- **State space**: 4-dimensional vector containing cart position, cart velocity, pole angle, and pole angular velocity
- **Action space**: 2 possible actions (move left or right)

The code defines these values as constants:

```python
NUM_ACTIONS = env.action_space.n  # 2 actions
NUM_STATES = env.observation_space.shape[0]  # 4 state variables
```

Sources: [Char01 DQN/DQN.py:17-21](), [Char01 DQN/DQN_CartPole-v0.py:23-24](), [Char01 DQN/naiveDQN.py:17-21]()

## DQN Architecture

### Neural Network Structure

The repository implements the Q-network as a simple feed-forward neural network. While there are variations between implementations, the general structure is consistent.

**Neural Network Architecture Diagram**
```mermaid
graph TD
    subgraph "Net Class Implementation"
        input["Input Layer<br>(NUM_STATES=4)"]
        hidden1["Hidden Layer 1<br>(fc1)"]
        hidden2["Hidden Layer 2<br>(fc2)"]
        output["Output Layer<br>(out, NUM_ACTIONS=2)"]
        
        input --> |"Linear + ReLU"| hidden1
        hidden1 --> |"Linear + ReLU"| hidden2
        hidden2 --> |"Linear"| output
    end
```

Sources: [Char01 DQN/DQN.py:23-40](), [Char01 DQN/DQN_CartPole-v0.py:31-40](), [Char01 DQN/naiveDQN.py:22-39]()

### Network Implementation Variations

The repository contains three implementations with slightly different network architectures:

| Implementation | Layer Structure | Features |
|----------------|----------------|----------|
| DQN.py | 4 → 50 → 30 → 2 | Custom reward function |
| DQN_CartPole-v0.py | 4 → 100 → 2 | TensorBoard logging |
| naiveDQN.py | 4 → 50 → 30 → 2 | Basic implementation |

Sources: [Char01 DQN/DQN.py:23-40](), [Char01 DQN/DQN_CartPole-v0.py:31-40](), [Char01 DQN/naiveDQN.py:22-39]()

## DQN Agent Components

The DQN agent is implemented as a class with several key components:

**DQN Agent Component Diagram**
```mermaid
graph TD
    subgraph "DQN Class"
        eval_net["eval_net<br>(Evaluation Network)"]
        target_net["target_net<br>(Target Network)"]
        memory["memory<br>(Experience Buffer)"]
        optimizer["optimizer<br>(Adam)"]
        loss_func["loss_func<br>(MSE Loss)"]
        
        subgraph "Methods"
            choose_action["choose_action()"]
            store_transition["store_transition()"]
            learn["learn()"]
        end
        
        eval_net <--> choose_action
        memory <--> store_transition
        target_net <--> learn
        eval_net <--> learn
        memory <--> learn
        optimizer <--> learn
        loss_func <--> learn
    end
```

Sources: [Char01 DQN/DQN.py:42-99](), [Char01 DQN/DQN_CartPole-v0.py:42-98](), [Char01 DQN/naiveDQN.py:41-98]()

### Key Agent Components

1. **Dual Network Structure**: 
   - `eval_net`: For action selection and updates
   - `target_net`: For stable Q-value targets

2. **Experience Replay**:
   - Fixed-size memory buffer (typically 2000-20000 transitions)
   - Stores state, action, reward, next_state tuples

3. **Action Selection**:
   - Epsilon-greedy policy (typically ε = 0.9)
   - Balances exploration vs. exploitation

4. **Learning Process**:
   - Batch sampling from memory
   - Q-learning updates with fixed target network
   - Periodic synchronization of target network

Sources: [Char01 DQN/DQN.py:42-99](), [Char01 DQN/DQN_CartPole-v0.py:42-98](), [Char01 DQN/naiveDQN.py:41-98]()

## Key Hyperparameters

The implementations share several important hyperparameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| BATCH_SIZE | 128-256 | Number of samples per update |
| LR | 0.01-0.001 | Learning rate for optimizer |
| GAMMA | 0.90-0.995 | Discount factor |
| EPISILO | 0.9 | Exploration rate (epsilon) |
| MEMORY_CAPACITY | 2000-20000 | Size of replay buffer |
| Q_NETWORK_ITERATION | 100 | Target network update frequency |

Sources: [Char01 DQN/DQN.py:9-15](), [Char01 DQN/DQN_CartPole-v0.py:44-49](), [Char01 DQN/naiveDQN.py:9-15]()

## Training Process

The training process follows a standard episodic reinforcement learning approach:

**DQN Training Process Diagram**
```mermaid
sequenceDiagram
    participant Environment as "CartPole Environment"
    participant Agent as "DQN Agent"
    participant Memory as "Replay Buffer"
    participant Networks as "Neural Networks"
    
    loop For episodes
        Environment->>Environment: Reset environment
        Environment->>Agent: Initial state
        
        loop Until episode ends
            Agent->>Networks: Forward state through eval_net
            Networks->>Agent: Return Q-values
            Agent->>Agent: Select action (epsilon-greedy)
            Agent->>Environment: Execute action
            Environment->>Agent: Next state, reward, done flag
            
            alt Custom reward in DQN.py
                Agent->>Agent: Calculate reward_func(env, x, x_dot, theta, theta_dot)
            end
            
            Agent->>Memory: Store transition (state, action, reward, next_state)
            
            alt Memory buffer full
                Memory->>Agent: Sample batch of transitions
                Agent->>Networks: Update eval_net
                
                alt Every Q_NETWORK_ITERATION steps
                    Networks->>Networks: Copy eval_net to target_net
                end
            end
            
            alt Episode continues
                Agent->>Agent: state = next_state
            else Episode ends
                Agent->>Agent: Log/display results
                break
            end
        end
    end
```

Sources: [Char01 DQN/DQN.py:107-142](), [Char01 DQN/DQN_CartPole-v0.py:99-119](), [Char01 DQN/naiveDQN.py:100-124]()

## Implementation Variants

### 1. Standard DQN (DQN.py)

The primary implementation in `DQN.py` features:
- Custom reward function to better guide learning
- Real-time plotting of rewards
- 3-layer neural network

The custom reward function is particularly noteworthy:

```python
def reward_func(env, x, x_dot, theta, theta_dot):
    r1 = (env.x_threshold - abs(x))/env.x_threshold - 0.5
    r2 = (env.theta_threshold_radians - abs(theta)) / env.theta_threshold_radians - 0.5
    reward = r1 + r2
    return reward
```

Instead of using the default reward from the environment, this function creates a shaped reward based on how far the cart is from the edge and how far the pole is from falling.

Sources: [Char01 DQN/DQN.py:101-105](), [Char01 DQN/DQN.py:107-142]()

### 2. DQN with TensorBoard (DQN_CartPole-v0.py)

This implementation includes:
- TensorBoard integration for monitoring training
- Batch sampling using PyTorch's `BatchSampler` and `SubsetRandomSampler`
- Reward normalization for more stable training
- Namedtuple structure for transitions

Sources: [Char01 DQN/DQN_CartPole-v0.py:17](), [Char01 DQN/DQN_CartPole-v0.py:29](), [Char01 DQN/DQN_CartPole-v0.py:82-89]()

### 3. Naive DQN (naiveDQN.py)

A simpler implementation noted as suboptimal:
- Comment indicates "This network won't work because the reward is always 1"
- Uses the default CartPole reward without shaping
- Doesn't include visualization or additional monitoring

Sources: [Char01 DQN/naiveDQN.py:1-2](), [Char01 DQN/naiveDQN.py:100-124]()

## DQN Algorithm Workflow

This diagram shows the interaction between the various components of the DQN algorithm:

**DQN Algorithm Component Interaction**
```mermaid
graph TD
    subgraph "DQN System Architecture"
        env["CartPole-v0 Environment"]
        dqn["DQN Class"]
        
        subgraph "DQN Internal Components"
            eval_net["eval_net (Net class)"]
            target_net["target_net (Net class)"]
            memory["Replay Memory Buffer"]
            optimizer["Adam Optimizer"]
            loss["MSE Loss Function"]
        end
        
        subgraph "Training Loop"
            main["main() Function"]
            episodes["Episode Loop"]
            steps["Step Loop"]
        end
        
        main --> episodes
        episodes --> steps
        
        steps --> |"choose_action()"| dqn
        dqn --> |"action"| env
        env --> |"next_state, reward, done"| steps
        steps --> |"store_transition()"| dqn
        
        dqn --> |"forward()"| eval_net
        dqn --> |"update"| target_net
        dqn <--> memory
        
        eval_net <--> |"update weights"| optimizer
        eval_net <--> |"calculate"| loss
        target_net --> |"q_target calculation"| loss
    end
```

Sources: [Char01 DQN/DQN.py:42-142](), [Char01 DQN/DQN_CartPole-v0.py:42-119](), [Char01 DQN/naiveDQN.py:41-124]()

## Performance Monitoring

The implementation in `DQN_CartPole-v0.py` includes monitoring capabilities using TensorBoard:
- Loss tracking via `writer.add_scalar('loss/value_loss', loss, self.update_count)`
- Episode performance tracking via `writer.add_scalar('live/finish_step', t+1, global_step=i_ep)`

Similarly, `DQN.py` includes real-time plotting of rewards:
```python
ax.plot(reward_list, 'g-', label='total_loss')
plt.pause(0.001)
```

Sources: [Char01 DQN/DQN.py:111-139](), [Char01 DQN/DQN_CartPole-v0.py:57](), [Char01 DQN/DQN_CartPole-v0.py:93-113]()

---

# Page: DQN for MountainCar

# DQN for MountainCar

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char01 DQN/DQN_MountainCar-v0.py](Char01 DQN/DQN_MountainCar-v0.py)
- [Char01 DQN/DQN_mountain_car_v1.py](Char01 DQN/DQN_mountain_car_v1.py)

</details>



## Purpose and Scope

This page documents the implementation of Deep Q-Networks (DQN) for solving the MountainCar environment in OpenAI Gym. The repository contains two different implementations of DQN for MountainCar, each with slightly different approaches and hyperparameters. This document explains the MountainCar problem, the DQN implementation details, and the training process.

For general information about Deep Q-Networks, see [Deep Q-Networks (DQN)](#3).
For information about DQN implementations for CartPole, see [DQN for CartPole](#3.1).
For visualization methods used in these implementations, see [Visualization and Monitoring](#3.3).

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py]()
- [Char01 DQN/DQN_mountain_car_v1.py]()

## MountainCar Environment

The MountainCar environment presents a classic control problem where a car is positioned in a valley between two mountains. The goal is to drive the car up the mountain on the right, but the car's engine is not strong enough to climb the mountain in a single pass. The agent must learn to drive back and forth to build up momentum to reach the goal.

MountainCar Environment Diagram
```mermaid
graph LR
    subgraph "MountainCar-v0"
        startPos["Starting Position<br>(-0.5, 0)"] --> valley["Valley"]
        valley -->|"Build Momentum"| mountain["Mountain Peak<br>(0.5)"]
        mountain -->|"Goal Reached"| flag["Success!"]
    end
```

### State and Action Spaces

| Component | Description |
|-----------|-------------|
| **State Space** | 2-dimensional continuous space: Position [-1.2, 0.6] and Velocity [-0.07, 0.07] |
| **Action Space** | 3 discrete actions: 0 (Push left), 1 (No push), 2 (Push right) |
| **Reward Structure** | Default: -1 for each time step<br>In `DQN_mountain_car_v1.py`: positive rewards × 100, negative rewards × 5 |
| **Success Criteria** | Episode ends when position ≥ 0.5 or after 200 time steps |

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:22-25]()
- [Char01 DQN/DQN_mountain_car_v1.py:18-22]()
- [Char01 DQN/DQN_mountain_car_v1.py:118]()

## DQN Implementations Overview

Both implementations follow the standard DQN architecture with experience replay and target networks.

DQN for MountainCar Architecture
```mermaid
flowchart TD
    subgraph "DQN_Architecture"
        env["MountainCar-v0<br>Environment"] 
        agent["DQN Agent"]
        
        subgraph "NeuralNetworks"
            evalNet["eval_net/act_net"]
            targetNet["target_net"]
        end
        
        memory["Experience Replay<br>Memory"]
        
        env -->|"state"| agent
        agent -->|"action"| env
        env -->|"reward<br>next_state"| agent
        
        agent -->|"select_action()<br>choose_action()"| evalNet
        agent -->|"store_transition()<br>store_trans()"| memory
        memory -->|"Sample Batch"| agent
        agent -->|"update()<br>learn()"| evalNet
        evalNet -->|"Copy Weights<br>Periodically"| targetNet
    end
```

The implementations share the following components:
1. An evaluation network (for action selection)
2. A target network (for stable learning)
3. Experience replay memory
4. Epsilon-greedy policy for exploration
5. Periodic target network updates

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:42-57]()
- [Char01 DQN/DQN_mountain_car_v1.py:42-53]()

## Implementation Details

### Network Architecture

Both implementations use a simple feed-forward neural network with one hidden layer but differ in the number of hidden units.

Neural Network Structure
```mermaid
classDiagram
    class Net {
        +fc1: Linear layer
        +fc2: Linear layer
        +forward(x): function
    }
    
    class DQN_MountainCar_v0_Net {
        +fc1: Linear(2, 100)
        +fc2: Linear(100, 3)
        +forward(x): action_prob
    }
    
    class DQN_mountain_car_v1_Net {
        +fc1: Linear(2, 30)
        +fc2: Linear(30, 3)
        +forward(x): action_values
    }
    
    Net <|-- DQN_MountainCar_v0_Net
    Net <|-- DQN_mountain_car_v1_Net
```

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:31-40]()
- [Char01 DQN/DQN_mountain_car_v1.py:25-40]()

### Memory Management

The two implementations use different approaches for storing experiences:

Memory Implementation Comparison
```mermaid
flowchart LR
    subgraph "MemoryManagement"
        direction TB
        
        subgraph "DQN_MountainCar-v0"
            transition["Transition namedtuple<br>(state, action, reward, next_state)"] -->|"store_transition()"| listMem["List Memory<br>[None]*capacity"]
        end
        
        subgraph "DQN_mountain_car_v1"
            experience["Experience<br>(state, action, reward, next_state)"] -->|"store_trans()"| arrayMem["NumPy Array<br>(MEMORY_CAPACITY, NUM_STATES*2+2)"]
        end
    end
```

| Feature | DQN_MountainCar-v0.py | DQN_mountain_car_v1.py |
|---------|------------------------|------------------------|
| Structure | `namedtuple` in a list | NumPy array |
| Storage Method | `store_transition()` | `store_trans()` |
| Memory Capacity | 8000 | 2000 |
| Implementation | `self.memory = [None]*self.capacity` | `self.memory = np.zeros((MEMORY_CAPACITY, NUM_STATES*2+2))` |

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:29]()
- [Char01 DQN/DQN_MountainCar-v0.py:44-45]()
- [Char01 DQN/DQN_MountainCar-v0.py:69-73]()
- [Char01 DQN/DQN_mountain_car_v1.py:45-46]()
- [Char01 DQN/DQN_mountain_car_v1.py:54-60]()

### Action Selection

Both implementations use an epsilon-greedy strategy for action selection, balancing exploration and exploitation:

Action Selection Process
```mermaid
flowchart TD
    start["select_action()/choose_action()"] --> rand["Generate Random Number"]
    rand -->|"≤ Epsilon"| exploit["Exploit: Choose Action with<br>Highest Q-Value from eval_net"]
    rand -->|"> Epsilon"| explore["Explore: Choose<br>Random Action"]
    exploit --> returnAction["Return Selected Action"]
    explore --> returnAction
```

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:60-67]()
- [Char01 DQN/DQN_mountain_car_v1.py:62-72]()

### Learning Mechanism

The learning process follows these steps:
1. Sample a batch of experiences from memory
2. Calculate target Q-values using the target network
3. Calculate current Q-values using the evaluation network
4. Compute the loss between current and target Q-values
5. Update the evaluation network weights
6. Periodically update the target network

DQN Learning Process
```mermaid
sequenceDiagram
    participant Agent as "DQN Agent"
    participant Memory
    participant EvalNet as "eval_net/act_net"
    participant TargetNet as "target_net"
    
    Agent->>Memory: Sample batch of experiences
    Memory->>Agent: Return batch
    Agent->>TargetNet: Calculate target Q-values
    TargetNet->>Agent: Return target Q-values
    Agent->>EvalNet: Calculate current Q-values
    EvalNet->>Agent: Return current Q-values
    Agent->>Agent: Compute loss (MSE)
    Agent->>EvalNet: Update weights via optimizer
    
    loop Every Q_NETWORK_ITERATION
        Agent->>TargetNet: Copy weights from eval_net
    end
```

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:75-98]()
- [Char01 DQN/DQN_mountain_car_v1.py:81-102]()

### Hyperparameters

The two implementations use different hyperparameters:

| Parameter | DQN_MountainCar-v0.py | DQN_mountain_car_v1.py |
|-----------|------------------------|------------------------|
| Memory Capacity | 8000 | 2000 |
| Learning Rate | 0.001 | 0.01 |
| Batch Size | 256 | 32 |
| Gamma (Discount Factor) | 0.995 | 0.9 |
| Epsilon | 0.9 (fixed) | 0.9 (fixed) |
| Target Network Update | Every 100 updates | Every 100 iterations |
| Hidden Layer Size | 100 | 30 |
| Reward Modification | None | Positive rewards × 100, Negative rewards × 5 |
| Loss Function | MSE | MSE |
| Optimizer | Adam | Adam |

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:44-49]()
- [Char01 DQN/DQN_MountainCar-v0.py:55-56]()
- [Char01 DQN/DQN_mountain_car_v1.py:11-16]()
- [Char01 DQN/DQN_mountain_car_v1.py:49-50]()
- [Char01 DQN/DQN_mountain_car_v1.py:118]()

## Implementation Variants

The table below summarizes the key differences between the two implementations:

| Feature | DQN_MountainCar-v0.py | DQN_mountain_car_v1.py |
|---------|------------------------|------------------------|
| Memory Structure | List of namedtuples | NumPy array |
| Memory Capacity | 8000 | 2000 |
| Network Size | 2-100-3 | 2-30-3 |
| Reward Structure | Original | Modified (scaled) |
| Visualization | TensorBoard | Matplotlib |
| Learning Rate | Lower (0.001) | Higher (0.01) |
| Batch Size | Larger (256) | Smaller (32) |
| State Normalization | None | None |
| Action Selection Method | `select_action()` | `choose_action()` |
| Learning Method | `update()` | `learn()` |

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:44-49]()
- [Char01 DQN/DQN_MountainCar-v0.py:57]()
- [Char01 DQN/DQN_MountainCar-v0.py:60-67]()
- [Char01 DQN/DQN_MountainCar-v0.py:75-98]()
- [Char01 DQN/DQN_MountainCar-v0.py:113]()
- [Char01 DQN/DQN_mountain_car_v1.py:11-16]()
- [Char01 DQN/DQN_mountain_car_v1.py:52]()
- [Char01 DQN/DQN_mountain_car_v1.py:62-72]()
- [Char01 DQN/DQN_mountain_car_v1.py:81-102]()
- [Char01 DQN/DQN_mountain_car_v1.py:118]()
- [Char01 DQN/DQN_mountain_car_v1.py:126-127]()

## Training Process

The training process follows a similar flow in both implementations:

Training Loop Flow
```mermaid
flowchart TD
    start["main()"] --> initAgent["Initialize DQN Agent"]
    initAgent --> episodes["Loop through episodes"]
    episodes --> resetEnv["env.reset()"]
    resetEnv --> actionLoop["Loop through steps"]
    
    actionLoop --> selectAction["select_action()/choose_action()"]
    selectAction --> step["env.step(action)"]
    step --> storeExperience["store_transition()/store_trans()"]
    storeExperience --> memoryFull{"Memory Full?"}
    
    memoryFull -->|"Yes"| update["update()/learn()"]
    memoryFull -->|"No"| nextState["state = next_state"]
    update --> nextState
    
    nextState --> episodeDone{"done or max steps?"}
    episodeDone -->|"No"| actionLoop
    episodeDone -->|"Yes"| logResults["Log/Plot Results"]
    
    logResults --> moreEpisodes{"More Episodes?"}
    moreEpisodes -->|"Yes"| resetEnv
    moreEpisodes -->|"No"| end["End Training"]
```

Key differences in the training process:

1. **DQN_MountainCar-v0.py**:
   - Updates only after episode completion
   - Uses TensorBoard for logging
   - Logs episode length

2. **DQN_mountain_car_v1.py**:
   - Updates during the episode when memory is full
   - Uses Matplotlib for real-time plotting
   - Modifies rewards (scaling positive and negative rewards)

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:99-118]()
- [Char01 DQN/DQN_mountain_car_v1.py:106-131]()

## Visualization and Monitoring

Both implementations include methods for monitoring the training progress:

Visualization Methods
```mermaid
flowchart TD
    subgraph "VisualizationMethods"
        subgraph "DQN_MountainCar-v0"
            tensorboard["TensorboardX"] --> lossLog["Log Value Loss<br>writer.add_scalar('loss/value_loss', loss, update_count)"]
            tensorboard --> stepsLog["Log Episode Steps<br>writer.add_scalar('live/finish_step', t+1, global_step=i_ep)"]
        end
        
        subgraph "DQN_mountain_car_v1"
            matplotlib["Matplotlib"] --> plotFunc["Plot Episode Steps<br>net.plot(net.ax, step_counter_list)"]
        end
    end
```

| Implementation | Visualization Tool | Metrics Tracked |
|----------------|-------------------|-----------------|
| DQN_MountainCar-v0.py | TensorboardX | Value loss, Episode steps |
| DQN_mountain_car_v1.py | Matplotlib | Episode steps (real-time plot) |

Sources:
- [Char01 DQN/DQN_MountainCar-v0.py:57]()
- [Char01 DQN/DQN_MountainCar-v0.py:93]()
- [Char01 DQN/DQN_MountainCar-v0.py:113]()
- [Char01 DQN/DQN_mountain_car_v1.py:52]()
- [Char01 DQN/DQN_mountain_car_v1.py:74-79]()
- [Char01 DQN/DQN_mountain_car_v1.py:126-127]()

---

# Page: Visualization and Monitoring

# Visualization and Monitoring

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Char01 DQN/DQN/pic/finish_episode.jpg](Char01 DQN/DQN/pic/finish_episode.jpg)
- [Char01 DQN/DQN/pic/readme.md](Char01 DQN/DQN/pic/readme.md)
- [Char01 DQN/DQN/pic/value_loss.jpg](Char01 DQN/DQN/pic/value_loss.jpg)
- [Char01 DQN/DQN_CartPole-v0.py](Char01 DQN/DQN_CartPole-v0.py)

</details>



This page documents the visualization and monitoring capabilities in the Deep Reinforcement Learning with PyTorch repository. These features provide essential tools for tracking agent performance, analyzing training progress, and debugging reinforcement learning algorithms during training.

## Overview of Monitoring System

The repository implements a monitoring system that captures key metrics during training and visualizes them through TensorBoard integration. This enables real-time tracking of agent performance and provides valuable insights into the learning process.

```mermaid
flowchart TD
    subgraph "Monitoring System Components"
        Training["Training Loop"]
        Metrics["Metrics Collection"]
        TensorBoard["TensorBoard Logger"]
        Visualization["Output Visualizations"]
        
        Training -->|"Generates data"| Metrics
        Metrics -->|"Logs to"| TensorBoard
        TensorBoard -->|"Produces"| Visualization
    end
    
    subgraph "Key Metrics Tracked"
        Loss["Value Loss"]
        EpisodeSteps["Episode Completion Steps"]
    end
    
    Metrics --- Loss
    Metrics --- EpisodeSteps
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:57-58](), [Char01 DQN/DQN_CartPole-v0.py:93-94](), [Char01 DQN/DQN_CartPole-v0.py:113-114]()

## TensorBoard Integration

The repository uses TensorboardX, a PyTorch-friendly wrapper for TensorBoard, to log and visualize training metrics. This integration provides a real-time, web-based dashboard for monitoring training progress.

### Setup and Configuration

The TensorBoard logger is initialized in the DQN class constructor, with logs stored in the `./DQN/logs` directory:

```mermaid
flowchart LR
    subgraph "TensorBoard Setup"
        DQNClass["DQN Class"] -->|"initializes"| SummaryWriter["SummaryWriter('./DQN/logs')"]
        SummaryWriter -->|"writes to"| LogFiles["TensorBoard Log Files"]
        LogFiles -->|"visualized by"| TensorBoard["TensorBoard Dashboard"]
    end
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:57-58]()

### Launching TensorBoard

To view the logged metrics, you need to launch TensorBoard from the command line:

```
tensorboard --logdir=./DQN/logs
```

This will start a web server (typically on port 6006) where you can view the training metrics in your browser.

Sources: [Char01 DQN/DQN_CartPole-v0.py:57-58]()

## Metrics Collection

The implementation tracks several key metrics during training to monitor agent performance and learning progress.

### Value Loss Tracking

The DQN agent logs the value loss during the network update process. This loss represents the mean squared error between the predicted Q-values and the target Q-values, providing insight into how well the agent is learning to predict expected returns:

```mermaid
sequenceDiagram
    participant Agent as "DQN Agent"
    participant Network as "Neural Network"
    participant TensorBoard as "TensorBoard"
    
    Agent->>Network: Update network weights
    Network-->>Agent: Calculate loss
    Agent->>TensorBoard: Log loss as "loss/value_loss"
    Note over Agent,TensorBoard: self.writer.add_scalar('loss/value_loss', loss, self.update_count)
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:93-94]()

### Episode Completion Tracking

The agent also logs the number of steps completed in each episode. This metric is crucial for evaluating the agent's performance over time, as an increase in episode length typically indicates improved policy:

```mermaid
sequenceDiagram
    participant Environment as "Environment"
    participant Agent as "DQN Agent"
    participant TensorBoard as "TensorBoard"
    
    Environment->>Agent: Episode terminates (done=True)
    Agent->>TensorBoard: Log steps as "live/finish_step"
    Note over Agent,TensorBoard: self.writer.add_scalar('live/finish_step', t+1, global_step=i_ep)
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:113-114]()

## Output Visualizations

The system generates two primary visualization outputs during training:

### Value Loss Visualization

The value loss graph shows how the neural network's prediction error changes over time. As training progresses, this value should generally decrease, indicating that the agent is learning to better predict expected returns.

![Value Loss Graph]

Sources: [Char01 DQN/DQN/pic/value_loss.jpg]()

### Episode Completion Visualization

The episode completion graph shows the number of steps the agent survives in each episode. For tasks like CartPole, an increase in this metric directly indicates improved performance, as the agent is maintaining balance for longer periods.

![Episode Completion Graph]

Sources: [Char01 DQN/DQN/pic/finish_episode.jpg]()

## Implementation Details

The visualization and monitoring system is integrated directly into the agent's learning process. Let's examine how the code implements these features:

### Code Structure and Data Flow

```mermaid
classDiagram
    class DQN {
        +writer: SummaryWriter
        +update_count: int
        +memory: list
        +target_net: Net
        +act_net: Net
        +__init__()
        +select_action(state)
        +store_transition(transition)
        +update()
    }
    
    class SummaryWriter {
        +add_scalar(tag, scalar_value, global_step)
    }
    
    class TrainingLoop {
        +main()
    }
    
    DQN --> SummaryWriter: uses
    TrainingLoop --> DQN: creates and calls
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:42-98]()

### Monitoring Process Flow

The diagram below illustrates how data flows through the system during training:

```mermaid
flowchart TD
    Start["Start Training"] --> InitAgent["Initialize DQN Agent"]
    InitAgent --> InitTB["Initialize TensorBoard Writer"]
    InitTB --> RunEpisode["Run Episode"]
    RunEpisode --> StoreTransition["Store Transitions"]
    StoreTransition --> CheckDone["Episode Complete?"]
    CheckDone -->|"No"| RunEpisode
    CheckDone -->|"Yes"| LogEpisodeSteps["Log Episode Steps"]
    LogEpisodeSteps --> UpdateNetwork["Update Neural Network"]
    UpdateNetwork --> LogLoss["Log Value Loss"]
    LogLoss --> CheckEpisodes["More Episodes?"]
    CheckEpisodes -->|"Yes"| RunEpisode
    CheckEpisodes -->|"No"| End["End Training"]
    
    classDef process fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef decision fill:#f9f9f9,stroke:#333,stroke-width:1px;
    classDef logging fill:#f9f9f9,stroke:#333,stroke-width:1px;
    
    class InitAgent,RunEpisode,StoreTransition,UpdateNetwork process;
    class CheckDone,CheckEpisodes decision;
    class InitTB,LogEpisodeSteps,LogLoss logging;
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:99-118]()

## Visualization and Monitoring in Context

The visualization and monitoring system plays a crucial role in the development and debugging of reinforcement learning algorithms. By providing real-time feedback on training progress, it helps researchers and practitioners:

1. Identify learning issues early in the training process
2. Compare the performance of different hyperparameter configurations
3. Determine when an agent has reached satisfactory performance
4. Debug problems in the implementation or environment

```mermaid
flowchart LR
    subgraph "DQN Algorithm Components"
        direction TB
        Policy["Policy (select_action)"]
        Memory["Experience Replay"]
        Learning["Learning Process (update)"]
        Monitoring["Monitoring System"]
    end
    
    subgraph "Monitoring Outputs"
        direction TB
        TensorBoard["TensorBoard Dashboards"]
        ImageFiles["Image Files (.jpg)"]
    end
    
    Policy -->|"generates data for"| Memory
    Memory -->|"provides data to"| Learning
    Learning -->|"logs metrics to"| Monitoring
    
    Monitoring -->|"creates"| TensorBoard
    Monitoring -->|"generates"| ImageFiles
```

Sources: [Char01 DQN/DQN_CartPole-v0.py:42-98](), [Char01 DQN/DQN/pic/finish_episode.jpg](), [Char01 DQN/DQN/pic/value_loss.jpg]()

## Usage Recommendations

To get the most out of the visualization and monitoring capabilities:

1. **Run TensorBoard in parallel with training** to observe metrics in real-time
2. **Monitor the value loss curve** to ensure the agent is learning effectively
3. **Track the episode completion steps** to evaluate performance improvement
4. **Compare different runs** by using different log directories for each experiment
5. **Save visualization outputs** periodically to document training progress

## Key Implementation Components

The table below summarizes the key components involved in visualization and monitoring:

| Component | Purpose | Implementation Location |
|-----------|---------|-------------------------|
| TensorboardX SummaryWriter | Log metrics for visualization | [Char01 DQN/DQN_CartPole-v0.py:57-58]() |
| Value Loss Logging | Track prediction accuracy | [Char01 DQN/DQN_CartPole-v0.py:93-94]() |
| Episode Step Logging | Track agent performance | [Char01 DQN/DQN_CartPole-v0.py:113-114]() |
| Output Visualizations | Provide visual insights | [Char01 DQN/DQN/pic/]() |

By utilizing these visualization and monitoring capabilities, you can gain deeper insights into the training process of deep reinforcement learning agents and more effectively develop and tune your algorithms.