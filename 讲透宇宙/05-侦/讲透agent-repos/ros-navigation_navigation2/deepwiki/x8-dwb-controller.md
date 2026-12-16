<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page DWB Controller · fetched 2026-11-19 -->

# DWB Controller

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_controller/README.md](nav2_controller/README.md)
- [nav2_core/README.md](nav2_core/README.md)
- [nav2_core/include/nav2_core/controller.hpp](nav2_core/include/nav2_core/controller.hpp)
- [nav2_dwb_controller/dwb_core/include/dwb_core/dwb_local_planner.hpp](nav2_dwb_controller/dwb_core/include/dwb_core/dwb_local_planner.hpp)
- [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp](nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp)
- [nav2_msgs/srv/GetCostmap.srv](nav2_msgs/srv/GetCostmap.srv)

</details>



## Purpose and Scope

This page documents the DWB (Dynamic Window-Based) local planner plugin for Nav2. It covers the plugin's architecture, the trajectory generation and scoring pipeline, the available critic plugins, and configuration parameters. The DWB controller is one of several controller plugins that can be loaded by the Controller Server; for details on how the Controller Server loads and manages controller plugins, see [2.5.1](#2.5.1). For alternative controller implementations, see [2.5.2](#2.5.2) (Regulated Pure Pursuit) and [2.5.3](#2.5.3) (MPPI).

---

## Overview

DWB is a plugin-based local planner that implements `nav2_core::Controller`. Its approach is:

1. At each control cycle, a `TrajectoryGenerator` samples a set of candidate velocity commands within a **dynamic window** constrained by the robot's current speed and acceleration limits.
2. Each candidate velocity is simulated forward in time to produce a `Trajectory2D`.
3. Each trajectory is scored by a stack of `TrajectoryCritic` plugins.
4. The trajectory with the **lowest total score** is selected and the corresponding velocity is returned as the command.

This design separates the generation of candidate motions from the evaluation of those motions, making it straightforward to compose custom behaviors by mixing and matching critic plugins.

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:59-401](), [nav2_dwb_controller/dwb_core/include/dwb_core/dwb_local_planner.hpp:57-218]()

---

## Package Layout

The DWB controller lives under `nav2_dwb_controller/` and is split into several sub-packages:

| Sub-package | Contents |
|---|---|
| `dwb_core` | `DWBLocalPlanner`, `TrajectoryCritic`, `TrajectoryGenerator` base classes, `DWBPublisher` |
| `dwb_critics` | Built-in critic plugins (obstacle, path distance, goal alignment, etc.) |
| `dwb_plugins` | Built-in trajectory generator plugins (`StandardTrajectoryGenerator`, `LimitedAccelGenerator`) |
| `dwb_msgs` | Custom message types: `Trajectory2D`, `TrajectoryScore`, `CriticScore`, `LocalPlanEvaluation` |
| `nav_2d_utils` | 2D/3D twist conversion utilities used throughout DWB |

---

## Architecture

**Diagram: DWB Class Architecture**

