<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Planner Server · fetched 2026-11-19 -->

# Planner Server

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_navfn_planner/CMakeLists.txt](nav2_navfn_planner/CMakeLists.txt)
- [nav2_navfn_planner/include/nav2_navfn_planner/navfn_planner.hpp](nav2_navfn_planner/include/nav2_navfn_planner/navfn_planner.hpp)
- [nav2_navfn_planner/package.xml](nav2_navfn_planner/package.xml)
- [nav2_navfn_planner/src/navfn_planner.cpp](nav2_navfn_planner/src/navfn_planner.cpp)
- [nav2_navfn_planner/test/CMakeLists.txt](nav2_navfn_planner/test/CMakeLists.txt)
- [nav2_navfn_planner/test/test_dynamic_parameters.cpp](nav2_navfn_planner/test/test_dynamic_parameters.cpp)
- [nav2_planner/include/nav2_planner/planner_server.hpp](nav2_planner/include/nav2_planner/planner_server.hpp)
- [nav2_planner/src/planner_server.cpp](nav2_planner/src/planner_server.cpp)

</details>



The Planner Server is the global path planning component in Navigation2. It hosts multiple planner algorithm plugins and provides action server interfaces for computing collision-free paths from a start pose to one or more goal poses. The server manages a global costmap, coordinates with the TF system for frame transformations, and handles various planning failure modes through a structured exception system.

