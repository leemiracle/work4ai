# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_playground/__init__.py](mujoco_playground/__init__.py)
- [mujoco_playground/docs/index.rst](mujoco_playground/docs/index.rst)
- [mujoco_playground/docs/sim2real.rst](mujoco_playground/docs/sim2real.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)

</details>



MuJoCo Playground is a suite of robot environments, reinforcement learning tasks, and hardware workflows built on the REAF simulation framework (`reaf-sim`), leveraging PyTorch and MuJoCo Warp for high-throughput, GPU-accelerated simulation and reinforcement learning [README.md:1-9](). The codebase supports end-to-end robotic applications ranging from large-batch training to real-hardware deployment, while preserving a frozen legacy JAX/MJX snapshot under `rss2025/` for historical continuity [README.md:11-53]().

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        NP["MuJoCo Playground Suite"]
        SIM["reaf-sim Simulation Framework"]
        TRAIN["RSL-RL Training Stack"]
        DEPLOY["Real-Hardware Deployment & Teleop"]
        LEGACY["Legacy JAX/MJX Snapshot"]
    end

    subgraph CodeSpace["Code Entity Space"]
        subgraph ReafPkg["Simulation Core"]
            RFS["third_party/reaf_sim"]
            SRC["mujoco_playground/_src/"]
        end
        subgraph RlPkg["RL Training"]
            RSL["mujoco_playground/rl/rsl_rl"]
        end
        subgraph TaskPkg["Tasks & Robots"]
            TSK["mujoco_playground/tasks"]
            ROB["mujoco_playground/robots"]
        end
        subgraph LegacyPkg["Legacy Snapshot"]
            RSS["rss2025/"]
        end
    end

    NP --> SIM
    NP --> TRAIN
    NP --> DEPLOY
    NP --> LEGACY

    SIM --> RFS
    SIM --> SRC
    TRAIN --> RSL
    DEPLOY --> TSK
    DEPLOY --> ROB
    LEGACY --> RSS

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 1: Conceptual bridge connecting high-level architectural components of MuJoCo Playground to their underlying code structures.*

**Sources:** [README.md:1-53]()

## Core Architecture and Workflows

The current iteration of MuJoCo Playground transitions away from the legacy JAX/MJX stack to a high-performance PyTorch and MuJoCo Warp implementation powered by `reaf-sim` [README.md:1-9](). Key subsystems include:

- **Simulation & Environment Suite**: Built on `reaf-sim` and MuJoCo Warp, offering batched parallel execution for control, manipulation, and whole-body tracking tasks [README.md:1-13]().
- **Reinforcement Learning**: Employs [RSL-RL](https://github.com/leggedrobotics/rsl_rl) for large-batch GPU training with state and vision observations [README.md:13]().
- **Sim-to-Real and Hardware Integration**: Provides unified task execution layers that run identically in simulation (`--mode=sim`) and on physical hardware (`--mode=real`), supported by episodic MCAP logging and Rerun visualization [README.md:14-16](), [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:48-95]().
- **Agentic & Teleoperation Workflows**: Features VLM-driven agent loops and leader-follower teleoperation for platforms like the SO-101 arm and I2RT YAM [README.md:14-17]().

```mermaid
graph LR
    subgraph "Public API & Entry Points"
        INIT["mujoco_playground/__init__.py"]
        ASSET["mujoco_playground/asset.py"]
        PATHS["mujoco_playground/paths.py"]
    end

    subgraph "Subsystems"
        ROBOTS["mujoco_playground/robots/"]
        TASKS["mujoco_playground/tasks/"]
        RL["mujoco_playground/rl/"]
        REAL["mujoco_playground/real/"]
    end

    INIT --> ASSET
    INIT --> PATHS
    INIT --> ROBOTS
    INIT --> TASKS
    INIT --> RL
    INIT --> REAL
```
*Figure 2: Package organization showing public entry points and core functional directories.*

**Sources:** [mujoco_playground/__init__.py:17-21](), [README.md:1-17]()

---

## 1.1. Installation and Setup

For step-by-step instructions on installing MuJoCo Playground with `uv` or `pip`, Python 3.12–3.13 requirements, optional dependency extras (`rl`, `real`, `identify`, `feetech`, `i2rt`, `so101`, `yam`), CUDA/CPU dependency groups, Makefile targets, and verifying your installation, see [Installation and Setup](#1.1).

**Sources:** [README.md:55-127](), [mujoco_playground/docs/index.rst:7-24]()

---

## 1.2. Package Structure

For detailed documentation on the repository layout—including `mujoco_playground/_src`, `robots`, `tasks`, `rl`, `real`, `docs`, the vendored `third_party/reaf_sim` framework, profiling utilities, and the frozen legacy `rss2025/` snapshot—as well as the public API surface exposed in `mujoco_playground/__init__.py`, `asset.py`, `paths.py`, and `wrapper.py`, see [Package Structure](#1.2).

**Sources:** [mujoco_playground/__init__.py:15-21](), [README.md:1-54]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [Makefile](Makefile)
- [README.md](README.md)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)
- [pyproject.toml](pyproject.toml)
- [third_party/reaf_sim/Makefile](third_party/reaf_sim/Makefile)
- [uv.lock](uv.lock)

</details>



This page details the installation and environment setup for MuJoCo Playground. It covers Python version requirements, package installation via `uv` and `pip`, optional feature extras (`rl`, `real`, `identify`, `feetech`, `i2rt`, `so101`, `yam`), hardware-specific dependency groups (`cu12`, `cpu`), development and build targets defined in Makefiles, and verification steps.

Sources: `[pyproject.toml:1-126]`, `[README.md:55-66]`, `[Makefile:1-59]`

---

## 1. Python Requirements and Core Dependencies

MuJoCo Playground targets **Python 3.12 through Python 3.13** `[pyproject.toml:5]`. The core package integrates PyTorch (`torch>=2.7.0,<2.14`), MuJoCo Warp (`mujoco_warp>=4.0.0`), `reaf` (`>=1.1.2`), `reaf-sim` (`>=1.0.1`), and NVIDIA Warp (`warp-lang>=1.18.0,<1.18.1`) `[pyproject.toml:19-28]`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        PythonReq["Python 3.12-3.13 Runtime"]
        CoreSim["Simulation Engine"]
        GPUBackend["GPU Acceleration"]
    end

    subgraph "Code Entity Space (`pyproject.toml`)"
        PyVersion["requires-python = '>=3.12,<3.14'<br/>[pyproject.toml:5]"]
        DepsList["dependencies = [<br/>  'reaf>=1.1.2',<br/>  'reaf-sim>=1.0.1',<br/>  'mujoco_warp>=4.0.0',<br/>  'torch>=2.7.0,<2.14',<br/>  'warp-lang>=1.18.0'<br/>]<br/>[pyproject.toml:19-28]"]
        WarpSource["[tool.uv.sources]<br/>warp-lang = { index = 'nvidia' }<br/>[pyproject.toml:158]"]
    end

    PythonReq --> PyVersion
    CoreSim --> DepsList
    GPUBackend --> WarpSource

    style PyVersion fill:#f9f9f9,stroke:#333,stroke-width:2px
    style DepsList fill:#f9f9f9,stroke:#333,stroke-width:2px
    style WarpSource fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: `[pyproject.toml:1-28]`, `[README.md:9]`

---

## 2. Installation with `uv` and `pip`

The recommended installation method utilizes `uv` for fast dependency resolution and virtual environment management. 

To create a virtual environment and perform a basic installation:

```bash
uv venv --python 3.13 && source .venv/bin/activate
uv pip install --default-index https://pypi.org/simple "playground>=1.0"
```

For editable source checkouts, the root `Makefile` provides synchronization targets `[Makefile:1-14]`.

Sources: `[README.md:55-62]`, `[Makefile:1-14]`

---

## 3. Optional Extras and Robot Driver Groups

MuJoCo Playground defines granular optional dependencies in `pyproject.toml` under `[project.optional-dependencies]` to support reinforcement learning, hardware logging, identification, and specific robot driver stacks `[pyproject.toml:30-82]`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        RLTraining["Reinforcement Learning<br/>(RSL-RL & Tensorboard)"]
        RealRobotics["Real Hardware & Logging<br/>(MCAP & Rerun)"]
        HardwareIdentify["Hardware Discovery<br/>(Serial Ports & Cameras)"]
        ServoBus["Servo Bus Drivers<br/>(Feetech & I2RT CAN)"]
        RobotAliases["Robot-Specific Bundles<br/>(SO-101 & YAM)"]
    end

    subgraph "Code Entity Space (`pyproject.toml`)"
        ExtraRL["rl = [<br/>  'rsl-rl-lib==5.4.2',<br/>  'tensorboard',<br/>  'tensordict'<br/>]<br/>[pyproject.toml:31-36]"]
        ExtraReal["real = [<br/>  'safari-sdk>=2.144.0',<br/>  'rerun-sdk'<br/>]<br/>[pyproject.toml:39-42]"]
        ExtraIdentify["identify = [<br/>  'playground[real]',<br/>  'pyserial',<br/>  'opencv-python-headless'<br/>]<br/>[pyproject.toml:45-49]"]
        ExtraDrivers["feetech = ['lerobot[feetech]']<br/>i2rt = ['i2rt', 'python-can==4.5.0']<br/>[pyproject.toml:55-68]"]
        ExtraAliases["so101 = ['playground[identify]', 'playground[feetech]']<br/>yam = ['playground[identify]', 'playground[i2rt]']<br/>[pyproject.toml:74-81]"]
    end

    RLTraining --> ExtraRL
    RealRobotics --> ExtraReal
    HardwareIdentify --> ExtraIdentify
    ServoBus --> ExtraDrivers
    RobotAliases --> ExtraAliases

    style ExtraRL fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ExtraReal fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ExtraIdentify fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ExtraDrivers fill:#f9f9f9,stroke:#333,stroke-width:2px
    style ExtraAliases fill:#f9f9f9,stroke:#333,stroke-width:2px
```

### Summary of Optional Extras

| Extra Key | Contents / Purpose | Source Citation |
|-----------|--------------------|-----------------|
| `rl` | `rsl-rl-lib==5.4.2`, `tensorboard`, `tensorboardX`, `tensordict` for PPO training | `[pyproject.toml:31-36]` |
| `real` | `safari-sdk` (MCAP logging) and `rerun-sdk` (visualization) | `[pyproject.toml:39-42]` |
| `identify` | `pyserial`, `opencv-python-headless` for port/camera scanning | `[pyproject.toml:45-49]` |
| `feetech` | `lerobot[feetech]` for Feetech servo bus arms (e.g., SO-101) | `[pyproject.toml:55-58]` |
| `i2rt` | `i2rt`, `python-can==4.5.0`, `gs-usb` for CAN-bus actuators (YAM) | `[pyproject.toml:62-68]` |
| `so101` | Alias bundling `identify` and `feetech` | `[pyproject.toml:74-77]` |
| `yam` | Alias bundling `identify` and `i2rt` | `[pyproject.toml:78-81]` |

Sources: `[pyproject.toml:30-82]`, `[mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:15-21]`

---

## 4. CUDA and CPU Dependency Groups

To handle hardware-specific PyTorch binaries and prevent version collisions, `pyproject.toml` defines explicit dependency groups under `[dependency-groups]` `[pyproject.toml:88-106]`:

- **`cu12`**: Configures PyTorch for CUDA 12 on Linux `[pyproject.toml:89-91]`.
- **`cpu`**: Configures PyTorch for CPU execution on Linux/macOS `[pyproject.toml:92-94]`.
- **`dev`**: Contains development utilities (`pytest`, `pytest-xdist`, `pyink`, `pyrefly`, `isort`, `pre-commit`, `pylint`, `sphinx`) `[pyproject.toml:95-106]`.

`[tool.uv]` enforces mutual exclusion between `cu12` and `cpu` groups `[pyproject.toml:116-118]`:
```toml
[tool.uv]
conflicts = [
  [{group = "cu12"}, {group = "cpu"}],
]
```

Sources: `[pyproject.toml:88-126]`

---

## 5. Makefile Targets and Build Operations

Both the root repository and the vendored `third_party/reaf_sim` include Makefiles to streamline environment synchronization, formatting, type checking, and test execution `[Makefile:1-59]`, `[third_party/reaf_sim/Makefile:1-49]`.

### Key Makefile Targets

| Target | Command / Action | Description | Source Citation |
|--------|------------------|-------------|-----------------|
| `sync` | `uv sync --extra rl --group dev ...` | Syncs default environment with RL and dev extras | `[Makefile:1-4]` |
| `sync-cu12` | Cleans nvidia site-packages, syncs CUDA 12 + RL + dev | Installs CUDA 12 PyTorch and Warp bindings | `[Makefile:5-10]` |
| `sync-cpu` | Syncs CPU group + RL + dev | Installs CPU-bound execution stack | `[Makefile:11-14]` |
| `format` | `pyink .` and `isort .` | Formats codebase according to style rules | `[Makefile:15-18]` |
| `typecheck` | `pyrefly check` with stub generation | Runs static analysis and type checking | `[Makefile:20-26]` |
| `test` | `pytest` across package trees | Runs test suites with headless OSmesa on Linux | `[Makefile:38-41]` |
| `check-imports` | Isolated sync check | Verifies optional dependencies are not imported at module scope | `[Makefile:45-48]` |
| `docs` / `serve-docs` | Sphinx build and HTTP server | Builds and serves documentation locally | `[Makefile:52-58]` |

Sources: `[Makefile:1-59]`, `[third_party/reaf_sim/Makefile:1-49]`

---

## 6. Verifying the Installation

To verify that the installation is fully functional, execute the following validation steps:

1. **Verify Core Import**:
   ```bash
   uv run python -c "import mujoco_playground; print('Core import successful')"
   ```

2. **Verify Optional Extras (e.g., RL)**:
   ```bash
   uv run --extra rl python -m mujoco_playground.rl.rsl_rl.train --help
   ```

3. **Run Test Suite**:
   ```bash
   make test
   ```
   *(On Linux, `MUJOCO_GL=osmesa` is automatically configured by the Makefile for headless rendering).*

Sources: `[README.md:92-127]`, `[Makefile:38-41]`

---

# Page: Package Structure

# Package Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/__init__.py](mujoco_playground/__init__.py)
- [mujoco_playground/_src/benchmark.py](mujoco_playground/_src/benchmark.py)
- [mujoco_playground/_src/rl/env_registry_test.py](mujoco_playground/_src/rl/env_registry_test.py)
- [mujoco_playground/_src/sim/asset_loader.py](mujoco_playground/_src/sim/asset_loader.py)
- [mujoco_playground/_src/sim/asset_test.py](mujoco_playground/_src/sim/asset_test.py)
- [mujoco_playground/_src/xpu.py](mujoco_playground/_src/xpu.py)
- [mujoco_playground/_src/xpu_test.py](mujoco_playground/_src/xpu_test.py)
- [mujoco_playground/docs/robots.rst](mujoco_playground/docs/robots.rst)
- [third_party/reaf_sim/README.md](third_party/reaf_sim/README.md)
- [third_party/reaf_sim/docs/index.rst](third_party/reaf_sim/docs/index.rst)

</details>



This page maps the repository structure of MuJoCo Playground, detailing the layout of `mujoco_playground`, `third_party/reaf_sim`, `profiling/`, and the legacy `rss2025/` snapshot, alongside its public API surface (`__init__.py`, `asset.py`, `paths.py`, `wrapper.py`).

Sources: [mujoco_playground/__init__.py:1-21]()

---

## Repository Map and Directory Organization

The repository is organized into core simulation libraries, robot definitions, task suites, reinforcement learning integration, real-hardware deployment utilities, and vendored simulation frameworks.

| Directory / Path | Purpose & Contents |
|------------------|--------------------|
| `mujoco_playground/` | Main package containing core framework modules, robot models, task implementations, and RL wrappers. |
| `mujoco_playground/_src/` | Core simulation infrastructure, asset loaders [mujoco_playground/_src/sim/asset_loader.py:1-15](), compute device resolvers [mujoco_playground/_src/xpu.py:15-16](), and benchmarking suites [mujoco_playground/_src/benchmark.py:15-16](). |
| `mujoco_playground/robots/` | Robot-specific simulation descriptions and hardware drivers (e.g., SO-101, I2RT YAM, Trossen WXAI, Unitree G1). |
| `mujoco_playground/tasks/` | Task suites covering manipulation, whole-body tracking, agentic tabletop, teleoperation, and system identification. |
| `mujoco_playground/rl/` | Reinforcement learning integration, environment registries, and training/play entry points for RSL-RL. |
| `mujoco_playground/real/` | Real-hardware execution pipelines, logging, and deployment utilities. |
| `mujoco_playground/docs/` | Sphinx documentation sources, user guides, and API documentation [third_party/reaf_sim/docs/index.rst:1-121](). |
| `third_party/reaf_sim/` | Vendored `reaf-sim` simulation framework providing PyTorch and MuJoCo Warp batched execution layers [third_party/reaf_sim/README.md:1-15](). |
| `profiling/` | Performance profiling, speed testing, and benchmark execution scripts. |
| `rss2025/` | Frozen legacy JAX/MJX snapshot preserving the original environment suite and Brax training stack. |

**Diagram: Repository Structure to Code Entities**

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
    CoreSrc["Core Implementation"]
    RobotsDir["Robot Definitions"]
    TasksDir["Task Suites"]
    RLModule["RL Integration"]
    RealModule["Real Hardware"]
    SimFramework["Simulation Framework"]
    LegacySnap["Legacy Snapshot"]
    end

    subgraph "CodeEntitySpace"
    SrcPath["mujoco_playground/_src/"]
    RobotsPath["mujoco_playground/robots/"]
    TasksPath["mujoco_playground/tasks/"]
    RLPath["mujoco_playground/rl/"]
    RealPath["mujoco_playground/real/"]
    ReafSimPath["third_party/reaf_sim/"]
    RssPath["rss2025/"]
    end

    CoreSrc --> SrcPath
    RobotsDir --> RobotsPath
    TasksDir --> TasksPath
    RLModule --> RLPath
    RealModule --> RealPath
    SimFramework --> ReafSimPath
    LegacySnap --> RssPath
```

Sources: [mujoco_playground/__init__.py:1-21](), [third_party/reaf_sim/README.md:1-15](), [third_party/reaf_sim/docs/index.rst:1-121]()

---

## Public API Surface

The public API surface of MuJoCo Playground exposes root modules, asset management, path resolution, and environment wrappers.

| Module / Component | File Path | Role |
|--------------------|-----------|------|
| Root Package | `mujoco_playground/__init__.py` | Exposes top-level namespaces: `asset`, `robots`, `tasks`, `wrapper`, and `paths` [mujoco_playground/__init__.py:17-21](). |
| Asset Registry | `mujoco_playground/_src/sim/asset.py` | URI-based asset loading (`local:`, `runfile:`, `github:`) returning MuJoCo `MjSpec` objects [mujoco_playground/_src/sim/asset_test.py:40-158](). |
| Path Utilities | `mujoco_playground/_src/paths.py` | Project root, cache directory (`local_dir()`), and runfile path resolution [mujoco_playground/_src/sim/asset_loader.py:135-143](). |
| Environment Wrappers | `mujoco_playground/_src/wrapper.py` | Environment wrapping stack for device layers, rewards, and numpy/PyTorch conversions. |

**Diagram: Public API Entity Mapping**

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
    RootAPI["Root Package Exports"]
    AssetMgr["Asset Loader & Registry"]
    PathRes["Path Resolution"]
    EnvWrap["Environment Wrappers"]
    end

    subgraph "CodeEntitySpace"
    InitPy["mujoco_playground/__init__.py"]
    AssetPy["mujoco_playground/_src/sim/asset.py"]
    PathsPy["mujoco_playground/_src/paths.py"]
    WrapperPy["mujoco_playground/_src/wrapper.py"]
    end

    RootAPI --> InitPy
    AssetMgr --> AssetPy
    PathRes --> PathsPy
    EnvWrap --> WrapperPy
```

Sources: [mujoco_playground/__init__.py:17-21](), [mujoco_playground/_src/sim/asset_loader.py:135-143](), [mujoco_playground/_src/sim/asset_test.py:40-158]()

---

# Page: REAF Simulation Framework (reaf-sim)

# REAF Simulation Framework (reaf-sim)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/robots.rst](mujoco_playground/docs/robots.rst)
- [third_party/reaf_sim/README.md](third_party/reaf_sim/README.md)
- [third_party/reaf_sim/docs/changelog.rst](third_party/reaf_sim/docs/changelog.rst)
- [third_party/reaf_sim/docs/index.rst](third_party/reaf_sim/docs/index.rst)
- [third_party/reaf_sim/pyproject.toml](third_party/reaf_sim/pyproject.toml)
- [third_party/reaf_sim/uv.lock](third_party/reaf_sim/uv.lock)

</details>



The Robotics Environment Authoring Framework simulation modules (`reaf-sim`), vendored under `third_party/reaf_sim`, provide the PyTorch and MuJoCo-Warp-based simulation environment framework used across MuJoCo Playground [third_party/reaf_sim/README.md:1-8](). 

`reaf-sim` is designed explicitly for sim-to-real robotics workflows by decoupling hardware and sensor I/O from task logic [third_party/reaf_sim/README.md:10](). The hardware abstraction layer (`DeviceLayer`) wraps simulation in an interface consistent with physical hardware, while the task layer (`TaskLayer`) handles Markov Decision Process (MDP) processing of actions, observations, terminations, and rewards without privileged access to the internal simulation state [third_party/reaf_sim/README.md:10](). Parallelized execution is driven across multiple worlds (`nworld`) on specified hardware devices (`xpu_device`) using MuJoCo Warp and PyTorch bindings [third_party/reaf_sim/README.md:8]().

```mermaid
graph TB
    subgraph "REAF Simulation Architecture"
        ENV["Environment Config<br/>third_party/reaf_sim/reaf/simulation/torch/flat_scene/environment.py"]
        SIM["Simulator Core<br/>third_party/reaf_sim/reaf/simulation/torch/simulator.py"]
        DL["DeviceLayer<br/>third_party/reaf_sim/reaf/simulation/torch/device_layer.py"]
        TL["TaskLayer<br/>third_party/reaf_sim/reaf/simulation/torch/task_layer.py"]
    end
    ENV -->|"builds"| SIM
    SIM -->|"coordinates"| DL
    DL -->|"supplies measurements"| TL
```

**Sources:** [third_party/reaf_sim/README.md:1-11](), [third_party/reaf_sim/docs/index.rst:1-11]()

---

## Environment and Task Layer Core

The environment and task layer manages the core execution loop, producing standard `dm_env` TimeSteps by combining environment resets (`EnvironmentReset`, `AutoResetMode`), task definitions (`TaskLayer`), feature producers (`FeatureProducer`), observation space adapters (`ObservationSpaceAdapter`), and metric providers (`MetricProvider`) [third_party/reaf_sim/docs/changelog.rst:16-19](). 

The execution pipeline handles stepping physics substeps, updating device measurements, evaluating reward and termination functions, and managing partial or full resets across batched environments.

For complete details on the step/reset execution pipeline and core classes, see [Environment and Task Layer Core](#2.1).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:16-35]()

---

## Device Layer

The device layer provides a hardware-abstraction framework that standardizes how sensors and actuators interact with the simulation [third_party/reaf_sim/README.md:10](). It coordinates collections of sensors and actuators through the `Device` base class and `DeviceLayer` coordinator, processing substep measurements and managing sensor history buffers [third_party/reaf_sim/docs/changelog.rst:44-62]().

```mermaid
graph LR
    subgraph "Device Layer Coordination"
        DL_COORD["DeviceLayer<br/>third_party/reaf_sim/reaf/simulation/torch/device_layer.py"]
        DEV["Device Base Class<br/>third_party/reaf_sim/reaf/simulation/torch/device.py"]
        PROC["SubstepMeasurementsProcessor<br/>third_party/reaf_sim/reaf/simulation/torch/substep_measurements.py"]
    end
    DL_COORD -->|"manages"| DEV
    DEV -->|"feeds"| PROC
```

For details on specific sensor and actuator implementations, see [Device Layer](#2.2).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:44-62](), [third_party/reaf_sim/README.md:10]()

### Actuators and Torch/MuJoCo Bindings

Actuator devices (`ActuatorDevice`) automatically infer transmission types from compiled `MjModel` specifications and support MIMO actuators and `<dcmotor>` models [third_party/reaf_sim/docs/changelog.rst:75-84](). The underlying `TorchWrapper` and `TorchTensor` components provide zero-copy bindings over `MjModel`, `MjData`, and Warp arrays, incorporating `SetConstLevel` tracking and default environment mask restoration (`env_mask`) [third_party/reaf_sim/docs/changelog.rst:83-84]().

For details, see [Actuators and Torch/MuJoCo Bindings](#2.2.1).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:75-84]()

### Sensor and Body Devices

The sensor catalog includes camera devices (`mujoco_camera_device`, `batched_camera_device`, and NVIDIA OptiX backend support for GPU ray-traced rendering), tactile sensors (`mjSENS_TACTILE`), contact sensors, site/inside-site sensors, free-body sensors, articulated sensors, and clock devices [third_party/reaf_sim/docs/changelog.rst:7-9, 80-86]() with integrated delay buffers and stochastic measurement processors [third_party/reaf_sim/docs/changelog.rst:89-91]().

For details, see [Sensor and Body Devices](#2.2.2).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:7-9, 80-91]()

---

## Observations, Noise, Rewards and Metrics

Observations are processed via the `FunctionalObservationAdapter` pipeline, which chains transformation steps: functional generation → episodic bias → noise addition → scaling → offset → clipping → history buffering [third_party/reaf_sim/docs/changelog.rst:20-22](). Configurations are organized via `ObsGroup` and `Obs` dataclasses backed by a noise distribution library [third_party/reaf_sim/docs/changelog.rst:20-22](). Similarly, functional rewards, metrics, and action history buffers shape the MDP signals [third_party/reaf_sim/docs/changelog.rst:66-68]().

For details, see [Observations, Noise, Rewards and Metrics](#2.3).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:16-68](), [third_party/reaf_sim/README.md:10]()

---

## Scene Building, Simulator and Randomization

Scenes and environments are configured using the `flat_scene` API (`Environment`, `Sim`, `DeviceLayer`, `Component`, `build_env`) [third_party/reaf_sim/README.md:29-50](). The `Simulator` core executes physics steps using MuJoCo Warp, supported by functional devices, resetters, model randomization utilities, and math helpers [third_party/reaf_sim/README.md:8-31]().

For details, see [Scene Building, Simulator and Randomization](#2.4).

**Sources:** [third_party/reaf_sim/README.md:8-50]()

---

## MuJoCo Studio Viewer Integration

Interactive visualization and debugging are supported via MuJoCo Studio integration modules, including `ReafViewerPlugin`, `sim_plugin/messages`, the Image2D observation inspector, reward distribution plots, instruction prompt overlays, and the playground policy viewer plugin for interactive rollouts [third_party/reaf_sim/docs/changelog.rst:80-81]().

For details, see [MuJoCo Studio Viewer Integration](#2.5).

**Sources:** [third_party/reaf_sim/docs/changelog.rst:80-81]()

---

# Page: Environment and Task Layer Core

# Environment and Task Layer Core

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/environment_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/feature_producer.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/feature_producer.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/metric_provider.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/metric_provider.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/observation_space_adapter.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/observation_space_adapter.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/types.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/types.py)

</details>



The environment and task layer core forms the architectural backbone of the PyTorch-based REAF simulation framework (`reaf-sim`) within MuJoCo Playground. It coordinates batched multi-world physics simulation (`nworld`), device-level hardware abstractions, task-specific reward/termination logic, and observation adaptation, ultimately exposing a standardized `dm_env.TimeStep` interface.

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:1-40](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py:1-45]()

---

## Core Architecture and Component Mapping

The system decomposes simulation tasks into discrete layers: the `Environment` orchestrates the outer simulation loop and auto-reset logic; the `TaskLayer` manages task feature production, reward computation, and command processing; and specialized components handle features, observations, and metrics.

```mermaid
graph TB
    subgraph "Code Entity Space: Core Orchestration"
        Env["reaf.simulation.torch._src.core.environment.Environment"]
        TaskLayer["reaf.simulation.torch._src.core.task_layer.TaskLayer"]
        EnvReset["reaf.simulation.torch._src.core.environment.EnvironmentReset"]
        AutoReset["reaf.simulation.torch._src.core.environment.AutoResetMode"]
    end

    subgraph "Natural Language Space: Simulation Logic"
        StepPipeline["Step and Reset Execution Pipeline"]
        TimeStep["dm_env.TimeStep Generation"]
    end

    Env --> TaskLayer
    Env --> EnvReset
    Env --> AutoReset
    Env --> StepPipeline
    StepPipeline --> TimeStep
```

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:44-162](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py:45-118]()

---

## Environment Lifecycle and Reset (`EnvironmentReset`, `AutoResetMode`)

The `Environment` class manages batched rollouts across `nworld` parallel simulation instances. Episode boundaries and resets are controlled via `EnvironmentReset` hooks and `AutoResetMode` policies.

### `EnvironmentReset` Hooks

The `EnvironmentReset` base class provides privileged access to simulation state during episode transitions [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:44-58]():
- `on_startup()`: Executed once after initialization for domain randomization [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:103-105]().
- `on_reset(config, env_mask)`: Called during resets to re-initialize episode targets or states for masked worlds [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:107-111]().
- `on_step()`: Executed on every step for mid-episode goal resampling or curriculum adjustments [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:114-116]().
- `check_termination()`: Evaluates privileged sim state (e.g., NaN detection, joint limit violations) to trigger terminations [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:118-120]().

When `do_reset()` is invoked, model fields written through `sim.model` are restored via `TorchWrapper.restore_defaults(env_mask)`, followed by device layer resets [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:70-101]().

### `AutoResetMode`

The `AutoResetMode` enumeration controls how `Environment.step()` handles automatic episode resets across parallel worlds [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:139-157]():
- `SYNC` (Default): Performs a host-device synchronization check at the end of `step()` to identify ended episodes, avoiding expensive `mj_forward` calls when no worlds require resetting [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:143-147]().
- `NO_SYNC`: Unconditionally resets worlds whose episodes ended on the previous step without a host-device sync check [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:148-152]().
- `DISABLED`: Disables automatic resets inside `Environment.step()`, requiring explicit calls to `reset_with_options()` (used by Gym/VecEnv wrappers) [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:153-157]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/core/environment.py:44-162]()

---

## Task Layer Coordination (`TaskLayer`)

The `TaskLayer` class aggregates and executes command processors, feature producers, termination checkers, reward providers, metric providers, and discount providers [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py:45-86]().

### Spec Validation and Command Chaining

`TaskLayer` validates that input and output specification keys match correctly across chained commands processors and feature producers [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py:134-176](). It processes commands in reverse order and verifies feature dependencies against device measurements [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py:134-165]().

```mermaid
graph TB
    subgraph "Code Entity Space: TaskLayer Validation"
        TaskLayerCls["reaf.simulation.torch._src.core.task_layer.TaskLayer"]
        commands_spec["commands_spec()"]
        features_spec["features_spec()"]
        validate_spec["validate_spec()"]
    end

    subgraph "Natural Language Space: Component Contracts"
        Proc["Commands Processors"]
        Prod["Feature Producers"]
        Dev["Device Layer Specs"]
    end

    Dev --> commands_spec
    Dev --> features_spec
    Proc --> commands_spec
    Prod --> features_spec
    TaskLayerCls --> validate_spec
    commands_spec --> validate_spec
    features_spec --> validate_spec
```

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer.py:45-176](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/task_layer_test.py:77-170]()

---

## Feature Production, Observation Adaptation, and Metrics

Transformation from raw physics measurements to reinforcement learning observations is managed by modular feature and observation pipelines.

### Feature Producers (`FeatureProducer`)
`FeatureProducer` subclasses generate derived features from raw measurements without advancing state during pure reads [third_party/reaf_sim/reaf/simulation/torch/_src/core/feature_producer.py:23-53](). Lifecycle methods include `reset(env_mask)`, `on_begin_stepping()`, `on_step()`, and `produce_features()` [third_party/reaf_sim/reaf/simulation/torch/_src/core/feature_producer.py:28-36]().

### Observation Space Adapters (`ObservationSpaceAdapter`)
`ObservationSpaceAdapter` transforms task features into observation tensors provided to policies [third_party/reaf_sim/reaf/simulation/torch/_src/core/observation_space_adapter.py:23-51](). It supports step-based buffer updates via `on_step()` and history initialization via `on_begin_stepping()` [third_party/reaf_sim/reaf/simulation/torch/_src/core/observation_space_adapter.py:29-81]().

### Metric Providers (`MetricProvider`)
`MetricProvider` evaluates step metrics, tracks episode accumulators, and computes mean-reduced episode metrics for logging and evaluation [third_party/reaf_sim/reaf/simulation/torch/_src/core/metric_provider.py:22-48]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/core/feature_producer.py:23-93](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/observation_space_adapter.py:23-91](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/metric_provider.py:22-48]()

---

# Page: Device Layer

# Device Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/reaf_sim/docs/user_guide/device_layer.rst](third_party/reaf_sim/docs/user_guide/device_layer.rst)
- [third_party/reaf_sim/reaf/simulation/torch/__init__.py](third_party/reaf_sim/reaf/simulation/torch/__init__.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/device_layer.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/device_layer.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/substep_measurements_processor.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/substep_measurements_processor.py)

</details>



## Purpose and Scope

The device layer serves as the hardware-abstraction boundary in the `reaf-sim` simulation framework [third_party/reaf_sim/docs/user_guide/device_layer.rst:1-7](). Managed by `DeviceLayer` [third_party/reaf_sim/reaf/simulation/torch/_src/core/device_layer.py:50-58](), it coordinates a collection of `Device` instances [third_party/reaf_sim/docs/user_guide/device_layer.rst:4-7](), orchestrates the underlying `Simulator` physics substepping loop [third_party/reaf_sim/docs/user_guide/device_layer.rst:58-62](), and handles command ingestion and measurement extraction for the task layer [third_party/reaf_sim/docs/user_guide/device_layer.rst:12-20](). 

This is a parent page providing a high-level overview of device coordination, lifecycle management, substep processing, and built-in device categories. For deep technical details, see the child pages:
- Actuators and bindings: [Actuators and Torch/MuJoCo Bindings](#2.2.1)
- Sensors and bodies: [Sensor and Body Devices](#2.2.2)

Sources: [third_party/reaf_sim/docs/user_guide/device_layer.rst:1-8](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/device_layer.py:50-58]()

---

## Architecture and Coordination

The `TaskLayer` interacts with the `DeviceLayer` exclusively through standardized commands and measurements [third_party/reaf_sim/docs/user_guide/device_layer.rst:12-14](). The `DeviceLayer` binds the simulator engine, the simulation clock (`Clock`), and active hardware devices into a unified execution pipeline [third_party/reaf_sim/reaf/simulation/torch/_src/core/device_layer.py:50-106]().

```mermaid
graph TD
    subgraph "Task Layer"
        Task["TaskLayer"]
    end

    subgraph "Device Layer Execution [third_party/reaf_sim/reaf/simulation/torch/_src/core/device_layer.py]"
        DL["DeviceLayer"] --> Sim["Simulator"]
        DL --> Devs["Device Instances"]
        DL --> CmdProc["SubstepCommandsProcessor"]
        DL --> MeasProc["SubstepMeasurementsProcessor"]
    end

    subgraph "Physics Engine"
        Sim --> Model["MjModel / MjData"]
    end

    Task -->|"Commands"| DL
    DL -->|"Extracted Measurements"| Task
```
*Figure 1: High-level architectural data flow between `TaskLayer`, `DeviceLayer`, and the underlying `Simulator`.*

Sources: [third_party/reaf_sim/docs/user_guide/device_layer.rst:9-20](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/device_layer.py:50-106]()

---

## Device Lifecycle

Each `Device` instance follows a rigorous multi-stage execution lifecycle managed across control steps and physics substeps [third_party/reaf_sim/docs/user_guide/device_layer.rst:21-45]():

1. **Spec configuration** (`configure_spec`): Attaches required bodies, joints, actuators, or sensors to the uncompiled `mujoco.MjSpec` during scene composition [third_party/reaf_sim/docs/user_guide/device_layer.rst:26-28]().
2. **Initialization** (`initialize`): Caches model indices and allocates runtime tensors after model compilation [third_party/reaf_sim/docs/user_guide/device_layer.rst:28-30]().
3. **Substep commands** (`set_substep_commands`): Injects control inputs prior to each physics substep [third_party/reaf_sim/docs/user_guide/device_layer.rst:30-32]().
4. **Substep update** (`on_substep`): Advances per-substep states (e.g., delay buffers or temporal history) [third_party/reaf_sim/docs/user_guide/device_layer.rst:32-34]().
5. **Step update** (`on_step`): Advances per-control-step state on the final physics substep [third_party/reaf_sim/docs/user_guide/device_layer.rst:34-37]().
6. **Measurements** (`get_measurements`): Returns current physical measurements as a dictionary of batched PyTorch tensors [third_party/reaf_sim/docs/user_guide/device_layer.rst:37-40]().
7. **Reset** (`reset`): Clears per-world buffers and applies initial simulation states according to an environment mask (`env_mask`) [third_party/reaf_sim/docs/user_guide/device_layer.rst:40-42]().
8. **Begin stepping** (`on_begin_stepping`): Seeds buffers (such as action or observation histories) with post-reset simulation readings [third_party/reaf_sim/docs/user_guide/device_layer.rst:42-52]().

```mermaid
graph LR
    Spec["configure_spec"] --> Init["initialize"]
    Init --> Reset["reset"]
    Reset --> Begin["on_begin_stepping"]
    Begin --> SubstepLoop["Substep Loop"]
    
    subgraph "Substep Loop"
        SubCmd["set_substep_commands"] --> StepPhys["Physics Substep"]
        StepPhys --> SubUp["on_substep"]
        SubUp --> StepUp["on_step (Final Substep)"]
        StepUp --> Meas["get_measurements"]
    end
```
*Figure 2: Chronological execution flow of the `Device` lifecycle contract.*

Sources: [third_party/reaf_sim/docs/user_guide/device_layer.rst:21-57]()

---

## Substep Measurement and Command Processing

The `DeviceLayer` executes `n_substeps = round(control_timestep / simulation_timestep)` physics iterations per control step [third_party/reaf_sim/docs/user_guide/device_layer.rst:58-63](). Commands and measurements are modulated at this high frequency using specialized processors:

- **Substep Commands Processors**: Modify or inject noise into actuator commands prior to device ingestion (e.g., `StochasticSubstepCommands`, `DeltaActions`, `TransformActions`) [third_party/reaf_sim/docs/user_guide/device_layer.rst:64-67](), [third_party/reaf_sim/reaf/simulation/torch/__init__.py:82-85]().
- **Substep Measurements Processors**: Post-process raw device measurements before task consumption (e.g., `StochasticSubstepMeasurements`, adding sensor noise, latency, or bias) [third_party/reaf_sim/docs/user_guide/device_layer.rst:67-73](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/substep_measurements_processor.py:25-112]().

Sources: [third_party/reaf_sim/docs/user_guide/device_layer.rst:58-73](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/substep_measurements_processor.py:25-112]()

---

## Catalog of Built-in Devices

The framework provides a rich set of built-in hardware and simulation abstraction devices [third_party/reaf_sim/docs/user_guide/device_layer.rst:74-77]():

| Category | Device Classes | Description |
| :--- | :--- | :--- |
| **Actuation** | `ActuatorDevice`, `ArticulatedDevice` | Manages joint/tendon transmissions, effort limits, and home pose resets. |
| **Bodies** | `FreeDevice`, `MocapDevice` | Handles 6-DoF free-floating bodies and kinematic Cartesian end-effector targets. |
| **Sites & Sensors** | `SiteDevice`, `InsideSiteDevice`, `ContactSensorDevice`, `TactileDevice`, `MeasurementDevice` | Evaluates spatial geometry containment, contact forces, pressures, and custom callable functions over `(model, data)` [third_party/reaf_sim/docs/user_guide/device_layer.rst:93-104](). |
| **Cameras** | `CameraDevice`, `MujocoCameraDevice`, `BatchedMujocoCameraDevice` | Renders RGB images and metric depth maps via MuJoCo Warp (`backend="warp"` or `backend="optix"`) or CPU renderers [third_party/reaf_sim/docs/user_guide/device_layer.rst:105-112](). |

For implementation details, see:
- [Actuators and Torch/MuJoCo Bindings](#2.2.1)
- [Sensor and Body Devices](#2.2.2)

Sources: [third_party/reaf_sim/docs/user_guide/device_layer.rst:74-116]()

---

# Page: Actuators and Torch/MuJoCo Bindings

# Actuators and Torch/MuJoCo Bindings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/device.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper_test.py)

</details>



## Purpose and Scope

This page details the implementation of actuated robot interfaces through `ActuatorDevice` transmission inference, multi-input/output (MIMO) actuator support, and the zero-copy PyTorch bindings (`TorchWrapper` and `TorchTensor`) over MuJoCo Warp arrays (`wp.array`). It also documents model modification tracking via `SetConstLevel` bitmasks and default parameter restoration using environment masks (`env_mask`).

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py` [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:1-262](), `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:1-1325]()

---

## 1. ActuatorDevice Transmission Inference and MIMO Support

The `ActuatorDevice` class (`third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py`) interfaces simulated and real robot actuators by mapping high-level targets to compiled MuJoCo model transmission structures (`mj_model.actuator`) [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:29-158]().

### Transmission Types and Resolution
During initialization via `initialize(simulator)`, `ActuatorDevice` iterates through requested target names and inspects their transmission type (`actuator_trntype`) and spatial addresses [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:95-158]():
- **Joint / Joint-in-Parent**: Resolves joint index (`actuator_trnid`), qpos address (`jnt_qposadr`), dof address (`jnt_dofadr`), and links model specifications [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:120-129]().
- **Tendon**: Resolves tendon indices (`tendon_ids`) for length and velocity measurements [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:130-132]().
- **MIMO / Multi-Input Actuators**: Inspects `actuator_ctrladr` / `actuator_ctrlnum` and `actuator_outadr` / `actuator_outnum` to handle multi-dimensional control inputs and actuator forces (e.g., complex motor or DC-motor models with multiple control channels) [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:111-118]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        AD["ActuatorDevice._name"] --> IM["ActuatorDevice.initialize(simulator)"]
        IM --> MM["simulator.mj_model.actuator(target_name)"]
        MM --> TT{mj_model.actuator_trntype}
        TT -->|mjTRN_JOINT| JNT["Resolve jnt_qposadr & jnt_dofadr"]
        TT -->|mjTRN_TENDON| TEN["Resolve tendon_id"]
        MM --> MIMO["Resolve actuator_ctrladr & actuator_outadr"]
    end
```
*Diagram 1: ActuatorDevice initialization and transmission mapping.*

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py` [third_party/reaf_sim/reaf/simulation/torch/_src/common/actuator_device.py:29-158]()

---

## 2. TorchWrapper and Zero-Copy Bindings over MuJoCo Warp Arrays

`TorchWrapper` (`third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py`) exposes MuJoCo Warp arrays (`wp.array`) inside `MjModel`, `MjData`, and `MjOption` directly as PyTorch tensors (`torch.Tensor`) without memory duplication [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:14-44]().

### Zero-Copy Architecture
By leveraging Warp's interoperability layer, arrays allocated on CUDA or CPU memory are wrapped dynamically via `wp.to_torch()` or equivalent zero-copy mechanisms. Accessing attributes on a `TorchWrapper` instance returns a `TorchTensor` object that proxies operations directly to the underlying tensor sharing the same memory block.

```mermaid
graph LR
    subgraph "Memory Space"
        WP["wp.array (CUDA / CPU)"]
        PT["torch.Tensor (Zero-Copy View)"]
        WP <-->|Shared Memory Buffer| PT
    end
    subgraph "Code Entity Space"
        TW["TorchWrapper"] -->|"getattr()"| TT["TorchTensor"]
        TT --> PT
    end
```
*Diagram 2: TorchWrapper zero-copy binding architecture.*

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:1-44]()

---

## 3. SetConstLevel Tracking and Model Mutability

When model parameters (e.g., geom sizes, body masses, inertias) are mutated through the `TorchTensor` wrapper on a `TorchModel`, changes must trigger MuJoCo constant re-evaluations (`mj_setConst`). `TorchWrapper` tracks these writes using `SetConstLevel` bitmask flags [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:46-57]().

### SetConstLevel Flags
Defined in `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:46-57]():
- `SetConstLevel.NONE` (`mjw.SetConstGroup.NONE`): No constants require updating [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:52]().
- `SetConstLevel.FIXED` (`mjw.SetConstGroup.FIXED`): Configuration-independent constants [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:53]().
- `SetConstLevel.KIN0` (`mjw.SetConstGroup.KIN0`): Kinematic constants evaluated at `qpos0` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:54]().
- `SetConstLevel.INERT0` (`mjw.SetConstGroup.INERT0`): Inertial constants evaluated at `qpos0` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:55]().
- `SetConstLevel.FULL` (`mjw.SetConstGroup.ALL`): Full constant re-evaluation [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:56]().

