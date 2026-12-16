<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · extra page Slide Task · fetched 2026-11-13 -->

# Slide Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/slide.py](panda_gym/envs/tasks/slide.py)

</details>



This document describes the Slide manipulation task, one of six task types available in panda-gym. The Slide task requires the robot to push a low-friction cylindrical object across a table surface to reach a target position. This page covers the task's goal specification, observation space, success criteria, reward functions, and implementation details.

For information about other tasks, see [4.3 Tasks Reference](#4.3). For details on how tasks are combined with robots to create environments, see [3.1 Core Abstractions](#3.1). For environment variants (control types and reward types), see [4.1 Environment Variants](#4.1).

## Task Overview

The Slide task presents a manipulation challenge where the robot must move a cylindrical object with extremely low friction (`lateral_friction=0.04`) to a goal position on the table. Unlike the Push task (see [4.3.2](#4.3.2)), the low friction coefficient makes the object slide more easily, requiring careful control to avoid overshooting the target. The task does not require gripper manipulation—the robot's gripper remains blocked throughout the episode.

**Key Characteristics:**
- **Difficulty**: ⭐⭐ (Intermediate)
- **Gripper Usage**: Not required (gripper blocked)
- **Episode Length**: 50 steps
- **Object Count**: 1 (cylindrical object)
- **Goal Type**: 3D position

Sources: [panda_gym/envs/tasks/slide.py:9-18]()

## Environment Variants

The Slide task is registered as multiple gymnasium environments based on control mode and reward type:

| Environment ID | Control Mode | Reward Type |
|---------------|--------------|-------------|
| `PandaSlide-v3` | End-effector | Dense |
| `PandaSlideDense-v3` | End-effector | Dense |
| `PandaSlideSparse-v3` | End-effector | Sparse |
| `PandaSlideJoints-v3` | Joint-level | Dense |
| `PandaSlideJointsDense-v3` | Joint-level | Dense |
| `PandaSlideJointsSparse-v3` | Joint-level | Sparse |

Sources: [panda_gym/envs/tasks/slide.py:9-18]()

## Scene Composition

The Slide task creates a simulation scene consisting of a plane, table, object, and target marker. The scene is initialized once during task construction in the `_create_scene()` method.

```mermaid
graph TB
    subgraph "Physical Scene Components"
        PLANE["Plane<br/>(z_offset=-0.4)"]
        TABLE["Table<br/>(1.4m × 0.7m × 0.4m<br/>x_offset=-0.1)"]
        OBJECT["object<br/>(Cylinder)<br/>radius=0.03m<br/>height=0.03m<br/>mass=1.0kg<br/>lateral_friction=0.04<br/>color: green"]
        TARGET["target<br/>(Ghost Cylinder)<br/>radius=0.03m<br/>height=0.03m<br/>mass=0.0<br/>semi-transparent"]
    end
    
    subgraph "Spatial Hierarchy"
        PLANE -->|"supports"| TABLE
        TABLE -->|"surface for"| OBJECT
        TABLE -->|"surface for"| TARGET
    end
    
    subgraph "Configuration Parameters"
        SIZE["object_size=0.06"]
        FRICTION["lateral_friction=0.04"]
        RANGES["goal_xy_range=0.3<br/>obj_xy_range=0.3<br/>goal_x_offset=0.4"]
    end
    
    SIZE -.->|"defines"| OBJECT
    SIZE -.->|"defines"| TARGET
    FRICTION -.->|"sets"| OBJECT
    RANGES -.->|"constrains"| OBJECT
    RANGES -.->|"constrains"| TARGET
```

**Low Friction Design**: The object's lateral friction coefficient of `0.04` is significantly lower than typical values (standard friction ~0.5-1.0), making the object slide easily across the table surface. This distinguishes the Slide task from the Push task, which uses normal friction values.

Sources: [panda_gym/envs/tasks/slide.py:30-50]()

## Observation Space

The Slide task provides observations about the object's state, including position, rotation, velocities, and angular velocities. These observations are concatenated with robot observations by the `RobotTaskEnv` to form the complete observation.

### Task Observation Components

The `get_obs()` method returns a 13-dimensional vector:

| Component | Dimensions | Description | Source Method |
|-----------|-----------|-------------|---------------|
| Object Position | 3 | (x, y, z) coordinates | `sim.get_base_position("object")` |
| Object Rotation | 4 | Quaternion (x, y, z, w) | `sim.get_base_rotation("object")` |
| Object Velocity | 3 | Linear velocity (vx, vy, vz) | `sim.get_base_velocity("object")` |
| Object Angular Velocity | 3 | Angular velocity (wx, wy, wz) | `sim.get_base_angular_velocity("object")` |

**Total Task Observation Size**: 13 dimensions

```mermaid
graph LR
    subgraph "Slide.get_obs() - Line 52-66"
        GET_POS["sim.get_base_position('object')"]
        GET_ROT["sim.get_base_rotation('object')"]
        GET_VEL["sim.get_base_velocity('object')"]
        GET_ANG["sim.get_base_angular_velocity('object')"]
        
        GET_POS -->|"3D"| CONCAT["np.concatenate"]
        GET_ROT -->|"4D"| CONCAT
        GET_VEL -->|"3D"| CONCAT
        GET_ANG -->|"3D"| CONCAT
        
        CONCAT -->|"13D vector"| OBS["observation"]
    end
```

Sources: [panda_gym/envs/tasks/slide.py:52-66]()

### Complete Environment Observation

The `RobotTaskEnv` combines task observations with robot observations and goal information into a dictionary observation space:

```python
observation = {
    "observation": np.concatenate([robot_obs, task_obs]),  # Robot state + task state
    "achieved_goal": object_position,  # Current object position (3D)
    "desired_goal": goal_position       # Target position (3D)
}
```

This goal-conditioned observation structure enables compatibility with Hindsight Experience Replay (HER). See [6.1 Stable-Baselines3 Integration](#6.1) for training details.

Sources: [panda_gym/envs/core.py:265-274](), [panda_gym/envs/tasks/slide.py:52-66]()

## Goal Specification

Goals in the Slide task are 3D positions on the table surface where the object should be moved. Both the goal location and the object's initial position are randomized at the start of each episode.

### Goal Sampling

```mermaid
graph TB
    subgraph "Slide.reset() - Line 72-76"
        RESET_START["reset()"]
        RESET_START --> SAMPLE_GOAL["_sample_goal()"]
        RESET_START --> SAMPLE_OBJ["_sample_object()"]
        
        SAMPLE_GOAL --> SET_TARGET["sim.set_base_pose('target', goal, ...)"]
        SAMPLE_OBJ --> SET_OBJECT["sim.set_base_pose('object', position, ...)"]
    end
    
    subgraph "Goal Sampling Logic - Line 78-83"
        BASE_GOAL["base = [0, 0, object_size/2]"]
        GOAL_NOISE["noise ~ Uniform(goal_range_low, goal_range_high)"]
        
        BASE_GOAL --> ADD_NOISE["goal = base + noise"]
        GOAL_NOISE --> ADD_NOISE
        
        RANGE_LOW["goal_range_low = [-0.15 + 0.4, -0.15, 0]"]
        RANGE_HIGH["goal_range_high = [0.15 + 0.4, 0.15, 0]"]
        
        RANGE_LOW -.->|"defines"| GOAL_NOISE
        RANGE_HIGH -.->|"defines"| GOAL_NOISE
    end
    
    subgraph "Object Sampling Logic - Line 85-90"
        BASE_OBJ["base = [0, 0, object_size/2]"]
        OBJ_NOISE["noise ~ Uniform(obj_range_low, obj_range_high)"]
        
        BASE_OBJ --> ADD_OBJ_NOISE["object_pos = base + noise"]
        OBJ_NOISE --> ADD_OBJ_NOISE
        
        OBJ_LOW["obj_range_low = [-0.15, -0.15, 0]"]
        OBJ_HIGH["obj_range_high = [0.15, 0.15, 0]"]
        
        OBJ_LOW -.->|"defines"| OBJ_NOISE
        OBJ_HIGH -.->|"defines"| OBJ_NOISE
    end
```

**Goal Positioning**: Goals are sampled from a 0.3m × 0.3m square region centered at `(0.4, 0.0)` on the table, with a deliberate x-offset (`goal_x_offset=0.4`) that typically places the goal away from the object's initial position. This offset increases task difficulty by requiring non-trivial pushing maneuvers.

**Object Positioning**: The object is initially placed within a 0.3m × 0.3m square centered at the table origin `(0.0, 0.0)`.

Sources: [panda_gym/envs/tasks/slide.py:72-90]()

### Achieved Goal

The achieved goal is the object's current 3D position, extracted by `get_achieved_goal()`:

```python
achieved_goal = sim.get_base_position("object")  # Returns (x, y, z)
```

Sources: [panda_gym/envs/tasks/slide.py:68-70]()

## Success Criteria

The task is considered successful when the Euclidean distance between the object's position (achieved goal) and the target position (desired goal) is below a threshold.

```mermaid
graph LR
    subgraph "Slide.is_success() - Line 92-94"
        ACHIEVED["achieved_goal<br/>(object position)"]
        DESIRED["desired_goal<br/>(target position)"]
        
        ACHIEVED --> DIST["distance(achieved, desired)"]
        DESIRED --> DIST
        
        DIST --> COMPARE["d < distance_threshold"]
        THRESHOLD["distance_threshold = 0.05"] -.->|"parameter"| COMPARE
        
        COMPARE -->|"True/False"| SUCCESS["is_success"]
    end
```

**Distance Threshold**: The default threshold is `0.05` meters (5 cm). The object must be within this radius of the target to be considered successfully positioned.

**Distance Function**: The `distance()` utility function computes the Euclidean distance:
```python
distance = np.linalg.norm(achieved_goal - desired_goal, axis=-1)
```

Sources: [panda_gym/envs/tasks/slide.py:92-94](), [panda_gym/utils.py]()

## Reward Function

The Slide task supports both sparse and dense reward types, configured via the `reward_type` parameter during initialization.

### Reward Computation Logic

```mermaid
graph TB
    subgraph "Slide.compute_reward() - Line 96-101"
        START["compute_reward(achieved_goal, desired_goal, info)"]
        START --> CALC_DIST["d = distance(achieved_goal, desired_goal)"]
        
        CALC_DIST --> CHECK_TYPE{"reward_type?"}
        
        CHECK_TYPE -->|"'sparse'"| SPARSE["d > threshold ?"]
        CHECK_TYPE -->|"'dense'"| DENSE["reward = -d"]
        
        SPARSE -->|"True"| RETURN_NEG1["return -1.0"]
        SPARSE -->|"False"| RETURN_ZERO["return 0.0"]
        
        DENSE --> RETURN_DIST["return -d"]
    end
```

### Sparse Reward

The sparse reward provides binary feedback:
- **Reward = 0.0**: Success (distance ≤ threshold)
- **Reward = -1.0**: Failure (distance > threshold)

This reward structure encourages techniques like Hindsight Experience Replay (HER) to learn from failed attempts by relabeling goals.

### Dense Reward

The dense reward provides continuous feedback proportional to the distance:
- **Reward = -d**: Where `d` is the Euclidean distance to the goal
- The reward approaches 0 as the object approaches the target
- The reward becomes more negative as the object moves farther away

Sources: [panda_gym/envs/tasks/slide.py:96-101]()

## Task Lifecycle

The following diagram illustrates how the `Slide` task methods are invoked during environment interaction:

```mermaid
sequenceDiagram
    participant Env as RobotTaskEnv
    participant Slide as Slide Task
    participant Sim as PyBullet
    
    Note over Env,Sim: Initialization Phase
    Env->>Slide: __init__(sim, reward_type, ...)
    Slide->>Sim: _create_scene()
    Sim-->>Slide: Scene created
    
    Note over Env,Sim: Reset Phase
    Env->>Slide: reset()
    Slide->>Slide: _sample_goal()
    Slide->>Slide: _sample_object()
    Slide->>Sim: set_base_pose("target", goal, ...)
    Slide->>Sim: set_base_pose("object", position, ...)
    
    Note over Env,Sim: Step Phase (repeated)
    Env->>Slide: get_obs()
    Slide->>Sim: get_base_position("object")
    Slide->>Sim: get_base_rotation("object")
    Slide->>Sim: get_base_velocity("object")
    Slide->>Sim: get_base_angular_velocity("object")
    Sim-->>Slide: state vectors
    Slide-->>Env: observation (13D)
    
    Env->>Slide: get_achieved_goal()
    Slide->>Sim: get_base_position("object")
    Sim-->>Slide: position (3D)
    Slide-->>Env: achieved_goal (3D)
    
    Env->>Slide: is_success(achieved_goal, desired_goal)
    Slide->>Slide: distance(achieved_goal, desired_goal)
    Slide-->>Env: success (bool)
    
    Env->>Slide: compute_reward(achieved_goal, desired_goal, info)
    Slide->>Slide: distance(achieved_goal, desired_goal)
    Slide-->>Env: reward (float)
```

Sources: [panda_gym/envs/tasks/slide.py:1-102](), [panda_gym/envs/core.py:197-346]()

## Difficulty and Training Considerations

The Slide task has a difficulty rating of ⭐⭐ (intermediate), positioned between simple tasks like Reach and more complex tasks like PickAndPlace.

### Challenge Factors

1. **Low Friction Dynamics**: The object's lateral friction coefficient (`0.04`) makes it slide easily, requiring precise control to avoid overshooting or undershooting the target.

2. **Goal Offset**: Goals are typically offset from the object's initial position by approximately 0.4m in the x-direction, requiring the robot to execute non-trivial pushing trajectories.

3. **Velocity Control**: Unlike static positioning tasks, successfully sliding requires managing the object's momentum. The observation includes velocity information to help the agent predict and control the object's motion.

4. **No Gripper**: The gripper remains blocked, so the agent must push the object using the robot's end-effector or arm links.

### Comparison with Push Task

| Aspect | Slide Task | Push Task |
|--------|-----------|-----------|
| Friction | Very low (0.04) | Normal (~1.0) |
| Dynamics | Object slides easily | Object resists motion |
| Control Challenge | Prevent overshooting | Overcome static friction |
| Episode Length | 50 steps | 50 steps |
| Difficulty | ⭐⭐ | ⭐⭐ |

See [4.3.2 Push Task](#4.3.2) for detailed comparison.

### Training Recommendations

- **Algorithm**: DDPG, TD3, or SAC with Hindsight Experience Replay (HER)
- **Reward Type**: Start with sparse rewards + HER; switch to dense for fine-tuning
- **Episode Length**: Default 50 steps is usually sufficient
- **Buffer Size**: Large replay buffer (≥100K) recommended for HER

See [6.1 Stable-Baselines3 Integration](#6.1) and [6.3 Training Examples](#6.3) for implementation details.

Sources: [panda_gym/envs/tasks/slide.py:1-102]()

## Implementation Reference

### Class Structure

```
Task (ABC)
└── Slide
    ├── __init__(sim, reward_type, distance_threshold, ...)
    ├── _create_scene()
    ├── reset()
    ├── _sample_goal()
    ├── _sample_object()
    ├── get_obs()
    ├── get_achieved_goal()
    ├── is_success(achieved_goal, desired_goal, info)
    └── compute_reward(achieved_goal, desired_goal, info)
```

### Key Parameters

| Parameter | Default | Description |
|-----------|---------|-------------|
| `reward_type` | `"sparse"` | Reward function type: `"sparse"` or `"dense"` |
| `distance_threshold` | `0.05` | Success threshold in meters |
| `goal_xy_range` | `0.3` | Size of goal sampling region (meters) |
| `goal_x_offset` | `0.4` | X-offset for goal region center (meters) |
| `obj_xy_range` | `0.3` | Size of object sampling region (meters) |
| `object_size` | `0.06` | Diameter of cylindrical object (meters) |
| `lateral_friction` | `0.04` | Object-table friction coefficient |

Sources: [panda_gym/envs/tasks/slide.py:10-26]()

### File Location

- **Implementation**: [panda_gym/envs/tasks/slide.py:1-102]()
- **Base Class**: [panda_gym/envs/core.py:159-195]()
- **Integration**: [panda_gym/envs/panda/__init__.py]()

For information on creating custom tasks based on the `Task` interface, see [7.1 Creating Custom Tasks](#7.1).

---

