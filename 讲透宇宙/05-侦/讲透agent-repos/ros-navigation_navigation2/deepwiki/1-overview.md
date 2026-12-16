<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · page 1 Overview · fetched 2026-11-19 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [doc/sponsors_july_2025.png](doc/sponsors_july_2025.png)
- [doc/sponsors_oct_2025.png](doc/sponsors_oct_2025.png)
- [doc/sponsors_sept_2025.png](doc/sponsors_sept_2025.png)
- [nav2_amcl/package.xml](nav2_amcl/package.xml)
- [nav2_behavior_tree/package.xml](nav2_behavior_tree/package.xml)
- [nav2_bt_navigator/CMakeLists.txt](nav2_bt_navigator/CMakeLists.txt)
- [nav2_bt_navigator/package.xml](nav2_bt_navigator/package.xml)
- [nav2_costmap_2d/include/nav2_costmap_2d/plugin_container_layer.hpp](nav2_costmap_2d/include/nav2_costmap_2d/plugin_container_layer.hpp)
- [nav2_costmap_2d/package.xml](nav2_costmap_2d/package.xml)
- [nav2_costmap_2d/plugins/plugin_container_layer.cpp](nav2_costmap_2d/plugins/plugin_container_layer.cpp)
- [nav2_dwb_controller/costmap_queue/package.xml](nav2_dwb_controller/costmap_queue/package.xml)
- [nav2_dwb_controller/dwb_core/package.xml](nav2_dwb_controller/dwb_core/package.xml)
- [nav2_dwb_controller/dwb_critics/package.xml](nav2_dwb_controller/dwb_critics/package.xml)
- [nav2_dwb_controller/dwb_msgs/package.xml](nav2_dwb_controller/dwb_msgs/package.xml)
- [nav2_dwb_controller/dwb_plugins/package.xml](nav2_dwb_controller/dwb_plugins/package.xml)
- [nav2_dwb_controller/nav2_dwb_controller/package.xml](nav2_dwb_controller/nav2_dwb_controller/package.xml)
- [nav2_dwb_controller/nav_2d_msgs/package.xml](nav2_dwb_controller/nav_2d_msgs/package.xml)
- [nav2_dwb_controller/nav_2d_utils/package.xml](nav2_dwb_controller/nav_2d_utils/package.xml)
- [nav2_lifecycle_manager/package.xml](nav2_lifecycle_manager/package.xml)
- [nav2_map_server/CMakeLists.txt](nav2_map_server/CMakeLists.txt)
- [nav2_map_server/package.xml](nav2_map_server/package.xml)
- [nav2_voxel_grid/package.xml](nav2_voxel_grid/package.xml)
- [navigation2/package.xml](navigation2/package.xml)
- [tools/update_readme_table.py](tools/update_readme_table.py)

</details>



