<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 10 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CITATION_MS2.cff](CITATION_MS2.cff)
- [README.md](README.md)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/roadmap/index.md](docs/source/roadmap/index.md)
- [docs/source/user_guide/additional_resources/community_projects.md](docs/source/user_guide/additional_resources/community_projects.md)
- [docs/source/user_guide/data_collection/teleoperation.md](docs/source/user_guide/data_collection/teleoperation.md)
- [docs/source/user_guide/index.md](docs/source/user_guide/index.md)
- [docs/source/user_guide/tutorials/custom_tasks/advanced.md](docs/source/user_guide/tutorials/custom_tasks/advanced.md)
- [mani_skill/agents/controllers/base_controller.py](mani_skill/agents/controllers/base_controller.py)
- [mani_skill/agents/controllers/pd_ee_pose.py](mani_skill/agents/controllers/pd_ee_pose.py)
- [mani_skill/agents/controllers/pd_joint_pos.py](mani_skill/agents/controllers/pd_joint_pos.py)
- [mani_skill/agents/controllers/utils/kinematics.py](mani_skill/agents/controllers/utils/kinematics.py)
- [mani_skill/agents/robots/allegro_hand/allegro.py](mani_skill/agents/robots/allegro_hand/allegro.py)
- [mani_skill/agents/robots/dclaw/dclaw.py](mani_skill/agents/robots/dclaw/dclaw.py)
- [mani_skill/agents/robots/fetch/fetch.py](mani_skill/agents/robots/fetch/fetch.py)
- [mani_skill/agents/robots/trifingerpro/trifingerpro.py](mani_skill/agents/robots/trifingerpro/trifingerpro.py)
- [mani_skill/envs/sapien_env.py](mani_skill/envs/sapien_env.py)
- [mani_skill/envs/scene.py](mani_skill/envs/scene.py)
- [mani_skill/envs/utils/system/backend.py](mani_skill/envs/utils/system/backend.py)
- [mani_skill/examples/demo_random_action.py](mani_skill/examples/demo_random_action.py)
- [mani_skill/render/utils.py](mani_skill/render/utils.py)
- [mani_skill/utils/building/actor_builder.py](mani_skill/utils/building/actor_builder.py)
- [mani_skill/utils/building/articulation_builder.py](mani_skill/utils/building/articulation_builder.py)
- [mani_skill/utils/building/ground.py](mani_skill/utils/building/ground.py)
- [mani_skill/utils/common.py](mani_skill/utils/common.py)
- [mani_skill/utils/scene_builder/table/scene_builder.py](mani_skill/utils/scene_builder/table/scene_builder.py)
- [mani_skill/utils/structs/actor.py](mani_skill/utils/structs/actor.py)
- [mani_skill/utils/structs/articulation.py](mani_skill/utils/structs/articulation.py)
- [mani_skill/utils/structs/articulation_joint.py](mani_skill/utils/structs/articulation_joint.py)
- [mani_skill/utils/structs/base.py](mani_skill/utils/structs/base.py)
- [mani_skill/utils/structs/link.py](mani_skill/utils/structs/link.py)
- [mani_skill/utils/structs/pose.py](mani_skill/utils/structs/pose.py)
- [mani_skill/utils/structs/types.py](mani_skill/utils/structs/types.py)
- [tests/test_ik_controller.py](tests/test_ik_controller.py)

</details>



This page provides definitions for codebase-specific terms, jargon, and domain concepts used throughout ManiSkill. It serves as a technical reference for onboarding engineers to understand the implementation details and data flow of the system.

## Core Simulation Concepts

### ManiSkillScene
The `ManiSkillScene` is a high-level manager that abstracts the difference between CPU (single-scene) and GPU (multi-scene) simulation. In GPU mode, it manages multiple SAPIEN sub-scenes and ensures that operations (like setting poses or velocities) are broadcast across all parallel environments.

*   **Implementation**: It wraps `sapien.Scene` and manages sub-scenes [mani_skill/envs/scene.py:42-78]().
*   **Key Function**: It maintains a `_reset_mask` to handle partial environment resets, ensuring only specific sub-scenes are modified during a reset cycle [mani_skill/envs/scene.py:97-101]().

Sources: [mani_skill/envs/scene.py:42-101]()

### BaseEnv
The foundational Gymnasium-compatible class for all ManiSkill tasks. It handles the lifecycle of the simulation, including reconfiguration, observation generation, and reward calculation.

*   **Implementation**: Inherits from `gym.Env` [mani_skill/envs/sapien_env.py:45-46]().
*   **Data Flow**: Manages parallel environments (`num_envs`), simulation backends (`sim_backend`), and render backends (`render_backend`) [mani_skill/envs/sapien_env.py:48-111]().

Sources: [mani_skill/envs/sapien_env.py:45-111]()

