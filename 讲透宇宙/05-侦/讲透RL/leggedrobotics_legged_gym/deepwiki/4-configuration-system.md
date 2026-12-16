<!-- source: DeepWiki mcp.deepwiki.com · repo leggedrobotics/legged_gym · page 4 Configuration System · fetched 2026-11-13 -->

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [legged_gym/envs/base/legged_robot_config.py](legged_gym/envs/base/legged_robot_config.py)

</details>



The Configuration System in legged_gym provides a hierarchical framework for configuring both the simulation environments and the reinforcement learning algorithms used to train legged robots. This page explains the structure, components, and usage of the configuration system. For detailed information about environment-specific configuration parameters, see [Environment Configuration](#4.1), and for training-specific parameters, see [PPO Training Configuration](#4.2).

## Overview

The configuration system enables users to define and manage simulation parameters, robot properties, reward functions, terrain characteristics, and training hyperparameters through a well-structured class hierarchy. This system allows for easy inheritance and specialization of configurations for different robot types.

```mermaid
classDiagram
    BaseConfig <|-- LeggedRobotCfg
    BaseConfig <|-- LeggedRobotCfgPPO
    LeggedRobotCfg <|-- RobotSpecificCfg
    LeggedRobotCfgPPO <|-- RobotSpecificCfgPPO
    
    class BaseConfig {
        +Base configuration functionality
    }
    
    class LeggedRobotCfg {
        +env
        +terrain
        +commands
        +init_state
        +control
        +asset
        +domain_rand
        +rewards
        +normalization
        +noise
        +viewer
        +sim
    }
    
    class LeggedRobotCfgPPO {
        +seed
        +runner_class_name
        +policy
        +algorithm
        +runner
    }
    
    class RobotSpecificCfg {
        +Robot-specific environment parameters
    }
    
    class RobotSpecificCfgPPO {
        +Robot-specific training parameters
    }
```

Sources: [legged_gym/envs/base/legged_robot_config.py:31-33](), [legged_gym/envs/base/legged_robot_config.py:202-203]()

## Configuration Class Hierarchy

The configuration system is built on a two-level class hierarchy:

1. **BaseConfig**: The root class that provides base configuration functionality
2. **LeggedRobotCfg**: Extends BaseConfig to define environment and simulation parameters
3. **LeggedRobotCfgPPO**: Extends BaseConfig to define PPO training parameters
4. **Robot-specific configurations**: Extend LeggedRobotCfg and LeggedRobotCfgPPO for specific robot types (e.g., A1, Anymal, Cassie)

## Environment Configuration (LeggedRobotCfg)

The `LeggedRobotCfg` class defines the parameters for simulating legged robots in the Isaac Gym environment. It is organized into logical nested classes that group related parameters.

```mermaid
flowchart TD
    LRC["LeggedRobotCfg"]
    LRC --> ENV["env (Simulation environment)"]
    LRC --> TERRAIN["terrain (Terrain generation)"]
    LRC --> COMMANDS["commands (Robot motion commands)"]
    LRC --> INIT["init_state (Initial robot pose)"]
    LRC --> CONTROL["control (Robot control parameters)"]
    LRC --> ASSET["asset (Robot model properties)"]
    LRC --> DRAND["domain_rand (Domain randomization)"]
    LRC --> REWARDS["rewards (Reward functions)"]
    LRC --> NORM["normalization (Observation normalization)"]
    LRC --> NOISE["noise (Observation noise)"]
    LRC --> VIEWER["viewer (Camera settings)"]
    LRC --> SIM["sim (Physics simulation)"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33-201]()

### Key Configuration Categories

| Category | Purpose | Key Parameters |
|----------|---------|----------------|
| env | Basic environment settings | num_envs, observations, actions, episode_length |
| terrain | Terrain generation parameters | mesh_type, curriculum, friction, measurement points |
| commands | Robot velocity commands | curriculum, resampling_time, velocity ranges |
| init_state | Robot initial pose | position, rotation, velocities, default joint angles |
| control | Robot control parameters | control_type, stiffness, damping, action_scale |
| asset | Robot model configuration | file path, physical properties, collision settings |
| domain_rand | Domain randomization | friction, mass, external forces |
| rewards | Reward function components | scales for different reward terms, limits |
| normalization | Observation normalization | scaling factors for different observation types |
| noise | Observation noise | noise levels for different observation types |
| viewer | Visualization settings | camera position, reference environment |
| sim | Simulation parameters | time step, gravity, physics engine settings |

Sources: [legged_gym/envs/base/legged_robot_config.py:34-200]()

## Training Configuration (LeggedRobotCfgPPO)

The `LeggedRobotCfgPPO` class defines parameters for training using the Proximal Policy Optimization (PPO) algorithm. It contains three main nested classes:

```mermaid
flowchart TD
    LRCPPO["LeggedRobotCfgPPO"]
    LRCPPO --> POLICY["policy (Neural network architecture)"]
    LRCPPO --> ALGORITHM["algorithm (PPO algorithm parameters)"]
    LRCPPO --> RUNNER["runner (Training loop parameters)"]
```

Sources: [legged_gym/envs/base/legged_robot_config.py:202-244]()

### Policy Configuration

The `policy` subclass defines the architecture of the policy and value functions:

```python
class policy:
    init_noise_std = 1.0
    actor_hidden_dims = [512, 256, 128]
    critic_hidden_dims = [512, 256, 128]
    activation = 'elu'  # can be elu, relu, selu, crelu, lrelu, tanh, sigmoid
```

Sources: [legged_gym/envs/base/legged_robot_config.py:205-213]()

### Algorithm Configuration

The `algorithm` subclass defines the PPO algorithm parameters:

```python
class algorithm:
    value_loss_coef = 1.0
    use_clipped_value_loss = True
    clip_param = 0.2
    entropy_coef = 0.01
    num_learning_epochs = 5
    num_mini_batches = 4
    learning_rate = 1.e-3
    schedule = 'adaptive'  # could be adaptive, fixed
    gamma = 0.99
    lam = 0.95
    desired_kl = 0.01
    max_grad_norm = 1.
```

Sources: [legged_gym/envs/base/legged_robot_config.py:215-229]()

### Runner Configuration

The `runner` subclass defines parameters for the training loop and checkpointing:

```python
class runner:
    policy_class_name = 'ActorCritic'
    algorithm_class_name = 'PPO'
    num_steps_per_env = 24  # per iteration
    max_iterations = 1500  # number of policy updates
    save_interval = 50  # check for potential saves every this many iterations
    experiment_name = 'test'
    run_name = ''
    resume = False
    load_run = -1  # -1 = last run
    checkpoint = -1  # -1 = last saved model
    resume_path = None  # updated from load_run and chkpt
```

Sources: [legged_gym/envs/base/legged_robot_config.py:230-244]()

## Configuration Usage in the System

The configuration classes are used throughout the system to define the behavior of environments and training processes. Here's how they integrate into the overall system:

```mermaid
sequenceDiagram
    participant User
    participant RobotCfg as "Robot-Specific Config"
    participant LeggedRobot as "LeggedRobot Environment"
    participant Runner as "OnPolicyRunner"
    participant PPO as "PPO Algorithm"

    User->>RobotCfg: Create or modify config
    RobotCfg->>LeggedRobot: Configure environment
    RobotCfg->>Runner: Configure training
    Runner->>PPO: Configure algorithm
    
    LeggedRobot->>LeggedRobot: Use config parameters during simulation
    Runner->>Runner: Use config for training loop
    PPO->>PPO: Use config for learning updates
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33](), [legged_gym/envs/base/legged_robot_config.py:202]()

