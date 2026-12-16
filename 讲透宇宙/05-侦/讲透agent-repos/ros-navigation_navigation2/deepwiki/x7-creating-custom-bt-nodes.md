<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Creating Custom BT Nodes · fetched 2026-11-19 -->

# Creating Custom BT Nodes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_cancel_action_node.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_cancel_action_node.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp](nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_through_poses_action.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_through_poses_action.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_to_pose_action.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/compute_path_to_pose_action.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/follow_path_action.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/action/follow_path_action.hpp)
- [nav2_behavior_tree/plugins/action/compute_path_through_poses_action.cpp](nav2_behavior_tree/plugins/action/compute_path_through_poses_action.cpp)
- [nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp](nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp)
- [nav2_behavior_tree/plugins/action/follow_path_action.cpp](nav2_behavior_tree/plugins/action/follow_path_action.cpp)
- [nav2_msgs/action/ComputePathThroughPoses.action](nav2_msgs/action/ComputePathThroughPoses.action)
- [nav2_msgs/action/FollowWaypoints.action](nav2_msgs/action/FollowWaypoints.action)
- [nav2_ros_common/include/nav2_ros_common/interface_factories.hpp](nav2_ros_common/include/nav2_ros_common/interface_factories.hpp)

</details>



This page provides a guide for developing custom behavior tree (BT) nodes for the Navigation2 framework. It covers the base classes, plugin registration mechanisms, blackboard usage patterns, and the complete workflow from implementation to integration.

## BT Node Type Hierarchy

Nav2 uses the BehaviorTree.CPP library and extends it with ROS 2 integration wrappers. The following diagram shows the inheritance hierarchy:

**BT Node Type Hierarchy**
```mermaid
graph TD
    BTTreeNode["BT::TreeNode<br/>(BehaviorTree.CPP)"]
    BTActionBase["BT::ActionNodeBase"]
    BTCondition["BT::ConditionNode"]
    BTControl["BT::ControlNode"]
    BTDecorator["BT::DecoratorNode"]
    
    BtActionNode["BtActionNode&lt;ActionT&gt;<br/>nav2_behavior_tree"]
    BtServiceNode["BtServiceNode&lt;ServiceT&gt;<br/>nav2_behavior_tree"]
    BtCancelNode["BtCancelActionNode&lt;ActionT&gt;<br/>nav2_behavior_tree"]
    
    FollowPath["FollowPathAction<br/>plugins/action"]
    ComputePath["ComputePathToPoseAction<br/>plugins/action"]
    ClearCostmap["ClearEntireCostmap<br/>plugins/action"]
    IsBatteryLow["IsBatteryLowCondition<br/>plugins/condition"]
    RateController["RateController<br/>plugins/decorator"]
    
    BTTreeNode --> BTActionBase
    BTTreeNode --> BTCondition
    BTTreeNode --> BTControl
    BTTreeNode --> BTDecorator
    
    BTActionBase --> BtActionNode
    BTActionBase --> BtServiceNode
    BTActionBase --> BtCancelNode
    
    BtActionNode --> FollowPath
    BtActionNode --> ComputePath
    BtServiceNode --> ClearCostmap
    BTCondition --> IsBatteryLow
    BTDecorator --> RateController
```

Sources:
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:40-94]()
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp:41-86]()
- [nav2_behavior_tree/plugins/action/follow_path_action.cpp:22-40]()
- [nav2_behavior_tree/plugins/condition/is_battery_low_condition.cpp:20-35]()

## Nav2 BT Base Classes

Nav2 provides specialized base classes that wrap ROS 2 action and service clients:

### Template Classes for ROS 2 Integration

| Base Class | Purpose | Template Parameter |
|------------|---------|-------------------|
| `BtActionNode<ActionT>` | Action client wrapper for long-running operations | ROS 2 action type |
| `BtServiceNode<ServiceT>` | Service client wrapper for synchronous operations | ROS 2 service type |
| `BtCancelActionNode<ActionT>` | Cancels ongoing action server requests | ROS 2 action type |

### Direct BehaviorTree.CPP Extensions

