<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · page 3 Configuration and Lifecycle · fetched 2026-11-19 -->

# Configuration and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager.hpp](nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager.hpp)
- [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager_client.hpp](nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager_client.hpp)
- [nav2_lifecycle_manager/src/lifecycle_manager.cpp](nav2_lifecycle_manager/src/lifecycle_manager.cpp)
- [nav2_lifecycle_manager/src/lifecycle_manager_client.cpp](nav2_lifecycle_manager/src/lifecycle_manager_client.cpp)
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
- [nav2_system_tests/src/updown/CMakeLists.txt](nav2_system_tests/src/updown/CMakeLists.txt)
- [nav2_system_tests/src/updown/test_updown.cpp](nav2_system_tests/src/updown/test_updown.cpp)
- [nav2_system_tests/src/updown/test_updown_launch.py](nav2_system_tests/src/updown/test_updown_launch.py)
- [nav2_system_tests/src/updown/updownresults.py](nav2_system_tests/src/updown/updownresults.py)
- [nav2_util/test/test_execution_timer.cpp](nav2_util/test/test_execution_timer.cpp)

</details>



## Purpose and Scope

This document introduces the configuration and lifecycle management systems in Navigation2. The Nav2 stack requires careful orchestration of multiple nodes, each with their own configuration parameters and lifecycle states. This overview covers three interconnected systems:

- **Parameter System**: How Nav2 nodes declare, access, and dynamically reconfigure parameters
- **Lifecycle Management**: How the ROS 2 managed node lifecycle controls initialization, activation, and shutdown of Nav2 components
- **Launch Configuration**: How launch files and parameter files are structured to bring up the entire Nav2 stack

