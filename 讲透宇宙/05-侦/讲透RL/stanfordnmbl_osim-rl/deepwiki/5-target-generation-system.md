<!-- source: DeepWiki mcp.deepwiki.com · repo stanfordnmbl/osim-rl · page 5 Target Generation System · fetched 2026-12-07 -->

# Target Generation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/_docs/nips2019/environment.md](docs/_docs/nips2019/environment.md)
- [docs/_docs/nips2019/fig/Google Logo.png](docs/_docs/nips2019/fig/Google Logo.png)
- [docs/_docs/nips2019/fig/human_model.png](docs/_docs/nips2019/fig/human_model.png)
- [docs/_docs/nips2019/fig/nvidia_logo.png](docs/_docs/nips2019/fig/nvidia_logo.png)
- [docs/_docs/nips2019/submission.md](docs/_docs/nips2019/submission.md)
- [docs/_docs/nips2019/track_ML.md](docs/_docs/nips2019/track_ML.md)
- [docs/_docs/nips2019/track_NM.md](docs/_docs/nips2019/track_NM.md)
- [envs/target/test_v_tgt.py](envs/target/test_v_tgt.py)
- [envs/target/v_tgt_field.py](envs/target/v_tgt_field.py)
- [examples/sim_L2M2019_controller1.py](examples/sim_L2M2019_controller1.py)
- [examples/sim_L2M2019_randomrun.py](examples/sim_L2M2019_randomrun.py)
- [osim/env/osim.py](osim/env/osim.py)

</details>



## Purpose and Scope

The Target Generation System provides dynamic velocity target fields for navigation and locomotion tasks in the osim-rl environment. This system generates 2D velocity vector fields that guide the agent toward target locations, creating curriculum-based training scenarios with increasing complexity. The system is primarily used by the NeurIPS 2019 Learn to Move challenge environment.

