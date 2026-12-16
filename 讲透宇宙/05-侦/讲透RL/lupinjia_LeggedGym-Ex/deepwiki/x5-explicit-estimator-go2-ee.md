<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page Explicit Estimator (go2_ee) · fetched 2026-12-07 -->

# Explicit Estimator (go2_ee)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot_ee.py](legged_gym/envs/base/legged_robot_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee.py](legged_gym/envs/go2/go2_ee/go2_ee.py)
- [legged_gym/envs/go2/go2_ee/go2_ee_config.py](legged_gym/envs/go2/go2_ee/go2_ee_config.py)
- [legged_gym/envs/tron1_pf/tron1_pf_config.py](legged_gym/envs/tron1_pf/tron1_pf_config.py)
- [legged_gym/envs/tron1_sf/tron1_sf_config.py](legged_gym/envs/tron1_sf/tron1_sf_config.py)

</details>



## Purpose and Scope

This page documents the `go2_ee` environment and its associated training components. The Explicit Estimator (EE) approach trains an additional neural network — the **estimator** — alongside the standard actor-critic. The estimator takes a stack of recent proprioceptive observations as input and learns to predict a fixed set of privileged state quantities (e.g., base linear velocity, friction coefficient). At inference time, the actor relies solely on this estimated output and the observation history; no privileged information is accessed.

This page covers:
- The `Go2EECfg` and `Go2EECfgPPO` configuration classes
- The `estimator_features` and `estimator_labels` buffer design
- The `ActorCriticEE` module and how actor input is constructed
- The `PPO_EE` algorithm and `EERunner` training loop