This page introduces Nav2 (Navigation2): its purpose, the problems it solves, and a map of the major subsystems. It is the entry point for the entire wiki. For runtime wiring details see [System Architecture](#1.1); for a per-package inventory see [Package Structure](#1.2); for build and launch instructions see [Getting Started](#1.3).

---

## What Nav2 Is

Nav2 is the ROS 2 navigation stack — a collection of servers, algorithms, and utilities that give a mobile robot the ability to move from a starting pose to a goal pose in a known (or partially unknown) environment, while avoiding static and dynamic obstacles.

The stack answers the four fundamental questions of autonomous navigation:

| Question | Subsystem | Key package(s) |
|---|---|---|
| *Where am I?* | Localization | `nav2_amcl` |
| *What is around me?* | Environment representation | `nav2_costmap_2d`, `nav2_map_server` |
| *How do I get there?* | Global planning | `nav2_planner`, `nav2_smac_planner`, `nav2_navfn_planner` |
| *How do I drive there?* | Local control | `nav2_controller`, `nav2_mppi_controller`, `nav2_regulated_pure_pursuit_controller`, `nav2_dwb_controller` |

A **Behavior Tree** (`nav2_bt_navigator`) orchestrates these subsystems and decides which recovery action to execute when something goes wrong. The **Lifecycle Manager** (`nav2_lifecycle_manager`) is responsible for bringing all nodes up and down in the correct order.

Sources: [README.md:1-25](), [navigation2/package.xml:1-57]()

---

## Core Subsystem Map

**Nav2 Subsystems and Their Primary Code Entities**

```mermaid
flowchart TD
    subgraph "Lifecycle & Orchestration"
        LM["nav2_lifecycle_manager\nLifecycleManager"]
    end

    subgraph "User Interfaces"
        SC["nav2_simple_commander\nBasicNavigator"]
        RViz["nav2_rviz_plugins\nNav2Panel"]
    end

    subgraph "Navigation Orchestration"
        BT["nav2_bt_navigator\nBtNavigator"]
        BTLib["nav2_behavior_tree\nBehaviorTreeEngine"]
    end

    subgraph "Localization"
        AMCL["nav2_amcl\nAmclNode"]
    end

    subgraph "Environment Representation"
        CM["nav2_costmap_2d\nCostmap2DROS\nLayeredCostmap"]
        MS["nav2_map_server\nMapServer"]
        ColMon["nav2_collision_monitor\nCollisionMonitor"]
    end

    subgraph "Global Planning"
        PS["nav2_planner\nPlannerServer"]
        NavFn["nav2_navfn_planner\nNavfnPlanner"]
        Smac["nav2_smac_planner\nSmacPlannerHybrid\nSmacPlanner2D\nSmacPlannerLattice"]
        Smoother["nav2_smoother\nSmootherServer"]
    end

    subgraph "Local Control"
        CS["nav2_controller\nControllerServer"]
        RPP["nav2_regulated_pure_pursuit_controller\nRegulatedPurePursuitController"]
        MPPI["nav2_mppi_controller\nMPPIController"]
        DWB["nav2_dwb_controller\nDWBLocalPlanner"]
    end

    subgraph "Recovery Behaviors"
        Beh["nav2_behaviors\nSpin\nBackUp\nWait\nDriveOnHeading"]
    end

    subgraph "Waypoint Following"
        WF["nav2_waypoint_follower\nWaypointFollower"]
    end

    subgraph "Docking"
        Dock["opennav_docking\nDockingServer"]
    end

    LM -->|"manages lifecycle"| AMCL
    LM -->|"manages lifecycle"| CM
    LM -->|"manages lifecycle"| PS
    LM -->|"manages lifecycle"| CS
    LM -->|"manages lifecycle"| BT
    LM -->|"manages lifecycle"| Beh

    SC -->|"action clients"| BT
    RViz -->|"action clients"| BT
    BT -->|"uses"| BTLib
    BT -->|"calls action"| PS
    BT -->|"calls action"| CS
    BT -->|"calls action"| Beh
    BT -->|"calls action"| Smoother

    PS -->|"loads plugin"| NavFn
    PS -->|"loads plugin"| Smac
    CS -->|"loads plugin"| RPP
    CS -->|"loads plugin"| MPPI
    CS -->|"loads plugin"| DWB

    AMCL -->|"publishes /tf"| CM
    MS -->|"publishes /map"| CM
```

Sources: [navigation2/package.xml:17-57](), [nav2_bt_navigator/CMakeLists.txt:65-108](), [nav2_bt_navigator/package.xml:1-37]()

---

## Navigation Request Flow

The following diagram shows the data flow for a single `NavigateToPose` request through the stack.

**NavigateToPose Request Data Flow**

```mermaid
sequenceDiagram
    participant User as "Client\n(BasicNavigator / Nav2Panel)"
    participant BT as "BtNavigator\n(nav2_bt_navigator)"
    participant Planner as "PlannerServer\n(nav2_planner)"
    participant Controller as "ControllerServer\n(nav2_controller)"
    participant Costmap as "Costmap2DROS\n(nav2_costmap_2d)"
    participant AMCL as "AmclNode\n(nav2_amcl)"
    participant Robot as "Robot / Simulator"

    User->>BT: "NavigateToPose action goal"
    AMCL-->>Costmap: "/tf (robot pose)"
    BT->>Planner: "ComputePathToPose action"
    Costmap-->>Planner: "costmap data"
    Planner-->>BT: "nav_msgs/Path"
    BT->>Controller: "FollowPath action"
    Costmap-->>Controller: "costmap data"
    Controller-->>Robot: "geometry_msgs/Twist (cmd_vel)"
    Robot-->>AMCL: "sensor_msgs/LaserScan"
    Controller-->>BT: "goal reached / failure"
    BT-->>User: "NavigateToPose result"
```

Sources: [nav2_bt_navigator/package.xml:1-37](), [README.md:1-25]()

---

## Major Subsystems

### Localization

`nav2_amcl` provides the `AmclNode` class, an Adaptive Monte Carlo Localization (particle filter) node. It consumes laser scans and a known map to publish the robot's estimated pose on the `/tf` tree (`map` → `odom`). See [Localization (AMCL)](#2.1).

### Environment Representation

`nav2_costmap_2d` provides `Costmap2DROS` (the ROS 2 lifecycle wrapper) and `LayeredCostmap` (the plugin aggregation model). Cost data flows from sensor topics into stacked layer plugins (static, obstacle, inflation, voxel) and is consumed by planners and controllers. `nav2_map_server` serves occupancy grid maps from disk. See [Environment Representation](#2.2).

### Behavior Tree Navigator

`nav2_bt_navigator` provides `BtNavigator`, which exposes `NavigateToPose` and `NavigateThroughPoses` action servers. It delegates all navigation logic to a configurable XML behavior tree executed by the `BehaviorTreeEngine` from `nav2_behavior_tree`. See [Behavior Tree Navigator](#2.3).

### Global Path Planning

`nav2_planner` provides `PlannerServer`, which exposes a `ComputePathToPose` action server and loads `GlobalPlanner` plugins at startup. Available plugins:
- `NavfnPlanner` (`nav2_navfn_planner`) — Dijkstra / A* potential field
- `SmacPlannerHybrid`, `SmacPlannerLattice`, `SmacPlanner2D` (`nav2_smac_planner`) — kinematically feasible A*

See [Global Path Planning](#2.4).

### Local Path Control

`nav2_controller` provides `ControllerServer`, which exposes a `FollowPath` action server and loads `Controller` plugins at startup. Available plugins:
- `RegulatedPurePursuitController` (`nav2_regulated_pure_pursuit_controller`)
- `MPPIController` (`nav2_mppi_controller`)
- `DWBLocalPlanner` (`nav2_dwb_controller`)
- `GracefulMotionController` (`nav2_graceful_controller`)

See [Local Path Control](#2.5).

### Recovery Behaviors

`nav2_behaviors` hosts `Spin`, `BackUp`, `Wait`, `DriveOnHeading`, and `AssistedTeleop` as individual lifecycle action servers. They are called by the behavior tree when nominal navigation fails. See [Recovery Behaviors](#2.6).

### Waypoint Following

`nav2_waypoint_follower` provides `WaypointFollower`, which accepts a sequence of poses via the `FollowWaypoints` action server and calls `NavigateToPose` for each waypoint in turn. See [Waypoint Following](#2.7).

### Collision Monitor

`nav2_collision_monitor` provides `CollisionMonitor` and `CollisionDetector`, which operate independently of the main navigation pipeline to apply last-resort velocity constraints (STOP, SLOWDOWN, APPROACH, LIMIT) based on sensor data and configurable polygon zones. See [Collision Monitor](#2.2.3).

### Lifecycle Management

`nav2_lifecycle_manager` provides `LifecycleManager`, which sequences configure/activate/deactivate/cleanup transitions for all Nav2 nodes using the ROS 2 managed node protocol, with bond-based health monitoring. See [Lifecycle Management](#3.2).

### User Interfaces

- `nav2_rviz_plugins` — `Nav2Panel` RViz plugin for manual goal setting, waypoint accumulation, and system startup/shutdown. See [RViz Navigation Panel](#4.1).
- `nav2_simple_commander` — `BasicNavigator` Python class providing a blocking API over Nav2 action servers. See [Simple Commander API](#4.2).

Sources: [navigation2/package.xml:17-57](), [nav2_amcl/package.xml:1-51](), [nav2_costmap_2d/package.xml:1-61](), [nav2_bt_navigator/package.xml:1-37](), [nav2_behavior_tree/package.xml:1-42](), [nav2_lifecycle_manager/package.xml:1-36]()

---

## Plugin Architecture

Nav2 uses `pluginlib` throughout. Almost every algorithm is a plugin loaded at runtime, meaning users can swap or add implementations without recompiling the core servers.

| Plugin Interface (header in `nav2_core`) | Plugin Examples |
|---|---|
| `GlobalPlanner` | `NavfnPlanner`, `SmacPlannerHybrid`, `ThetaStarPlanner` |
| `Controller` | `RegulatedPurePursuitController`, `MPPIController`, `DWBLocalPlanner` |
| `CostmapLayer` | `StaticLayer`, `ObstacleLayer`, `InflationLayer`, `VoxelLayer` |
| `NavigatorBase` | `NavigateToPoseNavigator`, `NavigateThroughPosesNavigator` |
| `WaypointTaskExecutor` | `WaitAtWaypoint`, `PhotoAtWaypoint` |
| `Smoother` | `SimpleSmoother`, `ConstrainedSmoother` |

See [Plugin Development](#5.5) for guidance on writing new plugins.

Sources: [navigation2/package.xml:17-57](), [nav2_bt_navigator/package.xml:34-36](), [nav2_dwb_controller/dwb_core/package.xml:37-41]()

---

## Key Design Properties

- **Lifecycle nodes** — every server is a `nav2::LifecycleNode` (wrapping `rclcpp_lifecycle::LifecycleNode`), giving `LifecycleManager` clean control over startup and shutdown ordering.
- **Action servers** — inter-server communication uses `rclcpp_action`, providing preemption, cancellation, and feedback.
- **Behavior Tree orchestration** — navigation logic (replanning, recovery sequencing, multi-goal handling) lives in XML behavior tree files, not in hard-coded C++ state machines.
- **Costmap 2D layers** — environment representation is composable; layers stack and merge through `LayeredCostmap::updateMap()`.
- **Dynamic parameters** — most servers support `rcl_interfaces::srv::SetParameters` for runtime tuning without restart.

Sources: [nav2_lifecycle_manager/package.xml:1-36](), [nav2_bt_navigator/CMakeLists.txt:1-139](), [nav2_costmap_2d/package.xml:1-61]()

---

