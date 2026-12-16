<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page TRON1_SF (Sole Foot) · fetched 2026-12-07 -->

# TRON1_SF (Sole Foot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_sf/tron1_sf.py](legged_gym/envs/tron1_sf/tron1_sf.py)
- [legged_gym/utils/helpers.py](legged_gym/utils/helpers.py)

</details>



## Purpose and Scope

This page documents the TRON1_SF environment implementation, which provides a bipedal locomotion setup for the TRON1 robot equipped with sole feet (feet with ankle joints). TRON1_SF implements an 8 DOF biped configuration with specialized reward functions for stable bipedal gait, sit pose initialization, and frame-stacked observations for temporal context.

**Related Pages:**
- For the point-foot variant (6 DOF), see [TRON1_PF (Point Foot)](#4.3.1)
- For the base environment system, see [Base Environment (LeggedRobot)](#4.1)
- For observation and reward architecture details, see [Observation and Reward Architecture](#2.3)

---

## System Overview

The `TRON1SF` class inherits from `LeggedRobot` and implements a bipedal robot with sole feet that include ankle pitch joints. The environment supports both standard initialization and sit pose initialization, enabling the robot to learn to stand up from a sitting position.

### Key Characteristics

| Property | Value | Description |
|----------|-------|-------------|
| **DOF Count** | 8 | 4 joints per leg (abad, hip, knee, ankle) |
| **Single Observation Dims** | 33 | Proprioceptive state without frame stacking |
| **Frame Stack** | 10 | Number of historical frames for actor |
| **Critic Frame Stack** | 5 (typical) | Number of historical frames for critic |
| **Total Actor Observation** | 330 | 33 × 10 frames |
| **Sit Pose Probability** | 70% | Fraction of resets using sit pose |
| **Feet Count** | 2 | Left and right feet |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:1-309]()

---

## Class Architecture

```mermaid
graph TB
    subgraph "Inheritance Hierarchy"
        BaseTask["BaseTask<br/>(External Framework)"]
        LeggedRobot["LeggedRobot<br/>Base Environment<br/>- step()<br/>- reset_idx()<br/>- compute_observations()<br/>- compute_reward()"]
        TRON1SF["TRON1SF<br/>8 DOF Biped<br/>Sole Foot Variant"]
        
        BaseTask --> LeggedRobot
        LeggedRobot --> TRON1SF
    end
    
    subgraph "Core Components"
        ObsSys["Observation System<br/>- compute_observations()<br/>- obs_history_deque<br/>- critic_obs_deque"]
        
        ResetSys["Reset System<br/>- reset_idx()<br/>- _reset_dofs()<br/>- _reset_dofs_sit_pose()<br/>- _reset_root_states_sit_pose()"]
        
        RewardSys["Reward System<br/>- _reward_feet_air_time()<br/>- _reward_feet_distance()<br/>- _reward_no_fly()<br/>- _reward_hip_pos_zero_command()<br/>- _reward_keep_ankle_pitch_zero_in_air()<br/>- _reward_foot_flat()"]
        
        BufferSys["Buffer System<br/>- _init_buffers()<br/>- sit_pos<br/>- sit_joint_angles"]
    end
    
    TRON1SF --> ObsSys
    TRON1SF --> ResetSys
    TRON1SF --> RewardSys
    TRON1SF --> BufferSys
    
    style TRON1SF fill:#f9f9f9
    style LeggedRobot fill:#f0f0f0
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:15-16](), [legged_gym/envs/base/legged_robot.py]()

---

## DOF Configuration

The TRON1_SF robot has 8 degrees of freedom arranged as follows:

```mermaid
graph LR
    subgraph "Left Leg (Indices 0-3)"
        L0["DOF 0<br/>Left Abad"]
        L1["DOF 1<br/>Left Hip"]
        L2["DOF 2<br/>Left Knee"]
        L3["DOF 3<br/>Left Ankle Pitch"]
    end
    
    subgraph "Right Leg (Indices 4-7)"
        R4["DOF 4<br/>Right Abad"]
        R5["DOF 5<br/>Right Hip"]
        R6["DOF 6<br/>Right Knee"]
        R7["DOF 7<br/>Right Ankle Pitch"]
    end
    
    L0 --> L1 --> L2 --> L3
    R4 --> R5 --> R6 --> R7
```

The ankle pitch joints (indices 3 and 7) enable foot orientation control, allowing the robot to maintain flat foot contact with the ground and adjust to terrain variations.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:203-210](), [legged_gym/envs/tron1_sf/tron1_sf.py:289-298]()

---

## Observation System

### Single Frame Observation Construction

The `compute_observations()` method constructs a 33-dimensional observation vector from proprioceptive sensors:

```mermaid
graph TB
    subgraph "Sensor Inputs"
        Commands["commands[:, :3]<br/>3 dims"]
        Gravity["projected_gravity<br/>3 dims"]
        AngVel["base_ang_vel<br/>3 dims"]
        DofPos["dof_pos - default_dof_pos<br/>8 dims"]
        DofVel["dof_vel<br/>8 dims"]
        Actions["actions<br/>8 dims"]
    end
    
    subgraph "Scaling & Noise"
        Scale["Observation Scaling<br/>- commands_scale<br/>- obs_scales.ang_vel<br/>- obs_scales.dof_pos<br/>- obs_scales.dof_vel"]
        
        Noise["Noise Injection<br/>uniform[-1, 1] × noise_scale_vec<br/>(if add_noise=True)"]
    end
    
    Commands --> Scale
    Gravity --> Scale
    AngVel --> Scale
    DofPos --> Scale
    DofVel --> Scale
    Actions --> Scale
    
    Scale --> Noise
    
    Noise --> ObsBuf["obs_buf<br/>33 dims"]
    
    ObsBuf --> Deque["obs_history_deque<br/>10 frames"]
    
    Deque --> Final["Final obs_buf<br/>330 dims (33 × 10)"]
```

**Observation Components (33 dims):**

| Component | Dimensions | Indices | Scaling | Description |
|-----------|-----------|---------|---------|-------------|
| Commands | 3 | 0-2 | `commands_scale` | Linear velocity (x, y) and angular velocity (yaw) commands |
| Projected Gravity | 3 | 3-5 | None | Gravity vector in robot frame |
| Angular Velocity | 3 | 6-8 | `obs_scales.ang_vel` | Base angular velocity in robot frame |
| Joint Positions | 8 | 9-16 | `obs_scales.dof_pos` | DOF positions relative to default |
| Joint Velocities | 8 | 17-24 | `obs_scales.dof_vel` | DOF velocities |
| Previous Actions | 8 | 25-32 | None | Actions from previous timestep |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:17-31](), [legged_gym/envs/tron1_sf/tron1_sf.py:69-79]()

### Frame Stacking

The environment maintains a deque of observation history to provide temporal context without using recurrent networks:

```python
# Actor observation: 10 frames × 33 dims = 330 dims
self.obs_buf = torch.cat(
    [self.obs_history_deque[i] for i in range(self.obs_history_deque.maxlen)],
    dim=-1
)
```

The frame stack is cleared for reset environments to avoid temporal contamination.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:73-79](), [legged_gym/envs/tron1_sf/tron1_sf.py:185-186]()

### Privileged Observations (Critic)

For asymmetric actor-critic training, the critic receives privileged information unavailable to the actor:

```mermaid
graph TB
    subgraph "Privileged Information Sources"
        BaseVel["base_lin_vel<br/>3 dims"]
        PropObs["obs_buf<br/>33 dims"]
        LastAct["last_actions<br/>8 dims"]
        
        DR1["Domain Randomization<br/>- friction_values: 1<br/>- added_base_mass: 1<br/>- base_com_bias: 3<br/>- rand_push_vels: 2"]
        
        DR2["Control Randomization<br/>- kp_scale: 8<br/>- kd_scale: 8<br/>- joint_armature: 8<br/>- joint_friction: 8<br/>- joint_damping: 8"]
        
        State["State Information<br/>- feet_air_time: 2"]
    end
    
    BaseVel --> PrivBuf["privileged_obs_buf<br/>~91 dims"]
    PropObs --> PrivBuf
    LastAct --> PrivBuf
    DR1 --> PrivBuf
    DR2 --> PrivBuf
    State --> PrivBuf
    
    PrivBuf --> CriticDeque["critic_obs_deque<br/>c_frame_stack frames"]
    
    CriticDeque --> FinalPriv["Final privileged_obs_buf<br/>~91 × c_frame_stack dims"]
```

**Privileged Observation Components:**

| Category | Components | Dimensions | Purpose |
|----------|-----------|------------|---------|
| **Ground Truth State** | `base_lin_vel` | 3 | True base velocity (not observable in real world) |
| **Proprioceptive** | `obs_buf` | 33 | Same as actor observation |
| **History** | `last_actions` | 8 | Actions from t-2 |
| **Physics Properties** | Friction, mass, COM | 5 | Domain randomization parameters |
| **External Forces** | `rand_push_vels` | 2 | Applied perturbations |
| **Contact State** | `feet_air_time` | 2 | Time since last contact |
| **Control Parameters** | PD gains, joint properties | 32 | Control randomization |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:33-66]()

### Noise Injection

Noise is added to observations to improve sim-to-real transfer:

```python
if self.add_noise:
    obs_buf += (2 * torch.rand_like(obs_buf) - 1) * self.noise_scale_vec
```

The `_get_noise_scale_vec()` method defines per-component noise scales:

| Component | Noise Scale Formula |
|-----------|-------------------|
| Commands | 0 (no noise) |
| Gravity | `noise_scales.gravity × noise_level` |
| Angular velocity | `noise_scales.ang_vel × noise_level × obs_scales.ang_vel` |
| DOF positions | `noise_scales.dof_pos × noise_level × obs_scales.dof_pos` |
| DOF velocities | `noise_scales.dof_vel × noise_level × obs_scales.dof_vel` |
| Actions | 0 (no noise) |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:69-71](), [legged_gym/envs/tron1_sf/tron1_sf.py:235-260]()

---

## Initialization System

TRON1_SF implements dual initialization modes: standard random initialization and sit pose initialization. This enables learning both locomotion from standing and the stand-up maneuver from sitting.

### Reset Logic Flow

```mermaid
graph TD
    Reset["reset_idx(env_ids)"]
    
    Reset --> Curriculum{"Curriculum<br/>Updates"}
    
    Curriculum --> TerrainCurr["_update_terrain_curriculum()<br/>(if enabled)"]
    Curriculum --> CmdCurr["_update_command_curriculum()<br/>(if enabled & epoch boundary)"]
    
    TerrainCurr --> ResampleCmd["_resample_commands(env_ids)"]
    CmdCurr --> ResampleCmd
    
    ResampleCmd --> Rand{"Random()<br/>< sit_init_percent<br/>(0.7)"}
    
    Rand -->|Yes| SitDof["_reset_dofs_sit_pose(env_ids)"]
    Rand -->|Yes| SitRoot["_reset_root_states_sit_pose(env_ids)"]
    
    Rand -->|No| StdDof["_reset_dofs(env_ids)"]
    Rand -->|No| StdRoot["_reset_root_states(env_ids)"]
    
    SitDof --> SimReset["simulator.reset_idx(env_ids)"]
    SitRoot --> SimReset
    StdDof --> SimReset
    StdRoot --> SimReset
    
    SimReset --> ClearBuf["Clear Buffers:<br/>- actions<br/>- feet_air_time<br/>- obs_history_deque<br/>- critic_obs_deque"]
    
    ClearBuf --> LogEpisode["Log Episode Stats"]
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:123-188]()

### Sit Pose Initialization

When initialized in sit pose (70% of resets), the robot starts in a low, stable sitting configuration:

**Sit Pose Parameters:**
- **Position:** `sit_pos` (3D vector, typically [0, 0, low_height])
- **Joint Angles:** `sit_joint_angles` (8 DOF angles from config)
- **Velocity:** Zero linear and angular velocities
- **Orientation:** Default base orientation (upright)

```python
# Sit pose initialization
def _reset_dofs_sit_pose(self, env_ids):
    dof_pos = self.sit_joint_angles.unsqueeze(0).repeat(len(env_ids), 1)
    dof_vel = torch.zeros((len(env_ids), self.num_actions), ...)
    self.simulator.reset_dofs(env_ids, dof_pos, dof_vel)

def _reset_root_states_sit_pose(self, env_ids):
    base_pos = self.sit_pos.reshape(1, -1).repeat(len(env_ids), 1)
    base_pos += self.simulator.env_origins[env_ids]
    base_pos[:, :2] += torch_rand_float(-0.5, 0.5, (len(env_ids), 2), ...)  # ±0.5m XY noise
    # ... (orientation and velocities)
    self.simulator.reset_root_states(env_ids, base_pos, base_quat, base_lin_vel, base_ang_vel)
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:213-233](), [legged_gym/envs/tron1_sf/tron1_sf.py:143-149]()

### Standard Initialization

When using standard initialization (30% of resets), joint positions are randomized around default values:

| Joint Type | DOF Indices | Randomization Range |
|-----------|-------------|---------------------|
| **Abad** | [0, 3] (left, right) | default ± 0.05 rad |
| **Hip** | [1, 4] (left, right) | default ± 0.2 rad |
| **Knee** | [2, 5] (left, right) | default ± 0.2 rad |
| **Ankle** | [3, 6] (left, right) | default ± 0.2 rad |

**Note:** There appears to be an indexing inconsistency at [legged_gym/envs/tron1_sf/tron1_sf.py:209]() where ankle indices are listed as `[3, 6]` instead of `[3, 7]`, which may be a bug or URDF-specific indexing.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:190-211]()

### Buffer Initialization

The `_init_buffers()` method creates the necessary data structures:

```python
def _init_buffers(self):
    super()._init_buffers()
    
    # Actor observation history (10 frames × 33 dims)
    self.obs_history_deque = deque(maxlen=self.cfg.env.frame_stack)
    for _ in range(self.cfg.env.frame_stack):
        self.obs_history_deque.append(torch.zeros(self.num_envs, self.cfg.env.num_single_obs, ...))
    
    # Critic observation history (c_frame_stack frames × ~91 dims)
    self.critic_obs_deque = deque(maxlen=self.cfg.env.c_frame_stack)
    for _ in range(self.cfg.env.c_frame_stack):
        self.critic_obs_deque.append(torch.zeros(self.num_envs, self.cfg.env.num_single_privileged_obs, ...))
    
    # Sit pose parameters
    self.sit_pos = torch.tensor(self.cfg.init_state.sit_pos, ...)
    self.sit_joint_angles = torch.tensor([self.cfg.init_state.sit_joint_angles[name] for name in self.simulator.dof_names], ...)
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:90-121]()