For information about specific planner algorithms (NavFn, SMAC, Theta*), see [NavFn Planner](#2.4.2) and [SMAC Planner Family](#2.4.3). For path refinement after planning, see [Path Smoothing](#2.4.4). For local trajectory following, see [Controller Server](#2.5.1).

## Architecture Overview

The Planner Server is implemented as a ROS 2 lifecycle node that manages multiple planner plugins through a plugin architecture. It provides two distinct action server interfaces and maintains its own instance of the global costmap.

```mermaid
graph TB
    subgraph "PlannerServer Class"
        LifecycleNode["nav2::LifecycleNode<br/>(base class)"]
        
        subgraph "Action Servers"
            ActionToPose["action_server_pose_<br/>SimpleActionServer&lt;ComputePathToPose&gt;"]
            ActionThroughPoses["action_server_poses_<br/>SimpleActionServer&lt;ComputePathThroughPoses&gt;"]
        end
        
        subgraph "Costmap Management"
            CostmapROS["costmap_ros_<br/>Costmap2DROS"]
            CostmapThread["costmap_thread_<br/>NodeThread"]
            CostmapPtr["costmap_<br/>Costmap2D*"]
        end
        
        subgraph "Plugin System"
            PluginLoader["gp_loader_<br/>ClassLoader&lt;GlobalPlanner&gt;"]
            PlannerMap["planners_<br/>unordered_map&lt;string, GlobalPlanner::Ptr&gt;"]
        end
        
        subgraph "Services & Publishers"
            PlanPub["plan_publisher_<br/>Publisher&lt;Path&gt;"]
            PathValidService["is_path_valid_service_<br/>IsPathValidService"]
        end
        
        TFBuffer["tf_<br/>shared_ptr&lt;Buffer&gt;"]
        DynParams["dyn_params_handler_<br/>OnSetParametersCallbackHandle"]
    end
    
    LifecycleNode --> ActionToPose
    LifecycleNode --> ActionThroughPoses
    LifecycleNode --> CostmapROS
    CostmapROS --> CostmapPtr
    CostmapROS --> CostmapThread
    LifecycleNode --> PluginLoader
    PluginLoader --> PlannerMap
    LifecycleNode --> PlanPub
    LifecycleNode --> PathValidService
    LifecycleNode --> TFBuffer
    LifecycleNode --> DynParams
```

**Architecture: PlannerServer Class Structure**

The core class structure includes action servers for the two planning interfaces, a dedicated costmap instance running in its own thread, a plugin loader managing multiple planner implementations, and supporting infrastructure for publishing plans and validating paths.

Sources: [nav2_planner/include/nav2_planner/planner_server.hpp:52-255](), [nav2_planner/src/planner_server.cpp:44-72]()

## Lifecycle Management

The Planner Server follows the ROS 2 managed node lifecycle pattern, transitioning through configure, activate, deactivate, cleanup, and shutdown states.

```mermaid
stateDiagram-v2
    [*] --> Unconfigured
    
    Unconfigured --> Configuring: on_configure()
    Configuring --> Inactive: SUCCESS
    Configuring --> Unconfigured: FAILURE
    
    state Inactive {
        [*] --> LoadPlugins
        LoadPlugins --> ConfigureCostmap
        ConfigureCostmap --> CreateActionServers
        CreateActionServers --> [*]
    }
    
    Inactive --> Activating: on_activate()
    Activating --> Active: SUCCESS
    Activating --> Inactive: FAILURE
    
    state Active {
        [*] --> ActivatePublishers
        ActivatePublishers --> ActivateActionServers
        ActivateActionServers --> ActivateCostmap
        ActivateCostmap --> ActivatePlanners
        ActivatePlanners --> CreateBond
        CreateBond --> ProcessingRequests
        ProcessingRequests --> [*]
    }
    
    Active --> Deactivating: on_deactivate()
    Deactivating --> Inactive: SUCCESS
    
    state Deactivating {
        [*] --> DeactivateActionServers
        DeactivateActionServers --> DeactivatePlanners
        DeactivatePlanners --> DeactivateCostmap
        DeactivateCostmap --> DestroyBond
        DestroyBond --> [*]
    }
    
    Inactive --> CleaningUp: on_cleanup()
    CleaningUp --> Unconfigured: SUCCESS
    
    state CleaningUp {
        [*] --> CleanupPlanners
        CleanupPlanners --> CleanupCostmap
        CleanupCostmap --> ResetResources
        ResetResources --> [*]
    }
    
    Active --> ShuttingDown: on_shutdown()
    Inactive --> ShuttingDown: on_shutdown()
    Unconfigured --> ShuttingDown: on_shutdown()
    ShuttingDown --> [*]
```

**Lifecycle State Transitions**

| Lifecycle Method | Key Operations | Class Members Affected |
|-----------------|----------------|----------------------|
| `on_configure()` | Load planner plugins via `gp_loader_`, configure `costmap_ros_`, create action servers, setup publishers | `planners_`, `costmap_ros_`, `action_server_pose_`, `action_server_poses_`, `plan_publisher_` |
| `on_activate()` | Activate costmap, activate planners, activate action servers, create bond connection | All active components plus bond |
| `on_deactivate()` | Deactivate action servers, deactivate planners, deactivate costmap, destroy bond | Reverses activation |
| `on_cleanup()` | Cleanup planners, cleanup costmap, reset action servers and publishers | `planners_`, `costmap_ros_`, `costmap_thread_` |
| `on_shutdown()` | Log shutdown | None |

Sources: [nav2_planner/src/planner_server.cpp:84-268]()

### Configuration Phase

During `on_configure()`, the server performs the following operations in sequence:

1. **Configure Costmap** - Calls `costmap_ros_->configure()` to set up the global costmap [nav2_planner/src/planner_server.cpp:89]()
2. **Launch Costmap Thread** - Creates `costmap_thread_` to run costmap updates asynchronously [nav2_planner/src/planner_server.cpp:93]()
3. **Get TF Buffer** - Retrieves shared TF buffer from costmap [nav2_planner/src/planner_server.cpp:99]()
4. **Load Plugins** - Iterates through `planner_ids_`, loads each plugin type, configures it, and stores in `planners_` map [nav2_planner/src/planner_server.cpp:105-123]()
5. **Create Action Servers** - Instantiates `action_server_pose_` and `action_server_poses_` with callbacks [nav2_planner/src/planner_server.cpp:159-171]()
6. **Setup Publishers** - Creates `plan_publisher_` for visualization [nav2_planner/src/planner_server.cpp:148]()

Sources: [nav2_planner/src/planner_server.cpp:84-174]()

### Activation Phase

The `on_activate()` method coordinates activation across all components:

1. Activate plan publisher [nav2_planner/src/planner_server.cpp:181]()
2. Activate both action servers [nav2_planner/src/planner_server.cpp:182-183]()
3. Activate costmap and verify it reaches active state [nav2_planner/src/planner_server.cpp:184-187]()
4. Activate all planner plugins in the map [nav2_planner/src/planner_server.cpp:189-192]()
5. Initialize path validation service [nav2_planner/src/planner_server.cpp:194]()
6. Register dynamic parameter callback [nav2_planner/src/planner_server.cpp:197-198]()
7. Create bond connection for health monitoring [nav2_planner/src/planner_server.cpp:201]()

Sources: [nav2_planner/src/planner_server.cpp:176-204]()

## Action Interfaces

The Planner Server exposes two action servers for path planning requests, each designed for different use cases.

```mermaid
graph LR
    subgraph "Action Server: compute_path_to_pose"
        GoalToPose["Goal:<br/>- start: PoseStamped<br/>- goal: PoseStamped<br/>- planner_id: string<br/>- use_start: bool"]
        ResultToPose["Result:<br/>- path: Path<br/>- planning_time: Duration<br/>- error_code: uint16<br/>- error_msg: string"]
    end
    
    subgraph "Action Server: compute_path_through_poses"
        GoalThroughPoses["Goal:<br/>- goals: PoseArray<br/>- start: PoseStamped<br/>- planner_id: string<br/>- use_start: bool"]
        ResultThroughPoses["Result:<br/>- path: Path<br/>- planning_time: Duration<br/>- last_reached_index: int32<br/>- error_code: uint16<br/>- error_msg: string"]
    end
    
    BTPlanToPose["BT Node:<br/>ComputePathToPose"]
    BTThroughPoses["BT Node:<br/>ComputePathThroughPoses"]
    
    BTPlanToPose --> GoalToPose
    GoalToPose --> ResultToPose
    BTThroughPoses --> GoalThroughPoses
    GoalThroughPoses --> ResultThroughPoses
```

**Action Server Interfaces**

### ComputePathToPose Action

This action plans a path from a start pose to a single goal pose. If `use_start` is false, the server queries the robot's current pose from the costmap via TF.

**Action Definition:** `nav2_msgs/action/ComputePathToPose`

**Server Name:** `compute_path_to_pose`

**Callback:** `computePlan()` [nav2_planner/src/planner_server.cpp:534-634]()

The callback performs these steps:
1. Check if server is active and not cancelled [nav2_planner/src/planner_server.cpp:549-553]()
2. Wait for costmap to be current [nav2_planner/src/planner_server.cpp:555]()
3. Handle preemption if requested [nav2_planner/src/planner_server.cpp:557]()
4. Get start pose (from goal or robot pose) [nav2_planner/src/planner_server.cpp:560-562]()
5. Transform poses to global frame [nav2_planner/src/planner_server.cpp:565-568]()
6. Call `getPlan()` with selected planner [nav2_planner/src/planner_server.cpp:574]()
7. Validate path is non-empty [nav2_planner/src/planner_server.cpp:576-578]()
8. Publish path for visualization [nav2_planner/src/planner_server.cpp:581]()
9. Check for duration overrun [nav2_planner/src/planner_server.cpp:586-591]()
10. Return success with path and timing [nav2_planner/src/planner_server.cpp:592]()

**Error Codes:**
- `INVALID_PLANNER = 1`
- `START_OCCUPIED = 2`
- `GOAL_OCCUPIED = 3`
- `NO_VALID_PATH = 4`
- `TIMEOUT = 5`
- `START_OUTSIDE_MAP = 6`
- `GOAL_OUTSIDE_MAP = 7`
- `TF_ERROR = 8`
- `UNKNOWN = 9`

Sources: [nav2_planner/src/planner_server.cpp:534-634](), [nav2_planner/include/nav2_planner/planner_server.hpp:113-114]()

### ComputePathThroughPoses Action

This action plans a path through multiple waypoints sequentially, concatenating the segments. It supports partial planning when `allow_partial_planning` is enabled.

**Action Definition:** `nav2_msgs/action/ComputePathThroughPoses`

**Server Name:** `compute_path_through_poses`

**Callback:** `computePlanThroughPoses()` [nav2_planner/src/planner_server.cpp:366-532]()

The callback iterates through waypoints:
1. For each goal in `goal->goals.goals`, plan from previous end to current goal [nav2_planner/src/planner_server.cpp:406-436]()
2. Use last path's end pose as start for next segment [nav2_planner/src/planner_server.cpp:410-414]()
3. Transform poses to global frame [nav2_planner/src/planner_server.cpp:419-421]()
4. Call `getPlan()` for the segment [nav2_planner/src/planner_server.cpp:426]()
5. If planning fails and `partial_plan_allowed_` is false, terminate [nav2_planner/src/planner_server.cpp:428-436]()
6. If planning fails but partial planning allowed, return accumulated path [nav2_planner/src/planner_server.cpp:432-435]()
7. Concatenate segments, skipping duplicate connection points [nav2_planner/src/planner_server.cpp:452-463]()
8. Update `last_reached_index` in result [nav2_planner/src/planner_server.cpp:465-469]()

**Additional Error Code:**
- `NO_VIAPOINTS_GIVEN = 10`

Sources: [nav2_planner/src/planner_server.cpp:366-532](), [nav2_planner/include/nav2_planner/planner_server.hpp:115-116]()

## Plugin System

The Planner Server uses pluginlib to dynamically load and manage multiple planner algorithm implementations at runtime.

```mermaid
graph TB
    subgraph "Plugin Loading Process"
        DeclareParams["1. Declare Parameters<br/>planner_plugins: [id1, id2, ...]<br/>id1.plugin: type1<br/>id2.plugin: type2"]
        GetParams["2. Get Plugin IDs<br/>planner_ids_"]
        CreateLoader["3. Create ClassLoader<br/>gp_loader_('nav2_core', 'GlobalPlanner')"]
        IteratePlugins["4. For each plugin ID:"]
        GetType["5. Get plugin type from param<br/>nav2::get_plugin_type_param()"]
        CreateInstance["6. Create instance<br/>gp_loader_.createUniqueInstance(type)"]
        ConfigurePlugin["7. Configure plugin<br/>planner->configure(node, id, tf, costmap)"]
        StoreInMap["8. Store in planners_ map<br/>planners_[id] = planner"]
    end
    
    subgraph "Plugin Selection at Runtime"
        ActionGoal["Action Goal Received<br/>planner_id: string"]
        CheckMap["Check planners_.find(planner_id)"]
        UseSpecified["Use specified planner"]
        UseDefault["No ID → use only loaded plugin<br/>or return error"]
        CallCreatePlan["Call plugin->createPlan(start, goal, cancel_checker)"]
    end
    
    DeclareParams --> GetParams
    GetParams --> CreateLoader
    CreateLoader --> IteratePlugins
    IteratePlugins --> GetType
    GetType --> CreateInstance
    CreateInstance --> ConfigurePlugin
    ConfigurePlugin --> StoreInMap
    
    ActionGoal --> CheckMap
    CheckMap --> UseSpecified
    CheckMap --> UseDefault
    UseSpecified --> CallCreatePlan
    UseDefault --> CallCreatePlan
```

**Plugin Loading and Selection Mechanism**

### Plugin Configuration

The server declares a `planner_plugins` parameter specifying plugin IDs [nav2_planner/src/planner_server.cpp:56](). For each ID, it expects a `<id>.plugin` parameter with the fully-qualified class name [nav2_planner/src/planner_server.cpp:64]().

**Default Configuration:**
```cpp
default_ids_ = {"GridBased"};
default_types_ = {"nav2_navfn_planner::NavfnPlanner"};
```

Sources: [nav2_planner/src/planner_server.cpp:47-48]()

### Plugin Loading Loop

During configuration, the server loads all specified plugins [nav2_planner/src/planner_server.cpp:105-123]():

```cpp
for (size_t i = 0; i != planner_ids_.size(); i++) {
  planner_types_[i] = nav2::get_plugin_type_param(node, planner_ids_[i]);
  nav2_core::GlobalPlanner::Ptr planner = 
    gp_loader_.createUniqueInstance(planner_types_[i]);
  planner->configure(node, planner_ids_[i], tf_, costmap_ros_);
  planners_.insert({planner_ids_[i], planner});
}
```

The `gp_loader_` is initialized with the base class name and package [nav2_planner/src/planner_server.cpp:46]():
```cpp
gp_loader_("nav2_core", "nav2_core::GlobalPlanner")
```

Sources: [nav2_planner/src/planner_server.cpp:105-123]()

### Runtime Plugin Selection

The `getPlan()` method selects the appropriate planner at runtime [nav2_planner/src/planner_server.cpp:636-667]():

1. If `planner_id` exists in `planners_`, use it directly [nav2_planner/src/planner_server.cpp:648-649]()
2. If `planner_id` is empty and only one planner loaded, use that single planner [nav2_planner/src/planner_server.cpp:651-656]()
3. Otherwise, throw `InvalidPlanner` exception [nav2_planner/src/planner_server.cpp:658-663]()

Sources: [nav2_planner/src/planner_server.cpp:636-667]()

## Path Planning Pipeline

The complete flow from receiving an action request to returning a planned path involves several stages of validation, transformation, and planning.

```mermaid
sequenceDiagram
    participant Client as "Action Client<br/>(BT Navigator)"
    participant Server as "PlannerServer<br/>::computePlan()"
    participant Costmap as "costmap_ros_<br/>Costmap2DROS"
    participant TF as "tf_<br/>TF Buffer"
    participant Plugin as "planners_[id]<br/>GlobalPlanner"
    participant Publisher as "plan_publisher_"

    Client->>Server: ComputePathToPose Goal
    
    Note over Server: Check if server active
    Server->>Server: isServerInactive()
    
    Note over Server: Wait for costmap
    Server->>Costmap: waitUntilCurrent(costmap_update_timeout_)
    Costmap-->>Server: Costmap ready
    
    Note over Server: Get start pose
    alt use_start == false
        Server->>Costmap: getRobotPose(start)
        Costmap->>TF: lookupTransform()
        TF-->>Costmap: Transform
        Costmap-->>Server: Robot pose
    else use_start == true
        Server->>Server: start = goal->start
    end
    
    Note over Server: Transform to global frame
    Server->>Costmap: transformPoseToGlobalFrame(start, start)
    Server->>Costmap: transformPoseToGlobalFrame(goal, goal)
    Costmap->>TF: transform()
    TF-->>Costmap: Transformed poses
    Costmap-->>Server: Poses in global frame
    
    Note over Server: Plan path
    Server->>Server: getPlan(start, goal, planner_id, cancel_checker)
    Server->>Plugin: createPlan(start, goal, cancel_checker)
    Plugin->>Costmap: getCostmap()
    Costmap-->>Plugin: Costmap2D*
    Plugin->>Plugin: Run planning algorithm
    Plugin-->>Server: nav_msgs::Path
    
    Note over Server: Validate path
    Server->>Server: validatePath(goal, path, planner_id)
    
    alt path is empty
        Server-->>Client: NO_VALID_PATH error
    end
    
    Note over Server: Publish for visualization
    Server->>Publisher: publish(path)
    
    Note over Server: Check duration
    Server->>Server: Check cycle_duration vs max_planner_duration_
    
    Note over Server: Return success
    Server-->>Client: Result with path and planning_time
```

**Planning Request Flow for ComputePathToPose**

### Key Pipeline Stages

| Stage | Method | Purpose |
|-------|--------|---------|
| Server Check | `isServerInactive()` | Verify action server is active [nav2_planner/src/planner_server.cpp:271-280]() |
| Costmap Wait | `waitForCostmap()` | Block until costmap is current or timeout [nav2_planner/src/planner_server.cpp:282-291]() |
| Preemption | `getPreemptedGoalIfRequested()` | Check for goal preemption [nav2_planner/src/planner_server.cpp:307-314]() |
| Start Pose | `getStartPose()` | Get start from goal or robot pose [nav2_planner/src/planner_server.cpp:317-328]() |
| Transform | `transformPosesToGlobalFrame()` | Convert to costmap frame [nav2_planner/src/planner_server.cpp:330-341]() |
| Planning | `getPlan()` | Select plugin and plan [nav2_planner/src/planner_server.cpp:636-667]() |
| Validation | `validatePath()` | Check path is non-empty [nav2_planner/src/planner_server.cpp:344-364]() |
| Publishing | `publishPlan()` | Publish to `plan` topic [nav2_planner/src/planner_server.cpp:669-676]() |

Sources: [nav2_planner/src/planner_server.cpp:534-634]()

### Costmap Synchronization

The server ensures the costmap is up-to-date before planning [nav2_planner/src/planner_server.cpp:282-291]():

```cpp
void PlannerServer::waitForCostmap()
{
  if (costmap_update_timeout_ > rclcpp::Duration(0, 0)) {
    try {
      costmap_ros_->waitUntilCurrent(costmap_update_timeout_);
    } catch (const std::runtime_error & ex) {
      throw nav2_core::PlannerTimedOut(ex.what());
    }
  }
}
```

The timeout is configured via the `costmap_update_timeout` parameter (default 1.0 seconds) [nav2_planner/src/planner_server.cpp:58]().

Sources: [nav2_planner/src/planner_server.cpp:282-291]()

### Frame Transformations

All poses are transformed to the global costmap frame before planning [nav2_planner/src/planner_server.cpp:330-341]():

```cpp
bool PlannerServer::transformPosesToGlobalFrame(
  geometry_msgs::msg::PoseStamped & curr_start,
  geometry_msgs::msg::PoseStamped & curr_goal)
{
  if (!costmap_ros_->transformPoseToGlobalFrame(curr_start, curr_start) ||
    !costmap_ros_->transformPoseToGlobalFrame(curr_goal, curr_goal))
  {
    return false;
  }
  return true;
}
```

The costmap's global frame is typically `map`, but can be configured. TF transformations use the shared `tf_` buffer obtained from the costmap [nav2_planner/src/planner_server.cpp:99]().

Sources: [nav2_planner/src/planner_server.cpp:330-341]()

## Error Handling and Recovery

The Planner Server implements a comprehensive exception hierarchy to handle various planning failure modes. Each exception type corresponds to a specific error condition and result code.

```mermaid
graph TB
    subgraph "Exception Hierarchy"
        Base["std::exception"]
        PlannerException["nav2_core::PlannerException"]
        
        InvalidPlanner["nav2_core::InvalidPlanner"]
        StartOccupied["nav2_core::StartOccupied"]
        GoalOccupied["nav2_core::GoalOccupied"]
        NoValidPath["nav2_core::NoValidPathCouldBeFound"]
        PlannerTimedOut["nav2_core::PlannerTimedOut"]
        StartOutsideMap["nav2_core::StartOutsideMapBounds"]
        GoalOutsideMap["nav2_core::GoalOutsideMapBounds"]
        PlannerTFError["nav2_core::PlannerTFError"]
        NoViapoints["nav2_core::NoViapointsGiven"]
        PlannerCancelled["nav2_core::PlannerCancelled"]
        
        Base --> PlannerException
        PlannerException --> InvalidPlanner
        PlannerException --> StartOccupied
        PlannerException --> GoalOccupied
        PlannerException --> NoValidPath
        PlannerException --> PlannerTimedOut
        PlannerException --> StartOutsideMap
        PlannerException --> GoalOutsideMap
        PlannerException --> PlannerTFError
        PlannerException --> NoViapoints
        PlannerException --> PlannerCancelled
    end
    
    subgraph "Error Handling in computePlan()"
        TryCatch["try { ... }"]
        Catch1["catch (InvalidPlanner)<br/>error_code = INVALID_PLANNER"]
        Catch2["catch (StartOccupied)<br/>error_code = START_OCCUPIED"]
        Catch3["catch (GoalOccupied)<br/>error_code = GOAL_OCCUPIED"]
        Catch4["catch (NoValidPathCouldBeFound)<br/>error_code = NO_VALID_PATH"]
        Catch5["catch (PlannerTimedOut)<br/>error_code = TIMEOUT"]
        Catch6["catch (StartOutsideMapBounds)<br/>error_code = START_OUTSIDE_MAP"]
        Catch7["catch (GoalOutsideMapBounds)<br/>error_code = GOAL_OUTSIDE_MAP"]
        Catch8["catch (PlannerTFError)<br/>error_code = TF_ERROR"]
        Catch9["catch (PlannerCancelled)<br/>terminate_all()"]
        Catch10["catch (exception)<br/>error_code = UNKNOWN"]
        
        TryCatch --> Catch1
        TryCatch --> Catch2
        TryCatch --> Catch3
        TryCatch --> Catch4
        TryCatch --> Catch5
        TryCatch --> Catch6
        TryCatch --> Catch7
        TryCatch --> Catch8
        TryCatch --> Catch9
        TryCatch --> Catch10
    end
```

**Exception Types and Error Code Mapping**

### Exception Handling Pattern

Both `computePlan()` and `computePlanThroughPoses()` use try-catch blocks to convert exceptions into result codes [nav2_planner/src/planner_server.cpp:593-633]():

```cpp
try {
  // Planning logic
  action_server_pose_->succeeded_current(result);
} catch (nav2_core::InvalidPlanner & ex) {
  exceptionWarning(start, goal->goal, goal->planner_id, ex, result->error_msg);
  result->error_code = ActionToPoseResult::INVALID_PLANNER;
  action_server_pose_->terminate_current(result);
} catch (nav2_core::PlannerCancelled &) {
  result->error_msg = "Goal was canceled. Canceling planning action.";
  action_server_pose_->terminate_all();
} catch (std::exception & ex) {
  // ... other catches
  result->error_code = ActionToPoseResult::UNKNOWN;
  action_server_pose_->terminate_current(result);
}
```

Sources: [nav2_planner/src/planner_server.cpp:593-633]()

### Error Code Table

| Exception Type | Error Code Constant | Numeric Value | Description |
|---------------|--------------------|--------------:|-------------|
| `InvalidPlanner` | `INVALID_PLANNER` | 1 | Requested planner ID not found in `planners_` map |
| `StartOccupied` | `START_OCCUPIED` | 2 | Start pose is in collision |
| `GoalOccupied` | `GOAL_OCCUPIED` | 3 | Goal pose is in collision |
| `NoValidPathCouldBeFound` | `NO_VALID_PATH` | 4 | Planner algorithm failed to find path |
| `PlannerTimedOut` | `TIMEOUT` | 5 | Costmap wait exceeded `costmap_update_timeout` |
| `StartOutsideMapBounds` | `START_OUTSIDE_MAP` | 6 | Start pose outside costmap boundaries |
| `GoalOutsideMapBounds` | `GOAL_OUTSIDE_MAP` | 7 | Goal pose outside costmap boundaries |
| `PlannerTFError` | `TF_ERROR` | 8 | TF transformation failed |
| `NoViapointsGiven` | `NO_VIAPOINTS_GIVEN` | 10 | Empty goals array in `ComputePathThroughPoses` |
| Generic exception | `UNKNOWN` | 9 | Unhandled exception |

Sources: [nav2_planner/src/planner_server.cpp:487-531](), [nav2_planner/src/planner_server.cpp:593-633]()

### Exception Logging

The `exceptionWarning()` method logs exception details with pose information [nav2_planner/src/planner_server.cpp:715-732]():

```cpp
void PlannerServer::exceptionWarning(
  const geometry_msgs::msg::PoseStamped & start,
  const geometry_msgs::msg::PoseStamped & goal,
  const std::string & planner_id,
  const std::exception & ex,
  std::string & error_msg)
{
  std::stringstream ss;
  ss << std::fixed << std::setprecision(2)
     << planner_id << "plugin failed to plan from ("
     << start.pose.position.x << ", " << start.pose.position.y
     << ") to ("
     << goal.pose.position.x << ", " << goal.pose.position.y << ")"
     << ": \"" << ex.what() << "\"";
  error_msg = ss.str();
  RCLCPP_WARN(get_logger(), "%s", error_msg.c_str());
}
```

Sources: [nav2_planner/src/planner_server.cpp:715-732]()

### Cancellation Handling

Both action callbacks check for cancellation requests [nav2_planner/src/planner_server.cpp:294-304]():

```cpp
template<typename T>
bool PlannerServer::isCancelRequested(
  typename nav2::SimpleActionServer<T>::SharedPtr & action_server)
{
  if (action_server->is_cancel_requested()) {
    RCLCPP_INFO(get_logger(), "Goal was canceled. Canceling planning action.");
    action_server->terminate_all();
    return true;
  }
  return false;
}
```

The cancel checker lambda is passed to the planner plugin's `createPlan()` method, allowing algorithms to check for cancellation during computation [nav2_planner/src/planner_server.cpp:401-403](), [nav2_planner/src/planner_server.cpp:570-572]().

Sources: [nav2_planner/src/planner_server.cpp:294-304]()

## Configuration Parameters

The Planner Server is configured through ROS 2 parameters, supporting both static configuration and dynamic reconfiguration.

### Core Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `planner_plugins` | string_array | `["GridBased"]` | List of planner plugin IDs to load |
| `<plugin_id>.plugin` | string | `"nav2_navfn_planner::NavfnPlanner"` | Fully-qualified class name for each plugin |
| `expected_planner_frequency` | double | 1.0 Hz | Expected planning rate for duration warnings |
| `costmap_update_timeout` | double | 1.0 seconds | Max time to wait for costmap update |
| `allow_partial_planning` | bool | false | Return partial path if some waypoints unreachable |

Sources: [nav2_planner/src/planner_server.cpp:56-59]()

### Dynamic Parameters

The server supports dynamic reconfiguration of select parameters via the `dynamicParametersCallback()` [nav2_planner/src/planner_server.cpp:678-713]():

**Dynamically Reconfigurable:**
- `expected_planner_frequency` - Updates `max_planner_duration_` [nav2_planner/src/planner_server.cpp:691-701]()
- `allow_partial_planning` - Updates `partial_plan_allowed_` [nav2_planner/src/planner_server.cpp:705-708]()

**Parameters with dot notation (plugin-specific) are filtered out** [nav2_planner/src/planner_server.cpp:686-688]():
```cpp
if (param_name.find('.') != std::string::npos) {
  continue;
}
```

Sources: [nav2_planner/src/planner_server.cpp:678-713]()

### Planner Duration Monitoring

The `expected_planner_frequency` parameter enables duration overrun warnings [nav2_planner/src/planner_server.cpp:135-145]():

```cpp
double expected_planner_frequency;
get_parameter("expected_planner_frequency", expected_planner_frequency);
if (expected_planner_frequency > 0) {
  max_planner_duration_ = 1 / expected_planner_frequency;
} else {
  RCLCPP_WARN(get_logger(),
    "The expected planner frequency parameter is %.4f Hz. "
    "The value should to be greater than 0.0 to turn on "
    "duration overrun warning messages", expected_planner_frequency);
  max_planner_duration_ = 0.0;
}
```

If planning takes longer than `max_planner_duration_`, a warning is logged [nav2_planner/src/planner_server.cpp:586-591]():
```cpp
if (max_planner_duration_ && cycle_duration.seconds() > max_planner_duration_) {
  RCLCPP_WARN(get_logger(),
    "Planner loop missed its desired rate of %.4f Hz. "
    "Current loop rate is %.4f Hz",
    1 / max_planner_duration_, 1 / cycle_duration.seconds());
}
```

Sources: [nav2_planner/src/planner_server.cpp:135-145](), [nav2_planner/src/planner_server.cpp:586-591]()

### Partial Planning for Through Poses

When `allow_partial_planning` is true, `computePlanThroughPoses()` returns a partial path if planning to later waypoints fails [nav2_planner/src/planner_server.cpp:427-436]():

```cpp
try {
  curr_path = getPlan(curr_start, curr_goal, goal->planner_id, cancel_checker);
} catch (nav2_core::PlannerException & ex) {
  if (i == 0 || !partial_plan_allowed_) {
    throw;
  }
  exceptionWarning(curr_start, curr_goal, goal->planner_id, ex, result->error_msg);
  RCLCPP_WARN(get_logger(),
    "Planner server failed to compute full path. "
    "Outputting partial path instead.");
  break;
}
```

The result's `last_reached_index` field indicates which waypoint was last successfully planned to [nav2_planner/src/planner_server.cpp:465-469]().

Sources: [nav2_planner/src/planner_server.cpp:427-450]()

## Integration with Navigation Stack

The Planner Server integrates with multiple Nav2 components through well-defined interfaces.

```mermaid
graph TB
    subgraph "Behavior Tree Navigator"
        BTExecutor["BT Executor"]
        ComputePathToPoseNode["ComputePathToPose<br/>BT Action Node"]
        ComputePathThroughPosesNode["ComputePathThroughPoses<br/>BT Action Node"]
        SmoothPathNode["SmoothPath<br/>BT Action Node"]
    end
    
    subgraph "Planner Server"
        PlannerServer["PlannerServer"]
        ActionServerPose["action_server_pose_<br/>compute_path_to_pose"]
        ActionServerPoses["action_server_poses_<br/>compute_path_through_poses"]
        GlobalCostmap["costmap_ros_<br/>Global Costmap"]
        PlannerPlugins["planners_<br/>Plugin Map"]
    end
    
    subgraph "Smoother Server"
        SmootherServer["SmootherServer"]
        SmootherAction["smooth_path action"]
    end
    
    subgraph "Controller Server"
        ControllerServer["ControllerServer"]
        FollowPathAction["follow_path action"]
    end
    
    subgraph "Supporting Systems"
        TFSystem["TF2 System"]
        MapServer["Map Server"]
        Localization["AMCL/Localization"]
    end
    
    BTExecutor --> ComputePathToPoseNode
    BTExecutor --> ComputePathThroughPosesNode
    ComputePathToPoseNode --> ActionServerPose
    ComputePathThroughPosesNode --> ActionServerPoses
    ActionServerPose --> PlannerServer
    ActionServerPoses --> PlannerServer
    PlannerServer --> GlobalCostmap
    PlannerServer --> PlannerPlugins
    
    SmoothPathNode --> SmootherAction
    SmootherAction --> SmootherServer
    
    BTExecutor -.Path.-> FollowPathAction
    FollowPathAction --> ControllerServer
    
    MapServer -.Static Map.-> GlobalCostmap
    Localization -.map->odom TF.-> TFSystem
    TFSystem -.Transforms.-> GlobalCostmap
    TFSystem -.Transforms.-> PlannerServer
```

**Planner Server Integration Points**

### Input Dependencies

1. **Costmap 2D ROS** - Provides global costmap [nav2_planner/src/planner_server.cpp:69-71]()
   - Configured with `global_costmap` namespace
   - Runs in separate thread via `costmap_thread_` [nav2_planner/src/planner_server.cpp:93]()
   - Provides `Costmap2D*` to planner plugins [nav2_planner/src/planner_server.cpp:90]()

2. **TF2 System** - Frame transformations [nav2_planner/src/planner_server.cpp:99]()
   - Shared buffer obtained from costmap: `tf_ = costmap_ros_->getTfBuffer()`
   - Used for pose transformations [nav2_planner/src/planner_server.cpp:330-341]()
   - Passed to planner plugins during configuration [nav2_planner/src/planner_server.cpp:114]()

3. **Map Server** - Static map for costmap (indirect dependency)
   - Map published to costmap's static layer
   - Not directly accessed by planner server

4. **Localization (AMCL)** - Robot pose via TF (indirect)
   - When `use_start` is false, calls `costmap_ros_->getRobotPose()` [nav2_planner/src/planner_server.cpp:323]()
   - Costmap internally uses TF to get `map->base_link` transform

Sources: [nav2_planner/src/planner_server.cpp:69-71](), [nav2_planner/src/planner_server.cpp:99]()

### Output Consumers

1. **Behavior Tree Navigator** - Primary client
   - `ComputePathToPose` BT node calls `compute_path_to_pose` action
   - `ComputePathThroughPoses` BT node calls `compute_path_through_poses` action
   - Result path passed to smoother or controller

2. **Plan Publisher** - Visualization [nav2_planner/src/planner_server.cpp:669-676]()
   - Topic: `plan` (type: `nav_msgs/msg/Path`)
   - Published on every successful planning result
   - Used by RViz for path visualization

3. **IsPathValid Service** - Path validation service [nav2_planner/src/planner_server.cpp:155-156]()
   - Service name: `is_path_valid`
   - Type: `nav2_msgs/srv/IsPathValid`
   - Checks if a given path is valid in current costmap
   - Implemented by `IsPathValidService` helper class

Sources: [nav2_planner/src/planner_server.cpp:155-156](), [nav2_planner/src/planner_server.cpp:669-676]()

### Typical Navigation Flow

1. **BT Navigator** receives `NavigateToPose` goal
2. BT executes `ComputePathToPose` action → calls planner server
3. **Planner Server** returns path
4. Optional: BT executes `SmoothPath` action → calls smoother server
5. BT executes `FollowPath` action → calls controller server with path
6. **Controller Server** tracks path until goal reached

The planner is typically called once at the start of navigation, but may be called again during execution if:
- Controller requests replan via failure
- BT includes periodic replanning logic
- Path becomes invalid (detected via `is_path_valid` service)

Sources: Inferred from system architecture

## Threading Model

The Planner Server uses a multi-threaded architecture to separate costmap updates from action request processing.

```mermaid
graph TB
    subgraph "Main Thread"
        MainExecutor["rclcpp Executor"]
        LifecycleCallbacks["Lifecycle Callbacks<br/>(configure, activate, etc.)"]
        ActionCallbacks["Action Callbacks<br/>(computePlan, computePlanThroughPoses)"]
        DynamicParams["Dynamic Parameter Callback"]
    end
    
    subgraph "Costmap Thread"
        CostmapNode["costmap_thread_<br/>NodeThread"]
        CostmapExecutor["Dedicated Executor"]
        CostmapUpdates["Costmap Update Loop"]
        SensorCallbacks["Sensor Callbacks"]
    end
    
    subgraph "Shared Resources"
        Costmap["costmap_<br/>Costmap2D*"]
        TFBuffer["tf_<br/>TF Buffer"]
        PlannerMap["planners_<br/>Plugin Map"]
    end
    
    MainExecutor --> LifecycleCallbacks
    MainExecutor --> ActionCallbacks
    MainExecutor --> DynamicParams
    
    CostmapNode --> CostmapExecutor
    CostmapExecutor --> CostmapUpdates
    CostmapExecutor --> SensorCallbacks
    
    ActionCallbacks -.Read.-> Costmap
    CostmapUpdates -.Write.-> Costmap
    
    ActionCallbacks -.Read.-> TFBuffer
    CostmapUpdates -.Read/Write.-> TFBuffer
    
    ActionCallbacks -.Read.-> PlannerMap
    LifecycleCallbacks -.Write.-> PlannerMap
```

**Threading Architecture**

### Main Thread

The main thread runs the planner server's executor, processing:
- Action server requests [nav2_planner/src/planner_server.cpp:159-171]()
- Dynamic parameter updates [nav2_planner/src/planner_server.cpp:678-713]()
- Lifecycle state transitions [nav2_planner/src/planner_server.cpp:84-268]()

All planning computations execute on this thread, including plugin calls.

### Costmap Thread

The costmap runs in a dedicated thread created during configuration [nav2_planner/src/planner_server.cpp:93]():

```cpp
costmap_thread_ = std::make_unique<nav2::NodeThread>(costmap_ros_);
```

This thread continuously:
- Updates costmap layers from sensor data
- Processes costmap subscribers
- Maintains rolling window (if configured)
- Updates TF transformations

The separation ensures sensor processing doesn't block planning requests.

Sources: [nav2_planner/src/planner_server.cpp:93]()

### Synchronization

The `waitForCostmap()` method synchronizes between threads [nav2_planner/src/planner_server.cpp:282-291]():

```cpp
void PlannerServer::waitForCostmap()
{
  if (costmap_update_timeout_ > rclcpp::Duration(0, 0)) {
    try {
      costmap_ros_->waitUntilCurrent(costmap_update_timeout_);
    } catch (const std::runtime_error & ex) {
      throw nav2_core::PlannerTimedOut(ex.what());
    }
  }
}
```

This blocks the planning thread until:
- Costmap timestamp is current (recent sensor data)
- Timeout expires (throws exception)
- Costmap becomes available after a clear

The `Costmap2D*` pointer is read-only during planning, so no additional locking is required for the costmap data itself.

Sources: [nav2_planner/src/planner_server.cpp:282-291]()

### Dynamic Parameters Thread Safety

The dynamic parameter callback uses a mutex to prevent concurrent modifications during planning [nav2_planner/src/planner_server.cpp:537](), [nav2_planner/src/planner_server.cpp:681]():

```cpp
// In computePlan()
std::lock_guard<std::mutex> lock(dynamic_params_lock_);

// In dynamicParametersCallback()  
std::lock_guard<std::mutex> lock(dynamic_params_lock_);
```

This protects `max_planner_duration_` and `partial_plan_allowed_` from race conditions.

Sources: [nav2_planner/src/planner_server.cpp:537](), [nav2_planner/src/planner_server.cpp:681]()

---

