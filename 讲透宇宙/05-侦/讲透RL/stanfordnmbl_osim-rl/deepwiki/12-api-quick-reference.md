<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 12 API Quick Reference · fetched 2026-12-07 -->

# API Quick Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/_docs/nips2019/fig/L2M2019.png](docs/_docs/nips2019/fig/L2M2019.png)
- [docs/_docs/nips2019/index.md](docs/_docs/nips2019/index.md)
- [envs/control/loco_reflex_song2019.py](envs/control/loco_reflex_song2019.py)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [examples/submission.py](examples/submission.py)
- [osim/control/osim_loco_reflex_song2019.py](osim/control/osim_loco_reflex_song2019.py)
- [osim/control/params_2D.txt](osim/control/params_2D.txt)
- [osim/env/osim.py](osim/env/osim.py)
- [osim/redis/__init__.py](osim/redis/__init__.py)
- [osim/redis/client.py](osim/redis/client.py)
- [osim/redis/messages.py](osim/redis/messages.py)
- [osim/redis/service.py](osim/redis/service.py)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This page provides a condensed reference of the most important classes, methods, and their signatures in the osim-rl repository for quick lookup during development. For detailed implementation guides, see [Getting Started](#2) and [Core Architecture](#3). For environment-specific details, see [Environments Reference](#4).

---

## Core Simulation Layer

### OsimModel Class

**Purpose:** Low-level wrapper around OpenSim C++ API for model loading, state management, and muscle actuation.

**Location:** [osim/env/osim.py:19-256]()

#### Constructor

```python
OsimModel(model_path, visualize, integrator_accuracy=5e-5)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `model_path` | str | Path to `.osim` model file |
| `visualize` | bool | Enable OpenSim visualizer |
| `integrator_accuracy` | float | Integration accuracy tolerance |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `actuate()` | `actuate(action: array-like)` | None | Apply muscle activations (clipped to [0,1]) |
| `integrate()` | `integrate()` | None | Advance simulation by one timestep |
| `reset()` | `reset()` | None | Initialize state and equilibrate muscles |
| `get_state()` | `get_state()` | opensim.State | Get copy of current simulation state |
| `set_state()` | `set_state(state: opensim.State)` | None | Restore simulation to a saved state |
| `get_state_desc()` | `get_state_desc()` | dict | Get comprehensive state description |
| `compute_state_desc()` | `compute_state_desc()` | dict | Compute state dictionary with joints, bodies, muscles, forces |
| `get_activations()` | `get_activations()` | list[float] | Get current muscle activations |
| `set_activations()` | `set_activations(activations: list)` | None | Directly set muscle activations |
| `set_strength()` | `set_strength(strength: list)` | None | Scale muscle maximum isometric forces |
| `get_action_space_size()` | `get_action_space_size()` | int | Number of controllable muscles |

**State Description Structure:** [osim/env/osim.py:122-192]()

```python
{
    'joint_pos': {joint_name: [coordinates]},
    'joint_vel': {joint_name: [velocities]},
    'joint_acc': {joint_name: [accelerations]},
    'body_pos': {body_name: [x, y, z]},
    'body_vel': {body_name: [vx, vy, vz]},
    'body_pos_rot': {body_name: [roll, pitch, yaw]},
    'body_vel_rot': {body_name: [angular velocities]},
    'forces': {force_name: [force_values]},
    'muscles': {muscle_name: {
        'activation': float,
        'fiber_length': float,
        'fiber_velocity': float,
        'fiber_force': float
    }},
    'markers': {marker_name: {'pos': [x,y,z], 'vel': [...], 'acc': [...]}},
    'misc': {
        'mass_center_pos': [x, y, z],
        'mass_center_vel': [vx, vy, vz],
        'mass_center_acc': [ax, ay, az]
    }
}
```

**Sources:** [osim/env/osim.py:19-256]()

---

### OsimEnv Class

**Purpose:** Abstract base class providing OpenAI Gym interface over OsimModel.

**Location:** [osim/env/osim.py:266-360]()

#### Constructor

```python
OsimEnv(visualize=True, integrator_accuracy=5e-5)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `visualize` | bool | Enable visualization |
| `integrator_accuracy` | float | Integration tolerance |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset(project=True, obs_as_dict=True)` | observation | Reset environment to initial state |
| `step()` | `step(action, project=True, obs_as_dict=True)` | tuple | Execute action, return (obs, reward, done, info) |
| `get_observation()` | `get_observation()` | array or dict | Get observation in vector or dict form |
| `get_observation_dict()` | `get_observation_dict()` | dict | Get observation as dictionary |
| `get_state_desc()` | `get_state_desc()` | dict | Get full state description from OsimModel |
| `get_prev_state_desc()` | `get_prev_state_desc()` | dict | Get previous timestep's state |
| `get_reward()` | `get_reward()` | float | **Abstract method** - compute reward |
| `is_done()` | `is_done()` | bool | **Abstract method** - check termination |
| `get_observation_space_size()` | `get_observation_space_size()` | int | **Abstract method** - observation dimensions |

**Sources:** [osim/env/osim.py:266-360]()

---

## Environment Classes

### L2M2019Env Class

**Purpose:** NeurIPS 2019 challenge environment for 3D locomotion with velocity targets.

**Location:** [osim/env/osim.py:367-876]()

#### Constructor

```python
L2M2019Env(visualize=True, integrator_accuracy=5e-5, difficulty=3, seed=None, report=None)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `visualize` | bool | True | Enable visualization |
| `integrator_accuracy` | float | 5e-5 | Integration tolerance |
| `difficulty` | int | 3 | 0=const vel, 1=forward, 2=Round1, 3=Round2 |
| `seed` | int or None | None | Random seed for target generation |
| `report` | str or None | None | File prefix for observation/action logging |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset(project=True, seed=None, init_pose=None, obs_as_dict=True)` | observation | Reset with optional seed and initial pose |
| `step()` | `step(action, project=True, obs_as_dict=True)` | tuple | Step with action mapped through `act2mus` |
| `get_observation()` | `get_observation()` | np.array | 339-dimensional observation vector |
| `get_observation_dict()` | `get_observation_dict()` | dict | Observation as nested dictionary |
| `get_observation_clipped()` | `get_observation_clipped()` | np.array | Observation clipped to valid range |
| `get_reward()` | `get_reward()` | float | Compute reward (switches between Round 1/2) |
| `is_done()` | `is_done()` | bool | True if pelvis height < 0.6m |
| `change_model()` | `change_model(model='3D', difficulty=3, seed=0)` | None | Switch between 2D/3D models |
| `set_difficulty()` | `set_difficulty(difficulty)` | None | Set difficulty and time limits |

#### Constants

| Name | Value | Description |
|------|-------|-------------|
| `MASS` | 75.16 kg | Total body mass |
| `G` | 9.80665 m/s² | Gravitational acceleration |
| `LENGTH0` | 1 m | Leg length normalization |
| `act2mus` | [0,1,4,7,3,2,5,6,8,9,10,11,12,15,18,14,13,16,17,19,20,21] | Action to muscle mapping |

**Observation Structure:** [osim/env/osim.py:605-711]()

```python
{
    'v_tgt_field': np.array([2, 11, 11]),  # 242 values
    'pelvis': {
        'height': float,
        'pitch': float,
        'roll': float,
        'vel': [dx, dy, dz, dpitch, droll, dyaw]  # 6 values
    },
    'r_leg' / 'l_leg': {  # × 2 legs
        'ground_reaction_forces': [fx, fy, fz],  # 3 values
        'joint': {'hip_abd', 'hip', 'knee', 'ankle': float},  # 4 values
        'd_joint': {'hip_abd', 'hip', 'knee', 'ankle': float},  # 4 values
        muscle_name: {'f', 'l', 'v': float}  # 3 × 11 muscles = 33 values
    }
}
# Total: 242 + 9 + 2*(3 + 4 + 4 + 33) = 339 values
```

**Muscle Abbreviations:** [osim/env/osim.py:384-402]()

| Code | Full Name | Code | Full Name |
|------|-----------|------|-----------|
| HAB | hip abductors | HAD | hip adductors |
| HFL | hip flexors | GLU | gluteus maximus |
| HAM | hamstrings | RF | rectus femoris |
| VAS | vasti | BFSH | biceps femoris short head |
| GAS | gastrocnemius | SOL | soleus |
| TA | tibialis anterior | | |

**Sources:** [osim/env/osim.py:367-876]()

---

### Other Environment Classes

**Brief reference - see [Environments Reference](#4) for details.**

| Class | Location | Model | DOF | Muscles | Purpose |
|-------|----------|-------|-----|---------|---------|
| `Arm2DEnv` | osim/env | 2D arm | 2 | 6 | Tutorial target reaching |
| `ProstheticsEnv` | osim/env | 3D human + prosthetic | 14 | 19 | NIPS 2018 prosthetic control |
| `L2RunEnv` | osim/env | 2D human | 9 | 18 | NIPS 2017 running |

**Sources:** [README.md:1-121](), architecture diagrams

---

## Class Hierarchy Diagram

```mermaid
graph TB
    GymEnv["gym.Env<br/>(OpenAI Gym)"]
    OsimModel["OsimModel<br/>osim/env/osim.py:19"]
    OsimEnv["OsimEnv<br/>osim/env/osim.py:266"]
    L2M2019["L2M2019Env<br/>osim/env/osim.py:367"]
    Arm2D["Arm2DEnv<br/>osim/env/arm.py"]
    Prosthetics["ProstheticsEnv<br/>osim/env/prosthetics.py"]
    L2Run["L2RunEnv<br/>osim/env/run.py"]
    
    OpenSimModel["opensim.Model<br/>(C++ API)"]
    OpenSimState["opensim.State<br/>(C++ API)"]
    PrescribedController["opensim.PrescribedController<br/>(C++ API)"]
    
    GymEnv -.implements.-> OsimEnv
    OsimEnv --> OsimModel
    OsimModel --> OpenSimModel
    OsimModel --> OpenSimState
    OsimModel --> PrescribedController
    
    OsimEnv <|-- L2M2019
    OsimEnv <|-- Arm2D
    OsimEnv <|-- Prosthetics
    OsimEnv <|-- L2Run
```

**Sources:** [osim/env/osim.py:1-876]()

---

## Submission Clients

### HTTP Client

**Purpose:** Submit solutions to AIcrowd platform via HTTP API.

**Location:** [osim/http/client.py]() (referenced in [examples/submission.py:1-28]())

#### Constructor

```python
from osim.http.client import Client
client = Client(remote_base)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `remote_base` | str | Base URL (e.g., "http://osim-rl-grader.aicrowd.com/") |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `env_create()` | `env_create(token, env_id='L2M2019Env')` | observation | Create environment with AIcrowd token |
| `env_step()` | `env_step(action)` | tuple | Send action, get (obs, reward, done, info) |
| `env_reset()` | `env_reset()` | observation or False | Reset environment (False if trials exhausted) |
| `submit()` | `submit()` | response | Finalize submission |

**Example Usage:**

```python
client = Client("http://osim-rl-grader.aicrowd.com/")
observation = client.env_create(aicrowd_token, env_id='L2M2019Env')
while True:
    action = my_controller(observation)
    observation, reward, done, info = client.env_step(action)
    if done:
        observation = client.env_reset()
        if not observation:
            break
client.submit()
```

**Sources:** [examples/submission.py:1-28]()

---

### Redis Client

**Purpose:** Connect to Redis-based grading service for parallel evaluation.

**Location:** [osim/redis/client.py:19-153]()

#### Constructor

```python
from osim.redis.client import Client
client = Client(remote_host='127.0.0.1', remote_port=6379, remote_db=0, remote_password=None, verbose=False)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `remote_host` | str | '127.0.0.1' | Redis server hostname |
| `remote_port` | int | 6379 | Redis server port |
| `remote_db` | int | 0 | Redis database number |
| `remote_password` | str or None | None | Redis password |
| `verbose` | bool | False | Enable debug logging |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `env_create()` | `env_create()` | observation | Create environment instance |
| `env_step()` | `env_step(action, render=False)` | tuple | Execute step, return (obs, reward, done, info) |
| `env_reset()` | `env_reset()` | observation | Reset to next trial |
| `submit()` | `submit()` | dict | Submit and get evaluation results |
| `ping_pong()` | `ping_pong()` | bool | Verify connection (automatic in __init__) |

**Message Protocol:** [osim/redis/messages.py:1-13]()

| Message Type | Direction | Description |
|--------------|-----------|-------------|
| `OSIM_RL.PING` | Client → Service | Handshake request |
| `OSIM_RL.PONG` | Service → Client | Handshake response |
| `OSIM_RL.ENV_CREATE` | Client → Service | Create environment |
| `OSIM_RL.ENV_CREATE_RESPONSE` | Service → Client | Initial observation |
| `OSIM_RL.ENV_STEP` | Client → Service | Action submission |
| `OSIM_RL.ENV_STEP_RESPONSE` | Service → Client | Step results |
| `OSIM_RL.ENV_RESET` | Client → Service | Reset request |
| `OSIM_RL.ENV_RESET_RESPONSE` | Service → Client | New trial observation |
| `OSIM_RL.ENV_SUBMIT` | Client → Service | Finalize submission |
| `OSIM_RL.ENV_SUBMIT_RESPONSE` | Service → Client | Evaluation metrics |
| `OSIM_RL.ERROR` | Service → Client | Error message |

**Sources:** [osim/redis/client.py:19-153](), [osim/redis/messages.py:1-13]()

---

### OsimRlRedisService

**Purpose:** Server-side grading service for parallel evaluation.

**Location:** [osim/redis/service.py:22-299]()

#### Constructor

```python
from osim.redis.service import OsimRlRedisService
service = OsimRlRedisService(
    osim_rl_redis_service_id='osim_rl_redis_service_id',
    seed_map=False,
    max_steps=1000,
    remote_host='127.0.0.1',
    remote_port=6379,
    remote_db=0,
    remote_password=None,
    difficulty=1,
    max_obstacles=10,
    visualize=False,
    report=None,
    verbose=False
)
```

| Parameter | Type | Description |
|-----------|------|-------------|
| `osim_rl_redis_service_id` | str | Service identifier for Redis channels |
| `seed_map` | str or False | Comma-separated seeds (e.g., "11,22,33") |
| `max_steps` | int | Maximum steps per trial |
| `remote_host` | str | Redis server host |
| `remote_port` | int | Redis server port |
| `difficulty` | int | Environment difficulty level |
| `visualize` | bool | Enable visualization |
| `verbose` | bool | Enable debug logging |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `run()` | `run()` | dict | Main service loop, returns final results |
| `get_next_command()` | `get_next_command(_redis)` | bytes | Blocking read from command channel |
| `initalize_seed_map()` | `initalize_seed_map(seed_map_string)` | None | Parse seed list |

**Command Channels:**

- Listen: `osim-rl::{service_id}::commands`
- Respond: `osim-rl::{service_id}::response::{hash}`

**Sources:** [osim/redis/service.py:22-299]()

---

## Submission Systems Diagram

```mermaid
graph LR
    Controller["User Controller<br/>my_controller()"]
    HTTPClient["osim.http.client.Client<br/>osim/http/client.py"]
    RedisClient["osim.redis.client.Client<br/>osim/redis/client.py"]
    
    AIcrowd["AIcrowd Platform<br/>osim-rl-grader.aicrowd.com"]
    RedisServer["Redis Server<br/>port 6379"]
    RedisService["OsimRlRedisService<br/>osim/redis/service.py:22"]
    
    L2M2019["L2M2019Env<br/>evaluation instance"]
    
    Controller -->|"env_create()<br/>env_step(action)<br/>env_reset()<br/>submit()"| HTTPClient
    Controller -->|"env_create()<br/>env_step(action)<br/>env_reset()<br/>submit()"| RedisClient
    
    HTTPClient -->|HTTP POST| AIcrowd
    
    RedisClient -->|"LPUSH commands<br/>BLPOP responses"| RedisServer
    RedisServer -->|"BRPOP commands<br/>RPUSH responses"| RedisService
    
    AIcrowd --> L2M2019
    RedisService --> L2M2019
```

**Sources:** [osim/http/client.py](), [osim/redis/client.py:19-153](), [osim/redis/service.py:22-299](), [examples/submission.py:1-28]()

---

## Control Systems

### OsimReflexCtrl Class

**Purpose:** Reflex-based controller implementing Song & Geyer 2015 physiologically plausible locomotion control.

**Location:** [osim/control/osim_loco_reflex_song2019.py:13-135]()

#### Constructor

```python
from osim.control.osim_loco_reflex_song2019 import OsimReflexCtrl
controller = OsimReflexCtrl(dt=0.01, mode='3D')
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `dt` | float | 0.01 | Simulation timestep |
| `mode` | str | '3D' | '2D' or '3D' control mode |

#### Key Attributes

| Attribute | Type | Description |
|-----------|------|-------------|
| `n_par` | int | 45 (3D) or 37 (2D) control parameters |
| `par_space` | tuple | (lower_bounds, upper_bounds) for parameters |
| `cp_map` | dict | Parameter name to index mapping |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset()` | None | Reset internal controller state |
| `update()` | `update(obs_dict)` | list[float] | Compute muscle stimulations from observation |
| `set_control_params()` | `set_control_params(params)` | None | Set all 45/37 control parameters |
| `set_control_params_RL()` | `set_control_params_RL(s_leg, params)` | None | Set parameters for one leg |

**Parameter Structure (45 for 3D, 37 for 2D):** [osim/control/osim_loco_reflex_song2019.py:20-28](), [envs/control/loco_reflex_song2019.py:69-117]()

| Index Range | Parameter Group | Count | Description |
|-------------|----------------|-------|-------------|
| 0-7 | Gait targets | 8 | theta_tgt, c0, cv, alpha_delta, knee targets, ankle_tgt |
| 8-12 | HFL gains | 5 | Hip flexor proportional/derivative/feedback gains |
| 13-17 | GLU gains | 5 | Gluteus proportional/derivative/feedback gains |
| 18-19 | HAM gains | 2 | Hamstring gains |
| 20-21 | RF gains | 2 | Rectus femoris gains |
| 22-24 | VAS gains | 3 | Vasti gains |
| 25-32 | BFSH gains | 8 | Biceps femoris short head gains |
| 33 | GAS gain | 1 | Gastrocnemius gain |
| 34 | SOL gain | 1 | Soleus gain |
| 35-36 | TA gains | 2 | Tibialis anterior gains |
| 37-44 | 3D-specific | 8 | Frontal plane control (HAB, HAD gains) |

**Example Usage:**

```python
controller = OsimReflexCtrl(mode='3D', dt=0.01)
params = np.loadtxt('osim/control/params_3D_init.txt')  # 45 values
controller.set_control_params(params)

obs_dict = env.reset(obs_as_dict=True)
while True:
    action = controller.update(obs_dict)  # Returns [22] muscle activations
    obs_dict, reward, done, info = env.step(action, obs_as_dict=True)
    if done:
        break
```

**Sources:** [osim/control/osim_loco_reflex_song2019.py:13-135](), [envs/control/loco_reflex_song2019.py:1-600]()

---

## Target Generation

### VTgtField Class

**Purpose:** Generate dynamic velocity target fields for navigation tasks.

**Location:** [envs/target/v_tgt_field.py:11-228]()

#### Constructor

```python
from envs.target import VTgtField
vtgt = VTgtField(visualize=True, version=1, dt=0.01, dt_visualize=0.5, seed=None)
```

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `visualize` | bool | True | Enable matplotlib visualization |
| `version` | int | 1 | Target version (0-3) |
| `dt` | float | 0.01 | Timestep |
| `dt_visualize` | float | 0.5 | Visualization update interval |
| `seed` | int or None | None | Random seed |

#### Key Methods

| Method | Signature | Return Type | Description |
|--------|-----------|-------------|-------------|
| `reset()` | `reset(version=1, seed=None, pose_agent=[0,0,0])` | None | Initialize target field |
| `update()` | `update(pose)` | tuple | Update field, return (v_tgt_field, flag_new_target) |
| `get_vtgt()` | `get_vtgt(xy)` | np.array([2]) | Get target velocity at [x,y] position |
| `get_vtgt_field_local()` | `get_vtgt_field_local(pose)` | np.array([2,11,11]) | Get 11×11 grid in body frame |

**Target Versions:** [envs/target/v_tgt_field.py:14-56]()

| Version | Name | Description | Target Range | Velocity Range |
|---------|------|-------------|--------------|----------------|
| 0 | Constant | Fixed forward velocity | N/A | [1.4, 0] m/s |
| 1 | Forward Sinks | Consecutive forward targets | r∈[5,7]m, θ=0° | [0.8, 1.8] m/s |
| 2 | ±90° Sinks | Targets in front hemisphere | r∈[5,7]m, θ∈[-90°,90°] | [0.8, 1.8] m/s |
| 3 | 360° Sinks | Targets in all directions | r∈[5,7]m, θ∈[-180°,180°] | [0.8, 1.8] m/s |

**Target Achievement:**

- Target radius: 0.3m
- Time required in target: uniformly sampled from [2, 4] seconds
- Upon achievement: `flag_new_target=1`, new target generated

**Velocity Field Structure:**

```python
v_tgt_field = vtgt.get_vtgt_field_local(pose)
# shape: (2, 11, 11)
# [0, :, :] = forward velocities in body frame
# [1, :, :] = leftward velocities in body frame
# Grid: 11×11 points spanning [-5, 5]m × [-5, 5]m around agent
```

**Sources:** [envs/target/v_tgt_field.py:11-372]()

---

## Target Generation Class Hierarchy

```mermaid
graph TB
    VTgtField["VTgtField<br/>envs/target/v_tgt_field.py:11"]
    VTgt0["VTgt0<br/>Base class<br/>v_tgt_field.py:230"]
    VTgtSink["VTgtSink<br/>Sink-based targets<br/>v_tgt_field.py:311"]
    VTgtConst["VTgtConst<br/>Constant velocity<br/>v_tgt_field.py:353"]
    
    VTgtField -->|"version=0"| VTgtConst
    VTgtField -->|"version=1,2,3"| VTgtSink
    
    VTgtSink --|inherits| VTgt0
    VTgtConst --|inherits| VTgt0
    
    VTgt0 -->|"create_map()<br/>_generate_grid()"| Grid["Coordinate Grid<br/>mgrid[-x:x, -y:y]"]
    VTgt0 -->|"get_vtgt_field_local()"| BodyFrame["Body Frame Transform<br/>rotation by yaw angle"]
    
    VTgtSink -->|"create_vtgt_sink()"| SinkField["Velocity Sink Field<br/>points toward target<br/>modulated by distance"]
    VTgtConst -->|"create_vtgt_const()"| ConstField["Constant Field<br/>uniform velocity"]
```

**Sources:** [envs/target/v_tgt_field.py:11-372]()

---

## Installation and Dependencies

**Primary Dependencies:** [setup.py:22](), [requirements.txt:1-6]()

```python
# Core dependencies
numpy >= 1.14.2
gym >= 0.10.4
redis >= 2.10.6
timeout-decorator >= 0.4.0
matplotlib >= 3.0.3
msgpack >= 0.6.1
msgpack-numpy >= 0.4.4.3
```

**Installation:**

```bash
# Create conda environment with OpenSim
conda create -n opensim-rl -c kidzik -c conda-forge opensim python=3.6.1
conda activate opensim-rl  # or 'source activate' on Linux/Mac

# Install osim-rl
pip install osim-rl
```

**Version:** 3.0.11 [setup.py:10]()

**Sources:** [setup.py:1-30](), [requirements.txt:1-6](), [README.md:27-48]()

---

## Quick Start Code Snippet

```python
# Basic simulation loop
from osim.env import L2M2019Env

env = L2M2019Env(visualize=True, difficulty=3, seed=0)
observation = env.reset()

total_reward = 0.0
for i in range(200):
    # Random action (replace with your controller)
    action = env.action_space.sample()
    
    # Execute step
    observation, reward, done, info = env.step(action)
    total_reward += reward
    
    if done:
        break

print(f"Total reward: {total_reward}")
```

**Sources:** [README.md:50-77](), [examples/sim_L2M2019_randomrun.py:1-34]()

---

## Common Patterns

### Pattern 1: Dictionary vs. Vector Observations

```python
# Dictionary observations (human-readable)
obs_dict = env.reset(obs_as_dict=True)
pelvis_height = obs_dict['pelvis']['height']
right_knee_angle = obs_dict['r_leg']['joint']['knee']

# Vector observations (for neural networks)
obs_vec = env.reset(obs_as_dict=False)  # 339-dimensional array
```

### Pattern 2: State Management for Rollback

```python
# Save state
state = env.osim_model.get_state()

# Execute some steps
for _ in range(10):
    env.step(action)

# Restore state
env.osim_model.set_state(state)
```

### Pattern 3: Muscle Activation Mapping

```python
# L2M2019Env uses different muscle ordering than model
# action[i] corresponds to muscle act2mus[i] in the model
act2mus = [0,1,4,7,3,2,5,6,8,9,10,11,12,15,18,14,13,16,17,19,20,21]

# Action ordering (22 muscles):
# [HAB_r, HAD_r, HFL_r, GLU_r, HAM_r, RF_r, VAS_r, BFSH_r, GAS_r, SOL_r, TA_r,
#  HAB_l, HAD_l, HFL_l, GLU_l, HAM_l, RF_l, VAS_l, BFSH_l, GAS_l, SOL_l, TA_l]
```

**Sources:** [osim/env/osim.py:367-876](), [README.md:50-77]()