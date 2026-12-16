<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · extra page Stand and Drive · fetched 2026-12-07 -->

# Stand and Drive

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/flamingo/flamingo_light_v1.py](lab/flamingo/assets/flamingo/flamingo_light_v1.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py)

</details>



This page documents the **stand and drive** task, which is the fundamental velocity tracking task for training locomotion policies on Flamingo robots. The robot learns to maintain an upright posture while tracking commanded linear (x, y) and angular (z) velocities on flat or rough terrain.

For tasks involving jumping behaviors with event-based rewards, see [Track Jump](#4.1.2). For tasks involving additional height or orientation tracking, see [Height and Orientation Tracking](#4.1.3).

---

## Task Overview

The stand and drive task implements basic omnidirectional locomotion where the robot tracks velocity commands while maintaining balance. The task exists in three primary variants:

| Variant | Robot | Terrain | Configuration File |
|---------|-------|---------|-------------------|
| **Flat - Standard** | Flamingo rev.0.1.4 | Flat plane | [flat_env_stand_drive_cfg.py:129-221]() |
| **Flat - Light** | Flamingo Light v1 | Flat plane | [flat_env_stand_drive_cfg.py:121-216]() (flamingo_light_env) |
| **Rough** | Flamingo rev.0.1.4 | Procedural terrain | [rough_env_stand_drive_cfg.py:204-284]() |

All variants inherit from base environment configurations (`LocomotionVelocityFlatEnvCfg` or `LocomotionVelocityRoughEnvCfg`) and customize reward functions, command ranges, and domain randomization parameters for the specific task.

**Sources:** [flat_env_stand_drive_cfg.py:1-284]() (flamingo_env), [flat_env_stand_drive_cfg.py:1-283]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:1-353]()

---

## Configuration Class Hierarchy

```mermaid
graph TB
    ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>Isaac Lab Base"]
    
    LocomotionVelocityFlatEnvCfg["LocomotionVelocityFlatEnvCfg<br/>velocity_env_cfg.py:531"]
    LocomotionVelocityRoughEnvCfg["LocomotionVelocityRoughEnvCfg<br/>velocity_env_cfg.py:471"]
    
    FlamingoFlatEnvCfg_Standard["FlamingoFlatEnvCfg<br/>flamingo_env/flat_env/stand_drive"]
    FlamingoFlatEnvCfg_Light["FlamingoFlatEnvCfg<br/>flamingo_light_env/flat_env/stand_drive"]
    FlamingoRoughEnvCfg["FlamingoRoughEnvCfg<br/>flamingo_env/rough_env/stand_drive"]
    
    FlamingoFlatEnvCfg_PLAY_Standard["FlamingoFlatEnvCfg_PLAY<br/>Evaluation variant"]
    FlamingoFlatEnvCfg_PLAY_Light["FlamingoFlatEnvCfg_PLAY<br/>Evaluation variant"]
    FlamingoRoughEnvCfg_PLAY["FlamingoRoughEnvCfg_PLAY<br/>Evaluation variant"]
    
    ManagerBasedRLEnvCfg --> LocomotionVelocityFlatEnvCfg
    ManagerBasedRLEnvCfg --> LocomotionVelocityRoughEnvCfg
    
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatEnvCfg_Standard
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatEnvCfg_Light
    LocomotionVelocityRoughEnvCfg --> FlamingoRoughEnvCfg
    
    FlamingoFlatEnvCfg_Standard --> FlamingoFlatEnvCfg_PLAY_Standard
    FlamingoFlatEnvCfg_Light --> FlamingoFlatEnvCfg_PLAY_Light
    FlamingoRoughEnvCfg --> FlamingoRoughEnvCfg_PLAY
    
    style ManagerBasedRLEnvCfg fill:#f9f9f9
    style LocomotionVelocityFlatEnvCfg fill:#e8f4f8
    style LocomotionVelocityRoughEnvCfg fill:#e8f4f8
    style FlamingoFlatEnvCfg_Standard fill:#fff4e6
    style FlamingoFlatEnvCfg_Light fill:#fff4e6
    style FlamingoRoughEnvCfg fill:#fff4e6
```

