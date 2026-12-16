<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page Constraints as Terminations (go2_cat) · fetched 2026-12-07 -->

# Constraints as Terminations (go2_cat)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2.py](legged_gym/envs/go2/go2.py)
- [legged_gym/envs/go2/go2_config.py](legged_gym/envs/go2/go2_config.py)

</details>



## Purpose and Scope

This page documents the `Go2CaT` environment and its supporting `ConstraintManager` utility, which together implement the *Constraints as Terminations* (CaT) training method for the Unitree Go2 quadruped. CaT replaces explicit penalty reward terms for constraint violations with stochastic episode terminations whose probability scales with the magnitude of the violation.

This environment builds directly on the Teacher-Student architecture described in [4.2.3](#4.2.3). For details on the base observation structure, privileged observation buffers, and the PPO_TS training algorithm used alongside this environment, see [5.2](#5.2). For a description of the shared `LeggedRobotTS` base class, see [4.1](#4.1).

---

## Class and File Overview

| Symbol | File | Role |
|---|---|---|
| `Go2CaT` | `legged_gym/envs/go2/go2_cat/go2_cat.py` | Environment class; overrides `post_physics_step`, `compute_reward`, adds `compute_constraints_cat` |
| `Go2CaTCfg` | `legged_gym/envs/go2/go2_cat/go2_cat_config.py` | Configuration; extends `Go2TSCfg`; adds `constraints` nested class |
| `Go2CaTCfgPPO` | `legged_gym/envs/go2/go2_cat/go2_cat_config.py` | PPO configuration; mirrors `Go2TSCfgPPO` with CaT-specific run name |
| `ConstraintManager` | `legged_gym/utils/constraint_manager.py` | Stateful utility; converts per-step boolean/float violations into per-environment termination probabilities |

**Inheritance:**

```mermaid
graph TD
    LeggedRobot["LeggedRobot"]
    LeggedRobotTS["LeggedRobotTS"]
    Go2CaT["Go2CaT"]
    LeggedRobot --> LeggedRobotTS
    LeggedRobotTS --> Go2CaT
```

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:1-17]()

---

## Per-Step Control Flow

**Title: Go2CaT post_physics_step execution order**

```mermaid
flowchart TD
    A["post_physics_step()"]
    B["simulator.post_physics_step()"]
    C["_post_physics_step_callback()"]
    D["check_termination()"]
    E["compute_constraints_cat()"]
    F["compute_reward()"]
    G["reset_idx(env_ids)"]
    H["compute_observations()"]

    A --> B --> C --> D --> E --> F --> G --> H
```

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:106-133]()

The key insertion relative to the base class is that `compute_constraints_cat()` runs **between** `check_termination()` and `compute_reward()`, so that `self.cstr_prob` is populated before rewards are clipped.

---

## Constraint Classification

`compute_constraints_cat()` [legged_gym/envs/go2/go2_cat/go2_cat.py:135-215]() evaluates nine constraints, split into three categories that differ in their `max_p` ceiling passed to `ConstraintManager.add()`.

### Soft Constraints (`max_p = soft_p`, default 0.25)

| Name | Condition |
|---|---|
| `torque` | Any joint torque exceeds `torque_limits` |
| `dof_vel` | Any joint velocity exceeds `dof_vel_limits` |
| `action_rate` | Any `(action - last_action) / dt` exceeds `constraints.limits.action_rate` |
| `base_height` | Mean base height relative to terrain below `constraints.limits.min_base_height` |

### Hard Constraints (`max_p = 1.0`)

| Name | Condition |
|---|---|
| `collision` | Contact force on penalized links exceeds 10 N |
| `feet_stumble` | Horizontal contact force on any foot exceeds 4× its vertical component |
| `dof_pos` | Any DOF position is simultaneously below lower **and** above upper limit |
| `base_orientation` | `projected_gravity[:, 2]` exceeds `constraints.limits.max_projected_gravity` |

### Style Constraints (`max_p = soft_p`, default 0.25)

| Name | Condition |
|---|---|
| `stand_still` | Any DOF velocity exceeds 4.0 rad/s when command norm < 0.1 |

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:140-210]()

