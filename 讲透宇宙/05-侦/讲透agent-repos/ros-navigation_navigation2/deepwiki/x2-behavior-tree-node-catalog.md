<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Behavior Tree Node Catalog · fetched 2026-11-19 -->

# Behavior Tree Node Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/CMakeLists.txt](nav2_behavior_tree/CMakeLists.txt)
- [nav2_behavior_tree/README.md](nav2_behavior_tree/README.md)
- [nav2_behavior_tree/include/nav2_behavior_tree/behavior_tree_engine.hpp](nav2_behavior_tree/include/nav2_behavior_tree/behavior_tree_engine.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_cancel_action_node.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_cancel_action_node.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_through_poses_action.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_through_poses_action.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_to_pose_action.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_to_pose_action.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/follow_path_action.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/follow_path_action.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/utils/loop_rate.hpp](nav2_behavior_tree/include/nav2_behavior_tree/utils/loop_rate.hpp)
- [nav2_behavior_tree/nav2_tree_nodes.xml](nav2_behavior_tree/nav2_tree_nodes.xml)
- [nav2_behavior_tree/plugins/action/compute_path_through_poses_action.cpp](nav2_behavior_tree/plugins/action/compute_path_through_poses_action.cpp)
- [nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp](nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp)
- [nav2_behavior_tree/plugins/action/follow_path_action.cpp](nav2_behavior_tree/plugins/action/follow_path_action.cpp)
- [nav2_behavior_tree/src/behavior_tree_engine.cpp](nav2_behavior_tree/src/behavior_tree_engine.cpp)
- [nav2_behavior_tree/test/plugins/action/CMakeLists.txt](nav2_behavior_tree/test/plugins/action/CMakeLists.txt)
- [nav2_behavior_tree/test/plugins/action/test_bt_action_node.cpp](nav2_behavior_tree/test/plugins/action/test_bt_action_node.cpp)
- [nav2_bringup/params/nav2_params.yaml](nav2_bringup/params/nav2_params.yaml)
- [nav2_bt_navigator/README.md](nav2_bt_navigator/README.md)
- [nav2_bt_navigator/doc/parallel_w_recovery.png](nav2_bt_navigator/doc/parallel_w_recovery.png)
- [nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp](nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp)
- [nav2_bt_navigator/src/bt_navigator.cpp](nav2_bt_navigator/src/bt_navigator.cpp)
- [nav2_core/include/nav2_core/behavior_tree_navigator.hpp](nav2_core/include/nav2_core/behavior_tree_navigator.hpp)
- [nav2_core/include/nav2_core/waypoint_task_executor.hpp](nav2_core/include/nav2_core/waypoint_task_executor.hpp)
- [nav2_msgs/action/ComputePathThroughPoses.action](nav2_msgs/action/ComputePathThroughPoses.action)
- [nav2_msgs/action/FollowWaypoints.action](nav2_msgs/action/FollowWaypoints.action)
- [nav2_ros_common/include/nav2_ros_common/interface_factories.hpp](nav2_ros_common/include/nav2_ros_common/interface_factories.hpp)
- [nav2_system_tests/src/behavior_tree/test_behavior_tree_node.cpp](nav2_system_tests/src/behavior_tree/test_behavior_tree_node.cpp)
- [nav2_system_tests/src/costmap_filters/keepout_params.yaml](nav2_system_tests/src/costmap_filters/keepout_params.yaml)
- [nav2_system_tests/src/costmap_filters/speed_global_params.yaml](nav2_system_tests/src/costmap_filters/speed_global_params.yaml)
- [nav2_system_tests/src/costmap_filters/speed_local_params.yaml](nav2_system_tests/src/costmap_filters/speed_local_params.yaml)
- [nav2_system_tests/src/gps_navigation/nav2_no_map_params.yaml](nav2_system_tests/src/gps_navigation/nav2_no_map_params.yaml)
- [nav2_system_tests/src/system/nav2_system_params.yaml](nav2_system_tests/src/system/nav2_system_params.yaml)
- [nav2_waypoint_follower/include/nav2_waypoint_follower/plugins/input_at_waypoint.hpp](nav2_waypoint_follower/include/nav2_waypoint_follower/plugins/input_at_waypoint.hpp)
- [nav2_waypoint_follower/include/nav2_waypoint_follower/plugins/wait_at_waypoint.hpp](nav2_waypoint_follower/include/nav2_waypoint_follower/plugins/wait_at_waypoint.hpp)
- [nav2_waypoint_follower/plugins.xml](nav2_waypoint_follower/plugins.xml)
- [tools/bt2img.py](tools/bt2img.py)

</details>



This page catalogs all behavior tree (BT) nodes available in Navigation2. These nodes are the building blocks for composing navigation behaviors in XML behavior tree files. Each node is implemented as a dynamically-loaded plugin and registered with a unique name.

For information about the behavior tree framework and execution engine, see page 2.3.1. For guidance on creating custom BT nodes, see page 2.3.3. For overall behavior tree navigator orchestration, see page 2.3.

## Node Categories and Quick Reference

Navigation2 provides four categories of behavior tree nodes:

| Category | Count | Purpose | Implementation |
|----------|-------|---------|----------------|
| **Action Nodes** | 50+ | Execute tasks via ROS2 action servers or services | `plugins/action/*.cpp` |
| **Condition Nodes** | 17 | Check boolean conditions, return SUCCESS/FAILURE | `plugins/condition/*.cpp` |
| **Control Nodes** | 5 | Manage child node execution flow | `plugins/control/*.cpp` |
| **Decorator Nodes** | 7 | Modify single child node behavior | `plugins/decorator/*.cpp` |

