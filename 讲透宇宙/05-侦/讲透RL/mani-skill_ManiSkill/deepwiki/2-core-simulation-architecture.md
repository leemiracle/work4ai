<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 2 Core Simulation Architecture · fetched 2026-11-13 -->

# Core Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/concepts/gpu_simulation.md](docs/source/user_guide/concepts/gpu_simulation.md)
- [docs/source/user_guide/concepts/simulation_101.md](docs/source/user_guide/concepts/simulation_101.md)
- [docs/source/user_guide/wrappers/record.md](docs/source/user_guide/wrappers/record.md)
- [mani_skill/envs/sapien_env.py](mani_skill/envs/sapien_env.py)
- [mani_skill/envs/scene.py](mani_skill/envs/scene.py)
- [mani_skill/envs/utils/system/backend.py](mani_skill/envs/utils/system/backend.py)
- [mani_skill/examples/demo_random_action.py](mani_skill/examples/demo_random_action.py)
- [mani_skill/render/utils.py](mani_skill/render/utils.py)
- [mani_skill/utils/building/actor_builder.py](mani_skill/utils/building/actor_builder.py)
- [mani_skill/utils/building/articulation_builder.py](mani_skill/utils/building/articulation_builder.py)
- [mani_skill/utils/building/ground.py](mani_skill/utils/building/ground.py)
- [mani_skill/utils/scene_builder/table/scene_builder.py](mani_skill/utils/scene_builder/table/scene_builder.py)
- [mani_skill/utils/structs/types.py](mani_skill/utils/structs/types.py)

</details>



ManiSkill's core simulation architecture is built upon the SAPIEN physics engine, providing a robust and flexible framework for robotic manipulation tasks. This page offers a high-level overview of the key components that constitute ManiSkill's simulation layer, including `BaseEnv` (the Gymnasium-compatible environment base class) [mani_skill/envs/sapien_env.py:45-46](), `ManiSkillScene` (which manages multiple parallel simulation scenes) [mani_skill/envs/scene.py:42-49](), and integration with SAPIEN's PhysX backend.

The design emphasizes batched operations and managed object wrappers to facilitate both single-environment CPU simulation and high-throughput GPU-parallelized simulation, making it suitable for various robot learning workflows.

