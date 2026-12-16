<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/abstract.py](highway_env/envs/common/abstract.py)
- [highway_env/envs/parking_env.py](highway_env/envs/parking_env.py)
- [highway_env/road/lane.py](highway_env/road/lane.py)
- [highway_env/road/road.py](highway_env/road/road.py)
- [highway_env/vehicle/kinematics.py](highway_env/vehicle/kinematics.py)

</details>



The `highway-env` library is structured as a modular simulation framework built on top of the Gymnasium interface (`gym.Env`). Its architecture decouples the physical simulation—kinematics and road geometry—from the decision-making logic, observations, and action spaces, allowing for highly configurable autonomous driving benchmarks.

For detailed breakdowns of each subsystem, see the child pages:
- **[AbstractEnv and Simulation Lifecycle](#2.1)**
- **[Road Network and Lane Geometry](#2.2)**
- **[Vehicle Models and Dynamics](#2.3)**
- **[Vehicle Behaviors and Traffic Models](#2.4)**

---

### System Composition

The environment is composed of three primary layers that interact during every simulation step:

1.  **The Environment Layer (`AbstractEnv`)**: Manages the Gymnasium lifecycle, configuration dictionary validation, and high-level coordination between the road, vehicles, and the agent's interface (`highway_env/envs/common/abstract.py:40-90`()).
2.  **The Simulation Layer (`Road`, `RoadNetwork`, and `Vehicle`)**: Handles the physics of the world. The `Road` contains the graph-based `RoadNetwork` and a collection of `RoadObject` instances (`highway_env/road/road.py:21-50`(), `highway_env/vehicle/kinematics.py:14-20`()).
3.  **The Interface Layer (`ObservationType` and `ActionType`)**: Bridges the simulation state to the RL agent via factories (`highway_env/envs/common/abstract.py:156-164`()).

#### Entity Relationship and Code Mapping
The following diagram illustrates how core architectural concepts map directly to underlying code entities and file modules.

```mermaid
graph TD
    subgraph "Interface Space"
        AE["AbstractEnv <highway_env/envs/common/abstract.py>"]
        OBS["ObservationType <highway_env/envs/common/observation.py>"]
        ACT["ActionType <highway_env/envs/common/action.py>"]
    end

    subgraph "Simulation Space"
        R["Road <highway_env/road/road.py>"]
        RN["RoadNetwork <highway_env/road/road.py>"]
        V["Vehicle <highway_env/vehicle/kinematics.py>"]
        BV["IDMVehicle <highway_env/vehicle/behavior.py>"]
    end

    AE -->|contains| R
    AE -->|manages| OBS
    AE -->|manages| ACT
    R -->|holds| RN
    R -->|contains| V
    V <|-- BV
    OBS -->|queries| V
    OBS -->|queries| R
    ACT -->|controls| V
```
**Sources:** [highway_env/envs/common/abstract.py:40-164](), [highway_env/road/road.py:21-50](), [highway_env/vehicle/kinematics.py:14-20]()

---

### Simulation Lifecycle and Time Scales

The simulation operates on two distinct temporal frequencies defined in the environment configuration:
*   **Policy Frequency (`policy_frequency`)**: The rate at which the agent provides new actions (e.g., `1` Hz) [highway_env/envs/common/abstract.py:114-115]().
*   **Simulation Frequency (`simulation_frequency`)**: The rate at which underlying physics and vehicle controls are integrated (e.g., `15` Hz) [highway_env/envs/common/abstract.py:114-115]().

When `env.step(action)` is invoked, the environment executes internal sub-steps through `_simulate()` to bridge the frequency gap before computing rewards and termination flags [highway_env/envs/common/abstract.py:165-199]().

#### Step Execution Flow
```mermaid
sequenceDiagram
    participant Agent
    participant AE as "AbstractEnv <abstract.py>"
    participant AT as "ActionType <action.py>"
    participant V as "Vehicle <kinematics.py>"
    participant R as "Road <road.py>"

    Agent->>AE: "step(action)"
    AE->>AT: "act(action)"
    loop "simulation_frequency / policy_frequency times"
        AE->>AE: "_simulate()"
        AE->>R: "step(dt)"
        R->>V: "step(dt)"
        V->>V: "integrate_kinematics()"
    end
    AE->>AE: "_info(), _reward(), _is_terminated()"
    AE-->>Agent: "obs, reward, terminated, truncated, info"
```
**Sources:** [highway_env/envs/common/abstract.py:103-127](), [highway_env/vehicle/kinematics.py:132-156]()

For a deeper dive into the `reset`/`step`/`_simulate` loop, two-space definition, and rendering hooks, see **[AbstractEnv and Simulation Lifecycle](#2.1)**.

---

### Road Network and Lane Geometry

The environment world is structured around a `RoadNetwork`, which acts as a directed graph where nodes are intersections/junction points and edges contain lists of `AbstractLane` objects (`highway_env/road/road.py:21-41`(), `highway_env/road/lane.py:13-22`()).

*   **Lane Geometries**: Supports straight segments, circular arcs, sinusoidal paths, and splines (`StraightLane`, `CircularLane`, `SineLane`, `LinearSpline2D`) [highway_env/road/lane.py:9-198]().
*   **Coordinate Transformation**: Relies on Frenet coordinates (longitudinal `s` and lateral `r` offsets) computed relative to the central curve of lanes for efficient navigation and control [highway_env/road/lane.py:24-42]().

For detailed coverage of graph routing, neighbor detection, and collision handling, see **[Road Network and Lane Geometry](#2.2)**.

---

### Vehicle Models and Behaviors

Vehicles range from basic geometric obstacles to sophisticated physics-based and behavioral models:
1.  **Kinematic Model (`Vehicle`)**: Implements a modified bicycle model integrating steering and acceleration actions (`highway_env/vehicle/kinematics.py:14-20](), [highway_env/vehicle/kinematics.py:132-156`()).
2.  **Traffic Behavior Models (`IDMVehicle`, `MOBIL`)**: Simulates realistic human driving dynamics via the Intelligent Driver Model (IDM) and Minimizing Overall Braking Induced by Lane Changes (MOBIL) [highway_env/envs/common/abstract.py:19]().
3.  **Control and Dynamics Extensions**: Includes PID-controlled agents, discrete MDP target speeds, and dynamic bicycle models with Runge-Kutta integration (`BicycleVehicle`).

For details on vehicle kinematics and state variables, see **[Vehicle Models and Dynamics](#2.3)**. For traffic behaviors, see **[Vehicle Behaviors and Traffic Models](#2.4)**.

---

### Configuration System

The architecture is highly data-driven. Every environment instance accepts a `config` dictionary that overrides default parameters upon initialization [highway_env/envs/common/abstract.py:71-74]().

| Key | Default | Description |
| :--- | :--- | :--- |
| `observation` | `{"type": "Kinematics"}` | Configuration dict for the active observation type. |
| `action` | `{"type": "DiscreteMetaAction"}` | Configuration dict for the active action type. |
| `simulation_frequency` | `15` | Internal physics integration rate [Hz]. |
| `policy_frequency` | `1` | External agent decision rate [Hz]. |
| `other_vehicles_type` | `"highway_env.vehicle.behavior.IDMVehicle"` | Class path used to spawn NPC traffic. |
| `neighbour_vehicles_connected_lanes` | `False` | Enables connected-lane neighbour detection mixin. |

**Sources:** [highway_env/envs/common/abstract.py:104-127]()

---