All nodes are dynamically-loaded plugins registered through `BT_REGISTER_NODES()` macro. Node definitions are cataloged in `nav2_tree_nodes.xml` for tooling support.

### Quick Lookup by Function

| Need To... | Use Node |
|------------|----------|
| Plan path to goal | `ComputePathToPose` |
| Follow computed path | `FollowPath` |
| Smooth path | `SmoothPath` |
| Recover by spinning | `Spin` |
| Recover by backing up | `BackUp` |
| Check if goal reached | `GoalReached` |
| Check robot stuck | `IsStuck` |
| Check battery low | `IsBatteryLow` |
| Validate path collision-free | `IsPathValid` |
| Clear costmap | `ClearEntireCostmap` |
| Retry with recovery | `RecoveryNode` |
| Execute in sequence | `PipelineSequence` |
| Limit tick rate | `RateController` |
| Update goal dynamically | `GoalUpdater` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:1-496](), [nav2_behavior_tree/CMakeLists.txt:51-292]()

## Node Plugin Architecture

**Plugin Library Build and Registration**

```mermaid
graph TB
    subgraph "CMakeLists.txt Build"
        CMake["nav2_behavior_tree/CMakeLists.txt"]
        Line51["Line 51: add_library(nav2_compute_path_to_pose_action_bt_node)"]
        Line78["Line 78: add_library(nav2_follow_path_action_bt_node)"]
        Line87["Line 87: add_library(nav2_spin_action_bt_node)"]
        Line99["Line 99: add_library(nav2_is_stuck_condition_bt_node)"]
        MoreLibs["... 60+ more add_library() calls"]
        
        CMake --> Line51
        CMake --> Line78
        CMake --> Line87
        CMake --> Line99
        CMake --> MoreLibs
    end
    
    subgraph "Plugin Implementation"
        CPPFile["plugins/action/compute_path_to_pose_action.cpp"]
        BTRegister["BT_REGISTER_NODES(factory)<br/>Line 80-83"]
        RegisterCall["factory.registerNodeType<br/>ComputePathToPoseAction>"]
        
        CPPFile --> BTRegister
        BTRegister --> RegisterCall
    end
    
    subgraph "Runtime Loading"
        BTNavigator["BtNavigator::on_configure()<br/>src/bt_navigator.cpp:66-74"]
        PluginLibNames["plugin_lib_names parameter<br/>split by semicolon"]
        BuiltInList["BT_BUILTIN_PLUGINS macro<br/>plugins_list.hpp:generated"]
        Factory["BT::BehaviorTreeFactory"]
        
        BTNavigator --> PluginLibNames
        BTNavigator --> BuiltInList
        PluginLibNames --> Factory
        BuiltInList --> Factory
    end
    
    subgraph "XML Usage"
        XML["navigate_to_pose_w_replanning_and_recovery.xml"]
        NodeName["&lt;ComputePathToPose goal='{goal}'/&gt;"]
        TreeCreation["factory.createTreeFromText()"]
        
        XML --> NodeName
        NodeName --> TreeCreation
        Factory --> TreeCreation
    end
```

**Plugin Registration Process:**

1. **Build**: Each node compiled as separate `.so` library via `add_library()` in [nav2_behavior_tree/CMakeLists.txt:51-292]()
2. **Registration**: Node class registered in plugin `.cpp` file using `BT_REGISTER_NODES()` macro
3. **Loading**: `BtNavigator` loads plugin libraries from `plugin_lib_names` parameter [nav2_bt_navigator/src/bt_navigator.cpp:66-74]()
4. **Factory**: Plugin registers node type name with `BT::BehaviorTreeFactory`
5. **Instantiation**: XML node names resolved to registered C++ classes when tree created

**Sources:** [nav2_behavior_tree/CMakeLists.txt:51-292](), [nav2_bt_navigator/src/bt_navigator.cpp:65-74](), [nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp:1-85]()

## Action Nodes

Action nodes execute navigation tasks by calling ROS2 action servers, services, or performing data transformations. They return `RUNNING` while executing and `SUCCESS` or `FAILURE` upon completion.

### Navigation Action Nodes

**Navigation Action Node Data Flow**

```mermaid
graph LR
    subgraph "Planning Actions"
        ComputePathToPose["ComputePathToPose<br/>compute_path_to_pose_action.cpp"]
        ComputePathThroughPoses["ComputePathThroughPoses<br/>compute_path_through_poses_action.cpp"]
        SmoothPath["SmoothPath<br/>smooth_path_action.cpp"]
    end
    
    subgraph "Execution Actions"
        FollowPath["FollowPath<br/>follow_path_action.cpp"]
    end
    
    subgraph "Recursive Actions"
        NavigateToPose["NavigateToPose<br/>navigate_to_pose_action.cpp"]
        NavigateThroughPoses["NavigateThroughPoses<br/>navigate_through_poses_action.cpp"]
    end
    
    subgraph "Action Servers"
        PlannerServer["PlannerServer<br/>ComputePathToPose action"]
        SmootherServer["SmootherServer<br/>SmoothPath action"]
        ControllerServer["ControllerServer<br/>FollowPath action"]
    end
    
    ComputePathToPose -->|"calls"| PlannerServer
    SmoothPath -->|"calls"| SmootherServer
    FollowPath -->|"calls"| ControllerServer
    ComputePathToPose -->|"path output"| SmoothPath
    SmoothPath -->|"smoothed_path"| FollowPath
    NavigateToPose -->|"loads sub-BT"| ComputePathToPose
```

