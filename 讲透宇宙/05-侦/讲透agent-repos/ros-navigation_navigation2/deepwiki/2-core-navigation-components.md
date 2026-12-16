<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · page 2 Core Navigation Components · fetched 2026-11-19 -->

# Core Navigation Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/CMakeLists.txt](nav2_behavior_tree/CMakeLists.txt)
- [nav2_behavior_tree/include/nav2_behavior_tree/behavior_tree_engine.hpp](nav2_behavior_tree/include/nav2_behavior_tree/behavior_tree_engine.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/decorator/path_longer_on_approach.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/decorator/path_longer_on_approach.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/utils/loop_rate.hpp](nav2_behavior_tree/include/nav2_behavior_tree/utils/loop_rate.hpp)
- [nav2_behavior_tree/nav2_tree_nodes.xml](nav2_behavior_tree/nav2_tree_nodes.xml)
- [nav2_behavior_tree/plugins/decorator/path_longer_on_approach.cpp](nav2_behavior_tree/plugins/decorator/path_longer_on_approach.cpp)
- [nav2_behavior_tree/src/behavior_tree_engine.cpp](nav2_behavior_tree/src/behavior_tree_engine.cpp)
- [nav2_behavior_tree/test/plugins/action/CMakeLists.txt](nav2_behavior_tree/test/plugins/action/CMakeLists.txt)
- [nav2_behavior_tree/test/plugins/action/test_bt_action_node.cpp](nav2_behavior_tree/test/plugins/action/test_bt_action_node.cpp)
- [nav2_bringup/params/nav2_params.yaml](nav2_bringup/params/nav2_params.yaml)
- [nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp](nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp)
- [nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_through_poses.hpp](nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_through_poses.hpp)
- [nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_to_pose.hpp](nav2_bt_navigator/include/nav2_bt_navigator/navigators/navigate_to_pose.hpp)
- [nav2_bt_navigator/src/bt_navigator.cpp](nav2_bt_navigator/src/bt_navigator.cpp)
- [nav2_bt_navigator/src/navigators/navigate_through_poses.cpp](nav2_bt_navigator/src/navigators/navigate_through_poses.cpp)
- [nav2_bt_navigator/src/navigators/navigate_to_pose.cpp](nav2_bt_navigator/src/navigators/navigate_to_pose.cpp)
- [nav2_controller/include/nav2_controller/controller_server.hpp](nav2_controller/include/nav2_controller/controller_server.hpp)
- [nav2_controller/src/controller_server.cpp](nav2_controller/src/controller_server.cpp)
- [nav2_core/include/nav2_core/behavior_tree_navigator.hpp](nav2_core/include/nav2_core/behavior_tree_navigator.hpp)
- [nav2_msgs/action/BackUp.action](nav2_msgs/action/BackUp.action)
- [nav2_msgs/action/ComputePathToPose.action](nav2_msgs/action/ComputePathToPose.action)
- [nav2_msgs/action/FollowPath.action](nav2_msgs/action/FollowPath.action)
- [nav2_msgs/action/NavigateThroughPoses.action](nav2_msgs/action/NavigateThroughPoses.action)
- [nav2_msgs/action/NavigateToPose.action](nav2_msgs/action/NavigateToPose.action)
- [nav2_msgs/action/Spin.action](nav2_msgs/action/Spin.action)
- [nav2_msgs/msg/TrackingFeedback.msg](nav2_msgs/msg/TrackingFeedback.msg)
- [nav2_navfn_planner/CMakeLists.txt](nav2_navfn_planner/CMakeLists.txt)
- [nav2_navfn_planner/include/nav2_navfn_planner/navfn_planner.hpp](nav2_navfn_planner/include/nav2_navfn_planner/navfn_planner.hpp)
- [nav2_navfn_planner/package.xml](nav2_navfn_planner/package.xml)
- [nav2_navfn_planner/src/navfn_planner.cpp](nav2_navfn_planner/src/navfn_planner.cpp)
- [nav2_navfn_planner/test/CMakeLists.txt](nav2_navfn_planner/test/CMakeLists.txt)
- [nav2_navfn_planner/test/test_dynamic_parameters.cpp](nav2_navfn_planner/test/test_dynamic_parameters.cpp)
- [nav2_planner/include/nav2_planner/planner_server.hpp](nav2_planner/include/nav2_planner/planner_server.hpp)
- [nav2_planner/src/planner_server.cpp](nav2_planner/src/planner_server.cpp)
- [nav2_simple_commander/nav2_simple_commander/example_nav_through_poses.py](nav2_simple_commander/nav2_simple_commander/example_nav_through_poses.py)
- [nav2_simple_commander/nav2_simple_commander/example_nav_to_pose.py](nav2_simple_commander/nav2_simple_commander/example_nav_to_pose.py)
- [nav2_smoother/src/nav2_smoother.cpp](nav2_smoother/src/nav2_smoother.cpp)
- [nav2_system_tests/src/behavior_tree/test_behavior_tree_node.cpp](nav2_system_tests/src/behavior_tree/test_behavior_tree_node.cpp)
- [nav2_system_tests/src/costmap_filters/keepout_params.yaml](nav2_system_tests/src/costmap_filters/keepout_params.yaml)
- [nav2_system_tests/src/costmap_filters/speed_global_params.yaml](nav2_system_tests/src/costmap_filters/speed_global_params.yaml)
- [nav2_system_tests/src/costmap_filters/speed_local_params.yaml](nav2_system_tests/src/costmap_filters/speed_local_params.yaml)
- [nav2_system_tests/src/gps_navigation/nav2_no_map_params.yaml](nav2_system_tests/src/gps_navigation/nav2_no_map_params.yaml)
- [nav2_system_tests/src/system/nav2_system_params.yaml](nav2_system_tests/src/system/nav2_system_params.yaml)
- [nav2_util/src/path_utils.cpp](nav2_util/src/path_utils.cpp)

