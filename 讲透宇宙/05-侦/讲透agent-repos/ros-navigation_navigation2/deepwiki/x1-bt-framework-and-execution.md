<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page BT Framework and Execution · fetched 2026-11-19 -->

# BT Framework and Execution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/CMakeLists.txt](nav2_behavior_tree/CMakeLists.txt)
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
- [nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp](nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp)
- [nav2_bt_navigator/src/bt_navigator.cpp](nav2_bt_navigator/src/bt_navigator.cpp)
- [nav2_core/include/nav2_core/behavior_tree_navigator.hpp](nav2_core/include/nav2_core/behavior_tree_navigator.hpp)
- [nav2_msgs/action/ComputePathThroughPoses.action](nav2_msgs/action/ComputePathThroughPoses.action)
- [nav2_msgs/action/FollowWaypoints.action](nav2_msgs/action/FollowWaypoints.action)
- [nav2_ros_common/include/nav2_ros_common/interface_factories.hpp](nav2_ros_common/include/nav2_ros_common/interface_factories.hpp)
- [nav2_system_tests/src/behavior_tree/test_behavior_tree_node.cpp](nav2_system_tests/src/behavior_tree/test_behavior_tree_node.cpp)
- [nav2_system_tests/src/costmap_filters/keepout_params.yaml](nav2_system_tests/src/costmap_filters/keepout_params.yaml)
- [nav2_system_tests/src/costmap_filters/speed_global_params.yaml](nav2_system_tests/src/costmap_filters/speed_global_params.yaml)
- [nav2_system_tests/src/costmap_filters/speed_local_params.yaml](nav2_system_tests/src/costmap_filters/speed_local_params.yaml)
- [nav2_system_tests/src/gps_navigation/nav2_no_map_params.yaml](nav2_system_tests/src/gps_navigation/nav2_no_map_params.yaml)
- [nav2_system_tests/src/system/nav2_system_params.yaml](nav2_system_tests/src/system/nav2_system_params.yaml)

</details>



## Purpose and Scope

