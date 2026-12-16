<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · page 3 Environment System · fetched 2026-12-07 -->

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py)

</details>



## Purpose and Scope

The Environment System defines the complete Markov Decision Process (MDP) configuration for locomotion tasks in the lab.flamingo extension. It builds on Isaac Lab's `ManagerBasedRLEnv` base class by providing modular, composable configuration classes that specify robot assets, observation groups, reward functions, command generators, event handlers, and terrain setups.

This page provides a comprehensive overview of the environment configuration architecture and how MDP components are structured. For detailed information about specific subsystems, see:
- [Observation System](#3.2) - Four-group observation architecture details
- [Reward System](#3.3) - Reward term implementation and weights
- [Actions, Commands, and Events](#3.4) - Control interfaces and event handling
- [Terrain and Scene Setup](#3.5) - Terrain generation and sensor placement
- [Task Registration](#3.6) - How environments are registered with gym.make

**Sources:** High-level system architecture diagrams, [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:1-284](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:1-353]()

---

## Configuration Hierarchy

Environment configurations are organized in a hierarchical class structure using `@configclass` decorators. Each task inherits from a base environment configuration and customizes specific components.

```mermaid
graph TD
    ManagerBasedRLEnvCfg["ManagerBasedRLEnvCfg<br/>(Isaac Lab base class)"]
    
    LocomotionVelocityFlatEnvCfg["LocomotionVelocityFlatEnvCfg<br/>Base flat terrain velocity tasks"]
    LocomotionVelocityRoughEnvCfg["LocomotionVelocityRoughEnvCfg<br/>Base rough terrain velocity tasks"]
    
    FlamingoFlatStandDrive["FlamingoFlatEnvCfg<br/>flat_env_stand_drive_cfg.py<br/>Basic locomotion on flat plane"]
    FlamingoFlatTrackJump["FlamingoFlatEnvCfg<br/>flat_env_track_jump_cfg.py<br/>Jumping with event-based rewards"]
    FlamingoFlatTrackZ["FlamingoFlatEnvCfg<br/>flat_env_track_z_cfg.py<br/>Height tracking commands"]
    
    FlamingoRoughStandDrive["FlamingoRoughEnvCfg<br/>rough_env_stand_drive_cfg.py<br/>Locomotion on procedural terrain"]
    
    FlamingoFlatStandDrive_PLAY["FlamingoFlatEnvCfg_PLAY<br/>Reduced randomization<br/>Visualization enabled"]
    FlamingoRoughStandDrive_PLAY["FlamingoRoughEnvCfg_PLAY<br/>Smaller scene<br/>Disabled noise"]
    
    ManagerBasedRLEnvCfg --> LocomotionVelocityFlatEnvCfg
    ManagerBasedRLEnvCfg --> LocomotionVelocityRoughEnvCfg
    
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatStandDrive
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatTrackJump
    LocomotionVelocityFlatEnvCfg --> FlamingoFlatTrackZ
    
    LocomotionVelocityRoughEnvCfg --> FlamingoRoughStandDrive
    
    FlamingoFlatStandDrive --> FlamingoFlatStandDrive_PLAY
    FlamingoRoughStandDrive --> FlamingoRoughStandDrive_PLAY
```

Each environment configuration typically includes:
- `SceneCfg` - Robot asset, sensors, terrain definition
- `ObservationsCfg` - Four observation groups (see [Observation System](#3.2))
- `RewardsCfg` - Weighted reward terms
- `CommandsCfg` - Command generators (velocity, position, events)
- `EventsCfg` - Reset, randomization, interval events
- `TerminationsCfg` - Episode termination conditions
- `CurriculumCfg` - Adaptive difficulty progression

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:12-16](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:13-17]()

---

## Scene Definition

The scene defines the physical simulation environment including the robot articulation, sensors, and terrain. Scene components are configured in the `__post_init__` method after parent class initialization.

```mermaid
graph LR
    subgraph "SceneCfg Components"
        Robot["robot<br/>ArticulationCfg<br/>FLAMINGO_CFG / HUMANOID_CFG"]
        Terrain["terrain<br/>TerrainImporterCfg<br/>plane / ROUGH_TERRAINS_CFG"]
        
        subgraph "Sensors"
            HeightScanner["height_scanner<br/>RayCasterCfg<br/>0.8×0.8m grid"]
            BaseHeight["base_height_scanner<br/>RayCasterCfg<br/>0.025×0.025m fine"]
            WheelHeight["left/right_wheel_height_scanner<br/>RayCasterCfg<br/>0.025×0.025m fine"]
            ContactForces["contact_forces<br/>ContactSensorCfg<br/>history_length: 3"]
            MaskSensors["left/right_mask_sensor<br/>LiftMaskCfg<br/>gradient_threshold: 0.03"]
        end
    end
    
    Robot --> PhysicsEngine["Isaac Sim Physics Engine"]
    Terrain --> PhysicsEngine
    
    HeightScanner --> ObservationSystem["Observation Functions"]
    BaseHeight --> ObservationSystem
    WheelHeight --> ObservationSystem
    ContactForces --> ObservationSystem
    MaskSensors --> ObservationSystem
```

### Robot Configuration

The robot asset is specified using the `replace()` method to set the prim path:

```python
self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
```

Available robot configurations:
- `FLAMINGO_CFG` - Full Flamingo robot (rev.0.1.4, rev.03_1_1)
- `FLAMINGO_LIGHT_CFG` - Lightweight educational variant
- `HUMANOID_CFG` - Bipedal humanoid robot

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:138-156](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:213-226]()

### Sensor Configuration

Sensors can be selectively disabled by setting them to `None` in `__post_init__`. This is common for flat terrain tasks that don't require height scanning:

```python
# Disable height scanners for flat terrain
self.scene.height_scanner = None
self.scene.base_height_scanner = None
self.scene.left_wheel_height_scanner = None
self.scene.right_wheel_height_scanner = None
self.scene.left_mask_sensor = None
self.scene.right_mask_sensor = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:148-161](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:158-169]()

### Terrain Configuration

Terrain type is specified in the scene configuration:

| Terrain Type | Configuration | Use Case |
|--------------|--------------|----------|
| `"plane"` | `terrain_generator = None` | Flat ground tasks (stand_drive, track_jump, track_z) |
| `ROUGH_TERRAINS_CFG` | `HfRandomUniformTerrainCfg`, `MeshRandomGridTerrainCfg` | Rough terrain locomotion with curriculum |
| `STAIR_TERRAINS_CFG` | `HfPyramidStairsTerrainCfg`, `MeshPyramidStairsTerrainCfg` | Stair climbing and position tasks |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:141-146]()

---

## MDP Component Architecture

The environment configuration assembles MDP components that define the reinforcement learning problem structure.

```mermaid
graph TB
    subgraph "Environment Configuration Class"
        SceneCfg["SceneCfg<br/>robot, sensors, terrain"]
        ObservationsCfg["ObservationsCfg<br/>stack_policy, none_stack_policy<br/>stack_critic, none_stack_critic"]
        ActionsCfg["ActionsCfg<br/>joint_pos (hip, shoulder, leg)<br/>joint_vel (wheels)"]
        CommandsCfg["CommandsCfg<br/>base_velocity, position<br/>roll_pitch, event"]
        RewardsCfg["RewardsCfg<br/>RewTerm definitions<br/>weights and params"]
        EventsCfg["EventsCfg<br/>reset_base, reset_robot_joints<br/>push_robot, add_base_mass<br/>physics_material"]
        TerminationsCfg["TerminationsCfg<br/>time_out, base_contact<br/>terrain_out_of_bounds"]
        CurriculumCfg["CurriculumCfg<br/>terrain_levels<br/>modify_base_velocity_range"]
    end
    
    subgraph "Runtime MDP Loop"
        State["State: Observations<br/>From observation functions"]
        Action["Action: Joint commands<br/>From policy network"]
        Reward["Reward: Weighted sum<br/>From reward functions"]
        Done["Done: Boolean<br/>From termination conditions"]
    end
    
    ObservationsCfg --> State
    ActionsCfg --> Action
    RewardsCfg --> Reward
    TerminationsCfg --> Done
    
    State --> PolicyNetwork["Policy Network"]
    PolicyNetwork --> Action
    Action --> PhysicsStep["Physics Simulation Step"]
    PhysicsStep --> State
    PhysicsStep --> Reward
    PhysicsStep --> Done
    
    CommandsCfg -.-> State
    EventsCfg -.-> PhysicsStep
    CurriculumCfg -.-> CommandsCfg
    CurriculumCfg -.-> EventsCfg
```

**Sources:** High-level system architecture Diagram 3, [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:44-143]()

---

## Configuration File Structure

Environment configuration files follow a consistent structure with nested configuration classes and a main environment class that inherits from a base configuration.

### Typical File Organization

```mermaid
graph TD
    ConfigFile["environment_cfg.py"]
    
    subgraph "Configuration Classes"
        RewardsCfg["@configclass<br/>FlamingoRewardsCfg<br/>RewTerm definitions with weights"]
        CommandsCfg["@configclass<br/>FlamingocommandsCfg<br/>Command generator configs (optional)"]
        CurriculumCfg["@configclass<br/>FlamingoCurriculumCfg<br/>CurrTerm definitions (optional)"]
        EnvCfg["@configclass<br/>FlamingoFlatEnvCfg / FlamingoRoughEnvCfg<br/>Main environment configuration"]
        PlayCfg["@configclass<br/>FlamingoFlatEnvCfg_PLAY<br/>Evaluation variant"]
    end
    
    ConfigFile --> RewardsCfg
    ConfigFile --> CommandsCfg
    ConfigFile --> CurriculumCfg
    ConfigFile --> EnvCfg
    ConfigFile --> PlayCfg
    
    EnvCfg -.->|"uses"| RewardsCfg
    EnvCfg -.->|"uses"| CommandsCfg
    EnvCfg -.->|"uses"| CurriculumCfg
    PlayCfg -.->|"inherits"| EnvCfg
```

### Rewards Configuration Example

Reward terms are defined as `RewTerm` objects with function references, weights, and parameters:

```python
@configclass
class FlamingoRewardsCfg():
    # Tracking tasks
    track_lin_vel_xy_exp = RewTerm(
        func=mdp.track_lin_vel_xy_link_exp, 
        weight=2.0, 
        params={"command_name": "base_velocity", "std": math.sqrt(0.25)}
    )
    track_ang_vel_z_exp = RewTerm(
        func=mdp.track_ang_vel_z_link_exp, 
        weight=1.0, 
        params={"command_name": "base_velocity", "std": math.sqrt(0.25)}
    )
    
    # Penalties
    termination_penalty = RewTerm(func=mdp.is_terminated, weight=-200.0)
    flat_orientation_l2 = RewTerm(func=mdp.flat_orientation_l2, weight=-5.0)
    dof_torques_l2 = RewTerm(func=mdp.joint_torques_l2, weight=-5.0e-5)
    action_rate_l2 = RewTerm(func=mdp.action_rate_l2, weight=-0.01)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:33-125](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:44-143]()

### Main Environment Configuration

The main configuration class customizes the inherited base class in `__post_init__`:

```python
@configclass
class FlamingoFlatEnvCfg(LocomotionVelocityFlatEnvCfg):
    
    rewards: FlamingoRewardsCfg = FlamingoRewardsCfg()
    curriculum: FlamingoCurriculumCfg = FlamingoCurriculumCfg()  # Optional
    
    def __post_init__(self):
        super().__post_init__()  # Initialize parent first
        
        # Scene configuration
        self.scene.robot = FLAMINGO_CFG.replace(prim_path="{ENV_REGEX_NS}/Robot")
        self.scene.terrain.terrain_type = "plane"
        
        # Disable sensors not needed for flat terrain
        self.scene.height_scanner = None
        
        # Disable observation terms
        self.observations.none_stack_policy.height_scan = None
        
        # Event configuration
        self.events.reset_robot_joints.params["position_range"] = (-0.1, 0.1)
        self.events.push_robot.params = {
            "velocity_range": {"x": (-1.0, 1.0), "y": (-1.0, 1.0), "z": (-1.0, 1.0)}
        }
        
        # Command ranges
        self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)
        self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:128-221]()

### Play Configuration Variant

Play configurations inherit from training configurations and reduce randomization:

```python
@configclass
class FlamingoFlatEnvCfg_PLAY(FlamingoFlatEnvCfg):
    
    def __post_init__(self):
        super().__post_init__()
        
        # Longer episodes for evaluation
        self.episode_length_s = 20.0
        
        # Enable visualization
        self.debug_vis = True
        self.sim.render_interval = self.decimation
        
        # Disable observation noise
        self.observations.stack_policy.enable_corruption = False
        self.observations.none_stack_policy.enable_corruption = False
        
        # Reduce domain randomization
        self.events.reset_robot_joints.params["position_range"] = (-0.0, 0.0)
        self.events.push_robot.params = {
            "velocity_range": {"x": (0.0, 0.0), "y": (0.0, 0.0), "z": (0.0, 0.0)}
        }
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:224-284](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:232-294]()

---

## Event System Configuration

Events control three phases of environment randomization and resetting:

```mermaid
graph TD
    subgraph "Startup Events - Episode 0"
        StartupRandom["Domain Randomization<br/>Executed once at initialization"]
        PhysicsMaterial["physics_material<br/>Friction ranges"]
        ActuatorGains["Actuator gains randomization"]
        BaseMass["add_base_mass<br/>Mass distribution"]
    end
    
    subgraph "Reset Events - Every Episode"
        EpisodeReset["Episode Reset Events<br/>Executed at episode start"]
        ResetBase["reset_base<br/>Pose and velocity ranges"]
        ResetJoints["reset_robot_joints<br/>Joint position ranges"]
    end
    
    subgraph "Interval Events - During Episode"
        IntervalEvents["Interval Events<br/>Triggered periodically"]
        PushRobot["push_robot<br/>External disturbances"]
        ResampleCommands["Command resampling<br/>base_velocity, position, etc."]
    end
    
    StartupRandom --> PhysicsMaterial
    StartupRandom --> ActuatorGains
    StartupRandom --> BaseMass
    
    EpisodeReset --> ResetBase
    EpisodeReset --> ResetJoints
    
    IntervalEvents --> PushRobot
    IntervalEvents --> ResampleCommands
```

### Physics Material Randomization

Friction properties are randomized at startup for sim-to-real robustness:

```python
self.events.physics_material.params["asset_cfg"].body_names = [".*_link"]
self.events.physics_material.params["static_friction_range"] = (0.3, 1.2)
self.events.physics_material.params["dynamic_friction_range"] = (0.3, 0.8)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:191-194]()

### Base Mass Randomization

Robot mass is randomized to simulate payload variations:

```python
self.events.add_base_mass.params["asset_cfg"].body_names = ["base_link"]
self.events.add_base_mass.params["mass_distribution_params"] = (-0.75, 3.0)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:187-189]()

### Reset Events

Episode resets randomize initial pose and velocity:

```python
self.events.reset_base.params = {
    "pose_range": {"x": (-0.5, 0.5), "y": (-0.5, 0.5), "yaw": (-3.14, 3.14)},
    "velocity_range": {
        "x": (0.0, 0.0),
        "y": (0.0, 0.0),
        "z": (0.0, 0.0),
        "roll": (-0.25, 0.25),
        "pitch": (-0.25, 0.25),
        "yaw": (0.0, 0.0),
    },
}

self.events.reset_robot_joints.params["position_range"] = (-0.1, 0.1)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:195-205](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:180-181]()

### Interval Events

External disturbances are applied periodically during episodes:

```python
self.events.push_robot.interval_range_s = (13.0, 15.0)
self.events.push_robot.params = {
    "velocity_range": {"x": (-1.0, 1.0), "y": (-1.0, 1.0), "z": (-1.0, 1.0)},
}
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:183-186]()

---

## Command Configuration

Commands provide target values for the policy to track. Different tasks use different command types:

| Command Type | Class | Parameters | Tasks |
|--------------|-------|------------|-------|
| `base_velocity` | `UniformVelocityCommandCfg` | `lin_vel_x`, `lin_vel_y`, `ang_vel_z`, `pos_z` | Most velocity tasks |
| `position` | `TerrainBasedPose2dCommandCfg` | Target pose on terrain | Position reaching tasks |
| `event` | `EventCommandCfg` | `event_during_time`, `rel_standing_envs` | Jump task |
| `roll_pitch` | `UniformPositionCommandCfg` | Target roll/pitch angles | Orientation tracking tasks |

### Base Velocity Command Configuration

```python
self.commands.base_velocity.resampling_time_range = (9.0, 13.0)
self.commands.base_velocity.rel_standing_envs = 0.2  # 20% standing
self.commands.base_velocity.ranges.lin_vel_x = (-1.5, 1.5)
self.commands.base_velocity.ranges.lin_vel_y = (0.0, 0.0)
self.commands.base_velocity.ranges.ang_vel_z = (-2.5, 2.5)
self.commands.base_velocity.ranges.pos_z = (0.0, 0.0)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:207-212]()

### Event Command Configuration (Jump Task)

Event commands trigger time-limited behaviors:

```python
@configclass
class FlamingocommandsCfg(CommandsCfg):
    event = mdp.EventCommandCfg(
        asset_name="robot",
        resampling_time_range=(3.0, 5.0),
        rel_standing_envs=0.1,  # 10% standing (not jumping)
        event_during_time=1.2,  # Event duration in seconds
        debug_vis=True,
    )
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:22-29]()

