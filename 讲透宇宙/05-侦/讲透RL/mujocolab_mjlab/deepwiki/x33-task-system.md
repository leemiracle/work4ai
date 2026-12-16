<!-- source: DeepWiki mcp.deepwiki.com · repo mujocolab/mjlab · extra page Task System · fetched 2026-12-07 -->

# Task System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/actions.rst](docs/source/actions.rst)
- [docs/source/curriculum.rst](docs/source/curriculum.rst)
- [docs/source/entity/entity_data.rst](docs/source/entity/entity_data.rst)
- [src/mjlab/envs/mdp/__init__.py](src/mjlab/envs/mdp/__init__.py)
- [src/mjlab/envs/mdp/actions/__init__.py](src/mjlab/envs/mdp/actions/__init__.py)
- [src/mjlab/envs/mdp/actions/actions.py](src/mjlab/envs/mdp/actions/actions.py)
- [src/mjlab/envs/mdp/curriculums.py](src/mjlab/envs/mdp/curriculums.py)
- [src/mjlab/envs/mdp/events.py](src/mjlab/envs/mdp/events.py)
- [src/mjlab/envs/mdp/metrics.py](src/mjlab/envs/mdp/metrics.py)
- [src/mjlab/envs/mdp/rewards.py](src/mjlab/envs/mdp/rewards.py)
- [src/mjlab/managers/action_manager.py](src/mjlab/managers/action_manager.py)
- [src/mjlab/managers/event_manager.py](src/mjlab/managers/event_manager.py)
- [src/mjlab/tasks/manipulation/mdp/__init__.py](src/mjlab/tasks/manipulation/mdp/__init__.py)
- [src/mjlab/tasks/manipulation/mdp/terminations.py](src/mjlab/tasks/manipulation/mdp/terminations.py)
- [src/mjlab/tasks/tracking/mdp/rewards.py](src/mjlab/tasks/tracking/mdp/rewards.py)
- [src/mjlab/tasks/velocity/config/g1/env_cfgs.py](src/mjlab/tasks/velocity/config/g1/env_cfgs.py)
- [src/mjlab/tasks/velocity/config/go1/env_cfgs.py](src/mjlab/tasks/velocity/config/go1/env_cfgs.py)
- [src/mjlab/tasks/velocity/mdp/curriculums.py](src/mjlab/tasks/velocity/mdp/curriculums.py)
- [src/mjlab/tasks/velocity/mdp/observations.py](src/mjlab/tasks/velocity/mdp/observations.py)
- [src/mjlab/tasks/velocity/mdp/rewards.py](src/mjlab/tasks/velocity/mdp/rewards.py)
- [src/mjlab/tasks/velocity/mdp/terminations.py](src/mjlab/tasks/velocity/mdp/terminations.py)
- [src/mjlab/tasks/velocity/velocity_env_cfg.py](src/mjlab/tasks/velocity/velocity_env_cfg.py)
- [tests/test_action_manager.py](tests/test_action_manager.py)
- [tests/test_actions.py](tests/test_actions.py)
- [tests/test_envs_curriculums.py](tests/test_envs_curriculums.py)
- [tests/test_events.py](tests/test_events.py)
- [tests/test_terminations.py](tests/test_terminations.py)

</details>



## Purpose and Scope

The Task System defines the structure and components of reinforcement learning tasks in mjlab. A task specifies the complete MDP (Markov Decision Process) configuration including observations, actions, rewards, terminations, and curriculum. This page documents the task configuration architecture, task types, and the individual components that comprise a task.

For information about registering and loading tasks, see [Task Registry](#3.7). For details on how managers execute the task logic at runtime, see [Manager System](#3.5).

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:1-355](), [src/mjlab/envs/manager_based_rl_env.py:52-165]()

---

## Task Definition

A **task** in mjlab is a complete specification of an RL environment. Tasks are defined using the `ManagerBasedRlEnvCfg` configuration class [src/mjlab/envs/manager_based_rl_env.py:52-165](), which declaratively specifies all components needed to construct and run an RL environment. The configuration is later instantiated into a `ManagerBasedRlEnv` [src/mjlab/envs/manager_based_rl_env.py:166-183]() that manages the simulation and MDP logic.

