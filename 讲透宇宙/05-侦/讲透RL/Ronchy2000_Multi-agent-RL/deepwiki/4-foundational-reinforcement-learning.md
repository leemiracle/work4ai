<!-- source: DeepWiki mcp.deepwiki.com · repo Ronchy2000/Multi-agent-RL · page 4 Foundational Reinforcement Learning · fetched 2026-12-07 -->

# Foundational Reinforcement Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [RL_Learning-main/README.md](RL_Learning-main/README.md)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py)
- [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py](RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py)
- [RL_Learning-main/scripts/solver.py](RL_Learning-main/scripts/solver.py)

</details>



This document covers the **RL_Learning-main** educational module, which implements fundamental reinforcement learning algorithms from dynamic programming through deep RL methods. This module serves as the pedagogical foundation for understanding the multi-agent algorithms documented elsewhere in the repository.

For production-ready multi-agent implementations, see [Multi-Agent Reinforcement Learning Algorithms](#2). For environment details specific to MARL, see [PettingZoo Multi-Particle Environments](#5.2).

## Purpose and Scope

The RL_Learning-main module provides **hands-on implementations** of classical RL algorithms across 10 chapters, progressing from model-based methods (Value Iteration, Policy Iteration) to model-free approaches (Monte Carlo, TD Learning) and culminating in function approximation and deep RL. All algorithms are tested on a custom **Grid World environment** with visualization capabilities.

**Key characteristics:**
- **Educational focus**: Code emphasizes clarity and pedagogical progression over performance
- **Unified testbed**: Single `GridEnv` environment used across all chapters for consistent comparison
- **Visualization**: Built-in rendering system for policies, state values, and agent trajectories
- **Self-contained**: Each chapter implements algorithms independently with minimal cross-dependencies

The module is based on Professor Shiyu Zhao's reinforcement learning course at Westlake University and follows the textbook "Mathematical Foundation of Reinforcement Learning."

Sources: [RL_Learning-main/README.md:1-274]()

## Module Architecture

The RL_Learning-main module is organized into chapter-specific directories with shared infrastructure components:

```
RL_Learning-main/scripts/
├── grid_env.py          # GridEnv environment class
├── solver.py            # Solve base class with common utilities
├── render.py            # Render visualization engine
├── model.py             # Neural network definitions
├── Chapter4_Value iteration and Policy iteration/
├── Chapter5_Monte Carlo Methods/
│   ├── MC_Basic.py
│   ├── MC_Exploring_Starts.py
│   └── MC_epsilon_greedy.py
├── Chapter6_Stochastic_approximation/
├── Chapter7_Temporal-Difference learning/
│   ├── 1.Sarsa.py
│   ├── 2.n-step Sarsa.py
│   └── 3.Q-learning.py
├── Chapter8_Value Function Approximaton/
├── Chapter9_Policy Gradient/
└── Chapter10_Actor Critic/
```

**Design pattern**: Each algorithm script is self-contained and follows a common structure:
1. Import `grid_env` and optionally `solver` from parent directory using `sys.path.append("..")`
2. Define algorithm-specific class inheriting core methods from `Solve` or implementing independently
3. Initialize `GridEnv` with specific parameters (size, target, forbidden zones)
4. Execute algorithm and visualize results using `show_policy()`, `show_state_value()`, `render()`

Sources: [RL_Learning-main/README.md:23-40](), [RL_Learning-main/scripts/solver.py:16-31]()

## Core Infrastructure Components

### GridEnv Class

The `GridEnv` class implements a Gymnasium-compatible grid world environment where an agent navigates to a target while avoiding obstacles:

**Grid World Coordinate System**:
```
Rows × Columns
--------> +x (columns)
|
|
v  +y (rows)
```

**Key attributes**:
- `size`: Grid dimension (e.g., 5×5 grid)
- `target_location`: Goal position as `np.ndarray([x, y])`
- `forbidden_location`: List of obstacle positions
- `action_space`: `spaces.Discrete(5)` for {up, right, down, left, stay}
- `Psa`: State transition probability tensor `[state, action, next_state]`
- `Rsa`: Reward probability tensor `[state, action, reward_index]`
- `reward_list`: Reward values indexed as `[other, target, forbidden, overflow]`

**State representation**: States are numbered sequentially: `state = row * size + col`. Conversion methods:
- `state2pos(state)`: Returns `np.ndarray([col, row])`
- `pos2state(pos)`: Returns `pos[1] * size + pos[0]`

**Reward structure**: Configurable via `reward_list` parameter (default `[0, 1, -10, -10]`):
- Index 0: Normal movement reward
- Index 1: Reaching target reward
- Index 2: Entering forbidden zone penalty
- Index 3: Hitting boundary penalty

Sources: [RL_Learning-main/scripts/grid_env.py:32-97](), [RL_Learning-main/scripts/grid_env.py:137-207]()

### Solve Base Class

The `Solve` class in [RL_Learning-main/scripts/solver.py]() provides common utilities and algorithm implementations:

**Core data structures**:
```python
self.state_value: np.ndarray  # Shape: (state_space_size,)
self.qvalue: np.ndarray       # Shape: (state_space_size, action_space_size)
self.policy: np.ndarray       # Shape: (state_space_size, action_space_size)
self.mean_policy: np.ndarray  # Uniform random policy
```

**Key methods**:
- `policy_evaluation(policy, tolerance, steps)`: Iterative Bellman equation solver
- `policy_improvement(state_value)`: Greedy policy improvement
- `calculate_qvalue(state, action, state_value)`: Q-value computation
- `value_iteration(tolerance, steps)`: Optimal Bellman equation solver
- `policy_iteration(tolerance, steps)`: Policy iteration algorithm
- `obtain_episode(policy, start_state, start_action, length)`: Episode generation
- `show_policy()`, `show_state_value()`: Visualization utilities

**Feature extraction methods** (for function approximation):
- `gfv(fourier, state, ord)`: Get feature vector (polynomial or Fourier basis)
- `gfv_a(fourier, state, action, ord)`: Get feature vector with action

Sources: [RL_Learning-main/scripts/solver.py:16-98](), [RL_Learning-main/scripts/solver.py:422-485]()

## Algorithm Implementation Hierarchy

The following diagram maps the pedagogical progression from model-based to model-free algorithms, showing inheritance and code reuse patterns:

**Algorithm Progression and Code Dependencies**

```mermaid
graph TB
    GridEnv["GridEnv<br/>(grid_env.py)"]
    Solve["Solve base class<br/>(solver.py)"]
    
    subgraph "Chapter 4: Dynamic Programming"
        VI["Value Iteration<br/>value_iteration()"]
        PI["Policy Iteration<br/>policy_iteration()"]
    end
    
    subgraph "Chapter 5: Monte Carlo"
        MCB["MC_Basic class<br/>mc_basic_simple()"]
        MCES["MC_Exploring_Starts class<br/>mc_exploring_starts_first_visit()"]
        MCEG["MC_epsilon_greedy class<br/>mc_epsilon_greedy()"]
    end
    
    subgraph "Chapter 6: Stochastic Approximation"
        RMA["Robbins-Monro algorithm<br/>calculate_g_tilde()"]
    end
    
    subgraph "Chapter 7: Temporal Difference"
        SARSA["Sarsa class<br/>Sarsa_alg()"]
        NSARSA["N_step_Sarsa class<br/>n_step_Sarsa_alg()"]
        QLEARN["Q_learning class<br/>q_learning()"]
    end
    
    subgraph "Chapter 8: Function Approximation"
        TDVA["td_value_approximation()<br/>in Solve class"]
        SARSAFA["sarsa_function_approximation()<br/>in Solve class"]
        QLEARNFA["qlearning_function_approximation()<br/>in Solve class"]
    end
    
    GridEnv --> Solve
    GridEnv --> MCB
    GridEnv --> MCES
    GridEnv --> MCEG
    GridEnv --> SARSA
    GridEnv --> NSARSA
    GridEnv --> QLEARN
    
    Solve --> VI
    Solve --> PI
    Solve --> TDVA
    Solve --> SARSAFA
    Solve --> QLEARNFA
    
    VI -.->|"Foundation for"| PI
    PI -.->|"Foundation for"| MCB
    MCB -.->|"Foundation for"| MCES
    MCES -.->|"Foundation for"| MCEG
    MCEG -.->|"Foundation for"| SARSA
    SARSA -.->|"Foundation for"| NSARSA
    SARSA -.->|"Foundation for"| QLEARN
    QLEARN -.->|"Foundation for"| TDVA
    TDVA -.->|"Foundation for"| SARSAFA
    SARSAFA -.->|"Foundation for"| QLEARNFA
```

Sources: [RL_Learning-main/README.md:42-56](), [RL_Learning-main/scripts/solver.py:100-127]()

## Monte Carlo Methods Implementation

Monte Carlo methods form a critical bridge between dynamic programming (model-based) and temporal difference (model-free) learning. This section details the three MC implementations in Chapter 5.

### MC_Basic Algorithm

The `MC_Basic` class implements the basic Monte Carlo method where episodes are collected for each state-action pair before policy improvement.

**Algorithm structure** ([RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:113-148]()):
```
for epoch in epochs:
    for state in state_space:
        for action in action_space:
            # Collect num_episode episodes from (state, action)
            episodes = [obtain_episode(policy, state, action, length) 
                       for _ in range(num_episode)]
            
            # Policy evaluation: compute average return
            for each_episode in episodes:
                sum_qvalue += sum(gamma^i * episode[i]['reward'])
            qvalue[state][action] = mean(sum_qvalue_list)
        
        # Policy improvement: greedy action selection
        action_star = argmax(qvalue[state])
        policy[state, action_star] = 1
```

**Key implementation details**:
- **Episode structure**: `obtain_episode()` returns a list of dictionaries with keys `['state', 'action', 'reward', 'next_state', 'next_action']`
- **Return calculation**: Uses discounted cumulative reward `G = sum(gamma^i * r_i)`
- **Policy update**: Deterministic greedy policy (probability 1 for best action)
- **Termination**: Episodes terminate early if `done=True` (fixed in [issue-8](https://github.com/Ronchy2000/Multi-agent-RL/issues/8))

**Bug fix** ([RL_Learning-main/README.md:84-87]()):
The indentation of `sum_qvalue_list.append(sum_qvalue)` was corrected to be inside the `for each_episode` loop, ensuring all episode returns contribute to the Q-value average rather than just the last episode.

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:113-149](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:55-80]()

### MC_Exploring_Starts Algorithm

The `MC_Exploring_Starts` class uses the "exploring starts" assumption to ensure all state-action pairs are visited.

**Implementation** ([RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:105-148]()):

Key differences from MC_Basic:
- **First-visit implementation**: Tracks visited `[state, action]` pairs using `visit_list` to avoid double-counting
- **Returns accumulation**: Maintains `returns[state][action]` as a list of observed returns for averaging
- **Convergence criterion**: Iterates until `||policy_k - policy_{k+1}||_1 < 0.001`
- **Backward iteration**: Processes episodes from final step to initial step for efficient return calculation

**Return calculation pattern**:
```python
g = 0
for step in range(len(episode)-1, -1, -1):  # Backward iteration
    reward = episode[step]['reward']
    state = episode[step]['state']
    action = episode[step]['action']
    g = gamma * g + reward  # Accumulate return
    
    if [state, action] not in visit_list:  # First-visit check
        visit_list.append([state, action])
        returns[state][action].append(g)
        qvalue[state, action] = mean(returns[state][action])
```

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:105-148](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Exploring_Starts.py:56-80]()

### MC_epsilon_greedy Algorithm

The `MC_epsilon_greedy` class removes the exploring starts assumption by using an ε-greedy policy for exploration.

**Policy structure** ([RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:76-110]()):
```python
# Episode generation with epsilon-greedy
start_state = random.randint(state_space_size)
start_action = random.choice(action_space, p=policy[start_state])

# Policy improvement with epsilon-greedy update
best_actions = argmax(qvalue, axis=1)
for state in state_space:
    policy[state, best_action] = 1  # Greedy (not epsilon-greedy in this implementation)
    # Note: Original implementation uses deterministic greedy
```

**Design note**: The provided implementation uses a deterministic greedy policy update rather than maintaining ε-greedy exploration probabilities. This differs from the theoretical algorithm but demonstrates the policy improvement step.

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_epsilon_greedy.py:76-110]()

