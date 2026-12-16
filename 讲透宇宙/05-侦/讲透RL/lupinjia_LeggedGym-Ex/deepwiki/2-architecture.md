<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 2 Architecture · fetched 2026-12-07 -->

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/simulator/simulator.py](legged_gym/simulator/simulator.py)

</details>



This page describes the overall layered design of LeggedGym-Ex: how entry-point scripts connect to the task registry, how the environment class hierarchy is structured, how the simulator abstraction decouples environments from physics backends, and how the rsl_rl training library fits in. For a high-level project overview, see the [Overview](#1). For installation and the `SIMULATOR` environment variable, see [Getting Started](#1.1).

---

## Layered Overview

LeggedGym-Ex implements a five-layer architecture with clear separation of concerns. Each layer depends only on the layer directly below it, enabling researchers to mix-and-match robots, RL methods, and simulators without code modification.

**System Layers Diagram**

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        CLI["Command Line Interface<br/>train.py, play.py"]
        Config["Configuration Files<br/>*_config.py"]
    end
    
    subgraph "Layer 2: Core Framework"
        TaskReg["Task Registry<br/>task_registry.register()"]
        Helpers["Utilities<br/>helpers.py"]
    end
    
    subgraph "Layer 3: RL Methods"
        WTW["Walk These Ways<br/>GO2WTW"]
        TS["Teacher-Student<br/>Go2TS, LeggedRobotTS"]
        EE["Explicit Estimator<br/>Go2EE, LeggedRobotEE"]
        CAT["Constraints as Terminations<br/>Go2CaT"]
        DreamWaQ["DreamWaQ<br/>Go2Dreamwaq"]
        CTS["Concurrent TS<br/>Go2CTS"]
        Vanilla["Vanilla RL<br/>GO2, TRON1PF"]
    end
    
    subgraph "Layer 4: Environment"
        BaseEnv["LeggedRobot<br/>Base Environment"]
        GO2["GO2 Environments"]
        TRON1["TRON1 Environments"]
        G1["G1 Environments"]
    end
    
    subgraph "Layer 5: Simulator Abstraction"
        SimBase["Simulator ABC<br/>31 abstract methods<br/>190+ properties"]
        IsaacGym["IsaacGymSimulator"]
        Genesis["GenesisSimulator"]
        IsaacLab["IsaacLabSimulator"]
    end
    
    CLI --> TaskReg
    Config --> TaskReg
    TaskReg --> Helpers
    
    TaskReg --> WTW
    TaskReg --> TS
    TaskReg --> EE
    TaskReg --> CAT
    TaskReg --> DreamWaQ
    TaskReg --> CTS
    TaskReg --> Vanilla
    
    WTW --> GO2
    TS --> GO2
    EE --> GO2
    CAT --> GO2
    DreamWaQ --> GO2
    CTS --> GO2
    Vanilla --> GO2
    
    EE --> TRON1
    TS --> TRON1
    Vanilla --> TRON1
    
    TS --> G1
    
    GO2 --> BaseEnv
    TRON1 --> BaseEnv
    G1 --> BaseEnv
    
    BaseEnv --> SimBase
    SimBase --> IsaacGym
    SimBase --> Genesis
    SimBase --> IsaacLab
```

**Layer Responsibilities:**

| Layer | Components | Responsibilities |
|---|---|---|
| **User Interface** | `train.py`, `play.py`, config files | Entry points, command-line arguments, configuration loading |
| **Core Framework** | `task_registry`, `helpers.py` | Environment factory, checkpoint loading, policy export |
| **RL Methods** | WTW, TS, EE, CAT, DreamWaQ, CTS, Vanilla | Algorithm-specific observation/reward/training logic |
| **Environment** | `LeggedRobot`, robot-specific classes | Observation computation, reward calculation, episode management, curriculum |
| **Simulator Abstraction** | `Simulator` ABC, concrete backends | Physics simulation, state updates, domain randomization |

Sources: [legged_gym/envs/base/base_task.py:1-67](), [legged_gym/envs/base/legged_robot.py:1-36](), [legged_gym/envs/__init__.py:81-96](), [legged_gym/simulator/simulator.py:1-633](), [README.md:1-71]()

---

## Simulator Selection

The active physics backend is chosen once at import time. `legged_gym/__init__.py` reads either Python version or the `SIMULATOR` environment variable to set the module-level constant `SIMULATOR`.

| Python Version | `SIMULATOR` env var | Backend selected |
|---|---|---|
| 3.6 – 3.8 | (not checked) | `"isaacgym"` |
| ≥ 3.10 | `genesis` | `"genesis"` |
| ≥ 3.10 | `isaaclab` | `"isaaclab"` |

Sources: [legged_gym/__init__.py:1-36]()

`BaseTask.__init__` reads the `SIMULATOR` constant and constructs the matching simulator object [legged_gym/envs/base/base_task.py:41-48]():

```python
if SIMULATOR == "genesis":
    self.simulator = GenesisSimulator(cfg, sim_params, sim_device, self.headless)
elif SIMULATOR == "isaacgym":
    self.simulator = IsaacGymSimulator(cfg, sim_params, sim_device, self.headless)
elif SIMULATOR == "isaaclab":
    self.simulator = IsaacLabSimulator(cfg, sim_params, sim_device, self.headless)
```

From that point onward, every layer above interacts only with `self.simulator`, an instance of the abstract `Simulator` base class. No environment or training code imports a backend-specific class directly.

---

## Environment Class Hierarchy

The environment hierarchy uses a three-tier inheritance pattern that separates base functionality, method-specific capabilities, and robot implementations.

**Environment Inheritance Diagram**

```mermaid
graph TB
    subgraph "Tier 1: Base Layer"
        BaseTask["BaseTask<br/>Framework Integration"]
        LeggedRobot["LeggedRobot<br/>Core RL Environment<br/>• 4096 parallel envs<br/>• Observation computation<br/>• Reward aggregation<br/>• Termination checking<br/>• Curriculum learning"]
        BaseTask --> LeggedRobot
    end
    
    subgraph "Tier 2: Specialized Types"
        LeggedRobotTS["LeggedRobotTS<br/>Teacher-Student<br/>• obs_history<br/>• critic_obs<br/>• privileged_obs<br/>• frame stacking"]
        
        LeggedRobotEE["LeggedRobotEE<br/>Explicit Estimator<br/>• estimator_features<br/>• estimator_labels<br/>• state prediction"]
        
        LeggedRobotWaQ["LeggedRobotWaQ<br/>DreamWaQ<br/>• VAE inference<br/>• terrain imagination"]
        
        LeggedRobot --> LeggedRobotTS
        LeggedRobot --> LeggedRobotEE
        LeggedRobot --> LeggedRobotWaQ
    end
    
    subgraph "Tier 3: Robot Implementations"
        GO2["GO2<br/>Vanilla RL<br/>45 obs, 12 actions"]
        GO2WTW["GO2WTW<br/>Walk These Ways<br/>Periodic gait reward"]
        GO2TS["GO2TS<br/>Teacher-Student<br/>20 frame history"]
        GO2EE["GO2EE<br/>Explicit Estimator<br/>24 estimator labels"]
        GO2CAT["GO2CAT<br/>Constraints as Terminations"]
        GO2DreamWaQ["GO2DreamWaQ<br/>DreamWaQ"]
        GO2CTS["GO2CTS<br/>Concurrent TS"]
        
        TRON1PF["TRON1PF<br/>Point Foot Biped<br/>27 obs, 6 DOF"]
        TRON1SF["TRON1SF<br/>Sole Foot Biped<br/>33 obs, 8 DOF"]
        
        G1TS["G1TS<br/>Humanoid TS"]
        
        LeggedRobot --> GO2
        LeggedRobotTS --> GO2WTW
        LeggedRobotTS --> GO2TS
        LeggedRobotEE --> GO2EE
        LeggedRobot --> GO2CAT
        LeggedRobotWaQ --> GO2DreamWaQ
        LeggedRobot --> GO2CTS
        
        LeggedRobot --> TRON1SF
        LeggedRobotEE --> TRON1PF
        
        LeggedRobotTS --> G1TS
    end
```

Sources: [legged_gym/envs/base/base_task.py:9-66](), [legged_gym/envs/base/legged_robot.py:16-36](), [legged_gym/envs/__init__.py:32-96]()

**Inheritance Tiers:**

| Tier | Purpose | Examples |
|---|---|---|
| **Base Layer** | Provides core RL functionality shared by all environments | `BaseTask`, `LeggedRobot` |
| **Specialized Types** | Adds method-specific capabilities (history buffers, estimator labels, VAE) | `LeggedRobotTS`, `LeggedRobotEE`, `LeggedRobotWaQ` |
| **Robot Implementations** | Combines robot specifics with method choices | `GO2`, `GO2WTW`, `GO2TS`, `TRON1PF`, `G1TS` |

This design allows mixing robot platforms with RL methods through inheritance composition rather than duplication.

### BaseTask

[legged_gym/envs/base/base_task.py]() is the root of the environment hierarchy. Its responsibilities are:

- Allocate shared PyTorch buffers: `obs_buf`, `rew_buf`, `reset_buf`, `episode_length_buf`, `privileged_obs_buf`.
- Instantiate the correct `Simulator` subclass based on `SIMULATOR`.
- Declare abstract `step()` and `reset_idx()` that subclasses must implement.
- Provide `num_envs`, `num_obs`, `num_privileged_obs`, `num_actions` properties for the training library.

### Specialized Environment Types

Intermediate classes extend `LeggedRobot` to add method-specific observation processing:

**LeggedRobotTS** ([legged_gym/envs/base/legged_robot_ts.py]()): Teacher-student asymmetric training
- Maintains `obs_history_deque` for 20-frame history stacking
- Maintains `critic_obs_deque` for privileged observation buffer
- Overrides `compute_observations()` to populate both actor and critic observation streams

**LeggedRobotEE** ([legged_gym/envs/base/legged_robot_ee.py]()): Explicit state estimator
- Adds `estimator_features` (20-frame observation history) 
- Adds `estimator_labels` (24-dim ground truth: linear velocity, contact states, feet positions)
- Provides data for concurrent policy + estimator training

**LeggedRobotWaQ** ([legged_gym/envs/base/legged_robot_waq.py]()): DreamWaQ terrain imagination
- Maintains `next_state_buf` for VAE training
- Computes `explicit_labels_buf` for terrain representation learning
- Supports implicit terrain encoding through variational autoencoder

### LeggedRobot

[legged_gym/envs/base/legged_robot.py]() extends `BaseTask` and provides the full per-step lifecycle. It manages 4096 parallel environments and delegates all physics I/O to `self.simulator` using only the abstract `Simulator` interface.

**Per-step Lifecycle Sequence**

```mermaid
sequenceDiagram
    participant Runner as "Runner (rsl_rl)"
    participant Env as "LeggedRobot"
    participant Sim as "Simulator (ABC)"

    Runner->>Env: "step(actions)"
    Env->>Env: "_pre_sim_step(actions)"
    Note over Env: "Clip actions, update history"
    Env->>Sim: "step(actions)"
    Note over Sim: "Physics advances"
    Env->>Sim: "post_physics_step()"
    Note over Sim: "Refresh states"
    Env->>Env: "_post_physics_step_callback()"
    Note over Env: "Resample commands, push robots"
    Env->>Env: "check_termination()"
    Note over Env: "Contact/gravity checks"
    Env->>Env: "compute_reward()"
    Note over Env: "Iterate reward_functions"
    Env->>Env: "reset_idx(env_ids)"
    Env->>Sim: "reset_idx(env_ids)"
    Env->>Sim: "update_depth_images()"
    Env->>Env: "compute_observations()"
    Note over Env: "Concatenate state + noise"
    Env-->>Runner: "obs_buf, privileged_obs_buf,<br/>rew_buf, reset_buf, extras"
```

Sources: [legged_gym/envs/base/legged_robot.py:37-76]()

**Key Methods and Their Roles:**

| Method | Location | Role |
|---|---|---|
| `step(actions)` | [legged_robot.py:37-53]() | Clips actions, calls `_pre_sim_step`, drives `simulator.step`, then `post_physics_step` |
| `post_physics_step()` | [legged_robot.py:55-76]() | Calls termination, reward, reset, and observation in order |
| `check_termination()` | [legged_robot.py:78-93]() | Sets `reset_buf` based on contact forces, projected gravity, and time limits |
| `compute_reward()` | [legged_robot.py:151-169]() | Iterates `reward_functions` list; clips if `only_positive_rewards` is enabled |
| `compute_observations()` | [legged_robot.py:171-223]() | Concatenates `simulator` state properties into `obs_buf` and `privileged_obs_buf` |
| `reset_idx(env_ids)` | [legged_robot.py:95-150]() | Calls `_reset_dofs`, `_reset_root_states`, `simulator.reset_idx`; logs episode sums |
| `_prepare_reward_function()` | [legged_robot.py:419-442]() | Scans `cfg.rewards.scales` for non-zero entries, resolves `_reward_<name>` methods by name |
| `_init_buffers()` | [legged_robot.py:388-417]() | Allocates `commands`, `actions`, `last_actions`, `feet_air_time`, action queue |
| `_update_terrain_curriculum()` | [legged_robot.py:255-273]() | Moves environments to harder/easier terrains based on distance traveled |
| `_update_command_curriculum()` | [legged_robot.py:344-356]() | Increases velocity command ranges when tracking performance exceeds threshold |

---

## Simulator Abstraction Layer

The abstract `Simulator` class in [legged_gym/simulator/simulator.py:6-633]() defines the contract that all physics backends must satisfy. It declares **31 abstract methods** and **190+ properties** that provide a uniform interface to robot state and physics operations. `LeggedRobot` and its subclasses read robot state only through `Simulator` properties and call actions only through `Simulator` methods.

**Simulator ABC Interface Contract**

```mermaid
graph TB
    subgraph "Simulator ABC"
        Abstract["Simulator (ABC)<br/>31 Abstract Methods<br/>190+ Properties"]
        
        PublicAPI["Public API<br/>• step(actions)<br/>• reset_idx(env_ids)<br/>• post_physics_step()<br/>• update_sensors()<br/>• push_robots()"]
        
        ProtectedAPI["Protected API<br/>• _create_sim()<br/>• _create_envs()<br/>• _init_buffers()<br/>• _compute_torques()<br/>• _randomize_friction/mass/com/pd_gain"]
        
        Properties["190+ Properties<br/>State: base_pos/quat/lin_vel/ang_vel<br/>DOF: dof_pos/vel, torques<br/>Contact: link_contact_forces<br/>Terrain: measured_heights<br/>DR: dr_friction_values/added_base_mass"]
        
        Abstract --> PublicAPI
        Abstract --> ProtectedAPI
        Abstract --> Properties
    end
    
    subgraph "Concrete Implementations"
        ILab["IsaacLabSimulator<br/>• SimulationContext<br/>• Articulation<br/>• ContactSensor<br/>• Runtime DR"]
        
        Gen["GenesisSimulator<br/>• gs.Scene<br/>• gs.Entity<br/>• Batch build<br/>• Built-in sensors"]
        
        IGym["IsaacGymSimulator<br/>• gymapi.Gym<br/>• Per-env creation<br/>• WarpCam<br/>• Creation-time DR"]
    end
    
    Abstract --> ILab
    Abstract --> Gen
    Abstract --> IGym
```

Sources: [legged_gym/simulator/simulator.py:6-633](), [legged_gym/simulator/__init__.py:1-4]()

**Key Simulator Methods:**

| Category | Methods | Purpose |
|---|---|---|
| **Simulation** | `step()`, `post_physics_step()` | Advance physics, refresh states |
| **Reset** | `reset_idx()`, `reset_dofs()`, `reset_root_states()` | Reset environments, DOF states, root states |
| **Sensors** | `update_sensors()`, `update_depth_images()` | Update sensor readings |
| **Curriculum** | `update_terrain_curriculum()` | Move environments between terrain difficulties |
| **Perturbations** | `push_robots()`, `push_links()` | Apply domain randomization forces |
| **Visualization** | `draw_debug_vis()`, `set_viewer_camera()` | Debug rendering |

**Key Simulator Properties:**

| Category | Properties | Description |
|---|---|---|
| **Base State** | `base_pos`, `base_quat`, `base_lin_vel`, `base_ang_vel`, `projected_gravity` | Root body kinematics |
| **DOF State** | `dof_pos`, `dof_vel`, `last_dof_vel`, `torques` | Joint positions, velocities, torques |
| **Contact** | `link_contact_forces`, `link_contact_states` | Contact forces on all links |
| **Feet** | `feet_pos`, `feet_vel`, `last_feet_vel` | Foot kinematics |
| **Terrain** | `measured_heights`, `height_around_feet`, `normal_vector_around_feet` | Terrain sampling |
| **Domain Rand** | `dr_friction_values`, `dr_added_base_mass`, `dr_base_com_bias`, `dr_kp_scale`, `dr_kd_scale` | Privileged information |
| **Limits** | `dof_pos_limits`, `dof_vel_limits`, `torque_limits` | Joint limits |
| **Indices** | `feet_indices`, `termination_contact_indices`, `penalized_contact_indices` | Link/contact index mappings |

**Concrete Backend Implementations:**

| Class | File | Physics Engine | Key Characteristics |
|---|---|---|---|
| `IsaacGymSimulator` | `legged_gym/simulator/isaacgym_simulator.py` | PhysX via Isaac Gym | Per-environment creation loop, domain randomization at creation time, WarpCam depth sensors |
| `GenesisSimulator` | `legged_gym/simulator/genesis_simulator.py` | Genesis rigid solver | Batch scene building, GPU-accelerated physics, built-in depth cameras |
| `IsaacLabSimulator` | `legged_gym/simulator/isaaclab_simulator.py` | PhysX via Isaac Lab | Clone-based parallel environments, runtime domain randomization, modern sensor APIs |

The simulator abstraction is the cornerstone of LeggedGym-Ex's flexibility. By ensuring all backends implement the same 31 methods and 190+ properties, environments remain portable across physics engines without any code changes.

For detailed documentation of each backend, see [Simulator Backends](#3).

---

## Task Registry

All environments are registered in [legged_gym/envs/__init__.py:83-96]() using:

```python
task_registry.register("go2", GO2, GO2Cfg(), GO2CfgPPO())
task_registry.register("go2_ts", Go2TS, Go2TSCfg(), Go2TSCfgPPO())
# ... etc.
```

`task_registry` maps a string name to a triple `(EnvClass, env_cfg_instance, ppo_cfg_instance)`. `train.py` and `play.py` pass the task name as a CLI argument; the registry's `make_env` and `make_alg_runner` methods create the environment and training runner from that name.

For the full registry API description, see [Task Registry](#2.3).

---

## Configuration System

Every environment has two associated config classes, both derived from `BaseConfig`:

| Base Config Class | Purpose |
|---|---|
| `LeggedRobotCfg` | Environment parameters: terrain, control, rewards, domain randomization, sensors |
| `LeggedRobotCfgPPO` | Training parameters: policy network dims, PPO hyperparameters, runner class names |

`LeggedRobotCfgPPO.runner` contains three string fields that the runner uses to dynamically look up classes by name at training start:

| Field | Default value | Selects |
|---|---|---|
| `runner_class_name` | `'OnPolicyRunner'` | The runner object managing the training loop |
| `policy_class_name` | `'ActorCritic'` | The actor-critic network architecture |
| `algorithm_class_name` | `'PPO'` | The RL update algorithm |

Sources: [legged_gym/envs/base/legged_robot_config.py:274-322]()

Concrete robot configurations inherit from `LeggedRobotCfg` / `LeggedRobotCfgPPO` and override only the fields they need to change. For example, `Go2TSCfg` inherits from `LeggedRobotTSCfg` which itself inherits from `LeggedRobotCfg` [legged_gym/envs/go2/go2_ts/go2_ts_config.py:1-92]().

For the full configuration reference, see [Configuration Reference](#7).

---

## Training Library Integration

The rsl_rl library sits above the environment layer. Each PPO variant pairs a runner, a storage class, and a policy module:

| Variant | Runner | Policy Module | Storage |
|---|---|---|---|
| Base PPO | `OnPolicyRunner` | `ActorCritic` | `RolloutStorage` |
| Teacher-Student | `TSRunner` | `ActorCriticTS` | `RolloutStorageTS` |
| Explicit Estimator | `EERunner` | `ActorCriticEE` | `RolloutStorageEE` |
| DreamWaQ | `DreamWaQRunner` | `ActorCriticDreamWaQ` | — |
| Concurrent TS | `CTSRunner` | `ActorCriticCTS` | `RolloutStorageCTS` |

The runner communicates with the environment exclusively through the `VecEnv`-style interface: `env.step(actions)` → `(obs, privileged_obs, rewards, dones, extras)` and `env.reset()`.

For details on each algorithm, see [Reinforcement Learning Algorithms](#5). For the end-to-end training walkthrough, see [Training Pipeline](#6.1).

---

