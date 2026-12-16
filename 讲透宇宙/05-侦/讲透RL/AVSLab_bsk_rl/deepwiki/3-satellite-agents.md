<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 3 Satellite Agents · fetched 2026-12-07 -->

# Satellite Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/bsk_rl/sats/access_satellite.py](src/bsk_rl/sats/access_satellite.py)
- [src/bsk_rl/sats/satellite.py](src/bsk_rl/sats/satellite.py)

</details>



This page provides an overview of satellite agents, which serve as the central entities in the bsk_rl framework. Satellite agents represent individual spacecraft in the simulation and act as the primary interface between the RL framework and the Basilisk physics simulation. They compose dynamics models, flight software, observation builders, action builders, and data stores, orchestrating all aspects of satellite behavior.

For detailed documentation of the base class interface and lifecycle methods, see [Satellite Base Class](#3.1). For information on opportunity tracking and window calculation, see [AccessSatellite](#3.2). For imaging-specific capabilities, see [ImagingSatellite](#3.3). To create domain-specific satellite types, see [Creating Custom Satellites](#3.4).

---

## Architecture Overview

Satellite agents in bsk_rl are designed using a composition-based architecture. Each satellite maintains three primary interfaces that connect it to different parts of the system:

1. **Simulation Interface**: Consists of `dynamics` (physics and hardware) and `fsw` (flight software control)
2. **RL Interface**: Consists of `observation_builder` (state aggregation), `action_builder` (command processing), and `data_store` (telemetry tracking)
3. **Mission Capabilities**: Domain-specific functionality such as opportunity tracking and imaging

The satellite acts as a facade that delegates responsibilities to these composed components while maintaining a clean, unified interface for the environment to interact with.

### Satellite Agent Component Structure

```mermaid
graph TB
    subgraph SAT["Satellite (Agent)"]
        NAME["name: str"]
        SAT_ARGS["sat_args_generator: dict"]
        ALIVE["_is_alive: bool"]
    end
    
    subgraph SIM_INTERFACE["Simulation Interface"]
        DYN["dynamics: DynamicsModel"]
        FSW["fsw: FSWModel"]
        TRAJ["trajectory: TrajectorySimulator"]
    end
    
    subgraph RL_INTERFACE["RL Interface"]
        OBS["observation_builder: ObservationBuilder"]
        ACT["action_builder: ActionBuilder"]
        DATA["data_store: DataStore"]
    end
    
    subgraph EXTERNAL["External References"]
        SIM["simulator: Simulator (proxy)"]
    end
    
    SAT --> DYN
    SAT --> FSW
    SAT --> TRAJ
    SAT --> OBS
    SAT --> ACT
    SAT --> DATA
    SAT --> SIM
    
    DYN -.created by.-> SAT
    FSW -.created by.-> SAT
    OBS -.queries.-> DYN
    OBS -.queries.-> FSW
    ACT -.commands.-> FSW
    DATA -.tracks.-> DYN
    DATA -.tracks.-> FSW
```

**Sources**: [src/bsk_rl/sats/satellite.py:38-111]()

---

## Class Hierarchy

The satellite agent system uses inheritance to provide progressively more specialized capabilities. The base `Satellite` class defines the abstract interface, while subclasses add domain-specific functionality.

### Satellite Class Inheritance

```mermaid
graph TB
    ABC["ABC + Resetable<br/>(Abstract Base Classes)"]
    
    SAT["Satellite<br/>src/bsk_rl/sats/satellite.py:38-378"]
    
    ACCESS["AccessSatellite<br/>src/bsk_rl/sats/access_satellite.py:27-499"]
    
    IMAGING["ImagingSatellite<br/>src/bsk_rl/sats/access_satellite.py:501-700"]
    
    ABC --> SAT
    SAT --> ACCESS
    ACCESS --> IMAGING
    
    SAT_PROPS["dyn_type: type[DynamicsModel]<br/>fsw_type: type[FSWModel]<br/>observation_spec: list[Observation]<br/>action_spec: list[Action]"]
    
    ACCESS_PROPS["opportunities: list[dict]<br/>locations_for_access_checking: list[dict]<br/>calculate_additional_windows()"]
    
    IMAGING_PROPS["imaged: int<br/>missed: int<br/>task_target_for_imaging()"]
    
    SAT_PROPS -.defines.-> SAT
    ACCESS_PROPS -.adds.-> ACCESS
    IMAGING_PROPS -.adds.-> IMAGING
```

**Sources**: [src/bsk_rl/sats/satellite.py:38-45](), [src/bsk_rl/sats/access_satellite.py:27-29](), [src/bsk_rl/sats/access_satellite.py:501-505]()

Each level of the hierarchy adds specific capabilities:

| Class | Purpose | Key Additions |
|-------|---------|---------------|
| `Satellite` | Abstract base defining the agent interface | Dynamics/FSW integration, observation/action builders, lifecycle management |
| `AccessSatellite` | Opportunity tracking for ground locations | Window calculation, trajectory simulation, access filtering |
| `ImagingSatellite` | Agile imaging with target tasking | Image events, target selection, window-based termination |

**Sources**: [src/bsk_rl/sats/satellite.py:38-111](), [src/bsk_rl/sats/access_satellite.py:27-54](), [src/bsk_rl/sats/access_satellite.py:501-522]()

---

## Required Class Properties

All satellite subclasses must define four abstract class properties that specify the satellite's configuration:

```mermaid
graph LR
    SAT["Satellite Subclass"]
    
    DYN_TYPE["dyn_type<br/>type[DynamicsModel]"]
    FSW_TYPE["fsw_type<br/>type[FSWModel]"]
    OBS_SPEC["observation_spec<br/>list[Observation]"]
    ACT_SPEC["action_spec<br/>list[Action]"]
    
    SAT --> DYN_TYPE
    SAT --> FSW_TYPE
    SAT --> OBS_SPEC
    SAT --> ACT_SPEC
    
    DYN_TYPE -.instantiated to.-> DYN_INST["self.dynamics"]
    FSW_TYPE -.instantiated to.-> FSW_INST["self.fsw"]
    OBS_SPEC -.builds.-> OBS_SPACE["observation_space"]
    ACT_SPEC -.builds.-> ACT_SPACE["action_space"]
```

**Sources**: [src/bsk_rl/sats/satellite.py:41-44]()

These properties are defined as class attributes using `AbstractClassProperty` and must be overridden in concrete subclasses:

- **`dyn_type`**: The class type for the satellite's dynamics model (e.g., `BasicDynamicsModel`, `ImagingDynModel`)
- **`fsw_type`**: The class type for the satellite's flight software model (e.g., `BasicFSWModel`, `ImagingFSWModel`)
- **`observation_spec`**: A list of `Observation` instances that define what the agent observes
- **`action_spec`**: A list of `Action` instances that define what actions the agent can take

For example, `ImagingSatellite` defines:
```python
dyn_type = dyn.ImagingDynModel
fsw_type = fsw.ImagingFSWModel
```

**Sources**: [src/bsk_rl/sats/access_satellite.py:504-505]()

---

## Satellite Configuration and Initialization

Satellites are configured through the `sat_args` parameter, which provides arguments for both dynamics and FSW model construction. The `sat_args` can contain static values or callable functions that return randomized values for each episode.

### Configuration Flow

```mermaid
sequenceDiagram
    participant User
    participant Sat as "Satellite"
    participant Default as "default_sat_args()"
    participant Generate as "generate_sat_args()"
    participant Dyn as "DynamicsModel"
    participant FSW as "FSWModel"
    
    User->>Sat: __init__(name, sat_args)
    Sat->>Default: Collect defaults from dyn_type, fsw_type
    Default-->>Sat: sat_args_generator
    
    Note over Sat: During reset
    Sat->>Generate: generate_sat_args(**kwargs)
    Generate->>Generate: Evaluate callables
    Generate-->>Sat: self.sat_args (static)
    
    Sat->>Dyn: dyn_type(self, dyn_rate, **sat_args)
    Sat->>FSW: fsw_type(self, fsw_rate, **sat_args)
```

**Sources**: [src/bsk_rl/sats/satellite.py:46-70](), [src/bsk_rl/sats/satellite.py:119-138]()

The `default_sat_args()` class method collects default arguments from the dynamics and FSW model constructors, allowing users to override only specific parameters while retaining sensible defaults. The `generate_sat_args()` method is called during reset to instantiate any randomized values.

**Sources**: [src/bsk_rl/sats/satellite.py:46-70](), [src/bsk_rl/sats/satellite.py:119-138]()

---

## Satellite Lifecycle and Reset Process

Satellites follow a multi-phase reset process that ensures proper initialization order between the satellite, simulator, and all composed components. The reset process is divided into four phases:

### Four-Phase Reset Lifecycle

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Sat as "Satellite"
    participant Sim as "Simulator"
    participant Obs as "ObservationBuilder"
    participant Act as "ActionBuilder"
    
    Note over Env,Act: Phase 1: Overwrite Previous
    Env->>Sat: reset_overwrite_previous()
    Sat->>Sat: requires_retasking = True
    Sat->>Sat: _is_alive = True
    Sat->>Obs: reset_overwrite_previous()
    Sat->>Act: reset_overwrite_previous()
    
    Note over Env,Act: Phase 2: Pre-Sim Init
    Env->>Sat: reset_pre_sim_init()
    Sat->>Sat: Create TrajectorySimulator
    Sat->>Obs: reset_pre_sim_init()
    Sat->>Act: reset_pre_sim_init()
    
    Note over Env,Act: Phase 3: Sim Initialization
    Env->>Sim: Create new Simulator
    Sim->>Sat: set_simulator(simulator)
    Sim->>Sat: set_dynamics(dyn_rate)
    Sat-->>Sim: DynamicsModel instance
    Sim->>Sat: set_fsw(fsw_rate)
    Sat-->>Sim: FSWModel instance
    Env->>Sat: reset_during_sim_init()
    Sat->>Obs: reset_during_sim_init()
    Sat->>Act: reset_during_sim_init()
    
    Note over Env,Act: Phase 4: Post-Sim Init
    Env->>Sat: reset_post_sim_init()
    Sat->>Obs: reset_post_sim_init()
    Sat->>Act: reset_post_sim_init()
```

**Sources**: [src/bsk_rl/sats/satellite.py:139-220]()

The phases serve distinct purposes:

| Phase | Method | Purpose |
|-------|--------|---------|
| 1 | `reset_overwrite_previous()` | Clear episode-specific state from previous episode |
| 2 | `reset_pre_sim_init()` | Initialize components that don't require the simulator (e.g., trajectory) |
| 3 | `reset_during_sim_init()` | Called during simulator construction for integration setup |
| 4 | `reset_post_sim_init()` | Finalize initialization after simulator is fully constructed |

**Sources**: [src/bsk_rl/sats/satellite.py:139-220]()

---

## Observation and Action Interfaces

Satellites expose their observation and action spaces through composed builder objects. These builders translate between the Basilisk simulation state and the RL agent's interface.

### Observation-Action Bridge

```mermaid
graph TB
    subgraph AGENT["RL Agent"]
        OBS_SPACE["observation_space: spaces.Space"]
        ACT_SPACE["action_space: spaces.Space"]
    end
    
    subgraph SATELLITE["Satellite"]
        OBS_BUILDER["observation_builder<br/>ObservationBuilder"]
        ACT_BUILDER["action_builder<br/>ActionBuilder"]
    end
    
    subgraph SPEC["Specifications"]
        OBS_SPEC["observation_spec<br/>list[Observation]"]
        ACT_SPEC["action_spec<br/>list[Action]"]
    end
    
    subgraph SIMULATION["Simulation State"]
        DYN_STATE["dynamics.scObject<br/>dynamics.powerMonitor<br/>..."]
        FSW_STATE["fsw.attGuidMsg<br/>fsw.inertial3DMsg<br/>..."]
    end
    
    OBS_SPEC -.defines.-> OBS_BUILDER
    ACT_SPEC -.defines.-> ACT_BUILDER
    
    OBS_BUILDER --> OBS_SPACE
    ACT_BUILDER --> ACT_SPACE
    
    OBS_BUILDER -.queries.-> DYN_STATE
    OBS_BUILDER -.queries.-> FSW_STATE
    ACT_BUILDER -.modifies.-> FSW_STATE
    ACT_BUILDER -.modifies.-> DYN_STATE
    
    AGENT -.get_obs().-> OBS_BUILDER
    AGENT -.set_action().-> ACT_BUILDER
```

**Sources**: [src/bsk_rl/sats/satellite.py:108-111](), [src/bsk_rl/sats/satellite.py:222-264]()

The satellite provides several properties and methods for RL interaction:

| Property/Method | Returns | Purpose |
|----------------|---------|---------|
| `observation_space` | `spaces.Space` | Gymnasium space definition for observations |
| `get_obs()` | `SatObs` | Current observation in configured format |
| `observation_description` | `Any` | Human-readable description of observation components |
| `action_space` | `spaces.Space` | Gymnasium space definition for actions |
| `set_action(action)` | `None` | Apply action to satellite FSW/dynamics |
| `action_description` | `Any` | Human-readable description of action options |

**Sources**: [src/bsk_rl/sats/satellite.py:222-264]()

---

## Variable-Interval Control and Terminal Events

Satellites support variable-interval control through terminal events that stop the simulation at critical moments. This enables efficient time-stepping where the simulation only runs until something important happens.

### Terminal Event System

```mermaid
sequenceDiagram
    participant Action as "Action/FSW"
    participant Sat as "Satellite"
    participant Sim as "Simulator"
    participant Event as "Basilisk Event"
    
    Action->>Sat: update_timed_terminal_event(t_close)
    Sat->>Sat: disable_timed_terminal_event()
    Sat->>Sim: createNewEvent(name, condition, action, terminal=True)
    Sim->>Event: Create event with condition
    
    Note over Sim,Event: Simulation runs
    
    loop Each sim step
        Event->>Event: Check condition(sim)
        alt Condition met
            Event->>Sat: actionFunction(sim)
            Sat->>Sat: requires_retasking = True
            Event->>Sim: Terminate simulation
            Sim-->>Sat: Control returns
        end
    end
```

**Sources**: [src/bsk_rl/sats/satellite.py:330-378]()

The `update_timed_terminal_event()` method creates a simulator event that:
1. Checks a condition at each simulation step (e.g., `sim.sim_time >= t_close`)
2. Executes side effects when the condition is met (e.g., logging, setting `requires_retasking`)
3. Terminates the simulation if `variable_interval=True` (default)

The `requires_retasking` flag indicates whether the satellite needs a new action from the RL agent. When `variable_interval=True`, satellites can stop the simulation when they need retasking, enabling asynchronous multi-agent control.

**Sources**: [src/bsk_rl/sats/satellite.py:330-378](), [src/bsk_rl/sats/satellite.py:92-94](), [src/bsk_rl/sats/satellite.py:105]()

---

## Access Opportunities and Window Calculation

`AccessSatellite` extends the base satellite with opportunity tracking for ground locations. It calculates time windows when the satellite can "see" targets or ground stations based on orbital geometry.

### Opportunity Calculation Flow

```mermaid
graph TB
    LOCATIONS["locations_for_access_checking<br/>list[dict]"]
    
    CALC["calculate_additional_windows(duration)"]
    
    TRAJ["trajectory: TrajectorySimulator"]
    
    EXTEND["trajectory.extend_to(t_end)"]
    
    INTERP["r_BP_P_interp<br/>Position Interpolator"]
    
    CANDIDATE["_find_candidate_windows()<br/>Coarse Detection"]
    
    ROOTS["_find_elevation_roots()<br/>Root Finding"]
    
    REFINE["_refine_window()<br/>Pair Endpoints"]
    
    ADD["_add_window()<br/>Insert Sorted"]
    
    OPPORTUNITIES["opportunities: list[dict]<br/>Sorted by window[1]"]
    
    LOCATIONS --> CALC
    CALC --> TRAJ
    TRAJ --> EXTEND
    EXTEND --> INTERP
    INTERP --> CANDIDATE
    CANDIDATE --> ROOTS
    ROOTS --> REFINE
    REFINE --> ADD
    ADD --> OPPORTUNITIES
```

**Sources**: [src/bsk_rl/sats/access_satellite.py:105-168](), [src/bsk_rl/sats/access_satellite.py:207-224](), [src/bsk_rl/sats/access_satellite.py:169-204](), [src/bsk_rl/sats/access_satellite.py:226-254](), [src/bsk_rl/sats/access_satellite.py:256-287]()

The opportunity calculation process:

1. **Trajectory Extension**: Propagate orbital trajectory forward using `TrajectorySimulator` ([src/bsk_rl/sats/access_satellite.py:128]())
2. **Candidate Detection**: Find time ranges where satellite is close enough to potentially see location ([src/bsk_rl/sats/access_satellite.py:144-146]())
3. **Root Finding**: Use numerical optimization to find exact times when elevation equals minimum elevation ([src/bsk_rl/sats/access_satellite.py:149-155]())
4. **Window Refinement**: Pair root times into open-close windows ([src/bsk_rl/sats/access_satellite.py:155-158]())
5. **Sorted Insertion**: Add windows to sorted list by close time ([src/bsk_rl/sats/access_satellite.py:159-165]())

**Sources**: [src/bsk_rl/sats/access_satellite.py:105-168]()

### Opportunity Retrieval Methods

The `AccessSatellite` provides several methods for retrieving opportunities:

| Method | Returns | Description |
|--------|---------|-------------|
| `upcoming_opportunities` | `list[dict]` | All opportunities that haven't closed yet |
| `opportunities_dict(types, filter)` | `dict[object, list[window]]` | Map objects to their window lists |
| `upcoming_opportunities_dict(types, filter)` | `dict[object, list[window]]` | Map objects to upcoming windows only |
| `next_opportunities_dict(types, filter)` | `dict[object, window]` | Map objects to their next single window |
| `find_next_opportunities(n, types, filter)` | `list[dict]` | Get n nearest opportunities in order |

**Sources**: [src/bsk_rl/sats/access_satellite.py:289-448]()

Each method supports filtering by opportunity `type` (e.g., "target", "ground_station") and custom filter functions. The default access filter combines all filters added via `add_access_filter()`.

**Sources**: [src/bsk_rl/sats/access_satellite.py:459-498]()

---

## Imaging Satellite Capabilities

`ImagingSatellite` specializes `AccessSatellite` for agile imaging missions. It adds target tasking, image event handling, and window-based simulation termination.

### Imaging Task Flow

```mermaid
sequenceDiagram
    participant Agent as "RL Agent"
    participant Sat as "ImagingSatellite"
    participant FSW as "ImagingFSWModel"
    participant Event as "Image Event"
    participant Term as "Timed Terminal"
    participant Storage as "StorageUnit"
    
    Agent->>Sat: set_action(Image, target_idx)
    Sat->>Sat: parse_target_selection(target_idx)
    Sat->>Sat: task_target_for_imaging(target)
    
    Sat->>FSW: action_image(r_LP_P, target_id)
    FSW->>FSW: Set pointing mode to target
    
    Sat->>Sat: enable_target_window(target)
    
    Sat->>Event: _update_image_event(target)
    Note over Event: Condition: storedData increases
    
    Sat->>Term: update_timed_terminal_event(window_close)
    Note over Term: Condition: sim_time >= window[1]
    
    Note over Sat,Storage: Simulation runs
    
    alt Image captured
        Storage->>Event: storedData increased
        Event->>Sat: actionFunction (side_effect)
        Sat->>Sat: imaged += 1
        Sat->>Sat: requires_retasking = True
        Event->>Sat: Terminate simulation
    else Window closes
        Term->>Sat: actionFunction (side_effect)
        Sat->>Sat: missed += 1
        Sat->>Sat: requires_retasking = True
        Term->>Sat: Terminate simulation
    end
```

**Sources**: [src/bsk_rl/sats/access_satellite.py:630-676](), [src/bsk_rl/sats/access_satellite.py:552-602]()

The imaging process involves three key steps:

1. **Target Selection**: Parse target from index, object, or ID string ([src/bsk_rl/sats/access_satellite.py:604-628]())
2. **FSW Tasking**: Command FSW to point at target and configure data storage ([src/bsk_rl/sats/access_satellite.py:674]())
3. **Event Setup**: Create terminal events for successful imaging and window closure ([src/bsk_rl/sats/access_satellite.py:640-660]())

The simulation automatically terminates when either:
- The target is successfully imaged (detected via storage unit data increase)
- The access window closes (simulation time reaches window end)

This variable-interval approach ensures time is not wasted on inaccessible targets while allowing the agent to receive immediate feedback on imaging success or failure.

**Sources**: [src/bsk_rl/sats/access_satellite.py:630-676](), [src/bsk_rl/sats/access_satellite.py:552-602]()

---

## Aliveness Checking

Satellites can fail during simulation if they violate safety constraints. The `is_alive()` method checks aliveness conditions from both dynamics and FSW models.

### Aliveness Check Delegation

```mermaid
graph TB
    ENV["Environment<br/>checks each step"]
    
    SAT["satellite.is_alive(log_failure)"]
    
    DYN_ALIVE["dynamics.is_alive(log_failure)"]
    FSW_ALIVE["fsw.is_alive(log_failure)"]
    
    DYN_CHECKS["DynamicsModel Checkers:<br/>battery_valid<br/>wheels_valid<br/>fuel_valid<br/>..."]
    
    FSW_CHECKS["FSWModel Checkers:<br/>(domain-specific)"]
    
    RECORD["satellite.record_death(time)"]
    
    ENV --> SAT
    SAT --> DYN_ALIVE
    SAT --> FSW_ALIVE
    
    DYN_ALIVE --> DYN_CHECKS
    FSW_ALIVE --> FSW_CHECKS
    
    DYN_CHECKS -.all pass.-> SAT
    FSW_CHECKS -.all pass.-> SAT
    
    SAT -.if failed.-> RECORD
```

**Sources**: [src/bsk_rl/sats/satellite.py:265-291]()

The aliveness check process:

1. If satellite already marked dead (`_is_alive=False`), return `False` immediately
2. Check dynamics model aliveness constraints ([src/bsk_rl/sats/satellite.py:276]())
3. Check FSW model aliveness constraints ([src/bsk_rl/sats/satellite.py:277-278]())
4. If any check fails, record the time of death and return `False` ([src/bsk_rl/sats/satellite.py:279-281]())

The `log_failure` parameter controls whether failures are logged, allowing silent checks during lookahead planning without cluttering logs.

**Sources**: [src/bsk_rl/sats/satellite.py:265-291](), [src/bsk_rl/sats/satellite.py:283-291]()

---

## Integration with Environment Systems

Satellites integrate with multiple environment systems through their composed components and standardized interfaces.

### System Integration Map

```mermaid
graph TB
    subgraph ENV["Environment"]
        RESET["reset() lifecycle"]
        STEP["step(action) execution"]
    end
    
    subgraph SAT["Satellite"]
        SAT_CORE["Satellite instance"]
    end
    
    subgraph SIM["Simulation Backend"]
        SIMULATOR["Simulator"]
        DYN["DynamicsModel"]
        FSW_SIM["FSWModel"]
    end
    
    subgraph REWARD["Reward System"]
        GLOBAL["GlobalReward"]
        DATASTORE["DataStore"]
    end
    
    subgraph SCENARIO["Scenario System"]
        TARGETS["Targets"]
        LOCATIONS["add_location_for_access_checking()"]
    end
    
    subgraph COMM["Communication"]
        METHOD["CommunicationMethod"]
        STAGED["staged_data"]
    end
    
    ENV --> SAT_CORE
    
    SAT_CORE --> SIMULATOR
    SIMULATOR --> DYN
    SIMULATOR --> FSW_SIM
    
    GLOBAL -.creates.-> DATASTORE
    DATASTORE -.attached to.-> SAT_CORE
    
    TARGETS --> LOCATIONS
    LOCATIONS --> SAT_CORE
    
    METHOD -.shares to.-> STAGED
    STAGED -.integrates to.-> DATASTORE
    
    RESET -.calls 4 phases.-> SAT_CORE
    STEP -.calls set_action/get_obs.-> SAT_CORE
```

**Sources**: [src/bsk_rl/sats/satellite.py:101-111](), [src/bsk_rl/sats/satellite.py:168-220](), [src/bsk_rl/sats/access_satellite.py:67-90]()

Key integration points:

| System | Integration Method | Purpose |
|--------|-------------------|---------|
| Environment | Four-phase reset, `set_action()`, `get_obs()` | Episode lifecycle and RL interface |
| Simulator | `set_simulator()`, `set_dynamics()`, `set_fsw()` | Physics simulation setup |
| Reward | `data_store` attachment by `GlobalReward` | Telemetry tracking for rewards |
| Scenario | `add_location_for_access_checking()` | Register targets and ground stations |
| Communication | `data_store.staged_data` updates | Inter-satellite data sharing |

**Sources**: [src/bsk_rl/sats/satellite.py:168-220](), [src/bsk_rl/sats/access_satellite.py:67-90]()

---

## Summary

Satellite agents serve as the central abstraction in bsk_rl, bridging the Basilisk simulation with the RL framework. They:

- **Compose** dynamics models, FSW models, observation builders, action builders, and data stores
- **Orchestrate** a four-phase reset process ensuring proper initialization order
- **Expose** standardized Gymnasium observation and action spaces
- **Support** variable-interval control through terminal events
- **Enable** domain-specific capabilities through inheritance (access tracking, imaging)
- **Integrate** with environment systems through well-defined interfaces

For implementation details, see:
- [Satellite Base Class](#3.1) for the abstract interface and lifecycle
- [AccessSatellite](#3.2) for opportunity tracking and window calculation
- [ImagingSatellite](#3.3) for imaging-specific capabilities
- [Creating Custom Satellites](#3.4) for extending the framework

**Sources**: [src/bsk_rl/sats/satellite.py:1-378](), [src/bsk_rl/sats/access_satellite.py:1-700]()

---