---

## Bipedal Reward Functions

TRON1_SF implements six specialized reward functions tailored for stable bipedal locomotion:

### 1. Feet Air Time Reward

Encourages long step duration (minimum 0.25 seconds):

```python
def _reward_feet_air_time(self):
    # Track contact state
    contact = self.simulator.link_contact_forces[:, self.simulator.feet_indices, 2] > 1.
    contact_filt = torch.logical_or(contact, self.last_contacts)
    
    # Detect first contact after flight phase
    first_contact = (self.feet_air_time > 0.) * contact_filt
    self.feet_air_time += self.dt
    
    # Reward = (air_time - 0.25) on first contact
    rew_airTime = torch.sum((self.feet_air_time - 0.25) * first_contact, dim=1)
    
    # Only apply reward when robot is moving
    rew_airTime *= torch.norm(self.commands[:, :3], dim=1) > 0.1
    
    # Reset air time counter on contact
    self.feet_air_time *= ~contact_filt
    return rew_airTime
```

**Purpose:** Promotes natural gait with flight phases rather than shuffling.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:262-272]()

### 2. Feet Distance Penalty

Penalizes feet that are too close together:

```python
def _reward_feet_distance(self):
    feet_xy_distance = torch.norm(
        self.simulator.feet_pos[:, 0, [0, 1]] - self.simulator.feet_pos[:, 1, [0, 1]], 
        dim=-1)
    return torch.max(
        torch.zeros_like(feet_xy_distance),
        self.cfg.rewards.foot_distance_threshold - feet_xy_distance
    )
```

