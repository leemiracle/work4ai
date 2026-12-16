<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · extra page PickAndPlace Task · fetched 2026-11-13 -->

# PickAndPlace Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/pick_and_place.py](panda_gym/envs/tasks/pick_and_place.py)

</details>



This page documents the PickAndPlace task implementation, which is one of six manipulation tasks available in panda-gym. The PickAndPlace task requires the robot to grasp a cube and move it to a target location in 3D space.

For an overview of all tasks and their common patterns, see [Tasks Reference](#4.3). For information about the Panda robot that performs this task, see [Panda Robot](#4.2). For details on environment variants and configuration options, see [Environment Variants](#4.1).

## Overview

The PickAndPlace task is a fundamental manipulation task where the robot must pick up a cube from the table and place it at a target position. This task requires gripper control, distinguishing it from simpler tasks like Reach, Push, or Slide.

**Difficulty**: ⭐⭐⭐ (Medium-High)

**Key Characteristics**:
- **Gripper Required**: Yes - the robot must grasp the object
- **Episode Length**: 50 timesteps
- **Object Count**: 1 manipulable cube + 1 ghost target marker
- **Success Criterion**: Object position within 0.05m of goal position
- **Goal Space**: 3D (can be above table surface)

The task is implemented in the `PickAndPlace` class, which inherits from the abstract `Task` base class.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:10-96]()

## Task Goal and Success Criteria

The objective is to move the green cube to match the position of the semi-transparent ghost cube (target marker). Success is achieved when the Euclidean distance between the object center and the target position is less than the distance threshold.

```mermaid
graph TB
    subgraph "Initial State"
        OBJ_I["object<br/>(green cube)<br/>Random position on table"]
        TARGET_I["target<br/>(ghost cube)<br/>Random 3D position"]
    end
    
    subgraph "Robot Actions"
        GRASP["Grasp object<br/>using gripper"]
        LIFT["Lift object<br/>if goal is elevated"]
        MOVE["Move to target<br/>position"]
        RELEASE["Release object<br/>at target"]
    end
    
    subgraph "Success State"
        OBJ_F["object position"]
        TARGET_F["target position"]
        DIST["distance < 0.05m"]
    end
    
    OBJ_I --> GRASP
    GRASP --> LIFT
    LIFT --> MOVE
    MOVE --> RELEASE
    RELEASE --> OBJ_F
    TARGET_I --> TARGET_F
    OBJ_F --> DIST
    TARGET_F --> DIST
    
    DIST -->|True| SUCCESS["is_success() returns True"]
    DIST -->|False| FAIL["is_success() returns False"]
```

**Success Function**: The `is_success` method [panda_gym/envs/tasks/pick_and_place.py:86-88]() computes the Euclidean distance and compares it to the threshold:

| Metric | Value |
|--------|-------|
| Distance Function | Euclidean distance in 3D space |
| Success Threshold | 0.05 meters |
| Return Type | `np.ndarray` (boolean) |

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:86-88]()

## Scene Composition

The task creates a physical scene with four main components. The scene setup occurs in the `_create_scene` method during task initialization.

```mermaid
graph TB
    subgraph "Scene Hierarchy"
        PLANE["sim.create_plane()<br/>z_offset=-0.4"]
        TABLE["sim.create_table()<br/>length=1.1, width=0.7<br/>height=0.4, x_offset=-0.3"]
        OBJECT["sim.create_box()<br/>body_name='object'<br/>half_extents=0.02<br/>mass=1.0<br/>rgba=[0.1, 0.9, 0.1, 1.0]"]
        TARGET["sim.create_box()<br/>body_name='target'<br/>half_extents=0.02<br/>mass=0.0<br/>ghost=True<br/>rgba=[0.1, 0.9, 0.1, 0.3]"]
    end
    
    PLANE --> TABLE
    TABLE --> OBJECT
    TABLE --> TARGET
    
    OBJECT -.->|"collision enabled"| PHYSICS["PyBullet Physics"]
    TARGET -.->|"ghost (no collision)"| VISUAL["Visual Only"]
```

