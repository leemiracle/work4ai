<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page Collision Checking · fetched 2026-11-19 -->

# Collision Checking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/condition/is_path_valid_condition.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/condition/is_path_valid_condition.hpp)
- [nav2_behavior_tree/include/nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.hpp](nav2_behavior_tree/include/nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.hpp)
- [nav2_behavior_tree/plugins/condition/is_path_valid_condition.cpp](nav2_behavior_tree/plugins/condition/is_path_valid_condition.cpp)
- [nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.cpp](nav2_behavior_tree/plugins/condition/is_pose_occupied_condition.cpp)
- [nav2_behavior_tree/test/plugins/condition/test_is_path_valid.cpp](nav2_behavior_tree/test/plugins/condition/test_is_path_valid.cpp)
- [nav2_behavior_tree/test/plugins/condition/test_is_pose_occupied.cpp](nav2_behavior_tree/test/plugins/condition/test_is_pose_occupied.cpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/clear_costmap_service.hpp](nav2_costmap_2d/include/nav2_costmap_2d/clear_costmap_service.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/costmap_2d.hpp](nav2_costmap_2d/include/nav2_costmap_2d/costmap_2d.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/costmap_2d_publisher.hpp](nav2_costmap_2d/include/nav2_costmap_2d/costmap_2d_publisher.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/costmap_subscriber.hpp](nav2_costmap_2d/include/nav2_costmap_2d/costmap_subscriber.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/exceptions.hpp](nav2_costmap_2d/include/nav2_costmap_2d/exceptions.hpp)
- [nav2_costmap_2d/include/nav2_costmap_2d/footprint_subscriber.hpp](nav2_costmap_2d/include/nav2_costmap_2d/footprint_subscriber.hpp)
- [nav2_costmap_2d/src/clear_costmap_service.cpp](nav2_costmap_2d/src/clear_costmap_service.cpp)
- [nav2_costmap_2d/src/costmap_2d.cpp](nav2_costmap_2d/src/costmap_2d.cpp)
- [nav2_costmap_2d/src/costmap_2d_publisher.cpp](nav2_costmap_2d/src/costmap_2d_publisher.cpp)
- [nav2_costmap_2d/src/costmap_subscriber.cpp](nav2_costmap_2d/src/costmap_subscriber.cpp)
- [nav2_costmap_2d/src/footprint_subscriber.cpp](nav2_costmap_2d/src/footprint_subscriber.cpp)
- [nav2_costmap_2d/test/regression/CMakeLists.txt](nav2_costmap_2d/test/regression/CMakeLists.txt)
- [nav2_costmap_2d/test/regression/order_layer.cpp](nav2_costmap_2d/test/regression/order_layer.cpp)
- [nav2_costmap_2d/test/regression/order_layer.hpp](nav2_costmap_2d/test/regression/order_layer.hpp)
- [nav2_costmap_2d/test/regression/order_layer.xml](nav2_costmap_2d/test/regression/order_layer.xml)
- [nav2_costmap_2d/test/regression/plugin_api_order.cpp](nav2_costmap_2d/test/regression/plugin_api_order.cpp)
- [nav2_costmap_2d/test/unit/lifecycle_test.cpp](nav2_costmap_2d/test/unit/lifecycle_test.cpp)
- [nav2_msgs/CMakeLists.txt](nav2_msgs/CMakeLists.txt)
- [nav2_msgs/package.xml](nav2_msgs/package.xml)
- [nav2_msgs/srv/ClearCostmapAroundRobot.srv](nav2_msgs/srv/ClearCostmapAroundRobot.srv)
- [nav2_msgs/srv/IsPathValid.srv](nav2_msgs/srv/IsPathValid.srv)
- [nav2_planner/include/nav2_planner/is_path_valid_service.hpp](nav2_planner/include/nav2_planner/is_path_valid_service.hpp)
- [nav2_system_tests/CMakeLists.txt](nav2_system_tests/CMakeLists.txt)
- [nav2_system_tests/package.xml](nav2_system_tests/package.xml)
- [nav2_system_tests/src/planning/CMakeLists.txt](nav2_system_tests/src/planning/CMakeLists.txt)
- [nav2_system_tests/src/planning/planner_tester.cpp](nav2_system_tests/src/planning/planner_tester.cpp)
- [nav2_system_tests/src/planning/planner_tester.hpp](nav2_system_tests/src/planning/planner_tester.hpp)
- [nav2_system_tests/src/planning/test_planner_costmaps_node.cpp](nav2_system_tests/src/planning/test_planner_costmaps_node.cpp)
- [nav2_system_tests/src/planning/test_planner_is_path_valid.cpp](nav2_system_tests/src/planning/test_planner_is_path_valid.cpp)
- [nav2_system_tests/src/planning/test_planner_plugins.cpp](nav2_system_tests/src/planning/test_planner_plugins.cpp)
- [nav2_system_tests/src/planning/test_planner_random_node.cpp](nav2_system_tests/src/planning/test_planner_random_node.cpp)

