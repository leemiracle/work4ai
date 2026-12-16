<!-- source: DeepWiki mcp.deepwiki.com · repo leggedrobotics/legged_gym · page 5 Robot Implementations · fetched 2026-11-13 -->

# Robot Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/a1/a1_config.py](legged_gym/envs/a1/a1_config.py)
- [legged_gym/envs/anymal_b/anymal_b_config.py](legged_gym/envs/anymal_b/anymal_b_config.py)
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py](legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py)
- [legged_gym/envs/cassie/cassie_config.py](legged_gym/envs/cassie/cassie_config.py)

</details>



This document provides an overview of the different robot models implemented in the Legged Gym framework. It covers the core robot implementations, their configurations, and key characteristics. For information about the base environment system these robots build upon, see [Core Environment System](#2). For details about the configuration system, see [Configuration System](#4).

## Robot Implementation Overview

The Legged Gym framework implements several legged robot platforms, each derived from the base `LeggedRobot` class. These implementations provide robot-specific configurations, joint structures, and control parameters while leveraging the common framework for simulation, training, and terrain generation.

```mermaid
classDiagram
    LeggedRobot <|-- A1Robot
    LeggedRobot <|-- AnymalBRobot
    LeggedRobot <|-- AnymalCRobot
    LeggedRobot <|-- CassieRobot
    
    LeggedRobotCfg <|-- A1RoughCfg
    LeggedRobotCfg <|-- AnymalBRoughCfg
    LeggedRobotCfg <|-- AnymalCRoughCfg
    LeggedRobotCfg <|-- CassieRoughCfg
    
    LeggedRobotCfgPPO <|-- A1RoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalBRoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalCRoughCfgPPO
    LeggedRobotCfgPPO <|-- CassieRoughCfgPPO
    
    A1Robot --o A1RoughCfg : "uses"
    AnymalBRobot --o AnymalBRoughCfg : "uses"
    AnymalCRobot --o AnymalCRoughCfg : "uses"
    CassieRobot --o CassieRoughCfg : "uses"
```

Sources: 
- [legged_gym/envs/a1/a1_config.py:33-77]()
- [legged_gym/envs/anymal_b/anymal_b_config.py:33-45]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:33-89]()
- [legged_gym/envs/cassie/cassie_config.py:33-101]()

## Common Configuration Structure

Each robot implementation follows a common configuration pattern with robot-specific parameters. The configurations define initial states, control parameters, asset information, and reward functions.

```mermaid
flowchart TD
    subgraph "Robot Configuration Structure"
        Config["RobotConfig"]
        
        Config --> InitState["init_state
        - Initial pose
        - Default joint angles"]
        
        Config --> Control["control
        - Control type
        - Stiffness/damping
        - Action scale
        - Decimation"]
        
        Config --> Asset["asset
        - URDF file path
        - Robot/foot names
        - Collision settings"]
        
        Config --> Rewards["rewards
        - Reward weights
        - Termination conditions
        - Penalty parameters"]
    end
```

Sources:
- [legged_gym/envs/a1/a1_config.py:33-77]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:33-89]()
- [legged_gym/envs/cassie/cassie_config.py:33-101]()

## Implemented Robots

### 1. A1 Quadruped

The A1 is a quadruped robot manufactured by Unitree Robotics. It's a medium-sized quadruped with 12 degrees of freedom (3 per leg).

#### A1 Configuration

```mermaid
graph TD
    subgraph "A1 Robot Configuration"
        A1["A1RoughCfg"]
        A1Init["init_state
        - pos: [0.0, 0.0, 0.42]
        - Default joint angles for 12 joints"]
        A1Control["control
        - control_type: 'P'
        - stiffness: 20.0
        - damping: 0.5
        - action_scale: 0.25"]
        A1Asset["asset
        - file: a1.urdf
        - foot_name: 'foot'
        - penalize_contacts_on: ['thigh', 'calf']"]
        A1Rewards["rewards
        - base_height_target: 0.25
        - soft_dof_pos_limit: 0.9"]
        
        A1 --> A1Init
        A1 --> A1Control
        A1 --> A1Asset
        A1 --> A1Rewards
    end
```

