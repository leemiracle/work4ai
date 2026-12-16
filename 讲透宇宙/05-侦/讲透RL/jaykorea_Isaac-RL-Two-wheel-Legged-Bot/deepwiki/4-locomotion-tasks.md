<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · page 4 Locomotion Tasks · fetched 2026-12-07 -->

# Locomotion Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py](lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/rough_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py](lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)

</details>



This page provides an overview of the locomotion tasks available in the lab.flamingo extension. Tasks are organized into three main categories: velocity tracking, position reaching, and specialized behaviors. Each task defines a specific learning objective with corresponding reward structures, observation spaces, and terrain configurations. For information about the robot assets used in these tasks, see [Robot Assets](#2). For details about training and execution workflows, see [Training and Execution](#5).

## Task Categories Overview

The locomotion tasks are organized by their primary objective and terrain type.

**Task Hierarchy**
```mermaid
graph TD
    Root["Locomotion Tasks"]
    
    Root --> VelTasks["Velocity Tracking Tasks"]
    Root --> PosTasks["Position Reaching Tasks"]
    
    VelTasks --> VelFlat["Flat Terrain"]
    VelTasks --> VelRough["Rough Terrain"]
    
    VelFlat --> StandDriveFlat["stand_drive<br/>FlamingoFlatEnvCfg"]
    VelFlat --> TrackJump["track_jump<br/>Event-based rewards"]
    VelFlat --> TrackZ["track_z<br/>Height tracking"]
    VelFlat --> TrackRP["track_rp<br/>Roll-pitch tracking"]
    VelFlat --> TrackYK["track_yk<br/>Yaw tracking"]
    
    VelRough --> StandDriveRough["stand_drive<br/>FlamingoRoughEnvCfg"]
    
    PosTasks --> PosRough["Rough Terrain"]
    PosRough --> StairClimb["stair<br/>FlamingoRoughEnvCfg"]
    
    VelFlat --> BaseVelFlat["LocomotionVelocityFlatEnvCfg"]
    VelRough --> BaseVelRough["LocomotionVelocityRoughEnvCfg"]
    PosRough --> BasePosRough["LocomotionPositionRoughEnvCfg"]
```

**Task Categories:**

| Category | Primary Objective | Terrain Types | Command Type |
|----------|------------------|---------------|--------------|
| Velocity Tracking | Track commanded velocities (linear xy, angular z) | Flat, Rough | `UniformVelocityCommand` |
| Position Reaching | Navigate to goal positions | Rough, Stairs | `TerrainBasedPose2dCommand` |
| Specialized Behaviors | Event-based skills (jumping, orientation control) | Flat | `EventCommand`, `UniformPositionCommand` |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:129](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:204](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:146](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:161]()

## Environment Configuration System

Each locomotion task is built using a hierarchical configuration system that defines the robot, scene, observations, actions, rewards, and termination conditions.

