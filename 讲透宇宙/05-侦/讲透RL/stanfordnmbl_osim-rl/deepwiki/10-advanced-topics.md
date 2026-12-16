<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 10 Advanced Topics · fetched 2026-12-07 -->

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)
- [tests/test.env.py](tests/test.env.py)
- [tests/test.manager.py](tests/test.manager.py)
- [tests/test.obstacles.py](tests/test.obstacles.py)
- [tests/test.rollback.py](tests/test.rollback.py)
- [tests/test.segfault.py](tests/test.segfault.py)
- [tests/test.simulation.py](tests/test.simulation.py)

</details>



## Purpose and Scope

This page covers advanced usage patterns for researchers and developers who need to extend osim-rl functionality beyond standard simulation workflows. Topics include state management for trajectory replay and error recovery, creating custom environments with new reward functions and observations, integrating experimental motion capture data, and modifying OpenSim model files.

For standard environment usage and basic simulation, see [Environments Reference](#4). For details on the control approaches available in the repository, see [Control Approaches](#8).

---

## Overview of Advanced Capabilities

The osim-rl framework provides four main extension points for advanced users:

| Capability | Primary Use Cases | Key Classes/Methods | Detail Page |
|------------|-------------------|---------------------|-------------|
| **State Management** | Trajectory replay, error recovery, parallel evaluation | `OsimModel.get_state()`, `OsimModel.set_state()` | [10.1](#10.1) |
| **Custom Environments** | New reward functions, novel observations, different tasks | Extend `OsimEnv`, override `get_reward()`, `is_done()` | [10.2](#10.2) |
| **Experimental Data** | Bootstrapping learning, validation, imitation | Motion capture from Schwartz 2008, Hamner 2013 | [10.3](#10.3) |
| **Model Modification** | New body geometries, muscle properties, joint constraints | `.osim` XML files, OpenSim API | [10.4](#10.4) |

**Sources:** [osim/env/osim.py:1-366](), [envs/target/v_tgt_field.py:1-372]()

---

## System Architecture for Advanced Usage

The following diagram shows how the advanced capabilities integrate with the core simulation system:

```mermaid
graph TB
    subgraph "Core System"
        OsimModel["OsimModel<br/>osim/env/osim.py:19-257"]
        OsimEnv["OsimEnv<br/>osim/env/osim.py:266-360"]
        OpenSimState["opensim.State<br/>C++ Object"]
    end
    
    subgraph "State Management (10.1)"
        GetState["get_state()<br/>:243-244"]
        SetState["set_state(state)<br/>:246-249"]
        StateStore["State Storage<br/>For Rollback"]
    end
    
    subgraph "Custom Environment (10.2)"
        CustomEnv["CustomEnv<br/>Extends OsimEnv"]
        GetReward["get_reward()<br/>Must Override"]
        IsDone["is_done()<br/>Must Override"]
        GetObs["get_observation()<br/>Optional Override"]
    end
    
    subgraph "Model Customization (10.4)"
        OsimFile[".osim XML Files<br/>models/"]
        ModelLoad["opensim.Model<br/>:42"]
        BodySet["model.getBodySet()"]
        MuscleSet["model.getMuscles()"]
        JointSet["model.getJointSet()"]
    end
    
    subgraph "Target System Example"
        VTgtField["VTgtField<br/>envs/target/v_tgt_field.py"]
        VTgtSink["VTgtSink<br/>Sink-based targets"]
        VTgtConst["VTgtConst<br/>Constant velocity"]
    end
    
    OsimModel --> OpenSimState
    OsimModel --> GetState
    OsimModel --> SetState
    GetState --> StateStore
    StateStore --> SetState
    
    OsimEnv --> OsimModel
    CustomEnv --> OsimEnv
    CustomEnv --> GetReward
    CustomEnv --> IsDone
    CustomEnv --> GetObs
    
    OsimFile --> ModelLoad
    ModelLoad --> OsimModel
    OsimModel --> BodySet
    OsimModel --> MuscleSet
    OsimModel --> JointSet
    
    VTgtField --> VTgtSink
    VTgtField --> VTgtConst
    CustomEnv -.can use.-> VTgtField
```

**Sources:** [osim/env/osim.py:19-360](), [envs/target/v_tgt_field.py:11-372]()

---

## State Management Workflow

The state management system allows precise control over simulation state through `opensim.State` objects:

```mermaid
sequenceDiagram
    participant User
    participant OsimEnv
    participant OsimModel
    participant Manager as "opensim.Manager"
    participant State as "opensim.State"
    
    User->>OsimEnv: reset()
    OsimEnv->>OsimModel: reset()
    OsimModel->>State: initializeState()
    
    User->>OsimModel: get_state()
    OsimModel->>State: opensim.State(self.state)
    State-->>User: state_copy
    Note over User: Store for later
    
    loop Simulation Steps
        User->>OsimEnv: step(action)
        OsimEnv->>OsimModel: actuate(action)
        OsimModel->>OsimModel: integrate()
        OsimModel->>Manager: integrate(time)
        Manager->>State: Update state
    end
    
    Note over User: Error or need rollback
    User->>OsimModel: set_state(state_copy)
    OsimModel->>State: self.state = state
    OsimModel->>Manager: reset_manager()
    Note over User: Continue from saved state
```

**Key Methods:**
- `OsimModel.get_state()` [osim/env/osim.py:243-244](): Returns a copy of the current `opensim.State` object
- `OsimModel.set_state(state)` [osim/env/osim.py:246-249](): Restores simulation to a previously saved state
- `OsimModel.reset_manager()` [osim/env/osim.py:230-233](): Reinitializes the integration manager after state changes

**Sources:** [osim/env/osim.py:230-257](), [tests/test.rollback.py:1-21]()

---

## Custom Environment Extension Points

Creating custom environments requires extending `OsimEnv` and implementing specific methods:

```mermaid
classDiagram
    class OsimEnv {
        +osim_model: OsimModel
        +action_space
        +observation_space
        +get_reward()* 
        +is_done() bool
        +get_observation() list
        +get_observation_dict() dict
        +reset() obs
        +step(action) tuple
        #load_model(path)
        #get_state_desc() dict
    }
    
    class L2M2019Env {
        +difficulty: int
        +vtgt: VTgtField
        +footstep: dict
        +get_reward() float
        +is_done() bool
        +get_observation() list[339]
        +update_footstep()
        +init_reward()
    }
    
    class CustomEnv {
        <<Your Implementation>>
        +get_reward() float
        +is_done() bool
        +get_observation() list
        +custom_logic()
    }
    
    OsimEnv <|-- L2M2019Env
    OsimEnv <|-- CustomEnv
    
    note for OsimEnv "Base class provides:<br/>- Model loading<br/>- State management<br/>- Step/reset interface"
    note for L2M2019Env "Example implementation:<br/>- Footstep rewards<br/>- VTgtField integration<br/>- 339-dim observation"
    note for CustomEnv "Must implement:<br/>- get_reward()<br/>- is_done()<br/>Optional:<br/>- get_observation()"
```

**Required Overrides:**
1. `get_reward()` [osim/env/osim.py:286-287](): Compute reward from current state
2. `is_done()` [osim/env/osim.py:289-290](): Determine episode termination

**Optional Overrides:**
1. `get_observation()` [osim/env/osim.py:320-323](): Transform `state_desc` to observation vector
2. `get_observation_space_size()` [osim/env/osim.py:328-329](): Define observation dimensionality
3. `load_model(model_path)` [osim/env/osim.py:297-312](): Custom model initialization

**Sources:** [osim/env/osim.py:266-360](), [osim/env/osim.py:367-878]()

---

## State Description Structure

All environments have access to a comprehensive state description through `get_state_desc()`:

```mermaid
graph LR
    subgraph "State Description Dictionary"
        StateDesc["state_desc<br/>(dict)"]
        
        subgraph "Joint Data"
            JointPos["joint_pos<br/>{name: [values]}"]
            JointVel["joint_vel<br/>{name: [values]}"]
            JointAcc["joint_acc<br/>{name: [values]}"]
        end
        
        subgraph "Body Data"
            BodyPos["body_pos<br/>{name: [x,y,z]}"]
            BodyVel["body_vel<br/>{name: [vx,vy,vz]}"]
            BodyPosRot["body_pos_rot<br/>{name: [rx,ry,rz]}"]
        end
        
        subgraph "Muscle Data"
            Muscles["muscles<br/>{name: dict}"]
            Activation["activation"]
            FiberLength["fiber_length"]
            FiberVelocity["fiber_velocity"]
            FiberForce["fiber_force"]
        end
        
        subgraph "Force Data"
            Forces["forces<br/>{name: [values]}"]
        end
        
        subgraph "Marker Data"
            Markers["markers<br/>{name: dict}"]
            MarkerPos["pos: [x,y,z]"]
            MarkerVel["vel: [vx,vy,vz]"]
        end
        
        subgraph "Miscellaneous"
            Misc["misc"]
            MassCenter["mass_center_pos"]
            MassCenterVel["mass_center_vel"]
        end
    end
    
    StateDesc --> JointPos
    StateDesc --> JointVel
    StateDesc --> JointAcc
    StateDesc --> BodyPos
    StateDesc --> BodyVel
    StateDesc --> BodyPosRot
    StateDesc --> Muscles
    StateDesc --> Forces
    StateDesc --> Markers
    StateDesc --> Misc
    
    Muscles --> Activation
    Muscles --> FiberLength
    Muscles --> FiberVelocity
    Muscles --> FiberForce
    
    Markers --> MarkerPos
    Markers --> MarkerVel
    
    Misc --> MassCenter
    Misc --> MassCenterVel
```

**Computation:** The state description is computed once per timestep and cached in `OsimModel.compute_state_desc()` [osim/env/osim.py:122-192](). Access through `get_state_desc()` [osim/env/osim.py:194-199]() returns the cached version.

**Sources:** [osim/env/osim.py:122-199]()

---

## OpenSim Model Component Access

`OsimModel` provides direct access to all OpenSim components:

| Component | Access Method | Returns | Common Use Cases |
|-----------|---------------|---------|------------------|
| Bodies | `get_body(name)` [osim/env/osim.py:206-207]() | `opensim.Body` | Position, velocity, transforms |
| Joints | `get_joint(name)` [osim/env/osim.py:209-210]() | `opensim.Joint` | Coordinate values, limits |
| Muscles | `get_muscle(name)` [osim/env/osim.py:212-213]() | `opensim.Muscle` | Activation, force, length |
| Markers | `get_marker(name)` [osim/env/osim.py:215-216]() | `opensim.Marker` | Motion capture points |
| Contact Geometry | `get_contact_geometry(name)` [osim/env/osim.py:218-219]() | `opensim.ContactGeometry` | Collision detection |
| Forces | `get_force(name)` [osim/env/osim.py:221-222]() | `opensim.Force` | Ground reaction forces |

**Component Sets:** Available as attributes on `OsimModel`:
- `muscleSet` [osim/env/osim.py:49]()
- `forceSet` [osim/env/osim.py:50]()
- `bodySet` [osim/env/osim.py:51]()
- `jointSet` [osim/env/osim.py:52]()
- `markerSet` [osim/env/osim.py:53]()
- `contactGeometrySet` [osim/env/osim.py:54]()

**Sources:** [osim/env/osim.py:49-222]()

---

## Creating Custom Target Systems

The `VTgtField` system demonstrates how to create custom task objectives:

```mermaid
graph TB
    subgraph "VTgtField System Architecture"
        VTgtField["VTgtField<br/>Main controller"]
        
        subgraph "Base Class"
            VTgt0["VTgt0<br/>Abstract base<br/>:230-309"]
            CreateMap["_generate_grid()<br/>Create coordinate grid"]
            GetVtgt["get_vtgt(xy)<br/>Query at position"]
            GetField["get_vtgt_field_local(pose)<br/>Get local field"]
        end
        
        subgraph "Implementations"
            VTgtSink["VTgtSink<br/>Sink targets<br/>:311-351"]
            VTgtConst["VTgtConst<br/>Constant velocity<br/>:353-371"]
        end
        
        subgraph "Interpolation"
            VtgtInterpX["vtgt_interp_x<br/>scipy.interpolate.interp2d"]
            VtgtInterpY["vtgt_interp_y<br/>scipy.interpolate.interp2d"]
        end
    end
    
    VTgtField --> VTgt0
    VTgt0 <|-- VTgtSink
    VTgt0 <|-- VTgtConst
    
    VTgt0 --> CreateMap
    VTgt0 --> GetVtgt
    VTgt0 --> GetField
    
    GetVtgt --> VtgtInterpX
    GetVtgt --> VtgtInterpY
    GetField --> VtgtInterpX
    GetField --> VtgtInterpY
```

**Key Design Patterns:**

1. **Grid-based Representation:** Velocity targets stored on 2D grid [envs/target/v_tgt_field.py:248-261]()
2. **Interpolation:** `scipy.interpolate.interp2d` for smooth queries [envs/target/v_tgt_field.py:328-329]()
3. **Local Frame Transform:** Convert global field to body-centric view [envs/target/v_tgt_field.py:270-308]()
4. **Version-based Difficulty:** Multiple target types (ver00-ver03) [envs/target/v_tgt_field.py:14-56]()

**Sources:** [envs/target/v_tgt_field.py:11-372]()

---

## Integration Testing Patterns

The repository includes several testing patterns useful for custom development:

```mermaid
graph LR
    subgraph "Test Categories"
        EnvTest["Environment Tests<br/>test.env.py"]
        RollbackTest["State Rollback<br/>test.rollback.py"]
        ManagerTest["Manager Tests<br/>test.manager.py"]
        ObstacleTest["Obstacles<br/>test.obstacles.py"]
    end
    
    subgraph "Test Patterns"
        ResetTest["Reset Validation<br/>Multiple resets"]
        ActionTest["Action Validation<br/>NaN detection<br/>Clipping"]
        StateTest["State Management<br/>Save/restore"]
        ComponentTest["Component Addition<br/>Dynamic bodies"]
    end
    
    EnvTest --> ResetTest
    EnvTest --> ActionTest
    RollbackTest --> StateTest
    ManagerTest --> ComponentTest
    ObstacleTest --> ComponentTest
```

**Common Test Patterns:**

1. **NaN Detection:** Actions are validated for NaN values [tests/test.env.py:12-13]()
2. **State Rollback:** Save state at step 30, restore at step 49 [tests/test.rollback.py:11-18]()
3. **Multiple Resets:** Test environment stability [tests/test.env.py:7-9]()
4. **Dynamic Components:** Add bodies/joints during simulation [tests/test.manager.py:31-48]()

**Sources:** [tests/test.env.py:1-25](), [tests/test.rollback.py:1-21](), [tests/test.manager.py:1-88]()

---

## Muscle Activation Management

Direct control of muscle activations is available for advanced scenarios:

| Method | Purpose | Signature | Notes |
|--------|---------|-----------|-------|
| `actuate(action)` | Standard control via `PrescribedController` | `action: list[float]` | Normal simulation path [osim/env/osim.py:92-104]() |
| `set_activations(activations)` | Direct state modification | `activations: list[float]` | Bypasses controller, resets manager [osim/env/osim.py:109-114]() |
| `get_activations()` | Query current activations | Returns `list[float]` | Read muscle states [osim/env/osim.py:119-120]() |

**Use Cases for Direct Activation:**
- Initializing from motion capture data
- Debugging muscle coordination
- Hybrid control with external optimizers

**Important:** `set_activations()` requires calling `reset_manager()` afterward [osim/env/osim.py:114]()

**Sources:** [osim/env/osim.py:92-120]()

---

## Custom Reward Function Example

The L2M2019 reward function illustrates multi-component reward design:

```mermaid
graph TB
    subgraph "L2M2019 Reward Components"
        TotalReward["Total Reward<br/>get_reward()"]
        
        subgraph "Continuous Rewards"
            Alive["R_alive<br/>+0.1 per step<br/>:776"]
            Effort["Effort Accumulation<br/>Σ(activation²)·dt<br/>:778-783"]
        end
        
        subgraph "Footstep Rewards (when new step)"
            FootstepBase["R_footstep_0<br/>weight · del_t<br/>:799"]
            VelDeviation["R_footstep_v<br/>-weight · ||Δv||<br/>:805"]
            EffortPenalty["R_footstep_e<br/>-weight · effort<br/>:808"]
        end
        
        subgraph "Success Bonus (Round 2)"
            TargetBonus["R_target<br/>+500 if target reached<br/>:875-882"]
        end
        
        subgraph "State Tracking"
            FootstepState["footstep dict<br/>n, new, r_contact, l_contact"]
            RewardState["d_reward dict<br/>weights, accumulators"]
        end
    end
    
    TotalReward --> Alive
    TotalReward --> Effort
    TotalReward --> FootstepBase
    TotalReward --> VelDeviation
    TotalReward --> EffortPenalty
    TotalReward --> TargetBonus
    
    FootstepBase --> FootstepState
    VelDeviation --> FootstepState
    EffortPenalty --> FootstepState
    
    Alive --> RewardState
    Effort --> RewardState
```

**Implementation Pattern:**
1. Initialize reward accumulators in `init_reward()` [osim/env/osim.py:741-760]()
2. Accumulate per-step values (effort, velocity deviation) [osim/env/osim.py:778-793]()
3. Compute rewards at footstep events [osim/env/osim.py:796-814]()
4. Add success bonuses at episode end [osim/env/osim.py:875-882]()

**Sources:** [osim/env/osim.py:741-882]()

---

## Integrator Accuracy Control

Simulation accuracy can be tuned through integrator settings:

```python
# Default accuracy
integrator_accuracy = 5e-5

# Initialize model with custom accuracy
model = OsimModel(model_path, visualize, integrator_accuracy=1e-5)

# Change accuracy after initialization
model.set_integrator_accuracy(1e-6)
```

**Trade-offs:**

| Accuracy | Simulation Speed | Stability | Use Cases |
|----------|------------------|-----------|-----------|
| `5e-5` (default) | Fast | Good | Training, exploration |
| `1e-5` | Medium | Better | Evaluation, testing |
| `1e-6` | Slow | Best | Validation, publication |

The integrator accuracy is set when creating the `opensim.Manager` [osim/env/osim.py:232]() and affects numerical integration precision.

**Sources:** [osim/env/osim.py:35-40](), [osim/env/osim.py:227-233]()

---

## Model Strength Modification

Muscle maximum isometric forces can be scaled for sensitivity analysis:

```mermaid
sequenceDiagram
    participant User
    participant OsimModel
    participant MuscleSet
    
    Note over OsimModel: Initialize with default forces
    OsimModel->>MuscleSet: Store maxforces[] from muscles
    
    User->>OsimModel: set_strength([0.8, 0.8, ..., 1.2])
    loop For each muscle
        OsimModel->>MuscleSet: setMaxIsometricForce(strength[i] * maxforces[i])
    end
    
    Note over User: Muscle i has 80% strength<br/>Muscle j has 120% strength
```

**Implementation:** The `set_strength(strength)` method [osim/env/osim.py:201-204]() accepts a multiplier array:
- `strength[i] = 1.0`: Normal muscle strength
- `strength[i] < 1.0`: Weakened muscle (e.g., fatigue, injury)
- `strength[i] > 1.0`: Strengthened muscle (e.g., training)

Original maximum forces are stored in `maxforces` list [osim/env/osim.py:67]() during initialization.

**Sources:** [osim/env/osim.py:37-68](), [osim/env/osim.py:201-204]()

---

## Summary of Extension Points

| Extension Point | Complexity | Required Knowledge | Documentation |
|-----------------|------------|-------------------|---------------|
| State Management | Low | Basic Python, OpenSim State | [10.1](#10.1) |
| Custom Rewards | Medium | Biomechanics, reward shaping | [10.2](#10.2) |
| New Observations | Medium | State description structure | [3.3](#3.3), [10.2](#10.2) |
| Target Systems | High | 2D fields, interpolation | [5](#5), [10.2](#10.2) |
| Model Files | High | XML, OpenSim components | [10.4](#10.4) |
| Experimental Data | Medium | Motion capture formats | [10.3](#10.3) |

**Next Steps:**
- For state management details and rollback examples, see [State Management and Rollback](#10.1)
- For step-by-step custom environment creation, see [Creating Custom Environments](#10.2)
- For model file structure and modification, see [OpenSim Model Details](#10.4)

**Sources:** [osim/env/osim.py:1-878](), [envs/target/v_tgt_field.py:1-372](), [tests/test.rollback.py:1-21]()

---