### Scene Objects

| Object | Body Name | Type | Dimensions | Mass | Visual Properties |
|--------|-----------|------|------------|------|-------------------|
| Ground Plane | (unnamed) | Plane | Infinite XY | Static | Gray surface at z=-0.4 |
| Table | (unnamed) | Box | 1.1 × 0.7 × 0.4 m | Static | Brown, centered at x=-0.3 |
| Manipulable Cube | `"object"` | Box | 0.04 × 0.04 × 0.04 m | 1.0 kg | Green, opaque (RGBA: [0.1, 0.9, 0.1, 1.0]) |
| Target Marker | `"target"` | Box (ghost) | 0.04 × 0.04 × 0.04 m | 0.0 kg | Green, transparent (RGBA: [0.1, 0.9, 0.1, 0.3]) |

The `"object"` body is the cube that must be manipulated. The `"target"` body is a ghost object (no collision) that serves as a visual indicator of the goal position.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:31-49]()

## Observation Space

The PickAndPlace task provides observations about the manipulable object's state. These observations are concatenated with robot observations by the `RobotTaskEnv` class to form the complete observation.

### Task Observation Components

The `get_obs` method [panda_gym/envs/tasks/pick_and_place.py:51-58]() returns a 13-dimensional observation vector:

```mermaid
graph LR
    subgraph "PyBullet Queries"
        Q1["sim.get_base_position('object')"]
        Q2["sim.get_base_rotation('object')"]
        Q3["sim.get_base_velocity('object')"]
        Q4["sim.get_base_angular_velocity('object')"]
    end
    
    subgraph "Observation Vector (13D)"
        OBS["np.concatenate([<br/>position (3D),<br/>rotation (4D quaternion),<br/>velocity (3D),<br/>angular_velocity (3D)<br/>])"]
    end
    
    Q1 --> OBS
    Q2 --> OBS
    Q3 --> OBS
    Q4 --> OBS
    
    OBS --> TASK_OBS["task.get_obs()<br/>returns observation"]
```

| Component | Dimensions | Description | Source Method |
|-----------|------------|-------------|---------------|
| Object Position | 3 (x, y, z) | 3D position of cube center | `sim.get_base_position("object")` |
| Object Rotation | 4 (x, y, z, w) | Quaternion orientation | `sim.get_base_rotation("object")` |
| Object Velocity | 3 (vx, vy, vz) | Linear velocity vector | `sim.get_base_velocity("object")` |
| Object Angular Velocity | 3 (wx, wy, wz) | Angular velocity vector | `sim.get_base_angular_velocity("object")` |
| **Total** | **13** | | |

### Achieved Goal

The `get_achieved_goal` method [panda_gym/envs/tasks/pick_and_place.py:60-62]() returns only the object position (3D), which is used for reward computation and success checking. This is a subset of the full observation.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:51-62]()

## Goal and Object Sampling

At each episode reset, the task samples random positions for both the goal location and the initial object placement. The sampling is controlled by configurable ranges.

### Sampling Process

```mermaid
flowchart TD
    RESET["reset() called"]
    
    RESET --> SAMPLE_GOAL["_sample_goal()"]
    RESET --> SAMPLE_OBJ["_sample_object()"]
    
    SAMPLE_GOAL --> BASE_G["base = [0, 0, object_size/2]"]
    BASE_G --> NOISE_G["noise ~ Uniform(goal_range_low, goal_range_high)"]
    NOISE_G --> PROB["random() < 0.3?"]
    PROB -->|Yes| ZERO_Z["noise[2] = 0.0<br/>(goal on table)"]
    PROB -->|No| KEEP_Z["keep z noise<br/>(goal elevated)"]
    ZERO_Z --> GOAL["goal = base + noise"]
    KEEP_Z --> GOAL
    
    SAMPLE_OBJ --> BASE_O["base = [0, 0, object_size/2]"]
    BASE_O --> NOISE_O["noise ~ Uniform(obj_range_low, obj_range_high)"]
    NOISE_O --> OBJ_POS["object_position = base + noise"]
    
    GOAL --> SET_TARGET["sim.set_base_pose('target', goal)"]
    OBJ_POS --> SET_OBJ["sim.set_base_pose('object', object_position)"]
```

