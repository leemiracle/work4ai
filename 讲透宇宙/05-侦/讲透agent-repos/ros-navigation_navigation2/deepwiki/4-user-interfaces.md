<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · page 4 User Interfaces · fetched 2026-11-19 -->

# User Interfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/toggle_collision_monitor_service.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/toggle_collision_monitor_service.hpp)
- [nav2_behavior_tree/plugins/action/toggle_collision_monitor_service.cpp](nav2_behavior_tree/plugins/action/toggle_collision_monitor_service.cpp)
- [nav2_behavior_tree/test/plugins/action/test_toggle_collision_monitor_service.cpp](nav2_behavior_tree/test/plugins/action/test_toggle_collision_monitor_service.cpp)
- [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager.hpp](nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager.hpp)
- [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager_client.hpp](nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager_client.hpp)
- [nav2_lifecycle_manager/src/lifecycle_manager.cpp](nav2_lifecycle_manager/src/lifecycle_manager.cpp)
- [nav2_lifecycle_manager/src/lifecycle_manager_client.cpp](nav2_lifecycle_manager/src/lifecycle_manager_client.cpp)
- [nav2_msgs/srv/__init__.py](nav2_msgs/srv/__init__.py)
- [nav2_ros_common/include/nav2_ros_common/lifecycle_node.hpp](nav2_ros_common/include/nav2_ros_common/lifecycle_node.hpp)
- [nav2_rviz_plugins/CMakeLists.txt](nav2_rviz_plugins/CMakeLists.txt)
- [nav2_rviz_plugins/include/nav2_rviz_plugins/goal_common.hpp](nav2_rviz_plugins/include/nav2_rviz_plugins/goal_common.hpp)
- [nav2_rviz_plugins/include/nav2_rviz_plugins/goal_pose_updater.hpp](nav2_rviz_plugins/include/nav2_rviz_plugins/goal_pose_updater.hpp)
- [nav2_rviz_plugins/include/nav2_rviz_plugins/goal_tool.hpp](nav2_rviz_plugins/include/nav2_rviz_plugins/goal_tool.hpp)
- [nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp](nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp)
- [nav2_rviz_plugins/include/nav2_rviz_plugins/ros_action_qevent.hpp](nav2_rviz_plugins/include/nav2_rviz_plugins/ros_action_qevent.hpp)
- [nav2_rviz_plugins/package.xml](nav2_rviz_plugins/package.xml)
- [nav2_rviz_plugins/plugins_description.xml](nav2_rviz_plugins/plugins_description.xml)
- [nav2_rviz_plugins/src/goal_tool.cpp](nav2_rviz_plugins/src/goal_tool.cpp)
- [nav2_rviz_plugins/src/nav2_panel.cpp](nav2_rviz_plugins/src/nav2_panel.cpp)
- [nav2_simple_commander/README.md](nav2_simple_commander/README.md)
- [nav2_simple_commander/nav2_simple_commander/example_follow_path.py](nav2_simple_commander/nav2_simple_commander/example_follow_path.py)
- [nav2_simple_commander/nav2_simple_commander/robot_navigator.py](nav2_simple_commander/nav2_simple_commander/robot_navigator.py)
- [nav2_simple_commander/setup.py](nav2_simple_commander/setup.py)
- [nav2_system_tests/src/behaviors/backup/backup_tester.py](nav2_system_tests/src/behaviors/backup/backup_tester.py)
- [nav2_system_tests/src/behaviors/drive_on_heading/drive_tester.py](nav2_system_tests/src/behaviors/drive_on_heading/drive_tester.py)
- [nav2_system_tests/src/behaviors/spin/spin_tester.py](nav2_system_tests/src/behaviors/spin/spin_tester.py)
- [nav2_system_tests/src/costmap_filters/tester_node.py](nav2_system_tests/src/costmap_filters/tester_node.py)
- [nav2_system_tests/src/gps_navigation/tester.py](nav2_system_tests/src/gps_navigation/tester.py)
- [nav2_system_tests/src/system/nav_through_poses_tester_node.py](nav2_system_tests/src/system/nav_through_poses_tester_node.py)
- [nav2_system_tests/src/system_failure/tester_node.py](nav2_system_tests/src/system_failure/tester_node.py)
- [nav2_system_tests/src/waypoint_follower/tester.py](nav2_system_tests/src/waypoint_follower/tester.py)