| Node Name | Purpose | Key Input Ports | Key Output Ports |
|-----------|---------|-----------------|------------------|
| `ComputePathToPose` | Calls planner server to compute path to goal | `goal`, `planner_id`, `start` | `path`, `error_code_id` |
| `ComputePathThroughPoses` | Computes path through multiple waypoints | `goals`, `planner_id`, `start` | `path`, `error_code_id` |
| `SmoothPath` | Refines path using smoother server | `unsmoothed_path`, `smoother_id` | `smoothed_path`, `was_completed` |
| `FollowPath` | Executes path using controller server | `path`, `controller_id` | `error_code_id` |
| `NavigateToPose` | Recursive navigation with sub-behavior tree | `goal`, `behavior_tree` | `error_code_id` |
| `NavigateThroughPoses` | Navigate through multiple poses | `goals`, `behavior_tree` | `error_code_id` |
| `ComputeRoute` | Compute route on graph (Route Server) | `start_id`, `goal_id`, `use_poses` | `path`, `route`, `planning_time` |
| `ComputeAndTrackRoute` | Compute and execute route on graph | `start_id`, `goal_id`, `use_poses` | `route`, `next_node_id`, `rerouted` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:91-144]()

### Recovery Behavior Actions

```mermaid
graph TB
    subgraph "Recovery Behaviors"
        Spin["Spin<br/>Rotate in place"]
        BackUp["BackUp<br/>Drive backwards"]
        DriveOnHeading["DriveOnHeading<br/>Drive straight"]
        Wait["Wait<br/>Pause for duration"]
        AssistedTeleop["AssistedTeleop<br/>Safe teleop mode"]
    end
    
    subgraph "Common Parameters"
        TimeAllowance["time_allowance<br/>Maximum execution time"]
        ServerName["server_name<br/>Behavior server name"]
        ErrorOutputs["error_code_id<br/>error_msg"]
    end
    
    Spin -.-> TimeAllowance
    BackUp -.-> TimeAllowance
    DriveOnHeading -.-> TimeAllowance
    Spin -.-> ServerName
    BackUp -.-> ServerName
    Spin -.-> ErrorOutputs
    BackUp -.-> ErrorOutputs
```

| Node Name | Purpose | Key Input Ports | Key Output Ports |
|-----------|---------|-----------------|------------------|
| `Spin` | Rotate robot by specified angle | `spin_dist`, `time_allowance`, `is_recovery` | `error_code_id`, `error_msg` |
| `BackUp` | Drive robot backwards | `backup_dist`, `backup_speed`, `time_allowance` | `error_code_id`, `error_msg` |
| `DriveOnHeading` | Drive straight on current heading | `dist_to_travel`, `speed`, `time_allowance` | `error_code_id`, `error_msg` |
| `Wait` | Pause execution for duration | `wait_duration`, `server_name` | `error_code_id`, `error_msg` |
| `AssistedTeleop` | Enable collision-aware teleop | `time_allowance`, `is_recovery` | `error_code_id` |

All recovery behaviors support `disable_collision_checks` to bypass safety checks when necessary.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:10-286]()

### Recovery Behavior Actions

**Recovery Behavior Node Architecture**

```mermaid
graph LR
    subgraph "BT Nodes"
        SpinNode["Spin<br/>spin_action.cpp"]
        BackUpNode["BackUp<br/>back_up_action.cpp"]
        DriveNode["DriveOnHeading<br/>drive_on_heading_action.cpp"]
        WaitNode["Wait<br/>wait_action.cpp"]
        TeleopNode["AssistedTeleop<br/>assisted_teleop_action.cpp"]
    end
    
    subgraph "Behavior Server Actions"
        SpinAction["nav2_msgs::action::Spin"]
        BackUpAction["nav2_msgs::action::BackUp"]
        DriveAction["nav2_msgs::action::DriveOnHeading"]
        WaitAction["nav2_msgs::action::Wait"]
        TeleopAction["nav2_msgs::action::AssistedTeleop"]
    end
    
    SpinNode -->|"calls"| SpinAction
    BackUpNode -->|"calls"| BackUpAction
    DriveNode -->|"calls"| DriveAction
    WaitNode -->|"calls"| WaitAction
    TeleopNode -->|"calls"| TeleopAction
```

| Node Name | Purpose | Input Ports | Output Ports | Implementation |
|-----------|---------|-------------|--------------|----------------|
| `Spin` | Rotate in place | `spin_dist`, `time_allowance`, `is_recovery`, `disable_collision_checks` | `error_code_id`, `error_msg` | `spin_action.cpp` |
| `BackUp` | Drive backwards | `backup_dist`, `backup_speed`, `time_allowance`, `disable_collision_checks` | `error_code_id`, `error_msg` | `back_up_action.cpp` |
| `DriveOnHeading` | Drive straight | `dist_to_travel`, `speed`, `time_allowance`, `disable_collision_checks` | `error_code_id`, `error_msg` | `drive_on_heading_action.cpp` |
| `Wait` | Pause duration | `wait_duration`, `server_name` | `error_code_id`, `error_msg` | `wait_action.cpp` |
| `AssistedTeleop` | Safe teleop | `time_allowance`, `is_recovery` | `error_code_id` | `assisted_teleop_action.cpp` |