This document explains the behavior tree framework and execution model used by Navigation2 to orchestrate navigation tasks. It covers the `BtNavigator` node architecture, the behavior tree execution loop, plugin loading mechanisms, and the base classes used to create custom behavior tree nodes. For specific behavior tree node implementations and their interfaces, see [Behavior Tree Node Catalog](#2.3.2). For creating custom nodes, see [Creating Custom BT Nodes](#2.3.3).

## Overview

Navigation2 uses the [BehaviorTree.CPP](https://github.com/BehaviorTree/BehaviorTree.CPP) library to implement a reactive task execution framework. The `BtNavigator` node loads behavior trees from XML files, manages a plugin-based library of BT nodes, and executes these trees in a continuous tick loop to achieve navigation goals.

The three main code layers involved are:

| Layer | Key Class | File |
|-------|-----------|------|
| Lifecycle node | `BtNavigator` | `nav2_bt_navigator/bt_navigator.cpp` |
| Navigator plugin + action server | `BtActionServer<ActionT>` | `nav2_behavior_tree/bt_action_server.hpp` |
| BT execution engine | `BehaviorTreeEngine` | `nav2_behavior_tree/behavior_tree_engine.cpp` |

**High-Level Architecture**

```mermaid
graph TB
    User["User Interface\n(RViz/Simple Commander)"]
    BTNav["BtNavigator\nnav2_bt_navigator::BtNavigator"]
    NavPlugins["Navigator Plugins\nNavigateToPoseNavigator\nNavigateThroughPosesNavigator"]
    BTActionSrv["BtActionServer<ActionT>\nnav2_behavior_tree"]
    BTEngine["BehaviorTreeEngine\nnav2_behavior_tree"]
    BTSharedLib["BT::SharedLibrary\nBT node plugin loader"]
    
    subgraph "BT Node Plugins (loaded via BT::SharedLibrary)"
        ActionNodes["Action Nodes\nComputePathToPoseAction\nFollowPathAction\nSmoothPathAction"]
        ConditionNodes["Condition Nodes\nGoalReachedCondition\nIsStuckCondition"]
        ControlNodes["Control Nodes\nRecoveryNode\nPipelineSequence"]
    end
    
    subgraph "External ROS 2 Servers"
        PlannerServer["planner_server"]
        ControllerServer["controller_server"]
        BehaviorServer["behavior_server"]
    end
    
    User -->|"NavigateToPose action"| BTNav
    BTNav -->|"pluginlib loads"| NavPlugins
    NavPlugins -->|"owns"| BTActionSrv
    BTActionSrv -->|"executeCallback() calls"| BTEngine
    BTEngine -->|"BT::SharedLibrary loads"| BTSharedLib
    BTSharedLib -->|"registers"| ActionNodes
    BTSharedLib -->|"registers"| ConditionNodes
    BTSharedLib -->|"registers"| ControlNodes
    
    ActionNodes -->|"action/service calls"| PlannerServer
    ActionNodes -->|"action/service calls"| ControllerServer
    ActionNodes -->|"action/service calls"| BehaviorServer
```

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:35-130](), [nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp:36-40](), [nav2_behavior_tree/src/behavior_tree_engine.cpp:32-48]()

## BtNavigator Node Architecture

The `BtNavigator` class is a ROS 2 lifecycle node that manages multiple navigator plugin instances, each responsible for different navigation tasks.

### Component Structure

```mermaid
graph TB
    BTNav["BtNavigator<br/>nav2::LifecycleNode"]
    ClassLoader["pluginlib::ClassLoader<br/>nav2_core::NavigatorBase"]
    Navigators["std::vector<NavigatorBase>"]
    NavToPose["NavigateToPoseNavigator"]
    NavThroughPoses["NavigateThroughPosesNavigator"]
    TF["tf2_ros::Buffer"]
    OdomSmoother["nav2_util::OdomSmoother"]
    PluginMuxer["NavigatorMuxer"]
    
    BTNav -->|"owns"| ClassLoader
    BTNav -->|"owns"| Navigators
    BTNav -->|"owns"| TF
    BTNav -->|"owns"| OdomSmoother
    BTNav -->|"owns"| PluginMuxer
    
    Navigators -->|"contains"| NavToPose
    Navigators -->|"contains"| NavThroughPoses
    
    ClassLoader -->|"loads"| NavToPose
    ClassLoader -->|"loads"| NavThroughPoses
```

Sources: [nav2_bt_navigator/include/nav2_bt_navigator/bt_navigator.hpp:88-106]()

### Lifecycle Configuration

The `BtNavigator` follows the ROS 2 managed node lifecycle pattern. During the `on_configure()` state transition:

| Configuration Step | Description | Code Reference |
|-------------------|-------------|----------------|
| **TF Setup** | Creates `tf2_ros::Buffer` with dedicated thread | [nav2_bt_navigator/src/bt_navigator.cpp:52-57]() |
| **Parameter Loading** | Loads frame IDs, transform tolerance, filter duration | [nav2_bt_navigator/src/bt_navigator.cpp:59-63]() |
| **Plugin Library Names** | Collects built-in and user-defined BT plugin libraries | [nav2_bt_navigator/src/bt_navigator.cpp:66-74]() |
| **Feedback Utils** | Creates `FeedbackUtils` with TF and frame information | [nav2_bt_navigator/src/bt_navigator.cpp:76-80]() |
| **Odometry Smoother** | Initializes velocity estimation smoother | [nav2_bt_navigator/src/bt_navigator.cpp:84]() |
| **Navigator Loading** | Instantiates navigator plugins via pluginlib | [nav2_bt_navigator/src/bt_navigator.cpp:106-127]() |

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:47-130]()

## BtActionServer

`BtActionServer<ActionT, NodeT>` is the templated class that bridges a navigator plugin's action server interface with the `BehaviorTreeEngine`. Each navigator plugin (e.g., `NavigateToPoseNavigator`) owns an instance of this class.

**Responsibilities:**
- Creates and manages the ROS 2 action server for the navigation action
- Loads and caches behavior tree XML files (by filename or BT ID)
- Initializes the shared blackboard
- Drives the BT tick loop via `executeCallback()`
- Collects error codes from the blackboard after execution
- Optionally enables Groot2 monitoring

### Loading Behavior Trees

`loadBehaviorTree()` accepts either a full XML filepath or a string BT ID:

- **Filename (ends in `.xml`)**: The named file is registered first and treated as the main tree. All other XML files in the `bt_search_directories` are then registered, skipping any that conflict with already-registered IDs.
- **ID (no `.xml` suffix)**: All XML files in search directories are registered; the one with the matching `BehaviorTree ID=` attribute is used as the main tree.

