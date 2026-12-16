<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 6 Reward Functions · fetched 2026-12-07 -->

# Reward Functions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/faq.md](docs/_docs/faq.md)
- [docs/_docs/models/advanced.md](docs/_docs/models/advanced.md)
- [docs/_docs/models/index.md](docs/_docs/models/index.md)
- [docs/_docs/models/interface.md](docs/_docs/models/interface.md)
- [docs/_docs/nips2018/evaluation.md](docs/_docs/nips2018/evaluation.md)
- [docs/_docs/nips2018/index.md](docs/_docs/nips2018/index.md)
- [docs/_docs/nips2018/submission.md](docs/_docs/nips2018/submission.md)
- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [docs/_docs/training.md](docs/_docs/training.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



This page documents the reward calculation system across all environments in osim-rl, with primary focus on the `L2M2019Env` reward structure used in the NeurIPS 2019 challenge. For information about target generation that affects velocity-based rewards, see [Target Generation System](#5). For environment-specific observation spaces and action spaces, see [Environments Reference](#4).

## Overview

The reward system in osim-rl varies by environment and is designed to encourage biomechanically realistic locomotion while achieving task objectives. The most sophisticated implementation is in `L2M2019Env`, which uses a multi-component reward structure that evaluates step-level behavior rather than instantaneous actions, mimicking how human locomotion is naturally evaluated.

**Key Design Principles:**
- **Step-based evaluation**: Rewards accumulate over complete footsteps rather than per timestep
- **Multi-objective**: Balances survival, task completion, energy efficiency, and movement quality
- **Round-specific**: Different reward structures for Round 1 (basic locomotion) and Round 2 (navigation with targets)

## Reward Architecture

The following diagram shows the overall reward calculation flow in `L2M2019Env`:

```mermaid
graph TB
    subgraph "State Updates (per timestep)"
        step["step()"]
        update_footstep["update_footstep()"]
        state_desc["get_state_desc()"]
        
        step --> update_footstep
        step --> state_desc
    end
    
    subgraph "Reward Calculation"
        get_reward["get_reward()"]
        difficulty{"difficulty == 3?"}
        get_reward_1["get_reward_1()<br/>Round 1"]
        get_reward_2["get_reward_2()<br/>Round 2"]
        
        get_reward --> difficulty
        difficulty -->|No| get_reward_1
        difficulty -->|Yes| get_reward_2
    end
    
    subgraph "Reward Components"
        R_alive["R_alive<br/>Survival reward<br/>+0.1 per step"]
        R_step["R_step<br/>Footstep rewards"]
        R_target["R_target<br/>Target bonus<br/>(Round 2 only)"]
        
        get_reward_1 --> R_alive
        get_reward_1 --> R_step
        
        get_reward_2 --> R_alive
        get_reward_2 --> R_step
        get_reward_2 --> R_target
    end
    
    subgraph "Accumulation State"
        d_reward["d_reward dict<br/>Tracks accumulated values"]
        footstep["footstep dict<br/>Tracks step detection"]
        
        R_step -.-> d_reward
        update_footstep --> footstep
    end
    
    state_desc --> get_reward
    footstep --> get_reward
```

**Sources:** [osim/env/osim.py:741-872]()

## Round-Specific Configurations

The reward function switches behavior based on the `difficulty` parameter:

| Parameter | Round 1 | Round 2 |
|-----------|---------|---------|
| `difficulty` | 2 | 3 |
| Time limit | 10 seconds (1000 steps) | 25 seconds (2500 steps) |
| Target velocity | Right-side only | Omnidirectional (360°) |
| Velocity weight | `w_v_tgt = 1` | `w_v_tgt_R2 = 3` |
| Target bonus | Not applicable | 500 points (up to 2x) |
| Success condition | Survive 10s | Reach targets & survive 25s |

**Sources:** [osim/env/osim.py:448-460](), [docs/_docs/nips2019/environment.md:40-68]()

## Component 1: Survival Reward (R_alive)

The survival reward provides a constant baseline incentive to remain upright:

$$R_{alive} = \sum_{i} r_{alive}$$

where $r_{alive} = 0.1$ per timestep.

**Implementation:**
```python
# From L2M2019Env.get_reward_1() and get_reward_2()
reward += self.d_reward['alive']  # 0.1 added each step
```

**Purpose:** Encourages solutions that prioritize staying alive over short-term gains. Over a 10-second Round 1 trial, this contributes 100 points of baseline reward.

**Termination Condition:** The episode ends when `pelvis height < 0.6m`, preventing further survival rewards.

**Sources:** [osim/env/osim.py:741-753](), [osim/env/osim.py:774-776](), [osim/env/osim.py:833-835]()

## Component 2: Footstep Detection

Footstep detection triggers the calculation of step-based rewards. Detection uses ground reaction forces (GRF):

```mermaid
graph LR
    subgraph "Footstep State Tracking"
        footstep_dict["footstep dict"]
        n["n: step count"]
        new["new: boolean flag"]
        r_contact["r_contact: right foot"]
        l_contact["l_contact: left foot"]
        
        footstep_dict --> n
        footstep_dict --> new
        footstep_dict --> r_contact
        footstep_dict --> l_contact
    end
    
    subgraph "Detection Logic"
        state["state_desc['forces']"]
        foot_r["foot_r GRF"]
        foot_l["foot_l GRF"]
        threshold["Threshold:<br/>-0.05 × MASS × G"]
        
        state --> foot_r
        state --> foot_l
        foot_r --> threshold
        foot_l --> threshold
    end
    
    subgraph "State Transition"
        prev_contact["Previous contact state"]
        curr_contact["Current contact state"]
        transition["New contact detected?"]
        
        prev_contact --> transition
        curr_contact --> transition
        transition -->|Yes| increment["n += 1<br/>new = True"]
        transition -->|No| keep["new = False"]
    end
    
    threshold --> curr_contact
    r_contact --> prev_contact
    l_contact --> prev_contact
```

**Detection Algorithm:**
1. Read vertical GRF for each foot from `state_desc['forces']['foot_r'][1]` and `foot_l[1]`
2. Contact detected if: $GRF_y < -0.05 \times MASS \times G$ (upward force exceeds 5% body weight)
3. New footstep occurs on transition from no-contact to contact for either foot
4. Increment `footstep['n']` and set `footstep['new'] = True`

**Sources:** [osim/env/osim.py:590-603](), [osim/env/osim.py:372-375]()

## Component 3: Footstep Rewards (R_step)

Footstep rewards are calculated when `footstep['new'] == True`:

$$R_{step} = \sum_{step_i} (w_{step} \cdot r_{step} - w_{vel} \cdot c_{vel} - w_{eff} \cdot c_{eff})$$

### Sub-Component 3.1: Step Duration Reward

$$r_{step} = \Delta t_{step_i} = \sum_{i \in step_i} \Delta t_i$$

This is the time duration of the completed footstep, accumulated in `d_reward['footstep']['del_t']`.

**Implementation:**
```python
# Accumulated each timestep
self.d_reward['footstep']['del_t'] += dt  # dt = 0.01 sec

# Applied when footstep detected
reward_footstep_0 = self.d_reward['weight']['footstep'] * self.d_reward['footstep']['del_t']
```

**Weight:** $w_{step} = 10$

**Rationale:** Prevents solutions from avoiding steps or taking unnaturally tiny steps. Longer step durations earn proportionally more reward.

**Sources:** [osim/env/osim.py:785](), [osim/env/osim.py:797-799](), [osim/env/osim.py:748]()

### Sub-Component 3.2: Velocity Deviation Cost

$$c_{vel} = \left\| \sum_{i \in step_i} (v_{pel} - v_{tgt}) \Delta t_i \right\|$$

This penalizes deviation from target velocity, averaged over the footstep duration:

**Calculation Flow:**
```mermaid
graph TB
    pelvis_pos["Pelvis position<br/>body_pos['pelvis']"]
    pelvis_vel["Pelvis velocity<br/>body_vel['pelvis']"]
    
    vtgt_field["VTgtField.get_vtgt()<br/>Target velocity at position"]
    
    deviation["v_body - v_tgt"]
    accumulate["Integrate over step:<br/>del_v += (v_body - v_tgt) × dt"]
    
    on_footstep["On footstep detection"]
    cost["cost = w_vel × ||del_v||"]
    
    pelvis_pos --> vtgt_field
    vtgt_field --> deviation
    pelvis_vel --> deviation
    
    deviation --> accumulate
    accumulate --> on_footstep
    on_footstep --> cost
```

**Weights:**
- Round 1: $w_{vel} = 1$
- Round 2: $w_{vel} = 3$ (stricter velocity tracking)

**Implementation:**
```python
# Per timestep accumulation
p_body = [state_desc['body_pos']['pelvis'][0], -state_desc['body_pos']['pelvis'][2]]
v_body = [state_desc['body_vel']['pelvis'][0], -state_desc['body_vel']['pelvis'][2]]
v_tgt = self.vtgt.get_vtgt(p_body).T

self.d_reward['footstep']['del_v'] += (v_body - v_tgt) * dt

# On footstep
reward_footstep_v = -self.d_reward['weight']['v_tgt'] * np.linalg.norm(self.d_reward['footstep']['del_v']) / self.LENGTH0
```

**Sources:** [osim/env/osim.py:788-793](), [osim/env/osim.py:805](), [osim/env/osim.py:750-751](), [osim/env/osim.py:869]()

### Sub-Component 3.3: Effort Cost

$$c_{eff} = \sum_{i \in step_i} \sum_{m}^{muscles} A_m^2 \Delta t_i$$

This penalizes muscle activation squared (modeling metabolic cost):

**Implementation:**
```python
# Per timestep accumulation
ACT2 = 0
for muscle in sorted(state_desc['muscles'].keys()):
    ACT2 += np.square(state_desc['muscles'][muscle]['activation'])

self.d_reward['effort'] += ACT2 * dt
self.d_reward['footstep']['effort'] += ACT2 * dt

# On footstep
reward_footstep_e = -self.d_reward['weight']['effort'] * self.d_reward['footstep']['effort']
```

**Weight:** $w_{eff} = 1$

**Rationale:** Encourages energy-efficient gaits. Squared activation penalizes high activations more than proportionally.

**Sources:** [osim/env/osim.py:778-783](), [osim/env/osim.py:808](), [osim/env/osim.py:749]()

## Component 4: Target Bonus (R_target) - Round 2 Only

In Round 2 (`difficulty=3`), reaching and staying near velocity targets awards a large bonus:

**Conditions:**
1. `flag_new_v_tgt_field == True` (returned from `VTgtField.update()`)
2. Model stays within `r_target = 0.3m` of sink for `t0_target = 2-4` seconds (randomized)
3. Maximum 2 bonuses per episode (`n_new_target = 2`)

**Bonus Value:** 500 points per target reached

**Mechanism:**
```python
# In get_reward_2()
flag_success = (not self.is_done()  # model did not fall
    and (self.osim_model.istep >= self.spec.timestep_limit)  # reached end
    and self.footstep['n'] > 5)  # took more than 5 footsteps

if self.footstep['new'] or flag_success:
    # ... calculate footstep rewards ...
    
    # Add target bonus if flag was set
    if self.flag_new_v_tgt_field:
        reward += 500
```

**Note:** The actual implementation appears to award the bonus when the target is reached (via `flag_new_v_tgt_field` from `VTgtField`), not explicitly in the reward function code shown.

**Sources:** [osim/env/osim.py:855-872](), [envs/target/v_tgt_field.py:169-190](), [docs/_docs/nips2019/environment.md:63-66]()

## Reward Initialization

The reward tracking state is initialized at the start of each episode:

```mermaid
graph TB
    reset["reset()"]
    init_reward["init_reward()"]
    init_reward_1["init_reward_1()"]
    
    reset --> init_reward
    init_reward --> init_reward_1
    
    subgraph "d_reward Structure"
        weights["weight dict:<br/>footstep: 10<br/>effort: 1<br/>v_tgt: 1<br/>v_tgt_R2: 3"]
        alive["alive: 0.1"]
        effort["effort: 0"]
        footstep_dict["footstep dict:<br/>effort: 0<br/>del_t: 0<br/>del_v: 0"]
    end
    
    init_reward_1 --> weights
    init_reward_1 --> alive
    init_reward_1 --> effort
    init_reward_1 --> footstep_dict
    
    subgraph "Footstep State"
        n["n: 0"]
        new["new: False"]
        r_contact["r_contact: 1"]
        l_contact["l_contact: 1"]
    end
    
    reset --> n
    reset --> new
    reset --> r_contact
    reset --> l_contact
```

**Sources:** [osim/env/osim.py:741-759](), [osim/env/osim.py:497-505]()

## Complete Reward Calculation Flow

The following diagram shows the complete execution flow:

```mermaid
stateDiagram-v2
    [*] --> reset
    
    reset --> init_structures: Initialize d_reward,<br/>footstep dicts
    
    init_structures --> step_loop: Begin episode
    
    step_loop --> integrate: Apply action,<br/>advance simulation
    
    integrate --> update_footstep: Check GRFs
    
    update_footstep --> check_contact: Contact detected?
    
    check_contact --> new_footstep: Yes (transition)
    check_contact --> continue: No
    
    new_footstep --> set_flag: footstep['new'] = True<br/>footstep['n'] += 1
    continue --> no_flag: footstep['new'] = False
    
    set_flag --> get_reward
    no_flag --> get_reward
    
    get_reward --> add_alive: reward += 0.1
    
    add_alive --> accumulate: Accumulate ACT²,<br/>del_t, del_v
    
    accumulate --> check_new: footstep['new']?
    
    check_new --> calc_footstep: Yes
    check_new --> return_reward: No
    
    calc_footstep --> r_step_0: +w_step × del_t
    r_step_0 --> r_step_v: -w_vel × ||del_v||
    r_step_v --> r_step_e: -w_eff × effort
    r_step_e --> reset_accum: Reset del_t,<br/>del_v, effort
    
    reset_accum --> check_success: Check success<br/>(Round 2)
    
    check_success --> add_bonus: flag_new_v_tgt_field?
    check_success --> return_reward: No bonus
    
    add_bonus --> bonus: reward += 500
    bonus --> return_reward
    
    return_reward --> check_done: done or<br/>time_limit?
    
    check_done --> [*]: Yes
    check_done --> step_loop: No
```

**Sources:** [osim/env/osim.py:559-578](), [osim/env/osim.py:761-823](), [osim/env/osim.py:825-872]()

## Implementation Reference

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `init_reward()` | [osim/env/osim.py:741-742]() | Entry point for reward initialization |
| `init_reward_1()` | [osim/env/osim.py:744-759]() | Initializes `d_reward` dictionary structure |
| `get_reward()` | [osim/env/osim.py:761-764]() | Routes to Round 1 or Round 2 implementation |
| `get_reward_1()` | [osim/env/osim.py:766-823]() | Round 1 reward calculation (difficulty ≠ 3) |
| `get_reward_2()` | [osim/env/osim.py:825-872]() | Round 2 reward calculation (difficulty = 3) |
| `update_footstep()` | [osim/env/osim.py:590-603]() | Detects new footsteps from GRF |

### Key Constants

| Constant | Value | Location | Description |
|----------|-------|----------|-------------|
| `MASS` | 75.165 kg | [osim/env/osim.py:373]() | Total body mass |
| `G` | 9.80665 m/s² | [osim/env/osim.py:374]() | Gravitational acceleration |
| `LENGTH0` | 1.0 m | [osim/env/osim.py:376]() | Normalization constant for velocities |
| `d_reward['alive']` | 0.1 | [osim/env/osim.py:753]() | Per-step survival reward |
| `d_reward['weight']['footstep']` | 10 | [osim/env/osim.py:748]() | Step duration weight |
| `d_reward['weight']['effort']` | 1 | [osim/env/osim.py:749]() | Effort cost weight |
| `d_reward['weight']['v_tgt']` | 1 | [osim/env/osim.py:750]() | Velocity deviation weight (Round 1) |
| `d_reward['weight']['v_tgt_R2']` | 3 | [osim/env/osim.py:751]() | Velocity deviation weight (Round 2) |

**Sources:** [osim/env/osim.py:367-396](), [osim/env/osim.py:741-759]()

## Other Environment Reward Functions

### ProstheticsEnv (NIPS 2018)

The `ProstheticsEnv` uses a simpler distance-based reward:

$$reward = 9 - |v_x - 3|^2$$

where $v_x$ is the horizontal velocity of the pelvis. The trial terminates if pelvis height drops below 0.6m or after 300 timesteps (3 seconds). This reward structure encourages maintaining a target velocity of 3 m/s.

**Sources:** [docs/_docs/nips2018/evaluation.md:15-19]()

### L2RunEnv (NIPS 2017)

The `L2RunEnv` rewards distance traveled per timestep:

$$reward = distance\_traveled$$

This simple formulation encourages forward locomotion without explicit velocity targets.

**Sources:** [docs/_docs/models/index.md:23-32]()

### Arm2DEnv (Tutorial)

The `Arm2DEnv` uses negative distance to target:

$$reward = -distance\_from\_target$$

The objective is to reach a randomly positioned target that changes every 3 seconds.

**Sources:** [docs/_docs/models/index.md:7-21]()

## Design Considerations

### Why Step-Based Evaluation?

Human locomotion naturally varies velocity within each step cycle. Instantaneous velocity penalties would incorrectly penalize this natural variation. By accumulating deviations over complete footsteps and averaging, the reward allows for within-step velocity fluctuations while still enforcing step-averaged velocity tracking.

### Why Squared Activation Cost?

Metabolic energy expenditure in muscles scales approximately quadratically with activation. This physiologically-motivated cost function encourages solutions that use lower, sustained activations rather than brief, high-intensity activations.

### Success Bonus Timing

In Round 1, a small bonus (+10) is awarded at successful completion to avoid penalizing solutions that terminate mid-step. In Round 2, the target bonuses (+500 each) dominate the reward structure, creating a clear hierarchical objective: reach targets first, optimize movement quality second.

**Sources:** [osim/env/osim.py:817-821](), [docs/_docs/nips2019/environment.md:47-56]()

---