Tasks are organized by category (velocity, tracking, manipulation) and stored in the `src/mjlab/tasks/` directory. Each task typically consists of:
- A factory function that creates the base configuration (e.g., `make_velocity_env_cfg` [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-41]())
- Robot-specific customizations that override defaults (e.g., `unitree_go1_rough_env_cfg` [src/mjlab/tasks/velocity/config/go1/env_cfgs.py:32-35]())
- MDP component specifications using term configurations.

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-354](), [src/mjlab/envs/manager_based_rl_env.py:52-165](), [src/mjlab/tasks/velocity/config/go1/env_cfgs.py:32-225]()

---

## Task Configuration Architecture

The following diagram maps the natural language components of an RL task to the specific code entities in the `ManagerBasedRlEnvCfg` class.

Title: Task Configuration Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    TaskDef["RL Task Definition"]
    MDP["MDP Components"]
    Physics["Physics & Timing"]
    end

    subgraph "CodeEntitySpace"
    ManagerBasedRlEnvCfg["ManagerBasedRlEnvCfg [src/mjlab/envs/manager_based_rl_env.py]"]
    
    ManagerBasedRlEnvCfg --> SceneCfg["scene: SceneCfg"]
    ManagerBasedRlEnvCfg --> ObservationsDict["observations: dict[str, ObservationGroupCfg]"]
    ManagerBasedRlEnvCfg --> ActionsDict["actions: dict[str, ActionTermCfg]"]
    ManagerBasedRlEnvCfg --> CommandsDict["commands: dict[str, CommandTermCfg]"]
    ManagerBasedRlEnvCfg --> RewardsDict["rewards: dict[str, RewardTermCfg]"]
    ManagerBasedRlEnvCfg --> TerminationsDict["terminations: dict[str, TerminationTermCfg]"]
    ManagerBasedRlEnvCfg --> EventsDict["events: dict[str, EventTermCfg]"]
    ManagerBasedRlEnvCfg --> SimCfg["sim: SimulationCfg"]
    ManagerBasedRlEnvCfg --> Decimation["decimation: int"]
    end

    TaskDef --- ManagerBasedRlEnvCfg
    MDP --- ObservationsDict
    MDP --- ActionsDict
    MDP --- RewardsDict
    Physics --- SimCfg
    Physics --- Decimation
```

**Sources:** [src/mjlab/envs/manager_based_rl_env.py:52-165](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-354]()

---

## Task Types

### Velocity Tasks

Velocity tasks train policies to track commanded linear and angular velocities. The robot must follow velocity commands while maintaining balance and stability on various terrain types.

**Key characteristics:**
- **Command space:** 3D twist (linear xy, angular z velocities) via `UniformVelocityCommandCfg` [src/mjlab/tasks/velocity/mdp/commands.py:32]().
- **Terrain:** Flat or rough terrain with curriculum support [src/mjlab/tasks/velocity/velocity_env_cfg.py:33-34]().
- **Rewards:** Velocity tracking, orientation, posture, gait quality [src/mjlab/tasks/velocity/mdp/rewards.py:27-64]().
- **Applications:** Locomotion control, navigation.

**Configuration location:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:1-355]()

### Motion Tracking Tasks

Motion tracking tasks train policies to imitate reference motions. The robot must follow pre-recorded motion trajectories while handling perturbations and terrain variations.

**Key characteristics:**
- **Command space:** Reference motion frames (joint positions/velocities).
- **Motion data:** Loaded from artifacts (NPZ format).
- **Rewards:** Motion matching, joint tracking, end-effector tracking.

### Manipulation Tasks

Manipulation tasks train policies to interact with objects in the environment, such as grasping, lifting, or placing.

**Key characteristics:**
- **Command space:** Task-specific (e.g., target object pose).
- **Scene:** Robot with manipulable objects.
- **Rewards:** Task completion, contact forces, grasp stability.

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:1-5](), [src/mjlab/tasks/velocity/mdp/rewards.py:27-64]()

---

## Configuration Components

### Observations

Observations define the state information available to the policy and critic. They are organized into `ObservationGroupCfg` [src/mjlab/managers/observation_manager.py:30](), typically `actor` and `critic` [src/mjlab/tasks/velocity/velocity_env_cfg.py:137-148]().

**ObservationTermCfg fields:**
| Field | Type | Description |
|-------|------|-------------|
| `func` | callable | Function to compute the observation [src/mjlab/managers/observation_manager.py:19]() |
| `params` | dict | Parameters passed to the function |
| `noise` | NoiseCfg | Noise model applied to observation |
| `scale` | float | Scaling factor for observation values |

**Example observation term:**
```python
"base_lin_vel": ObservationTermCfg(
    func=mdp.builtin_sensor,
    params={"sensor_name": "robot/imu_lin_vel"},
    noise=Unoise(n_min=-0.5, n_max=0.5),
)
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:77-81]()

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:73-148](), [src/mjlab/managers/observation_manager.py:19-30]()

