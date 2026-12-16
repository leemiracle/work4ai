<!-- source: DeepWiki mcp.deepwiki.com · repo rlcode/reinforcement-learning · extra page SARSA Implementation · fetched 2026-12-07 -->

# SARSA Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [1-grid-world/1-policy-iteration/environment.py](1-grid-world/1-policy-iteration/environment.py)
- [1-grid-world/2-value-iteration/environment.py](1-grid-world/2-value-iteration/environment.py)
- [1-grid-world/3-monte-carlo/environment.py](1-grid-world/3-monte-carlo/environment.py)
- [1-grid-world/3-monte-carlo/mc_agent.py](1-grid-world/3-monte-carlo/mc_agent.py)
- [1-grid-world/4-sarsa/environment.py](1-grid-world/4-sarsa/environment.py)
- [1-grid-world/4-sarsa/sarsa_agent.py](1-grid-world/4-sarsa/sarsa_agent.py)
- [1-grid-world/5-q-learning/environment.py](1-grid-world/5-q-learning/environment.py)
- [1-grid-world/README.md](1-grid-world/README.md)

</details>



This document provides a detailed explanation of the State-Action-Reward-State-Action (SARSA) algorithm implementation for the Grid World environment. SARSA is an on-policy temporal difference (TD) reinforcement learning algorithm that learns directly from experience through interactions with the environment.

For information about other reinforcement learning methods implemented in Grid World, see [Dynamic Programming Methods](#4.1) or [Q-Learning Implementation](#4.3).

## Algorithm Overview

SARSA is named after the quintuple (S, A, R, S', A') that forms the core of its update rule. It is an on-policy control algorithm that learns the value of the policy being followed.

```mermaid
flowchart TD
    A["Initialize Q(s,a)"] --> B["Choose A from S using policy"]
    B --> C["Take action A, observe R, S'"]
    C --> D["Choose A' from S' using policy"]
    D --> E["Update Q(s,a):\nQ(s,a) ← Q(s,a) + α[R + γQ(s',a') - Q(s,a)]"]
    E --> F["S ← S', A ← A'"]
    F --> C
```

**Diagram: SARSA Algorithm Flow**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:8-22](), [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Key Components

### SARSA Agent

The `SARSAgent` class is the central component that implements the SARSA algorithm. It maintains a Q-table to store state-action values and provides methods for action selection and learning.

```mermaid
classDiagram
    class SARSAgent {
        +actions
        +learning_rate
        +discount_factor
        +epsilon
        +q_table
        +learn(state, action, reward, next_state, next_action)
        +get_action(state)
        +arg_max(state_action)
    }
```

**Diagram: SARSA Agent Structure**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:8-47]()

### Key Parameters

| Parameter | Value | Description |
|-----------|-------|-------------|
| `learning_rate` | 0.01 | Controls how much new information overrides old information |
| `discount_factor` | 0.9 | Determines the importance of future rewards |
| `epsilon` | 0.1 | Probability of exploration in the epsilon-greedy policy |

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:10-14]()

## Implementation Details

### Q-Table Structure

The Q-table is implemented as a Python `defaultdict` that maps state strings to lists of action values. For each state, there are four possible actions (up, down, left, right) with associated Q-values.

```mermaid
graph TD
    QT["Q-Table\ndefaultdict"] --> S1["State '[0,0]'"]
    QT --> S2["State '[0,1]'"]
    QT --> S3["..."]
    
    S1 --> A1["[Up, Down, Left, Right]\n[Q1, Q2, Q3, Q4]"]
    S2 --> A2["[Up, Down, Left, Right]\n[Q1, Q2, Q3, Q4]"]
```

**Diagram: Q-Table Data Structure**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:14]()

### SARSA Update Rule

The core of the algorithm is the update rule implemented in the `learn` method:

```python
current_q = self.q_table[state][action]
next_state_q = self.q_table[next_state][next_action]
new_q = (current_q + self.learning_rate *
        (reward + self.discount_factor * next_state_q - current_q))
self.q_table[state][action] = new_q
```

This implements the formula: Q(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:17-22]()

### Action Selection

The agent uses an epsilon-greedy policy to balance exploration and exploitation:

- With probability `epsilon` (0.1), the agent selects a random action (exploration)
- With probability `1-epsilon` (0.9), the agent selects the action with the highest Q-value (exploitation)

The `arg_max` method handles cases where multiple actions have the same maximum Q-value by randomly selecting one of them.

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:24-47]()

## System Interaction

The following diagram illustrates how the SARSA agent interacts with the Grid World environment:

```mermaid
sequenceDiagram
    participant Main as "Main Loop"
    participant Agent as "SARSAgent"
    participant Env as "Environment"
    
    Main->>Env: reset()
    Env-->>Main: initial state
    Main->>Agent: get_action(state)
    Agent-->>Main: action
    
    loop Until episode ends
        Main->>Env: step(action)
        Env-->>Main: next_state, reward, done
        Main->>Agent: get_action(next_state)
        Agent-->>Main: next_action
        Main->>Agent: learn(state, action, reward, next_state, next_action)
        Main->>Env: print_value_all(q_table)
        
        Note over Main: state = next_state
        Note over Main: action = next_action
        
        alt if done
            Main->>Env: break
        end
    end
```

