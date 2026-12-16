<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page DreamWaQ (go2_dreamwaq) · fetched 2026-12-07 -->

# DreamWaQ (go2_dreamwaq)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



This page documents the `Go2Dreamwaq` environment and its configuration. It covers the observation buffer assembly, the latent-space design, reward functions, and DOF reset logic specific to this environment. For the matching RL algorithm and VAE training procedure (loss components, optimizers, update loop), see [PPO_DreamWaQ](#5.4). For the base environment class that `Go2Dreamwaq` extends, see [Base Environment (LeggedRobot)](#4.1). For a comparison of all Go2 variants, see [Go2 Environments](#4.2).

---

## Overview

DreamWaQ implements a hybrid implicit-explicit latent representation approach. The policy does not receive raw privileged information at inference time. Instead, a VAE encodes a rolling history of proprioceptive observations into:

- A **stochastic implicit latent** `z` (implicit, non-interpretable dynamics context)
- An **explicit estimate** `v` (e.g. base linear velocity, contact states, foot clearance)

The actor receives the current proprioceptive observation concatenated with `z` and `v`. The critic receives a stacked history of full privileged observations during training. This separation prevents the critic from seeing noisy actor observations mixed with privileged data.

**Key design distinction from Go2TS/Go2EE:** `privileged_obs_buf` and `obs_history` are explicitly kept separate — `privileged_obs_buf` feeds only the critic, while `obs_history` feeds only the VAE encoder.

---

## Class and File Map

**Environment class diagram**

```mermaid
classDiagram
    class "LeggedRobot" {
      +step()
      +reset_idx()
      +compute_reward()
    }
    class "LeggedRobotDreamwaq" {
      +obs_history_deque
      +critic_obs_deque
      +obs_history
      +privileged_obs_buf
      +next_state_buf
      +explicit_labels_buf
    }
    class "Go2Dreamwaq" {
      +compute_observations()
      +_reset_dofs()
      +_get_noise_scale_vec()
      +_reward_feet_air_time()
      +_reward_foot_clearance()
      +_reward_hip_pos()
    }
    "LeggedRobot" <|-- "LeggedRobotDreamwaq"
    "LeggedRobotDreamwaq" <|-- "Go2Dreamwaq"
```

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:1-10]()

---

**Training component relationships**

```mermaid
graph TD
    Go2Dreamwaq["Go2Dreamwaq\n(environment)"] -->|"obs_buf, obs_history\nprivileged_obs_buf\nnext_state_buf\nexplicit_labels_buf"| PPO_DreamWaQ["PPO_DreamWaQ\n(algorithm)"]
    PPO_DreamWaQ --> ActorCriticDreamWaQ["ActorCriticDreamWaQ\n(module)"]
    ActorCriticDreamWaQ --> VAE["VAE\n(encoder + decoder)"]
    ActorCriticDreamWaQ --> Actor["actor MLP"]
    ActorCriticDreamWaQ --> Critic["critic MLP"]
    PPO_DreamWaQ --> vae_optimizer["vae_optimizer\n(Adam, encoder_lr=2e-4)"]
    PPO_DreamWaQ --> rl_optimizer["optimizer\n(Adam, actor+critic)"]
    vae_optimizer --> VAE
    rl_optimizer --> Actor
    rl_optimizer --> Critic
```

Sources: [rsl_rl/algorithms/ppo_dreamwaq.py:43-100](), [rsl_rl/modules/actor_critic_dreamwaq.py:45-80]()

---

## Configuration

Configuration is split across two classes in [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py]():

### `Go2DreamwaqCfg` (environment config)

| Parameter | Value | Meaning |
|---|---|---|
| `num_envs` | 3000 | Parallel simulation environments |
| `num_actions` | 12 | DOF count |
| `num_observations` | 45 | Single proprioceptive observation length |
| `frame_stack` | 20 | Frames stacked for VAE input history |
| `num_history_obs` | 900 | `num_observations × frame_stack` |
| `num_latent_dims` | 16 | Size of implicit latent `z` |
| `num_explicit_dims` | 24 | Size of explicit estimate `v` (lin vel + contacts + foot height) |
| `num_decoder_output` | 45 | VAE reconstruction target length (= `num_observations`) |
| `c_frame_stack` | 5 | Frames stacked for critic privileged observations |
| `single_critic_obs_len` | 177 | Length of one critic obs frame (see breakdown below) |
| `num_privileged_obs` | 885 | `c_frame_stack × single_critic_obs_len` |

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py:6-22]()

### `Go2DreamwaqCfgPPO` (training config)

