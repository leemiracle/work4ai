<!-- source: DeepWiki mcp.deepwiki.com · repo mani-skill/ManiSkill · page 1 ManiSkill Overview · fetched 2026-11-13 -->

# ManiSkill Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CITATION.cff](CITATION.cff)
- [CITATION_MS2.cff](CITATION_MS2.cff)
- [README.md](README.md)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/source/_static/version_switcher.json](docs/source/_static/version_switcher.json)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/index.md](docs/source/index.md)
- [docs/source/roadmap/index.md](docs/source/roadmap/index.md)
- [docs/source/user_guide/additional_resources/community_projects.md](docs/source/user_guide/additional_resources/community_projects.md)
- [docs/source/user_guide/data_collection/teleoperation.md](docs/source/user_guide/data_collection/teleoperation.md)
- [docs/source/user_guide/index.md](docs/source/user_guide/index.md)
- [examples/baselines/tdmpc2/environment.yaml](examples/baselines/tdmpc2/environment.yaml)
- [mani_skill/__init__.py](mani_skill/__init__.py)
- [setup.py](setup.py)
- [tests/test_replay_trajectory.py](tests/test_replay_trajectory.py)

</details>



ManiSkill is an open-source framework designed for robot simulation and training, with a strong emphasis on manipulation skills. It leverages the SAPIEN physics engine to provide a robust and efficient platform for robotics research and development [README.md:13](). This page provides a high-level introduction to ManiSkill's core capabilities, its architectural components, and links to more detailed documentation.

Sources:
- [README.md:13-21]()
- [mani_skill/__init__.py:1-70]()

## Key Capabilities

ManiSkill offers several key features that distinguish it as a powerful tool for robot learning:

*   **GPU Parallelized Simulation and Rendering**: ManiSkill enables high-throughput data collection and simulation by leveraging GPU acceleration. This includes both state-based synthetic data collection and visual data collection (RGBD + Segmentation) at very high frame rates [README.md:14-15]().
*   **Heterogeneous Parallel Simulation**: The framework supports simulating multiple environments in parallel, where each environment can have a completely different scene or set of objects [README.md:16]().
*   **Diverse Manipulation Tasks**: ManiSkill provides a wide array of pre-defined tasks covering various robot embodiments (humanoids, mobile manipulators, single-arm robots) and manipulation types (tabletop, dexterous manipulation, drawing) [README.md:17]().
*   **Real2Sim and Sim2Real Support**: It includes environments for evaluating real-world policies in simulation (Real2Sim) and provides examples for deploying policies trained in simulation to physical robots (Sim2Real) [README.md:19-20]().
*   **Robot Learning Baselines**: ManiSkill integrates numerous tuned robot learning baselines, including Reinforcement Learning (PPO, SAC, TD-MPC2), Imitation Learning (Behavior Cloning, Diffusion Policy), and Vision Language Action (VLA) models (Octo, RDT-1B, RT-x) [README.md:21]().

For more details on installation and getting started, see [Installation and Getting Started](#1.1).

Sources:
- [README.md:14-21]()

## Architecture Overview

ManiSkill is built around a modular architecture that facilitates flexible task creation and efficient simulation. The core software components map directly to specific code entities and modules within the `mani_skill` package:

*   **Simulation Layer**: Powered by SAPIEN, managing physics simulation and GPU/CPU backends [README.md:13-15]().
*   **Environment API**: Implemented via `BaseEnv` [docs/source/conf.py:93]() and `ManiSkillVectorEnv`.
*   **Robot Agents & Controllers**: Abstracted by `BaseAgent` [mani_skill/__init__.py:70]() and controller hierarchies.
*   **Task Environments**: Registered using `@register_env` within `mani_skill/envs/` [mani_skill/__init__.py:70]().
*   **Data Management**: Trajectory recording and HDF5 dataset utilities [setup.py:34]().
*   **Learning Baselines**: Integrated RL, IL, and VLA algorithms [README.md:21]().

The following diagram maps the high-level architecture to concrete code entities in the codebase:

### ManiSkill Code Entity Architecture

```mermaid
graph TD
    A["ManiSkill Framework"] --> B["Simulation Layer"]
    A --> C["Environment API"]
    A --> D["Robot Agents & Controllers"]
    A --> E["Task Environments"]
    A --> F["Data Management"]
    A --> G["Learning Baselines"]

    B --> B1["sapien.physx"]
    B --> B2["physx_cuda"]

    C --> C1["BaseEnv"]
    C --> C2["ManiSkillVectorEnv"]

    D --> D1["BaseAgent"]
    D --> D2["BaseController"]

    E --> E1["Tabletop Tasks"]
    E --> E2["SceneManipulationEnv"]

    F --> F1["RecordEpisode"]
    F --> F2["replay_trajectory.py"]

    G --> G1["PPO/SAC/TD-MPC2"]
    G --> G2["DiffusionPolicy/ACT"]
```

Sources:
- [README.md:13-21]()
- [mani_skill/__init__.py:70]()
- [setup.py:34]()
- [docs/source/conf.py:93]()

## Package Structure and Configuration

The ManiSkill codebase is organized into a Python package named `mani_skill`. Key directories include `mani_skill/assets` for various assets and `mani_skill/envs` for environment definitions [setup.py:100-101](). The package version is defined in `mani_skill/__init__.py` as `__version__` [mani_skill/__init__.py:6](). The `setup.py` script handles package installation and defines dependencies [setup.py:71-137](). It also supports nightly builds with a versioning scheme based on the current date and time [setup.py:17-21]().

The framework defines important path constants: `PACKAGE_DIR`, `PACKAGE_ASSET_DIR`, `ASSET_DIR` (defaulting to `~/.maniskill/data`), and `DEMO_DIR` (defaulting to `~/.maniskill/demos`) [mani_skill/__init__.py:11-25](). These paths can be configured via the `MS_ASSET_DIR` environment variable [mani_skill/__init__.py:16]().

For a detailed explanation of the package layout and configuration, refer to [Package Structure and Configuration](#1.2).

### ManiSkill Package Structure and Constants

```mermaid
graph TD
    A["ManiSkill Root"] --> B["mani_skill/"]
    B --> B1["mani_skill/__init__.py"]
    B --> B2["mani_skill/assets/"]
    B --> B3["mani_skill/envs/"]
    B --> B4["mani_skill/agents/"]
    B --> B5["mani_skill/utils/"]

    B1 -- "Defines" --> V["__version__ = '3.0.1'"]
    B1 -- "Defines" --> P1["PACKAGE_DIR"]
    B1 -- "Defines" --> P2["PACKAGE_ASSET_DIR"]
    B1 -- "Defines" --> P3["ASSET_DIR"]
    B1 -- "Defines" --> P4["DEMO_DIR"]

    S["setup.py"] -- "Reads version" --> V
    S -- "Installs dependencies" --> D["install_requires"]
```

Sources:
- [mani_skill/__init__.py:6-25]()
- [setup.py:10-21]()
- [setup.py:28-56]()

## Installation and Getting Started

ManiSkill is designed for easy installation via `pip`, followed by setting up Vulkan for rendering [README.md:30](). Docker images are also provided for a pre-configured environment [docker/Dockerfile:1-49]().

For comprehensive installation instructions, including details on `pip` installation, building from source, Docker setup, macOS considerations, Vulkan configuration, and environment variables like `MS_ASSET_DIR` and `MS_DEMO_DIR`, please see [Installation and Getting Started](#1.1). This child page also includes a quickstart guide and information on contributing to the project.

Sources:
- [README.md:30-42]()
- [docker/Dockerfile:1-49]()

---

