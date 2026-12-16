<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · extra page Push Task · fetched 2026-11-13 -->

# Push Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/push.py](panda_gym/envs/tasks/push.py)

</details>



This page documents the Push task, one of six manipulation tasks available in panda-gym. The Push task requires the robot to push a cube object to a target position on the table without using the gripper. For an overview of all tasks, see [Tasks Reference](#4.3). For information about how tasks combine with robots to create environments, see [Core Abstractions](#3.1).

## Purpose and Scope

The Push task is a moderate-difficulty manipulation task (⭐⭐ difficulty) that tests the robot's ability to manipulate objects through contact without grasping. The agent must learn to position the end-effector to push a movable cube to a target location. This task does not require gripper control—the gripper remains in a fixed state throughout the episode.

**Key Characteristics:**
- **Difficulty:** Moderate (⭐⭐)
- **Gripper Required:** No (gripper state is blocked)
- **Episode Length:** 50 steps
- **Objects:** 1 movable cube, 1 ghost target marker
- **Goal Type:** 3D position (primarily x-y positioning on table)

## Task Overview

The Push task presents a simple but non-trivial manipulation challenge: move a cube from a random starting position to a random target position through pushing motions.

### Scene Setup

The task creates a standardized manipulation scene consisting of:

| Element | Type | Purpose | Properties |
|---------|------|---------|------------|
| Plane | Static | Ground surface | z_offset = -0.4 |
| Table | Static | Work surface | 1.1m × 0.7m × 0.4m height |
| Object (cube) | Dynamic | Manipulandum | 0.04m sides, mass = 1.0 kg, green |
| Target (cube) | Ghost | Goal visualization | 0.04m sides, semi-transparent green |

```mermaid
graph TB
    subgraph "Push Task Scene"
        PLANE["Plane<br/>(ground surface)"]
        TABLE["Table<br/>(1.1m x 0.7m x 0.4m)"]
        OBJECT["object<br/>(green cube, mass=1.0kg)<br/>0.04m sides"]
        TARGET["target<br/>(ghost cube)<br/>semi-transparent"]
        EE["Robot End-Effector<br/>(from Panda robot)"]
    end
    
    subgraph "Task Configuration"
        OBJ_RANGE["obj_xy_range<br/>default: 0.3m"]
        GOAL_RANGE["goal_xy_range<br/>default: 0.3m"]
        THRESHOLD["distance_threshold<br/>default: 0.05m"]
    end
    
    PLANE -->|"supports"| TABLE
    TABLE -->|"supports"| OBJECT
    TABLE -->|"supports"| TARGET
    EE -->|"pushes"| OBJECT
    OBJECT -.->|"move to"| TARGET
    
    OBJ_RANGE -.->|"constrains sampling"| OBJECT
    GOAL_RANGE -.->|"constrains sampling"| TARGET
    THRESHOLD -.->|"defines success"| TARGET
```

**Diagram: Push Task Scene Composition**

Sources: [panda_gym/envs/tasks/push.py:29-46]()

### Goal Specification

During each episode reset, both the object and target positions are randomly sampled within configurable ranges around the table center. The goal is defined as the 3D position of the target marker.

**Sampling Ranges (relative to table center):**
- Object initial position: ±0.15m in x and y (configurable via `obj_xy_range`)
- Goal position: ±0.15m in x and y (configurable via `goal_xy_range`)
- Z-position is fixed at `object_size / 2` (0.02m) to keep objects on the table surface

## Implementation Details

The Push task is implemented in the `Push` class, which inherits from the abstract `Task` base class.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +reset()
        +get_obs()
        +get_achieved_goal()
        +get_goal()
        +is_success()
        +compute_reward()
    }
    
    class Push {
        +reward_type: str
        +distance_threshold: float
        +object_size: float
        +goal_range_low: np.ndarray
        +goal_range_high: np.ndarray
        +obj_range_low: np.ndarray
        +obj_range_high: np.ndarray
        +__init__(sim, reward_type, distance_threshold, goal_xy_range, obj_xy_range)
        +_create_scene()
        +_sample_goal()
        +_sample_object()
        +get_obs()
        +get_achieved_goal()
        +reset()
        +is_success()
        +compute_reward()
    }
    
    Task <|-- Push
```

**Diagram: Push Class Structure**

Sources: [panda_gym/envs/core.py:159-195](), [panda_gym/envs/tasks/push.py:9-98]()

### Constructor Parameters

The `Push` class constructor accepts the following configuration parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sim` | PyBullet | Required | Simulation instance |
| `reward_type` | str | `"sparse"` | Reward function type: `"sparse"` or `"dense"` |
| `distance_threshold` | float | `0.05` | Success threshold in meters |
| `goal_xy_range` | float | `0.3` | Range for goal sampling (±range/2) |
| `obj_xy_range` | float | `0.3` | Range for object initial position sampling (±range/2) |

