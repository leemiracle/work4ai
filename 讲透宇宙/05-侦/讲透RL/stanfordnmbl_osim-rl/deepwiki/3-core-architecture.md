<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 3 Core Architecture · fetched 2026-12-07 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/submission.py](examples/submission.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

This document explains the foundational three-layer architecture of osim-rl. The system is structured as a stack where each layer builds upon the previous one:

1. **OpenSim Integration Layer** (`OsimModel`) - wraps the OpenSim C++ physics engine
2. **Gym Interface Layer** (`OsimEnv`) - provides OpenAI Gym compatibility
3. **Environment Implementations** - concrete environments for specific challenges

For detailed information about specific subsystems, see:
- OpenSim model details: [OsimModel: OpenSim Integration](#3.1)
- Gym interface specifics: [OsimEnv: Gym Interface](#3.2)
- Observation construction: [Observation Space Construction](#3.3)
- Action/muscle control: [Action Space and Muscle Control](#3.4)
- Specific environments: [Environments Reference](#4)

---

## Three-Layer Architecture Overview

The osim-rl framework implements a clean separation of concerns through three architectural layers, each defined in [osim/env/osim.py]().

```mermaid
graph TB
    subgraph "Layer 3: Environment Implementations"
        L2M2019["L2M2019Env<br/>(NeurIPS 2019)<br/>lines 367-879"]
        L2Run["L2RunEnv<br/>(NIPS 2017)"]
        Prosthetics["ProstheticsEnv<br/>(NIPS 2018)"]
        Arm2D["Arm2DEnv<br/>(Tutorial)"]
    end
    
    subgraph "Layer 2: Gym Interface"
        OsimEnv["OsimEnv<br/>lines 266-360<br/>• reset() → observation<br/>• step(action) → obs, reward, done, info<br/>• get_observation()<br/>• get_reward() [abstract]<br/>• is_done() [abstract]"]
    end
    
    subgraph "Layer 1: OpenSim Integration"
        OsimModel["OsimModel<br/>lines 19-257<br/>• load model from .osim<br/>• actuate(action)<br/>• integrate()<br/>• compute_state_desc()<br/>• get_state() / set_state()"]
    end
    
    subgraph "External Dependencies"
        GymEnv["gym.Env<br/>OpenAI Gym"]
        OpenSimCpp["opensim.Model<br/>OpenSim C++ API"]
        OsimFiles[".osim Model Files<br/>gait14dof22musc_20170320.osim<br/>gait9dof18musc.osim<br/>arm2dof6musc.osim"]
    end
    
    L2M2019 --> OsimEnv
    L2Run --> OsimEnv
    Prosthetics --> OsimEnv
    Arm2D --> OsimEnv
    
    OsimEnv --> OsimModel
    OsimEnv -.implements.-> GymEnv
    
    OsimModel --> OpenSimCpp
    OsimModel --> OsimFiles
```

**Sources:** [osim/env/osim.py:19-879](), [README.md:52-59]()

---

## Layer 1: OpenSim Integration (`OsimModel`)

The `OsimModel` class [osim/env/osim.py:19-257]() encapsulates all OpenSim-specific operations, isolating the physics engine from higher-level abstractions.

### Primary Responsibilities

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| Model Loading | `__init__(model_path, visualize, integrator_accuracy)` | Loads `.osim` file, initializes OpenSim model |
| State Management | `reset()`, `get_state()`, `set_state(state)` | Initialize, save, and restore simulation states |
| Muscle Actuation | `actuate(action)`, `set_activations(activations)` | Apply muscle excitations via `PrescribedController` |
| Time Integration | `integrate()`, `reset_manager()` | Advance simulation by `stepsize` (default 0.01s) |
| State Description | `compute_state_desc()`, `get_state_desc()` | Extract comprehensive state information |

### Key Attributes

```python
# From osim/env/osim.py:20-35
stepsize = 0.01                    # Integration timestep (seconds)
model = None                       # opensim.Model instance
state = None                       # opensim.State instance
muscleSet = None                   # Model muscles
bodySet = None                     # Model bodies
jointSet = None                    # Model joints
brain = None                       # opensim.PrescribedController
integrator_accuracy = 5e-5         # Integration accuracy tolerance
```

### State Description Structure

The `compute_state_desc()` method [osim/env/osim.py:122-192]() returns a nested dictionary containing:

- `joint_pos`, `joint_vel`, `joint_acc` - Joint coordinate values
- `body_pos`, `body_vel`, `body_acc` - Body positions/velocities in ground frame
- `body_pos_rot`, `body_vel_rot`, `body_acc_rot` - Body rotations (XYZ Euler angles)
- `forces` - Force element outputs (e.g., ground reaction forces)
- `muscles` - Per-muscle activation, fiber length, velocity, force
- `markers` - Marker positions/velocities/accelerations
- `misc` - Mass center position/velocity/acceleration

**Sources:** [osim/env/osim.py:19-257]()

---

## Layer 2: Gym Interface (`OsimEnv`)

The `OsimEnv` class [osim/env/osim.py:266-360]() bridges `OsimModel` to the OpenAI Gym interface, making osim-rl compatible with standard reinforcement learning libraries.

### Abstract Base Class Pattern

`OsimEnv` is an abstract class that inherits from `gym.Env`. It provides the standard RL interface while leaving environment-specific logic to concrete subclasses:

```mermaid
graph LR
    subgraph "Abstract Methods (Must Override)"
        GetReward["get_reward()<br/>→ float"]
        IsDone["is_done()<br/>→ bool"]
    end
    
    subgraph "Implemented Methods"
        Reset["reset(project, obs_as_dict)<br/>→ observation"]
        Step["step(action, project, obs_as_dict)<br/>→ obs, reward, done, info"]
        GetObs["get_observation()<br/>→ vector"]
    end
    
    subgraph "Uses OsimModel"
        Actuate["osim_model.actuate(action)"]
        Integrate["osim_model.integrate()"]
        GetState["osim_model.get_state_desc()"]
    end
    
    Step --> Actuate
    Step --> Integrate
    Step --> GetState
    Step --> GetReward
    Step --> IsDone
    
    Reset --> GetObs
```

### Standard Gym Interface Methods

**`reset(project=True, obs_as_dict=True)`** [osim/env/osim.py:334-341]()
- Initializes `osim_model.state` to starting configuration
- Returns observation (as dict if `obs_as_dict=True`, else as vector)
- If `project=False`, returns raw `state_desc` instead

**`step(action, project=True, obs_as_dict=True)`** [osim/env/osim.py:343-356]()
- Calls `osim_model.actuate(action)` to set muscle excitations
- Calls `osim_model.integrate()` to advance simulation by one timestep
- Computes `reward = get_reward()` (subclass-specific)
- Checks `done = is_done() or (istep >= time_limit)` (subclass-specific termination)
- Returns `[observation, reward, done, info_dict]`

### Action and Observation Spaces

```python
# From osim/env/osim.py:307-312
action_space = ([0.0] * n_muscles, [1.0] * n_muscles)  # Muscle activations ∈ [0,1]
observation_space = (low_bounds, high_bounds)          # Environment-specific

# Converted to gym.spaces.Box via convert_to_gym()
action_space = gym.spaces.Box(low=0.0, high=1.0, shape=(n_muscles,))
observation_space = gym.spaces.Box(low=low_bounds, high=high_bounds)
```

**Sources:** [osim/env/osim.py:266-360](), [osim/env/utils/mygym.py]()

---

## Layer 3: Concrete Environment Implementations

Concrete environments inherit from `OsimEnv` and implement challenge-specific logic. The primary example is `L2M2019Env` [osim/env/osim.py:367-879]().

### Implementation Requirements

Each concrete environment must:

1. **Specify Model Path**: Set `self.model_path` to the `.osim` file
2. **Implement `get_reward()`**: Define reward calculation from `state_desc`
3. **Implement `is_done()`**: Define termination conditions
4. **Override `get_observation()`**: Project `state_desc` to observation vector
5. **Set Observation Space Size**: Define `get_observation_space_size()`

### Example: L2M2019Env Structure

```mermaid
graph TB
    Init["__init__(visualize, integrator_accuracy,<br/>difficulty, seed, report)"]
    
    LoadModel["load_model()<br/>• Sets model_path to gait14dof22musc_20170320.osim<br/>• Creates VTgtField for targets"]
    
    Reset["reset(project, seed, init_pose, obs_as_dict)<br/>• Sets initial pose (INIT_POSE)<br/>• Resets footstep counters<br/>• Calls vtgt.reset()"]
    
    Step["step(action, project, obs_as_dict)<br/>• Maps action via act2mus[22]<br/>• Calls super().step()<br/>• Updates footstep detection<br/>• Updates vtgt field"]
    
    GetReward["get_reward()<br/>• get_reward_1() for Round 1<br/>• get_reward_2() for Round 2<br/>• Computes R_alive + R_footstep"]
    
    IsDone["is_done()<br/>→ pelvis_height < 0.6"]
    
    GetObs["get_observation()<br/>• Flattens v_tgt_field (242 values)<br/>• Adds pelvis state (9 values)<br/>• Adds leg states (44 values each)<br/>Total: 339 values"]
    
    Init --> LoadModel
    LoadModel --> Reset
    Reset --> Step
    Step --> GetReward
    Step --> IsDone
    Step --> GetObs
```

### Available Environments

| Environment | Model File | DOF | Muscles | Purpose |
|------------|-----------|-----|---------|---------|
| `L2M2019Env` | `gait14dof22musc_20170320.osim` | 8 | 22 | NeurIPS 2019 locomotion challenge |
| `L2RunEnv` | `gait9dof18musc.osim` | 9 | 18 | NIPS 2017 running challenge |
| `ProstheticsEnv` | `gait14dof22musc_20170320.osim` | 14 | 19 | NIPS 2018 prosthetic control |
| `Arm2DEnv` | `arm2dof6musc.osim` | 2 | 6 | Tutorial environment |

**Sources:** [osim/env/osim.py:367-879](), [README.md:1-10]()

---

## Simulation Execution Flow

The following diagram shows the complete interaction flow during a typical simulation episode:

```mermaid
sequenceDiagram
    participant User
    participant L2M2019Env
    participant OsimEnv
    participant OsimModel
    participant OpenSim
    
    User->>L2M2019Env: env = L2M2019Env(visualize=True, difficulty=3)
    L2M2019Env->>OsimModel: __init__(model_path, visualize, integrator_accuracy)
    OsimModel->>OpenSim: opensim.Model(model_path)
    OsimModel->>OpenSim: model.initSystem()
    
    User->>L2M2019Env: observation = env.reset()
    L2M2019Env->>OsimModel: osim_model.reset()
    OsimModel->>OpenSim: model.initializeState()
    OsimModel->>OpenSim: model.equilibrateMuscles(state)
    L2M2019Env->>L2M2019Env: vtgt.reset()
    L2M2019Env->>L2M2019Env: get_observation()
    L2M2019Env-->>User: observation dict/vector
    
    User->>L2M2019Env: obs, reward, done, info = env.step(action)
    L2M2019Env->>L2M2019Env: action_mapped = [action[i] for i in act2mus]
    L2M2019Env->>OsimEnv: super().step(action_mapped)
    OsimEnv->>OsimModel: osim_model.actuate(action_mapped)
    OsimModel->>OpenSim: PrescribedController.prescribeControlForActuator()
    OsimEnv->>OsimModel: osim_model.integrate()
    OsimModel->>OpenSim: manager.integrate(stepsize * istep)
    OsimModel-->>OsimEnv: updated state
    OsimEnv->>OsimModel: get_state_desc()
    OsimModel->>OpenSim: model.realizeAcceleration(state)
    OsimModel->>OpenSim: read joints, bodies, muscles, forces
    OsimModel-->>OsimEnv: state_desc dict
    OsimEnv->>L2M2019Env: get_reward()
    L2M2019Env->>L2M2019Env: compute R_alive + R_footstep
    L2M2019Env-->>OsimEnv: reward
    OsimEnv->>L2M2019Env: is_done()
    L2M2019Env->>L2M2019Env: check pelvis_height < 0.6
    L2M2019Env-->>OsimEnv: done
    OsimEnv->>L2M2019Env: get_observation()
    L2M2019Env-->>User: obs, reward, done, info
```

**Sources:** [osim/env/osim.py:334-356](), [README.md:52-77](), [examples/sim_L2M2019_randomrun.py:1-34]()

---

## Usage Example

A complete simulation episode demonstrating the three-layer architecture:

```python
# From README.md:52-77 and examples/sim_L2M2019_randomrun.py
from osim.env import L2M2019Env

# Layer 3: Instantiate concrete environment
env = L2M2019Env(visualize=True, difficulty=3)
# → This creates OsimModel with gait14dof22musc_20170320.osim
# → OsimModel loads OpenSim model and initializes PrescribedController

# Layer 2: Reset (gym.Env interface)
observation = env.reset()
# → Calls osim_model.reset() to initialize state
# → Returns observation vector (339 values for L2M2019Env)

# Simulation loop
for i in range(200):
    # Layer 3: User controller
    action = env.action_space.sample()  # or my_controller(observation)
    
    # Layer 2: Step (gym.Env interface)
    observation, reward, done, info = env.step(action)
    # → Layer 1: osim_model.actuate(action) sets muscle excitations
    # → Layer 1: osim_model.integrate() advances physics by 0.01s
    # → Layer 3: get_reward() computes challenge-specific reward
    # → Layer 3: is_done() checks termination condition
    
    if done:
        break
```

**Sources:** [README.md:52-77](), [examples/sim_L2M2019_randomrun.py:1-34]()

---

## Key Design Principles

### Separation of Concerns

- **OsimModel**: Physics engine operations only, no RL logic
- **OsimEnv**: Standard RL interface, no OpenSim-specific code in public methods
- **Concrete Envs**: Challenge-specific reward/termination/observation logic

### State Management

The `state_desc` dictionary [osim/env/osim.py:122-192]() serves as the boundary between layers:
- OsimModel produces it from OpenSim state
- OsimEnv passes it to subclasses
- Concrete environments project it to observations

### Extensibility

New environments can be created by:
1. Inheriting from `OsimEnv`
2. Implementing three abstract methods: `get_reward()`, `is_done()`, `get_observation()`
3. Setting `model_path` to a `.osim` file

See [Creating Custom Environments](#10.2) for details.

**Sources:** [osim/env/osim.py:10-18](), [osim/env/osim.py:259-265]()

---

