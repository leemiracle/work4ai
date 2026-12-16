<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page Walk These Ways (go2_wtw) · fetched 2026-12-07 -->

# Walk These Ways (go2_wtw)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



The `GO2WTW` environment implements the Periodic Reward Framework from [Walk These Ways](https://arxiv.org/abs/2011.01387) for training the Unitree GO2 quadruped with parameterized gaits. It extends `LeggedRobot` by adding per-environment gait phase tracking (`phi`, `theta`), behavior parameter curriculum (gait period, foot clearance, base height, pitch), and periodic contact/swing rewards that enforce quadrupedal gait patterns (trot, pronk, pace, bound).

**Key components:**
- **Phase tracking**: `gait_time`, `phi`, `theta` buffers advance each step
- **Clock inputs**: 8-dim sinusoidal phase encoding in observation space
- **Behavior parameters**: 4 scalars (gait period, clearance, height, pitch) with curriculum
- **Periodic reward**: `_reward_quad_periodic_gait` penalizes foot contact/velocity based on phase

Related pages: Base GO2 ([4.2.1](#4.2.1)), Teacher-Student GO2 ([4.2.3](#4.2.3)), LeggedRobot lifecycle ([4.1](#4.1)).

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:1-519](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:1-118]()

---

## Class Structure and Registration

Task name: `"go2_wtw"`. Registered in `TASK_REGISTRY` via `@task_registry.register`.

**GO2WTW Class Hierarchy and Key Members**

```mermaid
classDiagram
    class LeggedRobot {
        +post_physics_step()
        +compute_observations()
        +reset_idx(env_ids)
        +_init_buffers()
        +_parse_cfg(cfg)
        +compute_reward()
        +check_termination()
    }
    class GO2WTW {
        <<Periodic Gait Tracking>>
        +theta: Tensor[N,4]
        +phi: Tensor[N,1]
        +gait_time: Tensor[N,1]
        +gait_period: Tensor[N,1]
        +clock_input: Tensor[N,8]
        +b_swing: Tensor[N,1]
        <<Behavior Parameters>>
        +base_height_target: Tensor[N,1]
        +foot_clearance_target: Tensor[N,1]
        +pitch_target: Tensor[N,1]
        +gait_period_range: List[2]
        +foot_clearance_target_range: List[2]
        +num_gaits: int
        <<History Buffers>>
        +obs_history: deque[frame_stack]
        +critic_history: deque[c_frame_stack]
        <<Lifecycle Overrides>>
        +post_physics_step()
        +compute_observations()
        +reset_idx(env_ids)
        <<Periodic Reward Framework>>
        +_calc_periodic_reward_obs()
        +_uniped_periodic_gait(foot_type)
        +_reward_quad_periodic_gait()
        <<Behavior Curriculum>>
        +_resample_behavior_params(env_ids)
        +_update_behavior_param_curriculum(env_ids)
        <<Additional Rewards>>
        +_reward_tracking_base_height()
        +_reward_tracking_orientation()
        +_reward_tracking_foot_clearance()
        +_reward_hip_pos()
    }
    class GO2WTWCfg {
        +env.num_single_obs=61
        +env.frame_stack=5
        +env.c_frame_stack=5
        +rewards.periodic_reward_framework
        +rewards.behavior_params_range
        +rewards.scales
        +domain_rand
        +commands
    }
    class GO2WTWCfgPPO {
        +runner.experiment_name="go2_wtw"
        +runner.run_name="wtw"
        +runner.max_iterations=5000
        +runner.save_interval=500
    }
    LeggedRobot <|-- GO2WTW
    LeggedRobotCfg <|-- GO2WTWCfg
    LeggedRobotCfgPPO <|-- GO2WTWCfgPPO
```

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:13-519](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:5-118]()

---

## Periodic Reward Framework

Each environment tracks a gait phase `phi ∈ [0, 1)` that cycles every `gait_period` seconds. Each leg has a phase offset `theta[i]` defining when it transitions between swing and stance.

### Gait Phase State Buffers

| Buffer | Shape | Init Value | Description |
|---|---|---|---|
| `gait_time` | `[N, 1]` | 0.0 | Elapsed time in current cycle (seconds) |
| `phi` | `[N, 1]` | 0.0 | Normalized phase `gait_time / gait_period` |
| `theta` | `[N, 4]` | `[0.0, 0.5, 0.5, 0.0]` | Per-leg offsets (FL, FR, RL, RR) for trot |
| `gait_period` | `[N, 1]` | mid-range | Cycle duration (seconds) |
| `clock_input` | `[N, 8]` | 0.0 | `[sin(φ_FL), sin(φ_FR), ..., cos(φ_FL), ...]` |
| `b_swing` | `[N, 1]` | `π` | Swing phase duration in radians (`0.5 × 2π`) |

Initialized in `_init_buffers()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:295-353]().

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:322-339]()

### Phase Advance and Clock Encoding

`gait_time` increments by `self.dt` each step. When `gait_time >= gait_period - dt/2`, it wraps to 0. This occurs in `post_physics_step()` after reward computation:

```python
self.gait_time += self.dt
is_over_limit = (self.gait_time >= (self.gait_period - self.dt / 2))
over_limit_indices = is_over_limit.nonzero(as_tuple=False).flatten()
self.gait_time[over_limit_indices] = 0.0
self.phi = self.gait_time / self.gait_period
```

Clock inputs are computed in `_calc_periodic_reward_obs()` after phase advance:

```python
for i in range(4):  # FL, FR, RL, RR
    self.clock_input[:, i] = torch.sin(2 * π * (self.phi + self.theta[:, i]))
    self.clock_input[:, i+4] = torch.cos(2 * π * (self.phi + self.theta[:, i]))
```

This creates an 8-dimensional sinusoidal encoding of each leg's effective phase `(phi + theta[i]) mod 1.0`.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:31-36](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:251-256]()

### Gait Patterns via Theta Offsets

Gait patterns are encoded in `theta` vectors. Config defines four patterns:

| Gait | `theta_fl_list[i]` | `theta_fr_list[i]` | `theta_rl_list[i]` | `theta_rr_list[i]` | Leg Pairing |
|------|-------------------|-------------------|-------------------|-------------------|-------------|
| Trot | 0.0 | 0.5 | 0.5 | 0.0 | Diagonal (FL+RR, FR+RL) |
| Pronk | 0.0 | 0.0 | 0.0 | 0.0 | All synchronized |
| Pace | 0.5 | 0.0 | 0.5 | 0.0 | Lateral (FL+RL, FR+RR) |
| Bound | 0.0 | 0.0 | 0.5 | 0.5 | Fore/hind (FL+FR, RL+RR) |

Gait selection happens in `_resample_behavior_params()`:

```python
selected_idx = torch.randint(0, self.num_gaits, (1,), device=self.device)
self.theta[env_ids, 0] = self.cfg.rewards.periodic_reward_framework.theta_fl_list[selected_idx]
# ... (repeat for FR, RL, RR)
```

`num_gaits` starts at 1 (trot only) and increments via curriculum up to 4. Pronk and bound gaits get `foot_clearance_target` clamped to minimum to avoid unrealistic clearance demands.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:62-66](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:204-218](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:374-375]()

---

## Step Execution Flow

`post_physics_step()` override interleaves phase advancement with the standard RL step cycle. Key detail: rewards use pre-advance phase; observations use post-advance phase (one-step lookahead).

**Function Call Sequence in `post_physics_step()`**

```mermaid
flowchart TD
    A["self.episode_length_buf += 1<br/>self.common_step_counter += 1"]
    B["self.simulator.post_physics_step()"]
    C["self._post_physics_step_callback()<br/>(calls _resample_behavior_params<br/>every resampling_time=5s)"]
    D["self.check_termination()"]
    E["self.compute_reward()<br/>(uses current phi, theta)"]
    F["self.gait_time += self.dt<br/>if gait_time >= gait_period:<br/>  gait_time = 0<br/>self.phi = gait_time / gait_period"]
    G["env_ids = self.reset_buf.nonzero()<br/>self.reset_idx(env_ids)<br/>(zeros gait_time, phi for reset envs)"]
    H["self._calc_periodic_reward_obs()<br/>(computes clock_input from phi)"]
    I["self.compute_observations()<br/>(stacks obs with clock_input)"]
    J["self.llast_actions = self.last_actions<br/>self.last_actions = self.actions"]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
    I --> J
```

**Phase Timing**:
- Line 28: `compute_reward()` evaluates rewards using phase state from previous step
- Lines 31-36: Phase advances after rewards computed
- Line 40: `_calc_periodic_reward_obs()` computes clock from new phase
- Line 43: Observation includes updated clock

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:15-51]()

---

## Observation Space

Actor observation: `num_observations = 305` (61-dim single frame × 5 frames). Critic observation: `num_privileged_obs = 495` (99-dim × 5 frames).

### Actor Observation Construction (`compute_observations`)

Built in [legged_gym/envs/go2/go2_wtw/go2_wtw.py:56-70]():

| Slice | Source | Dim | Noise |
|---|---|---|---|
| `[0:3]` | `self.commands[:, :3] * self.commands_scale` | 3 | ✗ |
| `[3:6]` | `self.simulator.projected_gravity` | 3 | ✓ |
| `[6:9]` | `self.simulator.base_ang_vel * self.obs_scales.ang_vel` | 3 | ✓ |
| `[9:21]` | `(self.simulator.dof_pos - default_dof_pos) * obs_scales.dof_pos` | 12 | ✓ |
| `[21:33]` | `self.simulator.dof_vel * self.obs_scales.dof_vel` | 12 | ✓ |
| `[33:45]` | `self.actions` (previous actions) | 12 | ✗ |
| `[45:53]` | `self.clock_input` (sin/cos of 4 leg phases) | 8 | ✗ |
| `[53]` | `self.gait_period` | 1 | ✗ |
| `[54]` | `self.base_height_target` | 1 | ✗ |
| `[55]` | `self.foot_clearance_target` | 1 | ✗ |
| `[56]` | `self.pitch_target` | 1 | ✗ |
| `[57:61]` | `self.theta` (FL, FR, RL, RR offsets) | 4 | ✗ |
| **Total** | | **61** | |

Noise vector (`_get_noise_scale_vec()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:265-293]()) zeros out commands, actions, and gait-related elements; applies `noise_level * noise_scales.*` to proprioceptive states.

