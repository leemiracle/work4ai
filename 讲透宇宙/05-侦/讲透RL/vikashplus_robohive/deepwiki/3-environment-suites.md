<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 3 Environment Suites · fetched 2026-11-13 -->

# Environment Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/envs/env_variants.py](robohive/envs/env_variants.py)
- [robohive/envs/fm/__init__.py](robohive/envs/fm/__init__.py)
- [robohive/envs/fm/franka_robotiq_data_v0.py](robohive/envs/fm/franka_robotiq_data_v0.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)

</details>



RoboHive provides a diverse collection of simulation environments organized into logical "Suites". Each suite represents a specific robot platform or a thematic collection of tasks (e.g., musculoskeletal modeling, dexterous manipulation, or multi-task kitchen environments). 

The environments are registered globally via the `robohive` module, which uses a diff-based registration pattern to track suite membership [robohive/__init__.py:37-96]().

## Suite Organization and Registration

RoboHive uses a structured import sequence to populate the environment registry. Each suite is imported sequentially, and the delta in the Gym registry is assigned to that specific suite's set.

### Global Suite Mapping
The following diagram illustrates how the `robohive` initialization process maps high-level suite names to their respective registration modules.

**Diagram: Suite Registration Flow**
```mermaid
graph TD
    INIT["robohive/__init__.py"] --> ARMS["robohive.envs.arms"]
    INIT --> MYO_B["robohive.envs.myo.myobase"]
    INIT --> MYO_C["robohive.envs.myo.myochallenge"]
    INIT --> MYO_D["robohive.envs.myo.myodm"]
    INIT --> FM["robohive.envs.fm"]
    INIT --> HANDS["robohive.envs.hands"]
    INIT --> CLAWS["robohive.envs.claws"]
    INIT --> MULTI["robohive.envs.multi_task"]
    INIT --> QUAD["robohive.envs.quadrupeds"]

    subgraph "Registry Entities"
        ARMS --> |"robohive_arm_suite"| GYM["gym.envs.registry"]
        MYO_B --> |"robohive_myobase_suite"| GYM
        FM --> |"robohive_fm_suite"| GYM
    end
```
Sources: [robohive/__init__.py:40-96]()

---

## Arm Manipulation Suite
This suite focuses on industrial and collaborative robot arms, primarily the **Franka Emika Panda** and **Fetch** robots. It includes fundamental manipulation primitives such as reaching, pushing, and pick-and-place. These environments often utilize `ReachBaseV0` and `PickPlaceV0` as foundation classes.

For details, see [Arm Manipulation Suite](#3.1).

---

## Dexterous Hand Suite (ADROIT/DAPG)
Based on the Shadow Hand (Adroit) platform, this suite contains highly complex dexterous manipulation tasks including the classic DAPG set: Hammer, Pen, Relocate, and Door. It also includes the Baoding ball rotation task. These environments are characterized by high-dimensional action spaces and complex contact dynamics.

For details, see [Dexterous Hand Suite (ADROIT/DAPG)](#3.2).

---

## MyoSuite: Musculoskeletal Environments
The MyoSuite provides environments driven by physiologically accurate musculoskeletal models. It is divided into several specialized sub-suites:
*   **MyoBase**: Basic motor control (reaching, cycling, walking).
*   **MyoChallenge**: Competition environments involving complex locomotion and dexterous manipulation.
*   **MyoDM/MyoMimic**: Tasks focused on tracking reference motions and imitating human-like movement.

For details, see [MyoSuite: Musculoskeletal Environments](#3.3).

---

## Multi-Task Suite (FrankaKitchen)
The Multi-Task suite is centered around the **FrankaKitchen** environment. It requires a robot arm to interact with multiple objects (microwave, kettle, cabinets, lights) in a kitchen setting. It supports sequential task completion and visual observations.

For details, see [Multi-Task Suite (FrankaKitchen)](#3.4).

---

## Quadruped Suite (ROBEL D'Kitty)
This suite features the **D'Kitty** quadruped from the ROBEL benchmark. The tasks focus on locomotion primitives such as standing, orienting, and walking. The observations are typically ego-centric, and rewards are structured around heading and upright stability.

For details, see [Quadruped Suite (ROBEL D'Kitty)](#3.5).

---

## Claw and Functional Manipulation Suites
This category covers specialized end-effectors and "XML surgery" techniques:
*   **TriFinger (Claw)**: Three-fingered manipulation for object reorientation.
*   **Functional Manipulation (FM)**: Environments that dynamically swap end-effectors (e.g., DManus, Robotiq) onto a Franka arm using `reassign_parent` [robohive/envs/fm/franka_robotiq_data_v0.py:31-45]().

**Diagram: Functional Manipulation (FM) Asset Assembly**
```mermaid
graph LR
    subgraph "Code Entity Space"
        XML_U["xml_utils.py"]
        FM_DATA["FrankaRobotiqData"]
        SIM_S["SimScene.get_sim"]
    end

    subgraph "Logic Flow"
        SIM_S --> |"Load raw_xml"| FM_DATA
        FM_DATA --> |"reassign_parent(panda0_link7, ee_mount)"| XML_U
        XML_U --> |"Generate processed_xml"| FM_DATA
        FM_DATA --> |"super().__init__(processed_model_path)"| ENV_BASE["env_base.MujocoEnv"]
    end
```
Sources: [robohive/envs/fm/franka_robotiq_data_v0.py:28-62](), [robohive/envs/fm/__init__.py:72-94]()

For details, see [Claw and Functional Manipulation Suites](#3.6).

---

## Environment Variants
RoboHive provides a utility to create variants of existing environments (e.g., changing gravity, joint stiffness, or observation keys) without manual registration. The `register_env_variant` function allows for hyper-parameter sweeps by merging new configurations into base environment specs [robohive/envs/env_variants.py:91-129]().

Sources: [robohive/envs/env_variants.py:69-87]()

---