</details>



This document describes the user interfaces available for controlling and monitoring the Navigation2 stack. Two primary user-facing interfaces exist: the **RViz Navigation Panel** (a Qt-based graphical plugin) and the **Simple Commander API** (a Python library for application programming).

Detailed documentation for each interface is on its own sub-page:

- **4.1 RViz Navigation Panel** — interactive graphical control, state machine, lifecycle management, waypoint accumulation
- **4.2 Simple Commander API** — `BasicNavigator` Python class, all action/service wrappers, usage patterns

For information about configuring Nav2 nodes and parameters, see [Configuration and Lifecycle](#3). For details on the underlying behavior tree execution, see [Behavior Tree Navigator](#2.3).
</thinking>
</old_str>
<new_str>
This document describes the user interfaces available for controlling and monitoring the Navigation2 stack. Two primary user-facing interfaces exist: the **RViz Navigation Panel** (a Qt-based graphical plugin) and the **Simple Commander API** (a Python library for application programming).

Detailed documentation for each interface is on its own sub-page:

- **4.1 RViz Navigation Panel** — interactive graphical control, state machine, lifecycle management, waypoint accumulation
- **4.2 Simple Commander API** — `BasicNavigator` Python class, all action/service wrappers, usage patterns

For information about configuring Nav2 nodes and parameters, see [Configuration and Lifecycle](#3). For details on the underlying behavior tree execution, see [Behavior Tree Navigator](#2.3).

---

## Overview

Navigation2 provides multiple interface layers for different use cases:

| Interface Type | Primary Class / File | Package | Primary Use Case |
|---------------|----------------------|---------|------------------|
| **RViz Nav2 Panel** | `Nav2Panel` | `nav2_rviz_plugins` | Interactive visual control and monitoring |
| **Goal Tool** | `GoalTool` | `nav2_rviz_plugins` | Visual goal pose setting in RViz viewport |
| **Simple Commander API** | `BasicNavigator` | `nav2_simple_commander` | Programmatic Python control |
| **Behavior Tree XML** | User-defined XML | Any | Mission definition and customization |
| **Lifecycle Manager Services** | `LifecycleManagerClient` | `nav2_lifecycle_manager` | System state management |

Both major interfaces (`Nav2Panel` and `BasicNavigator`) wrap the same underlying ROS 2 action servers and services; they differ in their target audience (operator at a workstation vs. application developer).

Sources: [nav2_rviz_plugins/package.xml:1-49](), [nav2_rviz_plugins/plugins_description.xml:1-46](), [nav2_simple_commander/nav2_simple_commander/robot_navigator.py:76-209]()

---

## RViz Navigation Panel Architecture

The Nav2 RViz Panel (`Nav2Panel` class) is a Qt-based plugin that provides comprehensive control and monitoring of the navigation stack through the RViz interface.

### Core Components

```mermaid
graph TB
    subgraph "Nav2Panel Widget"
        StateMachine["QStateMachine<br/>(state_machine_)"]
        UIButtons["Control Buttons<br/>start_reset_button_<br/>pause_resume_button_<br/>navigation_mode_button_"]
        StatusIndicators["Status Indicators<br/>navigation_status_indicator_<br/>localization_status_indicator_<br/>navigation_goal_status_indicator_"]
        InputTabs["Input Tabs<br/>tools_tab_widget_"]
    end
    
    subgraph "ROS 2 Clients"
        ClientNode["rclcpp::Node<br/>(client_node_)"]
        NavigationClient["ActionClient<br/>(navigation_action_client_)"]
        WaypointClient["ActionClient<br/>(waypoint_follower_action_client_)"]
        NavThroughPosesClient["ActionClient<br/>(nav_through_poses_action_client_)"]
        LifecycleNav["LifecycleManagerClient<br/>(client_nav_)"]
        LifecycleLoc["LifecycleManagerClient<br/>(client_loc_)"]
    end
    
    subgraph "Monitoring Threads"
        InitialThread["InitialThread<br/>(initial_thread_)"]
        Executor["SingleThreadedExecutor<br/>(executor_)"]
    end
    
    StateMachine --> UIButtons
    StateMachine --> StatusIndicators
    UIButtons --> ClientNode
    ClientNode --> NavigationClient
    ClientNode --> WaypointClient
    ClientNode --> NavThroughPosesClient
    ClientNode --> LifecycleNav
    ClientNode --> LifecycleLoc
    
    InitialThread --> LifecycleNav
    InitialThread --> LifecycleLoc
    InitialThread -.signals.-> StateMachine
    
    Executor --> ClientNode
```

**Key Class Hierarchy:**

- `Nav2Panel` inherits from `rviz_common::Panel`
- Uses `nav2::ActionClient<T>` for navigation actions
- Uses `nav2_lifecycle_manager::LifecycleManagerClient` for system control

Sources: [nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp:61-265](), [nav2_rviz_plugins/src/nav2_panel.cpp:47-669]()

---

## Panel State Machine

The Nav2 Panel uses a `QStateMachine` to manage UI state transitions based on navigation system status and user actions.

### State Diagram

```mermaid
stateDiagram-v2
    [*] --> pre_initial
    
    pre_initial --> initial: navigationInactive signal
    pre_initial --> idle: navigationActive signal
    
    initial --> idle: Startup button clicked
    
    idle --> reset: Reset button clicked
    idle --> running: Action started
    idle --> paused: Pause button clicked
    idle --> accumulating: Mode button clicked
    
    running --> idle: Action completed
    running --> canceled: Cancel button clicked
    
    canceled --> idle: Auto transition
    
    paused --> resumed: Resume button clicked
    
    resumed --> idle: Auto transition
    
    accumulating --> idle: Cancel button clicked
    accumulating --> accumulated_wp: Start WP button
    accumulating --> accumulated_nav_through_poses: Start NTP button
    
    accumulated_wp --> idle: Action completed
    accumulated_wp --> canceled: Cancel button clicked
    accumulated_wp --> resumed_wp: Pause WP button
    
    accumulated_nav_through_poses --> idle: Action completed
    accumulated_nav_through_poses --> canceled: Cancel button clicked
    
    resumed_wp --> accumulated_wp: Resume WP button
    resumed_wp --> canceled: Cancel button clicked
    
    reset --> initial: Auto transition
```

### State Descriptions

| State | UI Configuration | Purpose |
|-------|------------------|---------|
| `pre_initial` | All buttons disabled | Initial startup, checking system status |
| `initial` | "Startup" button enabled | Waiting for user to start Nav2 system |
| `idle` | "Reset", "Pause", "Mode" enabled | Nav2 active, ready for navigation |
| `running` | "Cancel" button enabled | NavigateToPose action in progress |
| `accumulating` | "Add Pose", "Remove Pose" enabled | Collecting waypoints/poses |
| `accumulated_wp` | "Cancel", "Pause WP" enabled | FollowWaypoints action active |
| `accumulated_nav_through_poses` | "Cancel" enabled | NavigateThroughPoses action active |
| `paused` | "Resume" button enabled | System paused (nodes deactivated) |
| `canceled` | Transitional state | Action cancellation in progress |
| `reset` | Transitional state | System shutdown in progress |

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:112-449](), [nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp:213-234]()

---

## Initial System Status Detection

The panel uses an `InitialThread` to asynchronously detect the status of the navigation and localization systems at startup.

```mermaid
sequenceDiagram
    participant Panel as Nav2Panel
    participant InitThread as InitialThread
    participant NavLC as LifecycleManagerClient<br/>(navigation)
    participant LocLC as LifecycleManagerClient<br/>(localization)
    
    Panel->>InitThread: start()
    activate InitThread
    
    loop Until timeout
        InitThread->>NavLC: is_active()
        NavLC-->>InitThread: SystemStatus
    end
    
    loop Twice (may not exist in SLAM mode)
        InitThread->>LocLC: is_active()
        LocLC-->>InitThread: SystemStatus
    end
    
    alt Navigation Active
        InitThread->>Panel: navigationActive signal
        Panel->>Panel: Transition to idle state
    else Navigation Inactive
        InitThread->>Panel: navigationInactive signal
        Panel->>Panel: Transition to initial state
    end
    
    alt Localization Active
        InitThread->>Panel: localizationActive signal
    else Localization Inactive
        InitThread->>Panel: localizationInactive signal
    end
    
    deactivate InitThread
```

**Implementation Details:**

- Thread class: `InitialThread` at [nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp:267-323]()
- Uses Qt signals to communicate with main UI thread
- Checks navigation lifecycle manager at `lifecycle_manager_navigation`
- Checks localization lifecycle manager at `lifecycle_manager_localization`
- Tolerates localization manager absence (e.g., SLAM-only configurations)

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:490-526](), [nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp:267-323]()