---

## Curriculum Configuration

Curriculum learning progressively increases task difficulty. Two main curriculum types are used:

### Terrain Curriculum

Rough terrain environments use terrain-based curriculum (configured in base class):
- Tracks success rate per terrain level
- Promotes robots to harder terrain when performance threshold is met
- Automatically managed by `ManagerBasedRLEnv`

### Command Range Curriculum

Command ranges are gradually expanded during training:

```python
@configclass
class FlamingoCurriculumCfg(CurriculumCfg):
    
    modify_base_velocity_range = CurrTerm(
        func=mdp.modify_base_velocity_range,
        params={
            "term_name": "base_velocity",
            "mod_range": {"lin_vel_x": (-2.0, 2.0), "ang_vel_z": (-3.14, 3.14)},
            "num_steps": 25000,
        },
    )
```

This curriculum linearly interpolates command ranges from initial values to `mod_range` over `num_steps` training iterations.

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:20-30](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:21-34]()

---

## Termination Configuration

Terminations define when episodes should end prematurely:

```mermaid
graph LR
    subgraph "Termination Conditions"
        TimeOut["time_out<br/>Episode length exceeded"]
        BaseContact["base_contact<br/>Illegal body contacts"]
        TerrainBounds["terrain_out_of_bounds<br/>Robot left terrain (rough only)"]
    end
    
    TimeOut --> EpisodeEnd["Episode Termination"]
    BaseContact --> EpisodeEnd
    TerrainBounds --> EpisodeEnd
    
    EpisodeEnd --> TerminationPenalty["termination_penalty reward<br/>weight: -200.0 to -500.0"]
```

