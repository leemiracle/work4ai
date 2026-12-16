<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · extra page Height and Orientation Tracking · fetched 2026-12-07 -->

# Height and Orientation Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/data/Robots/Flamingo/flamingo_light_v1_1/flamingo_light_v1.1.zip](lab/flamingo/assets/data/Robots/Flamingo/flamingo_light_v1_1/flamingo_light_v1.1.zip)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py)

</details>



## Purpose and Scope

This document describes locomotion tasks that extend basic velocity tracking with additional height and orientation control objectives. These tasks enable the robot to simultaneously track linear/angular velocity commands while maintaining specified z-positions or body orientations.

- For basic velocity tracking without height/orientation control, see [Stand and Drive](#4.1.1)
- For event-based jumping behaviors, see [Track Jump](#4.1.2)
- For position-reaching tasks on complex terrain, see [Position Reaching Tasks](#4.2)

Three specialized task variants are covered:
- **track_z**: Tracks commanded base height (z-position) while following velocity commands
- **track_rp**: Tracks commanded roll and pitch orientations while following velocity commands
- **track_yk**: Tracks commanded yaw orientation while following velocity commands

All variants operate on flat terrain and extend the base velocity command structure with additional control dimensions.

---

## Command System Architecture

Height and orientation tracking tasks extend the standard `base_velocity` command with additional command channels. The command system determines both the target velocities and the target height/orientation states.

```mermaid
graph TB
    subgraph "Command Generation"
        BaseVelCmd["UniformVelocityCommand<br/>base_velocity"]
        RollPitchCmd["UniformPositionCommand<br/>roll_pitch"]
        
        BaseVelCmd -->|"lin_vel_x, lin_vel_y"| LinVel["Linear Velocity<br/>Command [m/s]"]
        BaseVelCmd -->|"ang_vel_z"| AngVel["Angular Velocity<br/>Command [rad/s]"]
        BaseVelCmd -->|"pos_z"| PosZ["Height Command<br/>[m]"]
        
        RollPitchCmd -->|"roll, pitch"| RollPitch["Orientation Command<br/>[rad]"]
    end
    
    subgraph "Observation Injection"
        VelObs["velocity_commands<br/>NoneStackPolicy"]
        RPObs["roll_pitch_commands<br/>NoneStackPolicy"]
        
        LinVel --> VelObs
        AngVel --> VelObs
        PosZ --> VelObs
        RollPitch --> RPObs
    end
    
    subgraph "Reward Computation"
        TrackVel["track_lin_vel_xy_exp<br/>track_ang_vel_z_exp"]
        TrackHeight["track_base_height<br/>track_pos_z_exp"]
        TrackRP["track_roll_pitch<br/>track_base_roll_pitch_exp"]
        
        VelObs --> TrackVel
        VelObs --> TrackHeight
        RPObs --> TrackRP
    end
```

**Sources:** 
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:186-192]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:36-46]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:64-92]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:126-147]()

---

## Track Z: Height Tracking Task

The `track_z` task trains the robot to maintain a commanded height above the ground while tracking velocity commands. The height command extends the 4th dimension of `base_velocity` with a target z-position.

### Task Configuration

| Configuration Class | `FlamingoFlatEnvCfg` |
|---------------------|----------------------|
| Base Class | `LocomotionVelocityFlatEnvCfg` |
| Robot Asset | `FLAMINGO_CFG` (rev01_5_2) |
| Terrain Type | Flat plane |
| Primary Objective | Track commanded height while following velocity commands |
| Episode Length | 20 seconds |

**Command Ranges:**

| Command Dimension | Range | Unit | Description |
|-------------------|-------|------|-------------|
| `lin_vel_x` | (-1.5, 1.5) | m/s | Forward/backward velocity |
| `lin_vel_y` | (0.0, 0.0) | m/s | Lateral velocity (disabled) |
| `ang_vel_z` | (-2.5, 2.5) | rad/s | Yaw angular velocity |
| `pos_z` | (0.19972, 0.36288) | m | Target base height above ground |

The height range spans from a crouched position (0.20m) to an extended stance (0.36m), enabling exploration of different locomotion gaits.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:117-201]()

### Reward Structure for Height Tracking