Sources: [panda_gym/envs/tasks/push.py:10-17]()

## Observation Space

The Push task provides a 13-dimensional observation vector that captures the complete state of the manipulated object.

### Task Observation Components

The observation returned by `Push.get_obs()` concatenates four components:

| Component | Dimensions | Description | Range |
|-----------|------------|-------------|-------|
| `object_position` | 3 | Position as (x, y, z) in world frame | Approx. [-0.5, 0.5] per axis |
| `object_rotation` | 4 | Orientation as quaternion (x, y, z, w) | [-1, 1] (normalized) |
| `object_velocity` | 3 | Linear velocity as (vx, vy, vz) | Variable |
| `object_angular_velocity` | 3 | Angular velocity as (wx, wy, wz) | Variable |

**Total Task Observation:** 13 dimensions

```mermaid
graph LR
    subgraph "Push.get_obs() Flow"
        A["sim.get_base_position('object')"]
        B["sim.get_base_rotation('object')"]
        C["sim.get_base_velocity('object')"]
        D["sim.get_base_angular_velocity('object')"]
        
        E["np.concatenate()"]
        F["observation<br/>(13D array)"]
    end
    
    A -->|"3D position"| E
    B -->|"4D quaternion"| E
    C -->|"3D velocity"| E
    D -->|"3D angular velocity"| E
    E --> F
```

**Diagram: Observation Construction**

Sources: [panda_gym/envs/tasks/push.py:48-62]()

### Full Environment Observation

When combined with the robot observation in `RobotTaskEnv`, the complete observation becomes a dictionary with three keys:

- **`observation`**: Concatenation of robot observation and task observation
- **`achieved_goal`**: Current object position (3D)
- **`desired_goal`**: Target position (3D)

