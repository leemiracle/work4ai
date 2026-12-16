<!-- source: DeepWiki mcp.deepwiki.com · repo qgallouedec/panda-gym · extra page Reach Task · fetched 2026-11-13 -->

# Reach Task

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [panda_gym/envs/core.py](panda_gym/envs/core.py)
- [panda_gym/envs/tasks/reach.py](panda_gym/envs/tasks/reach.py)

</details>



This page documents the `Reach` task implementation, the simplest manipulation task in panda-gym. This task requires the robot's end-effector to reach a randomly sampled target position in 3D space without requiring gripper manipulation.

For information about other tasks, see [Tasks Reference](#4.3). For details on how tasks integrate with robots to form complete environments, see [Core Abstractions](#3.1).

## Overview

The Reach task is the foundational task in panda-gym, serving as the simplest benchmark for learning goal-conditioned robotic control. It focuses purely on end-effector positioning without object manipulation or gripper control.

**Key Characteristics:**
- **Difficulty:** ⭐ (Easiest)
- **Gripper Required:** No (gripper is blocked in a closed position)
- **Episode Length:** 50 steps
- **Objects:** 0 (only a target marker)
- **Goal Type:** 3D position (x, y, z)
- **Distance Threshold:** 0.05 meters (5 cm)

The task is implemented in the `Reach` class at [panda_gym/envs/tasks/reach.py:9-65]().

Sources: [panda_gym/envs/tasks/reach.py:1-65]()

## Task Objective

The objective is to position the robot's end-effector at a randomly sampled target location in 3D space. The target is visualized as a semi-transparent green sphere that marks the desired goal position.

```mermaid
graph TB
    subgraph "3D Workspace"
        EE["End-Effector<br/>Current Position"]
        TARGET["Target Sphere<br/>Goal Position"]
        TABLE["Table Surface<br/>z = 0.0"]
    end
    
    subgraph "Goal Sampling Range"
        RANGE["Cubic region:<br/>x: [-0.15, 0.15]<br/>y: [-0.15, 0.15]<br/>z: [0.0, 0.3]"]
    end
    
    EE -->|"Move to reach"| TARGET
    RANGE -->|"Target sampled from"| TARGET
    TARGET -->|"Above"| TABLE
    
    style TARGET fill:#fff
    style EE fill:#fff
```

Sources: [panda_gym/envs/tasks/reach.py:10-23](), [panda_gym/envs/tasks/reach.py:50-53]()

## Implementation Structure

The `Reach` class inherits from the abstract `Task` base class and implements all required methods for task definition.

```mermaid
classDiagram
    class Task {
        <<abstract>>
        +sim: PyBullet
        +goal: np.ndarray
        +reset()* None
        +get_obs()* np.ndarray
        +get_achieved_goal()* np.ndarray
        +get_goal() np.ndarray
        +is_success()* np.ndarray
        +compute_reward()* np.ndarray
    }
    
    class Reach {
        +reward_type: str
        +distance_threshold: float
        +get_ee_position: callable
        +goal_range_low: np.ndarray
        +goal_range_high: np.ndarray
        +__init__(sim, get_ee_position, reward_type, distance_threshold, goal_range)
        +_create_scene() None
        +reset() None
        +get_obs() np.ndarray
        +get_achieved_goal() np.ndarray
        +_sample_goal() np.ndarray
        +is_success(achieved_goal, desired_goal, info) np.ndarray
        +compute_reward(achieved_goal, desired_goal, info) np.ndarray
    }
    
    Task <|-- Reach
```

**Constructor Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `sim` | `PyBullet` | Required | Simulation instance |
| `get_ee_position` | `callable` | Required | Function returning end-effector position |
| `reward_type` | `str` | `"sparse"` | Either `"sparse"` or `"dense"` |
| `distance_threshold` | `float` | `0.05` | Success threshold in meters |
| `goal_range` | `float` | `0.3` | Size of goal sampling cube in meters |

Sources: [panda_gym/envs/tasks/reach.py:9-25](), [panda_gym/envs/core.py:159-195]()

## Scene Setup

The task creates a minimal scene consisting of a ground plane, table, and target sphere. The scene is created once during initialization.

```mermaid
graph TB
    subgraph "Scene Objects"
        PLANE["Plane<br/>z_offset = -0.4<br/>(ground surface)"]
        TABLE["Table<br/>length=1.1, width=0.7, height=0.4<br/>x_offset=-0.3"]
        TARGET["Target Sphere<br/>body_name='target'<br/>radius=0.02<br/>mass=0.0<br/>ghost=True<br/>rgba=[0.1, 0.9, 0.1, 0.3]"]
    end
    
    PLANE -->|"Supports"| TABLE
    TABLE -->|"Provides workspace"| TARGET
    
    style PLANE fill:#fff
    style TABLE fill:#fff
    style TARGET fill:#fff
```

The target sphere has the following properties:
- **Ghost Object:** `mass=0.0` and `ghost=True` make it non-physical (no collisions)
- **Visual Marker:** Semi-transparent green color (RGB: 0.1, 0.9, 0.1, alpha: 0.3)
- **Small Radius:** 0.02 meters (2 cm) for precise visual feedback

Sources: [panda_gym/envs/tasks/reach.py:27-37]()

## Goal Sampling

Goals are uniformly sampled from a cubic region above the table surface on each episode reset.

**Sampling Region:**

| Axis | Minimum | Maximum | Range |
|------|---------|---------|-------|
| x | -0.15 m | +0.15 m | 0.3 m |
| y | -0.15 m | +0.15 m | 0.3 m |
| z | 0.0 m | +0.3 m | 0.3 m |

The region is centered at the origin (0, 0, 0) in the robot's reference frame, with the table surface at z=0.

```mermaid
sequenceDiagram
    participant Env as "RobotTaskEnv"
    participant Reach as "Reach Task"
    participant Sim as "PyBullet"
    participant RNG as "np_random"
    
    Env->>Reach: reset()
    Reach->>Reach: _sample_goal()
    Reach->>RNG: uniform(goal_range_low, goal_range_high)
    RNG-->>Reach: goal [x, y, z]
    Reach->>Sim: set_base_pose("target", goal, orientation)
    Note over Sim: Target sphere moved to goal position
    Reach-->>Env: (goal sampled and visualized)
```

The `_sample_goal()` method at [panda_gym/envs/tasks/reach.py:50-53]() uses the environment's random number generator for reproducibility:

```python
goal = self.np_random.uniform(self.goal_range_low, self.goal_range_high)
```

Sources: [panda_gym/envs/tasks/reach.py:46-53](), [panda_gym/envs/tasks/reach.py:22-23]()

## Observation Space

The Reach task follows the goal-conditioned reinforcement learning paradigm with a dictionary observation space containing three components:

### Task-Specific Observations

The `get_obs()` method returns an **empty array** at [panda_gym/envs/tasks/reach.py:39-40](). All necessary information is captured by the achieved goal and desired goal.

### Achieved Goal

The `get_achieved_goal()` method returns the current end-effector position as a 3D coordinate:

```python
ee_position = np.array(self.get_ee_position())
return ee_position  # shape: (3,)
```

The `get_ee_position` function is provided during initialization and typically calls the robot's `get_link_position()` method for the end-effector link.

### Desired Goal

The desired goal is retrieved via the inherited `get_goal()` method from the `Task` base class, returning the sampled target position as a 3D coordinate (shape: `(3,)`).

### Complete Observation Dictionary

When integrated into `RobotTaskEnv`, the complete observation has this structure:

| Key | Shape | Description |
|-----|-------|-------------|
| `observation` | `(n,)` | Concatenation of robot observation + task observation (task returns empty array) |
| `achieved_goal` | `(3,)` | Current end-effector position (x, y, z) |
| `desired_goal` | `(3,)` | Target position (x, y, z) |

Sources: [panda_gym/envs/tasks/reach.py:39-48](), [panda_gym/envs/core.py:265-274]()

## Success Criteria

Success is determined by the Euclidean distance between the achieved goal (end-effector position) and the desired goal (target position).

```mermaid
graph LR
    AG["Achieved Goal<br/>(end-effector position)"]
    DG["Desired Goal<br/>(target position)"]
    DIST["Euclidean Distance<br/>d = ||achieved - desired||"]
    THRESH["Distance Threshold<br/>0.05 meters"]
    SUCCESS["is_success<br/>bool"]
    
    AG --> DIST
    DG --> DIST
    DIST --> COMP["Compare"]
    THRESH --> COMP
    COMP -->|"d < threshold"| SUCCESS
    
    style SUCCESS fill:#fff
```

The `is_success()` method at [panda_gym/envs/tasks/reach.py:55-57]() implements this check:

```python
d = distance(achieved_goal, desired_goal)
return np.array(d < self.distance_threshold, dtype=bool)
```

Where:
- `distance()` is a utility function computing Euclidean distance
- `self.distance_threshold` defaults to 0.05 meters (5 cm)
- Returns a boolean numpy array for vectorized computation

Sources: [panda_gym/envs/tasks/reach.py:55-57](), [panda_gym/utils.py:1-6]()

## Reward Computation

The task supports two reward types: **sparse** and **dense**, configurable via the `reward_type` parameter.

### Sparse Reward

Returns `-1.0` if the distance exceeds the threshold, `0.0` if within threshold:

```python
if self.reward_type == "sparse":
    return -np.array(d > self.distance_threshold, dtype=np.float32)
```

### Dense Reward

Returns the negative Euclidean distance, providing gradient information:

```python
else:
    return -d.astype(np.float32)
```

**Comparison:**

| Reward Type | Formula | Range | Learning Difficulty |
|-------------|---------|-------|---------------------|
| Sparse | `-1.0` if `d > 0.05` else `0.0` | `{-1.0, 0.0}` | Harder (requires exploration) |
| Dense | `-d` | `(-∞, 0.0]` | Easier (gradient signal) |

```mermaid
graph TB
    subgraph "Reward Computation Flow"
        AG["achieved_goal"]
        DG["desired_goal"]
        DIST["distance(achieved_goal, desired_goal)"]
        TYPE{{"reward_type<br/>parameter"}}
        SPARSE["Sparse Reward<br/>-float(d > threshold)"]
        DENSE["Dense Reward<br/>-d"]
        REWARD["reward value"]
    end
    
    AG --> DIST
    DG --> DIST
    DIST --> TYPE
    TYPE -->|"'sparse'"| SPARSE
    TYPE -->|"'dense'"| DENSE
    SPARSE --> REWARD
    DENSE --> REWARD
    
    style REWARD fill:#fff
```

Sources: [panda_gym/envs/tasks/reach.py:59-64]()

## Integration with Environment

The `Reach` task is composed with the `Panda` robot via `RobotTaskEnv` to create complete environments. The task interacts with the environment lifecycle through specific method calls.

```mermaid
sequenceDiagram
    participant User
    participant RTE as "RobotTaskEnv"
    participant Panda as "Panda Robot"
    participant Reach as "Reach Task"
    
    Note over User,Reach: Episode Reset
    User->>RTE: reset()
    RTE->>Panda: reset()
    RTE->>Reach: reset()
    Reach->>Reach: _sample_goal()
    Note over Reach: Target sphere positioned
    RTE->>Panda: get_obs()
    RTE->>Reach: get_obs()
    RTE->>Reach: get_achieved_goal()
    RTE->>Reach: get_goal()
    RTE-->>User: observation dict
    
    Note over User,Reach: Episode Step
    User->>RTE: step(action)
    RTE->>Panda: set_action(action)
    Note over RTE: sim.step() - physics update
    RTE->>Panda: get_obs()
    RTE->>Reach: get_obs()
    RTE->>Reach: get_achieved_goal()
    RTE->>Reach: get_goal()
    RTE->>Reach: compute_reward(achieved_goal, desired_goal, info)
    Reach-->>RTE: reward
    RTE->>Reach: is_success(achieved_goal, desired_goal, info)
    Reach-->>RTE: is_success
    RTE-->>User: obs, reward, terminated, truncated, info
```

**Key Integration Points:**

1. **Initialization:** `get_ee_position` callback is passed from the robot to the task at [panda_gym/envs/tasks/reach.py:13]()
2. **Reset:** Task samples a new goal and positions the target marker
3. **Observation:** Task provides achieved goal (end-effector position) and desired goal
4. **Reward:** Task computes reward based on distance and reward type
5. **Termination:** Task determines success via `is_success()` method

Sources: [panda_gym/envs/tasks/reach.py:9-65](), [panda_gym/envs/core.py:197-326]()

## Environment Variants

The Reach task is used to create four environment variants through different control and reward configurations:

| Environment ID | Control Type | Reward Type |
|----------------|--------------|-------------|
| `PandaReach-v3` | End-effector | Sparse |
| `PandaReachDense-v3` | End-effector | Dense |
| `PandaReachJoints-v3` | Joint | Sparse |
| `PandaReachJointsDense-v3` | Joint | Dense |

All variants share the same task logic but differ in:
- **Control Interface:** End-effector position control vs. joint angle control (see [Panda Robot](#4.2))
- **Reward Signal:** Sparse binary reward vs. dense distance-based reward

For details on how these variants are registered, see [Environment Registration System](#3.3).

Sources: [panda_gym/envs/tasks/reach.py:1-65]()

## Usage Example

```python
import gymnasium as gym
import panda_gym

# Create environment with sparse rewards
env = gym.make("PandaReach-v3", render_mode="human")

# Reset and get initial observation
observation, info = env.reset()

# observation is a dictionary with:
# - observation['observation']: robot state (end-effector pos, vel, etc.)
# - observation['achieved_goal']: current end-effector position [x, y, z]
# - observation['desired_goal']: target position [x, y, z]

for _ in range(1000):
    # Random action (end-effector control)
    action = env.action_space.sample()
    
    # Step environment
    observation, reward, terminated, truncated, info = env.step(action)
    
    # Check if target reached
    if info['is_success']:
        print("Target reached!")
        break

env.close()
```

Sources: [panda_gym/envs/tasks/reach.py:1-65](), [panda_gym/envs/core.py:197-326]()

---