## Temporal Difference Learning

TD learning combines ideas from dynamic programming (bootstrapping) and Monte Carlo methods (sampling). Three TD algorithms are implemented in Chapter 7.

### Sarsa Algorithm

The `Sarsa` class implements the **State-Action-Reward-State-Action** on-policy TD control algorithm.

**Core update rule** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:112]()):
```python
# Q(s_t, a_t) ← Q(s_t, a_t) - α[Q(s_t, a_t) - (r_{t+1} + γ Q(s_{t+1}, a_{t+1}))]
self.qvalue[state][action] = self.qvalue[state, action] - self.alpha * (
    self.qvalue[state, action] - (reward + self.gama * self.qvalue[next_state, next_action])
)
```

**Algorithm flow** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:82-128]()):
1. Initialize state and select action using policy
2. Execute action, observe `(reward, next_state)`
3. Select `next_action` using policy (on-policy)
4. Update Q-value using Sarsa update rule
5. Update policy to be ε-greedy with respect to Q
6. Transition to `(next_state, next_action)` and repeat

**Policy update** (ε-greedy):
```python
action_star = argmax(qvalue[state])
for a in action_space:
    if a == action_star:
        policy[state, a] = 1 - epsilon + (epsilon / action_space_size)
    else:
        policy[state, a] = epsilon / action_space_size
```

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:82-128]()

