<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 3 Simulation · fetched 2026-11-13 -->

# Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [habitat-lab/habitat/config/default_structured_configs.py](habitat-lab/habitat/config/default_structured_configs.py)
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py](habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py)
- [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py](habitat-lab/habitat/tasks/nav/instance_image_nav_task.py)
- [habitat-lab/habitat/tasks/nav/nav.py](habitat-lab/habitat/tasks/nav/nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py](habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py](habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py](habitat-lab/habitat/tasks/rearrange/rearrange_sim.py)

</details>



The Simulation system in Habitat-Lab serves as the bridge between high-level task specifications and the underlying `HabitatSim` physics and rendering engine [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:100-205](). It handles physical interactions, robot kinematics, agent navigation, object manipulation, and visual debugging. 

This page provides a high-level overview of simulation capabilities. For detailed information, refer to the child pages:
- [Object Manipulation](#3.1) — Placing, grasping, receptacles, snapping, kinematic relationships and object state machines
- [Navigation and Pathfinding](#3.2) — Navmesh utilities, pathfinder, ShortestPathFollower, oracle navigation actions
- [Articulated Agents and Controllers](#3.3) — Robots (Fetch, Spot, Stretch), humanoids, manipulators, and humanoid controllers
- [Debug Visualization](#3.4) — DebugVisualizer, debug line rendering, top-down maps and visualization utilities

## Simulation Architecture and RearrangeSim

At the core of Habitat-Lab's extended simulation capabilities is `RearrangeSim`, which subclasses `HabitatSim` to support complex household rearrangement tasks, physics updates, grasp management, and multi-agent coordination [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-83]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        HabitatSim["HabitatSim<br>habitat_simulator.py"]
        RearrangeSim["RearrangeSim<br>rearrange_sim.py"]
        RearrangeGraspManager["RearrangeGraspManager<br>rearrange_grasp_manager.py"]
        KinematicRelationshipManager["KinematicRelationshipManager<br>rearrange_sim.py"]
        ArticulatedAgentManager["ArticulatedAgentManager<br>rearrange_sim.py"]
    end

    RearrangeSim -->|inherits| HabitatSim
    RearrangeSim -->|uses| RearrangeGraspManager
    RearrangeSim -->|uses| KinematicRelationshipManager
    RearrangeSim -->|uses| ArticulatedAgentManager

    classDef primary fill:#ddd,stroke:#333,stroke-width:2px;
    class HabitatSim,RearrangeSim primary;
```
**Diagram: Simulation Class Hierarchy**

Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:35-117](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:1-46]()

## Overview of Simulation Sub-Systems

### 3.1 Object Manipulation
Object manipulation covers grasping, releasing, snapping, and managing kinematic relationships between articulated objects and robots. The `RearrangeGraspManager` handles attachment constraints and hold violations [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:27-103](). For details, see [Object Manipulation](#3.1).

### 3.2 Navigation and Pathfinding
Navigation relies on the built-in navmesh utilities, `PathFinder`, and high-level oracle actions such as `OracleNavAction` which computes paths to entities using shortest-path queries [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:23-156](). For details, see [Navigation and Pathfinding](#3.2).

### 3.3 Articulated Agents and Controllers
Embodied agents include wheeled robots (Fetch, Stretch), quadrupeds (Spot), and humanoids controlled via specialized controllers like `HumanoidRearrangeController` [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:11-78](). For details, see [Articulated Agents and Controllers](#3.3).

### 3.4 Debug Visualization
Debugging facilities include `DebugVisualizer`, line rendering, and specialized camera inspection tools to visualize observations, bounding boxes, and agent states during runtime. For details, see [Debug Visualization](#3.4).

Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-142](), [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py:23-156](), [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:27-103]()

---