---

## Navigation Action Integration

The panel integrates with three primary navigation action servers through `nav2::ActionClient` wrappers.

### Action Client Architecture

```mermaid
graph LR
    subgraph "Nav2Panel"
        NavToPoseUI["NavigateToPose Tab"]
        NavThroughUI["NavigateThroughPoses Tab"]
        WaypointUI["Waypoint Controls"]
    end
    
    subgraph "Action Clients"
        NavClient["navigation_action_client_<br/>NavigateToPose"]
        WPClient["waypoint_follower_action_client_<br/>FollowWaypoints"]
        NTPClient["nav_through_poses_action_client_<br/>NavigateThroughPoses"]
    end
    
    subgraph "Nav2 Action Servers"
        NavServer["BT Navigator<br/>/navigate_to_pose"]
        WPServer["Waypoint Follower<br/>/follow_waypoints"]
        NTPServer["BT Navigator<br/>/navigate_through_poses"]
    end
    
    subgraph "Feedback Subscribers"
        NavFeedback["navigation_feedback_sub_"]
        NTPFeedback["nav_through_poses_feedback_sub_"]
        NavStatus["navigation_goal_status_sub_"]
        NTPStatus["nav_through_poses_goal_status_sub_"]
    end
    
    NavToPoseUI --> NavClient
    NavThroughUI --> NTPClient
    WaypointUI --> WPClient
    
    NavClient --> NavServer
    WPClient --> WPServer
    NTPClient --> NTPServer
    
    NavServer -.feedback.-> NavFeedback
    NTPServer -.feedback.-> NTPFeedback
    NavServer -.status.-> NavStatus
    NTPServer -.status.-> NTPStatus
    
    NavFeedback --> NavToPoseUI
    NTPFeedback --> NavThroughUI
```

