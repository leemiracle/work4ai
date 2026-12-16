<!-- source: DeepWiki mcp.deepwiki.com · repo facebookresearch/habitat-lab · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [examples/example.py](examples/example.py)
- [habitat-baselines/MANIFEST.in](habitat-baselines/MANIFEST.in)
- [habitat-baselines/setup.py](habitat-baselines/setup.py)
- [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py](habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py)
- [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py](habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py)
- [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py](habitat-hitl/habitat_hitl/_internal/networking/networking_process.py)
- [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml](habitat-hitl/habitat_hitl/config/hitl_defaults.yaml)
- [habitat-hitl/habitat_hitl/core/client_helper.py](habitat-hitl/habitat_hitl/core/client_helper.py)
- [habitat-hitl/habitat_hitl/core/types.py](habitat-hitl/habitat_hitl/core/types.py)
- [habitat-hitl/habitat_hitl/scripts/stub_client.html](habitat-hitl/habitat_hitl/scripts/stub_client.html)
- [habitat-lab/MANIFEST.in](habitat-lab/MANIFEST.in)
- [habitat-lab/habitat/config/default_structured_configs.py](habitat-lab/habitat/config/default_structured_configs.py)
- [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py](habitat-lab/habitat/datasets/rearrange/rearrange_generator.py)
- [habitat-lab/habitat/datasets/rearrange/run_episode_generator.py](habitat-lab/habitat/datasets/rearrange/run_episode_generator.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py](habitat-lab/habitat/datasets/rearrange/samplers/object_sampler.py)
- [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py](habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py)
- [habitat-lab/habitat/sims/habitat_simulator/actions.py](habitat-lab/habitat/sims/habitat_simulator/actions.py)
- [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py](habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py)
- [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py](habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py)
- [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py](habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py)
- [habitat-lab/habitat/tasks/nav/instance_image_nav_task.py](habitat-lab/habitat/tasks/nav/instance_image_nav_task.py)
- [habitat-lab/habitat/tasks/nav/nav.py](habitat-lab/habitat/tasks/nav/nav.py)
- [habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py](habitat-lab/habitat/tasks/rearrange/actions/oracle_nav_action.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py](habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py)
- [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py](habitat-lab/habitat/tasks/rearrange/rearrange_sim.py)
- [habitat-lab/setup.py](habitat-lab/setup.py)
- [test/test_debug_visualizer.py](test/test_debug_visualizer.py)
- [test/test_rearrange_task.py](test/test_rearrange_task.py)
- [test/test_sim_utils.py](test/test_sim_utils.py)

</details>



This page provides definitions for Habitat-specific terms, jargon, and abbreviations, along with pointers to relevant code. It aims to clarify concepts for developers working with the Habitat codebase.

## Core Concepts

### Habitat-Lab
A modular, high-level library for end-to-end development in embodied AI. It supports flexible task definitions, diverse embodied agents, training and evaluation, and human-in-the-loop interaction. Habitat-Lab uses Habitat-Sim as its core simulator.
Sources: [README.md:14-26]()

### Habitat-Sim
The core simulator used by Habitat-Lab. It provides the physics and rendering engine for embodied AI environments.
Sources: [README.md:26]()

### RearrangeSim
A specialized simulator class built on top of `HabitatSim` for rearrangement tasks. It manages articulated agents, objects, receptacles, and kinematic relationships.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-66]()

### Receptacle
A defined volume or surface within a scene used for sampling object placements. Receptacles can be attached to rigid objects, articulated objects, or exist in global scene space. They are defined in scene metadata files (e.g., `object_config.json`, `ao_config.json`, `stage_config.json`).
Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-35](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:38-50]()

#### Receptacle Types
*   **`OnTopOfReceptacle`**: A specific type of receptacle that defines a surface on top of an object where other objects can be placed.
Sources: [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:33-34]()

### Episode
A single instance of a task within the Habitat environment. It defines the initial state of the agent, objects, and the goal.
Sources: [habitat-lab/habitat/core/dataset.py:10-11]()