**Purpose:** Maintains stable base of support by preventing scissoring gait.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:274-279]()

### 3. No Fly Reward

Rewards having exactly one foot in contact (alternating stance):

```python
def _reward_no_fly(self):
    contacts = self.simulator.link_contact_forces[:, self.simulator.feet_indices, 2] > 1.0
    single_contact = torch.sum(1.*contacts, dim=1) == 1
    return 1. * single_contact
```

**Purpose:** Encourages alternating single-leg support, characteristic of walking gaits.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:281-284]()

### 4. Hip Position Zero Command Penalty

Keeps hips near default position when stationary:

```python
def _reward_hip_pos_zero_command(self):
    hip_deviation = torch.sum(
        torch.square(self.simulator.dof_pos[:, [1, 5]] - self.simulator.default_dof_pos[:, [1, 5]]), 
        dim=1
    )
    # Only penalize when command is near zero
    return hip_deviation * (torch.norm(self.commands[:, :3], dim=1) < 0.1)
```

**Purpose:** Prevents drift and energy waste when the robot should be standing still.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:286-290]()

### 5. Keep Ankle Pitch Zero in Air

Encourages level foot orientation during swing phase:

```python
def _reward_keep_ankle_pitch_zero_in_air(self):
    contacts = self.simulator.link_contact_forces[:, self.simulator.feet_indices, 2] > 1.0
    
    # Check ankle pitch only when foot is in air
    ankle_pitch = (
        torch.abs(self.simulator.dof_pos[:, 3]) * ~(contacts[:, 0]) +  # Left ankle
        torch.abs(self.simulator.dof_pos[:, 7]) * ~contacts[:, 1]      # Right ankle
    )
    
    return torch.exp(-torch.abs(ankle_pitch) / 0.2)
```