```mermaid
classDiagram
    class "nav2_core::Controller" {
        <<interface>>
        +configure()
        +activate()
        +deactivate()
        +cleanup()
        +newPathReceived()
        +computeVelocityCommands()
        +setSpeedLimit()
    }

    class "dwb_core::DWBLocalPlanner" {
        -traj_generator_ : TrajectoryGenerator::Ptr
        -critics_ : vector~TrajectoryCritic::Ptr~
        -pub_ : DWBPublisher
        +configure()
        +computeVelocityCommands()
        +scoreTrajectory()
        #coreScoringAlgorithm()
        #loadCritics()
    }

    class "dwb_core::TrajectoryGenerator" {
        <<interface>>
        +initialize()
        +startNewIteration()
        +hasMoreTwists()
        +nextTwist()
        +generateTrajectory()
        +setSpeedLimit()
    }

    class "dwb_core::TrajectoryCritic" {
        <<interface>>
        +initialize()
        +reset()
        +prepare()
        +scoreTrajectory()
        +debrief()
        +getScale()
        +getName()
    }

    class "dwb_core::DWBPublisher" {
        +publishLocalPlan()
        +publishEvaluation()
        +publishCostGrid()
        +shouldRecordEvaluation()
    }

    class "dwb_plugins::StandardTrajectoryGenerator" {
        +startNewIteration()
        +hasMoreTwists()
        +nextTwist()
        +generateTrajectory()
    }

    "nav2_core::Controller" <|-- "dwb_core::DWBLocalPlanner"
    "dwb_core::DWBLocalPlanner" --> "dwb_core::TrajectoryGenerator"
    "dwb_core::DWBLocalPlanner" --> "dwb_core::TrajectoryCritic"
    "dwb_core::DWBLocalPlanner" --> "dwb_core::DWBPublisher"
    "dwb_core::TrajectoryGenerator" <|-- "dwb_plugins::StandardTrajectoryGenerator"
```

Sources: [nav2_dwb_controller/dwb_core/include/dwb_core/dwb_local_planner.hpp:61-214](), [nav2_core/include/nav2_core/controller.hpp:59-148]()

---

## Core Scoring Algorithm

The central method is `coreScoringAlgorithm`, called from `computeVelocityCommands`. It iterates over every candidate twist produced by the `TrajectoryGenerator`, generates the simulated trajectory for each, and passes it through all loaded critics.

**Diagram: computeVelocityCommands Execution Flow**

```mermaid
flowchart TD
    A["computeVelocityCommands(pose, velocity, ...)"]
    B["critic->prepare() for each TrajectoryCritic"]
    C["coreScoringAlgorithm(pose, velocity, results)"]
    D["traj_generator_->startNewIteration(velocity)"]
    E{"traj_generator_->hasMoreTwists()"}
    F["twist = traj_generator_->nextTwist()"]
    G["traj = traj_generator_->generateTrajectory(pose, velocity, twist)"]
    H["scoreTrajectory(traj, best.total)"]
    I{"score < best ?"}
    J["update best"]
    K{"IllegalTrajectoryException?"}
    L["tracker.addIllegalTrajectory(e)"]
    M{"best.total < 0 ?"}
    N["throw NoLegalTrajectoriesException"]
    O["critic->debrief(cmd_vel) for each critic"]
    P["pub_->publishLocalPlan()"]
    Q["return cmd_vel (best.traj.velocity)"]

    A --> B
    B --> C
    C --> D
    D --> E
    E -- "yes" --> F
    F --> G
    G --> H
    H --> K
    K -- "no" --> I
    I -- "yes" --> J
    J --> E
    I -- "no" --> E
    K -- "yes" --> L
    L --> E
    E -- "no" --> M
    M -- "yes" --> N
    M -- "no" --> O
    O --> P
    P --> Q
```

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:237-363]()

### `scoreTrajectory`

[nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:365-394]()

For a single trajectory, each critic's `scoreTrajectory()` return value is multiplied by that critic's `scale` and accumulated into a total. When `short_circuit_trajectory_evaluation` is `true`, scoring stops early if the running total already exceeds the current best score, since scores can only increase.

```
total_score += critic->scoreTrajectory(traj) * critic->getScale()
```

A critic with `scale == 0.0` is skipped entirely. If a critic throws `IllegalTrajectoryException`, the whole trajectory is rejected.

---

## Plugin Interfaces

### `TrajectoryGenerator`

Defined in `dwb_core/trajectory_generator.hpp`. Implementations must provide:

| Method | Purpose |
|---|---|
| `startNewIteration(velocity)` | Reset the sample iterator for this control cycle |
| `hasMoreTwists()` | Check whether samples remain |
| `nextTwist()` | Return the next sampled velocity command |
| `generateTrajectory(pose, velocity, cmd_vel)` | Simulate the robot forward from `pose` under `cmd_vel`, returning a `Trajectory2D` |
| `setSpeedLimit(speed_limit, percentage)` | Apply an externally imposed speed cap |