**Configuration Hierarchy**
```mermaid
graph TD
    subgraph "Task Configuration Classes"
        FlatCfg["FlamingoFlatEnvCfg"]
        RoughCfg["FlamingoRoughEnvCfg"]
    end
    
    subgraph "Component Configurations"
        RewardsCfg["FlamingoRewardsCfg"]
        CurrCfg["FlamingoCurriculumCfg"]
        RobotCfg["FLAMINGO_CFG"]
    end
    
    subgraph "MDP Components"
        ObsCfg["observations"]
        ActCfg["actions"]
        CmdCfg["commands.base_velocity"]
        TermCfg["terminations"]
        EventsCfg["events"]
    end
    
    subgraph "Scene Setup"
        SceneCfg["scene.robot"]
        PhysCfg["sim.physx"]
        TerrainCfg["scene.terrain"]
    end
    
    FlatCfg --> RewardsCfg
    FlatCfg --> CurrCfg
    RoughCfg --> RewardsCfg
    RoughCfg --> CurrCfg
    
    FlatCfg --> ObsCfg
    FlatCfg --> ActCfg
    FlatCfg --> CmdCfg
    FlatCfg --> TermCfg
    FlatCfg --> EventsCfg
    
    FlatCfg --> SceneCfg
    RoughCfg --> SceneCfg
    SceneCfg --> RobotCfg
    
    style RewardsCfg fill:#fff3e0
    style EventsCfg fill:#e8f5e8
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:129-141](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:114-124]()

## Velocity Tracking Tasks

### Stand and Drive

The fundamental locomotion tasks that teach the robot to maintain upright posture and track velocity commands.

**Configuration Comparison**

| Aspect | Flat Environment | Rough Environment |
|--------|------------------|-------------------|
| Class | `FlamingoFlatEnvCfg` | `FlamingoRoughEnvCfg` |
| Base Class | `LocomotionVelocityFlatEnvCfg` | `LocomotionVelocityRoughEnvCfg` |
| Target Height | 0.4535m (fixed) | 0.40288m (adaptive) |
| Height Sensor | None | `height_scanner` (GridPattern) |
| Command Range (lin_vel_x) | (-1.5, 1.5) m/s | (-0.75, 0.75) m/s |
| Command Range (lin_vel_y) | (0.0, 0.0) m/s | (-0.75, 0.75) m/s |
| Command Range (ang_vel_z) | (-2.5, 2.5) rad/s | (-2.0, 2.0) rad/s |
| Terrain Type | `plane` | `generator` (procedural) |
| Termination Bodies | base, hip, shoulder, leg | base, hip, shoulder |

**Key Reward Terms:**

```mermaid
graph LR
    Tracking["Tracking Rewards"]
    Stability["Stability Rewards"]
    Efficiency["Efficiency Rewards"]
    
    Tracking --> TrackLinVel["track_lin_vel_xy_exp<br/>weight: 2.0 / 4.0"]
    Tracking --> TrackAngVel["track_ang_vel_z_exp<br/>weight: 1.0 / 2.0"]
    
    Stability --> BaseHeight["base_height_adaptive_l2<br/>weight: -25.0 / -50.0"]
    Stability --> FlatOrient["flat_orientation_l2<br/>weight: -5.0"]
    Stability --> JointDev["joint_deviation_hip<br/>weight: -1.0 / -0.1"]
    
    Efficiency --> DofTorques["dof_torques_l2<br/>weight: -5.0e-5 / -5.0e-6"]
    Efficiency --> ActionRate["action_rate_l2<br/>weight: -0.01"]
    Efficiency --> DofAcc["dof_acc_l2<br/>weight: -2.5e-7"]
```

**Flat-Specific Features:**
- No height scanning sensors required
- Simplified observation space (no terrain information)
- Higher velocity command ranges for faster locomotion
- Stricter termination conditions (more body parts checked)

**Rough-Specific Features:**
- `feet_air_time_positive_biped` reward (weight: 2.5) for bipedal gait [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:53-61]()
- `same_foot_x_position` penalty (weight: -50.0) to discourage asymmetric stance [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:130-134]()
- Separate torque penalties for joints vs. wheels [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:195-198]()
- Adaptive base height with terrain sensing [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:186-194]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:112-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:38-201]()

### Track Jump

Event-based task where the robot learns to jump in response to temporal commands.

**Event Command Structure:**
- Command class: `EventCommandCfg` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:23-29]()
- Resampling time: (3.0, 5.0) seconds
- Standing ratio: 10% of environments
- Event duration: 1.2 seconds
- Debug visualization enabled

**Jump-Specific Rewards:**

```mermaid
graph TD
    EventRewards["Event-Based Rewards"]
    
    EventRewards --> LinVelZ["lin_vel_z_event<br/>weight: 2.5<br/>mdp_jump.lin_vel_z_event"]
    EventRewards --> PushGround["push_ground_event<br/>weight: 0.05<br/>mdp_jump.reward_push_ground_event"]
    EventRewards --> WheelZero["wheel_action_zero_event<br/>weight: -0.01<br/>mdp_jump.wheel_action_zero_event"]
    
    LinVelZ --> EventTime["Monitors event_time_range<br/>(0.3, 0.8)"]
    LinVelZ --> UpVel["max_up_vel: 4.0<br/>up_vel_coef: 20.0"]
    
    PushGround --> ContactCheck["Checks wheel_link contact<br/>during event window"]
