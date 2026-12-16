<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page NavFn Planner · fetched 2026-11-19 -->

# NavFn Planner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_behavior_tree/test/plugins/action/test_back_up_action.cpp](nav2_behavior_tree/test/plugins/action/test_back_up_action.cpp)
- [nav2_behavior_tree/test/plugins/action/test_compute_path_to_pose_action.cpp](nav2_behavior_tree/test/plugins/action/test_compute_path_to_pose_action.cpp)
- [nav2_behavior_tree/test/plugins/action/test_drive_on_heading_action.cpp](nav2_behavior_tree/test/plugins/action/test_drive_on_heading_action.cpp)
- [nav2_behavior_tree/test/plugins/action/test_follow_path_action.cpp](nav2_behavior_tree/test/plugins/action/test_follow_path_action.cpp)
- [nav2_behavior_tree/test/plugins/action/test_navigate_to_pose_action.cpp](nav2_behavior_tree/test/plugins/action/test_navigate_to_pose_action.cpp)
- [nav2_behavior_tree/test/plugins/action/test_spin_action.cpp](nav2_behavior_tree/test/plugins/action/test_spin_action.cpp)
- [nav2_behavior_tree/test/plugins/action/test_wait_action.cpp](nav2_behavior_tree/test/plugins/action/test_wait_action.cpp)
- [nav2_navfn_planner/CMakeLists.txt](nav2_navfn_planner/CMakeLists.txt)
- [nav2_navfn_planner/global_planner_plugin.xml](nav2_navfn_planner/global_planner_plugin.xml)
- [nav2_navfn_planner/include/nav2_navfn_planner/navfn.hpp](nav2_navfn_planner/include/nav2_navfn_planner/navfn.hpp)
- [nav2_navfn_planner/include/nav2_navfn_planner/navfn_planner.hpp](nav2_navfn_planner/include/nav2_navfn_planner/navfn_planner.hpp)
- [nav2_navfn_planner/package.xml](nav2_navfn_planner/package.xml)
- [nav2_navfn_planner/src/navfn.cpp](nav2_navfn_planner/src/navfn.cpp)
- [nav2_navfn_planner/src/navfn_planner.cpp](nav2_navfn_planner/src/navfn_planner.cpp)
- [nav2_navfn_planner/test/CMakeLists.txt](nav2_navfn_planner/test/CMakeLists.txt)
- [nav2_navfn_planner/test/test_dynamic_parameters.cpp](nav2_navfn_planner/test/test_dynamic_parameters.cpp)
- [nav2_planner/include/nav2_planner/planner_server.hpp](nav2_planner/include/nav2_planner/planner_server.hpp)
- [nav2_planner/src/planner_server.cpp](nav2_planner/src/planner_server.cpp)

</details>



The NavFn Planner is a global path planning plugin for the Navigation2 framework. It generates optimal paths from a start position to a goal position using either Dijkstra's algorithm or A* search on a 2D costmap. This planner is derived from the original ROS1 NavFn implementation and provides a robust solution for finding routes through both known and unknown environments.