**Diagram: Configuration Inheritance Structure**

The stand and drive configurations extend base locomotion environment classes, inheriting scene setup, observation groups, and event configurations. Each task-specific configuration class overrides the `rewards` attribute with task-specific reward terms and customizes command ranges, sensor setups, and randomization parameters in `__post_init__`.

**Sources:** [flat_env_stand_drive_cfg.py:129]() (flamingo_env), [flat_env_stand_drive_cfg.py:121]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:204](), [velocity_env_cfg.py:471-587]()

---

## Command Specifications

The task uses `UniformVelocityWithZCommandCfg` to generate random velocity commands that the robot must track. Commands are resampled at regular intervals to provide curriculum variation.

### Flamingo Standard - Flat Terrain

```python
# Command ranges defined in flat_env_stand_drive_cfg.py:208-212
self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)  # m/s
self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)   # m/s (no lateral)
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)  # rad/s
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)       # m (no height cmd)
```

### Flamingo Light - Flat Terrain

```python
# Command ranges defined in flat_env_stand_drive_cfg.py:205-209
self.commands.base_velocity.ranges.lin_vel_x = (-1.0, 1.0)  # m/s (reduced)
self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)   # m/s
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)  # rad/s
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)       # m
```

### Flamingo - Rough Terrain

```python
# Command ranges defined in rough_env_stand_drive_cfg.py:272-276
self.commands.base_velocity.ranges.lin_vel_x = (-0.75, 0.75)  # m/s (reduced)
self.commands.base_velocity.ranges.lin_vel_y = (-0.75, 0.75)  # m/s (enabled)
self.commands.base_velocity.ranges.ang_vel_z = (-2.0, 2.0)    # rad/s
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)         # m
```

**Key Differences:**
- Rough terrain enables **lateral velocity** (`lin_vel_y`) for omnidirectional motion
- Rough terrain reduces maximum speeds for stability on uneven ground
- Flamingo Light uses conservative speeds suitable for educational platform

**Sources:** [flat_env_stand_drive_cfg.py:208-212]() (flamingo_env), [flat_env_stand_drive_cfg.py:205-209]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:272-276]()

---

## Reward Function Structure

```mermaid
graph TB
    subgraph "Velocity Tracking"
        track_lin_vel_xy_exp["track_lin_vel_xy_exp<br/>mdp.track_lin_vel_xy_link_exp<br/>weight: 2.0-4.0"]
        track_ang_vel_z_exp["track_ang_vel_z_exp<br/>mdp.track_ang_vel_z_link_exp<br/>weight: 1.0-2.0"]
    end
    
    subgraph "Posture Maintenance"
        flat_orientation_l2["flat_orientation_l2<br/>mdp.flat_orientation_l2<br/>weight: -5.0 to -10.0"]
        base_height["base_height<br/>mdp.base_height_adaptive_l2<br/>weight: -25.0 to -500.0"]
    end
    
    subgraph "Joint Regularization"
        joint_deviation_hip["joint_deviation_hip<br/>mdp.joint_deviation_l1<br/>weight: -0.1 to -1.0"]
        dof_pos_limits["dof_pos_limits_*<br/>mdp.joint_pos_limits<br/>weight: -1.0"]
        shoulder_align_l1["shoulder_align_l1<br/>mdp.joint_align_l1<br/>weight: -0.2 to -0.5"]
    end
    
    subgraph "Efficiency & Smoothness"
        dof_torques_l2["dof_torques_l2<br/>mdp.joint_torques_l2<br/>weight: -5.0e-5 to -5.0e-4"]
        dof_acc_l2["dof_acc_l2<br/>mdp.joint_acc_l2<br/>weight: -2.5e-7"]
        action_rate_l2["action_rate_l2<br/>mdp.action_rate_l2<br/>weight: -0.01"]
    end
    
    subgraph "Safety & Constraints"
        termination_penalty["termination_penalty<br/>mdp.is_terminated<br/>weight: -200.0"]
        undesired_contacts["undesired_contacts<br/>mdp.undesired_contacts<br/>weight: -0.5 to -1.0"]
    end
    
    TotalReward["Weighted Sum<br/>Total Reward Signal"]
    
    track_lin_vel_xy_exp --> TotalReward
    track_ang_vel_z_exp --> TotalReward
    flat_orientation_l2 --> TotalReward
    base_height --> TotalReward
    joint_deviation_hip --> TotalReward
    dof_pos_limits --> TotalReward
    shoulder_align_l1 --> TotalReward
    dof_torques_l2 --> TotalReward
    dof_acc_l2 --> TotalReward
    action_rate_l2 --> TotalReward
    termination_penalty --> TotalReward
    undesired_contacts --> TotalReward
```