```

The `lin_vel_z_event` reward encourages upward velocity during the event window using a temperature-scaled reward:
- Event time range: (0.3, 0.8) seconds into the event [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:54-64]()
- Maximum upward velocity target: 4.0 m/s
- Temperature parameter: 2.0 for reward shaping

The `push_ground_event` reward encourages ground contact force during takeoff:
- Monitors `.*_wheel_link` contact forces [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:66-75]()
- Applied during event time range (0.3, 0.8)

**Adapted Base Rewards:**
- `base_height_adaptive_l2_event`: Adaptive height target that considers event state [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:130-138]()
- Higher penalties for orientation deviation (weight: -30.0 vs -5.0) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:128]()
- Increased torque penalties (weight: -5.0e-6 vs -5.0e-5) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:140]()

**Curriculum Learning:**
The task includes velocity range curriculum to progressively increase difficulty:
- Initial range: defined by base config
- Target range: `lin_vel_x: (-1.5, 1.5)`, `ang_vel_z: (-5.0, 5.0)` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:34-41]()
- Steps: 50,000 iterations

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-143]()

### Height and Orientation Tracking

**Track Z Position (track_z):**

Task where the robot tracks commanded height while maintaining velocity tracking.

- Base class: `LocomotionVelocityFlatEnvCfg` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:117]()
- Height command range: `pos_z: (0.19972, 0.36288)` meters [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:192]()

**Height Tracking Rewards:**
- `track_base_height`: Coarse tracking with `temperature: 8.0`, weight: 2.5 [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:94-101]()
- `track_base_height_fine_grained`: Fine tracking with `temperature: 32.0`, weight: 1.25 [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:102-109]()
- Uses exponential kernel: `torch.exp(-temperature * pos_z_error)` via `mdp.track_pos_z_exp`

The dual reward structure enables both coarse and fine-grained height control, with the coarse reward providing broader attraction and fine-grained reward for precision.

**Reduced Tracking Weights:**
Compared to stand_drive, velocity tracking rewards are reduced to balance with height tracking:
- `track_lin_vel_xy_exp`: weight 1.0 (vs 2.0 in stand_drive) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:36-38]()
- `track_ang_vel_z_exp`: weight 0.75 (vs 1.0 in stand_drive) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:39-41]()

**Track Roll-Pitch (track_rp):**

While not present in the provided files, this task variant is referenced in the task hierarchy. It would extend velocity tracking with roll and pitch orientation commands using `UniformPositionCommand` for the `roll_pitch` command group, with rewards based on `mdp.track_base_roll_pitch_exp`.

**Track Yaw-Kappa (track_yk):**

Similarly referenced but not detailed in provided files. This would focus on yaw orientation control in addition to velocity tracking.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:34-113]()

## Position Reaching Tasks

### Stair Climbing

Goal-oriented navigation task on stair terrains where the robot must reach target positions.

**Task Configuration:**

```mermaid
graph TD
    PosTask["FlamingoRoughEnvCfg<br/>Position Stair Task"]
    
    PosTask --> BaseConfig["LocomotionPositionRoughEnvCfg"]
    PosTask --> Terrain["ROUGH_TERRAINS_CFG<br/>Pyramid Stairs"]
    PosTask --> Command["TerrainBasedPose2dCommand"]
    PosTask --> Rewards["Position Tracking Rewards"]
    
    Terrain --> StairParams["HfPyramidStairsTerrainCfg<br/>inverted: True<br/>step_height: 0.01-0.18<br/>step_width: 0.4"]
    
    Command --> GoalGen["Goal generation on terrain<br/>resampling: 10-20s"]
    Command --> FlatPatch["FlatPatchSampling<br/>root_spawn + target"]
    
    Rewards --> TrackPos["track_pos_xy_exp<br/>weight: 3.0 + 1.5"]
    Rewards --> FaceTarget["face_target_alignment<br/>weight: 0.5"]
    Rewards --> SmoothAng["reward_smoothing_ang_vel_z_exp<br/>weight: 1.5"]