The result is cached in `current_bt_file_or_id_`. On subsequent goals, the tree is reused unless `always_reload_bt_xml` is `true`.

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server.hpp:36-312](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp:242-398]()

## Behavior Tree Execution Model

### Execution Loop

When an action goal is received, `BtActionServer::executeCallback()` is invoked. It calls the user-provided `on_goal_received_callback_`, then delegates to `BehaviorTreeEngine::run()`. The `run()` method ticks the tree repeatedly until the tree returns a non-`RUNNING` status or cancellation is requested.

**Execution Flow: BtActionServer::executeCallback()**

```mermaid
sequenceDiagram
    participant Client as "Action Client"
    participant AServer as "SimpleActionServer<ActionT>"
    participant BTActSrv as "BtActionServer::executeCallback()"
    participant BTEngine as "BehaviorTreeEngine::run()"
    participant Tree as "BT::Tree::tickOnce()"
    participant BTNode as "BtActionNode::tick()"
    participant ExtSrv as "External Action Server"
    
    Client->>AServer: "NavigateToPose goal"
    AServer->>BTActSrv: "executeCallback()"
    BTActSrv->>BTActSrv: "on_goal_received_callback_(goal)"
    BTActSrv->>BTEngine: "run(&tree_, on_loop, is_canceling, bt_loop_duration_)"
    
    loop "while RUNNING and not canceled"
        BTEngine->>BTEngine: "cancelRequested() check"
        BTEngine->>Tree: "tickOnce()"
        Tree->>BTNode: "tick()"
        BTNode->>ExtSrv: "async_send_goal() / spin_some()"
        ExtSrv-->>BTNode: "feedback / result"
        BTNode-->>Tree: "RUNNING / SUCCESS / FAILURE"
        Tree-->>BTEngine: "NodeStatus"
        BTEngine->>BTEngine: "on_loop() -> flush topic_logger_"
        BTEngine->>BTEngine: "loopRate.sleep()"
    end
    
    BTEngine-->>BTActSrv: "BtStatus (SUCCEEDED/FAILED/CANCELED)"
    BTActSrv->>BTActSrv: "haltAllActions(tree_)"
    BTActSrv->>BTActSrv: "populateErrorCode(result)"
    BTActSrv->>BTActSrv: "on_completion_callback_(result, rc)"
    BTActSrv->>AServer: "succeeded_current / terminate_current / terminate_all"
    AServer-->>Client: "Result"
```

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp:401-468](), [nav2_behavior_tree/src/behavior_tree_engine.cpp:51-90]()

### BtStatus

After `BehaviorTreeEngine::run()` completes, it returns a `BtStatus` enum value:

| Value | Meaning |
|-------|---------|
| `BtStatus::SUCCEEDED` | Tree root returned `BT::NodeStatus::SUCCESS` |
| `BtStatus::FAILED` | Tree root returned `BT::NodeStatus::FAILURE` or an exception occurred |
| `BtStatus::CANCELED` | `cancelRequested()` returned `true` during the loop |

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/behavior_tree_engine.hpp:37-37](), [nav2_behavior_tree/src/behavior_tree_engine.cpp:62-89]()

### Tick Cycle Timing

The behavior tree tick loop runs at a configurable frequency:

| Parameter | Default | Description |
|-----------|---------|-------------|
| `bt_loop_duration` | 10 ms | Period between tree ticks (`loopTimeout` in `run()`) |
| `default_server_timeout` | 20 ms | Default timeout for action/service calls |
| `default_cancel_timeout` | 50 ms | Timeout when cancelling actions during halt |
| `wait_for_service_timeout` | 1000 ms | Timeout waiting for services to be available |
| `max_timeout_` | 50% of `bt_loop_duration` | Per-node spin limit; prevents blocking the tick loop |

The `max_timeout_` value (computed in `BtActionNode` and `BtServiceNode` constructors) caps how long a single node will block per tick, keeping the overall BT loop responsive.

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:62-70](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp:157-167](), [nav2_bringup/params/nav2_params.yaml:48-52]()

## Plugin System and BT Node Types

### Plugin Loading Architecture

BT node plugins are **not** loaded via pluginlib. They are loaded using `BT::SharedLibrary` inside `BehaviorTreeEngine`'s constructor, which calls `factory_.registerFromPlugin()` for each library name. The navigator plugins themselves (e.g., `NavigateToPoseNavigator`) are loaded via pluginlib.

