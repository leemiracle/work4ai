<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 4 Observation System · fetched 2026-12-07 -->

# Observation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bsk_rl/act/actions.py](src/bsk_rl/act/actions.py)
- [src/bsk_rl/obs/observations.py](src/bsk_rl/obs/observations.py)
- [tests/integration/test_int_gym_env.py](tests/integration/test_int_gym_env.py)
- [tests/unittest/obs/test_observations.py](tests/unittest/obs/test_observations.py)
- [tests/unittest/sats/test_access_satellite.py](tests/unittest/sats/test_access_satellite.py)

</details>



## Purpose and Scope

The observation system provides a modular, composable framework for defining what state information is visible to reinforcement learning agents. The system aggregates multiple observation components into a unified observation space that conforms to Gymnasium standards. This page documents the `ObservationBuilder` aggregator class and the individual `Observation` components that can be composed together.

For information about how observations are used within satellite agents, see [Satellite Base Class](#3.1). For details on action handling (the inverse of observations), see [Action System](#5).

**Sources:** [src/bsk_rl/obs/observations.py:1-20]()

---

## Architecture Overview

The observation system follows a **builder pattern** where an `ObservationBuilder` aggregates multiple `Observation` components specified in a satellite's `observation_spec` list. Each component queries different aspects of the simulation state and returns its portion of the observation.

### System Structure

```mermaid
graph TB
    SAT["Satellite"]
    SPEC["observation_spec<br/>[list of Observation instances]"]
    BUILDER["ObservationBuilder"]
    
    subgraph "Observation Components"
        SAT_PROPS["SatProperties<br/>Query dynamics/FSW state"]
        TIME_OBS["Time<br/>Simulation time"]
        OPP_OBS["OpportunityProperties<br/>Access windows"]
        ECLIPSE["Eclipse<br/>Eclipse timing"]
        RESOURCE["ResourceRewardWeight<br/>Reward weights"]
    end
    
    subgraph "Output Formats"
        OBS_DICT["obs_dict()<br/>Human-readable dict"]
        OBS_NDARRAY["obs_ndarray()<br/>Flat numpy array"]
        OBS_LIST["obs_list()<br/>Python list"]
    end
    
    OBS_SPACE["observation_space<br/>gym.spaces.Space"]
    OBS_OUTPUT["Final Observation<br/>Returned to agent"]
    
    SAT --> SPEC
    SPEC --> BUILDER
    
    BUILDER --> SAT_PROPS
    BUILDER --> TIME_OBS
    BUILDER --> OPP_OBS
    BUILDER --> ECLIPSE
    BUILDER --> RESOURCE
    
    SAT_PROPS --> OBS_DICT
    TIME_OBS --> OBS_DICT
    OPP_OBS --> OBS_DICT
    ECLIPSE --> OBS_DICT
    RESOURCE --> OBS_DICT
    
    OBS_DICT --> OBS_NDARRAY
    OBS_DICT --> OBS_LIST
    
    OBS_DICT --> OBS_OUTPUT
    OBS_NDARRAY --> OBS_OUTPUT
    OBS_LIST --> OBS_OUTPUT
    
    OBS_OUTPUT --> OBS_SPACE
```

**Key Architectural Principles:**

| Principle | Implementation |
|-----------|----------------|
| **Modularity** | Each `Observation` subclass is self-contained and can be added/removed independently |
| **Composition** | `ObservationBuilder` composes observations without knowing their internal logic |
| **Format Flexibility** | Same observation data can be returned as `dict`, `np.ndarray`, or `list` |
| **Caching** | Observations are cached per timestep to avoid redundant computation |
| **Lifecycle Management** | Four-phase reset process ensures proper initialization order |

**Sources:** [src/bsk_rl/obs/observations.py:51-158](), [tests/unittest/obs/test_observations.py:11-104]()

---

## ObservationBuilder

The `ObservationBuilder` class aggregates individual `Observation` components into a unified observation for the RL agent. It is instantiated automatically by the satellite during initialization.

### Initialization and Lifecycle

```mermaid
sequenceDiagram
    participant Sat as Satellite
    participant Builder as ObservationBuilder
    participant Obs1 as Observation 1
    participant Obs2 as Observation 2
    participant Sim as Simulator
    
    Note over Sat,Sim: Initialization
    Sat->>Builder: __init__(satellite, obs_type, dtype)
    Builder->>Builder: Copy observation_spec from satellite
    Builder->>Obs1: link_satellite(satellite)
    Builder->>Obs2: link_satellite(satellite)
    
    Note over Sat,Sim: Reset Phase 1-3
    Sat->>Builder: reset_overwrite_previous()
    Sat->>Builder: reset_pre_sim_init()
    Sat->>Builder: reset_during_sim_init()
    
    Note over Sat,Sim: Reset Phase 4 (Post-Sim)
    Sat->>Builder: reset_post_sim_init()
    Builder->>Obs1: link_simulator(simulator)
    Builder->>Obs2: link_simulator(simulator)
    Builder->>Obs1: reset_post_sim_init()
    Builder->>Obs2: reset_post_sim_init()
    
    Note over Sat,Sim: Observation Retrieval
    loop Each Step
        Sat->>Builder: get_obs()
        Builder->>Builder: Check cache validity
        alt Cache Invalid
            Builder->>Obs1: get_obs()
            Builder->>Obs2: get_obs()
            Builder->>Builder: Build obs_dict_cache
        end
        Builder-->>Sat: Formatted observation
    end
```

### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `satellite` | `Satellite` | Required | The satellite to observe |
| `obs_type` | `type` | `np.ndarray` | Output format: `np.ndarray`, `dict`, or `list` |
| `dtype` | `np.dtype` | `np.float64` | Data type for numpy arrays |

**Sources:** [src/bsk_rl/obs/observations.py:52-81]()

### Observation Caching

The `ObservationBuilder` implements a caching mechanism to avoid redundant computation when multiple calls to `get_obs()` occur within the same simulation timestep:

```mermaid
graph LR
    GET_OBS["get_obs() called"]
    CHECK["Check cache validity<br/>obs_cache_time == sim_time?"]
    CACHED["Return cached<br/>obs_dict_cache"]
    COMPUTE["Compute observations"]
    UPDATE_CACHE["Update obs_dict_cache<br/>obs_cache_time = sim_time"]
    RETURN["Return formatted<br/>observation"]
    
    GET_OBS --> CHECK
    CHECK -->|"Yes"| CACHED
    CHECK -->|"No"| COMPUTE
    COMPUTE --> UPDATE_CACHE
    UPDATE_CACHE --> RETURN
    CACHED --> RETURN
```

The cache is stored in `obs_dict_cache` and is invalidated when `simulator.sim_time` changes. This ensures that observation components are only queried once per timestep, even if multiple systems request observations.

**Sources:** [src/bsk_rl/obs/observations.py:105-121](), [tests/unittest/obs/test_observations.py:57-65]()

### Output Format Conversion

The builder provides three output formats, all derived from the same underlying `obs_dict()`:

| Method | Return Type | Description | Use Case |
|--------|-------------|-------------|----------|
| `obs_dict()` | `dict[str, Any]` | Nested dictionary with named keys | Human-readable debugging |
| `obs_ndarray()` | `np.ndarray` | Flattened vector | Standard RL training |
| `obs_list()` | `list` | Python list | Compatibility with some frameworks |

The `obs_type` parameter determines which format is returned by `get_obs()`. The `observation_space` property automatically generates a Gymnasium space matching the selected format.

**Sources:** [src/bsk_rl/obs/observations.py:105-152](), [tests/unittest/obs/test_observations.py:41-51]()

### Observation Space Generation

The `observation_space` property uses the helper function `nested_obs_to_space()` to automatically construct a Gymnasium space from the observation structure:

```mermaid
graph TB
    OBS["Observation Value"]
    CHECK_TYPE["Check Type"]
    
    DICT_SPACE["spaces.Dict<br/>Recursive construction"]
    LIST_SPACE["spaces.Box<br/>shape=(len,)"]
    SCALAR_SPACE["spaces.Box<br/>shape=(1,)"]
    ARRAY_SPACE["spaces.Box<br/>shape=obs.shape"]
    
    OBS --> CHECK_TYPE
    CHECK_TYPE -->|"dict"| DICT_SPACE
    CHECK_TYPE -->|"list"| LIST_SPACE
    CHECK_TYPE -->|"float/int"| SCALAR_SPACE
    CHECK_TYPE -->|"np.ndarray"| ARRAY_SPACE
```

All `spaces.Box` instances have bounds `[-1e16, 1e16]` and use the `dtype` specified in the builder constructor.

**Sources:** [src/bsk_rl/obs/observations.py:22-49](), [tests/unittest/obs/test_observations.py:67-103]()

---

## Observation Base Class

The `Observation` abstract base class defines the interface that all observation components must implement.

### Class Interface

```mermaid
classDiagram
    class Observation {
        <<abstract>>
        +str name
        +Satellite satellite
        +Simulator simulator
        +__init__(name: str)
        +link_satellite(satellite: Satellite)
        +link_simulator(simulator: Simulator)
        +reset_overwrite_previous()
        +reset_pre_sim_init()
        +reset_during_sim_init()
        +reset_post_sim_init()
        +get_obs()* Any
    }
    
    class Resetable {
        <<interface>>
        +reset_overwrite_previous()
        +reset_pre_sim_init()
        +reset_during_sim_init()
        +reset_post_sim_init()
    }
    
    Observation ..|> Resetable
    
    class SatProperties
    class Time
    class OpportunityProperties
    class Eclipse
    class ResourceRewardWeight
    
    SatProperties --|> Observation
    Time --|> Observation
    OpportunityProperties --|> Observation
    Eclipse --|> Observation
    ResourceRewardWeight --|> Observation
```

### Lifecycle Methods

The `Observation` base class inherits from `Resetable`, providing four reset phases that align with the environment's reset lifecycle:

| Phase | Method | Purpose | Typical Use |
|-------|--------|---------|-------------|
| 1 | `reset_overwrite_previous()` | Clear state from previous episode | Initialize accumulators |
| 2 | `reset_pre_sim_init()` | Setup before simulator creation | Configure parameters |
| 3 | `reset_during_sim_init()` | During simulator initialization | Add Basilisk modules |
| 4 | `reset_post_sim_init()` | After simulator is ready | Auto-detect properties, link simulator |

Most observation components only implement `reset_post_sim_init()` for initialization logic.

**Sources:** [src/bsk_rl/obs/observations.py:160-196]()

---

## Built-in Observation Types

The observation system provides five built-in observation component types that cover common use cases.

### SatProperties

The `SatProperties` observation queries arbitrary properties from the satellite's `dynamics` and `fsw` models. This is the most flexible observation type.

#### Configuration Specification

Each property is specified as a dictionary with the following keys:

| Key | Required | Description |
|-----|----------|-------------|
| `prop` | Yes | Property name in `dynamics` or `fsw` |
| `module` | Optional | Module containing property: `"dynamics"` or `"fsw"`. Auto-detected if omitted |
| `norm` | Optional | Normalization factor. Defaults to `1.0` |
| `name` | Optional | Output name. Defaults to `prop` (+ `"_normd"` if normalized) |
| `fn` | Optional | Custom function taking satellite as argument. Overrides `prop` |

#### Example Usage Pattern

```python
# From actual usage in codebase
SatProperties(
    dict(prop="r_BN_P", module="dynamics", norm=REQ_EARTH * 1e3),
    dict(prop="v_BN_P", module="dynamics", norm=7616.5, name="velocity"),
    dict(prop="storedCharge_Init", module="dynamics", norm=80.0),
    name="sat_props"
)
```

This creates an observation with three components:
- `r_BN_P_normd`: Position normalized by Earth radius
- `velocity`: Velocity normalized by typical orbital speed
- `storedCharge_Init_normd`: Battery charge normalized by capacity

#### Property Auto-Detection

If `module` is not specified, `SatProperties` automatically searches both `dynamics` and `fsw` during `reset_post_sim_init()` to locate the property.

**Sources:** [src/bsk_rl/obs/observations.py:199-275](), [tests/unittest/obs/test_observations.py:106-136]()

---

### Time

The `Time` observation includes simulation time in the observation. It can return either elapsed time or time remaining.

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `norm` | `float` or `None` | `None` | Normalization factor. If `None`, uses `simulator.time_limit` |
| `name` | `str` | `"time"` | Observation name |
| `observe_time_remaining` | `bool` | `False` | If `True`, return `(time_limit - sim_time) / norm` |

#### Output Calculation

```mermaid
graph LR
    SIM_TIME["simulator.sim_time"]
    TIME_LIMIT["simulator.time_limit"]
    NORM["normalization<br/>(time_limit if None)"]
    
    CHECK["observe_time_remaining?"]
    ELAPSED["sim_time / norm"]
    REMAINING["(time_limit - sim_time) / norm"]
    
    OUTPUT["float observation"]
    
    SIM_TIME --> CHECK
    TIME_LIMIT --> CHECK
    NORM --> CHECK
    
    CHECK -->|"False"| ELAPSED
    CHECK -->|"True"| REMAINING
    
    ELAPSED --> OUTPUT
    REMAINING --> OUTPUT
```

**Sources:** [src/bsk_rl/obs/observations.py:278-309](), [tests/unittest/obs/test_observations.py:139-156]()

---

### OpportunityProperties

The `OpportunityProperties` observation provides information about upcoming access opportunities (targets, ground stations, etc.). This is essential for agents that need to plan ahead based on orbital geometry.

#### Configuration Structure

Similar to `SatProperties`, each property is a dictionary:

| Key | Required | Description |
|-----|----------|-------------|
| `prop` | Conditional | Property name from preset functions. Required if `fn` not provided |
| `fn` | Conditional | Custom function `fn(satellite, opportunity)`. Required if `prop` not provided |
| `norm` | Optional | Normalization factor. Defaults to `1.0` |
| `name` | Optional | Output name. Auto-generated if omitted |

#### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `*target_properties` | `dict[str, Any]` | Variable number of property specifications |
| `n_ahead_observe` | `int` | Number of upcoming opportunities to include |
| `type` | `str` | Opportunity type to filter: `"target"`, `"ground_station"`, etc. |
| `name` | `str` or `None` | Observation name. Defaults to `type` |

#### Preset Property Functions

The `_fn_map` dictionary defines preset functions for common properties:

| Property | Function | Description |
|----------|----------|-------------|
| `priority` | `lambda sat, opp: opp["object"].priority` | Target priority value |
| `r_LP_P` | `lambda sat, opp: opp["r_LP_P"]` | Location in planet-fixed frame |
| `r_LB_H` | `_r_LB_H` | Location in Hill frame relative to satellite |
| `opportunity_open` | Time calculation | Seconds until window opens |
| `opportunity_mid` | Time calculation | Seconds until window midpoint |
| `opportunity_close` | Time calculation | Seconds until window closes |
| `target_angle` | `_target_angle` | Angle between target and instrument pointing |
| `target_angle_rate` | `_target_angle_rate` | Angular rate difference for tracking |

#### Output Structure

The observation is a nested dictionary where each opportunity gets an indexed key:

```python
# Example output for n_ahead_observe=2
{
    "target_0": {"priority_normd": 0.5, "opportunity_open": 120.0},
    "target_1": {"priority_normd": 0.3, "opportunity_open": 450.0}
}
```

If fewer than `n_ahead_observe` opportunities are available, the result is padded with dummy opportunities.

**Sources:** [src/bsk_rl/obs/observations.py:312-466](), [tests/unittest/obs/test_observations.py:159-214]()

---

### Eclipse

The `Eclipse` observation provides the timing of the next eclipse entry and exit. This is useful for power management and planning.

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `norm` | `float` | `1.0` | Normalization factor for time values |
| `name` | `str` | `"eclipse"` | Observation name |

#### Output Format

Returns a list of two floats:
```python
[
    (eclipse_start - sim_time) / norm,  # Time until eclipse entry
    (eclipse_end - sim_time) / norm     # Time until eclipse exit
]
```

The observation queries the satellite's `trajectory.next_eclipse()` method to determine eclipse timing.

**Sources:** [src/bsk_rl/obs/observations.py:469-491](), [tests/unittest/obs/test_observations.py:217-223]()

---

### ResourceRewardWeight

The `ResourceRewardWeight` observation exposes the current weight vector from any `ResourceReward` components in the environment. This enables agents to adapt behavior based on dynamic reward weights.

#### Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `name` | `str` | `"resource_reward_weight"` | Observation name |
| `norm` | `float` or `np.ndarray` | `1.0` | Normalization factor(s) |

#### Integration with Rewards

The observation maintains a `weight_vector` list that is populated by `ResourceReward` instances during their reward calculation. The integration pattern is:

1. `ResourceRewardWeight.reset_overwrite_previous()` initializes empty `weight_vector`
2. `ResourceReward` instances append their current weight to this vector
3. Agent queries observation to see current weighting

This enables the agent to observe how the reward function is currently prioritizing different objectives.

**Sources:** [src/bsk_rl/obs/observations.py:494-516](), [tests/unittest/obs/test_observations.py:226-231]()

---

## Integration with Satellites

Observations are integrated into satellites through the `observation_spec` class attribute and the `ObservationBuilder` instance.

### Satellite Integration Pattern

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Sat as Satellite
    participant Builder as ObservationBuilder
    participant Spec as observation_spec
    
    Note over Env,Spec: Satellite Definition
    Env->>Sat: Create satellite instance
    Sat->>Sat: observation_spec defined as class attribute
    
    Note over Env,Spec: Builder Creation
    Sat->>Builder: __init__(satellite, obs_type, dtype)
    Builder->>Spec: deepcopy(satellite.observation_spec)
    
    loop For each Observation in spec
        Builder->>Spec: link_satellite(satellite)
    end
    
    Note over Env,Spec: Environment Reset
    Env->>Sat: reset() [4 phases]
    Sat->>Builder: reset_*() [4 phases]
    Builder->>Spec: reset_*() [4 phases]
    
    Note over Env,Spec: Step Execution
    loop Each Step
        Env->>Sat: Request observation
        Sat->>Builder: get_obs()
        Builder->>Spec: get_obs() for each component
        Builder-->>Sat: Aggregated observation
        Sat-->>Env: observation
    end
```

### Example Satellite Definition

```python
# Pattern shown in integration tests
class CustomSatellite(ImagingSatellite):
    observation_spec = [
        obs.SatProperties(
            dict(prop="r_BN_P", norm=REQ_EARTH * 1e3),
            dict(prop="storedCharge_Init", norm=80.0),
        ),
        obs.Time(),
        obs.OpportunityProperties(
            dict(prop="priority"),
            dict(prop="opportunity_open", norm=5700.0),
            n_ahead_observe=10,
            type="target",
        ),
    ]
    # ... action_spec and other definitions
```

The `observation_spec` is a class attribute that lists the observation components to include. During satellite initialization, this spec is deep-copied and linked to the satellite instance.

**Sources:** [src/bsk_rl/obs/observations.py:70-81](), [tests/integration/test_int_gym_env.py:10-12]()

---

## Creating Custom Observations

Custom observation components can be created by subclassing `Observation` and implementing the required methods.

### Minimal Implementation

The only required method is `get_obs()`:

```python
class CustomObservation(Observation):
    def __init__(self, param1, param2, name="custom"):
        super().__init__(name=name)
        self.param1 = param1
        self.param2 = param2
    
    def get_obs(self):
        # Return any structure: dict, list, ndarray, float, etc.
        return {
            "computed_value": some_computation(self.satellite, self.param1),
            "state_query": self.satellite.dynamics.some_property / self.param2,
        }
```

### Access to Simulation State

Custom observations have access to:

| Attribute | Type | Description |
|-----------|------|-------------|
| `self.satellite` | `Satellite` | The parent satellite instance |
| `self.simulator` | `Simulator` | The Basilisk simulator (after `reset_post_sim_init()`) |
| `self.name` | `str` | Observation component name |

Through these references, observations can query:
- `satellite.dynamics.*` - Physics state (position, velocity, attitude, etc.)
- `satellite.fsw.*` - Flight software state (pointing mode, actuator commands, etc.)
- `satellite.opportunities` - Calculated access windows
- `simulator.sim_time` - Current simulation time
- `simulator.world.*` - Environment model (gravity, atmosphere, etc.)

### Initialization Hooks

Override lifecycle methods for complex initialization:

```python
class AdvancedObservation(Observation):
    def reset_post_sim_init(self):
        # Called after simulator is ready
        # Auto-detect properties, calculate reference values, etc.
        self.reference_position = self.satellite.dynamics.r_BN_P.copy()
        self.sim_start_time = self.simulator.sim_time
    
    def get_obs(self):
        # Use initialized values
        delta_position = self.satellite.dynamics.r_BN_P - self.reference_position
        elapsed_time = self.simulator.sim_time - self.sim_start_time
        return {"delta_position": delta_position, "elapsed_time": elapsed_time}
```

### Function-Based Properties

For simple observations, use the `fn` parameter in `SatProperties` instead of creating a new class:

```python
# Instead of subclassing Observation:
SatProperties(
    dict(
        fn=lambda sat: np.linalg.norm(sat.dynamics.r_BN_P),
        name="altitude",
        norm=REQ_EARTH * 1e3,
    )
)
```

This approach is preferred for simple single-value observations.

**Sources:** [src/bsk_rl/obs/observations.py:160-196](), [src/bsk_rl/obs/observations.py:199-275]()

---

## Summary

The observation system provides a modular framework for composing satellite observations from reusable components. Key characteristics:

- **Aggregation:** `ObservationBuilder` composes multiple `Observation` instances
- **Flexibility:** Supports dict, ndarray, and list output formats
- **Efficiency:** Automatic caching prevents redundant computation
- **Extensibility:** New observations can be added by subclassing `Observation`
- **Built-in Components:** Five standard types cover common use cases
- **Lifecycle Management:** Four-phase reset ensures proper initialization

The system integrates seamlessly with Gymnasium environments while providing access to the full state of the Basilisk simulation.

---

