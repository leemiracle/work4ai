# Page: RoboHive Overview

# RoboHive Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)
- [setup.py](setup.py)
- [setup/README.md](setup/README.md)
- [setup/env.yaml](setup/env.yaml)

</details>



RoboHive is a unified framework for robot learning, providing a diverse collection of environments and tasks simulated with the [MuJoCo](http://www.mujoco.org/) physics engine. It is designed to be compatible with standard reinforcement learning interfaces like OpenAI Gym and Gymnasium, facilitating the development and benchmarking of robotic agents across various domains including manipulation, locomotion, and musculoskeletal control [README.md:19-19]().

### Core Philosophy
RoboHive serves as a bridge between high-level learning algorithms and low-level physics simulations or hardware. It abstracts complex robot behaviors into "Suites" and provides standardized observation and action spaces.

## Architecture

The architecture is built upon a layered approach that separates the physical simulation (or hardware interface) from the task logic. At its core, it utilizes `mujoco` and `dm-control` as primary backends [setup.py:55-56]().

### System Architecture Diagram
The following diagram illustrates how the Python entities interact with the underlying simulation and asset management systems.

**RoboHive System Components**
```mermaid
graph TD
    subgraph "Python Application Space"
        A["gym.make() / gymnasium.make()"] --> B["robohive.envs"]
        B --> C["robohive.envs.env_base.MujocoEnv"]
        C --> D["robohive.physics.sim_scene.SimScene"]
    end

    subgraph "Simulation & Asset Space"
        D --> E["MuJoCo Engine"]
        F["SimHive (Assets)"] -.->|"XML/MJB Load"| E
        G["robohive_init"] -->|"Fetch/Sync"| F
    end

    subgraph "Hardware Interface (Optional)"
        C --> H["robohive.robot.robot.Robot"]
        H --> I["Hardware Drivers (a0/Dynamixel/etc)"]
    end
```
Sources: [README.md:19-30](), [robohive/__init__.py:19-41](), [robohive/utils/import_utils.py:84-107]()

## Suite-Based Organization

RoboHive organizes its environments into named suites. Each suite is registered during the `robohive` import process by calculating the difference in the Gym registry before and after importing specific suite modules [robohive/__init__.py:37-45]().

| Suite | Description | Key Components |
|:---|:---|:---|
| **Arm Manipulation** | Centered around robotic arms (Franka, Fetch). | `robohive.envs.arms` |
| **Hand Manipulation** | Dexterous manipulation using Adroit hands. | `robohive.envs.hands` |
| **MyoSuite** | Musculoskeletal control and physiological tasks. | `robohive.envs.myo` |
| **Multi-Task** | Complex sequential tasks (e.g., Kitchen). | `robohive.envs.multi_task` |
| **Locomotion** | Quadruped and walking tasks. | `robohive.envs.quadrupeds` |

For a detailed breakdown of environment variants and registration logic, see **[Environment Suites and Registration](#1.2)**.

Sources: [robohive/__init__.py:40-96](), [README.md:45-77]()

## Asset Management (SimHive)

RoboHive utilizes an external asset management system called **SimHive**. Simulation assets (XML files, meshes, textures) are not bundled directly in the main repository to keep it lightweight. Instead, they are synchronized via the `robohive_init` command, which ensures that the asset version matches the library version [robohive/utils/import_utils.py:84-107]().

**Asset Synchronization Flow**
```mermaid
graph LR
    subgraph "Codebase"
        V["robohive.__version__"]
    end

    subgraph "Initialization Utility"
        RI["robohive_init (robohive_init.py)"]
    end

    subgraph "Local Storage"
        SH["robohive/simhive/"]
        SV["simhive-version file"]
    end

    V --> RI
    RI -->|"git clone/fetch"| SH
    RI -->|"write version"| SV
    SV -->|"check match"| V
```
Sources: [robohive/__init__.py:10-16](), [robohive/utils/import_utils.py:93-107](), [setup.py:86-90]()

## Getting Started

### Installation
RoboHive requires Python 3.8 or higher [setup.py:22-24](). It can be installed via PyPI or as an editable installation for developers.

1.  **Install the package**: `pip install robohive` [README.md:25-25]().
2.  **Initialize assets**: Run `robohive_init` to download the required SimHive assets [README.md:27-27]().
3.  **Verify**: Use the `examine_env` utility to run a test environment:
    `python -m robohive.utils.examine_env -e FrankaReachRandom-v0` [README.md:29-29]().

For comprehensive environment setup, including visual encoders (R3M, VC1) and hardware dependencies, see **[Installation and Setup](#1.1)**.

Sources: [setup.py:51-85](), [README.md:21-43](), [setup/README.md:1-22]()

## Child Sections

*   **[Installation and Setup](#1.1)**: Detailed guide on environment variables, conda setup, and optional dependencies like `mujoco_py` or `a0`.
*   **[Environment Suites and Registration](#1.2)**: Technical details on how environments are grouped, registered with Gym/Gymnasium, and how to use the `robohive_env_suite` lists.

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.gitignore](.gitignore)
- [README.md](README.md)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/envs/arms/fetch/assets/fetch_reach_v0.xml](robohive/envs/arms/fetch/assets/fetch_reach_v0.xml)
- [robohive/tests/test_multitask.py](robohive/tests/test_multitask.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)
- [robohive_init.py](robohive_init.py)
- [setup.py](setup.py)
- [setup/README.md](setup/README.md)
- [setup/env.yaml](setup/env.yaml)

</details>



RoboHive is a unified framework for robot learning that leverages the MuJoCo physics engine and provides an OpenAI-Gym/Gymnasium compatible interface. The installation process involves configuring the Python environment, installing core dependencies, and initializing the **SimHive** asset system, which manages external simulation models.

## Environment Preparation

RoboHive requires Python 3.8 or higher [setup.py:22-25](). It is recommended to use a Conda environment to manage dependencies, particularly for complex simulation backends like `mujoco-py`.

### Conda Configuration
A base environment configuration is provided in `setup/env.yaml`, which includes core dependencies such as `pytorch`, `mujoco`, and `ffmpeg` [setup/env.yaml:1-32]().

```bash
# Create and activate a new environment
conda create -n robohive python=3.8
conda activate robohive
```
*Sources: [setup/README.md:3-7]()*

## Core Installation Options

RoboHive supports several installation modes via `setuptools` extras, allowing users to tailor the installation to their specific backend needs (e.g., native MuJoCo vs. legacy `mujoco-py`) or task requirements (e.g., visual encoders).

### 1. Standard Installation (Native MuJoCo)
Installs the core framework with the latest MuJoCo bindings [setup.py:51-67]().
```bash
pip install robohive
```

### 2. Editable Installation (Development)
For developers modifying the source code, use the recursive clone to ensure submodules are populated [setup/README.md:24-28]().
```bash
git clone --recursive https://github.com/vikashplus/robohive.git
cd robohive
pip install -e .
```

### 3. Feature Extras
Users can specify extras during installation to include support for legacy backends, hardware interfaces, or visual encoders [setup.py:68-85]():
- `mujoco_py`: Support for `free-mujoco-py` [setup.py:70-72]().
- `a0`: Real-world robot bindings using `alephzero` and `pycapnp` [setup.py:74-77]().
- `encoder`: Visual representation models like `torchvision`, `R3M`, and `VC1` [setup.py:78-84]().

```bash
# Example: Full installation for research with visual encoders
pip install -e ".[mujoco_py, encoder]"
```

---

## SimHive Asset Initialization

RoboHive utilizes a decoupled asset management system called **SimHive**. Environment XML files refer to assets (meshes, textures, included MJCFs) via relative paths pointing to a `simhive` directory within the package [robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:9-19]().

### The Initialization Workflow
The `robohive_init` command (mapped to `robohive_init:fetch_simhive`) clones several external repositories into `robohive/simhive/` [robohive_init.py:57-138]().

**SimHive Data Flow**
The following diagram illustrates how `robohive_init` populates the local environment with remote assets.

Title: SimHive Initialization Data Flow
```mermaid
graph TD
    subgraph "Remote Repositories (GitHub)"
        R1["Adroit.git"]
        R2["franka_sim.git"]
        R3["myo_sim.git"]
        R4["scene_sim.git"]
    end

    subgraph "RoboHive Initialization Logic"
        INIT["robohive_init:fetch_simhive"]
        FG["robohive_init:fetch_git"]
    end

    subgraph "Local Filesystem"
        SH["robohive/simhive/"]
        V["simhive-version file"]
    end

    INIT --> FG
    FG -- "git clone/checkout" --> R1
    FG -- "git clone/checkout" --> R2
    FG -- "git clone/checkout" --> R3
    FG -- "git clone/checkout" --> R4
    
    R1 --> SH
    R2 --> SH
    R3 --> SH
    R4 --> SH
    
    INIT -- "Write Version" --> V
```
*Sources: [robohive_init.py:57-138](), [setup.py:86-91]()*

### Verification of Assets
Upon import, RoboHive runs `simhive_isavailable()` to ensure assets are present and the version matches the current framework version [robohive/__init__.py:13-16]().

```python
# Internal check logic
def simhive_isavailable(robohive_version):
    # Checks for existence of robohive/simhive
    # Validates simhive-version against robohive_version
```
*Sources: [robohive/utils/import_utils.py:84-106]()*

---

## System Dependencies and Verification

### Linux Prerequisites
Rendering and simulation require specific system libraries for OpenGL and OSMesa [setup/README.md:68-72]().
```bash
sudo apt-get install libgl1-mesa-dev libgl1-mesa-glx libglew-dev libosmesa6-dev patchelf ffmpeg
```

### Installation Verification
The `examine_env` utility is the primary tool for verifying a successful setup. It attempts to instantiate an environment, load its assets, and render a random-policy rollout [README.md:28-30]().

**Verification Pipeline**
This diagram shows the relationship between the CLI utility and the environment registration system.

Title: Installation Verification Pipeline
```mermaid
graph LR
    CLI["python -m robohive.utils.examine_env"]
    REG["robohive/__init__.py"]
    SUITE["robohive.envs.arms"]
    GYM["gymnasium:make"]
    SIM["MuJoCo Engine"]

    CLI -- "Requests Env" --> REG
    REG -- "Imports Suites" --> SUITE
    SUITE -- "Registers" --> GYM
    GYM -- "Loads XML" --> SIM
    SIM -- "Relative Paths" --> SH["robohive/simhive/"]
```
*Sources: [README.md:21-30](), [robohive/__init__.py:40-45](), [robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:9-19]()*

To run the verification:
```bash
python -m robohive.utils.examine_env -e FrankaReachRandom-v0
```

### Troubleshooting
- **FFmpeg**: RoboHive checks for `ffmpeg` at install time for video logging [setup.py:14-20]().
- **SimHive Mismatch**: If you update RoboHive, you must re-run `robohive_init` to synchronize assets [robohive/utils/import_utils.py:105]().
- **Legacy Rendering**: On Linux, rendering may require `LD_PRELOAD` for specific graphics drivers [setup/README.md:74-83]().

*Sources: [setup.py](), [README.md](), [robohive_init.py](), [robohive/utils/import_utils.py](), [setup/README.md]()*

---

# Page: Environment Suites and Registration

# Environment Suites and Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/envs/arms/__init__.py](robohive/envs/arms/__init__.py)
- [robohive/envs/claws/__init__.py](robohive/envs/claws/__init__.py)
- [robohive/envs/env_variants.py](robohive/envs/env_variants.py)
- [robohive/envs/fm/__init__.py](robohive/envs/fm/__init__.py)
- [robohive/envs/fm/franka_robotiq_data_v0.py](robohive/envs/fm/franka_robotiq_data_v0.py)
- [robohive/tests/test_envs.py](robohive/tests/test_envs.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)

</details>



RoboHive organizes its extensive collection of environments into logical **Suites** based on robot platforms and task categories. This organization is managed through a specialized registration system that builds upon the standard OpenAI Gym/Gymnasium registry but adds support for **Environment Variants**. This allows developers to derive new environment configurations (e.g., changing a task from state-based to visual-based) using a diff-based pattern at import time.

## Suite Organization

RoboHive categorizes environments into suites such as Arms, Hands, MyoSuite, and Quadrupeds. These suites are registered during the initial import of the `robohive` package.

### Implementation of Suite Discovery
The top-level `__init__.py` manages the global registry. It tracks which environments belong to which suite by calculating the difference in the Gym registry before and after importing a specific suite module `[robohive/__init__.py:37-45]()`.

| Suite Variable | Module Path | Description |
| :--- | :--- | :--- |
| `robohive_arm_suite` | `robohive.envs.arms` | Franka and Fetch arm tasks (Reach, Push, Pick-Place). |
| `robohive_myobase_suite` | `robohive.envs.myo.myobase` | Musculoskeletal models for basic motor control. |
| `robohive_hand_suite` | `robohive.envs.hands` | Adroit dexterous manipulation tasks. |
| `robohive_fm_suite` | `robohive.envs.fm` | Functional Manipulation (Franka with various end-effectors). |
| `robohive_multitask_suite` | `robohive.envs.multi_task` | Franka Kitchen and multi-stage environments. |

**Sources:** `[robohive/__init__.py:40-96]()`

## The Registration Pattern

RoboHive uses a "diff-based" registration pattern. Instead of defining every single permutation of an environment manually, it defines a "Base" environment and uses `register_env_variant` to create derivatives.

### Key Registration Entities

The following diagram maps the natural language concepts of "Base" and "Variant" environments to the code entities that implement them.

**Registration Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Base["Base Environment Definition"]
        VarDef["Variant Specification (Diff)"]
    end

    subgraph "Code Entity Space (robohive.envs.env_variants)"
        Register["register_env_variant()"]
        UpdateDict["update_dict()"]
        GymReg["gym.envs.registration.register"]
    end

    Base -->|env_id| Register
    VarDef -->|variants dict| Register
    Register --> UpdateDict
    UpdateDict -->|Merged Kwargs| GymReg
    GymReg -->|New ID| FinalEnv["Registered Variant (e.g., FrankaReachRandom_v2d-v0)"]
```
**Sources:** `[robohive/envs/env_variants.py:91-129]()`, `[robohive/envs/arms/__init__.py:35-42]()`

### Function: `register_env_variant`
This function is the core utility for creating new environments from existing ones without code duplication.

1.  **Lookup**: It retrieves the `EnvSpec` of the base `env_id` from the `gym` registry `[robohive/envs/env_variants.py:103-106]()`.
2.  **Horizon Update**: If `max_episode_steps` is provided in the variants dict, it updates the spec and appends a `-hor_` suffix to the ID `[robohive/envs/env_variants.py:110-113]()`.
3.  **Kwarg Merging**: It uses `update_dict` to perform a deep merge of the base environment's `kwargs` with the new `variants` `[robohive/envs/env_variants.py:116]()`.
4.  **Registration**: It registers the new ID with the same `entry_point` but updated `kwargs` `[robohive/envs/env_variants.py:121-126]()`.

### Implementation Detail: `update_dict`
The `update_dict` function uses `flatten_dict` to treat nested dictionaries as flat key-value pairs (using dot notation). This allows variants to override specific nested parameters (like a single joint's goal) without providing the entire nested structure `[robohive/envs/env_variants.py:69-87]()`.

## Visual and Latent Variants
A common use case for the registration system is converting a proprioceptive (state-based) environment into a visual one.

**Environment Transformation Logic**
```mermaid
graph LR
    subgraph "State-Based Base"
        B["FrankaReachRandom-v0"]
        BK["kwargs: obs_keys=['qp', 'qv']"]
    end

    subgraph "Visual Variant (v2d)"
        V["FrankaReachRandom_v2d-v0"]
        VK["kwargs: visual_keys=['rgb:left_cam:224x224:2d']"]
    end

    B -->|register_env_variant| V
    BK -.->|Overridden by| VK
```

In `robohive/envs/arms/__init__.py`, for example, visual variants are generated in a loop for different encoder types (e.g., `r3m`, `rrl`, `2d`) by passing the encoder name into the `visual_keys` kwarg `[robohive/envs/arms/__init__.py:59-72]()`.

**Sources:** `[robohive/envs/arms/__init__.py:45-56]()`, `[robohive/envs/claws/__init__.py:47-60]()`

## Listing and Lookup

To interact with the registered environments, RoboHive provides several entry points:

1.  **Programmatic Access**:
    Users can import `robohive` and access the suite sets directly to see what has been registered:
    ```python
    import robohive
    print(robohive.robohive_arm_suite) # List all arm environments
    ```
    **Sources:** `[robohive/__init__.py:42-44]()`

2.  **Verification and Testing**:
    The test suite uses `gym.make(environment_id)` to instantiate these environments and verify their integrity across registration variants `[robohive/tests/test_envs.py:47-52]()`.

3.  **Initialization Check**:
    Before any environment can be used, RoboHive checks if the `SimHive` assets are available and match the current version. This is triggered via `simhive_isavailable` during the initial package import `[robohive/__init__.py:14-16]()`.

**Sources:** `[robohive/utils/import_utils.py:84-105]()`

---

# Page: Core Architecture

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

# Page: MujocoEnv Base Class

# MujocoEnv Base Class

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/env_base.py](robohive/envs/env_base.py)
- [robohive/envs/hands/door_v0.py](robohive/envs/hands/door_v0.py)
- [robohive/envs/hands/hammer_v0.py](robohive/envs/hands/hammer_v0.py)
- [robohive/envs/hands/pen_v0.py](robohive/envs/hands/pen_v0.py)
- [robohive/envs/hands/relocate_v0.py](robohive/envs/hands/relocate_v0.py)
- [robohive/envs/obs_vec_dict.py](robohive/envs/obs_vec_dict.py)
- [robohive/robot/robot.py](robohive/robot/robot.py)
- [robohive/utils/implement_for.py](robohive/utils/implement_for.py)
- [robohive/utils/prompt_utils.py](robohive/utils/prompt_utils.py)

</details>



The `MujocoEnv` class is the foundational building block for all environments in RoboHive. It provides a unified interface for MuJoCo-based simulations, handling the simulation lifecycle, robot integration, state management, and observation processing. It inherits from `gym.Env` and `gym.utils.EzPickle`, while also implementing `ObsVecDict` for flexible observation handling [robohive/envs/env_base.py:30-30]().

## Initialization and Lifecycle

The lifecycle of a `MujocoEnv` begins with the instantiation of simulation scenes and follows a structured `_setup` routine to configure the MDP components.

### Simulation Initialization
Upon instantiation, `MujocoEnv` creates two `SimScene` instances:
1.  `self.sim`: The ground truth simulation model [robohive/envs/env_base.py:59-59]().
2.  `self.sim_obsd`: The observed simulation model, used for partially observed environments or sensor noise propagation [robohive/envs/env_base.py:60-60]().

### The _setup Lifecycle
The `_setup()` method is responsible for configuring the robot, action spaces, and observation/reward keys. This method must be called by child classes after they have determined their specific task requirements [robohive/envs/env_base.py:66-78]().

| Step | Entity | Description |
| :--- | :--- | :--- |
| 1 | `Robot` | Initializes the `Robot` abstraction with the primary simulation [robohive/envs/env_base.py:90-92](). |
| 2 | `Action Space` | Resolves `gym.spaces.Box` based on MuJoCo actuator ranges and normalization flags [robohive/envs/env_base.py:94-99](). |
| 3 | `Initial State` | Caches `init_qpos` and `init_qvel`. If `normalize_act` is true, it centers joint positions [robohive/envs/env_base.py:102-114](). |
| 4 | `Encoders` | Sets up visual encoders if `visual_keys` are provided [robohive/envs/env_base.py:132-132](). |

**Sources:** [robohive/envs/env_base.py:30-140](), [robohive/robot/robot.py:36-78]()

---

## Step and Reset Flow

RoboHive follows a standard Gym-like flow but adds hooks for reward computation and state updates.

### Step/Forward Logic
The `step()` function advances the simulation by `frame_skip` MuJoCo steps [robohive/envs/env_base.py:175-181]().
1.  **Action Application**: Actions are clipped and optionally denormalized before being passed to `self.robot.step()` [robohive/envs/env_base.py:171-174]().
2.  **Simulation Advance**: The `SimScene` advances the physics state [robohive/envs/env_base.py:175-175]().
3.  **Observation Pipeline**: `get_obs()` is called to generate the observation vector [robohive/envs/env_base.py:184-184]().
4.  **Reward Logic**: `get_reward_dict()` computes a dictionary of reward components, which are then weighted via `weighted_reward_keys` [robohive/envs/env_base.py:186-191]().

### Reset Logic
The `reset()` function restores the environment to its initial state. It supports `reset_qpos` and `reset_qvel` overrides, or defaults to the cached `init_qpos` [robohive/envs/env_base.py:217-234]().

### Interaction Flow Diagram
The following diagram illustrates the flow of data during a single environment step.

**Environment Step Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent Action"]
        B["Physics Update"]
        C["Sensor Readings"]
        D["Task Success"]
    end

    subgraph "Code Entity Space"
        A --> STEP["MujocoEnv.step(action)"]
        STEP --> ROBOT["Robot.step(ctrl_normalized)"]
        ROBOT --> SIM["SimScene.advance()"]
        SIM --> B
        SIM --> OBS["MujocoEnv.get_obs()"]
        OBS --> OVD["ObsVecDict.obsdict2obsvec()"]
        OVD --> C
        STEP --> RWD["MujocoEnv.get_reward_dict()"]
        RWD --> D
    end
```
**Sources:** [robohive/envs/env_base.py:164-214](), [robohive/envs/obs_vec_dict.py:77-89](), [robohive/robot/robot.py:192-205]()

---

## Observation Pipeline (ObsVecDict)

RoboHive uses a dictionary-based observation system that is flattened into a vector for policy consumption. This is managed by the `ObsVecDict` class [robohive/envs/obs_vec_dict.py:11-17]().

1.  **get_obs_dict()**: Child classes implement this to return a dictionary of raw simulation data (e.g., `qpos`, `site_xpos`) [robohive/envs/hands/door_v0.py:81-93]().
2.  **obsdict2obsvec()**: Maps the dictionary to a flat NumPy array based on `ordered_obs_keys` [robohive/envs/obs_vec_dict.py:77-89]().
3.  **Caching**: `ObsVecDict` maintains a cache of recent observation vectors to support temporal features [robohive/envs/obs_vec_dict.py:23-24]().

### Observation Mapping Diagram
```mermaid
graph LR
    subgraph "Simulation State"
        S1["sim.data.qpos"]
        S2["sim.data.site_xpos"]
    end

    subgraph "MujocoEnv.get_obs_dict()"
        D1["'hand_jnt'"]
        D2["'palm_pos'"]
    end

    subgraph "MujocoEnv.get_obs()"
        V1["Flat Observation Vector"]
    end

    S1 --> D1
    S2 --> D2
    D1 --> V1
    D2 --> V1
    
    style V1 stroke-width:4px
```
**Sources:** [robohive/envs/obs_vec_dict.py:51-63](), [robohive/envs/hands/pen_v0.py:83-95](), [robohive/envs/hands/hammer_v0.py:110-126]()

---

## State Serialization

State serialization is critical for reproducibility and checkpointing. `MujocoEnv` provides two primary methods for managing the full environment state:

-   **get_env_state()**: Captures a dictionary containing the simulation time, `qpos`, `qvel`, and `act` (actuator state) [robohive/envs/env_base.py:246-252]().
-   **set_env_state(state_dict)**: Restores the simulation to the provided state and calls `sim.forward()` to update derived kinematic quantities [robohive/envs/env_base.py:255-261]().

**Sources:** [robohive/envs/env_base.py:246-261]()

---

## Compatibility and Decorators

RoboHive ensures compatibility across different versions of `gym` and `gymnasium` using a specialized version decorator.

### implement_for Decorator
The `implement_for` class allows the codebase to maintain different implementations of the same function depending on the installed backend [robohive/utils/implement_for.py:11-20](). This is used to wrap the `MujocoEnv` class to provide seamless support for:
-   Standard OpenAI `gym` (legacy).
-   `gymnasium` (modern).

This abstraction handles differences in return types (e.g., `terminated/truncated` vs `done`) and registration patterns [robohive/utils/implement_for.py:29-51]().

**Sources:** [robohive/utils/implement_for.py:11-51](), [robohive/envs/env_base.py:8-22]()

---

# Page: Robot and Hardware Abstraction

# Robot and Hardware Abstraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/env_base.py](robohive/envs/env_base.py)
- [robohive/robot/capnp/geometry_msgs.capnp](robohive/robot/capnp/geometry_msgs.capnp)
- [robohive/robot/capnp/sensor_msgs.capnp](robohive/robot/capnp/sensor_msgs.capnp)
- [robohive/robot/capnp/std_msgs.capnp](robohive/robot/capnp/std_msgs.capnp)
- [robohive/robot/hardware_franka.py](robohive/robot/hardware_franka.py)
- [robohive/robot/hardware_realsense.py](robohive/robot/hardware_realsense.py)
- [robohive/robot/robot.py](robohive/robot/robot.py)
- [robohive/robot/serdes.py](robohive/robot/serdes.py)
- [robohive/utils/implement_for.py](robohive/utils/implement_for.py)
- [robohive/utils/prompt_utils.py](robohive/utils/prompt_utils.py)

</details>



The `Robot` class serves as the unified interface between the physics simulation and physical hardware in RoboHive. It abstracts the complexities of different hardware backends, sensor data acquisition, and control processing into a single API used by the `MujocoEnv` base class.

### System Overview Diagram

The following diagram illustrates how the `Robot` class bridges the gap between the high-level environment logic and the low-level hardware or simulation backends.

**Robot Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Env["Environment Logic"]
        Sim["Physics Simulation"]
        Hdr["Physical Hardware"]
    end

    subgraph "Code Entity Space"
        RobotClass["robohive.robot.robot.Robot"]
        SimScene["robohive.physics.sim_scene.SimScene"]
        HWBase["robohive.robot.hardware_base.hardwareBase"]
        
        Franka["robohive.robot.hardware_franka.FrankaArm"]
        Dxl["dynamixel_py.dxl"]
        RS["robohive.robot.hardware_realsense.RealSense"]
    end

    Env --> RobotClass
    RobotClass -- "is_hardware=False" --> SimScene
    RobotClass -- "is_hardware=True" --> HWBase
    HWBase --> Franka
    HWBase --> Dxl
    HWBase --> RS
```
**Sources:** [robohive/robot/robot.py:36-60](), [robohive/envs/env_base.py:89-92]()

---

## The Robot Class

The `Robot` class manages the lifecycle of robot interactions, including configuration, sensor caching, and command dispatch.

### Initialization and Modes
The robot operates in two primary modes determined by the `is_hardware` flag:
- **Sim Mode (`is_hardware=False`)**: Directly interacts with the `mj_sim` object (a `SimScene` instance) to read states and apply controls [robohive/robot/robot.py:72-79]().
- **Hardware Mode (`is_hardware=True`)**: Initializes concrete hardware interfaces defined in the robot configuration [robohive/robot/robot.py:87-89](). In this mode, collisions in the simulation are typically disabled to allow the sim to follow the hardware state without physics interference [robohive/robot/robot.py:97-99]().

### Sensor Caching and Noise
To handle asynchronous sensor data and simulate real-world conditions, the `Robot` class implements:
- **Sensor Cache**: A `deque` of size `sensor_cache_maxsize` stores historical sensor readings [robohive/robot/robot.py:61-69]().
- **Noise Injection**: Gaussian noise can be added to sensor readings via `_noise_scale` [robohive/robot/robot.py:62-64]().

**Sources:** [robohive/robot/robot.py:43-69]()

---

## Control and Data Flow

The `Robot` class processes actions from the environment and injects hardware sensors back into the simulation to keep them synchronized.

### Action Processing
The `step()` function in `Robot` handles command normalization and safety:
1. **Normalization**: If configured, actions are scaled from the `[-1, 1]` range to the robot's specific `actuator_ctrlrange` [robohive/robot/robot.py:270-275]().
2. **Safety Processing**: Actions can be clamped or processed through safety filters before being sent to the hardware [robohive/robot/robot.py:277-280]().
3. **Dispatch**: Commands are sent via `apply_commands()` to either the simulation or the hardware interface [robohive/robot/robot.py:284-292]().

### Sensor-to-Sim Injection
In hardware mode, the robot must synchronize the MuJoCo simulation state with the actual hardware state to ensure that observations derived from the simulation (like site positions or collisions) are accurate.

**Sensor Injection Logic**
```mermaid
sequenceDiagram
    participant Env as MujocoEnv
    participant Rob as Robot
    participant HW as hardwareBase
    participant Sim as SimScene

    Env->>Rob: step(action)
    Rob->>HW: get_sensors()
    HW-->>Rob: {joint_pos, joint_vel}
    Rob->>Sim: set_state(joint_pos, joint_vel)
    Note over Rob, Sim: Syncs MJCF model to Real World
    Rob->>HW: apply_commands(processed_action)
    Rob->>Env: return observations
```
**Sources:** [robohive/robot/robot.py:228-255](), [robohive/robot/robot.py:284-292]()

---

## Hardware Interfaces

RoboHive defines a `hardwareBase` abstract interface that concrete implementations must follow.

### Supported Hardware
| Implementation | Class/Module | Description |
| :--- | :--- | :--- |
| **Franka** | `FrankaArm` | Uses `polymetis` for PD control and state acquisition [robohive/robot/hardware_franka.py:59-65](). |
| **Dynamixel** | `dynamixel_py.dxl` | Interface for Dynamixel servo chains [robohive/robot/robot.py:122-127](). |
| **RealSense** | `RealSense` | Handles RGB and Depth streams using `a0` (AlephZero) and `capnp` serialization [robohive/robot/hardware_realsense.py:19-28](). |
| **Robotiq** | `Robotiq` | Interface for Robotiq grippers [robohive/robot/robot.py:150-152](). |
| **OptiTrack** | `OptiTrack` | Interface for motion capture systems [robohive/robot/robot.py:133-136](). |

### Concrete Example: FrankaArm
The `FrankaArm` implementation uses a `JointPDPolicy` (a `torchcontrol` module) to maintain the robot's position [robohive/robot/hardware_franka.py:23-55](). It supports:
- **Connection**: Establishes a `RobotInterface` via IP [robohive/robot/hardware_franka.py:71-78]().
- **Reset**: Uses a minimum-jerk trajectory generator to safely return the arm to a home position [robohive/robot/hardware_franka.py:161-171]().

### Concrete Example: RealSense
The `RealSense` class manages camera data:
- **Subscribers**: Uses `a0.Subscriber` to listen to image and depth topics [robohive/robot/hardware_realsense.py:32-35]().
- **Serialization**: Utilizes `capnp` schemas (e.g., `sensor_msgs.capnp`) to deserialize high-bandwidth image data into NumPy arrays [robohive/robot/hardware_realsense.py:42-53]().

**Sources:** [robohive/robot/hardware_franka.py:59-100](), [robohive/robot/hardware_realsense.py:19-60](), [robohive/robot/serdes.py:11-19]()

---

# Page: Physics Simulation Layer

# Physics Simulation Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/hands/__init__.py](robohive/envs/hands/__init__.py)
- [robohive/envs/myo/base_v0.py](robohive/envs/myo/base_v0.py)
- [robohive/physics/mj_sim_scene.py](robohive/physics/mj_sim_scene.py)
- [robohive/physics/mjpy_sim_scene.py](robohive/physics/mjpy_sim_scene.py)
- [robohive/physics/sim_scene.py](robohive/physics/sim_scene.py)
- [robohive/physics/sim_scene_test.py](robohive/physics/sim_scene_test.py)
- [robohive/renderer/mj_renderer.py](robohive/renderer/mj_renderer.py)
- [robohive/renderer/mjpy_renderer.py](robohive/renderer/mjpy_renderer.py)
- [robohive/renderer/renderer.py](robohive/renderer/renderer.py)

</details>



The Physics Simulation Layer in RoboHive provides a unified abstraction for interacting with MuJoCo-based simulations. It decouples the environment logic from specific simulation backends, supporting both the modern `dm_control` (MuJoCo 2.1+) and legacy `mujoco_py` interfaces. This layer manages model loading, state synchronization, and the core simulation stepping loop.

## Simulation Backend Architecture

RoboHive uses a factory pattern to instantiate simulation scenes based on the `SimBackend` enum. The choice of backend is typically controlled via the `sim_backend` environment variable [robohive/physics/sim_scene.py:27-33]().

### SimBackend Enum
The `SimBackend` enum defines the available simulation engines:
- `MUJOCO`: Uses the `dm_control` backend (recommended) [robohive/physics/sim_scene.py:22]().
- `MUJOCO_PY`: Uses the legacy `mujoco_py` backend [robohive/physics/sim_scene.py:21]().

### SimScene Class Hierarchy
The `SimScene` class is an abstract base class that defines the interface for all simulation interactions, including state management (`get_state`/`set_state`) and physics stepping (`advance`) [robohive/physics/sim_scene.py:36-193]().

| Class | Description | Implementation |
| :--- | :--- | :--- |
| `SimScene` | Abstract base class | Defines common API for model/data access and stepping [robohive/physics/sim_scene.py:36](). |
| `DMSimScene` | `dm_control` backend | Wraps `dm_control.mujoco.Physics` and patches accessors for compatibility [robohive/physics/mj_sim_scene.py:24](). |
| `MjPySimScene` | `mujoco_py` backend | Wraps `mujoco_py.MjSim` and provides a wrapper for low-level `mjlib` calls [robohive/physics/mjpy_sim_scene.py:35](). |

**Sources:** [robohive/physics/sim_scene.py:19-72](), [robohive/physics/mj_sim_scene.py:24-49](), [robohive/physics/mjpy_sim_scene.py:35-58]()

## Model Loading and Initialization

Simulation scenes are initialized using a `model_handle`, which can be a path to an MJCF XML file, a binary `.mjb` file, or an XML string [robohive/physics/mj_sim_scene.py:37-43]().

### Data Flow: Simulation Initialization
The diagram below illustrates the flow from environment instantiation to the concrete simulation backend.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["User requests Environment"]
    end

    subgraph "Code Entity Space"
        B["MujocoEnv.__init__"] --> C["SimScene.get_sim(model_path)"]
        C --> D["SimScene.create(backend)"]
        D -- "backend=MUJOCO" --> E["DMSimScene._load_simulation"]
        D -- "backend=MUJOCO_PY" --> F["MjPySimScene._load_simulation"]
        E --> G["dm_control.mujoco.Physics"]
        F --> H["mujoco_py.MjSim"]
    end
    
    A -.-> B
```
**Sources:** [robohive/physics/sim_scene.py:63-71](), [robohive/physics/mj_sim_scene.py:27-48](), [robohive/physics/mjpy_sim_scene.py:38-58]()

## Physics Advancement and Substepping

The `advance` method is responsible for progressing the simulation. RoboHive supports "substepping" (often referred to as `frame_skip`), where multiple physics steps are taken for every one environment step.

### The Advance Loop
- **`DMSimScene.advance`**: Leverages the built-in `sim.step(substeps)` from `dm_control` [robohive/physics/mj_sim_scene.py:50-58]().
- **`MjPySimScene.advance`**: Manually iterates through substeps, calling `mj_step2` and `mj_step1` via the low-level API [robohive/physics/mjpy_sim_scene.py:156-168]().

### State Management
`SimScene` provides a unified dictionary-based state interface:
- **`get_state()`**: Returns a dictionary containing `time`, `qpos`, `qvel`, and `act` (if applicable) [robohive/physics/sim_scene.py:138-146]().
- **`set_state()`**: Injects values into `sim.data` and calls `sim.forward()` to update kinematic quantities [robohive/physics/sim_scene.py:149-162]().

```mermaid
sequenceDiagram
    participant E as MujocoEnv
    participant S as SimScene
    participant B as SimBackend (MuJoCo)
    
    E->>S: advance(substeps, render)
    loop substeps
        S->>B: mj_step (Physics Update)
    end
    alt render == True
        S->>S: renderer.render_to_window()
    end
    S-->>E: return
```
**Sources:** [robohive/physics/sim_scene.py:138-162](), [robohive/physics/mj_sim_scene.py:50-61](), [robohive/physics/mjpy_sim_scene.py:156-168]()

## Compatibility Layer (Accessors & Patches)

To ensure that code written for `mujoco_py` works with the newer `dm_control` backend, `DMSimScene` performs "monkey-patching" on the underlying MuJoCo objects.

### MjModel and MjData Patches
The `_patch_mjmodel_accessors` function adds legacy-style name-to-ID lookups to the `dm_control` model object:
- `body_name2id(name)` [robohive/physics/mj_sim_scene.py:132-133]()
- `geom_name2id(name)` [robohive/physics/mj_sim_scene.py:135-136]()
- `site_name2id(name)` [robohive/physics/mj_sim_scene.py:138-139]()
- `actuator_name2id(name)` [robohive/physics/mj_sim_scene.py:144-145]()

Additionally, `MjData` is patched to include `body_xpos` and `body_xquat` aliases for `xpos` and `xquat` [robohive/physics/mj_sim_scene.py:158-164]().

**Sources:** [robohive/physics/mj_sim_scene.py:102-164]()

## Rendering Integration

Each `SimScene` instance maintains a `Renderer` object. The specific renderer implementation is chosen based on the backend:
- `DMSimScene` creates an `MJRenderer` [robohive/physics/mj_sim_scene.py:63-65]().
- `MjPySimScene` creates an `MjPyRenderer` [robohive/physics/mjpy_sim_scene.py:60-62]().

The renderer handles both onscreen visualization (via `render_to_window`) and offscreen pixel/depth/segmentation capture (via `render_offscreen`) [robohive/renderer/mj_renderer.py:53-132]().

**Sources:** [robohive/renderer/mj_renderer.py:26-132](), [robohive/renderer/mjpy_renderer.py:16-100]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/base_v0.py](robohive/envs/myo/base_v0.py)
- [robohive/physics/mj_sim_scene.py](robohive/physics/mj_sim_scene.py)
- [robohive/physics/mjpy_sim_scene.py](robohive/physics/mjpy_sim_scene.py)
- [robohive/renderer/mj_renderer.py](robohive/renderer/mj_renderer.py)
- [robohive/renderer/mjpy_renderer.py](robohive/renderer/mjpy_renderer.py)
- [robohive/renderer/renderer.py](robohive/renderer/renderer.py)
- [robohive/utils/examine_sim.py](robohive/utils/examine_sim.py)

</details>



The RoboHive rendering pipeline provides a unified interface for visualizing MuJoCo simulations across different backends. It supports high-performance offscreen rendering for visual observations (RGB, depth, and segmentation) and passive onscreen viewing for interactive debugging and policy visualization.

## Architecture Overview

The rendering system is built around the `Renderer` abstract base class, which decouples the simulation logic from the specific MuJoCo Python bindings being used.

### Code Entity Mapping
The following diagram illustrates how the abstract rendering interface is realized by specific backend implementations.

**Rendering Class Hierarchy**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Abstract Renderer Interface"]
        B["Native MuJoCo Rendering"]
        C["Legacy mujoco_py Rendering"]
    end

    subgraph "Code Entity Space"
        Renderer["Renderer (robohive/renderer/renderer.py)"]
        MJRenderer["MJRenderer (robohive/renderer/mj_renderer.py)"]
        MjPyRenderer["MjPyRenderer (robohive/renderer/mjpy_renderer.py)"]
        
        Renderer -- "Inherited by" --> MJRenderer
        Renderer -- "Inherited by" --> MjPyRenderer
    end

    A -.-> Renderer
    B -.-> MJRenderer
    C -.-> MjPyRenderer
```
Sources: [robohive/renderer/renderer.py:31-32](), [robohive/renderer/mj_renderer.py:26-27](), [robohive/renderer/mjpy_renderer.py:16-17]()

## Renderer Base Class

The `Renderer` class defines the contract for all rendering operations. It maintains internal dictionaries for `_camera_settings` and `_viewer_settings` to ensure consistency between offscreen renders and onscreen windows [robohive/renderer/renderer.py:41-42]().

### Key Methods
*   `set_free_camera_settings`: Configures the "free camera" (camera_id -1) including distance, azimuth, elevation, and lookat coordinates [robohive/renderer/renderer.py:74-108]().
*   `set_viewer_settings`: Toggles visualization of specific MuJoCo elements like tendons and actuators [robohive/renderer/renderer.py:110-127]().
*   `render_offscreen`: Abstract method for generating pixel-based observations [robohive/renderer/renderer.py:53-60]().

Sources: [robohive/renderer/renderer.py:31-143]()

## MJRenderer (Native MuJoCo)

`MJRenderer` is the primary implementation using the official `mujoco` Python bindings. It leverages `mujoco.Renderer` for offscreen tasks and `mujoco.viewer.launch_passive` for onscreen visualization.

### Offscreen Rendering Pipeline
The `render_offscreen` method supports multi-modal output including RGB, Depth, and Segmentation maps.

| Feature | Implementation Detail |
| :--- | :--- |
| **RGB** | Uses `update_scene` with the provided `camera_id` [robohive/renderer/mj_renderer.py:111-112]() |
| **Depth** | Enabled via `enable_depth_rendering()`; returns float arrays [robohive/renderer/mj_renderer.py:114-117]() |
| **Segmentation** | Enabled via `enable_segmentation_rendering()`; returns object/geom IDs [robohive/renderer/mj_renderer.py:119-122]() |
| **Caching** | The `mujoco.Renderer` instance is lazily initialized and cached [robohive/renderer/mj_renderer.py:106-107]() |

### Onscreen Passive Viewer
The onscreen viewer is launched in a separate thread using `viewer.launch_passive` [robohive/renderer/mj_renderer.py:61](). 
*   **Interaction**: It supports a `key_callback` to handle user input, such as pausing with 'Space' or exiting with 'Escape' [robohive/renderer/mj_renderer.py:38-45]().
*   **Synchronization**: The simulation thread calls `refresh_window()`, which executes `self._window.sync()` to push the latest physics state to the viewer thread [robohive/renderer/mj_renderer.py:69-73]().

Sources: [robohive/renderer/mj_renderer.py:26-158]()

## MjPyRenderer (Legacy)

The `MjPyRenderer` supports the `mujoco_py` backend. Unlike the native renderer, it often requires explicit flipping of the image array because `mujoco_py` returns pixels with the origin at the bottom-left [robohive/renderer/mjpy_renderer.py:69-72]().

Sources: [robohive/renderer/mjpy_renderer.py:16-108]()

## Integration with SimScene

The rendering pipeline is managed by the `SimScene` layer. When the simulation advances, the scene optionally triggers the renderer to update the window.

**Data Flow: Simulation to Pixels**
```mermaid
sequenceDiagram
    participant S as SimScene (DMSimScene)
    participant R as MJRenderer
    participant M as MuJoCo Engine

    S->>M: step(substeps)
    Note over S,M: Physics update
    S->>R: render_to_window()
    alt Window not created
        R->>M: viewer.launch_passive(model, data)
    end
    R->>M: window.sync()
    Note over R,M: Update UI thread
```
Sources: [robohive/physics/mj_sim_scene.py:50-61](), [robohive/renderer/mj_renderer.py:53-66]()

## Camera and Viewer Management

RoboHive provides granular control over the visual state of the simulation.

### Camera Properties
Camera parameters are applied via `_update_camera_properties`, which iterates through the `_camera_settings` dictionary and applies them to the MuJoCo camera object (e.g., `mjvCamera`) [robohive/renderer/renderer.py:132-138]().

### Viewer Flags
Viewer settings allow toggling the visibility of simulation artifacts. In `MJRenderer`, these are mapped to `mujoco.mjtVisFlag` constants:
*   `render_tendon` -> `mjVIS_TENDON` [robohive/renderer/mj_renderer.py:148]()
*   `render_actuator` -> `mjVIS_ACTUATOR` and `mjVIS_ACTIVATION` [robohive/renderer/mj_renderer.py:150-151]()

This is used extensively in suites like **MyoSuite**, where `BaseV0` initializes the environment to render actuators by default to visualize muscle activity [robohive/envs/myo/base_v0.py:48]().

Sources: [robohive/renderer/renderer.py:132-138](), [robohive/renderer/mj_renderer.py:144-152](), [robohive/envs/myo/base_v0.py:41-48]()

---

# Page: Environment Suites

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

# Page: Arm Manipulation Suite

# Arm Manipulation Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/arms/franka/assets/franka_reach_v0.xml](robohive/envs/arms/franka/assets/franka_reach_v0.xml)
- [robohive/envs/arms/franka/assets/franka_ycb_v0.xml](robohive/envs/arms/franka/assets/franka_ycb_v0.xml)
- [robohive/envs/arms/pick_place_v0.py](robohive/envs/arms/pick_place_v0.py)
- [robohive/envs/arms/push_base_v0.py](robohive/envs/arms/push_base_v0.py)
- [robohive/envs/arms/reach_base_v0.py](robohive/envs/arms/reach_base_v0.py)
- [robohive/envs/claws/reorient_v0.py](robohive/envs/claws/reorient_v0.py)
- [robohive/envs/env_variants.py](robohive/envs/env_variants.py)
- [robohive/envs/fm/__init__.py](robohive/envs/fm/__init__.py)
- [robohive/envs/fm/franka_ee_pose_v0.py](robohive/envs/fm/franka_ee_pose_v0.py)
- [robohive/envs/fm/franka_robotiq_data_v0.py](robohive/envs/fm/franka_robotiq_data_v0.py)
- [robohive/tests/test_arms.py](robohive/tests/test_arms.py)
- [robohive/tests/test_claws.py](robohive/tests/test_claws.py)

</details>



The Arm Manipulation Suite provides a collection of environments centered around industrial and research robotic arms, specifically the **Franka Emika Panda** and **Fetch** robots. These environments cover fundamental manipulation primitives including reaching, pushing, and pick-and-place tasks.

## Core Environment Base Classes

The suite is built upon a hierarchy of base classes that inherit from `env_base.MujocoEnv`. These classes implement task-specific logic for observation generation, reward calculation, and goal randomization.

### ReachBaseV0
Designed for end-effector positioning tasks. The goal is to move the robot's grasp site to a target site.
- **Key Functionality**: Randomizes the `target_sid` position within a specified `target_xyz_range` during reset [robohive/envs/arms/reach_base_v0.py:100-104]().
- **Observations**: Includes robot joint positions (`qp_robot`), velocities (`qv_robot`), and the Cartesian error vector (`reach_err`) [robohive/envs/arms/reach_base_v0.py:17-19]().

### PushBaseV0
Extends manipulation to object interaction where the robot must push an object to a target location on a surface.
- **Key Functionality**: Tracks both the distance between the robot and the object (`object_dist`) and the distance between the object and the target (`target_dist`) [robohive/envs/arms/push_base_v0.py:88-89]().
- **State Management**: Separates joint positions into `qp_robot` and `qp_object` [robohive/envs/arms/push_base_v0.py:78-80]().

### PickPlaceV0
The most complex base class in the suite, supporting lifting and precise placement of objects.
- **Randomization**: Features advanced domain randomization of object shapes (box, cylinder, sphere, etc.), sizes, and colors during the `reset` cycle [robohive/envs/arms/pick_place_v0.py:122-140]().
- **Reward Structure**: Includes a `bonus` for achieving proximity thresholds and a `penalty` if the object is moved too far from the workspace [robohive/envs/arms/pick_place_v0.py:101-118]().

### System Data Flow: Reach Task
The following diagram illustrates how the `ReachBaseV0` class bridges the MuJoCo simulation state to the Reinforcement Learning observation space.

Title: ReachBaseV0 Data Flow
```mermaid
graph TD
    subgraph "MuJoCo Simulation (sim.data)"
        A["qpos"]
        B["qvel"]
        C["site_xpos[target_sid]"]
        D["site_xpos[grasp_sid]"]
    end

    subgraph "ReachBaseV0 Entity (Code Space)"
        E["get_obs_dict()"]
        F["get_reward_dict()"]
    end

    A -->|"copy()"| E
    B -->|"copy()"| E
    C --> E
    D --> E

    E -->|"reach_err = target - grasp"| F
    F -->|"reach_dist = norm(reach_err)"| G["dense / sparse reward"]

    Sources["robohive/envs/arms/reach_base_v0.py:74-98"]
```
Sources: [robohive/envs/arms/reach_base_v0.py:15-105](), [robohive/envs/arms/push_base_v0.py:14-111](), [robohive/envs/arms/pick_place_v0.py:17-143]()

---

## Franka EE Pose and Robotiq Environments

RoboHive includes specialized environments for Franka arms equipped with different end-effectors like the **DManus** and **Robotiq** grippers. These environments often utilize "XML surgery" to dynamically attach grippers to the arm.

### FrankaEEPose
A task where the robot must achieve a specific joint configuration (pose).
- **XML Processing**: In `__init__`, it uses `reassign_parent` to attach the end-effector (e.g., DManus) to the Franka `panda0_link7` at runtime [robohive/envs/fm/franka_ee_pose_v0.py:31-36]().
- **Target Types**: Supports `fixed` targets (provided at registration) or `random` targets sampled from the actuator control range [robohive/envs/fm/franka_ee_pose_v0.py:115-120]().

### FrankaRobotiqData
A specialized environment designed for multi-modal data collection.
- **Visual Keys**: Configured to capture RGB and Depth data from multiple cameras: `left_cam`, `right_cam`, `top_cam`, and `Franka_wrist_cam` [robohive/envs/fm/__init__.py:82-92]().
- **Observation Space**: Provides high-dimensional output including arm joints (`qp_arm`), gripper joints (`qp_ee`), and end-effector Cartesian pose (`pos_ee`, `rot_ee`) [robohive/envs/fm/franka_robotiq_data_v0.py:86-100]().

Title: Franka EE Pose Initialization and XML Surgery
```mermaid
graph LR
    subgraph "Filesystem"
        XML["franka_dmanus.xml"]
    end

    subgraph "FrankaEEPose.__init__"
        SIM["SimScene.get_sim()"]
        SURG["reassign_parent()"]
        TEMP["processed_xml"]
    end

    XML --> SIM
    SIM -->|"get_xml()"| SURG
    SURG -->|"donor: ee_mount"| TEMP
    SURG -->|"receiver: panda0_link7"| TEMP
    TEMP -->|"super().__init__"| BASE["env_base.MujocoEnv"]

    Sources["robohive/envs/fm/franka_ee_pose_v0.py:26-68"]
```
Sources: [robohive/envs/fm/franka_ee_pose_v0.py:16-125](), [robohive/envs/fm/franka_robotiq_data_v0.py:16-113](), [robohive/envs/fm/__init__.py:20-94]()

---

## XML Asset Structure and Domain Randomization

The Arm Suite relies on the `SimHive` asset system, using MJCF `<include>` tags to compose complex scenes from modular components.

### Asset Composition
Typical Franka environments include:
- **Scene**: `topfloor_scene.xml` [robohive/envs/arms/franka/assets/franka_reach_v0.xml:13]().
- **Robot**: `chain0.xml` (arm) and `gripper_assets.xml` [robohive/envs/arms/franka/assets/franka_reach_v0.xml:31,17]().
- **Objects**: YCB objects like `sugar_box` or `cracker_box` are included via standard YCB asset files [robohive/envs/arms/franka/assets/franka_ycb_v0.xml:21-22]().

### Domain Randomization Patterns
RoboHive implements domain randomization primarily within the `reset()` method of the environment classes.

| Feature | Implementation Mechanism | Source |
| :--- | :--- | :--- |
| **Target Location** | `self.sim.model.site_pos[self.target_sid] = self.np_random.uniform(...)` | [robohive/envs/arms/pick_place_v0.py:124]() |
| **Object Geometry** | `self.sim.model.geom_type[gid] = self.np_random.choice([2,3,4,5,6])` | [robohive/envs/arms/pick_place_v0.py:135]() |
| **Object Visuals** | `self.sim.model.geom_rgba[gid] = self.np_random.uniform(...)` | [robohive/envs/arms/pick_place_v0.py:139]() |
| **Joint Poses** | `self.np_random.uniform(low=actuator_ctrlrange[:,0], high=actuator_ctrlrange[:,1])` | [robohive/envs/fm/franka_ee_pose_v0.py:119]() |

Sources: [robohive/envs/arms/franka/assets/franka_reach_v0.xml:1-44](), [robohive/envs/arms/franka/assets/franka_ycb_v0.xml:1-69](), [robohive/envs/arms/pick_place_v0.py:121-140]()

---

## Environment Variants and Registration

The suite utilizes `register_env_variant` to create task permutations (e.g., `Fixed` vs `Random` targets) without duplicating class code.

- **Registration Pattern**: Base environments are registered with standard IDs (e.g., `rpFrankaRobotiqPoseFixed-v0`).
- **Variants**: Small changes like `max_episode_steps` or `target_pose` are applied via the `variants` dictionary [robohive/envs/env_variants.py:91-129]().
- **Override Logic**: The `override_keys` parameter allows complete replacement of specific configuration sub-dictionaries (like observation keys) instead of a recursive merge [robohive/envs/env_variants.py:75-79]().

Sources: [robohive/envs/env_variants.py:69-129](), [robohive/envs/fm/__init__.py:20-66]()

---

# Page: Dexterous Hand Suite (ADROIT/DAPG)

# Dexterous Hand Suite (ADROIT/DAPG)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/hands/__init__.py](robohive/envs/hands/__init__.py)
- [robohive/envs/hands/assets/DAPG_Adroit.xml](robohive/envs/hands/assets/DAPG_Adroit.xml)
- [robohive/envs/hands/assets/DAPG_door.xml](robohive/envs/hands/assets/DAPG_door.xml)
- [robohive/envs/hands/assets/DAPG_hammer.xml](robohive/envs/hands/assets/DAPG_hammer.xml)
- [robohive/envs/hands/assets/DAPG_pen.xml](robohive/envs/hands/assets/DAPG_pen.xml)
- [robohive/envs/hands/assets/DAPG_relocate.xml](robohive/envs/hands/assets/DAPG_relocate.xml)
- [robohive/envs/hands/assets/PDDM_baoding.xml](robohive/envs/hands/assets/PDDM_baoding.xml)
- [robohive/envs/hands/assets/tasks.jpg](robohive/envs/hands/assets/tasks.jpg)
- [robohive/envs/hands/baoding_v1.py](robohive/envs/hands/baoding_v1.py)
- [robohive/envs/hands/door_v0.py](robohive/envs/hands/door_v0.py)
- [robohive/envs/hands/door_v1.py](robohive/envs/hands/door_v1.py)
- [robohive/envs/hands/hammer_v0.py](robohive/envs/hands/hammer_v0.py)
- [robohive/envs/hands/hammer_v1.py](robohive/envs/hands/hammer_v1.py)
- [robohive/envs/hands/pen_v0.py](robohive/envs/hands/pen_v0.py)
- [robohive/envs/hands/pen_v1.py](robohive/envs/hands/pen_v1.py)
- [robohive/envs/hands/relocate_v0.py](robohive/envs/hands/relocate_v0.py)
- [robohive/envs/hands/relocate_v1.py](robohive/envs/hands/relocate_v1.py)
- [robohive/envs/obs_vec_dict.py](robohive/envs/obs_vec_dict.py)
- [robohive/physics/sim_scene.py](robohive/physics/sim_scene.py)
- [robohive/physics/sim_scene_test.py](robohive/physics/sim_scene_test.py)
- [robohive/tests/test_all.py](robohive/tests/test_all.py)
- [robohive/tests/test_hands.py](robohive/tests/test_hands.py)

</details>



The Dexterous Hand Suite in RoboHive provides a collection of environments centered around the **Adroit** hand, a 24-degree-of-freedom anthropomorphic robot. These environments are based on the **DAPG** (Demo Augmented Policy Gradient) research, which focuses on learning complex manipulation tasks using a combination of reinforcement learning and human demonstrations [robohive/envs/hands/hammer_v1.py:27-31]().

## Suite Overview

The suite is organized into two primary versions:
*   **V0 Envs**: The original environments released with the DAPG paper. They rely on the `mjrl` library and legacy wrappers [robohive/envs/hands/__init__.py:127-130]().
*   **V1 Envs**: Updated versions that are independent of `mjrl`, making them self-contained within RoboHive. They feature vectorized observation and reward calculations where rewards are recoverable directly from the observation vector [robohive/envs/hands/__init__.py:17-21]().

### Environment Registration
Environments are registered with OpenAI Gym and include standard tasks like hammering, door opening, pen reorientation, and object relocation [robohive/envs/hands/__init__.py:24-65]().

| Task | Gym ID | Entry Point Class | Max Steps |
| :--- | :--- | :--- | :--- |
| **Door** | `door-v1` | `DoorEnvV1` | 200 |
| **Hammer** | `hammer-v1` | `HammerEnvV1` | 200 |
| **Pen** | `pen-v1` | `PenEnvV1` | 100 |
| **Relocate** | `relocate-v1` | `RelocateEnvV1` | 200 |
| **Baoding** | `baoding-v1` | `BaodingFixedEnvV1` | 200 |

**Sources:** [robohive/envs/hands/__init__.py:24-104](), [robohive/envs/hands/door_v1.py:21](), [robohive/envs/hands/hammer_v1.py:25]().

---

## Core Environments Implementation

### 1. Hammer (HammerEnvV1)
The task requires the Adroit hand to pick up a hammer and hit a nail into a board.
*   **Reward Components**: Includes distance from palm to hammer (`palm_obj`), hammer head to nail (`tool_target`), and nail to goal (`target_goal`) [robohive/envs/hands/hammer_v1.py:88-94]().
*   **Actuator Tuning**: The wrist actuators (`A_WRJ1`, `A_WRJ0`) are tuned with significantly higher gains (`10`) compared to finger actuators (`1`) to handle the weight and impact of the tool [robohive/envs/hands/hammer_v1.py:57-60]().

### 2. Door (DoorEnvV1)
The hand must grasp a handle, rotate the latch, and swing the door open.
*   **Dynamics**: Tracks the `door_hinge` joint and `S_handle` site [robohive/envs/hands/door_v1.py:45-47]().
*   **Reward**: Dense reward combines `reach` (distance to handle) and `open` (hinge angle error) [robohive/envs/hands/door_v1.py:85-95]().

### 3. Pen (PenEnvV1)
A pen must be reoriented in the palm to match a target orientation.
*   **Orientation Tracking**: Uses the cosine similarity between the current pen vector (`obj_rot`) and target vector (`obj_des_rot`) [robohive/envs/hands/pen_v1.py:81-91]().

### 4. Relocate (RelocateEnvV1)
An object (ball) must be picked up and moved to a 3D target location in the air.
*   **Logic**: The reward structure shifts once the object is lifted off the table (`obj_pos[2] > 0.04`), adding components for palm-to-target and object-to-target distances [robohive/envs/hands/relocate_v1.py:97-105]().

### 5. Baoding Balls (BaodingFixedEnvV1)
Involves rotating two balls in the palm without dropping them.
*   **Tasks**: Supports `MOVE_TO_LOCATION`, `BAODING_CW` (Clockwise), and `BAODING_CCW` (Counter-Clockwise) [robohive/envs/hands/baoding_v1.py:17-22]().
*   **Target Updates**: Targets for the balls move along a circular trajectory in the palm [robohive/envs/hands/baoding_v1.py:102]().

**Sources:** [robohive/envs/hands/hammer_v1.py:74-101](), [robohive/envs/hands/door_v1.py:67-96](), [robohive/envs/hands/pen_v1.py:88-108](), [robohive/envs/hands/relocate_v1.py:93-112](), [robohive/envs/hands/baoding_v1.py:24-135]().

---

## Technical Architecture

### System Data Flow
The following diagram illustrates how a specific environment class (e.g., `HammerEnvV1`) interacts with the base simulation layer and MuJoCo assets.

**Logic to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["Hammering Task"]
        Physics["Physics Simulation"]
        Assets["DAPG Assets"]
    end

    subgraph "Code Entity Space"
        EnvClass["HammerEnvV1 (hammer_v1.py)"]
        BaseClass["MujocoEnv (env_base.py)"]
        Sim["DMSimScene (mj_sim_scene.py)"]
        XML["DAPG_hammer.xml"]
    end

    Task --> EnvClass
    EnvClass -- inherits --> BaseClass
    BaseClass -- manages --> Sim
    Sim -- loads --> XML
    XML -- includes --> AdroitAssets["assets.xml (SimHive)"]
    
    EnvClass -- calls --> GetObs["get_obs_dict()"]
    EnvClass -- calls --> GetRwd["get_reward_dict()"]
```
**Sources:** [robohive/envs/hands/hammer_v1.py:25-35](), [robohive/envs/hands/__init__.py:35-43](), [robohive/physics/sim_scene.py:84-89](), [robohive/envs/hands/assets/PDDM_baoding.xml:3-4]().

### Actuator and Gain Tuning
The Adroit hand uses a specific gain and bias parameterization in MuJoCo to simulate realistic tendon-driven behavior.

**Actuator Configuration Mapping**
```mermaid
graph LR
    subgraph "Actuator Groups"
        Wrist["Wrist (A_WRJ0, A_WRJ1)"]
        Fingers["Fingers (FF, MF, RF, LF, TH)"]
    end

    subgraph "Code Configuration (HammerEnvV1._setup)"
        WristGain["actuator_gainprm = 10"]
        FingerGain["actuator_gainprm = 1"]
        WristBias["actuator_biasprm = -10"]
        FingerBias["actuator_biasprm = -1"]
    end

    Wrist --> WristGain
    Wrist --> WristBias
    Fingers --> FingerGain
    Fingers --> FingerBias
```
**Sources:** [robohive/envs/hands/hammer_v1.py:57-60](), [robohive/envs/hands/door_v1.py:50-53](), [robohive/envs/hands/pen_v1.py:55-58]().

---

## Reward Structure and Solved Criteria

The V1 environments utilize a `weighted_reward_keys` dictionary to compute the final dense reward. The `get_reward_dict` function returns both the dense sum and a `solved` boolean flag.

| Environment | Solved Criterion | Key Reward Components |
| :--- | :--- | :--- |
| **Hammer** | `target_goal_dist < 0.010` | `palm_obj`, `tool_target`, `target_goal`, `smooth` |
| **Door** | `door_pos > 1.35` | `reach`, `open`, `bonus` |
| **Pen** | `rot_align > 0.95` and not dropped | `pos_align`, `rot_align`, `drop` |
| **Relocate** | `obj_tar_dist < 0.1` | `palm_obj`, `palm_tar`, `obj_tar` |
| **Baoding** | Proximity to circular targets | `pos_dist_1`, `pos_dist_2`, `drop_penalty` |

**Sources:** [robohive/envs/hands/hammer_v1.py:97](), [robohive/envs/hands/door_v1.py:92](), [robohive/envs/hands/pen_v1.py:104](), [robohive/envs/hands/relocate_v1.py:108](), [robohive/envs/hands/baoding_v1.py:39-46]().

---

## Visual Variants
The suite supports visual reinforcement learning via `register_visual_envs`. These variants override the default `obs_keys` to provide camera pixels instead of oracle state info.

*   **Encoders Supported**: `r3m` (18, 34, 50), `rrl` (18, 34, 50), `vc1s`, and standard `2d` [robohive/envs/hands/__init__.py:89]().
*   **Camera Views**: `vil_camera`, `view_1`, and `view_4` [robohive/envs/hands/__init__.py:75-77]().
*   **Proprioception**: Includes `hand_jnt` while excluding object/target positions to avoid state leakage [robohive/envs/hands/__init__.py:78-83]().

**Sources:** [robohive/envs/hands/__init__.py:68-90]().

---

# Page: MyoSuite: Musculoskeletal Environments

# MyoSuite: Musculoskeletal Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/base_v0.py](robohive/envs/myo/base_v0.py)
- [robohive/envs/myo/myobase/__init__.py](robohive/envs/myo/myobase/__init__.py)
- [robohive/envs/myo/myobase/walk_v0.py](robohive/envs/myo/myobase/walk_v0.py)
- [robohive/envs/myo/myochallenge/__init__.py](robohive/envs/myo/myochallenge/__init__.py)
- [robohive/envs/myo/myochallenge/relocate_v0.py](robohive/envs/myo/myochallenge/relocate_v0.py)
- [robohive/physics/mj_sim_scene.py](robohive/physics/mj_sim_scene.py)
- [robohive/physics/mjpy_sim_scene.py](robohive/physics/mjpy_sim_scene.py)
- [robohive/renderer/mj_renderer.py](robohive/renderer/mj_renderer.py)
- [robohive/renderer/mjpy_renderer.py](robohive/renderer/mjpy_renderer.py)
- [robohive/renderer/renderer.py](robohive/renderer/renderer.py)

</details>



MyoSuite is a collection of musculoskeletal environments designed for studying motor control, physiological conditions, and dexterous manipulation using biological muscle models. It leverages the RoboHive framework to provide contact-rich simulations of human-like limbs, including hands, arms, and legs.

### Overview of Musculoskeletal Architecture

The MyoSuite environments are built upon a specialized musculoskeletal layer that bridges standard MuJoCo simulation with biological muscle dynamics. This layer handles muscle activation, fatigue, and pathological conditions.

#### BaseV0 Musculoskeletal Layer
The `BaseV0` class [robohive/envs/myo/base_v0.py:9-118]() serves as the foundation for all MyoSuite environments. It extends `env_base.MujocoEnv` and introduces:
*   **Muscle Activation Mapping**: In `step()`, normalized actions are projected into actuator space using a sigmoid-like mapping if `normalize_act` is enabled [robohive/envs/myo/base_v0.py:79-83]().
*   **Physiological Conditions**: The `initializeConditions` method [robohive/envs/myo/base_v0.py:51-74]() allows for the injection of sarcopenia, fatigue, and re-afferentation.
*   **Rendering Extensions**: Support for rendering tendons and muscle activations in the viewer [robohive/envs/myo/base_v0.py:48]().

#### Physiological Conditions
MyoSuite allows for the simulation of specific physiological states by modifying muscle parameters during runtime:

| Condition | Mechanism | Code Implementation |
|:---|:---|:---|
| **Sarcopenia** | Reduces maximum muscle force by 50%. | [robohive/envs/myo/base_v0.py:54-56]() |
| **Fatigue** | Dynamically reduces `actuator_gainprm` based on the Ma et al. (2009) model. | [robohive/envs/myo/base_v0.py:62-67](), [robohive/envs/myo/base_v0.py:90-104]() |
| **Re-afferentation** | Redirects control signals (e.g., from EIP to EPL) to simulate tendon transfer. | [robohive/envs/myo/base_v0.py:71-74](), [robohive/envs/myo/base_v0.py:105-109]() |

**Sources:** [robohive/envs/myo/base_v0.py:9-118](), [robohive/envs/myo/myobase/__init__.py:13-46]()

---

### System Architecture Diagram

The following diagram illustrates the relationship between the base musculoskeletal environment and the specific sub-suites.

**MyoSuite Environment Hierarchy**
```mermaid
graph TD
    subgraph "Core Layer"
        BaseV0["BaseV0 (robohive.envs.myo.base_v0)"]
    end

    subgraph "Sub-Suites"
        MyoBase["MyoBase Suite"]
        MyoChallenge["MyoChallenge Suite"]
        MyoDM["MyoDM / MyoMimic"]
    end

    BaseV0 --> MyoBase
    BaseV0 --> MyoChallenge
    BaseV0 --> MyoDM

    MyoBase --> ReachEnvV0["ReachEnvV0 (walk_v0.py)"]
    MyoBase --> WalkEnvV0["WalkEnvV0 (walk_v0.py)"]
    
    MyoChallenge --> RelocateEnvV0["RelocateEnvV0 (relocate_v0.py)"]
    MyoChallenge --> ChaseTagEnvV0["ChaseTagEnvV0 (chasetag_v0.py)"]
    
    MyoDM --> TrackEnv["TrackEnv (TCDM)"]
```
**Sources:** [robohive/envs/myo/base_v0.py:9-13](), [robohive/envs/myo/myochallenge/relocate_v0.py:13-13](), [robohive/envs/myo/myobase/walk_v0.py:13-13](), [robohive/envs/myo/myobase/walk_v0.py:146-146]()

---

### Environment Sub-Suites

The MyoSuite is organized into several distinct sub-suites, each targeting different aspects of musculoskeletal control.

#### MyoBase Environments
The MyoBase suite contains fundamental tasks for both upper and lower limbs. It uses the `register_env_with_variants` pattern [robohive/envs/myo/myobase/__init__.py:14-46]() to automatically create versions of every environment with sarcopenia, fatigue, and (for hands) re-afferentation.
*   **Tasks**: Reaching, posing, walking, and object manipulation.
*   **Details**: For details, see [MyoBase Environments](#3.3.1).

#### MyoChallenge Environments
These environments were developed for the NeurIPS MyoChallenge competitions (2022 and 2023). They feature high-complexity tasks such as:
*   **Manipulation**: `RelocateEnvV0` [robohive/envs/myo/myochallenge/relocate_v0.py:13]() involves picking and placing objects with randomized properties.
*   **Locomotion**: `ChaseTagEnvV0` [robohive/envs/myo/myochallenge/__init__.py:65-66]() involves chasing or evading an opponent on varied terrain.
*   **Details**: For details, see [MyoChallenge Environments](#3.3.2).

#### MyoDM and MyoMimic
These suites focus on dexterous manipulation (DM) and tracking reference motions.
*   **MyoDM**: Tracking object trajectories using `TrackEnv`.
*   **MyoMimic**: Imitating human motion capture data.
*   **Details**: For details, see [MyoDM and MyoMimic: Dexterous Manipulation and Motion Tracking](#3.3.3).

---

### Data Flow: Action to Simulation

The following diagram maps the transition from high-level control signals to the low-level MuJoCo physics engine through the MyoSuite filters.

**Musculoskeletal Action Pipeline**
```mermaid
flowchart LR
    Action["Input Action (-1 to 1)"]
    
    subgraph "BaseV0 Filter"
        Sigmoid["Sigmoid Mapping (0 to 1)"]
        Condition["Physiological Condition Filter"]
    end
    
    subgraph "Physics Backend"
        RobotStep["Robot.step()"]
        Sim["DMSimScene / MjPySimScene"]
    end

    Action --> Sigmoid
    Sigmoid --> Condition
    Condition -- "muscle_a" --> RobotStep
    RobotStep -- "ctrl_desired" --> Sim
```
**Sources:** [robohive/envs/myo/base_v0.py:76-116](), [robohive/physics/mj_sim_scene.py:50-58](), [robohive/physics/mjpy_sim_scene.py:156-168]()

---

### Registration and Variants

MyoSuite environments utilize a variant registration pattern that simplifies the creation of physiological variants.

```python
# Example of the registration pattern in MyoBase
register_env_with_variants(id='myoFingerReachFixed-v0',
        entry_point='robohive.envs.myo.myobase.reach_v0:ReachEnvV0',
        max_episode_steps=100,
        kwargs={
            'model_path': curr_dir+'/../../../simhive/myo_sim/finger/myofinger_v0.xml',
            'target_reach_range': {'IFtip': ((0.2, 0.05, 0.20), (0.2, 0.05, 0.20)),},
            'normalize_act': True,
        }
    )
```
This single call generates the base environment plus `myoSarcFingerReachFixed-v0` and `myoFatiFingerReachFixed-v0` [robohive/envs/myo/myobase/__init__.py:22-37]().

**Sources:** [robohive/envs/myo/myobase/__init__.py:14-46](), [robohive/envs/myo/myobase/__init__.py:72-80]()

---

# Page: MyoBase Environments

# MyoBase Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/assets/hand/myohand_hold.xml](robohive/envs/myo/assets/hand/myohand_hold.xml)
- [robohive/envs/myo/assets/hand/myohand_keyturn.xml](robohive/envs/myo/assets/hand/myohand_keyturn.xml)
- [robohive/envs/myo/assets/hand/myohand_object.xml](robohive/envs/myo/assets/hand/myohand_object.xml)
- [robohive/envs/myo/assets/hand/myohand_pen.xml](robohive/envs/myo/assets/hand/myohand_pen.xml)
- [robohive/envs/myo/assets/hand/myohand_pose.xml](robohive/envs/myo/assets/hand/myohand_pose.xml)
- [robohive/envs/myo/assets/hand/myohand_tabletop.xml](robohive/envs/myo/assets/hand/myohand_tabletop.xml)
- [robohive/envs/myo/myobase/__init__.py](robohive/envs/myo/myobase/__init__.py)
- [robohive/envs/myo/myobase/key_turn_v0.py](robohive/envs/myo/myobase/key_turn_v0.py)
- [robohive/envs/myo/myobase/obj_hold_v0.py](robohive/envs/myo/myobase/obj_hold_v0.py)
- [robohive/envs/myo/myobase/pen_v0.py](robohive/envs/myo/myobase/pen_v0.py)
- [robohive/envs/myo/myobase/pose_v0.py](robohive/envs/myo/myobase/pose_v0.py)
- [robohive/envs/myo/myobase/reach_v0.py](robohive/envs/myo/myobase/reach_v0.py)
- [robohive/envs/myo/myobase/reorient_sar_v0.py](robohive/envs/myo/myobase/reorient_sar_v0.py)
- [robohive/envs/myo/myobase/walk_v0.py](robohive/envs/myo/myobase/walk_v0.py)

</details>



The **MyoBase** suite is a collection of musculoskeletal environments within RoboHive designed to benchmark motor control in physiologically realistic models. It includes a wide range of tasks from simple joint posing and fingertip reaching to complex dexterous manipulation and bipedal locomotion. A key feature of MyoBase is the automated generation of physiological variants (e.g., muscle fatigue or sarcopenia) for every registered task.

## Environment Registration and Variants

MyoBase uses a specialized registration pattern via the `register_env_with_variants` function. This utility not only registers the base environment but also automatically creates variants representing different physiological conditions by modifying the `muscle_condition` keyword argument.

### Physiological Variant Generation
When an environment is registered (e.g., `myoFingerReachFixed-v0`), the following variants are automatically appended to the registry:
*   **Sarcopenia**: Reductions in muscle force and speed (ID prefix: `myoSarc`).
*   **Fatigue**: Dynamic muscle fatigue models (ID prefix: `myoFati`).
*   **Re-afferentation**: Specific to `myoHand` environments, simulating tendon transfer or neural reorganization (ID prefix: `myoReaf`).

**System Registration Flow**
The following diagram illustrates how a single environment definition in `myobase/__init__.py` expands into multiple Gym-registered entities.

Title: MyoBase Registration and Variant Expansion
```mermaid
graph TD
    subgraph "Registration Logic"
        REWV["register_env_with_variants()"]
        REV["register_env_variant()"]
    end

    subgraph "Code Entities"
        init["robohive/envs/myo/myobase/__init__.py"]
        EV["robohive.envs.env_variants"]
        BaseV0["robohive.envs.myo.base_v0:BaseV0"]
    end

    init -- "calls" --> REWV
    REWV -- "1. Base Env" --> GymReg["gym.register()"]
    REWV -- "2. Sarcopenia" --> REV
    REWV -- "3. Fatigue" --> REV
    REWV -- "4. Reafferentation (Hand only)" --> REV
    
    REV -- "Injects 'muscle_condition'" --> GymReg
    GymReg -- "Instantiates" --> BaseV0
```
Sources: [robohive/envs/myo/myobase/__init__.py:14-45](), [robohive/envs/myo/myobase/__init__.py:52-89]()

---

## Upper-Limb and Manipulation Tasks

The manipulation suite covers a hierarchy of complexity, from single-joint control to multi-finger object manipulation.

### Posing and Reaching
*   **ReachEnvV0**: Targets fingertip reaching to 3D spatial goals. It uses `target_reach_range` to define the goal volume [robohive/envs/myo/myobase/reach_v0.py:14-123]().
*   **PoseEnvV0**: Focuses on joint-space control. It supports both fixed and random target joint configurations defined via `target_jnt_range` [robohive/envs/myo/myobase/pose_v0.py:12-115]().
*   **Elbow Environments**: Specialized `PoseEnvV0` instances using the `myoelbow_1dof6muscles.xml` model, including variants with an exoskeleton (`myoElbowPose1D6MExo`) [robohive/envs/myo/myobase/__init__.py:92-156]().

### Dexterous Manipulation
These environments utilize the `MyoHand` model and involve interaction with objects.

| Environment Class | Task Description | Key Observation Keys |
|:---|:---|:---|
| `PenTwirlFixedEnvV0` | Reorienting a pen to a target orientation. | `obj_pos`, `obj_rot`, `obj_des_rot` |
| `KeyTurnEnvV0` | Inserting and rotating a key in a lock. | `key_qpos`, `IFtip_approach`, `THtip_approach` |
| `ObjHoldFixedEnvV0` | Picking up and maintaining a stable hold on an object. | `obj_pos`, `obj_err` |
| `ProprioceptiveEnvV0` | Generalization of dexterity via Synergistic Action Representation (SAR). | `mlen`, `mvel`, `mforce`, `obj_err_rot` |

**Data Flow: Pen Reorientation**
Title: Pen Reorientation Observation and Reward Pipeline
```mermaid
graph LR
    subgraph "Simulation State"
        Sim["MuJoCo Sim"]
        Obj["Object Body"]
        Tar["Target Site"]
    end

    subgraph "PenTwirlFixedEnvV0"
        GetObs["get_obs_dict()"]
        GetRwd["get_reward_dict()"]
    end

    Obj -- "xpos" --> GetObs
    Tar -- "xpos" --> GetObs
    GetObs -- "obj_err_pos" --> GetRwd
    GetObs -- "obj_err_rot" --> GetRwd
    GetRwd -- "rot_align" --> Dense["dense_reward"]
    GetRwd -- "pos_align" --> Dense
```
Sources: [robohive/envs/myo/myobase/pen_v0.py:14-122](), [robohive/envs/myo/myobase/key_turn_v0.py:13-111](), [robohive/envs/myo/myobase/obj_hold_v0.py:13-100](), [robohive/envs/myo/myobase/reorient_sar_v0.py:14-122]()

---

## Locomotion Tasks

Locomotion environments focus on bipedal gait using the MyoLegs model.

### WalkEnvV0
The base walking environment targets forward velocity while maintaining balance.
*   **Observations**: Includes `com_vel` (Center of Mass velocity), `torso_angle`, `feet_heights`, and physiological signals like `muscle_force` [robohive/envs/myo/myobase/walk_v0.py:148-160]().
*   **Rewards**: A multi-component reward function balancing `vel_reward`, `cyclic_hip` (to encourage gait symmetry), and `ref_rot` [robohive/envs/myo/myobase/walk_v0.py:162-168]().

### Terrain and Specialized Locomotion
*   **TerrainEnvV0**: Extends walking to uneven surfaces (HeightFields).
*   **ReachEnvV0 (Locomotion)**: A variation where the leg must reach a specific spatial target with the foot, often used for studying foot placement [robohive/envs/myo/myobase/walk_v0.py:13-108]().

---

## Implementation Details

### Base Class Inheritance
All MyoBase environments inherit from `robohive.envs.myo.base_v0.BaseV0`. This base class handles the musculoskeletal simulation specifics, including muscle actuator dynamics and the injection of physiological conditions [robohive/envs/myo/myobase/walk_v0.py:9-13]().

### Asset Management
Models are loaded from the `simhive/myo_sim/` directory. For example:
*   **Finger**: `myofinger_v0.xml` [robohive/envs/myo/myobase/__init__.py:76-85]().
*   **Hand**: `myohand_assets.xml` and `myohand_body.xml` [robohive/envs/myo/assets/hand/myohand_tabletop.xml:20-48]().
*   **Scene**: Shared components like tables or terrain are included via MuJoCo's `<include>` tag [robohive/envs/myo/assets/hand/myohand_pen.xml:10-11]().

### Reward Structure
Rewards in MyoBase typically follow a weighted sum of dense components, while also providing a `sparse` and `solved` key for evaluation. Common components include:
*   **Alignment**: `pose_dist` or `reach_dist`.
*   **Regularization**: `act_reg` (penalizing high muscle activation) [robohive/envs/myo/myobase/pose_v0.py:103-113]().
*   **Bonus**: Threshold-based rewards for achieving the goal [robohive/envs/myo/myobase/reach_v0.py:97-105]().

Sources: [robohive/envs/myo/myobase/walk_v0.py:1-170](), [robohive/envs/myo/myobase/pose_v0.py:12-161](), [robohive/envs/myo/myobase/reach_v0.py:14-123](), [robohive/envs/myo/assets/hand/myohand_tabletop.xml:1-63]()

---

# Page: MyoChallenge Environments

# MyoChallenge Environments

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/assets/arm/myoarm_relocate.xml](robohive/envs/myo/assets/arm/myoarm_relocate.xml)
- [robohive/envs/myo/assets/leg/myolegs_chasetag.xml](robohive/envs/myo/assets/leg/myolegs_chasetag.xml)
- [robohive/envs/myo/assets/myo_relief.npy](robohive/envs/myo/assets/myo_relief.npy)
- [robohive/envs/myo/myochallenge/__init__.py](robohive/envs/myo/myochallenge/__init__.py)
- [robohive/envs/myo/myochallenge/baoding_v1.py](robohive/envs/myo/myochallenge/baoding_v1.py)
- [robohive/envs/myo/myochallenge/chasetag_v0.py](robohive/envs/myo/myochallenge/chasetag_v0.py)
- [robohive/envs/myo/myochallenge/relocate_v0.py](robohive/envs/myo/myochallenge/relocate_v0.py)
- [robohive/envs/myo/myochallenge/reorient_v0.py](robohive/envs/myo/myochallenge/reorient_v0.py)
- [robohive/envs/myo/myomimic/__init__.py](robohive/envs/myo/myomimic/__init__.py)
- [robohive/logger/examine_reference.py](robohive/logger/examine_reference.py)
- [robohive/tests/test_myo.py](robohive/tests/test_myo.py)

</details>



The MyoChallenge environments are a specialized collection of musculoskeletal tasks designed for the NeurIPS MyoChallenge competition series (2022-2023). These environments extend the `BaseV0` musculoskeletal layer to focus on complex dexterous manipulation and agile locomotion under physiological constraints.

## 2023 Challenge: Manipulation and Locomotion

The 2023 suite introduced a multi-phase challenge structure focusing on object relocation with an arm/hand system and a competitive "Chase Tag" task for the musculoskeletal legs.

### RelocateEnvV0 (Manipulation)
The `RelocateEnvV0` task requires a musculoskeletal arm to pick up an object and move it to a target location with a specific orientation.

*   **Implementation**: Inherits from `BaseV0` [robohive/envs/myo/myochallenge/relocate_v0.py:13-13]().
*   **Key Sites**: Uses `S_grasp` (palm), `object_o` (object center), and `target_o` (goal location) for distance calculations [robohive/envs/myo/myochallenge/relocate_v0.py:43-48]().
*   **Randomization**: Supports extensive domain randomization of object mass, friction, and geometry [robohive/envs/myo/myochallenge/relocate_v0.py:149-160]().
*   **Reward Structure**: A weighted sum of `pos_dist` and `rot_dist` [robohive/envs/myo/myochallenge/relocate_v0.py:16-19](). It includes a `solved` key triggered when both position and rotation errors fall below thresholds (`pos_th`, `rot_th`) [robohive/envs/myo/myochallenge/relocate_v0.py:105-105]().

### ChaseTagEnvV0 (Locomotion)
The `ChaseTagEnvV0` is a high-level environment where a musculoskeletal agent interacts with a `ChallengeOpponent` in a shared arena.

*   **Task Modes**: Supports `CHASE` (agent pursues opponent) and `EVADE` (agent flees from opponent) [robohive/envs/myo/myochallenge/chasetag_v0.py:29-32]().
*   **Terrain Generation**: Utilizes MuJoCo `hfield` [robohive/envs/myo/assets/leg/myolegs_chasetag.xml:17-17]() to generate `FLAT`, `HILLY`, or `ROUGH` terrains [robohive/envs/myo/myochallenge/chasetag_v0.py:19-23]().
*   **Data Flow**: The environment manages the physics for the musculoskeletal agent while manually updating the `mocap` position of the opponent based on its AI mode [robohive/envs/myo/myochallenge/chasetag_v0.py:88-108]().

**Sources**: [robohive/envs/myo/myochallenge/relocate_v0.py:1-113](), [robohive/envs/myo/myochallenge/chasetag_v0.py:1-180](), [robohive/envs/myo/myochallenge/__init__.py:7-127]().

---

## Opponent AI and Terrain Systems

The Locomotion track features a dynamic opponent and procedurally generated heightfields.

### ChallengeOpponent Behavior
The `ChallengeOpponent` class implements several behavior modes to provide a curriculum for the agent.

| Mode | Behavior Description | Code Reference |
| :--- | :--- | :--- |
| `static_stationary` | Opponent remains at a fixed coordinate (0, -5, 0). | [robohive/envs/myo/myochallenge/chasetag_v0.py:169-171]() |
| `stationary` | Opponent stays at its spawn location with zero velocity. | [robohive/envs/myo/myochallenge/chasetag_v0.py:134-135]() |
| `random` | Opponent moves using a `pink.ColoredNoiseProcess`. | [robohive/envs/myo/myochallenge/chasetag_v0.py:137-138]() |
| `chase_player` | Opponent calculates a vector toward the agent's pelvis and moves to intercept. | [robohive/envs/myo/myochallenge/chasetag_v0.py:140-141]() |

### Terrain Implementation
Terrains are managed via `hills_range`, `rough_range`, and `relief_range` parameters in the environment registration [robohive/envs/myo/myochallenge/__init__.py:96-98](). The `myo_relief.npy` file provides a pre-computed heightmap for complex navigation [robohive/envs/myo/assets/myo_relief.npy:1-3]().

**Locomotion System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Agent (Musculoskeletal)"]
        B["Opponent AI"]
        C["Terrain Surface"]
    end

    subgraph "Code Entity Space"
        A -->|"Inherits"| D["ChaseTagEnvV0"]
        D -->|"Uses"| E["ChallengeOpponent"]
        D -->|"Loads"| F["myolegs_chasetag.xml"]
        E -->|"Samples"| G["pink.ColoredNoiseProcess"]
        F -->|"Defines"| H["hfield: terrain"]
        H -->|"Loads Data"| I["myo_relief.npy"]
    end
```
**Sources**: [robohive/envs/myo/myochallenge/chasetag_v0.py:34-180](), [robohive/envs/myo/assets/leg/myolegs_chasetag.xml:17-23](), [robohive/envs/myo/myochallenge/__init__.py:64-127]().

---

## 2022 Challenge: Dexterous Manipulation

The 2022 suite focused on the `MyoHand` model, emphasizing fine motor control and object orientation.

### BaodingV1
A task requiring the hand to rotate two Baoding balls in the palm without dropping them.
*   **Task Choices**: `HOLD`, `BAODING_CW` (Clockwise), and `BAODING_CCW` (Counter-Clockwise) [robohive/envs/myo/myochallenge/baoding_v1.py:14-20]().
*   **Trajectory**: The environment generates a circular `goal_trajectory` for the balls to follow [robohive/envs/myo/myochallenge/baoding_v1.py:79-79]().
*   **Observation**: Includes positions and translational velocities for both balls (`object1_pos`, `object2_pos`, `object1_velp`, `object2_velp`) [robohive/envs/myo/myochallenge/baoding_v1.py:24-30]().

### DieReorientV0
A task focusing on reorienting a die to a target pose.
*   **Implementation**: `ReorientEnvV0` [robohive/envs/myo/myochallenge/reorient_v0.py:13-13]().
*   **Goal Logic**: Uses `goal_pos` and `goal_rot` to set target sites in MuJoCo [robohive/envs/myo/myochallenge/reorient_v0.py:33-34]().
*   **Success Metric**: Requires `pos_dist < pos_th` and `rot_dist < rot_th` [robohive/envs/myo/myochallenge/reorient_v0.py:114-114]().

**Manipulation Data Flow**
```mermaid
graph LR
    subgraph "Logic"
        R["ReorientEnvV0"]
        B["BaodingEnvV1"]
    end

    subgraph "MuJoCo Data (sim.data)"
        Q["qpos[:-6] (Hand Joints)"]
        OBJ["site_xpos (Object)"]
        TARG["site_xpos (Target)"]
    end

    R -->|"get_obs_dict"| Q
    R -->|"get_obs_dict"| OBJ
    B -->|"step"| TARG
    TARG -->|"update"| B
```
**Sources**: [robohive/envs/myo/myochallenge/baoding_v1.py:1-152](), [robohive/envs/myo/myochallenge/reorient_v0.py:1-121](), [robohive/envs/myo/myochallenge/__init__.py:130-170]().

---

## Environment Registration and Variants

Environments are registered with specific difficulty phases (P1, P2) and evaluation configurations.

| Env ID | Entry Point | Key Characteristics |
| :--- | :--- | :--- |
| `myoChallengeRelocateP1-v0` | `relocate_v0:RelocateEnvV0` | Fixed object size/mass, limited target range. |
| `myoChallengeRelocateP2-v0` | `relocate_v0:RelocateEnvV0` | Randomized object mass (50-200g), friction, and geometry. |
| `myoChallengeChaseTagP2-v0` | `chasetag_v0:ChaseTagEnvV0` | Random terrain, randomized opponent policies (static, stationary, random). |
| `myoChallengeChaseTagP2eval-v0` | `chasetag_v0:ChaseTagEnvV0` | Evaluation variant with `repeller_opponent` and higher velocity ranges. |

**Sources**: [robohive/envs/myo/myochallenge/__init__.py:7-170](), [robohive/tests/test_myo.py:19-21]().

---

# Page: MyoDM and MyoMimic: Dexterous Manipulation and Motion Tracking

# MyoDM and MyoMimic: Dexterous Manipulation and Motion Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/assets/myo_relief.npy](robohive/envs/myo/assets/myo_relief.npy)
- [robohive/envs/myo/myobase/baoding_v1.py](robohive/envs/myo/myobase/baoding_v1.py)
- [robohive/envs/myo/myochallenge/chasetag_v0.py](robohive/envs/myo/myochallenge/chasetag_v0.py)
- [robohive/envs/myo/myodm/__init__.py](robohive/envs/myo/myodm/__init__.py)
- [robohive/envs/myo/myodm/myodm_v0.py](robohive/envs/myo/myodm/myodm_v0.py)
- [robohive/envs/myo/myomimic/__init__.py](robohive/envs/myo/myomimic/__init__.py)
- [robohive/envs/myo/myomimic/myomimic_v0.py](robohive/envs/myo/myomimic/myomimic_v0.py)
- [robohive/envs/tcdm/__init__.py](robohive/envs/tcdm/__init__.py)
- [robohive/envs/tcdm/track.py](robohive/envs/tcdm/track.py)
- [robohive/logger/examine_reference.py](robohive/logger/examine_reference.py)
- [robohive/logger/reference_motion.py](robohive/logger/reference_motion.py)
- [robohive/tests/test_myo.py](robohive/tests/test_myo.py)

</details>



This section covers the **MyoDM** (MyoDex Manipulation) and **MyoMimic** suites, which focus on tracking complex object trajectories and imitating human motion capture data using musculoskeletal models. These environments leverage the `ReferenceMotion` system to guide agents through high-dimensional tasks.

### 1. MyoDM: Dexterous Manipulation Suite

The MyoDM suite, based on the **MyoDex** project, enables the `MyoHand` to perform intricate manipulations with a wide variety of objects (e.g., airplanes, alarm clocks, scissors) by tracking reference trajectories [robohive/envs/myo/myodm/__init__.py:19-81]().

#### TrackEnv Implementation
The core class for these tasks is `TrackEnv`, which inherits from `BaseV0` [robohive/envs/myo/myodm/myodm_v0.py:21](). It implements a dynamic XML processing pipeline that replaces a placeholder `OBJECT_NAME` in the MJCF model with the specific object for the task at runtime [robohive/envs/myo/myodm/myodm_v0.py:45-60]().

**Key Components:**
*   **Reference Tracking**: Uses `ReferenceMotion` to load `.npz` trajectory files containing time, robot joint positions, and object poses [robohive/envs/myo/myodm/myodm_v0.py:96]().
*   **Reward Structure**: Combines `pose` tracking, `object` tracking, and a `bonus` for successful manipulation [robohive/envs/myo/myodm/myodm_v0.py:32-37]().
*   **Terminations**: Can terminate based on object failure (`obj_fail_thresh`) or pose deviation (`qpos_fail_thresh`) [robohive/envs/myo/myodm/myodm_v0.py:117-124]().

#### Data Flow: Reference to Simulation
The following diagram illustrates how reference data from `.npz` files is injected into the `TrackEnv` lifecycle.

**MyoDM Reference Data Flow**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["'MyoHandAirplaneFly-v0'"]
        TrajFile["'MyoHand_airplane_fly1.npz'"]
    end

    subgraph "Code Entity Space"
        TS["task_spec (namedtuple)"]
        RM["ReferenceMotion class"]
        TE["TrackEnv._setup()"]
        SIM["SimScene (MuJoCo)"]
    end

    Task --> TS
    TrajFile --> RM
    TS --> TE
    RM --> TE
    TE -- "set_init_qpos" --> SIM
    TE -- "get_reference(time)" --> RM
    RM -- "ReferenceStruct" --> TE
```
Sources: [robohive/envs/myo/myodm/__init__.py:10-15](), [robohive/envs/myo/myodm/myodm_v0.py:85-100](), [robohive/logger/reference_motion.py:32-48]()

---

### 2. MyoMimic: Motion Capture Imitation

The MyoMimic suite focuses on musculoskeletal imitation of human movements, specifically for the lower limbs (`MyoLegs`). It utilizes Inverse Kinematics (IK) processed trajectories from the `myomotion` dataset [robohive/envs/myo/myomimic/__init__.py:10-12]().

#### Implementation Details
*   **Environment Class**: Also uses a `TrackEnv` variant specifically tuned for robot state imitation [robohive/envs/myo/myomimic/myomimic_v0.py:21]().
*   **Observations**: Primarily focuses on `robot_err`, which is the difference between current joint positions and the reference motion [robohive/envs/myo/myomimic/myomimic_v0.py:117]().
*   **Tasks**: Includes dynamic actions such as `jumpIK`, `runIK`, `walkIK`, and `squatIK` across multiple subjects [robohive/envs/myo/myomimic/__init__.py:24-36]().

**MyoMimic System Architecture**
```mermaid
graph LR
    subgraph "Reference Motion System"
        REF_DATA["Subj04run_63IK.npz"]
        REF_CLASS["ReferenceMotion"]
    end

    subgraph "MyoMimic Env"
        MIMIC_ENV["TrackEnv (myomimic_v0.py)"]
        GET_OBS["get_obs_dict()"]
        PLAYBACK["playback()"]
    end

    REF_DATA --> REF_CLASS
    REF_CLASS --> MIMIC_ENV
    MIMIC_ENV --> GET_OBS
    GET_OBS -- "curr_ref.robot" --> MIMIC_ENV
    PLAYBACK -- "qpos_from_robot_object" --> MIMIC_ENV
```
Sources: [robohive/envs/myo/myomimic/myomimic_v0.py:108-122](), [robohive/envs/myo/myomimic/myomimic_v0.py:148-155](), [robohive/envs/myo/myomimic/__init__.py:27]()

---

### 3. TCDM: Trajectory-based Dexterous Manipulation

The TCDM suite (from "Learning Dexterous Manipulation from Exemplar Object Trajectories") provides a similar tracking interface for the **Adroit** hand [robohive/envs/tcdm/track.py:20-26]().

*   **Logic**: It shares the same `TrackEnv` logic as MyoDM but is applied to the Adroit platform [robohive/envs/tcdm/track.py:20]().
*   **Object Handling**: Dynamically modifies `Adroit_object.xml` to swap objects like `banana`, `binoculars`, or `cup` [robohive/envs/tcdm/__init__.py:78-84]().
*   **Horizon**: Standardized at 75 steps for most tracking tasks [robohive/envs/tcdm/__init__.py:76]().

---

### 4. Reference Motion Utilities

The tracking suites rely on a centralized utility for managing temporal data.

| Feature | Description | File Reference |
| :--- | :--- | :--- |
| **ReferenceStruct** | Namedtuple containing `time`, `robot`, `robot_vel`, `object`, and initial states. | [robohive/logger/reference_motion.py:13-20]() |
| **ReferenceType** | Enum defining `FIXED`, `RANDOM`, or `TRACK` behaviors. | [robohive/logger/reference_motion.py:24-29]() |
| **examine_reference** | CLI tool to visualize trajectories embedded in an environment. | [robohive/logger/examine_reference.py:17-43]() |
| **Playback** | Method to step through a trajectory without a policy for verification. | [robohive/envs/myo/myomimic/myomimic_v0.py:148-155]() |

#### Reference Motion Resolution Logic
The `ReferenceMotion` class handles the interpolation and timing of the trajectories:
1.  **Load**: Parses `.npz` or `.pkl` files into a dictionary [robohive/logger/reference_motion.py:109-144]().
2.  **Find Timeslot**: Identifies the index in the trajectory matching the current simulation time [robohive/logger/reference_motion.py:147-162]().
3.  **Extrapolation**: If `motion_extrapolation` is True, it holds the last frame when the motion ends [robohive/logger/reference_motion.py:34]().

Sources: [robohive/logger/reference_motion.py:1-162](), [robohive/logger/examine_reference.py:1-48]()

---

# Page: Multi-Task Suite (FrankaKitchen)

# Multi-Task Suite (FrankaKitchen)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/multi_task/README.md](robohive/envs/multi_task/README.md)
- [robohive/envs/multi_task/common/desk/franka_desk.xml](robohive/envs/multi_task/common/desk/franka_desk.xml)
- [robohive/envs/multi_task/common/franka_appliance_v1.py](robohive/envs/multi_task/common/franka_appliance_v1.py)
- [robohive/envs/multi_task/common/franka_kitchen_v2.py](robohive/envs/multi_task/common/franka_kitchen_v2.py)
- [robohive/envs/multi_task/common/microwave/franka_microwave.xml](robohive/envs/multi_task/common/microwave/franka_microwave.xml)
- [robohive/envs/multi_task/common/slidecabinet/franka_slidecabinet.xml](robohive/envs/multi_task/common/slidecabinet/franka_slidecabinet.xml)
- [robohive/envs/multi_task/multi_task_base_v1.py](robohive/envs/multi_task/multi_task_base_v1.py)
- [robohive/envs/multi_task/substeps1/__init__.py](robohive/envs/multi_task/substeps1/__init__.py)
- [robohive/envs/multi_task/substeps1/franka_kitchen.py](robohive/envs/multi_task/substeps1/franka_kitchen.py)
- [robohive/envs/multi_task/substeps2/__init__.py](robohive/envs/multi_task/substeps2/__init__.py)
- [robohive/envs/multi_task/substeps9/__init__.py](robohive/envs/multi_task/substeps9/__init__.py)
- [robohive/envs/multi_task/utils/parse_demos.py](robohive/envs/multi_task/utils/parse_demos.py)

</details>



The Multi-Task suite is designed to study generalization in unstructured environments with long-horizon manipulation problems [robohive/envs/multi_task/README.md:1-2](). It centers on the **FrankaKitchen** domain, featuring a Franka Emika Panda robot in a kitchen environment containing various interactive elements like microwaves, cabinets, stove knobs, and kettles [robohive/envs/multi_task/README.md:4-5]().

### KitchenBase Environment

The `KitchenBase` class serves as the foundational environment for all kitchen-related tasks. It inherits from `MujocoEnv` and implements the core logic for managing robot joints, object joints, and task-specific reward structures [robohive/envs/multi_task/multi_task_base_v1.py:17-115]().

#### Key Components and Implementation
*   **Joint Configuration**: The environment distinguishes between `robot_jnt_names` (the 7-DOF arm + 2-DOF gripper) and `obj_jnt_names` (the interactive kitchen components) [robohive/envs/multi_task/multi_task_base_v1.py:78-91]().
*   **Interaction Sites**: Specific sites in the MuJoCo model are mapped to objects (e.g., `microhandle_site` for the microwave) to track approach errors and interaction proximity [robohive/envs/multi_task/multi_task_base_v1.py:91-103]().
*   **Proximity Logic**: The `get_dof_proximity` function determines success thresholds based on joint types. It uses different angular and linear thresholds for `mjJNT_HINGE` and `mjJNT_SLIDE` joints respectively [robohive/envs/multi_task/multi_task_base_v1.py:133-154]().

#### Observation and Reward Space
The environment supports both state-based and visual observation modes.

| Key | Description | Weight |
| :--- | :--- | :--- |
| `robot_jnt` | Current joint positions of the Franka arm | 1.0 |
| `objs_jnt` | Current joint positions of kitchen objects | 1.0 |
| `obj_goal` | Target joint positions for the current task | 1.0 |
| `approach_err` | Distance between EE and object interaction site | 1.0 |
| `bonus` | Reward for reaching the target proximity | 0.5 |

Sources: [robohive/envs/multi_task/multi_task_base_v1.py:19-44](), [robohive/envs/multi_task/multi_task_base_v1.py:157-172]()

---

### FrankaKitchen-v4 Task Variants

The `v4` release introduces standardized variants to facilitate benchmarking of visual generalization [robohive/envs/multi_task/README.md:9-10]().

#### Variant Definitions
1.  **Fixed-v4**: State-based stationary environments with no randomization of robot or object positions [robohive/envs/multi_task/substeps1/franka_kitchen.py:31-32]().
2.  **Random-v4**: State-based environments with random robot initialization, including joint noise and relative base position randomization [robohive/envs/multi_task/substeps1/franka_kitchen.py:58-59]().
3.  **Random_v2d-v4**: Visual environments using pixel observations from four cameras (`top`, `left`, `right`, `wrist`) with the same randomization as `Random-v4` [robohive/envs/multi_task/substeps1/franka_kitchen.py:85-86]().

#### Multi-Task Hierarchy
Tasks are organized into subgroups to ensure diversity and standard training/test splits [robohive/envs/multi_task/substeps1/franka_kitchen.py:25-29]().

```mermaid
graph TD
    subgraph "Subgroups"
        A["FK1_FIXED_5A (MicroOpen, Knob1On...)"]
        B["FK1_FIXED_5B (MicroClose, LightOn...)"]
        C["FK1_FIXED_5C (Stove1Kettle, Knob3On...)"]
        D["FK1_FIXED_5D (Stove4Kettle, LightOff...)"]
    end
    
    A --> E["FK1_FIXED_20"]
    B --> E
    C --> E
    D --> E
    
    E -- "Random Variants" --> F["FK1_RANDOM_20"]
    E -- "Visual Variants" --> G["FK1_RANDOM_V2D_20"]
```
Sources: [robohive/envs/multi_task/substeps1/franka_kitchen.py:32-110](), [robohive/envs/multi_task/README.md:11-21]()

---

### Task Identifiers and Configuration

Tasks are defined by their target `obj_goal` and initial `obj_init` joint configurations.

#### Kitchen Objects and Joints
The `FrankaKitchen` class defines the following mappings:
*   **Knobs**: `knob1_joint` through `knob4_joint` [robohive/envs/multi_task/common/franka_kitchen_v2.py:45-48]().
*   **Doors**: `slidedoor_joint`, `leftdoorhinge`, `rightdoorhinge` [robohive/envs/multi_task/common/franka_kitchen_v2.py:50-52]().
*   **Appliances**: `micro0joint` (Microwave), `lightswitch_joint` [robohive/envs/multi_task/common/franka_kitchen_v2.py:49-53]().
*   **Kettle**: 6-DOF pose (`kettle0:Tx` through `kettle0:Rz`) [robohive/envs/multi_task/common/franka_kitchen_v2.py:54-59]().

#### Multi-Step Variants
RoboHive supports sequential tasks where multiple objects must be manipulated within a single episode.
*   **Substeps 2**: Example `FK1_MicroSlideClose` targets both `micro0joint` and `slidedoor_joint` [robohive/envs/multi_task/substeps2/__init__.py:19-32]().
*   **Substeps 9**: Tasks like `FK1_OpenAll` or `FK1_CloseAll` involve nearly every interactive joint in the scene [robohive/envs/multi_task/substeps9/__init__.py:20-56]().

Sources: [robohive/envs/multi_task/common/franka_kitchen_v2.py:19-60](), [robohive/envs/multi_task/substeps2/__init__.py:18-32]()

---

### System Architecture: From Registry to Physics

The following diagram illustrates the relationship between the environment registration logic and the underlying simulation entities.

```mermaid
classDiagram
    class FrankaKitchen {
        +OBJ_JNT_NAMES
        +OBJ_INTERACTION_SITES
        +_setup()
        +reset()
    }
    class KitchenBase {
        +robot_dofs
        +obj_dof_adrs
        +get_dof_proximity()
        +get_obs_dict()
    }
    class MujocoEnv {
        +sim
        +data
        +step()
    }
    
    FrankaKitchen --|> KitchenBase : Inherits
    KitchenBase --|> MujocoEnv : Inherits
    
    FrankaKitchen ..> register_all_env_variants : Called by
    register_all_env_variants ..> gym_register : Uses
```
Sources: [robohive/envs/multi_task/common/franka_kitchen_v2.py:11-131](), [robohive/envs/multi_task/multi_task_base_v1.py:17-154](), [robohive/envs/multi_task/substeps1/franka_kitchen.py:126-173]()

---

### Demo Parsing and Playback Utilities

The `parse_demos.py` utility provides tools for processing human teleoperation logs (stored in `.mjl` format) and converting them into training data [robohive/envs/multi_task/utils/parse_demos.py:162-183]().

#### Key Functions
*   **`render_demos`**: Visualizes demos by overriding simulation state (`qpos`, `qvel`) directly from logs. This ignores physics constraints to show the recorded trajectory [robohive/envs/multi_task/utils/parse_demos.py:66-82]().
*   **`gather_training_data`**: Replays demos using the environment's `step()` function. It calculates the necessary actions to follow the demo trajectory while respecting simulation physics [robohive/envs/multi_task/utils/parse_demos.py:86-158]().
*   **`parse_mjl_logs`**: Extracts time, joint positions, and control signals from raw log files [robohive/envs/multi_task/utils/parse_demos.py:193-195]().

Sources: [robohive/envs/multi_task/utils/parse_demos.py:1-224]()

---

# Page: Quadruped Suite (ROBEL D'Kitty)

# Quadruped Suite (ROBEL D'Kitty)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/quadrupeds/__init__.py](robohive/envs/quadrupeds/__init__.py)
- [robohive/envs/quadrupeds/dkitty/dkitty_stand_v0.config](robohive/envs/quadrupeds/dkitty/dkitty_stand_v0.config)
- [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.config](robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.config)
- [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.xml](robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.xml)
- [robohive/envs/quadrupeds/orient_v0.py](robohive/envs/quadrupeds/orient_v0.py)
- [robohive/envs/quadrupeds/stand_v0.py](robohive/envs/quadrupeds/stand_v0.py)
- [robohive/envs/quadrupeds/walk_v0.py](robohive/envs/quadrupeds/walk_v0.py)
- [robohive/tests/test_quads.py](robohive/tests/test_quads.py)

</details>



The Quadruped Suite in RoboHive is based on the **ROBEL (Robotics Benchmarks for Learning)** framework, specifically utilizing the **D'Kitty** platform [robohive/envs/quadrupeds/walk_v0.py:45-50](). D'Kitty is a low-cost, 12-DOF quadruped robot designed for research in locomotion and agile maneuvers. The suite provides standardized environments for walking, orienting, and standing, with support for both proprioceptive and visual observation spaces.

## Environment Overview

The suite is organized around three primary task categories: walking to a target, orienting to a heading, and maintaining a standing pose.

### Core Task Environments
| Task | Class | Description |
| :--- | :--- | :--- |
| **Walk** | `WalkBaseV0` | Move the torso to a target (x, y) location while maintaining upright posture [robohive/envs/quadrupeds/walk_v0.py:15](). |
| **Orient** | `OrientBaseV0` | Rotate the torso to face a specific heading while remaining stationary [robohive/envs/quadrupeds/orient_v0.py:15](). |
| **Stand** | `StandBaseV0` | Maintain a specific joint configuration and upright torso [robohive/envs/quadrupeds/stand_v0.py:16](). |

### Environment Variants
RoboHive uses the `register_env_variant` pattern to create diverse task difficulties:
*   **Fixed**: Targets are at static locations defined in the environment registration [robohive/envs/quadrupeds/__init__.py:13-23]().
*   **Random**: Targets (distance and angle) are randomized upon reset [robohive/envs/quadrupeds/__init__.py:26-34]().
*   **Visual (_v2d)**: Observations are restricted to camera inputs and time, removing direct access to oracle state information like `root_pos` [robohive/envs/quadrupeds/__init__.py:38-49]().

### Data Flow: Natural Language to Code Entities
The following diagram maps high-level task concepts to the specific code implementations and data structures used in the Quadruped suite.

**Task Mapping Diagram**
```mermaid
graph TD
    subgraph "Natural Language Task"
        A["'Walk to Green Circle'"]
        B["'Turn to face Yellow Marker'"]
        C["'Stand Upright'"]
    end

    subgraph "Code Entity Space"
        A --> D["WalkBaseV0"]
        B --> E["OrientBaseV0"]
        C --> F["StandBaseV0"]
        
        D -- "Reward" --> G["target_dist_cost"]
        E -- "Reward" --> H["heading"]
        F -- "Reward" --> I["pose_error_cost"]
        
        G -- "Uses" --> J["self.target_sid"]
        H -- "Uses" --> K["self.heading_sid"]
        I -- "Uses" --> L["self._desired_pose"]
    end
```
Sources: [robohive/envs/quadrupeds/walk_v0.py:152](), [robohive/envs/quadrupeds/orient_v0.py:155](), [robohive/envs/quadrupeds/stand_v0.py:157](), [robohive/envs/quadrupeds/walk_v0.py:79-80]().

---

## Technical Implementation

### Ego-centric Observation Design
A key feature of the D'Kitty environments is the transformation of world-space coordinates into the robot's local (ego-centric) frame. This is primarily handled in `get_obs_dict`.

1.  **Heading Alignment**: The alignment between the current torso heading (y-axis) and the desired heading is calculated using `calculate_cosine` [robohive/envs/quadrupeds/walk_v0.py:106-113]().
2.  **Relative Target Error**: The target's XY position is projected into the torso's coordinate frame by multiplying the relative vector by the transpose of the torso's rotation matrix [robohive/envs/quadrupeds/walk_v0.py:118-120]().
3.  **Upright Component**: Extracted directly from the torso's rotation matrix (z-component of the up vector) [robohive/envs/quadrupeds/walk_v0.py:116]().

**Observation Logic Diagram**
```mermaid
graph LR
    subgraph "MuJoCo Sim Data"
        M1["sim.data.site_xpos"]
        M2["sim.data.site_xmat"]
    end

    subgraph "get_obs_dict Calculation"
        M1 --> P["kitty_xy"]
        M1 --> T["target_xy"]
        M2 --> R["rot_mat (Torso)"]
        
        T -- "Subtraction" --> D["World Delta"]
        D -- "matmul(R.T, delta)" --> E["target_error_rel"]
    end

    subgraph "Output Dictionary"
        E --> O["'target_error'"]
        R -- "Index [8]" --> U["'upright'"]
    end
```
Sources: [robohive/envs/quadrupeds/walk_v0.py:100-137](), [robohive/envs/quadrupeds/orient_v0.py:99-136]().

### Reward Components
Rewards are structured to balance task completion with stability. Common components include:
*   **upright**: Linear reward based on the torso being vertical. It uses an `upright_threshold` (typically 0.9) to determine if the robot is failing [robohive/envs/quadrupeds/walk_v0.py:154]().
*   **falling**: A heavy penalty (weight: 100.0) triggered if the `upright` value drops below the threshold [robohive/envs/quadrupeds/walk_v0.py:156]().
*   **heading**: Reward for aligning the robot's front with the target heading [robohive/envs/quadrupeds/walk_v0.py:158]().
*   **pose_error_cost**: (Stand only) Negative absolute error between current joint positions and the target stand pose [robohive/envs/quadrupeds/stand_v0.py:157]().

---

## Asset Structure (`robel_sim`)

The environments load MuJoCo models that reference external assets from the `robel_sim` repository.

### XML Configuration
The main environment files (e.g., `dkitty_walk_v0.xml`) use `<include>` tags to pull in robot definitions and scenes:
*   **Scene**: `rooftop_scene.xml` provides the ground plane and lighting [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.xml:22]().
*   **Robot Dependencies**: `dependenciesA_xh-v2.1.xml` contains meshes and materials [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.xml:35]().
*   **Kinematic Chain**: `chainA_xh-v2.1.xml` defines the joints and bodies of the D'Kitty [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.xml:56]().

### Hardware Config Files
RoboHive uses `.config` files to map simulation IDs to physical hardware (Dynamixel motors and OptiTrack markers) [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.config:1-18]().
*   **Actuators**: Define `pos_range`, `scale`, and `offset` for the 12 Dynamixel motors (FR, FL, BL, BR legs) [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.config:33-46]().
*   **Root Tracking**: Defines the OptiTrack interface for tracking the torso's 6-DOF pose in real-world deployments [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.config:3-14]().

Sources: [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.xml:1-61](), [robohive/envs/quadrupeds/dkitty/dkitty_walk_v0.config:1-63]().

---

# Page: Claw and Functional Manipulation Suites

# Claw and Functional Manipulation Suites

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/arms/franka/assets/franka_busbin_v0.xml](robohive/envs/arms/franka/assets/franka_busbin_v0.xml)
- [robohive/envs/claws/reorient_v0.py](robohive/envs/claws/reorient_v0.py)
- [robohive/envs/claws/trifinger/trifinger_reorient.xml](robohive/envs/claws/trifinger/trifinger_reorient.xml)
- [robohive/envs/env_variants.py](robohive/envs/env_variants.py)
- [robohive/envs/fm/__init__.py](robohive/envs/fm/__init__.py)
- [robohive/envs/fm/assets/dmanus.xml](robohive/envs/fm/assets/dmanus.xml)
- [robohive/envs/fm/assets/franka_dmanus.xml](robohive/envs/fm/assets/franka_dmanus.xml)
- [robohive/envs/fm/assets/franka_robotiq.xml](robohive/envs/fm/assets/franka_robotiq.xml)
- [robohive/envs/fm/franka_ee_pose_v0.py](robohive/envs/fm/franka_ee_pose_v0.py)
- [robohive/envs/fm/franka_robotiq_data_v0.py](robohive/envs/fm/franka_robotiq_data_v0.py)
- [robohive/tests/test_fm.py](robohive/tests/test_fm.py)

</details>



The **Claw** and **Functional Manipulation (FM)** suites provide environments for complex reorientation and multi-effector manipulation. The Claw suite focuses on the TriFinger platform for dexterous object manipulation, while the FM suite enables modular robot configurations by dynamically attaching various end-effectors (DManus, Robotiq) to a Franka Emika Panda arm through runtime XML surgery.

## TriFinger Claw Reorientation
The Claw suite is primarily represented by the `ReorientBaseV0` class, which facilitates object reorientation tasks using the TriFinger robot.

### Implementation Details
The environment tracks the pose error between an object site and a target site. The target's position and orientation are randomized within specified ranges during each reset [robohive/envs/claws/reorient_v0.py:101-112]().

*   **Observation Space**: Includes joint positions (`qp`), joint velocities (`qv`), and the Cartesian position/rotation errors between the object and target sites [robohive/envs/claws/reorient_v0.py:17-19]().
*   **Reward Structure**: A weighted sum of `reach_pos` (Euclidean distance) and `reach_rot` (rotation error), with bonuses for achieving proximity thresholds [robohive/envs/claws/reorient_v0.py:82-99]().

### Claw System Mapping
The following diagram maps the logical components of the Claw reorientation task to their code entities.

**Diagram: Claw Reorientation Logic**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["TriFinger Robot"]
        B["Object Reorientation"]
        C["Target Randomization"]
    end

    subgraph "Code Entity Space"
        A --- D["ReorientBaseV0"]
        D --- E["robohive/envs/claws/reorient_v0.py"]
        B --- F["get_obs_dict()"]
        C --- G["reset()"]
    end

    F --- H["reach_pos_err"]
    F --- I["reach_rot_err"]
    G --- J["target_xyz_range"]
    G --- K["target_euler_range"]
```
Sources: [robohive/envs/claws/reorient_v0.py:15-113](), [robohive/envs/claws/trifinger/trifinger_reorient.xml:1-51]()

---

## Functional Manipulation (FM) Suite
The FM suite is designed for "Functional Manipulation," where a robot arm (Franka) is paired with different end-effectors to perform task-specific actions. It heavily utilizes **Runtime XML Surgery** to assemble these modular robots.

### Runtime XML Surgery via `reassign_parent`
Unlike standard suites that load static MJCF files, the FM suite dynamically attaches an end-effector (the "donor") to the robot arm (the "receiver") at runtime [robohive/envs/fm/franka_ee_pose_v0.py:31-36]().

1.  **Load Raw XML**: The base Franka model and end-effector models are loaded into strings.
2.  **Reassign Parent**: The `reassign_parent` utility is called to move the `ee_mount` node of the end-effector to become a child of the `panda0_link7` node on the Franka arm [robohive/envs/fm/franka_ee_pose_v0.py:33]().
3.  **Process and Save**: The resulting XML is written to a temporary `_processed.xml` file, which is then loaded by the MuJoCo simulator [robohive/envs/fm/franka_ee_pose_v0.py:34-36]().
4.  **Cleanup**: Temporary files are removed after the simulation initializes [robohive/envs/fm/franka_ee_pose_v0.py:62-64]().

### End-Effector Variants
| Class | End-Effector | Joint Count | Description |
| :--- | :--- | :--- | :--- |
| `FrankaEEPose` | DManus | 17 (Arm + Hand) | Reaching fixed/random joint poses with the DManus hand [robohive/envs/fm/franka_ee_pose_v0.py:16-126](). |
| `FrankaRobotiqPose` | Robotiq | 8 (Arm + Gripper) | Reaching joint poses with the Robotiq 2F-85 gripper [robohive/envs/fm/franka_ee_pose_v0.py:127-146](). |
| `FrankaRobotiqData` | Robotiq | N/A | Specialized for multi-camera data collection [robohive/envs/fm/franka_robotiq_data_v0.py:16-113](). |

### FM System Architecture
This diagram illustrates the relationship between the base classes and the XML manipulation process.

**Diagram: FM Suite Architecture and XML Surgery**
```mermaid
graph TD
    subgraph "Initialization Flow"
        Init["__init__()"] --> Surgery["reassign_parent()"]
        Surgery --> Save["_processed.xml"]
        Save --> Base["MujocoEnv.__init__()"]
        Base --> Setup["_setup()"]
    end

    subgraph "Classes"
        C1["FrankaEEPose"]
        C2["FrankaRobotiqPose"]
        C3["FrankaRobotiqData"]
    end

    subgraph "End Effectors (Donor Nodes)"
        D1["ee_mount (DManus)"]
        D2["ee_mount (Robotiq)"]
    end

    C1 & C2 & C3 -- calls --> Surgery
    Surgery -- connects to --> R["panda0_link7 (Receiver)"]
    D1 -.-> Surgery
    D2 -.-> Surgery
```
Sources: [robohive/envs/fm/franka_ee_pose_v0.py:16-50](), [robohive/envs/fm/franka_robotiq_data_v0.py:16-48]()

---

## Multi-Camera Data Collection
The `FrankaRobotiqData` environment is specifically configured for large-scale data collection (RoboSet). It defines a rich set of visual keys across multiple cameras and modalities (RGB and Depth) [robohive/envs/fm/__init__.py:73-94]().

### Camera Configuration
The environment supports a 4-camera setup with standard resolutions (e.g., 240x424) [robohive/envs/fm/__init__.py:71]():
*   `left_cam`: Side view [robohive/envs/fm/assets/franka_robotiq.xml:23]()
*   `right_cam`: Side view [robohive/envs/fm/assets/franka_robotiq.xml:24]()
*   `top_cam`: Overhead view [robohive/envs/fm/assets/franka_robotiq.xml:25]()
*   `Franka_wrist_cam`: Ego-centric view attached to the arm.

### Observation Pipeline
In the `FrankaRobotiqData` variant, `get_obs_dict` captures detailed kinematic data for both the arm and the end-effector separately, facilitating decoupled learning [robohive/envs/fm/franka_robotiq_data_v0.py:86-100]().

*   `qp_arm` / `qv_arm`: Arm joint states [robohive/envs/fm/franka_robotiq_data_v0.py:91-92]().
*   `qp_ee` / `qv_ee`: End-effector joint states [robohive/envs/fm/franka_robotiq_data_v0.py:94-95]().
*   `pos_ee` / `rot_ee`: Cartesian pose of the end-effector site [robohive/envs/fm/franka_robotiq_data_v0.py:97-98]().

Sources: [robohive/envs/fm/franka_robotiq_data_v0.py:69-100](), [robohive/envs/fm/__init__.py:73-94](), [robohive/envs/fm/assets/franka_robotiq.xml:21-47]()

---

## Environment Registration and Variants
Environments are registered in the `fm` suite with specific configurations for fixed or random targets.

### Registered Variants
| ID | Entry Point | Target |
| :--- | :--- | :--- |
| `rpFrankaDmanusPoseFixed-v0` | `FrankaEEPose` | Fixed Joint Vector [robohive/envs/fm/__init__.py:21-29]() |
| `rpFrankaDmanusPoseRandom-v0` | `FrankaEEPose` | Random Joint Vector [robohive/envs/fm/__init__.py:32-41]() |
| `rpFrankaRobotiqPoseFixed-v0` | `FrankaRobotiqPose` | Fixed Joint Vector [robohive/envs/fm/__init__.py:45-54]() |
| `rpFrankaRobotiqData-v0` | `FrankaRobotiqData` | N/A (Data Collection) [robohive/envs/fm/__init__.py:73-94]() |

### Dynamic Variant Creation
The `register_env_variant` utility [robohive/envs/env_variants.py:91]() is used throughout RoboHive to create new environment specs by overriding `kwargs` of base environments. This is frequently used in the FM suite to adjust `max_episode_steps` or observation keys without modifying the base class [robohive/envs/env_variants.py:106-126]().

Sources: [robohive/envs/fm/__init__.py:1-94](), [robohive/envs/env_variants.py:91-130]()

---

# Page: Logging, Data Collection, and Trajectory Tools

# Logging, Data Collection, and Trajectory Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/logger/examine_logs.py](robohive/logger/examine_logs.py)
- [robohive/logger/grouped_datasets.py](robohive/logger/grouped_datasets.py)
- [robohive/logger/roboset_logger.py](robohive/logger/roboset_logger.py)
- [robohive/tests/test_examine_env.py](robohive/tests/test_examine_env.py)
- [robohive/tests/test_logger.py](robohive/tests/test_logger.py)
- [robohive/tests/test_robot.py](robohive/tests/test_robot.py)
- [robohive/utils/dict_utils.py](robohive/utils/dict_utils.py)
- [robohive/utils/examine_env.py](robohive/utils/examine_env.py)
- [robohive/utils/paths_utils.py](robohive/utils/paths_utils.py)

</details>



RoboHive provides a comprehensive pipeline for logging environment interactions, managing large-scale datasets, and analyzing trajectory data. The system is built around a flexible "Trace" abstraction that supports both the standard **RoboHive** format and the structured **RoboSet** format for large-scale robotic manipulation datasets.

## Data Pipeline Overview

The logging pipeline bridges the gap between live environment interactions (simulation or hardware) and persistent storage. Data is collected during rollouts, organized into groups (episodes), and serialized into HDF5 or Pickle formats.

### Data Flow Diagram
This diagram illustrates how data moves from the environment through the `Trace` abstraction into various storage and visualization formats.

```mermaid
graph TD
    subgraph "Execution Space"
        ENV["env_base.MujocoEnv"] -- "step()/forward()" --> OBS["ObsVecDict / env_info"]
        POLICY["Policy (e.g., rand_policy)"] -- "get_action()" --> ACT["Actions"]
    end

    subgraph "Logging Space (robohive/logger/)"
        TRACE["Trace Class (grouped_datasets.py)"]
        ROBOSET["RoboSet_Trace (roboset_logger.py)"]
    end

    subgraph "Storage & Analysis"
        H5["HDF5 File (.h5)"]
        PKL["Pickle File (.pickle)"]
        PLOT["paths_utils.plot() (PDF)"]
        VID["Trace.render() (MP4)"]
    end

    OBS --> TRACE
    ACT --> TRACE
    TRACE -- "save()" --> H5
    TRACE -- "save()" --> PKL
    TRACE -- "path2dataset()" --> ROBOSET
    ROBOSET -- "save()" --> H5
    H5 -- "paths_utils.render()" --> VID
    H5 -- "examine_logs.py" --> PLOT
```
**Sources:** [robohive/logger/grouped_datasets.py:45-51](), [robohive/logger/roboset_logger.py:5-13](), [robohive/utils/examine_env.py:92-102]()

---

## Trace Logging System

The core of the logging infrastructure is the `Trace` class defined in `robohive/logger/grouped_datasets.py`. It organizes data into a hierarchical structure of `Groups` (typically representing a single trial or episode) and `Datasets` (representing specific data streams like observations, actions, or rewards).

- **Trace Types**: Supports `TraceType.ROBOHIVE` (standard) and `TraceType.ROBOSET` (structured for specific robot platforms) [robohive/logger/grouped_datasets.py:25-30]().
- **Data Handling**: Provides methods like `append_datum` and `append_datums` to collect step-by-step data [robohive/logger/grouped_datasets.py:80-92]().
- **Serialization**: Handles complex dictionary stacking and flattening before saving to disk to ensure efficient HDF5 storage [robohive/logger/grouped_datasets.py:133-142]().

For a deep dive into the logging architecture and the RoboSet schema, see **[Trace Logging System](#4.1)**.

---

## Rollout Examination and CLI Tools

RoboHive includes powerful Command Line Interfaces (CLI) to interact with logged data and live environments.

| Tool | Primary Script | Key Capabilities |
| :--- | :--- | :--- |
| **Examine Env** | `examine_env.py` | Rollout policies (random/scripted/learned), render offscreen/onscreen, and save traces [robohive/utils/examine_env.py:16-25](). |
| **Examine Logs** | `examine_logs.py` | Playback existing H5 logs, re-render frames, recover actions from observations, or record new kinesthetic demos [robohive/logger/examine_logs.py:1-16](). |
| **Path Utilities** | `paths_utils.py` | Generate 2D PDF plots of observations/actions and render video files from stored H5 datasets [robohive/utils/paths_utils.py:90-101](). |

### CLI to Code Entity Mapping
The following diagram maps CLI command options to the underlying code functions and utility modules.

```mermaid
graph LR
    subgraph "CLI Entry Points"
        EE["examine_env.py"]
        EL["examine_logs.py"]
    end

    subgraph "Utility Functions"
        EPN["env.examine_policy_new()"]
        PNP["paths_utils.plot()"]
        TLOAD["Trace.load()"]
        TREND["Trace.render()"]
    end

    EE -- "--save_paths" --> EPN
    EE -- "--plot_paths" --> PNP
    EL -- "--mode playback" --> TLOAD
    EL -- "--camera_name" --> TREND
    PNP -- "uses" --> PNP_PDF["Matplotlib Agg"]
```
**Sources:** [robohive/utils/examine_env.py:93-102](), [robohive/logger/examine_logs.py:77-78](), [robohive/utils/paths_utils.py:90-105]()

For details on CLI arguments and path plotting logic, see **[Rollout Examination and Path Utilities](#4.2)**.

---

## Reference Motion and Trajectory Management

For tasks involving imitation or tracking, RoboHive provides utilities to manage reference trajectories. This includes the `ReferenceMotion` class, which handles various types of motion (Fixed, Random, or Track) and provides motion extrapolation for temporal alignment [robohive/utils/reference_motion.py].

- **Motion Capture**: Integration with MoCap data (e.g., MyoDM NPZ files) for musculoskeletal tracking tasks.
- **Reference Inspection**: The `examine_reference` CLI allows developers to visualize reference motions independently of a policy.

For details on reference structures and MoCap playback, see **[Reference Motion and Motion Capture](#4.3)**.

---

## Utility Modules

The logging and data pipeline relies on several low-level utilities:
- **`dict_utils.py`**: Functions like `flatten_dict` and `dict_numpify` are used to prepare nested environment dictionaries for serialization [robohive/utils/dict_utils.py:4-53]().
- **`tensor_utils.py`**: Provides operations for stacking and splitting dictionary-based tensors.

**Sources:**
- `robohive/logger/grouped_datasets.py` [1-180]()
- `robohive/logger/examine_logs.py` [1-140]()
- `robohive/utils/examine_env.py` [1-124]()
- `robohive/utils/paths_utils.py` [1-101]()
- `robohive/utils/dict_utils.py` [1-86]()

---

# Page: Trace Logging System

# Trace Logging System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/logger/README.md](robohive/logger/README.md)
- [robohive/logger/examine_logs.py](robohive/logger/examine_logs.py)
- [robohive/logger/grouped_datasets.py](robohive/logger/grouped_datasets.py)
- [robohive/logger/roboset_logger.py](robohive/logger/roboset_logger.py)
- [robohive/tests/test_logger.py](robohive/tests/test_logger.py)

</details>



The **Trace Logging System** in RoboHive is a flexible, hierarchical data structure designed to facilitate the recording, organization, and serialization of multi-modal robot datasets. It supports time-aligned trajectories (rollouts) and is the backbone for both environment-specific logs (**RoboHive Schema**) and hardware-agnostic datasets (**RoboSet Schema**).

## 1. Trace Architecture and Structure

The core of the system is the `Trace` class, which manages data using a three-level hierarchy: **Name**, **Group**, and **Dataset** [robohive/logger/grouped_datasets.py:45-50]().

*   **Name**: The root identifier for the entire log session.
*   **Group**: Typically represents a single trial or rollout (e.g., "Rollout0", "Trial_1").
*   **Dataset**: Individual data streams within a group (e.g., "observations", "actions", "rgb_left").

### Data Hierarchy Mapping
The following diagram illustrates how the `Trace` class maps natural language concepts to its internal code structure.

**Trace Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Log Session"]
        B["Individual Trial/Rollout"]
        C["Sensor Stream / Action Vector"]
    end

    subgraph "Code Entity Space (Trace Class)"
        A1["Trace.name"]
        B1["Trace.trace (Dict Key: 'group_key')"]
        C1["Trace.trace[group_key] (Dict Key: 'dataset_key')"]
    end

    A --- A1
    B --- B1
    C --- C1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
```
Sources: [robohive/logger/grouped_datasets.py:45-50](), [robohive/logger/README.md:1-9]()

## 2. Core API and Data Flow

The `Trace` class provides methods to dynamically build datasets during execution.

### Data Appending
*   `create_group(name)`: Initializes a new group container [robohive/logger/grouped_datasets.py:54-55]().
*   `append_datum(group_key, dataset_key, dataset_val)`: Appends a single entry to a specific dataset. If the dataset doesn't exist, it initializes it as a list [robohive/logger/grouped_datasets.py:80-86]().
*   `append_datums(group_key, dataset_key_val)`: A helper to append a dictionary of multiple datasets (e.g., `obs`, `act`, `rwd`) to a group simultaneously [robohive/logger/grouped_datasets.py:90-92]().

### Verification and Consistency
Before saving, the system provides utilities to ensure data integrity:
*   `verify_type()`: Ensures that new data appended to a dataset matches the type of existing elements [robohive/logger/grouped_datasets.py:115-117]().
*   `verify_len()`: Validates that all datasets within a group have the same length, which is critical for time-aligned robot trajectories [robohive/logger/grouped_datasets.py:121-129]().

**Trace Data Flow**
```mermaid
sequenceDiagram
    participant E as Environment/Hardware
    participant T as Trace Instance
    participant S as Storage (HDF5/Pickle)

    E->>T: create_group("Trial_0")
    loop Every Timestep
        E->>T: append_datums("Trial_0", datum_dict)
    end
    Note over T: verify_len()
    T->>T: close() (Stacking/Flattening)
    T->>S: save("logs.h5")
```
Sources: [robohive/logger/grouped_datasets.py:80-92](), [robohive/logger/grouped_datasets.py:121-129](), [robohive/logger/README.md:113-142]()

## 3. Stacking and Flattening

Raw data in a `Trace` is stored as lists of objects. For efficient storage and analysis, these must be converted into numerical tensors.

*   **Stacking**: The `close()` method (often called automatically during `save()`) iterates through the trace and converts lists of NumPy arrays into a single stacked NumPy array (e.g., from `N` arrays of `(D,)` to one array of `(N, D)`) [robohive/logger/grouped_datasets.py:228-238]().
*   **Flattening**: If datasets contain nested dictionaries (common in `env_infos`), the `flatten()` method uses `robohive.utils.dict_utils.flatten_dict` to collapse them into a single-level dictionary with keys separated by `/` [robohive/logger/grouped_datasets.py:241-253]().

Sources: [robohive/logger/grouped_datasets.py:221-253](), [robohive/logger/grouped_datasets.py:133-142]()

## 4. Serialization and Formats

RoboHive supports two primary serialization backbones: **HDF5** and **Pickle**.

### Serialization Methods
*   `save(trace_name, ...)`: Serializes the trace. It defaults to HDF5 if the filename ends in `.h5`. It supports GZIP compression via `compression_opts` [robohive/logger/grouped_datasets.py:266-300]().
*   `load(trace_path, ...)`: Static method to reconstruct a trace or a dictionary of paths from a file [robohive/logger/grouped_datasets.py:313-345]().

### TraceType Enum
The `TraceType` enum distinguishes between the two major schemas used in the ecosystem [robohive/logger/grouped_datasets.py:25-30]():
1.  **ROBOHIVE (0)**: Environment-centric. Contains keys like `observations`, `actions`, `rewards`, and `env_infos` [robohive/logger/README.md:50-70]().
2.  **ROBOSET (1)**: Hardware-centric and agnostic of task definitions. Uses keys like `qp_arm` (joint positions), `ctrl_arm` (commands), and camera-specific keys like `rgb_left` [robohive/logger/README.md:73-108]().

Sources: [robohive/logger/grouped_datasets.py:25-42](), [robohive/logger/grouped_datasets.py:266-345](), [robohive/logger/README.md:48-108]()

## 5. RoboSet_Trace and Schema Mapping

The `RoboSet_Trace` class (subclass of `Trace`) provides specialized logic for converting standard RoboHive environment outputs into the hardware-agnostic RoboSet format [robohive/logger/roboset_logger.py:5-9]().

### path2dataset Mapping
The `path2dataset` method performs the schema transformation [robohive/logger/roboset_logger.py:13-61]():

| RoboHive Key (Source) | RoboSet Key (Destination) |
| :--- | :--- |
| `env_infos/obs_dict/time` | `data/time` |
| `actions[:, :7]` | `data/ctrl_arm` |
| `env_infos/obs_dict/qp_arm` | `data/qp_arm` |
| `rgb:left_cam` | `data/rgb_left` |
| `env_infos/obs_dict/pos_ee` + `rot_ee` | `derived/pose_ee` |

Sources: [robohive/logger/roboset_logger.py:13-61](), [robohive/logger/README.md:73-108]()

## 6. Log Examination Utilities

The `examine_logs.py` script serves as the primary CLI for interacting with saved traces. It supports several modes [robohive/logger/examine_logs.py:1-16]():

*   **Record**: Capture new data from an environment (e.g., kinesthetic demos) [robohive/logger/examine_logs.py:132-134]().
*   **Render**: Re-simulate the trajectory using `sim.forward()` to visualize saved states [robohive/logger/examine_logs.py:5]().
*   **Playback**: Re-execute the saved action sequence in open-loop using `sim.step(a)` [robohive/logger/examine_logs.py:6]().
*   **Recover**: Attempt to recover actions from observations [robohive/logger/examine_logs.py:7]().

**CLI Data Interaction**
```mermaid
graph LR
    H5[".h5 File"] -->|Load| EL["examine_logs.py"]
    EL -->|Mode: Playback| ENV["MujocoEnv"]
    EL -->|Mode: Render| REND["MJRenderer"]
    ENV -->|Step| OUT["New Trace/Video"]
```
Sources: [robohive/logger/examine_logs.py:27-46](), [robohive/logger/examine_logs.py:77-78](), [robohive/tests/test_logger.py:18-40]()

---

# Page: Rollout Examination and Path Utilities

# Rollout Examination and Path Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/logger/README.md](robohive/logger/README.md)
- [robohive/logger/examine_logs.py](robohive/logger/examine_logs.py)
- [robohive/logger/grouped_datasets.py](robohive/logger/grouped_datasets.py)
- [robohive/logger/roboset_logger.py](robohive/logger/roboset_logger.py)
- [robohive/tests/test_examine_env.py](robohive/tests/test_examine_env.py)
- [robohive/tests/test_logger.py](robohive/tests/test_logger.py)
- [robohive/tests/test_robot.py](robohive/tests/test_robot.py)
- [robohive/utils/dict_utils.py](robohive/utils/dict_utils.py)
- [robohive/utils/examine_env.py](robohive/utils/examine_env.py)
- [robohive/utils/paths_utils.py](robohive/utils/paths_utils.py)

</details>



This section covers the tools and utilities provided by RoboHive for examining environment behaviors, analyzing rollout logs, and processing trajectory data. These utilities bridge the gap between raw simulation data and actionable technical insights through visualization, plotting, and schema-agnostic data management.

## 1. Environment Examination CLI (`examine_env.py`)

The `examine_env.py` script is the primary entry point for visualizing environment behaviors and testing policies. It supports rolling out either scripted policies or learned policies across multiple episodes with various rendering configurations [robohive/utils/examine_env.py:16-25]().

### Key Functionalities
- **Policy Loading**: Can load a random policy, a scripted policy class via module path, or a serialized pickle policy [robohive/utils/examine_env.py:69-87]().
- **Render Modes**: Supports `onscreen` (interactive viewer), `offscreen` (video generation), and `none` (headless rollout) [robohive/utils/examine_env.py:51]().
- **Data Export**: Resulting trajectories can be saved as HDF5 traces or visualized via 2D plots [robohive/utils/examine_env.py:108-118]().

### Random Policy Implementation
The script defines a `rand_policy` class that samples actions directly from the environment's action space, ensuring explicit seeding for reproducibility [robohive/utils/examine_env.py:28-36]().

**Policy Rollout Logic Flow**
```mermaid
graph TD
    "Start" --> "gym.make(env_name)"["gym.make(env_name)"]
    "gym.make(env_name)" --> "LoadPolicy"{"Policy Path?"}
    "LoadPolicy" -- "None" --> "rand_policy"["rand_policy(env, seed)"]
    "LoadPolicy" -- "String" --> "load_class_from_str"["load_class_from_str()"]
    "LoadPolicy" -- "File" --> "pickle.load"["pickle.load(policy_path)"]
    "rand_policy" --> "env.examine_policy_new"["env.examine_policy_new()"]
    "load_class_from_str" --> "env.examine_policy_new"
    "pickle.load" --> "env.examine_policy_new"
    "env.examine_policy_new" --> "env.evaluate_success"["env.evaluate_success(paths)"]
    "env.evaluate_success" --> "SaveData"{"Save/Plot?"}
    "SaveData" -- "True" --> "paths.save"["paths.save() / plotnsave_paths()"]
```
Sources: [robohive/utils/examine_env.py:60-124](), [robohive/tests/test_examine_env.py:43-80]()

## 2. Log Examination CLI (`examine_logs.py`)

While `examine_env.py` focuses on policy behavior, `examine_logs.py` is designed for post-hoc analysis of recorded trajectories (rollouts) [robohive/logger/examine_logs.py:1-16]().

### Operational Modes
| Mode | Description | Code Reference |
| :--- | :--- | :--- |
| **Record** | Records execution, useful for hardware kinesthetic demos. | [robohive/logger/examine_logs.py:4]() |
| **Render** | Re-renders the execution using `sim.forward` (state-based). | [robohive/logger/examine_logs.py:5]() |
| **Playback** | Plays back actions in open-loop via `sim.step(a)`. | [robohive/logger/examine_logs.py:6]() |
| **Recover** | Plays back actions recovered from recorded observations. | [robohive/logger/examine_logs.py:7]() |

### Data Format Support
The tool supports two primary schemas:
1.  **RoboHive**: Environment-specific keys (observations, rewards, env_infos) [robohive/logger/README.md:50-71]().
2.  **RoboSet**: Environment-agnostic hardware-focused keys (ctrl_arm, qp_arm, rgb_left, etc.) [robohive/logger/README.md:73-108]().

Sources: [robohive/logger/examine_logs.py:27-46](), [robohive/logger/README.md:1-48]()

## 3. Path Utilities (`paths_utils.py`)

The `paths_utils.py` module provides the underlying implementation for visualizing and converting trajectory data.

### Core Utilities
- **`plot()`**: Generates multi-panel PDF plots detailing observations, normalized actions, and reward components across time [robohive/utils/paths_utils.py:90-189]().
- **`plot_horizon()`**: Analyzes the timestep profile and duration of rollouts, comparing observed `dt` against the ideal simulation `dt` [robohive/utils/paths_utils.py:22-88]().
- **`render()`**: Extracts frames from a rollout and encodes them into `mp4` or saves them as `rgb` sequences [robohive/utils/paths_utils.py:192-200]().

**Trajectory Analysis Components**
```mermaid
classDiagram
    class PathUtilities {
        +plot(paths, env)
        +plot_horizon(paths, env)
        +render(rollout_path, format)
    }
    class Trace {
        +save(trace_name)
        +load(trace_path)
        +render(output_dir)
    }
    PathUtilities ..> Trace : processes
```
Sources: [robohive/utils/paths_utils.py:1-200](), [robohive/logger/grouped_datasets.py:45-146]()

## 4. Dictionary and Data Processing (`dict_utils.py`)

RoboHive relies on `dict_utils` to sanitize and transform complex nested dictionaries (like `ObsVecDict`) into formats suitable for logging and numerical processing.

### Key Functions
- **`dict_numpify()`**: Recursively converts dictionary values to NumPy arrays with specified precision (`u_res`, `i_res`, `f_res`). It handles scalars, lists, tuples, and nested dicts [robohive/utils/dict_utils.py:4-53]().
- **`flatten_dict()`**: Flattens a nested dictionary into a single level, joining keys with a delimiter (default `/`). For example, `{'a': {'b': 1}}` becomes `{'a/b': 1}` [robohive/utils/dict_utils.py:71-86]().
- **`print_dtype()`**: Debugging utility to print the hierarchy and data types of a nested dictionary [robohive/utils/dict_utils.py:56-69]().

Sources: [robohive/utils/dict_utils.py:1-134]()

## 5. H5 Schema Mappings

RoboHive uses a `Trace` abstraction to manage grouped datasets. The `RoboSet_Trace` class specifically handles the conversion between the internal environment-specific format and the standardized RoboSet format.

### Conversion Logic (`path2dataset`)
The `RoboSet_Trace.path2dataset` function maps RoboHive keys to RoboSet keys:
- `actions` $\rightarrow$ `data/ctrl_arm` (first 7 dims) and `data/ctrl_ee` [robohive/logger/roboset_logger.py:25-27]().
- `env_infos/obs_dict/qp_arm` $\rightarrow$ `data/qp_arm` [robohive/logger/roboset_logger.py:30-34]().
- Camera keys containing `rgb:` or `d:` are mapped to `data/rgb_<cam>` or `data/d_<cam>` [robohive/logger/roboset_logger.py:36-42]().
- Derived pose is calculated by stacking `pos_ee` and `rot_ee` into `derived/pose_ee` [robohive/logger/roboset_logger.py:48-52]().

**Data Flow: RoboHive to RoboSet**
```mermaid
graph LR
    subgraph "RoboHive_Format"
        A["actions"]
        B["env_infos/obs_dict/qp_arm"]
        C["env_infos/visual_dict/rgb:left"]
    end
    subgraph "RoboSet_Mapping"
        direction TB
        M1["path2dataset()"]
    end
    subgraph "RoboSet_Format"
        D["data/ctrl_arm"]
        E["data/qp_arm"]
        F["data/rgb_left"]
    end
    A --> M1 --> D
    B --> M1 --> E
    C --> M1 --> F
```
Sources: [robohive/logger/roboset_logger.py:13-61](), [robohive/logger/README.md:48-108]()

---

# Page: Reference Motion and Motion Capture

# Reference Motion and Motion Capture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/myo/assets/myo_relief.npy](robohive/envs/myo/assets/myo_relief.npy)
- [robohive/envs/myo/myochallenge/chasetag_v0.py](robohive/envs/myo/myochallenge/chasetag_v0.py)
- [robohive/envs/myo/myodm/__init__.py](robohive/envs/myo/myodm/__init__.py)
- [robohive/envs/myo/myomimic/__init__.py](robohive/envs/myo/myomimic/__init__.py)
- [robohive/envs/tcdm/playback_mocap.py](robohive/envs/tcdm/playback_mocap.py)
- [robohive/logger/examine_reference.py](robohive/logger/examine_reference.py)
- [robohive/logger/reference_motion.py](robohive/logger/reference_motion.py)
- [robohive/tests/test_myo.py](robohive/tests/test_myo.py)

</details>



RoboHive provides a comprehensive system for handling reference motions, enabling environments to track pre-recorded or synthesized trajectories. This system is central to the **MyoDM** (Dexterous Manipulation) and **MyoMimic** suites, where agents are tasked with imitating complex human-like movements or object trajectories.

## ReferenceMotion System

The `ReferenceMotion` class is the primary interface for loading and managing trajectory data. It categorizes motions into three types based on the dimensions of the input data.

### Reference Types
The system identifies the reference type by inspecting the shape of the robot and object trajectories:
*   **FIXED**: Single frame ($N=1$). Used for static targets.
*   **RANDOM**: Two frames ($N=2$). Used to define a randomization range (index 0 for low limit, index 1 for high limit).
*   **TRACK**: Multiple frames ($N>2$). Used for time-varying trajectory tracking.

### Data Structure: ReferenceStruct
Reference data is organized into a `ReferenceStruct` (a `namedtuple`), which ensures consistent access across different environments and utilities.

| Field | Type | Description |
| :--- | :--- | :--- |
| `time` | `float(N)` | Timestamps for each frame. |
| `robot` | `shape(N, n_robot_jnt)` | Joint trajectory for the robot. |
| `robot_vel` | `shape(N, n_robot_jnt)` | Optional velocity targets for robot joints. |
| `object` | `shape(M, n_objects_jnt)` | Trajectory for manipulated objects. |
| `robot_init` | `shape(n_robot_jnt)` | Initial pose for the robot. |
| `object_init` | `shape(n_object_jnt)` | Initial state for the object. |

### Implementation Details
The class supports `motion_extrapolation`. When enabled, if the simulation time exceeds the reference duration, the system applies a zero-order hold (ZOH) on the final frame [robohive/logger/reference_motion.py:34-44](). It also includes a `find_timeslot_in_reference` method that uses an `index_cache` to efficiently locate the correct trajectory interval for a given simulation timestamp [robohive/logger/reference_motion.py:147-160]().

**Sources:** [robohive/logger/reference_motion.py:12-28](), [robohive/logger/reference_motion.py:32-72](), [robohive/logger/reference_motion.py:136-144]()

---

## MyoDM and MyoMimic Data Files

The **MyoDM** (Dexterous Manipulation) suite uses `.npz` files to store object and robot trajectories. These tasks are defined using a `task_spec` namedtuple that maps environment names to specific motion files.

### MyoDM Task Specification
The `task_spec` includes:
1.  `name`: The registered Gym environment name (e.g., `MyoHandAirplaneFly-v0`).
2.  `robot`: The robot model (e.g., `MyoHand`).
3.  `object`: The object being manipulated (e.g., `airplane`).
4.  `motion`: The filename of the `.npz` trajectory [robohive/envs/myo/myodm/__init__.py:10-15]().

### MyoMimic (MyoMotion)
The MyoMimic suite focuses on whole-body imitation (e.g., `MyoLegs`). It utilizes an external repository (`myomotion`) fetched during runtime to provide high-fidelity Inverse Kinematics (IK) trajectories derived from human subjects [robohive/envs/myo/myomimic/__init__.py:9-12]().

### Natural Language to Code Entity Mapping: Motion Loading
This diagram shows how a task name in natural language is resolved to a specific data file and loaded into the `ReferenceMotion` entity.

```mermaid
graph TD
    subgraph "Natural Language Space"
        TaskName["'MyoHandBananaPass-v0'"]
    end

    subgraph "Code Entity Space"
        TS["task_spec (namedtuple)"]
        RM["ReferenceMotion (class)"]
        NPZ[".npz Data File"]
        RS["ReferenceStruct (namedtuple)"]
    end

    TaskName -->|Lookup| TS
    TS -->|Path: 'MyoHand_banana_pass1.npz'| NPZ
    NPZ -->|load()| RM
    RM -->|Internal Storage| RS
```
**Sources:** [robohive/envs/myo/myodm/__init__.py:19-28](), [robohive/envs/myo/myomimic/__init__.py:15-20](), [robohive/logger/reference_motion.py:109-144]()

---

## Reference Utilities and CLI

RoboHive provides tools to visualize and debug these reference motions without running a full policy.

### examine_reference CLI
The `examine_reference.py` script allows users to render the embedded trajectories of an environment. It bypasses policy actions by calling `env.playback()`, which directly steps the environment through its reference frames [robohive/logger/examine_reference.py:36-42]().

**Usage:**
```bash
python robohive/logger/examine_reference.py --env_name MyoHandBananaPass-v0 --num_playback 1 --render onscreen
```

### TCDM playback_mocap
The `playback_mocap.py` utility is used for replaying human motion capture data on musculoskeletal models. It utilizes a `MoCapController` and a `MoCapTask` to map human trajectories to the MuJoCo simulation, often involving substep integration for smooth playback [robohive/envs/tcdm/playback_mocap.py:45-58]().

### System Flow: Reference Playback
The following diagram illustrates the data flow from a reference file through the environment's playback mechanism.

```mermaid
graph LR
    subgraph "Data Source"
        NPZ["NPZ/PKL File"]
    end

    subgraph "RoboHive Core"
        RM["ReferenceMotion"]
        ENV["Environment (e.g. MyoHand)"]
    end

    subgraph "CLI / Utility"
        EX["examine_reference.py"]
        PLAY["env.playback()"]
    end

    NPZ --> RM
    RM --> ENV
    EX --> PLAY
    PLAY -->|Advance Reference| ENV
    ENV -->|mj_render()| Screen["Onscreen Viewer"]
```
**Sources:** [robohive/logger/examine_reference.py:12-17](), [robohive/logger/examine_reference.py:33-42](), [robohive/envs/tcdm/playback_mocap.py:77-93]()

---

## Technical Summary Table

| Feature | Implementation | Key Function/Class |
| :--- | :--- | :--- |
| **Motion Loading** | `ReferenceMotion` | `load(reference_data)` [robohive/logger/reference_motion.py:109]() |
| **Interpolation** | Linear interpolation between frames | `find_timeslot_in_reference()` [robohive/logger/reference_motion.py:147]() |
| **Playback** | Direct state injection | `env.playback()` [robohive/logger/examine_reference.py:37]() |
| **Opponent AI** | Stochastic behavior modes | `ChallengeOpponent` [robohive/envs/myo/myochallenge/chasetag_v0.py:34]() |
| **External Data** | Git-based asset fetching | `fetch_git()` [robohive/envs/myo/myomimic/__init__.py:9]() |

**Sources:** [robohive/logger/reference_motion.py:1-210](), [robohive/logger/examine_reference.py:1-47](), [robohive/envs/myo/myochallenge/chasetag_v0.py:34-65]()

---

# Page: Utilities and Developer Tools

# Utilities and Developer Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/utils/examine_sim.py](robohive/utils/examine_sim.py)
- [robohive/utils/quat_math.py](robohive/utils/quat_math.py)

</details>



RoboHive provides a comprehensive suite of utility modules and developer-facing tools designed to simplify robot simulation, environment inspection, and mathematical modeling. These tools range from low-level kinematics solvers to high-level interactive visualization scripts.

This page serves as a high-level entry point for the utility ecosystem. For detailed technical specifications, refer to the child pages linked in each section.

## System Overview

The following diagram illustrates how the developer tools bridge the gap between high-level user commands and the underlying code entities.

### Developer Tooling Architecture
```mermaid
graph TD
    subgraph "Natural Language Space"
        "Visualize Model"
        "Calculate IK"
        "Rotate Vector"
        "Record Rollout"
    end

    subgraph "Code Entity Space"
        "examine_sim.py"["examine_sim.py"]
        "quat_math.py"["quat_math.py"]
        "inverse_kinematics"["inverse_kinematics.py"]
        "examine_env.py"["examine_env.py"]
    end

    "Visualize Model" --> "examine_sim.py"
    "Calculate IK" --> "inverse_kinematics"
    "Rotate Vector" --> "quat_math.py"
    "Record Rollout" --> "examine_env.py"

    "examine_sim.py" --> "MjModel"["mujoco.MjModel"]
    "examine_sim.py" --> "MjData"["mujoco.MjData"]
    "quat_math.py" --> "euler2quat"["euler2quat()"]
    "quat_math.py" --> "mat2quat"["mat2quat()"]
```
**Sources:** [robohive/utils/examine_sim.py:11-25](), [robohive/utils/quat_math.py:71-144]()

---

## Math and Kinematics Utilities
The mathematical backbone of RoboHive resides in `quat_math.py` and associated kinematics modules. These utilities handle coordinate transformations, orientation representations, and trajectory generation.

*   **Quaternion Operations:** Robust implementations for converting between Euler angles, rotation matrices, and quaternions (e.g., `euler2quat` [robohive/utils/quat_math.py:71](), `mat2quat` [robohive/utils/quat_math.py:110]()).
*   **Kinematics:** Tools for computing velocities from quaternion differences (`quatDiff2Vel` [robohive/utils/quat_math.py:37]()) and inverse kinematics solvers to find joint positions (`qpos`) from site poses.
*   **Trajectory Generation:** Support for minimum-jerk trajectories and tensor-based operations for batch processing.

For details, see [Math and Kinematics Utilities (#5.1)].

**Sources:** [robohive/utils/quat_math.py:1-175]()

---

## Environment Inspection and Simulation Utilities
RoboHive includes several CLI tools to inspect models and verify environment behavior without writing custom scripts.

*   **`examine_sim.py`**: A standalone MuJoCo model viewer. It allows developers to load an XML model and either render forward kinematics by providing `qpos` or simulate dynamics by providing `ctrl` [robohive/utils/examine_sim.py:2-9](). It utilizes the native `mujoco.viewer` for interactive visualization [robohive/utils/examine_sim.py:25]().
*   **`examine_env.py`**: A powerful utility for rolling out policies in registered environments, checking observation spaces, and recording videos.
*   **XML Utilities**: Helpers for runtime MJCF manipulation, such as `reassign_parent` and parsing XML with comments preserved.

For details, see [Environment Inspection and Simulation Utilities (#5.2)].

**Sources:** [robohive/utils/examine_sim.py:1-37]()

---

## Tutorials and Interactive Examples
To facilitate rapid onboarding, RoboHive provides interactive notebooks and teleoperation scripts.

*   **Jupyter Tutorials:** Step-by-step guides covering environment registration, interaction loops, and the difference between proprioceptive and exteroceptive observations.
*   **Teleoperation:** Scripts for end-effector control (`ee_teleop`) using keyboard inputs or VR hardware like the Oculus Quest.
*   **Camera Rendering:** Utilities for debugging multi-camera setups and rendering specific views (`render_cams`).

For details, see [Tutorials and Interactive Examples (#5.3)].

---

## Utility Integration Flow
The following diagram demonstrates how utilities interact with the MuJoCo simulation lifecycle.

### Simulation and Utility Interaction
```mermaid
sequenceDiagram
    participant D as Developer (CLI)
    participant ES as examine_sim.py
    participant QM as quat_math.py
    participant MJ as MuJoCo Engine

    D->>ES: Provide XML + qpos/ctrl
    ES->>MJ: MjModel.from_xml_path()
    ES->>MJ: mj_forward() / mj_step()
    Note over ES, QM: Transformations
    ES->>QM: euler2quat(initial_pose)
    QM-->>ES: quat
    ES->>MJ: data.qpos[:] = quat
    MJ-->>ES: Rendered Frame
    ES->>D: Visual Feedback (Viewer)
```
**Sources:** [robohive/utils/examine_sim.py:21-35](), [robohive/utils/quat_math.py:71-87]()

---

# Page: Math and Kinematics Utilities

# Math and Kinematics Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/sandbox/dmanus_pickplace_script.py](robohive/sandbox/dmanus_pickplace_script.py)
- [robohive/tutorials/ik_minjerk_trajectory.py](robohive/tutorials/ik_minjerk_trajectory.py)
- [robohive/utils/quat_math.py](robohive/utils/quat_math.py)

</details>



RoboHive provides a robust suite of mathematical and kinematics utilities designed to handle the complexities of 3D spatial transformations, robot control, and trajectory generation within MuJoCo-based environments. These utilities bridge the gap between high-level task specifications (like Cartesian targets) and low-level robot states (joint positions and velocities).

## Quaternion and Rotation Math

The `quat_math.py` module is the primary engine for 3D rotations, supporting conversions between Quaternions, Euler angles, and Rotation Matrices. It uses a `[w, x, y, z]` convention for quaternions [robohive/utils/quat_math.py:157-158]().

### Key Operations
*   **Transformations**: Functions like `euler2quat` [robohive/utils/quat_math.py:71](), `mat2quat` [robohive/utils/quat_math.py:110](), and `quat2mat` [robohive/utils/quat_math.py:152]() allow for seamless conversion between rotation representations.
*   **Differential Kinematics**: The module provides `quatDiff2Vel` [robohive/utils/quat_math.py:37](), which calculates the angular velocity required to move between two orientations over a given time step `dt`.
*   **Arithmetic**: Support for quaternion multiplication (`mulQuat`) [robohive/utils/quat_math.py:14]() and negation (`negQuat`) [robohive/utils/quat_math.py:22]().

### Rotation Data Flow
The following diagram illustrates how rotation data is converted across different formats within the utility.

**Rotation Conversion Flow**
```mermaid
graph LR
    subgraph "Euler Space"
        E["Euler Angles [3]"]
    end

    subgraph "Matrix Space"
        M["Rotation Matrix [3x3]"]
    end

    subgraph "Quaternion Space"
        Q["Quaternion [4] (w,x,y,z)"]
    end

    E -- "euler2mat" --> M
    M -- "mat2euler" --> E
    E -- "euler2quat" --> Q
    Q -- "quat2euler" --> E
    M -- "mat2quat" --> Q
    Q -- "quat2mat" --> M
    
    Q -- "quat2Vel" --> V["Angular Velocity"]
```
**Sources:** [robohive/utils/quat_math.py:14-175]()

---

## Inverse Kinematics (IK)

RoboHive implements a numerical Inverse Kinematics solver primarily through `qpos_from_site_pose` [robohive/utils/inverse_kinematics.py:15](). This function calculates the joint positions (`qpos`) required to reach a target Cartesian position and orientation for a specific MuJoCo `site`.

### IK Implementation Details
*   **Solver**: It typically utilizes the underlying physics engine (`SimScene`) to compute Jacobians and iteratively minimize the error between the current site pose and the target pose.
*   **IKResult**: The solver returns an `IKResult` object [robohive/utils/inverse_kinematics.py:15](), which encapsulates:
    *   `success`: Boolean indicating if the solver converged.
    *   `qpos`: The resulting joint configuration.
    *   `err_norm`: The final Cartesian/Angular error.
    *   `steps`: Number of iterations taken.

### IK Logic in Code Entities
The following diagram bridges the natural language request "Move end-effector to target" to the code entities involved in the IK process.

**IK Process Mapping**
```mermaid
graph TD
    subgraph "Input Space"
        TP["target_pos [3]"]
        TQ["target_quat [4]"]
        SN["site_name (e.g., 'end_effector')"]
    end

    subgraph "Core Utility"
        IKF["qpos_from_site_pose()"]
    end

    subgraph "Simulation Interface"
        SS["SimScene / physics"]
        MJ["MuJoCo Model/Data"]
    end

    TP & TQ & SN --> IKF
    IKF <--> SS
    SS <--> MJ
    IKF --> IKR["IKResult Class"]
    IKR --> QP["qpos [N]"]
```
**Sources:** [robohive/utils/inverse_kinematics.py:15](), [robohive/tutorials/ik_minjerk_trajectory.py:57-64]()

---

## Trajectory Generation: Min-Jerk

For smooth robot motion, RoboHive provides `min_jerk.py` utilities to generate trajectories that minimize the derivative of acceleration (jerk). This is commonly used to interpolate between the current robot state and an IK-calculated goal.

### Key Function: `generate_joint_space_min_jerk`
This function [robohive/utils/min_jerk.py:16]() (referenced in [robohive/tutorials/ik_minjerk_trajectory.py:67]()) takes:
1.  `start`: Initial joint positions.
2.  `goal`: Target joint positions (often from `IKResult.qpos`).
3.  `time_to_go`: Duration of the motion.
4.  `dt`: Time step of the simulation.

It returns a list of waypoints, where each waypoint is a dictionary containing `position`, `velocity`, and `acceleration` [robohive/tutorials/ik_minjerk_trajectory.py:71]().

**Sources:** [robohive/utils/min_jerk.py:1-16](), [robohive/tutorials/ik_minjerk_trajectory.py:67-71]()

---

## Tensor and Vector Utilities

RoboHive includes helper modules to manage multi-dimensional data and standard vector operations.

### Tensor Utils
The `tensor_utils` module provides functional tools for manipulating dictionaries of NumPy arrays, which is the standard format for RoboHive observations and trajectories.
*   **`stack_tensor_dict_list`**: Takes a list of dictionaries (where each dict contains arrays) and stacks them into a single dictionary of higher-dimensional arrays [robohive/sandbox/dmanus_pickplace_script.py:139](). This is essential for converting a sequence of waypoints into a single trajectory block for logging or batch processing.

### Vector Math
The `vector_math.py` and `quat_math.py` files contain standard linear algebra helpers:
*   **`rotVecMat`**: Multiplies a 3D vector by a rotation matrix [robohive/utils/quat_math.py:188]().
*   **`rotVecMatT`**: Multiplies a 3D vector by the transpose of a rotation matrix [robohive/utils/quat_math.py:180]().

---

## Integration Example: Pick and Place
The integration of these utilities is best demonstrated in script-based control sequences, such as the `dmanus_pickplace_script.py`.

| Step | Utility Used | Purpose |
| :--- | :--- | :--- |
| 1. Define Target | `euler2quat` | Convert desired Euler orientation to Quaternions [robohive/sandbox/dmanus_pickplace_script.py:99]() |
| 2. Solve IK | `qpos_from_site_pose` | Find joint angles for the reach target [robohive/sandbox/dmanus_pickplace_script.py:111]() |
| 3. Plan Path | `generate_joint_space_min_jerk` | Create smooth transition from current pose to IK goal [robohive/sandbox/dmanus_pickplace_script.py:128]() |
| 4. Process Data | `tensor_utils.stack_tensor_dict_list` | Format waypoints into a trajectory dictionary for storage [robohive/sandbox/dmanus_pickplace_script.py:139]() |

**Sources:** [robohive/sandbox/dmanus_pickplace_script.py:91-148]()

---

# Page: Environment Inspection and Simulation Utilities

# Environment Inspection and Simulation Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/env_variants.py](robohive/envs/env_variants.py)
- [robohive/envs/fm/__init__.py](robohive/envs/fm/__init__.py)
- [robohive/envs/fm/franka_robotiq_data_v0.py](robohive/envs/fm/franka_robotiq_data_v0.py)
- [robohive/utils/curriculum_utils.py](robohive/utils/curriculum_utils.py)
- [robohive/utils/examine_sim.py](robohive/utils/examine_sim.py)

</details>



This section covers the suite of developer tools and utilities used for inspecting MuJoCo models, performing policy rollouts, manipulating XML structures at runtime, and managing environment curricula.

## Standalone Simulation Inspection

The `examine_sim.py` utility provides a standalone viewer for MuJoCo models without requiring a full Gymnasium environment registration. It is primarily used for verifying kinematics and dynamics of new MJCF assets.

### Implementation and Logic
The script utilizes the native `mujoco.viewer` to launch an interactive window. It supports two primary modes of operation based on the input arguments:
1.  **Kinematics Mode**: If `--qpos` is provided, the script sets the joint positions and calls `mj_forward` to compute forward kinematics [robohive/utils/examine_sim.py:28-31]().
2.  **Dynamics Mode**: If `--ctrl` is provided, the script applies the control signals to the actuators and calls `mj_step` to advance the simulation [robohive/utils/examine_sim.py:32-34]().

### Usage Example
```bash
# Inspect forward kinematics
python utils/examine_sim.py --sim_path assets/franka.xml --qpos "0, -1, 0, -2, 0, 1, 0"

# Inspect dynamics under constant control
python utils/examine_sim.py --sim_path assets/franka.xml --ctrl "0.1, 0.1, 0.1, 0.1, 0.1, 0.1, 0.1"
```

**Entity Mapping: Simulation Inspection**
```mermaid
graph TD
    subgraph "CLI Space"
        CLI["examine_sim.py"]
    end

    subgraph "MuJoCo Core Entities"
        M["MjModel"]
        D["MjData"]
        V["viewer.launch"]
    end

    CLI -->|"--sim_path"| M
    CLI -->|"--qpos / --ctrl"| D
    M & D --> V
    D -->|mj_forward| M
    D -->|mj_step| M
```
Sources: [robohive/utils/examine_sim.py:11-35]()

---

## Runtime XML Utilities

RoboHive provides utilities to manipulate MJCF (XML) files programmatically. This is essential for modular robot configurations, such as attaching different end-effectors to a robot arm at runtime without maintaining dozens of static XML files.

### Key Functions
*   **`reassign_parent`**: This function performs "XML surgery" by moving a sub-tree (donor) to a new attachment point (receiver) within the XML string [robohive/utils/xml_utils.py](). This is heavily used in the Functional Manipulation (FM) suite to attach DManus or Robotiq grippers to a Franka arm [robohive/envs/fm/franka_robotiq_data_v0.py:31-31]().

### Data Flow in Environment Initialization
When an environment like `FrankaRobotiqData` is initialized, it follows this flow:
1.  Load the raw robot XML [robohive/envs/fm/franka_robotiq_data_v0.py:29-30]().
2.  Call `reassign_parent` to attach the end-effector to the arm's terminal link [robohive/envs/fm/franka_robotiq_data_v0.py:31-31]().
3.  Save the processed XML to a temporary file [robohive/envs/fm/franka_robotiq_data_v0.py:32-34]().
4.  Initialize the `MujocoEnv` using the temporary file [robohive/envs/fm/franka_robotiq_data_v0.py:61-61]().
5.  Cleanup the temporary file [robohive/envs/fm/franka_robotiq_data_v0.py:62-64]().

**Entity Mapping: XML Surgery**
```mermaid
graph LR
    subgraph "Natural Language: End-Effector Attachment"
        A["Robot Arm XML"]
        B["Gripper XML"]
        C["Combined Model"]
    end

    subgraph "Code Entity Space"
        S["SimScene.get_sim"]
        RP["reassign_parent"]
        ME["MujocoEnv.__init__"]
    end

    A --> S
    S -->|raw_xml| RP
    B -->|donor_node| RP
    RP -->|processed_xml| ME
```
Sources: [robohive/envs/fm/franka_robotiq_data_v0.py:28-64]()

---

## Environment Variants and Registration

The `env_variants.py` module allows for the creation of new environment IDs by overriding parameters of existing registered environments. This is critical for hyper-parameter sweeps and curriculum learning.

### `register_env_variant`
This function clones an existing environment's specification and applies updates to its `kwargs` [robohive/envs/env_variants.py:91-130]().
*   **Update Logic**: It flattens the dictionary to support dot-notation updates (e.g., `obs_keys_wt.robot_jnt`) [robohive/envs/env_variants.py:80-86]().
*   **Override**: If `override_keys` is provided, the original key in the base environment is completely removed before the new values are applied, rather than merged [robohive/envs/env_variants.py:77-79]().

Sources: [robohive/envs/env_variants.py:69-130]()

---

## Curriculum Utilities

The `curriculum` class manages the progression of task difficulty based on agent performance. It uses an exponential moving average (EMA) to track progress and triggers updates when success thresholds are met.

### Implementation Details
*   **Progress Tracking**: Uses a filter coefficient (`_filter_coef`) to smooth the `current_success` signal into a `_progress` measure [robohive/utils/curriculum_utils.py:26-28]().
*   **Gating**: The curriculum value (`_value`) only increments if both the immediate success and the smoothed progress exceed the `_threshold` [robohive/utils/curriculum_utils.py:32-34]().
*   **Status Mapping**: The `status()` method maps the internal `[0, 1]` value to the range defined by `_start` and `_end` [robohive/utils/curriculum_utils.py:37-38]().

| Parameter | Description |
| :--- | :--- |
| `threshold` | Success rate required to advance (e.g., 90.0) |
| `rate` | Increment size for each successful update |
| `filter_coef` | Weight for the EMA (higher = slower progress tracking) |

Sources: [robohive/utils/curriculum_utils.py:2-38]()

---

## Simulation Backend Configuration

RoboHive supports multiple MuJoCo backends through the `SimBackend` environment variable. This allows the framework to switch between different simulation engines (e.g., `mujoco-py` vs. the new `mujoco` bindings) without changing the environment code.

The backend selection influences:
1.  **SimScene**: Which implementation of the scene manager is instantiated (`MjPySimScene` vs `DMSimScene`).
2.  **Renderer**: Which rendering pipeline is used for offscreen and onscreen visualization.

Sources: [robohive/physics/sim_scene.py](), [robohive/envs/env_base.py]()

---

# Page: Tutorials and Interactive Examples

# Tutorials and Interactive Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/tests/test_examine_robot.py](robohive/tests/test_examine_robot.py)
- [robohive/tests/test_tcdm.py](robohive/tests/test_tcdm.py)
- [robohive/tutorials/1_env_registration_and_customization.ipynb](robohive/tutorials/1_env_registration_and_customization.ipynb)
- [robohive/tutorials/3_get_obs_proprio_extero.ipynb](robohive/tutorials/3_get_obs_proprio_extero.ipynb)
- [robohive/tutorials/ee_teleop.py](robohive/tutorials/ee_teleop.py)
- [robohive/tutorials/ee_teleop_oculus.py](robohive/tutorials/ee_teleop_oculus.py)
- [robohive/tutorials/examine_robot.py](robohive/tutorials/examine_robot.py)

</details>



RoboHive provides a suite of interactive tutorials and scripts designed to familiarize users with environment registration, observation pipelines, robot hardware abstraction, and teleoperation. These tools bridge the gap between high-level task definitions and low-level simulation or hardware control.

## Jupyter Notebook Tutorials

The Jupyter notebooks located in `robohive/tutorials/` provide a step-by-step introduction to the core functionality of the framework.

### 1. Environment Registration and Customization
This tutorial demonstrates how to use the Gym registration API to define RoboHive environments. It highlights three primary ways to configure environments:
*   **Registration `kwargs`**: Passing parameters like `model_path`, `robot_site_name`, and `target_xyz_range` during the initial `register()` call [robohive/tutorials/1_env_registration_and_customization.ipynb:83-109]().
*   **Environment Variants**: Using `register_env_variant` to create new environment IDs from existing ones by merging or overriding `kwargs` [robohive/tutorials/1_env_registration_and_customization.ipynb:149-158]().
*   **Runtime `kwargs`**: Passing arguments directly to `gym.make()`, though this is generally discouraged in favor of explicit registration [robohive/tutorials/1_env_registration_and_customization.ipynb:189-205]().

### 2. Observation, Proprioception, and Exteroception
RoboHive distinguishes between different types of sensory data to support research in visual generalization and hardware deployment.
*   **Observations (`get_obs`)**: The standard MDP observation vector, built from `env.obs_keys`. It triggers a sequence: polling sensors $\rightarrow$ updating `env.sim_obsd` $\rightarrow$ building `env.obs_dict` [robohive/tutorials/3_get_obs_proprio_extero.ipynb:41-49]().
*   **Proprioception (`get_proprioception`)**: Signals available to the robot's internal controllers, configured via `env.proprio_keys` [robohive/tutorials/3_get_obs_proprio_extero.ipynb:66-70]().
*   **Exteroception (`get_exteroception`)**: External signals, primarily cameras, configured via `env.visual_keys`. These are compute-intensive and require explicit updates [robohive/tutorials/3_get_obs_proprio_extero.ipynb:92-99]().

**Data Flow: Observation Pipeline**
The following diagram illustrates the flow from simulation/hardware sensors to the final observation vector.

Title: Observation Data Flow
```mermaid
graph TD
    subgraph "Hardware/Sim Space"
        S["Robot.get_sensors()"]
    end

    subgraph "Code Entity Space: MujocoEnv"
        SO["env.sim_obsd"]
        OD["env.obs_dict"]
        OV["Observation Vector"]
        
        S -->|"Update Sim State"| SO
        SO -->|"Process Keys"| OD
        OD -->|"Filter via obs_keys"| OV
    end

    subgraph "Interactive Controls"
        UO["get_obs(update_exteroception=True)"]
        UP["get_obs(update_proprioception=True)"]
    end

    UO -.-> OD
    UP -.-> OD
```
Sources: [robohive/tutorials/3_get_obs_proprio_extero.ipynb:41-136]()

---

## Robot Class Isolation: `examine_robot`

The `examine_robot.py` script demonstrates how to use the `Robot` class in isolation, without the full `MujocoEnv` wrapper. This is useful for testing hardware configurations or low-level control scripts.

*   **Implementation**: It initializes a `Robot` instance using a MuJoCo XML (`sim_path`) and a hardware configuration file (`config_path`) [robohive/tutorials/examine_robot.py:32-32]().
*   **Functionality**: It samples random joint positions within the robot's range and executes a trajectory using `robot.step()` [robohive/tutorials/examine_robot.py:48-55]().
*   **Hardware Switching**: By toggling the `--is_hardware` flag, the same script can run on a simulated model or a physical Franka arm [robohive/tutorials/examine_robot.py:24-24]().

Sources: [robohive/tutorials/examine_robot.py:8-62](), [robohive/tests/test_examine_robot.py:15-17]()

---

## End-Effector Teleoperation

RoboHive includes scripts for end-effector (EE) teleoperation using various input devices. These scripts use Inverse Kinematics (IK) to translate device inputs into joint commands.

### Input Processing
The `ee_teleop.py` script supports three primary input modalities:
| Device | Implementation Function | Mapping Logic |
| :--- | :--- | :--- |
| **Keyboard** | `poll_keyboard` | WASD for XY, QZ for Z, Arrow keys for rotation [robohive/tutorials/ee_teleop.py:31-76]() |
| **Spacemouse** | `poll_spacemouse` | 6-DOF input mapped to delta positions/euler angles [robohive/tutorials/ee_teleop.py:80-101]() |
| **Gamepad** | `poll_gamepad` | Analog sticks for translation, hat-switch for rotation [robohive/tutorials/ee_teleop.py:105-148]() |

### Oculus VR Teleoperation
The `ee_teleop_oculus.py` script provides an immersive interface using the `oculus_reader` library.
*   **Pose Mapping**: It includes specific coordinate transforms for different user orientations: `vrfront2mj` (standing in front of the robot) and `vrbehind2mj` (standing behind) [robohive/tutorials/ee_teleop_oculus.py:30-55]().
*   **IK Integration**: Desired poses from the VR controller are sent to `qpos_from_site_pose` to calculate the required `qpos` for the robot [robohive/tutorials/ee_teleop_oculus.py:20-20]().

**System Architecture: Teleoperation Loop**
Title: Teleoperation System Mapping
```mermaid
graph LR
    subgraph "Natural Language Space"
        Input["User Input (Keyboard/VR)"]
        Goal["Target EE Pose"]
        Cmd["Joint Commands"]
    end

    subgraph "Code Entity Space"
        ID["poll_keyboard() / OculusReader"]
        IK["qpos_from_site_pose()"]
        STEP["env.step()"]
        TRACE["RoboSet_Trace / RoboHive_Trace"]
    end

    Input --> ID
    ID -->|"Delta Pos/Rot"| Goal
    Goal --> IK
    IK --> Cmd
    Cmd --> STEP
    STEP -->|"Log State"| TRACE
```
Sources: [robohive/tutorials/ee_teleop.py:15-148](), [robohive/tutorials/ee_teleop_oculus.py:19-140]()

---

## Trajectory Playback and Examination

RoboHive provides utilities to visualize and verify recorded trajectories or reference motions.

*   **Reference Examination**: The `examine_reference` utility allows users to playback motion capture or reference trajectories within a specific environment [robohive/tests/test_tcdm.py:8-8]().
*   **TCDM Suite**: The Trajectory-conditioned Dexterous Manipulation (TCDM) suite uses these tools to verify that reference motions (e.g., `AdroitAirplanePass-v0`) are correctly loaded and playable in simulation [robohive/tests/test_tcdm.py:12-15]().
*   **CLI Usage**: Trajectories can be examined using the command line, supporting different render modes including `none` for headless validation [robohive/tests/test_tcdm.py:83-84]().

Sources: [robohive/tests/test_tcdm.py:1-89]()

---

# Page: Testing and CI/CD

# Testing and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/envs/arms/__init__.py](robohive/envs/arms/__init__.py)
- [robohive/envs/claws/__init__.py](robohive/envs/claws/__init__.py)
- [robohive/tests/test_envs.py](robohive/tests/test_envs.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)

</details>



RoboHive employs a robust testing infrastructure designed to ensure the stability of its diverse environment suites and the integrity of its hardware abstraction layers. The system utilizes **GitHub Actions** for continuous integration, executing a comprehensive test suite that covers environment registration, physics consistency, and state serialization.

### Testing Infrastructure Overview

The testing framework is built upon `unittest` and provides specialized base classes to validate the high-dimensional observation and reward spaces characteristic of RoboHive environments.

*   **Core Validation**: Tests ensure that environments can be initialized, stepped, and reset without error, while maintaining consistency across seeds [robohive/tests/test_envs.py:38-52]().
*   **Serialization**: A critical component of the test suite is verifying that environments can be pickled and unpickled (serialized/deserialized) without losing state or configuration [robohive/tests/test_envs.py:72-84]().
*   **Headless Rendering**: CI environments utilize `xvfb` to simulate a display buffer, allowing MuJoCo's rendering pipeline to be tested in automated, non-interactive environments [.github/workflows/python-app.yml:40-41]().

#### Code Entity Mapping: Test Lifecycle
The following diagram maps the logical test phases to the internal methods and external dependencies used during a CI run.

```mermaid
graph TD
    subgraph "CI_Environment"
        "GitHub_Actions" --> "apt_get_dependencies"
        "apt_get_dependencies" --> "Xvfb_Virtual_Display"
    end

    subgraph "Test_Execution_Space"
        "test_all.py" --> "TestEnvs_Class"
        "TestEnvs_Class" --> "check_env_method"
        
        subgraph "check_env_Logic" [robohive/tests/test_envs.py]
            "check_env_method" --> "gym_make"
            "gym_make" --> "env_seed"
            "env_seed" --> "env_reset"
            "env_reset" --> "env_step"
            "env_step" --> "pickle_roundtrip"
        end
    end

    "Xvfb_Virtual_Display" -.-> "env_step"
    "env_step" --> "assert_close"
```
**Sources:** [.github/workflows/python-app.yml:16-41](), [robohive/tests/test_envs.py:28-100]()

---

### [Test Suite Structure](#6.1)

The test suite is organized into modular files corresponding to the major environment suites. This allows developers to run targeted tests for specific domains like MyoSuite or Franka arms.

*   **Base Class**: `TestEnvs` in `robohive/tests/test_envs.py` provides the `check_env` logic which validates `action_space`, `observation_space`, and reward consistency [robohive/tests/test_envs.py:28-30]().
*   **Suite Coverage**: Individual test scripts (e.g., `test_arms`, `test_hands`, `test_myo`) iterate through the registered environments in their respective suites [robohive/__init__.py:40-96]().
*   **Lite Testing**: To optimize CI time, the `ROBOHIVE_TEST=LITE` environment variable can be used to skip computationally expensive tests, such as those requiring visual encoder downloads (R3M/VC1) [robohive/tests/test_envs.py:41-44]().

For details, see [Test Suite Structure](#6.1).

---

### [CI/CD Pipeline and Version Management](#6.2)

RoboHive uses GitHub Actions to automate the verification of every push and pull request. The pipeline handles complex system dependencies and ensures that the simulation assets (SimHive) are synchronized with the codebase version.

*   **System Dependencies**: The workflow installs `libgl1-mesa-dev`, `libosmesa6-dev`, and `patchelf` to support MuJoCo rendering and dynamic library patching [.github/workflows/python-app.yml:30-38]().
*   **Version Synchronization**: The `simhive_isavailable` utility checks that the local `simhive-version` file matches the `robohive.__version__` to prevent physics/asset mismatches [robohive/utils/import_utils.py:84-105]().
*   **Encoder Setup**: The pipeline automatically installs specialized vision encoders like `r3m` and `vc_models` from their respective repositories to test visual-servoing environments [.github/workflows/python-app.yml:53-54]().

#### Version and Dependency Flow
This diagram illustrates how the CI pipeline bridges the gap between Python package versions and the external SimHive assets.

```mermaid
graph LR
    subgraph "Version_Management"
        "robohive/__init__.py" -- "__version__" --> "simhive_isavailable"
        "SimHive_Assets" -- "simhive-version_file" --> "simhive_isavailable"
    end

    subgraph "CI_Installation_Flow" [.github/workflows/python-app.yml]
        "pip_install_e" --> "robohive_init_module"
        "robohive_init_module" --> "fetch_git_utility"
        "fetch_git_utility" --> "SimHive_Assets"
    end

    "simhive_isavailable" -- "Validation" --> "test_all.py"
```
**Sources:** [robohive/__init__.py:9-16](), [robohive/utils/import_utils.py:84-105](), [.github/workflows/python-app.yml:63-67]()

For details, see [CI/CD Pipeline and Version Management](#6.2).

---

### Summary of Testing Tools

| Tool / File | Purpose | Reference |
| :--- | :--- | :--- |
| `test_all.py` | Entry point for running the entire test suite. | [.github/workflows/python-app.yml:67]() |
| `robohive_init` | Initializes SimHive assets before testing. | [robohive/utils/import_utils.py:90]() |
| `assert_close` | Utility for comparing high-dimensional dicts/arrays. | [robohive/tests/test_envs.py:17-26]() |
| `ROBOHIVE_TEST` | Env var to toggle between `LITE` and full test suites. | [robohive/tests/test_envs.py:41-42]() |

**Sources:** [robohive/tests/test_envs.py:1-138](), [.github/workflows/python-app.yml:1-68](), [robohive/utils/import_utils.py:1-145]()

---

# Page: Test Suite Structure

# Test Suite Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [robohive/envs/arms/__init__.py](robohive/envs/arms/__init__.py)
- [robohive/envs/claws/__init__.py](robohive/envs/claws/__init__.py)
- [robohive/envs/hands/assets/PDDM_baoding.xml](robohive/envs/hands/assets/PDDM_baoding.xml)
- [robohive/envs/myo/assets/myo_relief.npy](robohive/envs/myo/assets/myo_relief.npy)
- [robohive/envs/myo/myochallenge/chasetag_v0.py](robohive/envs/myo/myochallenge/chasetag_v0.py)
- [robohive/envs/myo/myomimic/__init__.py](robohive/envs/myo/myomimic/__init__.py)
- [robohive/logger/examine_reference.py](robohive/logger/examine_reference.py)
- [robohive/tests/test_all.py](robohive/tests/test_all.py)
- [robohive/tests/test_arms.py](robohive/tests/test_arms.py)
- [robohive/tests/test_claws.py](robohive/tests/test_claws.py)
- [robohive/tests/test_envs.py](robohive/tests/test_envs.py)
- [robohive/tests/test_examine_env.py](robohive/tests/test_examine_env.py)
- [robohive/tests/test_hands.py](robohive/tests/test_hands.py)
- [robohive/tests/test_myo.py](robohive/tests/test_myo.py)
- [robohive/tests/test_robot.py](robohive/tests/test_robot.py)
- [robohive/utils/dict_utils.py](robohive/utils/dict_utils.py)
- [robohive/utils/examine_env.py](robohive/utils/examine_env.py)
- [robohive/utils/paths_utils.py](robohive/utils/paths_utils.py)

</details>



The RoboHive test suite is designed to ensure the integrity of its diverse set of environments, robot abstractions, and utility modules. It utilizes a hierarchical structure where a base class defines the core validation logic for environments, and suite-specific test files apply this logic across all registered tasks.

## Core Test Logic: TestEnvs

The foundation of the environment testing is the `TestEnvs` class. It provides standardized methods to verify that any given environment adheres to the RoboHive MDP interface, maintains consistency after serialization, and handles seeding correctly.

### Key Functions
*   **`check_env(environment_id, input_seed)`**: The primary validation routine. It performs the following sequence:
    1.  **Initialization**: Creates the environment using `gym.make` and verifies the input seed [robohive/tests/test_envs.py:47-49]().
    2.  **Interaction**: Executes a step with small random controls and verifies that observations, rewards, and `infos` dicts are populated [robohive/tests/test_envs.py:55-67]().
    3.  **Serialization**: Tests the environment's ability to be pickled and unpickled. It compares the `action_space` and `observation_space` of the original and reconstructed environments [robohive/tests/test_envs.py:72-79]().
    4.  **Consistency**: Resets both environments with the same seed and executes the same action. It asserts that `obs`, `proprioception`, `exteroception`, and `rewards` match between the two instances [robohive/tests/test_envs.py:81-98]().
*   **`check_envs(module_name, env_names, ...)`**: A wrapper that iterates through a list of environment IDs (suites) and calls `check_env` on each [robohive/tests/test_envs.py:30-35]().

### Sources:
* [robohive/tests/test_envs.py:28-104]()

---

## Test Suite Organization

RoboHive organizes tests into suite-specific files that correspond to the major environment categories. These files typically inherit from `TestEnvs` and call `check_envs` with the relevant suite global.

### Per-Suite Test Files
| Test File | Suite Tested | Description |
| :--- | :--- | :--- |
| `test_arms.py` | `robohive_arm_suite` | Validates Franka and Fetch reach/push/pick-place tasks. |
| `test_hands.py` | `robohive_hand_suite` | Validates Adroit and DAPG hand manipulation tasks [robohive/tests/test_hands.py:7-8](). |
| `test_myo.py` | `robohive_myobase_suite`, `robohive_myochal_suite`, `robohive_myodm_suite` | Validates musculoskeletal environments and trajectory playback [robohive/tests/test_myo.py:14-25](). |
| `test_multitask.py` | `robohive_kitchen_suite` | Validates Franka Kitchen environments. |
| `test_claws.py` | `robohive_claws_suite` | Validates TriFinger claw reorientation tasks. |
| `test_fm.py` | `robohive_fm_suite` | Validates Functional Manipulation (FM) environments. |

### Trajectory Playback Testing
In `test_myo.py`, the test suite goes beyond basic MDP checks by invoking `examine_reference` to ensure that reference motions (used in MyoDM and MyoMimic) can be played back without errors [robohive/tests/test_myo.py:27-35]().

### Sources:
* [robohive/tests/test_hands.py:1-12]()
* [robohive/tests/test_myo.py:14-37]()
* [robohive/tests/test_all.py:1-14]()

---

## Utility and CLI Testing

RoboHive includes specialized tests for its developer tools and hardware abstractions to ensure command-line interfaces and robot drivers function as expected.

### Examine Env Testing (`test_examine_env.py`)
This suite uses `click.testing.CliRunner` to simulate user interactions with the `examine_env.py` utility. It verifies:
*   **Random Policy Rollouts**: Invoking the script with `--render none` [robohive/tests/test_examine_env.py:42-45]().
*   **Offscreen Rendering**: Verifying that `.mp4` files are generated (and subsequently cleaned up) [robohive/tests/test_examine_env.py:55-65]().
*   **Path Plotting**: Ensuring that PDF summaries of trajectories are correctly created [robohive/tests/test_examine_env.py:70-80]().

### Robot Abstraction Testing (`test_robot.py`)
Validates the `Robot` class, ensuring it correctly handles the transition between `sim` and `hardware` modes, sensor caching, and command processing.

### Sources:
* [robohive/tests/test_examine_env.py:10-94]()
* [robohive/utils/examine_env.py:45-60]()

---

## Test Execution Flow

The following diagrams illustrate the relationship between the test runner and the environment entities.

### Test Entity Mapping
This diagram bridges the test suite names to the underlying environment suites and their registration identifiers.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Hand Suite"]
        B["MyoBase Suite"]
        C["Arm Suite"]
    end

    subgraph "Code Entity Space (robohive/tests/)"
        A1["TestHMS (test_hands.py)"]
        B1["TestMyo (test_myo.py)"]
        C1["TestArms (test_arms.py)"]
    end

    subgraph "Registered Suites (robohive/__init__.py)"
        AS["robohive_hand_suite"]
        BS["robohive_myobase_suite"]
        CS["robohive_arm_suite"]
    end

    A --> A1
    B --> B1
    C --> C1
    A1 --> AS
    B1 --> BS
    C1 --> CS
    
    AS -- "contains" --> ID1["'door-v1'"]
    BS -- "contains" --> ID2["'myoFingerReach-v0'"]
    CS -- "contains" --> ID3["'FrankaReachFixed-v0'"]
```
**Sources:** [robohive/tests/test_hands.py:3-8](), [robohive/tests/test_myo.py:10-20](), [robohive/envs/arms/__init__.py:21-32]()

### CLI Test Execution Flow
This diagram details how `TestExamineEnv` interacts with the `examine_env` module using the `CliRunner`.

```mermaid
sequenceDiagram
    participant T as TestExamineEnv
    participant R as click.testing.CliRunner
    participant M as examine_env.main
    participant G as gym.make
    participant E as Env.examine_policy_new

    T->>R: invoke(examine_env, ["--env_name", "door-v1", ...])
    R->>M: execute with args
    M->>G: gym.make("door-v1")
    M->>E: rollout policy (random/scripted)
    E-->>M: return paths
    M->>M: evaluate_success(paths)
    M-->>R: exit code / output
    R-->>T: Result object
    T->>T: assertEqual(result.exception, None)
```
**Sources:** [robohive/tests/test_examine_env.py:42-50](), [robohive/utils/examine_env.py:60-106]()

---

## Summary of Test Entry Points

The `test_all.py` file serves as the master entry point, importing all suite-specific tests to allow for a full system validation [robohive/tests/test_all.py:1-14](). Developers can run individual suites or the entire collection using standard `unittest` commands.

| Command | Purpose |
| :--- | :--- |
| `python test_all.py` | Runs every test in the repository. |
| `python test_myo.py` | Runs only musculoskeletal environment tests. |
| `python test_examine_env.py` | Validates the CLI examination tools. |

### Sources:
* [robohive/tests/test_all.py:1-18]()
* [robohive/tests/test_envs.py:136-137]()

---

# Page: CI/CD Pipeline and Version Management

# CI/CD Pipeline and Version Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.gitmodules](.gitmodules)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/tests/test_sb.py](robohive/tests/test_sb.py)
- [robohive/tests/test_versions.sh](robohive/tests/test_versions.sh)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)

</details>



The CI/CD (Continuous Integration/Continuous Deployment) infrastructure for RoboHive ensures that the complex ecosystem of simulation assets, visual encoders, and physics backends remains stable across different versions of Python and reinforcement learning frameworks. This system manages system-level dependencies, external visual models (R3M/VC1), and synchronizes the versioning between the core library and its simulation assets (SimHive).

## GitHub Actions Workflow Implementation

The primary CI pipeline is defined in `.github/workflows/python-app.yml`. It targets `ubuntu-latest` and executes on every push or pull request to the `main` and `dev` branches [[.github/workflows/python-app.yml:6-22]]().

### System Dependencies and Headless Rendering
Because RoboHive requires MuJoCo and OpenGL for rendering, the CI environment must be configured for headless hardware acceleration.
1.  **Graphics Libraries**: The workflow installs `libgl1-mesa-dev`, `libgl1-mesa-glx`, `libglew-dev`, and `libosmesa6-dev` to provide software-defined OpenGL contexts [[.github/workflows/python-app.yml:32-37]]().
2.  **Binary Patching**: `patchelf` is installed to resolve dynamic library linking issues common in MuJoCo/Python environments [[.github/workflows/python-app.yml:38]]().
3.  **Virtual Framebuffer**: `xvfb` is used to create a virtual display (Display `:0`) allowing the `MJRenderer` to function without a physical monitor [[.github/workflows/python-app.yml:40-41]]().

### Installation Flow
The installation follows a specific sequence to handle both simulation and visual encoding capabilities:
1.  **Core Installation**: Uses `pip install -e ".[mujoco,encoder]"` to install the local package with MuJoCo and basic encoder dependencies [[.github/workflows/python-app.yml:52]]().
2.  **Visual Encoders**: External foundation models for vision (R3M and VC1) are installed directly from their respective repositories [[.github/workflows/python-app.yml:53-54]]().
3.  **SimHive Initialization**: The pipeline clears existing assets and runs `python -m robohive_init` to programmatically fetch the required MJCF assets and verify version compatibility [[.github/workflows/python-app.yml:65-66]]().

### Data Flow: CI Setup to Execution
The following diagram illustrates how the GitHub Actions environment prepares the system for RoboHive tests.

**Title: CI Environment and Dependency Mapping**
```mermaid
graph TD
    subgraph "System_Layer (Ubuntu)"
        A["apt-get install libosmesa6"] -- "Provides" --> B["OpenGL_Context"]
        C["apt-get install xvfb"] -- "Creates" --> D[":0 Display"]
    end

    subgraph "Python_Environment"
        E["pip install -e .[encoder]"] -- "Triggers" --> F["robohive.utils.import_utils"]
        G["pip install r3m"] -- "Enables" --> H["r3m_isavailable()"]
        I["pip install vc_models"] -- "Enables" --> J["vc_isavailable()"]
    end

    subgraph "Asset_Management"
        K["robohive_init"] -- "Fetches" --> L["robohive/simhive/"]
        L -- "Writes" --> M["simhive-version"]
    end

    D --> N["mujoco.render_test"]
    B --> N
    F --> O["test_all.py"]
    M --> O
```
Sources: [[.github/workflows/python-app.yml:30-57]](), [[robohive/utils/import_utils.py:63-83]]()

---

## Version Management and SimHive Synchronization

RoboHive enforces a strict synchronization between the library version and the simulation assets stored in `simhive/`. This prevents "silent" physics bugs where an older MJCF model is used with newer environment code.

### Version Check Logic
Upon importing `robohive`, the `simhive_isavailable` function is called with the current `__version__` [[robohive/__init__.py:10-16]]().
1.  It checks for the existence of the `robohive/simhive/` directory [[robohive/utils/import_utils.py:94-95]]().
2.  It reads the `simhive-version` file located inside the assets folder [[robohive/utils/import_utils.py:98-102]]().
3.  It asserts that the `simhive_version` matches the `robohive_version` [[robohive/utils/import_utils.py:105]](). If they differ, the user is prompted to reinitialize using `robohive_init`.

### SimHive Asset Submodules
The library uses `.gitmodules` to track specific versions of external asset repositories. This allows for granular control over which version of a robot (e.g., Franka or Myo) is compatible with the current codebase [[.gitmodules:1-41]]().

| Asset Suite | Submodule Path | Repository URL |
| :--- | :--- | :--- |
| Adroit | `robohive/simhive/Adroit` | `https://github.com/vikashplus/Adroit.git` |
| Franka | `robohive/simhive/franka_sim` | `https://github.com/vikashplus/franka_sim.git` |
| MyoSim | `robohive/simhive/myo_sim` | `https://github.com/MyoHub/myo_sim.git` |
| Robel | `robohive/simhive/robel_sim` | `https://github.com/vikashplus/robel_sim.git` |

Sources: [[robohive/__init__.py:10-16]](), [[robohive/utils/import_utils.py:84-107]](), [[.gitmodules:1-41]]()

---

## Cross-Version Compatibility Testing

RoboHive supports multiple versions of the OpenAI Gym/Gymnasium ecosystem. The CI pipeline uses `test_versions.sh` to validate this compatibility.

### Compatibility Matrix
The script `test_versions.sh` performs an "uninstall-reinstall" loop to verify the library against:
*   **Gym 0.13**: Legacy support [[robohive/tests/test_versions.sh:5-8]]().
*   **Gym 0.26.2**: Modern Gym support [[robohive/tests/test_versions.sh:10-13]]().
*   **Gymnasium**: The current community standard [[robohive/tests/test_versions.sh:15-18]]().

### Stable Baselines Integration
Integration with `stable-baselines3` (SB3) is verified via `test_sb.py`. This test ensures that RoboHive environments are compatible with standard RL wrappers and algorithms like PPO [[robohive/tests/test_sb.py:1-11]]().

**Title: Gym/Gymnasium Abstraction Layer**
```mermaid
graph LR
    subgraph "User_Code"
        A["gym.make(env_name)"]
    end

    subgraph "RoboHive_Registry (robohive/__init__.py)"
        B["gym_registry_specs()"]
        C["implement_for('gym', '0.24', None)"]
        D["implement_for('gymnasium')"]
    end

    subgraph "External_Frameworks"
        E["stable_baselines3.PPO"]
    end

    A --> B
    B --> C
    B --> D
    E -- "Wraps" --> A
```
Sources: [[robohive/__init__.py:25-37]](), [[robohive/tests/test_versions.sh:19-21]](), [[robohive/tests/test_sb.py:5-11]]()

---

## Visual Encoder Setup

RoboHive provides utility functions in `robohive.utils.import_utils` to verify the presence of specialized visual encoders. These are used for tasks involving exteroceptive observations.

*   **R3M (ResNet for Robot Learning)**: Verified via `r3m_isavailable()`. Requires the `r3m` package [[robohive/utils/import_utils.py:63-72]]().
*   **VC1 (Visual Cortex)**: Verified via `vc_isavailable()`. Requires the `vc_models` package [[robohive/utils/import_utils.py:74-83]]().

These checks are integrated into the environment initialization process to ensure that if a user requests a "visual" variant of an environment (e.g., `FrankaKitchen-v4-visual`), the necessary encoders are present on the system.

Sources: [[robohive/utils/import_utils.py:63-83]](), [[.github/workflows/python-app.yml:53-54]]()

---

# Page: SimHive Asset Management

# SimHive Asset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/python-app.yml](.github/workflows/python-app.yml)
- [.gitmodules](.gitmodules)
- [robohive/__init__.py](robohive/__init__.py)
- [robohive/envs/arms/fetch/assets/fetch_reach_v0.xml](robohive/envs/arms/fetch/assets/fetch_reach_v0.xml)
- [robohive/envs/hands/assets/DAPG_assets.xml](robohive/envs/hands/assets/DAPG_assets.xml)
- [robohive/tests/test_multitask.py](robohive/tests/test_multitask.py)
- [robohive/utils/import_utils.py](robohive/utils/import_utils.py)
- [robohive_init.py](robohive_init.py)

</details>



SimHive is the external asset management system for RoboHive, designed to decouple the heavy simulation assets (meshes, textures, and MJCF fragments) from the core Python logic. This allows for lightweight versioning of the code while maintaining a rich library of high-fidelity simulation models.

## SimHive Lifecycle

The SimHive system follows a strict initialization and validation lifecycle to ensure that the simulation assets are synchronized with the version of the `robohive` package currently in use.

### Initialization and Validation
When `robohive` is imported, it performs an availability check using `simhive_isavailable` [[robohive/__init__.py:14-16]](). This function verifies the existence of the `simhive` directory and checks for a `simhive-version` file [[robohive/utils/import_utils.py:93-102]](). If the version in this file does not match the `robohive.__version__`, an assertion is raised, prompting the user to reinitialize [[robohive/utils/import_utils.py:104-105]]().

### The `robohive_init` Module
The `robohive_init.py` script is the primary entry point for managing these assets. It provides two main operations:
1.  **`fetch_simhive()`**: Orchestrates the downloading of all sub-repositories into the `robohive/simhive` directory [[robohive_init.py:57-138]]().
2.  **`clean_simhive()`**: Removes the cached `simhive` directory to allow for a fresh installation [[robohive_init.py:45-54]]().

### Lifecycle Data Flow
The following diagram illustrates the lifecycle from initialization to asset usage.

**SimHive Initialization and Validation Flow**
```mermaid
graph TD
    subgraph "Setup Phase"
        A["python -m robohive_init"] --> B["fetch_simhive()"]
        B --> C["fetch_git() for each sub-repo"]
        C --> D["Write 'simhive-version' file"]
    end

    subgraph "Runtime Phase"
        E["import robohive"] --> F["simhive_isavailable()"]
        F --> G{"Check simhive-version"}
        G -- "Match" --> H["Load Environments"]
        G -- "Mismatch/Missing" --> I["Raise ModuleNotFoundError"]
    end

    subgraph "Asset Resolution"
        H --> J["MJCF <include> tags"]
        J --> K["simhive/sub_repo/assets/..."]
    end
```
Sources: [[robohive_init.py:57-142]](), [[robohive/utils/import_utils.py:84-107]](), [[robohive/__init__.py:14-16]]()

## Sub-Repository Structure

SimHive is composed of multiple independent repositories, each pinned to a specific commit hash to ensure reproducibility. This modularity allows different robots and objects to be updated independently.

| Sub-Repository | Purpose | Primary Assets |
| :--- | :--- | :--- |
| `Adroit` | Dexterous Hand models | Shadow Hand meshes, DAPG textures [[robohive_init.py:68-71]]() |
| `franka_sim` | Franka Emika Panda | Arm meshes, gripper assets [[robohive_init.py:78-81]]() |
| `fetch_sim` | Fetch Mobile Manipulator | Fetch robot meshes, actuators [[robohive_init.py:93-96]]() |
| `myo_sim` | Musculoskeletal models | Humanoid muscles, bones, tendon paths [[robohive_init.py:128-131]]() |
| `YCB_sim` | YCB Object Set | Standardized manipulation objects [[robohive_init.py:103-106]]() |
| `scene_sim` | Environmental contexts | Rooms, floors, lighting rigs [[robohive_init.py:83-86]]() |
| `furniture_sim`| Interactive furniture | Tables, cabinets, kitchen units [[robohive_init.py:73-76]]() |
| `robel_sim` | ROBEL platform assets | D'Kitty and D'Claw models [[robohive_init.py:118-121]]() |
| `object_sim` | General primitives | Boxes, spheres, custom task objects [[robohive_init.py:108-111]]() |

Sources: [[robohive_init.py:68-131]](), [[.gitmodules:1-41]]()

## Git Fetching with Commit Pinning

The core mechanism for retrieving assets is the `fetch_git` function. It ensures that the local environment exactly matches the expected state by checking out specific commit hashes.

**Implementation Details (`fetch_git`):**
- **Cloning**: If the directory does not exist, it performs a full clone [[robohive_init.py:26-28]]().
- **Fetching**: If the directory exists, it fetches updates from `origin` [[robohive_init.py:31-32]]().
- **Pinning**: It compares the `current_commit_hash` of the local repo with the required `commit_hash`. If they differ, it executes `repo.git.checkout(commit_hash)` [[robohive_init.py:35-38]]().

**Asset Fetching Logic**
```mermaid
flowchart TD
    Start["fetch_git(repo_url, commit_hash, clone_dir)"] --> DirExist{"Directory exists?"}
    DirExist -- "No" --> Clone["git.Repo.clone_from(repo_url)"]
    DirExist -- "Yes" --> Fetch["repo.remote('origin').fetch()"]
    Clone --> CheckHash
    Fetch --> CheckHash
    CheckHash{"Current Hash == commit_hash?"}
    CheckHash -- "No" --> Checkout["repo.git.checkout(commit_hash)"]
    CheckHash -- "Yes" --> Finish["Return clone_directory"]
    Checkout --> Finish
```
Sources: [[robohive_init.py:13-42]](), [[robohive/utils/import_utils.py:108-135]]()

## MJCF Include Patterns

RoboHive environments utilize relative paths to reference SimHive assets within their XML definitions. This is typically managed via the `<compiler>` tag and `<include>` tags.

### Mesh and Texture Directories
The `<compiler>` tag sets the base directory for meshes and textures, pointing to the specific sub-repo in SimHive:
```xml
<compiler angle="radian" meshdir="../../../../simhive/fetch_sim" texturedir="../../../../simhive/fetch_sim"/>
```
[[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:9]]()

### Modular XML Composition
Environment XMLs are built by including fragments from SimHive. This allows for a "mix-and-match" approach where a scene, a piece of furniture, and a robot are combined into a single task:
1.  **Scene**: `<include file="../../../../simhive/scene_sim/topfloor_scene.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:13]]()
2.  **Furniture**: `<include file="../../../../simhive/furniture_sim/simpleTable/simpleTable_asset.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:14]]()
3.  **Robot Assets**: `<include file="../../../../simhive/fetch_sim/assets/asset.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:15]]()
4.  **Actuators**: `<include file="../../../../simhive/fetch_sim/assets/jnt_pos_act.xml"/>` [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:16]]()

### Global Asset Sharing
Some files, like `DAPG_assets.xml`, define global defaults, materials (e.g., `MatWood`, `MatFoil`), and meshes that are shared across multiple dexterous manipulation tasks [[robohive/envs/hands/assets/DAPG_assets.xml:37-74]]().

Sources: [[robohive/envs/arms/fetch/assets/fetch_reach_v0.xml:9-20]](), [[robohive/envs/hands/assets/DAPG_assets.xml:1-74]]()

---

# Page: Glossary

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