| Parameter | Value | Meaning |
|---|---|---|
| `critic_hidden_dims` | [1024, 256, 128] | Critic MLP layer sizes |
| `encoder_hidden_dims` | [256, 128] | VAE encoder hidden sizes |
| `decoder_hidden_dims` | [256, 128] | VAE decoder hidden sizes |
| `encoder_lr` | 2e-4 | Learning rate for `vae_optimizer` |
| `num_encoder_epochs` | 1 | VAE update passes per PPO iteration |
| `vae_kld_weight` | 2.0 | Weight of KL divergence term in VAE loss |
| `max_iterations` | 3000 | Total training iterations |
| `experiment_name` | `go2_rough` | Log directory group name |

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py:69-88]()

---

## Observation Buffers

`compute_observations()` in `Go2Dreamwaq` populates five distinct tensors each step. The diagram below maps each buffer to its consumer.

**Data flow through observation buffers**

```mermaid
graph LR
    sim["simulator state"] --> obs_buf["obs_buf\n45 dims"]
    obs_buf --> obs_history_deque["obs_history_deque\n(deque, maxlen=20)"]
    obs_history_deque --> obs_history["obs_history\n900 dims → VAE encoder"]
    sim --> critic_obs["critic_obs\n177 dims (single frame)"]
    critic_obs --> critic_obs_deque["critic_obs_deque\n(deque, maxlen=5)"]
    critic_obs_deque --> privileged_obs_buf["privileged_obs_buf\n885 dims → critic MLP"]
    sim --> next_state_buf["next_state_buf\n45 dims → VAE decoder target"]
    sim --> explicit_labels_buf["explicit_labels_buf\n24 dims → explicit estimation loss"]
```

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:7-88]()

### `obs_buf` — Proprioceptive Observation (45 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:8-16]().

| Slice | Content | Dims |
|---|---|---|
| `[0:3]` | velocity commands × `commands_scale` | 3 |
| `[3:6]` | `projected_gravity` | 3 |
| `[6:9]` | `base_ang_vel` × `ang_vel` scale | 3 |
| `[9:21]` | `dof_pos - default_dof_pos` × `dof_pos` scale | 12 |
| `[21:33]` | `dof_vel` × `dof_vel` scale | 12 |
| `[33:45]` | `actions` (previous) | 12 |

Gaussian noise is added to this buffer if `cfg.noise.add_noise` is set. The noise scale vector is constructed by `_get_noise_scale_vec()` at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:112-135]() — commands and previous actions are zero-noise slots.

### `critic_obs` — Privileged Single-Frame Observation (177 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:30-55]().

| Content | Dims |
|---|---|
| `base_lin_vel` × `lin_vel` scale | 3 |
| `obs_buf` | 45 |
| `domain_randomization_info` | 31 |
| `link_contact_states` (if `obtain_link_contact_states`) | 17 |
| measured terrain heights (if `measure_heights`) | 81 |

`domain_randomization_info` is a 31-dim concatenation of:

| Field | Dims |
|---|---|
| `_friction_values - friction_value_offset` | 1 |
| `_added_base_mass` | 1 |
| `_base_com_bias` | 3 |
| `_rand_push_vels[:, :2]` | 2 |
| `_kp_scale - kp_scale_offset` | 12 |
| `_kd_scale - kd_scale_offset` | 12 |

The stacked `privileged_obs_buf` = concatenation of `critic_obs_deque` over 5 frames (= 885 dims). This is passed to the critic MLP only; the actor never sees it directly.

### `obs_history` — VAE Input (900 dims)

Built from `obs_history_deque` (a `deque` of max length 20) by concatenating all frames at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:62-68](). The deque is populated **after** noise is added to `obs_buf`, so the history the VAE sees is realistic (noisy) history.

### `next_state_buf` — VAE Reconstruction Target (45 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:71-79](). Structure mirrors `obs_buf` except actions are scaled by `cfg.control.action_scale` rather than raw. This represents the state the robot is transitioning into, used as the reconstruction target for the VAE decoder.

### `explicit_labels_buf` — Explicit Estimation Labels (24 dims)

Assembled at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:82-88]().

| Content | Dims |
|---|---|
| `base_lin_vel` × `lin_vel` scale × 0.5 | 3 |
| `link_contact_states` (hips, thighs, calves, feet, base) | 17 |
| foot height above terrain (clipped ±1) | 4 |

This 24-dim vector matches `num_explicit_dims = 24`. The VAE's explicit head `v` is trained to reproduce these labels via MSE loss.

---

## VAE Latent-Space Architecture

The `VAE` class at [rsl_rl/modules/vae.py:7-101]() takes `obs_history` (900 dims) as input and produces two distinct latent outputs.

**VAE internal data flow**

