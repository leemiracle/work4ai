<!-- source: DeepWiki mcp.deepwiki.com · repo jaykorea/Isaac-RL-Two-wheel-Legged-Bot · page 2 Robot Assets · fetched 2026-12-07 -->

# Robot Assets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [lab/flamingo/assets/flamingo/flamingo_light_v1.py](lab/flamingo/assets/flamingo/flamingo_light_v1.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/flat_env/stand_drive/flat_env_stand_drive_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/flamingo_light_env/velocity_env_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/rough_env/stand_walk/rough_env_stand_walk_cfg.py)
- [lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py](lab/flamingo/tasks/manager_based/locomotion/velocity/humanoid_env/velocity_env_cfg.py)

</details>



This page documents the Flamingo robot asset configurations, including the different robot variants, their physical properties, joint structures, and actuator setups. The robot assets define the physical characteristics and control interfaces for the Flamingo two-wheel legged robots used in reinforcement learning tasks.

For information about how these assets are used in specific locomotion tasks, see [Locomotion Tasks](#4). For details on environment configuration that utilizes these assets, see [Environment System](#3).

## Overview

The Flamingo robot assets are organized as articulated robot configurations that define the complete physical and control characteristics of different Flamingo robot variants. Each robot asset includes USD 3D models, physics properties, joint configurations, actuator specifications, and initial states.

```mermaid
graph TB
    subgraph "flamingo_assets_package" ["lab.flamingo.assets.flamingo"]
        init["__init__.py"]
        rev015["flamingo_rev01_5_1.py"]
        edu["flamingo_edu_v1.py"]
        rev014["flamingo_rev01_4_3.py (deprecated)"]
    end
    
    subgraph "data_directory" ["FLAMINGO_ASSETS_DATA_DIR"]
        robots["Robots/Flamingo/"]
        usd_rev015["flamingo_rev01_5_1/flamingo_rev01_5_1_merge_joints.usd"]
        usd_edu["flamingo_edu_v1/flamingo_edu_v1.usd"]
    end
    
    subgraph "configurations" ["Robot Configurations"]
        cfg_rev015["FLAMINGO_CFG (rev.0.1.5)"]
        cfg_edu["FLAMINGO_LIGHT_CFG (Edu v1)"]
    end
    
    init --> rev015
    init --> edu
    rev015 --> cfg_rev015
    edu --> cfg_edu
    
    cfg_rev015 --> usd_rev015
    cfg_edu -.-> robots
    
    robots --> usd_rev015
```

Sources: [lab/flamingo/assets/flamingo/__init__.py:1-37](), [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:1-98]()

## Robot Variants

The system supports multiple Flamingo robot variants with different capabilities and configurations:

| Variant | Configuration Name | DOF | Status | Primary Use |
|---------|-------------------|-----|---------|-------------|
| rev.0.1.5 | `FLAMINGO_CFG` | 8 | Active | Full locomotion tasks |
| Edu v1 | `FLAMINGO_LIGHT_CFG` | 4 | Active | Educational/simplified tasks |
| rev.0.1.4 | N/A | 8 | Deprecated | Legacy support |

### Flamingo rev.0.1.5

The primary robot configuration with full 8-DOF capability, including bilateral hip, shoulder, leg, and wheel joints. This variant supports complex locomotion behaviors including jumping, tracking, and rough terrain navigation.

```mermaid
graph LR
    subgraph "flamingo_rev01_5_1" ["Flamingo rev.0.1.5 (8-DOF)"]
        left_side["Left Side"]
        right_side["Right Side"]
        
        subgraph "left_joints" ["Left Joints"]
            left_hip["left_hip_joint"]
            left_shoulder["left_shoulder_joint"] 
            left_leg["left_leg_joint"]
            left_wheel["left_wheel_joint"]
        end
        
        subgraph "right_joints" ["Right Joints"]
            right_hip["right_hip_joint"]
            right_shoulder["right_shoulder_joint"]
            right_leg["right_leg_joint"] 
            right_wheel["right_wheel_joint"]
        end
        
        left_side --> left_joints
        right_side --> right_joints
    end
```

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:38-48]()

### Flamingo Edu v1

A simplified 4-DOF educational variant designed for introductory reinforcement learning tasks. This configuration reduces complexity while maintaining essential locomotion capabilities.

Sources: [lab/flamingo/assets/flamingo/__init__.py:36]()

## Asset Configuration Structure

Robot assets are defined using Isaac Lab's `ArticulationCfg` class, which provides a comprehensive configuration framework for articulated robots.