---

## ConstraintManager: Termination Probability Computation

**Title: ConstraintManager.add() data flow**

```mermaid
flowchart LR
    V["constraint tensor\n(num_envs, 1)"]
    CM["constraint_max = constraint.max(dim=0)"]
    RM["running_maxes[name]\n= tau * running_max + (1-tau) * constraint_max"]
    MASK["mask = constraint > 0.0"]
    PROB["probs[mask] = min_p + clamp(constraint / running_max) * (max_p - min_p)"]
    STORE["self.probs[name]"]

    V --> CM --> RM
    V --> MASK
    RM --> PROB
    MASK --> PROB
    PROB --> STORE
```

Sources: [legged_gym/utils/constraint_manager.py:23-65]()

### Key Methods

| Method | Signature | Description |
|---|---|---|
| `add` | `add(name, constraint, max_p)` | Registers a violation tensor; updates Polyak-averaged running maximum; writes per-env probability to `self.probs[name]` |
| `get_probs` | `get_probs() -> Tensor` | Concatenates all constraint probability tensors and returns element-wise maximum across constraints, shape `(num_envs,)` |
| `log_all` | `log_all(episode_sums)` | Writes binary violation indicators to `episode_sums` under keys `cstr_<name>` |
| `reset` | `reset()` | Clears `self.probs`; running maxima are **not** cleared (they are persistent across episodes) |

### Polyak-Averaged Running Maximum

```
running_max[name]_t = τ · running_max[name]_{t-1} + (1 − τ) · batch_max_t
```

Where `τ = cfg.constraints.tau_constraint` (default `0.95`). This acts as an exponential moving average of the worst-observed violation magnitude, used to normalise per-environment violations into `[0, 1]` before scaling to `[min_p, max_p]`.

Sources: [legged_gym/utils/constraint_manager.py:44-51]()

---

## Reward Clipping via `cstr_prob`

After all reward terms are summed in `compute_reward()`, the total reward is scaled by `(1 - cstr_prob)` and clipped to be non-negative:

```
rew_buf = clip(rew_buf * (1.0 - cstr_prob), min=0)
```

This means:
- An environment with no active constraint violations (`cstr_prob = 0`) receives its full reward.
- An environment violating a hard constraint (`cstr_prob = 1.0`) receives zero reward.
- Soft violations partially suppress the reward, proportional to their relative violation magnitude.

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:217-238]()

---

## Initialisation and Buffer Setup

`__init__` [legged_gym/envs/go2/go2_cat/go2_cat.py:12-17]() calls `_prepare_constraints()` only when `cfg.constraints.enable == "cat"`. The `init_done` flag guards `compute_constraints_cat()` so that it is a no-op during parent class initialisation.

`_prepare_constraints()` [legged_gym/envs/go2/go2_cat/go2_cat.py:242-245]() initialises:
- `self.constraint["soft_p"]` from `cfg.constraints.soft_p`
- `self.constraint_manager = ConstraintManager(tau=cfg.constraints.tau_constraint, min_p=0.0)`

`_init_buffers()` [legged_gym/envs/go2/go2_cat/go2_cat.py:247-250]() adds:
- `self.cstr_prob` — float tensor of shape `(num_envs,)`, initialised to zero

The mean `cstr_prob` is exported to `extras["episode"]["cstr_probs"]` inside `reset_idx()` [legged_gym/envs/go2/go2_cat/go2_cat.py:101-104]().

---

## Configuration Reference

### `Go2CaTCfg.constraints`

[legged_gym/envs/go2/go2_cat/go2_cat_config.py:28-36]()

| Parameter | Default | Description |
|---|---|---|
| `enable` | `"cat"` | Activates CaT path in `post_physics_step` and `compute_reward` |
| `tau_constraint` | `0.95` | Polyak decay rate for `running_maxes` in `ConstraintManager` |
| `soft_p` | `0.25` | Maximum termination probability for soft and style constraints |
| `limits.action_rate` | `100.0` | Threshold for `(Δaction / dt)` to trigger `action_rate` soft constraint |
| `limits.max_projected_gravity` | `-0.1` | `projected_gravity[:, 2]` above this value triggers `base_orientation` hard constraint |
| `limits.min_base_height` | `0.25` | Mean base height below this (in metres) triggers `base_height` soft constraint |