This page provides a high-level introduction to these systems and how they work together. For detailed information:
- See [Parameter System](#3.1) for parameter declaration, dynamic reconfiguration, and parameter handlers
- See [Lifecycle Management](#3.2) for ROS 2 lifecycle nodes, Lifecycle Manager, bond monitoring, and state transitions
- See [Launch Configuration](#3.3) for launch file structure, parameter files, and multi-robot configurations

---

## System Overview

The configuration and lifecycle systems work together to provide deterministic and manageable robot navigation:

```mermaid
graph TB
    subgraph "User Control Layer"
        LaunchFiles["Launch Files<br/>nav2_bringup"]
        ParamFiles["Parameter Files<br/>*.yaml"]
        RVizPanel["RViz Nav2 Panel"]
        CLI["Command Line<br/>ros2 lifecycle/param"]
    end
    
    subgraph "Configuration Management"
        ParamServer["Parameter Server<br/>(rclcpp)"]
        ParamHandlers["Dynamic Reconfigure<br/>Callbacks"]
    end
    
    subgraph "Lifecycle Orchestration"
        LifecycleManager["LifecycleManager<br/>lifecycle_manager"]
        BondMonitor["Bond Monitoring<br/>Health Checks"]
    end
    
    subgraph "Nav2 Managed Nodes"
        PlannerServer["planner_server<br/>(Lifecycle Node)"]
        ControllerServer["controller_server<br/>(Lifecycle Node)"]
        BehaviorServer["behavior_server<br/>(Lifecycle Node)"]
        AMCL["amcl<br/>(Lifecycle Node)"]
    end
    
    LaunchFiles -->|"spawn nodes"| PlannerServer
    LaunchFiles -->|"spawn nodes"| ControllerServer
    LaunchFiles -->|"spawn nodes"| LifecycleManager
    
    ParamFiles -->|"initial config"| ParamServer
    CLI -->|"set parameters"| ParamServer
    
    ParamServer -->|"provide params"| PlannerServer
    ParamServer -->|"provide params"| ControllerServer
    ParamServer -->|"provide params"| BehaviorServer
    
    ParamHandlers -.->|"notify changes"| PlannerServer
    ParamHandlers -.->|"notify changes"| ControllerServer
    
    RVizPanel -->|"startup/shutdown"| LifecycleManager
    CLI -->|"configure/activate"| LifecycleManager
    
    LifecycleManager -->|"state transitions"| PlannerServer
    LifecycleManager -->|"state transitions"| ControllerServer
    LifecycleManager -->|"state transitions"| BehaviorServer
    LifecycleManager -->|"state transitions"| AMCL
    
    BondMonitor -.->|"heartbeat"| PlannerServer
    BondMonitor -.->|"heartbeat"| ControllerServer
    BondMonitor -.->|"heartbeat"| AMCL
```

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:35-107](), [nav2_rviz_plugins/src/nav2_panel.cpp:480-525](), [nav2_ros_common/include/nav2_ros_common/lifecycle_node.hpp:58-79]()

The three systems interact as follows:

1. **Launch Phase**: Launch files spawn nodes and load initial parameter values from YAML files
2. **Configuration Phase**: Nodes declare parameters and load them from the parameter server; the Lifecycle Manager transitions nodes through configuration
3. **Runtime Phase**: Parameters can be dynamically reconfigured; the Lifecycle Manager monitors node health via bonds
4. **Shutdown Phase**: The Lifecycle Manager coordinates graceful shutdown of all nodes

---

## ROS 2 Lifecycle Management Overview

Navigation2 uses the ROS 2 managed node lifecycle to provide deterministic initialization and shutdown. The lifecycle system defines four primary states and transitions between them:

```mermaid
stateDiagram-v2
    [*] --> UNCONFIGURED
    
    UNCONFIGURED --> INACTIVE: "configure()<br/>Load params, allocate resources"
    INACTIVE --> ACTIVE: "activate()<br/>Start processing"
    ACTIVE --> INACTIVE: "deactivate()<br/>Stop processing"
    INACTIVE --> UNCONFIGURED: "cleanup()<br/>Release resources"
    
    UNCONFIGURED --> FINALIZED: "shutdown()"
    INACTIVE --> FINALIZED: "shutdown()"
    ACTIVE --> FINALIZED: "shutdown()"
    
    FINALIZED --> [*]
    
    note right of INACTIVE
        Resources allocated but
        not actively processing data
    end note
    
    note right of ACTIVE
        Fully operational and
        processing sensor data
    end note
```

**Sources:** [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager.hpp:47-54]()

The separation between `configure` and `activate` allows:
- **Configuration phase**: Load parameters, allocate memory, create publishers/subscribers, but don't start threads or enable callbacks
- **Activation phase**: Start threads, enable callbacks, begin processing

This enables runtime reconfiguration without restarting processes and provides clean shutdown sequences.

---

## Lifecycle Manager Architecture

The Lifecycle Manager (`nav2_lifecycle_manager::LifecycleManager`) is a central coordinator node that manages the lifecycle state of multiple Nav2 server nodes.

### Component Diagram

```mermaid
graph TB
    subgraph "User Control"
        RVizPanel["Nav2Panel<br/>(RViz Plugin)"]
        CLI["Command Line Tools"]
        UserCode["User Application<br/>(Python/C++)"]
    end
    
    subgraph "Lifecycle Management"
        LM["LifecycleManager<br/>nav2_lifecycle_manager"]
        LMClient["LifecycleManagerClient<br/>nav2_lifecycle_manager"]
    end
    
    subgraph "Managed Nodes"
        PS["planner_server"]
        CS["controller_server"]
        BS["behavior_server"]
        SS["smoother_server"]
        AMCL["amcl"]
        MS["map_server"]
        WF["waypoint_follower"]
    end
    
    subgraph "Services & Topics"
        ManageSrv["~/manage_nodes<br/>(service)"]
        IsActiveSrv["~/is_active<br/>(service)"]
        IsActiveTopic["~/managed_nodes_activated<br/>(topic)"]
    end
    
    subgraph "Bond Monitoring"
        Bond1["Bond: planner_server"]
        Bond2["Bond: controller_server"]
        Bond3["Bond: amcl"]
    end
    
    RVizPanel --> LMClient
    CLI --> LMClient
    UserCode --> LMClient
    
    LMClient --> ManageSrv
    LMClient --> IsActiveSrv
    
    ManageSrv --> LM
    IsActiveSrv --> LM
    LM --> IsActiveTopic
    
    LM -->|"LifecycleServiceClient"| PS
    LM -->|"LifecycleServiceClient"| CS
    LM -->|"LifecycleServiceClient"| BS
    LM -->|"LifecycleServiceClient"| SS
    LM -->|"LifecycleServiceClient"| AMCL
    LM -->|"LifecycleServiceClient"| MS
    LM -->|"LifecycleServiceClient"| WF
    
    LM -.->|"monitors"| Bond1
    LM -.->|"monitors"| Bond2
    LM -.->|"monitors"| Bond3
    PS -.->|"heartbeat"| Bond1
    CS -.->|"heartbeat"| Bond2
    AMCL -.->|"heartbeat"| Bond3
```

**Sources:** [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager.hpp:62-294](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:35-107]()

### Key Components

**LifecycleManager** is the central node responsible for:
- Creating service clients to each managed node's lifecycle services
- Coordinating state transitions across multiple nodes
- Monitoring health via bond connections
- Publishing system status
- Handling failures and recovery

**LifecycleServiceClient** (from `nav2_util`) provides the low-level interface to individual lifecycle nodes' services (`~/change_state` and `~/get_state`).

**LifecycleManagerClient** provides a high-level API for external applications to control the lifecycle manager via service calls.

---

## Managed Node Configuration

The Lifecycle Manager is configured with a list of nodes to manage via the `node_names` parameter. The order matters: nodes are brought up in forward order (configure then activate) and shut down in reverse order (deactivate then cleanup).

**Configuration Parameters:**

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `node_names` | string_array | (required) | List of lifecycle node names to manage |
| `autostart` | bool | `false` | Automatically start nodes on launch |
| `bond_timeout` | double | `4.0` | Timeout in seconds for bond heartbeat detection |
| `service_timeout` | double | `5.0` | Timeout for service calls to managed nodes |
| `bond_respawn_max_duration` | double | `10.0` | Maximum time to wait for respawned nodes |
| `attempt_respawn_reconnection` | bool | `true` | Try to reconnect to respawned nodes after crash |

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:42-68]()

Example configuration:
```yaml
lifecycle_manager_navigation:
  ros__parameters:
    node_names: ['planner_server', 'controller_server', 'smoother_server', 
                 'behavior_server', 'waypoint_follower']
    autostart: true
    bond_timeout: 4.0
```

---

## State Transition Operations

### Startup Sequence

The `startup()` operation brings all managed nodes from UNCONFIGURED to ACTIVE:

```mermaid
sequenceDiagram
    participant Client as LifecycleManagerClient
    participant LM as LifecycleManager
    participant Node1 as planner_server
    participant Node2 as controller_server
    participant Node3 as behavior_server
    
    Client->>LM: startup()
    
    Note over LM: For each node in order
    
    LM->>Node1: configure()
    Node1-->>LM: SUCCESS
    LM->>Node1: activate()
    Node1-->>LM: SUCCESS
    LM->>Node1: Create bond connection
    Node1-->>LM: Bond formed
    
    LM->>Node2: configure()
    Node2-->>LM: SUCCESS
    LM->>Node2: activate()
    Node2-->>LM: SUCCESS
    LM->>Node2: Create bond connection
    Node2-->>LM: Bond formed
    
    LM->>Node3: configure()
    Node3-->>LM: SUCCESS
    LM->>Node3: activate()
    Node3-->>LM: SUCCESS
    LM->>Node3: Create bond connection
    Node3-->>LM: Bond formed
    
    LM->>LM: setState(ACTIVE)
    LM->>LM: createBondTimer()
    LM-->>Client: true
```

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:372-386](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:303-322]()

