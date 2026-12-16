<!-- source: DeepWiki mcp.deepwiki.com · repo LyWangPX/Reinforcement-Learning-2nd-Edition-by-Sutton-Exercise-Solutions · page 3 Implementation Case Studies · fetched 2026-12-07 -->

# Implementation Case Studies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Chapter 4/Ex4.1.py](Chapter 4/Ex4.1.py)
- [Chapter 4/Ex4.2.py](Chapter 4/Ex4.2.py)
- [Chapter 6/Ex6.9.ipynb](Chapter 6/Ex6.9.ipynb)
- [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb](Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb)
- [Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf](Chapter 8/Solutions_to_Reinforcement_Learning_by_Sutton_Chapter_8_rx.pdf)

</details>



This document provides detailed examinations of the key reinforcement learning algorithms implemented in this repository. It focuses on the design patterns, data structures, and algorithm implementations that showcase practical reinforcement learning techniques. For theoretical explanations of the algorithms, please refer to [Reinforcement Learning Algorithms](#2).

## Overview of Case Studies

The implementation case studies presented here demonstrate how theoretical reinforcement learning algorithms translate into working code. We'll explore implementations of:

1. Gridworld Value Iteration (Chapter 4)
2. Car Rental and Gambler's Problem (Chapter 4)
3. Windy Gridworld with Temporal Difference Learning (Chapter 6)
4. DynaQ and DynaQ+ for Model-Based Planning (Chapter 8)
5. Multi-Armed Bandits with Non-Stationary Rewards (Chapter 2)

For each implementation, we'll examine the core classes, data structures, and algorithm components, highlighting design decisions that enable efficient reinforcement learning.

## Gridworld Value Iteration Implementation

The Gridworld Value Iteration implementation demonstrates dynamic programming techniques for policy evaluation and improvement in a simple grid environment.

```mermaid
flowchart TD
    subgraph "Gridworld Value Iteration"
        direction TB
        
        State["State Class"]
        Train["Train Function"]
        Draw["Draw Function"]
        
        State -->|"update()"| State
        Train -->|"initializes"| State
        Train -->|"calls"| State
        Train -->|"calls"| Draw
        
        subgraph "State Components"
            StateID["id: Position"]
            StateValue["value: Float"]
            NextS["nextS: Possible\nNext States"]
            Move["move(): Next\nState Calculator"]
            Update["update(): Updates\nValue Function"]
        end
        
        State --- StateID
        State --- StateValue
        State --- NextS
        State --- Move
        State --- Update
    end
```

Sources: [Chapter 4/Ex4.1.py:4-54](), [Chapter 4/Ex4.2.py:4-59]()

### State Class Design

The `State` class is the core component of the Gridworld Value Iteration implementation. Each `State` represents a cell in the grid and maintains:

- Position information (id)
- Current value estimate
- Boundary information (left_bound, right_bound)
- Transitions to possible next states (nextS)

The position is represented by an integer ID that maps to a 2D grid position. The class handles boundary conditions and special cases for terminal states.

Key method implementations include:

1. **move()**: Calculates the next state given an action (up, down, left, right)
2. **update()**: Implements the Bellman equation for value updates

```python
def update(self, S):  # S is the whole set of the States.
    V = 0
    for i in range(0, 4):
        V += S[self.nextS[i]].value
    self.value = -1+0.25 * V
```

This update function performs a one-step lookahead for all possible actions and applies the Bellman equation to update the state's value.

Sources: [Chapter 4/Ex4.1.py:4-44](), [Chapter 4/Ex4.2.py:4-49]()

### Training Process

The training process for Gridworld Value Iteration follows these steps:

1. Initialize a set of states
2. Apply iterative value updates in a loop
3. Visualize the final value function

The code demonstrates an interesting randomization technique in the update ordering:

```python
if n > 0.5:
    for j in range(1, 15):
        S[j].update(S)
else:
    for j in range(14, 0, -1):
        S[j].update(S)
```

This random ordering (forward or backward) helps improve convergence in some cases.

Sources: [Chapter 4/Ex4.1.py:56-91](), [Chapter 4/Ex4.2.py:61-100]()

## DynaQ and DynaQ+ Implementation

DynaQ and DynaQ+ are model-based reinforcement learning algorithms that combine direct learning from experience with planning using a learned model. The implementation consists of three main components: the environment, the DynaQ algorithm, and the DynaQ+ extension.

```mermaid
flowchart TD
    subgraph "DynaQ and DynaQ+ Components"
        direction TB
        
        Maze["Maze Environment"]
        DynaQ["DynaQ Algorithm"]
        DynaQPlus["DynaQ+ Algorithm"]
        
        Maze -->|"step(state, action)"| DynaQ
        Maze -->|"step(state, action)"| DynaQPlus
        
        subgraph "Maze Environment"
            MazeSize["size: (width, height)"]
            BlockingPos["blocking_pos: List of Obstacles"]
            Goal["goal: Target Position"]
            Step["step(): State Transition"]
        end
        
        subgraph "DynaQ Components"
            QTable["Q: State-Action Values"]
            Model["model: Learned Transitions"]
            EpsGreedy["eps_greedy(): Action Selection"]
            Planning["planning(): Model-Based Updates"]
        end
        
        subgraph "DynaQ+ Extensions"
            ExplorationBonus["bonus(): Exploration Bonus"]
            TaoDict["tao_dict: Time Since Last Visit"]
        end
        
        DynaQ --- QTable
        DynaQ --- Model
        DynaQ --- EpsGreedy
        DynaQ --- Planning
        
        DynaQPlus --- QTable
        DynaQPlus --- Model
        DynaQPlus --- EpsGreedy
        DynaQPlus --- Planning
        DynaQPlus --- ExplorationBonus
        DynaQPlus --- TaoDict
    end
```

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:27-86](), [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:93-139](), [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:152-215]()

