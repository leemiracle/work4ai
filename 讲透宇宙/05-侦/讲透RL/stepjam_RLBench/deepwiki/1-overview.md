<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 1 Overview · fetched 2026-11-13 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)

</details>



## Introduction to RLBench

RLBench is a large-scale benchmark and learning environment designed for vision-guided manipulation research. It facilitates research in several areas including reinforcement learning, imitation learning, multi-task learning, geometric computer vision, and particularly few-shot learning.

The system provides a comprehensive framework built around CoppeliaSim (formerly V-REP) and PyRep for robotics simulation, featuring over 100 predefined manipulation tasks with tools for creating new tasks, generating datasets, and collecting demonstrations.

Sources: [README.md:5-9]()

## System Architecture

### High-Level Components

The following diagram illustrates the primary components of RLBench and their relationships:

```mermaid
graph TD
    subgraph "User Interface"
        User["User/Client"]
    end
    
    subgraph "Core System"
        Environment["Environment"]
        TaskEnvironment["TaskEnvironment"]
        Scene["Scene"]
        Task["Task"]
        ObsConfig["ObservationConfig"]
        ActionMode["ActionMode"]
    end
    
    subgraph "Simulation"
        PyRep["PyRep"]
        CoppeliaSim["CoppeliaSim"]
    end
    
    subgraph "Robot"
        Arm["Robot Arm"]
        Gripper["Gripper"]
    end
    
    User --> |"uses"| Environment
    Environment --> |"instantiates"| TaskEnvironment
    Environment --> |"configures"| ObsConfig
    Environment --> |"configures"| ActionMode
    Environment --> |"launches"| PyRep
    TaskEnvironment --> |"loads"| Task
    TaskEnvironment --> |"manages"| Scene
    Scene --> |"interfaces with"| PyRep
    PyRep --> |"controls"| CoppeliaSim
    PyRep --> |"manipulates"| Arm
    PyRep --> |"manipulates"| Gripper
    Task --> |"uses"| Scene
```

Sources: [README.md:5-9]()

### Core Component Relationships

The following diagram shows the relationship between the main classes in RLBench:

```mermaid
classDiagram
    class Environment {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task()
    }
    
    class TaskEnvironment {
        -PyRep pyrep
        -Robot robot
        -Scene scene
        -Task task
        -ActionMode action_mode
        +reset()
        +step(action)
        +get_demos()
    }
    
    class Task {
        +init_task()
        +init_episode(index)
        +variation_count()
        +success()
        +register_success_conditions()
        +register_graspable_objects()
    }
    
    class Observation {
        +joint_positions
        +joint_velocities
        +gripper_open
        +camera_images
        +get_low_dim_data()
    }
    
    class ActionMode {
        +arm_action_mode
        +gripper_action_mode
        +action(scene, action)
        +action_shape(scene)
    }
    
    Environment --> TaskEnvironment: creates
    Environment --> ActionMode: configures
    TaskEnvironment --> Task: loads
    TaskEnvironment --> ActionMode: uses
    Scene --> Observation: generates
```

Sources: [README.md:63-85]()

## Key Use Cases

RLBench supports several research areas through specialized interfaces and task organization:

### Few-Shot Learning and Meta Learning

RLBench provides predefined task sets (FS10_V1, FS25_V1, FS50_V1, FS95_V1) with training and test tasks. Each set contains X training tasks and 5 test tasks, where X can be 10, 25, 50, or 95.

```python
from rlbench.tasks import FS10_V1

train_tasks = FS10_V1['train']  # 10 training tasks
test_tasks = FS10_V1['test']    # 5 test tasks
```

Sources: [README.md:146-173]()

### Reinforcement Learning

The environment supports standard reinforcement learning approaches with customizable observation and action spaces.

Sources: [README.md:177-201]()

### Sim-to-Real Transfer

Domain randomization capabilities facilitate sim-to-real transfer research by randomizing visual properties, textures, lighting, and camera parameters.

Sources: [README.md:204-234]()

### Imitation Learning

The system provides tools for generating and using demonstrations that can be leveraged for behavioral cloning or other imitation learning approaches.

Sources: [README.md:236-269]()

### Multi-Task Learning

Like the few-shot learning sets, RLBench offers multi-task learning sets (MT15_V1, MT30_V1, MT55_V1, MT100_V1) containing X training tasks, where X can be 15, 30, 55, or 100.

Sources: [README.md:273-301]()

## Task System

The task system is a core component of RLBench, organizing over 100 manipulation tasks into meaningful sets.

### Task Organization