### RearrangeEpisodeGenerator
A class responsible for procedurally sampling and generating `RearrangeEpisode` instances based on a configuration. It uses various samplers for scenes, objects, and articulated object states.
Sources: [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-56]()

### ArticulatedAgentManager
Manages multiple articulated agents within the `RearrangeSim`. It handles their configurations, states, and interactions.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:117-117]()

### RearrangeGraspManager
Manages the grasping logic for articulated agents in rearrangement tasks.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:10-11]()

### KinematicRelationshipManager (KRM)
Manages parent-child relationships between objects in kinematic mode, particularly relevant for rearrangement tasks where objects might be attached or constrained.
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:138-141]()

## Configuration and Data Structures

### `HabitatConfig`
The top-level configuration object for Habitat-Lab, typically loaded via Hydra/OmegaConf. It encompasses various sub-configurations for the environment, simulator, tasks, and datasets.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:16]()

### `SimulatorConfig`
A structured configuration for the Habitat simulator, defining properties like agent settings, physics parameters, and rendering options.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:241-242]()

### `ActionConfig`
Base class for defining actions that an agent can perform in the environment. Specific actions like `MoveForwardActionConfig` or `ArmActionConfig` inherit from this.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:133-135]()

### `SensorConfig`
Base class for defining sensors attached to an agent or the environment. Specific sensors like `RGBSensorConfig` or `DepthSensorConfig` inherit from this.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:290-292]()

### `MeasurementConfig`
Base class for defining measurements collected during an episode, used for evaluation and reward calculation. Examples include `DistanceToGoalMeasurementConfig` or `RobotForceMeasurementConfig`.
Sources: [habitat-lab/habitat/config/default_structured_configs.py:347-349]()

### `InterprocessRecord`
A data structure used in the Human-in-the-Loop (HITL) system for communication between the main application process and the networking process. It holds keyframes, client states, and other synchronization data.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:10-11]()

### `Keyframe`
A snapshot of the simulation state at a particular point in time, used for transmitting updates to remote clients in the HITL system.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py:10-11]()

## Utilities and Tools

### `DebugVisualizer` (DBV)
A singleton class for generating custom debug RGB images from a `Simulator` instance. It provides utilities for highlighting objects, drawing bounding boxes, and projecting 3D points to 2D screen space.
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:7-7](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:94-95]()

#### `DebugObservation`
A wrapper class for managing debug observations, caching images, and providing methods to show or save them.
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:82-84]()

### `object_shortname_from_handle`
A utility function that extracts a shortened, human-readable name from an object's handle by removing path directories and instance increments.
Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:21-29]()

### `get_bb_for_object_id`
Retrieves the axis-aligned bounding box (AABB) and global transform for a given object ID, handling both `RigidObject` and `ArticulatedLink` IDs.
Sources: [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:51-55]()

### `snap_down`
A utility function that attempts to snap an object downwards onto a support surface (another object or the stage) using raycasting.
Sources: [test/test_sim_utils.py:121-123]()

### `stitch_image_matrix`
A utility function to combine multiple PIL images into a single image matrix, useful for visualizing multiple sensor outputs or debug views.
Sources: [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-51]()

## Human-in-the-Loop (HITL)

### `NetworkingProcess`
A separate process responsible for handling client connections, sending keyframes, and receiving client states in the HITL system.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:49-54]()

### `NetworkManager`
Manages client connections, sends keyframes, and processes incoming client states within the `NetworkingProcess`.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:109-111]()

### `Client`
Represents a connected client in the HITL system, storing its websocket connection, ID, and state.
Sources: [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:89-97]()

### `LabDriver`
A driver type in HITL that creates a full Habitat-Lab environment, including the simulator and task.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:8]()

### `SimDriver`
A driver type in HITL that creates only a Habitat-Sim simulator, without the full Habitat-Lab environment.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:8]()

### `GuiInput`
Handles input from the GUI, which can be relayed from a remote client in networked HITL applications.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:59]()