**Action Types:**

| Action | Message Type | Default Topic | Panel Method |
|--------|-------------|---------------|--------------|
| NavigateToPose | `nav2_msgs::action::NavigateToPose` | `/navigate_to_pose` | `startNavigation()` |
| FollowWaypoints | `nav2_msgs::action::FollowWaypoints` | `/follow_waypoints` | `startWaypointFollowing()` |
| NavigateThroughPoses | `nav2_msgs::action::NavigateThroughPoses` | `/navigate_through_poses` | `startNavThroughPoses()` |

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:670-686](), [nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp:141-157]()

---

## NavigateToPose Interface

The NavigateToPose tab allows users to manually specify goal poses with precise numeric inputs.

### UI Components

```mermaid
graph TB
    subgraph "NavigateToPose Tab"
        FrameID["Frame ID<br/>(nav_to_pose_frame_id_)<br/>QLineEdit"]
        PosX["Position X<br/>(nav_to_pose_x_)<br/>QDoubleSpinBox"]
        PosY["Position Y<br/>(nav_to_pose_y_)<br/>QDoubleSpinBox"]
        Yaw["Yaw radians<br/>(nav_to_pose_yaw_)<br/>QDoubleSpinBox"]
        BTFile["Behavior Tree XML<br/>(behavior_tree_file_)<br/>QLineEdit"]
        SendButton["Start NavigateToPose<br/>(start_nav_to_pose_button_)"]
    end
    
    SendButton --> BuildGoal["Build NavigateToPose::Goal"]
    BuildGoal --> SendAction["Send to navigation_action_client_"]
    
    BTFile -.optional.-> BuildGoal
```

**Input Ranges:**