The `startup()` method:
1. Calls `configure()` on each node in forward order
2. Calls `activate()` on each node in forward order
3. Creates bond connections to each node
4. Sets system state to ACTIVE
5. Starts bond monitoring timer

If any transition fails, the system state is set to UNKNOWN and startup aborts.

### Shutdown Sequence

The `shutdown()` operation brings all managed nodes to FINALIZED:

```mermaid
sequenceDiagram
    participant Client as LifecycleManagerClient
    participant LM as LifecycleManager
    participant Node1 as behavior_server
    participant Node2 as controller_server
    participant Node3 as planner_server
    
    Client->>LM: shutdown()
    LM->>LM: destroyBondTimer()
    
    Note over LM: For each node in reverse order
    
    LM->>Node1: deactivate()
    Node1-->>LM: SUCCESS
    LM->>Node1: cleanup()
    Node1-->>LM: SUCCESS
    LM->>Node1: shutdown()
    Node1-->>LM: SUCCESS
    
    LM->>Node2: deactivate()
    Node2-->>LM: SUCCESS
    LM->>Node2: cleanup()
    Node2-->>LM: SUCCESS
    LM->>Node2: shutdown()
    Node2-->>LM: SUCCESS
    
    LM->>Node3: deactivate()
    Node3-->>LM: SUCCESS
    LM->>Node3: cleanup()
    Node3-->>LM: SUCCESS
    LM->>Node3: shutdown()
    Node3-->>LM: SUCCESS
    
    LM->>LM: setState(FINALIZED)
    LM->>LM: destroyServiceClients()
    LM-->>Client: true
```

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:417-427](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:362-369]()

