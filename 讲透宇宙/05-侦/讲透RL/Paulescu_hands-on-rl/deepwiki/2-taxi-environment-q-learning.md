<!-- source: DeepWiki mcp.deepwiki.com · repo Paulescu/hands-on-rl · page 2 Taxi Environment (Q-Learning) · fetched 2026-12-07 -->

# Taxi Environment (Q-Learning)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [01_taxi/README.md](01_taxi/README.md)
- [01_taxi/notebooks/00_environment.ipynb](01_taxi/notebooks/00_environment.ipynb)
- [01_taxi/notebooks/01_random_agent_baseline.ipynb](01_taxi/notebooks/01_random_agent_baseline.ipynb)
- [01_taxi/notebooks/04_homework.ipynb](01_taxi/notebooks/04_homework.ipynb)
- [01_taxi/requirements.txt](01_taxi/requirements.txt)

</details>



## Purpose

This document describes the Taxi-v3 environment from OpenAI Gym and the Q-learning implementation that serves as the first practical module in the hands-on-rl course. This is the foundational reinforcement learning module that introduces tabular Q-learning in a discrete state and action space before progressing to more complex environments and algorithms. For subsequent modules like Mountain Car with SARSA algorithm, see [Mountain Car Environment (SARSA)](#3).

## Environment Overview

The Taxi-v3 environment simulates a taxi navigating a 5×5 grid to pick up and drop off passengers at designated locations.

**Taxi Environment Structure**
```mermaid
graph TD
    state["500 Discrete States"] --- actions
    actions["6 Possible Actions"] --- rewards
    rewards["-1, -10, 20"] --- terminal["Episode Termination"]
    
    taxirow["Taxi Row Position"] --- state
    taxicol["Taxi Column Position"] --- state
    passloc["Passenger Location"] --- state
    destloc["Destination Location"] --- state
    
    action0["0: Move South"] --- actions
    action1["1: Move North"] --- actions
    action2["2: Move East"] --- actions
    action3["3: Move West"] --- actions
    action4["4: Pickup Passenger"] --- actions
    action5["5: Dropoff Passenger"] --- actions
    
    reward1["-1: Per Step Penalty"] --- rewards
    reward2["-10: Invalid Action Penalty"] --- rewards
    reward3["20: Successful Dropoff"] --- rewards
```

Sources: [01_taxi/notebooks/00_environment.ipynb:52-120]()

### State Space

The environment has 500 discrete states represented as integers from 0 to 499, combining:
- Taxi's row and column position (5×5 grid)
- Passenger's location (4 possible pickup locations or inside the taxi)
- Destination location (4 possible dropoff locations)

```python
print("State Space {}".format(env.observation_space))
# Output: State Space Discrete(500)
```

### Action Space

The agent can perform 6 discrete actions:
- 0: Move south
- 1: Move north
- 2: Move east
- 3: Move west
- 4: Pickup passenger
- 5: Dropoff passenger

```python
print("Action Space {}".format(env.action_space))
# Output: Action Space Discrete(6)
```

### Reward Structure

The environment provides the following rewards:
- -1 for each timestep (encouraging quick completion)
- -10 for invalid actions (e.g., trying to pickup when no passenger is present)
- +20 for successfully delivering the passenger to the destination

Sources: [01_taxi/notebooks/00_environment.ipynb:75-170]()

## Q-Learning Implementation

The implementation uses tabular Q-learning, with a Q-table storing action values for each state-action pair.

**Q-Learning Algorithm Flow**
```mermaid
flowchart TD
    init["Initialize Q-table with zeros"] --> selecta
    selecta["Select action using ε-greedy policy"] --> takea
    takea["Take action, observe reward and next state"] --> update
    update["Update Q-value using Bellman equation"] --> terminal
    terminal{"Episode terminated?"}
    terminal -- "No" --> selecta
    terminal -- "Yes" --> newep["Start new episode"]
    newep --> selecta
    
    bellman["Q(s,a) ← Q(s,a) + α[r + γ·max Q(s',a') - Q(s,a)]"]
```

### Key Algorithm Components

1. **Q-Table**: A 2D array with dimensions (500 states × 6 actions)
2. **ε-greedy Policy**: Balance between exploration and exploitation
   - With probability ε: choose a random action (exploration)
   - With probability 1-ε: choose the action with the highest Q-value (exploitation)
3. **Bellman Equation**: Used to update Q-values based on rewards and future expected returns
   - Q(s,a) ← Q(s,a) + α[r + γ·max Q(s',a') - Q(s,a)]
   - Where:
     - α (alpha): Learning rate
     - γ (gamma): Discount factor
     - r: Reward
     - max Q(s',a'): Maximum Q-value for the next state

### Agent-Environment Interaction

**Agent-Environment Interaction**
```mermaid
sequenceDiagram
    participant agent as "QAgent"
    participant env as "Taxi-v3 Environment"
    
    agent->>env: Initialize environment
    loop For each episode
        env->>agent: Initial state s
        loop Until terminal state
            agent->>agent: Select action a using ε-greedy
            agent->>env: Take action a
            env->>agent: Return reward r, next state s'
            agent->>agent: Update Q-table
            Note over agent: Q(s,a) ← Q(s,a) + α[r + γ·max Q(s',a') - Q(s,a)]
            agent->>agent: s ← s'
        end
    end
    agent->>agent: Return learned Q-table
```

## Random Agent Baseline

A `RandomAgent` class is implemented as a baseline to compare performance. This agent selects actions randomly regardless of the state.

```python
class RandomAgent:
    def __init__(self, env):
        self.env = env

    def get_action(self, state) -> int:
        # The state is not used - the agent acts randomly
        return self.env.action_space.sample()
```

The baseline evaluation showed:
- Average steps to complete ride: ~2400
- Average penalties per ride: ~777

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:79-100](), [01_taxi/notebooks/01_random_agent_baseline.ipynb:227-251]()