| Base Class | Purpose | Usage |
|------------|---------|-------|
| `BT::ConditionNode` | Check conditions, return SUCCESS/FAILURE | Validation, state checking |
| `BT::ControlNode` | Manage child node execution | Sequences, fallbacks, custom logic |
| `BT::DecoratorNode` | Modify single child behavior | Rate limiting, retries, filters |

Sources:
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:40-94]()
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp:41-86]()

### BtActionNode Lifecycle

The `BtActionNode` template class manages ROS 2 action client lifecycle, including goal submission, feedback handling, and result processing.

**BtActionNode Tick Cycle**
```mermaid
stateDiagram-v2
    [*] --> Inactive
    
    state "!isStatusActive(status())" as Inactive {
        [*] --> ResetState
        ResetState: "should_send_goal_ = true"
        ResetState: "goal_ = Goal()"
        ResetState: "result_ = WrappedResult()"
        ResetState --> CallOnTick
        CallOnTick: "on_tick()"
        CallOnTick --> CheckSendGoal
        CheckSendGoal: "if should_send_goal_"
    }
    
    Inactive --> SendGoal: "should_send_goal_ == true"
    Inactive --> Failure: "should_send_goal_ == false"
    
    state "Sending Goal" as SendGoal {
        [*] --> AsyncSendGoal
        AsyncSendGoal: "action_client_->async_send_goal()"
        AsyncSendGoal: "future_goal_handle_ created"
        AsyncSendGoal: "time_goal_sent_ = now()"
    }
    
    SendGoal --> WaitGoalAccept
    
    state "Wait Goal Accept" as WaitGoalAccept {
        [*] --> CheckFuture
        CheckFuture: "is_future_goal_handle_complete()"
        CheckFuture --> Timeout: "elapsed >= server_timeout_"
        CheckFuture --> Running: "still waiting"
        CheckFuture --> GotHandle: "future ready"
        GotHandle: "goal_handle_ = future.get()"
    }
    
    WaitGoalAccept --> Running: "RUNNING"
    WaitGoalAccept --> Failure: "timeout or rejected"
    
    state "Executing" as Running {
        [*] --> CallWaitForResult
        CallWaitForResult: "on_wait_for_result(feedback_)"
        CallWaitForResult: "callback_group_executor_.spin_some()"
        CallWaitForResult --> CheckGoalUpdated
        CheckGoalUpdated: "if goal_updated_ && goal_status == EXECUTING"
        CheckGoalUpdated --> ResendGoal: "goal_updated_ == true"
        CheckGoalUpdated --> CheckResult: "goal not updated"
        ResendGoal: "send_new_goal()"
        CheckResult: "if goal_result_available_"
    }
    
    Running --> Running: "RUNNING"
    Running --> ProcessResult: "goal_result_available_"
    
    state "Process Result" as ProcessResult {
        [*] --> CheckCode
        CheckCode: "switch(result_.code)"
        CheckCode --> CallOnSuccess: "SUCCEEDED"
        CheckCode --> CallOnAborted: "ABORTED"
        CheckCode --> CallOnCancelled: "CANCELED"
        CallOnSuccess: "return on_success()"
        CallOnAborted: "return on_aborted()"
        CallOnCancelled: "return on_cancelled()"
    }
    
    ProcessResult --> Success: "on_success() returned"
    ProcessResult --> Failure: "on_aborted() returned"
    ProcessResult --> Success: "on_cancelled() returned"
    
    state "Halt Called" as Halted {
        [*] --> CheckShouldCancel
        CheckShouldCancel: "should_cancel_goal()"
        CheckShouldCancel --> AsyncCancel: "goal active"
        CheckShouldCancel --> ResetOnly: "no active goal"
        AsyncCancel: "action_client_->async_cancel_goal()"
        AsyncCancel: "spin_until_future_complete()"
        AsyncCancel --> CallOnCancelled
        CallOnCancelled: "on_cancelled()"
        ResetOnly: "resetStatus()"
    }
    
    Running --> Halted: "halt() called"
    WaitGoalAccept --> Halted: "halt() called"
    
    Halted --> Inactive
    Success --> [*]
    Failure --> [*]
```

**Virtual Methods for Custom Action Nodes**

