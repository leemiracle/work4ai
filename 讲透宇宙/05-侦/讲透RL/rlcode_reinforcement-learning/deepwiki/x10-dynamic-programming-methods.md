<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page Dynamic Programming Methods · fetched 2026-12-07 -->

# Dynamic Programming Methods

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

This document provides a technical overview of the dynamic programming methods implemented in the Grid World environment within the reinforcement learning repository. Specifically, we examine Policy Iteration and Value Iteration, which are model-based reinforcement learning techniques. These algorithms form the foundation for understanding more advanced techniques like SARSA and Q-Learning (for those methods, see [SARSA Implementation](#4.2) and [Q-Learning Implementation](#4.3)).

## Model-Based Reinforcement Learning

Dynamic programming methods require complete knowledge of the environment's dynamics (the transition probabilities and reward function). This distinguishes them from model-free methods that learn directly from experience without requiring a model.

```mermaid
flowchart TD
    subgraph "RL["Reinforcement Learning"]
        subgraph "MB["Model-Based Methods"]
            PI["PolicyIteration Class"]
            VI["ValueIteration Class"]
        end
        subgraph "MF["Model-Free Methods"]
            QL["Q-Learning"]
            S["SARSA"]
            DRL["Deep RL Methods"]
        end
    end
    
    PI --> PE["policy_evaluation()"]
    PI --> PIM["policy_improvement()"]
    VI --> VIT["value_iteration()"]
    
    PE -.-> PIM
    PIM -.-> PE
    
    style MB fill:none,stroke:#333
    style MF fill:none,stroke:#333
    style RL fill:none,stroke:#333
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py](), [1-grid-world/2-value-iteration/value_iteration.py]()

## Grid World Environment

Both algorithms are implemented for the Grid World environment, a 5×5 grid where:
- The agent can move in four directions: up, down, left, right
- Position [2,2] is a terminal state
- The agent receives rewards based on transitions
- The environment dynamics are fully known (transition probabilities and rewards)

## Policy Iteration Implementation

Policy Iteration alternates between evaluating a policy and improving it until convergence to the optimal policy. The implementation is found in the `PolicyIteration` class.

```mermaid
flowchart TD
    A["Initialize policy_table and value_table"] --> B["Policy Evaluation"]
    B --> C["Policy Improvement"]
    C --> D{"Policy Stable?"}
    D -->|"No"| B
    D -->|"Yes"| E["Return Optimal Policy"]
    
    subgraph "Policy Evaluation"
        PE1["For each state"] --> PE2["Calculate new value using Bellman Expectation Equation"]
        PE2 --> PE3["Update value_table"]
    end
    
    subgraph "Policy Improvement"
        PI1["For each state"] --> PI2["For each action, calculate action value"]
        PI2 --> PI3["Update policy_table (greedy with respect to value function)"]
    end
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:18-39](), [1-grid-world/1-policy-iteration/policy_iteration.py:41-75]()

### Key Components

1. **Initialization**:
   - `value_table`: 2D array initialized with zeros
   - `policy_table`: 3D array initialized with equal probabilities (0.25) for all actions
   - Terminal state at [2,2] with empty policy

2. **Policy Evaluation**:
   ```python
   def policy_evaluation(self):
       # Update value_table based on current policy using Bellman Expectation Equation
   ```
   - Iterates through all states
   - For each state, calculates the expected value using the current policy
   - Uses the Bellman Expectation Equation:
     V(s) = Σ π(a|s) * [R(s,a) + γ * V(s')]

3. **Policy Improvement**:
   ```python
   def policy_improvement(self):
       # Update policy_table to be greedy with respect to value_table
   ```
   - Iterates through all states
   - For each state and action, calculates the action value using:
     Q(s,a) = R(s,a) + γ * V(s')
   - Updates the policy to assign higher probability to actions with higher value

4. **Helper Methods**:
   - `get_action(state)`: Selects an action based on policy probabilities
   - `get_policy(state)`: Returns the policy for a specific state
   - `get_value(state)`: Returns the value of a specific state

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:6-97]()

## Value Iteration Implementation

Value Iteration directly computes the optimal value function without maintaining an explicit policy, then derives the optimal policy from the value function. The implementation is found in the `ValueIteration` class.

```mermaid
flowchart TD
    A["Initialize value_table"] --> B["Value Update"]
    B --> C{"Convergence?"}
    C -->|"No"| B
    C -->|"Yes"| D["Extract Policy"]
    
    subgraph "Value Update"
        V1["For each state"] --> V2["For each action, calculate action value"]
        V2 --> V3["Update value_table with maximum action value (Bellman Optimality)"]
    end
    
    subgraph "Extract Policy"
        E1["For each state"] --> E2["Choose action(s) that maximize value"]
    end
```

Sources: [1-grid-world/2-value-iteration/value_iteration.py:12-28](), [1-grid-world/2-value-iteration/value_iteration.py:31-54]()

### Key Components

1. **Initialization**:
   - `value_table`: 2D array initialized with zeros
   - No explicit policy table

2. **Value Iteration**:
   ```python
   def value_iteration(self):
       # Update value_table using Bellman Optimality Equation
   ```
   - Iterates through all states
   - For each state and action, calculates the action value
   - Updates the state value with the maximum action value
   - Uses the Bellman Optimality Equation:
     V(s) = max_a [R(s,a) + γ * V(s')]

3. **Action Selection**:
   ```python
   def get_action(self, state):
       # Derive optimal action(s) from value_table
   ```
   - For a given state, calculates the value for each action
   - Returns the action(s) with the highest value

4. **Helper Methods**:
   - `get_value(state)`: Returns the value of a specific state

Sources: [1-grid-world/2-value-iteration/value_iteration.py:4-57]()

## Code Structure and Relationships

The implementations share a similar structure but with key differences in their algorithms:

```mermaid
classDiagram
    class PolicyIteration {
        +value_table[][]
        +policy_table[][][]
        +discount_factor
        +policy_evaluation()
        +policy_improvement()
        +get_action(state)
        +get_policy(state)
        +get_value(state)
    }
    
    class ValueIteration {
        +value_table[][]
        +discount_factor
        +value_iteration()
        +get_action(state)
        +get_value(state)
    }
    
    class Env {
        +width
        +height
        +possible_actions
        +get_all_states()
        +state_after_action(state, action)
        +get_reward(state, action)
    }
    
    PolicyIteration --> Env : uses
    ValueIteration --> Env : uses
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py](), [1-grid-world/2-value-iteration/value_iteration.py]()

## Algorithm Comparison

| Feature | Policy Iteration | Value Iteration |
|---------|-----------------|-----------------|
| **Core Components** | Explicit policy and value tables | Only value table |
| **Optimization Target** | Converges to optimal policy through iteration | Directly optimizes value function |
| **Computation Process** | Two-phase: evaluation and improvement | Single-phase update |
| **Convergence** | Generally requires fewer iterations | May require more iterations but each is simpler |
| **Memory Use** | Higher (stores policy) | Lower (only stores values) |

## Implementation Details

### Policy Iteration

The policy iteration implementation alternates between two distinct phases:

1. **Policy Evaluation Phase**:
   - Uses the Bellman Expectation Equation to update values
   - Iterates through all states (except terminal)
   - For each state, computes expected value based on current policy

   ```python
   # From policy_evaluation method
   value += (self.get_policy(state)[action] * (reward + self.discount_factor * next_value))
   ```

2. **Policy Improvement Phase**:
   - For each state, calculates the value of taking each action
   - Updates policy to be greedy with respect to these values
   - Handles ties by distributing probability equally among best actions

   ```python
   # From policy_improvement method
   prob = 1 / len(max_index)
   for index in max_index:
       result[index] = prob
   ```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:18-39](), [1-grid-world/1-policy-iteration/policy_iteration.py:41-75]()

### Value Iteration

The value iteration implementation has a more direct approach:

1. **Single Update Phase**:
   - Uses the Bellman Optimality Equation to update values
   - For each state, computes maximum value across all actions
   - Directly updates value table with optimal values

   ```python
   # From value_iteration method
   next_value_table[state[0]][state[1]] = round(max(value_list), 2)
   ```

2. **Action Extraction**:
   - When needed, extracts optimal action from value function
   - Calculates action values and returns action(s) with highest value
   - Handles ties by returning all optimal actions

   ```python
   # From get_action method
   if value > max_value:
       action_list.clear()
       action_list.append(action)
       max_value = value
   elif value == max_value:
       action_list.append(action)
   ```

Sources: [1-grid-world/2-value-iteration/value_iteration.py:12-28](), [1-grid-world/2-value-iteration/value_iteration.py:31-54]()

## Usage

Both implementations follow the same pattern for execution:

1. Create an environment instance
2. Initialize the algorithm with the environment
3. Create a display to visualize the process
4. Run the main loop

```python
env = Env()
policy_iteration = PolicyIteration(env)  # or ValueIteration(env)
grid_world = GraphicDisplay(policy_iteration)
grid_world.mainloop()
```

Sources: [1-grid-world/1-policy-iteration/policy_iteration.py:98-102](), [1-grid-world/2-value-iteration/value_iteration.py:59-63]()

## Conclusion

Dynamic programming methods provide the foundation for understanding more complex reinforcement learning algorithms. Policy Iteration and Value Iteration demonstrate the core principles of iteratively improving value functions and policies to find optimal solutions when the environment dynamics are fully known. These implementations serve as educational examples before moving on to model-free methods like SARSA and Q-Learning.

---

