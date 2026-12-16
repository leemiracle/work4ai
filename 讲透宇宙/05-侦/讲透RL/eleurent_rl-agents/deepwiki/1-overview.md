<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/__init__.py](rl_agents/__init__.py)
- [rl_agents/agents/__init__.py](rl_agents/agents/__init__.py)
- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [rl_agents/trainer/__init__.py](rl_agents/trainer/__init__.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)
- [setup.py](setup.py)

</details>



`rl-agents` is a computational framework designed for implementing, training, and benchmarking a diverse set of Reinforcement Learning (RL) agents. It provides a unified interface for planning-based methods (e.g., MCTS, Value Iteration), value-based deep RL (e.g., DQN, Fitted-Q), and robust control strategies [README.md:1-28]().

The library is built to work seamlessly with `gymnasium` (formerly `gym`) environments and emphasizes reproducibility through a structured JSON-based configuration system [README.md:70-106]().

## Design Philosophy

The core design of `rl-agents` revolves around three pillars:
1.  **Standardized Interaction**: All agents follow a consistent lifecycle: `act(state)`, `step(action)`, and `record(state, action, reward, next_state, done, info)` [README.md:71-75]().
2.  **Compositional Configuration**: Agents and environments are defined via JSON. The `Configurable` base class allows for recursive updates and default value management [rl_agents/configuration.py:5-30]().
3.  **Extensibility**: New algorithms can be integrated by subclassing `AbstractAgent` and registering the class path in the configuration [rl_agents/agents/common/factory.py:12-28]().

### System Architecture Overview

The following diagram illustrates how the major subsystems—Configuration, Factory, and Training—interact to initialize and run an experiment.

**Entity Interaction Diagram**
```mermaid
graph TD
    subgraph "Configuration Space (JSON)"
        [Agent_Config] --> |"__class__"| [Agent_Class_Path]
        [Env_Config] --> |"id"| [Gym_ID]
    end

    subgraph "Factory Subsystem (rl_agents/agents/common/factory.py)"
        [load_environment] --> |"gym.make()"| [Env_Instance]
        [agent_factory] --> |"importlib"| [Agent_Instance]
    end

    subgraph "Execution Subsystem (rl_agents/trainer/evaluation.py)"
        [Evaluation] --> |"loops"| [Env_Instance]
        [Evaluation] --> |"queries"| [Agent_Instance]
        [Agent_Instance] --> |"act()"| [Env_Instance]
        [Env_Instance] --> |"step()"| [Agent_Instance]
    end

    [Agent_Config] -.-> [agent_factory]
    [Env_Config] -.-> [load_environment]
```
Sources: [rl_agents/agents/common/factory.py:12-94](), [rl_agents/configuration.py:80-103](), [README.md:70-75]()

## Supported Algorithms

`rl-agents` categorizes its implementations into several families based on their theoretical foundations:

| Family | Key Algorithms | Compatibility |
| :--- | :--- | :--- |
| **Planning** | Value Iteration, MCTS (UCT), CEM, OPD, OLOP | Environments with a transition model or `to_finite_mdp()` |
| **Deep RL** | DQN (Double, Dueling), Fitted-Q (FTQ) | Standard Gym environments |
| **Robust/Safe** | Robust VI, Discrete Robust Planning (DROP), Budgeted FTQ | Environments with uncertainty models or cost constraints |

Sources: [README.md:138-185](), [rl_agents/agents/robust/robust.py:53-109]()

## Core Subsystems

### 1. Configuration & Factory
The library uses a factory pattern to instantiate objects. The `agent_factory` uses the `__class__` key in JSON to dynamically import and initialize agent classes [rl_agents/agents/common/factory.py:12-25](). The `Configurable` class ensures that any missing keys in a user-provided JSON are filled by the agent's `default_config()` [rl_agents/configuration.py:12-19]().

For details, see [Configuration System](#1.2).

### 2. Training & Evaluation
The `experiments.py` script serves as the primary entry point for running single evaluations or large-scale benchmarks [README.md:38-61](). It leverages the `Evaluation` class to manage the interaction loop, logging, and result persistence.

For details, see [Getting Started](#1.1) and [Training & Evaluation Framework](#2).

### 3. Agent Hierarchy
Every agent inherits from `AbstractAgent`. Planning agents often utilize a `planner` object (e.g., `OptimisticDeterministicPlanner`) to separate the search logic from the agent's interaction logic [rl_agents/agents/robust/robust.py:53-54]().

**Agent Class Mapping**
```mermaid
graph DT
    subgraph "rl_agents/agents/"
        [AbstractAgent] --> [AbstractDQNAgent]
        [AbstractAgent] --> [AbstractTreeSearchAgent]
        [AbstractAgent] --> [DiscreteRobustPlannerAgent]
        
        [AbstractDQNAgent] --> [DQNAgent]
        [AbstractTreeSearchAgent] --> [MCTSAgent]
    end

    subgraph "rl_agents/agents/common/factory.py"
        [agent_factory] -- "instantiates" --> [AbstractAgent]
    end
```
Sources: [rl_agents/agents/common/factory.py:12-28](), [rl_agents/agents/robust/robust.py:74-78](), [README.md:88-106]()

## Navigation
*   To install the library and run your first DQN experiment, see **[Getting Started](#1.1)**.
*   To understand how to structure complex agent configurations with inheritance, see **[Configuration System](#1.2)**.
*   For details on the experiment CLI and parallel benchmarking, see **[Training & Evaluation Framework](#2)**.

---