**Key Characteristics:**
- Uses position control (`control_type: 'P'`)
- Initial height of 0.42m
- 12 actuated joints (hip, thigh, and calf for each leg)
- Default leg configuration forms a standard quadruped stance

Sources:
- [legged_gym/envs/a1/a1_config.py:33-77]()

### 2. Anymal B Quadruped

The Anymal B is a robust quadruped robot developed by ANYbotics. It inherits most of its configuration from the Anymal C robot, with modifications for its specific model.

#### Anymal B Configuration

```mermaid
graph TD
    subgraph "Anymal B Robot Configuration"
        AnymalB["AnymalBRoughCfg"]
        AnymalBAsset["asset
        - file: anymal_b.urdf
        - name: 'anymal_b'
        - foot_name: 'FOOT'"]
        
        AnymalB --> AnymalBAsset
        AnymalB -.-> AnymalCConfig["Inherits other settings from AnymalCRoughCfg"]
    end
```

**Key Characteristics:**
- Inherits most configuration settings from Anymal C
- Uses a different URDF file specific to the Anymal B model
- Maintains the same foot naming convention as Anymal C

Sources:
- [legged_gym/envs/anymal_b/anymal_b_config.py:33-45]()

### 3. Anymal C Quadruped

The Anymal C is the newer generation of the Anymal quadruped series by ANYbotics. It features 12 degrees of freedom and a more advanced actuation system.

#### Anymal C Configuration

```mermaid
graph TD
    subgraph "Anymal C Robot Configuration"
        AnymalC["AnymalCRoughCfg"]
        AnymalCInit["init_state
        - pos: [0.0, 0.0, 0.6]
        - Default joint angles for HAA, HFE, KFE joints"]
        AnymalCControl["control
        - stiffness: {'HAA': 80, 'HFE': 80, 'KFE': 80}
        - damping: {'HAA': 2, 'HFE': 2, 'KFE': 2}
        - action_scale: 0.5
        - uses actuator network"]
        AnymalCAsset["asset
        - file: anymal_c.urdf
        - foot_name: 'FOOT'
        - penalize_contacts_on: ['SHANK', 'THIGH']"]
        AnymalCDomainRand["domain_rand
        - randomize_base_mass: true
        - added_mass_range: [-5, 5]"]
        
        AnymalC --> AnymalCInit
        AnymalC --> AnymalCControl
        AnymalC --> AnymalCAsset
        AnymalC --> AnymalCDomainRand
    end
```

**Key Characteristics:**
- Initial height of 0.6m
- Uses an actuator network for more realistic actuation
- Implements domain randomization for robust learning
- Specific joint naming convention: HAA (Hip Abduction/Adduction), HFE (Hip Flexion/Extension), KFE (Knee Flexion/Extension)
- Higher stiffness values than A1 (80 vs 20)

Sources:
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:33-89]()

### 4. Cassie Bipedal Robot

Cassie is a bipedal robot developed by Agility Robotics. It has a more complex structure compared to the quadrupeds, with multiple joints per leg.

#### Cassie Configuration

```mermaid
graph TD
    subgraph "Cassie Robot Configuration"
        Cassie["CassieRoughCfg"]
        CassieInit["init_state
        - pos: [0.0, 0.0, 1.0]
        - Default joint angles for 12 joints"]
        CassieControl["control
        - stiffness: {'hip_abduction': 100.0, 'hip_rotation': 100.0, ...}
        - damping: {'hip_abduction': 3.0, 'hip_rotation': 3.0, ...}
        - action_scale: 0.5"]
        CassieAsset["asset
        - file: cassie.urdf
        - foot_name: 'toe'
        - terminate_after_contacts_on: ['pelvis']"]
        CassieRewards["rewards
        - soft_dof_pos_limit: 0.95
        - soft_dof_vel_limit: 0.9
        - different reward scales"]
        
        Cassie --> CassieInit
        Cassie --> CassieControl
        Cassie --> CassieAsset
        Cassie --> CassieRewards
    end
```

**Key Characteristics:**
- Initial height of 1.0m (taller than the quadrupeds)
- 12 actions for controlling the bipedal robot
- More complex joint structure: hip_abduction, hip_rotation, hip_flexion, thigh_joint, ankle_joint, toe_joint
- Different stiffness and damping values for different joint types
- Special reward terms for bipedal balance and locomotion