```mermaid
graph TD
    subgraph "Task Organization"
        TS["Task Sets"]
        FSSETS["Few-Shot Learning Sets"]
        MTSETS["Multi-Task Learning Sets"]
    end
    
    FSSETS --> FS10["FS10_V1"]
    FSSETS --> FS25["FS25_V1"]
    FSSETS --> FS50["FS50_V1"]
    FSSETS --> FS95["FS95_V1"]
    
    MTSETS --> MT15["MT15_V1"]
    MTSETS --> MT30["MT30_V1"]
    MTSETS --> MT55["MT55_V1"]
    MTSETS --> MT100["MT100_V1"]
    
    FS10 --> |"train"| TASKS1["10 Training Tasks"]
    FS10 --> |"test"| TASKS2["5 Test Tasks"]
    MT15 --> TASKS3["15 Training Tasks"]
    
    TASKS1 --> T1["e.g., ReachTarget"]
    TASKS1 --> T2["e.g., StackBlocks"]
    TASKS1 --> T3["e.g., OpenDrawer"]
```

Sources: [README.md:146-173](), [README.md:273-301]()

### Task Implementation

Each task in RLBench consists of two components:

1. A Python implementation file that defines task behavior, success criteria, and variations
2. A `.ttm` model file that contains the scene objects and demonstration waypoints

Task implementations inherit from the base Task class and define specific behaviors for each manipulation scenario.

Sources: [README.md:373-385]()

## Action System

The action system in RLBench determines how commands are sent to the robot arm and gripper.

```mermaid
classDiagram
    class ActionMode {
        +action(scene, action)
        +action_shape(scene)
        +action_bounds()
    }
    
    class ArmActionMode {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class GripperActionMode {
        +action(scene, action)
        +action_shape(scene)
    }
    
    class MoveArmThenGripper {
        -arm_action_mode
        -gripper_action_mode
        +action(scene, action)
    }
    
    class JointVelocity {
        +action(scene, action)
    }
    
    class JointPosition {
        +action(scene, action)
    }
    
    class EndEffectorPoseViaPlanning {
        +action(scene, action)
    }
    
    class Discrete {
        +action(scene, action)
    }
    
    ActionMode <|-- MoveArmThenGripper
    ArmActionMode <|-- JointVelocity
    ArmActionMode <|-- JointPosition
    ArmActionMode <|-- EndEffectorPoseViaPlanning
    GripperActionMode <|-- Discrete
    MoveArmThenGripper --> ArmActionMode: uses
    MoveArmThenGripper --> GripperActionMode: uses
```

Sources: [README.md:152-156](), [README.md:181-185]()

## Observation System

The observation system defines what information is captured from the simulation environment.

```mermaid
classDiagram
    class ObservationConfig {
        +left_shoulder_camera
        +right_shoulder_camera
        +wrist_camera
        +overhead_camera
        +front_camera
        +joint_velocities
        +joint_positions
        +gripper_open
        +set_all(value)
        +set_all_high_dim(value)
        +set_all_low_dim(value)
    }
    
    class CameraConfig {
        +rgb
        +depth
        +point_cloud
        +mask
        +image_size
        +set_all(value)
    }
    
    class Observation {
        +left_shoulder_rgb
        +left_shoulder_depth
        +wrist_rgb
        +joint_positions
        +joint_velocities
        +gripper_open
        +task_low_dim_state
        +get_low_dim_data()
    }
    
    ObservationConfig "1" --> "5" CameraConfig: contains
    ObservationConfig --> Observation: configures
    Scene --> Observation: generates
```

Sources: [README.md:387-404]()

## Integration with Other Systems

RLBench integrates with common reinforcement learning frameworks, particularly the Gymnasium (formerly Gym) API, allowing researchers to use familiar interfaces.

| Integration | Description |
|-------------|-------------|
| Gymnasium API | Allows using RLBench tasks as standard gym environments |
| Custom Robots | Support for different robot arms (Franka, Mico, Jaco, Sawyer, UR5) |
| PyRep | Direct interface to CoppeliaSim simulation engine |
| Domain Randomization | Visual and physical randomization for sim-to-real research |

Sources: [README.md:302-331](), [README.md:333-363]()

## Available Tools

RLBench includes several utility tools to support research workflows:

1. **Task Builder**: Interface for creating new tasks
2. **Dataset Generator**: Tool for generating datasets from task demonstrations
3. **Cinematic Recorder**: Utility for creating videos of task demonstrations

Sources: [README.md:372-385]()

## Related Wiki Pages

For more detailed information about specific aspects of RLBench, refer to these dedicated pages:

- [Installation](#1.1): Setup guide and requirements
- [Getting Started](#1.2): Basic usage examples and patterns
- [Repository Structure](#1.3): Organization of the codebase
- [Tasks](#3): Detailed explanation of the task system
- [Observation System](#4): In-depth coverage of observations
- [Action Modes](#5): Details on controlling the robot
- [Tools](#7): Guides for using the included utilities

---