### Pause and Resume

Pause/resume operations allow temporarily deactivating the system without releasing resources:

**Pause:** ACTIVE → INACTIVE
- Calls `deactivate()` on all nodes in reverse order
- Stops bond monitoring
- Resources remain allocated

**Resume:** INACTIVE → ACTIVE
- Calls `activate()` on all nodes in forward order
- Re-establishes bond connections
- Restarts bond monitoring

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:452-466](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:469-482]()

### Reset

The `reset()` operation brings nodes from ACTIVE back to UNCONFIGURED without finalizing them:

**Reset:** ACTIVE → UNCONFIGURED
- Deactivate all nodes (reverse order)
- Cleanup all nodes (reverse order)
- System ready for reconfiguration

A `hard_reset` parameter allows continuing even if individual transitions fail.

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:430-449]()

### Transition State Mapping

The Lifecycle Manager maintains a mapping of transitions to expected resulting states:

```cpp
transition_state_map_[Transition::TRANSITION_CONFIGURE] = State::PRIMARY_STATE_INACTIVE;
transition_state_map_[Transition::TRANSITION_CLEANUP] = State::PRIMARY_STATE_UNCONFIGURED;
transition_state_map_[Transition::TRANSITION_ACTIVATE] = State::PRIMARY_STATE_ACTIVE;
transition_state_map_[Transition::TRANSITION_DEACTIVATE] = State::PRIMARY_STATE_INACTIVE;
transition_state_map_[Transition::TRANSITION_UNCONFIGURED_SHUTDOWN] = State::PRIMARY_STATE_FINALIZED;
```

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:71-84]()

---

## Bond Connection Monitoring

Bond connections provide heartbeat-based health monitoring between the Lifecycle Manager and each managed node. If a node crashes or becomes unresponsive, the bond breaks and the system can detect the failure.

### Bond Architecture