### N-step Sarsa Algorithm

The `N_step_Sarsa` class extends Sarsa by looking ahead `n` steps instead of just one step.

**N-step return calculation** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:102-104]()):
```python
# G_τ = r_{τ+1} + γr_{τ+2} + ... + γ^{n-1}r_{τ+n} + γ^n Q(s_{τ+n}, a_{τ+n})
G = sum([self.gama ** (i - tau - 1) * rewards[i] 
         for i in range(tau + 1, min(tau + n, T) + 1)])
if tau + n < T:
    G += self.gama ** n * self.qvalue[states[tau + n]][actions[tau + n]]
```

**Implementation pattern** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:59-129]()):
- Uses buffers `states`, `actions`, `rewards` to store trajectory
- Updates Q-values with delay: at time `t`, updates Q-value at time `τ = t - n + 1`
- Terminal time `T` is set when `done=True`, allowing final updates
- Parameter `n=3` is commonly used for balance between bias and variance

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/2.n-step Sarsa.py:59-129]()

### Q-learning Algorithm

The `Q_learning` class implements the **off-policy** TD control algorithm, which learns the optimal policy while following a different behavior policy.

**Core difference from Sarsa** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:84-87]()):
```python
# Q-learning: use max over next actions (off-policy)
best_next_action = np.argmax(self.qvalue[next_state])
td_target = reward + self.gamma * self.qvalue[next_state][best_next_action]

# Sarsa would use: td_target = reward + gamma * qvalue[next_state][next_action]
```