Field modifications invoke `_create_set_const_callback`, which inspects `SET_CONST_INPUT_LEVELS` and accumulates the required level into `wrapper._pending_set_const` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:148-170](). The owning environment flushes these pending constants via `Simulator.set_const()` prior to executing forward dynamics.

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:46-170]()

---

## 4. env_mask Default Restoration

To support environment randomization and batch resets without rebuilding the underlying MuJoCo model, `TorchWrapper` maintains an internal dictionary of pristine defaults (`wrapper._defaults`) [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:160-163]().

- **First Write Cloning**: When a model field is modified for the first time, `_create_set_const_callback` clones the original tensor values into `wrapper._defaults[field_name]` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:160-163]().
- **Default Restoration**: Sub-environments or specific batch entries designated by an `env_mask` can restore parameters back to their initial XML-compiled default values in-place without re-allocating memory or re-parsing the MJCF specification.

Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py` [third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py:148-170]()

---

# Page: Sensor and Body Devices

# Sensor and Body Devices

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/clock_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/clock_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/inside_site_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/inside_site_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/noise_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/processors_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/processors_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/site_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/site_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device_test.py)

</details>



## Purpose and Scope
This page details the sensor and body device catalog provided by the vendored `reaf-sim` framework under `third_party/reaf_sim/reaf/simulation/torch/_src/common/`. Devices bridge the MuJoCo simulation environment (`simulator.py`, `DeviceLayer`) with state observations and measurements exposed to the task and environment layers. This encompasses camera rendering backends, kinematic and free-floating body trackers, contact and tactile sensors, clock devices, circular delay buffers, and stochastic measurement processors.

---

## 1. Camera Devices and Rendering Backends

The framework implements three primary camera device classes to support different rendering pipelines, parallelism levels, and backends (MuJoCo CPU renderer, MuJoCo Warp ray-caster, and NVIDIA OptiX):

* `MujocoCameraDevice`: Renders scenes using the host-side `mujoco.Renderer` wrapper `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:191]`. Supports `RenderMode` bitflags (`RGB`, `DEPTH`, `SEGMENTATION`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:36]`.
* `CameraDevice`: Utilizes the GPU-accelerated MuJoCo Warp renderer (`mujoco_warp`) and supports ray-casting backends (`'warp'` or `'optix'`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py:37]`.
* `BatchedMujocoCameraDevice`: Loops over multiple camera configurations within a single entity to maximize raw throughput using Python `mujoco.Renderer` instances per environment without FFI overhead `[third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py:41]`.

```mermaid
graph TD
    subgraph "Camera_Implementations"
        MCD["MujocoCameraDevice\n(mujoco_camera_device.py)"]
        CD["CameraDevice\n(camera_device.py)"]
        BCD["BatchedMujocoCameraDevice\n(batched_camera_device.py)"]
    end

    subgraph "Rendering_Backends"
        CPU["mujoco.Renderer\n(Host CPU/OpenGL)"]
        Warp["mujoco_warp.Renderer\n(GPU Raycaster)"]
        OptiX["OptiX Backend\n(backend='optix')"]
    end

    MCD -->|"Uses"| CPU
    CD -->|"Uses"| Warp
    CD -->|"Configurable"| OptiX
    BCD -->|"Uses"| CPU
```
*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/camera_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/batched_camera_device.py`*

### Rendering Execution Flow
For `MujocoCameraDevice`, `get_scene_data()` handles state acquisition across backends `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:140]`:
1. On `Impl.CPP` where `qpos` is `None`, live `mujoco.MjData` (`data.obj`) is returned directly.
2. On `Impl.WARP` or when historical `qpos` is requested, scratch host data is populated via `mujoco.mj_kinematics` and `mujoco.mj_camlight` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:182]`.
3. `render_camera()` updates the scene and extracts requested passes (`RGB`, `DEPTH`, `SEGMENTATION`) into `torch.Tensor` objects placed on `xpu_device` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py:93]`.

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/mujoco_camera_device.py`*

---

## 2. Kinematic, Free, and Articulated Body Devices

Body and articulation entities extract subtree state, kinematics, and spatial tracking metrics directly from `mujoco.MjModel` and `mujoco.MjData`.

### ArticulatedDevice
`ArticulatedDevice` manages the kinematic tree state of robot subtrees, exposing joint positions, velocities, ranges, and home configurations `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:31]`.
* **Initialization**: Binds joints from `mujoco.MjSpec` or name lists via `simulator.data.bind()` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:92]`.
* **Measurements**: Produces `{name}/joint_pos`, `{name}/joint_vel`, `{name}/home_qpos`, `{name}/home_qvel`, and `{name}/joint_range` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:122]`.
* **Setters**: Provides `set_qpos()` and `set_qvel()` supporting batched environment masking via `env_mask` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py:167]`.

### FreeDevice
`FreeDevice` models physics-driven 6-DOF free-floating bodies (e.g., cubes, floating objects) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:29]`.
* **Spec Configuration**: Optionally appends `mujoco.mjtSensor.mjSENS_FRAMEPOS` and `mjSENS_FRAMEQUAT` relative to a `reference_site_name` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:79]`.
* **Measurements**: Exposes `xpos` (3D position), `xquat` (4D orientation quaternion), and `joint_vel` (6-DOF velocity) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:130]`.
* **Setters**: Exposes `set_pos()`, `set_quat()`, and `set_vel()` backed by masked tensor utilities (`tensors.masked_fill`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py:171]`.

### Site and Inside-Site Devices
* `SiteDevice` (`site_device.py`): Tracks 3D Cartesian positions and orientations of specific MuJoCo `site` elements.
* `InsideSiteDevice` (`inside_site_device.py`): Computes spatial containment metrics (whether points or bodies reside inside designated geometric sites).

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/articulated_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/free_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/site_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/inside_site_device.py`*

---

## 3. Tactile and Contact Sensor Devices

### ContactSensorDevice
`ContactSensorDevice` extracts contact-sensor telemetry from compiled MuJoCo models using pattern matching on geometry, body, or xbody objects `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:76]`.
* **Fields**: Supports extraction of `"found"`, `"force"`, `"torque"`, `"dist"`, `"pos"`, `"normal"`, and `"tangent"` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:33]`.
* **Reduction Modes**: Configurable via `reduce` (`"none"`, `"mindist"`, `"maxforce"`, `"netforce"`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:55]`.
* **History Buffering**: Supports a rolling `history_length` buffer advancing once per physics substep `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:145]`.
* **Dark Mode**: Supports `dark=True` to hide telemetry from the Task Layer (simulation-only debugging) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py:165]`.

### TactileDevice
`TactileDevice` (`tactile_device.py`) structures multi-element array tactile readings (such as Fingertip pressure grids) into batched PyTorch tensors for reward and observation pipelines.

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/contact_sensor_device.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/tactile_device.py`*

---

## 4. System and Clock Devices

`ClockDevice` (`clock_device.py`) injects temporal features (such as phase variables, sinusoidal clocks, or elapsed episode time steps) into the measurement dictionary, enabling time-dependent policy conditioning.

*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/clock_device.py`*

---

## 5. Delay Buffers and Stochastic Measurement Processors

Imperfect communication links, sensor latency, calibration offsets, and readout noise are modeled using circular delay buffers and stochastic processors.

### DelayBuffer
`DelayBuffer` maintains a batched rolling history of `(nworld, *shape)` tensors on the GPU, serving values from `T - lag` steps ago, where `lag` is sampled per environment from `[min_lag, max_lag]` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py:20]`.
* **Lazy Allocation**: The internal buffer is allocated on the first `append()` or `fill()` call `[third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py:27]`.
* **Reset Handling**: Resamples per-environment lags and re-zeros or masks history slots during environment resets `[third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py:91]`.

### Stochastic Measurement Processors
`StochasticSubstepMeasurements` models imperfect sensing following the exact pipeline: **bias -> noise -> delay** `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:22]`.
1. **Bias**: Sampled once per episode on reset using a calibration noise distribution (e.g. `add` or `scale` operations) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:129]`.
2. **Noise**: Sampled per substep and applied via tensor modifiers (`noise_lib.build_modifier`) `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:110]`.
3. **Delay**: Pushed through a batched `DelayBuffer` instance governed by `simulation_timestep` `[third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py:104]`.

```mermaid
graph TD
    subgraph "Measurement_Pipeline"
        Raw["Raw Sensor Measurements\n(get_measurements)"]
        Bias["Episode Calibration Bias\n(Sampled on Reset)"]
        Noise["Per-Substep Noise\n(Gaussian/Uniform)"]
        Delay["DelayBuffer\n(Stochastic Lag per Environment)"]
        Output["Processed Measurement Tensor"]
    end

    Raw -->|"Apply Bias"| Bias
    Bias -->|"Add Noise"| Noise
    Noise -->|"Push to Buffer"| Delay
    Delay -->|"Read Delayed Frame"| Output
```
*Sources: `third_party/reaf_sim/reaf/simulation/torch/_src/common/processors.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/delay_buffer.py`, `third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py`*

---

# Page: Observations, Noise, Rewards and Metrics

# Observations, Noise, Rewards and Metrics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py](mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py)
- [third_party/reaf_sim/docs/user_guide/task_layer.rst](third_party/reaf_sim/docs/user_guide/task_layer.rst)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py)

</details>



## Purpose and Scope

This page details the implementation of observations, stochastic noise injection, functional rewards, diagnostic metrics, and action history tracking within the REAF simulation framework (`reaf-sim`) used by MuJoCo Playground [third_party/reaf_sim/docs/user_guide/task_layer.rst:1-10](). The task layer operates strictly on information exposed via its feature and command interfaces without direct privileged access to internal simulation states [third_party/reaf_sim/docs/user_guide/task_layer.rst:8-11]().

Sources: [third_party/reaf_sim/docs/user_guide/task_layer.rst:1-11]()

---

## Functional Observation Pipeline & Adapter

The `FunctionalObservationAdapter` organizes features into named `ObsGroup` dictionaries (e.g., `"policy"`, `"critic"`, `"proprioception"`) [third_party/reaf_sim/docs/user_guide/task_layer.rst:116-118](). Each `Obs` term undergoes a strictly ordered post-processing pipeline [third_party/reaf_sim/docs/user_guide/task_layer.rst:118-120]():

```mermaid
graph TD
    subgraph "Observation Processing Pipeline"
        FUNC["func<br/>Callable feature extraction"] --> BIAS["bias<br/>Episodic noise/bias"]
        BIAS --> NOISE["noise<br/>Per-step stochastic noise"]
        NOISE --> SCALE["scale<br/>Multiplicative factor"]
        SCALE --> OFFSET["offset<br/>Additive offset"]
        OFFSET --> CLIP["clip<br/>Min/max clamp bounds"]
        CLIP --> HISTORY["history<br/>Temporal stacking [t-H ... t]"]
    end
```
Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation.py:45-71](), [third_party/reaf_sim/docs/user_guide/task_layer.rst:116-122]()

### ObsGroup and Obs Configurations

- **`ObsGroup`**: Groups multiple observation terms together, supporting a flag `enable_noise` to toggle noise application across all terms in the group [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation_test.py:31-45]().
- **`Obs`**: Represents a single observation term, configured via `.configure(output_shape=..., dtype=..., scale=..., offset=..., clip=..., history_length=..., noise=...)` [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation_test.py:34-43, 79-86, 156-162]().
- **History Buffers**: When `history_length > 0`, observations are stacked from oldest to newest (`[t - H, ..., t - 1, t]`). `on_step()` advances the buffer with the new control step observation, whereas `on_begin_stepping()` fills reset environments with the reset observation [third_party/reaf_sim/docs/user_guide/task_layer.rst:120-122]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_observation.py:45-122](), [third_party/reaf_sim/docs/user_guide/task_layer.rst:116-122]()

---

## Noise Distribution Library

Stochasticity and domain randomization for sensor inputs are managed via `noise.py`, providing declarative distribution specs and runtime sampling functions [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py:15-78]().

### Supported Distributions and Operations

```mermaid
graph TB
    subgraph "Noise Distribution Library"
        UNIFORM["Uniform(low, high)<br/>noise.uniform()"]
        LOGUNIF["LogUniform(low, high)<br/>noise.log_uniform()"]
        GAUSSIAN["Gaussian(mean, std)<br/>noise.sample_gaussian()"]
        SO3U["SO3Uniform(low, high)<br/>noise.sample_so3_uniform()"]
        SO3G["SO3Gaussian(mean, std)<br/>noise.sample_so3_gaussian()"]
        OUTLIER["Outlier(low, high, prob, outlier_low, outlier_high)"]
    end
    
    subgraph "Operation Types"
        OP["OperationType<br/>add | scale | replace | rotate"]
    end
    
    UNIFORM --> OP
    LOGUNIF --> OP
    GAUSSIAN --> OP
    SO3U --> OP
    SO3G --> OP
    OUTLIER --> OP
```
Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py:27-78]()

- **`Noise` Dataclass**: Binds a `Distribution` object with an operation type (`"add"`, `"scale"`, `"replace"`, or `"rotate"`) [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py:74-78]().
- **`uniform_per_axis`**: Generates per-axis noise dictionaries for model and parameter randomizations [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py:118-132]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/noise.py:15-132]()

---

## Functional Rewards

Rewards are evaluated declaratively through `FunctionalRewardProvider` and `PassthroughRewardProvider` [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py:39-174]().

### Reward Computation Pipeline

```mermaid
graph LR
    subgraph "FunctionalRewardProvider"
        REQ["required_features"] --> COMP["term.func(features, **params)"]
        COMP --> STACK["torch.stack(components)<br/>(nterms, nworld)"]
        STACK --> SAN["torch.nan_to_num(nan=0.0)"]
        SAN --> WEIGHT["Weighted Sum: weights @ stacked"]
        WEIGHT --> DT["Scale by control timestep (dt)"]
        DT --> OUT["Returns RewardDict<br/>reward & terms"]
    end
```
Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py:39-111]()

- **`FunctionalRewardProvider`**: Computes the scalar reward as the inner product of weights and term functions, multiplied by the control timestep `dt` [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py:92-111](). Also records weighted term breakdowns in `terms` [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py:107-110]().
- **`PassthroughRewardProvider`**: Bypasses weighting and scaling to return a single raw term output directly as a tensor [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py:117-174]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_reward.py:39-174]()

---

## Functional Metrics

Diagnostic metrics are computed via `FunctionalMetricProvider`, supporting explicit per-episode reduction modes [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py:27-180]().

### Episode Reduction Modes

- **`mean`**: Accumulates step values and step counts, returning the episode average (`mean_sums / step_counts`) [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py:38-41, 162-166]().
- **`sum`**: Sums step values across the entire episode [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py:38-41, 167-169]().
- **`max`**: Tracks the maximum value encountered throughout the episode [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py:38-41, 170-173]().
- **`last`**: Records the final value at episode termination or truncation [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py:38-41, 174-176]().

```python
metrics = {
    "tracking_error": flat_scene.Metric(pose_error, reduce="mean"),
    "peak_height": flat_scene.Metric(object_height, reduce="max"),
    "contact_events": flat_scene.Metric(new_contact_event, reduce="sum"),
    "success": flat_scene.Metric(goal_reached, reduce="last"),
}
```
Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py:27-51](), [third_party/reaf_sim/docs/user_guide/task_layer.rst:86-96]()

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/functional_metric.py:27-180](), [third_party/reaf_sim/docs/user_guide/task_layer.rst:86-96]()

---

## Action History

The `ActionHistory` class acts simultaneously as a `CommandsProcessor` and a `FeatureProducer`, tracking executed commands and buffering past actions for policies requiring temporal action context [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py:29-53]().

```mermaid
graph TB
    subgraph "ActionHistory Execution"
        CMD["process_commands(consumed_commands)<br/>Stores raw action<br/>Pushes previous action to buffer"] --> PASS["Passes command through unchanged"]
        FEAT["produce_features()<br/>Returns current action<br/>Returns action history tensor"]
    end
```
Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py:29-165]()

- **Buffer Layout**: The history buffer stores past raw actions of shape `(nworld, history_length, *feature_shape)`, where index `0` represents $t-1$ [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py:93-100]()`.
- **Reset Handling**: `reset(env_mask)` fills both current actions and history buffers with `reset_action` (defaulting to zeros) for masked worlds [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py:78-91, 168-174]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py:29-174]()

---

# Page: Scene Building, Simulator and Randomization

# Scene Building, Simulator and Randomization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [third_party/reaf_sim/docs/user_guide/simulator.rst](third_party/reaf_sim/docs/user_guide/simulator.rst)
- [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py](third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py](third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/math_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/math_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/resetter.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/resetter.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator_test.py)

</details>



## Purpose and Scope

This page documents the scene building configuration API, the physics simulator core, resetters, model domain randomization, and mathematical utilities within the `reaf-sim` simulation framework (`third_party/reaf_sim`). These components form the foundation for assembling batched PyTorch-backed MuJoCo and MuJoCo-Warp environments, managing physical states, applying domain randomization, and executing spatial calculations.

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py:15-182](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator.py:14-156](), [third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py:15-115]()

---

## Flat-Scene Configuration API

Environments in `reaf-sim` are assembled using a declarative configuration API centered around `flat_scene`. The core configuration dataclasses and builders allow combining base scenes, devices, task layers, action space adapters, observation adapters, and resetters into a unified `Environment`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        ENV_CFG["config.Environment<br/>third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py"]
        SIM_CFG["config.Sim<br/>third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py"]
        COMP["config.Component<br/>third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py"]
        BUILD_SCENE["build_scene(env_config)<br/>third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py"]
        BUILD_DEV["build_device_layer(env_config)<br/>third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py"]
    end
    
    subgraph "Natural Language Space"
        ENV_DEF["Environment Definition"]
        SIM_PARAMS["Simulation Settings (nworld, device)"]
        DEV_ATTACH["Component Attachment & MJCFing"]
        SCENE_COMP["Compiled MjSpec & Device Layer"]
    end
    
    ENV_DEF --> ENV_CFG
    SIM_PARAMS --> SIM_CFG
    ENV_CFG --> BUILD_SCENE
    SIM_CFG --> BUILD_SCENE
    COMP --> BUILD_SCENE
    BUILD_SCENE --> SCENE_COMP
    ENV_CFG --> BUILD_DEV
    BUILD_DEV --> SCENE_COMP
    
    style BUILD_SCENE fill:#f9f,stroke:#333,stroke-width:2px
    style ENV_CFG fill:#bbf,stroke:#333,stroke-width:2px
```

### Key Configuration Classes

- `config.Environment`: Combines `base_scene` (`mujoco.MjSpec`), `device_layer`, `task_layer`, `action_space_adapter`, `observation_adapter`, `resetters`, and `sim` parameters [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py:148-158]().
- `config.Sim`: Defines simulation hyperparameters including backend implementation (`Impl`), number of parallel worlds (`nworld`), device (`xpu_device`), and maximum buffer sizes [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py:36]().
- `config.Component`: Generic wrapper configuring individual simulation devices, processors, and attachment specs via `spec_fn` [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py:234-244]().
- `build_scene()`: Iterates over device components, attaches their `MjSpec` definitions to attachment sites or worldbody frames, and applies simulation options [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py:161-182]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/build.py:15-182](), [third_party/reaf_sim/reaf/simulation/torch/_src/builders/flat_scene/config.py:20-244]()

---

## The Simulator Core