All input ports include `server_name` (default: `"behavior_server"`) and `server_timeout`.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:10-286](), [nav2_behavior_tree/CMakeLists.txt:81-94]()

### Costmap and Localization Actions

| Node Name | Purpose | Input Ports | Implementation |
|-----------|---------|-------------|----------------|
| `ClearEntireCostmap` | Clear all costmap | `service_name`, `server_timeout` | `clear_costmap_service.cpp` |
| `ClearCostmapExceptRegion` | Clear outside region | `service_name`, `reset_distance`, `server_timeout` | `clear_costmap_service.cpp` |
| `ClearCostmapAroundRobot` | Clear around robot | `service_name`, `reset_distance`, `server_timeout` | `clear_costmap_service.cpp` |
| `ClearCostmapAroundPose` | Clear around pose | `service_name`, `pose`, `reset_distance`, `server_timeout` | `clear_costmap_service.cpp` |
| `ReinitializeGlobalLocalization` | Reset AMCL | `service_name`, `server_timeout` | `reinitialize_global_localization_service.cpp` |

Service names default to `"local_costmap/clear_entirely_local_costmap"` or `"global_costmap/clear_entirely_global_costmap"`.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:67-210](), [nav2_behavior_tree/CMakeLists.txt:96-160]()

### Path Manipulation Actions

| Node Name | Purpose | Input Ports | Output Ports | Implementation |
|-----------|---------|-------------|--------------|----------------|
| `TruncatePath` | Shorten path | `input_path`, `distance` | `output_path` | `truncate_path_action.cpp` |
| `TruncatePathLocal` | Extract local segment | `input_path`, `distance_forward`, `distance_backward`, `robot_frame`, `pose`, `angular_distance_weight`, `max_robot_pose_search_dist` | `output_path` | `truncate_path_local_action.cpp` |
| `ConcatenatePaths` | Merge paths | `input_path1`, `input_path2` | `output_path` | `concatenate_paths_action.cpp` |
| `GetPoseFromPath` | Extract pose | `path`, `index` | `pose` | `get_pose_from_path_action.cpp` |
| `GetCurrentPose` | Get robot pose | `global_frame`, `robot_base_frame` | `current_pose` | `get_current_pose_action.cpp` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:212-330](), [nav2_behavior_tree/CMakeLists.txt:171-214]()

### Goal Management Actions

| Node Name | Purpose | Input Ports | Output Ports | Implementation |
|-----------|---------|-------------|--------------|----------------|
| `RemovePassedGoals` | Remove passed waypoints | `input_goals`, `radius`, `robot_base_frame`, `input_waypoint_statuses` | `output_goals`, `output_waypoint_statuses` | `remove_passed_goals_action.cpp` |
| `RemoveInCollisionGoals` | Remove colliding waypoints | `input_goals`, `cost_threshold`, `use_footprint`, `consider_unknown_as_obstacle`, `service_name`, `input_waypoint_statuses` | `output_goals`, `output_waypoint_statuses` | `remove_in_collision_goals_action.cpp` |

Both nodes maintain `waypoint_statuses` vector for the waypoint follower to track progress.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:146-164](), [nav2_behavior_tree/CMakeLists.txt:195-199]()

### Plugin Selection Actions

**Plugin Selector Architecture**

```mermaid
graph LR
    subgraph "Selector Nodes"
        PlannerSel["PlannerSelector<br/>planner_selector_node.cpp"]
        ControllerSel["ControllerSelector<br/>controller_selector_node.cpp"]
        SmootherSel["SmootherSelector<br/>smoother_selector_node.cpp"]
        GoalCheckSel["GoalCheckerSelector<br/>goal_checker_selector_node.cpp"]
        ProgressCheckSel["ProgressCheckerSelector<br/>progress_checker_selector_node.cpp"]
    end
    
    subgraph "Topic Subscriptions"
        Topics["std_msgs::msg::String<br/>published topic"]
    end
    
    subgraph "Output to Action Nodes"
        PlannerID["planner_id port"]
        ControllerID["controller_id port"]
        SmootherID["smoother_id port"]
    end
    
    Topics --> PlannerSel
    Topics --> ControllerSel
    Topics --> SmootherSel
    PlannerSel --> PlannerID
    ControllerSel --> ControllerID
    SmootherSel --> SmootherID
```

| Node Name | Purpose | Input Ports | Output Ports | Implementation |
|-----------|---------|-------------|--------------|----------------|
| `PlannerSelector` | Select planner plugin | `topic_name`, `default_planner` | `selected_planner` | `planner_selector_node.cpp` |
| `ControllerSelector` | Select controller plugin | `topic_name`, `default_controller` | `selected_controller` | `controller_selector_node.cpp` |
| `SmootherSelector` | Select smoother plugin | `topic_name`, `default_smoother` | `selected_smoother` | `smoother_selector_node.cpp` |
| `GoalCheckerSelector` | Select goal checker | `topic_name`, `default_goal_checker` | `selected_goal_checker` | `goal_checker_selector_node.cpp` |
| `ProgressCheckerSelector` | Select progress checker | `topic_name`, `default_progress_checker` | `selected_progress_checker` | `progress_checker_selector_node.cpp` |

These nodes subscribe to topics and update output ports when messages received, enabling runtime algorithm switching.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:230-258](), [nav2_behavior_tree/CMakeLists.txt:234-247]()

### Action Cancellation Nodes

