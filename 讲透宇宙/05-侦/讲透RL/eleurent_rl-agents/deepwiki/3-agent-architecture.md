<!-- source: DeepWiki mcp.deepwiki.com · repo eleurent/rl-agents · page 3 Agent Architecture · fetched 2026-12-07 -->

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/common/abstract.py](rl_agents/agents/common/abstract.py)
- [rl_agents/agents/common/exploration/abstract.py](rl_agents/agents/common/exploration/abstract.py)
- [rl_agents/agents/common/exploration/boltzmann.py](rl_agents/agents/common/exploration/boltzmann.py)
- [rl_agents/agents/common/exploration/epsilon_greedy.py](rl_agents/agents/common/exploration/epsilon_greedy.py)
- [rl_agents/agents/common/exploration/greedy.py](rl_agents/agents/common/exploration/greedy.py)
- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/agents/common/memory.py](rl_agents/agents/common/memory.py)
- [rl_agents/agents/common/seeding.py](rl_agents/agents/common/seeding.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [setup.py](setup.py)

</details>



The `rl-agents` library employs a modular, object-oriented architecture designed to decouple agent logic from environment interaction and configuration management. All agents follow a consistent interface, allowing them to be swapped seamlessly in experiments.

## Core Hierarchy

The foundation of every agent is the `AbstractAgent` class, which defines the lifecycle of an agent within an environment. Most agents also inherit from `Configurable`, enabling them to manage complex hyperparameter sets via JSON.

### Agent Lifecycle Interface
Agents interact with the environment through a standardized set of methods:
*   `act(state)`: Selects a single action based on the current observation [rl_agents/agents/common/abstract.py:30-37]().
*   `plan(state)`: Returns a sequence of actions, primarily used by planning-based agents [rl_agents/agents/common/abstract.py:39-46]().
*   `record(state, action, reward, next_state, done, info)`: Provides the agent with experience to update its internal models or memory [rl_agents/agents/common/abstract.py:17-27]().
*   `reset()`: Restores the agent to its initial state [rl_agents/agents/common/abstract.py:49-53]().
*   `save(filename)` / `load(filename)`: Handles persistence of model weights or internal state [rl_agents/agents/common/abstract.py:65-78]().

### Configuration and Serialization
The `Configurable` base class [rl_agents/configuration.py:5-11]() provides a recursive update mechanism (`rec_update`) that merges user-provided JSON configs with a class-specific `default_config()`. This allows for concise configuration files that only specify overrides. The `Serializable` class and `serialize()` utility [rl_agents/configuration.py:54-103]() ensure that the agent's state and parameters can be dumped to disk for reproducibility.

### Code Entity Relationship
The following diagram maps the logical concepts of the agent lifecycle to the specific code entities that implement them.

**Diagram: Agent Interface Mapping**
```mermaid
graph TD
    subgraph "Agent Interface [rl_agents/agents/common/abstract.py]"
        AA["AbstractAgent (Class)"]
        AA -->|"Decision Making"| ACT["act(state)"]
        AA -->|"Trajectory Planning"| PLAN["plan(state)"]
        AA -->|"Learning/Memory"| REC["record(...)"]
        AA -->|"Persistence"| SAVE["save(file)"]
    end

    subgraph "Configuration System [rl_agents/configuration.py]"
        CONF["Configurable (Class)"]
        SER["Serializable (Class)"]
        AA -- "Inherits" --> CONF
        CONF -->|"Merges Defaults"| DEF["default_config()"]
        CONF -->|"Recursive Update"| RU["rec_update(d, u)"]
    end

    subgraph "Factory System [rl_agents/agents/common/factory.py]"
        AF["agent_factory(env, config)"]
        LA["load_agent(path, env)"]
        AF -.->|"Instantiates"| AA
    end
```
**Sources:** [rl_agents/agents/common/abstract.py:6-101](), [rl_agents/configuration.py:5-103](), [rl_agents/agents/common/factory.py:12-41]().

---

## Common Components

Agents share several utility subsystems to handle exploration, experience storage, and model instantiation.

### Exploration Policies
Stochastic agents or value-based agents use an `exploration_factory` to instantiate policies that manage the exploration-exploitation trade-off [rl_agents/agents/common/exploration/abstract.py:45-64](). Supported methods include:
*   `EpsilonGreedy`: Decays exploration probability over time [rl_agents/agents/common/exploration/epsilon_greedy.py:7-58]().
*   `Boltzmann`: Samples actions based on a softmax distribution of values [rl_agents/agents/common/exploration/boltzmann.py:7-35]().
*   `Greedy`: Always selects the action with the highest estimated value [rl_agents/agents/common/exploration/greedy.py:7-28]().

### Replay Memory
The `ReplayMemory` class [rl_agents/agents/common/memory.py:9-18]() provides a circular buffer for storing `Transition` tuples. It supports **n-step returns**, where multiple transitions are collapsed into a single tuple with discounted rewards to improve credit assignment [rl_agents/agents/common/memory.py:47-77]().

### Model Factory
For Deep RL agents (like DQN), a `model_factory` (documented in [Common Agent Utilities](#3.1)) dynamically creates PyTorch neural networks based on configuration strings (e.g., `"MLP"`, `"DuelingNetwork"`, or `"EgoAttentionNetwork"`).

**Diagram: Common Subsystem Integration**
```mermaid
graph LR
    subgraph "Agent Logic"
        AGENT["DQNAgent / FTQAgent"]
    end

    subgraph "Exploration [rl_agents/agents/common/exploration/]"
        EF["exploration_factory"]
        EF --> EG["EpsilonGreedy"]
        EF --> BZ["Boltzmann"]
    end

    subgraph "Memory [rl_agents/agents/common/memory.py]"
        RM["ReplayMemory"]
        RM --> COLL["collapse_n_steps()"]
    end

    AGENT -->|"Uses for act()"| EF
    AGENT -->|"Uses for record()"| RM
```
**Sources:** [rl_agents/agents/common/exploration/abstract.py:45-64](), [rl_agents/agents/common/memory.py:9-77]().

---

## Agent Families

The architecture is extended into specialized families of algorithms:

*   **Simple & Baseline Agents**: Includes `RandomUniformAgent` and `OpenLoopAgent` for debugging and performance baselines. For details, see [Simple & Baseline Agents](#3.2).
*   **Planning Agents**: Agents that use a model of the environment to look ahead, including MCTS, Value Iteration, and the Cross-Entropy Method. For details, see [Planning Agents](#4).
*   **Value-Based Deep RL**: Implementations of DQN, Fitted Q-Iteration (FTQ), and Budgeted FTQ. For details, see [Value-Based Deep RL Agents](#5).
*   **Robust & Safe Planning**: Agents designed to handle model uncertainty and safety constraints. For details, see [Robust & Safe Planning Agents](#6).

For a detailed breakdown of the shared utilities (models, optimizers, and seeding), see [Common Agent Utilities](#3.1).

---

