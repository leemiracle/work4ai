<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 9 Utilities and Developer Tools · fetched 2026-11-13 -->

# Utilities and Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/demos/gallery.md](docs/source/user_guide/demos/gallery.md)
- [docs/source/user_guide/demos/index.md](docs/source/user_guide/demos/index.md)
- [docs/source/user_guide/demos/scripts.md](docs/source/user_guide/demos/scripts.md)
- [docs/source/user_guide/learning_from_demos/index.md](docs/source/user_guide/learning_from_demos/index.md)
- [mani_skill/agents/__init__.py](mani_skill/agents/__init__.py)
- [mani_skill/agents/base_real_agent.py](mani_skill/agents/base_real_agent.py)
- [mani_skill/agents/controllers/__init__.py](mani_skill/agents/controllers/__init__.py)
- [mani_skill/agents/controllers/pd_base_vel.py](mani_skill/agents/controllers/pd_base_vel.py)
- [mani_skill/agents/controllers/pd_joint_vel.py](mani_skill/agents/controllers/pd_joint_vel.py)
- [mani_skill/agents/robots/allegro_hand/allegro_touch.py](mani_skill/agents/robots/allegro_hand/allegro_touch.py)
- [mani_skill/utils/sapien_utils.py](mani_skill/utils/sapien_utils.py)

</details>



ManiSkill provides a comprehensive suite of utility modules and developer-facing tools designed to simplify 3D geometry operations, streamline environment debugging, and ensure codebase reliability through automated testing. These utilities bridge the gap between low-level SAPIEN physics and high-level robot learning workflows.

## Core Utility Architecture

The utility ecosystem is organized into several functional areas, primarily focusing on batched data structures that support both CPU and GPU simulation backends.

### Structural Wrappers
At the heart of the utility layer are the `structs`, which provide a unified API for interacting with simulation objects. These classes wrap SAPIEN/PhysX entities to provide batched properties (e.g., fetching poses for 1000 parallel environments in one tensor call).

*   **`BaseStruct`**: The base generic class for all managed objects [mani_skill/utils/structs/base.py:22-33]().
*   **`Actor`**: Manages rigid bodies (static, kinematic, or dynamic) [mani_skill/utils/structs/actor.py:25-47]().
*   **`Articulation`**: Manages complex multi-link robots or objects [mani_skill/utils/structs/articulation.py:28-61]().
*   **`Link` & `ArticulationJoint`**: Manage the components of an articulation [mani_skill/utils/structs/link.py:27-48](); [mani_skill/utils/structs/articulation_joint.py:25-43]().

### Common Helpers
The `common` and `sapien_utils` modules provide essential functions for tensor manipulation and SAPIEN object lookup.
*   **Tensor Mapping**: `to_tensor` and `to_cpu_tensor` handle moving data between devices and converting numpy/list types to torch [mani_skill/utils/common.py:162-207]().
*   **Object Lookup**: `get_obj_by_name` and `get_objs_by_names` are used extensively to find specific links or joints within a robot's URDF [mani_skill/utils/sapien_utils.py:29-75]().

### Relationship: Simulation Concepts to Code Entities

The following diagram illustrates how natural language simulation concepts map to specific classes and files within the `mani_skill.utils` namespace.

**Concept to Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        N1[""The Robot's Pose""]
        N2[""Net Contact Force""]
        N3[""Batch of Objects""]
        N4[""Joint Position""]
    end

    subgraph "CodeEntitySpace"
        E1["Pose class [mani_skill/utils/structs/pose.py]"]
        E2["get_net_contact_forces() [mani_skill/utils/structs/base.py]"]
        E3["Actor.merge() [mani_skill/utils/structs/actor.py]"]
        E4["ArticulationJoint.qpos [mani_skill/utils/structs/articulation_joint.py]"]
    end

    N1 --> E1
    N2 --> E2
    N3 --> E3
    N4 --> E4
```
Sources: [mani_skill/utils/structs/pose.py:39-91](), [mani_skill/utils/structs/base.py:120-144](), [mani_skill/utils/structs/actor.py:100-126](), [mani_skill/utils/structs/articulation_joint.py:92-105]()

---

## Geometry and Math Utilities
ManiSkill includes a robust set of geometry tools specifically optimized for robotics. This includes a `Pose` wrapper that re-implements the SAPIEN Pose API in a batched, torch-compatible format [mani_skill/utils/structs/pose.py:39-49]().

Key features include:
*   **Rotation Conversions**: Tools for SO3, quaternions, and Euler angles.
*   **Trimesh Integration**: Utilities for mesh processing and collision mesh extraction [mani_skill/utils/geometry/trimesh_utils.py]().
*   **SAPIEN Helpers**: Pose manipulation and link lookup helpers [mani_skill/utils/sapien_utils.py]().

For details, see [Geometry and Math Utilities](#9.1).

---

## Visualization and Demo Scripts
The codebase provides several developer scripts to verify environment setups, robot configurations, and sensor outputs. These scripts are located in `mani_skill/examples/`.

| Script | Purpose |
| :--- | :--- |
| `demo_manual_control.py` | Allows keyboard/UI control of robots using various control modes [mani_skill/examples/demo_manual_control.py:35-46](). |
| `demo_robot.py` | Visualizes robot embodiments and their keyframes. |
| `demo_vis_pcd.py` | Debugs point cloud observations and camera configurations. |
| `renderer.py` | Utility for tiling multiple environment views and video creation [mani_skill/utils/visualization/renderer.py](). |

For details, see [Visualization and Demo Scripts](#9.2).

---

## Testing Infrastructure
To maintain stability, ManiSkill employs a comprehensive test suite that covers environment integrity, GPU/CPU parity, and core structural components.

**Testing Workflow Architecture**
```mermaid
graph LR
    subgraph "TestSuite"
        T1["test_envs.py"]
        T2["test_gpu_envs.py"]
        T3["test_structs"]
    end

    subgraph "ComponentsTested"
        C1["CPUGymnasiumAPI"]
        C2["PhysXCUDABackend"]
        C3["ActorLinkWrappers"]
    end

    T1 --> C1
    T2 --> C2
    T3 --> C3
```
Sources: [mani_skill/utils/structs/actor.py:1-25](), [mani_skill/utils/structs/articulation.py:1-28]()

The testing infrastructure includes:
*   **Environment Tests**: Verification of `step` and `reset` logic across backends.
*   **Structural Tests**: Validating `Actor`, `Link`, and `Articulation` behavior in parallel.
*   **Controller Tests**: Ensuring IK and PD controllers produce expected joint targets.

For details, see [Testing Infrastructure](#9.3).

---
**Sources:**
* [mani_skill/utils/structs/base.py:22-144]()
* [mani_skill/utils/structs/actor.py:25-126]()
* [mani_skill/utils/structs/articulation.py:28-111]()
* [mani_skill/utils/structs/pose.py:39-127]()
* [mani_skill/utils/common.py:162-189]()
* [mani_skill/utils/sapien_utils.py:29-75]()
* [mani_skill/examples/demo_manual_control.py:35-57]()

---