For deep technical details, refer to the child pages:
- [BaseEnv and ManiSkillScene](#2.1) — BaseEnv, ManiSkillScene, lifecycle, observation/reward/control modes, SimConfig types.
- [Physics Object Wrappers (Actor, Articulation, Link, Pose)](#2.2) — Batched wrappers for SAPIEN PhysX objects, merge pattern, state APIs, contact forces.
- [Scene Building and Asset Loading](#2.3) — ActorBuilder, ArticulationBuilder, SceneBuilder base, URDF/MJCF loaders, primitives, PartNet-Mobility, YCB, registration.
- [Scene Builders: Tables, ReplicaCAD, AI2THOR, RoboCasa](#2.4) — Built-in scene builders and SceneManipulationEnv base; build/init configs; heterogeneous scenes.
- [Observations and Sensors](#2.5) — Observation modes, CameraConfig, BaseSensor, shader packs, texture types, sensor domain randomization.

## BaseEnv and ManiSkillScene

The `BaseEnv` class [mani_skill/envs/sapien_env.py:45-46]() serves as the foundation for all ManiSkill environments, inheriting from Gymnasium's `gym.Env`. It encapsulates the core logic for environment initialization, stepping, rendering, and closing. A crucial component within `BaseEnv` is `ManiSkillScene` [mani_skill/envs/scene.py:42-49](), which manages underlying SAPIEN physics scenes (`sapien.Scene`) [mani_skill/envs/scene.py:44-46]().

`ManiSkillScene` abstracts away the complexities of handling multiple parallel simulation instances, especially when leveraging GPU acceleration. It maintains a list of sub-scenes and provides unified batched operations across them.

For a detailed understanding of lifecycle, observation/reward/control modes, and `SimConfig` types [mani_skill/utils/structs/types.py:77-96](), see [BaseEnv and ManiSkillScene](#2.1).

### Simulation Architecture and Flow

```mermaid
graph TD
    Init["gym.make"] --> BaseEnvInit["BaseEnv.__init__"]
    BaseEnvInit --> ParseBackend["parse_sim_and_render_backend"]
    ParseBackend --> SceneInit["ManiSkillScene.__init__"]
    SceneInit --> SapienScene["sapien.Scene()"]
    SapienScene --> PhysxSys["PhysxSystem (CPU/GPU)"]

    Reset["env.reset"] --> Reconf["BaseEnv._reconfigure"]
    Reconf --> SceneReconf["ManiSkillScene.reconfigure"]
    SceneReconf --> SceneBuild["Scene Building (ActorBuilder / ArticulationBuilder)"]
    SceneBuild --> GPUInit["gpu_init() (if GPU)"]
    GPUInit --> InitEpisode["_initialize_episode"]
    InitEpisode --> GPUApply["gpu_apply_*"]
    GPUApply --> Fetch["gpu_fetch_*"]

    Step["env.step"] --> StepAction["_step_action"]
    StepAction --> Target["gpu_apply_articulation_target_*"]
    Target --> SimStep["physx_system.step()"]
    SimStep --> StepFetch["gpu_fetch_*"]
    StepFetch --> Return["Return obs, reward, terminated, truncated, info"]
```
Sources:
- [mani_skill/envs/sapien_env.py:45-115]()
- [mani_skill/envs/scene.py:42-124]()
- [mani_skill/envs/utils/system/backend.py:52-107]()
- [mani_skill/utils/structs/types.py:77-96]()

## SAPIEN Physics Integration and Backends

ManiSkill relies on SAPIEN, which uses NVIDIA PhysX for rigid-body simulation. Simulation and rendering backends are parsed via `parse_sim_and_render_backend` [mani_skill/envs/utils/system/backend.py:52-107]().

- **CPU Backend (`physx_cpu`)**: Used when `num_envs == 1` [mani_skill/envs/sapien_env.py:94-95](), running single-environment CPU simulation.
- **GPU Backend (`physx_cuda`)**: Used when `num_envs > 1` [mani_skill/envs/sapien_env.py:95-96](), running parallel sub-scenes on the GPU.

Configuration is governed by `SimConfig` [mani_skill/utils/structs/types.py:77-96](), `SceneConfig` [mani_skill/utils/structs/types.py:37-56](), and `GPUMemoryConfig` [mani_skill/utils/structs/types.py:12-30]().

For details, see [BaseEnv and ManiSkillScene](#2.1) and [GPU Simulation Internals](#8.1).

Sources:
- [mani_skill/envs/sapien_env.py:94-100]()
- [mani_skill/envs/utils/system/backend.py:52-107]()
- [mani_skill/utils/structs/types.py:12-96]()

## Physics Object Wrappers (Actor, Articulation, Link, Pose)

ManiSkill provides batched Pythonic wrappers around SAPIEN physics objects in `mani_skill.utils.structs`:
- **`Actor`**: Wraps `sapien.Entity` for rigid bodies [docs/source/user_guide/concepts/gpu_simulation.md:65-70]().
- **`Articulation`**: Manages multi-link articulated systems with joint controls.
- **`Link`**: Represents individual articulation links.
- **`Pose`**: Batched wrapper around `sapien.Pose` [docs/source/user_guide/concepts/gpu_simulation.md:70-72]().

These support the merge pattern (`Actor.merge`, `Articulation.merge`) to view heterogenous objects across sub-scenes uniformly [docs/source/user_guide/concepts/gpu_simulation.md:73-75]().

For details, see [Physics Object Wrappers (Actor, Articulation, Link, Pose)](#2.2).

Sources:
- [mani_skill/utils/structs/actor.py]()
- [mani_skill/utils/structs/articulation.py]()
- [mani_skill/utils/structs/link.py]()
- [mani_skill/utils/structs/pose.py]()
- [docs/source/user_guide/concepts/gpu_simulation.md:65-75]()

## Scene Building and Asset Loading

Scene building utilizes specialized builder classes and loaders:
- **`ActorBuilder`**: Extends SAPIEN's builder to support multi-scene actor creation [mani_skill/utils/building/actor_builder.py:21-25]().
- **`ArticulationBuilder`**: Extends SAPIEN's builder for articulations [mani_skill/utils/building/articulation_builder.py:23-25]().
- **`SceneBuilder`**: Base class for reusable scene layouts (e.g. `build_ground` [mani_skill/utils/building/ground.py:18-44]()).
- **Assets**: Support for URDF, MJCF, PartNet-Mobility, and YCB datasets.

For details, see [Scene Building and Asset Loading](#2.3).

Sources:
- [mani_skill/utils/building/actor_builder.py:21-53]()
- [mani_skill/utils/building/articulation_builder.py:23-52]()
- [mani_skill/utils/building/ground.py:18-44]()

## Scene Builders: Tables, ReplicaCAD, AI2THOR, RoboCasa

ManiSkill includes built-in scene builders extending `SceneManipulationEnv` and `SceneBuilder`:
- **`TableSceneBuilder`**: Sets up tabletop environments and robot initializations [mani_skill/utils/scene_builder/table/scene_builder.py:16-18]().
- **`ReplicaCADSceneBuilder`, `AI2THORSceneBuilder`, `RoboCasaSceneBuilder`**: Provide complex indoor and household scene structures with custom build/init configs.

For details, see [Scene Builders: Tables, ReplicaCAD, AI2THOR, RoboCasa](#2.4).

Sources:
- [mani_skill/utils/scene_builder/table/scene_builder.py:16-18]()

## Observations and Sensors

Observations and sensors are managed through flexible modes and configurations:
- **Observation Modes**: `"state"`, `"state_dict"`, `"rgbd"`, `"pointcloud"`, etc. [mani_skill/envs/sapien_env.py:53-56]()
- **`CameraConfig` & `BaseSensor`**: Configures camera intrinsics, extrinsics, resolution, and shader packs (`minimal`, `default`, `rt`, `rt-fast`) [mani_skill/envs/sapien_env.py:69-71]().
- **Domain Randomization**: Supports randomized sensor parameters for sim-to-real transfer.

For details, see [Observations and Sensors](#2.5).

Sources:
- [mani_skill/envs/sapien_env.py:53-71]()
- [mani_skill/sensors/camera.py:10-20]()

---