### Sampling Ranges

The sampling ranges are configured during task initialization [panda_gym/envs/tasks/pick_and_place.py:11-27]():

| Parameter | Default | Range Low | Range High | Description |
|-----------|---------|-----------|------------|-------------|
| `goal_xy_range` | 0.3 | [-0.15, -0.15, 0] | [0.15, 0.15, `goal_z_range`] | XY region for goal sampling |
| `goal_z_range` | 0.2 | - | - | Maximum height above table (0 to 0.2m) |
| `obj_xy_range` | 0.3 | [-0.15, -0.15, 0] | [0.15, 0.15, 0] | XY region for object initial position |

**Special Goal Sampling**: With 30% probability [panda_gym/envs/tasks/pick_and_place.py:74-75](), the goal z-coordinate is set to 0, placing the target on the table surface. This creates a mix of "pick and place on table" (30%) and "pick and lift to height" (70%) episodes.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:11-27](), [panda_gym/envs/tasks/pick_and_place.py:64-84]()

## Reward Function

The PickAndPlace task supports two reward types: sparse and dense. The reward type is specified during task initialization and affects the `compute_reward` method's behavior.

### Reward Computation

```mermaid
graph TB
    COMPUTE["compute_reward(achieved_goal, desired_goal)"]
    
    COMPUTE --> DIST["d = distance(achieved_goal, desired_goal)"]
    
    DIST --> CHECK_TYPE{"reward_type?"}
    
    CHECK_TYPE -->|"'sparse'"| SPARSE["d > distance_threshold?"]
    CHECK_TYPE -->|"'dense'"| DENSE["return -d"]
    
    SPARSE -->|True| SPARSE_FAIL["return -1.0"]
    SPARSE -->|False| SPARSE_SUCCESS["return 0.0"]
```

### Reward Formulas

| Reward Type | Formula | Range | Characteristics |
|-------------|---------|-------|-----------------|
| **Sparse** | `-1` if d > 0.05 else `0` | {-1, 0} | Binary reward, requires success for non-negative reward |
| **Dense** | `-d` | (-∞, 0] | Continuous, distance-based guidance |

Where `d` is the Euclidean distance between `achieved_goal` (object position) and `desired_goal` (target position).

### Implementation Details

The `compute_reward` method [panda_gym/envs/tasks/pick_and_place.py:90-95]() uses the `distance` utility function from `panda_gym.utils` to compute Euclidean distance, then applies the appropriate reward formula based on `self.reward_type`.

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:90-95]()

## Configuration Parameters

The `PickAndPlace` task accepts several configuration parameters during initialization that control its behavior:

### Initialization Parameters

```mermaid
graph LR
    INIT["PickAndPlace.__init__()"]
    
    INIT --> P1["sim: PyBullet<br/>(required)"]
    INIT --> P2["reward_type: str<br/>(default: 'sparse')"]
    INIT --> P3["distance_threshold: float<br/>(default: 0.05)"]
    INIT --> P4["goal_xy_range: float<br/>(default: 0.3)"]
    INIT --> P5["goal_z_range: float<br/>(default: 0.2)"]
    INIT --> P6["obj_xy_range: float<br/>(default: 0.3)"]
    
    P1 --> CREATE_SCENE["_create_scene()"]
    P2 --> REWARD_METHOD["compute_reward()"]
    P3 --> SUCCESS_METHOD["is_success()"]
    P4 --> SAMPLE_GOAL["_sample_goal()"]
    P5 --> SAMPLE_GOAL
    P6 --> SAMPLE_OBJECT["_sample_object()"]
```

### Parameter Reference

