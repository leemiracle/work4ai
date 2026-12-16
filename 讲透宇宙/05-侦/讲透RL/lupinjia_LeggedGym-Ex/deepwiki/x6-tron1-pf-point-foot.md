<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · extra page TRON1_PF (Point Foot) · fetched 2026-12-07 -->

# TRON1_PF (Point Foot)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py)
- [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py](legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py)

</details>



## Purpose and Scope

This page documents the TRON1_PF environment, a 6-DOF bipedal robot with point feet designed for learning dynamic walking gaits. TRON1_PF implements a periodic gait reward framework that encourages alternating foot contact patterns characteristic of bipedal locomotion. The environment supports both vanilla RL training and integration with the Explicit Estimator (EE) method for concurrent state estimation.

For the sole foot variant with ankle joints (8 DOF), see [TRON1_SF (Sole Foot)](#4.3.2). For general bipedal robot configuration overview, see [TRON1 Environments](#4.3). For the explicit estimator method details, see [Explicit Estimator (go2_ee)](#4.2.4).

---

## Robot Configuration

### Mechanical Structure

TRON1_PF is a simplified bipedal robot with **6 degrees of freedom** (3 per leg) using point feet that provide minimal ground contact area. This design emphasizes dynamic balance and agile locomotion over static stability.

**Joint Configuration:**
- **Abad joints** (left/right): Hip abduction/adduction
- **Hip joints** (left/right): Hip flexion/extension  
- **Knee joints** (left/right): Knee flexion/extension

The point foot design eliminates ankle joints, reducing complexity compared to TRON1_SF but requiring more precise balance control.

```mermaid
graph TD
    subgraph "TRON1_PF Robot Structure"
        Base["base<br/>(torso)"]
        
        AbadL["abad_L_Joint<br/>Action[0]"]
        HipL["hip_L_Joint<br/>Action[1]"]
        KneeL["knee_L_Joint<br/>Action[2]"]
        FootL["foot_L_Link<br/>(point contact)"]
        
        AbadR["abad_R_Joint<br/>Action[3]"]
        HipR["hip_R_Joint<br/>Action[4]"]
        KneeR["knee_R_Joint<br/>Action[5]"]
        FootR["foot_R_Link<br/>(point contact)"]
    end
    
    Base --> AbadL
    Base --> AbadR
    AbadL --> HipL
    HipL --> KneeL
    KneeL --> FootL
    AbadR --> HipR
    HipR --> KneeR
    KneeR --> FootR
    
    style Base fill:#f9f9f9
    style FootL fill:#e1f5ff
    style FootR fill:#e1f5ff
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:85-92]()

### Control Parameters

The robot uses PD control with the following parameters:

| Parameter | Value | Description |
|-----------|-------|-------------|
| **Stiffness (Kp)** | 42.0 N·m/rad | Joint position gain |
| **Damping (Kd)** | 2.5 N·m·s/rad | Joint velocity gain |
| **Action Scale** | 0.25 | Multiplier for policy outputs |
| **Control Frequency** | 50 Hz (dt=0.02s) | Policy decision rate |
| **Decimation** | 4 | Sim steps per policy step |

The action scale of 0.25 means policy outputs are constrained to ±0.25 radians around default joint positions, promoting smooth and safe movements.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:66-73]()

### Asset Configuration

```mermaid
graph LR
    subgraph "Asset Properties"
        URDF["robot.urdf<br/>PF_TRON1A/urdf/"]
        
        ContactLinks["Contact Monitored Links<br/>• hip<br/>• knee<br/>• foot"]
        
        PenalizeLinks["Penalize Contacts<br/>• knee<br/>• hip"]
        
        TerminateLinks["Terminate on Contact<br/>• base<br/>• abad"]
        
        KeepLinks["Links to Keep (Genesis)<br/>• foot_L_Link<br/>• foot_R_Link"]
    end
    
    URDF --> ContactLinks
    ContactLinks --> PenalizeLinks
    ContactLinks --> TerminateLinks
    URDF --> KeepLinks
```

Contact penalties discourage knee/hip ground strikes while termination on base/abad contacts prevents catastrophic failures and unsafe postures.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:75-93]()

---

## Observation Space

### Standard Observation (Actor Input)

The TRON1_PF_EE variant uses **31-dimensional single-step observations** with **10-frame stacking**, resulting in a 310-dimensional actor input. The observation vector construction:

```mermaid
graph TD
    subgraph "Observation Construction Pipeline"
        Commands["Commands (3)<br/>• lin_vel_x<br/>• lin_vel_y<br/>• ang_vel_yaw"]
        
        Proprioceptive["Proprioceptive (21)<br/>• projected_gravity (3)<br/>• base_ang_vel (3)<br/>• dof_pos - default (6)<br/>• dof_vel (6)<br/>• actions (3 prev, 3 current?)"]
        
        Clock["Clock Input (4)<br/>• sin(2π(φ+θ_left))<br/>• cos(2π(φ+θ_left))<br/>• sin(2π(φ+θ_right))<br/>• cos(2π(φ+θ_right))"]
        
        SingleObs["Single Observation<br/>31 dims"]
        
        FrameStack["Frame Stacking<br/>10 frames × 31 dims"]
        
        ActorInput["Actor Input<br/>310 dims"]
        
        Noise["+ Observation Noise<br/>(if enabled)"]
    end
    
    Commands --> SingleObs
    Proprioceptive --> SingleObs
    Clock --> SingleObs
    SingleObs --> FrameStack
    FrameStack --> ActorInput
    Noise --> ActorInput
```

**Clock inputs** encode the gait phase φ and leg-specific phase offsets θ, enabling the policy to learn phase-dependent behaviors for alternating leg contact.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:54-63](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:258-263]()

### Privileged Observation (Critic Input)

For asymmetric actor-critic training, the critic receives privileged information unavailable during deployment:

```mermaid
graph TD
    subgraph "Privileged Observation Components"
        BaseObs["Standard Obs (31)"]
        
        DR["Domain Randomization (22)<br/>• friction_value (1)<br/>• added_mass (1)<br/>• com_bias (3)<br/>• push_velocities (2)<br/>• kp_scale (6)<br/>• kd_scale (6)<br/>• joint_armature (1)<br/>• joint_friction (1)<br/>• joint_damping (1)"]
        
        Gait["Gait Info (2)<br/>• exp_C_frc_left<br/>• exp_C_frc_right"]
        
        Contact["Link Contact States (8)<br/>4 links × 2 legs"]
        
        Heights["Terrain Heights (49)<br/>7×7 grid around base"]
        
        TerrainFeet["Terrain Around Feet (24)<br/>• normal_vectors (6)<br/>• height_differences (18)"]
        
        SingleCritic["Single Critic Obs<br/>134 dims"]
        
        CriticStack["10-frame Stack<br/>1340 dims total"]
    end
    
    BaseObs --> SingleCritic
    DR --> SingleCritic
    Gait --> SingleCritic
    Contact --> SingleCritic
    Heights --> SingleCritic
    TerrainFeet --> SingleCritic
    SingleCritic --> CriticStack
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:65-118](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:7-13]()