- Position X/Y: -1000.0 to 1000.0 meters, 3 decimal precision
- Yaw: -π to π radians, 4 decimal precision
- Frame ID: Default "map"
- Behavior Tree: Optional custom BT XML path

**Goal Construction:**

```
navigation_goal_.pose.header.frame_id = nav_to_pose_frame_id_->text()
navigation_goal_.pose.header.stamp = now()
navigation_goal_.pose.pose.position.x = nav_to_pose_x_->value()
navigation_goal_.pose.pose.position.y = nav_to_pose_y_->value()
navigation_goal_.pose.pose.orientation = orientationAroundZAxis(yaw)
navigation_goal_.behavior_tree = behavior_tree_file_->text()
```

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:583-617](), [nav2_rviz_plugins/src/nav2_panel.cpp:824-857]()

---

## NavigateThroughPoses / Waypoint Following Interface

The second tab provides waypoint accumulation for multi-pose navigation with two execution modes.

### Pose Accumulation Flow

```mermaid
sequenceDiagram
    participant User
    participant Panel as Nav2Panel
    participant GoalTool as GoalTool
    participant GoalUpdater
    participant TabUI as Nav Through Poses Tabs
    
    User->>Panel: Click "Mode" button
    Panel->>Panel: Transition to accumulating state
    Panel->>Panel: Enable "Add Pose", "Remove Pose"
    
    alt Using Goal Tool
        User->>GoalTool: Set pose in RViz
        GoalTool->>GoalUpdater: setGoal(x, y, theta, frame)
        GoalUpdater->>Panel: onNewGoal signal
        Panel->>Panel: Append to acummulated_poses_
    else Using Add Pose Button
        User->>Panel: Click "Add Pose"
        Panel->>Panel: Create new pose tab
        Panel->>TabUI: Add NavThroughPoseTab
        User->>TabUI: Enter pose values
        Panel->>Panel: updateAccumulatedPosesFromTabs()
    end
    
    Panel->>Panel: Display poses in tabs
    Panel->>TabUI: syncTabsWithAccumulatedPoses()
    
    User->>Panel: Click "Start Waypoint Following"
    Panel->>Panel: Build FollowWaypoints::Goal
    Panel->>Panel: Send to waypoint_follower_action_client_
    
    alt Or
        User->>Panel: Click "Start NavigateThroughPoses"
        Panel->>Panel: Build NavigateThroughPoses::Goal
        Panel->>Panel: Send to nav_through_poses_action_client_
    end
```

**Waypoint Following Options:**

| Feature | Widget | Purpose |
|---------|--------|---------|
| Number of Loops | `nr_of_loops_` (QLineEdit) | Specify how many times to traverse waypoints |
| Store Initial Pose | `store_initial_pose_checkbox_` | Add current robot pose as first waypoint |
| Pause/Resume | `pause_waypoint_button_` | Pause and resume waypoint traversal |
| Save/Load | `save_waypoints_button_`, `load_waypoints_button_` | Persist waypoints to YAML file |

**Key Data Structures:**

- `acummulated_poses_` (nav_msgs::msg::Goals): Current set of accumulated poses
- `nav_through_pose_tabs_` (vector<NavThroughPoseTab>): UI tab widgets for manual entry
- `store_poses_` (nav_msgs::msg::Goals): Saved poses for loop continuation

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:619-666](), [nav2_rviz_plugins/src/nav2_panel.cpp:1068-1266]()

---

## Lifecycle Management Integration

The panel directly controls Nav2 lifecycle states through `LifecycleManagerClient` instances.

### Lifecycle Operations

