<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 5 Action System · fetched 2026-12-07 -->

# Action System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bsk_rl/act/__init__.py](src/bsk_rl/act/__init__.py)
- [src/bsk_rl/act/actions.py](src/bsk_rl/act/actions.py)
- [src/bsk_rl/act/continuous_actions.py](src/bsk_rl/act/continuous_actions.py)
- [src/bsk_rl/obs/observations.py](src/bsk_rl/obs/observations.py)
- [tests/integration/act/test_int_actions_continuous.py](tests/integration/act/test_int_actions_continuous.py)
- [tests/integration/test_int_gym_env.py](tests/integration/test_int_gym_env.py)
- [tests/integration/test_int_rso_env.py](tests/integration/test_int_rso_env.py)
- [tests/unittest/act/test_actions.py](tests/unittest/act/test_actions.py)
- [tests/unittest/obs/test_observations.py](tests/unittest/obs/test_observations.py)
- [tests/unittest/sats/test_access_satellite.py](tests/unittest/sats/test_access_satellite.py)

</details>



## Purpose and Scope

The Action System defines how RL agents control satellites through a modular, composable architecture. Actions translate high-level agent decisions into satellite flight software (FSW) commands and dynamics changes. This page covers the overall action system architecture, the `Action` and `ActionBuilder` base classes, and how actions integrate with satellite agents. For details on specific action types, see [Discrete Actions](#5.1) and [Continuous Actions](#5.2). For implementing custom actions, see [Creating Custom Actions](#5.3).

**Sources:** [src/bsk_rl/act/__init__.py:1-94](), [src/bsk_rl/act/actions.py:1-127]()

---

## System Architecture

The Action System follows a builder pattern where satellites define an `action_spec` list, and an `ActionBuilder` processes agent actions into satellite commands.

```mermaid
graph TB
    subgraph "Satellite Configuration"
        SAT["Satellite<br/>(e.g., ImagingSatellite)"]
        SPEC["action_spec: list[Action]<br/>[Image, Charge, Desat, ...]"]
    end
    
    subgraph "Action Builder Layer"
        SELECT["select_action_builder()<br/>Determine Builder Type"]
        BUILDER["ActionBuilder<br/>(DiscreteActionBuilder or<br/>ContinuousActionBuilder)"]
        SPACE["action_space<br/>(spaces.Discrete or spaces.Box)"]
    end
    
    subgraph "Action Execution"
        SET["set_action(action)<br/>Dispatch to Action"]
        ACTION["Action.set_action()<br/>Execute Command"]
    end
    
    subgraph "Satellite State Modification"
        FSW["FSWModel<br/>Flight Software State"]
        DYN["DynamicsModel<br/>Physics State"]
    end
    
    SAT --> SPEC
    SPEC --> SELECT
    SELECT --> BUILDER
    BUILDER --> SPACE
    BUILDER --> SET
    SET --> ACTION
    ACTION --> FSW
    ACTION --> DYN
    
    SPEC -.contains.-> ACTION
```

**Diagram: Action System Architecture**

The system operates in three layers:

1. **Satellite Configuration**: Each `Satellite` subclass defines an `action_spec` containing `Action` objects
2. **Action Builder Layer**: The `ActionBuilder` aggregates actions into a gymnasium-compatible action space
3. **Action Execution**: When `set_action` is called, the builder dispatches to the appropriate `Action`, which modifies satellite state

**Sources:** [src/bsk_rl/act/actions.py:16-30](), [src/bsk_rl/act/actions.py:32-84]()

---

## Base Classes

### ActionBuilder

The `ActionBuilder` is an abstract base class that manages a satellite's action specification and converts it into a gymnasium action space.

| Method | Description |
|--------|-------------|
| `__init__(satellite)` | Copies and links the satellite's `action_spec` |
| `action_space` | Returns the gymnasium `spaces.Space` for actions (abstract) |
| `action_description` | Returns human-readable description of action space (abstract) |
| `set_action(action)` | Processes an agent action and dispatches to appropriate `Action` (abstract) |
| `reset_*` | Four-phase reset lifecycle matching satellite lifecycle |

The builder is instantiated by `select_action_builder()` [src/bsk_rl/act/actions.py:16-30](), which examines the `builder_type` attribute of actions in the `action_spec` to determine whether to use `DiscreteActionBuilder` or `ContinuousActionBuilder`.

**Sources:** [src/bsk_rl/act/actions.py:32-84]()

### Action

The `Action` base class defines individual action components that can be added to a satellite's `action_spec`.

| Attribute/Method | Description |
|------------------|-------------|
| `builder_type` | Class attribute specifying which `ActionBuilder` to use |
| `name` | String identifier for the action |
| `satellite` | Reference to the parent satellite (linked during initialization) |
| `simulator` | Reference to the simulator (linked during reset) |
| `link_satellite(satellite)` | Connects action to satellite |
| `link_simulator(simulator)` | Connects action to simulator |
| `set_action(action)` | Execute the action (abstract) |

**Sources:** [src/bsk_rl/act/actions.py:86-123]()

---

## Action Specification

Actions are configured by setting the `action_spec` class attribute on a `Satellite` subclass:

```python
class MyActionSatellite(ImagingSatellite):
    action_spec = [
        Charge(duration=60.0),
        Desat(duration=30.0),
        Downlink(duration=60.0),
        Image(n_ahead_image=10),
    ]
```

All actions in an `action_spec` must be of the same action type (all `DiscreteAction` or all `ContinuousAction`). Mixing action types is not supported.

```mermaid
graph LR
    subgraph "Satellite Class Definition"
        CLASS["class MyActionSatellite(Satellite)"]
        SPEC["action_spec = [...]"]
    end
    
    subgraph "Action Spec Contents"
        A1["Charge(duration=60.0)"]
        A2["Desat(duration=30.0)"]
        A3["Downlink(duration=60.0)"]
        A4["Image(n_ahead_image=10)"]
    end
    
    subgraph "Builder Selection"
        CHECK["All actions have same<br/>builder_type?"]
        DISCRETE["DiscreteActionBuilder"]
        CONTINUOUS["ContinuousActionBuilder"]
    end
    
    CLASS --> SPEC
    SPEC --> A1
    SPEC --> A2
    SPEC --> A3
    SPEC --> A4
    
    A1 --> CHECK
    A2 --> CHECK
    A3 --> CHECK
    A4 --> CHECK
    
    CHECK -->|"All DiscreteAction"| DISCRETE
    CHECK -->|"All ContinuousAction"| CONTINUOUS
```

**Diagram: Action Spec Configuration and Builder Selection**

**Sources:** [src/bsk_rl/act/__init__.py:4-15](), [src/bsk_rl/act/actions.py:16-30]()

---

## Action Lifecycle

Actions follow the same four-phase reset lifecycle as other satellite components:

```mermaid
sequenceDiagram
    participant Env as Environment
    participant Sat as Satellite
    participant Builder as ActionBuilder
    participant Act as Action Components
    
    Note over Env,Act: Reset Phase 1: Overwrite Previous
    Env->>Sat: reset_overwrite_previous()
    Sat->>Builder: reset_overwrite_previous()
    Builder->>Act: reset_overwrite_previous()
    
    Note over Env,Act: Reset Phase 2: Pre-Sim Init
    Env->>Sat: reset_pre_sim_init()
    Sat->>Builder: reset_pre_sim_init()
    Builder->>Act: reset_pre_sim_init()
    
    Note over Env,Act: Reset Phase 3: During Sim Init
    Env->>Sat: reset_during_sim_init()
    Sat->>Builder: reset_during_sim_init()
    Builder->>Act: reset_during_sim_init()
    
    Note over Env,Act: Reset Phase 4: Post-Sim Init
    Env->>Sat: reset_post_sim_init()
    Sat->>Builder: reset_post_sim_init()
    Builder->>Builder: Link simulator
    Builder->>Act: link_simulator(simulator)
    Builder->>Act: reset_post_sim_init()
    
    Note over Env,Act: Action Execution Loop
    Env->>Sat: set_action(action)
    Sat->>Builder: set_action(action)
    Builder->>Act: set_action(...)
    Act->>Sat: Modify FSW/Dynamics
```

**Diagram: Action Lifecycle Sequence**

During `reset_post_sim_init`, the builder links each action to the simulator and calls their post-initialization hooks. This allows actions to query simulation state or set up event handlers.

**Sources:** [src/bsk_rl/act/actions.py:46-67]()

---

## Discrete vs. Continuous Actions

The action system supports two fundamentally different action types:

### Discrete Actions

**Builder:** `DiscreteActionBuilder`  
**Action Space:** `spaces.Discrete(n)` where `n` is the sum of `n_actions` across all actions  
**Characteristics:**
- Multiple discrete actions can be combined in a single `action_spec`
- Each action can contribute multiple options (e.g., `Image(n_ahead_image=10)` contributes 10 actions)
- Agent selects one action per step via an integer index
- Actions can implement action continuity (e.g., not re-selecting an already active action)

See [Discrete Actions](#5.1) for details.

### Continuous Actions

**Builder:** `ContinuousActionBuilder`  
**Action Space:** `spaces.Box(low, high, shape)` defined by the action  
**Characteristics:**
- Only **one** continuous action allowed per satellite
- Agent provides a continuous vector (e.g., `[dV_x, dV_y, dV_z, duration]`)
- Used for orbital maneuvers and fine-grained control

See [Continuous Actions](#5.2) for details.

```mermaid
graph TB
    subgraph "Discrete Action System"
        D_SPEC["action_spec = [<br/>  Charge(duration=60),<br/>  Image(n_ahead_image=10),<br/>  Desat(duration=30)<br/>]"]
        D_BUILD["DiscreteActionBuilder"]
        D_SPACE["action_space =<br/>Discrete(12)<br/>(1 + 10 + 1)"]
        D_ACTION["action: int ∈ [0, 11]"]
    end
    
    subgraph "Continuous Action System"
        C_SPEC["action_spec = [<br/>  ImpulsiveThrust(<br/>    max_dv=10.0,<br/>    max_drift_duration=1000<br/>  )<br/>]"]
        C_BUILD["ContinuousActionBuilder"]
        C_SPACE["action_space =<br/>Box(shape=(4,))<br/>[dV_x, dV_y, dV_z, dt]"]
        C_ACTION["action: ndarray<br/>shape (4,)"]
    end
    
    D_SPEC --> D_BUILD
    D_BUILD --> D_SPACE
    D_SPACE --> D_ACTION
    
    C_SPEC --> C_BUILD
    C_BUILD --> C_SPACE
    C_SPACE --> C_ACTION
```

**Diagram: Discrete vs. Continuous Action Spaces**

**Sources:** [src/bsk_rl/act/continuous_actions.py:18-46](), [src/bsk_rl/act/__init__.py:19-55]()

---

## Built-in Discrete Actions

The following discrete actions are available in `bsk_rl.act`:

| Action Class | Description | Count | Key Parameters |
|--------------|-------------|-------|----------------|
| `DiscreteFSWAction` | Call an arbitrary `@action` decorated FSW function | 1 | `fsw_action_name`: name of FSW function |
| `Charge` | Point solar panels at sun | 1 | `duration`: time to charge [s] |
| `Drift` | Do nothing, maintain current FSW mode | 1 | `duration`: time to drift [s] |
| `Desat` | Desaturate reaction wheels using RCS | 1 | `duration`: time to desat [s] |
| `Downlink` | Downlink data to ground stations in range | 1 | `duration`: time to downlink [s] |
| `Image` | Task a target for imaging from upcoming opportunities | ≥1 | `n_ahead_image`: number of target options |
| `Scan` | Scan nadir, collecting data when pointed correctly | 1 | `duration`: time to scan [s] |
| `Broadcast` | Broadcast data to other satellites | 1 | `duration`: time to broadcast [s] |

For detailed documentation of each action, see [Discrete Actions](#5.1).

**Sources:** [src/bsk_rl/act/__init__.py:19-41]()

---

## Built-in Continuous Actions

The following continuous actions are available in `bsk_rl.act`:

| Action Class | Description | Dimension | Parameters |
|--------------|-------------|-----------|------------|
| `ImpulsiveThrust` | Instantaneous velocity change in inertial frame, drift for duration | 4 | `[dV_N_x, dV_N_y, dV_N_z, duration]` |
| `ImpulsiveThrustHill` | Instantaneous velocity change in Hill frame, drift for duration | 4 | `[dV_H_x, dV_H_y, dV_H_z, duration]` |

Both actions apply an impulsive delta-V and then drift for a specified duration. `ImpulsiveThrustHill` requires specifying a `chief_name` to define the Hill frame reference.

For detailed documentation, see [Continuous Actions](#5.2).

**Sources:** [src/bsk_rl/act/__init__.py:42-55](), [src/bsk_rl/act/continuous_actions.py:77-186]()

---

## Action Space Construction

The gymnasium action space is automatically constructed from the `action_spec`:

### Discrete Action Space

```python
# Example satellite with discrete actions
class MySatellite(ImagingSatellite):
    action_spec = [
        Charge(duration=60.0),      # 1 action
        Image(n_ahead_image=10),    # 10 actions (one per target option)
        Desat(duration=30.0),       # 1 action
    ]

# Resulting action space:
# spaces.Discrete(12)
# Action indices:
#   0: Charge
#   1-10: Image targets 0-9
#   11: Desat
```

The `DiscreteActionBuilder` sums the `n_actions` property of each action to determine the total action space size.

**Sources:** [tests/unittest/act/test_actions.py:30-36]()

### Continuous Action Space

```python
# Example satellite with continuous action
class MySatellite(Satellite):
    action_spec = [
        ImpulsiveThrust(max_dv=10.0, max_drift_duration=1000.0)
    ]

# Resulting action space:
# spaces.Box(
#     low=[-10.0, -10.0, -10.0, 2*sim_rate],
#     high=[10.0, 10.0, 10.0, 1000.0],
#     shape=(4,),
#     dtype=np.float32
# )
```

The action space bounds are determined by the action's `max_dv` and `max_drift_duration` parameters. The minimum duration is `2*sim_rate` to ensure at least one simulation step occurs.

**Sources:** [src/bsk_rl/act/continuous_actions.py:98-110]()

---

## Action Execution Flow

When an agent selects an action, the following execution flow occurs:

```mermaid
sequenceDiagram
    participant Agent as RL Agent
    participant Env as Environment
    participant Sat as Satellite
    participant Builder as ActionBuilder
    participant Act as Action
    participant FSW as FSWModel
    participant Dyn as DynamicsModel
    
    Agent->>Env: step(action)
    Env->>Sat: set_action(action)
    Sat->>Builder: set_action(action)
    
    alt Discrete Action
        Builder->>Builder: Determine which action<br/>based on index
        Builder->>Act: set_action(sub_index, prev_action_key)
    else Continuous Action
        Builder->>Act: set_action(action_vector)
    end
    
    Act->>Act: Validate action parameters
    
    alt FSW Action (e.g., Charge, Image)
        Act->>FSW: Call action_* method
        FSW->>FSW: Update pointing mode
        FSW->>FSW: Set target
    else Dynamics Action (e.g., ImpulsiveThrust)
        Act->>Dyn: Modify velocity
        Act->>FSW: Set drift mode
    end
    
    Act->>Sat: update_timed_terminal_event(end_time)
    Note over Sat: Schedule next step
```

**Diagram: Action Execution Sequence**

Key steps:
1. Environment receives action from agent
2. Satellite delegates to `ActionBuilder.set_action()`
3. Builder dispatches to appropriate `Action.set_action()`
4. Action validates parameters (clamping, bounds checking)
5. Action modifies FSW or dynamics state
6. Action updates timed terminal event to schedule next step

**Sources:** [src/bsk_rl/act/continuous_actions.py:117-156](), [tests/unittest/act/test_actions.py:50-67]()

---

## Action Key Tracking (Discrete Actions)

Discrete actions support action key tracking to implement action continuity. Each action's `set_action` method receives a `prev_action_key` parameter indicating the previously selected action.

```python
def set_action(self, action_index: int, prev_action_key: Optional[str]) -> str:
    """Execute action and return action key for next step."""
    if prev_action_key == self.action_key and not self.reset_task:
        # Already executing this action, don't re-trigger
        return self.action_key
    
    # Execute new action
    self.satellite.fsw.action_charge()
    return self.action_key
```

This mechanism allows actions like `DiscreteFSWAction` to avoid redundantly calling the same FSW function if it's already active.

**Sources:** [tests/unittest/act/test_actions.py:89-103]()

---

## Integration with Satellite Agents

Actions are deeply integrated with satellite agents through several connection points:

### Connection Points

| Connection | Purpose | Example |
|------------|---------|---------|
| `satellite.fsw` | Call FSW action methods | `satellite.fsw.action_charge()` |
| `satellite.dynamics` | Modify physics state | `satellite.dynamics.v_BN_N += dv` |
| `satellite.update_timed_terminal_event()` | Schedule next step | Set end time for action duration |
| `satellite.data_store` | Track action effects | Record imaged targets |
| `satellite.opportunities` | Query access windows | Select imaging target from upcoming windows |

**Sources:** [src/bsk_rl/act/continuous_actions.py:143-156]()

### Example: Image Action Integration

The `Image` action demonstrates full satellite integration:

1. Queries `satellite.find_next_opportunities()` to get upcoming imaging targets
2. Parses target selection using `satellite.parse_target_selection()`
3. Calls `satellite.task_target_for_imaging()` to configure FSW
4. FSW schedules imaging event in simulator
5. Data store tracks successful images

**Sources:** [tests/unittest/act/test_actions.py:109-137]()

---

## Action Description

Action builders provide a human-readable description of the action space via the `action_description` property:

```python
# Discrete action description
satellite.action_builder.action_description
# Returns: ["charge", "image_0", "image_1", ..., "image_9", "desat"]

# Continuous action description
satellite.action_builder.action_description
# Returns: ["dV_N_x", "dV_N_y", "dV_N_z", "duration"]
```

This description can be used for logging, debugging, or providing action semantics to shielding or explainability systems.

**Sources:** [src/bsk_rl/act/continuous_actions.py:39-41](), [tests/unittest/act/test_actions.py:37-48]()

---

## Summary

The Action System provides a modular, extensible framework for defining how agents control satellites:

- **Modular Design**: Actions are composed in `action_spec` lists on satellite classes
- **Builder Pattern**: `ActionBuilder` aggregates actions into gymnasium-compatible spaces
- **Two Action Types**: Discrete (multiple options, integer index) and Continuous (vector input)
- **Deep Integration**: Actions modify FSW and dynamics through well-defined interfaces
- **Lifecycle Management**: Four-phase reset ensures proper initialization
- **Action Continuity**: Discrete actions support tracking previous actions to avoid redundant operations

For implementing custom actions, see [Creating Custom Actions](#5.3).

**Sources:** [src/bsk_rl/act/__init__.py:1-94](), [src/bsk_rl/act/actions.py:1-127]()

---