**BT Node Plugin Loading**

```mermaid
graph LR
    BTNavCfg["BtNavigator::on_configure()"]
    MergedList["plugin_lib_names\n(built-in + user-defined)"]
    BTEng["BehaviorTreeEngine constructor"]
    SharedLib["BT::SharedLibrary\nloader.getOSName(p)"]
    Factory["BT::BehaviorTreeFactory\nfactory_.registerFromPlugin()"]
    
    subgraph "Built-in (BT_BUILTIN_PLUGINS)"
        BuiltIn["nav2::details::BT_BUILTIN_PLUGINS\nsemicolon-separated list"]
    end
    
    subgraph "User Extensions"
        UserDefined["plugin_lib_names parameter"]
    end
    
    subgraph "Plugin Registration Macro"
        Reg1["BT_REGISTER_NODES(factory)\nAction Nodes"]
        Reg2["BT_REGISTER_NODES(factory)\nCondition Nodes"]
        Reg3["BT_REGISTER_NODES(factory)\nControl/Decorator Nodes"]
    end
    
    BTNavCfg -->|"merges"| MergedList
    BuiltIn -->|"appended to"| MergedList
    UserDefined -->|"appended to"| MergedList
    MergedList -->|"passed to"| BTEng
    BTEng -->|"BT::SharedLibrary"| SharedLib
    SharedLib -->|"dlopen + calls"| Reg1
    SharedLib -->|"dlopen + calls"| Reg2
    SharedLib -->|"dlopen + calls"| Reg3
    Reg1 -->|"factory.registerBuilder<>"| Factory
    Reg2 -->|"factory.registerBuilder<>"| Factory
    Reg3 -->|"factory.registerBuilder<>"| Factory
```

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:66-74](), [nav2_behavior_tree/src/behavior_tree_engine.cpp:32-48]()

### Plugin Compilation and Registration

Each BT node plugin is compiled as a separate shared library. The `CMakeLists.txt` defines one `add_library()` target per plugin, for example:

- `nav2_compute_path_to_pose_action_bt_node`
- `nav2_follow_path_action_bt_node`
- `nav2_smooth_path_action_bt_node`
- `nav2_is_stuck_condition_bt_node`
- `nav2_recovery_node_bt_node`

Each plugin's `.cpp` file ends with a `BT_REGISTER_NODES` macro that registers its node builder with the `BT::BehaviorTreeFactory`:

[nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp:102-114]()

The first argument to `factory.registerBuilder<>()` is the string ID used in the behavior tree XML (e.g., `"ComputePathToPose"`). The generated `plugins_list.hpp` stores the full list of built-in library names so that `BtNavigator` can load them all automatically.

Sources: [nav2_behavior_tree/CMakeLists.txt:51-298](), [nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp:102-114]()

## Base Classes for BT Nodes

Navigation2 provides three primary base classes for implementing behavior tree nodes that interface with ROS 2 action servers, service servers, and cancellation operations.

### BtActionNode Template

The `BtActionNode<ActionT>` template class wraps ROS 2 action clients and manages the action lifecycle within a behavior tree context.

**Class Hierarchy**

```mermaid
graph TB
    BTActionBase["BT::ActionNodeBase<br/>(BehaviorTree.CPP)"]
    BtActionNode["BtActionNode<ActionT><br/>nav2_behavior_tree"]
    
    subgraph "Concrete Implementations"
        ComputePath["ComputePathToPoseAction"]
        FollowPath["FollowPathAction"]
        SmoothPath["SmoothPathAction"]
        Spin["SpinAction"]
        BackUp["BackUpAction"]
    end
    
    BTActionBase -->|"inherits"| BtActionNode
    BtActionNode -->|"instantiated as"| ComputePath
    BtActionNode -->|"instantiated as"| FollowPath
    BtActionNode -->|"instantiated as"| SmoothPath
    BtActionNode -->|"instantiated as"| Spin
    BtActionNode -->|"instantiated as"| BackUp
```

**Key Components**

| Component | Type | Purpose |
|-----------|------|---------|
| `action_client_` | `ActionClient<ActionT>::SharedPtr` | ROS 2 action client for server communication |
| `goal_` | `ActionT::Goal` | Current action goal |
| `result_` | `ClientGoalHandle::WrappedResult` | Action result when complete |
| `feedback_` | `shared_ptr<const Feedback>` | Latest action feedback |
| `callback_group_executor_` | `SingleThreadedExecutor` | Dedicated executor for callbacks |
| `future_goal_handle_` | `shared_future<GoalHandle>` | Pending goal acknowledgment |

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:39-501]()