```mermaid
graph TB
    subgraph "Panel UI Buttons"
        StartupBtn["'Startup' button<br/>(initial state)"]
        ResetBtn["'Reset' button<br/>(idle state)"]
        PauseBtn["'Pause' button<br/>(idle state)"]
        ResumeBtn["'Resume' button<br/>(paused state)"]
    end
    
    subgraph "LifecycleManagerClient"
        NavClient["client_nav_<br/>lifecycle_manager_navigation"]
        LocClient["client_loc_<br/>lifecycle_manager_localization"]
    end
    
    subgraph "Lifecycle Manager Services"
        ManageService["/lifecycle_manager_*/manage_nodes<br/>ManageLifecycleNodes"]
        IsActiveService["/lifecycle_manager_*/is_active<br/>Trigger"]
    end
    
    StartupBtn -->|onStartup| NavClient
    StartupBtn -->|onStartup| LocClient
    ResetBtn -->|onShutdown| NavClient
    ResetBtn -->|onShutdown| LocClient
    PauseBtn -->|onPause| NavClient
    PauseBtn -->|onPause| LocClient
    ResumeBtn -->|onResume| NavClient
    ResumeBtn -->|onResume| LocClient
    
    NavClient --> ManageService
    NavClient --> IsActiveService
    LocClient --> ManageService
    LocClient --> IsActiveService
```

**Panel Callback Methods:**

| Method | Lifecycle Command | Effect |
|--------|------------------|---------|
| `onStartup()` | `startup()` | Configure and activate all managed nodes |
| `onShutdown()` | `shutdown()` | Deactivate, cleanup, and finalize all nodes |
| `onPause()` | `pause()` | Deactivate nodes (keep configured) |
| `onResume()` | `resume()` | Reactivate nodes from inactive state |
| `onCancel()` | N/A | Cancel current navigation action |

**Client Initialization:**

```
client_nav_ = std::make_shared<LifecycleManagerClient>(
    "lifecycle_manager_navigation", client_node_);
client_loc_ = std::make_shared<LifecycleManagerClient>(
    "lifecycle_manager_localization", client_node_);
```

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:486-489](), [nav2_rviz_plugins/src/nav2_panel.cpp:744-814](), [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager_client.hpp:44-133]()

---

## Goal Tool Plugin

The `GoalTool` is a separate RViz tool plugin that provides visual goal setting directly in the 3D viewport.

### Goal Tool Architecture

```mermaid
graph LR
    subgraph "RViz Toolbar"
        GoalToolIcon["Goal Tool Icon<br/>(shortcut: 'g')"]
    end
    
    subgraph "GoalTool Class"
        PoseTool["PoseTool base<br/>(from rviz_default_plugins)"]
        OnPoseSet["onPoseSet(x, y, theta)"]
    end
    
    subgraph "Global Communication"
        GoalUpdater["GoalUpdater<br/>(GoalPoseUpdater instance)"]
    end
    
    subgraph "Nav2Panel"
        OnNewGoalSlot["onNewGoal(x, y, theta, frame) slot"]
        AppendPose["Append to acummulated_poses_"]
    end
    
    GoalToolIcon --> PoseTool
    User -->|Click & drag in viewport| PoseTool
    PoseTool --> OnPoseSet
    OnPoseSet --> GoalUpdater
    GoalUpdater -.signal.-> OnNewGoalSlot
    OnNewGoalSlot --> AppendPose
```

**Global Goal Updater Pattern:**

The code uses a global `GoalPoseUpdater` instance to bridge the `GoalTool` and `Nav2Panel`:

```cpp
// Defined globally in nav2_panel.cpp
GoalPoseUpdater GoalUpdater;

// In GoalTool::onPoseSet
GoalUpdater.setGoal(x, y, theta, context_->getFixedFrame());

// In Nav2Panel constructor
QObject::connect(
    &GoalUpdater, &GoalPoseUpdater::updateGoal,
    this, &Nav2Panel::onNewGoal);
```

**Tool Registration:**

The plugin is registered in `plugins_description.xml`:
```xml
<class name="nav2_rviz_plugins/GoalTool"
       type="nav2_rviz_plugins::GoalTool"
       base_class_type="rviz_common::Tool">
  <description>A tool used to specify the navigation goal pose.</description>
</class>
```

Sources: [nav2_rviz_plugins/src/goal_tool.cpp:27-54](), [nav2_rviz_plugins/src/nav2_panel.cpp:44-45](), [nav2_rviz_plugins/plugins_description.xml:3-7]()

---

## Status Indicators and Feedback Display

The panel provides real-time status information through HTML-formatted QLabel widgets.

### Status Indicator Types

