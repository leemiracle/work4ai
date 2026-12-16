<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page Concurrent Teacher-Student (go2_cts) · fetched 2026-12-07 -->

# Concurrent Teacher-Student (go2_cts)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



This page documents the `Go2CTS` environment and its associated training components. CTS (Concurrent Teacher-Student) is a training paradigm where teacher and student environments run **within the same simulation simultaneously**: teacher environments use privileged observations to drive a `privilege_encoder`, while student environments use time-stacked observation history to drive a `history_encoder` that is trained to imitate the teacher's encoder output.

For the underlying PPO_CTS algorithm and neural network architecture, see [PPO_CTS](#5.5). For the standard Teacher-Student setup (which does not run teachers and students concurrently in the same simulation), see [go2_ts](#4.2.3).

---

## Environment–Algorithm Overview

**Diagram: CTS System Components**

```mermaid
graph TD
    subgraph sim["Single Simulation (4096 envs)"]
        T["Teacher Envs\n[0 : num_teacher)"]
        S["Student Envs\n[num_teacher : num_envs)"]
    end

    subgraph obs["Observations"]
        T --> privobs["privileged_obs_buf\n(94-dim)"]
        T --> obsT["obs_buf\n(45-dim)"]
        S --> obsS["obs_buf\n(45-dim)"]
        S --> hist["obs_history\n(frame_stack * 45 = 900-dim)"]
    end

    subgraph nets["ActorCriticCTS"]
        privobs --> pe["privilege_encoder"]
        hist --> he["history_encoder"]
        pe --> actorT["actor (teacher path)"]
        he --> actorS["actor (student path)"]
        pe --> |"MSE target"| he
    end

    subgraph critic["Shared Critic"]
        critobs["critic_obs_buf\n(c_frame_stack * single_critic_obs_len)"]
        critobs --> critic_net["critic network"]
    end

    T --> critobs
    S --> critobs
```

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:1-92](), [rsl_rl/algorithms/ppo_cts.py:110-135]()

---

## Configuration (`Go2CTSCfg` / `Go2CTSCfgPPO`)

### Environment Split

The most important configuration choice in CTS is the `num_teacher` parameter, which divides the environment pool into two contiguous segments.

| Parameter | Value | Meaning |
|---|---|---|
| `num_envs` | 4096 | Total number of parallel environments |
| `num_teacher` | `num_envs // 4 * 3` = 3072 | Teacher environments (indices 0–3071) |
| Student count | `num_envs - num_teacher` = 1024 | Student environments (indices 3072–4095) |

The 75/25 teacher/student split is defined in [legged_gym/envs/go2/go2_cts/go2_cts_config.py:7-8]().

### Observation Dimensions

| Buffer | Dimension | Formula |
|---|---|---|
| `num_observations` | 45 | Actor input per step |
| `num_privileged_obs` | 94 | Privileged encoder input |
| `frame_stack` | 20 | Steps of observation history for student |
| `num_history_obs` | 900 | `num_observations * frame_stack` |
| `num_latent_dims` | 94 | Matches `num_privileged_obs` |
| `single_critic_obs_len` | 172 | `45 + 31 + 81 + 12 + 3` |
| `c_frame_stack` | 5 | Steps of critic observation history |
| `num_critic_obs` | 860 | `c_frame_stack * single_critic_obs_len` |
| `num_actions` | 12 | DOF count |

Sources: [legged_gym/envs/go2/go2_cts/go2_cts_config.py:6-17]()

### Domain Randomization

Enabled randomizations in `Go2CTSCfg.domain_rand`:

| Parameter | Range |
|---|---|
| `friction_range` | [0.2, 1.7] |
| `added_mass_range` | [−1.0, 1.0] kg |
| `com_pos_{x,y,z}_range` | [−0.03, 0.03] m |
| `kp_range` | [0.8, 1.2] |
| `kd_range` | [0.8, 1.2] |
| `max_push_vel_xy` | 1.0 m/s, every 10 s |

Joint armature, stiffness, and damping randomization are disabled by default.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts_config.py:43-63]()

### PPO Configuration

| Parameter | Value |
|---|---|
| `critic_hidden_dims` | [1024, 256, 128] |
| `privilege_encoder_hidden_dims` | [256, 128] |
| `history_encoder_hidden_dims` | [256, 128] |
| `encoder_lr` | 5e-4 |
| `num_encoder_epochs` | 1 |
| `max_iterations` | 5000 |
| `save_interval` | 500 |
| `experiment_name` | `go2_rough` |

Sources: [legged_gym/envs/go2/go2_cts/go2_cts_config.py:65-83]()

---

## Observation Construction (`compute_observations`)

**Diagram: Buffer Assembly in `Go2CTS.compute_observations`**

