<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 7 Curriculum Learning · fetched 2026-12-07 -->

# Curriculum Learning

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw.py](legged_gym/envs/go2/go2_wtw/go2_wtw.py)
- [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py](legged_gym/envs/go2/go2_wtw/go2_wtw_config.py)

</details>



## Purpose and Scope

This document describes the three-level curriculum learning system implemented in LeggedGym-Ex. Curriculum learning progressively increases task difficulty as the agent demonstrates competence, enabling more efficient learning of complex locomotion behaviors.

The system implements three independent but complementary curriculum mechanisms:
1. **Terrain Curriculum**: Progressively increases terrain difficulty based on locomotion distance
2. **Command Curriculum**: Expands velocity command ranges based on tracking performance
3. **Behavior Parameter Curriculum**: Widens gait parameter ranges (Walk These Ways specific)

For general environment architecture, see [Environment System](#2.2). For domain randomization (a complementary robustness technique), see [Domain Randomization](#6).

---

## Curriculum System Architecture

The curriculum learning system is integrated into the environment reset cycle and operates at two different timescales:

```mermaid
graph TB
    subgraph "Environment Step Cycle"
        Step["step(actions)"]
        Physics["simulator.step()"]
        PostPhysics["post_physics_step()"]
        CheckTerm["check_termination()"]
        ComputeRew["compute_reward()"]
        ResetCheck{"reset_buf.nonzero()"}
        ResetIdx["reset_idx(env_ids)"]
        
        Step --> Physics
        Physics --> PostPhysics
        PostPhysics --> CheckTerm
        CheckTerm --> ComputeRew
        ComputeRew --> ResetCheck
        ResetCheck -->|"env_ids"| ResetIdx
        ResetCheck -->|"continue"| Return["return obs, rew, done"]
    end
    
    subgraph "Curriculum Updates in reset_idx()"
        TerrainCheck{"cfg.terrain.curriculum?"}
        TerrainUpdate["_update_terrain_curriculum(env_ids)"]
        
        CmdCheck{"cfg.commands.curriculum?<br/>AND<br/>common_step_counter % max_episode_length == 0"}
        CmdUpdate["_update_command_curriculum(env_ids)"]
        
        BehaviorUpdate["_update_behavior_param_curriculum(env_ids)<br/>(WTW only)"]
        
        Resample["_resample_commands(env_ids)<br/>_reset_dofs(env_ids)<br/>_reset_root_states(env_ids)"]
        
        ResetIdx --> TerrainCheck
        TerrainCheck -->|"True"| TerrainUpdate
        TerrainCheck -->|"False"| CmdCheck
        TerrainUpdate --> CmdCheck
        CmdCheck -->|"True"| CmdUpdate
        CmdCheck -->|"False"| Resample
        CmdUpdate --> BehaviorUpdate
        BehaviorUpdate --> Resample
    end
    
    subgraph "Curriculum State"
        TerrainLevels["simulator.terrain_levels<br/>(per-env)"]
        CommandRanges["command_ranges<br/>{'lin_vel_x': [min, max], ...}<br/>(global)"]
        BehaviorRanges["gait_period_range<br/>base_height_target_range<br/>foot_clearance_target_range<br/>pitch_target_range<br/>(global)"]
    end
    
    TerrainUpdate -.updates.-> TerrainLevels
    CmdUpdate -.updates.-> CommandRanges
    BehaviorUpdate -.updates.-> BehaviorRanges
```

**Key Observations:**

- **Terrain curriculum** updates per-environment on every reset
- **Command curriculum** updates globally, but only every `max_episode_length` steps to avoid excessive updates
- **Behavior parameter curriculum** (WTW-specific) updates globally with command curriculum
- All curricula use reward-based progression metrics to determine when to advance

**Sources:** [legged_gym/envs/base/legged_robot.py:95-143]()

---

## Curriculum Decision Logic

The three curriculum types use different metrics and update mechanisms:

```mermaid
graph TD
    subgraph "Terrain Curriculum (Per-Environment)"
        TerrainReset["Environment Reset<br/>env_id"]
        CalcDist["distance = ||base_pos - env_origin||"]
        MoveUpCheck{"distance ><br/>env_length/2?"}
        MoveDownCheck{"distance <<br/>commanded_dist * 0.5?"}
        
        MoveUp["terrain_levels[env_id] += 1<br/>move to harder terrain"]
        MoveDown["terrain_levels[env_id] -= 1<br/>move to easier terrain"]
        StaySame["terrain_levels[env_id]<br/>unchanged"]
        
        UpdateOrigin["Update env_origins[env_id]<br/>to new terrain position"]
        
        TerrainReset --> CalcDist
        CalcDist --> MoveUpCheck
        MoveUpCheck -->|"Yes"| MoveUp
        MoveUpCheck -->|"No"| MoveDownCheck
        MoveDownCheck -->|"Yes"| MoveDown
        MoveDownCheck -->|"No"| StaySame
        
        MoveUp --> UpdateOrigin
        MoveDown --> UpdateOrigin
        StaySame --> UpdateOrigin
    end
    
    subgraph "Command Curriculum (Global)"
        CmdReset["Periodic Check<br/>(every max_episode_length steps)"]
        CalcTracking["avg_tracking_reward =<br/>mean(episode_sums['tracking_lin_vel'])"]
        ThreshCheck{"avg_tracking_reward ><br/>threshold * reward_scale?"}
        
        ExpandRange["command_ranges['lin_vel_x'][0] -= 0.5<br/>command_ranges['lin_vel_x'][1] += 0.5<br/>clip to [-max_curriculum, max_curriculum]"]
        NoExpand["command_ranges unchanged"]
        
        CmdReset --> CalcTracking
        CalcTracking --> ThreshCheck
        ThreshCheck -->|"Yes (>80%)"| ExpandRange
        ThreshCheck -->|"No"| NoExpand
    end
    
    subgraph "Behavior Param Curriculum (Global, WTW Only)"
        BehaviorReset["Periodic Check<br/>(with command curriculum)"]
        
        GaitCheck{"quad_periodic_gait<br/>reward > 80%?"}
        HeightCheck{"tracking_base_height<br/>reward > 90%?"}
        ClearanceCheck{"tracking_foot_clearance<br/>reward > 80%?"}
        OrientCheck{"tracking_orientation<br/>reward > 90%?"}
        
        ExpandGait["gait_period_range ±0.05<br/>num_gaits += 1 (max 4)"]
        ExpandHeight["base_height_target_range ±0.02"]
        ExpandClearance["foot_clearance_target_range ±0.01"]
        ExpandOrient["pitch_target_range ±0.05"]
        
        BehaviorReset --> GaitCheck
        BehaviorReset --> HeightCheck
        BehaviorReset --> ClearanceCheck
        BehaviorReset --> OrientCheck
        
        GaitCheck -->|"Yes"| ExpandGait
        HeightCheck -->|"Yes"| ExpandHeight
        ClearanceCheck -->|"Yes"| ExpandClearance
        OrientCheck -->|"Yes"| ExpandOrient
    end
```

**Sources:** [legged_gym/envs/base/legged_robot.py:255-273](), [legged_gym/envs/base/legged_robot.py:344-356](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247]()

---

## 7.1 Terrain Curriculum

The terrain curriculum implements a game-inspired progression system where individual environments are moved between terrain difficulty levels based on their locomotion performance.

### Implementation

The terrain curriculum operates on a per-environment basis during `reset_idx()`:

| Component | Description |
|-----------|-------------|
| **Trigger** | Every environment reset |
| **Metric** | Distance traveled from spawn origin |
| **Progression** | Move up if `distance > env_length/2`, move down if `distance < 0.5 * commanded_distance` |
| **State** | `simulator.terrain_levels[env_id]` (integer per environment) |
| **Configuration** | `cfg.terrain.curriculum = True/False` |

**Terrain Level Assignment Logic** (from `_update_terrain_curriculum()`):

```mermaid
flowchart LR
    Start["init_done check"]
    CalcDist["distance = norm(base_pos - env_origin)"]
    
    MoveUpCond["distance > terrain.env_length / 2"]
    MoveDownCond["distance < norm(commands) * max_episode_length_s * 0.5"]
    
    MoveUp["move_up = True<br/>Promote to harder terrain"]
    MoveDown["move_down = True<br/>Demote to easier terrain"]
    NoChange["move_up = False<br/>move_down = False"]
    
    SimUpdate["simulator.update_terrain_curriculum(<br/>env_ids, move_up, move_down)"]
    
    Start --> CalcDist
    CalcDist --> MoveUpCond
    MoveUpCond -->|"True"| MoveUp
    MoveUpCond -->|"False"| MoveDownCond
    MoveDownCond -->|"True & !move_up"| MoveDown
    MoveDownCond -->|"False"| NoChange
    
    MoveUp --> SimUpdate
    MoveDown --> SimUpdate
    NoChange --> SimUpdate
```

### Terrain Organization

Terrains are organized in a grid with increasing difficulty:

- **Rows (X-direction)**: Difficulty levels (default: 4 levels)
- **Columns (Y-direction)**: Terrain types (default: 4 types)
- **Proportions**: `[smooth_slope: 0.1, rough_slope: 0.1, stairs_up: 0.35, stairs_down: 0.25, discrete: 0.2]`

When an environment is promoted or demoted, it is repositioned to a new sub-terrain at the appropriate difficulty level. The `env_origins` buffer is updated accordingly.

### Configuration Parameters

From [legged_gym/envs/base/legged_robot_config.py:21-57]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `terrain.curriculum` | `False` | Enable/disable terrain curriculum |
| `terrain.max_init_terrain_level` | `1` | Starting difficulty level (0-indexed) |
| `terrain.num_rows` | `4` | Number of difficulty levels |
| `terrain.num_cols` | `4` | Number of terrain type variations |
| `terrain.terrain_length` | `6.0` | Length of each sub-terrain [m] |
| `terrain.terrain_proportions` | `[0.1, 0.1, 0.35, 0.25, 0.2]` | Distribution of terrain types |

### Logging

The current terrain level is logged to episode metrics:
```python
self.extras["episode"]["terrain_level"] = torch.mean(self.simulator.terrain_levels.float())
```

This allows monitoring curriculum progression in TensorBoard/Wandb.

**Sources:** [legged_gym/envs/base/legged_robot.py:255-273](), [legged_gym/envs/base/legged_robot_config.py:21-57]()

---

## 7.2 Command Curriculum

The command curriculum progressively expands the range of velocity commands as the agent demonstrates proficient tracking performance. Unlike terrain curriculum, this operates **globally** across all environments.

### Implementation

| Component | Description |
|-----------|-------------|
| **Trigger** | Every `max_episode_length` steps (to avoid frequent global updates) |
| **Metric** | Average `tracking_lin_vel` reward across resetting environments |
| **Progression** | Expand `lin_vel_x` range by ±0.5 m/s if reward > 80% of maximum |
| **State** | `self.command_ranges` dictionary (global) |
| **Configuration** | `cfg.commands.curriculum = True/False` |

**Update Logic** (from `_update_command_curriculum()`):

```python
if torch.mean(self.episode_sums["tracking_lin_vel"][env_ids]) / self.max_episode_length > \
        self.cfg.commands.curriculum_threshold * self.reward_scales["tracking_lin_vel"]:
    self.command_ranges["lin_vel_x"][0] = np.clip(
        self.command_ranges["lin_vel_x"][0] - 0.5, -self.cfg.commands.max_curriculum, 0.)
    self.command_ranges["lin_vel_x"][1] = np.clip(
        self.command_ranges["lin_vel_x"][1] + 0.5, 0., self.cfg.commands.max_curriculum)
```

### Progression Example

Typical progression starting from `lin_vel_x = [-0.5, 0.5]`:

| Iteration | Reward Performance | lin_vel_x Range | Expansion |
|-----------|-------------------|-----------------|-----------|
| 0-500 | Learning | `[-0.5, 0.5]` | Initial |
| 500-1000 | > 80% threshold | `[-1.0, 1.0]` | +0.5 m/s |
| 1000-1500 | > 80% threshold | `[-1.5, 1.5]` | +0.5 m/s |
| 1500-2000 | > 80% threshold | `[-2.0, 2.0]` | +0.5 m/s (capped at max_curriculum) |

### Configuration Parameters

From [legged_gym/envs/base/legged_robot_config.py:145-156]():

| Parameter | Default | Description |
|-----------|---------|-------------|
| `commands.curriculum` | `False` | Enable/disable command curriculum |
| `commands.max_curriculum` | `1.0` | Maximum absolute velocity command [m/s] |
| `commands.curriculum_threshold` | `0.8` | Reward threshold for progression (80%) |
| `commands.ranges.lin_vel_x` | `[-1.0, 1.0]` | Initial velocity range [m/s] |
| `commands.ranges.lin_vel_y` | `[-1.0, 1.0]` | Lateral velocity range (not curricularized) |
| `commands.ranges.ang_vel_yaw` | `[-1, 1]` | Angular velocity range [rad/s] (not curricularized) |

### Why Only `lin_vel_x`?

The curriculum only expands the forward/backward velocity range (`lin_vel_x`). This is because:
1. Forward velocity is the primary locomotion skill to learn
2. Lateral and angular velocities are typically learned in conjunction with forward motion
3. Simplifies curriculum logic and monitoring

### Logging

```python
self.extras["episode"]["max_command_x"] = self.command_ranges["lin_vel_x"][1]
```

This logs the current maximum forward velocity command, allowing visualization of curriculum progression.

**Sources:** [legged_gym/envs/base/legged_robot.py:344-356](), [legged_gym/envs/base/legged_robot_config.py:145-156]()

---

## 7.3 Behavior Parameter Curriculum

The behavior parameter curriculum is specific to the **Walk These Ways (WTW)** method. It progressively expands the ranges of gait-related parameters and increases the number of available gait types as the agent masters periodic gaits.

### Walk These Ways Context

Walk These Ways uses a periodic reward framework that requires the agent to learn:
- Different gait patterns (trot, pronk, pace, bound)
- Variable gait periods (cycle duration)
- Variable foot clearance heights
- Variable base height targets
- Variable pitch angles

The curriculum starts with narrow ranges and a single gait type, then expands as competence is demonstrated.

### Implementation

The behavior parameter curriculum updates **globally** and checks multiple reward thresholds simultaneously:

```mermaid
graph TD
    subgraph "Behavior Parameter Ranges (Global State)"
        GaitPeriod["gait_period_range: [min, max]<br/>Start: [0.4, 0.4] (medium)<br/>Target: [0.3, 0.6]"]
        BaseHeight["base_height_target_range: [min, max]<br/>Start: [0.27, 0.27] (medium)<br/>Target: [0.2, 0.34]"]
        FootClearance["foot_clearance_target_range: [min, max]<br/>Start: [0.04, 0.04] (min)<br/>Target: [0.04, 0.12]"]
        PitchTarget["pitch_target_range: [min, max]<br/>Start: [0.0, 0.0] (medium)<br/>Target: [-0.3, 0.3]"]
        NumGaits["num_gaits: int<br/>Start: 1 (trot only)<br/>Target: 4 (trot/pronk/pace/bound)"]
    end
    
    subgraph "Curriculum Triggers"
        GaitReward{"quad_periodic_gait<br/>reward > 80%?"}
        HeightReward{"tracking_base_height<br/>reward > 90%?"}
        ClearanceReward{"tracking_foot_clearance<br/>reward > 80%?"}
        OrientReward{"tracking_orientation<br/>reward > 90%?"}
    end
    
    GaitReward -->|"Yes"| ExpandGait["gait_period_range[0] -= 0.05<br/>gait_period_range[1] += 0.05<br/>num_gaits += 1 (max 4)"]
    HeightReward -->|"Yes"| ExpandHeight["base_height_target_range[0] -= 0.02<br/>base_height_target_range[1] += 0.02"]
    ClearanceReward -->|"Yes"| ExpandClearance["foot_clearance_target_range[0] -= 0.01<br/>foot_clearance_target_range[1] += 0.01"]
    OrientReward -->|"Yes"| ExpandPitch["pitch_target_range[0] -= 0.05<br/>pitch_target_range[1] += 0.05"]
    
    ExpandGait -.updates.-> GaitPeriod
    ExpandGait -.updates.-> NumGaits
    ExpandHeight -.updates.-> BaseHeight
    ExpandClearance -.updates.-> FootClearance
    ExpandPitch -.updates.-> PitchTarget
```

### Parameter Details

**Gait Period Curriculum:**
- **Initial**: `[0.4, 0.4]` (fixed medium period)
- **Target**: `[0.3, 0.6]` (variable from fast to slow gaits)
- **Increment**: ±0.05 seconds
- **Coupled with**: `num_gaits` increases from 1 to 4

**Base Height Curriculum:**
- **Initial**: `[(min+max)/2, (min+max)/2]` = `[0.27, 0.27]`
- **Target**: `[0.2, 0.34]` (20cm to 34cm)
- **Increment**: ±0.02 meters
- **Purpose**: Learn to vary standing height

**Foot Clearance Curriculum:**
- **Initial**: `[0.04, 0.04]` (minimum safe clearance)
- **Target**: `[0.04, 0.12]` (4cm to 12cm)
- **Increment**: ±0.01 meters
- **Special case**: Pronk and bound gaits get fixed minimum clearance (safer)

**Pitch Target Curriculum:**
- **Initial**: `[0.0, 0.0]` (level orientation)
- **Target**: `[-0.3, 0.3]` (±17 degrees)
- **Increment**: ±0.05 radians
- **Purpose**: Learn to maintain pitch while moving

### Gait Type Progression

The number of available gait types increases from 1 to 4:

| `num_gaits` | Available Gaits | Theta Patterns |
|-------------|----------------|----------------|
| 1 | Trot only | FL:0.0, FR:0.5, RL:0.5, RR:0.0 |
| 2 | Trot, Pronk | + FL:0.0, FR:0.0, RL:0.0, RR:0.0 |
| 3 | Trot, Pronk, Pace | + FL:0.5, FR:0.0, RL:0.5, RR:0.0 |
| 4 | All gaits | + FL:0.0, FR:0.0, RL:0.5, RR:0.5 (Bound) |

Environments randomly sample from the available gaits during behavior parameter resampling.

### Update Frequency

From [legged_gym/envs/go2/go2_wtw/go2_wtw.py:120-122]():

```python
if self.cfg.commands.curriculum and (self.common_step_counter % self.max_episode_length == 0):
    self._update_command_curriculum(env_ids)
    self._update_behavior_param_curriculum(env_ids)
```

Both command and behavior curricula update together at the same frequency (every `max_episode_length` steps).

### Configuration

From [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73]():

```python
class behavior_params_range:
    resampling_time = 5.0  # Resample behavior params every 5 seconds
    gait_period_range = [0.3, 0.6]
    foot_clearance_target_range = [0.04, 0.12]
    base_height_target_range = [0.2, 0.34]
    pitch_target_range = [-0.3, 0.3]
```

These define the **target** ranges. The actual curriculum starts from narrow/medium values and expands toward these limits.

### Logging

The current curriculum state is logged to episode metrics:

```python
self.extras["episode"]["gait_period_max"] = self.gait_period_range[1]
self.extras["episode"]["base_height_target_max"] = self.base_height_target_range[1]
self.extras["episode"]["foot_clearance_target_max"] = self.foot_clearance_target_range[1]
self.extras["episode"]["pitch_target_max"] = self.pitch_target_range[1]
self.extras["episode"]["num_gaits"] = self.num_gaits
```

This allows monitoring all five curriculum dimensions in TensorBoard/Wandb.

**Sources:** [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:180-218](), [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73]()

---

## Code Entity Reference

The following table maps curriculum functionality to specific code entities:

| Curriculum Type | Configuration Class | Implementation Method | State Variables | Update Trigger |
|-----------------|--------------------|-----------------------|-----------------|----------------|
| **Terrain** | `LeggedRobotCfg.terrain.curriculum` | `LeggedRobot._update_terrain_curriculum()` | `simulator.terrain_levels` (per-env) | Every `reset_idx()` |
| **Command** | `LeggedRobotCfg.commands.curriculum` | `LeggedRobot._update_command_curriculum()` | `self.command_ranges` (global dict) | Every `max_episode_length` steps |
| **Behavior Params** | `GO2WTWCfg.rewards.behavior_params_range` | `GO2WTW._update_behavior_param_curriculum()` | `self.gait_period_range`, `self.base_height_target_range`, etc. (global) | Every `max_episode_length` steps |

### Key Methods

```mermaid
classDiagram
    class LeggedRobot {
        +terrain_levels: Tensor
        +command_ranges: Dict
        +episode_sums: Dict
        +_update_terrain_curriculum(env_ids)
        +_update_command_curriculum(env_ids)
        +reset_idx(env_ids)
    }
    
    class GO2WTW {
        +gait_period_range: List
        +base_height_target_range: List
        +foot_clearance_target_range: List
        +pitch_target_range: List
        +num_gaits: int
        +_update_behavior_param_curriculum(env_ids)
        +_resample_behavior_params(env_ids)
        +reset_idx(env_ids)
    }
    
    class Simulator {
        +terrain_levels: Tensor
        +env_origins: Tensor
        +update_terrain_curriculum(env_ids, move_up, move_down)
    }
    
    LeggedRobot --> Simulator : uses
    GO2WTW --|> LeggedRobot : inherits
```

### File Locations

| Component | File Path |
|-----------|-----------|
| Base terrain/command curriculum | [legged_gym/envs/base/legged_robot.py:255-356]() |
| Terrain configuration | [legged_gym/envs/base/legged_robot_config.py:21-57]() |
| Command configuration | [legged_gym/envs/base/legged_robot_config.py:145-156]() |
| Behavior param curriculum (WTW) | [legged_gym/envs/go2/go2_wtw/go2_wtw.py:220-247]() |
| Behavior param configuration (WTW) | [legged_gym/envs/go2/go2_wtw/go2_wtw_config.py:68-73]() |
| Behavior param initialization | [legged_gym/envs/go2/go2_wtw/go2_wtw.py:354-375]() |

**Sources:** [legged_gym/envs/base/legged_robot.py:95-143](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:113-178]()

---

## Curriculum Interaction with Training

The three curriculum types operate independently but share the reward signal as a common progression metric:

```mermaid
graph LR
    subgraph "Reward Computation"
        Rewards["episode_sums<br/>{'tracking_lin_vel': Tensor,<br/>'quad_periodic_gait': Tensor,<br/>'tracking_base_height': Tensor,<br/>...}"]
    end
    
    subgraph "Curriculum Decisions"
        TerrainCurr["Terrain Curriculum<br/>distance-based"]
        CmdCurr["Command Curriculum<br/>tracking_lin_vel reward"]
        BehaviorCurr["Behavior Param Curriculum<br/>multiple reward components"]
    end
    
    subgraph "Environment Difficulty"
        TerrainDiff["Terrain Difficulty<br/>(per-env, immediate)"]
        CmdDiff["Command Difficulty<br/>(global, delayed)"]
        BehaviorDiff["Behavior Param Difficulty<br/>(global, delayed)"]
    end
    
    Rewards --> CmdCurr
    Rewards --> BehaviorCurr
    
    TerrainCurr --> TerrainDiff
    CmdCurr --> CmdDiff
    BehaviorCurr --> BehaviorDiff
    
    TerrainDiff -.affects.-> Rewards
    CmdDiff -.affects.-> Rewards
    BehaviorDiff -.affects.-> Rewards
```

**Important Characteristics:**

1. **Terrain curriculum** is the only per-environment curriculum, allowing fine-grained difficulty matching
2. **Command and behavior curricula** are global, so all environments share the same difficulty (but get random samples within the range)
3. Curricula create a **feedback loop** where increased difficulty drives learning, which enables further difficulty increases
4. The system is **monotonically increasing** (no curriculum regression) - once expanded, ranges don't shrink

**Sources:** [legged_gym/envs/base/legged_robot.py:128-142](), [legged_gym/envs/go2/go2_wtw/go2_wtw.py:145-165]()

---