| Parameter | Type | Default | Valid Values | Purpose |
|-----------|------|---------|--------------|---------|
| `sim` | `PyBullet` | Required | PyBullet instance | Simulation environment reference |
| `reward_type` | `str` | `"sparse"` | `"sparse"`, `"dense"` | Controls reward function behavior |
| `distance_threshold` | `float` | `0.05` | > 0 | Success threshold in meters |
| `goal_xy_range` | `float` | `0.3` | > 0 | Width/depth of goal sampling region |
| `goal_z_range` | `float` | `0.2` | > 0 | Maximum height of elevated goals |
| `obj_xy_range` | `float` | `0.3` | > 0 | Width/depth of object initial position region |

### Derived Parameters

These parameters are computed from the initialization parameters:

| Parameter | Computation | Value (with defaults) | Purpose |
|-----------|-------------|-----------------------|---------|
| `object_size` | Hardcoded | `0.04` | Cube dimensions in meters |
| `goal_range_low` | `[-goal_xy_range/2, -goal_xy_range/2, 0]` | `[-0.15, -0.15, 0]` | Lower bound for goal sampling |
| `goal_range_high` | `[goal_xy_range/2, goal_xy_range/2, goal_z_range]` | `[0.15, 0.15, 0.2]` | Upper bound for goal sampling |
| `obj_range_low` | `[-obj_xy_range/2, -obj_xy_range/2, 0]` | `[-0.15, -0.15, 0]` | Lower bound for object initial position |
| `obj_range_high` | `[obj_xy_range/2, obj_xy_range/2, 0]` | `[0.15, 0.15, 0]` | Upper bound for object initial position |

**Sources**: [panda_gym/envs/tasks/pick_and_place.py:11-27]()

## Integration with Environment Variants

The `PickAndPlace` task is composed with the `Panda` robot to create the `PandaPickAndPlaceEnv` environment. This environment is then registered with gymnasium in multiple variants.

### Environment Composition Pattern

```mermaid
graph TB
    subgraph "Task Layer"
        PICK_PLACE["PickAndPlace(sim, reward_type)"]
    end
    
    subgraph "Robot Layer"
        PANDA["Panda(sim, block_gripper, control_type)"]
    end
    
    subgraph "Composition Layer"
        ENV["PandaPickAndPlaceEnv(render_mode)"]
        RTE["RobotTaskEnv(robot, task)"]
    end
    
    subgraph "Registration Layer"
        REG1["PandaPickAndPlace-v3<br/>(ee, dense)"]
        REG2["PandaPickAndPlaceDense-v3<br/>(ee, dense)"]
        REG3["PandaPickAndPlaceJoints-v3<br/>(joints, dense)"]
        REG4["PandaPickAndPlaceJointsDense-v3<br/>(joints, dense)"]
    end
    
    PICK_PLACE --> RTE
    PANDA --> RTE
    RTE --> ENV
    
    ENV --> REG1
    ENV --> REG2
    ENV --> REG3
    ENV --> REG4
```

### Registered Environment IDs

The PickAndPlace task is available through these gymnasium environment IDs:

| Environment ID | Control Type | Reward Type | Block Gripper |
|----------------|--------------|-------------|---------------|
| `PandaPickAndPlace-v3` | End-effector (`ee`) | Dense | No |
| `PandaPickAndPlaceDense-v3` | End-effector (`ee`) | Dense | No |
| `PandaPickAndPlaceJoints-v3` | Joints | Dense | No |
| `PandaPickAndPlaceJointsDense-v3` | Joints | Dense | No |

**Note**: Unlike simpler tasks (Reach, Push, Slide), PickAndPlace does not have sparse reward variants in the default registration. All registered variants use dense rewards. Additionally, `block_gripper=False` for all variants since gripper control is essential for this task.

For details on how to use these environments, see [Basic Interaction](#5.1). For information about training reinforcement learning agents on PickAndPlace, see [Training Examples](#6.3).

**Sources**: [panda_gym/envs/core.py:197-346](), [panda_gym/envs/tasks/pick_and_place.py:10-96]()

---

