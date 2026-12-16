<!-- source: DeepWiki mcp.deepwiki.com · repo stepjam/RLBench · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [rlbench/backend/scene.py](rlbench/backend/scene.py)
- [rlbench/demo.py](rlbench/demo.py)
- [rlbench/environment.py](rlbench/environment.py)
- [rlbench/task_environment.py](rlbench/task_environment.py)

</details>



The Core Architecture of RLBench defines the fundamental components that make up the simulation environment, how they interact, and how data flows between them. This page explains the primary architectural elements and their relationships, providing a foundation for understanding how RLBench operates internally.

For specific information on individual components like Tasks, refer to [Tasks](#3), Action Modes, refer to [Action Modes](#5), or Observation configuration, refer to [Observation System](#4).

## Overview of the Core Architecture

RLBench's core architecture consists of several main components that work together to provide a flexible robotics simulation environment. These components are organized hierarchically, with the Environment serving as the main entry point and coordinator for the system.

```mermaid
classDiagram
    class "Environment" {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task()
    }
    
    class "TaskEnvironment" {
        -PyRep pyrep
        -Robot robot
        -Scene scene
        -Task task
        -ActionMode action_mode
        +reset()
        +step(action)
        +get_demos()
    }
    
    class "Scene" {
        -PyRep pyrep
        -Robot robot
        -Task task
        -ObservationConfig obs_config
        +load(task)
        +unload()
        +get_observation()
        +step()
    }
    
    class "Demo" {
        -List~Observation~ _observations
        -random_seed
        -num_reset_attempts
    }
    
    "Environment" --> "TaskEnvironment" : creates
    "Environment" --> "Scene" : manages
    "TaskEnvironment" --> "Scene" : uses
    "TaskEnvironment" --> "Demo" : generates
```

Sources: [rlbench/environment.py:27-205](), [rlbench/task_environment.py:23-169](), [rlbench/backend/scene.py:25-562](), [rlbench/demo.py:6-21]()

## Initialization Flow

The following diagram illustrates how the RLBench system is initialized and how the main components are created and connected.

```mermaid
sequenceDiagram
    participant "User Code" as User
    participant "Environment" as Env
    participant "PyRep" as PyRep
    participant "Robot" as Robot
    participant "Scene" as Scene
    participant "TaskEnvironment" as TaskEnv
    participant "Task" as Task

    User->>Env: create Environment(action_mode, obs_config)
    User->>Env: launch()
    Env->>PyRep: launch(TTT_FILE)
    Env->>Robot: create Robot(arm, gripper)
    Env->>Scene: create Scene(pyrep, robot, obs_config)
    Env->>Robot: set control mode
    User->>Env: get_task(task_class)
    Env->>Task: create task_class(pyrep, robot)
    Env->>TaskEnv: create TaskEnvironment(pyrep, robot, scene, task, ...)
    Env-->>User: return TaskEnvironment
    User->>TaskEnv: reset()
    TaskEnv->>Scene: reset()
    TaskEnv->>Scene: init_episode(variation_number)
    Scene-->>TaskEnv: return descriptions, observation
    TaskEnv-->>User: return descriptions, observation
```

Sources: [rlbench/environment.py:97-154](), [rlbench/task_environment.py:75-90]()

## Core Components

### Environment

The `Environment` class is the main entry point for RLBench. It manages the PyRep simulation environment, creates and configures the robot, scene, and task environments. It provides methods for launching the simulation, loading tasks, and shutting down the environment.

Key responsibilities:
- Initializing the PyRep simulation
- Setting up the robot and scene
- Loading tasks and creating task environments
- Managing domain randomization if enabled

```mermaid
flowchart TD
    subgraph "Environment Class"
        ENV["Environment"] -->|"initializes"| PR["PyRep"]
        ENV -->|"creates"| ROB["Robot"]
        ENV -->|"creates"| SC["Scene / DomainRandomizationScene"]
        ENV -->|"loads"| TASK["Task"]
        ENV -->|"creates"| TE["TaskEnvironment"]
    end
    
    subgraph "Configuration"
        AM["ActionMode"] -->|"configures"| ENV
        OC["ObservationConfig"] -->|"configures"| ENV
        DR["Domain Randomization Config"] -.->|"optional"| ENV
    end
    
    ENV -->|"returns"| TE
```

Sources: [rlbench/environment.py:27-205]()

### Scene

The `Scene` class controls what is currently in the simulation scene. It is responsible for:
- Loading and unloading tasks
- Initializing episodes for tasks with different variations
- Positioning tasks in the workspace
- Managing the camera system and observations
- Getting demonstrations

The Scene plays a crucial role as the bridge between the high-level task environment and the low-level PyRep simulation.

```mermaid
flowchart TD
    subgraph "Scene Class"
        SC["Scene"] -->|"manages"| CAM["Cameras"]
        SC -->|"works with"| WS["Workspace"]
        SC -->|"loads"| TSK["Task"]
        SC -->|"produces"| OBS["Observation"]
    end
    
    subgraph "Cameras"
        CAM --> LS["Left Shoulder Camera"]
        CAM --> RS["Right Shoulder Camera"]
        CAM --> OH["Overhead Camera"]
        CAM --> WR["Wrist Camera"]
        CAM --> FR["Front Camera"]
    end
    
    SC -->|"get_observation()"| OBS
    SC -->|"get_demo()"| DEMO["Demo"]
```

Sources: [rlbench/backend/scene.py:25-562]()

### TaskEnvironment

The `TaskEnvironment` class represents a specific task instance within the environment. It provides the interface for interacting with a loaded task, including:
- Resetting the environment to start a new episode
- Stepping through the environment with actions
- Retrieving observations
- Getting demonstrations (either stored or live)
- Managing task variations

```mermaid
flowchart TD
    subgraph "TaskEnvironment Class"
        TE["TaskEnvironment"] -->|"uses"| SC["Scene"]
        TE -->|"executes"| TSK["Task"]
        TE -->|"applies"| ACT["ActionMode"]
    end
    
    TE -->|"reset()"| RST["New Episode"]
    TE -->|"step(action)"| STP["Execute Action"]
    TE -->|"get_demos()"| DEM["Demonstrations"]
    
    RST --> OBS1["Initial Observation"]
    STP --> OBS2["Next Observation"]
    STP --> RWD["Reward"]
    STP --> TERM["Termination Signal"]
```

Sources: [rlbench/task_environment.py:23-169]()

## Data Flow

The following diagram illustrates the data flow during a typical interaction cycle with RLBench:

```mermaid
flowchart LR
    subgraph "User Code"
        RESET["reset()"]
        ACTION["action"]
        STEP["step(action)"]
    end
    
    subgraph "Task Environment"
        RESET --> TE_RESET["TaskEnvironment.reset()"]
        STEP --> TE_STEP["TaskEnvironment.step()"]
        TE_RESET --> SC_RESET["Scene.reset()"]
        TE_RESET --> SC_INIT["Scene.init_episode()"]
        TE_STEP --> AM_ACT["ActionMode.action()"]
        TE_STEP --> TSK_SUC["Task.success()"]
    end
    
    subgraph "Scene"
        SC_RESET
        SC_INIT
        SC_OBS["Scene.get_observation()"]
    end
    
    subgraph "Observation"
        SC_OBS --> OBS["Observation"]
        OBS --> CAM_DATA["Camera Data"]
        OBS --> ROBOT_DATA["Robot State"]
        OBS --> TASK_DATA["Task State"]
    end
    
    TE_RESET --> SC_OBS
    TE_STEP --> SC_OBS
    SC_OBS --> OBS
    
    OBS --> USER_OBS["Observation (to user)"]
    TSK_SUC --> USER_RWD["Reward (to user)"]
    TSK_SUC --> USER_TERM["Termination (to user)"]
```

Sources: [rlbench/task_environment.py:75-109](), [rlbench/backend/scene.py:173-312]()

## Component Relationships

This diagram shows the key class relationships and how they interact with each other:

```mermaid
classDiagram
    class "Environment" {
        -PyRep _pyrep
        -Robot _robot
        -Scene _scene
        -ActionMode _action_mode
        -ObservationConfig _obs_config
        +launch()
        +shutdown()
        +get_task()
    }
    
    class "TaskEnvironment" {
        -PyRep pyrep
        -Robot robot
        -Scene scene
        -Task task
        -ActionMode action_mode
        +reset()
        +step(action)
        +get_demos()
    }
    
    class "Scene" {
        -PyRep pyrep
        -Robot robot
        -Task task
        -ObservationConfig obs_config
        +load(task)
        +unload()
        +get_observation()
        +step()
    }
    
    class "Task" {
        +init_task()
        +init_episode(index)
        +success()
    }
    
    class "Robot" {
        -Arm arm
        -Gripper gripper
    }
    
    class "Observation" {
        +camera_images
        +joint_positions
        +gripper_open
    }
    
    class "ActionMode" {
        +action(scene, action)
        +action_shape(scene)
    }
    
    "Environment" --> "PyRep" : uses
    "Environment" --> "Robot" : creates
    "Environment" --> "Scene" : creates
    "Environment" --> "TaskEnvironment" : creates
    "TaskEnvironment" --> "Scene" : uses
    "TaskEnvironment" --> "Task" : executes
    "TaskEnvironment" --> "ActionMode" : applies
    "Scene" --> "PyRep" : interfaces with
    "Scene" --> "Robot" : controls
    "Scene" --> "Task" : loads
    "Scene" --> "Observation" : generates
    "Robot" --> "Arm" : has
    "Robot" --> "Gripper" : has
```

Sources: [rlbench/environment.py:27-154](), [rlbench/task_environment.py:23-109](), [rlbench/backend/scene.py:25-312]()

## Key Processes

### Task Loading Process

```mermaid
flowchart TD
    ENV["Environment"] -->|"get_task(Task)"| UNLOAD["Scene.unload()"]
    UNLOAD --> CREATE["Create Task"]
    CREATE --> TE["Create TaskEnvironment"]
    TE --> SC_LOAD["Scene.load(task)"]
    SC_LOAD --> CENTER["Center task in workspace"]
    CENTER --> SAVE["Save initial task state"]
```

Sources: [rlbench/environment.py:141-154](), [rlbench/backend/scene.py:82-96]()

### Episode Initialization Process

```mermaid
flowchart TD
    TE["TaskEnvironment"] -->|"reset()"| SC_RESET["Scene.reset()"]
    SC_RESET --> INIT_EP["Scene.init_episode(variation)"]
    INIT_EP --> INIT_TASK["Task.init_task() if needed"]
    INIT_TASK --> TASK_INIT_EP["Task.init_episode(index)"]
    TASK_INIT_EP --> PLACE["Place task if not static"]
    PLACE --> VALIDATE["Task.validate()"]
    VALIDATE --> PHYSICS["Run physics steps"]
    PHYSICS --> OBS["Get observation"]
```

Sources: [rlbench/task_environment.py:75-90](), [rlbench/backend/scene.py:108-151]()

## Conclusion

The core architecture of RLBench provides a flexible and extensible framework for robotics tasks and reinforcement learning research. The hierarchical design separates concerns between environment management, task definition, observation collection, and action execution, making it easy to define new tasks, customize observation formats, and implement different control schemes.

This architecture allows researchers to focus on their specific research questions while the system handles the complexities of robot simulation, task setup, and data collection.

---

