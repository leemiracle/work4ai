<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 8 Glossary · fetched 2026-11-13 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [robohive/envs/env_base.py](robohive/envs/env_base.py)
- [robohive/envs/myo/assets/myo_relief.npy](robohive/envs/myo/assets/myo_relief.npy)
- [robohive/envs/myo/base_v0.py](robohive/envs/myo/base_v0.py)
- [robohive/envs/myo/myobase/__init__.py](robohive/envs/myo/myobase/__init__.py)
- [robohive/envs/myo/myobase/baoding_v1.py](robohive/envs/myo/myobase/baoding_v1.py)
- [robohive/envs/myo/myobase/walk_v0.py](robohive/envs/myo/myobase/walk_v0.py)
- [robohive/envs/myo/myochallenge/chasetag_v0.py](robohive/envs/myo/myochallenge/chasetag_v0.py)
- [robohive/envs/myo/myomimic/__init__.py](robohive/envs/myo/myomimic/__init__.py)
- [robohive/envs/myo/myomimic/myomimic_v0.py](robohive/envs/myo/myomimic/myomimic_v0.py)
- [robohive/envs/tcdm/track.py](robohive/envs/tcdm/track.py)
- [robohive/logger/examine_logs.py](robohive/logger/examine_logs.py)
- [robohive/logger/examine_reference.py](robohive/logger/examine_reference.py)
- [robohive/logger/grouped_datasets.py](robohive/logger/grouped_datasets.py)
- [robohive/logger/roboset_logger.py](robohive/logger/roboset_logger.py)
- [robohive/physics/mj_sim_scene.py](robohive/physics/mj_sim_scene.py)
- [robohive/physics/mjpy_sim_scene.py](robohive/physics/mjpy_sim_scene.py)
- [robohive/renderer/mj_renderer.py](robohive/renderer/mj_renderer.py)
- [robohive/renderer/mjpy_renderer.py](robohive/renderer/mjpy_renderer.py)
- [robohive/renderer/renderer.py](robohive/renderer/renderer.py)
- [robohive/robot/robot.py](robohive/robot/robot.py)
- [robohive/tests/test_logger.py](robohive/tests/test_logger.py)
- [robohive/tests/test_myo.py](robohive/tests/test_myo.py)
- [robohive/utils/implement_for.py](robohive/utils/implement_for.py)
- [robohive/utils/prompt_utils.py](robohive/utils/prompt_utils.py)
- [setup.py](setup.py)
- [setup/README.md](setup/README.md)
- [setup/env.yaml](setup/env.yaml)

</details>



This glossary provides technical definitions for codebase-specific terms, abbreviations, and domain concepts used within RoboHive. It is intended to help engineers navigate the relationship between high-level robotics concepts and their specific implementations in the code.

## Core Concepts

### SimHive
The external asset management system used by RoboHive to handle large binary files (XMLs, meshes, and textures).
*   **Implementation**: Managed via `robohive_init` and `robohive_clean` entry points [setup.py:86-90]().
*   **Logic**: Uses `git submodules` and custom fetch scripts to synchronize assets like `myo_sim`, `franka_sim`, and `robel_sim` [README.md:35-37]().

### MujocoEnv
The foundational base class for all environments in RoboHive, inheriting from `gym.Env`.
*   **Implementation**: [robohive/envs/env_base.py:30-34]().
*   **Data Flow**: Orchestrates the lifecycle of the simulation, including `_setup`, `step`, and `reset` [robohive/envs/env_base.py:66-144]().

### ObsVecDict
A utility class that allows environments to manage observations as both flat vectors (for RL agents) and structured dictionaries (for debugging and complex reward functions).
*   **Implementation**: [robohive/envs/env_base.py:30]().
*   **Role**: Integrated into the `MujocoEnv` inheritance chain to handle `obs_keys` [robohive/envs/env_base.py:121-124]().

---

## Technical Terms & Abbreviations

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **`qpos`** | Joint positions (Generalized coordinates). | [robohive/envs/env_base.py:103]() |
| **`qvel`** | Joint velocities. | [robohive/envs/env_base.py:102]() |
| **`nu`** | Number of actuators/controls in the model. | [robohive/envs/env_base.py:97]() |
| **`nq`** | Number of generalized coordinates. | [robohive/robot/robot.py:32]() |
| **`mjtTrn`** | MuJoCo transmission types (e.g., joint, tendon). | [robohive/envs/env_base.py:108]() |
| **`mjtJoint`** | MuJoCo joint types (e.g., slide, hinge, free). | [robohive/envs/env_base.py:109]() |
| **`Trace`** | A container for grouped datasets (HDF5/Pickle). | [robohive/logger/grouped_datasets.py:45]() |
| **`DAPG`** | Demo-Augmented Policy Gradient (Hand Suite). | [README.md:50]() |