For information about the overall path planning system, see [Path Planning](#2.4).

## Architecture

The NavFn Planner is implemented as a plugin for the Navigation2 global planning framework and follows the Nav2 component lifecycle model.

```mermaid
classDiagram
    class nav2_core_GlobalPlanner {
        <<Interface>>
        +configure()
        +cleanup()
        +activate()
        +deactivate()
        +createPlan()
    }
    
    class NavfnPlanner {
        -unique_ptr~NavFn~ planner_
        -Costmap2D* costmap_
        -shared_ptr~tf2_ros_Buffer~ tf_
        -bool use_astar_
        -bool allow_unknown_
        -bool use_final_approach_orientation_
        -double tolerance_
        -WeakPtr node_
        -OnSetParametersCallbackHandle dyn_params_handler_
        +configure()
        +cleanup()
        +activate()
        +deactivate()
        +createPlan()
        -makePlan()
        -getPlanFromPotential()
        -smoothApproachToGoal()
        -getPointPotential()
        -worldToMap()
        -mapToWorld()
        -clearRobotCell()
        -isPlannerOutOfDate()
        -dynamicParametersCallback()
    }
    
    class NavFn {
        -float* potarr
        -unsigned char* costarr
        -float* pathx
        -float* pathy
        +setNavArr()
        +setCostmap()
        +calcNavFnDijkstra()
        +calcNavFnAstar()
        +calcPath()
        +getPathX()
        +getPathY()
        +getPathLen()
    }
    
    nav2_core_GlobalPlanner <|-- NavfnPlanner
    NavfnPlanner *-- NavFn
```

Sources: [nav2_navfn_planner/include/nav2_navfn_planner/navfn_planner.hpp:39-236](), [nav2_navfn_planner/src/navfn_planner.cpp:50-555]()

The NavFn Planner consists of two main components:

1. **NavfnPlanner**: The main planner class that implements the `nav2_core::GlobalPlanner` interface, handles integration with Nav2, and provides the high-level planning functionality.

2. **NavFn**: The core navigation function implementation that maintains the potential field arrays, implements the search algorithms, and extracts paths from the potential field.

## Integration with Navigation2

The NavFn Planner integrates with the Navigation2 framework as follows:

```mermaid
sequenceDiagram
    participant BT as "BehaviorTree Navigator"
    participant PS as "Planner Server"
    participant NP as "NavfnPlanner"
    participant NF as "NavFn"
    participant CM as "Costmap2D"
    
    BT->>PS: ComputePathToPose action
    PS->>NP: createPlan(start, goal, cancel_checker)
    NP->>NP: worldToMap(start)
    NP->>NP: worldToMap(goal)
    NP->>NP: isPlannerOutOfDate()
    NP->>NF: setNavArr(nx, ny)
    NP->>NP: makePlan(start, goal, tolerance, cancel_checker)
    NP->>NP: clearRobotCell(mx, my)
    NP->>NF: setCostmap(costmap, true, allow_unknown)
    NP->>NF: setStart(map_goal)
    NP->>NF: setGoal(map_start)
    
    alt use_astar = true
        NP->>NF: calcNavFnAstar(cancel_checker)
    else use_astar = false
        NP->>NF: calcNavFnDijkstra(cancel_checker, true)
    end
    
    NP->>NP: getPointPotential(goal)
    NP->>NP: getPlanFromPotential(best_pose, plan)
    NP->>NF: calcPath(max_cycles)
    NF-->>NP: getPathX(), getPathY(), getPathLen()
    NP->>NP: smoothApproachToGoal(best_pose, plan)
    NP-->>PS: nav_msgs::Path
    PS-->>BT: Path response
```

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:134-204](), [nav2_navfn_planner/src/navfn_planner.cpp:218-349]()

## Configuration Parameters

The NavFn Planner can be configured with the following parameters:

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tolerance` | double | 0.5 | The tolerance in meters for reaching the goal. If the goal is occupied, the planner will attempt to find a nearby free point within this radius. |
| `use_astar` | bool | false | Whether to use A* search (true) or Dijkstra's algorithm (false). A* is generally faster but may not always find the optimal path. |
| `allow_unknown` | bool | true | Whether to allow planning through unknown space in the costmap. |
| `use_final_approach_orientation` | bool | false | Whether to set the orientation of the final pose in the path based on the approach direction instead of using the goal orientation. |

These parameters can be set in the Navigation2 configuration file and can also be dynamically adjusted at runtime using the ROS 2 parameter system. The planner registers a dynamic parameter callback in the `activate()` method that handles parameter updates during runtime.

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:83-92](), [nav2_navfn_planner/src/navfn_planner.cpp:523-549](), [nav2_navfn_planner/src/navfn_planner.cpp:107-109]()

## Working Mechanism

### Potential Field Generation

The NavFn Planner uses a grid-based approach for path planning. It creates a "potential field" where the goal has the lowest potential and obstacles have high potential. The planning algorithms work by propagating a wavefront from the goal to the start, computing the potential values for each cell in the grid.

```mermaid
flowchart TB
    subgraph "NavFn Planning Process"
        A["Initialize Potential Field\npotarr[goal] = 0"]
        B["Set High Potential for Obstacles\ncostarr from costmap"]
        C["Propagate Potential\nFrom Goal to Start"]
        D["Extract Path\nFrom Start to Goal"]
        E["Smooth Path"]
        
        A --> B
        B --> C
        C --> D
        D --> E
    end
    
    subgraph "Potential Propagation Methods"
        C --> C1["Dijkstra's Algorithm\n(breadth-first)"]
        C --> C2["A* Algorithm\n(best-first with heuristic)"]
    end