| Node Name | Purpose | Input Ports | Implementation |
|-----------|---------|-------------|----------------|
| `CancelControl` | Cancel FollowPath | `server_name`, `server_timeout` | `controller_cancel_node.cpp` |
| `CancelBackUp` | Cancel BackUp | `server_name`, `server_timeout` | `back_up_cancel_node.cpp` |
| `CancelSpin` | Cancel Spin | `server_name`, `server_timeout` | `spin_cancel_node.cpp` |
| `CancelWait` | Cancel Wait | `server_name`, `server_timeout` | `wait_cancel_node.cpp` |
| `CancelDriveOnHeading` | Cancel DriveOnHeading | `server_name`, `server_timeout` | `drive_on_heading_cancel_node.cpp` |
| `CancelAssistedTeleop` | Cancel AssistedTeleop | `server_name`, `server_timeout` | `assisted_teleop_cancel_node.cpp` |
| `CancelComputeAndTrackRoute` | Cancel route action | `server_name`, `server_timeout` | `compute_and_track_route_cancel_node.cpp` |

Cancellation nodes send cancel requests to corresponding action servers.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:32-65](), [nav2_behavior_tree/CMakeLists.txt:57-73]()

### Docking Actions

| Node Name | Purpose | Input Ports | Output Ports |
|-----------|---------|-------------|--------------|
| `DockRobot` | Dock at station | `dock_id`, `dock_pose`, `dock_type`, `max_staging_time`, `navigate_to_staging_pose`, `use_dock_id` | `error_code_id`, `error_msg`, `num_retries`, `success` |
| `UndockRobot` | Undock from station | `dock_type`, `max_undocking_time` | `error_code_id`, `error_msg`, `success` |

Note: Docking actions require the docking server to be running.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:287-306]()

## Condition Nodes

Condition nodes evaluate boolean conditions and return `SUCCESS` or `FAILURE` immediately. They are typically used in control flow structures to make decisions.

### Collision Monitor Action

| Node Name | Purpose | Input Ports | Implementation |
|-----------|---------|-------------|----------------|
| `ToggleCollisionMonitor` | Enable/disable collision monitor | `enable`, `service_name`, `server_timeout` | `toggle_collision_monitor_service.cpp` |

Calls collision monitor service to enable or disable collision checking.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:314-318](), [nav2_behavior_tree/CMakeLists.txt:261-262]()

### Robot State Conditions

**Robot State Condition Nodes**

```mermaid
graph TB
    subgraph "Condition Node Implementations"
        GoalReached["GoalReached<br/>goal_reached_condition.cpp"]
        IsStuck["IsStuck<br/>is_stuck_condition.cpp"]
        IsStopped["IsStopped<br/>is_stopped_condition.cpp"]
        DistanceTraveled["DistanceTraveled<br/>distance_traveled_condition.cpp"]
        TimeExpired["TimeExpired<br/>time_expired_condition.cpp"]
    end
    
    subgraph "Data Sources"
        TF["TF2 Buffer"]
        Odom["Odometry Topic"]
        Blackboard["BT Blackboard"]
    end
    
    GoalReached -->|"uses"| TF
    DistanceTraveled -->|"uses"| TF
    IsStopped -->|"uses"| Odom
    IsStuck -->|"reads"| Blackboard
```

| Node Name | Purpose | Input Ports | Returns SUCCESS | Implementation |
|-----------|---------|-------------|-----------------|----------------|
| `GoalReached` | Check goal reached | `goal`, `robot_base_frame` | Within goal tolerance | `goal_reached_condition.cpp` |
| `IsStuck` | Check robot stuck | - | Controller feedback indicates stuck | `is_stuck_condition.cpp` |
| `IsStopped` | Check velocity zero | `velocity_threshold`, `duration_stopped` | Velocity below threshold for duration | `is_stopped_condition.cpp` |
| `DistanceTraveled` | Check distance moved | `distance`, `global_frame`, `robot_base_frame` | Traveled >= distance | `distance_traveled_condition.cpp` |
| `TimeExpired` | Check timer | `seconds` | Time elapsed since first tick | `time_expired_condition.cpp` |
| `PathExpiringTimer` | Check path timer | `seconds`, `path` | Timer expired and path unchanged | `path_expiring_timer_condition.cpp` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:333-384](), [nav2_behavior_tree/CMakeLists.txt:99-130]()

### Goal and Localization Conditions

| Node Name | Purpose | Input Ports | Returns SUCCESS | Implementation |
|-----------|---------|-------------|-----------------|----------------|
| `GoalUpdated` | Check goal changed | `goal` or `goals` | New goal received | `goal_updated_condition.cpp` |
| `GlobalUpdatedGoal` | Check global goal update | `goal` or `goals` | Goal updated globally | `globally_updated_goal_condition.cpp` |
| `InitialPoseReceived` | Check AMCL initialized | `initial_pose_received` | Initial pose received | `initial_pose_received_condition.cpp` |
| `TransformAvailable` | Check TF available | `child`, `parent` | Transform exists | `transform_available_condition.cpp` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:345-388](), [nav2_behavior_tree/CMakeLists.txt:105-136]()

### Path Validation Conditions

**Path Validation via Costmap GetCosts Service**

```mermaid
graph LR
    subgraph "Condition Nodes"
        IsPathValid["IsPathValid<br/>is_path_valid_condition.cpp"]
        IsPoseOccupied["IsPoseOccupied<br/>is_pose_occupied_condition.cpp"]
    end
    
    subgraph "Costmap Service"
        GetCostsService["nav2_msgs::srv::GetCosts<br/>costmap service"]
    end
    
    subgraph "Parameters"
        MaxCost["max_cost or cost_threshold"]
        UseFootprint["use_footprint"]
        ConsiderUnknown["consider_unknown_as_obstacle"]
    end
    
    IsPathValid -->|"calls"| GetCostsService
    IsPoseOccupied -->|"calls"| GetCostsService
    MaxCost --> IsPathValid
    UseFootprint --> IsPathValid
    MaxCost --> IsPoseOccupied
```