```mermaid
graph LR
    subgraph "Height Rewards"
        TrackHeight["track_base_height<br/>weight: 2.5"]
        TrackHeightFine["track_base_height_fine_grained<br/>weight: 1.25"]
        FlatOrient["flat_orientation_l2<br/>weight: -10.0"]
        
        TrackHeight -->|"track_pos_z_exp<br/>temperature: 8.0"| HeightError["exp(-error² * temp)"]
        TrackHeightFine -->|"track_pos_z_exp<br/>temperature: 32.0"| HeightErrorFine["exp(-error² * temp)"]
        FlatOrient -->|"flat_euler_angle_l2"| OrientError["||roll, pitch||²"]
    end
    
    subgraph "Velocity Rewards"
        TrackLinVel["track_lin_vel_xy_exp<br/>weight: 1.0"]
        TrackAngVel["track_ang_vel_z_exp<br/>weight: 0.75"]
    end
    
    subgraph "Regularization"
        JointDev["joint_deviation<br/>weight: -10.0"]
        TorquesL2["dof_torques_l2<br/>weight: -5.0e-5"]
        ActionRate["action_rate_l2<br/>weight: -0.01"]
    end
```

The height tracking reward uses an **exponential kernel** with two temperature scales:
- **Coarse tracking** (temp=8.0): Provides broad reward basin for initial learning
- **Fine-grained tracking** (temp=32.0): Sharpens precision near target height

**Key Reward Functions:**

| Reward Term | Function | Weight | Purpose |
|-------------|----------|--------|---------|
| `track_base_height` | `track_pos_z_exp` | 2.5 | Primary height tracking with coarse tolerance |
| `track_base_height_fine_grained` | `track_pos_z_exp` | 1.25 | Precision height tracking |
| `flat_orientation_l2` | `flat_euler_angle_l2` | -10.0 | Keep body level (penalize roll/pitch) |
| `joint_deviation` | `joint_deviation_zero_l1` | -10.0 | Prefer neutral hip joint positions |

The `flat_orientation_l2` reward is **stronger** (-10.0 vs -5.0 in stand_drive) because maintaining level orientation is critical when operating at varying heights.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:34-114]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:64-92]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:149-160]()

### Height Reward Function Implementation

The `track_pos_z_exp` function computes height tracking reward using exponential decay:

```mermaid
graph TD
    GetHeight["Get current base height<br/>asset.data.root_link_pos_w[:, 2]"]
    GetCmd["Get commanded height<br/>command[:, 3]"]
    
    GetHeight --> ComputeError["Compute error<br/>error = (current - commanded)²"]
    GetCmd --> ComputeError
    
    ComputeError --> ExpKernel["Exponential kernel<br/>reward = exp(-error * temperature)"]
    
    Temp8["temperature: 8.0<br/>(coarse)"] -.->|"controls reward sharpness"| ExpKernel
    Temp32["temperature: 32.0<br/>(fine-grained)"] -.->|"controls reward sharpness"| ExpKernel
```

The exponential kernel provides several advantages:
- **Smooth gradient**: No discontinuities for policy gradient estimation
- **Non-zero rewards**: Even distant states receive small positive signal
- **Temperature tuning**: Higher temperature = sharper peak around target

**Mathematical Form:**

$$\text{reward} = \exp(-\text{temperature} \cdot (\text{current\_height} - \text{commanded\_height})^2)$$

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:64-92]()

### Observation Configuration

Height tracking disables terrain-related observations since the task operates on flat terrain:

| Observation Group | Disabled Observations |
|-------------------|----------------------|
| `none_stack_policy` | `height_scan`, `base_lin_vel`, `base_pos_z`, `is_contact`, `lift_mask`, `event_commands` |
| `none_stack_critic` | `base_height_scan`, `left_wheel_height_scan`, `right_wheel_height_scan`, `event_commands` |

The commanded height (`pos_z`) is included in `velocity_commands` observation, providing the policy with the target height at each timestep.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:141-157]()

---

## Track Roll-Pitch: Orientation Tracking Task

The `track_rp` task trains the robot to maintain commanded roll and pitch orientations while tracking velocity commands. This enables balancing behaviors and dynamic body orientation control.

### Task Configuration

| Configuration Class | `FlamingoFlatEnvCfg` |
|---------------------|----------------------|
| Base Class | `LocomotionVelocityFlatEnvCfg` |
| Robot Asset | `FLAMINGO_CFG` (rev01_5_2) |
| Terrain Type | Flat plane |
| Primary Objective | Track commanded roll/pitch while following velocity commands |
| Episode Length | 20 seconds |

**Command System:**

The task introduces a separate `roll_pitch` command generator:

```python
roll_pitch = mdp.UniformPositionCommandCfg(
    asset_name="robot",
    resampling_time_range=(5.0, 10.0),
    rel_standing_envs=0.2,
    ranges=mdp.UniformPositionCommandCfg.Ranges(
        roll=(-0.45, 0.45), 
        pitch=(-0.5, 0.5)
    ),
)
```

| Command Parameter | Value | Description |
|-------------------|-------|-------------|
| Resampling Time | 5.0 - 10.0 s | How often new orientation commands are generated |
| Roll Range | ±0.45 rad (±25.8°) | Maximum roll angle deviation |
| Pitch Range | ±0.5 rad (±28.6°) | Maximum pitch angle deviation |
| Standing Environments | 20% | Fraction of envs receiving zero orientation command |

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:36-46]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:135-217]()

### Reward Structure for Orientation Tracking

```mermaid
graph TB
    subgraph "Orientation Rewards"
        TrackRP["track_roll_pitch<br/>weight: 2.5<br/>temperature: 6.0"]
        TrackRPFine["track_roll_pitch_fine_grained<br/>weight: 1.25<br/>temperature: 28.0"]
        BaseHeight["base_range_height<br/>weight: -15.0"]
    end
    
    subgraph "Computation Flow"
        GetQuat["Get base quaternion<br/>root_link_quat_w"]
        EulerConvert["euler_xyz_from_quat"]
        MapAngles["Map to [-π, π]"]
        GetCmd["Get roll_pitch command"]
        
        GetQuat --> EulerConvert
        EulerConvert --> MapAngles
        MapAngles --> CompError["Compute norm error"]
        GetCmd --> CompError
        CompError --> ExpReward["exp(-error * temp)"]
    end
    
    subgraph "Velocity Rewards"
        TrackLinVel["track_lin_vel_xy_exp<br/>weight: 1.0"]
        TrackAngVel["track_ang_vel_z_exp<br/>weight: 0.75"]
    end
```

**Key Differences from Height Tracking:**

| Aspect | track_z | track_rp |
|--------|---------|----------|
| Primary Reward | Height tracking | Roll-pitch tracking |
| Orientation Penalty | Flat orientation (-10.0) | None (orientation is the objective) |
| Height Reward | None | Fixed height maintenance (-15.0) |
| Command Resampling | 3-8 seconds | Separate roll-pitch: 5-10 seconds |

The orientation tracking uses similar dual-temperature exponential rewards but targets roll/pitch angles rather than height.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:48-133]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:126-147]()

### Orientation Reward Function Implementation

The `track_base_roll_pitch_exp` function computes orientation tracking reward:

```mermaid
graph TD
    ExtractQuat["Extract quaternion<br/>asset.data.root_link_quat_w"]
    ConvertEuler["Convert to Euler angles<br/>euler_xyz_from_quat(quat)"]
    
    ExtractQuat --> ConvertEuler
    ConvertEuler --> MapRoll["Map roll to [-π, π]<br/>(r + π) % 2π - π"]
    ConvertEuler --> MapPitch["Map pitch to [-π, π]<br/>(p + π) % 2π - π"]
    
    GetCommand["Get roll_pitch command<br/>env.command_manager.get_command"]
    
    MapRoll --> Stack["Stack [roll, pitch]"]
    MapPitch --> Stack
    
    Stack --> ComputeError["Compute error norm<br/>||command - current||²"]
    GetCommand --> ComputeError
    
    ComputeError --> ExpKernel["Exponential kernel<br/>exp(-error * temperature)"]
```

**Angle Mapping:**

Euler angles are mapped from [0, 2π] to [-π, π] to ensure shortest-path error computation. This prevents the policy from learning to rotate the "long way around" when tracking orientation changes.

**Temperature Scaling:**

| Reward Term | Temperature | Behavior |
|-------------|-------------|----------|
| Coarse tracking | 6.0 | Broad reward basin for exploration |
| Fine-grained tracking | 28.0 | Sharp reward peak for precision |

Higher temperature (28.0 vs 32.0 in height tracking) reflects that orientation errors have different physical implications than height errors.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/mdp/rewards.py:126-147]()

### Roll-Pitch Command Observation

The `roll_pitch_commands` observation provides the policy with current orientation targets:

```mermaid
graph LR
    RPGenerator["UniformPositionCommand<br/>roll_pitch generator"]
    RPGenerator -->|"resamples every 5-10s"| Commands["roll_pitch_commands<br/>observation [2D]"]
    
    Commands --> Policy["Policy Network<br/>NoneStackPolicy group"]
    Commands --> Critic["Critic Network<br/>NoneStackCritic group"]
    
    Policy --> Actions["Joint actions<br/>hip/shoulder/leg"]
```

The observation is placed in the **NoneStackPolicy** group (not stacked over time) since orientation commands change infrequently compared to proprioceptive state.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:161-174]()

---

## Configuration Comparison

The following table summarizes key configuration differences between height and orientation tracking tasks:

| Configuration | track_z | track_rp | stand_drive (baseline) |
|---------------|---------|----------|------------------------|
| **Command Dimensions** | | | |
| `pos_z` range | (0.19972, 0.36288) m | (0.0, 0.0) m | (0.0, 0.0) m |
| `roll_pitch` command | None | (-0.45, 0.45) / (-0.5, 0.5) rad | None |
| **Primary Tracking Rewards** | | | |
| Height tracking | 2.5 + 1.25 | None | None |
| Orientation tracking | None | 2.5 + 1.25 | None |
| **Posture Rewards** | | | |
| Flat orientation | -10.0 | None (conflicting) | -5.0 |
| Base height | None | -15.0 (fixed target) | -25.0 (adaptive) |
| **Regularization** | | | |
| Joint deviation | -10.0 | -5.0 | -1.0 (hip), -0.5 (shoulder) |
| Shoulder align | -0.5 | -0.1 | -0.2 |
| Leg align | -0.5 | -0.1 | -0.1 |
| **Command Resampling** | | | |
| Velocity commands | 3-8 s | 3-8 s | 6-8 s |
| Special commands | N/A | 5-10 s (roll_pitch) | N/A |

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:34-114]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:48-133]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:34-126]()

---

## Task Registration and Usage

Both height and orientation tracking tasks are registered with Isaac Lab's gym interface:

| Task Name Pattern | Example | Command |
|-------------------|---------|---------|
| Height tracking | `Isaac-Velocity-Flat-Flamingo-track-z-v0` | Track commanded base height |
| Orientation tracking | `Isaac-Velocity-Flat-Flamingo-track-rp-v0` | Track commanded roll/pitch angles |

**Training Example:**

```bash
# Train height tracking task
python scripts/rsl_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-track-z-v0 \
    --num_envs 4096 \
    --max_iterations 25000

# Train orientation tracking task  
python scripts/rsl_rl/train.py \
    --task Isaac-Velocity-Flat-Flamingo-track-rp-v0 \
    --num_envs 4096 \
    --max_iterations 25000
```

**Play Mode (Evaluation):**

Both tasks provide `_PLAY` configuration variants that:
- Disable observation corruption (`enable_corruption = False`)
- Reduce domain randomization ranges
- Enable debug visualization
- Use smaller environment counts for rendering

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:204-264]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:220-281]()

---

## Implementation Notes

### Exponential Reward Kernel Behavior

The exponential kernel `exp(-error² * temperature)` provides several desirable properties for continuous control:

```mermaid
graph LR
    ZeroError["error = 0<br/>reward = 1.0"]
    SmallError["small error<br/>reward ≈ 0.8-0.95"]
    LargeError["large error<br/>reward ≈ 0.01-0.1"]
    
    ZeroError -->|"perfect tracking"| MaxReward["Maximum reward"]
    SmallError -->|"acceptable tracking"| ModerateReward["Moderate reward"]
    LargeError -->|"poor tracking"| MinReward["Minimal reward"]
    
    Temperature["Temperature parameter"] -.->|"controls steepness"| SmallError
```

**Advantages over L2 penalties:**
- Always positive (useful for PPO value estimation)
- Smooth gradients everywhere
- Non-zero reward at all states (exploration incentive)
- Tunable via temperature parameter

### Observation Group Assignment

Height and orientation commands are placed in different observation groups based on their update frequency:

| Observation Type | Update Frequency | Group | Reason |
|------------------|------------------|-------|--------|
| `velocity_commands` (including `pos_z`) | 3-8 seconds | NoneStackPolicy | Commands change slowly |
| `roll_pitch_commands` | 5-10 seconds | NoneStackPolicy | Separate resampling rate |
| Joint states | Every timestep | StackPolicy | High-frequency proprioception |

This design prevents stacking slowly-changing commands, which would waste observation space without providing temporal information.

**Sources:**
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:141-157]()
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_rp/flat_env_track_rp_cfg.py:161-174]()

---