### Action Node Tick Cycle

The `tick()` method implements the main execution logic:

```mermaid
stateDiagram-v2
    [*] --> Inactive
    
    Inactive --> OnTick: First Tick
    OnTick --> SendGoal: should_send_goal == true
    OnTick --> Failure: should_send_goal == false
    
    SendGoal --> WaitAck: Goal Sent
    WaitAck --> Running: Timeout Check
    WaitAck --> CheckResult: Goal Accepted
    WaitAck --> Failure: Timeout/Rejected
    
    CheckResult --> OnWaitResult: Goal Executing
    OnWaitResult --> Running: Result Pending
    OnWaitResult --> UpdateGoal: goal_updated == true
    UpdateGoal --> SendGoal: New Goal
    CheckResult --> ProcessResult: Result Available
    
    ProcessResult --> Success: SUCCEEDED
    ProcessResult --> Aborted: ABORTED
    ProcessResult --> Cancelled: CANCELED
    
    Success --> [*]
    Aborted --> [*]
    Cancelled --> [*]
    Failure --> [*]
    Running --> [*]: Return RUNNING
```

**Tick Method Flow**

1. **First Tick** (status not active):
   - Call `on_tick()` hook for subclass initialization
   - Send goal if `should_send_goal_` is true
   - Set status to RUNNING

2. **Waiting for Acknowledgment**:
   - Check `future_goal_handle_` with timeout
   - Return RUNNING if still waiting within timeout
   - Return FAILURE on timeout

3. **Executing**:
   - Call `on_wait_for_result()` with feedback
   - Handle goal updates if `goal_updated_` flag is set
   - Spin callback group executor
   - Return RUNNING if result not available

4. **Result Processing**:
   - Call `on_success()`, `on_aborted()`, or `on_cancelled()`
   - Return appropriate BT status

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:202-318]()

### Customization Hooks

Subclasses override these virtual methods to implement node-specific behavior:

| Hook Method | When Called | Default Behavior | Return Type |
|-------------|-------------|------------------|-------------|
| `on_tick()` | First tick, before sending goal | None | `void` |
| `on_wait_for_result()` | While waiting for action result | None | `void` |
| `on_success()` | Action succeeded | Return SUCCESS | `BT::NodeStatus` |
| `on_aborted()` | Action aborted | Return FAILURE | `BT::NodeStatus` |
| `on_cancelled()` | Action cancelled | Return SUCCESS | `BT::NodeStatus` |
| `on_timeout()` | Action server timeout | None | `void` |

**Example: ComputePathToPoseAction**

```cpp
void ComputePathToPoseAction::on_tick()
{
  getInput("goal", goal_.goal);
  getInput("planner_id", goal_.planner_id);
  // Handle optional start pose
  goal_.use_start = false;
  if (getInput("use_start", goal_.use_start)) {
    if (goal_.use_start && !getInput("start", goal_.start)) {
      goal_.use_start = false;
      RCLCPP_ERROR(node_->get_logger(), "use_start is set but no start pose provided");
    }
  }
}

BT::NodeStatus ComputePathToPoseAction::on_success()
{
  setOutput("path", result_.result->path);
  setOutput("error_code_id", ActionResult::NONE);
  setOutput("error_msg", "");
  return BT::NodeStatus::SUCCESS;
}
```

Sources: [nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp:31-90](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:142-196]()

### BtServiceNode Template

The `BtServiceNode<ServiceT>` template wraps ROS 2 service clients for synchronous service calls within behavior trees.

**Service Node Execution**

```mermaid
sequenceDiagram
    participant BT as Behavior Tree
    participant SvcNode as BtServiceNode
    participant Client as Service Client
    participant Server as Service Server
    
    BT->>SvcNode: tick()
    SvcNode->>SvcNode: on_tick()<br/>(populate request)
    SvcNode->>Client: async_call(request)
    SvcNode->>SvcNode: sent_time = now()
    
    loop check_future()
        SvcNode->>Client: spin_until_complete(timeout)
        alt Future Complete
            Client->>Server: Request
            Server-->>Client: Response
            Client-->>SvcNode: Response Ready
            SvcNode->>SvcNode: on_completion(response)
            SvcNode-->>BT: SUCCESS/FAILURE
        else Timeout
            SvcNode->>SvcNode: on_wait_for_result()
            alt Within server_timeout
                SvcNode-->>BT: RUNNING
            else Exceeded server_timeout
                SvcNode-->>BT: FAILURE (timeout)
            end
        end
    end
```