| Node Name | Purpose | Input Ports | Returns SUCCESS | Implementation |
|-----------|---------|-------------|-----------------|----------------|
| `IsPathValid` | Validate path collision-free | `path`, `server_timeout`, `max_cost`, `consider_unknown_as_obstacle` | All poses cost < max_cost | `is_path_valid_condition.cpp` |
| `IsPoseOccupied` | Check pose occupied | `pose`, `service_name`, `cost_threshold`, `use_footprint`, `consider_unknown_as_obstacle`, `server_timeout` | Pose cost >= threshold | `is_pose_occupied_condition.cpp` |

Both nodes invoke `nav2_msgs::srv::GetCosts` service on costmap to evaluate collision state.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:390-404](), [nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.cpp:1-84](), [nav2_behavior_tree/CMakeLists.txt:120-124]()

### Battery Conditions

| Node Name | Purpose | Input Ports | Returns SUCCESS | Implementation |
|-----------|---------|-------------|-----------------|----------------|
| `IsBatteryLow` | Check low battery | `min_battery`, `battery_topic`, `is_voltage` | Battery below threshold | `is_battery_low_condition.cpp` |
| `IsBatteryCharging` | Check charging | `battery_topic` | Battery charging | `is_battery_charging_condition.cpp` |

Both nodes subscribe to `sensor_msgs::msg::BatteryState` topic.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:360-368](), [nav2_behavior_tree/CMakeLists.txt:138-142]()

### Error Recovery Conditions

| Node Name | Purpose | Input Ports | Returns SUCCESS | Implementation |
|-----------|---------|-------------|-----------------|----------------|
| `WouldAControllerRecoveryHelp` | Analyze controller error | `error_code` | Error indicates controller recovery useful | `would_a_controller_recovery_help_condition.cpp` |
| `WouldAPlannerRecoveryHelp` | Analyze planner error | `error_code` | Error indicates planner recovery useful | `would_a_planner_recovery_help_condition.cpp` |
| `WouldASmootherRecoveryHelp` | Analyze smoother error | `error_code` | Error indicates smoother recovery useful | `would_a_smoother_recovery_help_condition.cpp` |
| `WouldARouteRecoveryHelp` | Analyze route error | `error_code` | Error indicates route recovery useful | `would_a_route_recovery_help_condition.cpp` |
| `AreErrorCodesPresent` | Check specific errors | `error_code`, `error_codes_to_check` | Error in checked list | `are_error_codes_present_condition.cpp` |

These nodes interpret `error_code_id` output from action nodes to select appropriate recovery behaviors.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:406-425](), [nav2_behavior_tree/CMakeLists.txt:144-157]()

## Control Nodes

Control nodes manage the execution flow of their child nodes, implementing patterns like sequences, fallbacks, and specialized recovery logic.

### Pose Comparison Condition

| Node Name | Purpose | Input Ports | Returns SUCCESS | Implementation |
|-----------|---------|-------------|-----------------|----------------|
| `ArePosesNear` | Compare pose distance | `ref_pose`, `target_pose`, `global_frame`, `tolerance` | Poses within tolerance | `are_poses_near_condition.cpp` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:427-432](), [nav2_behavior_tree/CMakeLists.txt:111-112]()

### Standard Control Nodes

**Control Node Execution Patterns**

```mermaid
graph TB
    subgraph "Control Node Implementations"
        Pipeline["PipelineSequence<br/>pipeline_sequence.cpp"]
        Recovery["RecoveryNode<br/>recovery_node.cpp"]
        RoundRobin["RoundRobin<br/>round_robin_node.cpp"]
        NonBlocking["NonblockingSequence<br/>nonblocking_sequence.cpp"]
        Persistent["PersistentSequence<br/>persistent_sequence.cpp"]
    end
    
    subgraph "Execution Semantics"
        TickAll["Re-tick all children"]
        RetryLogic["Retry with recovery children"]
        CycleThrough["Cycle through children"]
        ResumeChild["Resume from last child"]
    end
    
    Pipeline --> TickAll
    Recovery --> RetryLogic
    RoundRobin --> CycleThrough
    Persistent --> ResumeChild
```

| Node Name | Purpose | Special Features | Implementation |
|-----------|---------|------------------|----------------|
| `PipelineSequence` | Standard sequence | Re-ticks all children each cycle | `pipeline_sequence.cpp` |
| `RecoveryNode` | Retry with recovery | `number_of_retries` input port | `recovery_node.cpp` |
| `RoundRobin` | Cycle through children | Returns SUCCESS after all succeed | `round_robin_node.cpp` |
| `NonblockingSequence` | Continue RUNNING child | Doesn't restart from beginning | `nonblocking_sequence.cpp` |
| `PersistentSequence` | Resume last child | `current_child_idx` bidirectional port | `persistent_sequence.cpp` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:435-452](), [nav2_behavior_tree/CMakeLists.txt:186-229]()

## Decorator Nodes

Decorator nodes wrap a single child node and modify its execution behavior, such as rate limiting, goal updates, or conditional execution.

### Specialized Control Node

