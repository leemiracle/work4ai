<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · extra page Flip Task · fetched 2026-11-13 -->

# Flip Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/flip.py](panda_gym/envs/tasks/flip.py)

</details>



This document describes the Flip task implementation, which challenges a robotic agent to manipulate a cube to match a target orientation. This is one of six manipulation tasks available in panda-gym and focuses specifically on orientation control using quaternion representations.

For information about the overall task system and common patterns, see [Tasks Reference](#4.3). For details about the Panda robot that performs this task, see [Panda Robot](#4.2). For training examples on this task, see [Training Examples](#6.3).

## Overview

The Flip task requires the agent to grasp and rotate a cube object to match a randomly sampled target orientation. Unlike position-based tasks (Reach, Push, Slide) that focus on moving objects to target locations, the Flip task evaluates success based on rotational alignment using quaternion distance metrics.

**Key Characteristics:**
- **Difficulty**: ⭐⭐⭐ (Medium-Hard)
- **Gripper Requirement**: Yes - the agent must grasp and manipulate the cube
- **Episode Length**: 50 steps
- **Primary Challenge**: Orientation control and manipulation dexterity
- **Control Type**: Supports both end-effector and joint-level control modes
- **Reward Types**: Sparse (binary success) or dense (continuous distance)

The task is implemented in the `Flip` class at [panda_gym/envs/tasks/flip.py:11-91]().

Sources: [panda_gym/envs/tasks/flip.py:11-91]()

## Task Comparison Matrix

| Task Feature | Reach | Push | Slide | PickAndPlace | Stack | **Flip** |
|--------------|-------|------|-------|--------------|-------|----------|
| Gripper Used | No | No | No | Yes | Yes | **Yes** |
| Objects | 0 | 1 | 1 | 1 | 2 | **1** |
| Goal Type | Position | Position | Position | Position | Position | **Orientation** |
| Goal Dimension | 3D | 3D | 3D | 3D | 3D | **4D (quat)** |
| Episode Steps | 50 | 50 | 50 | 50 | 100 | **50** |
| Distance Metric | Euclidean | Euclidean | Euclidean | Euclidean | Euclidean | **Angle** |

Sources: [panda_gym/envs/tasks/flip.py:11-91](), High-level system diagrams

## Scene Configuration

The Flip task creates a manipulation scene with a textured cube that must be flipped to match a semi-transparent ghost target cube.

```mermaid
graph TB
    subgraph Scene["Scene Layout"]
        Plane["Plane<br/>z = -0.4"]
        Table["Table<br/>1.1m × 0.7m × 0.4m<br/>x_offset = -0.3"]
        Object["Object Cube<br/>size = 0.04m<br/>mass = 1.0kg<br/>texture = colored_cube.png"]
        Target["Target Ghost Cube<br/>size = 0.04m<br/>mass = 0.0kg<br/>rgba = [1,1,1,0.5]<br/>shows goal orientation"]
        Robot["Panda Robot<br/>7-DOF arm + gripper"]
    end
    
    Plane -->|"supports"| Table
    Table -->|"on surface"| Object
    Object -.->|"must match"| Target
    Robot -->|"manipulates"| Object
    
    subgraph Initialization["Object Initialization"]
        ObjPos["Object Position<br/>x,y ∈ [-0.15, 0.15]<br/>z = 0.02 (on table)"]
        ObjRot["Object Rotation<br/>Initially: [0, 0, 0]<br/>(euler angles)"]
        TargetPos["Target Position<br/>Fixed: [0, 0, 0.06]"]
        TargetRot["Target Rotation<br/>Random quaternion<br/>via scipy.Rotation"]
    end
```

**Scene Creation Process:**

The `_create_scene()` method at [panda_gym/envs/tasks/flip.py:28-47]() sets up:

1. **Plane**: Ground plane at z=-0.4 for stability
2. **Table**: Workspace surface (1.1m × 0.7m × 0.4m) offset at x=-0.3
3. **Object Cube**: 0.04m cube with mass=1.0kg and colored texture at [panda_gym/envs/tasks/flip.py:32-38]()
4. **Target Cube**: Ghost cube (mass=0.0, semi-transparent) showing goal orientation at [panda_gym/envs/tasks/flip.py:39-47]()

**Randomization:**

At episode reset, `_sample_object()` [panda_gym/envs/tasks/flip.py:73-79]() randomizes the object's starting position within a 0.3m × 0.3m workspace centered at the origin, while keeping the object initially upright (zero rotation).

Sources: [panda_gym/envs/tasks/flip.py:28-79]()

## Goal Definition and Representation

The Flip task defines goals in **orientation space** rather than position space, using quaternion representation for mathematical convenience and to avoid gimbal lock.

```mermaid
graph LR
    subgraph Goal["Goal Sampling"]
        Random["scipy.spatial.transform<br/>Rotation.random()"]
        Quat["Quaternion [x,y,z,w]<br/>4D unit vector"]
        Visual["Ghost Target Cube<br/>rendered at fixed position<br/>with goal orientation"]
    end
    
    subgraph Achievement["Achieved Goal"]
        ObjState["Object Rotation<br/>sim.get_base_rotation"]
        ObjQuat["Object Quaternion [x,y,z,w]<br/>4D unit vector"]
    end
    
    subgraph Success["Success Evaluation"]
        AngleDist["angle_distance()<br/>quaternion distance metric"]
        Threshold["distance_threshold<br/>default = 0.2 radians<br/>≈ 11.5 degrees"]
        Result["is_success<br/>True if distance < threshold"]
    end
    
    Random --> Quat
    Quat --> Visual
    Quat --> Success
    ObjState --> ObjQuat
    ObjQuat --> Success
    AngleDist --> Result
    Threshold --> Result
```

**Goal Sampling:**

The `_sample_goal()` method at [panda_gym/envs/tasks/flip.py:68-71]() generates a uniformly random rotation quaternion using `scipy.spatial.transform.Rotation.random()`. This ensures goals are evenly distributed across all possible 3D orientations.

**Goal Space:**
- **Type**: 4D quaternion `[x, y, z, w]`
- **Range**: Unit quaternion (magnitude = 1)
- **Distribution**: Uniform over SO(3) rotation group

**Distance Metric:**

Success is evaluated using the `angle_distance()` utility function [panda_gym/utils.py]() which computes the geodesic distance between two quaternions. The default threshold is 0.2 radians (approximately 11.5 degrees), defined at [panda_gym/envs/tasks/flip.py:16]().

Sources: [panda_gym/envs/tasks/flip.py:68-71](), [panda_gym/envs/tasks/flip.py:81-83]()

## Observation Space Structure

The Flip task provides a 13-dimensional observation vector capturing the complete state of the manipulated object.

```mermaid
graph TB
    subgraph Observation["Full Observation Dictionary"]
        Obs["observation<br/>(robot_obs + task_obs)"]
        Achieved["achieved_goal<br/>(4D quaternion)"]
        Desired["desired_goal<br/>(4D quaternion)"]
    end
    
    subgraph TaskObs["Task Observation (13D)"]
        Pos["object_position<br/>[x, y, z]<br/>3D vector"]
        Rot["object_rotation<br/>[qx, qy, qz, qw]<br/>4D quaternion"]
        Vel["object_velocity<br/>[vx, vy, vz]<br/>3D vector"]
        AngVel["object_angular_velocity<br/>[wx, wy, wz]<br/>3D vector"]
    end
    
    subgraph RobotObs["Robot Observation"]
        PandaState["See Panda Robot page<br/>End-effector pose + gripper"]
    end
    
    Obs --> RobotObs
    Obs --> TaskObs
    TaskObs --> Pos
    TaskObs --> Rot
    TaskObs --> Vel
    TaskObs --> AngVel
    Achieved --> Rot
    Desired -.->|"from goal"| Achieved
```

**Task Observation Breakdown:**

The `get_obs()` method at [panda_gym/envs/tasks/flip.py:49-56]() returns a 13D vector:

| Component | Dimensions | Source | Description |
|-----------|------------|--------|-------------|
| Position | 3 | `sim.get_base_position("object")` | Object center of mass (x, y, z) |
| Rotation | 4 | `sim.get_base_rotation("object", "quaternion")` | Orientation as quaternion (qx, qy, qz, qw) |
| Velocity | 3 | `sim.get_base_velocity("object")` | Linear velocity (vx, vy, vz) |
| Angular Velocity | 3 | `sim.get_base_angular_velocity("object")` | Rotational velocity (wx, wy, wz) |

**Achieved Goal:**

The `get_achieved_goal()` method at [panda_gym/envs/tasks/flip.py:58-60]() extracts only the 4D quaternion representing the current object orientation. This is compared against the desired goal during reward computation.

**Goal-Conditioned Structure:**

As with all panda-gym tasks, observations follow the goal-conditioned format required by Hindsight Experience Replay (HER):
- `observation`: Concatenation of robot state and task observations
- `achieved_goal`: Current object orientation (4D quaternion)
- `desired_goal`: Target orientation (4D quaternion)

Sources: [panda_gym/envs/tasks/flip.py:49-60](), [panda_gym/envs/core.py:265-274]()

## Success Criteria

Success in the Flip task is determined by angular distance between the achieved and desired quaternion orientations.

```mermaid
graph LR
    subgraph Input["Inputs"]
        Achieved["achieved_goal<br/>object quaternion"]
        Desired["desired_goal<br/>target quaternion"]
    end
    
    subgraph Computation["angle_distance Function"]
        Multiply["quaternion multiplication<br/>q_achieved * q_desired^(-1)"]
        Extract["extract rotation angle<br/>from resulting quaternion"]
        Angle["angular distance<br/>in radians"]
    end
    
    subgraph Decision["Success Check"]
        Threshold["distance_threshold<br/>0.2 radians"]
        Compare["distance < threshold"]
        Success["is_success<br/>boolean result"]
    end
    
    Achieved --> Multiply
    Desired --> Multiply
    Multiply --> Extract
    Extract --> Angle
    Angle --> Compare
    Threshold --> Compare
    Compare --> Success
```

**Success Method:**

The `is_success()` method at [panda_gym/envs/tasks/flip.py:81-83]() evaluates:

```python
d = angle_distance(achieved_goal, desired_goal)
return np.array(d < self.distance_threshold, dtype=bool)
```

**Angle Distance Computation:**

The `angle_distance()` function [panda_gym/utils.py]() computes the geodesic distance on the quaternion manifold. This metric correctly handles:
- Quaternion double-cover (q and -q represent same rotation)
- Shortest path on SO(3) rotation group
- Range: [0, π] radians

**Default Threshold:**

The default `distance_threshold = 0.2` radians (≈11.5 degrees) is set at [panda_gym/envs/tasks/flip.py:16](). This threshold can be customized at task initialization.

**Success Characteristics:**
- Metric is **rotation-invariant** - only relative orientation matters
- Does not consider object position (unlike PickAndPlace)
- More forgiving than exact matching due to 11.5° tolerance
- Task terminates immediately upon success

Sources: [panda_gym/envs/tasks/flip.py:81-83](), [panda_gym/envs/tasks/flip.py:12-18]()

## Reward Function

The Flip task supports two reward computation modes: sparse and dense. Both use the angular distance metric but provide different reward signals.

```mermaid
graph TB
    subgraph Inputs["Reward Inputs"]
        AG["achieved_goal"]
        DG["desired_goal"]
        Info["info dict"]
        Type["reward_type<br/>'sparse' or 'dense'"]
    end
    
    subgraph Computation["Reward Computation"]
        Dist["d = angle_distance<br/>(achieved_goal, desired_goal)"]
    end
    
    subgraph Sparse["Sparse Reward"]
        Check1["d > distance_threshold"]
        Reward1["reward = -1.0<br/>if not success<br/>0.0 if success"]
    end
    
    subgraph Dense["Dense Reward"]
        Continuous["reward = -d<br/>(negative distance)"]
        Range["range: [-π, 0]<br/>0 when perfectly aligned"]
    end
    
    AG --> Dist
    DG --> Dist
    Dist --> Check1
    Dist --> Continuous
    Type -.->|"if 'sparse'"| Sparse
    Type -.->|"if 'dense'"| Dense
```

**Reward Method:**

The `compute_reward()` method at [panda_gym/envs/tasks/flip.py:85-90]() implements:

```python
d = angle_distance(achieved_goal, desired_goal)
if self.reward_type == "sparse":
    return -np.array(d > self.distance_threshold, dtype=np.float32)
else:
    return -d.astype(np.float32)
```

**Sparse Reward:**
- Returns `-1.0` if angular distance exceeds threshold (failure)
- Returns `0.0` if within threshold (success)
- **Pros**: Clear binary signal, matches typical RL benchmarks
- **Cons**: No gradient for learning, requires HER or exploration strategies

**Dense Reward:**
- Returns negative angular distance: `reward = -d`
- Range: `[-π, 0]` where 0 is perfect alignment
- **Pros**: Continuous gradient guides learning, easier optimization
- **Cons**: May be harder to interpret, scale differs from sparse

**Reward Type Selection:**

The reward type is specified at task initialization [panda_gym/envs/tasks/flip.py:15]() and propagates through environment variants (e.g., `PandaFlip-v3` uses sparse, `PandaFlipDense-v3` uses dense).

Sources: [panda_gym/envs/tasks/flip.py:85-90](), [panda_gym/envs/tasks/flip.py:12-18]()

## Task Lifecycle and Key Methods

```mermaid
sequenceDiagram
    participant Env as RobotTaskEnv
    participant Flip as Flip Task
    participant Sim as PyBullet
    participant Utils as scipy.Rotation
    
    Note over Env,Utils: Initialization
    Env->>Flip: __init__(sim, reward_type, distance_threshold)
    Flip->>Sim: _create_scene()
    Sim-->>Flip: plane, table, object, target created
    
    Note over Env,Utils: Episode Reset
    Env->>Flip: reset()
    Flip->>Utils: _sample_goal() → random quaternion
    Utils-->>Flip: goal quaternion
    Flip->>Flip: _sample_object() → random position
    Flip->>Sim: set_base_pose("target", position, goal)
    Flip->>Sim: set_base_pose("object", position, rotation)
    
    Note over Env,Utils: During Episode
    loop Each Step
        Env->>Flip: get_obs()
        Flip->>Sim: get_base_position/rotation/velocity("object")
        Sim-->>Flip: 13D observation
        
        Env->>Flip: get_achieved_goal()
        Flip->>Sim: get_base_rotation("object", "quaternion")
        Sim-->>Flip: 4D quaternion
        
        Env->>Flip: is_success(achieved, desired)
        Flip->>Flip: angle_distance(achieved, desired)
        Flip-->>Env: bool (distance < threshold)
        
        Env->>Flip: compute_reward(achieved, desired)
        Flip->>Flip: angle_distance(achieved, desired)
        Flip-->>Env: scalar reward
    end
```

**Key Methods Overview:**

| Method | Location | Purpose |
|--------|----------|---------|
| `__init__` | [11-26]() | Initialize task parameters and create scene |
| `_create_scene` | [28-47]() | Instantiate plane, table, object, and target cubes |
| `reset` | [62-66]() | Sample new goal and object position for episode |
| `_sample_goal` | [68-71]() | Generate random target orientation quaternion |
| `_sample_object` | [73-79]() | Randomize object starting position |
| `get_obs` | [49-56]() | Return 13D task observation vector |
| `get_achieved_goal` | [58-60]() | Extract current object orientation |
| `is_success` | [81-83]() | Check if orientation matches goal within threshold |
| `compute_reward` | [85-90]() | Calculate sparse or dense reward based on distance |

**Parameter Configuration:**

The task accepts three initialization parameters at [panda_gym/envs/tasks/flip.py:12-18]():
- `reward_type`: "sparse" or "dense" (default: "sparse")
- `distance_threshold`: Success threshold in radians (default: 0.2)
- `obj_xy_range`: Workspace size for object sampling (default: 0.3m)

Sources: [panda_gym/envs/tasks/flip.py:11-91]()

## Implementation Details

### Object and Target Configuration

The Flip task creates two visually identical cubes with distinct physical properties:

**Object Cube** [panda_gym/envs/tasks/flip.py:32-38]():
- Size: 0.04m (4cm) per side
- Mass: 1.0 kg (physical object)
- Texture: `colored_cube.png` for visual distinction
- Position: Randomized on table surface
- Rotation: Initially upright, agent must flip

**Target Cube** [panda_gym/envs/tasks/flip.py:39-47]():
- Size: 0.04m (identical to object)
- Mass: 0.0 kg (ghost object, no physics)
- RGBA: `[1.0, 1.0, 1.0, 0.5]` (semi-transparent white)
- Position: Fixed at `[0, 0, 3*object_size/2]` (elevated)
- Rotation: Shows desired goal orientation
- Ghost flag: `True` (no collision detection)

### Workspace Randomization

The `_sample_object()` method [panda_gym/envs/tasks/flip.py:73-79]() randomizes initial placement:

```
object_position = [0, 0, object_size/2] + uniform([-0.15, -0.15, 0], [0.15, 0.15, 0])
object_rotation = [0, 0, 0]  # Euler angles
```

- X, Y randomized within ±15cm centered workspace
- Z fixed at half object height (on table surface)  
- Initial rotation always upright (no initial randomization)
- Ensures object starts in graspable, stable configuration

### Quaternion Handling

The task uses quaternions throughout for orientation representation:

1. **Generation**: `scipy.spatial.transform.Rotation.random()` ensures uniform sampling over SO(3)
2. **Storage**: PyBullet stores rotations as quaternions `[x, y, z, w]`
3. **Distance**: Custom `angle_distance()` function handles quaternion double-cover
4. **Observation**: Quaternion included in 13D observation vector

This avoids gimbal lock and singularities that occur with Euler angles, critical for arbitrary orientations.

Sources: [panda_gym/envs/tasks/flip.py:32-79]()

## Usage Examples

### Creating Flip Environments

The Flip task is exposed through registered gymnasium environments with different configurations:

```python
import gymnasium as gym

# Sparse reward, end-effector control
env = gym.make("PandaFlip-v3", render_mode="human")

# Dense reward, end-effector control  
env = gym.make("PandaFlipDense-v3")

# Sparse reward, joint-level control
env = gym.make("PandaFlipJoints-v3")

# Dense reward, joint-level control
env = gym.make("PandaFlipJointsDense-v3")
```

For details on control modes and reward types, see [Environment Variants](#4.1).

### Observation Inspection

```python
obs, info = env.reset()

# Dictionary with three keys
robot_and_task_obs = obs["observation"]  # Robot state + 13D task obs
achieved_orientation = obs["achieved_goal"]  # Current object quaternion (4D)
desired_orientation = obs["desired_goal"]  # Target quaternion (4D)

# Task observation components (last 13 dimensions of observation)
task_obs = robot_and_task_obs[-13:]
object_pos = task_obs[0:3]      # [x, y, z]
object_quat = task_obs[3:7]     # [qx, qy, qz, qw]
object_vel = task_obs[7:10]     # [vx, vy, vz]
object_ang_vel = task_obs[10:13] # [wx, wy, wz]
```

### Success and Reward Evaluation

```python
# Check success manually
from panda_gym.utils import angle_distance

angular_dist = angle_distance(obs["achieved_goal"], obs["desired_goal"])
is_success = angular_dist < 0.2  # Default threshold

# Reward computation (automatically done by env.step)
if sparse:
    reward = -1.0 if angular_dist > 0.2 else 0.0
else:  # dense
    reward = -angular_dist
```

Sources: [panda_gym/envs/tasks/flip.py:11-91](), [panda_gym/envs/__init__.py]()

## Relationship to Base Classes

```mermaid
graph TB
    subgraph Base["Core Abstractions"]
        TaskBase["Task<br/>panda_gym/envs/core.py"]
        RTE["RobotTaskEnv<br/>Composes robot + task"]
    end
    
    subgraph Implementation["Flip Implementation"]
        FlipTask["Flip<br/>panda_gym/envs/tasks/flip.py"]
        FlipEnv["PandaFlipEnv<br/>panda_gym/envs/panda_envs.py"]
    end
    
    subgraph Methods["Implemented Methods"]
        M1["reset()"]
        M2["get_obs()"]
        M3["get_achieved_goal()"]
        M4["is_success()"]
        M5["compute_reward()"]
        M6["_create_scene()"]
        M7["_sample_goal()"]
        M8["_sample_object()"]
    end
    
    subgraph Registration["Gymnasium Registration"]
        R1["PandaFlip-v3"]
        R2["PandaFlipDense-v3"]
        R3["PandaFlipJoints-v3"]
        R4["PandaFlipJointsDense-v3"]
    end
    
    TaskBase -.->|"inherits"| FlipTask
    FlipTask --> FlipEnv
    RTE --> FlipEnv
    FlipTask --> M1
    FlipTask --> M2
    FlipTask --> M3
    FlipTask --> M4
    FlipTask --> M5
    FlipTask --> M6
    FlipTask --> M7
    FlipTask --> M8
    FlipEnv --> R1
    FlipEnv --> R2
    FlipEnv --> R3
    FlipEnv --> R4
```

The `Flip` class inherits from the abstract `Task` base class [panda_gym/envs/core.py:159-195]() and implements all required methods:

- `reset()`: Required by Task interface [panda_gym/envs/core.py:170-171]()
- `get_obs()`: Required by Task interface [panda_gym/envs/core.py:173-175]()
- `get_achieved_goal()`: Required by Task interface [panda_gym/envs/core.py:177-179]()
- `is_success()`: Required by Task interface [panda_gym/envs/core.py:188-190]()
- `compute_reward()`: Required by Task interface [panda_gym/envs/core.py:192-194]()

The task is combined with the Panda robot via `RobotTaskEnv` [panda_gym/envs/core.py:197-346]() to create complete environments registered with gymnasium. See [Environment Registration System](#3.3) for details.

Sources: [panda_gym/envs/core.py:159-195](), [panda_gym/envs/tasks/flip.py:11-91]()

---

