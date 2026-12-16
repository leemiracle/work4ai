# Page: Overview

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

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [README.md](README.md)
- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [rl_agents/trainer/logger.py](rl_agents/trainer/logger.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)
- [scripts/experiments.py](scripts/experiments.py)
- [scripts/planners_evaluation.py](scripts/planners_evaluation.py)
- [scripts/planners_robust_evaluation.py](scripts/planners_robust_evaluation.py)
- [setup.py](setup.py)

</details>



The `rl-agents` library provides a framework for developing, training, and benchmarking reinforcement learning agents. It is designed with a heavy emphasis on configuration-driven experiments, allowing users to swap environments and agents via JSON schemas.

## Installation

The package can be installed directly from the GitHub repository:

```bash
pip install --user git+https://github.com/eleurent/rl-agents
```

The installation requires `gymnasium`, `numpy`, `pandas`, `torch`, and several visualization libraries like `pygame` and `matplotlib` [[setup.py:20-21]]().

## The experiments.py CLI

The primary entry point for running experiments is `scripts/experiments.py`. It supports two main modes: `evaluate` for single agent-environment pairs and `benchmark` for parallel execution of multiple configurations [[scripts/experiments.py:3-5]]().

### Evaluate Command
Used to train or test a specific agent on a specific environment.

```bash
python3 experiments.py evaluate <env_config> <agent_config> (--train|--test) [options]
```

**Key Options:**
- `--train` / `--test`: Set the agent's mode.
- `--episodes <count>`: Number of episodes to run (default: 5) [[scripts/experiments.py:9]]().
- `--recover`: Resume training from the latest checkpoint [[scripts/experiments.py:13]]().
- `--seed <str>`: Set the random seed for reproducibility [[scripts/experiments.py:15]]().

### Benchmark Command
Used to run a batch of experiments defined in a benchmark JSON file.

```bash
python3 experiments.py benchmark <benchmark_config> (--train|--test) [--processes <count>]
```

The benchmark command uses a `multiprocessing.Pool` to dispatch experiments across multiple CPU cores [[scripts/experiments.py:105-106]]().

**Sources:** [scripts/experiments.py:1-20](), [scripts/experiments.py:105-106](), [setup.py:20-21]()

## Configuration Schemas

The library uses a nested JSON configuration system. Objects are instantiated through factory functions that parse these JSON files.

### Environment Configuration
Environments are defined by their Gymnasium `id` and the module required to register them.

```json
{
    "id": "CartPole-v0",
    "import_module": "gym"
}
```
**Implementation:** The `load_environment` function imports the specified module and calls `gym.make(env_config['id'])` [[rl_agents/agents/common/factory.py:59-75]](). If the environment supports a `configure()` method, the JSON dictionary is passed to it [[rl_agents/agents/common/factory.py:89]]().

### Agent Configuration
Agents are defined by their Python class path and hyperparameters.

```json
{
    "__class__": "<class 'rl_agents.agents.deep_q_network.pytorch.DQNAgent'>",
    "gamma": 0.99,
    "n_steps": 1,
    "model": {
        "type": "MultiLayerPerceptron",
        "layers": [512, 512]
    }
}
```
**Implementation:** The `agent_factory` parses the `__class__` string, imports the module, and instantiates the class with the provided config [[rl_agents/agents/common/factory.py:12-25]]().

### Configuration Inheritance
Configurations can inherit from a base file using the `base_config` key. The `load_agent_config` function recursively updates the base dictionary with the child's values [[rl_agents/agents/common/factory.py:44-56]]().

**Sources:** [rl_agents/agents/common/factory.py:12-25](), [rl_agents/agents/common/factory.py:44-56](), [rl_agents/agents/common/factory.py:59-94](), [README.md:79-106]()

## System Architecture

The following diagrams illustrate the flow from the CLI to the core agent and environment entities.

### Experiment Execution Flow
This diagram shows how `experiments.py` uses factory functions to initialize the `Evaluation` orchestrator.

```mermaid
graph TD
    CLI["scripts/experiments.py"] -- "calls" --> EVAL_FUNC["evaluate()"]
    EVAL_FUNC -- "config path" --> LOAD_ENV["load_environment()"]
    EVAL_FUNC -- "config path" --> LOAD_AGENT["load_agent()"]
    
    subgraph "Factory Logic"
        LOAD_ENV -- "gym.make()" --> ENV_OBJ["gym.Env instance"]
        LOAD_AGENT -- "importlib" --> AGENT_OBJ["AbstractAgent instance"]
    end
    
    EVAL_FUNC -- "injects objects" --> EVAL_CLASS["rl_agents.trainer.evaluation.Evaluation"]
    EVAL_CLASS -- "loops" --> EPISODE["run_episode()"]
    EPISODE -- "action = agent.act(s)" --> AGENT_OBJ
    EPISODE -- "s, r = env.step(a)" --> ENV_OBJ
```
**Sources:** [scripts/experiments.py:48-82](), [rl_agents/agents/common/factory.py:12-41](), [rl_agents/agents/common/factory.py:59-94]()

### Data Flow: Agent-Environment Interaction
The interaction follows a standard RL loop, where the `Evaluation` class handles the data exchange.

```mermaid
sequenceDiagram
    participant E as Evaluation
    participant A as AbstractAgent
    participant Env as gymnasium.Env
    
    E->>Env: reset()
    Env-->>E: observation
    loop until done
        E->>A: act(observation)
        A-->>E: action
        E->>Env: step(action)
        Env-->>E: next_observation, reward, done, info
        E->>A: record(observation, action, reward, next_observation, done, info)
        Note over A: Update Replay Memory / Internal State
    end
```
**Sources:** [README.md:70-75](), [rl_agents/agents/robust/robust.py:107-108]()

## Quick-Start Example

To train a DQN agent on the CartPole environment for 200 episodes:

1. **Navigate to the scripts directory:**
   ```bash
   cd scripts
   ```
2. **Execute the evaluation script:**
   ```bash
   python3 experiments.py evaluate configs/CartPoleEnv/env.json configs/CartPoleEnv/DQNAgent.json --train --episodes=200
   ```

### Output and Monitoring
- **Metadata:** Run configurations are saved to `metadata.*.json` for reproducibility [[README.md:130]]().
- **Logs:** Messages are saved to `logging.*.log`. Use `--verbose` for debug level [[scripts/experiments.py:18]]().
- **Tensorboard:** Metrics are recorded automatically and can be viewed via `tensorboard --logdir out/` [[README.md:133-135]]().

**Sources:** [README.md:63-68](), [README.md:127-135](), [scripts/experiments.py:56-58]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/common/abstract.py](rl_agents/agents/common/abstract.py)
- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [scripts/configs/logging.json](scripts/configs/logging.json)
- [scripts/configs/verbose.json](scripts/configs/verbose.json)
- [setup.py](setup.py)

</details>



The `rl-agents` framework employs a centralized configuration system designed for reproducibility, modularity, and ease of experimentation. It relies on a dictionary-based architecture that supports recursive updates, inheritance through external JSON files, and automated serialization of agent and environment states.

## Core Configuration Classes

The system is built upon two primary base classes located in `rl_agents/configuration.py` that handle how objects store and represent their parameters.

### Configurable Class
The `Configurable` class is the backbone of all agents in the library. It manages a `self.config` dictionary and ensures that user-provided configurations are merged with sensible defaults.

*   **`default_config()`**: A class method intended to be overridden by subclasses to provide a baseline dictionary of hyperparameters [[rl_agents/configuration.py:23-29]]().
*   **`rec_update(d, u)`**: A static utility that performs a deep, recursive update of mapping `d` with values from mapping `u`. This ensures that nested dictionaries (e.g., neural network architectures or exploration schedules) are partially updated rather than overwritten [[rl_agents/configuration.py:31-44]]().
*   **Initialization**: When a `Configurable` object is instantiated, it calls `rec_update` twice: first to apply the user config over the defaults, and second to ensure the user's input dictionary is updated with the completed set of parameters [[rl_agents/configuration.py:12-18]]().

### Serializable Class
The `Serializable` class allows objects to be converted to and from dictionary representations. This is critical for saving experiment metadata and checkpointing.

*   **`to_dict()`**: Recursively traverses the object's `__dict__`, converting any `Serializable` fields into dictionaries and using `repr()` for other types [[rl_agents/configuration.py:61-69]]().
*   **`from_dict()`**: Populates an object's fields from a dictionary, supporting recursive loading for nested `Serializable` entities [[rl_agents/configuration.py:71-77]]().

### Global Serialization Utility
The `serialize(obj)` function provides a unified interface to describe any object (Agent or Environment) as a JSON-compatible dictionary [[rl_agents/configuration.py:80-103]](). It follows a priority logic:
1. Use `obj.config` if available.
2. Use `obj.to_dict()` if the object is `Serializable`.
3. Fallback to `obj.__dict__` with `repr()` applied to values.
4. Always inject a `__class__` key to facilitate reconstruction [[rl_agents/configuration.py:93-99]]().

**Sources:** [rl_agents/configuration.py:5-103](), [rl_agents/agents/common/abstract.py:6-9]()

---

## Factory Functions and Inheritance

The `rl_agents.agents.common.factory` module provides the logic for instantiating agents and environments from configuration files, including support for file-based inheritance.

### JSON Config Inheritance
The `load_agent_config` function enables modular configurations through the `base_config` key. If a configuration file contains a `"base_config": "path/to/parent.json"`, the system recursively loads the parent and updates it with the child's specific overrides [[rl_agents/agents/common/factory.py:44-56]]().

### Agent and Environment Factories
*   **`agent_factory(environment, config)`**: Dynamically imports and instantiates an agent class. The configuration must contain a `__class__` key formatted as `"module.ClassName"` [[rl_agents/agents/common/factory.py:12-27]]().
*   **`load_environment(env_config)`**: Handles `gymnasium` environment creation. It supports an `import_module` key to register custom environments before calling `gym.make` [[rl_agents/agents/common/factory.py:59-85]](). If the environment supports a `.configure()` method, it is called with the provided parameters [[rl_agents/agents/common/factory.py:88-91]]().

### Configuration Data Flow
The following diagram illustrates how a configuration file is transformed into a running Agent/Environment pair.

**Title: Configuration to Entity Flow**
```mermaid
graph TD
    subgraph "Natural Language / File Space"
        JSON["agent_config.json"]
        BASE["base_config.json"]
    end

    subgraph "Code Entity Space: rl_agents/agents/common/factory.py"
        LAC["load_agent_config()"]
        AF["agent_factory()"]
        LE["load_environment()"]
    end

    subgraph "Code Entity Space: rl_agents/configuration.py"
        REC["Configurable.rec_update()"]
    end

    JSON -- "contains path" --> BASE
    JSON -- "input" --> LAC
    BASE -- "recursive call" --> LAC
    LAC -- "merges via" --> REC
    REC -- "returns dict" --> AF
    AF -- "instantiates" --> AGENT["AbstractAgent Instance"]
    LE -- "returns" --> ENV["gym.Env Instance"]
    ENV -- "passed to" --> AGENT
```
**Sources:** [rl_agents/agents/common/factory.py:12-94](), [rl_agents/configuration.py:31-44]()

---

## Environment Utilities

The configuration system includes specialized utilities for handling environment instances during planning and preprocessing.

### Preprocessing Pipeline
The `preprocess_env` function allows wrapping or modifying an environment before it reaches the agent. It looks for specific methods on the environment (e.g., `simplify()` or `change_dynamics()`) defined in the `preprocessor_configs` list [[rl_agents/agents/common/factory.py:97-116]]().

### Safe Deepcopy
Planning agents (like MCTS) frequently need to clone the environment state to simulate future trajectories. However, standard `copy.deepcopy` often fails on environments with active renderers (viewers) or video recorders.

The `safe_deepcopy_env(obj)` function performs a deep copy while explicitly skipping problematic attributes such as `viewer`, `video_recorder`, and `_monitor`, setting them to `None` in the copy [[rl_agents/agents/common/factory.py:119-134]]().

**Title: Safe Deepcopy Mechanism**
```mermaid
graph TD
    subgraph "Entity: gym.Env"
        STATE["Internal State (Dynamics)"]
        VIEWER["viewer / video_recorder"]
    end

    subgraph "Function: safe_deepcopy_env()"
        SDE["safe_deepcopy_env()"]
        SKIP{"Is key in skip_list?"}
        COPY["copy.deepcopy()"]
    end

    STATE -- "Iterate __dict__" --> SDE
    VIEWER -- "Iterate __dict__" --> SDE
    SDE --> SKIP
    SKIP -- "No (Dynamics)" --> COPY
    SKIP -- "Yes (Viewer)" --> NULL["Set to None"]
    COPY --> NEW_ENV["Cloned Environment"]
    NULL --> NEW_ENV
```
**Sources:** [rl_agents/agents/common/factory.py:119-134]()

---

## Summary of Configuration Methods

| Function / Class | Role | File Reference |
| :--- | :--- | :--- |
| `Configurable` | Base class for merging defaults and user configs. | [rl_agents/configuration.py:5]() |
| `Serializable` | Provides `to_dict` and `from_dict` for persistence. | [rl_agents/configuration.py:54]() |
| `agent_factory` | Instantiates agents using `__class__` string. | [rl_agents/agents/common/factory.py:12]() |
| `load_agent_config` | Handles recursive JSON inheritance via `base_config`. | [rl_agents/agents/common/factory.py:44]() |
| `load_environment` | Creates and configures `gymnasium` environments. | [rl_agents/agents/common/factory.py:59]() |
| `safe_deepcopy_env` | Clones environments for planning without renderer errors. | [rl_agents/agents/common/factory.py:119]() |

**Sources:** [rl_agents/configuration.py:1-105](), [rl_agents/agents/common/factory.py:1-135]()

---

# Page: Training & Evaluation Framework

# Training & Evaluation Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/trainer/evaluation.py](rl_agents/trainer/evaluation.py)
- [rl_agents/trainer/logger.py](rl_agents/trainer/logger.py)
- [scripts/experiments.py](scripts/experiments.py)
- [scripts/planners_evaluation.py](scripts/planners_evaluation.py)
- [scripts/planners_robust_evaluation.py](scripts/planners_robust_evaluation.py)

</details>



The training and evaluation framework in `rl-agents` provides a structured environment for orchestrating interactions between agents and environments. It manages the lifecycle of experiments, including environment stepping, agent planning, performance monitoring, and result persistence.

## System Architecture

The framework bridges the gap between high-level experiment scripts and the low-level execution of reinforcement learning loops. It relies on the `Evaluation` class to handle the core logic of running episodes.

### Code Entity Mapping

The following diagram illustrates how natural language experiment concepts map to specific classes and functions within the codebase.

**Experiment Orchestration Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Experiment["Experiment / Benchmark"]
        TrainingLoop["Training Loop"]
        Persistence["Result Persistence"]
        Monitoring["Real-time Monitoring"]
    end

    subgraph "Code Entity Space"
        scripts_exp["scripts/experiments.py"]
        eval_class["rl_agents.trainer.evaluation.Evaluation"]
        writer["tensorboardX.SummaryWriter"]
        reward_view["rl_agents.trainer.graphics.RewardViewer"]
        metadata["metadata.json / data.csv"]
    end

    Experiment --> scripts_exp
    TrainingLoop --> eval_class
    Persistence --> metadata
    Monitoring --> writer
    Monitoring --> reward_view

    scripts_exp -- "instantiates" --> eval_class
    eval_class -- "uses" --> writer
    eval_class -- "writes" --> metadata
