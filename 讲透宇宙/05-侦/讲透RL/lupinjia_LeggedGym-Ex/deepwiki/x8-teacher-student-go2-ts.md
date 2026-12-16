<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page Teacher-Student (go2_ts) · fetched 2026-12-07 -->

# Teacher-Student (go2_ts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2_ts/go2_ts.py](legged_gym/envs/go2/go2_ts/go2_ts.py)
- [legged_gym/envs/go2/go2_ts/go2_ts_config.py](legged_gym/envs/go2/go2_ts/go2_ts_config.py)

</details>



This page documents the `Go2TS` environment and its associated `Go2TSCfg` / `Go2TSCfgPPO` configuration classes. The environment implements the Teacher-Student training paradigm for the Unitree Go2 quadruped, in which a privileged **teacher** encoder (trained with full state information) distills into a **student** history encoder (trained on stacked observations only). This page covers the observation construction, privileged information buffers, DOF reset logic, noise scaling, and reward functions specific to this environment.

For the PPO-TS training algorithm that consumes these buffers, see [Teacher-Student PPO (PPO_TS)](#5.2). For the base `LeggedRobot` lifecycle that `Go2TS` inherits, see [Base Environment (LeggedRobot)](#4.1). For the other Go2 variants, see [Go2 Environments](#4.2).

---

## Class Hierarchy

**Class hierarchy diagram: Go2TS**

```mermaid
graph TD
    BaseTask["BaseTask\n(legged_gym/envs/base/base_task.py)"]
    LeggedRobot["LeggedRobotTS\n(legged_gym/envs/base/legged_robot_ts.py)"]
    Go2TS["Go2TS\n(legged_gym/envs/go2/go2_ts/go2_ts.py)"]

    BaseTask --> LeggedRobot
    LeggedRobot --> Go2TS

    Go2TSCfg["Go2TSCfg\n(go2_ts_config.py)"]
    Go2TSCfgPPO["Go2TSCfgPPO\n(go2_ts_config.py)"]

    Go2TS -. "configured by" .-> Go2TSCfg
    Go2TS -. "trained by" .-> Go2TSCfgPPO
```

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:1-4](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:1-93]()

`Go2TS` overrides only the methods that differ from `LeggedRobotTS`: `compute_observations`, `_reset_dofs`, `_get_noise_scale_vec`, and four reward functions. All environment lifecycle logic (`step`, `reset_idx`, `post_physics_step`) is inherited.

---

## Observation Architecture

The teacher-student scheme requires three distinct buffers, assembled every step in `compute_observations`.

**Data flow diagram: compute_observations**

```mermaid
graph TD
    subgraph "Raw Simulator State"
        S1["commands[:, :3]"]
        S2["projected_gravity"]
        S3["base_ang_vel"]
        S4["dof_pos - default_dof_pos"]
        S5["dof_vel"]
        S6["actions"]
        S7["_friction_values, _added_base_mass\n_base_com_bias, _rand_push_vels\n_kp_scale, _kd_scale"]
        S8["base_lin_vel"]
        S9["link_contact_states"]
        S10["measured_heights"]
        S11["feet_pos[:,:,2]\nheight_around_feet\nnormal_vector_around_feet"]
    end

    obs_buf["obs_buf\n(45 dims)\nnoise added here"]
    dr_info["domain_randomization_info\n(31 dims)"]
    critic_obs["critic_obs per frame\n(172 dims)"]
    critic_obs_deque["critic_obs_deque\nmaxlen=c_frame_stack=5"]
    critic_obs_buf["critic_obs_buf\n(860 dims)"]
    obs_history_deque["obs_history_deque\nmaxlen=frame_stack=20"]
    obs_history["obs_history\n(900 dims)"]
    privileged_obs_buf["privileged_obs_buf\n(94 dims)"]

    S1 --> obs_buf
    S2 --> obs_buf
    S3 --> obs_buf
    S4 --> obs_buf
    S5 --> obs_buf
    S6 --> obs_buf

    S7 --> dr_info

    obs_buf --> critic_obs
    dr_info --> critic_obs
    S8 --> critic_obs
    S9 --> critic_obs
    S10 --> critic_obs

    critic_obs --> critic_obs_deque
    critic_obs_deque --> critic_obs_buf

    obs_buf --> obs_history_deque
    obs_history_deque --> obs_history

    dr_info --> privileged_obs_buf
    S11 --> privileged_obs_buf
    S8 --> privileged_obs_buf
    S9 --> privileged_obs_buf
```

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:5-84](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:6-21]()

