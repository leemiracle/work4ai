<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/D4RL · page 5 Specialized Environments · fetched 2026-11-13 -->

# Specialized Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [d4rl/pointmaze_bullet/__init__.py](d4rl/pointmaze_bullet/__init__.py)
- [d4rl/pointmaze_bullet/bullet_maze.py](d4rl/pointmaze_bullet/bullet_maze.py)
- [scripts/check_bullet.py](scripts/check_bullet.py)

</details>



This document covers D4RL's specialized environment implementations that use alternative physics engines or provide unique functionality beyond the standard MuJoCo-based environments. The primary focus is on PyBullet-based environments, which serve as alternative implementations for locomotion and navigation tasks.

For standard locomotion environments using MuJoCo, see [Locomotion Environments](#3.1). For MuJoCo-based point maze environments, see [Locomotion Environments](#3.1).

## PyBullet Physics Engine Support

D4RL provides PyBullet-based implementations as alternatives to MuJoCo environments. PyBullet offers an open-source physics simulation that can run the same types of tasks as MuJoCo without licensing requirements.

### Supported Environment Categories

The PyBullet implementation covers two main categories:

| Category | Environment Pattern | Example IDs |
|----------|-------------------|-------------|
| Locomotion | `bullet-{robot}-{dataset}-v0` | `bullet-halfcheetah-medium-v0` |
| Navigation | `bullet-maze2d-{maze}-v0` | `bullet-maze2d-umaze-v0` |

**Bullet Locomotion Environments:**
- HalfCheetah, Walker2d, Hopper, Ant
- Dataset types: random, medium, expert, medium-replay, medium-expert

**Bullet Maze Environments:**
- Open, U-maze, Medium, Large maze configurations
- 2D point navigation tasks with sparse rewards

Sources: [scripts/check_bullet.py:8-33]()

## Bullet Maze Implementation

The bullet maze environments provide PyBullet-based 2D navigation tasks as alternatives to the MuJoCo point maze environments.

### Architecture Overview

```mermaid
graph TB
    subgraph "Bullet Maze System"
        A[MazeRobot] --> B["bullet_robot.MJCFBasedRobot"]
        C[Maze2DBulletEnv] --> D["env_bases.MJCFBaseBulletEnv"]
        C --> E["offline_env.OfflineEnv"]
        
        F["maze_model.point_maze()"] --> G["MJCF XML Generation"]
        G --> H["Temporary XML Storage"]
        H --> A
        
        I["maze_model.parse_maze()"] --> J["Maze Array Parsing"]
        J --> C
    end
    
    subgraph "Registration System"
        K["pointmaze_bullet/__init__.py"] --> L["gym.register()"]
        L --> M["bullet-maze2d-*-v0 IDs"]
    end
    
    C --> K
```

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:11-29](), [d4rl/pointmaze_bullet/bullet_maze.py:74-82]()

### MazeRobot Class

The `MazeRobot` class extends `bullet_robot.MJCFBasedRobot` to provide a PyBullet-based point agent for maze navigation.

**Key Properties:**
- **Position Access**: `qpos` property returns 2D position from `particle.get_position()[0:2]`
- **Velocity Calculation**: `qvel` computed as finite difference `(qpos - last_qpos) / dt`
- **State Representation**: 4-dimensional state combining position and velocity
- **Action Application**: Torque control via `ball_x.set_motor_torque()` and `ball_y.set_motor_torque()`

**MJCF Generation Process:**
1. Generate MJCF model using `maze_model.point_maze(maze_spec)`
2. Create MD5 hash of maze specification for unique filename
3. Store temporary XML file in `~/.d4rl/datasets/tmp_bullet_xml/`
4. Load XML model into PyBullet robot

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:11-29](), [d4rl/pointmaze_bullet/bullet_maze.py:30-72]()

### Maze2DBulletEnv Class

The main environment class inherits from both `env_bases.MJCFBaseBulletEnv` and `offline_env.OfflineEnv`, providing PyBullet physics simulation with offline dataset functionality.

```mermaid
graph LR
    subgraph "Environment Initialization"
        A["maze_spec"] --> B["MazeRobot Creation"]
        A --> C["maze_model.parse_maze()"]
        C --> D["Reset Locations"]
        C --> E["Goal Locations"]
        
        F["reward_type"] --> G["Sparse/Dense Reward"]
        H["reset_target"] --> I["Target Reset Policy"]
    end
    
    subgraph "Runtime Components"
        J["Step Loop"] --> K["Action Clipping"]
        K --> L["robot.apply_action()"]
        L --> M["scene.global_step()"]
        M --> N["Reward Calculation"]
        
        O["Reset Process"] --> P["reset_model()"]
        P --> Q["Random Location Selection"]
        Q --> R["robot.set_state()"]
    end
```