```
**Sources:** [rl_agents/trainer/evaluation.py:23-47](), [scripts/experiments.py:48-82]()

## Core Components

### The Evaluation Class
The `Evaluation` class is the central orchestrator. It is responsible for:
*   **Mode Management**: Switching between `train()` and `test()` modes [rl_agents/trainer/evaluation.py:115-138]().
*   **Episode Control**: Running single episodes via `run_episodes()` or batched execution for agents supporting parallel environments [rl_agents/trainer/evaluation.py:139-162]().
*   **Step Execution**: Calling `agent.plan()` to retrieve actions and `env.step()` to progress the simulation [rl_agents/trainer/evaluation.py:163-182]().
*   **Checkpointing**: Periodically saving agent models and tracking the "best" model based on performance [rl_agents/trainer/evaluation.py:93-99]().

For a deep dive into the `Evaluation` lifecycle and directory structures, see **[Evaluation Class](#2.1)**.

### Experiment Scripts
The framework provides several entry-point scripts for different types of analysis:
*   `experiments.py`: The primary CLI for running standard training or testing runs and benchmarks across multiple agents and environments [scripts/experiments.py:39-46]().
*   `planners_evaluation.py`: Specialized for comparing tree-search planners across different computational budgets and calculating regret [scripts/planners_evaluation.py:127-199]().
*   `planners_robust_evaluation.py`: Used for evaluating agents under model uncertainty, often comparing against an "oracle" agent [scripts/planners_robust_evaluation.py:68-146]().

For details on CLI arguments and parallel execution, see **[Experiment Scripts](#2.2)**.

### Logging and Monitoring
The framework ensures reproducibility and visibility through:
*   **Tensorboard**: Automatic logging of rewards, episode lengths, and agent-specific metrics via `SummaryWriter` [rl_agents/trainer/evaluation.py:88-90]().
*   **Metadata**: Generation of `metadata.json` files containing the full configuration of the agent and environment used in a run [rl_agents/trainer/evaluation.py:31-32]().
*   **Visualizers**: Real-time reward plotting via `RewardViewer` and agent-specific graphics dispatched through `AgentGraphics` [rl_agents/trainer/evaluation.py:100-112]().

For details on logger configuration and visualization tools, see **[Monitoring & Logging](#2.3)**.

## Framework Interaction Flow

The following diagram shows the sequence of operations during a typical evaluation run.

**Execution Sequence**
```mermaid
sequenceDiagram
    participant S as scripts/experiments.py
    participant E as Evaluation Class
    participant A as AbstractAgent
    participant Env as Environment

    S->>E: __init__(env, agent)
    E->>E: write_metadata()
    S->>E: train() or test()
    loop num_episodes
        E->>Env: reset()
        loop until terminal
            E->>A: plan(observation)
            A-->>E: actions
            E->>Env: step(action)
            Env-->>E: transition (s', r, d, info)
            E->>A: record(transition) [if training]
        end
        E->>E: save_checkpoint()
    end
```
**Sources:** [rl_agents/trainer/evaluation.py:139-162](), [rl_agents/trainer/evaluation.py:163-182](), [scripts/experiments.py:76-81]()

---

# Page: Evaluation Class

# Evaluation Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/trainer/evaluation.py](rl_agents/trainer/evaluation.py)
- [tests/agents/dqn/test_dqn_pytorch.py](tests/agents/dqn/test_dqn_pytorch.py)
- [tests/agents/tree_search/test_mcts.py](tests/agents/tree_search/test_mcts.py)
- [tests/trainer/test_evaluation.py](tests/trainer/test_evaluation.py)

</details>



The `Evaluation` class is the central orchestrator for the interaction between an agent and its environment. It manages the training and testing loops, data persistence, visualization, and parallelization of experience collection.

### Overview and Lifecycle

The `Evaluation` class [rl_agents/trainer/evaluation.py:23-33]() handles the setup of workspace directories, logging, and environment wrapping. It supports two primary modes: `train()` and `test()`.

- **Train Mode**: Sets `training=True` [rl_agents/trainer/evaluation.py:116](), allowing the agent to record transitions and update its parameters. It can run in standard serial mode or batched mode for parallel collection.
- **Test Mode**: Sets `training=False` [rl_agents/trainer/evaluation.py:129](), typically disables exploration (by calling `agent.eval()` [rl_agents/trainer/evaluation.py:133-135]()), and ensures every episode is recorded if video display is enabled [rl_agents/trainer/evaluation.py:131]().

#### Data Flow: Agent-Environment Interaction
The following diagram illustrates the flow of data during a single environment step within the `Evaluation` loop.

**Step Execution Flow**
```mermaid
graph TD
    subgraph Evaluation_Class ["Evaluation.step()"]
        A["agent.plan(observation)"] --> B["wrapped_env.step(action)"]
        B --> C["agent.record(transition)"]
        C --> D["step_callback_fn(...)"]
    end
    subgraph Environment_Space ["Environment"]
        B -.-> E["RecordVideo / RecordEpisodeStatistics"]
    end
    subgraph Agent_Space ["Agent"]
        A -.-> F["AbstractAgent.act() / plan()"]
    end
```
Sources: [rl_agents/trainer/evaluation.py:163-195](), [rl_agents/trainer/evaluation.py:79-86]()

---

### Workspace Directory Layout

`Evaluation` organizes outputs into a structured directory tree [rl_agents/trainer/evaluation.py:28-32](). By default, it uses an `out` folder with subdirectories for each run, timestamped to avoid collisions.

| Component | Path / Pattern | Description |
| :--- | :--- | :--- |
| **Root** | `out/<env_name>/<agent_name>/` | Base directory for a specific experiment configuration. |
| **Run Dir** | `run_<date>_<time>_<pid>` | Unique directory for a single execution instance. |
| **Metadata** | `metadata.<pid>.json` | Stores agent/env configurations and git versioning. |
| **Logs** | `logging.<pid>.log` | Captured stdout/stderr and framework logs. |
| **Models** | `saved_models/` | Serialized agent weights (latest and best). |
| **Tensorboard** | `run_<date>_<time>_<pid>/` | Event files for Tensorboard visualization. |

Sources: [rl_agents/trainer/evaluation.py:28-32](), [rl_agents/trainer/evaluation.py:77-78](), [rl_agents/trainer/evaluation.py:246-261]()

---

### Execution Modes

#### 1. Serial Execution (`run_episodes`)
Used for standard agents that interact with a single environment instance [rl_agents/trainer/evaluation.py:139-161](). It iterates through `num_episodes`, resetting the environment with a specific seed per episode [rl_agents/trainer/evaluation.py:143]().

#### 2. Parallel Execution (`run_batched_episodes`)
If an agent has the `batched` attribute set to `True`, `Evaluation` uses a `multiprocessing.Pool` to collect samples across multiple CPU cores [rl_agents/trainer/evaluation.py:214-228]().

- **Distribution**: The total `num_episodes` is split into chunks using `near_split` [rl_agents/trainer/evaluation.py:217]().
- **Worker Function**: The `collect_episodes` function [rl_agents/trainer/evaluation.py:333-353]() is dispatched to workers. It instantiates a local environment and agent to run a subset of episodes.
- **Synchronization**: Results (transitions) are returned to the main process and fed into the master agent via `agent.record()` [rl_agents/trainer/evaluation.py:227]().

**Parallel Collection Architecture**
```mermaid
graph TD
    subgraph Main_Process ["Main Process (Evaluation.run_batched_episodes)"]
        MP_Agent["Master Agent"]
        Pool["multiprocessing.Pool"]
    end
    subgraph Worker_Process ["Worker Process (collect_episodes)"]
        W_Env["Local Environment"]
        W_Agent["Local Agent"]
    end
    Pool -->|"dispatch(num_episodes / processes)"| W_Agent
    W_Agent -->|"transitions"| MP_Agent
    MP_Agent -->|"update_parameters()"| MP_Agent
```
Sources: [rl_agents/trainer/evaluation.py:214-228](), [rl_agents/trainer/evaluation.py:333-353]()

---

### Checkpointing Strategy

The class implements a dual-track checkpointing strategy [rl_agents/trainer/evaluation.py:284-311]():

1.  **Periodic Save**: Every `checkpoint_count` episodes (defaulting to every episode if not specified), the agent's current state is saved to `latest.tar` [rl_agents/trainer/evaluation.py:286]().
2.  **Performance-based Save**: The class maintains a filtered average of rewards. If the current episode's performance exceeds the `best_agent_stats`, the model is saved as `best.tar` [rl_agents/trainer/evaluation.py:292-296]().

The `recover` parameter in `__init__` allows resuming from these files. If `True`, it looks for the latest checkpoint; if a string, it treats it as a direct path [rl_agents/trainer/evaluation.py:97-98]().

Sources: [rl_agents/trainer/evaluation.py:57-59](), [rl_agents/trainer/evaluation.py:284-311]()

---

### Callbacks and Monitoring

`Evaluation` provides several hooks for real-time monitoring and custom logic:

- **Step Callback**: A `step_callback_fn` can be passed to the constructor [rl_agents/trainer/evaluation.py:75](). It is executed after every environment step with access to the current `episode`, `env`, `agent`, `transition`, and `writer` [rl_agents/trainer/evaluation.py:64-65]().
- **Tensorboard**: Integration via `SummaryWriter` [rl_agents/trainer/evaluation.py:88](). It automatically logs episode rewards and lengths [rl_agents/trainer/evaluation.py:281-282]().
- **RewardViewer**: A real-time heuristic plot that visualizes the distribution of rewards as training progresses [rl_agents/trainer/evaluation.py:111-112]().
- **Video Recording**: Uses `gymnasium.wrappers.RecordVideo` [rl_agents/trainer/evaluation.py:79](). In `test()` mode, the `episode_trigger` is forced to `True` to capture every rollout [rl_agents/trainer/evaluation.py:131]().

Sources: [rl_agents/trainer/evaluation.py:64-65](), [rl_agents/trainer/evaluation.py:88](), [rl_agents/trainer/evaluation.py:112](), [rl_agents/trainer/evaluation.py:131]()

---

# Page: Experiment Scripts

# Experiment Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/trainer/evaluation.py](rl_agents/trainer/evaluation.py)
- [rl_agents/trainer/logger.py](rl_agents/trainer/logger.py)
- [scripts/experiments.py](scripts/experiments.py)
- [scripts/planners_evaluation.py](scripts/planners_evaluation.py)
- [scripts/planners_robust_evaluation.py](scripts/planners_robust_evaluation.py)

</details>



The `rl-agents` framework provides a suite of scripts to orchestrate experiments, ranging from single agent-environment evaluations to large-scale planner benchmarking with computational budget sweeps. These scripts leverage the `Evaluation` class and Python's `multiprocessing` to handle parallel execution and result persistence.

## 1. General Purpose Evaluation: `experiments.py`

The `scripts/experiments.py` script is the primary entry point for running standard training and testing routines. It supports two main modes: `evaluate` for single runs and `benchmark` for batch processing across multiple configurations.

### Evaluate Mode
This mode initializes a single environment and agent based on provided JSON configuration files. It handles the lifecycle of the `Evaluation` instance, including seeding and recovery from checkpoints [scripts/experiments.py:48-82]().

### Benchmark Mode
The benchmark command allows running a cross-product of environments and agents defined in a benchmark configuration file [scripts/experiments.py:85-117]().
*   **Parallel Execution**: It utilizes `multiprocessing.Pool` to dispatch evaluations across multiple CPU cores [scripts/experiments.py:105-106]().
*   **Config Generation**: If a `base_agent` is specified with a list of `values` for a specific `key`, the script dynamically generates temporary JSON configurations to sweep parameters [scripts/experiments.py:119-144]().

### Data Flow: experiments.py
The following diagram illustrates how CLI arguments are transformed into a running evaluation.

**CLI to Evaluation Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (CLI)"
        CLI["experiments evaluate <env> <agent> --train"]
    end

    subgraph "Code Entity Space"
        MAIN["main() [scripts/experiments.py:39]"]
        EVAL_FUNC["evaluate() [scripts/experiments.py:48]"]
        LOAD_ENV["load_environment() [rl_agents/agents/common/factory.py]"]
        LOAD_AGENT["load_agent() [rl_agents/agents/common/factory.py]"]
        EVAL_CLASS["Evaluation [rl_agents/trainer/evaluation.py:23]"]
    end

    CLI --> MAIN
    MAIN --> EVAL_FUNC
    EVAL_FUNC --> LOAD_ENV
    EVAL_FUNC --> LOAD_AGENT
    LOAD_ENV --> EVAL_CLASS
    LOAD_AGENT --> EVAL_CLASS
    EVAL_CLASS -->|"evaluation.train()"| TRAIN["train() [rl_agents/trainer/evaluation.py:115]"]
```
**Sources:** [scripts/experiments.py:39-82](), [rl_agents/trainer/evaluation.py:23-115]().

---

## 2. Planner Performance Sweeps: `planners_evaluation.py`

This script is specialized for comparing tree-search and dynamic programming planners across different computational budgets [scripts/planners_evaluation.py:1-16]().

### Budget Sweeps
The script iterates through a range of budgets (typically defined in logspace) and seeds to evaluate the efficiency of planners [scripts/planners_evaluation.py:201-213]().
*   **Regret Metrics**: It can compute "simple regret" by comparing the agent's action against the optimal action provided by a `ValueIterationAgent` [scripts/planners_evaluation.py:145-158]().
*   **Data Collection**: Results are appended to a CSV file (`data.csv`) using `pandas`, capturing `total_reward`, `return`, `simple_regret`, and `gap` [scripts/planners_evaluation.py:184-198]().

### Parallelization Strategy
It uses `multiprocessing.Pool.imap_unordered` wrapped in `tqdm` for progress tracking [scripts/planners_evaluation.py:221-226]().

| Feature | Implementation |
| :--- | :--- |
| **Budget Definition** | `np.logspace` via `--budgets` flag [scripts/planners_evaluation.py:11]() |
| **Execution** | `evaluate(experiment)` function [scripts/planners_evaluation.py:127]() |
| **Plotting** | `seaborn` lineplots of return vs. budget [scripts/planners_evaluation.py:231]() |

**Sources:** [scripts/planners_evaluation.py:11-14](), [scripts/planners_evaluation.py:127-198](), [scripts/planners_evaluation.py:201-226]().

---

## 3. Robustness & Oracle Evaluation: `planners_robust_evaluation.py`

This script focuses on robust planning under uncertainty, often comparing robust agents against "Nominal" agents and "Oracle" agents [scripts/planners_robust_evaluation.py:54-65]().

### Oracle-Based Regret
A key feature is the estimation of state values using an Oracle. The script creates a `safe_deepcopy_env` of the current state and runs an Oracle agent to determine the ground-truth optimal value, which is then used to calculate suboptimality (regret) [scripts/planners_robust_evaluation.py:101-115]().

### Logic Flow: Robust Evaluation
The diagram shows the relationship between the robust evaluation script and the environment/agent factories.

**Robust Evaluation Logic**
```mermaid
graph LR
    subgraph "Experiment Execution"
        RUN["evaluate() [scripts/planners_robust_evaluation.py:68]"]
        EVAL["Evaluation Class [rl_agents/trainer/evaluation.py:23]"]
    end

    subgraph "Oracle Logic"
        DEEPCOPY["safe_deepcopy_env() [rl_agents/agents/common/factory.py]"]
        ORACLE_LOAD["load_agent(oracle_config) [rl_agents/agents/common/factory.py]"]
        REGRET["Regret = Oracle_Value - Agent_Return"]
    end

    RUN --> EVAL
    EVAL -->|"If estimate_value"| DEEPCOPY
    DEEPCOPY --> ORACLE_LOAD
    ORACLE_LOAD --> REGRET
```
**Sources:** [scripts/planners_robust_evaluation.py:68-115](), [rl_agents/agents/common/factory.py:31]().

---

## 4. Common Infrastructure

All scripts share common utilities for logging and parallelization.

### Parallel Execution with Multiprocessing
The scripts use a standard pattern for distributing episodes:
1.  **Experiment List**: A list of tuples containing `(seed, budget, agent_config, env_config, path)` is generated using `itertools.product` [scripts/planners_evaluation.py:212](), [scripts/experiments.py:102]().
2.  **Pool Mapping**: The list is passed to `Pool.starmap` or `Pool.imap_unordered` [scripts/experiments.py:106](), [scripts/planners_evaluation.py:223]().
3.  **Process-Safe Logging**: The `rl_agents.trainer.logger` module configures handlers to ensure logs from different processes are handled correctly, including optional file output [rl_agents/trainer/logger.py:38-82]().

### Result Output
*   **CSV**: `planners_evaluation.py` and `planners_robust_evaluation.py` use `pandas.to_csv` with `mode='a'` to ensure data is written incrementally, preventing loss during long-running experiments [scripts/planners_evaluation.py:197-198](), [scripts/planners_robust_evaluation.py:144-145]().
*   **JSON Summary**: `experiments.py benchmark` produces a JSON summary of all run directories for post-processing [scripts/experiments.py:111-116]().

**Sources:** [scripts/experiments.py:102-116](), [scripts/planners_evaluation.py:197-212](), [rl_agents/trainer/logger.py:38-82]().

---

# Page: Monitoring & Logging

# Monitoring & Logging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/trainer/graphics.py](rl_agents/trainer/graphics.py)
- [rl_agents/trainer/logger.py](rl_agents/trainer/logger.py)
- [scripts/configs/logging.json](scripts/configs/logging.json)
- [scripts/experiments.py](scripts/experiments.py)
- [scripts/planners_evaluation.py](scripts/planners_evaluation.py)
- [scripts/planners_robust_evaluation.py](scripts/planners_robust_evaluation.py)

</details>



The `rl-agents` framework provides a multi-layered monitoring system designed for experiment reproducibility, real-time visualization, and structured performance analysis. This system spans standard Python logging, real-time plotting via Matplotlib, and structured data persistence for post-processing.

## Logger Module

The logging system is centered in `rl_agents/trainer/logger.py`. It wraps the standard Python `logging` library to provide consistent formatting across the library and its dependencies (like `gymnasium`).

### Configuration and Initialization
Logging is typically initialized at the start of an experiment via the `configure()` function [rl_agents/trainer/logger.py:38-55](). This function:
1.  Loads a default configuration dictionary [rl_agents/trainer/logger.py:8-35]().
2.  Optionally merges external JSON configurations (e.g., `configs/logging.json` or `configs/verbose.json`) using `Configurable.rec_update` [rl_agents/trainer/logger.py:48-52]().
3.  Sets the `gym.logger` level to ensure environment-level logs are captured or silenced as needed [rl_agents/trainer/logger.py:54-54]().

### File Logging
For long-running experiments, `add_file_handler()` allows the root logger to redirect output to a specific workspace file, using a "detailed" formatter that includes the module name and log level [rl_agents/trainer/logger.py:57-81]().

**Sources:** [rl_agents/trainer/logger.py:1-82](), [scripts/experiments.py:56-58]()

---

## Real-time Visualization

### RewardViewer
The `RewardViewer` class in `rl_agents/trainer/graphics.py` provides a live Matplotlib window during training to track agent performance [rl_agents/trainer/graphics.py:8-29]().

*   **Data Tracking**: It maintains a list of episode rewards [rl_agents/trainer/graphics.py:10-10]().
*   **Smoothing**: It automatically calculates and plots a rolling mean with a window of 100 episodes using `pandas.Series.rolling` [rl_agents/trainer/graphics.py:23-24]().
*   **Non-blocking Update**: The `display()` method uses `plt.pause(0.001)` to refresh the UI without freezing the training loop [rl_agents/trainer/graphics.py:27-28]().

### Tensorboard Integration
While the core logic resides in the `Evaluation` class (see Section 2.1), the framework integrates `tensorboardX` to export scalars. This is triggered within the `Evaluation` step callback, logging metrics such as:
*   Episode rewards and lengths.
*   Agent-specific internal statistics (e.g., loss, epsilon, value estimates).

**Sources:** [rl_agents/trainer/graphics.py:8-29](), [rl_agents/trainer/evaluation.py:1-200]() (referenced for context).

---

## Reproducibility and Metadata

The framework ensures reproducibility by persisting the state of the experiment in a structured directory layout.

### Metadata Persistence
When an `Evaluation` is initialized, it creates a `metadata.json` file in the run directory. This file typically contains:
*   The full agent configuration (including hyperparameters).
*   The environment configuration.
*   Random seeds used for the simulation.

### Data Flow for Evaluation Results
Experiments executed via `scripts/planners_evaluation.py` or `scripts/planners_robust_evaluation.py` aggregate results into CSV files for statistical analysis.

| Entity | Role | File Reference |
| :--- | :--- | :--- |
| `Evaluation` | Orchestrates the run and writes raw logs | [rl_agents/trainer/evaluation.py]() |
| `data.csv` | Stores per-episode/per-budget results (reward, return, regret) | [scripts/planners_evaluation.py:197-199]() |
| `benchmark_summary` | JSON summary of multiple agent/env runs | [scripts/experiments.py:112-116]() |

**Sources:** [scripts/planners_evaluation.py:184-199](), [scripts/experiments.py:111-116]()

---

## Architecture Diagrams

### Logging and Monitoring Data Flow
This diagram illustrates how training data flows from the environment through the trainer into various monitoring sinks.

Title: Monitoring Data Flow
```mermaid
graph TD
    subgraph "Execution Space"
        [Evaluation_Class] --> |"step()"| [Environment]
        [Evaluation_Class] --> |"act()"| [Agent]
    end

    subgraph "Logging Space"
        [Evaluation_Class] --> |"update()"| [RewardViewer]
        [Evaluation_Class] --> |"log_scalar()"| [TensorboardX]
        [Agent] --> |"logger.debug()"| [Logger_Module]
    end

    subgraph "Persistence Space"
        [Evaluation_Class] --> |"save_config()"| [metadata_json]
        [scripts_experiments] --> |"to_csv()"| [data_csv]
        [Logger_Module] --> |"FileHandler"| [run_log]
    end

    [RewardViewer] -.-> |"matplotlib"| UI["Screen Display"]
```
**Sources:** [rl_agents/trainer/logger.py:57-81](), [rl_agents/trainer/graphics.py:12-14](), [scripts/planners_evaluation.py:196-199]()

### Logger Configuration Logic
This diagram maps the natural language configuration process to the specific code entities in `rl_agents/trainer/logger.py`.

Title: Logger Entity Mapping
```mermaid
graph LR
    subgraph "Input Space"
        JSON["logging.json"]
        VERB["verbose.json"]
    end

    subgraph "Code Entity Space"
        CONF["logger.configure()"]
        REC["Configurable.rec_update()"]
        DICT["logging_config dict"]
        SET["logging.config.dictConfig()"]
        GYM["gym.logger.set_level()"]
    end

    JSON --> CONF
    VERB --> CONF
    CONF --> REC
    REC --> DICT
    DICT --> SET
    CONF --> GYM
```
**Sources:** [rl_agents/trainer/logger.py:38-55](), [scripts/experiments.py:56-58]()

---

## Summary of Logging Files

| File | Purpose | Key Function/Class |
| :--- | :--- | :--- |
| `rl_agents/trainer/logger.py` | Root logging configuration and file handling | `configure()`, `add_file_handler()` |
| `rl_agents/trainer/graphics.py` | Real-time reward plotting | `RewardViewer` |
| `scripts/configs/logging.json` | Default logging levels and formats | N/A (JSON Config) |
| `scripts/experiments.py` | CLI entry point that triggers logging setup | `evaluate()` |

**Sources:** [rl_agents/trainer/logger.py:1-82](), [rl_agents/trainer/graphics.py:8-29](), [scripts/experiments.py:48-82]()

---

# Page: Agent Architecture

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

# Page: Common Agent Utilities

# Common Agent Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/common/exploration/abstract.py](rl_agents/agents/common/exploration/abstract.py)
- [rl_agents/agents/common/exploration/boltzmann.py](rl_agents/agents/common/exploration/boltzmann.py)
- [rl_agents/agents/common/exploration/epsilon_greedy.py](rl_agents/agents/common/exploration/epsilon_greedy.py)
- [rl_agents/agents/common/exploration/greedy.py](rl_agents/agents/common/exploration/greedy.py)
- [rl_agents/agents/common/graphics.py](rl_agents/agents/common/graphics.py)
- [rl_agents/agents/common/memory.py](rl_agents/agents/common/memory.py)
- [rl_agents/agents/common/models.py](rl_agents/agents/common/models.py)
- [rl_agents/agents/common/optimizers.py](rl_agents/agents/common/optimizers.py)
- [rl_agents/agents/common/seeding.py](rl_agents/agents/common/seeding.py)
- [rl_agents/agents/deep_q_network/abstract.py](rl_agents/agents/deep_q_network/abstract.py)
- [rl_agents/agents/deep_q_network/pytorch.py](rl_agents/agents/deep_q_network/pytorch.py)
- [rl_agents/agents/robust/graphics/__init__.py](rl_agents/agents/robust/graphics/__init__.py)
- [rl_agents/agents/robust/graphics/contrained_epc_graphics.py](rl_agents/agents/robust/graphics/contrained_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_epc_graphics.py](rl_agents/agents/robust/graphics/robust_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_graphics.py](rl_agents/agents/robust/graphics/robust_graphics.py)
- [rl_agents/agents/robust/robust_epc.py](rl_agents/agents/robust/robust_epc.py)
- [scripts/configs/IntersectionEnv/agents/DQNAgent/baseline.json](scripts/configs/IntersectionEnv/agents/DQNAgent/baseline.json)
- [scripts/configs/IntersectionEnv/agents/DQNAgent/ego_attention.json](scripts/configs/IntersectionEnv/agents/DQNAgent/ego_attention.json)
- [scripts/configs/IntersectionEnv/agents/DQNAgent/self_attention.json](scripts/configs/IntersectionEnv/agents/DQNAgent/self_attention.json)
- [scripts/configs/IntersectionEnv/agents/FTQAgent/baseline.json](scripts/configs/IntersectionEnv/agents/FTQAgent/baseline.json)
- [scripts/configs/IntersectionEnv/agents/FTQAgent/ego_attention.json](scripts/configs/IntersectionEnv/agents/FTQAgent/ego_attention.json)

</details>



This section covers the foundational utilities and interfaces located in `rl_agents/agents/common/`. These utilities provide the core abstractions for agent-environment interaction, neural network modeling, experience replay, and exploration strategies used across the library.

## Agent Interfaces

The library defines a hierarchy of agent interfaces to ensure consistency across different algorithmic families (e.g., Value-based, Planning, or Robust agents).

### AbstractAgent
The base interface for all agents. It defines the contract for interaction with an environment, including acting, recording transitions, and persistence [rl_agents/agents/common/abstract.py:5-10]().

*   `act(observation)`: Returns an action for a given state.
*   `record(state, action, reward, next_state, done, info)`: Stores experience or performs online updates.
*   `plan(observation)`: Optional method for planning agents to return a sequence of actions.
*   `save(filename)` / `load(filename)`: Handles model serialization.

### AbstractStochasticAgent
Extends `AbstractAgent` to support agents that maintain a probability distribution over actions. It introduces `action_distribution(state)` which is used by exploration modules and visualization tools [rl_agents/agents/common/abstract.py:5-10]().

### Data Flow: Agent Interaction
The following diagram illustrates how an agent interacts with the environment using these common utilities.

**Agent-Environment Interaction Loop**
```mermaid
graph LR
    subgraph "Environment"
        Env["Gymnasium Env"]
    end

    subgraph "AbstractAgent Interface"
        Act["act(state)"]
        Rec["record(...)"]
    end

    subgraph "Common Utilities"
        Exp["ExplorationPolicy"]
        Mem["ReplayMemory"]
    end

    Env -- "state" --> Act
    Act -- "get_distribution()" --> Exp
    Exp -- "sample()" --> Env
    Env -- "transition" --> Rec
    Rec -- "push()" --> Mem
```
**Sources:** [rl_agents/agents/common/abstract.py:5-10](), [rl_agents/agents/deep_q_network/abstract.py:37-83]()

---

## Exploration Factory

Exploration strategies are decoupled from the agent logic via the `exploration_factory` [rl_agents/agents/common/exploration/abstract.py:6](). These policies take state-action values (or distributions) and sample an action based on a configured schedule.

| Strategy | Class | Implementation Details |
| :--- | :--- | :--- |
| **Epsilon-Greedy** | `EpsilonGreedy` | Samples a random action with probability $\epsilon$, otherwise the optimal action. $\epsilon$ decays exponentially based on `tau` [rl_agents/agents/common/exploration/epsilon_greedy.py:7-46](). |
| **Boltzmann** | `Boltzmann` | Samples actions from a softmax distribution: $P(a) = \frac{e^{Q(s,a)/T}}{\sum e^{Q(s,a')/T}}$. Temperature $T$ controls "pointiness" [rl_agents/agents/common/exploration/boltzmann.py:7-31](). |
| **Greedy** | `Greedy` | Always selects the action with the highest value. Used primarily during evaluation [rl_agents/agents/common/exploration/greedy.py:7-24](). |

**Sources:** [rl_agents/agents/common/exploration/epsilon_greedy.py:7-58](), [rl_agents/agents/common/exploration/boltzmann.py:7-35](), [rl_agents/agents/common/exploration/greedy.py:7-28]()

---

## Neural Network Model Factory

The `model_factory` in `rl_agents/agents/common/models.py` instantiates PyTorch modules based on JSON configurations. All models typically inherit from `BaseModule`, which provides automated weight initialization (Xavier or Zeros) and normalization [rl_agents/agents/common/models.py:10-43]().

### Supported Architectures
1.  **MultiLayerPerceptron (MLP)**: Standard fully connected network with configurable layers and activations [rl_agents/agents/common/models.py:50-76]().
2.  **DuelingNetwork**: Implements Dueling DQN architecture by splitting the network into a Value stream $V(s)$ and an Advantage stream $A(s, a)$ [rl_agents/agents/common/models.py:79-104]().
3.  **ConvolutionalNetwork**: A 3-layer CNN followed by an MLP head for image-based observations [rl_agents/agents/common/models.py:107-154]().
4.  **EgoAttentionNetwork**: Uses an `EgoAttention` mechanism to process a variable number of nearby entities (e.g., other vehicles in `highway-env`) [rl_agents/agents/common/models.py:157-183]().

**Model Structure Mapping**
```mermaid
classDiagram
    class BaseModule {
        +reset()
        +_init_weights(m)
        +forward(input)
    }
    class MultiLayerPerceptron {
        +nn.ModuleList layers
        +nn.Linear predict
    }
    class DuelingNetwork {
        +BaseModule base_module
        +BaseModule value
        +BaseModule advantage
    }
    class EgoAttentionNetwork {
        +MultiLayerPerceptron embedding_layer
        +EgoAttention attention_layer
    }

    BaseModule <|-- MultiLayerPerceptron
    BaseModule <|-- DuelingNetwork
    BaseModule <|-- EgoAttentionNetwork
```
**Sources:** [rl_agents/agents/common/models.py:10-183]()

---

## Memory and Transitions

The `ReplayMemory` class manages a circular buffer of `Transition` objects [rl_agents/agents/common/memory.py]().

*   **Transition**: A named tuple containing `(state, action, reward, next_state, terminal, info)` [rl_agents/agents/common/memory.py]().
*   **n-step Transitions**: Support for multi-step returns is implemented by aggregating $n$ consecutive transitions into a single experience, improving credit assignment in value-based agents [rl_agents/agents/deep_q_network/abstract.py:16]().
*   **Sampling**: Minibatches are sampled uniformly using `memory.sample(batch_size)` [rl_agents/agents/deep_q_network/abstract.py:85-89]().

**Sources:** [rl_agents/agents/common/memory.py](), [rl_agents/agents/deep_q_network/abstract.py:16, 85-89]()

---

## Optimizers and Seeding

### Optimizers
The `optimizer_factory` and `loss_function_factory` wrap PyTorch's native capabilities. Supported optimizers include `ADAM`, `RMS_PROP`, and `SGD`. Loss functions typically include `l2` (MSE) or `huber` loss [rl_agents/agents/common/optimizers.py](). Agents like `DQNAgent` use these to update their `value_net` [rl_agents/agents/deep_q_network/pytorch.py:26-29]().

### Seeding
Centralized seeding is handled via `rl_agents/agents/common/seeding.py` to ensure reproducibility across `numpy`, `torch`, and the environment's random number generators.

**Sources:** [rl_agents/agents/common/optimizers.py](), [rl_agents/agents/deep_q_network/pytorch.py:26-29](), [rl_agents/agents/common/seeding.py]()

---

## AgentGraphics Dispatcher

The `AgentGraphics` class acts as a central dispatcher for visualizing agent internal states (e.g., Q-values, search trees, or robust intervals) on a `pygame` surface [rl_agents/agents/common/graphics.py:20-24]().

It uses `isinstance` checks to delegate the rendering task to specific graphics modules:
*   `DQNGraphics` for value-based agents [rl_agents/agents/common/graphics.py:34-35]().
*   `TreeGraphics` / `MCTSGraphics` for planning agents [rl_agents/agents/common/graphics.py:40-41, 50-51]().
*   `IntervalRobustPlannerGraphics` / `RobustEPCGraphics` for robust agents [rl_agents/agents/common/graphics.py:42-49]().

**Sources:** [rl_agents/agents/common/graphics.py:20-52]()

---

# Page: Simple & Baseline Agents

# Simple & Baseline Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/dynamic_programming/graphics.py](rl_agents/agents/dynamic_programming/graphics.py)
- [rl_agents/agents/dynamic_programming/robust_value_iteration.py](rl_agents/agents/dynamic_programming/robust_value_iteration.py)
- [rl_agents/agents/dynamic_programming/value_iteration.py](rl_agents/agents/dynamic_programming/value_iteration.py)
- [rl_agents/agents/simple/__init__.py](rl_agents/agents/simple/__init__.py)
- [rl_agents/agents/simple/open_loop.py](rl_agents/agents/simple/open_loop.py)
- [rl_agents/agents/simple/random.py](rl_agents/agents/simple/random.py)
- [rl_agents/trainer/state_sampler.py](rl_agents/trainer/state_sampler.py)
- [scripts/configs/CartPoleEnv/LinearAgent.json](scripts/configs/CartPoleEnv/LinearAgent.json)
- [scripts/configs/CartPoleEnv/benchmark_agents.json](scripts/configs/CartPoleEnv/benchmark_agents.json)
- [scripts/configs/CartPoleEnv/env.json](scripts/configs/CartPoleEnv/env.json)
- [scripts/configs/HighwayEnv/agents/CEMAgent/cem.json](scripts/configs/HighwayEnv/agents/CEMAgent/cem.json)
- [scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json](scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json)
- [scripts/configs/HighwayEnv/agents/RandomUniformAgent/random.json](scripts/configs/HighwayEnv/agents/RandomUniformAgent/random.json)
- [scripts/configs/HighwayEnv/env_continuous.json](scripts/configs/HighwayEnv/env_continuous.json)

</details>



Simple and baseline agents provide essential benchmarks for evaluating more complex reinforcement learning algorithms. They serve as debugging tools to verify environment integration and establish a performance floor. These agents typically do not involve learning or sophisticated planning, instead relying on stochastic sampling or pre-defined action sequences.

## RandomUniformAgent

The `RandomUniformAgent` is the most basic baseline. It ignores the environment state and selects actions by sampling uniformly from the environment's action space. This is useful for verifying that an environment's transition dynamics and reward signals are functioning correctly before applying learning algorithms.

### Implementation Details
The agent implements the `act(state)` method by calling the `sample()` method of the environment's action space [rl_agents/agents/simple/random.py:10-11]().

### Seeding
To ensure reproducibility, the agent provides a `seed()` method. Because OpenAI Gym action spaces use `numpy.RandomState`, the seed must be converted to a `uint32` [rl_agents/agents/simple/random.py:19-29]().

### Configuration
The configuration for this agent is minimal, typically only requiring the class definition to be loaded via the agent factory.

**Example Config:** [scripts/configs/HighwayEnv/agents/RandomUniformAgent/random.json:1-3]()
```json
{
    "__class__": "<class 'rl_agents.agents.simple.random.RandomUniformAgent'>"
}
```

Sources: [rl_agents/agents/simple/random.py:4-35](), [scripts/configs/HighwayEnv/agents/RandomUniformAgent/random.json:1-3]()

---

## OpenLoopAgent

The `OpenLoopAgent` executes a fixed sequence of actions regardless of the observations received from the environment. This is primarily used for debugging specific scenarios or implementing "Idle" behaviors (e.g., maintaining a constant speed in a highway environment).

### Data Flow and Action Selection
1.  **Initialization**: The agent accepts a list of `actions` in its config.
2.  **Reset**: On `reset()`, it reloads the action sequence from the configuration [rl_agents/agents/simple/open_loop.py:38-39]().
3.  **Planning**: In `plan(state)`, it pops the first action from the sequence [rl_agents/agents/simple/open_loop.py:21-24]().
4.  **Fallback**: If the action list is exhausted, it returns a `default_action` for a specified `default_horizon` [rl_agents/agents/simple/open_loop.py:26-30]().

### Class Structure and Key Methods

| Method | Role | Implementation |
| :--- | :--- | :--- |
| `default_config()` | Defines schema | Returns `actions` (list) and `default_action` (int) [rl_agents/agents/simple/open_loop.py:16-19](). |
| `reset()` | Sequence Init | Resets `self.actions` from config [rl_agents/agents/simple/open_loop.py:38-39](). |
| `plan(state)` | Strategy | Consumes the action queue and returns the remaining plan [rl_agents/agents/simple/open_loop.py:21-24](). |
| `act(state)` | Step Action | Returns the first element of the current plan [rl_agents/agents/simple/open_loop.py:32-33](). |

**Example Config (Idle Agent):** [scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json:1-5]()
```json
{
    "__class__": "<class 'rl_agents.agents.simple.open_loop.OpenLoopAgent'>",
    "actions": [],
    "default_action": 1
}
```

Sources: [rl_agents/agents/simple/open_loop.py:4-49](), [scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json:1-5]()

---

## System Architecture: Simple Agents

The following diagrams illustrate how these baseline agents interface with the broader `rl-agents` framework and the environment.

### Entity Mapping: Baseline Agents to Code
This diagram bridges the conceptual "Baseline Agent" to the specific class entities and their configuration keys.

```mermaid
graph TD
    subgraph "Natural Language Space"
        RND["Random Agent"]
        OLA["Open-Loop Agent"]
        CFG["JSON Configuration"]
    end

    subgraph "Code Entity Space (rl_agents/agents/simple/)"
        RandomUniformAgent["class RandomUniformAgent"]
        OpenLoopAgent["class OpenLoopAgent"]
        
        RandomUniformAgent -->|calls| env_sample["self.env.action_space.sample()"]
        OpenLoopAgent -->|manages| action_list["self.actions: list"]
    end

    subgraph "Configuration Keys"
        DA["'default_action'"]
        AL["'actions'"]
    end

    RND --- RandomUniformAgent
    OLA --- OpenLoopAgent
    CFG --- DA
    CFG --- AL
    
    OpenLoopAgent -.->|uses| DA
    OpenLoopAgent -.->|uses| AL
```
Sources: [rl_agents/agents/simple/random.py:4-11](), [rl_agents/agents/simple/open_loop.py:4-19]()

### Data Flow: OpenLoopAgent Execution
This diagram shows how the `OpenLoopAgent` manages its internal state across environment steps.

```mermaid
sequenceDiagram
    participant E as Evaluation/Trainer
    participant A as OpenLoopAgent
    participant ENV as Environment

    E->>A: reset()
    Note over A: self.actions = [None] + config["actions"]
    
    loop Every Step
        E->>A: act(state)
        A->>A: plan(state)
        Note over A: self.actions.pop(0)
        A-->>E: return self.actions[0]
        E->>ENV: step(action)
    end
    
    Note over A: If self.actions empty, return config["default_action"]
```
Sources: [rl_agents/agents/simple/open_loop.py:21-40]()

---

## Comparison of Baseline Roles

These agents are frequently used in benchmarks alongside more complex agents like `DQNAgent` or `MCTSAgent`.

| Agent | Input Requirement | Behavior Type | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `RandomUniformAgent` | None | Stochastic | Sanity checking, lower-bound performance. |
| `OpenLoopAgent` | Action List | Deterministic | Scripted scenarios, testing specific transitions. |
| `ValueIterationAgent` | Finite MDP | Optimal (Planning) | Optimal performance reference for discrete MDPs. |

Note: While `ValueIterationAgent` is also a baseline, it requires a finite MDP representation of the environment, unlike the simple agents which work with any standard Gym environment [rl_agents/agents/dynamic_programming/value_iteration.py:9-22]().

Sources: [rl_agents/agents/simple/random.py:4-11](), [rl_agents/agents/simple/open_loop.py:4-14](), [rl_agents/agents/dynamic_programming/value_iteration.py:9-22]()

---

# Page: Planning Agents

# Planning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/agents/tree_search/abstract.py](rl_agents/agents/tree_search/abstract.py)
- [rl_agents/agents/tree_search/deterministic.py](rl_agents/agents/tree_search/deterministic.py)
- [rl_agents/agents/tree_search/graphics.py](rl_agents/agents/tree_search/graphics.py)
- [rl_agents/agents/tree_search/mcts.py](rl_agents/agents/tree_search/mcts.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



Planning agents in `rl-agents` leverage a world transition model (the environment) as an oracle to perform look-ahead search and trajectory optimization. This family of agents ranges from classical dynamic programming on finite MDPs to modern Monte-Carlo Tree Search (MCTS) and sampling-based optimization like the Cross-Entropy Method (CEM).

### Architecture Overview

The planning subsystem is built upon the `AbstractTreeSearchAgent` [rl_agents/agents/tree_search/abstract.py:15-107]() and the `AbstractPlanner` [rl_agents/agents/tree_search/abstract.py:109-210](). The agent handles the interaction with the environment and the receding horizon mechanism, while the planner manages the search tree and budget allocation.

**System Structure: From Agent to Planner**

```mermaid
graph TD
    subgraph "Agent Layer"
        A["AbstractTreeSearchAgent"] -- "owns" --> B["AbstractPlanner"]
    end

    subgraph "Planner Logic"
        B -- "manages" --> C["Node"]
        B -- "calls" --> D["plan(state, observation)"]
    end

    subgraph "Concrete Implementations"
        E["MCTSAgent"] -- "uses" --> F["MCTS Planner"]
        G["DeterministicPlannerAgent"] -- "uses" --> H["OptimisticDeterministicPlanner"]
    end

    D -- "recursively calls" --> I["Node.selection_rule()"]
    F -- "generates" --> J["MCTSNode"]
    H -- "generates" --> K["DeterministicNode"]
```
**Sources:** [rl_agents/agents/tree_search/abstract.py:15-212](), [rl_agents/agents/tree_search/mcts.py:12-100](), [rl_agents/agents/tree_search/deterministic.py:91-140]()

---

### 1. Dynamic Programming Agents
These agents are designed for environments that can be represented as Finite Markov Decision Processes (MDPs). They use the Bellman equation to iteratively compute optimal value functions.
* **ValueIterationAgent**: Performs fixed-point iteration to find the optimal policy.
* **RobustValueIterationAgent**: Extends VI to handle model uncertainty by considering the worst-case transition within an ambiguity set.

For details, see [Dynamic Programming Agents](#4.1).

**Sources:** [README.md:142-148](), [README.md:21-23]()

---

### 2. Tree Search: Core Abstractions
The tree search framework provides a common lifecycle for nodes: expansion, selection, and value backup. It supports different `step_strategy` configurations such as `reset` (start a new tree every step) or `subtree` (reuse the explored branch of the chosen action) [rl_agents/agents/tree_search/abstract.py:172-188]().

For details, see [Tree Search: Core Abstractions](#4.2).

**Sources:** [rl_agents/agents/tree_search/abstract.py:109-210]()

---

### 3. MCTS Variants
Monte-Carlo Tree Search agents use stochastic simulations to estimate state values.
* **UCT (Upper Confidence Trees)**: Uses an optimistic selection rule [rl_agents/agents/tree_search/mcts.py:102-128]().
* **Prior Policies**: Supports guiding the search using `prior_policy` (e.g., from a neural network) and `rollout_policy` [rl_agents/agents/tree_search/mcts.py:16-44]().
* **Advanced Variants**: Includes MCTS-DPW for large action spaces and BRUE for pure exploration.

For details, see [Tree Search: MCTS Variants](#4.3).

**Sources:** [rl_agents/agents/tree_search/mcts.py:12-160]()

---

### 4. Optimistic & Open-Loop Planners
These planners are often used in deterministic or sparse-stochastic settings where value bounds can be maintained.
* **OPD (Optimistic Planning for Deterministic Systems)**: Maintains `value_lower` and `value_upper` bounds to focus search on promising branches [rl_agents/agents/tree_search/deterministic.py:9-90]().
* **OLOP (Open Loop Optimistic Planning)**: Handles stochasticity by planning sequences of actions rather than closed-loop policies.

For details, see [Tree Search: Optimistic & Open-Loop Planners](#4.4).

**Sources:** [rl_agents/agents/tree_search/deterministic.py:91-140](), [README.md:16-19]()

---

### 5. Graph-Based Planners
Instead of a tree, these agents build a Directed Acyclic Graph (DAG) to represent the state space. This allows for state aggregation (recognizing when different action sequences lead to the same state), which significantly reduces the search complexity in structured environments.

For details, see [Tree Search: Graph-Based Planners](#4.5).

---

### 6. Cross-Entropy Method (CEM)
The `CEMAgent` is a sampling-based optimizer specifically designed for continuous action spaces [README.md:150-156](). It iteratively refines a Gaussian distribution of action sequences by selecting the `top_candidates` (elites) from a batch of samples [scripts/configs/ParkingEnv/cem.json:2-7]().

For details, see [Cross-Entropy Method (CEM)](#4.6).

**Sources:** [README.md:150-156](), [scripts/configs/ParkingEnv/cem.json:1-7]()

---

### Visualization and Debugging

Planning agents support rich visualization through `TreeGraphics` and `TreePlot`. These tools allow developers to inspect the search tree, node visit counts, and value estimates in real-time or via saved images.

**Class Mapping: Visualization to Code**

```mermaid
classDiagram
    class AbstractTreeSearchAgent {
        +write_tree()
    }
    class TreePlot {
        +plot()
        +plot_to_writer()
    }
    class TreeGraphics {
        +display()
        +display_node()
    }
    AbstractTreeSearchAgent ..> TreePlot : uses for Tensorboard
    AbstractTreeSearchAgent ..> TreeGraphics : uses for PyGame display
    TreePlot --* AbstractPlanner : inspects
    TreeGraphics --* AbstractPlanner : inspects
```
**Sources:** [rl_agents/agents/tree_search/graphics.py:11-115](), [rl_agents/agents/tree_search/abstract.py:104-106]()

| Tool | File | Purpose |
| :--- | :--- | :--- |
| `TreeGraphics` | [rl_agents/agents/tree_search/graphics.py:11]() | Real-time PyGame rendering of the tree structure and values. |
| `TreePlot` | [rl_agents/agents/tree_search/graphics.py:115]() | Generates static plots (Matplotlib) for Tensorboard logging. |
| `display_tree` | [rl_agents/agents/tree_search/abstract.py:38]() | Config flag to enable tree visualization during execution. |

**Sources:** [rl_agents/agents/tree_search/graphics.py:1-167](), [rl_agents/agents/tree_search/abstract.py:35-41]()

---

# Page: Dynamic Programming Agents

# Dynamic Programming Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/dynamic_programming/graphics.py](rl_agents/agents/dynamic_programming/graphics.py)
- [rl_agents/agents/dynamic_programming/robust_value_iteration.py](rl_agents/agents/dynamic_programming/robust_value_iteration.py)
- [rl_agents/agents/dynamic_programming/value_iteration.py](rl_agents/agents/dynamic_programming/value_iteration.py)
- [rl_agents/agents/simple/__init__.py](rl_agents/agents/simple/__init__.py)
- [rl_agents/agents/simple/open_loop.py](rl_agents/agents/simple/open_loop.py)
- [rl_agents/agents/simple/random.py](rl_agents/agents/simple/random.py)
- [rl_agents/trainer/state_sampler.py](rl_agents/trainer/state_sampler.py)
- [scripts/configs/FiniteMDPEnv/agents/kl-olop.json](scripts/configs/FiniteMDPEnv/agents/kl-olop.json)
- [scripts/configs/FiniteMDPEnv/agents/olop.json](scripts/configs/FiniteMDPEnv/agents/olop.json)
- [scripts/configs/FiniteMDPEnv/agents/value_iteration.json](scripts/configs/FiniteMDPEnv/agents/value_iteration.json)
- [scripts/configs/FiniteMDPEnv/anti_vi/agents/robust_value_iteration.json](scripts/configs/FiniteMDPEnv/anti_vi/agents/robust_value_iteration.json)
- [scripts/configs/FiniteMDPEnv/anti_vi/env_1.json](scripts/configs/FiniteMDPEnv/anti_vi/env_1.json)
- [scripts/configs/FiniteMDPEnv/anti_vi/env_2.json](scripts/configs/FiniteMDPEnv/anti_vi/env_2.json)
- [scripts/configs/FiniteMDPEnv/env_garnet.json](scripts/configs/FiniteMDPEnv/env_garnet.json)
- [scripts/configs/FiniteMDPEnv/env_uniform.json](scripts/configs/FiniteMDPEnv/env_uniform.json)
- [scripts/configs/FiniteMDPEnv/large/agents/mcts.json](scripts/configs/FiniteMDPEnv/large/agents/mcts.json)
- [scripts/configs/FiniteMDPEnv/large/agents/robust_value_iteration.json](scripts/configs/FiniteMDPEnv/large/agents/robust_value_iteration.json)
- [scripts/configs/FiniteMDPEnv/large/agents/value_iteration.json](scripts/configs/FiniteMDPEnv/large/agents/value_iteration.json)
- [scripts/configs/FiniteMDPEnv/large/env_1.json](scripts/configs/FiniteMDPEnv/large/env_1.json)
- [scripts/configs/FiniteMDPEnv/large/env_2.json](scripts/configs/FiniteMDPEnv/large/env_2.json)
- [scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json](scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json)

</details>



Dynamic Programming (DP) agents in the `rl-agents` framework are designed for environments that can be represented as finite Markov Decision Processes (MDPs). These agents solve for the optimal policy by performing fixed-point iterations on the Bellman equation, utilizing full knowledge of the environment's transition and reward dynamics.

## ValueIterationAgent

The `ValueIterationAgent` implements the standard Value Iteration algorithm. It requires the environment to either be a `FiniteMDPEnv` or provide a conversion method `to_finite_mdp()` [rl_agents/agents/dynamic_programming/value_iteration.py:9-20]().

### Finite MDP Representation
The agent interacts with an `mdp` object which contains the following attributes:
*   **transition**: The transition probability matrix. Its shape and interpretation depend on the `mode` [rl_agents/agents/dynamic_programming/value_iteration.py:52-59]().
*   **reward**: The reward matrix associated with state-action pairs [rl_agents/agents/dynamic_programming/value_iteration.py:63]().
*   **terminal**: A boolean mask indicating terminal states [rl_agents/agents/dynamic_programming/value_iteration.py:62]().
*   **mode**: Defines how transitions are stored (`deterministic`, `stochastic`, or `sparse`) [rl_agents/agents/dynamic_programming/value_iteration.py:51-61]().

### Bellman Expectation Modes
The `bellman_expectation` function computes the expected value of the next state for all state-action pairs based on the current value function $V$.

| Mode | Implementation Logic | Source |
| :--- | :--- | :--- |
| **deterministic** | Directly indexes the value array using the transition matrix as indices: `value[self.mdp.transition]` | [rl_agents/agents/dynamic_programming/value_iteration.py:52-53]() |
| **stochastic** | Performs a weighted sum (dot product) of values across the next-state dimension | [rl_agents/agents/dynamic_programming/value_iteration.py:54-55]() |
| **sparse** | Uses `np.take` to retrieve values for a subset of possible next states defined in `self.mdp.next` before summing | [rl_agents/agents/dynamic_programming/value_iteration.py:56-59]() |

### Fixed-Point Iteration
The agent solves for the optimal $V^*$ or $Q^*$ by repeatedly applying the Bellman operator until convergence (defined by `np.allclose`) or until the maximum number of `iterations` is reached [rl_agents/agents/dynamic_programming/value_iteration.py:65-73]().

### Data Flow: Value Computation
The following diagram illustrates the relationship between the Bellman operator and the fixed-point iteration logic.

**Value Iteration Data Flow**
```mermaid
graph TD
    subgraph "FixedPointIteration [rl_agents/agents/dynamic_programming/value_iteration.py:65]"
        INIT["initial value (zeros)"] --> LOOP{"Iteration Loop"}
        LOOP --> OP["Operator (Lambda)"]
        OP --> NEXT["next_value"]
        NEXT --> CONV{"np.allclose?"}
        CONV -- "No" --> LOOP
        CONV -- "Yes" --> RET["Return value"]
    end

    subgraph "Bellman Operator Logic"
        V_IN["Value Function (v)"] --> BE["bellman_expectation [line 51]"]
        BE --> BA["best_action_value [line 47]"]
        BA --> V_OUT["Updated Value"]
    end

    OP -.-> BE
```
Sources: [rl_agents/agents/dynamic_programming/value_iteration.py:37-73]()

---

## RobustValueIterationAgent

The `RobustValueIterationAgent` extends `ValueIterationAgent` to handle model uncertainty. Instead of a single MDP, it considers a set of possible MDP models and optimizes for the worst-case scenario [rl_agents/agents/dynamic_programming/robust_value_iteration.py:6-13]().

### Worst-Case Robust Extension
The agent expects a list of models in its configuration [rl_agents/agents/dynamic_programming/robust_value_iteration.py:21-28](). During the Bellman update, it computes the expectation for every model in the ambiguity set and then applies a `worst_case` operator (minimum over models) before the `best_action` selection [rl_agents/agents/dynamic_programming/robust_value_iteration.py:32-48]().

**Robust Bellman Equation Logic**
$$Q(s, a) = \min_{m \in \mathcal{M}} \left[ R_m(s, a) + \gamma \sum_{s'} P_m(s'|s, a) V(s') \right]$$

Sources: [rl_agents/agents/dynamic_programming/robust_value_iteration.py:47-58]()

---

## Visualization and Utilities

### ValueIterationGraphics
The `ValueIterationGraphics` class provides specialized visualization, particularly for `highway-env` environments. It renders the value function as a heatmap over the state space [rl_agents/agents/dynamic_programming/graphics.py:8-30]().

*   **Heatmap Rendering**: It reshapes the state value array into the environment's `original_shape` (e.g., [speed, lane, longitudinal position]) and draws colored rectangles using `pygame` [rl_agents/agents/dynamic_programming/graphics.py:44-57]().
*   **Trajectory Planning**: It uses `agent.plan_trajectory()` to compute and overlay the optimal path from the current state, highlighting the planned sequence of states in red [rl_agents/agents/dynamic_programming/graphics.py:58-62]().

### State Samplers
The `rl_agents/trainer/state_sampler.py` module provides utilities to discretize continuous state spaces into meshes or lists of representative states for DP analysis.

| Sampler | Purpose | Source |
| :--- | :--- | :--- |
| `CartPoleStateSampler` | Generates a 2D mesh over pole angle and velocity | [rl_agents/trainer/state_sampler.py:25-34]() |
| `MountainCarStateSampler` | Samples position and velocity ranges | [rl_agents/trainer/state_sampler.py:42-52]() |
| `ObstacleStateSampler` | Samples states for obstacle avoidance tasks | [rl_agents/trainer/state_sampler.py:60-71]() |

### Code Entity Mapping

**Agent and Graphics Association**
```mermaid
classDiagram
    class AbstractAgent {
        <<interface>>
        act(state)
        plan_trajectory(state)
    }
    class ValueIterationAgent {
        +mdp
        +bellman_expectation(value)
        +get_state_value()
    }
    class RobustValueIterationAgent {
        +transitions (M x S x A x S)
        +worst_case(values)
    }
    class ValueIterationGraphics {
        +display(agent, surface)
        +display_highway(agent, surface)
    }

    AbstractAgent <|-- ValueIterationAgent
    ValueIterationAgent <|-- RobustValueIterationAgent
    ValueIterationGraphics ..> ValueIterationAgent : visualizes
```
Sources: [rl_agents/agents/dynamic_programming/value_iteration.py:9](), [rl_agents/agents/dynamic_programming/robust_value_iteration.py:6](), [rl_agents/agents/dynamic_programming/graphics.py:8]()

**Environment and Model Mapping**
```mermaid
graph LR
    subgraph "Environment Space"
        ENV["FiniteMDPEnv"]
        CONV["to_finite_mdp()"]
    end

    subgraph "Agent Internal Model [rl_agents/agents/dynamic_programming/value_iteration.py]"
        AGENT["ValueIterationAgent"]
        MDP["self.mdp"]
        TRANS["transition matrix"]
        REW["reward matrix"]
    end

    ENV -- "provides" --> MDP
    CONV -- "converts to" --> MDP
    MDP -- "contains" --> TRANS
    MDP -- "contains" --> REW
```
Sources: [rl_agents/agents/dynamic_programming/value_iteration.py:12-22](), [scripts/configs/FiniteMDPEnv/env_garnet.json:2-9]()

---

# Page: Tree Search: Core Abstractions

# Tree Search: Core Abstractions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/tree_search/abstract.py](rl_agents/agents/tree_search/abstract.py)
- [rl_agents/agents/tree_search/deterministic.py](rl_agents/agents/tree_search/deterministic.py)
- [rl_agents/agents/tree_search/graph_based.py](rl_agents/agents/tree_search/graph_based.py)
- [rl_agents/agents/tree_search/graph_based_stochastic.py](rl_agents/agents/tree_search/graph_based_stochastic.py)
- [rl_agents/agents/tree_search/graphics.py](rl_agents/agents/tree_search/graphics.py)
- [rl_agents/agents/tree_search/mcts.py](rl_agents/agents/tree_search/mcts.py)
- [rl_agents/agents/tree_search/state_aware.py](rl_agents/agents/tree_search/state_aware.py)
- [scripts/configs/DummyEnv/gridenv_stoch.json](scripts/configs/DummyEnv/gridenv_stoch.json)
- [scripts/planners_visualization.py](scripts/planners_visualization.py)
- [utils/envs/dynamics.py](utils/envs/dynamics.py)
- [utils/envs/gridenv.py](utils/envs/gridenv.py)

</details>



This page documents the base architecture for tree-search agents in `rl-agents`. The framework provides a generic interface for planning in Markov Decision Processes (MDPs) by combining state-space exploration with search tree management.

## High-Level Architecture

The tree search implementation is built upon three primary abstractions:
1.  **`AbstractTreeSearchAgent`**: Interfaces with the environment and manages the high-level planning loop, including receding horizon logic [rl_agents/agents/tree_search/abstract.py:15-32]().
2.  **`AbstractPlanner`**: Implements the search algorithm logic (e.g., MCTS, Optimistic Planning). It manages the `root` of the search tree and the budget of simulations [rl_agents/agents/tree_search/abstract.py:109-116]().
3.  **`Node`**: Represents a state or state-action pair in the search tree, storing visit counts, values, and child pointers [rl_agents/agents/tree_search/abstract.py:212-232]().

### Natural Language to Code Mapping

| Concept | Code Entity | Role |
| :--- | :--- | :--- |
| **Agent** | `AbstractTreeSearchAgent` | Orchestrates `plan()` and `act()` calls. |
| **Planner** | `AbstractPlanner` | Executes search iterations within a `budget`. |
| **Search Tree** | `Node` (and subclasses) | Stores the statistics and structure of the search. |
| **Budget** | `config["budget"]` | Number of environment steps/expansions allowed per decision. |
| **Horizon** | `config["horizon"]` | Maximum depth of the search tree. |

### System Entity Diagram

This diagram shows how the core classes interact during a single decision step.

Title: Tree Search Core Class Interactions
```mermaid
graph TD
    subgraph "Agent Layer"
        Agent["AbstractTreeSearchAgent"]
    end

    subgraph "Planner Layer"
        Planner["AbstractPlanner"]
        Config["Configurable"]
    end

    subgraph "Tree Structure"
        Root["Node (root)"]
        Child["Node (child)"]
    end

    Agent -- "1. plan(observation)" --> Planner
    Planner -- "2. run() x budget" --> Root
    Root -- "3. expand() / sampling_rule()" --> Child
    Planner -- "4. get_plan()" --> Root
    Root -- "5. traverse best actions" --> Agent
    Planner -- "Inherits" --> Config
```
Sources: [rl_agents/agents/tree_search/abstract.py:15-212](), [rl_agents/configuration.py:9-9]()

---

## The Planning Lifecycle

### 1. Budget Management
The planner operates under a computational `budget`, typically defined as the number of expansions or simulations allowed per environment step [rl_agents/agents/tree_search/abstract.py:120-122](). In deterministic planners like `OptimisticDeterministicPlanner`, the budget is often divided by the number of available actions to determine the number of expansion epochs [rl_agents/agents/tree_search/deterministic.py:118-120]().

### 2. Receding Horizon and Step Strategies
When the agent performs an action in the real environment, the search tree can be updated according to a `step_strategy` [rl_agents/agents/tree_search/abstract.py:172-188]():
*   **`reset`**: The tree is completely discarded, and a new search begins from the new state [rl_agents/agents/tree_search/abstract.py:189-193]().
*   **`subtree`**: The child node corresponding to the chosen action becomes the new root, preserving existing search statistics for the current trajectory [rl_agents/agents/tree_search/abstract.py:195-206]().

The `receding_horizon` configuration determines how often the agent replans. If `receding_horizon` is 1, the agent replans at every step. If greater than 1, it follows the previously computed `get_plan()` sequence until the horizon is exhausted [rl_agents/agents/tree_search/abstract.py:70-82]().

### 3. Traversal and `get_plan`
Once the budget is exhausted, the agent calls `get_plan()` to extract the best sequence of actions. This is performed by recursively following the `selection_rule()` from the root node without further exploration [rl_agents/agents/tree_search/abstract.py:143-156]().

Title: Node Lifecycle and Planning Flow
```mermaid
sequenceDiagram
    participant A as AbstractTreeSearchAgent
    participant P as AbstractPlanner
    participant N as Node (Root)
    participant E as Environment

    A->>P: plan(state, observation)
    loop Budget
        P->>P: run()
        P->>N: sampling_rule()
        P->>E: step(action)
        E-->>P: next_state, reward
        P->>N: update_branch(total_reward)
    end
    P->>N: get_plan()
    N-->>A: action_sequence
    A->>E: act(action_sequence[0])
```
Sources: [rl_agents/agents/tree_search/abstract.py:49-68](), [rl_agents/agents/tree_search/abstract.py:133-162](), [rl_agents/agents/tree_search/mcts.py:132-159]()

---

## Visualization and Debugging

The framework provides two primary ways to visualize the search process:

### TreeGraphics (Pygame)
Used for real-time visualization during experiment execution.
*   **`display`**: Draws the tree on a pygame surface [rl_agents/agents/tree_search/graphics.py:19-32]().
*   **Node Coloring**: Nodes are colored based on their value using a colormap (e.g., `jet_r`), normalized by the maximum possible return $1/(1-\gamma)$ [rl_agents/agents/tree_search/graphics.py:86-91]().
*   **Selection Path**: The path currently identified as the "best" is highlighted with a red border [rl_agents/agents/tree_search/graphics.py:61-62]().

### TreePlot (Matplotlib)
Used for generating high-quality static plots (PDF/PNG) or logging to Tensorboard.
*   **`plot`**: Generates a tree structure where edge widths are proportional to the visit `count` of the child nodes [rl_agents/agents/tree_search/graphics.py:122-148]().
*   **`plot_to_writer`**: Exports the tree visualization to a SummaryWriter (Tensorboard) [rl_agents/agents/tree_search/graphics.py:150-166]().

Sources: [rl_agents/agents/tree_search/graphics.py:11-167](), [rl_agents/agents/tree_search/abstract.py:104-106]()

---

## Implementation Reference

### Key Classes

| Class | File | Description |
| :--- | :--- | :--- |
| `AbstractTreeSearchAgent` | [rl_agents/agents/tree_search/abstract.py:15]() | Base agent class. Handles environment preprocessing and receding horizon logic. |
| `AbstractPlanner` | [rl_agents/agents/tree_search/abstract.py:109]() | Base planner class. Defines the `plan`, `run`, and `step_tree` interface. |
| `Node` | [rl_agents/agents/tree_search/abstract.py:212]() | Base tree node. Manages `children` dict and `count`. |
| `DeterministicNode` | [rl_agents/agents/tree_search/deterministic.py:9]() | Specialized node for deterministic MDPs; tracks `value_upper` and `value_lower` bounds. |
| `GraphNode` | [rl_agents/agents/tree_search/graph_based.py:12]() | Node for graph-based planning where states can be reached via multiple paths (state aggregation). |

### Configuration Schema
Common configuration parameters for tree search agents [rl_agents/agents/tree_search/abstract.py:35-41](), [rl_agents/agents/tree_search/abstract.py:119-122]():

```json
{
    "budget": 500,
    "gamma": 0.8,
    "receding_horizon": 1,
    "step_strategy": "reset",
    "display_tree": false,
    "env_preprocessors": [],
    "terminal_reward": 0
}
```

Sources: [rl_agents/agents/tree_search/abstract.py:35-41](), [rl_agents/agents/tree_search/abstract.py:119-122](), [rl_agents/agents/tree_search/deterministic.py:9-19](), [rl_agents/agents/tree_search/graph_based.py:12-21]()

---

# Page: Tree Search: MCTS Variants

# Tree Search: MCTS Variants

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/cross_entropy_method/cem.py](rl_agents/agents/cross_entropy_method/cem.py)
- [rl_agents/agents/tree_search/abstract.py](rl_agents/agents/tree_search/abstract.py)
- [rl_agents/agents/tree_search/brue.py](rl_agents/agents/tree_search/brue.py)
- [rl_agents/agents/tree_search/deterministic.py](rl_agents/agents/tree_search/deterministic.py)
- [rl_agents/agents/tree_search/graphics.py](rl_agents/agents/tree_search/graphics.py)
- [rl_agents/agents/tree_search/mcts.py](rl_agents/agents/tree_search/mcts.py)
- [rl_agents/agents/tree_search/mcts_dpw.py](rl_agents/agents/tree_search/mcts_dpw.py)
- [rl_agents/agents/tree_search/mcts_with_prior.py](rl_agents/agents/tree_search/mcts_with_prior.py)
- [rl_agents/agents/tree_search/trailblazer.py](rl_agents/agents/tree_search/trailblazer.py)
- [scripts/configs/DummyEnv/agents/brue.json](scripts/configs/DummyEnv/agents/brue.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/baseline.json](scripts/configs/HighwayEnv/agents/MCTSAgent/baseline.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/iterations10.json](scripts/configs/HighwayEnv/agents/MCTSAgent/iterations10.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/iterations100.json](scripts/configs/HighwayEnv/agents/MCTSAgent/iterations100.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/iterations20.json](scripts/configs/HighwayEnv/agents/MCTSAgent/iterations20.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/iterations50.json](scripts/configs/HighwayEnv/agents/MCTSAgent/iterations50.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/iterations75.json](scripts/configs/HighwayEnv/agents/MCTSAgent/iterations75.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/step_prior.json](scripts/configs/HighwayEnv/agents/MCTSAgent/step_prior.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/step_reset.json](scripts/configs/HighwayEnv/agents/MCTSAgent/step_reset.json)
- [scripts/configs/HighwayEnv/agents/MCTSAgent/step_subtree.json](scripts/configs/HighwayEnv/agents/MCTSAgent/step_subtree.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/vi_prior.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/vi_prior.json)
- [tests/agents/dqn/test_dqn_pytorch.py](tests/agents/dqn/test_dqn_pytorch.py)
- [tests/agents/tree_search/test_mcts.py](tests/agents/tree_search/test_mcts.py)
- [tests/trainer/test_evaluation.py](tests/trainer/test_evaluation.py)

</details>



This page covers the diverse set of Monte Carlo Tree Search (MCTS) implementations within the `rl-agents` framework. These agents extend the base planning abstractions to handle various environment types, including stochastic transitions, continuous action spaces, and cases where prior knowledge from neural networks or value iteration can guide the search.

## MCTSAgent and Core MCTS

The `MCTSAgent` is the standard implementation of Monte Carlo Tree Search using the Upper Confidence Tree (UCT) algorithm. It manages the lifecycle of a search tree through selection, expansion, evaluation (rollout), and backpropagation.

### Key Components
*   **Prior Policy**: Used during node expansion to initialize child probabilities [rl_agents/agents/tree_search/mcts.py:109-110]().
*   **Rollout Policy**: Used to estimate the value of leaf nodes by simulating trajectories until the horizon is reached [rl_agents/agents/tree_search/mcts.py:160-169]().
*   **Closed-Loop Planning**: If `closed_loop` is enabled, nodes are associated with observations, allowing the planner to react to environment transitions during the search [rl_agents/agents/tree_search/mcts.py:125-126]().

### MCTS Execution Flow
The `MCTS.run()` method executes a single simulation from the current root [rl_agents/agents/tree_search/mcts.py:132-158]().

1.  **Selection**: Traverses the existing tree using a `sampling_rule` (typically UCB1) until a leaf node or terminal state is reached.
2.  **Expansion**: If the node is not terminal and has not been expanded, it creates children for available actions.
3.  **Evaluation**: Calls `evaluate()` to perform a rollout from the leaf using the `rollout_policy`.
4.  **Backpropagation**: Updates the statistics (visit count and value) of all nodes in the traversed branch via `update_branch()`.

### Configuration and Step Strategies
The agent supports different strategies for advancing the tree after an action is taken in the real environment:
*   **`reset`**: Discards the tree and starts fresh at each step [rl_agents/agents/tree_search/abstract.py:189-193]().
*   **`subtree`**: Retains the branch corresponding to the chosen action, preserving statistics for future planning [rl_agents/agents/tree_search/abstract.py:195-206]().

**Sources:** [rl_agents/agents/tree_search/mcts.py:12-19](), [rl_agents/agents/tree_search/mcts.py:100-127](), [rl_agents/agents/tree_search/abstract.py:172-188]().

---

## MCTS with Prior Policy (DQN/VI Guided)

The `MCTSWithPriorPolicyAgent` leverages a secondary `StochasticAgent` (like a `DQNAgent` or `ValueIterationAgent`) to bias the search. Instead of uniform priors, the search tree is initialized with probabilities from the pre-trained model [rl_agents/agents/tree_search/mcts_with_prior.py:8-12]().

### Integration Logic
*   **Initialization**: It wraps a `prior_agent` defined in the configuration [rl_agents/agents/tree_search/mcts_with_prior.py:23-24]().
*   **Policy Mapping**: The `agent_policy_available` method queries the prior agent for an action distribution, which then serves as both the `prior_policy` and `rollout_policy` for the MCTS planner [rl_agents/agents/tree_search/mcts_with_prior.py:31-32](), [rl_agents/agents/tree_search/mcts_with_prior.py:55-62]().

**Sources:** [rl_agents/agents/tree_search/mcts_with_prior.py:8-45](), [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/vi_prior.json:1-10]().

---

## MCTS-DPW (Double Progressive Widening)

For environments with continuous action or state spaces, standard MCTS fails as the branching factor becomes infinite. `MCTSDPW` implements Double Progressive Widening to artificially limit the branching factor as a function of the node visit count [rl_agents/agents/tree_search/mcts_dpw.py:29-33]().

### Widening Mechanism
The planner introduces two types of nodes to handle stochasticity:
1.  **DecisionNode**: Represents a state where the agent chooses an action. It uses progressive widening on actions: a new action is only sampled if $k_{action} \cdot N^\alpha_{action} > |children|$ [rl_agents/agents/tree_search/mcts_dpw.py:121-127]().
2.  **ChanceNode**: Represents the environment's stochastic response to an action. It uses progressive widening on states (observations) to handle large/continuous observation spaces [rl_agents/agents/tree_search/mcts_dpw.py:171-182]().

**Sources:** [rl_agents/agents/tree_search/mcts_dpw.py:96-105](), [rl_agents/agents/tree_search/mcts_dpw.py:157-166]().

---

## BRUE (Best Recommendation with Uniform Exploration)

`BRUE` is a variant of MCTS designed for the "Best Arm Identification" setting in trees. Unlike UCT, which balances exploration and exploitation to maximize cumulative reward, BRUE uses uniform exploration to find the action with the highest estimated value at the root [rl_agents/agents/tree_search/brue.py:11-14]().

### Algorithm Flow
*   **Uniform Rollout**: Samples actions uniformly at random during the search phase to explore all branches equally [rl_agents/agents/tree_search/brue.py:24-33]().
*   **Estimation**: Estimates the value of a state node by greedily following the best estimated actions in the current tree [rl_agents/agents/tree_search/brue.py:52-64]().
*   **Recommendation**: The `selection_rule` at the root returns the action with the highest average value [rl_agents/agents/tree_search/brue.py:88-91]().

**Sources:** [rl_agents/agents/tree_search/brue.py:15-71]().

---

## Trailblazer

`Trailblazer` is a theoretically grounded planning algorithm for infinite-horizon MDPs. It uses a recursive structure of `MaxNode` and `AvgNode` to compute an $\epsilon$-optimal policy with high probability [rl_agents/agents/tree_search/trailblazer.py:95-99]().

*   **MaxNode**: Corresponds to the agent's choice. It eliminates sub-optimal actions based on upper confidence bounds until only one candidate remains or the target precision is reached [rl_agents/agents/tree_search/trailblazer.py:7-18](), [rl_agents/agents/tree_search/trailblazer.py:20-40]().
*   **AvgNode**: Corresponds to the environment's transition. It samples next states and recursively calls `MaxNode` on them [rl_agents/agents/tree_search/trailblazer.py:47-62]().

**Sources:** [rl_agents/agents/tree_search/trailblazer.py:6-114]().

---

## System Architecture Diagrams

### Class Hierarchy: MCTS Variants
This diagram shows how different MCTS implementations inherit from the base planner and node classes.

```mermaid
classDiagram
    class AbstractPlanner {
        <<abstract>>
        +root: Node
        +plan(state, observation)
        +step_tree(actions)
    }
    class MCTS {
        +prior_policy
        +rollout_policy
        +run(state, observation)
    }
    class MCTSDPW {
        +config: k_state, alpha_state
    }
    class OLOP {
        +allocation(budget, gamma)
    }
    class BRUE {
        +rollout(state, observation)
    }

    AbstractPlanner <|-- MCTS
    MCTS <|-- MCTSDPW
    AbstractPlanner <|-- OLOP
    OLOP <|-- BRUE

    class Node {
        +parent: Node
        +children: dict
        +count: int
        +get_value()
    }
    class MCTSNode {
        +value: float
        +selection_strategy()
    }
    class DecisionNode {
        +k_action: float
    }
    class ChanceNode {
        +k_state: float
    }

    Node <|-- MCTSNode
    MCTSNode <|-- DecisionNode
    MCTSNode <|-- ChanceNode
```
**Sources:** [rl_agents/agents/tree_search/abstract.py:109-113](), [rl_agents/agents/tree_search/mcts.py:100-104](), [rl_agents/agents/tree_search/mcts_dpw.py:29-34](), [rl_agents/agents/tree_search/brue.py:11-16](), [rl_agents/agents/tree_search/mcts_dpw.py:96-101](), [rl_agents/agents/tree_search/mcts_dpw.py:157-162]().

### Sequence: MCTS Simulation Cycle
This diagram maps the natural language steps of an MCTS iteration to the specific method calls in the code.

```mermaid
sequenceDiagram
    participant A as MCTSAgent
    participant P as MCTS (Planner)
    participant N as MCTSNode (Root)
    participant E as Environment (State)

    A->>P: plan(state, observation)
    loop budget
        P->>P: run(state, observation)
        Note over P, N: Selection Phase
        P->>N: sampling_rule(temperature)
        N-->>P: action
        
        Note over P, E: Expansion/Simulation
        P->>P: step(state, action)
        P->>E: state.step(action)
        
        Note over P, N: Backpropagation
        P->>N: update_branch(total_reward)
        N->>N: update(reward)
    end
    P->>P: get_plan()
    P-->>A: action_sequence
```
**Sources:** [rl_agents/agents/tree_search/mcts.py:132-158](), [rl_agents/agents/tree_search/abstract.py:62-63](), [rl_agents/agents/tree_search/abstract.py:158-161](), [rl_agents/agents/tree_search/mcts.py:144-148]().

---

# Page: Tree Search: Optimistic & Open-Loop Planners

# Tree Search: Optimistic & Open-Loop Planners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/tree_search/abstract.py](rl_agents/agents/tree_search/abstract.py)
- [rl_agents/agents/tree_search/deterministic.py](rl_agents/agents/tree_search/deterministic.py)
- [rl_agents/agents/tree_search/graphics.py](rl_agents/agents/tree_search/graphics.py)
- [rl_agents/agents/tree_search/mcts.py](rl_agents/agents/tree_search/mcts.py)
- [rl_agents/agents/tree_search/mdp_gape.py](rl_agents/agents/tree_search/mdp_gape.py)
- [rl_agents/agents/tree_search/olop.py](rl_agents/agents/tree_search/olop.py)
- [rl_agents/agents/tree_search/platypoos.py](rl_agents/agents/tree_search/platypoos.py)
- [rl_agents/agents/tree_search/sparse_sampling.py](rl_agents/agents/tree_search/sparse_sampling.py)
- [rl_agents/utils.py](rl_agents/utils.py)
- [scripts/configs/DummyEnv/agents/kl-olop.json](scripts/configs/DummyEnv/agents/kl-olop.json)
- [scripts/configs/DummyEnv/agents/mdp-gape.json](scripts/configs/DummyEnv/agents/mdp-gape.json)
- [scripts/configs/FiniteMDPEnv/agents/sparse_sampling.json](scripts/configs/FiniteMDPEnv/agents/sparse_sampling.json)
- [scripts/configs/HighwayEnv/agents/DeterministicPlannerAgent/baseline.json](scripts/configs/HighwayEnv/agents/DeterministicPlannerAgent/baseline.json)
- [scripts/configs/HighwayEnv/agents/MDPGapEAgent/baseline.json](scripts/configs/HighwayEnv/agents/MDPGapEAgent/baseline.json)
- [scripts/configs/HighwayEnv/agents/OLOPAgent/benchmark_ucb.json](scripts/configs/HighwayEnv/agents/OLOPAgent/benchmark_ucb.json)
- [scripts/configs/HighwayEnv/agents/OLOPAgent/kl-olop-1.json](scripts/configs/HighwayEnv/agents/OLOPAgent/kl-olop-1.json)
- [scripts/configs/HighwayEnv/agents/OLOPAgent/kl-olop.json](scripts/configs/HighwayEnv/agents/OLOPAgent/kl-olop.json)
- [scripts/configs/HighwayEnv/agents/OLOPAgent/laplace.json](scripts/configs/HighwayEnv/agents/OLOPAgent/laplace.json)
- [scripts/configs/HighwayEnv/agents/OLOPAgent/olop.json](scripts/configs/HighwayEnv/agents/OLOPAgent/olop.json)
- [scripts/configs/HighwayEnv/agents/PlaTyPOOSAgent/baseline.json](scripts/configs/HighwayEnv/agents/PlaTyPOOSAgent/baseline.json)
- [tests/agents/test_utils.py](tests/agents/test_utils.py)

</details>



This section covers a family of tree search planners that rely on optimistic exploration, open-loop planning (planning sequences of actions rather than closed-loop policies), and Best-Arm Identification (BAI). These agents typically operate by maintaining value bounds (upper and lower) or confidence intervals to guide the search toward promising branches.

## Overview of Optimistic Planners

Optimistic planners aim to minimize regret or identify the best action by exploring branches that have the highest potential value (Upper Confidence Bound).

### Deterministic Planning (OPD)
The `DeterministicPlannerAgent` [rl_agents/agents/tree_search/deterministic.py:135-140]() implements Optimistic Planning in Deterministic MDPs (OPD). It assumes the environment transitions and rewards are deterministic.

*   **Logic**: It expands the leaf node with the highest `value_upper` [rl_agents/agents/tree_search/deterministic.py:110-113]().
*   **Value Bounds**: 
    *   `value_lower`: The sum of discounted rewards collected from the root to the node [rl_agents/agents/tree_search/deterministic.py:52-52]().
    *   `value_upper`: The `value_lower` plus the maximum possible remaining reward (assuming $R_{max}=1$) over an infinite horizon [rl_agents/agents/tree_search/deterministic.py:53-53]().
*   **Backpropagation**: Values are backed up to the root using the Bellman operator $V(s) = \max_a Q(s,a)$ [rl_agents/agents/tree_search/deterministic.py:74-80]().

### Open-Loop Optimistic Planning (OLOP)
The `OLOPAgent` (using the `OLOP` planner [rl_agents/agents/tree_search/olop.py:11-15]()) handles stochastic environments by treating action sequences as arms in a multi-armed bandit problem.

*   **Budget Allocation**: OLOP splits a total computational `budget` into $M$ episodes of fixed horizon $L$ [rl_agents/agents/tree_search/olop.py:51-62]().
*   **Selection**: It selects the path to a leaf with the highest upper bound. The bounds are updated based on empirical rewards collected across multiple simulations of the same action sequence [rl_agents/agents/tree_search/olop.py:64-92]().
*   **Upper Bounds**: Supports Hoeffding bounds and Kullback-Leibler (KL) bounds [rl_agents/agents/tree_search/olop.py:25-30]().

### Best-Arm Identification (MDP-GapE)
`MDPGapE` [rl_agents/agents/tree_search/mdp_gape.py:11-14]() is designed for Best-Arm Identification. Unlike OLOP, which minimizes regret, MDP-GapE seeks to identify the optimal action with a specific confidence level.

*   **Stopping Rule**: Planning continues until the gap between the upper bound of the "challenger" arm and the lower bound of the "best" arm is smaller than a configured `accuracy` ($\epsilon$) [rl_agents/agents/tree_search/mdp_gape.py:100-101]().
*   **Structure**: It uses `DecisionNode` [rl_agents/agents/tree_search/mdp_gape.py:134]() and `ChanceNode` [rl_agents/agents/tree_search/mdp_gape.py:246]() to model the stochasticity of the MDP.

Sources: [rl_agents/agents/tree_search/deterministic.py](), [rl_agents/agents/tree_search/olop.py](), [rl_agents/agents/tree_search/mdp_gape.py]()

---

## Technical Implementation & Data Flow

### Planning Lifecycle
The following diagram illustrates the data flow for an optimistic planner (e.g., `OLOP` or `OPD`) during the `plan` phase.

**Planner Execution Flow**
```mermaid
graph TD
    subgraph "Agent Level"
        A["AbstractTreeSearchAgent.plan()"] --> B["AbstractPlanner.plan()"]
    end

    subgraph "Planner Level"
        B --> C{"Budget Remaining?"}
        C -- "Yes" --> D["Planner.run()"]
        D --> E["Node Selection (UCB)"]
        E --> F["Environment Step (Simulation)"]
        F --> G["Node Update & Backup"]
        G --> C
        C -- "No" --> H["AbstractPlanner.get_plan()"]
    end

    subgraph "Selection Logic"
        H --> I["Traverse root via selection_rule()"]
    end
```
Sources: [rl_agents/agents/tree_search/abstract.py:49-68](), [rl_agents/agents/tree_search/olop.py:64-92](), [rl_agents/agents/tree_search/deterministic.py:106-115]()

### Key Classes and Roles

| Class | File | Responsibility |
| :--- | :--- | :--- |
| `DeterministicNode` | `deterministic.py` | Maintains `value_lower` and `value_upper` for deterministic paths. |
| `OLOPNode` | `olop.py` | Tracks `cumulative_reward` and `count` to compute UCBs for stochastic sequences. |
| `DecisionNode` | `mdp_gape.py` | Represents a state where the agent chooses an action; tracks $B$-values. |
| `ChanceNode` | `mdp_gape.py` | Represents the environment's stochastic transition after an action. |
| `PlaTyPOOS` | `platypoos.py` | Implements "Planning with y Plus an Online Optimization Strategy" using a layered exploration approach. |

Sources: [rl_agents/agents/tree_search/deterministic.py:9-20](), [rl_agents/agents/tree_search/olop.py:103-125](), [rl_agents/agents/tree_search/mdp_gape.py:134-154](), [rl_agents/agents/tree_search/platypoos.py:11-15]()

---

## KL-Divergence and Value Bounds

Several planners (KL-OLOP, MDP-GapE) utilize Kullback-Leibler divergence to produce tighter confidence intervals than standard Hoeffding bounds.

### KL Upper Confidence Bound
The function `kl_upper_bound` [rl_agents/utils.py:123-148]() computes the UCB by solving a convex optimization problem:
$$\text{UCB} = \max \{ q \in [p, 1] : d(p, q) \le \frac{\text{threshold}}{n} \}$$
where $d(p, q)$ is the Bernoulli KL-divergence [rl_agents/utils.py:89-107]().

**KL-UCB Computation Flow**
```mermaid
graph LR
    Input["_sum, count, threshold"] --> Mu["mu = _sum / count"]
    Mu --> Opt["Newton Iteration"]
    Opt --> Div["bernoulli_kullback_leibler"]
    Div --> Result["Upper Bound (q)"]
```
Sources: [rl_agents/utils.py:123-148](), [tests/agents/test_utils.py:28-40]()

---

## Configuration and Budgeting

Optimistic planners require careful allocation of the computational budget (number of environment interactions allowed per decision).

### OLOP Budget Allocation
OLOP automatically calculates the optimal `horizon` ($L$) and number of `episodes` ($M$) based on the provided `budget` and discount factor `gamma` [rl_agents/agents/tree_search/olop.py:46-62]().
*   **Formula**: $L = \lceil \frac{\log M}{2 \log(1/\gamma)} \rceil$ [rl_agents/agents/tree_search/olop.py:43-44]().

### Example Configurations
*   **KL-OLOP**: Uses `kullback-leibler` type for `upper_bound` with a threshold based on `log(time)` [scripts/configs/DummyEnv/agents/kl-olop.json:6-9]().
*   **MDP-GapE**: Configures `accuracy` and `confidence` parameters for the BAI stopping rule [rl_agents/agents/tree_search/mdp_gape.py:21-40]().

Sources: [rl_agents/agents/tree_search/olop.py:51-62](), [scripts/configs/DummyEnv/agents/kl-olop.json](), [rl_agents/agents/tree_search/mdp_gape.py:21-40]()

## Visualization
Planners inheriting from `AbstractTreeSearchAgent` support tree visualization via `TreeGraphics` [rl_agents/agents/tree_search/graphics.py:11]().
*   **Nodes**: Rendered with colors representing their estimated value [rl_agents/agents/tree_search/graphics.py:86-91]().
*   **Structure**: The `TreePlot` class can export the expanded tree to Tensorboard via `plot_to_writer` [rl_agents/agents/tree_search/graphics.py:150-166]().

Sources: [rl_agents/agents/tree_search/graphics.py](), [rl_agents/agents/tree_search/abstract.py:104-106]()

---

# Page: Tree Search: Graph-Based Planners

# Tree Search: Graph-Based Planners

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/tree_search/graph_based.py](rl_agents/agents/tree_search/graph_based.py)
- [rl_agents/agents/tree_search/graph_based_stochastic.py](rl_agents/agents/tree_search/graph_based_stochastic.py)
- [rl_agents/agents/tree_search/state_aware.py](rl_agents/agents/tree_search/state_aware.py)
- [scripts/configs/DummyEnv/gridenv_stoch.json](scripts/configs/DummyEnv/gridenv_stoch.json)
- [scripts/configs/GridWorld/agents/kl-olop-1.json](scripts/configs/GridWorld/agents/kl-olop-1.json)
- [scripts/configs/GridWorld/agents/kl-olop.json](scripts/configs/GridWorld/agents/kl-olop.json)
- [scripts/configs/GridWorld/agents/laplace.json](scripts/configs/GridWorld/agents/laplace.json)
- [scripts/configs/GridWorld/agents/olop.json](scripts/configs/GridWorld/agents/olop.json)
- [scripts/configs/GridWorld/agents/opd.json](scripts/configs/GridWorld/agents/opd.json)
- [scripts/configs/GridWorld/agents/state-aware.json](scripts/configs/GridWorld/agents/state-aware.json)
- [scripts/configs/GridWorld/agents/uct.json](scripts/configs/GridWorld/agents/uct.json)
- [scripts/configs/GridWorld/collect_stochastic.json](scripts/configs/GridWorld/collect_stochastic.json)
- [scripts/configs/GridWorld/empty.json](scripts/configs/GridWorld/empty.json)
- [scripts/planners_visualization.py](scripts/planners_visualization.py)
- [utils/envs/dynamics.py](utils/envs/dynamics.py)
- [utils/envs/gridenv.py](utils/envs/gridenv.py)

</details>



This page covers the family of graph-based planning agents that extend traditional tree search by recognizing and aggregating identical states. Unlike standard tree search, which may explore the same state multiple times through different paths, these planners maintain a Directed Acyclic Graph (DAG) or a state-aware tree to improve efficiency and value propagation.

## Graph-Based Planning Overview

Graph-based planners in `rl-agents` leverage state observations to detect cycles and reconverging paths. They use techniques like **Partial Value Iteration** and **State Aggregation** to propagate value bounds across the graph.

### Core Architecture

The following diagram illustrates the relationship between the graph-based agent classes and their internal planner/node components.

**Graph-Based Agent Structure**
```mermaid
graph TD
    subgraph "Agents"
        GBPA["GraphBasedPlannerAgent"]
        SAPA["StateAwarePlannerAgent"]
        SGBPA["StochasticGraphBasedPlannerAgent"]
    end

    subgraph "Planners"
        GBP["GraphBasedPlanner"]
        SAP["StateAwarePlanner"]
        SGBP["StochasticGraphBasedPlanner"]
    end

    subgraph "Nodes"
        GN["GraphNode"]
        SAN["StateAwareNode"]
        GDN["GraphDecisionNode"]
        GCN["GraphChanceNode"]
    end

    GBPA --> GBP
    GBP --> GN
    SAPA --> SAP
    SAP --> SAN
    SGBPA --> GBP
    SGBP --> GDN
    SGBP --> GCN
```
Sources: [rl_agents/agents/tree_search/graph_based.py:12-150](), [rl_agents/agents/tree_search/state_aware.py:10-138](), [rl_agents/agents/tree_search/graph_based_stochastic.py:15-180]()

---

## GraphBasedPlannerAgent

The `GraphBasedPlannerAgent` implements a planner that explicitly builds a graph where each node corresponds to a unique state observation.

### Implementation Details
- **Node Management**: The `GraphBasedPlanner` maintains a dictionary `self.nodes` [rl_agents/agents/tree_search/graph_based.py:89]() mapping state strings to `GraphNode` instances.
- **Value Bounds**: Each `GraphNode` maintains `value_lower` and `value_upper` bounds [rl_agents/agents/tree_search/graph_based.py:17-18]().
- **Optimistic Sampling**: It uses an optimistic sampling rule [rl_agents/agents/tree_search/graph_based.py:22-30]() to explore actions that maximize the upper value bound.

### Partial Value Iteration
When a node is expanded, the agent performs a **Partial Value Iteration** [rl_agents/agents/tree_search/graph_based.py:66-79](). This process propagates updated value bounds backwards through the `parents` set of each node until the change in value is below a configured `accuracy` threshold [rl_agents/agents/tree_search/graph_based.py:77]().

Sources: [rl_agents/agents/tree_search/graph_based.py:12-151]()

---

## StateAwarePlannerAgent

The `StateAwarePlannerAgent` is designed for deterministic MDPs where multiple tree paths might lead to the same state. It extends the `DeterministicPlannerAgent` (OPD) by tracking state occurrences across the tree.

### Key Mechanisms
1.  **State Aggregation**: It stores a mapping `state_nodes` [rl_agents/agents/tree_search/state_aware.py:80]() that links a single observation to all tree nodes representing that state.
2.  **Global State Values**: It maintains `state_values` [rl_agents/agents/tree_search/state_aware.py:82](), which are the best known upper confidence bounds for a given observation across the entire search tree.
3.  **Pruning**: The `prune()` function [rl_agents/agents/tree_search/state_aware.py:28-41]() removes suboptimal leaves if another path to the same state is found to be strictly better (higher value bound and lower or equal depth).
4.  **Backup to Root**: When a node is updated, the change is propagated not just to its direct parent, but potentially to all "neighbor" nodes in the tree that share the same observation [rl_agents/agents/tree_search/state_aware.py:59-63]().

**State-Aware Value Flow**
```mermaid
sequenceDiagram
    participant P as StateAwarePlanner
    participant N as StateAwareNode
    participant SN as state_nodes (Map)
    participant SV as state_values (Map)

    P->>N: expand()
    N->>N: update(observation)
    N->>SN: append(self)
    N->>P: backup_to_root()
    P->>SV: update_value(observation, backup)
    SV-->>P: delta
    alt delta > accuracy
        P->>SN: get_neighbours(observation)
        SN-->>P: neighbour_list
        P->>N: queue.append(neighbour.parent)
    end
```
Sources: [rl_agents/agents/tree_search/state_aware.py:10-131]()

---

## StochasticGraphBasedPlannerAgent

This agent (referred to as **GBOP** in visualizations [scripts/planners_visualization.py:81]()) handles stochastic environments by alternating between Decision Nodes and Chance Nodes.

### Node Types
- **GraphDecisionNode**: Represents a state $s$. It stores visit counts $N(s)$ and handles action selection [rl_agents/agents/tree_search/graph_based_stochastic.py:15-31]().
- **GraphChanceNode**: Represents a state-action pair $(s, a)$. It tracks the empirical transition distribution $\hat{p}(s'|s, a)$ [rl_agents/agents/tree_search/graph_based_stochastic.py:133-143]().

### Matrix Value Iteration
In stochastic graphs, value iteration involves solving for expectations. The agent uses `kl_upper_bound` [rl_agents/agents/tree_search/graph_based_stochastic.py:79-82]() to compute optimistic rewards and transition probabilities.

### Configuration Example
The agent is typically configured with a KL-divergence threshold for both rewards and transitions:
```json
{
    "upper_bound": {
        "type": "kullback-leibler",
        "threshold": "0*np.log(time)",
        "transition_threshold": "0*np.log(time)"
    },
    "max_next_states_count": 1,
    "accuracy": 1e-2
}
```
Sources: [rl_agents/agents/tree_search/graph_based_stochastic.py:15-130](), [scripts/planners_visualization.py:81-92]()

---

## Comparison and Visualization

The `planners_visualization.py` script provides utilities to compare these graph-based planners against standard tree searchers like UCT or OLOP.

| Agent Class | MDP Type | Key Feature |
| :--- | :--- | :--- |
| `DeterministicPlannerAgent` (OPD) | Deterministic | Standard Tree (no aggregation) |
| `StateAwarePlannerAgent` (GBOP-T) | Deterministic | Tree with state-based pruning/backups |
| `GraphBasedPlannerAgent` (GBOP-D) | Deterministic | Pure DAG construction |
| `StochasticGraphBasedPlannerAgent` (GBOP) | Stochastic | DAG with Chance Nodes & KL-bounds |

Sources: [scripts/planners_visualization.py:66-92](), [rl_agents/agents/tree_search/state_aware.py:133-138]()

---

# Page: Cross-Entropy Method (CEM)

# Cross-Entropy Method (CEM)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/cross_entropy_method/__init__.py](rl_agents/agents/cross_entropy_method/__init__.py)
- [rl_agents/agents/cross_entropy_method/pytorch.py](rl_agents/agents/cross_entropy_method/pytorch.py)
- [rl_agents/agents/deep_q_network/__init__.py](rl_agents/agents/deep_q_network/__init__.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [scripts/configs/HighwayEnv/agents/CEMAgent/cem.json](scripts/configs/HighwayEnv/agents/CEMAgent/cem.json)
- [scripts/configs/HighwayEnv/agents/RandomUniformAgent/random.json](scripts/configs/HighwayEnv/agents/RandomUniformAgent/random.json)
- [scripts/configs/HighwayEnv/env_continuous.json](scripts/configs/HighwayEnv/env_continuous.json)
- [scripts/configs/ParkingEnv/OpenLoopAgent/baseline.json](scripts/configs/ParkingEnv/OpenLoopAgent/baseline.json)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/ParkingEnv/env.json](scripts/configs/ParkingEnv/env.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



The Cross-Entropy Method (CEM) is a sampling-based planning algorithm designed for optimization in continuous action spaces. In the context of reinforcement learning, it treats the selection of an optimal action sequence as an iterative importance sampling problem. Sequences of actions are drawn from a parameterized distribution (typically Gaussian), and this distribution is refined over several iterations to concentrate its probability mass around the most promising trajectories [rl_agents/agents/cross_entropy_method/cem.py:150-156]().

## Overview

The `CEMAgent` leverages the environment as an oracle dynamics and reward model to evaluate candidate action sequences. It is particularly suited for environments with continuous control requirements, such as the `ParkingEnv` or `Pendulum-v0` [rl_agents/agents/cross_entropy_method/cem.py:154-155]().

### Key Characteristics
*   **Continuous Action Support**: Specifically designed for environments where actions are vectors of real numbers [rl_agents/agents/cross_entropy_method/cem.py:154-155]().
*   **Iterative Refinement**: The agent does not simply sample once; it performs multiple iterations to narrow down the search space [rl_agents/agents/cross_entropy_method/cem.py:150-152]().
*   **Look-ahead Planning**: The agent plans over a fixed `horizon`, considering the cumulative reward of action sequences [scripts/configs/HighwayEnv/agents/CEMAgent/cem.json:3-6]().

---

## Implementation Details

The implementation is centered around the `CEMAgent` class, which manages the planning loop and distribution updates.

### Iterative Selection Logic
For every decision step, the agent performs the following process:
1.  **Initialize**: A prior Gaussian distribution is defined for a sequence of actions over the specified `horizon`.
2.  **Sample**: A number of `candidates` (action sequences) are drawn from the current distribution.
3.  **Evaluate**: Each candidate sequence is executed in a copy of the environment to compute its total return.
4.  **Refine**: The `top_k` (or `top_candidates`) performing sequences are selected.
5.  **Update**: The mean and variance of the Gaussian distribution are updated to match the statistics of these top candidates.
6.  **Repeat**: This is performed for a set number of `iterations`.

### Code Entity Mapping: CEM Planning Flow
The following diagram illustrates how the `CEMAgent` interacts with its configuration and the environment during the planning phase.

**CEM Planning Data Flow**
```mermaid
graph TD
    subgraph "CEMAgent Planning [rl_agents/agents/cross_entropy_method/cem.py]"
        A["plan(observation)"] --> B["Initialize Gaussian Dist"]
        B --> C["Loop: iterations"]
        C --> D["sample_candidates()"]
        D --> E["evaluate_trajectories(env_copy)"]
        E --> F["select_top_k(top_candidates)"]
        F --> G["update_distribution_stats()"]
        G -- "refined dist" --> C
        C -- "final mean" --> H["Return first action"]
    end

    subgraph "Configuration [scripts/configs/ParkingEnv/cem.json]"
        I["horizon"] -.-> B
        J["candidates"] -.-> D
        K["iterations"] -.-> C
        L["top_candidates"] -.-> F
    end
```
Sources: [rl_agents/agents/cross_entropy_method/cem.py:150-156](), [scripts/configs/ParkingEnv/cem.json:1-7]()

---

## Configuration

The `CEMAgent` behavior is highly dependent on its search budget, defined by the number of candidates and iterations.

### Parameters
| Parameter | Description | Typical Value |
| :--- | :--- | :--- |
| `horizon` | The length of the action sequence (look-ahead). | 3 - 5 |
| `iterations` | How many times the distribution is refined per step. | 3 - 10 |
| `candidates` | Total number of sequences sampled per iteration. | 10 - 50 |
| `top_candidates` | The number of best-performing samples used for the update (the "Elite" set). | 4 - 10 |

### Example JSON Configuration
In the `ParkingEnv`, which requires precise continuous steering and acceleration, the configuration is more intensive:
```json
{
    "__class__": "<class 'rl_agents.agents.cross_entropy_method.cem.CEMAgent'>",
    "horizon": 4,
    "iterations": 10,
    "candidates": 50,
    "top_candidates": 5
}
```
Sources: [scripts/configs/ParkingEnv/cem.json:1-7](), [scripts/configs/HighwayEnv/agents/CEMAgent/cem.json:1-7]()

---

## Integration with Environments

`CEMAgent` is frequently used with `highway-env` environments that provide a `ContinuousAction` space.

### System Architecture: Agent-Environment Interaction
The diagram below shows the relationship between the `CEMAgent` and the continuous action wrappers of the environment.

**CEM System Architecture**
```mermaid
graph LR
    subgraph "Agent Space"
        Agent["CEMAgent"]
        Dist["Gaussian Distribution"]
    end

    subgraph "Environment Space"
        Env["ParkingEnv / Pendulum"]
        ActionType["ContinuousAction [scripts/configs/HighwayEnv/env_continuous.json]"]
    end

    Agent -- "1. plan()" --> Dist
    Dist -- "2. samples" --> Env
    Env -- "3. rewards" --> Agent
    Agent -- "4. act(steering, accel)" --> ActionType
    ActionType -- "5. step()" --> Env
```
Sources: [rl_agents/agents/cross_entropy_method/cem.py:150-156](), [scripts/configs/HighwayEnv/env_continuous.json:5-8](), [README.md:70-75]()

### Use Cases
*   **ParkingEnv**: Used to navigate a vehicle to a parking spot using continuous steering and throttle [scripts/configs/ParkingEnv/cem.json:1-7]().
*   **Pendulum**: Standard classic control benchmark for continuous actions [scripts/configs/Pendulum/cem.json:1-3]().
*   **Highway-v0**: In continuous mode, used for smooth lane keeping and longitudinal control [scripts/configs/HighwayEnv/env_continuous.json:1-10]().

Sources: [rl_agents/agents/cross_entropy_method/cem.py:150-157](), [scripts/configs/ParkingEnv/env.json:1-5](), [scripts/configs/Pendulum/env.json:1-3]()

---

# Page: Value-Based Deep RL Agents

# Value-Based Deep RL Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/common/models.py](rl_agents/agents/common/models.py)
- [rl_agents/agents/deep_q_network/abstract.py](rl_agents/agents/deep_q_network/abstract.py)
- [rl_agents/agents/deep_q_network/pytorch.py](rl_agents/agents/deep_q_network/pytorch.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



Value-based agents in `rl-agents` are model-free reinforcement learning algorithms that approximate the optimal action-value function $Q^*(s, a)$. This family includes online methods like **Deep Q-Networks (DQN)** and offline batch methods like **Fitted Q-Iteration (FTQ)**. The library also provides specialized variants for constrained environments, such as **Budgeted Fitted Q-Iteration (BFTQ)**, which manages a trade-off between rewards and costs.

### System Architecture: Value-Based Agents

The following diagram illustrates how value-based agents bridge the gap between high-level reinforcement learning concepts and the specific PyTorch implementations in the codebase.

**Code Entity Mapping: Value-Based Hierarchy**
```mermaid
graph TD
    subgraph "Interface Space"
        A["AbstractStochasticAgent"] -- "Inherits" --> B["AbstractDQNAgent"]
        C["AbstractAgent"] -- "Inherits" --> D["AbstractFTQAgent"]
    end

    subgraph "Implementation Space (Code Entities)"
        B -- "Implements" --> E["DQNAgent"]
        D -- "Implements" --> F["FTQAgent"]
        D -- "Implements" --> G["BFTQAgent"]
    end

    subgraph "Neural Network Space (rl_agents/agents/common/models.py)"
        E -- "uses" --> H["DuelingNetwork"]
        E -- "uses" --> I["MultiLayerPerceptron"]
        G -- "uses" --> J["BudgetedMLP"]
    end

    subgraph "Logic Flow"
        E -- "calls" --> K["compute_bellman_residual"]
        F -- "calls" --> L["value_iteration_epochs"]
    end
```
**Sources:** [rl_agents/agents/deep_q_network/abstract.py:10-12](), [rl_agents/agents/deep_q_network/pytorch.py:14-16](), [rl_agents/agents/common/models.py:50-107]()

---

### Deep Q-Network (DQN)
The `DQNAgent` is an online deep RL agent that utilizes a `ReplayMemory` to store transitions and a target network to stabilize training [rl_agents/agents/deep_q_network/abstract.py:16-17](). It supports modern enhancements such as **Double DQN**, which mitigates value overestimation by using the policy network for action selection and the target network for evaluation [rl_agents/agents/deep_q_network/pytorch.py:60-64]().

**Key Features:**
* **Flexible Architectures:** Supports `MultiLayerPerceptron`, `DuelingNetwork`, `ConvolutionalNetwork`, and `EgoAttention` via a unified `model_factory` [rl_agents/agents/common/models.py:6-157]().
* **Training Loop:** Transitions are recorded via `record()`, which triggers a minibatch sample, Bellman residual computation, and an optimizer step [rl_agents/agents/deep_q_network/abstract.py:37-63]().
* **Multi-Agent Support:** Capable of handling tuple-based state and action spaces for multi-agent environments [rl_agents/agents/deep_q_network/abstract.py:54-58]().

For details, see [Deep Q-Network (DQN)](#5.1).

**Sources:** [rl_agents/agents/deep_q_network/pytorch.py:14-73](), [rl_agents/agents/deep_q_network/abstract.py:10-95]()

---

### Fitted Q-Iteration (FTQ)
The `FTQAgent` implements an offline, batch-mode reinforcement learning algorithm. Unlike DQN which updates continuously, FTQ treats the reinforcement learning problem as a sequence of supervised regression problems [README.md:26-26](). It is particularly useful in scenarios where data collection is expensive or must be performed ahead of training.

**Core Mechanism:**
* **Epoch-Based Updates:** The agent iterates through `value_iteration_epochs`, where in each epoch, it performs multiple `regression_epochs` to fit the current Q-target [rl_agents/agents/common/models.py:41-43]().
* **Model Resets:** Often involves resetting the model weights between major value iteration steps to ensure stability in the regression phase.

For details, see [Fitted Q-Iteration (FTQ)](#5.2).

**Sources:** [README.md:26-26](), [rl_agents/agents/common/models.py:41-43]()

---

### Budgeted Fitted Q-Iteration (BFTQ)
The `BFTQAgent` is a safe reinforcement learning variant that extends FTQ to handle multi-objective problems with constraints. It learns a policy that maximizes reward while keeping a specific "cost" signal below a defined budget [README.md:27-28]().

**Algorithm Components:**
* **Dual Q-Functions:** The agent maintains Q-functions for both reward and cost.
* **Pareto Frontier:** It computes a convex hull of possible policies to find the optimal mixture that satisfies the budget constraint.
* **Budgeted MLP:** Uses a specialized architecture (`BudgetedMLP`) that takes the remaining budget as an additional input to the network.

For details, see [Budgeted Fitted Q-Iteration (BFTQ)](#5.3).

**Sources:** [README.md:27-28]()

---

### Comparison of Value-Based Agents

| Feature | DQNAgent | FTQAgent | BFTQAgent |
| :--- | :--- | :--- | :--- |
| **Learning Mode** | Online / Incremental | Offline / Batch | Offline / Batch |
| **Action Space** | Discrete [rl_agents/agents/deep_q_network/abstract.py:14-15]() | Discrete | Discrete |
| **Optimization** | Bellman Residual [rl_agents/agents/deep_q_network/pytorch.py:40-73]() | Repeated Regression | Budgeted Regression |
| **Constraints** | None | Penalty-based | Pareto Frontier / Budget |
| **Target Update** | Periodic/Soft [rl_agents/agents/deep_q_network/abstract.py:91-94]() | Per Epoch | Per Epoch |

**Code-to-System Logic Diagram**
```mermaid
sequenceDiagram
    participant E as Environment
    participant A as DQNAgent
    participant M as ReplayMemory
    participant N as value_net (PyTorch)

    E->>A: observation (state)
    A->>N: get_state_action_values(state)
    N-->>A: Q-values
    A->>A: exploration_policy.sample()
    A->>E: action
    E-->>A: next_state, reward, done
    A->>M: push(transition)
    A->>M: sample_minibatch()
    M-->>A: batch
    A->>A: compute_bellman_residual(batch)
    A->>N: step_optimizer(loss)
```
**Sources:** [rl_agents/agents/deep_q_network/abstract.py:37-83](), [rl_agents/agents/deep_q_network/pytorch.py:32-73]()

---

# Page: Deep Q-Network (DQN)

# Deep Q-Network (DQN)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/common/models.py](rl_agents/agents/common/models.py)
- [rl_agents/agents/common/optimizers.py](rl_agents/agents/common/optimizers.py)
- [rl_agents/agents/deep_q_network/abstract.py](rl_agents/agents/deep_q_network/abstract.py)
- [rl_agents/agents/deep_q_network/graphics.py](rl_agents/agents/deep_q_network/graphics.py)
- [rl_agents/agents/deep_q_network/pytorch.py](rl_agents/agents/deep_q_network/pytorch.py)
- [scripts/configs/CartPoleEnv/DQNAgent.json](scripts/configs/CartPoleEnv/DQNAgent.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/ddqn.json](scripts/configs/HighwayEnv/agents/DQNAgent/ddqn.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/dqn.json](scripts/configs/HighwayEnv/agents/DQNAgent/dqn.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json](scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json](scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/baseline.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/baseline.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature01.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature01.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature02.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature02.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature10.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature10.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature16.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature16.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature20.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature20.json)
- [scripts/configs/HighwayEnv/env_medium.json](scripts/configs/HighwayEnv/env_medium.json)
- [scripts/configs/HighwayEnv/env_multi_agent.json](scripts/configs/HighwayEnv/env_multi_agent.json)
- [scripts/configs/HighwayEnv/env_obs_attention.json](scripts/configs/HighwayEnv/env_obs_attention.json)
- [scripts/configs/IntersectionEnv/agents/DQNAgent/baseline.json](scripts/configs/IntersectionEnv/agents/DQNAgent/baseline.json)
- [scripts/configs/IntersectionEnv/agents/DQNAgent/ego_attention.json](scripts/configs/IntersectionEnv/agents/DQNAgent/ego_attention.json)
- [scripts/configs/IntersectionEnv/agents/DQNAgent/self_attention.json](scripts/configs/IntersectionEnv/agents/DQNAgent/self_attention.json)
- [scripts/configs/IntersectionEnv/agents/FTQAgent/baseline.json](scripts/configs/IntersectionEnv/agents/FTQAgent/baseline.json)
- [scripts/configs/IntersectionEnv/agents/FTQAgent/ego_attention.json](scripts/configs/IntersectionEnv/agents/FTQAgent/ego_attention.json)
- [scripts/configs/IntersectionEnv/env_multi_agent.json](scripts/configs/IntersectionEnv/env_multi_agent.json)
- [scripts/configs/ParkingEnv/RandomUniformAgent/random.json](scripts/configs/ParkingEnv/RandomUniformAgent/random.json)
- [scripts/configs/ParkingEnv/env_multi_agent.json](scripts/configs/ParkingEnv/env_multi_agent.json)
- [tests/agents/dqn/test_dqn_pytorch.py](tests/agents/dqn/test_dqn_pytorch.py)
- [tests/agents/tree_search/test_mcts.py](tests/agents/tree_search/test_mcts.py)
- [tests/trainer/test_evaluation.py](tests/trainer/test_evaluation.py)

</details>



The Deep Q-Network (DQN) implementation in `rl-agents` provides a robust framework for value-based reinforcement learning using PyTorch. It supports advanced features such as Double DQN, Dueling architectures, and specialized neural networks for relational reasoning like Ego-Attention.

## Agent Architecture

The DQN implementation is split into a logic-agnostic abstract base class and a PyTorch-specific implementation.

### AbstractDQNAgent
The `AbstractDQNAgent` defines the high-level reinforcement learning loop and manages common components like the replay buffer and exploration policy. It requires the environment to have a `Discrete` or `Tuple` (for multi-agent) action space [[rl_agents/agents/deep_q_network/abstract.py:14-15]()] [[rl_agents/agents/deep_q_network/abstract.py:10-20]()].

**Key Components:**
*   **Replay Memory**: Initialized via `ReplayMemory(self.config)` to store transitions [[rl_agents/agents/deep_q_network/abstract.py:16]()].
*   **Exploration Policy**: Created via `exploration_factory` (e.g., EpsilonGreedy) [[rl_agents/agents/deep_q_network/abstract.py:17]()].
*   **Multi-Agent Support**: The `record()` method detects tuple-based states and actions, pushing individual agent transitions into the shared memory [[rl_agents/agents/deep_q_network/abstract.py:54-56]()]. Similarly, `act()` handles tuple observations by recursing for each agent [[rl_agents/agents/deep_q_network/abstract.py:77-78]()].

### DQNAgent (PyTorch)
The `DQNAgent` implements the neural network optimization and Bellman residual computation using PyTorch.

**Initialization and Data Flow Diagram**
This diagram shows how the `DQNAgent` initializes its networks and the flow of data during a training step.

```mermaid
graph TD
    subgraph "Initialization [rl_agents/agents/deep_q_network/pytorch.py]"
        A["model_factory"] --> B["value_net (Policy Network)"]
        A --> C["target_net (Target Network)"]
        B -.->|"load_state_dict"| C
    end

    subgraph "Training Loop: record() [rl_agents/agents/deep_q_network/abstract.py]"
        D["Environment Step"] --> E["ReplayMemory.push()"]
        E --> F["sample_minibatch()"]
        F --> G["compute_bellman_residual()"]
        G --> H["step_optimizer()"]
        H --> I["update_target_network()"]
    end

    subgraph "Optimization [rl_agents/agents/deep_q_network/pytorch.py]"
        G1["value_net(state)"] --> G
        G2["target_net(next_state)"] --> G
        G -->|"loss"| H1["optimizer.step()"]
    end
```
**Sources:** [[rl_agents/agents/deep_q_network/pytorch.py:14-30]()] [[rl_agents/agents/deep_q_network/abstract.py:37-64]()]

## Training Logic

The core of the DQN algorithm is implemented in the interaction between `record`, `compute_bellman_residual`, and `step_optimizer`.

### Bellman Residual Computation
The `compute_bellman_residual` function calculates the loss between predicted Q-values and the temporal difference (TD) target [[rl_agents/agents/deep_q_network/pytorch.py:40-74]()].

1.  **Q-Value Prediction**: It selects the Q-values for the actions actually taken using `gather(1, batch.action)` [[rl_agents/agents/deep_q_network/pytorch.py:53-54]()].
2.  **Target Calculation**:
    *   **Double DQN**: If `config["double"]` is enabled, the policy network (`value_net`) selects the best action for the next state, while the `target_net` evaluates that action [[rl_agents/agents/deep_q_network/pytorch.py:60-64]()].
    *   **Standard DQN**: The `target_net` both selects and evaluates the maximum Q-value for the next state [[rl_agents/agents/deep_q_network/pytorch.py:66]()].
3.  **Terminal States**: Targets for terminal transitions are set strictly to the reward [[rl_agents/agents/deep_q_network/pytorch.py:67-69]()].

### Optimizer Step
The `step_optimizer` function handles the backpropagation. It includes a gradient clipping step where `param.grad.data.clamp_(-1, 1)` is applied to ensure training stability [[rl_agents/agents/deep_q_network/pytorch.py:32-38]()].

### Target Network Updates
The target network is synchronized with the policy network every `target_update` steps [[rl_agents/agents/deep_q_network/abstract.py:91-94]()]. This is controlled by `self.steps`, which increments every time a batch is processed [[rl_agents/agents/deep_q_network/pytorch.py:30]()] [[rl_agents/agents/deep_q_network/abstract.py:92]()].

**Sources:** [[rl_agents/agents/deep_q_network/pytorch.py:32-74]()] [[rl_agents/agents/deep_q_network/abstract.py:91-94]()]

## Neural Network Architectures

The agent uses a `model_factory` to instantiate architectures based on the `config["model"]` block [[rl_agents/agents/common/models.py:1-200]()].

| Model Type | Class Name | Description |
| :--- | :--- | :--- |
| **MLP** | `MultiLayerPerceptron` | Standard fully connected layers with configurable activation [[rl_agents/agents/common/models.py:50-76]()]. |
| **Dueling** | `DuelingNetwork` | Decouples state-value $V(s)$ and advantage $A(s, a)$ to improve learning stability [[rl_agents/agents/common/models.py:79-105]()]. |
| **CNN** | `ConvolutionalNetwork` | Processes 2D grid/image inputs using three convolutional layers followed by an MLP head [[rl_agents/agents/common/models.py:107-155]()]. |
| **Ego-Attention** | `EgoAttention` | Uses a multi-head attention mechanism to weight the influence of surrounding entities relative to the ego-vehicle [[rl_agents/agents/common/models.py:157-183]()]. |

**Sources:** [[rl_agents/agents/common/models.py:50-183]()] [[scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json:3-14]()]

## Visualization and Graphics

The `DQNGraphics` class provides real-time debugging tools for the DQN agent's internal state.

### DQNGraphics
The `display` method visualizes the Q-values for the current state as a color-coded bar at the top of the environment window [[rl_agents/agents/deep_q_network/graphics.py:19-50]()].
*   **Color Mapping**: Q-values are mapped using the `jet_r` colormap, normalized by the maximum possible discounted return $1/(1-\gamma)$ [[rl_agents/agents/deep_q_network/graphics.py:39-41]()].
*   **Attention Visualization**: If the model is an `EgoAttentionNetwork`, `display_vehicles_attention` draws lines or circles between the ego-vehicle and other agents, with the thickness/opacity representing the attention weight [[rl_agents/agents/deep_q_network/graphics.py:51-82]()].

### ValueFunctionViewer
This utility allows for plotting the evolution of state values over episodes and mapping the value function across a 2D state space mesh [[rl_agents/agents/deep_q_network/graphics.py:114-165]()].

**Code-to-Entity Mapping: Visualization**
```mermaid
graph LR
    subgraph "Graphics Entity [rl_agents/agents/deep_q_network/graphics.py]"
        DQNG["DQNGraphics"]
        VFV["ValueFunctionViewer"]
    end

    subgraph "Agent Methods"
        DQNG -->|"calls"| GAV["get_state_action_values()"]
        DQNG -->|"calls"| AD["action_distribution()"]
        VFV -->|"calls"| GBV["get_batch_state_values()"]
    end

    subgraph "Network Methods"
        DQNG -->|"calls"| GAM["value_net.get_attention_matrix()"]
    end
```
**Sources:** [[rl_agents/agents/deep_q_network/graphics.py:10-165]()] [[rl_agents/agents/deep_q_network/pytorch.py:75-81]()]

## Configuration Example

A typical DQN configuration for `HighwayEnv` using Dueling DDQN:

```json
{
    "model": {
        "type": "DuelingNetwork",
        "base_module": {
            "type": "MultiLayerPerceptron",
            "layers": [256, 256]
        }
    },
    "double": true,
    "gamma": 0.99,
    "batch_size": 100,
    "memory_capacity": 50000,
    "target_update": 1,
    "exploration": {
        "method": "EpsilonGreedy"
    }
}
```
**Sources:** [[rl_agents/agents/deep_q_network/abstract.py:22-35]()] [[scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json:1-15]()]

---

# Page: Fitted Q-Iteration (FTQ)

# Fitted Q-Iteration (FTQ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/budgeted_ftq/__init__.py](rl_agents/agents/budgeted_ftq/__init__.py)
- [rl_agents/agents/common/utils.py](rl_agents/agents/common/utils.py)
- [rl_agents/agents/dynamic_programming/__init__.py](rl_agents/agents/dynamic_programming/__init__.py)
- [rl_agents/agents/fitted_q/__init__.py](rl_agents/agents/fitted_q/__init__.py)
- [rl_agents/agents/fitted_q/abstract.py](rl_agents/agents/fitted_q/abstract.py)
- [rl_agents/agents/fitted_q/pytorch.py](rl_agents/agents/fitted_q/pytorch.py)
- [scripts/configs/HighwayEnv/agents/FTQAgent/baseline.json](scripts/configs/HighwayEnv/agents/FTQAgent/baseline.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_1.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_1.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_10.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_10.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_100.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_100.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_2.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_2.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_20.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_20.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_200.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_200.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_3.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_3.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_4.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_4.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_5.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_5.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_50.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_50.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_6.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_6.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_7.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_7.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_8.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_8.json)
- [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_9.json](scripts/configs/HighwayEnv/agents/FTQAgent/lambda_9.json)

</details>



Fitted Q-Iteration (FTQ) is a model-free, offline batch Reinforcement Learning algorithm. In `rl-agents`, the FTQ implementation leverages neural networks to approximate the Q-function through a sequence of regression problems. Unlike online methods like DQN that update continuously, FTQ processes collected experience in distinct "value iteration" and "regression" phases.

## AbstractFTQAgent

The `AbstractFTQAgent` defines the core offline batch update logic. It inherits from `AbstractDQNAgent` but overrides the update mechanism to support multi-epoch value iteration.

### Batch Update Loop
The `update()` method implements a nested loop structure:
1.  **Value Iteration Epochs**: The outer loop runs for `value_iteration_epochs`. If not specified, this defaults to a value derived from the discount factor $\gamma$: $3 / (1 - \gamma)$ [rl_agents/agents/fitted_q/abstract.py:61-61]().
2.  **Model Reset**: At the start of each value iteration epoch, the model is initialized [rl_agents/agents/fitted_q/abstract.py:62-62]().
3.  **Target Update**: The target network is synchronized with the current value network [rl_agents/agents/fitted_q/abstract.py:64-64]().
4.  **Regression Epochs**: The inner loop runs for `regression_epochs` (default: 50) [rl_agents/agents/fitted_q/abstract.py:25-25](). In each step, a minibatch is sampled, the Bellman residual is computed, and the optimizer performs a gradient step [rl_agents/agents/fitted_q/abstract.py:73-77]().

### Constraint Penalty Mechanism
FTQ supports a penalty mechanism to incorporate safety or task constraints directly into the reward signal. If `constraint_penalty` is set in the configuration and "constraint" data exists in the transition info, the agent modifies the batch rewards:
$R_{new} = R_{original} + \lambda \cdot C$
where $\lambda$ is the `constraint_penalty` [rl_agents/agents/fitted_q/abstract.py:92-101]().

### Data Flow and Update Logic
The following diagram illustrates the offline batch processing flow within `AbstractFTQAgent`.

**FTQ Batch Update Process**
```mermaid
graph TD
    subgraph "update() Loop"
        START["Start Update"] --> SMPL["sample_minibatch()"]
        SMPL --> PEN["_add_constraint_penalty()"]
        PEN --> VIE["Value Iteration Epoch (1...N)"]
        
        subgraph "Value Iteration Phase"
            VIE --> INIT["initialize_model()"]
            INIT --> TGT["update_target_network()"]
            TGT --> RES["compute_bellman_residual()"]
            RES --> REG["Regression Epoch (1...M)"]
            
            subgraph "Regression Phase"
                REG --> SMPL2["sample_minibatch()"]
                SMPL2 --> LOSS["compute_bellman_residual()"]
                LOSS --> OPT["step_optimizer(loss)"]
                OPT --> REG_END{"More Regression?"}
                REG_END -- Yes --> REG
            end
            
            REG_END -- No --> VIE_END{"More VI Epochs?"}
            VIE_END -- Yes --> VIE
        end
    end
    VIE_END -- No --> END["End Update"]
```
**Sources:** [rl_agents/agents/fitted_q/abstract.py:48-82](), [rl_agents/agents/fitted_q/abstract.py:92-101]()

---

## FTQAgent (PyTorch Implementation)

The `FTQAgent` provides the concrete implementation of the abstract interface using PyTorch. It combines `AbstractFTQAgent` logic with `DQNAgent` capabilities for neural network management.

### Model Management
*   **Initialization**: The `initialize_model()` function resets the `value_net` and re-instantiates the optimizer using the `optimizer_factory` [rl_agents/agents/fitted_q/pytorch.py:17-21]().
*   **Target Updates**: Uses `load_state_dict` to copy weights from the value network to the target network [rl_agents/agents/fitted_q/pytorch.py:23-24]().

### Memory Persistence
Unlike standard online agents, FTQ often relies on pre-collected datasets. The `FTQAgent` overrides `save()` and `load()` to persist the replay memory as a `.data` file using `pickle` alongside the model weights [rl_agents/agents/fitted_q/pytorch.py:26-40]().

### GPU Selection and Monitoring
The agent uses utility functions to manage hardware resources:
*   **Device Selection**: `choose_device()` and `least_used_device()` are used to automatically select the GPU with the most available memory [rl_agents/agents/common/utils.py:72-96]().
*   **Memory Logging**: `log_memory()` queries `nvidia-smi` via `get_memory()` to track GPU usage in Tensorboard [rl_agents/agents/fitted_q/pytorch.py:42-43](), [rl_agents/agents/common/utils.py:98-104]().

### Entity Mapping: Natural Language to Code
This diagram maps system concepts to specific class methods and utility functions.

**FTQ Code Entity Map**
```mermaid
graph LR
    subgraph "Persistence"
        SAVE["Save Memory"] --- FTQ_S["FTQAgent.save()"]
        LOAD["Load Memory"] --- FTQ_L["FTQAgent.load()"]
        PICKLE["Pickle File"] --- DATA[".data suffix"]
    end

    subgraph "Optimization"
        RST["Model Reset"] --- FTQ_I["FTQAgent.initialize_model()"]
        OPT_F["Optimizer Factory"] --- OPT_FAC["optimizer_factory()"]
        STEP["Gradient Step"] --- DQ_S["DQNAgent.step_optimizer()"]
    end

    subgraph "Hardware"
        GPU["GPU Selection"] --- LUD["least_used_device()"]
        MEM["Memory Tracking"] --- GET_M["get_memory()"]
    end

    FTQ_S --- DATA
    FTQ_L --- DATA
    FTQ_I --- OPT_FAC
```
**Sources:** [rl_agents/agents/fitted_q/pytorch.py:12-43](), [rl_agents/agents/common/utils.py:72-104]()

---

## Configuration and Benchmarks

FTQ behavior is heavily influenced by the `constraint_penalty` (lambda hyperparameter), especially in environments with safety requirements like `HighwayEnv`.

### Default Configuration
| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `value_iteration_epochs` | `"from-gamma"` | Number of Bellman backup iterations. |
| `regression_epochs` | `50` | Gradient descent steps per VI epoch. |
| `constraint_penalty` | `0` | Penalty coefficient ($\lambda$) for constraint violations. |
| `processes` | `os.cpu_count()` | Parallel processing count. |

**Sources:** [rl_agents/agents/fitted_q/abstract.py:22-28]()

### Lambda Hyperparameter Benchmarks
The repository includes several configuration files for benchmarking different penalty scales in `HighwayEnv`. These files inherit from a `baseline.json` and vary the `constraint_penalty`:
*   **Low Penalty**: `lambda_1.json` ($\lambda = -1.0$), `lambda_2.json` ($\lambda = -2.0$) [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_2.json:3-3]().
*   **Medium Penalty**: `lambda_5.json` to `lambda_9.json` [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_5.json:3-3](), [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_9.json:3-3]().
*   **High Penalty**: `lambda_50.json` ($\lambda = -50.0$), `lambda_200.json` ($\lambda = -200.0$).

These configurations allow for empirical evaluation of the trade-off between reward maximization and constraint satisfaction.

**Sources:** [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_3.json:1-4](), [scripts/configs/HighwayEnv/agents/FTQAgent/lambda_20.json:1-4]()

---

# Page: Budgeted Fitted Q-Iteration (BFTQ)

# Budgeted Fitted Q-Iteration (BFTQ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/budgeted_ftq/agent.py](rl_agents/agents/budgeted_ftq/agent.py)
- [rl_agents/agents/budgeted_ftq/bftq.py](rl_agents/agents/budgeted_ftq/bftq.py)
- [rl_agents/agents/budgeted_ftq/convex_hull_graham.py](rl_agents/agents/budgeted_ftq/convex_hull_graham.py)
- [rl_agents/agents/budgeted_ftq/graphics.py](rl_agents/agents/budgeted_ftq/graphics.py)
- [rl_agents/agents/budgeted_ftq/greedy_policy.py](rl_agents/agents/budgeted_ftq/greedy_policy.py)
- [rl_agents/agents/budgeted_ftq/models.py](rl_agents/agents/budgeted_ftq/models.py)
- [rl_agents/agents/budgeted_ftq/policies.py](rl_agents/agents/budgeted_ftq/policies.py)
- [scripts/configs/CartPoleEnv/FTQAgent.json](scripts/configs/CartPoleEnv/FTQAgent.json)
- [scripts/configs/HighwayEnv/env_easy_constraint.json](scripts/configs/HighwayEnv/env_easy_constraint.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/baseline.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/baseline.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/fast.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/fast.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/single_batch.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/single_batch.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/test_benchmark.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/test_benchmark.json)
- [scripts/configs/TwoWayEnv/env.json](scripts/configs/TwoWayEnv/env.json)

</details>



The **Budgeted Fitted Q-Iteration (BFTQ)** algorithm is a model-free, batch reinforcement learning method designed for Constrained Markov Decision Processes (CMDPs). It extends Fitted Q-Iteration (FTQ) by learning a policy parameterized by a cost budget $\beta$, allowing for the retrieval of the entire Pareto frontier of reward-cost trade-offs in a single training process [rl_agents/agents/budgeted_ftq/bftq.py:76-88]().

## BFTQAgent Architecture

The `BFTQAgent` implements the `AbstractAgent` interface and orchestrates the interaction between the environment, the replay memory, and the BFTQ algorithm [rl_agents/agents/budgeted_ftq/agent.py:16-17]().

### Key Components
*   **BudgetedFittedQ**: The core algorithm class that manages the training epochs and Bellman updates [rl_agents/agents/budgeted_ftq/agent.py:121]().
*   **BudgetedMLP**: A specialized neural network architecture that accepts both the state and a budget $\beta$ as input [rl_agents/agents/budgeted_ftq/agent.py:118-120]().
*   **Exploration Policy**: An `EpsilonGreedyBudgetedPolicy` that wraps a greedy policy (`PytorchBudgetedFittedPolicy`) and a random policy (`RandomBudgetedPolicy`) [rl_agents/agents/budgeted_ftq/agent.py:122-134]().

### Data Flow: Act and Record
During interaction, the agent selects a budget $\beta$ (uniformly at random during training) and uses its exploration policy to pick an action [rl_agents/agents/budgeted_ftq/agent.py:82-92](). Transitions are recorded into a `ReplayMemory` using the `TransitionBFTQ` namedtuple, which includes the cost signal [rl_agents/agents/budgeted_ftq/bftq.py:47](), [rl_agents/agents/budgeted_ftq/greedy_policy.py:11]().

Sources: [rl_agents/agents/budgeted_ftq/agent.py:16-134](), [rl_agents/agents/budgeted_ftq/bftq.py:47](), [rl_agents/agents/budgeted_ftq/greedy_policy.py:11]()

## The BFTQ Algorithm

The `BudgetedFittedQ` class implements the iterative fitting of dual Q-functions: $Q_r(s, a, \beta)$ for rewards and $Q_c(s, a, \beta)$ for costs [rl_agents/agents/budgeted_ftq/bftq.py:80-82]().

### Budgeted Bellman Operator
The algorithm performs value iteration by computing targets for both reward and cost [rl_agents/agents/budgeted_ftq/bftq.py:129-148]():
1.  **Bootstrap**: Next state values $(V_r, V_c)$ are estimated by finding the optimal mixture of actions and budgets that satisfy the remaining budget $\beta'$ [rl_agents/agents/budgeted_ftq/bftq.py:150-160]().
2.  **Targets**: 
    *   $Target_r = r + \gamma V_r(s', \beta')$
    *   $Target_c = c + \gamma_c V_c(s', \beta')$
3.  **Fit**: The `BudgetedMLP` is trained to minimize the loss between its predictions and these targets [rl_agents/agents/budgeted_ftq/bftq.py:101]().

### Data Augmentation
To improve the generalization of the budget input, the agent supports `betas_for_duplication`. For every transition $(s, a, r, s', c)$ collected, the agent pushes multiple versions into memory with different $\beta$ values, ensuring the network learns the value functions across the entire budget space [rl_agents/agents/budgeted_ftq/bftq.py:65-71]().

Sources: [rl_agents/agents/budgeted_ftq/bftq.py:65-148]()

## Pareto Frontier and Optimal Mixture

At each state $s$, BFTQ computes a Pareto frontier of points $(Q_c, Q_r)$ across all possible actions and a discretized set of budgets (`betas_for_discretisation`) [rl_agents/agents/budgeted_ftq/greedy_policy.py:106-117]().

### Pareto Frontier Computation
The function `pareto_frontier` performs the following steps:
1.  **Filtering**: Removes dominated points (points with higher cost and lower reward) [rl_agents/agents/budgeted_ftq/greedy_policy.py:55-59]().
2.  **Convex Hull**: Computes the convex hull of the remaining points using either `scipy.spatial.ConvexHull` (Graham scan via Qhull) or a pure Python Graham scan implementation [rl_agents/agents/budgeted_ftq/greedy_policy.py:69-82]().
3.  **Top Frontier**: Extracts the "top" part of the hull to form the Pareto frontier $F$ [rl_agents/agents/budgeted_ftq/greedy_policy.py:86-102]().

### Optimal Mixture Policy
Because the Pareto frontier is convex, the optimal policy for a specific budget $\beta$ is often a stochastic mixture of two adjacent points on the frontier [rl_agents/agents/budgeted_ftq/greedy_policy.py:16-26]().
*   **inf**: A point with cost $Q_c \leq \beta$.
*   **sup**: A point with cost $Q_c > \beta$.
*   **Probability**: The agent selects the `sup` policy with probability $p = \frac{\beta - Q_{c, inf}}{Q_{c, sup} - Q_{c, inf}}$ [rl_agents/agents/budgeted_ftq/greedy_policy.py:30-31]().

Sources: [rl_agents/agents/budgeted_ftq/greedy_policy.py:16-123](), [rl_agents/agents/budgeted_ftq/convex_hull_graham.py:4-27]()

## Neural Network Architecture: BudgetedMLP

The `BudgetedMLP` encodes the state and budget into a shared representation to predict $2 \times N_{actions}$ values (one $Q_r$ and one $Q_c$ per action) [rl_agents/agents/budgeted_ftq/models.py:14-18]().

| Component | Description | Code Reference |
| :--- | :--- | :--- |
| **Beta Encoder** | Encodes the scalar $\beta$ using a `LINEAR` layer or `REPEAT` operation. | [rl_agents/agents/budgeted_ftq/models.py:21-22]() |
| **Concat Layer** | Concatenates the state vector with the encoded budget. | [rl_agents/agents/budgeted_ftq/models.py:23-25]() |
| **Hidden Layers** | Standard MLP layers with configurable activation (e.g., RELU). | [rl_agents/agents/budgeted_ftq/models.py:27-30]() |
| **Output Layer** | A linear layer outputting $Q_r$ and $Q_c$ for all actions. | [rl_agents/agents/budgeted_ftq/models.py:31]() |

Sources: [rl_agents/agents/budgeted_ftq/models.py:6-58]()

## System Visualizations

### Decision Making Data Flow
This diagram illustrates how the `BFTQAgent` processes a state and budget to execute a mixture policy.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment State"]
        B["Cost Budget (beta)"]
        C["Optimal Action"]
    end

    subgraph "Code Entity Space"
        S["state"] --> P["PytorchBudgetedFittedPolicy.execute()"]
        Beta["beta"] --> P
        P --> PF["pareto_frontier_at()"]
        PF --> VN["BudgetedMLP.forward()"]
        VN --> H["ConvexHull / Graham Scan"]
        H --> OM["optimal_mixture()"]
        OM --> MIX["Mixture(inf, sup, p)"]
        MIX --> ACT["action, beta_next"]
    end

    ACT --> C
    A --> S
    B --> Beta
```
Sources: [rl_agents/agents/budgeted_ftq/policies.py:72-88](), [rl_agents/agents/budgeted_ftq/greedy_policy.py:16-37](), [rl_agents/agents/budgeted_ftq/models.py:33-57]()

### Training and Bellman Update
This diagram shows the relationship between the `BudgetedFittedQ` trainer and the neural network.

```mermaid
graph LR
    subgraph "Training Loop"
        BF["BudgetedFittedQ._epoch()"]
        ZB["_zip_batch()"]
        CT["compute_targets()"]
        FT["_fit()"]
    end

    subgraph "Data Entities"
        MEM["ReplayMemory"]
        TRANS["TransitionBFTQ"]
        NET["BudgetedMLP"]
    end

    MEM -- "contains" --> TRANS
    BF -- "calls" --> ZB
    ZB -- "samples" --> MEM
    BF -- "calls" --> CT
    CT -- "bootstraps" --> NET
    BF -- "calls" --> FT
    FT -- "updates" --> NET
```
Sources: [rl_agents/agents/budgeted_ftq/bftq.py:86-101](), [rl_agents/agents/budgeted_ftq/agent.py:105-114]()

## Configuration

A typical BFTQ configuration includes parameters for both the Bellman iteration and the budget discretization.

```json
{
    "gamma": 0.9,
    "gamma_c": 0.9,
    "epochs": 15,
    "betas_for_discretisation": "np.arange(0, 1, 0.01)",
    "clamp_qc": [0, 1.5],
    "network": {
        "size_beta_encoder": 50,
        "layers": [256, 128, 64]
    }
}
```
Sources: [scripts/configs/TwoWayEnv/agents/BFTQAgent/baseline.json:1-29](), [rl_agents/agents/budgeted_ftq/agent.py:33-80]()

---

# Page: Robust & Safe Planning Agents

# Robust & Safe Planning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/common/graphics.py](rl_agents/agents/common/graphics.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/graphics/__init__.py](rl_agents/agents/robust/graphics/__init__.py)
- [rl_agents/agents/robust/graphics/contrained_epc_graphics.py](rl_agents/agents/robust/graphics/contrained_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_epc_graphics.py](rl_agents/agents/robust/graphics/robust_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_graphics.py](rl_agents/agents/robust/graphics/robust_graphics.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/agents/robust/robust_epc.py](rl_agents/agents/robust/robust_epc.py)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



The robust planning subsystem in `rl-agents` provides a suite of algorithms designed to handle model uncertainty. Instead of assuming a single perfect transition model, these agents consider a set of possible models (ambiguity sets) or state intervals to ensure safety and performance under worst-case scenarios.

The framework supports three primary paradigms for robust decision-making:
1.  **Discrete Robust Planning**: Min-max optimization over a finite set of environment models.
2.  **Interval-Based Planning**: Propagating state intervals through uncertain dynamics to compute pessimistic value bounds.
3.  **Robust Estimation, Prediction, and Control (EPC)**: Combining online parameter estimation with Linear Parameter-Varying (LPV) dynamics and control synthesis.

### Core Architecture

Robust agents typically wrap a standard planning agent (the `sub_agent`) and modify the environment representation or the value backup mechanism to account for uncertainty.

#### Robust Planning Logic Flow
The following diagram illustrates how the `RobustEPCAgent` and `IntervalRobustPlannerAgent` bridge the gap between high-level planning and low-level interval analysis.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Estimate Model Uncertainty"]
        B["Robustify Environment"]
        C["Perform Pessimistic Planning"]
    end

    subgraph "Code Entity Space"
        A1["RobustEPCAgent.ellipsoid()"]
        A2["RobustEPCAgent.polytope()"]
        B1["RobustEPCAgent.robustify_env()"]
        B2["preprocess_env()"]
        C1["sub_agent.plan()"]
        C2["DiscreteRobustPlanner.run()"]
    end

    A --- A1
    A --- A2
    B --- B1
    B --- B2
    C --- C1
    C --- C2

    A1 --> B1
    B1 --> C1
    B2 --> C1
```
**Sources:** [rl_agents/agents/robust/robust_epc.py:78-85](), [rl_agents/agents/robust/robust.py:88-90]()

---

### Sub-Modules

#### 6.1 Discrete Robust Planning (DROP)
The `DiscreteRobustPlannerAgent` handles uncertainty by considering a discrete set of models provided in the configuration. It utilizes a `JointEnv` to simulate transitions across all models simultaneously. The value of a node in the search tree is determined by the worst-case performance across the model ensemble.

*   **Key Classes**: `DiscreteRobustPlannerAgent`, `JointEnv`, `RobustNode`.
*   **Mechanism**: Min-over-models value backup during tree expansion.
*   **For details, see [Discrete Robust Planning (DROP)](#6.1)**.

**Sources:** [rl_agents/agents/robust/robust.py:9-26](), [rl_agents/agents/robust/robust.py:53-71]()

#### 6.2 Interval-Based Robust Planning (IRP)
`IntervalRobustPlannerAgent` focuses on environments that can propagate state intervals. It uses environment preprocessors to inject interval dynamics into the planning process, allowing the agent to visualize and account for trajectory uncertainty.

*   **Key Classes**: `IntervalRobustPlannerAgent`, `RobustEPCAgent`.
*   **Mechanism**: LPV model injection and confidence ellipsoid estimation.
*   **For details, see [Interval-Based Robust Planning (IRP)](#6.2)**.

**Sources:** [rl_agents/agents/robust/robust.py:74-90](), [rl_agents/agents/robust/robust_epc.py:8-25]()

#### 6.3 Constrained EPC & Linear Control
The `ConstrainedEPCAgent` extends the robust framework to continuous control tasks, specifically targeting stability and constraint satisfaction. It uses LMI-based controller synthesis (via `cvxpy`) to ensure the system remains within safe attraction basins.

*   **Key Classes**: `ConstrainedEPCAgent`, `LinearFeedbackAgent`, `IntervalFeedback`.
*   **Mechanism**: LPV/LMI stability analysis and pole placement fallback.
*   **For details, see [Constrained EPC & Linear Control](#6.3)**.

**Sources:** [rl_agents/agents/common/graphics.py:9-10](), [rl_agents/agents/robust/graphics/contrained_epc_graphics.py:12-33]()

---

### Visualization and Monitoring

Robust agents include specialized graphics classes to visualize uncertainty. For instance, `RobustEPCGraphics` can render confidence ellipses for parameter estimation and shaded intervals for predicted trajectories.

#### Graphics Dispatcher Hierarchy
```mermaid
graph TD
    subgraph "Graphics Dispatcher"
        AG["AgentGraphics.display()"]
    end

    subgraph "Robust Visualizers"
        DRPG["DiscreteRobustPlannerGraphics"]
        IRPG["IntervalRobustPlannerGraphics"]
        REPCG["RobustEPCGraphics"]
        CEPCG["ConstrainedEPCGraphics"]
    end

    AG --> DRPG
    AG --> IRPG
    AG --> REPCG
    AG --> CEPCG

    REPCG -- "Inherits" --> IRPG
    CEPCG -- "Inherits" --> REPCG
```
**Sources:** [rl_agents/agents/common/graphics.py:42-49](), [rl_agents/agents/robust/graphics/robust_epc_graphics.py:15-19](), [rl_agents/agents/robust/graphics/contrained_epc_graphics.py:12-16]()

| Visualizer | Purpose | Code Reference |
| :--- | :--- | :--- |
| `DiscreteRobustPlannerGraphics` | Displays trees with multi-model value nodes | [rl_agents/agents/robust/graphics/robust_graphics.py:9-29]() |
| `IntervalRobustPlannerGraphics` | Renders trajectory uncertainty boxes | [rl_agents/agents/robust/graphics/robust_graphics.py:43-57]() |
| `RobustEPCGraphics` | Plots parameter confidence ellipsoids | [rl_agents/agents/robust/graphics/robust_epc_graphics.py:60-100]() |
| `ConstrainedEPCGraphics` | Visualizes attraction basins and safe sets | [rl_agents/agents/robust/graphics/contrained_epc_graphics.py:35-49]() |

**Sources:** [rl_agents/agents/common/graphics.py:20-52](), [rl_agents/agents/robust/graphics/robust_graphics.py:1-130]()

---

# Page: Discrete Robust Planning (DROP)

# Discrete Robust Planning (DROP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [scripts/configs/FiniteMDPEnv/anti_vi/agents/discrete_robust_planner.json](scripts/configs/FiniteMDPEnv/anti_vi/agents/discrete_robust_planner.json)
- [scripts/configs/FiniteMDPEnv/anti_vi/benchmark.json](scripts/configs/FiniteMDPEnv/anti_vi/benchmark.json)
- [scripts/configs/FiniteMDPEnv/doors/agents/discrete_robust_planner.json](scripts/configs/FiniteMDPEnv/doors/agents/discrete_robust_planner.json)
- [scripts/configs/FiniteMDPEnv/large/agents/discrete_robust_planner.json](scripts/configs/FiniteMDPEnv/large/agents/discrete_robust_planner.json)
- [scripts/configs/FiniteMDPEnv/trap/agents/discrete_robust_planner.json](scripts/configs/FiniteMDPEnv/trap/agents/discrete_robust_planner.json)
- [scripts/configs/HighwayEnv/agents/DiscreteRobustPlannerAgent/lane_change.json](scripts/configs/HighwayEnv/agents/DiscreteRobustPlannerAgent/lane_change.json)
- [scripts/configs/IntersectionEnv/agents/DiscreteRobustPlannerAgent/multi_model.json](scripts/configs/IntersectionEnv/agents/DiscreteRobustPlannerAgent/multi_model.json)
- [scripts/configs/IntersectionEnv/agents/DiscreteRobustPlannerAgent/routes_behaviours.json](scripts/configs/IntersectionEnv/agents/DiscreteRobustPlannerAgent/routes_behaviours.json)
- [scripts/configs/IntersectionEnv/agents/Robust/known_route.json](scripts/configs/IntersectionEnv/agents/Robust/known_route.json)
- [scripts/configs/IntersectionEnv/agents/Robust/minimum_error_route.json](scripts/configs/IntersectionEnv/agents/Robust/minimum_error_route.json)
- [scripts/configs/IntersectionEnv/agents/Robust/oracle.json](scripts/configs/IntersectionEnv/agents/Robust/oracle.json)
- [scripts/configs/IntersectionEnv/agents/Robust/robut-epc.json](scripts/configs/IntersectionEnv/agents/Robust/robut-epc.json)
- [scripts/configs/IntersectionEnv/env_linear.json](scripts/configs/IntersectionEnv/env_linear.json)
- [scripts/configs/IntersectionEnv/env_multi_model.json](scripts/configs/IntersectionEnv/env_multi_model.json)
- [scripts/configs/MergeEnv/agents/MCTSAgent/assume_aggressive.json](scripts/configs/MergeEnv/agents/MCTSAgent/assume_aggressive.json)
- [scripts/configs/MergeEnv/agents/MCTSAgent/assume_defensive.json](scripts/configs/MergeEnv/agents/MCTSAgent/assume_defensive.json)
- [scripts/configs/MergeEnv/agents/MCTSAgent/assume_idm.json](scripts/configs/MergeEnv/agents/MCTSAgent/assume_idm.json)
- [scripts/configs/MergeEnv/agents/MCTSAgent/assume_linear.json](scripts/configs/MergeEnv/agents/MCTSAgent/assume_linear.json)
- [scripts/configs/MergeEnv/benchmark_robust_control.json](scripts/configs/MergeEnv/benchmark_robust_control.json)
- [scripts/configs/ObstacleEnv/agents/dqn.json](scripts/configs/ObstacleEnv/agents/dqn.json)
- [scripts/configs/ObstacleEnv/agents/model_bias.json](scripts/configs/ObstacleEnv/agents/model_bias.json)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)

</details>



The Discrete Robust Planning (DROP) framework addresses decision-making under model uncertainty by considering an ambiguity set of possible environment models. Instead of optimizing for a single nominal model, DROP agents seek to maximize the worst-case performance across all models in the set. This is implemented through a min-over-models value backup mechanism within tree search and dynamic programming architectures.

### Ambiguity Sets and Model Preprocessing

The core of robust planning in `rl-agents` is the definition of an ambiguity set $\mathcal{M} = \{M_1, M_2, \dots, M_n\}$. In the configuration, these models are generated by applying a list of `models` (preprocessors) to the true environment [rl_agents/agents/robust/robust.py:69-70]().

Each preprocessor is a list of transformations applied to the environment state, such as:
*   **Changing Vehicle Behaviors**: Switching between `LinearVehicle` and `IDMVehicle` [scripts/configs/MergeEnv/agents/MCTSAgent/assume_linear.json:15-18]().
*   **Modifying Field Values**: Setting specific attributes like `collecting_data` or `preferred_lane` [scripts/configs/IntersectionEnv/agents/DiscreteRobustPlannerAgent/multi_model.json:7-10](), [scripts/configs/HighwayEnv/agents/DiscreteRobustPlannerAgent/lane_change.json:10-13]().
*   **Structural Changes**: Overriding routes at intersections or replacing vehicle classes with uncertainty-aware versions like `RegressionVehicle` [scripts/configs/IntersectionEnv/agents/DiscreteRobustPlannerAgent/routes_behaviours.json:8-14]().

### Joint Environment Execution

To evaluate an action across the entire ambiguity set simultaneously, the framework uses the `JointEnv` class.

| Class | Responsibility |
| :--- | :--- |
| `JointEnv` | Wraps multiple environment instances and executes the same action across all of them in parallel [rl_agents/agents/robust/robust.py:9-11](). |
| `JointEnv.step(action)` | Returns a tuple of (observations, rewards, terminals, infos) for every model in the set [rl_agents/agents/robust/robust.py:13-16](). |
| `JointEnv.get_available_actions()` | Computes the union of all available actions across all models [rl_agents/agents/robust/robust.py:22-25](). |

**Sources:** [rl_agents/agents/robust/robust.py:9-26]()

### Discrete Robust Planner Implementation

The `DiscreteRobustPlannerAgent` extends the deterministic planning architecture to handle the `JointEnv`. It utilizes a specialized planner and node structure to perform robust backups.

#### Value Backup Logic
The robust version of the tree search modifies the standard Bellman backup. At each node, the value is defined as the minimum value across all models in the ambiguity set.

*   **`RobustNode`**: Inherits from `DeterministicNode` but overrides value estimation.
    *   `get_value_lower_bound()`: Returns `np.min(self.value_lower)` [rl_agents/agents/robust/robust.py:43-44]().
    *   `get_value_upper_bound()`: Returns `np.min(self.value_upper)` [rl_agents/agents/robust/robust.py:46-47]().
    *   `get_value()`: Uses the minimum upper bound across models as the node's representative value [rl_agents/agents/robust/robust.py:49-50]().

*   **`DiscreteRobustPlanner`**: An `OptimisticDeterministicPlanner` that uses `RobustNode`.
    *   `run()`: Selects the leaf with the highest robust upper bound (max-min strategy) for expansion [rl_agents/agents/robust/robust.py:37-39]().

**Sources:** [rl_agents/agents/robust/robust.py:28-54]()

### System Architecture: Robust Planning Flow

The following diagram illustrates how the `DiscreteRobustPlannerAgent` transforms a single environment into a robust planning problem using the `JointEnv` and `RobustNode` abstractions.

**DROP Data Flow and Entity Mapping**
```mermaid
graph TD
    subgraph AgentSpace ["DiscreteRobustPlannerAgent [rl_agents/agents/robust/robust.py]"]
        A["DiscreteRobustPlannerAgent"] -->|"plan(observation)"| B["preprocess_env"]
        B -->|"Create Set"| C["JointEnv [rl_agents/agents/robust/robust.py]"]
        A -->|"Uses"| D["DiscreteRobustPlanner"]
    end

    subgraph EnvSpace ["Environment Models"]
        C -->|"step(action)"| M1["Model 1 (e.g., Aggressive)"]
        C -->|"step(action)"| M2["Model 2 (e.g., Defensive)"]
        C -->|"step(action)"| Mn["Model N"]
    end

    subgraph TreeSpace ["Search Tree"]
        D -->|"Root"| RN["RobustNode [rl_agents/agents/robust/robust.py]"]
        RN -->|"expand()"| C1["Child RobustNode"]
        
        subgraph ValueLogic ["Robust Backup"]
            C1 -.->|"min(V_models)"| RN
        end
    end

    M1 & M2 & Mn -->|"Rewards/States"| C
    C -->|"Vectorized Result"| C1
```
**Sources:** [rl_agents/agents/robust/robust.py:9-71]()

### Interval Robust Planning Wrapper

For scenarios where the agent needs to delegate planning to a sub-agent while maintaining robustness (e.g., using an interval-based preprocessor), the `IntervalRobustPlannerAgent` is used.

*   **Delegation**: It wraps a `sub_agent` (e.g., an `MCTSAgent`) and configures it with a preprocessed version of the environment [rl_agents/agents/robust/robust.py:78, 89-90]().
*   **Transparency**: It implements the `AbstractAgent` interface by forwarding calls (`act`, `plan`, `record`, `save`, `load`) to the `sub_agent` [rl_agents/agents/robust/robust.py:85-108]().

**Sources:** [rl_agents/agents/robust/robust.py:74-109]()

### Configuration Example

A typical DROP configuration defines the `models` list, where each entry is a set of preprocessor instructions to create a specific hypothesis of the world.

```json
{
    "__class__": "<class 'rl_agents.agents.robust.robust.DiscreteRobustPlannerAgent'>",
    "budget": 200,
    "models": [
        [
            {"method": "set_route_at_intersection", "args": 0},
            {"method": "change_vehicles", "args": "highway_env.vehicle.behavior.IDMVehicle"}
        ],
        [
            {"method": "set_route_at_intersection", "args": 1},
            {"method": "change_vehicles", "args": "highway_env.vehicle.behavior.LinearVehicle"}
        ]
    ]
}
```
**Sources:** [scripts/configs/IntersectionEnv/agents/DiscreteRobustPlannerAgent/routes_behaviours.json:1-36](), [scripts/configs/MergeEnv/agents/MCTSAgent/assume_idm.json:15-18]()

### Class Hierarchy and Relationships

The following diagram shows how the robust planning classes inherit from the base tree search components.

**DROP Class Inheritance**
```mermaid
classDiagram
    class DeterministicPlannerAgent {
        +plan(observation)
    }
    class DiscreteRobustPlannerAgent {
        +PLANNER_TYPE DiscreteRobustPlanner
        +plan(observation)
    }
    class OptimisticDeterministicPlanner {
        +run()
    }
    class DiscreteRobustPlanner {
        +reset()
        +run()
    }
    class DeterministicNode {
        +expand()
        +backup_to_root()
    }
    class RobustNode {
        +get_value_lower_bound()
        +get_value_upper_bound()
        +get_value()
    }

    DeterministicPlannerAgent <|-- DiscreteRobustPlannerAgent : [rl_agents/agents/robust/robust.py:53]
    OptimisticDeterministicPlanner <|-- DiscreteRobustPlanner : [rl_agents/agents/robust/robust.py:28]
    DeterministicNode <|-- RobustNode : [rl_agents/agents/robust/robust.py:42]
    DiscreteRobustPlannerAgent ..> DiscreteRobustPlanner : "instantiates"
    DiscreteRobustPlanner ..> RobustNode : "creates root"
```
**Sources:** [rl_agents/agents/robust/robust.py:28-60]()

---

# Page: Interval-Based Robust Planning (IRP)

# Interval-Based Robust Planning (IRP)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/common/graphics.py](rl_agents/agents/common/graphics.py)
- [rl_agents/agents/robust/graphics/__init__.py](rl_agents/agents/robust/graphics/__init__.py)
- [rl_agents/agents/robust/graphics/contrained_epc_graphics.py](rl_agents/agents/robust/graphics/contrained_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_epc_graphics.py](rl_agents/agents/robust/graphics/robust_epc_graphics.py)
- [rl_agents/agents/robust/graphics/robust_graphics.py](rl_agents/agents/robust/graphics/robust_graphics.py)
- [rl_agents/agents/robust/robust_epc.py](rl_agents/agents/robust/robust_epc.py)
- [scripts/configs/HighwayEnv/agents/IntervalRobustPlannerAgent/baseline.json](scripts/configs/HighwayEnv/agents/IntervalRobustPlannerAgent/baseline.json)
- [scripts/configs/HighwayEnv/agents/IntervalRobustPlannerAgent/opd.json](scripts/configs/HighwayEnv/agents/IntervalRobustPlannerAgent/opd.json)
- [scripts/configs/HighwayEnv/env_easy.json](scripts/configs/HighwayEnv/env_easy.json)
- [scripts/configs/HighwayEnv/env_linear.json](scripts/configs/HighwayEnv/env_linear.json)
- [scripts/configs/RoundaboutEnv/agents/DeterministicPlannerAgent/assume_random_behaviour.json](scripts/configs/RoundaboutEnv/agents/DeterministicPlannerAgent/assume_random_behaviour.json)
- [scripts/configs/RoundaboutEnv/agents/DeterministicPlannerAgent/assume_random_route.json](scripts/configs/RoundaboutEnv/agents/DeterministicPlannerAgent/assume_random_route.json)
- [scripts/configs/RoundaboutEnv/agents/IntervalRobustPlannerAgent/behaviours.json](scripts/configs/RoundaboutEnv/agents/IntervalRobustPlannerAgent/behaviours.json)
- [scripts/configs/RoundaboutEnv/benchmark_robust_control.json](scripts/configs/RoundaboutEnv/benchmark_robust_control.json)

</details>



Interval-Based Robust Planning (IRP) addresses model uncertainty by representing unknown dynamics through interval analysis and Linear Parameter-Varying (LPV) models. Instead of planning for a single point-estimate of the environment, these agents propagate sets of possible future states (intervals or polytopes) to ensure performance under worst-case realizations within a confidence set.

## IntervalRobustPlannerAgent

The `IntervalRobustPlannerAgent` is a meta-agent that wraps a standard planning agent (the `sub_agent`) and provides it with a "robustified" environment. It uses interval observers to bound the possible trajectories of other entities in the environment.

### Robustification Pipeline
The agent prepares the planning environment through a series of `env_preprocessors` defined in its configuration. A typical pipeline involves:
1.  **Simplification**: Reducing the environment complexity.
2.  **Vehicle Substitution**: Replacing standard vehicles with uncertainty-aware models like `IntervalVehicle` or `RegressionVehicle` [scripts/configs/HighwayEnv/agents/IntervalRobustPlannerAgent/baseline.json:3-12](), [scripts/configs/RoundaboutEnv/agents/IntervalRobustPlannerAgent/behaviours.json:3-9]().

### Sub-agent Delegation
The agent delegates the actual search or optimization to a `sub_agent` (e.g., `DeterministicPlannerAgent` or `OPD`) [scripts/configs/HighwayEnv/agents/IntervalRobustPlannerAgent/baseline.json:13](). During the `plan()` phase, the `sub_agent` operates on the robustified environment where state transitions result in interval bounds rather than single points.

### System Architecture: Interval Planning
The following diagram illustrates how the `IntervalRobustPlannerAgent` transforms a standard environment into a robust one for its sub-agent.

**IRP Environment Transformation**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Uncertain Environment"]
        B["Worst-case Bounds"]
        C["Robust Plan"]
    end

    subgraph "Code Entity Space"
        Agent["IntervalRobustPlannerAgent"]
        SubAgent["sub_agent (e.g. DeterministicPlannerAgent)"]
        Env["Environment (env)"]
        RobustEnv["Robustified Env"]
        PreProc["preprocess_env()"]
        
        Agent -- "uses" --> PreProc
        PreProc -- "transforms" --> Env
        Env -- "becomes" --> RobustEnv
        Agent -- "delegates plan() to" --> SubAgent
        SubAgent -- "searches on" --> RobustEnv
    end
    
    A --> Env
    B --> RobustEnv
    C --> SubAgent
```
Sources: [rl_agents/agents/robust/robust.py:16](), [rl_agents/agents/common/factory.py:5](), [rl_agents/agents/robust/graphics/robust_graphics.py:53-57]()

---

## RobustEPCAgent

The `RobustEPCAgent` implements **Robust Estimation, Prediction, and Control (EPC)**. It maintains a confidence ellipsoid over unknown model parameters $\theta$ and uses this to derive a polytope of possible linear dynamics [rl_agents/agents/robust/robust_epc.py:8-10]().

### Key Components and Data Flow

1.  **Estimation (`ellipsoid`)**:
    Computes a confidence ellipsoid $\mathcal{C}_{N, \delta}$ for the parameter $\theta$ based on transition data $D_N = \{(x_t, u_t, \dot{x}_t)\}_{t=1}^N$ [rl_agents/agents/robust/robust_epc.py:87-94]().
    *   It assumes dynamics of the form: $\dot{x} = Ax + (\Phi x)\theta + Bu + D\omega$ [rl_agents/agents/robust/robust_epc.py:89-90]().
    *   Uses a Gramian matrix $G_{N, \lambda}$ and a radius $\beta_N$ derived under sub-Gaussian noise assumptions [rl_agents/agents/robust/robust_epc.py:108-117]().

2.  **Prediction (`polytope`)**:
    Converts the confidence ellipsoid into a confidence polytope represented by a nominal matrix $A_0$ and a list of vertices $dA$ [rl_agents/agents/robust/robust_epc.py:119-123]().
    *   The vertices define the range of possible dynamics $A(\theta) = A_0 + \sum \alpha_i dA_i$ [rl_agents/agents/robust/robust_epc.py:123]().

3.  **Control (`robustify_env`)**:
    Creates a robust version of the environment by injecting an `LPV` (Linear Parameter-Varying) interval predictor [rl_agents/agents/robust/robust_epc.py:134-148]().
    *   The `LPV` model uses the computed $A_0, dA, B, D$ and noise bounds $\omega$ [rl_agents/agents/robust/robust_epc.py:145-146]().
    *   The `sub_agent` then plans using this LPV-enabled environment [rl_agents/agents/robust/robust_epc.py:83-85]().

**Robust EPC Data Flow**
```mermaid
graph LR
    Data["self.data (x, u, dx)"] --> Ellipsoid["ellipsoid()"]
    Ellipsoid --> Poly["polytope()"]
    Poly --> LPV["highway_env.interval.LPV"]
    LPV --> RobustEnv["robustify_env()"]
    RobustEnv --> SubAgent["sub_agent.plan()"]
    
    subgraph "Estimation"
        Ellipsoid
    end
    subgraph "Prediction"
        Poly
    end
    subgraph "Control"
        SubAgent
    end
```
Sources: [rl_agents/agents/robust/robust_epc.py:75-85](), [rl_agents/agents/robust/robust_epc.py:119-132](), [rl_agents/agents/robust/robust_epc.py:143-150]()

---

## Visualization of Uncertainty

The framework provides specialized graphics classes to visualize the growth of uncertainty over the planning horizon.

### Interval Trajectory Visualization
`IntervalRobustPlannerGraphics` and `RobustEPCGraphics` render the "uncertainty tubes" predicted by the agent.
*   **Trajectory Intervals**: Displays the min/max bounds of predicted positions as colored polygons or boxes [rl_agents/agents/robust/graphics/robust_graphics.py:105-128]().
*   **Color Mapping**: Uses `UNCERTAINTY_TIME_COLORMAP` (typically Red-Yellow-Green) to represent the time dimension of the prediction [rl_agents/agents/robust/graphics/robust_graphics.py:47]().
*   **Ellipsoid Plotting**: `RobustEPCGraphics` includes `plot_ellipsoid` to visualize the parameter estimation progress, showing how the confidence set $\hat{\Theta}$ shrinks as more data is recorded [rl_agents/agents/robust/graphics/robust_epc_graphics.py:60-100]().

### Graphic Dispatcher
The `AgentGraphics` class acts as a central dispatcher, routing agents to their specific visualizers:
| Agent Class | Graphics Class |
| :--- | :--- |
| `IntervalRobustPlannerAgent` | `IntervalRobustPlannerGraphics` |
| `RobustEPCAgent` | `RobustEPCGraphics` |
| `ConstrainedEPCAgent` | `ConstrainedEPCGraphics` |

Sources: [rl_agents/agents/common/graphics.py:42-49](), [rl_agents/agents/robust/graphics/robust_graphics.py:52-79](), [rl_agents/agents/robust/graphics/robust_epc_graphics.py:15-22]()

## Configuration Examples

### IntervalRobustPlannerAgent (Highway-Env)
This configuration replaces standard vehicles with `IntervalVehicle` to enable interval propagation during planning.
```json
{
    "__class__": "rl_agents.agents.robust.robust.IntervalRobustPlannerAgent",
    "env_preprocessors": [
        {"method": "simplify"},
        {"method": "change_vehicles", "args": "highway_env.vehicle.uncertainty.prediction.IntervalVehicle"}
    ],
    "sub_agent_path": "configs/HighwayEnv/agents/IntervalRobustPlannerAgent/opd.json"
}
```
Sources: [scripts/configs/HighwayEnv/agents/IntervalRobustPlannerAgent/baseline.json:1-15]()

### RobustEPCAgent Defaults
The agent requires structural knowledge of the system ($A, B, \Phi$) to perform estimation.
*   `lambda`: Regularization parameter for the Gramian [rl_agents/agents/robust/robust_epc.py:31]().
*   `delta`: Confidence level for the ellipsoid radius [rl_agents/agents/robust/robust_epc.py:30]().
*   `parameter_box`: Bounds for the unknown $\theta$ parameters [rl_agents/agents/robust/robust_epc.py:41]().

Sources: [rl_agents/agents/robust/robust_epc.py:27-42]()

---

# Page: Constrained EPC & Linear Control

# Constrained EPC & Linear Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/control/__init__.py](rl_agents/agents/control/__init__.py)
- [rl_agents/agents/control/interval_feedback.py](rl_agents/agents/control/interval_feedback.py)
- [rl_agents/agents/control/linear_feedback.py](rl_agents/agents/control/linear_feedback.py)
- [rl_agents/agents/robust/constrained_epc.py](rl_agents/agents/robust/constrained_epc.py)
- [scripts/configs/LaneKeepingEnv/agents/constrained_epc.json](scripts/configs/LaneKeepingEnv/agents/constrained_epc.json)
- [scripts/configs/LaneKeepingEnv/agents/linear.json](scripts/configs/LaneKeepingEnv/agents/linear.json)
- [scripts/configs/LaneKeepingEnv/agents/open_loop.json](scripts/configs/LaneKeepingEnv/agents/open_loop.json)
- [scripts/configs/LaneKeepingEnv/env.json](scripts/configs/LaneKeepingEnv/env.json)
- [scripts/configs/ObstacleEnv/agents/nominal.json](scripts/configs/ObstacleEnv/agents/nominal.json)
- [scripts/configs/ObstacleEnv/agents/oracle.json](scripts/configs/ObstacleEnv/agents/oracle.json)
- [scripts/configs/ObstacleEnv/agents/robust-epc.json](scripts/configs/ObstacleEnv/agents/robust-epc.json)

</details>



The **Constrained EPC (Estimation, Prediction, and Control)** framework extends robust planning by integrating Linear Parameter-Varying (LPV) models with interval analysis and formal control synthesis. This system enables agents to handle model uncertainty through online parameter estimation while ensuring stability and constraint satisfaction via Linear Matrix Inequalities (LMI).

## Overview of Control Architecture

The architecture bridges the gap between model-free RL and formal control theory. It uses a hierarchy of feedback controllers and estimators to manage uncertainty in continuous state-action spaces, specifically targeting environments like `LaneKeepingEnv` [scripts/configs/LaneKeepingEnv/env.json:1-4]().

### Core Components
*   **LinearFeedbackAgent**: A base agent implementing standard state-feedback control $u = K(x_{ref} - x)$ [rl_agents/agents/control/linear_feedback.py:5-30]().
*   **IntervalFeedback**: An advanced controller that operates on state intervals $[x_m, x_M]$ rather than point estimates. It synthesizes gains using LMIs to ensure stability under bounded perturbations [rl_agents/agents/control/interval_feedback.py:10-55]().
*   **ConstrainedEPCAgent**: An agent that combines online parameter estimation (confidence ellipsoids) with `IntervalFeedback` to adaptively control uncertain LPV systems [rl_agents/agents/robust/constrained_epc.py:12-18]().

### Data Flow: From Estimation to Control

The following diagram illustrates how the `ConstrainedEPCAgent` processes observations to update its internal LPV model and synthesize control laws.

**Constrained EPC Logic Flow**
```mermaid
graph TD
    subgraph "Estimation (ConstrainedEPCAgent)"
        DATA["Data Buffer (state, action, derivative)"]
        ELLIP["ellipsoid()"]
        POLY["polytope()"]
        DATA --> ELLIP
        ELLIP -- "theta_n, beta_n" --> POLY
    end

    subgraph "Synthesis (IntervalFeedback)"
        LMI["stability_lmi() via cvxpy"]
        POLE["pole_placement fallback"]
        K_GAINS["K0, K1, K2 Gains"]
        POLY -- "A0, dA" --> LMI
        LMI -- "If Fail" --> POLE
        LMI -- "Success" --> K_GAINS
        POLE --> K_GAINS
    end

    subgraph "Execution"
        ACT["act(observation)"]
        OBS["interval_min, interval_max"]
        OBS --> ACT
        K_GAINS --> ACT
        ACT -- "Control Action" --> ENV["Environment"]
    end
```
Sources: [rl_agents/agents/robust/constrained_epc.py:31-76](), [rl_agents/agents/control/interval_feedback.py:66-116](), [rl_agents/agents/control/interval_feedback.py:45-55]()

---

## ConstrainedEPCAgent Implementation

The `ConstrainedEPCAgent` manages the lifecycle of a robust controller. It estimates the system parameters $\theta$ that define the dynamics:
$\dot{x} = A x + (\phi x) \theta + B u + D \omega$

### Online Parameter Estimation
The agent maintains a history of transitions to compute a confidence ellipsoid over $\theta$.
*   **`ellipsoid()`**: Computes the estimated parameter $\theta_n$, the precision matrix $G_n$, and the radius $\beta_n$ based on a bounded noise assumption [rl_agents/agents/robust/constrained_epc.py:31-62]().
*   **`polytope()`**: Converts the confidence ellipsoid into a set of vertices $dA$ for the LPV model, representing the extremes of the uncertainty [rl_agents/agents/robust/constrained_epc.py:64-76]().

### Model Robustification
The agent "robustifies" the environment by injecting an LPV model into a deep copy of the environment [rl_agents/agents/robust/constrained_epc.py:78-99](). This allows sub-agents (like planners) to reason about interval-based transitions.

Sources: [rl_agents/agents/robust/constrained_epc.py:12-124]()

---

## Interval Feedback & LMI Synthesis

The `IntervalFeedback` class is responsible for the actual control calculation and gain synthesis.

### Control Law
The agent calculates control using the interval state $\xi = [x_m - x_{ref}; x_M - x_{ref}]$:
$u = K_0 \xi + K_1 \text{pos}(\xi) + K_2 \text{neg}(\xi) + S \delta$
where $\delta$ is the extended perturbation interval [rl_agents/agents/control/interval_feedback.py:53-64]().

### Stability via LMI
The agent uses `cvxpy` to solve a Linear Matrix Inequality (LMI) that guarantees the stability of the Metzler system transformation [rl_agents/agents/control/interval_feedback.py:118-147]().
*   **`stability_lmi()`**: Defines optimization variables $P, Q, Q_p, Q_n$ and block matrix constraints `Pi` to find stabilizing gains $U_0, U_1, U_2$ [rl_agents/agents/control/interval_feedback.py:149-166]().
*   **Fallback Mechanism**: If the LMI synthesis fails, the agent falls back to standard **Pole Placement** using the `control` library to ensure a baseline level of stability [rl_agents/agents/control/interval_feedback.py:96-106]().

**System-to-Code Entity Mapping**
| Control Concept | Code Entity | File |
| :--- | :--- | :--- |
| Nominal Matrix $A_0$ | `self.config["A0"]` | [rl_agents/agents/control/interval_feedback.py:74]() |
| Uncertainty $dA$ | `self.config["dA"]` | [rl_agents/agents/control/interval_feedback.py:75]() |
| Perturbation Gain $S$ | `self.synthesize_perturbation_rejection()` | [rl_agents/agents/control/interval_feedback.py:40]() |
| Stability Solver | `self.stability_lmi()` | [rl_agents/agents/control/interval_feedback.py:118]() |
| Controller Actuation | `act(observation)` | [rl_agents/agents/control/interval_feedback.py:45]() |

Sources: [rl_agents/agents/control/interval_feedback.py:10-166]()

---

## Configuration for LaneKeepingEnv

The `ConstrainedEPCAgent` is typically configured for the `LaneKeepingEnv`, where the state includes lateral position and heading error.

### Example Configuration Snippet
The configuration defines the LPV structure via $A$, $B$, and $\phi$ matrices, along with constraints on parameters and controls.

```json
{
    "A": [[0.0, 8.3, 1.0, 0.0], [0.0, 0.0, 0.0, 1.0], [0.0, 0.0, 0.0, -8.3], [0.0, 0.0, 0.0, 0.0]],
    "phi": [...],
    "B": [[0.0], [0.0], [20.0], [8.108]],
    "parameter_box": [[1, 1], [15, 15]],
    "pole_placement": true,
    "poles": [-1, -2, -3, -4],
    "update_frequency": 10
}
```
[scripts/configs/LaneKeepingEnv/agents/constrained_epc.json:4-49]()

### Metzler System Transformation
The agent leverages properties of Metzler systems (where off-diagonal elements are non-negative) to simplify interval prediction. The `robustify_env` method prepares the system for this transformation by first stabilizing the nominal LPV model with a gain $K$ [rl_agents/agents/robust/constrained_epc.py:78-95]().

Sources: [scripts/configs/LaneKeepingEnv/agents/constrained_epc.json:1-50](), [rl_agents/agents/robust/constrained_epc.py:78-99]()

---

# Page: Environment Configurations

# Environment Configurations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [scripts/configs/FiniteMDPEnv/agents/kl-olop.json](scripts/configs/FiniteMDPEnv/agents/kl-olop.json)
- [scripts/configs/FiniteMDPEnv/agents/olop.json](scripts/configs/FiniteMDPEnv/agents/olop.json)
- [scripts/configs/FiniteMDPEnv/agents/value_iteration.json](scripts/configs/FiniteMDPEnv/agents/value_iteration.json)
- [scripts/configs/FiniteMDPEnv/env_garnet.json](scripts/configs/FiniteMDPEnv/env_garnet.json)
- [scripts/configs/FiniteMDPEnv/env_uniform.json](scripts/configs/FiniteMDPEnv/env_uniform.json)
- [setup.py](setup.py)

</details>



This page provides an overview of the environment configuration system within the `rl-agents` framework. All environment and agent configuration files are organized under the `scripts/configs/` directory. The framework uses a JSON-based configuration pattern that allows for environment registration, parameterization, and agent-to-environment mapping.

## Configuration Structure

The configuration system relies on the `Configurable` and `Serializable` classes to manage parameters [rl_agents/configuration.py:5-103](). Environments are typically loaded and configured via the `load_environment` factory function [rl_agents/agents/common/factory.py:59-94]().

### Environment JSON Schema
A standard environment configuration file includes the following keys:
*   `id`: The OpenAI Gym (Gymnasium) registration ID [rl_agents/agents/common/factory.py:75]().
*   `import_module`: The Python module to import to register the environment [rl_agents/agents/common/factory.py:72-73]().
*   `__class__`: (Optional) Used for serialization to identify the object type [rl_agents/configuration.py:99]().
*   **Parameters**: Environment-specific attributes (e.g., `num_states`, `gamma`, `mode`) which are passed to the environment's `configure()` method [rl_agents/agents/common/factory.py:89]().

### Agent-Environment Mapping
In `scripts/configs/`, each environment family has its own directory (e.g., `HighwayEnv/`, `FiniteMDPEnv/`). Inside these directories, an `agents/` sub-folder contains JSON configurations for various agents tuned specifically for that environment.

### System Configuration Flow
The following diagram illustrates how the `rl-agents` factory methods transform JSON configurations into functional code entities.

**Configuration to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Environment Specification"]
        B["Agent Specification"]
    end

    subgraph "Code Entity Space (rl_agents/agents/common/factory.py)"
        C["load_environment(env_config)"]
        D["load_agent(agent_config, env)"]
        E["gym.make(env_config['id'])"]
        F["agent_factory(env, config)"]
    end

    subgraph "Environment Instances"
        G["highway_env"]
        H["finite_mdp"]
    end

    A --> C
    C --> E
    E --> G
    E --> H
    B --> D
    D --> F
    F -- "Instantiates" --> I["AbstractAgent Subclass"]
```
Sources: [rl_agents/agents/common/factory.py:12-94](), [rl_agents/configuration.py:80-103]()

---

## Supported Environment Families

The framework categorizes environments into three primary families, each with distinct configuration requirements.

### 1. Finite MDP & Grid Environments
These environments represent discrete state and action spaces, often used for benchmarking planning algorithms like Value Iteration or OLOP.
*   **Key Environments**: `FiniteMDPEnv` (modes: garnet, uniform, loop), `GridWorld`.
*   **Example Config**: `scripts/configs/FiniteMDPEnv/env_garnet.json` defines a large-scale MDP with 100,000 states [scripts/configs/FiniteMDPEnv/env_garnet.json:1-10]().
*   **Details**: See [Finite MDP & Grid Environments](#7.1) for details on discrete dynamics and utility environments.

### 2. Highway-Env Environments
A suite of autonomous driving environments. These are highly configurable, supporting different observation types (Kinematics, Grids, Occupancy) and multi-agent setups.
*   **Key Environments**: `highway-v0`, `merge-v0`, `roundabout-v0`, `parking-v0`.
*   **Details**: See [Highway-Env Environments](#7.2) for details on observation modes and multi-agent configurations.

### 3. Classic Control Environments
Standard benchmarks from the Gymnasium library, used to validate core RL algorithms.
*   **Key Environments**: `CartPole-v0`, `MountainCar-v0`, `Pendulum-v1`.
*   **Details**: See [Classic Control Environments](#7.3) for details on agent configurations for DQN, MCTS, and CEM.

---

## Configuration Inheritance and Preprocessing

The framework supports a `base_config` mechanism to reduce redundancy in JSON files. The `load_agent_config` function recursively updates a base configuration with specific overrides [rl_agents/agents/common/factory.py:44-56]().

Additionally, environments can be modified before being passed to an agent using the `preprocess_env` utility, which allows calling specific environment methods (like robustification) via configuration [rl_agents/agents/common/factory.py:97-116]().

**Object Serialization Hierarchy**
```mermaid
graph LR
    subgraph "Configuration Classes (rl_agents/configuration.py)"
        Configurable["Configurable Class"]
        Serializable["Serializable Class"]
    end

    subgraph "Methods"
        rec_update["rec_update()"]
        to_dict["to_dict()"]
        serialize["serialize()"]
    end

    Configurable --> rec_update
    Serializable --> Pin["__dict__"]
    serialize --> Configurable
    serialize --> Serializable
    
    subgraph "JSON Files (scripts/configs/)"
        EnvJSON["env.json"]
        AgentJSON["agent.json"]
    end

    rec_update -- "Merges" --> AgentJSON
    serialize -- "Generates" --> EnvJSON
```
Sources: [rl_agents/configuration.py:5-103](), [rl_agents/agents/common/factory.py:44-56]()

---

## Related Pages
*   For details on discrete and grid-based environments, see [Finite MDP & Grid Environments](#7.1).
*   For details on autonomous driving configurations, see [Highway-Env Environments](#7.2).
*   For details on classic control benchmarks, see [Classic Control Environments](#7.3).

Sources: [rl_agents/agents/common/factory.py:1-135](), [rl_agents/configuration.py:1-104](), [scripts/configs/FiniteMDPEnv/env_garnet.json:1-10]()

---

# Page: Finite MDP & Grid Environments

# Finite MDP & Grid Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/configs/DummyEnv/dynamics.json](scripts/configs/DummyEnv/dynamics.json)
- [scripts/configs/DummyEnv/gridenv.json](scripts/configs/DummyEnv/gridenv.json)
- [scripts/configs/DummyEnv/line_env.json](scripts/configs/DummyEnv/line_env.json)
- [scripts/configs/FiniteMDPEnv/agents/kl-olop.json](scripts/configs/FiniteMDPEnv/agents/kl-olop.json)
- [scripts/configs/FiniteMDPEnv/agents/olop.json](scripts/configs/FiniteMDPEnv/agents/olop.json)
- [scripts/configs/FiniteMDPEnv/agents/value_iteration.json](scripts/configs/FiniteMDPEnv/agents/value_iteration.json)
- [scripts/configs/FiniteMDPEnv/env_bandit.json](scripts/configs/FiniteMDPEnv/env_bandit.json)
- [scripts/configs/FiniteMDPEnv/env_garnet.json](scripts/configs/FiniteMDPEnv/env_garnet.json)
- [scripts/configs/FiniteMDPEnv/env_uniform.json](scripts/configs/FiniteMDPEnv/env_uniform.json)
- [scripts/configs/FiniteMDPEnv/large/agents/mcts.json](scripts/configs/FiniteMDPEnv/large/agents/mcts.json)
- [scripts/configs/FiniteMDPEnv/large/agents/robust_value_iteration.json](scripts/configs/FiniteMDPEnv/large/agents/robust_value_iteration.json)
- [scripts/configs/FiniteMDPEnv/large/agents/value_iteration.json](scripts/configs/FiniteMDPEnv/large/agents/value_iteration.json)
- [scripts/configs/FiniteMDPEnv/large/env_1.json](scripts/configs/FiniteMDPEnv/large/env_1.json)
- [scripts/configs/FiniteMDPEnv/large/env_2.json](scripts/configs/FiniteMDPEnv/large/env_2.json)
- [scripts/configs/GridWorld/agents/kl-olop-1.json](scripts/configs/GridWorld/agents/kl-olop-1.json)
- [scripts/configs/GridWorld/agents/kl-olop.json](scripts/configs/GridWorld/agents/kl-olop.json)
- [scripts/configs/GridWorld/agents/laplace.json](scripts/configs/GridWorld/agents/laplace.json)
- [scripts/configs/GridWorld/agents/olop.json](scripts/configs/GridWorld/agents/olop.json)
- [scripts/configs/GridWorld/agents/uct.json](scripts/configs/GridWorld/agents/uct.json)
- [scripts/configs/GridWorld/collect.json](scripts/configs/GridWorld/collect.json)
- [scripts/configs/GridWorld/collect_stochastic.json](scripts/configs/GridWorld/collect_stochastic.json)
- [utils/__init__.py](utils/__init__.py)
- [utils/envs/__init__.py](utils/envs/__init__.py)

</details>



This page details the configuration and implementation of discrete state-space environments within the `rl-agents` framework. These environments range from abstract Finite Markov Decision Processes (MDPs) used for theoretical benchmarking to structured GridWorld environments for spatial navigation tasks.

## Finite MDP Environments

The `FiniteMDPEnv` (registered as `finite-mdp-v0`) is a versatile environment for testing agents on discrete MDPs with specified transition and reward matrices [scripts/configs/FiniteMDPEnv/env_garnet.json:1-3](). It supports several generation modes to test different algorithmic properties.

### MDP Generation Modes

| Mode | Description | Key Config Parameters |
| :--- | :--- | :--- |
| `garnet` | Generates Generic Average Reward Non-stationary Environments of Total-type. Used for scaling benchmarks [scripts/configs/FiniteMDPEnv/env_garnet.json:4-5](). | `num_states`, `num_actions`, `num_transitions`, `reward_sparsity` |
| `deterministic` | Explicitly defines transitions and rewards via matrices [scripts/configs/FiniteMDPEnv/large/env_1.json:4-7](). | `transition` (list of lists), `reward` (list of lists) |
| `uniform` | Transitions are sampled from a uniform distribution across states. | N/A |

### Configuration Example: Garnet MDP
A Garnet configuration allows for massive state spaces (e.g., 100,000 states) with controlled stochasticity (branching factor) [scripts/configs/FiniteMDPEnv/env_garnet.json:5-7]().

```json
{
    "id": "finite-mdp-v0",
    "import_module": "finite_mdp",
    "mode": "garnet",
    "num_states": 100000,
    "num_actions": 5,
    "num_transitions": 2,
    "reward_sparsity": 0.5,
    "max_steps": 20
}
```
Sources: [scripts/configs/FiniteMDPEnv/env_garnet.json:1-10](), [scripts/configs/FiniteMDPEnv/large/env_1.json:1-7]()

### Multi-Model Robust MDPs
For robust planning, environments can be configured with multiple transition models. The `RobustValueIterationAgent` utilizes these to find policies that perform well across an ambiguity set of models [scripts/configs/FiniteMDPEnv/large/agents/robust_value_iteration.json:2-6]().

**Entity Relationship: Robust Planning on Finite MDPs**
```mermaid
graph TD
    subgraph "Natural Language Space"
        AmbiguitySet["Ambiguity Set (Model Uncertainty)"]
        WorstCase["Worst-case Optimization"]
    end

    subgraph "Code Entity Space"
        RVI["RobustValueIterationAgent"]
        Config["models (JSON list)"]
        FiniteEnv["finite-mdp-v0"]
    end

    RVI -- "reads" --> Config
    Config -- "defines" --> FiniteEnv
    AmbiguitySet -- "mapped to" --> Config
    WorstCase -- "implemented in" --> RVI
```
Sources: [scripts/configs/FiniteMDPEnv/large/agents/robust_value_iteration.json:1-10](), [scripts/configs/FiniteMDPEnv/large/agents/value_iteration.json:1-5]()

---

## GridWorld & MiniGrid Integration

The framework supports structured spatial environments primarily through the `gym_minigrid` integration. These are used to evaluate planning agents like `OLOPAgent` and `MCTSAgent` in sparse-reward navigation tasks [scripts/configs/GridWorld/collect.json:1-4]().

### Common Grid Configurations
*   **Collect**: A 9x9 grid where the agent must navigate to collect items [scripts/configs/GridWorld/collect.json:2]().
*   **Stochastic Collect**: A variant where transitions or rewards may be noisy [scripts/configs/GridWorld/collect_stochastic.json]().

### Agent Configurations for GridWorld
Agents are often configured with high exploration constants or specific upper bounds to handle the discrete nature of these grids:
*   **KL-OLOP**: Uses a Kullback-Leibler upper bound for tighter value estimation [scripts/configs/FiniteMDPEnv/agents/kl-olop.json:6-10]().
*   **MCTS**: Configured with `step_strategy: "subtree"` to reuse planning information between steps [scripts/configs/FiniteMDPEnv/large/agents/mcts.json:5]().

Sources: [scripts/configs/GridWorld/collect.json:1-4](), [scripts/configs/FiniteMDPEnv/agents/kl-olop.json:1-12](), [scripts/configs/FiniteMDPEnv/large/agents/mcts.json:1-7]()

---

## Utility Environments (DummyEnv)

The `utils/envs/` directory contains lightweight environments for debugging and unit testing dynamics. These are often registered under the `DummyEnv` category in configurations.

### Types of Utility Envs
1.  **LineEnv**: A 1D environment for testing simple navigation [scripts/configs/DummyEnv/line_env.json:2-3]().
2.  **GridEnv**: A simplified internal grid implementation (distinct from MiniGrid) used for testing basic movement logic [scripts/configs/DummyEnv/gridenv.json]().
3.  **Dynamics**: Environments specifically designed to test transition model accuracy [scripts/configs/DummyEnv/dynamics.json]().

**Data Flow: Environment Loading**
```mermaid
graph LR
    subgraph "Config System"
        JSON["env_garnet.json"]
        Import["import_module: 'finite_mdp'"]
    end

    subgraph "Registry"
        Gym["gym.make()"]
        Utils["utils.envs"]
    end

    subgraph "Environment Instance"
        FiniteMDPEnv["FiniteMDPEnv"]
        GridEnv["GridEnv"]
    end

    JSON -- "provides ID" --> Gym
    Import -- "loads module" --> Utils
    Gym -- "instantiates" --> FiniteMDPEnv
    Utils -- "defines" --> GridEnv
```
Sources: [scripts/configs/FiniteMDPEnv/env_garnet.json:1-4](), [scripts/configs/DummyEnv/line_env.json:1-4](), [scripts/configs/DummyEnv/gridenv.json]()

---

## Summary of Environment Configs

| Category | Config Path | Primary Use Case |
| :--- | :--- | :--- |
| **Bandit** | `FiniteMDPEnv/env_bandit.json` | Single-state MDP for testing exploration [scripts/configs/FiniteMDPEnv/env_bandit.json:1-9](). |
| **Large MDP** | `FiniteMDPEnv/large/env_1.json` | 100-state deterministic MDP for planning benchmarks [scripts/configs/FiniteMDPEnv/large/env_1.json:1-6](). |
| **Navigation** | `GridWorld/collect.json` | Sparse reward navigation using `gym_minigrid` [scripts/configs/GridWorld/collect.json:1-4](). |
| **Internal Utils** | `DummyEnv/line_env.json` | Minimal 1D state space for core logic verification [scripts/configs/DummyEnv/line_env.json:1-4](). |

Sources: [scripts/configs/FiniteMDPEnv/env_bandit.json:1-9](), [scripts/configs/FiniteMDPEnv/large/env_1.json:1-6](), [scripts/configs/GridWorld/collect.json:1-4](), [scripts/configs/DummyEnv/line_env.json:1-4]()

---

# Page: Highway-Env Environments

# Highway-Env Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/configs/ExitEnv/agents/DeterministicPlannerAgent/baseline.json](scripts/configs/ExitEnv/agents/DeterministicPlannerAgent/baseline.json)
- [scripts/configs/ExitEnv/env.json](scripts/configs/ExitEnv/env.json)
- [scripts/configs/ExitEnv/env_lidar.json](scripts/configs/ExitEnv/env_lidar.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/ddqn.json](scripts/configs/HighwayEnv/agents/DQNAgent/ddqn.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/dqn.json](scripts/configs/HighwayEnv/agents/DQNAgent/dqn.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json](scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json)
- [scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json](scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json)
- [scripts/configs/HighwayEnv/env_medium.json](scripts/configs/HighwayEnv/env_medium.json)
- [scripts/configs/HighwayEnv/env_obs_attention.json](scripts/configs/HighwayEnv/env_obs_attention.json)
- [scripts/configs/IntersectionEnv/agents/DQNAgent/grid_convnet.json](scripts/configs/IntersectionEnv/agents/DQNAgent/grid_convnet.json)
- [scripts/configs/IntersectionEnv/env.json](scripts/configs/IntersectionEnv/env.json)
- [scripts/configs/IntersectionEnv/env_5fps.json](scripts/configs/IntersectionEnv/env_5fps.json)
- [scripts/configs/IntersectionEnv/env_grid.json](scripts/configs/IntersectionEnv/env_grid.json)
- [scripts/configs/IntersectionEnv/env_grid_dense.json](scripts/configs/IntersectionEnv/env_grid_dense.json)
- [scripts/configs/IntersectionEnv/env_right.json](scripts/configs/IntersectionEnv/env_right.json)
- [scripts/configs/IntersectionEnv/env_straight.json](scripts/configs/IntersectionEnv/env_straight.json)
- [scripts/configs/MergeEnv/env.json](scripts/configs/MergeEnv/env.json)
- [scripts/configs/MergeEnv/env_agg.json](scripts/configs/MergeEnv/env_agg.json)
- [scripts/configs/MergeEnv/env_def.json](scripts/configs/MergeEnv/env_def.json)
- [scripts/configs/MergeEnv/env_idm.json](scripts/configs/MergeEnv/env_idm.json)
- [scripts/configs/MergeEnv/env_linear.json](scripts/configs/MergeEnv/env_linear.json)
- [scripts/configs/ParkingEnv/OpenLoopAgent/baseline.json](scripts/configs/ParkingEnv/OpenLoopAgent/baseline.json)
- [scripts/configs/ParkingEnv/env.json](scripts/configs/ParkingEnv/env.json)
- [scripts/configs/RoundaboutEnv/agents/MCTSAgent/baseline.json](scripts/configs/RoundaboutEnv/agents/MCTSAgent/baseline.json)
- [scripts/configs/RoundaboutEnv/env.json](scripts/configs/RoundaboutEnv/env.json)
- [scripts/configs/RoundaboutEnv/env_route_0.json](scripts/configs/RoundaboutEnv/env_route_0.json)
- [scripts/configs/RoundaboutEnv/env_route_1.json](scripts/configs/RoundaboutEnv/env_route_1.json)
- [scripts/configs/SailingEnv/agents/gbop-d.json](scripts/configs/SailingEnv/agents/gbop-d.json)
- [scripts/configs/SailingEnv/agents/gbop.json](scripts/configs/SailingEnv/agents/gbop.json)
- [scripts/configs/SailingEnv/agents/vi.json](scripts/configs/SailingEnv/agents/vi.json)
- [scripts/configs/SailingEnv/env.json](scripts/configs/SailingEnv/env.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/baseline.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/baseline.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/fast.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/fast.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/single_batch.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/single_batch.json)
- [scripts/configs/TwoWayEnv/agents/BFTQAgent/test_benchmark.json](scripts/configs/TwoWayEnv/agents/BFTQAgent/test_benchmark.json)
- [scripts/configs/TwoWayEnv/env.json](scripts/configs/TwoWayEnv/env.json)

</details>



This page covers the configuration and integration of the `highway-env` suite within the `rl-agents` framework. The framework uses a standardized JSON configuration structure to interface with various autonomous driving scenarios, ranging from high-speed cruising to precision parking.

## Overview of Environment Configuration

The `rl-agents` framework interfaces with `highway-env` by specifying an environment `id` and an `import_module` (usually `highway_env`) in the environment configuration files. These configurations define the physical constraints, observation spaces, and reward structures for the agents.

### Core Configuration Structure (`env.json`)
A typical environment configuration includes:
*   **`id`**: The Gym environment registration name (e.g., `highway-v0`).
*   **`import_module`**: The module to load before creating the environment.
*   **`observation`**: A dictionary defining the observation type (Kinematics, OccupancyGrid, TimeToCollision, etc.) and its parameters.
*   **`policy_frequency`**: The frequency at which the agent provides new actions.
*   **`duration`**: The maximum length of an episode in seconds.

### Observation Modes
The environments support several observation types that dictate the input shape for the agents:

| Observation Type | Description | Config Example |
| :--- | :--- | :--- |
| **Kinematics** | List of vehicle features (x, y, vx, vy, etc.) for a fixed number of vehicles. | [scripts/configs/HighwayEnv/env_obs_attention.json:8-21]() |
| **OccupancyGrid** | A 2D grid representation of the surroundings, suitable for CNNs. | [scripts/configs/IntersectionEnv/env_grid.json:4-17]() |
| **TimeToCollision** | Specifically used in `TwoWayEnv` to track relative risk. | [scripts/configs/TwoWayEnv/env.json:5-8]() |

Sources: [scripts/configs/HighwayEnv/env_obs_attention.json:1-22](), [scripts/configs/IntersectionEnv/env_grid.json:1-19](), [scripts/configs/TwoWayEnv/env.json:1-9]()

---

## Environment Families

### HighwayEnv (`highway-v0`)
The core environment for high-speed driving. Configuration variants often adjust the number of lanes and vehicle density to scale difficulty.
*   **Key Features**: Lane changing, cruising at high speeds.
*   **Configuration**: Often paired with `EgoAttentionNetwork` in `DQNAgent` to handle a variable number of nearby vehicles.
*   **Observation**: Typically uses `Kinematics` with `absolute: false` to provide ego-relative coordinates [scripts/configs/HighwayEnv/env_obs_attention.json:9-20]().

### IntersectionEnv (`intersection-v0`)
A complex scenario involving four-way intersections with turning maneuvers.
*   **Navigation**: Uses a `destination` parameter (e.g., `"o1"`) to define the agent's goal [scripts/configs/IntersectionEnv/env_5fps.json:6]().
*   **Grid Mode**: Often configured with `OccupancyGrid` for dense spatial reasoning [scripts/configs/IntersectionEnv/env_grid_dense.json:5-16]().
*   **Agent Compatibility**: Compatible with `ConvolutionalNetwork` when using grid observations [scripts/configs/IntersectionEnv/agents/DQNAgent/grid_convnet.json:4-12]().

### MergeEnv (`merge-v0`)
Simulates a highway on-ramp where the agent must merge into main traffic.
*   **Variants**: Includes configurations for different vehicle behaviors like `IDM` (Intelligent Driver Model) or `LinearVehicle`.

### ParkingEnv (`parking-v0`)
A goal-conditioned continuous control task.
*   **Dynamics**: Requires precise steering and acceleration to reach a target parking spot.
*   **Visualization**: Configured with `show_trajectories: true` to visualize the planned path [scripts/configs/ParkingEnv/env.json:4]().

### RoundaboutEnv (`roundabout-v0`)
Focuses on entering and exiting circular junctions.
*   **Routing**: Configurable via `incoming_vehicle_destination` to test specific entry/exit paths [scripts/configs/RoundaboutEnv/env_route_1.json:4]().

### TwoWayEnv (`two-way-v0`)
A scenario with oncoming traffic on a two-lane road.
*   **Risk Management**: Uses `TimeToCollision` observations to emphasize safety [scripts/configs/TwoWayEnv/env.json:6-7]().

Sources: [scripts/configs/HighwayEnv/env_obs_attention.json:1-22](), [scripts/configs/IntersectionEnv/env_5fps.json:1-21](), [scripts/configs/IntersectionEnv/env_grid_dense.json:1-19](), [scripts/configs/ParkingEnv/env.json:1-5](), [scripts/configs/TwoWayEnv/env.json:1-9]()

---

## Data Flow: From Environment to Agent

The following diagram illustrates how environment configurations are parsed and how observations flow into different agent architectures based on the `observation` type.

### Environment Configuration and Observation Flow
```mermaid
graph TD
    subgraph "Config Files"
        ENV_JSON["env.json"]
        AGENT_JSON["agent.json"]
    end

    subgraph "Environment (highway-env)"
        ENV_ID["gym.make(id)"]
        OBS_GEN["Observation Type"]
    end

    subgraph "Agent (rl-agents)"
        DQNAgent["DQNAgent"]
        MCTSAgent["MCTSAgent"]
        BFTQAgent["BFTQAgent"]
    end

    subgraph "Models"
        MLP["MultiLayerPerceptron"]
        CNN["ConvolutionalNetwork"]
        EgoAtt["EgoAttentionNetwork"]
    end

    ENV_JSON --> ENV_ID
    ENV_ID --> OBS_GEN
    
    OBS_GEN -- "Kinematics" --> EgoAtt
    OBS_GEN -- "OccupancyGrid" --> CNN
    OBS_GEN -- "Low-Dim Vector" --> MLP

    AGENT_JSON --> DQNAgent
    DQNAgent --> Models
    BFTQAgent --> MLP
```
Sources: [scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json:4-27](), [scripts/configs/IntersectionEnv/agents/DQNAgent/grid_convnet.json:3-12](), [scripts/configs/HighwayEnv/agents/DQNAgent/dqn.json:3-6]()

---

## Advanced Observation Architectures

The `rl-agents` repository provides specialized neural network architectures in `scripts/configs/` to handle the structured data from `highway-env`.

### Ego-Attention for Kinematics
When using `Kinematics` observations, the agent must process a list of nearby vehicles. The `EgoAttentionNetwork` uses an attention mechanism to weigh the importance of different vehicles relative to the ego-vehicle.
*   **Embedding**: Separate MLPs for the ego-vehicle and "others" [scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json:5-16]().
*   **Attention**: An `EgoAttention` layer with configurable heads [scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json:18-22]().

### Convolutional Networks for Grids
For `OccupancyGrid` observations, a `ConvolutionalNetwork` is used to extract spatial features before passing them to a `head_mlp` [scripts/configs/IntersectionEnv/agents/DQNAgent/grid_convnet.json:4-12]().

### Configuration Inheritance
Agents often use `base_config` to inherit hyperparameters, only overriding the `model` definition for specific environments. For example, a Dueling DDQN might inherit from a standard DDQN config [scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json:1-15]().

### Code-to-Config Mapping
The following diagram maps specific JSON configuration keys to the internal classes and parameters used within the `rl-agents` framework.

```mermaid
classDiagram
    class ConfigFile {
        id: "highway-v0"
        import_module: "highway_env"
        observation: dict
    }
    class DQNAgentConfig {
        __class__: "DQNAgent"
        model: dict
        optimizer: dict
        exploration: dict
    }
    class ModelFactory {
        type: "EgoAttentionNetwork"
        embedding_layer: MLP
        attention_layer: EgoAttention
    }

    ConfigFile --> DQNAgentConfig : "Configures"
    DQNAgentConfig --> ModelFactory : "Instantiates model"
    ModelFactory --> "rl_agents.agents.common.models" : "References"
```

Sources: [scripts/configs/HighwayEnv/agents/DQNAgent/ego_attention.json:1-33](), [scripts/configs/HighwayEnv/agents/DQNAgent/dueling_ddqn.json:1-15](), [scripts/configs/HighwayEnv/agents/DQNAgent/dqn.json:1-23]()

---

# Page: Classic Control Environments

# Classic Control Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/configs/CartPoleEnv/DQNAgent.json](scripts/configs/CartPoleEnv/DQNAgent.json)
- [scripts/configs/CartPoleEnv/LinearAgent.json](scripts/configs/CartPoleEnv/LinearAgent.json)
- [scripts/configs/CartPoleEnv/MCTSAgent.json](scripts/configs/CartPoleEnv/MCTSAgent.json)
- [scripts/configs/CartPoleEnv/benchmark_agents.json](scripts/configs/CartPoleEnv/benchmark_agents.json)
- [scripts/configs/CartPoleEnv/env.json](scripts/configs/CartPoleEnv/env.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/baseline.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/baseline.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature01.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature01.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature02.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature02.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature10.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature10.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature16.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature16.json)
- [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature20.json](scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature20.json)
- [scripts/configs/MountainCarEnv/DQNAgent.json](scripts/configs/MountainCarEnv/DQNAgent.json)

</details>



This section documents the configuration and benchmarking of classic control environments within the `rl-agents` framework. These environments, primarily sourced from OpenAI Gym, serve as fundamental testbeds for verifying the implementation of planning and learning algorithms such as DQN, MCTS, and Linear Feedback control.

## Overview of Supported Environments

The `rl-agents` repository provides standardized JSON configurations for classic control tasks. These configurations allow for consistent evaluation and benchmarking across different agent architectures.

| Environment | Gym ID | Primary Agent Types |
| :--- | :--- | :--- |
| **CartPole** | `CartPole-v0` | DQN, MCTS, Linear Feedback |
| **MountainCar** | `MountainCar-v0` | DQN, FTQ |
| **Pendulum** | `Pendulum-v0` | CEM, DQN (discretized) |

### Environment Configuration Data Flow

The following diagram illustrates how environment configurations are loaded and utilized by the `rl_agents.trainer.evaluation.Evaluation` system to instantiate the simulation loop.

**Environment Loading Process**
```mermaid
graph TD
    subgraph "Configuration Space"
        EnvJSON["scripts/configs/CartPoleEnv/env.json"]
        AgentJSON["scripts/configs/CartPoleEnv/DQNAgent.json"]
    end

    subgraph "Code Entity Space"
        LoadEnv["rl_agents.configuration.load_environment()"]
        AgentFact["rl_agents.agents.common.factory.agent_factory()"]
        EvalClass["rl_agents.trainer.evaluation.Evaluation"]
    end

    EnvJSON --> LoadEnv
    AgentJSON --> AgentFact
    LoadEnv -->|"gym.make(id)"| EvalClass
    AgentFact -->|"AbstractAgent instance"| EvalClass
```
Sources: [scripts/configs/CartPoleEnv/env.json:1-3](), [scripts/configs/CartPoleEnv/DQNAgent.json:1-8]()

---

## CartPole-v0

CartPole is the primary benchmark for discrete action space agents. The framework provides configurations for value-based learning, tree search, and control-theoretic baselines.

### Agent Configurations

1.  **DQNAgent**: Implements a Deep Q-Network using a Multi-Layer Perceptron (MLP) with two hidden layers of 100 units each. It uses a Boltzmann exploration strategy controlled by a `tau` parameter.
    *   **Class**: `rl_agents.agents.deep_q_network.pytorch.DQNAgent` [scripts/configs/CartPoleEnv/DQNAgent.json:2-2]()
    *   **Architecture**: `MultiLayerPerceptron` with `[100, 100]` layers [scripts/configs/CartPoleEnv/DQNAgent.json:4-5]()
2.  **MCTSAgent**: A Monte-Carlo Tree Search planner that utilizes the environment's forward model for lookahead.
    *   **Class**: `rl_agents.agents.tree_search.mcts.MCTSAgent` [scripts/configs/CartPoleEnv/MCTSAgent.json:2-2]()
    *   **Budget**: 400 iterations per step [scripts/configs/CartPoleEnv/MCTSAgent.json:3-3]()
    *   **Depth**: 10 steps [scripts/configs/CartPoleEnv/MCTSAgent.json:4-4]()
3.  **LinearFeedbackAgent**: A control-theoretic baseline using a gain matrix `K`.
    *   **Class**: `rl_agents.agents.linear.linear_feedback.LinearFeedbackAgent` [scripts/configs/CartPoleEnv/LinearAgent.json:2-2]()
    *   **Parameters**: `K: [[1, 20, 20, 30]]` [scripts/configs/CartPoleEnv/LinearAgent.json:3-3]()

### Benchmarking
The `benchmark_agents.json` file defines the suite used for comparative analysis in CartPole, linking the environment to the specific agent configurations described above.

Sources: [scripts/configs/CartPoleEnv/benchmark_agents.json:1-8](), [scripts/configs/CartPoleEnv/DQNAgent.json:1-8](), [scripts/configs/CartPoleEnv/MCTSAgent.json:1-6](), [scripts/configs/CartPoleEnv/LinearAgent.json:1-4]()

---

## MountainCar-v0

MountainCar is used to test agents against sparse reward signals and the need for consistent exploration to reach the goal state.

### DQN Configuration
The DQN agent for MountainCar mirrors the CartPole architecture but is tuned for the specific dynamics of the car-on-a-hill problem.
*   **Model**: MLP with `[100, 100]` layers [scripts/configs/MountainCarEnv/DQNAgent.json:3-3]().
*   **Exploration**: `tau: 6000` for Boltzmann exploration [scripts/configs/MountainCarEnv/DQNAgent.json:4-4]().

Sources: [scripts/configs/MountainCarEnv/DQNAgent.json:1-5]()

---

## Agent Guidance with Prior Policies

While common in complex environments like `HighwayEnv`, the pattern of using a trained agent (e.g., DQN) to guide a planning agent (e.g., MCTS) is supported via `MCTSWithPriorPolicyAgent`. This is particularly useful in classic control tasks where the search space is large.

**MCTS with DQN Prior Data Flow**
```mermaid
graph LR
    subgraph "MCTSWithPriorPolicyAgent"
        MCTS["rl_agents.agents.tree_search.mcts_with_prior.MCTSWithPriorPolicyAgent"]
        Prior["rl_agents.agents.deep_q_network.pytorch.DQNAgent"]
    end

    ModelSave["baseline.tar"] -->|"load_model()"| Prior
    Prior -->|"Boltzmann(temperature)"| ActionProbs["Action Probabilities"]
    ActionProbs -->|"Prior bias"| MCTS
    MCTS -->|"Search Budget"| BestAction["Selected Action"]
```

The framework allows sweeping through `temperature` values (e.g., 0.1, 0.2, 0.5, 1.0, 2.0, 16.0) to control how much the MCTS planner relies on the DQN prior versus its own lookahead.

Sources: [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature01.json:1-12](), [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/temperature20.json:1-12](), [scripts/configs/HighwayEnv/agents/MCTSWithPriorPolicyAgent/baseline.json:1-12]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [tests/agents/dqn/test_dqn_pytorch.py](tests/agents/dqn/test_dqn_pytorch.py)
- [tests/agents/tree_search/test_mcts.py](tests/agents/tree_search/test_mcts.py)
- [tests/trainer/test_evaluation.py](tests/trainer/test_evaluation.py)

</details>



The `rl-agents` repository employs a test suite based on `pytest` to ensure the reliability of its training orchestration, reinforcement learning agents, and environment interfaces. The tests verify the lifecycle of the `Evaluation` class and the functional correctness of major algorithms like DQN and MCTS.

## Test Infrastructure & CI

The project uses GitHub Actions for continuous integration, automatically running the test suite on every push and pull request to the `master` branch. The environment is configured with Python 3.8 and includes dependencies for `pygame` and the `[deploy]` extra.

### Continuous Integration Flow
The build process follows a standard linting and testing pipeline:
1.  **Environment Setup**: Installs Python 3.8 and system-level dependencies.
2.  **Linting**: Uses `flake8` to check for syntax errors and complexity.
3.  **Execution**: Runs `pytest` from the root directory to discover and execute all tests in the `tests/` folder.

For details on the CI configuration and test organization, see [Test Coverage & CI](#8.1).

**Sources:**
- [.github/workflows/build.yml:1-39]()

## Trainer Evaluation Tests

The `Evaluation` class is tested to ensure that the training lifecycle—including episode loops, environment interactions, and metadata persistence—functions correctly. 

### Evaluation Lifecycle Verification
Tests in `tests/trainer/test_evaluation.py` verify that:
- An `Evaluation` instance can be initialized with an agent (e.g., `RandomUniformAgent`) and a `gym` environment.
- The `train()` method successfully executes the specified number of episodes.
- The system correctly creates a `run_directory` and persists `metadata` files for reproducibility.

```mermaid
graph TD
    subgraph "Evaluation Test Flow"
    A["gym.make('CartPole-v0')"] --> B["RandomUniformAgent"]
    B --> C["Evaluation(env, agent, ...)"]
    C --> D["evaluation.train()"]
    D --> E["Verify metadata in run_directory"]
    end
```

**Sources:**
- [tests/trainer/test_evaluation.py:8-19]()

## Agent Functional Tests

Individual agents are tested against standard benchmarks, primarily `CartPole-v0`, to verify their internal logic, memory management, and planning capabilities.

### Deep Q-Network (DQN)
DQN tests focus on the PyTorch implementation's ability to record transitions and manage replay memory. The test suite verifies that:
- The `DQNAgent` can interact with the environment using `act()`.
- Transitions are correctly stored in `agent.memory` via `record()`.
- The memory capacity constraints are respected after multiple steps.

### Monte-Carlo Tree Search (MCTS)
MCTS tests verify the planning budget and the agent's ability to solve simple environments. The test suite ensures that:
- The `MCTSAgent` uses its `budget` and `max_depth` configurations to select actions.
- The agent can successfully complete an episode in `CartPole-v0` reaching the maximum allowed steps.

### Agent Testing Logic
| Agent Type | Test File | Key Entities | Verification |
| :--- | :--- | :--- | :--- |
| **DQN** | `tests/agents/dqn/test_dqn_pytorch.py` | `DQNAgent`, `agent.memory` | Memory growth and `batch_size` handling. |
| **MCTS** | `tests/agents/tree_search/test_mcts.py` | `MCTSAgent`, `agent.act` | Planning success and episode completion. |

**Sources:**
- [tests/agents/dqn/test_dqn_pytorch.py:7-29]()
- [tests/agents/tree_search/test_mcts.py:5-20]()

## Code Entity Mapping

The following diagram maps the test files to the core classes they exercise within the library.

```mermaid
graph LR
    subgraph "Tests"
        T1["test_evaluation.py"]
        T2["test_dqn_pytorch.py"]
        T3["test_mcts.py"]
    end

    subgraph "rl_agents Source"
        C1["Evaluation"]
        C2["DQNAgent"]
        C3["MCTSAgent"]
        C4["RandomUniformAgent"]
    end

    T1 -- "exercises" --> C1
    T1 -- "uses" --> C4
    T2 -- "exercises" --> C2
    T3 -- "exercises" --> C3
```

**Sources:**
- [tests/trainer/test_evaluation.py:4-11]()
- [tests/agents/dqn/test_dqn_pytorch.py:8-11]()
- [tests/agents/tree_search/test_mcts.py:2-7]()

---

# Page: Test Coverage & CI

# Test Coverage & CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build.yml](.github/workflows/build.yml)
- [.gitignore](.gitignore)
- [tests/agents/dqn/test_dqn_pytorch.py](tests/agents/dqn/test_dqn_pytorch.py)
- [tests/agents/tree_search/test_mcts.py](tests/agents/tree_search/test_mcts.py)
- [tests/trainer/test_evaluation.py](tests/trainer/test_evaluation.py)

</details>



The `rl-agents` codebase employs a suite of automated tests and a Continuous Integration (CI) pipeline to ensure the reliability of its reinforcement learning algorithms and evaluation frameworks. The testing strategy spans unit tests for individual agents, integration tests for the training lifecycle, and automated quality checks via GitHub Actions.

## Continuous Integration Workflow

The project uses GitHub Actions to automate the build and test process. The workflow is triggered on every push or pull request to the `master` branch [.github/workflows/build.yml:6-10]().

### Build Pipeline Stages

The CI environment is standardized on `ubuntu-latest` using Python 3.8 [.github/workflows/build.yml:15-22](). The pipeline consists of the following steps:

1.  **Dependency Installation**: Updates `pip`, installs `pygame` (required for environment rendering), and installs the `rl-agents` package in editable mode with deployment dependencies [.github/workflows/build.yml:24-27]().
2.  **Static Analysis (Linting)**: Uses `flake8` to check for syntax errors (`E9`), undefined names (`F63`, `F7`, `F82`), and code complexity [.github/workflows/build.yml:29-34]().
3.  **Automated Testing**: Executes the test suite using `pytest` [.github/workflows/build.yml:35-38]().

### CI Data Flow Diagram

The following diagram illustrates the progression from code submission to build completion.

**CI Pipeline Architecture**
```mermaid
graph TD
    subgraph "GitHub Repository"
        A["push / pull_request"] --> B["GitHub Actions Runner"]
    end

    subgraph "Runner Environment (Ubuntu + Python 3.8)"
        B --> C["actions/checkout@v2"]
        C --> D["Install Dependencies"]
        D --> E["flake8 Linting"]
        E --> F["pytest Execution"]
    end

    subgraph "Testing Targets"
        F --> G["tests/agents/"]
        F --> H["tests/trainer/"]
    end

    F --> I{Build Status}
    I -->|Success| J["Green Checkmark"]
    I -->|Failure| K["Red Cross"]
```
**Sources:** [.github/workflows/build.yml:1-39]()

---

## Test Organization and Patterns

The test suite is located in the `tests/` directory and is structured to mirror the main package hierarchy.

### Trainer and Evaluation Tests
Tests for the training orchestration logic verify that the `Evaluation` class correctly manages the interaction between agents and environments.

*   **Implementation**: `test_evaluation` instantiates a `RandomUniformAgent` and runs it within a `gym` environment for a fixed number of episodes [tests/trainer/test_evaluation.py:8-17]().
*   **Verification**: The test ensures that the `Evaluation.train()` method correctly populates the run directory with essential artifacts, such as `metadata` files [tests/trainer/test_evaluation.py:18-19]().

### Agent Logic Tests
Agent tests focus on the functional correctness of the `act`, `record`, and `plan` cycles.

*   **Value-Based Agents (DQN)**: Tests for `DQNAgent` verify the interaction with `ReplayMemory`. The test checks if the agent can perform actions, record transitions, and fill the memory buffer to the expected capacity [tests/agents/dqn/test_dqn_pytorch.py:7-28]().
*   **Planning Agents (MCTS)**: Tests for `MCTSAgent` verify the planning budget and horizon. A common pattern is to assert that the planner can solve or sustain a simple environment (like `CartPole-v0`) for the maximum allowed steps [tests/agents/tree_search/test_mcts.py:5-19]().

### Code Entity Mapping

This diagram bridges the test files to the specific classes and methods they validate.

**Test-to-Entity Mapping**
```mermaid
graph LR
    subgraph "Test Suite (tests/)"
        T_EV["test_evaluation.py"]
        T_DQN["test_dqn_pytorch.py"]
        T_MCTS["test_mcts.py"]
    end

    subgraph "Source Code (rl_agents/)"
        C_EV["trainer.evaluation.Evaluation"]
        C_DQN["agents.deep_q_network.pytorch.DQNAgent"]
        C_MCTS["agents.tree_search.mcts.MCTSAgent"]
    end

    T_EV -- "validates" --> C_EV
    T_DQN -- "validates" --> C_DQN
    T_MCTS -- "validates" --> C_MCTS

    C_EV -- "calls" --> M_TRAIN["train()"]
    C_DQN -- "uses" --> M_REC["record()"]
    C_MCTS -- "uses" --> M_ACT["act()"]
```
**Sources:** [tests/trainer/test_evaluation.py:1-20](), [tests/agents/dqn/test_dqn_pytorch.py:1-29](), [tests/agents/tree_search/test_mcts.py:1-20]()

---

## Key Test Files and Methods

| File Path | Target Component | Key Verification Logic |
| :--- | :--- | :--- |
| `tests/trainer/test_evaluation.py` | `Evaluation` | Checks if `evaluation.train()` generates a `run_directory` containing `metadata` files [tests/trainer/test_evaluation.py:11-19](). |
| `tests/agents/dqn/test_dqn_pytorch.py` | `DQNAgent` | Simulates a loop of `agent.act()` and `agent.record()` to verify `agent.memory` capacity [tests/agents/dqn/test_dqn_pytorch.py:13-28](). |
| `tests/agents/tree_search/test_mcts.py` | `MCTSAgent` | Asserts that the MCTS planner can reach `env._max_episode_steps` in CartPole [tests/agents/tree_search/test_mcts.py:12-19](). |

### Infrastructure Utilities
*   **Pytest Cache**: The `.pytest_cache` and `.cache` directories are ignored by version control to prevent local state from leaking into the repository [.gitignore:17-18]().
*   **Torch Integration**: DQN tests utilize `pytest.importorskip("torch")` to gracefully skip tests if the PyTorch backend is not available in the environment [tests/agents/dqn/test_dqn_pytorch.py:4]().

**Sources:** [tests/trainer/test_evaluation.py:1-20](), [tests/agents/dqn/test_dqn_pytorch.py:1-29](), [tests/agents/tree_search/test_mcts.py:1-20](), [.gitignore:17-21]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [rl_agents/agents/budgeted_ftq/agent.py](rl_agents/agents/budgeted_ftq/agent.py)
- [rl_agents/agents/budgeted_ftq/bftq.py](rl_agents/agents/budgeted_ftq/bftq.py)
- [rl_agents/agents/budgeted_ftq/convex_hull_graham.py](rl_agents/agents/budgeted_ftq/convex_hull_graham.py)
- [rl_agents/agents/budgeted_ftq/graphics.py](rl_agents/agents/budgeted_ftq/graphics.py)
- [rl_agents/agents/budgeted_ftq/greedy_policy.py](rl_agents/agents/budgeted_ftq/greedy_policy.py)
- [rl_agents/agents/budgeted_ftq/models.py](rl_agents/agents/budgeted_ftq/models.py)
- [rl_agents/agents/budgeted_ftq/policies.py](rl_agents/agents/budgeted_ftq/policies.py)
- [rl_agents/agents/common/factory.py](rl_agents/agents/common/factory.py)
- [rl_agents/agents/common/models.py](rl_agents/agents/common/models.py)
- [rl_agents/agents/common/utils.py](rl_agents/agents/common/utils.py)
- [rl_agents/agents/control/__init__.py](rl_agents/agents/control/__init__.py)
- [rl_agents/agents/control/interval_feedback.py](rl_agents/agents/control/interval_feedback.py)
- [rl_agents/agents/control/linear_feedback.py](rl_agents/agents/control/linear_feedback.py)
- [rl_agents/agents/deep_q_network/abstract.py](rl_agents/agents/deep_q_network/abstract.py)
- [rl_agents/agents/deep_q_network/pytorch.py](rl_agents/agents/deep_q_network/pytorch.py)
- [rl_agents/agents/dynamic_programming/graphics.py](rl_agents/agents/dynamic_programming/graphics.py)
- [rl_agents/agents/dynamic_programming/robust_value_iteration.py](rl_agents/agents/dynamic_programming/robust_value_iteration.py)
- [rl_agents/agents/dynamic_programming/value_iteration.py](rl_agents/agents/dynamic_programming/value_iteration.py)
- [rl_agents/agents/fitted_q/abstract.py](rl_agents/agents/fitted_q/abstract.py)
- [rl_agents/agents/fitted_q/pytorch.py](rl_agents/agents/fitted_q/pytorch.py)
- [rl_agents/agents/robust/__init__.py](rl_agents/agents/robust/__init__.py)
- [rl_agents/agents/robust/constrained_epc.py](rl_agents/agents/robust/constrained_epc.py)
- [rl_agents/agents/robust/robust.py](rl_agents/agents/robust/robust.py)
- [rl_agents/agents/simple/__init__.py](rl_agents/agents/simple/__init__.py)
- [rl_agents/agents/simple/open_loop.py](rl_agents/agents/simple/open_loop.py)
- [rl_agents/agents/simple/random.py](rl_agents/agents/simple/random.py)
- [rl_agents/agents/tree_search/abstract.py](rl_agents/agents/tree_search/abstract.py)
- [rl_agents/agents/tree_search/deterministic.py](rl_agents/agents/tree_search/deterministic.py)
- [rl_agents/agents/tree_search/graphics.py](rl_agents/agents/tree_search/graphics.py)
- [rl_agents/agents/tree_search/mcts.py](rl_agents/agents/tree_search/mcts.py)
- [rl_agents/agents/tree_search/mdp_gape.py](rl_agents/agents/tree_search/mdp_gape.py)
- [rl_agents/agents/tree_search/olop.py](rl_agents/agents/tree_search/olop.py)
- [rl_agents/agents/tree_search/platypoos.py](rl_agents/agents/tree_search/platypoos.py)
- [rl_agents/configuration.py](rl_agents/configuration.py)
- [rl_agents/trainer/evaluation.py](rl_agents/trainer/evaluation.py)
- [rl_agents/trainer/state_sampler.py](rl_agents/trainer/state_sampler.py)
- [rl_agents/utils.py](rl_agents/utils.py)
- [scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json](scripts/configs/HighwayEnv/agents/OpenLoopAgent/idle.json)
- [scripts/configs/HighwayEnv/agents/PlaTyPOOSAgent/baseline.json](scripts/configs/HighwayEnv/agents/PlaTyPOOSAgent/baseline.json)
- [scripts/configs/LaneKeepingEnv/agents/constrained_epc.json](scripts/configs/LaneKeepingEnv/agents/constrained_epc.json)
- [scripts/configs/LaneKeepingEnv/agents/linear.json](scripts/configs/LaneKeepingEnv/agents/linear.json)
- [scripts/configs/LaneKeepingEnv/agents/open_loop.json](scripts/configs/LaneKeepingEnv/agents/open_loop.json)
- [scripts/configs/LaneKeepingEnv/env.json](scripts/configs/LaneKeepingEnv/env.json)
- [scripts/configs/ParkingEnv/cem.json](scripts/configs/ParkingEnv/cem.json)
- [scripts/configs/Pendulum/cem.json](scripts/configs/Pendulum/cem.json)
- [scripts/configs/Pendulum/env.json](scripts/configs/Pendulum/env.json)
- [setup.py](setup.py)
- [tests/agents/test_utils.py](tests/agents/test_utils.py)

</details>



This page provides a comprehensive reference for terms, abbreviations, and architectural concepts specific to the `rl-agents` codebase.

## Core Architectural Concepts

### Agent-Environment Interface
The framework follows a standard interaction loop where an `AbstractAgent` interacts with a `gymnasium` environment.
*   **act(state)**: Returns a single action for the current state [rl_agents/agents/tree_search/abstract.py:95-96]().
*   **plan(observation)**: Returns a sequence of actions (used primarily by planning agents) [rl_agents/agents/tree_search/abstract.py:49-68]().
*   **record(state, action, reward, next_state, done, info)**: Stores transitions for learning [rl_agents/agents/tree_search/abstract.py:92-93]().

### Configuration System
*   **Configurable**: A base class that allows objects to be initialized with a dictionary and provides a `default_config()` [rl_agents/configuration.py:1-20]().
*   **base_config**: A key used in JSON configurations to implement inheritance between configuration files [rl_agents/agents/common/factory.py:52-56]().

### Factory Pattern
*   **agent_factory**: Dynamically imports and instantiates an agent class based on the `__class__` key in a configuration [rl_agents/agents/common/factory.py:12-27]().
*   **load_environment**: Instantiates a Gymnasium environment, imports necessary modules, and applies configurations [rl_agents/agents/common/factory.py:59-94]().

**Entity Relationship: Framework Orchestration**
The following diagram illustrates how the `Evaluation` class bridges the high-level configuration to the specific code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        EVAL["Evaluation Process"]
        CFG["JSON Config"]
        ENV["Environment"]
        AGT["Agent"]
    end

    subgraph "Code Entity Space"
        EvaluationClass["rl_agents.trainer.evaluation.Evaluation"]
        AgentFactory["rl_agents.agents.common.factory.agent_factory"]
        EnvFactory["rl_agents.agents.common.factory.load_environment"]
        AbstractAgent["rl_agents.agents.common.abstract.AbstractAgent"]
    end

    EVAL --> EvaluationClass
    CFG --> AgentFactory
    ENV --> EnvFactory
    AGT --> AbstractAgent
    
    EvaluationClass -- calls --> AgentFactory
    EvaluationClass -- calls --> EnvFactory
```
Sources: [rl_agents/trainer/evaluation.py:23-47](), [rl_agents/agents/common/factory.py:12-27](), [rl_agents/agents/common/factory.py:59-94]()

---

## Algorithm Abbreviations & Jargon

| Term | Full Name | Definition |
| :--- | :--- | :--- |
| **BFTQ** | Budgeted Fitted Q-Iteration | An offline RL algorithm that optimizes a reward function subject to a cost constraint [rl_agents/agents/budgeted_ftq/bftq.py:25-52](). |
| **CEM** | Cross-Entropy Method | A sampling-based planner that iteratively refines a Gaussian distribution of action sequences [README.md:150-156](). |
| **DQN** | Deep Q-Network | A value-based RL agent using neural networks to approximate the Q-function [rl_agents/agents/deep_q_network/pytorch.py:14-30](). |
| **FTQ** | Fitted Q-Iteration | An offline RL algorithm that performs value iteration by solving a sequence of regression problems [README.md:195-200](). |
| **MCTS** | Monte-Carlo Tree Search | A planning algorithm that builds a look-ahead tree using simulations [rl_agents/agents/tree_search/mcts.py:12-19](). |
| **OLOP** | Open Loop Optimistic Planning | A planning algorithm for stochastic environments with a fixed budget [rl_agents/agents/tree_search/olop.py:11-18](). |
| **OPD** | Optimistic Planning for Deterministic Systems | A planning algorithm that expands nodes based on the highest upper bound of value in deterministic MDPs [rl_agents/agents/tree_search/deterministic.py:91-101](). |
| **UCT** | Upper Confidence bounds applied to Trees | The selection rule used in MCTS to balance exploration and exploitation [rl_agents/agents/tree_search/mcts.py:100-127](). |

Sources: [README.md:138-200](), [rl_agents/agents/budgeted_ftq/bftq.py:25-52](), [rl_agents/agents/deep_q_network/pytorch.py:14-30]()

---

## Technical Terms

### Budget
In planning agents, the `budget` refers to the number of allowed environment simulations or node expansions per decision step [rl_agents/agents/tree_search/abstract.py:120-122]().

### Closed-loop vs. Open-loop
*   **Closed-loop**: Planning where the agent considers observations/states reached after an action (e.g., standard MCTS) [rl_agents/agents/tree_search/mcts.py:125-127]().
*   **Open-loop**: Planning a sequence of actions without conditioning on intermediate states (e.g., OLOP, OPD) [rl_agents/agents/tree_search/olop.py:13-15]().

### Pareto Frontier
In `BFTQ`, this represents the set of optimal trade-offs between reward and cost. The agent computes the convex hull of these points to find the optimal mixture policy [rl_agents/agents/budgeted_ftq/bftq.py:150-160]().

### Receding Horizon
A mechanism where an agent plans for a long horizon but only executes a few steps before replanning. Controlled by the `receding_horizon` config [rl_agents/agents/tree_search/abstract.py:39-41]().

**Data Flow: Planning Execution**
The following diagram maps the planning logic to code classes.

```mermaid
graph LR
    subgraph "Planning Logic"
        ROOT["Root Node Creation"]
        EXPAND["Expansion & Simulation"]
        BACKUP["Value Backpropagation"]
        PLAN["Final Action Sequence"]
    end

    subgraph "Code Implementation"
        AbstractPlanner["rl_agents.agents.tree_search.abstract.AbstractPlanner"]
        NodeClass["rl_agents.agents.tree_search.abstract.Node"]
        RunMethod["AbstractPlanner.run()"]
        GetPlan["AbstractPlanner.get_plan()"]
    end

    ROOT --> AbstractPlanner
    EXPAND --> RunMethod
    BACKUP --> NodeClass
    PLAN --> GetPlan

    RunMethod -- uses --> NodeClass
    GetPlan -- traverses --> NodeClass
```
Sources: [rl_agents/agents/tree_search/abstract.py:109-210](), [rl_agents/agents/tree_search/abstract.py:212-237]()

---

## Visualization Entities

*   **AgentGraphics**: A dispatcher that renders agent-specific overlays (like MCTS trees) onto the environment viewer [rl_agents/trainer/evaluation.py:105-106]().
*   **TreePlot**: Generates a static Matplotlib visualization of a search tree, often saved to Tensorboard [rl_agents/agents/tree_search/graphics.py:116-135]().
*   **RewardViewer**: A real-time plotting utility for tracking episode rewards during training [rl_agents/trainer/evaluation.py:111-112]().

Sources: [rl_agents/trainer/evaluation.py:100-112](), [rl_agents/agents/tree_search/graphics.py:116-135]()