---

### obs_buf (45 dims)

The base proprioceptive observation, assembled and then noise-augmented before being pushed to the history deque.

| Slice | Content | Dims |
|-------|---------|------|
| `[0:3]` | `commands[:, :3] * commands_scale` | 3 |
| `[3:6]` | `projected_gravity` | 3 |
| `[6:9]` | `base_ang_vel * obs_scales.ang_vel` | 3 |
| `[9:21]` | `(dof_pos - default_dof_pos) * obs_scales.dof_pos` | 12 |
| `[21:33]` | `dof_vel * obs_scales.dof_vel` | 12 |
| `[33:45]` | `actions` | 12 |

Gaussian noise (scaled by `noise_scale_vec`) is added only to `obs_buf`, **not** to `domain_randomization_info` or the critic-side buffers.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:6-56]()

---

### domain_randomization_info (31 dims)

A tensor of centered domain randomization parameters, used both in `critic_obs` and `privileged_obs_buf`.

| Field | Source property | Centering | Dims |
|-------|----------------|-----------|------|
| Friction | `_friction_values` | `friction_value_offset` | 1 |
| Added base mass | `_added_base_mass` | — | 1 |
| COM bias | `_base_com_bias` | — | 3 |
| Push velocities | `_rand_push_vels[:, :2]` | — | 2 |
| KP scale | `_kp_scale` | `kp_scale_offset` | 12 |
| KD scale | `_kd_scale` | `kd_scale_offset` | 12 |
| **Total** | | | **31** |

The offsets (`friction_value_offset`, `kp_scale_offset`) center the values around zero to reduce input magnitude.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:16-26]()

---

### critic_obs_buf (860 dims)

A stacked frame buffer fed to the critic network. Each frame is `single_critic_obs_len = 172` dims; `c_frame_stack = 5` frames are concatenated.

**Single critic frame (172 dims):**

| Slice | Content | Dims |
|-------|---------|------|
| obs_buf | Noisy proprioception | 45 |
| domain_randomization_info | DR parameters | 31 |
| base_lin_vel | `base_lin_vel * obs_scales.lin_vel` | 3 |
| link_contact_states | Thigh/calf/feet contacts (conditional) | 12 |
| measured_heights | Height map, clipped (conditional) | 81 |
| **Total** | | **172** |

The `critic_obs_deque` has `maxlen = c_frame_stack = 5`; appending and concatenating all frames produces the 860-dim `critic_obs_buf`.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:28-51](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:13-15]()

---

### obs_history (900 dims)

The student encoder input. After noise is applied to `obs_buf`, it is appended to `obs_history_deque` (`maxlen = frame_stack = 20`). All 20 frames are concatenated: `20 × 45 = 900` dims.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:58-64](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:10-11]()

---

### privileged_obs_buf (94 dims)

The teacher encoder input. Contains full state information not available to the deployed student.

| Content | Source | Dims |
|---------|--------|------|
| domain_randomization_info | DR parameters (centered) | 31 |
| Feet height above terrain | `feet_pos[:,:,2] - height_around_feet`, per foot × 9 pts, clipped ±1 | 36 |
| Terrain normal vectors | `normal_vector_around_feet`, 3 per foot | 12 |
| Base linear velocity | `base_lin_vel * obs_scales.lin_vel` | 3 |
| Link contact states | Thigh/calf/feet contacts (conditional) | 12 |
| **Total** | | **94** |

