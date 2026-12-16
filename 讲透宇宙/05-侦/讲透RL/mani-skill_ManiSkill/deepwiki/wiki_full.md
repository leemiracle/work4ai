# Page: ManiSkill Overview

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

# Page: Installation and Getting Started

# Installation and Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-nightly.yml](.github/workflows/publish-nightly.yml)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docker/10_nvidia.json](docker/10_nvidia.json)
- [docs/source/user_guide/getting_started/images/vulkan_components_installation.png](docs/source/user_guide/getting_started/images/vulkan_components_installation.png)
- [docs/source/user_guide/getting_started/images/vulkan_path_installation.png](docs/source/user_guide/getting_started/images/vulkan_path_installation.png)
- [docs/source/user_guide/getting_started/installation.md](docs/source/user_guide/getting_started/installation.md)
- [docs/source/user_guide/getting_started/macos_install.md](docs/source/user_guide/getting_started/macos_install.md)
- [docs/source/user_guide/getting_started/quickstart.md](docs/source/user_guide/getting_started/quickstart.md)
- [docs/source/user_guide/learning_from_demos/setup.md](docs/source/user_guide/learning_from_demos/setup.md)
- [docs/source/user_guide/reinforcement_learning/setup.md](docs/source/user_guide/reinforcement_learning/setup.md)
- [examples/tutorials/1_quickstart.ipynb](examples/tutorials/1_quickstart.ipynb)

</details>



This page provides comprehensive instructions for installing ManiSkill, setting up necessary dependencies like Vulkan, configuring core environment variables (`MS_ASSET_DIR`, `MS_DEMO_DIR`), running a quickstart test, and following development and contributing guidelines.

## Installation

ManiSkill supports multiple installation methods depending on whether you are using the framework for evaluation, development, or containerized deployment.

### Pip Installation

To install the stable release of ManiSkill along with a compatible PyTorch version, execute:
```bash
pip install --upgrade mani_skill torch
```
Sources: [docs/source/user_guide/getting_started/installation.md:6-8]()

For the latest nightly build, which is updated daily with recent codebase changes:
```bash
pip install mani_skill-nightly torch
```
Sources: [docs/source/user_guide/getting_started/installation.md:10-12]()

The package metadata and dependencies are declared in `setup.py` [setup.py:1-35](), and the runtime package version is initialized in `mani_skill/__init__.py` [mani_skill/__init__.py:1-10]().

### Source Installation for Development

For developers contributing to the codebase, installing from source using a virtual environment manager such as `uv` or `conda`/`mamba` with Python 3.11 is recommended.

Using `uv`:
```bash
git clone https://github.com/mani-skill/ManiSkill.git
cd ManiSkill
uv venv -p python3.11
uv pip install -e .[dev]
```
Sources: [CONTRIBUTING.md:13-17]()

Using `conda` or `mamba`:
```bash
conda create -n "ms_dev" "python==3.11"
conda activate ms_dev
git clone https://github.com/mani-skill/ManiSkill.git
cd ManiSkill
pip install -e .[dev]
```
Sources: [CONTRIBUTING.md:19-24]()

The `[dev]` installation extra pulls in testing and development dependencies defined in `setup.py` [setup.py:105-116](). After installing in editable mode, configure the pre-commit hooks:
```bash
pip install pre-commit
pre-commit install
```
Sources: [CONTRIBUTING.md:28-32]()

### Docker Installation

A pre-built container image `maniskill/base` is hosted on Docker Hub, backed by `docker/Dockerfile` [docker/Dockerfile:1-49](). The container is built upon `nvidia/cudagl:11.3.1-devel-ubuntu20.04` [docker/Dockerfile:1](), installs Miniconda [docker/Dockerfile:29-35](), configures system packages and Vulkan drivers [docker/Dockerfile:6-41](), and installs ManiSkill [docker/Dockerfile:44]().

Sources: [docs/source/user_guide/getting_started/installation.md:30](), [docker/Dockerfile:1-49]()

Sources for Installation:
- [docs/source/user_guide/getting_started/installation.md:6-30]()
- [CONTRIBUTING.md:13-32]()
- [setup.py:1-35](), [setup.py:105-116]()
- [mani_skill/__init__.py:1-10]()
- [docker/Dockerfile:1-49]()

---

## Vulkan Setup and System Support

While state-based simulation can run without graphics dependencies, rendering RGB-D data, visual observations, and utilizing the GUI require a GPU with a functional Vulkan driver.

### Ubuntu Vulkan Configuration

To install base Vulkan packages and verification utilities on Ubuntu:
```bash
sudo apt-get install libvulkan1 vulkan-tools
vulkaninfo
```
Sources: [docs/source/user_guide/getting_started/installation.md:114-122]()

If `vulkaninfo` fails or ICD files are missing, ensure the following configuration files exist on your system:
- `/usr/share/vulkan/icd.d/nvidia_icd.json` [docs/source/user_guide/getting_started/installation.md:127]()
- `/usr/share/glvnd/egl_vendor.d/10_nvidia.json` (installable via `sudo apt-get install libglvnd-dev`) [docs/source/user_guide/getting_started/installation.md:128, 143]()
- `/etc/vulkan/implicit_layer.d/nvidia_layers.json` [docs/source/user_guide/getting_started/installation.md:129]()

### macOS Vulkan Configuration

ManiSkill supports CPU simulation and standard rendering on macOS (GPU simulation is unsupported). 

1. Download and install the Vulkan SDK from LunarG [docs/source/user_guide/getting_started/macos_install.md:26]().
2. Export the required environment variables in your shell profile (`.zshrc` or `.bashrc`):
```bash
export VULKAN_SDK=~/VulkanSDK/1.3.290.0/macOS
export PATH=$VULKAN_SDK/bin:$PATH
export VK_ICD_FILENAMES=$VULKAN_SDK/share/vulkan/icd.d/MoltenVK_icd.json
export VK_LAYER_PATH=$VULKAN_SDK/share/vulkan/explicit_layer.d
export DYLD_LIBRARY_PATH=$VULKAN_SDK/lib:$DYLD_LIBRARY_PATH
```
Sources: [docs/source/user_guide/getting_started/macos_install.md:39-48]()

### System Support Matrix

| System / GPU         | CPU Sim | GPU Sim | Rendering |
| :------------------- | :------ | :------ | :-------- |
| Linux / NVIDIA GPU   | ✅      | ✅      | ✅        |
| Windows / NVIDIA GPU | ✅      | ❌      | ✅        |
| Windows / AMD GPU    | ✅      | ❌      | ✅        |
| WSL / Anything       | ✅      | ❌      | ❌        |
| MacOS / Anything     | ✅      | ❌      | ✅        |

Sources: [docs/source/user_guide/getting_started/installation.md:98-105]()

Sources for Vulkan Setup and System Support:
- [docs/source/user_guide/getting_started/installation.md:98-178]()
- [docs/source/user_guide/getting_started/macos_install.md:24-51]()

---

## Environment Variables

ManiSkill uses environment variables to manage asset and demonstration paths. These are parsed during package initialization in `mani_skill/__init__.py` [mani_skill/__init__.py:15-24]().

* `MS_ASSET_DIR`: Defines the directory where environment assets and CAD models are stored. Defaults to `~/.maniskill/data`.
  ```bash
  export MS_ASSET_DIR=path/to/where/to/save/all/mani_skill_data
  ```
  Sources: [docs/source/user_guide/getting_started/installation.md:34-37](), [mani_skill/__init__.py:15-19]()

* `MS_DEMO_DIR`: Defines the directory for precomputed demonstration trajectories. Defaults to `~/.maniskill/demos`.
  Sources: [mani_skill/__init__.py:20-24]()

* `MS_SKIP_ASSET_DOWNLOAD_PROMPT`: When set to `1`, suppresses interactive prompts when missing assets are requested, automatically triggering downloads or raising errors if non-interactive.
  ```bash
  export MS_SKIP_ASSET_DOWNLOAD_PROMPT=1
  ```
  Sources: [docs/source/user_guide/getting_started/installation.md:40-43]()

Sources:
- [mani_skill/__init__.py:15-24]()
- [docs/source/user_guide/getting_started/installation.md:34-44]()

---

## Quickstart Guide

To verify that your installation is complete and functional, run a rigid-body task with random actions using the demo script `mani_skill.examples.demo_random_action`:
```bash
python -m mani_skill.examples.demo_random_action -e PickCube-v1
```
Sources: [docs/source/user_guide/getting_started/installation.md:26-28](), [docs/source/user_guide/getting_started/quickstart.md:46]()

For an interactive tutorial showcasing GPU-accelerated parallel environments, rendering, trajectory replay, and motion planning, see the Jupyter notebook at `examples/tutorials/1_quickstart.ipynb` [examples/tutorials/1_quickstart.ipynb:16-38]().

Sources:
- [docs/source/user_guide/getting_started/installation.md:22-29]()
- [docs/source/user_guide/getting_started/quickstart.md:12-38]()
- [examples/tutorials/1_quickstart.ipynb:16-38]()

---

## Contributing, Testing, and Building

Contributions to ManiSkill are coordinated via GitHub issues and pull requests [CONTRIBUTING.md:3-6]().

### Test Suite Execution

ManiSkill uses `pytest` for testing environment logic, wrapper behaviors, and simulation backends [CONTRIBUTING.md:36-41](). Tests marked with `gpu_sim` must be executed separately from CPU tests because PhysX CPU and GPU backends cannot be initialized concurrently within the same process:
```bash
# Run CPU simulation tests
pytest tests/ -m "not slow and not gpu_sim"

# Run GPU simulation tests
pytest tests/ -m "not slow and gpu_sim"
```
Sources: [CONTRIBUTING.md:41-45]()

### Packaging and Distribution

To build source distributions and binary wheels locally:
```bash
python -m build -s -w
python -m twine upload --repository testpypi dist/*
```
Sources: [CONTRIBUTING.md:61-64]()

Sources:
- [CONTRIBUTING.md:1-80]()

---

## Diagrams

### Diagram 1: Installation and Configuration Architecture
```mermaid
graph TD
    User["User Environment"] -->|Pip Install| SetupPy["setup.py"]
    User -->|Source Install| DevInstall["setup.py::<extras_require[dev]>"]
    User -->|Docker Deploy| Dockerfile["docker/Dockerfile"]
    
    SetupPy --> InitPy["mani_skill/__init__.py"]
    DevInstall --> InitPy
    
    EnvVars["Environment Variables\nMS_ASSET_DIR\nMS_DEMO_DIR\nMS_SKIP_ASSET_DOWNLOAD_PROMPT"] -->|Configures| InitPy
    
    InitPy --> DemoScript["mani_skill.examples.demo_random_action"]
    DemoScript --> QuickstartNotebook["examples/tutorials/1_quickstart.ipynb"]
```
Sources:
- [setup.py:1-35]()
- [setup.py:105-116]()
- [docker/Dockerfile:1-49]()
- [mani_skill/__init__.py:15-24]()
- [docs/source/user_guide/getting_started/installation.md:6-43]()
- [examples/tutorials/1_quickstart.ipynb:16-38]()

### Diagram 2: Development, Testing, and Verification Workflow
```mermaid
graph TD
    RepoClone["git clone ManiSkill"] --> DevSetup["CONTRIBUTING.md::Setup and Installation"]
    DevSetup --> PreCommit["pre-commit install"]
    
    PreCommit --> PytestRun["pytest tests/"]
    
    PytestRun --> CpuSimTest["pytest -m 'not slow and not gpu_sim'"]
    PytestRun --> GpuSimTest["pytest -m 'not slow and gpu_sim'"]
    
    CpuSimTest --> BuildDist["python -m build -s -w"]
    GpuSimTest --> BuildDist
    
    BuildDist --> TwineUpload["python -m twine upload dist/*"]
```
Sources:
- [CONTRIBUTING.md:13-46]()
- [CONTRIBUTING.md:61-74]()

---

# Page: Package Structure and Configuration

# Package Structure and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/publish-to-pypi.yml](.github/workflows/publish-to-pypi.yml)
- [.readthedocs.yaml](.readthedocs.yaml)
- [docker/Dockerfile](docker/Dockerfile)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/_static/version_switcher.json](docs/source/_static/version_switcher.json)
- [docs/source/conf.py](docs/source/conf.py)
- [docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/fps_num_envs_state.png](docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/fps_num_envs_state.png)
- [docs/source/user_guide/reinforcement_learning/baselines.md](docs/source/user_guide/reinforcement_learning/baselines.md)
- [docs/source/user_guide/reinforcement_learning/index.md](docs/source/user_guide/reinforcement_learning/index.md)
- [examples/baselines/README.md](examples/baselines/README.md)
- [examples/baselines/tdmpc2/environment.yaml](examples/baselines/tdmpc2/environment.yaml)
- [mani_skill/__init__.py](mani_skill/__init__.py)
- [setup.py](setup.py)
- [tests/test_replay_trajectory.py](tests/test_replay_trajectory.py)

</details>



This section provides a comprehensive technical overview of the ManiSkill Python package layout, its key configuration paths, versioning scheme including nightly builds, documentation generation pipeline, and CI/publishing workflows. The intent is to clarify the internal organization and setup of the ManiSkill codebase so developers can efficiently navigate, configure, and extend the system.

---

## 1. ManiSkill Python Package Layout

The ManiSkill package is organized as a standard Python package with the root code under the `mani_skill` directory. The package root is dynamically determined at runtime via the `__init__.py` module:

```python
PACKAGE_DIR = Path(__file__).parent.resolve()
PACKAGE_ASSET_DIR = PACKAGE_DIR / "assets"
```

Here:
- `PACKAGE_DIR` points to the root `mani_skill` directory on the filesystem.
- `PACKAGE_ASSET_DIR` references the `assets` subdirectory inside the package, which contains built-in resources like 3D models, textures, and task files.

To manage user-modifiable or downloaded content outside the package, two additional key directories are defined:

```python
ASSET_DIR = Path(
    os.path.join(
        os.getenv("MS_ASSET_DIR", os.path.join(os.path.expanduser("~"), ".maniskill")),
        "data",
    )
)
DEMO_DIR = Path(
    os.path.join(
        os.getenv("MS_ASSET_DIR", os.path.join(os.path.expanduser("~"), ".maniskill")),
        "demos",
    )
)
```

- `ASSET_DIR` points to the directory where external data assets (e.g., downloaded objects or environments) are stored. It defaults to `~/.maniskill/data` but can be overridden by the environment variable `MS_ASSET_DIR`.
- `DEMO_DIR` points to where demonstration data (skill demos, trajectories) are saved. It defaults to `~/.maniskill/demos` but similarly supports `MS_ASSET_DIR` for customization.

This separation ensures that core package assets remain unchanged, while user-generated or downloaded data resides in configurable external locations.

### Directory Structure Diagram

```mermaid
flowchart TD
    A["mani_skill/__init__.py"]
    B["PACKAGE_DIR (mani_skill/)"]
    C["PACKAGE_ASSET_DIR (mani_skill/assets/)"]
    D["ASSET_DIR (~/.maniskill/data or MS_ASSET_DIR/data)"]
    E["DEMO_DIR (~/.maniskill/demos or MS_ASSET_DIR/demos)"]

    A --> B
    B --> C
    B -. "used by __init__.py" -. D
    B -. "used by __init__.py" -. E
```

Sources: `[mani_skill/__init__.py:1-35]()`

---

## 2. Versioning and Building the Package

### Version Constants

The package version is centrally specified in two places:

- In `mani_skill/__init__.py` as:

```python
__version__ = "3.0.1"
```

- In `setup.py` also defining `__version__` as `"3.0.1"` to ensure consistent versioning between package metadata and runtime:

```python
__version__ = "3.0.1"
```

### Nightly Builds

For experimental or development releases, a _nightly_ version format is supported, automatically generating a timestamp-based version string during build time:

```python
def get_nightly_version():
    today = date.today()
    now = datetime.datetime.now()
    timing = f"{now.hour:02d}{now.minute:02d}"
    return f"{today.year}.{today.month}.{today.day}.{timing}"
```

This produces version strings like:
`2024.6.10.1745` indicating a build on June 10, 2024, at 17:45.

During the install or build process in `setup.py`, the chosen package name controls whether a stable or nightly build is produced:

```python
args, unknown = parse_args(argv)
name = args.package_name
is_nightly = name == "mani_skill-nightly"

if is_nightly:
    version = get_nightly_version()
else:
    version = get_package_version()
```

Thus, the setup script can build:

- `mani_skill` with stable versioning (e.g., 3.0.1)
- `mani_skill-nightly` with the dynamic nightly version

### Dependencies and Package Data

The `setup.py` script also defines required dependencies (e.g., `numpy`, `gymnasium`, `sapien`, `pytorch_kinematics`) with version constraints, platform-specific package requirements, and package data inclusion:

```python
install_requires = [
    "numpy>=1.22",
    "scipy",
    "dacite",
    "gymnasium>=0.29.1",
    # ...
]

package_data={
    "mani_skill": ["assets/**", "envs/**/*", "utils/**/*"],
    "warp_maniskill.warp": ["native/*", "native/nanovdb/*"],
}
```

Sources: `[setup.py:1-140]()`, `[mani_skill/__init__.py:6-6]()`

### High-Level Build Flow Diagram

```mermaid
flowchart TD
    A["User runs setup.py"] --> B{"parse_args(argv)"}
    B -- "mani_skill" --> C["get_package_version()"]
    B -- "mani_skill-nightly" --> D["get_nightly_version()"]
    C & D --> E["setup() execution"]
    E --> F["get_dependencies()"]
    F --> G["Build wheel or sdist"]
    G --> H["PyPI or local installation"]
```

Sources: `[setup.py:59-137]()`

---

## 3. Documentation Generation Pipeline

The ManiSkill documentation is generated using [Sphinx](https://www.sphinx-doc.org/) alongside the `autoapi` extension for automatic API reference extraction.

### Source Configuration (`conf.py`)

The configuration script `docs/source/conf.py` injects the ManiSkill package path into `sys.path`:

```python
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "../../mani_skill"))
import mani_skill
__version__ = mani_skill.__version__
```

Key configuration options for AutoAPI include:

```python
autoapi_type = "python"
autoapi_dirs = ["../../mani_skill/"]
autoapi_options =  ['members', 'undoc-members', 'private-members', 'show-inheritance', 'show-module-summary', 'special-members', 'imported-members']
autoapi_ignore = [
    "*/mani_skill/utils/scene_builder/*.py",
    "*/mani_skill/agents/robots/*.py",
    "*/mani_skill/examples/*.py",
    "*/mani_skill/render/*.py",
    "*/mani_skill/sensors/depth_camera.py",
]
autoapi_keep_files = True
autoapi_root = "api"
autoapi_member_order = "groupwise"
```

### Version Switcher

A JSON file `docs/source/_static/version_switcher.json` defines available documentation versions for rendering the version selector widget on the documentation site. ReadTheDocs configuration is handled via `[.readthedocs.yaml]()`.

Sources: `[docs/source/conf.py:1-111]()`, `[docs/source/_static/version_switcher.json:1-12]`, `[.readthedocs.yaml:1-18]()`

### Documentation Build Flow Diagram

```mermaid
flowchart TD
    A["docs/source/conf.py"] --> B["Sphinx doc build process"]
    B --> C["sys.path.insert loads mani_skill"]
    B --> D["autoapi.extension parses source directories"]
    D --> E["Generate API pages under autoapi_root"]
    B --> F["Render MyST markdown files"]
    E & F --> G["HTML output generation"]
```

Sources: `[docs/source/conf.py:15-111]()`

---

## 4. CI Workflows and Release Automation

ManiSkill uses GitHub Actions workflows to automate release distribution and packaging. Specifically, `.github/workflows/publish-to-pypi.yml` defines the release pipeline triggered upon the publication of a new GitHub release tag:

```yaml
on:
  release:
      types: [published]
```

The workflow runs on `ubuntu-latest`, sets up Python 3.9, installs `pypa/build`, builds source tarballs and binary wheels, and publishes them to PyPI using trusted publishing tokens.

Sources: `[.github/workflows/publish-to-pypi.yml:1-35]()`

### CI Workflow Diagram

```mermaid
flowchart TD
    A["GitHub Release Published"] --> B["publish-to-pypi.yml workflow triggered"]
    B --> C["Setup Python 3.9"]
    C --> D["Install pypa/build"]
    D --> E["python3 -m build --sdist --wheel"]
    E --> F["pypa/gh-action-pypi-publish"]
    F --> G["Upload artifacts to PyPI"]
```

Sources: `[.github/workflows/publish-to-pypi.yml:1-35]()`

---

## 5. Summary Table of Key Path Constants and Versions

| Constant | Description | Default / Example |
|---|---|---|
| `PACKAGE_DIR` | Root path of the `mani_skill` package | `Path(__file__).parent.resolve()` |
| `PACKAGE_ASSET_DIR` | Path to built-in package assets | `PACKAGE_DIR / "assets"` |
| `ASSET_DIR` | User-level external asset directory | `~/.maniskill/data` or `$MS_ASSET_DIR/data` |
| `DEMO_DIR` | User-level demonstration data directory | `~/.maniskill/demos` or `$MS_ASSET_DIR/demos` |
| `__version__` | Stable package version string | `"3.0.1"` |
| Nightly version | Dynamic version string for nightly builds | `YYYY.M.D.HHMM`, e.g., `"2024.6.10.1745"` |

Sources: `[mani_skill/__init__.py:1-35]()`, `[setup.py:9-22]()`

---

## 6. Illustrative Mapping: From Natural Language Concept to Code Entity

### Diagram: System Components and Corresponding Code Entities

```mermaid
flowchart TB
    subgraph NaturalLanguage["Natural Language Concepts"]
    NL1["Package Built-in Assets"]
    NL2["User External Data"]
    NL3["Nightly Versioning Logic"]
    NL4["Documentation Auto-API"]
    end

    subgraph CodeEntities["Code Entities and Files"]
    CE1["PACKAGE_ASSET_DIR in mani_skill/__init__.py"]
    CE2["ASSET_DIR and DEMO_DIR in mani_skill/__init__.py"]
    CE3["get_nightly_version() in setup.py"]
    CE4["autoapi_dirs in docs/source/conf.py"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
```

Sources: `[mani_skill/__init__.py:1-35]`, `[setup.py:17-22]`, `[docs/source/conf.py:92-94]()`

### Diagram: High-Level Data Flow from Setup to Runtime

```mermaid
flowchart LR
    A["setup.py"] -->|calls| B["get_dependencies()"]
    A -->|parses| C["parse_args()"]
    C -->|determines| D["__version__ or get_nightly_version()"]
    E["mani_skill/__init__.py"] -->|defines| F["PACKAGE_DIR & ASSET_DIR"]
    F -->|resolved via| G["MS_ASSET_DIR env var"]
    G --> H["Runtime asset loading"]
```

Sources: `[setup.py:28-68]`, `[mani_skill/__init__.py:1-35]()`

---

# Page: Core Simulation Architecture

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

# Page: BaseEnv and ManiSkillScene

# BaseEnv and ManiSkillScene

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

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



This page provides a comprehensive technical overview of two foundational classes in ManiSkill's simulation architecture: `BaseEnv` and `ManiSkillScene`. These classes establish the Gymnasium-compliant simulation environment, orchestrate physics execution across CPU and GPU backends, and manage parallel sub-scenes, sensors, reward structures, control schemes, and configuration parameters.

---

## 1. BaseEnv: The Gymnasium-Compatible Environment Base Class

`BaseEnv` inherits from `gym.Env` and serves as the primary superclass for all ManiSkill task environments (`mani_skill/envs/sapien_env.py:45-114`()). It unifies single-environment CPU execution and massively parallelized GPU simulation behind a standard Gymnasium interface.

### Key Responsibilities and Parameters
The constructor (`mani_skill/envs/sapien_env.py:45-114`()) accepts several configuration arguments:
- `num_envs` (`int`): Number of parallel environments. If `num_envs == 1`, a CPU simulation backend is initialized; if greater than 1, GPU-parallelized sub-scenes are created.
- `obs_mode` (`str`): Observation mode (e.g., `"state"`, `"state_dict"`, `"rgbd"`, `"pointcloud"`, `"none"`).
- `reward_mode` (`str`): Reward mode (`"dense"`, `"normalized_dense"`, `"sparse"`, `"none"`).
- `control_mode` (`str`): Action interpretation mode for robot agents (`"*"` yields a dictionary space across all registered controllers).
- `sim_backend` (`str`): Simulation backend selection (`"auto"`, `"physx_cpu"`, `"physx_cuda"`, or specific GPU indices like `"physx_cuda:0"`).
- `render_backend` (`str`): Rendering backend (`"gpu"`, `"cpu"`, `"none"`, or device strings).
- `robot_uids` (`Union[str, BaseAgent, list]`): Robot agents instantiated in the scene.
- `sim_config` (`Union[SimConfig, dict]`): Simulation overrides.

Sources: `mani_skill/envs/sapien_env.py:45-114`(), `mani_skill/utils/structs/types.py:77-95`()

---

## 2. ManiSkillScene: Multi-Scene Physics Manager

`ManiSkillScene` encapsulates one or more SAPIEN `sapien.Scene` instances, managing physical entities and synchronization across parallel environments (`mani_skill/envs/scene.py:42-124`()).

### Core Architecture
- **CPU Simulation**: Manages a single `sapien.Scene`.
- **GPU Simulation**: Manages a list of `sub_scenes` (`sapien.Scene`), arranged spatially with defined `spacing` offsets (`mani_skill/utils/structs/types.py:80-82`()).
- **Unified APIs**: Dispatches calls for object pose updates, velocities, drive targets, and GPU states transparently across all sub-scenes.
- **Views**: Exposes `actor_views` and `articulation_views` created via merging utilities to query and manipulate batched objects as a single entity (`mani_skill/envs/scene.py:87-90`()).

Sources: `mani_skill/envs/scene.py:42-124`(), `mani_skill/utils/structs/types.py:77-95`()

---

## 3. Environment Lifecycle

The lifecycle follows standard Gymnasium conventions with GPU-optimized extensions:

1. **Reset (`reset`)**: Invoked with optional seeds and re-configuration flags (`mani_skill/examples/demo_random_action.py:107-107`()). Re-loads scenes if `reconfiguration_freq` is triggered, seeds episode random number generators (`BatchedRNG`), and allocates observation tensors.
2. **Step (`step`)**: Executes control actions by passing them through the agent controllers, stepping the PhysX simulation `sim_freq / control_freq` times, fetching sensor and rigid-body states, evaluating task rewards, and checking termination/truncation criteria (`mani_skill/examples/demo_random_action.py:116-121`()).
3. **Render (`render`)**: Renders human-viewable GUI windows or camera image buffers based on `render_mode` and `can_render()` checks (`mani_skill/envs/scene.py:125-128`(), `mani_skill/render/utils.py:7-14`()).
4. **Close (`close`)**: Cleans up SAPIEN simulation resources, actors, and sensors (`mani_skill/examples/demo_random_action.py:128-128`()).

Sources: `mani_skill/envs/sapien_env.py`(), `mani_skill/envs/scene.py:125-128`(), `mani_skill/examples/demo_random_action.py:107-128`(), `mani_skill/render/utils.py:7-14`()

---

## 4. Observation, Reward, and Control Modes

### Observation Modes (`obs_mode`)
`BaseEnv` configures sensors automatically based on `obs_mode`:
- Low-dimensional states (`"state"`, `"state_dict"`, `"none"`).
- Sensor data streams (`"sensor_data"`).
- Visual modalities (`"rgb"`, `"depth"`, `"segmentation"`, `"rgbd"`, `"pointcloud"`).

### Reward Modes (`reward_mode`)
- `"dense"` / `"normalized_dense"`: Detailed shaping rewards.
- `"sparse"`: Binary task completion signals.
- `"none"`: Zero reward.

### Control Modes (`control_mode`)
- Maps continuous or discrete action spaces to joint targets, velocity commands, or end-effector poses via the robot agent's controllers.

Sources: `mani_skill/envs/sapien_env.py:45-114`()

---

## 5. Simulation Backends and Configuration Types

Simulation and rendering devices are managed by `BackendInfo` (`mani_skill/envs/utils/system/backend.py:15-26`()), while global physics configurations are structured through dataclasses (`mani_skill/utils/structs/types.py:12-95`()):

| Dataclass | File Location | Key Parameters |
| :--- | :--- | :--- |
| `SimConfig` | `mani_skill/utils/structs/types.py:77-95`() | `spacing`, `sim_freq`, `control_freq`, `gpu_memory_config`, `scene_config` |
| `GPUMemoryConfig` | `mani_skill/utils/structs/types.py:12-34`() | `temp_buffer_capacity`, `max_rigid_contact_count`, `heap_capacity` |
| `SceneConfig` | `mani_skill/utils/structs/types.py:37-56`() | `gravity`, `solver_position_iterations`, `enable_pcm`, `enable_tgs` |
| `BackendInfo` | `mani_skill/envs/utils/system/backend.py:15-26`() | `device`, `sim_device`, `sim_backend`, `render_device`, `render_backend` |

Sources: `mani_skill/envs/utils/system/backend.py:15-26`(), `mani_skill/utils/structs/types.py:12-95`()

---

## 6. Architecture Mapping: Natural Language to Code Entities

The following diagram associates high-level environment concepts with their concrete code implementations in ManiSkill.

```mermaid
flowchart TD
    sub5["Natural_Language_Space"]
    sub6["Code_Entity_Space"]

    sub5 -->|BaseEnv_Class| sub6
    sub5 -->|Physics_Manager| sub6
    sub5 -->|Backend_Config| sub6
    sub5 -->|Sim_Parameters| sub6

    sub6 --> BaseEnvCode["BaseEnv (mani_skill.envs.sapien_env:BaseEnv)"]
    sub6 --> SceneCode["ManiSkillScene (mani_skill.envs.scene:ManiSkillScene)"]
    sub6 --> BackendCode["BackendInfo (mani_skill.envs.utils.system.backend:BackendInfo)"]
    sub6 --> SimConfigCode["SimConfig (mani_skill.utils.structs.types:SimConfig)"]
```
Sources: `mani_skill/envs/sapien_env.py:45-114`(), `mani_skill/envs/scene.py:42-124`(), `mani_skill/envs/utils/system/backend.py:15-26`(), `mani_skill/utils/structs/types.py:77-95`()

---

## 7. Data Flow and Execution Sequence

The diagram below outlines the runtime data flow between `BaseEnv`, `ManiSkillScene`, PhysX, and user scripts during an environment step.

```mermaid
sequenceDiagram
    title "Environment Step Execution Flow"
    participant User as "UserProgram"
    participant BaseEnv as "BaseEnv"
    participant Scene as "ManiSkillScene"
    participant PhysX as "PhysxSystem"

    User->>BaseEnv: "env.step(action)"
    BaseEnv->>Scene: "Update Agent Controllers & Targets"
    Scene->>PhysX: "Step Physics Simulation (sub-steps)"
    PhysX-->>Scene: "Fetch Updated Poses & Contacts"
    Scene-->>BaseEnv: "Synchronize Tensors"
    BaseEnv->>BaseEnv: "Compute Reward & Observations"
    BaseEnv-->>User: "obs, reward, terminated, truncated, info"
```
Sources: `mani_skill/envs/sapien_env.py`(), `mani_skill/envs/scene.py:42-124`(), `mani_skill/examples/demo_random_action.py:116-121`()

---

# Page: Physics Object Wrappers (Actor, Articulation, Link, Pose)

# Physics Object Wrappers (Actor, Articulation, Link, Pose)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/tutorials/custom_tasks/advanced.md](docs/source/user_guide/tutorials/custom_tasks/advanced.md)
- [mani_skill/agents/robots/allegro_hand/allegro.py](mani_skill/agents/robots/allegro_hand/allegro.py)
- [mani_skill/agents/robots/dclaw/dclaw.py](mani_skill/agents/robots/dclaw/dclaw.py)
- [mani_skill/agents/robots/trifingerpro/trifingerpro.py](mani_skill/agents/robots/trifingerpro/trifingerpro.py)
- [mani_skill/utils/common.py](mani_skill/utils/common.py)
- [mani_skill/utils/structs/actor.py](mani_skill/utils/structs/actor.py)
- [mani_skill/utils/structs/articulation.py](mani_skill/utils/structs/articulation.py)
- [mani_skill/utils/structs/articulation_joint.py](mani_skill/utils/structs/articulation_joint.py)
- [mani_skill/utils/structs/base.py](mani_skill/utils/structs/base.py)
- [mani_skill/utils/structs/link.py](mani_skill/utils/structs/link.py)
- [mani_skill/utils/structs/pose.py](mani_skill/utils/structs/pose.py)
- [tests/structs/test_actor.py](tests/structs/test_actor.py)
- [tests/structs/test_link.py](tests/structs/test_link.py)

</details>



This page details the batched wrapper classes in ManiSkill for SAPIEN PhysX objects: `Articulation`, `Actor`, `Link`, `ArticulationJoint`, and `Pose`. These wrappers enable efficient management and interaction with physics objects across multiple parallel simulation environments, especially in GPU-accelerated simulations. We will cover the merge pattern for handling heterogeneous parallel environments, state get/set APIs, and contact force queries.

## BaseStruct and Batched Operations

At the core of ManiSkill's physics object wrappers is the `BaseStruct` class [mani_skill/utils/structs/base.py:22-25](). This generic dataclass provides a foundation for managing lists of SAPIEN objects (`_objs`) across different sub-scenes (`_scene_idxs`) within a `ManiSkillScene`. All wrapper classes inherit from `BaseStruct` or its derivatives, enabling common functionalities like device management and object hashing.

The key idea behind these wrappers is to provide a unified, batched interface to SAPIEN PhysX objects. Instead of interacting with individual SAPIEN objects for each parallel environment, users interact with a single wrapper object that internally manages a list of corresponding SAPIEN objects. This design is crucial for performance in GPU-accelerated simulations, where operations are most efficient when performed on large batches of data.

### `BaseStruct` Core Attributes

*   `_objs`: A list of underlying SAPIEN objects of type `T` managed by the struct [mani_skill/utils/structs/base.py:27-28]().
*   `_scene_idxs`: A `torch.Tensor` indicating which sub-scene each object in `_objs` belongs to [mani_skill/utils/structs/base.py:29-30]().
*   `scene`: The `ManiSkillScene` instance managing the sub-scenes [mani_skill/utils/structs/base.py:31-32]().
*   `device`: The `torch.device` (CPU or GPU) where computations for this struct should occur [mani_skill/utils/structs/base.py:55-57]().

### `PhysxRigidBodyComponentStruct`

`PhysxRigidBodyComponentStruct` [mani_skill/utils/structs/base.py:93-97]() extends `BaseStruct` for objects that have a `physx.PhysxRigidBodyComponent`, such as `Actor` and `Link`. It adds capabilities for querying contact forces and managing GPU-specific body data.

*   `_bodies`: A list of `physx.PhysxRigidBaseComponent` instances [mani_skill/utils/structs/base.py:70]().
*   `_body_data_name`: The name of the CUDA rigid body data buffer in the PhysX system (e.g., `"cuda_rigid_body_data"`) [mani_skill/utils/structs/base.py:95]().
*   `_body_data_index`: A `torch.Tensor` storing the GPU pose indices for each managed body [mani_skill/utils/structs/base.py:103-110]().

#### Contact Force Queries

`PhysxRigidBodyComponentStruct` provides methods to query net contact forces and impulses:
*   `get_net_contact_forces()`: Returns the net contact force vector (shape `(N, 3)`) for each environment [mani_skill/utils/structs/base.py:120-126]().
*   `get_net_contact_impulses()`: Returns the net contact impulse vector (shape `(N, 3)`) for each environment [mani_skill/utils/structs/base.py:128-144]().

These methods abstract away the differences between CPU and GPU contact query mechanisms, providing a unified interface. On GPU, it uses `physx.PhysxGpuContactBodyImpulseQuery` [mani_skill/utils/structs/base.py:117-118](). On CPU, it uses `sapien_utils.get_cpu_actor_contacts` and `sapien_utils.compute_total_impulse` [mani_skill/utils/structs/base.py:138-144]().

Sources:
- [mani_skill/utils/structs/base.py:22-144]()

## Pose

The `Pose` class [mani_skill/utils/structs/pose.py:38-91]() is a wrapper around `sapien.Pose` that supports batched operations. It stores position (`p`) and quaternion (`q`) data as `torch.Tensor`s, always with a batch dimension.

### Pose Creation

`Pose` objects can be created in several ways:
*   `Pose.create_from_pq(p, q)`: Creates a pose from position `p` (shape `(N, 3)`) and quaternion `q` (shape `(N, 4)`) [mani_skill/utils/structs/pose.py:96-127](). It handles automatic batch dimension repetition if one of `p` or `q` has a batch size of 1.
*   `Pose.create(pose_data)`: A general factory method that accepts `sapien.Pose`, another `Pose` object, a list of `sapien.Pose` objects, or a raw tensor of shape `(N, 7)` or `(7,)` [mani_skill/utils/structs/pose.py:130-163]().

### Pose Attributes and Operations

*   `raw_pose`: The underlying `torch.Tensor` of shape `(N, 7)` storing `[p_x, p_y, p_z, q_w, q_x, q_y, q_z]` [mani_skill/utils/structs/pose.py:93]().
*   `p`: Position vector (shape `(N, 3)`) [mani_skill/utils/structs/pose.py:188-190]().
*   `q`: Quaternion vector (shape `(N, 4)`) [mani_skill/utils/structs/pose.py:192-194]().
*   `to(device)`: Moves the pose data to a specified device [mani_skill/utils/structs/pose.py:181-186]().

### Diagram: Pose Class Structure

```mermaid
classDiagram
    direction LR
    class Pose {
        +raw_pose: torch.Tensor (N, 7)
        +device: Device
        +create_from_pq(p, q)
        +create(pose_data)
        +to(device)
    }
    class Array {
        <<type>>
    }
    class sapien.Pose {
        +p: np.ndarray
        +q: np.ndarray
    }
    class torch.Tensor {
        <<type>>
    }

    Pose --> torch.Tensor : raw_pose
    Pose ..> Array : create_from_pq(p, q)
    Pose ..> sapien.Pose : create(pose_data)
    Pose ..> Pose : create(pose_data)
    Pose ..> torch.Tensor : create(pose_data)
```
Sources:
- [mani_skill/utils/structs/pose.py:38-186]()

## Actor

The `Actor` class [mani_skill/utils/structs/actor.py:24-32]() wraps `sapien.Entity` objects, providing a batched interface for managing their properties and states. It also incorporates useful properties from `PhysxRigidDynamicComponent`.

### Actor Creation and Merging

*   `Actor.create_from_entities(entities, scene, scene_idxs, shared_name)`: Creates an `Actor` object from a list of `sapien.Entity` instances [mani_skill/utils/structs/actor.py:58-97](). It automatically determines the `px_body_type` (static, kinematic, dynamic) based on the underlying PhysX components.
*   `Actor.merge(actors, name)`: This is a crucial feature for handling heterogeneous environments. It combines multiple `Actor` objects into a single `Actor` view [mani_skill/utils/structs/actor.py:100-126](). This allows users to interact with a collection of different actors (e.g., different objects in different parallel environments) as if they were a single batched actor. The merged actor's properties (like `pose`) will return batched data corresponding to all the underlying actors.

### Actor Attributes and State Management

*   `px_body_type`: Indicates if the actor is "kinematic", "static", or "dynamic" [mani_skill/utils/structs/actor.py:34]().
*   `initial_pose`: The pose of the actor when it was initially created, useful for resets [mani_skill/utils/structs/actor.py:37-42]().
*   `name`: The name of the actor [mani_skill/utils/structs/actor.py:43]().
*   `merged`: A boolean indicating if this actor is a merged view of other actors [mani_skill/utils/structs/actor.py:45-46]().
*   `get_state()`: Returns a concatenated tensor of pose, linear velocity, and angular velocity (shape `(N, 13)`) [mani_skill/utils/structs/actor.py:132-141]().
*   `set_state(state, env_idx)`: Sets the full state of the actor. For GPU simulation, it handles `_reset_mask` to apply state changes only to specified environments [mani_skill/utils/structs/actor.py:142-161]().

### Diagram: Actor Class Structure

```mermaid
classDiagram
    direction LR
    class Actor {
        +px_body_type: Literal
        +hidden: bool
        +initial_pose: Pose
        +name: str
        +merged: bool
        +create_from_entities(entities, scene, scene_idxs, shared_name)
        +merge(actors, name)
        +get_state()
        +set_state(state, env_idx)
    }
    class PhysxRigidBodyComponentStruct {
        +get_net_contact_forces()
        +get_net_contact_impulses()
    }
    class sapien.Entity {
        <<SAPIEN Object>>
    }
    class ManiSkillScene {
        <<ManiSkill Object>>
    }
    class Pose {
        <<ManiSkill Object>>
    }

    Actor --|> PhysxRigidBodyComponentStruct
    Actor "1" *-- "N" sapien.Entity : _objs
    Actor "1" *-- "1" ManiSkillScene : scene
    Actor "1" *-- "1" Pose : initial_pose
```
Sources:
- [mani_skill/utils/structs/actor.py:24-171]()
- [mani_skill/utils/structs/base.py:92-144]()

## Articulation

The `Articulation` class [mani_skill/utils/structs/articulation.py:27-31]() wraps `physx.PhysxArticulation` objects, providing a batched interface for articulated robots and objects. It manages links, joints, and their states.

### Articulation Creation and Merging

*   `Articulation.create_from_physx_articulations(physx_articulations, scene, scene_idxs, _merged, _process_links)`: Creates an `Articulation` object from a list of `physx.PhysxArticulation` instances [mani_skill/utils/structs/articulation.py:81-111](). This method expects all provided articulations to be of the same type.
*   `Articulation.merge(articulations, name)`: Similar to `Actor.merge`, this function allows combining multiple `Articulation` objects into a single view. When merging, properties like `qpos` and `qvel` are padded to the maximum DOF across all merged articulations.

### Articulation Attributes and State Management

*   `links`: A list of `Link` objects belonging to this articulation [mani_skill/utils/structs/articulation.py:33-34]().
*   `links_map`: A dictionary mapping link names to `Link` objects [mani_skill/utils/structs/articulation.py:35-36]().
*   `root`: The root `Link` object of the articulation [mani_skill/utils/structs/articulation.py:37-38]().
*   `joints`: A list of `ArticulationJoint` objects [mani_skill/utils/structs/articulation.py:39-40]().
*   `joints_map`: A dictionary mapping joint names to `ArticulationJoint` objects [mani_skill/utils/structs/articulation.py:41-42]().
*   `active_joints`: A list of active `ArticulationJoint` objects [mani_skill/utils/structs/articulation.py:43-44]().
*   `active_joints_map`: A dictionary mapping active joint names to `ArticulationJoint` objects [mani_skill/utils/structs/articulation.py:45-46]().
*   `name`: The name of the articulation [mani_skill/utils/structs/articulation.py:48-49]().
*   `initial_pose`: The initial pose of the articulation [mani_skill/utils/structs/articulation.py:50-51]().
*   `merged`: A boolean indicating if this articulation is a merged view [mani_skill/utils/structs/articulation.py:53-61]().

### Diagram: Articulation Class Structure

```mermaid
classDiagram
    direction LR
    class Articulation {
        +links: list<Link>
        +links_map: dict<str, Link>
        +root: Link
        +joints: list<ArticulationJoint>
        +joints_map: dict<str, ArticulationJoint>
        +active_joints: list<ArticulationJoint>
        +active_joints_map: dict<str, ArticulationJoint>
        +name: str
        +initial_pose: Pose
        +merged: bool
        +create_from_physx_articulations(physx_articulations, scene, scene_idxs, _merged, _process_links)
    }
    class BaseStruct {
        <<abstract>>
    }
    class physx.PhysxArticulation {
        <<SAPIEN Object>>
    }
    class ManiSkillScene {
        <<ManiSkill Object>>
    }
    class Link {
        <<ManiSkill Object>>
    }
    class ArticulationJoint {
        <<ManiSkill Object>>
    }
    class Pose {
        <<ManiSkill Object>>
    }

    Articulation --|> BaseStruct
    Articulation "1" *-- "N" physx.PhysxArticulation : _objs
    Articulation "1" *-- "1" ManiSkillScene : scene
    Articulation "1" *-- "N" Link : links
    Articulation "1" *-- "N" ArticulationJoint : joints
    Articulation "1" *-- "1" Pose : initial_pose
```
Sources:
- [mani_skill/utils/structs/articulation.py:27-111]()

## Link

The `Link` class [mani_skill/utils/structs/link.py:26-30]() wraps `physx.PhysxArticulationLinkComponent` objects, representing individual links within an articulation.

### Link Creation and Merging

*   `Link.create(physx_links, scene, scene_idxs)`: Creates a `Link` object from a list of `physx.PhysxArticulationLinkComponent` instances [mani_skill/utils/structs/link.py:58-75]().
*   `Link.merge(links, name)`: Merges multiple `Link` objects into a single `Link` view [mani_skill/utils/structs/link.py:77-119](). This is particularly useful for accessing properties of specific links across different articulations, especially when those articulations have varying structures. When links are merged, a corresponding merged `ArticulationJoint` object is also created if the links are not root links [mani_skill/utils/structs/link.py:100-115]().

### Link Attributes and Properties

*   `articulation`: The parent `Articulation` object (can be `None` if merged) [mani_skill/utils/structs/link.py:31-34]().
*   `name`: The name of the link [mani_skill/utils/structs/link.py:36]().
*   `joint`: The `ArticulationJoint` of which this link is a child (can be `None` if merged) [mani_skill/utils/structs/link.py:38-40]().
*   `meshes`: A dictionary mapping user-defined mesh group names to `trimesh.Trimesh` objects [mani_skill/utils/structs/link.py:41-44]().
*   `merged`: A boolean indicating if this link is a merged view [mani_skill/utils/structs/link.py:46-47]().
*   `render_shapes`: Returns a list of render shapes for each managed link [mani_skill/utils/structs/link.py:125-136]().
*   `get_visual_meshes()`: Returns the visual meshes of the link [mani_skill/utils/structs/link.py:138-152]().
*   `generate_mesh(filter, mesh_name)`: Generates and caches `trimesh.Trimesh` objects for the link based on a filter function [mani_skill/utils/structs/link.py:154-177]().

Sources:
- [mani_skill/utils/structs/link.py:26-177]()

## ArticulationJoint

The `ArticulationJoint` class [mani_skill/utils/structs/articulation_joint.py:24-30]() wraps `physx.PhysxArticulationJoint` objects, representing joints within an articulation.

### ArticulationJoint Creation

*   `ArticulationJoint.create(physx_joints, physx_articulations, scene, scene_idxs, joint_index, active_joint_index)`: Creates an `ArticulationJoint` object. It requires the underlying `physx.PhysxArticulationJoint` objects, their parent `physx.PhysxArticulation` objects, and their indices [mani_skill/utils/structs/articulation_joint.py:54-75]().

### ArticulationJoint Attributes and State Management

*   `index`: The index of this joint among all joints [mani_skill/utils/structs/articulation_joint.py:32-33]().
*   `active_index`: The index of this joint amongst the active joints [mani_skill/utils/structs/articulation_joint.py:34-35]().
*   `articulation`: The parent `Articulation` object [mani_skill/utils/structs/articulation_joint.py:37]().
*   `child_link`, `parent_link`: The child and parent `Link` objects [mani_skill/utils/structs/articulation_joint.py:38-39]().
*   `name`: The name of the joint [mani_skill/utils/structs/articulation_joint.py:40]().
*   `qpos`, `qvel`: Batched joint position and velocity properties [mani_skill/utils/structs/articulation_joint.py:92-134]().
*   `set_drive_properties(stiffness, damping, force_limit, mode)`: Sets the drive properties for the joint [mani_skill/utils/structs/articulation_joint.py:187-196]().

Sources:
- [mani_skill/utils/structs/articulation_joint.py:24-196]()

## The Merge Pattern for Heterogeneous Parallel Environments

The `merge` class methods (`Actor.merge` [mani_skill/utils/structs/actor.py:100-126](), `Articulation.merge`, `Link.merge` [mani_skill/utils/structs/link.py:77-119]()) are a core feature of ManiSkill for handling heterogeneous parallel environments. This pattern allows a single wrapper object to manage a collection of underlying SAPIEN objects that might be different across parallel environments.

### Motivation

In GPU-accelerated simulation, it's common to run many environments in parallel. Often, these environments need to be diverse, for example, by having different objects, robot models, or scene layouts. However, directly managing a list of disparate SAPIEN objects can be cumbersome. The merge pattern addresses this by providing a unified interface.

Consider a task like `PickSingleYCB-v1`, where each parallel environment might feature a different YCB object. Instead of having a list of `Actor` objects, one for each environment, `Actor.merge` allows creating a single `Actor` object that represents all these diverse YCB objects.

### How it Works

1.  **Scene Masking**: When building a scene, objects can be selectively loaded into specific sub-scenes using `builder.set_scene_idxs([i])` [docs/source/user_guide/tutorials/custom_tasks/advanced.md:50](). This results in a list of SAPIEN objects, where each object might only exist in a subset of the parallel environments.
2.  **Merging**: The `merge` method takes a list of these wrapper objects (e.g., `list[Actor]`) and creates a new wrapper object (e.g., a single `Actor` instance) that internally manages all the underlying SAPIEN objects from the input list [mani_skill/utils/structs/actor.py:100-126]().
3.  **Unified Access**: The merged wrapper object then provides a single point of access for batched properties and methods.

Sources:
- [docs/source/user_guide/tutorials/custom_tasks/advanced.md:37-98]()
- [mani_skill/utils/structs/actor.py:100-126]()
- [mani_skill/utils/structs/link.py:77-119]()

## State Get/Set APIs

All wrapper classes provide `get_state()` and `set_state()` methods for convenient state management. These methods abstract away the underlying SAPIEN APIs and handle the batched nature of the wrappers.

### `Actor` State

*   `get_state()`: Returns a `torch.Tensor` of shape `(N, 13)` containing pose, linear velocity, and angular velocity for all `N` actors [mani_skill/utils/structs/actor.py:132-141]().
*   `set_state(state, env_idx=None)`: Sets the pose, linear velocity, and angular velocity. If `env_idx` is provided, the state is applied only to the specified environments using `scene._reset_mask` [mani_skill/utils/structs/actor.py:142-161]().

Sources:
- [mani_skill/utils/structs/actor.py:132-161]()

## Contact Force Queries

ManiSkill provides unified APIs for querying contact forces, both pairwise and net, across CPU and GPU simulations.

### Pair-wise Contact Forces

The `ManiSkillScene` object provides `get_pairwise_contact_forces(actor_1, actor_2)` [docs/source/user_guide/tutorials/custom_tasks/advanced.md:15]() to compute contact forces between two specified `Actor` or `Link` objects.

### Net Contact Forces

Net contact forces on a single body can be queried directly from `Actor` and `Articulation` objects:

*   `actor.get_net_contact_forces()`: Returns the net contact force vector (shape `(N, 3)`) on the actor [docs/source/user_guide/tutorials/custom_tasks/advanced.md:32]() via `PhysxRigidBodyComponentStruct` [mani_skill/utils/structs/base.py:120-126]().
*   `articulation.get_net_contact_forces(link_names)`: Returns net contact forces for specified links within the articulation [docs/source/user_guide/tutorials/custom_tasks/advanced.md:33]().

Sources:
- [docs/source/user_guide/tutorials/custom_tasks/advanced.md:5-34]()
- [mani_skill/utils/structs/base.py:120-144]()
- [mani_skill/utils/structs/articulation.py:432-450]()

---

# Page: Scene Building and Asset Loading

# Scene Building and Asset Loading

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mani_skill/utils/building/actors/__init__.py](mani_skill/utils/building/actors/__init__.py)
- [mani_skill/utils/building/actors/common.py](mani_skill/utils/building/actors/common.py)
- [mani_skill/utils/building/articulations/__init__.py](mani_skill/utils/building/articulations/__init__.py)
- [mani_skill/utils/building/articulations/partnet_mobility.py](mani_skill/utils/building/articulations/partnet_mobility.py)
- [mani_skill/utils/geometry/trimesh_utils.py](mani_skill/utils/geometry/trimesh_utils.py)
- [mani_skill/utils/scene_builder/registration.py](mani_skill/utils/scene_builder/registration.py)

</details>



This page details the mechanisms within ManiSkill for constructing simulation environments and loading various assets. It covers the core `SceneBuilder` class and its registration system, specialized builders for actors and articulations, primitive shape helpers, and utilities for loading common asset types like URDF, PartNet-Mobility articulations, YCB objects, and extracting trimesh geometry.

## Core Scene Building Concepts

ManiSkill environments are built upon `ManiSkillScene` [mani_skill/envs/scene.py:42-124]() which manages one or more SAPIEN `Scene` instances, especially for GPU-accelerated parallel simulations. To populate these scenes with objects, ManiSkill provides a set of builder classes.

### ActorBuilder

The `ActorBuilder` [mani_skill/utils/building/actor_builder.py:21-25]() class is a wrapper around SAPIEN's `ActorBuilder` that extends its functionality to support batched scene creation. It allows for flexible construction of `Actor` objects, which represent rigid bodies in the simulation.

Key features of `ActorBuilder`:
- **Batched Scene Support**: The `set_scene` [mani_skill/utils/building/actor_builder.py:39-41]() method associates the builder with a `ManiSkillScene`, enabling it to build actors across multiple sub-scenes in parallel.
- **Scene Indexing**: The `set_scene_idxs` [mani_skill/utils/building/actor_builder.py:43-52]() method allows specifying a subset of parallel scenes where the actor should be built.
- **Collision Shape Management**: Provides methods to add collision shapes (`add_box_collision`, `add_sphere_collision`, `add_capsule_collision`, `add_plane_collision`, `add_convex_collision_from_file`, etc.) and visual shapes (`add_box_visual`, `add_sphere_visual`, `add_visual_from_file`).
- **Building Actors**: Methods like `build` [mani_skill/utils/building/actor_builder.py:180-239](), `build_static`, and `build_kinematic` create batched `Actor` instances (`mani_skill.utils.structs.actor.Actor`) [mani_skill/utils/structs/actor.py:18-20]().

```mermaid
graph TD
    ManiSkillScene["ManiSkillScene"] -->|create_actor_builder| ActorBuilder["ActorBuilder"];
    ActorBuilder -->|set_scene| ActorBuilder;
    ActorBuilder -->|set_scene_idxs| ActorBuilder;
    ActorBuilder -->|build| BatchedActor["Actor (mani_skill.utils.structs.actor.Actor)"];
    BatchedActor -->|Contains| SapienActor0["sapien.Actor (Sub-scene 0)"];
    BatchedActor -->|Contains| SapienActor1["sapien.Actor (Sub-scene 1)"];
```
**Diagram: ActorBuilder Code Entity Flow**

Sources:
- [mani_skill/envs/scene.py:42-124]()
- [mani_skill/utils/building/actor_builder.py:21-25]()
- [mani_skill/utils/building/actor_builder.py:39-41]()
- [mani_skill/utils/building/actor_builder.py:43-52]()
- [mani_skill/utils/building/actor_builder.py:180-239]()
- [mani_skill/utils/structs/actor.py:18-20]()

### ArticulationBuilder

Similar to `ActorBuilder`, the `ArticulationBuilder` [mani_skill/utils/building/articulation_builder.py:23-25]() extends SAPIEN's articulation builder to handle batched articulation creation for robots and multi-part articulated objects.

Key features of `ArticulationBuilder`:
- **Batched Scene Support**: `set_scene` [mani_skill/utils/building/articulation_builder.py:33-35]() links the builder to a `ManiSkillScene`.
- **Scene Indexing**: `set_scene_idxs` [mani_skill/utils/building/articulation_builder.py:41-50]() specifies target sub-scene indices.
- **Link Builder**: `create_link_builder` [mani_skill/utils/building/articulation_builder.py:53-61]() defines hierarchical links and joints.
- **Building Articulations**: The `build` method [mani_skill/utils/building/articulation_builder.py:118-201]() produces batched `Articulation` objects wrapping SAPIEN `PhysxArticulation` instances.

Sources:
- [mani_skill/utils/building/articulation_builder.py:23-25]()
- [mani_skill/utils/building/articulation_builder.py:33-35]()
- [mani_skill/utils/building/articulation_builder.py:41-50]()
- [mani_skill/utils/building/articulation_builder.py:53-61]()
- [mani_skill/utils/building/articulation_builder.py:118-201]()

### SceneBuilder Base Class

The `SceneBuilder` [mani_skill/utils/scene_builder/__init__.py:1]() is an abstract base class that defines the interface for constructing and initializing scenes within ManiSkill environments.

Key methods:
- `__init__`: Initializes the builder with a `ManiSkillScene` and `BaseEnv` instance.
- `build()`: Abstract method responsible for adding static and dynamic objects to the scene during environment setup (`_load_scene`) [mani_skill/envs/sapien_env.py:290-300]().
- `initialize(env_idx: torch.Tensor)`: Abstract method responsible for resetting object poses and states for a batch of environments (`_initialize_episode`) [mani_skill/envs/sapien_env.py:302-309]().

Sources:
- [mani_skill/utils/scene_builder/__init__.py:1]()
- [mani_skill/envs/sapien_env.py:290-300]()
- [mani_skill/envs/sapien_env.py:302-309]()

---

## Asset Loaders, Datasets, and Primitives

### URDF Loaders and Articulation Datasets
`ManiSkillScene` provides `create_urdf_loader` [mani_skill/envs/scene.py:161-163]() to parse URDF files. For complex datasets like PartNet-Mobility, `get_partnet_mobility_builder` [mani_skill/utils/building/articulations/partnet_mobility.py:42-66]() loads preprocessed metadata (`_load_partnet_mobility_dataset` [mani_skill/utils/building/articulations/partnet_mobility.py:9-40]()), configures friction and collision shapes, and returns an `ArticulationBuilder`.

```python
# Example partnet-mobility builder retrieval
builder = get_partnet_mobility_builder(scene=scene, id="1001", fix_root_link=True)
```

Sources:
- [mani_skill/envs/scene.py:161-163]()
- [mani_skill/utils/building/articulations/partnet_mobility.py:9-40]()
- [mani_skill/utils/building/articulations/partnet_mobility.py:42-66]()

### Primitive Actor Helpers and YCB Dispatch
ManiSkill provides helper functions in `mani_skill/utils/building/actors/common.py` to instantiate primitive shapes and dataset objects via `get_actor_builder` [mani_skill/utils/building/actors/common.py:17-44]`:
- `build_cube(scene, half_size, color, name, body_type, ...)` [mani_skill/utils/building/actors/common.py:70-91]()
- `build_box(scene, half_sizes, color, name, body_type, ...)` [mani_skill/utils/building/actors/common.py:94-116]()
- `build_cylinder(scene, radius, half_length, color, name, ...)` [mani_skill/utils/building/actors/common.py:118-143]()
- `build_sphere(scene, radius, color, name, body_type, ...)` [mani_skill/utils/building/actors/common.py:145-166]()
- `build_red_white_target(scene, radius, thickness, name, ...)` [mani_skill/utils/building/actors/common.py:169-213]()
- `get_actor_builder(scene, id, add_collision, add_visual)` [mani_skill/utils/building/actors/common.py:17-44](): Dispatches dataset sources (e.g., `ycb:003_cracker_box`) to specialized dataset builders like `get_ycb_builder`.

Sources:
- [mani_skill/utils/building/actors/common.py:17-44]()
- [mani_skill/utils/building/actors/common.py:70-91]()
- [mani_skill/utils/building/actors/common.py:94-116]()
- [mani_skill/utils/building/actors/common.py:118-143]()
- [mani_skill/utils/building/actors/common.py:145-166]()
- [mani_skill/utils/building/actors/common.py:169-213]()

### Trimesh Utilities
The module `mani_skill/utils/geometry/trimesh_utils.py` provides utility functions for extracting and merging geometry into `trimesh.Trimesh` objects:
- `get_component_meshes(component)` [mani_skill/utils/geometry/trimesh_utils.py:10-43]() extracts collision meshes from a `physx.PhysxRigidBaseComponent`.
- `get_render_body_meshes(visual_body)` [mani_skill/utils/geometry/trimesh_utils.py:46-50]() extracts visual meshes.
- `merge_meshes(meshes)` [mani_skill/utils/geometry/trimesh_utils.py:93-104]() combines multiple `trimesh.Trimesh` objects into a single mesh.
- `get_component_mesh(component, to_world_frame)` [mani_skill/utils/geometry/trimesh_utils.py:106-113]() and `get_actor_visual_mesh(actor)` [mani_skill/utils/geometry/trimesh_utils.py:116-120]() wrap extraction and transformation.

Sources:
- [mani_skill/utils/geometry/trimesh_utils.py:10-43]()
- [mani_skill/utils/geometry/trimesh_utils.py:46-50]()
- [mani_skill/utils/geometry/trimesh_utils.py:93-104]()
- [mani_skill/utils/geometry/trimesh_utils.py:106-113]()
- [mani_skill/utils/geometry/trimesh_utils.py:116-120]()

---

## Scene Builder Registration System

ManiSkill uses a registration decorator and spec dataclass to manage `SceneBuilder` implementations.

- `SceneBuilderSpec` [mani_skill/utils/scene_builder/registration.py:8-13]() wraps the `scene_builder_cls` [mani_skill/utils/scene_builder/registration.py:12-12]`.
- `REGISTERED_SCENE_BUILDERS` [mani_skill/utils/scene_builder/registration.py:15-15]() stores registered builders keyed by string UIDs.
- `register_scene_builder(uid, override)` [mani_skill/utils/scene_builder/registration.py:18-42]() registers custom scene builder classes into ManiSkill.

```mermaid
graph TD
    SceneBuilderCls["SceneBuilder Subclass"] -->|register_scene_builder| RegisterFn["register_scene_builder(uid)"];
    RegisterFn -->|Instantiates| SceneBuilderSpec["SceneBuilderSpec"];
    SceneBuilderSpec -->|Stored in| RegistryDict["REGISTERED_SCENE_BUILDERS"];
    RegistryDict -->|UID Lookup| BaseEnv["BaseEnv / ManiSkillScene"];
```
**Diagram: Scene Builder Registration Code Entity Flow**

Sources:
- [mani_skill/utils/scene_builder/registration.py:8-13]()
- [mani_skill/utils/scene_builder/registration.py:15-15]()
- [mani_skill/utils/scene_builder/registration.py:18-42]()

---

# Page: Scene Builders: Tables, ReplicaCAD, AI2THOR, RoboCasa

# Scene Builders: Tables, ReplicaCAD, AI2THOR, RoboCasa

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png](docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png)
- [docs/source/user_guide/datasets/images/scene_examples.png](docs/source/user_guide/datasets/images/scene_examples.png)
- [docs/source/user_guide/datasets/scenes.md](docs/source/user_guide/datasets/scenes.md)
- [mani_skill/envs/scenes/base_env.py](mani_skill/envs/scenes/base_env.py)
- [mani_skill/envs/tasks/mobile_manipulation/__init__.py](mani_skill/envs/tasks/mobile_manipulation/__init__.py)
- [mani_skill/envs/tasks/mobile_manipulation/robocasa/__init__.py](mani_skill/envs/tasks/mobile_manipulation/robocasa/__init__.py)
- [mani_skill/utils/building/actors/ycb.py](mani_skill/utils/building/actors/ycb.py)
- [mani_skill/utils/download_asset.py](mani_skill/utils/download_asset.py)
- [mani_skill/utils/scene_builder/ai2thor/scene_builder.py](mani_skill/utils/scene_builder/ai2thor/scene_builder.py)
- [mani_skill/utils/scene_builder/ai2thor/variants.py](mani_skill/utils/scene_builder/ai2thor/variants.py)
- [mani_skill/utils/scene_builder/replicacad/autumn_field_puresky_4k.hdr](mani_skill/utils/scene_builder/replicacad/autumn_field_puresky_4k.hdr)
- [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py](mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py)
- [mani_skill/utils/scene_builder/replicacad/scene_builder.py](mani_skill/utils/scene_builder/replicacad/scene_builder.py)
- [mani_skill/utils/scene_builder/robocasa/scene_builder.py](mani_skill/utils/scene_builder/robocasa/scene_builder.py)
- [mani_skill/utils/scene_builder/scene_builder.py](mani_skill/utils/scene_builder/scene_builder.py)

</details>



This page documents the built-in scene builders available in ManiSkill: `TableSceneBuilder`, `ReplicaCADSceneBuilder`, `AI2THORSceneBuilder`, and `RoboCasaSceneBuilder`. It also covers the `SceneManipulationEnv` base class, which is designed for tasks in complex scenes, and explains concepts like `build_configs`, `init_configs`, and support for heterogeneous scenes.

## SceneManipulationEnv: Base for Complex Scene Tasks

The `SceneManipulationEnv` [mani_skill/envs/scenes/base_env.py:19-189]() serves as a foundational environment for simulating manipulation tasks within more intricate scenes. It is registered as `"SceneManipulation-v1"` [mani_skill/envs/scenes/base_env.py:19]() and provides a flexible framework for integrating various scene builders. While useful for exploration and visualization, this base environment itself does not define success/failure metrics or rewards.

Key features of `SceneManipulationEnv` include:
- **Robot Selection**: Supports `Panda` and `Fetch` robots, specified by `robot_uids` [mani_skill/envs/scenes/base_env.py:47]().
- **Scene Builder Integration**: Allows specifying a `scene_builder_cls` [mani_skill/envs/scenes/base_env.py:47]() which can be a string (referencing a registered scene builder) or a `SceneBuilder` class directly.
- **Reconfiguration Control**: The `reconfiguration_freq` parameter [mani_skill/envs/scenes/base_env.py:51]() controls how often the environment is reconfigured during resets. If `num_envs` is 1, it defaults to reconfiguring every reset; otherwise, it defaults to not reconfiguring.
- **Build and Init Configurations**: Accepts `build_config_idxs` [mani_skill/envs/scenes/base_env.py:48]() and `init_config_idxs` [mani_skill/envs/scenes/base_env.py:49]() to control which scene configurations are used during the build and initialization phases, respectively. These can be overridden during `reset` [mani_skill/envs/scenes/base_env.py:85-105]().

The environment's lifecycle methods interact with the chosen `SceneBuilder`:
- `_load_lighting`: If the scene builder handles its own lighting (`scene_builder.builds_lighting` [mani_skill/envs/scenes/base_env.py:108]()), ManiSkill's default lighting is skipped.
- `_load_agent`: The robot is loaded using the `robot_initial_pose` provided by the scene builder [mani_skill/envs/scenes/base_env.py:113-116]().
- `_load_scene`: Calls the scene builder's `build` method, potentially sampling `build_config_idxs` if not explicitly provided [mani_skill/envs/scenes/base_env.py:118-126]().
- `_initialize_episode`: Calls the scene builder's `initialize` method, potentially sampling `init_config_idxs` [mani_skill/envs/scenes/base_env.py:128-140]().

```mermaid
graph TD
    A["SceneManipulationEnv"] --> B{"__init__"};
    B -- "Instantiates" --> C["SceneBuilder"];
    A --> D["reset"];
    D -- "Calls" --> E["_set_episode_rng"];
    D -- "Handles build_config_idxs/init_config_idxs" --> F{"super().reset"};
    F -- "Calls" --> G["_load_lighting"];
    F -- "Calls" --> H["_load_agent"];
    F -- "Calls" --> I["_load_scene"];
    F -- "Calls" --> J["_initialize_episode"];
    I -- "Calls" --> C.build["build()"];
    J -- "Calls" --> C.initialize["initialize()"];
    C.build -- "Creates Actors/Articulations" --> K["ManiSkillScene"];
    C.initialize -- "Sets Poses/Qpos" --> K;
    G -- "Checks C.builds_lighting" --> L["Default Lighting"];
    H -- "Uses C.robot_initial_pose" --> M["Robot Agent"];

    subgraph "SceneBuilder Lifecycle"
        C.build
        C.initialize
        C.sample_build_config_idxs["sample_build_config_idxs()"]
        C.sample_init_config_idxs["sample_init_config_idxs()"]
    end
```
**Diagram: SceneManipulationEnv and SceneBuilder Interaction**
Sources: [mani_skill/envs/scenes/base_env.py:19-189](), [mani_skill/utils/scene_builder/scene_builder.py:19-90]()

## SceneBuilder Base Class

All scene builders inherit from the `SceneBuilder` base class [mani_skill/utils/scene_builder/scene_builder.py:19-90](). This class defines the core interface for building and initializing scenes in ManiSkill.

Key attributes and methods:
- `env`: The `BaseEnv` instance the builder operates within [mani_skill/utils/scene_builder/scene_builder.py:23]().
- `robot_init_qpos_noise`: Noise applied to the robot's initial joint positions [mani_skill/utils/scene_builder/scene_builder.py:25]().
- `robot_initial_pose`: The initial pose for the robot in the scene [mani_skill/utils/scene_builder/scene_builder.py:27]().
- `builds_lighting`: A boolean indicating if the builder handles scene lighting [mani_skill/utils/scene_builder/scene_builder.py:30]().
- `build_configs`: A list of configurations used during the `build` phase. These typically define static scene elements or object geometries [mani_skill/utils/scene_builder/scene_builder.py:33]().
- `init_configs`: A list of configurations used during the `initialize` phase. These typically define initial poses, joint states, or other dynamic properties [mani_skill/utils/scene_builder/scene_builder.py:36]().
- `scene_objects`: A dictionary of all `Actor` objects built by the scene builder [mani_skill/utils/scene_builder/scene_builder.py:39]().
- `movable_objects`: A subset of `scene_objects` containing only dynamic `Actor` objects [mani_skill/utils/scene_builder/scene_builder.py:42]().
- `articulations`: A dictionary of all `Articulation` objects loaded by the scene builder [mani_skill/utils/scene_builder/scene_builder.py:45]().
- `navigable_positions`: Optional list of navigable positions for mobile robots [mani_skill/utils/scene_builder/scene_builder.py:48]().
- `build(build_config_idxs)`: Abstract method to create actors and articulations without setting their initial states [mani_skill/utils/scene_builder/scene_builder.py:52-56]().
- `initialize(env_idx, init_config_idxs)`: Abstract method to set initial poses, joint positions, etc., for the scene [mani_skill/utils/scene_builder/scene_builder.py:58-62]().
- `sample_build_config_idxs()`: Samples indices from `build_configs` for randomization [mani_skill/utils/scene_builder/scene_builder.py:64-70]().
- `sample_init_config_idxs()`: Samples indices from `init_configs` for randomization [mani_skill/utils/scene_builder/scene_builder.py:72-78]().

```mermaid
classDiagram
    class SceneBuilder {
        +BaseEnv env
        +float robot_init_qpos_noise
        +sapien.Pose robot_initial_pose
        +bool builds_lighting
        +list build_configs
        +list init_configs
        +dict scene_objects
        +dict movable_objects
        +dict articulations
        +list navigable_positions
        +build(build_config_idxs)
        +initialize(env_idx, init_config_idxs)
        +sample_build_config_idxs()
        +sample_init_config_idxs()
        +scene
    }
    class ReplicaCADSceneBuilder {
        +list build_configs
        +robot_initial_pose
        +builds_lighting
        +build(build_config_idxs)
    }
    class AI2THORBaseSceneBuilder {
        +str scene_dataset
        +list build_configs
        +build(build_config_idxs, convex_decomposition)
    }
    class ArchitecTHORSceneBuilder {
        +scene_dataset = "ArchitecTHOR"
    }
    class RoboCasaSceneBuilder {
        +init_robot_base_pos
        +list scene_data
        +build(build_config_idxs)
    }
    class ReplicaCADRearrangeSceneBuilder {
        +list task_names
        +list init_configs
        +build(build_config_idxs, init_config_names)
    }

    SceneBuilder <|-- ReplicaCADSceneBuilder
    SceneBuilder <|-- AI2THORBaseSceneBuilder
    SceneBuilder <|-- RoboCasaSceneBuilder
    AI2THORBaseSceneBuilder <|-- ArchitecTHORSceneBuilder
    ReplicaCADSceneBuilder <|-- ReplicaCADRearrangeSceneBuilder
```
**Diagram: SceneBuilder Class Hierarchy**
Sources: [mani_skill/utils/scene_builder/scene_builder.py:19-90](), [mani_skill/utils/scene_builder/replicacad/scene_builder.py:35-81](), [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:67-121](), [mani_skill/utils/scene_builder/robocasa/scene_builder.py:145-170](), [mani_skill/utils/scene_builder/ai2thor/variants.py:10-12](), [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:26-107]()

## ReplicaCADSceneBuilder

The `ReplicaCADSceneBuilder` [mani_skill/utils/scene_builder/replicacad/scene_builder.py:35-81]() is designed to build scenes from the ReplicaCAD dataset. This builder handles the complexities of loading `.glb` models, applying necessary rotations (as ReplicaCAD uses a different coordinate convention), and distinguishing between static and dynamic objects.

- **Dataset Configuration**: Scene configurations are loaded from `scene_configs.json` [mani_skill/utils/scene_builder/replicacad/scene_builder.py:54-59](), which lists available scene files.
- **Lighting**: `builds_lighting` is set to `True` [mani_skill/utils/scene_builder/replicacad/scene_builder.py:42]() because ReplicaCAD provides its own lighting information.
- **Coordinate System Conversion**: ReplicaCAD assets are rotated by 90 degrees around the X-axis to align with SAPIEN/ManiSkill's coordinate system [mani_skill/utils/scene_builder/replicacad/scene_builder.py:122-126]().
- **Object Handling**: It iterates through `object_instances` in the scene configuration JSON to load individual objects. It determines if an object should be static or dynamic based on its properties [mani_skill/utils/scene_builder/replicacad/scene_builder.py:139-140]().
- **Collision Filtering**: For mobile robots like Fetch, specific collision bits are used to ignore collisions with certain background elements (e.g., rugs, carpets) [mani_skill/utils/scene_builder/replicacad/scene_builder.py:31-31]().

An example of using ReplicaCAD scenes is `ReplicaCAD_SceneManipulation-v1` [docs/source/user_guide/datasets/scenes.md:30-32]().

### ReplicaCADRearrangeSceneBuilder

The `ReplicaCADRearrangeSceneBuilder` [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:26-107]() extends `ReplicaCADSceneBuilder` to support Habitat Rearrange tasks. It leverages the base ReplicaCAD scenes and then overlays YCB objects according to episode configurations.

- **Inheritance**: It first calls `super().build(build_config_idxs)` [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:106]() to build the static ReplicaCAD scene.
- **Episode Configurations**: It loads rearrange episode configurations (e.g., `set_table:train`) [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:28-70]() which specify YCB object locations and articulation states.
- **Efficient Initialization**: Instead of rebuilding the entire scene for each episode, it pre-processes and stores default object poses for YCB objects. During `initialize`, it quickly sets the poses of these pre-built YCB objects [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:108-160](). This significantly speeds up environment resets.
- **YCB Object Management**: It creates multiple copies of each YCB object in each parallel environment and manages their visibility and poses [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:161-162]().

## AI2THOR Scene Builders

The `AI2THORBaseSceneBuilder` [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:67-121]() provides a base for integrating scenes from the AI2THOR dataset. This builder handles the specific asset structure and object properties of AI2THOR scenes.

- **Metadata Loading**: It loads metadata about objects, including semantic IDs and whether objects are movable, from `ai2thor-hab` assets [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:76-81]().
- **Static vs. Movable**: The `_should_be_static` method [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:98-108]() determines if an object should be built as static based on its semantic ID and whether it's in the `MOVEABLE_OBJECT_IDS` list.
- **Coordinate System**: Similar to ReplicaCAD, AI2THOR assets require a 90-degree rotation around the X-axis [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:152-154](). ProcTHOR scenes also require an additional rotation around the Y-axis [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:155-162]().
- **Collision Filtering**: It also handles collision filtering for mobile robots like Fetch, similar to ReplicaCAD [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:20-23]().

ManiSkill provides several variants of the AI2THOR scene builder, each corresponding to a specific AI2THOR dataset:
- `ProcTHORSceneBuilder` [mani_skill/utils/scene_builder/ai2thor/variants.py:6-7]()
- `ArchitecTHORSceneBuilder` [mani_skill/utils/scene_builder/ai2thor/variants.py:10-12]()
- `iTHORSceneBuilder` [mani_skill/utils/scene_builder/ai2thor/variants.py:15-16]()
- `RoboTHORSceneBuilder` [mani_skill/utils/scene_builder/ai2thor/variants.py:19-20]()

An example of using AI2THOR scenes is `ArchitecTHOR_SceneManipulation-v1` [docs/source/user_guide/datasets/scenes.md:33-35]().

Sources: [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:67-121](), [mani_skill/utils/scene_builder/ai2thor/variants.py:1-20](), [docs/source/user_guide/datasets/scenes.md:33-35]()

## RoboCasaSceneBuilder

The `RoboCasaSceneBuilder` [mani_skill/utils/scene_builder/robocasa/scene_builder.py:145-170]() is an implementation for building procedurally generated kitchen scenes from the RoboCasa dataset. It uses a modular approach to construct scenes from various fixtures and styles.

- **Procedural Generation**: RoboCasa scenes are generated from layout and style configurations [mani_skill/utils/scene_builder/robocasa/scene_builder.py:169-178]().
- **Fixtures**: The builder defines a wide range of `FIXTURES` [mani_skill/utils/scene_builder/robocasa/scene_builder.py:58-91]() such as cabinets, counters, stoves, fridges, and accessories.
- **Fixture Stacks**: It supports `FixtureStack` objects [mani_skill/utils/scene_builder/robocasa/fixtures/fixture_stack.py]() to group and place multiple fixtures together.
- **Placement Samplers**: Utilizes `placement_samplers` [mani_skill/utils/scene_builder/robocasa/utils/placement_samplers.py]() like `SequentialCompositeSampler` and `UniformRandomSampler` to position objects within the scene.
- **Robot Initial Position**: Allows specifying `init_robot_base_pos` [mani_skill/utils/scene_builder/robocasa/scene_builder.py:152]() for the robot.
- **Heterogeneous Scenes**: RoboCasa scenes are particularly well-suited for demonstrating heterogeneous GPU simulation, where each parallel environment can have different objects and textures [docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png]().

An example of using RoboCasa scenes is `RoboCasaKitchen-v1` [mani_skill/envs/tasks/mobile_manipulation/robocasa/__init__.py]() [docs/source/user_guide/datasets/scenes.md:38-42]().

Sources: [mani_skill/utils/scene_builder/robocasa/scene_builder.py:145-170](), [docs/source/user_guide/datasets/scenes.md:38-42]()

## Build and Init Configurations

The `build_configs` and `init_configs` attributes of `SceneBuilder` are crucial for managing scene variations and randomization.

- **`build_configs`**: This list contains information used to *build* the scene. This typically involves loading static assets, defining geometries, and creating actors/articulations. Changes to `build_configs` usually necessitate a full scene reconfiguration (e.g., `env.reset(options=dict(reconfigure=True))`).
    - For `ReplicaCADSceneBuilder`, `build_configs` is a list of string file names corresponding to scene configuration JSONs [mani_skill/utils/scene_builder/replicacad/scene_builder.py:45]().
    - For `AI2THORBaseSceneBuilder`, `build_configs` is a list of `AI2BuildConfig` objects [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:82]().
    - For `RoboCasaSceneBuilder`, `build_config_idxs` are integers that map to specific layout and style combinations [mani_skill/utils/scene_builder/robocasa/scene_builder.py:169-171]().

- **`init_configs`**: This list contains information used to *initialize* the scene. This typically involves setting initial poses of objects, joint positions of articulations, and other dynamic properties. Changes to `init_configs` can be applied during a regular `env.reset()` without a full scene rebuild, making it faster for episode-level randomization.
    - For `ReplicaCADRearrangeSceneBuilder`, `init_configs` stores lists of default object poses for YCB objects, organized by the base ReplicaCAD scene [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:31]().

The `sample_build_config_idxs()` [mani_skill/utils/scene_builder/scene_builder.py:64-70]() and `sample_init_config_idxs()` [mani_skill/utils/scene_builder/scene_builder.py:72-78]() methods allow for easy randomization of these configurations.

Sources: [mani_skill/utils/scene_builder/scene_builder.py:33-78](), [mani_skill/utils/scene_builder/replicacad/scene_builder.py:45](), [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:82](), [mani_skill/utils/scene_builder/robocasa/scene_builder.py:169-171](), [mani_skill/utils/scene_builder/replicacad/rearrange/scene_builder.py:31]()

## Heterogeneous Scene Support

ManiSkill supports heterogeneous GPU simulation, meaning each parallel environment can have a different scene configuration, including different objects and textures. This is particularly evident with the RoboCasa kitchen scenes [docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png]().

The `SceneBuilder` architecture facilitates this by:
- **Batched Operations**: The `build` and `initialize` methods often take `build_config_idxs` and `env_idx` (a tensor of environment indices) [mani_skill/utils/scene_builder/scene_builder.py:52](), [mani_skill/utils/scene_builder/scene_builder.py:58]() allowing scene elements to be built or initialized specifically for a subset of parallel environments.
- **Unique IDs**: When building objects, unique IDs are often generated per environment to ensure proper management in a batched simulation [mani_skill/utils/scene_builder/replicacad/scene_builder.py:94](), [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:136]().

This capability is crucial for training general-purpose agents and for generating diverse synthetic data.

Sources: [mani_skill/utils/scene_builder/scene_builder.py:52-58](), [mani_skill/utils/scene_builder/replicacad/scene_builder.py:94](), [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:136](), [docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png]()

---

# Page: Observations and Sensors

# Observations and Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/videos/dr_lighting.mp4](docs/source/_static/videos/dr_lighting.mp4)
- [docs/source/user_guide/concepts/observation.md](docs/source/user_guide/concepts/observation.md)
- [docs/source/user_guide/concepts/sensors.md](docs/source/user_guide/concepts/sensors.md)
- [docs/source/user_guide/tutorials/images/color_domain_randomizations.png](docs/source/user_guide/tutorials/images/color_domain_randomizations.png)
- [docs/source/user_guide/tutorials/index.md](docs/source/user_guide/tutorials/index.md)
- [mani_skill/envs/minimal_template.py](mani_skill/envs/minimal_template.py)
- [mani_skill/envs/tasks/mobile_manipulation/robocasa/kitchen.py](mani_skill/envs/tasks/mobile_manipulation/robocasa/kitchen.py)
- [mani_skill/envs/template.py](mani_skill/envs/template.py)
- [mani_skill/envs/utils/observations/__init__.py](mani_skill/envs/utils/observations/__init__.py)
- [mani_skill/envs/utils/observations/observations.py](mani_skill/envs/utils/observations/observations.py)
- [mani_skill/examples/demo_vis_textures.py](mani_skill/examples/demo_vis_textures.py)
- [mani_skill/render/shaders.py](mani_skill/render/shaders.py)
- [mani_skill/sensors/base_sensor.py](mani_skill/sensors/base_sensor.py)
- [mani_skill/sensors/camera.py](mani_skill/sensors/camera.py)
- [mani_skill/utils/building/_mjcf_loader.py](mani_skill/utils/building/_mjcf_loader.py)
- [mani_skill/utils/structs/render_camera.py](mani_skill/utils/structs/render_camera.py)

</details>



This page details how ManiSkill handles observations and sensors, which are crucial for defining what an agent perceives in the environment. We will cover various observation modes, the configuration of cameras, the base sensor interface, different shader packs for rendering, available texture types, and how domain randomization can be applied to sensors.

## Observation Modes

ManiSkill environments provide observations in various modes, specified by the `obs_mode` argument when creating an environment using `gym.make(env_id, obs_mode=...)` [docs/source/user_guide/concepts/observation.md:4-4](). The observation is generally structured as a dictionary, with an observation space of `gym.spaces.Dict` [docs/source/user_guide/concepts/observation.md:5-6]().

The core observation modes are `state_dict`, `state`, `sensor_data`, and combinations thereof. Additionally, there are convenience modes like `rgbd` and `pointcloud` which apply post-processing to `sensor_data`.

### `ObservationModeStruct`

The `ObservationModeStruct` dataclass [mani_skill/envs/utils/observations/__init__.py:17-25]() defines what observation data is requested. It contains boolean flags for `state_dict`, `state`, and a `CameraObsTextures` object for visual data. The `parse_obs_mode_to_struct` function [mani_skill/envs/utils/observations/__init__.py:37-105]() converts a user-provided `obs_mode` string into this structured format.

```mermaid
graph TD
    A["User obs_mode string"] --> B["parse_obs_mode_to_struct() in mani_skill/envs/utils/observations/__init__.py"]
    B --> C{"Is rgbd?"}
    C -- Yes --> D["ObservationModeStruct(state_dict=False, state=False, visual=CameraObsTextures(rgb=True, depth=True))"]
    C -- No --> E{"Is pointcloud?"}
    E -- Yes --> F["ObservationModeStruct(state_dict=False, state=False, visual=CameraObsTextures(rgb=True, segmentation=True, position=True))"]
    E -- No --> G{"Is sensor_data?"}
    G -- Yes --> H["ObservationModeStruct(state_dict=False, state=False, visual=CameraObsTextures(rgb=True, depth=True, segmentation=True, position=True))"]
    G -- No --> I["Parse custom string via text splitting"]
    I --> J["ObservationModeStruct(state_dict=..., state=..., visual=CameraObsTextures(...))"]
    D --> K["ObservationModeStruct"]
    F --> K
    H --> K
    J --> K
```
**Observation Mode Parsing and Code Mapping**
Sources: [mani_skill/envs/utils/observations/__init__.py:17-25](), [mani_skill/envs/utils/observations/__init__.py:37-105]()

### `state_dict`

This mode provides a dictionary of privileged state information, such as object poses [docs/source/user_guide/concepts/observation.md:14-15](). It typically includes:
- `agent`: Robot proprioception data, including `qpos` (joint positions) and `qvel` (joint velocities) [docs/source/user_guide/concepts/observation.md:17-20]().
- `extra`: Task-specific information, like goal positions or end-effector poses [docs/source/user_guide/concepts/observation.md:22-22]().

Sources: [docs/source/user_guide/concepts/observation.md:14-22]()

### `state`

This is a flattened version of the `state_dict` [docs/source/user_guide/concepts/observation.md:26-26](). The observation space is `gym.spaces.Box` [docs/source/user_guide/concepts/observation.md:26-26]().

Sources: [docs/source/user_guide/concepts/observation.md:26-26]()

### `sensor_data`

This mode provides raw sensor data, primarily from cameras, without post-processing [docs/source/user_guide/concepts/observation.md:29-30](). The specific data available depends on the chosen shader pack. For the `minimal` shader, it includes:
- `{sensor_uid}`: A dictionary for each sensor.
    - `Color`: `[H, W, 4]` `torch.uint8` (RGB+Alpha) [docs/source/user_guide/concepts/observation.md:36-37]().
    - `PositionSegmentation`: `[H, W, 4]` `torch.int16` (x, y, z coordinates in millimeters, plus segmentation ID) [docs/source/user_guide/concepts/observation.md:38-40]().
- `sensor_param`: Parameters for each sensor.
    - `{sensor_uid}`:
        - `cam2world_gl`: `[4, 4]` transformation matrix from camera to world frame (OpenGL/Blender convention) [docs/source/user_guide/concepts/observation.md:44-44]().
        - `extrinsic_cv`: `[4, 4]` camera extrinsic matrix (OpenCV convention) [docs/source/user_guide/concepts/observation.md:45-45]().
        - `intrinsic_cv`: `[3, 3]` camera intrinsic matrix (OpenCV convention) [docs/source/user_guide/concepts/observation.md:46-46]().

Sources: [docs/source/user_guide/concepts/observation.md:29-46]()

### `rgbd`, `pointcloud`, and Custom Combinations

ManiSkill supports flexible combinations of visual textures (e.g., `rgb+depth+segmentation`) [docs/source/user_guide/concepts/observation.md:48-49]().
- **`rgbd`**: A shorthand for `rgb+depth` [docs/source/user_guide/concepts/observation.md:65-65]().
- **`rgb+depth+segmentation` (example)**:
    - `sensor_data`:
        - `{sensor_uid}`:
            - `rgb`: `[H, W, 3]` `torch.uint8` (RGB) [docs/source/user_guide/concepts/observation.md:56-56]().
            - `depth`: `[H, W, 1]` `torch.int16` (depth in millimeters, 0 for invalid pixels) [docs/source/user_guide/concepts/observation.md:57-58]().
            - `segmentation`: `[H, W, 1]` `torch.int16` (segmentation ID) [docs/source/user_guide/concepts/observation.md:59-59]().
- **`pointcloud`**: This mode removes camera `sensor_data` and instead provides a fused point cloud from all cameras [docs/source/user_guide/concepts/observation.md:76-77]().
    - `pointcloud`:
        - `xyzw`: `[N, 4]` `torch.float32` (homogeneous coordinates, `w=0` for infinite points) [docs/source/user_guide/concepts/observation.md:79-80]().
        - `rgb`: `[N, 3]` `torch.uint8` (corresponding colors) [docs/source/user_guide/concepts/observation.md:81-81]().
        - `segmentation`: `[N, 1]` `torch.int16` (segmentation ID) [docs/source/user_guide/concepts/observation.md:82-82]().
The `sensor_data_to_pointcloud` function [mani_skill/envs/utils/observations/observations.py:16-67]() handles the conversion of camera data to point cloud format.

Sources: [docs/source/user_guide/concepts/observation.md:48-82](), [mani_skill/envs/utils/observations/observations.py:16-67]()

### Segmentation Data

Objects in ManiSkill are automatically assigned a segmentation ID (`per_scene_id` attribute of `sapien.Entity` objects) [docs/source/user_guide/concepts/observation.md:99-100](). ID 0 refers to the distant background [docs/source/user_guide/concepts/observation.md:114-114](). You can query the `env.unwrapped.segmentation_id_map` to understand which IDs correspond to which `Actor` or `Link` objects [docs/source/user_guide/concepts/observation.md:106-112]().

Sources: [docs/source/user_guide/concepts/observation.md:99-114]()

## BaseSensor and CameraConfig

All sensors in ManiSkill inherit from `BaseSensor` [mani_skill/sensors/base_sensor.py:12-12](), which defines a common interface for sensor configuration, setup, data capture, observation retrieval, and parameter access.

```mermaid
graph TD
    A["Natural Language: Sensor Configuration / Camera"] --> B["Code Entity: BaseSensorConfig in mani_skill/sensors/base_sensor.py"]
    A --> C["Code Entity: CameraConfig in mani_skill/sensors/camera.py"]
    B --> D["Code Entity: BaseSensor in mani_skill/sensors/base_sensor.py"]
    C --> E["Code Entity: Camera in mani_skill/sensors/camera.py"]
    E --> F["Code Entity: RenderCamera in mani_skill/utils/structs/render_camera.py"]
```
**Sensor Entity Architecture Mapping**
Sources: [mani_skill/sensors/base_sensor.py:7-30](), [mani_skill/sensors/camera.py:23-50](), [mani_skill/sensors/camera.py:130-132](), [mani_skill/utils/structs/render_camera.py:28-66]()

### `CameraConfig`

The `CameraConfig` dataclass [mani_skill/sensors/camera.py:23-50]() is used to define the properties of a camera sensor.

| Attribute | Type | Description |
| :-------- | :--- | :---------- |
| `uid` | `str` | Unique ID of the camera. |
| `pose` | `Union[Pose, sapien.Pose]` | Pose of the camera in the scene. |
| `width` | `int` | Width of the camera's output image. |
| `height` | `int` | Height of the camera's output image. |
| `fov` | `Optional[float]` | Field of view. Either `fov` or `intrinsic` must be provided. |
| `near` | `float` | Near clipping plane distance (default: 0.01). |
| `far` | `float` | Far clipping plane distance (default: 100). |
| `intrinsic` | `Optional[Array]` | Intrinsic matrix. Either `fov` or `intrinsic` must be provided. |
| `entity_uid` | `Optional[str]` | UID of an entity (e.g., a robot link) to mount the camera on. |
| `mount` | `Optional[Union[Actor, Link]]` | The `Actor` or `Link` object to mount the camera on. |
| `shader_pack` | `str` | The shader pack to use for rendering (default: "minimal"). |
| `shader_config` | `Optional[ShaderConfig]` | Specific shader configuration. If `None`, `shader_pack` is used to select a prebuilt config. |

The `Camera` class [mani_skill/sensors/camera.py:130-132]() implements the `BaseSensor` interface for SAPIEN cameras. It handles adding the camera to the scene, mounting it to an entity if specified, and configuring its rendering properties based on the `CameraConfig`.

Environments define their default sensor configurations via the `_default_sensor_configs` property [mani_skill/envs/template.py:110-118](). Similarly, `_default_human_render_camera_configs` defines cameras for human-viewable rendering [mani_skill/envs/template.py:121-126]().

Sources: [mani_skill/sensors/base_sensor.py:7-30](), [mani_skill/sensors/camera.py:23-50](), [mani_skill/sensors/camera.py:130-132](), [mani_skill/envs/template.py:110-118](), [mani_skill/envs/template.py:121-126]()

## Shader Packs and Texture Types

ManiSkill leverages SAPIEN's rendering capabilities, offering different shader packs that determine the available textures and rendering performance.

### `ShaderConfig`

The `ShaderConfig` dataclass [mani_skill/render/shaders.py:11-40]() defines the shader pack, the textures to render, and any specific configurations for the shader pack. It also includes `texture_transforms` to process raw texture data into standard image modalities (e.g., `rgb`, `depth`, `segmentation`, `position`, `normal`, `albedo`).

```mermaid
graph TD
    A["ShaderConfig in mani_skill/render/shaders.py"] --> B["shader_pack: string"]
    A --> C["texture_names: dict"]
    A --> D["shader_pack_config: dict"]
    A --> E["texture_transforms: dict"]
    E --> F["Raw Texture Data from SAPIEN"]
    F --> G["Transformation Callable e.g., default_position_texture_transform"]
    G --> H["Standard Modalities: rgb, depth, segmentation, position, normal, albedo"]
```
**Shader Configuration Flow**
Sources: [mani_skill/render/shaders.py:11-40]()

### Prebuilt Shader Packs

ManiSkill provides several prebuilt shader configurations in `PREBUILT_SHADER_CONFIGS` [mani_skill/render/shaders.py:67-133]():

1.  **`minimal`**:
    *   **Purpose**: Fastest rendering with minimal GPU memory usage [mani_skill/sensors/camera.py:46-47]().
    *   **Textures**: `Color` (RGB), `PositionSegmentation` (position, depth, segmentation) [mani_skill/render/shaders.py:70-72]().
    *   **Details**: `PositionSegmentation` combines position (in millimeters, `uint16`) and segmentation ID [mani_skill/render/shaders.py:76-82]().
2.  **`default`**:
    *   **Purpose**: Standard rendering with more texture options.
    *   **Textures**: `Color` (RGB), `Position` (position, depth), `Segmentation`, `Normal`, `Albedo` [mani_skill/render/shaders.py:87-91]().
    *   **Details**: `Position` provides position and depth. `Segmentation` provides actor/link level segmentation ID [mani_skill/render/shaders.py:96-98]().
3.  **`rt` (Ray Tracing)**:
    *   **Purpose**: High-quality, physically-based rendering using ray tracing.
    *   **Textures**: `Color` (RGB), `Position` (position, depth), `Segmentation`, `Normal`, `Albedo` [mani_skill/render/shaders.py:105-109]().
    *   **Configurations**: Supports `ray_tracing_samples_per_pixel`, `ray_tracing_path_depth`, and `ray_tracing_denoiser` (e.g., "optix") [mani_skill/render/shaders.py:110-113]().
    *   **Variants**: `rt-med` and `rt-fast` provide lower quality but faster ray tracing options [mani_skill/render/shaders.py:114-133]().

The `set_shader_pack` function [mani_skill/render/shaders.py:136-165]() configures the global SAPIEN shader settings based on the provided `ShaderConfig`.

Sources: [mani_skill/render/shaders.py:11-40](), [mani_skill/render/shaders.py:67-133](), [mani_skill/render/shaders.py:136-165](), [mani_skill/sensors/camera.py:46-47]()

### Texture Types

The `ALL_VISUAL_TEXTURES` list [mani_skill/envs/utils/observations/__init__.py:33-34]() defines all standard textures that can be captured from cameras:
- `rgb`: Red, Green, Blue color channels.
- `depth`: Distance from the camera to the object.
- `segmentation`: Pixel-wise object instance or semantic IDs.
- `position`: 3D world coordinates of each pixel.
- `normal`: Surface normal vectors at each pixel.
- `albedo`: Base color of the surface, excluding lighting effects.

Sources: [mani_skill/envs/utils/observations/__init__.py:33-34]()

## Domain Randomization for Sensors

Domain randomization can be applied to sensors to improve the robustness of policies trained in simulation to real-world variations. This can involve randomizing camera poses, intrinsic parameters, or lighting conditions.

While the `CameraConfig` allows specifying a fixed `pose` [mani_skill/sensors/camera.py:28-28](), the `_setup_sensors` method in `BaseEnv` can be overridden to introduce randomization. For example, one could randomize camera positions or orientations during episode initialization.

Lighting randomization is handled by overriding the relevant environment scene setup methods. This allows for varying light sources, colors, and intensities, which directly impacts the visual observations from cameras.

For a more in-depth understanding of domain randomization, refer to the dedicated tutorial [docs/source/user_guide/tutorials/index.md:14-14]().

Sources: [mani_skill/sensors/camera.py:28-28](), [mani_skill/envs/template.py:128-131](), [docs/source/user_guide/tutorials/index.md:14-14]()

---

# Page: Robot Agents and Controllers

# Robot Agents and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mani_skill/agents/base_agent.py](mani_skill/agents/base_agent.py)
- [mani_skill/agents/multi_agent.py](mani_skill/agents/multi_agent.py)
- [mani_skill/agents/registration.py](mani_skill/agents/registration.py)
- [mani_skill/agents/robots/floating_panda_gripper/__init__.py](mani_skill/agents/robots/floating_panda_gripper/__init__.py)
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py](mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py)
- [mani_skill/agents/robots/googlerobot/googlerobot.py](mani_skill/agents/robots/googlerobot/googlerobot.py)
- [mani_skill/agents/robots/unitree_h1/h1.py](mani_skill/agents/robots/unitree_h1/h1.py)

</details>



This page provides a high-level overview of how robots are represented and controlled within ManiSkill. It introduces the core `BaseAgent` class, the hierarchy of controllers available for robot manipulation, inverse kinematics utilities, and the catalog of supported robots. Detailed information on specific topics is provided in the linked child pages.

Sources:
- [mani_skill/agents/base_agent.py:43-44]()
- [mani_skill/agents/multi_agent.py:12-12]()
- [mani_skill/agents/registration.py:20-20]()

---

## 3.1 BaseAgent and Multi-Agent System

The `BaseAgent` class [mani_skill/agents/base_agent.py:43-44]() serves as the fundamental abstract class for all robots in ManiSkill. It wraps a SAPIEN articulation and manages properties such as unique identifiers (`uid`), definition paths (`urdf_path` or `mjcf_path`), joint configurations, and pre-defined `Keyframe` instances [mani_skill/agents/base_agent.py:33-41]().

For multi-robot environments, the `MultiAgent` class [mani_skill/agents/multi_agent.py:12-12]() aggregates multiple `BaseAgent` instances, presenting a unified interface for action spaces, observations, and resets. Robots are registered via the `@register_agent` decorator [mani_skill/agents/registration.py:20-20](), allowing instantiation by string identifiers.

For details, see [BaseAgent and Multi-Agent System](#3.1).

Sources:
- [mani_skill/agents/base_agent.py:33-41]()
- [mani_skill/agents/base_agent.py:43-44]()
- [mani_skill/agents/multi_agent.py:12-12]()
- [mani_skill/agents/registration.py:20-20]()

---

## 3.2 Controllers: PD Joint and End-Effector Control

ManiSkill provides a modular controller system built on top of `BaseController`. Controllers translate high-level actions into low-level motor commands (such as torques or target positions) executed by the SAPIEN physics engine. Supported control modes include PD joint position, velocity, and combined control, as well as operational space (end-effector) pose and velocity control. 

These modes are configured using dataclasses like `PDJointPosControllerConfig` [mani_skill/agents/base_agent.py:127-134]() and `PDEEPoseControllerConfig` [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:61-72](), which specify target bounds, stiffness, damping, force limits, and action normalization.

For details, see [Controllers: PD Joint and End-Effector Control](#3.2).

Sources:
- [mani_skill/agents/base_agent.py:127-134]()
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:61-72]()

---

## 3.3 Inverse Kinematics (Kinematics Utility)

End-effector controllers and motion planners often rely on Inverse Kinematics (IK) to convert task-space target poses into joint-space configurations (`qpos`). ManiSkill provides a `Kinematics` utility supporting both CPU-based (via Pinocchio) and GPU-based (via `pytorch_kinematics`) backends. The `compute_ik` API handles batched IK solves using solvers such as Levenberg-Marquardt and pseudo-inverse optimization.

For details, see [Inverse Kinematics (Kinematics Utility)](#3.3).

Sources:
- [mani_skill/agents/base_agent.py:43-44]()

---

## 3.4 Supported Robots Catalog

ManiSkill includes a diverse catalog of pre-configured robots, ranging from fixed-arm manipulators (e.g., Panda, XArm6) to mobile manipulators (e.g., GoogleRobot [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]()), humanoid robots (e.g., Unitree H1 [mani_skill/agents/robots/unitree_h1/h1.py:12-12]()), and floating grippers (e.g., `FloatingPandaGripper` [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:14-14]()). Each robot class defines its URDF assets, collision properties, keyframes, and default controller setups.

For details, see [Supported Robots Catalog](#3.4).

Sources:
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:14-14]()
- [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]()
- [mani_skill/agents/robots/unitree_h1/h1.py:12-12]()

---

### Robot Agent Code Entity Architecture

```mermaid
graph TD
    classDef default stroke:#333,stroke-width:2px;
    
    subgraph NaturalLanguageSpace["Natural Language Space"]
        AgentConcept["Robot Agent System"]
        ControllerConcept["Controller Hierarchy"]
        RobotCatalog["Supported Robots Catalog"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        BaseAgentCls["BaseAgent (mani_skill/agents/base_agent.py)"] --> MultiAgentCls["MultiAgent (mani_skill/agents/multi_agent.py)"]
        BaseAgentCls --> RegisterAgent["register_agent (mani_skill/agents/registration.py)"]
        BaseAgentCls --> KeyframeStruct["Keyframe (mani_skill/agents/base_agent.py)"]
        
        RegisterAgent --> FloatingPanda["FloatingPandaGripper (floating_panda_gripper.py)"]
        RegisterAgent --> GoogleBot["GoogleRobot (googlerobot.py)"]
        RegisterAgent --> UnitreeH1Cls["UnitreeH1 (h1.py)"]
        
        BaseAgentCls --> ControllerConfigs["_controller_configs (PDJointPosControllerConfig)"]
        ControllerConfigs --> PDEEPoseCfg["PDEEPoseControllerConfig"]
    end

    AgentConcept --> BaseAgentCls
    ControllerConcept --> ControllerConfigs
    RobotCatalog --> FloatingPanda

    style BaseAgentCls fill:#fff,stroke:#333,stroke-width:2px
    style MultiAgentCls fill:#fff,stroke:#333,stroke-width:2px
    style RegisterAgent fill:#fff,stroke:#333,stroke-width:2px
```

Sources:
- [mani_skill/agents/base_agent.py:33-44]()
- [mani_skill/agents/multi_agent.py:12-12]()
- [mani_skill/agents/registration.py:20-20]()
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:14-14]()
- [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]()
- [mani_skill/agents/robots/unitree_h1/h1.py:12-12]()

---

# Page: BaseAgent and Multi-Agent System

# BaseAgent and Multi-Agent System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mani_skill/agents/__init__.py](mani_skill/agents/__init__.py)
- [mani_skill/agents/base_agent.py](mani_skill/agents/base_agent.py)
- [mani_skill/agents/base_real_agent.py](mani_skill/agents/base_real_agent.py)
- [mani_skill/agents/controllers/__init__.py](mani_skill/agents/controllers/__init__.py)
- [mani_skill/agents/controllers/pd_base_vel.py](mani_skill/agents/controllers/pd_base_vel.py)
- [mani_skill/agents/controllers/pd_joint_vel.py](mani_skill/agents/controllers/pd_joint_vel.py)
- [mani_skill/agents/multi_agent.py](mani_skill/agents/multi_agent.py)
- [mani_skill/agents/registration.py](mani_skill/agents/registration.py)
- [mani_skill/agents/robots/allegro_hand/allegro_touch.py](mani_skill/agents/robots/allegro_hand/allegro_touch.py)
- [mani_skill/agents/robots/floating_panda_gripper/__init__.py](mani_skill/agents/robots/floating_panda_gripper/__init__.py)
- [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py](mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py)
- [mani_skill/agents/robots/googlerobot/googlerobot.py](mani_skill/agents/robots/googlerobot/googlerobot.py)
- [mani_skill/agents/robots/unitree_h1/h1.py](mani_skill/agents/robots/unitree_h1/h1.py)
- [mani_skill/utils/sapien_utils.py](mani_skill/utils/sapien_utils.py)

</details>



This page details the `BaseAgent` abstract class, which serves as the foundation for all robot agents in ManiSkill. It covers its core attributes, methods, and the `Keyframe` dataclass used for predefined robot poses. Additionally, it explains the `MultiAgent` wrapper for handling tasks involving multiple robots, the agent registration mechanism, and the real agent base class (`BaseRealAgent`).

## BaseAgent Abstract Class

The `BaseAgent` class [mani_skill/agents/base_agent.py:43-56]() is an abstract base class for all robot agents in ManiSkill. It provides a standardized interface for articulated robots, specifically SAPIEN's `physx.PhysxArticulation`. Custom robot implementations should inherit from this class.

### Core Attributes

*   `uid` (str): A unique identifier string for the agent [mani_skill/agents/base_agent.py:58-58]().
*   `urdf_path` (Union[str, None]): Path to the .urdf file describing the agent's geometry and visuals. Either `urdf_path` or `mjcf_path` must be provided [mani_skill/agents/base_agent.py:60-61]().
*   `urdf_config` (Union[dict, None]): An optional dictionary to further modify the created articulation from the URDF [mani_skill/agents/base_agent.py:62-63]().
*   `mjcf_path` (Union[str, None]): Path to an MJCF .xml file defining a robot. This loads only the articulation from the XML [mani_skill/agents/base_agent.py:64-66]().
*   `fix_root_link` (bool): Determines whether the root link of the robot is fixed in place [mani_skill/agents/base_agent.py:68-68]().
*   `load_multiple_collisions` (bool): If `True`, collision meshes referenced in the robot definition are loaded as multiple convex collisions [mani_skill/agents/base_agent.py:70-71]().
*   `disable_self_collisions` (bool): If `True`, self-collisions between links in the robot are disabled. This is generally not recommended as SRDF files should be used for specific collision exclusions [mani_skill/agents/base_agent.py:72-75]().
*   `keyframes` (dict[str, Keyframe]): A dictionary of predefined `Keyframe` objects, similar to Mujoco's keyframes, allowing the agent to be reset to specific poses [mani_skill/agents/base_agent.py:77-78]().
*   `robot` (`Articulation`): The SAPIEN `Articulation` object representing the robot. This object provides access to data like pose and qpos [mani_skill/agents/base_agent.py:80-81]().
*   `controllers` (dict[str, BaseController]): A dictionary storing the robot's controllers [mani_skill/agents/base_agent.py:97-98]().
*   `sensors` (dict[str, BaseSensor]): A dictionary storing the robot's sensors [mani_skill/agents/base_agent.py:99-100]().

### Initialization and Lifecycle

The `__init__` method [mani_skill/agents/base_agent.py:83-114]() of `BaseAgent` handles the initial setup:
1.  It stores the `ManiSkillScene` instance, control frequency, agent index, and initial pose.
2.  It calls `_load_articulation()` [mani_skill/agents/base_agent.py:150-151]() to load the robot's URDF or MJCF model into the scene.
3.  `_after_loading_articulation()` [mani_skill/agents/base_agent.py:103-103]() is called for any post-loading setup.
4.  It initializes the controllers based on `_controller_configs` [mani_skill/agents/base_agent.py:122-144]() and sets the default control mode.
5.  Finally, `_after_init()` [mani_skill/agents/base_agent.py:114-114]() is called for any final initialization steps specific to the derived agent class. For example, `FloatingPandaGripper` uses `_after_init` to get references to specific links like fingers and the TCP [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:125-140]().

### Controller and Sensor Configurations

*   `_controller_configs` property [mani_skill/agents/base_agent.py:122-144](): This property returns a dictionary of controller configurations. By default, it provides `PDJointPosControllerConfig` for both absolute and delta joint position control for all active joints. Derived classes can override this to define their specific controllers, as seen in `FloatingPandaGripper` [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:60-119]().
*   `_sensor_configs` property [mani_skill/agents/base_agent.py:117-119](): This property returns a list of `BaseSensorConfig` objects. By default, it's empty. Agents like `GoogleRobot` override this to define their onboard cameras [mani_skill/agents/robots/googlerobot/googlerobot.py:21-31]().

### Keyframe Dataclass

The `Keyframe` dataclass [mani_skill/agents/base_agent.py:33-40]() is used to define predefined poses for the robot.

*   `pose` (`sapien.Pose`): The SAPIEN `Pose` object describing the keyframe's pose.
*   `qpos` (Optional[`Array`]): The joint positions (qpos) of the robot at this keyframe.
*   `qvel` (Optional[`Array`]): The joint velocities (qvel) of the robot at this keyframe.

An example of `Keyframe` usage can be seen in `FloatingPandaGripper` [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:31-39](), where it defines `open_facing_down`, `open_facing_up`, and `open_facing_side` poses.

### BaseAgent Class Diagram

```mermaid
classDiagram
    direction LR
    class BaseAgent {
        +uid: str
        +urdf_path: Union[str, None]
        +mjcf_path: Union[str, None]
        +fix_root_link: bool
        +keyframes: dict[str, Keyframe]
        +robot: Articulation
        +controllers: dict[str, BaseController]
        +sensors: dict[str, BaseSensor]
        +__init__(scene, control_freq, control_mode, agent_idx, initial_pose, build_separate)
        +_load_articulation(initial_pose)
        +_after_loading_articulation()
        +_after_init()
        +_controller_configs: dict[str, ControllerConfig]
        +_sensor_configs: list[BaseSensorConfig]
        +set_control_mode(control_mode)
        +set_action(action)
        +reset(init_qpos)
        +get_proprioception()
        +get_controller_state()
        +set_controller_state(state)
    }
    class Keyframe {
        +pose: sapien.Pose
        +qpos: Optional[Array]
        +qvel: Optional[Array]
    }
    class Articulation {
        <<SAPIEN PhysxArticulation>>
    }
    class BaseController {
        <<abstract>>
    }
    class BaseSensor {
        <<abstract>>
    }
    class ManiSkillScene {
        <<ManiSkill Scene Manager>>
    }
    class ControllerConfig {
        <<dataclass>>
    }
    class BaseSensorConfig {
        <<dataclass>>
    }
    class PDJointPosControllerConfig {
        <<dataclass>>
    }

    BaseAgent --> Keyframe : uses
    BaseAgent --> Articulation : has
    BaseAgent --> BaseController : manages
    BaseAgent --> BaseSensor : manages
    BaseAgent --> ManiSkillScene : interacts with
    BaseAgent ..> ControllerConfig : defines _controller_configs
    BaseAgent ..> BaseSensorConfig : defines _sensor_configs
    PDJointPosControllerConfig --|> ControllerConfig
```
Sources: [mani_skill/agents/base_agent.py:43-81](), [mani_skill/agents/base_agent.py:83-114](), [mani_skill/agents/base_agent.py:117-119](), [mani_skill/agents/base_agent.py:122-144](), [mani_skill/agents/base_agent.py:150-151](), [mani_skill/agents/base_agent.py:33-40](), [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:31-39](), [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:60-119](), [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:125-140](), [mani_skill/agents/robots/googlerobot/googlerobot.py:21-31]()

## MultiAgent System

The `MultiAgent` class [mani_skill/agents/multi_agent.py:12-27]() is a wrapper designed to manage multiple `BaseAgent` instances in a single task. It allows for treating a collection of agents as a unified entity, simplifying multi-robot task development.

### Initialization

The `MultiAgent` constructor takes a sequence of `BaseAgent` objects. It iterates through these agents to:
1.  Store them in `self.agents` and `self.agents_dict` (mapping `uid-index` to agent).
2.  Collect all `_sensor_configs` from individual agents and modify their UIDs to ensure uniqueness (e.g., `agent.uid-i-sensor.uid`).
3.  Map each sensor config back to its original agent using `_sensor_config_agent_map`.

### Key Functionality

*   `get_proprioception()` [mani_skill/agents/multi_agent.py:28-32](): Returns a dictionary where keys are `uid-index` and values are the proprioceptive observations of each individual agent.
*   `_sensor_configs` property [mani_skill/agents/multi_agent.py:35-38](): Aggregates and returns the sensor configurations of all contained agents.
*   `control_mode` property [mani_skill/agents/multi_agent.py:40-43](): Returns a dictionary indicating the currently activated controller UID for each agent.
*   `set_control_mode(control_mode)` [mani_skill/agents/multi_agent.py:45-55](): Sets the control mode for each agent. If `control_mode` is `None`, it sets the default control mode for all agents. Otherwise, it expects a list of control modes, one for each agent.
*   `controller` property [mani_skill/agents/multi_agent.py:57-59](): Returns a dictionary of the active controller objects for each agent.
*   `action_space` and `single_action_space` properties [mani_skill/agents/multi_agent.py:61-70](): Return `gymnasium.spaces.Dict` objects, where each key corresponds to an agent's `uid-index` and the value is that agent's action space.
*   `set_action(action)` [mani_skill/agents/multi_agent.py:72-77](): Distributes the composite action to each individual agent's `set_action` method.
*   `before_simulation_step()` [mani_skill/agents/multi_agent.py:79-82](): Calls `before_simulation_step()` on each agent's controller.
*   `get_controller_state()` and `set_controller_state(state)` [mani_skill/agents/multi_agent.py:83-94](): Allow getting and setting the state of controllers for all agents.
*   `reset(init_qpos)` [mani_skill/agents/multi_agent.py:98-106](): Resets each agent. If `init_qpos` is provided, it can specify initial joint positions for specific agents.

### MultiAgent System Diagram

```mermaid
classDiagram
    direction LR
    class MultiAgent {
        +agents: T
        +agents_dict: dict[str, BaseAgent]
        +scene: ManiSkillScene
        +sensor_configs: list[BaseSensorConfig]
        +_sensor_config_agent_map: dict[str, int]
        +__init__(agents: T)
        +get_proprioception()
        +_sensor_configs: list[BaseSensorConfig]
        +control_mode: dict[str, str]
        +set_control_mode(control_mode: Optional[list[str]])
        +controller: dict[str, BaseController]
        +action_space: spaces.Dict
        +single_action_space: spaces.Dict
        +set_action(action)
        +before_simulation_step()
        +get_controller_state()
        +set_controller_state(state)
        +reset(init_qpos: Optional[dict[str, torch.Tensor]])
    }
    class BaseAgent {
        <<abstract>>
    }
    class BaseSensorConfig {
        <<dataclass>>
    }
    class BaseController {
        <<abstract>>
    }
    class ManiSkillScene {
        <<ManiSkill Scene Manager>>
    }
    class spaces.Dict {
        <<Gymnasium Action Space>>
    }

    MultiAgent "1" *-- "N" BaseAgent : manages
    MultiAgent --> BaseSensorConfig : aggregates
    MultiAgent --> BaseController : delegates to
    MultiAgent --> ManiSkillScene : interacts with
    MultiAgent --> spaces.Dict : defines action space
```
Sources: [mani_skill/agents/multi_agent.py:12-27](), [mani_skill/agents/multi_agent.py:28-32](), [mani_skill/agents/multi_agent.py:35-38](), [mani_skill/agents/multi_agent.py:40-43](), [mani_skill/agents/multi_agent.py:45-55](), [mani_skill/agents/multi_agent.py:57-59](), [mani_skill/agents/multi_agent.py:61-70](), [mani_skill/agents/multi_agent.py:72-77](), [mani_skill/agents/multi_agent.py:79-82](), [mani_skill/agents/multi_agent.py:83-94](), [mani_skill/agents/multi_agent.py:98-106]()

## Agent Registration

ManiSkill provides a registration mechanism to easily use agents by their string UID. This is handled by the `register_agent` decorator [mani_skill/agents/registration.py:20-45]().

### `register_agent` Decorator

The `@register_agent` decorator is applied to `BaseAgent` subclasses.
*   `asset_download_ids` (list[str]): A list of asset IDs that need to be downloaded for this agent. These IDs are also added to `assets.DATA_GROUPS` [mani_skill/agents/registration.py:42-42]().
*   `override` (bool): If `True`, an existing agent with the same UID will be overridden [mani_skill/agents/registration.py:30-33]().

When an agent class is decorated, its `uid` and `asset_download_ids` are stored in the `REGISTERED_AGENTS` dictionary [mani_skill/agents/registration.py:39-41](). This allows environments to instantiate agents by simply referring to their `uid` string.

An example of agent registration is `FloatingPandaGripper` [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:13-13]() and `GoogleRobot` [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]().

### Agent Registration Flow

```mermaid
graph TD
    A[Agent Class Definition] --> B{Decorate with @register_agent};
    B -- agent_cls.uid --> C{Check if UID exists in REGISTERED_AGENTS};
    C -- Yes, override=True --> D[Remove existing entry];
    C -- No or Yes, override=False --> E[Add AgentSpec to REGISTERED_AGENTS];
    E --> F[Add asset_download_ids to assets.DATA_GROUPS];
    F --> G[Agent Registered];
```
Sources: [mani_skill/agents/registration.py:20-45](), [mani_skill/agents/registration.py:30-33](), [mani_skill/agents/registration.py:39-41](), [mani_skill/agents/registration.py:42-42](), [mani_skill/agents/robots/floating_panda_gripper/floating_panda_gripper.py:13-13](), [mani_skill/agents/robots/googlerobot/googlerobot.py:13-13]()

## Real Agent Base (`BaseRealAgent`)

The `BaseRealAgent` class [mani_skill/agents/base_real_agent.py:9-16]() defines the interface for deploying policies and interacting with real-world physical robots and sensors. It is typically utilized alongside `Sim2RealEnv` environments [mani_skill/agents/base_real_agent.py:10-12]().

### Core Responsibilities & Methods
*   `__init__(sensor_configs)` [mani_skill/agents/base_real_agent.py:20-22](): Initializes real sensors and constructs an internal helper `RealRobot` object exposing `qpos` and `qvel` properties [mani_skill/agents/base_real_agent.py:23-44]().
*   `start()` / `stop()` [mani_skill/agents/base_real_agent.py:50-64](): Turn on/off robot motors, drivers, and asynchronous cameras.
*   `set_target_qpos(qpos)` / `set_target_qvel(qvel)` [mani_skill/agents/base_real_agent.py:69-86](): Command target joint positions and velocities on physical hardware.
*   `reset(qpos)` [mani_skill/agents/base_real_agent.py:87-94](): Safely moves the real robot to an initial configuration.
*   `capture_sensor_data()` & `get_sensor_data()` [mani_skill/agents/base_real_agent.py:99-125](): Asynchronously capture and retrieve camera frames (RGB/Depth) matching simulation observation formats.
*   `get_sensor_params()` [mani_skill/agents/base_real_agent.py:126-144](): Returns intrinsics, extrinsics, and camera-to-world transformations (`cam2world_gl`) for sensor pipelines.

Sources: [mani_skill/agents/base_real_agent.py:9-16](), [mani_skill/agents/base_real_agent.py:20-44](), [mani_skill/agents/base_real_agent.py:50-144]()

---

# Page: Controllers: PD Joint and End-Effector Control

# Controllers: PD Joint and End-Effector Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/videos/controllers/body_aligned_body_rotation.mp4](docs/source/_static/videos/controllers/body_aligned_body_rotation.mp4)
- [docs/source/_static/videos/controllers/body_translation.mp4](docs/source/_static/videos/controllers/body_translation.mp4)
- [docs/source/_static/videos/controllers/root_aligned_body_rotation.mp4](docs/source/_static/videos/controllers/root_aligned_body_rotation.mp4)
- [docs/source/_static/videos/controllers/root_translation.mp4](docs/source/_static/videos/controllers/root_translation.mp4)
- [docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/isaac_lab.csv](docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/isaac_lab.csv)
- [docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/maniskill.csv](docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/maniskill.csv)
- [docs/source/user_guide/additional_resources/performance_benchmarking.md](docs/source/user_guide/additional_resources/performance_benchmarking.md)
- [docs/source/user_guide/concepts/controllers.md](docs/source/user_guide/concepts/controllers.md)
- [docs/source/user_guide/concepts/images/robot-with-frames.png](docs/source/user_guide/concepts/images/robot-with-frames.png)
- [docs/source/user_guide/getting_started/docker.md](docs/source/user_guide/getting_started/docker.md)
- [mani_skill/agents/controllers/base_controller.py](mani_skill/agents/controllers/base_controller.py)
- [mani_skill/agents/controllers/pd_ee_pose.py](mani_skill/agents/controllers/pd_ee_pose.py)
- [mani_skill/agents/controllers/pd_joint_pos.py](mani_skill/agents/controllers/pd_joint_pos.py)
- [mani_skill/agents/controllers/utils/kinematics.py](mani_skill/agents/controllers/utils/kinematics.py)
- [mani_skill/agents/robots/fetch/fetch.py](mani_skill/agents/robots/fetch/fetch.py)
- [tests/test_ik_controller.py](tests/test_ik_controller.py)

</details>



This page provides a detailed technical documentation of the controller hierarchy in ManiSkill, focusing on Proportional-Derivative (PD) joint and end-effector control. It covers the core `BaseController` class [mani_skill/agents/controllers/base_controller.py:24-176]() and its specialized implementations: `PDJointPosController` [mani_skill/agents/controllers/pd_joint_pos.py:15-115](), `PDJointPosMimicController` [mani_skill/agents/controllers/pd_joint_pos.py:136-210](), `PDJointVelController` [mani_skill/agents/controllers/pd_joint_vel.py:8-49](), `PDJointPosVelController` [mani_skill/agents/controllers/pd_joint_pos_vel.py:11-65](), `PDEEPosController` [mani_skill/agents/controllers/pd_ee_pose.py:23-160](), `PDEEPoseController`, and base velocity controllers [mani_skill/agents/controllers/pd_base_vel.py:8-68](). The documentation also explains `ControllerConfig` dataclasses [mani_skill/agents/controllers/base_controller.py:179-183](), action normalization, delta vs. target control, and various drive modes.

## Controller Hierarchy Overview

ManiSkill's controller system is built upon a `BaseController` class [mani_skill/agents/controllers/base_controller.py:24](), which defines the fundamental interface for robot control. All specific controllers inherit from this base class, implementing their unique control logic. The controllers are responsible for translating high-level actions from a policy or user into low-level control signals (joint positions, velocities, or forces) that the robot's articulation can execute.

The hierarchy is structured as follows:
- `BaseController`: Abstract base class defining common properties and methods [mani_skill/agents/controllers/base_controller.py:24-176]().
- Joint-level controllers: Directly control individual robot joints.
    - `PDJointPosController`: Controls joint positions using a PD controller [mani_skill/agents/controllers/pd_joint_pos.py:15]().
    - `PDJointPosMimicController`: Extends `PDJointPosController` to handle mimic joints [mani_skill/agents/controllers/pd_joint_pos.py:136]().
    - `PDJointVelController`: Controls joint velocities using a PD controller [mani_skill/agents/controllers/pd_joint_vel.py:8]().
    - `PDJointPosVelController`: Controls both joint positions and velocities [mani_skill/agents/controllers/pd_joint_pos_vel.py:11]().
- End-effector (EE) level controllers: Control the robot's end-effector pose or position, typically using Inverse Kinematics (IK) to derive joint commands [mani_skill/agents/controllers/pd_ee_pose.py:23]().
    - `PDEEPosController`: Controls the end-effector's 3D position [mani_skill/agents/controllers/pd_ee_pose.py:23]().
    - `PDEEPoseController`: Controls the end-effector's 3D position and 3D orientation (pose).
- Base-level controllers: Specialized for controlling mobile robot bases.
    - `PDBaseVelController`: Controls the velocity of a mobile robot's base [mani_skill/agents/controllers/pd_base_vel.py:8]().
    - `PDBaseForwardVelController`: Controls forward and rotational velocity of a mobile robot's base [mani_skill/agents/controllers/pd_base_vel.py:37]().
- Composite controllers: Combine multiple controllers.
    - `DictController`: Manages a dictionary of named controllers [mani_skill/agents/controllers/dict_controller.py:10]().
    - `CombinedController`: Combines multiple controllers into a single action space [mani_skill/agents/controllers/combined_controller.py:10]().

### Controller Class Diagram

This diagram bridges natural language controller categories to their exact Python class implementations in the codebase.

```mermaid
classDiagram
    direction BT
    class BaseController {
        +ControllerConfig config
        +Articulation articulation
        +ManiSkillScene scene
        +set_drive_property()
        +reset()
        +_preprocess_action(action)
        +set_action(action)
    }
    class PDJointPosController {
        +PDJointPosControllerConfig config
        -_start_qpos: torch.Tensor
        -_target_qpos: torch.Tensor
        +set_drive_targets(targets)
    }
    class PDJointPosMimicController {
        +PDJointPosMimicControllerConfig config
    }
    class PDJointVelController {
        +PDJointVelControllerConfig config
    }
    class PDJointPosVelController {
        +PDJointPosVelControllerConfig config
    }
    class PDEEPosController {
        +PDEEPosControllerConfig config
        +Kinematics kinematics
        +compute_target_pose(prev_ee_pose_at_base, action)
    }
    class PDEEPoseController {
        +PDEEPoseControllerConfig config
    }
    class PDBaseVelController {
        +PDBaseVelControllerConfig config
    }
    class PDBaseForwardVelController {
        +PDBaseForwardVelControllerConfig config
    }
    class PassiveController {
        +PassiveControllerConfig config
    }
    class DictController {
        +DictControllerConfig config
    }
    class CombinedController {
        +CombinedControllerConfig config
    }

    BaseController <|-- PDJointPosController
    PDJointPosController <|-- PDJointPosMimicController
    BaseController <|-- PDJointVelController
    PDJointPosController <|-- PDJointPosVelController
    PDJointPosController <|-- PDEEPosController
    PDEEPosController <|-- PDEEPoseController
    PDJointVelController <|-- PDBaseVelController
    PDBaseVelController <|-- PDBaseForwardVelController
    BaseController <|-- PassiveController
    BaseController <|-- DictController
    BaseController <|-- CombinedController
```
Sources: [mani_skill/agents/controllers/base_controller.py:24-176](), [mani_skill/agents/controllers/pd_joint_pos.py:15-115](), [mani_skill/agents/controllers/pd_joint_pos.py:136-139](), [mani_skill/agents/controllers/pd_joint_vel.py:8-30](), [mani_skill/agents/controllers/pd_joint_pos_vel.py:11-65](), [mani_skill/agents/controllers/pd_ee_pose.py:23-156](), [mani_skill/agents/controllers/pd_ee_pose.py:162-165](), [mani_skill/agents/controllers/pd_base_vel.py:8-31](), [mani_skill/agents/controllers/pd_base_vel.py:37-68](), [mani_skill/agents/controllers/passive_controller.py:10-19](), [mani_skill/agents/controllers/dict_controller.py:10-30](), [mani_skill/agents/controllers/combined_controller.py:10-29]()

## `BaseController`

The `BaseController` class serves as the foundation for all controllers in ManiSkill [mani_skill/agents/controllers/base_controller.py:24-27](). It provides common attributes and methods necessary for managing joint control, action spaces, and interaction with the simulation scene.

**Key Attributes:**
- `config`: An instance of `ControllerConfig` or its subclass, holding controller-specific parameters [mani_skill/agents/controllers/base_controller.py:55]().
- `articulation`: The `Articulation` object (robot) that this controller manages [mani_skill/agents/controllers/base_controller.py:56]().
- `scene`: The `ManiSkillScene` instance where the robot resides [mani_skill/agents/controllers/base_controller.py:59]().
- `joints`: A list of `ArticulationJoint` objects that this controller actively controls [mani_skill/agents/controllers/base_controller.py:29-30]().
- `active_joint_indices`: A `torch.Tensor` containing the active indices of the controlled joints within the articulation's full joint list [mani_skill/agents/controllers/base_controller.py:31-32]().
- `action_space`: A `gymnasium.spaces.Box` representing the batched and potentially normalized action space for the controller [mani_skill/agents/controllers/base_controller.py:35-36]().
- `single_action_space`: The unbatched version of the action space [mani_skill/agents/controllers/base_controller.py:37-38]().
- `sets_target_qpos`: Boolean indicating if the controller sets target joint positions [mani_skill/agents/controllers/base_controller.py:42-43]().
- `sets_target_qvel`: Boolean indicating if the controller sets target joint velocities [mani_skill/agents/controllers/base_controller.py:44-45]().

**Key Methods:**
- `__init__`: Initializes the controller, sets up joint references, and defines the action space [mani_skill/agents/controllers/base_controller.py:47-78]().
- `_initialize_joints()`: Populates `self.joints` and `self.active_joint_indices` based on `config.joint_names` [mani_skill/agents/controllers/base_controller.py:83-96]().
- `qpos`: Property to get current joint positions of controlled joints [mani_skill/agents/controllers/base_controller.py:106-108]().
- `qvel`: Property to get current joint velocities of controlled joints [mani_skill/agents/controllers/base_controller.py:110-112]().
- `set_drive_property()`: Abstract method to set joint drive properties [mani_skill/agents/controllers/base_controller.py:118-120]().
- `reset()`: Resets the controller's internal state [mani_skill/agents/controllers/base_controller.py:122-124]().
- `_preprocess_action()`: Handles action normalization and shape validation [mani_skill/agents/controllers/base_controller.py:125-137]().
- `set_action()`: Abstract method to process an action and apply it to the robot [mani_skill/agents/controllers/base_controller.py:139-144]().
- `before_simulation_step()`: Called before each physics simulation step within a control step [mani_skill/agents/controllers/base_controller.py:145-147]().

Sources: [mani_skill/agents/controllers/base_controller.py:24-176]()

### `ControllerConfig`

All controllers are configured using a `ControllerConfig` dataclass or its specialized subclasses [mani_skill/agents/controllers/base_controller.py:179-183](). This dataclass holds parameters specific to each controller type, such as joint names, stiffness, damping, force limits, and control modes.

Sources: [mani_skill/agents/controllers/base_controller.py:179-183]()

## PD Joint Position Controllers

These controllers directly manipulate the target positions of specified joints using a PD control loop.

### `PDJointPosController`

This controller sets target joint positions. It supports absolute position control, delta position control, and action interpolation [mani_skill/agents/controllers/pd_joint_pos.py:15-99]().

**Configuration (`PDJointPosControllerConfig`):**
- `lower`, `upper`: Bounds for joint positions [mani_skill/agents/controllers/pd_joint_pos.py:120-123]().
- `stiffness`, `damping`, `force_limit`, `friction`: PD gains and force limits for the joints [mani_skill/agents/controllers/pd_joint_pos.py:124-127]().
- `use_delta`: If `True`, actions are interpreted as changes in joint position [mani_skill/agents/controllers/pd_joint_pos.py:128]().
- `use_target`: If `True` and `use_delta` is also `True`, delta actions are applied to a persistent internal target position [mani_skill/agents/controllers/pd_joint_pos.py:129]().
- `interpolate`: If `True`, actions are interpolated linearly over `_sim_steps` physics steps [mani_skill/agents/controllers/pd_joint_pos.py:130]().
- `normalize_action`: If `True`, actions are normalized to `[-1, 1]` [mani_skill/agents/controllers/pd_joint_pos.py:131]().
- `drive_mode`: Specifies how joint drives are configured [mani_skill/agents/controllers/pd_joint_pos.py:132]().

Sources: [mani_skill/agents/controllers/pd_joint_pos.py:15-134]()

### `PDJointPosMimicController`

This controller extends `PDJointPosController` to handle mimic joints, where the movement of one joint (mimic joint) is dependent on another (control joint) via a multiplier and offset [mani_skill/agents/controllers/pd_joint_pos.py:136-210]().

Sources: [mani_skill/agents/controllers/pd_joint_pos.py:136-210]()

## PD Joint Velocity Controllers

These controllers directly manipulate target velocities or combined position-velocity targets.

### `PDJointVelController`

Sets target joint velocities using damping and force limits [mani_skill/agents/controllers/pd_joint_vel.py:8-49]().

### `PDJointPosVelController`

Combines both position and velocity control for joints in a single action space [mani_skill/agents/controllers/pd_joint_pos_vel.py:11-65]().

Sources: [mani_skill/agents/controllers/pd_joint_vel.py:8-49](), [mani_skill/agents/controllers/pd_joint_pos_vel.py:11-65]()

## PD End-Effector Controllers

These controllers allow for more intuitive control of the robot's end-effector (or any specified link) by translating desired end-effector poses/positions into joint commands using Inverse Kinematics (IK) [mani_skill/agents/controllers/pd_ee_pose.py:23-160]().

### `PDEEPosController` and `PDEEPoseController`

Controls the 3D position or 6D pose of a specified end-effector link using the `Kinematics` utility [mani_skill/agents/controllers/pd_ee_pose.py:23-160]().

#### Delta vs. Target Control

Many controllers offer `use_delta` and `use_target` options [mani_skill/agents/controllers/pd_joint_pos.py:128-129]():
- **`use_delta=False` (Absolute Control):** Action specifies the absolute target value.
- **`use_delta=True` (Delta Control):** Action specifies a change from a reference.
    - **`use_target=False`:** Delta is applied to the instantaneous current state.
    - **`use_target=True`:** Delta is applied to a persistent internal target.

#### Action Normalization

The `normalize_action` flag determines whether the action space is normalized to `[-1, 1]` and scaled back during preprocessing [mani_skill/agents/controllers/base_controller.py:70-73]().

#### Drive Modes

Configured via `drive_mode` (e.g., `"force"`, `"velocity"`, `"acceleration"`) using `DriveMode` types [mani_skill/utils/structs/types.py:10-13](), [mani_skill/agents/controllers/pd_joint_pos.py:132]().

#### End-Effector Control Frames

For `PDEEPoseController` and `PDEEPosController` with `use_delta=True`, translation and rotation frames determine how delta actions are interpreted (e.g., `"root_translation"`, `"body_translation"`, `"root_aligned_body_rotation"`, `"body_aligned_body_rotation"`).

Sources: [mani_skill/agents/controllers/pd_ee_pose.py:23-160](), [mani_skill/agents/controllers/base_controller.py:70-73](), [mani_skill/utils/structs/types.py:10-13]()

### `Kinematics` Utility

The `PDEEPosController` and `PDEEPoseController` rely on the `Kinematics` class to perform Inverse Kinematics (IK) on CPU (Pinocchio) or GPU (pytorch_kinematics) backends [mani_skill/agents/controllers/utils/kinematics.py:36-170]().

```mermaid
classDiagram
    direction LR
    class Kinematics {
        +str urdf_path
        +Link end_link
        +Articulation articulation
        +torch.Tensor active_joint_indices
        +bool use_gpu_ik
        +compute_ik(pose, q0, is_delta_pose, current_pose, solver_config)
    }
    class PDEEPosController {
        +Kinematics kinematics
    }
    class PDEEPoseController {
        +Kinematics kinematics
    }

    PDEEPosController --> Kinematics : "uses"
    PDEEPoseController --> Kinematics : "uses"
```
Sources: [mani_skill/agents/controllers/utils/kinematics.py:36-61](), [mani_skill/agents/controllers/utils/kinematics.py:99-170]()

## PD Base Velocity Controllers

Designed for mobile robot bases, allowing control over translational and rotational velocities (`PDBaseVelController`, `PDBaseForwardVelController`) [mani_skill/agents/controllers/pd_base_vel.py:8-68]().

Sources: [mani_skill/agents/controllers/pd_base_vel.py:8-68]()

## `PassiveController` and Composite Controllers (`DictController`, `CombinedController`)

- `PassiveController`: Enforces passive joints with zero stiffness and damping [mani_skill/agents/controllers/passive_controller.py:10-22]().
- `DictController`: Manages a dictionary of named sub-controllers [mani_skill/agents/controllers/dict_controller.py:10-34]().
- `CombinedController`: Combines multiple controllers into a single flattened action space [mani_skill/agents/controllers/combined_controller.py:10-36]().

Sources: [mani_skill/agents/controllers/passive_controller.py:10-22](), [mani_skill/agents/controllers/dict_controller.py:10-34](), [mani_skill/agents/controllers/combined_controller.py:10-36]()

---

# Page: Inverse Kinematics (Kinematics Utility)

# Inverse Kinematics (Kinematics Utility)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mani_skill/agents/controllers/base_controller.py](mani_skill/agents/controllers/base_controller.py)
- [mani_skill/agents/controllers/pd_ee_pose.py](mani_skill/agents/controllers/pd_ee_pose.py)
- [mani_skill/agents/controllers/pd_joint_pos.py](mani_skill/agents/controllers/pd_joint_pos.py)
- [mani_skill/agents/controllers/utils/__init__.py](mani_skill/agents/controllers/utils/__init__.py)
- [mani_skill/agents/controllers/utils/kinematics.py](mani_skill/agents/controllers/utils/kinematics.py)
- [mani_skill/agents/robots/fetch/fetch.py](mani_skill/agents/robots/fetch/fetch.py)
- [tests/test_ik_controller.py](tests/test_ik_controller.py)

</details>



This page details the `Kinematics` class, a core utility for End-Effector (EE) controllers in ManiSkill. It covers the CPU (Pinocchio) and GPU (pytorch_kinematics) backends, the `compute_ik` API, the Levenberg-Marquardt and pseudo-inverse solvers, and how delta pose IK is handled. This utility is crucial for enabling high-level end-effector control for robotic agents.

## Kinematics Class Overview

The `Kinematics` class [mani_skill/agents/controllers/utils/kinematics.py:36-98]() provides a unified interface for Inverse Kinematics (IK) calculations, abstracting away the underlying backend (CPU or GPU). It is initialized with the URDF path of the robot, the name of the end-effector link, the `Articulation` object representing the robot, and the indices of the active joints that can be controlled.

The class automatically detects whether the simulation is running on CPU or GPU and sets up the appropriate IK solver.

```python
class Kinematics:
    def __init__(
        self,
        urdf_path: str,
        end_link_name: str,
        articulation: Articulation,
        active_joint_indices: torch.Tensor,
    ):
        # ... initialization ...
        if self.device.type == "cuda":
            self.use_gpu_ik = True
            self._setup_gpu()
        else:
            self.use_gpu_ik = False
            self._setup_cpu()
```
Sources: [mani_skill/agents/controllers/utils/kinematics.py:36-98]()

### Kinematic Chain Definition

The `Kinematics` class constructs the kinematic chain based on the provided URDF and the specified end-effector link. It identifies all active ancestor joints leading up to the end-effector. It also prunes any joints present in the ManiSkill `Articulation` but not defined in the URDF's kinematic chain, which can occur with robots like Fetch that have dummy joints [mani_skill/agents/controllers/utils/kinematics.py:74-91]().

Sources: [mani_skill/agents/controllers/utils/kinematics.py:74-91]()

## CPU Backend (Pinocchio)

For CPU-based simulations, the `Kinematics` class utilizes the `PinocchioModel` from `sapien.wrapper.pinocchio_model` [mani_skill/agents/controllers/utils/kinematics.py:117]().

### Setup

The `_setup_cpu` method [mani_skill/agents/controllers/utils/kinematics.py:99-143]() performs the following steps:
1. Reads the URDF XML.
2. Determines the order of joints and links relevant to the kinematic chain, filtering out those not in the URDF.
3. Initializes `PinocchioModel` with the URDF and sets the joint and link order.
4. Maps the controlled joint indices from the ManiSkill `Articulation` to the `PinocchioModel`'s internal joint order.
5. Identifies the index of the end-effector link within the `PinocchioModel`.

Sources: [mani_skill/agents/controllers/utils/kinematics.py:99-143]()

### Inverse Kinematics with Pinocchio

The `compute_ik` method for the CPU backend uses `PinocchioModel.compute_inverse_kinematics`. This method takes the target pose, the current joint positions (`q0`), and solver parameters.

**Solver Parameters:**
*   `num_iterations`: Maximum number of iterations for the solver.
*   `damping`: Damping factor for the Levenberg-Marquardt algorithm.
*   `tol`: Tolerance for convergence.
*   `lr`: Learning rate.

The `compute_ik` method also supports delta pose IK by first calculating the current end-effector pose and then computing the target pose relative to it.

```python
# CPU IK computation snippet
if self.use_gpu_ik:
    # ... GPU IK ...
else:
    # ... CPU IK ...
    if is_delta_pose:
        current_ee_pose = self.pmodel.compute_forward_kinematics(
            q0[0].cpu().numpy(), self.end_link_idx
        )
        target_pose = current_pose.to_sapien_pose() * pose.to_sapien_pose()
    else:
        target_pose = pose.to_sapien_pose()

    q_target = self.pmodel.compute_inverse_kinematics(
        target_pose,
        q0[0].cpu().numpy(),
        self.end_link_idx,
        num_iterations=solver_config.num_iterations,
        damping=solver_config.damping,
        tol=solver_config.tol,
        lr=solver_config.lr,
    )
    # ... post-processing ...
```
Sources: [mani_skill/agents/controllers/utils/kinematics.py:36-285]()

## GPU Backend (pytorch_kinematics)

For GPU-accelerated simulations, the `Kinematics` class leverages the `pytorch_kinematics` library [mani_skill/agents/controllers/utils/kinematics.py:13-18]().

### Setup

The `_setup_gpu` method [mani_skill/agents/controllers/utils/kinematics.py:145-198]() performs the following:
1. Reads the URDF string.
2. Builds a serial kinematic chain (`pk.build_serial_chain_from_urdf`) using `pytorch_kinematics`, specifying the end-effector link.
3. Initializes a `pk.PseudoInverseIK` solver with the kinematic chain and joint limits. This solver uses a pseudo-inverse Jacobian approach.
4. Maps the active joint indices to the internal representation of the `pytorch_kinematics` chain.

A context manager `suppress_stdout_stderr` [mani_skill/agents/controllers/utils/kinematics.py:151-157]() is used to suppress verbose output from `pytorch_kinematics` during initialization.

Sources: [mani_skill/agents/controllers/utils/kinematics.py:13-18], [mani_skill/agents/controllers/utils/kinematics.py:145-198]()

### Inverse Kinematics with pytorch_kinematics

The `compute_ik` method for the GPU backend uses `pk.PseudoInverseIK.solve`.

**Solver Parameters:**
*   `max_iterations`: Maximum number of iterations.
*   `num_retries`: Number of retries if the solver fails.
*   `early_stopping_any_converged`: Stops early if any batch element converges.

For delta pose IK, the current end-effector pose is first obtained via forward kinematics (`pk_chain.forward_kinematics`) and then combined with the delta pose to form the target pose.

```python
# GPU IK computation snippet
if self.use_gpu_ik:
    if is_delta_pose:
        current_ee_pose = self.pk_chain.forward_kinematics(
            q0[:, self.active_ancestor_joint_idxs], end_link_name=self.end_link.name
        )
        target_pose = current_pose.to_pytorch_kinematics_transform3d() * pose.to_pytorch_kinematics_transform3d()
    else:
        target_pose = pose.to_pytorch_kinematics_transform3d()

    q_target = self.pik.solve(
        target_pose,
        q0[:, self.active_ancestor_joint_idxs],
        max_iterations=solver_config.num_iterations,
        num_retries=solver_config.num_retries,
        early_stopping_any_converged=solver_config.early_stopping_any_converged,
    )
    # ... post-processing ...
```
Sources: [mani_skill/agents/controllers/utils/kinematics.py:36-285]()

### Kinematics Utility Data Flow
Diagram: "Kinematics Utility Data Flow"
```mermaid
graph TD
    A["PDEEPosController"] --> B["Kinematics.compute_ik"]
    B -- "is_delta_pose = True" --> C["Calculate current EE pose"]
    C -- "current_ee_pose" --> D["Combine current_ee_pose and delta_pose to get target_pose"]
    B -- "is_delta_pose = False" --> E["target_pose = pose"]
    D --> F["Check device type"]
    E --> F
    F -- "device.type == 'cuda'" --> G["GPU Backend: pytorch_kinematics"]
    F -- "device.type != 'cuda'" --> H["CPU Backend: Pinocchio"]
    G --> I["pk.PseudoInverseIK.solve"]
    H --> J["PinocchioModel.compute_inverse_kinematics"]
    I --> K["q_target joint positions"]
    J --> K
    K --> L["Filter q_target to active joints"]
    L --> M["Return q_target for active joints"]
```
Sources: [mani_skill/agents/controllers/utils/kinematics.py:36-286], [mani_skill/agents/controllers/pd_ee_pose.py:105-135]()

## `compute_ik` API

The `compute_ik` method is the primary interface for performing inverse kinematics.

```python
def compute_ik(
    self,
    pose: Pose,
    q0: torch.Tensor,
    is_delta_pose: bool = False,
    current_pose: Optional[Pose] = None,
    solver_config: Optional[IKConfig] = None,
) -> Optional[torch.Tensor]:
```

**Parameters:**
*   `pose` (`Pose`): The target end-effector pose. If `is_delta_pose` is `True`, this represents a delta transformation.
*   `q0` (`torch.Tensor`): The initial guess for joint positions. This is typically the current joint configuration of the robot.
*   `is_delta_pose` (`bool`): If `True`, `pose` is interpreted as a relative transformation from the `current_pose`.
*   `current_pose` (`Optional[Pose]`): Required if `is_delta_pose` is `True`. The current end-effector pose.
*   `solver_config` (`Optional[IKConfig]`): Configuration for the IK solver, including parameters like iterations, damping, and tolerance.

**Returns:**
*   `Optional[torch.Tensor]`: The computed target joint positions for the active joints, or `None` if IK fails.

Sources: [mani_skill/agents/controllers/utils/kinematics.py:36-285]()

## IK Solvers

ManiSkill provides two main IK solver types, depending on the backend:

### Levenberg-Marquardt (CPU)

The CPU backend uses a Levenberg-Marquardt algorithm implemented within `PinocchioModel.compute_inverse_kinematics`. This is a robust, iterative method for solving non-linear least squares problems, which is well-suited for IK.

### Pseudo-Inverse (GPU)

The GPU backend uses a pseudo-inverse Jacobian method, specifically `pytorch_kinematics.PseudoInverseIK` [mani_skill/agents/controllers/utils/kinematics.py:164-170](). This method computes the inverse of the Jacobian matrix (or its pseudo-inverse) to find joint velocity commands that achieve a desired end-effector velocity. It's efficient for parallel computation on GPUs.

Sources: [mani_skill/agents/controllers/utils/kinematics.py:164-170], [mani_skill/agents/controllers/utils/kinematics.py:36-285]()

## Delta Pose IK

Delta pose IK allows specifying a relative change in the end-effector's pose rather than an absolute target pose. This is particularly useful for incremental control.

When `is_delta_pose` is `True` in `compute_ik`:
1.  The current end-effector pose (`current_pose`) is retrieved.
2.  The `pose` argument, representing the delta transformation, is applied to the `current_pose` to calculate the absolute `target_pose`.
3.  The IK solver then computes joint positions for this `target_pose`.

This functionality is used by controllers like `PDEEPosController` and `PDEEPoseController` when their `use_delta` configuration is enabled [mani_skill/agents/controllers/pd_ee_pose.py:90-103]().

Sources: [mani_skill/agents/controllers/pd_ee_pose.py:90-103], [mani_skill/agents/controllers/utils/kinematics.py:36-285]()

## Integration with End-Effector Controllers

The `Kinematics` class is primarily used by end-effector controllers such as `PDEEPosController` and `PDEEPoseController`.

### `PDEEPosController` and `PDEEPoseController`

These controllers initialize an instance of `Kinematics` [mani_skill/agents/controllers/pd_ee_pose.py:41-46]() during their `_initialize_joints` method.

```python
# From PDEEPosController
self.kinematics = Kinematics(
    self.config.urdf_path,
    self.config.ee_link,
    self.articulation,
    self.active_joint_indices,
)
```
Sources: [mani_skill/agents/controllers/pd_ee_pose.py:41-46]()

In their `set_action` method, they call `self.kinematics.compute_ik` to translate the desired end-effector action (position or pose) into target joint positions [mani_skill/agents/controllers/pd_ee_pose.py:127-135]().

```python
# From PDEEPosController.set_action
_target_qpos = self.kinematics.compute_ik(
    pose=self._target_pose
    if ik_via_target_pose
    else action,  # pyright: ignore[reportArgumentType]
    q0=self.articulation.get_qpos(),
    is_delta_pose=not ik_via_target_pose and self.config.use_delta,
    current_pose=self.ee_pose_at_base,
    solver_config=self.config.delta_solver_config,
)
```
Sources: [mani_skill/agents/controllers/pd_ee_pose.py:127-135]()

### Example: Fetch Robot

The Fetch robot agent defines `PDEEPosControllerConfig` and `PDEEPoseControllerConfig` for its arm, specifying the `ee_link` as "gripper_link" and `root_link_name` as "torso_lift_link" [mani_skill/agents/robots/fetch/fetch.py:142-165](). This ensures that IK calculations are performed relative to the robot's torso, allowing for more stable end-effector control.

Sources: [mani_skill/agents/robots/fetch/fetch.py:142-165]()

## Testing

The `test_ik_controller.py` module contains tests for the `PDEEPosController` and `PDEEPoseController`, verifying their behavior on both CPU and GPU simulations. These tests ensure that the end-effector pose achieved by the controllers is consistent across different backends and control modes.

Sources: [tests/test_ik_controller.py:1-96]()

## Kinematics Class Structure
Diagram: "Kinematics Class Structure"
```mermaid
classDiagram
    direction LR
    class Kinematics {
        +urdf_path: str
        +end_link: Link
        +articulation: Articulation
        +device: torch.device
        +active_joint_indices: torch.Tensor
        +use_gpu_ik: bool
        +compute_ik()
    }
    class Articulation {
        +get_qpos()
        +get_qvel()
    }
    class Link {
        +pose: Pose
        +name: str
    }
    class BaseController {
        +config: ControllerConfig
        +articulation: Articulation
        +scene: ManiSkillScene
    }
    class PDEEPosController {
        +kinematics: Kinematics
        +ee_link: Link
        +set_action()
    }
    class PDEEPoseController {
    }
    Kinematics "1" -- "1" Articulation : "uses"
    Kinematics "1" -- "1" Link : "references end_link"
    PDEEPosController "1" -- "1" Kinematics : "has a"
    PDEEPoseController --|> PDEEPosController
    PDEEPosController --|> BaseController
```
Sources: [mani_skill/agents/controllers/utils/kinematics.py:36-98], [mani_skill/agents/controllers/pd_ee_pose.py:23-46], [mani_skill/agents/controllers/base_controller.py:24-58]()

---

# Page: Supported Robots Catalog

# Supported Robots Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/generate_robot_docs.py](docs/generate_robot_docs.py)
- [docs/metadata/robot.json](docs/metadata/robot.json)
- [docs/source/_static/env_thumbnails/PickCubeWidowXAI-v1_rt_thumb_first.png](docs/source/_static/env_thumbnails/PickCubeWidowXAI-v1_rt_thumb_first.png)
- [docs/source/_static/env_thumbnails/PickCubeWidowXAI-v1_rt_thumb_last.png](docs/source/_static/env_thumbnails/PickCubeWidowXAI-v1_rt_thumb_last.png)
- [docs/source/_static/robot_images/widowxai.png](docs/source/_static/robot_images/widowxai.png)
- [docs/source/_static/robot_images/widowxai/front_collision.png](docs/source/_static/robot_images/widowxai/front_collision.png)
- [docs/source/_static/robot_images/widowxai/front_visual.png](docs/source/_static/robot_images/widowxai/front_visual.png)
- [docs/source/_static/robot_images/widowxai/side_collision.png](docs/source/_static/robot_images/widowxai/side_collision.png)
- [docs/source/_static/robot_images/widowxai/side_visual.png](docs/source/_static/robot_images/widowxai/side_visual.png)
- [docs/source/_static/robot_images/widowxai/thumbnail.png](docs/source/_static/robot_images/widowxai/thumbnail.png)
- [docs/source/robots/index.md](docs/source/robots/index.md)
- [mani_skill/agents/robots/__init__.py](mani_skill/agents/robots/__init__.py)
- [mani_skill/agents/robots/anymal/anymal_c.py](mani_skill/agents/robots/anymal/anymal_c.py)
- [mani_skill/agents/robots/floating_ability_hand/__init__.py](mani_skill/agents/robots/floating_ability_hand/__init__.py)
- [mani_skill/agents/robots/floating_ability_hand/floating_ability_hand.py](mani_skill/agents/robots/floating_ability_hand/floating_ability_hand.py)
- [mani_skill/agents/robots/floating_robotiq_2f_85_gripper/__init__.py](mani_skill/agents/robots/floating_robotiq_2f_85_gripper/__init__.py)
- [mani_skill/agents/robots/floating_robotiq_2f_85_gripper/floating_robotiq_2f_85_gripper.py](mani_skill/agents/robots/floating_robotiq_2f_85_gripper/floating_robotiq_2f_85_gripper.py)
- [mani_skill/agents/robots/humanoid/humanoid.py](mani_skill/agents/robots/humanoid/humanoid.py)
- [mani_skill/agents/robots/koch/koch.py](mani_skill/agents/robots/koch/koch.py)
- [mani_skill/agents/robots/panda/__init__.py](mani_skill/agents/robots/panda/__init__.py)
- [mani_skill/agents/robots/panda/panda_wristcam.py](mani_skill/agents/robots/panda/panda_wristcam.py)
- [mani_skill/agents/robots/so100/so_100.py](mani_skill/agents/robots/so100/so_100.py)
- [mani_skill/agents/robots/unitree_g1/__init__.py](mani_skill/agents/robots/unitree_g1/__init__.py)
- [mani_skill/agents/robots/unitree_g1/g1.py](mani_skill/agents/robots/unitree_g1/g1.py)
- [mani_skill/agents/robots/unitree_g1/g1_upper_body.py](mani_skill/agents/robots/unitree_g1/g1_upper_body.py)
- [mani_skill/agents/robots/unitree_go/__init__.py](mani_skill/agents/robots/unitree_go/__init__.py)
- [mani_skill/agents/robots/unitree_go/unitree_go2.py](mani_skill/agents/robots/unitree_go/unitree_go2.py)
- [mani_skill/agents/robots/unitree_h1/__init__.py](mani_skill/agents/robots/unitree_h1/__init__.py)
- [mani_skill/agents/robots/ur_e/ur_10e.py](mani_skill/agents/robots/ur_e/ur_10e.py)
- [mani_skill/agents/robots/widowx/widowx.py](mani_skill/agents/robots/widowx/widowx.py)
- [mani_skill/agents/robots/widowxai/__init__.py](mani_skill/agents/robots/widowxai/__init__.py)
- [mani_skill/agents/robots/widowxai/widowxai.py](mani_skill/agents/robots/widowxai/widowxai.py)
- [mani_skill/agents/robots/widowxai/widowxai_wristcam.py](mani_skill/agents/robots/widowxai/widowxai_wristcam.py)
- [mani_skill/agents/robots/xarm6/__init__.py](mani_skill/agents/robots/xarm6/__init__.py)
- [mani_skill/agents/robots/xlerobot/__init__.py](mani_skill/agents/robots/xlerobot/__init__.py)
- [mani_skill/agents/robots/xlerobot/xlerobot.py](mani_skill/agents/robots/xlerobot/xlerobot.py)
- [mani_skill/assets/robots/ability_hand/ability_hand_left_floating.urdf](mani_skill/assets/robots/ability_hand/ability_hand_left_floating.urdf)
- [mani_skill/assets/robots/ability_hand/ability_hand_right_floating.urdf](mani_skill/assets/robots/ability_hand/ability_hand_right_floating.urdf)
- [mani_skill/envs/tasks/dexterity/__init__.py](mani_skill/envs/tasks/dexterity/__init__.py)
- [mani_skill/envs/tasks/dexterity/insert_flower.py](mani_skill/envs/tasks/dexterity/insert_flower.py)
- [mani_skill/examples/motionplanning/so100/motionplanner.py](mani_skill/examples/motionplanning/so100/motionplanner.py)
- [mani_skill/examples/motionplanning/so100/run.py](mani_skill/examples/motionplanning/so100/run.py)
- [mani_skill/examples/motionplanning/so100/solutions/__init__.py](mani_skill/examples/motionplanning/so100/solutions/__init__.py)
- [mani_skill/examples/motionplanning/so100/solutions/pick_cube.py](mani_skill/examples/motionplanning/so100/solutions/pick_cube.py)
- [mani_skill/utils/assets/data.py](mani_skill/utils/assets/data.py)

</details>



This page provides a comprehensive catalog of all robots supported in ManiSkill, detailing their URDF paths, predefined keyframes, controller configurations, and the automated documentation generation pipeline. Understanding these aspects is crucial for developing, simulating, and customizing tasks involving robotic agents.

## Robot Overview

ManiSkill supports a diverse range of robotic agents, spanning industrial manipulators, mobile manipulators, dexterous hands, humanoids, and quadrupedal robots. Each robot is implemented as a subclass of `BaseAgent` [mani_skill/agents/base_agent.py](), encapsulating its URDF model, active joints, end-effector links, keyframes, and controller configurations.

The simulation fidelity and parameter realism of robot models are rated using a grading system inspired by MuJoCo Menagerie [docs/source/robots/index.md:14-22]():
- **A+**: Values are the product of proper system identification [docs/source/robots/index.md:18]().
- **A**: Values are realistic, but have not been properly identified [docs/source/robots/index.md:19]().
- **B**: Stable, but some values are unrealistic [docs/source/robots/index.md:20]().
- **C**: Conditionally stable, can be significantly improved [docs/source/robots/index.md:21]().

Robots utilized in official ManiSkill tasks are thoroughly tuned and tested for stability.

Sources:
[docs/source/robots/index.md:12-24]()
[mani_skill/agents/base_agent.py]()

## Robot Registration and Structure

Robots are registered using the `@register_agent` decorator [mani_skill/agents/registration.py](), which registers them into the global registry. Each robot agent class defines several key attributes and methods:

- `uid`: Unique string identifier for the robot agent [mani_skill/agents/robots/so100/so_100.py:19]().
- `urdf_path`: Filesystem or package asset path pointing to the robot's URDF model [mani_skill/agents/robots/so100/so_100.py:20]().
- `urdf_config`: Dictionary containing link-level and material-level physics property overrides (e.g., friction, patch radius) [mani_skill/agents/robots/so100/so_100.py:21-29]().
- `keyframes`: Dictionary mapping keyframe names to `Keyframe` dataclasses containing joint positions (`qpos`) and base poses (`pose`) [mani_skill/agents/robots/so100/so_100.py:31-40]().
- `_controller_configs`: Property returning a dictionary of available `ControllerConfig` instances [mani_skill/agents/robots/so100/so_100.py:54-86]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        BaseAgentSubclass["BaseAgent"]
        RegisterAgent["register_agent()"]
        KeyframeData["Keyframe"]
        ControllerDict["_controller_configs"]
    end

    RegisterAgent -->|registers| BaseAgentSubclass
    BaseAgentSubclass -->|specifies| uid["uid"]
    BaseAgentSubclass -->|specifies| urdf_path["urdf_path"]
    BaseAgentSubclass -->|specifies| urdf_config["urdf_config"]
    BaseAgentSubclass -->|contains| KeyframeData
    BaseAgentSubclass -->|defines| ControllerDict
    ControllerDict --> PDJointPos["PDJointPosControllerConfig"]
    ControllerDict --> PDDelta["PDJointPosControllerConfig (delta)"]
    ControllerDict --> Mimic["PDJointPosMimicControllerConfig"]
```
**Diagram: Robot Definition and Registration Architecture**

Sources:
[mani_skill/agents/base_agent.py]()
[mani_skill/agents/registration.py]()
[mani_skill/agents/robots/so100/so_100.py:17-86]()

---

## Supported Robots Catalog

Below is an exhaustive catalog of robot agents available within ManiSkill, categorized by morphology.

### Panda & Panda Stick
- **UIDs**: `panda`, `panda_stick`
- **URDF Paths**: `mani_skill/assets/robots/panda/panda_v2.urdf`, `mani_skill/assets/robots/panda/panda_stick.urdf`
- **End-Effector Link**: `panda_hand_tcp`
- **Keyframes**: `rest`
- **Controller Configurations**: Joint position/velocity, end-effector position/pose deltas/targets (`pd_joint_pos`, `pd_ee_delta_pose`, etc.).

Sources:
[mani_skill/agents/robots/panda/panda.py]()
[mani_skill/agents/robots/panda/panda_stick.py]()

### XArm6 (`xarm6_robotiq`, `xarm6_nogripper`)
- **UIDs**: `xarm6_robotiq`, `xarm6_nogripper`
- **URDF Paths**: `mani_skill/assets/robots/xarm6/xarm6_robotiq.urdf`, `mani_skill/assets/robots/xarm6/xarm6_nogripper.urdf`
- **End-Effector Link**: `eef` / `link6`
- **Keyframes**: `rest`, `zeros`, `stretch_j1` through `stretch_j6`.
- **Controller Configurations**: Comprehensive joint and end-effector controllers alongside Robotiq gripper mimic controllers.

Sources:
[mani_skill/agents/robots/xarm6/xarm6_robotiq.py]()
[mani_skill/agents/robots/xarm6/xarm6_nogripper.py]()

### Fetch (`fetch`)
- **UID**: `fetch`
- **URDF Path**: `mani_skill/assets/robots/fetch/fetch.urdf`
- **End-Effector Link**: `gripper_link`
- **Keyframes**: `rest`
- **Controller Configurations**: Arm, gripper, and mobile base velocity controllers (`PDBaseVelControllerConfig`).

Sources:
[mani_skill/agents/robots/fetch/fetch.py]()
[mani_skill/agents/robots/__init__.py:5]()

### SO-100 (`so100`)
- **UID**: `so100` [mani_skill/agents/robots/so100/so_100.py:19]()
- **URDF Path**: `mani_skill/assets/robots/so100/so100.urdf` [mani_skill/agents/robots/so100/so_100.py:20]()
- **End-Effector Link**: Midpoint between `Fixed_Jaw_tip` and `Moving_Jaw_tip` (`tcp_pose`) [mani_skill/agents/robots/so100/so_100.py:96-102]()
- **Keyframes**: `rest`, `zero` [mani_skill/agents/robots/so100/so_100.py:31-40]()
- **Controller Configurations**: `pd_joint_pos`, `pd_joint_delta_pos`, and `pd_joint_target_delta_pos` [mani_skill/agents/robots/so100/so_100.py:81-85]()

Sources:
[mani_skill/agents/robots/so100/so_100.py]()
[mani_skill/agents/robots/__init__.py:19]()

### Unitree Humanoids and Quadrupeds (`unitree_g1`, `unitree_h1`, `unitree_go2`, `unitree_go2_simplified_locomotion`)
- **UIDs**: `unitree_g1`, `unitree_g1_simplified_legs`, `unitree_h1`, `unitree_go2`, `unitree_go2_simplified_locomotion`
- **URDF Paths**: `mani_skill/assets/robots/g1_humanoid/g1.urdf`, `mani_skill/assets/robots/unitree_go2/urdf/go2_description.urdf`, etc. [mani_skill/agents/robots/unitree_g1/g1.py:13](), [mani_skill/agents/robots/unitree_go/unitree_go2.py:14]()
- **Keyframes**: `standing`, `right_knee_up`, `left_knee_up` [mani_skill/agents/robots/unitree_g1/g1.py:18-40]()
- **Controller Configurations**: Full body `pd_joint_pos` and `pd_joint_delta_pos` with `balance_passive_force=False` [mani_skill/agents/robots/unitree_g1/g1.py:153-158]()

Sources:
[mani_skill/agents/robots/unitree_g1/g1.py]()
[mani_skill/agents/robots/unitree_go/unitree_go2.py]()

### ANymal C (`anymal_c`)
- **UID**: `anymal_c` [mani_skill/agents/robots/anymal/anymal_c.py:14]()
- **URDF Path**: `mani_asset_dir/robots/anymal_c/urdf/anymal.urdf` [mani_skill/agents/robots/anymal/anymal_c.py:15]()
- **Keyframes**: `standing` [mani_skill/agents/robots/anymal/anymal_c.py:30-36]()
- **Controller Configurations**: PD joint position and delta position with automatic gravity compensation on non-root links [mani_skill/agents/robots/anymal/anymal_c.py:84-95]()

Sources:
[mani_skill/agents/robots/anymal/anymal_c.py]()

### Dexterous Hands & Floating Grippers
- **UIDs**: `allegro_hand_left`, `allegro_hand_right`, `allegro_hand_right_touch`, `dclaw`, `trifingerpro`, `floating_ability_hand_right`, `floating_ability_hand_left`, `floating_panda_gripper`, `floating_robotiq_2f_85_gripper`
- **Keyframes**: `rest`, `standing`, `open_facing_down`, `open_facing_up`, `open_facing_side` [mani_skill/agents/robots/floating_robotiq_2f_85_gripper/floating_robotiq_2f_85_gripper.py:33-46]()
- **Controller Configurations**: `PDJointPosControllerConfig`, `PDJointPosMimicControllerConfig`, and floating base XYZ/RPY joint controllers [mani_skill/agents/robots/floating_robotiq_2f_85_gripper/floating_robotiq_2f_85_gripper.py:56-128]()

Sources:
[mani_skill/agents/robots/allegro_hand/allegro_hand.py]()
[mani_skill/agents/robots/dclaw/dclaw.py]()
[mani_skill/agents/robots/floating_ability_hand/floating_ability_hand.py]()
[mani_skill/agents/robots/floating_robotiq_2f_85_gripper/floating_robotiq_2f_85_gripper.py]()

---

## Docs Generation Pipeline for Robot Pages

ManiSkill includes an automated documentation generator (`docs/generate_robot_docs.py`) that inspects the `mani_skill.agents.robots` module, loads robot metadata from `docs/metadata/robot.json`, renders preview thumbnails in an `EmptyEnv`, and generates Markdown documentation pages for each robot [docs/generate_robot_docs.py:1-134]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        RobotsModule["mani_skill.agents.robots"]
        Inspect["inspect.getmembers(robots)"]
        EmptyEnvClass["EmptyEnv"]
        Capture["capture_images(env)"]
        MetadataJSON["docs/metadata/robot.json"]
    end

    RobotsModule --> Inspect
    Inspect -->|filters BaseAgent classes| AgentClasses["agent_classes: List[BaseAgent]"]
    AgentClasses -->|instantiates| EmptyEnvClass
    MetadataJSON -->|supplies quality grades| DocsGen["docs/generate_robot_docs.py"]
    EmptyEnvClass -->|renders thumbnail views| Capture
    Capture -->|writes markdown| GeneratedDocs["docs/source/robots/index.md"]
```
### Key Functions in Documentation Generation
- `main(robot_id: str)`: Iterates through all discovered `BaseAgent` subclasses in `mani_skill.agents.robots`, retrieves metadata, renders front and side visual/collision thumbnails using `EmptyEnv`, and outputs Markdown galleries [docs/generate_robot_docs.py:57-134]().
- `capture_images(env: EmptyEnv)`: Automatically computes bounding boxes of the robot's visual meshes, positions a camera via `sapien_utils.look_at`, and captures high-resolution RGB arrays (`front` and `side`) [docs/generate_robot_docs.py:36-55]().

Sources:
[docs/generate_robot_docs.py:1-134]()
[docs/source/robots/index.md:1-15]()

---

# Page: Task Environments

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

# Page: Tabletop Manipulation Tasks

# Tabletop Manipulation Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/env_thumbnails/PullCubeTool-v1_rt_thumb_first.png](docs/source/_static/env_thumbnails/PullCubeTool-v1_rt_thumb_first.png)
- [docs/source/_static/env_thumbnails/PullCubeTool-v1_rt_thumb_last.png](docs/source/_static/env_thumbnails/PullCubeTool-v1_rt_thumb_last.png)
- [docs/source/user_guide/concepts/index.md](docs/source/user_guide/concepts/index.md)
- [docs/source/user_guide/tutorials/custom_tasks/intro.md](docs/source/user_guide/tutorials/custom_tasks/intro.md)
- [examples/baselines/ppo/examples.sh](examples/baselines/ppo/examples.sh)
- [figures/environment_demos/PokeCube-v1_rt.mp4](figures/environment_demos/PokeCube-v1_rt.mp4)
- [figures/environment_demos/PullCubeTool-v1_rt.mp4](figures/environment_demos/PullCubeTool-v1_rt.mp4)
- [mani_skill/assets/robots/humanoid/humanoid.xml](mani_skill/assets/robots/humanoid/humanoid.xml)
- [mani_skill/envs/tasks/control/humanoid.py](mani_skill/envs/tasks/control/humanoid.py)
- [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py](mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py)
- [mani_skill/envs/tasks/dexterity/rotate_valve.py](mani_skill/envs/tasks/dexterity/rotate_valve.py)
- [mani_skill/envs/tasks/drawing/draw_svg.py](mani_skill/envs/tasks/drawing/draw_svg.py)
- [mani_skill/envs/tasks/drawing/draw_triangle.py](mani_skill/envs/tasks/drawing/draw_triangle.py)
- [mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py](mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py)
- [mani_skill/envs/tasks/tabletop/assembling_kits.py](mani_skill/envs/tasks/tabletop/assembling_kits.py)
- [mani_skill/envs/tasks/tabletop/lift_peg_upright.py](mani_skill/envs/tasks/tabletop/lift_peg_upright.py)
- [mani_skill/envs/tasks/tabletop/peg_insertion_side.py](mani_skill/envs/tasks/tabletop/peg_insertion_side.py)
- [mani_skill/envs/tasks/tabletop/pick_clutter_ycb.py](mani_skill/envs/tasks/tabletop/pick_clutter_ycb.py)
- [mani_skill/envs/tasks/tabletop/pick_cube.py](mani_skill/envs/tasks/tabletop/pick_cube.py)
- [mani_skill/envs/tasks/tabletop/pick_single_ycb.py](mani_skill/envs/tasks/tabletop/pick_single_ycb.py)
- [mani_skill/envs/tasks/tabletop/plug_charger.py](mani_skill/envs/tasks/tabletop/plug_charger.py)
- [mani_skill/envs/tasks/tabletop/poke_cube.py](mani_skill/envs/tasks/tabletop/poke_cube.py)
- [mani_skill/envs/tasks/tabletop/pull_cube.py](mani_skill/envs/tasks/tabletop/pull_cube.py)
- [mani_skill/envs/tasks/tabletop/pull_cube_tool.py](mani_skill/envs/tasks/tabletop/pull_cube_tool.py)
- [mani_skill/envs/tasks/tabletop/push_cube.py](mani_skill/envs/tasks/tabletop/push_cube.py)
- [mani_skill/envs/tasks/tabletop/roll_ball.py](mani_skill/envs/tasks/tabletop/roll_ball.py)
- [mani_skill/envs/tasks/tabletop/stack_cube.py](mani_skill/envs/tasks/tabletop/stack_cube.py)
- [mani_skill/envs/tasks/tabletop/turn_faucet.py](mani_skill/envs/tasks/tabletop/turn_faucet.py)
- [mani_skill/envs/tasks/tabletop/two_robot_pick_cube.py](mani_skill/envs/tasks/tabletop/two_robot_pick_cube.py)
- [mani_skill/envs/tasks/tabletop/two_robot_stack_cube.py](mani_skill/envs/tasks/tabletop/two_robot_stack_cube.py)
- [mani_skill/examples/motionplanning/xarm6/__init__.py](mani_skill/examples/motionplanning/xarm6/__init__.py)
- [mani_skill/examples/motionplanning/xarm6/generate.sh](mani_skill/examples/motionplanning/xarm6/generate.sh)
- [mani_skill/examples/motionplanning/xarm6/motionplanner.py](mani_skill/examples/motionplanning/xarm6/motionplanner.py)
- [mani_skill/examples/motionplanning/xarm6/run.py](mani_skill/examples/motionplanning/xarm6/run.py)
- [mani_skill/examples/motionplanning/xarm6/solutions/__init__.py](mani_skill/examples/motionplanning/xarm6/solutions/__init__.py)
- [mani_skill/examples/motionplanning/xarm6/solutions/pick_cube.py](mani_skill/examples/motionplanning/xarm6/solutions/pick_cube.py)
- [mani_skill/examples/motionplanning/xarm6/solutions/plug_charger.py](mani_skill/examples/motionplanning/xarm6/solutions/plug_charger.py)
- [mani_skill/examples/motionplanning/xarm6/solutions/push_cube.py](mani_skill/examples/motionplanning/xarm6/solutions/push_cube.py)
- [mani_skill/examples/motionplanning/xarm6/solutions/stack_cube.py](mani_skill/examples/motionplanning/xarm6/solutions/stack_cube.py)
- [tests/utils.py](tests/utils.py)

</details>



## Overview and Purpose

The tabletop task suite in ManiSkill provides standardized environments for benchmarking robot manipulation capabilities on a planar table surface using GPU-parallelized and CPU physics simulation (`SAPIEN`). These tasks involve manipulators (such as `Panda`, `Fetch`, `XArm6Robotiq`, `SO100`, and `WidowXAI`) interacting with rigid bodies, articulated objects, and external datasets (e.g., YCB objects, PartNet-Mobility).

Key aspects of the tabletop task architecture include:
- Environment registration via `@register_env` [mani_skill/utils/registration.py:1-50]().
- Standardized scene construction using `TableSceneBuilder` [mani_skill/utils/scene_builder/table.py:1-50]().
- Lifecycle hooks separating scene loading (`_load_scene`) and episode reset (`_initialize_episode`).
- Batched tensor operations powered by `torch` for parallel execution across multiple sub-scenes (`num_envs`).

Sources:
- `mani_skill/envs/tasks/tabletop/pick_cube.py:33-48`()
- `mani_skill/utils/scene_builder/table.py`()

---

## Task Structure and Class Organization

All tabletop tasks inherit from `BaseEnv` (`mani_skill.envs.sapien_env.BaseEnv`) [docs/source/user_guide/tutorials/custom_tasks/intro.md:33-47](). They are registered under `mani_skill.envs.tasks.tabletop` [mani_skill/envs/tasks/tabletop/__init__.py:1-19]().

```mermaid
graph TD
    subgraph "Environment Registry Space"
        RegisterEnv["register_env decorator"]
    end
    subgraph "Core Class Space"
        BaseEnvClass["BaseEnv (mani_skill.envs.sapien_env.BaseEnv)"]
        TableTask["Tabletop Tasks (e.g., PickCubeEnv, PushCubeEnv)"]
    end
    subgraph "Scene & Agent Space"
        TableBuilder["TableSceneBuilder"]
        AgentBase["BaseAgent (Panda, Fetch)"]
    end
    
    RegisterEnv --> TableTask
    BaseEnvClass --> TableTask
    TableTask --> TableBuilder
    TableTask --> AgentBase
```

Sources:
- `docs/source/user_guide/tutorials/custom_tasks/intro.md:33-47`()
- `mani_skill/envs/sapien_env.py`()

---

## Common Implementation Patterns: PickCube Task Example

The `PickCubeEnv` class (`mani_skill/envs/tasks/tabletop/pick_cube.py`) defines the baseline task structure for pick-and-place manipulation.

```mermaid
graph TD
    subgraph "Lifecycle Flow Space"
        Reset["env.reset()"]
        Reconfig["_load_scene() / TableSceneBuilder.build()"]
        InitEp["_initialize_episode()"]
        Step["env.step()"]
        Eval["evaluate()"]
        Reward["compute_dense_reward()"]
    end
    
    Reset --> Reconfig
    Reconfig --> InitEp
    InitEp --> Step
    Step --> Eval
    Step --> Reward
```

- **Agent Loading (`_load_agent`)**: Initializes the robot at a fixed base pose (`sapien.Pose(p=[-0.615, 0, 0])`) [mani_skill/envs/tasks/tabletop/pick_cube.py:80-81]().
- **Scene Building (`_load_scene`)**: Instantiates `TableSceneBuilder`, builds a dynamic target cube via `actors.build_cube`, and sets up a kinematic goal site marker `actors.build_sphere` [mani_skill/envs/tasks/tabletop/pick_cube.py:83-104]().
- **Episode Initialization (`_initialize_episode`)**: Randomizes object position, orientation (`randomization.random_quaternions`), and goal coordinates across parallel environment indices (`env_idx`) [mani_skill/envs/tasks/tabletop/pick_cube.py:106-131]().
- **Evaluation (`evaluate`)**: Computes distance thresholds, grasp state (`self.agent.is_grasping`), and robot stability (`self.agent.is_static`) to determine task success [mani_skill/envs/tasks/tabletop/pick_cube.py:147-159]().

Sources:
- `mani_skill/envs/tasks/tabletop/pick_cube.py:33-178`()

---

## Scene Builder: TableSceneBuilder

The `TableSceneBuilder` class (`mani_skill.utils.scene_builder.table.TableSceneBuilder`) standardizes table and floor construction across tabletop tasks. It handles:
- Loading ground plane and table meshes or primitives.
- Configuring collision filters and visual materials.
- Providing `initialize(env_idx)` methods to reset table/floor states across batched sub-scenes.

Sources:
- `mani_skill/utils/scene_builder/table.py`()
- `mani_skill/envs/tasks/tabletop/push_cube.py:105-111`()

---

## Randomizations and Episode Initialization

Tabletop environments implement randomized initial conditions to ensure robust policy learning.
- **Pose Randomization**: Uniform sampling of XY coordinates within bounded regions (e.g., `[0.1, 0.1] x [-0.1, -0.1]`) using `torch.rand` and rotation sampling via `randomization.random_quaternions` [mani_skill/envs/tasks/tabletop/pick_cube.py:106-121]().
- **Object Model Randomization**: Tasks like `PickSingleYCBEnv` sample distinct object IDs from dataset metadata (`ASSET_DIR / "assets/mani_skill2_ycb/info_pick_v0.json"`) across parallel sub-scenes [mani_skill/envs/tasks/tabletop/pick_single_ycb.py:64-79]().

Sources:
- `mani_skill/envs/tasks/tabletop/pick_cube.py:106-131`()
- `mani_skill/envs/tasks/tabletop/pick_single_ycb.py:64-124`()

---

## Success Conditions and Reward Functions

- **Success Evaluation (`evaluate`)**: Returns a dictionary containing boolean flags (e.g., `success`, `is_obj_placed`, `is_robot_static`). Success typically requires Euclidean distance between object and goal to fall below `goal_thresh` (e.g., `0.025` meters) alongside zero-velocity checks [mani_skill/envs/tasks/tabletop/pick_cube.py:147-159]().
- **Dense Rewards (`compute_dense_reward`)**: Combines reaching distance (using negative tanh distance), grasp bonuses, and placement accuracy [mani_skill/envs/tasks/tabletop/pick_cube.py:161-178]().
- **Sparse Rewards**: Supported via `SUPPORTED_REWARD_MODES` where sparse indicators return 1.0 upon completion and 0.0 otherwise [mani_skill/envs/tasks/tabletop/turn_faucet.py:29]().

Sources:
- `mani_skill/envs/tasks/tabletop/pick_cube.py:147-178`()
- `mani_skill/envs/tasks/tabletop/turn_faucet.py:28-30`()

---

## Representative Tabletop Task Implementations

### PickSingleYCB
- **File**: `mani_skill/envs/tasks/tabletop/pick_single_ycb.py` [mani_skill/envs/tasks/tabletop/pick_single_ycb.py:1-27]().
- **Description**: Picks a random YCB object and moves it to a goal position [mani_skill/envs/tasks/tabletop/pick_single_ycb.py:28-30]().
- **Key Implementation**: Loads actors dynamically using `actors.get_actor_builder(self.scene, id=f"ycb:{model_id}")` and merges them via `Actor.merge` [mani_skill/envs/tasks/tabletop/pick_single_ycb.py:141-149]().

### PlugCharger
- **File**: `mani_skill/envs/tasks/tabletop/plug_charger.py` [mani_skill/envs/tasks/tabletop/plug_charger.py:20-22]().
- **Description**: Inserts a charger peg into a receptacle slot [mani_skill/envs/tasks/tabletop/plug_charger.py:22-33]().
- **Key Implementation**: Custom procedural generation of collision and visual geometries for the charger and receptacle using `_build_charger` and `_build_receptacle` helper methods [mani_skill/envs/tasks/tabletop/plug_charger.py:78-157]().

### TurnFaucet
- **File**: `mani_skill/envs/tasks/tabletop/turn_faucet.py` [mani_skill/envs/tasks/tabletop/turn_faucet.py:23-28]().
- **Description**: Turns an articulated faucet handle from the PartNet-Mobility dataset [mani_skill/envs/tasks/tabletop/turn_faucet.py:34-45]().
- **Key Implementation**: Loads articulations via `articulations.get_articulation_builder`, queries semantic joints for switch links, and configures joint friction and drive properties [mani_skill/envs/tasks/tabletop/turn_faucet.py:95-119]().

Sources:
- `mani_skill/envs/tasks/tabletop/pick_single_ycb.py:27-150`()
- `mani_skill/envs/tasks/tabletop/plug_charger.py:20-180`()
- `mani_skill/envs/tasks/tabletop/turn_faucet.py:23-125`()

---

## Data Flow and Execution Architecture

```mermaid
graph TD
    subgraph "User / Gym Space"
        GymMake["gym.make(env_id)"]
        EnvReset["env.reset(options)"]
        EnvStep["env.step(action)"]
    end
    
    subgraph "Tabletop Task Class Space"
        TaskClass["PickCubeEnv / PushCubeEnv"]
        LoadScene["_load_scene()"]
        InitEp["_initialize_episode()"]
        Evaluate["evaluate()"]
        RewardFn["compute_dense_reward()"]
    end
    
    subgraph "Simulation & Utility Space"
        TableBuilder["TableSceneBuilder"]
        ActorUtils["actors.build_cube / build_sphere"]
        SapienSim["SAPIEN PhysX GPU/CPU Engine"]
    end
    
    GymMake --> TaskClass
    EnvReset --> TaskClass
    TaskClass --> LoadScene
    LoadScene --> TableBuilder
    LoadScene --> ActorUtils
    LoadScene --> SapienSim
    EnvReset --> InitEp
    InitEp --> SapienSim
    EnvStep --> TaskClass
    TaskClass --> SapienSim
    SapienSim --> Evaluate
    SapienSim --> RewardFn
    Evaluate --> EnvStep
    RewardFn --> EnvStep
```

Sources:
- `mani_skill/envs/sapien_env.py`()
- `mani_skill/envs/tasks/tabletop/pick_cube.py:33-178`()
- `mani_skill/utils/scene_builder/table.py`()

---

# Page: Dexterity, Drawing, Quadruped, and Humanoid Tasks

# Dexterity, Drawing, Quadruped, and Humanoid Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/env_thumbnails/UnitreeG1TransportBox-v1_rt_thumb_first.png](docs/source/_static/env_thumbnails/UnitreeG1TransportBox-v1_rt_thumb_first.png)
- [docs/source/_static/env_thumbnails/UnitreeG1TransportBox-v1_rt_thumb_last.png](docs/source/_static/env_thumbnails/UnitreeG1TransportBox-v1_rt_thumb_last.png)
- [docs/source/tasks/humanoid/index.md](docs/source/tasks/humanoid/index.md)
- [figures/environment_demos/AnymalC-Spin-v1_rt.mp4](figures/environment_demos/AnymalC-Spin-v1_rt.mp4)
- [figures/environment_demos/TableTopFreeDraw-v1_rt.mp4](figures/environment_demos/TableTopFreeDraw-v1_rt.mp4)
- [figures/environment_demos/UnitreeG1TransportBox-v1_rt.mp4](figures/environment_demos/UnitreeG1TransportBox-v1_rt.mp4)
- [mani_skill/assets/robots/panda/panda_stick.urdf](mani_skill/assets/robots/panda/panda_stick.urdf)
- [mani_skill/envs/tasks/__init__.py](mani_skill/envs/tasks/__init__.py)
- [mani_skill/envs/tasks/control/__init__.py](mani_skill/envs/tasks/control/__init__.py)
- [mani_skill/envs/tasks/control/ant.py](mani_skill/envs/tasks/control/ant.py)
- [mani_skill/envs/tasks/control/assets/ant.xml](mani_skill/envs/tasks/control/assets/ant.xml)
- [mani_skill/envs/tasks/control/assets/hopper.xml](mani_skill/envs/tasks/control/assets/hopper.xml)
- [mani_skill/envs/tasks/control/cartpole.py](mani_skill/envs/tasks/control/cartpole.py)
- [mani_skill/envs/tasks/control/hopper.py](mani_skill/envs/tasks/control/hopper.py)
- [mani_skill/envs/tasks/digital_twins/__init__.py](mani_skill/envs/tasks/digital_twins/__init__.py)
- [mani_skill/envs/tasks/digital_twins/base_env.py](mani_skill/envs/tasks/digital_twins/base_env.py)
- [mani_skill/envs/tasks/drawing/__init__.py](mani_skill/envs/tasks/drawing/__init__.py)
- [mani_skill/envs/tasks/drawing/draw.py](mani_skill/envs/tasks/drawing/draw.py)
- [mani_skill/envs/tasks/humanoid/humanoid_pick_place.py](mani_skill/envs/tasks/humanoid/humanoid_pick_place.py)
- [mani_skill/envs/tasks/quadruped/__init__.py](mani_skill/envs/tasks/quadruped/__init__.py)
- [mani_skill/envs/tasks/quadruped/quadruped_spin.py](mani_skill/envs/tasks/quadruped/quadruped_spin.py)
- [mani_skill/envs/utils/rewards/common.py](mani_skill/envs/utils/rewards/common.py)
- [mani_skill/examples/teleoperation/interactive_panda.py](mani_skill/examples/teleoperation/interactive_panda.py)
- [mani_skill/utils/scene_builder/control/planar/scene_builder.py](mani_skill/utils/scene_builder/control/planar/scene_builder.py)

</details>



This page covers non-tabletop task families in ManiSkill, including fine-motor dexterity, trajectory drawing, quadruped locomotion/manipulation, humanoid bipedal manipulation and locomotion tasks, and classic control benchmarks ported from the DeepMind Control Suite (`dm_control`).

---

## Dexterity Tasks

Dexterity tasks evaluate multi-fingered hand manipulation and fine motor control. These environments leverage complex agents like the Allegro hand or specialized grippers interacting with complex geometries or articulated objects.

### `RotateSingleObjectInHand`

The `RotateSingleObjectInHand` task requires an agent to manipulate an object held in-hand (`AllegroHandRightTouch`) to a target orientation [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:24-24]().

- **Task Description**: Rotate an object (cube or YCB model) to match a target orientation quaternion.
- **Robot**: `AllegroHandRightTouch` [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:24-24]()
- **Difficulty Levels**:
  - Level 0: Fixed-size primitive cube.
  - Level 1: Randomized-size primitive cube.
  - Level 2+: Randomized YCB objects loaded via `actors.get_actor_builder` [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:136-136]().
- **Randomizations**: Object initial position noise (`obj_init_pos_noise`) [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:33-33](), geometry parameters [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:98-140](), and target rotation axis/angle [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:181-190]().
- **Success Condition**: Angular error between current and target orientation is below threshold.
- **Reward**: Dense reward combining cosine similarity of orientations and height penalties [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:200-214]().

```mermaid
graph TD
    A["RotateSingleObjectInHand"] --> B["_load_scene"]
    B --> C["TableSceneBuilder.build"]
    B --> D{"difficulty_level"}
    D -- "0 or 1" --> E["build_cube"]
    D -- "2+" --> F["actors.get_actor_builder"]
    A --> G["_initialize_episode"]
    G --> H["AllegroHandRightTouch.reset"]
    G --> I["Randomize Target Quaternion"]
    A --> J["compute_dense_ressor"]
    J --> K["Calculate Angular Distance"]
    J --> L["Return Reward Tensor"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style G fill:#fff,stroke:#333,stroke-width:2px
    style J fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [mani_skill/envs/tasks/dexterity/rotate_single_object_in_hand.py:24-214]()

### `RotateValve` and `InsertFlower`

- `RotateValve`: Utilizes a Panda robot to rotate articulated PartNet-Mobility valve handles to target joint angles [mani_skill/envs/tasks/tabletop/turn_faucet.py:84-163]().
- `InsertFlower`: Employs a floating multi-fingered hand (`FloatingAbilityHandRight`) to pick up a flower stem and insert it into a static vase [mani_skill/envs/tasks/dexterity/insert_flower.py:23-181]().

Sources: [mani_skill/envs/tasks/dexterity/rotate_valve.py](), [mani_skill/envs/tasks/dexterity/insert_flower.py:23-192]()

---

## Drawing Tasks

Drawing tasks evaluate precise end-effector path tracking on 2D planes.

- **`DrawTriangle` & `DrawSVG`**: The robot end-effector follows geometric or vector-graphics (SVG) target trajectories. Dense rewards measure Euclidean distance between the pen tip and the target path points at each control step.

Sources: [mani_skill/envs/tasks/drawing/draw.py]()

---

## Quadruped Tasks

Quadruped environments evaluate legged locomotion and end-effector reaching maneuvers using robots such as `ANYmalC` and `UnitreeGo2`.

### `QuadrupedReach` and `QuadrupedSpin`

- **`QuadrupedReach`**: The agent directs a specific foot to reach a randomized 3D target position while maintaining body stability.
- **`QuadrupedSpin`**: The quadruped robot executes in-place rotational turns to match target base yaw orientations.

```mermaid
graph TD
    A["BaseEnv"] --> B["QuadrupedEnv"]
    B --> C["AnymalC-Reach-v1"]
    B --> D["AnymalC-Spin-v1"]
    B --> E["UnitreeGo2-Reach-v1"]
    C --> F["_initialize_episode"]
    D --> F
    E --> F
    F --> G["Randomize Base Pose"]
    F --> H["Sample Target Foot/Heading"]
    C --> I["compute_dense_reward"]
    D --> I
    E --> I
    I --> J["Evaluate Distance/Yaw Error"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style I fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [mani_skill/envs/tasks/quadruped/quadruped_spin.py]()

---

## Humanoid Tasks

Humanoid tasks feature bipedal robots (e.g., Unitree G1, Unitree H1, and standard humanoids) performing full-body manipulation and standing/locomotion maneuvers.

### `UnitreeG1PlaceAppleInBowl-v1` & `UnitreeG1TransportBox-v1`

- **`UnitreeG1PlaceAppleInBowl-v1`**: Control the G1 humanoid right arm to grasp an apple and place it inside a randomized table-top bowl [docs/source/tasks/humanoid/index.md:69-83]().
- **`UnitreeG1TransportBox-v1`**: Transport a box object between two distinct tables [docs/source/tasks/humanoid/index.md:100-108]().

Sources: [docs/source/tasks/humanoid/index.md:1-114](), [mani_skill/envs/tasks/humanoid/humanoid_pick_place.py]()

---

## Control Tasks (`dm_control` Ports)

ManiSkill ports classic control benchmarks from the DeepMind Control Suite, rewriting them natively in PyTorch/SAPIEN for massive GPU parallelization.

### `HopperEnv`

- **Robot**: `HopperRobot` defined via MJCF [mani_skill/envs/tasks/control/hopper.py:33-35]()
- **Implementation**: Uses `PlanarSceneBuilder` to constrain movement to the XZ plane [mani_skill/envs/tasks/control/hopper.py:163-164]().
- **Reward Functions**: Based on forward velocity (`subtreelinvelx`) and torso height relative to the heel [mani_skill/envs/tasks/control/hopper.py:184-192]().

```mermaid
graph TD
    A["HopperEnv"] --> B["HopperRobot"]
    A --> C["PlanarSceneBuilder"]
    B --> D["assets/hopper.xml"]
    A --> E["_load_scene"]
    E --> C
    E --> D
    A --> F["_initialize_episode"]
    F --> G["Randomize qpos qvel"]
    A --> H["compute_dense_reward"]
    H --> I["subtreelinvelx"]
    H --> J["height"]
    H --> K["Control Effort Penalty"]

    style A fill:#fff,stroke:#333,stroke-width:2px
    style B fill:#fff,stroke:#333,stroke-width:2px
    style E fill:#fff,stroke:#333,stroke-width:2px
    style F fill:#fff,stroke:#333,stroke-width:2px
    style H fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [mani_skill/envs/tasks/control/hopper.py:24-214]()

### `CartpoleEnv`, `AntEnv`, and `Humanoid` Control Ports

- **`CartpoleEnv` (`MS-CartpoleBalance-v1`, `MS-CartpoleSwingUp-v1`)**: Balances or swings up a pole mounted on a sliding cart [mani_skill/envs/tasks/control/cartpole.py:1-192]().
- **`AntEnv` (`AntWalk`, `AntRun`)**: Quadrupedal locomotion tasks using a 3D ant robot model with ground contact force sensors [mani_skill/envs/tasks/control/ant.py:28-154]().
- **`HumanoidStand`, `HumanoidWalk`, `HumanoidRun`**: Bipedal locomotion control tasks adapting `dm_control` humanoid xml models [mani_skill/envs/tasks/control/__init__.py:3-]().

Sources: [mani_skill/envs/tasks/control/cartpole.py](), [mani_skill/envs/tasks/control/ant.py](), [mani_skill/envs/tasks/control/__init__.py]()

---

# Page: Mobile Manipulation and Scene-Based Tasks

# Mobile Manipulation and Scene-Based Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png](docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png)
- [docs/source/user_guide/datasets/images/scene_examples.png](docs/source/user_guide/datasets/images/scene_examples.png)
- [docs/source/user_guide/datasets/scenes.md](docs/source/user_guide/datasets/scenes.md)
- [mani_skill/envs/scenes/base_env.py](mani_skill/envs/scenes/base_env.py)
- [mani_skill/envs/tasks/mobile_manipulation/__init__.py](mani_skill/envs/tasks/mobile_manipulation/__init__.py)
- [mani_skill/envs/tasks/mobile_manipulation/robocasa/__init__.py](mani_skill/envs/tasks/mobile_manipulation/robocasa/__init__.py)
- [mani_skill/utils/download_asset.py](mani_skill/utils/download_asset.py)
- [mani_skill/utils/scene_builder/ai2thor/scene_builder.py](mani_skill/utils/scene_builder/ai2thor/scene_builder.py)
- [mani_skill/utils/scene_builder/ai2thor/variants.py](mani_skill/utils/scene_builder/ai2thor/variants.py)
- [mani_skill/utils/scene_builder/robocasa/scene_builder.py](mani_skill/utils/scene_builder/robocasa/scene_builder.py)

</details>



This page details the implementation of mobile manipulation tasks within ManiSkill, focusing on environments like `OpenCabinetDrawer` and various RoboCasa kitchen tasks. It also covers the `SceneManipulationEnv` base class, which facilitates the integration of complex scene builders such as ReplicaCAD, AI2THOR, and RoboCasa into task environments. The goal is to provide a comprehensive understanding of how these environments are constructed, how they leverage scene builders, and their key features.

## Mobile Manipulation Tasks

ManiSkill includes several mobile manipulation tasks that involve a mobile robot interacting with objects in a larger scene. These tasks often require navigation, precise manipulation, and interaction with articulated objects.

### OpenCabinetDrawer

The `OpenCabinetDrawer-v1` environment challenges the Fetch mobile manipulation robot to navigate to a cabinet and open a specific drawer.

**Task Description:**
The Fetch robot must approach a target cabinet and open a designated drawer.

**Randomizations:**
- The robot's initial position is randomized 1.6 to 1.8 meters from the cabinet, facing it.
- The robot's base orientation is randomized within -9 to 9 degrees.
- The cabinet itself is randomly sampled from PartNetMobility cabinets that contain drawers.
- The specific drawer to be opened is randomly selected from the available drawers.
[mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:34-49]()

**Success Conditions:**
The drawer must be opened at least 90% of its full extent, and the drawer link's angular and linear velocities must be low.
[mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:51-52]()

**Goal Specification:**
A 3D goal position is provided, centered at the center of mass of the handle mesh of the target drawer. This goal is also visualized in human renders.
[mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:48-49]()

**Implementation Details:**
- The environment uses the `Fetch` robot.
- `_default_sim_config` specifies `GPUMemoryConfig` with increased capacities for rigid contacts and patches, reflecting the complexity of the scene.
[mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:91-96]()
- `_load_scene` builds a ground plane and then loads cabinets using `_load_cabinets`. Collision bits are set for the ground and cabinets to manage interactions with the Fetch robot's wheels.
[mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:112-126]()
- `_load_cabinets` samples cabinet models from `self.all_model_ids` (derived from `partnet_mobility/meta/info_cabinet_drawer_train.json`) and builds them as `Articulation` objects. It also identifies and stores the target handle links.
[mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:128-170]()
- The `Articulation.merge` and `Link.merge` methods are used to combine individual cabinet and link objects into batched `Articulation` and `Link` instances for efficient GPU simulation.
[mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:172-173]()

Sources:
- [mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:34-52]()
- [mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:91-96]()
- [mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:112-126]()
- [mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:128-170]()
- [mani_skill/envs/tasks/mobile_manipulation/open_cabinet_drawer.py:172-173]()

### RoboCasa Kitchen Tasks

RoboCasa kitchen tasks leverage the `RoboCasaSceneBuilder` to create diverse kitchen environments. These tasks are designed for mobile manipulation, often involving interaction with various kitchen appliances and objects.

**Key Features:**
- **Heterogeneous GPU Simulation:** ManiSkill supports heterogeneous GPU simulation, where each parallel environment can feature different objects and textures. This is particularly useful for RoboCasa scenes, allowing for diverse kitchen layouts and object configurations across parallel environments.
- **Scene Diversity:** RoboCasa provides a large number of procedurally generated scenes, enabling robust training and evaluation of mobile manipulation policies.
- **Fetch Robot Integration:** These tasks are typically designed for the `Fetch` robot, which is well-suited for navigation and manipulation in complex indoor environments.

**Example Usage:**
To explore RoboCasa kitchen scenes, you can use the `RoboCasaKitchen-v1` environment with the `demo_random_action` script:
```bash
python -m mani_skill.examples.demo_random_action \
  -e "RoboCasaKitchen-v1" \
  -n 4 -s 0 1 2 3 \
  --render-mode="human" -r "fetch"
```
This command loads 4 environments, sampling scenes with seeds 0, 1, 2, and 3, and uses the Fetch robot.
[docs/source/user_guide/datasets/scenes.md:37-42]()

Sources:
- [docs/source/user_guide/datasets/scenes.md:37-42]()
- [docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png]()

## SceneManipulationEnv Base Class

The `SceneManipulationEnv` class serves as a foundational environment for tasks involving complex scenes. It is designed to be flexible, allowing different `SceneBuilder` implementations to define the scene's structure and contents [mani_skill/envs/scenes/base_env.py:20-38]().

**Purpose:**
`SceneManipulationEnv` provides a base for simulating manipulation tasks in more intricate environments. While it doesn't define specific success/failure metrics or rewards itself, it sets up the infrastructure for tasks built upon it.
[mani_skill/envs/scenes/base_env.py:21-24]()

**Initialization Parameters:**
- `robot_uids`: Specifies the robot to be used (default: "fetch").
- `scene_builder_cls`: The `SceneBuilder` class to instantiate for building the scene. This can be a string (e.g., "ReplicaCAD") or a direct class reference. Supported builders include ReplicaCAD, AI2THOR, and RoboCasa.
- `build_config_idxs`: Indices for static scene configurations.
- `init_config_idxs`: Indices for additional initialization options.
- `num_envs`: Number of parallel environments.
- `reconfiguration_freq`: How often the environment reconfigures during resets.
[mani_skill/envs/scenes/base_env.py:40-52]()

**Key Methods and Properties:**
- `_default_sim_config`: Configures the simulation, often with increased `GPUMemoryConfig` for large scenes.
[mani_skill/envs/scenes/base_env.py:75-82]()
- `reset(seed, options)`: Handles environment resets, including reconfiguring the scene if `reconfigure=True` is specified in `options`. It manages `build_config_idxs` and `init_config_idxs`.
[mani_skill/envs/scenes/base_env.py:84-105]()
- `_load_lighting(options)`: Loads lighting, deferring to the `scene_builder` if it handles lighting.
[mani_skill/envs/scenes/base_env.py:107-110]()
- `_load_agent(options)`: Loads the robot agent at the pose specified by the `scene_builder`.
[mani_skill/envs/scenes/base_env.py:112-116]()
- `_load_scene(options)`: Calls the `build` method of the `scene_builder` to construct the static elements of the scene, potentially using `build_config_idxs`.
[mani_skill/envs/scenes/base_env.py:118-126]()
- `_initialize_episode(env_idx, options)`: Calls the `initialize` method of the `scene_builder` to set up dynamic elements for the current episode, potentially using `init_config_idxs`.
[mani_skill/envs/scenes/base_env.py:128-141]()
- `evaluate()` and `compute_dense_reward()`: These methods are empty in the base class, as `SceneManipulationEnv` is for exploration/visualization and does not define task-specific metrics.
[mani_skill/envs/scenes/base_env.py:143-152]()

**Scene Builder Integration:**
The `SceneManipulationEnv` dynamically instantiates a `SceneBuilder` based on the `scene_builder_cls` parameter. This allows for a modular approach to scene creation.
[mani_skill/envs/scenes/base_env.py:54-58]()

```mermaid
graph TD
    SceneManipulationEnv["SceneManipulationEnv"] --> SceneBuilderSelection{SceneBuilder Selection};
    SceneBuilderSelection -- "scene_builder_cls (str)" --> REGISTERED_SCENE_BUILDERS["REGISTERED_SCENE_BUILDERS"];
    REGISTERED_SCENE_BUILDERS --> SceneBuilderInstance["SceneBuilder"];
    SceneBuilderSelection -- "scene_builder_cls (class)" --> SceneBuilderInstance;
    SceneBuilderInstance -- "build()" --> StaticElements["Static Scene Elements"];
    SceneBuilderInstance -- "initialize(env_idx)" --> DynamicElements["Dynamic Scene Elements"];
    SceneManipulationEnv -- "_load_scene()" --> SceneBuilderInstance;
    SceneManipulationEnv -- "_initialize_episode(env_idx)" --> SceneBuilderInstance;
    SceneManipulationEnv -- "_load_agent()" --> RobotAgent["BaseAgent / Fetch / Panda"];
    SceneBuilderInstance -- "robot_initial_pose" --> RobotAgent;
    SceneManipulationEnv -- "_default_sim_config" --> SimConfig["SimConfig"];
    SceneManipulationEnv -- "_default_sensor_configs" --> CameraConfig["CameraConfig"];
    SceneManipulationEnv -- "_default_human_render_camera_configs" --> RenderCamera["CameraConfig for Rendering"];
```
Title: SceneManipulationEnv Architecture
Sources:
- [mani_skill/envs/scenes/base_env.py:21-24]()
- [mani_skill/envs/scenes/base_env.py:40-52]()
- [mani_skill/envs/scenes/base_env.py:54-58]()
- [mani_skill/envs/scenes/base_env.py:75-82]()
- [mani_skill/envs/scenes/base_env.py:84-105]()
- [mani_skill/envs/scenes/base_env.py:107-110]()
- [mani_skill/envs/scenes/base_env.py:112-116]()
- [mani_skill/envs/scenes/base_env.py:118-126]()
- [mani_skill/envs/scenes/base_env.py:128-141]()
- [mani_skill/envs/scenes/base_env.py:143-152]()

## Complex Scene Builders

ManiSkill integrates with several complex scene builders to provide rich and diverse environments for manipulation tasks. These builders handle the loading and configuration of large-scale assets.

### ReplicaCADSceneBuilder

ReplicaCAD scenes are high-quality indoor environments. The `ReplicaCADSceneBuilder` is used to load these scenes into ManiSkill.

**Key Features:**
- **High-Quality Assets:** ReplicaCAD provides detailed 3D models of indoor spaces.
- **Exploration:** The `ReplicaCAD_SceneManipulation-v1` environment allows users to explore these scenes.

**Example Usage:**
```bash
python -m mani_skill.examples.demo_random_action \
  -e "ReplicaCAD_SceneManipulation-v1" \
  --render-mode="rgb_array" --record-dir="videos"
```
This command runs a headless simulation in a ReplicaCAD scene and records a video.
[docs/source/user_guide/datasets/scenes.md:30-32]()

Sources:
- [docs/source/user_guide/datasets/scenes.md:30-32]()

### AI2THORSceneBuilder

AI2THOR (Artificial Intelligence 2 Thor) scenes offer a wide variety of indoor environments with interactive objects. The `AI2THORBaseSceneBuilder` and its variants (e.g., `ArchitecTHOR_SceneManipulation-v1`) are used to integrate these scenes.

**Key Features:**
- **Diverse Indoor Environments:** AI2THOR provides numerous scenes like kitchens, living rooms, and bedrooms.
- **Interactive Objects:** Many objects in AI2THOR scenes are articulated (e.g., doors, drawers) or movable.
- **Semantic Information:** AI2THOR assets often come with rich semantic metadata, which can be leveraged for task definition and object interaction.

**Implementation Details (`AI2THORBaseSceneBuilder`):**
- **Asset Loading:** The builder loads GLB files for both the scene background and individual objects [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:145-149]().
- **Object Instantiation:** It iterates through `object_instances` in the scene configuration JSON to build `Actor` and `Articulation` objects [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:173-174]().
- **Static vs. Movable Objects:** The `_should_be_static` method determines if an object should be static or movable based on its semantic ID [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:98-108]().
- **Collision Handling:** Collision bits are set for background objects to prevent collisions with mobile robots like Fetch [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:240-243]().

**Example Usage:**
```bash
python -m mani_skill.examples.demo_random_action \
  -e "ArchitecTHOR_SceneManipulation-v1" --render-mode="human" \
  -s 3
```
This command opens a GUI for an ArchitecTHOR scene, sampled with seed 3.
[docs/source/user_guide/datasets/scenes.md:34-36]()

Sources:
- [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:98-108]()
- [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:145-149]()
- [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:173-174]()
- [mani_skill/utils/scene_builder/ai2thor/scene_builder.py:240-243]()
- [docs/source/user_guide/datasets/scenes.md:34-36]()

### RoboCasaSceneBuilder

The `RoboCasaSceneBuilder` is specifically designed for generating and loading RoboCasa kitchen environments [mani_skill/utils/scene_builder/robocasa/scene_builder.py:145-150]().

**Key Features:**
- **Procedural Generation:** RoboCasa scenes are often procedurally generated, offering high variability.
- **Kitchen-Specific Tasks:** These scenes are tailored for tasks involving kitchen appliances, utensils, and food items.
- **Heterogeneous Simulation:** As mentioned, RoboCasa scenes are excellent for demonstrating ManiSkill's ability to run heterogeneous simulations where each parallel environment can be unique.

**Example Usage:**
See the RoboCasa Kitchen Tasks section above for an example of running `RoboCasaKitchen-v1`.

Sources:
- [mani_skill/utils/scene_builder/robocasa/scene_builder.py:145-150]()
- [docs/source/user_guide/datasets/images/heterogeneous_robocasa_sim.png]()

## Integration with Task Environments

The scene builders are integrated into task environments through the `SceneManipulationEnv` base class or directly within specific task implementations.

**Example: `TurnFaucetEnv`**
The `TurnFaucetEnv` uses a `TableSceneBuilder` to set up a basic table environment, and then loads a PartNet-Mobility faucet as an `Articulation`.
[mani_skill/envs/tasks/tabletop/turn_faucet.py:80-83]()
It samples faucet models from `self.all_model_ids` and builds them using `articulations.get_articulation_builder`.
[mani_skill/envs/tasks/tabletop/turn_faucet.py:84-102]()
The environment then identifies a "switch" link within the faucet articulation as the target for manipulation.
[mani_skill/envs/tasks/tabletop/turn_faucet.py:111-117]()

**Example: `PickSingleYCBEnv`**
This environment uses a `TableSceneBuilder` and then loads a YCB object as an `Actor`.
[mani_skill/envs/tasks/tabletop/pick_single_ycb.py:116-119]()
It samples YCB object models from `self.all_model_ids` and builds them using `actors.get_actor_builder`.
[mani_skill/envs/tasks/tabletop/pick_single_ycb.py:123-147]()

**Example: `PickClutterYCBEnv`**
Similar to `PickSingleYCBEnv`, this environment also uses a `TableSceneBuilder`. It then loads multiple YCB objects to create a cluttered scene.
[mani_skill/envs/tasks/tabletop/pick_clutter_ycb.py:105-108]()
The `_load_model` method (implemented by `PickClutterYCBEnv`) is responsible for creating `ActorBuilder` instances for the YCB objects.
[mani_skill/envs/tasks/tabletop/pick_clutter_ycb.py:98-99]()

**Example: `AssemblingKitsEnv`**
This environment uses a `TableSceneBuilder` and then loads various kit components and shapes.
[mani_skill/envs/tasks/tabletop/assembling_kits.py:103-105]()
It samples episode configurations and then builds the kit and individual shapes as `Actor` objects, some static and some dynamic.
[mani_skill/envs/tasks/tabletop/assembling_kits.py:109-170]()

**Example: `PegInsertionSideEnv`**
This environment uses a `TableSceneBuilder` and then procedurally builds a box with a hole and a peg.
[mani_skill/envs/tasks/tabletop/peg_insertion_side.py:111-113]()
It randomizes the dimensions of the peg and box, then constructs them using `_build_box_with_hole` and `create_actor_builder`.
[mani_skill/envs/tasks/tabletop/peg_insertion_side.py:114-182]()

```mermaid
graph TD
    BaseEnv["BaseEnv"] --> SceneManipulationEnv["SceneManipulationEnv"];
    SceneManipulationEnv --> SceneBuilder["SceneBuilder"];

    SceneBuilder -- "ReplicaCAD" --> ReplicaCADSceneBuilder["ReplicaCADSceneBuilder"];
    SceneBuilder -- "AI2THOR" --> AI2THORBaseSceneBuilder["AI2THORBaseSceneBuilder"];
    SceneBuilder -- "RoboCasa" --> RoboCasaSceneBuilder["RoboCasaSceneBuilder"];
    SceneBuilder -- "Table" --> TableSceneBuilder["TableSceneBuilder"];

    TableSceneBuilder --> PickSingleYCBEnv["PickSingleYCBEnv"];
    TableSceneBuilder --> PickClutterYCBEnv["PickClutterYCBEnv"];
    TableSceneBuilder --> TurnFaucetEnv["TurnFaucetEnv"];
    TableSceneBuilder --> AssemblingKitsEnv["AssemblingKitsEnv"];
    TableSceneBuilder --> PegInsertionSideEnv["PegInsertionSideEnv"];

    SceneManipulationEnv --> OpenCabinetDrawerEnv["OpenCabinetDrawerEnv"];
    OpenCabinetDrawerEnv -- "PartNet-Mobility Cabinets" --> ArticulationBuilder["ArticulationBuilder"];

    subgraph Task Environments
        PickSingleYCBEnv; PickClutterYCBEnv; TurnFaucetEnv; AssemblingKitsEnv; PegInsertionSideEnv; OpenCabinetDrawerEnv;
    end

    subgraph Scene Builders
        ReplicaCADSceneBuilder; AI2THORBaseSceneBuilder; RoboCasaSceneBuilder; TableSceneBuilder;
    end
```
Title: Task Environment and Scene Builder Relationships
Sources:
- [mani_skill/envs/tasks/tabletop/turn_faucet.py:80-83]()
- [mani_skill/envs/tasks/tabletop/turn_faucet.py:84-102]()
- [mani_skill/envs/tasks/tabletop/turn_faucet.py:111-117]()
- [mani_skill/envs/tasks/tabletop/pick_single_ycb.py:116-119]()
- [mani_skill/envs/tasks/tabletop/pick_single_ycb.py:123-147]()
- [mani_skill/envs/tasks/tabletop/pick_clutter_ycb.py:105-108]()
- [mani_skill/envs/tasks/tabletop/pick_clutter_ycb.py:98-99]()
- [mani_skill/envs/tasks/tabletop/assembling_kits.py:103-105]()
- [mani_skill/envs/tasks/tabletop/assembling_kits.py:109-170]()
- [mani_skill/envs/tasks/tabletop/peg_insertion_side.py:111-113]()
- [mani_skill/envs/tasks/tabletop/peg_insertion_side.py:114-182]()

---

# Page: Digital Twins and Sim2Real Tasks

# Digital Twins and Sim2Real Tasks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/tutorials/sim2real/building_sim2real_envs.md](docs/source/user_guide/tutorials/sim2real/building_sim2real_envs.md)
- [docs/source/user_guide/tutorials/sim2real/index.md](docs/source/user_guide/tutorials/sim2real/index.md)
- [figures/environment_demos/TableTopFreeDraw-v1_rt.mp4](figures/environment_demos/TableTopFreeDraw-v1_rt.mp4)
- [mani_skill/agents/robots/lerobot/manipulator.py](mani_skill/agents/robots/lerobot/manipulator.py)
- [mani_skill/assets/robots/panda/panda_stick.urdf](mani_skill/assets/robots/panda/panda_stick.urdf)
- [mani_skill/assets/robots/so100/README.md](mani_skill/assets/robots/so100/README.md)
- [mani_skill/assets/robots/so100/meshes/Base.stl](mani_skill/assets/robots/so100/meshes/Base.stl)
- [mani_skill/assets/robots/so100/meshes/Base.stl.convex.stl](mani_skill/assets/robots/so100/meshes/Base.stl.convex.stl)
- [mani_skill/envs/sim2real_env.py](mani_skill/envs/sim2real_env.py)
- [mani_skill/envs/tasks/__init__.py](mani_skill/envs/tasks/__init__.py)
- [mani_skill/envs/tasks/digital_twins/__init__.py](mani_skill/envs/tasks/digital_twins/__init__.py)
- [mani_skill/envs/tasks/digital_twins/base_env.py](mani_skill/envs/tasks/digital_twins/base_env.py)
- [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py](mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py)
- [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py](mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py)
- [mani_skill/envs/tasks/drawing/__init__.py](mani_skill/envs/tasks/drawing/__init__.py)
- [mani_skill/envs/tasks/drawing/draw.py](mani_skill/envs/tasks/drawing/draw.py)
- [mani_skill/examples/teleoperation/interactive_panda.py](mani_skill/examples/teleoperation/interactive_panda.py)

</details>



This page documents the `BaseDigitalTwinEnv` class, which facilitates greenscreening and real2sim evaluation. It also covers `BridgeDatasetEval` environments, SO-100 arm grasp tasks, the `Sim2RealEnv` interface for deploying policies to real robots, and the overall sim2real workflow within ManiSkill.

## BaseDigitalTwinEnv: Greenscreening and Real2Sim Evaluation

The `BaseDigitalTwinEnv` [mani_skill/envs/tasks/digital_twins/base_env.py:16-40]() is a foundational environment class designed to simplify the creation of accurate simulated environments for real2sim and sim2real applications. It incorporates techniques like greenscreening to make simulated images more realistic and closer to the distribution of real-world data.

### Greenscreening Implementation

Greenscreening in `BaseDigitalTwinEnv` allows overlaying a real image onto the background of the simulated scene. This is particularly useful for tasks where the background is static or can be easily captured from the real environment.

To enable greenscreening in a custom task, you need to:
1.  Specify `rgb_overlay_paths` in your environment's `__init__` method, mapping camera names to the paths of your greenscreen images [mani_skill/envs/tasks/digital_twins/base_env.py:56-66]().
2.  Use `self.remove_object_from_greenscreen(object)` [mani_skill/envs/tasks/digital_twins/base_env.py:85-93]() to exclude specific actors, links, or articulations (e.g., the robot and target objects) from the greenscreen process. These objects will retain their simulated appearance, while the background will be replaced by the overlay image.

The `_green_sceen_rgb` method [mani_skill/envs/tasks/digital_twins/base_env.py:123-147]() performs the actual overlay. It uses the segmentation mask generated by the renderer to identify background pixels and replaces them with the corresponding pixels from the `overlay_img`. Objects specified in `_objects_to_remove_from_greenscreen` are identified by their `per_scene_id` [mani_skill/envs/tasks/digital_twins/base_env.py:101-106]() and are explicitly kept from being greenscreened.

The `rgb_overlay_mode` property [mani_skill/envs/tasks/digital_twins/base_env.py:48-49]() controls how the overlay is applied:
*   `"background"`: Normal greenscreening, replacing the background.
*   `"debug"`: Blends the original render and overlay 50/50, useful for debugging.
*   `"none"`: Disables greenscreening.

#### Greenscreening Workflow
```mermaid
graph TD
    A["BaseDigitalTwinEnv"] --> B{"rgb_overlay_paths"};
    B -- Yes --> C["_rgb_overlay_images"];
    B -- No --> D["No Greenscreen"];
    C --> E["super().__init__()"];
    E --> F["_load_scene()"];
    F --> G["remove_object_from_greenscreen()"];
    G --> H["_objects_to_remove_from_greenscreen"];
    H --> I["_after_reconfigure()"];
    I --> J["_segmentation_ids_to_keep"];
    J --> K["_get_obs_sensor_data()"];
    K --> L{"rgb_overlay_mode"};
    L -- None --> M["Return Original RGB"];
    L -- Active --> N["_green_sceen_rgb()"];
    N --> O["Return Greenscreened RGB"];
```
**Diagram 1: Greenscreening Data Flow**

Sources:
*   [mani_skill/envs/tasks/digital_twins/base_env.py:16-40]()
*   [mani_skill/envs/tasks/digital_twins/base_env.py:48-49]()
*   [mani_skill/envs/tasks/digital_twins/base_env.py:56-66]()
*   [mani_skill/envs/tasks/digital_twins/base_env.py:85-93]()
*   [mani_skill/envs/tasks/digital_twins/base_env.py:101-106]()
*   [mani_skill/envs/tasks/digital_twins/base_env.py:123-147]()

## BridgeDatasetEval Environments

The `BaseBridgeEnv` [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:154-156]() serves as the base class for digital twin environments specifically designed for the BridgeData v2 dataset. These environments are configured to closely mimic real-world setups, including specific camera configurations and robot parameters.

Key features of `BaseBridgeEnv`:
*   **Robot Configuration**: It uses specialized `WidowX250S` agents, `WidowX250SBridgeDatasetFlatTable` [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:28-126]() and `WidowX250SBridgeDatasetSink` [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:129-152](), which have tuned physical properties (stiffness, damping, force limits) and controller configurations to match the real WidowX250S robot used in the Bridge dataset.
*   **Camera Settings**: The `_sensor_configs` property [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:41-56]() defines the `3rd_view_camera` with specific pose, intrinsic parameters, width, and height to replicate the real camera used in the dataset (e.g., Logitech C920).
*   **Greenscreening**: It leverages the `BaseDigitalTwinEnv`'s greenscreening capabilities, with `rgb_overlay_paths` [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:181-193]() pointing to real inpainting images for different scene settings ("flat\_table" or "sink").
*   **Object Loading**: Objects are loaded based on `obj_names`, `xyz_configs`, and `quat_configs` provided during initialization, using a model database from the `BRIDGE_DATASET_ASSET_PATH` [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:26]().

### Example: WidowX250SBridgeDatasetFlatTable
This agent [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:28-126]() is configured for a flat table setup. Its `_controller_configs` [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:92-126]() include a `PDEEPoseControllerConfig` for the arm and a `PDJointPosMimicControllerConfig` for the gripper, with parameters carefully tuned for sim2real transfer.

Sources:
*   [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:26]()
*   [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:28-126]()
*   [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:41-56]()
*   [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:92-126]()
*   [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:129-152]()
*   [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:154-156]()
*   [mani_skill/envs/tasks/digital_twins/bridge_dataset_eval/base_env.py:181-193]()

## SO-100 Arm Grasp Tasks

The `SO100GraspCubeEnv` [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:56-68]() is an example of a digital twin task specifically designed for the SO-100 robotic arm. The objective is to grasp a cube and bring it to a target rest pose. This environment demonstrates advanced features like domain randomization and greenscreening.

### SO-100 Robot Agent
The `SO100` agent is defined with specific URDF configurations, including materials for the gripper jaws to ensure realistic friction. It also defines keyframes for common poses like "rest" and "zero".

The controller configurations for the SO-100 include joint position control variants, with `pd_joint_target_delta_pos` being particularly relevant for precise movements.

### Domain Randomization
`SO100GraspCubeEnv` supports extensive domain randomization, configured via `SO100GraspCubeDomainRandomizationConfig` [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:27-54](). This includes:
*   **Initial Qpos Noise**: Random noise added to the robot's initial joint positions [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:29]().
*   **Robot Color**: Randomization of robot link colors [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:30-34]().
*   **Lighting**: Randomization of scene lighting [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:35]().
*   **Camera Parameters**: Noise added to camera position, target, view rotation, and FOV [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:36-44](). This is implemented by mounting the camera to a camera mount actor [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:151-152]() and randomizing its pose during episode initialization.
*   **Cube Properties**: Randomization of cube size, friction, and color [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:47-51]().

### Greenscreening in SO100GraspCubeEnv
The `SO100GraspCubeEnv` also utilizes greenscreening. If `greenscreen_overlay_path` is provided during initialization, it sets `self.rgb_overlay_paths` for the `base_camera` [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:118-120](). The robot and the cube are explicitly removed from the greenscreen process, ensuring they are rendered realistically while the background is replaced.

Sources:
*   [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:27-54]()
*   [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:56-68]()
*   [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:118-120]()
*   [mani_skill/envs/tasks/digital_twins/so100_arm/grasp_cube.py:151-152]()

## Sim2RealEnv Interface for Deploying Policies to Real Robots

The `Sim2RealEnv` class [mani_skill/envs/sim2real_env.py:15-48]() provides a Gymnasium-compatible interface for controlling real-world robots, aiming to bridge the gap between simulation and reality. Its primary goal is to automatically configure the real environment to be as similar as possible to a given simulation environment, minimizing manual setup.

### Core Functionality
`Sim2RealEnv` inspects a `sim_env` (a Gymnasium environment) and attempts to align the real robot's configuration with it. This includes:
*   **Action Space Alignment**: Ensures the real environment uses the same action space and robot controller as the simulation environment.
*   **Observation Shape and Order**: Guarantees that observations from the real environment have the same shape and order as those from the simulation.
*   **Gymnasium Interface**: `Sim2RealEnv` itself adheres to the Gymnasium interface, allowing policies trained in simulation to be directly deployed and evaluated in the real world with minimal code changes.
*   **Wrapper Compatibility**: It supports applying Gymnasium wrappers to the `sim_env` before passing it to `Sim2RealEnv`, allowing the real environment to inherit the same observation/action processing.

### `LeRobotRealAgent`
The `LeRobotRealAgent` [mani_skill/agents/robots/lerobot/manipulator.py:24-34]() is a general class for controlling real robots via the LeRobot system. It acts as the `agent` parameter for `Sim2RealEnv`. It provides methods for:
*   `start()` and `stop()`: Connects and disconnects from the real robot [mani_skill/agents/robots/lerobot/manipulator.py:47-51]().
*   `set_target_qpos()`: Sends target joint positions to the real robot [mani_skill/agents/robots/lerobot/manipulator.py:53-62]().
*   `reset()`: Resets the real robot to a specified joint configuration [mani_skill/agents/robots/lerobot/manipulator.py:63-80]().
*   `capture_sensor_data()` and `get_sensor_data()`: Captures and retrieves sensor observations (e.g., camera images) from the real robot [mani_skill/agents/robots/lerobot/manipulator.py:81-103]().
*   `get_qpos()`: Reads the current joint positions from the real robot [mani_skill/agents/robots/lerobot/manipulator.py:105-121]().

### Sim2Real Workflow
The typical workflow involves:
1.  Creating a `sim_env` using `gym.make()`.
2.  Instantiating a real agent (e.g., `LeRobotRealAgent`) configured for your specific real robot.
3.  Creating the real environment by passing the `sim_env` and real agent to `Sim2RealEnv` [mani_skill/envs/sim2real_env.py:52-65]().
4.  Resetting both environments and then stepping through the environment using actions from a policy.

```mermaid
graph TD
    A["gym.make() (sim_env)"] --> B["Sim2RealEnv"]
    C["LeRobotRobot (LeRobot)"] --> D["LeRobotRealAgent"]
    D --> B
    B --> E["Sim2RealEnv Instance (real_env)"]
    E --> F["Policy Inference"]
    F -- "Action" --> E
    E -- "send_action()" --> D
    D --> C
    C -- "async_read()" --> D
    D --> E
```
**Diagram 2: Sim2RealEnv Integration**

Sources:
*   [mani_skill/envs/sim2real_env.py:15-48]()
*   [mani_skill/envs/sim2real_env.py:52-65]()
*   [mani_skill/agents/robots/lerobot/manipulator.py:24-34]()
*   [mani_skill/agents/robots/lerobot/manipulator.py:47-51]()
*   [mani_skill/agents/robots/lerobot/manipulator.py:53-62]()
*   [mani_skill/agents/robots/lerobot/manipulator.py:63-80]()
*   [mani_skill/agents/robots/lerobot/manipulator.py:81-103]()
*   [mani_skill/agents/robots/lerobot/manipulator.py:105-121]()

---

# Page: Custom Task Development

# Custom Task Development

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/tutorials/custom_robots.md](docs/source/user_guide/tutorials/custom_robots.md)
- [docs/source/user_guide/tutorials/custom_tasks/advanced.md](docs/source/user_guide/tutorials/custom_tasks/advanced.md)
- [docs/source/user_guide/tutorials/custom_tasks/intro.md](docs/source/user_guide/tutorials/custom_tasks/intro.md)
- [docs/source/user_guide/tutorials/domain_randomization.md](docs/source/user_guide/tutorials/domain_randomization.md)
- [docs/source/user_guide/tutorials/sim2real/sim2realenv.md](docs/source/user_guide/tutorials/sim2real/sim2realenv.md)
- [mani_skill/agents/robots/allegro_hand/allegro.py](mani_skill/agents/robots/allegro_hand/allegro.py)
- [mani_skill/agents/robots/dclaw/dclaw.py](mani_skill/agents/robots/dclaw/dclaw.py)
- [mani_skill/agents/robots/trifingerpro/trifingerpro.py](mani_skill/agents/robots/trifingerpro/trifingerpro.py)
- [mani_skill/envs/minimal_template.py](mani_skill/envs/minimal_template.py)
- [mani_skill/envs/tasks/mobile_manipulation/robocasa/kitchen.py](mani_skill/envs/tasks/mobile_manipulation/robocasa/kitchen.py)
- [mani_skill/envs/tasks/tabletop/pick_cube.py](mani_skill/envs/tasks/tabletop/pick_cube.py)
- [mani_skill/envs/tasks/tabletop/push_cube.py](mani_skill/envs/tasks/tabletop/push_cube.py)
- [mani_skill/envs/tasks/tabletop/roll_ball.py](mani_skill/envs/tasks/tabletop/roll_ball.py)
- [mani_skill/envs/template.py](mani_skill/envs/template.py)
- [mani_skill/examples/demo_robot.py](mani_skill/examples/demo_robot.py)
- [mani_skill/sensors/base_sensor.py](mani_skill/sensors/base_sensor.py)
- [mani_skill/sensors/camera.py](mani_skill/sensors/camera.py)
- [mani_skill/utils/building/_mjcf_loader.py](mani_skill/utils/building/_mjcf_loader.py)
- [mani_skill/utils/common.py](mani_skill/utils/common.py)
- [mani_skill/utils/structs/actor.py](mani_skill/utils/structs/actor.py)
- [mani_skill/utils/structs/articulation.py](mani_skill/utils/structs/articulation.py)
- [mani_skill/utils/structs/articulation_joint.py](mani_skill/utils/structs/articulation_joint.py)
- [mani_skill/utils/structs/base.py](mani_skill/utils/structs/base.py)
- [mani_skill/utils/structs/link.py](mani_skill/utils/structs/link.py)
- [mani_skill/utils/structs/pose.py](mani_skill/utils/structs/pose.py)
- [mani_skill/utils/structs/render_camera.py](mani_skill/utils/structs/render_camera.py)
- [tests/utils.py](tests/utils.py)

</details>



This page provides a tutorial-oriented guide on developing custom tasks within the ManiSkill framework. It covers the essential steps from setting up the task class and loading assets to implementing episode logic, reward functions, and handling advanced features like heterogeneous objects and multi-robot setups. The goal is to equip developers with the knowledge to create robust and flexible simulation environments for robot learning.

## Setting up the Task Class

All custom tasks in ManiSkill are defined as Python classes that inherit from `mani_skill.envs.sapien_env.BaseEnv` [mani_skill/envs/sapien_env.py](). This class provides the fundamental structure and integration with the SAPIEN simulator and Gymnasium API. To make your task discoverable and instantiable via `gym.make()`, you must register it using the `@register_env` decorator [mani_skill/utils/registration.py]().

The decorator requires an `env_id` (a unique string identifier for your environment) and `max_episode_steps`, which defines the maximum number of simulation steps an episode can run before termination.

```python
import sapien
from mani_skill.utils import sapien_utils, common
from mani_skill.envs.sapien_env import BaseEnv
from mani_skill.utils.registration import register_env

@register_env("MyCustomTask-v0", max_episode_steps=100)
class MyCustomTaskEnv(BaseEnv):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
```
[mani_skill/envs/tasks/tabletop/push_cube.py:37-46]()

The `__init__` method of your custom task class should call `super().__init__(*args, **kwargs)` to ensure proper initialization of the `BaseEnv`.

Sources:
- [mani_skill/envs/sapien_env.py]()
- [mani_skill/utils/registration.py]()
- [mani_skill/envs/tasks/tabletop/push_cube.py:37-46]()
- [docs/source/user_guide/tutorials/custom_tasks/intro.md:33-47]()

## Environment Lifecycle: `_load_scene` and `_initialize_episode`

ManiSkill environments follow a distinct lifecycle, primarily managed by two key methods: `_load_scene` and `_initialize_episode`. Understanding their roles is crucial for proper task development.

### `_load_scene`: Scene Configuration and Asset Loading

The `_load_scene` method is called once during the environment's initial setup (reconfiguration). Its purpose is to load all static and dynamic assets, robots, and define the scene's physical properties. At this stage, you define the initial poses of objects, ensuring they do not collide. State randomization (e.g., object velocities, joint positions) is handled in `_initialize_episode`.

#### Building Robots

Robots are integrated into the environment through the `_load_agent` method, which is typically overridden to specify the robot's initial pose. ManiSkill automatically handles the loading of the robot model itself based on the `robot_uids` parameter passed during initialization.

```python
from mani_skill.agents.robots import Fetch, Panda

class MyCustomTaskEnv(BaseEnv):
    SUPPORTED_ROBOTS = ["panda", "fetch"]
    agent: Union[Panda, Fetch]

    def __init__(self, *args, robot_uids="panda", **kwargs):
        super().__init__(*args, robot_uids=robot_uids, **kwargs)

    def _load_agent(self, options: dict):
        # Set a reasonable initial pose for the agent
        super()._load_agent(options, sapien.Pose(p=[-0.615, 0, 0]))
```
[mani_skill/envs/tasks/tabletop/push_cube.py:54-56]()
[mani_skill/envs/tasks/tabletop/push_cube.py:101-104]()

The `SUPPORTED_ROBOTS` class attribute [mani_skill/envs/tasks/tabletop/push_cube.py:54]() can be used to restrict which robots are allowed in the task. The `agent` attribute will then be typed accordingly [mani_skill/envs/tasks/tabletop/push_cube.py:56](). For multi-robot setups, `robot_uids` can be a tuple of robot identifiers, and `self.agent.agents` will provide access to individual robot agents [docs/source/user_guide/tutorials/custom_tasks/intro.md:78-79]().

#### Building Actors

Actors are non-articulated objects in the scene. You create them using `self.scene.create_actor_builder()` [mani_skill/envs/scene.py:200]() and then add collision and visual shapes.

```python
import sapien
from mani_skill.utils.building import actors
from mani_skill.utils.structs import Pose

class MyCustomTaskEnv(BaseEnv):
    cube_half_size = 0.02

    def _load_scene(self, options: dict):
        # Example: Building a dynamic cube
        self.obj = actors.build_cube(
            self.scene,
            half_size=self.cube_half_size,
            color=np.array([12, 42, 160, 255]) / 255,
            name="cube",
            body_type="dynamic", # Allows the cube to move
            initial_pose=sapien.Pose(p=[0, 0, self.cube_half_size]),
        )

        # Example: Building a kinematic goal region (visual only)
        self.goal_region = actors.build_red_white_target(
            self.scene,
            radius=0.1,
            thickness=1e-5,
            name="goal_region",
            add_collision=False, # No physical interaction
            body_type="kinematic", # Stays in place
            initial_pose=sapien.Pose(p=[0, 0, 1e-3]),
        )
```
[mani_skill/envs/tasks/tabletop/push_cube.py:115-135]()

- `body_type="dynamic"`: The object will be affected by physics and can be moved.
- `body_type="kinematic"`: The object can be moved programmatically but is not affected by physics.
- `add_collision=False`: The object will not have collision shapes and will not interact physically with other objects. This is useful for purely visual elements like goal markers.

You can also use pre-built scene builders like `TableSceneBuilder` [mani_skill/utils/scene_builder/table.py]() to quickly set up common environments.

```python
from mani_skill.utils.scene_builder.table import TableSceneBuilder

class MyCustomTaskEnv(BaseEnv):
    def _load_scene(self, options: dict):
        self.table_scene = TableSceneBuilder(env=self)
        self.table_scene.build()
```
[mani_skill/envs/tasks/tabletop/push_cube.py:107-110]()

#### Hiding Objects

Objects can be hidden from visual observations by adding them to `self._hidden_objects` [mani_skill/envs/sapien_env.py:100](). This is useful for elements that are part of the scene but should not be visible to the agent or in recorded videos.

```python
class MyCustomTaskEnv(BaseEnv):
    def _load_scene(self, options: dict):
        # ... load self.goal_region ...
        self._hidden_objects.append(self.goal_region)
```
[mani_skill/envs/tasks/tabletop/push_cube.py:138-141]()

### Diagram: `_load_scene` Flow Mapping
```mermaid
graph TD
    A["gym.make('MyCustomTask-v0')"] --> B["MyCustomTaskEnv.__init__"]
    B --> C["BaseEnv.__init__"]
    C --> D["BaseEnv._reconfigure"]
    D --> E["MyCustomTaskEnv._load_agent(options)"]
    E --> F["super()._load_agent(options, initial_robot_pose)"]
    D --> G["MyCustomTaskEnv._load_scene(options)"]
    G --> H["TableSceneBuilder.build()"]
    G --> I["self.scene.create_actor_builder()"]
    I --> J["ActorBuilder.add_box_collision()"]
    J --> K["ActorBuilder.add_box_visual()"]
    K --> L["ActorBuilder.build()"]
    G --> M["actors.build_red_white_target()"]
    M --> N["BaseEnv._hidden_objects.append()"]
    N --> O["Scene fully configured"]
```
Sources:
- [mani_skill/envs/sapien_env.py]()
- [mani_skill/envs/tasks/tabletop/push_cube.py:37-141]()
- [mani_skill/utils/scene_builder/table.py]()

### `_initialize_episode`: Episode Initialization and Randomization

The `_initialize_episode` method is called at the beginning of every episode (i.e., every `env.reset()` call). Its primary role is to randomize the initial states of objects and agents, set up task-specific goals, and perform any other episode-specific setup. This method supports partial resets, meaning it can initialize a subset of parallel environments specified by `env_idx`.

```python
import torch
from mani_skill.utils.structs import Pose

class MyCustomTaskEnv(BaseEnv):
    def _initialize_episode(self, env_idx: torch.Tensor, options: dict):
        with torch.device(self.device):
            b = len(env_idx) # Number of environments to reset

            # Initialize scene builder (e.g., table)
            self.table_scene.initialize(env_idx)

            # Randomize cube position
            xy = self._episode_rng.uniform([-0.1, -0.1], [0.1, 0.1], (b, 2))
            z = self.cube_half_size
            q = [1, 0, 0, 0] # No rotation
            self.obj.set_pose(Pose.create_from_pq(p=torch.hstack([xy, z * torch.ones(b, 1)]), q=q))

            # Randomize robot initial joint positions
            qpos = self.agent.robot.get_qpos(env_idx)
            qpos += self._episode_rng.uniform(-self.robot_init_qpos_noise, self.robot_init_qpos_noise, qpos.shape)
            self.agent.robot.set_qpos(qpos, env_idx)

            # Set goal position
            goal_xy = xy + torch.tensor([0.1 + self.goal_radius, 0])
            goal_z = 1e-3
            self.goal_region.set_pose(Pose.create_from_pq(p=torch.hstack([goal_xy, goal_z * torch.ones(b, 1)]), q=q))
```
[mani_skill/envs/tasks/tabletop/push_cube.py:143-174]()

Key aspects:
- **`env_idx`**: A `torch.Tensor` indicating which parallel environments are being reset. All operations should be batched and apply only to these indices.
- **`torch.device(self.device)`**: Use this context manager to ensure all newly created tensors are on the correct device (CPU or GPU) [mani_skill/envs/tasks/tabletop/push_cube.py:144]().
- **`self._episode_rng`**: A batched random number generator [mani_skill/envs/utils/randomization/batched_rng.py]() that ensures reproducibility across parallel environments and different simulation backends (CPU/GPU).
- **`set_pose()` and `set_qpos()`**: These methods are used to set the initial poses of actors and joint positions of articulations, respectively. They are batched operations.

### Diagram: `_initialize_episode` Execution Flow
```mermaid
graph TD
    A["env.reset()"] --> B["BaseEnv.reset"]
    B --> C["BaseEnv._initialize_episode(env_idx, options)"]
    C --> D["torch.device(self.device)"]
    D --> E["TableSceneBuilder.initialize(env_idx)"]
    D --> F["BatchedRNG.uniform()"]
    F --> G["Actor.set_pose()"]
    D --> H["Articulation.get_qpos(env_idx)"]
    H --> I["Articulation.set_qpos()"]
    D --> J["Actor.set_pose(goal_region)"]
    J --> K["Episode initialized"]
```
Sources:
- [mani_skill/envs/sapien_env.py]()
- [mani_skill/envs/tasks/tabletop/push_cube.py:143-174]()

## Success/Failure Conditions and Rewards

These functions are called at every simulation step to determine episode termination and compute rewards.

### `evaluate`: Success and Failure Conditions

The `evaluate` method determines if the current episode is successful or has failed. It returns a dictionary containing boolean flags for `is_success` and `is_truncated` (for time limits, handled by `BaseEnv`).

```python
import torch

class MyCustomTaskEnv(BaseEnv):
    goal_radius = 0.1

    def evaluate(self, obs: dict) -> dict[str, torch.Tensor]:
        # Check if cube is within goal region and on the table
        is_obj_placed = self.obj.check_target_reach(
            target_pose=self.goal_region.pose,
            target_radius=self.goal_radius,
            xyz_tolerance=0.02, # Z-tolerance for being on the table
            xy_tolerance=self.goal_radius,
        )
        return {"is_success": is_obj_placed}
```
[mani_skill/envs/tasks/tabletop/push_cube.py:176-184]()

The `check_target_reach` utility [mani_skill/utils/structs/actor.py:200]() is a convenient way to check if an object's position is within a certain tolerance of a target pose.

### `compute_dense_reward`: Custom Reward Function

The `compute_dense_reward` method calculates a continuous reward signal for the agent. This is crucial for reinforcement learning tasks.

```python
import torch

class MyCustomTaskEnv(BaseEnv):
    def compute_dense_reward(self, obs: dict, action: torch.Tensor) -> torch.Tensor:
        # Distance from cube to goal
        obj_to_goal_dist = self.obj.pose.p[:, :2].norm(dim=1)

        # Distance from end-effector to cube
        ee_to_obj_dist = self.agent.hand.pose.p[:, :2].norm(dim=1)

        # Combine distances for a shaped reward
        reward = -obj_to_goal_dist - 0.1 * ee_to_obj_dist
        return reward
```
[mani_skill/envs/tasks/tabletop/push_cube.py:186-193]()

This example shows a simple reward based on Euclidean distances. More complex rewards might involve contact forces, object orientations, or task-specific progress metrics.

Sources:
- [mani_skill/envs/tasks/tabletop/push_cube.py:176-193]()
- [mani_skill/utils/structs/actor.py:200]()

## Observations and Sensors

ManiSkill environments provide various observation modes. You can configure cameras and other sensors to capture specific data.

### `_default_sensor_configs` and `_default_human_render_camera_configs`

These properties define the cameras used for agent observations and human rendering, respectively. They return `CameraConfig` objects [mani_skill/sensors/camera.py:10]().

```python
import numpy as np
from mani_skill.sensors.camera import CameraConfig
from mani_skill.utils import sapien_utils

class MyCustomTaskEnv(BaseEnv):
    @property
    def _default_sensor_configs(self):
        # Camera for agent observations
        pose = sapien_utils.look_at(eye=[0.3, 0, 0.6], target=[-0.1, 0, 0.1])
        return [
            CameraConfig(
                "base_camera",
                pose=pose,
                width=128,
                height=128,
                fov=np.pi / 2,
                near=0.01,
                far=100,
            )
        ]

    @property
    def _default_human_render_camera_configs(self):
        # Camera for human rendering (e.g., `env.render_rgb_array()`)
        pose = sapien_utils.look_at([0.6, 0.7, 0.6], [0.0, 0.0, 0.35])
        return CameraConfig(
            "render_camera", pose=pose, width=512, height=512, fov=1, near=0.01, far=100
        )
```
[mani_skill/envs/tasks/tabletop/push_cube.py:76-99]()

- `CameraConfig`: Specifies camera properties like name, pose, resolution, field of view, and clipping planes.
- `sapien_utils.look_at()`: A helper function to easily define camera poses.

Sources:
- [mani_skill/envs/tasks/tabletop/push_cube.py:76-99]()
- [mani_skill/sensors/camera.py:10]()

## Advanced Patterns

### Heterogeneous Objects with Scene Masks and Merging

ManiSkill supports simulating environments with different objects or configurations in parallel sub-scenes. This is achieved using **scene masks** during object creation and **merging** objects into a single view.

#### Scene Masks (`set_scene_idxs`)

When building an actor or articulation, you can specify `scene_idxs` to control which sub-scenes it is loaded into. This allows for different objects to exist in different parallel environments.

```python
from mani_skill.utils.building.actors import build_actor_ycb

class MyCustomTask(BaseEnv):
    all_model_ids = ["003_cracker_box", "004_sugar_box"] # Example YCB IDs

    def _load_scene(self, options: dict):
        actors = []
        # Sample a different YCB object for each parallel environment
        model_ids = self._batched_episode_rng.choice(self.all_model_ids, size=self.num_envs)
        for i, model_id in enumerate(model_ids):
            builder, obj_height = build_actor_ycb(
                model_id, self.scene, name=model_id, return_builder=True
            )
            builder.set_scene_idxs([i]) # Spawn only in sub-scene i
            actors.append(builder.build(name=f"{model_id}-{i}"))
        # ... later merge these actors ...
```
[docs/source/user_guide/tutorials/custom_tasks/advanced.md:40-52]()

- `builder.set_scene_idxs([i])`: Ensures the object is only built in the `i`-th sub-scene.
- `self._batched_episode_rng`: Used to sample different model IDs for each environment, ensuring reproducibility.

#### Merging Actors and Articulations

After creating multiple distinct objects using scene masks, you can "merge" them into a single `Actor` or `Articulation` object. This merged object provides a unified interface to access batched properties (like pose, velocity, qpos) across all the underlying, potentially heterogeneous, objects.

```python
from mani_skill.utils.structs import Actor, Articulation

class MyCustomTask(BaseEnv):
    def _load_scene(self, options: dict):
        # ... code to create a list of actors (e.g., `actors` from above) ...
        self.obj = Actor.merge(actors, name="ycb_object")
        # Now self.obj.pose.p will be shape (N, 3) where N is num_envs,
        # even if each environment has a different underlying YCB object.

        # Similarly for articulations
        # ... code to create a list of articulations ...
        self.articulation = Articulation.merge(articulations, name="merged_articulation")
        # self.articulation.qpos will be shape (N, art.max_dof)
```
[docs/source/user_guide/tutorials/custom_tasks/advanced.md:67-77]()
[docs/source/user_guide/tutorials/custom_tasks/advanced.md:90-98]()

- `Actor.merge(actors, name="...")` [mani_skill/utils/structs/actor.py:100](): Creates a new `Actor` instance that manages the provided list of `Actor` objects.
- `Articulation.merge(articulations, name="...")` [mani_skill/utils/structs/articulation.py:81](): Creates a new `Articulation` instance. Note that for articulations, `qpos` and `qvel` will be padded to `max_dof` [docs/source/user_guide/tutorials/custom_tasks/advanced.md:95]().
- `Link.merge(links, name="...")` [mani_skill/utils/structs/link.py:78](): Can also be used to merge individual links, which will also create a merged joint object for easier access to parent joint data [docs/source/user_guide/tutorials/custom_tasks/advanced.md:102-115]().

### Diagram: Heterogeneous Object Management via `Actor.merge`
```mermaid
graph TD
    A["MyCustomTask._load_scene"] --> B["Loop over num_envs"]
    B --> C["ActorBuilder.set_scene_idxs([i])"]
    C --> D["ActorBuilder.build()"]
    D --> E["Append to actors list"]
    B --> F["Actor.merge(actors, name='ycb_object')"]
    F --> G["Actor.create_from_entities()"]
    G --> H["Unified batched tensor view self.obj.pose.p (N, 3)"]
```
Sources:
- [mani_skill/utils/structs/actor.py:100-126]()
- [docs/source/user_guide/tutorials/custom_tasks/advanced.md:40-77]()

### Multi-Robot Tasks

ManiSkill inherently supports multi-robot tasks. When initializing `BaseEnv`, you can pass a tuple of robot UIDs to `robot_uids`. The `self.agent` attribute will then be an instance of `mani_skill.agents.multi_agent.MultiAgent` [mani_skill/agents/multi_agent.py](), allowing access to individual robots via `self.agent.agents`.

```python
class MyMultiRobotTaskEnv(BaseEnv):
    SUPPORTED_ROBOTS = ["panda", "fetch"]

    def __init__(self, *args, robot_uids=("panda", "fetch"), **kwargs):
        super().__init__(*args, robot_uids=robot_uids, **kwargs)
        # self.agent is now a MultiAgent object
        # self.agent.agents[0] is the Panda agent
        # self.agent.agents[1] is the Fetch agent
```
[docs/source/user_guide/tutorials/custom_tasks/intro.md:66-68]()

### Contact Forces

ManiSkill provides unified APIs for querying contact forces, working seamlessly across CPU and GPU simulations.

#### Pair-wise Contact Forces

To get contact forces between two specific objects (an `Actor` or `Link`), use `self.scene.get_pairwise_contact_forces()`.

```python
from mani_skill.utils.structs import Actor, Link

class MyCustomTaskEnv(BaseEnv):
    def compute_dense_reward(self, obs: dict, action: torch.Tensor) -> torch.Tensor:
        # Check if the robot's hand is grasping the object
        # Assuming self.agent.hand is a Link and self.obj is an Actor
        forces = self.scene.get_pairwise_contact_forces(self.agent.hand, self.obj)
        # forces will be of shape (N, 3) where N is the number of environments
        is_grasping = (forces.norm(dim=1) > GRASP_THRESHOLD).float()
        # ... use is_grasping in reward calculation ...
        return reward
```
[docs/source/user_guide/tutorials/custom_tasks/advanced.md:13-16]()

#### Net Contact Forces

To get the total contact forces acting on an `Actor` or `Articulation`, use their respective `get_net_contact_forces()` methods.

```python
from mani_skill.utils.structs import Actor, Articulation

class MyCustomTaskEnv(BaseEnv):
    def compute_dense_reward(self, obs: dict, action: torch.Tensor) -> torch.Tensor:
        # Net contact forces on an actor
        actor_net_forces = self.obj.get_net_contact_forces() # shape (N, 3)

        # Net contact forces on specific links of an articulation
        # e.g., robot's end-effector links
        ee_link_names = ["right_gripper_finger_link", "left_gripper_finger_link"]
        articulation_net_forces = self.agent.robot.get_net_contact_forces(ee_link_names) # shape (N, len(ee_link_names), 3)
        # ... use these forces in reward calculation ...
        return reward
```
[docs/source/user_guide/tutorials/custom_tasks/advanced.md:31-34]()

Sources:
- [mani_skill/agents/multi_agent.py]()
- [mani_skill/envs/scene.py]()
- [mani_skill/utils/structs/actor.py:120-145]()
- [mani_skill/utils/structs/link.py]()
- [docs/source/user_guide/tutorials/custom_tasks/advanced.md:13-34]()

## Environment Template Files

ManiSkill provides several template files to help you get started with custom task development:

- **`mani_skill/envs/template.py`**: An annotated template with detailed comments explaining each section and function. This is a good starting point for understanding the full structure of a ManiSkill environment.
- **`mani_skill/envs/minimal_template.py`**: A bare-minimum template with only the essential components required for a functional environment. Useful for quickly prototyping simple tasks.
- **`mani_skill/envs/tasks/tabletop/push_cube.py`**: A complete example of a simple task, demonstrating the concepts covered in this tutorial. It is highly recommended to read this alongside the tutorial.

These templates can be found in the ManiSkill codebase and serve as excellent references for building your own tasks.

Sources:
- [mani_skill/envs/template.py]()
- [mani_skill/envs/minimal_template.py]()
- [mani_skill/envs/tasks/tabletop/push_cube.py]()
- [docs/source/user_guide/tutorials/custom_tasks/intro.md:29]()

---

# Page: Gymnasium Integration and Environment Wrappers

# Gymnasium Integration and Environment Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/wrappers/action_repeat.md](docs/source/user_guide/wrappers/action_repeat.md)
- [docs/source/user_guide/wrappers/cached_reset.md](docs/source/user_guide/wrappers/cached_reset.md)
- [docs/source/user_guide/wrappers/images/action_repeat.svg](docs/source/user_guide/wrappers/images/action_repeat.svg)
- [docs/source/user_guide/wrappers/index.md](docs/source/user_guide/wrappers/index.md)
- [mani_skill/agents/robots/panda/panda.py](mani_skill/agents/robots/panda/panda.py)
- [mani_skill/agents/robots/panda/panda_stick.py](mani_skill/agents/robots/panda/panda_stick.py)
- [mani_skill/agents/robots/xarm6/xarm6_nogripper.py](mani_skill/agents/robots/xarm6/xarm6_nogripper.py)
- [mani_skill/agents/robots/xarm6/xarm6_robotiq.py](mani_skill/agents/robots/xarm6/xarm6_robotiq.py)
- [mani_skill/utils/gym_utils.py](mani_skill/utils/gym_utils.py)
- [mani_skill/utils/registration.py](mani_skill/utils/registration.py)
- [mani_skill/utils/tree.py](mani_skill/utils/tree.py)
- [mani_skill/utils/wrappers/__init__.py](mani_skill/utils/wrappers/__init__.py)
- [mani_skill/utils/wrappers/action_repeat.py](mani_skill/utils/wrappers/action_repeat.py)
- [mani_skill/utils/wrappers/cached_reset.py](mani_skill/utils/wrappers/cached_reset.py)
- [mani_skill/vector/wrappers/gymnasium.py](mani_skill/vector/wrappers/gymnasium.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_gpu_envs.py](tests/test_gpu_envs.py)
- [tests/test_venv.py](tests/test_venv.py)

</details>



ManiSkill environments are designed to be fully compatible with the [Gymnasium](https://gymnasium.farama.org/) API, providing a standardized interface for reinforcement learning research. This page provides a high-level overview of how ManiSkill integrates with Gymnasium, including environment registration, vectorized environments, and a rich ecosystem of wrappers. These wrappers extend environment functionality, modify observation and action spaces, and facilitate data collection.

The following child pages delve into the specifics of each component:
- [ManiSkillVectorEnv and Environment Registration](#5.1) — Covers `ManiSkillVectorEnv` (GPU-parallel vector env), `EnvSpec`, `register_env`, `make`/`make_vec`, `TimeLimitWrapper`, `CPUGymWrapper`, and the StableBaselines3 wrapper (`ManiSkillSB3VecEnv`).
- [Observation and Action Wrappers](#5.2) — Documents `FlattenObservationWrapper`, `FlattenRGBDObservationWrapper`, `FlattenActionSpaceWrapper`, `FrameStack`, `ActionRepeatWrapper`, and `gym_utils` helpers (`normalize_action_space`, `convert_observation_to_space`, `extract_scalars_from_info`).
- [RecordEpisode Wrapper and Trajectory Recording](#5.3) — Covers the `RecordEpisode` wrapper: trajectory saving (HDF5 + JSON), video recording, `flush_trajectory`/`flush_video`, `save_on_reset`, parallel environment recording, and the `merge_trajectories` utility.

## Gymnasium Compatibility

ManiSkill environments inherit from `gymnasium.Env` or `gymnasium.vector.VectorEnv`, ensuring seamless integration with existing Gymnasium-compatible tools and libraries. This includes standard methods like `reset()`, `step()`, and properties such as `observation_space` and `action_space`.

Sources:
- [mani_skill/vector/wrappers/gymnasium.py:18-20]()
- [mani_skill/utils/gym_utils.py:12-15]()

## Environment Registration and Instantiation

ManiSkill environments are registered using the `@register_env` decorator, allowing them to be instantiated via `gymnasium.make()` or `gymnasium.make_vec()`. This registration system simplifies environment management and discovery across tasks and agents.

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/agents/robots/xarm6/xarm6_robotiq.py:19]()
- [mani_skill/agents/robots/panda/panda.py:16]()
- [mani_skill/agents/robots/panda/panda_stick.py:16]()
- [mani_skill/agents/robots/xarm6/xarm6_nogripper.py:15]()

## Vectorized Environments

ManiSkill provides `ManiSkillVectorEnv` for efficient parallel simulation, especially on GPUs. This class allows running multiple environment instances simultaneously, significantly speeding up data collection and training. It adheres to the Gymnasium `VectorEnv` API and handles batching of observations, actions, rewards, and other step outputs.

Title: ManiSkillVectorEnv Architecture and Flow
```mermaid
graph TD
    subgraph "Client / RL Code Entity Space"
        A["gym.make(env_id, num_envs=N)"]
    end
    subgraph "Vector Environment Layer"
        B["ManiSkillVectorEnv"]
    end
    subgraph "Simulation & BaseEnv Space"
        C["BaseEnv (N Parallel Sub-scenes)"]
    end
    A --> B
    B -- "Batched Actions" --> C
    C -- "Batched Observations, Rewards, Terminations, Infos" --> B
```
**Diagram: ManiSkillVectorEnv Architecture and Flow**

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/vector/wrappers/gymnasium.py:18-20]()
- [mani_skill/vector/wrappers/gymnasium.py:36-40]()
- [tests/test_gpu_envs.py:24-26]()

## Wrapper Ecosystem

ManiSkill offers a comprehensive set of Gymnasium wrappers to modify environment behavior, observation spaces, and action spaces. These wrappers are crucial for adapting environments to specific learning algorithms or experimental setups.

Title: ManiSkill Wrapper Inheritance and Composition
```mermaid
graph TD
    subgraph "Base Layer"
        A["BaseEnv"]
    end
    subgraph "Utility Wrappers"
        B["CPUGymWrapper"]
        C["CachedResetWrapper"]
        H["RecordEpisode"]
    end
    subgraph "Action / Observation Wrappers"
        D["ActionRepeatWrapper"]
        E["FlattenObservationWrapper"]
        F["FlattenActionSpaceWrapper"]
        G["FrameStack"]
    end
    subgraph "Vectorization Wrappers"
        I["ManiSkillVectorEnv"]
    end

    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```
**Diagram: ManiSkill Wrapper Inheritance and Composition**

Sources:
- [mani_skill/utils/wrappers/__init__.py:1-10]()

### CPUGymWrapper

The `CPUGymWrapper` converts observations and other step outputs from PyTorch tensors (used internally by ManiSkill's GPU simulation) to NumPy arrays, making them compatible with CPU-based Gymnasium environments and libraries that expect NumPy inputs.

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/utils/wrappers/gymnasium.py:9]()
- [tests/test_envs.py:8]()
- [tests/test_venv.py:18]()

### CachedResetWrapper

The `CachedResetWrapper` improves environment performance by caching initial reset states. Instead of performing a full environment reset each time, it can quickly restore a previously saved state, which is particularly beneficial for environments with complex or time-consuming reset procedures.

For details, see [ManiSkillVectorEnv and Environment Registration](#5.1).

Sources:
- [mani_skill/utils/wrappers/cached_reset.py:39-51]()
- [mani_skill/utils/wrappers/__init__.py:2]()

### Observation and Action Wrappers

ManiSkill provides several wrappers to manipulate observation and action spaces:
- `FlattenObservationWrapper`: Flattens dictionary observations into a single continuous array.
- `FlattenRGBDObservationWrapper`: Specifically flattens RGBD observations.
- `FlattenActionSpaceWrapper`: Flattens dictionary action spaces into a single continuous array.
- `FrameStack`: Stacks multiple past observations to provide temporal context.
- `ActionRepeatWrapper`: Repeats the same action for a specified number of simulation steps, effectively increasing the control frequency. This wrapper is designed to work correctly with parallel environments, handling early terminations gracefully.

For details, see [Observation and Action Wrappers](#5.2).

Sources:
- [mani_skill/utils/wrappers/__init__.py:3-6]()
- [docs/source/user_guide/wrappers/action_repeat.md:1-24]()

### RecordEpisode Wrapper

The `RecordEpisode` wrapper is essential for data collection and debugging. It enables saving trajectories (observations, actions, rewards, etc.) in HDF5 and JSON formats, as well as recording video demonstrations of episodes. It supports recording in parallel environments and provides utilities for merging recorded trajectories.

For details, see [RecordEpisode Wrapper and Trajectory Recording](#5.3).

Sources:
- [mani_skill/utils/wrappers/__init__.py:10]()

## Gymnasium Utilities

The `mani_skill.utils.gym_utils` module provides helper functions for working with Gymnasium environments, including:
- `find_max_episode_steps_value()`: Retrieves the maximum episode steps from an environment or its wrappers.
- `extract_scalars_from_info()`: Extracts scalar metrics from the `info` dictionary returned by `env.step()`.
- `normalize_action_space()`: Normalizes a `spaces.Box` action space to `[-1, 1]`.
- `convert_observation_to_space()`: Converts an observation dictionary or array into a Gymnasium observation space.

Sources:
- [mani_skill/utils/gym_utils.py:1-3]()
- [mani_skill/utils/gym_utils.py:17-47]()
- [mani_skill/utils/gym_utils.py:49-88]()
- [mani_skill/utils/gym_utils.py:110-112]()
- [mani_skill/utils/gym_utils.py:129-169]()

---

# Page: ManiSkillVectorEnv and Environment Registration

# ManiSkillVectorEnv and Environment Registration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/baselines/stable_baselines3/.gitignore](examples/baselines/stable_baselines3/.gitignore)
- [examples/baselines/stable_baselines3/README.md](examples/baselines/stable_baselines3/README.md)
- [examples/baselines/stable_baselines3/example.py](examples/baselines/stable_baselines3/example.py)
- [mani_skill/agents/robots/panda/panda.py](mani_skill/agents/robots/panda/panda.py)
- [mani_skill/agents/robots/panda/panda_stick.py](mani_skill/agents/robots/panda/panda_stick.py)
- [mani_skill/agents/robots/xarm6/xarm6_nogripper.py](mani_skill/agents/robots/xarm6/xarm6_nogripper.py)
- [mani_skill/agents/robots/xarm6/xarm6_robotiq.py](mani_skill/agents/robots/xarm6/xarm6_robotiq.py)
- [mani_skill/utils/gym_utils.py](mani_skill/utils/gym_utils.py)
- [mani_skill/utils/registration.py](mani_skill/utils/registration.py)
- [mani_skill/vector/wrappers/gymnasium.py](mani_skill/vector/wrappers/gymnasium.py)
- [mani_skill/vector/wrappers/sb3.py](mani_skill/vector/wrappers/sb3.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_gpu_envs.py](tests/test_gpu_envs.py)
- [tests/test_venv.py](tests/test_venv.py)

</details>



This page documents the ManiSkill environment registration system and the vectorized environment wrappers designed for high-performance GPU-parallel simulation. ManiSkill integrates deeply with the Gymnasium ecosystem while providing specialized structures to handle batched data and GPU-resident tensors.

## Environment Registration System

ManiSkill uses a custom registration system that mirrors Gymnasium's but adds support for asset management and specialized metadata.

### EnvSpec and REGISTERED_ENVS
The `EnvSpec` class defines the specification for a ManiSkill environment, including its unique ID (`uid`), the implementation class (`cls`), and required assets [mani_skill/utils/registration.py:22-36](). All environments are stored in the `REGISTERED_ENVS` dictionary [mani_skill/utils/registration.py:93]().

### The Environment Registration Decorator
The primary way to register a new task is using the registration function or decorators which handle metadata such as `max_episode_steps` and `asset_download_ids` [mani_skill/utils/registration.py:96-123]().

| Feature | Description |
| :--- | :--- |
| **Asset Check** | When `make()` is called, the system verifies if assets in `asset_download_ids` exist locally [mani_skill/utils/registration.py:43-64](). |
| **Auto-Download** | If assets are missing, the system prompts the user to download them via `download_asset` [mani_skill/utils/registration.py:70-75](). |
| **Gym Compatibility** | `EnvSpec.gym_spec` generates a standard `gymnasium.envs.registration.EnvSpec` for external compatibility [mani_skill/utils/registration.py:82-90](). |

### Creation Functions
*   `make(env_id, **kwargs)`: Directly instantiates the environment class registered under `env_id` [mani_skill/utils/registration.py:171-178]().
*   `make_vec(env_id, **kwargs)`: Creates a Gymnasium environment and wraps it in `ManiSkillVectorEnv` for parallel execution [tests/test_gpu_envs.py:24-26]().

Sources: [mani_skill/utils/registration.py:22-123](), [mani_skill/utils/registration.py:171-178](), [tests/test_gpu_envs.py:24-26]()

---

## ManiSkillVectorEnv

`ManiSkillVectorEnv` is a specialized Gymnasium `VectorEnv` designed for environments running on the GPU. Unlike standard Gymnasium vector environments that often use multiprocessing to parallelize CPU environments, `ManiSkillVectorEnv` manages a single environment instance that is internally parallelized via PhysX GPU [mani_skill/vector/wrappers/gymnasium.py:18-34]().

### Key Features
1.  **Auto-Reset**: Automatically resets sub-scenes when they reach a termination or truncation state. It uses the `SAME_STEP` autoreset mode [mani_skill/vector/wrappers/gymnasium.py:68]().
2.  **GPU Tensors**: Observations, rewards, and terminations are returned as `torch.Tensor` objects residing on the GPU [mani_skill/vector/wrappers/gymnasium.py:127-130]().
3.  **Metric Recording**: If `record_metrics=True`, it tracks returns, episode lengths, and success/fail rates across the batch [mani_skill/vector/wrappers/gymnasium.py:80-89]().

### Data Flow in ManiSkillVectorEnv
The following diagram illustrates how actions are passed into the vectorized environment and how results are processed.

**Title: ManiSkillVectorEnv Step Logic**
```mermaid
graph TD
    subgraph "External Logic (e.g., RL Agent)"
        A["actions (torch.Tensor)"]
    end

    subgraph "ManiSkillVectorEnv::step"
        B["_env.step(actions)"]
        C["Update record_metrics (returns, success_once)"]
        D{"auto_reset == True?"}
        E["Identify 'dones' (terminations | truncations)"]
        F["_env.reset(env_idx=dones)"]
        G["Store 'final_observation' in info"]
    end

    subgraph "BaseEnv (GPU Parallel)"
        H["PhysX GPU Simulation"]
    end

    A --> B
    B --> H
    H --> B
    B --> C
    C --> D
    D -- Yes --> E
    E --> F
    F --> G
    G --> I["obs, rew, terminations, truncations, infos"]
```
Sources: [mani_skill/vector/wrappers/gymnasium.py:18-159]()

---

## Core Wrappers

### TimeLimitWrapper
ManiSkill provides a custom `TimeLimitWrapper` that ensures the `truncated` signal is a batched `torch.Tensor` matching the number of parallel environments [mani_skill/utils/registration.py:127-130](). It checks `self.base_env.elapsed_steps` against `_max_episode_steps` [mani_skill/utils/registration.py:162-163]().

### CPUGymWrapper
This wrapper is used to make ManiSkill environments (which natively return GPU tensors) compatible with standard CPU-based Gymnasium workflows. It converts observations and rewards from `torch.Tensor` to `numpy.ndarray` and moves them to the CPU [tests/test_envs.py:35-38]().

### ManiSkillSB3VectorEnv
A bridge for **Stable Baselines3**. SB3 expects `numpy` arrays and specific `info` dictionary structures for its `VecEnv` interface.
*   **Observation Conversion**: Converts GPU tensors to CPU numpy arrays [mani_skill/vector/wrappers/sb3.py:63]().
*   **Terminal Observations**: Manually handles `terminal_observation` for SB3's reset logic [mani_skill/vector/wrappers/sb3.py:99-101]().
*   **Monitor Integration**: Tracks episode returns and lengths in a format compatible with SB3's `Monitor` wrapper [mani_skill/vector/wrappers/sb3.py:87-93]().

Sources: [mani_skill/utils/registration.py:127-168](), [mani_skill/vector/wrappers/sb3.py:30-111](), [tests/test_envs.py:32-38]()

---

## System Architecture: Registration to Execution

The following diagram bridges high-level registration concepts and API entrypoints to the underlying codebase entities.

**Title: ManiSkill Registration and Factory System**
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserCmd[""Register my task""]
        UserMake[""Make 16 parallel envs""]
    end

    subgraph "Code Entity Space"
        REGISTRY["REGISTERED_ENVS (dict)"]
        FACTORY["make() & make_vec()"]
        MS_VEC_ENV["ManiSkillVectorEnv"]
        BASE_ENV["BaseEnv"]
    end

    UserCmd --> REGISTRY
    UserMake --> FACTORY
    FACTORY -- "look up" --> REGISTRY
    FACTORY -- "instantiate" --> BASE_ENV
    FACTORY -- "wrap" --> MS_VEC_ENV
    MS_VEC_ENV -- "manages" --> BASE_ENV
```
Sources: [mani_skill/utils/registration.py:22-123](), [mani_skill/vector/wrappers/gymnasium.py:18-49]()

---

## Utilities

### Gymnasium Utilities (`gym_utils.py`)
ManiSkill includes helpers to bridge differences between Gymnasium versions and handle tensor-based spaces:
*   `IS_GYMNASIUM_1`: Boolean flag for version-specific logic [mani_skill/utils/gym_utils.py:12-14]().
*   `find_max_episode_steps_value(env)`: Recursively searches wrappers to find the defined step limit [mani_skill/utils/gym_utils.py:17-46]().
*   `convert_observation_to_space(observation)`: Automatically generates `gym.spaces` from a sample observation, supporting nested dictionaries and batched tensors [mani_skill/utils/gym_utils.py:129-169]().

### Action Normalization
*   `normalize_action_space(action_space)`: Returns a `Box(-1, 1)` space of the same shape [mani_skill/utils/gym_utils.py:110-112]().
*   `clip_and_scale_action(action, low, high)`: Utility to map normalized `[-1, 1]` actions to the robot's physical joint limits or control ranges [mani_skill/utils/gym_utils.py:104-107]().

Sources: [mani_skill/utils/gym_utils.py:1-169]()

---

# Page: Observation and Action Wrappers

# Observation and Action Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/wrappers/action_repeat.md](docs/source/user_guide/wrappers/action_repeat.md)
- [docs/source/user_guide/wrappers/cached_reset.md](docs/source/user_guide/wrappers/cached_reset.md)
- [docs/source/user_guide/wrappers/images/action_repeat.svg](docs/source/user_guide/wrappers/images/action_repeat.svg)
- [docs/source/user_guide/wrappers/index.md](docs/source/user_guide/wrappers/index.md)
- [examples/baselines/bc/.gitignore](examples/baselines/bc/.gitignore)
- [examples/baselines/bc/bc.py](examples/baselines/bc/bc.py)
- [examples/baselines/bc/bc_rgbd.py](examples/baselines/bc/bc_rgbd.py)
- [examples/baselines/bc/behavior_cloning/evaluate.py](examples/baselines/bc/behavior_cloning/evaluate.py)
- [examples/baselines/bc/behavior_cloning/make_env.py](examples/baselines/bc/behavior_cloning/make_env.py)
- [examples/baselines/bc/examples.sh](examples/baselines/bc/examples.sh)
- [examples/baselines/bc/setup.py](examples/baselines/bc/setup.py)
- [examples/baselines/ppo/.gitignore](examples/baselines/ppo/.gitignore)
- [mani_skill/utils/tree.py](mani_skill/utils/tree.py)
- [mani_skill/utils/wrappers/__init__.py](mani_skill/utils/wrappers/__init__.py)
- [mani_skill/utils/wrappers/action_repeat.py](mani_skill/utils/wrappers/action_repeat.py)
- [mani_skill/utils/wrappers/cached_reset.py](mani_skill/utils/wrappers/cached_reset.py)
- [mani_skill/utils/wrappers/flatten.py](mani_skill/utils/wrappers/flatten.py)
- [mani_skill/utils/wrappers/gymnasium.py](mani_skill/utils/wrappers/gymnasium.py)

</details>



ManiSkill provides a suite of Gymnasium-compatible wrappers designed to simplify observation processing, unify action spaces, and optimize simulation performance for both single and GPU-parallelized environments. These wrappers handle the complexities of batched tensor data and heterogeneous sub-environment states.

---

## 1. Observation Wrappers

These wrappers transform the high-dimensional or structured dictionary observations returned by ManiSkill environments into formats more suitable for specific neural network architectures.

### FlattenObservationWrapper
The `FlattenObservationWrapper` converts complex dictionary observations (standard in `state_dict` mode) into a single flattened vector. It utilizes `common.flatten_state_dict` to recursively concatenate all numerical values in the observation tree [mani_skill/utils/wrappers/flatten.py:79-88]().

### FlattenRGBDObservationWrapper
Specifically designed for `rgbd` observation mode, this wrapper organizes multi-camera data into a simplified dictionary containing `rgb`, `depth`, and/or `state` keys [mani_skill/utils/wrappers/flatten.py:13-25]().

**Key Features:**
- **Camera Concatenation**: Automatically identifies all cameras and concatenates their visual data along the channel dimension [mani_skill/utils/wrappers/flatten.py:44-58]().
- **State Inclusion**: Optionally includes a flattened state vector alongside visual data [mani_skill/utils/wrappers/flatten.py:64-65]().
- **RGBD Merging**: Can merge RGB and Depth into a single 4-channel `rgbd` tensor if `sep_depth=False` [mani_skill/utils/wrappers/flatten.py:73]().

### FrameStack
The `FrameStack` wrapper stacks the most recent `num_stack` observations in a rolling buffer. It is specifically adapted to support GPU-vectorized environments by handling stacked tensors across the parallel batch [mani_skill/utils/wrappers/frame_stack.py:11-24]().

- **Initialization**: Upon `reset`, the buffer is filled with `num_stack` copies of the initial observation [mani_skill/utils/wrappers/frame_stack.py:102]().
- **Data Flow**: On every `step`, the new observation is appended to a `deque`, and the wrapper returns a stacked tensor of shape `(num_envs, num_stack, obs_dim)` [mani_skill/utils/wrappers/frame_stack.py:48-56]().

Title: Observation Transformation Pipeline and Code Entities
```mermaid
graph TD
    subgraph "EnvironmentSpace"
        A["BaseEnv.step()"] --> B["RawDictObs"]
    end

    subgraph "WrapperSpace"
        B --> C{"WrapperChoice"}
        C -- "FlattenObservation" --> D["FlattenObservationWrapper (flatten.py)"]
        C -- "FlattenRGBD" --> E["FlattenRGBDObservationWrapper (flatten.py)"]
        C -- "FrameStack" --> F["FrameStack (frame_stack.py)"]
        
        D --> G["common.flatten_state_dict()"]
        E --> H["torch.concat() camera tensors"]
        F --> I["deque rolling observation buffer"]
    end
```
Sources: [mani_skill/utils/wrappers/flatten.py:13-97](), [mani_skill/utils/wrappers/frame_stack.py:11-79]()

---

## 2. Action Wrappers

### FlattenActionSpaceWrapper
ManiSkill robots often use a `Dict` action space (e.g., separating arm and gripper commands). The `FlattenActionSpaceWrapper` converts this into a single `Box` space [mani_skill/utils/wrappers/flatten.py:98-110]().

- **Action Mapping**: When the agent provides a flat vector, the wrapper slices it according to the original dictionary keys and shapes to pass the correctly structured command to the base environment [mani_skill/utils/wrappers/flatten.py:130-136]().
- **Vector Support**: It automatically handles batching for `ManiSkillVectorEnv` by updating the `action_space` to a batched version of the flattened space [mani_skill/utils/wrappers/flatten.py:111-114]().

### ActionRepeatWrapper
The `ActionRepeatWrapper` repeats a single action for `repeat` number of simulation steps [mani_skill/utils/wrappers/action_repeat.py:7-18]().

**Logic for Parallel Environments:**
- **Valid Data Handling**: In vectorized environments, some sub-scenes may terminate before others during the repeat cycle. The wrapper ensures that rewards are only summed for "valid" steps (steps before termination) [mani_skill/utils/wrappers/action_repeat.py:28-68]().
- **Observation Selection**: It returns the last **valid** observation for each sub-environment, ignoring data generated after a sub-environment has returned `done=True` [mani_skill/utils/wrappers/action_repeat.py:70-85]().

Sources: [mani_skill/utils/wrappers/flatten.py:98-136](), [mani_skill/utils/wrappers/action_repeat.py:7-85]()

---

## 3. Performance and Utility Wrappers

### CachedResetWrapper
This wrapper is a significant optimization for environments with slow reset logic (e.g., complex scene randomization). It caches a buffer of valid initial states and observations using `CachedResetsConfig` [mani_skill/utils/wrappers/cached_reset.py:13-33]().

- **Caching**: On initialization, it runs the environment `num_resets` times and stores the resulting `env_states` (via `get_state_dict`) and `obs` [mani_skill/utils/wrappers/cached_reset.py:57-113]().
- **Reset Logic**: When `reset()` is called, it samples from the cached buffer and uses the `reset_to_env_states` option to instantly teleport the simulation to a pre-computed state [mani_skill/utils/wrappers/cached_reset.py:134-154]().

### CPUGymWrapper
The `CPUGymWrapper` wraps single-environment CPU-backed instances to strictly conform to standard Gymnasium APIs (returning unbatched NumPy arrays instead of batched PyTorch tensors) [mani_skill/utils/wrappers/gymnasium.py:10-26](). It also optionally tracks episodic metrics such as return, length, and success rates [mani_skill/utils/wrappers/gymnasium.py:46-83]().

Title: Wrapper System Architecture and Class Hierarchy
```mermaid
graph LR
    subgraph "CoreEnvironment"
        ENV["BaseEnv (sapien_env.py)"]
    end

    subgraph "ActionResetWrappers"
        ARW["ActionRepeatWrapper (action_repeat.py)"]
        CRW["CachedResetWrapper (cached_reset.py)"]
    end

    subgraph "FormattingWrappers"
        FOW["FlattenObservationWrapper (flatten.py)"]
        FAW["FlattenActionSpaceWrapper (flatten.py)"]
        CPU["CPUGymWrapper (gymnasium.py)"]
    end

    ENV <--> ARW
    ARW <--> CRW
    CRW <--> FOW
    FOW <--> FAW
    FAW <--> CPU
```
Sources: [mani_skill/utils/wrappers/cached_reset.py:23-154](), [mani_skill/utils/wrappers/action_repeat.py:7-68](), [mani_skill/utils/wrappers/flatten.py:13-136](), [mani_skill/utils/wrappers/gymnasium.py:10-103]()

---

## 4. Tree Utilities and Gym Helpers

Many wrappers and algorithms rely on `mani_skill.utils.tree` to handle the recursive nature of ManiSkill's dictionary-based states and observations:
- `tree.slice`: Extracts a specific index or range across all leaves in a dictionary tree [mani_skill/utils/tree.py:5-9]().
- `tree.cat`: Concatenates a list of dictionary trees into a single tree of batched tensors [mani_skill/utils/tree.py:12-16]().
- `tree.shape`: Retrieves the shape of leaf tensors, useful for verifying batch sizes in parallel environments [mani_skill/utils/tree.py:26-35]().

Additionally, `gym_utils` provides helper functions to inspect wrapped environments, such as locating maximum episode limits across nested wrappers.

Sources: [mani_skill/utils/tree.py:1-35](), [mani_skill/utils/wrappers/__init__.py:1-10]()

---

# Page: RecordEpisode Wrapper and Trajectory Recording

# RecordEpisode Wrapper and Trajectory Recording

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/tasks/table_top_gripper/index.md](docs/source/tasks/table_top_gripper/index.md)
- [docs/source/user_guide/concepts/gpu_simulation.md](docs/source/user_guide/concepts/gpu_simulation.md)
- [docs/source/user_guide/concepts/simulation_101.md](docs/source/user_guide/concepts/simulation_101.md)
- [docs/source/user_guide/wrappers/record.md](docs/source/user_guide/wrappers/record.md)
- [figures/environment_demos/PlaceSphere-v1_rt.mp4](figures/environment_demos/PlaceSphere-v1_rt.mp4)
- [mani_skill/envs/tasks/tabletop/__init__.py](mani_skill/envs/tasks/tabletop/__init__.py)
- [mani_skill/envs/tasks/tabletop/place_sphere.py](mani_skill/envs/tasks/tabletop/place_sphere.py)
- [mani_skill/examples/motionplanning/panda/run.py](mani_skill/examples/motionplanning/panda/run.py)
- [mani_skill/examples/motionplanning/panda/solutions/__init__.py](mani_skill/examples/motionplanning/panda/solutions/__init__.py)
- [mani_skill/trajectory/merge_trajectory.py](mani_skill/trajectory/merge_trajectory.py)
- [mani_skill/utils/wrappers/record.py](mani_skill/utils/wrappers/record.py)

</details>



The `RecordEpisode` wrapper is a central utility in ManiSkill used to record simulation data, including physical states, observations, and rendered videos. It supports both CPU and GPU simulation backends and provides mechanisms for flushing data to disk to manage memory efficiency during long collection runs [mani_skill/utils/wrappers/record.py:113-116]().

## Overview of RecordEpisode

The `RecordEpisode` class inherits from `gym.Wrapper` and is designed to be the final wrapper applied to an environment [mani_skill/utils/wrappers/record.py:113-116](). It captures data at each simulation step and organizes it into a structured format consisting of an HDF5 file for heavy data and a JSON file for metadata [mani_skill/utils/wrappers/record.py:117-119]().

### Data Storage Format

Trajectory data is split into two files with the same basename:
1. **HDF5 (.h5)**: Contains high-dimensional data such as `actions`, `env_states`, `observations`, and termination signals [mani_skill/utils/wrappers/record.py:146-156]().
2. **JSON (.json)**: Contains environment configuration (`env_id`, `env_kwargs`), episode metadata (`reset_kwargs`, `control_mode`), and performance metrics [mani_skill/utils/wrappers/record.py:120-136]().

| Key | Type | Description |
| :--- | :--- | :--- |
| `env_states` | Dict | Hierarchical dictionary of actor and articulation states [mani_skill/utils/wrappers/record.py:158-174](). |
| `actions` | [T, A] | Actions applied by the agent at each step [mani_skill/utils/wrappers/record.py:150](). |
| `obs` | [T+1, D] | Observations (optional, depending on `record_obs` flag) [mani_skill/utils/wrappers/record.py:156](). |
| `success` | [T] | Boolean success signal per step [mani_skill/utils/wrappers/record.py:154](). |

Sources: [mani_skill/utils/wrappers/record.py:113-174]()

### Entity Mapping Diagram

The following diagram maps the logical recording components to their implementation entities in the codebase.

"Code Entity Mapping: Recording System"
```mermaid
graph TD
    subgraph "Logic Space"
        "TrajectoryRecording"
        "VideoEncoding"
        "MetadataManagement"
    end

    subgraph "Code Entity Space"
        "TrajectoryRecording" --> "RecordEpisode[mani_skill/utils/wrappers/record.py]"
        "VideoEncoding" --> "images_to_video[mani_skill/utils/visualization/misc.py]"
        "MetadataManagement" --> "dump_json[mani_skill/utils/io_utils.py]"
        "RecordEpisode[mani_skill/utils/wrappers/record.py]" --> "h5py.File"
        "RecordEpisode[mani_skill/utils/wrappers/record.py]" --> "Step[mani_skill/utils/wrappers/record.py]"
    end
```
Sources: [mani_skill/utils/wrappers/record.py:98-113](), [mani_skill/utils/visualization/misc.py:19-23](), [mani_skill/utils/io_utils.py:16-16]()

## Recording Workflow and Data Flow

The recording process involves intercepting `step` and `reset` calls. Data is buffered in memory within `Step` dataclass objects and periodically flushed to the HDF5 file [mani_skill/utils/wrappers/record.py:97-112]().

### Trajectory Life Cycle

"Data Flow: Step to Disk"
```mermaid
sequenceDiagram
    participant E as BaseEnv
    participant W as RecordEpisode
    participant B as DataBuffer[Step]
    participant D as HDF5JSONDisk

    E->>W: "obs, reward, terminated, truncated, info"
    W->>W: "Capture env.get_state_dict()"
    W->>B: "Append transition data"
    Note over W,B: "If save_on_reset=True"
    E->>W: "reset()"
    W->>W: "flush_trajectory()"
    W->>D: "Write HDF5 Group (traj_i)"
    W->>D: "Update JSON (episodes list)"
```
Sources: [mani_skill/utils/wrappers/record.py:113-180](), [mani_skill/utils/wrappers/record.py:463-510]()

### Key Functions

*   **`flush_trajectory(save=True)`**: Moves data from the internal memory buffer to the HDF5 file. If `save=False`, the buffered data is discarded (useful for pruning failed attempts in motion planning) [mani_skill/utils/wrappers/record.py:463-510]().
*   **`flush_video(save=True)`**: Encodes the buffered frames into an MP4 file. It uses `images_to_video` and can tile images from multiple cameras using `tile_images` [mani_skill/utils/wrappers/record.py:512-536]().
*   **`save_on_reset`**: A boolean flag. When `True`, the wrapper automatically calls flush functions during `env.reset()`. If `False`, the user must manually call flush [mani_skill/utils/wrappers/record.py:330-335]().

Sources: [mani_skill/utils/wrappers/record.py:330-335](), [mani_skill/utils/wrappers/record.py:463-536]()

## Parallel Environment Recording

When using `ManiSkillVectorEnv` (GPU simulation), `RecordEpisode` handles the batched data. Because different environments in a vector may finish at different times (partial resets), the wrapper maintains `env_episode_ptr` to track where each individual environment's current trajectory started within the global buffer [mani_skill/utils/wrappers/record.py:106-107]().

### Merge Utility

In multi-processed data collection (e.g., using CPU multiprocessing), multiple HDF5/JSON pairs are generated. The `merge_trajectories` utility combines these into a single dataset [mani_skill/trajectory/merge_trajectory.py:9-27]().

*   **File**: `mani_skill/trajectory/merge_trajectory.py`
*   **Logic**: It iterates through input files, copies HDF5 groups, and merges the "episodes" list in the JSON metadata. It can optionally recompute episode IDs to ensure uniqueness [mani_skill/trajectory/merge_trajectory.py:9-27]().

Sources: [mani_skill/trajectory/merge_trajectory.py:9-75]()

## Usage in Motion Planning

The motion planning generation script (`mani_skill/examples/motionplanning/panda/run.py`) demonstrates advanced usage of the flush mechanism. It only saves successful trajectories by checking the success signal before calling `flush_trajectory` [mani_skill/examples/motionplanning/panda/run.py:100-109]().

```python
# Example from motion planning script
if args.only_count_success and not success:
    env.flush_trajectory(save=False) # Discard data
else:
    env.flush_trajectory(save=True)  # Commit to disk
```
Sources: [mani_skill/examples/motionplanning/panda/run.py:100-109]()

## Cleanup and Pruning

The `clean_trajectories` function is provided to post-process recorded files. It renames trajectories to be consecutive (e.g., `traj_0`, `traj_1`) and can prune trajectories with zero elapsed steps, which often occur during interrupted resets [mani_skill/utils/wrappers/record.py:55-65]().

Sources: [mani_skill/utils/wrappers/record.py:55-65]()

---

# Page: Data Collection and Trajectory Management

# Data Collection and Trajectory Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/source/user_guide/datasets/demos.md](docs/source/user_guide/datasets/demos.md)
- [docs/source/user_guide/datasets/replay.md](docs/source/user_guide/datasets/replay.md)
- [mani_skill/trajectory/convert_to_lerobot.py](mani_skill/trajectory/convert_to_lerobot.py)
- [mani_skill/utils/download_demo.py](mani_skill/utils/download_demo.py)
- [scripts/data_generation/README.md](scripts/data_generation/README.md)
- [scripts/data_generation/learning_from_demos.sh](scripts/data_generation/learning_from_demos.sh)
- [scripts/data_generation/motionplanning.sh](scripts/data_generation/motionplanning.sh)
- [scripts/data_generation/process_rl_trajectories.py](scripts/data_generation/process_rl_trajectories.py)
- [scripts/data_generation/replay_for_il_baselines.sh](scripts/data_generation/replay_for_il_baselines.sh)
- [scripts/data_generation/rl.sh](scripts/data_generation/rl.sh)

</details>



ManiSkill provides a comprehensive pipeline for generating, replaying, and managing robotic manipulation datasets. The system is designed to handle large-scale data through GPU-parallelized trajectory recording and replay, while also supporting human-in-the-loop collection via teleoperation. Trajectories are typically stored in a compact HDF5 format containing environment states and control signals, which can later be expanded into full visual datasets for imitation learning.

### Data Collection Pipeline Overview

The data collection ecosystem bridges high-level task definitions with low-level physics states. The following diagram illustrates the relationship between the various collection methods and the underlying trajectory management system.

**Trajectory Generation and Storage Flow**
```mermaid
graph TD
    subgraph "Generation Sources"
        A["Motion Planning"] -- "run.py" --> E
        B["Teleoperation"] -- "interactive_panda.py" --> E
        C["RL Policies"] -- "RecordEpisode Wrapper" --> E
    end

    subgraph "Trajectory Management"
        E["HDF5 Trajectory File (.h5)"]
        F["JSON Metadata (.json)"]
        G["replay_trajectory.py"]
    end

    subgraph "Downstream Applications"
        H["Imitation Learning (IL)"]
        I["LeRobot Format"]
        J["Video Generation"]
    end

    E --> G
    F --> G
    G --> H
    G --> I
    G --> J
```
Sources: [mani_skill/trajectory/replay_trajectory.py:1-10](), [scripts/data_generation/motionplanning.sh:1-21](), [docs/source/user_guide/datasets/replay.md:1-16]()

---

### Motion Planning Demo Generation
ManiSkill includes a robust motion planning pipeline for heuristically generating high-quality demonstrations for various tasks. This system utilizes task-specific planners like `PandaArmMotionPlanner` and `XArm6MotionPlanner` to solve environments such as `PickCube-v1`, `StackCube-v1`, and `PegInsertionSide-v1`. 

The primary entry point for generation is the `run.py` orchestrator within the motion planning examples, which can be executed at scale using the `motionplanning.sh` script [scripts/data_generation/motionplanning.sh:1-11](). These scripts generate trajectories that store minimal state information to save space, which can then be replayed to generate observations.

For details, see [Motion Planning Demo Generation](#6.1).

Sources: [scripts/data_generation/motionplanning.sh:1-21](), [docs/source/user_guide/datasets/demos.md:1-17]()

---

### Trajectory Replay and Format Conversion
The `replay_trajectory.py` utility is a critical tool for processing collected data. It supports both CPU and GPU-parallelized replay, allowing users to convert "raw" state-only trajectories into rich visual datasets (RGB, Depth, PointCloud) [docs/source/user_guide/datasets/replay.md:22-30](). 

Key capabilities include:
* **Action Conversion:** Converting between different control modes using environment wrappers and utility functions.
* **Observation Retargeting:** Changing the observation mode (e.g., from `state` to `rgb`) without re-collecting data [docs/source/user_guide/datasets/replay.md:22-30]().
* **Format Export:** Converting ManiSkill HDF5 datasets to the LeRobot format via `convert_to_lerobot.py` for cross-framework compatibility [mani_skill/trajectory/convert_to_lerobot.py:1-10]().

For details, see [Trajectory Replay and Format Conversion](#6.2).

Sources: [mani_skill/trajectory/replay_trajectory.py:1-10](), [scripts/data_generation/replay_for_il_baselines.sh:1-45](), [mani_skill/trajectory/convert_to_lerobot.py:1-15]()

---

### Teleoperation and Interactive Data Collection
For tasks where automated planners fail, ManiSkill provides interactive tools for human data collection. The `interactive_panda.py` script enables a "click-and-drag" teleoperation interface where users can manipulate the robot's end-effector in the SAPIEN GUI. The system supports keyboard controls for grasping and environment resets, with the ability to save successful trials directly to HDF5 files.

For details, see [Teleoperation and Interactive Data Collection](#6.3).

Sources: [docs/source/user_guide/datasets/demos.md:1-15]()

---

### Asset Management and Downloads
ManiSkill simplifies access to standardized datasets through a structured asset management system. The `DATASET_SOURCES` registry in `download_demo.py` maps environment IDs to hosted demonstration files on platforms like Hugging Face [mani_skill/utils/download_demo.py:16-47](). Users can use the `download_demo.py` utility to fetch raw demonstrations for specific tasks or entire groups [mani_skill/utils/download_demo.py:80-116](). 

The system uses environment variables like `MS_ASSET_DIR` and `DEMO_DIR` to manage local storage paths, ensuring that data generation scripts like `rl.sh` and `motionplanning.sh` have a consistent workspace [mani_skill/utils/download_demo.py:12-13]().

For details, see [Asset Management and Downloads](#6.4).

Sources: [mani_skill/utils/download_demo.py:12-47](), [mani_skill/utils/download_demo.py:80-145]()

---

### Data Entity Relationship Diagram
This diagram maps the logical data concepts to the specific code entities and file structures used in the ManiSkill trajectory pipeline.

**Code Entity Mapping**
```mermaid
classDiagram
    class TrajectoryStorage {
        <<File>>
        trajectory.h5
        trajectory.json
    }
    class ReplayEngine {
        <<Python Module>>
        replay_trajectory.py
        ManiSkillVectorEnv
    }
    class ActionConverters {
        <<Utilities>>
        from_pd_joint_pos()
        delta_pose_to_pd_ee_delta()
    }
    class DownloadManager {
        <<Python Module>>
        download_demo.py
        DATASET_SOURCES
    }

    TrajectoryStorage --* ReplayEngine : "input to"
    ActionConverters --* ReplayEngine : "used by"
    DownloadManager ..> TrajectoryStorage : "downloads to MS_DEMO_DIR"
```
Sources: [mani_skill/trajectory/replay_trajectory.py:1-10](), [mani_skill/utils/download_demo.py:12-24](), [scripts/data_generation/replay_for_il_baselines.sh:1-10]()

---

# Page: Motion Planning Demo Generation

# Motion Planning Demo Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/env_thumbnails/StackPyramid-v1_rt_thumb_first.png](docs/source/_static/env_thumbnails/StackPyramid-v1_rt_thumb_first.png)
- [docs/source/_static/env_thumbnails/StackPyramid-v1_rt_thumb_last.png](docs/source/_static/env_thumbnails/StackPyramid-v1_rt_thumb_last.png)
- [docs/source/tasks/table_top_gripper/index.md](docs/source/tasks/table_top_gripper/index.md)
- [figures/environment_demos/PlaceSphere-v1_rt.mp4](figures/environment_demos/PlaceSphere-v1_rt.mp4)
- [figures/environment_demos/PlugCharger-v1_rt.mp4](figures/environment_demos/PlugCharger-v1_rt.mp4)
- [figures/environment_demos/StackPyramid-v1_rt.mp4](figures/environment_demos/StackPyramid-v1_rt.mp4)
- [mani_skill/agents/controllers/pd_joint_pos_vel.py](mani_skill/agents/controllers/pd_joint_pos_vel.py)
- [mani_skill/envs/tasks/tabletop/__init__.py](mani_skill/envs/tasks/tabletop/__init__.py)
- [mani_skill/envs/tasks/tabletop/place_sphere.py](mani_skill/envs/tasks/tabletop/place_sphere.py)
- [mani_skill/envs/tasks/tabletop/stack_pyramid.py](mani_skill/envs/tasks/tabletop/stack_pyramid.py)
- [mani_skill/envs/utils/randomization/common.py](mani_skill/envs/utils/randomization/common.py)
- [mani_skill/examples/motionplanning/base_motionplanner/__init__.py](mani_skill/examples/motionplanning/base_motionplanner/__init__.py)
- [mani_skill/examples/motionplanning/base_motionplanner/motionplanner.py](mani_skill/examples/motionplanning/base_motionplanner/motionplanner.py)
- [mani_skill/examples/motionplanning/base_motionplanner/utils.py](mani_skill/examples/motionplanning/base_motionplanner/utils.py)
- [mani_skill/examples/motionplanning/panda/motionplanner.py](mani_skill/examples/motionplanning/panda/motionplanner.py)
- [mani_skill/examples/motionplanning/panda/motionplanner_stick.py](mani_skill/examples/motionplanning/panda/motionplanner_stick.py)
- [mani_skill/examples/motionplanning/panda/run.py](mani_skill/examples/motionplanning/panda/run.py)
- [mani_skill/examples/motionplanning/panda/solutions/__init__.py](mani_skill/examples/motionplanning/panda/solutions/__init__.py)
- [mani_skill/examples/motionplanning/panda/solutions/draw_svg.py](mani_skill/examples/motionplanning/panda/solutions/draw_svg.py)
- [mani_skill/examples/motionplanning/panda/solutions/lift_peg_upright.py](mani_skill/examples/motionplanning/panda/solutions/lift_peg_upright.py)
- [mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py](mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py)
- [mani_skill/examples/motionplanning/panda/solutions/pick_cube.py](mani_skill/examples/motionplanning/panda/solutions/pick_cube.py)
- [mani_skill/examples/motionplanning/panda/solutions/place_sphere.py](mani_skill/examples/motionplanning/panda/solutions/place_sphere.py)
- [mani_skill/examples/motionplanning/panda/solutions/plug_charger.py](mani_skill/examples/motionplanning/panda/solutions/plug_charger.py)
- [mani_skill/examples/motionplanning/panda/solutions/pull_cube.py](mani_skill/examples/motionplanning/panda/solutions/pull_cube.py)
- [mani_skill/examples/motionplanning/panda/solutions/pull_cube_tool.py](mani_skill/examples/motionplanning/panda/solutions/pull_cube_tool.py)
- [mani_skill/examples/motionplanning/panda/solutions/stack_cube.py](mani_skill/examples/motionplanning/panda/solutions/stack_cube.py)
- [mani_skill/examples/motionplanning/panda/solutions/stack_pyramid.py](mani_skill/examples/motionplanning/panda/solutions/stack_pyramid.py)
- [mani_skill/trajectory/merge_trajectory.py](mani_skill/trajectory/merge_trajectory.py)
- [mani_skill/utils/wrappers/record.py](mani_skill/utils/wrappers/record.py)

</details>



Motion planning in ManiSkill serves as a primary method for generating high-quality, heuristic-based demonstrations for imitation learning. By leveraging `mplib` for collision-aware trajectory generation and per-task solution scripts, the system can automatically produce thousands of successful trajectories for complex manipulation tasks without manual teleoperation.

## Motion Planning Architecture

The motion planning pipeline is built on a hierarchical structure where base solvers provide core functionalities (like inverse kinematics and path planning), which are then specialized for specific robot arms and task requirements.

### Motion Planner Solvers
The core logic resides in base motion planning solvers, which interface with `mplib` to plan paths in joint space while avoiding self-collisions and environment collisions.

*   **`PandaArmMotionPlanningSolver`**: Specializes the motion planner for the Franka Panda robot, typically using the `panda_hand_tcp` move group [mani_skill/examples/motionplanning/panda/motionplanner.py:9-12](). Its constructor configures joint velocity and acceleration limits, debug modes, and base poses [mani_skill/examples/motionplanning/panda/motionplanner.py:14-25]().
*   **`TwoFingerGripperMotionPlanningSolver`**: A middle-layer class that handles common two-finger gripper operations like `open_gripper()` and `close_gripper()`, inherited by robot-specific solvers [mani_skill/examples/motionplanning/panda/motionplanner.py:9]().

### System Component Mapping
The following diagram maps high-level motion planning concepts to their concrete code entities.

**Motion Planning Entity Map**
```mermaid
graph TD
    subgraph "Solution Layer"
        A["Task Solution Script\n(e.g., stack_cube.py)"] --> B["solve(env, seed, debug, vis)\n[mani_skill/examples/motionplanning/panda/solutions/stack_cube.py:14]"]
    end

    subgraph "Planning Layer"
        B --> C["PandaArmMotionPlanningSolver\n[mani_skill/examples/motionplanning/panda/motionplanner.py:9]"]
        C -- "inherits" --> D["TwoFingerGripperMotionPlanningSolver\n[mani_skill/examples/motionplanning/panda/motionplanner.py:9]"]
        D -- "inherits" --> E["BaseMotionPlanningSolver\n[mani_skill/examples/motionplanning/base_motionplanner/motionplanner.py]"]
    end

    subgraph "Execution Layer"
        E -- "calls" --> F["mplib (External)"]
        E -- "controls" --> G["BaseEnv / ManiSkillScene\n[mani_skill/envs/sapien_env.py:14]"]
    end

    style A stroke-width:2px
    style C stroke-width:2px
    style F stroke-dasharray: 5 5
```
Sources: [mani_skill/examples/motionplanning/panda/motionplanner.py:9-25](), [mani_skill/examples/motionplanning/panda/solutions/stack_cube.py:14-86](), [mani_skill/envs/sapien_env.py:14]()

---

## Per-Task Solution Scripts

Each supported task has a dedicated solution script in the robot's `solutions/` directory (e.g., `mani_skill/examples/motionplanning/panda/solutions/`). These scripts implement a standardized `solve(env, seed, debug, vis)` function that interacts with the environment and the motion planner.

### Key Solution Logic & State Machine Pattern
Motion planning solutions execute a scripted state machine consisting of distinct geometric phases:
1.  **Grasp Pose Computation**: Retrieves the object's Oriented Bounding Box (OBB) using `get_actor_obb` and calculates valid grasping parameters via `compute_grasp_info_by_obb` [mani_skill/examples/motionplanning/panda/solutions/stack_cube.py:30-41]().
2.  **Reach and Grasp**: Moves the end-effector to a pre-grasp reach pose, proceeds to the grasp pose, and triggers gripper closure [mani_skill/examples/motionplanning/panda/solutions/stack_cube.py:59-68]().
3.  **Task Execution**: Performs task-specific maneuvers (e.g., lifting, stacking, aligning, or inserting) using screw motions (`move_to_pose_with_screw`) [mani_skill/examples/motionplanning/panda/solutions/stack_cube.py:71-85](), [mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py:26-95]().

| Task Script | Key Logic & Operations | File Reference |
| :--- | :--- | :--- |
| `stack_cube.py` | Computes OBB grasp for cubeA, lifts, calculates offset to cubeB, aligns, and releases. | [mani_skill/examples/motionplanning/panda/solutions/stack_cube.py:14-86]() |
| `peg_insertion_side.py` | Grasps peg, aligns with hole using iterative delta poses, and executes insertion. | [mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py:26-95]() |
| `place_sphere.py` | Grasps sphere, lifts, computes bin offset relative to block half-size, and places inside. | [mani_skill/examples/motionplanning/panda/solutions/place_sphere.py:10-83]() |

Sources: [mani_skill/examples/motionplanning/panda/solutions/stack_cube.py:14-86](), [mani_skill/examples/motionplanning/panda/solutions/peg_insertion_side.py:26-95](), [mani_skill/examples/motionplanning/panda/solutions/place_sphere.py:10-83]()

---

## Orchestration and Execution (`run.py`)

Large-scale demonstration generation is managed by orchestrator scripts such as `mani_skill/examples/motionplanning/panda/run.py`. 

### Orchestrator Workflow & Command-Line Arguments
The orchestrator parses CLI arguments (such as environment ID, number of trajectories, simulation backend, and multi-processing flags) [mani_skill/examples/motionplanning/panda/run.py:27-42](). It maps environment IDs to their respective solution functions using the `MP_SOLUTIONS` dictionary [mani_skill/examples/motionplanning/panda/run.py:13-26]().

Trajectories are captured and saved to HDF5 and JSON files using the `RecordEpisode` wrapper [mani_skill/utils/wrappers/record.py:113-174](). When multi-processing is enabled (`--num-procs > 1`), `main()` spawns a worker pool (`mp.Pool`), runs sub-processes via `_main()`, and merges resulting trajectory files using `merge_trajectories` [mani_skill/examples/motionplanning/panda/run.py:127-140]().

**Data Generation Execution Flow**
```mermaid
sequenceDiagram
    participant CLI as run.py (main)
    participant PROC as _main() (Process Worker)
    participant REC as RecordEpisode Wrapper
    participant SOL as MP_SOLUTIONS[env_id]
    participant ENV as gym.make(env_id)

    CLI->>PROC: Spawn processes with starmap
    PROC->>ENV: Initialize environment & wrap with RecordEpisode
    loop For num_traj
        PROC->>SOL: solve(env, seed=seed, vis=args.vis)
        SOL->>ENV: reset(seed) & step via planner
        ENV-->>SOL: trajectory states / success status
        SOL-->>PROC: return result result tuple
        alt success or count all
            PROC->>REC: flush_trajectory()
        else failure & only_count_success
            PROC->>REC: flush_trajectory(save=False)
        end
    end
    PROC->>CLI: Return output_h5_path
    CLI->>CLI: merge_trajectories() if num_procs > 1
```
Sources: [mani_skill/examples/motionplanning/panda/run.py:13-140](), [mani_skill/utils/wrappers/record.py:113-174]()

---

## Downloading Pre-generated Demos

For users who prefer not to run motion planning solvers locally, ManiSkill provides command-line utilities to fetch pre-generated motion-planned demonstration datasets directly from remote object storage (Hugging Face).

```bash
python -m mani_skill.utils.download_demo PickCube-v1
```

Sources: [mani_skill/examples/motionplanning/panda/run.py:1-153]()

---

# Page: Trajectory Replay and Format Conversion

# Trajectory Replay and Format Conversion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/datasets/demos.md](docs/source/user_guide/datasets/demos.md)
- [docs/source/user_guide/datasets/replay.md](docs/source/user_guide/datasets/replay.md)
- [mani_skill/trajectory/convert_to_lerobot.py](mani_skill/trajectory/convert_to_lerobot.py)
- [mani_skill/trajectory/replay_trajectory.py](mani_skill/trajectory/replay_trajectory.py)
- [mani_skill/trajectory/utils/__init__.py](mani_skill/trajectory/utils/__init__.py)
- [mani_skill/trajectory/utils/actions/__init__.py](mani_skill/trajectory/utils/actions/__init__.py)
- [mani_skill/trajectory/utils/actions/conversion.py](mani_skill/trajectory/utils/actions/conversion.py)
- [scripts/data_generation/README.md](scripts/data_generation/README.md)
- [scripts/data_generation/learning_from_demos.sh](scripts/data_generation/learning_from_demos.sh)
- [scripts/data_generation/process_rl_trajectories.py](scripts/data_generation/process_rl_trajectories.py)
- [scripts/data_generation/rl.sh](scripts/data_generation/rl.sh)
- [tests/test_wrapper_attribute_access.py](tests/test_wrapper_attribute_access.py)

</details>



ManiSkill provides a comprehensive suite of tools for replaying, retargeting, and converting trajectory data stored in HDF5 format [docs/source/user_guide/datasets/replay.md:1-3](). These tools allow users to take raw demonstration data (often stored without observations to save space) and re-process them into different observation modes (e.g., RGBD, PointCloud), control modes (e.g., converting joint positions to end-effector poses), and even different simulation backends [mani_skill/trajectory/replay_trajectory.py:3-46](), [docs/source/user_guide/datasets/replay.md:22-30]().

## Trajectory Replay System

The primary entry point for replaying trajectories is `replay_trajectory.py` [mani_skill/trajectory/replay_trajectory.py:1-8](). This script supports both CPU-based multiprocessing and GPU-parallelized replay [mani_skill/trajectory/replay_trajectory.py:84-87]().

### Core Functionality
- **State vs. Action Replay**: Users can replay using the original actions or by setting the environment state at every step using `use_env_states` [mani_skill/trajectory/replay_trajectory.py:62-64](). Replaying by state ensures exact reproduction of the original trajectory.
- **Observation Retargeting**: Demonstrations are typically stored in `obs_mode="none"`. Replay allows generating new datasets with visual observations like `rgbd` or `pointcloud` [mani_skill/trajectory/replay_trajectory.py:40-42](), [docs/source/user_guide/datasets/replay.md:22-30]().
- **Backend Conversion**: It is possible to replay trajectories collected in the CPU simulation within the GPU simulation. The `use_first_env_state` flag is used to synchronize initial conditions between backends [mani_skill/trajectory/replay_trajectory.py:65-68]().

### Parallelization Architecture
The system chooses an execution strategy based on the simulation backend:
1. **CPU Backend**: Uses Python `multiprocessing` to distribute trajectories across multiple CPU cores [mani_skill/trajectory/replay_trajectory.py:11-12]().
2. **GPU Backend**: Leverages ManiSkill's native GPU vectorization to replay multiple trajectories simultaneously within a single process [mani_skill/trajectory/replay_trajectory.py:111-130]().

### System Flow: Trajectory Replay
The following diagram illustrates the data flow from a raw HDF5 file through the replay script to a new processed dataset, bridging natural language concepts to code entities like `replay_trajectory.py` and `RecordEpisode`.

Title: "Trajectory Replay Data Flow"
```mermaid
graph TD
    H5_Input["trajectory.h5"] --> Replay_Script["replay_trajectory.py:Args"]
    JSON_Input["trajectory.json"] --> Replay_Script
    Replay_Script --> Env_Init["gym.make()"]
    Env_Init --> Backend_Choice{"sim_backend"}
    
    Backend_Choice -- "physx_cpu" --> MP_Pool["multiprocessing.Pool"]
    Backend_Choice -- "physx_gpu" --> Vector_Env["ManiSkillVectorEnv"]
    
    MP_Pool --> Step_Logic["env.step() / env.set_state_dict()"]
    Vector_Env --> Step_Logic
    
    Step_Logic --> Record_Wrapper["RecordEpisode"]
    Record_Wrapper --> H5_Output["New trajectory.h5"]
    Record_Wrapper --> Video_Output[".mp4 Video"]
```
Sources: [mani_skill/trajectory/replay_trajectory.py:34-87](), [mani_skill/trajectory/replay_trajectory.py:111-130](), [docs/source/user_guide/datasets/replay.md:22-30]()

---

## Action Conversion and Retargeting

ManiSkill supports converting actions between different control modes during replay. This is particularly useful for taking demonstrations collected in joint space and converting them to end-effector (EE) space [mani_skill/trajectory/replay_trajectory.py:43-47]().

### Key Conversion Utilities
The conversion logic resides in `mani_skill/trajectory/utils/actions/conversion.py` [mani_skill/trajectory/utils/actions/conversion.py:1-2]() and is primarily optimized for the Franka Panda robot.

| Function | Description | Citation |
| :--- | :--- | :--- |
| `qpos_to_pd_joint_delta_pos` | Converts absolute joint positions to normalized delta position actions | [mani_skill/trajectory/utils/actions/conversion.py:24-30]() |
| `delta_pose_to_pd_ee_delta` | Converts a `sapien.Pose` delta into normalized EE controller actions | [mani_skill/trajectory/utils/actions/conversion.py:60-64]() |
| `from_pd_joint_pos_to_ee` | High-level utility that steps an environment in joint mode and calculates the corresponding EE actions for a target environment | [mani_skill/trajectory/utils/actions/conversion.py:84-92]() |

### Implementation Details
For EE conversion, the system uses the robot's Kinematics model (often via Pinocchio) to compute the target EE pose from joint targets [mani_skill/trajectory/utils/actions/conversion.py:116-143](). It then calculates the delta pose required to reach that target from the current EE state [mani_skill/trajectory/utils/actions/conversion.py:147-168]().

Title: "Action Conversion Code Entities"
```mermaid
graph LR
    subgraph "conversion.py Module"
        F_JointToEE["from_pd_joint_pos_to_ee"] --> F_DeltaEE["delta_pose_to_pd_ee_delta"]
        F_JointToEE --> Pin_Model["create_pinocchio_model()"]
    end
    
    subgraph "Controllers"
        C_Joint["PDJointPosController"]
        C_EE["PDEEPoseController"]
    end
    
    F_JointToEE -- "reads" --> C_Joint
    F_DeltaEE -- "targets" --> C_EE
    Pin_Model -- "compute_forward_kinematics" --> EE_Link["Link"]
```
Sources: [mani_skill/trajectory/utils/actions/conversion.py:84-116](), [mani_skill/trajectory/utils/actions/conversion.py:139-168]()

---

## Data Formats and Interoperability

### HDF5 Trajectory Structure
ManiSkill trajectories are stored as HDF5 groups named `traj_{id}` [docs/source/user_guide/datasets/demos.md:62-64]().
- `actions`: `[T, A]` array of control signals [docs/source/user_guide/datasets/demos.md:66]().
- `env_states`: `[T+1, D]` dictionary-structured simulation states [docs/source/user_guide/datasets/demos.md:69]().
- `obs`: Optional visual/state observations [docs/source/user_guide/datasets/demos.md:72]().

### LeRobot Conversion
The `convert_to_lerobot.py` script provides a bridge to the Hugging Face LeRobot ecosystem [mani_skill/trajectory/convert_to_lerobot.py:1-4]().
- **Video Encoding**: Converts ManiSkill RGB data into MP4 videos using `cv2.VideoWriter` [mani_skill/trajectory/convert_to_lerobot.py:196-206]().
- **Metadata Mapping**: Maps ManiSkill's JSON metadata to LeRobot's v3.0 format, including camera names and robot state [mani_skill/trajectory/convert_to_lerobot.py:105-125]().

### Utility Functions
The `mani_skill.trajectory.utils` module provides helpers for manipulating dictionary-based trajectory data [mani_skill/trajectory/utils/__init__.py:1-4]():
- `dict_to_list_of_dicts`: Flattens a dictionary of sequences into a sequence of dictionaries (useful for `env.set_state_dict`) [mani_skill/trajectory/utils/__init__.py:28-33]().
- `index_dict`: Recursively indexes into a nested dictionary structure [mani_skill/trajectory/utils/__init__.py:18-25]().

Sources: [mani_skill/trajectory/utils/__init__.py:1-60](), [mani_skill/trajectory/convert_to_lerobot.py:1-56](), [docs/source/user_guide/datasets/demos.md:60-91]()

---

# Page: Teleoperation and Interactive Data Collection

# Teleoperation and Interactive Data Collection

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
- [figures/environment_demos/TableTopFreeDraw-v1_rt.mp4](figures/environment_demos/TableTopFreeDraw-v1_rt.mp4)
- [mani_skill/assets/robots/fetch/fetch_torso_up.urdf](mani_skill/assets/robots/fetch/fetch_torso_up.urdf)
- [mani_skill/assets/robots/panda/panda_stick.urdf](mani_skill/assets/robots/panda/panda_stick.urdf)
- [mani_skill/envs/tasks/__init__.py](mani_skill/envs/tasks/__init__.py)
- [mani_skill/envs/tasks/digital_twins/__init__.py](mani_skill/envs/tasks/digital_twins/__init__.py)
- [mani_skill/envs/tasks/digital_twins/base_env.py](mani_skill/envs/tasks/digital_twins/base_env.py)
- [mani_skill/envs/tasks/drawing/__init__.py](mani_skill/envs/tasks/drawing/__init__.py)
- [mani_skill/envs/tasks/drawing/draw.py](mani_skill/envs/tasks/drawing/draw.py)
- [mani_skill/examples/demo_manual_control.py](mani_skill/examples/demo_manual_control.py)
- [mani_skill/examples/demo_manual_control_continuous.py](mani_skill/examples/demo_manual_control_continuous.py)
- [mani_skill/examples/teleoperation/interactive_panda.py](mani_skill/examples/teleoperation/interactive_panda.py)
- [mani_skill/utils/visualization/renderer.py](mani_skill/utils/visualization/renderer.py)

</details>



ManiSkill provides several systems for interactive data collection, ranging from a built-in "Click-and-Drag" interface for standard peripherals to community-supported Virtual Reality (VR) solutions. These systems allow users to generate high-quality demonstrations for tasks where automated motion planning or reinforcement learning might struggle.

## Click-and-Drag Teleoperation System

The primary teleoperation tool in ManiSkill is the `interactive_panda.py` script. It provides an intuitive interface where users can manipulate a robot's end-effector in a 3D viewer using a mouse and keyboard `[docs/source/user_guide/data_collection/teleoperation.md:7-13]()`.

### Implementation and Data Flow

The system integrates a SAPIEN viewer with a motion planning solver to bridge user input and robot actions. When a user drags the "ghost" end-effector in the viewer, the system calculates the required joint positions to reach that target pose and executes the trajectory `[mani_skill/examples/teleoperation/interactive_panda.py:161-180]()`.

**Key Code Entities:**
*   `Args`: Dataclass defining environment ID, robot UID (e.g., `panda` or `panda_stick`), and recording directories `[mani_skill/examples/teleoperation/interactive_panda.py:22-35]()`.
*   `solve()`: The main loop handling viewer interactions, key presses, and motion planning execution `[mani_skill/examples/teleoperation/interactive_panda.py:122-151]()`.
*   `PandaArmMotionPlanningSolver`: Heuristic solver used to compute valid trajectories from the current state to the user-defined target pose `[mani_skill/examples/teleoperation/interactive_panda.py:139-150]()`.
*   `RecordEpisode`: A wrapper that intercepts environment steps to save state and action data to HDF5 files `[mani_skill/examples/teleoperation/interactive_panda.py:52-60]()`.

### System Architecture: User Input to Simulation

The following diagram illustrates how user interactions are translated into simulated robot movement and stored as demonstration data.

**Teleoperation Interaction Pipeline**
```mermaid
graph TD
    subgraph "User Interface (SAPIEN Viewer)"
        "MouseClick" --> "GizmoInteraction"
        "KeyboardInput" --> "CommandDispatcher"
    end

    subgraph "Logic Layer (interactive_panda.py)"
        "GizmoInteraction" --> |"Target Pose"| "PandaArmMotionPlanningSolver"
        "CommandDispatcher" --> |"Key: 'n'"| "ExecuteTrajectory"
        "CommandDispatcher" --> |"Key: 'g'"| "ToggleGripper"
        "CommandDispatcher" --> |"Key: 'c'"| "FlushTrajectory"
    end

    subgraph "Simulation & Data (BaseEnv)"
        "ExecuteTrajectory" --> "env.step(action)"
        "ToggleGripper" --> "env.step(gripper_action)"
        "env.step(action)" --> "RecordEpisode"
        "RecordEpisode" --> |"HDF5 + JSON"| "Storage"
    end
```
Sources: `[mani_skill/examples/teleoperation/interactive_panda.py:151-200]()`, `[docs/source/user_guide/data_collection/teleoperation.md:24-30]()`

### Controls and Commands

The system supports fine-grained control via the following keyboard mapping `[mani_skill/examples/teleoperation/interactive_panda.py:170-180]()`:

| Key | Action |
| :--- | :--- |
| `n` | **Execute**: Moves the robot to the target pose using motion planning. |
| `g` | **Gripper**: Toggles the gripper between open and closed states. |
| `u` / `j` | **Vertical**: Moves the panda hand up or down. |
| `Arrow Keys` | **Planar**: Moves the panda hand in the corresponding direction. |
| `c` | **Save & Continue**: Finishes the current trajectory and resets for a new seed. |
| `q` | **Quit**: Stops collection and triggers video rendering (if enabled). |
| `h` | **Help**: Displays the command menu in the console. |

Sources: `[mani_skill/examples/teleoperation/interactive_panda.py:170-180]()`, `[docs/source/user_guide/data_collection/teleoperation.md:24-33]()`

## Trajectory Recording and Post-Processing

Data collection utilizes the `RecordEpisode` wrapper, which ensures that trajectories are saved in a format compatible with ManiSkill's imitation learning baselines `[mani_skill/examples/teleoperation/interactive_panda.py:52-60]()`.

### Data Flow for Saving
1.  **Initialization**: `RecordEpisode` is wrapped around the environment, creating an HDF5 file and a JSON metadata file `[mani_skill/examples/teleoperation/interactive_panda.py:52-60]()`.
2.  **Collection**: During `solve()`, every `env.step()` call records the environment state and the action taken `[mani_skill/examples/teleoperation/interactive_panda.py:113-114]()`.
3.  **Completion**: When the user presses `c`, the current episode is flushed to disk. Pressing `q` closes the files `[mani_skill/examples/teleoperation/interactive_panda.py:64-79]()`.
4.  **Video Rendering**: After collection, the script can optionally replay the saved states to render high-quality videos using ray-tracing shaders (`rt` or `rt-fast`) `[mani_skill/examples/teleoperation/interactive_panda.py:82-105]()`.

**Entity Mapping: Data Space to Code**
```mermaid
graph LR
    subgraph "Data Storage"
        "trajectory.h5"["HDF5 File"]
        "trajectory.json"["JSON Metadata"]
    end

    subgraph "Code Entities"
        "RecordEpisode"["mani_skill.utils.wrappers.record.RecordEpisode"]
        "trajectory_utils"["mani_skill.trajectory.utils"]
        "interactive_panda"["mani_skill.examples.teleoperation.interactive_panda"]
    end

    "interactive_panda" --> "RecordEpisode"
    "RecordEpisode" --> "trajectory.h5"
    "RecordEpisode" --> "trajectory.json"
    "trajectory.h5" --> "trajectory_utils"
    "trajectory_utils" --> |"Replay"| "interactive_panda"
```
Sources: `[mani_skill/examples/teleoperation/interactive_panda.py:52-60]()`, `[mani_skill/examples/teleoperation/interactive_panda.py:106-114]()`

## VR Teleoperation Tools

For more immersive data collection, the community has developed VR-specific teleoperation systems that interface with ManiSkill. These are recommended for tasks requiring complex bimanual coordination or highly dynamic movements that are difficult to capture with a mouse `[docs/source/user_guide/data_collection/teleoperation.md:35-42]`.

*   **ImVR**: An immersive VR teleoperation system supporting general-purpose manipulation via local or ALVR connections `[docs/source/user_guide/additional_resources/community_projects.md:41-41]()`.
*   **ManiSkill Quest Teleop**: A WebXR-based system designed for Oculus/Meta Quest headsets `[docs/source/user_guide/additional_resources/community_projects.md:42-42]()`.

These projects are maintained externally to minimize the core package's dependency footprint while providing specialized hardware support `[docs/source/user_guide/data_collection/teleoperation.md:42-42]()`.

Sources: `[docs/source/user_guide/data_collection/teleoperation.md:35-42]()`, `[docs/source/user_guide/additional_resources/community_projects.md:41-42]()`

---

# Page: Asset Management and Downloads

# Asset Management and Downloads

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/README.md](docs/README.md)
- [docs/source/user_guide/datasets/demos.md](docs/source/user_guide/datasets/demos.md)
- [docs/source/user_guide/datasets/replay.md](docs/source/user_guide/datasets/replay.md)
- [mani_skill/agents/robots/__init__.py](mani_skill/agents/robots/__init__.py)
- [mani_skill/agents/robots/floating_ability_hand/__init__.py](mani_skill/agents/robots/floating_ability_hand/__init__.py)
- [mani_skill/agents/robots/floating_ability_hand/floating_ability_hand.py](mani_skill/agents/robots/floating_ability_hand/floating_ability_hand.py)
- [mani_skill/agents/robots/xarm6/__init__.py](mani_skill/agents/robots/xarm6/__init__.py)
- [mani_skill/agents/robots/xlerobot/__init__.py](mani_skill/agents/robots/xlerobot/__init__.py)
- [mani_skill/agents/robots/xlerobot/xlerobot.py](mani_skill/agents/robots/xlerobot/xlerobot.py)
- [mani_skill/assets/robots/ability_hand/ability_hand_left_floating.urdf](mani_skill/assets/robots/ability_hand/ability_hand_left_floating.urdf)
- [mani_skill/assets/robots/ability_hand/ability_hand_right_floating.urdf](mani_skill/assets/robots/ability_hand/ability_hand_right_floating.urdf)
- [mani_skill/envs/scenes/base_env.py](mani_skill/envs/scenes/base_env.py)
- [mani_skill/envs/tasks/dexterity/__init__.py](mani_skill/envs/tasks/dexterity/__init__.py)
- [mani_skill/envs/tasks/dexterity/insert_flower.py](mani_skill/envs/tasks/dexterity/insert_flower.py)
- [mani_skill/trajectory/convert_to_lerobot.py](mani_skill/trajectory/convert_to_lerobot.py)
- [mani_skill/utils/assets/data.py](mani_skill/utils/assets/data.py)
- [mani_skill/utils/download_asset.py](mani_skill/utils/download_asset.py)
- [mani_skill/utils/download_demo.py](mani_skill/utils/download_demo.py)
- [mani_skill/utils/scene_builder/ai2thor/scene_builder.py](mani_skill/utils/scene_builder/ai2thor/scene_builder.py)
- [mani_skill/utils/scene_builder/ai2thor/variants.py](mani_skill/utils/scene_builder/ai2thor/variants.py)
- [scripts/data_generation/README.md](scripts/data_generation/README.md)
- [scripts/data_generation/learning_from_demos.sh](scripts/data_generation/learning_from_demos.sh)
- [scripts/data_generation/motionplanning.sh](scripts/data_generation/motionplanning.sh)
- [scripts/data_generation/process_rl_trajectories.py](scripts/data_generation/process_rl_trajectories.py)
- [scripts/data_generation/replay_for_il_baselines.sh](scripts/data_generation/replay_for_il_baselines.sh)
- [scripts/data_generation/rl.sh](scripts/data_generation/rl.sh)

</details>



ManiSkill provides a robust subsystem for managing external assets, including robot URDFs, object meshes, scene datasets, and demonstration trajectories. This system ensures that large-scale simulation data is fetched on-demand, verified via checksums, and stored in a consistent directory layout.

Sources: [mani_skill/utils/assets/data.py:1-35](), [mani_skill/utils/download_asset.py:1-200]()

---

## Asset Directory Configuration

ManiSkill relies on standardized directory paths to locate assets and demonstrations on the local file system. These paths default to subdirectories under the user's home directory but can be customized via environment variables.

*   **`ASSET_DIR`**: Defaults to `~/.maniskill/data`. It houses robot model repositories, object datasets (such as YCB and PartNet-Mobility), and complex scene databases (such as ReplicaCAD and RoboCasa) [mani_skill/utils/assets/data.py:27-27]().
*   **`DEMO_DIR`**: Defaults to `~/.maniskill/demos`. It stores demonstration trajectories in HDF5 and JSON formats [mani_skill/utils/download_demo.py:12-12]().

Users can globally override the asset root path by setting the `MS_ASSET_DIR` environment variable.

Sources: [mani_skill/utils/assets/data.py:27-27](), [mani_skill/utils/download_demo.py:12-12]()

---

## The DataSource System

The core of the asset management framework is anchored by the `DataSource` dataclass and two global dictionary registries: `DATA_SOURCES` and `DATA_GROUPS`.

### Implementation Details
*   **`DataSource`**: A dataclass defined in `mani_skill/utils/assets/data.py` that specifies a resource's metadata, including download endpoints (`url`, `hf_repo_id`, `github_url`), local extraction targets (`target_path`, `output_dir`), file naming options (`filename`, `zip_dirname`), and cryptographic verification (`checksum`) [mani_skill/utils/assets/data.py:13-28]().
*   **`DATA_SOURCES`**: A global dictionary mapping string identifiers (e.g., `"ycb"`, `"unitree_g1"`, `"ReplicaCAD"`) to their respective `DataSource` instances [mani_skill/utils/assets/data.py:30-31]().
*   **`DATA_GROUPS`**: A global dictionary mapping category or environment identifiers to a collection of data source keys, enabling hierarchical batch management of assets [mani_skill/utils/assets/data.py:32-33]().

### Natural Language Space to Code Entity Space: Asset Registry Mapping

The following diagram bridges high-level asset categories with their internal registry entries in `DATA_SOURCES`.

```mermaid
graph TD
    NL_YCB[""YCB Object Dataset""] --> DS_YCB[""DATA_SOURCES['ycb']""]
    NL_SCENE[""ReplicaCAD Scene Dataset""] --> DS_SCENE[""DATA_SOURCES['ReplicaCAD']""]
    NL_ROBOT[""Unitree G1 Robot URDF""] --> DS_ROBOT[""DATA_SOURCES['unitree_g1']""]
    NL_MOBILITY[""PartNet-Mobility Cabinet ID""] --> DS_MOBILITY[""DATA_SOURCES['partnet_mobility/1021']""]

    DS_YCB --> FILE_YCB[""task_assets / mani_skill2_ycb""]
    DS_SCENE --> FILE_SCENE[""scene_datasets / replica_cad_dataset""]
    DS_ROBOT --> FILE_ROBOT[""robots / unitree_g1""]
    DS_MOBILITY --> FILE_MOBILITY[""partnet_mobility / dataset / 1021""]
```
Sources: [mani_skill/utils/assets/data.py:41-160]()

---

## Download Utilities

ManiSkill exposes CLI utilities to fetch and verify remote datasets automatically.

### 1. `download_asset.py`
This script processes asset downloads from direct URLs or Hugging Face Hub dataset repositories using `snapshot_download` [mani_skill/utils/download_asset.py:50-61]().

*   `download(data_source, ...)`: Core function that checks directory existence, prompts the user interactively (unless overridden by `MS_SKIP_ASSET_DOWNLOAD_PROMPT`), downloads temporary files, validates SHA-256 hashes, and extracts zip archives [mani_skill/utils/download_asset.py:64-165]().
*   `sha256sum(filename)`: Computes file checksums to guarantee data integrity against recorded hashes [mani_skill/utils/download_asset.py:37-47]().

### 2. `download_demo.py`
Handles demonstration trajectory retrieval, mapping task IDs (e.g., `PickCube-v1`) to Hugging Face dataset endpoints [mani_skill/utils/download_demo.py:24-47]().

### Data Flow: Asset Download Pipeline

```mermaid
graph TD
    CLI[""CLI: python -m mani_skill.utils.download_asset UID""] --> MAIN[""download_asset.py: main()""]
    MAIN --> CHECK_GROUP{"GroupId in DATA_GROUPS?"}
    CHECK_GROUP -- ""Yes"" --> ITER[""Iterate over Group IDs""]
    CHECK_GROUP -- ""No"" --> FETCH_SRC[""Lookup DATA_SOURCES[UID]""]
    ITER --> DOWNLOAD_FN[""download(DataSource)""]
    FETCH_SRC --> DOWNLOAD_FN
    DOWNLOAD_FN --> HF_CHECK{"hf_repo_id is not None?"}
    HF_CHECK -- ""Yes"" --> SNAPSHOT[""snapshot_download()""]
    HF_CHECK -- ""No"" --> URL_RETRIEVE[""urllib.request.urlretrieve()""]
    URL_RETRIEVE --> CHECKSUM[""sha256sum() Verification""]
    CHECKSUM --> EXTRACT[""zipfile.extract() / shutil.move()""]
    SNAPSHOT --> COMPLETE[""Asset Ready in ASSET_DIR""]
    EXTRACT --> COMPLETE
```
Sources: [mani_skill/utils/download_asset.py:64-165](), [mani_skill/utils/download_demo.py:24-47]()

---

## Data Generation Scripts

For developers modifying environments or generating training datasets, ManiSkill organizes end-to-end generation shell scripts in `scripts/data_generation/`.

*   **`motionplanning.sh`**: Invokes motion planners (e.g., Panda or XArm6 planners) via `python -m mani_skill.examples.motionplanning.panda.run` to generate successful heuristic trajectories [scripts/data_generation/motionplanning.sh:4-11]().
*   **`replay_for_il_baselines.sh`**: Replays compressed state-only demonstration datasets to append high-dimensional observations (RGB, depth, point cloud) and convert control modes for imitation learning benchmarks [scripts/data_generation/replay_for_il_baselines.sh:1-43]().
*   **`rl.sh`**: Automates RL policy training and subsequent rollout collection.

Sources: [scripts/data_generation/motionplanning.sh:4-11](), [scripts/data_generation/replay_for_il_baselines.sh:1-43]()

---

## Trajectory Replay and Conversion

The `replay_trajectory.py` module is the primary engine for post-processing HDF5 trajectory files [docs/source/user_guide/datasets/replay.md:1-3]().

### Key CLI Parameters
*   `--traj-path STR`: Path to the input trajectory HDF5 file [docs/source/user_guide/datasets/replay.md:38-38]().
*   `--obs-mode STR`: Target observation mode to record during replay (e.g., `rgb`, `state`, `none`) [docs/source/user_guide/datasets/replay.md:42-45]().
*   `--target-control-mode STR`: Retargets actions into an alternative control mode (e.g., `pd_joint_delta_pos`, `pd_ee_delta_pose`) [docs/source/user_guide/datasets/replay.md:46-51]().
*   `--use-env-states`: Replays trajectories by explicitly setting full simulator states rather than actions, ensuring exact visual and physical parity [docs/source/user_guide/datasets/replay.md:68-70]().

### Natural Language Space to Code Entity Space: Replay Workflow

```mermaid
graph LR
    subgraph "CLI Interface"
        CLI_REPLAY[""replay_trajectory.py""]
    end

    subgraph "Execution Pipeline"
        H5_READER[""h5py.File (trajectory.h5)""]
        VEC_ENV[""ManiSkillVectorEnv""]
        SET_STATE[""env.set_state_dict()""]
    end

    CLI_REPLAY -->|"Reads"| H5_READER
    H5_READER -->|"env_states"| SET_STATE
    SET_STATE -->|"Applies state"| VEC_ENV
    VEC_ENV -->|"Renders obs"| NEW_H5[""New HDF5 with Observations""]
```
Sources: [docs/source/user_guide/datasets/replay.md:25-51](), [docs/source/user_guide/datasets/demos.md:60-72]()

---

## Task-Asset Integration

Environments declare their external dependencies directly in their registration decorator via `asset_download_ids`. When an environment initialized through `gym.make` requires assets that are missing locally, the framework prompts or pulls them automatically.

```python
@register_env(
    "InsertFlower-v1", max_episode_steps=300, asset_download_ids=["oakink-v2"]
)
```
Sources: [mani_skill/envs/tasks/dexterity/insert_flower.py:19-21]()

---

# Page: Robot Learning Baselines

# Robot Learning Baselines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [docs/requirements.txt](docs/requirements.txt)
- [docs/source/tasks/index.md](docs/source/tasks/index.md)
- [docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/fps_num_envs_state.png](docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/fps_num_envs_state.png)
- [docs/source/user_guide/reinforcement_learning/baselines.md](docs/source/user_guide/reinforcement_learning/baselines.md)
- [docs/source/user_guide/reinforcement_learning/index.md](docs/source/user_guide/reinforcement_learning/index.md)
- [docs/source/user_guide/tutorials/custom_tasks/loading_objects.md](docs/source/user_guide/tutorials/custom_tasks/loading_objects.md)
- [docs/source/user_guide/vision_language_action_models/index.md](docs/source/user_guide/vision_language_action_models/index.md)
- [examples/baselines/README.md](examples/baselines/README.md)
- [examples/baselines/experimental/README.md](examples/baselines/experimental/README.md)
- [examples/baselines/experimental/sac_moe/README.md](examples/baselines/experimental/sac_moe/README.md)
- [examples/baselines/ppo/README.md](examples/baselines/ppo/README.md)
- [mani_skill/envs/tasks/quadruped/quadruped_reach.py](mani_skill/envs/tasks/quadruped/quadruped_reach.py)

</details>



ManiSkill provides a comprehensive suite of robot learning baselines, including **Reinforcement Learning (RL)**, **Imitation Learning (IL)**, and experimental **Vision-Language-Action (VLA)** models [docs/source/user_guide/reinforcement_learning/baselines.md:3-17](), [docs/source/user_guide/vision_language_action_models/index.md:3-7](). These baselines leverage GPU-parallelized simulation to achieve high-throughput training and evaluation.

This page serves as a high-level overview. For detailed technical information, see the child pages:
- [Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)](#7.1)
- [Imitation Learning Baselines (BC, Diffusion Policy, ACT)](#7.2)
- [StableBaselines3 Integration](#7.3)

---

## 7.1. Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)

ManiSkill supports online reinforcement learning algorithms optimized for batched vector environments [examples/baselines/ppo/README.md:3-5](), [docs/source/user_guide/reinforcement_learning/baselines.md:9-17](). Implementations include single-file PyTorch scripts for Proximal Policy Optimization (`ppo.py`, `ppo_rgb.py`, `ppo_fast.py`) [examples/baselines/ppo/README.md:3-7](), Soft Actor-Critic (`sac`) [docs/source/user_guide/reinforcement_learning/baselines.md:16-16](), Temporal Difference Learning for Model Predictive Control (`td-mpc2`) [docs/source/user_guide/reinforcement_learning/baselines.md:17-17](), and experimental Mixture-of-Experts extensions (`sac_moe.py`) [examples/baselines/experimental/sac_moe/README.md:3-7]().

For deep technical details on Args dataclasses, neural network architectures, encoders, replay buffers, and logging pipelines, see [Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)](#7.1).

### Learning System Entity Map
```mermaid
graph TD
    subgraph "AlgorithmSpace"
        A["ppo.py / ppo_rgb.py"] -->|manages| B["AgentClass"]
        B -->|contains| C["Actor / Critic Networks"]
        D["sac_moe.py"] -->|uses| E["MoE Network"]
    end

    subgraph "ManiSkillCore"
        F["ManiSkillVectorEnv"] -->|wraps| G["BaseEnv"]
        G -->|provides| H["Batched Tensors"]
    end

    subgraph "DataLogging"
        I["W&B Logger"]
        J["RecordEpisode Wrapper"]
        K["HDF5 Trajectories"]
    end

    A -->|steps| F
    D -->|steps| F
    F -->|feeds| B
    F -->|monitored by| J
    J -->|saves to| K
    A -->|logs to| I
```
Sources: [examples/baselines/ppo/README.md:3-7](), [examples/baselines/experimental/sac_moe/README.md:3-7]()

---

## 7.2. Imitation Learning Baselines (BC, Diffusion Policy, ACT)

Imitation learning algorithms leverage expert demonstrations (collected via motion planners or teleoperation) to train policies via Behavior Cloning, conditional generation, or transformer-based action chunking [docs/source/user_guide/reinforcement_learning/baselines.md:11-11](). These baselines process HDF5 trajectory datasets, build standard evaluation environments using `make_env`, and evaluate generalization against unseen initial conditions.

For details on architectures, HDF5 dataset loaders, and evaluation procedures, see [Imitation Learning Baselines (BC, Diffusion Policy, ACT)](#7.2).

---

## 7.3. StableBaselines3 Integration

To integrate with the broader reinforcement learning ecosystem, ManiSkill provides the `ManiSkillSB3VecEnv` wrapper [docs/source/user_guide/reinforcement_learning/setup.md:48-51](). This adapter exposes ManiSkill's GPU-parallelized simulation environments through the standard `stable_baselines3.common.vec_env.VecEnv` interface, allowing users to train standard SB3 algorithms directly on GPU-accelerated tasks.

For code examples, wrapper usage, and custom training scripts, see [StableBaselines3 Integration](#7.3).

---

## Vision-Language-Action (VLA) Models

ManiSkill supports evaluation and pretraining for foundation-level Vision-Language-Action models such as **Octo**, **RDT-1B**, and **RT-x** series models [docs/source/user_guide/vision_language_action_models/index.md:3-7](). RDT-1B utilizes ManiSkill trajectories for pretraining and simulation benchmarking, while Octo and RT-series models use real-to-sim environments [docs/source/user_guide/vision_language_action_models/index.md:9-10]().

Sources: [docs/source/user_guide/vision_language_action_models/index.md:1-10]()

---

## Standard Benchmarks and Evaluation

ManiSkill establishes standardized benchmark suites ranging from small evaluation sets (8 tasks) for rapid prototyping to large sets (50 tasks) covering tabletop, locomotion, and mobile manipulation [docs/source/user_guide/reinforcement_learning/baselines.md:19-29](). 

### Evaluation Pipeline
```mermaid
graph LR
    subgraph "PolicyEvaluation"
        L["gym.make"] -->|instantiates| M["ManiSkillVectorEnv"]
        M -->|executes| N["Policy Inference"]
        N -->|records| O["Metric Recording"]
    end

    subgraph "VisualVerification"
        P["replay_trajectory.py"] -->|loads| Q["rt-fast Renderer"]
        Q -->|generates| R["MP4 Video"]
    end

    O -->|optional| P
```
Sources: [examples/baselines/ppo/README.md:80-89](), [docs/source/user_guide/reinforcement_learning/setup.md:67-85]()

### Quickstart Baseline Commands

To train a state-based PPO baseline on `PushCube-v1` [examples/baselines/ppo/README.md:20-24]():
```bash
python ppo.py --env_id="PushCube-v1" \
  --num_envs=2048 --update_epochs=8 --num_minibatches=32 \
  --total_timesteps=2_000_000 --eval_freq=10 --num-steps=20
```

To replay evaluation trajectories and render high-quality MP4 videos [examples/baselines/ppo/README.md:84-87]():
```bash
python -m mani_skill.trajectory.replay_trajectory \
  --traj-path=path/to/trajectory.h5 --use-env-states --shader="rt-fast" \
  --save-video --allow-failure -o "none"
```
Sources: [examples/baselines/ppo/README.md:20-89]()

---

# Page: Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)

# Reinforcement Learning Baselines (PPO, SAC, TD-MPC2)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/baselines/bc/README.md](examples/baselines/bc/README.md)
- [examples/baselines/experimental/sac_moe/.gitignore](examples/baselines/experimental/sac_moe/.gitignore)
- [examples/baselines/experimental/sac_moe/baselines.sh](examples/baselines/experimental/sac_moe/baselines.sh)
- [examples/baselines/experimental/sac_moe/baselines_parallel.sh](examples/baselines/experimental/sac_moe/baselines_parallel.sh)
- [examples/baselines/experimental/sac_moe/sac_moe.py](examples/baselines/experimental/sac_moe/sac_moe.py)
- [examples/baselines/experimental/sac_moe/sac_moe_rgbd.py](examples/baselines/experimental/sac_moe/sac_moe_rgbd.py)
- [examples/baselines/ppo/baselines.sh](examples/baselines/ppo/baselines.sh)
- [examples/baselines/ppo/ppo.py](examples/baselines/ppo/ppo.py)
- [examples/baselines/ppo/ppo_fast.py](examples/baselines/ppo/ppo_fast.py)
- [examples/baselines/ppo/ppo_rgb.py](examples/baselines/ppo/ppo_rgb.py)
- [examples/baselines/rfcl/.gitignore](examples/baselines/rfcl/.gitignore)
- [examples/baselines/rfcl/README.md](examples/baselines/rfcl/README.md)
- [examples/baselines/rfcl/baselines.sh](examples/baselines/rfcl/baselines.sh)
- [examples/baselines/rfcl/configs/base_sac_ms3.yml](examples/baselines/rfcl/configs/base_sac_ms3.yml)
- [examples/baselines/rfcl/configs/base_sac_ms3_sample_efficient.yml](examples/baselines/rfcl/configs/base_sac_ms3_sample_efficient.yml)
- [examples/baselines/rfcl/train.py](examples/baselines/rfcl/train.py)
- [examples/baselines/rlpd/.gitignore](examples/baselines/rlpd/.gitignore)
- [examples/baselines/rlpd/README.md](examples/baselines/rlpd/README.md)
- [examples/baselines/rlpd/baselines.sh](examples/baselines/rlpd/baselines.sh)
- [examples/baselines/rlpd/configs/base_rlpd_ms3.yml](examples/baselines/rlpd/configs/base_rlpd_ms3.yml)
- [examples/baselines/rlpd/configs/base_rlpd_ms3_sample_efficient.yml](examples/baselines/rlpd/configs/base_rlpd_ms3_sample_efficient.yml)
- [examples/baselines/rlpd/train_ms3.py](examples/baselines/rlpd/train_ms3.py)
- [examples/baselines/sac/.gitignore](examples/baselines/sac/.gitignore)
- [examples/baselines/sac/README.md](examples/baselines/sac/README.md)
- [examples/baselines/sac/sac.py](examples/baselines/sac/sac.py)
- [examples/baselines/sac/sac_rgbd.py](examples/baselines/sac/sac_rgbd.py)
- [examples/baselines/tdmpc2/.gitignore](examples/baselines/tdmpc2/.gitignore)
- [examples/baselines/tdmpc2/README.md](examples/baselines/tdmpc2/README.md)
- [examples/baselines/tdmpc2/baselines.sh](examples/baselines/tdmpc2/baselines.sh)
- [examples/baselines/tdmpc2/common/__init__.py](examples/baselines/tdmpc2/common/__init__.py)
- [examples/baselines/tdmpc2/common/buffer.py](examples/baselines/tdmpc2/common/buffer.py)
- [examples/baselines/tdmpc2/common/init.py](examples/baselines/tdmpc2/common/init.py)
- [examples/baselines/tdmpc2/common/layers.py](examples/baselines/tdmpc2/common/layers.py)
- [examples/baselines/tdmpc2/common/logger.py](examples/baselines/tdmpc2/common/logger.py)
- [examples/baselines/tdmpc2/common/math.py](examples/baselines/tdmpc2/common/math.py)
- [examples/baselines/tdmpc2/common/parser.py](examples/baselines/tdmpc2/common/parser.py)
- [examples/baselines/tdmpc2/common/scale.py](examples/baselines/tdmpc2/common/scale.py)
- [examples/baselines/tdmpc2/common/seed.py](examples/baselines/tdmpc2/common/seed.py)
- [examples/baselines/tdmpc2/common/world_model.py](examples/baselines/tdmpc2/common/world_model.py)
- [examples/baselines/tdmpc2/config.yaml](examples/baselines/tdmpc2/config.yaml)
- [examples/baselines/tdmpc2/envs/__init__.py](examples/baselines/tdmpc2/envs/__init__.py)
- [examples/baselines/tdmpc2/envs/maniskill.py](examples/baselines/tdmpc2/envs/maniskill.py)
- [examples/baselines/tdmpc2/envs/wrappers/pixels.py](examples/baselines/tdmpc2/envs/wrappers/pixels.py)
- [examples/baselines/tdmpc2/envs/wrappers/record_episode.py](examples/baselines/tdmpc2/envs/wrappers/record_episode.py)
- [examples/baselines/tdmpc2/envs/wrappers/tensor.py](examples/baselines/tdmpc2/envs/wrappers/tensor.py)
- [examples/baselines/tdmpc2/evaluate.py](examples/baselines/tdmpc2/evaluate.py)
- [examples/baselines/tdmpc2/tdmpc2.py](examples/baselines/tdmpc2/tdmpc2.py)
- [examples/baselines/tdmpc2/train.py](examples/baselines/tdmpc2/train.py)
- [examples/baselines/tdmpc2/trainer/offline_trainer.py](examples/baselines/tdmpc2/trainer/offline_trainer.py)
- [examples/baselines/tdmpc2/trainer/online_trainer.py](examples/baselines/tdmpc2/trainer/online_trainer.py)
- [mani_skill/envs/tasks/tabletop/pick_cube_cfgs.py](mani_skill/envs/tasks/tabletop/pick_cube_cfgs.py)

</details>



ManiSkill provides a suite of high-performance reinforcement learning (RL) baselines optimized for GPU-parallelized simulation. These baselines cover on-policy methods (PPO), off-policy methods (SAC), and model-based methods (TD-MPC2), supporting both state-based and vision-based (RGB/RGBD) observations.

Sources: [examples/baselines/ppo/ppo.py:1-23](), [examples/baselines/sac/sac.py:1-26](), [examples/baselines/tdmpc2/README.md:1-5]()

---

## Proximal Policy Optimization (PPO)

ManiSkill implements several variants of PPO, ranging from standard single-file implementations to highly optimized "fast" versions leveraging `torch.compile` and CUDA Graphs.

### Implementation Variants
*   **Standard PPO (`ppo.py`)**: A clean, single-file implementation based on CleanRL, supporting state-based observations [examples/baselines/ppo/ppo.py:121-162]().
*   **PPO RGB (`ppo_rgb.py`)**: Extends PPO to handle visual inputs using a `NatureCNN` encoder and a `DictArray` buffer to manage heterogeneous observation data (images + states) [examples/baselines/ppo/ppo_rgb.py:126-210]().
*   **PPO Fast (`ppo_fast.py`)**: An optimized version designed for high-throughput training on thousands of parallel environments. It uses `CudaGraphModule` from `tensordict` and `torch.compile` to minimize CPU-GPU synchronization overhead [examples/baselines/ppo/ppo_fast.py:8-30]().

### Architecture and Data Flow
The PPO implementation interacts directly with `ManiSkillVectorEnv` to collect rollouts. For visual observations, `FlattenRGBDObservationWrapper` and `DictArray` structure the tensors before passing them through feature extractors.

**Diagram: PPO Environment Interaction and Actor-Critic Execution**
```mermaid
graph TD
    subgraph "Environment Interaction"
        MSV["ManiSkillVectorEnv"] -->|"Obs (State/RGB)"| AGENT["Agent / Actor-Critic"]
        AGENT -->|"Actions"| MSV
    end

    subgraph "Agent Architecture (ppo_rgb.py)"
        OBS["Observation Dict"] -->|"Images"| CNN["NatureCNN"]
        OBS -->|"State"| FLATTEN["FlattenActionSpaceWrapper"]
        CNN -->|"Features"| CAT["Concat"]
        FLATTEN -->|"Features"| CAT
        CAT -->|"Latent"| ACTOR["actor_mean / actor_logstd"]
        CAT -->|"Latent"| CRITIC["critic"]
    end

    subgraph "Optimization Loop"
        ACTOR -->|"Log Probs / Entropy"| LOSS["PPO Surrogate Loss"]
        CRITIC -->|"Values"| LOSS
        LOSS -->|"Gradients"| OPT["torch.optim.Adam"]
    end
```
Sources: [examples/baselines/ppo/ppo.py:121-162](), [examples/baselines/ppo/ppo_rgb.py:126-210]()

### Key Classes
| Class | File | Description |
| :--- | :--- | :--- |
| `Args` | [examples/baselines/ppo/ppo.py:24-113]() | Dataclass for configuration and hyperparameter parsing via `tyro`. |
| `Agent` | [examples/baselines/ppo/ppo.py:121-162]() | MLP-based Actor-Critic network for state-based reinforcement learning. |
| `DictArray` | [examples/baselines/ppo/ppo_rgb.py:126-174]() | Buffer container for storing nested dictionary observation structures in PyTorch. |
| `Logger` | [examples/baselines/ppo/ppo.py:163-170]() | Unified logging wrapper for TensorBoard and Weights & Biases (`wandb`). |

Sources: [examples/baselines/ppo/ppo.py:24-170](), [examples/baselines/ppo/ppo_rgb.py:126-174]()

---

## Soft Actor-Critic (SAC)

The SAC baseline supports state-based (`sac.py`) and RGBD-based (`sac_rgbd.py`) off-policy learning. It is optimized for continuous control tasks in robotics and supports automatic entropy coefficient tuning [examples/baselines/sac/sac.py:112-113]().

### Replay Buffer and Storage
SAC uses a specialized `ReplayBuffer` class that manages tensor allocations across CPU or GPU (`buffer_device`). For vision-based experiments, `DictArray` manages memory-intensive image tensors [examples/baselines/sac/sac.py:136-162](), [examples/baselines/sac/sac_rgbd.py:138-166]().

### Key Components
*   **Actor**: Outputs a parameterized Gaussian distribution over actions, leveraging the reparameterization trick for policy gradient backpropagation [examples/baselines/sac/sac.py:228-251]().
*   **SoftQNetwork**: Twin Q-networks (Q1 and Q2) used to mitigate overestimation bias in continuous action-value estimation [examples/baselines/sac/sac.py:210-226]().
*   **Vision Encoders**: Custom CNN backbones processing `rgb`, `depth`, or `rgb+depth` streams combined with state vectors [examples/baselines/sac/sac_rgbd.py:216-258]().

Sources: [examples/baselines/sac/sac.py:136-251](), [examples/baselines/sac/sac_rgbd.py:138-258]()

---

## TD-MPC2 (Model-Based RL)

TD-MPC2 is a model-based RL algorithm that learns a latent world model and performs Model Predictive Control (MPC) via model predictive path integral (MPPI) planning [examples/baselines/tdmpc2/README.md:1-3]().

### Structure and Execution
*   **World Model (`TDMPC2`)**: Comprises an encoder, latent dynamics model, reward model, and Q-networks [examples/baselines/tdmpc2/tdmpc2.py]().
*   **Online Training (`online_trainer.py`)**: Interleaves environment rollouts with latent model updates using data sampled from a replay buffer.
*   **Evaluation (`evaluate.py`)**: Loads pretrained `.pt` model checkpoints to evaluate task success rates and record MP4 rollout videos [examples/baselines/tdmpc2/evaluate.py:20-126]().

Sources: [examples/baselines/tdmpc2/README.md:1-48](), [examples/baselines/tdmpc2/evaluate.py:20-126]()

---

## Advanced and Experimental Baselines

ManiSkill integrates several advanced frameworks combining offline datasets and online fine-tuning:

### RFCL (Reverse Forward Curriculum Learning)
Designed for sparse-reward manipulation tasks, RFCL leverages a very small number of demonstration trajectories (e.g., 5) to build a reverse curriculum. It is implemented in JAX for high-speed training performance [examples/baselines/rfcl/README.md:1-17]().

### RLPD (Reinforcement Learning from Prior Data)
Combines pre-collected offline demonstration data with online exploration. It samples transitions from both an offline buffer and an online buffer simultaneously to achieve high sample efficiency [examples/baselines/rlpd/README.md:1-8]().

### SAC-MoE (Experimental)
An experimental variant of SAC incorporating Mixture-of-Experts (MoE) layers into actor and critic networks to scale model capacity without proportional compute overhead [examples/baselines/experimental/sac_moe/sac_moe.py]().

Sources: [examples/baselines/rfcl/README.md:1-17](), [examples/baselines/rlpd/README.md:1-8](), [examples/baselines/experimental/sac_moe/sac_moe.py]()

---

## Training Configuration, Logging, and Hyperparameters

All RL baselines rely on structured dataclasses (parsed via `tyro` or `hydra`) to govern experiment parameters, environment vectorization, and logging frequency.

**Diagram: System Entity Mapping from Configuration to Logging and Storage**
```mermaid
graph LR
    subgraph "Configuration Space"
        TYRO["tyro.cli(Args)"] -->|"Hyperparameters"| TRAIN["Train Loop"]
        HYDRA["hydra.main"] -->|"Config YAML"| TDMPC["TDMPC2 Trainer"]
    end

    subgraph "Execution & Logging Entities"
        TRAIN -->|"Scalar Metrics"| WANDB["wandb.log / SummaryWriter"]
        TRAIN -->|"Episode Videos"| REC["RecordEpisode Wrapper"]
        TDMPC -->|"Evaluation Metrics"| EVAL["evaluate.py"]
    end

    subgraph "Data Storage"
        TRAIN -->|"Model Checkpoints"| PTH[".pt / .jx Files"]
        REC -->|"Trajectory Recordings"| H5[".h5 / .json Artifacts"]
    end
```
Sources: [examples/baselines/ppo/ppo.py:24-170](), [examples/baselines/tdmpc2/evaluate.py:20-126]()

### Common Hyperparameters
*   **`num_envs`**: Number of parallel environments (typically 512 to 4096 for GPU-accelerated PPO) [examples/baselines/ppo/baselines.sh:8-9]().
*   **`control_mode`**: Action space specification (e.g., `pd_joint_delta_pos`, `pd_ee_delta_pose`) [examples/baselines/sac/sac.py:84-85]().
*   **`partial_reset`**: If enabled, parallel environments automatically reset upon task termination rather than waiting for global horizon truncation [examples/baselines/ppo/ppo.py:60-61]().
*   **`utd` (Update-to-Data Ratio)**: Defines the number of gradient update steps performed per environment interaction step in off-policy algorithms like SAC [examples/baselines/sac/sac.py:116-117]().

Sources: [examples/baselines/ppo/ppo.py:24-105](), [examples/baselines/sac/sac.py:29-122]()

---

# Page: Imitation Learning Baselines (BC, Diffusion Policy, ACT)

# Imitation Learning Baselines (BC, Diffusion Policy, ACT)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/learning_from_demos/baselines.md](docs/source/user_guide/learning_from_demos/baselines.md)
- [examples/baselines/act/.gitignore](examples/baselines/act/.gitignore)
- [examples/baselines/act/README.md](examples/baselines/act/README.md)
- [examples/baselines/act/act/detr/backbone.py](examples/baselines/act/act/detr/backbone.py)
- [examples/baselines/act/act/detr/detr_vae.py](examples/baselines/act/act/detr/detr_vae.py)
- [examples/baselines/act/act/detr/position_encoding.py](examples/baselines/act/act/detr/position_encoding.py)
- [examples/baselines/act/act/detr/transformer.py](examples/baselines/act/act/detr/transformer.py)
- [examples/baselines/act/act/evaluate.py](examples/baselines/act/act/evaluate.py)
- [examples/baselines/act/act/make_env.py](examples/baselines/act/act/make_env.py)
- [examples/baselines/act/act/utils.py](examples/baselines/act/act/utils.py)
- [examples/baselines/act/baselines.sh](examples/baselines/act/baselines.sh)
- [examples/baselines/act/setup.py](examples/baselines/act/setup.py)
- [examples/baselines/act/train.py](examples/baselines/act/train.py)
- [examples/baselines/act/train_rgbd.py](examples/baselines/act/train_rgbd.py)
- [examples/baselines/bc/.gitignore](examples/baselines/bc/.gitignore)
- [examples/baselines/bc/bc.py](examples/baselines/bc/bc.py)
- [examples/baselines/bc/bc_rgbd.py](examples/baselines/bc/bc_rgbd.py)
- [examples/baselines/bc/behavior_cloning/evaluate.py](examples/baselines/bc/behavior_cloning/evaluate.py)
- [examples/baselines/bc/behavior_cloning/make_env.py](examples/baselines/bc/behavior_cloning/make_env.py)
- [examples/baselines/bc/examples.sh](examples/baselines/bc/examples.sh)
- [examples/baselines/bc/setup.py](examples/baselines/bc/setup.py)
- [examples/baselines/diffusion_policy/.gitignore](examples/baselines/diffusion_policy/.gitignore)
- [examples/baselines/diffusion_policy/README.md](examples/baselines/diffusion_policy/README.md)
- [examples/baselines/diffusion_policy/baselines.sh](examples/baselines/diffusion_policy/baselines.sh)
- [examples/baselines/diffusion_policy/diffusion_policy/conditional_unet1d.py](examples/baselines/diffusion_policy/diffusion_policy/conditional_unet1d.py)
- [examples/baselines/diffusion_policy/diffusion_policy/evaluate.py](examples/baselines/diffusion_policy/diffusion_policy/evaluate.py)
- [examples/baselines/diffusion_policy/diffusion_policy/make_env.py](examples/baselines/diffusion_policy/diffusion_policy/make_env.py)
- [examples/baselines/diffusion_policy/diffusion_policy/utils.py](examples/baselines/diffusion_policy/diffusion_policy/utils.py)
- [examples/baselines/diffusion_policy/setup.py](examples/baselines/diffusion_policy/setup.py)
- [examples/baselines/diffusion_policy/train.py](examples/baselines/diffusion_policy/train.py)
- [mani_skill/utils/wrappers/frame_stack.py](mani_skill/utils/wrappers/frame_stack.py)
- [mani_skill/utils/wrappers/gymnasium.py](mani_skill/utils/wrappers/gymnasium.py)

</details>



ManiSkill provides a suite of Imitation Learning (IL) baselines for learning robotic manipulation tasks from demonstrations. These baselines support both state-based and vision-based (RGB/RGBD) inputs and are optimized for the ManiSkill ecosystem, including support for GPU-parallelized evaluation.

## Overview and Data Flow

The imitation learning pipeline consists of three main stages: loading demonstration data from HDF5 files using `ManiSkillDataset` [examples/baselines/bc/bc.py:129-174](), training a policy via supervised learning (`DataLoader`, `IterationBasedBatchSampler` [examples/baselines/bc/bc.py:90-117]()), and evaluating the policy in ManiSkill environments using `make_eval_envs` [examples/baselines/diffusion_policy/diffusion_policy/make_env.py:8-28]() and `evaluate` [examples/baselines/diffusion_policy/diffusion_policy/evaluate.py:7-15]().

### System Data Flow

The following diagram illustrates how demonstration data is processed and used to train and evaluate policies, mapping natural language concepts to concrete code symbols.

**Diagram: Imitation Learning Data Pipeline**
```mermaid
graph TD
    subgraph "DataPreparation"
        A[".h5 Trajectory File"] --> B["ManiSkillDataset"]
        C[".json Meta Data"] --> B
    end

    subgraph "TrainingLoop"
        B --> D["DataLoader / IterationBasedBatchSampler"]
        D --> E["Policy Network BC/DP/ACT"]
        E --> F["Loss Computation"]
        F --> G["Optimizer.step"]
    end

    subgraph "Evaluation"
        E --> H["make_eval_envs"]
        H --> I["ManiSkillVectorEnv / CPUGymWrapper"]
        I --> J["evaluate"]
        J --> K["Success Rate Metrics"]
    end
```
Sources: [examples/baselines/bc/bc.py:129-174](), [examples/baselines/diffusion_policy/diffusion_policy/make_env.py:8-28](), [examples/baselines/diffusion_policy/diffusion_policy/evaluate.py:7-15]()

## Dataset Management

ManiSkill imitation learning baselines use a standardized HDF5 format for trajectories. The `ManiSkillDataset` class handles loading these trajectories, including observation and action sequences [examples/baselines/bc/bc.py:129-174]().

- **HDF5 Structure**: Data is stored in groups like `traj_0`, `traj_1`, containing datasets for `obs`, `actions`, and environment-specific metadata [examples/baselines/bc/bc.py:158-168]().
- **State Flattening**: For state-based IL, `flatten_state_dict_with_space` converts dictionary-based observations into flat vectors [examples/baselines/bc/bc_rgbd.py:112-146]().
- **Normalization**: Optional state normalization scales observations to mean 0 and standard deviation 1 [examples/baselines/bc/bc.py:135-135]().

Sources: [examples/baselines/bc/bc.py:129-183](), [examples/baselines/bc/bc_rgbd.py:91-109]()

## Behavior Cloning (BC)

Behavior Cloning is the simplest baseline, treating imitation as a supervised regression problem where the agent learns to map observations directly to actions.

### Implementation Details
- **Architecture**: A Multi-Layer Perceptron (MLP) constructed using `make_mlp` [examples/baselines/bc/bc_rgbd.py:101-109]().
- **Training**: Uses an `IterationBasedBatchSampler` to ensure consistent training iterations regardless of dataset size [examples/baselines/bc/bc.py:90-117]().
- **Visual BC**: `bc_rgbd.py` utilizes `FlattenRGBDObservationWrapper` to process image inputs before passing them to the policy network [examples/baselines/bc/bc_rgbd.py:18-18]().

Sources: [examples/baselines/bc/bc.py:27-86](), [examples/baselines/bc/bc_rgbd.py:1-26]()

## Diffusion Policy

Diffusion Policy expresses the robot's action distribution as a conditional generative model using Denoising Diffusion Probabilistic Models (DDPM).

### Key Components
- **Conditional UNet**: The core architecture is a `ConditionalUnet1D` that predicts action sequences conditioned on observation horizons [examples/baselines/diffusion_policy/train.py:25-25]().
- **Horizons**:
    - `obs_horizon`: Number of past observations used as context (default: 2) [examples/baselines/diffusion_policy/train.py:65-65]().
    - `pred_horizon`: Number of future actions predicted (default: 16) [examples/baselines/diffusion_policy/train.py:67-67]().
    - `act_horizon`: Number of predicted actions executed before re-planning (default: 8) [examples/baselines/diffusion_policy/train.py:66-66]().
- **Temporal Padding**: The `SmallDemoDataset_DiffusionPolicy` implements specific padding logic to allow the model to predict full horizons at episode boundaries [examples/baselines/diffusion_policy/train.py:97-140]().

**Diagram: Diffusion Policy Architecture Mapping**
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        UNet["ConditionalUnet1D"]
        Sched["DDPMScheduler"]
        EMA["EMAModel"]
        DS["SmallDemoDataset_DiffusionPolicy"]
    end

    subgraph "SystemRole"
        UNet -- "Noise Prediction" --> Out["Action Sequence"]
        Sched -- "Denoising Process" --> UNet
        EMA -- "Weights Averaging" --> UNet
        DS -- "Horizon Slicing" --> UNet
    end
```
Sources: [examples/baselines/diffusion_policy/train.py:22-25](), [examples/baselines/diffusion_policy/train.py:97-140]()

## Action Chunking with Transformers (ACT)

ACT uses a Conditional VAE (CVAE) with a Transformer backbone to predict chunks of actions, reducing the effective horizon control problem.

### Architecture
- **DETR-VAE**: The architecture is based on the DETR framework, implemented via `detr_vae.py` [examples/baselines/act/act/detr/detr_vae.py:1-10]().
- **Action Chunking**: Instead of predicting a single action, the transformer outputs an action sequence chunk executed across multiple steps.
- **Backbone**: Supports visual backbones (e.g., `ResNet` variants in `backbone.py`) for RGB-based tasks [examples/baselines/act/act/detr/backbone.py:1-10]().

Sources: [examples/baselines/act/README.md:1-15](), [examples/baselines/act/baselines.sh:1-38]()

## Evaluation Infrastructure

Baselines share a common evaluation structure designed to handle both CPU and GPU backends.

### make_env Helpers
The `make_eval_envs` function creates vectorized environments for evaluation:
- **CPU Backend**: Uses `gym.vector.AsyncVectorEnv` and wraps environments with `CPUGymWrapper` to ensure standard Gymnasium API compliance [examples/baselines/diffusion_policy/diffusion_policy/make_env.py:29-71]().
- **GPU Backend**: Uses `ManiSkillVectorEnv` for high-throughput parallel evaluation [examples/baselines/diffusion_policy/diffusion_policy/make_env.py:73-95]().
- **Frame Stacking**: Uses the `FrameStack` wrapper to provide temporal context for policies [examples/baselines/diffusion_policy/diffusion_policy/make_env.py:38-38]().

### Evaluation Scripts
The `evaluate` function runs the agent through the environment and collects metrics:
- **Action Sequences**: Iterates through the predicted `action_seq` before requesting a new policy inference step [examples/baselines/diffusion_policy/diffusion_policy/evaluate.py:7-23]().
- **Metrics**: Captures `success`, `return`, and `episode_len` from the environment's `info` dictionary [examples/baselines/diffusion_policy/diffusion_policy/evaluate.py:27-33]().

Sources: [examples/baselines/diffusion_policy/diffusion_policy/make_env.py:8-95](), [examples/baselines/diffusion_policy/diffusion_policy/evaluate.py:7-40](), [mani_skill/utils/wrappers/gymnasium.py:10-45]()

---

# Page: StableBaselines3 Integration

# StableBaselines3 Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/baselines/stable_baselines3/.gitignore](examples/baselines/stable_baselines3/.gitignore)
- [examples/baselines/stable_baselines3/README.md](examples/baselines/stable_baselines3/README.md)
- [examples/baselines/stable_baselines3/example.py](examples/baselines/stable_baselines3/example.py)
- [mani_skill/vector/wrappers/sb3.py](mani_skill/vector/wrappers/sb3.py)

</details>



This page documents the integration of Stable-Baselines3 (SB3) with ManiSkill via the `ManiSkillSB3VectorEnv` wrapper [mani_skill/vector/wrappers/sb3.py:30-31](). It covers wrapper implementation details, data flow translation between GPU tensors and NumPy arrays, algorithm execution, performance considerations, and reference example scripts.

## ManiSkillSB3VectorEnv Wrapper

The `ManiSkillSB3VectorEnv` class inherits from `stable_baselines3.common.vec_env.base_vec_env.VecEnv` and adapts ManiSkill's GPU-parallelized environment (`BaseEnv`) to conform to SB3's vector environment specification [mani_skill/vector/wrappers/sb3.py:7-31](). 

### Implementation Details

Key mechanisms implemented within `ManiSkillSB3VectorEnv` include:
- **Initialization & Space Translation**: Configures observation and action spaces using `env.base_env.single_observation_space` and `env.base_env.single_action_space` [mani_skill/vector/wrappers/sb3.py:33-36]().
- **Tensor-to-NumPy Bridging**: ManiSkill executes operations using PyTorch GPU tensors, whereas SB3 expects NumPy arrays. Methods like `reset()` and `step_wait()` convert GPU tensors to CPU NumPy arrays [mani_skill/vector/wrappers/sb3.py:58-63, 77-80]().
- **Episode Metrics Tracking**: Tracks `episode_returns`, `episode_lengths`, and execution times per sub-environment to populate standard SB3 monitor info fields [mani_skill/vector/wrappers/sb3.py:40-48, 83-93]().
- **Auto-Reset Logic**: When sub-environments terminate or truncate, terminal observations are recorded and a selective partial reset is triggered via `self._env.reset(options=dict(env_idx=reset_indices))` [mani_skill/vector/wrappers/sb3.py:95-109]().

**SB3 Integration Data Flow**
```mermaid
graph TD
    subgraph "SB3AlgorithmSpace"
        A["stable_baselines3.PPO"]
        B["np.ndarray (Actions)"]
        C["VecEnvStepReturn (Obs/Rews/Dones)"]
    end

    subgraph "ManiSkillSB3VectorEnv"
        D["step_async(actions)"]
        E["step_wait()"]
        F["select_index_from_dict()"]
    end

    subgraph "ManiSkillCore"
        H["BaseEnv (GPU Sim)"]
        I["torch.Tensor (Actions)"]
        J["torch.Tensor (Obs/Rews)"]
    end

    A -->|"passes actions"| D
    D -->|"stores"| B
    B -->|"converts to tensor"| I
    I --> H
    H --> J
    J -->|"cpu().numpy()"| E
    E --> F
    F --> C
    C --> A
```
Sources: [mani_skill/vector/wrappers/sb3.py:17-26](), [mani_skill/vector/wrappers/sb3.py:65-111]()

## Using SB3 Algorithms

Integrating ManiSkill tasks with SB3 models such as `PPO` requires wrapping the environment and passing it directly to the model constructor [examples/baselines/stable_baselines3/example.py:13-17]().

### Training Workflow and Code Entity Mapping

The diagram below maps natural language training concepts to their corresponding code entities in the codebase.

**SB3 Code Entity Mapping**
```mermaid
graph LR
    subgraph "EnvironmentInitialization"
        MS_ENV["gym.make('PushCube-v1', num_envs=64)"]
        WRAPPER["ManiSkillSB3VectorEnv"]
    end

    subgraph "ModelTrainingAndEvaluation"
        PPO_MODEL["stable_baselines3.PPO"]
        RECORD["RecordEpisode"]
    end

    MS_ENV -->|"wrapped by"| WRAPPER
    WRAPPER -->|"passed to"| PPO_MODEL
    PPO_MODEL -->|"learn()"| TRAIN["Training Loop"]
    PPO_MODEL -->|"predict()"| EVAL["Evaluation Phase"]
    EVAL -->|"wrapped by"| RECORD
```
Sources: [examples/baselines/stable_baselines3/example.py:13-31]()

### Key Functions and Methods

| Function / Class | Role and Description |
| :--- | :--- |
| `ManiSkillSB3VectorEnv.__init__` | Initializes tracking tensors and links to the underlying `BaseEnv` [mani_skill/vector/wrappers/sb3.py:33-50](). |
| `ManiSkillSB3VectorEnv.reset` | Resets the parallel environments and returns initial observations as NumPy arrays [mani_skill/vector/wrappers/sb3.py:58-63](). |
| `ManiSkillSB3VectorEnv.step_wait` | Steps simulation, calculates returns/lengths, handles partial auto-resets, and returns `(obs, rews, dones, infos)` [mani_skill/vector/wrappers/sb3.py:68-111](). |
| `select_index_from_dict` | Helper utility to extract individual environment slices from batched observation dictionaries for terminal states [mani_skill/vector/wrappers/sb3.py:17-26, 99-101](). |

Sources: [mani_skill/vector/wrappers/sb3.py:17-111]()

## Performance Considerations

While SB3 offers a clean, standardized API for reinforcement learning, users should note several performance trade-offs when combining it with ManiSkill:
1. **CPU/GPU Overhead**: SB3 relies heavily on CPU-based data processing and NumPy arrays. Converting batched PyTorch GPU tensors back and forth introduces serialization and transfer overhead [examples/baselines/stable_baselines3/README.md:3]().
2. **Hyperparameter Tuning**: Default SB3 hyperparameters are not specifically tuned for ManiSkill's high-throughput parallel simulation environments, meaning convergence rates may lag behind native ManiSkill baseline implementations [examples/baselines/stable_baselines3/README.md:3]().

Sources: [examples/baselines/stable_baselines3/README.md:1-18]()

## Example Training Script

An end-to-end reference script is located at `examples/baselines/stable_baselines3/example.py`. It illustrates the complete lifecycle:
1. Instantiating a vectorized environment (`PushCube-v1` with 64 parallel environments) [examples/baselines/stable_baselines3/example.py:13]().
2. Wrapping the environment with `ManiSkillSB3VectorEnv` [examples/baselines/stable_baselines3/example.py:15]().
3. Training a `PPO` model using an MLP policy [examples/baselines/stable_baselines3/example.py:17-18]().
4. Saving, reloading, and evaluating the model with video recording via the `RecordEpisode` wrapper [examples/baselines/stable_baselines3/example.py:19-31]().

Sources: [examples/baselines/stable_baselines3/example.py:1-33]()

---

# Page: GPU Simulation and Performance

# GPU Simulation and Performance

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/concepts/gpu_simulation.md](docs/source/user_guide/concepts/gpu_simulation.md)
- [docs/source/user_guide/concepts/simulation_101.md](docs/source/user_guide/concepts/simulation_101.md)
- [docs/source/user_guide/wrappers/record.md](docs/source/user_guide/wrappers/record.md)
- [mani_skill/examples/benchmarking/README.md](mani_skill/examples/benchmarking/README.md)
- [mani_skill/examples/benchmarking/envs/isaaclab/__init__.py](mani_skill/examples/benchmarking/envs/isaaclab/__init__.py)
- [mani_skill/examples/benchmarking/envs/maniskill/__init__.py](mani_skill/examples/benchmarking/envs/maniskill/__init__.py)
- [mani_skill/examples/benchmarking/gpu_sim.py](mani_skill/examples/benchmarking/gpu_sim.py)
- [mani_skill/examples/benchmarking/plot_results.py](mani_skill/examples/benchmarking/plot_results.py)
- [mani_skill/examples/benchmarking/profiling.py](mani_skill/examples/benchmarking/profiling.py)
- [mani_skill/examples/benchmarking/scripts/maniskill.sh](mani_skill/examples/benchmarking/scripts/maniskill.sh)

</details>



ManiSkill leverages the **NVIDIA PhysX** physics engine via SAPIEN to perform massively parallelized simulation on the GPU [docs/source/user_guide/concepts/gpu_simulation.md:1-3](). This architecture allows for simulating thousands of environments simultaneously, providing high-throughput data generation for reinforcement learning and robotics research.

This page serves as a high-level parent overview of the GPU simulation architecture and benchmarking suite. For detailed implementation mechanics, see [GPU Simulation Internals](#8.1) and [Performance Benchmarking](#8.2).

---

## GPU Simulation Architecture

The core concept of ManiSkill's GPU simulation is the organization of parallel environments into **sub-scenes** within a single global PhysX scene [docs/source/user_guide/concepts/gpu_simulation.md:7-9](). Each sub-scene represents an independent workspace for a task, with poses automatically managed to be relative to the sub-scene's origin [docs/source/user_guide/concepts/gpu_simulation.md:7-12]().

### Execution Lifecycle
The GPU simulation lifecycle is divided into initialization and stepping phases:
1.  **Reconfiguration & Initialization**: Objects are loaded, and `physx_system.gpu_init()` is called to allocate GPU memory buffers [docs/source/user_guide/concepts/gpu_simulation.md:21-25]().
2.  **State Application**: Initial poses and joint states are written to GPU buffers using `gpu_apply_*` methods [docs/source/user_guide/concepts/gpu_simulation.md:26-26]().
3.  **Simulation Step**: Actions are processed into control signals and applied to the GPU. The simulation steps forward, and results are retrieved via `gpu_fetch_*` calls [docs/source/user_guide/concepts/gpu_simulation.md:35-42]().

### Data Flow Diagram: Natural Language to Code Entities

The following diagram maps high-level simulation concepts to the specific code entities and GPU buffers that implement them.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["Parallel Environments"]
        B["Physics State"]
        C["Robot Control"]
        D["Observation Gathering"]
    end

    subgraph "CodeEntitySpace"
        A1["SubScenes_SimConfig_Spacing"]
        B1["physx_system.cuda_rigid_body_data"]
        C1["gpu_apply_articulation_target_position"]
        D1["gpu_fetch_articulation_qpos"]
    end

    A -->|"Implemented as"| A1
    B -->|"Stored in"| B1
    C -->|"Executed via"| C1
    D -->|"Retrieved via"| D1

    style A1 stroke-dasharray: 5 5
    style B1 stroke-dasharray: 5 5
    style C1 stroke-dasharray: 5 5
    style D1 stroke-dasharray: 5 5
```
**Sources:** [docs/source/user_guide/concepts/gpu_simulation.md:7-14](), [docs/source/user_guide/concepts/gpu_simulation.md:35-45](), [docs/source/user_guide/concepts/gpu_simulation.md:50-53]()

For a deep dive into memory tuning, partial resets, and the `BatchedRNG` system, see [GPU Simulation Internals](#8.1).

---

## Performance Benchmarking

ManiSkill includes a comprehensive suite of benchmarking tools to measure simulation and rendering throughput (FPS). The primary execution script is `gpu_sim.py`, which supports both state-based and visual observation modes [mani_skill/examples/benchmarking/gpu_sim.py:21-38]().

### Benchmarking Utilities
*   **`Profiler`**: A utility class tracking CPU/GPU memory usage via `pynvml` and calculating Frames Per Second (FPS) and Parallel Steps Per Second (PSPS) [mani_skill/examples/benchmarking/profiling.py:23-46]().
*   **Benchmark Environments**: Standardized environments such as `FrankaPickCubeBenchmark-v1` and `CartpoleBalanceBenchmark-v1` [mani_skill/examples/benchmarking/gpu_sim.py:18-18]().
*   **Visualization**: The `plot_results.py` script generates comparative performance graphs [mani_skill/examples/benchmarking/plot_results.py:24-27]().

### System Mapping: Benchmarking Components

```mermaid
graph LR
    subgraph "BenchmarkingWorkflow"
        Run["RunBenchmark"]
        Track["TrackMetrics"]
        Vis["VisualizeResults"]
    end

    subgraph "CodeImplementation"
        RunCode["gpu_sim.py"]
        TrackCode["profiling.py_Profiler"]
        VisCode["plot_results.py"]
    end

    Run --> RunCode
    Track --> TrackCode
    Vis --> VisCode

    RunCode -->|"Uses"| TrackCode
    TrackCode -->|"Saves to"| CSV["benchmark_results/*.csv"]
    CSV -->|"Input for"| VisCode
```
**Sources:** [mani_skill/examples/benchmarking/gpu_sim.py:43-44](), [mani_skill/examples/benchmarking/profiling.py:53-57](), [mani_skill/examples/benchmarking/plot_results.py:87-94]()

### Key Performance Metrics
| Metric | Description | Code Reference |
| :--- | :--- | :--- |
| **FPS** | Total frames per second across all environments | [mani_skill/examples/benchmarking/profiling.py:106-106]() |
| **PSPS** | Number of `env.step` calls per second | [mani_skill/examples/benchmarking/profiling.py:107-107]() |
| **GPU Mem** | Memory usage tracked via NVML | [mani_skill/examples/benchmarking/profiling.py:125-133]() |

For detailed benchmarking instructions, shell scripts, and published results, see [Performance Benchmarking](#8.2).

---

## Child Pages

*   **[GPU Simulation Internals](#8.1)**: Detailed look at `physx_cuda` backend, GPU buffer organization (`cuda_rigid_body_data`), and memory configuration tuning via `GPUMemoryConfig`.
*   **[Performance Benchmarking](#8.2)**: Guide to using `gpu_sim.py`, running the benchmark matrix, and interpreting results compared to Isaac Lab.

---

# Page: GPU Simulation Internals

# GPU Simulation Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/user_guide/concepts/gpu_simulation.md](docs/source/user_guide/concepts/gpu_simulation.md)
- [docs/source/user_guide/concepts/simulation_101.md](docs/source/user_guide/concepts/simulation_101.md)
- [docs/source/user_guide/wrappers/record.md](docs/source/user_guide/wrappers/record.md)
- [mani_skill/envs/sapien_env.py](mani_skill/envs/sapien_env.py)
- [mani_skill/envs/scene.py](mani_skill/envs/scene.py)
- [mani_skill/envs/utils/randomization/batched_rng.py](mani_skill/envs/utils/randomization/batched_rng.py)
- [mani_skill/envs/utils/system/backend.py](mani_skill/envs/utils/system/backend.py)
- [mani_skill/examples/demo_random_action.py](mani_skill/examples/demo_random_action.py)
- [mani_skill/render/utils.py](mani_skill/render/utils.py)
- [mani_skill/utils/building/actor_builder.py](mani_skill/utils/building/actor_builder.py)
- [mani_skill/utils/building/articulation_builder.py](mani_skill/utils/building/articulation_builder.py)
- [mani_skill/utils/building/ground.py](mani_skill/utils/building/ground.py)
- [mani_skill/utils/scene_builder/table/scene_builder.py](mani_skill/utils/scene_builder/table/scene_builder.py)
- [mani_skill/utils/structs/types.py](mani_skill/utils/structs/types.py)

</details>



## Purpose and Scope

This page covers the technical implementation of ManiSkill's GPU simulation pipeline. It details the underlying `physx_cuda` backend integration via SAPIEN, the coordination of parallel sub-scenes through `ManiSkillScene`, state masking for partial resets, batched random number generation (`BatchedRNG`), and GPU memory configuration tuning using `GPUMemoryConfig`.

---

## Architecture Overview

ManiSkill supports both CPU and GPU execution backends, configured via the `sim_backend` parameter in `BaseEnv` [mani_skill/envs/sapien_env.py:95-97](). The system parses backend specifications and initializes the appropriate hardware context using `parse_sim_and_render_backend` [mani_skill/envs/utils/system/backend.py:52-107]().

- **`physx_cpu`**: Instantiated when `num_envs == 1`. Executes a single `sapien.Scene` on the CPU device (`torch.device("cpu")`) [mani_skill/envs/sapien_env.py:49](), [mani_skill/envs/utils/system/backend.py:58-60]().
- **`physx_cuda`**: Instantiated when `num_envs > 1`. Automatically provisions a `physx.PhysxGpuSystem` and maps simulation tensors directly onto CUDA memory via `torch.device` [mani_skill/envs/sapien_env.py:68-70](), [mani_skill/envs/utils/system/backend.py:61-64]().

**GPU Simulation Entity Mapping**
```mermaid
graph TD
    BaseEnv["BaseEnv"] -- "initializes" --> ManiSkillScene["ManiSkillScene"]
    ManiSkillScene -- "manages list of" --> SapienScene["sapien.Scene"]
    SapienScene -- "contains" --> PhysxSystem["physx.PhysxGpuSystem"]
    PhysxSystem -- "allocates" --> GpuTensors["State Tensors (Pos, Vel, Force)"]
    GpuTensors -- "wrapped by" --> ActorArticulation["Actor / Articulation Structs"]
    BaseEnv -- "calls step()" --> PhysxSystem
```
Sources: [mani_skill/envs/sapien_env.py:45-101](), [mani_skill/envs/scene.py:42-70](), [mani_skill/envs/utils/system/backend.py:15-107]()

---

## ManiSkillScene and Sub-Scene Management

The `ManiSkillScene` class serves as the central manager for parallel sub-scenes (`sapien.Scene`) [mani_skill/envs/scene.py:42-49](). In a GPU simulation, multiple isolated physics scenes are stepped concurrently. `ManiSkillScene` intercepts API calls (such as setting poses, velocities, or drive targets) and broadcasts them across all sub-scenes.

### Partial Resets and State Masking
To support efficient reinforcement learning loops where only a subset of environments terminate simultaneously, ManiSkill implements **partial resets**:
- A boolean tensor `_reset_mask` tracks which sub-scenes require resetting [mani_skill/envs/scene.py:97-101]().
- Wrapper structs (`Actor`, `Link`, `Articulation`) inspect this mask to apply reset operations selectively without halting the entire vector batch.

### GPU Contact Queries
Querying contact forces on the GPU can stall the pipeline if executed naively. `ManiSkillScene` caches pairwise contact queries inside `pairwise_contact_queries` [mani_skill/envs/scene.py:106-110](). These queries are rebuilt only when unique object configuration hashes change (`_pairwise_contact_query_unique_hashes`), minimizing CUDA synchronization overhead [mani_skill/envs/scene.py:111-115]().

Sources: [mani_skill/envs/scene.py:42-124]()

---

## Reproducible Randomization: BatchedRNG

To ensure that individual environments within a batched simulation maintain reproducible and consistent stochasticity regardless of the total environment count (`num_envs`), ManiSkill provides `BatchedRNG` [mani_skill/envs/utils/randomization/batched_rng.py:1-4]().

- `BatchedRNG` subclasses `np.random.RandomState` and wraps a sequence of independent `RandomState` instances—one per sub-environment [mani_skill/envs/utils/randomization/batched_rng.py:13-16]().
- It supports initialization via `BatchedRNG.from_seeds()` [mani_skill/envs/utils/randomization/batched_rng.py:19-23]().
- Indexing `BatchedRNG` (e.g., `rng[env_idx]`) allows slicing subsets of environment generators during partial resets or multi-agent partitioning [mani_skill/envs/utils/randomization/batched_rng.py:30-34]().

Sources: [mani_skill/envs/utils/randomization/batched_rng.py:1-72]()

---

## Memory Configuration and Tuning

PhysX GPU memory allocations are governed by the `GPUMemoryConfig` dataclass, which is nested within `SimConfig` [mani_skill/utils/structs/types.py:11-30](), [mani_skill/utils/structs/types.py:77-95](). If simulation limits are exceeded, PhysX raises buffer overflow exceptions.

| Parameter | Default Value | Description / Error Triggered |
| :--- | :--- | :--- |
| `temp_buffer_capacity` | `$2^{24}$` | Pinned host linear memory allocator (`PxgPinnedHostLinearMemoryAllocator` overflow) [mani_skill/utils/structs/types.py:15-16]() |
| `max_rigid_contact_count` | `$2^{19}$` | Maximum rigid contact count (`Contact buffer overflow detected`) [mani_skill/utils/structs/types.py:17-18]() |
| `max_rigid_patch_count` | `$2^{18}$` | Maximum contact patch count (`Patch buffer overflow detected`) [mani_skill/utils/structs/types.py:19-22]() |
| `heap_capacity` | `$2^{26}$` | Total GPU heap size for PhysX internal allocations [mani_skill/utils/structs/types.py:23-23]() |
| `collision_stack_size` | `$64 \times 64 \times 1024$` | Collision detection stack size (`Collision stack overflow detected`) [mani_skill/utils/structs/types.py:29-30]() |

Sources: [mani_skill/utils/structs/types.py:11-95]()

---

## Scene Building and Spatial Layout Internals

Builders such as `ActorBuilder` and `ArticulationBuilder` are extended from SAPIEN to target batched scenes [mani_skill/utils/building/actor_builder.py:21-25](), [mani_skill/utils/building/articulation_builder.py:23-24]().

- **Scene Selection**: Objects can be instantiated across specific subsets of sub-scenes using `set_scene_idxs()` [mani_skill/utils/building/actor_builder.py:42-52](), [mani_skill/utils/building/articulation_builder.py:41-51]().
- **Ground Plane Optimization**: When `parallel_in_single_scene` is enabled, utility builders like `build_ground` restrict ground collision and visual plane creation to index `[0]` to conserve GPU memory and prevent redundant shape evaluation [mani_skill/utils/building/ground.py:41-43]().

**Object Construction Flow**
```mermaid
graph TD
    ActorBuilder["ActorBuilder"] -- "calls set_scene()" --> ManiSkillScene["ManiSkillScene"]
    ActorBuilder -- "iterates over" --> SceneIndices["scene_idxs"]
    SceneIndices -- "targets" --> SubScene["sapien.Scene"]
    SubScene -- "builds component via" --> PhysxComponent["physx.PhysxRigidDynamicComponent"]
    PhysxComponent -- "returns" --> ActorStruct["Actor"]
```
Sources: [mani_skill/utils/building/actor_builder.py:21-75](), [mani_skill/utils/building/articulation_builder.py:23-145](), [mani_skill/utils/building/ground.py:18-45]()

---

# Page: Performance Benchmarking

# Performance Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/videos/performance_benchmark/cartpole_video_comparison_640x480.mp4](docs/source/_static/videos/performance_benchmark/cartpole_video_comparison_640x480.mp4)
- [docs/source/_static/videos/performance_benchmark/isaac_lab_cartpole_640x480.mp4](docs/source/_static/videos/performance_benchmark/isaac_lab_cartpole_640x480.mp4)
- [docs/source/_static/videos/performance_benchmark/maniskill_cartpole_640x480.mp4](docs/source/_static/videos/performance_benchmark/maniskill_cartpole_640x480.mp4)
- [docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/isaac_lab.csv](docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/isaac_lab.csv)
- [docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/maniskill.csv](docs/source/user_guide/additional_resources/benchmarking_results/rtx_4090/maniskill.csv)
- [docs/source/user_guide/additional_resources/performance_benchmarking.md](docs/source/user_guide/additional_resources/performance_benchmarking.md)
- [docs/source/user_guide/concepts/controllers.md](docs/source/user_guide/concepts/controllers.md)
- [docs/source/user_guide/getting_started/docker.md](docs/source/user_guide/getting_started/docker.md)
- [mani_skill/examples/benchmarking/README.md](mani_skill/examples/benchmarking/README.md)
- [mani_skill/examples/benchmarking/envs/isaaclab/__init__.py](mani_skill/examples/benchmarking/envs/isaaclab/__init__.py)
- [mani_skill/examples/benchmarking/envs/isaaclab/cartpole_visual.py](mani_skill/examples/benchmarking/envs/isaaclab/cartpole_visual.py)
- [mani_skill/examples/benchmarking/envs/isaaclab/franka.py](mani_skill/examples/benchmarking/envs/isaaclab/franka.py)
- [mani_skill/examples/benchmarking/envs/maniskill/__init__.py](mani_skill/examples/benchmarking/envs/maniskill/__init__.py)
- [mani_skill/examples/benchmarking/envs/maniskill/assets/black_grid.png](mani_skill/examples/benchmarking/envs/maniskill/assets/black_grid.png)
- [mani_skill/examples/benchmarking/envs/maniskill/assets/cartpole.xml](mani_skill/examples/benchmarking/envs/maniskill/assets/cartpole.xml)
- [mani_skill/examples/benchmarking/envs/maniskill/assets/common/materials.xml](mani_skill/examples/benchmarking/envs/maniskill/assets/common/materials.xml)
- [mani_skill/examples/benchmarking/envs/maniskill/assets/common/skybox.xml](mani_skill/examples/benchmarking/envs/maniskill/assets/common/skybox.xml)
- [mani_skill/examples/benchmarking/envs/maniskill/assets/common/visual.xml](mani_skill/examples/benchmarking/envs/maniskill/assets/common/visual.xml)
- [mani_skill/examples/benchmarking/envs/maniskill/cartpole.py](mani_skill/examples/benchmarking/envs/maniskill/cartpole.py)
- [mani_skill/examples/benchmarking/gpu_sim.py](mani_skill/examples/benchmarking/gpu_sim.py)
- [mani_skill/examples/benchmarking/isaac_lab_gpu_sim.py](mani_skill/examples/benchmarking/isaac_lab_gpu_sim.py)
- [mani_skill/examples/benchmarking/plot_results.py](mani_skill/examples/benchmarking/plot_results.py)
- [mani_skill/examples/benchmarking/profiling.py](mani_skill/examples/benchmarking/profiling.py)
- [mani_skill/examples/benchmarking/scripts/isaac_lab.sh](mani_skill/examples/benchmarking/scripts/isaac_lab.sh)
- [mani_skill/examples/benchmarking/scripts/maniskill.sh](mani_skill/examples/benchmarking/scripts/maniskill.sh)

</details>



Performance benchmarking in ManiSkill provides tools to measure simulation and rendering throughput (FPS), GPU memory utilization, and comparison metrics against other simulators like Isaac Lab. These utilities are designed to help developers optimize their environments and scale robot learning experiments effectively.

## Benchmarking Architecture

The benchmarking system is built around a centralized script `mani_skill/examples/benchmarking/gpu_sim.py` that leverages a `Profiler` utility defined in `mani_skill/examples/benchmarking/profiling.py` to capture high-resolution timing and memory statistics. It supports both ManiSkill environments and specific benchmark-tuned environments designed for fair cross-simulator comparison.

### System Flow and Entities

The following diagram illustrates the relationship between the benchmarking script, the profiling utilities, and the environment interfaces.

**Benchmarking Data Flow**

```mermaid
graph TD
    subgraph "Execution Layer"
        G["gpu_sim.py"]
        P["Profiler (profiling.py)"]
    end

    subgraph "Environment Space"
        E["gym.make(env_id)"]
        B["Benchmark Envs (maniskill/cartpole.py)"]
        V["ManiSkillVectorEnv"]
    end

    subgraph "Data Output"
        C["CSV Results (benchmark_results/)"]
        PL["plot_results.py"]
        VID["Video (images_to_video)"]
    end

    G -->|"initializes"| P
    G -->|"creates"| E
    E -->|"wraps"| B
    G -->|"step(actions)"| E
    P -->|"profile context"| G
    P -->|"collects stats"| C
    C -->|"input"| PL
    G -->|"render()"| VID
```

Sources: [mani_skill/examples/benchmarking/gpu_sim.py:43-118](), [mani_skill/examples/benchmarking/profiling.py:23-111]()

## Core Benchmarking Components

### The `Profiler` Utility
The `Profiler` class in `mani_skill/examples/benchmarking/profiling.py` is the primary tool for measuring performance. It uses `pynvml` to track GPU memory usage and `psutil` for CPU memory [mani_skill/examples/benchmarking/profiling.py:35-45]().

Key features include:
*   **Context Management**: The `profile` method captures delta time, FPS, and memory usage for a block of code [mani_skill/examples/benchmarking/profiling.py:91-111]().
*   **Result Persistence**: `update_csv` manages result files, replacing or appending rows based on unique configuration identifiers (`env_id`, `num_envs`, etc.) [mani_skill/examples/benchmarking/profiling.py:53-88]().
*   **Metrics**: It calculates `fps` (`total_steps * num_envs / dt`) and `psps` (parallel steps per second, `total_steps / dt`) [mani_skill/examples/benchmarking/profiling.py:104-107]().

### `gpu_sim.py` Script
This is the main entry point for running benchmarks. It supports:
*   **CPU vs GPU**: Toggling between `physx_cuda` and `physx_cpu` (via `AsyncVectorEnv`) [mani_skill/examples/benchmarking/gpu_sim.py:58-84]().
*   **Observation Modes**: Benchmarking `state`, `rgb`, `depth`, and `rgb+depth` [mani_skill/examples/benchmarking/gpu_sim.py:22-22]().
*   **Warmup**: Executing a warmup step and reset before recording to ensure JIT kernels are compiled [mani_skill/examples/benchmarking/gpu_sim.py:91-93]().

Sources: [mani_skill/examples/benchmarking/profiling.py:23-111](), [mani_skill/examples/benchmarking/gpu_sim.py:1-118]()

## Benchmark Environments

To ensure "apples-to-apples" comparisons, ManiSkill provides specific benchmark environments in `mani_skill/examples/benchmarking/envs/`. These environments often strip away reward calculations and complex logic to focus purely on simulation and rendering throughput.

| Environment | Code Entity | Description |
| :--- | :--- | :--- |
| **Cartpole Balance** | `CartpoleBalanceBenchmark-v1` | Ported from MJCF, tuned to match Isaac Lab's solver iterations [mani_skill/examples/benchmarking/envs/maniskill/cartpole.py:62-63](). |
| **Franka Pick Cube** | `FrankaPickCubeBenchmark-v1` | Standard manipulation task for measuring robot + object interaction speed [mani_skill/examples/benchmarking/gpu_sim.py:18-18](). |
| **Franka Move** | `FrankaMoveBenchmark-v1` | Measures throughput of a complex articulation (Panda arm) in motion [mani_skill/examples/benchmarking/gpu_sim.py:18-18](). |

Sources: [mani_skill/examples/benchmarking/envs/maniskill/cartpole.py:19-70](), [mani_skill/examples/benchmarking/gpu_sim.py:18-18]()

## Comparison with Isaac Lab

ManiSkill includes scripts and environments to compare performance directly with NVIDIA Isaac Lab.

### Methodology
*   **Solver Alignment**: Physics parameters like `solver_position_iterations` (default 4) and `sim_freq` (default 120Hz) are aligned [mani_skill/examples/benchmarking/envs/maniskill/cartpole.py:73-83]().
*   **Rendering**: Isaac Lab uses ray-tracing via RTX, while ManiSkill uses SAPIEN's rasterization renderer for parallel rendering [docs/source/user_guide/additional_resources/performance_benchmarking.md:11-20]().
*   **Camera Setups**: Benchmarks often simulate realistic setups like the **Droid Dataset** (3x 320x180 RGB) or **Open-X** (1x 640x480 RGB) [docs/source/user_guide/additional_resources/performance_benchmarking.md:45-53]().

### Result Visualization
The `mani_skill/examples/benchmarking/plot_results.py` script generates comparison graphs from CSV data [mani_skill/examples/benchmarking/plot_results.py:1-15](). It produces:
*   **FPS vs. Num Envs**: Bar and line plots showing scaling performance [mani_skill/examples/benchmarking/plot_results.py:39-82]().
*   **Memory Annotation**: Data points are annotated with GPU memory usage in GB [mani_skill/examples/benchmarking/plot_results.py:58-61]().

Sources: [docs/source/user_guide/additional_resources/performance_benchmarking.md:5-20](), [mani_skill/examples/benchmarking/plot_results.py:1-82]()

## Published Performance Numbers

Benchmarking on an **NVIDIA RTX 4090** shows that ManiSkill achieves significantly higher FPS in rendering-heavy tasks and is more GPU memory efficient than ray-tracing based alternatives.

### Summary of Results
*   **State-only**: Can exceed 30,000+ FPS on simple tasks like Cartpole at high environment counts [docs/source/user_guide/additional_resources/performance_benchmarking.md:39-43]().
*   **RGB Rendering**: Maintains high throughput even with large camera resolutions (e.g., 512x512) due to the optimized rasterization pipeline [docs/source/user_guide/additional_resources/performance_benchmarking.md:55-65]().
*   **Memory Usage**: ManiSkill typically uses significantly less VRAM for realistic camera setups, which is critical for RL workloads that store observations in a GPU replay buffer [docs/source/user_guide/additional_resources/performance_benchmarking.md:9-10]().

### Reproduction Commands
To reproduce ManiSkill results:
```bash
# Benchmark state FPS for Cartpole
python gpu_sim.py -e "CartpoleBalanceBenchmark-v1" -n 2048 -o state

# Benchmark RGB rendering with specific camera config
python gpu_sim.py -e "CartpoleBalanceBenchmark-v1" -n 1024 -o rgb --num-cams 1 --cam-width 256 --cam-height 256
```
Sources: [mani_skill/examples/benchmarking/README.md:44-58](), [docs/source/user_guide/additional_resources/performance_benchmarking.md:7-10]()

---

# Page: Utilities and Developer Tools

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

# Page: Geometry and Math Utilities

# Geometry and Math Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [LICENSE-3RD-PARTY](LICENSE-3RD-PARTY)
- [mani_skill/agents/__init__.py](mani_skill/agents/__init__.py)
- [mani_skill/agents/base_real_agent.py](mani_skill/agents/base_real_agent.py)
- [mani_skill/agents/controllers/__init__.py](mani_skill/agents/controllers/__init__.py)
- [mani_skill/agents/controllers/pd_base_vel.py](mani_skill/agents/controllers/pd_base_vel.py)
- [mani_skill/agents/controllers/pd_joint_vel.py](mani_skill/agents/controllers/pd_joint_vel.py)
- [mani_skill/agents/robots/allegro_hand/allegro_touch.py](mani_skill/agents/robots/allegro_hand/allegro_touch.py)
- [mani_skill/utils/building/articulations/partnet_mobility.py](mani_skill/utils/building/articulations/partnet_mobility.py)
- [mani_skill/utils/geometry/bounding_cylinder.py](mani_skill/utils/geometry/bounding_cylinder.py)
- [mani_skill/utils/geometry/rotation_conversions.py](mani_skill/utils/geometry/rotation_conversions.py)
- [mani_skill/utils/geometry/trimesh_utils.py](mani_skill/utils/geometry/trimesh_utils.py)
- [mani_skill/utils/sapien_utils.py](mani_skill/utils/sapien_utils.py)

</details>



ManiSkill provides a comprehensive suite of utilities for handling 3D geometry, spatial transformations, bounding shapes, and physics-engine-specific math. These utilities are designed to be unified across CPU and GPU backends, allowing for seamless transitions between single-scene and massively parallel simulations.

---

## Rotation Conversions and Spatial Math

ManiSkill utilizes `mani_skill/utils/geometry/rotation_conversions.py` to provide batched rotation transformations `[mani_skill/utils/geometry/rotation_conversions.py:1-41]`. These functions are critical for converting between different representations such as Quaternions (real part first), Euler angles, and Rotation Matrices.

### Key Rotation Functions
*   **`matrix_to_quaternion`**: Converts $3 \times 3$ rotation matrices to quaternions with real part first, handling batch dimensions `[mani_skill/utils/geometry/rotation_conversions.py:105-164]`.
*   **`quaternion_to_matrix`**: Converts quaternions back to $3 \times 3$ rotation matrices `[mani_skill/utils/geometry/rotation_conversions.py:44-73]`.
*   **`_axis_angle_rotation`**: Computes rotation matrices for single-axis rotations about "X", "Y", or "Z" `[mani_skill/utils/geometry/rotation_conversions.py:167-195]`.

Sources: `[mani_skill/utils/geometry/rotation_conversions.py:1-197]()`

---

## Trimesh Utilities

The `trimesh_utils` module (`mani_skill/utils/geometry/trimesh_utils.py`) provides functions for extracting geometry from simulation collision and visual components and converting them into `trimesh.Trimesh` objects for processing or visualization.

### Mesh Extraction Functions
*   **`get_component_meshes`**: Extracts collision geometry (Box, Capsule, Cylinder, Sphere, Convex, TriangleMesh) from a `physx.PhysxRigidBaseComponent` `[mani_skill/utils/geometry/trimesh_utils.py:10-43]`.
*   **`get_render_shape_meshes`**: Extracts visual geometry from SAPIEN render shapes `[mani_skill/utils/geometry/trimesh_utils.py:53-81]`.
*   **`merge_meshes`**: Combines a list of `trimesh.Trimesh` objects into a single mesh `[mani_skill/utils/geometry/trimesh_utils.py:93-104]`.
*   **`get_component_mesh`**: Merges component collision meshes and optionally transforms them to the world frame `[mani_skill/utils/geometry/trimesh_utils.py:106-113]`.

Sources: `[mani_skill/utils/geometry/trimesh_utils.py:1-120]()`

---

## Bounding Cylinder and Geometric Primitives

The `bounding_cylinder.py` module computes smallest enclosing circles and axis-aligned bounding cylinders (AABC) for 3D point clouds, which are useful for spatial reasoning and asset bounding.

### Key Functions in Bounding Cylinder
*   **`aabc`**: Computes the axis-aligned bounding cylinder for an $N \times 3$ NumPy array of points, returning `(center_x, center_y, radius, min_z, max_z)` `[mani_skill/utils/geometry/bounding_cylinder.py:148-162]`.
*   **`_compute_smallest_circle`**: Computes the smallest enclosing 2D circle using randomized incremental construction `[mani_skill/utils/geometry/bounding_cylinder.py:14-24]`.

Sources: `[mani_skill/utils/geometry/bounding_cylinder.py:1-161]()`

---

## SAPIEN and Physics Utilities

ManiSkill provides `mani_skill/utils/sapien_utils.py` to simplify operations within SAPIEN environments, such as component lookup, URDF configuration parsing, and actor state querying.

### Entity and Link Lookup
*   **`get_obj_by_name`**: Queries an object list by name, raising an error if non-unique when `is_unique=True` `[mani_skill/utils/sapien_utils.py:29-54]`.
*   **`get_objs_by_names`**: Retrieves a list of objects corresponding to a list of names, preserving order `[mani_skill/utils/sapien_utils.py:57-75]`.
*   **`get_obj_by_type`**: Queries objects matching a target type `[mani_skill/utils/sapien_utils.py:78-89]`.

### URDF Configuration and Actor State
*   **`parse_urdf_config`**: Parses physical properties and materials for SAPIEN URDF loaders `[mani_skill/utils/sapien_utils.py:114-143]`.
*   **`apply_urdf_config`**: Applies materials, patch radii, and densities to a loader `[mani_skill/utils/sapien_utils.py:146-169]`.
*   **`get_actor_state`**: Retrieves position, orientation quaternion, linear velocity, and angular velocity of an actor `[mani_skill/utils/sapien_utils.py:174-183]`.

### Diagram: Natural Language Space to Code Entity Space (Physics & Geometry Utilities)

Diagram mapping high-level geometry/math concepts to concrete python modules and functions.

"GeometryUtilitiesCodeMapping"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Rot["Rotation Conversions"]
        NL_Mesh["Trimesh Extraction"]
        NL_Bound["Bounding Cylinder"]
        NL_Sapien["Actor & URDF Helpers"]
    end

    subgraph "CodeEntitySpace"
        CE_Rot["rotation_conversions.py: matrix_to_quaternion"]
        CE_Mesh["trimesh_utils.py: get_component_meshes"]
        CE_Bound["bounding_cylinder.py: aabc"]
        CE_Sapien["sapien_utils.py: get_actor_state"]
    end

    NL_Rot --> CE_Rot
    NL_Mesh --> CE_Mesh
    NL_Bound --> CE_Bound
    NL_Sapien --> CE_Sapien
```
Sources: `[mani_skill/utils/geometry/rotation_conversions.py:105-164]()`, `[mani_skill/utils/geometry/trimesh_utils.py:10-43]()`, `[mani_skill/utils/geometry/bounding_cylinder.py:148-162]`, `[mani_skill/utils/sapien_utils.py:174-183]()`

---

## Merging and Heterogeneous Utilities

A core capability in ManiSkill is merging multiple discrete objects or links into batched structures.

### Diagram: Struct Merging Architecture

Diagram mapping the merging flow across simulation entities.

"MergingArchitectureMapping"
```mermaid
graph LR
    subgraph "EntitiesToMerge"
        Ent1["sapien.Entity 1"]
        Ent2["sapien.Entity 2"]
    end

    subgraph "MergingUtility"
        MergeFn["Actor.merge()"]
    end

    subgraph "BatchedStruct"
        BatchedActor["Actor Struct (Batch Dim)"]
    end

    Ent1 & Ent2 --> MergeFn
    MergeFn --> BatchedActor
```
Sources: `[mani_skill/utils/sapien_utils.py:29-75]()`, `[mani_skill/utils/geometry/trimesh_utils.py:93-104]()`

---

# Page: Visualization and Demo Scripts

# Visualization and Demo Scripts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/source/_static/videos/PegInsertionSide-v1_reset_distribution.mp4](docs/source/_static/videos/PegInsertionSide-v1_reset_distribution.mp4)
- [docs/source/_static/videos/mani_skill_gpu_sim-OpenCabinetDrawer-v1-num_envs=16-obs_mode=state-render_mode=sensors.mp4](docs/source/_static/videos/mani_skill_gpu_sim-OpenCabinetDrawer-v1-num_envs=16-obs_mode=state-render_mode=sensors.mp4)
- [docs/source/_static/videos/mani_skill_gpu_sim-OpenCabinetDrawer-v1-num_envs=64-obs_mode=state-render_mode=sensors.mp4](docs/source/_static/videos/mani_skill_gpu_sim-OpenCabinetDrawer-v1-num_envs=64-obs_mode=state-render_mode=sensors.mp4)
- [docs/source/tasks/dextrous/index.md](docs/source/tasks/dextrous/index.md)
- [docs/source/user_guide/demos/gallery.md](docs/source/user_guide/demos/gallery.md)
- [docs/source/user_guide/demos/images/rgbd_vis.png](docs/source/user_guide/demos/images/rgbd_vis.png)
- [docs/source/user_guide/demos/images/seg_vis.png](docs/source/user_guide/demos/images/seg_vis.png)
- [docs/source/user_guide/demos/index.md](docs/source/user_guide/demos/index.md)
- [docs/source/user_guide/demos/scripts.md](docs/source/user_guide/demos/scripts.md)
- [docs/source/user_guide/learning_from_demos/index.md](docs/source/user_guide/learning_from_demos/index.md)
- [docs/source/user_guide/tutorials/custom_robots.md](docs/source/user_guide/tutorials/custom_robots.md)
- [docs/source/user_guide/tutorials/domain_randomization.md](docs/source/user_guide/tutorials/domain_randomization.md)
- [docs/source/user_guide/tutorials/sim2real/sim2realenv.md](docs/source/user_guide/tutorials/sim2real/sim2realenv.md)
- [examples/tutorials/README.md](examples/tutorials/README.md)
- [mani_skill/assets/robots/fetch/fetch_torso_up.urdf](mani_skill/assets/robots/fetch/fetch_torso_up.urdf)
- [mani_skill/examples/demo_manual_control.py](mani_skill/examples/demo_manual_control.py)
- [mani_skill/examples/demo_manual_control_continuous.py](mani_skill/examples/demo_manual_control_continuous.py)
- [mani_skill/examples/demo_reset_distribution.py](mani_skill/examples/demo_reset_distribution.py)
- [mani_skill/examples/demo_robot.py](mani_skill/examples/demo_robot.py)
- [mani_skill/examples/demo_vis_pcd.py](mani_skill/examples/demo_vis_pcd.py)
- [mani_skill/examples/demo_vis_segmentation.py](mani_skill/examples/demo_vis_segmentation.py)
- [mani_skill/utils/visualization/UbuntuSansMono-Regular.ttf](mani_skill/utils/visualization/UbuntuSansMono-Regular.ttf)
- [mani_skill/utils/visualization/__init__.py](mani_skill/utils/visualization/__init__.py)
- [mani_skill/utils/visualization/misc.py](mani_skill/utils/visualization/misc.py)
- [mani_skill/utils/visualization/renderer.py](mani_skill/utils/visualization/renderer.py)

</details>



ManiSkill provides a suite of demonstration scripts and visualization utilities designed to help developers inspect robot configurations, debug task environments, and visualize sensory data (RGB, Depth, Segmentation, and Point Clouds). These scripts leverage the underlying `SAPIEN` renderer and ManiSkill's batched environment architecture to provide real-time and recorded visual feedback.

Sources: [mani_skill/examples/demo_robot.py](), [mani_skill/examples/demo_manual_control.py](), [mani_skill/utils/visualization/renderer.py]()

---

## Core Demo Scripts

ManiSkill includes several entry-point scripts in `mani_skill/examples/` for common developer workflows, environment inspection, and interactive testing.

### Robot Inspection (`demo_robot.py`)
The `demo_robot.py` script is the primary tool for visualizing robot embodiments, testing keyframes, and verifying controller configurations. It instantiates an `Empty-v1` environment and places the specified robot at the origin [mani_skill/examples/demo_robot.py:27-41]().

*   **Keyframe Visualization:** Lists and applies predefined snapshots of robot state (`qpos`, `qvel`, `pose`) defined in the robot's `BaseAgent` class [mani_skill/examples/demo_robot.py:45-65]().
*   **Action Testing:** Supports testing various action types: `random_actions`, `none_actions` (gravity only), `zero_actions`, and `keyframe_actions` (applying actions to reach a keyframe) [mani_skill/examples/demo_robot.py:73-86]().
*   **GPU Synchronization:** If GPU simulation is enabled, it explicitly triggers `_gpu_apply_all()` and `gpu_update_articulation_kinematics()` to ensure the visualizer reflects the physics state [mani_skill/examples/demo_robot.py:66-69]().

Sources: [mani_skill/examples/demo_robot.py:1-89]()

### Manual Control (`demo_manual_control.py`)
This script allows users to teleoperate robots using a keyboard interface combined with matplotlib/OpenCV window backends. It maps keys to end-effector (EE) delta poses or joint positions.

*   **Base/Body Control:** `w/s/a/d` for base movement, `z/x` for torso lift, `v/b/n/m` for head movement [mani_skill/examples/demo_manual_control.py:135-155]().
*   **End-Effector Control:** `i/k/j/l/u/o` for XYZ translation, `1-6` for axis-angle rotations [mani_skill/examples/demo_manual_control.py:160-185]().
*   **Gripper Control:** `f` to open, `g` to close [mani_skill/examples/demo_manual_control.py:188-192]().

Sources: [mani_skill/examples/demo_manual_control.py:1-236]()

### Segmentation and Point Cloud Visualization
*   **`demo_vis_segmentation.py`**: Visualizes semantic segmentation masks. It maps actor/link IDs to a color palette and displays the RGB image alongside the segmentation mask [mani_skill/examples/demo_vis_segmentation.py:121-141](). It provides a mapping of `segmentation_id` to `Actor`/`Link` names [mani_skill/examples/demo_vis_segmentation.py:110-116]().
*   **`demo_vis_pcd.py`**: Visualizes 3D point cloud observations using the `trimesh` library. It extracts `xyzw` and `rgb` data from the observation, converts it to a `trimesh.points.PointCloud`, and renders it using a camera transform derived from the environment's `sensor_param` [mani_skill/examples/demo_vis_pcd.py:41-55]().

Sources: [mani_skill/examples/demo_vis_segmentation.py:1-144](), [mani_skill/examples/demo_vis_pcd.py:1-61]()

### Distribution Debugging (`demo_reset_distribution.py`)
Resets the environment multiple times and captures the initial state of each episode, saving the result as a video to visualize the range of initial conditions and domain randomizations [mani_skill/examples/demo_reset_distribution.py:56-61]().

Sources: [mani_skill/examples/demo_reset_distribution.py:1-65]()

---

## Visualization Utilities

ManiSkill provides a dedicated `visualization` module to handle image processing, window event handling, and video generation.

### ImageRenderer
The `ImageRenderer` class [mani_skill/utils/visualization/renderer.py:6-14]() provides a lightweight wrapper around `matplotlib` for displaying simulation frames interactively.

| Function / Method | Description |
| :--- | :--- |
| `__call__(buffer)` | Displays the provided image buffer. Initializes the figure and connects key handlers on the first call [mani_skill/utils/visualization/renderer.py:30-36](). |
| `key_press_handler(event)` | Captures key events and stores them in `pressed_keys`, handling exit triggers on `q` or `escape` [mani_skill/utils/visualization/renderer.py:20-25](). |
| `wait_for_button_press` | If enabled, pauses execution until a user interaction occurs [mani_skill/utils/visualization/renderer.py:39-40](). |

Sources: [mani_skill/utils/visualization/renderer.py:1-51]()

---

## System Architecture: Visualization Flow

The following diagram illustrates how simulation data flows from the environment through demo scripts to the final visualization.

Diagram: Data Flow from Physics to Visuals
```mermaid
graph TD
    subgraph "Simulation Space"
        Env["BaseEnv"]
        Scene["ManiSkillScene"]
        Agent["BaseAgent"]
    end

    subgraph "Demo Layer"
        DR["demo_robot.py"]
        DMC["demo_manual_control.py"]
        DVS["demo_vis_segmentation.py"]
    end

    subgraph "Visualization Utility Space"
        IR["ImageRenderer"]
        TI["tile_images"]
        ITV["images_to_video"]
    end

    Env -->|"render()"| Frame["ImageBuffer"]
    Env -->|"obs['sensor_data']"| Seg["SegmentationData"]
    
    DR -->|"set_qpos()"| Agent
    DMC -->|"env.step()"| Env
    
    Frame --> TI
    Seg --> DVS
    DVS --> TI
    TI --> IR
    TI --> ITV
```
Sources: [mani_skill/examples/demo_robot.py](), [mani_skill/examples/demo_manual_control.py](), [mani_skill/utils/visualization/renderer.py](), [mani_skill/utils/visualization/misc.py]()

---

## Natural Language to Code Entity Mapping

To bridge the conceptual user workflows with ManiSkill's underlying codebase, the following diagram maps natural language operations (like robot inspection and manual control) directly to their implementing classes and methods.

Diagram: Natural Language to Code Entity Space for Demos
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NL1["InspectRobotKeyframes"]
        NL2["TeleoperateRobotWithKeyboard"]
        NL3["RenderSemanticSegmentation"]
        NL4["ResetDistributionVideo"]
    end

    subgraph "CodeEntitySpace"
        CE1["demo_robot.py:main()"]
        CE2["demo_manual_control.py:main()"]
        CE3["demo_vis_segmentation.py:main()"]
        CE4["demo_reset_distribution.py:main()"]
        CE5["ImageRenderer"]
        CE6["RecordEpisode"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
    NL4 --> CE4
    
    CE1 --> CE5
    CE2 --> CE5
    CE3 --> CE5
    CE4 --> CE6
```
Sources: [mani_skill/examples/demo_robot.py](), [mani_skill/examples/demo_manual_control.py](), [mani_skill/examples/demo_vis_segmentation.py](), [mani_skill/examples/demo_reset_distribution.py](), [mani_skill/utils/visualization/renderer.py]()

---

## Domain Randomization Visualization

Visualization is critical for verifying domain randomization (DR). ManiSkill supports randomizing camera poses and intrinsics either during reconfiguration or during episode resets [docs/source/user_guide/tutorials/domain_randomization.md:5-103]().

*   **Reconfiguration DR:** Implemented by supplying batched tensors to `CameraConfig` parameters within `_default_sensor_configs` [docs/source/user_guide/tutorials/domain_randomization.md:9-30]().
*   **Reset DR:** Achieved by mounting cameras to movable actor links (`cam_mount`) and updating their poses dynamically within `_initialize_episode()` [docs/source/user_guide/tutorials/domain_randomization.md:56-103]().

Diagram: Domain Randomization Code to Visual Space
```mermaid
graph LR
    subgraph "CodeEntitySpace"
        CC["CameraConfig"]
        CM["cam_mount"]
        IE["_initialize_episode"]
        DSC["_default_sensor_configs"]
    end

    subgraph "VisualSpace"
        BatchV["BatchedSensorViews"]
        RandP["RandomizedPerspective"]
    end

    DSC --> CC
    CC --> CM
    IE --> CM
    CM --> RandP
    CC --> BatchV
```
Sources: [docs/source/user_guide/tutorials/domain_randomization.md:1-126]()

---

# Page: Testing Infrastructure

# Testing Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docker/Dockerfile](docker/Dockerfile)
- [docs/source/_static/version_switcher.json](docs/source/_static/version_switcher.json)
- [docs/source/conf.py](docs/source/conf.py)
- [examples/baselines/tdmpc2/environment.yaml](examples/baselines/tdmpc2/environment.yaml)
- [mani_skill/__init__.py](mani_skill/__init__.py)
- [mani_skill/agents/robots/panda/panda.py](mani_skill/agents/robots/panda/panda.py)
- [mani_skill/agents/robots/panda/panda_stick.py](mani_skill/agents/robots/panda/panda_stick.py)
- [mani_skill/agents/robots/xarm6/xarm6_nogripper.py](mani_skill/agents/robots/xarm6/xarm6_nogripper.py)
- [mani_skill/agents/robots/xarm6/xarm6_robotiq.py](mani_skill/agents/robots/xarm6/xarm6_robotiq.py)
- [mani_skill/trajectory/replay_trajectory.py](mani_skill/trajectory/replay_trajectory.py)
- [mani_skill/trajectory/utils/__init__.py](mani_skill/trajectory/utils/__init__.py)
- [mani_skill/trajectory/utils/actions/__init__.py](mani_skill/trajectory/utils/actions/__init__.py)
- [mani_skill/trajectory/utils/actions/conversion.py](mani_skill/trajectory/utils/actions/conversion.py)
- [mani_skill/utils/gym_utils.py](mani_skill/utils/gym_utils.py)
- [mani_skill/utils/registration.py](mani_skill/utils/registration.py)
- [mani_skill/vector/wrappers/gymnasium.py](mani_skill/vector/wrappers/gymnasium.py)
- [setup.py](setup.py)
- [tests/structs/test_actor.py](tests/structs/test_actor.py)
- [tests/structs/test_link.py](tests/structs/test_link.py)
- [tests/test_envs.py](tests/test_envs.py)
- [tests/test_gpu_envs.py](tests/test_gpu_envs.py)
- [tests/test_replay_trajectory.py](tests/test_replay_trajectory.py)
- [tests/test_venv.py](tests/test_venv.py)
- [tests/test_wrapper_attribute_access.py](tests/test_wrapper_attribute_access.py)

</details>



The ManiSkill testing infrastructure provides a comprehensive suite of automated tests designed to ensure the correctness of environment logic, physical simulation consistency across backends (CPU vs. GPU), vectorization wrappers, and robot control systems [setup.py:104-116](). The test suite is built on `pytest` and utilizes `pytest-xdist` and `pytest-forked` for parallel execution and process isolation [setup.py:114-116]().

## Core Test Components

The infrastructure is divided into several specialized test files targeting different layers of the ManiSkill stack, ranging from low-level SAPIEN actor/link memory structs to high-level vector environments and trajectory replaying [tests/test_gpu_envs.py:29-42]().

### 1. Environment and Vectorization Tests
These tests verify that environments can be instantiated, stepped, and reset without errors, and that vectorized versions behave consistently with single instances.

*   **`test_envs.py`**: Validates basic functionality (reset, step, observation/action space) for all registered environments using the CPU backend.
*   **`test_gpu_envs.py`**: Specifically tests environments using the `physx_gpu` backend, ensuring GPU-parallelized simulation, observation tensor layouts on CUDA devices, and rendering function correctly [tests/test_gpu_envs.py:29-50]().
*   **`test_venv.py`**: Tests the `ManiSkillVectorEnv` wrapper [mani_skill/vector/wrappers/gymnasium.py:18-34](). It verifies auto-reset logic, metric recording, and state synchronization across parallel scenes [mani_skill/vector/wrappers/gymnasium.py:36-90]().

### 2. Robot and Control Tests
These tests ensure that the robot agents and their associated controllers (PD, EE, IK) perform as expected [setup.py:104-116]().

*   **`test_ik_controller.py`**: Validates the Inverse Kinematics solvers across different robot descriptions like `panda` [mani_skill/agents/robots/panda/panda.py:17-51]() and `xarm6_robotiq` [mani_skill/agents/robots/xarm6/xarm6_robotiq.py:19-22]().
*   **`test_wrapper_attribute_access.py`**: Ensures that Gymnasium wrappers correctly forward attribute access to the underlying `BaseEnv`, which is critical for accessing custom ManiSkill properties like `scene` or `agent` [mani_skill/vector/wrappers/gymnasium.py:91-101]().

### 3. Data and Trajectory Tests
*   **`test_replay_trajectory.py`**: Tests the `replay_trajectory.py` execution script [mani_skill/trajectory/replay_trajectory.py:1-8](). It verifies that trajectories saved in HDF5 format can be replayed using actions or states, and that the environment state matches the original recording [mani_skill/trajectory/replay_trajectory.py:34-88]().

### 4. Structs and Wrapper Tests
*   **`test_link.py` & `test_actor.py`**: Low-level tests for the batched SAPIEN wrappers. They verify that operations on `Link` and `Actor` objects (e.g., getting/setting poses, applying forces) work correctly in both single-scene and multi-scene (GPU) configurations [tests/test_gpu_envs.py:31-41]().

Sources: [setup.py:104-116](), [tests/test_gpu_envs.py:29-50](), [mani_skill/vector/wrappers/gymnasium.py:18-101](), [mani_skill/trajectory/replay_trajectory.py:1-8]()

## System Architecture Diagrams

### Trajectory Replay Test Flow
This diagram illustrates how a test script (`test_replay_trajectory.py`) interacts with core simulation modules to validate recording and action execution consistency.

Title: "Trajectory Replay Test Flow"
```mermaid
graph TD
    subgraph "Test Space [test_replay_trajectory.py]"
        T_START["test_replay_actions"] --> T_LOAD["load_hdf5_data"]
        T_LOAD --> T_MAKE["gym.make(env_id)"]
    end

    subgraph "Logic Space [mani_skill.trajectory]"
        T_MAKE --> REPLAY["replay_trajectory.py"]
        REPLAY --> CONV["action_conversion.py"]
        CONV --> ENV_STEP["env.step(action)"]
    end

    subgraph "Entity Space [mani_skill.envs]"
        ENV_STEP --> BASE_ENV["BaseEnv"]
        BASE_ENV --> SCENE["ManiSkillScene"]
        SCENE --> PHYSX["PhysX Backend (CPU/GPU)"]
    end

    PHYSX -->|State Update| BASE_ENV
    BASE_ENV -->|Observation| REPLAY
    REPLAY -->|Validate Success| T_START
```
Sources: [mani_skill/trajectory/replay_trajectory.py:35-88](), [mani_skill/vector/wrappers/gymnasium.py:130-146]()

### GPU Environment Testing Architecture
This diagram bridges testing assertions with the underlying `ManiSkillVectorEnv` and `BaseEnv` execution loops on CUDA devices.

Title: "GPU Environment Testing Architecture"
```mermaid
graph LR
    subgraph "Testing Layer"
        GPU_TEST["test_gpu_envs.py"] --> TEST_OBS["test_envs_obs_modes"]
        GPU_TEST --> TEST_CTRL["test_env_control_modes"]
    end

    subgraph "Vectorization Layer [mani_skill.vector.wrappers.gymnasium]"
        TEST_OBS --> VEC_ENV["ManiSkillVectorEnv"]
        TEST_CTRL --> VEC_ENV
        VEC_ENV --> VEC_RESET["reset() / step()"]
    end

    subgraph "Simulation Core [mani_skill.envs.sapien_env]"
        VEC_RESET --> BASE_ENV["BaseEnv"]
        BASE_ENV --> DEVICE_CHECK["assert x.device == cuda:0"]
    end
```
Sources: [tests/test_gpu_envs.py:44-74](), [mani_skill/vector/wrappers/gymnasium.py:18-54]()

## Implementation Details

### Parallel Testing
ManiSkill uses `pytest-xdist` to run tests in parallel. This is particularly important for `test_envs.py`, which iterates through dozens of task environments [setup.py:114-116](). The configuration in `setup.py` includes these as development dependencies [setup.py:104-116]().

### Trajectory Replay Logic
The replay testing infrastructure [mani_skill/trajectory/replay_trajectory.py]() supports two primary modes:
1.  **State Replay**: Uses `use_env_states=True` to set the environment to the exact saved state at every step [mani_skill/trajectory/replay_trajectory.py:62-64]().
2.  **Action Replay**: Feeds saved actions back into the environment [mani_skill/trajectory/replay_trajectory.py:130-146]().

### Test Summary Table

| Test File | Target Code Entity | Purpose |
| :--- | :--- | :--- |
| `test_venv.py` | `ManiSkillVectorEnv` | Verifies GPU parallel resets and info dict merging [mani_skill/vector/wrappers/gymnasium.py:18-50](). |
| `test_gpu_envs.py` | `BaseEnv` | Validates CUDA tensors, observation shapes, and control modes [tests/test_gpu_envs.py:44-139](). |
| `test_replay_trajectory.py` | `RecordEpisode` / `replay_trajectory.py` | Ensures recorded HDF5 data is valid for replaying and training [mani_skill/trajectory/replay_trajectory.py:35-88](). |
| `test_wrapper_attribute_access.py` | `BaseEnv` attributes | Confirms wrappers correctly proxy attribute lookups [tests/test_wrapper_attribute_access.py:1-30](). |

Sources: [setup.py:104-116](), [mani_skill/vector/wrappers/gymnasium.py:18-50](), [tests/test_gpu_envs.py:44-139](), [mani_skill/trajectory/replay_trajectory.py:35-88](), [tests/test_wrapper_attribute_access.py:1-30]()

---

# Page: Glossary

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