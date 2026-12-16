<!-- source: DeepWiki mcp.deepwiki.com · repo LucasAlegre/sumo-rl · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [experiments/ppo_4x4grid.py](experiments/ppo_4x4grid.py)
- [experiments/sarsa_double.py](experiments/sarsa_double.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)
- [sumo_rl/__init__.py](sumo_rl/__init__.py)

</details>



SUMO-RL provides a simple interface to instantiate Reinforcement Learning (RL) environments with [SUMO](https://github.com/eclipse/sumo) for Traffic Signal Control. It bridges the gap between traffic simulation and reinforcement learning by providing standardized wrappers and core logic for single and multi-agent scenarios.

## Purpose and Scope

SUMO-RL is designed to facilitate research in Traffic Signal Control (TSC) by offering:

1.  **Simple Interface**: High-level abstractions to interact with SUMO via TraCI.
2.  **Multi-agent Support**: Native support for Multi-Agent Reinforcement Learning (MARL).
3.  **Standard Compatibility**: Full integration with `gymnasium.Env` and `PettingZoo` APIs [README.md:18-24]().
4.  **Extensibility**: Modular state and reward definitions that are easily modifiable [README.md:20-20]().
5.  **Benchmarking**: Built-in support for standard traffic scenarios like RESCO [sumo_rl/__init__.py:10-19]().

Sources: [README.md:12-21](), [sumo_rl/__init__.py:1-22]()

## System Architecture

The framework follows a layered architecture, abstracting the complexity of the SUMO simulator into RL-friendly entities.

### Core Architecture Diagram

```mermaid
graph TD
    subgraph "SUMO Simulator Layer"
        SUMO["SUMO Traffic Simulator"]
        TraCI["TraCI / Libsumo Interface"]
    end
    
    subgraph "SUMO-RL Core Entities"
        SumoEnv["SumoEnvironment (env.py)"]
        TS["TrafficSignal (traffic_signal.py)"]
        ObsFn["ObservationFunction (observations.py)"]
    end
    
    subgraph "RL Framework Interfaces"
        GymEnv["Gymnasium Wrapper (single_agent=True)"]
        PZEnv["PettingZoo Wrapper (env, parallel_env)"]
    end
    
    subgraph "Agent Space"
        QL["QLAgent (q_learning.py)"]
        SARSA["TrueOnlineSarsaLambda (linear_rl)"]
        SB3["Stable-Baselines3 (DQN/PPO)"]
        RLlib["Ray RLlib (PPO)"]
    end
    
    SUMO <--> TraCI
    TraCI <--> SumoEnv
    SumoEnv <--> TS
    TS --> ObsFn
    
    SumoEnv --> GymEnv
    SumoEnv --> PZEnv
    
    GymEnv --> QL
    GymEnv --> SB3
    PZEnv --> SARSA
    PZEnv --> RLlib
```

The system uses `traci` (or `libsumo` for performance) to send commands to and retrieve data from the simulation [README.md:25-25](), [README.md:47-51]().

Sources: [sumo_rl/environment/env.py:42-76](), [sumo_rl/environment/traffic_signal.py:17-45](), [README.md:22-26]()

## Key Components

### SumoEnvironment

`SumoEnvironment` is the primary class [README.md:22-22](). It handles simulation initialization, the main simulation loop, and orchestrates multiple `TrafficSignal` instances.

| Component | Role | Code Entity |
| :--- | :--- | :--- |
| **Main Class** | Central environment controller | `SumoEnvironment` [sumo_rl/environment/env.py:51-51]() |
| **PZ Wrapper** | Multi-agent PettingZoo interface | `SumoEnvironmentPZ` [sumo_rl/environment/env.py:512-512]() |
| **PZ Factory** | Parallel environment instantiation | `parallel_env` [sumo_rl/environment/env.py:40-48]() |

Sources: [sumo_rl/environment/env.py:42-501]()

### TrafficSignal

The `TrafficSignal` class encapsulates the logic for a single intersection. It retrieves lane data (density, queue, waiting time) and executes phase changes [README.md:25-25]().

```mermaid
classDiagram
    class SumoEnvironment {
        +dict traffic_signals
        +ObservationFunction observation_class
        +reset()
        +step(action)
        +save_csv()
    }
    
    class TrafficSignal {
        +str id
        +list lanes
        +dict yellow_dict
        +compute_observation()
        +compute_reward()
        +set_next_phase(new_phase)
    }
    
    SumoEnvironment "1" *-- "many" TrafficSignal : manages
```

Sources: [sumo_rl/environment/traffic_signal.py:17-345](), [sumo_rl/environment/env.py:134-142]()

## Reinforcement Learning Components

### Observation Space
The default observation is a concatenated vector of one-hot encoded phases, a `min_green` flag, and normalized lane densities and queues [README.md:75-82]().
*   **Entity**: `ObservationFunction` [sumo_rl/__init__.py:4-4]()
*   **Customization**: Users can subclass `ObservationFunction` to define custom state representations [README.md:84-86]().

### Action Space
Actions are discrete integers mapping to green phase configurations [README.md:92-93]().
*   **Yellow Phases**: The environment automatically inserts yellow transitions based on the `yellow_time` parameter [README.md:101-101]().
*   **Decision Frequency**: Controlled by `delta_time`, defining how many simulation seconds pass between agent decisions [README.md:93-93]().

### Reward Functions
The default reward is the change in cumulative vehicle delay [README.md:109-115]().
*   **Built-in Functions**: Includes `diff-waiting-time`, `average-speed`, `queue`, and `pressure` [README.md:117-117]().
*   **Custom Rewards**: Users can pass a callable to the `reward_fn` parameter [README.md:119-127]().

Sources: [sumo_rl/environment/traffic_signal.py:220-234](), [README.md:69-128]()

## Framework Integration

SUMO-RL is designed to be framework-agnostic while providing first-class support for the Gymnasium and PettingZoo ecosystems.

### Single-Agent (Gymnasium)
When `single_agent=True` is passed to the constructor, the environment complies with the `gymnasium.Env` API [README.md:23-23](). It is registered as `sumo-rl-v0` for use with `gym.make()` [README.md:140-140]().

### Multi-Agent (PettingZoo)
For MARL, the environment follows the PettingZoo Parallel or AEC specifications.
*   **Parallel API**: `sumo_rl.parallel_env(...)` [sumo_rl/environment/env.py:40-48]()
*   **AEC API**: `sumo_rl.env(...)` [sumo_rl/environment/env.py:31-38]()

### External Library Support
*   **Stable-Baselines3**: Compatible via the Gymnasium interface [README.md:19-19]().
*   **Ray RLlib**: Integrated using the `ParallelPettingZooEnv` wrapper [experiments/ppo_4x4grid.py:37-38]().

Sources: [README.md:130-171](), [experiments/ppo_4x4grid.py:15-17]()

## Installation and Requirements

The package requires Python >= 3.9 [pyproject.toml:9-9]() and a valid SUMO installation.

### Key Dependencies
*   `gymnasium >= 0.28` [pyproject.toml:14-14]()
*   `pettingzoo >= 1.24.3` [pyproject.toml:15-15]()
*   `sumolib` and `traci >= 1.14.0` [pyproject.toml:19-20]()

### Performance Optimization
For high-performance training, users should set `LIBSUMO_AS_TRACI=1` to use the C++ `libsumo` interface, which provides an ~8x speedup [README.md:47-50]().

Sources: [README.md:31-67](), [pyproject.toml:1-21]()

---

