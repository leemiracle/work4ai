<!-- source: DeepWiki mcp.deepwiki.com · repo LucasAlegre/sumo-rl · page 8 Glossary · fetched 2026-11-13 -->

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