**Diagram: Reward Component Architecture**

The reward function combines multiple weighted terms to shape the desired behavior. All stand and drive variants follow this general structure with variant-specific weight tuning.

**Sources:** [flat_env_stand_drive_cfg.py:34-125]() (flamingo_env), [flat_env_stand_drive_cfg.py:41-119]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:38-201]()

---

## Reward Term Details

### Flamingo Standard - Flat Terrain

| Category | Term | Function | Weight | Notes |
|----------|------|----------|--------|-------|
| **Tracking** | `track_lin_vel_xy_exp` | [mdp.track_lin_vel_xy_link_exp]() | 2.0 | Exponential kernel, std=0.5 |
| | `track_ang_vel_z_exp` | [mdp.track_ang_vel_z_link_exp]() | 1.0 | Exponential kernel, std=0.5 |
| **Posture** | `flat_orientation_l2` | [mdp.flat_orientation_l2]() | -5.0 | Penalize roll/pitch deviation |
| | `base_height` | [mdp.base_height_adaptive_l2]() | -25.0 | Target: 0.4535m |
| **Joints** | `joint_deviation_hip` | [mdp.joint_deviation_zero_l1]() | -1.0 | Keep hips near zero |
| | `joint_deviation_shoulder` | [mdp.joint_deviation_zero_l1]() | -0.5 | Keep shoulders near zero |
| | `dof_pos_limits_{hip,shoulder,leg}` | [mdp.joint_pos_limits]() | -1.0 each | Avoid joint limits |
| | `shoulder_align_l1` | [mdp.joint_align_l1]() | -0.2 | Symmetric shoulders |
| | `leg_align_l1` | [mdp.joint_align_l1]() | -0.1 | Symmetric legs |
| **Safety** | `undesired_contacts` | [mdp.undesired_contacts]() | -0.5 | Shoulder/hip contact |
| | `joint_applied_torque_limits` | [mdp.applied_torque_limits]() | -0.1 | Avoid torque saturation |
| **Efficiency** | `lin_vel_z_l2` | [mdp.lin_vel_z_link_l2]() | -1.0 | Minimize vertical velocity |
| | `ang_vel_xy_l2` | [mdp.ang_vel_xy_link_l2]() | -0.05 | Minimize roll/pitch rates |
| | `dof_torques_l2` | [mdp.joint_torques_l2]() | -5.0e-5 | Minimize torques |
| | `dof_acc_l2` | [mdp.joint_acc_l2]() | -2.5e-7 | Smooth accelerations |
| | `action_rate_l2` | [mdp.action_rate_l2]() | -0.01 | Smooth actions |
| **Terminal** | `termination_penalty` | [mdp.is_terminated]() | -200.0 | Strong failure penalty |

**Sources:** [flat_env_stand_drive_cfg.py:34-125]()

### Flamingo Light - Flat Terrain

Key differences from standard Flamingo:

| Term | Weight | Notes |
|------|--------|-------|
| `track_lin_vel_xy_exp` | 3.0 | Higher tracking reward |
| `track_ang_vel_z_exp` | 2.0 | Higher tracking reward |
| `flat_orientation` | -10.0 | Uses `flat_euler_angle_l2` instead |
| `base_height` | -500.0 | Much stronger height penalty, target: 0.310m |
| `dof_torques_{joints,wheels}_l2` | -5.0e-4 | Separate for joints/wheels |
| `dof_acc_{joints,wheels}_l2` | -2.5e-7 | Separate for joints/wheels |
| `same_foot_x_position` | -5.0 | Penalize foot misalignment in x |

The Flamingo Light variant emphasizes maintaining precise height and orientation due to its educational platform requirements with simplified 2-DOF action space (shoulder joints only for stance, wheel velocities for motion).

**Sources:** [flat_env_stand_drive_cfg.py:41-119]() (flamingo_light_env), [flat_env_stand_drive_cfg.py:22-38]()

### Flamingo - Rough Terrain

Additional/modified terms for rough terrain locomotion:

| Term | Weight | Notes |
|------|--------|-------|
| `track_lin_vel_xy_exp` | 4.0 | Higher weight for tracking |
| `penalize_ang_vel_z_when_lin_vel_y` | -5.5 | Reduce spinning during lateral motion |
| `feet_air_time_positive_biped` | 2.5 | Encourage gait with air time |
| `same_foot_x_position` | -50.0 | Strong penalty for foot misalignment |
| `base_range_height` | -50.0 | Adaptive height, target: 0.40288m, uses height scanner |
| `joint_vel_l2` | -5.0e-5 | Non-wheel joint velocity penalty |
| `wheel_vel_l2` | -5.0e-4 | Wheel velocity penalty |
| `joint_torques_l2` | -5.0e-6 | Lighter torque penalty |
| `wheel_torques_l2` | -5.0e-4 | Separate wheel torque penalty |

The rough terrain variant includes gait rewards (`feet_air_time_positive_biped`) to encourage dynamic stepping and uses terrain-adaptive height tracking with the `height_scanner` sensor.

**Sources:** [rough_env_stand_drive_cfg.py:38-201](), [rough_env_stand_drive_cfg.py:12]()

---

## Action Space Configuration

### Flamingo Standard

The standard Flamingo uses a 6-DOF action space inherited from the base configuration:

- **Joint Position Control**: Hip, shoulder, and leg joints
- **Wheel Velocity Control**: Left and right wheel joints

All joint actions are defined in [velocity_env_cfg.py:162-178]() via `ActionsCfg`.

### Flamingo Light

The Flamingo Light uses a reduced 2-DOF action space for simplified control:

```python
# Defined in flat_env_stand_drive_cfg.py:22-38 (flamingo_light_env)
@configclass
class FlamingoEduActionsCfg:
    joint_pos = mdp.JointPositionActionCfg(
        asset_name="robot",
        joint_names=["left_shoulder_joint", "right_shoulder_joint"],
        scale=1.0,
        use_default_offset=False,
        preserve_order=True,
    )
    wheel_vel = mdp.JointVelocityActionCfg(
        asset_name="robot",
        joint_names=["left_wheel_joint", "right_wheel_joint"],
        scale=20.0,
        use_default_offset=False,
        preserve_order=True
    )
```

This configuration eliminates hip and leg joint control, relying only on shoulder joints for stance adjustment and wheel velocities for locomotion.

**Sources:** [flat_env_stand_drive_cfg.py:22-38]() (flamingo_light_env), [velocity_env_cfg.py:162-178]()

---

## Observation Configuration

