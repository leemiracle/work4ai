<!-- source: DeepWiki mcp.deepwiki.com · repo leggedrobotics/legged_gym · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot.py](legged_gym/envs/base/legged_robot.py)
- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)
- [legged_gym/utils/terrain.py](legged_gym/utils/terrain.py)

</details>



## Purpose and Scope

The `legged_gym` repository provides a reinforcement learning framework for training legged robot locomotion policies in physics simulation. It is built on the NVIDIA Isaac Gym simulator and offers a highly parallel training environment that can simulate thousands of robot instances simultaneously. This framework focuses on training quadrupedal and bipedal robots to navigate various terrains while maintaining balance and following velocity commands.

This page provides a high-level overview of the entire system architecture. For detailed information about specific components like the reward system or terrain generation, please refer to their dedicated pages ([Core Environment System](#2), [Terrain Generation](#3), [Configuration System](#4)).

Sources: [legged_gym/envs/base/legged_robot.py:51-77](legged_gym/envs/base/legged_robot.py:51-77)

## System Architecture

```mermaid
flowchart TD
    subgraph "Isaac Gym Simulation"
        Physics["Physics Simulation"]
        Assets["Robot Assets/URDF"]
        TerrainGen["Terrain Generation"]
    end

    subgraph "Core Classes"
        LeggedRobot["LeggedRobot Class"] --> BaseTask["BaseTask"]
        LeggedRobotCfg["LeggedRobotCfg"] --> BaseConfig["BaseConfig"]
        LeggedRobotCfgPPO["LeggedRobotCfgPPO"] --> BaseConfig
    end

    subgraph "Robot Implementations"
        A1["A1Robot"]
        AnymalB["AnymalB Robot"]
        AnymalC["AnymalC Robot"]
        Cassie["Cassie Robot"]
    end

    subgraph "Training"
        PPO["PPO Algorithm"]
        Runner["OnPolicyRunner"]
    end
    
    A1 & AnymalB & AnymalC & Cassie --> LeggedRobot
    LeggedRobot --> TerrainGen
    LeggedRobot --> Physics
    LeggedRobot --> Assets
    LeggedRobotCfg --> LeggedRobot
    LeggedRobotCfgPPO --> PPO
    PPO --> Runner
    Runner --> LeggedRobot
```

Sources: [legged_gym/envs/base/legged_robot.py:51-77](legged_gym/envs/base/legged_robot.py:51-77), [legged_gym/envs/base/legged_robot_config.py:33-201](legged_gym/envs/base/legged_robot_config.py:33-201), [legged_gym/envs/base/legged_robot_config.py:202-244](legged_gym/envs/base/legged_robot_config.py:202-244)

## Core Components

The framework consists of several key components that work together to enable efficient training of legged robot policies:

### 1. LeggedRobot Base Class

The `LeggedRobot` class serves as the core environment implementation. It inherits from `BaseTask` and handles:
- Environment creation and simulation
- State observation and action processing
- Reward computation
- Terrain interaction
- Domain randomization

Sources: [legged_gym/envs/base/legged_robot.py:51-77](legged_gym/envs/base/legged_robot.py:51-77)

### 2. Terrain System

The `Terrain` class generates procedural terrains for training robots, including:
- Various terrain types (slopes, stairs, obstacles, stepping stones, gaps)
- Heightfield and trimesh representations
- Curriculum learning for progressive difficulty
- Randomized terrain generation

Sources: [legged_gym/utils/terrain.py:38-165](legged_gym/utils/terrain.py:38-165)

### 3. Configuration System

A hierarchical configuration system for setting up simulation and training parameters:
- `LeggedRobotCfg`: Configures the simulation environment, robot properties, and reward functions
- `LeggedRobotCfgPPO`: Configures the PPO training algorithm parameters

Sources: [legged_gym/envs/base/legged_robot_config.py:33-201](legged_gym/envs/base/legged_robot_config.py:33-201), [legged_gym/envs/base/legged_robot_config.py:202-244](legged_gym/envs/base/legged_robot_config.py:202-244)

### 4. Robot Implementations

Robot-specific implementations that extend `LeggedRobot`:
- A1 Quadruped (Unitree)
- Anymal B and C (ANYbotics)
- Cassie Bipedal Robot (Agility Robotics)

## Environment and Learning Architecture

```mermaid
classDiagram
    BaseTask <|-- LeggedRobot
    LeggedRobot <|-- A1Robot
    LeggedRobot <|-- AnymalBRobot
    LeggedRobot <|-- AnymalCRobot
    LeggedRobot <|-- CassieRobot
    
    BaseConfig <|-- LeggedRobotCfg
    BaseConfig <|-- LeggedRobotCfgPPO
    
    class LeggedRobot {
        +cfg: LeggedRobotCfg
        +terrain: Terrain
        +step(actions)
        +reset_idx(env_ids)
        +compute_reward()
        +compute_observations()
        +check_termination()
        +create_sim()
        +_compute_torques(actions)
    }
    
    class LeggedRobotCfg {
        +env
        +terrain
        +commands
        +control
        +asset
        +rewards
        +normalization
        +domain_rand
    }
    
    class LeggedRobotCfgPPO {
        +policy
        +algorithm
        +runner
    }
```

Sources: [legged_gym/envs/base/legged_robot.py:51-137](legged_gym/envs/base/legged_robot.py:51-137), [legged_gym/envs/base/legged_robot_config.py:33-201](legged_gym/envs/base/legged_robot_config.py:33-201), [legged_gym/envs/base/legged_robot_config.py:202-244](legged_gym/envs/base/legged_robot_config.py:202-244)

## Simulation and Training Loop

The framework implements a standard reinforcement learning loop with some additions specific to legged locomotion:

```mermaid
sequenceDiagram
    participant Runner as OnPolicyRunner
    participant Env as LeggedRobot
    participant Physics as IsaacGym
    
    Runner->>Env: step(actions)
    loop For each decimation step
        Env->>Env: _compute_torques(actions)
        Env->>Physics: set_dof_actuation_force_tensor
        Env->>Physics: simulate()
    end
    
    Env->>Env: post_physics_step()
    Note over Env: Update base velocity, orientation
    Env->>Env: check_termination()
    Env->>Env: compute_reward()
    Env->>Env: reset_idx(terminated_envs)
    Env->>Env: compute_observations()
    Env-->>Runner: return observations, rewards, resets, extras
    
    Runner->>Runner: Process experience
    Runner->>Runner: Update policy with PPO
```

Sources: [legged_gym/envs/base/legged_robot.py:79-103](legged_gym/envs/base/legged_robot.py:79-103), [legged_gym/envs/base/legged_robot.py:105-137](legged_gym/envs/base/legged_robot.py:105-137)

## Observation and Action System

### Observations

The observation vector consists of:
- Base linear velocity (in base frame)
- Base angular velocity (in base frame)
- Projected gravity vector (in base frame)
- Command velocities
- Joint positions (relative to default pose)
- Joint velocities
- Previous actions
- Terrain height measurements (optional)

### Actions

The robot can be controlled via:
- Position control (P)
- Velocity control (V)
- Torque control (T)

Actions are processed through the `_compute_torques` method which converts them to joint torques for application in the physics simulation.

Sources: [legged_gym/envs/base/legged_robot.py:209-226](legged_gym/envs/base/legged_robot.py:209-226), [legged_gym/envs/base/legged_robot.py:353-375](legged_gym/envs/base/legged_robot.py:353-375)

## Reward System

The framework includes a modular reward system with components that can be enabled or disabled through configuration:

| Reward Component | Purpose |
|-----------------|---------|
| Tracking Linear Velocity | Rewards following commanded x-y velocity |
| Tracking Angular Velocity | Rewards following commanded yaw velocity |
| Linear Velocity Z | Penalizes vertical movement |
| Angular Velocity XY | Penalizes roll and pitch movement |
| Base Height | Rewards maintaining a specific base height |
| Orientation | Penalizes non-flat orientation |
| Torques | Penalizes high joint torques |
| Joint Velocity | Penalizes high joint velocities |
| Collisions | Penalizes body collisions with terrain |
| Joint Limits | Penalizes proximity to joint limits |
| Feet Air Time | Rewards steps with appropriate timing |

The reward system is flexible and allows for the customization of each component's weight to shape the learning process for different robots and tasks.

Sources: [legged_gym/envs/base/legged_robot.py:190-207](legged_gym/envs/base/legged_robot.py:190-207), [legged_gym/envs/base/legged_robot.py:544-567](legged_gym/envs/base/legged_robot.py:544-567), [legged_gym/envs/base/legged_robot.py:816-906](legged_gym/envs/base/legged_robot.py:816-906)

## Terrain Generation System

```mermaid
flowchart TD
    TerrainCfg["Terrain Configuration"] --> Terrain["Terrain Object"]
    Terrain --> TerrainMode{"Generation Mode"}
    TerrainMode -- "Curriculum" --> CurriculumGen["Curriculum-based"]
    TerrainMode -- "Selected" --> SelectedGen["Specific Terrain Type"]
    TerrainMode -- "Random" --> RandomGen["Randomized"]
    
    CurriculumGen & SelectedGen & RandomGen --> TerrainType{"Terrain Types"}
    TerrainType -- "Slope" --> SlopeTerrain["Sloped Terrain"]
    TerrainType -- "Stairs" --> StairsTerrain["Stairs Terrain"]
    TerrainType -- "Obstacles" --> ObstaclesTerrain["Obstacles Terrain"]
    TerrainType -- "Stepping Stones" --> StonesTerrain["Stepping Stones"]
    TerrainType -- "Gap" --> GapTerrain["Gap Terrain"]
    TerrainType -- "Pit" --> PitTerrain["Pit Terrain"]
    
    SlopeTerrain & StairsTerrain & ObstaclesTerrain & StonesTerrain & GapTerrain & PitTerrain --> HeightField["Height Field"]
    
    HeightField --> TrimeshConverter["Convert to Trimesh (optional)"]
```

Sources: [legged_gym/utils/terrain.py:38-165](legged_gym/utils/terrain.py:38-165), [legged_gym/utils/terrain.py:166-188](legged_gym/utils/terrain.py:166-188)

## Domain Randomization

The framework includes several domain randomization techniques to improve policy robustness:

- Randomization of friction coefficients
- Random pushes applied to the robot
- Optional randomization of base mass
- Observation noise

Sources: [legged_gym/envs/base/legged_robot.py:254-277](legged_gym/envs/base/legged_robot.py:254-277), [legged_gym/envs/base/legged_robot.py:414-419](legged_gym/envs/base/legged_robot.py:414-419), [legged_gym/envs/base/legged_robot.py:455-478](legged_gym/envs/base/legged_robot.py:455-478)

## Curriculum Learning

The framework supports curriculum learning for both:

1. **Terrain Difficulty**: Progressively increases terrain complexity as the robot improves
2. **Command Ranges**: Gradually increases the range of velocity commands as performance improves

Sources: [legged_gym/envs/base/legged_robot.py:421-453](legged_gym/envs/base/legged_robot.py:421-453)

---

