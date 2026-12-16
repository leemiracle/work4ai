<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Controller Server · fetched 2026-11-19 -->

# Controller Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/decorator/path_longer_on_approach.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/decorator/path_longer_on_approach.hpp)
- [nav2_behavior_tree/plugins/decorator/path_longer_on_approach.cpp](nav2_behavior_tree/plugins/decorator/path_longer_on_approach.cpp)
- [nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_through_poses.hpp](nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_through_poses.hpp)
- [nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_to_pose.hpp](nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_to_pose.hpp)
- [nav2_bt_navigator/src/navigators/navigate_through_poses.cpp](nav2_bt_navigator/src/navigators/navigate_through_poses.cpp)
- [nav2_bt_navigator/src/navigators/navigate_to_pose.cpp](nav2_bt_navigator/src/navigators/navigate_to_pose.cpp)
- [nav2_controller/include/nav2_controller/controller_server.hpp](nav2_controller/include/nav2_controller/controller_server.hpp)
- [nav2_controller/include/nav2_controller/plugins/axis_goal_checker.hpp](nav2_controller/include/nav2_controller/plugins/axis_goal_checker.hpp)
- [nav2_controller/include/nav2_controller/plugins/feasible_path_handler.hpp](nav2_controller/include/nav2_controller/plugins/feasible_path_handler.hpp)
- [nav2_controller/include/nav2_controller/plugins/pose_progress_checker.hpp](nav2_controller/include/nav2_controller/plugins/pose_progress_checker.hpp)
- [nav2_controller/include/nav2_controller/plugins/position_goal_checker.hpp](nav2_controller/include/nav2_controller/plugins/position_goal_checker.hpp)
- [nav2_controller/include/nav2_controller/plugins/simple_goal_checker.hpp](nav2_controller/include/nav2_controller/plugins/simple_goal_checker.hpp)
- [nav2_controller/include/nav2_controller/plugins/simple_progress_checker.hpp](nav2_controller/include/nav2_controller/plugins/simple_progress_checker.hpp)
- [nav2_controller/include/nav2_controller/plugins/stopped_goal_checker.hpp](nav2_controller/include/nav2_controller/plugins/stopped_goal_checker.hpp)
- [nav2_controller/plugins/axis_goal_checker.cpp](nav2_controller/plugins/axis_goal_checker.cpp)
- [nav2_controller/plugins/feasible_path_handler.cpp](nav2_controller/plugins/feasible_path_handler.cpp)
- [nav2_controller/plugins/pose_progress_checker.cpp](nav2_controller/plugins/pose_progress_checker.cpp)
- [nav2_controller/plugins/position_goal_checker.cpp](nav2_controller/plugins/position_goal_checker.cpp)
- [nav2_controller/plugins/simple_goal_checker.cpp](nav2_controller/plugins/simple_goal_checker.cpp)
- [nav2_controller/plugins/simple_progress_checker.cpp](nav2_controller/plugins/simple_progress_checker.cpp)
- [nav2_controller/plugins/stopped_goal_checker.cpp](nav2_controller/plugins/stopped_goal_checker.cpp)
- [nav2_controller/plugins/test/axis_goal_checker.cpp](nav2_controller/plugins/test/axis_goal_checker.cpp)
- [nav2_controller/plugins/test/goal_checker.cpp](nav2_controller/plugins/test/goal_checker.cpp)
- [nav2_controller/plugins/test/progress_checker.cpp](nav2_controller/plugins/test/progress_checker.cpp)
- [nav2_controller/src/controller_server.cpp](nav2_controller/src/controller_server.cpp)
- [nav2_msgs/action/BackUp.action](nav2_msgs/action/BackUp.action)
- [nav2_msgs/action/ComputePathToPose.action](nav2_msgs/action/ComputePathToPose.action)
- [nav2_msgs/action/FollowPath.action](nav2_msgs/action/FollowPath.action)
- [nav2_msgs/action/NavigateThroughPoses.action](nav2_msgs/action/NavigateThroughPoses.action)
- [nav2_msgs/action/NavigateToPose.action](nav2_msgs/action/NavigateToPose.action)
- [nav2_msgs/action/Spin.action](nav2_msgs/action/Spin.action)
- [nav2_msgs/msg/TrackingFeedback.msg](nav2_msgs/msg/TrackingFeedback.msg)
- [nav2_simple_commander/nav2_simple_commander/example_nav_through_poses.py](nav2_simple_commander/nav2_simple_commander/example_nav_through_poses.py)
- [nav2_simple_commander/nav2_simple_commander/example_nav_to_pose.py](nav2_simple_commander/nav2_simple_commander/example_nav_to_pose.py)
- [nav2_smoother/src/nav2_smoother.cpp](nav2_smoother/src/nav2_smoother.cpp)
- [nav2_util/src/path_utils.cpp](nav2_util/src/path_utils.cpp)