**Purpose:** Prepares foot for landing by keeping it level during swing.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:292-298]()

### 6. Foot Flat Reward

Encourages flat foot contact with ground:

```python
def _reward_foot_flat(self):
    foot_quat = self.simulator.rigid_body_states[:, self.simulator.feet_indices, 3:7]
    
    # Calculate world z-axis in foot frame
    z_axis_world = torch.tensor([0., 0., 1.], device=self.device).repeat(...)
    foot_z_axis = quat_rotate_inverse(foot_quat, z_axis_world)
    
    # Sum of x and y components indicates tilt
    foot_tilt = torch.abs(foot_z_axis[:, :, 0]) + torch.abs(foot_z_axis[:, :, 1])
    
    rew_foot_flat = torch.exp(-foot_tilt / 0.1)
    return torch.sum(rew_foot_flat, dim=1)
```

**Purpose:** Maximizes contact area for stability and prevents toe/heel walking.

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:300-309]()

---

## Reward Function Summary

| Reward Function | Purpose | Scale | Type |
|----------------|---------|-------|------|
| `_reward_feet_air_time` | Encourage minimum 0.25s flight time | Positive | Gait quality |
| `_reward_feet_distance` | Prevent feet too close (threshold-based) | Negative | Stability |
| `_reward_no_fly` | Reward single-foot contact | Positive | Gait pattern |
| `_reward_hip_pos_zero_command` | Keep hips centered when stationary | Negative | Energy efficiency |
| `_reward_keep_ankle_pitch_zero_in_air` | Level foot during swing | Positive | Landing preparation |
| `_reward_foot_flat` | Maximize foot contact area | Positive | Stability |