**ε-greedy behavior policy** ([RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:73-77]()):
```python
if np.random.rand() < epsilon:
    action = np.random.choice(self.action_space_size)  # Explore
else:
    action = np.argmax(self.qvalue[state])  # Exploit
```

The algorithm learns the optimal greedy policy even though it follows an exploratory ε-greedy policy, demonstrating the power of off-policy learning.

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/3.Q-learning.py:59-106]()

## Function Approximation Methods

Chapter 8 introduces function approximation to handle large state spaces where tabular methods become intractable. The `Solve` class provides methods for linear function approximation using polynomial and Fourier basis functions.

### Feature Representation

**Polynomial basis** ([RL_Learning-main/scripts/solver.py:443-449]()):
```python
# Normalize position to [0, 1]
x_normalized = (x - (size - 1) * 0.5) / (size - 1)
y_normalized = (y - (size - 1) * 0.5) / (size - 1)

# Generate features: y^(ord-i) * x^j for all i,j
for i in range(ord + 1):
    for j in range(i + 1):
        feature_vector.append(y_normalized ** (ord - i) * x_normalized ** j)
```

**Fourier basis** ([RL_Learning-main/scripts/solver.py:436-441]()):
```python
# Normalize position to [0, 1]
x_normalized = x / size
y_normalized = y / size

# Generate Fourier features
for i in range(ord + 1):
    for j in range(ord + 1):
        feature_vector.append(np.cos(np.pi * (i * x_normalized + j * y_normalized)))
```

**Feature dimension**: 
- Polynomial: `sum(1 to ord+1) = (ord+1)(ord+2)/2` features
- Fourier: `(ord+1)^2` features

