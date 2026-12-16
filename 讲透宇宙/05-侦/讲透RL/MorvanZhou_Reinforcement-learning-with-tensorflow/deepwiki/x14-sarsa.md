<!-- source: DeepWiki mcp.deepwiki.com · repo MorvanZhou/Reinforcement-learning-with-tensorflow · extra page SARSA(λ) · fetched 2026-11-13 -->

# SARSA(λ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [contents/3_Sarsa_maze/maze_env.py](contents/3_Sarsa_maze/maze_env.py)
- [contents/4_Sarsa_lambda_maze/RL_brain.py](contents/4_Sarsa_lambda_maze/RL_brain.py)
- [contents/4_Sarsa_lambda_maze/maze_env.py](contents/4_Sarsa_lambda_maze/maze_env.py)

</details>



## Purpose and Scope

This document explains SARSA(λ) (SARSA Lambda), an extension of the SARSA algorithm that incorporates eligibility traces to improve learning efficiency. For information about the basic SARSA algorithm without eligibility traces, see [SARSA](#2.1.2).

## Introduction to SARSA(λ)

SARSA(λ) enhances the standard SARSA algorithm by adding eligibility traces, which help propagate rewards more efficiently through previously visited state-action pairs. This mechanism allows the agent to learn from past experiences, not just the most recent transition.

The "λ" (lambda) parameter controls the decay rate of the eligibility traces, determining how far back in time credit for rewards should be assigned.

```mermaid
graph LR
    SARSA["SARSA Algorithm"] --> SARSALambda["SARSA(λ) Algorithm"]
    Traces["Eligibility Traces"] --> SARSALambda
    SARSALambda -- "λ=0" --> SARSA
    SARSALambda -- "λ=1" --> MonteCarlo["Monte Carlo-like behavior"]
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:49-93]()

## Eligibility Traces Concept

Eligibility traces serve as a temporary record of recently visited state-action pairs and their eligibility for learning updates. When a reward is received, all state-action pairs with non-zero eligibility traces receive updates, with the magnitude proportional to their trace values.

Two main approaches for handling traces exist in SARSA(λ):

1. **Accumulating traces** - Increments traces for visited state-action pairs
2. **Replacing traces** - Sets traces to 1 for the current state-action pair, resetting others to 0

```mermaid
graph TD
    subgraph "Eligibility Trace Types"
        Accumulating["Accumulating Traces<br/>Method 1"] --> |"e(s,a) += 1"| Update
        Replacing["Replacing Traces<br/>Method 2"] --> |"e(s,:) = 0<br/>e(s,a) = 1"| Update
    end
    
    Update["Update Q-table<br/>Q += α * δ * e"] --> Decay["Decay Traces<br/>e *= γλ"]
    
    subgraph "Effects of λ Parameter"
        Lambda0["λ = 0<br/>(Only current state)"] 
        Lambda05["λ = 0.5<br/>(Medium look-back)"]
        Lambda1["λ = 1<br/>(Long credit assignment)"]
    end
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:79-93]()

## Implementation Details

In the repository, SARSA(λ) is implemented in the `SarsaLambdaTable` class, which inherits from the base `RL` class.

### Class Structure

```mermaid
classDiagram
    class RL {
        +actions
        +lr (learning rate)
        +gamma (reward decay)
        +epsilon (exploration rate)
        +q_table
        +check_state_exist(state)
        +choose_action(observation)
        +learn(*args)
    }
    
    class SarsaLambdaTable {
        +lambda_ (trace decay)
        +eligibility_trace
        +check_state_exist(state)
        +learn(s, a, r, s_, a_)
    }
    
    RL <|-- SarsaLambdaTable
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:12-94]()

### Key Components

The `SarsaLambdaTable` class has the following key components:

1. **Initialization**: Sets up the eligibility trace table with the same structure as the Q-table
   ```python
   self.lambda_ = trace_decay
   self.eligibility_trace = self.q_table.copy()
   ```

2. **State checking**: Ensures that both Q-table and eligibility trace are updated when new states are encountered

3. **Learning method**: Implements the SARSA(λ) update rule

### The Learning Process

The `learn` method in `SarsaLambdaTable` implements the core SARSA(λ) algorithm:

1. Calculate the TD error: `error = q_target - q_predict`
2. Update the eligibility trace for the current state-action pair
3. Update all Q-values based on the TD error and eligibility traces
4. Decay all eligibility traces by `gamma * lambda_`

```mermaid
flowchart TD
    A["Start: learn(s, a, r, s_, a_)"] --> B["Check if s_ exists in tables"]
    B --> C["Calculate TD error:<br/>δ = r + γ·Q(s_,a_) - Q(s,a)"]
    C --> D["Update eligibility trace for (s,a)"]
    D --> E["Update Q-table:<br/>Q += α·δ·e"]
    E --> F["Decay all traces:<br/>e *= γλ"]
    F --> G["End"]
    
    subgraph "Trace Update Methods"
        D1["Method 1 (Accumulating):<br/>e(s,a) += 1"]
        D2["Method 2 (Replacing):<br/>e(s,:) = 0<br/>e(s,a) = 1"]
    end
    
    D --> D1
    D --> D2
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:71-93]()