Frame stacking via `deque`:
```python
self.obs_history.append(obs_now)  # obs_now has noise added
self.obs_buf = torch.cat([self.obs_history[i] for i in range(5)], dim=-1)
```

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:53-111](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:265-293](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:6-16]()

### Privileged Observation (Critic)

Critic buffer constructed in [legged_gym/envs/go2/go2_wtw/go2_wtw.py:77-94](). Adds 38 privileged elements to the 61-dim base observation, then stacks 5 frames: `495 = 99 × 5`.

**Privileged Elements (38 total)**:

| Element | Source | Dim |
|---|---|---|
| Base linear velocity | `self.simulator.base_lin_vel * obs_scales.lin_vel` | 3 |
| Push velocity (xy) | `self.simulator._rand_push_vels[:, :2]` | 2 |
| Added mass | `self.simulator._added_base_mass` | 1 |
| Friction coefficient | `self.simulator._friction_values` | 1 |
| CoM bias | `self.simulator._base_com_bias` | 3 |
| PD gain scale (P) | `self.simulator._kp_scale` | 12 |
| PD gain scale (D) | `self.simulator._kd_scale` | 12 |
| Expected contact (per leg) | `self.exp_C_frc_fl/fr/rl/rr` | 4 |

`exp_C_frc_*` are computed in `_uniped_periodic_gait()` and stored as class attributes. They encode the expected foot contact state (−1 for swing, 0 for stance) based on current phase.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:77-94]()