### TD Linear Value Approximation

The `td_value_approximation()` method implements TD(0) with linear function approximation for state values.

**Weight update rule** ([RL_Learning-main/scripts/solver.py:507-510]()):
```python
target = reward + gamma * dot(gfv(fourier, next_state, ord), w)
error = target - dot(gfv(fourier, state, ord), w)
gradient = gfv(fourier, state, ord)
w = w + learning_rate * error * gradient  # TD(0) update
```

**Bug fix** ([RL_Learning-main/README.md:91-94]()):
The weight update was corrected to include the feature vector `phi(s_t)`:
```
w ← w + α * δ_t * phi(s_t)
where δ_t = r + γ * phi(s_{t+1})^T w - phi(s_t)^T w
```

**Visualization**: The method generates 3D surface plots comparing true state values (from policy evaluation) with approximated values.

Sources: [RL_Learning-main/scripts/solver.py:487-543](), [RL_Learning-main/README.md:89-94]()

### Sarsa and Q-learning with Function Approximation

The methods `sarsa_function_approximation()` and `qlearning_function_approximation()` extend linear approximation to action-value functions using combined state-action features.

**State-action features** ([RL_Learning-main/scripts/solver.py:464-476]()):
```python
def gfv_a(fourier, state, action, ord):
    y, x = state2pos(state) + (1, 1)
    x_normalized = x / size
    y_normalized = y / size
    action_normalized = action / action_space_size
    
    for i in range(ord + 1):
        for j in range(ord + 1):
            for k in range(ord + 1):
                feature_vector.append(
                    cos(pi * (i * x_normalized + j * action_normalized + k * y_normalized))
                )
```

**Q-value approximation update** ([RL_Learning-main/scripts/solver.py:576-579]()):
```python
target = reward + gamma * dot(gfv_a(fourier, next_state, next_action, ord), w)
error = target - dot(gfv_a(fourier, state, action, ord), w)
gradient = gfv_a(fourier, state, action, ord)
w = w + learning_rate * error * gradient
```

Sources: [RL_Learning-main/scripts/solver.py:453-486](), [RL_Learning-main/scripts/solver.py:545-638]()

## Common Implementation Patterns

### Episode Generation Pattern

All Monte Carlo and TD methods share a common episode generation structure:

**Episode Generation Flow**

```mermaid
graph LR
    Init["Initialize:<br/>state, action<br/>from policy"]
    Step["env.step(action)"]
    Observe["Observe:<br/>reward, next_state,<br/>done"]
    SelectAction["Select next_action<br/>from policy[next_state]"]
    Store["Append to episode:<br/>{state, action, reward,<br/>next_state, next_action}"]
    CheckDone{"done?"}
    Update["state = next_state<br/>action = next_action"]
    Return["Return episode list"]
    
    Init --> Step
    Step --> Observe
    Observe --> SelectAction
    SelectAction --> Store
    Store --> CheckDone
    CheckDone -->|"False"| Update
    Update --> Step
    CheckDone -->|"True"| Return
```

**Code implementation** ([RL_Learning-main/scripts/solver.py:143-168]()):
```python
def obtain_episode(self, policy, start_state, start_action, length):
    self.env.agent_location = self.env.state2pos(start_state)
    episode = []
    next_action = start_action
    next_state = start_state
    
    while length > 0:
        length -= 1
        state = next_state
        action = next_action
        _, reward, done, _, _ = self.env.step(action)
        next_state = self.env.pos2state(self.env.agent_location)
        next_action = np.random.choice(np.arange(len(policy[next_state])),
                                       p=policy[next_state])
        episode.append({"state": state, "action": action, "reward": reward, 
                       "next_state": next_state, "next_action": next_action})
        if done:
            break
    
    return episode
```

Sources: [RL_Learning-main/scripts/solver.py:143-168](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:55-79]()

### Visualization Pattern

All algorithm implementations follow a consistent visualization workflow:

**Visualization Components**

