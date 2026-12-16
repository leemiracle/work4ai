<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 1 Overview · fetched 2026-12-07 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/Gemfile](docs/Gemfile)
- [docs/_docs/quickstart.md](docs/_docs/quickstart.md)
- [docs/_includes/primary-nav-items.html](docs/_includes/primary-nav-items.html)
- [docs/index.html](docs/index.html)
- [docs/team/index.md](docs/team/index.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/submission.py](examples/submission.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



The `osim-rl` repository provides a reinforcement learning environment for controlling physiologically plausible musculoskeletal models in physics-based simulations. Built on top of OpenSim (a biomechanical physics engine), the repository enables training and evaluating controllers for human locomotion tasks. The primary use case is the NeurIPS 2019 "Learn to Move - Walk Around" challenge, though the framework supports multiple challenge environments and general musculoskeletal control research.

This page provides a high-level overview of the repository's architecture, components, and design principles. For installation and quickstart instructions, see [Getting Started](#2). For detailed architecture documentation, see [Core Architecture](#3).

---

## Repository Purpose and Scope

The `osim-rl` repository serves three primary purposes:

1. **Challenge Platform**: Hosts environments for machine learning competitions (NeurIPS 2019, NIPS 2018, NIPS 2017) where participants develop controllers for locomotion tasks
2. **Research Infrastructure**: Provides a standardized OpenAI Gym-compatible interface for musculoskeletal control research
3. **Integration Layer**: Wraps OpenSim C++ APIs in Python with RL-friendly abstractions

The repository does **not** implement reinforcement learning algorithms directly. Instead, it provides environments compatible with standard RL frameworks (keras-rl, stable-baselines, etc.). For specific RL implementations, see [Control Approaches](#8).

Sources: [README.md:1-11](), [docs/index.html:26-50]()

---

## System Architecture

### High-Level Component Structure

```mermaid
graph TB
    subgraph "User Layer"
        User["User Controller<br/>my_controller(obs)"]
        Examples["Example Scripts<br/>examples/*.py"]
    end
    
    subgraph "Environment Layer"
        L2M2019["L2M2019Env<br/>osim/env/osim.py:367"]
        L2Run["L2RunEnv"]
        Prosthetics["ProstheticsEnv"]
        Arm2D["Arm2DEnv"]
    end
    
    subgraph "Interface Layer"
        OsimEnv["OsimEnv<br/>osim/env/osim.py:266<br/>• reset() / step()<br/>• Gym compatibility<br/>• get_observation()<br/>• get_reward()"]
    end
    
    subgraph "Integration Layer"
        OsimModel["OsimModel<br/>osim/env/osim.py:19<br/>• Model loading<br/>• actuate(action)<br/>• integrate()<br/>• get_state_desc()"]
    end
    
    subgraph "Physics Engine"
        OpenSim["OpenSim C++ Library<br/>opensim.Model<br/>opensim.Manager<br/>opensim.State"]
    end
    
    subgraph "Support Systems"
        VTgtField["VTgtField<br/>envs/target/v_tgt_field.py:11<br/>Dynamic target generation"]
        HTTPClient["osim.http.client.Client<br/>Remote submission"]
        RedisService["OsimRlRedisService<br/>Parallel evaluation"]
    end
    
    User --> L2M2019
    User --> Examples
    Examples --> L2M2019
    Examples --> Arm2D
    Examples --> HTTPClient
    
    L2M2019 --> OsimEnv
    L2Run --> OsimEnv
    Prosthetics --> OsimEnv
    Arm2D --> OsimEnv
    
    OsimEnv --> OsimModel
    OsimModel --> OpenSim
    
    L2M2019 --> VTgtField
    
    User -.submission.-> HTTPClient
    User -.submission.-> RedisService
```

**Core Three-Layer Architecture**

The system follows a clean three-layer design pattern:

| Layer | Component | File | Responsibility |
|-------|-----------|------|----------------|
| **Integration** | `OsimModel` | [osim/env/osim.py:19-256]() | Wraps OpenSim C++ API, manages simulation state |
| **Interface** | `OsimEnv` | [osim/env/osim.py:266-366]() | Provides OpenAI Gym interface, abstract base for environments |
| **Environment** | `L2M2019Env`, etc. | [osim/env/osim.py:367+]() | Concrete task implementations with specific rewards/termination |

Sources: [osim/env/osim.py:1-366](), [README.md:25-77]()

---

## Challenge Environments

The repository includes four primary environments, each targeting different locomotion challenges:

```mermaid
graph LR
    subgraph "Environment Implementations"
        Arm2D["Arm2DEnv<br/>Tutorial<br/>2 DOF, 6 muscles"]
        L2Run["L2RunEnv<br/>NIPS 2017<br/>9 DOF, 18 muscles"]
        Prosthetics["ProstheticsEnv<br/>NIPS 2018<br/>14 DOF, 19 muscles"]
        L2M2019["L2M2019Env<br/>NeurIPS 2019<br/>8 DOF, 22 muscles"]
    end
    
    Arm2D -.progression.-> L2Run
    L2Run -.progression.-> Prosthetics
    Prosthetics -.progression.-> L2M2019
```

### Environment Comparison

| Environment | Challenge | Model Complexity | Primary Task | Difficulty Progression |
|-------------|-----------|------------------|--------------|------------------------|
| `Arm2DEnv` | Tutorial | 2 DOF, 6 muscles | Reach targets in 2D plane | Simple, educational |
| `L2RunEnv` | NIPS 2017 | 9 DOF, 18 muscles | Run forward as far as possible | 2D locomotion |
| `ProstheticsEnv` | NIPS 2018 | 14 DOF, 19 muscles | Control prosthetic leg for walking | Prosthetic-specific |
| `L2M2019Env` | NeurIPS 2019 | 8 DOF, 22 muscles | Follow velocity commands in 3D | Full 3D navigation |

**Key Features by Environment:**

- **`L2M2019Env`**: Most advanced environment with 3D model, dynamic velocity targets via `VTgtField`, two-round structure (Round 1: right-side targets, Round 2: omnidirectional navigation), and multi-component rewards
- **`ProstheticsEnv`**: Includes prosthetic leg model with velocity tracking objectives
- **`L2RunEnv`**: Original running challenge, distance-based reward
- **`Arm2DEnv`**: Simplified 2D arm for testing and education

Sources: [osim/env/osim.py:367-417](), [README.md:13-21]()

---

## Core Data Flow

```mermaid
sequenceDiagram
    participant User
    participant Env["L2M2019Env"]
    participant OsimEnv
    participant OsimModel
    participant OpenSim["OpenSim C++"]
    participant VTgt["VTgtField"]
    
    User->>Env: reset(seed, difficulty)
    Env->>OsimModel: reset()
    OsimModel->>OpenSim: initializeState()
    OpenSim-->>OsimModel: state
    Env->>VTgt: reset(version, seed)
    VTgt-->>Env: v_tgt_field
    Env->>Env: get_observation()
    Env-->>User: observation
    
    loop Simulation Step
        User->>Env: step(action)
        Env->>Env: action mapping (act2mus)
        Env->>OsimModel: actuate(action_mapped)
        OsimModel->>OpenSim: PrescribedController.setValue()
        Env->>OsimModel: integrate()
        OsimModel->>OpenSim: Manager.integrate()
        OpenSim-->>OsimModel: updated state
        OsimModel->>OsimModel: compute_state_desc()
        Env->>VTgt: update(pose)
        VTgt-->>Env: v_tgt_field, flag_new_target
        Env->>Env: get_reward()
        Env->>Env: is_done()
        Env-->>User: obs, reward, done, info
    end
```

**Step-by-Step Execution:**

1. **Initialization** (`reset()`): Creates OpenSim state, initializes muscles to equilibrium, sets initial pose, generates first velocity target
2. **Action Mapping**: Maps user action vector to muscle order expected by OpenSim model via `act2mus` array [osim/env/osim.py:396]()
3. **Actuation**: Sets muscle activation levels through OpenSim's `PrescribedController` [osim/env/osim.py:92-104]()
4. **Integration**: Advances physics simulation by one timestep (default 0.01s) [osim/env/osim.py:251-256]()
5. **State Description**: Computes comprehensive state including joint positions/velocities, body poses, muscle properties, forces [osim/env/osim.py:122-192]()
6. **Target Update**: Updates velocity target field and checks for target achievement [envs/target/v_tgt_field.py:161-219]()
7. **Reward Calculation**: Computes multi-component reward (alive, footstep, effort, velocity deviation) [osim/env/osim.py:761-823]()
8. **Termination Check**: Determines if episode should end (pelvis height < 0.6m) [osim/env/osim.py:586-588]()

Sources: [osim/env/osim.py:334-356](), [osim/env/osim.py:559-578]()

---

## Key System Components

### 1. OpenSim Integration (`OsimModel`)

The `OsimModel` class [osim/env/osim.py:19-256]() encapsulates all OpenSim-specific operations:

- **Model Loading**: Loads `.osim` model files from `osim/models/` directory
- **State Management**: Wraps `opensim.State` objects with `get_state()` / `set_state()` methods for rollback capability
- **Muscle Control**: Configures `PrescribedController` with constant functions, one per muscle
- **Physics Integration**: Manages `opensim.Manager` with configurable accuracy (default 5e-5)
- **State Description**: Extracts high-level descriptions (joint angles, muscle forces, body positions) from low-level OpenSim state

For detailed documentation, see [OsimModel: OpenSim Integration](#3.1).

### 2. Environment Interface (`OsimEnv`)

The `OsimEnv` base class [osim/env/osim.py:266-366]() provides OpenAI Gym compatibility:

- **Standard Methods**: `reset()`, `step()`, `render()` following Gym conventions
- **Action Space**: Muscle activations in [0, 1] range, size depends on model
- **Observation Space**: Vectorized or dictionary observations with configurable projection
- **Abstract Methods**: `get_reward()` and `is_done()` must be implemented by subclasses

For detailed documentation, see [OsimEnv: Gym Interface](#3.2).

### 3. Target Generation (`VTgtField`)

The `VTgtField` system [envs/target/v_tgt_field.py:11-228]() generates dynamic velocity targets:

- **Four Versions**: Progressive difficulty from constant velocity (v0) to full 360° navigation (v3)
- **Sink-Based Design**: Creates velocity fields that converge to target locations
- **Local Transformation**: Converts global velocity field to agent's body frame for observation
- **Target Achievement**: Detects when agent reaches target and generates new targets

For detailed documentation, see [Target Generation System](#5).

### 4. Submission Systems

Three methods for submitting solutions to challenges:

- **HTTP Client** [examples/submission.py:1-28](): Communicates with AIcrowd grading server via REST API
- **Redis Service**: High-throughput parallel evaluation with timeout handling
- **Docker Containers**: Package complete controller + environment for reproducible evaluation

For detailed documentation, see [Submission Systems](#7).

Sources: [osim/env/osim.py:19-366](), [envs/target/v_tgt_field.py:11-228](), [examples/submission.py:1-28]()

---

## Basic Usage Pattern

```python
from osim.env import L2M2019Env

# Create environment
env = L2M2019Env(visualize=True, difficulty=3, seed=42)

# Reset to initial state
observation = env.reset()
# observation: 339-dimensional vector (242 vtgt + 97 body state)

# Control loop
total_reward = 0.0
for i in range(2500):  # 25 seconds at 0.01s timestep
    # Get action from your controller
    action = my_controller(observation)  # 22-dimensional muscle activations
    
    # Execute action in environment
    observation, reward, done, info = env.step(action)
    total_reward += reward
    
    if done:  # Pelvis height < 0.6m (fall)
        break

print(f"Total reward: {total_reward}")
```

**Key Variables:**

- `observation`: Numpy array (339 dims for L2M2019) or dict with keys like `pelvis`, `r_leg`, `l_leg`, `v_tgt_field`
- `action`: Numpy array (22 dims for L2M2019) with muscle activations in [0, 1]
- `reward`: Float, multi-component reward based on survival, footsteps, velocity tracking, effort
- `done`: Boolean, True when pelvis height < 0.6m or time limit reached
- `info`: Dict with additional diagnostic information

Sources: [README.md:50-77](), [osim/env/osim.py:334-356]()

---

## Design Principles

The repository follows several key design principles:

1. **Separation of Concerns**: Three distinct layers (integration, interface, environment) with clear responsibilities
2. **Gym Compatibility**: Standard `reset()` / `step()` / `render()` interface enables use with any RL framework
3. **Physiological Plausibility**: Uses OpenSim's biomechanically accurate musculoskeletal models rather than simplified abstractions
4. **Flexible Observation Modes**: Supports both vectorized observations (for RL algorithms) and dictionary observations (for human inspection)
5. **State Rollback**: Full state management via `get_state()` / `set_state()` enables trajectory replay and debugging
6. **Configurable Difficulty**: Progressive difficulty levels and multiple environment versions support curriculum learning

Sources: [osim/env/osim.py:9-18](), [osim/env/osim.py:258-265]()

---

## Model Files and Physics

The repository includes several `.osim` model files in `osim/models/`:

- `gait14dof22musc_20170320.osim`: 3D human model for L2M2019Env (8 DOF per leg + torso, 22 muscles)
- `gait14dof22musc_planar_20170320.osim`: 2D version constraining lateral motion
- `gait9dof18musc.osim`: Simplified model for L2RunEnv
- `arm2dof6musc.osim`: 2D arm model for tutorial environment

These models define:
- **Body segments**: Pelvis, femur, tibia, talus, etc.
- **Joints**: PlanarJoint, PinJoint, CustomJoint with coordinate definitions
- **Muscles**: Thelen2003Muscle models with force-length-velocity properties
- **Contact geometry**: Ground contact spheres for feet
- **Constraints**: Joint limits and coordinate ranges

For detailed model documentation, see [OpenSim Model Details](#10.4).

Sources: [osim/env/osim.py:466-468](), [README.md:11-12]()

---

## Challenge Structure: NeurIPS 2019

The primary use case is the NeurIPS 2019 "Learn to Move - Walk Around" challenge:

**Round 1** (Difficulty 2):
- Duration: 10 seconds (1000 steps)
- Targets: Right-side only (±90° from forward)
- Reward: Survival + footstep rewards (velocity tracking, effort penalties)
- Goal: Establish baseline locomotion capability

**Round 2** (Difficulty 3):
- Duration: 25 seconds (2500 steps)
- Targets: Full 360° omnidirectional
- Reward: Round 1 components + 500-point target achievement bonuses
- Goal: Navigation and target reaching

**Research Tracks:**
1. **Neuromechanics Track**: Biomechanics-focused, JNER paper format, model-based solutions
2. **Machine Learning Track**: Algorithm-focused, NeurIPS workshop paper, learning-based solutions

Both tracks require Top 50 qualification and offer $1000 + hardware prizes.

For detailed challenge documentation, see [NeurIPS 2019: Learn to Move - Walk Around](#9.1).

Sources: [README.md:1-10](), [osim/env/osim.py:448-460](), [osim/env/osim.py:762-864]()

---

## Related Documentation

This overview provides a high-level introduction to the repository. For deeper dives into specific components:

- **Installation & Quickstart**: [Getting Started](#2)
- **Architecture Details**: [Core Architecture](#3)
- **Environment Reference**: [Environments Reference](#4)
- **Target System**: [Target Generation System](#5)
- **Rewards**: [Reward Functions](#6)
- **Submission**: [Submission Systems](#7)
- **Control Methods**: [Control Approaches](#8)
- **Challenge Details**: [Challenge Documentation](#9)
- **Advanced Topics**: [Advanced Topics](#10)
- **API Reference**: [API Quick Reference](#12)

Sources: [README.md:92-101](), [docs/index.html:39-51]()

---