| Method | Called When | Purpose |
|--------|-------------|---------|
| `on_tick()` | First tick or after halt | Populate `goal_` message from ports |
| `on_wait_for_result(feedback)` | Each tick while waiting | Process feedback, update goal if needed |
| `on_success()` | Action completes successfully | Set output ports, return SUCCESS |
| `on_aborted()` | Action aborted | Set error outputs, return FAILURE |
| `on_cancelled()` | Action cancelled | Clean up, typically return SUCCESS |

Sources:
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:40-491]()

### BtServiceNode Lifecycle

The `BtServiceNode` template class wraps ROS 2 service clients for synchronous request/response operations.

**Virtual Methods for Custom Service Nodes**

| Method | Called When | Purpose |
|--------|-------------|---------|
| `on_tick()` | First tick | Populate `request_` from ports, invoke service |
| `on_wait_for_result()` | Each tick while waiting | Optional processing during wait |
| `on_completion(response)` | Service response received | Process response, set output ports |

The node automatically handles timeouts (configured via `server_timeout` on blackboard) and returns FAILURE if the service call times out or fails.

Sources:
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp:41-288]()

## Creating Custom Action Nodes

Custom action nodes inherit from `BtActionNode<ActionT>` and override virtual methods to implement behavior-specific logic.

### Implementation Pattern

**Step 1: Header Declaration**

Create a header file defining your custom action node class:

```cpp
// your_package/include/your_package/plugins/action/your_action_node.hpp
#include "nav2_behavior_tree/bt_action_node.hpp"
#include "your_interfaces/action/your_action.hpp"

namespace your_namespace
{

class YourActionNode : public nav2_behavior_tree::BtActionNode<
  your_interfaces::action::YourAction>
{
  using Action = your_interfaces::action::YourAction;
  using ActionResult = Action::Result;

public:
  YourActionNode(
    const std::string & xml_tag_name,
    const std::string & action_name,
    const BT::NodeConfiguration & conf);

  void on_tick() override;
  BT::NodeStatus on_success() override;
  BT::NodeStatus on_aborted() override;
  BT::NodeStatus on_cancelled() override;

  static BT::PortsList providedPorts()
  {
    return providedBasicPorts({
      BT::InputPort<Type>("input_param", "Description"),
      BT::OutputPort<Type>("output_param", "Description")
    });
  }
};

}  // namespace your_namespace
```

**Step 2: Implementation File**

Implement the virtual methods in a `.cpp` file:

```cpp
// your_package/src/plugins/action/your_action_node.cpp
#include "your_package/plugins/action/your_action_node.hpp"

namespace your_namespace
{

YourActionNode::YourActionNode(
  const std::string & xml_tag_name,
  const std::string & action_name,
  const BT::NodeConfiguration & conf)
: BtActionNode<Action>(xml_tag_name, action_name, conf)
{
}

void YourActionNode::on_tick()
{
  // Read from input ports and populate goal_ message
  getInput("input_param", goal_.field);
}

BT::NodeStatus YourActionNode::on_success()
{
  // Process result_.result and set output ports
  setOutput("output_param", result_.result->data);
  return BT::NodeStatus::SUCCESS;
}

BT::NodeStatus YourActionNode::on_aborted()
{
  // Handle abortion
  return BT::NodeStatus::FAILURE;
}

BT::NodeStatus YourActionNode::on_cancelled()
{
  // Handle cancellation
  return BT::NodeStatus::SUCCESS;
}

}  // namespace your_namespace

// Plugin registration macro at end of file
#include "behaviortree_cpp/bt_factory.h"
BT_REGISTER_NODES(factory)
{
  BT::NodeBuilder builder =
    [](const std::string & name, const BT::NodeConfiguration & config)
    {
      return std::make_unique<your_namespace::YourActionNode>(
        name, "your_action_server_name", config);
    };

  factory.registerBuilder<your_namespace::YourActionNode>(
    "YourActionName", builder);
}
```

The `BT_REGISTER_NODES` macro must be at global scope in exactly one `.cpp` file per plugin library. The action server name (`"your_action_server_name"`) is passed to the constructor and can be overridden via the `server_name` input port at runtime.