| Method | Purpose | Code Location |
|--------|---------|---------------|
| `show_policy()` | Draw policy arrows on grid | [RL_Learning-main/scripts/solver.py:129-135]() |
| `show_state_value()` | Display state values as text | [RL_Learning-main/scripts/solver.py:137-141]() |
| `plot_title()` | Set figure title | [RL_Learning-main/scripts/grid_env.py:127-128]() |
| `render()` | Display or save visualization | [RL_Learning-main/scripts/grid_env.py:117-122]() |
| `render_clear()` | Close figure window | [RL_Learning-main/scripts/grid_env.py:123-125]() |

**Usage pattern** (from MC_Basic):
```python
# After algorithm completes
solver.show_policy()
solver.show_state_value(solver.state_value, y_offset=0.25)
grid_world.plot_title("Episode_length = " + str(length))
grid_world.render()
```

**Trajectory recording**: The `Render` class maintains a `trajectory` list that stores agent movement history for GIF generation or debugging.

Sources: [RL_Learning-main/scripts/solver.py:129-141](), [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:202-205]()

### Policy Update Pattern

Both Monte Carlo and TD methods follow a consistent greedy or ε-greedy policy improvement pattern:

**Deterministic Greedy** (used in MC_Basic, MC_Exploring_Starts):
```python
qvalue_star = qvalue[state].max()
action_star = qvalue[state].tolist().index(qvalue_star)
policy[state] = np.zeros(action_space_size)
policy[state, action_star] = 1
```

**ε-Greedy** (used in Sarsa, Q-learning):
```python
qvalue_star = qvalue[state].max()
action_star = qvalue[state].tolist().index(qvalue_star)

for a in range(action_space_size):
    if a == action_star:
        policy[state, a] = 1 - epsilon + (epsilon / action_space_size)
    else:
        policy[state, a] = epsilon / action_space_size
```

This ensures `sum(policy[state]) = 1` and `policy[state, action_star] >= policy[state, a]` for all actions.

Sources: [RL_Learning-main/scripts/Chapter5_Monte Carlo Methods/MC_Basic.py:142-146](), [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:114-121]()

## Coordinate System and State Indexing

The grid environment uses a specific coordinate convention that differs from standard matrix indexing:

**Coordinate System** ([RL_Learning-main/scripts/grid_env.py:24-31]()):
```
Grid World Coordinates:
Rows × Columns
-------> +x (columns, pos[0])
|
|
v  +y (rows, pos[1])
```

**State-Position Conversions**:
```python
# Position to state
state = pos[1] * size + pos[0]  # row * size + col

# State to position
pos = np.array([state % size, state // size])  # [col, row]
```

**Example** (5×5 grid):
```
State numbering:
 0   1   2   3   4
 5   6   7   8   9
10  11  12  13  14
15  16  17  18  19
20  21  22  23  24
```

Position `[1, 2]` (column=1, row=2) maps to state `2*5 + 1 = 11`.

**Important**: This convention was unified across the codebase in a major update on 2024.6.7 to fix inconsistencies between rendering coordinates and state settings.

Sources: [RL_Learning-main/scripts/grid_env.py:137-152](), [RL_Learning-main/README.md:97-98]()

## Reward Function Design

The reward structure in GridEnv follows a specific indexing convention used by the `Rsa` tensor:

**Reward List Convention** ([RL_Learning-main/scripts/grid_env.py:59-72]()):
```python
# reward_list index convention: [other, target, forbidden, overflow]
# Index 0: Normal movement (default: 0)
# Index 1: Reaching target (default: 1)
# Index 2: Entering forbidden zone (default: -10)
# Index 3: Hitting boundary (default: -10)
```

**Configuration examples**:
```python
# Default (strong penalties)
GridEnv(size=5, target=[2,3], forbidden=[[1,1]], 
        reward_list=[0, 1, -10, -10])

# Mild penalties for TD-Linear
GridEnv(size=5, target=[2,3], forbidden=[[1,1]], 
        reward_list=[0, 1, -1, -1])

# Step cost (Chapter 7 style)
GridEnv(size=5, target=[2,3], forbidden=[[1,1]], 
        reward_list=[-1, 0, -10, -10])
```

**Rsa tensor structure** ([RL_Learning-main/scripts/grid_env.py:186-205]()):
The `Rsa[state, action, reward_index]` tensor stores probability of receiving each reward type. For deterministic environments, exactly one index has probability 1.0, others are 0.0.

Sources: [RL_Learning-main/scripts/grid_env.py:59-72](), [RL_Learning-main/scripts/grid_env.py:186-206](), [RL_Learning-main/README.md:89-94]()

