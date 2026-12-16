<!-- source: DeepWiki mcp.deepwiki.com · repo LucasAlegre/sumo-rl · page 3 RL Frameworks Integration · fetched 2026-11-13 -->

# RL Frameworks Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sumo_rl/environment/__init__.py](sumo_rl/environment/__init__.py)
- [sumo_rl/environment/env.py](sumo_rl/environment/env.py)
- [tests/gym_test.py](tests/gym_test.py)
- [tests/pz_test.py](tests/pz_test.py)

</details>



## Purpose and Scope

This document provides an overview of how SUMO-RL integrates with various reinforcement learning (RL) frameworks. SUMO-RL acts as a bridge between the SUMO traffic simulator and popular RL libraries, offering standardized interfaces that simplify the implementation of reinforcement learning algorithms for traffic signal control.

For specific details about the single-agent interface, see [Gymnasium Interface](#3.1).
For specific details about the multi-agent interface, see [PettingZoo Interface](#3.2).

## Integration Architecture Overview

SUMO-RL provides standardized interfaces to both single-agent and multi-agent reinforcement learning frameworks. These interfaces enable users to leverage powerful RL libraries without having to implement the environment-agent interaction mechanics from scratch.

### RL Framework Integration Architecture

```mermaid
graph TD
    subgraph "SUMO_Environment_Core"
        SUMO["SUMO_Simulator"]
        TraCI["traci_python_interface"]
    end
    
    subgraph "SUMO-RL_Core_Logic"
        SumoEnv["SumoEnvironment_class"]
        TS["TrafficSignal_class"]
    end
    
    subgraph "Environment_Interfaces"
        Gym["Gymnasium_Interface"]
        PZ["PettingZoo_Interface"]
    end
    
    subgraph "RL_Framework_Consumers"
        SB3["Stable-Baselines3"]
        RLlib["Ray_RLlib"]
        Custom["Custom_Agents"]
    end
    
    SUMO <--> TraCI
    TraCI <--> SumoEnv
    SumoEnv <--> TS
    
    SumoEnv -- "single_agent=True" --> Gym
    SumoEnv -- "single_agent=False" --> PZ
    
    Gym --> SB3
    Gym --> Custom
    PZ --> RLlib
    PZ --> Custom
```

Sources: [sumo_rl/environment/env.py:51-123](), [sumo_rl/environment/__init__.py:6-10]()

The diagram above illustrates how SUMO-RL bridges the gap between the SUMO traffic simulator and various RL frameworks. The `SumoEnvironment` class [sumo_rl/environment/env.py:51]() serves as the central component, interfacing with SUMO via `traci` [sumo_rl/environment/env.py:18]() and providing standardized APIs to RL frameworks.

## Environment Interface Implementations

SUMO-RL implements two primary interfaces for reinforcement learning:

1. **Gymnasium Interface**: For single-agent scenarios where one agent controls all traffic signals. This is triggered by setting `single_agent=True` in the `SumoEnvironment` constructor [sumo_rl/environment/env.py:111]().
2. **PettingZoo Interface**: For multi-agent scenarios where each traffic signal is controlled by a separate agent. This is implemented via the `SumoEnvironmentPZ` wrapper and helper functions [sumo_rl/environment/env.py:40-48]().

### Environment Interface Architecture

```mermaid
graph LR
    subgraph "SUMO-RL_Core_Entities"
        SumoEnv["SumoEnvironment"]
        TS["TrafficSignal"]
        ObsFn["ObservationFunction"]
        RewFn["reward_fn"]
    end
    
    subgraph "Interface_Registration"
        GymReg["gymnasium.envs.registration.register"]
        PZFunc["env_and_parallel_env_functions"]
    end
    
    subgraph "API_Compliance"
        GymAPI["gym.Env_API"]
        PZAEC["PettingZoo_AEC_API"]
        PZPar["PettingZoo_Parallel_API"]
    end
    
    SumoEnv -- "instantiates" --> TS
    SumoEnv -- "uses" --> ObsFn
    SumoEnv -- "calculates" --> RewFn
    
    SumoEnv -- "entry_point_for" --> GymReg
    SumoEnv -- "wrapped_by" --> PZFunc
    
    GymReg -- "exposes" --> GymAPI
    PZFunc -- "exposes" --> PZAEC
    PZFunc -- "exposes" --> PZPar
```

Sources: [sumo_rl/environment/env.py:40-51](), [sumo_rl/environment/__init__.py:6-10](), [sumo_rl/environment/observations.py:7-11]()

## Gymnasium Integration (Single-Agent)

For single-agent scenarios, SUMO-RL provides a Gymnasium-compatible environment interface. This is registered as `sumo-rl-v0` and can be instantiated using the standard Gymnasium API.

### Environment Registration

The Gymnasium environment is registered in the `sumo_rl/environment/__init__.py` file [sumo_rl/environment/__init__.py:6-10]():

```python
register(
    id="sumo-rl-v0",
    entry_point="sumo_rl.environment.env:SumoEnvironment",
    kwargs={"single_agent": True},
)
```

This registration allows users to create environments using the standard Gymnasium `gym.make()` function, which defaults the `single_agent` parameter to `True`.

### Usage Example

```python
import gymnasium as gym
import sumo_rl

env = gym.make('sumo-rl-v0',
               net_file='path_to_your_network.net.xml',
               route_file='path_to_your_routefile.rou.xml',
               use_gui=False,
               num_seconds=100)

obs, info = env.reset()
```

Sources: [tests/gym_test.py:7-15](), [sumo_rl/environment/env.py:51-123]()

## PettingZoo Integration (Multi-Agent)

For multi-agent scenarios, SUMO-RL provides PettingZoo-compatible interfaces. SUMO-RL implements both the AEC (Agent-Environment-Cycle) and Parallel API variants of PettingZoo [sumo_rl/environment/env.py:40-48]().

### Interface Functions

SUMO-RL provides two main functions for creating PettingZoo environments:

1. `env(**kwargs)`: Instantiates a PettingZoo AEC environment using `SumoEnvironmentPZ` [sumo_rl/environment/env.py:40-45]().
2. `parallel_env(**kwargs)`: Instantiates a PettingZoo Parallel environment using the `parallel_wrapper_fn` [sumo_rl/environment/env.py:48]().

### Usage Example

```python
import sumo_rl

# AEC API
env = sumo_rl.env(net_file='net.xml', route_file='rou.xml')

# Parallel API
parallel_env = sumo_rl.parallel_env(net_file='net.xml', route_file='rou.xml')
```

Sources: [sumo_rl/environment/env.py:40-48](), [tests/pz_test.py:6-27]()

## Summary of RL Framework Integration

| Interface | Class / Function | Usage | Best For |
|-----------|----------------|-------|----------|
| **Gymnasium** | `SumoEnvironment` | `gym.make('sumo-rl-v0', ...)` | Single-intersection scenarios or centralized control. |
| **PettingZoo AEC** | `env()` | `sumo_rl.env(...)` | Multi-agent scenarios with sequential (turn-based) logic. |
| **PettingZoo Parallel** | `parallel_env()` | `sumo_rl.parallel_env(...)` | Multi-agent scenarios where agents act simultaneously. |

Sources: [sumo_rl/environment/env.py:40-51](), [sumo_rl/environment/__init__.py:6-10]()

## Testing RL Framework Integrations

SUMO-RL provides test scripts to verify the correctness of the Gymnasium and PettingZoo interfaces:

- `tests/gym_test.py`: Tests the Gymnasium interface using the `gymnasium.utils.env_checker.check_env` utility [tests/gym_test.py:1-21]().
- `tests/pz_test.py`: Tests both AEC and Parallel PettingZoo interfaces using `pettingzoo.test.api_test` and `pettingzoo.test.parallel_api_test` [tests/pz_test.py:1-33]().

These tests ensure that the interfaces comply with the respective API specifications and function correctly across updates.

Sources: [tests/gym_test.py:1-21](), [tests/pz_test.py:1-33]()

---

