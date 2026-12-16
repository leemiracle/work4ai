<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 2 Core Architecture · fetched 2026-11-13 -->

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/env_base.py](robohive/envs/env_base.py)
- [robohive/envs/myo/base_v0.py](robohive/envs/myo/base_v0.py)
- [robohive/physics/mj_sim_scene.py](robohive/physics/mj_sim_scene.py)
- [robohive/physics/mjpy_sim_scene.py](robohive/physics/mjpy_sim_scene.py)
- [robohive/renderer/mj_renderer.py](robohive/renderer/mj_renderer.py)
- [robohive/renderer/mjpy_renderer.py](robohive/renderer/mjpy_renderer.py)
- [robohive/renderer/renderer.py](robohive/renderer/renderer.py)
- [robohive/robot/robot.py](robohive/robot/robot.py)
- [robohive/utils/implement_for.py](robohive/utils/implement_for.py)
- [robohive/utils/prompt_utils.py](robohive/utils/prompt_utils.py)

</details>



The RoboHive architecture is built as a multi-layered system designed to bridge the gap between high-level Reinforcement Learning (RL) algorithms and low-level robot hardware or physics simulations. It provides a unified interface where the same control logic can be deployed on a MuJoCo simulation or a physical robot with minimal changes.

### System Overview Diagram

The following diagram illustrates the relationship between the primary code entities and the logical layers of the system.

**RoboHive Entity Relationship**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task Environment"]
        Physical["Physical Hardware"]
        Sim["Physics Engine"]
    end

    subgraph "Code Entity Space"
        Env["class MujocoEnv"]
        Robot["class Robot"]
        Scene["class SimScene"]
        HwBase["class hardwareBase"]
        Renderer["class Renderer"]
    end

    Task --> Env
    Env --> Robot
    Env --> Scene
    Robot --> HwBase
    Scene --> Renderer
    Physical -.-> HwBase
    Sim -.-> Scene

    [robohive/envs/env_base.py:30-40]()
    [robohive/robot/robot.py:36-54]()
    [robohive/physics/sim_scene.py:21-35]()
```
**Sources:** [robohive/envs/env_base.py:30-40](), [robohive/robot/robot.py:36-54](), [robohive/physics/sim_scene.py:21-35]()

---

## 2.1 MujocoEnv Base Class
The `MujocoEnv` class in `robohive/envs/env_base.py` serves as the foundational Markov Decision Process (MDP) abstraction. It inherits from `gym.Env` and integrates RoboHive-specific features like `ObsVecDict` for structured observations.

Key responsibilities include:
*   **Lifecycle Management**: Handling `_setup`, `reset`, and `step` sequences.
*   **Observation Pipeline**: Using `obs_keys` to filter and concatenate simulation data into flat vectors.
*   **State Serialization**: Methods for getting and setting the full environment state (physics + robot state).

For a deep dive into the environment lifecycle and observation processing, see [MujocoEnv Base Class](#2.1).

**Sources:** [robohive/envs/env_base.py:30-64](), [robohive/envs/env_base.py:121-124]()

---

## 2.2 Robot and Hardware Abstraction
The `Robot` class provides a unified viewpoint of the robot, whether it is running in simulation (`sim`) or on physical hardware (`hdr`).

*   **Mode Switching**: Controlled by the `is_hardware` flag.
*   **Sensor Caching**: Maintains a `_sensor_cache` to handle asynchronous hardware feedback.
*   **Actuation**: Normalizes control inputs and manages safety processing before sending commands to either `mj_sim` or the hardware interface.
*   **Hardware Interfaces**: Concrete implementations for Franka, Dynamixel, and Robotiq are managed via the `hardware_init` flow.

For details on hardware integration and sensor injection, see [Robot and Hardware Abstraction](#2.2).

**Sources:** [robohive/robot/robot.py:36-60](), [robohive/robot/robot.py:117-156]()

---

## 2.3 Physics Simulation Layer
RoboHive abstracts the underlying physics engine through the `SimScene` class. This allows the framework to support multiple backends while maintaining a consistent API for the environment.

| Component | Description | Code Entity |
| :--- | :--- | :--- |
| **Backend** | Native MuJoCo or Legacy | `SimBackend` Enum |
| **Scene Manager** | Handles model loading and stepping | `DMSimScene` |
| **Legacy Support** | Support for `mujoco_py` | `MjPySimScene` |
| **Substepping** | Internal simulation steps per env step | `advance(substeps)` |

The system supports loading models from XML or MJB files and provides utilities for "XML surgery" (runtime model modification). For details, see [Physics Simulation Layer](#2.3).

**Sources:** [robohive/physics/mj_sim_scene.py:24-50](), [robohive/physics/mjpy_sim_scene.py:35-58]()

---

## 2.4 Rendering Pipeline
The rendering pipeline is decoupled from the physics state, allowing for flexible visualization and data collection.

**Rendering Pipeline Flow**
```mermaid
sequenceDiagram
    participant E as MujocoEnv
    participant S as SimScene
    participant R as MJRenderer
    participant V as MuJoCo Viewer

    E->>S: advance(substeps, render=True)
    S->>R: render_to_window()
    R->>V: launch_passive()
    V-->>R: sync()
    E->>R: render_offscreen(width, height)
    R-->>E: rgb_array
```

The `Renderer` abstract base class is implemented by `MJRenderer` (native MuJoCo) and `MjPyRenderer`. It supports:
*   **Onscreen Rendering**: Passive viewers for interactive debugging.
*   **Offscreen Rendering**: Generating RGB, Depth, and Segmentation maps for visual RL.
*   **Camera Management**: Managing camera intrinsic/extrinsic parameters via `set_free_camera_settings`.

For details on the rendering backends and camera management, see [Rendering Pipeline](#2.4).

**Sources:** [robohive/renderer/renderer.py:31-60](), [robohive/renderer/mj_renderer.py:26-52](), [robohive/renderer/mj_renderer.py:84-131]()

---