```mermaid
flowchart LR
    subgraph actor["obs_buf (45-dim)"]
        cmd["commands[:,:3] * scale (3)"]
        grav["projected_gravity (3)"]
        angv["base_ang_vel * scale (3)"]
        dofp["dof_pos - default (12)"]
        dofv["dof_vel * scale (12)"]
        act["actions (12)"]
    end

    subgraph dr["domain_randomization_info (31)"]
        fric["_friction_values - offset (1)"]
        mass["_added_base_mass (1)"]
        com["_base_com_bias (3)"]
        push["_rand_push_vels[:,:2] (2)"]
        kp["_kp_scale - offset (12)"]
        kd["_kd_scale - offset (12)"]
    end

    subgraph critic_obs["critic_obs (172/step)"]
        obs_buf_c["obs_buf (45)"]
        dr_c["domain_randomization_info (31)"]
        linv["base_lin_vel * scale (3)"]
        contacts["link_contact_states (12)"]
        heights["measured_heights (81)"]
    end

    subgraph priv["privileged_obs_buf (94)"]
        dr_p["domain_randomization_info (34+)"]
        haf["height_around_feet.flatten (36)"]
        nav["normal_vector_around_feet (12)"]
        linvp["base_lin_vel * scale (3)"]
        cs["link_contact_states (12)"]
    end

    actor --> |"noise added"| obs_history_deque["obs_history_deque (maxlen=20)"]
    obs_history_deque --> obs_history["obs_history (900-dim)"]
    critic_obs --> critic_obs_deque["critic_obs_deque (maxlen=5)"]
    critic_obs_deque --> critic_obs_buf["critic_obs_buf (860-dim)"]
```

The method in [legged_gym/envs/go2/go2_cts/go2_cts.py:12-91]() constructs four distinct buffers:

1. **`obs_buf`** (45-dim): Noisy proprioceptive actor observation, pushed into `obs_history_deque`.
2. **`obs_history`** (900-dim): Concatenation of the last 20 `obs_buf` entries, used by the student's `history_encoder`.
3. **`critic_obs_buf`** (860-dim): Concatenation of the last 5 critic observations, used by the shared critic.
4. **`privileged_obs_buf`** (94-dim): Used by the teacher's `privilege_encoder` and as the supervision target for `history_encoder`.

The `domain_randomization_info` tensor (31-dim) appears both in `obs_buf` (as privileged signal in critic path) and inside `privileged_obs_buf`.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:12-91]()

---

## DOF Reset Logic (`_reset_dofs`)

Unlike the base environment which uses a uniform random perturbation, `Go2CTS._reset_dofs` applies **per-joint-group** perturbation ranges:

| Joint Group | Indices | Perturbation |
|---|---|---|
| Hip (abduction) | 0, 3, 6, 9 | ±0.2 rad around default |
| Thigh | 1, 4, 7, 10 | ±0.4 rad around default |
| Calf | 2, 5, 8, 11 | ±0.4 rad around default |

DOF velocities are reset to zero.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:101-121]()

---

## Noise Scale Vector (`_get_noise_scale_vec`)

Noise is applied to `obs_buf` only (not `privileged_obs_buf`), reflecting the realistic sensor degradation a deployed student would experience.

| Slice | Indices | Noise Scale |
|---|---|---|
| Commands | 0–2 | 0.0 (no noise) |
| Projected gravity | 3–5 | `gravity * noise_level` |
| Angular velocity | 6–8 | `ang_vel * noise_level * obs_scale` |
| DOF position | 9–20 | `dof_pos * noise_level * obs_scale` |
| DOF velocity | 21–32 | `dof_vel * noise_level * obs_scale` |
| Previous actions | 33–44 | 0.0 (no noise) |

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:123-146]()

---

## Terrain Curriculum Tracking (`reset_idx`)

`Go2CTS.reset_idx` calls `super().reset_idx(env_ids)` and then logs separate terrain level statistics for each subset:

```
extras["episode"]["teacher_terrain_level"] = mean(terrain_levels[0 : num_teacher])
extras["episode"]["student_terrain_level"]  = mean(terrain_levels[num_teacher :])
```

This allows TensorBoard or the runner to monitor whether teacher and student environments are progressing through the terrain curriculum at comparable rates.

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:93-99]()

---

## Reward Functions

`Go2CTS` defines three reward functions beyond those inherited from `LeggedRobotCTS`.

### `_reward_feet_air_time`

Encourages long stepping. Rewards each foot on its **first ground contact** after being airborne, scaled by `(air_time − 0.25)`. No reward is given when the command norm is below 0.1 m/s.

[legged_gym/envs/go2/go2_cts/go2_cts.py:148-158]()

### `_reward_foot_clearance`

Penalizes deviation of foot height from a target clearance during swing phase, weighted by the foot's horizontal velocity:

```
clearance_error = Σ_feet( |v_xy| · (foot_z − terrain_height − target − offset)² )
reward = exp(−clearance_error / sigma)
```

Uses `height_around_feet` (per-foot terrain height map) rather than a global height estimate. Configuration parameters `foot_clearance_target`, `foot_height_offset`, and `foot_clearance_tracking_sigma` are read from `cfg.rewards`.

[legged_gym/envs/go2/go2_cts/go2_cts.py:160-174]()

### `_reward_hip_pos`

Returns the **sum of squared errors** between current and default hip joint positions (indices 0, 3, 6, 9). This is a penalty term (used with a negative reward scale in `cfg.rewards.scales`).