</details>



## Purpose and Scope

This page documents the `ControllerServer` lifecycle node in the `nav2_controller` package. It covers the `FollowPath` action server interface, the control loop execution model, plugin loading and selection, speed limit subscription, and the `TrackingFeedback` mechanism.

For descriptions of specific controller algorithm implementations, see [Regulated Pure Pursuit](#2.5.2), [MPPI Controller](#2.5.3), and [DWB Controller](#2.5.4). For the local costmap that the controller server depends on, see [Environment Representation](#2.2). For an overview of how the controller server fits into the broader navigation pipeline, see [Local Path Control](#2.5).

---

## Role in the Navigation Stack

The `ControllerServer` sits between the global path planner and the robot's actuators. It receives a global path from the Behavior Tree Navigator (via the `FollowPath` action), then repeatedly computes and publishes velocity commands to drive the robot along that path until the goal is reached or an error occurs.

**Data flow diagram**

```mermaid
flowchart LR
  BT["\"BtNavigator\n(FollowPath action client)\""]
  CS["\"ControllerServer\n(follow_path action server)\""]
  LC["\"local_costmap\n(Costmap2DROS)\""]
  OD["\"odom topic\n(OdomSmoother)\""]
  SL["\"speed_limit topic\""]
  CV["\"cmd_vel topic\""]
  TF["\"tracking_feedback topic\""]
  TP["\"transformed_global_plan topic\""]

  BT -->|"nav2_msgs/action/FollowPath"| CS
  LC -->|"costmap + TF"| CS
  OD -->|"Twist"| CS
  SL -->|"SpeedLimit"| CS
  CS -->|"TwistStamped"| CV
  CS -->|"TrackingFeedback"| TF
  CS -->|"nav_msgs/Path"| TP
```

Sources: [nav2_controller/include/nav2_controller/controller_server.hpp:1-291](), [nav2_controller/src/controller_server.cpp:37-51]()

---

## FollowPath Action Interface

The `ControllerServer` exposes a single action server named `follow_path`, typed `nav2_msgs::action::FollowPath`.

### Goal Fields

| Field | Type | Description |
|---|---|---|
| `path` | `nav_msgs/Path` | The global path to follow |
| `controller_id` | `string` | Name of the controller plugin to use |
| `goal_checker_id` | `string` | Name of the goal checker plugin to use |
| `progress_checker_id` | `string` | Name of the progress checker plugin to use |
| `path_handler_id` | `string` | Name of the path handler plugin to use |

If any ID field is empty and exactly one plugin of that type is loaded, the server uses that plugin and emits a one-time warning.

### Result Fields

| Error Code Constant | Value | Meaning |
|---|---|---|
| `NONE` | 0 | Success |
| `UNKNOWN` | 100 | Unclassified error |
| `INVALID_CONTROLLER` | 101 | Requested controller ID not found |
| `TF_ERROR` | 102 | Transform failure |
| `INVALID_PATH` | 103 | Path is empty or invalid |
| `PATIENCE_EXCEEDED` | 104 | `failure_tolerance` window expired |
| `FAILED_TO_MAKE_PROGRESS` | 105 | Progress checker failed |
| `NO_VALID_CONTROL` | 106 | Controller could not compute a command |
| `CONTROLLER_TIMED_OUT` | 107 | Costmap stalled waiting for update |

### Feedback Fields

Feedback is published each control cycle as an `Action::Feedback` message wrapping a `nav2_msgs::msg::TrackingFeedback`.

Sources: [nav2_msgs/action/FollowPath.action:1-31](), [nav2_controller/src/controller_server.cpp:546-625]()

---

## Lifecycle Transitions

The `ControllerServer` class (`nav2_controller::ControllerServer`) extends `nav2::LifecycleNode`.

**Lifecycle transition diagram**

```mermaid
stateDiagram-v2
  [*] --> Unconfigured
  Unconfigured --> Configured : "on_configure()\nLoad plugins, create\naction server,\ncreate costmap thread"
  Configured --> Active : "on_activate()\nActivate costmap,\ncontrollers, publishers,\naction server"
  Active --> Configured : "on_deactivate()\nPublish zero velocity,\ndeactivate everything"
  Configured --> Unconfigured : "on_cleanup()\nClear all plugin maps,\nreset all resources"
  Active --> [*] : "on_shutdown()"
```

### `on_configure`

[nav2_controller/src/controller_server.cpp:62-216]()

1. Starts the `local_costmap` (`Costmap2DROS`) in its own thread via `nav2::NodeThread`.
2. Instantiates a `ParameterHandler` to read all server-level parameters.
3. Uses `pluginlib::ClassLoader` to instantiate each plugin type in order: progress checkers → goal checkers → path handlers → controllers. Each controller is immediately configured by calling `controller->configure(node, id, tf_buffer, costmap_ros)`.
4. Creates an `OdomSmoother` subscriber, a `TwistPublisher` on `cmd_vel`, and publishers for `transformed_global_plan` and `tracking_feedback`.
5. Creates the `follow_path` action server, binding `computeControl` as the execution callback.
6. Creates a subscription to the speed limit topic.

### `on_activate`

[nav2_controller/src/controller_server.cpp:218-255]()

- Activates the costmap, all controller plugins, publishers, and the action server.
- Initializes progress checkers, goal checkers, and path handlers (they receive the node and costmap references here).
- Creates a bond with the lifecycle manager.

### `on_deactivate`

[nav2_controller/src/controller_server.cpp:257-287]()

- Deactivates the action server and all controllers.
- Deactivates the costmap (which may already have fired its own deactivation).
- Publishes a zero-velocity command before deactivating the velocity publisher.
- Destroys the lifecycle bond.

### `on_cleanup`

[nav2_controller/src/controller_server.cpp:289-318]()

- Calls `cleanup()` on all controller plugins, then clears all plugin maps.
- Resets all shared pointers (action server, publishers, subscribers, costmap thread).

Sources: [nav2_controller/src/controller_server.cpp:62-318]()

---

## Control Loop

The `computeControl()` method is the action server callback. It runs in the action server's dedicated spin thread.

**Control loop flow**

```mermaid
flowchart TD
  A["\"computeControl() called\""]
  B["\"Resolve plugin IDs\nfindControllerId\nfindGoalCheckerId\nfindProgressCheckerId\nfindPathHandlerId\""]
  C["\"setPlannerPath(goal->path)\nReset progress checker\""]
  D["\"Wait: costmap isCurrent()\""]
  E["\"updateGlobalPath()\n(handle preemption)\""]
  F["\"computeAndPublishVelocity()\""]
  G{"\"isGoalReached()\""}
  H["\"sleep to controller_frequency\""]
  I["\"onGoalExit(false)\nsucceeded_current()\""]
  J["\"onGoalExit(true)\nterminate_current(result)\""]
  K{"\"cancel requested?\""}

  A --> B --> C --> D --> K
  K -->|"yes"| J
  K -->|"no"| E --> F --> G
  G -->|"yes"| I
  G -->|"no"| H --> D
  F -->|"exception"| J
```

Sources: [nav2_controller/src/controller_server.cpp:447-626]()

### `computeAndPublishVelocity`

[nav2_controller/src/controller_server.cpp:651-788]()

Each cycle:

1. **Robot pose**: `getRobotPose` fetches from `costmap_ros_->getRobotPose`.
2. **Progress check**: `progress_checkers_[current_progress_checker_]->check(pose)` — throws `FailedToMakeProgress` if the robot is stuck.
3. **Odometry**: `odom_sub_->getRawTwist()` is thresholded by `getThresholdedTwist` using `min_x_velocity_threshold`, `min_y_velocity_threshold`, `min_theta_velocity_threshold`.
4. **Path transformation**: The path handler provides a transformed goal pose and a pruned local plan segment (`findPlanSegment`, `transformLocalPlan`). The transformed plan is published on `transformed_global_plan`.
5. **Velocity computation**: `controllers_[current_controller_]->computeVelocityCommands(pose, twist, goal_checker, transformed_plan, goal)`.
6. **Patience handling**: If `NoValidControl` is thrown and `failure_tolerance > 0` (or `-1` for infinite patience), zero velocity is issued instead; if the patience window expires, `PatienceExceeded` is re-thrown.
7. **Publish**: `publishVelocity` validates the `TwistStamped` (no NaN/Inf) and publishes to `cmd_vel`.
8. **Tracking feedback**: Computes `position_tracking_error`, `heading_tracking_error`, `distance_to_goal`, `remaining_path_length`, `speed`, and publishes `nav2_msgs::msg::TrackingFeedback`.

### Preemption via `updateGlobalPath`

[nav2_controller/src/controller_server.cpp:790-854]()

Called each cycle before `computeAndPublishVelocity`. If the action server has a pending preempt, it accepts the new goal and calls `setPlannerPath` with the new path. This allows the Behavior Tree to update the path mid-execution without canceling and restarting.

---

## Plugin System

The server manages four plugin categories, each stored in an `std::unordered_map<std::string, Plugin::Ptr>`. Multiple plugins of each type can be loaded; the goal selects which to use by name.

**Plugin class hierarchy**

```mermaid
classDiagram
  class ControllerServer {
    +ControllerMap controllers_
    +GoalCheckerMap goal_checkers_
    +ProgressCheckerMap progress_checkers_
    +PathHandlerMap path_handlers_
    +computeControl()
    +computeAndPublishVelocity()
  }
  class Controller {
    <<interface nav2_core::Controller>>
    +configure()
    +activate()
    +deactivate()
    +cleanup()
    +setPlan()
    +newPathReceived()
    +computeVelocityCommands()
    +setSpeedLimit()
    +cancel()
    +reset()
  }
  class GoalChecker {
    <<interface nav2_core::GoalChecker>>
    +initialize()
    +reset()
    +isGoalReached()
    +getTolerances()
  }
  class ProgressChecker {
    <<interface nav2_core::ProgressChecker>>
    +initialize()
    +check()
    +reset()
  }
  class PathHandler {
    <<interface nav2_core::PathHandler>>
    +initialize()
    +setPlan()
    +getTransformedGoal()
    +findPlanSegment()
    +transformLocalPlan()
  }
  ControllerServer --> Controller
  ControllerServer --> GoalChecker
  ControllerServer --> ProgressChecker
  ControllerServer --> PathHandler
```

Sources: [nav2_controller/include/nav2_controller/controller_server.hpp:54-68](), [nav2_controller/src/controller_server.cpp:39-43]()

---

## Built-in Plugins

### Goal Checker Plugins

| Plugin Class | pluginlib Type | Description |
|---|---|---|
| `SimpleGoalChecker` | `nav2_controller/SimpleGoalChecker` | Checks XY and yaw tolerances. Optionally stateful (skips XY check once inside tolerance). Supports `symmetric_yaw_tolerance`. |
| `StoppedGoalChecker` | `nav2_controller/StoppedGoalChecker` | Extends `SimpleGoalChecker`. Also requires `rot_stopped_velocity` and `trans_stopped_velocity` to be satisfied. |
| `PositionGoalChecker` | `nav2_controller/PositionGoalChecker` | Checks only XY position (`xy_goal_tolerance`). Ignores orientation entirely. |
| `AxisGoalChecker` | `nav2_controller/AxisGoalChecker` | Checks along-path tolerance and cross-track tolerance relative to the final path segment's axis. Supports `is_overshoot_valid`. |

**SimpleGoalChecker parameters**

| Parameter | Default | Description |
|---|---|---|
| `xy_goal_tolerance` | `0.25` m | Maximum XY distance to goal |
| `yaw_goal_tolerance` | `0.25` rad | Maximum yaw error to goal |
| `path_length_tolerance` | `1.0` m | Skip goal check if transformed plan is longer than this |
| `stateful` | `true` | Skip re-checking XY once inside tolerance |
| `symmetric_yaw_tolerance` | `false` | Accept goal yaw or goal yaw ± 180° |

**StoppedGoalChecker additional parameters**

| Parameter | Default | Description |
|---|---|---|
| `rot_stopped_velocity` | `0.25` rad/s | Maximum angular velocity at goal |
| `trans_stopped_velocity` | `0.25` m/s | Maximum linear speed at goal |

Sources: [nav2_controller/plugins/simple_goal_checker.cpp:52-236](), [nav2_controller/plugins/stopped_goal_checker.cpp:52-186](), [nav2_controller/plugins/position_goal_checker.cpp:29-145](), [nav2_controller/plugins/axis_goal_checker.cpp:32-200]()

### Progress Checker Plugins

| Plugin Class | pluginlib Type | Description |
|---|---|---|
| `SimpleProgressChecker` | `nav2_controller/SimpleProgressChecker` | Fails if the robot has not moved `required_movement_radius` meters within `movement_time_allowance` seconds. |
| `PoseProgressChecker` | `nav2_controller/PoseProgressChecker` | Extends `SimpleProgressChecker`. Also considers angular displacement (`required_movement_angle`). |

**SimpleProgressChecker parameters**

| Parameter | Default | Description |
|---|---|---|
| `required_movement_radius` | `0.5` m | Minimum distance the robot must move per time window |
| `movement_time_allowance` | `10.0` s | Time window within which the robot must move |

Sources: [nav2_controller/plugins/simple_progress_checker.cpp:43-157](), [nav2_controller/plugins/pose_progress_checker.cpp:47-96]()

### Path Handler Plugins

| Plugin Class | pluginlib Type | Description |
|---|---|---|
| `FeasiblePathHandler` | `nav2_controller/FeasiblePathHandler` | Prunes the global path at path inversions or large in-place rotations before passing to the controller. Handles frame transformations. |

`FeasiblePathHandler` uses `nav2_util::removePosesAfterFirstConstraint` to crop the path at the first inversion or rotation exceeding a threshold, giving controllers a feasible segment to track.

Sources: [nav2_controller/plugins/feasible_path_handler.cpp:46-200]()

---

## Speed Limit Subscription

The controller server subscribes to `nav2_msgs::msg::SpeedLimit` on the topic named by the `speed_limit_topic` parameter. On each message, `speedLimitCallback` iterates over all loaded controller plugins and calls `setSpeedLimit(speed_limit, percentage)` on each.

[nav2_controller/src/controller_server.cpp:919-925]()

The `SpeedLimit` message uses:
- `speed_limit` — absolute speed cap (m/s) if `percentage` is false, or fraction of maximum if true.
- `percentage` — whether `speed_limit` is a fraction.

This mechanism is used by the costmap speed filter layer (see [Costmap Layers](#2.2.1)) to slow the robot in restricted zones.

---

## Tracking Feedback

Each control cycle, the server computes and publishes `nav2_msgs::msg::TrackingFeedback` on the `tracking_feedback` topic. The same data is embedded in the `FollowPath` action feedback.

**TrackingFeedback fields**

| Field | Type | Description |
|---|---|---|
| `header` | `std_msgs/Header` | Timestamp of the robot pose used |
| `position_tracking_error` | `float32` | Signed cross-track error (m). Positive = robot is left of the path. |
| `heading_tracking_error` | `float32` | Signed heading error (rad). Positive = robot heading is rotated right of path direction. |
| `current_path_index` | `uint32` | Index of the nearest path segment |
| `robot_pose` | `geometry_msgs/PoseStamped` | Current robot pose |
| `distance_to_goal` | `float32` | Euclidean distance to end pose (m) |
| `speed` | `float32` | Current robot linear speed (m/s) |
| `remaining_path_length` | `float32` | Path arc length from current index to end (m) |

The cross-track error is computed using `nav2_util::distance_from_path` which returns a signed distance based on the cross product of the robot position relative to the nearest path segment.

Sources: [nav2_msgs/msg/TrackingFeedback.msg:1-17](), [nav2_controller/src/controller_server.cpp:718-782]()

---

## Key Server-Level Parameters

These parameters belong to the `controller_server` node namespace. Plugin-specific parameters are namespaced under their respective plugin IDs.

| Parameter | Type | Description |
|---|---|---|
| `controller_frequency` | `double` | Control loop rate in Hz |
| `controller_ids` | `string[]` | List of controller plugin instance names |
| `controller_types` | `string[]` | Corresponding pluginlib type strings |
| `goal_checker_ids` | `string[]` | List of goal checker instance names |
| `goal_checker_types` | `string[]` | Corresponding pluginlib type strings |
| `progress_checker_ids` | `string[]` | List of progress checker instance names |
| `progress_checker_types` | `string[]` | Corresponding pluginlib type strings |
| `path_handler_ids` | `string[]` | List of path handler instance names |
| `path_handler_types` | `string[]` | Corresponding pluginlib type strings |
| `odom_topic` | `string` | Odometry topic name |
| `odom_duration` | `double` | Duration (s) for odometry smoothing window |
| `speed_limit_topic` | `string` | Topic for `SpeedLimit` messages |
| `failure_tolerance` | `double` | Seconds before patience expires on `NoValidControl`. `-1` = infinite. `0` = no patience. |
| `publish_zero_velocity` | `bool` | Whether to publish zero velocity on goal exit |
| `min_x_velocity_threshold` | `double` | Odometry threshold below which x velocity reads as zero |
| `min_y_velocity_threshold` | `double` | Same for y velocity |
| `min_theta_velocity_threshold` | `double` | Same for angular velocity |
| `costmap_update_timeout` | `double` | Max seconds to wait for a current costmap |
| `use_realtime_priority` | `bool` | Whether to request soft real-time scheduling for the action server thread |
| `search_window` | `double` | Path search window length (m) for tracking feedback |

Sources: [nav2_controller/src/controller_server.cpp:62-216](), [nav2_controller/include/nav2_controller/controller_server.hpp:236-280]()

---

## Error Handling

The `computeControl` method catches all `nav2_core` exception types and maps them to `FollowPath` result error codes:

| Exception | Error Code |
|---|---|
| `nav2_core::InvalidController` | `INVALID_CONTROLLER` |
| `nav2_core::ControllerTFError` | `TF_ERROR` |
| `nav2_core::NoValidControl` | `NO_VALID_CONTROL` |
| `nav2_core::FailedToMakeProgress` | `FAILED_TO_MAKE_PROGRESS` |
| `nav2_core::PatienceExceeded` | `PATIENCE_EXCEEDED` |
| `nav2_core::InvalidPath` | `INVALID_PATH` |
| `nav2_core::ControllerTimedOut` | `CONTROLLER_TIMED_OUT` |
| `nav2_core::ControllerException` | `UNKNOWN` |
| `std::exception` | `UNKNOWN` |

On any error, `onGoalExit(true)` is called, which publishes zero velocity and resets all controller plugin states before the action is terminated.

Sources: [nav2_controller/src/controller_server.cpp:546-625](), [nav2_controller/src/controller_server.cpp:882-892]()

---