The `Simulator` class encapsulates the MuJoCo / MuJoCo-Warp physics engine, offering a unified PyTorch tensor interface across CPU and GPU backends [third_party/reaf_sim/docs/user_guide/simulator.rst:1-5]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        SIM_CLS["Simulator<br/>third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator.py"]
        COMPILE["Simulator.compile()<br/>third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator.py"]
        WRAPPER["TorchWrapper<br/>third_party/reaf_sim/reaf/simulation/torch/_src/core/torch_wrapper.py"]
        SET_CONST["Simulator.set_const()<br/>third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator.py"]
    end
    
    subgraph "Execution Flow"
        SPEC["mujoco.MjSpec"] --> COMPILE
        COMPILE --> MJMODEL["MjModel & MjData"]
        MJMODEL --> WRAPPER
        WRAPPER --> TENSORS["Batched PyTorch Tensors (nworld, ...)"]
        TENSORS --> SET_CONST
        SET_CONST --> FLUSH["Flush Derived Constants & SetConstLevel"]
    end
    
    style SIM_CLS fill:#f9f,stroke:#333,stroke-width:2px
    style WRAPPER fill:#bbf,stroke:#333,stroke-width:2px
```

### Physics Backends and Zero-Copy Tensors

`reaf-sim` supports two simulation backends via `types.Impl`:
- `Impl.CPP`: Standard MuJoCo execution on CPU with `nworld=1` for debugging and evaluation [third_party/reaf_sim/docs/user_guide/simulator.rst:10-12]().
- `Impl.WARP`: MuJoCo Warp on GPU supporting batched parallel execution (`nworld > 1`) and CUDA graph capture [third_party/reaf_sim/docs/user_guide/simulator.rst:13-14]().

`sim.model` and `sim.data` are wrapped in `TorchWrapper`, providing zero-copy PyTorch tensor views over MuJoCo buffers with a leading `nworld` dimension [third_party/reaf_sim/docs/user_guide/simulator.rst:39-42]().

### Lazy Writing and `SetConstLevel` Tracking
When model fields (e.g., `body_mass`, `geom_size`, `geom_friction`) are modified in-place through `sim.model`, `TorchWrapper` automatically:
1. Lazily clones initial field values on first write so `sim.model.restore_defaults(env_mask)` can restore baselines across episodes [third_party/reaf_sim/docs/user_guide/simulator.rst:64-68]().
2. Tracks the minimum required `SetConstLevel` (`NONE`, `FIXED`, `KIN0`, `INERT0`, `FULL`) flushed via `sim.set_const()` to recompute derived model constants [third_party/reaf_sim/docs/user_guide/simulator.rst:69-75]().

Sources: [third_party/reaf_sim/docs/user_guide/simulator.rst:1-91](), [third_party/reaf_sim/reaf/simulation/torch/_src/core/simulator.py:35-156]()

---

## Functional Devices, Resetters, and Model Randomization

Domain randomization and episode resets are handled via functional resetters and model randomization utilities operating on the compiled spec and model tensors.

```mermaid
graph TB
    subgraph "Code Entity Space"
        DR_RESET["DomainRandomizationResetter<br/>third_party/reaf_sim/reaf/simulation/torch/_src/common/resetter.py"]
        RAND_FIELD["randomize_field()<br/>third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py"]
        RAND_GAINS["randomize_actuator_gains()<br/>third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py"]
        POST_PROC["_recompute_body_inertia()<br/>third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py"]
    end
    
    subgraph "Randomization Pipeline"
        START["on_startup() / on_reset()"] --> DR_RESET
        DR_RESET --> RAND_FIELD
        DR_RESET --> RAND_GAINS
        RAND_FIELD --> POST_PROC
        POST_PROC --> FLUSH_MODEL["Model Tensor Updates & Inertia Scaling"]
    end
    
    style DR_RESET fill:#f9f,stroke:#333,stroke-width:2px
    style RAND_FIELD fill:#bbf,stroke:#333,stroke-width:2px
```

### Randomization Utilities
- `randomize_field()`: Matches model elements against patterns (regex supported), extracts tensor slices across parallel worlds, applies noise distributions (Uniform, Gaussian, etc.), and runs associated post-processors (e.g., proportional inertia recomputation for mass changes) [third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py:31-114]().
- `randomize_actuator_gains()`: Specifically targets affine-biastype actuators to co-vary `kp` and `kd` parameters while maintaining proper bias parameter invariants (`biasprm[1] = -kp`) [third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py:116-162]().
- `DomainRandomizationResetter`: Implements `on_startup` and `on_reset` environment hooks to trigger batched parameter randomizations according to declarative term configurations [third_party/reaf_sim/reaf/simulation/torch/_src/common/resetter.py:46-95]().

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/model_randomization.py:15-188](), [third_party/reaf_sim/reaf/simulation/torch/_src/common/resetter.py:32-95]()

---

## Math Utilities

The simulation framework provides a comprehensive library of batched tensor math operations in `math.py`, particularly for quaternion algebra and spatial rotations [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:15-210]().

### Core Mathematical Functions

| Function Name | Signature & Description | Source Pointer |
|---------------|-------------------------|----------------|
| `quat_mul` | `(q1, q2) -> Tensor`: Batched multiplication of two quaternions `[w, x, y, z]` | [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:22-34]() |
| `quat_rotate` | `(q, v) -> Tensor`: Rotates vector `v` by unit quaternion `q` | [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:37-53]() |
| `quat_rotate_inverse` | `(q, v) -> Tensor`: Rotates vector `v` by the inverse of unit quaternion `q` | [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:56-76]() |
| `quat_conjugate` | `(q) -> Tensor`: Negates vector part of quaternion | [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:79-90]() |
| `axis_angle_from_quat` | `(quat, eps) -> Tensor`: Converts quaternion to SO(3) log map (axis-angle vector) | [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:109-138]() |
| `quat_box_minus` | `(q1, q2) -> Tensor`: Computes tangent-space relative orientation difference as axis-angle | [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:141-155]() |
| `yaw_quat` | `(quat) -> Tensor`: Extracts heading (yaw-only) component of a quaternion | [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:195-207]() |

Sources: [third_party/reaf_sim/reaf/simulation/torch/_src/common/math.py:15-210]()

---

# Page: MuJoCo Studio Viewer Integration

# MuJoCo Studio Viewer Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy.py](mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy.py)
- [mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy_test.py](mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy_test.py)
- [third_party/reaf_sim/reaf/simulation/torch/viewer/_src/viewer.py](third_party/reaf_sim/reaf/simulation/torch/viewer/_src/viewer.py)
- [third_party/reaf_sim/reaf/simulation/viewer/messages.py](third_party/reaf_sim/reaf/simulation/viewer/messages.py)
- [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py](third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py)
- [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin_test.py](third_party/reaf_sim/reaf/simulation/viewer/sim_plugin_test.py)
- [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py](third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py)
- [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin_test.py](third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin_test.py)

</details>



This section details the MuJoCo Studio Viewer integration within the `reaf-sim` simulation framework and `mujoco_playground`. The integration bridges PyTorch and MuJoCo Warp batched environments with MuJoCo Studio's web or native Dear ImGui graphical user interface, enabling real-time rollouts, interactive metric plotting, live observation inspection via `Image2D`, instruction prompt handling, and RSL-RL policy checkpoint management.

---

## Architecture and Launch Pipeline

The viewer architecture splits responsibilities between simulation-side handlers and viewer-side plugins. The entry point is `launch()` in `third_party/reaf_sim/reaf/simulation/torch/viewer/_src/viewer.py:67-180`, which compiles the MuJoCo model, instantiates the environment backend, sets up the communication bridge, and runs the Studio application loop.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        USER_LAUNCH["LaunchEnvironmentViewer"]
        STEP_EXEC["SimulationStepLoop"]
        UI_INTERACTION["UserInterfaceControl"]
    end

    subgraph "CodeEntitySpace"
        LAUNCH_FN["reaf.simulation.torch.viewer._src.viewer.launch()<br/>viewer.py"]
        SIM_PLUGIN["reaf.simulation.viewer.sim_plugin.SimPlugin<br/>sim_plugin.py"]
        REAF_VIEWER["reaf.simulation.viewer.viewer_plugin.ReafViewerPlugin<br/>viewer_plugin.py"]
        POLICY_PLUGIN["mujoco_playground._src.rl.rsl_rl.viewer.plugins.policy.PolicyPlugin<br/>policy.py"]
        STUDIO_RUN["mujoco.studio.launch_web.run()<br/>viewer.py"]
    end

    USER_LAUNCH --> LAUNCH_FN
    LAUNCH_FN --> SIM_PLUGIN
    LAUNCH_FN --> REAF_VIEWER
    LAUNCH_FN --> POLICY_PLUGIN
    LAUNCH_FN --> STUDIO_RUN
    STEP_EXEC --> SIM_PLUGIN
    UI_INTERACTION --> REAF_VIEWER
    UI_INTERACTION --> POLICY_PLUGIN
```

Sources: [third_party/reaf_sim/reaf/simulation/torch/viewer/_src/viewer.py:67-179]()

---

## Simulation-Side Coordination: `sim_plugin` and Messages

The simulation backend and synchronization logic reside in `third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py` and communicate through typed events defined in `third_party/reaf_sim/reaf/simulation/viewer/messages.py`.

### `SimPlugin` and `SimBackend`

`SimPlugin` inherits from `plugin.SimPlugin` [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:87-97]() and manages stepping a `SimBackend` protocol implementation [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:58-85](). The backend owns the simulation state (JAX or PyTorch/Warp), while the CPU `MjData` mirrors it every iteration [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:87-97]().

Key event handlers within `SimPlugin` include:
*   `on_pre_step()`: Restores the backend model if replaced by a file drop [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:137-145]().
*   `on_reset()`: Flags an environment reset for the next iteration [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:151-155]().
*   `on_single_step()`: Triggers a single environment step while paused [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:157-160]().
*   `on_instruction()`: Forwards text instructions via `InstructionEvent` to instructable environments [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:167-170]().
*   `on_perturb()`: Forwards external force perturbations (`xfrc_applied`) to the backend [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:172-176]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SIM_EVENT["IncomingStudioEvent"]
        TIMESTEP_PUB["PublishTimestep"]
    end

    subgraph "CodeEntitySpace"
        PLUGIN_CLASS["reaf.simulation.viewer.sim_plugin.SimPlugin<br/>sim_plugin.py"]
        BACKEND_PROTO["reaf.simulation.viewer.sim_plugin.SimBackend<br/>reset() / step() / sync_to_viewer()"]
        TIME_MSG["reaf.simulation.viewer.messages.TimestepEvent<br/>messages.py"]
        INST_MSG["reaf.simulation.viewer.messages.InstructionEvent<br/>messages.py"]
    end

    SIM_EVENT --> INST_MSG
    INST_MSG --> PLUGIN_CLASS
    PLUGIN_CLASS --> BACKEND_PROTO
    BACKEND_PROTO --> TIME_MSG
    TIME_MSG --> PLUGIN_CLASS
```

Sources: [third_party/reaf_sim/reaf/simulation/viewer/sim_plugin.py:58-176](), [third_party/reaf_sim/reaf/simulation/viewer/messages.py:22-39]()

---

## Viewer-Side Plugins: `ReafViewerPlugin` and `Image2D`

`ReafViewerPlugin` manages UI elements inside MuJoCo Studio, including the observation inspector, reward plotters, and instruction UI [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:51-198]().

### `Image2D` Observation Inspector

The `Image2D` class handles 2D image textures and sidebar GUI state for visual observations (such as RGB cameras or depth maps) [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:51-64]().

*   `set_images()`: Unwraps outer batch dimensions, converts PyTorch tensors to NumPy arrays, reshapes channels, and scales pixel data to `uint8` format [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:65-97]().
*   `update()`: Uploads dirty textures to the viewer graphics context [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:98-117]().
*   `build_gui()`: Renders a Dear ImGui sidebar window (`Inspector`) containing collapsible tree nodes with scale sliders and rendered image streams [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:119-160]().

### Reward Plots

`ReafViewerPlugin` incorporates ImPlot line charts to visualize reward terms in real time [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:38-47](). Helper functions such as `_flatten_reward_tree()` and `reward_spec_legends()` parse nested reward dictionaries and vector specs into flattened plot legends (e.g., `terms/height` or `terms/weighted/height`) [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:162-198]().

Sources: [third_party/reaf_sim/reaf/simulation/viewer/viewer_plugin.py:51-198]()

---

## Policy Viewer Plugin for Interactive Rollouts

For reinforcement learning evaluations using RSL-RL policies, `mujoco_playground` provides the `PolicyPlugin` class [mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy.py:33-35]().

### `PolicyPlugin` Implementation

`PolicyPlugin` extends `plugin.ViewerPlugin` and coordinates policy stochasticity and checkpoint loading directly inside the MuJoCo Studio UI [mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy.py:33-35]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        USER_TOGGLE["ToggleStochasticity"]
        CHECKPOINT_SELECT["SelectCheckpointFile"]
    end

    subgraph "CodeEntitySpace"
        POLICY_PLUGIN_CLS["mujoco_playground._src.rl.rsl_rl.viewer.plugins.policy.PolicyPlugin<br/>policy.py"]
        CUSTOM_FORWARD["custom_forward()<br/>stochastic_output keyword"]
        CHECKPOINT_SCAN["checkpoint.get_checkpoints()<br/>checkpoint.py"]
        IMGUI_UI["Imgui.Combo / Checkbox<br/>Dear ImGui UI"]
    end

    USER_TOGGLE --> IMGUI_UI
    CHECKPOINT_SELECT --> IMGUI_UI
    IMGUI_UI --> POLICY_PLUGIN_CLS
    POLICY_PLUGIN_CLS --> CUSTOM_FORWARD
    POLICY_PLUGIN_CLS --> CHECKPOINT_SCAN
```

*   **Stochasticity Wrapper**: Intercepts the policy forward pass to inject the `stochastic_output` flag controlled by a Dear ImGui checkbox [mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy.py:62-69]().
*   **Checkpoint Scanner**: Scans directory paths for `.pt` checkpoint files, populating a dropdown combo box for interactive hot-swapping during visualization [mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy.py:51-87]().

Sources: [mujoco_playground/_src/rl/rsl_rl/viewer/plugins/policy.py:33-157]()

---

# Page: Robots and Hardware Integration

# Robots and Hardware Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/robots.rst](mujoco_playground/docs/robots.rst)
- [mujoco_playground/robots/yam/sim/constant.py](mujoco_playground/robots/yam/sim/constant.py)
- [mujoco_playground/robots/yam/sim/scene.py](mujoco_playground/robots/yam/sim/scene.py)
- [mujoco_playground/robots/yam/sim/scene_test.py](mujoco_playground/robots/yam/sim/scene_test.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py](mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py)
- [third_party/reaf_sim/README.md](third_party/reaf_sim/README.md)
- [third_party/reaf_sim/docs/index.rst](third_party/reaf_sim/docs/index.rst)

</details>



This page provides an overview of the supported robotic platforms in `mujoco_playground` (including the SO-101, I2RT YAM, Trossen WXAI, and Unitree G1) and details how simulation definitions mirror physical hardware drivers to enable robust sim-to-real transfer. 

