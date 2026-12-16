<!-- source: DeepWiki mcp.deepwiki.com · repo lupinjia/LeggedGym-Ex · page 6 Domain Randomization · fetched 2026-12-07 -->

# Domain Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/simulator/simulator.py](legged_gym/simulator/simulator.py)

</details>



## Purpose and Scope

This document provides a comprehensive explanation of the domain randomization system in LeggedGym-Ex. Domain randomization is a critical technique for achieving robust sim-to-real transfer by training policies across a wide distribution of physical parameters. The system implements 7 categories of randomization covering physical properties, control parameters, and external perturbations.

For information about how domain randomization parameters are used in specific RL methods, see [RL Method Implementations](#5). For details on the privileged observation system that exposes these parameters to critic networks, see [Observation and Reward Architecture](#2.3).

---

## Overview

Domain randomization improves policy robustness by exposing the agent to diverse physical conditions during training. Instead of learning a policy for a single set of parameters, the agent learns to perform well across a distribution of environments with varying friction, mass, PD gains, and other physical properties. This diversity helps bridge the reality gap when deploying policies on physical robots.

**Key Benefits:**
- **Sim-to-Real Transfer**: Policies trained with domain randomization generalize better to real-world conditions where physical parameters are uncertain
- **Robustness**: Agents learn control strategies that are less sensitive to modeling errors and parameter variations
- **Privileged Learning**: Randomized parameters can be provided as privileged observations to the critic, enabling asymmetric actor-critic training

---

## Architecture

Domain randomization is implemented through a three-layer architecture: abstract interface definition, simulator-specific implementation, and environment-level orchestration.

### Domain Randomization System Architecture

```mermaid
graph TB
    subgraph "Configuration Layer"
        Config["LeggedRobotCfg.domain_rand<br/>Lines 158-194"]
        
        Config --> ConfigPhysical["Physical Properties<br/>• randomize_friction<br/>• randomize_base_mass<br/>• randomize_com_displacement"]
        
        Config --> ConfigControl["Control Parameters<br/>• randomize_pd_gain<br/>• randomize_joint_armature<br/>• randomize_joint_friction<br/>• randomize_joint_damping"]
        
        Config --> ConfigPerturbation["External Perturbations<br/>• push_robots<br/>• push_links<br/>• randomize_ctrl_delay"]
    end
    
    subgraph "Abstract Interface"
        SimABC["Simulator ABC<br/>simulator.py:184-250"]
        
        SimABC --> InitDR["_init_domain_params()"]
        SimABC --> RandFriction["_randomize_friction(env_ids)"]
        SimABC --> RandMass["_randomize_base_mass(env_ids)"]
        SimABC --> RandCOM["_randomize_com_displacement(env_ids)"]
        SimABC --> RandPD["_randomize_pd_gain(env_ids)"]
        SimABC --> RandJoint["_randomize_joint_*()"]
        SimABC --> PushRobots["push_robots()"]
        SimABC --> PushLinks["push_links()"]
    end
    
    subgraph "Simulator Implementations"
        IsaacGym["IsaacGymSimulator<br/>Randomize at creation time"]
        Genesis["GenesisSimulator<br/>Runtime randomization"]
        IsaacLab["IsaacLabSimulator<br/>Runtime randomization"]
    end
    
    subgraph "Environment Layer"
        LeggedRobot["LeggedRobot<br/>legged_robot.py"]
        
        LeggedRobot --> ResetIdx["reset_idx(env_ids)<br/>Calls simulator.reset_idx()"]
        LeggedRobot --> PostPhysics["_post_physics_step_callback()<br/>Calls push_robots/push_links"]
        LeggedRobot --> PrivObs["compute_observations()<br/>Exposes DR params as privileged obs"]
    end
    
    subgraph "Domain Randomization Properties"
        DRProps["Simulator Properties<br/>Lines 546-624"]
        
        DRProps --> PropFriction["dr_friction_values"]
        DRProps --> PropMass["dr_added_base_mass"]
        DRProps --> PropCOM["dr_base_com_bias"]
        DRProps --> PropPush["dr_rand_push_vels"]
        DRProps --> PropPD["dr_kp_scale, dr_kd_scale"]
        DRProps --> PropJoint["dr_joint_armature<br/>dr_joint_friction<br/>dr_joint_damping"]
    end
    
    Config --> SimABC
    SimABC --> IsaacGym
    SimABC --> Genesis
    SimABC --> IsaacLab
    
    IsaacGym --> LeggedRobot
    Genesis --> LeggedRobot
    IsaacLab --> LeggedRobot
    
    LeggedRobot --> DRProps
    DRProps --> PrivObs
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194](), [legged_gym/simulator/simulator.py:184-250](), [legged_gym/simulator/simulator.py:546-624](), [legged_gym/envs/base/legged_robot.py:95-150]()

---

## Domain Randomization Types

The system implements 7 distinct categories of domain randomization, organized into three functional groups:

### Summary Table

| Category | Parameters | Randomization Timing | Privileged Obs | Configuration |
|----------|-----------|---------------------|----------------|---------------|
| **Friction** | Material friction coefficient | Per-reset | ✓ | `friction_range: [0.5, 1.25]` |
| **Base Mass** | Added mass to base link | Per-reset | ✓ | `added_mass_range: [-1., 1.]` kg |
| **COM Displacement** | Center of mass offset | Per-reset | ✓ | `com_pos_x/y/z_range: [-0.01, 0.01]` m |
| **PD Gains** | Proportional/derivative gain scaling | Per-reset | ✓ | `kp_range: [0.8, 1.2]`, `kd_range: [0.8, 1.2]` |
| **Joint Properties** | Armature, friction, damping | Per-reset | ✓ | See [6.2](#6.2) |
| **Push Robots** | Velocity perturbations to base | Periodic (every 15s) | ✓ | `max_push_vel_xy: 1.0` m/s |
| **Push Links** | Force perturbations to links | Periodic (every 15s) | ✗ | `max_push_force: 10.0` N |

**Note:** Control delay randomization is an additional parameter that affects action timing rather than physical properties.

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

### Randomization Timing and Lifecycle

```mermaid
graph LR
    subgraph "Environment Creation"
        Create["_create_envs()"]
        Create --> InitDR["_init_domain_params()<br/>Initialize DR buffers"]
    end
    
    subgraph "Episode Reset"
        ResetIdx["reset_idx(env_ids)"]
        ResetIdx --> RandPhysical["Randomize Physical Properties<br/>• friction<br/>• mass<br/>• COM"]
        ResetIdx --> RandControl["Randomize Control Params<br/>• PD gains<br/>• joint properties"]
        ResetIdx --> RandDelay["Randomize Control Delay<br/>action_delay buffer"]
    end
    
    subgraph "During Episode"
        Step["step(actions)"]
        Step --> PostPhysics["_post_physics_step_callback()"]
        PostPhysics --> CheckPush{{"Every push_interval steps?"}}
        CheckPush -->|Yes| PushRobots["push_robots()<br/>Apply velocity perturbation"]
        CheckPush -->|Yes| PushLinks["push_links()<br/>Apply force perturbation"]
        CheckPush -->|No| Continue["Continue simulation"]
    end
    
    Create --> ResetIdx
    ResetIdx --> Step
    PushRobots --> Step
    PushLinks --> Step
    Continue --> Step
```

**Sources:** [legged_gym/envs/base/legged_robot.py:95-150](), [legged_gym/envs/base/legged_robot.py:305-323]()

---

## Configuration System

Domain randomization parameters are configured through the `LeggedRobotCfg.domain_rand` class. Each randomization type has a boolean flag to enable/disable it and associated range parameters.

### Configuration Structure

```mermaid
graph TB
    subgraph "LeggedRobotCfg.domain_rand"
        DR["domain_rand class<br/>Lines 158-194"]
        
        DR --> Friction["randomize_friction: bool<br/>friction_range: [0.5, 1.25]"]
        DR --> Mass["randomize_base_mass: bool<br/>added_mass_range: [-1., 1.] kg"]
        DR --> COM["randomize_com_displacement: bool<br/>com_pos_x_range: [-0.01, 0.01]<br/>com_pos_y_range: [-0.01, 0.01]<br/>com_pos_z_range: [-0.01, 0.01]"]
        DR --> PD["randomize_pd_gain: bool<br/>kp_range: [0.8, 1.2]<br/>kd_range: [0.8, 1.2]"]
        DR --> Armature["randomize_joint_armature: bool<br/>joint_armature_range: [0.0, 0.05]"]
        DR --> JFriction["randomize_joint_friction: bool<br/>joint_friction_range: [0.0, 0.1]"]
        DR --> Damping["randomize_joint_damping: bool<br/>joint_damping_range: [0.0, 1.0]"]
        DR --> PRobots["push_robots: bool<br/>push_interval_s: 15<br/>max_push_vel_xy: 1.0"]
        DR --> PLinks["push_links: bool<br/>push_links_interval_s: 15<br/>max_push_force: 10.0"]
        DR --> Delay["randomize_ctrl_delay: bool<br/>ctrl_delay_step_range: [0, 1]"]
    end
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

### Example Configuration

```python
class domain_rand:
    # Physical properties
    randomize_friction = True
    friction_range = [0.5, 1.25]  # 0.5x to 1.25x of base friction
    
    randomize_base_mass = True
    added_mass_range = [-1., 1.]  # ±1 kg variation
    
    randomize_com_displacement = True
    com_pos_x_range = [-0.01, 0.01]  # ±1 cm in x
    com_pos_y_range = [-0.01, 0.01]  # ±1 cm in y
    com_pos_z_range = [-0.01, 0.01]  # ±1 cm in z
    
    # Control parameters
    randomize_pd_gain = False  # Often disabled for stability
    kp_range = [0.8, 1.2]      # ±20% PD gain variation
    kd_range = [0.8, 1.2]
    
    # Joint properties (use with caution in Genesis)
    randomize_joint_armature = False
    randomize_joint_friction = False
    randomize_joint_damping = False
    
    # External perturbations
    push_robots = True
    push_interval_s = 15       # Every 15 seconds
    max_push_vel_xy = 1.       # Up to 1 m/s velocity impulse
    
    push_links = False
    push_links_interval_s = 15.0
    max_push_force = 10.0      # Up to 10 N force on links
    
    # Control delay
    randomize_ctrl_delay = False
    ctrl_delay_step_range = [0, 1]  # 0-1 step delay
```

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

---

## Privileged Observations

Domain randomization parameters are exposed as privileged observations to the critic network, enabling asymmetric actor-critic training. The actor observes only proprioceptive state, while the critic has access to ground-truth randomization parameters.

### Privileged Observation Computation

The privileged observation buffer includes domain randomization parameters alongside standard observations:

```mermaid
graph LR
    subgraph "Standard Observations"
        StdObs["• base_lin_vel<br/>• base_ang_vel<br/>• projected_gravity<br/>• commands<br/>• dof_pos<br/>• dof_vel<br/>• actions"]
    end
    
    subgraph "Domain Randomization Parameters"
        DRParams["• dr_friction_values<br/>• dr_added_base_mass<br/>• dr_base_com_bias<br/>• dr_rand_push_vels"]
    end
    
    subgraph "Optional Components"
        Optional["• measured_heights<br/>(if terrain.measure_heights)"]
    end
    
    StdObs --> Concat["torch.cat()"]
    DRParams --> Concat
    Optional --> Concat
    
    Concat --> PrivObsBuf["privileged_obs_buf<br/>Lines 199-222"]
```

**Sources:** [legged_gym/envs/base/legged_robot.py:199-222]()

### Code Implementation

The privileged observation computation is performed in `compute_observations()`:

```python
# Standard observations (actor)
self.obs_buf = torch.cat((
    self.simulator.base_lin_vel * self.obs_scales.lin_vel,
    self.simulator.projected_gravity,
    self.simulator.base_ang_vel * self.obs_scales.ang_vel,
    self.commands[:, :3] * self.commands_scale,
    (self.simulator.dof_pos - self.simulator.default_dof_pos) * self.obs_scales.dof_pos,
    self.simulator.dof_vel * self.obs_scales.dof_vel,
    self.actions
), dim=-1)

# Privileged observations (critic)
if self.num_privileged_obs is not None:
    self.privileged_obs_buf = torch.cat((
        self.simulator.base_lin_vel * self.obs_scales.lin_vel,
        self.simulator.base_ang_vel * self.obs_scales.ang_vel,
        self.simulator.projected_gravity,
        self.commands[:, :3] * self.commands_scale,
        (self.simulator.dof_pos - self.simulator.default_dof_pos) * self.obs_scales.dof_pos,
        self.simulator.dof_vel * self.obs_scales.dof_vel,
        self.actions,
        self.last_actions,
        self.simulator.dr_friction_values,        # 1 dim
        self.simulator.dr_added_base_mass,        # 1 dim
        self.simulator.dr_base_com_bias,          # 3 dims
        self.simulator.dr_rand_push_vels[:, :2],  # 2 dims
    ), dim=-1)
```

**Privileged observation dimensions:** Standard obs + 7 additional dimensions for domain randomization parameters.

**Sources:** [legged_gym/envs/base/legged_robot.py:174-222]()

---

## Simulator Backend Differences

Different simulator backends implement domain randomization differently due to their architectural constraints:

### Backend Comparison

| Feature | IsaacGym | Genesis | IsaacLab |
|---------|----------|---------|----------|
| **Friction randomization** | Creation-time | Runtime | Runtime |
| **Mass randomization** | Creation-time | Runtime | Runtime |
| **COM randomization** | Creation-time | Runtime | Runtime |
| **PD gain randomization** | Runtime | Runtime | Runtime |
| **Joint property randomization** | Supported | Limited* | Supported |
| **Push robots/links** | Supported | Supported | Supported |

**Note:** Genesis can randomize joint properties (armature, friction, damping), but it requires batching DOF/link info which significantly slows simulation. The configuration warns against enabling these flags in Genesis (see [legged_robot_config.py:181-183]()).

**Sources:** [legged_gym/envs/base/legged_robot_config.py:181-183]()

---

## Usage in RL Methods

Domain randomization is used across all RL methods in LeggedGym-Ex. Different methods may leverage privileged observations differently:

### Method-Specific Usage

| Method | Uses Privileged Obs | DR Parameter Usage |
|--------|---------------------|-------------------|
| **Vanilla** | Optional | Standard asymmetric training if enabled |
| **Walk These Ways** | Yes | Critic observes DR params + behavior params |
| **Teacher-Student** | Yes | Teacher has full DR params, student learns from history |
| **Explicit Estimator** | Yes | DR params used as estimator labels |
| **DreamWaQ** | Yes | DR params + VAE latent representation |
| **Constraints as Terminations** | Optional | Same as vanilla |

For detailed information on how each method uses domain randomization, see:
- [Walk These Ways](#4.2.2)
- [Teacher-Student](#4.2.3)
- [Explicit Estimator](#4.2.4)

---

## Sub-Pages

This page provides an overview of the domain randomization system. For detailed information on specific randomization categories, see:

- **[6.1 Physical Property Randomization](#6.1)**: Friction, base mass, and center of mass displacement
- **[6.2 Control and Joint Randomization](#6.2)**: PD gain scaling and joint properties (armature, friction, damping)
- **[6.3 External Perturbations](#6.3)**: Push robots, push links, and control delay randomization

---

## Best Practices

**Recommended Configuration:**
1. **Always enable:** Friction, base mass, COM displacement, push robots
2. **Use with caution:** PD gain randomization (can destabilize training)
3. **Avoid in Genesis:** Joint armature/friction/damping (performance penalty)
4. **Moderate ranges:** Start conservative and increase if sim-to-real gap persists

**Tuning Guidelines:**
- **Friction range:** `[0.5, 1.25]` covers most real-world surfaces
- **Added mass:** `[-1, 1]` kg for small robots, `[-2, 2]` kg for larger robots
- **COM displacement:** `[-0.01, 0.01]` m is usually sufficient
- **Push interval:** 15 seconds balances robustness and stability
- **PD gain variation:** `[0.9, 1.1]` if enabled (narrower than default)

**Sources:** [legged_gym/envs/base/legged_robot_config.py:158-194]()

---