### Maze Environment

The `Maze` class implements a 2D grid environment where:

- The agent navigates through a grid with obstacles
- The goal is to reach a target position
- Actions include moving up, down, left, or right
- Rewards are 1 at the goal state and 0 elsewhere

The `step` method is the core environment function that:
1. Calculates the next state based on the current state and action
2. Handles boundary conditions and obstacle collisions
3. Returns a reward and the next state

```python
def step(self, current_state, action):
    # Calculate position change based on action
    # Handle boundaries and obstacles
    # Return reward and next state
```

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:27-86]()

### DynaQ Algorithm Implementation

The `DynaQ` class implements the DynaQ algorithm with the following key components:

1. **Q-table**: A defaultdict storing state-action values
2. **Model**: A defaultdict storing the observed transitions (state, action) → (reward, next_state)
3. **Action selection**: Epsilon-greedy strategy based on the Q-values
4. **Direct learning**: Q-learning update based on real experience
5. **Planning**: Additional Q-learning updates using simulated experience from the model

The planning process is the distinctive feature of DynaQ:

```python
def planning(self):
    for _ in range(self.planning_n):
        state, action = random.sample(self.model.keys(), 1)[0]
        reward, next_state = self.model[state,action]
        self.update(state, action, next_state, reward)
```

This function randomly samples experiences from the learned model and performs Q-learning updates, enabling the agent to learn from simulated experiences.

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:93-139]()

### DynaQ+ Extension and Exploration Bonus

DynaQ+ extends DynaQ by adding an exploration bonus to encourage visiting states that haven't been visited for a long time. The key additions are:

1. **Time tracking**: A `tao_dict` defaultdict tracks the time since each state-action pair was last visited
2. **Exploration bonus**: A bonus calculated as `k * sqrt(time)` is added to the reward during planning

```python
def bonus(self, state, action):
    return self.k*np.sqrt(self.tao_dict[state,action])

def planning(self):
    for _ in range(self.planning_n):
        state, action = random.sample(self.model.keys(), 1)[0]
        reward, next_state = self.model[state,action]
        bonus = self.bonus(state,action)
        self.update(state, action, next_state, reward+bonus)
```

