<!-- source: DeepWiki mcp.deepwiki.com · repo ros-navigation/navigation2 · extra page SMAC Planner Family · fetched 2026-11-19 -->

# SMAC Planner Family

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [nav2_smac_planner/CMakeLists.txt](nav2_smac_planner/CMakeLists.txt)
- [nav2_smac_planner/README.md](nav2_smac_planner/README.md)
- [nav2_smac_planner/include/nav2_smac_planner/a_star.hpp](nav2_smac_planner/include/nav2_smac_planner/a_star.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/analytic_expansion.hpp](nav2_smac_planner/include/nav2_smac_planner/analytic_expansion.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/goal_manager.hpp](nav2_smac_planner/include/nav2_smac_planner/goal_manager.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/node_2d.hpp](nav2_smac_planner/include/nav2_smac_planner/node_2d.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/node_basic.hpp](nav2_smac_planner/include/nav2_smac_planner/node_basic.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/node_hybrid.hpp](nav2_smac_planner/include/nav2_smac_planner/node_hybrid.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/node_lattice.hpp](nav2_smac_planner/include/nav2_smac_planner/node_lattice.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/smac_planner_2d.hpp](nav2_smac_planner/include/nav2_smac_planner/smac_planner_2d.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/smac_planner_hybrid.hpp](nav2_smac_planner/include/nav2_smac_planner/smac_planner_hybrid.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/smac_planner_lattice.hpp](nav2_smac_planner/include/nav2_smac_planner/smac_planner_lattice.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/smoother.hpp](nav2_smac_planner/include/nav2_smac_planner/smoother.hpp)
- [nav2_smac_planner/include/nav2_smac_planner/types.hpp](nav2_smac_planner/include/nav2_smac_planner/types.hpp)
- [nav2_smac_planner/src/a_star.cpp](nav2_smac_planner/src/a_star.cpp)
- [nav2_smac_planner/src/analytic_expansion.cpp](nav2_smac_planner/src/analytic_expansion.cpp)
- [nav2_smac_planner/src/node_2d.cpp](nav2_smac_planner/src/node_2d.cpp)
- [nav2_smac_planner/src/node_hybrid.cpp](nav2_smac_planner/src/node_hybrid.cpp)
- [nav2_smac_planner/src/node_lattice.cpp](nav2_smac_planner/src/node_lattice.cpp)
- [nav2_smac_planner/src/smac_planner_2d.cpp](nav2_smac_planner/src/smac_planner_2d.cpp)
- [nav2_smac_planner/src/smac_planner_hybrid.cpp](nav2_smac_planner/src/smac_planner_hybrid.cpp)
- [nav2_smac_planner/src/smac_planner_lattice.cpp](nav2_smac_planner/src/smac_planner_lattice.cpp)
- [nav2_smac_planner/src/smoother.cpp](nav2_smac_planner/src/smoother.cpp)
- [nav2_smac_planner/test/test_a_star.cpp](nav2_smac_planner/test/test_a_star.cpp)
- [nav2_smac_planner/test/test_goal_manager.cpp](nav2_smac_planner/test/test_goal_manager.cpp)
- [nav2_smac_planner/test/test_node2d.cpp](nav2_smac_planner/test/test_node2d.cpp)
- [nav2_smac_planner/test/test_nodehybrid.cpp](nav2_smac_planner/test/test_nodehybrid.cpp)
- [nav2_smac_planner/test/test_nodelattice.cpp](nav2_smac_planner/test/test_nodelattice.cpp)
- [nav2_smac_planner/test/test_smac_2d.cpp](nav2_smac_planner/test/test_smac_2d.cpp)
- [nav2_smac_planner/test/test_smac_hybrid.cpp](nav2_smac_planner/test/test_smac_hybrid.cpp)
- [nav2_smac_planner/test/test_smac_lattice.cpp](nav2_smac_planner/test/test_smac_lattice.cpp)
- [nav2_smac_planner/test/test_smoother.cpp](nav2_smac_planner/test/test_smoother.cpp)
- [nav2_smoother/CMakeLists.txt](nav2_smoother/CMakeLists.txt)
- [nav2_smoother/README.md](nav2_smoother/README.md)
- [nav2_smoother/include/nav2_smoother/savitzky_golay_smoother.hpp](nav2_smoother/include/nav2_smoother/savitzky_golay_smoother.hpp)
- [nav2_smoother/include/nav2_smoother/simple_smoother.hpp](nav2_smoother/include/nav2_smoother/simple_smoother.hpp)
- [nav2_smoother/package.xml](nav2_smoother/package.xml)
- [nav2_smoother/plugins.xml](nav2_smoother/plugins.xml)
- [nav2_smoother/src/savitzky_golay_smoother.cpp](nav2_smoother/src/savitzky_golay_smoother.cpp)
- [nav2_smoother/src/simple_smoother.cpp](nav2_smoother/src/simple_smoother.cpp)
- [nav2_smoother/test/CMakeLists.txt](nav2_smoother/test/CMakeLists.txt)
- [nav2_smoother/test/test_savitzky_golay_smoother.cpp](nav2_smoother/test/test_savitzky_golay_smoother.cpp)
- [nav2_smoother/test/test_simple_smoother.cpp](nav2_smoother/test/test_simple_smoother.cpp)
- [nav2_util/include/nav2_util/smoother_utils.hpp](nav2_util/include/nav2_util/smoother_utils.hpp)