These rewards are configured in the environment config's `rewards.scales` dictionary and combined with base `LeggedRobot` rewards (velocity tracking, joint limits, smoothness, etc.).

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:262-309]()

---

## Code Entity Reference

### Key Methods

| Method | Location | Purpose |
|--------|----------|---------|
| `compute_observations()` | [tron1_sf.py:17-79]() | Constructs 33-dim obs, applies stacking |
| `reset_idx()` | [tron1_sf.py:123-188]() | Resets environments with curriculum updates |
| `_init_buffers()` | [tron1_sf.py:90-121]() | Initializes deques and sit pose parameters |
| `_reset_dofs()` | [tron1_sf.py:190-211]() | Standard DOF initialization with noise |
| `_reset_dofs_sit_pose()` | [tron1_sf.py:213-217]() | Sit pose DOF initialization |
| `_reset_root_states_sit_pose()` | [tron1_sf.py:219-233]() | Sit pose base state initialization |
| `_get_noise_scale_vec()` | [tron1_sf.py:235-260]() | Defines per-component noise scales |

### Key Attributes

| Attribute | Type | Purpose |
|-----------|------|---------|
| `obs_history_deque` | `deque[Tensor]` | 10-frame observation history for actor |
| `critic_obs_deque` | `deque[Tensor]` | Multi-frame privileged obs for critic |
| `sit_pos` | `Tensor[3]` | 3D position for sit pose initialization |
| `sit_joint_angles` | `Tensor[8]` | Joint angles for sit pose |
| `num_actions` | `int` | 8 DOF |
| `cfg.env.frame_stack` | `int` | Typically 10 |
| `cfg.env.c_frame_stack` | `int` | Critic frame stack count |
| `cfg.init_state.sit_init_percent` | `float` | Probability of sit pose (0.7) |

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:1-309]()