```

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:269-273](), [nav2_navfn_planner/src/navfn_planner.cpp:244-252]()

The planner creates a navigation function (potential field) where:
- The goal cell has a potential of 0
- Lethal obstacle cells have a potential of POT_HIGH (1.0e10)
- Free cells have potentials that increase with distance from the goal

Two propagation methods are available:
1. **Dijkstra's Algorithm**: A breadth-first approach that finds the shortest path but explores all cells within range.
2. **A* Algorithm**: A best-first approach that uses a Euclidean distance heuristic to guide the search toward the start, which is typically faster.

### Path Extraction

Once the potential field is generated, the path is extracted by following the gradient of the potential field from the start position to the goal:

```mermaid
flowchart LR
    A["Start Position"] --> B["Calculate Gradient\nat Current Position"]
    B --> C["Move in Direction\nof Steepest Descent"]
    C --> D{"Near Goal?"}
    D -- "No" --> B
    D -- "Yes" --> E["Goal Position"]
    
    subgraph "Gradient Calculation"
        F["Calculate Potential Differences\nBetween Neighboring Cells"]
        G["Normalize Gradient Vector"]
        F --> G
    end
```

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:375-433](), [nav2_navfn_planner/src/navfn_planner.cpp:400-414]()

The path extraction works by:
1. Starting at the start cell
2. Computing the gradient (direction of steepest descent) at the current cell
3. Moving a small step in the direction of the gradient
4. Repeating until the goal is reached

Special case handling is implemented for:
- Oscillation detection and correction
- Handling potential field boundaries
- Ensuring path continuity

### Path Smoothing

After extraction, the path is smoothed to remove artifacts caused by the grid-based planning:

```mermaid
flowchart TB
    A["Raw Path from\nPotential Field"] --> B["Check Last Pose\nVs Second-to-Last Pose"]
    B --> C{"Last Pose Farther\nfrom Second-to-Last\nThan Goal?"}
    C -- "Yes" --> D["Replace Last Pose\nWith Goal Pose"]
    C -- "No" --> E["Add Goal Pose\nto Path"]
    
    subgraph "Final Orientation Handling"
        F{"use_final_approach_orientation\n= true?"}
        F -- "Yes" --> G["Set Final Pose Orientation\nBased on Approach Direction"]
        F -- "No" --> H["Keep Goal Orientation"]
    end
    
    E --> F
    D --> F
```

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:351-373](), [nav2_navfn_planner/src/navfn_planner.cpp:315-340]()

## Usage Example

The NavFn Planner is typically used through the Nav2 Planner Server component. However, here's how it's used within the Navigation2 system:

1. A client (like the BehaviorTree Navigator) sends a `ComputePathToPose` action to the Planner Server
2. The Planner Server calls the NavFn Planner's `createPlan` method
3. The NavFn Planner generates a path and returns it to the Planner Server
4. The Planner Server returns the path to the client

This planner is registered as a plugin through the `pluginlib` system. The plugin is exported at the end of the source file using the `PLUGINLIB_EXPORT_CLASS` macro:

```cpp
PLUGINLIB_EXPORT_CLASS(nav2_navfn_planner::NavfnPlanner, nav2_core::GlobalPlanner)
```

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:553-554](), [nav2_navfn_planner/CMakeLists.txt:48]()

## Error Handling

The NavFn Planner implements robust error handling for several conditions:

1. **Start or Goal Out of Bounds**: Throws exceptions if the start or goal positions are outside the costmap.
2. **Goal in Obstacle**: Throws an exception if the goal is in a lethal obstacle and the tolerance is 0.
3. **No Valid Path**: Attempts to find paths to nearby points within tolerance if the goal is unreachable.
4. **Cancellation Support**: Includes regular checks for cancellation requests.

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:143-159](), [nav2_navfn_planner/src/navfn_planner.cpp:282-308]()

## Implementation Details

The NavFn Planner implements the `nav2_core::GlobalPlanner` interface and follows the Nav2 lifecycle pattern:

- **Configure**: Sets up the planner with parameters and initializes the NavFn object.
- **Activate**: Sets up dynamic parameter handling.
- **Deactivate**: Removes dynamic parameter handling.
- **Cleanup**: Releases resources.
- **CreatePlan**: The main planning function that generates a path from start to goal.

The planner also provides helper functions for coordinate transformations, potential field querying, and path extraction.

Sources: [nav2_navfn_planner/src/navfn_planner.cpp:62-132](), [nav2_navfn_planner/src/navfn_planner.cpp:218-433]()

---