</details>



## Purpose and Scope

This document explains the collision checking mechanisms used throughout Navigation2 to determine whether a robot pose or trajectory will result in a collision with obstacles. Collision checking is a critical component that integrates the costmap representation with planners and controllers to ensure safe navigation.

For information about the underlying costmap layers that provide obstacle data, see [Costmap Layers](#2.2.1). For information about the overall environment representation system, see [Environment Representation](#2.2).

---

## Overview

Collision checking in Navigation2 evaluates robot poses and trajectories against the costmap to determine collision risk. The system provides multiple collision checking implementations optimized for different use cases:

- **Global planners** use grid-based collision checking during search
- **Local controllers** use trajectory-based collision checking for real-time obstacle avoidance  
- **Both** leverage the costmap's obstacle information and robot footprint specification

The collision checking system supports two robot footprint representations:
- **Circular approximation**: Fast checking using a single radius
- **Polygon footprint**: Precise checking using the actual robot outline

---

## Architecture

```mermaid
graph TB
    subgraph "Costmap System"
        Costmap2D["Costmap2D<br/>(2D grid with costs)"]
        Footprint["Robot Footprint<br/>(polygon or radius)"]
    end
    
    subgraph "Collision Checking Implementations"
        GridCC["GridCollisionChecker<br/>(nav2_smac_planner)"]
        RPPCC["CollisionChecker<br/>(RPP controller)"]
        FootprintCC["FootprintCollisionChecker<br/>(base utility)"]
    end
    
    subgraph "Consumers"
        SmacPlanner["SMAC Planners<br/>(Hybrid/Lattice/2D)"]
        RPPController["Regulated Pure Pursuit<br/>Controller"]
        OtherControllers["Other Controllers"]
    end
    
    Costmap2D --> GridCC
    Costmap2D --> RPPCC
    Costmap2D --> FootprintCC
    Footprint --> GridCC
    Footprint --> RPPCC
    Footprint --> FootprintCC
    
    GridCC --> SmacPlanner
    RPPCC --> RPPController
    FootprintCC --> OtherControllers
    
    SmacPlanner -.queries during search.-> GridCC
    RPPController -.queries for trajectory.-> RPPCC
```

**Collision Checking Architecture**

Sources: [nav2_smac_planner/src/smac_planner_hybrid.cpp:258-262](), [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:65]()

---

## GridCollisionChecker

The `GridCollisionChecker` is used by SMAC planners for efficient grid-based collision checking during A* search. It pre-computes footprint costs and supports oriented collision checking.

### Key Features

| Feature | Description |
|---------|-------------|
| **Oriented Checking** | Checks collision at specific orientations (for hybrid/lattice planners) |
| **Footprint Caching** | Pre-computes footprint cells for all orientations |
| **Cost Thresholding** | Configurable thresholds for lethal and inscribed costs |
| **Traversal Checking** | Validates if a line between poses is collision-free |

### Initialization

```mermaid
graph LR
    Init["GridCollisionChecker<br/>Constructor"]
    SetFootprint["setFootprint()"]
    Precompute["Pre-compute footprint<br/>for all angles"]
    Ready["Ready for<br/>collision queries"]
    
    Init --> SetFootprint
    SetFootprint --> Precompute
    Precompute --> Ready
```

**GridCollisionChecker Initialization Flow**

The checker is initialized with the costmap, number of angle quantizations, and node reference:

```cpp
_collision_checker = GridCollisionChecker(_costmap_ros, _angle_quantizations, node);
_collision_checker.setFootprint(
  _costmap_ros->getRobotFootprint(),
  _costmap_ros->getUseRadius(),
  findCircumscribedCost(_costmap_ros));
```

Sources: [nav2_smac_planner/src/smac_planner_hybrid.cpp:258-262](), [nav2_smac_planner/include/nav2_smac_planner/collision_checker.hpp]()

### Collision Query Methods

The `GridCollisionChecker` provides several methods for collision checking:

| Method | Purpose | Use Case |
|--------|---------|----------|
| `inCollision()` | Check if a specific (x, y, theta) pose collides | Node expansion in search |
| `traverseFootprint()` | Check if line segment is collision-free | Motion primitive validation |
| `getCost()` | Get costmap value at pose | Cost-aware planning |
| `getCollisionCost()` | Get minimum cost in footprint | Footprint-based cost |

```mermaid
graph TB
    Query["Collision Query<br/>(x, y, theta)"]
    
    Decision1{Use radius<br/>or footprint?}
    
    RadiusCheck["Check single<br/>costmap cell"]
    FootprintCheck["Get pre-computed<br/>footprint for angle"]
    
    CheckCells["Check all cells<br/>in footprint"]
    
    Threshold{Cost ><br/>threshold?}
    
    Collision["Return<br/>COLLISION"]
    Free["Return<br/>FREE"]
    
    Query --> Decision1
    Decision1 -->|radius| RadiusCheck
    Decision1 -->|footprint| FootprintCheck
    RadiusCheck --> Threshold
    FootprintCheck --> CheckCells
    CheckCells --> Threshold
    Threshold -->|yes| Collision
    Threshold -->|no| Free
```

**GridCollisionChecker Query Process**

Sources: [nav2_smac_planner/src/collision_checker.cpp](), [nav2_smac_planner/include/nav2_smac_planner/collision_checker.hpp]()

### Integration with SMAC Planners

SMAC planners query the collision checker during node expansion:

```cpp
// In NodeHybrid::isNodeValid() or similar
if (!collision_checker->inCollision(x, y, theta, traverse_unknown)) {
  // Node is valid for expansion
  return true;
}
```

The checker is also used for:
- **Analytic expansion validation**: Checking if analytic solution paths are collision-free
- **Motion primitive validation**: Verifying each motion primitive doesn't collide
- **Cost-aware heuristics**: Using costmap costs to bias search

Sources: [nav2_smac_planner/src/node_hybrid.cpp](), [nav2_smac_planner/src/a_star.cpp]()

---

## CollisionChecker (RPP Controller)

The Regulated Pure Pursuit controller uses a specialized `CollisionChecker` class for trajectory collision detection and cost evaluation.

### Functionality

| Feature | Description |
|---------|-------------|
| **Trajectory Checking** | Projects robot motion forward and checks for collisions |
| **Cost at Pose** | Retrieves costmap cost at a specific pose |
| **Velocity-aware** | Considers velocity when checking collision imminence |
| **Lookahead Distance** | Configurable forward projection distance |

### Usage in RPP Controller

```mermaid
sequenceDiagram
    participant RPP as RPP Controller
    participant CC as CollisionChecker
    participant Costmap as Costmap2D
    
    RPP->>CC: costAtPose(x, y)
    CC->>Costmap: worldToMap(x, y)
    Costmap-->>CC: map coordinates
    CC->>Costmap: getCost(mx, my)
    Costmap-->>CC: cost value
    CC-->>RPP: cost
    
    Note over RPP: Use cost for velocity regulation
    
    RPP->>CC: isCollisionImminent(pose, vel, carrot_dist)
    CC->>CC: Project trajectory forward
    CC->>Costmap: Check footprint along trajectory
    Costmap-->>CC: collision detected?
    CC-->>RPP: collision imminent (bool)
    
    alt Collision Detected
        RPP->>RPP: Throw NoValidControl exception
    end
```

**CollisionChecker Usage in RPP Controller**

The controller uses collision checking in two main ways:

1. **Cost-based velocity regulation** (line 240 in regulated_pure_pursuit_controller.cpp):
```cpp
double pose_cost = collision_checker_->costAtPose(pose.pose.position.x, pose.pose.position.y);
applyConstraints(curvature, speed, pose_cost, transformed_plan, linear_vel, sign);
```

2. **Imminent collision detection** (line 290-294):
```cpp
if (params_->use_collision_detection &&
  collision_checker_->isCollisionImminent(pose, linear_vel, angular_vel, carrot_dist))
{
  throw nav2_core::NoValidControl("RegulatedPurePursuitController detected collision ahead!");
}
```

Sources: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:240](), [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:290-294](), [nav2_regulated_pure_pursuit_controller/include/nav2_regulated_pure_pursuit_controller/collision_checker.hpp]()