---

## Behavior Parameters and Curriculum

Four scalar parameters randomize gait style and body posture. Included in observation space (indices 53-60) for policy conditioning.

### Parameter Ranges and Initialization

Parsed in `_parse_cfg()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:354-375]():

| Parameter | Config Range | Initial Sampling Range | Buffer |
|---|---|---|---|
| `gait_period` | [0.3, 0.6] s | [0.45, 0.45] s (midpoint) | `self.gait_period` |
| `foot_clearance_target` | [0.04, 0.12] m | [0.04, 0.04] m (min) | `self.foot_clearance_target` |
| `base_height_target` | [0.2, 0.34] m | [0.27, 0.27] m (midpoint) | `self.base_height_target` |
| `pitch_target` | [−0.3, 0.3] rad | [0.0, 0.0] (midpoint) | `self.pitch_target` |

**Resampling Schedule**:
1. **Episode reset**: `reset_idx() → _resample_behavior_params(env_ids)` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:125-126]()
2. **Mid-episode**: Every `resampling_time = 5.0` s via `_post_physics_step_callback()` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:258-263]()

**Gait-specific constraints** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:212-218]():
- Pronk (theta = `[0, 0, 0, 0]`): `foot_clearance_target` clamped to minimum
- Bound (theta = `[0, 0, 0.5, 0.5]`): `foot_clearance_target` clamped to minimum

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:180-218](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:354-375]()

---

### Curriculum Progression

`_update_behavior_param_curriculum(env_ids)` [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247]() called when command curriculum triggers (every `max_episode_length` steps). Widens sampling ranges based on reward thresholds.

**Curriculum Update Logic**

```mermaid
flowchart TB
    A["mean_reward = episode_sums[env_ids] / max_episode_length"]
    
    A --> B{"mean_reward > 0.8 × scales.quad_periodic_gait?<br/>(threshold: 1.2)"}
    B -->|Yes| C["gait_period_range[0] -= 0.05 (≥ 0.3)<br/>gait_period_range[1] += 0.05 (≤ 0.6)<br/>num_gaits = min(num_gaits+1, 4)"]
    
    A --> D{"mean_reward > 0.9 × scales.tracking_base_height?<br/>(threshold: 0.54)"}
    D -->|Yes| E["base_height_target_range[0] -= 0.02 (≥ 0.2)<br/>base_height_target_range[1] += 0.02 (≤ 0.34)"]
    
    A --> F{"mean_reward > 0.8 × scales.tracking_foot_clearance?<br/>(threshold: 0.72)"}
    F -->|Yes| G["foot_clearance_target_range[0] -= 0.01 (≥ 0.04)<br/>foot_clearance_target_range[1] += 0.01 (≤ 0.12)"]
    
    A --> H{"mean_reward > 0.9 × scales.tracking_orientation?<br/>(threshold: 0.54)"}
    H -->|Yes| I["pitch_target_range[0] -= 0.05 (≥ -0.3)<br/>pitch_target_range[1] += 0.05 (≤ 0.3)"]
