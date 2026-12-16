<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 3 Observations and Actions · fetched 2026-11-13 -->

# Observations and Actions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/action.py](highway_env/envs/common/action.py)
- [highway_env/envs/common/finite_mdp.py](highway_env/envs/common/finite_mdp.py)
- [highway_env/envs/common/observation.py](highway_env/envs/common/observation.py)
- [highway_env/vehicle/objects.py](highway_env/vehicle/objects.py)
- [tests/envs/test_observations.py](tests/envs/test_observations.py)

</details>



This section provides an overview of the pluggable observation and action systems in `highway-env`. These systems are designed to be modular, allowing users to swap the representation of the environment state and the vehicle control interface without modifying the underlying physics or road logic.

The behavior of these systems is governed by the `config` dictionary passed to the environment, which uses factory patterns to instantiate specific subclasses of `ObservationType` and `ActionType`.

### Pluggable Architecture

The environment interacts with the simulation through abstract interfaces. This decoupling ensures that a policy can be trained on high-level kinematic features and then tested on low-level occupancy grids or even raw pixels by simply changing the configuration.

#### System Overview: Observation and Action Flow
The following diagram illustrates how the `AbstractEnv` utilizes the `observation_type` and `action_type` objects to bridge the gap between the `Road` simulation and the RL Agent.

**Entity Relationship Diagram**
```mermaid
graph TD
    subgraph ["AbstractEnv Space"]
        [AbstractEnv] --> ["observation_type: ObservationType"]
        [AbstractEnv] --> ["action_type: ActionType"]
    end

    subgraph ["Observation Logic"]
        ["observation_type: ObservationType"] -- "queries" --> [Road]
        ["observation_type: ObservationType"] -- "tracks" --> [Vehicle]
        [ObservationType] -- "subclasses" --> [KinematicObservation]
        [ObservationType] -- "subclasses" --> [GrayscaleObservation]
    end

    subgraph ["Action Logic"]
        ["action_type: ActionType"] -- "commands" --> [Vehicle]
        [ActionType] -- "subclasses" --> [ContinuousAction]
        [ActionType] -- "subclasses" --> [DiscreteAction]
    end

    [Road] -- "contains" --> [Vehicle]
```
Sources: [highway_env/envs/common/observation.py:31-56](), [highway_env/envs/common/action.py:23-71]()

---

### Observation Systems

The observation system is responsible for transforming the internal state of the `Road` and its `Vehicle` objects into a format compatible with Gymnasium `spaces`. Every observation class inherits from `ObservationType` [highway_env/envs/common/observation.py:31]().

Key features of the observation system include:
*   **Observer Vehicle**: Observations are typically relative to an `observer_vehicle`. By default, this is the first controlled vehicle in the environment [highway_env/envs/common/observation.py:44-55]().
*   **Normalization and Clipping**: Many observations support automatic scaling of features like position and velocity [highway_env/envs/common/observation.py:176-177]().
*   **Coordinate Frames**: Observations can be configured to use absolute coordinates or coordinates relative to the ego-vehicle [highway_env/envs/common/observation.py:174]().

**Common Observation Types:**
| Class | Description |
| :--- | :--- |
| `KinematicObservation` | A matrix of nearby vehicles and features ($x, y, v_x, v_y$, etc.) [highway_env/envs/common/observation.py:163](). |
| `GrayscaleObservation` | Raw pixel output from the simulator viewer, stacked to capture temporal dynamics [highway_env/envs/common/observation.py:58](). |
| `OccupancyGridObservation` | A 2D grid representing the presence of vehicles around the ego-agent. |
| `TimeToCollisionObservation` | A grid representing the time-to-collision for different lane/speed combinations [highway_env/envs/common/observation.py:123](). |

For a full reference of all available observations and their configuration parameters, see **[Observation Types](#3.1)**.

Sources: [highway_env/envs/common/observation.py:31-188]()

---

### Action Systems

The action system defines how the RL agent's output is translated into vehicle control signals. This is managed by subclasses of `ActionType` [highway_env/envs/common/action.py:23]().

The system supports several levels of abstraction:
1.  **Low-Level Continuous Control**: Direct control over acceleration and steering angle via `ContinuousAction` [highway_env/envs/common/action.py:73]().
2.  **Low-Level Discrete Control**: Quantized versions of acceleration and steering via `DiscreteAction` [highway_env/envs/common/action.py:165]().
3.  **High-Level Meta-Actions**: Discrete commands that rely on `MDPVehicle` to handle the underlying steering and throttle loops [highway_env/vehicle/controller.py:12]().

**Action Implementation Mapping**
```mermaid
graph LR
    subgraph ["RL Agent Output"]
        [Discrete_Action]
        [Continuous_Action]
    end

    subgraph ["ActionType Entities"]
        [Discrete_Action] --> [DiscreteAction]
        [Continuous_Action] --> [ContinuousAction]
    end

    subgraph ["Vehicle Actuation"]
        [ContinuousAction] -- "direct control" --> [BicycleVehicle]
        [ContinuousAction] -- "direct control" --> [Vehicle]
    end
```
Sources: [highway_env/envs/common/action.py:73-195](), [highway_env/vehicle/controller.py:12](), [highway_env/vehicle/dynamics.py]()

**Key Configurations:**
*   **Dynamical vs. Kinematic**: The `dynamical` flag in `ContinuousAction` determines if the environment uses a `BicycleVehicle` (with tire slip and friction) or a standard `Vehicle` (kinematic bicycle model) [highway_env/envs/common/action.py:96]().
*   **Action Scaling**: The `utils.lmap` function is used to map the agent's $[-1, 1]$ output to physical ranges like `ACCELERATION_RANGE` [highway_env/envs/common/action.py:146]().

For details on action space quantization, meta-action logic, and multi-agent action handling, see **[Action Types](#3.2)**.

Sources: [highway_env/envs/common/action.py:23-195]()

---

### Finite MDP Conversion

The observation and action infrastructure also bridges into classical planning via `highway_env/envs/common/finite_mdp.py`, which computes Time-To-Collision (TTC) grids and converts the environment into a state/transition/reward matrix representation suitable for Value Iteration and finite MDP solvers [highway_env/envs/common/finite_mdp.py:17-102]().

For a detailed walkthrough of TTC grid computation, transition models, and `to_finite_mdp()` integration, see **[Finite MDP Conversion](#3.3)**.

Sources: [highway_env/envs/common/finite_mdp.py:17-102]()

---

### Configuration via the Config Dict

Both systems are instantiated via factory methods based on the environment's `config`. A typical configuration might look like this:

```python
config = {
    "observation": {
        "type": "Kinematic",
        "vehicles_count": 5,
        "features": ["presence", "x", "y", "vx", "vy"],
        "normalize": True
    },
    "action": {
        "type": "DiscreteMetaAction",
        "target_speeds": [0, 10, 20, 30]
    }
}
```
Sources: [highway_env/envs/common/observation.py:31-188](), [highway_env/envs/common/action.py:23-195]()

---