---

## System Architecture Diagrams

### 1. Environment Lifecycle: From Definition to Execution
This diagram bridges the natural language "Task" to the code entities that execute it.

**Task to Code Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Task (e.g., Franka Reach)"]
        Config["Configuration (XML/Reward)"]
    end

    subgraph "Code Entity Space"
        Registry["gym.register() in __init__.py"]
        EnvClass["MujocoEnv Class"]
        RobotObj["Robot Class"]
        Sim["SimScene (Physics)"]
    end

    Task --> Registry
    Config --> EnvClass
    Registry --> EnvClass
    EnvClass --> RobotObj
    EnvClass --> Sim
    RobotObj -->|Manages| Actuators["Actuators (mj_sim.model.nu)"]
    Sim -->|Steps| MjStep["sim.advance()"]
```
**Sources:** [robohive/envs/env_base.py:30-144](), [robohive/robot/robot.py:36-83](), [robohive/envs/myo/myobase/__init__.py:14-21]()

### 2. Robot Abstraction Layer (Sim vs. Hardware)
This diagram shows how the `Robot` class abstracts the physical hardware and the simulation.

**Robot Entity Space**
```mermaid
graph LR
    subgraph "Logic Layer"
        Robot["class Robot"]
        Config["robot_config (dict)"]
    end

    subgraph "Interface Layer"
        SimScene["class SimScene"]
        HwBase["Hardware Interfaces"]
    end

    subgraph "Concrete Implementations"
        Franka["FrankaArm"]
        Dxl["dxl (Dynamixel)"]
        RS["RealSense"]
    end

    Robot --> Config
    Robot --> SimScene
    Robot --> HwBase
    HwBase --> Franka
    HwBase --> Dxl
    HwBase --> RS
```
**Sources:** [robohive/robot/robot.py:36-156](), [robohive/physics/sim_scene.py:20]()

---

## Domain Concepts

### Muscle Conditions (MyoSuite)
Specific physiological variants applied to musculoskeletal models to simulate medical conditions.
*   **Sarcopenia**: Muscle thinning/weakening.
*   **Fatigue**: Reduction in force production over time.
*   **Re-afferentation**: Tendon transfer simulation.
*   **Implementation**: Handled via `register_env_variant` which modifies `muscle_condition` in the environment `kwargs` [robohive/envs/myo/myobase/__init__.py:22-46]().

### Trace Logging
The system for recording trajectories for imitation learning or analysis.
*   **TraceType**: Enum defining the schema, either `ROBOHIVE` (standard) or `ROBOSET` (multi-modal dataset format) [robohive/logger/grouped_datasets.py:25-30]().
*   **Grouped Datasets**: Organization of data into `groups` (e.g., 'env_attributes', 'observations') and `datasets` (e.g., 'qpos', 'rgb_left') [robohive/logger/grouped_datasets.py:13-16]().

### Prompt Verbosity
A custom utility to manage console output levels across the framework.
*   **Levels**: `ALL`, `INFO`, `WARN`, `ERROR`, `ONCE`, `ALWAYS`, `SILENT` [robohive/utils/prompt_utils.py:19-27]().
*   **Implementation**: Uses the `ROBOHIVE_VERBOSITY` environment variable [robohive/utils/prompt_utils.py:35]().

---

## Code Structure Summary

| Module | Purpose | Key Files |
| :--- | :--- | :--- |
| **`robohive.envs`** | Environment definitions and base classes. | `env_base.py`, `obs_vec_dict.py` |
| **`robohive.robot`** | Hardware abstraction and sensor/actuator management. | `robot.py` |
| **`robohive.physics`** | MuJoCo simulation wrappers and scene management. | `sim_scene.py`, `mj_sim_scene.py` |
| **`robohive.renderer`** | Offscreen and onscreen rendering pipelines. | `renderer.py`, `mj_renderer.py` |
| **`robohive.logger`** | Data collection, logging, and trajectory tools. | `grouped_datasets.py`, `examine_logs.py` |
| **`robohive.utils`** | Math, kinematics, and prompt utilities. | `quat_math.py`, `prompt_utils.py` |

**Sources:** [setup.py:36-43](), [README.md:19-30](), [robohive/envs/env_base.py:1-30]()