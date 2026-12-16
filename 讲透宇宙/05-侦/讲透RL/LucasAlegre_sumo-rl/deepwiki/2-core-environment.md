<!-- source: DeepWiki mcp.deepwiki.com · repo LucasAlegre/sumo-rl · page 2 Core Environment · fetched 2026-11-13 -->

# Core Environment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sumo_rl/environment/env.py](sumo_rl/environment/env.py)
- [sumo_rl/environment/traffic_signal.py](sumo_rl/environment/traffic_signal.py)

</details>



The Core Environment is the central component of SUMO-RL that provides the interface between the SUMO traffic simulator and reinforcement learning (RL) agents. It handles the simulation workflow, state observations, action execution, and reward calculation. This document describes the key classes and functionality of the Core Environment module.

For information about specific traffic signal control implementation, see [Traffic Signal Control](#2.1).

## Overview

The Core Environment implements reinforcement learning environments that conform to standard RL interfaces. It provides two main environment classes:

1. `SumoEnvironment` - Compatible with the Gymnasium interface for single-agent RL [sumo_rl/environment/env.py:51-487]()
2. `SumoEnvironmentPZ` - Compatible with the PettingZoo interface for multi-agent RL [sumo_rl/environment/env.py:512-627]()

These environments enable RL agents to control traffic lights in SUMO simulations through standardized observation, action, and reward mechanisms.

```mermaid
classDiagram
    class "SumoEnvironment" {
        +reset()
        +step(action)
        +close()
        +render()
        -_compute_observations()
        -_compute_rewards()
        -_compute_dones()
        -_compute_info()
    }

    class "TrafficSignal" {
        +set_next_phase(action)
        +update()
        +compute_observation()
        +compute_reward()
    }

    class "ObservationFunction" {
        +observation_space()
        +__call__()
    }

    class "traci" {
        +simulationStep()
        +trafficlight
        +vehicle
        +lane
    }

    "SumoEnvironment" --> "TrafficSignal" : manages
    "SumoEnvironment" --> "traci" : connects via TraCI
    "TrafficSignal" --> "ObservationFunction" : uses
    "TrafficSignal" --> "traci" : controls signals
```

Sources: [sumo_rl/environment/env.py:51-487](), [sumo_rl/environment/traffic_signal.py:17-120](), [sumo_rl/environment/env.py:18]()

## SumoEnvironment Class

The `SumoEnvironment` class is the primary interface for controlling traffic signals using reinforcement learning. It implements the `gym.Env` interface and manages the lifecycle of the SUMO simulation [sumo_rl/environment/env.py:51-56]().

### Initialization and Configuration

The `SumoEnvironment` class requires several key parameters to define the simulation behavior and RL interface:

| Parameter | Type | Description |
|-----------|------|-------------|
| `net_file` | str | SUMO .net.xml file defining the traffic network |
| `route_file` | str | SUMO .rou.xml file defining the vehicle routes |
| `delta_time` | int | Simulation seconds between actions (default: 5) |
| `yellow_time` | int | Duration of yellow phase in seconds (default: 2) |
| `min_green` | int | Minimum green time in seconds (default: 5) |
| `single_agent` | bool | If true, behaves like a standard Gym environment |
| `reward_fn` | Union | Reward function(s) used by the agents |
| `observation_class` | type | Class handling observations (Default: `DefaultObservationFunction`) |

Sources: [sumo_rl/environment/env.py:58-123](), [sumo_rl/environment/env.py:112-114]()

### Environment Lifecycle

The environment manages the transition between initialization, simulation steps, and cleanup.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "Initialize" : SumoEnvironment()
    "Initialize" --> "Reset" : reset()
    "Reset" --> "RunStep" : step(action)
    "RunStep" --> "RunStep" : step(action)
    "RunStep" --> "Close" : close()
    "Close" --> [*]
    
    state "RunStep" {
        direction TB
        "Apply Actions" --> "Run SUMO Steps"
        "Run SUMO Steps" --> "Update Traffic Signals"
        "Update Traffic Signals" --> "Compute Observations"
        "Compute Observations" --> "Compute Rewards"
        "Compute Rewards" --> "Compute Info"
    }
```

Sources: [sumo_rl/environment/env.py:252-277](), [sumo_rl/environment/env.py:283-308](), [sumo_rl/environment/env.py:452-469]()

## TraCI Interface and SUMO Integration

The Core Environment interfaces with SUMO through the Traffic Control Interface (`traci`), which allows external applications to control and retrieve information from SUMO during simulation runtime [sumo_rl/environment/env.py:18](). The environment can also use `LIBSUMO_AS_TRACI` for faster execution [sumo_rl/environment/env.py:37]().

```mermaid
sequenceDiagram
    participant "RL Agent" as Agent
    participant "SumoEnvironment" as Env
    participant "TrafficSignal" as Signal
    participant "traci" as TraCI
    
    Agent->>Env: step(action)
    Env->>Signal: set_next_phase(action)
    Signal->>TraCI: trafficlight.setPhase()
    
    loop For delta_time steps
        Env->>TraCI: simulationStep()
    end
    
    Env->>Signal: update()
    Env->>Signal: compute_observation()
    Signal->>TraCI: trafficlight.getControlledLanes()
    Signal-->>Env: Return observation
    
    Env->>Signal: compute_reward()
    Signal-->>Env: Return reward
    
    Env-->>Agent: Return observation, reward, etc.
```

Sources: [sumo_rl/environment/env.py:310-333](), [sumo_rl/environment/traffic_signal.py:111-113](), [sumo_rl/environment/traffic_signal.py:160]()

## Traffic Signal Management

Each traffic signal in the simulation is managed by an instance of the `TrafficSignal` class [sumo_rl/environment/traffic_signal.py:17](). It encapsulates the logic for phase transitions, including the automatic generation of yellow phases.

For details on phase management and the `yellow_dict` mechanism, see [Traffic Signal Control](#2.1).

Sources: [sumo_rl/environment/traffic_signal.py:135-154]()

## Observation and Action Spaces

### Observation Space
The environment uses an `ObservationFunction` to define the state representation. The default observation includes phase one-hot encoding, minimum green status, lane densities, and queue lengths [sumo_rl/environment/traffic_signal.py:27-35]().

For details on customizing states, see [Observation Space](#2.2).

### Action Space
The action space is discrete, where each action corresponds to a specific green phase configuration defined in the SUMO network [sumo_rl/environment/traffic_signal.py:39-40]().

For details on action mapping, see [Action Space](#2.3).

## Reward Functions

SUMO-RL supports various reward functions such as `diff-waiting-time`, `average-speed`, and `queue` [sumo_rl/environment/env.py:112](). Rewards can be scalar or multi-objective if `reward_weights` are provided [sumo_rl/environment/env.py:76]().

For details on reward calculation and custom functions, see [Reward Functions](#2.4).

## Integration with RL Frameworks

### Gymnasium Interface (Single-Agent)
When `single_agent=True` is passed to `SumoEnvironment`, the environment returns single values (not dicts) for observations and rewards, making it compatible with standard single-agent RL libraries [sumo_rl/environment/env.py:74]().

For details, see [Gymnasium Interface](#3.1).

### PettingZoo Interface (Multi-Agent)
The `SumoEnvironmentPZ` class and the `env()`/`parallel_env()` functions provide a multi-agent interface where each traffic signal is treated as an independent agent [sumo_rl/environment/env.py:40-48]().

For details, see [PettingZoo Interface](#3.2).

## System Metrics and Information

The environment collects metrics in the `info` dictionary, which can include system-wide statistics (total queue, waiting time) and per-agent metrics [sumo_rl/environment/env.py:78-79](). These metrics are also written to a CSV file if `out_csv_name` is specified [sumo_rl/environment/env.py:98]().

Sources: [sumo_rl/environment/env.py:334-346](), [sumo_rl/environment/env.py:418-450]()

---