**Diagram: SARSA System Interaction**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Grid World Environment

The Grid World is a 5x5 grid where:

- The agent (red rectangle) starts at position (0,0)
- The goal (circle) is at position (2,2) with reward +100
- Obstacles (triangles) are at positions (1,2) and (2,1) with reward -100
- All other positions have reward 0
- Episode ends when agent reaches goal or obstacle

```mermaid
graph TD
    subgraph "Grid World Environment"
        pos00["[0,0]\nStart"] --- pos01["[0,1]"]
        pos01 --- pos02["[0,2]"]
        pos02 --- pos03["[0,3]"]
        pos03 --- pos04["[0,4]"]
        
        pos00 --- pos10["[1,0]"]
        pos10 --- pos20["[2,0]"]
        pos20 --- pos30["[3,0]"]
        pos30 --- pos40["[4,0]"]
        
        pos10 --- pos11["[1,1]"]
        pos11 --- pos12["[1,2]\nObstacle\n(-100)"]
        pos12 --- pos13["[1,3]"]
        pos13 --- pos14["[1,4]"]
        
        pos20 --- pos21["[2,1]\nObstacle\n(-100)"]
        pos21 --- pos22["[2,2]\nGoal\n(+100)"]
        pos22 --- pos23["[2,3]"]
        pos23 --- pos24["[2,4]"]
    end
```

**Diagram: Grid World Environment Layout**

Sources: [1-grid-world/4-sarsa/environment.py:13-43](), [1-grid-world/4-sarsa/environment.py:124-134]()

## Full Algorithm Process

1. Initialize the Q-table with zeros for all state-action pairs
2. For each episode:
   - Reset the environment and get the initial state
   - Choose action A using epsilon-greedy policy
   - Loop until the episode ends:
     - Take action A, observe reward R and next state S'
     - Choose next action A' from S' using epsilon-greedy policy
     - Update Q(S,A) using SARSA update rule
     - S ← S', A ← A'
     - Display the updated Q-values on the grid
     - If S is terminal, end episode

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Main Execution Flow

The main execution loop creates an instance of the environment and agent, then runs the SARSA algorithm for 1000 episodes:

```python
env = Env()
agent = SARSAgent(actions=list(range(env.n_actions)))

for episode in range(1000):
    state = env.reset()
    action = agent.get_action(str(state))
    
    while True:
        env.render()
        next_state, reward, done = env.step(action)
        next_action = agent.get_action(str(next_state))
        agent.learn(str(state), action, reward, str(next_state), next_action)
        
        state = next_state
        action = next_action
        
        env.print_value_all(agent.q_table)
        
        if done:
            break
```

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:49-79]()

## Difference from Other Algorithms

### SARSA vs. Q-Learning

A key distinction of SARSA compared to Q-Learning is its on-policy nature:

```mermaid
graph TD
    subgraph "SARSA (On-Policy)"
        S1["State S"] --> A1["Action A\n(ε-greedy)"]
        A1 --> R1["Reward R"]
        R1 --> S2["Next State S'"]
        S2 --> A2["Next Action A'\n(ε-greedy)"]
        A2 --> U1["Update Q(S,A)\nusing S,A,R,S',A'"]
    end
    
    subgraph "Q-Learning (Off-Policy)"
        S3["State S"] --> A3["Action A\n(ε-greedy)"]
        A3 --> R2["Reward R"]
        R2 --> S4["Next State S'"]
        S4 --> M1["max Q(S',a)"]
        M1 --> U2["Update Q(S,A)\nusing S,A,R,S',max"]
    end
```

**Diagram: SARSA vs. Q-Learning Update Process**

Sources: [1-grid-world/4-sarsa/sarsa_agent.py:17-22]()

SARSA uses the actual next action A' when updating Q-values, making it an on-policy algorithm that learns the value of the policy it follows. Q-Learning, on the other hand, uses the maximum Q-value for the next state regardless of the action actually taken, making it an off-policy algorithm.

### SARSA vs. Monte Carlo

Unlike Monte Carlo methods that wait until the end of an episode to update values, SARSA updates after each step (temporal difference learning):

- Monte Carlo: Update based on complete episode returns
- SARSA: Update based on immediate reward and estimated next state-action value

Sources: [1-grid-world/3-monte-carlo/mc_agent.py:23-34](), [1-grid-world/4-sarsa/sarsa_agent.py:17-22]()

## Conclusion

The SARSA implementation in the Grid World environment demonstrates a fundamental on-policy reinforcement learning algorithm. It uses temporal difference learning to update state-action values incrementally, balancing exploration and exploitation through an epsilon-greedy policy. This implementation serves as a foundation for understanding more complex reinforcement learning algorithms.

---