---

## FootprintCollisionChecker Base Utility

The `FootprintCollisionChecker` class in `nav2_costmap_2d` provides base functionality for footprint-based collision checking that other components can build upon.

### Core Operations

```mermaid
graph TB
    subgraph "Input"
        Footprint["Robot Footprint<br/>(vector of points)"]
        Pose["Robot Pose<br/>(x, y, theta)"]
        Costmap["Costmap2D"]
    end
    
    subgraph "Processing"
        Transform["transformFootprint()<br/>Rotate and translate<br/>footprint to pose"]
        Cells["Get cells occupied<br/>by transformed footprint"]
        Check["Check cost of<br/>each cell"]
    end
    
    subgraph "Output"
        Result["Collision Cost<br/>(max cost in footprint)"]
    end
    
    Footprint --> Transform
    Pose --> Transform
    Transform --> Cells
    Costmap --> Check
    Cells --> Check
    Check --> Result
```

**FootprintCollisionChecker Processing Flow**

### Key Methods

| Method | Purpose |
|--------|---------|
| `footprintCost()` | Get maximum cost within robot footprint at given pose |
| `lineCost()` | Get cost along a line segment |
| `pointCost()` | Get cost at a specific point |
| `worldToMap()` | Convert world coordinates to map coordinates |

### Footprint Transformation

