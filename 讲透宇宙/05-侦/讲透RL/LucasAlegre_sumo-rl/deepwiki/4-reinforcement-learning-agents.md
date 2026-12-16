<!-- source: DeepWiki mcp.deepwiki.com · repo LucasAlegre/sumo-rl · page 4 Reinforcement Learning Agents · fetched 2026-11-13 -->

# Reinforcement Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sumo_rl/agents/__init__.py](sumo_rl/agents/__init__.py)
- [sumo_rl/agents/ql_agent.py](sumo_rl/agents/ql_agent.py)
- [sumo_rl/exploration/epsilon_greedy.py](sumo_rl/exploration/epsilon_greedy.py)

</details>



This page provides an overview of the reinforcement learning (RL) agent implementations available in SUMO-RL. It covers built-in agent implementations and integration with external RL libraries. For information about how agents interface with the environment, see [RL Frameworks Integration](#3).

## Overview

SUMO-RL supports a variety of RL approaches for traffic signal control, ranging from classic tabular methods to modern deep reinforcement learning.

1.  **Built-in Agents**: Lightweight implementations of Q-Learning and SARSA included in the repository.
2.  **External Library Integration**: Compatibility with Stable-Baselines3 (SB3) and Ray RLlib for advanced algorithms like PPO and DQN.
3.  **Multi-Agent Support**: Integration with PettingZoo for decentralized control of large traffic networks.

### Agent Architecture Diagram

```mermaid
graph TD
    subgraph "SUMO-RL Agents"
        Built["Built-in Agents"]
        Ext["External Library Agents"]
        
        Built --> QL["QLAgent"]
        Built --> SARSA["SARSA-Lambda"]
        Ext --> SB3["Stable-Baselines3"]
        Ext --> RLLib["Ray RLLib"]
        
        SB3 --> DQN["DQN"]
        SB3 --> PPO["PPO"]
    end
    
    subgraph "Agent Components"
        Exp["Exploration Strategies"]
        Exp --> EpsGreedy["EpsilonGreedy"]
    end
    
    QL -.- EpsGreedy
    SARSA -.- EpsGreedy
```
Sources: [sumo_rl/agents/ql_agent.py:1-6](), [sumo_rl/exploration/epsilon_greedy.py:6-7](), [sumo_rl/agents/__init__.py:1-4]()

## Comparison of Agent Types

| Agent Type | Algorithm | State Representation | Policy Representation | Exploration | Suitable For |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **QLAgent** | Q-Learning | Discrete | Q-Table | Epsilon-Greedy | Small state spaces |
| **SARSA-Lambda** | True Online SARSA(λ) | Continuous (Fourier) | Linear function | Epsilon-Greedy | Continuous state spaces |
| **DQN** | Deep Q-Network | Continuous | Neural Network | Epsilon-Greedy | Complex single-agent |
| **PPO** | Proximal Policy Opt. | Continuous | Neural Network | Stochastic | Large-scale multi-agent |

Sources: [sumo_rl/agents/ql_agent.py:9-18](), [sumo_rl/exploration/epsilon_greedy.py:9-14]()

## Built-in Agents

### Q-Learning Agent
The `QLAgent` class provides a tabular implementation of the Q-Learning algorithm. It is primarily used for experiments where the state space can be discretized (e.g., using `env.encode()`).

- **Core Logic**: Uses the Bellman equation to update a dictionary-based Q-table [sumo_rl/agents/ql_agent.py:17]().
- **Action Selection**: Delegated to an exploration strategy, typically `EpsilonGreedy` [sumo_rl/agents/ql_agent.py:23]().
- **Learning**: Updates are performed in the `learn()` method after each environment step [sumo_rl/agents/ql_agent.py:26-37]().

For details, see [Q-Learning Agent](#4.1).

### SARSA Agent
SUMO-RL supports `TrueOnlineSarsaLambda`, an on-policy algorithm that uses eligibility traces to bridge the gap between TD(0) and Monte Carlo methods. This agent is often paired with Fourier basis functions to handle continuous traffic observations.

For details, see [SARSA Agent](#4.2).

## Deep Learning Agents

For complex traffic scenarios where tabular methods fail to scale, SUMO-RL integrates with deep learning frameworks.

### Stable-Baselines3 (SB3)
SB3 is commonly used for single-agent scenarios (e.g., a single large intersection). The `SumoEnvironment` is fully compatible with SB3's `DQN`, `PPO`, and `A2C` implementations.

### Ray RLlib
For multi-agent traffic signal control (MARL), SUMO-RL leverages the PettingZoo interface to work with Ray RLlib. This allows for training decentralized policies where each traffic signal is an independent agent sharing a common neural network.

For details, see [Deep Learning Agents](#4.3).

## Exploration Strategies

The repository includes a dedicated exploration module to decouple action selection logic from the learning algorithms.

### Epsilon-Greedy
The `EpsilonGreedy` class [sumo_rl/exploration/epsilon_greedy.py:6]() manages the trade-off between exploration (choosing a random action) and exploitation (choosing the best known action).

- **Decay**: Epsilon is decayed after every call to `choose()` [sumo_rl/exploration/epsilon_greedy.py:23]().
- **Parameters**: Configurable via `initial_epsilon`, `min_epsilon`, and `decay` [sumo_rl/exploration/epsilon_greedy.py:9-14]().

```mermaid
classDiagram
    class QLAgent {
        +dict q_table
        +float alpha
        +float gamma
        +act()
        +learn(next_state, reward)
    }
    class EpsilonGreedy {
        +float epsilon
        +float decay
        +choose(q_table, state, action_space)
    }
    QLAgent --> EpsilonGreedy : exploration_strategy
```
Sources: [sumo_rl/agents/ql_agent.py:9-18](), [sumo_rl/exploration/epsilon_greedy.py:16-25]()

## Agent Selection Guidelines

1.  **Small Intersections**: Use `QLAgent` for simplicity and low computational overhead.
2.  **Continuous States**: Use SARSA-Lambda with linear function approximation.
3.  **Complex Topologies**: Use `DQN` or `PPO` from Stable-Baselines3.
4.  **Multi-Intersection Grids**: Use `ParallelPettingZooEnv` with `PPO` for decentralized coordination.

Sources: [sumo_rl/agents/ql_agent.py:6-7](), [sumo_rl/exploration/epsilon_greedy.py:1-4]()

---