### `ClientMessageManager`
A component within the HITL system responsible for managing messages sent to and from clients.
Sources: [habitat-hitl/habitat_hitl/config/hitl_defaults.yaml:34]()

## Diagrams

### Diagram: Habitat-Lab Core Components

```mermaid
graph TD
    subgraph "Habitat-Lab"
        A[Habitat-Lab Library] --> B(Habitat-Sim Core Simulator)
        B --> C{Environment System}
        C --> D[Task Definitions]
        C --> E[Agent Configurations]
        C --> F[Sensor System]
        C --> G[Measurement System]
        D --> H[Navigation Tasks]
        D --> I[Rearrangement Tasks]
        D --> J[PDDL Multi-Task System]
        E --> K[Articulated Agents]
        E --> L[Humanoids]
        F --> M[RGBSensor]
        F --> N[DepthSensor]
        G --> O[SPLMeasurement]
        G --> P[ObjectToGoalDistanceMeasurement]
        A --> Q[Habitat-Baselines (Training/Evaluation)]
        A --> R[Habitat-HITL (Human-in-the-Loop)]
    end
    subgraph "Habitat-Sim"
        B --> B1[Physics Engine]
        B --> B2[Rendering Engine]
        B --> B3[Scene Graph]
    end
    subgraph "Habitat-HITL"
        R --> R1[NetworkingProcess]
        R1 --> R2[NetworkManager]
        R2 --> R3[Client]
        R2 --> R4[InterprocessRecord]
        R4 --> R5[Keyframe]
    end
```
Sources: [README.md:14-26](), [README.md:26](), [habitat-lab/habitat/config/default_structured_configs.py:16-94](), [habitat-lab/habitat/sims/habitat_simulator/habitat_simulator.py:34-45](), [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:49-54](), [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:109-111](), [habitat-hitl/habitat_hitl/_internal/networking/networking_process.py:89-97](), [habitat-hitl/habitat_hitl/_internal/networking/interprocess_record.py:10-11](), [habitat-hitl/habitat_hitl/_internal/networking/keyframe_utils.py:10-11]()

### Diagram: Rearrangement Task Components

```mermaid
graph TD
    subgraph "Rearrangement Task"
        A[RearrangeSim] --> B(ArticulatedAgentManager)
        A --> C(RearrangeGraspManager)
        A --> D(KinematicRelationshipManager)
        A --> E(Receptacle System)
        A --> F(RearrangeEpisodeGenerator)
        E --> E1[Receptacle Class]
        E1 --> E2[OnTopOfReceptacle]
        F --> F1[Scene Samplers]
        F --> F2[Object Samplers]
        F --> F3[Articulated Object State Samplers]
        F --> F4[RearrangeEpisode]
        A --> G[DebugVisualizer]
        G --> G1[DebugObservation]
        G1 --> G2[stitch_image_matrix]
        G --> G3[draw_object_highlight]
    end
    subgraph "Habitat-Sim Utilities"
        H[sim_utilities.py] --> I[object_shortname_from_handle]
        H --> J[get_bb_for_object_id]
        H --> K[snap_down]
    end
    A -- "Extends" --> L(HabitatSim)
    F -- "Generates" --> F4
    E -- "Uses" --> H
```
Sources: [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:65-66](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:117-117](), [habitat-lab/habitat/tasks/rearrange/rearrange_grasp_manager.py:10-11](), [habitat-lab/habitat/tasks/rearrange/rearrange_sim.py:138-141](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:30-35](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:38-50](), [habitat-lab/habitat/datasets/rearrange/samplers/receptacle.py:33-34](), [habitat-lab/habitat/datasets/rearrange/rearrange_generator.py:53-56](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:7-7](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:82-84](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:48-51](), [habitat-lab/habitat/sims/habitat_simulator/debug_visualizer.py:173-177](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:21-29](), [habitat-lab/habitat/sims/habitat_simulator/sim_utilities.py:51-55](), [test/test_sim_utils.py:121-123]()