`num_latent_dims = num_privileged_obs = 94`: the privilege encoder output dimension is set to match the privileged observation size.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:66-84](), [legged_gym/envs/go2/go2_ts/go2_ts_config.py:8-12]()

---

## DOF Reset Logic

`_reset_dofs` applies joint-group-specific perturbations on episode reset, replacing the base class uniform perturbation.

| Joint group | Indices | Perturbation range |
|-------------|---------|-------------------|
| Hip (abduction) | `[0, 3, 6, 9]` | `default ± 0.2 rad` |
| Thigh | `[1, 4, 7, 10]` | `default ± 0.4 rad` |
| Calf | `[2, 5, 8, 11]` | `default ± 0.4 rad` |
| Velocities | all | `0` |

All values are drawn from a uniform distribution via `torch_rand_float`. After construction, `simulator.reset_dofs(env_ids, dof_pos, dof_vel)` applies the state.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:86-106]()

---

## Noise Scaling

`_get_noise_scale_vec` returns a vector of per-element noise magnitudes matching `obs_buf`. Applied as `obs_buf += (2 * rand - 1) * noise_scale_vec`.

| Slice | Noise | Formula |
|-------|-------|---------|
| `[0:3]` commands | 0 | — |
| `[3:6]` gravity | scaled | `noise_scales.gravity * noise_level` |
| `[6:9]` ang vel | scaled | `noise_scales.ang_vel * noise_level * obs_scales.ang_vel` |
| `[9:21]` DOF pos | scaled | `noise_scales.dof_pos * noise_level * obs_scales.dof_pos` |
| `[21:33]` DOF vel | scaled | `noise_scales.dof_vel * noise_level * obs_scales.dof_vel` |
| `[33:45]` actions | 0 | — |

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:108-131]()

---

## Reward Functions

`Go2TS` registers four reward functions beyond those inherited from `LeggedRobotTS`.

**Reward function diagram**

```mermaid
graph LR
    subgraph "Go2TS reward functions"
        R1["_reward_feet_air_time()"]
        R2["_reward_foot_clearance()"]
        R3["_reward_hip_pos()"]
        R4["_reward_thigh_pos()"]
    end
    subgraph "Inputs"
        C1["link_contact_forces\nfeet_indices"]
        C2["feet_vel, feet_pos\nheight_around_feet\nfoot_clearance_target\nfoot_height_offset"]
        C3["dof_pos, default_dof_pos\nhip_joint_indices=[0,3,6,9]"]
        C4["dof_pos, default_dof_pos\nthigh_joint_indices=[1,4,7,10]"]
    end
    C1 --> R1
    C2 --> R2
    C3 --> R3
    C4 --> R4
```

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:133-176]()

### `_reward_feet_air_time`

Rewards steps where feet stay in the air for more than 0.25 s before ground contact, scaled by whether the XY command is non-trivial (norm > 0.1).

- `contact`: `link_contact_forces[:, feet_indices, 2] > 1.0`
- `first_contact`: foot transitions from air to ground this step
- Reward per foot: `(feet_air_time - 0.25) * first_contact`
- `feet_air_time` resets to zero on contact

### `_reward_foot_clearance`

Penalizes deviation from a target foot height during swing, weighted by horizontal foot speed.

```
clearance_error = Σ_feet  vel_xy_norm * (feet_pos_z - terrain_mean_height - target - offset)²
reward = exp(-clearance_error / foot_clearance_tracking_sigma)
```

Uses `torch.mean(height_around_feet)` (not `max`) to avoid discontinuous reward jumps.

Parameters from config:
- `cfg.rewards.foot_clearance_target`
- `cfg.rewards.foot_height_offset`
- `cfg.rewards.foot_clearance_tracking_sigma`

