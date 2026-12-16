<!-- source: DeepWiki mcp.deepwiki.com · repo AVSLab/bsk_rl · page 7 Simulation Backend · fetched 2026-12-07 -->

# Simulation Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rso_inspection.ipynb](examples/rso_inspection.ipynb)
- [src/bsk_rl/sim/dyn/base.py](src/bsk_rl/sim/dyn/base.py)
- [src/bsk_rl/sim/dyn/relative_motion.py](src/bsk_rl/sim/dyn/relative_motion.py)
- [src/bsk_rl/sim/simulator.py](src/bsk_rl/sim/simulator.py)
- [tests/integration/obs/test_int_observations.py](tests/integration/obs/test_int_observations.py)
- [tests/integration/sim/test_int_dynamics.py](tests/integration/sim/test_int_dynamics.py)
- [tests/integration/test_int_full_environments.py](tests/integration/test_int_full_environments.py)
- [tests/unittest/sim/test_dynamics.py](tests/unittest/sim/test_dynamics.py)
- [tests/unittest/sim/test_simulator.py](tests/unittest/sim/test_simulator.py)

</details>



The Simulation Backend provides the interface layer between bsk_rl and the Basilisk spacecraft simulation framework. This page describes the core simulation components—`Simulator`, `DynamicsModel`, `FSWModel`, and `WorldModel`—and how they orchestrate the underlying Basilisk physics engine to enable RL-based satellite control.