```mermaid
graph TB
    subgraph "Status Indicators"
        NavStatus["navigation_status_indicator_<br/>Active/Inactive/Unknown"]
        LocStatus["localization_status_indicator_<br/>Active/Inactive/Unknown"]
        GoalStatus["navigation_goal_status_indicator_<br/>Goal status code"]
        Feedback["navigation_feedback_indicator_<br/>Distance/Time remaining"]
        WPStatus["waypoint_status_indicator_<br/>Current waypoint progress"]
    end
    
    subgraph "Data Sources"
        InitThread["InitialThread signals"]
        GoalSub["navigation_goal_status_sub_<br/>GoalStatusMessage"]
        NavFeedSub["navigation_feedback_sub_<br/>NavigateToPose feedback"]
        NTPFeedSub["nav_through_poses_feedback_sub_<br/>NavigateThroughPoses feedback"]
    end
    
    InitThread --> NavStatus
    InitThread --> LocStatus
    GoalSub --> GoalStatus
    NavFeedSub --> Feedback
    NTPFeedSub --> Feedback
```

**Feedback Label Generation:**

For NavigateToPose:
```
Distance remaining: <distance> m
Estimated time remaining: <time> s
Number of recoveries: <count>
Current recovery: <recovery_name>
```

For NavigateThroughPoses:
```
Number of poses remaining: <count>
Distance remaining: <distance> m
```

**Status HTML Formatting:**

```cpp
const QString navigation_active(
    "<table><tr><td width=150><b>Navigation:</b></td>"
    "<td><font color=green>active</color></td></tr></table>");
```

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:88-109](), [nav2_rviz_plugins/src/nav2_panel.cpp:1535-1601]()

---

## Waypoint Persistence

The panel supports saving and loading waypoint lists to/from YAML files.

### Save/Load Flow

```mermaid
sequenceDiagram
    participant User
    participant Panel as Nav2Panel
    participant FileDialog as QFileDialog
    participant YAMLFile as YAML File
    
    User->>Panel: Click "Save" button
    Panel->>FileDialog: getSaveFileName()
    FileDialog-->>Panel: selected_file_path
    Panel->>Panel: Convert acummulated_poses_ to YAML
    Panel->>YAMLFile: Write YAML document
    
    Note over YAMLFile: Format:<br/>waypoints:<br/>  - x: value<br/>    y: value<br/>    z: value<br/>    qx: value<br/>    qy: value<br/>    qz: value<br/>    qw: value
    
    User->>Panel: Click "Load" button
    Panel->>FileDialog: getOpenFileName()
    FileDialog-->>Panel: selected_file_path
    Panel->>YAMLFile: Read YAML document
    YAMLFile-->>Panel: waypoints data
    Panel->>Panel: Parse and populate acummulated_poses_
    Panel->>Panel: syncTabsWithAccumulatedPoses()
```

**YAML Format:**

```yaml
waypoints:
  - x: 1.0
    y: 2.0
    z: 0.0
    qx: 0.0
    qy: 0.0
    qz: 0.707
    qw: 0.707
  - x: 3.0
    y: 4.0
    z: 0.0
    # ... quaternion values
```

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:1268-1402]()

---

## Panel Configuration Persistence

The panel saves and restores its configuration state in RViz config files.

### Persisted Configuration

```mermaid
graph LR
    subgraph "RViz Config File"
        BTPath["Behavior Tree Path"]
        NavFrame["NavigateToPose Frame"]
        NavX["NavigateToPose X"]
        NavY["NavigateToPose Y"]
        NavYaw["NavigateToPose Yaw"]
    end
    
    subgraph "Panel State"
        BTWidget["behavior_tree_file_"]
        FrameWidget["nav_to_pose_frame_id_"]
        XWidget["nav_to_pose_x_"]
        YWidget["nav_to_pose_y_"]
        YawWidget["nav_to_pose_yaw_"]
    end
    
    BTPath <-.save/load.-> BTWidget
    NavFrame <-.save/load.-> FrameWidget
    NavX <-.save/load.-> XWidget
    NavY <-.save/load.-> YWidget
    NavYaw <-.save/load.-> YawWidget
```

**Implementation:**

