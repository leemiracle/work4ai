<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page Basic Go2 · fetched 2026-12-07 -->

# Basic Go2

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



## Purpose and Scope

This page documents the vanilla GO2 environment implementation, which provides a baseline reinforcement learning setup for the Unitree GO2 quadruped robot. This is the simplest GO2 variant without specialized methods like teacher-student learning, explicit estimators, or periodic gait rewards.

For specialized GO2 variants, see:
- Walk These Ways implementation: [4.2.2](#4.2.2)
- Teacher-Student variant: [4.2.3](#4.2.3)
- Explicit Estimator variant: [4.2.4](#4.2.4)
- Other GO2 methods: [4.2](#4.2)

For the base environment mechanics shared across all robots, see [4.1](#4.1).

---

## Overview

The `GO2` environment implements a standard PPO-based RL setup for training locomotion policies on the Unitree GO2 quadruped robot. It features:

- **12 degrees of freedom**: 3 joints per leg (hip, thigh, calf)
- **45-dimensional observation space**: Proprioceptive state without history stacking
- **No privileged observations**: Actor and critic receive identical observations
- **4096 parallel environments**: Standard parallel training setup
- **Curriculum learning**: Progressive command velocity ranges
- **Domain randomization**: Friction, mass, COM, PD gains, push forces

This environment serves as a foundation for more advanced variants and provides a clean baseline for comparison.

**Sources:** [legged_gym/envs/go2/go2_config.py:1-87](), [legged_gym/envs/go2/go2.py:1-134]()

---

## Class Hierarchy

```mermaid
graph TB
    BaseTask["BaseTask<br/>(External Framework)"]
    LeggedRobot["LeggedRobot<br/>legged_gym/envs/base/legged_robot.py<br/>• step()<br/>• reset()<br/>• compute_observations()<br/>• compute_reward()"]
    GO2["GO2<br/>legged_gym/envs/go2/go2.py<br/>• _reset_dofs()<br/>• compute_observations()<br/>• _get_noise_scale_vec()<br/>• _reset_root_states()"]
    
    GO2Cfg["GO2Cfg<br/>legged_gym/envs/go2/go2_config.py<br/>• env: 4096 envs, 45 obs, 12 actions<br/>• rewards: 17+ components<br/>• commands: curriculum enabled<br/>• domain_rand: 7 types"]
    
    Go2FlatCommonCfg["Go2FlatCommonCfg<br/>legged_gym/envs/base/common_cfgs.py<br/>• terrain: flat plane<br/>• init_state: default pose<br/>• control: PD gains<br/>• asset: URDF path"]
    
    BaseTask --> LeggedRobot
    LeggedRobot --> GO2
    
    GO2Cfg -.configures.-> GO2
    Go2FlatCommonCfg -.inherited by.-> GO2Cfg
    
    style GO2 fill:#ffe1e1
    style GO2Cfg fill:#e1f5ff
```

**Sources:** [legged_gym/envs/go2/go2.py:16](), [legged_gym/envs/go2/go2_config.py:5-22]()

---

## Configuration Structure

The `GO2Cfg` class defines all environment parameters through nested configuration classes:

| Configuration Class | Purpose | Key Parameters |
|---------------------|---------|----------------|
| `env` | Environment setup | `num_envs=4096`, `num_observations=45`, `num_actions=12`, `num_privileged_obs=None` |
| `terrain` | Terrain generation | Inherited from `Go2FlatCommonCfg.terrain` (flat plane) |
| `init_state` | Initial robot pose | Inherited from `Go2FlatCommonCfg.init_state` |
| `control` | PD controller | Inherited from `Go2FlatCommonCfg.control` |
| `asset` | Robot model | Inherited from `Go2FlatCommonCfg.asset` (GO2 URDF) |
| `rewards` | Reward function | 17+ components with `only_positive_rewards=True` |
| `commands` | Command sampling | Velocity ranges with curriculum |
| `domain_rand` | Randomization | Friction, mass, COM, push forces |

**Sources:** [legged_gym/envs/go2/go2_config.py:5-75]()

### Environment Parameters

```python
# legged_gym/envs/go2/go2_config.py:7-11
class env( LeggedRobotCfg.env ):
    num_envs = 4096           # Parallel environments
    num_observations = 45     # 48 for sim-only, 45 for deployment
    num_privileged_obs = None # No asymmetric training
    num_actions = 12          # 3 joints × 4 legs
```

The observation count of 45 is optimized for deployment to real robots. The comment indicates that simulation-only training could use 48 dimensions (likely including additional proprioceptive state).

**Sources:** [legged_gym/envs/go2/go2_config.py:7-11]()

---

## Observation Space

The observation vector is constructed in `compute_observations()` with the following structure:

```mermaid
graph LR
    subgraph "Observation Construction"
        Commands["commands[:, :3]<br/>scaled by commands_scale<br/>3 dims"]
        Gravity["projected_gravity<br/>3 dims"]
        AngVel["base_ang_vel<br/>scaled by ang_vel<br/>3 dims"]
        DofPos["dof_pos - default_dof_pos<br/>scaled by dof_pos<br/>12 dims"]
        DofVel["dof_vel<br/>scaled by dof_vel<br/>12 dims"]
        Actions["actions<br/>12 dims"]
        
        Commands --> ObsBuf["obs_buf<br/>45 dims total"]
        Gravity --> ObsBuf
        AngVel --> ObsBuf
        DofPos --> ObsBuf
        DofVel --> ObsBuf
        Actions --> ObsBuf
        
        ObsBuf --> Noise["Add noise if enabled<br/>noise_scale_vec"]
        Noise --> FinalObs["Final observations"]
    end
```

**Sources:** [legged_gym/envs/go2/go2.py:40-65]()

### Observation Components

| Component | Dimensions | Scaling | Description |
|-----------|------------|---------|-------------|
| Commands | 3 | `commands_scale` | Linear velocity x,y and angular velocity yaw targets |
| Projected Gravity | 3 | None | Gravity vector in base frame (roll/pitch indicator) |
| Base Angular Velocity | 3 | `obs_scales.ang_vel` | Angular velocity in base frame |
| DOF Positions | 12 | `obs_scales.dof_pos` | Joint positions relative to default pose |
| DOF Velocities | 12 | `obs_scales.dof_vel` | Joint velocities |
| Previous Actions | 12 | None | Action from previous timestep |

**Total: 45 dimensions**

Optional height measurements can be appended if `cfg.terrain.measure_heights=True`, but this is disabled in the default configuration for deployment compatibility.

**Sources:** [legged_gym/envs/go2/go2.py:47-60]()

### Noise Injection

Observation noise is applied using `_get_noise_scale_vec()`:

```mermaid
graph TD
    NoiseVec["noise_vec = zeros_like(obs_buf)"]
    
    NoiseVec --> C["commands: 0.0<br/>(no noise)"]
    NoiseVec --> G["gravity: noise_scales.gravity × noise_level"]
    NoiseVec --> AV["ang_vel: noise_scales.ang_vel × noise_level"]
    NoiseVec --> DP["dof_pos: noise_scales.dof_pos × noise_level"]
    NoiseVec --> DV["dof_vel: noise_scales.dof_vel × noise_level"]
    NoiseVec --> A["actions: 0.0<br/>(no noise)"]
    
    C --> Apply["obs += (2 × rand - 1) × noise_vec"]
    G --> Apply
    AV --> Apply
    DP --> Apply
    DV --> Apply
    A --> Apply
```

Commands and previous actions are not noised, as they are known exactly. Sensor readings (gravity, velocities, positions) receive noise to improve sim-to-real transfer.

**Sources:** [legged_gym/envs/go2/go2.py:92-117]()

---

## Action Space

The GO2 robot uses **12 continuous actions**, one per joint:

| Leg | Hip Joint | Thigh Joint | Calf Joint |
|-----|-----------|-------------|------------|
| Front Right (FR) | Action[0] | Action[1] | Action[2] |
| Front Left (FL) | Action[3] | Action[4] | Action[5] |
| Rear Right (RR) | Action[6] | Action[7] | Action[8] |
| Rear Left (RL) | Action[9] | Action[10] | Action[11] |

Actions represent target joint positions, which are converted to torques using PD control (configured in `Go2FlatCommonCfg.control`). The control loop runs at the simulation frequency, typically 50 Hz.

**Sources:** [legged_gym/envs/go2/go2_config.py:11]()

---

## Reward Components

The reward function uses **17+ components** weighted by configurable scales:

```mermaid
graph TD
    subgraph "Tracking Rewards"
        T1["tracking_lin_vel: 1.0<br/>Follow linear velocity commands"]
        T2["tracking_ang_vel: 0.5<br/>Follow angular velocity commands"]
    end
    
    subgraph "Gait Quality"
        G1["feet_air_time: 1.0<br/>Encourage swing phase duration"]
        G2["foot_clearance: 0.5<br/>Lift feet during swing"]
    end
    
    subgraph "Constraint Penalties"
        C1["dof_pos_limits: -1.0<br/>Joint limit violations"]
        C2["collision: -1.0<br/>Link collisions"]
        C3["lin_vel_z: -0.5<br/>Vertical velocity penalty"]
        C4["orientation: -1.0<br/>Body tilt penalty"]
    end
    
    subgraph "Smoothness Penalties"
        S1["base_height: -2.0<br/>Deviate from target height"]
        S2["ang_vel_xy: -0.05<br/>Roll/pitch rates"]
        S3["dof_vel: -5e-4<br/>Joint velocities"]
        S4["dof_acc: -2e-7<br/>Joint accelerations"]
        S5["action_rate: -0.01<br/>Action changes"]
        S6["action_smoothness: -0.01<br/>Action smoothness"]
        S7["torques: -2e-4<br/>Motor torques"]
    end
    
    T1 --> Sum["Weighted Sum"]
    T2 --> Sum
    G1 --> Sum
    G2 --> Sum
    C1 --> Sum
    C2 --> Sum
    C3 --> Sum
    C4 --> Sum
    S1 --> Sum
    S2 --> Sum
    S3 --> Sum
    S4 --> Sum
    S5 --> Sum
    S6 --> Sum
    S7 --> Sum
    
    Sum --> Clip["only_positive_rewards=True<br/>Clip to [0, ∞)"]
    Clip --> FinalReward["Final Reward"]
```

**Sources:** [legged_gym/envs/go2/go2_config.py:23-49]()

### Key Reward Parameters

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `soft_dof_pos_limit` | 0.9 | Trigger joint limit penalty at 90% of range |
| `base_height_target` | 0.36 m | Desired body height above ground |
| `foot_clearance_target` | 0.05 m | Desired foot height during swing phase |
| `foot_height_offset` | 0.022 m | Foot coordinate origin above ground |
| `only_positive_rewards` | `True` | Clip negative total rewards to zero |

The `only_positive_rewards=True` setting means that episodes with poor performance receive zero reward rather than negative values, focusing learning on positive reinforcement.

**Sources:** [legged_gym/envs/go2/go2_config.py:24-29]()

---

## Command Curriculum

The environment progressively expands velocity command ranges based on tracking performance:

```python
# legged_gym/envs/go2/go2_config.py:51-61
class commands( LeggedRobotCfg.commands ):
    curriculum = True          # Enable curriculum
    max_curriculum = 1.0       # Maximum curriculum level
    num_commands = 4           # lin_vel_x, lin_vel_y, ang_vel_yaw, heading
    resampling_time = 10.0     # Command change interval [s]
    heading_command = True     # Compute ang_vel from heading error
    
    class ranges:
        lin_vel_x = [-0.5, 0.5]    # [m/s]
        lin_vel_y = [-1.0, 1.0]    # [m/s]
        ang_vel_yaw = [-1, 1]      # [rad/s]
        heading = [-3.14, 3.14]    # [rad]
```

The curriculum starts with smaller velocity ranges and expands them as the robot learns to track commands more accurately. The `heading_command=True` setting means angular velocity is computed from heading error rather than sampled directly.

**Sources:** [legged_gym/envs/go2/go2_config.py:51-61]()

---

## Domain Randomization

The GO2 environment applies 5 types of domain randomization to improve sim-to-real transfer:

| Randomization Type | Enabled | Range | Interval |
|-------------------|---------|-------|----------|
| Friction | ✓ | [0.5, 1.25] | Per-reset |
| Base Mass | ✓ | [-1.0, 1.0] kg | Per-reset |
| COM Displacement | ✓ | ±0.01 m (x,y,z) | Per-reset |
| Push Forces | ✓ | [0, 1.0] m/s | Every 15s |
| PD Gains | (inherited) | [0.8, 1.2]× | Per-reset |

**Sources:** [legged_gym/envs/go2/go2_config.py:63-74]()

### Push Robot Perturbations

```mermaid
graph LR
    Timer["push_interval_s = 15"]
    Timer --> Check{"Time to push?"}
    Check -->|Yes| Sample["Sample random velocity<br/>max_push_vel_xy = 1.0 m/s"]
    Check -->|No| Skip["No perturbation"]
    Sample --> Apply["Apply impulse to base"]
    Apply --> Reset["Reset timer"]
```

External push forces are applied as velocity impulses to the robot base every 15 seconds, simulating unexpected disturbances.

**Sources:** [legged_gym/envs/go2/go2_config.py:68-70]()

---

## Reset Behavior

The GO2 environment overrides two reset methods to customize initialization:

### DOF Reset

```mermaid
graph TD
    ResetDofs["_reset_dofs(env_ids)"]
    
    ResetDofs --> ZeroVel["dof_vel = zeros(len(env_ids), 12)"]
    ResetDofs --> InitPos["dof_pos = zeros(len(env_ids), 12)"]
    
    InitPos --> Hip["Hip joints [0,3,6,9]<br/>default + rand(-0.2, 0.2)"]
    InitPos --> Thigh["Thigh joints [1,4,7,10]<br/>default + rand(-0.4, 0.4)"]
    InitPos --> Calf["Calf joints [2,5,8,11]<br/>default + rand(-0.4, 0.4)"]
    
    Hip --> Set["simulator.reset_dofs()"]
    Thigh --> Set
    Calf --> Set
    ZeroVel --> Set
```

Joint positions are initialized near the default standing pose with random offsets:
- **Hip joints**: ±0.2 rad randomization
- **Thigh joints**: ±0.4 rad randomization  
- **Calf joints**: ±0.4 rad randomization

All joint velocities are initialized to zero.

**Sources:** [legged_gym/envs/go2/go2.py:17-37]()

### Root State Reset

```mermaid
graph TD
    ResetRoot["_reset_root_states(env_ids)"]
    
    ResetRoot --> Pos["base_pos = base_init_pos + env_origins"]
    Pos --> PosNoise["Add rand(-0.5, 0.5) to xy"]
    
    ResetRoot --> Quat["base_quat = base_init_quat"]
    ResetRoot --> LinVel["base_lin_vel = zeros(3)"]
    ResetRoot --> AngVel["base_ang_vel = zeros(3)"]
    
    PosNoise --> Set["simulator.reset_root_states()"]
    Quat --> Set
    LinVel --> Set
    AngVel --> Set
```

The base position is initialized at the environment origin with ±0.5 m randomization in x,y. The orientation is set to upright (default quaternion), and all velocities are zero.

**Sources:** [legged_gym/envs/go2/go2.py:119-134]()

---

## Training Configuration

The `GO2CfgPPO` class configures the PPO training algorithm:

```python
# legged_gym/envs/go2/go2_config.py:76-87
class GO2CfgPPO( LeggedRobotCfgPPO ):
    class runner:
        run_name = 'simple_rl'          # Base experiment name
        experiment_name = 'go2'          # Parent directory
        save_interval = 200              # Checkpoint every 200 iters
        max_iterations = 1500            # Total training iterations
```

The `run_name` is automatically suffixed with the simulator backend (`_genesis`, `_isaacgym`, or `_isaaclab`) to differentiate experiments.

Training outputs are saved to: `logs/go2/simple_rl_{simulator}/`

**Sources:** [legged_gym/envs/go2/go2_config.py:76-87]()

---

## Comparison with GO2 Variants

| Feature | Basic GO2 | GO2WTW | GO2TS | GO2EE |
|---------|-----------|--------|-------|-------|
| Base Class | `LeggedRobot` | `LeggedRobotTS` | `LeggedRobotTS` | `LeggedRobotEE` |
| Observations | 45 | 45 + 4 clock | 45 × 20 frames | 45 × 20 frames |
| Privileged Obs | None | 94 | 94 | 94 |
| Actions | 12 | 12 | 12 | 12 |
| Special Features | None | Periodic gait rewards | History encoder | State estimator |
| Estimator Labels | - | - | - | 24 dims |
| Gait Types | Free-form | 4 types (curriculum) | Free-form | Free-form |

The basic GO2 provides the simplest setup, suitable for:
- Baseline comparisons
- Initial prototyping
- Deployment with minimal inference overhead
- Testing new reward functions

For more advanced behaviors, see the specialized variants in [4.2](#4.2).

**Sources:** [legged_gym/envs/go2/go2_config.py:1-87](), [legged_gym/envs/go2/go2.py:1-134]()

---

## Usage Example

To train the basic GO2 environment:

```bash
python legged_gym/scripts/train.py --task=go2
```

To run a trained policy:

```bash
python legged_gym/scripts/play.py --task=go2 --load_run=<run_name>
```

For configuration customization and export instructions, see [5.1](#5.1) and [5.3](#5.3).

---