Sources:
- [legged_gym/envs/cassie/cassie_config.py:33-101]()

## Robot Joint Configurations

The following diagram illustrates the different joint naming and structures across the robot implementations:

```mermaid
graph LR
    subgraph "Joint Naming Conventions"
        subgraph "A1"
            A1J["Joint Structure"]
            A1J --> A1FL["FL_hip_joint
            FL_thigh_joint
            FL_calf_joint"]
            A1J --> A1FR["FR_hip_joint
            FR_thigh_joint
            FR_calf_joint"]
            A1J --> A1RL["RL_hip_joint
            RL_thigh_joint
            RL_calf_joint"]
            A1J --> A1RR["RR_hip_joint
            RR_thigh_joint
            RR_calf_joint"]
        end
        
        subgraph "Anymal"
            AnymalJ["Joint Structure"]
            AnymalJ --> AnymalLF["LF_HAA
            LF_HFE
            LF_KFE"]
            AnymalJ --> AnymalRF["RF_HAA
            RF_HFE
            RF_KFE"]
            AnymalJ --> AnymalLH["LH_HAA
            LH_HFE
            LH_KFE"]
            AnymalJ --> AnymalRH["RH_HAA
            RH_HFE
            RH_KFE"]
        end
        
        subgraph "Cassie"
            CassieJ["Joint Structure"]
            CassieJ --> CassieL["hip_abduction_left
            hip_rotation_left
            hip_flexion_left
            thigh_joint_left
            ankle_joint_left
            toe_joint_left"]
            CassieJ --> CassieR["hip_abduction_right
            hip_rotation_right
            hip_flexion_right
            thigh_joint_right
            ankle_joint_right
            toe_joint_right"]
        end
    end
```

Sources:
- [legged_gym/envs/a1/a1_config.py:36-51]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:43-58]()
- [legged_gym/envs/cassie/cassie_config.py:46-60]()

## Training Configuration Comparison

Each robot implementation also includes a PPO training configuration that inherits from `LeggedRobotCfgPPO`. These configurations primarily specify experiment names and runner parameters.

| Robot | Class | Experiment Name | Key Parameters |
|-------|-------|----------------|----------------|
| A1 | `A1RoughCfgPPO` | 'rough_a1' | entropy_coef: 0.01 |
| Anymal B | `AnymalBRoughCfgPPO` | 'rough_anymal_b' | Inherits from Anymal C |
| Anymal C | `AnymalCRoughCfgPPO` | 'rough_anymal_c' | Default PPO settings |
| Cassie | `CassieRoughCfgPPO` | 'rough_cassie' | entropy_coef: 0.01 |

Sources:
- [legged_gym/envs/a1/a1_config.py:78-84]()
- [legged_gym/envs/anymal_b/anymal_b_config.py:42-46]()
- [legged_gym/envs/anymal_c/mixed_terrains/anymal_c_rough_config.py:90-94]()
- [legged_gym/envs/cassie/cassie_config.py:102-110]()

## Key Differences Between Robot Implementations

The major differences between robot implementations can be summarized as:

1. **Joint Structure and Naming**:
   - A1: Uses FL/FR/RL/RR prefix with hip/thigh/calf joints
   - Anymal: Uses LF/RF/LH/RH prefix with HAA/HFE/KFE joints
   - Cassie: Uses left/right suffix with more complex joint structure

2. **Control Parameters**:
   - A1: Uses simpler control with uniform stiffness/damping
   - Anymal C: Uses actuator network for realistic actuation
   - Cassie: Has joint-specific stiffness/damping values

3. **Initial State**:
   - A1: Initial height 0.42m
   - Anymal C: Initial height 0.6m
   - Cassie: Initial height 1.0m

4. **Reward Functions**:
   - Quadrupeds: Focus on smooth locomotion and velocity tracking
   - Cassie: Additional terms for bipedal balance

For detailed information about specific robot implementations, see [A1 Quadruped](#5.1), [Anymal Robots](#5.2), and [Cassie Bipedal Robot](#5.3).

---