**PauseResumeController Service Calls**

```mermaid
graph LR
    Controller["PauseResumeController<br/>pause_resume_controller.cpp"]
    Child["Child Node"]
    PauseService["std_srvs::srv::Empty<br/>pause_service_name"]
    ResumeService["std_srvs::srv::Empty<br/>resume_service_name"]
    
    Controller -->|"calls when child IDLE"| PauseService
    Controller -->|"calls when child RUNNING"| ResumeService
    Controller -->|"ticks"| Child
```

| Node Name | Purpose | Input Ports | Implementation |
|-----------|---------|-------------|----------------|
| `PauseResumeController` | Pause/resume with child state | `pause_service_name`, `resume_service_name` | `pause_resume_controller.cpp` |

Useful for pausing costmap updates during intensive planning or temporarily disabling components.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:445-448](), [nav2_behavior_tree/CMakeLists.txt:225-226]()

### Rate and Distance Control Decorators

**Decorator Timing Control**

```mermaid
graph TB
    subgraph "Decorator Implementations"
        Rate["RateController<br/>rate_controller.cpp"]
        Distance["DistanceController<br/>distance_controller.cpp"]
        Speed["SpeedController<br/>speed_controller.cpp"]
    end
    
    subgraph "Control Mechanisms"
        Timer["Timer-based throttling"]
        DistanceCheck["TF distance calculation"]
        SpeedScaling["Odometry speed scaling"]
    end
    
    Rate --> Timer
    Distance --> DistanceCheck
    Speed --> SpeedScaling
```

| Node Name | Purpose | Input Ports | Behavior | Implementation |
|-----------|---------|-------------|----------|----------------|
| `RateController` | Fixed rate throttle | `hz` | Tick child at max frequency | `rate_controller.cpp` |
| `DistanceController` | Distance-based tick | `distance`, `global_frame`, `robot_base_frame` | Tick after distance moved | `distance_controller.cpp` |
| `SpeedController` | Speed-scaled rate | `min_rate`, `max_rate`, `min_speed`, `max_speed`, `goal`, `goals` | Linear rate scaling with speed | `speed_controller.cpp` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:455-482](), [nav2_behavior_tree/CMakeLists.txt:162-169]()

### Goal Management Decorators

**Goal Decorator Subscriptions**

```mermaid
graph LR
    subgraph "Decorator Implementations"
        Updater["GoalUpdater<br/>goal_updater_node.cpp"]
        Controller["GoalUpdatedController<br/>goal_updated_controller.cpp"]
    end
    
    subgraph "ROS Topics"
        GoalTopic["geometry_msgs::msg::PoseStamped<br/>or PoseArray topic"]
    end
    
    subgraph "Blackboard Ports"
        InputGoal["input_goal"]
        OutputGoal["output_goal"]
    end
    
    GoalTopic --> Updater
    InputGoal --> Updater
    Updater --> OutputGoal
    GoalTopic --> Controller
```

| Node Name | Purpose | Ports | Behavior | Implementation |
|-----------|---------|-------|----------|----------------|
| `GoalUpdater` | Subscribe and update | `input_goal`/`input_goals`, `output_goal`/`output_goals` | Updates output on topic message | `goal_updater_node.cpp` |
| `GoalUpdatedController` | Halt on change | `goal` or `goals` | Halts child when goal changes | `goal_updated_controller.cpp` |

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:468-493](), [nav2_behavior_tree/CMakeLists.txt:180-181](), [nav2_behavior_tree/CMakeLists.txt:249-250]()

### Path Analysis Decorator

| Node Name | Purpose | Input Ports | Behavior | Implementation |
|-----------|---------|-------------|----------|----------------|
| `PathLongerOnApproach` | Detect path lengthening | `path`, `prox_len`, `length_factor` | Returns FAILURE if path significantly longer near goal | `path_longer_on_approach.cpp` |

Used to reject replanned paths that are worse than current path being executed.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:484-488](), [nav2_behavior_tree/CMakeLists.txt:183-184]()

### Single Execution Decorator

| Node Name | Purpose | Behavior | Implementation |
|-----------|---------|----------|----------------|
| `SingleTrigger` | Execute once | Ticks child once, returns SUCCESS on later ticks | `single_trigger_node.cpp` |

Useful for one-time initialization actions within a behavior tree.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:465-466](), [nav2_behavior_tree/CMakeLists.txt:231-232]()

## Node Implementation Patterns

### BtActionNode Template Class

**BtActionNode Template Architecture**

```mermaid
graph TB
    subgraph "Base Template"
        Template["BtActionNode&lt;ActionT&gt;<br/>include/nav2_behavior_tree/bt_action_node.hpp"]
        OnTick["virtual on_tick()<br/>Populate goal message"]
        OnWait["virtual on_wait_for_result()<br/>Process feedback"]
        OnSuccess["virtual on_success()<br/>Handle success"]
        OnAborted["virtual on_aborted()<br/>Handle abort"]
        OnCancelled["virtual on_cancelled()<br/>Handle cancel"]
    end
    
    subgraph "Concrete Implementations"
        FollowPath["FollowPathAction<br/>follow_path_action.cpp"]
        ComputePath["ComputePathToPoseAction<br/>compute_path_to_pose_action.cpp"]
        SmoothPath["SmoothPathAction<br/>smooth_path_action.cpp"]
    end
    
    subgraph "Action Type Parameter"
        FollowPathMsg["nav2_msgs::action::FollowPath"]
        ComputePathMsg["nav2_msgs::action::ComputePathToPose"]
        SmoothPathMsg["nav2_msgs::action::SmoothPath"]
    end
    
    Template --> FollowPath
    Template --> ComputePath
    Template --> SmoothPath
    FollowPathMsg --> FollowPath
    ComputePathMsg --> ComputePath
    SmoothPathMsg --> SmoothPath
```