</details>



This document covers the SMAC (Semantic Motion and Acquisition Cost) planner family within the Navigation2 framework. The SMAC planner family provides three distinct global planner plugins that use optimized A*-based search algorithms with different motion models and search spaces. For information about the planner server infrastructure that loads these plugins, see [Planner Server](#2.4.1). For path smoothing capabilities, see [Path Smoothing](#2.4.4).

## Purpose and Scope

The SMAC planner family consists of three planner plugin implementations:

- **`SmacPlannerHybrid`**: Implements Hybrid-A* for SE2 planning with kinematic constraints (Dubin and Reeds-Shepp motion models)
- **`SmacPlannerLattice`**: Implements State Lattice planning with pre-computed motion primitives
- **`SmacPlanner2D`**: Implements cost-aware grid-based A* for holonomic robots

All three planners share a common templated A* algorithm core but differ in their node types, motion models, and collision checking strategies. This architecture enables code reuse while supporting diverse robot types from differential-drive to car-like vehicles.

Sources: [nav2_smac_planner/README.md:1-49]()

## Planner Variants Overview

The three planner variants serve different robot types and planning requirements:

| Planner | Motion Model | Search Space | Collision Checking | Primary Use Case |
|---------|--------------|--------------|-------------------|------------------|
| `SmacPlannerHybrid` | Dubin, Reeds-Shepp | SE2 (x, y, θ) | Oriented footprint | Car-like, ackermann, legged robots |
| `SmacPlannerLattice` | State Lattice (configurable) | SE2 (x, y, θ) | Oriented footprint | Arbitrary shaped robots with complex kinematics |
| `SmacPlanner2D` | Moore (8-connected) | R2 (x, y) | Circular radius | Circular differential/omnidirectional robots |

### SmacPlannerHybrid

The `SmacPlannerHybrid` plugin implements the Hybrid-A* algorithm for planning kinematically feasible paths. It uses continuous pose representations (x, y, θ) with motion primitives based on either Dubin or Reeds-Shepp curves.

**Key characteristics:**
- Minimum turning radius constraint enforcement
- Support for forward-only (Dubin) or bidirectional (Reeds-Shepp) motion
- Analytic expansion using OMPL's motion primitive libraries
- Cost-aware search with obstacle heuristics

The plugin class is `nav2_smac_planner::SmacPlannerHybrid`, implementing the `nav2_core::GlobalPlanner` interface.

Sources: [nav2_smac_planner/src/smac_planner_hybrid.cpp:33-307](), [nav2_smac_planner/include/nav2_smac_planner/smac_planner_hybrid.hpp:40-152]()

### SmacPlannerLattice

The `SmacPlannerLattice` plugin implements State Lattice planning using pre-computed motion primitives loaded from JSON files. This enables custom motion models tailored to specific robot capabilities.

**Key characteristics:**
- Configurable motion primitives via JSON lattice files
- Support for ackermann, legged, differential, and omnidirectional primitives
- Optional reverse expansion for greater flexibility
- Pure rotation primitives with adjustable penalties

The plugin class is `nav2_smac_planner::SmacPlannerLattice`, with primitives defined in lattice files at resolution-specific directories.

Sources: [nav2_smac_planner/src/smac_planner_lattice.cpp:32-267](), [nav2_smac_planner/src/node_lattice.cpp:49-116]()

### SmacPlanner2D

The `SmacPlanner2D` plugin implements a cost-aware grid-based A* for holonomic robots that can be approximated with circular footprints.

**Key characteristics:**
- 8-connected grid search (Moore neighborhood)
- Cost travel multiplier for steering toward low-cost regions
- Simpler configuration with no heading dimension
- Faster planning for small robots in large spaces

The plugin class is `nav2_smac_planner::SmacPlanner2D`, using the `Node2D` node type.

Sources: [nav2_smac_planner/src/smac_planner_2d.cpp:32-156]()

## Templated A* Architecture

All three planners share a common templated A* search algorithm that abstracts the search logic from the specific node representation. This design enables code reuse while supporting different search spaces.

```mermaid
graph TB
    subgraph "Planner Plugins (nav2_core::GlobalPlanner)"
        SmacPlannerHybrid["SmacPlannerHybrid"]
        SmacPlannerLattice["SmacPlannerLattice"]
        SmacPlanner2D["SmacPlanner2D"]
    end
    
    subgraph "Templated A* Core"
        AStarAlgorithm["AStarAlgorithm&lt;NodeT&gt;<br/>• createPath()<br/>• setStart()/setGoal()<br/>• initialize()"]
        NodeQueue["NodeQueue<br/>(priority_queue)"]
        Graph["Graph<br/>(robin_hood::unordered_node_map)"]
    end
    
    subgraph "Node Types (Templates)"
        NodeHybrid["NodeHybrid<br/>SE2 search space<br/>• getNeighbors()<br/>• getTraversalCost()<br/>• getHeuristicCost()"]
        NodeLattice["NodeLattice<br/>State lattice space<br/>• getNeighbors()<br/>• getTraversalCost()<br/>• getHeuristicCost()"]
        Node2D["Node2D<br/>Grid search space<br/>• getNeighbors()<br/>• getTraversalCost()<br/>• getHeuristicCost()"]
    end
    
    subgraph "Motion Tables"
        HybridMotionTable["HybridMotionTable<br/>• initDubin()<br/>• initReedsShepp()<br/>• getProjections()"]
        LatticeMotionTable["LatticeMotionTable<br/>• initMotionModel()<br/>• getMotionPrimitives()"]
    end
    
    SmacPlannerHybrid -->|"instantiates<br/>AStarAlgorithm&lt;NodeHybrid&gt;"| AStarAlgorithm
    SmacPlannerLattice -->|"instantiates<br/>AStarAlgorithm&lt;NodeLattice&gt;"| AStarAlgorithm
    SmacPlanner2D -->|"instantiates<br/>AStarAlgorithm&lt;Node2D&gt;"| AStarAlgorithm
    
    AStarAlgorithm -->|uses| NodeQueue
    AStarAlgorithm -->|uses| Graph
    
    NodeHybrid -->|uses| HybridMotionTable
    NodeLattice -->|uses| LatticeMotionTable
    
    AStarAlgorithm -.templated on.-> NodeHybrid
    AStarAlgorithm -.templated on.-> NodeLattice
    AStarAlgorithm -.templated on.-> Node2D
```

### Template Instantiation

The `AStarAlgorithm` class is templated on the node type:

```cpp
template<typename NodeT>
class AStarAlgorithm
```

Each planner instantiates it with the appropriate node type:
- `AStarAlgorithm<NodeHybrid>` for Hybrid-A*
- `AStarAlgorithm<NodeLattice>` for State Lattice
- `AStarAlgorithm<Node2D>` for 2D grid search

The template requirements are that each `NodeT` must provide:
- `getNeighbors()`: Expansion function
- `getTraversalCost()`: Edge cost computation
- `getHeuristicCost()`: Heuristic to goal
- `isNodeValid()`: Collision checking
- `backtracePath()`: Path reconstruction

Sources: [nav2_smac_planner/include/nav2_smac_planner/a_star.hpp:46-73](), [nav2_smac_planner/src/a_star.cpp:33-50, 574-578]()

## Motion Models and Node Types

Each node type implements a different search space and motion model, determining how the robot can move between states.

### NodeHybrid Motion Models

`NodeHybrid` supports two motion models via the `HybridMotionTable`:

**Dubin Model** (Forward-only):
- 3 motion primitives: forward, left turn, right turn
- Enforces minimum turning radius
- Additional interpolated primitives if `allow_primitive_interpolation` is enabled

**Reeds-Shepp Model** (Bidirectional):
- 6 motion primitives: forward, forward-left, forward-right, reverse, reverse-left, reverse-right
- Supports both forward and backward motion
- Additional interpolated primitives if enabled

```mermaid
graph LR
    subgraph "NodeHybrid"
        Node["Current Node<br/>(x, y, θ)"]
    end
    
    subgraph "HybridMotionTable"
        MotionModel["MotionModel<br/>DUBIN or REEDS_SHEPP"]
        Projections["Motion Primitives<br/>Δx, Δy, Δθ"]
        DeltaCache["Precomputed Deltas<br/>delta_xs, delta_ys<br/>per heading bin"]
    end
    
    subgraph "OMPL Integration"
        StateSpace["ompl::base::StateSpace<br/>DubinsStateSpace or<br/>ReedsSheppStateSpace"]
    end
    
    Node -->|"getProjections()"| HybridMotionTable
    HybridMotionTable -->|uses| Projections
    HybridMotionTable -->|"caches"| DeltaCache
    HybridMotionTable -->|"analytic expansion"| StateSpace
    
    Projections -->|"3 (Dubin) or<br/>6 (Reeds-Shepp)"| Neighbors["Neighbor Nodes"]
```

The motion primitives are computed based on the minimum turning radius and angle quantization. For a turning radius `R` and angle increment `θ`:
- `Δx = R * sin(θ)`
- `Δy = R - R * cos(θ)`
- Travel cost accounts for arc length

Sources: [nav2_smac_planner/src/node_hybrid.cpp:55-177, 182-298](), [nav2_smac_planner/include/nav2_smac_planner/node_hybrid.hpp:54-137]()

### NodeLattice Motion Primitives

`NodeLattice` uses pre-computed motion primitives loaded from JSON lattice files. Each primitive specifies a trajectory from one discrete state to another.

**Lattice File Structure:**
- `lattice_metadata`: Number of headings, turning radius, resolution
- `primitives`: Array of motion primitives, each with:
  - `start_angle`, `end_angle`: Heading bins
  - `poses`: Array of intermediate poses (x, y, θ)
  - `trajectory_length`, `arc_length`: Geometric properties

The lattice table is indexed by current heading, returning all primitives starting from that heading.

Sources: [nav2_smac_planner/src/node_lattice.cpp:49-116, 150-162](), [nav2_smac_planner/test/test_nodelattice.cpp:30-86]()

### Node2D Grid Connectivity

`Node2D` uses 8-connected grid search with Moore neighborhood:

```mermaid
graph TB
    subgraph "8-Connected Neighbors"
        C["Current<br/>(x, y)"]
        N1["(x, y+1)"]
        N2["(x+1, y+1)"]
        N3["(x+1, y)"]
        N4["(x+1, y-1)"]
        N5["(x, y-1)"]
        N6["(x-1, y-1)"]
        N7["(x-1, y)"]
        N8["(x-1, y+1)"]
    end
    
    C -.cost=1.0.-> N1
    C -.cost=1.0.-> N3
    C -.cost=1.0.-> N5
    C -.cost=1.0.-> N7
    C -.cost=√2.-> N2
    C -.cost=√2.-> N4
    C -.cost=√2.-> N6
    C -.cost=√2.-> N8
```

Diagonal moves have cost `√2`, cardinal moves have cost `1.0`. The `cost_travel_multiplier` parameter scales costs based on costmap values to steer toward low-cost regions.

Sources: [nav2_smac_planner/include/nav2_smac_planner/node_2d.hpp:85-181]()

## Search Algorithm Flow

The core search algorithm follows the standard A* pattern with optimizations specific to navigation planning.

```mermaid
flowchart TD
    Start["createPath() called"] --> Init["Initialize:<br/>• Clear queue/graph<br/>• Add start to queue<br/>• Reset obstacle heuristic"]
    Init --> CheckInputs["areInputsValid():<br/>• Collision checker set?<br/>• Start/goal valid?<br/>• Goal in free space?"]
    CheckInputs -->|Invalid| ReturnFail["Return false"]
    CheckInputs -->|Valid| PrepareGoals["Prepare goals for<br/>analytic expansion:<br/>coarse_check_goals,<br/>fine_check_goals"]
    
    PrepareGoals --> Loop{"Queue empty OR<br/>iterations >= max?"}
    Loop -->|Yes| CheckTolerance["getClosestPathWithinTolerance()"]
    CheckTolerance --> ReturnResult["Return path result"]
    
    Loop -->|No| CheckTerminal{"iterations %<br/>terminal_interval == 0?"}
    CheckTerminal -->|Yes| CheckCancel["cancel_checker() OR<br/>planning_time > max?"]
    CheckCancel -->|Yes| CheckTolerance
    CheckCancel -->|No| GetNext
    CheckTerminal -->|No| GetNext
    
    GetNext["current_node = getNextNode()<br/>Pop from priority queue"] --> CheckVisited{"current_node<br/>wasVisited()?"}
    CheckVisited -->|Yes| Loop
    CheckVisited -->|No| MarkVisited["current_node.visited()"]
    
    MarkVisited --> TryAnalytic["tryAnalyticExpansion():<br/>Attempt direct path to goal<br/>using OMPL"]
    TryAnalytic -->|Success| CheckGoal
    TryAnalytic -->|Failed| CheckGoal
    
    CheckGoal{"isGoal(current_node)?"}
    CheckGoal -->|Yes| Backtrace["current_node.backtracePath(path)"]
    Backtrace --> ReturnSuccess["Return true"]
    CheckGoal -->|No| CheckApproach{"Within tolerance AND<br/>approach_iterations >=<br/>max_on_approach?"}
    CheckApproach -->|Yes| Backtrace
    CheckApproach -->|No| Expand
    
    Expand["current_node.getNeighbors():<br/>Generate neighbor nodes"] --> ExpandLoop["For each neighbor"]
    ExpandLoop --> ComputeCost["g_cost = current.g +<br/>getTraversalCost(neighbor)"]
    ComputeCost --> CheckBetter{"g_cost <<br/>neighbor.g?"}
    CheckBetter -->|Yes| UpdateNode["neighbor.g = g_cost<br/>neighbor.parent = current<br/>addNode(g + h, neighbor)"]
    CheckBetter -->|No| NextNeighbor
    UpdateNode --> NextNeighbor["Next neighbor"]
    NextNeighbor -->|More neighbors| ExpandLoop
    NextNeighbor -->|Done| Increment["iterations++"]
    Increment --> Loop
```

### Key Optimizations

The SMAC planners include several optimizations beyond standard A*:

1. **Obstacle Heuristic Caching**: The obstacle heuristic can be cached between planning requests if the goal hasn't changed, providing 20-40x speedup on replanning
2. **Terminal Checking Interval**: Only checks for cancellation/timeout every N iterations (default 5000)
3. **On-Approach Iterations**: Once within tolerance, refines the path for up to `max_on_approach_iterations`
4. **Analytic Expansion**: Attempts direct connections to goal using motion primitives
5. **Downsampled Costmap**: Optional 2x downsampling of costmap for faster search

Sources: [nav2_smac_planner/src/a_star.cpp:338-467](), [nav2_smac_planner/src/smac_planner_hybrid.cpp:380-615]()

## Heuristic Functions

The SMAC planners use two complementary heuristics for guiding search:

### Distance Heuristic

The distance heuristic provides an optimistic estimate of the cost to reach the goal based on the motion model. For `NodeHybrid` and `NodeLattice`, this uses a precomputed lookup table.

**Lookup Table Generation:**
- Size: `lookup_table_size` (default 20.0 meters) converted to grid cells
- Dimensions: `lookup_table_dim × lookup_table_dim × num_angle_quantization`
- Precomputed using OMPL's Dubin/Reeds-Shepp distance computation
- Coordinates are relative to goal (goal is at origin with heading 0)

For positions outside the lookup table, the planner falls back to live OMPL distance computation.

```mermaid
graph TB
    subgraph "Distance Heuristic"
        NodeCoords["Node Coordinates<br/>(x, y, θ)"]
        GoalCoords["Goal Coordinates<br/>(x_g, y_g, θ_g)"]
        
        Transform["Transform to Goal Frame:<br/>1. Rotate by -θ_g<br/>2. Translate by -(x_g, y_g)<br/>3. Normalize θ - θ_g"]
        
        RelativeCoords["Relative Coordinates<br/>(x', y', θ')"]
        
        CheckLookup{"Within lookup<br/>table bounds?"}
        
        TableLookup["dist_heuristic_lookup_table<br/>[x'][y'][θ']"]
        
        OMPLFallback["OMPL state_space->distance()<br/>Live computation"]
        
        Result["Distance Heuristic Value"]
    end
    
    NodeCoords --> Transform
    GoalCoords --> Transform
    Transform --> RelativeCoords
    RelativeCoords --> CheckLookup
    CheckLookup -->|Yes| TableLookup
    CheckLookup -->|No| OMPLFallback
    TableLookup --> Result
    OMPLFallback --> Result
```

Sources: [nav2_smac_planner/src/node_hybrid.cpp:719-786, 788-885](), [nav2_smac_planner/src/node_lattice.cpp:390-501]()

### Obstacle Heuristic

The obstacle heuristic uses dynamic programming to compute the cost of traversing through the costmap, accounting for obstacle proximity. This heuristic is computed lazily and cached.

**Algorithm:**
1. Initialize with goal cell at cost 0
2. Use Dijkstra expansion from goal toward start
3. Expand only cells needed to reach the current search node
4. Cache results for subsequent nodes

**Cost Propagation:**
- Cardinal neighbors: `cost = 1.0 * (1 + cost_penalty * normalized_cost)`
- Diagonal neighbors: `cost = √2 * (1 + cost_penalty * normalized_cost)`
- Lethal obstacles (cost ≥ 253) are not expanded

The heuristic can optionally downsample the costmap by 2x for faster computation with minimal accuracy loss.

Sources: [nav2_smac_planner/src/node_hybrid.cpp:545-717]()

### Heuristic Combination

The final heuristic used in A* is:
```cpp
h(node) = max(obstacle_heuristic(node), distance_heuristic(node))
```

This ensures admissibility while leveraging both geometric distance and obstacle avoidance information.

Sources: [nav2_smac_planner/src/node_hybrid.cpp:439-454](), [nav2_smac_planner/src/a_star.cpp:493-503]()

## Analytic Expansion

Analytic expansion attempts to connect the current node directly to the goal using the robot's motion model, bypassing discrete search.

```mermaid
graph TB
    subgraph "Analytic Expansion Process"
        CurrentNode["Current Node in Search"] --> CheckDistance{"Distance to goal <<br/>closest_distance /<br/>analytic_expansion_ratio?"}
        
        CheckDistance -->|No| Skip["Skip expansion<br/>Continue discrete search"]
        
        CheckDistance -->|Yes| SelectGoal["Select goal from:<br/>• coarse_check_goals<br/>• fine_check_goals"]
        
        SelectGoal --> OMPLPath["OMPL state_space->interpolate():<br/>Generate path to goal"]
        
        OMPLPath --> CheckLength{"Path length <<br/>analytic_expansion_max_length?"}
        
        CheckLength -->|No| Skip
        
        CheckLength -->|Yes| CollisionCheck["Check collision along path:<br/>Sample at costmap resolution"]
        
        CollisionCheck --> CheckCost{"Max cost along path <<br/>analytic_expansion_max_cost?"}
        
        CheckCost -->|No AND not overriding| Skip
        CheckCost -->|Yes OR override near goal| SetPath["setAnalyticPath():<br/>Create node chain"]
        
        SetPath --> Refine["refineAnalyticPath():<br/>Optimize cost"]
        
        Refine --> Success["Return goal node"]
    end
```

### Goal Heading Modes

The planner supports different goal heading strategies:

| Mode | Description | Implementation |
|------|-------------|----------------|
| `DEFAULT` | Single goal with specified heading | One goal node at exact (x, y, θ) |
| `BIDIRECTIONAL` | Goal with two opposite headings | Two goal nodes: θ and θ + π |
| `ALL_DIRECTION` | Goal at any heading | `num_angle_quantization` goal nodes |

For `ALL_DIRECTION` mode, the `coarse_search_resolution` parameter determines which angles are checked for analytic expansion (e.g., every 4th angle for faster checking).

Sources: [nav2_smac_planner/src/a_star.cpp:213-299](), [nav2_smac_planner/src/analytic_expansion.cpp:46-176]()

## Collision Checking

Collision checking differs by planner type:

### GridCollisionChecker for SE2 Planners

For `SmacPlannerHybrid` and `SmacPlannerLattice`, the `GridCollisionChecker` maintains:
- Footprint polygon at multiple heading orientations (e.g., 72 bins)
- Precomputed transformed footprint for each bin
- Line-segment traversal for checking intermediate poses

**Collision Check Process:**
1. Convert continuous pose to discrete heading bin
2. Retrieve precomputed footprint for that heading
3. Check all cells within footprint
4. For lattice primitives, check intermediate poses along trajectory

Sources: [nav2_smac_planner/src/smac_planner_hybrid.cpp:258-263](), [nav2_smac_planner/src/smac_planner_lattice.cpp:224-228](), [nav2_smac_planner/src/node_lattice.cpp:221-296]()

### Radius-based Checking for 2D Planner

For `SmacPlanner2D`, collision checking uses a circular radius:
- Simplified to center point check
- `use_radius` always true
- Inscribed cost threshold not used (set to 0.0)

Sources: [nav2_smac_planner/src/smac_planner_2d.cpp:118-123]()

## Traversal Cost Computation

Each node type computes traversal costs differently to encode motion preferences:

### NodeHybrid Traversal Cost

```cpp
travel_cost = base_cost * distance_reward * 
              (1 + cost_penalty * normalized_cost) *
              motion_penalties
```

**Penalties applied:**
- `reverse_penalty` (2.0): For reverse motion (Reeds-Shepp)
- `change_penalty` (0.0): For changing turn direction
- `non_straight_penalty` (1.2): For turning motions
- `retrospective_penalty` (0.015): Reduces cost by 1.5% to prefer later nodes

Sources: [nav2_smac_planner/src/node_hybrid.cpp:390-437]()

### NodeLattice Traversal Cost

```cpp
travel_cost = primitive_length * distance_reward *
              (1 + cost_penalty * normalized_cost) *
              motion_penalties
```

**Additional penalties:**
- `rotation_penalty` (5.0): For pure rotation primitives
- Turn direction change penalties similar to Hybrid

Sources: [nav2_smac_planner/src/node_lattice.cpp:298-354]()

### Node2D Traversal Cost

```cpp
travel_cost = sqrt((x2-x1)² + (y2-y1)²) * 
              (1 + cost_penalty * normalized_cost)
```

Cardinal moves: cost = 1.0; Diagonal moves: cost = √2

Sources: [nav2_smac_planner/include/nav2_smac_planner/node_2d.hpp:133-159]()

## Path Smoothing

All planners can optionally smooth the resulting path using the `Smoother` class:

**Smoother Algorithm:**
- Gradient descent optimization
- Minimizes: `w_data * distance_to_original + w_smooth * curvature`
- Iterative refinement with `do_refinement` option
- Validates smoothed segments for collision

Smoothing is enabled by default for `SmacPlannerHybrid` and `SmacPlannerLattice`, and always enabled for `SmacPlanner2D`.

Sources: [nav2_smac_planner/src/smac_planner_hybrid.cpp:276-281, 582-584](), [nav2_smac_planner/src/smac_planner_2d.cpp:136-140]()

## Configuration Parameters

### Common Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `tolerance` | double | 0.25 | Distance tolerance to goal (meters) |
| `allow_unknown` | bool | true | Allow planning through unknown space |
| `max_iterations` | int | 1000000 | Maximum search iterations |
| `max_on_approach_iterations` | int | 1000 | Iterations to refine when near goal |
| `terminal_checking_interval` | int | 5000 | Check cancellation every N iterations |
| `max_planning_time` | double | 5.0 | Maximum planning time (seconds) |
| `smooth_path` | bool | true | Enable path smoothing |

### Hybrid-A* Specific

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `motion_model_for_search` | string | "DUBIN" | "DUBIN" or "REEDS_SHEPP" |
| `minimum_turning_radius` | double | 0.4 | Minimum turning radius (meters) |
| `angle_quantization_bins` | int | 72 | Number of heading bins |
| `downsample_costmap` | bool | false | Downsample costmap 2x |
| `downsampling_factor` | int | 1 | Costmap downsampling factor |
| `reverse_penalty` | double | 2.0 | Penalty for reverse motion |
| `change_penalty` | double | 0.0 | Penalty for direction changes |
| `non_straight_penalty` | double | 1.2 | Penalty for turning |
| `cost_penalty` | double | 2.0 | Obstacle cost multiplier |
| `retrospective_penalty` | double | 0.015 | Reward for later nodes |
| `analytic_expansion_ratio` | double | 3.5 | Distance ratio for analytic expansion |
| `analytic_expansion_max_length` | double | 3.0 | Max analytic expansion length (meters) |
| `analytic_expansion_max_cost` | double | 200.0 | Max cost threshold for expansion |
| `lookup_table_size` | double | 20.0 | Heuristic lookup table size (meters) |
| `cache_obstacle_heuristic` | bool | false | Cache heuristic between plans |
| `allow_primitive_interpolation` | bool | false | Generate intermediate primitives |

### State Lattice Specific

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `lattice_filepath` | string | (sample path) | Path to lattice JSON file |
| `rotation_penalty` | double | 5.0 | Penalty for pure rotation |
| `allow_reverse_expansion` | bool | false | Expand in reverse direction |

### 2D Grid Specific

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `cost_travel_multiplier` | double | 1.0 | Cost multiplier for obstacle avoidance |
| `use_final_approach_orientation` | bool | false | Keep start orientation at goal |

Sources: [nav2_smac_planner/README.md:99-143](), [nav2_smac_planner/src/smac_planner_hybrid.cpp:71-178](), [nav2_smac_planner/src/smac_planner_lattice.cpp:67-160](), [nav2_smac_planner/src/smac_planner_2d.cpp:64-91]()

## Integration with Planner Server

All three planners implement the `nav2_core::GlobalPlanner` interface and are loaded as plugins by the planner server:

```mermaid
graph TB
    subgraph "Planner Server"
        PlannerServer["planner_server node"]
        PluginLoader["pluginlib::ClassLoader"]
    end
    
    subgraph "SMAC Planner Plugins"
        Hybrid["SmacPlannerHybrid<br/>Plugin ID:<br/>nav2_smac_planner::SmacPlannerHybrid"]
        Lattice["SmacPlannerLattice<br/>Plugin ID:<br/>nav2_smac_planner::SmacPlannerLattice"]
        Grid2D["SmacPlanner2D<br/>Plugin ID:<br/>nav2_smac_planner::SmacPlanner2D"]
    end
    
    subgraph "nav2_core Interface"
        GlobalPlanner["nav2_core::GlobalPlanner<br/>• configure()<br/>• activate()<br/>• deactivate()<br/>• cleanup()<br/>• createPlan()"]
    end
    
    PlannerServer -->|loads via| PluginLoader
    PluginLoader -->|instantiates| Hybrid
    PluginLoader -->|instantiates| Lattice
    PluginLoader -->|instantiates| Grid2D
    
    Hybrid -.implements.-> GlobalPlanner
    Lattice -.implements.-> GlobalPlanner
    Grid2D -.implements.-> GlobalPlanner
```

**Plugin Registration:**
- `SmacPlannerHybrid`: [nav2_smac_planner/src/smac_planner_hybrid.cpp:872-873]()
- `SmacPlannerLattice`: [nav2_smac_planner/src/smac_planner_lattice.cpp:690-691]()
- `SmacPlanner2D`: [nav2_smac_planner/src/smac_planner_2d.cpp:394-395]()

**Lifecycle States:**
1. **Configure**: Load parameters, initialize A*, motion tables, collision checker
2. **Activate**: Activate publishers, register dynamic parameter callbacks
3. **Deactivate**: Deactivate publishers, remove callbacks
4. **Cleanup**: Destroy static assets, reset components

Sources: [nav2_smac_planner/src/smac_planner_hybrid.cpp:50-307, 309-378](), [nav2_smac_planner/src/smac_planner_lattice.cpp:47-267, 269-319](), [nav2_smac_planner/src/smac_planner_2d.cpp:48-202]()

## Static Asset Management

The `NodeHybrid` and `NodeLattice` classes use static members for motion tables and heuristic lookup tables to share data across all node instances:

**Static Members:**
- `HybridMotionTable NodeHybrid::motion_table`
- `LookupTable NodeHybrid::obstacle_heuristic_lookup_table`
- `LookupTable NodeHybrid::dist_heuristic_lookup_table`
- `LatticeMotionTable NodeLattice::motion_table`

**Cleanup:**
The static assets must be explicitly destroyed during plugin cleanup:
```cpp
nav2_smac_planner::NodeHybrid::destroyStaticAssets();
```

This prevents memory leaks when reconfiguring or unloading the planner plugin.

Sources: [nav2_smac_planner/src/node_hybrid.cpp:37-44](), [nav2_smac_planner/src/node_lattice.cpp:38-42](), [nav2_smac_planner/src/smac_planner_hybrid.cpp:365](), [nav2_smac_planner/src/smac_planner_lattice.cpp:310]()

---

