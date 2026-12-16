<!-- source: DeepWiki mcp.deepwiki.com · repo vikashplus/robohive · page 1 RoboHive Overview · fetched 2026-11-13 -->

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