The collision checker transforms the robot footprint from robot frame to world frame:

```
1. For each point (px, py) in footprint:
   - Rotate by robot orientation (theta)
   - Translate by robot position (x, y)
   - Result: (wx, wy) in world frame

2. Convert world coordinates to map cells

3. Check cost at each cell

4. Return maximum cost found
```

This ensures the footprint is properly positioned and oriented when checking collisions.

Sources: [nav2_costmap_2d/include/nav2_costmap_2d/footprint_collision_checker.hpp](), [nav2_costmap_2d/src/footprint_collision_checker.cpp]()

---

## Collision Checking Methods

### Footprint-based Checking

Footprint-based checking evaluates all cells occupied by the robot's polygon footprint:

```mermaid
graph LR
    subgraph "Robot Footprint"
        P1["Point 1"]
        P2["Point 2"]
        P3["Point 3"]
        P4["Point 4"]
        P1 --- P2 --- P3 --- P4 --- P1
    end
    
    subgraph "Rasterization"
        R1["Edge 1-2"]
        R2["Edge 2-3"]
        R3["Edge 3-4"]
        R4["Edge 4-1"]
        Fill["Fill interior"]
    end
    
    subgraph "Cost Check"
        C1["Cell 1: 0"]
        C2["Cell 2: 253"]
        C3["Cell 3: 0"]
        CN["Cell N: 100"]
        Max["Max = 253"]
    end
    
    P1 --> R1
    P2 --> R2
    P3 --> R3
    P4 --> R4
    R1 --> Fill
    R2 --> Fill
    R3 --> Fill
    R4 --> Fill
    Fill --> C1
    Fill --> C2
    Fill --> C3
    Fill --> CN
    C1 --> Max
    C2 --> Max
    C3 --> Max
    CN --> Max
```

**Footprint-based Collision Checking Process**

**Algorithm:**
1. Transform footprint vertices to world frame
2. Rasterize polygon to get all occupied cells
3. Query costmap cost for each cell
4. Return maximum cost (or true/false based on threshold)