**Key Differences from BtActionNode**

| Aspect | BtActionNode | BtServiceNode |
|--------|--------------|---------------|
| **Server Type** | Action Server | Service Server |
| **Asynchronous** | Yes (goal + feedback + result) | Request-response only |
| **Cancellation** | Supports `halt()` cancellation | No cancellation |
| **Feedback** | Provides ongoing feedback | No intermediate feedback |
| **Use Case** | Long-running operations | Quick queries/operations |

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp:40-287]()

### BtCancelActionNode Template

The `BtCancelActionNode<ActionT>` provides a mechanism to cancel running action goals.

**Cancel Operation**

```mermaid
graph LR
    Tick["tick() called"]
    CancelGoals["async_cancel_goals_before<br/>(now - 10ms)"]
    SpinFuture["spin_until_future_complete"]
    Success["Return SUCCESS"]
    Failure["Return FAILURE"]
    
    Tick --> CancelGoals
    CancelGoals --> SpinFuture
    SpinFuture -->|"FutureReturnCode::SUCCESS"| Success
    SpinFuture -->|"Timeout"| Failure
```

The cancel node calls `async_cancel_goals_before()` with a timestamp 10ms in the past to account for clock synchronization issues in distributed systems. This ensures only goals actually submitted before the current moment are cancelled.

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/bt_cancel_action_node.hpp:136-157]()

## Blackboard and Data Flow

The behavior tree blackboard is a shared key-value store for passing data between nodes.

### Blackboard Initialization

When a navigator creates a behavior tree, it initializes the blackboard with essential objects:

| Blackboard Key | Type | Purpose |
|----------------|------|---------|
| `node` | `nav2::LifecycleNode::SharedPtr` | ROS 2 node for creating clients/servers |
| `bt_loop_duration` | `std::chrono::milliseconds` | BT tick loop period |
| `server_timeout` | `std::chrono::milliseconds` | Action/service timeout |
| `wait_for_service_timeout` | `std::chrono::milliseconds` | Service availability timeout |
| `tf` | `tf2_ros::Buffer::SharedPtr` | Transform buffer (via FeedbackUtils) |
| `global_frame` | `std::string` | Global coordinate frame |
| `robot_frame` | `std::string` | Robot base frame |

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:76-80](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:55-66]()

### Port-Based Data Exchange

BT nodes expose typed input and output ports via `providedPorts()`. Ports are declared using `BT::InputPort<T>` and `BT::OutputPort<T>`. At runtime, nodes read inputs with `getInput()` and write outputs with `setOutput()`. The blackboard stores these values so subsequent nodes can read them.

The `providedBasicPorts()` helper in `BtActionNode` automatically adds `server_name` and `server_timeout` to every action node's port list.

**Data Flow Between Common Nodes**

```mermaid
graph LR
    PlannerSel["PlannerSelector\nOUT: selected_planner"]
    ComputePath["ComputePathToPoseAction\nIN: planner_id\nOUT: path, error_code_id"]
    SmootherSel["SmootherSelector\nOUT: selected_smoother"]
    SmoothPath["SmoothPathAction\nIN: smoother_id, unsmoothed_path\nOUT: smoothed_path"]
    FollowPath["FollowPathAction\nIN: path, controller_id\nOUT: error_code_id"]
    
    PlannerSel -->|"selected_planner -> planner_id"| ComputePath
    ComputePath -->|"path -> unsmoothed_path"| SmoothPath
    SmootherSel -->|"selected_smoother -> smoother_id"| SmoothPath
    SmoothPath -->|"smoothed_path -> path"| FollowPath
```

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_to_pose_action.hpp:84-108](), [nav2_behavior_tree/nav2_tree_nodes.xml:96-106](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:120-128]()

### JSON Type Registration

Complex ROS 2 message types must be registered for JSON serialization so the BT framework can store them in the blackboard and display them in Groot2. This is done by calling `BT::RegisterJsonDefinition<T>()` inside `providedPorts()`:

[nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_to_pose_action.hpp:86-90]()