The stand and drive tasks use a four-group observation architecture (see [Observation System](#3.2)). For flat terrain variants, many exteroceptive sensors are disabled to simplify the observation space.

### Disabled Sensors for Flat Terrain

```python
# Defined in flat_env_stand_drive_cfg.py:148-161 (flamingo_env)
self.scene.height_scanner = None
self.scene.base_height_scanner = None
self.scene.left_wheel_height_scanner = None
self.scene.right_wheel_height_scanner = None
self.scene.left_mask_sensor = None
self.scene.right_mask_sensor = None

# Corresponding observations removed
self.observations.none_stack_critic.height_scan = None
self.observations.none_stack_critic.base_height_scan = None
# ... etc
```

### Disabled Observation Terms for Flat Terrain

For flat terrain, the following observations are removed from the policy:

- `height_scan`: Terrain height map (no terrain variation)
- `base_lin_vel`: Linear velocity feedback (relies on proprioception)
- `base_pos_z`: Absolute height (uses fixed height reward instead)
- `current_reward`: Current reward signal
- `is_contact`: Foot contact states
- `lift_mask`: Obstacle detection mask
- `roll_pitch_commands`: Orientation commands (not used in stand_drive)
- `event_commands`: Event trigger commands (not used in stand_drive)

**Sources:** [flat_env_stand_drive_cfg.py:148-178]() (flamingo_env), [flat_env_stand_drive_cfg.py:133-167]() (flamingo_light_env)

### Rough Terrain Observations

The rough terrain variant retains the `height_scanner` for terrain perception:

```python
# Defined in rough_env_stand_drive_cfg.py:215-242
# Only disable fine-grained height scanners
self.scene.base_height_scanner = None
self.scene.left_wheel_height_scanner = None
self.scene.right_wheel_height_scanner = None
self.scene.left_mask_sensor = None
self.scene.right_mask_sensor = None

# Keep height_scan in observations for terrain awareness
# Policy receives height_scan in none_stack_policy group
```

The coarse `height_scanner` (0.8×0.8m grid) provides terrain elevation data used by the `base_range_height` reward term for adaptive height tracking.

**Sources:** [rough_env_stand_drive_cfg.py:215-242](), [velocity_env_cfg.py:68-75]()

---

## Domain Randomization

```mermaid
graph LR
    subgraph "Startup Randomization"
        physics_material["physics_material<br/>friction: 0.3-1.0<br/>startup mode"]
        add_base_mass["add_base_mass<br/>mass: -0.75 to +3.0 kg<br/>startup mode"]
        actuator_gains["randomize_*_actuator_gains<br/>stiffness/damping: 0.7-1.3x<br/>startup mode"]
        com_positions["randomize_com_positions<br/>COM: -0.05 to -0.02 m<br/>startup mode"]
    end
    
    subgraph "Reset Randomization"
        reset_base["reset_base<br/>pose: ±0.5m, yaw: ±π<br/>vel: ±0.25 rad/s<br/>reset mode"]
        reset_robot_joints["reset_robot_joints<br/>position: ±0.1 rad<br/>reset mode"]
    end
    
    subgraph "Interval Randomization"
        push_robot["push_robot<br/>velocity: ±1.0 m/s<br/>interval: 13-15s<br/>interval mode"]
    end
    
    Robot["Robot Instance"]
    
    physics_material --> Robot
    add_base_mass --> Robot
    actuator_gains --> Robot
    com_positions --> Robot
    reset_base --> Robot
    reset_robot_joints --> Robot
    push_robot --> Robot
```

**Diagram: Domain Randomization Event Pipeline**

The stand and drive tasks apply domain randomization across three phases to improve sim-to-real transfer.

**Sources:** [flat_env_stand_drive_cfg.py:181-205]() (flamingo_env), [rough_env_stand_drive_cfg.py:244-269]()

---

## Domain Randomization Parameters

### Flamingo Standard - Flat Terrain

| Event | Mode | Parameters | Location |
|-------|------|------------|----------|
| **Physics Material** | startup | static_friction: 0.3-1.0<br/>dynamic_friction: 0.3-0.8<br/>bodies: `.*_link` | [lines 192-194]() |
| **Base Mass** | startup | mass_range: -0.75 to +3.0 kg<br/>body: `base_link` | [lines 188-189]() |
| **Actuator Gains** | startup | Inherited from base config | [velocity_env_cfg.py:341-375]() |
| **COM Position** | startup | Inherited from base config | [velocity_env_cfg.py:377-385]() |
| **Reset Base** | reset | pose_range: x,y: ±0.5m, yaw: ±π<br/>vel_range: roll,pitch: ±0.25 rad/s | [lines 195-205]() |
| **Reset Joints** | reset | position_range: ±0.1 rad<br/>velocity_range: 0.0 | [line 181]() |
| **Push Robot** | interval (13-15s) | velocity_range: x,y,z: ±1.0 m/s | [lines 183-186]() |

### Flamingo Light - Flat Terrain

Key differences:

| Event | Parameters | Notes |
|-------|------------|-------|
| **Base Mass** | -1.0 to +2.0 kg | Lighter range for educational platform |
| **Push Robot** | velocity: ±0.5 m/s | Gentler disturbances |

**Sources:** [flat_env_stand_drive_cfg.py:169-195]() (flamingo_light_env)

### Flamingo - Rough Terrain

Similar to flat terrain standard with minor adjustments:

| Event | Parameters | Notes |
|-------|------------|-------|
| **Push Robot** | interval: 10-15s<br/>velocity: ±1.0 m/s | More frequent disturbances |

**Sources:** [rough_env_stand_drive_cfg.py:244-269]()

---

## Termination Conditions

All stand and drive variants use consistent termination criteria inherited from the base configuration with task-specific body specifications:

| Termination | Function | Parameters |
|-------------|----------|------------|
| `time_out` | [mdp.time_out]() | `episode_length_s`: 20.0s |
| `base_contact` | [mdp.illegal_contact]() | Trigger on contact with protected bodies, threshold: 1.0N |
| `terrain_out_of_bounds` | [mdp.terrain_out_of_bounds]() | Distance buffer: 3.0m (rough terrain only) |

### Protected Bodies

**Flamingo Standard:**
```python
# Defined in flat_env_stand_drive_cfg.py:215-220
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "base_link",
    ".*_hip_link",
    ".*_shoulder_link",
    ".*_leg_link",
]
```

**Flamingo Light:**
```python
# Defined in flat_env_stand_drive_cfg.py:212-215 (flamingo_light_env)
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "left_leg_link",
    "right_leg_link",
]
```

The Flamingo Light variant only terminates on leg contact, allowing more tolerance for the simplified morphology.

**Sources:** [flat_env_stand_drive_cfg.py:215-220]() (flamingo_env), [flat_env_stand_drive_cfg.py:212-215]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:279-283]()

---

## Play Configuration

Each task provides a `*_PLAY` configuration variant that modifies parameters for evaluation and visualization.

### Key Modifications in Play Mode

| Parameter | Training | Play | Purpose |
|-----------|----------|------|---------|
| `episode_length_s` | 20.0 | 20.0 | Same duration |
| `sim.render_interval` | (not set) | `self.decimation` | Enable visualization |
| `debug_vis` | False | True | Show debug overlays |
| `enable_corruption` | True | False | Disable observation noise |
| `reset_robot_joints.position_range` | ±0.1 | ±0.2 (or 0.0) | More/less initial variation |
| `push_robot.interval_range_s` | 13-15s | 5.5-6.5s | More frequent (or disabled) |
| `add_base_mass.mass_range` | -0.75 to +3.0 | -0.75 to +1.0 | Reduced mass variation |
| `reset_base.pose_range` | ±0.5m, ±π yaw | 0.0 (centered) | Consistent starting position |
| `reset_base.velocity_range` | ±0.25 rad/s | 0.0 | Zero initial velocity |

### Rough Terrain Play Modifications

```python
# Defined in rough_env_stand_drive_cfg.py:287-353
self.scene.num_envs = 100  # Reduced from 4096
self.scene.env_spacing = 2.5
self.scene.terrain.max_init_terrain_level = None  # Random placement
self.scene.terrain.terrain_generator.num_rows = 5  # Reduced from default
self.scene.terrain.terrain_generator.num_cols = 5
self.scene.terrain.terrain_generator.curriculum = True  # Enable visual variety
```

The rough terrain play configuration creates a smaller scene (100 environments instead of 4096) with reduced terrain complexity for efficient evaluation.

**Sources:** [flat_env_stand_drive_cfg.py:225-283]() (flamingo_env), [flat_env_stand_drive_cfg.py:218-283]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:287-353]()