```

**Gait Unlock Sequence**: `num_gaits` starts at 1. As `quad_periodic_gait` reward threshold is met:
1. `num_gaits = 1`: Trot only
2. `num_gaits = 2`: Trot, Pronk
3. `num_gaits = 3`: Trot, Pronk, Pace
4. `num_gaits = 4`: All gaits (Trot, Pronk, Pace, Bound)

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:374-375]()

---

## Reward Functions

### `_reward_quad_periodic_gait` — Periodic Gait Enforcement

Sums per-leg penalties via `_uniped_periodic_gait(foot_type)`, then exponentiates. Scale: `1.5`.

**Per-Leg Computation in `_uniped_periodic_gait()`**

```mermaid
flowchart TD
    A["foot_type ∈ {FL, FR, RL, RR}"]
    A --> B["q_frc = ||contact_forces[foot]||<br/>q_spd = ||feet_vel[foot]||"]
    A --> C["phi_eff = (phi + theta[foot]) mod 1.0<br/>phi_eff *= 2π (radians)"]
    
    C --> D{"gait_function_type?"}
    
    D -->|step| E["if phi_eff ∈ [0, π):<br/>  exp_C_frc = -1, exp_C_spd = 0<br/>elif phi_eff ∈ [π, 2π):<br/>  exp_C_frc = 0, exp_C_spd = -1"]
    
    D -->|smooth| F["Use vonmises.cdf with kappa=20<br/>to compute soft indicators<br/>(complex logic in lines 415-448)"]
    
    E --> G["return exp_C_spd × q_spd + exp_C_frc × q_frc"]
    F --> G
    
    B --> G
    
    G --> H["_reward_quad_periodic_gait:<br/>sum all 4 legs, return exp(sum)"]