The `BehaviorTreeEngine` also registers common types (`builtin_interfaces::msg::Time`, `std_msgs::msg::Header`) when Groot2 monitoring is enabled.

Sources: [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_to_pose_action.hpp:86-90](), [nav2_behavior_tree/src/behavior_tree_engine.cpp:183-188]()

## Configuration

### BT Navigator Parameters

The `BtNavigator` node is configured via ROS 2 parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `global_frame` | string | `"map"` | Global coordinate frame |
| `robot_base_frame` | string | `"base_link"` | Robot base coordinate frame |
| `odom_topic` | string | `"odom"` | Odometry topic for velocity estimation |
| `transform_tolerance` | double | `0.1` | TF transform tolerance (seconds) |
| `filter_duration` | double | `0.3` | Odometry velocity filter window |
| `bt_loop_duration` | int | `10` | BT tick loop period (milliseconds) |
| `default_server_timeout` | int | `20` | Default action/service timeout (milliseconds) |
| `default_cancel_timeout` | int | `50` | Timeout when cancelling during halt (milliseconds) |
| `wait_for_service_timeout` | int | `1000` | Service availability timeout (milliseconds) |
| `always_reload_bt_xml` | bool | `false` | Reload BT even if the same file/ID is requested |
| `navigators` | string[] | `["navigate_to_pose", "navigate_through_poses"]` | Navigator plugin IDs |
| `plugin_lib_names` | string[] | `[]` | Additional BT node plugin libraries to load |
| `error_code_name_prefixes` | string[] | See params | Blackboard key prefixes for error code collection |
| `bt_search_directories` | string[] | navigator share dir | Directories to scan for BT XML files |

Sources: [nav2_bringup/params/nav2_params.yaml:43-90](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp:157-176]()

### Navigator Plugin Configuration

Each navigator plugin has its own namespace for configuration:

```yaml
bt_navigator:
  ros__parameters:
    navigators: ["navigate_to_pose", "navigate_through_poses"]
    
    navigate_to_pose:
      plugin: "nav2_bt_navigator::NavigateToPoseNavigator"
      enable_groot_monitoring: false
      groot_server_port: 1667
      search_window: 2.0
      
    navigate_through_poses:
      plugin: "nav2_bt_navigator::NavigateThroughPosesNavigator"
      enable_groot_monitoring: false
      groot_server_port: 1669
      search_window: 2.0
```

The `plugin` parameter specifies the fully-qualified class name loaded via pluginlib. Additional parameters like `enable_groot_monitoring` enable runtime debugging with Groot2.

Sources: [nav2_bringup/params/nav2_params.yaml:53-63]()

### XML Tree Definitions

Behavior trees are defined in XML files. The default trees ship with the `nav2_bt_navigator` package:

- `navigate_to_pose_w_replanning_and_recovery.xml`
- `navigate_through_poses_w_replanning_and_recovery.xml`

A custom XML path or BT ID can be specified via the navigator plugin's default parameter, or passed directly in the navigation action goal. The `bt_search_directories` parameter controls which directories are scanned for additional XML files to register as subtrees.

Sources: [nav2_bringup/params/nav2_params.yaml:65-70](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp:242-398]()

### Groot2 Monitoring

When `enable_groot_monitoring: true` is set under a navigator plugin's parameters, `BtActionServer` calls `BehaviorTreeEngine::addGrootMonitoring()` after loading the tree. This creates a `BT::Groot2Publisher` that streams BT state changes over a ZeroMQ socket at `groot_server_port`. The Groot2 desktop app can connect to visualize the live BT execution.

Sources: [nav2_behavior_tree/src/behavior_tree_engine.cpp:178-188](), [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_server_impl.hpp:390-396](), [nav2_bringup/params/nav2_params.yaml:56-58]()

### BT Plugin Libraries

The built-in BT plugins are automatically loaded from the compiled list in `plugins_list.hpp`. Additional libraries can be specified:

```yaml
bt_navigator:
  ros__parameters:
    plugin_lib_names:
      - "my_custom_bt_nodes"
      - "another_custom_plugin"
```

These libraries must export BT node classes via the `BT_REGISTER_NODES` macro and declare them as plugins in a `plugin_description.xml` file.

Sources: [nav2_bt_navigator/src/bt_navigator.cpp:66-74](), [nav2_behavior_tree/CMakeLists.txt:308-310]()

---