### `Go2CaTCfg.rewards.scales` (notable changes from `Go2TSCfg`)

[legged_gym/envs/go2/go2_cat/go2_cat_config.py:14-26]()

| Scale | Value | Notes |
|---|---|---|
| `dof_pos_limits` | `0.0` | Disabled; replaced by CaT `dof_pos` hard constraint |
| `collision` | `0.0` | Disabled; replaced by CaT `collision` hard constraint |
| `dof_pos_stand_still` | `0.0` | Disabled; replaced by CaT `stand_still` style constraint |
| `lin_vel_z` | `-1.0` | Retained as reward penalty |
| `orientation` | `-0.5` | Retained as reward penalty |
| `hip_pos` | `-0.2` | Retained |
| `foot_clearance` | `0.2` | Retained |

The pattern is clear: constraints that the CaT mechanism covers are zeroed out as reward terms to avoid double-penalisation.

---

## Observation Structure

`compute_observations()` [legged_gym/envs/go2/go2_cat/go2_cat.py:19-99]() builds the same actor observation buffer as `Go2TS` (45 elements: 3 commands + 3 gravity + 3 angular velocity + 12 DOF position + 12 DOF velocity + 12 actions). The critic and privileged observation buffers differ slightly:

**Title: Go2CaT observation buffer composition**

```mermaid
block-beta
    columns 1
    block:obs_buf["obs_buf (45)"]
        commands["commands[:, :3] (3)"]
        gravity["projected_gravity (3)"]
        ang_vel["base_ang_vel (3)"]
        dof_pos["dof_pos - default (12)"]
        dof_vel["dof_vel (12)"]
        actions["actions (12)"]
    end
    block:critic_obs["critic_obs_buf"]
        obs_ref["obs_buf (45)"]
        dr_info["domain_randomization_info (37 with armature/friction/damping)"]
        contact["link_contact_states (12, optional)"]
        heights["measured_heights (optional)"]
    end
    block:priv_obs["privileged_obs_buf"]
        dr_ref["domain_randomization_info"]
        height_feet["height_around_feet (flattened)"]
        normals["normal_vector_around_feet"]
        contact2["link_contact_states (optional)"]
    end
```

Sources: [legged_gym/envs/go2/go2_cat/go2_cat.py:19-99]()

Note: `Go2CaT`'s `domain_randomization_info` extends the `Go2TS` version with three additional terms: `_joint_armature`, `_joint_friction`, and `_joint_damping` [legged_gym/envs/go2/go2_cat/go2_cat.py:30-43]().

---

## Debug Logging

When `cfg.env.debug_cstr_violation` is `True`, `compute_constraints_cat()` accumulates per-constraint violation counts in `self.cstr_violation` [legged_gym/envs/go2/go2_cat/go2_cat.py:181-193]().

Per-constraint episode-level violation rates are always written to `episode_sums` via `constraint_manager.log_all(self.episode_sums)` [legged_gym/envs/go2/go2_cat/go2_cat.py:212](), producing keys `cstr_torque`, `cstr_dof_vel`, `cstr_action_rate`, etc., which are visible in the training logger.

---

## Summary: CaT vs. Standard Reward Penalties

| Aspect | Standard penalty | CaT |
|---|---|---|
| Mechanism | Negative reward term with fixed scale | Stochastic termination probability |
| Constraint coverage | Baked into reward function | Explicit constraint classification |
| Hard constraint effect | Bounded by reward scale | Can fully suppress reward (`max_p=1.0`) |
| Soft constraint effect | Fixed penalty | Scales with violation magnitude relative to recent worst case |
| Running statistics | None | Polyak-averaged `running_maxes` in `ConstraintManager` |
| Reward modification | Additive | Multiplicative: `rew *= (1 - cstr_prob)` |

---