```cpp
void Nav2Panel::save(rviz_common::Config config) const {
  Panel::save(config);
  config.mapSetValue("behavior_tree", behavior_tree_file_->text());
  config.mapSetValue("navigate_to_pose_frame_id", 
                     nav_to_pose_frame_id_->text());
  config.mapSetValue("navigate_to_pose_x", nav_to_pose_x_->value());
  // ... etc
}

void Nav2Panel::load(const rviz_common::Config & config) {
  Panel::load(config);
  QString bt;
  if (config.mapGetString("behavior_tree", &bt)) {
    behavior_tree_file_->setText(bt);
  }
  // ... etc
}
```

Sources: [nav2_rviz_plugins/src/nav2_panel.cpp:1603-1640]()

---

## Package Build Configuration

The Nav2 RViz plugins package is built as a shared library with Qt and RViz dependencies.

### Build Dependencies

| Category | Dependencies |
|----------|-------------|
| **Qt Framework** | Qt5 or Qt6 Core, Gui, Widgets, StateMachine (Qt6), Concurrent |
| **ROS 2 Packages** | rclcpp, rclcpp_action, rviz_common, rviz_default_plugins, rviz_rendering |
| **Nav2 Packages** | nav2_lifecycle_manager, nav2_msgs, nav2_util, nav2_route |
| **Utilities** | yaml-cpp, pluginlib, tf2_geometry_msgs |

**Plugin Export:**

```cmake
pluginlib_export_plugin_description_file(rviz_common plugins_description.xml)
```

This makes the Nav2 panel and tools discoverable by RViz's plugin system.

**Library Target:**

- Library name: `nav2_rviz_plugins`
- Installed to: `lib/` directory
- Headers installed to: `include/nav2_rviz_plugins/`
- Icons installed to: `share/nav2_rviz_plugins/icons/`

Sources: [nav2_rviz_plugins/CMakeLists.txt:1-176](), [nav2_rviz_plugins/package.xml:1-49]()

---

## Integration with Other Nav2 Components

The user interfaces serve as the entry point to the broader Nav2 system.

### Component Interaction Summary

```mermaid
graph TB
    subgraph "User Interfaces"
        RVizPanel["Nav2Panel<br/>RViz Plugin"]
        GoalTool["GoalTool<br/>RViz Plugin"]
    end
    
    subgraph "Lifecycle Layer"
        LCManager["Lifecycle Manager<br/>System Control"]
    end
    
    subgraph "Navigation Orchestration"
        BTNavigator["BT Navigator<br/>Behavior Tree Execution"]
        WPFollower["Waypoint Follower<br/>Sequential Goals"]
    end
    
    subgraph "Navigation Services"
        PlannerSrv["Planner Server"]
        ControllerSrv["Controller Server"]
        BehaviorSrv["Behavior Server"]
    end
    
    RVizPanel -->|startup/shutdown/pause/resume| LCManager
    RVizPanel -->|NavigateToPose action| BTNavigator
    RVizPanel -->|NavigateThroughPoses action| BTNavigator
    RVizPanel -->|FollowWaypoints action| WPFollower
    GoalTool -.goal pose.-> RVizPanel
    
    LCManager -.manages.-> BTNavigator
    LCManager -.manages.-> WPFollower
    LCManager -.manages.-> PlannerSrv
    LCManager -.manages.-> ControllerSrv
    
    BTNavigator --> PlannerSrv
    BTNavigator --> ControllerSrv
    BTNavigator --> BehaviorSrv
    WPFollower --> BTNavigator
```

**Key Integration Points:**

1. **Lifecycle Control**: Panel directly manages node lifecycle states via LifecycleManager service calls
2. **Action Goals**: Panel sends high-level navigation goals to BT Navigator and Waypoint Follower
3. **Status Monitoring**: Panel subscribes to action feedback and goal status messages
4. **Behavior Trees**: Optional behavior tree XML path can be specified per navigation request

For more details on:
- Behavior tree execution: See [Behavior Tree Navigator](#2.3)
- Lifecycle management: See [Lifecycle Management](#3.2)
- Action server implementations: See [Global Path Planning](#2.4) and [Local Path Control](#2.5)

Sources: High-level system architecture diagrams, [nav2_rviz_plugins/src/nav2_panel.cpp:670-696]()

---

