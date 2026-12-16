<!-- source: DeepWiki mcp.deepwiki.com · repo ShangtongZhang/reinforcement-learning-an-introduction · page 7 Games and Simple Environments · fetched 2026-11-13 -->

# Games and Simple Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [chapter01/tic_tac_toe.py](chapter01/tic_tac_toe.py)
- [chapter02/ten_armed_testbed.py](chapter02/ten_armed_testbed.py)
- [chapter03/grid_world.py](chapter03/grid_world.py)

</details>



This document provides technical details on the various game environments and testbeds implemented in the reinforcement learning codebase. These environments serve as foundational examples for testing and illustrating different reinforcement learning algorithms. For information on specific algorithms that use these environments, see [Tabular Solution Methods](#3) and [Multi-armed Bandits](#2).

## Overview of Implemented Environments

The codebase implements several classic reinforcement learning environments, each designed to demonstrate specific concepts and algorithms:

```mermaid
graph TD
    subgraph "Games and Simple Environments"
        TicTacToe["Tic-Tac-Toe\n(Chapter 1)"]
        Bandit["Multi-armed Bandit\n(Chapter 2)"]
        GridWorld["Grid World\n(Chapter 3)"]
    end
    
    TicTacToe --> |"demonstrates"| TD["TD Learning\nwith Value Function"]
    Bandit --> |"demonstrates"| ActionSelection["Action Selection\nStrategies"]
    GridWorld --> |"demonstrates"| DP["Dynamic Programming\nMethods"]
    
    subgraph "Key Components"
        TD --> ValueEstimation["Value Estimation"]
        ActionSelection --> Exploration["Exploration vs Exploitation"]
        DP --> PolicyEvaluation["Policy Evaluation"]
        DP --> ValueIteration["Value Iteration"]
    end
```

Sources: [chapter01/tic_tac_toe.py](), [chapter02/ten_armed_testbed.py](), [chapter03/grid_world.py]()

## Tic-Tac-Toe Implementation

The Tic-Tac-Toe environment implements a complete game that serves as an introduction to reinforcement learning concepts. It allows training an RL agent that learns through self-play and can compete against human players.

### Game Structure

```mermaid
classDiagram
    class State {
        +data: np.array
        +winner: int
        +hash_val: int
        +end: bool
        +hash()
        +is_end()
        +next_state(i, j, symbol)
        +print_state()
    }
    
    class Judger {
        +p1: Player
        +p2: Player
        +current_player: Player
        +current_state: State
        +reset()
        +alternate()
        +play(print_state)
    }
    
    class Player {
        +estimations: dict
        +step_size: float
        +epsilon: float
        +states: list
        +greedy: list
        +symbol: int
        +reset()
        +set_state(state)
        +set_symbol(symbol)
        +backup()
        +act()
    }
    
    class HumanPlayer {
        +symbol: int
        +keys: list
        +state: State
        +reset()
        +set_state(state)
        +set_symbol(symbol)
        +act()
    }
    
    Judger --> "2" Player: manages
    Judger --> State: uses
    Player --> State: uses
    HumanPlayer --> State: uses
```

Sources: [chapter01/tic_tac_toe.py:19-284]()

### State Representation

The `State` class represents the game board as a 3×3 numpy array where:
- `1` represents player 1's moves
- `-1` represents player 2's moves
- `0` represents empty positions

The class provides methods to:
- Generate a unique hash value for each state to enable efficient lookup
- Check if the game has ended (win, loss, or tie)
- Generate the next state after an action
- Display the current state

Sources: [chapter01/tic_tac_toe.py:19-102]()

### AI Player Implementation

The `Player` class implements a reinforcement learning agent that:
1. Maintains value estimates for all possible game states
2. Uses a temporal-difference (TD) learning approach to update these estimates
3. Employs an epsilon-greedy strategy for balancing exploration and exploitation

```python
# Update value estimation (TD learning)
def backup(self):
    states = [state.hash() for state in self.states]
    for i in reversed(range(len(states) - 1)):
        state = states[i]
        td_error = self.greedy[i] * (
            self.estimations[states[i + 1]] - self.estimations[state]
        )
        self.estimations[state] += self.step_size * td_error
```

The value update uses a simplified TD(0) method, where the current state's value is updated based on the difference between its current estimate and the estimate of the next state.

Sources: [chapter01/tic_tac_toe.py:176-247]()

### Training and Evaluation

The implementation includes functions for:
- Training two AI agents against each other (`train`)
- Evaluating trained policies by having agents compete (`compete`)
- Allowing a human to play against a trained agent (`play`)

The training process involves repeatedly playing games and updating the agents' value estimates through TD learning. The trained policy can be saved and loaded for later use.

Sources: [chapter01/tic_tac_toe.py:287-346]()

## Grid World Environment

The Grid World environment is a simple 5×5 grid with special state transitions that demonstrate key dynamic programming concepts.

### Environment Structure

```mermaid
graph TD
    subgraph "Grid World Structure"
        Grid["5×5 Grid"]
        A["State A (0,1)"]
        APrime["State A' (4,1)"]
        B["State B (0,3)"]
        BPrime["State B' (2,3)"]
        Actions["Actions:\nleft, up, right, down"]
    end
    
    A -->|"Transition\nReward: +10"| APrime
    B -->|"Transition\nReward: +5"| BPrime
    Grid --> A
    Grid --> B
    Grid --> APrime
    Grid --> BPrime
    Grid --> Actions
```

Sources: [chapter03/grid_world.py:16-28]()

### State Transitions and Rewards

The environment defines the following special transitions:
- State A (0,1) → State A' (4,1) with reward +10
- State B (0,3) → State B' (2,3) with reward +5

For regular states:
- If an action would take the agent off the grid, the state remains unchanged and a reward of -1 is received
- Otherwise, the agent moves to the next state with reward 0

These dynamics are implemented in the `step` function:

```python
def step(state, action):
    if state == A_POS:
        return A_PRIME_POS, 10
    if state == B_POS:
        return B_PRIME_POS, 5

    next_state = (np.array(state) + action).tolist()
    x, y = next_state
    if x < 0 or x >= WORLD_SIZE or y < 0 or y >= WORLD_SIZE:
        reward = -1.0
        next_state = state
    else:
        reward = 0
    return next_state, reward
```

Sources: [chapter03/grid_world.py:34-47]()

### Visualization and Algorithms

The Grid World implementation includes functions to visualize:
- Value functions across the grid (`draw_image`)
- Policies that indicate the best action in each state (`draw_policy`)

The environment is used to demonstrate:
- Policy evaluation (Figure 3.2)
- Policy evaluation using linear system solution
- Value iteration (Figure 3.5)

Sources: [chapter03/grid_world.py:50-189]()

## Multi-armed Bandit

The Multi-armed Bandit implementation provides a testbed for evaluating different action selection strategies.

### Bandit Class Structure

```mermaid
classDiagram
    class Bandit {
        +k: int
        +step_size: float
        +sample_averages: bool
        +indices: np.array
        +time: int
        +UCB_param: float
        +gradient: bool
        +gradient_baseline: bool
        +average_reward: float
        +true_reward: float
        +epsilon: float
        +initial: float
        +q_true: np.array
        +q_estimation: np.array
        +action_count: np.array
        +best_action: int
        +reset()
        +act()
        +step(action)
    }
```

Sources: [chapter02/ten_armed_testbed.py:19-98]()

### Action Selection Strategies

The implementation supports several action selection strategies:

1. **Epsilon-Greedy**: Selects the highest-valued action with probability (1-ε) and a random action with probability ε

```python
if np.random.rand() < self.epsilon:
    return np.random.choice(self.indices)
```

2. **Upper Confidence Bound (UCB)**: Selects actions that maximize both value estimates and uncertainty

```python
UCB_estimation = self.q_estimation + \
    self.UCB_param * np.sqrt(np.log(self.time + 1) / (self.action_count + 1e-5))
```

3. **Gradient Bandit**: Uses a softmax policy to select actions based on preference values

```python
exp_est = np.exp(self.q_estimation)
self.action_prob = exp_est / np.sum(exp_est)
return np.random.choice(self.indices, p=self.action_prob)
```

Sources: [chapter02/ten_armed_testbed.py:58-74]()

### Simulation and Analysis

The `simulate` function runs experiments to compare different algorithms:

```python
def simulate(runs, time, bandits):
    rewards = np.zeros((len(bandits), runs, time))
    best_action_counts = np.zeros(rewards.shape)
    for i, bandit in enumerate(bandits):
        for r in trange(runs):
            bandit.reset()
            for t in range(time):
                action = bandit.act()
                reward = bandit.step(action)
                rewards[i, r, t] = reward
                if action == bandit.best_action:
                    best_action_counts[i, r, t] = 1
    mean_best_action_counts = best_action_counts.mean(axis=1)
    mean_rewards = rewards.mean(axis=1)
    return mean_best_action_counts, mean_rewards
```

This function tracks:
- Average rewards over time
- Percentage of optimal action selections

The implementation includes functions to recreate all the figures from Chapter 2 of the textbook, comparing different parameter settings and algorithms.

Sources: [chapter02/ten_armed_testbed.py:101-115](), [chapter02/ten_armed_testbed.py:118-236]()

## Environment Selection Guide

The following table summarizes which environment is appropriate for demonstrating different reinforcement learning concepts:

| Environment | Best For Demonstrating | Key Characteristics |
|-------------|------------------------|---------------------|
| Tic-Tac-Toe | - TD Learning<br>- Self-play<br>- Value function approximation | - Perfect information game<br>- Deterministic transitions<br>- Sparse rewards |
| Grid World | - Dynamic Programming<br>- Policy Evaluation<br>- Value Iteration | - Deterministic environment<br>- Special state transitions<br>- Both immediate and delayed rewards |
| Multi-armed Bandit | - Exploration vs. Exploitation<br>- Action selection methods<br>- Online learning | - No state transitions<br>- Stationary/non-stationary rewards<br>- Single-step decision making |

Sources: [chapter01/tic_tac_toe.py](), [chapter02/ten_armed_testbed.py](), [chapter03/grid_world.py]()

## Relationship Between Environments and Algorithms

```mermaid
flowchart TD
    subgraph "Environments"
        TicTacToe["Tic-Tac-Toe\n(chapter01/tic_tac_toe.py)"]
        Bandit["Multi-armed Bandit\n(chapter02/ten_armed_testbed.py)"]
        GridWorld["Grid World\n(chapter03/grid_world.py)"]
    end
    
    subgraph "Algorithms"
        TD["TD Learning"]
        EpsGreedy["Epsilon-Greedy"]
        UCB["Upper Confidence Bound"]
        GradientBandit["Gradient Bandit"]
        PolicyEval["Policy Evaluation"]
        ValueIter["Value Iteration"]
    end
    
    TicTacToe --> TD
    Bandit --> EpsGreedy
    Bandit --> UCB
    Bandit --> GradientBandit
    GridWorld --> PolicyEval
    GridWorld --> ValueIter
```

Sources: [chapter01/tic_tac_toe.py](), [chapter02/ten_armed_testbed.py](), [chapter03/grid_world.py]()

These environments form the foundation for testing and illustrating various reinforcement learning algorithms throughout the codebase, with increasing complexity as the chapters progress.

---