</details>



## Purpose and Scope

This document provides an overview of the core functional components that comprise the Navigation2 navigation stack. It explains the architecture of the primary server nodes, their responsibilities, and how they interact to enable autonomous mobile robot navigation. Each component is introduced at a high level, with references to the packages and key classes that implement them.

For detailed information about specific components, refer to the child pages:
- Localization: [2.1](#2.1)
- Environment representation and costmaps: [2.2](#2.2)
- Behavior tree orchestration: [2.3](#2.3)
- Path planning: [2.4](#2.4)
- Path following and control: [2.5](#2.5)
- Recovery behaviors: [2.6](#2.6)
- Waypoint following: [2.7](#2.7)

For system-level lifecycle management and configuration, see [Configuration and Lifecycle](#3). For the plugin development interface, see [Plugin Development](#5.5).

---

## Component Architecture Overview

Nav2's navigation system is structured as a collection of specialized server nodes that communicate via ROS 2 actions, services, and topics. The **BT Navigator** serves as the orchestration layer, using behavior trees to coordinate the other servers. Each server implements a specific navigation capability and exposes it through a well-defined ROS 2 action or service interface.

### Core Navigation Servers

| Server Node | Package | Primary Action/Service | Purpose |
|------------|---------|----------------------|---------|
| `bt_navigator` | `nav2_bt_navigator` | `NavigateToPose`, `NavigateThroughPoses` | Orchestrates navigation tasks via behavior trees |
| `planner_server` | `nav2_planner` | `ComputePathToPose`, `ComputePathThroughPoses` | Computes collision-free global paths |
| `controller_server` | `nav2_controller` | `FollowPath` | Executes local trajectory control to follow paths |
| `smoother_server` | `nav2_smoother` | `SmoothPath` | Post-processes paths to improve smoothness |
| `behavior_server` | `nav2_behaviors` | `Spin`, `BackUp`, `Wait`, etc. | Executes atomic recovery and utility behaviors |
| `waypoint_follower` | `nav2_waypoint_follower` | `FollowWaypoints` | Sequences navigation through multiple waypoints |
| `route_server` | `nav2_route` | `ComputeRoute`, `ComputeAndTrackRoute` | Graph-based topological route planning and tracking |
| `collision_monitor` | `nav2_collision_monitor` | `cmd_vel` (modifier topic) | Real-time velocity modification based on sensor proximity zones |
| `docking_server` | `opennav_docking` | `DockRobot`, `UndockRobot` | Autonomous docking and undocking from charging stations |

### Perception and State Estimation

| Node | Package | Purpose |
|------|---------|---------|
| `amcl` | `nav2_amcl` | Adaptive Monte Carlo Localization for robot pose estimation |
| `map_server` | `nav2_map_server` | Loads and serves static occupancy grid maps |
| Costmap nodes | `nav2_costmap_2d` | Maintain layered environmental representations for planning and control |
| `velocity_smoother` | `nav2_velocity_smoother` | Enforces acceleration limits on `cmd_vel` output before hardware delivery |

**Diagram: Core Component Architecture with Code Entities**

```mermaid
graph TB
    subgraph "Orchestration Layer"
        BTNavigator["bt_navigator\nBtNavigator class\nnav2_bt_navigator/src/bt_navigator.cpp"]
        NavigatorPlugins["Navigator Plugins\nNavigateToPoseNavigator\nNavigateThroughPosesNavigator"]
    end

    subgraph "Planning and Control Servers"
        PlannerServer["planner_server\nPlannerServer class\nnav2_planner"]
        ControllerServer["controller_server\nControllerServer class\nnav2_controller"]
        SmootherServer["smoother_server\nSmootherServer class\nnav2_smoother"]
        BehaviorServer["behavior_server\nnav2_behaviors"]
    end

    subgraph "Support Servers"
        WaypointFollower["waypoint_follower\nWaypointFollower class\nnav2_waypoint_follower"]
        RouteServer["route_server\nnav2_route"]
    end

    subgraph "Perception and State"
        AMCL["amcl\nAmclNode\nnav2_amcl"]
        MapServer["map_server\nnav2_map_server"]
        GlobalCostmap["global_costmap\nCostmap2DROS\nnav2_costmap_2d"]
        LocalCostmap["local_costmap\nCostmap2DROS\nnav2_costmap_2d"]
        CollisionMonitor["collision_monitor\nnav2_collision_monitor"]
    end

    subgraph "Plugin Interfaces nav2_core"
        GlobalPlannerIF["nav2_core::GlobalPlanner"]
        ControllerIF["nav2_core::Controller"]
        SmootherIF["nav2_core::Smoother"]
        BehaviorIF["nav2_core::Behavior"]
        NavigatorBaseIF["nav2_core::NavigatorBase"]
    end

    BTNavigator --> NavigatorPlugins
    NavigatorPlugins --> NavigatorBaseIF
    NavigatorPlugins --> PlannerServer
    NavigatorPlugins --> ControllerServer
    NavigatorPlugins --> SmootherServer
    NavigatorPlugins --> BehaviorServer
    NavigatorPlugins --> WaypointFollower
    NavigatorPlugins --> RouteServer

    PlannerServer --> GlobalPlannerIF
    ControllerServer --> ControllerIF
    SmootherServer --> SmootherIF
    BehaviorServer --> BehaviorIF

    PlannerServer --> GlobalCostmap
    ControllerServer --> LocalCostmap
    BehaviorServer --> LocalCostmap
    RouteServer --> GlobalCostmap

    MapServer --> GlobalCostmap
    AMCL -.->|"TF map-to-odom"| GlobalCostmap
    AMCL -.->|"TF map-to-odom"| LocalCostmap
    ControllerServer -.->|"cmd_vel"| CollisionMonitor
```

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:1-200](), [nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp:1-111](), [nav2_bringup/params/nav2_params.yaml:1-599]()

---

## Behavior Tree Navigator

The `BtNavigator` node ([nav2_bt_navigator/src/bt_navigator.cpp:35-192]()) is the central orchestration component. It loads and executes behavior tree XML files that define navigation logic as a hierarchical task structure. The node hosts multiple navigator plugins, each handling a specific navigation task type:

- **NavigateToPoseNavigator**: Executes single-goal navigation
- **NavigateThroughPosesNavigator**: Sequences navigation through multiple poses

The behavior tree framework ([nav2_behavior_tree]()) provides a library of BT nodes ([nav2_behavior_tree/nav2_tree_nodes.xml:1-546]()) that wrap action clients to the other servers. This allows users to compose custom navigation behaviors by authoring XML files without modifying C++ code.

**Key Classes:**
- `nav2_bt_navigator::BtNavigator` ([nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp:40-106]())
- `nav2_core::NavigatorBase` (base class for navigator plugins)
- `nav2_behavior_tree::BehaviorTreeEngine` (BT execution engine)

**Configuration:** [nav2_bringup/params/nav2_params.yaml:43-90]()

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:35-192](), [nav2_behavior_tree/nav2_tree_nodes.xml:1-546](), [nav2_bringup/params/nav2_params.yaml:43-90]()

---

## Planning and Control Servers

### Planner Server

The **planner_server** computes global collision-free paths from a start pose to a goal pose using the global costmap. It exposes the `ComputePathToPose` and `ComputePathThroughPoses` actions. The server loads planner plugins via `pluginlib`, allowing users to select algorithms such as NavFn, SMAC Hybrid-A*, or Theta*.

**Plugin Interface:** `nav2_core::GlobalPlanner` ([nav2_core/include/nav2_core/global_planner.hpp]())

**Available Planners:**
- `nav2_navfn_planner::NavfnPlanner` (Dijkstra/A* on grid)
- `nav2_smac_planner::SmacPlannerHybrid` (Hybrid-A* with kinematic constraints)
- `nav2_smac_planner::SmacPlannerLattice` (State lattice planner)
- `nav2_theta_star_planner::ThetaStarPlanner` (Any-angle planner)

**Configuration:** [nav2_bringup/params/nav2_params.yaml:385-397]()

### Controller Server

The **controller_server** executes local trajectory control to follow a given path. It runs at a fixed frequency (typically 20 Hz), continuously computing velocity commands (`cmd_vel`) based on the local costmap, robot pose, and path. The server loads controller, goal checker, and progress checker plugins.

**Plugin Interfaces:**
- `nav2_core::Controller` (trajectory generation)
- `nav2_core::GoalChecker` (goal tolerance checking)
- `nav2_core::ProgressChecker` (stuck detection)
- `nav2_core::PathHandler` (path preprocessing)

**Available Controllers:**
- `nav2_regulated_pure_pursuit_controller::RegulatedPurePursuitController`
- `nav2_mppi_controller::MPPIController`
- `dwb_core::DWBLocalPlanner`
- `nav2_graceful_controller::GracefulController`
- `nav2_rotation_shim_controller::RotationShimController`

**Configuration:** [nav2_bringup/params/nav2_params.yaml:91-233]()

### Smoother Server

The **smoother_server** post-processes paths generated by the planner to improve smoothness and reduce oscillations. It takes a path as input and returns a smoothed path using optimization techniques.

**Plugin Interface:** `nav2_core::Smoother`

**Available Smoothers:**
- `nav2_smoother::SimpleSmoother` (gradient-based smoothing)
- `nav2_constrained_smoother::ConstrainedSmoother` (with kinematic constraints)

**Configuration:** [nav2_bringup/params/nav2_params.yaml:398-417]()

### Behavior Server

The **behavior_server** implements atomic navigation behaviors used for recovery (when navigation gets stuck) and utility operations. Each behavior is implemented as a plugin and exposed as a ROS 2 action.

**Plugin Interface:** `nav2_core::Behavior`

**Available Behaviors:**
- `nav2_behaviors::Spin` (in-place rotation)
- `nav2_behaviors::BackUp` (reverse along current heading)
- `nav2_behaviors::DriveOnHeading` (drive straight)
- `nav2_behaviors::Wait` (pause for a duration)
- `nav2_behaviors::AssistedTeleop` (collision-aware teleoperation)

**Configuration:** [nav2_bringup/params/nav2_params.yaml:418-451]()

Sources: [nav2_bringup/params/nav2_params.yaml:91-451]()

---

## Perception and Environment Representation

### AMCL (Adaptive Monte Carlo Localization)

The `amcl` node provides probabilistic localization using a particle filter. It estimates the robot's pose in the map frame by matching laser scan observations against a known static map. AMCL publishes the critical `map` → `odom` transform that enables navigation servers to work in the global coordinate frame.

**Key Class:** `nav2_amcl::AmclNode`

**Configuration:** [nav2_bringup/params/nav2_params.yaml:1-42]()

For detailed documentation, see [Localization (AMCL)](#2.1).

### Map Server

The `map_server` node loads static occupancy grid maps from YAML/PGM files and publishes them on the `/map` topic. The global costmap subscribes to this topic to obtain the static environment layer.

**Package:** `nav2_map_server`

**Configuration:** [nav2_bringup/params/nav2_params.yaml:346-349]()

### Costmap 2D

The costmap system provides a unified environmental representation for planners and controllers. Nav2 typically uses two costmap instances:

| Costmap | Frame | Purpose | Typical Size | Update Rate |
|---------|-------|---------|--------------|-------------|
| **Global Costmap** | `map` | Long-range planning | Large, static size | 1 Hz |
| **Local Costmap** | `odom` | Real-time control | Small, rolling window | 5 Hz |

Each costmap is built from multiple layers (static map, sensor observations, inflation) that are combined into a master grid. The layered architecture allows flexible configuration for different robot platforms and environments.

**Key Class:** `nav2_costmap_2d::Costmap2DROS`

**Configuration:** 
- Global: [nav2_bringup/params/nav2_params.yaml:290-342]()
- Local: [nav2_bringup/params/nav2_params.yaml:234-289]()

For detailed documentation on costmap layers and collision checking, see [Environment Representation](#2.2).

Sources: [nav2_bringup/params/nav2_params.yaml:1-349]()

---

## Action and Service Communication Flow

The following diagram illustrates how a typical `NavigateToPose` request flows through the system, showing the sequence of action calls between components.

**Diagram: NavigateToPose Action Flow**

```mermaid
sequenceDiagram
    participant User
    participant BTNavigator as "bt_navigator<br/>(BtNavigator)"
    participant PlannerServer as "planner_server<br/>(PlannerServer)"
    participant SmootherServer as "smoother_server<br/>(SmootherServer)"
    participant ControllerServer as "controller_server<br/>(ControllerServer)"
    participant BehaviorServer as "behavior_server<br/>(BehaviorServer)"
    participant GlobalCostmap as "global_costmap<br/>(Costmap2DROS)"
    participant LocalCostmap as "local_costmap<br/>(Costmap2DROS)"
    
    User->>BTNavigator: NavigateToPose action goal
    
    Note over BTNavigator: Execute BT:<br/>ComputePathToPose node
    BTNavigator->>PlannerServer: ComputePathToPose action
    PlannerServer->>GlobalCostmap: getCostmap()
    GlobalCostmap-->>PlannerServer: costmap data
    PlannerServer->>PlannerServer: planner_plugin->createPlan()
    PlannerServer-->>BTNavigator: path
    
    Note over BTNavigator: Execute BT:<br/>SmoothPath node
    BTNavigator->>SmootherServer: SmoothPath action
    SmootherServer->>SmootherServer: smoother_plugin->smooth()
    SmootherServer-->>BTNavigator: smoothed_path
    
    Note over BTNavigator: Execute BT:<br/>FollowPath node
    BTNavigator->>ControllerServer: FollowPath action
    
    loop Control Loop at 20 Hz
        ControllerServer->>ControllerServer: controller_plugin->computeVelocityCommands()
        ControllerServer->>LocalCostmap: getCostmap()
        LocalCostmap-->>ControllerServer: local costmap
        ControllerServer->>ControllerServer: goal_checker->isGoalReached()
        ControllerServer-->>BTNavigator: feedback
        
        alt Path blocked
            ControllerServer-->>BTNavigator: failure status
            Note over BTNavigator: Execute BT:<br/>Recovery sequence
            BTNavigator->>BehaviorServer: Spin/BackUp action
            BehaviorServer-->>BTNavigator: recovery complete
            BTNavigator->>PlannerServer: ComputePathToPose (replan)
        end
    end
    
    ControllerServer-->>BTNavigator: success
    BTNavigator-->>User: NavigateToPose success
```

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:35-192](), [nav2_behavior_tree/nav2_tree_nodes.xml:96-195]()

---

## Plugin Architecture and Runtime Selection

All navigation algorithms in Nav2 are implemented as plugins that can be loaded at runtime. This enables:

1. **Algorithm selection via parameters**: Choose planners, controllers, and other algorithms without recompiling
2. **Runtime switching**: Behavior tree `*Selector` nodes can switch algorithms mid-mission
3. **Custom algorithm development**: Users can develop proprietary algorithms by implementing plugin interfaces

**Diagram: Plugin Loading and Selection**

```mermaid
graph TB
    subgraph "Server Nodes"
        PlannerServer["planner_server<br/>PlannerServer class"]
        ControllerServer["controller_server<br/>ControllerServer class"]
        SmootherServer["smoother_server<br/>SmootherServer class"]
    end
    
    subgraph "Plugin Interfaces (nav2_core)"
        GlobalPlannerIF["nav2_core::GlobalPlanner<br/>include/nav2_core/global_planner.hpp"]
        ControllerIF["nav2_core::Controller<br/>include/nav2_core/controller.hpp"]
        SmootherIF["nav2_core::Smoother<br/>include/nav2_core/smoother.hpp"]
    end
    
    subgraph "Plugin Implementations"
        NavFnPlanner["NavfnPlanner<br/>nav2_navfn_planner"]
        SmacPlanner["SmacPlannerHybrid<br/>nav2_smac_planner"]
        RPPController["RegulatedPurePursuitController<br/>nav2_regulated_pure_pursuit_controller"]
        MPPIController["MPPIController<br/>nav2_mppi_controller"]
        SimpleSmoother["SimpleSmoother<br/>nav2_smoother"]
    end
    
    subgraph "Configuration"
        ParamFile["nav2_params.yaml<br/>planner_plugins:<br/>  GridBased:<br/>    plugin: nav2_navfn_planner::NavfnPlanner"]
    end
    
    subgraph "BT Selector Nodes"
        PlannerSelector["PlannerSelector BT Node<br/>plugins/action/planner_selector_node.cpp"]
        ControllerSelector["ControllerSelector BT Node<br/>plugins/action/controller_selector_node.cpp"]
    end
    
    ParamFile -->|"loads at configure()"| PlannerServer
    ParamFile -->|"loads at configure()"| ControllerServer
    ParamFile -->|"loads at configure()"| SmootherServer
    
    PlannerServer -->|"pluginlib::ClassLoader"| GlobalPlannerIF
    ControllerServer -->|"pluginlib::ClassLoader"| ControllerIF
    SmootherServer -->|"pluginlib::ClassLoader"| SmootherIF
    
    GlobalPlannerIF -.->|implements| NavFnPlanner
    GlobalPlannerIF -.->|implements| SmacPlanner
    ControllerIF -.->|implements| RPPController
    ControllerIF -.->|implements| MPPIController
    SmootherIF -.->|implements| SimpleSmoother
    
    PlannerSelector -->|"runtime selection"| PlannerServer
    ControllerSelector -->|"runtime selection"| ControllerServer
```

**Plugin Base Interfaces:**
- `nav2_core::GlobalPlanner` ([nav2_core]())
- `nav2_core::Controller` ([nav2_core]())
- `nav2_core::Smoother` ([nav2_core]())
- `nav2_core::Behavior` ([nav2_core]())
- `nav2_core::GoalChecker` ([nav2_core]())
- `nav2_core::ProgressChecker` ([nav2_core]())

**BT Selector Nodes** for runtime switching:
- `PlannerSelector` ([nav2_behavior_tree/plugins/action/planner_selector_node.cpp]())
- `ControllerSelector` ([nav2_behavior_tree/plugins/action/controller_selector_node.cpp]())
- `SmootherSelector` ([nav2_behavior_tree/plugins/action/smoother_selector_node.cpp]())

For plugin development guidelines, see [Plugin Development](#5.5).

Sources: [nav2_behavior_tree/nav2_tree_nodes.xml:249-283](), [nav2_bringup/params/nav2_params.yaml:91-417]()

---

## Lifecycle Management

All core navigation servers are implemented as **ROS 2 Lifecycle Nodes**, which follow a state machine with the following primary states:

1. **Unconfigured** → **Inactive** (configuration)
2. **Inactive** → **Active** (activation)
3. **Active** → **Inactive** (deactivation)
4. **Inactive** → **Unconfigured** (cleanup)

The **Lifecycle Manager** ([nav2_lifecycle_manager]()) orchestrates these transitions across all nodes, ensuring coordinated startup and shutdown. This enables:

- Graceful error recovery without process restarts
- Resource allocation only when nodes are active
- Safe zero-velocity commands during deactivation

**Key Classes:**
- `nav2::LifecycleNode` (base class for all servers)
- `nav2_lifecycle_manager::LifecycleManager`

The `BtNavigator` inherits from `nav2::LifecycleNode` ([nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp:40]()) and implements lifecycle callbacks:
- `on_configure()` ([nav2_bt_navigator/src/bt_navigator.cpp:47-130]())
- `on_activate()` ([nav2_bt_navigator/src/bt_navigator.cpp:132-147]())
- `on_deactivate()` ([nav2_bt_navigator/src/bt_navigator.cpp:149-163]())
- `on_cleanup()` ([nav2_bt_navigator/src/bt_navigator.cpp:165-183]())

For detailed information on lifecycle management, see [Lifecycle Management](#3.2).

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:47-190](), [nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp:40-106]()

---

## Waypoint Following

The **waypoint_follower** node provides sequential navigation through an ordered list of poses. It calls the `NavigateToPose` action for each waypoint and executes task executor plugins at each waypoint (e.g., taking a photo, waiting for user input).

**Key Class:** `nav2_waypoint_follower::WaypointFollower`

**Action:** `FollowWaypoints`

**Plugin Interface:** `nav2_core::WaypointTaskExecutor`

**Configuration:** [nav2_bringup/params/nav2_params.yaml:452-462]()

For detailed documentation, see [Waypoint Following](#2.7).

Sources: [nav2_bringup/params/nav2_params.yaml:452-462]()

---

## Package Organization

The core navigation components are organized into the following key packages:

| Package | Purpose |
|---------|---------|
| `nav2_bt_navigator` | Behavior tree navigator node and navigator plugins |
| `nav2_behavior_tree` | BT node library and BT execution engine |
| `nav2_planner` | Planner server node |
| `nav2_controller` | Controller server node |
| `nav2_smoother` | Smoother server node |
| `nav2_behaviors` | Behavior server node |
| `nav2_waypoint_follower` | Waypoint follower node |
| `nav2_route` | Graph-based route server and route tracker |
| `nav2_collision_monitor` | Collision monitor and collision detector nodes |
| `nav2_velocity_smoother` | Velocity command acceleration limiter |
| `opennav_docking` | Docking server node |
| `nav2_core` | Plugin base interfaces (header-only) |
| `nav2_amcl` | AMCL localization node |
| `nav2_costmap_2d` | Costmap system and layers |
| `nav2_map_server` | Map server and map saver nodes |
| `nav2_lifecycle_manager` | Lifecycle orchestration |
| `nav2_util` | Common utilities and helper classes |
| `nav2_msgs` | Custom message, action, and service definitions |

**Plugin Implementation Packages:**
- `nav2_navfn_planner` (NavFn planner)
- `nav2_smac_planner` (SMAC planners)
- `nav2_theta_star_planner` (Theta* planner)
- `nav2_regulated_pure_pursuit_controller` (RPP controller)
- `nav2_mppi_controller` (MPPI controller)
- `nav2_dwb_controller` (DWB controller family)
- `nav2_graceful_controller` (Graceful controller)
- `nav2_rotation_shim_controller` (Rotation shim)
- `nav2_constrained_smoother` (Constrained smoother)

For complete package structure, see [Package Structure](#1.2).

Sources: [nav2_behavior_tree/CMakeLists.txt:1-369](), [nav2_bringup/params/nav2_params.yaml:1-599]()

---

## Summary

The Nav2 core navigation components provide a modular, plugin-based architecture for autonomous mobile robot navigation. The system is built around:

1. **Server-based decomposition**: Each capability (planning, control, behaviors) is encapsulated in a dedicated server node
2. **Action-based communication**: Servers expose standardized ROS 2 action interfaces for asynchronous task execution
3. **Behavior tree orchestration**: The BT Navigator coordinates servers using flexible, user-configurable behavior trees
4. **Plugin architecture**: All algorithms are dynamically loadable plugins, enabling runtime selection and custom development
5. **Lifecycle management**: Coordinated state transitions ensure robust startup, shutdown, and error recovery

This architecture enables users to compose custom navigation behaviors, swap algorithms without recompilation, and extend the system with proprietary components while leveraging the robust infrastructure provided by Nav2.

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:35-192](), [nav2_bringup/params/nav2_params.yaml:1-599](), [README.md:1-200]()

---