## Performance Evaluation

The implementation includes metrics to evaluate agent performance:

| Metric | Description | Interpretation |
|--------|-------------|----------------|
| Timesteps per episode | Number of steps needed to complete the task | Lower is better |
| Penalties per episode | Number of invalid actions | Lower is better |
| Success rate | Percentage of episodes completed successfully | Higher is better |

Performance is evaluated over multiple runs to account for variance in stochastic environments.

Sources: [01_taxi/notebooks/01_random_agent_baseline.ipynb:141-162](), [01_taxi/notebooks/01_random_agent_baseline.ipynb:246-251]()

## Hyperparameter Analysis

The implementation includes analysis of how hyperparameters affect learning performance.

**Hyperparameter Analysis Structure**
```mermaid
graph TD
    alpha["Learning Rate (α)"] --> performance["Agent Performance"]
    gamma["Discount Factor (γ)"] --> performance
    epsilon["Exploration Rate (ε)"] --> performance
    
    performance --> metric1["Average Timesteps per Episode"]
    performance --> metric2["Average Penalties per Episode"]
    performance --> metric3["Success Rate"]
    
    method1["Grid Search"] --> result1["Optimal Parameters"]
    method2["Multiple Training Runs"] --> result2["Performance Variance"]
```

### Key Hyperparameters

| Hyperparameter | Description | Typical Values |
|----------------|-------------|----------------|
| Learning Rate (α) | Controls how much new information overrides old information | 0.1 to 0.4 |
| Discount Factor (γ) | Determines the importance of future rewards | 0.8 to 0.99 |
| Exploration Rate (ε) | Controls the exploration-exploitation tradeoff | 0.1 to 1.0 (often decaying) |

The notebook `03_q_agent_hyperparameters_analysis.ipynb` demonstrates how to systematically analyze these hyperparameters and their impact on learning performance.

### Training Interface

The training interface allows running experiments with different hyperparameter settings. This facilitates systematic analysis to find optimal parameter combinations.

1. **Learning Rate (α)**:
   - Too high: Unstable learning, may not converge
   - Too low: Slow learning

2. **Discount Factor (γ)**:
   - Low values: Focus on immediate rewards
   - High values: Focus on long-term rewards

3. **Exploration Rate (ε)**:
   - High values: More exploration
   - Low values: More exploitation
   - Common approach: Start high and decay over time

## Conclusion

The Taxi environment with Q-learning implementation serves as a foundational example for understanding reinforcement learning basics. This module demonstrates:

1. How to interface with an OpenAI Gym environment
2. Implementation of tabular Q-learning
3. The exploration-exploitation tradeoff
4. Hyperparameter tuning
5. Performance evaluation and comparison against a baseline

In the next module ([Mountain Car Environment (SARSA)](#3)), these concepts are extended to the SARSA algorithm in a continuous state space environment.

Sources: [01_taxi/README.md:19-25]()

---