This exploration bonus helps DynaQ+ detect and adapt to changes in the environment by encouraging exploration of paths that haven't been tried recently.

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:152-215]()

## Experimental Framework for DynaQ and DynaQ+

The implementation includes an experimental framework to compare DynaQ and DynaQ+ performance in a changing maze environment.

```mermaid
flowchart TD
    subgraph "Experimental Framework"
        direction TB
        
        Game["game() Function"]
        Exp["Experiments Loop"]
        Ep["Episodes Loop"]
        EnvChange["Environment\nChanges"]
        Step["Steps Loop"]
        Agent["Agent Updates"]
        Hist["Performance\nHistory"]
        
        Game -->|"runs"| Exp
        Exp -->|"for each experiment"| Ep
        Ep -->|"for each episode"| EnvChange
        Ep -->|"for each episode"| Step
        Step -->|"for each step"| Agent
        Step -->|"tracks steps\nto goal"| Hist
        
        subgraph "Environment Changes"
            Add["Add Obstacles\nat Episode 50"]
            Remove["Remove All\nObstacles at Episode 100"]
        end
        
        EnvChange --- Add
        EnvChange --- Remove
        
        subgraph "Agent Updates"
            Direct["Direct Learning\nfrom Experience"]
            ModelUpdate["Model Update"]
            Planning["Planning Steps"]
        end
        
        Agent --- Direct
        Agent --- ModelUpdate
        Agent --- Planning
    end
```

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:304-343]()

The experimental framework:

1. Runs multiple experiments with each agent type
2. Changes the environment during episodes (adding/removing obstacles)
3. Tracks the number of steps needed to reach the goal
4. Compares DynaQ and DynaQ+ performance

Key environmental changes:
- At episode 50: New obstacles are added, blocking previously optimal paths
- At episode 100: All obstacles are removed, opening up new optimal paths

This dynamic environment tests the agents' ability to adapt to changing conditions, with DynaQ+ expected to adapt more quickly due to its exploration bonus.

Sources: [Chapter 8/Ex8.4(DynaQ and DynaQ+).ipynb:304-343]()

## Design Patterns and Implementation Techniques

Several noteworthy design patterns and implementation techniques appear across the case studies:

### 1. State Management

Both the Gridworld and DynaQ implementations use different approaches to state management:

| Implementation | State Representation | State Storage | State Transition |
|----------------|----------------------|---------------|------------------|
| Gridworld | State class with position ID | Dictionary of State objects | move() method calculating next positions |
| DynaQ | Tuple (x, y) | Dictionary with defaultdict | Environment step() function |

### 2. Model Representations

Different model representations are used across implementations:

| Implementation | Model Type | Update Method | Usage |
|----------------|------------|--------------|-------|
| Gridworld | Explicit transitions in State.nextS | Pre-defined | Used for value iteration |
| DynaQ | Learned dictionary mapping (s,a) → (r,s') | Updated with experience | Used for planning |
| DynaQ+ | Same as DynaQ plus exploration tracking | Updated with experience | Used for planning with exploration bonus |

### 3. Common Reinforcement Learning Patterns

Several patterns recur across implementations:

1. **Value Function Storage**: Typically dictionaries mapping states to values
2. **Action Selection**: Epsilon-greedy or greedy with tie-breaking
3. **Exploration-Exploitation Balance**: Epsilon parameters or exploration bonuses
4. **Update Rules**: Bellman equation variants for different algorithms

## Conclusion

These implementation case studies demonstrate practical reinforcement learning in code, showing how theoretical concepts translate to working algorithms. Key design considerations include:

1. Appropriate state and action representations
2. Efficient model learning and planning mechanisms
3. Balancing exploration and exploitation
4. Adapting to changing environments

The implementations provide a foundation for understanding and extending reinforcement learning algorithms for more complex environments and problems.

---

