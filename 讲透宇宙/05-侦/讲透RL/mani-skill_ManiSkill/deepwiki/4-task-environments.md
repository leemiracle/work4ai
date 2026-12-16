<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 4 Task Environments · fetched 2026-11-13 -->

# Task Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generate_task_docs.py](docs/generate_task_docs.py)
- [docs/source/_static/env_thumbnails/ManiSkill-HAB_rt_poster.png](docs/source/_static/env_thumbnails/ManiSkill-HAB_rt_poster.png)
- [docs/source/_static/env_thumbnails/ManiSkill-HAB_rt_thumb.png](docs/source/_static/env_thumbnails/ManiSkill-HAB_rt_thumb.png)
- [docs/source/_static/videos/panda_random_actions.mp4](docs/source/_static/videos/panda_random_actions.mp4)
- [docs/source/tasks/control/index.md](docs/source/tasks/control/index.md)
- [docs/source/tasks/drawing/index.md](docs/source/tasks/drawing/index.md)
- [docs/source/tasks/external/index.md](docs/source/tasks/external/index.md)
- [docs/source/tasks/mobile_manipulation/index.md](docs/source/tasks/mobile_manipulation/index.md)
- [docs/source/tasks/quadruped/index.md](docs/source/tasks/quadruped/index.md)
- [docs/source/user_guide/tutorials/images/anymal-visual-collision.png](docs/source/user_guide/tutorials/images/anymal-visual-collision.png)
- [docs/source/user_guide/tutorials/images/loaded_anymal_panda_0.png](docs/source/user_guide/tutorials/images/loaded_anymal_panda_0.png)
- [docs/source/user_guide/tutorials/images/loaded_anymal_panda_keyframe.png](docs/source/user_guide/tutorials/images/loaded_anymal_panda_keyframe.png)
- [docs/source/user_guide/tutorials/images/panda_robot_camera_lines.png](docs/source/user_guide/tutorials/images/panda_robot_camera_lines.png)
- [figures/environment_demos/ManiSkill-HAB_rt.mp4](figures/environment_demos/ManiSkill-HAB_rt.mp4)
- [mani_skill/envs/tasks/empty_env.py](mani_skill/envs/tasks/empty_env.py)

</details>



This page provides a high-level overview of the task categories available in ManiSkill. It explains how new environments are registered, how task documentation is generated [docs/generate_task_docs.py](), and serves as a parent page linking to detailed child pages for each task family.

ManiSkill offers a diverse set of environments built upon the `BaseEnv` class [mani_skill/envs/sapien_env.py](), providing a consistent interface for simulation, control, observation, and reward computation.

## Task Registration and Documentation Generation

New tasks in ManiSkill are registered using the `@register_env` decorator [mani_skill/utils/registration.py](). This integrates the environment with Gymnasium's registry and enables seamless instantiation via `gym.make()`. When defining a custom task, developers inherit from `BaseEnv` [mani_skill/envs/sapien_env.py]() and implement lifecycle hooks such as `_load_scene`, `_initialize_episode`, `evaluate`, and `compute_dense_reward`.

Additionally, ManiSkill includes an automated task documentation generation pipeline [docs/generate_task_docs.py]() that inspects registered environments, extracts task metadata, and builds standardized task cards and tables across categories.

```python
# Example of task registration and structure in ManiSkill
from mani_skill.utils.registration import register_env
from mani_skill.envs.sapien_env import BaseEnv

@register_env("MyCustomTask-v1", max_episode_steps=200)
class MyCustomTask(BaseEnv):
    def _load_scene(self, options: dict):
        # Load objects and set up scene geometry
        pass

    def _initialize_episode(self, env_idx: torch.Tensor, options: dict):
        # Reset and randomize robot and object states
        pass

    def evaluate(self):
        # Compute success and failure metrics
        return {"success": torch.tensor(False)}
```
Sources:
- [mani_skill/utils/registration.py]()
- [mani_skill/envs/sapien_env.py]()
- [docs/generate_task_docs.py]()

## Task Environment Categories

ManiSkill organizes its tasks into several distinct categories covering tabletop manipulation, articulated object interaction, locomotion, drawing, and mobile manipulation.

### Diagram: ManiSkill Task Categories and Code Entities

