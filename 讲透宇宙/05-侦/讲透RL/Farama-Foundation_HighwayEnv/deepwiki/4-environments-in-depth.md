<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 4 Environments In Depth · fetched 2026-11-13 -->

# Environments In Depth

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/environments/exit.md](docs/environments/exit.md)
- [docs/environments/index.md](docs/environments/index.md)
- [docs/environments/lane_keeping.md](docs/environments/lane_keeping.md)
- [docs/environments/two_way.md](docs/environments/two_way.md)
- [docs/environments/u_turn.md](docs/environments/u_turn.md)
- [highway_env/envs/highway_env.py](highway_env/envs/highway_env.py)
- [highway_env/envs/merge_env.py](highway_env/envs/merge_env.py)

</details>



This page provides a technical overview of the environment implementations in `highway-env`. All environments inherit from a common base and follow standardized patterns for road generation, vehicle spawning, and reward computation.

## Core Environment Patterns

Every environment in this repository extends `AbstractEnv` [highway_env/envs/common/abstract.py:13-14](). They typically override a set of private methods to define the specific task logic:

| Method | Role | Example Implementation |
| :--- | :--- | :--- |
| `_reset` | Orchestrates the environment setup. | [highway_env/envs/highway_env.py:55-58]() |
| `_make_road` / `_create_road` | Constructs the `RoadNetwork` and `Road` container. | [highway_env/envs/merge_env.py:90-159]() |
| `_make_vehicles` / `_create_vehicles` | Populates the road with ego and traffic vehicles. | [highway_env/envs/highway_env.py:72-99]() |
| `_reward` | Computes the scalar reward for the current step. | [highway_env/envs/highway_env.py:100-120]() |
| `_is_terminated` | Defines terminal conditions (e.g., collisions). | [highway_env/envs/highway_env.py:141-147]() |

### Environment Logic Flow
The following diagram illustrates how `AbstractEnv` triggers the specific implementations within a concrete environment class (using `HighwayEnv` as the reference).

**Diagram: Simulation Lifecycle to Concrete Implementation**
```mermaid
graph TD
    subgraph AbstractEnv
        RESET["reset()"]
        STEP["step(action)"]
        SIM["_simulate()"]
    end

    subgraph HighwayEnv
        M_ROAD["_create_road()"]
        M_VEH["_create_vehicles()"]
        REW["_reward(action)"]
        TERM["_is_terminated()"]
    end

    RESET --> M_ROAD
    M_ROAD --> M_VEH
    STEP --> REW
    STEP --> TERM
    STEP --> SIM
```
Sources: [highway_env/envs/highway_env.py:17-148](), [highway_env/envs/common/abstract.py:13-14]()

---

## Environment Groups

The environments are categorized based on their road topology and task objectives.

### Highway and Longitudinal Tasks
These environments focus on high-speed driving, lane changes, and overtaking. 
*   **HighwayEnv**: A multi-lane straight road where the agent is rewarded for speed and staying in the right-most lane [highway_env/envs/highway_env.py:17-50]().
*   **MergeEnv**: Adds a `SineLane` based access ramp where the agent must negotiate merging with traffic [highway_env/envs/merge_env.py:15-38]().
*   **TwoWayEnv**: Features oncoming traffic on a two-lane road, requiring risk management during overtaking [docs/environments/two_way.md:7-10]().
*   **LaneKeepingEnv**: A control-centric task using `BicycleVehicle` dynamics on a winding `SineLane` [docs/environments/lane_keeping.md:7-10]().

For details, see [Highway, Merge, Two-Way, and Lane-Keeping Environments](#4.1).

Sources: [highway_env/envs/highway_env.py:17-50](), [highway_env/envs/merge_env.py:15-38](), [docs/environments/two_way.md:7-10](), [docs/environments/lane_keeping.md:7-10]()

### Intersections and Topology
These environments use complex graph-based road networks and traffic regulation.
*   **IntersectionEnv**: A 4-way intersection using `RegulatedRoad` to manage right-of-way and yielding [docs/environments/index.md:29]().
*   **RoundaboutEnv**: Uses `CircularLane` segments to form a continuous loop with multiple entries and exits [docs/environments/index.md:27]().

For details, see [Intersection and Roundabout Environments](#4.2).

Sources: [docs/environments/index.md:27-29]()

### Goal-Conditioned Tasks
*   **ParkingEnv**: Implements the `GoalEnv` interface, providing `achieved_goal` and `desired_goal` in the observation for Hindsight Experience Replay (HER) compatibility [docs/environments/index.md:28]().

For details, see [Parking Environment](#4.3).

Sources: [docs/environments/index.md:28]()

### Specialized Maneuvers
*   **RacetrackEnv**: A continuous control task on a closed-loop track with `OccupancyGrid` observations [docs/environments/index.md:30]().
*   **ExitEnv**: A highway variant where the agent must navigate to a specific exit ramp [docs/environments/exit.md:7-10]().
*   **UTurnEnv**: A task requiring a 180-degree turn across traffic lanes [docs/environments/u_turn.md:7-10]().

For details, see [Racetrack, Exit, and U-Turn Environments](#4.4).

Sources: [docs/environments/index.md:30](), [docs/environments/exit.md:7-10](), [docs/environments/u_turn.md:7-10]()

---

## Technical Mapping: Config to Road Objects

The environments bridge high-level configurations to specific geometric entities. The diagram below maps how environment configuration keys materialize as `Road` and `Lane` objects.

**Diagram: Config to Road Entity Mapping**
```mermaid
classDiagram
    class HighwayEnv {
        +default_config()
        +_create_road()
        +_create_vehicles()
    }
    class RoadNetwork {
        +straight_road_network()
        +add_lane()
    }
    class StraightLane {
        +LineType line_types
        +float width
    }
    class CircularLane {
        +float radius
        +float start_phase
    }

    HighwayEnv ..> RoadNetwork : "populates"
    RoadNetwork *-- StraightLane : "used in Highway/Merge"
    RoadNetwork *-- CircularLane : "used in Roundabout/Exit"
```
Sources: [highway_env/envs/highway_env.py:25-70](), [highway_env/envs/merge_env.py:90-150]()

### Reward Components Comparison
Most environments use a weighted sum of rewards defined in their `default_config`.

| Environment | Primary Reward Components | File Reference |
| :--- | :--- | :--- |
| `HighwayEnv` | `collision_reward`, `right_lane_reward`, `high_speed_reward` | [highway_env/envs/highway_env.py:41-47]() |
| `MergeEnv` | `collision_reward`, `high_speed_reward`, `merging_speed_reward` (altruistic) | [highway_env/envs/merge_env.py:30-35]() |
| `ParkingEnv` | Weighted p-norm of state difference to goal | [docs/environments/index.md:28]() |
| `IntersectionEnv`| `collision_reward`, `high_speed_reward`, `arrived_reward` | [docs/environments/index.md:29]() |
| `LaneKeepingEnv` | Lane centering reward (continuous control) | [docs/environments/lane_keeping.md:7-10]() |

Sources: [highway_env/envs/highway_env.py:41-47](), [highway_env/envs/merge_env.py:30-35](), [docs/environments/index.md:28-29](), [docs/environments/lane_keeping.md:7-10]()

---

