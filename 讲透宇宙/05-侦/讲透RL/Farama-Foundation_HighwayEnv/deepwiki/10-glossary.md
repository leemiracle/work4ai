<!-- source: DeepWiki mcp.deepwiki.com · repo Farama-Foundation/HighwayEnv · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [highway_env/envs/common/observation.py](highway_env/envs/common/observation.py)
- [highway_env/interval.py](highway_env/interval.py)
- [highway_env/road/generation/generator.py](highway_env/road/generation/generator.py)
- [highway_env/road/lane.py](highway_env/road/lane.py)
- [highway_env/road/regulation.py](highway_env/road/regulation.py)
- [highway_env/road/road.py](highway_env/road/road.py)
- [highway_env/utils.py](highway_env/utils.py)
- [highway_env/vehicle/behavior.py](highway_env/vehicle/behavior.py)
- [highway_env/vehicle/controller.py](highway_env/vehicle/controller.py)
- [highway_env/vehicle/kinematics.py](highway_env/vehicle/kinematics.py)
- [highway_env/vehicle/uncertainty/estimation.py](highway_env/vehicle/uncertainty/estimation.py)
- [highway_env/vehicle/uncertainty/prediction.py](highway_env/vehicle/uncertainty/prediction.py)
- [tests/envs/test_observations.py](tests/envs/test_observations.py)

</details>



## Purpose and Scope
This section provides technical definitions for domain-specific terminology, architectural components, simulation concepts, and mathematical models used throughout the `highway-env` codebase. It serves as a comprehensive reference linking natural language concepts to their precise code implementations, classes, and functions.

Sources: [highway_env/road/road.py:1-20](), [highway_env/vehicle/behavior.py:1-18]()

---

## Core Simulation Concepts

### Ego-Vehicle and Observer Vehicle
The principal vehicle being controlled by an agent or acting as the focal point for sensory collection (`observer_vehicle`). By default, the observer vehicle is the first vehicle present in `env.vehicle`.
*   **Implementation**: `ObservationType.observer_vehicle` retrieves or sets the active observation target.
*   **Sources**: [highway_env/envs/common/observation.py:44-56]()

### Road and RoadNetwork
The `Road` container manages all traffic participants (`Vehicle`, `Obstacle`, `Landmark`), while `RoadNetwork` encodes the topological layout as a directed graph where nodes are string identifiers and edges are lists of `AbstractLane` objects.
*   **LaneIndex**: A tuple `(origin, destination, id)` uniquely referencing an individual lane edge within the network graph.
*   **Sources**: [highway_env/road/road.py:17-41]()

### Frenet Coordinates
A local coordinate system $(s, d)$ attached to a lane central curve, where $s$ represents longitudinal displacement along the lane arc-length, and $d$ represents the lateral offset from the lane centerline.
*   **Implementation**: Converted via `AbstractLane.local_coordinates()` and `AbstractLane.position()`.
*   **Sources**: [highway_env/road/lane.py:24-42](), [highway_env/interval.py:107-152]()

Sources: [highway_env/road/road.py:17-41](), [highway_env/envs/common/observation.py:44-56](), [highway_env/road/lane.py:24-42]()

---

## Vehicle Dynamics and Behavioral Models

### Kinematic Bicycle Model
The baseline vehicle motion model used in `Vehicle`. It updates position, heading, and speed assuming no tire slip, governed by steering angle and acceleration commands integrated via kinematic relations.
*   **Implementation**: `Vehicle.step()` integrates position and heading using slip angle approximations.
*   **Sources**: [highway_env/vehicle/kinematics.py:13-20](), [highway_env/vehicle/kinematics.py:132-156]()

### Longitudinal and Lateral Controllers (`ControlledVehicle`)
Pilots a vehicle using low-level proportional feedback controllers for speed and heading rate combined with lateral position tracking. High-level actions such as `FASTER`, `SLOWER`, `LANE_LEFT`, and `LANE_RIGHT` (`meta-actions`) modify target states.
*   **Implementation**: `ControlledVehicle.act()` and `ControlledVehicle.steering_control()`.
*   **Sources**: [highway_env/vehicle/controller.py:12-18](), [highway_env/vehicle/controller.py:99-134]()

### IDM (Intelligent Driver Model)
A longitudinal car-following behavioral model implemented by `IDMVehicle` that computes acceleration targets based on speed matching and keeping a minimum headway time/distance to the leading vehicle.
*   **Implementation**: `IDMVehicle.acceleration()` evaluates front and rear vehicle spacing.
*   **Sources**: [highway_env/vehicle/behavior.py:12-38](), [highway_env/vehicle/behavior.py:150-184]()

### MOBIL (Minimizing Overall Braking Induced by Lane-changes)
A lane-change decision model used alongside IDM to evaluate whether executing a lateral lane shift increases the acceleration of the ego-vehicle or satisfies politeness constraints toward background traffic.
*   **Implementation**: Integrated within `IDMVehicle.act()`.
*   **Sources**: [highway_env/vehicle/behavior.py:12-18](), [highway_env/vehicle/behavior.py:93-113]()

Sources: [highway_env/vehicle/kinematics.py:13-20](), [highway_env/vehicle/controller.py:12-18](), [highway_env/vehicle/behavior.py:12-38]()

---

## Advanced Mechanics and Uncertainty

