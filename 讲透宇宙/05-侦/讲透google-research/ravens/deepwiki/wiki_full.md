# Page: Ravens Overview

# Ravens Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oss_scripts/install_cuda.sh](oss_scripts/install_cuda.sh)
- [oss_scripts/run.sh](oss_scripts/run.sh)
- [ravens/__init__.py](ravens/__init__.py)

</details>



## Purpose and Scope

Ravens is a comprehensive robotic manipulation research platform that provides simulated tabletop rearrangement tasks for learning vision-based robot control. This document introduces the fundamental architecture and components of the Ravens framework. For detailed information about specific subsystems, see [Core Architecture](#2), [Learning Agents](#4), and [Manipulation Tasks](#5). For installation and setup procedures, see [Installation and Setup](#7).

The Ravens framework serves as the reference implementation for Transporter Networks research, providing a complete pipeline from expert demonstration collection through neural network training to robotic task evaluation.

*Sources: [README.md:1-28](), [ravens/__init__.py:16-23]()*

## Framework Architecture

Ravens implements a modular architecture centered around three core pillars: simulation infrastructure, learning algorithms, and data pipelines. The framework integrates PyBullet physics simulation with neural network training to enable research in vision-based robotic manipulation.

### High-Level System Organization

```mermaid
graph TB
    subgraph "ravens Package Structure"
        ENV["Environment Classes<br/>ravens.environments"]
        TASKS["Task Definitions<br/>ravens.tasks"] 
        AGENTS["Learning Agents<br/>ravens.agents"]
        MODELS["Neural Networks<br/>ravens.models"]
        DATASET["Dataset Management<br/>ravens.dataset"]
    end
    
    subgraph "Core Scripts"
        DEMOS["Demo Collection<br/>ravens/demos.py"]
        TRAIN["Model Training<br/>ravens/train.py"] 
        TEST["Agent Evaluation<br/>ravens/test.py"]
        PLOT["Result Analysis<br/>ravens/plot.py"]
    end
    
    subgraph "PyBullet Integration"
        PYBULLET["Physics Simulation<br/>pybullet"]
        ASSETS["3D Assets<br/>ravens/environments/assets/"]
    end
    
    ENV --> PYBULLET
    ENV --> ASSETS
    TASKS --> ENV
    AGENTS --> MODELS
    DEMOS --> TASKS
    DEMOS --> DATASET
    TRAIN --> AGENTS
    TRAIN --> DATASET
    TEST --> AGENTS
    PLOT --> TEST
    
    style ENV fill:#f9f9f9
    style AGENTS fill:#f9f9f9
    style TASKS fill:#f9f9f9
```

*Sources: [ravens/__init__.py:18-22](), [oss_scripts/run.sh:3-44]()*

### Task Execution and Learning Pipeline

The Ravens framework implements a complete research pipeline that flows from expert demonstrations through neural network training to autonomous robot evaluation:

```mermaid
sequenceDiagram
    participant User as "Research User"
    participant Demos as "ravens/demos.py"
    participant Dataset as "Dataset"
    participant Train as "ravens/train.py"
    participant Agent as "Agent Classes"
    participant Test as "ravens/test.py"
    participant Plot as "ravens/plot.py"
    
    User->>Demos: "Generate demonstrations"
    Demos->>Dataset: "Store expert trajectories"
    User->>Train: "Train neural networks"
    Train->>Dataset: "Load training data"
    Train->>Agent: "Update model parameters"
    User->>Test: "Evaluate performance"
    Test->>Agent: "Load trained models"
    Test->>User: "Generate results.pkl"
    User->>Plot: "Analyze results"
    Plot->>User: "Performance visualizations"
```

*Sources: [oss_scripts/run.sh:5-44](), [README.md:78-109]()*

## Core Components

### Simulation Infrastructure

Ravens builds on PyBullet to provide realistic physics simulation for robotic manipulation research. The `Environment` class serves as the primary interface, managing robot control, object dynamics, and visual observations.

| Component | File Location | Purpose |
|-----------|---------------|---------|
| `Environment` | `ravens.environments.environment` | Core simulation interface |
| `Task` | `ravens.tasks` | Task definitions and goal specifications |
| Robot Primitives | `ravens.primitives` | Low-level robot actions |
| 3D Assets | `ravens/environments/assets/` | Object meshes and textures |

*Sources: [ravens/__init__.py:22](), [README.md:131-137]()*

### Learning System Architecture

```mermaid
classDiagram
    class Environment {
        +step(action)
        +reset()
        +render()
    }
    
    class Task {
        +reset(env)
        +reward()
        +oracle(env)
    }
    
    class Agent {
        +act(obs, info)
        +train(dataset)
        +load(checkpoint)
    }
    
    class Dataset {
        +add(obs, act, reward, info)
        +sample(batch_size)
        +load(path)
    }
    
    Environment --> Task : "manages"
    Task --> Agent : "provides demos"  
    Agent --> Dataset : "learns from"
    Dataset --> Environment : "replays in"
```

*Sources: [ravens/__init__.py:18-23](), [README.md:129-137]()*

## Research Platform Features

### Manipulation Task Suite

Ravens provides 10 distinct tabletop manipulation tasks that test different aspects of robotic intelligence:

| Task Category | Examples | Key Challenges |
|---------------|----------|----------------|
| **Basic Placement** | `place-red-in-green` | Color recognition, spatial reasoning |
| **Shape Matching** | `block-insertion`, `align-box-corner` | Geometric understanding |
| **Sequential Assembly** | `towers-of-hanoi`, `stack-block-pyramid` | Multi-step planning |
| **Kit Assembly** | `assembling-kits` | Object recognition, pose estimation |
| **Logistics** | `palletizing-boxes`, `packing-boxes` | Space optimization |
| **Deformable Objects** | `manipulating-rope` | Non-rigid body manipulation |
| **Pushing Tasks** | `sweeping-piles` | Contact-rich manipulation |

*Sources: [README.md:8-19]()*

### Expert Demonstration System

Each task includes a scripted oracle that generates expert demonstrations for imitation learning. The oracle agents provide optimal solutions that serve as training targets for neural network policies.

```mermaid
graph LR
    subgraph "Oracle System"
        TASK_ORACLE["Task.oracle(env)"]
        EXPERT_POLICY["Expert Demonstrations"]
        DATASET_GEN["Dataset Generation"]
    end
    
    subgraph "Learning Pipeline"
        NEURAL_AGENT["Neural Network Agent"]
        IMITATION["Imitation Learning"]
        EVALUATION["Performance Testing"]
    end
    
    TASK_ORACLE --> EXPERT_POLICY
    EXPERT_POLICY --> DATASET_GEN
    DATASET_GEN --> IMITATION
    IMITATION --> NEURAL_AGENT
    NEURAL_AGENT --> EVALUATION
```

*Sources: [README.md:4](), [oss_scripts/run.sh:5-6]()*

### Multi-Modal Learning Support

Ravens supports various learning paradigms and agent architectures:

- **Vision-based agents**: Learn directly from RGB-D camera observations
- **State-based agents**: Use ground-truth object poses for comparison baselines  
- **Imitation learning**: Train from expert demonstrations
- **Reinforcement learning**: Learn from reward functions with partial credit

The modular design allows researchers to experiment with different combinations of observation spaces, action representations, and learning algorithms within a consistent evaluation framework.

*Sources: [README.md:3-4](), [ravens/__init__.py:18-21]()*

---

# Page: Core Architecture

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

# Page: Environment System

# Environment System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/environments/environment.py](ravens/environments/environment.py)

</details>



## Purpose and Scope

The Environment System provides the core simulation infrastructure for Ravens, implementing OpenAI Gym-compatible environments that integrate PyBullet physics simulation with robotic manipulation tasks. This system manages the UR5 robot arm, camera observations, object physics, and the interface between learning agents and manipulation tasks.

For information about the manipulation tasks that run within these environments, see [Task Framework](#2.2). For details about robot motion planning and trajectory generation, see [Motion Planning and Trajectories](#2.3).

## Environment Architecture Overview

The Environment System follows a modular architecture with three main environment variants that share common simulation infrastructure while providing specialized interfaces for different control paradigms.

**Environment Class Hierarchy**

```mermaid
classDiagram
    class Environment {
        +gym.Env
        +pybullet integration
        +reset() obs
        +step(action) obs, reward, done, info
        +render_camera(config)
        +movej(targj, speed)
        +movep(pose, speed)
        +solve_ik(pose)
        +add_object(urdf, pose)
        +is_static bool
    }
    
    class EnvironmentNoRotationsWithHeightmap {
        +heightmap observations
        +no rotation actions
        +step(action) obs, reward, done, info
        +_get_obs() heightmap_obs
    }
    
    class ContinuousEnvironment {
        +continuous actions
        +move_cmd, suction_cmd
        +acts_left tracking
        +get_ee_pose()
        +step(action) obs, reward, done, info
    }
    
    Environment <|-- EnvironmentNoRotationsWithHeightmap
    Environment <|-- ContinuousEnvironment
```

**Environment System Data Flow**

```mermaid
flowchart TD
    subgraph "Environment Initialization"
        A["Environment.__init__()"] --> B["PyBullet p.connect()"]
        B --> C["Load assets_root"]
        C --> D["Configure cameras"]
        D --> E["Set observation/action spaces"]
    end
    
    subgraph "Episode Reset"
        F["reset()"] --> G["p.resetSimulation()"]
        G --> H["Load plane.urdf, workspace.urdf"]
        H --> I["Load UR5 ur5.urdf"]
        I --> J["Initialize end effector"]
        J --> K["task.reset(env)"]
        K --> L["_get_obs()"]
    end
    
    subgraph "Action Execution"
        M["step(action)"] --> N["task.primitive()"]
        N --> O["movej() / movep()"]
        O --> P["p.stepSimulation()"]
        P --> Q["is_static check"]
        Q --> R["task.reward()"]
        R --> S["_get_obs()"]
    end
    
    subgraph "Observation Generation"
        T["_get_obs()"] --> U["render_camera()"]
        U --> V["p.getCameraImage()"]
        V --> W["RGB-D processing"]
    end
    
    A --> F
    F --> M
    M --> T
    
    style A fill:#e1f5fe
    style F fill:#fff3e0
    style M fill:#f3e5f5
    style T fill:#e8f5e8
```

Sources: [ravens/environments/environment.py:42-532]()

## Core Environment Class

The base `Environment` class provides the fundamental simulation infrastructure and implements the OpenAI Gym interface for robotic manipulation tasks.

### PyBullet Integration and Initialization

The environment initializes PyBullet with configurable rendering options and physics parameters:

| Parameter | Default | Purpose |
|-----------|---------|---------|
| `assets_root` | Required | Root directory for URDF assets |
| `disp` | `False` | Enable PyBullet GUI display |
| `shared_memory` | `False` | Use shared memory for rendering |
| `hz` | `240` | Physics simulation frequency |
| `use_egl` | `False` | Enable EGL rendering (Linux only) |

The initialization process loads essential URDF files and configures the robot workspace:

```mermaid
sequenceDiagram
    participant Init as "__init__()"
    participant PyBullet as "p (PyBullet)"
    participant Assets as "Asset Loader"
    
    Init->>PyBullet: "p.connect(display_option)"
    Init->>PyBullet: "p.loadPlugin('fileIOPlugin')"
    Init->>Assets: "Set assets_root path"
    Init->>PyBullet: "p.setPhysicsEngineParameter()"
    Init->>PyBullet: "p.setTimeStep(1/hz)"
    
    Note over Init,PyBullet: Configure cameras and observation spaces
    Init->>Init: "Setup agent_cams (RealSenseD415)"
    Init->>Init: "Define observation_space (color, depth)"
    Init->>Init: "Define action_space (pose0, pose1)"
```

Sources: [ravens/environments/environment.py:45-151]()

### Robot Control System

The environment manages UR5 robot arm control through three primary movement functions:

**Joint Space Control (`movej`)**
- Moves robot to target joint configuration
- Uses position control with constant velocity
- Implements timeout protection
- Source: [ravens/environments/environment.py:351-374]()

**Cartesian Space Control (`movep`)**
- Moves end effector to target pose
- Internally uses `solve_ik()` for inverse kinematics
- Source: [ravens/environments/environment.py:376-379]()

**Inverse Kinematics (`solve_ik`)**
- Calculates joint angles for desired end effector pose
- Uses PyBullet's `calculateInverseKinematics()`
- Includes joint limits and rest pose constraints
- Source: [ravens/environments/environment.py:381-396]()

### Object and Physics Management

The environment tracks objects in three categories stored in `obj_ids` dictionary:

| Category | Description | Fixed Base |
|----------|-------------|------------|
| `'fixed'` | Static objects (workspace, fixtures) | Yes |
| `'rigid'` | Movable objects (blocks, tools) | No |
| `'deformable'` | Soft objects (cloth, ropes) | No |

The `is_static` property determines when physics simulation has settled by checking object velocities against a threshold of `5e-3`.

Sources: [ravens/environments/environment.py:71, 153-157, 159-169]()

## Environment Variants

### EnvironmentNoRotationsWithHeightmap

This specialized environment eliminates rotation actions and provides heightmap-based observations, suitable for tasks that don't require precise orientation control.

**Key Modifications:**
- Action space limited to positions only: `pose0` and `pose1` contain only position bounds
- Observations replaced with heightmap tuple: `(colormap, heightmap)`
- All rotations forced to `[0, 0, 0, 1]` (no rotation)
- Uses `utils.get_fused_heightmap()` for observation generation

```mermaid
flowchart LR
    subgraph "Standard Environment"
        A["RGB-D observations"] --> B["6DOF actions (pos + rot)"]
    end
    
    subgraph "NoRotationsWithHeightmap"
        C["Heightmap observations"] --> D["3DOF actions (pos only)"]
    end
    
    A -.-> C
    B -.-> D
    
    style C fill:#fff3e0
    style D fill:#fff3e0
```

Sources: [ravens/environments/environment.py:409-461]()

### ContinuousEnvironment

The `ContinuousEnvironment` enables incremental control for continuous manipulation tasks, contrasting with the discrete pick-and-place actions of the base environment.

**Action Space Structure:**
- `move_cmd`: Incremental position and orientation commands
- `suction_cmd` or `slowdown_cmd`: End effector control (task-dependent)
- `acts_left`: Remaining action budget for episode termination

**Task-Specific Adaptations:**
- Suction tasks: Uses `suction_cmd` for gripper control
- Push tasks (Spatula end effector): Uses `slowdown_cmd` for speed control
- Dynamic action space reconfiguration in `set_task()`

Sources: [ravens/environments/environment.py:463-532]()

## Observation System

The observation system generates multi-camera RGB-D images using configurable camera setups and PyBullet's rendering pipeline.

### Camera Configuration

Environments use `cameras.RealSenseD415.CONFIG` by default, which defines:
- Image size and intrinsic parameters
- Camera poses and orientations
- Depth range (`zrange`) and noise settings

### Rendering Pipeline

```mermaid
flowchart TD
    A["render_camera(config)"] --> B["Extract camera parameters"]
    B --> C["Compute view matrix"]
    C --> D["Compute projection matrix"]
    D --> E["p.getCameraImage()"]
    E --> F["Process color image"]
    F --> G["Process depth image"]
    G --> H["Generate segmentation mask"]
    
    subgraph "Camera Parameters"
        I["position, rotation"] --> J["lookdir, updir"]
        J --> K["viewMatrix"]
        L["intrinsics, image_size"] --> M["FOV calculation"]
        M --> N["projectionMatrix"]
    end
    
    B --> I
    B --> L
    K --> C
    N --> D
    
    style E fill:#e1f5fe
```

**Observation Space Structure:**
- `color`: Tuple of RGB images from each camera (uint8, shape + (3,))
- `depth`: Tuple of depth images from each camera (float32)
- Optional noise injection for both modalities

Sources: [ravens/environments/environment.py:270-323, 398-406]()

## PyBullet Integration Details

The environment provides a comprehensive interface to PyBullet physics simulation with several key integration points:

### Physics Configuration
- Gravity set to `[0, 0, -9.8]`
- Deformable world support via `p.RESET_USE_DEFORMABLE_WORLD`
- File caching disabled for consistent asset loading
- Physics timestep configured via `hz` parameter

### Asset Management
- URDF loading through `pybullet_utils.load_urdf()`
- Asset search paths include `assets_root` and temp directory
- Standard workspace components: plane, UR5 workspace, UR5 robot

### Simulation Control
- Asynchronous stepping until objects settle (`is_static`)
- Rendering control for performance optimization
- EGL rendering support for headless operation

Sources: [ravens/environments/environment.py:105-148, 179-222, 242-245]()

---

# Page: Task Framework

# Task Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/task.py](ravens/tasks/task.py)

</details>



The Task Framework provides the foundation for defining manipulation problems in Ravens. This document covers the `Task` base class, oracle demonstration system, goal representation, reward calculation, and task completion evaluation. For information about specific task implementations, see [Basic Manipulation Tasks](#5.1), [Assembly and Stacking Tasks](#5.2), and [Logistics and Packing Tasks](#5.3). For details about the underlying simulation environment, see [Environment System](#2.1).

## Core Task Class

The `Task` class serves as the base class for all manipulation tasks in Ravens. It defines the fundamental structure and interface that all specific tasks must implement.

### Task Initialization

The `Task` constructor establishes the core configuration for both discrete and continuous variants:

```python
def __init__(self, continuous = False):
    self.continuous = continuous
    self.ee = Suction
    self.mode = 'train'
    self.sixdof = False
    if continuous:
        self.primitive = primitives.PickPlaceContinuous()
    else:
        self.primitive = primitives.PickPlace()
```

Key initialization parameters include:
- **continuous**: Determines whether to use discrete or continuous action primitives
- **ee**: End effector type (defaults to `Suction` gripper)
- **primitive**: Action primitive instance based on continuous flag
- **oracle_cams**: Camera configuration for oracle demonstrations
- **bounds**: Workspace boundaries as 3D bounding box
- **pos_eps** and **rot_eps**: Position and rotation tolerances for pose matching

### Task State Management

The task maintains several critical state variables:

| Variable | Purpose | Default Value |
|----------|---------|---------------|
| `goals` | List of goal steps to complete | `[]` |
| `progress` | Task completion progress [0,1] | `0` |
| `_rewards` | Cumulative rewards earned | `0` |
| `assets_root` | Path to task asset files | `None` |

**Task Lifecycle Diagram**
```mermaid
stateDiagram-v2
    [*] --> "Initialized"
    "Initialized" --> "Reset": "reset(env)"
    "Reset" --> "Goals_Set": "goals populated"
    "Goals_Set" --> "Oracle_Act": "oracle(env)"
    "Oracle_Act" --> "Action_Execute": "primitive execution"
    "Action_Execute" --> "Reward_Calculate": "reward()"
    "Reward_Calculate" --> "Check_Done": "done()"
    "Check_Done" --> "Goals_Set": "not complete"
    "Check_Done" --> "Task_Complete": "all goals done"
    "Task_Complete" --> [*]
```

Sources: [ravens/tasks/task.py:39-77]()

## Oracle Demonstration System

The oracle system generates expert demonstrations for training learning agents. Ravens supports both discrete and continuous oracle variants.

### Discrete Oracle

The discrete oracle (`_discrete_oracle`) provides complete pick-and-place poses in a single action:

**Oracle Decision Process**
```mermaid
flowchart TD
    A["oracle(env)"] --> B{"continuous?"}
    B -->|false| C["_discrete_oracle(env)"]
    B -->|true| D["_continuous_oracle(env)"]
    
    C --> E["get_true_image(env)"]
    E --> F["Parse goals[0]"]
    F --> G["Match objects to targets"]
    G --> H["Select farthest unmatched object"]
    H --> I["Sample pick pixel from mask"]
    I --> J["Calculate pick_pose"]
    J --> K["Calculate place_pose"]
    K --> L["Return {pose0, pose1}"]
    
    D --> M["ContinuousOracle class"]
    M --> N["Uses base discrete oracle"]
    N --> O["Interpolates with planners"]
    O --> P["Returns incremental actions"]
```

The discrete oracle algorithm:
1. **Image Processing**: Obtains RGB-D heightmap and segmentation masks via `get_true_image()` 
2. **Goal Parsing**: Unpacks the current goal step: objects, match matrix, targets, parameters
3. **Object Matching**: Filters out already-matched objects using pose comparison
4. **Selection Strategy**: Prioritizes objects farthest from their nearest target
5. **Pick Pose**: Samples from object mask and converts pixel to 3D coordinates
6. **Place Pose**: Calculates target pose using coordinate transformations

### Continuous Oracle

The continuous oracle wraps the discrete oracle and converts single poses into trajectory sequences:

```python
class ContinuousOracle:
    def __init__(self, env, base_oracle_cls, ee, t_max=10.0, steps_per_seg=2, height=0.32):
        self._base_oracle = base_oracle_cls(env)
        planner_cls = planners.PickPlacePlanner if ee == Suction else planners.PushPlanner
        self._planner = planner_cls(steps_per_seg, t_max, height)
```

The continuous oracle maintains an action queue and returns incremental actions until the queue is empty, then queries the base oracle for the next pick-place sequence.

Sources: [ravens/tasks/task.py:83-106](), [ravens/tasks/task.py:107-205](), [ravens/tasks/task.py:415-462]()

## Goal and Reward System

### Goal Representation

Goals in Ravens are represented as tuples containing eight elements:

```python
# Goal structure: (objs, matches, targs, replace, rotations, metric, params, max_reward)
objs, matches, targs, replace, rotations, _, _, _ = self.goals[0]
```

| Element | Type | Description |
|---------|------|-------------|
| `objs` | List[Tuple] | Objects to manipulate: `(object_id, (symmetry, _))` |
| `matches` | np.ndarray | Binary matrix: `matches[i,j]` = 1 if obj `i` can go to target `j` |
| `targs` | List[Pose] | Target poses as `(position, quaternion)` tuples |
| `replace` | bool | Whether objects can be matched to multiple targets |
| `rotations` | bool | Whether rotational alignment is required |
| `metric` | str | Evaluation method: `'pose'` or `'zone'` |
| `params` | Any | Metric-specific parameters |
| `max_reward` | float | Maximum reward for completing this goal step |

### Reward Calculation

The reward system supports two primary evaluation metrics:

**Reward Calculation Flow**
```mermaid
flowchart TD
    A["reward()"] --> B{"goals empty?"}
    B -->|true| C["return 0.0"]
    B -->|false| D["Unpack goal step"]
    D --> E{"metric type?"}
    E -->|"pose"| F["Pose-based evaluation"]
    E -->|"zone"| G["Zone-based evaluation"]
    
    F --> H["For each object"]
    H --> I["Check pose match with targets"]
    I --> J["Add reward if within tolerance"]
    
    G --> K["Count object points in zones"]
    K --> L["Calculate coverage ratio"]
    
    J --> M["Calculate delta reward"]
    L --> M
    M --> N{"step complete?"}
    N -->|true| O["Pop completed goal"]
    N -->|false| P["Continue current goal"]
    O --> Q["Return reward, info"]
    P --> Q
```

#### Pose-based Rewards

For pose-based evaluation, rewards are calculated by checking if objects match target poses within tolerance:

```python
if metric == 'pose':
    step_reward = 0
    for i in range(len(objs)):
        object_id, (symmetry, _) = objs[i]
        pose = p.getBasePositionAndOrientation(object_id)
        targets_i = np.argwhere(matches[i, :]).reshape(-1)
        for j in targets_i:
            target_pose = targs[j]
            if self.is_match(pose, target_pose, symmetry):
                step_reward += max_reward / len(objs)
```

#### Zone-based Rewards

Zone-based evaluation measures the fraction of object points within specified spatial regions:

```python
elif metric == 'zone':
    zone_pts, total_pts = 0, 0
    obj_pts, zones = params
    for zone_pose, zone_size in zones:
        # Count points within zone boundaries
        step_reward = max_reward * (zone_pts / total_pts)
```

Sources: [ravens/tasks/task.py:211-277]()

## Task Completion and Evaluation

### Completion Detection

Tasks are considered complete when all goal steps are finished or near-maximum reward is achieved:

```python
def done(self):
    return (len(self.goals) == 0) or (self._rewards > 0.99)
```

### Pose Matching

The `is_match()` function determines if two poses are equivalent within tolerances, accounting for object symmetries:

```python
def is_match(self, pose0, pose1, symmetry):
    # Translational error
    diff_pos = np.float32(pose0[0][:2]) - np.float32(pose1[0][:2])
    dist_pos = np.linalg.norm(diff_pos)
    
    # Rotational error (with symmetry handling)
    diff_rot = 0
    if symmetry > 0:
        rot0 = np.array(utils.quatXYZW_to_eulerXYZ(pose0[1]))[2]
        rot1 = np.array(utils.quatXYZW_to_eulerXYZ(pose1[1]))[2]
        diff_rot = np.abs(rot0 - rot1) % symmetry
        if diff_rot > (symmetry / 2):
            diff_rot = symmetry - diff_rot
    
    return (dist_pos < self.pos_eps) and (diff_rot < self.rot_eps)
```

The function handles rotational symmetries by finding the minimum angular difference modulo the symmetry period.

Sources: [ravens/tasks/task.py:279-320]()

## Helper Functions and Utilities

### Environment Interaction

**Task Helper Functions**
```mermaid
classDiagram
    class Task {
        +get_true_image(env) : tuple
        +get_random_pose(env, obj_size) : tuple
        +fill_template(template, replace) : str
        +get_random_size(min_x, max_x, ...) : tuple
        +get_object_points(obj) : ndarray
        +color_random_brown(obj) : void
        +is_match(pose0, pose1, symmetry) : bool
    }
    
    Task --> "Oracle Camera" : oracle_cams
    Task --> "PyBullet" : p.*
    Task --> "Utils" : utils.*
```

### Key Helper Functions

- **`get_true_image()`**: Captures RGB-D heightmaps and segmentation masks using oracle cameras
- **`get_random_pose()`**: Generates collision-free object poses within workspace bounds  
- **`fill_template()`**: Processes URDF template files by replacing placeholder strings
- **`get_object_points()`**: Creates 3D point clouds for objects using mesh grid sampling
- **`color_random_brown()`**: Applies random brown coloring to objects for visual variation

### Workspace Configuration

The task defines a standardized workspace with specific boundaries and pixel resolution:

```python
self.pix_size = 0.003125  # 3.125mm per pixel
self.bounds = np.array([[0.25, 0.75], [-0.5, 0.5], [0, 0.3]])  # [x, y, z] bounds in meters
```

This creates a 50cm x 100cm x 30cm workspace positioned in front of the robot base.

Sources: [ravens/tasks/task.py:322-412]()

---

# Page: Motion Planning and Trajectories

# Motion Planning and Trajectories

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/planners.py](ravens/tasks/planners.py)
- [ravens/tasks/tasks_test.py](ravens/tasks/tasks_test.py)

</details>



This document covers the motion planning system in Ravens that converts discrete robot poses into smooth, executable trajectories using spline interpolation. The planners bridge the gap between high-level discrete action decisions from agents and the continuous control commands required by the robot simulation.

For information about the robot action primitives that execute these trajectories, see [Robot Actions and Control](#3). For details about the learning agents that generate discrete poses, see [Learning Agents](#4).

## Purpose and Architecture

The motion planning system transforms discrete waypoints into smooth, time-parameterized trajectories suitable for robot execution. Ravens uses spline-based interpolation to ensure smooth robot motion while maintaining precise control over critical waypoints like grasp poses.

```mermaid
graph TB
    subgraph "Agent Decision Layer"
        A[Agent] --> B["Discrete Poses<br/>(start, pick, place)"]
    end
    
    subgraph "Motion Planning Layer"
        B --> C[Planner]
        C --> D["Spline Interpolation<br/>Position + Rotation"]
        D --> E["Trajectory Points<br/>with Commands"]
    end
    
    subgraph "Execution Layer"
        E --> F["Robot Primitives<br/>(PickPlace, Push)"]
        F --> G["PyBullet Simulation"]
    end
    
    C --> H["PickPlacePlanner<br/>7 waypoints"]
    C --> I["PushPlanner<br/>5 waypoints"]
    
    style C fill:#e8f5e8
    style H fill:#e8f5e8
    style I fill:#e8f5e8
```

**Sources:** [ravens/tasks/planners.py:16-226]()

## Spline-Based Trajectory Generation

The core planning system uses scipy spline interpolation to generate smooth trajectories from discrete poses. The `Planner` base class provides the fundamental interpolation framework.

### Base Planner Architecture

```mermaid
classDiagram
    class Planner {
        +steps_per_seg: int
        +t_max: float
        +height: float
        +poses: list
        +times: ndarray
        +pos_spline: list
        +rot_spline: RotationSpline
        +_preprocess_poses()* 
        +_postprocess_poses()*
        +_interpolate_position()
        +_interpolate_rotation()
        +_fit()
        +__call__()
    }
    
    class PickPlacePlanner {
        +NUM_POSES: 7
        +_preprocess_poses()
        +_postprocess_poses()
    }
    
    class PushPlanner {
        +NUM_POSES: 5
        +_preprocess_poses()
        +_postprocess_poses()
    }
    
    Planner <|-- PickPlacePlanner
    Planner <|-- PushPlanner
```

**Sources:** [ravens/tasks/planners.py:27-95]()

### Interpolation Process

The trajectory generation follows a structured pipeline:

| Stage | Function | Purpose |
|-------|----------|---------|
| Preprocessing | `_preprocess_poses()` | Generate intermediate waypoints |
| Position Spline | `_interpolate_position()` | Linear interpolation for XYZ coordinates |
| Rotation Spline | `_interpolate_rotation()` | Smooth quaternion interpolation |
| Sampling | `_generate_interpolants()` | Generate trajectory points between waypoints |
| Postprocessing | `_postprocess_poses()` | Add action commands (suction, speed) |

The position interpolation uses `scipy.interpolate.interp1d` with linear interpolation, while rotation uses `scipy.spatial.transform.RotationSpline` for smooth quaternion trajectories.

**Sources:** [ravens/tasks/planners.py:52-94]()

## Pick-and-Place Planning

The `PickPlacePlanner` generates 7-waypoint trajectories for pick-and-place operations, incorporating vertical approach movements and suction control.

### Waypoint Generation

```mermaid
graph LR
    A["start_pose"] --> B["prepick_pose<br/>(+height)"]
    B --> C["pick_pose<br/>SUCTION ON"]
    C --> D["postpick_pose<br/>(+height)"]
    D --> E["preplace_pose<br/>(+height)"]
    E --> F["place_pose<br/>SUCTION OFF"]
    F --> G["postplace_pose<br/>(+height)"]
    
    style C fill:#ffe0e0
    style F fill:#ffe0e0
```

The planner automatically generates intermediate poses by applying height offsets to the pick and place positions:

```python
# Example of waypoint generation logic
prepick_to_pick = ((0, 0, self.height), (0, 0, 0, 1))
self.prepick_pose = utils.multiply(pick_pose, prepick_to_pick)
```

**Sources:** [ravens/tasks/planners.py:136-181]()

### Suction Command Integration

The `_postprocess_poses()` method injects suction commands at specific trajectory points:

- **Suction ON**: At `pick_pose` (waypoint 2)
- **Suction OFF**: At `place_pose` (waypoint 5)

**Sources:** [ravens/tasks/planners.py:170-181]()

## Push Planning

The `PushPlanner` creates 5-waypoint trajectories for pushing operations, automatically aligning the spatula tool with the push direction.

### Push Trajectory Structure

```mermaid
graph LR
    A["start_pose"] --> B["over_start<br/>(+height)"]
    B --> C["push_start<br/>SLOW SPEED"]
    C --> D["push_end<br/>SLOW SPEED"]
    D --> E["over_end<br/>(+height)"]
    
    style C fill:#e0e0ff
    style D fill:#e0e0ff
```

### Automatic Tool Alignment

The planner calculates the push direction vector and aligns the spatula orientation:

```python
# Direction calculation and tool alignment
vec = np.float32(pos1) - np.float32(pos0)
theta = np.arctan2(vec[1], vec[0])
rot = utils.eulerXYZ_to_quatXYZW((0, 0, theta))
```

Speed control commands are injected during the contact phase (waypoints 2-3) to ensure controlled pushing motion.

**Sources:** [ravens/tasks/planners.py:184-225]()

## Integration with Continuous Environments

The planners are specifically designed for continuous control environments where smooth trajectories are essential. The system supports both discrete and continuous task variants.

```mermaid
sequenceDiagram
    participant Agent as "Learning Agent"
    participant Oracle as "Oracle Agent" 
    participant Planner as "Motion Planner"
    participant Primitive as "Robot Primitive"
    participant Env as "Environment"
    
    Agent->>Oracle: "Request action"
    Oracle->>Oracle: "Generate discrete poses"
    Oracle->>Planner: "plan(start, pick, place)"
    Planner->>Planner: "Generate 7 waypoints"
    Planner->>Planner: "Spline interpolation"
    Planner->>Oracle: "Trajectory with commands"
    Oracle->>Agent: "Return trajectory"
    Agent->>Env: "Execute trajectory"
    Env->>Primitive: "Process move commands"
    Primitive->>Env: "Robot motion complete"
```

The continuous task variants in the test suite demonstrate this integration, with tasks like `AssemblingKits(continuous=True)` using the planner system for smooth execution.

**Sources:** [ravens/tasks/tasks_test.py:101-150]()

## Visualization and Debugging

The `Planner` base class includes plotting functionality for trajectory analysis:

- `plot_xyz()`: Visualizes position trajectories for each coordinate
- `plot_quat()`: Shows rotation trajectories and angular rates

These tools help debug trajectory smoothness and verify waypoint interpolation correctness.

**Sources:** [ravens/tasks/planners.py:100-133]()

---

# Page: Robot Actions and Control

# Robot Actions and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/environments/environment_test.py](ravens/environments/environment_test.py)
- [ravens/tasks/block_insertion.py](ravens/tasks/block_insertion.py)
- [ravens/tasks/grippers.py](ravens/tasks/grippers.py)
- [ravens/tasks/primitives.py](ravens/tasks/primitives.py)

</details>



This document covers the low-level robot control system in Ravens, focusing on action primitives and end-effector control. It explains how high-level manipulation commands are translated into specific robot movements and gripper operations. For detailed information about motion planning and trajectory generation, see [Motion Planning and Trajectories](#2.3). For task-level orchestration of these actions, see [Task Framework](#2.2).

## System Architecture Overview

The Ravens robot control system consists of two main components: **action primitives** that define manipulation behaviors, and **end-effectors** (grippers) that provide physical interaction capabilities. The system supports both discrete actions (complete pick-and-place sequences) and continuous actions (incremental control steps).

### Action Primitive and Gripper Integration

```mermaid
graph TB
    subgraph "Action Primitives"
        PP["PickPlace<br/>Discrete Complete Sequence"]
        PUSH["push()<br/>Discrete Push Motion"]
        PPC["PickPlaceContinuous<br/>Incremental Control"]
        PUSHC["PushContinuous<br/>Variable Speed Control"]
    end
    
    subgraph "End Effectors"
        SUCTION["Suction<br/>Gripper for Picking"]
        SPATULA["Spatula<br/>Tool for Pushing"]
        BASE["Gripper<br/>Base Class"]
    end
    
    subgraph "Robot Interface"
        MOVEJ["movej()<br/>Joint Movement"]
        MOVEP["movep()<br/>Pose Movement"]
        EE["ee<br/>End Effector Instance"]
    end
    
    subgraph "PyBullet Physics"
        ROBOT["Robot Body"]
        CONSTRAINTS["Constraint System"]
        CONTACTS["Contact Detection"]
    end
    
    PP --> SUCTION
    PUSH --> SPATULA
    PPC --> SUCTION
    PUSHC --> SPATULA
    
    BASE <|-- SUCTION
    BASE <|-- SPATULA
    
    PP --> MOVEJ
    PP --> MOVEP
    PP --> EE
    
    SUCTION --> CONSTRAINTS
    SUCTION --> CONTACTS
    SPATULA --> ROBOT
    
    MOVEJ --> ROBOT
    MOVEP --> ROBOT
    EE --> BASE
```

**Sources:** [ravens/tasks/primitives.py:22-170](), [ravens/tasks/grippers.py:30-256]()

## Action Primitive Types

Ravens implements two paradigms for robot control: discrete actions that execute complete manipulation sequences, and continuous actions that provide incremental control.

### Discrete vs Continuous Control Flow

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant Env as "Environment"
    participant Primitive as "Action Primitive"
    participant EE as "End Effector"
    participant Robot as "Robot"
    
    Note over Agent,Robot: Discrete Action Flow
    Agent->>Env: "step(action)"
    Env->>Primitive: "PickPlace(pose0, pose1)"
    Primitive->>Robot: "movep(prepick_pose)"
    Primitive->>EE: "detect_contact()"
    Primitive->>EE: "activate()"
    Primitive->>EE: "check_grasp()"
    Primitive->>Robot: "movep(place_pose)"
    Primitive->>EE: "release()"
    Primitive->>Env: "timeout status"
    
    Note over Agent,Robot: Continuous Action Flow  
    Agent->>Env: "step(move_cmd)"
    Env->>Primitive: "PickPlaceContinuous(action)"
    Primitive->>Robot: "movep(action['move_cmd'])"
    alt Suction Command
        Primitive->>EE: "activate() or release()"
    end
    Primitive->>Env: "timeout status"
```

**Sources:** [ravens/tasks/primitives.py:28-86](), [ravens/tasks/primitives.py:141-152]()

## Discrete Action Primitives

Discrete primitives execute complete manipulation sequences in a single call. The `PickPlace` class implements a full pick-and-place operation with predefined waypoints and contact detection.

| Primitive | Purpose | Key Features |
|----------|---------|--------------|
| `PickPlace` | Complete pick-and-place sequence | Contact detection, grasp verification, timeout handling |
| `push()` | Linear pushing motion | Spatula alignment, trajectory segmentation |

The `PickPlace` primitive follows a structured sequence:
1. Move to pre-pick position above target
2. Descend until contact detection
3. Activate gripper and verify grasp
4. Move to pre-place position 
5. Descend to place position
6. Release object and retreat

**Sources:** [ravens/tasks/primitives.py:22-86](), [ravens/tasks/primitives.py:89-128]()

## Continuous Action Primitives

Continuous primitives provide incremental control, allowing agents to build complex behaviors through sequences of small actions. These primitives maintain internal state to track operation progress.

The `PickPlaceContinuous` class uses a suction state bit (`s_bit`) to track whether the gripper is currently grasping an object, toggling between activate and release operations based on suction commands.

```mermaid
stateDiagram-v2
    [*] --> Ready
    Ready --> Moving : move_cmd
    Moving --> Ready : movement complete
    Ready --> Activating : suction_cmd & s_bit=0
    Ready --> Releasing : suction_cmd & s_bit=1
    Activating --> Ready : gripper activated
    Releasing --> Ready : gripper released
    
    note right of Activating : s_bit = 1
    note right of Releasing : s_bit = 0
```

**Sources:** [ravens/tasks/primitives.py:131-169]()

## End-Effector Control System

The gripper system provides the physical interface between robot actions and manipulated objects. The base `Gripper` class defines the interface, with specialized implementations for different manipulation modes.

### Gripper Class Hierarchy

```mermaid
classDiagram
    class Gripper {
        +assets_root: str
        +activated: bool
        +step()
        +activate(objects)
        +release()
    }
    
    class Suction {
        +body: int
        +obj_ids: dict
        +contact_constraint: int
        +def_grip_anchors: list
        +activate()
        +release()
        +detect_contact()
        +check_grasp()
    }
    
    class Spatula {
        +__init__(robot, ee, obj_ids)
    }
    
    Gripper <|-- Suction
    Gripper <|-- Spatula
    
    note for Suction : "Handles both rigid and<br/>deformable objects"
    note for Spatula : "Attached via fixed<br/>constraint to robot"
```

**Sources:** [ravens/tasks/grippers.py:30-47](), [ravens/tasks/grippers.py:49-69](), [ravens/tasks/grippers.py:71-256]()

## Suction Gripper Implementation

The `Suction` class implements physics-based grasping using PyBullet constraints. It creates a fixed constraint between the gripper body and contacted objects, simulating suction attachment.

The gripper uses contact point detection to identify graspable objects and creates constraints only with objects in the `obj_ids['rigid']` list. The constraint system allows realistic pick-and-place operations with proper physics simulation.

**Key Methods:**
- `activate()`: Detects contact and creates constraint with rigid objects
- `release()`: Removes active constraints and resets state
- `detect_contact()`: Checks for contact with any rigid body
- `check_grasp()`: Verifies successful grasp by checking constraint existence

**Sources:** [ravens/tasks/grippers.py:158-191](), [ravens/tasks/grippers.py:192-224](), [ravens/tasks/grippers.py:225-247](), [ravens/tasks/grippers.py:249-256]()

## Integration with Environment System

The action primitives integrate with the environment through standardized function interfaces. Each primitive receives `movej`, `movep`, and `ee` parameters that provide access to robot joint control, pose control, and end-effector operations respectively.

This design allows primitives to work across different environment implementations while maintaining consistent control interfaces. The environment handles the translation from high-level primitive commands to low-level PyBullet physics operations.

**Sources:** [ravens/tasks/primitives.py:28-40](), [ravens/environments/environment_test.py:28-58]()

---

# Page: Action Primitives

# Action Primitives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/environments/environment_test.py](ravens/environments/environment_test.py)
- [ravens/tasks/block_insertion.py](ravens/tasks/block_insertion.py)
- [ravens/tasks/primitives.py](ravens/tasks/primitives.py)

</details>



## Purpose and Scope

This document covers the action primitives system in Ravens, which provides the fundamental robot motion building blocks for manipulation tasks. Action primitives are the lowest-level robot control interface that convert high-level commands into actual robot movements through the PyBullet simulation environment.

The primitives system includes both discrete and continuous variants for different control paradigms. For information about end effectors and grippers that work with these primitives, see [End Effectors and Grippers](#3.2). For higher-level motion planning and trajectory generation, see [Motion Planning and Trajectories](#2.3).

## Primitive Architecture Overview

Ravens implements two categories of action primitives that serve different control paradigms:

```mermaid
graph TB
    subgraph "Action Primitives"
        subgraph "Discrete Primitives"
            PP["PickPlace"]
            PUSH["push()"]
        end
        
        subgraph "Continuous Primitives" 
            PPC["PickPlaceContinuous"]
            PC["PushContinuous"]
        end
    end
    
    subgraph "Environment Interface"
        MOVEJ["movej()"]
        MOVEP["movep()"]
        EE["End Effector"]
    end
    
    subgraph "Action Types"
        DISCRETE["Discrete Actions<br/>(pose0, pose1)"]
        CONTINUOUS["Continuous Actions<br/>(move_cmd, control_cmd)"]
    end
    
    DISCRETE --> PP
    DISCRETE --> PUSH
    CONTINUOUS --> PPC
    CONTINUOUS --> PC
    
    PP --> MOVEJ
    PP --> MOVEP
    PP --> EE
    
    PUSH --> MOVEJ
    PUSH --> MOVEP
    PUSH --> EE
    
    PPC --> MOVEP
    PPC --> EE
    
    PC --> MOVEP
```

**Sources:** [ravens/tasks/primitives.py:1-170]()

## Discrete Primitives

Discrete primitives execute complete manipulation sequences from start to finish in a single call. They take two SE(3) poses as input and handle all intermediate waypoints internally.

### PickPlace Class

The `PickPlace` class implements a complete pick-and-place manipulation sequence with contact detection and grasp verification:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `height` | 0.32 | Lift height above objects during motion |
| `speed` | 0.01 | Movement speed for delicate operations |

```mermaid
sequenceDiagram
    participant Agent as "Agent"
    participant PP as "PickPlace"
    participant Env as "Environment"
    participant EE as "End Effector"
    
    Agent->>PP: "__call__(movej, movep, ee, pose0, pose1)"
    
    Note over PP: "Picking Phase"
    PP->>Env: "movep(prepick_pose)"
    
    loop "Contact Detection"
        PP->>EE: "detect_contact()"
        EE-->>PP: "False"
        PP->>Env: "movep(approach_pose)"
    end
    
    PP->>EE: "activate()"
    PP->>Env: "movep(postpick_pose)"
    PP->>EE: "check_grasp()"
    
    alt "Pick Successful"
        Note over PP: "Placing Phase"
        PP->>Env: "movep(preplace_pose)"
        
        loop "Contact Detection"
            PP->>EE: "detect_contact()"
            PP->>Env: "movep(approach_pose)"
        end
        
        PP->>EE: "release()"
        PP->>Env: "movep(postplace_pose)"
    else "Pick Failed"
        PP->>EE: "release()"
        PP->>Env: "movep(prepick_pose)"
    end
    
    PP-->>Agent: "timeout"
```

The execution involves calculating intermediate poses relative to the target poses:

- **Prepick pose**: 0.32m above pick location
- **Postpick pose**: `height` parameter above pick location  
- **Preplace pose**: `height` parameter above place location
- **Postplace pose**: 0.32m above place location

**Sources:** [ravens/tasks/primitives.py:22-86]()

### push Function

The `push` function implements pushing motions using a spatula end effector:

```mermaid
graph LR
    subgraph "Push Execution Flow"
        START["pose0<br/>(start position)"] 
        CALC["Calculate push vector<br/>and alignment"]
        OVER0["Move to over0<br/>(0.31m height)"]
        DOWN["Move to pos0<br/>(0.005m height)"]
        PUSH["Execute push motion<br/>(incremental steps)"]
        UP["Move to over1<br/>(0.31m height)"]
        END["pose1<br/>(end position)"]
    end
    
    START --> CALC
    CALC --> OVER0
    OVER0 --> DOWN
    DOWN --> PUSH
    PUSH --> UP
    UP --> END
```

Key characteristics of the push primitive:
- Adjusts start/end positions to account for spatula geometry
- Aligns spatula orientation with push direction using `theta = arctan2(vec[1], vec[0])`
- Executes push in incremental 0.01m steps at 0.003 speed
- Operates at fixed height of 0.005m above surface

**Sources:** [ravens/tasks/primitives.py:89-128]()

## Continuous Primitives

Continuous primitives enable incremental control where each call executes a single motion step. They maintain internal state between calls and accept action dictionaries instead of complete pose sequences.

### PickPlaceContinuous Class

The `PickPlaceContinuous` class provides fine-grained control over pick-and-place operations:

| Method | Purpose |
|--------|---------|
| `reset()` | Initializes suction state (`s_bit = 0`) |
| `__call__()` | Executes single motion step |

Action dictionary format:
```python
action = {
    'move_cmd': pose,        # Target SE(3) pose
    'suction_cmd': boolean   # Toggle suction on/off
}
```

The suction state tracking (`s_bit`) ensures proper toggle behavior - each `suction_cmd=True` alternates between activating and releasing the end effector.

**Sources:** [ravens/tasks/primitives.py:131-153]()

### PushContinuous Class

The `PushContinuous` class enables variable-speed pushing with real-time control:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `fast_speed` | 0.01 | Normal movement speed |
| `slow_speed` | 0.003 | Precise movement speed |

Action dictionary format:
```python
action = {
    'move_cmd': pose,        # Target SE(3) pose  
    'slowdown_cmd': boolean  # Use slow speed if True
}
```

**Sources:** [ravens/tasks/primitives.py:155-169]()

## Primitive Interface Contract

All primitives follow a consistent interface pattern for integration with the environment system:

```mermaid
classDiagram
    class Primitive {
        +__call__(movej, movep, ee, ...)
        +returns boolean timeout
    }
    
    class PickPlace {
        +height: float
        +speed: float
        +__call__(movej, movep, ee, pose0, pose1)
    }
    
    class PickPlaceContinuous {
        +speed: float
        +s_bit: int
        +reset()
        +__call__(movej, movep, ee, action)
    }
    
    class PushContinuous {
        +fast_speed: float  
        +slow_speed: float
        +reset()
        +__call__(movej, movep, ee, action)
    }
    
    Primitive <|-- PickPlace
    Primitive <|-- PickPlaceContinuous  
    Primitive <|-- PushContinuous
    
    note for Primitive "Common Parameters:\nmovej: Joint movement function\nmovep: Pose movement function\nee: End effector instance"
```

### Environment Integration

Primitives receive three key functions from the environment:

| Function | Purpose | Usage |
|----------|---------|-------|
| `movej` | Joint space movement | Generally unused by current primitives |
| `movep` | Cartesian pose movement | Primary movement interface |
| `ee` | End effector control | Activation, release, contact detection |

The `movep` function accepts optional speed parameters for controlling movement velocity during delicate operations.

**Sources:** [ravens/tasks/primitives.py:28-40](), [ravens/environments/environment_test.py:28-58]()

## Usage in Task System

Tasks utilize primitives through their oracle agents, which select appropriate primitives based on the manipulation requirements:

```mermaid
graph TB
    subgraph "Task Layer"
        TASK["Task.reset()"]
        ORACLE["Task.oracle()"]
    end
    
    subgraph "Agent Layer"  
        AGENT["Oracle Agent"]
        ACTION["Generate Action"]
    end
    
    subgraph "Primitive Layer"
        PP["PickPlace"]
        PUSH["push()"]
        PPC["PickPlaceContinuous"]
        PC["PushContinuous"]
    end
    
    subgraph "Environment Layer"
        ENV["Environment.step()"]
        MOVEP["movep()"]
        EE["End Effector"]
    end
    
    TASK --> ORACLE
    ORACLE --> AGENT
    AGENT --> ACTION
    
    ACTION --> PP
    ACTION --> PUSH  
    ACTION --> PPC
    ACTION --> PC
    
    PP --> ENV
    PUSH --> ENV
    PPC --> ENV
    PC --> ENV
    
    ENV --> MOVEP
    ENV --> EE
```

**Sources:** [ravens/tasks/block_insertion.py:25-55](), [ravens/environments/environment_test.py:44-58]()

---

# Page: End Effectors and Grippers

# End Effectors and Grippers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/grippers.py](ravens/tasks/grippers.py)

</details>



This document covers the end effector and gripper implementations in Ravens, focusing on the physical robot tools used for manipulation tasks. These grippers are responsible for interacting with objects in the simulation environment through pushing and grasping operations.

For information about the higher-level robot action primitives that use these grippers, see [Action Primitives](#3.1). For details on the overall robot control architecture, see [Robot Actions and Control](#3).

## Gripper Architecture

Ravens implements a modular gripper system with a base `Gripper` class and specialized implementations for different manipulation strategies. The system is designed to work with PyBullet's physics simulation and constraint system.

```mermaid
classDiagram
    class Gripper {
        +assets_root: str
        +activated: bool
        +__init__(assets_root)
        +step()
        +activate(objects)
        +release()
    }
    
    class Spatula {
        +__init__(assets_root, robot, ee, obj_ids)
    }
    
    class Suction {
        +body: int
        +obj_ids: dict
        +contact_constraint: int
        +def_grip_anchors: list
        +def_grip_item: object
        +__init__(assets_root, robot, ee, obj_ids)
        +activate()
        +release()
        +detect_contact()
        +check_grasp()
    }
    
    Gripper <|-- Spatula
    Gripper <|-- Suction
```

**Gripper Class Hierarchy**

Sources: [ravens/tasks/grippers.py:30-47]()

## Spatula Gripper

The `Spatula` class implements a simple pushing tool designed for non-grasping manipulation tasks. It creates a rigid spatula tool that is fixed to the robot's end effector.

```mermaid
graph TD
    A["Robot End Effector"] --> B["Fixed Constraint"]
    B --> C["Spatula Base URDF"]
    C --> D["Pushing Operations"]
    
    E["SPATULA_BASE_URDF"] --> F["ur5/spatula/spatula-base.urdf"]
```

**Spatula Integration and Usage**

The spatula is loaded from a URDF file and attached to the robot using PyBullet's constraint system:

- **URDF Model**: `ur5/spatula/spatula-base.urdf`
- **Attachment**: Fixed joint constraint to end effector
- **Purpose**: Designed for pushing objects rather than grasping

Key implementation details:
- Creates a fixed constraint between robot end effector and spatula base
- Uses predefined pose positioning: `((0.487, 0.109, 0.438), p.getQuaternionFromEuler((np.pi, 0, 0)))`
- No activation or release mechanics - purely passive tool

Sources: [ravens/tasks/grippers.py:49-69]()

## Suction Gripper

The `Suction` class implements a sophisticated vacuum-based gripper capable of picking up both rigid and deformable objects. It features contact detection, constraint-based grasping, and automatic release mechanisms.

```mermaid
stateDiagram-v2
    [*] --> Inactive
    Inactive --> ContactDetected: getContactPoints()
    ContactDetected --> Activated: activate()
    Activated --> Gripping: createConstraint()
    Gripping --> Released: release()
    Released --> Inactive: removeConstraint()
    
    Gripping --> RigidGrasp: contact_constraint
    Gripping --> DeformableGrasp: def_grip_anchors
```

**Suction Gripper State Machine**

### Physical Structure

The suction gripper consists of two URDF components:
- **Base**: Visual-only model (`ur5/suction/suction-base.urdf`)
- **Head**: Collision and contact detection model (`ur5/suction/suction-head.urdf`)

The gripper head (`self.body`) is the primary contact detection component and is positioned with compliance through a constrained connection to the robot.

### Object Interaction Mechanisms

#### Rigid Object Handling
For rigid objects, the suction gripper uses PyBullet's constraint system:

1. **Contact Detection**: Uses `p.getContactPoints(bodyA=self.body, linkIndexA=0)`
2. **Constraint Creation**: Creates fixed joint between gripper and contacted object
3. **Transform Calculation**: Computes relative pose using `p.invertTransform()` and `p.multiplyTransforms()`

#### Deformable Object Handling
The gripper includes specialized logic for soft bodies (cloth, bags):

- **Distance Threshold**: `def_threshold = 0.030` for proximity detection
- **Anchor System**: Uses `def_grip_anchors` list to track constraint IDs
- **Vertex Tracking**: Monitors cloth mesh vertices for release conditions

### Key Methods

| Method | Purpose | Implementation |
|--------|---------|----------------|
| `activate()` | Initiate suction grasp | Creates constraint between gripper and contacted object |
| `release()` | Release grasped object | Removes constraints and resets state variables |
| `detect_contact()` | Check for contact | Returns boolean based on contact point detection |
| `check_grasp()` | Verify grasp success | Confirms constraint exists and object is attached |

Sources: [ravens/tasks/grippers.py:71-256]()

## Integration with Robot System

Both grippers integrate with the robot system through PyBullet's constraint mechanisms and share common integration patterns:

```mermaid
graph LR
    subgraph "Robot System"
        A["Robot Body"] --> B["End Effector Link"]
    end
    
    subgraph "Gripper Attachment"
        B --> C["createConstraint()"]
        C --> D["JOINT_FIXED"]
    end
    
    subgraph "Gripper Models"
        D --> E["Spatula URDF"]
        D --> F["Suction Base URDF"]
        F --> G["Suction Head URDF"]
    end
    
    subgraph "Object Interaction"
        E --> H["Push Operations"]
        G --> I["Contact Detection"]
        I --> J["Suction Constraints"]
    end
```

**Gripper-Robot Integration Architecture**

### Common Integration Parameters

Both gripper types use similar attachment parameters:
- **Parent**: Robot body ID
- **Parent Link**: End effector link index
- **Joint Type**: `p.JOINT_FIXED`
- **Position Offset**: Standardized mounting positions

### Asset Management

Grippers rely on URDF files located in the assets directory structure:
- `SPATULA_BASE_URDF = 'ur5/spatula/spatula-base.urdf'`
- `SUCTION_BASE_URDF = 'ur5/suction/suction-base.urdf'`
- `SUCTION_HEAD_URDF = 'ur5/suction/suction-head.urdf'`

The `assets_root` parameter provides the base path for locating these model files during gripper initialization.

Sources: [ravens/tasks/grippers.py:25-27](), [ravens/tasks/grippers.py:52-68](), [ravens/tasks/grippers.py:101-129]()

---

# Page: Learning Agents

# Learning Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/agents/__init__.py](ravens/agents/__init__.py)
- [ravens/agents/dummy.py](ravens/agents/dummy.py)

</details>



This document covers the learning agents system in Ravens, which provides the intelligence layer that learns to perform manipulation tasks through various machine learning approaches. Learning agents consume demonstration data and learn policies that can execute manipulation primitives to solve tasks.

For information about the motion primitives that agents control, see [Action Primitives](#3.1). For details about the training pipeline that uses these agents, see [Data Pipeline and Training](#6).

## Agent System Overview

Learning agents in Ravens serve as the central intelligence component that bridges high-level task goals with low-level robot control. They learn manipulation policies from expert demonstrations and output parameterized primitive actions during task execution.

```mermaid
graph TB
    subgraph "Agent Learning Pipeline"
        Dataset[Dataset] --> Agent[Learning Agent]
        Agent --> Models[Neural Network Models]
        Models --> Policy[Learned Policy]
    end
    
    subgraph "Agent Execution"
        Obs[Observations] --> Policy
        Policy --> Action[Primitive Action]
        Action --> Env[Environment]
        Env --> Reward[Reward/Feedback]
    end
    
    subgraph "Agent Components"
        CameraConfig["camera_config"]
        ModelDir["models_dir"]
        Training["train()"]
        Acting["act()"]
        LoadSave["load()/save()"]
    end
    
    Agent --> CameraConfig
    Agent --> ModelDir
    Agent --> Training
    Agent --> Acting
    Agent --> LoadSave
    
    Training --> Models
    Acting --> Action
```

Sources: [ravens/agents/__init__.py:16-44](), [ravens/agents/dummy.py:28-149]()

All agents in Ravens follow a common interface pattern defined by the `DummyAgent` template. This interface ensures consistent integration with the training and evaluation pipeline while allowing different learning algorithms to be implemented as drop-in replacements.

## Agent Interface

The Ravens agent interface defines the core methods and attributes that all learning agents must implement. The `DummyAgent` class serves as the reference implementation and template for creating new agents.

### Core Agent Structure

| Method/Attribute | Purpose | Required |
|------------------|---------|----------|
| `__init__(name, task)` | Initialize agent with name and task type | Yes |
| `train(dataset, num_iter, writer, validation_dataset)` | Train agent on demonstration dataset | Yes |
| `act(obs, info)` | Generate action from current observations | Yes |
| `load(num_iter)` | Load pre-trained model weights | Yes |
| `save()` | Save current model weights | Yes |
| `camera_config` | Camera configuration for observations | Yes |
| `models_dir` | Directory for saving/loading models | Yes |

```mermaid
sequenceDiagram
    participant Train as "Training Script"
    participant Agent as "Learning Agent"
    participant Dataset as "Dataset"
    participant Env as "Environment"
    
    Train->>Agent: Initialize agent
    Agent->>Agent: Setup camera_config, models_dir
    
    loop Training Loop
        Train->>Agent: train(dataset, num_iter)
        Agent->>Dataset: random_sample()
        Dataset->>Agent: obs, act, info
        Agent->>Agent: Compute loss, update models
        Agent->>Agent: save()
    end
    
    loop Evaluation Loop
        Env->>Agent: act(obs, info)
        Agent->>Agent: Process observations
        Agent->>Env: Return action dict
    end
```

Sources: [ravens/agents/dummy.py:28-149]()

### Action Format

All agents return actions in a standardized dictionary format:

```python
act = {
    'camera_config': self.camera_config,  # Camera configuration used
    'primitive': 'pick_place',            # Primitive type ('pick_place', 'push', 'sweep')
    'params': {                           # Primitive-specific parameters
        'pose0': (position, rotation),    # Start pose
        'pose1': (position, rotation)     # End pose (for pick_place)
    }
}
```

The `primitive` field determines which motion primitive will be executed, while `params` contains the pose parameters that parameterize the primitive's execution.

Sources: [ravens/agents/dummy.py:73-100]()

## Available Agent Types

Ravens provides several categories of learning agents, each implementing different approaches to manipulation learning. These agents are registered in a centralized `names` dictionary for dynamic selection.

### Agent Categories

```mermaid
graph TB
    subgraph "Vision-Based Agents"
        TransporterAgent["OriginalTransporterAgent<br/>Attention-based manipulation"]
        Transporter6d["Transporter6dAgent<br/>6DOF pose prediction"]
        ConvMLP["PickPlaceConvMlpAgent<br/>CNN + MLP regression"]
        Form2Fit["Form2FitAgent<br/>Shape matching approach"]
    end
    
    subgraph "State-Based Agents"
        GtState["GtStateAgent<br/>Ground truth state input"]
        GtState6D["GtState6DAgent<br/>6DOF ground truth poses"]
        GtState2Step["GtState2StepAgent<br/>Multi-step planning"]
    end
    
    subgraph "Specialized Variants"
        NoTransport["NoTransportTransporterAgent<br/>Pick-only variant"]
        PerPixel["PerPixelLossTransporterAgent<br/>Dense loss computation"]
        GoalTransporter["GoalTransporterAgent<br/>Goal-conditioned"]
    end
    
    subgraph "Development Tools"
        Dummy["DummyAgent<br/>Template and testing"]
    end
```

Sources: [ravens/agents/__init__.py:18-44]()

### Agent Selection System

The Ravens framework uses a registration system that maps string identifiers to agent classes, enabling dynamic agent selection from configuration files or command-line arguments.

| Agent Key | Class | Approach |
|-----------|-------|----------|
| `'dummy'` | `DummyAgent` | Template/testing agent |
| `'transporter'` | `OriginalTransporterAgent` | Attention-based vision |
| `'transporter_6d'` | `Transporter6dAgent` | 6DOF Transporter |
| `'conv_mlp'` | `PickPlaceConvMlpAgent` | CNN + MLP regression |
| `'form2fit'` | `Form2FitAgent` | Shape matching |
| `'gt_state'` | `GtStateAgent` | Ground truth state |
| `'gt_state_6d'` | `GtState6DAgent` | 6DOF ground truth |

```mermaid
flowchart LR
    Config["Agent Config<br/>'transporter'"] --> Names["names dict<br/>ravens/agents/__init__.py"]
    Names --> Class["OriginalTransporterAgent<br/>Class Object"]
    Class --> Instance["Agent Instance<br/>Initialized with task"]
    Instance --> Training["Training Pipeline<br/>ravens/train.py"]
```

Sources: [ravens/agents/__init__.py:32-44]()

## Common Agent Features

### Observation Processing

All agents inherit common observation processing capabilities from the base interface, including heightmap reconstruction from RGB-D images and image preprocessing.

The `get_heightmap()` method converts multi-view RGB-D observations into top-down orthographic heightmaps:

- Fuses multiple camera views using pixel-wise averaging
- Applies workspace bounds filtering
- Generates both color and depth heightmaps for policy input

The `preprocess()` method normalizes images using dataset statistics:

- Subtracts mean and divides by standard deviation
- Handles RGB and depth channels separately
- Ensures consistent input distribution for neural networks

Sources: [ravens/agents/dummy.py:123-149]()

### Model Management

Agents implement standardized model persistence through the `load()` and `save()` methods:

- Models are saved to agent-specific directories under `checkpoints/agent_name/`
- The `total_iter` counter tracks training progress across save/load cycles
- Checkpoint management enables resuming training from arbitrary iterations

Sources: [ravens/agents/dummy.py:44-46](), [ravens/agents/dummy.py:106-122]()

This agent system provides a flexible foundation for implementing various manipulation learning approaches while maintaining consistency with the Ravens training and evaluation pipeline.

---

# Page: Agent Architecture

# Agent Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/agents/dummy.py](ravens/agents/dummy.py)

</details>



## Purpose and Scope

This document explains the common agent interface and basic agent functionality in the Ravens framework. All learning agents in Ravens implement a standardized interface that defines how they interact with environments, process observations, and generate actions. This page focuses on the core agent architecture using the `DummyAgent` class as a reference implementation.

For information about specific vision-based learning algorithms, see [Vision-Based Agents](#4.2). For ground-truth state agents, see [State-Based Agents](#4.3).

## Agent Interface Overview

All Ravens agents implement a common interface that standardizes the interaction between learning algorithms and the simulation environment. The agent interface defines four core methods and establishes conventions for observation processing and action generation.

### Core Agent Interface

```mermaid
classDiagram
    class Agent {
        +String name
        +String task
        +int total_iter
        +dict camera_config
        +np.ndarray bounds
        +float pixel_size
        +String models_dir
        +train(dataset, num_iter, writer, validation_dataset)
        +act(obs, info) dict
        +load(num_iter)
        +save()
        +get_heightmap(obs, configs) tuple
        +preprocess(image) np.ndarray
    }
    
    class DummyAgent {
        +train(dataset, num_iter, writer, validation_dataset)
        +act(obs, info) dict
        +load(num_iter)
        +save()
    }
    
    Agent <|-- DummyAgent
```

**Sources:** [ravens/agents/dummy.py:28-149]()

### Agent Lifecycle

```mermaid
sequenceDiagram
    participant "Training Script" as Script
    participant "Agent" as Agent
    participant "Dataset" as Dataset
    participant "Environment" as Env
    
    Note over Script,Env: Training Phase
    Script->>Agent: __init__(name, task)
    Script->>Agent: train(dataset, num_iter, writer, validation_dataset)
    loop "Training Iterations"
        Agent->>Dataset: random_sample()
        Dataset->>Agent: obs, act, reward
        Agent->>Agent: compute_loss()
        Agent->>Agent: update_model()
    end
    Agent->>Agent: save()
    
    Note over Script,Env: Inference Phase
    Script->>Agent: load(num_iter)
    Script->>Env: reset()
    loop "Episode Steps"
        Env->>Agent: act(obs, info)
        Agent->>Agent: get_heightmap(obs, camera_config)
        Agent->>Agent: process_observations()
        Agent->>Env: action_dict
        Env->>Env: step(action)
    end
```

**Sources:** [ravens/agents/dummy.py:48-67](), [ravens/agents/dummy.py:69-100]()

## Core Agent Methods

### Training Method

The `train()` method implements the learning algorithm's training loop. It receives a dataset of demonstrations and iterates through training examples to update the agent's model.

```python
def train(self, dataset, num_iter, writer, validation_dataset):
    """Train on dataset for a specific number of iterations."""
```

Key responsibilities:
- Sample training data from the dataset
- Process observations using `get_heightmap()`
- Compute training loss
- Update model parameters
- Track training iterations via `self.total_iter`
- Save model checkpoints via `save()`

**Sources:** [ravens/agents/dummy.py:48-67]()

### Action Method

The `act()` method performs inference to select actions given current observations. This is the primary interface between agents and environments during both training and evaluation.

```python
def act(self, obs, info):
    """Run inference and return best action given visual observations."""
```

The method returns an action dictionary with the following structure:
- `camera_config`: Camera configuration for observation processing
- `primitive`: Selected motion primitive (`'pick_place'`, `'sweep'`, `'push'`)
- `params`: Dictionary containing pose parameters for the primitive

**Sources:** [ravens/agents/dummy.py:69-100]()

### Model Persistence

Agents implement `load()` and `save()` methods for model checkpoint management:

```python
def load(self, num_iter):
    """Load something."""
    
def save(self):
    """Save models."""
```

The `models_dir` attribute specifies the checkpoint directory path, typically `checkpoints/{agent_name}`.

**Sources:** [ravens/agents/dummy.py:106-121](), [ravens/agents/dummy.py:44-46]()

## Observation Processing

### Camera Configuration

Agents use standardized camera configurations for consistent observation processing. The default configuration matches the RealSense D415 camera used in the Transporter agent.

```python
self.camera_config = cameras.RealSenseD415.CONFIG
```

**Sources:** [ravens/agents/dummy.py:37]()

### Heightmap Generation

The `get_heightmap()` method converts multi-view RGB-D observations into orthographic heightmaps and color maps. This provides a canonical representation for spatial reasoning.

```mermaid
flowchart LR
    subgraph "Multi-View Observations"
        RGB["RGB Images"]
        Depth["Depth Images"]
        Configs["Camera Configs"]
    end
    
    subgraph "Heightmap Processing"
        Reconstruct["utils.reconstruct_heightmaps()"]
        Fuse["View Fusion"]
        Normalize["Normalization"]
    end
    
    subgraph "Output"
        ColorMap["Color Map"]
        HeightMap["Height Map"]
    end
    
    RGB --> Reconstruct
    Depth --> Reconstruct
    Configs --> Reconstruct
    Reconstruct --> Fuse
    Fuse --> Normalize
    Normalize --> ColorMap
    Normalize --> HeightMap
```

Key parameters:
- `bounds`: Workspace boundaries `[[x_min, x_max], [y_min, y_max], [z_min, z_max]]`
- `pixel_size`: Spatial resolution of heightmaps (default: `0.003125`)

**Sources:** [ravens/agents/dummy.py:133-148](), [ravens/agents/dummy.py:39-41]()

### Image Preprocessing

The `preprocess()` method normalizes RGB-D images using dataset statistics:

```python
def preprocess(self, image):
    """Pre-process images (subtract mean, divide by std)."""
    color_mean = 0.18877631
    depth_mean = 0.00509261
    color_std = 0.07276466
    depth_std = 0.00903967
```

**Sources:** [ravens/agents/dummy.py:123-131]()

## Action Format and Primitives

### Action Dictionary Structure

Agents return actions as dictionaries containing:

| Field | Type | Description |
|-------|------|-------------|
| `camera_config` | dict | Camera configuration for observation processing |
| `primitive` | str | Motion primitive name (`'pick_place'`, `'sweep'`, `'push'`) |
| `params` | dict | Primitive-specific parameters |

### Primitive Parameters

For `pick_place` and `push` primitives, the `params` dictionary contains:
- `pose0`: Tuple of (position, rotation) for start pose
- `pose1`: Tuple of (position, rotation) for end pose

Positions are 3D numpy arrays `[x, y, z]` and rotations are quaternions `[x, y, z, w]`.

**Sources:** [ravens/agents/dummy.py:95-99]()

### Task-Specific Primitive Selection

Agents select appropriate primitives based on the task type:

```python
act['primitive'] = 'pick_place'
if self.task == 'sweeping':
    act['primitive'] = 'sweep'
elif self.task == 'pushing':
    act['primitive'] = 'push'
```

**Sources:** [ravens/agents/dummy.py:88-93]()

## Agent Initialization

### Constructor Parameters

Agents are initialized with:
- `name`: Agent identifier used for checkpoint directories
- `task`: Task name for primitive selection

### Default Configuration

The `DummyAgent` establishes standard defaults that other agents typically inherit:

```python
def __init__(self, name, task):
    self.name = name
    self.task = task
    self.total_iter = 0
    self.camera_config = cameras.RealSenseD415.CONFIG
    self.pixel_size = 0.003125
    self.bounds = np.float32([[0.25, 0.75], [-0.5, 0.5], [0, 0.28]])
```

**Sources:** [ravens/agents/dummy.py:31-41]()

---

# Page: Vision-Based Agents

# Vision-Based Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/agents/conv_mlp.py](ravens/agents/conv_mlp.py)
- [ravens/agents/form2fit.py](ravens/agents/form2fit.py)

</details>



This document covers the vision-based learning agents in Ravens that process RGB-D camera observations to predict robot manipulation actions. These agents use convolutional neural networks to learn pick-and-place policies from visual input, contrasting with state-based agents that use ground-truth object poses. For information about state-based agents that use perfect environment information, see [State-Based Agents](#4.3). For the general agent interface and architecture patterns, see [Agent Architecture](#4.1).

## Overview

Vision-based agents in Ravens learn manipulation policies directly from RGB-D camera observations without access to object poses or scene state information. The framework provides two main vision-based approaches: ConvMLP agents that use regression to predict poses, and Form2Fit agents that use attention mechanisms with shape-based matching.

## Agent Architecture

```mermaid
classDiagram
    class ConvMlpAgent {
        +input_shape: (320, 160, 6)
        +camera_config: RealSenseD415.CONFIG
        +pixel_size: 0.003125
        +bounds: np.array
        +regression_model: Regression
        +get_heightmap(obs, configs)
        +act(obs, gt_act, info)
        +train(dataset, num_iter, writer, validation_dataset)
        +preprocess(image)
    }
    
    class PickPlaceConvMlpAgent {
        +regression_model: Regression
        +use_mdn: bool
    }
    
    class Form2FitAgent {
        +pick_model: Attention
        +place_model: Attention  
        +match_model: Matching
        +num_rotations: 24
        +descriptor_dim: 16
        +act(obs, info)
        +train(dataset, num_iter, writer, validation_dataset)
    }
    
    ConvMlpAgent <|-- PickPlaceConvMlpAgent
```

Sources: [ravens/agents/conv_mlp.py:30-317](), [ravens/agents/form2fit.py:29-311]()

## ConvMLP Agent

The `ConvMlpAgent` uses a convolutional neural network followed by multi-layer perceptrons to directly regress pick and place poses from heightmap observations.

### Core Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        A["RGB-D Images"] --> B["get_heightmap()"]
        B --> C["Colormap + Heightmap"]
        C --> D["6-channel Input<br/>(320, 160, 6)"]
    end
    
    subgraph "Neural Network"
        D --> E["preprocess()"]
        E --> F["Regression Model"]
        F --> G["6D Output<br/>[x1,y1,θ1,x2,y2,θ2]"]
    end
    
    subgraph "Action Generation"
        G --> H["extract_x_y_theta()"]
        H --> I["Pose Conversion"]
        I --> J["Pick/Place Actions"]
    end
    
    subgraph "Training Pipeline"
        K["Dataset"] --> L["get_data_batch()"]
        L --> M["Data Augmentation"]
        M --> N["act_to_gt_act()"]
        N --> O["Training Loss"]
    end
```

Sources: [ravens/agents/conv_mlp.py:97-139](), [ravens/agents/conv_mlp.py:201-257](), [ravens/agents/conv_mlp.py:284-298]()

### Key Features

| Feature | Implementation | Purpose |
|---------|---------------|---------|
| **Input Shape** | `(320, 160, 6)` | Heightmap with RGB channels |
| **Regression Model** | `Regression` class | Direct pose prediction |
| **MDN Support** | `use_mdn=True` | Uncertainty estimation |
| **Data Augmentation** | `utils.perturb()` | Improved generalization |
| **Batch Training** | `batch_size=4` | Efficient learning |

The agent concatenates color and depth information into a 6-channel input where channels 0-2 are RGB and channels 3-5 repeat the heightmap for depth information [ravens/agents/conv_mlp.py:112-114]().

### Training Process

The training pipeline uses mixture density networks (MDN) for uncertainty estimation and applies geometric data augmentation:

```mermaid
sequenceDiagram
    participant Dataset as "Dataset"
    participant Agent as "ConvMlpAgent"
    participant Model as "Regression Model"
    participant Utils as "utils.perturb"
    
    Dataset->>Agent: "random_sample()"
    Agent->>Agent: "get_heightmap(obs, configs)"
    Agent->>Utils: "perturb(input_image, [p0, p1])"
    Utils->>Agent: "augmented_image, transform_params"
    Agent->>Agent: "act_to_gt_act(act, t_worldaug_world)"
    Agent->>Model: "train_pick(batch_obs, batch_act)"
    Model->>Agent: "loss"
```

Sources: [ravens/agents/conv_mlp.py:141-199](), [ravens/agents/conv_mlp.py:89-95]()

## Form2Fit Agent

The `Form2FitAgent` implements the Form2Fit approach using three separate neural networks for pick attention, place attention, and shape-based matching.

### Multi-Model Architecture

```mermaid
graph TB
    subgraph "Input Processing"
        A["RGB-D Observation"] --> B["get_heightmap()"]
        B --> C["6-channel Input<br/>(320, 160, 6)"]
    end
    
    subgraph "Three Model Pipeline"
        C --> D["Pick Attention Model"]
        C --> E["Place Attention Model"] 
        C --> F["Matching Model"]
        
        D --> G["Pick Heatmap"]
        E --> H["Place Heatmap"]
        F --> I["Shape Descriptors<br/>(24 rotations)"]
    end
    
    subgraph "Action Selection"
        G --> J["cv2.GaussianBlur"]
        H --> J
        J --> K["peak_local_max"]
        I --> L["Descriptor Matching"]
        K --> M["Best Pick/Place Pair"]
        L --> M
        M --> N["Final Action"]
    end
```

Sources: [ravens/agents/form2fit.py:44-59](), [ravens/agents/form2fit.py:135-164]()

### Shape-Based Matching

The Form2Fit agent uses a sophisticated matching process to find compatible pick and place locations:

```mermaid
flowchart TD
    A["Pick Heatmap"] --> B["Top-k Pick Locations"]
    C["Place Heatmap"] --> D["peak_local_max"]
    E["Descriptors<br/>(H×W×24×16)"] --> F["Pick Descriptor<br/>(1×16)"]
    E --> G["Place Descriptors<br/>(24×16)"]
    
    F --> H["L2 Distance Calculation"]
    G --> H
    H --> I["argmin(distances)"]
    I --> J["Best Rotation Match"]
    
    D --> K["Place Peaks"]
    B --> L["Selected Pick Pixel"]
    K --> M["Selected Place Pixel"]
    J --> N["Final θ = ibest[1] × 2π/24"]
    
    L --> O["Final Pick Pose"]
    M --> O
    N --> O
```

Sources: [ravens/agents/form2fit.py:141-164](), [ravens/agents/form2fit.py:236-241]()

## Observation Processing Pipeline

Both vision-based agents share a common observation processing pipeline that converts multi-view RGB-D images into top-down heightmaps.

### Heightmap Generation

```mermaid
graph TB
    subgraph "Multi-View Input"
        A["obs['color']<br/>Multiple Camera Views"] 
        B["obs['depth']<br/>Multiple Camera Views"]
        C["camera_config<br/>RealSenseD415.CONFIG"]
    end
    
    subgraph "Reconstruction"
        A --> D["utils.reconstruct_heightmaps()"]
        B --> D
        C --> D
        D --> E["heightmaps: (N, H, W)"]
        D --> F["colormaps: (N, H, W, 3)"]
    end
    
    subgraph "Fusion"
        E --> G["np.max(heightmaps, axis=0)"]
        F --> H["Weighted Average"]
        G --> I["Final Heightmap<br/>(320, 160)"]
        H --> J["Final Colormap<br/>(320, 160, 3)"]
    end
    
    subgraph "Preprocessing"
        I --> K["Normalization"]
        J --> L["Color Preprocessing<br/>(μ=0.189, σ=0.073)"]
        K --> M["6-Channel Input"]
        L --> M
    end
```

The preprocessing applies dataset-specific normalization constants [ravens/agents/conv_mlp.py:272-275]():
- Color mean: 0.18877631, std: 0.07276466  
- Depth mean: 0.00509261, std: 0.00903967

Sources: [ravens/agents/conv_mlp.py:284-298](), [ravens/agents/form2fit.py:269-283]()

## Training Configuration

| Parameter | ConvMlpAgent | Form2FitAgent | Purpose |
|-----------|--------------|---------------|---------|
| **Input Shape** | `(320, 160, 6)` | `(320, 160, 6)` | Heightmap dimensions |
| **Pixel Size** | `0.003125` | `0.003125` | Meters per pixel |
| **Bounds** | `[[0.25,0.75],[-0.5,0.5],[0,0.28]]` | Same | Workspace limits |
| **Batch Size** | `4` | `1` | Training efficiency |
| **Camera Config** | `RealSenseD415.CONFIG` | Same | Observation setup |
| **Rotations** | N/A | `24` | Discrete orientations |
| **Descriptors** | N/A | `16` | Feature dimension |

Sources: [ravens/agents/conv_mlp.py:36-50](), [ravens/agents/form2fit.py:36-42]()

## Model Persistence

Both agents implement model saving and loading functionality with different checkpoint strategies:

- **ConvMlpAgent**: Uses the underlying `Regression` model's persistence [ravens/agents/conv_mlp.py:300-304]()
- **Form2FitAgent**: Saves three separate model files with iteration-specific naming [ravens/agents/form2fit.py:285-310]()

```python
# Form2Fit checkpoint naming pattern
pick_fname = 'pick-ckpt-%d.h5' % num_iter
place_fname = 'place-ckpt-%d.h5' % num_iter  
match_fname = 'match-ckpt-%d.h5' % num_iter
```

Sources: [ravens/agents/form2fit.py:285-310](), [ravens/agents/conv_mlp.py:300-304]()

---

# Page: State-Based Agents

# State-Based Agents

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/agents/gt_state.py](ravens/agents/gt_state.py)

</details>



State-based agents in Ravens use ground-truth environment information instead of visual observations to learn manipulation policies. These agents serve as baselines and upper bounds for vision-based approaches by leveraging perfect knowledge of object poses and properties. For vision-based learning approaches, see [Vision-Based Agents](#4.2). For the general agent interface and architecture, see [Agent Architecture](#4.1).

## Overview

State-based agents bypass the visual perception problem by directly accessing precise object positions, orientations, and properties from the simulation environment. They learn mappings from ground-truth state vectors to manipulation actions using multi-layer perceptron (MLP) networks with optional Mixture Density Network (MDN) outputs for handling multi-modal action distributions.

## Core Agent Classes

The state-based agent system consists of two main classes that share common functionality but differ in their action space complexity.

```mermaid
classDiagram
    class GtStateAgent {
        +String name
        +String task
        +MlpModel model
        +int max_obs_vector_length
        +bool use_box_dimensions
        +bool use_colors
        +info_to_gt_obs(info, t_worldaug_world)
        +act_to_gt_act(act, t_worldaug_world, transform_params)
        +act(obs, info)
        +train(dataset, num_iter, writer, validation_dataset)
        +extract_x_y_theta(object_info, t_worldaug_world, preserve_theta)
    }
    
    class GtState6DAgent {
        +bool six_dof
        +act(obs, gt_act, info)
        +info_to_gt_obs(info, t_worldaug_world)
        +get_six_dof_object(object_info, t_worldaug_world)
        +act_to_gt_act(act, t_worldaug_world, transform_params)
        +get_six_dof_act(transform_params, heightmap, pose0, pose1)
    }
    
    class MlpModel {
        +int batch_size
        +int obs_dim
        +int act_dim
        +forward(obs)
        +set_normalization_parameters(params)
    }
    
    GtStateAgent <|-- GtState6DAgent
    GtStateAgent --> MlpModel
    GtState6DAgent --> MlpModel
```

Sources: [ravens/agents/gt_state.py:31-380](), [ravens/agents/gt_state.py:381-536]()

### GtStateAgent

The `GtStateAgent` class handles planar manipulation tasks using SE(2) actions (x, y, theta) for both pick and place poses. It supports task-specific configurations including box dimension awareness for logistics tasks and color information for sorting tasks.

Key features:
- **State Representation**: Converts object information to normalized observation vectors [ravens/agents/gt_state.py:111-132]()
- **Action Space**: 6D output (pick_x, pick_y, pick_theta, place_x, place_y, place_theta) [ravens/agents/gt_state.py:163]()
- **Data Augmentation**: Applies SE(2) transforms to increase training data diversity [ravens/agents/gt_state.py:186-194]()
- **MDN Support**: Optional mixture density networks for multi-modal action prediction [ravens/agents/gt_state.py:69]()

### GtState6DAgent

The `GtState6DAgent` extends the base agent to handle full 6DOF manipulation tasks, supporting arbitrary 3D orientations for the place pose while maintaining SE(2) constraints for picking.

Key differences:
- **Action Space**: 9D output (pick_x, pick_y, pick_theta, place_x, place_y, place_z, place_roll, place_pitch, place_yaw) [ravens/agents/gt_state.py:164-165]()
- **6DOF State Processing**: Extracts full pose information including roll, pitch, yaw [ravens/agents/gt_state.py:448-474]()
- **Motion Primitive**: Uses `pick_place_6dof` instead of standard `pick_place` [ravens/agents/gt_state.py:418]()

Sources: [ravens/agents/gt_state.py:381-386](), [ravens/agents/gt_state.py:427-474]()

## State Representation and Observation Processing

State-based agents convert environment information dictionaries into fixed-length observation vectors through a systematic process that handles variable numbers of objects and optional properties.

```mermaid
flowchart TD
    InfoDict["info: Dict[str, List]<br/>Object Information"] --> SortKeys["sorted(info.keys())<br/>Deterministic Ordering"]
    
    SortKeys --> ExtractPose["extract_x_y_theta()<br/>Get SE(2) Pose"]
    ExtractPose --> ObsVector["observation_vector.append()"]
    
    SortKeys --> CheckBoxDims{"use_box_dimensions?"}
    CheckBoxDims -->|Yes| ExtractDims["extract_box_dimensions()<br/>Get Object Size"]
    ExtractDims --> ObsVector
    CheckBoxDims -->|No| ObsVector
    
    SortKeys --> CheckColors{"use_colors?"}
    CheckColors -->|Yes| ExtractColor["extract_color()<br/>Get RGB Values"]
    ExtractColor --> ObsVector
    CheckColors -->|No| ObsVector
    
    ObsVector --> Reshape["np.array().reshape(-1)<br/>Flatten to 1D"]
    Reshape --> Padding["np.pad()<br/>Fixed Length Vector"]
    
    Padding --> FinalObs["observation_vector<br/>Shape: (max_obs_vector_length,)"]
```

Sources: [ravens/agents/gt_state.py:111-132](), [ravens/agents/gt_state.py:76-103](), [ravens/agents/gt_state.py:105-109]()

### Object Information Extraction

Each object in the environment provides a tuple containing position, orientation, dimensions, and color information. The agent extracts relevant features based on task requirements:

- **Pose Extraction**: Converts quaternion orientations to in-plane theta values scaled by `theta_scale=10.0` [ravens/agents/gt_state.py:76-103]()
- **Box Dimensions**: For logistics tasks like palletizing and packing [ravens/agents/gt_state.py:39-42]()
- **Color Information**: For sorting tasks requiring color discrimination [ravens/agents/gt_state.py:44-47]()

### Observation Vector Padding

To handle environments with varying numbers of objects, agents determine the maximum observation vector length by sampling from the dataset and pad shorter vectors with zeros [ravens/agents/gt_state.py:144-153]().

Sources: [ravens/agents/gt_state.py:144-153](), [ravens/agents/gt_state.py:126-131]()

## Action Inference

State-based agents perform action inference by converting ground-truth observations through neural networks to discrete poses for manipulation primitives.

```mermaid
sequenceDiagram
    participant Client as "Client Code"
    participant Agent as "GtStateAgent"
    participant Model as "MlpModel"
    participant MDN as "mdn_utils"
    participant Utils as "utils"
    
    Client->>Agent: act(obs, info)
    Agent->>Agent: info_to_gt_obs(info)
    Note over Agent: Convert environment info<br/>to observation vector
    
    Agent->>Model: model(gt_obs)
    Model->>Agent: prediction
    
    alt use_mdn == True
        Agent->>MDN: sample_from_pdf(pi, mu, var)
        MDN->>Agent: sampled_prediction
    else use_mdn == False
        Note over Agent: Use raw prediction
    end
    
    Agent->>Agent: Extract pick/place poses<br/>from prediction[0:6]
    Agent->>Utils: eulerXYZ_to_quatXYZW()
    Utils->>Agent: quaternion rotations
    
    Agent->>Client: action dict with<br/>pose0, pose1, primitive
```

Sources: [ravens/agents/gt_state.py:307-360](), [ravens/agents/gt_state.py:319-328]()

### Prediction Processing

The neural network outputs are processed differently based on whether MDN is enabled:

- **Standard Output**: Direct regression to pick/place coordinates [ravens/agents/gt_state.py:328]()
- **MDN Output**: Sample from mixture of Gaussians for multi-modal behaviors [ravens/agents/gt_state.py:321-326]()

### Pose Construction

Raw predictions are converted to 3D poses suitable for robot execution:
- **Pick Pose**: Uses predicted (x, y, theta) with fixed z=0.02 [ravens/agents/gt_state.py:341-343]()
- **Place Pose**: Similar construction for placement target [ravens/agents/gt_state.py:344-346]()
- **Primitive Selection**: Task-specific primitive assignment (pick_place, sweep, push) [ravens/agents/gt_state.py:348-353]()

Sources: [ravens/agents/gt_state.py:341-359]()

## Training Process

State-based agents use supervised learning on expert demonstrations with data augmentation to learn robust manipulation policies.

```mermaid
flowchart TD
    Dataset["Dataset<br/>Expert Demonstrations"] --> InitModel["init_model()<br/>Setup MLP Architecture"]
    InitModel --> SetNorm["set_normalization_parameters()<br/>Compute Mean/Std"]
    
    SetNorm --> TrainLoop["Training Loop<br/>num_iter iterations"]
    
    TrainLoop --> GetBatch["get_data_batch()<br/>Sample batch_size examples"]
    GetBatch --> Augment["get_augmentation_transform()<br/>SE(2) Data Augmentation"]
    Augment --> Convert["info_to_gt_obs()<br/>act_to_gt_act()"]
    
    Convert --> Forward["model(batch_obs)<br/>Forward Pass"]
    Forward --> Loss["loss_criterion()<br/>MSE or MDN Loss"]
    Loss --> Backward["GradientTape<br/>Backward Pass"]
    Backward --> Update["optim.apply_gradients()<br/>Weight Update"]
    
    Update --> Validate{"Validation Step?"}
    Validate -->|Every 1000 iters| ValBatch["Validation Batch<br/>Compute Val Loss"]
    Validate -->|No| TrainLoop
    ValBatch --> TrainLoop
    
    TrainLoop --> SaveModel["save()<br/>Checkpoint Model"]
```

Sources: [ravens/agents/gt_state.py:217-274](), [ravens/agents/gt_state.py:196-215]()

### Data Augmentation Strategy

Training incorporates SE(2) data augmentation to improve generalization:

1. **Random Transform Generation**: Sample rotation and translation parameters [ravens/agents/gt_state.py:186-194]()
2. **State Augmentation**: Apply transforms to object poses in observation space [ravens/agents/gt_state.py:202-204]()
3. **Action Augmentation**: Apply corresponding transforms to demonstration actions [ravens/agents/gt_state.py:205-211]()

### Loss Functions

Training supports two loss function modes:
- **Mean Squared Error**: Standard regression loss for deterministic policies [ravens/agents/gt_state.py:226]()
- **MDN Loss**: Mixture density network loss for multi-modal action distributions [ravens/agents/gt_state.py:224]()

Sources: [ravens/agents/gt_state.py:223-226](), [ravens/agents/gt_state.py:228-235]()

## Model Architecture and Normalization

State-based agents use MLP architectures with task-adaptive input normalization to handle the high-dimensional observation space effectively.

### Network Configuration

The `MlpModel` architecture is configured based on the observation and action space dimensions:
- **Input Dimension**: Variable based on `max_obs_vector_length` [ravens/agents/gt_state.py:162]()
- **Output Dimension**: 6 for SE(2) tasks, 9 for 6DOF tasks [ravens/agents/gt_state.py:163-165]()
- **Architecture**: Multi-layer perceptron with ReLU activations and dropout [ravens/agents/gt_state.py:166-167]()

### Observation Normalization

To stabilize training, agents compute normalization parameters by sampling from the training dataset:
- **Statistics Collection**: Sample 1000 augmented observations [ravens/agents/gt_state.py:169-175]()
- **Parameter Computation**: Calculate mean and standard deviation per dimension [ravens/agents/gt_state.py:179-183]()
- **Model Configuration**: Set normalization parameters in the MLP model [ravens/agents/gt_state.py:184]()

Sources: [ravens/agents/gt_state.py:155-184](), [ravens/models/gt_state.py]()

---

# Page: Manipulation Tasks

# Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/align_box_corner.py](ravens/tasks/align_box_corner.py)
- [ravens/tasks/place_red_in_green.py](ravens/tasks/place_red_in_green.py)

</details>



This document covers the manipulation tasks available in the Ravens framework, which define the specific robotic manipulation problems that agents can learn to solve. Tasks specify object arrangements, goal conditions, and reward structures for training and evaluation.

For information about the task execution framework and environment integration, see [Task Framework](#2.2). For details about agent training on these tasks, see [Learning Agents](#4).

## Task System Architecture

The Ravens task system is built around a hierarchical class structure where all manipulation tasks inherit from a common `Task` base class. Each task defines its own object placement, goal conditions, and success criteria.

```mermaid
classDiagram
    class Task {
        +reset(env)
        +get_random_pose(env, size)
        +add_goal(goal_spec)
        +goals: List
        +max_steps: int
        +pos_eps: float
    }
    
    class PlaceRedInGreen {
        +max_steps: 10
        +pos_eps: 0.05
        +reset(env)
        +"Sorting red blocks into green bowls"
    }
    
    class AlignBoxCorner {
        +max_steps: 3
        +reset(env)
        +fill_template(template, replace)
        +"Align box with corner fixture"
    }
    
    class AssemblingKits {
        +reset(env)
        +"Multi-object assembly tasks"
    }
    
    class TowersOfHanoi {
        +reset(env)
        +"Classic puzzle with disks"
    }
    
    Task <|-- PlaceRedInGreen
    Task <|-- AlignBoxCorner
    Task <|-- AssemblingKits
    Task <|-- TowersOfHanoi
```

**Sources:** [ravens/tasks/place_red_in_green.py:25-32](), [ravens/tasks/align_box_corner.py:25-31]()

## Task Categories

Ravens provides manipulation tasks across several categories of increasing complexity:

| Category | Description | Example Tasks | Characteristics |
|----------|-------------|---------------|-----------------|
| **Basic Manipulation** | Fundamental pick-and-place operations | `PlaceRedInGreen`, `AlignBoxCorner` | Single-step goals, color/shape matching |
| **Assembly Tasks** | Multi-object construction and fitting | `BlockInsertion`, `AssemblingKits` | Precise positioning, multi-step sequences |
| **Stacking Tasks** | Vertical arrangement and balancing | `TowersOfHanoi`, `StackBlockPyramid` | Sequential dependencies, stability |
| **Logistics Tasks** | Warehouse and packing operations | `PackingBoxes`, `Palletizing` | Spatial reasoning, efficiency optimization |

For detailed documentation of specific task categories, see [Basic Manipulation Tasks](#5.1), [Assembly and Stacking Tasks](#5.2), and [Logistics and Packing Tasks](#5.3).

## Task Reset and Object Placement

Every task implements a `reset(env)` method that defines the initial scene configuration. This method follows a consistent pattern of object placement and goal specification:

```mermaid
flowchart TD
    A["Task.reset(env)"] --> B["super().reset(env)"]
    B --> C["Determine object counts<br/>(randomized)"]
    C --> D["Place fixed objects<br/>(bowls, fixtures)"]
    D --> E["Place moveable objects<br/>(blocks, tools)"]
    E --> F["Add distractor objects<br/>(optional)"]
    F --> G["Define goals<br/>self.goals.append()"]
    
    subgraph "Object Placement Methods"
        H["get_random_pose(env, size)"]
        I["env.add_object(urdf, pose)"]
        J["fill_template(template, params)"]
    end
    
    D --> H
    E --> H
    H --> I
    J --> I
```

**Sources:** [ravens/tasks/place_red_in_green.py:33-78](), [ravens/tasks/align_box_corner.py:32-72]()

## Goal System Architecture

Tasks define success conditions through a structured goal system that specifies object relationships and target configurations:

```mermaid
graph LR
    subgraph "Goal Specification"
        A["objects: List[Tuple]<br/>Objects to manipulate"]
        B["matches: np.ndarray<br/>Valid target assignments"]  
        C["poses: List[Tuple]<br/>Target poses/positions"]
        D["rotations: bool<br/>Rotation constraints"]
        E["metric: str<br/>Success criteria"]
    end
    
    subgraph "Goal Types"
        F["'pose'<br/>Exact positioning"]
        G["'zone'<br/>Region containment"]
        H["'distance'<br/>Proximity matching"]
    end
    
    A --> I["self.goals.append()"]
    B --> I
    C --> I
    D --> I
    E --> I
    
    E --> F
    E --> G
    E --> H
```

The goal specification follows this pattern in the code:
```python
self.goals.append((objects, matches, poses, rotations, matching, metric, params, step))
```

**Sources:** [ravens/tasks/place_red_in_green.py:56-58](), [ravens/tasks/align_box_corner.py:69-72]()

## Task Implementation Patterns

### Randomization and Variability

Tasks incorporate randomization to create diverse training scenarios:

- **Object Counts**: `np.random.randint(1, 4)` for variable numbers of objects
- **Poses**: `get_random_pose(env, size)` for spatial randomization  
- **Colors**: Random assignment from `utils.COLORS` palettes
- **Distractors**: Additional objects that increase visual complexity

### Template-Based Object Generation

Complex tasks use URDF templates for procedural object creation:

```mermaid
graph LR
    A["Template URDF<br/>'box-template.urdf'"] --> B["fill_template(template, params)"]
    B --> C["Generated URDF<br/>Specific dimensions"]
    C --> D["env.add_object(urdf, pose)"]
    D --> E["Object in simulation"]
    E --> F["os.remove(urdf)<br/>Cleanup temp file"]
```

**Sources:** [ravens/tasks/align_box_corner.py:42-47](), [ravens/tasks/align_box_corner.py:62-66]()

### Multi-Pose Goals

Advanced tasks define multiple valid target configurations:

```python
# Multiple valid poses for box alignment
poses = [corner_pose, pose1, pose2, pose3]  # 4 valid orientations
matches = np.int32([[1, 1, 1, 1]])  # All poses are valid targets
```

This allows tasks to have multiple correct solutions, making them more robust and realistic.

**Sources:** [ravens/tasks/align_box_corner.py:69-72]()

## Oracle Integration

Tasks work seamlessly with oracle agents that provide expert demonstrations for training. The task's goal specification directly informs the oracle's action selection, creating a tight coupling between task definition and expert behavior.

```mermaid
sequenceDiagram
    participant Oracle as "Oracle Agent"
    participant Task as "Task Instance"
    participant Env as "Environment"
    
    Oracle->>Task: "Query goal information"
    Task->>Oracle: "Return goal poses/objects"
    Oracle->>Oracle: "Compute optimal action"
    Oracle->>Env: "Execute action"
    Env->>Task: "Check goal completion"
    Task->>Oracle: "Return reward/success"
```

This integration enables automatic generation of training demonstrations for any task without manual programming of expert policies.

**Sources:** [ravens/tasks/place_red_in_green.py:56-58](), [ravens/tasks/align_box_corner.py:69-72]()

---

# Page: Basic Manipulation Tasks

# Basic Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/align_box_corner.py](ravens/tasks/align_box_corner.py)
- [ravens/tasks/place_red_in_green.py](ravens/tasks/place_red_in_green.py)

</details>



## Purpose and Scope

This document covers the fundamental manipulation tasks in Ravens that serve as building blocks for learning robotic manipulation skills. These basic tasks focus on simple object interactions like placing, sorting, and alignment operations that form the foundation for more complex manipulation behaviors.

For information about multi-object assembly and construction tasks, see [Assembly and Stacking Tasks](#5.2). For warehouse-style manipulation tasks, see [Logistics and Packing Tasks](#5.3).

## Task Framework Overview

Basic manipulation tasks in Ravens inherit from the base `Task` class and implement simple manipulation primitives that can be learned by neural network agents. These tasks are designed to be:

- **Single-step or few-step**: Requiring 3-10 robot actions to complete
- **Geometrically simple**: Involving basic spatial relationships like placement and alignment  
- **Vision-learnable**: Solvable using RGB-D camera observations
- **Oracle-demonstrable**: Can be solved by expert oracle agents to generate training data

```mermaid
classDiagram
    class Task {
        +reset(env)
        +get_random_pose(env, size)
        +goals: List
        +max_steps: int
        +pos_eps: float
    }
    
    class PlaceRedInGreen {
        +max_steps: 10
        +pos_eps: 0.05
        +reset(env)
    }
    
    class AlignBoxCorner {
        +max_steps: 3
        +reset(env)
        +get_random_size()
    }
    
    Task <|-- PlaceRedInGreen : "inherits"
    Task <|-- AlignBoxCorner : "inherits"
```

**Task Execution Flow**

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Task as "Task Instance"
    participant Oracle as "Oracle Agent"
    participant PyBullet as "PyBullet Physics"
    
    Env->>Task: "reset(env)"
    Task->>PyBullet: "add_object(urdf, pose)"
    Task->>Task: "self.goals.append(goal_spec)"
    Task->>Env: "Task setup complete"
    
    loop "Episode Execution"
        Oracle->>Task: "Get goal poses"
        Oracle->>Env: "step(action)"
        Env->>PyBullet: "Execute robot motion"
        PyBullet->>Env: "Physics simulation"
        Env->>Oracle: "obs, reward, done, info"
    end
```

Sources: [ravens/tasks/task.py](), [ravens/tasks/place_red_in_green.py:25-32](), [ravens/tasks/align_box_corner.py:25-31]()

## PlaceRedInGreen Task

The `PlaceRedInGreen` class implements a color-based sorting task where the robot must place red blocks into green bowls. This task teaches fundamental pick-and-place skills with visual discrimination.

### Task Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `max_steps` | 10 | Maximum robot actions allowed |
| `pos_eps` | 0.05 | Position tolerance for goal completion |
| Objects | 1-3 bowls, 1-n blocks | Variable complexity |
| Distractors | Up to 10 | Visual interference objects |

### Object Generation

The task generates a random number of objects during `reset()`:

```mermaid
graph TD
    A["reset(env)"] --> B["Generate n_bowls (1-3)"]
    B --> C["Generate n_blocks (1 to n_bowls)"]
    C --> D["Add bowls with bowl.urdf"]
    D --> E["Add blocks with block.urdf"]
    E --> F["Add up to 10 distractors"]
    F --> G["Set goal: blocks → bowls"]
    
    H["Bowl Properties"] --> D
    I["block_size: (0.04, 0.04, 0.04)"] --> E
    J["bowl_size: (0.12, 0.12, 0)"] --> H
    K["Random colors (non-red/green)"] --> F
```

The task uses specific URDF files for objects:
- Bowls: `bowl/bowl.urdf` 
- Blocks: `stacking/block.urdf`

### Goal Structure

The goal is defined as a tuple specifying that each block should be placed in a different bowl: [ravens/tasks/place_red_in_green.py:56-58]()

```python
self.goals.append((blocks, np.ones((len(blocks), len(bowl_poses))),
                   bowl_poses, False, True, 'pose', None, 1))
```

### Visual Distractors

The task adds visual complexity through distractor objects with non-target colors: [ravens/tasks/place_red_in_green.py:60-77]()

- **Bowl distractors**: All colors except green
- **Block distractors**: All colors except red  
- **Quantity**: Up to 10 distractor objects
- **Placement**: Random poses using `get_random_pose()`

Sources: [ravens/tasks/place_red_in_green.py:25-78]()

## AlignBoxCorner Task

The `AlignBoxCorner` class implements a precise alignment task where the robot must align a randomly-sized box with a corner fixture. This task teaches spatial reasoning and precise pose control.

### Task Configuration

| Property | Value | Purpose |
|----------|-------|---------|
| `max_steps` | 3 | Precise alignment in few steps |
| Box dimensions | Random (0.05-0.15 x 0.05-0.15 x 0.01-0.06) | Variable geometry |
| Goal poses | 4 orientations | Multiple valid solutions |

### Dynamic Object Generation

```mermaid
graph LR
    A["get_random_size()"] --> B["Generate box_size"]
    B --> C["Create corner template"]
    C --> D["fill_template() with dimensions"]
    D --> E["Add corner (fixed)"]
    E --> F["Add box (movable)"]
    F --> G["Calculate 4 valid poses"]
    G --> H["Set alignment goal"]
```

### Corner Template System

The task uses a template-based approach for generating corners: [ravens/tasks/align_box_corner.py:38-47]()

```python
dimx = (box_size[0] / 2 - 0.025 + 0.0025, box_size[0] / 2 + 0.0025)
dimy = (box_size[1] / 2 + 0.0025, box_size[1] / 2 - 0.025 + 0.0025)
corner_template = 'corner/corner-template.urdf'
replace = {'DIMX': dimx, 'DIMY': dimy}
corner_urdf = self.fill_template(corner_template, replace)
```

### Multi-Pose Goal Definition

The task defines 4 possible alignment poses, allowing the agent to choose any valid orientation: [ravens/tasks/align_box_corner.py:49-72]()

**Pose Calculations:**
1. **Original pose**: Corner pose as-is
2. **Flipped pose**: 180° rotation around Z-axis  
3. **Alt pose 1**: 90° rotation with position offset
4. **Alt pose 2**: 270° rotation with position offset

The goal structure accepts any of these 4 poses as correct:
```python
self.goals.append(([(box_id, (2 * np.pi, None))], np.int32([[1, 1, 1, 1]]),
                   [corner_pose, pose1, pose2, pose3],
                   False, True, 'pose', None, 1))
```

Sources: [ravens/tasks/align_box_corner.py:25-73]()

## Task Registration and Usage

Both tasks are registered in the Ravens task registry and can be instantiated by name through the task factory system. They integrate with the standard Ravens pipeline for:

- **Demo collection**: Oracle agents can solve these tasks to generate training data
- **Agent training**: Neural networks learn from demonstrations  
- **Evaluation**: Test performance on unseen task instances

**Common Usage Pattern:**
```mermaid
graph TD
    A["Task Selection"] --> B["ravens/demos.py"]
    B --> C["Oracle generates demos"]
    C --> D["ravens/train.py"]
    D --> E["Agent learns policy"]
    E --> F["ravens/test.py"]
    F --> G["Evaluate performance"]
```

These basic tasks serve as stepping stones toward more complex manipulation skills, providing fundamental capabilities in object placement, color discrimination, and spatial alignment that transfer to advanced assembly and logistics tasks.

Sources: [ravens/tasks/__init__.py](), [ravens/demos.py](), [ravens/train.py](), [ravens/test.py]()

---

# Page: Assembly and Stacking Tasks

# Assembly and Stacking Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/assembling_kits.py](ravens/tasks/assembling_kits.py)
- [ravens/tasks/stack_block_pyramid.py](ravens/tasks/stack_block_pyramid.py)
- [ravens/tasks/towers_of_hanoi.py](ravens/tasks/towers_of_hanoi.py)

</details>



## Purpose and Scope

This document covers the complex manipulation tasks in Ravens that involve multi-object assembly, stacking, and sequential manipulation. These tasks represent some of the most challenging scenarios in the Ravens framework, requiring precise spatial reasoning, multi-step planning, and coordinated object placement.

The assembly and stacking tasks include kit assembly (`AssemblingKits`), block pyramid construction (`StackBlockPyramid`), and sequential puzzle solving (`TowersOfHanoi`). For basic single-object manipulation tasks, see [Basic Manipulation Tasks](#5.1). For warehouse-style tasks involving containers and logistics, see [Logistics and Packing Tasks](#5.3).

## Task Architecture Overview

The assembly and stacking tasks form a hierarchy of increasingly complex manipulation challenges, each building on the core `Task` base class but implementing sophisticated multi-goal systems.

```mermaid
classDiagram
    class Task {
        +reset(env)
        +goals[]
        +get_random_pose()
        +fill_template()
    }
    
    class AssemblingKits {
        +max_steps: 10
        +train_set: np.array
        +test_set: np.array  
        +homogeneous: bool
        +reset(env)
    }
    
    class AssemblingKitsEasy {
        +rot_eps: 30deg
        +train_set: 18 shapes
        +test_set: 2 shapes
        +homogeneous: True
    }
    
    class StackBlockPyramid {
        +max_steps: 12
        +reset(env)
        -6 colored blocks
        -3-layer pyramid
    }
    
    class TowersOfHanoi {
        +max_steps: 14
        +reset(env)
        +solve_hanoi()
        -3 disks, 3 rods
    }
    
    Task <|-- AssemblingKits
    Task <|-- StackBlockPyramid  
    Task <|-- TowersOfHanoi
    AssemblingKits <|-- AssemblingKitsEasy
```

**Task Execution Flow**

```mermaid
sequenceDiagram
    participant Env as "Environment"
    participant Task as "Assembly Task"
    participant Oracle as "Oracle Agent"
    participant Objects as "Scene Objects"
    
    Env->>Task: "reset(env)"
    Task->>Objects: "Add base/kit/stand"
    Task->>Objects: "Add manipulatable objects"
    Task->>Task: "Create goal sequence"
    
    loop "Multi-step execution"
        Oracle->>Task: "Get current goal"
        Task->>Oracle: "Return (objects, targets, matches)"
        Oracle->>Env: "Execute pick-place action"
        Env->>Task: "Check goal completion"
        Task->>Task: "Progress to next goal"
    end
    
    Task->>Env: "Episode complete"
```

Sources: [ravens/tasks/assembling_kits.py:25-139](), [ravens/tasks/stack_block_pyramid.py:25-75](), [ravens/tasks/towers_of_hanoi.py:23-72]()

## Kit Assembly Tasks

The `AssemblingKits` task family represents complex shape-matching challenges where objects must be placed in specific locations on a kit template. This task tests spatial reasoning and precise pose estimation.

### AssemblingKits Base Class

The base `AssemblingKits` class creates scenarios with 5 objects that must be placed in designated positions on a kit base:

| Property | Value | Purpose |
|----------|-------|---------|
| `max_steps` | 10 | Maximum actions per episode |
| `train_set` | [0-13] | Shape indices for training |
| `test_set` | [14-19] | Shape indices for testing |
| `homogeneous` | False | Mixed object types in base class |

**Object Creation Process**

```mermaid
flowchart TD
    A["reset(env)"] --> B["Add kit base (0.28x0.2x0.005m)"]
    B --> C["Select 5 object shapes"]
    C --> D["Generate target positions on kit"]
    D --> E["Create template objects (fixed)"]
    E --> F["Create manipulatable objects"]
    F --> G["Define matching matrix"]
    G --> H["Add pose-based goal"]
    
    C --> C1["Train: random from train_set"]
    C --> C2["Test: random from test_set"]
```

The task uses a template-based URDF generation system where objects are created from `.obj` mesh files with dynamic scaling and coloring [ravens/tasks/assembling_kits.py:72-84]().

### AssemblingKitsEasy Variant

The `AssemblingKitsEasy` subclass provides a simplified version with reduced shape diversity:

```python
# Configuration differences from base class
self.rot_eps = np.deg2rad(30)  # Increased rotation tolerance
self.train_set = np.int32([0,1,2,4,5,6,7,8,9,10,12,13,14,15,16,17,18,19])  # 18 shapes
self.test_set = np.int32([3, 11])  # Only 2 test shapes
self.homogeneous = True  # All objects same shape in test episodes
```

This variant enables more focused evaluation on specific shape categories while maintaining the same assembly mechanics [ravens/tasks/assembling_kits.py:129-139]().

Sources: [ravens/tasks/assembling_kits.py:25-139]()

## Block Stacking Tasks

The `StackBlockPyramid` task implements hierarchical stacking where blocks must be arranged in a stable 3-2-1 pyramid configuration on a base stand.

### Pyramid Structure

The task creates a 6-block pyramid with specific spatial relationships:

```mermaid
graph TD
    subgraph "Pyramid Layers"
        R["Red Block<br/>(0, 0, 0.13)"]
        
        Y["Yellow Block<br/>(0, -0.025, 0.08)"]
        O["Orange Block<br/>(0, 0.025, 0.08)"]
        
        G["Green Block<br/>(0, -0.05, 0.03)"]
        B["Blue Block<br/>(0, 0, 0.03)"]
        P["Purple Block<br/>(0, 0.05, 0.03)"]
        
        Base["Stand<br/>(0, 0, 0)"]
    end
    
    R --> Y
    R --> O
    Y --> G
    Y --> B
    O --> B
    O --> P
    G --> Base
    B --> Base
    P --> Base
```

### Multi-Goal Structure

The pyramid task uses a progressive goal system where each layer must be completed before the next:

| Goal | Objects | Weight | Purpose |
|------|---------|--------|---------|
| 1 | Bottom row (3 blocks) | 1/2 | Foundation stability |
| 2 | Middle row (2 blocks) | 1/3 | Intermediate stacking |  
| 3 | Top row (1 block) | 1/6 | Pyramid completion |

Each goal uses a `pose` metric with `np.ones()` matching matrices, indicating that any block can go in any target position within that layer [ravens/tasks/stack_block_pyramid.py:64-74]().

Sources: [ravens/tasks/stack_block_pyramid.py:25-75]()

## Sequential Manipulation Tasks

The `TowersOfHanoi` task implements the classic puzzle as a sequential manipulation challenge, requiring optimal move planning and execution.

### Dynamic Programming Solution

The task generates the optimal move sequence using recursive dynamic programming:

```mermaid
flowchart TD
    A["solve_hanoi(n=2, from=0, to=2, aux=1)"] --> B["solve_hanoi(n=1, from=0, to=1, aux=2)"]
    A --> C["Move disk 2: rod 0 → rod 2"]
    A --> D["solve_hanoi(n=1, from=1, to=2, aux=0)"]
    
    B --> E["Move disk 1: rod 0 → rod 1"]
    D --> F["Move disk 1: rod 1 → rod 2"]
    
    E --> G["Goal 1: Disk 1 to rod 1"]
    C --> H["Goal 2: Disk 2 to rod 2"] 
    F --> I["Goal 3: Disk 1 to rod 2"]
```

The algorithm generates a sequence of moves where each step becomes an individual goal in the Ravens framework [ravens/tasks/towers_of_hanoi.py:52-62]().

### Goal Sequence Generation

Each move in the Hanoi solution creates a separate goal with equal weighting:

```python
# Each goal targets a single disk movement
for step in hanoi_steps:
    disk_id = disks[step[0]]
    targ_pos = rod_pos[step[2]]  # Target rod position
    targ_pose = (targ_pos, (0, 0, 0, 1))
    self.goals.append(([(disk_id, (0, None))], np.int32([[1]]), [targ_pose],
                       False, True, 'pose', None, 1 / len(hanoi_steps)))
```

This creates 7 sequential goals for the 3-disk puzzle, each worth `1/7` of the total reward [ravens/tasks/towers_of_hanoi.py:64-71]().

Sources: [ravens/tasks/towers_of_hanoi.py:23-72]()

## Goal Structure and Reward Systems

Assembly and stacking tasks use sophisticated goal structures that differ from basic manipulation tasks. Understanding these patterns is crucial for extending the framework.

### Goal Tuple Format

All tasks use the 8-element goal tuple format defined in the base `Task` class:

```python
(objects, matches, targets, replace, rotations, metric, params, reward)
```

**Parameter Meanings in Assembly Tasks:**

| Parameter | Type | Assembly Usage | Stacking Usage | Sequential Usage |
|-----------|------|----------------|----------------|------------------|
| `objects` | `List[(id, symmetry)]` | 5 kit objects | Layer blocks | Single disk |
| `matches` | `np.array` | Shape matching matrix | `np.ones()` (any-to-any) | `np.int32([[1]])` |
| `targets` | `List[poses]` | Kit positions | Layer positions | Rod position |
| `replace` | `bool` | `False` | `False` | `False` |
| `rotations` | `bool` | `True` | `True` | `True` |
| `metric` | `str` | `'pose'` | `'pose'` | `'pose'` |
| `params` | `None` | `None` | `None` | `None` |
| `reward` | `float` | `1.0` | `1/2, 1/3, 1/6` | `1/7` each |

### Symmetry Handling

Objects in assembly tasks have rotational symmetries that affect pose matching:

```python
# Kit objects use shape-specific symmetries
symmetry = [2*np.pi, 2*np.pi, 2*np.pi/3, np.pi/2, np.pi/2, ...]

# Blocks use 4-fold rotational symmetry  
objects.append((block_id, (np.pi/2, None)))

# Disks have no rotational constraints
objects.append((disk_id, (0, None)))
```

The symmetry values determine the acceptable rotation tolerance when checking goal completion [ravens/tasks/assembling_kits.py:61-65](), [ravens/tasks/stack_block_pyramid.py:56]().

Sources: [ravens/tasks/assembling_kits.py:114-124](), [ravens/tasks/stack_block_pyramid.py:64-74](), [ravens/tasks/towers_of_hanoi.py:70-71]()

## Integration with Ravens Framework

Assembly and stacking tasks integrate with the broader Ravens ecosystem through standardized interfaces and shared utilities.

### Template System Integration

Assembly tasks leverage the `fill_template()` method for dynamic URDF generation:

```mermaid
flowchart LR
    A["Template URDF<br/>kitting/object-template.urdf"] --> B["fill_template()"]
    B --> C["Replace FNAME, SCALE, COLOR"]
    C --> D["Generated URDF"]
    D --> E["env.add_object()"]
    E --> F["os.remove(urdf)"]
```

This system allows runtime object customization without pre-generating numerous URDF files [ravens/tasks/assembling_kits.py:80-83]().

### Environment Compatibility

All assembly and stacking tasks work with both discrete and continuous environments:

| Environment Type | Primitive | Action Space | Trajectory |
|------------------|-----------|--------------|------------|
| Standard | `pick_place` | Discrete poses | Direct execution |
| Continuous | `pick_place_continuous` | Incremental control | Spline interpolation |

The tasks define their requirements through class attributes that the environment system interprets automatically.

### Agent Integration

Assembly tasks support all Ravens agent types through the standardized goal interface:

- **Oracle agents**: Use ground-truth pose information for demonstrations
- **Vision agents**: Process RGB-D observations to infer object poses  
- **State agents**: Access perfect environment state information

The multi-goal structure enables sequential decision making where agents must plan ahead to achieve complex assembly objectives.

Sources: [ravens/tasks/assembling_kits.py:25-39](), [ravens/tasks/stack_block_pyramid.py:25-31](), [ravens/tasks/towers_of_hanoi.py:23-29]()

---

# Page: Logistics and Packing Tasks

# Logistics and Packing Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/tasks/manipulating_rope.py](ravens/tasks/manipulating_rope.py)
- [ravens/tasks/packing_boxes.py](ravens/tasks/packing_boxes.py)
- [ravens/tasks/palletizing_boxes.py](ravens/tasks/palletizing_boxes.py)
- [ravens/tasks/sweeping_piles.py](ravens/tasks/sweeping_piles.py)

</details>



This document covers warehouse-style manipulation tasks in Ravens that simulate logistics operations including packing, palletizing, and material handling. These tasks focus on efficient spatial arrangement and movement of objects in industrial contexts.

For basic object manipulation tasks, see [Basic Manipulation Tasks](#5.1). For complex assembly operations, see [Assembly and Stacking Tasks](#5.2).

## Overview

Ravens includes several logistics-focused tasks that simulate real-world warehouse operations. These tasks differ from basic manipulation in their emphasis on spatial efficiency, multi-object coordination, and industrial workflow patterns.

## Task Architecture

```mermaid
graph TB
    Task["Task (Base Class)"] --> PackingBoxes["PackingBoxes"]
    Task --> PalletizingBoxes["PalletizingBoxes"] 
    Task --> SweepingPiles["SweepingPiles"]
    Task --> ManipulatingRope["ManipulatingRope"]
    
    PackingBoxes --> KDTree["KD-Tree Space Partitioning"]
    PackingBoxes --> Container["Container Generation"]
    
    PalletizingBoxes --> LayerStacking["Alternating Layer Strategy"]
    PalletizingBoxes --> BoxSpawning["Dynamic Box Spawning"]
    
    SweepingPiles --> Spatula["Spatula End-Effector"]
    SweepingPiles --> PushPrimitive["Push Primitive Actions"]
    
    ManipulatingRope --> RopeSimulation["Articulated Cable Physics"]
    ManipulatingRope --> ConstraintChain["Point-to-Point Constraints"]
```

Sources: [ravens/tasks/packing_boxes.py:27-28](), [ravens/tasks/palletizing_boxes.py:27-28](), [ravens/tasks/sweeping_piles.py:25-26](), [ravens/tasks/manipulating_rope.py:28-29]()

## Packing Boxes Task

The `PackingBoxes` task implements optimal container packing using recursive space partitioning. Objects must be efficiently arranged within a container to maximize space utilization.

### Implementation Details

```mermaid
graph TB
    Reset["PackingBoxes.reset()"] --> Container["Generate Container"]
    Container --> KDPartition["KD-Tree Space Partitioning"]
    KDPartition --> TreeNode["TreeNode Structure"]
    TreeNode --> SplitAxis["Choose Split Axis"]
    SplitAxis --> Children["Create Child Nodes"]
    Children --> Recurse["Recursive Partitioning"]
    Recurse --> BBoxes["Final Bounding Boxes"]
    BBoxes --> Objects["Generate Box Objects"]
    Objects --> Goals["Set Zone Goals"]
    
    TreeNode --> BBox["bbox: [min_x, min_y, min_z, max_x, max_y, max_z]"]
    TreeNode --> Parent["parent: TreeNode"]
    TreeNode --> ChildNodes["children: List[TreeNode]"]
```

The task uses a `TreeNode` class to represent spatial partitions:

| Property | Type | Description |
|----------|------|-------------|
| `parent` | TreeNode | Parent node in tree structure |
| `children` | List[TreeNode] | Child nodes for recursive splits |
| `bbox` | ndarray | 6D bounding box coordinates |

The KD-tree algorithm recursively splits the container space:
- Selects split axis based on available space [ravens/tasks/packing_boxes.py:62-67]()
- Ensures minimum object dimensions are maintained [ravens/tasks/packing_boxes.py:70-72]()
- Creates child nodes with margin separation [ravens/tasks/packing_boxes.py:74-76]()

Sources: [ravens/tasks/packing_boxes.py:51-90](), [ravens/tasks/packing_boxes.py:98-139]()

## Palletizing Boxes Task

The `PalletizingBoxes` task simulates warehouse palletizing operations with alternating layer orientations and dynamic box spawning for continuous operation.

### Layer Stacking Strategy

```mermaid
graph TB
    Start["Initialize Pallet"] --> StackDim["stack_dim = [2, 3, 3]"]
    StackDim --> Layer1["Layer 0: 2x3 grid"]
    Layer1 --> Transpose1["Transpose: stack_dim[0,1] swap"]
    Transpose1 --> Layer2["Layer 1: 3x2 grid"] 
    Layer2 --> Transpose2["Transpose: stack_dim[0,1] swap"]
    Transpose2 --> Layer3["Layer 2: 2x3 grid"]
    
    Layer1 --> BoxSize1["box_size adjusted"]
    Layer2 --> BoxSize2["box_size[0,1] swapped"]
    Layer3 --> BoxSize3["box_size adjusted"]
    
    Layer3 --> Depalletize["Random Depalletization"]
    Depalletize --> Targets["Ground Truth Poses"]
```

Key implementation features:
- **Alternating Layers**: Each layer transposes the grid orientation [ravens/tasks/palletizing_boxes.py:55-57]()
- **Dynamic Spawning**: New boxes spawn when workspace is empty [ravens/tasks/palletizing_boxes.py:104-122]()
- **Height-Based Selection**: Uses heightmap to select top boxes [ravens/tasks/palletizing_boxes.py:79-83]()

The `spawn_box()` method implements continuous operation:
1. Checks if workspace is empty [ravens/tasks/palletizing_boxes.py:105-110]()
2. Spawns next box from `self.steps` queue [ravens/tasks/palletizing_boxes.py:117-121]()
3. Allows physics settling [ravens/tasks/palletizing_boxes.py:124-125]()

Sources: [ravens/tasks/palletizing_boxes.py:44-95](), [ravens/tasks/palletizing_boxes.py:103-126]()

## Sweeping Piles Task

The `SweepingPiles` task uses push-based manipulation to collect scattered objects into a target zone, simulating material handling with non-grasping tools.

### Push-Based Manipulation

```mermaid
graph TB
    SweepingPiles["SweepingPiles Task"] --> Spatula["ee = Spatula"]
    SweepingPiles --> PushPrim["Push Primitive"]
    
    PushPrim --> Continuous["PushContinuous()"]
    PushPrim --> Discrete["primitives.push"]
    
    Reset["reset()"] --> Zone["Target Zone"]
    Reset --> Pile["50 Small Blocks"]
    Pile --> Random["Random Positions"]
    Random --> Goals["Zone-based Goals"]
    
    Goals --> ZoneEval["Zone Evaluation Metric"]
    ZoneEval --> ObjectPoints["Object Point Clouds"]
    ObjectPoints --> ZonePose["Zone Pose & Size"]
```

Implementation characteristics:
- **End-Effector**: Uses `Spatula` instead of suction gripper [ravens/tasks/sweeping_piles.py:30]()
- **Primitive**: Push actions rather than pick-place [ravens/tasks/sweeping_piles.py:33-35]()
- **Object Count**: Fixed 50 small blocks [ravens/tasks/sweeping_piles.py:48]()
- **Goal Type**: Zone-based evaluation with all objects [ravens/tasks/sweeping_piles.py:62-63]()

The task creates objects in a scattered pattern:
- Random positions within bounds [ravens/tasks/sweeping_piles.py:49-50]()
- Random orientations [ravens/tasks/sweeping_piles.py:52-53]()
- Point cloud tracking for zone evaluation [ravens/tasks/sweeping_piles.py:55]()

Sources: [ravens/tasks/sweeping_piles.py:25-64]()

## Rope Manipulation Task

The `ManipulatingRope` task implements deformable object manipulation using articulated cable physics with constraint-based connections.

### Cable Physics Implementation

```mermaid
graph TB
    Reset["ManipulatingRope.reset()"] --> Square["Generate Square Target"]
    Square --> Cable["Create Cable Parts"]
    Cable --> NParts["n_parts = 20"]
    NParts --> Radius["radius = 0.005"]
    
    Cable --> CreateParts["Create Individual Parts"]
    CreateParts --> Collision["Collision Shape (Box)"]
    CreateParts --> Visual["Visual Shape (Sphere)"]
    CreateParts --> MultiBody["createMultiBody()"]
    
    MultiBody --> Constraints["Point-to-Point Constraints"]
    Constraints --> ParentChild["Connect Adjacent Parts"]
    ParentChild --> MaxForce["constraint maxForce = 100"]
    
    Square --> Corner0["corner0 position"]
    Square --> Corner1["corner1 position"]
    Corner0 --> Targets["Target Positions"]
    Corner1 --> Targets
    Targets --> Goals["Pose-based Goals"]
```

The rope is implemented as a chain of connected rigid bodies:
- **Part Creation**: 20 small box collision shapes with sphere visuals [ravens/tasks/manipulating_rope.py:71-79]()
- **Constraints**: Point-to-point joints between adjacent parts [ravens/tasks/manipulating_rope.py:80-90]()
- **Target Shape**: Square outline with corner positions [ravens/tasks/manipulating_rope.py:61-65]()
- **Goal Structure**: Pose matching with identity matrix [ravens/tasks/manipulating_rope.py:100-103]()

Physics settling is important for rope tasks due to constraint dynamics [ravens/tasks/manipulating_rope.py:105-106]().

Sources: [ravens/tasks/manipulating_rope.py:45-107]()

## Common Goal Patterns

Logistics tasks use specialized goal evaluation patterns suited for multi-object scenarios:

| Task | Goal Type | Evaluation Method | Key Parameters |
|------|-----------|-------------------|----------------|
| PackingBoxes | `'zone'` | Zone containment | `object_points`, `zone_poses` |
| PalletizingBoxes | `'zone'` | Zone containment | `object_points`, `zone_poses` |  
| SweepingPiles | `'zone'` | Zone containment | All objects to single zone |
| ManipulatingRope | `'pose'` | Pose matching | Identity matching matrix |

Zone-based tasks share the goal structure pattern:
```python
self.goals.append((
    object_ids,           # List of (obj_id, (symmetry, parts))
    matching_matrix,      # np.eye() for identity matching  
    target_poses,         # Target poses or zone poses
    replace,              # Whether to replace objects
    rotations,            # Whether rotations matter
    'zone',               # Goal type
    (object_points, zones), # Zone evaluation parameters
    reward_weight         # Goal weight
))
```

Sources: [ravens/tasks/packing_boxes.py:137-139](), [ravens/tasks/palletizing_boxes.py:92-94](), [ravens/tasks/sweeping_piles.py:62-63]()

---

# Page: Data Pipeline and Training

# Data Pipeline and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/demos.py](ravens/demos.py)
- [ravens/plot.py](ravens/plot.py)
- [ravens/test.py](ravens/test.py)

</details>



This document covers the complete data pipeline in Ravens, from oracle demonstration collection through model training to evaluation and visualization. The pipeline transforms expert demonstrations into trained agents capable of robotic manipulation.

For information about the learning agents themselves, see [Learning Agents](#4). For details about specific manipulation tasks, see [Manipulation Tasks](#5). For oracle demonstration mechanics within tasks, see [Task Framework](#2.2).

## Data Pipeline Architecture

The Ravens data pipeline follows a standard supervised learning workflow where oracle agents generate expert demonstrations that are used to train neural network agents.

```mermaid
graph TD
    subgraph "Data Collection"
        A[demos.py] --> B["Environment + Task"]
        B --> C["Oracle Agent"]
        C --> D["Dataset Storage"]
    end
    
    subgraph "Training Process"
        D --> E["train.py"]
        E --> F["Agent Training"]
        F --> G["Model Checkpoints"]
    end
    
    subgraph "Evaluation"
        G --> H["test.py"]
        H --> I["Performance Metrics"]
        I --> J["plot.py"]
        J --> K["Visualization"]
    end
    
    subgraph "Configuration"
        L["Task Selection"] --> A
        M["Agent Selection"] --> E
        N["Hyperparameters"] --> E
    end
    
    L --> H
    M --> H
```

**Sources:** [ravens/demos.py:1-96](), [ravens/test.py:1-120](), [ravens/plot.py:1-72]()

## Demo Collection System

The `demos.py` script orchestrates the collection of expert demonstrations using oracle agents. This process generates the training data required for all learning agents.

### Core Collection Process

The demo collection system initializes an environment-task pair and uses the task's oracle agent to generate demonstrations:

```mermaid
sequenceDiagram
    participant D as "demos.py"
    participant E as "Environment"
    participant T as "Task"
    participant O as "Oracle Agent"
    participant DS as "Dataset"
    
    D->>E: "Initialize env_cls"
    D->>T: "tasks.names[task_name]"
    D->>T: "task.oracle(env)"
    D->>DS: "Dataset(data_dir)"
    
    loop "n episodes"
        D->>E: "env.reset()"
        D->>O: "agent.act(obs, info)"
        O->>D: "return action"
        D->>E: "env.step(action)"
        E->>D: "obs, reward, done, info"
        D->>DS: "dataset.add(seed, episode)"
    end
```

**Sources:** [ravens/demos.py:43-93]()

### Key Configuration Parameters

The demo collection process accepts several important parameters that control data generation:

| Parameter | Purpose | Default | Location |
|-----------|---------|---------|----------|
| `task` | Specifies which manipulation task to collect demos for | 'towers-of-hanoi' | [ravens/demos.py:34]() |
| `mode` | Train or test data collection | 'train' | [ravens/demos.py:35]() |
| `n` | Number of demonstration episodes to collect | 1000 | [ravens/demos.py:36]() |
| `continuous` | Whether to use continuous action space | False | [ravens/demos.py:37]() |
| `steps_per_seg` | Steps per trajectory segment for continuous mode | 3 | [ravens/demos.py:38]() |

### Seed Management and Data Quality

The system implements a deterministic seeding strategy where train seeds are even and test seeds are odd, ensuring reproducible data splits:

```python
# Train seeds are even and test seeds are odd
seed = dataset.max_seed
if seed < 0:
    seed = -1 if (task.mode == 'test') else -2
```

Only successful demonstrations (total reward > 0.99) are saved to the dataset, ensuring high-quality training data.

**Sources:** [ravens/demos.py:59-92]()

## Training Process

While the actual training script (`train.py`) is not provided in the analyzed files, the training process can be inferred from the testing infrastructure and agent architecture. Training involves loading the collected demonstrations and using them to train neural network agents through supervised learning.

### Environment and Agent Initialization

The training process follows a similar initialization pattern to demo collection and testing:

```mermaid
graph LR
    A["Task Selection"] --> B["tasks.names[task_name]"]
    C["Agent Selection"] --> D["agents.names[agent_name]"]
    E["Dataset Loading"] --> F["Dataset(data_dir)"]
    
    B --> G["Training Loop"]
    D --> G
    F --> G
    G --> H["Model Checkpoints"]
```

**Sources:** [ravens/test.py:67-80]()

## Testing and Evaluation

The `test.py` script evaluates trained agents on test episodes, measuring task completion rates and success metrics.

### Test Environment Setup

The testing system configures GPU usage and initializes the evaluation environment:

```python
# Configure which GPU to use
cfg = tf.config.experimental
gpus = cfg.list_physical_devices('GPU')
if not gpus:
    print('No GPUs detected. Running with CPU.')
else:
    cfg.set_visible_devices(gpus[FLAGS.gpu], 'GPU')
```

### Evaluation Loop

The core evaluation process loads test episodes and measures agent performance:

```mermaid
graph TD
    A["Load Test Dataset"] --> B["For Each Episode"]
    B --> C["Extract Goal State"]
    C --> D["Reset Environment"]
    D --> E["Agent Acts"]
    E --> F["Environment Steps"]
    F --> G{"Task Complete?"}
    G -->|No| E
    G -->|Yes| H["Record Results"]
    H --> I["Save Performance Metrics"]
```

The system loads each test episode, extracts the goal state from the final transition, and measures whether the agent can successfully complete the task within the maximum step limit.

**Sources:** [ravens/test.py:89-115]()

### Performance Metrics

Test results are saved as tuples containing total reward and final environment info, providing comprehensive performance data for analysis.

**Sources:** [ravens/test.py:109-115]()

## Results Visualization

The `plot.py` script processes test results and generates performance visualizations showing agent learning curves.

### Data Processing Pipeline

The visualization system processes result files and computes performance statistics:

```mermaid
graph LR
    A["Load Result Files"] --> B["Extract Rewards"]
    B --> C["Compute Mean/Std"]
    C --> D["Sort by Training Steps"]
    D --> E["Generate Plot"]
    E --> F["Save Visualization"]
```

### Performance Analysis

The plotting system computes success rates and confidence intervals across multiple test episodes:

```python
for reward, _ in data:
    rewards.append(reward)
score = np.mean(rewards)
std = np.std(rewards)
```

Results are displayed both in console output and as saved plot images showing learning curves over training steps.

**Sources:** [ravens/plot.py:41-68]()

## Complete Data Pipeline Flow

The following diagram shows the complete end-to-end data pipeline from demonstration collection to performance visualization:

```mermaid
sequenceDiagram
    participant User as "User/Researcher"
    participant Demos as "demos.py"
    participant Train as "train.py"  
    participant Test as "test.py"
    participant Plot as "plot.py"
    participant Dataset as "Dataset Storage"
    
    User->>Demos: "Collect demonstrations"
    Demos->>Dataset: "Save oracle episodes"
    
    User->>Train: "Train agent on demos"
    Train->>Dataset: "Load training data"
    Train->>Dataset: "Save model checkpoints"
    
    User->>Test: "Evaluate trained agent"
    Test->>Dataset: "Load test episodes"
    Test->>Dataset: "Load model checkpoint"
    Test->>Dataset: "Save test results"
    
    User->>Plot: "Visualize performance"
    Plot->>Dataset: "Load test results"
    Plot->>User: "Generate learning curves"
```

This pipeline enables researchers to systematically collect expert data, train learning agents, evaluate their performance, and analyze results across different tasks and algorithms.

**Sources:** [ravens/demos.py:1-96](), [ravens/test.py:1-120](), [ravens/plot.py:1-72]()

---

# Page: Demo Collection

# Demo Collection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/demos.py](ravens/demos.py)

</details>



The demo collection system generates training data by recording expert oracle demonstrations across various manipulation tasks. This system serves as the primary data source for training learning agents in Ravens, creating datasets of state-action-reward sequences that agents can learn from through imitation learning.

For information about the training process that uses this collected data, see [Training and Evaluation](#6.2).

## Purpose and Scope

The demo collection system implements a standardized pipeline for generating expert demonstrations using task-specific oracle agents. The system handles both discrete and continuous control modes, manages environment simulation, and stores successful episode trajectories in a structured dataset format. The primary entry point is the [`ravens/demos.py`](ravens/demos.py) script, which orchestrates the entire data collection process.

## Command Line Interface

The demo collection script provides several configuration options through command-line flags:

| Flag | Type | Default | Description |
|------|------|---------|-------------|
| `assets_root` | string | '.' | Root directory for asset files |
| `data_dir` | string | '.' | Directory for storing collected datasets |
| `disp` | bool | False | Enable visual display during collection |
| `shared_memory` | bool | False | Use shared memory for faster simulation |
| `task` | string | 'towers-of-hanoi' | Task name for demonstration collection |
| `mode` | string | 'train' | Collection mode (train/test) |
| `n` | integer | 1000 | Number of episodes to collect |
| `continuous` | bool | False | Use continuous control environment |
| `steps_per_seg` | integer | 3 | Steps per trajectory segment in continuous mode |

Sources: [ravens/demos.py:30-38]()

## Demo Collection System Architecture

```mermaid
graph TB
    subgraph "Command Line Interface"
        CLI["ravens/demos.py main()"]
    end
    
    subgraph "Environment Setup"
        EnvCls["Environment or ContinuousEnvironment"]
        TaskInstance["tasks.names[task_name]"]
    end
    
    subgraph "Oracle System"
        Oracle["task.oracle(env)"]
        Agent["Oracle Agent Instance"]
    end
    
    subgraph "Data Management"
        Dataset["Dataset(data_dir/task-mode)"]
        Episodes["Episode Storage"]
    end
    
    subgraph "Collection Loop"
        Reset["env.reset()"]
        Act["agent.act(obs, info)"]
        Step["env.step(act)"]
        Record["episode.append((obs, act, reward, info))"]
    end
    
    CLI --> EnvCls
    CLI --> TaskInstance
    TaskInstance --> Oracle
    Oracle --> Agent
    CLI --> Dataset
    
    EnvCls --> Reset
    Agent --> Act
    Act --> Step
    Step --> Record
    Record --> Episodes
    Episodes --> Dataset
    
    Reset --> Act
    Step --> Reset
```

Sources: [ravens/demos.py:43-93]()

## Episode Collection Process

The core data collection occurs through a structured episode loop that generates complete task demonstrations:

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant Env as "Environment"
    participant Task as "Task"
    participant Oracle as "Oracle Agent"
    participant Dataset as "Dataset"
    
    Main->>Env: "env = Environment(assets_root, disp, shared_memory, hz=480)"
    Main->>Task: "task = tasks.names[task_name](continuous=continuous)"
    Task->>Oracle: "agent = task.oracle(env, steps_per_seg)"
    Main->>Dataset: "dataset = Dataset(data_dir/task-mode)"
    
    loop "while dataset.n_episodes < n"
        Main->>Main: "seed += 2, np.random.seed(seed)"
        Main->>Env: "env.set_task(task)"
        Main->>Env: "obs = env.reset()"
        
        loop "for _ in range(max_steps)"
            Main->>Oracle: "act = agent.act(obs, info)"
            Main->>Main: "episode.append((obs, act, reward, info))"
            Main->>Env: "obs, reward, done, info = env.step(act)"
            
            alt "if done"
                Main->>Main: "break"
            end
        end
        
        Main->>Main: "episode.append((obs, None, reward, info))"
        
        alt "if total_reward > 0.99"
            Main->>Dataset: "dataset.add(seed, episode)"
        end
    end
```

Sources: [ravens/demos.py:70-92]()

## Episode Structure and Data Storage

Each collected episode consists of a sequence of timestep tuples containing:

- **Observation**: Current environment state (RGB images, depth maps, object poses)
- **Action**: Oracle-generated action (pose transformations, gripper commands)
- **Reward**: Numerical reward signal from task completion
- **Info**: Additional metadata (success flags, intermediate goals)

The system implements a success filtering mechanism where only episodes with `total_reward > 0.99` are saved to the dataset. This ensures that the training data consists entirely of successful demonstrations, which is crucial for effective imitation learning.

### Seed Management

The demo collection system uses a deterministic seeding strategy to ensure reproducible data generation:

- **Training seeds**: Even numbers (0, 2, 4, ...)  
- **Test seeds**: Odd numbers (1, 3, 5, ...)
- **Initial seed**: Determined by existing dataset size or defaults to -2 (train) / -1 (test)

Sources: [ravens/demos.py:59-63](), [ravens/demos.py:73-74]()

## Continuous vs Discrete Collection

The system supports two collection modes that affect episode structure and duration:

### Discrete Mode
- Actions represent complete pick-place or push operations
- Episodes typically contain fewer timesteps
- Each action executes a full primitive motion

### Continuous Mode  
- Actions represent incremental robot control commands
- Episodes contain significantly more timesteps due to trajectory segmentation
- `max_steps` is multiplied by `steps_per_seg * agent.num_poses` to account for finer-grained control

Sources: [ravens/demos.py:46-47](), [ravens/demos.py:65-67]()

## Integration with Training Pipeline

The collected demonstration data feeds directly into the agent training pipeline through the `Dataset` class. The dataset directory structure follows the pattern `{data_dir}/{task_name}-{mode}`, enabling organized storage and retrieval of task-specific training and test data.

The demo collection system ensures that learning agents have access to high-quality expert demonstrations across the full range of Ravens manipulation tasks, forming the foundation for successful imitation learning in robotic manipulation.

Sources: [ravens/demos.py:57](), [ravens/demos.py:92]()

---

# Page: Testing and Evaluation

# Testing and Evaluation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [ravens/plot.py](ravens/plot.py)
- [ravens/test.py](ravens/test.py)

</details>



This document covers the testing and evaluation system for trained agents in the Ravens framework. It focuses on the test execution infrastructure, performance measurement, and result analysis tools. For information about collecting demonstration data for training, see [Demo Collection](#6.1).

## Testing Framework Overview

The Ravens testing system provides a comprehensive framework for evaluating trained manipulation agents across different tasks and environments. The system is built around two primary components: the test execution engine in `ravens/test.py` and the results visualization system in `ravens/plot.py`.

### Test Execution Architecture

```mermaid
graph TB
    subgraph "Test Configuration"
        CLI["Command Line Interface<br/>FLAGS"]
        CONFIG["Test Parameters<br/>task, agent, n_demos, n_steps"]
    end
    
    subgraph "Test Environment Setup"
        ENV["Environment<br/>Environment()"]
        TASK["Task Instance<br/>tasks.names[task]()"]
        DATASET["Test Dataset<br/>dataset.Dataset()"]
    end
    
    subgraph "Agent Loading"
        AGENT["Trained Agent<br/>agents.names[agent]()"]
        WEIGHTS["Model Weights<br/>agent.load(n_steps)"]
    end
    
    subgraph "Test Execution"
        EPISODE["Episode Loop<br/>ds.n_episodes"]
        EVAL["Agent Evaluation<br/>agent.act()"]
        RESULTS["Results Collection<br/>total_reward, info"]
    end
    
    subgraph "Results Storage"
        PICKLE["Result Files<br/>.pkl format"]
        METRICS["Performance Metrics<br/>rewards, success rates"]
    end
    
    CLI --> CONFIG
    CONFIG --> ENV
    CONFIG --> TASK
    CONFIG --> DATASET
    CONFIG --> AGENT
    
    AGENT --> WEIGHTS
    ENV --> EPISODE
    TASK --> EPISODE
    DATASET --> EPISODE
    WEIGHTS --> EVAL
    
    EPISODE --> EVAL
    EVAL --> RESULTS
    RESULTS --> PICKLE
    PICKLE --> METRICS
```

Sources: [ravens/test.py:46-119]()

### Test Configuration Parameters

The testing system accepts several configuration parameters that control the evaluation process:

| Parameter | Type | Description | Default |
|-----------|------|-------------|---------|
| `task` | string | Task to evaluate on | 'hanoi' |
| `agent` | string | Agent type to test | 'transporter' |
| `n_demos` | integer | Number of training demonstrations used | 100 |
| `n_steps` | integer | Training step checkpoint to load | 40000 |
| `n_runs` | integer | Number of training runs to evaluate | 1 |
| `data_dir` | string | Directory containing test datasets | '.' |
| `root_dir` | string | Directory containing trained models | '.' |
| `gpu` | integer | GPU device to use | 0 |
| `disp` | boolean | Enable visual display | False |

Sources: [ravens/test.py:30-42]()

## Test Execution Process

The test execution follows a systematic process that loads trained agents, runs evaluation episodes, and collects performance metrics.

### Episode Evaluation Flow

```mermaid
sequenceDiagram
    participant TEST as "test.py"
    participant DS as "Test Dataset"
    participant ENV as "Environment"
    participant AGENT as "Trained Agent"
    participant TASK as "Task"
    
    TEST->>DS: "Load test episodes"
    TEST->>AGENT: "Load trained weights"
    
    loop "For each test episode"
        TEST->>DS: "load(episode_idx)"
        DS->>TEST: "episode, seed"
        TEST->>ENV: "seed(seed)"
        TEST->>ENV: "set_task(task)"
        TEST->>ENV: "reset()"
        ENV->>TEST: "initial_obs"
        
        loop "Until task completion"
            TEST->>AGENT: "act(obs, info, goal)"
            AGENT->>TEST: "action"
            TEST->>ENV: "step(action)"
            ENV->>TEST: "obs, reward, done, info"
            
            alt "Task completed"
                break
            end
        end
        
        TEST->>TEST: "Store results"
    end
    
    TEST->>TEST: "Save results to pickle"
```

Sources: [ravens/test.py:73-116]()

### Agent Loading and Initialization

The testing system dynamically loads trained agents using the agent registry:

1. **Agent Creation**: Agents are instantiated using the `agents.names` dictionary lookup [ravens/test.py:80]()
2. **Model Loading**: Trained weights are loaded from checkpoints using `agent.load(FLAGS.n_steps)` [ravens/test.py:86-87]()
3. **Seed Management**: Random seeds are set for reproducible evaluation [ravens/test.py:78-79](), [ravens/test.py:96-97]()

### Test Episode Execution

Each test episode follows this execution pattern:

1. **Episode Setup**: Load episode data and goal from test dataset [ravens/test.py:93-94]()
2. **Environment Reset**: Initialize environment with task and seed [ravens/test.py:97-99]()
3. **Action Loop**: Execute agent actions until task completion or maximum steps [ravens/test.py:102-108]()
4. **Result Collection**: Store total reward and final info for analysis [ravens/test.py:109]()

Sources: [ravens/test.py:91-109]()

## Performance Metrics and Results

The Ravens testing system collects and analyzes several key performance metrics to evaluate agent capabilities.

### Collected Metrics

The system tracks the following metrics for each test episode:

- **Total Reward**: Cumulative reward achieved during episode execution
- **Task Success**: Binary success indicator from task completion
- **Episode Info**: Detailed information about final episode state
- **Step Count**: Number of actions taken to complete the task

### Results Storage Format

Test results are stored as pickle files with the naming convention:
```
{task}-{agent}-{n_demos}-{train_run}-{n_steps}.pkl
```

Each pickle file contains a list of tuples: `(total_reward, info)` for each test episode.

Sources: [ravens/test.py:112-115]()

## Visualization and Analysis

The `ravens/plot.py` script provides comprehensive tools for analyzing and visualizing test results.

### Performance Analysis Pipeline

```mermaid
graph LR
    subgraph "Data Loading"
        FILES["Result Files<br/>.pkl files"]
        FILTER["File Filtering<br/>name matching"]
    end
    
    subgraph "Metric Extraction"
        REWARDS["Reward Extraction<br/>total_reward values"]
        STATS["Statistical Analysis<br/>mean, std calculation"]
    end
    
    subgraph "Visualization"
        CONSOLE["Console Output<br/>step-by-step results"]
        PLOT["Performance Curves<br/>utils.plot()"]
        IMAGE["Plot Images<br/>.png files"]
    end
    
    FILES --> FILTER
    FILTER --> REWARDS
    REWARDS --> STATS
    STATS --> CONSOLE
    STATS --> PLOT
    PLOT --> IMAGE
```

Sources: [ravens/plot.py:36-68]()

### Statistical Analysis

The plotting system performs comprehensive statistical analysis:

1. **Reward Aggregation**: Extracts rewards from all test episodes [ravens/plot.py:48-50]()
2. **Performance Calculation**: Computes mean performance and standard deviation [ravens/plot.py:51-52]()
3. **Training Curve Construction**: Creates performance curves over training steps [ravens/plot.py:53-54]()

### Visualization Features

The system generates several types of visualizations:

- **Learning Curves**: Performance vs training steps with error bars
- **Console Summaries**: Step-by-step performance breakdown [ravens/plot.py:55-56]()
- **Plot Images**: Saved visualization files for analysis [ravens/plot.py:66-67]()

The plotting function uses these parameters:
- **Title**: Descriptive title including agent, task, and demo count
- **Y-axis**: Testing task success percentage
- **X-axis**: Number of training steps
- **Data**: Performance curves with error bars

Sources: [ravens/plot.py:58-67]()

## Test Data Management

The testing system manages test data through a structured approach that ensures reproducible and comprehensive evaluation.

### Dataset Organization

Test datasets are organized using the following structure:
- **Location**: `{data_dir}/{task}-test/` directory
- **Format**: Standard Ravens dataset format with episodes and seeds
- **Access**: Through `dataset.Dataset` class interface

### Result File Management

Test results are systematically stored and accessed:

1. **File Naming**: Standardized naming with task, agent, and training parameters
2. **Format**: Pickle serialization for efficient storage and loading
3. **Directory Structure**: Results stored in specified root directory
4. **Version Control**: Training step information embedded in filenames

### Reproducibility Features

The system ensures reproducible testing through:

- **Seed Management**: Consistent random seed usage across test runs
- **Environment Configuration**: Standardized environment setup
- **Episode Ordering**: Deterministic test episode sequencing
- **Parameter Tracking**: Complete parameter preservation in results

Sources: [ravens/test.py:71](), [ravens/test.py:96-97](), [ravens/plot.py:43-47]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [oss_scripts/install_cuda.sh](oss_scripts/install_cuda.sh)
- [oss_scripts/run.sh](oss_scripts/run.sh)
- [requirements.txt](requirements.txt)
- [setup.py](setup.py)

</details>



This document provides comprehensive instructions for installing and configuring the Ravens framework. It covers system requirements, dependency installation, and environment setup needed to run Ravens' simulated robotic manipulation tasks and learning agents.

For information about running specific tasks or training agents after installation, see [Demo Collection](#6.1) and [Testing and Evaluation](#6.2).

## System Requirements

Ravens requires a Linux-based system with Python 3.7 and several key dependencies for computer vision, robotics simulation, and machine learning.

### Core Dependencies

| Category | Package | Version | Purpose |
|----------|---------|---------|---------|
| Physics Simulation | `pybullet` | ≥3.0.4 | Robot simulation environment |
| Deep Learning | `tensorflow` | 2.3.0 | Neural network training |
| Computer Vision | `opencv-python` | ≥4.1.2.30 | Image processing |
| Scientific Computing | `numpy` | 1.18.5 | Numerical operations |
| Visualization | `matplotlib` | ≥3.1.1 | Plotting and visualization |
| RL Framework | `gym` | 0.17.3 | Environment interface |

### Installation Dependencies Flow

```mermaid
graph TD
    subgraph "Package Definition"
        SETUP["setup.py<br/>Package Configuration"]
        REQ["requirements.txt<br/>Python Dependencies"]
    end
    
    subgraph "Core Dependencies"
        PYBULLET["pybullet>=3.0.4<br/>Physics Simulation"]
        TENSORFLOW["tensorflow==2.3.0<br/>Deep Learning"]
        OPENCV["opencv-python>=4.1.2.30<br/>Computer Vision"]
        NUMPY["numpy==1.18.5<br/>Numerical Computing"]
    end
    
    subgraph "Supporting Libraries"
        GYM["gym==0.17.3<br/>RL Interface"]
        MATPLOTLIB["matplotlib>=3.1.1<br/>Visualization"]
        SCIPY["scipy==1.4.1<br/>Scientific Computing"]
        SKLEARN["scikit-image>=0.17.2<br/>Image Processing"]
    end
    
    subgraph "System Dependencies"
        GCC["gcc<br/>C++ Compiler"]
        OPENGL["libgl1-mesa-dev<br/>OpenGL Graphics"]
        CUDA["CUDA 10.1<br/>GPU Acceleration"]
    end
    
    SETUP --> REQ
    REQ --> PYBULLET
    REQ --> TENSORFLOW
    REQ --> OPENCV
    REQ --> NUMPY
    REQ --> GYM
    REQ --> MATPLOTLIB
    REQ --> SCIPY
    REQ --> SKLEARN
    
    PYBULLET --> OPENGL
    TENSORFLOW --> CUDA
    SETUP --> GCC
```

Sources: [requirements.txt:1-14](), [setup.py:31-45]()

## Installation Methods

### Conda Installation (Recommended)

The recommended installation uses Miniconda to manage Python environments and dependencies. This approach provides better isolation and dependency management.

#### Step 1: Install Miniconda

```bash
curl -O https://repo.anaconda.com/miniconda/Miniconda3-latest-Linux-x86_64.sh
bash Miniconda3-latest-Linux-x86_64.sh -b -u
echo $'\nexport PATH=~/miniconda3/bin:"${PATH}"\n' >> ~/.profile
source ~/.profile
conda init
```

#### Step 2: Create Environment and Install Dependencies

```bash
cd ~/ravens
conda create --name ravens python=3.7 -y
conda activate ravens
sudo apt-get update
sudo apt-get -y install gcc libgl1-mesa-dev
pip install -r requirements.txt
python setup.py install --user
```

#### Step 3: GPU Acceleration (Optional)

For NVIDIA GPU acceleration with CUDA 10.1 and cuDNN 7.6.5:

```bash
./oss_scripts/install_cuda.sh  # For Ubuntu 16.04 and 18.04
conda install cudatoolkit==10.1.243 -y
conda install cudnn==7.6.5 -y
```

Sources: [README.md:32-59](), [oss_scripts/install_cuda.sh:1-37]()

### Pure pip Installation

Alternative installation method using Python virtual environments without Conda.

```bash
./oss_scripts/install_cuda.sh  # For Ubuntu 16.04 and 18.04
sudo apt install gcc libgl1-mesa-dev python3.8-venv
python3.8 -m venv ./venv
source ./venv/bin/activate
pip install -U pip
pip install scikit-build
pip install -r ./requirements.txt
export PYTHONPATH=${PWD}
```

Sources: [README.md:61-74]()

## Package Configuration

The Ravens package is defined through `setup.py` which specifies metadata, dependencies, and installation requirements.

### Setup Configuration Structure

```mermaid
graph TD
    subgraph "setup.py Configuration"
        CORE_SETUP["core.setup()<br/>Main Setup Function"]
        METADATA["Package Metadata<br/>name, version, description"]
        DEPS["install_requires<br/>Dependency List"]
        PACKAGES["find_packages()<br/>Auto-discover Modules"]
    end
    
    subgraph "Package Metadata"
        NAME["name='ravens'"]
        VERSION["version='0.1'"]
        DESC["description='PyBullet manipulation tasks'"]
        AUTHORS["author='Andy Zeng, Pete Florence...'"]
        URL["url='github.com/google-research/ravens'"]
    end
    
    subgraph "Dependency Sources"
        REQ_FILE["requirements.txt<br/>Version-pinned Dependencies"]
        INSTALL_REQ["install_requires List<br/>Setup.py Dependencies"]
    end
    
    CORE_SETUP --> METADATA
    CORE_SETUP --> DEPS
    CORE_SETUP --> PACKAGES
    
    METADATA --> NAME
    METADATA --> VERSION
    METADATA --> DESC
    METADATA --> AUTHORS
    METADATA --> URL
    
    DEPS --> INSTALL_REQ
    REQ_FILE --> INSTALL_REQ
```

Sources: [setup.py:48-59](), [setup.py:31-45]()

## Installation Verification

After installation, verify the setup by running a complete Ravens workflow from data generation through model evaluation.

### Verification Workflow

```mermaid
graph TD
    subgraph "Installation Verification Steps"
        DEMO["python ravens/demos.py<br/>Generate Demo Data"]
        TRAIN["python ravens/train.py<br/>Train Agent Model"]
        TEST["python ravens/test.py<br/>Evaluate Trained Model"]
        PLOT["python ravens/plot.py<br/>Visualize Results"]
    end
    
    subgraph "Demo Generation"
        DEMO_ARGS["--assets_root=./ravens/environments/assets/<br/>--task=block-insertion<br/>--mode=train --n=10"]
        DEMO_OUTPUT["Training data saved locally<br/>Pickled episodes"]
    end
    
    subgraph "Model Training"
        TRAIN_ARGS["--task=block-insertion<br/>--agent=transporter<br/>--n_demos=10"]
        TRAIN_OUTPUT["Model checkpoints<br/>saved to checkpoints/"]
    end
    
    subgraph "Model Evaluation"
        TEST_ARGS["--task=block-insertion<br/>--agent=transporter<br/>--n_steps=1000"]
        TEST_OUTPUT["Results saved to<br/>.pkl files"]
    end
    
    DEMO --> DEMO_ARGS
    DEMO_ARGS --> DEMO_OUTPUT
    DEMO_OUTPUT --> TRAIN
    
    TRAIN --> TRAIN_ARGS
    TRAIN_ARGS --> TRAIN_OUTPUT
    TRAIN_OUTPUT --> TEST
    
    TEST --> TEST_ARGS
    TEST_ARGS --> TEST_OUTPUT
    TEST_OUTPUT --> PLOT
```

### Basic Verification Commands

1. **Generate demonstration data:**
```bash
python ravens/demos.py --assets_root=./ravens/environments/assets/ --disp=True --task=block-insertion --mode=train --n=10
python ravens/demos.py --assets_root=./ravens/environments/assets/ --disp=True --task=block-insertion --mode=test --n=100
```

2. **Train a model:**
```bash
python ravens/train.py --task=block-insertion --agent=transporter --n_demos=10
```

3. **Evaluate the trained model:**
```bash
python ravens/test.py --assets_root=./ravens/environments/assets/ --disp=True --task=block-insertion --agent=transporter --n_demos=10 --n_steps=1000
```

4. **Visualize results:**
```bash
python ravens/plot.py --disp=True --task=block-insertion --agent=transporter --n_demos=10
```

Sources: [README.md:78-108]()

## GPU Acceleration Setup

The CUDA installation script `oss_scripts/install_cuda.sh` provides automated GPU setup for Ubuntu systems.

### CUDA Installation Process

| Ubuntu Version | CUDA Repository | Key Installation Steps |
|----------------|-----------------|------------------------|
| 18.04 | cuda-repo-ubuntu1804_10.1.105-1 | Download .deb, add key, install cuda-10-1 |
| 16.04 | cuda-repo-ubuntu1604_10.1.105-1 | Download .deb, add key, install cuda-10-1 |

The installation script performs:
1. Downloads appropriate CUDA repository package for Ubuntu version
2. Installs repository configuration via `dpkg`
3. Adds NVIDIA GPG keys for package verification
4. Installs CUDA 10.1 toolkit and libraries
5. Configures NVIDIA X server settings

Sources: [oss_scripts/install_cuda.sh:16-36]()

## Optional Components

### Tensorboard Monitoring

Track training progress with Tensorboard visualization:

```bash
python -m tensorboard.main --logdir=logs
```

### Shared Memory Mode

For improved performance, run PyBullet with shared memory:

```bash
# Terminal 1: Start PyBullet server
python3 -m pybullet_utils.runServer

# Terminal 2: Add --shared_memory flag to demos
python ravens/demos.py --assets_root=./ravens/environments/assets/ --shared_memory --task=block-insertion --mode=train --n=10
```

### Pre-trained Models and Datasets

Download official datasets and pre-trained models:

```bash
wget https://storage.googleapis.com/ravens-assets/checkpoints.zip
wget https://storage.googleapis.com/ravens-assets/block-insertion.zip
# ... additional task datasets
```

Sources: [README.md:85-127]()

## Environment Variables

Ensure proper Python path configuration for direct script execution:

```bash
export PYTHONPATH=${PWD}
```

This allows importing Ravens modules when running scripts directly without installing the package system-wide.

Sources: [README.md:73]()

---

# Page: Dependencies and Requirements

# Dependencies and Requirements

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [requirements.txt](requirements.txt)

</details>



This page provides a comprehensive breakdown of the software dependencies and system requirements for the Ravens robotic manipulation framework. It covers the Python packages required for installation, their purposes within the system architecture, and version constraints that ensure compatibility.

For installation instructions and configuration details, see [Package Installation](#7.2).

## Overview

Ravens requires a carefully curated set of dependencies to support its multi-faceted architecture spanning physics simulation, machine learning, computer vision, and robotic control. The dependency stack is designed around specific version constraints to ensure reproducible research environments and stable operation across the framework's diverse components.

## Core Dependency Categories

The Ravens framework organizes its dependencies into several functional categories, each supporting different aspects of the system architecture:

### Dependency Architecture

```mermaid
graph TB
    subgraph "Physics & Simulation"
        pybullet["pybullet>=3.0.4"]
        gym["gym==0.17.3"]
    end
    
    subgraph "Machine Learning"
        tensorflow["tensorflow==2.3.0"]
        tf_addons["tensorflow-addons==0.11.2"]
        tf_hub["tensorflow_hub==0.9.0"]
    end
    
    subgraph "Computer Vision"
        opencv["opencv-python>=4.1.2.30"]
        scikit_image["scikit-image>=0.17.2"]
    end
    
    subgraph "Mathematical Computing"
        numpy["numpy==1.18.5"]
        scipy["scipy==1.4.1"]
        transforms3d["transforms3d==0.3.1"]
    end
    
    subgraph "Visualization & Utilities"
        matplotlib["matplotlib>=3.1.1"]
        meshcat["meshcat>=0.0.18"]
        absl["absl-py>=0.7.0"]
    end
    
    pybullet --> |"Simulation Backend"| ENV[Environment System]
    gym --> |"Interface Standard"| ENV
    
    tensorflow --> |"Neural Networks"| AGENTS[Learning Agents]
    tf_addons --> |"Extended Operations"| AGENTS
    tf_hub --> |"Pretrained Models"| AGENTS
    
    opencv --> |"Image Processing"| VISION[Vision Pipeline]
    scikit_image --> |"Advanced Imaging"| VISION
    
    numpy --> |"Array Operations"| MATH[Mathematical Core]
    scipy --> |"Scientific Computing"| MATH
    transforms3d --> |"3D Transformations"| MATH
    
    matplotlib --> |"Plotting"| VIZ[Visualization]
    meshcat --> |"3D Rendering"| VIZ
    absl --> |"Flags & Logging"| UTILS[Utilities]
```

Sources: [requirements.txt:1-13]()

## Dependency Details

### Physics Simulation Dependencies

| Package | Version | Purpose |
|---------|---------|---------|
| `pybullet` | >=3.0.4 | Primary physics engine for robot simulation and collision detection |
| `gym` | ==0.17.3 | OpenAI Gym interface for reinforcement learning environments |

The `pybullet` package serves as the core physics simulation backend for all Ravens environments. It handles robot dynamics, collision detection, and physics-based object interactions. The `gym` package provides the standardized environment interface that Ravens extends for robotic manipulation tasks.

### Machine Learning Stack

| Package | Version | Purpose |
|---------|---------|---------|
| `tensorflow` | ==2.3.0 | Primary deep learning framework for neural network training |
| `tensorflow-addons` | ==0.11.2 | Extended TensorFlow operations and layers |
| `tensorflow_hub` | ==0.9.0 | Pretrained model repository access |

Ravens uses TensorFlow 2.3.0 as its primary machine learning framework, supporting various agent architectures including vision-based networks and regression models. The specific version constraint ensures compatibility with the existing model implementations and training pipelines.

### Computer Vision Processing

| Package | Version | Purpose |
|---------|---------|---------|
| `opencv-python` | >=4.1.2.30 | Image processing, camera calibration, and vision utilities |
| `scikit-image` | >=0.17.2 | Advanced image processing algorithms and transformations |

Computer vision dependencies support the vision-based agents and observation processing pipelines. OpenCV handles real-time image operations, while scikit-image provides scientific image analysis capabilities.

### System Architecture Integration

```mermaid
graph LR
    subgraph "Ravens Core Components"
        ENV["Environment<br/>(pybullet, gym)"]
        AGENTS["Agents<br/>(tensorflow stack)"]
        VISION["Vision Pipeline<br/>(opencv, scikit-image)"]
        MATH["Math Operations<br/>(numpy, scipy, transforms3d)"]
        VIZ["Visualization<br/>(matplotlib, meshcat)"]
    end
    
    subgraph "External Dependencies"
        PYBULLET["pybullet>=3.0.4"]
        GYM["gym==0.17.3"]
        TF["tensorflow==2.3.0"]
        OPENCV["opencv-python>=4.1.2.30"]
        NUMPY["numpy==1.18.5"]
        MATPLOTLIB["matplotlib>=3.1.1"]
    end
    
    PYBULLET --> ENV
    GYM --> ENV
    TF --> AGENTS
    OPENCV --> VISION
    NUMPY --> MATH
    MATPLOTLIB --> VIZ
    
    ENV --> AGENTS
    VISION --> AGENTS
    MATH --> ENV
    MATH --> AGENTS
    MATH --> VISION
```

Sources: [requirements.txt:1-13]()

## Mathematical and Scientific Computing

| Package | Version | Purpose |
|---------|---------|---------|
| `numpy` | ==1.18.5 | Fundamental array operations and linear algebra |
| `scipy` | ==1.4.1 | Scientific computing functions and optimization |
| `transforms3d` | ==0.3.1 | 3D rotation and transformation utilities |

These packages form the mathematical foundation of Ravens, handling array operations, 3D transformations, and scientific computations required for robotic manipulation planning and execution.

## Visualization and Development Tools

| Package | Version | Purpose |
|---------|---------|---------|
| `matplotlib` | >=3.1.1 | Data visualization and plotting capabilities |
| `meshcat` | >=0.0.18 | 3D visualization and robot state rendering |
| `absl-py` | >=0.7.0 | Command-line flags and logging utilities |

Visualization dependencies support the development workflow, enabling plotting of training curves, 3D scene visualization, and debugging tools throughout the Ravens framework.

## Version Constraints and Compatibility

Ravens employs strict version pinning for critical dependencies to ensure reproducible research environments:

- **Exact versions** (`==`): Used for core frameworks like TensorFlow and Gym where API compatibility is critical
- **Minimum versions** (`>=`): Used for utility libraries where backward compatibility is maintained

The TensorFlow 2.3.0 constraint is particularly important as it affects model serialization, training behavior, and GPU compatibility across the framework's neural network implementations.

## System Requirements

### Hardware Requirements
- **RAM**: Minimum 8GB, recommended 16GB+ for training large models
- **Storage**: At least 10GB free space for datasets and model checkpoints
- **GPU**: Optional but recommended NVIDIA GPU with CUDA support for TensorFlow acceleration

### Software Requirements
- **Python**: 3.6+ (compatible with TensorFlow 2.3.0)
- **Operating System**: Linux, macOS, or Windows with appropriate graphics drivers
- **Display**: X11 forwarding or native display for visualization components

Sources: [requirements.txt:1-13]()

---

# Page: Package Installation

# Package Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [setup.py](setup.py)

</details>



This document provides step-by-step instructions for installing the Ravens package and its dependencies. It covers installation from source code and verification of the installation.

For detailed information about system requirements and dependency specifications, see [Dependencies and Requirements](#7.1).

## Installation Overview

Ravens is installed as a Python package using setuptools. The package configuration is defined in [setup.py:1-60]() and includes all necessary dependencies for robotic manipulation simulation and machine learning.

### Installation Process Flow

```mermaid
flowchart TD
    A["Clone Repository"] --> B["Navigate to ravens/"]
    B --> C["Install Package"]
    C --> D["pip install -e ."]
    D --> E["setuptools.setup()"]
    E --> F["Install Dependencies"]
    F --> G["Verify Installation"]
    
    subgraph "Dependencies Installed"
        H["PyBullet Physics"]
        I["TensorFlow ML"]
        J["OpenCV Vision"]
        K["NumPy Arrays"]
        L["Matplotlib Plotting"]
    end
    
    F --> H
    F --> I
    F --> J
    F --> K
    F --> L
```

Sources: [setup.py:48-59]()

## Installation from Source

The recommended installation method is to install Ravens from source in development mode:

### Step 1: Clone the Repository

```bash
git clone https://github.com/google-research/ravens.git
cd ravens
```

### Step 2: Install the Package

Install Ravens in editable mode using pip:

```bash
pip install -e .
```

This command:
- Installs the package in development mode (`-e` flag)
- Automatically installs all dependencies listed in `install_requires`
- Makes the `ravens` package available for import
- Allows code changes to be reflected without reinstalling

Sources: [setup.py:48-59]()

## Package Dependencies

The Ravens package requires several key dependencies as specified in [setup.py:31-45]():

### Core Dependencies

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `pybullet` | ≥3.0.4 | Physics simulation engine |
| `tensorflow` | ≥2.3.0 | Machine learning framework |
| `numpy` | ≥1.18.5 | Numerical computations |
| `gym` | ≥0.17.3 | Reinforcement learning interface |
| `opencv-python` | ≥4.1.2.30 | Computer vision operations |

### Supporting Libraries

| Package | Minimum Version | Purpose |
|---------|----------------|---------|
| `matplotlib` | ≥3.1.1 | Visualization and plotting |
| `scipy` | ≥1.4.1 | Scientific computing |
| `scikit-image` | ≥0.17.2 | Image processing |
| `meshcat` | ≥0.0.18 | 3D visualization |
| `transforms3d` | ≥0.3.1 | 3D transformations |
| `tensorflow-addons` | ≥0.11.2 | Extended TensorFlow functionality |
| `tensorflow_hub` | ≥0.9.0 | Pre-trained model repository |
| `absl-py` | ≥0.7.0 | Google's Python utilities |

### Package Dependency Graph

```mermaid
graph TB
    ravens["ravens==0.1"]
    
    subgraph "Physics & Simulation"
        pybullet["pybullet>=3.0.4"]
        gym["gym>=0.17.3"]
    end
    
    subgraph "Machine Learning"
        tensorflow["tensorflow>=2.3.0"]
        tf_addons["tensorflow-addons>=0.11.2"]
        tf_hub["tensorflow_hub>=0.9.0"]
    end
    
    subgraph "Computer Vision"
        opencv["opencv-python>=4.1.2.30"]
        scikit_image["scikit-image>=0.17.2"]
    end
    
    subgraph "Scientific Computing"
        numpy["numpy>=1.18.5"]
        scipy["scipy>=1.4.1"]
        transforms3d["transforms3d>=0.3.1"]
    end
    
    subgraph "Utilities"
        matplotlib["matplotlib>=3.1.1"]
        meshcat["meshcat>=0.0.18"]
        absl["absl-py>=0.7.0"]
    end
    
    ravens --> pybullet
    ravens --> gym
    ravens --> tensorflow
    ravens --> tf_addons
    ravens --> tf_hub
    ravens --> opencv
    ravens --> scikit_image
    ravens --> numpy
    ravens --> scipy
    ravens --> transforms3d
    ravens --> matplotlib
    ravens --> meshcat
    ravens --> absl
```

Sources: [setup.py:31-45]()

## Installation Verification

After installation, verify that Ravens is correctly installed:

### Import Test

```python
import ravens
import ravens.environments
import ravens.tasks
```

### Environment Creation Test

```python
from ravens import Environment
from ravens.tasks import PlaceRedInGreen

env = Environment()
task = PlaceRedInGreen()
env.set_task(task)
```

### Check Package Metadata

The package metadata can be inspected programmatically:

```python
import ravens
print(f"Ravens version: {ravens.__version__}")  # Should show 0.1
```

Sources: [setup.py:50]()

## Virtual Environment Setup

It is recommended to install Ravens in a virtual environment to avoid dependency conflicts:

### Using venv

```bash
python -m venv ravens_env
source ravens_env/bin/activate  # On Windows: ravens_env\Scripts\activate
pip install -e .
```

### Using conda

```bash
conda create -n ravens python=3.8
conda activate ravens
pip install -e .
```

Sources: [.gitignore:1]()

## Package Configuration

The Ravens package is configured through [setup.py:48-59]() with the following key settings:

- **Name**: `ravens`
- **Version**: `0.1`
- **Author**: Andy Zeng, Pete Florence, Daniel Seita, Jonathan Tompson, Ayzaan Wahid
- **Repository**: `https://github.com/google-research/ravens`
- **License**: Apache License 2.0
- **Package Discovery**: Uses `find_packages()` to automatically detect all Python packages

The package includes all modules under the `ravens/` directory and installs them as importable Python packages.

Sources: [setup.py:48-59]()

## Troubleshooting Common Issues

### PyBullet Installation Issues

If PyBullet fails to install, ensure you have:
- C++ compiler installed
- Compatible Python version (3.6+)
- Sufficient system permissions

### TensorFlow GPU Support

For GPU acceleration, install TensorFlow GPU separately:
```bash
pip install tensorflow-gpu>=2.3.0
```

### OpenCV Issues

If OpenCV installation fails, try the headless version:
```bash
pip install opencv-python-headless>=4.1.2.30
```

Sources: [setup.py:31-45]()