## Training Metrics and Visualization

Algorithm implementations generate training curves to analyze learning dynamics:

**Common metrics tracked**:
- `total_rewards`: Cumulative reward per episode
- `episode_lengths`: Number of steps to reach goal or timeout
- `rmse`: Root mean square error for function approximation (vs. true value)

**Plotting pattern** (from Sarsa):
```python
total_rewards = []
episode_lengths = []

for episode in range(num_episodes):
    # ... training loop ...
    total_rewards.append(total_reward)
    episode_lengths.append(episode_length)

# Visualization
plt.figure(figsize=(10, 5))
plt.plot(range(1, len(total_rewards) + 1), total_rewards, 
         linestyle='-', color='blue', label="total_rewards")
plt.xlabel('Episode index', fontsize=12)
plt.ylabel('total_rewards', fontsize=12)
plt.show()
```

**Function approximation visualization** ([RL_Learning-main/scripts/solver.py:515-542]()):
- 3D surface plots comparing true state values vs. approximated values
- RMSE convergence curves over training iterations
- Uses `matplotlib` with `projection='3d'` for surface plots

Sources: [RL_Learning-main/scripts/Chapter7_Temporal-Difference learning/1.Sarsa.py:83-183](), [RL_Learning-main/scripts/solver.py:515-542]()

## Development Environment Setup

**PyCharm Integration** ([RL_Learning-main/README.md:58-73]()):
The module uses relative imports via `sys.path.append("..")` which works seamlessly in PyCharm as it automatically adds the project root to `PYTHONPATH`. For other IDEs or command-line execution:

```bash
export PYTHONPATH=$PYTHONPATH:/path/to/RL_Learning-main
```

**Dependencies**:
```bash
conda create -n rl_learning python=3.7
conda activate rl_learning
pip install numpy matplotlib torch gymnasium tensorboard
```

**Key libraries**:
- `gymnasium`: OpenAI Gym successor for environment interface
- `tensorboard`: Logging framework (initialized but not extensively used)
- `matplotlib`: Visualization and plotting
- `numpy`: Numerical computations
- `torch`: Neural network models (for DQN and actor-critic)

Sources: [RL_Learning-main/README.md:100-109](), [RL_Learning-main/README.md:193-208]()

## Algorithm Comparison Table

| Algorithm | Chapter | Class Name | Key Method | Model-Free | Bootstrapping | On-Policy |
|-----------|---------|------------|------------|------------|---------------|-----------|
| Value Iteration | 4 | `Solve` | `value_iteration()` | No | Yes | N/A |
| Policy Iteration | 4 | `Solve` | `policy_iteration()` | No | Yes | N/A |
| MC Basic | 5 | `MC_Basic` | `mc_basic_simple()` | Yes | No | Yes |
| MC Exploring Starts | 5 | `MC_Exploring_Starts` | `mc_exploring_starts_first_visit()` | Yes | No | Yes |
| MC ε-greedy | 5 | `MC_epsilon_greedy` | `mc_epsilon_greedy()` | Yes | No | Yes |
| Sarsa | 7 | `Sarsa` | `Sarsa_alg()` | Yes | Yes | Yes |
| N-step Sarsa | 7 | `N_step_Sarsa` | `n_step_Sarsa_alg()` | Yes | Yes | Yes |
| Q-learning | 7 | `Q_learning` | `q_learning()` | Yes | Yes | No |
| TD Linear | 8 | `Solve` | `td_value_approximation()` | Yes | Yes | Yes |
| Sarsa FA | 8 | `Solve` | `sarsa_function_approximation()` | Yes | Yes | Yes |
| Q-learning FA | 8 | `Solve` | `qlearning_function_approximation()` | Yes | Yes | No |

**Key properties**:
- **Model-Free**: Does not require knowledge of transition probabilities `P(s'|s,a)` or reward function `R(s,a)`
- **Bootstrapping**: Updates use estimates of other values (e.g., `V(s')` or `Q(s',a')`)
- **On-Policy**: Learns the value of the policy being followed (vs. off-policy which learns optimal policy while following different behavior policy)

Sources: [RL_Learning-main/README.md:42-56](), [RL_Learning-main/README.md:180-191]()

---

