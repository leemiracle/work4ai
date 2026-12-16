# Page: Overview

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

# Page: Core Environment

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

# Page: Traffic Signal Control

# Traffic Signal Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mdp/action.md](docs/mdp/action.md)
- [docs/mdp/observation.md](docs/mdp/observation.md)
- [docs/mdp/reward.md](docs/mdp/reward.md)
- [sumo_rl/environment/traffic_signal.py](sumo_rl/environment/traffic_signal.py)

</details>



This document explains how individual traffic signals are modeled and controlled within the SUMO-RL environment. It covers the `TrafficSignal` class architecture, phase management, action spaces, and integration with the SUMO simulator.

## TrafficSignal Architecture

The `TrafficSignal` class represents a single traffic signal controlling an intersection. Each traffic signal operates independently but is coordinated through the parent `SumoEnvironment`. The class handles phase transitions, timing constraints, and communication with SUMO via the TraCI interface.

### TrafficSignal Class Structure

```mermaid
graph TD
    TS["TrafficSignal"] --> Init["__init__()"]
    TS --> Phase["Phase Management"]
    TS --> Action["Action Processing"]
    TS --> Obs["Observation Computing"]
    TS --> Reward["Reward Computing"]
    
    Init --> BuildPhases["_build_phases()"]
    Init --> SetupSpaces["action_space, observation_space"]
    
    Phase --> Update["update()"]
    Phase --> SetNext["set_next_phase()"]
    Phase --> TimeToAct["next_action_time"]
    
    Action --> GreenPhases["green_phases[]"]
    Action --> YellowDict["yellow_dict{}"]
    Action --> AllPhases["all_phases[]"]
    
    Obs --> ObsFn["observation_fn"]
    Obs --> LaneData["get_lanes_density(), get_lanes_queue()"]
    
    Reward --> RewardFns["reward_fns{}"]
    Reward --> ComputeReward["compute_reward()"]
    
    BuildPhases --> "Extracts green phases from SUMO"
    BuildPhases --> "Generates yellow transitions"
    SetNext --> "Manages phase transitions"
    SetNext --> "Enforces timing constraints"
```

Sources: [sumo_rl/environment/traffic_signal.py:17-119]()

### Key Responsibilities

The `TrafficSignal` class manages four primary responsibilities:

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| **Phase Management** | `_build_phases()`, `set_next_phase()`, `update()` | Constructs phase sequences and manages transitions |
| **State Monitoring** | `next_action_time`, `update()` | Tracks timing and determines when actions can be taken |
| **Data Collection** | `get_lanes_density()`, `get_lanes_queue()`, `get_average_speed()` | Gathers traffic metrics from SUMO |
| **Action Execution** | `set_next_phase()` | Applies agent decisions to SUMO traffic light |

Sources: [sumo_rl/environment/traffic_signal.py:48-119](), [sumo_rl/environment/traffic_signal.py:163-218]()

## Phase Management System

Traffic signals operate through a phase-based system where each phase represents a specific light configuration. The system distinguishes between green phases (where traffic flows) and yellow phases (transition periods).

### Phase Construction Process

```mermaid
graph LR
    SUMO["SUMO .net.xml"] --> Extract["Extract Original Phases"]
    Extract --> Filter["Filter Green Phases"]
    Filter --> Generate["Generate Yellow Transitions"]
    Generate --> Build["Build Complete Phase Set"]
    
    Filter --> GreenPhases["green_phases[]"]
    Generate --> YellowDict["yellow_dict{(i,j): phase_idx}"]
    Build --> AllPhases["all_phases[]"]
    
    GreenPhases --> "Only phases with moving traffic"
    YellowDict --> "Maps (from_phase, to_phase) to yellow_phase"
    AllPhases --> "Complete sequence for SUMO"
```

The phase construction process extracts valid green phases from SUMO's traffic light definition and automatically generates appropriate yellow transition phases between them using the `yellow_dict` mechanism.

Sources: [sumo_rl/environment/traffic_signal.py:128-161]()

### Phase Transition State Machine

```mermaid
stateDiagram-v2
    [*] --> GreenPhase
    
    GreenPhase --> CheckAction: sim_step == next_action_time
    CheckAction --> SamePhase: action == current_phase
    CheckAction --> YellowPhase: action != current_phase AND min_green satisfied
    CheckAction --> SamePhase: min_green not satisfied
    
    SamePhase --> GreenPhase: Continue current phase
    
    YellowPhase --> UpdateYellow: is_yellow = True
    UpdateYellow --> YellowWait: Wait yellow_time seconds
    YellowWait --> NewGreen: yellow_time elapsed
    NewGreen --> GreenPhase: is_yellow = False
    
    GreenPhase --> ForceChange: enforce_max_green AND time >= max_green
    ForceChange --> YellowPhase: Force next phase
```

Sources: [sumo_rl/environment/traffic_signal.py:179-204](), [sumo_rl/environment/traffic_signal.py:168-178]()

## Action Space and Control

Each traffic signal exposes a discrete action space where each action corresponds to selecting a specific green phase configuration.

### Action Space Definition

The action space is defined as `spaces.Discrete(self.num_green_phases)` where each integer action maps to a green phase index. The number of available actions depends on the intersection configuration defined in the SUMO network file.

```python
# Example: 4-way intersection typically has 4 green phases
# Action 0: North-South traffic
# Action 1: East-West traffic  
# Action 2: North-South left turns
# Action 3: East-West left turns
```

Sources: [sumo_rl/environment/traffic_signal.py:118](), [docs/mdp/action.md:8-17]()

### Action Processing Flow

```mermaid
graph TD
    Action["Agent Action"] --> ValidateAction["Validate Action Range"]
    ValidateAction --> CheckTiming["Check sim_step == next_action_time"]
    CheckTiming --> MinGreen{"min_green satisfied?"}
    
    MinGreen -->|No| KeepCurrent["Keep Current Phase"]
    MinGreen -->|Yes| SamePhase{"action == current_phase?"}
    
    SamePhase -->|Yes| KeepCurrent
    SamePhase -->|No| MaxGreen{"enforce_max_green AND time >= max_green?"}
    
    MaxGreen -->|Yes| ForceNext["Force Next Sequential Phase"]
    MaxGreen -->|No| StartYellow["Start Yellow Transition via yellow_dict"]
    
    KeepCurrent --> SetGreen["sumo.trafficlight.setRedYellowGreenState()"]
    StartYellow --> SetYellow["Set Yellow Phase State"]
    ForceNext --> SetYellow
    
    SetYellow --> UpdateNext["next_action_time = sim_step + delta_time"]
    SetGreen --> UpdateNext
```

Sources: [sumo_rl/environment/traffic_signal.py:179-204]()

## Timing Constraints

Traffic signals operate under several timing constraints that ensure realistic and safe operation.

### Timing Parameters

| Parameter | Purpose | Default | Enforcement |
|-----------|---------|---------|-------------|
| `delta_time` | Seconds between agent decisions | 5 | Actions only processed every `delta_time` seconds |
| `yellow_time` | Duration of yellow phase | 2 | Enforced during all phase transitions |
| `min_green` | Minimum green phase duration | 5 | Prevents premature phase changes |
| `max_green` | Maximum green phase duration | 50 | Optional enforcement via `enforce_max_green` |

### Timing Enforcement Logic

The timing constraints are enforced in the `set_next_phase()` method:

```python
# Minimum green check
if self.time_since_last_phase_change < self.min_green:
    # Keep current phase
    
# Maximum green enforcement
if self.enforce_max_green and self.time_since_last_phase_change >= self.max_green:
    new_phase = (self.green_phase + 1) % self.num_green_phases
```

Sources: [sumo_rl/environment/traffic_signal.py:79-83](), [sumo_rl/environment/traffic_signal.py:188-194]()

## Integration with SUMO

Traffic signals communicate with the SUMO simulator through the TraCI (Traffic Control Interface) API to monitor traffic conditions and control light states.

### SUMO Integration Architecture

```mermaid
graph TB
    TS["TrafficSignal"] --> TraCI["TraCI Interface"]
    TraCI --> SUMO["SUMO Simulator"]
    
    TS --> GetLanes["getControlledLanes()"]
    TS --> GetPhases["getAllProgramLogics()"]
    TS --> SetState["setRedYellowGreenState()"]
    TS --> GetVehicles["lane.getLastStepVehicleIDs()"]
    TS --> GetDensity["lane.getLastStepVehicleNumber()"]
    TS --> GetQueue["lane.getLastStepHaltingNumber()"]
    
    GetLanes --> TraCI
    GetPhases --> TraCI
    SetState --> TraCI
    GetVehicles --> TraCI
    GetDensity --> TraCI
    GetQueue --> TraCI
    
    TraCI --> NetworkFile[".net.xml"]
    TraCI --> RouteFile[".rou.xml"]
    TraCI --> SimulationState["Real-time Traffic State"]
```

### Key TraCI Operations

The traffic signal uses several TraCI commands to interact with SUMO:

- **Phase Control**: `setRedYellowGreenState()` sets the current light configuration.
- **Lane Monitoring**: `getLastStepVehicleNumber()`, `getLastStepHaltingNumber()` for traffic metrics.
- **Vehicle Tracking**: `getLastStepVehicleIDs()`, `getAccumulatedWaitingTime()` for rewards.
- **Network Info**: `getControlledLanes()`, `getAllProgramLogics()` for initialization.

Sources: [sumo_rl/environment/traffic_signal.py:110-116](), [sumo_rl/environment/traffic_signal.py:176-177](), [sumo_rl/environment/traffic_signal.py:294-320]()

## Multi-Agent Coordination

In multi-agent scenarios, multiple `TrafficSignal` instances operate simultaneously, each controlling a different intersection. The `SumoEnvironment` coordinates their actions and ensures synchronized execution.

### Environment-Level Coordination

```mermaid
graph TD
    Env["SumoEnvironment"] --> BuildTS["_build_traffic_signals()"]
    Env --> ApplyActions["_apply_actions()"]
    Env --> RunSteps["_run_steps()"]
    
    BuildTS --> TS1["TrafficSignal('intersection_1')"]
    BuildTS --> TS2["TrafficSignal('intersection_2')"]
    BuildTS --> TSN["TrafficSignal('intersection_n')"]
    
    ApplyActions --> SetPhase1["ts1.set_next_phase()"]
    ApplyActions --> SetPhase2["ts2.set_next_phase()"]
    ApplyActions --> SetPhaseN["tsn.set_next_phase()"]
    
    RunSteps --> CheckTime["Check next_action_time for all"]
    CheckTime --> Update1["ts1.update()"]
    CheckTime --> Update2["ts2.update()"]
    CheckTime --> UpdateN["tsn.update()"]
    
    Update1 --> TimeToAct{"sim_step == ts.next_action_time?"}
    Update2 --> TimeToAct
    UpdateN --> TimeToAct
    
    TimeToAct -->|Yes| Continue["Continue simulation"]
    TimeToAct -->|No| StepSUMO["sumo.simulationStep()"]
    StepSUMO --> CheckTime
```

The environment ensures that all traffic signals are synchronized and that SUMO simulation steps only when all signals have processed their actions for the current `delta_time` window.

Sources: [sumo_rl/environment/traffic_signal.py:87](), [sumo_rl/environment/traffic_signal.py:168-178]()

---

# Page: Observation Space

# Observation Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/gymnasium.md](docs/api/gymnasium.md)
- [docs/api/pettingzoo.md](docs/api/pettingzoo.md)
- [docs/documentation/observations.md](docs/documentation/observations.md)
- [docs/mdp/action.md](docs/mdp/action.md)
- [docs/mdp/observation.md](docs/mdp/observation.md)
- [docs/mdp/reward.md](docs/mdp/reward.md)
- [sumo_rl/environment/observations.py](sumo_rl/environment/observations.py)

</details>



## Purpose and Scope

This page documents the observation space in SUMO-RL, describing how agents perceive the traffic environment. It covers the abstract base class structure, the default observation implementation, and the data flow between the SUMO simulator and the RL environment. For information about actions that agents can take, see [Action Space](2.3), and for details on reward functions, see [Reward Functions](2.4).

## Overview

In SUMO-RL, the observation space is managed by dedicated observation function classes. Each traffic signal agent uses an observation function to retrieve state information from its local intersection.

```mermaid
graph TD
    subgraph "sumo_rl.environment.observations"
        Base["ObservationFunction (ABC)"]
        Default["DefaultObservationFunction"]
    end

    subgraph "sumo_rl.environment.traffic_signal"
        TS["TrafficSignal"]
    end

    subgraph "sumo_rl.environment.env"
        Env["SumoEnvironment"]
    end

    Base -- "Inherited by" --> Default
    TS -- "holds reference to" --> Default
    Env -- "instantiates" --> TS
    Default -- "calls methods on" --> TS
    TS -- "provides data to" --> Default
```

Sources: [sumo_rl/environment/observations.py:11-29](), [sumo_rl/environment/traffic_signal.py:8-16]()

## Observation Function Architecture

The system uses an Object-Oriented approach to define observations, allowing for easy swapping of state representations.

### ObservationFunction (Base Class)
The `ObservationFunction` is an abstract base class (ABC) that defines the interface for all observation logic. It requires two main methods to be implemented by any subclass:
- `__call__(self)`: Returns the actual observation vector (typically a `numpy.ndarray`).
- `observation_space(self)`: Returns the `gymnasium.spaces` object defining the space bounds and shape.

Sources: [sumo_rl/environment/observations.py:11-26]()

### DefaultObservationFunction
The `DefaultObservationFunction` is the standard implementation used if no custom class is provided. It constructs a normalized feature vector based on the traffic signal's current state.

```mermaid
graph LR
    subgraph "DefaultObservationFunction.__call__()"
        P["Phase One-Hot"]
        M["Min Green Flag"]
        D["Lanes Density"]
        Q["Lanes Queue"]
    end

    TS["TrafficSignal"] --> |"ts.green_phase"| P
    TS --> |"ts.time_since_last_phase_change"| M
    TS --> |"ts.get_lanes_density()"| D
    TS --> |"ts.get_lanes_queue()"| Q

    P & M & D & Q --> Combined["np.array (Observation)"]
```

Sources: [sumo_rl/environment/observations.py:29-43]()

## Default Observation Structure

The default observation is a flat `np.float32` vector. The size of this vector is dynamic, depending on the number of green phases and lanes at the specific intersection.

| Component | Code Entity / Method | Size | Range |
|-----------|----------------------|------|-------|
| **Phase ID** | `self.ts.green_phase` | `num_green_phases` | {0, 1} (One-hot) |
| **Min Green** | `self.ts.time_since_last_phase_change` | 1 | {0, 1} |
| **Density** | `self.ts.get_lanes_density()` | `len(lanes)` | [0, 1] |
| **Queue** | `self.ts.get_lanes_queue()` | `len(lanes)` | [0, 1] |

**Vector Size Calculation:**
`Total Size = ts.num_green_phases + 1 + (2 * len(ts.lanes))`

Sources: [sumo_rl/environment/observations.py:38-50]()

## Detailed Data Components

### Phase One-Hot Encoding
The current green phase index is converted into a one-hot vector. This allows the RL agent to distinguish between different signal configurations without assuming an ordinal relationship between phase IDs.
[sumo_rl/environment/observations.py:38]()

### Minimum Green Flag
This is a safety-related feature. It returns `0` if the traffic signal is still within its required `min_green` duration (plus `yellow_time`), and `1` if the signal is eligible to switch to a different phase.
[sumo_rl/environment/observations.py:39]()

### Lane Density and Queue
These values are retrieved via the `TrafficSignal` class, which interacts with the SUMO simulator to calculate:
- **Density**: The number of vehicles on the lane divided by the lane's vehicle capacity.
- **Queue**: The number of vehicles with a speed below 0.1 m/s, normalized by capacity.

Sources: [sumo_rl/environment/observations.py:40-41](), [sumo_rl/environment/traffic_signal.py:294-316]()

## Customizing Observations

To implement a custom observation space, developers must create a new class inheriting from `ObservationFunction`. This is useful for adding features like CO2 emissions, average speeds, or neighboring signal states.

### Implementation Example
```python
from sumo_rl import ObservationFunction, SumoEnvironment
import numpy as np
from gymnasium import spaces

class CustomObservation(ObservationFunction):
    def __call__(self):
        # Access the TrafficSignal instance via self.ts
        avg_speed = np.array([self.ts.get_average_speed()], dtype=np.float32)
        return avg_speed

    def observation_space(self):
        return spaces.Box(low=0, high=100, shape=(1,), dtype=np.float32)

# Pass the class to the environment constructor
env = SumoEnvironment(..., observation_class=CustomObservation)
```

Sources: [sumo_rl/environment/observations.py:11-26](), [docs/documentation/observations.md:3-15]()

## Observation Space Specification
The observation space is defined using `gymnasium.spaces.Box`. For the `DefaultObservationFunction`, the lower bound is a vector of zeros, and the upper bound is a vector of ones, as most features are normalized.

Sources: [sumo_rl/environment/observations.py:45-50]()

---

# Page: Action Space

# Action Space

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/mdp/action.md](docs/mdp/action.md)
- [docs/mdp/observation.md](docs/mdp/observation.md)
- [docs/mdp/reward.md](docs/mdp/reward.md)
- [sumo_rl/environment/traffic_signal.py](sumo_rl/environment/traffic_signal.py)

</details>



This document describes the action space structure for traffic signal control in SUMO-RL. It covers how agents select green phase configurations, the discrete action space implementation, and the phase transition mechanisms including yellow phases and timing constraints.

## Action Space Definition

The action space in SUMO-RL is discrete, implemented using `gymnasium.spaces.Discrete` [sumo_rl/environment/traffic_signal.py:118](). Each traffic signal agent selects from a set of available green phase configurations at regular intervals defined by `delta_time` [sumo_rl/environment/traffic_signal.py:79]().

```mermaid
graph TB
    subgraph "Action Space Structure"
        AS["Action Space"] --> D["spaces.Discrete(num_green_phases)"]
        D --> A0["Action 0: Green Phase 0"]
        D --> A1["Action 1: Green Phase 1"] 
        D --> A2["Action 2: Green Phase 2"]
        D --> AN["Action N: Green Phase N"]
    end
    
    subgraph "Action Values"
        A0 --> GP0["Green Phase Configuration 0"]
        A1 --> GP1["Green Phase Configuration 1"]
        A2 --> GP2["Green Phase Configuration 2"]
        AN --> GPN["Green Phase Configuration N"]
    end
    
    subgraph "Traffic Signal Implementation"
        TS["TrafficSignal"] --> SNP["set_next_phase(action)"]
        SNP --> PC["Phase Change Logic"]
        PC --> YP["Yellow Phase Insertion"]
    end
```

**Action Space Initialization**
The size of the discrete space is determined by the number of valid green phases found in the SUMO network program for that specific traffic signal [sumo_rl/environment/traffic_signal.py:118]().

Sources: [sumo_rl/environment/traffic_signal.py:38-40](), [sumo_rl/environment/traffic_signal.py:118](), [docs/mdp/action.md:8-10]()

## Green Phase Configuration

Green phases are extracted from the SUMO network file during initialization via the `_build_phases()` method [sumo_rl/environment/traffic_signal.py:128](). The system identifies valid green phases by filtering out yellow and all-red phases, creating a mapping between discrete action values and traffic light states.

```mermaid
graph LR
    subgraph "Phase Building Process"
        NF["Network File (.net.xml)"] --> PL["Phase Logic Extraction"]
        PL --> GF["Green Phase Filtering"]
        GF --> GP["Green Phases List"]
        GP --> YD["Yellow Dictionary Creation"]
        YD --> AP["All Phases Assembly"]
    end
    
    subgraph "Phase Types"
        AP --> G["Green Phases"]
        AP --> Y["Yellow Transition Phases"]
        G --> A["Actions 0...N"]
        Y --> T["Automatic Transitions"]
    end
```

**Green Phase Extraction Logic**
The system identifies green phases by checking traffic light states that contain no yellow ("y") signals and are not exclusively red ("r") or stop ("s") states [sumo_rl/environment/traffic_signal.py:137-139]().

Sources: [sumo_rl/environment/traffic_signal.py:128-141](), [docs/mdp/action.md:11-15]()

## Phase Transitions and Yellow Phases

When an agent selects a new green phase different from the current one, the system automatically inserts a yellow transition phase [docs/mdp/action.md:17](). This is handled by the `set_next_phase()` method which manages the transition logic.

