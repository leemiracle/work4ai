<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 4 Environments Reference · fetched 2026-12-07 -->

# Environments Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/train_190803_1_actor](examples/train_190803_1_actor)
- [examples/train_190803_1_critic](examples/train_190803_1_critic)
- [osim/env/arm.py](osim/env/arm.py)
- [osim/env/osim.py](osim/env/osim.py)
- [osim/http/__init__.py](osim/http/__init__.py)
- [osim/http/client.py](osim/http/client.py)
- [osim/models/gait9dof18musc.osim](osim/models/gait9dof18musc.osim)

</details>



This page provides a comprehensive reference for all simulation environments available in osim-rl. Each environment represents a specific reinforcement learning task with a unique musculoskeletal model, observation space, action space, and reward function.

For implementation details of the base classes that all environments inherit from, see [Core Architecture](#3). For detailed information about specific challenges and competition settings, see [Challenge Documentation](#9).

---

## Environment Overview

The osim-rl repository provides four concrete environment implementations, each targeting different research challenges and use cases. All environments inherit from `OsimEnv` and integrate with OpenAI Gym's interface.

### Available Environments

| Environment | Year | Model | DOF | Muscles | Primary Task | Model File |
|-------------|------|-------|-----|---------|--------------|------------|
| `L2M2019Env` | 2019 | 3D/2D Human | 8 | 22 | Locomotion with navigation | `gait14dof22musc_20170320.osim` |
| `Arm2DEnv` | Tutorial | 2D Arm | 2 | 6 | Target reaching | `arm2dof6musc.osim` |
| `ProstheticsEnv` | 2018 | 3D Human + Prosthetic | 14 | 19 | Prosthetic leg control | Model with prosthetic |
| `L2RunEnv` | 2017 | 3D Human | 9 | 18 | Running | `gait9dof18musc.osim` |

Sources: [osim/env/osim.py:367-872](), [osim/env/arm.py:10-120](), [docs/_docs/nips2019/environment.md:1-100]()

---

## Environment Class Hierarchy

```mermaid
graph TB
    GymEnv["gym.Env<br/>(OpenAI Gym)"]
    OsimEnv["OsimEnv<br/>osim/env/osim.py:266"]
    OsimModel["OsimModel<br/>osim/env/osim.py:19"]
    
    L2M2019["L2M2019Env<br/>osim/env/osim.py:367<br/>obs_space: 339<br/>action_space: 22"]
    Arm2D["Arm2DEnv<br/>osim/env/arm.py:10<br/>obs_space: 16<br/>action_space: 6"]
    Arm2DVec["Arm2DVecEnv<br/>osim/env/arm.py:106<br/>NaN handling"]
    L2Run["L2RunEnv<br/>NIPS 2017<br/>9 DOF, 18 muscles"]
    Prosthetics["ProstheticsEnv<br/>NIPS 2018<br/>14 DOF, 19 muscles"]
    
    VTgtField["VTgtField<br/>envs/target/v_tgt_field.py:11<br/>Dynamic velocity targets"]
    
    GymEnv -.->|implements| OsimEnv
    OsimEnv -->|uses| OsimModel
    OsimEnv -->|abstract methods| GetReward["get_reward()"]
    OsimEnv -->|abstract methods| IsDone["is_done()"]
    OsimEnv -->|abstract methods| GetObs["get_observation()"]
    
    OsimEnv <|-- L2M2019
    OsimEnv <|-- Arm2D
    OsimEnv <|-- L2Run
    OsimEnv <|-- Prosthetics
    Arm2D <|-- Arm2DVec
    
    L2M2019 -->|integrates| VTgtField
    
    style L2M2019 stroke-width:3px
    style Arm2D stroke-width:2px
```

**Diagram: Environment Inheritance Structure**

Each environment inherits from `OsimEnv` and must implement three abstract methods: `get_reward()`, `is_done()`, and `get_observation()`. The `OsimEnv` base class handles the OpenAI Gym interface (`reset()`, `step()`, `render()`) while delegating model-specific logic to `OsimModel`.

Sources: [osim/env/osim.py:19-366](), [osim/env/osim.py:367-872](), [osim/env/arm.py:10-120]()

---

## L2M2019Env Specification

### Overview

`L2M2019Env` is the environment for the NeurIPS 2019 "Learn to Move - Walk Around" challenge. It features a physiologically plausible 3D human model with 8 internal degrees of freedom and 22 Hill-type muscles.

**Class Location:** [osim/env/osim.py:367]()

### Model Configuration

```mermaid
graph LR
    Model["gait14dof22musc_20170320.osim"]
    
    subgraph "Degrees of Freedom (8 per model)"
        HipAbd["hip_abd<br/>(+) abduction"]
        Hip["hip<br/>(+) extension"]
        Knee["knee<br/>(+) extension"]
        Ankle["ankle<br/>(+) plantarflexion"]
    end
    
    subgraph "Muscles (11 per leg)"
        HAB["HAB - hip abductor"]
        HAD["HAD - hip adductor"]
        HFL["HFL - hip flexor"]
        GLU["GLU - glutei"]
        HAM["HAM - hamstrings"]
        RF["RF - rectus femoris"]
        VAS["VAS - vastii"]
        BFSH["BFSH - biceps femoris"]
        GAS["GAS - gastrocnemius"]
        SOL["SOL - soleus"]
        TA["TA - tibialis anterior"]
    end
    
    Model --> HipAbd
    Model --> Hip
    Model --> Knee
    Model --> Ankle
    
    HAB & HAD & HFL --> HipAbd
    GLU & HAM & HFL --> Hip
    RF & VAS & HAM & BFSH --> Knee
    GAS & SOL & TA --> Ankle
```

**Diagram: L2M2019Env Model Structure**

Sources: [osim/env/osim.py:367-466](), [docs/_docs/nips2019/environment.md:14-34]()

### Difficulty Modes

The environment supports four difficulty levels that control simulation duration and target generation:

| Difficulty | Time Limit | Target Version | Description |
|------------|------------|----------------|-------------|
| 0 | 1000 steps (10s) | 0 - Constant velocity | Development/testing |
| 1 | 1000 steps (10s) | 1 - Forward sinks | Training |
| 2 | 1000 steps (10s) | 2 - ±90° sinks | Round 1 evaluation |
| 3 | 2500 steps (25s) | 3 - Full 360° sinks | Round 2 evaluation |

**Configuration:** [osim/env/osim.py:448-460]()

### Observation Space

The observation space consists of 339 elements structured as follows:

```mermaid
graph TD
    ObsSpace["Observation Vector (339)"]
    
    VTgt["v_tgt_field<br/>2×11×11 = 242<br/>Target velocity field"]
    Pelvis["Pelvis State (9)<br/>height, pitch, roll<br/>6 velocity components"]
    
    RLeg["Right Leg (44)"]
    LLeg["Left Leg (44)"]
    
    GRF["Ground Reaction<br/>Forces (3)"]
    Joint["Joint Angles (4)<br/>hip_abd, hip, knee, ankle"]
    DJoint["Joint Velocities (4)"]
    Muscles["Muscle States (33)<br/>11 muscles × 3 properties"]
    
    ObsSpace --> VTgt
    ObsSpace --> Pelvis
    ObsSpace --> RLeg
    ObsSpace --> LLeg
    
    RLeg --> GRF
    RLeg --> Joint
    RLeg --> DJoint
    RLeg --> Muscles
    
    LLeg --> GRF
    LLeg --> Joint
    LLeg --> DJoint
    LLeg --> Muscles
    
    Muscles --> Force["f - fiber force<br/>normalized"]
    Muscles --> Length["l - fiber length<br/>normalized"]
    Muscles --> Velocity["v - fiber velocity<br/>normalized"]
```

**Diagram: L2M2019Env Observation Structure**

The velocity target field is provided in the body frame and represents desired velocities at 121 grid points (11×11) covering ±5 meters in both forward/backward and left/right directions.

**Implementation:** [osim/env/osim.py:677-711](), [osim/env/osim.py:605-665]()

### Action Space

The action space consists of 22 continuous values in `[0, 1]` representing muscle activations. The muscle ordering in the action vector is:

```
[HAB_r, HAD_r, HFL_r, GLU_r, HAM_r, RF_r, VAS_r, BFSH_r, GAS_r, SOL_r, TA_r,
 HAB_l, HAD_l, HFL_l, GLU_l, HAM_l, RF_l, VAS_l, BFSH_l, GAS_l, SOL_l, TA_l]
```

Actions are mapped to the model's internal muscle order via `act2mus`:

**Mapping:** [osim/env/osim.py:396-402](), [osim/env/osim.py:559-562]()

### Initialization and Reset

The environment can be initialized with custom poses:

```python
INIT_POSE = np.array([
    0,      # forward speed
    0,      # rightward speed
    0.94,   # pelvis height
    0,      # trunk lean
    0, 0, 0, 0,  # right leg: hip_abd, hip, knee, ankle
    0, 0, 0, 0   # left leg: hip_abd, hip, knee, ankle
])
```

**Default Initialization:** [osim/env/osim.py:404-416](), [osim/env/osim.py:497-552]()

### Reward Function

The reward structure differs between Round 1 (difficulty 2) and Round 2 (difficulty 3):

**Round 1 Reward:** [osim/env/osim.py:766-823]()
```
R = R_alive + R_step
where:
  R_alive = 0.1 per timestep
  R_step = w_step * Δt - w_vel * ||Δv|| - w_eff * Σ(a²)
```

**Round 2 Reward:** [osim/env/osim.py:825-898]()
```
R = R_alive + R_step + R_target
where:
  R_target = 500 (bonus for reaching target)
```

Weights: `w_step=10`, `w_vel=1` (Round 1) or `3` (Round 2), `w_eff=1`

### Termination Condition

The episode terminates when the pelvis height falls below 0.6 meters:

**Implementation:** [osim/env/osim.py:586-588]()

Sources: [osim/env/osim.py:367-898](), [docs/_docs/nips2019/environment.md:1-100]()

---

## Arm2DEnv Specification

### Overview

`Arm2DEnv` is a simplified tutorial environment featuring a 2D planar arm with 2 degrees of freedom and 6 muscles. The task is to move the hand to randomly generated target positions.

**Class Location:** [osim/env/arm.py:10]()

### Model Configuration

| Component | Specification |
|-----------|---------------|
| Degrees of Freedom | 2 (shoulder, elbow) |
| Muscles | 6 actuators |
| Model File | `arm2dof6musc.osim` |
| Time Limit | 200 steps (2 seconds) |

**Configuration:** [osim/env/arm.py:11-14]()

### Observation Space

The observation vector consists of 16 elements:

```mermaid
graph LR
    Obs["Observation (16)"]
    
    Target["Target Position (2)<br/>target_x, target_y"]
    Joints["Joint States (6)<br/>2 joints × 3 properties"]
    Muscles["Muscle Activations (6)<br/>current activation"]
    Marker["Hand Position (2)<br/>r_radius_styloid marker"]
    
    Obs --> Target
    Obs --> Joints
    Obs --> Muscles
    Obs --> Marker
    
    Joints --> Pos["position"]
    Joints --> Vel["velocity"]
    Joints --> Acc["acceleration"]
```

**Diagram: Arm2DEnv Observation Structure**

**Implementation:** [osim/env/arm.py:16-44]()

### Target Generation

Targets are randomly generated within a reachable workspace:

- **Angular range:** 0 to 120° from horizontal
- **Radial distance:** 0.3 to 0.65 meters
- **Vertical offset:** +0.8 meters

**Implementation:** [osim/env/arm.py:46-62]()

### Reward Function

The reward is based on the squared distance between the hand and target:

```
reward = 1 - (marker_x - target_x)² - (marker_y - target_y)²
```

NaN penalties are applied if the simulation becomes unstable.

**Implementation:** [osim/env/arm.py:93-103]()

### Arm2DVecEnv Variant

`Arm2DVecEnv` extends `Arm2DEnv` with NaN handling for vectorized environments:

- Converts NaN observations to zero
- Converts NaN actions to zero
- Sets `done=True` and applies -10 reward penalty on NaN detection

**Implementation:** [osim/env/arm.py:106-120]()

Sources: [osim/env/arm.py:10-120]()

---

## ProstheticsEnv Specification

### Overview

`ProstheticsEnv` was developed for the NIPS 2018 "AI for Prosthetics" challenge. It features a human model with a prosthetic leg, totaling 14 degrees of freedom and 19 muscles.

### Key Features

| Feature | Value |
|---------|-------|
| Challenge Year | 2018 |
| Degrees of Freedom | 14 |
| Muscles | 19 |
| Task | Velocity tracking with obstacles |
| Target Velocity | 3 m/s |
| Model Options | 3D or 2D |

### Observation Space

The observation includes:
- Pelvis state (position, orientation, velocities)
- Joint angles and velocities for both legs
- Muscle states (forces, lengths, velocities)
- Prosthetic leg joint states
- Target velocity information
- Obstacle positions (when present)

### Reward Function

The reward is primarily based on velocity tracking:

```
reward = -||v_pelvis_x - 3||²
```

Additional penalties apply for falling or excessive deviations.

Sources: Documentation references and high-level diagrams

---

## L2RunEnv Specification

### Overview

`L2RunEnv` was the original environment for the NIPS 2017 "Learning to Run" challenge. It features a simpler model optimized for running tasks.

### Key Features

| Feature | Value |
|---------|-------|
| Challenge Year | 2017 |
| Degrees of Freedom | 9 |
| Muscles | 18 |
| Task | Running distance maximization |
| Model File | `gait9dof18musc.osim` |

### Observation Space

Similar structure to `L2M2019Env` but with:
- 9 joint coordinates
- 18 muscle states
- Simplified body state representation

### Reward Function

The reward is based on forward distance traveled:

```
reward = distance_covered_in_timestep
```

Episodes terminate on falling (pelvis height < threshold).

Sources: [osim/models/gait9dof18musc.osim:1-10](), High-level architecture diagrams

---

## Environment Comparison Matrix

```mermaid
graph TB
    subgraph "Complexity Progression"
        Arm["Arm2DEnv<br/>Simplest<br/>2 DOF, 6 muscles<br/>Tutorial"]
        L2Run["L2RunEnv<br/>Basic Locomotion<br/>9 DOF, 18 muscles<br/>NIPS 2017"]
        Prosthetics["ProstheticsEnv<br/>Prosthetic Control<br/>14 DOF, 19 muscles<br/>NIPS 2018"]
        L2M2019["L2M2019Env<br/>Navigation<br/>8 DOF, 22 muscles<br/>NeurIPS 2019"]
    end
    
    Arm -->|add locomotion| L2Run
    L2Run -->|add prosthetic| Prosthetics
    Prosthetics -->|add navigation| L2M2019
    
    style L2M2019 stroke-width:3px
```

**Diagram: Environment Complexity Progression**

### Selection Guide

| Use Case | Recommended Environment | Reason |
|----------|------------------------|---------|
| Learning osim-rl basics | `Arm2DEnv` | Fastest simulation, simplest model |
| Algorithm prototyping | `Arm2DEnv` or `L2RunEnv` | Quick iteration cycles |
| Locomotion research | `L2M2019Env` | Most sophisticated model |
| Prosthetics research | `ProstheticsEnv` | Includes prosthetic components |
| Competition submission | `L2M2019Env` with appropriate difficulty | Official evaluation environment |

---

## Common Environment Interface

All environments share the following core interface inherited from `OsimEnv`:

### Initialization

```python
env = L2M2019Env(
    visualize=True,           # Enable OpenSim visualizer
    integrator_accuracy=5e-5, # Integration accuracy
    difficulty=3,             # Difficulty level
    seed=None                 # Random seed
)
```

### Reset

```python
obs = env.reset(
    project=True,      # Return projected observation
    seed=None,         # Episode seed
    obs_as_dict=True,  # Return dict vs array
    init_pose=None     # Custom initial pose
)
```

### Step

```python
obs, reward, done, info = env.step(
    action,            # Muscle activations [0,1]
    project=True,      # Return projected observation
    obs_as_dict=True   # Return dict vs array
)
```

**Base Interface:** [osim/env/osim.py:266-360]()

---

## Model Files Reference

The `.osim` model files define the musculoskeletal structure:

| Model File | Environment | Description |
|------------|-------------|-------------|
| `gait14dof22musc_20170320.osim` | `L2M2019Env` | 3D human model with 22 muscles |
| `gait14dof22musc_planar_20170320.osim` | `L2M2019Env` (2D mode) | Planar projection of 3D model |
| `arm2dof6musc.osim` | `Arm2DEnv` | 2D planar arm model |
| `gait9dof18musc.osim` | `L2RunEnv` | Simplified running model |

Model files are stored in `osim/models/` and loaded via:

**Model Loading:** [osim/env/osim.py:297-301](), [osim/env/osim.py:465-468]()

Sources: [osim/env/osim.py:266-366](), [osim/models/gait9dof18musc.osim:1-10]()

---

