<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · extra page Stack Task · fetched 2026-11-13 -->

# Stack Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/stack.py](panda_gym/envs/tasks/stack.py)

</details>



This page documents the Stack task, one of the six manipulation tasks available in panda-gym. The Stack task is the most complex manipulation task in the suite, requiring the robot to stack two cubic objects at specified target positions. For information about other tasks, see [Tasks Reference](#4.3). For general environment usage patterns, see [Basic Interaction](#5.1).

## Overview

The Stack task requires the Panda robot to manipulate two cubic objects and stack them at target positions. This is the only task in panda-gym that involves manipulating multiple objects simultaneously, making it significantly more challenging than single-object tasks like [PickAndPlace](#4.3.4).

**Key Characteristics:**
- **Difficulty:** ⭐⭐⭐⭐ (highest in panda-gym)
- **Objects:** 2 manipulable cubes
- **Gripper:** Required (must grasp and release objects)
- **Episode Length:** 100 steps (double the standard 50 steps)
- **Primary Challenge:** Sequential manipulation and precise placement

The task is implemented in the `Stack` class at [panda_gym/envs/tasks/stack.py:9-131]().

Sources: [panda_gym/envs/tasks/stack.py:9-28]()

## Scene Configuration

The Stack task creates a scene with two cubic objects and corresponding ghost target visualizations:

```mermaid
graph TB
    subgraph "Scene Components"
        Plane["sim.create_plane()<br/>z_offset=-0.4"]
        Table["sim.create_table()<br/>length=1.1, width=0.7, height=0.4"]
        
        subgraph "Object 1 (Blue)"
            Obj1["object1<br/>mass=2.0<br/>size=0.04m<br/>rgba=[0.1,0.1,0.9,1.0]"]
            Target1["target1 (ghost)<br/>mass=0.0<br/>size=0.04m<br/>rgba=[0.1,0.1,0.9,0.3]"]
        end
        
        subgraph "Object 2 (Green)"
            Obj2["object2<br/>mass=1.0<br/>size=0.04m<br/>rgba=[0.1,0.9,0.1,1.0]"]
            Target2["target2 (ghost)<br/>mass=0.0<br/>size=0.04m<br/>rgba=[0.1,0.9,0.1,0.3]"]
        end
    end
    
    Plane --> Table
    Table --> Obj1
    Table --> Obj2
    Obj1 -.->|"visualizes goal"| Target1
    Obj2 -.->|"visualizes goal"| Target2
```

**Scene Properties:**

| Component | Body Name | Half Extents | Mass | Ghost | Color (RGBA) |
|-----------|-----------|--------------|------|-------|--------------|
| Object 1 | `object1` | [0.02, 0.02, 0.02] | 2.0 | No | [0.1, 0.1, 0.9, 1.0] (Blue) |
| Target 1 | `target1` | [0.02, 0.02, 0.02] | 0.0 | Yes | [0.1, 0.1, 0.9, 0.3] (Translucent Blue) |
| Object 2 | `object2` | [0.02, 0.02, 0.02] | 1.0 | No | [0.1, 0.9, 0.1, 1.0] (Green) |
| Target 2 | `target2` | [0.02, 0.02, 0.02] | 0.0 | Yes | [0.1, 0.9, 0.1, 0.3] (Translucent Green) |

The scene is created in [panda_gym/envs/tasks/stack.py:29-61]() using PyBullet simulation primitives. Ghost targets are non-physical bodies that provide visual feedback for the desired goal positions.

Sources: [panda_gym/envs/tasks/stack.py:29-61]()

## Observation Space

The Stack task provides comprehensive state information for both objects in the scene. The observation concatenates state vectors for both objects, resulting in a 28-dimensional observation vector:

```mermaid
graph LR
    subgraph "get_obs() Implementation"
        O1P["object1_position<br/>(3D)"]
        O1R["object1_rotation<br/>(4D quaternion)"]
        O1V["object1_velocity<br/>(3D)"]
        O1AV["object1_angular_velocity<br/>(3D)"]
        O2P["object2_position<br/>(3D)"]
        O2R["object2_rotation<br/>(4D quaternion)"]
        O2V["object2_velocity<br/>(3D)"]
        O2AV["object2_angular_velocity<br/>(3D)"]
        
        Concat["np.concatenate()"]
        
        O1P --> Concat
        O1R --> Concat
        O1V --> Concat
        O1AV --> Concat
        O2P --> Concat
        O2R --> Concat
        O2V --> Concat
        O2AV --> Concat
        
        Concat --> Obs["observation<br/>(28D vector)"]
    end
    
    GetBase["sim.get_base_position()<br/>sim.get_base_rotation()<br/>sim.get_base_velocity()<br/>sim.get_base_angular_velocity()"]
    
    GetBase -.->|"queries for<br/>object1 & object2"| O1P
```

**Observation Vector Structure:**

| Index Range | Component | Dimension | Source |
|-------------|-----------|-----------|--------|
| 0-2 | Object 1 Position (x, y, z) | 3 | `sim.get_base_position("object1")` |
| 3-6 | Object 1 Rotation (quaternion) | 4 | `sim.get_base_rotation("object1")` |
| 7-9 | Object 1 Velocity | 3 | `sim.get_base_velocity("object1")` |
| 10-12 | Object 1 Angular Velocity | 3 | `sim.get_base_angular_velocity("object1")` |
| 13-15 | Object 2 Position (x, y, z) | 3 | `sim.get_base_position("object2")` |
| 16-19 | Object 2 Rotation (quaternion) | 4 | `sim.get_base_rotation("object2")` |
| 20-22 | Object 2 Velocity | 3 | `sim.get_base_velocity("object2")` |
| 23-25 | Object 2 Angular Velocity | 3 | `sim.get_base_angular_velocity("object2")` |
| **Total** | | **28** | |

The observation implementation is at [panda_gym/envs/tasks/stack.py:63-85](). Note that this task observation is combined with robot observations by `RobotTaskEnv` to form the complete environment observation (see [panda_gym/envs/core.py:265-274]()).

Sources: [panda_gym/envs/tasks/stack.py:63-85](), [panda_gym/envs/core.py:265-274]()

## Goal Representation

The Stack task uses a 6-dimensional goal representation, concatenating the target positions for both objects:

```mermaid
graph TB
    subgraph "Goal Sampling Logic"
        SampleGoal["_sample_goal()"]
        
        Base1["goal1_base = [0, 0, object_size/2]<br/>(ground level)"]
        Base2["goal2_base = [0, 0, 3*object_size/2]<br/>(one cube height above)"]
        
        Noise["noise = np_random.uniform()<br/>range: goal_xy_range"]
        
        Goal1["goal1 = base1 + noise<br/>(3D position)"]
        Goal2["goal2 = base2 + noise<br/>(same xy noise!)"]
        
        Concat["np.concatenate([goal1, goal2])"]
        FinalGoal["goal (6D)"]
        
        SampleGoal --> Base1
        SampleGoal --> Base2
        SampleGoal --> Noise
        Base1 --> Goal1
        Base2 --> Goal2
        Noise --> Goal1
        Noise --> Goal2
        Goal1 --> Concat
        Goal2 --> Concat
        Concat --> FinalGoal
    end
    
    subgraph "Achieved Goal"
        AG1["object1_position<br/>sim.get_base_position('object1')"]
        AG2["object2_position<br/>sim.get_base_position('object2')"]
        AGConcat["np.concatenate([obj1_pos, obj2_pos])"]
        AchievedGoal["achieved_goal (6D)"]
        
        AG1 --> AGConcat
        AG2 --> AGConcat
        AGConcat --> AchievedGoal
    end
```

**Goal Structure:**

| Component | Dimension | Description | Implementation |
|-----------|-----------|-------------|----------------|
| Desired Goal | 6D | `[goal1_x, goal1_y, goal1_z, goal2_x, goal2_y, goal2_z]` | `_sample_goal()` at [panda_gym/envs/tasks/stack.py:101-107]() |
| Achieved Goal | 6D | `[obj1_x, obj1_y, obj1_z, obj2_x, obj2_y, obj2_z]` | `get_achieved_goal()` at [panda_gym/envs/tasks/stack.py:87-91]() |

**Key Goal Properties:**

1. **Vertical Stacking:** `goal2_z = goal1_z + object_size`, ensuring object 2 is positioned one cube height above object 1
2. **Shared XY Offset:** Both goals receive the same random XY noise, maintaining the stacking alignment
3. **Randomization Ranges:**
   - Goal sampling: `goal_xy_range` (default: 0.3m, configured at [panda_gym/envs/tasks/stack.py:15]())
   - Object sampling: `obj_xy_range` (default: 0.3m, configured at [panda_gym/envs/tasks/stack.py:16]())

Sources: [panda_gym/envs/tasks/stack.py:87-107]()

## Success Criteria

Success is determined by computing the Euclidean distance between the achieved goal and desired goal across all 6 dimensions:

```mermaid
graph LR
    AchievedGoal["achieved_goal<br/>[obj1_xyz, obj2_xyz]<br/>(6D)"]
    DesiredGoal["desired_goal<br/>[goal1_xyz, goal2_xyz]<br/>(6D)"]
    
    Distance["distance(achieved, desired)<br/>Euclidean norm"]
    
    Threshold["distance_threshold<br/>default: 0.1"]
    
    Compare["d < threshold"]
    
    Success["is_success<br/>(boolean)"]
    
    AchievedGoal --> Distance
    DesiredGoal --> Distance
    Distance --> Compare
    Threshold --> Compare
    Compare --> Success
```

**Success Condition:**
```
is_success = distance(achieved_goal, desired_goal) < distance_threshold
```

Where:
- `distance()` computes the Euclidean distance: `np.linalg.norm(achieved_goal - desired_goal, axis=-1)`
- `distance_threshold` defaults to 0.1 (10cm tolerance for combined position error of both objects)

The success check is implemented at [panda_gym/envs/tasks/stack.py:120-123]() and must be vectorized to support batch evaluation (used by HER replay buffer).

**Important:** The distance threshold applies to the combined 6D error, not to each object independently. This means:
- If object 1 is 7cm from target and object 2 is 7cm from target: `sqrt(0.07² + 0.07²) = 0.099 < 0.1` → **Success**
- If object 1 is 8cm from target and object 2 is 8cm from target: `sqrt(0.08² + 0.08²) = 0.113 > 0.1` → **Failure**

Sources: [panda_gym/envs/tasks/stack.py:120-123](), [panda_gym/utils.py]()

## Reward Function

The Stack task supports both sparse and dense reward types, configured via the `reward_type` parameter at [panda_gym/envs/tasks/stack.py:13]():

```mermaid
graph TB
    AG["achieved_goal (6D)"]
    DG["desired_goal (6D)"]
    
    Dist["d = distance(achieved, desired)"]
    
    AG --> Dist
    DG --> Dist
    
    RType{"reward_type?"}
    
    Dist --> RType
    
    Sparse["sparse:<br/>reward = -1.0 if d > threshold<br/>reward = 0.0 if d <= threshold"]
    Dense["dense:<br/>reward = -d<br/>(negative distance)"]
    
    RType -->|"'sparse'"| Sparse
    RType -->|"'dense'"| Dense
    
    Sparse --> Return["return reward"]
    Dense --> Return
```

**Reward Specifications:**

| Reward Type | Formula | Range | Properties |
|-------------|---------|-------|------------|
| **Sparse** | `-1.0` if `d > threshold`, else `0.0` | [-1.0, 0.0] | Binary feedback; encourages exploration via HER |
| **Dense** | `-d` | (-∞, 0.0] | Continuous guidance; easier to learn without HER |

The reward function is implemented at [panda_gym/envs/tasks/stack.py:125-130]() and follows the same vectorized pattern as `is_success()` to support batch computation.

**Reward Type Selection:**
- Sparse rewards are recommended with Hindsight Experience Replay (HER) for sample efficiency
- Dense rewards provide smoother gradients but may require more samples to converge
- Environment variants with sparse/dense rewards are registered as separate environment IDs (e.g., `PandaStack-v3` vs `PandaStackDense-v3`)

Sources: [panda_gym/envs/tasks/stack.py:125-130]()

## Episode Configuration

The Stack task receives special episode configuration due to its increased complexity:

**Episode Parameters:**

| Parameter | Value | Comparison to Other Tasks |
|-----------|-------|---------------------------|
| Max Episode Steps | 100 | 2× longer than standard tasks (50 steps) |
| Goal XY Range | 0.3m | Same as PickAndPlace |
| Object XY Range | 0.3m | Same as PickAndPlace |
| Distance Threshold | 0.1 (10cm) | Larger than PickAndPlace (5cm) |
| Object Size | 0.04m (4cm cubes) | Standard cube size |

The doubled episode length at [panda_gym/envs/__init__.py]() (see environment registration) reflects the sequential nature of the task: the robot must typically:
1. Grasp object 2
2. Move object 2 to target position
3. Release object 2
4. Grasp object 1 (if needed)
5. Move object 1 under object 2
6. Adjust both objects for final stacking

Sources: [panda_gym/envs/tasks/stack.py:10-26]()

## Difficulty Analysis

The Stack task is rated as the most difficult task in panda-gym (⭐⭐⭐⭐ difficulty) due to several compounding factors:

```mermaid
graph TB
    subgraph "Complexity Factors"
        F1["Multi-Object Manipulation<br/>2 objects vs 1 in other tasks"]
        F2["Sequential Operations<br/>Must manipulate both objects"]
        F3["Precise Placement<br/>Stacking requires alignment"]
        F4["6D Goal Space<br/>Double the dimensionality"]
        F5["Object Dependencies<br/>Object 2 must be on Object 1"]
        F6["Longer Horizon<br/>100 steps vs 50"]
    end
    
    F1 --> Difficulty["High Task Difficulty"]
    F2 --> Difficulty
    F3 --> Difficulty
    F4 --> Difficulty
    F5 --> Difficulty
    F6 --> Difficulty
    
    subgraph "Learning Challenges"
        C1["Sparse Reward:<br/>Only success at end"]
        C2["Credit Assignment:<br/>Which object caused failure?"]
        C3["Exploration:<br/>Unlikely to succeed randomly"]
    end
    
    Difficulty --> C1
    Difficulty --> C2
    Difficulty --> C3
    
    C1 --> Solution["Requires HER for efficient learning"]
    C2 --> Solution
    C3 --> Solution
```

**Comparison with Other Tasks:**

| Task | Objects | Goal Dim | Episode Steps | Difficulty |
|------|---------|----------|---------------|------------|
| Reach | 0 | 3 | 50 | ⭐ |
| Push | 1 | 3 | 50 | ⭐⭐ |
| Slide | 1 | 3 | 50 | ⭐⭐ |
| PickAndPlace | 1 | 3 | 50 | ⭐⭐⭐ |
| Flip | 1 | 4 | 50 | ⭐⭐⭐ |
| **Stack** | **2** | **6** | **100** | **⭐⭐⭐⭐** |

**Why Stack is Difficult:**

1. **Multi-Object Coordination:** Unlike all other tasks, Stack requires manipulating two objects and coordinating their final positions
2. **Sequential Dependencies:** Object 2 must typically be moved first, then object 1, requiring temporal planning
3. **Compounded Error:** The 6D goal means errors accumulate across both objects; both must be correctly placed
4. **Physical Constraints:** Stacking requires object 1 to support object 2, adding physical stability requirements
5. **Sparse Success:** With random actions, the probability of success is extremely low (~10^-6), making random exploration ineffective

**Recommended Training Approach:**
- Use Hindsight Experience Replay (HER) with off-policy algorithms (DDPG, TQC, SAC, TD3)
- Start with dense rewards for initial learning, then switch to sparse for final tuning
- Increase replay buffer size to handle longer episodes
- See [Training Examples](#6.3) for complete training scripts

Sources: [panda_gym/envs/tasks/stack.py:1-131]()

## Implementation Details

The Stack task inherits from the `Task` base class and implements all required abstract methods:

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +reset()* void
        +get_obs()* np.ndarray
        +get_achieved_goal()* np.ndarray
        +get_goal() np.ndarray
        +is_success(achieved, desired)* bool
        +compute_reward(achieved, desired)* float
    }
    
    class Stack {
        +reward_type: str
        +distance_threshold: float
        +object_size: float
        +goal_range_low: np.ndarray
        +goal_range_high: np.ndarray
        +obj_range_low: np.ndarray
        +obj_range_high: np.ndarray
        -_create_scene() void
        -_sample_goal() np.ndarray
        -_sample_objects() Tuple
        +reset() void
        +get_obs() np.ndarray
        +get_achieved_goal() np.ndarray
        +is_success(achieved, desired) bool
        +compute_reward(achieved, desired) float
    }
    
    Task <|-- Stack
    
    note for Stack "Implements double object<br/>stacking manipulation"
```

**Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sim` | `PyBullet` | (required) | Simulation instance |
| `reward_type` | `str` | `"sparse"` | Reward function type |
| `distance_threshold` | `float` | `0.1` | Success distance threshold |
| `goal_xy_range` | `float` | `0.3` | Goal randomization range |
| `obj_xy_range` | `float` | `0.3` | Object spawn randomization range |

**Key Methods:**

- `_create_scene()` [panda_gym/envs/tasks/stack.py:29-61](): Creates plane, table, two objects, and two ghost targets
- `_sample_goal()` [panda_gym/envs/tasks/stack.py:101-107](): Samples aligned 6D goal with vertical stacking offset
- `_sample_objects()` [panda_gym/envs/tasks/stack.py:109-118](): Samples initial positions for both objects
- `reset()` [panda_gym/envs/tasks/stack.py:93-99](): Resets goal and object positions
- `get_obs()` [panda_gym/envs/tasks/stack.py:63-85](): Returns 28D observation vector
- `get_achieved_goal()` [panda_gym/envs/tasks/stack.py:87-91](): Returns 6D achieved goal
- `is_success()` [panda_gym/envs/tasks/stack.py:120-123](): Checks distance threshold
- `compute_reward()` [panda_gym/envs/tasks/stack.py:125-130](): Computes sparse or dense reward

The task is instantiated and composed with the Panda robot via `RobotTaskEnv` (see [Architecture](#3)) to create the complete `PandaStackEnv` environment.

Sources: [panda_gym/envs/tasks/stack.py:9-131](), [panda_gym/envs/core.py:159-195]()

---