```mermaid
graph TD
    subgraph "Phase Transition Process"
        CA["Current Action"] --> CMP{"Compare with\nCurrent Phase"}
        CMP -->|"Same Phase"| KG["Keep Green Phase"]
        CMP -->|"Different Phase"| CHK{"Min Green\nTime Check"}
        CHK -->|"< Min Time"| KG
        CHK -->|">= Min Time"| YP["Insert Yellow Phase"]
        YP --> WT["Wait Yellow Time"]
        WT --> NG["New Green Phase"]
    end
    
    subgraph "Timing Constraints"
        TC["Time Constraints"] --> MG["min_green"]
        TC --> YT["yellow_time"] 
        TC --> XG["max_green"]
        TC --> DT["delta_time"]
    end
```

**Yellow Phase Dictionary**
The system pre-computes yellow phases for all possible green-to-green transitions, storing them in `yellow_dict` [sumo_rl/environment/traffic_signal.py:135](). This dictionary maps a tuple of `(current_phase_index, next_phase_index)` to a specific yellow phase state where signals changing from green to red are set to yellow ("y") [sumo_rl/environment/traffic_signal.py:143-154]().

Sources: [sumo_rl/environment/traffic_signal.py:143-154](), [docs/mdp/action.md:17]()

## Action Application Process

Actions are applied through the `SumoEnvironment` which calls `_apply_actions()` [sumo_rl/environment/env.py:322](). The environment handles both single-agent (integer action) and multi-agent (dictionary of actions) formats.

```mermaid
graph TB
    subgraph "Action Application Flow"
        SA{"Single Agent\nMode?"}
        SA -->|"Yes"| SAA["Apply to ts_ids[0]"]
        SA -->|"No"| MAA["Apply to Multiple Agents"]
        
        SAA --> TAC{"time_to_act\nCheck"}
        MAA --> TAC
        
        TAC -->|"True"| SNP["set_next_phase(action)"]
        TAC -->|"False"| IG["Ignore Action"]
        
        SNP --> UPD["Update Traffic Signal"]
        UPD --> RS["Run Simulation Steps"]
    end
    
    subgraph "Environment Methods"
        ENV["SumoEnvironment"] --> AA["_apply_actions()"]
        AA --> RS2["_run_steps()"]
        RS2 --> UTS["Update Traffic Signals"]
    end
```

**Single-Agent vs Multi-Agent Application**
- **Single-Agent**: The action is a single integer applied to the first traffic signal ID [sumo_rl/environment/env.py:326-328]().
- **Multi-Agent**: The actions are provided as a dictionary where keys are traffic signal IDs and values are discrete actions [sumo_rl/environment/env.py:329-332]().

Sources: [sumo_rl/environment/env.py:322-332]()

## Timing Constraints and Enforcement

The `TrafficSignal` class enforces several timing parameters that govern the decision frequency and phase durations:

| Parameter | Description | Code Reference |
|-----------|-------------|----------------|
| `delta_time` | Seconds between agent decision points. | [sumo_rl/environment/traffic_signal.py:79]() |
| `min_green` | Minimum duration a green phase must stay active before changing. | [sumo_rl/environment/traffic_signal.py:81]() |
| `yellow_time` | Duration of the yellow transition phase. | [sumo_rl/environment/traffic_signal.py:80]() |
| `max_green` | Maximum duration for a green phase. | [sumo_rl/environment/traffic_signal.py:82]() |

```mermaid
graph LR
    subgraph "Constraint Enforcement"
        AC["Action Request"] --> MGC{"Min Green\nConstraint"}
        MGC -->|"Violated"| RP["Reject Phase Change"]
        MGC -->|"Satisfied"| XGC{"Max Green\nEnforcement"}
        
        XGC -->|"Enabled & Exceeded"| FP["Force Phase Change"]
        XGC -->|"Not Exceeded"| AP["Apply Phase Change"]
        
        RP --> CG["Continue Green"]
        FP --> NP["Next Phase"]
        AP --> TP["Target Phase"]
    end
```

**Max Green Enforcement**
If `enforce_max_green` is set to `True`, the traffic signal will automatically trigger a phase change if the current phase has been active for more than `max_green` seconds [sumo_rl/environment/traffic_signal.py:83]().

Sources: [sumo_rl/environment/traffic_signal.py:79-83](), [sumo_rl/environment/traffic_signal.py:187-189]()

## Fixed Traffic Signal Mode

If the environment is initialized with `fixed_ts=True` [sumo_rl/environment/env.py:108](), the RL agent's actions are ignored. The traffic signals instead follow the default SUMO program defined in the network file. In this mode, the number of "green phases" is calculated as the total number of phases divided by 2 (assuming green-yellow pairs) [sumo_rl/environment/traffic_signal.py:130-132]().

Sources: [sumo_rl/environment/env.py:108](), [sumo_rl/environment/traffic_signal.py:130-132]()

---

# Page: Reward Functions

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_static/actions.png](docs/_static/actions.png)
- [docs/_static/reward.png](docs/_static/reward.png)
- [docs/mdp/action.md](docs/mdp/action.md)
- [docs/mdp/observation.md](docs/mdp/observation.md)
- [docs/mdp/reward.md](docs/mdp/reward.md)
- [sumo_rl/environment/traffic_signal.py](sumo_rl/environment/traffic_signal.py)

</details>



This document explains the reward function system in SUMO-RL, which determines how traffic signal agents are rewarded for their actions. The reward functions evaluate the performance of traffic signal control decisions and provide learning signals to reinforcement learning agents.

For information about observation spaces, see [Observation Space](2.2). For details about action spaces, see [Action Space](2.3).

## Overview

The reward function system in SUMO-RL is designed to be flexible and extensible. It supports built-in reward functions, custom reward functions, multi-objective rewards, and per-agent reward configuration. The system is primarily implemented in the `TrafficSignal` class [sumo_rl/environment/traffic_signal.py:17-43]() and integrated with the main `SumoEnvironment`.

## Built-in Reward Functions

SUMO-RL provides several built-in reward functions that cover common traffic optimization objectives. These are registered in the `TrafficSignal.reward_fns` dictionary [sumo_rl/environment/traffic_signal.py:340-346]().

| Reward Function | Key | Description | Implementation |
|---|---|---|---|
| Differential Waiting Time | `diff-waiting-time` | Change in cumulative waiting time (default) | `_diff_waiting_time_reward()` |
| Average Speed | `average-speed` | Normalized average speed of vehicles | `_average_speed_reward()` |
| Queue Length | `queue` | Negative total number of queued vehicles | `_queue_reward()` |
| Pressure | `pressure` | Difference between outgoing and incoming vehicles | `_pressure_reward()` |
| CO2 Emissions | `co2` | Negative CO2 emissions (in mg/s) | `_co2_reward()` |

Sources: [sumo_rl/environment/traffic_signal.py:340-346](), [sumo_rl/environment/traffic_signal.py:220-233]()

### Differential Waiting Time (Default)

The default reward function measures the change in cumulative vehicle delay between time steps [docs/mdp/reward.md:8-14]():

$$reward = last\_waiting\_time - current\_waiting\_time$$

This encourages the agent to minimize total waiting time across all vehicles approaching the intersection. The implementation tracks `self.last_ts_waiting_time` to calculate the delta [sumo_rl/environment/traffic_signal.py:229-233]().

### Average Speed

Returns the average speed of vehicles in the intersection, normalized by their maximum allowed speeds [sumo_rl/environment/traffic_signal.py:266-277](). It returns 1.0 when no vehicles are present to avoid penalizing empty networks [sumo_rl/environment/traffic_signal.py:276-277]().

### Queue Length

Returns the negative total number of halting vehicles (speed < 0.1 m/s) in incoming lanes [sumo_rl/environment/traffic_signal.py:318-320](). This encourages the agent to minimize physical queues.

### Pressure

Calculates the pressure as the difference between vehicles on incoming lanes and vehicles on outgoing lanes [sumo_rl/environment/traffic_signal.py:279-283](). This is a common metric in traffic engineering to balance flow.

Sources: [sumo_rl/environment/traffic_signal.py:220-233](), [docs/mdp/reward.md:8-14]()

## Reward Function Architecture

The reward system follows a modular architecture where reward functions are registered and can be selected by string keys, provided as callables, or combined as lists for multi-objective RL.

### Reward Initialization Logic
The `TrafficSignal` constructor handles the parsing of the `reward_fn` parameter [sumo_rl/environment/traffic_signal.py:94-105]():
1. If a **List** is provided, `reward_dim` becomes the list length, enabling multi-objective output.
2. If `reward_weights` are provided, the rewards are scalarized (linear combination), and `reward_dim` is set back to 1.
3. If a **String** is provided, it is looked up in the `reward_fns` registry via `_get_reward_fn_from_string()` [sumo_rl/environment/traffic_signal.py:120-126]().

### Reward Entities and Data Flow

```mermaid
graph TD
    SE["SumoEnvironment"] -- "instantiates" --> TS["TrafficSignal"]
    TS -- "calls" --> RF_REG["TrafficSignal.reward_fns (dict)"]
    
    subgraph "Natural Language to Code Mapping"
    DWT["'diff-waiting-time'"] --- R1["_diff_waiting_time_reward"]
    AS["'average-speed'"] --- R2["_average_speed_reward"]
    Q["'queue'"] --- R3["_queue_reward"]
    P["'pressure'"] --- R4["_pressure_reward"]
    CO2["'co2'"] --- R5["_co2_reward"]
    end

    RF_REG --> R1
    RF_REG --> R2
    RF_REG --> R3
    RF_REG --> R4
    RF_REG --> R5

    TS -- "executes" --> COMP["compute_reward()"]
    COMP -- "uses" --> RL["reward_list"]
    RL -- "multi-objective" --> SCAL["Scalarization (if reward_weights)"]
```

Sources: [sumo_rl/environment/traffic_signal.py:90-105](), [sumo_rl/environment/traffic_signal.py:340-346](), [sumo_rl/environment/traffic_signal.py:209-218]()

## Reward Computation Flow

The reward computation occurs during the environment step.

```mermaid
graph TD
    STEP["SumoEnvironment.step()"] --> COMP_ALL["_compute_rewards()"]
    COMP_ALL --> LOOP["For each ts in traffic_signals"]
    LOOP --> TS_COMP["TrafficSignal.compute_reward()"]
    
    TS_COMP --> LIST_PROC["Iterate over reward_list"]
    LIST_PROC --> CALC["fn(self)"]
    
    CALC --> WEIGHTS{"reward_weights?"}
    WEIGHTS -- "Yes" --> DOT["np.dot(rewards, weights)"]
    WEIGHTS -- "No" --> RAW["Return list/array"]
    
    DOT --> FIN["self.last_reward"]
    RAW --> FIN
```

Sources: [sumo_rl/environment/env.py:362-370](), [sumo_rl/environment/traffic_signal.py:209-218]()

## Customization Mechanisms

### 1. Custom Callable
You can pass a function directly to the `SumoEnvironment` constructor [docs/mdp/reward.md:18-25]().

```python
def my_reward_fn(traffic_signal):
    return traffic_signal.get_average_speed()

env = SumoEnvironment(..., reward_fn=my_reward_fn)
```

### 2. Registering via Decorator
The `register_reward_fn` class method allows adding new functions to the global registry [sumo_rl/environment/traffic_signal.py:328-338]().

```python
@TrafficSignal.register_reward_fn
def custom_co2_reward(ts):
    return -ts.get_co2_emission()

# Now usable via string
env = SumoEnvironment(..., reward_fn="custom_co2_reward")
```

### 3. Multi-Objective and Weighting
The environment supports returning a vector of rewards for multi-objective algorithms or a weighted sum for scalarization [sumo_rl/environment/traffic_signal.py:94-103]().

```python
# Returns a vector of 2 values
env = SumoEnvironment(..., reward_fn=["diff-waiting-time", "queue"])

# Returns a single scalar: 0.8*diff + 0.2*queue
env = SumoEnvironment(..., 
    reward_fn=["diff-waiting-time", "queue"], 
    reward_weights=[0.8, 0.2]
)
```

## TrafficSignal Data API for Rewards

When writing custom reward functions, the following `TrafficSignal` methods provide the necessary simulation data:

| Method | Description | Source |
|---|---|---|
| `get_waiting_time_per_lane()` | Current waiting time per lane | [line 243]() |
| `get_accumulated_waiting_time_per_lane()` | Cumulative waiting time per lane | [line 251]() |
| `get_average_speed()` | Avg speed normalized by lane max speed | [line 266]() |
| `get_pressure()` | Outgoing flow minus incoming flow | [line 279]() |
| `get_co2_emission()` | Sum of CO2 for all vehicles in controlled lanes | [line 310]() |
| `get_total_queued()` | Total vehicles with speed < 0.1 m/s | [line 318]() |

Sources: [sumo_rl/environment/traffic_signal.py:243-320]()

---

# Page: RL Frameworks Integration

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

# Page: Gymnasium Interface

# Gymnasium Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/api/gymnasium.md](docs/api/gymnasium.md)
- [docs/api/pettingzoo.md](docs/api/pettingzoo.md)
- [docs/documentation/observations.md](docs/documentation/observations.md)
- [sumo_rl/environment/__init__.py](sumo_rl/environment/__init__.py)
- [sumo_rl/environment/env.py](sumo_rl/environment/env.py)
- [tests/gym_test.py](tests/gym_test.py)
- [tests/pz_test.py](tests/pz_test.py)

</details>



This page describes how to use SUMO-RL with the Gymnasium single-agent reinforcement learning interface. This interface is suitable for traffic networks with a single traffic signal or scenarios where a single agent controls the entire system.

## Purpose and Scope