### Actions

Actions define how policy outputs are converted to robot control signals. The most common action type is `JointPositionActionCfg` [src/mjlab/envs/mdp/actions/actions.py:176]().

**JointPositionActionCfg fields:**
| Field | Type | Description |
|-------|------|-------------|
| `entity_name` | str | Name of the entity to control [src/mjlab/managers/action_manager.py:26]() |
| `actuator_names` | tuple | Regex patterns matching actuator names [src/mjlab/envs/mdp/actions/actions.py:27]() |
| `scale` | float | Scaling factor for action values |
| `use_default_offset` | bool | Add default joint positions to actions [src/mjlab/envs/mdp/actions/actions.py:179]() |

**Example:**
```python
actions: dict[str, ActionTermCfg] = {
    "joint_pos": JointPositionActionCfg(
        entity_name="robot",
        actuator_names=(".*",),
        scale=0.5,
        use_default_offset=True,
    )
}
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:164-171]()

**Sources:** [src/mjlab/envs/mdp/actions/actions.py:176-186](), [src/mjlab/tasks/velocity/velocity_env_cfg.py:164-171]()

### Commands

Commands specify target behaviors for the robot. The command manager samples new commands at regular intervals.

**UniformVelocityCommandCfg** [src/mjlab/tasks/velocity/mdp/commands.py:32]() for velocity tasks:
| Field | Type | Description |
|-------|------|-------------|
| `entity_name` | str | Entity to command |
| `resampling_time_range` | tuple | Time range (min, max) for resampling [src/mjlab/tasks/velocity/velocity_env_cfg.py:180]() |
| `heading_command` | bool | Enable heading-based control [src/mjlab/tasks/velocity/velocity_env_cfg.py:184]() |

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:177-194](), [src/mjlab/tasks/velocity/mdp/commands.py:32]()

### Rewards

Rewards define objectives. Each reward term has a weight and a function that computes a scalar reward per environment. Reward terms must return a tensor of shape `(num_envs,)` [tests/test_terminations.py:120-130]().

Title: Reward Logic Data Flow
```mermaid
graph LR
    subgraph "Logic"
    RwdFunc["Reward Function (e.g. track_linear_velocity)"]
    RwdCfg["RewardTermCfg"]
    end

    subgraph "DataSource"
    EntityData["EntityData [src/mjlab/entity/entity_data.py]"]
    CmdMgr["CommandManager [src/mjlab/managers/command_manager.py]"]
    end

    RwdFunc --- RwdCfg
    RwdFunc --> EntityData
    RwdFunc --> CmdMgr
