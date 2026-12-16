<!-- source: DeepWiki mcp.deepwiki.com · repo Skylark0924/Rofunc · extra page RL Tasks · fetched 2026-11-13 -->

# RL Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEHeadingSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml](rofunc/config/learning/rl/task/HumanoidASEPerturbSwordShield.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml](rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUPerturb.yaml](rofunc/config/learning/rl/task/HumanoidHOTUPerturb.yaml)
- [rofunc/config/learning/rl/task/HumanoidHOTUStyle.yaml](rofunc/config/learning/rl/task/HumanoidHOTUStyle.yaml)
- [rofunc/config/learning/rl/train/HumanoidHOTUHeadingRofuncRL.yaml](rofunc/config/learning/rl/train/HumanoidHOTUHeadingRofuncRL.yaml)
- [rofunc/config/learning/rl/train/HumanoidHOTUStyleRofuncRL.yaml](rofunc/config/learning/rl/train/HumanoidHOTUStyleRofuncRL.yaml)
- [rofunc/learning/RofuncRL/tasks/__init__.py](rofunc/learning/RofuncRL/tasks/__init__.py)
- [rofunc/learning/RofuncRL/trainers/__init__.py](rofunc/learning/RofuncRL/trainers/__init__.py)

</details>



## Purpose and Scope

This document provides detailed information about the task system in the RofuncRL framework. Tasks in RofuncRL define reinforcement learning environments where agents operate, providing the observation space, action space, reward functions, and termination conditions. This page covers task organization, configuration, and the various task types available in the framework.