For the base PPO algorithm and standard actor-critic, see [5.1](#5.1). For the Teacher-Student approach that uses an encoder-to-encoder distillation loss instead, see [4.2.3](#4.2.3) and [5.2](#5.2). For PPO_EE algorithm internals, see [5.3](#5.3).

---

## High-Level Architecture

**Diagram: go2_ee System Components**

```mermaid
graph TD
    subgraph "Environment (go2_ee)"
        obs["obs_buf\n(num_single_obs=45)"]
        hist["estimator_features\n(45 × 20 = 900)"]
        labels["estimator_labels\n(24 values)"]
        cobs["privileged_obs_buf\n(5 × 174 = 870)"]
    end

    subgraph "ActorCriticEE"
        EST["estimator\nMLP(900 → 256 → 128 → 24)"]
        ACT["actor\nMLP(924 → 256 → 256 → 12)"]
        CRI["critic\nMLP(870 → 1024 → 256 → 128 → 1)"]
    end

    subgraph "PPO_EE"
        RLOSS["RL Loss\n(surrogate + value)"]
        ELOSS["Estimator Loss\nMSE(estimated, labels)"]
    end

    hist -->|"input"| EST
    EST -->|"estimated labels"| ACT
    hist -->|"concatenated"| ACT
    cobs -->|"input"| CRI

    EST --> ELOSS
    labels -->|"target"| ELOSS
    ACT --> RLOSS
    CRI --> RLOSS
```

Sources: [legged_gym/envs/go2/go2_ee/go2_ee_config.py:1-84](), [rsl_rl/modules/actor_critic_ee.py:1-143](), [rsl_rl/runners/ee_runner.py:55-128]()

---

## Environment Class

The environment is implemented in `legged_gym/envs/go2/go2_ee/`, extending `LeggedRobotEE` (defined in `legged_gym/envs/base/`). The base `LeggedRobotEE` class extends `LeggedRobot` with the additional buffer management needed for the estimator.

### Key Observation Buffers

| Buffer | Tensor Shape | Description |
|---|---|---|
| `obs_buf` | `(N, 45)` | Current single-step proprioceptive observation |
| `estimator_features` | `(N, 900)` | Flattened observation history (20 frames × 45) |
| `estimator_labels` | `(N, 24)` | Ground-truth privileged quantities used as estimator supervision signal |
| `privileged_obs_buf` | `(N, 870)` | Stacked critic observations (5 frames × 174), contains privileged info |

`estimator_features` is the actor/estimator's only input at inference. `estimator_labels` provides training-time supervision. `privileged_obs_buf` is used by the critic only during training.

### `get_observations()` Return Convention

The EE environment's `get_observations()` returns a three-tuple:

```
(estimator_features, estimator_labels, privileged_obs)
```

This differs from the base `LeggedRobot`, which returns `(obs, privileged_obs)`. The `EERunner` unpacks this three-tuple in its `learn` loop [rsl_rl/runners/ee_runner.py:77-83]().

---

## Configuration: `Go2EECfg`

Defined in [legged_gym/envs/go2/go2_ee/go2_ee_config.py:5-65]().

### `env` Subclass

```
num_single_obs          = 45
frame_stack             = 20        # history length for estimator input
num_estimator_features  = 45 × 20 = 900
num_estimator_labels    = 24
c_frame_stack           = 5         # history length for critic input
single_critic_obs_len   = 45 + 31 + 81 + 17 = 174
num_privileged_obs      = 5 × 174 = 870
num_actions             = 12
```

`num_estimator_features` and `num_estimator_labels` are exposed as properties on the environment object and are read by `EERunner._init_agent_and_algo()` [rsl_rl/runners/ee_runner.py:56-68]() to construct `ActorCriticEE`.

### Terrain and Robot Settings

`Go2EECfg` inherits terrain, init_state, control, and asset settings from `Go2RoughCommonCfg` [legged_gym/envs/go2/go2_ee/go2_ee_config.py:20-27](). This means it trains on rough terrain with the standard Go2 robot parameters.

### Domain Randomization

[legged_gym/envs/go2/go2_ee/go2_ee_config.py:45-65]()

| Parameter | Value |
|---|---|
| `friction_range` | `[0.2, 1.7]` |
| `added_mass_range` | `[-1.0, 1.0]` kg |
| `push_interval_s` | 10 s |
| `max_push_vel_xy` | 1.0 m/s |
| `com_pos_*_range` | `[-0.03, 0.03]` m |
| `kp_range` | `[0.8, 1.2]` |
| `kd_range` | `[0.8, 1.2]` |
| Joint armature/friction/damping randomization | disabled |

---

## Configuration: `Go2EECfgPPO`

Defined in [legged_gym/envs/go2/go2_ee/go2_ee_config.py:67-83]().

### `policy` Subclass

| Parameter | Value | Notes |
|---|---|---|
| `critic_hidden_dims` | `[1024, 256, 128]` | Wider first layer due to large `num_privileged_obs` |
| `estimator_hidden_dims` | `[256, 128]` | Estimator MLP architecture |

Actor hidden dims are inherited from `LeggedRobotEECfgPPO` (default `[256, 256, 256]`).

### `algorithm` Subclass

| Parameter | Value | Notes |
|---|---|---|
| `estimator_lr` | `2e-4` | Separate learning rate for the estimator optimizer |
| `num_estimator_epochs` | `1` | Number of estimator update epochs per PPO update cycle |

### `runner` Subclass

| Parameter | Value |
|---|---|
| `run_name` | `"ee"` (suffix `_genesis`/`_isaacgym`/`_isaaclab` added based on `SIMULATOR`) |
| `experiment_name` | `"go2_rough"` |
| `save_interval` | 500 |
| `max_iterations` | 5000 |

---

## Training Components

### `ActorCriticEE`

Defined in [rsl_rl/modules/actor_critic_ee.py:13-142]().

**Diagram: ActorCriticEE Internal Data Flow**

```mermaid
flowchart LR
    EF["estimator_features\n(N, 900)"]
    CO["critic_observations\n(N, 870)"]

    subgraph "ActorCriticEE"
        EST["self.estimator\nLinear(900,256) → Linear(256,128) → Linear(128,24)"]
        CAT["torch.cat\n(features, estimated_labels)\n→ (N, 924)"]
        ACT["self.actor\nLinear(924,256) → ... → Linear(256,12)"]
        CRI["self.critic\nLinear(870,1024) → Linear(1024,256) → Linear(256,128) → Linear(128,1)"]
    end

    EF --> EST
    EST --> CAT
    EF --> CAT
    CAT --> ACT
    CO --> CRI

    ACT -->|"action distribution mean"| OUT1["actions"]
    CRI -->|"value"| OUT2["V(s)"]
```

Sources: [rsl_rl/modules/actor_critic_ee.py:13-83](), [rsl_rl/modules/actor_critic_ee.py:115-142]()

Key methods:

| Method | Inputs | Description |
|---|---|---|
| `update_distribution(estimator_features)` | `(N, 900)` | Runs estimator, concatenates output with features, feeds to actor, sets `self.distribution` |
| `act(estimator_features)` | `(N, 900)` | Samples from distribution |
| `act_inference(estimator_features)` | `(N, 900)` | Returns deterministic action mean (no sampling) |
| `evaluate(critic_observations)` | `(N, 870)` | Returns `V(s)` from critic MLP |

The actor's input dimension is `num_estimator_features + num_estimator_labels` = 900 + 24 = 924 [rsl_rl/modules/actor_critic_ee.py:35]().

---

### `EERunner`

Defined in [rsl_rl/runners/ee_runner.py:45-210](), extends `OnPolicyRunner`.

**Diagram: EERunner Training Loop**

```mermaid
sequenceDiagram
    participant ENV as "env (Go2EE)"
    participant ALG as "alg (PPO_EE)"
    participant AC as "actor_critic (ActorCriticEE)"

    Note over ENV,AC: Rollout collection (num_steps_per_env steps)
    ENV->>ENV: "get_observations()"
    ENV-->>ALG: "estimator_features, estimator_labels, privileged_obs"
    loop "for i in range(num_steps_per_env)"
        ALG->>AC: "act(estimator_features)"
        AC-->>ALG: "actions"
        ALG->>ENV: "step(actions)"
        ENV-->>ALG: "estimator_features, estimator_labels, privileged_obs, rewards, dones"
        ALG->>ALG: "process_env_step(rewards, dones, infos)"
    end

    Note over ENV,AC: Update
    ALG->>ALG: "compute_returns(critic_obs)"
    ALG->>ALG: "update()"
    ALG-->>ALG: "mean_value_loss, mean_surrogate_loss, mean_estimator_loss"
```

Sources: [rsl_rl/runners/ee_runner.py:75-138]()

The storage is initialized with shapes `[num_privileged_obs]`, `[num_estimator_features]`, `[num_estimator_labels]`, `[num_actions]` [rsl_rl/runners/ee_runner.py:71-73]().

Three scalar losses are logged to TensorBoard each iteration:

| TensorBoard Key | Source |
|---|---|
| `Loss/value_function` | Critic value loss |
| `Loss/surrogate` | PPO surrogate (clip) loss |
| `Loss/explicit estimation` | MSE between `estimator(features)` and `labels` |

---

## Comparison with Related Environments

| Aspect | go2_ee | go2_ts | go2_dreamwaq |
|---|---|---|---|
| Privileged info access at inference | None | None | None |
| History encoding strategy | Direct MLP estimator | History encoder + distillation | VAE encoder |
| Actor input | `[features ‖ estimated_labels]` | `[obs ‖ history_encoding]` | `[obs ‖ latent_z]` |
| Supervision signal for encoder/estimator | MSE vs ground-truth labels | MSE vs privileged encoder output | Reconstruction + KL + explicit estimation |
| Estimator output dimension | 24 (explicit quantities) | Latent space | Latent space + explicit dims |
| `num_estimator_features` config | 900 | — | — |

For the Teacher-Student architecture, see [4.2.3](#4.2.3) and [5.2](#5.2). For DreamWaQ, see [4.2.5](#4.2.5) and [5.4](#5.4).

---

## Inference Behavior

At deployment, only `act_inference(estimator_features)` is called [rsl_rl/modules/actor_critic_ee.py:135-142](). The flow is:

1. Maintain a rolling buffer of the last 20 single-step observations (the `estimator_features` tensor).
2. Pass the buffer through `self.estimator` to produce 24 estimated labels.
3. Concatenate features and estimated labels, pass through `self.actor` for actions.

The critic and `estimator_labels` ground-truth are not used at inference. The `PolicyExporterEE` wraps these two steps into an exportable TorchScript module; see [6.3](#6.3).

Sources: [rsl_rl/modules/actor_critic_ee.py:115-142](), [legged_gym/envs/go2/go2_ee/go2_ee_config.py:6-17]()

---