## Robot-Specific Configuration Inheritance

Robot-specific configurations inherit from the base configurations and override or extend parameters as needed. This inheritance pattern allows for code reuse while accommodating robot-specific requirements.

```mermaid
classDiagram
    LeggedRobotCfg <|-- A1RoughCfg
    LeggedRobotCfg <|-- AnymalBRoughCfg
    LeggedRobotCfg <|-- AnymalCRoughCfg
    LeggedRobotCfg <|-- CassieRoughCfg
    
    LeggedRobotCfgPPO <|-- A1RoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalBRoughCfgPPO
    LeggedRobotCfgPPO <|-- AnymalCRoughCfgPPO
    LeggedRobotCfgPPO <|-- CassieRoughCfgPPO
    
    class LeggedRobotCfg {
        +Base environment configuration
    }
    
    class LeggedRobotCfgPPO {
        +Base training configuration
    }
    
    class A1RoughCfg {
        +A1-specific environment parameters
    }
    
    class A1RoughCfgPPO {
        +A1-specific training parameters
    }
```

Sources: [legged_gym/envs/base/legged_robot_config.py:33](), [legged_gym/envs/base/legged_robot_config.py:202]()

## Example: Modifying Configuration Parameters

To customize a robot's behavior or training process, users can create a subclass of the appropriate configuration class and override specific parameters. For example, to change the control type for a robot:

```python
class CustomRobotCfg(LeggedRobotCfg):
    class control(LeggedRobotCfg.control):
        control_type = 'T'  # Use torque control instead of position control
        action_scale = 0.75  # Increase action scale
```

Similarly, to customize the training parameters:

```python
class CustomRobotCfgPPO(LeggedRobotCfgPPO):
    class policy(LeggedRobotCfgPPO.policy):
        actor_hidden_dims = [1024, 512, 256]  # Larger network
    
    class algorithm(LeggedRobotCfgPPO.algorithm):
        learning_rate = 5e-4  # Custom learning rate
        clip_param = 0.3  # Custom clipping parameter
```

Sources: [legged_gym/envs/base/legged_robot_config.py:89-97](), [legged_gym/envs/base/legged_robot_config.py:205-229]()

---