For deep technical details, configuration files, and implementation specifics, refer to the child pages:
- [Simulated Robot Definitions](#3.1)
- [Real Hardware Drivers and Calibration](#3.2)
- [Episode Logging and Rerun Visualization](#3.3)

Sources: `mujoco_playground/docs/robots.rst`(), `third_party/reaf_sim/README.md`()

---

## Supported Robots Overview

`mujoco_playground` supports multiple robotic architectures spanning tabletop manipulation arms and full humanoid systems. Each robot package under `mujoco_playground/robots/<robot>/` provides a simulation package (`sim/`) and, where applicable, a hardware driver package (`real/`) that share consistent joint naming conventions, actuator parameters, and control interfaces.

```mermaid
graph TD
    sub5["Robots and Hardware Integration"] --> R1["SO-101 Arm\nmujoco_playground/robots/so101"]
    sub5 --> R2["I2RT YAM Pro\nmujoco_playground/robots/yam"]
    sub5 --> R3["Trossen WXAI\nmujoco_playground/robots/trossen_wxai"]
    sub5 --> R4["Unitree G1\nmujoco_playground/robots/unitree_g1"]

    R1 --> S1["sim/ (SO101Follower)"]
    R1 --> Real1["real/ (Feetech bus)"]

    R2 --> S2["sim/ (YamFollower)"]
    R2 --> Real2["real/ (I2RT/gs_usb CAN)"]

    R3 --> S3["sim/ (WXAI Scene)"]
    R4 --> S4["sim/ (G1 Humanoid)"]
```
Sources: `mujoco_playground/docs/robots.rst`(), `mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py`()

The supported platforms include:
- **SO-101** (`robots/so101`): A 5-DoF plus gripper follower and leader arm setup equipped with a wrist camera, driven via Feetech serial buses.
- **I2RT YAM Pro** (`robots/yam`): A 6-DoF plus gripper industrial tabletop arm communicating over CAN (`gs_usb`) using I2RT SDK protocols.
- **Trossen WXAI** (`robots/trossen_wxai`): A 6-DoF plus gripper tabletop manipulation arm configured for simulation-based policy training.
- **Unitree G1** (`robots/unitree_g1`): A 29-DoF humanoid robot utilized primarily for whole-body motion tracking tasks in simulation.

Sources: `mujoco_playground/docs/robots.rst`(), `mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py`()

---

## Mirroring Simulation and Real Hardware Drivers

To achieve zero-shot sim-to-real deployment, simulation definitions are structured to mirror physical hardware characteristics. The `DeviceLayer` abstraction layer provided by `reaf-sim` wraps the MuJoCo simulation state to match the exact interfaces presented by real physical drivers.

```mermaid
graph LR
    subgraph "Simulation Space"
        SModel["MjSpec / MjModel\nmujoco_playground/robots/yam/sim/scene.py"]
        SimDev["ActuatorDevice\nthird_party/reaf_sim"]
    end

    subgraph "Hardware Abstraction"
        DL["DeviceLayer\nthird_party/reaf_sim"]
    end

    subgraph "Real Hardware"
        Driver["Hardware Driver SDK\nmujoco_playground/robots/yam/real/"]
        Bus["Physical Bus / CAN / USB"]
    end

    SModel --> SimDev
    SimDev --> DL
    Driver --> DL
    Driver --> Bus
```
Sources: `third_party/reaf_sim/README.md`(), `mujoco_playground/robots/yam/sim/scene.py`()

Physical parameters such as reflected rotor inertia (`ARMATURE`), Coulomb friction (`FRICTIONLOSS`), position servo stiffness (`STIFFNESS`), and damping (`DAMPING`) are identified on physical hardware and injected directly into the MuJoCo model definitions. For example, the YAM Pro simulation configuration overrides default Menagerie parameters with values identified from closed-loop hardware tests.

Sources: `mujoco_playground/robots/yam/sim/constant.py`(), `mujoco_playground/robots/yam/sim/scene.py`()

---

## Child Pages

For detailed documentation on specific subsystems, consult the following child pages:

1. **[Simulated Robot Definitions](#3.1)** — Covers `robots/*/sim` packages, scene builders, constants, and device maps for SO-101, YAM, Trossen WXAI, and G1, along with asset loading via `mujoco_playground.asset` and `_src/sim/asset_loader.py`.
2. **[Real Hardware Drivers and Calibration](#3.2)** — Covers `robots/*/real` drivers (Feetech bus for SO-101, I2RT/gs_usb CAN for YAM), hardware discovery utilities (`find_port`, `find_opencv_camera`, `get_ports`), and `.local` JSON calibration files.
3. **[Episode Logging and Rerun Visualization](#3.3)** — Covers MCAP episodic logging via the `safari-sdk`, trajectory replay in Rerun using `mujoco_playground.real.view_log`, and common utilities in `_src/real/common`.

Sources: `mujoco_playground/docs/robots.rst`(), `mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py`()

---

# Page: Simulated Robot Definitions

# Simulated Robot Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/benchmark.py](mujoco_playground/_src/benchmark.py)
- [mujoco_playground/_src/rl/env_registry_test.py](mujoco_playground/_src/rl/env_registry_test.py)
- [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper_test.py](mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper_test.py)
- [mujoco_playground/_src/sim/asset_loader.py](mujoco_playground/_src/sim/asset_loader.py)
- [mujoco_playground/_src/sim/asset_test.py](mujoco_playground/_src/sim/asset_test.py)
- [mujoco_playground/_src/xpu.py](mujoco_playground/_src/xpu.py)
- [mujoco_playground/_src/xpu_test.py](mujoco_playground/_src/xpu_test.py)
- [mujoco_playground/robots/so101/sim/device.py](mujoco_playground/robots/so101/sim/device.py)
- [mujoco_playground/robots/trossen_wxai/sim/scene.py](mujoco_playground/robots/trossen_wxai/sim/scene.py)
- [mujoco_playground/robots/trossen_wxai/sim/scene_test.py](mujoco_playground/robots/trossen_wxai/sim/scene_test.py)
- [mujoco_playground/robots/yam/sim/constant.py](mujoco_playground/robots/yam/sim/constant.py)
- [mujoco_playground/robots/yam/sim/device.py](mujoco_playground/robots/yam/sim/device.py)
- [mujoco_playground/robots/yam/sim/scene.py](mujoco_playground/robots/yam/sim/scene.py)
- [mujoco_playground/robots/yam/sim/scene_test.py](mujoco_playground/robots/yam/sim/scene_test.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py](mujoco_playground/tasks/agentic/tabletop_v0/embodiment.py)
- [mujoco_playground/tasks/whole_body/tracking/motion_command.py](mujoco_playground/tasks/whole_body/tracking/motion_command.py)

</details>



## Purpose and Scope
This page details the simulated robot definitions within mujoco_playground, focusing on the `robots/*/sim` packages. These packages provide scene builders, physical constants, identified dynamics, and device adapters for supported robotic platforms (SO-101, I2RT YAM, Trossen WXAI, and G1). Additionally, this page covers asset loading infrastructure via `asset.py` and `_src/sim/asset_loader.py` for fetching and caching robot models (including sparse checkouts from remote repositories).

---

## 1. Asset Loading Infrastructure (`asset.py` and `_src/sim/asset_loader.py`)

The asset system resolves model definitions through URI schemes (`local`, `github`, `runfile`, `mjz`) and manages asynchronous retrieval, caching, and sparse Git checkouts for models stored in external repositories like `mujoco_menagerie` or `aloha_sim`.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        URI["GitHub Menagerie URI"]
        LocalFile["Local XML Path"]
    end

    subgraph CodeEntity["Code Entity Space"]
        Get["asset.get(uri)"]
        Parse["asset._parse_source(uri)"]
        GitLoader["asset_loader.get_from_git()"]
        Checkout["asset_loader._sparse_checkout()"]
        Future["AssetFuture"]
    end

    URI --> Get
    LocalFile --> Get
    Get --> Parse
    Parse -->|github source| GitLoader
    GitLoader --> Future
    Future --> Checkout
    Checkout -->|"git clone --filter=blob:none"| LocalCache["local_dir() / safe_repo_name"]
```
Sources: [mujoco_playground/_src/sim/asset_loader.py:30-150](), [mujoco_playground/_src/sim/asset_test.py:40-145]()

The `AssetFuture` class provides a handle for asynchronous asset acquisition, allowing callers to inspect local paths without blocking or synchronize via `.wait()` or context management [mujoco_playground/_src/sim/asset_loader.py:30-59](). The `_sparse_checkout` function coordinates file locking via `fcntl.flock` and executes selective `git sparse-checkout` commands to minimize disk usage and download overhead [mujoco_playground/_src/sim/asset_loader.py:60-123]().

Sources: [mujoco_playground/_src/sim/asset_loader.py:30-123](), [mujoco_playground/_src/sim/asset_test.py:171-211]()

---

## 2. Robot Simulation Packages (`robots/*/sim`)

Each robot integration provides a `sim` package containing a `scene.py` for building `mujoco.MjSpec` configurations, a `constant.py` defining identified joint dynamics, stiffness, damping, and armature, and a `device.py` implementing the REAF `Device` interface.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        YAMSim["YAM Single Arm Sim"]
        SO101Sim["SO-101 Follower Arm Sim"]
        WXAISim["Trossen WXAI Biarm Sim"]
    end

    subgraph CodeEntity["Code Entity Space"]
        YamScene["yam_aloha_table() (scene.py)"]
        YamDev["YamFollower (device.py)"]
        SO101Dev["SO101Follower (device.py)"]
        WXAIScene["trossen_wxai_biarm_table() (scene.py)"]
        Constants["constant.STIFFNESS & DAMPING"]
    end

    YAMSim --> YamScene
    YAMSim --> YamDev
    SO101Sim --> SO101Dev
    WXAISim --> WXAIScene
    YamScene --> Constants
    WXAIScene --> Constants
```
Sources: [mujoco_playground/robots/yam/sim/scene.py:49-116](), [mujoco_playground/robots/yam/sim/device.py:38-188](), [mujoco_playground/robots/so101/sim/device.py:40-188](), [mujoco_playground/robots/trossen_wxai/sim/scene.py:30-131]()

### 2.1 SO-101 Simulation Package
The SO-101 simulation defines `SO101Follower`, which implements the REAF `Device` interface and mirrors the real hardware communication protocol [mujoco_playground/robots/so101/sim/device.py:40-188](). It manages:
- `substep_commands_spec()`: Exposes bounded position commands for arm joints and normalized 0-100 ranges for the gripper [mujoco_playground/robots/so101/sim/device.py:88-108]().
- `substep_measurements_spec()` & `get_measurements()`: Extracts joint positions from `simulator.data.qpos` using pre-resolved index tensors `_qpos_ids`, scaling the gripper back to percentage units and attaching command timestamps (`time.time_ns()`) [mujoco_playground/robots/so101/sim/device.py:111-162]().
- `follower_device_config()`: Assembles the environment configuration, wiring `SO101Follower` and `MujocoCameraDevice` for the wrist camera [mujoco_playground/robots/so101/sim/device.py:164-188]().

Sources: [mujoco_playground/robots/so101/sim/device.py:40-188]()

### 2.2 I2RT YAM Simulation Package
The YAM simulation package (`robots/yam/sim/`) provides identified dynamics and scene builders:
- `constant.py`: Specifies identified armatures (`ARMATURE`), Coulomb friction (`FRICTIONLOSS`), position actuator stiffness (`STIFFNESS`), and damping (`DAMPING`) derived from real hardware data collected at 50Hz [mujoco_playground/robots/yam/sim/constant.py:38-76]().
- `scene.py`: Implements `yam_linear_4310()` and `yam_aloha_table()`, loading the Menagerie XML, renaming unnamed geoms, and configuring actuator gain and bias parameters (`gainprm`, `biasprm`) [mujoco_playground/robots/yam/sim/scene.py:34-116]().
- `device.py`: Implements `YamFollower`, mapping normalized gripper commands across squeeze ranges and synchronizing measurement keys with `robots/yam/real/constant.py` [mujoco_playground/robots/yam/sim/device.py:38-171]().

Sources: [mujoco_playground/robots/yam/sim/constant.py:38-124](), [mujoco_playground/robots/yam/sim/scene.py:34-120](), [mujoco_playground/robots/yam/sim/device.py:38-188]()

### 2.3 Trossen WXAI Bimanual Simulation Package
The Trossen WXAI package (`robots/trossen_wxai/sim/`) defines bimanual arm configurations:
- `scene.py`: Implements `trossen_wxai_biarm_plane()` and `trossen_wxai_biarm_table()`, attaching the follower biarm model to an Aloha table, inserting overhead and worm's-eye D405 cameras with specific focal lengths and resolutions, and adding directional side fill lights [mujoco_playground/robots/trossen_wxai/sim/scene.py:30-131]().
- Actuator Configuration: `_position_actuators` configures joint damping, affine bias parameters (`biasprm`), and force/control ranges from `constant.py` [mujoco_playground/robots/trossen_wxai/sim/scene.py:30-60]().

Sources: [mujoco_playground/robots/trossen_wxai/sim/scene.py:30-131](), [mujoco_playground/robots/trossen_wxai/sim/scene_test.py:21-75]()

---

## 3. Protocol Compatibility and Device Wrappers

Simulated devices in `robots/*/sim/device.py` are explicitly designed to share exact measurement and command key namespaces with their corresponding hardware drivers under `robots/*/real/`. This substitution symmetry enables zero-code-change transitions between simulation training environments and real-world deployment scripts.

During simulation execution, `set_substep_commands()` transforms high-level goals into raw MuJoCo control inputs (`simulator.data.ctrl`), while `get_measurements()` packages simulation state tensors into dictionaries matching the real sensor bus specifications.

Sources: [mujoco_playground/robots/yam/sim/device.py:38-171](), [mujoco_playground/robots/so101/sim/device.py:40-162]()

---

# Page: Real Hardware Drivers and Calibration

# Real Hardware Drivers and Calibration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/rl/rsl_rl/cpu_train_test.py](mujoco_playground/rl/rsl_rl/cpu_train_test.py)
- [mujoco_playground/rl/rsl_rl/train_test.py](mujoco_playground/rl/rsl_rl/train_test.py)
- [mujoco_playground/robots/so101/real/README.md](mujoco_playground/robots/so101/real/README.md)
- [mujoco_playground/robots/yam/real/README.md](mujoco_playground/robots/yam/real/README.md)
- [mujoco_playground/robots/yam/real/device.py](mujoco_playground/robots/yam/real/device.py)
- [mujoco_playground/robots/yam/real/device_test.py](mujoco_playground/robots/yam/real/device_test.py)
- [mujoco_playground/robots/yam/real/gs_usb_darwin.py](mujoco_playground/robots/yam/real/gs_usb_darwin.py)
- [mujoco_playground/robots/yam/real/gs_usb_darwin_test.py](mujoco_playground/robots/yam/real/gs_usb_darwin_test.py)
- [mujoco_playground/tasks/sysid/yam/README.md](mujoco_playground/tasks/sysid/yam/README.md)

</details>



## Purpose and Scope
This page covers the real-hardware integration layer of MuJoCo Playground, focusing on physical drivers, hardware discovery scripts, and local calibration procedures for supported robots (`SO-101` and `I2RT YAM`). Hardware SDK dependencies are structured as optional extras (`so101`, `yam`) to keep simulation-only environments lightweight.

---

## 1. Hardware Discovery and Configuration Utilities
Physical hardware discovery relies on machine-local enumeration utilities that identify serial ports for robot arms and video devices for wrist cameras, persisting selections into gitignored `.local/` JSON configuration files.

The SO-101 and YAM packages provide command-line utilities to scan and interactively identify hardware components:
- Arm serial port discovery via `mujoco_playground/robots/so101/real/README.md:16-21` (`mujoco_playground.robots.so101.real.get_ports --identify`).
- Camera enumeration via `mujoco_playground/robots/so101/real/README.md:22-30` (`mujoco_playground.robots.so101.real.get_cameras --identify` and `mujoco_playground/robots/yam/real/README.md:41-46`).

```mermaid
title "Hardware Discovery and Configuration Data Flow"
graph TD
    subgraph "Discovery Utilities"
        A["get_ports.py"]
        B["get_cameras.py"]
        C["get_calibration.py"]
    end
    subgraph "Hardware Endpoints"
        D["USB Serial Arms"]
        E["UVC Web Cameras / RealSense"]
        F["Feetech / Damiao Servos"]
    end
    subgraph "Local Storage"
        G[".local/so101_calibration.json"]
        H[".local/yam_cameras.json"]
    end
    D -->|"USB Serial Number"| A
    E -->|"Video Capture Stream"| B
    A --> G
    B --> H
    C -->|"Middle Pose Ticks"| G
```
Sources: `mujoco_playground/robots/so101/real/README.md:16-114](), `mujoco_playground/robots/yam/real/README.md:41-46`()

---

## 2. SO-101 Feetech Driver and Calibration
The SO-101 follower and leader arms communicate over a Feetech serial bus using the `lerobot[feetech]` driver stack. 

### Calibration Procedure
Raw Feetech encoders utilize arbitrary zeros determined by servo horn assembly. Calibration captures the raw encoder tick corresponding to a standardized **middle pose** (pan centered, upper arm vertical, elbow bent 90°, forearm level, wrist straight, and grippers vertical with the camera on the left) as documented in `mujoco_playground/robots/so101/real/README.md:56-91`().

1. **Middle Pose Capture**: `mujoco_playground/robots/so101/real/get_calibration` records the baseline encoder tick per joint [mujoco_playground/robots/so101/real/README.md:59-80]().
2. **Range of Motion**: All joints except continuous `wrist_roll` are swept through their full mechanical limits to establish position safety bounds [mujoco_playground/robots/so101/real/README.md:102-107]().
3. **Storage**: Calibration parameters are saved locally in `.local/so101_calibration.json` keyed by the arm's stable USB serial number [mujoco_playground/robots/so101/real/README.md:109-114]().

```mermaid
title "SO-101 Driver and Calibration Architecture"
graph TD
    subgraph "Code Entity Space"
        S1["mujoco_playground.robots.so101.real.get_calibration"]
        S2["mujoco_playground.robots.so101.real.get_ports"]
        S3["mujoco_playground.robots.so101.real.get_cameras"]
    end
    subgraph "Physical Hardware Layer"
        H1["Feetech Serial Bus"]
        H2["Leader Arm"]
        H3["Follower Arm"]
        H4["Wrist Camera"]
    end
    subgraph "Storage Layer"
        L1[".local/so101_calibration.json"]
        L2[".local/so101_ports.json"]
    end
    S1 -->|"Encoders & Limits"| L1
    S2 -->|"USB Serial IDs"| L2
    H2 --> H1
    H3 --> H1
    H1 --> S1
    H4 --> S3
```
Sources: `mujoco_playground/robots/so101/real/README.md:1-125]()

---

## 3. YAM I2RT SDK and CAN Transport Stack
The I2RT YAM Pro arm runs a 250 Hz control loop over a CAN bus utilizing Damiao motors in MIT mode (DM4340 on joints 1–3, DM4310 on joints 4–6 and the linear gripper) [mujoco_playground/robots/yam/real/README.md:6-14]().

### REAF Device Wrapper (`YamFollowerDevice`)
The YAM follower arm is wrapped as a REAF `Device` via `mujoco_playground/robots/yam/real/device.py` [mujoco_playground/robots/yam/real/device.py:108-164](). 
- **Measurements**: Reads joint positions from `robot.get_joint_pos()` and formats them with canonical position keys and timestamps [mujoco_playground/robots/yam/real/device.py:90-96](), [mujoco_playground/robots/yam/real/device.py:121-150]().
- **Commands**: Clamps target positions against `JOINT_BOUNDS` and sends them via `robot.command_joint_pos()` [mujoco_playground/robots/yam/real/device.py:99-106](), [mujoco_playground/robots/yam/real/device.py:153-160]().

### Cross-Platform CAN Transport (`gs_usb_darwin.py`)
While Linux systems rely on the kernel's SocketCAN interface (`can0`) [mujoco_playground/robots/yam/real/README.md:18-27](), macOS requires user-space libusb access to candleLight / `gs_usb` USB-CAN adapters [mujoco_playground/robots/yam/real/gs_usb_darwin.py:15-35](). 
- `gs_usb_darwin.open_bus` overrides default `python-can` initialization behaviors by avoiding destructive USB resets (`USBDeviceReEnumerate`) and filtering bulk IN local loopback echoes [mujoco_playground/robots/yam/real/gs_usb_darwin.py:95-156]().
- Background threads drain unconsumed frame buffers to maintain high-frequency SDK synchronization [mujoco_playground/robots/yam/real/gs_usb_darwin.py:111-175]().

Sources: `mujoco_playground/robots/yam/real/device.py:1-228](), `mujoco_playground/robots/yam/real/gs_usb_darwin.py:1-256](), `mujoco_playground/robots/yam/real/README.md:1-54`()

---

## 4. Local Configuration and .local Storage
All machine-specific hardware descriptors, serial mappings, and calibration metrics are isolated inside the `.local/` directory:
- `.local/so101_calibration.json`: Joint tick offsets and motion boundaries for SO-101 [mujoco_playground/robots/so101/real/README.md:109-114]().
- `.local/yam_cameras.json`: Selected video device paths for the Intel RealSense wrist camera [mujoco_playground/robots/yam/real/README.md:41-46]().
- `.local/yam_sysid_logs/`: Time-series rollout logs generated during system identification procedures (`mujoco_playground/tasks/sysid/yam`) [mujoco_playground/tasks/sysid/yam/README.md:47-49]().

Sources: `mujoco_playground/robots/so101/real/README.md:109-114](), `mujoco_playground/robots/yam/real/README.md:41-46](), `mujoco_playground/tasks/sysid/yam/README.md:47-49`()

---

# Page: Episode Logging and Rerun Visualization

# Episode Logging and Rerun Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/real/common/view_log.py](mujoco_playground/_src/real/common/view_log.py)
- [mujoco_playground/_src/real/common/view_log_test.py](mujoco_playground/_src/real/common/view_log_test.py)
- [mujoco_playground/real/__init__.py](mujoco_playground/real/__init__.py)
- [mujoco_playground/tasks/teleop/so101/env.py](mujoco_playground/tasks/teleop/so101/env.py)
- [mujoco_playground/tasks/teleop/so101/runloop_operations.py](mujoco_playground/tasks/teleop/so101/runloop_operations.py)
- [mujoco_playground/tasks/teleop/so101/teleop.py](mujoco_playground/tasks/teleop/so101/teleop.py)

</details>



## Purpose and Scope
This section covers the episode logging and visualization infrastructure used in `mujoco_playground` for real-hardware deployment and teleoperation sessions. It details how episodic data (observations, actions, policy outputs, and video frames) is serialized into MCAP files using the `safari-sdk` integration via `mujoco_playground._src.real.common.logger` [mujoco_playground/real/__init__.py:27](), how the runloop drives interaction and trial annotation (`mujoco_playground.tasks.teleop.so101.teleop` [mujoco_playground/tasks/teleop/so101/teleop.py:1](), `mujoco_playground.tasks.teleop.so101.runloop_operations` [mujoco_playground/tasks/teleop/so101/runloop_operations.py:1]()), and how recorded sessions are replayed and inspected interactively using the Rerun visualization tool via `mujoco_playground._src.real.common.view_log` [mujoco_playground/_src/real/common/view_log.py:15]().

Sources:
- `mujoco_playground/real/__init__.py:1-29`
- `mujoco_playground/tasks/teleop/so101/teleop.py:1-45`
- `mujoco_playground/tasks/teleop/so101/runloop_operations.py:1-28`
- `mujoco_playground/_src/real/common/view_log.py:1-20`

---

## MCAP Episodic Logging Architecture
Episodic logging in real-hardware workflows relies on `real.create_logger` [mujoco_playground/real/__init__.py:27](), which hooks into the execution loop to write structured trajectory data into MCAP container files. The logger captures time steps, action specifications, policy auxiliary outputs, and camera frames.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        Environment["Environment Step"]
        LeaderAgent["Leader Agent Policy"]
        FootPedal["Foot Pedal Protocol"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        EnvTimeStep["dm_env.TimeStep"] --> CreateLogger["mujoco_playground._src.real.common.logger.create_logger"]
        LeaderAgent --> PolicySpec["policy_extra_spec"] --> CreateLogger
        FootPedal --> OutcomeFn["outcome=lambda: pedal_operations.outcome"] --> CreateLogger
        CreateLogger --> McapOutput["MCAP Episode File (.mcap)"]
    end

    Environment --> EnvTimeStep

    style NaturalLanguage fill:#f9f9f9,stroke:#333,stroke-width:1px
    style CodeEntitySpace fill:#f9f9f9,stroke:#333,stroke-width:1px
```

*Diagram 1: Bridging natural language interaction protocols to `create_logger` data structures.*

Sources:
- `mujoco_playground/tasks/teleop/so101/teleop.py:99-122`
- `mujoco_playground/real/__init__.py:27`

---

## Teleoperation Runloop and Trial Control
During teleoperation sessions (e.g., SO-101 leader-follower setup), runloop operations manage the state machine of each episode, including homing routines, rate limiting, and trial outcomes triggered by input devices such as `KeyboardFootPedal` [mujoco_playground/real/__init__.py:23]().

```mermaid
graph TD
    subgraph CodeSpace["Code Entity Space"]
        MainEntry["mujoco_playground.tasks.teleop.so101.teleop.main"] --> LeaderReset["mujoco_playground.tasks.teleop.so101.runloop_operations.LeaderResetOperation"]
        MainEntry --> FootPedalOp["mujoco_playground.tasks.teleop.so101.runloop_operations.FootPedalOperation"]
        MainEntry --> CreateLog["_create_logger"]
        FootPedalOp --> InspectTimeStep["inspect_timestep()"]
        InspectTimeStep --> TerminateCheck["reaf.common.external_signal_termination_checker"]
    end

    style CodeSpace fill:#f9f9f9,stroke:#333,stroke-width:1px
```

*Diagram 2: Runloop execution flow and episode termination logic.*

The `FootPedalOperation` class [mujoco_playground/tasks/teleop/so101/runloop_operations.py:40-92]() maps keyboard inputs to trial outcomes (`failure`, `invalid`, or `success`) which are then attached to the episode logs.

Sources:
- `mujoco_playground/tasks/teleop/so101/teleop.py:140-190`
- `mujoco_playground/tasks/teleop/so101/runloop_operations.py:29-92`
- `mujoco_playground/real/__init__.py:22-23`

---

## Rerun Visualization and Log Replay
Logged MCAP files can be replayed and visualized in Rerun using `mujoco_playground.real.view_log` [mujoco_playground/_src/real/common/view_log.py:15](). The viewer extracts feature schemas from the session protocol metadata and dynamically routes features to appropriate views (time series plots, spatial 2D views for images, and text documents).

```mermaid
graph TD
    subgraph ReplayPipeline["Replay and Visualization Pipeline"]
        FindEp["mujoco_playground._src.real.common.view_log.latest_episode"] --> ReadProto["mujoco_playground._src.real.common.view_log.session_info"]
        ReadProto --> ViewTypeEval["mujoco_playground._src.real.common.view_log.view_type"]
        ViewTypeEval -->|Image| ImgProc["mujoco_playground._src.real.common.view_log.newest_frame"]
        ViewTypeEval -->|Plot/Text| LogFeat["mujoco_playground._src.real.common.view_log.log_feature"]
        ImgProc --> LogFeat
        LogFeat --> RerunServer["Rerun Viewer (rr.log)"]
    end

    style ReplayPipeline fill:#f9f9f9,stroke:#333,stroke-width:1px
```

*Diagram 3: Data flow for log replay and feature routing in Rerun.*

### Key Functions in `view_log.py`
- `latest_episode()`: Scans the local directory [mujoco_playground/_src/real/common/view_log.py:57-70]() recursively for `.mcap` files and identifies the most recent file based on file modification time.
- `session_info()`: Reads session protobuf data [mujoco_playground/_src/real/common/view_log.py:73-99]() via `safari_sdk` utilities to determine task identifier and feature tensor shapes.
- `view_type()`: Determines whether a logged feature should be rendered as an `image`, `text`, or `plot` [mujoco_playground/_src/real/common/view_log.py:101-111]based on its dimensionality and magic bytes.
- `newest_frame()`: Processes stacked or raw image observations [mujoco_playground/_src/real/common/view_log.py:114-130] into HWC `uint8` numpy arrays suitable for Rerun logging.

Sources:
- `mujoco_playground/_src/real/common/view_log.py:34-190`

---

## Testing and Validation
The logging and viewing infrastructure is backed by unit tests located in `mujoco_playground/_src/real/common/view_log_test.py` [mujoco_playground/_src/real/common/view_log_test.py:15](). These tests validate:
- Finding the correct recent episode file regardless of alphabetical ordering [mujoco_playground/_src/real/common/view_log_test.py:63-70] via `LatestEpisodeTest`.
- Correct classification of feature views (images, text documents, scalar plots) via `ViewTypeTest` [mujoco_playground/_src/real/common/view_log_test.py:76-107].
- Proper conversion and tensor reshaping of image frames via `NewestFrameTest` [mujoco_playground/_src/real/common/view_log_test.py:109-125].

Sources:
- `mujoco_playground/_src/real/common/view_log_test.py:1-128`

---

# Page: Task Suite

# Task Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/agentic.rst](mujoco_playground/docs/agentic.rst)
- [mujoco_playground/docs/rl_training.rst](mujoco_playground/docs/rl_training.rst)
- [mujoco_playground/docs/sysid.rst](mujoco_playground/docs/sysid.rst)
- [mujoco_playground/docs/teleop.rst](mujoco_playground/docs/teleop.rst)
- [mujoco_playground/tasks/agentic/tabletop_v0/README.md](mujoco_playground/tasks/agentic/tabletop_v0/README.md)
- [mujoco_playground/tasks/sysid/so101/README.md](mujoco_playground/tasks/sysid/so101/README.md)
- [mujoco_playground/tasks/teleop/so101/README.md](mujoco_playground/tasks/teleop/so101/README.md)
- [mujoco_playground/tasks/whole_body/tracking/README.md](mujoco_playground/tasks/whole_body/tracking/README.md)

</details>



The `mujoco_playground/tasks` package houses the core application suites built on top of the REAF simulation framework (`reaf-sim`) and PyTorch. It spans reinforcement learning tasks (such as pick-and-place manipulation and humanoid motion tracking), interactive teleoperation collection loops, VLM-driven agentic tabletop harnesses, and system identification pipelines designed to bridge the sim-to-real gap. 

For detailed technical specifications, base classes, reward formulations, and per-task implementations, refer to the child pages:
- [Manipulation: Pick Cube](#4.1)
- [Whole-Body Motion Tracking](#4.2)
- [Agentic Tabletop Manipulation](#4.3)
- [Teleoperation](#4.4)
- [System Identification](#4.5)

```mermaid
graph TB
    subgraph "Task Suite Architecture [mujoco_playground/tasks]"
        MANIP["pick_cube<br/>mujoco_playground/tasks/manipulation/pick_cube"]
        TRACK["tracking<br/>mujoco_playground/tasks/whole_body/tracking"]
        AGENT["tabletop_v0<br/>mujoco_playground/tasks/agentic/tabletop_v0"]
        TELEOP["so101 teleop<br/>mujoco_playground/tasks/teleop/so101"]
        SYSID["sysid<br/>mujoco_playground/tasks/sysid"]
    end

    subgraph "Core Execution Targets"
        RL["RSL-RL PPO Train/Play<br/>mujoco_playground/rl/rsl_rl"]
        HTTP["VLM Agent HTTP Bridge<br/>tabletop_v0/run.py"]
        MCAP["MCAP Episodic Logging<br/>safari-sdk"]
        OPT["Mujoco Sysid Toolbox<br/>mujoco.sysid"]
    end

    MANIP --> RL
    TRACK --> RL
    AGENT --> HTTP
    TELEOP --> MCAP
    SYSID --> OPT
```

Sources: [mujoco_playground/tasks/agentic/tabletop_v0/README.md:1-25](), [mujoco_playground/tasks/teleop/so101/README.md:83-95](), [mujoco_playground/tasks/whole_body/tracking/README.md:44-55]()

## 4.1. Manipulation: Pick Cube

The `pick_cube` task family implements standard pick-and-lift manipulation workflows across multiple robotic embodiments, including the SO-101 arm (state and vision variants) and the Trossen WXAI arm [mujoco_playground/docs/rl_training.rst:23-28](). These tasks share core task and Markov Decision Process (MDP) modules while providing specialized observation groups, reward shaping terms, and success criteria tailored for reinforcement learning training via RSL-RL.

For detailed information on shared MDP structures, observation configurations, and per-robot variants, see [Manipulation: Pick Cube](#4.1).

Sources: [mujoco_playground/docs/rl_training.rst:23-28]()

## 4.2. Whole-Body Motion Tracking

The whole-body motion tracking suite implements `BeyondMimic`-style motion tracking for humanoid platforms such as the Unitree G1 [mujoco_playground/tasks/whole_body/tracking/README.md:1-5](). This suite manages reference motion trajectory datasets (`.npz` files converted from retargeted motion capture CSVs), specialized MDP tracking rewards, ghost visualization plugins for the simulation viewer, and distributed training configurations [mujoco_playground/tasks/whole_body/tracking/README.md:10-43]().

For detailed information on dataset handling, MDP terms, and task configurations, see [Whole-Body Motion Tracking](#4.2).

Sources: [mujoco_playground/tasks/whole_body/tracking/README.md:1-43](), [mujoco_playground/docs/rl_training.rst:29-31]()

## 4.3. Agentic Tabletop Manipulation

The `tasks/agentic/tabletop_v0` harness enables vision-language models (VLMs) to control tabletop robotic arms in simulation (`--mode=sim`) or on physical hardware (`--mode=real`) [mujoco_playground/tasks/agentic/tabletop_v0/README.md:1-22](). The local HTTP bridge serves observation states (`obs.json`) and annotated wrist camera frames (`wrist_cam.png`) while executing VLM-generated Python execution plans using high-level inverse kinematics (IK) primitives (`look_at`, `grasp`, `place`, `goto`, `move_by`, `move_until_contact`, `sweep`) [mujoco_playground/docs/agentic.rst:4-10]().

For detailed specifications on the VLM agent loop, embodiment abstractions, IK controller, calibration routines, and run entrypoints, see [Agentic Tabletop Manipulation](#4.3).

```mermaid
graph LR
    subgraph "Natural Language & VLM Space"
        PROMPT["AGENT_PROMPT.md<br/>VLM Task Prompt"]
        VLM["Vision-Language Model<br/>Gemini / External API"]
    end

    subgraph "Code Entity Space [mujoco_playground/tasks/agentic/tabletop_v0]"
        BRIDGE["run.py<br/>HTTP Server Bridge"]
        OBS["obs.json + wrist_cam.png<br/>State & Annotated Image"]
        PLAN["POST /plan<br/>Python Execution Plan"]
        IK["embodiment.py + IK Controller<br/>Primitive Execution"]
    end

    PROMPT --> VLM
    VLM -->|Requests| BRIDGE
    BRIDGE --> OBS
    OBS --> VLM
    VLM -->|Replies| PLAN
    PLAN -->|Executes via exec| IK
```

Sources: [mujoco_playground/tasks/agentic/tabletop_v0/README.md:1-22](), [mujoco_playground/docs/agentic.rst:4-10]()

## 4.4. Teleoperation

The `tasks/teleop/so101` package provides a leader-follower teleoperation pipeline for collecting expert demonstrations using physical or simulated SO-101 arms [mujoco_playground/tasks/teleop/so101/README.md:1-6](). Both simulation and real hardware share the identical runloop, leader agent interface, three-button foot-pedal episode gating (`a`/`s`/`d`), and MCAP logging integrations via the `safari-sdk` [mujoco_playground/tasks/teleop/so101/README.md:3-6, 56-61]().

For detailed information on teleoperation runloop operations, environment wiring, and MCAP data collection, see [Teleoperation](#4.4).

Sources: [mujoco_playground/tasks/teleop/so101/README.md:1-6, 56-61]()

## 4.5. System Identification

The `tasks/sysid` suite closes the sim-to-real gap for robotic platforms like the SO-101 and i2rt YAM by tuning simulated joint dynamics parameters to match trajectories recorded on hardware [mujoco_playground/docs/sysid.rst:1-7](). Utilizing the `mujoco.sysid` toolbox end-to-end, the optimization pipelines fit parameters such as `armature`, `frictionloss`, `stiffness`, `damping`, `kp`, and `kv` from teleoperation MCAP logs and generate interactive diagnostic HTML reports [mujoco_playground/docs/sysid.rst:6-45]().

For detailed information on excitation trajectory generation, data loaders, preflight checks, and optimization runloops, see [System Identification](#4.5).

```mermaid
graph LR
    subgraph "Data Acquisition Space"
        LOGS[".local/so101_teleop_logs<br/>MCAP Teleoperation Logs"]
        COLLECT["collect.py<br/>Excitation Trajectory Verification"]
    end

    subgraph "Code Entity Space [mujoco_playground/tasks/sysid]"
        RUN["run.py<br/>Sysid Optimization Entrypoint"]
        SYSID["mujoco.sysid Toolbox<br/>Gauss-Newton Optimization"]
        REPORT[".local/sysid_results/report.html<br/>Interactive Diagnostic Report"]
    end

    LOGS --> RUN
    COLLECT --> LOGS
    RUN --> SYSID
    SYSID --> REPORT
```

Sources: [mujoco_playground/docs/sysid.rst:1-45](), [mujoco_playground/tasks/sysid/so101/README.md:30-43]()

---

# Page: Manipulation: Pick Cube

# Manipulation: Pick Cube

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py](mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py)
- [mujoco_playground/robots/trossen_wxai/sim/constant.py](mujoco_playground/robots/trossen_wxai/sim/constant.py)
- [mujoco_playground/tasks/dm_control_suite/cartpole.py](mujoco_playground/tasks/dm_control_suite/cartpole.py)
- [mujoco_playground/tasks/dm_control_suite/cartpole_vision.py](mujoco_playground/tasks/dm_control_suite/cartpole_vision.py)
- [mujoco_playground/tasks/manipulation/pick_cube/mdp.py](mujoco_playground/tasks/manipulation/pick_cube/mdp.py)
- [mujoco_playground/tasks/manipulation/pick_cube/mdp_test.py](mujoco_playground/tasks/manipulation/pick_cube/mdp_test.py)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/task.py](mujoco_playground/tasks/manipulation/pick_cube/so101/task.py)
- [mujoco_playground/tasks/manipulation/pick_cube/task.py](mujoco_playground/tasks/manipulation/pick_cube/task.py)
- [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py](mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py)
- [mujoco_playground/tasks/whole_body/tracking/mdp.py](mujoco_playground/tasks/whole_body/tracking/mdp.py)
- [third_party/reaf_sim/docs/user_guide/basics.rst](third_party/reaf_sim/docs/user_guide/basics.rst)

</details>



## Purpose and Scope

This page details the `pick_cube` task family in `mujoco_playground`, a standard robotic manipulation benchmark implemented using the REAF PyTorch simulation framework (`reaf-sim`). The task requires a robotic arm to locate a target cube on a table, grasp it with its gripper, lift it above a height threshold, and transport it to a designated goal position or hover pose. 

We cover the shared task definitions (`mujoco_playground/tasks/manipulation/pick_cube/task.py` [mujoco_playground/tasks/manipulation/pick_cube/task.py:42-147](), `mdp.py` [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:23-207]()), concrete per-robot implementations for the SO-101 arm (state and vision variants) [mujoco_playground/tasks/manipulation/pick_cube/so101/task.py:15-182](), the Trossen WXAI bimanual/single-arm platform [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:30-191](), observation grouping, stochastic latency modeling, reward shaping terms, and success criteria.

Sources: `[mujoco_playground/tasks/manipulation/pick_cube/task.py:15-147]()`, `[mujoco_playground/tasks/manipulation/pick_cube/mdp.py:15-207]()`, `[mujoco_playground/tasks/manipulation/pick_cube/so101/task.py:15-182]()`, `[mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:30-191]()`

---

## Shared Task Architecture (`task.py` and `mdp.py`)

The base task is defined by `pick_cube_env()` in `mujoco_playground/tasks/manipulation/pick_cube/task.py` [mujoco_playground/tasks/manipulation/pick_cube/task.py:42-147](). It establishes the environment structure, including table and plane initialization via `_create_base_scene()` [mujoco_playground/tasks/manipulation/pick_cube/task.py:32-39](), base observation terms, reward functions, evaluation metrics, and domain randomization / episode reset components.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        BaseEnv["BasePickCubeEnvironment"]
        MDPFunctions["MDPObservationsAndRewards"]
    end
    subgraph "CodeEntitySpace"
        ConfigFunc["mujoco_playground.tasks.manipulation.pick_cube.task.pick_cube_env"]
        MDPModule["mujoco_playground.tasks.manipulation.pick_cube.mdp"]
        TaskLayer["reaf.simulation.torch.flat_scene.Environment"]
    end
    BaseEnv --> ConfigFunc
    MDPFunctions --> MDPModule
    ConfigFunc --> TaskLayer
```

**Figure 1: Natural Language to Code Bridge for Pick Cube Base Architecture**

Sources: `[mujoco_playground/tasks/manipulation/pick_cube/task.py:32-147]()`, `[mujoco_playground/tasks/manipulation/pick_cube/mdp.py:15-207]()`

---

## Per-Robot Variants: SO-101 and Trossen WXAI

Different robotic hardware targets inherit from or wrap the base pick-cube specification, tailoring joint limits, action scales, sensor names, and latency models to match physical hardware characteristics.

### SO-101 Configuration

The SO-101 variant (`mujoco_playground/tasks/manipulation/pick_cube/so101/task.py` [mujoco_playground/tasks/manipulation/pick_cube/so101/task.py:15-182]()) configures the SO-101 robot (`so101_scene.so101`) [mujoco_playground/tasks/manipulation/pick_cube/so101/task.py:38-67]() with joint position and velocity measurements, custom actuator gain randomisation, fingertip friction adjustments, and command delay processors (`processors.StochasticSubstepCommands`) [mujoco_playground/tasks/manipulation/pick_cube/so101/task.py:138-144]().

### Trossen WXAI Configuration

The Trossen WXAI variant (`mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py` [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:30-191]()) configures a right-arm pick environment (`right_arm_pick_cube_env`) [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:30-31]() by deleting left-arm actuators from a bimanual table scene [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:35-39](), splitting robot state into separate `arm_state` and `gripper_state` components [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:41-55](), and adding USB serial bus latency simulation via `processors.StochasticSubstepCommands` and `processors.StochasticSubstepMeasurements` [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:96-124]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        RobotVariant["RobotVariantConfig"]
        LatencyModel["USBSerialBusLatency"]
    end
    subgraph "CodeEntitySpace"
        TrossenTask["mujoco_playground.tasks.manipulation.pick_cube.trossen_wxai.task.right_arm_pick_cube_env"]
        StochasticCmd["reaf.simulation.torch.processors.StochasticSubstepCommands"]
        StochasticMeas["reaf.simulation.torch.processors.StochasticSubstepMeasurements"]
    end
    RobotVariant --> TrossenTask
    LatencyModel --> StochasticCmd
    LatencyModel --> StochasticMeas
```

**Figure 2: Natural Language to Code Bridge for Robot Variants and Latency**

Sources: `[mujoco_playground/tasks/manipulation/pick_cube/so101/task.py:15-182]()`, `[mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py:30-191]()`

---

## Observation Groups and Noise Configs

Observations are encapsulated within `config.ObsGroup` structures (typically separated into `"policy"` and `"critic"` groups) [mujoco_playground/tasks/manipulation/pick_cube/task.py:44-86](), incorporating sensor noise distributions (`noise.uniform`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:51-77]() and functional adapters from `mdp.py` [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:23-90]().

Key observation features include:
- `joint_pos`: Relative joint positions (`mdp.obs_joint_pos_rel`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:23-27]() with uniform noise.
- `joint_vel`: Direct joint velocities from robot state with noise [mujoco_playground/tasks/manipulation/pick_cube/task.py:55-60]().
- `ee_to_object`: Cartesian vector from the end-effector site to the cube (`mdp.obs_ee_to_cube`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:30-34]().
- `object_to_goal`: Cartesian vector from the cube to the target goal mocap (`mdp.obs_cube_to_goal`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:37-43]().
- `last_action`: Action history tracking [mujoco_playground/tasks/manipulation/pick_cube/task.py:81-85]().
- Camera Vision Observations: Processed via `mdp.obs_camera` [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:68-89](), performing channel permutation, center square cropping (`_center_crop_square`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:59-65](), area interpolation downsampling, and optional pixel noise.

Sources: `[mujoco_playground/tasks/manipulation/pick_cube/task.py:44-86]()`, `[mujoco_playground/tasks/manipulation/pick_cube/mdp.py:23-90]()`

---

## Reward Terms, Metrics, and Success Criteria

The task layer defines dense reward shaping, regularization penalties, episodic metrics, and success evaluation criteria in `task.py` [mujoco_playground/tasks/manipulation/pick_cube/task.py:88-176]() and `mdp.py` [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:109-308]().

### Reward Terms

- `reaching`: Exponential kernel on end-effector to cube distance (`mdp.reward_reaching`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:89-95]().
- `lift`: Cube lift reward based on object z-position relative to table height (`mdp.reward_cube_lift`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:96-102]().
- `bringing`: Transport reward guiding the cube towards the target location (`mdp.reward_cube_to_target`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:103-110]().
- `success`: Binary or smooth success milestone reward (`mdp.reward_success`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:111-118]() conditioned on distance thresholds and lift height thresholds.
- Regularization: Penalties for action rate (`reward_action_rate`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:109-116](), joint velocity limits (`reward_joint_vel_hinge`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:119-126](), position limits (`reward_joint_pos_limits`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:128-151](), and floor/table contact (`reward_floor_contact`) [mujoco_playground/tasks/manipulation/pick_cube/mdp.py:154-162]().

### Metrics and Success Criteria

Metrics track task execution progress:
- `reaching_dist`: Final or ongoing distance between EE and cube (`mdp.metric_distance`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:150-155]().
- `bringing_dist`: Distance between cube and target mocap (`mdp.metric_distance`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:156-161]().
- `cube_lifted`: Maximum height achieved above the table (`mdp.metric_cube_lifted`) [mujoco_playground/tasks/manipulation/pick_cube/task.py:162-167]().
- `success`: Evaluated when cube-to-target distance falls below `0.10`m and lift height exceeds `0.04`m [mujoco_playground/tasks/manipulation/pick_cube/task.py:168-175]().

Sources: `[mujoco_playground/tasks/manipulation/pick_cube/task.py:88-176]()`, `[mujoco_playground/tasks/manipulation/pick_cube/mdp.py:109-308]()`

---

# Page: Whole-Body Motion Tracking

# Whole-Body Motion Tracking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper_test.py](mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper_test.py)
- [mujoco_playground/robots/so101/sim/device.py](mujoco_playground/robots/so101/sim/device.py)
- [mujoco_playground/robots/yam/sim/device.py](mujoco_playground/robots/yam/sim/device.py)
- [mujoco_playground/tasks/whole_body/tracking/ghost.py](mujoco_playground/tasks/whole_body/tracking/ghost.py)
- [mujoco_playground/tasks/whole_body/tracking/motion_command.py](mujoco_playground/tasks/whole_body/tracking/motion_command.py)
- [mujoco_playground/tasks/whole_body/tracking/task.py](mujoco_playground/tasks/whole_body/tracking/task.py)
- [mujoco_playground/tasks/whole_body/tracking/task_test.py](mujoco_playground/tasks/whole_body/tracking/task_test.py)
- [third_party/reaf_sim/docs/user_guide/flat_scene.rst](third_party/reaf_sim/docs/user_guide/flat_scene.rst)

</details>



This page documents the whole-body motion tracking task suite (`whole_body/tracking`) in MuJoCo Playground [mujoco_playground/tasks/whole_body/tracking/task.py:15](). Built on top of the REAF simulation framework [mujoco_playground/tasks/whole_body/tracking/motion_command.py:15](), this suite provides robust tools for humanoid robots (specifically the Unitree G1) to track dense reference motion capture trajectories. It covers motion dataset ingestion, relative body pose re-anchoring, task configuration, reward and observation structures, and semi-transparent ghost visualization.

---

## 1. Overview and Architecture

The whole-body tracking environment enables reinforcement learning policies to imitate complex multi-body reference trajectories. The pipeline bridges raw sensor inputs from the `DeviceLayer` with high-level feature extraction in the `TaskLayer`.

```mermaid
graph TB
    subgraph "DeviceLayer [mujoco_playground/tasks/whole_body/tracking/task.py]"
        SIM["Simulator (Unitree G1)"]
        ACT["ActuatorDevice<br/>[mujoco_playground/tasks/whole_body/tracking/task.py:144]"]
        BTD["BodyTrackingDevice<br/>[mujoco_playground/tasks/whole_body/tracking/motion_command.py:86]"]
        CSD["ContactSensorDevice<br/>[mujoco_playground/tasks/whole_body/tracking/task.py:156]"]
        GDEV["GhostDevice<br/>[mujoco_playground/tasks/whole_body/tracking/ghost.py:33]"]
    end

    subgraph "TaskLayer [mujoco_playground/tasks/whole_body/tracking/task.py]"
        MRP["MotionReferenceProducer<br/>[mujoco_playground/tasks/whole_body/tracking/motion_command.py:178]"]
        AH["ActionHistory<br/>[mujoco_playground/tasks/whole_body/tracking/task.py:187]"]
        TA["TransformActions<br/>[mujoco_playground/tasks/whole_body/tracking/task.py:195]"]
        GUPD["GhostUpdater<br/>[mujoco_playground/tasks/whole_body/tracking/ghost.py:76]"]
    end

    SIM -->|measurements| BTD
    SIM -->|measurements| CSD
    BTD -->|body states| MRP
    MRP -->|reference features| TASK_OUT[Policy & Critic Observations]
    GUPDF[SharedMotionState] -.->|sync state| GUPD
    GUPD -->|substep ctrl| GDEV

    style SIM fill:#f9f9f9,stroke:#333,stroke-width:1px
    style BTD fill:#f9f9f9,stroke:#333,stroke-width:1px
    style MRP fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GDEV fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [mujoco_playground/tasks/whole_body/tracking/task.py:143-201](), [mujoco_playground/tasks/whole_body/tracking/motion_command.py:86-180](), [mujoco_playground/tasks/whole_body/tracking/ghost.py:33-83]()

---

## 2. Motion Command Handling and Reference Producers

Reference trajectories are stored in `.npz` files (loaded via `motion_loader.py` and processed by `motion_command.py`) [mujoco_playground/tasks/whole_body/tracking/motion_command.py:21-38](). 

### Relative Body Poses and Re-Anchoring
To allow a tracking policy to generalize across positions and headings in the world frame, reference motions are re-anchored relative to the robot's current anchor body (e.g., `torso_link`) in the horizontal plane ($xy$) and yaw orientation [mujoco_playground/tasks/whole_body/tracking/motion_command.py:30-38]().

```mermaid
graph TB
    REF["Reference Motion Data<br/>(body_pos_w, body_quat_w)"] --> COMP
    ROB["Robot Anchor State<br/>(robot_anchor_pos_w, robot_anchor_quat_w)"] --> COMP
    subgraph "mujoco_playground/tasks/whole_body/tracking/motion_command.py"
        COMP["_compute_relative_body_poses()<br/>- Translates to robot xy (preserves ref z)<br/>- Rotates by yaw orientation diff"]
    end
    COMP --> OUT["Relative Poses<br/>(body_pos_relative_w, body_quat_relative_w)"]

    style COMP fill:#e8e8e8,stroke:#333,stroke-width:2px
```

The core mathematical helper function `_compute_relative_body_poses` is implemented as follows:
```python
def _compute_relative_body_poses(
    anchor_pos_w: torch.Tensor,
    anchor_quat_w: torch.Tensor,
    robot_anchor_pos_w: torch.Tensor,
    robot_anchor_quat_w: torch.Tensor,
    body_pos_w: torch.Tensor,
    body_quat_w: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor]:
  ...
```
[mujoco_playground/tasks/whole_body/tracking/motion_command.py:30-74]()

### Devices and Producers
- **`BodyTrackingDevice`**: Inherits from `reaf_device.Device` [mujoco_playground/tasks/whole_body/tracking/motion_command.py:86-92](). It exposes world-frame body positions, orientations, linear/angular velocities, and base IMU velocimeter/gyro readings from the simulator [mujoco_playground/tasks/whole_body/tracking/motion_command.py:89-91]().
- **`MotionReferenceProducer`**: Inherits from `feature_producer.FeatureProducer` [mujoco_playground/tasks/whole_body/tracking/motion_command.py:178-182](). It consumes measurements from the device layer, indexes the reference motion according to per-environment time steps, computes tracking errors, and populates shared motion states for visualization.

Sources: [mujoco_playground/tasks/whole_body/tracking/motion_command.py:30-182]()

---

## 3. Task Configuration (`g1_env`)

The environment configuration for the Unitree G1 humanoid is defined in `mujoco_playground/tasks/whole_body/tracking/task.py` [mujoco_playground/tasks/whole_body/tracking/task.py:92-116](). It ties together the scene specification, device layer components, and task outputs.

### Key Configuration Elements
- **Timesteps**: Control timestep is set to `0.02`s with a simulation timestep of `0.005`s (decimation = 4) [mujoco_playground/tasks/whole_body/tracking/task.py:33-35]().
- **Tracking Bodies**: Tracks 14 key body parts spanning the pelvis, legs, torso, and arms (`TRACKING_BODY_NAMES`) [mujoco_playground/tasks/whole_body/tracking/task.py:42-57]().
- **Device Layer Components**:
  - `robot`: `ActuatorDevice` configured with joint positions and velocities for G1 joints [mujoco_playground/tasks/whole_body/tracking/task.py:144-148]().
  - `body_tracking`: `BodyTrackingDevice` using IMU sensors and tracking bodies [mujoco_playground/tasks/whole_body/tracking/task.py:149-154]().
  - `self_collision`: `ContactSensorDevice` tracking self-collision forces [mujoco_playground/tasks/whole_body/tracking/task.py:155-168]().
  - `ghost_robot`: Optional `GhostDevice` enabled when `enable_ghost=True` [mujoco_playground/tasks/whole_body/tracking/task.py:170-176]().

Sources: [mujoco_playground/tasks/whole_body/tracking/task.py:33-182]()

---

## 4. Ghost Visualization

To provide visual feedback of target trajectories during interactive rollouts or debugging, MuJoCo Playground includes a ghost robot mechanism [mujoco_playground/tasks/whole_body/tracking/ghost.py:15-166]().

```mermaid
graph TB
    subgraph "mujoco_playground/tasks/whole_body/tracking/ghost.py"
        GD["GhostDevice<br/>- Inherits ArticulatedDevice<br/>- Strips actuators & keyframes<br/>- Sets geom/material RGBA alpha = 0.3<br/>- Enables gravcomp = 1.0"]
        GU["GhostUpdater<br/>- Inherits SubstepCommandsProcessor<br/>- Reads SharedMotionState from MotionReferenceProducer<br/>- Writes qpos/qvel directly to simulator data"]
    end

    SMS["SharedMotionState<br/>(root_pos, root_quat, joint_pos)"] -->|passed via init| GU
    GU -->|updates qpos| SIM_DATA["Simulator.data"]
    GD -->|compiled into scene with _ghost suffix| SIM_MODEL["Simulator.mj_model"]

    style GD fill:#f9f9f9,stroke:#333,stroke-width:1px
    style GU fill:#f9f9f9,stroke:#333,stroke-width:1px
    style SMS fill:#e8e8e8,stroke:#333,stroke-width:2px
```

- **`GhostDevice`**: Clones the robot asset XML, strips all actuators and keyframes, sets all material and geometry opacities to `0.3` (semi-transparent), disables collision (`contype = 0`, `conaffinity = 0`), enables full gravity compensation (`gravcomp = 1.0`), and attaches the ghost model with a `ghost/` namespace and `_ghost` suffix [mujoco_playground/tasks/whole_body/tracking/ghost.py:33-73]().
- **`GhostUpdater`**: A substep command processor that reads from `SharedMotionState` and updates the ghost robot's generalized coordinates (`qpos`) at every simulation substep so it tracks the active reference frame [mujoco_playground/tasks/whole_body/tracking/ghost.py:76-166]().

Sources: [mujoco_playground/tasks/whole_body/tracking/ghost.py:33-166]()

---

## 5. Testing and Validation

The tracking task is thoroughly tested in `mujoco_playground/tasks/whole_body/tracking/task_test.py` [mujoco_playground/tasks/whole_body/tracking/task_test.py:15-174](). Key test suites cover:
- **Environment Compilation & Step**: Verifies action specs, observation dimensions (policy vs. critic heads), finite rewards, and task metric keys (`motion/error_anchor_pos`, `motion/sampling_entropy`) [mujoco_playground/tasks/whole_body/tracking/task_test.py:74-110]().
- **Play and Ghost Modes**: Validates execution under `play=True` and `enable_ghost=True` configuration flags, ensuring ghost materials have alpha `0.3` while active robot materials remain opaque (`1.0`) [mujoco_playground/tasks/whole_body/tracking/task_test.py:111-118, 150-171]().
- **State Estimation & Time Wrapping**: Tests behavior when state estimation is omitted (`has_state_estimation=False`) and confirms that motion clip boundaries correctly wrap time steps [mujoco_playground/tasks/whole_body/tracking/task_test.py:119-136]().

Sources: [mujoco_playground/tasks/whole_body/tracking/task_test.py:62-172]()

---

# Page: Agentic Tabletop Manipulation

# 4.3 Agentic Tabletop Manipulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/tasks/agentic/tabletop_v0/AGENT_PROMPT.md](mujoco_playground/tasks/agentic/tabletop_v0/AGENT_PROMPT.md)
- [mujoco_playground/tasks/agentic/tabletop_v0/README.md](mujoco_playground/tasks/agentic/tabletop_v0/README.md)
- [mujoco_playground/tasks/agentic/tabletop_v0/agent_test.py](mujoco_playground/tasks/agentic/tabletop_v0/agent_test.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/env.py](mujoco_playground/tasks/agentic/tabletop_v0/env.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py](mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/task.py](mujoco_playground/tasks/agentic/tabletop_v0/task.py)
- [mujoco_playground/tasks/sysid/so101/README.md](mujoco_playground/tasks/sysid/so101/README.md)
- [mujoco_playground/tasks/teleop/so101/README.md](mujoco_playground/tasks/teleop/so101/README.md)
- [mujoco_playground/tasks/whole_body/tracking/README.md](mujoco_playground/tasks/whole_body/tracking/README.md)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history.py)
- [third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history_test.py](third_party/reaf_sim/reaf/simulation/torch/_src/common/action_history_test.py)

</details>



## Purpose and Scope
This section details the implementation of the `tasks/agentic/tabletop_v0` package within `mujoco_playground`. This package provides a robot-agnostic sim-to-real Vision-Language Model (VLM) manipulation framework. It abstracts robot embodiments, implements task-priority analytical Inverse Kinematics (IK), executes Code-as-Policies primitives, handles camera calibration, and coordinates zero-shot deployment from MuJoCo simulation (`reaf-sim`) to physical hardware (such as the i2rt YAM and SO-101 arms).

Sources: `mujoco_playground/tasks/agentic/tabletop_v0/README.md:1-38`

---

## 1. System Architecture and Data Flow

The agentic tabletop framework separates high-level strategic reasoning (performed by a VLM using `AGENT_PROMPT.md`) from low-level 50 Hz trajectory execution (`agent.py` and `ik_controller.py`). An HTTP bridge server exposes endpoints (`/obs`, `/plan`, `/done`) that serve state JSON and annotated wrist camera frames (`wrist_cam.png`), receiving executable Python plans in return.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        VLM[""VLM Agent Prompt (AGENT_PROMPT.md)""]
        UserPlan[""Natural Language / Code-as-Policies Plan""]
    end

    subgraph "CodeEntitySpace"
        BridgeServer[""HTTP Bridge Server (server.py)""]
        ObsJSON[""Observation state (obs.json)""]
        WristCam[""Annotated Image (wrist_cam.png)""]
        PlanExec[""PlanExecutor (agent.py)""]
        PinchIK[""PinchIK Solver (ik_controller.py)""]
        EnvBuilder[""Environment Builder (env.py)""]
    end

    VLM -->|Inspects| ObsJSON
    VLM -->|Views| WristCam
    VLM -->|Issues POST /plan| BridgeServer
    BridgeServer -->|Parses via parse_plan| PlanExec
    PlanExec -->|Resolves IK via| PinchIK
    PinchIK -->|Commands Joint Targets| EnvBuilder
```

Sources: `mujoco_playground/tasks/agentic/tabletop_v0/README.md:62-74`, `mujoco_playground/tasks/agentic/tabletop_v0/AGENT_PROMPT.md:1-32`, `mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py:54-90`

---

## 2. Embodiment Abstraction

Robot hardware differences are isolated via the embodiment abstraction layer (`embodiment.py`). Each supported robot defines joint limits, home/rest postures, workspace bounding boxes, camera specifications, and the kinematic pinch site between fingertips.

```mermaid
graph TD
    subgraph "EmbodimentAbstraction"
        EmbBase[""Embodiment Base Class (embodiment.py)""]
        SO101[""SO-101 Embodiment (5-DoF)""]
        YAM[""i2rt YAM Embodiment (6-DoF)""]
    end

    EmbBase -->|Inherited by| SO101
    EmbBase -->|Inherited by| YAM
    SO101 -->|Defines| SO101Joints[""joint_position_keys, pinch_site, workspace_max/min""]
    YAM -->|Defines| YAMJoints[""joint_position_keys, pinch_site, workspace_max/min""]
```

Sources: `mujoco_playground/tasks/agentic/tabletop_v0/README.md:75-89`, `mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py:47-52`

---

## 3. IK Controller and Plan Execution

The Cartesian Inverse Kinematics engine (`ik_controller.py`) relies on a task-priority damped least-squares (DLS) solver centered on the robot's `pinch_site` [`mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py:54-70`]. 

- **Primary Task**: Pinch position (`xyz`) with strict workspace bounding-box clipping (`clamp_workspace`) [`mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py:47-51, 105-109`].
- **Secondary Task**: Tool orientation tracking within the position nullspace. 6-DoF arms achieve full pose tracking, while 5-DoF arms achieve exact position and best-effort orientation [`mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py:17-22, 112-118`].
- **Tertiary Task**: Posture drift correction toward the home configuration [`mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py:119-122`].

The `PlanExecutor` class translates high-level primitives (`grasp`, `place`, `goto`, `move_by`, `move_until_contact`, `sweep`) into 50 Hz joint commands [`mujoco_playground/tasks/agentic/tabletop_v0/README.md:69-71`]. It integrates sensorless contact and slip detection via tracking lag and jaw aperture monitoring [`mujoco_playground/tasks/agentic/tabletop_v0/README.md:72-74`].

Sources: `mujoco_playground/tasks/agentic/tabletop_v0/ik_controller.py:47-181`, `mujoco_playground/tasks/agentic/tabletop_v0/README.md:62-74`

---

## 4. Calibration, Reset Logic, and Lifecycle

The environment lifecycle layer (`env.py`) provides safe initialization and teardown procedures for both simulation and physical hardware:
- `HomingReset`: Smoothly interpolates the robot joints from their current position to `emb.home_qpos` over a configurable duration (`_interpolate_to_pose`) [`mujoco_playground/tasks/agentic/tabletop_v0/env.py:48-113`].
- `Shutdown`: Intercepts `SIGINT` signals, returns the physical follower arm to `emb.rest_qpos`, safely closes serial/camera device handles, and disengages motor torque [`mujoco_playground/tasks/agentic/tabletop_v0/env.py:114-150`].

Sources: `mujoco_playground/tasks/agentic/tabletop_v0/env.py:48-150`

---

## 5. Task Definitions and Environment Builders

Tasks are defined in `task.py` as combinations of scene objects (`Obj`), prompts, success criteria functions, and programmatic oracles [`mujoco_playground/tasks/agentic/tabletop_v0/task.py:141-150`].

- **`Obj` Dataclass**: Describes free-floating objects, bounding box half-extents, custom `MjSpec` builders, mesh assets, and collision flags (`contype`/`conaffinity`) [`mujoco_playground/tasks/agentic/tabletop_v0/task.py:69-138`].
- **Environment Builders**: `create_sim_env` and `create_real_env` instantiate environments using `flat_scene.build_env` and configure real hardware device bindings (`SO101FollowerDevice` / `YamFollower` and OpenCV camera interfaces) [`mujoco_playground/tasks/agentic/tabletop_v0/env.py:152-234`].

Sources: `mujoco_playground/tasks/agentic/tabletop_v0/task.py:69-150`, `mujoco_playground/tasks/agentic/tabletop_v0/env.py:152-234`

---

## 6. Entrypoint and Execution Modes (`run.py`)

The `run.py` script serves as the primary entrypoint for executing agentic tasks in simulation or on hardware. 

- **Simulation Mode**: 
  ```bash
  uv run python -m mujoco_playground.tasks.agentic.tabletop_v0.run --mode=sim --robot=yam --agent=bridge --viewer --task=stack3
  ```
- **Real Hardware Mode**:
  ```bash
  uv run --extra yam python -m mujoco_playground.tasks.agentic.tabletop_v0.run --mode=real --robot=yam --agent=bridge
  ```

Sources: `mujoco_playground/tasks/agentic/tabletop_v0/README.md:13-24`, `mujoco_playground/tasks/agentic/tabletop_v0/env.py:152-234`

---

# Page: Teleoperation

# Teleoperation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/agentic.rst](mujoco_playground/docs/agentic.rst)
- [mujoco_playground/docs/rl_training.rst](mujoco_playground/docs/rl_training.rst)
- [mujoco_playground/docs/sysid.rst](mujoco_playground/docs/sysid.rst)
- [mujoco_playground/docs/teleop.rst](mujoco_playground/docs/teleop.rst)
- [mujoco_playground/real/__init__.py](mujoco_playground/real/__init__.py)
- [mujoco_playground/tasks/teleop/so101/env.py](mujoco_playground/tasks/teleop/so101/env.py)
- [mujoco_playground/tasks/teleop/so101/runloop_operations.py](mujoco_playground/tasks/teleop/so101/runloop_operations.py)
- [mujoco_playground/tasks/teleop/so101/teleop.py](mujoco_playground/tasks/teleop/so101/teleop.py)

</details>



## Purpose and Scope

This page documents the teleoperation subsystem located in `mujoco_playground/tasks/teleop/so101`. The teleoperation package facilitates demonstration data collection by mapping joint configurations and actions from a physical leader SO-101 arm to a follower SO-101 arm operating either in simulation or on physical hardware. It relies on the `gdm_robotics.runtime.runloop` execution framework and logs synchronized time-series demonstrations to MCAP format for reinforcement learning and system identification pipelines.

Sources: `mujoco_playground/docs/teleop.rst:1-6]`, `mujoco_playground/tasks/teleop/so101/teleop.py:15-28]()

---

## 1. Environment and Wiring Architecture

The teleoperation environment isolates the controllable follower system from the leader agent. The environment is configured to run at a fixed control period of 50 Hz (`0.02` seconds) [mujoco_playground/tasks/teleop/so101/env.py:46-49]().

### Core Environment Functions and Classes

- `drive_home`: Smoothly interpolates the follower's joint positions to the predefined `FOLLOWER_HOME` configuration using cosine interpolation either in real-time or simulation steps [mujoco_playground/tasks/teleop/so101/env.py:60-83]().
- `RealTeleopEnvironmentCloser`: Implements `reaf_environment.EnvironmentCloser` to safely return the physical follower to its home pose and close active hardware handles upon session termination [mujoco_playground/tasks/teleop/so101/env.py:85-104]().
- `_build_teleop_environment`: Assembles the base `reaf_environment.Environment` by binding a `TaskLayer` with timestamp producers, instruction feature producers, and maximum step termination checkers [mujoco_playground/tasks/teleop/so101/env.py:105-148]().
- `create_sim_env` / `create_real_env`: Instantiates simulated device layers (using either `cpp` or `warp` backends with an Aloha-style tabletop scene and a pickup cube) or real hardware device layers respectively [mujoco_playground/tasks/teleop/so101/env.py:150-206]().

```mermaid
graph TD
    subgraph "Environment Initialization"
        A["create_sim_env"] --> C["_build_teleop_environment"]
        B["create_real_env"] --> C
        C --> D["TaskLayer"]
        C --> E["DeviceLayer"]
        C --> F["EnvironmentReset"]
        C --> G["EnvironmentCloser"]
    end
    subgraph "Execution Helpers"
        F --> H["drive_home"]
        G --> H
        H --> I["cosine_interpolate"]
    end
```
Sources: `mujoco_playground/tasks/teleop/so101/env.py:46-207]()`

---

## 2. Leader-Follower Loop and Entrypoint

The primary entry point for teleoperation data collection is `mujoco_playground.tasks.teleop.so101.teleop` [mujoco_playground/tasks/teleop/so101/teleop.py:15-19](). 

### Key Flags and Parameters

- `--sim`: Controls whether the environment drives a simulated follower (`True`) or a physical robot (`False`) [mujoco_playground/tasks/teleop/so101/teleop.py:46-48]().
- `--impl`: Selects the simulation backend (`cpp` or `warp`) when `--sim` is active [mujoco_playground/tasks/teleop/so101/teleop.py:49-54]().
- `--episode_length`: Sets episode duration in seconds (default `100.0`) [mujoco_playground/tasks/teleop/so101/teleop.py:55-57]().
- `--reset_leader`: Torque-drives the physical leader arm to its home pose before each episode if enabled [mujoco_playground/tasks/teleop/so101/teleop.py:74-79]().

### Execution Flow

The `main` function performs the following sequence:
1. Parses flags and retrieves or prompts for task instructions [mujoco_playground/tasks/teleop/so101/teleop.py:140-145]().
2. Establishes an external signal termination checker for session handling [mujoco_playground/tasks/teleop/so101/teleop.py:146-150]().
3. Constructs either a simulation or hardware environment via `create_sim_env` or `create_real_env` [mujoco_playground/tasks/teleop/so101/teleop.py:151-167]().
4. Connects the leader arm and initializes the `SO101LeaderAgent` policy wrapper [mujoco_playground/tasks/teleop/so101/teleop.py:169-175]().
5. Registers runtime operations (foot pedal, leader reset, rate limiter, and viewer) and launches the execution runloop [mujoco_playground/tasks/teleop/so101/teleop.py:177-195]().

```mermaid
graph TD
    subgraph "Entrypoint Execution"
        J["main"] --> K["_instruction"]
        J --> L["create_sim_env / create_real_env"]
        J --> M["so101_device.connect_leader"]
        M --> N["SO101LeaderAgent"]
        J --> O["runloop_operations"]
        L --> P["Environment"]
        N --> P
        O --> P
    end
```
Sources: `mujoco_playground/tasks/teleop/so101/teleop.py:33-195]()`

---

## 3. Runloop Operations and Episode Protocol

Runtime behaviors during teleoperation are managed through subclasses of `runloop_lib.RunloopRuntimeOperations` located in `mujoco_playground/tasks/teleop/so101/runloop_operations.py` [mujoco_playground/tasks/teleop/so101/runloop_operations.py:15-27]().

### Operations Catalog

- `LeaderResetOperation`: Intercepts `before_episode_reset` to trigger a torque-drive reset on the leader agent prior to starting an episode [mujoco_playground/tasks/teleop/so101/runloop_operations.py:29-38]().
- `FootPedalOperation`: Implements a keyboard/foot-pedal protocol to govern episode lifecycles:
  - **Left Pedal (`a`)**: Starts an episode, or marks an active episode as `failure` [mujoco_playground/tasks/teleop/so101/runloop_operations.py:40-78]().
  - **Middle Pedal (`s`)**: Marks the active episode as `invalid` (discarded) [mujoco_playground/tasks/teleop/so101/runloop_operations.py:79-80]().
  - **Right Pedal (`d`)**: Marks the active episode as `success` [mujoco_playground/tasks/teleop/so101/runloop_operations.py:81-82]().
- `RateLimiterOperation`: Paces simulation execution to match the designated control period using `TimeTrigger` [mujoco_playground/tasks/teleop/so101/runloop_operations.py:93-103]().
- `ViewerOperation`: Syncs and renders the MuJoCo passive viewer window with the simulated follower's internal state on each timestep [mujoco_playground/tasks/teleop/so101/runloop_operations.py:104-128]().

Sources: `mujoco_playground/tasks/teleop/so101/runloop_operations.py:15-129]()`

---

## 4. Data Collection and MCAP Logging

Demonstrations are captured and structured into MCAP files using logging utilities defined in `mujoco_playground.real` [mujoco_playground/tasks/teleop/so101/teleop.py:99-122]().

### Logger Configuration

The `_create_logger` function configures a logging sink with:
- Timestep and action specs derived from the environment [mujoco_playground/tasks/teleop/so101/teleop.py:110-112]().
- Image observation keys for wrist camera streams (`constant.WRIST_CAMERA`) [mujoco_playground/tasks/teleop/so101/teleop.py:114]().
- Task metadata (`task_id`, `agent_id`, control rate, and outcome determination callback linked to `FootPedalOperation`) [mujoco_playground/tasks/teleop/so101/teleop.py:115-121]().

Generated MCAP logs are stored under `.local/so101_teleop_logs/YYYY/MM/DD/` and can be inspected or replayed via Rerun tools [mujoco_playground/docs/teleop.rst:38-47]().

```mermaid
graph TD
    subgraph "Data Logging Pipeline"
        Q["_create_logger"] --> R["real.create_logger"]
        R --> S["MCAP Files"]
        S --> T["mujoco_playground.real.view_log"]
        T --> U["Rerun Visualization"]
    end
```
Sources: `mujoco_playground/docs/teleop.rst:38-48]`, `mujoco_playground/tasks/teleop/so101/teleop.py:99-122]()`

---

# Page: System Identification

# System Identification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/robots/so101/real/README.md](mujoco_playground/robots/so101/real/README.md)
- [mujoco_playground/tasks/sysid/yam/README.md](mujoco_playground/tasks/sysid/yam/README.md)
- [mujoco_playground/tasks/sysid/yam/__init__.py](mujoco_playground/tasks/sysid/yam/__init__.py)
- [mujoco_playground/tasks/sysid/yam/collect.py](mujoco_playground/tasks/sysid/yam/collect.py)
- [mujoco_playground/tasks/sysid/yam/data_loader.py](mujoco_playground/tasks/sysid/yam/data_loader.py)
- [mujoco_playground/tasks/sysid/yam/excitation.py](mujoco_playground/tasks/sysid/yam/excitation.py)
- [mujoco_playground/tasks/sysid/yam/preflight.py](mujoco_playground/tasks/sysid/yam/preflight.py)
- [mujoco_playground/tasks/sysid/yam/run.py](mujoco_playground/tasks/sysid/yam/run.py)
- [mujoco_playground/tasks/sysid/yam/sysid.py](mujoco_playground/tasks/sysid/yam/sysid.py)
- [mujoco_playground/tasks/sysid/yam/sysid_test.py](mujoco_playground/tasks/sysid/yam/sysid_test.py)

</details>



The **System Identification (SysId)** suite in `mujoco_playground` (`mujoco_playground.tasks.sysid`) provides tools to align simulation dynamics and parameters with physical robot hardware (specifically for the I2RT YAM arm and SO-101). By leveraging `mujoco.sysid`, the framework ingests recorded hardware execution trajectories, optimizes joint parameters (`armature`, `frictionloss`, `kp`, and `kv`), performs preflight safety checks, and generates diagnostic HTML reports.

---

## 1. YAM System Identification Workflow

The YAM system identification pipeline consists of four main stages: generating excitation trajectories, verifying them via simulation preflight checks, running hardware collection and optimization, and updating simulation constants.

```
+-----------------------------------+
| mujoco_playground.tasks.sysid.yam |
+-----------------------------------+
           |
           v
  +------------------+       +-------------------+
  | excitation.py    | ----> | preflight.py      |
  | (Multisine/Chirp)|       | (Sim Safety Check)|
  +------------------+       +-------------------+
                                       |
                                       v
                             +-------------------+
                             | collect.py        |
                             | (Hardware Run)    |
                             +-------------------+
                                       |
                                       v
  +------------------+       +-------------------+
  | data_loader.py   | ----> | sysid.py          |
  | (.npz -> Model   |       | (mujoco.sysid     |
  |  Sequences)      |       |  Optimization)    |
  +------------------+       +-------------------+
```

### Sources
- [mujoco_playground/tasks/sysid/yam/README.md]()
- [mujoco_playground/tasks/sysid/yam/collect.py]()
- [mujoco_playground/tasks/sysid/yam/data_loader.py]()
- [mujoco_playground/tasks/sysid/yam/sysid.py]()

---

## 2. Excitation Trajectory Generation (`excitation.py`)

Trajectories are built as `(T, 7)` NumPy arrays representing commands in the I2RT SDK's units (6 arm joints in radians, followed by the gripper normalized to $[0, 1]$ where $0$ is closed) [mujoco_playground/tasks/sysid/yam/excitation.py:14-20](). 

Every episode holds a rest pose (`REST_POSE`), ramps to a raised center pose using a minimum-jerk profile, executes a smoothly tapered excitation window about that pose, and ramps back to rest [mujoco_playground/tasks/sysid/yam/excitation.py:18-20]().

| Episode Name | File / Constant ID | Excitation Profile | Role in SysId |
| --- | --- | --- | --- |
| `ep01_multisine_all_joints` | `multisine` | Simultaneous 3-sine sum per joint (`0.15–1.05 Hz`) | Fitting coupled inertia, armature, and servo lag |
| `ep02_joint_chirp_and_reversals` | `chirp` | Single-joint slow reversal + `0.2–1.1 Hz` chirp | Fitting per-joint dry friction & damping |
| `ep03_heldout_validation` | `validation` | Independent multisine + step doublets around a shifted center | Held-out validation dataset |

The minimum-jerk profile and $C^2$ taper functions guarantee zero slope and acceleration jumps at window boundaries [mujoco_playground/tasks/sysid/yam/excitation.py:62-83]():

```python
def min_jerk(tau: np.ndarray) -> np.ndarray:
  """Minimum-jerk profile 10 tau^3 - 15 tau^4 + 6 tau^5 on [0, 1]."""
  tau = np.clip(tau, 0.0, 1.0)
  return 10 * tau**3 - 15 * tau**4 + 6 * tau**5

def taper(t: np.ndarray, duration: float) -> np.ndarray:
  """C2 envelope: rises over the first TAPER_S, falls over the last TAPER_S."""
  return np.minimum(min_jerk(t / TAPER_S), min_jerk((duration - t) / TAPER_S))
```

### Sources
- [mujoco_playground/tasks/sysid/yam/excitation.py]()

---

## 3. Simulation Pre-Flight Checks (`preflight.py`)

Before interacting with physical hardware via the CAN bus, `preflight.py` replays each generated episode both kinematically and dynamically (`mj_step`) in the YAM desk scene [mujoco_playground/tasks/sysid/yam/preflight.py:14-20]().

The check evaluates:
1. **Scene Contacts**: Ensures zero unhandled contacts between robot bodies and the environment [mujoco_playground/tasks/sysid/yam/preflight.py:74-81]().
2. **Clearance**: Verifies that bodies like `link_4`, `link_5`, `link_6`, fingers, and `wrist_camera` maintain a minimum clearance (`0.15 m`) above the table surface during active excitation [mujoco_playground/tasks/sysid/yam/preflight.py:33-42]().
3. **Joint Limits**: Checks that commands remain inside hardware joint bounds minus safety margins (`0.15 rad`) [mujoco_playground/tasks/sysid/yam/excitation.py:30-32]().

```mermaid
graph TD
  A["check_episode()"] --> B["Kinematic Replay mj_forward()"]
  A --> C["Dynamic Replay mj_step()"]
  B --> D["Check Contacts & Clearance"]
  C --> E["Check Tracking Error & Limits"]
  D --> F{Passed?}
  E --> F
  F -- Yes --> G["Safe for Hardware Collection"]
  F -- No --> H["Abort Execution"]
```

### Sources
- [mujoco_playground/tasks/sysid/yam/preflight.py]()

---

## 4. Data Collection and Loaders (`collect.py` & `data_loader.py`)

### Hardware Data Collection (`collect.py`)
The `collect` module connects to the real motor chain via `device.connect_robot()`, enforces initial safety offsets from `REST_POSE` (`_MAX_INITIAL_OFFSET = 0.35 rad`), executes slow moves, and runs the 50 Hz control loop [mujoco_playground/tasks/sysid/yam/collect.py:137-172](). 

During execution, it logs:
- `t_obs_ns`: Observation measurement timestamps.
- `t_cmd_post_ns`: Command-receipt timestamps.
- `q_meas`, `qvel_meas`: Measured joint positions and velocities.
- `q_cmd`: Commanded joint targets.

### Data Loading (`data_loader.py`)
Recorded `.npz` files are converted into `Trajectory` dataclasses and formatted into `mujoco.sysid.ModelSequences` objects via `to_model_sequences()` [mujoco_playground/tasks/sysid/yam/data_loader.py:38-48, 129-162](). Rest frames close to limits are cropped out using `REST_THRESHOLD = 0.05 rad` [mujoco_playground/tasks/sysid/yam/data_loader.py:31-35]().

### Sources
- [mujoco_playground/tasks/sysid/yam/collect.py]()
- [mujoco_playground/tasks/sysid/yam/data_loader.py]()

---

## 5. Optimization Loop and Parameter Identification (`sysid.py`)

The optimization engine uses `mujoco.sysid` to fit actuator parameters against recorded trajectory sequences [mujoco_playground/tasks/sysid/yam/sysid.py:14-27]().

### Parameter Bounds by Motor Type
Parameters are bounded according to the specific motor hardware specs defined in `_BOUNDS`:

| Motor Type / Actuator | Armature Range | Frictionloss Range | Kp Range | Kv Range |
| --- | --- | --- | --- | --- |
| `DM4340` | `(1e-4, 0.5)` | `(0.0, 3.0)` | `(5.0, 400.0)` | `(0.05, 50.0)` |
| `DM4310` | `(1e-5, 0.2)` | `(0.0, 2.0)` | `(1.0, 250.0)` | `(0.01, 30.0)` |
| `gripper_controller` | `(1e-3, 5.0)` | `(0.0, 20.0)` | `(50.0, 20000.0)` | `(1.0, 2000.0)` |

### Unidentified Parameter Detection
Fitted parameters that lack excitation constraints are automatically flagged based on confidence intervals and box constraints:
- **At bound**: Converges within `0.1%` of box bounds [mujoco_playground/tasks/sysid/yam/README.md:75-78]().
- **Interval contains nominal**: 95% confidence interval covers the nominal MJCF value [mujoco_playground/tasks/sysid/yam/README.md:78-80]().
- **Wide interval**: Half-width exceeds `50%` of the parameter's magnitude [mujoco_playground/tasks/sysid/yam/README.md:80-82]().

Users can iteratively refit models by passing frozen parameters via `--freeze_params` or `--freeze_joints` [mujoco_playground/tasks/sysid/yam/README.md:83-90]().

### Sources
- [mujoco_playground/tasks/sysid/yam/sysid.py]()
- [mujoco_playground/tasks/sysid/yam/README.md]()

---

## 6. Verification and Reporting (`run.py` & `sysid_test.py`)

Executing `python -m mujoco_playground.tasks.sysid.yam.run` triggers the optimization run loop, computes validation tracking RMSE, outputs parameter confidence bounds, and builds interactive diagnostic outputs [mujoco_playground/tasks/sysid/yam/run.py:75-113]():

- **`report.html`**: Interactive time-series tracking overlays comparing measured vs. simulated rollouts, residual distributions, and covariance matrices [mujoco_playground/tasks/sysid/yam/README.md:107-109]().
- **`identified_params.json`**: Nominal vs. identified values, half-widths, correlation flags (`|r| >= 0.8`), and per-episode RMSE metrics [mujoco_playground/tasks/sysid/yam/README.md:110-112]().

### Sources
- [mujoco_playground/tasks/sysid/yam/run.py]()
- [mujoco_playground/tasks/sysid/yam/sysid_test.py]()

---

# Page: Reinforcement Learning and Deployment

# Reinforcement Learning and Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/env_registry.py](mujoco_playground/_src/rl/env_registry.py)
- [mujoco_playground/docs/agentic.rst](mujoco_playground/docs/agentic.rst)
- [mujoco_playground/docs/rl_training.rst](mujoco_playground/docs/rl_training.rst)
- [mujoco_playground/docs/sysid.rst](mujoco_playground/docs/sysid.rst)
- [mujoco_playground/docs/teleop.rst](mujoco_playground/docs/teleop.rst)
- [mujoco_playground/rl/rsl_rl/play.py](mujoco_playground/rl/rsl_rl/play.py)
- [mujoco_playground/rl/rsl_rl/train.py](mujoco_playground/rl/rsl_rl/train.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/run.py](mujoco_playground/tasks/agentic/tabletop_v0/run.py)
- [profiling/README.md](profiling/README.md)

</details>



## Purpose and Scope

This page provides a high-level overview of the PyTorch and RSL-RL based reinforcement learning stack in MuJoCo Playground. It covers environment registration, configuration management, training execution via RSL-RL, and sim-to-real deployment pipelines. 

For deep technical details, refer to the child pages covering specific training scripts, environment wrappers, hyperparameter configurations, and hardware deployment workflows.

```mermaid
graph TB
    subgraph "Natural Language Space"
        RLTrain["RSL-RL Training"]
        EnvReg["Environment Registry"]
        ConfigSys["Configuration System"]
        SimReal["Sim-to-Real Deployment"]
    end

    subgraph "Code Entity Space"
        TrainPy["mujoco_playground.rl.rsl_rl.train"]
        PlayPy["mujoco_playground.rl.rsl_rl.play"]
        EnvRegPy["mujoco_playground._src.rl.env_registry.py"]
        EnvConfigPy["mujoco_playground._src.rl.rsl_rl.env_rl_config"]
        AgenticRunPy["mujoco_playground.tasks.agentic.tabletop_v0.run"]
    end

    RLTrain --> TrainPy
    RLTrain --> PlayPy
    EnvReg --> EnvRegPy
    ConfigSys --> EnvConfigPy
    SimReal --> AgenticRunPy
```
Sources: [mujoco_playground/_src/rl/env_registry.py:15-32](), [mujoco_playground/rl/rsl_rl/train.py:15-18](), [mujoco_playground/rl/rsl_rl/play.py:15-16](), [mujoco_playground/tasks/agentic/tabletop_v0/run.py:15-18]()

---

## 5.1 RSL-RL Training and Playback

The RSL-RL training pipeline leverages parallel GPU simulation environments wrapped via `mujoco_playground.rl.rsl_rl.vecenv_wrapper` [mujoco_playground/rl/rsl_rl/play.py:139-143]() to train PPO policies using `rsl_rl` [mujoco_playground/rl/rsl_rl/train.py:30-31](). Training sessions can be executed on single GPUs or scaled across multiple devices using `torchrun`, while logging training metrics to TensorBoard [mujoco_playground/docs/rl_training.rst:61-73](). Checkpoints can be interactively evaluated using `mujoco_playground.rl.rsl_rl.play` inside the MuJoCo Studio policy viewer plugin [mujoco_playground/docs/rl_training.rst:36-37]().

For details, see [RSL-RL Training and Playback](#5.1).

Sources: [mujoco_playground/docs/rl_training.rst:33-108](), [mujoco_playground/rl/rsl_rl/train.py:15-43](), [mujoco_playground/rl/rsl_rl/play.py:15-36]()

---

## 5.2 Environment Registry and Wrappers

Named RL environments are centralized in `mujoco_playground._src.rl.env_registry` [mujoco_playground/_src/rl/env_registry.py:15-32](), which maps environment identifiers (such as `SO101PickCube` or `G1WholeBodyTracking`) to their respective configuration functions and runner settings [mujoco_playground/_src/rl/env_registry.py:94-133](). The environment wrapper stack handles device layer abstractions, reward scaling, tensor conversions, and single-environment interfacing [mujoco_playground/rl/rsl_rl/play.py:139-143]().

For details, see [Environment Registry and Wrappers](#5.2).

Sources: [mujoco_playground/_src/rl/env_registry.py:34-91]()

---

## 5.3 Training Configuration System

Training parameters and environment configurations are managed via structured dataclasses in `env_rl_config` and `rsl_config`. These configurations define PPO hyperparameters, network architectures, and environment-specific kwargs. Users can modify parameters dynamically at runtime by passing JSON strings via `--overrides` or `--env_overrides` command-line flags [mujoco_playground/docs/rl_training.rst:51-60]().

For details, see [Training Configuration System](#5.3).

Sources: [mujoco_playground/docs/rl_training.rst:40-64](), [mujoco_playground/rl/rsl_rl/train.py:49-53]()

---

## 5.4 Sim-to-Real Deployment

Sim-to-real workflows bridge simulation-trained policies and physical robotic hardware (such as the SO-101 arm or I2RT YAM) [mujoco_playground/docs/agentic.rst:4-5](). Execution scripts like `mujoco_playground.tasks.agentic.tabletop_v0.run` support switching execution targets via `--mode=sim` or `--mode=real`, incorporating safety routines, vision observation adapters, and hardware controllers [mujoco_playground/docs/agentic.rst:4-5]().

```mermaid
graph LR
    subgraph "Execution Target"
        Sim["Simulation<br/>--mode=sim"]
        Real["Hardware<br/>--mode=real"]
    end

    subgraph "Code Entity Space"
        CreateSim["agentic_env.create_sim_env()"]
        CreateReal["agentic_env.create_real_env()"]
        ViewerSync["Viewer.sync()"]
    end

    Sim --> CreateSim
    Real --> CreateReal
    CreateSim --> ViewerSync
    CreateReal --> ViewerSync
```
Sources: [mujoco_playground/tasks/agentic/tabletop_v0/run.py:178-188](), [mujoco_playground/tasks/agentic/tabletop_v0/run.py:142-151]()

For details, see [Sim-to-Real Deployment](#5.4).

Sources: [mujoco_playground/docs/agentic.rst:4-5](), [mujoco_playground/tasks/agentic/tabletop_v0/run.py:15-29]()

---

# Page: RSL-RL Training and Playback

# RSL-RL Training and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/env_registry.py](mujoco_playground/_src/rl/env_registry.py)
- [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper_test.py](mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper_test.py)
- [mujoco_playground/rl/rsl_rl/cpu_train_test.py](mujoco_playground/rl/rsl_rl/cpu_train_test.py)
- [mujoco_playground/rl/rsl_rl/play.py](mujoco_playground/rl/rsl_rl/play.py)
- [mujoco_playground/rl/rsl_rl/train.py](mujoco_playground/rl/rsl_rl/train.py)
- [mujoco_playground/rl/rsl_rl/train_test.py](mujoco_playground/rl/rsl_rl/train_test.py)
- [mujoco_playground/robots/so101/sim/device.py](mujoco_playground/robots/so101/sim/device.py)
- [mujoco_playground/robots/yam/real/device.py](mujoco_playground/robots/yam/real/device.py)
- [mujoco_playground/robots/yam/real/gs_usb_darwin.py](mujoco_playground/robots/yam/real/gs_usb_darwin.py)
- [mujoco_playground/robots/yam/real/gs_usb_darwin_test.py](mujoco_playground/robots/yam/real/gs_usb_darwin_test.py)
- [mujoco_playground/robots/yam/sim/device.py](mujoco_playground/robots/yam/sim/device.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/run.py](mujoco_playground/tasks/agentic/tabletop_v0/run.py)
- [mujoco_playground/tasks/whole_body/tracking/motion_command.py](mujoco_playground/tasks/whole_body/tracking/motion_command.py)
- [profiling/README.md](profiling/README.md)

</details>



## Purpose and Scope

This page documents the RSL-RL reinforcement learning training and playback stack within `mujoco_playground.rl.rsl_rl`. This stack provides PPO-based training and interactive evaluation pipelines for REAF-backed PyTorch and MuJoCo Warp robot environments. 

It covers the training (`train.py`) and playback (`play.py`) entrypoints [mujoco_playground/rl/rsl_rl/play.py:15-192](), the `RslRlVecEnvWrapper` vector environment interface, checkpointing mechanisms, CPU versus GPU test suites [mujoco_playground/rl/rsl_rl/cpu_train_test.py:15-53](), `train_test.py:1-62](), TensorBoard metric logging, and the MuJoCo Studio policy viewer plugin integration [mujoco_playground/rl/rsl_rl/play.py:171-186]().

**Sources**: [mujoco_playground/rl/rsl_rl/play.py:15-192](), [mujoco_playground/rl/rsl_rl/cpu_train_test.py:15-53]()

---

## Training and Playback Entrypoints

The RSL-RL module exposes command-line interfaces for training agents and visualizing checkpoints. The training entrypoint (`train.py`) initializes environment configurations via `env_registry`, configures the `OnPolicyRunner` from `rsl_rl`, and executes the training loop. The playback entrypoint (`play.py`) loads trained checkpoints and runs interactive simulation rollouts.

### Entrypoint Execution Flow
```mermaid
graph TB
    subgraph "Command Interface"
        TRAIN_CLI["train.py"]
        PLAY_CLI["play.py"]
    end
    
    subgraph "Registry and Setup"
        REG["env_registry.get()"]
        BUILD["env_builder(nworld, device, **overrides)"]
        RESOLVE["xpu.resolve_device()"]
    end
    
    subgraph "Environment Wrapper"
        VECENV["RslRlVecEnvWrapper"]
    end
    
    subgraph "RSL-RL Runner"
        RUNNER["OnPolicyRunner"]
        POLICY["runner.get_inference_policy()"]
    end
    
    subgraph "Execution / Viewer"
        TRAIN_LOOP["PPO Training Loop & TensorBoard Logs"]
        VIEWER["viewer.launch() with PolicyPlugin"]
    end
    
    TRAIN_CLI --> RESOLVE
    PLAY_CLI --> RESOLVE
    RESOLVE --> REG
    REG --> BUILD
    BUILD --> VECENV
    VECENV --> RUNNER
    TRAIN_CLI --> RUNNER
    RUNNER --> TRAIN_LOOP
    PLAY_CLI --> RUNNER
    RUNNER --> POLICY
    POLICY --> VIEWER
    
    style TRAIN_CLI fill:#fff,stroke:#333,stroke-width:2px
    style PLAY_CLI fill:#fff,stroke:#333,stroke-width:2px
    style VECENV fill:#fff,stroke:#333,stroke-width:2px
    style RUNNER fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [mujoco_playground/rl/rsl_rl/play.py:120-186](), [mujoco_playground/_src/rl/env_registry.py:44-90]()

---

## Vector Environment Wrapper (`RslRlVecEnvWrapper`)

The `RslRlVecEnvWrapper` bridges REAF simulation environments with `rsl_rl`'s expected `VecEnv` interface. It manages tensor conversions, observation dictionaries (including actor-critic asymmetric observations), and step rollouts across batched worlds (`nworld`).

### Wrapper Architecture
```mermaid
graph LR
    subgraph "RSL-RL Runner"
        RUNNER["OnPolicyRunner"]
    end
    
    subgraph "mujoco_playground._src.rl.rsl_rl.vecenv_wrapper"
        VECWRAP["RslRlVecEnvWrapper"]
    end
    
    subgraph "REAF Simulation Framework"
        ENV["reaf.simulation.torch.environment.Environment"]
        SIM["simulator.Simulator"]
    end
    
    RUNNER -->|"step(actions)<br/>reset()"| VECWRAP
    VECWRAP -->|"env.step()<br/>env.reset()"| ENV
    ENV --> SIM
    
    style RUNNER fill:#fff,stroke:#333,stroke-width:2px
    style VECWRAP fill:#fff,stroke:#333,stroke-width:2px
    style ENV fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:1-261](), [mujoco_playground/rl/rsl_rl/play.py:139-143]()

---

## Checkpointing and TensorBoard Logging

Checkpoints are managed via `mujoco_playground._src.rl.rsl_rl.checkpoint.read_checkpoint()`, allowing runs to be resumed seamlessly during playback or continued training [mujoco_playground/rl/rsl_rl/play.py:149-153](). 

During training iterations, `OnPolicyRunner` automatically handles TensorBoard logging for scalar metrics (e.g., episode rewards, policy losses, value losses, and entropy) written directly to the designated `logdir` path specified via command-line flags or configuration dicts.

Sources: [mujoco_playground/rl/rsl_rl/play.py:38-40](), [mujoco_playground/rl/rsl_rl/play.py:149-153]()

---

## CPU vs. GPU Training Tests

The training pipeline is covered by rigorous integration tests that validate execution across both CPU and CUDA devices:
- **CPU Training Test**: `mujoco_playground/rl/rsl_rl/cpu_train_test.py` validates that `train.py` runs successfully for at least one iteration when explicitly targeting `--device=cpu` with small batch configurations (`nworld=2`, `max_iterations=1`) [mujoco_playground/rl/rsl_rl/cpu_train_test.py:33-50]().
- **GPU Training Tests**: `mujoco_playground/rl/rsl_rl/train_test.py` provides parameterized test coverage across multiple environments (`CartpoleBalance`, `SO101PickCube`, `G1WholeBodyTracking`, etc.) when CUDA is available [mujoco_playground/rl/rsl_rl/train_test.py:29-58]().

Sources: [mujoco_playground/rl/rsl_rl/cpu_train_test.py:15-53](), [mujoco_playground/rl/rsl_rl/train_test.py:1-61]()

---

## MuJoCo Studio Policy Viewer Plugin

During policy evaluation and playback via `play.py`, the environment visualization leverages the REAF viewer framework integrated with `mujoco_playground._src.rl.rsl_rl.viewer.plugins.policy.PolicyPlugin` [mujoco_playground/rl/rsl_rl/play.py:171-186]().

### Policy Viewer Integration
```mermaid
graph TB
    subgraph "mujoco_playground.rl.rsl_rl.play"
        MAIN["main()"]
        POLICY["_RslRlPolicy"]
    end
    
    subgraph "reaf.simulation.torch.viewer"
        LAUNCH["viewer.launch()"]
    end
    
    subgraph "mujoco_playground._src.rl.rsl_rl.viewer.plugins.policy"
        PLUGIN["PolicyPlugin"]
    end
    
    MAIN --> POLICY
    POLICY --> LAUNCH
    LAUNCH --> PLUGIN
    
    style MAIN fill:#fff,stroke:#333,stroke-width:2px
    style LAUNCH fill:#fff,stroke:#333,stroke-width:2px
    style PLUGIN fill:#fff,stroke:#333,stroke-width:2px
```
Sources: [mujoco_playground/rl/rsl_rl/play.py:82-119](), [mujoco_playground/rl/rsl_rl/play.py:171-186]()

---

# Page: Environment Registry and Wrappers

# Environment Registry and Wrappers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/env_registry.py](mujoco_playground/_src/rl/env_registry.py)
- [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py](mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py)
- [mujoco_playground/_src/wrapper/device_layer_wrapper.py](mujoco_playground/_src/wrapper/device_layer_wrapper.py)
- [mujoco_playground/_src/wrapper/device_layer_wrapper_test.py](mujoco_playground/_src/wrapper/device_layer_wrapper_test.py)
- [mujoco_playground/rl/rsl_rl/play.py](mujoco_playground/rl/rsl_rl/play.py)
- [mujoco_playground/rl/rsl_rl/train.py](mujoco_playground/rl/rsl_rl/train.py)
- [mujoco_playground/robots/yam/sim/device_test.py](mujoco_playground/robots/yam/sim/device_test.py)
- [mujoco_playground/tasks/agentic/tabletop_v0/run.py](mujoco_playground/tasks/agentic/tabletop_v0/run.py)
- [mujoco_playground/tasks/manipulation/pick_cube/mdp.py](mujoco_playground/tasks/manipulation/pick_cube/mdp.py)
- [mujoco_playground/tasks/manipulation/pick_cube/mdp_test.py](mujoco_playground/tasks/manipulation/pick_cube/mdp_test.py)
- [mujoco_playground/tasks/whole_body/tracking/mdp.py](mujoco_playground/tasks/whole_body/tracking/mdp.py)
- [profiling/README.md](profiling/README.md)

</details>



The environment registry and wrapper subsystem in MuJoCo Playground bridges the PyTorch and MuJoCo-Warp reinforcement learning infrastructure (`reaf-sim`) with training algorithms like RSL-RL and real-world hardware deployment [mujoco_playground/_src/rl/env_registry.py:15-30](), [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:15-29](). It manages environment discovery, lazy instantiation via configuration callables, device translation between PyTorch/Warp and NumPy/CPU, and vectorization wrappers.

---

## Environment Registry (`env_registry.py`)

The environment registry maintains a central lookup catalog for reinforcement learning environments in MuJoCo Playground [mujoco_playground/_src/rl/env_registry.py:15-42](). It uses lazy environment configuration callables (`env_cfg_fn`) to prevent heavy file access or MuJoCo model compilation at import time [mujoco_playground/_src/rl/env_registry.py:44-56]().

### Key Classes and Functions

* `RegistryEntry`: A dataclass defined in `mujoco_playground/_src/rl/env_registry.py` holding `env_builder`, `runner_cfg`, and `env_cfg_fn` [mujoco_playground/_src/rl/env_registry.py:34-39]().
* `register(env_id, runner_cfg, env_cfg_fn)`: Registers an environment builder under a unique `env_id` string [mujoco_playground/_src/rl/env_registry.py:44-81](). Inside `register`, the builder function sets up the world count (`nworld`), device string (`xpu_device`), and simulation backend (`warp`), then invokes `flat_scene.build_env(env_cfg)` [mujoco_playground/_src/rl/env_registry.py:60-75]().
* `get(env_id)`: Retrieves the `RegistryEntry` associated with `env_id`, raising a `ValueError` with available options if not found [mujoco_playground/_src/rl/env_registry.py:83-91]().

### Registered Environments

The registry populates standard environments for manipulation, control, and locomotion [mujoco_playground/_src/rl/env_registry.py:93-133]():
* `SO101PickCube`, `SO101PickCubeVision` [mujoco_playground/_src/rl/env_registry.py:94-103]()
* `TrossenPickCube`, `TrossenPickCubeVision` [mujoco_playground/_src/rl/env_registry.py:104-113]()
* `CartpoleBalance`, `CartpoleSwingUp`, `CartpoleBalanceVision` [mujoco_playground/_src/rl/env_registry.py:114-128]()
* `G1WholeBodyTracking` [mujoco_playground/_src/rl/env_registry.py:129-133]()

### Registry Lookup and Building Flow

```mermaid
graph TD
    subgraph "Code Entity Space: env_registry.py"
        GET["env_registry.get(env_id: str)"] --> ENTRY["RegistryEntry"]
    end

    subgraph "Builder Pipeline: flat_scene.py"
        ENTRY --> BUILD["RegistryEntry.env_builder(nworld, device, **kwargs)"]
        BUILD --> RESOLVE["xpu.resolve_device(device)"]
        RESOLVE --> CFG["env_cfg_fn(**kwargs)"]
        CFG --> SET["env_cfg.sim.xpu_device = device_str"]
        SET --> FLAT["flat_scene.build_env(env_cfg)"]
    end

    classDef reg fill:none
    classDef build fill:none
    class GET,ENTRY reg
    class BUILD,RESOLVE,CFG,SET,FLAT build
```

Sources: [mujoco_playground/_src/rl/env_registry.py:15-133]()

---

## Wrapper Stack (`device_layer_wrapper.py` & `vecenv_wrapper.py`)

Device layer wrappers adapt device layer interfaces between batched torch simulations, unbatched single environments, and NumPy-based real-world drivers [mujoco_playground/_src/wrapper/device_layer_wrapper.py:15-52]().

### Wrapper Classes and Protocols

* `DeviceLayer` Protocol: Defines the interface for device layers (`measurements_spec`, `commands_spec`, `begin_stepping`, `step`, `end_stepping`) [mujoco_playground/_src/wrapper/device_layer_wrapper.py:28-48]().
* `DeviceLayerWrapper`: Base proxy class forwarding all attribute lookups and device layer methods to the underlying device layer [mujoco_playground/_src/wrapper/device_layer_wrapper.py:50-84]().
* `SingleDeviceLayerWrapper`: Asserts `nworld == 1` and squeezes batched specifications, measurements, and commands into unbatched representations [mujoco_playground/_src/wrapper/device_layer_wrapper.py:86-117]().
* `NumpyDeviceLayerWrapper`: Lifts a simulated Torch device layer up to the interface of a NumPy-based environment, enabling real hardware deployment pipelines to run on simulated backends [mujoco_playground/_src/wrapper/device_layer_wrapper.py:118-147](). It casts measurements to advertised dtypes (`_conform`) [mujoco_playground/_src/wrapper/device_layer_wrapper.py:132-146]().
* `TorchDeviceLayerWrapper`: Adapts an unbatched NumPy device layer into a batched Torch device layer, allowing policies trained in simulation to execute directly on real hardware [mujoco_playground/_src/wrapper/device_layer_wrapper.py:174-209]().

### RSL-RL Vector Environment Wrapper (`RslRlVecEnvWrapper`)

`RslRlVecEnvWrapper` bridges `reaf-sim` environments to the RSL-RL reinforcement learning runner [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:15-61](). It disables REAF's automatic resets (`AutoResetMode.DISABLED`) to perform gym-style resets managed by the VecEnv [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:65-68](), derives maximum episode lengths from `TimeoutTerminationChecker` [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:40-50](), and wraps observations and actions into `TensorDict` [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:154-190]().

### VecEnv Wrapper Architecture

```mermaid
graph TB
    subgraph "Code Entity Space: reaf-sim & wrapper"
        REAF_ENV["reaf_env.Environment<br/>(Warp/Torch Simulation)"]
        DL_WRAP["device_layer_wrapper.py<br/>(Single/Numpy/Torch Device Layers)"]
    end

    subgraph "RSL-RL Bridge: vecenv_wrapper.py"
        VECENV["vecenv_wrapper.RslRlVecEnvWrapper<br/>(Inherits rsl_rl_env.VecEnv)"]
    end

    subgraph "Training Runner: rsl_rl"
        RUNNER["OnPolicyRunner / PPO Alg"]
    end

    REAF_ENV --> DL_WRAP
    DL_WRAP --> VECENV
    VECENV --> RUNNER

    classDef env fill:none
    classDef vec fill:none
    classDef run fill:none
    class REAF_ENV,DL_WRAP env
    class VECENV vec
    class RUNNER run
```

Sources: [mujoco_playground/_src/wrapper/device_layer_wrapper.py:15-209](), [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:15-190]()

---

## Random Number Generation Utilities (`rng.py`)

Random number generation and seeding across environments are handled through centralized utilities [mujoco_playground/_src/rl/env_registry.py:40](), [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:21](). The `seed()` method in `RslRlVecEnvWrapper` delegates to `rng.seed(seed)` to guarantee reproducibility across PyTorch, Warp, and NumPy random number generators [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:142-146]().

Sources: [mujoco_playground/_src/rl/rsl_rl/vecenv_wrapper.py:142-146]()

---

# Page: Training Configuration System

# Training Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/_src/rl/rsl_rl/env_rl_config.py](mujoco_playground/_src/rl/rsl_rl/env_rl_config.py)
- [mujoco_playground/_src/rl/rsl_rl/rsl_config.py](mujoco_playground/_src/rl/rsl_rl/rsl_config.py)
- [mujoco_playground/docs/agentic.rst](mujoco_playground/docs/agentic.rst)
- [mujoco_playground/docs/rl_training.rst](mujoco_playground/docs/rl_training.rst)
- [mujoco_playground/docs/sysid.rst](mujoco_playground/docs/sysid.rst)
- [mujoco_playground/docs/teleop.rst](mujoco_playground/docs/teleop.rst)

</details>



This page details the training configuration system in MuJoCo Playground, which manages reinforcement learning (RL) hyperparameters, neural network topologies, observation group mappings, and runtime configuration merging for the RSL-RL training stack.

Sources: [mujoco_playground/_src/rl/rsl_rl/rsl_config.py:15-197](), [mujoco_playground/_src/rl/rsl_rl/env_rl_config.py:15-214](), [mujoco_playground/docs/rl_training.rst:40-64]()

## Core RSL-RL Configuration Dataclasses

The base configuration classes for the RSL-RL training pipeline are defined in `mujoco_playground/_src/rl/rsl_rl/rsl_config.py`. These dataclasses structure hyperparameters for the on-policy runner, PPO algorithm, MLP/CNN models, and action/observation spaces.

- `RslRlBaseRunnerCfg` [mujoco_playground/_src/rl/rsl_rl/rsl_config.py:149-188](): Defines global training runner properties including `seed`, `nworld`, `max_iterations`, `num_steps_per_env`, `obs_groups`, `save_interval`, and `logger`.
- `RslRlOnPolicyRunnerCfg` [mujoco_playground/_src/rl/rsl_rl/rsl_config.py:190-197](): Extends the base runner configuration to include `actor`, `critic`, and `algorithm` sub-configurations.
- `RslRlPpoAlgorithmCfg` [mujoco_playground/_src/rl/rsl_rl/rsl_config.py:107-147](): Configures PPO optimization parameters such as `num_learning_epochs`, `num_mini_batches`, `learning_rate`, `schedule`, `gamma`, `lam`, `entropy_coef`, `desired_kl`, and `clip_param`.
- `RslRlMLPModelCfg` [mujoco_playground/_src/rl/rsl_rl/rsl_config.py:46-62]() and `RslRlCNNModelCfg` [mujoco_playground/_src/rl/rsl_rl/rsl_config.py:94-104](): Specify neural network structures including `hidden_dims`, `activation`, `obs_normalization`, and `cnn_cfg`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        RL_HYPERS[""RL Training Hyperparameters""]
        MODEL_TOPOLOGY[""Neural Network Architectures""]
    end

    subgraph "Code Entity Space: RSL-RL Configs"
        BASE_CFG[""RslRlBaseRunnerCfg<br/>mujoco_playground/_src/rl/rsl_rl/rsl_config.py""]
        ON_POLICY_CFG[""RslRlOnPolicyRunnerCfg<br/>mujoco_playground/_src/rl/rsl_rl/rsl_config.py""]
        PPO_CFG[""RslRlPpoAlgorithmCfg<br/>mujoco_playground/_src/rl/rsl_rl/rsl_config.py""]
        MLP_CFG[""RslRlMLPModelCfg<br/>mujoco_playground/_src/rl/rsl_rl/rsl_config.py""]
        CNN_CFG[""RslRlCNNModelCfg<br/>mujoco_playground/_src/rl/rsl_rl/rsl_config.py""]
    end

    RL_HYPERS --> BASE_CFG
    RL_HYPERS --> PPO_CFG
    MODEL_TOPOLOGY --> MLP_CFG
    MODEL_TOPOLOGY --> CNN_CFG
    BASE_CFG --> ON_POLICY_CFG
    PPO_CFG --> ON_POLICY_CFG
    MLP_CFG --> ON_POLICY_CFG
    CNN_CFG --> ON_POLICY_CFG
```

Sources: [mujoco_playground/_src/rl/rsl_rl/rsl_config.py:46-197]()

## Environment-Specific Hyperparameters

Per-environment configuration subclasses extend `RslRlOnPolicyRunnerCfg` to tailor network structures, observation group mappings (`obs_groups`), and algorithm hyperparameters to specific manipulation or locomotion tasks. These are defined in `mujoco_playground/_src/rl/rsl_rl/env_rl_config.py`.

- `PickCubeRslRlOnPolicyRunnerCfg` [mujoco_playground/_src/rl/rsl_rl/env_rl_config.py:94-131](): Configures state-based manipulation training with specialized actor/critic dimensions `(512, 256, 128)`, observation normalization, and tuned entropy/learning rates.
- `PickCubeVisionRslRlOnPolicyRunnerCfg` [mujoco_playground/_src/rl/rsl_rl/env_rl_config.py:133-184](): Configures camera-based manipulation, defining `cnn_cfg` parameters for visual feature extraction from wrist cameras alongside MLP components.
- `G1WholeBodyTrackingRslRlOnPolicyRunnerCfg` [mujoco_playground/_src/rl/rsl_rl/env_rl_config.py:186-214](): Sets up long-horizon humanoid motion tracking parameters with expanded iteration limits and specific policy clipping thresholds.

```mermaid
graph LR
    subgraph "Natural Language Space"
        TASK_CONFIGS[""Task-Specific Training Presets""]
    end

    subgraph "Code Entity Space: Environment Configs"
        CART_CFG[""CartpoleRslRlOnPolicyRunnerCfg<br/>env_rl_config.py""]
        PICK_CFG[""PickCubeRslRlOnPolicyRunnerCfg<br/>env_rl_config.py""]
        VISION_CFG[""PickCubeVisionRslRlOnPolicyRunnerCfg<br/>env_rl_config.py""]
        G1_CFG[""G1WholeBodyTrackingRslRlOnPolicyRunnerCfg<br/>env_rl_config.py""]
    end

    subgraph "Code Entity Space: Base"
        BASE[""RslRlOnPolicyRunnerCfg<br/>rsl_config.py""]
    end

    TASK_CONFIGS --> CART_CFG
    TASK_CONFIGS --> PICK_CFG
    TASK_CONFIGS --> VISION_CFG
    TASK_CONFIGS --> G1_CFG

    CART_CFG --> BASE
    PICK_CFG --> BASE
    VISION_CFG --> BASE
    G1_CFG --> BASE
```

Sources: [mujoco_playground/_src/rl/rsl_rl/env_rl_config.py:22-214]()

## Command-Line Configuration Merging (`--overrides` and `--env_overrides`)

During training execution via `mujoco_playground.rl.rsl_rl.train`, developers can dynamically override runner hyperparameters or environment options using command-line arguments.

- `--overrides`: Accepts JSON-formatted dictionaries to modify runner and algorithm settings (such as `nworld`, `max_iterations`, or `save_interval`) [mujoco_playground/docs/rl_training.rst:40-60]().
- `--env_overrides`: Accepts JSON-formatted dictionaries to update environment-specific parameters (such as `trajectory_path` for motion tracking tasks) [mujoco_playground/docs/rl_training.rst:51-64]().

```mermaid
graph TB
    subgraph "Code Entity Space: CLI Arguments"
        CLI_OVERRIDES[""--overrides JSON String<br/>mujoco_playground.rl.rsl_rl.train""]
        ENV_OVERRIDES[""--env_overrides JSON String<br/>mujoco_playground.rl.rsl_rl.train""]
    end

    subgraph "Code Entity Space: Merging & Parsers"
        RUNNER_CFG[""RslRlOnPolicyRunnerCfg<br/>rsl_config.py""]
        ENV_CFG[""Environment Configuration<br/>env_registry.py""]
    end

    CLI_OVERRIDES -->|Updates fields| RUNNER_CFG
    ENV_OVERRIDES -->|Updates kwargs| ENV_CFG
```

Sources: [mujoco_playground/docs/rl_training.rst:40-64]()

---

# Page: Sim-to-Real Deployment

# Sim-to-Real Deployment

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/docs/index.rst](mujoco_playground/docs/index.rst)
- [mujoco_playground/docs/sim2real.rst](mujoco_playground/docs/sim2real.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer_test.py](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer_test.py)

</details>



## Purpose and Scope

This page covers the sim-to-real deployment pipeline for the SO-101 pick-cube task suite within `mujoco_playground`. It details how vision-based policies (such as `SO101PickCubeVision`) are trained and deployed across simulation (`--mode=sim`) and physical hardware (`--mode=real`) using `mujoco_playground.tasks.manipulation.pick_cube.so101.deploy.run` [mujoco_playground/docs/sim2real.rst:1-8](). Furthermore, it explains observation adapters for vision policies, homing and shutdown safety routines, the deployment viewer architecture (`RealSimulator` and `launch`), and episodic logging integration [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py:1-105]().

Sources: [`mujoco_playground/docs/sim2real.rst`()](mujoco_playground/docs/sim2real.rst), [`mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py`()](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py)

---

## Deployment Workflow and Command Line Interface

The deployment pipeline shares a common entrypoint for both simulation and physical hardware execution. The standard workflow involves training a vision policy, testing it in simulation via `reaf-sim`, deploying it to the physical SO-101 follower arm, and replaying recorded deployment episodes in Rerun [mujoco_playground/docs/sim2real.rst:23-51]().

```mermaid
graph TD
  A["TrainPolicy [--env=SO101PickCubeVision]"] --> B["TestInSim [--mode=sim --impl=cpp]"]
  B --> C["DeployOnHardware [--mode=real]"]
  C --> D["ReplayLogs [mujoco_playground.real.view_log]"]

  subgraph "Deployment Pipeline"
    style A fill:none,stroke:none
    style D fill:none,stroke:none
  end
```
*Figure 1: High-level deployment and evaluation lifecycle from training to physical execution.*

Sources: [`mujoco_playground/docs/sim2real.rst`()](mujoco_playground/docs/sim2real.rst)

---

## Deploy Viewer Architecture (`viewer.py`)

The deployment viewer (`mujoco_playground.tasks.manipulation.pick_cube.so101.deploy.viewer`) provides an interactive view of a running deployment, whether operating in simulation or directly on physical hardware [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py:15-16]().

### The `RealSimulator` Class

When deployed in `--mode=real`, the physical environment lacks a full physics simulation for the robot. To provide visual feedback in the MuJoCo viewer, `RealSimulator` constructs a specialized simulation model using `so101_pick_cube_pixels_env` and hides the simulation cube since it is not tracked in real mode [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py:41-52]().

- **Joint Pose Synchronization**: Overrides `data` property to query joint measurements from the hardware device layer via `_device_layer.get_measurements()` and updates `mj_data.qpos` accordingly [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py:67-76]().
- **Target Tracking**: Manages target device positions via mocap bodies (`_target_device.target_pos` synchronized with `mj_data.mocap_pos`) [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py:62-65]().

```mermaid
graph TD
  A["RealSimulator.__init__"] --> B["so101_pick_cube_pixels_env"]
  B --> C["flat_scene.make_deployment_config"]
  C --> D["flat_scene.build_scene"]
  D --> E["Delete cube geom"]
  
  F["RealSimulator.data"] --> G["device_layer.get_measurements"]
  G --> H["Update mj_data.qpos"]
  H --> I["Update target_device.target_pos"]

  subgraph "Code Entity Mapping"
    style A fill:none,stroke:none
    style F fill:none,stroke:none
  end
```
*Figure 2: Data flow and initialization logic inside `RealSimulator` bridging hardware sensor inputs to the visualization model.*

Sources: [`mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py`()](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer.py), [`mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer_test.py`()](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer_test.py)

---

## Safety Routines, Homing, and Useful Flags

Deployment scripts enforce strict safety measures during startup, execution, and shutdown phases:
- **Homing Routines**: Cosine-interpolates the arm to the initial hover pose at episode start over a configurable duration (default `2.0` seconds) [mujoco_playground/docs/sim2real.rst:55]().
- **Rate Limiting**: `RateLimiterOperation` paces execution loops to match the required control period (e.g., `0.005` seconds) [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer_test.py:130-138]().
- **Configurable Flags**:
  - `--homing_duration_secs=2.0`: Controls the duration of the initial homing interpolation [mujoco_playground/docs/sim2real.rst:55]().
  - `--gfx=web`: Opens the MuJoCo Studio viewer inside the browser (pass `""` for a native window) [mujoco_playground/docs/sim2real.rst:56]().
  - `--episode_length_secs=20.0`: Defines episode duration before triggering automatic reset routines [mujoco_playground/docs/sim2real.rst:57]().

Sources: [`mujoco_playground/docs/sim2real.rst`()](mujoco_playground/docs/sim2real.rst), [`mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer_test.py`()](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/viewer_test.py)

---

# Page: Legacy RSS2025 MJX Playground

# Legacy RSS2025 MJX Playground

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_playground/docs/index.rst](mujoco_playground/docs/index.rst)
- [mujoco_playground/docs/sim2real.rst](mujoco_playground/docs/sim2real.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)

</details>



This page provides an overview of the frozen `rss2025/` snapshot in the repository [README.md:52-54](). This snapshot preserves the original release of MuJoCo Playground presented at RSS 2025, featuring a JAX-native environment suite powered by MuJoCo MJX and trained using the Brax reinforcement learning stack. While active development has migrated to the PyTorch and MuJoCo Warp framework (`reaf-sim`), the legacy snapshot remains fully functional for reproducibility and JAX-based research.

```mermaid
graph TD
    subgraph NaturalLanguage["Natural Language Space"]
        LS["Legacy RSS2025 Snapshot"]
        LE["Legacy Environment Suite"]
        LT["Legacy Training Stack"]
    end

    subgraph CodeSpace["Code Entity Space"]
        RS["rss2025/"]
        RM["rss2025/mujoco_playground"]
        RL["rss2025/learning"]
    end

    LS --> RS
    LE --> RM
    LT --> RL

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 1: Association between high-level legacy concepts and code entities in the `rss2025/` directory.*

**Sources:** [README.md:52-54]()

---

## 6.1. Legacy Environment Collections

The legacy snapshot encapsulates a wide array of simulation environments ported to MuJoCo MJX. These include classic control benchmarks from the `dm_control_suite`, diverse quadruped and bipedal locomotion models (such as Unitree Go1, Boston Dynamics Spot, Berkeley Humanoid, Unitree G1, Unitree H1, and Unitree T1), and complex manipulation platforms like the Leap Hand, Franka Panda, and ALOHA systems [README.md:52-54](). Each environment inherits from the core `MjxEnv` base class, providing batched GPU simulation, vectorized state representations, and automated environment registration.

For comprehensive details on environment configurations, physics properties, and sensor definitions, see [Legacy Environment Collections](#6.1).

**Sources:** [README.md:52-54]()

---

## 6.2. Legacy JAX/Brax Training and Notebooks

Training within the `rss2025/` snapshot relies on JAX-accelerated algorithms provided by Brax, located under `rss2025/learning` [README.md:52-54](). This stack includes optimized PPO and SAC training scripts, preset hyperparameter configurations, support for vision-based RL pipelines, and interactive tutorial Jupyter notebooks designed to demonstrate rapid prototyping and GPU-parallelized rollout generation.

```mermaid
graph LR
    subgraph "Legacy JAX Pipeline"
        ENV["rss2025/mujoco_playground/_src/mjx_env.py"]
        REG["rss2025/mujoco_playground/_src/registry.py"]
        BRAX["rss2025/learning/"]
    end

    ENV --> REG
    REG --> BRAX

    classDef default fill:#ffffff,stroke:#000000,stroke-width:1px;
```
*Figure 2: Workflow from legacy environment definition to JAX/Brax training routines.*

For detailed information on training scripts, configuration presets, and running notebooks, see [Legacy JAX/Brax Training and Notebooks](#6.2).

**Sources:** [README.md:52-54]()

---

# Page: Legacy Environment Collections

# Legacy Environment Collections

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [mujoco_playground/robots/trossen_wxai/sim/constant.py](mujoco_playground/robots/trossen_wxai/sim/constant.py)
- [mujoco_playground/tasks/dm_control_suite/cartpole.py](mujoco_playground/tasks/dm_control_suite/cartpole.py)
- [mujoco_playground/tasks/dm_control_suite/cartpole_vision.py](mujoco_playground/tasks/dm_control_suite/cartpole_vision.py)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/task.py](mujoco_playground/tasks/manipulation/pick_cube/so101/task.py)
- [mujoco_playground/tasks/manipulation/pick_cube/task.py](mujoco_playground/tasks/manipulation/pick_cube/task.py)
- [mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py](mujoco_playground/tasks/manipulation/pick_cube/trossen_wxai/task.py)
- [third_party/reaf_sim/docs/user_guide/basics.rst](third_party/reaf_sim/docs/user_guide/basics.rst)

</details>



## Purpose and Scope
This section catalogs the legacy JAX/MJX GPU-accelerated environment suite preserved in the `rss2025/` snapshot of MuJoCo Playground. These environments provide a high-performance JAX-based simulation and training stack built directly on MuJoCo MJX and Brax, predating the migration to PyTorch and the `reaf-sim` framework. They encompass three main categories: Locomotion, Manipulation, and DeepMind Control Suite ports, all managed via unified registry modules and anchored by the `MjxEnv` base class.

Sources: [mujoco_playground/_src/locomotion/__init__.py:1-44](), [mujoco_playground/_src/manipulation/__init__.py:1-44]()

## MjxEnv Base Class and Registry Architecture

The legacy JAX/MJX architecture relies on the `MjxEnv` base class to define the core reinforcement learning interface (step, reset, observation and action specifications) using JAX primitives. Environment registration and instantiation are managed through decentralized registry modules that map environment identifiers to their corresponding configuration functions, environment classes, and domain randomizers.

```mermaid
graph TB
    subgraph "Code Entity Space"
        MJENV["MjxEnv<br/>mujoco_playground/_src/mjx_env.py"]
        REG_LOCO["locomotion/__init__.py<br/>_REGISTRY"]
        REG_MANIP["manipulation/__init__.py<br/>_REGISTRY"]
        REG_DM["dm_control_suite/__init__.py<br/>_REGISTRY"]
    end

    subgraph "Interface Actions"
        LOAD["load(env_name, config, config_overrides)"]
        CFG["get_default_config(env_name)"]
        RAND["get_domain_randomizer(env_name)"]
    end

    REG_LOCO --> LOAD
    REG_LOCO --> CFG
    REG_LOCO --> RAND
    REG_MANIP --> LOAD
    REG_MANIP --> CFG
    REG_MANIP --> RAND
    REG_DM --> LOAD
    REG_DM --> CFG

    LOAD --> MJENV
    CFG --> MJENV
```
Sources: [mujoco_playground/_src/locomotion/__init__.py:45-131](), [mujoco_playground/_src/manipulation/__init__.py:33-63]()

## Locomotion Environments

The legacy locomotion collection covers quadruped and bipedal robotic platforms performing tasks such as velocity joystick tracking, recovery, acrobatic maneuvers, and gait tracking within MJX.

### Quadrupeds and Bipedal Catalog
- **Quadrupeds:** Unitree Go1 (`Go1JoystickFlatTerrain`, `Go1JoystickRoughTerrain`, `Go1Getup`, `Go1Handstand`, `Go1Footstand`), Boston Dynamics Spot (`SpotFlatTerrainJoystick`, `SpotGetup`, `SpotJoystickGaitTracking`), Barkour (`BarkourJoystick`), and Apollo (`ApolloJoystickFlatTerrain`).
- **Bipeds & Humanoids:** Unitree G1 (`G1JoystickFlatTerrain`, `G1JoystickRoughTerrain`), Berkeley Humanoid (`BerkeleyHumanoidJoystickFlatTerrain`, `BerkeleyHumanoidJoystickRoughTerrain`), Unitree H1 (`H1InplaceGaitTracking`, `H1JoystickGaitTracking`), Unitree T1 (`T1JoystickFlatTerrain`, `T1JoystickRoughTerrain`), and Robotis OP3 (`Op3Joystick`).

```mermaid
graph TB
    subgraph "Natural Language Space"
        Q["Quadruped Robots"]
        B["Biped and Humanoid Robots"]
    end

    subgraph "Code Entity Space"
        GO1["Go1JoystickFlatTerrain<br/>mujoco_playground/_src/locomotion/go1/"]
        SPOT["SpotFlatTerrainJoystick<br/>mujoco_playground/_src/locomotion/spot/"]
        G1["G1JoystickFlatTerrain<br/>mujoco_playground/_src/locomotion/g1/"]
        H1["H1JoystickGaitTracking<br/>mujoco_playground/_src/locomotion/h1/"]
    end

    Q --> GO1
    Q --> SPOT
    B --> G1
    B --> H1
```
Sources: [mujoco_playground/_src/locomotion/__init__.py:45-87]()

## Manipulation Environments

The legacy manipulation collection spans dexterous hand control and robotic arm tasks, emphasizing in-hand reorientation, pick-and-place, open-cabinet, and bimanual handovers using MJX contact models.

### Manipulation Catalog
- **Dexterous Hands:** Leap Hand (`LeapCubeReorient`, `LeapCubeRotateZAxis`) and Aero Hand (`AeroCubeRotateZAxis`).
- **Robotic Arms:** Franka Emika Panda (`PandaPickCube`, `PandaPickCubeOrientation`, `PandaPickCubeCartesian`, `PandaOpenCabinet`), Panda with Robotiq gripper (`PandaRobotiqPushCube`), and ALOHA dual arms (`AlohaHandOver`, `AlohaSinglePegInsertion`).

Sources: [mujoco_playground/_src/manipulation/__init__.py:33-44]()

## DM Control Suite Port Catalog

The DeepMind Control Suite integration ports classic continuous control benchmarks to the legacy GPU-accelerated MJX backend, supporting dense and sparse reward variants as well as vision-based observation configurations.

### Suite Highlights
- **Classic Control:** `AcrobotSwingup`, `AcrobotSwingupSparse`, `CartpoleBalance`, `CartpoleBalanceSparse`, `CartpoleSwingup`, `CartpoleSwingupSparse`, `PendulumSwingup`.
- **Locomotion & Swimming:** `CheetahRun`, `FishSwim`, `HopperHop`, `HopperStand`, `HumanoidStand`, `HumanoidWalk`, `HumanoidRun`, `WalkerRun`, `WalkerStand`, `WalkerWalk`.
- **Manipulation & Reaching:** `FingerSpin`, `FingerTurnEasy`, `FingerTurnHard`, `PointMass`, `ReacherEasy`, `ReacherHard`, `SwimmerSwimmer6`, `BallInCup`.

Sources: [mujoco_playground/_src/dm_control_suite/__init__.py:37-71]()

---

# Page: Legacy JAX/Brax Training and Notebooks

# Legacy JAX/Brax Training and Notebooks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_playground/docs/agentic.rst](mujoco_playground/docs/agentic.rst)
- [mujoco_playground/docs/rl_training.rst](mujoco_playground/docs/rl_training.rst)
- [mujoco_playground/docs/sysid.rst](mujoco_playground/docs/sysid.rst)
- [mujoco_playground/docs/teleop.rst](mujoco_playground/docs/teleop.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)

</details>



This page details the legacy JAX-based training pipeline, configuration presets, vision training architectures, and tutorial notebooks shipped with the original MuJoCo Playground release under `rss2025/`. The system provides GPU-accelerated reinforcement learning via Brax PPO and SAC, leveraging JAX JIT compilation and VMAP parallelization.

---

## Overview & Architecture

The legacy training stack provides a complete ecosystem for training GPU-accelerated policies on MJX environments within the frozen `rss2025/` snapshot. It coordinates environment loading, Brax training agents, Flax network factories, and monitoring callbacks.

```mermaid
graph TB
    CLI["train-jax-ppo"]
    
    subgraph CONFIG["Configuration Loading"]
        ENV_CFG["registry.get_default_config()"]
        RL_CFG["get_rl_config()"]
        OVERRIDE["Flag Overrides"]
    end
    
    subgraph ENV_SETUP["Environment Setup"]
        LOAD["registry.load()"]
        WRAP["wrap_for_brax_training()"]
        DOMAIN["randomization_fn"]
    end
    
    subgraph TRAIN_SETUP["Training Setup"]
        NET_FACTORY["network_factory"]
        PPO_PARAMS["ppo_params dict"]
        TRAIN_FN["functools.partial(ppo.train)"]
    end
    
    subgraph TRAIN_LOOP["Training Loop"]
        PPO["brax.training.agents.ppo.train()"]
        CALLBACK["progress_fn(steps, metrics)"]
        CKPT["Orbax checkpointing"]
    end
    
    CLI --> CONFIG
    CONFIG --> ENV_SETUP
    ENV_SETUP --> TRAIN_SETUP
    TRAIN_SETUP --> TRAIN_LOOP
```

**Diagram: Training pipeline data flow from CLI to trained policy**

Sources: [rss2025/learning/train_jax_ppo.py:1-68]()

---

## Brax PPO and SAC Training Scripts

The primary entry point for JAX training is `learning/train_jax_ppo.py`, which invokes `brax.training.agents.ppo.train()` using JAX's JIT compilation and VMAP for vectorized execution across thousands of parallel environments.

### Core PPO and SAC Implementation
- **Proximal Policy Optimization (PPO)**: Implements clipped surrogate objectives, Generalized Advantage Estimation (GAE), and entropy regularization [rss2025/learning/train_jax_ppo.py:27-29]().
- **Soft Actor-Critic (SAC)**: Alternative off-policy training routines available in the legacy package for continuous control tasks.
- **VMAP Vectorization**: `num_envs` parallel worlds execute simultaneously on GPU with independent states [rss2025/learning/train_jax_ppo.py:128]().

Sources: [rss2025/learning/train_jax_ppo.py:27-32]()

---

## Configuration Presets and Parameter System

The training system utilizes a hierarchical parameter configuration that combines environment category presets with command-line overrides via `absl.flags`.

```mermaid
graph TB
    subgraph "Environment Categories"
        LOCO_ENV["Locomotion Environments"]
        MANIP_ENV["Manipulation Environments"]  
        DMCS_ENV["DM Control Suite Environments"]
    end
    
    subgraph "Configuration Modules"
        LOCO_PARAMS["locomotion_params<br/>brax_ppo_config()"]
        MANIP_PARAMS["manipulation_params<br/>brax_ppo_config()"]
        DMCS_PARAMS["dm_control_suite_params<br/>brax_ppo_config()"]
    end
    
    LOCO_ENV --> LOCO_PARAMS
    MANIP_ENV --> MANIP_PARAMS
    DMCS_ENV --> DMCS_PARAMS
```

**Diagram: Hierarchical configuration structure**

Sources: [rss2025/learning/train_jax_ppo.py:39-43]()

---

## Vision Training and Asymmetric Observation Networks

Vision-based training utilizes convolutional neural networks (CNNs) to process pixel observations while preserving privileged state information for the critic network.

```mermaid
graph TB
    subgraph OBS["Observation Dict"]
        STATE["state:<br/>proprioception"]
        PIXELS["pixels:<br/>images"]
    end
    
    subgraph POLICY["Policy Network (Actor)"]
        CNN["ConvNet Encoder"]
        P_FLATTEN["Flatten"]
        P_MLP["MLP Layers"]
        P_ACTION["Action Head"]
    end
    
    subgraph VALUE["Value Network (Critic)"]
        V_MLP["MLP Layers<br/>(uses state)"]
        V_VALUE["Value Head"]
    end
    
    PIXELS --> CNN
    CNN --> P_FLATTEN
    P_FLATTEN --> P_MLP
    P_MLP --> P_ACTION
    
    STATE --> V_MLP
    V_MLP --> V_VALUE
```

**Diagram: Vision network architecture with asymmetric observations**

Sources: [rss2025/learning/train_jax_ppo.py:28](), [rss2025/learning/train_jax_ppo.py:142-150]()

---

## Tutorial Notebooks and Evaluation Utilities

The original release includes Jupyter notebooks under `rss2025/` demonstrating interactive simulation rollouts, environment inspection, and policy evaluation:
- Interactive JIT rollouts using `jax.lax.scan`.
- Video rendering and metric plotting via `mediapy` and TensorBoard callbacks.
- Checkpoint restoration and inference function generation using `make_inference_fn`.

Sources: [rss2025/learning/train_jax_ppo.py:463-539]()

---

# Page: Development and Infrastructure

# Development and Infrastructure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [mujoco_playground/docs/contributing.rst](mujoco_playground/docs/contributing.rst)
- [third_party/reaf_sim/Makefile](third_party/reaf_sim/Makefile)
- [third_party/reaf_sim/docs/contributing.rst](third_party/reaf_sim/docs/contributing.rst)

</details>



This page provides a high-level overview of the development workflows, build tooling, continuous integration, documentation generation, testing infrastructure, and profiling mechanisms used across the MuJoCo Playground repository and its vendored simulation dependency (`third_party/reaf_sim`) [AGENTS.md:54-57](). Development is centered around modern Python tooling (`uv`), strict static analysis, parallelized testing with `pytest`, and containerized or headless CI runners [Makefile:1-58]().

As a parent page, this document outlines the core infrastructure components and links to dedicated child sections for deep technical details.

Sources: [Makefile:1-58](), [AGENTS.md:1-57](), [mujoco_playground/docs/contributing.rst:1-48]()

---

## 7.1 Build, Dependencies and Tooling

Dependency management, virtual environment provisioning, and local developer tasks are coordinated via `uv` and custom `Makefile` targets [Makefile:1-58](), [AGENTS.md:1-27](). Python 3.12–3.13 is required [AGENTS.md:3](). The repository supports multiple hardware configurations through `uv` dependency groups and optional extras (such as `--extra rl`, `--extra so101`, and `--extra yam`) [AGENTS.md:3](). Code formatting, linting, and type checking are enforced via pre-commit hooks using tools like `pyink`, `isort`, and `pyrefly` [AGENTS.md:8-9, 21]().

```mermaid
graph TB
    subgraph "Build & Tooling Pipeline [Code Entity Space]"
        MK["Makefile targets\nsync / sync-cu12 / sync-cpu"] --> UV["uv package manager\npyproject.toml & uv.lock"]
        UV --> VENV[".venv virtual environment"]
        VENV --> FORMAT["Code Formatters\npyink & isort"]
        VENV --> CHECK["Type Checkers & Linters\npyrefly & check-imports"]
        VENV --> PRECOMMIT["Pre-commit Hooks\npre-commit run -a"]
    end
```

For detailed guides on `pyproject.toml` and `uv.lock` configurations, source indexes, overrides, Makefile commands, and formatting utilities, see [Build, Dependencies and Tooling](#7.1).

Sources: [Makefile:1-58](), [AGENTS.md:1-27](), [mujoco_playground/docs/contributing.rst:18-48]()

---

## 7.2 CI/CD, Testing and Releases

Automated testing and continuous integration validate code correctness across multiple target platforms. The test suite leverages `pytest` with parallel execution (`-n auto`) and worker stealing across test directories [Makefile:38-41](). For headless environments, MuJoCo rendering uses `MUJOCO_GL=osmesa` on Linux nodes [Makefile:30-32](). Optional imports are validated via `make check-imports` to ensure hardware SDK extras never load at module scope [Makefile:45-49]().

```mermaid
graph TB
    subgraph "Testing & CI Pipeline [Code Entity Space]"
        TEST["make test\npytest mujoco_playground/"] --> GL["Environment Variable\nMUJOCO_GL=osmesa"]
        GL --> WORKERS["Parallel Runners\n-n auto --dist worksteal"]
        WORKERS --> IMPORTS["Import Verification\nmujoco_playground.import_check"]
        IMPORTS --> CI["GitHub Actions Workflows\nci.yml & pypi.yml"]
    end
```

For complete documentation on GitHub Actions configuration, test matrix setups, test layouts, release workflows, and changelog maintenance, see [CI/CD, Testing and Releases](#7.2).

Sources: [Makefile:30-49](), [mujoco_playground/docs/contributing.rst:40-58]()

---

## 7.3 Documentation and Profiling

Documentation is generated using Sphinx within `mujoco_playground/docs` and `third_party/reaf_sim/docs`, supporting local preview servers via `make docs` and `make serve-docs` [Makefile:52-58](). Performance analysis and benchmarking are supported through dedicated scripts under `profiling/` and `_src/benchmark.py`, tracking simulation throughput and rendering bottlenecks [.gitignore:12-14](), [Makefile:52-58]().

For a complete walkthrough of Sphinx configuration, ReadTheDocs integration, user guides, profiling scripts, and benchmark configurations, see [Documentation and Profiling](#7.3).

Sources: [.gitignore:12-14](), [Makefile:52-58](), [mujoco_playground/docs/contributing.rst:44-47]()

---

# Page: Build, Dependencies and Tooling

# Build, Dependencies and Tooling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [AGENTS.md](AGENTS.md)
- [Makefile](Makefile)
- [mujoco_playground/docs/contributing.rst](mujoco_playground/docs/contributing.rst)
- [mujoco_playground/docs/docs_test.py](mujoco_playground/docs/docs_test.py)
- [pyproject.toml](pyproject.toml)
- [third_party/reaf_sim/.pre-commit-config.yaml](third_party/reaf_sim/.pre-commit-config.yaml)
- [third_party/reaf_sim/Makefile](third_party/reaf_sim/Makefile)
- [third_party/reaf_sim/docs/contributing.rst](third_party/reaf_sim/docs/contributing.rst)
- [third_party/reaf_sim/docs/docs_test.py](third_party/reaf_sim/docs/docs_test.py)
- [third_party/reaf_sim/pyproject.toml](third_party/reaf_sim/pyproject.toml)
- [third_party/reaf_sim/uv.lock](third_party/reaf_sim/uv.lock)
- [uv.lock](uv.lock)

</details>



This page details the build system, dependency management, UV configuration, Makefile targets, and software quality tools for the MuJoCo Playground codebase and its vendored simulation dependency, `reaf-sim`.

## Purpose and Scope

The infrastructure is built around modern Python packaging standards (`pyproject.toml`, PEP 621), fast resolution via Astral's `uv`, and rigorous quality enforcement through pre-commit hooks, formatting, linting, and type checking (`pyink`, `isort`, `pylint`, `pyrefly`). Both the root package (`playground`) and the simulation framework (`reaf-sim`) maintain distinct configuration boundaries while sharing common tooling approaches.

---

## 1. Project Dependencies and `pyproject.toml`

The root package and `third_party/reaf_sim` each define a `pyproject.toml` controlling dependencies, optional extensions, and tool configurations.

### Root Package Configuration
The root package requires Python `>=3.12,<3.14` [pyproject.toml:5](). Core dependencies include `reaf`, `reaf-sim`, `mujoco_warp`, `gdm_robotics`, `absl-py`, `torch`, `mujoco[sysid]`, and `warp-lang` [pyproject.toml:19-28]().

Optional dependencies group hardware-specific drivers and environment features:
- **`rl`**: Reinforcement learning libraries including `rsl-rl-lib==5.4.2`, `tensorboard`, `tensorboardX`, and `tensordict` [pyproject.toml:31-36]().
- **`real`**: Real-robot logging and visualization with `safari-sdk` and `rerun-sdk` [pyproject.toml:39-42]().
- **`identify`**: Hardware serial port and camera identification (`pyserial`, `opencv-python-headless`) [pyproject.toml:45-49]().
- **`feetech` & `i2rt`**: Servo and motor bus drivers for specific robot families [pyproject.toml:55-68]().
- **Robot Aliases (`so101`, `yam`)**: Convenient shorthands combining identify and driver extras [pyproject.toml:70-81]().

Dependency groups (`dev`, `cu12`, `cpu`) configure testing utilities, development linters, and PyTorch execution targets [pyproject.toml:88-106]().

Sources:
- `pyproject.toml:1-110`

### `reaf-sim` Package Configuration
The vendored simulation module under `third_party/reaf_sim/pyproject.toml` targets Python `>=3.12,<3.15` [third_party/reaf_sim/pyproject.toml:9](). It depends on core simulation components such as `dm-env`, `dm-tree`, `immutabledict`, `mujoco`, `mujoco_warp`, `reaf`, `torch`, `warp-lang`, and platform-conditional `warp-optix` [third_party/reaf_sim/pyproject.toml:24-37]().

Sources:
- `third_party/reaf_sim/pyproject.toml:1-57`

---

## 2. UV Lockfiles, Sources, Indexes, and Overrides

Dependency resolution and reproducibility are managed using `uv.lock` files at both the repository root and inside `third_party/reaf_sim`.

### Custom Indexes and Sources
Both packages define specialized Python package indexes and source mappings to fetch hardware-accelerated bindings and pre-release libraries:
- **PyPI Default**: Primary package repository.
- **Nvidia Index**: Source for NVIDIA-hosted packages (`warp-lang`) [pyproject.toml:132-135]() [third_party/reaf_sim/pyproject.toml:86-89]().
- **PyTorch Channels**: Explicit CPU and CUDA (`cu129`) wheels for `torch` [pyproject.toml:137-145]() [third_party/reaf_sim/pyproject.toml:90-98]().
- **MuJoCo Index**: Special channel for MuJoCo distribution wheels [pyproject.toml:147-150]() [third_party/reaf_sim/pyproject.toml:100-103]().
- **Git / Local Sources**: Maps `reaf-sim` to an editable local path (`third_party/reaf_sim`), and pulls `mujoco_warp`, `gdm_robotics`, and `i2rt` directly from designated Git repositories and tags [pyproject.toml:151-158]() [third_party/reaf_sim/pyproject.toml:104-108]().

### Overrides and Conflicts
- **Conflicts**: Explicitly prevents simultaneous installation of `cu12` and `cpu` dependency groups [pyproject.toml:116-118]() [third_party/reaf_sim/pyproject.toml:77-79]().
- **Overrides**: The root `pyproject.toml` handles cross-platform library quirks via `override-dependencies` [pyproject.toml:123-126]():
  - `evdev` is restricted to Linux platforms (`sys_platform == 'linux'`) to prevent build failures on macOS.
  - `ruckig` is pinned to `>=0.15.3` to ensure compatibility with pre-built wheels under newer build backends.

Sources:
- `pyproject.toml:115-163`
- `uv.lock:1-24`
- `third_party/reaf_sim/pyproject.toml:76-113`

---

## 3. Makefile Targets and Developer Workflows

Common developer operations are defined in the repository `Makefile` [Makefile:1-58]() and `third_party/reaf_sim/Makefile` [third_party/reaf_sim/Makefile:1-48]().

```mermaid
graph TD
    A["Developer Action"] --> B{"Makefile Target"}
    B -->|make sync| C["uv sync --extra rl --group dev"]
    B -->|make sync-cu12| D["uv sync --group cu12 --extra rl --group dev + Warp CUDA link"]
    B -->|make sync-cpu| E["uv sync --group cpu --extra rl --group dev"]
    B -->|make format| F["pyink + isort"]
    B -->|make typecheck| G["pybind11 stubgen + pyrefly check"]
    B -->|make test| H["MUJOCO_GL_ENV + pytest"]
    B -->|make check-imports| I["Isolated import validation (.venv-no-extras)"]
    B -->|make docs| J["Sphinx HTML generation"]

    subspan[Sources]
    style A fill:none,stroke:none
```
Sources:
- `Makefile:1-59`
- `third_party/reaf_sim/Makefile:1-49`

### Key Makefile Commands
- `make sync` / `make install`: Sets up development environments with reinforcement learning extras and GPU/default configurations [Makefile:1-3]() [third_party/reaf_sim/Makefile:1-3]().
- `make sync-cu12` / `make install-cu12`: Cleans conflicting NVIDIA packages and installs CUDA 12 compatible PyTorch and `warp-lang` wheels [Makefile:5-9]() [third_party/reaf_sim/Makefile:5-9]().
- `make format`: Executes `pyink` and `isort` across the codebase [Makefile:15-18]() [third_party/reaf_sim/Makefile:15-18]().
- `make typecheck`: Generates MuJoCo `pybind11` typings and runs `pyrefly` type validation [Makefile:20-26]() [third_party/reaf_sim/Makefile:20-26]().
- `make test`: Runs `pytest` in parallel with workspace work-stealing and headless `OSMesa` rendering configured on Linux platforms [Makefile:30-41]() [third_party/reaf_sim/Makefile:30-38]().
- `make check-imports`: Verifies that optional hardware and RL dependencies are never imported at module scope [Makefile:43-48]().

---

## 4. Formatting, Linting, and Type Tools

The codebase enforces strict styling rules and type annotations using a collection of modern tooling configurations.

```mermaid
graph TD
    subgraph "Quality Enforcement Pipeline"
        P[Pre-commit / Makefile] --> I[isort]
        P --> K[pyink]
        P --> T[pyrefly]
        P --> L[pylint / Check Imports]
    end

    subgraph "Tool Configuration Targets"
        I -->|tool.isort| IS[Force single line, line_length = 200]
        K -->|tool.pyink| PI[Line length = 80, indent = 2, majority quotes]
        T -->|tool.pyrefly| PF[Strict unannotated defs, path search rules]
    end

    Sources: pyproject.toml:164-233, third_party/reaf_sim/pyproject.toml:114-169
```
Sources:
- `pyproject.toml:164-233`
- `third_party/reaf_sim/pyproject.toml:114-169`

### Configuration Specifics
- **`isort`**: Configured with `force_single_line = true` and custom third-party module definitions to separate imports cleanly [pyproject.toml:164-171]().
- **`pyink`**: Enforces an 80-character line length limit, 2-space indentation (`pyink-indentation = 2`), and unstable formatting features [pyproject.toml:173-176](). Exclusions protect vendored dependencies and legacy snapshots (`rss2025/`, `third_party/`, `mujoco_menagerie`) [pyproject.toml:179-185]().
- **`pyrefly`**: Performs type checking across `mujoco_playground`, `profiling`, and `reaf` packages [pyproject.toml:187-195](). Unannotated definitions must be checked (`check-unannotated-defs = true`) [pyproject.toml:189](), while specific third-party modules without stubs are replaced with `Any` [pyproject.toml:207-219]().

---

## 5. Summary of Code Entities and Configuration Files

| Component / Tool | Primary File Path | Role & Description |
| :--- | :--- | :--- |
| **Root Package Spec** | `pyproject.toml` [pyproject.toml:1-110]() | Project metadata, core dependencies, optional hardware extras, and group configurations. |
| **Simulation Package Spec** | `third_party/reaf_sim/pyproject.toml` [third_party/reaf_sim/pyproject.toml:1-57]() | Metadata and dependencies for the vendored `reaf-sim` submodule. |
| **Root Dependency Lock** | `uv.lock` [uv.lock:1-24]() | Pinned exact package resolutions and override directives for the playground. |
| **Root Task Automation** | `Makefile` [Makefile:1-58]() | Automation targets for synchronization, testing, formatting, type checking, and documentation. |
| **Documentation Test** | `mujoco_playground/docs/docs_test.py` [mujoco_playground/docs/docs_test.py:1-76]() | Sphinx build verification test ensuring documentation compiles correctly. |

Sources:
- `pyproject.toml:1-233`
- `Makefile:1-59`
- `mujoco_playground/docs/docs_test.py:1-77`

---

# Page: CI/CD, Testing and Releases

# CI/CD, Testing and Releases

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pypi.yml](.github/workflows/pypi.yml)
- [mujoco_playground/docs/changelog.rst](mujoco_playground/docs/changelog.rst)
- [third_party/reaf_sim/.github/workflows/ci.yml](third_party/reaf_sim/.github/workflows/ci.yml)
- [third_party/reaf_sim/.github/workflows/pypi.yml](third_party/reaf_sim/.github/workflows/pypi.yml)
- [third_party/reaf_sim/docs/changelog.rst](third_party/reaf_sim/docs/changelog.rst)

</details>



## Purpose and Scope

This document details the continuous integration (CI) pipelines, test infrastructure, headless rendering configurations, notification hooks, continuous deployment (CD) workflows, and semantic versioning changelogs for MuJoCo Playground and the vendored `reaf-sim` simulation framework. It covers GitHub Actions workflow matrix jobs across Python versions, software-rendered testing via OSMesa, team chat failure alerting, PyPI Trusted Publishing releases, and test conventions.

---

## GitHub Actions CI Workflows and Matrix Jobs

Continuous integration across both the root repository (`mujoco_playground`) and the vendored `reaf_sim` package (`third_party/reaf_sim`) is driven by GitHub Actions workflow configurations [.github/workflows/ci.yml:1-91](), [third_party/reaf_sim/.github/workflows/ci.yml:1-91]().

### Workflow Jobs Structure

The primary CI pipeline (`ci.yml`) is structured into three distinct execution jobs:
1. **`pre-commit`**: Executes static analysis, code linting, and formatting checks via pre-commit hooks [.github/workflows/ci.yml:13-42]().
2. **`test`**: A matrix-based test job running across multiple Python versions (`3.12` and `3.13` for the root repository; `3.12`, `3.13`, and `3.14` for `third_party/reaf_sim`) [.github/workflows/ci.yml:43-81](), [third_party/reaf_sim/.github/workflows/ci.yml:43-81]().
3. **`ci`**: An aggregator status check that depends on matrix completion and enforces test success [.github/workflows/ci.yml:82-91](), [third_party/reaf_sim/.github/workflows/ci.yml:82-91]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        PR["Pull Request / Push to main"]
    end
    
    subgraph "Code Entity Space (.github/workflows/ci.yml)"
        PC["Job: pre-commit<br/>.github/workflows/ci.yml:13"]
        TST["Job: test (Matrix)<br/>.github/workflows/ci.yml:43"]
        AGG["Job: ci (Aggregator)<br/>.github/workflows/ci.yml:83"]
    end
    
    PR --> PC
    PR --> TST
    TST --> AGG
```
Sources: [.github/workflows/ci.yml:1-91](), [third_party/reaf_sim/.github/workflows/ci.yml:1-91]()

### Headless OSMesa Rendering in CI

Because GPU hardware is unavailable on standard GitHub Actions runners (`runs-on: ubuntu-latest`), headless software rendering is provisioned by installing `libosmesa6-dev` prior to test execution [.github/workflows/ci.yml:55-58](), [third_party/reaf_sim/.github/workflows/ci.yml:55-58](). This enables MuJoCo and MuJoCo Warp camera rendering, sensor verification, and Studio inspector tests without physical display hardware.

Sources: [.github/workflows/ci.yml:55-58](), [third_party/reaf_sim/.github/workflows/ci.yml:55-58]()

### Team Chat Failure Notifications

Both the `pre-commit` and `test` jobs incorporate conditional failure notification steps [.github/workflows/ci.yml:35-41](), [.github/workflows/ci.yml:74-80](). When a push to the `main` branch fails, the workflows invoke Google DeepMind's internal chat notification action (`google-deepmind/mujoco/.github/actions/notify-chat@main`) passing service account secrets and space IDs (`spaces/AAQAvblqAtM`) [.github/workflows/ci.yml:35-41]().

Sources: [.github/workflows/ci.yml:35-41](), [.github/workflows/ci.yml:74-80]()

---

## PyPI Release Workflows (`pypi.yml`)

Publishing packages to PyPI is automated via `.github/workflows/pypi.yml` for both the root package and `reaf_sim` [.github/workflows/pypi.yml:1-41](), [third_party/reaf_sim/.github/workflows/pypi.yml:1-41]().

### Release Triggers and Publishing Pipeline

The release workflow is triggered on pushes matching version tags (`tags: "v*"`) or via manual workflow dispatch [.github/workflows/pypi.yml:6-10]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        TAG["Git Tag v* Pushed"]
        DISPATCH["Workflow Dispatch"]
    end
    
    subgraph "Code Entity Space (.github/workflows/pypi.yml)"
        GHREL["GitHub Release Creation<br/>.github/workflows/pypi.yml:26"]
        BUILD["uv build<br/>.github/workflows/pypi.yml:38"]
        PUB["uv publish<br/>.github/workflows/pypi.yml:38"]
    end
    
    TAG --> GHREL
    DISPATCH --> BUILD
    GHREL --> BUILD
    BUILD --> PUB
```
Sources: [.github/workflows/pypi.yml:1-41]()

- **Environment Setup**: Configures Python 3.12 and `uv` using `astral-sh/setup-uv` [.github/workflows/pypi.yml:22-25]().
- **GitHub Release Generation**: Automatically checks for existing releases using `gh release view` or creates a new release via `gh release create` with release notes linking to the documentation changelog [.github/workflows/pypi.yml:26-36]().
- **Build and Publish**: Compiles package distributions using `uv build` and publishes to PyPI using Trusted Publishing (`id-token: write`) via `uv publish --check-url https://pypi.org/simple/` [.github/workflows/pypi.yml:16-41]().

Sources: [.github/workflows/pypi.yml:1-41](), [third_party/reaf_sim/.github/workflows/pypi.yml:1-41]()

---

## Pytest Conventions and Test Execution

Unit tests across MuJoCo Playground verify environment lifecycles, device layers, sensor measurement processing, and task reward functions using `pytest`.

### Test Execution via Makefiles

Dependencies are synchronized for CPU testing using `make sync-cpu` (or `make install-cpu` in `reaf_sim`), followed by test suite execution via `make test` [.github/workflows/ci.yml:29-32](), [third_party/reaf_sim/.github/workflows/ci.yml:29-32]().

Sources: [.github/workflows/ci.yml:29-32](), [third_party/reaf_sim/.github/workflows/ci.yml:29-32]()

---

## Semantic Versioning and Changelogs

Both MuJoCo Playground and `reaf-sim` adhere to MuJoCo's semantic versioning guidelines (`SUPERMAJOR.MAJOR.MINOR_OR_PATCH`) [mujoco_playground/docs/changelog.rst:4-6](), [third_party/reaf_sim/docs/changelog.rst:1-108]().

### Changelog Structure

Changelogs are maintained in reStructuredText format (`docs/changelog.rst`) for both repositories:
- **`mujoco_playground/docs/changelog.rst`**: Tracks playground-specific releases, robot integrations (SO-101, YAM, Trossen WXAI, Unitree G1), RSL-RL training, teleop, and `mujoco.sysid` updates [mujoco_playground/docs/changelog.rst:1-25]().
- **`third_party/reaf_sim/docs/changelog.rst`**: Records core `reaf-sim` (`reaf.simulation.torch`) updates, including device lifecycle refactors (`on_substep`, `on_step`, `on_begin_stepping`, `get_measurements`), metric providers, tactile device smoothing, and OptiX backend support [third_party/reaf_sim/docs/changelog.rst:1-108]().

Sources: [mujoco_playground/docs/changelog.rst:1-25](), [third_party/reaf_sim/docs/changelog.rst:1-108]()

---

# Page: Documentation and Profiling

# Documentation and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.readthedocs.yaml](.readthedocs.yaml)
- [mujoco_playground/_src/benchmark.py](mujoco_playground/_src/benchmark.py)
- [mujoco_playground/_src/rl/env_registry_test.py](mujoco_playground/_src/rl/env_registry_test.py)
- [mujoco_playground/_src/sim/asset_loader.py](mujoco_playground/_src/sim/asset_loader.py)
- [mujoco_playground/_src/sim/asset_test.py](mujoco_playground/_src/sim/asset_test.py)
- [mujoco_playground/_src/xpu.py](mujoco_playground/_src/xpu.py)
- [mujoco_playground/_src/xpu_test.py](mujoco_playground/_src/xpu_test.py)
- [mujoco_playground/docs/index.rst](mujoco_playground/docs/index.rst)
- [mujoco_playground/docs/sim2real.rst](mujoco_playground/docs/sim2real.rst)
- [profiling/benchmark.py](profiling/benchmark.py)
- [profiling/testspeed.py](profiling/testspeed.py)
- [third_party/reaf_sim/docs/conf.py](third_party/reaf_sim/docs/conf.py)
- [third_party/reaf_sim/docs/requirements.txt](third_party/reaf_sim/docs/requirements.txt)

</details>



## 1. Overview and Scope
The documentation and profiling subsystem of MuJoCo Playground encompasses the Sphinx documentation builder configuration, ReadTheDocs integration, user guide structure, and performance profiling/benchmarking pipelines (`_src/benchmark.py`, `profiling/benchmark.py`, and `testspeed.py`). It ensures comprehensive API referencing, interactive tutorials, and reproducible performance measurement across PyTorch and MuJoCo Warp simulation workloads.

Sources: `[mujoco_playground/docs/index.rst:1-74]`, `[third_proxy/reaf_sim/docs/conf.py:1-279]`, `[mujoco_playground/_src/benchmark.py:1-221]`

---

## 2. Sphinx Documentation and ReadTheDocs Configuration
The documentation pipeline relies on Sphinx, utilizing custom mock imports, docstring processors, and multi-repository source inclusion to merge `mujoco_playground` user guides with the core `reaf-sim` API reference.

### 2.1 Configuration and Mocking (`conf.py`)
`third_party/reaf_sim/docs/conf.py` configures Sphinx extensions (`sphinx.ext.autodoc`, `sphinx.ext.napoleon`, `sphinx_copybutton`) and mocks external C++ and Python dependencies (`absl`, `dm_env`, `mujoco`, `mujoco_warp`, `torch`, `warp`, etc.) to enable documentation builds without requiring full GPU acceleration stacks in CI environments [third_party/reaf_sim/docs/conf.py:27-40](). It also evicts preloaded modules from `sys.modules` to prevent import contamination during in-process test runs [third_party/reaf_sim/docs/conf.py:42-49]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        CONF["third_party/reaf_sim/docs/conf.py"]
        MOCK["autodoc_mock_imports<br/>third_party/reaf_sim/docs/conf.py:27-40"]
        FETCH["_fetch_playground_docs<br/>third_party/reaf_sim/docs/conf.py:171-192"]
        CLEAN["_cleanup_playground_docs<br/>third_party/reaf_sim/docs/conf.py:194-201"]
    end
    
    subgraph "Natural Language Space"
        INSPECTION["Evict Preloaded Modules from sys.modules"]
        MOCK_BINDING["Mock External C++ Extensions (Warp/MuJoCo)"]
        DOC_MERGE["Copy mujoco_playground/docs into Sphinx Source Tree"]
        HTML_BUILD["Build HTML Documentation via ReadTheDocs"]
    end
    
    CONF --> INSPECTION
    INSPECTION --> MOCK
    MOCK --> MOCK_BINDING
    CONF --> FETCH
    FETCH --> DOC_MERGE
    DOC_MERGE --> HTML_BUILD
    FETCH --> CLEAN
```

Sources: `[third_party/reaf_sim/docs/conf.py:27-201]`

### 2.2 ReadTheDocs Integration
ReadTheDocs is configured via `[.readthedocs.yaml]()` targeting Ubuntu 24.04 with Python 3.12 `[.readthedocs.yaml:16-20]`. It installs dependencies specified in `third_party/reaf_sim/docs/requirements.txt` (`Sphinx>=7.4.7`, `pydata-sphinx-theme`, `sphinx-copybutton`) and builds using `third_party/reaf_sim/docs/conf.py` `[.readthedocs.yaml:21-27]`.

Sources: `[.readthedocs.yaml:1-28]`, `[third_party/reaf_sim/docs/requirements.txt:1-4]`

---

## 3. User Guide Structure and Highlights
The user guide is structured around quickstarts, installation workflows, and high-level feature documentation. `mujoco_playground/docs/index.rst` serves as the root entry point, providing installation instructions using `uv` and `make` targets (`sync`, `sync-cu12`, `sync-cpu`) along with code snippets for training and playback [mujoco_playground/docs/index.rst:10-37](). It features a visual gallery of demonstrations including whole-body motion tracking, teleoperation, system identification, and sim-to-real deployment [mujoco_playground/docs/index.rst:38-73]().

`mujoco_playground/docs/sim2real.rst` details the deployment pipeline for vision-based policies (e.g., `SO101PickCubeVision`) across simulation (`--mode=sim`) and physical hardware (`--mode=real`), accompanied by Rerun episodic logging and visualization [mujoco_playground/docs/sim2real.rst:6-57]().

```mermaid
graph LR
    subgraph "Code Entity Space"
        INDEX["index.rst<br/>mujoco_playground/docs/index.rst"]
        SIM2REAL["sim2real.rst<br/>mujoco_playground/docs/sim2real.rst"]
    end
    
    subgraph "Natural Language Space"
        QS["Quickstart Installation & uv Setup"]
        GALLERY["Visual Demonstration Showcase"]
        PIPELINE["Sim-to-Real Deployment & Homing Safety"]
        REPLAY["Rerun Log Replay and Visualization"]
    end
    
    INDEX --> QS
    INDEX --> GALLERY
    SIM2REAL --> PIPELINE
    SIM2REAL --> REPLAY
```

Sources: `[mujoco_playground/docs/index.rst:1-74]`, `[mujoco_playground/docs/sim2real.rst:1-58]`

---

## 4. Profiling and Benchmarking Subsystem
The performance evaluation infrastructure consists of core library routines in `mujoco_playground/_src/benchmark.py`, CLI benchmarking tools in `profiling/benchmark.py`, and speed testing utilities.

### 4.1 Core Benchmark Library (`_src/benchmark.py`)
`mujoco_playground/_src/benchmark.py` implements primitives for environment discovery, TensorBoard log parsing via `parse_tfevents`, GPU memory flushing (`clear_gpu_memory`), and throughput measurement (`testspeed`) [mujoco_playground/_src/benchmark.py:40-210](). The `testspeed` function executes warmup steps, measures pure physics throughput (`physics_sps`), environment stepping throughput (`env_sps`), and computes framework overhead percentages (`overhead_pct`) [mujoco_playground/_src/benchmark.py:106-209]().

```mermaid
graph TB
    subgraph "Code Entity Space"
        BM_SRC["_src/benchmark.py<br/>mujoco_playground/_src/benchmark.py"]
        DISCOVER["discover()<br/>mujoco_playground/_src/benchmark.py:77-104"]
        TESTSPEED["testspeed()<br/>mujoco_playground/_src/benchmark.py:106-210"]
        CLEAR["clear_gpu_memory()<br/>mujoco_playground/_src/benchmark.py:40-50"]
    end
    
    subgraph "Natural Language Space"
        REG_DISC["Discover Registered RL Environments"]
        WARM_STEP["Execute Warmup & Measure Physics SPS"]
        ENV_STEP["Execute Environment Step Rollouts & Env SPS"]
        METRIC_CALC["Compute Framework Overhead % & GPU Stats"]
    end
    
    BM_SRC --> DISCOVER
    DISCOVER --> REG_DISC
    BM_SRC --> TESTSPEED
    TESTSPEED --> WARM_STEP
    WARM_STEP --> ENV_STEP
    ENV_STEP --> METRIC_CALC
    BM_SRC --> CLEAR
```

Sources: `[mujoco_playground/_src/benchmark.py:40-210]`

### 4.2 Profiling Execution Script (`profiling/benchmark.py`)
`profiling/benchmark.py` provides a command-line wrapper that coordinates single-GPU RL training benchmarks across registered environments [profiling/benchmark.py:14-112](). It supports regex filtering (`--filter`), device selection (`--device`), timeout overrides (`--timeout_sec`), and JSON output formatting (`--json`) [profiling/benchmark.py:37-73]().

Sources: `[profiling/benchmark.py:1-112]`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [mujoco_playground/docs/robots.rst](mujoco_playground/docs/robots.rst)
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md](mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md)
- [pyproject.toml](pyproject.toml)
- [third_party/reaf_sim/README.md](third_party/reaf_sim/README.md)
- [third_party/reaf_sim/docs/changelog.rst](third_party/reaf_sim/docs/changelog.rst)
- [third_party/reaf_sim/docs/index.rst](third_party/reaf_sim/docs/index.rst)
- [uv.lock](uv.lock)

</details>



## Purpose and Scope

This page defines codebase-specific terms, jargon, abbreviations, and domain concepts used throughout `mujoco_playground`. It serves as a comprehensive technical reference for developers and researchers navigating the architecture, environment suites, simulation backends, hardware drivers, and training pipelines.

---

## Architecture and Framework Core

### REAF
The Robotics Environment Authoring Framework, an overarching conceptual architecture used to design and structure modular robotics simulation environments with clean boundaries between environment setup, sensors, and task logic.
- **Code Reference:** Referenced as the foundational design paradigm in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:8-8]().

### reaf-sim
The vendored PyTorch-based simulation environment framework (`third_party/reaf_sim`) built on MuJoCo and MuJoCo Warp, providing batched execution and hardware-abstracted environment definitions.
- **Code Reference:** Declared as a local editable source dependency in `pyproject.toml` [pyproject.toml:152-152]().

### DeviceLayer
The hardware-abstraction layer (`DeviceLayer`) that wraps simulation mechanisms in an interface mirroring physical sensors and actuators, decoupling hardware I/O from high-level task logic.
- **Code Reference:** Defined via dataclasses in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:10-10]() and configured in `flat_scene.Environment` [third_party/reaf_sim/README.md:32-46]().

### TaskLayer
The task logic component responsible for defining the Markov Decision Process (MDP) terms, including action processing, observation construction, termination conditions, and functional rewards, without direct access to privileged simulation states.
- **Code Reference:** Described in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:10-10]().

### FeatureProducer
An abstract base class or component responsible for extracting raw intermediate features from sensor and device measurements before they are transformed into final policy observations.
- **Code Reference:** Implements lifecycle hooks like `on_step` and `on_begin_stepping` [third_party/reaf_sim/docs/changelog.rst:16-18]().

### ObsGroup
A structured configuration grouping observations into logical dictionaries or vector spaces (such as state, vision, or privileged observations) for policy consumption.
- **Code Reference:** Handled by observation adapters and functional pipelines in `third_party/reaf_sim`.

### nworld
The batch dimension representing the number of parallel simulation worlds executed simultaneously on the CPU or GPU device.
- **Code Reference:** Configured in `flat_scene.Sim` (e.g., `--overrides='{"nworld": 64}'`) [README.md:104-104]() and `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:31-31]().

### xpu_device
The target execution compute device specifier (e.g., `"cuda:0"` or `"cpu"`) indicating where PyTorch tensors and MuJoCo Warp simulation buffers reside.
- **Code Reference:** Passed to the simulation configuration in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:31-31]().

### flat_scene
A high-level configuration API used to compose environments, simulation backends (`Sim`), device layers (`DeviceLayer`), and components into a unified build target (`build_env`).
- **Code Reference:** Imported from `reaf.simulation.torch` in `third_party/reaf_sim/README.md` [third_party/reaf_sim/README.md:23-49]().

### AutoResetMode
The execution policy governing how parallel environments reset upon termination (e.g., synchronous resetting vs. partial/asynchronous reset modes like `AutoResetMode.NO_SYNC`).
- **Code Reference:** Referenced in `third_party/reaf_sim/docs/changelog.rst` [third_party/reaf_sim/docs/changelog.rst:34-34]().

Sources:
- [pyproject.toml:152-152]()
- [README.md:104-104]()
- [third_party/reaf_sim/README.md:8-49]()
- [third_party/reaf_sim/docs/changelog.rst:16-34]()

---

## Natural Language to Code Entity Mapping (Architecture)

The following diagram associates high-level architecture concepts with their concrete code entities in `reaf-sim` and `mujoco_playground`.

```mermaid
graph TD
    NL_Framework["REAF / reaf-sim Framework"] --> CE_Framework["third_party/reaf_sim"]
    NL_DeviceLayer["Device Layer Abstraction"] --> CE_DeviceLayer["flat_scene.DeviceLayer"]
    NL_TaskLayer["Task MDP Logic"] --> CE_TaskLayer["reaf.simulation.torch.TaskLayer"]
    NL_FlatScene["Flat Scene API"] --> CE_FlatScene["flat_scene.build_env"]

    classDef default stroke:#000,fill:#fff;
```
Sources:
- [pyproject.toml:152-152]()
- [third_party/reaf_sim/README.md:8-49]()

---

## Simulation Backends and Visualization

### MuJoCo Warp
An accelerated physics simulation backend leveraging NVIDIA Warp kernels to run batched MuJoCo simulations efficiently on GPUs.
- **Code Reference:** Specified via `impl="warp"` in `flat_scene.Sim` [third_party/reaf_sim/README.md:31-31]() and declared in `pyproject.toml` [pyproject.toml:22-22]().

### MJX
The legacy JAX-accelerated MuJoCo backend utilized in the frozen `rss2025/` snapshot for JAX/Brax workflows.
- **Code Reference:** Maintained under the `rss2025/` directory [README.md:52-53]().

### OptiX backend
An optional high-performance ray-traced rendering backend using NVIDIA RTX GPU acceleration via `warp-optix` for camera devices.
- **Code Reference:** Enabled via `backend="optix"` in `CameraDevice` configurations [third_party/reaf_sim/docs/changelog.rst:7-9]().

### MuJoCo Studio
An interactive web-based and native viewer integration used for inspecting rollouts, rendering tactile plots, and visualizing active policies.
- **Code Reference:** Referenced in `README.md` [README.md:92-111]() and `third_party/reaf_sim/docs/changelog.rst` [third_party/reaf_sim/docs/changelog.rst:80-81]().

### rss2025
The frozen legacy snapshot containing original JAX/MJX environments and Brax training scripts.
- **Code Reference:** Located at `rss2025/` [README.md:52-53]() and excluded from modern pyproject test paths [pyproject.toml:235-239]().

Sources:
- [pyproject.toml:22-22]()
- [pyproject.toml:235-239]()
- [README.md:52-53]()
- [README.md:92-111]()
- [third_party/reaf_sim/README.md:31-31]()
- [third_party/reaf_sim/docs/changelog.rst:7-9]()
- [third_party/reaf_sim/docs/changelog.rst:80-81]()

---

## Actuators, Sensors, and State Dynamics

### set_const / SetConstLevel
A mechanism for tracking and updating constant simulation parameters or constraints across parallel model instances.
- **Code Reference:** Tracked via `SetConstLevel` handling in `TorchWrapper` and `ActuatorDevice` [README.md:8-10]().

### env_mask
A boolean tensor mask applied during environment steps or resets to distinguish active parallel worlds from those requiring default restoration or masking out.
- **Code Reference:** Used for default restoration and partial reset tracking in `third_party/reaf_sim`.

### MIMO actuator
Multi-Input Multi-Output actuator configurations (such as `<dcmotor>` specs) mapped directly through compiled MuJoCo models.
- **Code Reference:** Supported in `TorchWrapper` and `ActuatorDevice` [third_party/reaf_sim/docs/changelog.rst:83-84]().

### episodic bias
Domain randomization or sensor calibration offsets injected at the beginning of an episode to simulate real-world sensor drift or calibration inaccuracies.
- **Code Reference:** Utilized in tasks like `SO101PickCubeVision` [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:75-76]().

### delay buffer
A temporal buffering mechanism in sensor processors that delays measurements to replicate hardware communication latencies.
- **Code Reference:** Implemented in stochastic substep measurement processors [third_party/reaf_sim/docs/changelog.rst:89-91]().

Sources:
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:75-76]()
- [third_party/reaf_sim/docs/changelog.rst:83-91]()

---

## Robots and Hardware Integration

### SO-101
A 5-DoF plus gripper follower and leader arm robotic system equipped with a wrist camera, supported in both simulation and real hardware modes.
- **Code Reference:** Defined under `mujoco_playground/robots/so101` and documented in `mujoco_playground/docs/robots.rst` [mujoco_playground/docs/robots.rst:18-21]().

### YAM
The I2RT YAM Pro robotic arm, a 6-DoF plus gripper system operating over a SocketCAN / `gs_usb` bus with a RealSense wrist camera.
- **Code Reference:** Defined under `mujoco_playground/robots/yam` and documented in `mujoco_playground/docs/robots.rst` [mujoco_playground/docs/robots.rst:22-25]().

### Feetech
The servo bus driver stack and communication protocol used for controlling Feetech smart servos on robots like the SO-101.
- **Code Reference:** Declared as an optional dependency extra `feetech` in `pyproject.toml` [pyproject.toml:55-58]().

### I2RT
The hardware SDK provided by I2RT Robotics for communicating with high-performance DM-motor arms over CAN bus interfaces.
- **Code Reference:** Declared as an optional dependency extra `i2rt` in `pyproject.toml` [pyproject.toml:62-68]().

### sysid
System identification tooling that fits simulated joint dynamics and physical parameters to logged real-hardware trajectories using `mujoco.sysid`.
- **Code Reference:** Documented in `README.md` [README.md:15-15]() and located under `mujoco_playground/tasks/sysid` [README.md:36-39]().

Sources:
- [pyproject.toml:55-68]()
- [README.md:15-15]()
- [README.md:36-39]()
- [mujoco_playground/docs/robots.rst:18-25]()

---

## Natural Language to Code Entity Mapping (Hardware and Training)

The following diagram maps high-level hardware, logging, and training concepts to their corresponding package paths and modules.

```mermaid
graph TD
    NL_RSLRL["RSL-RL Training Stack"] --> CE_RSLRL["mujoco_playground.rl.rsl_rl"]
    NL_SO101["SO-101 Sim & Real Driver"] --> CE_SO101["mujoco_playground.robots.so101"]
    NL_YAM["YAM Hardware Driver"] --> CE_YAM["mujoco_playground.robots.yam"]
    NL_Sysid["System Identification"] --> CE_Sysid["mujoco_playground.tasks.sysid"]

    classDef default stroke:#000,fill:#fff;
```
Sources:
- [README.md:13-17]()
- [mujoco_playground/docs/robots.rst:18-25]()

---

## Training and Logging Stacks

### RSL-RL
The Robotics Systems Lab Reinforcement Learning library, providing PyTorch-based On-Policy PPO training and playback runners.
- **Code Reference:** Declared in `pyproject.toml` optional dependencies `rl` [pyproject.toml:31-36]() and invoked via training entrypoints [README.md:101-110]().

### MCAP
A modular container format for multimodal robotics data logging, used to store episodic telemetry from simulation and real-hardware deployments.
- **Code Reference:** Declared under the `real` optional dependencies extra via `safari-sdk` [pyproject.toml:39-42]() and logged during deployment [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:82-84]().

### Rerun
An interactive visualization SDK used for replaying logged episodic MCAP files and inspecting spatial trajectory data locally.
- **Code Reference:** Included in the `real` optional dependency extra [pyproject.toml:39-42]() and invoked via `mujoco_playground.real.view_log` [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:86-90]().

Sources:
- [pyproject.toml:31-42]()
- [README.md:101-110]()
- [mujoco_playground/tasks/manipulation/pick_cube/so101/deploy/README.md:82-90]()