**Advantages:**
- Accurate for complex robot shapes
- Considers entire robot outline

**Disadvantages:**
- Computationally more expensive than circular approximation
- Requires rasterization of polygon

Sources: [nav2_costmap_2d/src/footprint_collision_checker.cpp](), [nav2_costmap_2d/include/nav2_costmap_2d/footprint.hpp]()

### Circular Approximation

For faster collision checking, robots can be approximated as a circle:

```mermaid
graph TB
    Query["Query pose<br/>(x, y, theta)"]
    Convert["Convert to<br/>map coordinates"]
    Radius["Use robot_radius<br/>parameter"]
    Check["Check single cell<br/>at robot center"]
    Threshold{Cost ><br/>threshold?}
    Collision["COLLISION"]
    Free["FREE"]
    
    Query --> Convert
    Convert --> Radius
    Radius --> Check
    Check --> Threshold
    Threshold -->|yes| Collision
    Threshold -->|no| Free
```

**Circular Approximation Collision Checking**

**Algorithm:**
1. Convert (x, y) to map coordinates
2. Check cost at center cell
3. Compare against threshold

**Advantages:**
- Very fast (single cell lookup)
- Simple implementation

**Disadvantages:**
- Over-conservative for elongated robots
- Less accurate than footprint checking

**Configuration:**
- Set `robot_radius` parameter in costmap configuration
- Checker automatically uses circular approximation when `use_radius=true`

Sources: [nav2_costmap_2d/src/costmap_2d_ros.cpp:416-417](), [nav2_smac_planner/src/smac_planner_hybrid.cpp:259-261]()

### Line-based Traversal Checking

Some collision checkers support verifying that a line segment (motion primitive) is collision-free:

```mermaid
graph LR
    Start["Start Pose<br/>(x0, y0)"]
    End["End Pose<br/>(x1, y1)"]
    Bresenham["Bresenham's Line<br/>Algorithm"]
    Cells["Cells along line:<br/>C1, C2, ..., CN"]
    Check["Check each<br/>cell cost"]
    Result{All costs<br/>< threshold?}
    Valid["Motion VALID"]
    Invalid["Motion INVALID"]
    
    Start --> Bresenham
    End --> Bresenham
    Bresenham --> Cells
    Cells --> Check
    Check --> Result
    Result -->|yes| Valid
    Result -->|no| Invalid
```

**Line-based Traversal Checking**

This is used by planners to validate motion primitives before expanding nodes.

**Algorithm:**
1. Use Bresenham's line algorithm to get cells between start and end
2. Check cost at each cell
3. If any cell exceeds threshold, motion is invalid

Sources: [nav2_smac_planner/src/collision_checker.cpp](), [nav2_util/include/nav2_util/raytrace_line_2d.hpp]()

---

## Integration with Costmap System

Collision checkers rely on the costmap's cost representation:

### Cost Value Interpretation

| Cost Value | Meaning | Collision Status |
|------------|---------|------------------|
| 0 | `FREE_SPACE` | No collision |
| 1-252 | Proximity to obstacle | Depends on threshold |
| 253 | `INSCRIBED_INFLATED_OBSTACLE` | Within robot radius | Collision |
| 254 | `LETHAL_OBSTACLE` | Actual obstacle | Collision |
| 255 | `NO_INFORMATION` | Unknown | Depends on `allow_unknown` |

### Threshold Configuration

Different collision checkers use different thresholds:

**SMAC Planners:**
- `max_cost_threshold`: Maximum allowed cost for valid poses (default: 253)
- Poses with cost ≥ threshold are considered in collision

**RPP Controller:**
- Uses cost for velocity regulation rather than binary collision
- `inflation_cost_scaling_factor` affects cost gradient

**Configuration Example:**
```yaml
GridCollisionChecker:
  cost_travel_multiplier: 2.0  # Weight for cost in planning
  
RPPController:
  use_cost_regulated_linear_velocity_scaling: true
  cost_scaling_dist: 0.6  # Distance for cost-based slowdown
  cost_scaling_gain: 1.0  # Gain for cost penalty
```