---

## Task Registration

The stand and drive tasks are registered with Isaac Lab's gym interface using the following naming conventions:

```python
# Flamingo Standard - Flat
Isaac-Velocity-Flat-Flamingo-stand_drive-v1
Isaac-Velocity-Flat-Flamingo-stand_drive-Play-v1

# Flamingo Light - Flat  
Isaac-Velocity-Flat-Flamingo-Light-stand_drive-v1
Isaac-Velocity-Flat-Flamingo-Light-stand_drive-Play-v1

# Flamingo - Rough
Isaac-Velocity-Rough-Flamingo-stand_drive-v1
Isaac-Velocity-Rough-Flamingo-stand_drive-Play-v1
```

Tasks are registered using the `@configclass` decorator on configuration classes and imported by the task registry system. See [Task Registration](#3.6) for details on the registration mechanism.

**Training Example:**
```bash
python scripts/train.py --task Isaac-Velocity-Flat-Flamingo-stand_drive-v1 --num_envs 4096
```

**Evaluation Example:**
```bash
python scripts/play.py --task Isaac-Velocity-Flat-Flamingo-stand_drive-Play-v1 --num_envs 64 --load_run 2024-01-15_12-34-56
```

**Sources:** Task naming conventions follow patterns in [velocity_env_cfg.py:471-587]()

---

## Curriculum Learning

Some stand and drive configurations include optional curriculum learning to progressively increase task difficulty.

### Velocity Range Curriculum

```python
# Defined in flat_env_stand_drive_cfg.py:21-30 (flamingo_env)
@configclass
class FlamingoCurriculumCfg(CurriculumCfg):
    modify_base_velocity_range = CurrTerm(
        func=mdp.modify_base_velocity_range,
        params={
            "term_name": "base_velocity",
            "mod_range": {"lin_vel_x": (-2.0, 2.0), "ang_vel_z": (-3.14, 3.14)},
            "num_steps": 25000,
        },
    )
```

This curriculum term gradually expands the velocity command ranges from the initial configuration values to the specified maximum values over 25,000 training iterations. The curriculum is **commented out by default** in the task configurations:

```python
# Line 132 (flamingo_env):
# curriculum: FlamingoCurriculumCfg = FlamingoCurriculumCfg()
```

To enable curriculum learning, uncomment this line in the configuration.

**Sources:** [flat_env_stand_drive_cfg.py:21-30]() (flamingo_env), [rough_env_stand_drive_cfg.py:22-34]()

---

## Robot Asset Configuration

### Flamingo Standard

```python
# Defined in flat_env_stand_drive_cfg.py:138
from lab.flamingo.assets.flamingo.flamingo_rev03_1_1 import FLAMINGO_CFG
self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

Uses Flamingo revision 0.3.1.1 with full 6-DOF control (hip, shoulder, leg joints + wheels).

### Flamingo Light

```python  
# Defined in flat_env_stand_drive_cfg.py:18 (flamingo_light_env)
from lab.flamingo.assets.flamingo.flamingo_light_v1 import FLAMINGO_CFG
self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

Uses Flamingo Light v1 with simplified 2-DOF control (shoulder joints + wheels only). The asset configuration is defined in [flamingo_light_v1.py:18-85]() with specific actuator limits:

| Joint Type | Effort Limit | Velocity Limit | Stiffness | Damping |
|------------|--------------|----------------|-----------|---------|
| Shoulder | 17.0 Nm | 40.0 rad/s | 65.0 | 1.0 |
| Wheel | 17.0 Nm | 40.0 rad/s | 0.0 | 0.5 |

**Sources:** [flat_env_stand_drive_cfg.py:17,138]() (flamingo_env), [flat_env_stand_drive_cfg.py:18,132]() (flamingo_light_env), [rough_env_stand_drive_cfg.py:18,213](), [flamingo_light_v1.py:18-85]()

---