## Trace Update Methods

The implementation provides two methods for updating eligibility traces:

1. **Method 1 (Accumulating Traces)**:
   ```python
   self.eligibility_trace.loc[s, a] += 1
   ```
   This increments the trace value for the visited state-action pair, potentially allowing it to exceed 1.

2. **Method 2 (Replacing Traces)**:
   ```python
   self.eligibility_trace.loc[s, :] *= 0
   self.eligibility_trace.loc[s, a] = 1
   ```
   This sets the trace to 1 for the current action in the state and zeros out traces for other actions in the same state.

The implementation uses Method 2 by default (Method 1 is commented out).

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:80-87]()

## SARSA(λ) in the Maze Environment

SARSA(λ) is applied to the same maze environment used for the basic SARSA algorithm. The environment is a 4×4 grid with:
- A red rectangle representing the agent
- Black rectangles representing "hells" (reward = -1)
- A yellow circle representing "paradise" (reward = +1)
- All other states providing a reward of 0

```mermaid
graph TD
    subgraph "Maze Environment Interaction"
        Agent["Agent<br/>(SarsaLambdaTable)"] --> |"Choose action"| Env["Maze Environment"]
        Env --> |"s_, r, done"| Agent
        Agent --> |"Update Q-table<br/>and traces"| Agent
    end
    
    subgraph "4x4 Maze Layout"
        Start["Start (0,0)"] --- |"Path"| Goal["Goal (2,2)"]
        Obstacle1["Obstacle (2,1)"] 
        Obstacle2["Obstacle (1,2)"]
    end
```

Sources: [contents/4_Sarsa_lambda_maze/maze_env.py:1-136]()

## Advantages of SARSA(λ)

SARSA(λ) offers several advantages over standard SARSA:

1. **Faster learning**: By updating multiple state-action pairs per step, learning can be more efficient
2. **Bridging temporal gaps**: Helps propagate rewards through long sequences of actions
3. **Parameter flexibility**: Adjusting λ allows for a spectrum between TD learning (λ=0) and Monte Carlo methods (λ=1)

## Implementation Notes

- Both the Q-table and eligibility trace table are implemented using pandas DataFrames
- States are stored as indices in these tables
- The implementation checks for state existence before each update
- The algorithm follows the on-policy SARSA approach, selecting the next action a_ before learning

## Key Parameters

| Parameter | Description | Location in Code |
|-----------|-------------|------------------|
| learning_rate | Step size for Q-value updates | Constructor parameter (default: 0.01) |
| reward_decay (gamma) | Discount factor for future rewards | Constructor parameter (default: 0.9) |
| e_greedy (epsilon) | Exploration-exploitation balance | Constructor parameter (default: 0.9) |
| trace_decay (lambda) | Decay rate for eligibility traces | Constructor parameter (default: 0.9) |

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:51-56]()

## Data Flow in SARSA(λ)

```mermaid
sequenceDiagram
    participant Agent as "SarsaLambdaTable Agent"
    participant Environment as "Maze Environment"
    participant QTable as "Q-Table"
    participant ETrace as "Eligibility Trace"
    
    Agent->>Environment: Choose action a in state s
    Environment->>Agent: Return next state s_, reward r
    Agent->>Agent: Choose next action a_ for s_
    Agent->>QTable: Get Q(s,a) and Q(s_,a_)
    Agent->>Agent: Calculate TD error
    Agent->>ETrace: Update trace for (s,a)
    Agent->>QTable: Update all Q-values based on traces
    Agent->>ETrace: Decay all traces by γλ
    Agent->>Agent: s = s_, a = a_
```

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:71-93]()

## Relationship to Other Algorithms

SARSA(λ) sits within a family of temporal difference learning algorithms, with connections to both Q-Learning and standard SARSA. The λ parameter provides a spectrum of learning approaches:

- When λ = 0: Equivalent to standard SARSA (one-step updates)
- When λ = 1: Approaches Monte Carlo methods (full episode credit assignment)
- Intermediate λ values: Balance between immediate and long-term credit assignment

Sources: [contents/4_Sarsa_lambda_maze/RL_brain.py:49-93]()

---