Sources: [nav2_smac_planner/src/collision_checker.cpp](), [nav2_regulated_pure_pursuit_controller/src/parameter_handler.cpp](), [nav2_costmap_2d/include/nav2_costmap_2d/cost_values.hpp]()

---

## Collision Checking in Action

### Planning Phase

```mermaid
sequenceDiagram
    participant Planner as SMAC Planner
    participant AStar as A* Algorithm
    participant Node as NodeHybrid/NodeLattice
    participant GridCC as GridCollisionChecker
    participant Costmap as Costmap2D
    
    Planner->>AStar: createPlan(start, goal)
    AStar->>AStar: Add start to open set
    
    loop Until goal reached
        AStar->>AStar: Pop node with lowest f-cost
        AStar->>Node: getNeighbors()
        Node-->>AStar: List of neighbor poses
        
        loop For each neighbor
            AStar->>GridCC: inCollision(x, y, theta)
            GridCC->>Costmap: Get footprint cells
            Costmap-->>GridCC: Cell costs
            GridCC->>GridCC: Check max cost
            GridCC-->>AStar: collision status
            
            alt Not in collision
                AStar->>AStar: Add to open set
            else In collision
                AStar->>AStar: Skip neighbor
            end
        end
    end
    
    AStar-->>Planner: Collision-free path
```

**Collision Checking During Planning**

Sources: [nav2_smac_planner/src/a_star.cpp](), [nav2_smac_planner/src/node_hybrid.cpp]()

### Control Phase

```mermaid
sequenceDiagram
    participant Controller as RPP Controller
    participant CC as CollisionChecker
    participant Robot as Robot
    
    loop Control loop at 20Hz
        Controller->>Controller: Transform path to base frame
        Controller->>Controller: Find lookahead point
        Controller->>Controller: Compute curvature
        
        Controller->>CC: costAtPose(current_pose)
        CC-->>Controller: pose_cost
        
        Controller->>Controller: Apply velocity constraints<br/>based on pose_cost
        
        Controller->>CC: isCollisionImminent(pose, vel, dist)
        CC->>CC: Project trajectory forward
        CC->>CC: Check footprint along trajectory
        CC-->>Controller: collision_imminent
        
        alt No collision
            Controller->>Robot: Publish cmd_vel
        else Collision imminent
            Controller->>Controller: Throw exception
            Controller->>Robot: Publish zero velocity
        end
    end
```

**Collision Checking During Path Following**

Sources: [nav2_regulated_pure_pursuit_controller/src/regulated_pure_pursuit_controller.cpp:161-311]()

---

## Performance Considerations

### Optimization Techniques

| Technique | Description | Used By |
|-----------|-------------|---------|
| **Footprint Caching** | Pre-compute footprint cells for all orientations | GridCollisionChecker |
| **Lazy Evaluation** | Only check collision when necessary | All checkers |
| **Circular Approximation** | Use radius instead of footprint | Configurable option |
| **Downsampled Checking** | Check at coarser resolution during search | SMAC Planners |
| **Early Termination** | Stop checking once lethal cost found | All checkers |

### Trade-offs

**Accuracy vs Speed:**
- Footprint checking: More accurate, slower
- Circular approximation: Less accurate, faster
- Recommendation: Use circular for fast replanning, footprint for final validation

**Resolution vs Memory:**
- High angle quantization (e.g., 72 bins): More memory for cached footprints, smoother paths
- Low angle quantization (e.g., 16 bins): Less memory, but more constrained motion

Sources: [nav2_smac_planner/include/nav2_smac_planner/collision_checker.hpp](), [nav2_regulated_pure_pursuit_controller/README.md]()

---

## Related Components

Collision checking integrates with several other Navigation2 systems:

- **[Costmap Layers](#2.2.1)**: Provide the underlying cost data for collision checking
- **[Global Path Planning](#2.4)**: Use collision checking during search
- **[Local Path Control](#2.5)**: Use collision checking for trajectory validation
- **[Recovery Behaviors](#2.6)**: Triggered when collision checking fails

The collision checking system is a critical bridge between the abstract costmap representation and the concrete decision-making of planners and controllers, enabling safe and reliable autonomous navigation.

---