The built-in implementation is `dwb_plugins::StandardTrajectoryGenerator`. It discretizes the reachable velocity space (bounded by current velocity, acceleration limits, and min/max velocity parameters) into a grid of candidate twists.

### `TrajectoryCritic`

Defined in `dwb_core/trajectory_critic.hpp`. Each critic plugin must implement:

| Method | Purpose |
|---|---|
| `initialize(node, name, planner_name, costmap_ros)` | One-time setup |
| `reset()` | Called when a new global plan is received |
| `prepare(pose, velocity, goal, global_plan)` | Pre-computation step called once per control cycle before any scoring |
| `scoreTrajectory(traj)` | Return a scalar score for a single trajectory (lower is better; throw `IllegalTrajectoryException` to discard) |
| `debrief(cmd_vel)` | Called after the best command is selected (allows stateful critics to update internal state) |
| `getScale()` | Return the weight multiplier for this critic |

---

## Built-in Critic Plugins

All built-in critics live in the `dwb_critics` namespace and are loaded from the `dwb_critics` package.

| Plugin Class | Short Name | Purpose |
|---|---|---|
| `dwb_critics::BaseObstacleCritic` | `BaseObstacle` | Scores the **endpoint** of a trajectory by its costmap value; discards trajectories landing in lethal or inscribed-lethal cells |
| `dwb_critics::ObstacleFootprintCritic` | `ObstacleFootprint` | Checks the robot's full footprint at each pose along the trajectory against the costmap |
| `dwb_critics::PathDistCritic` | `PathDist` | Penalizes the distance from the trajectory endpoint to the closest point on the global path (using a pre-computed map grid) |
| `dwb_critics::GoalDistCritic` | `GoalDist` | Penalizes the distance from the trajectory endpoint to the goal (using a pre-computed map grid) |
| `dwb_critics::PathAlignCritic` | `PathAlign` | Rewards alignment of the robot's heading with the global path at the trajectory endpoint |
| `dwb_critics::GoalAlignCritic` | `GoalAlign` | Rewards alignment of the robot's heading toward the goal at the trajectory endpoint |
| `dwb_critics::RotateToGoalCritic` | `RotateToGoal` | When near the goal, penalizes non-zero linear velocity and rewards rotation toward the goal heading |
| `dwb_critics::OscillationCritic` | `Oscillation` | Penalizes velocity commands that reverse recent motion direction to suppress oscillation |
| `dwb_critics::PreferForwardCritic` | `PreferForward` | Applies a penalty to any trajectory with negative linear velocity (discourages backward motion) |
| `dwb_critics::MapGridCritic` | `MapGrid` | Base class for distance-to-path and distance-to-goal critics; rarely used directly |

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:144-190]()

**Diagram: Critic Plugin Loading**

```mermaid
flowchart LR
    params["ROS Parameter\n'<planner>.critics' list"]
    loader["pluginlib::ClassLoader\n<dwb_core::TrajectoryCritic>"]
    resolve["DWBLocalPlanner::resolveCriticClassName()\nappend 'Critic' suffix\nprepend default namespace"]
    instance["TrajectoryCritic::Ptr\n(created via createUniqueInstance)"]
    init["critic->initialize(node, name, planner_name, costmap_ros)"]
    vec["critics_ vector"]

    params --> loader
    loader --> resolve
    resolve --> instance
    instance --> init
    init --> vec
```

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:126-190]()

---

## Lifecycle Integration

`DWBLocalPlanner` follows the Nav2 lifecycle pattern. Plugin-level state transitions delegate to sub-components:

| Transition | DWBLocalPlanner action |
|---|---|
| `configure` | Declares parameters, creates `DWBPublisher`, instantiates `TrajectoryGenerator`, calls `loadCritics()` |
| `activate` | Calls `pub_->on_activate()` and `traj_generator_->activate()` |
| `deactivate` | Calls `pub_->on_deactivate()` and `traj_generator_->deactivate()` |
| `cleanup` | Calls `pub_->on_cleanup()`, resets `traj_generator_` |
| `newPathReceived` | Calls `critic->reset()` on all critics and `traj_generator_->reset()` |

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:104-198]()

---

## Configuration Parameters

All parameters are declared under the plugin's namespace (the name given to the controller in the Controller Server's plugin list).

### Top-Level Parameters

| Parameter | Type | Default | Description |
|---|---|---|---|
| `trajectory_generator_name` | string | `dwb_plugins::StandardTrajectoryGenerator` | Fully-qualified pluginlib class name for the trajectory generator |
| `critics` | string[] | *(required)* | Ordered list of critic plugin names to load |
| `default_critic_namespaces` | string[] | `["dwb_critics"]` | Namespaces searched when resolving short critic names |
| `debug_trajectory_details` | bool | `false` | When `true`, logs detailed rejection statistics when no valid trajectory is found |
| `short_circuit_trajectory_evaluation` | bool | `true` | Stop scoring a trajectory once its running total exceeds the current best |

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:79-85](), [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:152-163]()

### Per-Critic Parameters

Each critic named in the `critics` list can optionally have a `.class` sub-parameter to specify its fully-qualified plugin class (useful when using a custom name for a built-in critic):

```
<planner>.<CriticName>.class: "dwb_critics::ObstacleFootprintCritic"
<planner>.<CriticName>.scale: 1.0
```

If `.class` is not specified, the critic name itself is used as the class name (with `Critic` suffix and default namespace resolution applied automatically).

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:166-188]()

### Example Configuration

```yaml
controller_server:
  ros__parameters:
    controller_plugins: ["FollowPath"]
    FollowPath:
      plugin: "dwb_core::DWBLocalPlanner"
      trajectory_generator_name: dwb_plugins::StandardTrajectoryGenerator
      short_circuit_trajectory_evaluation: true
      debug_trajectory_details: false
      critics: ["RotateToGoal", "Oscillation", "BaseObstacle", "GoalAlign", "PathAlign", "PathDist", "GoalDist"]
      BaseObstacle.scale: 0.02
      PathAlign.scale: 32.0
      GoalAlign.scale: 24.0
      PathDist.scale: 32.0
      GoalDist.scale: 24.0
      RotateToGoal.scale: 32.0
```

---

## Debug Publishing

`DWBPublisher` (in `dwb_core/publisher.hpp`) is responsible for diagnostic output. When `shouldRecordEvaluation()` returns `true`, a `dwb_msgs::msg::LocalPlanEvaluation` message is populated with scores for every candidate trajectory and published. This is used for visualization and tuning.

| Published topic | Message type | Content |
|---|---|---|
| `<planner>/local_plan` | `nav_msgs/Path` | The selected (best-scoring) trajectory |
| `<planner>/evaluation` | `dwb_msgs/LocalPlanEvaluation` | Scores for all evaluated trajectories |
| `<planner>/cost_grid` | `nav2_msgs/Costmap` | Per-cell critic cost values for visualization |

Sources: [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:207-235](), [nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:270-294]()

---

## Plugin Registration

`DWBLocalPlanner` is registered as a `nav2_core::Controller` plugin via the standard pluginlib macro at the bottom of `dwb_local_planner.cpp`:

[nav2_dwb_controller/dwb_core/src/dwb_local_planner.cpp:398-401]()

```cpp
PLUGINLIB_EXPORT_CLASS(
  dwb_core::DWBLocalPlanner,
  nav2_core::Controller)
```

The plugin description XML in the `dwb_core` package maps this class to its base class, allowing the Controller Server to discover and instantiate it by name.

---