```mermaid
graph TB
    subgraph "Lifecycle Manager"
        LM["LifecycleManager"]
        BondTimer["bond_timer_<br/>(200ms interval)"]
        BondMap["bond_map_<br/>(node_name -> Bond)"]
        RespawnTimer["bond_respawn_timer_<br/>(1s interval)"]
    end
    
    subgraph "Managed Nodes"
        Node1["planner_server<br/>(Bond client)"]
        Node2["controller_server<br/>(Bond client)"]
        Node3["amcl<br/>(Bond client)"]
    end
    
    BondTimer -->|"checkBondConnections()"| BondMap
    BondMap -.->|"isBroken()?"| Node1
    BondMap -.->|"isBroken()?"| Node2
    BondMap -.->|"isBroken()?"| Node3
    
    Node1 -.->|"heartbeat (100ms)"| BondMap
    Node2 -.->|"heartbeat (100ms)"| BondMap
    Node3 -.->|"heartbeat (100ms)"| BondMap
    
    BondMap -->|"Bond broken!"| LM
    LM -->|"reset(hard=true)"| Node1
    LM -->|"reset(hard=true)"| Node2
    LM -->|"reset(hard=true)"| Node3
    
    LM -->|"Start if respawn enabled"| RespawnTimer
    RespawnTimer -->|"checkBondRespawnConnection()"| Node1
    RespawnTimer -->|"Check alive via get_state()"| Node2
    RespawnTimer -->|"If all alive: startup()"| Node3
```

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:485-496](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:538-575](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:273-300]()

### Bond Failure Handling

When a bond breaks (node doesn't send heartbeat within `bond_timeout`):

1. **Immediate shutdown**: All managed nodes are hard-reset (deactivated and cleaned up)
2. **Respawn monitoring** (if `attempt_respawn_reconnection` is true):
   - A respawn timer starts checking if the crashed node comes back online
   - Every second, checks if all nodes respond to `get_state()` service calls
   - If all nodes are alive again, automatically calls `startup()` to restore the system
   - If nodes don't recover within `bond_respawn_max_duration`, gives up

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:549-575](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:578-621]()

### Bond Configuration

Bonds are created during the `activate()` transition:

```cpp
bool createBondConnection(const std::string & node_name)
{
  if (bond_map_.find(node_name) == bond_map_.end() && bond_timeout_.count() > 0.0) {
    bond_map_[node_name] = std::make_shared<bond::Bond>("bond", node_name, shared_from_this());
    bond_map_[node_name]->setHeartbeatTimeout(timeout_s);
    bond_map_[node_name]->setHeartbeatPeriod(0.10);  // 100ms period
    bond_map_[node_name]->start();
    // Wait for bond to form
  }
}
```

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:273-300]()

Setting `bond_timeout` to 0 disables bond monitoring.

---

## Lifecycle Manager Client API

The `LifecycleManagerClient` provides a programmatic interface for controlling the lifecycle manager. It is used by the RViz panel, test scripts, and user applications.

### Client Interface Methods

```mermaid
classDiagram
    class LifecycleManagerClient {
        +LifecycleManagerClient(name, parent_node)
        +startup(timeout) bool
        +shutdown(timeout) bool
        +pause(timeout) bool
        +resume(timeout) bool
        +reset(timeout) bool
        +configure(timeout) bool
        +cleanup(timeout) bool
        +is_active(timeout) SystemStatus
    }
    
    class SystemStatus {
        <<enumeration>>
        ACTIVE
        INACTIVE
        TIMEOUT
    }
    
    LifecycleManagerClient --> SystemStatus
```

**Sources:** [nav2_lifecycle_manager/include/nav2_lifecycle_manager/lifecycle_manager_client.hpp:44-133]()

### Method Descriptions

| Method | Description | Returns |
|--------|-------------|---------|
| `startup()` | Configure and activate all managed nodes | `true` on success |
| `shutdown()` | Deactivate, cleanup, and finalize all nodes | `true` on success |
| `pause()` | Deactivate all nodes (keep configured) | `true` on success |
| `resume()` | Activate all nodes from inactive state | `true` on success |
| `reset()` | Deactivate and cleanup all nodes | `true` on success |
| `configure()` | Configure all nodes only | `true` on success |
| `cleanup()` | Cleanup all nodes only | `true` on success |
| `is_active()` | Query if system is active | `ACTIVE`, `INACTIVE`, or `TIMEOUT` |

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager_client.cpp:28-99]()

### Usage Example