### LPV (Linear Parameter-Varying) Systems and Metzler Matrices
Mathematical formulations used for interval prediction and robust control. An `LPV` system models dynamics where system matrices vary within bounded polytopes. A **Metzler matrix** is a matrix whose off-diagonal entries are non-negative, preserving the monotonicity properties essential for interval observers.
*   **Implementation**: `LPV` class and `is_metzler()` check in `highway_env/interval.py`.
*   **Sources**: [highway_env/interval.py:176-180](), [highway_env/interval.py:180-209]()

### IntervalVehicle and RegressionVehicle
Uncertainty-aware estimators that propagate interval-bounded states under uncertain system parameters using interval arithmetic. `RegressionVehicle` refines these bounds using recorded trajectory datasets and confidence polytopes.
*   **Implementation**: `IntervalVehicle.observer_step()` and `RegressionVehicle.longitudinal_matrix_polytope()`.
*   **Sources**: [highway_env/vehicle/uncertainty/prediction.py:33-40](), [highway_env/vehicle/uncertainty/estimation.py:13-25]()

### Connected-Lane Neighbours and PartitionedRoadNetwork
Spatial indexing structures used to query neighboring vehicles across adjacent or connecting lanes (e.g., at intersections or merging junctions) rather than strictly parallel lanes. `PartitionedRoadNetwork` accelerates spatial lookups and collision checks.
*   **Sources**: [highway_env/road/road.py:21-41](), [highway_env/road/partitioned_road.py]()

### Perlin Generation Parameters
Procedural road generation configurations (jitteriness, max turn speed, replication/death chance) driven by Perlin noise to create randomized road topologies and intersections.
*   **Sources**: [highway_env/road/generation/generator.py]()

Sources: [highway_env/interval.py:176-209](), [highway_env/vehicle/uncertainty/prediction.py:33-40](), [highway_env/road/road.py:21-41]()

---

## System Mapping: Natural Language to Code Entities

The following diagrams bridge natural language concepts to their concrete code entities within the repository.

### Diagram: Environment and Physics Mapping
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        ENV["RL_Environment"]
        PHYS["Physics_Engine"]
        NET["Road_Topology"]
        VEH["Traffic_Participants"]
    end

    subgraph "Code_Entity_Space"
        AE["AbstractEnv<br/>(envs/common/abstract.py)"]
        RD["Road<br/>(road/road.py)"]
        RN["RoadNetwork<br/>(road/road.py)"]
        VK["Vehicle<br/>(vehicle/kinematics.py)"]
        RR["RegulatedRoad<br/>(road/regulation.py)"]
    end

    ENV --> AE
    PHYS --> VK
    NET --> RN
    VEH --> RD
    RD --> RN
    AE --> RD
    RD -.-> RR
```
Sources: [highway_env/envs/common/abstract.py:25-32](), [highway_env/road/road.py:21-22](), [highway_env/vehicle/kinematics.py:13-19](), [highway_env/road/regulation.py:12-16]()

### Diagram: Observation and Action Factory Mapping
```mermaid
graph LR
    subgraph "Natural_Language_Space"
        CONFIG["Config_Dictionary"]
        SENSE["Sensory_Input"]
        CTRL["Actuation"]
    end

    subgraph "Code_Entity_Space"
        OF["observation_factory<br/>(envs/common/observation.py)"]
        AF["action_factory<br/>(envs/common/action.py)"]
        KO["KinematicObservation"]
        GO["GrayscaleObservation"]
        DMA["DiscreteMetaAction"]
        CA["ContinuousAction"]
    end

    CONFIG -- "observation_type" --> OF
    CONFIG -- "action_type" --> AF
    OF --> KO
    OF --> GO
    AF --> DMA
    AF --> CA
    SENSE --> OF
    CTRL --> AF
```
Sources: [highway_env/envs/common/observation.py:31-56](), [highway_env/envs/common/action.py]()

---

## Terminology Reference Table

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Frenet Coordinates** | Local road-aligned coordinate system $(s, d)$ for longitudinal and lateral tracking. | `AbstractLane.local_coordinates()` [highway_env/road/lane.py:35-42]() |
| **LaneIndex** | Tuple `(origin, destination, id)` uniquely referencing an edge in the road network graph. | `LaneIndex` [highway_env/road/road.py:17-17]() |
| **MDPVehicle** | Vehicle translating discrete macro-actions into low-level acceleration/steering targets. | `MDPVehicle` [highway_env/vehicle/controller.py:7-7]() |
| **RegulatedRoad** | Subclass of `Road` enforcing intersection priority rules and yielding behaviors. | `RegulatedRoad` [highway_env/road/regulation.py:12-16]() |
| **TTC (Time To Collision)** | Estimated duration before collision based on projected constant-velocity trajectories. | `TimeToCollisionObservation` [highway_env/envs/common/observation.py:123-146]() |
| **LPV** | Linear Parameter-Varying system representation for robust trajectory prediction under uncertainty. | `LPV` [highway_env/interval.py:180-209]() |
| **Metzler Matrix** | Square matrix with non-negative off-diagonal elements preserving monotonic interval bounds. | `is_metzler()` [highway_env/interval.py:176-178]() |
| **PartitionedRoadNetwork** | Spatial hashing structure optimized for rapid lane and boundary proximity queries. | `PartitionedRoadNetwork` [highway_env/road/partitioned_road.py]() |

Sources: [highway_env/road/road.py:17-17](), [highway_env/road/lane.py:35-42](), [highway_env/road/regulation.py:12-16](), [highway_env/interval.py:176-209]()