[legged_gym/envs/go2/go2_cts/go2_cts.py:176-183]()

---

## Training Algorithm (`PPO_CTS`)

### Action Selection (`act`)

During rollout collection, teacher and student environments use different actor paths:

```
teacher_actions = actor_critic.act(obs[:num_teacher],  None,                         privileged_obs[:num_teacher],  act_type='teacher')
student_actions = actor_critic.act(obs[num_teacher:],  obs_history[num_teacher:],    None,                          act_type='student')
```

The shared critic evaluates the full `critic_obs` for value estimation across all environments.

Sources: [rsl_rl/algorithms/ppo_cts.py:110-135]()

### Update Loop

The update in `PPO_CTS.update` runs in two phases:

**Diagram: PPO_CTS Update Phases**

```mermaid
sequenceDiagram
    participant G as "mini_batch_generator"
    participant RL as "_compute_rl_loss"
    participant OPT as "optimizer (rl_params)"
    participant ENC as "_compute_encoder_loss"
    participant EOPT as "history_encoder_optimizer"

    loop "Phase 1: RL Update"
        G->>RL: "teacher + student batches"
        RL->>RL: "teacher surrogate loss"
        RL->>RL: "student surrogate loss"
        RL->>RL: "value loss (shared critic)"
        RL->>OPT: "backward + clip + step"
    end

    loop "Phase 2: Encoder Update (num_encoder_epochs times)"
        G->>ENC: "student_obs_histories, student_privileged_obs"
        ENC->>ENC: "MSE(history_encoder(hist), privilege_encoder(priv).detach())"
        ENC->>EOPT: "backward + clip + step"
    end
```

Sources: [rsl_rl/algorithms/ppo_cts.py:137-191]()

### Optimizer Separation

| Optimizer | Parameters | Loss |
|---|---|---|
| `optimizer` | `actor`, `critic`, `privilege_encoder`, `std` | RL (surrogate + value + entropy) |
| `history_encoder_optimizer` | `history_encoder` | MSE encoder reconstruction |

The `history_encoder` is explicitly excluded from the RL optimizer, so gradient flow from the RL loss cannot corrupt the student encoder.

Sources: [rsl_rl/algorithms/ppo_cts.py:95-101]()

### Advantage Computation (`RolloutStorageCTS.compute_returns`)

`RolloutStorageCTS` computes **two separate GAE advantage sequences**: one for teacher environments and one for student environments. Each is independently normalized (zero mean, unit variance).

```
teacher_advantages = returns[:, 0:num_teacher] - values[:, 0:num_teacher]
student_advantages = returns[:, num_teacher:]  - values[:, num_teacher:]
```

Sources: [rsl_rl/storage/rollout_storage_cts.py:81-114]()

### Mini-Batch Generator

The `mini_batch_generator` in `RolloutStorageCTS` maintains **three separate index shuffles**:

| Index Set | Used For |
|---|---|
| `teacher_indices` | Teacher obs, privileged obs, actions, advantages |
| `student_indices` | Student obs, obs histories, actions, advantages |
| `total_indices` | Shared critic observations + value targets |

This ensures teacher and student samples are drawn proportionally and independently in each mini-batch while the value network sees transitions from all environments.

Sources: [rsl_rl/storage/rollout_storage_cts.py:116-184]()

---

## Data Flow Summary

**Diagram: End-to-End CTS Data Flow per Training Step**

```mermaid
flowchart TD
    subgraph env["Go2CTS.compute_observations"]
        A["obs_buf (45)"]
        B["obs_history (900)"]
        C["privileged_obs_buf (94)"]
        D["critic_obs_buf (860)"]
    end

    subgraph ppo_act["PPO_CTS.act"]
        E["actor_critic.act(..., act_type='teacher')\nobs[:num_teacher] + privileged_obs[:num_teacher]"]
        F["actor_critic.act(..., act_type='student')\nobs[num_teacher:] + obs_history[num_teacher:]"]
        G["actor_critic.evaluate(critic_obs_buf)"]
    end

    subgraph storage["RolloutStorageCTS"]
        H["teacher transitions [0:num_teacher]"]
        I["student transitions [num_teacher:]"]
        J["critic_observations (all envs)"]
    end

    subgraph update["PPO_CTS.update"]
        K["_compute_rl_loss\n(teacher_surrogate + student_surrogate + value_loss)"]
        L["_compute_encoder_loss\nMSE(history_encoder(hist), privilege_encoder(priv).detach())"]
    end

    A --> E
    A --> F
    B --> F
    C --> E
    D --> G
    E --> H
    F --> I
    G --> H
    G --> I
    H --> K
    I --> K
    I --> L
    J --> K
    K --> |"optimizer.step()"| M["actor, critic, privilege_encoder updated"]
    L --> |"history_encoder_optimizer.step()"| N["history_encoder updated"]
```

Sources: [legged_gym/envs/go2/go2_cts/go2_cts.py:12-91](), [rsl_rl/algorithms/ppo_cts.py:110-191](), [rsl_rl/storage/rollout_storage_cts.py:42-184]()

---