### Base Contact Termination

Episodes terminate if specified bodies contact the ground:

```python
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "base_link",
    ".*_hip_link",
    ".*_shoulder_link",
    ".*_leg_link",
]
```

Different tasks may exclude certain bodies. For example, rough terrain tasks may allow leg contact:

```python
# Rough terrain: allow leg contact for obstacle clearance
self.terminations.base_contact.params["sensor_cfg"].body_names = [
    "base_link",
    ".*_hip_link",
    ".*_shoulder_link",
    # ".*_leg_link" removed
]
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:214-220](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:279-283]()

---

## Observation Management

Observations are organized into four groups (detailed in [Observation System](#3.2)). The environment configuration controls which observation terms are active:

### Disabling Observation Terms

```python
# Disable height scanning observations for flat terrain
self.observations.none_stack_policy.height_scan = None
self.observations.none_stack_critic.height_scan = None

# Disable base linear velocity observation
self.observations.none_stack_policy.base_lin_vel = None

# Disable specific command observations
self.observations.none_stack_policy.roll_pitch_commands = None
self.observations.none_stack_policy.event_commands = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:167-178]()

### Sensor Parameter Configuration

Observation functions that use sensors can have their sensor references modified:

```python
# Remove sensor reference for base height observation (compute from world frame instead)
self.observations.none_stack_policy.base_pos_z.params["sensor_cfg"] = None
self.observations.none_stack_critic.base_pos_z.params["sensor_cfg"] = None
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:164-165]()

### Observation Noise Control

Noise corruption can be enabled/disabled per observation group:

```python
# Training: enable noise for robustness
self.observations.stack_policy.enable_corruption = True
self.observations.none_stack_policy.enable_corruption = True