Sources:
- [nav2_behavior_tree/plugins/action/follow_path_action.cpp:130-142]()
- [nav2_behavior_tree/plugins/action/compute_path_to_pose_action.cpp:102-114]()

### Example: FollowPathAction

The `FollowPathAction` class in [nav2_behavior_tree/plugins/action/follow_path_action.cpp:23-29]() demonstrates typical action node patterns:

**Port Reading in on_tick()**

The `on_tick()` method reads all input ports and populates the `goal_` message fields before the action is sent:

```cpp
void FollowPathAction::on_tick()
{
  getInput("path", goal_.path);
  getInput("controller_id", goal_.controller_id);
  getInput("goal_checker_id", goal_.goal_checker_id);
  getInput("progress_checker_id", goal_.progress_checker_id);
  getInput("path_handler_id", goal_.path_handler_id);
}
```

**Dynamic Goal Updates in on_wait_for_result()**

This node supports updating the path while the controller is executing. The `on_wait_for_result()` method is called on each BT tick while waiting for the action result. It checks if input ports have changed and sets `goal_updated_` to trigger a new goal submission:

```cpp
void FollowPathAction::on_wait_for_result(
  std::shared_ptr<const Action::Feedback> feedback)
{
  nav_msgs::msg::Path new_path;
  getInput("path", new_path);
  
  if (goal_.path != new_path && new_path != nav_msgs::msg::Path()) {
    goal_.path = new_path;
    goal_updated_ = true;  // Signals BtActionNode to send updated goal
  }
  
  // Also check for updated plugin IDs
  std::string new_controller_id;
  getInput("controller_id", new_controller_id);
  if (goal_.controller_id != new_controller_id) {
    goal_.controller_id = new_controller_id;
    goal_updated_ = true;
  }
  
  // Set feedback output port for monitoring
  if (feedback) {
    setOutput("tracking_feedback", feedback->tracking_feedback);
  }
}
```

The `goal_updated_` flag is defined in [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:471]() and is checked by the base class tick loop in [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:256-276]().

**Result Handling**

The result handlers set output ports and return appropriate BT status codes:

```cpp
BT::NodeStatus FollowPathAction::on_success()
{
  resetFeedbackAndOutputPorts();
  setOutput("error_code_id", ActionResult::NONE);
  setOutput("error_msg", "");
  return BT::NodeStatus::SUCCESS;
}

BT::NodeStatus FollowPathAction::on_aborted()
{
  resetFeedbackAndOutputPorts();
  setOutput("error_code_id", result_.result->error_code);
  setOutput("error_msg", result_.result->error_msg);
  return BT::NodeStatus::FAILURE;
}

BT::NodeStatus FollowPathAction::on_cancelled()
{
  resetFeedbackAndOutputPorts();
  setOutput("error_code_id", ActionResult::NONE);
  setOutput("error_msg", "");
  return BT::NodeStatus::SUCCESS;
}

void FollowPathAction::on_timeout()
{
  setOutput("error_code_id", ActionResult::CONTROLLER_TIMED_OUT);
  setOutput("error_msg", "Behavior Tree action client timed out waiting.");
}
```

Sources:
- [nav2_behavior_tree/plugins/action/follow_path_action.cpp:31-126]()
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:146-196]()
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:471]()

## Creating Custom Service Nodes

Service nodes inherit from `BtServiceNode<ServiceT>` for synchronous ROS 2 service calls.

### Implementation Pattern

**Basic Structure**
```cpp
class YourServiceNode : public BtServiceNode<your_srv::YourService>
{
public:
  YourServiceNode(
    const std::string & xml_tag_name,
    const BT::NodeConfiguration & conf)
  : BtServiceNode<your_srv::YourService>(xml_tag_name, conf)
  {}
  
  void on_tick() override
  {
    getInput("param", request_->field);
  }
  
  BT::NodeStatus on_completion(
    std::shared_ptr<your_srv::YourService::Response> response) override
  {
    setOutput("result", response->result);
    return response->success ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
  }
  
  static BT::PortsList providedPorts()
  {
    return providedBasicPorts({
      BT::InputPort<Type>("param", "Description"),
      BT::OutputPort<Type>("result", "Description")
    });
  }
};
```

### Example: ClearEntireCostmap