```

**Step Mode Logic** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:455-467]():
- Swing phase (`phi_eff ∈ [0, π)`): Penalize contact (`exp_C_frc = -1`), ignore velocity
- Stance phase (`phi_eff ∈ [π, 2π)`): Penalize velocity (`exp_C_spd = -1`), ignore contact

**Smooth Mode** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:415-454](): Uses von Mises CDF for soft phase boundaries, with implementation trick to match paper reward curve.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:377-484](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:56-59]()

### Additional Reward Functions

WTW-specific rewards defined in [legged_gym/envs/go2/go2_wtw/go2_wtw.py:486-519]():

| Function | Formula | Scale | Config Param |
|---|---|---|---|
| `_reward_tracking_base_height` | `exp(-(base_height - target)² / σ²)` | 0.6 | `base_height_tracking_sigma = 0.01` |
| `_reward_tracking_orientation` | `exp(-(roll² + (pitch - target)²) / σ²)` | 0.6 | `euler_tracking_sigma = 0.1` |
| `_reward_tracking_foot_clearance` | `exp(-∑(∥v_xy∥ × (z - target)²) / σ²)` | 0.9 | `foot_clearance_tracking_sigma = 0.01` |
| `_reward_hip_pos` | `∑(hip_pos - default_hip_pos)²` | −1.0 | — |

**Foot clearance weighting**: Height error multiplied by `||feet_vel[:, :, :2]||` (horizontal speed norm) so penalty applies primarily during swing phase when foot is moving.

**Inherited rewards** from `LeggedRobot` [legged_gym/envs/base/legged_robot.py]():
- `_reward_tracking_lin_vel` (1.0)
- `_reward_tracking_ang_vel` (0.5)
- `_reward_dof_pos_limits` (−10.0)
- `_reward_collision` (−1.0)
- `_reward_action_rate` (−0.01)
- `_reward_lin_vel_z` (−0.5)
- `_reward_ang_vel_xy` (−0.05)
- `_reward_dof_vel` (−5e-4)
- `_reward_dof_acc` (−2e-7)
- `_reward_torques` (−2e-4)

Total of 17 reward components. Configured with `only_positive_rewards = True`, so negative totals are clipped to 0.

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw.py:486-519](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:26-54]()

---

## Configuration Reference

### `GO2WTWCfg.env`

| Parameter | Value | Description |
|---|---|---|
| `num_envs` | 4096 | Parallel environment count |
| `num_single_obs` | 61 | Single-frame observation size |
| `frame_stack` | 5 | Policy observation history frames |
| `num_observations` | 305 | Total actor input (`61 × 5`) |
| `single_num_privileged_obs` | 99 | Single-frame critic observation size |
| `c_frame_stack` | 5 | Critic observation history frames |
| `num_privileged_obs` | 495 | Total critic input (`99 × 5`) |
| `num_actions` | 12 | DOF targets |

### `GO2WTWCfg.rewards.periodic_reward_framework`

| Parameter | Value | Description |
|---|---|---|
| `gait_function_type` | `"step"` | Swing/stance indicator type |
| `kappa` | 20 | Von Mises concentration (smooth mode only) |
| `b_swing` | 0.5 | Fraction of cycle that is swing phase |
| `theta_fl_list` | `[0.0, 0.0, 0.5, 0.0]` | FL phase offsets for trot/pronk/pace/bound |
| `theta_fr_list` | `[0.5, 0.0, 0.0, 0.0]` | FR phase offsets |
| `theta_rl_list` | `[0.5, 0.0, 0.5, 0.5]` | RL phase offsets |
| `theta_rr_list` | `[0.0, 0.0, 0.0, 0.5]` | RR phase offsets |

### `GO2WTWCfg.rewards.behavior_params_range`

| Parameter | Value | Description |
|---|---|---|
| `resampling_time` | 5.0 s | Interval between mid-episode behavior param resampling |
| `gait_period_range` | [0.3, 0.6] s | Final range after full curriculum |
| `foot_clearance_target_range` | [0.04, 0.12] m | Final range after full curriculum |
| `base_height_target_range` | [0.2, 0.34] m | Final range after full curriculum |
| `pitch_target_range` | [−0.3, 0.3] rad | Final range after full curriculum |

### `GO2WTWCfg.domain_rand`

| Parameter | Value |
|---|---|
| `friction_range` | [0.2, 1.7] |
| `added_mass_range` | [−1.0, 1.0] kg |
| `max_push_vel_xy` | 1.0 m/s |
| `com_pos_*_range` | ±0.03 m |
| `kp_range` / `kd_range` | [0.8, 1.2] scale factors |

### `GO2WTWCfgPPO.runner`

| Parameter | Value |
|---|---|
| `experiment_name` | `"go2_wtw"` |
| `run_name` | `"wtw"` (+ simulator suffix) |
| `max_iterations` | 5000 |
| `save_interval` | 500 |

Sources: [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:5-117]()

---