For detailed information about specific dynamics implementations, see [Dynamics Models](#7.2), [Relative Motion Dynamics](#7.3), [Flight Software Models](#7.4), and [World Models](#7.5). For information about how satellites integrate with the simulation backend, see [Satellite Base Class](#3.1).

---

## Architecture Overview

The Simulation Backend consists of four primary component types that work together to execute physics-based spacecraft simulations:

```mermaid
graph TB
    subgraph "Environment Layer"
        ENV["GeneralSatelliteTasking<br/>reset()"]
    end
    
    subgraph "Simulation Backend Layer"
        SIM["Simulator<br/>(SimulationBaseClass)"]
        
        subgraph "Per-Satellite Components"
            DYN1["DynamicsModel<br/>Satellite 1"]
            FSW1["FSWModel<br/>Satellite 1"]
            DYN2["DynamicsModel<br/>Satellite 2"]
            FSW2["FSWModel<br/>Satellite 2"]
        end
        
        WORLD["WorldModel<br/>(Shared Environment)"]
    end
    
    subgraph "Basilisk Framework"
        SIMBASE["SimBaseClass"]
        TASKS["Process/Task System"]
        MODELS["Basilisk Models<br/>(spacecraft, eclipseObject, etc)"]
    end
    
    ENV -->|"Creates each reset"| SIM
    SIM -->|"Instantiates"| DYN1
    SIM -->|"Instantiates"| FSW1
    SIM -->|"Instantiates"| DYN2
    SIM -->|"Instantiates"| FSW2
    SIM -->|"Creates"| WORLD
    
    SIM -.inherits.-> SIMBASE
    DYN1 -->|"Creates and adds"| MODELS
    FSW1 -->|"Creates and adds"| MODELS
    DYN2 -->|"Creates and adds"| MODELS
    FSW2 -->|"Creates and adds"| MODELS
    WORLD -->|"Creates and adds"| MODELS
    
    SIM -->|"run()"| TASKS
    TASKS -->|"ExecuteSimulation()"| MODELS
```

**Diagram: Simulation Backend Component Architecture**

The `Simulator` inherits from Basilisk's `SimBaseClass` and serves as the central orchestrator. For each satellite, a `DynamicsModel` and `FSWModel` are instantiated, creating the necessary Basilisk modules and registering them with the simulator's process/task system. The `WorldModel` provides shared environmental models (gravity, atmosphere, eclipse) that all satellites reference.

**Sources:** [src/bsk_rl/sim/simulator.py:1-184](), [src/bsk_rl/sim/dyn/base.py:40-124](), [Diagram 1 in high-level architecture]()

---

## Component Responsibilities

| Component | Basilisk Relationship | Primary Responsibilities | Lifecycle |
|-----------|----------------------|-------------------------|-----------|
| **Simulator** | Inherits `SimBaseClass` | Manages simulation processes/tasks, orchestrates time stepping, handles event system | Created each `reset()`, deleted at next `reset()` |
| **DynamicsModel** | Creates dynamics modules | Spacecraft physical state (position, velocity, attitude, power, data storage) | One instance per satellite per episode |
| **FSWModel** | Creates FSW modules | Flight software control logic (pointing modes, action execution) | One instance per satellite per episode |
| **WorldModel** | Creates environment modules | Shared environment (gravity bodies, atmosphere, eclipse, ground stations) | One instance per episode |

**Sources:** [src/bsk_rl/sim/simulator.py:21-68](), [src/bsk_rl/sim/dyn/base.py:40-54]()

---

## Simulator Class

The `Simulator` class extends Basilisk's `SimulationBaseClass.SimBaseClass` and serves as the entry point for all simulation execution:

```mermaid
graph LR
    subgraph "Simulator Initialization Flow"
        INIT["Simulator.__init__()"]
        WORLD["Create WorldModel"]
        SAT_SETUP["For each satellite:<br/>set_simulator()<br/>set_dynamics()<br/>set_fsw()"]
        FINISH["finish_init():<br/>InitializeSimulation()<br/>StepUntilStop()"]
        
        INIT --> WORLD
        WORLD --> SAT_SETUP
        SAT_SETUP --> FINISH
    end
    
    subgraph "Simulator Execution"
        RUN["env.step() calls<br/>simulator.run()"]
        CREATE_EVENT["createNewEvent()<br/>max_step_duration"]
        CONFIG_STOP["ConfigureStopTime()"]
        EXECUTE["ExecuteSimulation()"]
        
        RUN --> CREATE_EVENT
        CREATE_EVENT --> CONFIG_STOP
        CONFIG_STOP --> EXECUTE
    end
```

**Diagram: Simulator Initialization and Execution Flow**

The `Simulator` constructor accepts a list of `Satellite` objects, a `WorldModel` type, and simulation parameters. During initialization [src/bsk_rl/sim/simulator.py:24-64]():

1. **World Creation**: The specified `WorldModel` is instantiated with the simulator reference
2. **Satellite Setup**: Each satellite's `set_simulator()`, `set_dynamics()`, and `set_fsw()` methods are called
3. **Finalization**: `finish_init()` calls Basilisk's `InitializeSimulation()` to prepare all modules

During environment steps, the `run()` method [src/bsk_rl/sim/simulator.py:131-151]() propagates the simulation:
- Creates a `max_step_duration` event to limit step length
- Configures the stop time based on `time_limit`
- Calls `ExecuteSimulation()` to advance Basilisk forward

**Key Properties:**
- `sim_time_ns` / `sim_time`: Current simulation time [src/bsk_rl/sim/simulator.py:72-79]()
- `satellites`: List of satellite agents
- `world`: Reference to the `WorldModel` instance
- `dynamics_list` / `fsw_list`: Dictionaries mapping satellite names to their models [src/bsk_rl/sim/simulator.py:57-63]()

**Sources:** [src/bsk_rl/sim/simulator.py:21-181](), [tests/unittest/sim/test_simulator.py:1-71]()

---

## DynamicsModel Hierarchy

The `DynamicsModel` abstract base class defines the interface for spacecraft physics models. Concrete implementations add Basilisk modules to simulate specific spacecraft capabilities:

```mermaid
graph TB
    ABSTRACT["DynamicsModel<br/>(Abstract Base)"]
    
    BASIC["BasicDynamicsModel<br/>Spacecraft hub, power, RWs, thrusters"]
    
    IMAGING["ImagingDynModel<br/>+ Instrument, transmitter, storage"]
    CONTINUOUS["ContinuousImagingDynModel<br/>+ SimpleStorageUnit"]
    
    GROUND["GroundStationDynModel<br/>+ Ground station locations"]
    
    LOSCOMM["LOSCommDynModel<br/>+ Line-of-sight checking"]
    CONJUNCTION["ConjunctionDynModel<br/>+ Collision detection"]
    MAXRANGE["MaxRangeDynModel<br/>+ Range violation checking"]
    
    RSO_MODELS["RSODynModel,<br/>RSOInspectorDynModel<br/>+ RSO inspection"]
    
    ABSTRACT -.-> BASIC
    BASIC -.-> IMAGING
    IMAGING -.-> CONTINUOUS
    IMAGING -.-> GROUND
    BASIC -.-> LOSCOMM
    BASIC -.-> CONJUNCTION
    BASIC -.-> MAXRANGE
    
    IMAGING -.multiple inheritance.-> RSO_MODELS
    
    style ABSTRACT fill:#f0f0f0
    style BASIC fill:#e8f4f8
    style IMAGING fill:#fff4e1
    style LOSCOMM fill:#e8f4e8
    style CONJUNCTION fill:#e8f4e8
    style MAXRANGE fill:#e8f4e8
```

**Diagram: DynamicsModel Class Hierarchy**

**Core Classes:**
- **`DynamicsModel`**: Abstract base requiring `_setup_dynamics_objects()` implementation [src/bsk_rl/sim/dyn/base.py:40-123]()
- **`BasicDynamicsModel`**: Implements standard spacecraft components including spacecraft hub, gravity, drag, reaction wheels, thrusters, solar panels, battery, and power system [src/bsk_rl/sim/dyn/base.py:125-738]()
- **`ImagingDynModel`**: Adds imaging instrument, transmitter, and partitioned storage unit for downlink scenarios
- **`GroundStationDynModel`**: Enables ground station access checking for data downlink

**Relative Motion Classes** (see [Relative Motion Dynamics](#7.3)):
- **`LOSCommDynModel`**: Adds line-of-sight visibility checking between satellites [src/bsk_rl/sim/dyn/relative_motion.py:13-65]()
- **`ConjunctionDynModel`**: Detects collisions between satellites [src/bsk_rl/sim/dyn/relative_motion.py:67-135]()
- **`MaxRangeDynModel`**: Enforces maximum range constraints from a chief satellite [src/bsk_rl/sim/dyn/relative_motion.py:137-221]()

Satellites use multiple inheritance to combine capabilities. For example, a satellite with ground station access and inter-satellite communication would use:
```python
class FullFeaturedDynModel(GroundStationDynModel, LOSCommDynModel):
    pass
```

**Sources:** [src/bsk_rl/sim/dyn/base.py:40-746](), [src/bsk_rl/sim/dyn/relative_motion.py:1-229](), [tests/integration/sim/test_int_dynamics.py:9-10]()

---

## Dynamics Model Lifecycle and Setup

Each `DynamicsModel` is instantiated when the simulator is created (at environment reset). The initialization process follows a structured pattern:

```mermaid
sequenceDiagram
    participant Sim as Simulator.__init__()
    participant Sat as Satellite.set_dynamics()
    participant Dyn as DynamicsModel.__init__()
    participant Setup as _setup_dynamics_objects()
    participant Modules as Basilisk Modules
    
    Sim->>Sat: set_dynamics(sim_rate)
    Sat->>Dyn: __init__(satellite, dyn_rate)
    
    Note over Dyn: Create process and task
    Dyn->>Dyn: CreateNewProcess("DynamicsProcess{name}")
    Dyn->>Dyn: CreateNewTask("DynamicsTask{name}", dyn_rate)
    
    Note over Dyn: Check world compatibility
    Dyn->>Dyn: Verify _requires_world()
    
    Dyn->>Setup: _setup_dynamics_objects(**sat_args)
    
    Setup->>Modules: setup_spacecraft_hub()
    Setup->>Modules: setup_drag_effector()
    Setup->>Modules: setup_reaction_wheel_dyn_effector()
    Setup->>Modules: setup_thruster_dyn_effector()
    Setup->>Modules: setup_simple_nav_object()
    Setup->>Modules: setup_eclipse_object()
    Setup->>Modules: setup_solar_panel()
    Setup->>Modules: setup_battery()
    Setup->>Modules: setup_power_sink()
    
    Note over Modules: Each setup function creates<br/>Basilisk modules and adds<br/>them to the task
```

**Diagram: DynamicsModel Initialization Sequence**

The `__init__` method [src/bsk_rl/sim/dyn/base.py:48-86]():
1. Validates that the `WorldModel` meets requirements via `_requires_world()` [src/bsk_rl/sim/dyn/base.py:43-46]()
2. Creates a dedicated Basilisk process and task for this satellite
3. Calls `_setup_dynamics_objects()` with satellite arguments from `sat_args`

The `_setup_dynamics_objects()` method chains setup functions that create and configure Basilisk modules. Each setup function:
- Creates a Basilisk module instance (e.g., `spacecraft.Spacecraft()`, `simpleBattery.SimpleBattery()`)
- Configures the module with parameters from `sat_args` using the `@default_args` decorator [src/bsk_rl/sim/dyn/base.py:309-335]()
- Subscribes to input messages from other modules
- Adds the module to the task via `simulator.AddModelToTask()`

**Sources:** [src/bsk_rl/sim/dyn/base.py:48-86](), [src/bsk_rl/sim/dyn/base.py:296-308](), [src/bsk_rl/sim/dyn/base.py:309-388]()

---

## Satellite Arguments and Configuration

Dynamics models are configured via `sat_args`, a dictionary of parameters passed from the `Satellite` to the `DynamicsModel`. The `@default_args` decorator enables hierarchical defaults:

```mermaid
graph LR
    subgraph "Satellite Configuration Flow"
        CLASS["Satellite.default_sat_args()"]
        INSTANCE["Satellite.__init__(sat_args={...})"]
        GENERATOR["sat_args_generator"]
        RUNTIME["DynamicsModel setup functions"]
        
        CLASS -->|"Class-level defaults"| GENERATOR
        INSTANCE -->|"Instance overrides"| GENERATOR
        GENERATOR -->|"Merged dict"| RUNTIME
    end
    
    subgraph "Setup Function Pattern"
        DECORATOR["@default_args(param=value)"]
        FUNCTION["setup_spacecraft_hub(param, **kwargs)"]
        
        DECORATOR -.annotates.-> FUNCTION
    end
```

**Diagram: Satellite Argument Resolution**

Example setup function pattern [src/bsk_rl/sim/dyn/base.py:309-335]():
```python
@default_args(
    mass=330,
    width=1.38,
    depth=1.04,
    height=1.58,
    sigma_init=lambda: random_tumble(maxSpinRate=0.0001)[0],
    omega_init=lambda: random_tumble(maxSpinRate=0.0001)[1],
    rN=None,
    vN=None,
    oe=random_orbit,
    mu=orbitalMotion.MU_EARTH * 1e9,
)
def setup_spacecraft_hub(
    self,
    mass: float,
    width: float,
    ...
) -> None:
```

The `@default_args` decorator:
- Registers default values for parameters
- Supports callable defaults (lambdas) for randomization
- Merges with `sat_args` dictionary at runtime
- Enables parameter inheritance in subclasses

**Common Satellite Arguments:**

| Parameter | Type | Purpose | Default |
|-----------|------|---------|---------|
| `oe` | tuple or callable | Orbital elements (a, e, i, Ω, ω, f) | `random_orbit` |
| `rN`, `vN` | array or None | Initial position/velocity (alternative to `oe`) | None |
| `mass` | float | Spacecraft mass [kg] | 330 |
| `batteryStorageCapacity` | float | Battery capacity [W·s] | 80.0 * 3600 |
| `storedCharge_Init` | float | Initial battery charge [W·s] | random(30-70 W·hr) |
| `wheelSpeeds` | array | Initial reaction wheel speeds [rpm] | random(-1500, 1500) |
| `maxWheelSpeed` | float | RW failure speed [rpm] | inf |
| `dataStorageCapacity` | float | Data storage capacity [bits] | varies by model |

**Sources:** [src/bsk_rl/sim/dyn/base.py:309-388](), [src/bsk_rl/sim/dyn/base.py:639-669](), [tests/integration/sim/test_int_dynamics.py:24-54]()

---

## Aliveness Checking System

Dynamics models implement "aliveness checkers"—methods decorated with `@aliveness_checker` that return `False` when a satellite has failed. This system enables termination conditions based on physics violations:

```mermaid
graph TB
    subgraph "Aliveness Checker Pattern"
        DECORATOR["@aliveness_checker"]
        METHOD["altitude_valid()<br/>rw_speeds_valid()<br/>battery_valid()<br/>..."]
        
        DECORATOR -.decorates.-> METHOD
    end
    
    subgraph "Checking Flow"
        IS_ALIVE["dynamics.is_alive()"]
        CHECK_FUNC["check_aliveness_checkers()"]
        METHODS["Calls all @aliveness_checker methods"]
        RESULT["Returns False if any fail"]
        
        IS_ALIVE --> CHECK_FUNC
        CHECK_FUNC --> METHODS
        METHODS --> RESULT
    end
    
    subgraph "Environment Integration"
        STEP["env.step()"]
        SATELLITE["satellite.is_alive()"]
        DYNAMICS["dynamics.is_alive()"]
        TERMINATE["Set terminated=True"]
        
        STEP --> SATELLITE
        SATELLITE --> DYNAMICS
        DYNAMICS -->|"False"| TERMINATE
    end
```

**Diagram: Aliveness Checker System**

**Built-in Aliveness Checkers in `BasicDynamicsModel`** [src/bsk_rl/sim/dyn/base.py:501-679]():
- **`altitude_valid()`**: Checks altitude > 200 km above Earth's surface [src/bsk_rl/sim/dyn/base.py:501-507]()
- **`rw_speeds_valid()`**: Checks no reaction wheel exceeds `maxWheelSpeed` [src/bsk_rl/sim/dyn/base.py:547-554]()
- **`battery_valid()`**: Checks battery charge > 0 [src/bsk_rl/sim/dyn/base.py:671-679]()

**Relative Motion Aliveness Checkers** [src/bsk_rl/sim/dyn/relative_motion.py:82-220]():
- **`conjunction_valid()`**: Returns `False` if satellite has collided [src/bsk_rl/sim/dyn/relative_motion.py:82-86]()
- **`range_valid()`**: Returns `False` if deputy exceeds `max_range_radius` from chief [src/bsk_rl/sim/dyn/relative_motion.py:152-155]()

The `is_alive()` method [src/bsk_rl/sim/dyn/base.py:103-109]() calls `check_aliveness_checkers()`, which iterates through all methods decorated with `@aliveness_checker` and returns `False` if any fail. This enables composable failure conditions through multiple inheritance.

**Sources:** [src/bsk_rl/sim/dyn/base.py:103-109](), [src/bsk_rl/sim/dyn/base.py:501-679](), [src/bsk_rl/sim/dyn/relative_motion.py:82-86](), [src/bsk_rl/sim/dyn/relative_motion.py:152-155]()

---

## Event System

The `Simulator` inherits Basilisk's event system, which allows condition-action pairs to trigger during simulation:

```mermaid
graph LR
    subgraph "Event Creation"
        CREATE["simulator.createNewEvent()"]
        PARAMS["event_name<br/>rate<br/>conditionFunction<br/>actionFunction<br/>terminal"]
        
        CREATE --> PARAMS
    end
    
    subgraph "Event Execution"
        STEP["ExecuteSimulation()"]
        CHECK["Basilisk checks conditions<br/>at specified rate"]
        TRIGGER["If condition True,<br/>execute action"]
        TERM["If terminal=True,<br/>stop simulation"]
        
        STEP --> CHECK
        CHECK --> TRIGGER
        TRIGGER --> TERM
    end
    
    subgraph "Event Management"
        DELETE["delete_event(name)"]
        CLEANUP["Removes from eventMap<br/>and eventList"]
        
        DELETE --> CLEANUP
    end
```

**Diagram: Simulator Event System**

The event system is used for:

**1. Step Duration Limiting** [src/bsk_rl/sim/simulator.py:137-149]():
```python
self.createNewEvent(
    "max_step_duration",
    mc.sec2nano(self.sim_rate),
    True,
    conditionFunction=lambda sim: sim.sim_time >= step_end_time,
    actionFunction=lambda sim: sim.logger.info("Max step duration reached"),
    terminal=True,
)
```

**2. Conjunction Detection** [src/bsk_rl/sim/dyn/relative_motion.py:100-134]():
- Checks if distance between satellites is below `conjunction_radius`
- Sets `satellite.dynamics.conjunctions` list
- Terminates simulation

**3. Range Violation Detection** [src/bsk_rl/sim/dyn/relative_motion.py:199-220]():
- Checks if deputy satellite exceeds `max_range_radius` from chief
- Sets `satellite.dynamics.out_of_ranges` list
- Terminates simulation

**Event Cleanup:**
The `delete_event()` method [src/bsk_rl/sim/simulator.py:153-162]() removes events from the event map and event list. This is critical for performance—Basilisk processes all events in `eventList` at each step, even inactive ones. Events that are no longer needed (like a completed `max_step_duration` check) should be deleted.

**Sources:** [src/bsk_rl/sim/simulator.py:137-162](), [src/bsk_rl/sim/dyn/relative_motion.py:100-134](), [src/bsk_rl/sim/dyn/relative_motion.py:199-220]()

---

## State Properties and Data Access

`DynamicsModel` classes expose spacecraft state through properties that read from Basilisk message outputs:

```mermaid
graph TB
    subgraph "State Property Pattern"
        PROPERTY["@property<br/>def r_BN_N(self)"]
        READ["self.scObject.scStateOutMsg.read()"]
        FIELD["message.r_BN_N"]
        
        PROPERTY --> READ
        READ --> FIELD
    end
    
    subgraph "Coordinate Frame Properties"
        RBN["r_BN_N: position in inertial frame"]
        RBP["r_BN_P: position in planet frame"]
        VBN["v_BN_N: velocity in inertial frame"]
        VBP["v_BN_P: velocity in planet frame"]
        
        TRANSFORM["Transformations using<br/>world.PN matrix"]
        
        RBN --> TRANSFORM
        TRANSFORM --> RBP
        VBN --> TRANSFORM
        TRANSFORM --> VBP
    end
    
    subgraph "Derived Properties"
        OES["Orbital elements:<br/>semi_major_axis<br/>eccentricity<br/>inclination<br/>..."]
        CACHE["Cached per sim_time<br/>to avoid redundant<br/>rv2elem() calls"]
        
        OES --> CACHE
    end
```

**Diagram: State Property Access Pattern**

**Kinematic Properties** [src/bsk_rl/sim/dyn/base.py:152-212]():
- **`sigma_BN`**: Body attitude MRP relative to inertial frame
- **`BN`**: Body to inertial rotation matrix (from MRP)
- **`omega_BN_B`**: Body angular velocity in body frame [rad/s]
- **`r_BN_N`**, **`v_BN_N`**: Position and velocity in inertial frame [m, m/s]
- **`r_BN_P`**, **`v_BN_P`**: Position and velocity in planet frame [m, m/s]
- **`BP`**: Body to planet rotation matrix
- **`HN`**: Hill frame to inertial rotation matrix

**Orbital Element Properties** [src/bsk_rl/sim/dyn/base.py:214-274]():
- **`semi_major_axis`**, **`eccentricity`**, **`inclination`**
- **`ascending_node`**, **`argument_of_periapsis`**, **`true_anomaly`**
- **`beta_angle`**: Angle between orbit normal and sun direction

These properties use caching via `_compute_oes()` [src/bsk_rl/sim/dyn/base.py:214-222]() to avoid redundant `rv2elem()` calls within a single simulation step.

**Power and Actuator Properties** [src/bsk_rl/sim/dyn/base.py:276-294]():
- **`battery_charge`**, **`battery_charge_fraction`**: Battery state [W·s]
- **`wheel_speeds`**, **`wheel_speeds_fraction`**: Reaction wheel speeds [rad/s]

**Imaging Properties** (in `ImagingDynModel`):
- **`storage_level`**, **`storage_level_fraction`**: Data storage state [bits]

**Sources:** [src/bsk_rl/sim/dyn/base.py:152-294](), [src/bsk_rl/sim/dyn/base.py:214-222]()

---

## Integration with Basilisk Process/Task System

Basilisk uses a multi-level process/task hierarchy to organize simulation execution. Each `DynamicsModel` creates its own process and task:

```mermaid
graph TB
    subgraph "Basilisk Simulation Structure"
        SIM["Simulator<br/>(SimBaseClass)"]
        
        subgraph "Dynamics Processes (Priority 200)"
            PROC1["DynamicsProcessSat1"]
            PROC2["DynamicsProcessSat2"]
            
            TASK1["DynamicsTaskSat1<br/>(rate = dyn_rate)"]
            TASK2["DynamicsTaskSat2<br/>(rate = dyn_rate)"]
            
            PROC1 --> TASK1
            PROC2 --> TASK2
        end
        
        subgraph "FSW Processes (Priority 100)"
            FSW_PROC1["FSWProcessSat1"]
            FSW_PROC2["FSWProcessSat2"]
            
            FSW_TASK1["FSWTaskSat1"]
            FSW_TASK2["FSWTaskSat2"]
        end
        
        subgraph "Models Added to Tasks"
            SC1["spacecraft.Spacecraft"]
            DRAG1["facetDragDynamicEffector"]
            RW1["reactionWheelStateEffector"]
            BATTERY1["simpleBattery"]
            
            TASK1 -.AddModelToTask.-> SC1
            TASK1 -.AddModelToTask.-> DRAG1
            TASK1 -.AddModelToTask.-> RW1
            TASK1 -.AddModelToTask.-> BATTERY1
        end
        
        SIM --> PROC1
        SIM --> PROC2
        SIM --> FSW_PROC1
        SIM --> FSW_PROC2
    end
```

**Diagram: Basilisk Process/Task Organization**

**Process Creation** [src/bsk_rl/sim/dyn/base.py:76-82]():
```python
dyn_proc_name = "DynamicsProcess" + self.satellite.name
self.dyn_proc = self.simulator.CreateNewProcess(dyn_proc_name, priority)
self.task_name = "DynamicsTask" + self.satellite.name
self.dyn_proc.addTask(
    self.simulator.CreateNewTask(self.task_name, macros.sec2nano(self.dyn_rate))
)
```

Each satellite gets:
- A dedicated **process** at priority 200 (dynamics) or 100 (FSW)
- A **task** within that process at a specified rate (typically `sim_rate`)
- All Basilisk modules are added to the task via `AddModelToTask(task_name, module, ModelPriority=...)`

**Model Priority:** Within a task, models execute in order of `ModelPriority`. Typical priorities:
- Spacecraft hub: 2000
- Drag effector: 999
- Reaction wheel effector: 997
- Navigation: 1400
- Solar panel: 898
- Battery: 799

This ensures proper data flow (e.g., spacecraft state is updated before navigation reads it).

**Sources:** [src/bsk_rl/sim/dyn/base.py:76-82](), [src/bsk_rl/sim/dyn/base.py:383-385](), [src/bsk_rl/sim/dyn/base.py:483-485]()

---

## Multiple Inheritance and Mixin Pattern

Dynamics models use multiple inheritance to compose capabilities. The order of base classes matters for method resolution:

```mermaid
graph TB
    subgraph "Typical Inheritance Pattern"
        CUSTOM["Custom Satellite"]
        MULTI["Multiple Capability Mixins"]
        IMAGING["ImagingDynModel"]
        BASIC["BasicDynamicsModel"]
        BASE["DynamicsModel"]
        
        CUSTOM -.inherits.-> MULTI
        MULTI -.inherits.-> IMAGING
        IMAGING -.inherits.-> BASIC
        BASIC -.inherits.-> BASE
    end
    
    subgraph "Setup Chain"
        SETUP_CUSTOM["custom._setup_dynamics_objects()"]
        SETUP_MULTI["mixin._setup_dynamics_objects()"]
        SETUP_IMG["ImagingDynModel._setup_dynamics_objects()"]
        SETUP_BASIC["BasicDynamicsModel._setup_dynamics_objects()"]
        
        SETUP_CUSTOM -->|super()| SETUP_MULTI
        SETUP_MULTI -->|super()| SETUP_IMG
        SETUP_IMG -->|super()| SETUP_BASIC
    end
```

**Diagram: Multiple Inheritance Method Resolution**

Example from tests [tests/integration/sim/test_int_dynamics.py:9-10]():
```python
class FullFeaturedDynModel(GroundStationDynModel, LOSCommDynModel):
    pass
```

This creates a dynamics model with both ground station access and inter-satellite line-of-sight checking capabilities.

**Method Resolution Order (MRO):**
Python's C3 linearization determines the order in which base class methods are called. For dynamics models:
1. Custom class methods
2. Leftmost mixin `_setup_dynamics_objects()`
3. Next mixin's `_setup_dynamics_objects()`
4. `ImagingDynModel` or `BasicDynamicsModel` `_setup_dynamics_objects()`
5. Finally `DynamicsModel` (abstract base)

Each implementation calls `super()._setup_dynamics_objects(**kwargs)` to ensure the entire chain executes.

**World Model Requirements:**
The `_requires_world()` class method [src/bsk_rl/sim/dyn/base.py:43-46]() specifies minimum world model types. During initialization, the constructor verifies compatibility [src/bsk_rl/sim/dyn/base.py:69-74]():
```python
for required in self._requires_world():
    if not issubclass(type(self.simulator.world), required):
        raise TypeError(...)
```

For example, `BasicDynamicsModel` requires `BasicWorldModel`, and `GroundStationDynModel` requires `GroundStationWorldModel` [tests/unittest/sim/test_dynamics.py:39-40](), [tests/unittest/sim/test_dynamics.py:370-371]().

**Sources:** [src/bsk_rl/sim/dyn/base.py:43-74](), [tests/integration/sim/test_int_dynamics.py:9-10](), [tests/unittest/sim/test_dynamics.py:279-281]()

---

## Storage Initialization and Validation

Dynamics models with data storage (imaging satellites) or batteries can be initialized with specific charge levels. Warnings are logged if initial values are incompatible with capacity:

**Battery Initialization** [src/bsk_rl/sim/dyn/base.py:639-669]():
```python
@default_args(
    batteryStorageCapacity=80.0 * 3600.0,
    storedCharge_Init=lambda: np.random.uniform(30.0 * 3600.0, 70.0 * 3600.0),
)
def setup_battery(
    self,
    batteryStorageCapacity: float,
    storedCharge_Init: float,
    ...
) -> None:
    self.powerMonitor = simpleBattery.SimpleBattery()
    self.powerMonitor.storageCapacity = batteryStorageCapacity
    if storedCharge_Init > batteryStorageCapacity or storedCharge_Init < 0:
        self.logger.warning(
            f"Battery initial charge {storedCharge_Init} incompatible..."
        )
    self.powerMonitor.storedCharge_Init = storedCharge_Init
```

**Data Storage Initialization:**
Similar logic exists for `ImagingDynModel.setup_storage_unit()` [tests/unittest/sim/test_dynamics.py:339-366]() and `ContinuousImagingDynModel.setup_storage_unit()` [tests/unittest/sim/test_dynamics.py:395-422]().

Test cases verify this behavior [tests/integration/sim/test_int_dynamics.py:13-97]():
- If `storageInit > dataStorageCapacity` or `storageInit < 0`, storage is reset to 0
- Otherwise, storage is initialized to the specified level

**Sources:** [src/bsk_rl/sim/dyn/base.py:639-669](), [tests/integration/sim/test_int_dynamics.py:13-97](), [tests/unittest/sim/test_dynamics.py:190-213]()

---

## Summary

The Simulation Backend provides a structured interface to Basilisk, enabling:
- **Modular spacecraft definitions** via composable `DynamicsModel` classes
- **Physics-based failure detection** through the aliveness checker system
- **Event-driven termination** for collisions, range violations, and step limits
- **Hierarchical configuration** with `@default_args` and `sat_args`
- **Efficient state access** via cached properties

For detailed information on specific components, see:
- [Simulator and Basilisk Integration](#7.1)
- [Dynamics Models](#7.2)
- [Relative Motion Dynamics](#7.3)
- [Flight Software Models](#7.4)
- [World Models](#7.5)

**Sources:** [src/bsk_rl/sim/simulator.py:1-184](), [src/bsk_rl/sim/dyn/base.py:1-746](), [src/bsk_rl/sim/dyn/relative_motion.py:1-229]()

---