The Gymnasium interface provides a standard single-agent RL environment that follows the [Gymnasium API specification](https://gymnasium.farama.org/). It utilizes the core `SumoEnvironment` class [sumo_rl/environment/env.py:51-86]() with the `single_agent` parameter set to `True`. This configuration ensures that the environment returns single values for observations, rewards, and termination flags rather than dictionaries, making it compatible with popular single-agent RL libraries like Stable-Baselines3.

## Environment Registration

SUMO-RL automatically registers a Gymnasium environment with the ID `sumo-rl-v0` when the package is imported. This registration occurs in the environment initialization module and creates a factory for single-agent environments.

```mermaid
graph TD
    A["Import sumo_rl"] --> B["sumo_rl/environment/__init__.py"]
    B --> C["gymnasium.envs.registration.register()"]
    C --> D["ID: 'sumo-rl-v0'"]
    C --> E["entry_point: 'sumo_rl.environment.env:SumoEnvironment'"]
    C --> F["kwargs: {'single_agent': True}"]
    
    G["gym.make('sumo-rl-v0', ...)"] --> H["SumoEnvironment(single_agent=True, ...)"]
    H["SumoEnvironment"] -- "If single_agent=True" --> I["Single Agent API (Returns Tensors)"]
    H -- "If single_agent=False" --> J["Multi-Agent API (Returns Dicts)"]
```

**Environment Registration Flow**

Sources: [sumo_rl/environment/__init__.py:6-10](), [sumo_rl/environment/env.py:51-123]()

## Usage Pattern

The environment is instantiated using the standard `gym.make()` function with network and route configuration parameters. The resulting environment follows the standard Gymnasium API.

| Method | Purpose | Returns |
|--------|---------|---------|
| `gym.make()` | Create environment instance | `SumoEnvironment` |
| `env.reset()` | Initialize simulation | `(observation, info)` |
| `env.step(action)` | Execute action | `(obs, reward, terminated, truncated, info)` |
| `env.close()` | Clean up resources | `None` |

### Example Implementation
```python
import gymnasium as gym
import sumo_rl

env = gym.make('sumo-rl-v0',
               net_file='path_to_network.net.xml',
               route_file='path_to_routes.rou.xml',
               out_csv_name='output.csv',
               use_gui=False,
               num_seconds=3600)

obs, info = env.reset()
done = False
while not done:
    next_obs, reward, terminated, truncated, info = env.step(env.action_space.sample())
    done = terminated or truncated
```

Sources: [tests/gym_test.py:8-16](), [sumo_rl/environment/env.py:51-123]()

## Environment Lifecycle

The environment follows the standard Gymnasium lifecycle, managing the TraCI connection to the SUMO simulator internally.

```mermaid
graph TD
    subgraph "Natural Language Space"
        Start["Start Simulation"]
        Action["Apply Traffic Control"]
        Check["Check if Finished"]
    end

    subgraph "Code Entity Space"
        Start --> B["SumoEnvironment.reset()"]
        B --> C["traci.start()"]
        Action --> I["SumoEnvironment.step(action)"]
        I --> J["TrafficSignal.update()"]
        Check --> K["SumoEnvironment._compute_done()"]
        K --> L["env.close()"]
        L --> M["traci.close()"]
    end
```

**Gymnasium Environment Lifecycle and Code Mapping**

Sources: [sumo_rl/environment/env.py:51-123](), [tests/gym_test.py:15-17]()

## Configuration Parameters

The `SumoEnvironment` class accepts numerous parameters through `gym.make()` that control the simulation and RL dynamics.

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `net_file` | `str` | Path to the SUMO `.net.xml` file | Required |
| `route_file` | `str` | Path to the SUMO `.rou.xml` file | Required |
| `single_agent` | `bool` | If True, behaves like a regular `gym.Env` | `False` (but `True` in `sumo-rl-v0` registration) |
| `delta_time` | `int` | Simulation seconds between actions | `5` |
| `yellow_time` | `int` | Duration of the yellow phase | `2` |
| `min_green` | `int` | Minimum green time in a phase | `5` |
| `max_green` | `int` | Max green time in a phase | `50` |
| `reward_fn` | `str/Callable` | Name or function for reward calculation | `'diff-waiting-time'` |
| `observation_class`| `type` | Class for observation generation | `DefaultObservationFunction` |

Sources: [sumo_rl/environment/env.py:58-86](), [sumo_rl/environment/env.py:94-123]()

## API Compliance and Validation

To ensure the environment remains compatible with the evolving Gymnasium ecosystem, SUMO-RL includes automated API validation. The `check_env` utility from Gymnasium is used to verify that the observation spaces, action spaces, and return types strictly adhere to the specification.

```mermaid
graph LR
    subgraph "Validation Logic"
        V["gymnasium.utils.env_checker.check_env"]
    end

    subgraph "Target Code"
        E["SumoEnvironment"]
        O["ObservationFunction"]
        T["TrafficSignal"]
    end

    V -- "validates" --> E
    E -- "uses" --> O
    E -- "manages" --> T
```

**API Validation Structure**

The validation suite ensures that when `single_agent=True` is set, the environment correctly flattens the multi-agent nature of traffic intersections into a single-agent compatible format.

Sources: [tests/gym_test.py:2-16](), [sumo_rl/environment/env.py:51-56]()

## Single Agent Constraint

The `sumo-rl-v0` registration explicitly sets `single_agent: True` [sumo_rl/environment/__init__.py:9](). In this mode:
1. `observation_space` and `action_space` are standard `gym.spaces` objects (not dictionaries).
2. `step()` returns single values for `reward`, `terminated`, and `truncated`.
3. The environment typically controls a single intersection defined in the `net_file`. If multiple intersections exist, the environment logic handles them as a single collective agent or focuses on the primary signal.

For decentralized control of multiple signals, users should utilize the PettingZoo interface.

Sources: [sumo_rl/environment/__init__.py:6-10](), [sumo_rl/environment/env.py:111]()

---

# Page: PettingZoo Interface

# PettingZoo Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/documentation/pz_env.md](docs/documentation/pz_env.md)
- [docs/documentation/sumo_env.md](docs/documentation/sumo_env.md)
- [docs/documentation/traffic_signal.md](docs/documentation/traffic_signal.md)
- [docs/install/install.md](docs/install/install.md)
- [sumo_rl/environment/__init__.py](sumo_rl/environment/__init__.py)
- [sumo_rl/environment/env.py](sumo_rl/environment/env.py)
- [tests/gym_test.py](tests/gym_test.py)
- [tests/pz_test.py](tests/pz_test.py)

</details>



This page documents the PettingZoo interface implementation in SUMO-RL, which enables multi-agent reinforcement learning (MARL) for traffic signal control. In this interface, each traffic signal in the simulation is treated as a separate agent, allowing for decentralized or coordinated traffic management. For single-agent reinforcement learning where one agent controls all signals or a single intersection, see the [Gymnasium Interface](3.1).

## Architecture Overview

The PettingZoo interface is implemented through the `SumoEnvironmentPZ` class [sumo_rl/environment/env.py:503-511](). This class acts as a wrapper around the core `SumoEnvironment` [sumo_rl/environment/env.py:51-86](), adapting its multi-agent capabilities to the PettingZoo API.

### PettingZoo Integration Architecture

The diagram below shows how the PettingZoo wrappers bridge the core SUMO-RL environment to MARL client code.

**MARL Interface Data Flow**
```mermaid
graph TD
    subgraph "SUMO_Core [sumo_rl/environment/]"
        SumoEnv["SumoEnvironment"]
        TS["TrafficSignal"]
    end
    
    subgraph "PettingZoo_Wrapper [sumo_rl/environment/env.py]"
        SumoEnvPZ["SumoEnvironmentPZ (AECEnv)"]
        EnvFunc["env() factory"]
        ParEnvFunc["parallel_env() factory"]
    end
    
    subgraph "PZ_Utilities [pettingzoo.utils]"
        Wrappers["AssertOutOfBoundsWrapper
        OrderEnforcingWrapper"]
        ParWrapper["parallel_wrapper_fn"]
    end
    
    SumoEnv --- TS
    SumoEnv --> SumoEnvPZ
    SumoEnvPZ --> EnvFunc
    EnvFunc --> Wrappers
    Wrappers --> Client["MARL Agent (AEC)"]
    
    EnvFunc --> ParWrapper
    ParWrapper --> ParEnvFunc
    ParEnvFunc --> PClient["MARL Agent (Parallel)"]
```
Sources: [sumo_rl/environment/env.py:40-48](), [sumo_rl/environment/env.py:503-511]()

## Core Components

### SumoEnvironmentPZ Class
The `SumoEnvironmentPZ` class inherits from PettingZoo's `AECEnv` [sumo_rl/environment/env.py:503-503](). It manages the state for each agent (traffic signal) and handles the cycling of agents in the AEC (Agent-Environment-Cycle) model.

| Attribute/Method | Code Entity | Description |
|:---|:---|:---|
| **Agents List** | `self.agents` | List of traffic signal IDs (e.g., "J1", "J2") [sumo_rl/environment/env.py:521-521](). |
| **Agent Selection** | `self.agent_selection` | The ID of the agent whose turn it is to act [sumo_rl/environment/env.py:523-523](). |
| **Observation Space** | `self.observation_spaces` | Dictionary mapping each agent ID to its `gym.Space` [sumo_rl/environment/env.py:527-527](). |
| **Action Space** | `self.action_spaces` | Dictionary mapping each agent ID to its `gym.Space` [sumo_rl/environment/env.py:526-526](). |
| **Step Function** | `step(action)` | Applies action for current agent and advances the simulation if all agents have acted [sumo_rl/environment/env.py:585-617](). |

Sources: [sumo_rl/environment/env.py:503-534](), [sumo_rl/environment/env.py:585-617]()

### Factory Functions
The environment should be instantiated using the following factory functions rather than the class directly:

1.  **`env(**kwargs)`**: Returns an AEC environment wrapped with `OrderEnforcingWrapper` and `AssertOutOfBoundsWrapper` [sumo_rl/environment/env.py:40-45]().
2.  **`parallel_env(**kwargs)`**: Uses `parallel_wrapper_fn` to convert the AEC environment into a Parallel PettingZoo environment, where agents act simultaneously [sumo_rl/environment/env.py:48-48]().

## AEC vs Parallel Interface

SUMO-RL supports both interaction patterns defined by PettingZoo.

### Agent-Environment Interaction Patterns

**Interface Logic Flow**
```mermaid
sequenceDiagram
    participant C as MARL Client
    participant PZ as SumoEnvironmentPZ
    participant SE as SumoEnvironment
    
    Note over C, SE: AEC Interface (Sequential)
    C->>PZ: step(action_agent_1)
    PZ->>PZ: Update agent_selection to agent_2
    C->>PZ: step(action_agent_2)
    PZ->>SE: step() -- Last agent acted, advance SUMO
    SE-->>PZ: New states/rewards
    
    Note over C, SE: Parallel Interface (Simultaneous)
    C->>PZ: step({agent_1: act1, agent_2: act2})
    PZ->>SE: Apply all actions and advance SUMO
    SE-->>C: {agent_1: obs1, agent_2: obs2, ...}
```
Sources: [sumo_rl/environment/env.py:585-617](), [tests/pz_test.py:6-27]()

### AEC Interface Implementation
In the AEC model, the `step()` method checks if the agent is "dead" (terminated/truncated) using `_was_dead_step()` [sumo_rl/environment/env.py:587-589](). Actions are cached in the underlying `SumoEnvironment`. The simulation only advances when the last agent in the `agents` list has provided its action [sumo_rl/environment/env.py:598-601]().

### Parallel Interface Implementation
The parallel interface is a wrapper around the AEC interface [sumo_rl/environment/env.py:48-48](). It allows users to pass a dictionary of actions for all agents. This is typically preferred for synchronous RL algorithms like PPO or DQN with shared parameters.

## Implementation Details

### Environment Initialization
During `__init__`, `SumoEnvironmentPZ` instantiates the internal `SumoEnvironment` [sumo_rl/environment/env.py:518-518](). It populates agent lists and spaces based on the traffic signals found in the SUMO network file [sumo_rl/environment/env.py:520-527]().

```python
# From SumoEnvironmentPZ.__init__
self.agents = self.env.ts_ids
self.possible_agents = self.env.ts_ids
self._agent_selector = AgentSelector(self.agents)
self.agent_selection = self._agent_selector.reset()
```
Sources: [sumo_rl/environment/env.py:520-523]()

### Step and Observation
*   **`observe(agent)`**: Retrieves the current observation for a specific traffic signal from the core environment's observation cache [sumo_rl/environment/env.py:568-571]().
*   **`step(action)`**: 
    1. Sets the action for the current `agent_selection` in the underlying `SumoEnvironment` [sumo_rl/environment/env.py:591-596]().
    2. Checks if the current agent is the last one: `self._agent_selector.is_last()` [sumo_rl/environment/env.py:598-598]().
    3. If last, calls `self.env.step()` to advance the SUMO simulation by `delta_time` [sumo_rl/environment/env.py:599-599]().
    4. Updates rewards, terminations, and truncations for all agents [sumo_rl/environment/env.py:603-613]().

Sources: [sumo_rl/environment/env.py:568-571](), [sumo_rl/environment/env.py:585-617]()

## Usage Examples

### AEC Interface (Standard PettingZoo)
Used for turn-based interaction.

```python
import sumo_rl
env = sumo_rl.env(net_file='net.net.xml', route_file='route.rou.xml')
env.reset()
for agent in env.agent_iter():
    observation, reward, termination, truncation, info = env.last()
    action = policy(observation) if not (termination or truncation) else None
    env.step(action)
```
Sources: [tests/pz_test.py:6-15]()

### Parallel Interface
Used for simultaneous agent actions.

```python
import sumo_rl
env = sumo_rl.parallel_env(net_file='net.net.xml', route_file='route.rou.xml')
observations, infos = env.reset()
while env.agents:
    actions = {agent: policy(observations[agent]) for agent in env.agents}
    observations, rewards, terminations, truncations, infos = env.step(actions)
```
Sources: [tests/pz_test.py:18-27]()

## Testing and Validation

The PettingZoo interface is validated using the official PettingZoo API tests. These tests ensure compliance with agent ordering, space definitions, and state transition logic.

*   **AEC API Test**: Uses `pettingzoo.test.api_test` [tests/pz_test.py:14-14]().
*   **Parallel API Test**: Uses `pettingzoo.test.parallel_api_test` [tests/pz_test.py:26-26]().

Sources: [tests/pz_test.py:1-33]()

---

# Page: Reinforcement Learning Agents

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

# Page: Q-Learning Agent

# Q-Learning Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sumo_rl/agents/ql_agent.py](sumo_rl/agents/ql_agent.py)
- [sumo_rl/exploration/__init__.py](sumo_rl/exploration/__init__.py)
- [sumo_rl/exploration/epsilon_greedy.py](sumo_rl/exploration/epsilon_greedy.py)
- [sumo_rl/exploration/plot_epsilon.py](sumo_rl/exploration/plot_epsilon.py)

</details>



This document details the implementation and usage of Q-learning agents in SUMO-RL. Q-learning is a model-free reinforcement learning algorithm that learns a policy by directly interacting with the environment and updating action-value estimates. In SUMO-RL, Q-learning agents are used for traffic signal control in both single-intersection and multi-intersection scenarios.

## Q-Learning Theory and Implementation

Q-learning works by maintaining a table of state-action values (Q-values) and updating them based on the rewards received from the environment. The core update equation is:

Q(s, a) ← Q(s, a) + α[r + γ·max<sub>a'</sub>Q(s', a') - Q(s, a)]

Where:
- Q(s, a) is the value of taking action a in state s
- α is the learning rate
- r is the reward received
- γ is the discount factor for future rewards
- s' is the next state
- max<sub>a'</sub>Q(s', a') is the maximum Q-value in the next state

### QLAgent Class

The `QLAgent` class implements the Q-learning algorithm and is defined in `sumo_rl/agents/ql_agent.py`.

```mermaid
classDiagram
    class "QLAgent" {
        +state: Any
        +state_space: Space
        +action_space: Space
        +action: int
        +alpha: float
        +gamma: float
        +q_table: dict
        +exploration: EpsilonGreedy
        +acc_reward: float
        +__init__(starting_state, state_space, action_space, alpha, gamma, exploration_strategy)
        +act() int
        +learn(next_state, reward, done)
    }
    
    class "EpsilonGreedy" {
        +initial_epsilon: float
        +epsilon: float
        +min_epsilon: float
        +decay: float
        +__init__(initial_epsilon, min_epsilon, decay)
        +choose(q_table, state, action_space) int
        +reset()
    }
    
    "QLAgent" --> "EpsilonGreedy" : uses
```

The `QLAgent` implementation follows the standard Q-learning algorithm with the following features:

- It maintains a `q_table` as a dictionary mapping states to action values [sumo_rl/agents/ql_agent.py:17]().
- The learning rate (`alpha`) controls how quickly the agent adjusts to new information [sumo_rl/agents/ql_agent.py:15]().
- The discount factor (`gamma`) controls how much future rewards are valued [sumo_rl/agents/ql_agent.py:16]().
- It supports customizable exploration strategies via the `exploration` attribute [sumo_rl/agents/ql_agent.py:18]().

Sources: [sumo_rl/agents/ql_agent.py:6-39]()

### Exploration Strategy

The default exploration strategy used by the Q-learning agent is the epsilon-greedy strategy, implemented in the `EpsilonGreedy` class.

```mermaid
flowchart TD
    A["Agent in state s"] --> B{"np.random.rand() < self.epsilon?"}
    B -->|"Yes (Explore)"| C["action_space.sample()"]
    B -->|"No (Exploit)"| D["np.argmax(q_table[state])"]
    C --> E["Return action"]
    D --> E
    E --> F["Update epsilon: max(epsilon * decay, min_epsilon)"]
```

Key components of the `EpsilonGreedy` strategy:
- `initial_epsilon`: The starting value for exploration probability (default: 1.0) [sumo_rl/exploration/epsilon_greedy.py:11]().
- `min_epsilon`: The minimum value epsilon can decay to (default: 0.0) [sumo_rl/exploration/epsilon_greedy.py:13]().
- `decay`: Controls how quickly epsilon decreases over time (default: 0.99) [sumo_rl/exploration/epsilon_greedy.py:14]().

The epsilon value is updated every time `choose()` is called using the formula: `self.epsilon = max(self.epsilon * self.decay, self.min_epsilon)` [sumo_rl/exploration/epsilon_greedy.py:23]().

Sources: [sumo_rl/exploration/epsilon_greedy.py:6-30](), [sumo_rl/exploration/__init__.py:3]()

## Q-Learning Agent Architecture

The Q-learning agent operates within the SUMO-RL framework by bridging the simulator's observations to discrete actions via its internal table.

```mermaid
flowchart TD
    subgraph Environment ["Natural Language Space: SUMO Environment"]
        ENV["SumoEnvironment"]
        ENC["env.encode()"]
    end

    subgraph Agent ["Code Entity Space: QLAgent"]
        QLA["QLAgent class"]
        ACT["QLAgent.act()"]
        LRN["QLAgent.learn()"]
        TAB["QLAgent.q_table"]
    end

    ENV -- "raw_observation" --> ENC
    ENC -- "encoded_state" --> QLA
    QLA -- "state" --> ACT
    ACT -- "action" --> ENV
    ENV -- "reward, next_observation" --> LRN
    LRN -- "update" --> TAB
```

The agent interacts with the environment in a loop:
1. **State Encoding**: Raw observations from `SumoEnvironment` are typically encoded into a discrete format (e.g., string or tuple) using `env.encode()` before being passed to the agent.
2. **Action Selection**: The `act()` method calls `exploration.choose()`, which looks up the current `state` in the `q_table` or explores randomly [sumo_rl/agents/ql_agent.py:21-24]().
3. **Learning**: The `learn()` method performs the Bellman update on the `q_table` entry for the previous state-action pair [sumo_rl/agents/ql_agent.py:34-36]().

Sources: [sumo_rl/agents/ql_agent.py:6-39](), [sumo_rl/exploration/epsilon_greedy.py:16-25]()

## Implementation Details

### Q-Table Structure

The `q_table` is a dictionary where:
- **Keys**: State representations (provided to the agent).
- **Values**: A list of floats representing the expected utility of each action in that state.

When a new state is encountered in `learn()`, the agent initializes its Q-values to zero for all possible actions:
```python
if next_state not in self.q_table:
    self.q_table[next_state] = [0 for _ in range(self.action_space.n)]
```
Sources: [sumo_rl/agents/ql_agent.py:28-29]()

### The learn() Method

The `learn` method updates the action-value estimates based on the transition tuple $(s, a, r, s')$.

```python
def learn(self, next_state, reward, done=False):
    if next_state not in self.q_table:
        self.q_table[next_state] = [0 for _ in range(self.action_space.n)]

    s = self.state
    s1 = next_state
    a = self.action
    # Q-learning update formula
    self.q_table[s][a] = self.q_table[s][a] + self.alpha * (
        reward + self.gamma * max(self.q_table[s1]) - self.q_table[s][a]
    )
    self.state = s1
    self.acc_reward += reward
```

This method handles the transition by:
1. Ensuring the `next_state` exists in the table [sumo_rl/agents/ql_agent.py:28-29]().
2. Calculating the temporal difference error and updating the `q_table` [sumo_rl/agents/ql_agent.py:34-36]().
3. Transitioning the internal `self.state` to `next_state` for the next `act()` call [sumo_rl/agents/ql_agent.py:37]().
4. Accumulating the reward for monitoring purposes [sumo_rl/agents/ql_agent.py:38]().

Sources: [sumo_rl/agents/ql_agent.py:26-39]()

## Configuration and Utilities

### Epsilon Decay Visualization

SUMO-RL provides a utility script `sumo_rl/exploration/plot_epsilon.py` to visualize how the exploration rate decays over time given specific parameters.

```bash
# Example: Visualize epsilon starting at 1.0 with 0.995 decay
python sumo_rl/exploration/plot_epsilon.py -e 1.0 -d 0.995
```

The script calculates the decay over 20,000 steps: `[args.epsilon * args.decay**i for i in range(0, 4000)]` (where each index represents a step interval) [sumo_rl/exploration/plot_epsilon.py:14]().

Sources: [sumo_rl/exploration/plot_epsilon.py:8-17]()

### Summary of Parameters

| Parameter | Class | Description |
|-----------|-------|-------------|
| `alpha` | `QLAgent` | Learning rate ($\alpha$) [sumo_rl/agents/ql_agent.py:15]() |
| `gamma` | `QLAgent` | Discount factor ($\gamma$) [sumo_rl/agents/ql_agent.py:16]() |
| `initial_epsilon` | `EpsilonGreedy` | Probability of choosing a random action at start [sumo_rl/exploration/epsilon_greedy.py:11]() |
| `decay` | `EpsilonGreedy` | Multiplicative factor applied to epsilon each step [sumo_rl/exploration/epsilon_greedy.py:14]() |
| `min_epsilon` | `EpsilonGreedy` | Floor for epsilon value [sumo_rl/exploration/epsilon_greedy.py:13]() |

Sources: [sumo_rl/agents/ql_agent.py:9-19](), [sumo_rl/exploration/epsilon_greedy.py:9-14]()

---

# Page: SARSA Agent

# SARSA Agent

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/sarsa_2way-single-intersection.py](experiments/sarsa_2way-single-intersection.py)
- [experiments/sarsa_double.py](experiments/sarsa_double.py)
- [experiments/sarsa_resco.py](experiments/sarsa_resco.py)
- [sumo_rl/__init__.py](sumo_rl/__init__.py)
- [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py](sumo_rl/nets/4x4-Lucas/metrics/result_plot.py)

</details>



This document covers the SARSA (State-Action-Reward-State-Action) agent implementation in SUMO-RL, including its configuration, usage patterns, and integration with traffic signal control environments. The SARSA agent provides an on-policy temporal difference learning algorithm for traffic signal optimization.

For information about other reinforcement learning agents available in SUMO-RL, see [Q-Learning Agent](#4.1) and [Deep Learning Agents](#4.3). For details about the core environment that SARSA agents interact with, see [Core Environment](#2).

## Algorithm Overview

SARSA is an on-policy temporal difference learning algorithm that learns the action-value function $Q(s,a)$ by updating based on the current policy's action selection. The SUMO-RL implementation uses `TrueOnlineSarsaLambda` from the `linear_rl` package, which incorporates eligibility traces for more efficient learning across longer action sequences.

### SARSA Agent Architecture

```mermaid
graph TD
    subgraph "SARSA Agent Components"
        A["TrueOnlineSarsaLambda"]
        B["observation_space"]
        C["action_space"] 
        D["alpha (learning_rate)"]
        E["gamma (discount)"]
        F["epsilon (exploration)"]
        G["lamb (eligibility_trace)"]
        H["fourier_order"]
    end
    
    subgraph "Agent Methods"
        I["act(obs)"]
        J["learn(state, action, reward, next_state, done)"]
    end
    
    subgraph "Environment Integration"
        K["SumoEnvironment"]
        L["TrafficSignal"]
        M["Observation Functions"]
        N["Reward Functions"]
    end
    
    A --> B
    A --> C
    A --> D
    A --> E
    A --> F
    A --> G
    A --> H
    
    A --> I
    A --> J
    
    I --> K
    J --> K
    K --> L
    L --> M
    L --> N
    
    M --> I
    N --> J
```

Sources: [experiments/sarsa_2way-single-intersection.py:58-66](), [experiments/sarsa_resco.py:24-35]()

## Implementation Details

The SARSA agent is implemented through the `TrueOnlineSarsaLambda` class. This implementation provides several key features for traffic signal control:

| Parameter | Purpose | Typical Range |
|-----------|---------|---------------|
| `alpha` | Learning rate | 0.0001 - 0.1 |
| `gamma` | Discount factor | 0.9 - 0.99 |
| `epsilon` | Exploration rate | 0.01 - 0.1 |
| `lamb` | Eligibility trace decay | 0.1 - 0.95 |
| `fourier_order` | Function approximation order | 5 - 10 |

### Agent Initialization Pattern

```mermaid
graph LR
    subgraph "Agent Creation Process"
        A["env.observation_space"] --> D["TrueOnlineSarsaLambda()"]
        B["env.action_space"] --> D
        C["hyperparameters"] --> D
    end
    
    subgraph "Hyperparameters"
        E["alpha=0.0001"]
        F["gamma=0.95"] 
        G["epsilon=0.01"]
        H["lamb=0.95"]
        I["fourier_order=7"]
    end
    
    E --> C
    F --> C
    G --> C
    H --> C
    I --> C
```

Sources: [experiments/sarsa_2way-single-intersection.py:58-66](), [experiments/sarsa_resco.py:25-33]()

## Single-Agent Usage

For single-agent traffic signal control, the SARSA agent operates on a single intersection with centralized decision making. This is commonly used in the `2way-single-intersection` scenario.

### Single-Agent Training Loop

```mermaid
sequenceDiagram
    participant E as "SumoEnvironment"
    participant A as "TrueOnlineSarsaLambda"
    participant S as "SUMO Simulator"
    
    E->>E: "reset()"
    E->>A: "obs, info"
    
    loop Training Episodes
        A->>A: "act(obs)"
        A->>E: "action"
        E->>S: "step(action)"
        S->>E: "next_obs, reward, terminated, info"
        E->>A: "next_obs, reward, terminated, info"
        A->>A: "learn(state, action, reward, next_state, done)"
        Note over A: Update Q-values and eligibility traces
    end
```

The single-agent implementation follows this pattern:

1. Environment reset provides initial observation [experiments/sarsa_2way-single-intersection.py:57]().
2. Agent selects action using `act(obs)` [experiments/sarsa_2way-single-intersection.py:74]().
3. Environment executes action in SUMO simulator via `env.step()` [experiments/sarsa_2way-single-intersection.py:76]().
4. Agent learns from transition using `learn()` [experiments/sarsa_2way-single-intersection.py:78]().
5. Process repeats until `terminated` or `truncated` is True [experiments/sarsa_2way-single-intersection.py:73]().

Sources: [experiments/sarsa_2way-single-intersection.py:57-80]()

## Multi-Agent Usage

For multi-agent scenarios, each traffic signal intersection has its own SARSA agent that learns independently while sharing the same environment. This is utilized in the `sarsa_double.py` and `sarsa_resco.py` experiments.

### Multi-Agent Architecture

```mermaid
graph TD
    subgraph "Multi-Agent SARSA System"
        A["SumoEnvironment (e.g. cologne8)"]
        B["agents dictionary"]
        C["TrueOnlineSarsaLambda (TS_1)"]
        D["TrueOnlineSarsaLambda (TS_2)"] 
        E["TrueOnlineSarsaLambda (TS_n)"]
    end
    
    subgraph "Environment Spaces"
        F["observation_spaces[ts_id]"]
        G["action_spaces[ts_id]"]
    end
    
    subgraph "Learning Process"
        H["actions = {ts_id: agent.act(obs)}"]
        I["env.step(actions)"]
        J["agent.learn() for each ts_id"]
    end
    
    A --> B
    B --> C
    B --> D
    B --> E
    
    F --> C
    F --> D
    F --> E
    
    G --> C
    G --> D
    G --> E
    
    C --> H
    D --> H
    E --> H
    
    H --> I
    I --> J
```

In multi-agent setups, agents are typically initialized in a dictionary comprehension mapping `ts_id` to an agent instance:

```python
agents = {
    ts_id: TrueOnlineSarsaLambda(
        env.observation_spaces[ts_id],
        env.action_spaces[ts_id],
        alpha=0.0001,
        gamma=0.95,
        epsilon=0.05,
        lamb=0.1,
        fourier_order=7,
    )
    for ts_id in env.agents
}
```

Sources: [experiments/sarsa_resco.py:24-35](), [experiments/sarsa_double.py:36-47]()

## Configuration Parameters

### Learning Parameters

The SARSA agent accepts several hyperparameters that control learning behavior:

- **`alpha`**: Learning rate. In `sarsa_double.py`, a very low value (1e-9) is used [experiments/sarsa_double.py:40](), while `sarsa_resco.py` uses 0.0001 [experiments/sarsa_resco.py:28]().
- **`gamma`**: Discount factor (typically 0.95) [experiments/sarsa_2way-single-intersection.py:62]().
- **`epsilon`**: Exploration rate for epsilon-greedy action selection [experiments/sarsa_2way-single-intersection.py:63]().
- **`lamb`**: Eligibility trace decay ($\lambda$). `sarsa_resco.py` uses 0.1 [experiments/sarsa_resco.py:31](), whereas `sarsa_2way-single-intersection.py` uses 0.95 [experiments/sarsa_2way-single-intersection.py:65]().
- **`fourier_order`**: Order of Fourier basis functions for linear function approximation, set to 7 in all provided examples [experiments/sarsa_2way-single-intersection.py:64]().

### Environment Integration

The SARSA agent integrates with SUMO-RL environments through standard interfaces:

```mermaid
graph LR
    subgraph "Environment Configuration"
        A["net_file"]
        B["route_file"] 
        C["min_green"]
        D["max_green"]
        E["num_seconds"]
    end
    
    subgraph "Agent Configuration"  
        F["observation_space"]
        G["action_space"]
        H["hyperparameters"]
    end
    
    subgraph "Training Output"
        I["out_csv_name"]
        J["performance metrics"]
        K["learned policy"]
    end
    
    A --> F
    B --> F
    C --> G
    D --> G
    E --> J
    
    F --> H
    G --> H
    
    H --> K
    J --> I
```

Sources: [experiments/sarsa_2way-single-intersection.py:45-54](), [experiments/sarsa_double.py:23-33]()

## Experimental Usage

SARSA agents are used in three main experimental scripts:

### Single Intersection Experiments
The `sarsa_2way-single-intersection.py` script demonstrates SARSA on a single intersection. It uses `write_route_file` to generate traffic flows [experiments/sarsa_2way-single-intersection.py:44]() and saves results to CSV [experiments/sarsa_2way-single-intersection.py:82]().

### Double Intersection Experiments
The `sarsa_double.py` script applies SARSA to a two-intersection network (`nets/double/network.net.xml`) [experiments/sarsa_double.py:24](). It runs for 86,400 simulation seconds (one full day) [experiments/sarsa_double.py:29]().

### RESCO Benchmark Experiments  
The `sarsa_resco.py` script utilizes the RESCO benchmark wrappers, specifically the `cologne8` scenario [experiments/sarsa_resco.py:21](). This environment includes 8 traffic signals, requiring a multi-agent SARSA approach where each agent updates its own trace and weights [experiments/sarsa_resco.py:51-58]().

Sources: [experiments/sarsa_2way-single-intersection.py:1-83](), [experiments/sarsa_double.py:1-73](), [experiments/sarsa_resco.py:1-65]()

---

# Page: Deep Learning Agents

# Deep Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/dqn_2way-single-intersection.py](experiments/dqn_2way-single-intersection.py)
- [experiments/dqn_big-intersection.py](experiments/dqn_big-intersection.py)
- [experiments/ppo_4x4grid.py](experiments/ppo_4x4grid.py)
- [experiments/ql_4x4grid_pz.py](experiments/ql_4x4grid_pz.py)
- [experiments/sb3_grid4x4.py](experiments/sb3_grid4x4.py)
- [pyproject.toml](pyproject.toml)

</details>



This document provides a technical overview of the deep learning agent implementations available in the SUMO-RL framework. Unlike tabular methods like Q-learning and SARSA (covered in sections [Q-Learning Agent](4.1) and [SARSA Agent](4.2)), these agents leverage neural networks to approximate value functions or policies, allowing them to handle high-dimensional state spaces and complex traffic scenarios more effectively.

## Supported Deep Learning Algorithms

SUMO-RL supports several deep learning reinforcement learning algorithms through integration with external libraries:

### DQN (Deep Q-Network)
DQN extends Q-learning by using neural networks to approximate the Q-function. It uses experience replay and fixed Q-targets to stabilize learning. In SUMO-RL, this is typically implemented using the Stable Baselines3 (SB3) library [experiments/dqn_2way-single-intersection.py:5-5]().

### PPO (Proximal Policy Optimization)
PPO is a policy gradient method that directly optimizes the policy using a clipped surrogate objective. It is the preferred choice for multi-agent scenarios in SUMO-RL, supported via both Ray RLlib [experiments/ppo_4x4grid.py:15-15]() and Stable Baselines3 with SuperSuit wrappers [experiments/sb3_grid4x4.py:6-9]().

## Integration with RL Libraries

SUMO-RL interfaces with popular deep learning frameworks through standardized interfaces.

### Architecture

The following diagram illustrates the data flow from the core SUMO-RL environment through various interface layers to the deep learning libraries.

**Diagram: SUMO-RL Integration Flow**
```mermaid
graph TD
    subgraph "sumo_rl_core" [SUMO-RL Core]
        SumoEnv["SumoEnvironment"]
        TS["TrafficSignal"]
        ObsFunc["ObservationFunction"]
    end

    subgraph "interface_wrappers" [Interface Wrappers]
        GymAPI["gymnasium.Env"]
        PZAPI["pettingzoo.ParallelEnv"]
        SS["SuperSuit Wrappers"]
    end

    subgraph "rl_frameworks" [RL Frameworks]
        SB3["Stable-Baselines3"]
        RLlib["Ray RLlib"]
    end

    subgraph "dl_algorithms" [Deep Learning Algorithms]
        DQN_ALG["DQN"]
        PPO_ALG["PPO"]
    end
    
    SumoEnv --> TS
    SumoEnv --> ObsFunc
    
    SumoEnv -- "single_agent=True" --> GymAPI
    SumoEnv -- "parallel_env()" --> PZAPI
    
    GymAPI --> SB3
    PZAPI --> SS
    SS --> SB3
    PZAPI --> RLlib
    
    SB3 --> DQN_ALG
    SB3 --> PPO_ALG
    RLlib --> PPO_ALG
```
Sources: [experiments/dqn_2way-single-intersection.py:15-26](), [experiments/ppo_4x4grid.py:35-46](), [experiments/sb3_grid4x4.py:28-30]()

### Stable-Baselines3 for Single-Agent Scenarios

For single-agent scenarios, SUMO-RL provides a Gymnasium-compatible interface. The `SumoEnvironment` class is instantiated with `single_agent=True` [experiments/dqn_2way-single-intersection.py:23-23]().

**Diagram: SB3 Single-Agent Interaction**
```mermaid
graph LR
    subgraph "Environment"
        SE["SumoEnvironment"]
    end

    subgraph "Stable_Baselines3"
        DQN["DQN"]
        Mlp["MlpPolicy"]
    end

    SE -- "Observation" --> DQN
    DQN -- "Action" --> SE
    SE -- "Reward" --> DQN
    DQN -- "Optimize" --> Mlp
```
Sources: [experiments/dqn_2way-single-intersection.py:28-38](), [experiments/dqn_big-intersection.py:31-42]()

### Ray RLlib for Multi-Agent Scenarios

For multi-agent PPO, SUMO-RL uses the PettingZoo `parallel_env` interface wrapped by RLlib's `ParallelPettingZooEnv` [experiments/ppo_4x4grid.py:37-38]().

**Diagram: RLlib Multi-Agent Training**
```mermaid
graph TD
    PZ["sumo_rl.parallel_env"] --> PPZ["ParallelPettingZooEnv"]
    PPZ --> Reg["register_env"]
    Reg --> PPOConfig["ray.rllib.algorithms.ppo.PPOConfig"]
    PPOConfig --> Tune["ray.tune.run"]
```
Sources: [experiments/ppo_4x4grid.py:35-77]()

## Deep Learning Agent Implementation

### Deep Q-Network (DQN)

DQN is implemented using Stable-Baselines3. It requires a `SumoEnvironment` and a policy specification (usually "MlpPolicy").

Example configuration from [experiments/dqn_2way-single-intersection.py:28-38]():
```python
model = DQN(
    env=env,
    policy="MlpPolicy",
    learning_rate=0.001,
    learning_starts=0,
    train_freq=1,
    target_update_interval=500,
    exploration_initial_eps=0.05,
    exploration_final_eps=0.01,
    verbose=1,
)
```

### Proximal Policy Optimization (PPO)

#### PPO with Ray RLlib
RLlib allows for distributed training of multi-agent traffic signals. The configuration uses `PPOConfig` to define hyperparameters and resource allocation [experiments/ppo_4x4grid.py:48-68]().

Key configuration components:
- **Rollouts**: `num_rollout_workers` defines parallel simulation instances [experiments/ppo_4x4grid.py:51-51]().
- **Framework**: Explicitly set to "torch" or "tf" [experiments/ppo_4x4grid.py:66-66]().
- **Training**: Batch sizes and learning rates are tuned for traffic dynamics [experiments/ppo_4x4grid.py:53-64]().

#### PPO with Stable-Baselines3 and SuperSuit
To use SB3 for multi-agent environments, the PettingZoo environment must be converted to a vectorized environment using `supersuit` [experiments/sb3_grid4x4.py:28-29]().

```python
env = sumo_rl.grid4x4(use_gui=True)
env = ss.pettingzoo_env_to_vec_env_v1(env)
env = ss.concat_vec_envs_v1(env, 2, num_cpus=1, base_class="stable_baselines3")
model = PPO("MlpPolicy", env, verbose=3)
```
Sources: [experiments/sb3_grid4x4.py:21-35]()

## Training and Evaluation Workflow

The workflow involves environment instantiation, optional wrapping, model training, and finally evaluation/rendering.

| Step | Function/Class | Source |
| :--- | :--- | :--- |
| **Initialize** | `SumoEnvironment` or `parallel_env` | [experiments/dqn_2way-single-intersection.py:19-26]() |
| **Wrap** | `ParallelPettingZooEnv` or `ss.pettingzoo_env_to_vec_env_v1` | [experiments/sb3_grid4x4.py:28-28]() |
| **Train** | `model.learn()` or `tune.run()` | [experiments/dqn_big-intersection.py:43-43]() |
| **Evaluate** | `evaluate_policy()` | [experiments/sb3_grid4x4.py:53-53]() |
| **Render** | `env.render()` and `ffmpeg` | [experiments/sb3_grid4x4.py:71-78]() |

## Customization Options

1.  **Neural Network Architecture**: While "MlpPolicy" is standard, custom policies can be passed to SB3 or RLlib.
2.  **Observation Space**: Deep learning agents benefit from the `DefaultObservationFunction` which provides normalized density and queue states.
3.  **Action Space**: Agents interact with discrete action spaces where each integer maps to a predefined green phase [experiments/dqn_big-intersection.py:26-29]().

## Performance Visualization

SUMO-RL provides tools for visualizing agent performance:

1.  **CSV Logging**: The environment logs metrics like `step`, `reward`, and `total_stopped` if `out_csv_name` is provided [experiments/dqn_2way-single-intersection.py:22-22]().
2.  **Video Generation**: By enabling `virtual_display` and calling `env.render()`, users can capture simulation frames and compile them into MP4 files using `ffmpeg` [experiments/sb3_grid4x4.py:21-78]().

Sources: [experiments/dqn_2way-single-intersection.py:1-40](), [experiments/ppo_4x4grid.py:1-77](), [experiments/sb3_grid4x4.py:1-83](), [pyproject.toml:13-21]()

---

# Page: Traffic Scenarios

# Traffic Scenarios

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [sumo_rl/environment/resco_envs.py](sumo_rl/environment/resco_envs.py)

</details>



This page provides an overview of the traffic scenarios available in SUMO-RL. These scenarios range from simple single-intersection setups to complex real-world city networks, serving as the benchmark environments for reinforcement learning agents.

For details on the core environment architecture that executes these scenarios, see [Core Environment](#2). For information about how agents interact with these scenarios, see [Reinforcement Learning Agents](#4).

## Overview

A traffic scenario in SUMO-RL is defined by its network topology, traffic demand, and simulation timing. These are typically represented by:
- **Network files** (`.net.xml`): Define the road geometry, lanes, and traffic signal locations [sumo_rl/environment/env.py:1-20]().
- **Route files** (`.rou.xml`): Define the vehicle flows and their paths through the network [sumo_rl/environment/env.py:1-20]().

The repository provides several built-in scenarios to facilitate benchmarking and experimentation across different scales of complexity.

## Scenario Categories

### Single Intersection Experiments
These are the simplest scenarios, ideal for debugging and basic RL algorithm testing. They typically involve a single traffic signal controller managing a 4-way or 2-way intersection.
- **Key Networks**: `single-intersection`, `2way-single-intersection`.
- **Focus**: Q-Learning, DQN, and fixed-timing baseline comparisons.

For details, see [Single Intersection Experiments](#5.1).

### Grid Networks
Grid networks represent more complex multi-agent environments where traffic signals must be coordinated to optimize flow across a regular topology.
- **Key Networks**: `2x2grid`, `3x3grid`, and the `4x4-Lucas` grid [experiments/ppo_4x4grid.py:39-40]().
- **Focus**: Multi-agent RL (MARL), PettingZoo integration, and multi-objective rewards.

For details, see [Grid Networks](#5.2).

### RESCO Benchmark Environments
SUMO-RL includes standardized environments from the RESCO (Reinforcement Learning Benchmarks for Traffic Signal Control) paper. These include both synthetic grids and real-world city topologies from Cologne and Ingolstadt [sumo_rl/environment/resco_envs.py:1-171]().

For details, see [RESCO Environments](#5.3).

## Scenario Architecture and Code Mapping

The following diagrams illustrate how scenario files and parameters are mapped to the internal `SumoEnvironment` and `TrafficSignal` classes.

### Component Association
This diagram bridges the physical simulation files to the Python entities that manage them.

```mermaid
graph TD
    subgraph "Filesystem (XML Space)"
        NET[".net.xml file"]
        ROU[".rou.xml file"]
    end

    subgraph "Code Entity Space (sumo_rl/environment/)"
        ENV["SumoEnvironment class"]
        TS["TrafficSignal class"]
        RESCO["resco_envs.py factory"]
    end

    NET -->|"passed as net_file"| ENV
    ROU -->|"passed as route_file"| ENV
    RESCO -->|"instantiates"| ENV
    ENV -->|"manages N"| TS
    
    style ENV stroke-width:2px
    style TS stroke-width:2px
```
**Sources:** [sumo_rl/environment/env.py:22-24](), [sumo_rl/environment/traffic_signal.py:15-20](), [sumo_rl/environment/resco_envs.py:12-30]()

### Scenario Configuration Flow
This diagram shows how parameters from different scenario types are passed into the simulation engine.

```mermaid
graph LR
    subgraph "Scenario Definitions"
        direction TB
        S1["Single Intersection<br/>(nets/single-intersection/)"]
        S2["Grid<br/>(nets/4x4-Lucas/)"]
        S3["RESCO<br/>(resco_envs.py)"]
    end

    subgraph "Environment Initialization"
        direction TB
        P1["net_file"]
        P2["route_file"]
        P3["num_seconds"]
        P4["begin_time"]
    end

    S1 --> P1 & P2
    S2 --> P1 & P2
    S3 -->|"kwargs.update()"| P1 & P2 & P3 & P4
    
    P1 & P2 & P3 & P4 -->|"__init__"| ENV_OBJ["SumoEnvironment Instance"]
```
**Sources:** [sumo_rl/environment/resco_envs.py:19-25](), [experiments/ppo_4x4grid.py:38-44](), [README.md:140-145]()

## Scenario Summary Table

| Category | Typical Agent Count | Network Source | Example Network File |
| :--- | :--- | :--- | :--- |
| **Single** | 1 | Synthetic | `nets/single-intersection/network.net.xml` |
| **Grid** | 4 - 16 | Synthetic | `nets/4x4-Lucas/4x4.net.xml` |
| **RESCO** | 1 - 21 | Real-world/Bench | `nets/RESCO/cologne8/cologne8.net.xml` |

**Sources:** [sumo_rl/environment/resco_envs.py:12-171](), [experiments/ppo_4x4grid.py:39-40]()

## Using Scenarios in Code

Scenarios are loaded by passing file paths to the `SumoEnvironment` constructor or using the RESCO factory functions:

```python
# Custom Scenario
from sumo_rl import SumoEnvironment
env = SumoEnvironment(
    net_file='nets/4x4-Lucas/4x4.net.xml',
    route_file='nets/4x4-Lucas/4x4c1c2c1c2.rou.xml',
    num_seconds=3600
)

# RESCO Scenario
import sumo_rl
env = sumo_rl.grid4x4(parallel=True)
```

**Sources:** [sumo_rl/environment/env.py:22-30](), [sumo_rl/environment/resco_envs.py:12-30](), [README.md:162-166]()

---

# Page: Single Intersection Experiments

# Single Intersection Experiments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/dqn_2way-single-intersection.py](experiments/dqn_2way-single-intersection.py)
- [experiments/dqn_big-intersection.py](experiments/dqn_big-intersection.py)
- [experiments/ql_2way-single-intersection.py](experiments/ql_2way-single-intersection.py)
- [experiments/ql_single-intersection.py](experiments/ql_single-intersection.py)

</details>



## Purpose and Scope

This document details the single intersection experiments available in SUMO-RL. These experiments focus on training reinforcement learning agents to control traffic signals at isolated intersections. Unlike more complex scenarios with multiple coordinated intersections (see [Grid Networks](#5.2)), single intersection experiments allow researchers to study fundamental RL control strategies in a simplified environment.

## Available Single Intersection Scenarios

SUMO-RL provides three primary single intersection configurations:

1.  **Single Intersection**: A standard 4-way intersection used for basic Q-Learning and fixed-timing comparisons [experiments/ql_single-intersection.py:48-56]().
2.  **2-way Single Intersection**: A configuration often used for comparing Q-Learning and DQN agents [experiments/ql_2way-single-intersection.py:52-61]().
3.  **Big Intersection**: A larger intersection with multiple approaching lanes, typically used with Deep Q-Networks [experiments/dqn_big-intersection.py:19-29]().

### Scenario Components and Files

The following diagram maps the logical scenarios to their corresponding network and route files in the codebase.

**Scenario to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Scenario Definitions"
        SI["Single Intersection"] --> |"Net"| NET1["sumo_rl/nets/single-intersection/single-intersection.net.xml"]
        SI --> |"Route"| R1["sumo_rl/nets/single-intersection/single-intersection.rou.xml"]
        
        TW["2-way Single Intersection"] --> |"Net"| NET2["sumo_rl/nets/2way-single-intersection/single-intersection.net.xml"]
        TW --> |"Route"| R2["sumo_rl/nets/2way-single-intersection/single-intersection-vhvh.rou.xml"]
        
        BI["Big Intersection"] --> |"Net"| NET3["sumo_rl/nets/big-intersection/big-intersection.net.xml"]
        BI --> |"Route"| R3["sumo_rl/nets/big-intersection/routes.rou.xml"]
    end
```
Sources: [experiments/ql_single-intersection.py:27-49](), [experiments/ql_2way-single-intersection.py:26-53](), [experiments/dqn_big-intersection.py:20-22]()

## Experiment Setup

### Environment Initialization
All experiments initialize the `SumoEnvironment` [sumo_rl/environment/env.py](). Key parameters defined at the script level include `min_green`, `max_green`, and `num_seconds`.

- **Fixed Timing Baseline**: The Q-Learning scripts include a `-fixed` flag [experiments/ql_single-intersection.py:38](). When active, the environment's `step()` function is called with an empty action dictionary `{}`, allowing the default SUMO fixed-time program to run [experiments/ql_single-intersection.py:77-78]().
- **GUI Mode**: Visualization can be toggled using the `-gui` flag, which sets `use_gui=True` in the environment [experiments/ql_single-intersection.py:52]().

### Agent Orchestration
The following diagram illustrates the data flow between the `SumoEnvironment` and the agents during a single intersection run.

**Data Flow: Environment to Agent**
```mermaid
sequenceDiagram
    participant Script as "Experiment Script"
    participant Env as "SumoEnvironment"
    participant Agent as "QLAgent / DQN"
    
    Script->>Env: reset()
    Env-->>Script: initial_states
    loop Simulation Seconds
        Script->>Agent: act()
        Agent-->>Script: action
        Script->>Env: step(action)
        Env-->>Script: next_state, reward, done, info
        Script->>Env: encode(next_state)
        Script->>Agent: learn(encoded_state, reward)
    end
    Script->>Env: save_csv()
```
Sources: [experiments/ql_single-intersection.py:59-87](), [experiments/ql_2way-single-intersection.py:64-92](), [experiments/dqn_2way-single-intersection.py:19-39]()

## Q-Learning Experiments

The Q-Learning implementation uses the `QLAgent` class and an `EpsilonGreedy` exploration strategy.

### Hyperparameters
The experiments allow command-line configuration of the following:
- `alpha`: Learning rate [experiments/ql_single-intersection.py:30]().
- `gamma`: Discount factor [experiments/ql_single-intersection.py:31]().
- `epsilon`: Exploration probability [experiments/ql_single-intersection.py:32]().
- `decay`: Rate at which epsilon reduces over time [experiments/ql_single-intersection.py:34]().

### State Encoding
Before passing observations to the `QLAgent`, the script calls `env.encode(state, ts_id)` [experiments/ql_single-intersection.py:86](). This converts the continuous observation vector into a discrete state representation suitable for the Q-table.

Sources: [experiments/ql_single-intersection.py:15-16](), [experiments/ql_2way-single-intersection.py:14-15]()

## Deep Q-Network (DQN) Experiments

DQN experiments leverage the `stable-baselines3` library. Unlike the tabular Q-Learning scripts, these set `single_agent=True` [experiments/dqn_2way-single-intersection.py:23]() to use the standard Gymnasium interface.

### Configuration
- **Policy**: `MlpPolicy` (Multi-layer Perceptron) [experiments/dqn_2way-single-intersection.py:30]().
- **Learning Starts**: Set to 0 to begin updates immediately [experiments/dqn_2way-single-intersection.py:32]().
- **Target Update**: The target network is updated every 500 steps [experiments/dqn_2way-single-intersection.py:34]().

### Big Intersection Specifics
The `dqn_big-intersection.py` script configures a `yellow_time` of 4 seconds and a `buffer_size` of 50,000 for the replay memory [experiments/dqn_big-intersection.py:26-36]().

Sources: [experiments/dqn_2way-single-intersection.py:5-39](), [experiments/dqn_big-intersection.py:14-43]()

## Summary of Experiment Files

| Script | Intersection Type | Agent Type | Key Features |
| :--- | :--- | :--- | :--- |
| `ql_single-intersection.py` | standard | Q-Learning | Fixed-timing baseline support |
| `ql_2way-single-intersection.py` | 2-way | Q-Learning | Reward function selection (`-r`) |
| `dqn_2way-single-intersection.py` | 2-way | DQN (SB3) | MLP Policy, Single-agent wrapper |
| `dqn_big-intersection.py` | big | DQN (SB3) | Extended yellow time, large replay buffer |

Sources: [experiments/ql_single-intersection.py:1-44](), [experiments/ql_2way-single-intersection.py:1-48](), [experiments/dqn_2way-single-intersection.py:1-26](), [experiments/dqn_big-intersection.py:1-29]()

---

# Page: Grid Networks

# Grid Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/ppo_4x4grid.py](experiments/ppo_4x4grid.py)
- [experiments/ql_4x4grid-mo.py](experiments/ql_4x4grid-mo.py)
- [experiments/ql_4x4grid.py](experiments/ql_4x4grid.py)
- [experiments/ql_4x4grid_pz.py](experiments/ql_4x4grid_pz.py)
- [experiments/sb3_grid4x4.py](experiments/sb3_grid4x4.py)
- [pyproject.toml](pyproject.toml)

</details>



Grid networks in SUMO-RL represent multi-intersection traffic scenarios where traffic signals are arranged in a grid topology, requiring coordinated control across multiple intersections. This page covers the implementation, configuration, and training approaches for grid-based traffic signal control scenarios, including multi-objective RL and modern multi-agent frameworks.

For single intersection scenarios, see [5.1 Single Intersection Experiments](). For standardized benchmark environments, see [5.3 RESCO Environments]().

## Overview

Grid networks extend single intersection control to coordinated multi-agent scenarios where multiple traffic signals must work together to optimize traffic flow across an entire network. The primary implementation focuses on 4x4 grid topologies containing 16 intersections, each controlled by an independent RL agent.

### Grid Network Topology and Architecture

```mermaid
graph TD
    subgraph "Grid Network Architecture"
        subgraph "4x4_Grid_Topology"
            TS00["TS(0,0)"]
            TS01["TS(0,1)"]
            TS02["TS(0,2)"]
            TS03["TS(0,3)"]
            TS10["TS(1,0)"]
            TS11["TS(1,1)"]
            TS12["TS(1,2)"]
            TS13["TS(1,3)"]
            TS20["TS(2,0)"]
            TS21["TS(2,1)"]
            TS22["TS(2,2)"]
            TS23["TS(2,3)"]
            TS30["TS(3,0)"]
            TS31["TS(3,1)"]
            TS32["TS(3,2)"]
            TS33["TS(3,3)"]
        end
        
        subgraph "SUMO_Network_Files"
            NET["4x4.net.xml"]
            ROUTE["4x4c1c2c1c2.rou.xml"]
        end
        
        subgraph "Multi_Agent_Control"
            ENV["SumoEnvironment"]
            AGENTS["QLAgent[ts_id] for ts_id in env.ts_ids"]
        end
    end
    
    NET --> ENV
    ROUTE --> ENV
    ENV --> AGENTS
    AGENTS --> TS00
    AGENTS --> TS01
    AGENTS --> TS11
    AGENTS --> TS22
    AGENTS --> TS33
```

Sources: [experiments/ql_4x4grid.py:26-33](), [experiments/ql_4x4grid_pz.py:27-34]()

## Network Configuration

Grid networks utilize specific SUMO network and route files that define the intersection topology and traffic patterns. The standard 4x4 configuration (often referred to as the Lucas grid) includes 16 signalized intersections with bidirectional traffic flows.

| Component | File Path | Purpose |
|-----------|-----------|---------|
| Network Definition | `sumo_rl/nets/4x4-Lucas/4x4.net.xml` | Defines intersection positions, road connections, and signal configurations [experiments/ql_4x4grid.py:27]() |
| Route Definition | `sumo_rl/nets/4x4-Lucas/4x4c1c2c1c2.rou.xml` | Specifies vehicle routes and traffic demand patterns [experiments/ql_4x4grid.py:28]() |

### Code-to-Entity Mapping: Environment Setup

```mermaid
graph LR
    subgraph "Network_Files"
        NET_XML["sumo_rl/nets/4x4-Lucas/4x4.net.xml"]
        ROUTE_XML["sumo_rl/nets/4x4-Lucas/4x4c1c2c1c2.rou.xml"]
    end
    
    subgraph "Environment_Configuration"
        SUMO_ENV["SumoEnvironment"]
        NUM_SEC["num_seconds=80000"]
        MIN_GREEN["min_green=5"]
        DELTA_TIME["delta_time=5"]
    end
    
    subgraph "Agent_Initialization"
        TS_IDS["env.ts_ids"]
        QL_AGENTS["QLAgent"]
        EXPLORATION["EpsilonGreedy"]
    end
    
    NET_XML --> SUMO_ENV
    ROUTE_XML --> SUMO_ENV
    SUMO_ENV --> TS_IDS
    TS_IDS --> QL_AGENTS
    EXPLORATION --> QL_AGENTS
```

Sources: [experiments/ql_4x4grid.py:26-47](), [experiments/ql_4x4grid_pz.py:27-49]()

## Multi-Agent Architecture

Grid networks require coordinated control across multiple agents. The system supports native SUMO-RL multi-agent dictionaries, PettingZoo AEC/Parallel interfaces, and Ray RLlib wrappers.

### Native Multi-Agent Implementation
In the native `SumoEnvironment`, agents are managed via a dictionary where keys are traffic signal IDs (`ts_ids`).

1.  **Reset**: `env.reset()` returns a dictionary of initial states [experiments/ql_4x4grid.py:36]().
2.  **Action Selection**: A dictionary of actions is constructed for all agents [experiments/ql_4x4grid.py:58]().
3.  **Step**: `env.step(action=actions)` executes actions and returns dictionaries of next states, rewards, and dones [experiments/ql_4x4grid.py:60]().
4.  **Learning**: Each `QLAgent` learns independently using its specific reward and state [experiments/ql_4x4grid.py:63]().

### PettingZoo Interface (AEC)
The PettingZoo AEC interface (`env.agent_iter()`) processes agents sequentially, which is useful for certain multi-agent RL algorithms.

```mermaid
graph TD
    subgraph "PettingZoo_AEC_Flow"
        ENV_RESET["env.reset()"]
        AGENT_ITER["for agent in env.agent_iter()"]
        LAST_OBS["s, r, terminated, truncated, info = env.last()"]
        AGENT_LEARN["ql_agents[agent].learn(next_state=env.unwrapped.env.encode(s, agent), reward=r)"]
        AGENT_ACT["action = ql_agents[agent].act()"]
        ENV_STEP["env.step(action)"]
    end
    
    ENV_RESET --> AGENT_ITER
    AGENT_ITER --> LAST_OBS
    LAST_OBS --> AGENT_LEARN
    AGENT_LEARN --> AGENT_ACT
    AGENT_ACT --> ENV_STEP
    ENV_STEP --> AGENT_ITER
```

Sources: [experiments/ql_4x4grid_pz.py:36-61]()

## Multi-Objective Reinforcement Learning

SUMO-RL supports multi-objective rewards in grid networks by passing a list of reward functions and corresponding weights.

*   **Configuration**: The `reward_fn` parameter accepts a list (e.g., `["diff-waiting-time", "average-speed"]`) and `reward_weights` defines their importance (e.g., `[1, 0.1]`) [experiments/ql_4x4grid-mo.py:31-32]().
*   **Weighted Sum**: The environment automatically computes the scalarized reward for the agent [experiments/ql_4x4grid-mo.py:63-64]().

## Training Workflows and Deep RL

Grid networks support classical Q-Learning, Deep Q-Networks (DQN), and Proximal Policy Optimization (PPO).

### PPO with Ray RLlib
For large-scale grid training, `Ray RLlib` is used with the `ParallelPettingZooEnv` wrapper.

*   **Registration**: The environment is registered using `register_env` [experiments/ppo_4x4grid.py:35-46]().
*   **Parallelism**: Configured via `num_rollout_workers` [experiments/ppo_4x4grid.py:51]().
*   **Framework**: Supports both `torch` and `tensorflow` [experiments/ppo_4x4grid.py:66]().

### Stable Baselines3 (SB3)
SB3 integration uses `SuperSuit` to convert PettingZoo environments into vectorized environments.

```mermaid
graph LR
    subgraph "SB3_Training_Pipeline"
        GRID_ENV["sumo_rl.grid4x4()"]
        VEC_ENV["ss.pettingzoo_env_to_vec_env_v1"]
        CONCAT_ENV["ss.concat_vec_envs_v1"]
        VEC_MONITOR["VecMonitor"]
        PPO_MODEL["PPO('MlpPolicy', ...)"]
        TRAINING["model.learn(total_timesteps=50000)"]
    end
    
    GRID_ENV --> VEC_ENV
    VEC_ENV --> CONCAT_ENV
    CONCAT_ENV --> VEC_MONITOR
    VEC_MONITOR --> PPO_MODEL
    PPO_MODEL --> TRAINING
```

Sources: [experiments/sb3_grid4x4.py:21-50]()

## Results Analysis

Experiments in grid networks typically output CSV data for post-processing.

*   **CSV Export**: Use `env.save_csv()` to store performance metrics like waiting time and rewards [experiments/ql_4x4grid.py:65]().
*   **Metrics**: Key metrics for grid performance include `system_total_waiting_time` and per-agent `reward`.
*   **Rendering**: Training progress can be visualized by capturing frames during evaluation and compiling them into video using `ffmpeg` [experiments/sb3_grid4x4.py:71-78]().

Sources: [experiments/ql_4x4grid.py:65](), [experiments/sb3_grid4x4.py:71-78]()

---

# Page: RESCO Environments

# RESCO Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/sarsa_resco.py](experiments/sarsa_resco.py)
- [sumo_rl/environment/resco_envs.py](sumo_rl/environment/resco_envs.py)
- [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py](sumo_rl/nets/4x4-Lucas/metrics/result_plot.py)

</details>



## Purpose and Scope

This document covers the RESCO (Reinforcement learning Environment for Sophisticated Control of traffic Optimization) environments integrated within SUMO-RL. These environments provide standardized traffic networks derived from the RESCO benchmark framework for traffic signal control. The environments range from grid-based synthetic networks to realistic city networks based on Cologne and Ingolstadt, offering varying levels of complexity for reinforcement learning research.

For information about other available traffic scenarios such as simple single intersections or custom grid networks, see [5.1 Single Intersection Experiments]() and [5.2 Grid Networks]().

## Overview of RESCO

RESCO environments provide a set of standardized traffic control benchmarks originally developed in the paper "RESCO: A Benchmark Framework for Traffic Signal Control". SUMO-RL integrates these environments through the `sumo_rl/environment/resco_envs.py` module to provide ready-to-use reinforcement learning scenarios with varied complexity.

### RESCO Environment Function Architecture

The following diagram illustrates the relationship between the factory functions in `resco_envs.py` and the core environment wrappers.

**RESCO Factory Architecture**
```mermaid
graph TD
    subgraph "sumo_rl/environment/resco_envs.py"
        PATH["PATH = os.path.dirname(sumo_rl.__file__)"]
        
        subgraph "Grid_Factories"
            grid4x4["grid4x4(parallel=True, **kwargs)"]
            arterial4x4["arterial4x4(parallel=True, **kwargs)"]
        end
        
        subgraph "Cologne_Factories"
            cologne1["cologne1(parallel=True, **kwargs)"]
            cologne3["cologne3(parallel=True, **kwargs)"]
            cologne8["cologne8(parallel=True, **kwargs)"]
        end
        
        subgraph "Ingolstadt_Factories"
            ingolstadt1["ingolstadt1(parallel=True, **kwargs)"]
            ingolstadt7["ingolstadt7(parallel=True, **kwargs)"]
            ingolstadt21["ingolstadt21(parallel=True, **kwargs)"]
        end
        
        PATH --> Grid_Factories
        PATH --> Cologne_Factories
        PATH --> Ingolstadt_Factories
    end
    
    subgraph "sumo_rl/__init__.py"
        parallel_env["parallel_env(**kwargs)"]
        env_func["env(**kwargs)"]
    end
    
    Grid_Factories --> parallel_env
    Grid_Factories --> env_func
    Cologne_Factories --> parallel_env
    Cologne_Factories --> env_func
    Ingolstadt_Factories --> parallel_env
    Ingolstadt_Factories --> env_func
```
Sources: [sumo_rl/environment/resco_envs.py:1-171]()

## Environment Types and Characteristics

RESCO environments in SUMO-RL are categorized into grid-based and city-based environments. Each environment has a specific number of agents, action spaces, and traffic patterns.

### Grid-based Environments

Grid-based environments provide synthetic traffic scenarios with regular grid structures. These are typically used for testing multi-agent coordination in symmetric networks.

| Environment | Description | Agents | Actions per Agent | Network File | Route File |
|-------------|-------------|--------|------------------|-------------|------------|
| `grid4x4` | 4×4 grid network | 16 | 4 | `nets/RESCO/grid4x4/grid4x4.net.xml` | `nets/RESCO/grid4x4/grid4x4_1.rou.xml` |
| `arterial4x4` | 4×4 arterial network | 16 | 5 | `nets/RESCO/arterial4x4/arterial4x4.net.xml` | `nets/RESCO/arterial4x4/arterial4x4_1.rou.xml` |

Sources: [sumo_rl/environment/resco_envs.py:12-49]()

### City-based Environments

City-based environments represent realistic traffic scenarios based on real city networks.

#### Cologne Environments
Based on the TAPASCologne dataset. These scenarios use a specific simulation window starting at 07:00 AM (25200s).

| Environment | Description | Agents | Actions | Time Window (s) |
|-------------|-------------|--------|---------|-------------|
| `cologne1` | Single intersection | 1 | 4 | 25200 - 28800 |
| `cologne3` | 3 intersections | 3 | Variable (2 with 4, 1 with 3) | 25200 - 28800 |
| `cologne8` | 8 intersections | 8 | Variable | 25200 - 28800 |

Sources: [sumo_rl/environment/resco_envs.py:52-111]()

#### Ingolstadt Environments
Based on the InTAS dataset for Ingolstadt, Germany. These scenarios represent afternoon peak traffic starting at 04:00 PM (57600s).

| Environment | Description | Agents | Actions | Time Window (s) |
|-------------|-------------|--------|---------|-------------|
| `ingolstadt1` | Single intersection | 1 | 3 | 57600 - 61200 |
| `ingolstadt7` | 7 intersections | 7 | Variable | 57600 - 61200 |
| `ingolstadt21` | 21 intersections | 21 | Variable | 57600 - 61200 |

Sources: [sumo_rl/environment/resco_envs.py:113-170]()

## Implementation Details

Each RESCO environment function follows a standardized implementation pattern using `kwargs.update()` to configure environment-specific parameters, then delegates to either `parallel_env()` (PettingZoo) or `env()` (Gymnasium).

### RESCO Environment Creation Sequence

**Factory Execution Flow**
```mermaid
sequenceDiagram
    participant User
    participant Factory["cologne8()"]
    participant Kwargs["kwargs.update()"]
    participant PZ["parallel_env()"]
    participant Gym["env()"]
    
    User->>Factory: "cologne8(parallel=True, use_gui=False)"
    Factory->>Kwargs: "Set net_file, route_file, begin_time, num_seconds"
    
    alt parallel == True
        Factory->>PZ: "forward updated kwargs"
        PZ-->>User: "Multi-agent ParallelEnv"
    else parallel == False
        Factory->>Gym: "forward updated kwargs"
        Gym-->>User: "Single-agent Gymnasium Env"
    end
```
Sources: [sumo_rl/environment/resco_envs.py:93-110]()

### Parameter Configuration

All RESCO environment functions in [sumo_rl/environment/resco_envs.py:1-171]() resolve the base package path via `os.path.dirname(sumo_rl.__file__)` [sumo_rl/environment/resco_envs.py:9]() and append the relative path to the `nets/RESCO/` directory.

Parameters typically updated include:
- `net_file`: Path to the `.net.xml` file.
- `route_file`: Path to the `.rou.xml` file.
- `begin_time`: The simulation start time in seconds (e.g., 25200 for Cologne).
- `num_seconds`: The duration of the simulation (e.g., 3600 for a 1-hour window).

## Using RESCO Environments

### SARSA-Lambda Experiment Example

The [experiments/sarsa_resco.py:1-65]() script provides a reference implementation for using RESCO environments with a multi-agent SARSA-Lambda algorithm.

**SARSA Experiment Logic**
```mermaid
graph TD
    subgraph "Initialization"
        InitEnv["cologne8(parallel=True)"]
        Agents["Map ts_id to TrueOnlineSarsaLambda"]
    end
    
    subgraph "Episode Loop"
        Reset["env.reset()"]
        subgraph "Step Loop"
            Act["agents[ts_id].act(obs[ts_id])"]
            Step["env.step(actions)"]
            Learn["agents[ts_id].learn(...)"]
        end
    end
    
    InitEnv --> Agents
    Agents --> Reset
    Reset --> Act
    Act --> Step
    Step --> Learn
    Learn --> Act
```
Sources: [experiments/sarsa_resco.py:21-58]()

### Key Usage Snippet
```python
from sumo_rl import cologne8

# Create the environment
env = cologne8(
    out_csv_name="outputs/cologne8/test", 
    use_gui=False, 
    yellow_time=2, 
    parallel=True
)

# Access per-agent spaces
for ts_id in env.agents:
    obs_space = env.observation_spaces[ts_id]
    act_space = env.action_spaces[ts_id]
```
Sources: [experiments/sarsa_resco.py:21-35]()

## Performance and Metrics

Users can analyze RESCO environment performance using the `sumo_rl/nets/4x4-Lucas/metrics/result_plot.py` utility, which parses SUMO XML outputs to plot metrics like `meanSpeed` [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py:32](). The utility includes a `movingaverage` function [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py:8-10]() to smooth noise in the traffic data.

Sources: [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py:8-36]()

---

# Page: Utilities

# Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [outputs/plot.py](outputs/plot.py)
- [sumo_rl/util/gen_route.py](sumo_rl/util/gen_route.py)

</details>



The SUMO-RL utilities provide essential auxiliary tools for enhancing reinforcement learning experiments with traffic simulations. This page documents the utility components for visualization and traffic route generation, which support the core functionality of the SUMO-RL framework.

## Overview

These utilities serve as complementary tools to the main SUMO-RL environment and agent components. 
*   **Visualization Tools**: Used for analyzing experiment results, calculating moving averages, and generating publication-quality plots. For details, see [Visualization Tools](#6.1).
*   **Route Generation**: Used for creating dynamic traffic flow patterns in SUMO `.rou.xml` files. For details, see [Route Generation](#6.2).

### Utility Ecosystem Mapping

The following diagram maps the relationship between utility scripts and the core simulation workflow.

```mermaid
flowchart TD
    subgraph "Scenario Setup"
        GenRoute["sumo_rl/util/gen_route.py"]
        RouteXML["Route File (.rou.xml)"]
    end

    subgraph "Execution"
        SumoEnv["SumoEnvironment"]
        Agent["RL Agent (QL/DQN/PPO)"]
    end

    subgraph "Analysis"
        CSV["CSV Results (.csv)"]
        PlotScript["outputs/plot.py"]
        PDF["PDF Visualization"]
    end

    GenRoute -- "write_route_file()" --> RouteXML
    RouteXML -- "input" --> SumoEnv
    SumoEnv -- "save_csv()" --> CSV
    CSV -- "input" --> PlotScript
    PlotScript -- "matplotlib/seaborn" --> PDF
    Agent -- "act()" --> SumoEnv
    SumoEnv -- "step()" --> Agent
```
Sources: [sumo_rl/util/gen_route.py:85-108](), [outputs/plot.py:59-100]()

---

## Visualization Tools <a name="6.1"></a>

The visualization tools in SUMO-RL allow researchers to analyze and present experiment results through statistical plots. The primary utility is `outputs/plot.py`, which processes CSV output files generated by `SumoEnvironment.save_csv()`.

### Key Features
*   **Moving Average**: Smooths data over a specified window size using `np.convolve` [outputs/plot.py:35-39]().
*   **Multi-Run Aggregation**: Automatically groups files matching a glob pattern (e.g., multiple seeds of the same experiment) to calculate mean and standard deviation [outputs/plot.py:80-87]().
*   **Seaborn Integration**: Uses `seaborn` for high-quality styling, including `colorblind` palettes and LaTeX text rendering [outputs/plot.py:11-32]().

### Plotting Logic Diagram

```mermaid
flowchart LR
    FileLoad["glob.glob(file + '*')"] --> Grouping["pd.concat()"]
    Grouping --> Stats["groupby(xaxis).mean() / .std()"]
    Stats --> MA["moving_average()"]
    MA --> Render["plt.fill_between() / plt.plot()"]

    subgraph "Code Entities"
        plot_df["plot_df() function"]
        moving_average["moving_average() function"]
    end

    FileLoad -- "used in" --> plot_df
    MA -- "calls" --> moving_average
```
Sources: [outputs/plot.py:35-53](), [outputs/plot.py:79-91]()

For more details on CLI arguments and styling, see the [Visualization Tools](#6.1) child page.

---

## Route Generation <a name="6.2"></a>

The route generation utility, located in `sumo_rl/util/gen_route.py`, helps create traffic patterns for SUMO simulations. It is particularly useful for generating non-stationary traffic demand where the flow rates change over time.

### Traffic Patterns
The utility defines several pre-set flow configurations as XML strings:
*   `v`, `v2`: Vertical-heavy traffic (North-South) [sumo_rl/util/gen_route.py:18-30](), [sumo_rl/util/gen_route.py:47-59]().
*   `h`, `h2`: Horizontal-heavy traffic (East-West) [sumo_rl/util/gen_route.py:32-44](), [sumo_rl/util/gen_route.py:61-70]().
*   `v4`, `h4`: Balanced traffic flows [sumo_rl/util/gen_route.py:1-13]().

### Functional Logic

| Function | Role |
| :--- | :--- |
| `get_context(begin, end, c)` | Selects between vertical (`v`) and horizontal (`h`) patterns based on the step index `c` to create alternating demand [sumo_rl/util/gen_route.py:73-82](). |
| `write_route_file(file, end, step)` | Orchestrates the creation of the `.rou.xml` file, writing the static `<routes>` definitions followed by dynamic `<flow>` contexts [sumo_rl/util/gen_route.py:85-108](). |

### Usage Example
```python
from sumo_rl.util.gen_route import write_route_file

# Generates a 100,000s route file with pattern changes every 10,000s
write_route_file('dynamic.rou.xml', 100000, 10000)
```
Sources: [sumo_rl/util/gen_route.py:85-113]()

For detailed instructions on customizing flows and route patterns, see the [Route Generation](#6.2) child page.

---

# Page: Visualization Tools

# Visualization Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [experiments/sarsa_resco.py](experiments/sarsa_resco.py)
- [outputs/plot.py](outputs/plot.py)
- [outputs/result.png](outputs/result.png)
- [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py](sumo_rl/nets/4x4-Lucas/metrics/result_plot.py)

</details>



## Purpose and Scope

This document covers the visualization tools provided in SUMO-RL for analyzing and plotting experimental results. The tools allow researchers to generate publication-quality plots from simulation data, compare different algorithms, and analyze performance metrics over time.

The visualization system consists primarily of a command-line plotting tool that processes CSV data generated by reinforcement learning experiments and produces customizable plots with statistical analysis capabilities.

## System Overview

The SUMO-RL visualization system follows a pipeline architecture where experiments generate structured data that is then processed by plotting tools to create visual analysis outputs.

### Visualization Data Flow

```mermaid
flowchart TD
    subgraph "Data Generation Space"
        A["Experiment Scripts"] -- "run()" --> B["SumoEnvironment"]
        B -- "out_csv_name" --> C["CSV Files"]
    end
    
    subgraph "Code Entity Space"
        C -- "pd.read_csv" --> D["outputs/plot.py"]
        D -- "moving_average()" --> E["Statistical Smoothing"]
        D -- "plot_df()" --> F["Matplotlib/Seaborn Rendering"]
        F --> G["PDF Export"]
    end
```

Sources: [outputs/plot.py:1-101](), [experiments/sarsa_resco.py:18-21]()

## Main Plotting Tool

The core visualization functionality is implemented in `outputs/plot.py` [outputs/plot.py:1-101](), which provides a comprehensive command-line interface for generating plots from experimental data.

### Command-Line Interface

The plotting tool accepts multiple parameters for customization through `argparse` [outputs/plot.py:60-72]():

| Parameter | Purpose | Default Value |
|-----------|---------|---------------|
| `-f` | Input file patterns (supports wildcards via `glob`) | Required |
| `-l` | Legend labels for each file pattern | Auto-generated indices |
| `-t` | Plot title | `""` |
| `-yaxis` | Column name for Y-axis data | `"system_total_waiting_time"` |
| `-xaxis` | Column name for X-axis data | `"step"` |
| `-ma` | Moving average window size | `1` |
| `-sep` | Values separator in CSV file | `","` |
| `-xlabel` | X-axis label | `"Time step (seconds)"` |
| `-ylabel` | Y-axis label | `"Total waiting time (s)"` |
| `-output` | PDF output filename (appends .pdf) | `None` |

Sources: [outputs/plot.py:60-74]()

### Statistical Processing Functions

The `plot_df` function [outputs/plot.py:42-53]() handles the core logic of transforming raw CSV data into visual representations. It converts data to numeric types, groups by the X-axis, and calculates the mean and standard deviation for the shaded error regions.

The `moving_average()` function [outputs/plot.py:35-39]() implements a convolution-based smoothing algorithm to reduce noise in high-frequency simulation data:

```python
def moving_average(interval, window_size):
    if window_size == 1:
        return interval
    window = np.ones(int(window_size)) / float(window_size)
    return np.convolve(interval, window, "same")
```

Sources: [outputs/plot.py:35-39](), [outputs/plot.py:45-49]()

## Data Generation Integration

Experiments in SUMO-RL generate visualization data by specifying an `out_csv_name` during environment initialization. For example, in the SARSA RESCO experiments, the environment is initialized to output results to a specific path [experiments/sarsa_resco.py:21]().

### CSV Data Structure
The generated CSV files typically contain:
- `step`: Simulation timestep.
- Traffic metrics such as `system_total_waiting_time` or `system_mean_speed`.

### Specialized Plotting
Some scenarios include localized plotting scripts, such as `sumo_rl/nets/4x4-Lucas/metrics/result_plot.py` [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py:1-48](). This script uses `sumolib.output.parse_fast` to extract metrics like `meanSpeed` directly from SUMO XML output files [sumo_rl/nets/4x4-Lucas/metrics/result_plot.py:32]().

## Styling and Appearance

The tool uses `seaborn` and `matplotlib` to ensure high-quality outputs suitable for technical documentation and papers.

### Visual Configuration
The `sns.set` call [outputs/plot.py:11-26]() configures the global style:
- **Style**: `darkgrid` [outputs/plot.py:12]().
- **LaTeX**: Enabled via `text.usetex: True` [outputs/plot.py:15]().
- **Dimensions**: Figure size set to (7.2, 4.45) [outputs/plot.py:14]().
- **Typography**: Labels and titles set between 15pt and 17pt [outputs/plot.py:16-24]().

### Error Visualization
- **Mean**: Plotted using `plt.plot` with cycling line styles (`-`, `-.`, `--`, `:`) [outputs/plot.py:30, 52]().
- **Variance**: Standard deviation is visualized using `plt.fill_between` with an alpha transparency of 0.25 [outputs/plot.py:53]().

Sources: [outputs/plot.py:11-32](), [outputs/plot.py:52-53]()

## Multi-Run Aggregation

The tool is designed to handle multiple experimental runs for the same configuration. It uses `glob.glob(file + "*")` to find all related CSV files [outputs/plot.py:82]().

### Aggregation Logic

```mermaid
flowchart LR
    subgraph "Aggregation Logic (plot.py)"
        A["glob.glob(file_pattern)"] --> B["pd.read_csv()"]
        B --> C["pd.concat(main_df)"]
        C --> D["groupby(xaxis).mean()"]
        C --> E["groupby(xaxis).std()"]
    end
```

This concatenation [outputs/plot.py:87]() allows the `plot_df` function to calculate the mean and standard deviation across different random seeds or iterations of the same experiment.

Sources: [outputs/plot.py:80-90]()

## Output Generation

The visualization system provides two main ways to consume results:
1. **Interactive**: `plt.show()` is called at the end of execution [outputs/plot.py:100]().
2. **PDF Export**: If the `-output` argument is provided, the figure is saved as a PDF using `bbox_inches="tight"` to ensure no labels are cut off [outputs/plot.py:97-98]().

Sources: [outputs/plot.py:97-100]()

---

# Page: Route Generation

# Route Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [sumo_rl/util/__init__.py](sumo_rl/util/__init__.py)
- [sumo_rl/util/gen_route.py](sumo_rl/util/gen_route.py)

</details>



This document covers the route generation utilities in SUMO-RL that create traffic flow patterns for SUMO simulations. Route generation is essential for defining vehicle movement patterns and traffic loads in simulation scenarios.

For information about visualization tools, see [Visualization Tools](6.1). For details about traffic scenarios and experiments, see [Traffic Scenarios](5).

## Purpose and Scope

The route generation system creates SUMO-compatible route files (`.rou.xml`) that define vehicle flows and movement patterns for traffic simulations. The system provides predefined traffic patterns with varying intensities and directions, allowing researchers to test different traffic conditions without manually creating complex route configurations. The primary implementation resides in `sumo_rl/util/gen_route.py`.

## Route File Structure

SUMO route files contain two main components: route definitions that specify path segments, and flow definitions that control vehicle generation rates and timing.

### Code to Entity Mapping: Routes and Flows
The following diagram maps the XML structure generated by the code to the specific entities defined in the route generation script.

```mermaid
graph TD
    RouteFile["single-intersection-gen.rou.xml"] --> Routes["Route Definitions"]
    RouteFile --> Flows["Flow Definitions"]
    
    subgraph "Routes in write_route_file"
        Routes --> route_ns["route_ns: n_t t_s"]
        Routes --> route_nw["route_nw: n_t t_w"]
        Routes --> route_ne["route_ne: n_t t_e"]
        Routes --> route_we["route_we: w_t t_e"]
        Routes --> route_wn["route_wn: w_t t_n"]
        Routes --> route_ws["route_ws: w_t t_s"]
        Routes --> route_ew["route_ew: e_t t_w"]
        Routes --> route_en["route_en: e_t t_n"]
        Routes --> route_es["route_es: e_t t_s"]
        Routes --> route_sn["route_sn: s_t t_n"]
        Routes --> route_se["route_se: s_t t_e"]
        Routes --> route_sw["route_sw: s_t t_w"]
    end
    
    subgraph "Flows in get_context"
        Flows --> flow_ns_c["flow_ns_c"]
        Flows --> flow_nw_c["flow_nw_c"]
        Flows --> flow_ne_c["flow_ne_c"]
        Flows --> MoreFlows["... (12 total flows)"]
    end
```
Sources: [sumo_rl/util/gen_route.py:89-100](), [sumo_rl/util/gen_route.py:1-13]()

The route definitions map directional movements through intersection edges, where `n_t` represents north-to-intersection, `t_s` represents intersection-to-south, and similar patterns for all directions. These are written as static strings in the `write_route_file` function [sumo_rl/util/gen_route.py:89-100]().

## Traffic Flow Patterns

The system provides multiple predefined traffic patterns with different vehicle generation rates measured in vehicles per hour (`vehsPerHour`).

| Pattern | Description | Key Characteristics |
|---------|-------------|-------------------|
| `v` | Light traffic | 100-600 veh/hour, varying by direction [sumo_rl/util/gen_route.py:18-30]() |
| `h` | Heavy traffic | 200-400 veh/hour, balanced load [sumo_rl/util/gen_route.py:32-44]() |
| `v2` | North-South dominant | 300-600 veh/hour N-S, 100-200 veh/hour E-W [sumo_rl/util/gen_route.py:47-59]() |
| `h2` | East-West dominant | 100-200 veh/hour N-S, 300-600 veh/hour E-W [sumo_rl/util/gen_route.py:61-73]() |
| `v4`/`h4` | Balanced heavy | 200-400 veh/hour across all directions [sumo_rl/util/gen_route.py:1-13]() |

### Logic Space to Code Space: Pattern Selection
The `get_context` function determines which traffic pattern to apply based on a counter `c`.

```mermaid
graph TB
    PatternSelection["get_context(begin, end, c)"] --> CheckCounter{"c % 2 == 0"}
    CheckCounter -->|"True"| LightPattern["v pattern (Light)"]
    CheckCounter -->|"False"| HeavyPattern["h pattern (Heavy)"]
    
    LightPattern --> Substitution["Replace placeholders"]
    HeavyPattern --> Substitution
    
    Substitution --> FlowXML["Generated flow XML"]
    
    subgraph "Code Variables (gen_route.py)"
        v["v: Light"]
        h["h: Heavy"]
        v2["v2: N-S bias"]
        h2["h2: E-W bias"]
    end
```
Sources: [sumo_rl/util/gen_route.py:76-82](), [sumo_rl/util/gen_route.py:18-30](), [sumo_rl/util/gen_route.py:32-44]()

## Generation Process

The route generation follows a systematic process in `write_route_file` that combines route definitions with time-segmented traffic flows.

```mermaid
graph TD
    writeRouteFile["write_route_file(file, end, step)"] --> OpenFile["Open output file"]
    OpenFile --> WriteRoutes["Write route definitions"]
    WriteRoutes --> InitCounter["Initialize counter c = 0"]
    
    InitCounter --> TimeLoop["for i in range(0, end, step)"]
    TimeLoop --> GetContext["get_context(i, i + step, c)"]
    GetContext --> WriteFlow["Write flow XML segment"]
    WriteFlow --> IncrementCounter["c += 1"]
    IncrementCounter --> TimeLoop
    
    TimeLoop --> CloseRoutes["Write closing &lt;/routes&gt; tag"]
    
    subgraph "get_context Logic"
        GetContext --> AlternatePattern["Alternate between v and h patterns"]
        AlternatePattern --> ReplacePlaceholders["Replace bb→begin, ee→end, _c→_counter"]
    end
```
Sources: [sumo_rl/util/gen_route.py:85-109]()

### Key Parameters of `write_route_file`

| Parameter | Purpose | Example Value |
|-----------|---------|---------------|
| `file` | Output route file path | `"nets/2way-single-intersection/single-intersection-gen.rou.xml"` |
| `end` | Total simulation time | `400000` seconds |
| `step` | Time segment duration | `100000` seconds |

The generation process creates alternating traffic patterns across time segments, simulating realistic traffic variation throughout the simulation period [sumo_rl/util/gen_route.py:102-107]().

## Flow Configuration Details

Each flow definition includes specific SUMO parameters that control vehicle behavior:

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `departSpeed` | `"max"` | Vehicles start at maximum allowed speed |
| `departPos` | `"base"` | Vehicles start at lane beginning |
| `departLane` | `"best"` | SUMO selects optimal departure lane |
| `begin` | Time segment start | Flow activation time |
| `end` | Time segment end | Flow deactivation time |

### Template Substitution Mechanism
The strings `v`, `h`, etc., contain placeholders `bb`, `ee`, and `_c` which are replaced dynamically.

```mermaid
graph LR
    FlowTemplate["Flow Template (e.g., v4)"] --> Substitution["String Substitution in get_context"]
    
    subgraph "Replacements"
        bb["'bb' → str(begin)"]
        ee["'ee' → str(end)"] 
        c["'_c' → '_' + str(c)"]
    end
    
    Substitution --> FinalFlow["Final Flow XML String"]
    
    subgraph "Example Flow Output"
        ExampleXML["&lt;flow id=\"flow_ns_0\" route=\"route_ns\" begin=\"0\" end=\"100000\" .../&gt;"]
    end
```
Sources: [sumo_rl/util/gen_route.py:77-81](), [sumo_rl/util/gen_route.py:1-6]()

## Usage and Integration

The route generator is primarily used for single intersection scenarios and is executed as a standalone script to produce the necessary `.rou.xml` files.

```mermaid
graph TD
    MainExecution["if __name__ == '__main__'"] --> WriteCall["write_route_file()"]
    WriteCall --> OutputFile["single-intersection-gen.rou.xml"]
    OutputFile --> SumoSimulation["SUMO Simulation"]
    
    subgraph "File System"
        NetDir["nets/2way-single-intersection/"]
        NetDir --> RouteFile["single-intersection-gen.rou.xml"]
        NetDir --> NetworkFile["network.net.xml"]
    end
```
Sources: [sumo_rl/util/gen_route.py:111-112]()

The generated route file works with the 2-way single intersection network configuration, providing the vehicle flow data needed for traffic signal control experiments and reinforcement learning training scenarios. Typical usage involves setting an `end` time of 400,000 seconds and a `step` of 100,000 seconds [sumo_rl/util/gen_route.py:112]().

---

# Page: Development Guide

# Development Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-test.yml](.github/workflows/linux-test.yml)
- [experiments/ppo_4x4grid.py](experiments/ppo_4x4grid.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This guide provides high-level information for developers who want to contribute to or extend SUMO-RL. It covers the development environment setup, project structure, testing framework, and contribution workflows.

## Development Environment Setup

Setting up a development environment for SUMO-RL requires installing both the SUMO simulator and the necessary Python dependencies. The project supports Python versions 3.9 through 3.12 [pyproject.toml:9-14]().

### System Requirements
Developers must ensure `SUMO_HOME` is correctly defined in the environment variables, as it is required for locating TraCI tools [experiments/ppo_4x4grid.py:5-9](). For performance-critical testing, setting `LIBSUMO_AS_TRACI=1` is recommended to use the C++ interface instead of a socket connection [.github/workflows/linux-test.yml:31]().

For detailed setup instructions, including OS-specific SUMO installation and pip extras like `rendering`, see **[Installation](#7.1)**.

Sources: [pyproject.toml:9-14](), [experiments/ppo_4x4grid.py:5-9](), [.github/workflows/linux-test.yml:31]()

## Project Structure

SUMO-RL follows a modular structure that separates the core environment logic from RL agents and utility scripts.

### Codebase Organization

| Directory/File | Description |
| :--- | :--- |
| `sumo_rl/` | Main package containing core logic. |
| `sumo_rl/nets/` | XML network and route files for scenarios [pyproject.toml:46-48](). |
| `experiments/` | Example scripts for Gymnasium and PettingZoo [experiments/ppo_4x4grid.py:1-20](). |
| `tests/` | Unit tests and API validation [pyproject.toml:60](). |
| `setup.py` | Legacy setup script for versioning and distribution [setup.py:9-19](). |
| `pyproject.toml` | Modern build configuration, dependencies, and tool settings [pyproject.toml:1-21](). |

### Entity Mapping
The following diagram bridges the high-level system components to their specific code entities.

**System to Code Mapping**
```mermaid
graph TD
    subgraph "Core Environment"
        SE["SumoEnvironment"]
        TS["TrafficSignal"]
    end

    subgraph "External Interfaces"
        G["gymnasium"]
        PZ["pettingzoo"]
    end

    subgraph "Development Tools"
        PY["pytest"]
        PC["pre-commit"]
        BP["build-backend (setuptools)"]
    end

    SE -- "implements" --> G
    SE -- "wrapped by" --> PZ
    PY -- "validates" --> SE
    BP -- "uses" --> PC
```
Sources: [pyproject.toml:1-21](), [pyproject.toml:50-100]()

## Testing and Quality Assurance

SUMO-RL uses `pytest` for its testing suite. The CI/CD pipeline on GitHub Actions automatically executes tests across multiple Python versions (3.9 to 3.12) on every push and pull request to the `main` branch [.github/workflows/linux-test.yml:1-14]().

Key testing components:
- **Gymnasium Validation**: Ensuring the single-agent environment adheres to standard APIs.
- **PettingZoo Validation**: Validating multi-agent AEC and Parallel interfaces.

For details on running specific tests and the CI configuration, see **[Testing](#7.2)**.

Sources: [.github/workflows/linux-test.yml:1-14](), [pyproject.toml:30]()

## Documentation System

The documentation is managed via Sphinx and MkDocs, with the source files primarily located in the `docs/` directory. The project uses a dedicated GitHub Action to build and deploy documentation to GitHub Pages.

For instructions on building docs locally and understanding the configuration in `docs/conf.py`, see **[Documentation System](#7.3)**.

Sources: [pyproject.toml:35](), [.github/workflows/linux-test.yml]()

## Contributing Guidelines

Contributions must adhere to the project's code quality standards. SUMO-RL uses several tools to maintain consistency:
- **Formatting**: `black` with a line length of 127 [pyproject.toml:52-53]().
- **Import Sorting**: `isort` configured to match `black` [pyproject.toml:57-59]().
- **Type Checking**: `pyright` configured for strictness in `sumo_rl/**` and `tests/**` [pyproject.toml:66-67]().

### Contribution Workflow
1. Fork the repository and create a feature branch.
2. Ensure `pre-commit` hooks are installed to run linters automatically.
3. Verify changes with `pytest`.
4. Submit a Pull Request.

For a full breakdown of the license (MIT), citation requirements, and publishing workflow, see **[Contributing](#7.4)**.

Sources: [pyproject.toml:52-100](), [pyproject.toml:11]()

---

# Page: Installation

# Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/documentation/pz_env.md](docs/documentation/pz_env.md)
- [docs/documentation/sumo_env.md](docs/documentation/sumo_env.md)
- [docs/documentation/traffic_signal.md](docs/documentation/traffic_signal.md)
- [docs/install/install.md](docs/install/install.md)
- [experiments/ppo_4x4grid.py](experiments/ppo_4x4grid.py)
- [pyproject.toml](pyproject.toml)
- [setup.py](setup.py)

</details>



This page provides detailed instructions for installing SUMO-RL and its dependencies. SUMO-RL requires both the SUMO traffic simulator and the SUMO-RL package itself to be installed correctly.

## Prerequisites

Before installing SUMO-RL, ensure you have:

- Python 3.9 or newer [pyproject.toml:9-9]()
- pip package manager
- Git (for installation from source)

```mermaid
graph TD
    subgraph "Prerequisites"
        Python["Python >= 3.9"]
        Pip["pip"]
        Git["Git (optional)"]
    end
    
    Python --> Ready["Ready to install"]
    Pip --> Ready
    Git -.-> Ready
```

Sources: [pyproject.toml:9-9]()

## SUMO Installation

SUMO (Simulation of Urban MObility) is the traffic simulator that SUMO-RL builds upon. You must install SUMO before using SUMO-RL.

### Linux Installation
On Ubuntu-based systems, you can install SUMO using the official PPA:

```bash
sudo add-apt-repository ppa:sumo/stable
sudo apt-get update
sudo apt-get install sumo sumo-tools sumo-doc
```

### Setting the SUMO_HOME Environment Variable
After installing SUMO, you must set the `SUMO_HOME` environment variable to point to your SUMO installation directory. This is required for `sumolib` and `traci` to locate the simulator binaries and tools [experiments/ppo_4x4grid.py:5-9]().

**Linux/macOS:**
```bash
echo 'export SUMO_HOME="/usr/share/sumo"' >> ~/.bashrc
source ~/.bashrc
```

**Windows:**
Set `SUMO_HOME` through System Properties > Environment Variables to point to your SUMO installation folder (e.g., `C:\Program Files (x86)\Eclipse\Sumo`).

### Performance Optimization: LIBSUMO
For significant performance improvement (up to 8x faster), you can use `libsumo` instead of the default `traci` socket-based communication. 

```bash
export LIBSUMO_AS_TRACI=1
```

**Warning:** When `LIBSUMO_AS_TRACI` is enabled, you cannot run simulations with the GUI (`use_gui=True`) or run multiple simulation instances in the same process.

```mermaid
flowchart LR
    subgraph "System Setup"
        Binary["Install SUMO Binaries"]
        EnvVar["Set SUMO_HOME"]
        Opt["LIBSUMO_AS_TRACI (Optional)"]
    end
    
    Binary --> EnvVar
    EnvVar --> Opt
    Opt --> Ready["SUMO System Ready"]
```

Sources: [experiments/ppo_4x4grid.py:5-13](), [pyproject.toml:19-20]()

## SUMO-RL Installation

### Method 1: Install via pip
This installs the latest stable release from PyPI:

```bash
pip install sumo-rl
```

### Method 2: Install from source
For development or to access the latest features, install in editable mode:

```bash
git clone https://github.com/LucasAlegre/sumo-rl
cd sumo-rl
pip install -e .
```

### Optional Dependencies
SUMO-RL provides extra installation options for specific use cases [pyproject.toml:24-31]():

- **Rendering**: Required for virtual displays in headless environments.
  ```bash
  pip install sumo-rl[rendering]
  ```
- **All Extras**: Installs all optional dependencies.
  ```bash
  pip install sumo-rl[all]
  ```

Sources: [setup.py:19-19](), [pyproject.toml:13-31]()

## Dependencies

The following table details the core dependencies managed by `pyproject.toml`:

| Package | Minimum Version | Role |
| :--- | :--- | :--- |
| `gymnasium` | `0.28` | Single-agent RL interface |
| `pettingzoo` | `1.24.3` | Multi-agent RL interface |
| `sumolib` | `1.14.0` | SUMO network/file utilities |
| `traci` | `1.14.0` | Simulator control interface |
| `numpy` | - | Numerical computations |
| `pandas` | - | Data logging and CSV handling |
| `pillow` | - | Image processing for rendering |

```mermaid
graph TD
    subgraph "sumo-rl Package"
        SRL["sumo-rl"]
    end

    subgraph "Core Dependencies"
        Gym["gymnasium >= 0.28"]
        PZ["pettingzoo >= 1.24.3"]
        SL["sumolib >= 1.14.0"]
        TR["traci >= 1.14.0"]
    end

    subgraph "Optional"
        PVD["pyvirtualdisplay"]
    end

    SRL --> Gym
    SRL --> PZ
    SRL --> SL
    SRL --> TR
    SRL -.->|"[rendering]"| PVD
```

Sources: [pyproject.toml:13-29]()

## Verification

To verify the installation, you can run a simple script to check if the environment initializes correctly.

### Code Entity Association Diagram
This diagram maps the installation requirements to the code entities that consume them.

```mermaid
flowchart TD
    subgraph "Natural Language Space"
        S_HOME["SUMO_HOME Variable"]
        S_RL_PKG["SUMO-RL Package"]
        TR_OPT["Performance Opt"]
    end

    subgraph "Code Entity Space"
        PPO_EXP["experiments/ppo_4x4grid.py"]
        ENV_INIT["sumo_rl.environment.env.SumoEnvironment"]
        TR_MOD["traci module"]
    end

    S_HOME -->|checked by| PPO_EXP
    S_RL_PKG -->|imported as| ENV_INIT
    TR_OPT -->|configures| TR_MOD
    TR_MOD -->|used by| ENV_INIT
```

### Quick Verification Script
```python
import os
import gymnasium as gym
import sumo_rl

# Check if SUMO_HOME is set
if "SUMO_HOME" not in os.environ:
    print("Error: SUMO_HOME not found")
else:
    print(f"SUMO_HOME is set to: {os.environ['SUMO_HOME']}")

# Attempt to create an environment
try:
    env = gym.make('sumo-rl-v0', 
                   net_file='sumo_rl/nets/single-intersection/single-intersection.net.xml',
                   route_file='sumo_rl/nets/single-intersection/single-intersection.rou.xml',
                   use_gui=False)
    print("SUMO-RL environment created successfully!")
except Exception as e:
    print(f"Failed to create environment: {e}")
```

Sources: [experiments/ppo_4x4grid.py:5-13](), [pyproject.toml:13-21]()

---

# Page: Testing

# Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/linux-test.yml](.github/workflows/linux-test.yml)
- [.github/workflows/pre-commit.yml](.github/workflows/pre-commit.yml)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [sumo_rl/environment/__init__.py](sumo_rl/environment/__init__.py)
- [tests/gym_test.py](tests/gym_test.py)
- [tests/pz_test.py](tests/pz_test.py)

</details>



This document covers the testing infrastructure for SUMO-RL, including automated tests, continuous integration workflows, and environment validation procedures. The testing system ensures compatibility with standard RL frameworks and validates environment behavior across multiple Python versions.

For information about installation and development setup, see [Installation](#7.1). For contributing guidelines and development practices, see [Contributing](#7.4).

## Test Infrastructure Overview

SUMO-RL employs a comprehensive testing strategy that validates both single-agent and multi-agent environments across multiple Python versions. The testing infrastructure is built around GitHub Actions workflows and includes API compliance testing for both Gymnasium and PettingZoo frameworks.

### CI/CD Testing Pipeline

The continuous integration system automatically runs tests on every push and pull request to ensure code quality and environment compatibility.

```mermaid
graph TD
    PR["Pull Request"] --> PreCommit["pre-commit workflow"]
    PR --> LinuxTest["linux-test workflow"]
    
    PreCommit --> PreCommitHooks["Pre-commit hooks<br/>Code formatting & linting"]
    
    LinuxTest --> PythonMatrix["Python version matrix<br/>3.9, 3.10, 3.11, 3.12"]
    PythonMatrix --> SUMOInstall["SUMO installation<br/>via Ubuntu PPA"]
    SUMOInstall --> EnvSetup["Environment setup<br/>SUMO_HOME, LIBSUMO_AS_TRACI"]
    EnvSetup --> PyTestRun["Pytest execution"]
    
    PyTestRun --> GymTest["tests/gym_test.py"]
    PyTestRun --> PZTest["tests/pz_test.py"]
    
    GymTest --> TestResults["Test Results"]
    PZTest --> TestResults
    PreCommitHooks --> TestResults
```

Sources: [.github/workflows/linux-test.yml:1-34](), [.github/workflows/pre-commit.yml:1-20]()

## Environment Validation Tests

The test suite validates that SUMO-RL environments correctly implement the required APIs for both single-agent and multi-agent reinforcement learning frameworks.

### Test Structure and Code Mapping

```mermaid
graph LR
    subgraph "Test Files"
        GymTestPy["tests/gym_test.py<br/>test_api()"]
        PZTestPy["tests/pz_test.py<br/>test_api()<br/>test_parallel_api()"]
    end
    
    subgraph "Framework APIs"
        GymnasiumAPI["gymnasium.utils.env_checker<br/>check_env()"]
        PettingZooAEC["pettingzoo.test<br/>api_test()"]
        PettingZooParallel["pettingzoo.test<br/>parallel_api_test()"]
    end
    
    subgraph "SUMO-RL Environments"
        SumoRLV0["sumo-rl-v0<br/>Gymnasium registration"]
        SumoRLEnv["sumo_rl.env()<br/>PettingZoo AEC"]
        SumoRLParallel["sumo_rl.parallel_env()<br/>PettingZoo Parallel"]
    end
    
    subgraph "Test Networks"
        SingleIntersection["single-intersection<br/>net.xml, rou.xml"]
        Grid4x4["4x4-Lucas<br/>net.xml, rou.xml"]
    end
    
    GymTestPy --> GymnasiumAPI
    PZTestPy --> PettingZooAEC
    PZTestPy --> PettingZooParallel
    
    GymnasiumAPI --> SumoRLV0
    PettingZooAEC --> SumoRLEnv
    PettingZooParallel --> SumoRLParallel
    
    SumoRLV0 --> SingleIntersection
    SumoRLEnv --> Grid4x4
    SumoRLParallel --> Grid4x4
```

Sources: [tests/gym_test.py:1-22](), [tests/pz_test.py:1-33](), [sumo_rl/environment/__init__.py:1-11]()

### Gymnasium API Tests

The `gym_test.py` file validates the single-agent Gymnasium interface. It registers the `sumo-rl-v0` environment with `single_agent=True` [sumo_rl/environment/__init__.py:6-10]().

| Test Component | Function | Purpose |
|----------------|----------|---------|
| Environment Creation | `gym.make("sumo-rl-v0")` | Tests environment registration and instantiation [tests/gym_test.py:8-14]() |
| API Compliance | `check_env(env.unwrapped)` | Validates Gymnasium API specifications [tests/gym_test.py:16]() |
| Network Configuration | Single intersection scenario | Uses simple test case for validation [tests/gym_test.py:12-13]() |

The test creates an environment with specific parameters:
- `num_seconds=100` for quick execution [tests/gym_test.py:10]()
- `use_gui=False` for headless testing [tests/gym_test.py:11]()

Sources: [tests/gym_test.py:7-17](), [sumo_rl/environment/__init__.py:6-10]()

### PettingZoo API Tests

The `pz_test.py` file validates both AEC and Parallel multi-agent interfaces using PettingZoo's built-in test suite [tests/pz_test.py:1-33]().

| Test Function | Interface | Validation Method |
|---------------|-----------|-------------------|
| `test_api()` | AEC (Agent Environment Cycle) | `api_test(env)` [tests/pz_test.py:14]() |
| `test_parallel_api()` | Parallel | `parallel_api_test(env, num_cycles=10)` [tests/pz_test.py:26]() |

Both tests use the 4x4 grid network configuration:
- Network file: `sumo_rl/nets/4x4-Lucas/4x4.net.xml` [tests/pz_test.py:8]()
- Route file: `sumo_rl/nets/4x4-Lucas/4x4c1c2c1c2.rou.xml` [tests/pz_test.py:9]()
- Output directory: `outputs/4x4grid/test` [tests/pz_test.py:10]()

Sources: [tests/pz_test.py:6-27]()

## Pre-commit Hooks and Linting

SUMO-RL uses `pre-commit` to ensure code quality before commits are made. The configuration includes several hooks for formatting and static analysis [ .pre-commit-config.yaml:1-70]().

- **Formatting**: Uses `black` [ .pre-commit-config.yaml:45-48]() and `isort` [ .pre-commit-config.yaml:41-44]().
- **Linting**: Uses `flake8` [ .pre-commit-config.yaml:24-35]() and `pydocstyle` (Google convention) [ .pre-commit-config.yaml:49-57]().
- **Type Checking**: Uses `pyright` [ .pre-commit-config.yaml:61-69]().
- **Spelling**: Uses `codespell` [ .pre-commit-config.yaml:18-23]().

Sources: [.pre-commit-config.yaml:1-70](), [.github/workflows/pre-commit.yml:1-20]()

## Test Execution Environment

### SUMO Installation and Configuration

The testing workflow installs SUMO through the Ubuntu stable PPA and configures the necessary environment variables in the CI environment [.github/workflows/linux-test.yml:22-31]():

```bash
sudo add-apt-repository ppa:sumo/stable
sudo apt-get install sumo sumo-tools sumo-doc
export SUMO_HOME="/usr/share/sumo"
export LIBSUMO_AS_TRACI=1
```

The `LIBSUMO_AS_TRACI=1` environment variable enables the use of libsumo as a drop-in replacement for TraCI, providing better performance during testing [.github/workflows/linux-test.yml:31]().

Sources: [.github/workflows/linux-test.yml:22-31]()

### Python Version Compatibility

Tests run across multiple Python versions to ensure broad compatibility [.github/workflows/linux-test.yml:14]():

| Python Version | Status |
|----------------|--------|
| 3.9 | Supported |
| 3.10 | Supported |
| 3.11 | Supported |
| 3.12 | Supported |

Sources: [.github/workflows/linux-test.yml:14]()

### Test Execution Commands

The CI workflow uses `pytest` to execute the test suite [.github/workflows/linux-test.yml:32-33]():

```bash
pytest ./tests/pz_test.py
pytest ./tests/gym_test.py
```

Each test file can also be executed directly as a Python script for local development and debugging [tests/gym_test.py:20-21](), [tests/pz_test.py:30-32]().

Sources: [.github/workflows/linux-test.yml:32-33](), [tests/gym_test.py:20-21](), [tests/pz_test.py:30-32]()

---

# Page: Documentation System

# Documentation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/deploy-docs.yml](.github/workflows/deploy-docs.yml)
- [CITATION.bib](CITATION.bib)
- [docs/Makefile](docs/Makefile)
- [docs/_static/logo.png](docs/_static/logo.png)
- [docs/conf.py](docs/conf.py)
- [docs/index.md](docs/index.md)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document describes the documentation system used in SUMO-RL, explaining how documentation is structured, built, and deployed. It covers the technical aspects of the documentation infrastructure, including Sphinx configuration, file formats, build tools, and automated deployment processes.

## Documentation Technology Stack

SUMO-RL uses Sphinx as its primary documentation engine, configured to use the modern `furo` theme and `MyST Markdown` for content authoring.

### Key Components

- **Sphinx**: The core documentation generator [docs/conf.py:1-48]().
- **Furo**: A clean, customizable theme for Sphinx [docs/conf.py:41-46]().
- **MyST Parser**: Enables writing documentation in Markdown with support for Sphinx directives [docs/conf.py:25]().
- **Napoleon**: Extension for parsing Google/NumPy style docstrings [docs/conf.py:21]().
- **GitHub Actions**: Automated pipeline for building and hosting the docs [ .github/workflows/deploy-docs.yml:1-42]().

Sources: [docs/conf.py:20-26](), [docs/requirements.txt:1-4](), [.github/workflows/deploy-docs.yml:1-42]()

## Sphinx Configuration (`docs/conf.py`)

The `docs/conf.py` file controls the documentation build process. It dynamically extracts the project version from the source code using `sumo_rl.__version__` [docs/conf.py:15]().

### Configuration Details

| Parameter | Value / Role |
|-----------|--------------|
| `extensions` | Includes `napoleon`, `doctest`, `autodoc`, `githubpages`, and `myst_parser` [docs/conf.py:20-26](). |
| `html_theme` | Set to `"furo"` [docs/conf.py:41](). |
| `napoleon_settings` | Configured to use `ivar` and custom sections like "Returns" [docs/conf.py:32-35](). |
| `html_theme_options` | Links the documentation back to the GitHub source repository and branch [docs/conf.py:42-46](). |

Sources: [docs/conf.py:9-46]()

## Documentation Structure

The documentation is organized hierarchically starting from `docs/index.md`. It uses the `toctree` directive to define the navigation structure [docs/index.md:18-65]().

### Documentation Organization Diagram

```mermaid
graph TD
    subgraph "Navigation Structure (docs/index.md)"
        index["index.md"]
        
        install_sec["Install Section"]
        docs_sec["Documentation Section"]
        api_sec["API Section"]
        mdp_sec["MDP Components"]
        citing_sec["Citing Section"]
        
        index --> install_sec
        index --> docs_sec
        index --> api_sec
        index --> mdp_sec
        index --> citing_sec
        
        subgraph "Toctree Content"
            install_sec --> install_file["install/install.md"]
            
            docs_sec --> sumo_env["documentation/sumo_env.md"]
            docs_sec --> pz_env["documentation/pz_env.md"]
            docs_sec --> traffic_signal["documentation/traffic_signal.md"]
            
            api_sec --> gym_api["api/gymnasium.md"]
            api_sec --> pz_api["api/pettingzoo.md"]
            
            mdp_sec --> obs["mdp/observation.md"]
            mdp_sec --> act["mdp/action.md"]
            mdp_sec --> rew["mdp/reward.md"]
        end
    end
```

The documentation also utilizes the `{include}` directive to pull content directly from project files, such as the `README.md` intro [docs/index.md:13-16]().

Sources: [docs/index.md:1-65]()

## Build and Deployment Process

The documentation is built into a static website and deployed to GitHub Pages.

### Local Build
Developers can build the documentation locally using the provided `Makefile` or `make.bat` [docs/Makefile:1-21](), [docs/make.bat:1-36]().
- **Unix**: `make html`
- **Windows**: `make.bat html`

### Automated Deployment Workflow
The `.github/workflows/deploy-docs.yml` workflow automates the deployment when changes are pushed to the `main` branch [ .github/workflows/deploy-docs.yml:2-4]().

```mermaid
flowchart TD
    subgraph "deploy-docs.yml Execution"
        trigger["Push to main"] --> setup["Setup Python 3.9"]
        setup --> install_deps["pip install -r docs/requirements.txt"]
        
        subgraph "Environment Preparation"
            install_deps --> install_sumo["Install SUMO via PPA"]
            install_sumo --> set_env["export SUMO_HOME=/usr/share/sumo"]
            set_env --> install_pkg["pip install -e .[all]"]
        end
        
        subgraph "Sphinx Build"
            install_pkg --> build_cmd["sphinx-build -b dirhtml docs _build"]
            build_cmd --> clean["Remove .doctrees"]
        end
        
        clean --> deploy["Deploy to gh-pages branch"]
    end
```

The build process uses the `dirhtml` builder to create clean URLs (e.g., `.../sumo_env/` instead of `.../sumo_env.html`) [ .github/workflows/deploy-docs.yml:33]().

Sources: [.github/workflows/deploy-docs.yml:1-42](), [docs/Makefile:1-21](), [docs/requirements.txt:1-4]()

## Data Flow: Content Integration

The system bridges "Natural Language Space" (Documentation) and "Code Entity Space" (Source) by referencing actual files and docstrings.

### Documentation Data Flow

```mermaid
graph LR
    subgraph "Source Space"
        sumo_rl_pkg["sumo_rl/"]
        readme["README.md"]
        bib["CITATION.bib"]
        version_file["sumo_rl/__init__.py"]
    end

    subgraph "Build Engine (Sphinx)"
        conf["docs/conf.py"]
        myst["myst_parser"]
        autodoc["sphinx.ext.autodoc"]
    end

    subgraph "Documentation Output"
        html["HTML Pages"]
        ver_display["Version Number"]
    end

    readme -- "{include}" --> myst
    bib -- "Used in" --> html
    sumo_rl_pkg -- "Extract Docstrings" --> autodoc
    version_file -- "sumo_rl.__version__" --> conf
    conf --> html
    myst --> html
    autodoc --> html
    conf -- "release" --> ver_display
```

Sources: [docs/conf.py:15,21-26](), [docs/index.md:13-16](), [CITATION.bib:1-9]()

## Documentation Assets

Static assets like the project logo are stored in `docs/_static/` [docs/conf.py:47](). The logo is displayed on the main page using the MyST figure directive [docs/index.md:9-11]().

Sources: [docs/conf.py:47](), [docs/index.md:9-11](), [docs/_static/logo.png:1-39]()

---

# Page: Contributing

# Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/build-publish.yml](.github/workflows/build-publish.yml)
- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [CITATION.bib](CITATION.bib)
- [LICENSE](LICENSE)
- [docs/Makefile](docs/Makefile)
- [docs/examples/citation.md](docs/examples/citation.md)
- [docs/examples/publications.md](docs/examples/publications.md)
- [docs/make.bat](docs/make.bat)
- [docs/requirements.txt](docs/requirements.txt)

</details>



This document outlines the guidelines and processes for contributing to the SUMO-RL framework. It covers development workflows, code quality standards, testing requirements, and the continuous integration pipeline used to maintain code quality and reliability.

For information about installation and setup for development, see [Installation](#7.1). For details about the testing framework, see [Testing](#7.2). For documentation system information, see [Documentation System](#7.3).

## Development Workflow Overview

The SUMO-RL project follows a standard GitHub workflow with automated quality checks and testing. The development process involves multiple automated gates to ensure code quality and compatibility.

### Contribution Process Flow

```mermaid
graph TD
    A["Fork Repository"] --> B["Create Feature Branch"]
    B --> C["Local Development"]
    C --> D["Pre-commit Hooks"]
    D --> E{"Pre-commit Passes?"}
    E -->|No| F["Fix Issues"]
    F --> D
    E -->|Yes| G["Push to Fork"]
    G --> H["Create Pull Request"]
    H --> I["CI/CD Triggered"]
    I --> J["Linux Tests"]
    I --> K["Pre-commit Checks"]
    I --> L["Build Validation"]
    J --> M{"All Checks Pass?"}
    K --> M
    L --> M
    M -->|No| N["Address Feedback"]
    N --> O["Update PR"]
    O --> I
    M -->|Yes| P["Code Review"]
    P --> Q{"Review Approved?"}
    Q -->|No| N
    Q -->|Yes| R["Merge to Main"]
    R --> S["Release Pipeline"]
    S --> T["PyPI Publication"]
```

Sources: [.github/workflows/build-publish.yml:1-50](), [.github/workflows/linux-test.yml:1-34](), [.github/workflows/pre-commit.yml:1-20]()

## Code Quality Standards

### Pre-commit Hooks

The project uses pre-commit hooks to maintain consistent code quality. These hooks run automatically before each commit and are also enforced in the CI pipeline. The configuration is defined in [.pre-commit-config.yaml:1-70]().

Key hooks include:
*   **Black**: Code formatting [.pre-commit-config.yaml:45-48]().
*   **isort**: Import sorting [.pre-commit-config.yaml:41-44]().
*   **Pyright**: Static type checking [.pre-commit-config.yaml:61-69]().
*   **Flake8**: Linting with specific ignores for `__init__.py` and complexity limits [.pre-commit-config.yaml:24-35]().
*   **Codespell**: Spelling checks, ignoring specific terms like `ges` or `additionals` [.pre-commit-config.yaml:18-23]().
*   **Pydocstyle**: Enforces Google-style docstrings [.pre-commit-config.yaml:49-58]().

### File Exclusions

The project maintains a comprehensive `.gitignore` file that excludes:

- **Build Artifacts**: `build/`, `dist/`, `*.egg-info/` [.gitignore:9-26]()
- **Python Cache**: `__pycache__/`, `*.py[cod]`, `.pytest_cache/` [.gitignore:1-48]()
- **Documentation**: `docs/_build/`, `/site` [.gitignore:67-101]()
- **Output Files**: `*.csv`, `/logs`, `/wandb` [.gitignore:112-116]()
- **IDE Settings**: `.idea`, `settings.json` [.gitignore:106-110]()

## Testing Requirements

### Multi-Python Version Testing

The testing pipeline supports multiple Python versions to ensure compatibility across different environments. The test matrix is defined in [.github/workflows/linux-test.yml:12-14]().

### Test Environment Setup

The testing workflow performs the following setup steps:

1. **SUMO Installation**: Installs SUMO simulator from the stable PPA [.github/workflows/linux-test.yml:22-25]()
2. **Python Dependencies**: Installs `pytest` and the package with all dependencies [.github/workflows/linux-test.yml:26-27]()
3. **Environment Variables**: Sets `SUMO_HOME="/usr/share/sumo"` and `LIBSUMO_AS_TRACI=1` [.github/workflows/linux-test.yml:30-31]()

### Required Test Suites

Contributors must ensure all tests pass:

- **PettingZoo Tests**: `pytest ./tests/pz_test.py` [.github/workflows/linux-test.yml:32]()
- **Gymnasium Tests**: `pytest ./tests/gym_test.py` [.github/workflows/linux-test.yml:33]()

## CI/CD Pipeline Architecture

The automated pipeline ensures code quality and enables seamless releases through multiple integrated workflows.

### Pipeline Components

```mermaid
graph TD
    subgraph "Trigger Events"
        A["Push to main"]
        B["Pull Request"]
        C["Release Published"]
    end
    
    subgraph "Quality Gates"
        D["pre-commit-checks"]
        E["linux-test-matrix"]
        F["build-wheels"]
    end
    
    subgraph "Test Matrix"
        G["Python 3.9"]
        H["Python 3.10"]
        I["Python 3.11"]
        J["Python 3.12"]
    end
    
    subgraph "Build Process"
        K["pyproject-build"]
        L["upload-artifact"]
        M["store-wheels"]
    end
    
    subgraph "Release Process"
        N["download-artifact"]
        O["gh-action-pypi-publish"]
        P["PyPI Distribution"]
    end
    
    A --> D
    A --> E
    A --> F
    B --> D
    B --> E
    C --> F
    
    D --> G
    D --> H
    D --> I
    D --> J
    
    E --> G
    E --> H
    E --> I
    E --> J
    
    F --> K
    K --> L
    L --> M
    
    C --> N
    N --> O
    O --> P
```

Sources: [.github/workflows/build-publish.yml:7-49](), [.github/workflows/linux-test.yml:1-34](), [.github/workflows/pre-commit.yml:4-19]()

### Build and Release Process

The build process uses modern Python packaging standards:

1. **Build Tool**: Uses `pipx install build` and `pyproject-build` [.github/workflows/build-publish.yml:27-29]()
2. **Artifact Storage**: Stores wheels and source distributions [.github/workflows/build-publish.yml:30-33]()
3. **Conditional Publishing**: Only publishes on release events [.github/workflows/build-publish.yml:39]()
4. **PyPI Authentication**: Uses secure token `PYPI_API_SUMO_RL` [.github/workflows/build-publish.yml:49]()

## Citation and Publications

When contributing new features or using SUMO-RL in research, please cite the repository using the provided BibTeX:

```bibtex
@misc{AlegreSUMORL,
    author = {Lucas N. Alegre},
    title = {{SUMO-RL}},
    year = {2019},
    publisher = {GitHub},
    journal = {GitHub repository},
    howpublished = {\url{https://github.com/LucasAlegre/sumo-rl}},
}
```
Sources: [CITATION.bib:1-8](), [docs/examples/citation.md:6-11]()

The documentation also maintains a list of publications that have utilized SUMO-RL [docs/examples/publications.md:6-11]().

## Pull Request Guidelines

### Before Submitting

1. **Fork the Repository**: Create your own fork of the repository.
2. **Create Feature Branch**: Use descriptive branch names.
3. **Local Testing**: Ensure all tests pass locally.
4. **Pre-commit Compliance**: Run `pre-commit run --all-files` before pushing [.pre-commit-config.yaml:1-70]().

### Review Process

1. **Automated Checks**: All CI/CD pipelines (pre-commit, linux-tests) must pass.
2. **Code Review**: Maintainer review and approval required.
3. **Final Validation**: Ensure the contribution adheres to the MIT license terms.

## License and Legal

The project is released under the MIT License [LICENSE:1-22](). Contributors agree that their contributions will be licensed under the same terms. The copyright is held by Lucas Alegre [LICENSE:3]().

### License Entity Mapping

```mermaid
graph LR
    subgraph "Legal Framework"
        LICENSE["LICENSE file"]
        MIT["MIT License"]
    end

    subgraph "Permissions"
        P1["Free of charge"]
        P2["Modify/Sell/Distribute"]
    end

    subgraph "Requirements"
        R1["Include Copyright Notice"]
        R2["Include Permission Notice"]
    end

    LICENSE --- MIT
    MIT --> P1
    MIT --> P2
    MIT --> R1
    MIT --> R2
```

Sources: [LICENSE:1-22]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/mdp/action.md](docs/mdp/action.md)
- [docs/mdp/observation.md](docs/mdp/observation.md)
- [docs/mdp/reward.md](docs/mdp/reward.md)
- [sumo_rl/environment/env.py](sumo_rl/environment/env.py)
- [sumo_rl/environment/traffic_signal.py](sumo_rl/environment/traffic_signal.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout the SUMO-RL framework. It serves as a reference for onboarding engineers to understand how traffic engineering concepts map to reinforcement learning entities in the code.

## Core Concepts & Jargon

### TraCI (Traffic Control Interface)
The protocol and API used to retrieve information from and control the SUMO simulation online.
*   **Implementation**: SUMO-RL uses the `traci` library to communicate with the SUMO binary [sumo_rl/environment/env.py:18]().
*   **LIBSUMO**: A faster alternative to TraCI that links directly against SUMO's C++ libraries. It is enabled via the `LIBSUMO_AS_TRACI` environment variable [sumo_rl/environment/env.py:37-38]().

### Traffic Signal (TS)
A controller for an intersection. In SUMO-RL, each traffic signal is typically treated as an independent RL agent in multi-agent settings.
*   **Class**: `TrafficSignal` [sumo_rl/environment/traffic_signal.py:17]().
*   **Responsibilities**: Managing phase transitions, calculating rewards, and generating observations for its specific intersection [sumo_rl/environment/traffic_signal.py:18-25]().

### Delta Time (`delta_time`)
The simulation time (in seconds) between two consecutive actions taken by an RL agent.
*   **Logic**: During this interval, the simulation may run multiple steps, but the traffic signal state remains fixed (after any necessary yellow transitions) [sumo_rl/environment/env.py:69](), [sumo_rl/environment/traffic_signal.py:79]().

### Yellow Phase Transition
A safety mechanism where a "yellow" state is automatically inserted when the agent chooses a green phase different from the current one.
*   **Logic**: Managed via `yellow_dict` which maps `(from_phase, to_phase)` tuples to specific yellow phase indices [sumo_rl/environment/traffic_signal.py:135-154]().
*   **Constraint**: `delta_time` must be greater than `yellow_time` [sumo_rl/environment/env.py:138]().

### Waiting Time Memory
The duration (in seconds) that SUMO remembers a vehicle's accumulated waiting time.
*   **Usage**: Used to calculate delay-based rewards. If a vehicle is stationary for longer than this memory, its waiting time is reset in the simulation's internal tracking [sumo_rl/environment/env.py:67]().

---

## Domain to Code Mapping

The following diagrams illustrate how physical traffic concepts and reinforcement learning mathematical constructs are represented as specific classes and attributes within the SUMO-RL codebase.

### Simulation Control Flow
This diagram shows how the high-level simulation concepts map to the `SumoEnvironment` and `TrafficSignal` classes.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Traffic Intersection"]
        B["Control Frequency"]
        C["Safety Transition"]
        D["Vehicle Delay"]
    end

    subgraph "Code Entity Space"
        A --- E["TrafficSignal class"]
        B --- F["delta_time attribute"]
        C --- G["yellow_dict mapping"]
        D --- H["waiting_time_memory"]
    end

    E --> I["sumo_rl/environment/traffic_signal.py"]
    F --> J["sumo_rl/environment/env.py"]
    G --> I
    H --> J
```
**Sources**: [sumo_rl/environment/env.py:67-70](), [sumo_rl/environment/traffic_signal.py:17-154]()

### MDP Mapping
This diagram bridges the Reinforcement Learning Markov Decision Process (MDP) components to their implementation logic.

```mermaid
graph LR
    subgraph "MDP Concepts"
        State["State (S)"]
        Action["Action (A)"]
        Reward["Reward (R)"]
    end

    subgraph "Code Entities"
        State --> ObsFn["ObservationFunction.compute()"]
        Action --> SetPhase["TrafficSignal.set_next_phase()"]
        Reward --> RewFn["TrafficSignal._get_reward_fn_from_string()"]
    end

    ObsFn --- DefaultObs["DefaultObservationFunction"]
    RewFn --- DiffWait["'diff-waiting-time'"]
```
**Sources**: [sumo_rl/environment/traffic_signal.py:106-126](), [sumo_rl/environment/observations.py:33](), [README.md:109-115]()

---

## Terminology Table

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **`ts_id`** | The unique string identifier for a traffic light defined in the SUMO `.net.xml` file. | [sumo_rl/environment/traffic_signal.py:77]() |
| **`phase_one_hot`** | A vector representation of the current green phase where only the active phase's index is 1. | [sumo_rl/environment/traffic_signal.py:31]() |
| **`min_green`** | The minimum duration a green phase must last before the agent is allowed to switch to another phase. | [sumo_rl/environment/env.py:71]() |
| **`lane_density`** | Number of vehicles in a lane divided by the lane's total capacity. | [sumo_rl/environment/traffic_signal.py:33]() |
| **`lane_queue`** | Number of vehicles with speed < 0.1 m/s divided by lane capacity. | [sumo_rl/environment/traffic_signal.py:34]() |
| **`diff-waiting-time`** | The default reward: the change in total waiting time between two steps. | [sumo_rl/environment/traffic_signal.py:42]() |
| **`AEC`** | Actor-Environment-Cycle; the PettingZoo API for sequential agent steps. | [sumo_rl/environment/env.py:20-45]() |
| **`Parallel`** | The PettingZoo API for simultaneous agent steps. | [sumo_rl/environment/env.py:48]() |

**Sources**: [sumo_rl/environment/env.py:51-123](), [sumo_rl/environment/traffic_signal.py:17-118](), [README.md:75-82]()