```cpp
// Create client
auto node = std::make_shared<rclcpp::Node>("my_controller");
nav2_lifecycle_manager::LifecycleManagerClient client("lifecycle_manager_navigation", node);

// Bring up the system
if (client.startup()) {
  RCLCPP_INFO(node->get_logger(), "Navigation system started");
}

// Check if active
if (client.is_active() == nav2_lifecycle_manager::SystemStatus::ACTIVE) {
  // System ready for navigation
}

// Shut down when done
client.shutdown();
```

**Sources:** [nav2_system_tests/src/updown/test_updown.cpp:26-77]()

---

## Service Interface

The Lifecycle Manager exposes two services for external control:

### ManageLifecycleNodes Service

**Service Name:** `<lifecycle_manager_name>/manage_nodes`  
**Type:** `nav2_msgs/srv/ManageLifecycleNodes`

Request commands:
- `STARTUP` = 0
- `CONFIGURE` = 1
- `CLEANUP` = 2
- `RESET` = 3
- `SHUTDOWN` = 4
- `PAUSE` = 5
- `RESUME` = 6

Response: `success` (bool)

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:116-144](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:219-236]()

### IsActive Service

**Service Name:** `<lifecycle_manager_name>/is_active`  
**Type:** `std_srvs/srv/Trigger`

Returns `success=true` if the managed nodes are in ACTIVE state, `false` otherwise.

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:170-176](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:231-236]()

### Status Topic

**Topic Name:** `<lifecycle_manager_name>/managed_nodes_activated`  
**Type:** `std_msgs/msg/Bool`  
**QoS:** Latched

Published whenever the system state changes. `data=true` when nodes are ACTIVE, `false` otherwise.

**Sources:** [nav2_lifecycle_manager/src/lifecycle_manager.cpp:160-167](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:239-251]()

---

## RViz Integration

The Nav2Panel in RViz provides a graphical interface for lifecycle control.

### Panel State Machine

The RViz panel implements its own state machine that mirrors and controls the lifecycle manager:

```mermaid
stateDiagram-v2
    [*] --> pre_initial
    
    pre_initial --> initial: "Navigation Inactive"
    pre_initial --> idle: "Navigation Active"
    
    initial --> idle: "Startup button"
    
    idle --> running: "Goal sent / Action active"
    idle --> accumulating: "Waypoint mode button"
    idle --> paused: "Pause button"
    idle --> reset: "Reset button"
    
    running --> idle: "Action completed"
    running --> canceled: "Cancel button"
    
    canceled --> idle
    
    paused --> resumed: "Resume button"
    paused --> reset: "Reset button"
    
    resumed --> idle
    
    reset --> initial
    
    accumulating --> accumulated_wp: "Start waypoint following"
    accumulating --> accumulated_nav_through_poses: "Start nav through poses"
    accumulating --> idle: "Cancel accumulation"
    
    accumulated_wp --> canceled: "Cancel button"
    accumulated_wp --> accumulating: "Action completed"
    
    accumulated_nav_through_poses --> canceled: "Cancel button"
    accumulated_nav_through_poses --> idle: "Action completed"
```

**Sources:** [nav2_rviz_plugins/src/nav2_panel.cpp:105-515]()

### Lifecycle Control Buttons

The panel provides buttons that trigger lifecycle operations:

- **Startup**: Calls `client_nav_->startup()` and `client_loc_->startup()`
- **Reset**: Calls `client_nav_->shutdown()` and `client_loc_->shutdown()`
- **Pause**: Calls `client_nav_->pause()` and `client_loc_->pause()`
- **Resume**: Calls `client_nav_->resume()` and `client_loc_->resume()`

**Sources:** [nav2_rviz_plugins/src/nav2_panel.cpp:461-464](), [nav2_rviz_plugins/src/nav2_panel.cpp:870-896]()

### Status Indicators

The panel displays lifecycle status using:

- **Navigation Status**: Shows if navigation nodes are active/inactive/unknown
- **Localization Status**: Shows if localization nodes are active/inactive/unknown