```mermaid
graph TD
    A["Task Environments"] --> B["Tabletop Manipulation Tasks"];
    A --> C["Dexterity, Drawing, Quadruped, Humanoid Tasks"];
    A --> D["Mobile Manipulation and Scene-Based Tasks"];
    A --> E["Digital Twins and Sim2Real Tasks"];
    A --> F["Custom Task Development"];

    B --> B1["PickCube-v1", "StackCube-v1", "PegInsertionSide-v1", "TurnFaucet-v1"];
    C --> C1["DrawTriangle-v1", "AnymalC-Reach-v1", "MS-CartpoleBalance-v1", "MS-HumanoidRun-v1"];
    D --> D1["OpenCabinetDrawer-v1", "RoboCasaKitchen-v1", "ManiSkill-HAB"];
    E --> E1["BaseDigitalTwinEnv", "BridgeDatasetEval", "Sim2RealEnv"];
    F --> F1["BaseEnv", "@register_env", "EmptyEnv"];
```
Sources:
- [docs/source/tasks/control/index.md]()
- [docs/source/tasks/drawing/index.md]()
- [docs/source/tasks/quadruped/index.md]()
- [docs/source/tasks/mobile_manipulation/index.md]()
- [mani_skill/envs/tasks/empty_env.py]()

### Tabletop Manipulation Tasks

This category includes a suite of tasks performed on a tabletop surface, typically involving a robotic arm (such as a Panda or XArm) manipulating objects like cubes, pegs, and faucets. These tasks test fine-grained manipulation, contact physics, and reward shaping.

For details, see [Tabletop Manipulation Tasks](#4.1).

Sources:
- [mani_skill/envs/sapien_env.py]()

### Dexterity, Drawing, Quadruped, and Humanoid Tasks

This category covers whole-body control, locomotion, and non-traditional end-effector tasks. It includes drawing tasks [docs/source/tasks/drawing/index.md](), quadruped locomotion and reaching tasks with robots like ANYmal and Unitree Go2 [docs/source/tasks/quadruped/index.md](), and classical control benchmarks ported from `dm_control` (e.g., Ant, Cartpole, Hopper, Humanoid) running with GPU parallelization [docs/source/tasks/control/index.md]().

For details, see [Dexterity, Drawing, Quadruped, and Humanoid Tasks](#4.2).

Sources:
- [docs/source/tasks/control/index.md]()
- [docs/source/tasks/drawing/index.md]()
- [docs/source/tasks/quadruped/index.md]()

### Mobile Manipulation and Scene-Based Tasks

Mobile manipulation tasks involve robots mounted on mobile bases (such as Fetch or Stretch) operating in large workspaces, opening cabinets [docs/source/tasks/mobile_manipulation/index.md](), navigating rooms, or executing complex instructions in kitchen environments like RoboCasa. Scene-based tasks integrate builders like ReplicaCAD and AI2THOR.

For details, see [Mobile Manipulation and Scene-Based Tasks](#4.3).

Sources:
- [docs/source/tasks/mobile_manipulation/index.md]()

### Digital Twins and Sim2Real Tasks

This category bridges simulation and the real world. It includes infrastructure for evaluating policies on real datasets (e.g., Bridge data) and specialized environments utilizing `BaseDigitalTwinEnv` which supports visual domain randomization and greenscreening to overlay simulated objects onto real-world backgrounds.

For details, see [Digital Twins and Sim2Real Tasks](#4.4).

Sources:
- [mani_skill/envs/tasks/digital_twins/base_env.py]()

### Custom Task Development

For users wishing to build their own tasks, ManiSkill provides a modular template system. Developers can inherit from `BaseEnv` [mani_skill/envs/sapien_env.py](), leverage primitive or URDF asset loaders, configure multiple robots, and register custom environments using `@register_env` [mani_skill/utils/registration.py]().

For details, see [Custom Task Development](#4.5).

Sources:
- [mani_skill/envs/sapien_env.py]()
- [mani_skill/utils/registration.py]()

## Gymnasium Integration

ManiSkill environments conform to the Gymnasium standard and support parallel vector execution on the GPU via `ManiSkillVectorEnv`, as well as CPU-compatible wrappers for traditional libraries.

```mermaid
graph TD
    A["Gymnasium API"] --> B["gym.make()"];
    B --> C["ManiSkill Environments"];
    C --> D["BaseEnv"];
    D --> E["ManiSkillVectorEnv"];
    E --> F["GPU Parallel PhysX Simulation"];
    C --> G["CPUGymWrapper"];
    G --> H["CPU NumPy Environment"];
```
Sources:
- [mani_skill/vector/wrappers/gymnasium.py]()
- [mani_skill/utils/wrappers/gymnasium.py]()
- [mani_skill/envs/sapien_env.py]()

---