**Core Methods:**
- **step()**: Clips actions to [-1,1], applies physics simulation, calculates rewards
- **reset_model()**: Randomly selects reset location from valid maze positions
- **set_target()**: Updates goal location for reward calculation
- **reward calculation**: Supports both sparse (binary) and dense (exponential distance) rewards

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:74-104](), [d4rl/pointmaze_bullet/bullet_maze.py:120-164]()

## Environment Registration

The bullet maze environments are registered using the standard Gym registration system with maze-specific configurations.

### Registration Pattern

```mermaid
graph TB
    subgraph "Registration Configuration"
        A["MAZE_SPECS"] --> B["OPEN, U_MAZE, MEDIUM_MAZE, LARGE_MAZE"]
        C["infos.REF_MIN_SCORE"] --> D["Reference Score Lookup"]
        E["infos.REF_MAX_SCORE"] --> F["Reference Score Lookup"]
        G["infos.DATASET_URLS"] --> H["Dataset URL Lookup"]
        
        I["gym.register()"] --> J["Environment ID"]
        I --> K["Entry Point"]
        I --> L["Max Episode Steps"]
        I --> M["Kwargs Dictionary"]
        
        B --> M
        D --> M
        F --> M
        H --> M
    end
```

**Registered Environments:**

| Environment ID | Maze Spec | Max Episodes | Entry Point |
|---------------|-----------|--------------|-------------|
| `bullet-maze2d-open-v0` | `OPEN` | 150 | `Maze2DBulletEnv` |
| `bullet-maze2d-umaze-v0` | `U_MAZE` | 300 | `Maze2DBulletEnv` |
| `bullet-maze2d-medium-v0` | `MEDIUM_MAZE` | 600 | `Maze2DBulletEnv` |
| `bullet-maze2d-large-v0` | `LARGE_MAZE` | 800 | `Maze2DBulletEnv` |

**Common Configuration:**
- **Reward Type**: `sparse` (binary success/failure)
- **Reset Target**: `False` (fixed goal locations)
- **Dataset Integration**: URLs and reference scores from `infos` module

Sources: [d4rl/pointmaze_bullet/__init__.py:5-59]()

## Validation and Testing

D4RL includes comprehensive testing infrastructure for bullet environments to ensure dataset integrity and environment functionality.

### Testing Script Architecture

The `check_bullet.py` script validates all bullet environments systematically:

```mermaid
graph TB
    subgraph "Bullet Environment Testing"
        A["ENVS List"] --> B["Locomotion Environments"]
        A --> C["Maze Environments"]
        
        B --> D["bullet-halfcheetah-*-v0"]
        B --> E["bullet-walker2d-*-v0"]
        B --> F["bullet-hopper-*-v0"]
        B --> G["bullet-ant-*-v0"]
        
        C --> H["bullet-maze2d-open-v0"]
        C --> I["bullet-maze2d-umaze-v0"]
        C --> J["bullet-maze2d-medium-v0"]
        C --> K["bullet-maze2d-large-v0"]
        
        L["Test Loop"] --> M["gym.make()"]
        M --> N["env.get_dataset()"]
        N --> O["Dataset Validation"]
        O --> P["Environment Step Test"]
    end
```

**Validation Checks:**
- **Dataset Structure**: Validates presence of `observations`, `actions`, `rewards`, `terminals`
- **Array Dimensions**: Ensures consistent shapes across dataset components
- **Environment Functionality**: Tests `reset()` and `step()` methods
- **Score Normalization**: Validates `get_normalized_score()` functionality

**Test Coverage**: 33 bullet environments total (29 locomotion + 4 maze)

Sources: [scripts/check_bullet.py:8-33](), [scripts/check_bullet.py:43-61]()

## Implementation Details

### Physics Engine Integration

The bullet environments integrate PyBullet through the `pybullet_envs` framework while maintaining compatibility with D4RL's offline dataset system.

**Key Integration Points:**
- **Scene Management**: Uses `scene_abstract.SingleRobotEmptyScene` with gravity and timestep configuration
- **State Persistence**: Implements PyBullet state saving/restoration for efficient resets
- **Robot Control**: Motor torque control through PyBullet joint interfaces
- **Observation Space**: Maintains consistent observation format with MuJoCo equivalents

### File System Management

Bullet maze environments use temporary XML file generation for MJCF models:

**Storage Location**: `~/.d4rl/datasets/tmp_bullet_xml/`
**Naming Convention**: MD5 hash of maze specification string
**File Management**: Automatic directory creation and XML persistence

Sources: [d4rl/pointmaze_bullet/bullet_maze.py:14-21](), [d4rl/pointmaze_bullet/bullet_maze.py:106-107]()

---