---

## Integration with Training Pipeline

TRON1_SF is registered in the task registry and can be used with standard training scripts:

```bash
# Train TRON1_SF with vanilla RL
python scripts/train.py --task=tron1_sf

# Train with teacher-student (if configured)
python scripts/train.py --task=tron1_sf_ts

# Play trained policy
python scripts/play.py --task=tron1_sf --load_run=<run_name>
```

The environment exports policies using the standard `PolicyExporter` for deployment:

```python
from legged_gym.utils.helpers import PolicyExporter

# Export for deployment
exporter = PolicyExporter(actor_critic)
exporter.export(path, env_cfg, export_onnx=True, train_cfg=train_cfg)
```

**Sources:** [legged_gym/utils/helpers.py:180-208]()

---

## Configuration Requirements

The TRON1_SF environment expects the following configuration structure:

```python
class TRON1SFCfg:
    class env:
        num_envs = 4096
        num_observations = 330  # 33 × 10 frames
        num_single_obs = 33
        num_privileged_obs = ~455  # 91 × 5 frames (depends on c_frame_stack)
        num_single_privileged_obs = ~91
        num_actions = 8
        frame_stack = 10
        c_frame_stack = 5
        
    class init_state:
        sit_init_percent = 0.7
        sit_pos = [0.0, 0.0, 0.3]  # Example values
        sit_joint_angles = {
            "left_abad_joint": 0.0,
            "left_hip_joint": 1.0,
            "left_knee_joint": -2.0,
            "left_ankle_joint": 1.0,
            # ... (right leg joints)
        }
    
    class rewards:
        scales = {
            "feet_air_time": 0.25,
            "feet_distance": -0.1,
            "no_fly": 1.0,
            "hip_pos_zero_command": -0.5,
            "keep_ankle_pitch_zero_in_air": 0.3,
            "foot_flat": 0.5,
            # ... (other rewards from LeggedRobot)
        }
        foot_distance_threshold = 0.2  # meters
```

**Sources:** [legged_gym/envs/tron1_sf/tron1_sf.py:1-309]()

---