### Sim Backend & BackendInfo
Refers to the physics engine backend and hardware device configurations used for simulation and rendering.
*   **physx_cpu**: Standard PhysX simulation running on the CPU. Limited to `num_envs=1` [mani_skill/envs/utils/system/backend.py:28-36]().
*   **physx_cuda**: GPU-accelerated PhysX simulation using CUDA buffers [mani_skill/envs/utils/system/backend.py:28-36]().
*   **BackendInfo**: Dataclass holding resolved simulation device, backend name, render device, and render backend [mani_skill/envs/utils/system/backend.py:14-26]().

Sources: [mani_skill/envs/utils/system/backend.py:14-36]()

---

## Code Entity Space Mappings

The following diagrams bridge natural language concepts to their concrete code entities and classes within the ManiSkill codebase.

**Simulation Architecture Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["ParallelEnvironment"]
        B["PhysicsObject"]
        C["BackendConfiguration"]
    end

    subgraph "CodeEntitySpace"
        A1["BaseEnv"]
        A2["ManiSkillScene"]
        B1["Actor"]
        B2["Articulation"]
        C1["BackendInfo"]
        C2["parse_sim_and_render_backend"]
    end

    A --- A1
    A1 --> A2
    B --- B1
    B --- B2
    C --- C1
    C1 --- C2
```
Sources: [mani_skill/envs/sapien_env.py:45-111](), [mani_skill/envs/scene.py:42-78](), [mani_skill/envs/utils/system/backend.py:14-26](), [mani_skill/utils/structs/actor.py:24-32](), [mani_skill/utils/structs/articulation.py:27-47]().

**Agent and Controller Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentControl"]
        B["JointControl"]
    end

    subgraph "CodeEntitySpace"
        A1["BaseAgent"]
        A2["MultiAgent"]
        B1["BaseController"]
        B2["ArticulationJoint"]
    end

    A --- A1
    A1 --- A2
    B --- B1
    B1 --> B2
```
Sources: [mani_skill/envs/sapien_env.py:19-20](), [mani_skill/utils/structs/articulation_joint.py:24-41]()

---

## Physics Wrappers (Structs)

ManiSkill uses `BaseStruct` subclasses to wrap SAPIEN/PhysX objects. These structs handle batched data efficiently, especially in GPU simulation where object states reside in contiguous memory buffers (`cuda_rigid_body_data`, `cuda_articulation_qpos`, etc.).

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **Actor** | A wrapper for rigid bodies (`sapien.Entity` with dynamic/static/kinematic components). Handles batched poses and velocities. | [mani_skill/utils/structs/actor.py:24-47]() |
| **Articulation** | A wrapper for multi-link robotic structures (`physx.PhysxArticulation`), managing links, joints, and generalized coordinates. | [mani_skill/utils/structs/articulation.py:27-61]() |
| **Link** | A single component of an Articulation (`physx.PhysxArticulationLinkComponent`). | [mani_skill/utils/structs/link.py:26-48]() |
| **ArticulationJoint** | A wrapper around articulation joints (`physx.PhysxArticulationJoint`), managing `qpos`, `qvel`, and drive targets. | [mani_skill/utils/structs/articulation_joint.py:24-41]() |
| **Pose** | A batched representation of position `p` and quaternion `q`. | [mani_skill/utils/structs/pose.py:1-20]() |

Sources: [mani_skill/utils/structs/actor.py:24-47](), [mani_skill/utils/structs/articulation.py:27-61](), [mani_skill/utils/structs/link.py:26-48](), [mani_skill/utils/structs/articulation_joint.py:24-41](), [mani_skill/utils/structs/base.py:21-66]()

### Merged Structs
A "Merged" struct (e.g., a merged `Actor` or `Link`) is a view that manages multiple heterogeneous objects as if they were a single batched entity. This is used when parallel environments contain different objects (e.g., picking different YCB objects in each sub-scene).

*   **Implementation**: Created via `Actor.merge` [mani_skill/utils/structs/actor.py:100-126]() or `Link.merge` [mani_skill/utils/structs/link.py:78-119]().

Sources: [mani_skill/utils/structs/actor.py:100-126](), [mani_skill/utils/structs/link.py:78-119]()

---

## Infrastructure and Utilities

### Observation and Control Configurations
*   **Observation Modes (`obs_mode`)**: Determines what data is returned by `env.step()`, configured in `BaseEnv` (e.g., `"state"`, `"sensor_data"`, `"rgbd"`, `"pointcloud"`) [mani_skill/envs/sapien_env.py:53-56]().
*   **Control Modes (`control_mode`)**: Defines action space mappings for agents, such as joint position control or end-effector pose control [mani_skill/envs/sapien_env.py:59-61]().

Sources: [mani_skill/envs/sapien_env.py:45-111](), [mani_skill/utils/structs/articulation_joint.py:24-41]()