### Estimator Labels (Explicit Estimator Only)

When using the Explicit Estimator variant, the environment provides **17-dimensional ground truth labels** for state estimation:

| Label Group | Dimensions | Description |
|-------------|------------|-------------|
| **Linear Velocity** | 3 | Base velocity in world frame |
| **Contact States** | 6 | Binary contact for hip/knee/foot × 2 legs |
| **Foot Heights** | 2 | Foot clearance above terrain |
| **Terrain Normals** | 6 | Surface normal vectors at feet (3 × 2) |

These labels train a concurrent estimator network to predict privileged state information from observation history alone.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:133-141](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:10]()

---

## Periodic Gait Framework

### Gait Phase Tracking

TRON1_PF implements the periodic reward framework from [OSU's 2020 paper](https://arxiv.org/abs/2011.01387) to encourage consistent bipedal gait patterns. The framework tracks a **normalized gait phase** φ ∈ [0, 1] that cycles with period T:

```
φ(t) = (t mod T) / T
```

Each leg has a **phase offset** θ to create alternating contact:
- **Left leg:** θ_left = 0.0
- **Right leg:** θ_right = 0.5 (180° out of phase)

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:176-182](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:127-136]()

### Phase-Based Reward Calculation

The gait reward penalizes foot contact force during swing and foot velocity during stance:

```mermaid
graph LR
    subgraph "Periodic Gait Reward Logic"
        Phase["Gait Phase<br/>φ + θ_leg"]
        
        SwingCheck{"In Swing?<br/>[0, b_swing)"}
        StanceCheck{"In Stance?<br/>[b_swing, 2π)"}
        
        SwingReward["Swing Phase<br/>exp_C_frc = -1<br/>exp_C_spd = 0"]
        StanceReward["Stance Phase<br/>exp_C_frc = 0<br/>exp_C_spd = -1"]
        
        FootForce["q_frc = ||contact_force||"]
        FootSpeed["q_spd = ||foot_velocity||"]
        
        LegReward["Reward = exp(C_frc·q_frc + C_spd·q_spd)"]
        
        BipedReward["Total = Reward_left + Reward_right"]
    end
    
    Phase --> SwingCheck
    Phase --> StanceCheck
    SwingCheck -->|Yes| SwingReward
    StanceCheck -->|Yes| StanceReward
    
    SwingReward --> LegReward
    StanceReward --> LegReward
    FootForce --> LegReward
    FootSpeed --> LegReward
    
    LegReward --> BipedReward
```

**Key parameters:**
- **b_swing = 0.5 × 2π** = π radians (50% of gait cycle is swing)
- **gait_period = 0.5** seconds (default)
- **gait_function_type = "step"** (discrete swing/stance vs smooth transitions)

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:347-433](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:127-136]()

### Gait Phase Update

The phase advances each timestep and resets upon completing a full cycle:

```python
# Each timestep:
gait_time += dt  # Accumulate time
phi = gait_time / gait_period  # Normalize to [0,1]

# Reset at cycle completion:
if gait_time >= (gait_period - dt/2):
    gait_time = 0.0
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:30-35]()

---

## Initialization and Reset

### Dual Initialization Modes

TRON1_PF supports two initialization strategies selected probabilistically at each reset:

**1. Sit Pose (70% probability):**
- Base position: `[0, 0, 0.55]` m (lower height)
- Base pitch: -0.2 rad (leaning backward)
- Joint configuration: knees bent inward

| Joint | Angle (rad) |
|-------|-------------|
| abad_L/R | 0.0 |
| hip_L | 0.6 |
| hip_R | -0.6 |
| knee_L | 1.36 |
| knee_R | -1.36 |

**2. Standing Pose (30% probability):**
- Base position: `[0, 0, 0.83]` m (higher, ready to walk)
- Joint positions: randomized around defaults

```mermaid
graph TD
    subgraph "Reset Logic Flow"
        ResetTrigger["reset_idx(env_ids)"]
        
        Probability{"Random()<br/>< 0.7?"}
        
        SitReset["_reset_root_states_sit_pose()<br/>_reset_dofs_sit_pose()<br/>• pos = [0,0,0.55]<br/>• pitch = -0.2<br/>• preset joint angles"]
        
        StandReset["_reset_root_states()<br/>_reset_dofs()<br/>• pos = [0,0,0.83]<br/>• pitch = 0.0<br/>• randomized joints"]
        
        BufferReset["Reset Buffers<br/>• actions = 0<br/>• gait_time = random<br/>• obs_history = 0<br/>• critic_obs = 0"]
        
        PhaseInit["Initialize Gait Phase<br/>• θ_left = 0.0 + noise<br/>• θ_right = 0.5 + noise<br/>• φ = gait_time/period"]
    end
    
    ResetTrigger --> Probability
    Probability -->|Yes| SitReset
    Probability -->|No| StandReset
    SitReset --> BufferReset
    StandReset --> BufferReset
    BufferReset --> PhaseInit
```

The sit pose initialization encourages the policy to learn standing-up behaviors, increasing robustness and expanding the behavioral repertoire.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:39-64](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:193-256]()

### Joint Randomization at Reset

For standing pose initialization, joint positions are randomized to improve exploration:

```python
# Abad joints (indices 0,3): ±0.2 rad
dof_pos[:, [0, 3]] = default_dof_pos[:, [0, 3]] + 
                     rand_float(-0.2, 0.2, ...)

# Hip joints (indices 1,4): ±0.4 rad  
dof_pos[:, [1, 4]] = default_dof_pos[:, [1, 4]] + 
                     rand_float(-0.4, 0.4, ...)

# Knee joints (indices 2,5): ±0.4 rad
dof_pos[:, [2, 5]] = default_dof_pos[:, [2, 5]] + 
                     rand_float(-0.4, 0.4, ...)
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:265-284]()

---

## Reward Components

### Reward Scale Configuration

The TRON1_PF environment uses a multi-objective reward function with 15+ components organized into four categories:

| Category | Components | Scale Range |
|----------|------------|-------------|
| **Limitation** | keep_balance, dof_pos_limits, collision, feet_distance | -100.0 to 1.0 |
| **Command Tracking** | tracking_lin_vel, tracking_ang_vel, tracking_base_height | 0.3 to 1.0 |
| **Smoothness** | lin_vel_z, ang_vel_xy, orientation, dof_power, dof_acc, foot_acc, action_rate, action_smoothness | -4.0 to -1e-7 |
| **Gait Quality** | biped_periodic_gait, foot_clearance | 0.5 to 1.0 |

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:95-125]()

### Biped-Specific Rewards

**1. Biped Periodic Gait (scale: 1.0)**

Implements the phase-based reward described in the Periodic Gait Framework section. Encourages alternating foot contact synchronized with gait phase.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:426-433]()

**2. Tracking Base Height (scale: 0.3)**

Penalizes deviation from target standing height:

```python
base_height = mean(base_pos_z - measured_heights)
reward = exp(-square(base_height - 0.75) / 0.01)
```

Target height of 0.75m maintains upright posture.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:435-440](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:97-101]()

**3. Foot Clearance (scale: 0.5)**

Encourages feet to reach target clearance height during swing phase:

```python
clearance_error = sum(
    foot_vel_xy_norm * square(
        foot_z - terrain_height - 0.06 - 0.032
    )
)
reward = exp(-clearance_error / 0.01)
```

- Target clearance: 0.06m above ground
- Foot origin offset: 0.032m (height of foot frame above ground contact)

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:442-456](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:98-100]()

**4. Feet Distance (scale: -100.0)**

Strongly penalizes feet getting too close together, preventing scissoring:

```python
xy_distance = ||feet_pos[0, xy] - feet_pos[1, xy]||
penalty = max(0, 0.115 - xy_distance)
```

Threshold of 0.115m ensures minimum lateral separation.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:458-463](), [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:102-109]()

---

## Domain Randomization

TRON1_PF employs comprehensive domain randomization for sim-to-real transfer:

```mermaid
graph TD
    subgraph "Domain Randomization Parameters"
        Physical["Physical Properties<br/>• Friction: [0.0, 1.7]<br/>• Added Mass: [-1, 2] kg<br/>• COM Displacement: ±0.03m"]
        
        Control["Control Parameters<br/>• Kp Scale: [0.8, 1.2]<br/>• Kd Scale: [0.8, 1.2]"]
        
        Joint["Joint Properties<br/>• Armature: [0.11, 0.13]<br/>• Friction: [0.0, 0.01]<br/>• Damping: [1.4, 1.45]"]
        
        External["External Perturbations<br/>• Push Interval: 10s<br/>• Max Push Velocity: 1.0 m/s"]
        
        AllDR["Randomized Each Episode"]
    end
    
    Physical --> AllDR
    Control --> AllDR
    Joint --> AllDR
    External --> AllDR
```

**Key differences from quadruped settings:**
- **Tighter joint ranges:** Bipeds are more sensitive to parameter variations
- **Higher push forces:** Tests balance recovery capabilities
- **COM randomization crucial:** Small COM shifts significantly affect stability

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:150-170]()

---

## Explicit Estimator Integration

### Architecture Overview

The TRON1_PF_EE variant adds a concurrent estimator network trained alongside the policy:

```mermaid
graph TD
    subgraph "TRON1_PF_EE Training Architecture"
        ObsHistory["Observation History<br/>10 frames × 31 dims<br/>= 310 dims"]
        
        CriticObs["Critic Observation<br/>10 frames × 134 dims<br/>= 1340 dims"]
        
        EstLabels["Estimator Labels<br/>17 dims ground truth"]
        
        Actor["Actor Network<br/>(standard policy)"]
        
        Critic["Critic Network<br/>hidden: [1024,256,128]"]
        
        Estimator["Estimator Network<br/>hidden: [256,128]<br/>input: 310<br/>output: 17"]
        
        ActorLoss["Policy Loss<br/>(PPO)"]
        CriticLoss["Value Loss<br/>(MSE)"]
        EstLoss["Estimator Loss<br/>(MSE)"]
    end
    
    ObsHistory --> Actor
    ObsHistory --> Estimator
    CriticObs --> Critic
    EstLabels --> EstLoss
    
    Actor --> ActorLoss
    Critic --> CriticLoss
    Estimator --> EstLoss
```