# Evaluation: disable noise for clean observations
self.observations.stack_policy.enable_corruption = False  # In _PLAY config
self.observations.none_stack_policy.enable_corruption = False
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:237-240]()

---

## Comparison: Flat vs Rough Environment Configurations

The following table summarizes key differences between flat and rough terrain configurations:

| Aspect | Flat Environment | Rough Environment |
|--------|------------------|-------------------|
| **Terrain** | `terrain_type = "plane"` | `ROUGH_TERRAINS_CFG` with curriculum |
| **Height Scanners** | Disabled (`None`) | Enabled (`height_scanner`) |
| **Terrain Observations** | Removed from policy/critic | Included in observations |
| **Command Ranges** | Larger velocities (±1.5 m/s) | Smaller velocities (±0.75 m/s) |
| **Gait Rewards** | Minimal or none | `feet_air_time_positive_biped` |
| **Base Height Target** | Fixed (0.4535m for stand_drive) | Adaptive with height scanner (0.40288m) |
| **Terminations** | Strict (base, hip, shoulder, leg) | More lenient (excludes leg contact) |
| **Curriculum** | Command range expansion | Terrain levels + command ranges |

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:141-146](), [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:209-284]()

---

## Task-Specific Reward Configurations

Different tasks emphasize different reward components by adjusting weights:

### Stand Drive Task (Flat)

Basic locomotion with emphasis on stability:

```
track_lin_vel_xy_exp: 2.0
track_ang_vel_z_exp: 1.0
flat_orientation_l2: -5.0
base_height: -25.0
joint_deviation_hip: -1.0
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py:36-120]()

### Track Jump Task (Flat)

Jumping behavior with event-based rewards:

```
track_lin_vel_xy_exp: 2.0
lin_vel_z_event: 2.5  (upward velocity during jump event)
push_ground_event: 0.05  (contact force during jump)
wheel_action_zero_event: -0.01  (penalize wheel motion during jump)
flat_orientation_l2: -30.0  (stronger orientation penalty)
base_height: -40.0  (adaptive target during event)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_jump/flat_env_track_jump_cfg.py:47-138]()

### Stand Drive Task (Rough)

Rough terrain locomotion with gait rewards:

```
track_lin_vel_xy_exp: 4.0  (higher weight)
track_ang_vel_z_exp: 2.0
feet_air_time_positive_biped: 2.5  (encourage stepping)
penalize_ang_vel_z_when_lin_vel_y: -5.5  (discourage rotation during lateral motion)
same_foot_x_position: -50.0  (maintain feet alignment)
base_range_height: -50.0  (adaptive with terrain)
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/rough_env/stand_drive/rough_env_stand_drive_cfg.py:40-200]()

### Track Z Task (Flat)

Height tracking with specialized rewards:

```
track_lin_vel_xy_exp: 1.0  (reduced priority)
track_ang_vel_z_exp: 0.75
track_base_height: 2.5  (coarse tracking, temperature=8.0)
track_base_height_fine_grained: 1.25  (fine tracking, temperature=32.0)
flat_orientation_l2: -10.0
```

**Sources:** [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_env/flat_env/track_z/flat_env_track_z_cfg.py:36-113]()

---

## Integration with ManagerBasedRLEnv

The configuration classes are instantiated and passed to `ManagerBasedRLEnv` (or `ManagerBasedConstraintRLEnv` for constraint-based learning). The environment base class:

1. **Parses configuration** - Extracts scene, observation, reward, action, command, event, and termination managers
2. **Instantiates managers** - Creates manager objects that handle specific MDP components
3. **Sets up callbacks** - Registers observation functions, reward functions, event handlers
4. **Manages simulation** - Steps physics, applies actions, computes rewards, checks terminations
5. **Provides RL interface** - Exposes `reset()`, `step(actions)` methods following gym API

The `CoRlVecEnvWrapper` adapts this `ManagerBasedRLEnv` to the RSL-RL library interface for training (see [Training Pipeline](#5.1)).

**Sources:** High-level system architecture Diagram 1

---

