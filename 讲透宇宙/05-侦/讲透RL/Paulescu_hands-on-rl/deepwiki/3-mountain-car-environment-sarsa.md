<!-- source: DeepWiki mcp.deepwiki.com · repo Paulescu/hands-on-rl · page 3 Mountain Car Environment (SARSA) · fetched 2026-12-07 -->

# Mountain Car Environment (SARSA)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [02_mountain_car/README.md](02_mountain_car/README.md)
- [02_mountain_car/notebooks/00_environment.ipynb](02_mountain_car/notebooks/00_environment.ipynb)
- [02_mountain_car/notebooks/01_random_agent_baseline.ipynb](02_mountain_car/notebooks/01_random_agent_baseline.ipynb)
- [02_mountain_car/src/base_agent.py](02_mountain_car/src/base_agent.py)
- [02_mountain_car/src/config.py](02_mountain_car/src/config.py)
- [02_mountain_car/src/viz.py](02_mountain_car/src/viz.py)

</details>



This document describes the implementation of the SARSA (State-Action-Reward-State-Action) reinforcement learning algorithm to solve the MountainCar-v0 environment. This is the second environment in the hands-on reinforcement learning course progression, building upon the Q-learning concepts from the Taxi environment while introducing a more complex environment and a new on-policy learning algorithm.

## Environment Overview

The Mountain Car environment presents a challenging reinforcement learning problem where a car must climb a steep hill. The car's engine is not powerful enough to climb the hill directly from a standstill, requiring the agent to learn a policy that builds momentum by moving back and forth.

```mermaid
graph TD
    subgraph "MountainCar-v0 Environment"
        A["Initial Position"] --> B["Car on Hill"]
        B -- "Build Momentum" --> C["Swing Back and Forth"]
        C --> D["Reach Goal Position"]
        
        subgraph "State Space"
            E["Position: -1.2 to 0.6"]
            F["Velocity: -0.07 to 0.07"]
        end
        
        subgraph "Action Space"
            G["0: Accelerate Left"]
            H["1: Do Nothing"]
            I["2: Accelerate Right"]
        end
    end
```

Sources: [02_mountain_car/notebooks/00_environment.ipynb](), [02_mountain_car/src/viz.py:13-50]()

### Environment Characteristics

- **State Space**: Continuous 2D state represented by position (-1.2 to 0.6) and velocity (-0.07 to 0.07)
- **Action Space**: Discrete with 3 possible actions (accelerate left, do nothing, accelerate right)
- **Reward Structure**: -1 for each time step until the goal is reached
- **Goal**: Reach the position 0.5 (top of the hill)
- **Default Episode Limit**: 200 steps (extended to 1000 in the implementation)

## SARSA Algorithm

SARSA is an on-policy reinforcement learning algorithm that learns from actual experiences using the following update rule:

Q(s, a) ← Q(s, a) + α[r + γQ(s', a') - Q(s, a)]

Where:
- Q(s, a) is the value of taking action a in state s
- α is the learning rate
- r is the reward
- γ is the discount factor
- s' is the next state
- a' is the next action chosen according to the current policy

```mermaid
flowchart TD
    A["Observe State s"] --> B["Choose Action a\n(Based on Q-values)"]
    B --> C["Execute Action a"]
    C --> D["Observe Reward r\nand Next State s'"]
    D --> E["Choose Next Action a'\n(Based on Q-values)"]
    E --> F["Update Q-value:\nQ(s,a) ← Q(s,a) + α[r + γQ(s',a') - Q(s,a)]"]
    F --> G["s ← s', a ← a'"]
    G --> B
```

Sources: [02_mountain_car/README.md:1-9]()

### Difference from Q-Learning

Unlike Q-learning (used in the Taxi environment), SARSA is an on-policy algorithm that learns from the actions actually taken by the agent rather than assuming optimal future actions. This makes SARSA more conservative in stochastic environments but potentially slower to converge.

## Implementation

The implementation uses a discretized state space to make the continuous MountainCar environment suitable for tabular learning methods.

```mermaid
graph TD
    subgraph "System Components"
        BC["BaseAgent Abstract Class"] --> |"Inherits"| SA["SARSA Agent"]
        BC --> |"Inherits"| RA["Random Agent"]
        
        subgraph "Training & Evaluation"
            TL["Training Loop"]
            EV["Evaluation Function"]
        end
        
        subgraph "Visualization"
            PP["Policy Plotting"]
            VID["Video Rendering"]
        end
        
        SA --> TL
        RA --> EV
        SA --> EV
        SA --> PP
        SA --> VID
    end
```

Sources: [02_mountain_car/src/base_agent.py:1-31](), [02_mountain_car/notebooks/01_random_agent_baseline.ipynb:81-90]()

### Key Components

1. **BaseAgent**: Abstract base class defining the interface for all agents
2. **RandomAgent**: Implementation of an agent that selects actions randomly
3. **SarsaAgent**: Implementation of the SARSA algorithm
4. **Training Loop**: Handles episode execution, learning, and statistics collection
5. **Evaluation Function**: Assesses agent performance across multiple episodes
6. **Visualization Tools**: For policy visualization and agent demonstration

### State Discretization

Since the MountainCar environment has a continuous state space but we're using a tabular method, the state is discretized into bins:

```mermaid
flowchart TD
    A["Continuous State\n(Position, Velocity)"] --> B["Apply Discretization"]
    B --> C["Discretized State\n(Position Bin, Velocity Bin)"]
    C --> D["Index into Q-table"]
```

Sources: [02_mountain_car/notebooks/00_environment.ipynb:15-25]()

## Evaluation and Results

The SARSA agent is evaluated against a random agent baseline to demonstrate learning effectiveness.

### Random Agent Baseline

The random agent performs poorly, typically failing to reach the goal within the episode limit:

| Metric | Value |
|--------|-------|
| Success Rate | 0% |
| Average Reward | -1000 (with 1000 step limit) |
| Maximum Position | Varies, typically below 0.5 |

Sources: [02_mountain_car/notebooks/01_random_agent_baseline.ipynb:98-118]()

### SARSA Agent Performance

The SARSA agent demonstrates the ability to learn an effective policy:

| Metric | Value |
|--------|-------|
| Success Rate | ~90% after training |
| Average Reward | Varies based on training duration |
| Average Steps to Goal | Typically 150-300 |

## Visualization Tools

The repository provides tools for visualizing the agent's performance and learned policy:

1. **Policy Visualization**: Shows which action the agent would take for each state
2. **Video Rendering**: Displays the agent's performance in the environment

These tools help understand how the agent behaves and whether it has learned effective strategies.

Sources: [02_mountain_car/src/viz.py:13-82]()

## Position in the Course Progression

This implementation is part of a progressive learning path in reinforcement learning:

```mermaid
graph LR
    A["01_taxi: Q-Learning\n(Tabular, Discrete Environment)"] --> B["02_mountain_car: SARSA\n(Tabular with Discretization)"]
    B --> C["03_cart_pole: Deep Q-Network\n(Function Approximation)"]
    C --> D["04_lunar_lander: Policy Gradient\n(Policy-Based Learning)"]
```

Sources: [02_mountain_car/README.md:6-8]()

The Mountain Car with SARSA represents an intermediate step in complexity, introducing:

1. A continuous state space that requires discretization
2. The concept of building momentum to achieve goals
3. On-policy learning versus the off-policy Q-learning from the previous environment

For more information about the SARSA agent implementation specifics, see [SARSA Agent Implementation](#3.1).

---