**Network specifications:**
- **Critic hidden dims:** [1024, 256, 128] (larger than actor to process privileged info)
- **Estimator hidden dims:** [256, 128] (compact for efficient inference)
- **Estimator learning rate:** 2e-4
- **Estimator epochs:** 2 per PPO update

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:175-183]()

### Estimator Training

The estimator is trained with supervised learning to predict privileged observations from history:

```python
# Estimator features (input)
estimator_features = concat(
    obs_history[0:10]  # Last 10 frames
) → 310 dims

# Estimator labels (target)
estimator_labels = concat(
    base_lin_vel,           # 3
    link_contact_states,    # 6
    foot_heights,           # 2
    terrain_normals         # 6
) → 17 dims
```

The compact 17-dimensional output focuses on the most critical state information for locomotion: velocity, contact, and terrain geometry.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee.py:127-141]()

---

## Curriculum Learning

### Terrain Curriculum

TRON1_PF uses a 10×10 terrain grid with progressive difficulty:

- **Terrain types:** smooth slope, rough slope, stairs up, stairs down, discrete obstacles
- **Terrain proportions:** [0.2, 0.2, 0.2, 0.2, 0.2] (equal distribution)
- **Curriculum enabled:** Environments move to harder terrain based on distance traveled
- **Terrain size:** 8m × 8m per tile, 4m flat platform spawn area

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:19-37]()

### Command Curriculum

Velocity command ranges expand as tracking performance improves:

| Command | Initial Range | Maximum Range |
|---------|---------------|---------------|
| **lin_vel_x** | [-0.5, 0.5] m/s | [-0.5, 0.5] m/s |
| **lin_vel_y** | [-0.6, 0.6] m/s | [-0.6, 0.6] m/s |
| **ang_vel_yaw** | [-1, 1] rad/s | [-1, 1] rad/s |

The curriculum progresses to `max_curriculum = 0.8` (80% of maximum ranges).

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:138-148]()

---

## Configuration Reference

### Key Configuration Classes

**TRON1PF_EECfg** inherits from `LeggedRobotEECfg` and customizes:

```python
class TRON1PF_EECfg(LeggedRobotEECfg):
    class env:
        num_envs = 4096
        num_single_obs = 31
        frame_stack = 10
        num_estimator_features = 310  # 31 × 10
        num_estimator_labels = 17
        num_actions = 6
    
    class terrain:
        curriculum = True
        measure_heights = True
        measured_points_x/y = [-0.3, ..., 0.3]  # 7×7 grid
    
    class init_state:
        sit_init_percent = 0.7  # 70% sit pose resets
    
    class control:
        stiffness = 42.0
        damping = 2.5
        action_scale = 0.25
    
    class rewards:
        base_height_target = 0.75
        foot_clearance_target = 0.06
        
        class periodic_reward_framework:
            gait_period = 0.5
            theta_left = 0.0
            theta_right = 0.5
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:4-137]()

### PPO Configuration

**TRON1PF_EECfgPPO** training hyperparameters:

```python
class TRON1PF_EECfgPPO(LeggedRobotEECfgPPO):
    class policy:
        init_noise_std = 0.5  # Exploration noise
        critic_hidden_dims = [1024, 256, 128]
        estimator_hidden_dims = [256, 128]
    
    class algorithm:
        estimator_lr = 2e-4
        num_estimator_epochs = 2
    
    class runner:
        experiment_name = 'tron1_pf_rough'
        save_interval = 500
        max_iterations = 7000
```

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:175-193]()

---

## Comparison: TRON1_PF vs TRON1_SF

| Feature | TRON1_PF (Point Foot) | TRON1_SF (Sole Foot) |
|---------|----------------------|---------------------|
| **DOF** | 6 (no ankle) | 8 (with ankle) |
| **Observations** | 31 (basic), varies with method | 33 (basic) |
| **Frame Stack** | 10 (EE variant) | 10 |
| **Base Height** | 0.75m target | Different target |
| **Contact Area** | Point (minimal) | Sole (larger) |
| **Complexity** | Lower (simpler) | Higher (more joints) |
| **Stability** | Dynamic balance required | More stable base |

The point foot design trades static stability for mechanical simplicity, making it ideal for studying dynamic walking algorithms and gait optimization.

**Sources:** [legged_gym/envs/tron1_pf/tron1_pf_ee/tron1_pf_ee_config.py:15]() (comparison with page [4.3.2](#4.3.2))

---