```

**Terrain Configuration:**
The stair terrain uses inverted pyramid stairs for difficulty progression:
- Terrain size: (10.0, 10.0) meters [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:16]()
- Step height range: (0.01, 0.18) meters [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:30]()
- Step width: 0.4 meters [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:31]()
- Platform width: 2.5 meters between stairs [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:32]()
- Flat patches for spawn and target locations [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:34-51]()

**Position Tracking Rewards:**

| Reward Term | Function | Weight | Purpose |
|-------------|----------|--------|---------|
| `position_tracking` | `mdp.track_pos_xy_exp` | 3.0 | Coarse position tracking (temp: 4.0) |
| `position_tracking_fine_grained` | `mdp.track_pos_xy_exp` | 1.5 | Fine position tracking (temp: 2.0) |
| `reward_align_target` | `mdp.face_target_alignment` | 0.5 | Face towards goal |
| `reward_smoothing_ang_vel_z_exp` | `mdp.reward_smoothing_ang_vel_z_exp` | 1.5 | Smooth yaw rotation |

The position tracking uses exponential kernel with distance-based reward: `torch.exp(-temperature * distance)` where distance is computed in the body frame [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:28-36]().

**Navigation Strategy:**
The task encourages efficient navigation through:
- `face_target_alignment`: Uses `torch.atan2` to compute desired heading and rewards alignment with `torch.cos(heading_error)` [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:124-140]()
- `reward_smoothing_ang_vel_z_exp`: Penalizes excessive rotation by comparing actual vs. desired angular velocity based on heading error [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:48-72]()

**Observation Space for Position Tasks:**

Position tasks use a different observation structure than velocity tasks:
- **StackPolicy**: `joint_pos`, `joint_vel`, `base_ang_vel`, `projected_gravity`, `actions`, `base_lin_vel_xyz` (6+8+3+3+2+3=25 dims) [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:199-224]()
- **NoneStackPolicy**: `pose_commands` (4D: xy position + heading), `height_scan` [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:227-241]()
- **Critic groups**: Add privileged information like `contact_forces`, `feet_air_time` [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:173-196]()

**Command Generation:**
The `TerrainBasedPose2dCommand` generates goals on flat patches of the terrain:
- Command type: `pose_command` with 4D output (x, y, z, heading) [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:105-111]()
- Resampling time: (10.0, 20.0) seconds [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:208]()
- Simple heading mode enabled [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:107]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-158](), [lab/flamingo/tasks/manager_based/locomotion/position/terrain_config/stair_config.py:13-54](), [lab/flamingo/tasks/manager_based/locomotion/position/mdp/rewards.py:28-46]()

## Common Reward Components

All locomotion tasks share a set of common reward components with task-specific variations.

**Reward Architecture**

```mermaid
graph TD
    RewardSystem["Task Reward System"]
    
    RewardSystem --> TaskSpecific["Task-Specific Rewards"]
    RewardSystem --> Stability["Stability Rewards"]
    RewardSystem --> Efficiency["Efficiency Rewards"]
    RewardSystem --> Safety["Safety Penalties"]
    
    TaskSpecific --> VelTrack["Velocity Tracking<br/>track_lin_vel_xy_exp<br/>track_ang_vel_z_exp"]
    TaskSpecific --> PosTrack["Position Tracking<br/>track_pos_xy_exp"]
    TaskSpecific --> EventBased["Event-Based<br/>lin_vel_z_event<br/>push_ground_event"]
    
    Stability --> Orient["flat_orientation_l2<br/>flat_euler_angle_l2"]
    Stability --> Height["base_height_adaptive_l2<br/>track_pos_z_exp"]
    Stability --> VelPenalties["lin_vel_z_l2<br/>ang_vel_xy_l2"]
    
    Efficiency --> Torques["joint_torques_l2<br/>wheel_torques_l2"]
    Efficiency --> Actions["action_rate_l2<br/>dof_acc_l2"]
    
    Safety --> Contacts["undesired_contacts<br/>base_contact termination"]
    Safety --> Limits["joint_pos_limits<br/>applied_torque_limits"]