```mermaid
graph TD
    obs_history["obs_history\n900 dims"] --> encoder["encoder MLP\n900 → 256 → 128 → 80"]
    encoder --> latent_mu["latent_mu Linear\n80 → 16"]
    encoder --> latent_var["latent_var Linear+Hardtanh\n80 → 16"]
    encoder --> vel_mu["vel_mu Linear\n80 → 24"]
    encoder --> vel_var["vel_var Linear+Hardtanh\n80 → 24"]
    latent_mu --> reparamz["reparameterize → z\n16 dims"]
    latent_var --> reparamz
    vel_mu --> reparamv["reparameterize → v\n24 dims"]
    vel_var --> reparamv
    reparamz --> decoder_in["cat z+v\n40 dims"]
    reparamv --> decoder_in
    decoder_in --> decoder["decoder MLP\n40 → 256 → 128 → 45"]
    decoder --> next_state_pred["next_state prediction\n45 dims"]
```

The encoder's final hidden layer outputs 80 dims: `num_latent_dims*2 + num_explicit_dims*2 = 32 + 48`. These feed four separate linear heads (mu/var for each distribution).

At inference, `VAE.inference()` returns `cat(latent_mu, vel_mu)` (16 + 24 = 40 dims) — the mean of both distributions without sampling. At training, `VAE.sample()` uses the reparameterization trick.

The actor receives `cat(obs_buf, z, v)` = 45 + 16 + 24 = 85 dims.

Sources: [rsl_rl/modules/vae.py:7-101](), [rsl_rl/modules/actor_critic_dreamwaq.py:68-79]()

---

## DOF Reset

`_reset_dofs()` at [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:90-110]() applies joint-group-specific randomization ranges:

| Joint group | Indices | Randomization range |
|---|---|---|
| Hip (abduction/adduction) | 0, 3, 6, 9 | default ± 0.2 rad |
| Thigh (hip flexion) | 1, 4, 7, 10 | default ± 0.4 rad |
| Calf (knee) | 2, 5, 8, 11 | default ± 0.4 rad |

All DOF velocities are initialized to zero.

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:90-110]()

---

## Reward Functions

`Go2Dreamwaq` defines three reward functions in addition to any inherited from `LeggedRobot`. All reward function names prefixed with `_reward_` are automatically registered.

### `_reward_feet_air_time`

[legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:137-147]()

Rewards long swing phases. Contact is determined from `link_contact_forces` z-component > 1 N on foot links. A reward of `(air_time - 0.25)` is granted on first ground contact. Zero-velocity commands suppress the reward via a norm threshold of 0.1 m/s.

### `_reward_foot_clearance`

[legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:149-163]()

Encourages each foot to reach a target clearance height during swing. The penalty is:

```
clearance_error = Σ( |feet_vel_xy| × (feet_z - terrain_mean_z - target - foot_height_offset)² )
reward = exp(-clearance_error / foot_clearance_tracking_sigma)
```

Using `mean(height_around_feet)` (instead of `max`) avoids reward spikes at terrain transitions.

### `_reward_hip_pos`

[legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq.py:165-172]()

Returns the sum-of-squares deviation of hip joints (indices 0, 3, 6, 9) from their default positions. Used as a **penalty** (negative scale) to discourage splayed hip postures.

```
error = Σ( (dof_pos[hip_indices] - default_dof_pos[hip_indices])² )
```

---

## Domain Randomization

The `domain_rand` class in `Go2DreamwaqCfg` matches the standard Go2 rough terrain configuration:

| Parameter | Value |
|---|---|
| `randomize_friction` | True, range [0.2, 1.7] |
| `randomize_base_mass` | True, range [-1, 1] kg |
| `push_robots` | True, every 10 s, max 1.0 m/s |
| `randomize_com_displacement` | True, ±0.03 m per axis |
| `randomize_pd_gain` | True, kp/kd scale [0.8, 1.2] |
| `randomize_joint_armature` | False |
| `randomize_joint_friction` | False |
| `randomize_joint_damping` | False |

Sources: [legged_gym/envs/go2/go2_dreamwaq/go2_dreamwaq_config.py:47-67]()

---

## Summary: Buffer Roles at Training vs. Inference

| Buffer | Size | Training role | Inference role |
|---|---|---|---|
| `obs_buf` | 45 | Actor input + added to deque | Actor input |
| `obs_history` | 900 | VAE encoder input | VAE encoder input |
| `privileged_obs_buf` | 885 | Critic input | Not used |
| `next_state_buf` | 45 | VAE decoder reconstruction target | Not used |
| `explicit_labels_buf` | 24 | Explicit estimation MSE target | Not used |

The VAE loss comprises three terms controlled by `PPO_DreamWaQ._compute_vae_loss()` at [rsl_rl/algorithms/ppo_dreamwaq.py:221-234]():
1. `explicit_estimation_loss` — MSE between `v` and `explicit_labels_buf`
2. `reconstruction_loss` — MSE between decoded output and `next_state_buf`
3. `kld_loss` — KL divergence of the implicit latent, weighted by `vae_kld_weight = 2.0`

---