For information about how rewards are calculated based on velocity deviations, see [L2M2019 Reward Structure](#6.1). For details on how targets integrate into the observation space, see [L2M2019Env (NeurIPS 2019)](#4.1).

---

## System Architecture

The Target Generation System is built around a class hierarchy with three main components:

```mermaid
graph TB
    VTgtField["VTgtField<br/>(Orchestrator)"]
    VTgt0["VTgt0<br/>(Base Class)"]
    VTgtSink["VTgtSink<br/>(Sink-based Navigation)"]
    VTgtConst["VTgtConst<br/>(Constant Velocity)"]
    
    VTgtField -->|"creates and manages"| VTgt0
    VTgt0 -->|"inherits"| VTgtSink
    VTgt0 -->|"inherits"| VTgtConst
    
    VTgtField -->|"version=0"| VTgtConst
    VTgtField -->|"version=1,2,3"| VTgtSink
    
    L2M2019Env["L2M2019Env<br/>(Environment)"]
    L2M2019Env -->|"instantiates in __init__"| VTgtField
    L2M2019Env -->|"calls update() each step"| VTgtField
    L2M2019Env -->|"reads v_tgt_field"| VTgtField
```

**Key Responsibilities:**

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `VTgtField` | High-level orchestration, version management, target achievement detection | `reset()`, `update()`, `get_vtgt()` |
| `VTgt0` | Common infrastructure for grid generation and coordinate transformations | `create_map()`, `get_vtgt_field_local()`, `_generate_grid()` |
| `VTgtSink` | Generates velocity fields that converge to sink points (targets) | `create_vtgt_sink()`, `_set_sink_vtgt_amp()` |
| `VTgtConst` | Generates constant velocity fields for simple forward motion | `create_vtgt_const()` |

**Sources:** [envs/target/v_tgt_field.py:1-372](), [osim/env/osim.py:492-496]()

---

## Target Field Versions

The system provides four versions with increasing difficulty, creating a curriculum from simple forward motion to complex omnidirectional navigation:

```mermaid
graph LR
    v0["Version 0<br/>Constant Forward<br/>Velocity"]
    v1["Version 1<br/>Forward Sinks<br/>0° only"]
    v2["Version 2<br/>±90° Sinks<br/>(Round 1)"]
    v3["Version 3<br/>360° Sinks<br/>(Round 2)"]
    
    v0 -->|"increasing difficulty"| v1
    v1 -->|"increasing difficulty"| v2
    v2 -->|"increasing difficulty"| v3
```

### Version Configuration Table

| Version | Description | Target Direction Range | Velocity Range (m/s) | Target Distance (m) | Max New Targets | Used In |
|---------|-------------|------------------------|----------------------|---------------------|-----------------|---------|
| 0 | Constant forward velocity | N/A | [1.4, 0] fixed | N/A | 1 | Tutorial |
| 1 | Forward sinks only | 0° (forward only) | [0.8, 1.8] | [5, 7] | ∞ | Training |
| 2 | Right hemisphere | [-90°, +90°] | [0.8, 1.8] | [5, 7] | ∞ | Round 1 |
| 3 | Full omnidirectional | [-180°, +180°] | [0.8, 1.8] | [5, 7] | 2 | Round 2 |

**Key Parameters by Version:**

- **`v_amp`**: Target velocity magnitude (version 0 only)
- **`v_amp_rng`**: Range of velocity magnitudes for dynamic variation (versions 1-3)
- **`rng_p_sink_r_th`**: Polar coordinates defining where targets can spawn (distance range, angle range)
- **`r_target`**: Proximity threshold (0.3m) for target achievement
- **`n_new_target`**: Maximum number of new targets that can be generated during an episode

**Sources:** [envs/target/v_tgt_field.py:14-56](), [docs/_docs/nips2019/environment.md:77-78]()

---

## VTgtField Main Class

The `VTgtField` class serves as the primary interface and orchestrator for the target generation system.

### Initialization and Configuration

```mermaid
graph TB
    init["__init__(visualize, version, dt, seed)"]
    reset["reset(version, seed, pose_agent)"]
    
    init -->|"sets up"| params["Core Parameters<br/>dt, visualize, seed"]
    reset -->|"creates"| vtgt_obj["vtgt_obj<br/>(VTgtConst or VTgtSink)"]
    reset -->|"generates"| first_target["First Target<br/>(random position)"]
    reset -->|"initializes"| state["State Variables<br/>t, i, i_target, t_target"]
```

**Core State Variables:**

| Variable | Type | Purpose |
|----------|------|---------|
| `t` | float | Current simulation time (seconds) |
| `i` | int | Current step count |
| `i_target` | int | Number of targets achieved so far |
| `t_target` | float | Time accumulated at current target (for achievement detection) |
| `pose_agent` | ndarray[3] | Agent position: [x, y, theta] |
| `p_sink` | ndarray[2] | Current target position in global coordinates |
| `vtgt_obj` | VTgt0 subclass | Active target field generator |

**Sources:** [envs/target/v_tgt_field.py:60-148]()

---

## Update Loop and Target Management

The `update()` method is called every simulation step to manage target achievement and field updates:

```mermaid
graph TB
    update["update(pose)"]
    update --> check_prox["Check Proximity<br/>||p_sink - pose[0:2]|| < r_target"]
    
    check_prox -->|"inside"| accum["Accumulate Time<br/>t_target += dt"]
    check_prox -->|"outside"| reset_time["Reset Time<br/>t_target = 0"]
    
    accum --> check_achieve["Check Achievement<br/>t_target > t0_target<br/>AND i_target <= n_new_target"]
    
    check_achieve -->|"achieved"| gen_new["Generate New Target<br/>random r, theta<br/>create_vtgt_sink()"]
    check_achieve -->|"not yet"| continue["Continue"]
    
    gen_new --> update_state["i_target++<br/>t_target = 0<br/>flag = 1"]
    continue --> get_field["get_vtgt_field_local(pose)"]
    update_state --> get_field
    
    get_field --> return["Return (v_tgt_field, flag)"]
    
    style update fill:#f9f9f9
    style gen_new fill:#e8f4f8
    style return fill:#f0f0f0
```

**Target Achievement Logic:**

1. **Proximity Check**: Distance from agent to target must be less than `r_target` (0.3m)
2. **Time Accumulation**: Agent must remain within proximity threshold for duration `t0_target` (randomly sampled from [2, 4] seconds)
3. **New Target Generation**: 
   - Polar coordinates: radius from `rng_p_sink_r_th[0]` (5-7m), angle from `rng_p_sink_r_th[1]` (version-dependent)
   - Cumulative path angle: `path_th += del_p_sink_th` to bias toward forward motion
   - Cartesian conversion: `p_sink += [cos(path_th)*r, sin(path_th)*r]`

**Sources:** [envs/target/v_tgt_field.py:161-219]()

---

## Base Class: VTgt0

The `VTgt0` base class provides common infrastructure for coordinate grid management and transformations.

### Grid Generation

The system uses a 2D grid for both the global map and local observations:

**Grid Parameters:**

| Parameter | Global Map | Local Observation |
|-----------|------------|-------------------|
| Range (x, y) | `rng_xy0`: [-20, 20] m each | `rng_get`: [-5, 5] m each |
| Resolution | `res_map`: 2 points/meter | `res_get`: computed for 11×11 grid |
| Total Points | Variable (typically ~80×80) | Fixed 11×11 = 121 points |

```mermaid
graph LR
    global["Global Map<br/>rng_xy: [-20,20]×[-20,20]<br/>res_map: 2 points/m"]
    local["Local Observation<br/>rng_get: [-5,5]×[-5,5]<br/>11×11 grid"]
    
    agent["Agent Pose<br/>[x, y, theta]"]
    
    global -->|"interpolate at"| query["Query Points"]
    agent -->|"defines"| query
    query -->|"rotate by -theta"| local
```

**Grid Generation Implementation:**

The `_generate_grid()` method creates coordinate meshgrids:

```
xo = 0.5 * (rng_xy[0,0] + rng_xy[0,1])  # center x
x_del = (rng_xy[0,1] - xo) * res[0]      # scaled half-width
grid = mgrid[-x_del:x_del+1, -y_del:y_del+1]  # create meshgrid
grid[0] = grid[0]/res[0] + xo            # rescale to actual coordinates
```

**Sources:** [envs/target/v_tgt_field.py:230-261]()

---

## Coordinate Transformations

The system performs transformations between global (world) and local (body-relative) coordinate frames:

```mermaid
graph TB
    subgraph "Global Frame (World)"
        global_map["Global Map<br/>vtgt[0]: x velocities<br/>vtgt[1]: y velocities"]
        global_pose["Agent Pose<br/>(x, y, theta)"]
    end
    
    subgraph "Transformation"
        query["Generate Query Grid<br/>11×11 points in body frame"]
        rotate_pos["Rotate to Global<br/>x' = cos(θ)x - sin(θ)y + x_agent<br/>y' = sin(θ)x + cos(θ)y + y_agent"]
        interp["Interpolate vtgt at<br/>(x', y') positions"]
        rotate_vel["Rotate to Body Frame<br/>vx = cos(-θ)vx' - sin(-θ)vy'<br/>vy = sin(-θ)vx' + cos(-θ)vy'"]
    end
    
    subgraph "Local Frame (Body-Relative)"
        local_field["Local Field<br/>11×11×2 array<br/>observation input"]
    end
    
    global_map --> interp
    global_pose --> rotate_pos
    query --> rotate_pos
    rotate_pos --> interp
    interp --> rotate_vel
    rotate_vel --> local_field
```

**Implementation Details:**

The `get_vtgt_field_local()` method performs these transformations:

1. **Generate local query grid**: 11×11 grid from [-5, 5] m in body frame
2. **Transform query points to global**: Apply rotation `theta` and translation `(x, y)`
3. **Interpolate velocities**: Use `vtgt_interp_x()` and `vtgt_interp_y()` (scipy.interpolate.interp2d)
4. **Transform velocities to body frame**: Apply inverse rotation `-theta`

The resulting 11×11×2 array becomes part of the observation space (242 values total).

**Sources:** [envs/target/v_tgt_field.py:270-308](), [osim/env/osim.py:668-685]()

---

## VTgtSink: Sink-Based Navigation Targets

The `VTgtSink` class generates velocity fields that converge toward sink points, creating navigation tasks:

### Sink Field Generation

```mermaid
graph TB
    create["create_vtgt_sink(p_sink, d_sink, v_amp_rng, v_phase0)"]
    
    create --> orient["Set Orientations<br/>vtgt = -(p - p_sink)<br/>point toward sink"]
    orient --> amp["Set Amplitudes<br/>_set_sink_vtgt_amp()"]
    
    amp --> far["Far from Sink<br/>d > d_sink + d_dec<br/>v = v_amp_rng[1]"]
    amp --> approach["Approaching Sink<br/>d_dec < d < d_sink + d_dec<br/>v = sinusoidal variation"]
    amp --> near["Near Sink<br/>d < d_dec<br/>v = linear decay"]
    
    far --> normalize["Normalize<br/>vtgt *= v_amp / ||vtgt||"]
    approach --> normalize
    near --> normalize
    
    normalize --> interp["Create Interpolators<br/>vtgt_interp_x<br/>vtgt_interp_y"]
```

**Amplitude Calculation:**

The velocity magnitude varies based on distance to the sink:

| Distance Region | Formula | Purpose |
|----------------|---------|---------|
| `d > d_sink + d_dec` | `v = v_amp_rng[1]` (max velocity) | Full speed approach |
| `d_dec < d < d_sink + d_dec` | `v = 0.5*Δv*sin(φ + 2πd/d_sink) + v_mean` | Smooth variation |
| `d < d_dec` (1 meter) | `v = d * v_amp0` | Linear deceleration |

Where:
- `v_amp_rng = [0.8, 1.8]` m/s for versions 1-3
- `v_phase0` is randomly sampled from [-π, π] for variation
- `d_dec = 1` meter (deceleration zone)

**Sources:** [envs/target/v_tgt_field.py:311-350]()

---

## VTgtConst: Constant Velocity Fields

The `VTgtConst` class provides simple constant velocity fields for basic locomotion:

```mermaid
graph TB
    create["create_vtgt_const(v_tgt)"]
    create --> fill_x["Fill vtgt[0] with v_tgt[0]"]
    create --> fill_y["Fill vtgt[1] with v_tgt[1]"]
    fill_x --> interp["Create Interpolators"]
    fill_y --> interp
    
    note["Version 0 Default:<br/>v_tgt = [1.4, 0] m/s<br/>(forward motion only)"]
```

The constant velocity field is spatially uniform across the entire map. Version 0 uses `v_tgt = [1.4, 0]` m/s by default, encouraging steady forward locomotion at human walking speed.

**Sources:** [envs/target/v_tgt_field.py:353-371]()

---

## Integration with L2M2019Env

The target system integrates tightly with the L2M2019 environment:

```mermaid
graph TB
    subgraph "Environment Initialization"
        init["L2M2019Env.__init__(difficulty, seed)"]
        init --> create_vtgt["self.vtgt = VTgtField(visualize, version=difficulty, dt, seed)"]
        init --> space["self.obs_vtgt_space = vtgt.vtgt_space<br/>[-10, 10] × 242"]
    end
    
    subgraph "Episode Reset"
        reset["env.reset(seed, init_pose)"]
        reset --> reset_vtgt["vtgt.reset(version=difficulty, seed)"]
        reset --> get_pose["Extract pelvis pose<br/>[x, -z, yaw]"]
        reset --> first_update["v_tgt_field, flag = vtgt.update(pose)"]
        reset --> store["Store in state_desc['v_tgt_field']"]
    end
    
    subgraph "Simulation Step"
        step["env.step(action)"]
        step --> integrate["osim_model.integrate()"]
        integrate --> update_foot["update_footstep()"]
        update_foot --> get_pose2["Extract new pose"]
        get_pose2 --> update_vtgt["v_tgt_field, flag = vtgt.update(pose)"]
        update_vtgt --> reward["get_reward()<br/>(uses v_body vs v_tgt)"]
    end
    
    init --> reset
    reset --> step
```

**Key Integration Points:**

1. **Initialization** [osim/env/osim.py:492-496]():
   - `VTgtField` instantiated with `version=difficulty` (0-3)
   - Observation space extended with `obs_vtgt_space`

2. **Reset** [osim/env/osim.py:500-546]():
   - `vtgt.reset()` generates first target
   - Pose extracted: `[body_pos.x, -body_pos.z, ground_pelvis.yaw]`
   - Initial field stored in `state_desc['v_tgt_field']`

3. **Step** [osim/env/osim.py:559-578]():
   - Pose updated after physics integration
   - `vtgt.update()` called with new pose
   - Returns `flag_new_v_tgt_field` (1 when target achieved, 0 otherwise)

4. **Observation** [osim/env/osim.py:677-685]():
   - Field flattened: `v_tgt = np.ndarray.flatten(obs_dict['v_tgt_field'])`
   - First 242 values of 339-dimensional observation vector

**Sources:** [osim/env/osim.py:492-578](), [osim/env/osim.py:677-711]()

---

## Target Achievement and Bonus Rewards

The system provides signals for target achievement that trigger bonus rewards in Round 2:

### Achievement Detection Flow

```mermaid
graph TB
    update["vtgt.update(pose)"]
    update --> check_dist["Distance Check<br/>||p_sink - pose[0:2]|| < 0.3m"]
    
    check_dist -->|"inside"| accum_time["t_target += dt"]
    check_dist -->|"outside"| reset_timer["t_target = 0"]
    
    accum_time --> check_duration["Duration Check<br/>t_target > t0_target<br/>(2-4 seconds)"]
    
    check_duration -->|"yes"| check_count["Count Check<br/>i_target <= n_new_target"]
    check_duration -->|"no"| flag_false["flag = 0"]
    
    check_count -->|"yes"| generate["Generate New Target<br/>i_target++<br/>flag = 1"]
    check_count -->|"no (max reached)"| flag_false
    
    reset_timer --> flag_false
    flag_false --> return_field["Return (field, 0)"]
    generate --> return_field2["Return (new_field, 1)"]
```

### Round 2 Bonus Reward

When `flag_new_v_tgt_field = 1` in Round 2 (difficulty=3), the agent receives a large task bonus:

**Reward Calculation:**

- **Normal footstep reward**: Based on duration, velocity deviation, and effort
- **Target achievement bonus**: +500 points (first time reaching target)
- **Maximum achievements**: 2 targets per episode (25 seconds)

The bonus is awarded in the `get_reward_2()` method when the simulation ends successfully and targets were achieved.

**Achievement Timing:**

| Parameter | Value | Purpose |
|-----------|-------|---------|
| `r_target` | 0.3 m | Proximity threshold for "at target" |
| `t0_target` | [2, 4] sec (random) | Required dwell time |
| `n_new_target` | 2 (v3), ∞ (v1-2) | Max new targets per episode |
| Bonus points | 500 | Per target (Round 2 only) |

**Sources:** [envs/target/v_tgt_field.py:161-190](), [osim/env/osim.py:825-883]()

---

## Configuration Parameters Reference

### VTgtField Constructor Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `visualize` | bool | True | Enable matplotlib visualization |
| `version` | int | 1 | Target version (0-3) |
| `dt` | float | 0.01 | Simulation timestep (seconds) |
| `dt_visualize` | float | 0.5 | Visualization update interval |
| `seed` | int | None | Random seed for reproducibility |

### Version-Specific Parameters

**Stored in `ver` dictionary:**

| Parameter | v0 | v1 | v2 | v3 |
|-----------|----|----|----|----|
| `res_map` | [2, 2] | [2, 2] | [2, 2] | [2, 2] |
| `rng_xy0` | [-20, 20] × 2 | [-20, 20] × 2 | [-20, 20] × 2 | [-20, 20] × 2 |
| `rng_get` | [-5, 5] × 2 | [-5, 5] × 2 | [-5, 5] × 2 | [-5, 5] × 2 |
| `v_amp` | [1.4, 0] | N/A | N/A | N/A |
| `v_amp_rng` | N/A | [0.8, 1.8] | [0.8, 1.8] | [0.8, 1.8] |
| `rng_p_sink_r_th` | N/A | [5,7] × [0,0] | [5,7] × [-π/2,π/2] | [5,7] × [-π,π] |
| `r_target` | N/A | 0.3 | 0.3 | 0.3 |
| `n_new_target` | 1 | ∞ | ∞ | 2 |

All distances in meters, angles in radians.

**Sources:** [envs/target/v_tgt_field.py:11-56]()

---

## Visualization System

When `visualize=True`, the system creates real-time matplotlib plots:

```mermaid
graph LR
    subgraph "Global View (Top)"
        global_plot["Quiver Plot<br/>Full velocity field<br/>Agent trajectory"]
    end
    
    subgraph "Local View (Bottom)"
        local_plot["Quiver Plot<br/>Body-relative field<br/>Agent at (0,0)"]
    end
    
    update_loop["update() called<br/>every dt"]
    update_loop -->|"every dt_visualize"| refresh["Refresh plots<br/>Add agent position<br/>Update quivers"]
    
    refresh --> global_plot
    refresh --> local_plot
```

**Visualization Components:**

- **Global map** (top subplot): Shows full velocity field with agent trajectory as black dots
- **Local map** (bottom subplot): Shows 11×11 body-relative field, agent always at origin
- **Update frequency**: Controlled by `dt_visualize` (default 0.5s) to avoid slowing simulation
- **Quiver colors**: Scaled by velocity magnitude `R = sqrt(U² + V²)`

**Testing the visualization:**

```bash
python -m envs.target.test_v_tgt
```

This script runs a 25-second simulation with the target visualization enabled.

**Sources:** [envs/target/v_tgt_field.py:118-217](), [envs/target/test_v_tgt.py:1-40]()

---

