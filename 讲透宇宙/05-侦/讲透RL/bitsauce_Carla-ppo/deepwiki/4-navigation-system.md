<!-- source: DeepWiki mcp.deepwiki.com · repo bitsauce/Carla-ppo · page 4 Navigation System · fetched 2026-12-07 -->

# Navigation System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CarlaEnv/agents/navigation/agent.py](CarlaEnv/agents/navigation/agent.py)
- [CarlaEnv/agents/navigation/basic_agent.py](CarlaEnv/agents/navigation/basic_agent.py)
- [CarlaEnv/agents/navigation/roaming_agent.py](CarlaEnv/agents/navigation/roaming_agent.py)

</details>



## Purpose and Scope

The Navigation System provides autonomous vehicle navigation capabilities for agents operating in the CARLA simulator. This system implements a multi-layered navigation architecture that handles everything from high-level route planning to low-level vehicle control, including traffic-aware behaviors and safety mechanisms.

The navigation system serves as the bridge between the CARLA environment ([page 3](#3)) and the training pipeline ([page 5](#5)), providing the foundational behaviors that autonomous agents can learn from or extend. For details on agent state management, see [Agent Architecture](#4.1). For specific agent implementations, see [Agent Implementations](#4.2). For route planning details, see [Path Planning](#4.3). For low-level control, see [Local Planning and Control](#4.4).

## Navigation Architecture Overview

The navigation system follows a hierarchical architecture with three main layers: agents, planners, and controllers. The system supports both goal-oriented navigation and random exploration behaviors.

### Navigation System Component Hierarchy

```mermaid
graph TD
    Agent[Agent] --> BasicAgent[BasicAgent]
    Agent --> RoamingAgent[RoamingAgent]
    
    BasicAgent --> GlobalRoutePlanner[GlobalRoutePlanner]
    BasicAgent --> LocalPlanner[LocalPlanner]
    RoamingAgent --> LocalPlanner
    
    GlobalRoutePlanner --> GlobalRoutePlannerDAO[GlobalRoutePlannerDAO]
    LocalPlanner --> VehiclePIDController[VehiclePIDController]
    
    Agent --> AgentState[AgentState]
    Agent --> "_is_light_red()"
    Agent --> "_is_vehicle_hazard()"
    Agent --> "emergency_stop()"
    
    BasicAgent --> "set_destination()"
    BasicAgent --> "_trace_route()"
    
    AgentState --> NAVIGATING[NAVIGATING]
    AgentState --> BLOCKED_BY_VEHICLE[BLOCKED_BY_VEHICLE] 
    AgentState --> BLOCKED_RED_LIGHT[BLOCKED_RED_LIGHT]
```

Sources: [CarlaEnv/agents/navigation/agent.py:19-26](), [CarlaEnv/agents/navigation/basic_agent.py:20-24](), [CarlaEnv/agents/navigation/roaming_agent.py:16-22]()

### Agent State Management System

The navigation system uses a centralized state management approach through the `AgentState` enumeration, which tracks the current navigation status and determines appropriate responses to environmental conditions.

```mermaid
stateDiagram-v2
    [*] --> NAVIGATING
    NAVIGATING --> BLOCKED_BY_VEHICLE : "vehicle_hazard_detected"
    NAVIGATING --> BLOCKED_RED_LIGHT : "red_light_detected"
    BLOCKED_BY_VEHICLE --> NAVIGATING : "hazard_cleared"
    BLOCKED_RED_LIGHT --> NAVIGATING : "light_green_or_passed"
    
    BLOCKED_BY_VEHICLE --> emergency_stop
    BLOCKED_RED_LIGHT --> emergency_stop
    NAVIGATING --> run_step
```

Sources: [CarlaEnv/agents/navigation/agent.py:19-26](), [CarlaEnv/agents/navigation/basic_agent.py:100-124]()

## Safety and Traffic Management

The navigation system implements comprehensive safety mechanisms that detect and respond to traffic lights and vehicle hazards. These safety features are shared across all agent implementations.

### Traffic Light Detection System

| Detection Method | Map Compatibility | Description |
|------------------|-------------------|-------------|
| `_is_light_red_europe_style()` | Town01, Town02 | Lane-based detection for European traffic light placement |
| `_is_light_red_us_style()` | Other towns | Intersection-based detection for US traffic light placement |

The system automatically selects the appropriate detection method based on the current CARLA map:

```mermaid
graph LR
    vehicle_location["ego_vehicle_location"] --> map_check{"map.name == 'Town01' or 'Town02'?"}
    map_check -->|Yes| europe_style["_is_light_red_europe_style()"]
    map_check -->|No| us_style["_is_light_red_us_style()"]
    
    europe_style --> lane_check["same_road_id AND same_lane_id"]
    us_style --> intersection_check["target_waypoint.is_intersection"]
    
    lane_check --> distance_check["is_within_distance_ahead()"]
    intersection_check --> angle_check["compute_magnitude_angle()"]
    
    distance_check --> red_state_check["traffic_light.state == Red"]
    angle_check --> red_state_check
    
    red_state_check --> result["(bool_flag, traffic_light)"]
```

Sources: [CarlaEnv/agents/navigation/agent.py:61-153]()

### Vehicle Hazard Detection

The hazard detection system identifies blocking vehicles using geometric and semantic constraints:

1. **Lane Validation**: Vehicles must be in the same road and lane as the ego vehicle
2. **Distance Check**: Uses `is_within_distance_ahead()` with configurable proximity threshold  
3. **Directional Filtering**: Only considers vehicles ahead of the ego vehicle

Sources: [CarlaEnv/agents/navigation/agent.py:155-193]()

## Navigation Approaches

The system supports two distinct navigation approaches through specialized agent implementations:

### Goal-Oriented Navigation (BasicAgent)

`BasicAgent` provides destination-based navigation using global route planning:

```mermaid
graph LR
    set_destination["set_destination(location)"] --> start_waypoint["map.get_waypoint(vehicle.location)"]
    set_destination --> end_waypoint["map.get_waypoint(destination)"]
    
    start_waypoint --> trace_route["_trace_route()"]
    end_waypoint --> trace_route
    
    trace_route --> grp_setup["GlobalRoutePlanner.setup()"]
    grp_setup --> route_plan["grp.trace_route()"]
    
    route_plan --> local_planner["local_planner.set_global_plan()"]
```

**Key Features:**
- Maintains persistent `GlobalRoutePlanner` instance (`self._grp`)
- Configurable hop resolution for route planning (`self._hop_resolution = 2.0`)
- Integration with `LocalPlanner` for waypoint following
- Customizable target speed and lateral control parameters

Sources: [CarlaEnv/agents/navigation/basic_agent.py:49-82]()

### Random Exploration (RoamingAgent)

`RoamingAgent` provides exploration behavior without predefined destinations:

- Uses `LocalPlanner` without global route constraints
- Makes random choices at intersections
- Maintains same safety behaviors as `BasicAgent`
- Simpler initialization with fewer configuration parameters

Sources: [CarlaEnv/agents/navigation/roaming_agent.py:24-32]()

## Planning System Integration

Both agent types integrate with the planning system through standardized interfaces:

### LocalPlanner Integration

| Parameter | BasicAgent | RoamingAgent |
|-----------|------------|--------------|
| `target_speed` | Configurable (default: 20) | Uses LocalPlanner default |
| `lateral_control_dict` | Custom PID parameters | Uses LocalPlanner default |
| Global plan | Set via `set_global_plan()` | Not used |

### Run Step Execution Flow

```mermaid
graph TD
    run_step["run_step()"] --> get_actors["world.get_actors()"]
    get_actors --> filter_vehicles["filter('*vehicle*')"]
    get_actors --> filter_lights["filter('*traffic_light*')"]
    
    filter_vehicles --> vehicle_hazard["_is_vehicle_hazard()"]
    filter_lights --> light_check["_is_light_red()"]
    
    vehicle_hazard --> hazard_detected{"hazard_detected?"}
    light_check --> hazard_detected
    
    hazard_detected -->|Yes| emergency_stop["emergency_stop()"]
    hazard_detected -->|No| local_planner_step["local_planner.run_step()"]
    
    emergency_stop --> control["VehicleControl"]
    local_planner_step --> control
```

Sources: [CarlaEnv/agents/navigation/basic_agent.py:84-124](), [CarlaEnv/agents/navigation/roaming_agent.py:34-74]()

The navigation system provides a robust foundation for autonomous vehicle behaviors, with clear separation of concerns between safety detection, route planning, and vehicle control. This modular design enables both predefined navigation tasks and reinforcement learning experiments within the CARLA environment.

---