**Virtual Methods for Subclasses:**
- `on_tick()`: Called when action starts, populate goal message
- `on_wait_for_result()`: Called while action RUNNING, process feedback (optional)
- `on_success()`: Called on action success, extract results from response
- `on_aborted()`: Called on action abort
- `on_cancelled()`: Called on action cancellation

Template parameter `ActionT` specifies ROS2 action message type (e.g., `nav2_msgs::action::FollowPath`).

**Sources:** [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:1-300]()

### XML Port Definitions

**Example XML Port Definition from nav2_tree_nodes.xml**

```xml
<Action ID="ComputePathToPose">
  <input_port name="goal">Destination to plan to</input_port>
  <input_port name="start">Use as the planner start pose instead of the current robot pose</input_port>
  <input_port name="use_start">For using or not using the provided start pose</input_port>
  <input_port name="planner_id">Mapped name to the planner plugin type to use</input_port>
  <input_port name="server_name">Server name</input_port>
  <input_port name="server_timeout">Server timeout</input_port>
  <output_port name="path">Path created by ComputePathToPose node</output_port>
  <output_port name="error_code_id">Compute path to pose error code</output_port>
  <output_port name="error_msg">Compute path to pose error message</output_port>
</Action>
```

XML definitions in `nav2_tree_nodes.xml` enable:
- **Groot editor** integration for visual tree editing
- **Type validation** when loading behavior trees
- **Self-documentation** of node interfaces
- **Auto-completion** in XML editors

Generated via `generate_nav2_tree_nodes_xml` executable that queries registered nodes.

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:91-101](), [nav2_behavior_tree/CMakeLists.txt:305-313]()

### Plugin Registration Macro

**Example Plugin Registration from is_pose_occupied_condition.cpp**

```cpp
// End of nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.cpp
#include "behaviortree_cpp/bt_factory.h"
BT_REGISTER_NODES(factory)
{
  factory.registerNodeType<nav2_behavior_tree::IsPoseOccupiedCondition>("IsPoseOccupied");
}
```

**Registration Steps:**
1. `BT_PLUGIN_EXPORT` macro (in CMakeLists.txt via `target_compile_definitions`) exports symbols
2. `BT_REGISTER_NODES` macro creates factory function called when plugin loaded
3. `registerNodeType<ClassName>(NodeName)` associates XML name with C++ class
4. Factory stores mapping for tree instantiation

Each plugin `.so` file self-registers when loaded by `BehaviorTreeEngine`.

**Sources:** [nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.cpp:79-83](), [nav2_behavior_tree/CMakeLists.txt:291]()

### Built-in Plugin List

Built-in plugins are automatically loaded through the generated `plugins_list.hpp`:

```cpp
// Auto-generated from plugins_list.hpp.in
#define BT_BUILTIN_PLUGINS "nav2_compute_path_to_pose_action_bt_node;\
                           nav2_follow_path_action_bt_node;\
                           nav2_spin_action_bt_node;\
                           ..."
```

The `BtNavigator` splits this string and loads all built-in plugins on startup.

**Sources:** [nav2_bt_navigator/src/bt_navigator.cpp:66-74](), [nav2_behavior_tree/CMakeLists.txt:295-298]()

### Node Usage in XML

Example XML behavior tree using documented nodes:

```xml
<root BTCPP_format="4">
  <BehaviorTree ID="MainTree">
    <PipelineSequence name="NavigateWithReplanning">
      <RateController hz="1.0">
        <RecoveryNode number_of_retries="3" name="ComputePathWithRecovery">
          <ComputePathToPose goal="{goal}" path="{path}" planner_id="GridBased"/>
          <ClearEntireCostmap service_name="global_costmap/clear_entirely_global_costmap"/>
        </RecoveryNode>
      </RateController>
      <RecoveryNode number_of_retries="3" name="FollowPathWithRecovery">
        <FollowPath path="{path}" controller_id="FollowPath"/>
        <Sequence name="RecoveryActions">
          <ClearCostmapAroundRobot service_name="local_costmap/clear_around_local_costmap" reset_distance="1.0"/>
          <Spin spin_dist="1.57"/>
        </Sequence>
      </RecoveryNode>
    </PipelineSequence>
  </BehaviorTree>
</root>
```

**Sources:** [nav2_behavior_tree/README.md:41-52]()

## Summary Table: All Available Nodes

| Category | Count | Key Use Cases |
|----------|-------|---------------|
| **Action Nodes** | 50+ | Path planning, path following, recovery behaviors, goal management, plugin selection |
| **Condition Nodes** | 17 | Goal checking, robot state, battery monitoring, error analysis, path validation |
| **Control Nodes** | 5 | Sequences, retries, round-robin, pause/resume |
| **Decorator Nodes** | 7 | Rate limiting, goal updates, single execution, path analysis |

For creating custom nodes, see [Custom Behavior Tree Nodes](#3.3). For complete node port specifications, refer to [nav2_behavior_tree/nav2_tree_nodes.xml:1-496]().

**Sources:** [nav2_behavior_tree/nav2_tree_nodes.xml:1-496](), [nav2_behavior_tree/CMakeLists.txt:51-286]()

---