```

**Core Reward Functions:**

| Function Name | Purpose | Typical Weight | Parameters |
|---------------|---------|----------------|------------|
| `track_lin_vel_xy_link_exp` | Exponential velocity tracking | 1.0 - 4.0 | `std` (0.5), `command_name` |
| `track_ang_vel_z_link_exp` | Exponential angular tracking | 0.5 - 2.0 | `std` (0.5), `command_name` |
| `track_pos_xy_exp` | Exponential position tracking | 3.0 | `temperature`, `scaler` |
| `base_height_adaptive_l2` | Height maintenance | -25.0 to -50.0 | `target_height`, `sensor_cfg` |
| `flat_orientation_l2` | Upright orientation penalty | -5.0 | Projects gravity vector |
| `joint_torques_l2` | Torque regularization | -5.0e-5 to -5.0e-8 | `asset_cfg` for joint selection |
| `action_rate_l2` | Action smoothness | -0.01 | Penalizes action changes |
| `undesired_contacts` | Body contact penalty | -0.5 to -1.0 | `sensor_cfg`, `threshold` |

**Reward Scaling by Task Type:**

The same reward function may use different weights depending on task requirements:
- Stand-drive (flat): Higher velocity tracking weights (2.0/1.0) for aggressive tracking
- Stand-drive (rough): Balanced weights (4.0/2.0) with additional gait rewards
- Track-jump: Moderate velocity weights (2.0/1.0) with event-based rewards dominant
- Track-z: Reduced velocity weights (1.0/0.75) to prioritize height tracking
- Position-reaching: Position tracking dominant (3.0+1.5) with navigation rewards

**Adaptive Reward Functions:**

Some rewards adapt based on context:
- `base_height_adaptive_l2`: Can use terrain height sensors to adjust target [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:186-194]()
- `base_height_adaptive_l2_event`: Modifies target height during event phases [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:130-138]()
- `feet_air_time_positive_biped`: Rewards alternating single stance for bipedal gait [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:53-61]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:34-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:38-201](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:38-158]()

## Task-Specific Observation Configurations

Different tasks configure their observation spaces by selectively enabling/disabling observation terms.

**Velocity Task Observations:**

For flat stand-drive, many observations are disabled to simplify the policy:
```
none_stack_policy disabled:
  - height_scan (no terrain)
  - base_lin_vel (estimate from actions)
  - base_pos_z (constant terrain)
  - current_reward
  - is_contact
  - lift_mask (no obstacles)
  - roll_pitch_commands
  - event_commands
```
[lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:163-178]()

For rough stand-drive, height scanning is enabled:
```
none_stack_policy disabled:
  - base_lin_vel (estimate)
  - base_pos_z (use height_scan instead)
  - current_reward
  - is_contact
  - lift_mask
  - roll_pitch_commands
  - event_commands
```
[lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:228-242]()

For track-jump, event commands are enabled:
```
none_stack_policy enabled:
  - velocity_commands
  - event_commands (FlamingocommandsCfg)
```
[lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29]()

**Position Task Observations:**

Position tasks have a different structure focused on goal reaching:
```
StackPolicy: joint_pos, joint_vel, base_ang_vel, 
             projected_gravity, actions, base_lin_vel_xyz

NoneStackPolicy: pose_commands, height_scan

StackCritic: Same as StackPolicy

NoneStackCritic: pose_commands, height_scan, 
                 contact_forces, feet_air_time