```

**Velocity tracking example:**
```python
"track_linear_velocity": RewardTermCfg(
    func=mdp.track_linear_velocity,
    weight=2.0,
    params={"command_name": "twist", "std": math.sqrt(0.25)},
)
```
The reward uses an exponential kernel: `exp(-error^2 / std^2)` [src/mjlab/tasks/velocity/mdp/rewards.py:44]().

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:249-253](), [src/mjlab/tasks/velocity/mdp/rewards.py:27-44](), [src/mjlab/envs/mdp/rewards.py:1-160](), [tests/test_terminations.py:120-130]()

### Terminations

Terminations specify failure or completion conditions. `TerminationManager` validates that every term function returns a tensor of shape `(num_envs,)` [tests/test_terminations.py:120-130]().

**Example terminations:**
```python
terminations = {
    "time_out": TerminationTermCfg(
        func=mdp.time_out, 
        time_out=True
    ),
    "out_of_terrain_bounds": TerminationTermCfg(
        func=mdp.out_of_terrain_bounds,
        params={"margin": 0.3},
    ),
}
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:284-290](), [src/mjlab/tasks/velocity/mdp/terminations.py:32-68]()

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:284-290](), [src/mjlab/tasks/velocity/mdp/terminations.py:32-68](), [tests/test_terminations.py:120-130]()

### Events

Events apply domain randomization and interventions. Modes include `startup`, `reset`, `interval`, and `step` [src/mjlab/managers/event_manager.py:101-122]().

**Push perturbations:**
```python
"push_robot": EventTermCfg(
    func=mdp.push_by_setting_velocity,
    mode="interval",
    interval_range_s=(1.0, 3.0),
    params={"velocity_range": {"x": (-0.5, 0.5), ...}},
),
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:223-237]()

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:200-247](), [src/mjlab/managers/event_manager.py:101-143]()

---

## Task Definition Flow

The following diagram shows how a task configuration is constructed and used by the system.

Title: Task Configuration Flow
```mermaid
graph TB
    BaseFactory["make_velocity_env_cfg() [src/mjlab/tasks/velocity/velocity_env_cfg.py]"]
    RobotConfig["unitree_g1_rough_env_cfg() [src/mjlab/tasks/velocity/config/g1/env_cfgs.py]"]
    EnvInit["ManagerBasedRlEnv.__init__() [src/mjlab/envs/manager_based_rl_env.py]"]
    
    BaseFactory --> BaseCfg["Base ManagerBasedRlEnvCfg"]
    BaseCfg --> RobotConfig
    RobotConfig --> FinalCfg["Final ManagerBasedRlEnvCfg"]
    FinalCfg --> EnvInit
    
    EnvInit --> ActionMgr["ActionManager [src/mjlab/managers/action_manager.py]"]
    EnvInit --> RewardMgr["RewardManager [src/mjlab/managers/reward_manager.py]"]
    EnvInit --> ObsMgr["ObservationManager [src/mjlab/managers/observation_manager.py]"]
```

**Implementation pattern:**
1. **Base factory** creates a generic task configuration [src/mjlab/tasks/velocity/velocity_env_cfg.py:39]().
2. **Robot-specific config** calls the factory and customizes it (e.g., setting `geom_names` for `ContactSensorCfg`) [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:27-185]().
3. **Environment initialization** consumes the config to build runtime managers [src/mjlab/envs/manager_based_rl_env.py:177-250]().

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:39-354](), [src/mjlab/tasks/velocity/config/g1/env_cfgs.py:25-185](), [src/mjlab/envs/manager_based_rl_env.py:166-250]()

---

## Scene and Simulation Configuration

Every task includes scene and simulation parameters.

**Simulation configuration:**
```python
sim=SimulationCfg(
    mujoco=MujocoCfg(
        timestep=0.005,
        iterations=10,
    ),
),
decimation=4,
episode_length_s=20.0,
```
[src/mjlab/tasks/velocity/velocity_env_cfg.py:318-354]()

| Field | Description |
|-------|-------------|
| `timestep` | Physics timestep (seconds) [src/mjlab/sim/sim.py:30]() |
| `decimation` | Control steps per physics step [src/mjlab/envs/manager_based_rl_env.py:65]() |
| `episode_length_s` | Episode duration in seconds [src/mjlab/envs/manager_based_rl_env.py:107]() |

With `timestep=0.005` and `decimation=4`, the control frequency is 50 Hz.

**Sources:** [src/mjlab/tasks/velocity/velocity_env_cfg.py:318-354](), [src/mjlab/envs/manager_based_rl_env.py:52-165]()

---

