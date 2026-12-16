<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 8 Configuration Reference · fetched 2026-12-07 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/base/legged_robot_ee.py](legged_gym/envs/base/legged_robot_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee.py](legged_gym/envs/go2/go2_ee/go2_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee_config.py](legged_gym/envs/go2/go2_ee/go2_ee_config.py)
- [legged_gym/envs/tron1_pf/tron1_pf_config.py](legged_gym/envs/tron1_pf/tron1_pf_config.py)
- [legged_gym/envs/tron1_sf/tron1_sf_config.py](legged_gym/envs/tron1_sf/tron1_sf_config.py)

</details>



This page is the top-level reference for `LeggedRobotCfg` and `LeggedRobotCfgPPO` — the two base configuration classes that all environments and training setups in LeggedGym-Ex inherit from. It describes every parameter group, its default values, what it controls at runtime, and typical usage ranges.

For how these configs are passed through the system at startup, see [Architecture (2)](#2) and [Training and Inference (6)](#6). Per-environment overrides are documented in [Environments (4)](#4). The sub-pages [Environment Configuration (7.1)](#7.1) and [PPO Configuration (7.2)](#7.2) provide additional context on each class.

---

## Config Class Hierarchy

Both base classes extend `BaseConfig`. Concrete environment configs subclass them and override only the nested groups they need.

**Config Inheritance Chain**

```mermaid
graph TD
    BaseConfig["BaseConfig"]
    LeggedRobotCfg["LeggedRobotCfg\n(legged_robot_config.py)"]
    LeggedRobotCfgPPO["LeggedRobotCfgPPO\n(legged_robot_config.py)"]
    GO2Cfg["GO2Cfg\n(go2_config.py)"]
    GO2CfgPPO["GO2CfgPPO\n(go2_config.py)"]
    LeggedRobotTSCfg["LeggedRobotTSCfg\n(legged_robot_ts_config.py)"]
    LeggedRobotTSCfgPPO["LeggedRobotTSCfgPPO\n(legged_robot_ts_config.py)"]
    Go2TSCfg["Go2TSCfg\n(go2_ts_config.py)"]
    Go2TSCfgPPO["Go2TSCfgPPO\n(go2_ts_config.py)"]

    BaseConfig --> LeggedRobotCfg
    BaseConfig --> LeggedRobotCfgPPO
    LeggedRobotCfg --> GO2Cfg
    LeggedRobotCfgPPO --> GO2CfgPPO
    LeggedRobotCfg --> LeggedRobotTSCfg
    LeggedRobotCfgPPO --> LeggedRobotTSCfgPPO
    LeggedRobotTSCfg --> Go2TSCfg
    LeggedRobotTSCfgPPO --> Go2TSCfgPPO
```

Sources: [legged_gym/envs/base/legged_robot_config.py:1-3](), [legged_gym/envs/go2/go2_config.py:1-5](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:1-5]()

---

## LeggedRobotCfg

Defined in [legged_gym/envs/base/legged_robot_config.py:3-272]().

**Nested Class Map of LeggedRobotCfg**

```mermaid
graph TD
    LRC["LeggedRobotCfg"]

    env_node["env"]
    terrain_node["terrain"]
    init_state_node["init_state"]
    control_node["control"]
    asset_node["asset"]
    rewards_node["rewards"]
    scales_node["rewards.scales"]
    commands_node["commands"]
    ranges_node["commands.ranges"]
    dr_node["domain_rand"]
    norm_node["normalization"]
    obs_scales_node["normalization.obs_scales"]
    noise_node["noise"]
    noise_scales_node["noise.noise_scales"]
    constraints_node["constraints"]
    limits_node["constraints.limits"]
    viewer_node["viewer"]
    sensor_node["sensor"]
    depth_cam_node["sensor.depth_camera_config"]
    sim_node["sim"]
    physx_node["sim.physx"]

    LRC --> env_node
    LRC --> terrain_node
    LRC --> init_state_node
    LRC --> control_node
    LRC --> asset_node
    LRC --> rewards_node
    rewards_node --> scales_node
    LRC --> commands_node
    commands_node --> ranges_node
    LRC --> dr_node
    LRC --> norm_node
    norm_node --> obs_scales_node
    LRC --> noise_node
    noise_node --> noise_scales_node
    LRC --> constraints_node
    constraints_node --> limits_node
    LRC --> viewer_node
    LRC --> sensor_node
    sensor_node --> depth_cam_node
    LRC --> sim_node
    sim_node --> physx_node
```

Sources: [legged_gym/envs/base/legged_robot_config.py:3-272]()

---

### env

[legged_gym/envs/base/legged_robot_config.py:4-17]()

Controls the parallel simulation setup and per-episode behavior.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `num_envs` | int | `4096` | Number of parallel environments |
| `num_observations` | int | `48` | Size of the actor observation vector |
| `num_privileged_obs` | int\|None | `None` | Size of the privileged (critic) observation vector. `None` disables asymmetric training |
| `num_actions` | int | `12` | Size of the action vector |
| `send_timeouts` | bool | `True` | Include `extras["time_outs"]` timeout mask in the step output |
| `episode_length_s` | float | `20` | Maximum episode duration [s] |
| `env_spacing` | float | `1.0` | XY spacing between environments on a flat plane [m] |
| `fail_to_terminal_time_s` | float | `0.1` | Seconds a robot may stay in a failure state before the episode resets |
| `debug` | bool | `False` | Enable debug drawings in the simulator |
| `debug_draw_height_points_around_base` | bool | `False` | Draw height sampling grid around the base |
| `debug_draw_height_points_around_feet` | bool | `False` | Draw 9-point height sampling grid around each foot |
| `debug_draw_terrain_height_points` | bool | `False` | Draw all terrain height measurement points |

`fail_to_terminal_time_s` is divided by `self.dt` in `_parse_cfg` and stored as a step count. A robot must accumulate that many consecutive failure steps before the episode ends. See [legged_gym/envs/base/legged_robot.py:87-92]().

Sources: [legged_gym/envs/base/legged_robot_config.py:4-17](), [legged_gym/envs/base/legged_robot.py:87-92]()

---

### terrain

[legged_gym/envs/base/legged_robot_config.py:19-56]()

Selects and configures the terrain backend and height-sampling grid. For terrain generation internals see [Terrain Generation (8.1)](#8.1).

| Parameter | Type | Default | Description |
|---|---|---|---|
| `mesh_type` | str | `'plane'` | `'plane'`, `'heightfield'`, or `'trimesh'` |
| `plane_length` | float | `200.0` | Side length of the flat plane [m] |
| `horizontal_scale` | float | `0.1` | Grid resolution of the heightfield [m/sample] |
| `vertical_scale` | float | `0.005` | Height resolution of the heightfield [m/quantization unit] |
| `border_size` | float | `5` | Width of the border surrounding the terrain [m] |
| `border_height` | float | `1.0` | Height of the terrain border [m] |
| `curriculum` | bool | `False` | Enable game-inspired difficulty curriculum. Requires `heightfield` or `trimesh` |
| `static_friction` | float | `1.0` | Static friction coefficient of the ground surface |
| `dynamic_friction` | float | `1.0` | Dynamic friction coefficient of the ground surface |
| `restitution` | float | `0.0` | Coefficient of restitution (bounciness) |
| `obtain_terrain_info_around_feet` | bool | `False` | Sample terrain heights around each foot |
| `measure_heights` | bool | `False` | Append terrain height measurements to the observation |
| `measured_points_x` | list | 17 values, −0.8 to 0.8 | X offsets of height-sampling grid relative to base [m] |
| `measured_points_y` | list | 11 values, −0.5 to 0.5 | Y offsets of height-sampling grid relative to base [m] |
| `selected` | bool | `False` | Force a single terrain type instead of proportional mix |
| `terrain_kwargs` | dict\|None | `None` | Arguments forwarded to the selected terrain generator |
| `max_init_terrain_level` | int | `1` | Maximum starting difficulty level for curriculum |
| `terrain_length` | float | `6.0` | Sub-terrain length [m] (X direction) |
| `terrain_width` | float | `6.0` | Sub-terrain width [m] (Y direction) |
| `platform_size` | float | `3.0` | Flat platform at the center of each sub-terrain [m] |
| `num_rows` | int | `4` | Number of terrain difficulty rows |
| `num_cols` | int | `4` | Number of terrain type columns |
| `num_subterrains` | int | `num_rows × num_cols` | Total sub-terrain tile count |
| `terrain_proportions` | list | `[0.1, 0.1, 0.35, 0.25, 0.2]` | Fraction of smooth slope, rough slope, stairs up, stairs down, discrete obstacles |
| `slope_treshold` | float | `0.75` | Slopes steeper than this are replaced by vertical walls (trimesh only) |

When `curriculum=True`, environments that travel far enough advance to harder rows; those that fail to reach half the commanded distance regress. This is implemented in `_update_terrain_curriculum` [legged_gym/envs/base/legged_robot.py:254-272]().

Sources: [legged_gym/envs/base/legged_robot_config.py:19-56](), [legged_gym/envs/base/legged_robot.py:106-111](), [legged_gym/envs/base/legged_robot.py:254-272]()

---

### init_state

[legged_gym/envs/base/legged_robot_config.py:57-70]()

Defines the robot's initial pose, velocity, and per-joint resting angles.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `pos` | list\[3\] | `[0.0, 0.0, 1.0]` | Initial position [x, y, z] in world frame [m] |
| `rot` | list\[4\] | `[0.0, 0.0, 0.0, 1.0]` | Initial orientation quaternion [x, y, z, w] |
| `lin_vel` | list\[3\] | `[0.0, 0.0, 0.0]` | Initial linear velocity [m/s] |
| `ang_vel` | list\[3\] | `[0.0, 0.0, 0.0]` | Initial angular velocity [rad/s] |
| `roll_random_scale` | float | `0.0` | Random roll perturbation scale at reset [rad] |
| `pitch_random_scale` | float | `0.0` | Random pitch perturbation scale at reset [rad] |
| `yaw_random_scale` | float | `0.0` | Random yaw perturbation scale at reset [rad] |
| `default_joint_angles` | dict | `{"joint_a": 0., "joint_b": 0.}` | Per-joint resting angle targets [rad]; used when `action == 0` |

The quaternion convention is `[x, y, z, w]` (Isaac Gym format). Backends that require a different convention (e.g., Genesis uses `wxyz`) convert internally.

Sources: [legged_gym/envs/base/legged_robot_config.py:57-70]()

---

### control

[legged_gym/envs/base/legged_robot_config.py:72-81]()

Defines how raw policy action values are converted to joint torques.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `control_type` | str | `'P'` | `'P'` = position PD, `'V'` = velocity, `'T'` = direct torque |
| `stiffness` | dict | `{'joint_a': 10.0, 'joint_b': 15.0}` | Per-joint proportional gain Kp [N·m/rad] |
| `damping` | dict | `{'joint_a': 1.0, 'joint_b': 1.5}` | Per-joint derivative gain Kd [N·m·s/rad] |
| `action_scale` | float | `0.5` | Multiplier on policy output before adding to default joint angle |
| `decimation` | int | `4` | Physics steps per policy step |

**Target angle formula**: `target = action_scale × action + default_joint_angle`

The effective control timestep used throughout the environment is `self.dt = cfg.sim.dt × cfg.control.decimation` [legged_gym/envs/base/legged_robot.py:437](). The `control.dt = 0.02` field in the config class is informational only and is not read by any runtime code.

Sources: [legged_gym/envs/base/legged_robot_config.py:72-81](), [legged_gym/envs/base/legged_robot.py:437]()

---

### asset

[legged_gym/envs/base/legged_robot_config.py:83-113]()

Configures the URDF asset path, joint ordering, contact filtering, and simulator-specific physics properties.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `name` | str\|None | `None` | Human-readable robot name |
| `file` | str | `""` | URDF file path relative to `LEGGED_GYM_ROOT_DIR` |
| `foot_name` | str | `""` | Substring identifying foot links in the URDF |
| `penalize_contacts_on` | list | `[]` | Link name substrings whose contacts trigger `_reward_collision` |
| `terminate_after_contacts_on` | list | `[]` | Link name substrings whose contacts terminate the episode |
| `fix_base_link` | bool | `False` | Fix root link to the world (useful for arm robots) |
| `obtain_link_contact_states` | bool | `False` | Track per-link binary contact states (used by privilege observations) |
| `contact_state_link_names` | list | `["thigh", "calf", "foot"]` | Substrings of links to monitor for contact states |
| `base_link_name` | str | `""` | Full name of the base/root link |
| `self_collisions` | int | `0` | `0` = enable self-collision, `1` = disable (bitwise filter) |
| `dof_names` | list | `["joint_a", "joint_b"]` | Ordered joint names; defines the action/observation DOF sequence |
| `links_to_keep` | list | `[]` | Links exempted from fixed-joint merging (Genesis only) |
| `dof_vel_limits` | list | `[]` | Per-joint velocity limits [rad/s] (Genesis only) |
| `disable_gravity` | bool | `False` | Disable gravity on the robot (IsaacGym/IsaacLab only) |
| `collapse_fixed_joints` | bool | `True` | Merge bodies connected by fixed joints (IsaacGym/IsaacLab) |
| `default_dof_drive_mode` | int | `3` | Isaac Gym drive mode: `0`=none, `1`=pos, `2`=vel, `3`=effort |
| `replace_cylinder_with_capsule` | bool | `False` | Replace cylinder collision shapes with capsules |
| `flip_visual_attachments` | bool | `False` | Flip OBJ meshes from y-up to z-up |
| `density` | float | `0.001` | Default link density |
| `angular_damping` | float | `0.0` | Joint angular damping |
| `linear_damping` | float | `0.0` | Joint linear damping |
| `max_angular_velocity` | float | `1000.0` | Maximum angular velocity [rad/s] |
| `max_linear_velocity` | float | `1000.0` | Maximum linear velocity [m/s] |
| `armature` | float | `0.0` | Joint armature inertia |
| `thickness` | float | `0.01` | Contact shape thickness [m] |

`dof_names` determines the index ordering used throughout the environment buffers (`dof_pos`, `dof_vel`, `actions`). It must match the order you want to expose to the policy.

Sources: [legged_gym/envs/base/legged_robot_config.py:83-113]()

---

### rewards

[legged_gym/envs/base/legged_robot_config.py:114-143]()

Controls reward shaping behavior and numerical parameters used by individual reward functions.

#### rewards.scales

[legged_gym/envs/base/legged_robot_config.py:115-131]()

Each key in `rewards.scales` maps to a method `_reward_<key>` in `LeggedRobot`. A value of `0` disables that function entirely. Non-zero scales are **multiplied by `dt`** during `_prepare_reward_function`, making them effectively "per second" quantities.

The base class only includes a subset of available reward functions. Any `_reward_<name>` method can be activated in a subclass by setting its key to a non-zero value.

| Key | Base Default | Function | Typical Sign |
|---|---|---|---|
| `termination` | `0.0` | `_reward_termination` | negative |
| `tracking_lin_vel` | `0` | `_reward_tracking_lin_vel` | positive |
| `tracking_ang_vel` | `0` | `_reward_tracking_ang_vel` | positive |
| `lin_vel_z` | `0` | `_reward_lin_vel_z` | negative |
| `ang_vel_xy` | `0` | `_reward_ang_vel_xy` | negative |
| `orientation` | `0.0` | `_reward_orientation` | negative |
| `torques` | `0` | `_reward_torques` | negative |
| `dof_vel` | `0.0` | `_reward_dof_vel` | negative |
| `dof_acc` | `0` | `_reward_dof_acc` | negative |
| `base_height` | `0.0` | `_reward_base_height` | negative |
| `feet_air_time` | `0` | `_reward_feet_air_time` | positive |
| `collision` | `0` | `_reward_collision` | negative |
| `action_rate` | `0` | `_reward_action_rate` | negative |
| `dof_pos_stand_still` | `0.0` | `_reward_dof_pos_stand_still` | negative |

Additional reward functions defined in `LeggedRobot` that are not in the base `scales` but can be enabled in subclasses:

| Key | Function | Description |
|---|---|---|
| `dof_power` | `_reward_dof_power` | Penalize total power consumption |
| `action_smoothness` | `_reward_action_smoothness` | Second-order action smoothness |
| `dof_pos_limits` | `_reward_dof_pos_limits` | Penalize DOF positions near limits |
| `torque_limits` | `_reward_torque_limits` | Penalize torques near limits |
| `dof_vel_stand_still` | `_reward_dof_vel_stand_still` | Penalize motion at zero command |
| `feet_contact_stand_still` | `_reward_feet_contact_stand_still` | Reward all feet contact at zero command |
| `dof_close_to_default` | `_reward_dof_close_to_default` | Penalize deviation from default pose |
| `foot_clearance` | `_reward_foot_clearance` | Reward foot swing height tracking |
| `foot_landing_vel` | `_reward_foot_landing_vel` | Penalize high downward velocity before landing |
| `keep_balance` | `_reward_keep_balance` | Constant positive reward for staying upright |
| `foot_acc` | `_reward_foot_acc` | Penalize foot acceleration |

#### rewards — other parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `only_positive_rewards` | bool | `True` | Clip total reward to `≥ 0` each step |
| `tracking_sigma` | float | `0.25` | Bandwidth of tracking rewards: `exp(−error² / sigma)` |
| `soft_dof_pos_limit` | float | `1.0` | Fraction of URDF position limits above which positions are penalized |
| `soft_dof_vel_limit` | float | `1.0` | Fraction of URDF velocity limits above which velocities are penalized |
| `soft_torque_limit` | float | `1.0` | Fraction of torque limits above which torques are penalized |
| `base_height_target` | float | `1.0` | Target base height above terrain for `_reward_base_height` [m] |
| `foot_clearance_target` | float | `0.04` | Desired foot clearance above ground during swing [m] |
| `foot_height_offset` | float | `0.0` | Height of foot coordinate origin above the ground contact point [m] |
| `foot_clearance_tracking_sigma` | float | `0.01` | Bandwidth for foot clearance reward |
| `max_projected_gravity` | float | `−0.1` | Maximum projected gravity in Z before termination trigger |

Sources: [legged_gym/envs/base/legged_robot_config.py:114-143](), [legged_gym/envs/base/legged_robot.py:150-168](), [legged_gym/envs/base/legged_robot.py:411-434](), [legged_gym/envs/base/legged_robot.py:458-608]()

---

### commands

[legged_gym/envs/base/legged_robot_config.py:144-155]()

Controls velocity command sampling, resampling timing, and the optional command curriculum.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `curriculum` | bool | `False` | Enable command range curriculum |
| `max_curriculum` | float | `1.0` | Maximum command magnitude when curriculum is active [m/s or rad/s] |
| `num_commands` | int | `4` | Number of command dimensions: `lin_vel_x`, `lin_vel_y`, `ang_vel_yaw`, `heading` |
| `resampling_time` | float | `10.0` | Time between random command resamples [s] |
| `heading_command` | bool | `True` | Derive yaw rate command from heading error instead of sampling it directly |
| `curriculum_threshold` | float | `0.8` | Minimum tracking reward fraction to widen the command range |

#### commands.ranges

| Parameter | Type | Default | Description |
|---|---|---|---|
| `lin_vel_x` | list\[2\] | `[-1.0, 1.0]` | Forward/backward velocity sampling range [m/s] |
| `lin_vel_y` | list\[2\] | `[-1.0, 1.0]` | Lateral velocity sampling range [m/s] |
| `ang_vel_yaw` | list\[2\] | `[-1, 1]` | Yaw rate sampling range [rad/s] (active when `heading_command=False`) |
| `heading` | list\[2\] | `[-3.14, 3.14]` | Target heading sampling range [rad] (active when `heading_command=True`) |

Commands with a combined XY + yaw norm below `0.2` are zeroed out (dead-zone filter in `_resample_commands` [legged_gym/envs/base/legged_robot.py:332-334]()). The curriculum widens `lin_vel_x` by ±0.5 per step up to `max_curriculum`.

Sources: [legged_gym/envs/base/legged_robot_config.py:144-155](), [legged_gym/envs/base/legged_robot.py:317-348]()

---

### domain_rand

[legged_gym/envs/base/legged_robot_config.py:157-188]()

Enables and configures domain randomization to improve sim-to-real transfer.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `randomize_friction` | bool | `True` | Randomize surface friction coefficient per env |
| `friction_range` | list\[2\] | `[0.5, 1.25]` | Uniform sampling range for friction |
| `randomize_base_mass` | bool | `True` | Randomize added mass on the base link |
| `added_mass_range` | list\[2\] | `[-1., 1.]` | Added mass range [kg] |
| `push_robots` | bool | `True` | Periodically apply velocity perturbations to the base |
| `push_interval_s` | float | `15` | Time between push events [s] |
| `max_push_vel_xy` | float | `1.0` | Maximum XY push velocity [m/s] |
| `randomize_com_displacement` | bool | `True` | Randomize center-of-mass position offset |
| `com_pos_x_range` | list\[2\] | `[-0.01, 0.01]` | COM X displacement range [m] |
| `com_pos_y_range` | list\[2\] | `[-0.01, 0.01]` | COM Y displacement range [m] |
| `com_pos_z_range` | list\[2\] | `[-0.01, 0.01]` | COM Z displacement range [m] |
| `randomize_ctrl_delay` | bool | `False` | Apply random action delay to simulate control latency |
| `ctrl_delay_step_range` | list\[2\] | `[0, 1]` | Delay range in simulation steps |
| `randomize_pd_gain` | bool | `False` | Randomize PD gains by a multiplicative scale factor |
| `kp_range` | list\[2\] | `[0.8, 1.2]` | Proportional gain scale range |
| `kd_range` | list\[2\] | `[0.8, 1.2]` | Derivative gain scale range |
| `randomize_joint_armature` | bool | `False` | Randomize joint armature inertia |
| `joint_armature_range` | list\[2\] | `[0.0, 0.05]` | Armature range [N·m·s²/rad] |
| `randomize_joint_friction` | bool | `False` | Randomize joint friction |
| `joint_friction_range` | list\[2\] | `[0.0, 0.1]` | Joint friction range |
| `randomize_joint_damping` | bool | `False` | Randomize joint damping |
| `joint_damping_range` | list\[2\] | `[0.0, 1.0]` | Joint damping range |

> **Genesis note**: `randomize_joint_armature`, `randomize_joint_friction`, and `randomize_joint_damping` require batching per-DOF data in Genesis, which significantly slows simulation. These are best used only with IsaacGym or IsaacLab backends.

`push_interval_s` is converted to steps via `push_interval = ceil(push_interval_s / dt)` in `_parse_cfg` [legged_gym/envs/base/legged_robot.py:455]().

Sources: [legged_gym/envs/base/legged_robot_config.py:157-188](), [legged_gym/envs/base/legged_robot.py:448-455]()

---

### normalization

[legged_gym/envs/base/legged_robot_config.py:190-198]()

Controls how observations and actions are scaled before being fed to the network.

#### normalization.obs_scales

Multipliers applied to each observation group when assembling `obs_buf`. They are read into `self.obs_scales` in `_parse_cfg` [legged_gym/envs/base/legged_robot.py:440]().

| Scale | Default | Applied to |
|---|---|---|
| `lin_vel` | `1.0` | Base linear velocity [m/s] |
| `ang_vel` | `0.25` | Base angular velocity [rad/s] |
| `dof_pos` | `1.0` | DOF position error from default [rad] |
| `dof_vel` | `0.05` | DOF velocity [rad/s] |
| `height_measurements` | `5.0` | Terrain height samples [m] |

#### Other normalization parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `clip_observations` | float | `100.0` | Clip `obs_buf` to `[−clip, +clip]` after assembly |
| `clip_actions` | float | `100.0` | Clip incoming policy actions to `[−clip, +clip]` before application |

Sources: [legged_gym/envs/base/legged_robot_config.py:190-198](), [legged_gym/envs/base/legged_robot.py:48-49](), [legged_gym/envs/base/legged_robot.py:233-235]()

---

### noise

[legged_gym/envs/base/legged_robot_config.py:200-209]()

Controls additive noise injected into the observation vector during training, simulating sensor imperfection.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `add_noise` | bool | `True` | Enable noise injection |
| `noise_level` | float | `1.0` | Global multiplier applied to all noise magnitudes |

#### noise.noise_scales

Per-observation-group noise magnitudes. The final noise on each element is:

`noise = uniform(−1, 1) × noise_scale × noise_level × obs_scale`

| Scale | Default | Observation group |
|---|---|---|
| `dof_pos` | `0.01` | DOF positions |
| `dof_vel` | `0.5` | DOF velocities |
| `lin_vel` | `0.1` | Base linear velocity |
| `ang_vel` | `0.2` | Base angular velocity |
| `gravity` | `0.05` | Projected gravity vector |
| `height_measurements` | `0.1` | Terrain height samples |

The per-observation noise vector is built once in `_get_noise_scale_vec` [legged_gym/envs/base/legged_robot.py:350-377]() and stored in `self.noise_scale_vec`.

Sources: [legged_gym/envs/base/legged_robot_config.py:200-209](), [legged_gym/envs/base/legged_robot.py:350-377]()

---

### constraints

[legged_gym/envs/base/legged_robot_config.py:211-214]()

Used by the CaT (Constraints as Terminations) algorithm family. The base class provides an empty nested `constraints.limits` class. Concrete CaT configs populate it with named threshold values. See [Go2CaT (4.2.6)](#4.2.6) for a concrete usage example.

---

### viewer

[legged_gym/envs/base/legged_robot_config.py:216-222]()

Camera position when running with a graphical viewer.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `ref_env` | int | `0` | Index of the environment the camera tracks |
| `pos` | list\[3\] | `[4.0, 4.0, 2.0]` | Camera offset from tracked robot [m] |
| `lookat` | list\[3\] | `[0., 0., 0.]` | Camera look-at offset from tracked robot [m] |
| `rendered_envs_idx` | list | `[0, 1, 2, 3, 4]` | Environment indices to render (Genesis only) |

`pos` and `lookat` are added to `simulator.base_pos[0]` each step inside `_pre_sim_step` [legged_gym/envs/base/legged_robot.py:248-250]().

Sources: [legged_gym/envs/base/legged_robot_config.py:216-222](), [legged_gym/envs/base/legged_robot.py:246-250]()

---

### sensor

[legged_gym/envs/base/legged_robot_config.py:223-244]()

Configures the optional depth camera system. For implementation details see [Depth Camera System (8.2)](#8.2).

| Parameter | Type | Default | Description |
|---|---|---|---|
| `add_depth` | bool | `False` | Enable depth image capture each step |
| `use_warp` | bool | `False` | Use Warp ray-tracing backend instead of native simulator rendering |

#### sensor.depth_camera_config

| Parameter | Type | Default | Description |
|---|---|---|---|
| `num_sensors` | int | `1` | Number of depth cameras per robot |
| `num_history` | int | `1` | Number of consecutive frames stacked in the observation |
| `near_clip` | float | `0.1` | Minimum render distance [m] |
| `far_clip` | float | `10.0` | Maximum render distance [m] |
| `near_plane` | float | `0.1` | Near plane distance [m] |
| `far_plane` | float | `10.0` | Far plane distance [m] |
| `resolution` | tuple | `(80, 60)` | Image resolution `(width, height)` [px] |
| `horizontal_fov_deg` | float | `75` | Horizontal field of view [degrees] |
| `pos` | tuple | `(0.3, 0.0, 0.1)` | Camera mount position relative to base link [m] |
| `euler` | tuple | `(0.0, 0.0, 0.0)` | Camera mount orientation [roll, pitch, yaw] [rad] |
| `decimation` | int | `5` | Policy steps between depth image updates |
| `calculate_depth` | bool | `True` | Output depth values (Warp only) |
| `segmentation_camera` | bool | `False` | Enable segmentation mask output (Warp only) |
| `return_pointcloud` | bool | `False` | Return 3D point cloud (Warp only) |
| `pointcloud_in_world_frame` | bool | `False` | Express point cloud in world frame (Warp only) |

Sources: [legged_gym/envs/base/legged_robot_config.py:223-244]()

---

### sim

[legged_gym/envs/base/legged_robot_config.py:246-272]()

Low-level physics engine parameters.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dt` | float | `0.005` | Physics timestep [s] (200 Hz) |
| `substeps` | int | `1` | Sub-steps per simulation step |
| `max_collision_pairs` | int | `100` | Maximum collision pairs tracked (Genesis only) |
| `IK_max_targets` | int | `2` | Maximum IK targets (Genesis only) |
| `gravity` | list\[3\] | `[0., 0., −9.81]` | Gravity vector [m/s²] (IsaacGym only) |
| `up_axis` | int | `1` | `0`=Y-up, `1`=Z-up (IsaacGym only) |
| `use_gpu_pipeline` | bool | `True` | Enable GPU tensor pipeline (IsaacGym only) |

#### sim.physx

PhysX engine parameters (IsaacGym only).

| Parameter | Type | Default | Description |
|---|---|---|---|
| `use_gpu` | bool | `True` | Use GPU-accelerated PhysX |
| `num_subscenes` | int | `0` | Number of worker thread subscenes |
| `num_threads` | int | `10` | Number of CPU threads |
| `solver_type` | int | `1` | `0`=PGS, `1`=TGS |
| `num_position_iterations` | int | `4` | Position solver iterations per step |
| `num_velocity_iterations` | int | `0` | Velocity solver iterations per step |
| `contact_offset` | float | `0.01` | Contact detection offset [m] |
| `rest_offset` | float | `0.0` | Rest offset [m] |
| `bounce_threshold_velocity` | float | `0.5` | Minimum velocity to generate a bounce response [m/s] |
| `max_depenetration_velocity` | float | `1.0` | Maximum depenetration velocity [m/s] |
| `max_gpu_contact_pairs` | int | `2**23` | GPU contact pair buffer capacity |
| `default_buffer_size_multiplier` | int | `5` | PhysX buffer size multiplier |
| `contact_collection` | int | `2` | `0`=never, `1`=last sub-step only, `2`=all sub-steps |

Sources: [legged_gym/envs/base/legged_robot_config.py:246-272]()

---

## How LeggedRobotCfg Drives LeggedRobot at Runtime

The diagram below maps config groups to the `LeggedRobot` code paths that consume them.

**LeggedRobotCfg → LeggedRobot Runtime Flow**

```mermaid
graph TD
    parse_cfg["LeggedRobot._parse_cfg()"]

    sim_dt["cfg.sim.dt"]
    decimation["cfg.control.decimation"]
    self_dt["self.dt = sim.dt x decimation"]

    ep_len["cfg.env.episode_length_s / self.dt"]
    max_ep["self.max_episode_length"]

    reward_scales["cfg.rewards.scales.*"]
    prep_reward["_prepare_reward_function()"]
    reward_fns["self.reward_functions list"]

    push_s["cfg.domain_rand.push_interval_s / self.dt"]
    push_interval["domain_rand.push_interval (steps)"]
    push_robots["simulator.push_robots()"]

    obs_scales["cfg.normalization.obs_scales"]
    compute_obs["compute_observations()"]
    obs_buf["self.obs_buf"]

    noise_scales["cfg.noise.noise_scales x noise_level"]
    noise_vec_fn["_get_noise_scale_vec()"]
    noise_vec["self.noise_scale_vec"]

    cmd_ranges["cfg.commands.ranges.*"]
    resample["_resample_commands()"]

    parse_cfg --> sim_dt
    parse_cfg --> decimation
    sim_dt --> self_dt
    decimation --> self_dt

    parse_cfg --> ep_len --> max_ep
    parse_cfg --> reward_scales --> prep_reward --> reward_fns
    parse_cfg --> push_s --> push_interval --> push_robots
    parse_cfg --> obs_scales --> compute_obs --> obs_buf
    parse_cfg --> noise_scales --> noise_vec_fn --> noise_vec
    parse_cfg --> cmd_ranges --> resample
```

Sources: [legged_gym/envs/base/legged_robot.py:436-455](), [legged_gym/envs/base/legged_robot.py:411-434](), [legged_gym/envs/base/legged_robot.py:350-377]()

---

## LeggedRobotCfgPPO

Defined in [legged_gym/envs/base/legged_robot_config.py:274-322]().

Top-level fields:

| Field | Default | Description |
|---|---|---|
| `seed` | `1` | Global random seed for reproducibility |
| `runner_class_name` | `'OnPolicyRunner'` | Runner class to instantiate from `rsl_rl` or its extensions |

**How String Class Names Resolve to Code**

```mermaid
graph LR
    runner_name["runner.runner_class_name"]
    policy_name["runner.policy_class_name"]
    algo_name["runner.algorithm_class_name"]

    base_runner["OnPolicyRunner"]
    base_policy["ActorCritic"]
    base_algo["PPO"]

    ts_runner["TSRunner"]
    ts_policy["ActorCriticTS"]
    ts_algo["PPO_TS"]

    ee_runner["EERunner"]
    ee_policy["ActorCriticEE"]
    ee_algo["PPO_EE"]

    runner_name -->|"base"| base_runner
    policy_name -->|"base"| base_policy
    algo_name -->|"base"| base_algo

    runner_name -->|"teacher-student"| ts_runner
    policy_name -->|"teacher-student"| ts_policy
    algo_name -->|"teacher-student"| ts_algo

    runner_name -->|"explicit estimator"| ee_runner
    policy_name -->|"explicit estimator"| ee_policy
    algo_name -->|"explicit estimator"| ee_algo
```

Sources: [legged_gym/envs/base/legged_robot_config.py:274-322]()

---

### policy

[legged_gym/envs/base/legged_robot_config.py:277-285]()

Network architecture for the actor and critic.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `init_noise_std` | float | `1.0` | Initial standard deviation of the stochastic policy |
| `actor_hidden_dims` | list | `[512, 256, 128]` | Actor MLP hidden layer sizes |
| `critic_hidden_dims` | list | `[512, 256, 128]` | Critic MLP hidden layer sizes |
| `activation` | str | `'elu'` | Activation function: `'elu'`, `'relu'`, `'selu'`, `'crelu'`, `'lrelu'`, `'tanh'`, `'sigmoid'` |

Specialized configs (e.g., `LeggedRobotTSCfgPPO`) add fields such as `privilege_encoder_hidden_dims`, `history_encoder_type`, and `history_encoder_hidden_dims`. See [Teacher-Student PPO (5.2)](#5.2) for those.

Sources: [legged_gym/envs/base/legged_robot_config.py:277-285]()

---

### algorithm

[legged_gym/envs/base/legged_robot_config.py:287-305]()

PPO update hyperparameters.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `value_loss_coef` | float | `1.0` | Value function loss coefficient |
| `use_clipped_value_loss` | bool | `True` | Apply PPO clipping to the value loss |
| `clip_param` | float | `0.2` | PPO surrogate objective clipping epsilon |
| `entropy_coef` | float | `0.01` | Entropy bonus coefficient |
| `num_learning_epochs` | int | `5` | Gradient update passes over each collected rollout |
| `num_mini_batches` | int | `4` | Mini-batches per learning epoch |
| `learning_rate` | float | `1e-3` | Initial learning rate |
| `schedule` | str | `'adaptive'` | `'adaptive'` (KL-based LR scaling) or `

---

**Note: This wiki page content was truncated due to reaching the token limit.**

---