Service nodes are commonly used for one-shot operations like clearing costmaps or triggering reinitialization.

Sources:
- [nav2_behavior_tree/plugins/action/clear_costmap_service.cpp:30-76]()
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp:41-288]()

## Creating Custom Condition Nodes

Condition nodes inherit directly from `BT::ConditionNode` and return SUCCESS or FAILURE based on state checks. They typically subscribe to ROS 2 topics for monitoring.

### Implementation Pattern

**Key Characteristics**
- Inherit from `BT::ConditionNode`
- Stateless: `tick()` should be fast and not block
- Often use subscriptions to maintain state
- Re-initialize on first tick after halt using `BT::isStatusActive(status())`

**Common Pattern with ROS 2 Subscriptions**
```cpp
class YourCondition : public BT::ConditionNode
{
public:
  YourCondition(const std::string & name, const BT::NodeConfiguration & conf)
  : BT::ConditionNode(name, conf)
  {
    initialize();
  }
  
  void initialize()
  {
    node_ = config().blackboard->get<rclcpp::Node::SharedPtr>("node");
    sub_ = node_->create_subscription<MsgType>(
      topic_name_, qos,
      std::bind(&YourCondition::callback, this, std::placeholders::_1));
  }
  
  BT::NodeStatus tick() override
  {
    if (!BT::isStatusActive(status())) {
      initialize();  // Re-create subscription if halted
    }
    return condition_met_ ? BT::NodeStatus::SUCCESS : BT::NodeStatus::FAILURE;
  }
  
private:
  void callback(MsgType::SharedPtr msg) { /* Update condition_met_ */ }
  rclcpp::Node::SharedPtr node_;
  rclcpp::Subscription<MsgType>::SharedPtr sub_;
  bool condition_met_{false};
};
```

### Example: IsPoseOccupied Condition

The `IsPoseOccupiedCondition` demonstrates service-based condition checking:

**Initialization and Service Client Setup**
```cpp
void initialize()
{
  getInput<std::string>("service_name", service_name_);
  getInput<double>("cost_threshold", cost_threshold_);
  client_ = node_->create_client<nav2_msgs::srv::GetCosts>(service_name_);
}
```

**Synchronous Service Call in tick()**
```cpp
BT::NodeStatus tick() override
{
  if (!BT::isStatusActive(status())) {
    initialize();
  }
  
  geometry_msgs::msg::PoseStamped pose;
  getInput("pose", pose);
  
  auto request = std::make_shared<nav2_msgs::srv::GetCosts::Request>();
  request->poses.push_back(pose);
  
  auto response = client_->invoke(request, server_timeout_);
  
  if (response->costs[0] >= cost_threshold_) {
    return BT::NodeStatus::SUCCESS;  // Pose is occupied
  }
  return BT::NodeStatus::FAILURE;
}
```

Sources:
- [nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.cpp:23-84]()
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.hpp:38-97]()

## Creating Custom Decorator Nodes

Decorator nodes inherit from `BT::DecoratorNode` and wrap a single child node, modifying its execution behavior.

### Implementation Pattern

**Key Responsibilities**
- Call `child_node_->executeTick()` to execute child
- Return the child's status or a modified status
- Optionally modify input/output ports before/after child execution
- Can halt child via `child_node_->halt()`

**Basic Structure**
```cpp
class YourDecorator : public BT::DecoratorNode
{
public:
  YourDecorator(const std::string & name, const BT::NodeConfiguration & conf)
  : BT::DecoratorNode(name, conf)
  {}
  
  BT::NodeStatus tick() override
  {
    // Pre-processing
    
    // Execute child
    BT::NodeStatus child_status = child_node_->executeTick();
    
    // Post-processing based on child_status
    return child_status;  // or modified status
  }
  
  static BT::PortsList providedPorts()
  {
    return { /* port definitions */ };
  }
};
```

### Example: RateController Decorator

The `RateController` limits how frequently its child can be ticked:

**Rate Limiting Logic**
```cpp
BT::NodeStatus tick() override
{
  auto now = std::chrono::high_resolution_clock::now();
  auto elapsed = now - start_;
  
  setStatus(BT::NodeStatus::RUNNING);
  
  if (first_time_ || elapsed >= period_) {
    first_time_ = false;
    start_ = now;
    
    const BT::NodeStatus child_status = child_node_->executeTick();
    
    if (child_status != BT::NodeStatus::RUNNING) {
      resetChild();
    }
    return child_status;
  }
  
  return BT::NodeStatus::RUNNING;
}
```

**Port Definition for Rate Parameter**
```cpp
static BT::PortsList providedPorts()
{
  return {
    BT::InputPort<double>("hz", 10.0, "Tick rate in Hz")
  };
}
```

Sources:
- [nav2_behavior_tree/plugins/decorator/rate_controller.cpp:22-71]()

## Plugin Registration and Loading

Custom BT nodes are loaded as shared library plugins by the `BtNavigator` node at startup.

### Plugin Loading Flow

**BT Navigator Plugin Initialization**
```mermaid
sequenceDiagram
    participant Config as nav2_params.yaml
    participant BtNav as BtNavigator::on_configure()
    participant Navigator as NavigatorBase
    participant Factory as BT::BehaviorTreeFactory
    participant Plugins as Plugin Libraries
    
    Config->>BtNav: plugin_lib_names parameter
    BtNav->>BtNav: Load built-in plugins<br/>BT_BUILTIN_PLUGINS
    BtNav->>Navigator: on_configure(plugin_lib_names)
    Navigator->>Factory: registerBehaviorTreeNodes()
    Factory->>Plugins: dlopen() each library
    Plugins->>Factory: BT_REGISTER_NODES(factory)
    Factory->>Navigator: Nodes registered
    Navigator->>BtNav: Configuration complete
```

**Built-in vs Custom Plugin Loading**

The `BtNavigator` loads plugins in two phases:

1. **Built-in plugins**: Automatically loaded from `BT_BUILTIN_PLUGINS` string
2. **Custom plugins**: Loaded from `plugin_lib_names` parameter

Sources:
- [nav2_bt_navigator/src/bt_navigator.cpp:65-74]()

### CMakeLists.txt Configuration

Each custom BT node requires a shared library target with specific compile definitions and linking.

**Library Creation Pattern**
```cmake
# Create shared library for your plugin
add_library(your_custom_bt_node SHARED 
  src/plugins/action/your_custom_node.cpp)

# Include directories
target_include_directories(your_custom_bt_node PUBLIC
  $<BUILD_INTERFACE:${CMAKE_CURRENT_SOURCE_DIR}/include>
  $<INSTALL_INTERFACE:include>)

# Link dependencies
target_link_libraries(your_custom_bt_node PUBLIC
  behaviortree_cpp::behaviortree_cpp
  nav2_behavior_tree::nav2_behavior_tree
  ${nav2_msgs_TARGETS}
  nav2_util::nav2_util_core
  rclcpp::rclcpp
  rclcpp_action::rclcpp_action)

# Required for BT_REGISTER_NODES macro to export symbols
target_compile_definitions(your_custom_bt_node PRIVATE BT_PLUGIN_EXPORT)

# Install library
install(TARGETS your_custom_bt_node
  EXPORT your_custom_bt_node
  ARCHIVE DESTINATION lib
  LIBRARY DESTINATION lib
  RUNTIME DESTINATION bin)

# Install headers (if creating a library for others to use)
install(DIRECTORY include/
  DESTINATION include/)
```

**Critical Configuration Details:**

1. **BT_PLUGIN_EXPORT**: This compile definition is required for the `BT_REGISTER_NODES` macro to properly export plugin factory functions. Without it, the plugin loader will not find your nodes.

2. **Shared Library**: The library must be built as `SHARED` (not `STATIC`) for dynamic loading by `pluginlib`.

3. **Library Naming**: The library name (e.g., `your_custom_bt_node`) will be referenced in the YAML configuration. The actual file will be named `libyour_custom_bt_node.so` on Linux.

4. **Dependencies**: Link against `nav2_behavior_tree::nav2_behavior_tree` to access base classes like `BtActionNode` and `BtServiceNode`.

**Package.xml Dependencies**