An `InitialThread` queries the lifecycle managers on startup to determine initial state.

**Sources:** [nav2_rviz_plugins/include/nav2_rviz_plugins/nav2_panel.hpp:229-286](), [nav2_rviz_plugins/src/nav2_panel.cpp:479-500]()

---

## Typical Bringup Sequence

The following diagram shows a typical Navigation2 system bringup using launch files and the lifecycle manager:

```mermaid
sequenceDiagram
    participant Launch as Launch System
    participant LM_Nav as lifecycle_manager_navigation
    participant LM_Loc as lifecycle_manager_localization
    participant Planner as planner_server
    participant Controller as controller_server
    participant AMCL as amcl
    participant MapServer as map_server
    
    Launch->>LM_Nav: Start node
    Launch->>LM_Loc: Start node
    Launch->>Planner: Start node (UNCONFIGURED)
    Launch->>Controller: Start node (UNCONFIGURED)
    Launch->>AMCL: Start node (UNCONFIGURED)
    Launch->>MapServer: Start node (UNCONFIGURED)
    
    Note over LM_Nav,LM_Loc: autostart=true parameter triggers
    
    LM_Nav->>Planner: configure()
    Planner-->>LM_Nav: INACTIVE
    LM_Nav->>Planner: activate()
    Planner-->>LM_Nav: ACTIVE
    
    LM_Nav->>Controller: configure()
    Controller-->>LM_Nav: INACTIVE
    LM_Nav->>Controller: activate()
    Controller-->>LM_Nav: ACTIVE
    
    LM_Loc->>MapServer: configure()
    MapServer-->>LM_Loc: INACTIVE
    LM_Loc->>MapServer: activate()
    MapServer-->>LM_Loc: ACTIVE
    
    LM_Loc->>AMCL: configure()
    AMCL-->>LM_Loc: INACTIVE
    LM_Loc->>AMCL: activate()
    AMCL-->>LM_Loc: ACTIVE
    
    LM_Nav->>LM_Nav: Start bond monitoring
    LM_Loc->>LM_Loc: Start bond monitoring
    
    Note over Planner,MapServer: System is now ACTIVE and ready for navigation
```

**Sources:** [nav2_system_tests/src/updown/test_updown_launch.py:95-104](), [nav2_lifecycle_manager/src/lifecycle_manager.cpp:85-104]()

With `autostart: false`, the lifecycle managers wait for an explicit service call or RViz button press to begin the startup sequence.

---

## Best Practices

### Node Ordering

List nodes in dependency order in the `node_names` parameter:
1. **Independent nodes first**: map_server (doesn't depend on others)
2. **Localization next**: amcl (depends on map_server)
3. **Navigation servers last**: planner_server, controller_server (may depend on localization)

### Timeout Configuration

- **bond_timeout**: Set based on expected worst-case processing time. Too low causes false positives; too high delays failure detection.
- **service_timeout**: Should be longer than the time needed for transitions. Configure/activate can take several seconds.

### Error Handling

Always check return values from lifecycle client methods:

```cpp
if (!client.startup()) {
  RCLCPP_ERROR(node->get_logger(), "Failed to start navigation system");
  // Handle failure
}
```

### Multiple Lifecycle Managers

Nav2 typically uses two lifecycle managers:
- **lifecycle_manager_navigation**: Manages navigation servers (planner, controller, etc.)
- **lifecycle_manager_localization**: Manages localization and mapping (amcl, map_server)

This separation allows independent control of localization vs. navigation subsystems.

**Sources:** [nav2_system_tests/src/updown/test_updown.cpp:31-32](), [nav2_rviz_plugins/src/nav2_panel.cpp:461-464]()

---

## Related Topics

- For individual node parameter configuration, see [Parameter System](#3.1)
- For launch file structure and multi-robot configuration, see [Launch System](#3.3)
- For the RViz panel's full functionality, see [RViz Navigation Panel](#4.1)
- For programmatic control via Python, see [Simple Commander API](#4.2)

---

