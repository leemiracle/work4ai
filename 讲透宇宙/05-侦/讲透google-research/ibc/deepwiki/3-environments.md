<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ibc · page 3 Environments · fetched 2026-11-24 -->

# Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [environments/block_pushing/block_pushing.py](environments/block_pushing/block_pushing.py)
- [environments/particle/particle.py](environments/particle/particle.py)
- [environments/particle/particle_viz.py](environments/particle/particle_viz.py)
- [ibc/utils/make_video.py](ibc/utils/make_video.py)

</details>



This document covers the simulation environments supported by the IBC system. These environments provide standardized interfaces for training and evaluating Implicit Behavioral Cloning agents across different task domains.

For information about oracle policies that provide expert demonstrations in these environments, see [Oracle Policies](#3.3). For details about the training pipeline that uses these environments, see [Training Pipeline](#2.3).

## Environment Architecture Overview

The IBC system supports multiple environment types through a common Gym-compatible interface. Each environment provides both state-based and optionally image-based observations, with standardized action spaces and reward functions.

```mermaid
graph TB
    subgraph "Environment Types"
        PE["ParticleEnv<br/>N-dimensional navigation"]
        BP["BlockPush<br/>Manipulation tasks"]  
        BPN["BlockPushNormalized<br/>Normalized observations"]
    end
    
    subgraph "Gym Integration"
        GR["gym.register()"]
        GE["gym.Env interface"]
        AS["action_space"]
        OS["observation_space"]
    end
    
    subgraph "Task Variants"
        PV["REACH, PUSH, INSERT"]
        TV["Multi-goal navigation"]
        IV["State vs Image obs"]
    end
    
    subgraph "Support Systems"
        VIZ["Visualization<br/>particle_viz"]
        VID["Video Recording<br/>mp4_video_wrapper"]
        MET["Metrics Collection"]
    end
    
    PE --> GE
    BP --> GE
    BPN --> GE
    
    GE --> AS
    GE --> OS
    GE --> GR
    
    BP --> PV
    PE --> TV
    BP --> IV
    
    PE --> VIZ
    VID --> GE
    MET --> GE
```

Sources: [environments/particle/particle.py:33-268](), [environments/block_pushing/block_pushing.py:159-1015]()

## Particle Environment

The `ParticleEnv` class implements an N-dimensional navigation task where an agent must visit two goals in sequence. This environment is particularly useful for testing multimodal behavior and memory requirements.

### Core Architecture

```mermaid
graph TB
    subgraph "ParticleEnv Class"
        PE["ParticleEnv"]
        RS["reset()"]
        ST["step(action)"]
        RD["render()"]
        GM["get_metrics()"]
    end
    
    subgraph "Configuration"
        ND["n_dim: dimensions"]
        NS["n_steps: episode length"]
        HV["hide_velocity: bool"]
        GD["goal_distance: threshold"]
    end
    
    subgraph "State Components"
        PA["pos_agent: agent position"]
        VA["vel_agent: agent velocity"] 
        PG1["pos_first_goal"]
        PG2["pos_second_goal"]
    end
    
    subgraph "Dynamics"
        PD["PD Controller"]
        KP["k_p: position gain"]
        KV["k_v: velocity gain"]
        DT["dt: timestep"]
    end
    
    PE --> RS
    PE --> ST
    PE --> RD
    PE --> GM
    
    ND --> PE
    NS --> PE
    HV --> PE
    GD --> PE
    
    ST --> PA
    ST --> VA
    ST --> PG1
    ST --> PG2
    
    ST --> PD
    PD --> KP
    PD --> KV
    PD --> DT
```

Sources: [environments/particle/particle.py:34-125]()

### Key Features

The particle environment supports several configurable features:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `n_steps` | int | 50 | Maximum episode length |
| `n_dim` | int | 2 | Number of spatial dimensions |
| `hide_velocity` | bool | False | Hide velocity from observations |
| `dt` | float | 0.005 | Internal simulation timestep |
| `repeat_actions` | int | 10 | Action repeat factor |
| `k_p` | float | 10.0 | PD controller position gain |
| `k_v` | float | 5.0 | PD controller velocity gain |
| `goal_distance` | float | 0.05 | Success threshold distance |

The observation space dynamically adjusts based on `n_dim` and `hide_velocity` settings. Actions are position setpoints in the N-dimensional space, processed through a PD controller for realistic dynamics.

Sources: [environments/particle/particle.py:78-125]()

### Reward and Success Logic

The environment implements a sparse reward structure where success requires visiting both goals and remaining at the second goal:

```python
# Simplified reward logic from _get_reward method
reward_first = min_dist_to_first_goal < threshold
reward_second = min_dist_to_second_goal < threshold  
success = reward_first and reward_second and still_at_second_goal
```

Sources: [environments/particle/particle.py:192-220]()

## Block Pushing Environment

The block pushing environment implements robotic manipulation tasks using PyBullet simulation with an XArm robot. It supports multiple task variants and both state-based and image-based observations.

### Task Variants

```mermaid
graph TB
    subgraph "BlockTaskVariant Enum"
        REACH["REACH<br/>Move effector to block"]
        PUSH["PUSH<br/>Push block to target"]
        INSERT["INSERT<br/>Insert block into slot"]
        RN["REACH_NORMALIZED"]
        PN["PUSH_NORMALIZED"]
    end
    
    subgraph "Environment Classes"
        BP["BlockPush<br/>Raw observations"]
        BPN["BlockPushNormalized<br/>[-1,1] normalized"]
    end
    
    subgraph "Observation Modes"
        STATE["State observations<br/>poses, translations"]
        RGB["RGB observations<br/>camera images"]
        BOTH["Combined state+RGB"]
    end
    
    REACH --> BP
    PUSH --> BP
    INSERT --> BP
    RN --> BPN
    PN --> BPN
    
    BP --> STATE
    BP --> RGB
    BP --> BOTH
    BPN --> STATE
```

Sources: [environments/block_pushing/block_pushing.py:140-147](), [environments/block_pushing/block_pushing.py:733-928]()

### State Representation

The `BlockPush` environment provides rich state information through structured observations:

| Observation Key | Shape | Description |
|-----------------|-------|-------------|
| `block_translation` | (2,) | Block XY position |
| `block_orientation` | (1,) | Block yaw angle |
| `effector_translation` | (2,) | End-effector XY position |
| `effector_target_translation` | (2,) | Commanded effector position |
| `target_translation` | (2,) | Goal target XY position |
| `target_orientation` | (1,) | Goal target yaw angle |
| `rgb` | (H,W,3) | Camera image (optional) |

The `BlockPushNormalized` variant transforms these observations into normalized space using pre-computed statistics from oracle data.

Sources: [environments/block_pushing/block_pushing.py:456-465](), [environments/block_pushing/block_pushing.py:830-867]()

### Physics and Control

The environment uses PyBullet for physics simulation with the following key components:

```mermaid
graph TB
    subgraph "Physics Engine"
        PB["PyBullet Client"]
        WS["Workspace URDF"]
        XR["XArm Robot"]
        BL["Block Objects"]
        TG["Target Objects"]
    end
    
    subgraph "Control System"
        AC["Action: [dx, dy]"]
        TE["Target Effector Pose"]
        IK["Inverse Kinematics"]
        JP["Joint Positions"]
    end
    
    subgraph "Simulation Loop"
        CF["Control Frequency: 10Hz"]
        SF["Sim Frequency: 240Hz"]
        SS["Sim Steps Per Control"]
    end
    
    AC --> TE
    TE --> IK
    IK --> JP
    JP --> XR
    
    XR --> PB
    WS --> PB
    BL --> PB
    TG --> PB
    
    CF --> SS
    SF --> SS
    SS --> PB
```

Sources: [environments/block_pushing/block_pushing.py:467-515](), [environments/block_pushing/block_pushing.py:307-350]()

## Environment Registration

All environments register with OpenAI Gym using a systematic naming convention and entry point system:

```mermaid
graph LR
    subgraph "Registration System"
        BEF["build_env_name()"]
        REG["gym.register()"]
        ESP["env_specs registry"]
    end
    
    subgraph "Naming Convention"
        TASK["Task: Reach/Push/Insert"]
        OBS["Obs: Rgb suffix"]
        NORM["Norm: Normalized suffix"]
        SHARE["Share: Shared prefix"]
    end
    
    subgraph "Registered Names"
        BP0["BlockPush-v0"]
        BPN0["BlockPushNormalized-v0"]
        BPR0["BlockPushRgb-v0"]
        PE0["Particle-v0"]
    end
    
    BEF --> REG
    REG --> ESP
    
    TASK --> BEF
    OBS --> BEF
    NORM --> BEF
    SHARE --> BEF
    
    BEF --> BP0
    BEF --> BPN0
    BEF --> BPR0
    REG --> PE0
```

The `build_env_name` function constructs environment names programmatically based on configuration parameters, enabling flexible environment creation.

Sources: [environments/block_pushing/block_pushing.py:120-137](), [environments/block_pushing/block_pushing.py:947-1015](), [environments/particle/particle.py:265-268]()

## Visualization and Recording

The environment system includes comprehensive visualization and video recording capabilities for policy evaluation and debugging.

### Particle Visualization

The `particle_viz` module provides specialized plotting functions for the particle environment:

```mermaid
graph TB
    subgraph "Visualization Functions"
        V2D["visualize_2d()<br/>Top-down trajectory"]
        VND["visualize_nd()<br/>Time-series plots"]
        MVT["make_vector_traj()<br/>Data conversion"]
    end
    
    subgraph "Plot Elements"
        AG["Agent trajectory"]
        G1["First goal (green)"]
        G2["Second goal (blue)"]
        AC["Action setpoints (red X)"]
    end
    
    subgraph "Output Formats"
        PLT["matplotlib.pyplot"]
        PNG["PNG files"]
        RGB["RGB arrays"]
    end
    
    V2D --> AG
    V2D --> G1
    V2D --> G2
    V2D --> AC
    
    VND --> AG
    VND --> G1
    VND --> G2
    VND --> AC
    
    MVT --> V2D
    MVT --> VND
    
    V2D --> PLT
    VND --> PLT
    PLT --> PNG
    PLT --> RGB
```

Sources: [environments/particle/particle_viz.py:35-150]()

### Video Recording Integration

The `make_video` utility provides standardized video recording across all environments:

```python
# Video recording workflow
policy = strategy_policy.StrategyPyTFEagerPolicy(agent.policy, strategy)
video_env = mp4_video_wrapper.Mp4VideoWrapper(env, control_frequency)
driver = py_driver.PyDriver(video_env, policy, max_episodes=1)
driver.run(time_step, initial_policy_state)
```

This system automatically handles frame capture, encoding, and file output for policy evaluation videos.

Sources: [ibc/utils/make_video.py:28-46]()

---