```
[lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:144-248]()

**Command Range Comparison:**

| Task Type | lin_vel_x | lin_vel_y | ang_vel_z | pos_z / goal |
|-----------|-----------|-----------|-----------|--------------|
| Stand-drive (flat) | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.0, 0.0) |
| Stand-drive (rough) | (-0.75, 0.75) | (-0.75, 0.75) | (-2.0, 2.0) | (0.0, 0.0) |
| Track-jump (flat) | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.0, 0.0) |
| Track-z (flat) | (-1.5, 1.5) | (0.0, 0.0) | (-2.5, 2.5) | (0.20, 0.36) |
| Stair (position) | N/A | N/A | N/A | (pose-based) |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:163-178](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:228-242](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:144-248]()

## Domain Randomization Across Tasks

All tasks share a common event system for domain randomization with task-specific parameter variations.

**Startup Events (Applied Once Per Environment):**

```mermaid
graph LR
    Startup["Startup Events"]
    
    Startup --> PhysMat["physics_material<br/>mdp.randomize_rigid_body_material"]
    Startup --> ActGains["randomize_actuator_gains<br/>mdp.randomize_actuator_gains"]
    Startup --> COM["randomize_com_positions<br/>mdp.randomize_com_positions"]
    Startup --> Mass["add_base_mass<br/>mdp.randomize_rigid_body_mass"]
    
    PhysMat --> Friction["static: (0.3-1.0)<br/>dynamic: (0.3-0.8)"]
    ActGains --> StiffDamp["stiffness: (0.7-1.3)<br/>damping: (0.7-1.3)"]
    COM --> COMOffset["base_link COM<br/>(-0.05, -0.02)"]
    Mass --> MassRange["(-0.75, 3.0) kg"]
```

**Reset Events (Applied Per Episode):**

| Event | Function | Purpose | Parameter Range |
|-------|----------|---------|-----------------|
| `reset_base` | `mdp.reset_root_state_uniform` | Initial pose/velocity | pose: ±0.5m, yaw: ±π; vel: varies by task |
| `reset_robot_joints` | `mdp.reset_joints_by_offset` | Joint initialization | position: (-0.1, 0.1) rad |

**Interval Events (Applied Periodically During Episode):**

| Task Type | Push Interval | Push Velocity Range | Purpose |
|-----------|---------------|---------------------|---------|
| Flat stand-drive | (13.0, 15.0) s | x,y,z: (-1.0, 1.0) m/s | Disturbance robustness |
| Rough stand-drive | (10.0, 15.0) s | x,y,z: (-1.0, 1.0) m/s | Terrain disturbances |
| Track-jump | (13.0, 15.0) s | x,y: (-1.5, 1.5), z: (-1.0, 0.5) m/s | Jump robustness |
| Position-stair | (10.0, 15.0) s | x,y,z: (1.0, 2.0) m/s | Navigation robustness |

**Task-Specific Variations:**

Stand-drive (flat):
- Mass range: (-0.75, 3.0) kg [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:189]()
- Base reset velocity: roll/pitch: (-0.25, 0.25) rad/s [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:202-203]()

Track-jump:
- Mass range: (-0.75, 1.5) kg (reduced for jumping) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:196]()
- Asymmetric push: stronger downward (z: -1.0 to 0.5) [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:192]()

Position-stair:
- Higher push forces: x,y,z: (1.0, 2.0) m/s [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/stair/stair_env_cfg.py:186]()
- COM offset for navigation: (-0.05, -0.02) [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:308]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:180-205](), [lab/flamingo/tasks/manager_based/locomotion/position/flamingo_env/rough_env/position_rough_env_cfg.py:251-365]()

## Play Configuration Variants

Each task includes a `_PLAY` variant optimized for evaluation and visualization:

**Play Configuration Differences:**
- Extended episode length: `20.0` seconds [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:208]()
- Disabled observation corruption: `enable_corruption = False` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:216-217]()
- Reduced randomization: Smaller position ranges and disabled push events
- Visualization enabled: `debug_vis = True` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:210]()

For rough terrain play configurations, additional optimizations include:
- Reduced scene size: `num_envs = 100`, `env_spacing = 2.5` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:189-190]()
- Simplified terrain: `num_rows = 5`, `num_cols = 5` [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:195-196]()

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:203-262](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:183-248]()

---