The robot observation size depends on the control mode (see [Panda Robot](#4.2)). For end-effector control, the combined observation is approximately 28 dimensions (15D robot + 13D task).

Sources: [panda_gym/envs/core.py:265-274]()

## Goals and Success Criteria

The Push task uses goal-conditioned reinforcement learning with separate achieved and desired goal representations.

### Achieved Goal

The achieved goal is simply the current 3D position of the object:

```
achieved_goal = object_position  # (x, y, z)
```

Sources: [panda_gym/envs/tasks/push.py:64-66]()

### Desired Goal

The desired goal is sampled randomly at the start of each episode within the configured `goal_xy_range`:

1. Start with base position at table center: `[0.0, 0.0, object_size/2]`
2. Add uniform random noise: `noise ~ U[-goal_xy_range/2, goal_xy_range/2]` for x and y
3. Z-coordinate remains at `object_size/2` to keep target on table surface

Sources: [panda_gym/envs/tasks/push.py:74-79]()

### Success Condition

Success is determined by the Euclidean distance between achieved and desired goals:

```
success = distance(achieved_goal, desired_goal) < distance_threshold
```

The default `distance_threshold` is **0.05 meters** (5 cm).

```mermaid
graph TB
    subgraph "Success Evaluation Pipeline"
        AG["achieved_goal<br/>(object position)"]
        DG["desired_goal<br/>(target position)"]
        
        DIST["distance()<br/>Euclidean distance"]
        THRESH["distance_threshold<br/>default: 0.05m"]
        COMP["Compare:<br/>d < threshold"]
        RESULT["is_success<br/>(boolean)"]
    end
    
    AG --> DIST
    DG --> DIST
    DIST --> COMP
    THRESH --> COMP
    COMP --> RESULT
```

**Diagram: Success Determination Logic**

Sources: [panda_gym/envs/tasks/push.py:88-90](), [panda_gym/utils.py]()

## Reward Function

The Push task supports two reward function types, configurable via the `reward_type` parameter.

### Sparse Reward

With `reward_type="sparse"` (default), the agent receives:
- **0.0** if the task is successful (distance < threshold)
- **-1.0** otherwise

This creates a binary reward signal that only provides feedback upon task completion.

### Dense Reward

With `reward_type="dense"`, the agent receives:
- **-distance** where distance is the Euclidean distance to the goal

This provides continuous feedback proportional to the current distance, making the learning problem easier but potentially less sample-efficient at convergence.

### Reward Computation Logic

```mermaid
graph TB
    AG["achieved_goal"]
    DG["desired_goal"]
    RT["reward_type"]
    
    DIST["d = distance(achieved_goal, desired_goal)"]
    
    BRANCH{"reward_type?"}
    SPARSE["reward = -1.0 if d > threshold else 0.0"]
    DENSE["reward = -d"]
    
    RETURN["return reward"]
    
    AG --> DIST
    DG --> DIST
    DIST --> BRANCH
    RT --> BRANCH
    
    BRANCH -->|"sparse"| SPARSE
    BRANCH -->|"dense"| DENSE
    
    SPARSE --> RETURN
    DENSE --> RETURN
```

**Diagram: Reward Computation Flow**

Sources: [panda_gym/envs/tasks/push.py:92-97]()

## Environment Registration

The Push task is combined with the Panda robot to create four registered environment variants:

| Environment Name | Control Type | Reward Type | Episode Length |
|-----------------|--------------|-------------|----------------|
| `PandaPush-v3` | End-effector | Dense | 50 steps |
| `PandaPushDense-v3` | End-effector | Dense | 50 steps |
| `PandaPushJoints-v3` | Joint angles | Dense | 50 steps |
| `PandaPushJointsDense-v3` | Joint angles | Dense | 50 steps |

Note: Despite the naming, all Push variants currently use dense rewards by default. For sparse rewards, instantiate with `reward_type="sparse"` when creating custom environments. See [Environment Variants](#4.1) for details on the registration system.

## Task Lifecycle

The following diagram illustrates how the Push task integrates with the environment lifecycle:

```mermaid
sequenceDiagram
    participant Env as RobotTaskEnv
    participant Push as Push Task
    participant Sim as PyBullet
    
    Note over Env,Sim: Initialization Phase
    Env->>Push: __init__(sim, reward_type, ...)
    Push->>Sim: create_plane(), create_table()
    Push->>Sim: create_box("object", ...)
    Push->>Sim: create_box("target", ghost=True)
    
    Note over Env,Sim: Reset Phase
    Env->>Push: reset()
    Push->>Push: _sample_goal()
    Push->>Push: _sample_object()
    Push->>Sim: set_base_pose("target", goal)
    Push->>Sim: set_base_pose("object", object_position)
    
    Note over Env,Sim: Step Phase
    loop Each Step
        Env->>Push: get_obs()
        Push->>Sim: get_base_position("object")
        Push->>Sim: get_base_rotation("object")
        Push->>Sim: get_base_velocity("object")
        Push->>Sim: get_base_angular_velocity("object")
        Push-->>Env: observation (13D)
        
        Env->>Push: get_achieved_goal()
        Push->>Sim: get_base_position("object")
        Push-->>Env: achieved_goal (3D)
        
        Env->>Push: compute_reward(achieved_goal, desired_goal)
        Push->>Push: distance(achieved_goal, desired_goal)
        Push-->>Env: reward (float)
        
        Env->>Push: is_success(achieved_goal, desired_goal)
        Push->>Push: distance < threshold
        Push-->>Env: success (bool)
    end
```

**Diagram: Push Task Lifecycle and Method Calls**

Sources: [panda_gym/envs/core.py:276-325](), [panda_gym/envs/tasks/push.py:48-97]()

## Configuration and Customization

To create a custom Push environment with different parameters:

```python
import gymnasium as gym
from panda_gym.envs.robots.panda import Panda
from panda_gym.envs.tasks.push import Push
from panda_gym.envs.core import RobotTaskEnv
from panda_gym.pybullet import PyBullet

# Create simulation
sim = PyBullet(render_mode="human")

# Create custom task with modified parameters
task = Push(
    sim=sim,
    reward_type="sparse",          # Use sparse rewards
    distance_threshold=0.03,        # Tighter success threshold
    goal_xy_range=0.2,             # Smaller goal sampling range
    obj_xy_range=0.15              # Smaller object sampling range
)

# Create robot
robot = Panda(sim=sim, block_gripper=True, base_position=np.array([0.0, 0.0, 0.0]))

# Compose into environment
env = RobotTaskEnv(robot=robot, task=task)
```

For standard usage with registered environments, see [Basic Interaction](#5.1).

Sources: [panda_gym/envs/tasks/push.py:10-27](), [panda_gym/envs/core.py:197-264]()

## Related Tasks

- **[Reach Task](#4.3.1)**: Simpler task with no object manipulation
- **[Slide Task](#4.3.3)**: Similar pushing task but with low-friction surface dynamics
- **[PickAndPlace Task](#4.3.4)**: More complex task requiring gripper to grasp and move object
- **[Stack Task](#4.3.5)**: Most complex task involving stacking two objects
- **[Flip Task](#4.3.6)**: Task requiring orientation control with gripper

---

