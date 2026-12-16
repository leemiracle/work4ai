<!-- source: DeepWiki mcp.deepwiki.com · repo google-research/ravens · page 2 Core Architecture · fetched 2026-11-24 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/environments/environment.py](ravens/environments/environment.py)
- [ravens/tasks/planners.py](ravens/tasks/planners.py)
- [ravens/tasks/task.py](ravens/tasks/task.py)
- [ravens/tasks/tasks_test.py](ravens/tasks/tasks_test.py)

</details>



This document provides an overview of the fundamental systems that make up Ravens: environments, tasks, and motion planning. It covers the core architectural patterns, component relationships, and data flow between the major subsystems.

For detailed information about specific task implementations, see [Manipulation Tasks](#5). For agent architectures and learning algorithms, see [Learning Agents](#4). For low-level robot control details, see [Robot Actions and Control](#3).

## System Overview

The Ravens framework is built around three core architectural pillars that work together to enable robotic manipulation research:

```mermaid
graph TB
    subgraph "Environment Layer"
        ENV["Environment<br/>(environment.py)"]
        CONT_ENV["ContinuousEnvironment<br/>(environment.py)"]
        HEIGHT_ENV["EnvironmentNoRotationsWithHeightmap<br/>(environment.py)"]
    end
    
    subgraph "Task Layer"
        TASK["Task<br/>(task.py)"]
        ORACLE["Oracle Agents<br/>(task.py)"]
        CONT_ORACLE["ContinuousOracle<br/>(task.py)"]
    end
    
    subgraph "Motion Planning Layer"
        PLANNER["Planner<br/>(planners.py)"]
        PICK_PLANNER["PickPlacePlanner<br/>(planners.py)"]
        PUSH_PLANNER["PushPlanner<br/>(planners.py)"]
    end
    
    subgraph "PyBullet Physics"
        PHYSICS["Physics Simulation"]
        UR5["UR5 Robot Model"]
        OBJECTS["Scene Objects"]
    end
    
    ENV --> TASK
    CONT_ENV --> TASK
    HEIGHT_ENV --> TASK
    
    TASK --> ORACLE
    TASK --> CONT_ORACLE
    
    CONT_ORACLE --> PLANNER
    PLANNER --> PICK_PLANNER
    PLANNER --> PUSH_PLANNER
    
    ENV --> PHYSICS
    PHYSICS --> UR5
    PHYSICS --> OBJECTS
    
    TASK --> ENV
    ORACLE --> ENV
```

**Environment System**: Manages PyBullet physics simulation, robot control, and sensory observations. The base `Environment` class provides OpenAI Gym-style interface with RGB-D camera observations and pose-based actions.

**Task Framework**: Defines manipulation problems, goal specifications, reward functions, and expert demonstration systems. Tasks coordinate with environments to set up scenes and evaluate performance.

**Motion Planning**: Converts discrete pick-and-place poses into smooth robot trajectories using spline interpolation, enabling both discrete and continuous control paradigms.

Sources: [ravens/environments/environment.py:42-532](), [ravens/tasks/task.py:36-462](), [ravens/tasks/planners.py:27-226]()

## Core Components

The following diagram shows the key classes and their inheritance relationships:

```mermaid
classDiagram
    class Environment {
        +pix_size: float
        +obj_ids: dict
        +homej: ndarray
        +agent_cams: list
        +ur5: int
        +ee: object
        +reset() obs
        +step(action) tuple
        +render_camera(config) tuple
        +movej(targj, speed) bool
        +movep(pose, speed) bool
    }
    
    class ContinuousEnvironment {
        +get_ee_pose() tuple
        +step(action) tuple
    }
    
    class EnvironmentNoRotationsWithHeightmap {
        +step(action) tuple
        +_get_obs() dict
    }
    
    class Task {
        +continuous: bool
        +ee: class
        +primitive: object
        +goals: list
        +progress: float
        +reset(env) None
        +oracle(env) object
        +reward() tuple
        +done() bool
        +get_true_image(env) tuple
    }
    
    class ContinuousOracle {
        +_env: Environment
        +_base_oracle: object
        +_planner: Planner
        +_actions: list
        +act(obs, info) dict
    }
    
    class Planner {
        +steps_per_seg: int
        +t_max: float
        +height: float
        +poses: list
        +_preprocess_poses(*poses) None
        +_postprocess_poses(poses, xnew) list
        +__call__(*poses) list
    }
    
    class PickPlacePlanner {
        +NUM_POSES: int = 7
        +_preprocess_poses(start, pick, place) None
        +_postprocess_poses(poses, xnew) list
    }
    
    class PushPlanner {
        +NUM_POSES: int = 5
        +_preprocess_poses(start, pushstart, pushend) None
        +_postprocess_poses(poses, xnew) list
    }
    
    Environment <|-- ContinuousEnvironment
    Environment <|-- EnvironmentNoRotationsWithHeightmap
    Planner <|-- PickPlacePlanner
    Planner <|-- PushPlanner
    
    Task --> ContinuousOracle : creates
    ContinuousOracle --> Planner : uses
    Environment --> Task : manages
```

### Environment Classes

The `Environment` class [ravens/environments/environment.py:42-407]() serves as the central simulation manager:

- **PyBullet Integration**: Initializes physics simulation with configurable rendering options [ravens/environments/environment.py:105-148]()
- **Robot Control**: Manages UR5 arm with joint-level (`movej`) and Cartesian (`movep`) control [ravens/environments/environment.py:351-396]()
- **Observation System**: Provides RGB-D camera observations from multiple viewpoints [ravens/environments/environment.py:398-406]()
- **Object Management**: Tracks rigid, fixed, and deformable objects in simulation [ravens/environments/environment.py:159-169]()

### Task Base Class

The `Task` class [ravens/tasks/task.py:36-414]() defines the structure of manipulation problems:

- **Goal Management**: Maintains ordered list of goal specifications with success criteria [ravens/tasks/task.py:63-65]()
- **Oracle System**: Provides expert demonstrations for imitation learning [ravens/tasks/task.py:83-205]()
- **Reward Computation**: Evaluates task progress using pose matching or zone containment metrics [ravens/tasks/task.py:211-277]()
- **Scene Setup**: Coordinates with environment to place objects and define workspace bounds [ravens/tasks/task.py:69-77]()

### Motion Planning System

The `Planner` base class [ravens/tasks/planners.py:27-134]() implements spline-based trajectory generation:

- **Spline Interpolation**: Uses scipy to create smooth position and rotation trajectories [ravens/tasks/planners.py:52-71]()
- **Waypoint Generation**: Converts discrete poses into intermediate trajectory points [ravens/tasks/planners.py:72-94]()
- **Command Integration**: Adds gripper/end-effector commands at appropriate trajectory points [ravens/tasks/planners.py:170-181](), [ravens/tasks/planners.py:214-225]()

Sources: [ravens/environments/environment.py:42-532](), [ravens/tasks/task.py:36-462](), [ravens/tasks/planners.py:27-226]()

## Data Flow and Interaction

The following sequence diagram illustrates how the core components interact during task execution:

```mermaid
sequenceDiagram
    participant User as "User/Script"
    participant Env as "Environment"
    participant Task as "Task"
    participant Oracle as "Oracle"
    participant Planner as "Planner"
    participant PyBullet as "PyBullet"
    
    User->>Env: "Environment(assets_root)"
    User->>Task: "Task(continuous=True/False)"
    User->>Env: "env.set_task(task)"
    
    User->>Env: "env.reset()"
    Env->>Task: "task.reset(env)"
    Task->>Env: "add_object(urdf, pose)"
    Env->>PyBullet: "load_urdf()"
    Task-->>Task: "setup goals, bounds"
    
    User->>Task: "task.oracle(env)"
    Task->>Oracle: "create oracle agent"
    
    loop "Episode Execution"
        User->>Oracle: "oracle.act(obs, info)"
        
        alt "Continuous Mode"
            Oracle->>Task: "_discrete_oracle.act()"
            Task-->>Oracle: "pick/place poses"
            Oracle->>Planner: "_planner(start, pick, place)"
            Planner-->>Planner: "spline interpolation"
            Planner-->>Oracle: "action sequence"
            Oracle-->>User: "continuous action"
        else "Discrete Mode"
            Oracle->>Task: "get_true_image(env)"
            Task->>Env: "render_camera()"
            Env-->>Task: "color, depth, segm"
            Oracle-->>Oracle: "pose calculation"
            Oracle-->>User: "pick/place poses"
        end
        
        User->>Env: "env.step(action)"
        Env->>Task: "task.primitive(action)"
        Task->>Env: "movej() / movep()"
        Env->>PyBullet: "robot control"
        Env->>Task: "task.reward()"
        Env-->>User: "obs, reward, done, info"
    end
```

### Key Interaction Patterns

**Environment-Task Coordination**: Tasks call environment methods to place objects [ravens/environments/environment.py:159-169]() and get observations [ravens/tasks/task.py:322-339](), while environments delegate primitive execution to tasks [ravens/environments/environment.py:234]().

**Oracle Integration**: The discrete oracle uses perfect scene information [ravens/tasks/task.py:114-116]() to compute pick-place poses, while the continuous oracle wraps discrete poses with motion planning [ravens/tasks/task.py:89-105]().

**Motion Planning Pipeline**: Continuous tasks use planners to convert discrete waypoints into smooth trajectories with appropriate gripper commands [ravens/tasks/task.py:441-457]().

Sources: [ravens/environments/environment.py:179-255](), [ravens/tasks/task.py:83-457](), [ravens/tasks/planners.py:83-94]()

## Integration Points

### Environment-Task Interface

| Method | Environment Role | Task Role |
|--------|------------------|-----------|
| `reset()` | Initialize simulation, load robot | Place objects, set goals |
| `step()` | Execute robot motion, physics | Define primitive actions |
| `render_camera()` | Generate RGB-D observations | Process for oracle planning |
| `add_object()` | Load URDF into simulation | Specify object poses |

### Task-Oracle Interface

| Component | Discrete Mode | Continuous Mode |
|-----------|---------------|-----------------|
| Input | RGB-D + segmentation | Same + trajectory state |
| Planning | Direct pose computation | Discrete poses + spline planning |
| Output | `{'pose0': pick, 'pose1': place}` | `{'move_cmd': pose, 'suction_cmd': bool}` |
| Execution | Single primitive call | Sequence of incremental moves |

### Control Flow Variants

The architecture supports multiple control paradigms through polymorphism:

- **Discrete Control**: Direct pose commands via `Environment.step()` [ravens/environments/environment.py:224-255]()
- **Continuous Control**: Incremental commands via `ContinuousEnvironment.step()` [ravens/environments/environment.py:504-531]()
- **Heightmap Observations**: Specialized observation space via `EnvironmentNoRotationsWithHeightmap` [ravens/environments/environment.py:449-460]()

Sources: [ravens/environments/environment.py:224-531](), [ravens/tasks/task.py:83-457](), [ravens/tasks/tasks_test.py:30-150]()

---