For information about the agents that operate within these tasks, see [RL Trainers and Agents](#2.1.1). For advanced algorithms that use these tasks, see [Advanced RL Algorithms](#2.1.3).

## Task System Architecture

The RofuncRL task system is structured as a collection of task classes that are registered with a central task registry. Tasks are organized by environment type (primarily Isaac Gym and Omni Isaac Gym) and further categorized by domain.

```mermaid
graph TD
    subgraph "Task Registry"
        TaskClass["Tasks Class"]
        IsaacGymTasks["Isaac Gym Tasks"]
        OmniIsaacGymTasks["Omni Isaac Gym Tasks"]
    end
    
    TaskClass --> IsaacGymTasks
    TaskClass --> OmniIsaacGymTasks
    
    subgraph "Isaac Gym Task Categories"
        BasicTasks["Basic Tasks"]
        RobotTasks["Robot Tasks"]
        HumanoidTasks["Humanoid Tasks"]
        HandTasks["Hand Tasks"]
    end
    
    IsaacGymTasks --> BasicTasks
    IsaacGymTasks --> RobotTasks
    IsaacGymTasks --> HumanoidTasks
    IsaacGymTasks --> HandTasks
    
    BasicTasks --> |"Contains"| Ant["AntTask"]
    BasicTasks --> |"Contains"| Cartpole["CartpoleTask"]
    
    RobotTasks --> |"Contains"| CURI["CURICabinetTask, etc."]
    RobotTasks --> |"Contains"| Franka["FrankaCabinetTask, etc."]
    
    HumanoidTasks --> |"Contains"| HumanoidBase["HumanoidTask"]
    HumanoidTasks --> |"Contains"| HumanoidAMP["HumanoidAMPTask"]
    HumanoidTasks --> |"Contains"| HumanoidASE["HumanoidASE* Tasks"]
    HumanoidTasks --> |"Contains"| HumanoidPhysHOI["HumanoidPhysHOITask"]
    
    HandTasks --> |"Contains"| ShadowHand["ShadowHand* Tasks"]
    HandTasks --> |"Contains"| QbSoftHand["QbSoftHand* Tasks"]
```

Sources: [rofunc/learning/RofuncRL/tasks/__init__.py:1-57]()

## Task Registration

Tasks are registered in a central registry through the `Tasks` class, which maps task names to their corresponding implementation classes. This facilitates easy instantiation of tasks based on their names.

```mermaid
graph LR
    subgraph "Task Registration"
        TR["Tasks Registry"]
        TaskMap["task_map Dictionary"]
        
        TR -->|"contains"| TaskMap
        
        subgraph "Task Name to Class Mapping"
            TaskName1["Ant"] --> TaskClass1["AntTask"]
            TaskName2["HumanoidAMP"] --> TaskClass2["HumanoidAMPTask"]
            TaskName3["ShadowHandGrasp"] --> TaskClass3["ShadowHandGraspTask"]
            TaskNameN["..."] --> TaskClassN["..."]
        end
        
        TaskMap -->|"maps"| TaskName1
        TaskMap -->|"maps"| TaskName2
        TaskMap -->|"maps"| TaskName3
        TaskMap -->|"maps"| TaskNameN
    end
```

Sources: [rofunc/learning/RofuncRL/tasks/__init__.py:59-112]()

## Task Categories

The RofuncRL framework includes a diverse range of tasks that can be categorized into several groups:

### Basic Tasks
Fundamental RL environments for testing algorithms:
- Ant: Multi-legged locomotion task
- Cartpole: Classic inverted pendulum balancing task

### Robot Manipulation Tasks
Tasks involving robotic arms and manipulators:
- CURI Cabinet: Cabinet opening/closing with CURI robot
- CURI Coffee Stirring: Coffee stirring with CURI robot
- Franka Cabinet: Cabinet manipulation with Franka Emika robot
- Franka Cube Stack: Cube stacking with Franka Emika robot

### Humanoid Tasks
Tasks involving humanoid characters with various objectives:
- Basic Humanoid: Basic humanoid locomotion
- Humanoid AMP: Advanced humanoid motion control using Adversarial Motion Priors
- ASE Humanoid Tasks: Advanced Style-conditioned Embedding tasks including:
  - Getup: Recovering from fallen positions
  - Perturb: Maintaining balance under perturbations
  - Heading: Following target headings/directions
  - Location: Reaching target locations
  - Reach: Reaching for objects
  - Strike: Making striking motions with objects (e.g., sword)
- PhysHOI: Physics-based Human-Object Interaction tasks

### Hand Manipulation Tasks
Dexterous manipulation tasks with various hand models:
- Shadow Hand: Various manipulation tasks with the Shadow Hand model, including:
  - Grasping
  - Re-orientation
  - Block stacking
  - Door opening/closing
  - Object catching
  - Tool use (scissors, pen)
- QB Soft Hand: Tasks using the soft QB Hand model, including:
  - Basic grasping
  - Bimanual manipulation
  - Synergy-based control

Sources: [rofunc/learning/RofuncRL/tasks/__init__.py:5-57]()

## Task Configuration

Tasks in RofuncRL are configured using YAML files. These configuration files define all aspects of a task, including environment parameters, simulation settings, and task-specific behaviors.

### Common Configuration Structure

Task configurations typically include the following sections:

| Section | Description |
|---------|-------------|
| `name` | Task name identifier |
| `physics_engine` | Physics engine to use (e.g., PhysX) |
| `env` | Environment settings (numEnvs, spacing, episode length, etc.) |
| `sim` | Simulation settings (timestep, gravity, etc.) |
| `task` | Task-specific settings and parameters |

### Example Configuration Elements

Below are important configuration parameters commonly found in task definitions:

#### Environment Settings
- `numEnvs`: Number of parallel environments to simulate
- `envSpacing`: Spacing between environments
- `episodeLength`: Maximum steps per episode
- `controlFrequencyInv`: Control frequency divider (lower = more frequent control)
- `terminationHeight`: Height below which episode terminates (for humanoids)

#### Physics Simulation
- `dt`: Simulation timestep
- `substeps`: Number of physics steps per control step
- `gravity`: Gravity vector
- `physx`: PhysX physics engine parameters

#### Task-Specific Parameters
For Humanoid ASE/HOTU tasks:
- `localRootObs`: Whether to use local root observations
- `keyBodies`: Important body parts to track
- `motion_file`: Reference motion data file paths
- `stateInit`: Initial state initialization method
- `enableTaskObs`: Enable task-specific observations

Sources: 
- [rofunc/config/learning/rl/task/HumanoidHOTUPerturb.yaml:1-179]()
- [rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml:1-179]()
- [rofunc/config/learning/rl/task/HumanoidASEGetupSwordShield.yaml:1-139]()

## Task Integration with Trainers

Tasks are integrated with the training system through trainers, which orchestrate the interaction between agents and tasks. The diagram below illustrates this integration:

```mermaid
graph TD
    subgraph "RofuncRL Framework"
        Trainers["Trainers"] -->|"selects"| Trainer["Specific Trainer\n(PPO, SAC, ASE, etc.)"]
        Tasks["Tasks"] -->|"selects"| Task["Specific Task\n(Humanoid, CURI, etc.)"]
        
        Trainer -->|"interacts with"| Task
        Trainer -->|"manages"| Agent["Agent"]
        
        Agent -->|"acts in"| Task
        Task -->|"provides observations,\nrewards to"| Agent
    end
```

Sources: 
- [rofunc/learning/RofuncRL/tasks/__init__.py:1-143]()
- [rofunc/learning/RofuncRL/trainers/__init__.py:1-27]()

## Task Configuration Examples

Below is a simplified example of how task configurations are structured, highlighting key parameters for a humanoid task:

### Humanoid Heading Task Configuration

```
name: HumanoidHOTUHeading
physics_engine: ${..physics_engine}
env:
  numEnvs: 4096
  envSpacing: 2
  episodeLength: 300
  pdControl: True
  powerScale: 1.0
  controlFrequencyInv: 2  # 30 Hz
  
  # Task-specific parameters
  tarSpeedMin: 1.5
  tarSpeedMax: 1.6
  headingChangeStepsMin: 100
  headingChangeStepsMax: 200
  enableRandHeading: True
  enableTaskObs: True
  
sim:
  dt: 0.0166  # 1/60 s
  substeps: 2
  gravity: [0.0, 0.0, -9.81]
  
task:
  # Domain randomization
  randomize: False
  randomization_params:
    # Various randomization settings...
  
  # Task-specific parameters
  use_synergy: True  # Use synergy for hand control
```

Sources: 
- [rofunc/config/learning/rl/task/HumanoidHOTUHeading.yaml:1-179]()
- [rofunc/config/learning/rl/task/HumanoidHOTUStyle.yaml:1-174]()

## Trainer-Specific Task Configuration

Certain trainers require specific task configurations to enable advanced features:

### ASE (Advanced Style-conditioned Embedding) Tasks

ASE tasks include additional parameters for style conditioning and hierarchical reinforcement learning:

```
Agent:
  learn_style: True
  
  # ASE-specific parameters
  ase_latent_dim: 64
  ase_latent_steps_min: 1
  ase_latent_steps_max: 150
  
  # Reward weights
  task_reward_weight: 0
  style_reward_weight: 1
  hrl_style_reward_weight: 2
  
  # Hierarchical RL parameters
  llc_ckpt_path: ""
  llc_steps_per_high_action: 1
```

Sources:
- [rofunc/config/learning/rl/train/HumanoidHOTUStyleRofuncRL.yaml:1-114]()
- [rofunc/config/learning/rl/train/HumanoidHOTUHeadingRofuncRL.yaml:1-101]()

## Using Tasks in the Framework

Tasks are typically instantiated based on their names, which are mapped to their corresponding implementations through the task registry. The following is a conceptual example of how tasks are used:

1. **Task Selection**: Select a task by name (e.g., "HumanoidAMP")
2. **Task Instantiation**: Create the task instance using the Tasks registry
3. **Task Configuration**: Apply configuration parameters from YAML files
4. **Trainer Integration**: Connect the task to a trainer
5. **Agent Training**: Use the task environment for agent training

This process enables flexible use of various tasks with different training algorithms in the RofuncRL framework.

---