### `_reward_hip_pos`

Returns the sum of squared errors of hip joints from their default positions. This is typically used as a **penalty** (negative scale in config).

```
error = Σ (dof_pos[:, [0,3,6,9]] - default_dof_pos[:, [0,3,6,9]])²
```

### `_reward_thigh_pos`

Same formulation as `_reward_hip_pos` but for thigh joints `[1, 4, 7, 10]`.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts.py:133-176]()

---

## Configuration Reference

### `Go2TSCfg`

| Nested class | Source | Key overrides |
|---|---|---|
| `env` | `LeggedRobotTSCfg.env` | See buffer dimensions table below |
| `terrain` | `Go2RoughCommonCfg.terrain` | None (inherited) |
| `init_state` | `Go2RoughCommonCfg.init_state` | None (inherited) |
| `control` | `Go2RoughCommonCfg.control` | None (inherited) |
| `asset` | `Go2RoughCommonCfg.asset` | None (inherited) |
| `rewards` | `Go2RoughCommonCfg.rewards` | None (inherited scales) |
| `commands` | `LeggedRobotTSCfg.commands` | Curriculum, heading mode |
| `domain_rand` | `LeggedRobotTSCfg.domain_rand` | Enabled: friction, mass, push, COM, PD gain |

**Buffer dimension parameters (`env` class):**

| Parameter | Value | Meaning |
|-----------|-------|---------|
| `num_observations` | 45 | Single-frame proprioception |
| `num_privileged_obs` | 94 | Teacher encoder input |
| `frame_stack` | 20 | History depth for student |
| `num_history_obs` | 900 | `45 × 20` – student encoder input |
| `num_latent_dims` | 94 | Encoder output size |
| `c_frame_stack` | 5 | Critic history depth |
| `single_critic_obs_len` | 172 | One critic frame: `45+31+81+12+3` |
| `num_critic_obs` | 860 | `5 × 172` – critic input |
| `num_actions` | 12 | 12 DOFs |

**Domain randomization (`domain_rand` class):**

| Parameter | Value |
|-----------|-------|
| `friction_range` | [0.2, 1.7] |
| `added_mass_range` | [-1.0, 1.0] kg |
| `push_robots` | True, every 10 s, max 1.0 m/s |
| `com_pos_*_range` | ±0.03 m |
| `kp_range / kd_range` | [0.8, 1.2] |
| `randomize_joint_armature/friction/damping` | False |

Sources: [legged_gym/envs/go2/go2_ts/go2_ts_config.py:6-67]()

---

### `Go2TSCfgPPO`

| Nested class | Key parameter | Value |
|---|---|---|
| `policy` | `critic_hidden_dims` | [1024, 256, 128] |
| `policy` | `privilege_encoder_hidden_dims` | [256, 128] |
| `policy` | `history_encoder_type` | `"MLP"` (or `"TCN"`) |
| `policy` | `history_encoder_hidden_dims` | [256, 128] (MLP) |
| `policy` | `history_encoder_channel_dims` | [1, 1, 1, 1] (TCN) |
| `policy` | `history_encoder_dilation` | [1, 1, 2, 1] (TCN) |
| `policy` | `history_encoder_stride` | [1, 2, 1, 2] (TCN) |
| `policy` | `history_encoder_final_layer_dim` | 128 (TCN) |
| `policy` | `kernel_size` | 5 (TCN) |
| `algorithm` | `encoder_lr` | 2e-4 |
| `algorithm` | `num_encoder_epochs` | 2 |
| `runner` | `experiment_name` | `'go2_rough'` |
| `runner` | `max_iterations` | 3000 |
| `runner` | `save_interval` | 500 |

The `run_name` is appended with `'_genesis'`, `'_isaacgym'`, or `'_isaaclab'` depending on the active simulator backend.

Sources: [legged_gym/envs/go2/go2_ts/go2_ts_config.py:69-93]()

---