```mermaid
graph TD
    subgraph "ArticulationCfg" ["ArticulationCfg Structure"]
        spawn["spawn: UsdFileCfg"]
        init_state["init_state: InitialStateCfg"] 
        actuators["actuators: Dict[str, ActuatorCfg]"]
        limits["soft_joint_pos_limit_factor"]
    end
    
    subgraph "spawn_config" ["UsdFileCfg Components"]
        usd_path["usd_path: USD file location"]
        contact_sensors["activate_contact_sensors: True"]
        rigid_props["rigid_props: RigidBodyPropertiesCfg"]
        articulation_props["articulation_props: ArticulationRootPropertiesCfg"]
    end
    
    subgraph "initial_state" ["InitialStateCfg Components"]
        pos["pos: (0.0, 0.0, 0.36288)"]
        joint_pos["joint_pos: Dict[str, float]"]
        joint_vel["joint_vel: Dict[str, float]"]
    end
    
    subgraph "actuator_groups" ["Actuator Groups"]
        joints_actuator["joints: DelayedPDActuatorCfg"]
        wheels_actuator["wheels: DelayedPDActuatorCfg"]
    end
    
    spawn --> spawn_config
    init_state --> initial_state
    actuators --> actuator_groups
```

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:18-97]()

## Physical Properties

### Rigid Body Properties

The robot's physical behavior is controlled through `RigidBodyPropertiesCfg`:

| Property | Value | Purpose |
|----------|--------|---------|
| `disable_gravity` | `False` | Enable gravitational effects |
| `linear_damping` | `0.0` | No linear velocity damping |
| `angular_damping` | `0.0` | No angular velocity damping |
| `max_linear_velocity` | `1000.0` | Maximum linear velocity limit |
| `max_angular_velocity` | `1000.0` | Maximum angular velocity limit |
| `max_depenetration_velocity` | `1.0` | Collision resolution velocity |

### Articulation Properties

The articulation root properties configure solver behavior:

- `enabled_self_collisions`: `False` - Disables self-collision detection
- `solver_position_iteration_count`: `4` - Position solver iterations
- `solver_velocity_iteration_count`: `0` - Velocity solver iterations

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:22-33]()

## Actuator Configuration

The robot uses `DelayedPDActuatorCfg` to simulate realistic actuator behavior with communication delays and PD control characteristics.

### Joint Actuators

Controls hip, shoulder, and leg joints with position-based PD control:

```mermaid
graph LR
    subgraph "joints_actuator" ["joints: DelayedPDActuatorCfg"]
        joint_names["joint_names_expr: ['.*_hip_joint', '.*_shoulder_joint', '.*_leg_joint']"]
        effort_limit["effort_limit: 60.0 Nm"]
        velocity_limit["velocity_limit: 20.0 rad/s"] 
        delay_range["delay: 0-4 steps (0-20ms)"]
    end
    
    subgraph "pd_parameters" ["PD Parameters"]
        stiffness["stiffness: hip=100.0, shoulder=100.0, leg=150.0"]
        damping["damping: hip=1.5, shoulder=1.5, leg=2.0"]
        friction["friction: 0.0 (all joints)"]
        armature["armature: 0.01 (all joints)"]
    end
    
    joint_names --> pd_parameters
```

### Wheel Actuators

Controls wheel joints with velocity-based control and minimal stiffness:

```mermaid
graph LR
    subgraph "wheels_actuator" ["wheels: DelayedPDActuatorCfg"]
        wheel_names["joint_names_expr: ['.*_wheel_joint']"]
        wheel_effort["effort_limit: 60.0 Nm"]
        wheel_velocity["velocity_limit: 20.0 rad/s"]
        wheel_delay["delay: 0-4 steps (0-20ms)"]
    end
    
    subgraph "wheel_pd" ["Wheel PD Parameters"]
        wheel_stiffness["stiffness: 0.0 (velocity control)"]
        wheel_damping["damping: 0.7"]
        wheel_friction["friction: 0.0"]
        wheel_armature["armature: 0.01"]
    end
    
    wheel_names --> wheel_pd
```

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:51-96]()

## Initial State Configuration

The robot's initial state is defined to ensure stable spawning and consistent starting conditions:

- **Position**: `(0.0, 0.0, 0.36288)` - Spawns 36.3cm above ground
- **Joint Positions**: All joints initialized to `0.0` radians
- **Joint Velocities**: All joints initialized to `0.0` rad/s

The initial height of 0.36288 meters represents the robot's natural standing height when all joints are at zero position.

Sources: [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:36-49]()

## Asset Data Organization

Robot assets are organized in a structured directory hierarchy within the extension's data directory:

```mermaid
graph TD
    subgraph "directory_structure" ["Asset Directory Structure"]
        ext_dir["FLAMINGO_ASSETS_EXT_DIR"]
        data_dir["FLAMINGO_ASSETS_DATA_DIR"]
        robots_dir["Robots/Flamingo/"]
        variant_dirs["flamingo_rev01_5_1/, flamingo_edu_v1/"]
        usd_files["USD mesh and physics files"]
    end
    
    ext_dir --> data_dir
    data_dir --> robots_dir
    robots_dir --> variant_dirs
    variant_dirs --> usd_files
```

The asset path resolution uses the `FLAMINGO_ASSETS_DATA_DIR` constant to locate USD files consistently across different deployment environments.

Sources: [lab/flamingo/assets/flamingo/__init__.py:17-21](), [lab/flamingo/assets/flamingo/flamingo_rev01_5_1.py:20]()

---