Ensure your `package.xml` includes:
```xml
<depend>behaviortree_cpp</depend>
<depend>nav2_behavior_tree</depend>
<depend>rclcpp</depend>
<depend>rclcpp_action</depend>
<depend>your_action_interfaces_package</depend>
```

Sources:
- [nav2_behavior_tree/CMakeLists.txt:51-92]()
- [nav2_behavior_tree/package.xml:15-25]()

### Parameter Configuration

Add your plugin library to the `bt_navigator` node's parameter configuration:

**YAML Configuration**
```yaml
bt_navigator:
  ros__parameters:
    plugin_lib_names:
      - nav2_compute_path_to_pose_action_bt_node
      - nav2_follow_path_action_bt_node
      - your_package_name_your_custom_bt_node  # Add your library here
    
    # Other BT Navigator parameters
    default_nav_to_pose_bt_xml: "navigate_to_pose_w_replanning.xml"
    default_nav_through_poses_bt_xml: "navigate_through_poses_w_replanning.xml"
```

**Library Naming Convention:**
- CMake target: `your_custom_bt_node`
- Actual library file: `libyour_custom_bt_node.so`
- YAML parameter value: `your_custom_bt_node` (without `lib` prefix or `.so` extension)

**Built-in Plugins**

The `BT_BUILTIN_PLUGINS` string in [nav2_bt_navigator/src/bt_navigator.cpp:65-74]() automatically loads core Nav2 BT nodes. Custom plugins listed in `plugin_lib_names` are loaded after built-in plugins, allowing you to override or extend the default behavior tree node set.

The built-in plugin libraries include:
- `nav2_compute_path_to_pose_action_bt_node` - ComputePathToPose action
- `nav2_follow_path_action_bt_node` - FollowPath action
- `nav2_back_up_action_bt_node` - BackUp recovery behavior
- `nav2_spin_action_bt_node` - Spin recovery behavior
- `nav2_wait_action_bt_node` - Wait recovery behavior
- Condition nodes (is_stuck, goal_reached, goal_updated, etc.)
- Control nodes (pipeline_sequence, recovery_node, round_robin_node)
- Decorator nodes (rate_controller, distance_controller, speed_controller)

Sources:
- [nav2_bt_navigator/src/bt_navigator.cpp:65-74]()
- [nav2_behavior_tree/CMakeLists.txt:51-150]()

### XML Node Definitions

The `nav2_tree_nodes.xml` file contains port definitions for all registered nodes. This file is used by Groot and other BT editors.

**Auto-generated from providedPorts()**

The XML structure maps directly to your `providedPorts()` method:
```cpp
static BT::PortsList providedPorts()
{
  return {
    BT::InputPort<std::string>("param1", "default", "Parameter description")
  };
}
```

Generates:
```xml
<Action ID="YourNodeName">
  <input_port name="param1" default="default">Parameter description</input_port>
</Action>
```

Sources:
- [nav2_behavior_tree/nav2_tree_nodes.xml:7-497]()

## Blackboard Usage Patterns

The blackboard is a shared key-value store accessible to all nodes in the behavior tree. It's used for global state and shared resources.

### Standard Blackboard Entries

**Entries Set by BtNavigator**

The `BtNavigator::on_configure()` method initializes the blackboard with global values that all BT nodes can access:

| Key | Type | Purpose |
|-----|------|---------|
| `node` | `nav2::LifecycleNode::SharedPtr` | ROS 2 node for creating action clients, service clients, subscriptions |
| `server_timeout` | `std::chrono::milliseconds` | Default timeout for action/service calls (from `default_server_timeout` param) |
| `bt_loop_duration` | `std::chrono::milliseconds` | BT tick rate period (from `bt_loop_duration` param) |
| `wait_for_service_timeout` | `std::chrono::milliseconds` | Timeout when waiting for service availability (from `wait_for_service_timeout` param) |
| `tf_buffer` | `std::shared_ptr<tf2_ros::Buffer>` | Transform buffer for coordinate transforms |
| `path` | `nav_msgs::msg::Path` | Current navigation path (updated by tree execution) |
| `goal` | `geometry_msgs::msg::PoseStamped` | Current navigation goal |

**Reading from Blackboard in Node Constructor**

Base classes like `BtActionNode` and `BtServiceNode` automatically read required blackboard entries in their constructors:

```cpp
BtActionNode(
  const std::string & xml_tag_name,
  const std::string & action_name,
  const BT::NodeConfiguration & conf)
: BT::ActionNodeBase(xml_tag_name, conf)
{
  // Access node handle from blackboard
  node_ = config().blackboard->template get<nav2::LifecycleNode::SharedPtr>("node");
  
  // Read timeout configurations
  auto bt_loop_duration =
    config().blackboard->template get<std::chrono::milliseconds>("bt_loop_duration");
  wait_for_service_timeout_ =
    config().blackboard->template get<std::chrono::milliseconds>("wait_for_service_timeout");
  
  // Create action client using node handle
  action_client_ = node_->create_action_client<ActionT>(action_name, callback_group_);
}
```

**Reading from Blackboard with getInputOrBlackboard**

The helper function `getInputOrBlackboard()` in [nav2_behavior_tree/include/nav2_behavior_tree/bt_utils.hpp]() first checks if a value is provided via an input port, and falls back to reading from the blackboard if not:

```cpp
// Try to read from input port first, fall back to blackboard value
getInputOrBlackboard("server_timeout", server_timeout_);
```

This pattern allows nodes to use blackboard defaults while still supporting per-node overrides via input ports.

**Writing to Blackboard**

Generally avoided in custom nodes. Use output ports instead:
- Output ports automatically write to blackboard if the port name starts with `{`
- Explicit blackboard writes can interfere with parallel BT execution
- Exception: Recovery count tracking uses `config().blackboard->set("number_recoveries", count)`

Sources:
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:55-66]()
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_service_node.hpp:89-103]()
- [nav2_behavior_tree/include/nav2_behavior_tree/bt_action_node.hpp:458-464]()

### Port vs Blackboard Usage

**Use Input/Output Ports When:**
- Passing data between specific nodes in the tree
- Data is specific to one execution path
- Want explicit data flow visible in XML

**Use Blackboard When:**
- Data is truly global (e.g., ROS node handle)
- Multiple unrelated subtrees need access
- Data is set once at initialization

### Common Access Patterns

**Lazy Initialization Pattern**
```cpp
BT::NodeStatus tick() override
{
  if (!BT::isStatusActive(status())) {
    // Re-initialize after halt
    node_ = config().blackboard->get<rclcpp::Node::SharedPtr>("node");
    client_ = node_->create_client<ServiceType>(service_name_);
  }
  
  // ... rest of tick logic
}
```

This pattern ensures resources are recreated if the node is halted and later restarted.

Sources:
- [nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.cpp:48-51]()

## XML Tree Usage

Once registered, custom nodes can be used in XML behavior tree definitions.

### XML Node Instantiation

**Action/Condition/Decorator Nodes**
```xml
<root BTCPP_format="4">
  <BehaviorTree ID="NavigationTree">
    <Sequence>
      <YourCustomCondition param1="value1" param2="{blackboard_var}"/>
      <YourCustomAction server_name="/action_server" 
                        input_port="{path}" 
                        output_port="{result}"/>
    </Sequence>
  </BehaviorTree>
</root>
```

**Port Value Syntax**
- `"literal_value"`: String literal
- `"{blackboard_key}"`: Read from blackboard
- Port outputs automatically write to blackboard if name starts with `{`

### Control Node with Custom Children

```xml
<YourCustomDecorator hz="5.0">
  <Sequence>
    <ChildNode1/>
    <ChildNode2/>
  </Sequence>
</YourCustomDecorator>
```

Decorator nodes wrap a single child (which can be a control node containing multiple children).

Sources:
- [nav2_behavior_tree/nav2_tree_nodes.xml:1-497]()

## Conclusion

Creating custom behavior tree nodes allows you to extend the Nav2 framework with new capabilities and behaviors. By leveraging the base classes provided by Nav2, you can easily create nodes that integrate with ROS 2 actions, services, and topics.

For practical examples, examine the existing behavior tree nodes in the Nav2 codebase, which demonstrate various patterns and techniques for creating effective and efficient nodes.

Sources:
- [nav2_behavior_tree/README.md:1-67]()
- [nav2_bt_navigator/README.md:1-10]()

---

