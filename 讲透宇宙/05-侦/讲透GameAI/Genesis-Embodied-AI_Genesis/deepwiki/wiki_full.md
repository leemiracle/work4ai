# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- RELEASE.md
- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py
- genesis/version.py
- pyproject.toml

</details>



This document provides a high-level introduction to the Genesis physics simulation platform (`genesis-world`), describing its architecture, core components, and how they interact to enable robotics and embodied AI applications. Genesis is a universal physics engine that integrates multiple specialized solvers into a unified framework, providing fast, cross-platform simulation capabilities with Python-friendly APIs [README.md:13]().

For detailed information about specific subsystems, see:
- Installation procedures and backend setup: [Installation and Setup](#1.1)
- Project organization and third-party dependencies: [Project Structure and Dependencies](#1.2)

Sources: [README.md:1-17](), [pyproject.toml:5-8]()

## What is Genesis?

Genesis is a comprehensive simulation platform designed for physical AI developments, robotics research, and embodied intelligence applications [README.md:13](). It combines four key capabilities:

1. **Universal Multi-Physics Engine**: A unified core supporting rigid bodies, finite element solids, material point method (MPM) materials, particle-based fluids and cloth, stable fluids, and static background objects [README.md:36]().
2. **Pythonic Robotics Simulation Platform**: Lightweight, ultra-fast Python API with support for parallel and heterogeneous simulation environments [README.md:33-35]().
3. **Flexible Rendering System**: Interchangeable rendering backends — photo-realistic ray tracing, research-focused ray tracing, and high-performance rasterization [README.md:37]().
4. **Cross-Platform Compute Backend**: The **Quadrants** compiler (`quadrants==1.3.3`) for JIT compiling physics kernels to CPU, CUDA, AMD ROCm, and Apple Metal platforms with zero-copy memory sharing to PyTorch for end-to-end differentiability and performance [pyproject.toml:13](), [README.md:13,38]().

Genesis is designed to scale from a single laptop GPU to datacenter-level clusters, balancing usability, extensibility, and cutting-edge performance [README.md:13]().

**Current stable version**: `1.4.5`
**Package name (PyPI)**: `genesis-world`
Sources: [README.md:1-17](), [pyproject.toml:5-13](), [genesis/version.py:1]()

## Core Design Principles

The architecture of Genesis embodies the following core principles:

| Principle | Implementation | Benefit |
|:----------------------|:-----------------------------------------------------------|:-----------------------------------------------------------------------|
| **Unified Physics** | Single `Simulator` manages specialized solvers [`genesis/engine/simulator.py:54`]() | Seamless multi-physics coupling with consistent API |
| **Solver Selectivity** | Solvers instantiated through scene configuration [`genesis/engine/scene.py:140`]() | Efficient simulation without configuration overhead |
| **GPU-First Design** | Quadrants JIT compilation to multiple GPU platforms | High-throughput parallel simulation capabilities [README.md:13,38]() |
| **Pythonic Interface** | High-level `gs.Scene`, `gs.Entity`, `gs.Sensor` classes | Easy to use for researchers; hides low-level details [README.md:33-35]() |
| **Parallel Environments**| Built-in batch support for multi-instance simulations | Accelerated training of robotics and RL agents [README.md:13,35]() |
| **Modular Rendering** | Rasterizer, RayTracer, BatchRenderer backends | Trade-offs between speed, quality, and batch rendering flexibility [README.md:37]() |

Sources: [README.md:33-40](), [genesis/engine/simulator.py:54-127](), [genesis/engine/scene.py:140-170]()

## High-Level System Architecture

The diagram below maps high-level user concepts to specific source code entities within the Genesis codebase:

Title: "Genesis System Architecture and Code Entity Mapping"
```mermaid
graph TB
  subgraph UserLayer["User Application Layer"]
    UserScript["User Script"]
    API["Python API<br/>`genesis`"]
  end

  subgraph CoreEngine["Core Simulation Engine"]
    Scene["Scene Orchestrator<br/>`genesis/engine/scene.py`"]
    Simulator["Physics Simulator<br/>`genesis/engine/simulator.py`"]

    subgraph Solvers["Physics Solvers"]
      RigidSolver["RigidSolver<br/>`genesis/engine/solvers/`"]
      FEMSolver["FEMSolver<br/>`genesis/engine/solvers/`"]
      MPMSolver["MPMSolver<br/>`genesis/engine/solvers/`"]
      SPHSolver["SPHSolver<br/>`genesis/engine/solvers/`"]
      PBDSolver["PBDSolver<br/>`genesis/engine/solvers/`"]
      SFSolver["SFSolver<br/>`genesis/engine/solvers/`"]
    end

    Coupler["Coupler<br/>`genesis/engine/solvers/couplers/`"]
  end

  subgraph EntityLayer["Entity Management"]
    EntityTypes["Entity Classes<br/>`genesis/engine/entities/`"]
  end

  subgraph RenderingLayer["Visualization & Rendering"]
    Visualizer["Visualizer<br/>`genesis/vis/`"]
  end

  subgraph SensorLayer["Sensor Framework"]
    SensorManager["SensorManager<br/>`genesis/engine/sensors/`"]
  end

  subgraph ComputeBackend["Compute Backend"]
    Quadrants["Quadrants Compiler<br/>`quadrants`"]
  end

  UserScript --> API
  API --> Scene
  Scene --> Simulator
  Scene --> EntityTypes
  Scene --> Visualizer
  Scene --> SensorManager

  Simulator --> RigidSolver & FEMSolver & MPMSolver & SPHSolver & PBDSolver & SFSolver
  Simulator --> Coupler

  EntityTypes --> Solvers
  Solvers --> Quadrants
```

This diagram illustrates the system stack from user code down to compute hardware. The `Scene` (`[genesis/engine/scene.py:140]()`) manages simulation state and orchestrates entities, visualization, and sensors, while the `Simulator` (`[genesis/engine/simulator.py:54]()`) coordinates multiple physics solvers.

Sources: [README.md:33-39](), [genesis/engine/scene.py:140-170](), [genesis/engine/simulator.py:54-127]()

## Supported Physics Domains

Genesis integrates multiple physics solvers specialized for different physical phenomena:

| Solver | Supported Materials | Features | Differentiability |
|:-------------|:----------------------------------|:----------------------------------------------------|:--------------------|
| **RigidSolver** | Rigid bodies, articulated robots | Joint constraints, MuJoCo compatible dynamics [pyproject.toml:28,109]() | Partial (forward) |
| **FEMSolver** | FEM.Elastic, FEM.Muscle | Tetrahedral FEM, implicit/explicit time integration| Partial |
| **MPMSolver** | MPM.Elastic, MPM.Liquid, MPM.Sand, MPM.Snow | Material point method, grid-particle coupling | Full support |
| **SPHSolver** | SPH fluids | WCSPH/DFSPH fluid dynamics | Planned |
| **PBDSolver** | Position-Based Dynamics | Cloth, soft body simulation | Planned |
| **SFSolver** | Stable Fluids (SF) | Grid-based smoke and gas simulation | Planned |

Solver coupling enables multi-physics scenarios through interaction mechanisms managed by the simulation core (`[genesis/engine/simulator.py:129-140]`).

Sources: [README.md:36](), [pyproject.toml:28,109](), [genesis/engine/simulator.py:105-140]()

## Compute Backend and Hardware Support

Genesis leverages the **Quadrants** compiler as its core compute backend (`quadrants==1.3.3`) [pyproject.toml:13()]. Quadrants compiles physics kernels written in Python down to optimized machine code for several platforms, supporting JIT compilation, GPU acceleration, and memory sharing with PyTorch [README.md:13,38]().

| Backend Code | Platform/Hardware | Platform Support | Performance Impact |
|:-----------------------|:--------------------------|:---------------------------------|:--------------------------------------------|
| `gs.backend.cpu` | CPU (multi-threaded) | All OSes | Baseline CPU performance |
| `gs.backend.cuda` | NVIDIA GPUs (CUDA) | Linux, Windows | High acceleration vs CPU |
| `gs.backend.amdgpu` | AMD GPUs (ROCm/HIP) | Linux | High acceleration vs CPU |
| `gs.backend.metal` | Apple Silicon GPUs | macOS | Apple Silicon acceleration |

Device selection is handled during initialization (`gs.init()`), with automatic fallback mechanisms.

Sources: [pyproject.toml:13](), [README.md:13,38]()

## Rendering and Visualization

Genesis includes multiple rendering backends providing flexible visualization options integrated as camera sensors within the simulation:

- **Rasterizer**: OpenGL / PyRender-based rasterizer for interactive viewing and quick previews [pyproject.toml:34-42](), [README.md:37]().
- **RayTracer**: LuisaRender-based ray tracer for high-quality photo-realistic rendering [README.md:37]().
- **BatchRenderer**: Madrona-based native batch renderer designed for reinforcement learning and large-scale data generation [pyproject.toml:77]().

Sources: [README.md:37](), [pyproject.toml:34-42,77]()

## Sensor Framework

The sensor system simulates proprioceptive and exteroceptive sensors, incorporating realistic noise and temporal delay models through dedicated managers and buffers (`[genesis/engine/sensors/manager.py]()`).

Title: "Sensor Pipeline Code Entity Mapping"
```mermaid
graph LR
  SimState["Simulation State<br/>`genesis/engine/simulator.py`"]
  SensorMgr["SensorManager<br/>`genesis/engine/sensors/`"]

  subgraph Sensors["Sensor Modules"]
    IMU["IMUSensor"]
    Contact["ContactSensor"]
    Raycaster["RaycasterSensor"]
  end

  RingBuffer["TensorRingBuffer"]
  Noise["Noise Pipeline"]
  Output["Measured Output"]

  SimState --> SensorMgr
  SensorMgr --> Sensors
  Sensors --> RingBuffer
  RingBuffer --> Noise
  Noise --> Output
```

Sources: [README.md:35](), [genesis/engine/simulator.py:145](), [RELEASE.md:93]()

## Installation and Setup

Genesis requires Python 3.10 through 3.13 and depends on core libraries including Quadrants (`1.3.3`), PyTorch, and MuJoCo (`>=3.10.0`) [pyproject.toml:10,13,28,109]. 

For detailed instructions covering dependency requirements, CPU/GPU backend configuration, and environment setup, see [Installation and Setup](#1.1).

Sources: [pyproject.toml:1-28,109](), [README.md:13]()

## Project Structure and Dependencies

The codebase organizes core simulation engines, solvers, entity management, asset loading, and visualization into modular subpackages. External dependencies include Quadrants, PyTorch, MuJoCo, Trimesh, and Pyglet [pyproject.toml:11-50].

For a complete breakdown of the codebase organization, directory layout, and build system integration, see [Project Structure and Dependencies](#1.2).

Sources: [pyproject.toml:1-160](), [README.md:13-39]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- RELEASE.md
- genesis/__init__.py
- genesis/utils/misc.py
- genesis/version.py
- pyproject.toml
- tests/conftest.py

</details>



This page provides comprehensive instructions for installing Genesis and configuring it for your target system architecture. It covers dependency requirements, backend selection (CPU/GPU), precision modes, advanced memory configurations, and initialization procedures.

For information about the overall project structure, external packages, and build systems, see [Project Structure and Dependencies](#1.2). For details about system initialization internals, see [System Initialization](#2.1).

---

## Overview

Genesis requires Python 3.10–3.13 and PyTorch as its primary prerequisites. The setup workflow involves:

1. Installing PyTorch with appropriate platform-specific acceleration support.
2. Installing Genesis and its ecosystem dependencies via `pip`.
3. Initializing the global runtime via `gs.init()` with backend selection and precision settings.
4. Configuring optional rendering, batching, and acceleration backends.

Sources: [pyproject.toml:10](), [genesis/__init__.py:59-173]()

---

## Prerequisites

### Python Version Requirements

Genesis requires Python versions `>=3.10` and `<3.14`:

```python
requires-python = ">=3.10,<3.14"
```

Sources: [pyproject.toml:10]()

### PyTorch Installation

**Important:** PyTorch must be installed manually prior to installing Genesis to ensure correct hardware bindings (CUDA, ROCm, or Metal). Genesis does not automatically pull down a default PyTorch wheel.

#### Recommended Installation Commands by Hardware Platform

| Platform          | Installation Command                                                    |
|-------------------|-------------------------------------------------------------------------|
| NVIDIA GPU (CUDA) | `pip install torch --index-url https://download.pytorch.org/whl/cu121`  |
| AMD GPU (ROCm)    | `pip install torch --index-url https://download.pytorch.org/whl/rocm6.0` |
| Apple Silicon     | `pip install torch` (MPS backend included natively)                     |
| CPU Only          | `pip install torch --index-url https://download.pytorch.org/whl/cpu`    |

If PyTorch is missing at import time, Genesis raises an `ImportError`:

```python
try:
    import torch
except ImportError as e:
    raise ImportError(
        "'torch' module not available. Please install pytorch manually: https://pytorch.org/get-started/locally/"
    ) from e
```

Sources: [genesis/__init__.py:22-27]()

---

## Installation Methods

### Standard Installation

Once PyTorch is installed, install the core Genesis package (`genesis-world`) from PyPI:

```bash
pip install genesis-world
```

The package configuration specifies:

```toml
[project]
name = "genesis-world"
version = "1.4.5"
```

Sources: [pyproject.toml:5-7](), [genesis/version.py:1]()

### Development and Optional Extras Installation

For local development, testing, documentation building, or specialized rendering pipelines, install with optional dependency extras:

```bash
pip install -e ".[dev,docs,render]"
```

Available optional dependency groups include:

| Group    | Purpose                          | Key Packages Included                          |
|----------|----------------------------------|------------------------------------------------|
| `dev`    | Development & test harness       | `pytest`, `black`, `syrupy`, `wandb`, `matplotlib` |
| `docs`   | Documentation generation         | `sphinx==6.2.1`, `pydata_sphinx_theme`, `myst-parser` |
| `render` | Advanced rendering & geometry    | `pybind11[global]`, `open3d`, `imgui-bundle`    |
| `usd`    | USD file parsing & omniverse     | `usd-core==25.11`, `filelock`                  |

Sources: [pyproject.toml:84-151]()

---

## Core Dependencies

Genesis automatically installs a robust set of underlying scientific and graphics packages:

### Physics, Compilation, and Numerical Computing
- **`quadrants==1.3.3`** — Cross-platform domain-specific compiler and GPU compute abstraction layer [pyproject.toml:13]().
- **`mujoco>=3.2.5`** — MuJoCo physics engine used for validation, inverse kinematics, and MJCF parsing [pyproject.toml:28]().
- **`numpy>=1.26.4`** — Array and tensor processing primitives [pyproject.toml:16]().

### Geometry and Mesh Processing
- **`trimesh>=5.0.0`** — General mesh processing, transformations, and loaders [pyproject.toml:21]().
- **`libigl!=2.6.2`** — Advanced geometry processing algorithms [pyproject.toml:25]().
- **`coacd`** — Convex decomposition library [pyproject.toml:67]().
- **`tetgen==0.8.2`** — Tetrahedral mesh generation for FEM solvers [pyproject.toml:54]().
- **`fast_simplification>=0.1.12`** — High-performance mesh decimation [pyproject.toml:79]().

### Visualization and UI
- **`pyglet>=1.5,!=2.1.8`** — Window management and graphical UI contexts [pyproject.toml:38]().
- **`PyOpenGL>=3.1.4`** — Low-level OpenGL bindings [pyproject.toml:42]().
- **`gs-madrona==0.0.10`** — Native batch renderer (Linux x86_64 / AMD64) [pyproject.toml:77]().

Sources: [pyproject.toml:11-82]()

---

## Backend Selection and Initialization

### Backend Options and Auto-Selection

Genesis supports four compute backends mapped through `quadrants`:

| Backend Identifier | Target Hardware | Availability Check Condition |
|--------------------|-----------------|------------------------------|
| `cpu`              | CPU             | Always available             |
| `cuda`             | NVIDIA GPU      | `torch.cuda.is_available()` and CUDA runtime present |
| `amdgpu`           | AMD GPU         | `torch.cuda.is_available()` and HIP runtime present |
| `metal`            | Apple Silicon   | `torch.backends.mps.is_available()` |

When `backend=None` or `gpu` is passed to `gs.init()`, Genesis iterates through candidates in order (`cuda` $\rightarrow$ `amdgpu` $\rightarrow$ `metal` $\rightarrow$ `cpu`) until a valid device is successfully initialized.

Sources: [genesis/__init__.py:90-110](), [genesis/utils/misc.py:172-202]()

---

### Genesis Initialization Workflow

Title: "Genesis Initialization Workflow"
```mermaid
graph TB
    Start["User calls gs.init()"] --> CheckInit["Check _initialized flag"]
    CheckInit -->|True| RaiseError["Raise GenesisException"]
    CheckInit -->|False| ParsePrecision["Validate precision and args"]
    ParsePrecision --> SetupLogger["Initialize Logger (genesis.logging.Logger)"]
    SetupLogger --> SelectBackend["Evaluate backend_candidates"]
    SelectBackend --> QueryDevice["Call genesis.utils.misc.get_device()"]
    QueryDevice --> DeviceValid{"Device available?"}
    DeviceValid -->|No| NextCandidate["Try next backend candidate"]
    NextCandidate --> SelectBackend
    DeviceValid -->|Yes| SetBackendGlobal["Set globals.backend & device"]
    SetBackendGlobal --> ConfigArray["Configure Array Modes (ndarray vs static)"]
    ConfigArray --> ConfigZeroCopy["Configure ZeroCopyMode"]
    ConfigZeroCopy --> ConfigDtypes["Set qd_float, np_float, tc_float"]
    ConfigDtypes --> Finalize["Mark _initialized = True"]

    Sources: [genesis/__init__.py:59-173], [genesis/utils/misc.py:172-202]
```

Sources: [genesis/__init__.py:59-173](), [genesis/utils/misc.py:172-202]()

---

### Device Detection Architecture

Title: "Device Detection Architecture"
```mermaid
graph TD
    Input["get_device(backend_enum)"] --> CheckBackend["Inspect backend type"]
    CheckBackend -->|CUDA/AMD| CheckTorchCUDA["Check torch.cuda.is_available()"]
    CheckBackend -->|Metal| CheckTorchMPS["Check torch.backends.mps.is_available()"]
    CheckBackend -->|CPU| ForceCPU["Select CPU device"]
    CheckTorchCUDA --> ValidateCUDA["Return CUDA/HIP device handle & memory info"]
    CheckTorchMPS --> ValidateMPS["Return MPS device handle & memory info"]
    ForceCPU --> ValidateCPU["Return CPU device handle & system memory"]

    Sources: [genesis/utils/misc.py:172-202]
```

Sources: [genesis/utils/misc.py:172-202]()

---

## Initialization Parameters

### `gs.init()` API Signature

```python
gs.init(
    backend=None,                       # Target backend ('cpu', 'cuda', 'amdgpu', 'metal', 'gpu')
    precision="32",                     # Floating-point precision: "32" or "64"
    logging_level=None,                 # Logging threshold (logging.INFO, DEBUG, etc.)
    debug=False,                        # Enable CPU-only deterministic debugging mode
    seed=None,                          # Global random seed for PyTorch, NumPy, and Quadrants
    eps=1e-15,                          # Numerical zero threshold
    theme="dark",                       # CLI log color theme ('dark', 'light', 'dumb')
    logger_verbose_time=False,          # Include timestamps in log output
    performance_mode=False,             # Enforce static array compilation mode
    use_deterministic_algorithms=None   # Force deterministic kernel execution
)
```

Sources: [genesis/__init__.py:59-71]()

### Floating-Point and Data Type Mapping

Genesis synchronizes precision across its three numerical backends:

| Precision Setting | Quadrants Type (`qd`) | NumPy Type (`np`) | PyTorch Type (`torch`) |
|-------------------|-----------------------|-------------------|------------------------|
| `"32"`            | `qd.f32`              | `np.float32`      | `torch.float32`        |
| `"64"`            | `qd.f64`              | `np.float64`      | `torch.float64`        |
| Integer (Default) | `qd.i32`              | `np.int32`        | `torch.int32`          |

*Note: 64-bit floating-point precision is unsupported on Apple Metal GPUs and will raise a `GenesisException` if requested.*

Sources: [genesis/__init__.py:155-173]()

---

## Advanced Configuration

### Quadrants Array Modes and Performance Mode

Genesis manages runtime memory layout through two array compilation strategies:

- **Dynamic Mode (`use_ndarray=True`)**: Uses flexible dynamic arrays via `quadrants` ndarray structures, balancing compilation latency with runtime flexibility. This is the default on CPU, CUDA, and AMD backends.
- **Static Mode (`performance_mode=True` or Metal default)**: Uses fixed-size compiled fields (`qd.Field`), reducing compile overhead and optimizing GPU throughput.

Environment variables can override these modes globally:
```bash
export GS_ENABLE_NDARRAY=1  # Force dynamic ndarray mode
export GS_ENABLE_NDARRAY=0  # Force static field compilation mode
```

Sources: [genesis/__init__.py:116-121](), [tests/conftest.py:89-95]()

### Zero-Copy Memory Mode

Zero-copy mode (`gs.use_zerocopy`) enables shared memory pointers between `quadrants` kernels and PyTorch tensors via DLPack without host-device staging copies:

```python
# Check zero-copy active status
if gs.use_zerocopy:
    # Solvers access memory zero-copy
```

Sources: [genesis/__init__.py:122-146](), [genesis/utils/misc.py:124-153]()

---

## Headless Rendering Support

In headless server environments or CI pipelines lacking an active display server (`DISPLAY`), Genesis automatically detects EGL availability through `pyglet` and configures headless windowing contexts:

```python
has_egl = True
try:
    pyglet.lib.load_library("EGL")
except ImportError:
    has_egl = False

if not has_display and has_egl:
    pyglet.options["headless"] = True
    os.environ["PYGLET_HEADLESS"] = "1"
```

Sources: [tests/conftest.py:28-72]()

---

## Testing Installation

### Verification Script

Verify your installation by running a minimal initialization and scene-building test:

```python
import genesis as gs

gs.init()

print(f"Genesis Backend: {gs.backend}")
print(f"Compute Device: {gs.device}")
print(f"Precision Dtype: {gs.np_float}")
print(f"Zero-copy Enabled: {gs.use_zerocopy}")

scene = gs.Scene()
scene.build()
print("Scene successfully built and initialized.")
```

### Running the Test Suite

If installed with the `dev` extra, execute unit tests using `pytest`:

```bash
pytest
pytest --backend=cuda
pytest -v --log-cli-level=DEBUG
```

Sources: [pyproject.toml:84-119](), [tests/conftest.py:125-170]()

---

## Mapping Natural Language Components to Code Entities

### Diagram 1: Installation Package to Codebase Module Mapping

Title: "Code Entity Mapping for Installation"
```mermaid
graph TD
    Pkg["PyPI Package: genesis-world"] --> InitModule["genesis/__init__.py"]
    InitModule --> InitFunc["gs.init()"]
    InitModule --> Version["genesis/version.py (__version__)"]
    
    InitFunc --> BackendResolver["Backend Selector Logic"]
    BackendResolver --> MiscModule["genesis/utils/misc.py (get_device)"]
    BackendResolver --> QdRuntime["quadrants package"]
    
    Cfg["pyproject.toml"] --> Dependencies["Dependencies & Optional Extras (dev, docs, render)"]

    Sources: [pyproject.toml:1-151], [genesis/__init__.py:1-173], [genesis/utils/misc.py:172-202], [genesis/version.py:1]
```

Sources: [pyproject.toml:1-151](), [genesis/__init__.py:1-173](), [genesis/utils/misc.py:172-202](), [genesis/version.py:1]()

---

### Diagram 2: Initialization and Device Resolution Call Flow

Title: "Initialization and Backend Resolution Flow"
```mermaid
graph LR
    UserCall["gs.init()"] --> CheckInit["genesis/__init__.py:_initialized"]
    CheckInit --> BackendCheck["genesis/__init__.py:get_device()"]
    BackendCheck --> MiscGetDev["genesis.utils.misc.get_device()"]
    MiscGetDev --> TorchCheck["torch.cuda / mps inspection"]
    TorchCheck --> SetDtypes["Configure qd_float, np_float, tc_float"]
    SetDtypes --> SetZeroCopy["genesis.utils.misc.ZeroCopyMode"]
    SetZeroCopy --> Complete["Global State Ready"]

    Sources: [genesis/__init__.py:58-173], [genesis/utils/misc.py:124-202]
```

Sources: [genesis/__init__.py:58-173](), [genesis/utils/misc.py:124-202]()

---

# Page: Project Structure and Dependencies

# Project Structure and Dependencies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- README.md
- RELEASE.md
- genesis/options/renderers.py
- genesis/version.py
- pyproject.toml

</details>



This document describes the organization of the Genesis codebase, its build system configuration, and the external dependencies required for different use cases. For information about installation procedures, see [Installation and Setup](#1.1). For details on the compute backend architecture, see [Compute Backend and Quadrants Integration](#7.5).

## Repository Organization

Genesis is organized as a Python package distributed under the name `genesis-world` and imported as the `genesis` module. The repository follows a standard Python package structure driven by `pyproject.toml` [pyproject.toml:1-152]().

```mermaid
graph TB
    subgraph "Repository Root"
        pyproject["pyproject.toml<br/>gs._main:main"]
        readme["README.md<br/>Documentation"]
        version["genesis/version.py<br/>__version__ = '1.4.5'"]
    end
    
    subgraph "genesis/ Package"
        main["genesis/_main.py<br/>main()"]
        init_mod["genesis/__init__.py<br/>init()"]
        
        subgraph "Core Modules"
            engine["Engine Modules<br/>Scene, Simulator, Solvers"]
            entities["Entity Modules<br/>RigidEntity, FEMEntity, DroneEntity"]
            sensors["Sensor Framework<br/>SensorManager, IMU"]
            vis["Visualization System<br/>Visualizer, RasterizerContext"]
            options["Options System<br/>SimOptions, SolverOptions"]
            utils["Utilities<br/>genesis.utils.misc"]
        end
        
        subgraph "Assets & Resources"
            assets["genesis/assets/*<br/>URDF, MJCF, Textures"]
            ext_pyrender["genesis/ext/pyrender/<br/>fonts/*, shaders/*"]
            ext_volume["genesis/ext/VolumeSampling<br/>Volume to Particle"]
        end
    end
    
    subgraph "Development & Testing"
        examples["examples/<br/>Sample Scripts & Tutorials"]
        tests["tests/conftest.py<br/>pytest Fixtures"]
    end
    
    pyproject --> genesis
    version -.version.-> pyproject
    main --> engine
    main --> entities
    engine --> options
    engine --> sensors
    engine --> vis
    engine --> utils
    init_mod --> utils
    
    style pyproject fill:#e1f5ff
    style genesis fill:#fff4e1
```

**Key Structure Elements:**

| Component               | Location                        | Purpose                                               |
|-------------------------|---------------------------------|-----------------------------------------------------|
| Package Definition      | `pyproject.toml:1-78`           | Build configuration, dependencies, metadata         |
| Version Management      | `genesis/version.py:1-2`        | Single source of truth for version (`1.4.5`)          |
| CLI Entry Point         | `genesis/_main.py`              | `gs` command-line interface entry (`main()`)         |
| Initialization          | `genesis/__init__.py:58-175`    | Global `init()` routine, backend setup               |
| Core Engine Modules     | `genesis/`                      | Scene orchestration, simulator, physics solvers     |
| Entity Modules          | `genesis/entities/`             | Physical objects: rigid, FEM, MPM, drones, tools    |
| Sensor Framework        | `genesis/sensors/`              | Sensor implementation and management                 |
| Visualization System    | `genesis/visualization/`        | Rendering backends, camera sensors, GUI              |
| Options System          | `genesis/options/`              | Configuration schemas (`SimOptions`, `SolverOptions`) |
| Utilities               | `genesis/utils/`                | Geometry utilities, data structures, synchronization |
| Assets & Resources      | `genesis/assets/`, `genesis/ext/` | Models, fonts, shaders, volumetric sampling          |

Sources: [pyproject.toml:1-78](), [genesis/version.py:1](), [genesis/__init__.py:58-175]()

## Build System Configuration

Genesis uses a modern Python build system with `setuptools` as the backend (`setuptools.build_meta`), supporting installation via `pip` or alternative package managers [pyproject.toml:1-3]().

```mermaid
graph LR
    subgraph "Build Requirements"
        setuptools["setuptools"]
        wheel["wheel"]
        cython["cython >= 3.0.0"]
        numpy_build["numpy >= 1.26.4"]
    end
    
    subgraph "Build Process"
        pyproject_toml["pyproject.toml<br/>Build Config"]
        setup_meta["setuptools.build_meta"]
        
        build_sdist["Source Distribution"]
        build_wheel["Wheel"]
    end
    
    subgraph "Installation Targets"
        editable["Editable Install<br/>pip install -e ."]
        normal["Normal Install<br/>pip install genesis-world"]
    end
    
    setuptools --> setup_meta
    wheel --> setup_meta
    cython --> setup_meta
    numpy_build --> setup_meta
    
    pyproject_toml --> setup_meta
    setup_meta --> build_sdist
    setup_meta --> build_wheel
    
    build_sdist --> normal
    build_wheel --> normal
    pyproject_toml --> editable
    
    style pyproject_toml fill:#e1f5ff
    style setup_meta fill:#fff4e1
```

**Build Configuration Details:**

- **Build Backend:** Defined in `pyproject.toml` as `setuptools.build_meta` [pyproject.toml:3]().
- **Minimum Build Requirements:** `cython >= 3.0.0`, `numpy >= 1.26.4` [pyproject.toml:2]().
- **Python Version Support:** Requires Python `>=3.10,<3.14` [pyproject.toml:10]().
- **Package Discovery:** Includes all `genesis` subpackages (`genesis.*`) [pyproject.toml:156-159]().
- **Package Data:** Bundled resources include assets, fonts, shaders, and volume sampling libraries [pyproject.toml:160-166]().

Sources: [pyproject.toml:1-166]()

## Core Dependencies

Genesis relies on external libraries for computation, physics, geometry processing, and rendering.

```mermaid
graph TB
    subgraph "Compute & Numerical"
        quadrants["quadrants==1.3.3<br/>JIT Compilation & Autodiff"]
        torch["PyTorch<br/>(User-installed)"]
        numpy["numpy >= 1.26.4<br/>Numerical Arrays"]
        pydantic["pydantic >= 2.13.0<br/>Configuration Validation"]
    end
    
    subgraph "Physics & Validation"
        mujoco["mujoco >= 3.2.5<br/>Reference Physics Engine"]
        z3_solver["z3-solver < 4.15.5.0<br/>Constraint Filtering"]
    end
    
    subgraph "Geometry & Mesh Processing"
        trimesh["trimesh >= 5.0.0<br/>Mesh Operations"]
        libigl["libigl != 2.6.2<br/>Geometry Processing"]
        coacd["coacd<br/>Convex Decomposition"]
        tetgen["tetgen == 0.8.2<br/>Tetrahedralization"]
        pymeshlab["pymeshlab<br/>Remeshing"]
    end
    
    subgraph "Rendering & Visualization"
        pyglet["pyglet >= 1.5, != 2.1.8<br/>Windowing & Headless EGL"]
        PyOpenGL["PyOpenGL >= 3.1.4<br/>OpenGL Pipeline"]
        madrona["gs-madrona == 0.0.10<br/>Batch Renderer (Linux)"]
    end
    
    quadrants --> torch
    quadrants --> numpy
    
    style quadrants fill:#fff4e1
    style torch fill:#ffe1e1
```

**Dependency Highlights:**

- **Quadrants:** JIT compiler and array engine for multi-backend support (CUDA, ROCm, Metal, CPU) and automatic differentiation, pinned to version `1.3.3` [pyproject.toml:13]().
- **PyTorch:** Required user-installed dependency for tensor operations and deep integration.
- **MuJoCo:** Version `>=3.2.5` used for validation and benchmarking [pyproject.toml:28]().
- **Geometry & Rendering:** Packages such as `trimesh`, `libigl`, `coacd`, `pyglet`, and `gs-madrona` manage mesh preprocessing, collisions, windowing, and batch rendering [pyproject.toml:21,25,38,67,77]().

Sources: [pyproject.toml:11-82]()

## Optional Dependency Groups

Genesis provides optional dependency groups for development (`dev`), documentation (`docs`), rendering (`render`), and USD support (`usd`).

- **Development (`dev`):** Includes `pytest`, `pytest-xdist`, `black`, `wandb`, and pinned validation testing dependency `mujoco>=3.10.0,<3.11.0` [pyproject.toml:84-119]().
- **Documentation (`docs`):** Sphinx `6.2.1` and associated themes/extensions (`myst-parser`, `pydata_sphinx_theme`) [pyproject.toml:120-138]().
- **Rendering (`render`):** `pybind11`, `open3d`, and `imgui-bundle` [pyproject.toml:139-145]().
- **USD (`usd`):** `usd-core==25.11` and `filelock` [pyproject.toml:146-151]().

Sources: [pyproject.toml:84-151]()

## Compute Backend: Quadrants and PyTorch

The compute backend integrates Quadrants with PyTorch to provide cross-platform execution on CUDA, ROCm, Metal, and CPU devices.

```mermaid
graph TB
    subgraph "Initialization Entrypoint"
        init_func["genesis.__init__.init()<br/>Global Engine Initialization"]
    end
    
    subgraph "Device Resolution Logic"
        get_device_func["genesis.utils.misc.get_device()<br/>Query Backend & Hardware"]
        cuda_check["torch.cuda.is_available()"]
        mps_check["torch.backends.mps.is_available()"]
    end
    
    subgraph "Runtime Backends"
        cuda_be["gs.cuda / gs.amdgpu<br/>CUDA / ROCm Tensors"]
        metal_be["gs.metal<br/>Apple MPS Tensors"]
        cpu_be["gs.cpu<br/>CPU Tensors"]
    end
    
    init_func --> get_device_func
    get_device_func --> cuda_check
    get_device_func --> mps_check
    
    cuda_check --> cuda_be
    mps_check --> metal_be
    cuda_check -.fallback.-> cpu_be
    
    style init_func fill:#fff4e1
    style get_device_func fill:#e1f5ff
```

**Backend Configuration Details:**

- **Initialization:** Invoked via `gs.init()` in `genesis/__init__.py`.
- **Device Discovery:** Handled by `get_device()` in `genesis/utils/misc.py`.
- **Zero-Copy Interoperability:** Quadrants and PyTorch buffers share memory where supported.

Sources: [genesis/version.py:1]()

## External Components and Assets

Packaged assets and extensions include built-in simulation models (`genesis/assets/`), PyOpenGL shaders/fonts (`genesis/ext/pyrender/`), and volumetric particle sampling tools (`genesis/ext/VolumeSampling/`) [pyproject.toml:160-166](). Native renderers like LuisaRender and Madrona provide ray tracing and batch rendering capabilities [.gitmodules:4-9](), [pyproject.toml:77]().

Sources: [pyproject.toml:160-166](), [.gitmodules:4-9]()

## Development Tools Configuration

Genesis enforces style and testing standards using `black` and `pytest` [pyproject.toml:84-119]().

Sources: [pyproject.toml:84-119]()

## Command-Line Interface (CLI)

The CLI entry point `gs` is mapped to `genesis._main:main` as defined in `pyproject.toml` [pyproject.toml:153-154](). It manages scene launching, testing, and utilities.

Sources: [pyproject.toml:153-154]()

## Dependency Version History and Key Changes

- **1.4.5:** Significant rigid body simulation improvements for non-convex geometries, trajectory recording overhead reduction, persistent compiled kernels across sessions, and updated Quadrants `1.3.3` integration [RELEASE.md:3-49]().
- **1.4.4:** Added heterogeneous entity property tuning, bug fixes for convex contacts, and faster GPU rigid body simulation [RELEASE.md:50-77]().
- **1.4.3:** Improved simulation speed for moderate batch sizes, reduced memory footprint, and upgraded to Quadrants 1.3.3 [RELEASE.md:78-114]().

Sources: [RELEASE.md:3-114](), [genesis/version.py:1]()

---

This page documents the technical layout and external requirements of Genesis, providing essential context for developers and integrators engaging with the codebase.

Sources:
- [pyproject.toml:1-166]()
- [README.md:1-40]()
- [RELEASE.md:1-114]()
- [genesis/version.py:1]()
- [genesis/options/renderers.py:1-154]()
- [.gitmodules:1-9]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py

</details>



## Purpose and Scope

This document explains the fundamental architecture of the Genesis physics simulation platform, detailing its layered design, core components, and their interactions. The focus is on providing a high-level overview of the system's structure, including scene management, multi-solver coordination, entity representation, visualization pipeline, and configuration flow.

For detailed information regarding specific subsystems, please refer to the corresponding child pages:
- [System Initialization](#2.1) — Document the Genesis initialization process, backend selection, dtype configuration, and Quadrants setup.
- [Scene Management and Orchestration](#2.2) — Explain the `Scene` class as the top-level orchestrator, including entity management, lifecycle phases, parallel environments, serialization and the interactive scene / CLI entrypoint.
- [Simulation Loop and State Management](#2.3) — Detail the simulation step process, substep coordination, checkpointing, state containers, and gradient computation for differentiable physics.
- [Multi-Solver Architecture](#2.4) — Describe how multiple physics solvers (`RigidSolver`, `FEMSolver`, `MPMSolver`, `SPHSolver`, `PBDSolver`, `SFSolver`, `KinematicSolver`) coexist and interact through the `Simulator`.
- [Configuration System](#2.5) — Document the hierarchical options system (`SimOptions`, `SolverOptions`, `CouplerOptions`) and how configuration flows through the framework.

---

## Layered Architecture

Genesis's architecture is organized into four primary layers, bridging high-level user applications down to hardware-accelerated execution via Quadrants.

```mermaid
graph TB
    subgraph "Layer 1: User Interface"
        UserApp["User Application Code"]
        API["Public API genesis/__init__.py"]
    end
    
    subgraph "Layer 2: Core Management"
        Scene["Scene genesis/engine/scene.py"]
        Simulator["Simulator genesis/engine/simulator.py"]
        Visualizer["Visualizer genesis/vis/visualizer.py"]
        RecorderManager["RecorderManager genesis/recorders/"]
    end
    
    subgraph "Layer 3: Simulation Components"
        EntitySystem["Entity System genesis/engine/entities/"]
        Solvers["Physics Solvers genesis/engine/solvers/"]
        Coupler["Inter-Solver Coupler genesis/engine/couplers/"]
        SensorManager["SensorManager genesis/engine/sensors/"]
        RenderBackends["Rendering Backends genesis/vis/"]
    end
    
    subgraph "Layer 4: Compute Infrastructure"
        Quadrants["Quadrants JIT Backend quadrants/"]
        HardwareAbstraction["Hardware Support CPU/CUDA/Metal"]
    end
    
    UserApp --> API
    API --> Scene
    Scene --> Simulator
    Scene --> Visualizer
    Scene --> RecorderManager
    
    Simulator --> Solvers
    Simulator --> Coupler
    Simulator --> SensorManager
    Simulator --> EntitySystem
    
    Visualizer --> RenderBackends
    
    Solvers --> Quadrants
    Coupler --> Quadrants
    RenderBackends --> Quadrants
    Quadrants --> HardwareAbstraction
```

### Layer Responsibilities

| Layer | Components | Responsibilities |
|-------|------------|------------------|
| **User Interface** | `gs.Scene`, `gs.Entity`, `gs.materials.*`, `gs.morphs.*` | Provides Python API for scene construction, entity creation, and configuration |
| **Core Management** | `Scene`, `Simulator`, `Visualizer`, `RecorderManager` | Orchestrate lifecycle, coordinate components, and manage global state |
| **Simulation Components** | Solvers, Entities, Sensors, Coupler, Render Backends | Implement physics computation, manage entity states, sensor data acquisition, coupling and graphics rendering |
| **Compute Infrastructure** | Quadrants, Hardware Abstraction | Perform JIT compilation and provide cross-platform hardware acceleration |

Sources: [genesis/engine/scene.py:1-210](), [genesis/engine/simulator.py:1-154]()

---

## Scene as Central Orchestrator

The `Scene` class acts as the top-level container and orchestrator for the entire simulation stack [genesis/engine/scene.py:137-171](). It manages the overall lifecycle of the simulation—initialization, configuration, building, stepping, resetting, and destruction—while integrating all subcomponents.

```mermaid
graph TB
    Scene["Scene genesis/engine/scene.py"]
    
    Simulator["Simulator genesis/engine/simulator.py"]
    Visualizer["Visualizer genesis/vis/visualizer.py"]
    RecorderManager["RecorderManager genesis/recorders/"]
    
    Options["Configuration Options genesis/options/"]
    SimOptions["SimOptions"]
    CouplerOptions["BaseCouplerOptions"]
    SolverOptions["RigidOptions / MPMOptions"]
    VisOptions["VisOptions"]
    ViewerOptions["ViewerOptions"]
    
    Methods["Core Methods"]
    AddEntity["add_entity()"]
    AddCamera["add_camera()"]
    AddSensor["add_sensor()"]
    Build["build()"]
    Step["step()"]
    Reset["reset()"]
    
    Scene --> Simulator
    Scene --> Visualizer
    Scene --> RecorderManager
    Scene --> Options
    Scene --> Methods
    
    Options --> SimOptions
    Options --> CouplerOptions
    Options --> SolverOptions
    Options --> VisOptions
    Options --> ViewerOptions
    
    Methods --> AddEntity
    Methods --> AddCamera
    Methods --> AddSensor
    Methods --> Build
    Methods --> Step
    Methods --> Reset
```

### Key Responsibilities

- **Component Initialization**: Creates and configures `Simulator`, `Visualizer`, and `RecorderManager` orchestrators [genesis/engine/scene.py:171-198]().
- **Entity Management**: Routes entity creation to appropriate solvers based on material type [genesis/engine/simulator.py:125-158]().
- **Lifecycle Control**: Oversees `build()`, `step()`, and `reset()` phases [genesis/engine/scene.py]().
- **State Access**: Unified interface for querying simulation state.
- **Configuration Merging**: Propagates common simulation parameters from `SimOptions` to individual solver options [genesis/engine/scene.py:156-163]().

For details, see [Scene Management and Orchestration](#2.2).

Sources: [genesis/engine/scene.py:57-210](), [genesis/engine/simulator.py:125-158]()

---

## Simulator and Multi-Solver Management

The `Simulator` class is the core manager of physics computations [genesis/engine/simulator.py:42-54](). It internally instantiates all supported physics solvers and selects the inter-solver coupler based on configuration options [genesis/engine/simulator.py:78-115](). It also handles sensors and maintains a unified entity list [genesis/engine/simulator.py:117-123]().

```mermaid
graph TB
    Simulator["Simulator genesis/engine/simulator.py"]
    
    subgraph "Solver Pool genesis/engine/solvers/"
        ToolSolver["ToolSolver"]
        RigidSolver["RigidSolver"]
        KinematicSolver["KinematicSolver"]
        MPMSolver["MPMSolver"]
        SPHSolver["SPHSolver"]
        PBDSolver["PBDSolver"]
        FEMSolver["FEMSolver"]
        SFSolver["SFSolver"]
    end
    
    Coupler["CouplerSelector genesis/engine/couplers/"]
    SensorManager["SensorManager genesis/engine/sensors/"]
    Entities["EntityList"]
    ActiveSolvers["ActiveSolversList"]
    
    Simulator --> ToolSolver
    Simulator --> RigidSolver
    Simulator --> KinematicSolver
    Simulator --> MPMSolver
    Simulator --> SPHSolver
    Simulator --> PBDSolver
    Simulator --> FEMSolver
    Simulator --> SFSolver
    
    Simulator --> Coupler
    Simulator --> SensorManager
    Simulator --> Entities
    Simulator --> ActiveSolvers
```

### Solver Activation Pattern

- All available solvers are instantiated unconditionally during simulator construction [genesis/engine/simulator.py:78-99]().
- During `Simulator.build()`, solvers with no entities are excluded from active processing [genesis/engine/simulator.py]().
- This design enables a uniform API while keeping inactive solvers lightweight.

For details, see [Multi-Solver Architecture](#2.4) and [Simulation Loop and State Management](#2.3).

Sources: [genesis/engine/simulator.py:42-124]()

---

## Entity System Integration

Entities are the fundamental objects in Genesis representing physical actors within the simulation. They mediate communication between the user-friendly API and the underlying physics solvers.

```mermaid
graph TB
    BaseEntity["Entity genesis/engine/entities/base_entity.py"]
    
    RigidEntity["RigidEntity"]
    FEMEntity["FEMEntity"]
    MPMEntity["MPMEntity"]
    SPHEntity["SPHEntity"]
    PBDEntity["PBDEntity"]
    
    DroneEntity["DroneEntity"]
    HybridEntity["HybridEntity genesis/engine/entities/hybrid_entity.py"]
    
    BaseEntity --> RigidEntity
    BaseEntity --> FEMEntity
    BaseEntity --> MPMEntity
    BaseEntity --> SPHEntity
    BaseEntity --> PBDEntity
    
    RigidEntity --> DroneEntity
    BaseEntity --> HybridEntity
```

Sources: [genesis/engine/simulator.py:125-158]()

---

## Visualization Pipeline Integration

Genesis manages visualization independently from simulation, accommodating interactive viewers, offscreen cameras, and multiple rendering backends [genesis/vis/visualizer.py]().

```mermaid
graph TB
    Visualizer["Visualizer genesis/vis/visualizer.py"]
    RasterizerContext["RasterizerContext"]
    Viewer["Viewer"]
    Cameras["CamerasList"]
    Rasterizer["RasterizerBackend"]
    RayTracer["RayTracerBackend"]
    BatchRenderer["BatchRendererBackend"]
    
    Visualizer --> RasterizerContext
    Visualizer --> Viewer
    Visualizer --> Cameras
    
    RasterizerContext --> Rasterizer
    RasterizerContext --> RayTracer
    RasterizerContext --> BatchRenderer
    
    Viewer --> Rasterizer
    Cameras --> Rasterizer
    Cameras --> RayTracer
    Cameras --> BatchRenderer
```

Sources: [genesis/engine/scene.py:103-123]()

---

## Configuration System Flow

Genesis employs a structured hierarchical options system that ensures coherent configuration propagation from global simulation parameters down to solver-specific options [genesis/engine/scene.py:89-168]().

```mermaid
graph TB
    SceneInit["Scene.__init__() genesis/engine/scene.py"]
    SimOptions["SimOptions genesis/options/"]
    CouplerOptions["BaseCouplerOptions"]
    SolverOptions["RigidOptions / FEMOptions"]
    VisOptions["VisOptions"]
    ViewerOptions["ViewerOptions"]
    Merge["Options Merging & Propagation"]
    Components["Component Instantiation"]
    
    SceneInit --> SimOptions
    SceneInit --> CouplerOptions
    SceneInit --> SolverOptions
    SceneInit --> VisOptions
    SceneInit --> ViewerOptions
    
    SimOptions --> Merge
    SolverOptions --> Merge
    
    Merge --> Components
    CouplerOptions --> Components
    VisOptions --> Components
    ViewerOptions --> Components
```

For details, see [Configuration System](#2.5) and [System Initialization](#2.1).

Sources: [genesis/engine/scene.py:89-168]()

---

## Lifecycle Phases

Genesis enforces a strict lifecycle for consistency and efficiency, utilizing decorators like `@gs.assert_built` and `@gs.assert_unbuilt` [genesis/engine/scene.py:136]() to validate execution state.

```mermaid
stateDiagram-v2
    [*] --> Construction: SceneInit
    Construction --> Configuration: add_entity()
    Configuration --> Built: Scene.build()
    Built --> Simulation: Scene.step()
    Simulation --> Simulation: Scene.step()
    Simulation --> Reset: Scene.reset()
    Reset --> Simulation: Scene.step()
    Built --> Destroyed: Cleanup
    Simulation --> Destroyed: Cleanup
    Reset --> Destroyed: Cleanup
    Destroyed --> [*]
```

Sources: [genesis/engine/scene.py:136-138]()

---

## Key Architectural Principles

1. **Separation of Concerns**: The architecture clearly separates lifecycle management (`Scene`), physics and solver coordination (`Simulator`), rendering (`Visualizer`), and solver algorithm implementations.
2. **Lazy Solver Activation**: All solvers are instantiated initially, but only those with active entities participate in simulation steps [genesis/engine/simulator.py]().
3. **Hierarchical Configuration**: Simulation-wide options dynamically propagate into solver options with option overriding support [genesis/engine/scene.py:156-163]().
4. **Phase-Based Initialization**: Simulation phases are strictly separated to avoid runtime inconsistencies and enable low-level optimizations such as JIT compilation and GPU memory allocation.
5. **Material-Based Routing**: Entities are dispatched to solvers based on their associated material types [genesis/engine/simulator.py:138-154]() to maintain a user-friendly interface and internal modularity.

Sources: [genesis/engine/scene.py:1-200](), [genesis/engine/simulator.py:1-183]()

---

# Page: System Initialization

# System Initialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/__init__.py
- genesis/typing.py
- genesis/utils/misc.py
- tests/conftest.py

</details>



## Purpose and Scope

This page documents the Genesis system initialization process, centered around the `gs.init()` function [genesis/__init__.py:58-73](). It covers backend selection, precision configuration, global state management, and core framework integration including Quadrants and PyTorch.

Scene-specific initialization and building is addressed separately in [Scene Management and Orchestration](#2.2). Configuration options controlling the simulation are documented in [Configuration System](#2.5).

Sources: [genesis/__init__.py:58-73]()

---

## Overview

Genesis employs a **two-phase initialization pattern**:

1. **Global initialization via `gs.init()`** [genesis/__init__.py:58-73]() – sets up the compute backend, floating-point precision, random seeds, logging, and core framework states.
2. **Scene initialization and build via `scene.build()`** – creates simulation environments, entities, and solvers.

All Genesis operations require that global initialization occurs exactly once before creating `Scene` or other objects, enforced via decorators like `assert_initialized` [genesis/utils/misc.py:173-183](). The global state persists until `destroy()` is called or the interpreter exits [genesis/__init__.py:76-77]().

```mermaid
flowchart TB
    Start["ProgramStart"] --> Init["gs.init()"]
    Init --> CheckInit{"_initialized"}
    CheckInit -->|False| GlobalSetup["SetupGlobalStateAndBackend"]
    CheckInit -->|True| RaiseError["RaiseGenesisException"]
    GlobalSetup --> SceneCreation["gs.Scene()"]
    SceneCreation --> SceneBuild["scene.build()"]
    SceneBuild --> Simulation["SimulationLoop"]
    Simulation --> Destroy["gs.destroy()"]
```
**Initialization major flow**
Sources: [genesis/__init__.py:44-77](), [genesis/utils/misc.py:173-183]()

---

## The `gs.init()` Function

The `gs.init()` function is the primary entry point for Genesis initialization [genesis/__init__.py:58-71](). It configures global state, logging, device backend, precision, and various runtime options.

### Function signature and key parameters

```python
def init(
    *,
    backend=None,
    precision="32",
    logging_level=None,
    debug=False,
    seed=None,
    eps=1e-15,
    theme="dark",
    logger_verbose_time=False,
    performance_mode=False,
    use_deterministic_algorithms=None,
):
```

| Parameter | Type | Default | Description |
|-|-|-|-|
| `backend` | `gs.constants.backend \| None` | `None` | Desired compute backend (e.g., cuda, metal, cpu). Defaults to GPU (non-debug) or CPU (debug) [genesis/__init__.py:90-96](). |
| `precision` | `str` | `"32"` | Floating point precision: `"32"` or `"64"`. 64-bit not supported on Metal backend [genesis/__init__.py:62,162-163](). |
| `logging_level` | `int \| None` | `None` | Python logging level. Defaults to DEBUG if `debug=True`, else INFO [genesis/__init__.py:85-87](). |
| `debug` | `bool` | `False` | Enables debug mode, activating checks and fallback behaviors [genesis/__init__.py:64](). |
| `seed` | `int \| None` | `None` | Random seed for torch, numpy, and Python `random` [genesis/utils/misc.py:162-170](). |
| `eps` | `float` | `1e-15` | Numerical epsilon threshold; used as global tolerance in simulations [genesis/__init__.py:66](). |
| `theme` | `str` | `"dark"` | Logger color theme: `"dark"`, `"light"`, or `"dumb"` [genesis/__init__.py:67](). |
| `logger_verbose_time` | `bool` | `False` | Enables timestamp verbosity in log messages [genesis/__init__.py:68](). |
| `performance_mode` | `bool` | `False` | Turns off dynamic arrays (ndarray mode) for better performance [genesis/__init__.py:69,118-120](). |
| `use_deterministic_algorithms` | `bool \| None` | `None` | Enforces deterministic algorithm execution in Quadrants/PyTorch [genesis/__init__.py:70,150-152](). |

Sources: [genesis/__init__.py:58-71]()

---

## Backend Selection

Genesis abstracts compute backend hardware targets via PyTorch and Quadrants [genesis/__init__.py:20-27,90-111]().

### Backend options supported

```mermaid
flowchart TB
    BackendChoice["backend"]

    CPU["gs.cpu"]
    CUDA["gs.cuda"]
    AMDGPU["gs.amdgpu"]
    Metal["gs.metal"]
    GPU["gs.gpu"]

    BackendChoice --> CPU
    BackendChoice --> CUDA
    BackendChoice --> AMDGPU
    BackendChoice --> Metal
    BackendChoice --> GPU

    GPU --> GPULogic["get_device()"]
    GPULogic -->|CUDA available| CUDA
    GPULogic -->|macOS| Metal
    GPULogic -->|Fallback| CPU
```
**Backend selection pathways**
Sources: [genesis/__init__.py:90-115](), [genesis/utils/misc.py:172-202]()

### Backend resolution workflow

The backend is resolved by iterating through candidate backends and invoking `get_device()` [genesis/__init__.py:97-111](). Environment variables such as `QD_ENABLE_CUDA` or `GS_TORCH_FORCE_CPU_DEVICE` can force overrides during device binding [genesis/__init__.py:99-100,113-115]().

Sources: [genesis/__init__.py:90-115]()

---

## Precision Configuration and Data Types

Genesis supports 32-bit and 64-bit floating point precision, propagating types across NumPy, PyTorch, and Quadrants [genesis/__init__.py:155-173]().

### Floating point and integral types

```mermaid
flowchart LR
    Precision["precision"]

    Precision -->|32| Float32["precision_32"]
    Precision -->|64| Float64["precision_64"]

    Float32 --> QD_f32["qd_float = qd.f32"]
    Float32 --> NP_f32["np_float = np.float32"]
    Float32 --> TC_f32["tc_float = torch.float32"]

    Float64 --> QD_f64["qd_float = qd.f64"]
    Float64 --> NP_f64["np_float = np.float64"]
    Float64 --> TC_f64["tc_float = torch.float64"]
```
**Precision data type mapping**
Sources: [genesis/__init__.py:155-173]()

Sources: [genesis/__init__.py:155-173]()

---

## Global State and Initialization Sequence

Genesis maintains global state variables representing runtime configuration accessible anywhere [genesis/__init__.py:44-55]().

### Global state variables

| Variable | Description |
|---|---|
| `_initialized: bool` | True if `gs.init()` has completed successfully [genesis/__init__.py:45]() |
| `_scene_registry` | Weak references to active Scenes to enable global cleanup [genesis/__init__.py:46]() |
| `device` | PyTorch device object corresponding to selected backend [genesis/__init__.py:49]() |
| `backend` | Backend enum indicating compute device type [genesis/__init__.py:50]() |
| `use_ndarray` | Boolean indicating whether dynamic Ndarrays are enabled [genesis/__init__.py:51]() |
| `use_zerocopy` | Boolean controlling zero-copy optimization [genesis/__init__.py:52]() |

### Initialization sequence diagram

```mermaid
flowchart TB
    InitCall["init()"] --> CheckInitialized{"_initialized"}
    CheckInitialized -->|True| RaiseError["raise_exception()"]
    CheckInitialized -->|False| DestroyOld["destroy()"]
    DestroyOld --> GetDevice["get_device()"]
    GetDevice --> ConfigureArrayMode["use_ndarray"]
    ConfigureArrayMode --> SetTypes["qd_float"]
    SetTypes --> SetInitFlag["_initialized = True"]
```
**Initialization sequence**
Sources: [genesis/__init__.py:58-173]()

---

## Quadrants Integration and Zero-Copy

Genesis integrates with **Quadrants** (`quadrants`) as its core numerical computing backend [genesis/__init__.py:20-21]().
- Dynamic array mode (`qd.Ndarray`) can be toggled via `use_ndarray` [genesis/__init__.py:51,118-120]().
- Zero-copy data sharing between Quadrants and PyTorch tensors is governed by `ZeroCopyMode` [genesis/__init__.py:52,122-146](), [genesis/utils/misc.py:124-152]().

Sources: [genesis/__init__.py:17-21,116-146](), [genesis/utils/misc.py:124-152]()

---

## Random Seed Management

Random seeds are propagated across Python `random`, NumPy, and PyTorch using helper utilities [genesis/__init__.py:32]().

```mermaid
flowchart LR
    Seed["seed"] --> SetPy["random.seed()"]
    Seed --> SetNP["np.random.seed()"]
    Seed --> SetTorch["torch.manual_seed()"]
```
**Seed propagation flow**
Sources: [genesis/__init__.py:32]()

---

## Bridging Natural Language to Code Entities Diagram 1

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace
        NL1["GlobalInitialization"]
        NL2["BackendResolution"]
        NL3["PrecisionConfiguration"]
    end

    subgraph CodeEntitySpace
        CE1["init() <genesis/__init__.py:58>"]
        CE2["get_device() <genesis/utils/misc.py:172>"]
        CE3["qd_float <genesis/__init__.py:156>"]
    end

    NL1 --> CE1
    NL2 --> CE2
    NL3 --> CE3
```
**Natural language to code mapping part one**
Sources: [genesis/__init__.py:58-160](), [genesis/utils/misc.py:172-202]()

---

## Bridging Natural Language to Code Entities Diagram 2

```mermaid
flowchart TB
    subgraph NaturalLanguageSpace
        NL4["ZeroCopyManagement"]
        NL5["InitializationGuard"]
        NL6["EnvironmentSetup"]
    end

    subgraph CodeEntitySpace
        CE4["ZeroCopyMode <genesis/utils/misc.py:124>"]
        CE5["assert_initialized <genesis/utils/misc.py:173>"]
        CE6["set_environ <genesis/utils/misc.py:154>"]
    end

    NL4 --> CE4
    NL5 --> CE5
    NL6 --> CE6
```
**Natural language to code mapping part two**
Sources: [genesis/utils/misc.py:124-184]()

---

# Page: Scene Management and Orchestration

# Scene Management and Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/gui/imgui_joint_control.py
- genesis/_main.py
- genesis/engine/interactive_scene.py
- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py
- genesis/ext/pyrender/overlay/plugin.py
- tests/rendering/test_imgui_overlay.py

</details>



This page details the `Scene` class, the top-level orchestrator of the Genesis simulation environment. The Scene manages entities, coordinates lifecycle phases, interfaces with the simulator and visualizer, handles scene serialization and checkpointing, and supports advanced interactive features via `InteractiveScene` and CLI entrypoints.

---

## Overview and Scope

The `Scene` class encapsulates the entire simulation environment at a high level. It integrates:

- Multiple heterogeneous physical solvers via the `Simulator` [genesis/engine/simulator.py:54-146]().
- The collection of physical objects, or entities, managed as named instances [genesis/engine/scene.py:141-170]().
- A visualization system that encompasses both interactive viewers and rendering cameras [genesis/engine/scene.py:139-167]().
- Serialization and trajectory/checkpoint storage (`.gscene` format) [genesis/engine/scene.py:68-104]().
- Asynchronous scene editing and control via `InteractiveScene` [genesis/engine/interactive_scene.py:27-64]().

Sources: [genesis/engine/scene.py:141-170](), [genesis/engine/simulator.py:54-146](), [genesis/engine/interactive_scene.py:27-64]()

---

## Class Definition and Constructor

`Scene` is defined in `genesis/engine/scene.py` [genesis/engine/scene.py:140-141](). It inherits from Genesis's base representation class `RBC` to benefit from enhanced debugging and introspection [genesis/engine/scene.py:141]().

The constructor accepts explicit option objects for simulator settings (`SimOptions`), solver-specific configurations, visualization options (`VisOptions`, `ViewerOptions`), and controls for showing viewers and FPS reporting [genesis/engine/scene.py:146-171]().

Sources: [genesis/engine/scene.py:140-171]()

---

## Entity Management

Entities in Genesis represent physical objects such as rigid bodies, FEM objects, particle assemblies, and kinematic tools [genesis/engine/entities/base_entity.py](). The Scene coordinates entity creation through the `Simulator` [genesis/engine/simulator.py:147-167]().

- `add_entity(...)` accepts a `Morph`, optional `Material`, and `Surface` [genesis/engine/simulator.py:147-155]().
- The simulator inspects the material type to select the appropriate specialized solver (e.g., `RigidSolver`, `MPMSolver`, `FEMSolver`) [genesis/engine/simulator.py:160-167]().
- Entities are registered in internal name, UID, and index mappings [genesis/engine/scene.py:242-300]().

Diagram: Entity Addition Workflow

```mermaid
flowchart TD
    A["Scene.add_entity()"] --> B["Simulator._add_entity()"]
    B --> C["Select matching solver via candidate.material_cls"]
    C --> D["Solver.add_entity() instantiates Entity"]
    D --> E["Assign unique name and uid"]
    E --> F["Append to _entities list and maps"]
    F --> G["Return Entity instance"]
```

Sources: [genesis/engine/scene.py:242-399](), [genesis/engine/simulator.py:147-167]()

---

## Simulation Lifecycle and Build System

The `Scene` controls the core lifecycle states: building, stepping, resetting, and destroying [genesis/engine/scene.py:440-555]().

### Build Phase
The `build()` method allocates memory, compiles Quadrants kernels, initializes parallel environment arrays (`n_envs`), and sets up rendering backends [genesis/engine/simulator.py:164-210]().

### Stepping Phase
`step()` advances the physical state by integrating over substeps, executing pre-step callbacks (such as `InteractiveScene` queue processing), updating sensors, and refreshing visualizer transforms [genesis/engine/scene.py:500-530]().

Sources: [genesis/engine/scene.py:440-555](), [genesis/engine/simulator.py:164-210]()

---

## Serialization and Checkpointing

Genesis supports exporting a built scene and its entire entity/option configuration to a file (`.gscene`) using a zip-based serialization format containing a JSON manifest (`scene.json`) and compressed numpy arrays (`arrays.npz`) [genesis/engine/scene.py:68-104](), [genesis/utils/serialization.py:32-54]().

- `SceneDescription`: Captures options and entity descriptions required to reconstruct a scene layout [genesis/engine/scene.py:73-83]().
- `description_digest(...)`: Generates a SHA-256 hash representing the physics state specification of the scene for compatibility verification [genesis/engine/scene.py:113-137]().
- `Scene.load(...)`: Restores a scene and its layout from an exported archive [genesis/engine/scene.py:33-36]().

Diagram: Serialization and Checkpoint Pipeline

```mermaid
flowchart TD
    A["Scene instance"] --> B["SceneDescription (Options & Entities)"]
    B --> C["description_digest() calculates SHA-256"]
    C --> D["serialization.export() writes ZIP archive"]
    D --> E["Manifest (scene.json) + Arrays (arrays.npz)"]
    E --> F[".gscene File Output"]
    F --> G["Scene.load() restores Scene and Solvers"]
```

Sources: [genesis/engine/scene.py:68-137](), [genesis/utils/serialization.py:32-54]()

---

## Interactive Scene and CLI Entrypoints

Interactive features and command-line execution are handled by `InteractiveScene` and viewer plugins [genesis/engine/interactive_scene.py:27-64](), [genesis/ext/pyrender/overlay/plugin.py:58-90]().

### InteractiveScene
`InteractiveScene` wraps a built `Scene` and exposes asynchronous control hooks (`pause()`, `resume()`, `step(n)`, `rebuild()`) [genesis/engine/interactive_scene.py:27-40](). These methods record intent on the main thread, which is safely applied at the start of the next underlying step on the stepping thread via pre-step callbacks [genesis/engine/interactive_scene.py:41-62]().

### ImGui Overlay Plugin
`ImGuiOverlayPlugin` attaches to the viewer and embeds `InteractiveScene` to provide UI panels for simulation control, joint sliders, and live scene editing [genesis/ext/pyrender/overlay/plugin.py:58-90]().

### CLI Entrypoints
Genesis exposes a command-line interface supporting `launch`, `play`, `replay`, and `animate` commands [genesis/_main.py:14-164](). `launch` loads URDF/MJCF/USD/Mesh assets or `.gscene` files into an interactive scene viewer [genesis/_main.py:14-102]().

Diagram: Natural Language to Code Entity Space for Interactive Systems

```mermaid
flowchart TB
    subgraph "Natural Language Space"
      CLI_NL["Command Line Interface"]
      UI_NL["ImGui Control Panel"]
      INT_SCENE_NL["Interactive Scene Wrapper"]
      SCENE_CORE_NL["Core Scene Orchestrator"]
    end

    subgraph "Code Entity Space"
      GS_MAIN["genesis._main.launch()"]
      GS_PLUGIN["genesis.ext.pyrender.overlay.plugin.ImGuiOverlayPlugin"]
      GS_INTERACTIVE["genesis.engine.interactive_scene.InteractiveScene"]
      GS_SCENE["genesis.engine.scene.Scene"]
      GS_SIM["genesis.engine.simulator.Simulator"]
    end

    CLI_NL -->|invokes| GS_MAIN
    UI_NL -->|interacts with| GS_PLUGIN
    GS_PLUGIN -->|wraps| GS_INTERACTIVE
    GS_INTERACTIVE -->|controls| GS_SCENE
    GS_SCENE -->|drives| GS_SIM

    GS_MAIN -->|creates| GS_SCENE
    GS_INTERACTIVE -->|registers callback| GS_SCENE
```

Sources: [genesis/_main.py:14-150](), [genesis/engine/interactive_scene.py:27-120](), [genesis/ext/pyrender/overlay/plugin.py:58-115]()

---

## Diagram: Mapping Scene Orchestration Concepts to Code Entities

```mermaid
graph TB
    subgraph "Natural Language Space"
      SCENE_NL["Scene Orchestrator"]
      SIM_NL["Multi-Solver Simulator"]
      ENT_NL["Physical Entity"]
      INTERACTIVE_NL["Interactive Controller"]
      SERIALIZATION_NL["Scene Checkpoint"]
    end

    subgraph "Code Entity Space"
      GS_SCENE["genesis.engine.scene.Scene"]
      GS_SIM["genesis.engine.simulator.Simulator"]
      GS_ENTITY["genesis.engine.entities.base_entity.Entity"]
      GS_INTERACTIVE["genesis.engine.interactive_scene.InteractiveScene"]
      GS_CHECKPOINT["genesis.engine.scene.SceneCheckpoint"]
    end

    SCENE_NL -->|manages| ENT_NL
    SCENE_NL -->|contains| SIM_NL
    SCENE_NL -->|wrapped by| INTERACTIVE_NL
    SCENE_NL -->|exports to| SERIALIZATION_NL

    GS_SCENE -->|`_entities` list| GS_ENTITY
    GS_SCENE -->|`_sim` instance| GS_SIM
    GS_INTERACTIVE -->|`_scene` reference| GS_SCENE
    GS_CHECKPOINT -->|`scene` description| GS_SCENE
```

Sources: [genesis/engine/scene.py:73-104](), [genesis/engine/scene.py:140-170](), [genesis/engine/simulator.py:54-70](), [genesis/engine/interactive_scene.py:27-45]()

---

# Page: Simulation Loop and State Management

# Simulation Loop and State Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py
- genesis/engine/states/entities.py
- genesis/engine/states/solvers.py
- genesis/recorders/trajectory.py
- genesis/utils/serialization.py
- tests/rigid/test_serialization.py

</details>



This page documents the simulation stepping mechanism and state management system in Genesis. It covers the dual-level stepping structure (step/substep), checkpoint-based memory management for gradients, and state I/O operations.

For information about solver coordination during substeps, see [Multi-Solver Architecture](#2.4). For details on configuration options, see [Configuration System](#2.5). For scene initialization and entity management, see [Scene Management and Orchestration](#2.2).

---

## Purpose and Overview

The simulation loop serves as the runtime heartbeat of Genesis, updating physics at discrete intervals. It operates on a **step/substep hierarchy**, where a user-facing `step()` call internally runs multiple substeps to ensure stable and accurate numerical integration. State management supports checkpointing enabling differentiable physics and facilitates scene reset and restoration.

### Core Components

- `Simulator.step()` — Top-level stepping entry point.
- `Simulator.substep(f_local)` — Executes one physics substep, coordinating multiple solvers via coupling protocol.
- `Simulator.save_ckpt()` / `Simulator.load_ckpt()` — Save/load simulation checkpoints for gradient computation.
- `SimState` — Serializable snapshot of simulation state across all solvers.
- `QueriedStates` — Cache tracking states queried by users for backward gradient computation.

Sources: [genesis/engine/simulator.py:262-337](), [genesis/engine/scene.py:705-765]()

---

## Step vs Substep Hierarchy

### Terminology and Indexing

Simulation time is discretized into steps and substeps:

| Term | Symbol | Description |
|---|---|---|
| Step duration | dt (Δt) | Time duration of one step (user-facing simulation tick) |
| Substeps | n_s | Number of substeps per step (for numerical stability) |
| Substep dt | δt | Duration of one substep = dt / substeps |
| f_global | f_g | Global substep counter (absolute count, unbounded) |
| f_local | f_l | Local substep index (windowed into memory buffer) |
| s_global | s_g | Global step counter (absolute count) |
| s_local | s_l | Local step counter (within memory window) |

The system tracks both **global** indices for overall progress and **local** indices that wrap cyclically within a memory window for checkpointing. This allows efficient gradient computation without unbounded memory consumption.

### Index Conversion

```python
f_local = f_global % substeps_local           # Local index for buffer access
s_local = f_local // substeps                  # Local step within buffer
s_global = f_global // substeps                 # Absolute step count
```

`substeps_local` defines the size of the memory window used for state buffering and checkpointing.

Sources: [genesis/engine/simulator.py:102-107](), [genesis/engine/simulator.py:241-256]()

---

### Step Configuration Parameters

Users configure stepping parameters through `SimOptions`:

```python
scene = gs.Scene(
    sim_options=gs.options.SimOptions(
        dt=0.01,              # 10 ms per step
        substeps=10,          # 10 substeps per step
        substeps_local=100,   # Local buffer window size (for gradients)
        requires_grad=True,   # Enable differentiable physics & checkpointing
    )
)
```

- `dt`: Time (seconds) per step
- `substeps`: Number of physics substeps within each step
- `substeps_local`: Size of local checkpoint buffer
- `requires_grad`: Enable gradient tracking and checkpointing

Sources: [genesis/engine/simulator.py:102-107]()

---

## Main Simulation Loop

### Stepping Flow Diagram

Title: "Simulation Stepping Flow"
```mermaid
flowchart TD
    User["User calls scene.step()"]
    SceneStep["Scene.step()"]
    RecordPre["RecorderManager: Pre-step Recording"]
    SimStep["Simulator.step()"]
    CheckError["Check errno (every 10 substeps)"]
    ProcessInput["Simulator.process_input()"]
    SubstepLoop["for _ in range(substeps)"]
    Substep["Simulator.substep(f_local)"]
    IncrCounter["_cur_substep_global += 1"]
    SaveCkpt["Simulator.save_ckpt() if f_local==0"]
    ClearForce["rigid_solver.clear_external_force()"]
    SensorStep["SensorManager.step()"]
    VisUpdate["Visualizer.update()"]
    RecordPost["RecorderManager: Post-step Recording"]

    User --> SceneStep
    SceneStep --> RecordPre
    RecordPre --> SimStep
    SimStep --> CheckError
    CheckError --> ProcessInput
    ProcessInput --> SubstepLoop
    SubstepLoop --> Substep
    Substep --> IncrCounter
    IncrCounter --> SaveCkpt
    SaveCkpt --> SubstepLoop
    SubstepLoop --> ClearForce
    ClearForce --> SensorStep
    SensorStep --> VisUpdate
    VisUpdate --> RecordPost
```
Sources: [genesis/engine/scene.py:705-765](), [genesis/engine/simulator.py:262-286]()

#### Flow Explanation

1. **Error Checking**
   Every 10 substeps, `rigid_solver.check_errno()` confirms simulation numerical health.

2. **Process Input**
   Applies user commands such as velocity, position targets, and control forces.

3. **Substeps Loop**
   Runs internal physics substeps for stability and accuracy.

4. **Checkpointing**
   Saves simulation state at substep boundaries to enable backward gradient passes.

5. **Cleanup and Visualization**
   External forces cleared; sensors updated; visualizer advances frames.

Sources: [genesis/engine/scene.py:705-765](), [genesis/engine/simulator.py:262-286]()

---

### Substep Execution Protocol

Each substep coordinates solvers through a coupling protocol, ensuring multi-physics consistency.

Title: "Substep Coupling Protocol"
```mermaid
flowchart LR
    Substep["Simulator.substep(f_local)"]
    Preprocess["coupler.preprocess(f)"]
    PreCoupling["substep_pre_coupling(f)"]
    Coupling["coupler.couple(f)"]
    PostCoupling["substep_post_coupling(f)"]

    Substep --> Preprocess
    Preprocess --> PreCoupling
    PreCoupling --> Coupling
    Coupling --> PostCoupling

    PreCoupling -.-> SolverPre["Solvers: substep_pre_coupling()"]
    PostCoupling -.-> SolverPost["Solvers: substep_post_coupling()"]
```
Sources: [genesis/engine/simulator.py:310-337]()

**Phases:**
- **preprocess(f):** Prepares the coupling boundary conditions.
- **substep_pre_coupling(f):** Each solver advances its state independently.
- **coupler.couple(f):** Exchanges forces, constraints, and interactions among solvers.
- **substep_post_coupling(f):** Solvers finalize their states post-coupling.

Sources: [genesis/engine/simulator.py:310-337]()

---

### Fast Path for Rigid-Only Simulations

When there is only a rigid solver active and gradients are disabled, the simulation bypasses coupling for speed:

```python
if self._rigid_only and not self._requires_grad:
    for _ in range(self._substeps):
        self.rigid_solver.substep(self.cur_substep_local)
        self._cur_substep_global += 1
```

This path calls the rigid solver substep directly, avoiding coupling overhead.

Sources: [genesis/engine/simulator.py:270-273](), [genesis/engine/simulator.py:191-197]()

---

## State Management

### State Structure Hierarchy

Genesis maintains simulation state snapshots through several layered classes:

Title: "State Classes Hierarchy"
```mermaid
classDiagram
    class SimState {
        +scene: Scene
        +s_global: int
        +f_local: int
        +solvers_state: List[SolverState]
        +requires_grad: bool
    }

    class SolverState {
        <<abstract>>
        +solver: Solver
        +timestep: int
        +entities_state: List[EntityState]
    }

    class RigidSolverState {
        +qpos: Tensor
        +dofs_vel: Tensor
        +dofs_acc: Tensor
        +links_pos: Tensor
        +links_quat: Tensor
        +friction_ratio: Tensor
    }

    class KinematicSolverState {
        +qpos: Tensor
        +dofs_vel: Tensor
        +links_pos: Tensor
        +links_quat: Tensor
        +i_pos_shift: Tensor
    }

    class ToolSolverState {
        +entities: List[ToolEntityState]
    }

    class MPMSolverState {
        +pos: Tensor
        +vel: Tensor
        +C: Tensor
        +F: Tensor
        +Jp: Tensor
        +active: Tensor
    }

    class SPHSolverState {
        +pos: Tensor
        +vel: Tensor
        +active: Tensor
    }

    class FEMSolverState {
        +pos: Tensor
        +vel: Tensor
        +active: Tensor
    }

    class ToolEntityState {
        +pos: Tensor
        +quat: Tensor
        +vel: Tensor
        +ang: Tensor
    }

    class MPMEntityState {
        +pos: Tensor
        +vel: Tensor
        +C: Tensor
        +F: Tensor
        +Jp: Tensor
        +active: Tensor
    }

    class SPHEntityState {
        +pos: Tensor
        +vel: Tensor
    }

    class FEMEntityState {
        +pos: Tensor
        +vel: Tensor
        +active: Tensor
    }

    class RigidEntityState {
        +pos: Tensor
        +quat: Tensor
    }

    SimState "1" --> "*" SolverState : consists_of
    SolverState <|-- RigidSolverState
    SolverState <|-- KinematicSolverState
    SolverState <|-- ToolSolverState
    SolverState <|-- MPMSolverState
    SolverState <|-- SPHSolverState
    SolverState <|-- FEMSolverState

    ToolSolverState "1" --> "*" ToolEntityState : manages
    MPMSolverState "1" --> "*" MPMEntityState : manages
    SPHSolverState "1" --> "*" SPHEntityState : manages
    FEMSolverState "1" --> "*" FEMEntityState : manages
    RigidSolverState "1" --> "*" RigidEntityState : manages
```
Sources: [genesis/engine/states/solvers.py](), [genesis/engine/states/entities.py]()

- `SimState` captures the global state for all solvers at a given time.
- `SolverState` contains solver-specific dynamic states.
- `EntityState` stores per-object information such as position, velocity, deformation gradients, etc.

Sources: [genesis/engine/states/solvers.py](), [genesis/engine/states/entities.py]()

---

### Getting and Setting State

Users interact with the simulation state through the `Scene` API:

```python
# Capture current simulation state
state = scene.get_state()

# Restore simulation state entirely or partially
scene.reset(state=state)
scene.reset(state=state, envs_idx=[0, 2, 5])  # Partial reset of batch envs
```

- `get_state()` produces a `SimState` instance reflecting current global and solver states.
- `reset()` restores simulation state fully or only for selected parallel environments. This supports selective scene resumption during RL training.

Internally, resetting calls each solver's `set_state(0, solver_state, envs_idx)`.

Sources: [genesis/engine/simulator.py:213-225](), [genesis/engine/simulator.py:400-411](), [genesis/engine/scene.py:766-835]()

---

### Internal State Data Structures

The state arrays backing simulation variables use Quadrants field and ndarray types with data-oriented designs. Notable structs include:

| Structure | Description | Location |
|---|---|---|
| `StructRigidGlobalInfo` | Rigid body global parameters | [genesis/utils/array_class.py:92-127]() |
| `StructConstraintState` | Constraint solver states | [genesis/utils/array_class.py:184-255]() |
| `StructColliderState` | Collision detection data | [genesis/utils/array_class.py:522-546]() |
| `StructContactData` | Contact information (points, normals) | [genesis/utils/array_class.py:349-360]() |

Fields use `V` (scalar), `V_VEC` (vector), or `V_MAT` (matrix) types depending on config using Quadrants data types. These arrays support gradient computation by selecting `needs_grad=True`.

Sources: [genesis/utils/array_class.py:16-23](), [genesis/utils/array_class.py:88-178]()

---

## Checkpointing for Differentiable Physics

### Checkpoint System Overview

Genesis exploits a **windowed checkpointing** mechanism to balance memory usage with gradient computation feasibility. It saves simulation states periodically, then reloads and re-executes intermediate states during the backward pass.

Title: "Windowed Checkpointing Sequence"
```mermaid
sequenceDiagram
    participant U as User
    participant Sim as Simulator
    participant Mem as Buffer

    U->>Sim: step() x 10 (forward pass)
    loop Every 10 substeps
        Sim->>Mem: save_ckpt()
    end

    U->>Sim: loss.backward()
    Sim->>Mem: load_ckpt()
    Sim->>Sim: replay forward with in_backward=True
    Sim->>Sim: run backward through substeps
```
Sources: [genesis/engine/simulator.py:362-394](), [tests/test_grad.py:19-99]()

#### Checkpoint dynamics:

- **Forward pass** saves checkpoints every `substeps_local` substeps (usually 1 step).
- **Backward pass** loads checkpoints, replays forward to reconstruct intermediate states, and backpropagates gradients.
- **Memory reuse** overwrites oldest checkpoints as simulation proceeds.

Sources: [genesis/engine/simulator.py:362-394](), [tests/test_grad.py:19-99]()

---

### Checkpoint Save (Snippet)

```python
def save_ckpt(self):
    ckpt_start_substep = self._cur_substep_global - self._substeps_local
    ckpt_name = f"{ckpt_start_substep}"

    for solver in self._active_solvers:
        solver.save_ckpt(ckpt_name)
```

- Called at substep boundaries when `cur_substep_local == 0`.
- Each solver saves its relevant state tensors with gradient flags.

Sources: [genesis/engine/simulator.py:362-378]()

---

### Checkpoint Load and Forward Replay

```python
def load_ckpt(self):
    ckpt_start_substep = self._cur_substep_global - self._substeps_local
    ckpt_name = f"{ckpt_start_substep}"

    for solver in self._active_solvers:
        solver.load_ckpt(ckpt_name)

    self._cur_substep_global = ckpt_start_substep
    for _ in range(self._steps_local):
        self.step(in_backward=True)
```

- Loads saved checkpoint state.
- Sets global substep counter to checkpoint start.
- Replays forward through all substeps in the window with `in_backward=True` (no new checkpoints saved).

Replaying reconstructs intermediate states needed for backward gradient computation.

Sources: [genesis/engine/simulator.py:379-394]()

---

## Gradient Flow and Queried State Tracking

Genesis captures gradient flow efficiently by tracking which states are queried by the user:

Title: "Gradient Flow Architecture"
```mermaid
flowchart TD
    Forward["Forward Pass: scene.step()"]
    GetState["User: state = scene.get_state()"]
    QueryCache["QueriedStates: cache state"]
    Loss["User: compute loss"]
    Backward["loss.backward()"]
    CollectGrad["Simulator.collect_output_grads()"]
    AddGrad["Add grads to solver states"]
    StepGrad["Simulator._step_grad()"]

    Forward --> GetState
    GetState --> QueryCache
    QueryCache --> Loss
    Loss --> Backward
    Backward --> CollectGrad
    CollectGrad --> AddGrad
    AddGrad --> StepGrad
```
Sources: [genesis/engine/simulator.py:147-148, 347-360](), [tests/test_grad.py:75-93]()

- `QueriedStates` keeps references to all states returned by `get_state()`.
- During backward, gradients are collected from these states and distributed into solver internal states for gradient accumulation.

Sources: [genesis/engine/simulator.py:147-148](), [genesis/engine/simulator.py:347-360](), [tests/test_grad.py:75-93]()

---

## Backward Pass Execution

### Gradient Computation Flow

The backward pass processes substeps in reverse order, leveraging checkpointing and replay:

```python
def _step_grad(self):
    for f_local in reversed(range(self._substeps)):
        if f_local == 0:
            self.load_ckpt()  # reload the checkpoint and replay forward

        self._cur_substep_global -= 1
        self.sub_step_grad(f_local)

    self.process_input_grad()
```

The `sub_step_grad(f)` method executes the reverse coupling pipeline:

```python
def sub_step_grad(self, f):
    self.substep_post_coupling_grad(f)
    self._coupler.couple_grad(f)
    self.substep_pre_coupling_grad(f)
```

Where the order is inverted relative to forward:

- `post_coupling_grad` → `couple_grad` → `pre_coupling_grad`

Sources: [genesis/engine/simulator.py:288-297](), [genesis/engine/simulator.py:316-337]()

---

### Example Gradient Accumulation (Test Case)

Referencing `tests/test_grad.py`:

```python
scene = gs.Scene(sim_options=gs.options.SimOptions(dt=2e-3, substeps=10, requires_grad=True))
# Add entities and build scene

# Forward pass with gradient tracking
v_i = gs.tensor([[0.0, 1.0, 0.0]], requires_grad=True)
stick.set_velocity(v_i)

scene.step()
# Compute loss based on queried state...

# Backward pass
loss.backward()
print(v_i.grad)  # Non-zero if v_i influences loss
```

This flow demonstrates how gradients flow back to user inputs via checkpointing and replay.

Sources: [tests/test_grad.py:16-94]()

---

## Process Input and Control Flow

### Applying Inputs

Control inputs (position targets, velocities, control forces) are applied at each `step()` before the substep loop:

```python
def process_input(self, in_backward=False):
    for solver in self._active_solvers:
        solver.process_input(in_backward=in_backward)
```

User-level commands such as `entity.set_velocity()`, `entity.control_dofs_position()`, or `entity.control_dofs_force()` enqueue target actions consumed during substeps.

Sources: [genesis/engine/simulator.py:298-308](), [genesis/engine/entities/tool_entity/tool_entity.py:70-84]()

---

### Backpropagating Through Inputs

During backward, inputs gradients propagate via:

```python
def process_input_grad(self):
    for solver in reversed(self._active_solvers):
        solver.process_input_grad()
```

This ensures gradient updates flow back through control inputs.

Example from tests:

```python
v_i = gs.tensor([[0.0, 1.0, 0.0]], requires_grad=True)
stick.set_velocity(v_i)
scene.step()
loss.backward()
print(v_i.grad)  # Gradient received
```

Sources: [genesis/engine/simulator.py:306-308](), [tests/test_grad.py:96-98]()

---

## Memory Management and Efficiency

### Local Memory Window Tradeoffs

| `substeps_local` size | Memory Usage | Recomputation Load | Typical Use Case |
|---|---|---|---|
| `substeps` (1 step) | Minimal | Maximum (long replay) | Very long horizon, memory limited |
| 10 × `substeps` | Moderate | Balanced | Default balance |
| Full simulation horizon | Maximum | None | Short horizon, speed critical |

Memory scales roughly with `O(substeps_local × dof × envs × float_size)`.

For example, 100 DOFs, 16 envs at float32 and 100 `substeps_local` ≈ 6.4MB per array.

Sources: [genesis/engine/simulator.py:104-107]()

---

### State Array Allocation

State arrays are pre-allocated when building the scene:

```python
StructRigidGlobalInfo(
    qpos=V(dtype=gs.qd_float, shape=(solver.n_qs_, _B)),
    qpos_next=V(dtype=gs.qd_float, shape=(solver.n_qs_, _B)),
    mass_mat=V(dtype=gs.qd_float, shape=(solver.n_dofs_, solver.n_dofs_, _B)),
    # ...
)
```

- `_B` = total batch size (parallel environments × substeps_local)
- `V` is either `qd.ndarray` or `qd.field` depending on use_ndarray flag for performance tuning.

Sources: [genesis/utils/array_class.py:129-177]()

---

## Integration with Scene API

### Scene-Level Stepping

User interacts with `Scene`:

```python
scene = gs.Scene(...)
scene.build(n_envs=4)

for step in range(1000):
    scene.step()  # Internally calls Simulator.step()

    # Query state and control entities
    state = scene.get_state()
    robot.control_dofs_position(target_qpos)
```

`Scene.step()` adds recorder management, visualization updates, and profiling around `Simulator.step()`.

Sources: [genesis/engine/scene.py:705-765]()

---

### Reset and Environment Management

```python
scene.reset()                            # Full reset
scene.reset(envs_idx=[0, 3, 5])         # Partial reset of selected environments
scene.reset(state=state, envs_idx=[1,2])  # Reset to a saved state selectively
```

Partial resets support efficient handling of batched environments, common in RL training.

Sources: [genesis/engine/scene.py:766-835](), [genesis/engine/simulator.py:213-225]()

---

## Summary and Key Points

- The simulation consists of **user-visible steps** subdivided into **multiple substeps** for numerical stability and accuracy.
- The loop internally manages **global** and **local** counters for time indices and memory windows.
- **Checkpointing** enables differentiable physics through state saving at intervals and re-execution during backward passes.
- The **coupler protocol** coordinates multiple solvers in each substep via preprocess, pre_coupling, coupling, and post_coupling phases.
- Substep gradients flow in reverse order during backward passes.
- **QueriedStates** cache tracks collected states accessed by users to correctly propagate gradients.
- The system efficiently manages memory tradeoffs between memory usage and recomputation effort through `substeps_local` size.
- `Scene` class orchestrates stepping, visualization, recorders, and user control integration atop `Simulator`.

Sources: [genesis/engine/simulator.py](), [genesis/engine/scene.py](), [tests/test_grad.py]()

---

## Diagrams Bridging Natural Language to Code Entities

### Diagram 1: Simulation Loop - From User to Simulator Methods

Title: "Code Entity Bridge: Simulation Stepping Pipeline"
```mermaid
flowchart LR
    User["User calls Scene.step()"]
    SceneStep["Scene.step()"]
    RecorderPre["RecorderManager.record_pre_step()"]
    SimStep["Simulator.step()"]
    ProcessInput["Simulator.process_input()"]
    SubstepLoop["Loop over substeps"]
    SubstepCall["Simulator.substep(f_local)"]
    CouplerCall["coupler.couple(f)"]
    SolverPre["solvers.substep_pre_coupling(f)"]
    SolverPost["solvers.substep_post_coupling(f)"]
    CheckError["rigid_solver.check_errno()"]
    SaveCkpt["Simulator.save_ckpt()"]
    VisualizerUpdate["Visualizer.update()"]
    RecorderPost["RecorderManager.record_post_step()"]

    User --> SceneStep
    SceneStep --> RecorderPre
    RecorderPre --> SimStep
    SimStep --> CheckError
    CheckError --> ProcessInput
    ProcessInput --> SubstepLoop
    SubstepLoop --> SubstepCall
    SubstepCall --> SolverPre
    SubstepCall --> CouplerCall
    SubstepCall --> SolverPost
    SubstepCall --> SaveCkpt
    SubstepLoop --> VisualizerUpdate
    VisualizerUpdate --> RecorderPost
```
Sources: [genesis/engine/scene.py:705-765](), [genesis/engine/simulator.py:262-337]()

### Diagram 2: State Management - How State Objects Connect to Code

Title: "Code Entity Bridge: State Container Classes"
```mermaid
classDiagram
    direction LR
    class Scene {
        +step()
        +get_state(): SimState
        +reset(state)
    }
    class Simulator {
        +step()
        +substep()
        +save_ckpt()
        +load_ckpt()
        +get_state(): SimState
        +set_state(SimState)
    }
    class SimState {
        +s_global
        +f_local
        +solvers_state: list
    }
    class SolverState {
        +solvers_state_fields
    }
    class QueriedStates {
        +cache of SimStates accessed
    }

    Scene --> Simulator : uses
    Scene --> SimState : returns
    Simulator --> SimState : returns
    Simulator --> SolverState : manages
    Scene --> QueriedStates : tracks
    SimState --> SolverState : contains
    SolverState --> QueriedStates : referenced_by
```
Sources: [genesis/engine/simulator.py:147-148](), [genesis/engine/simulator.py:347-360](), [genesis/engine/states/solvers.py:5-110](), [genesis/engine/states/entities.py:3-134]()

---

# Sources:
- [genesis/engine/simulator.py:102-107]()
- [genesis/engine/simulator.py:104-107]()
- [genesis/engine/simulator.py:147-148]()
- [genesis/engine/simulator.py:191-197]()
- [genesis/engine/simulator.py:213-225]()
- [genesis/engine/simulator.py:241-256]()
- [genesis/engine/simulator.py:262-286]()
- [genesis/engine/simulator.py:262-337]()
- [genesis/engine/simulator.py:270-273]()
- [genesis/engine/simulator.py:288-297]()
- [genesis/engine/simulator.py:298-308]()
- [genesis/engine/simulator.py:306-308]()
- [genesis/engine/simulator.py:310-337]()
- [genesis/engine/simulator.py:316-337]()
- [genesis/engine/simulator.py:347-360]()
- [genesis/engine/simulator.py:362-378]()
- [genesis/engine/simulator.py:362-394]()
- [genesis/engine/simulator.py:379-394]()
- [genesis/engine/simulator.py:400-411]()
- [genesis/engine/scene.py:705-765]()
- [genesis/engine/scene.py:766-835]()
- [genesis/engine/entities/tool_entity/tool_entity.py:70-84]()
- [genesis/engine/states/solvers.py]()
- [genesis/engine/states/solvers.py:5-110]()
- [genesis/engine/states/entities.py]()
- [genesis/engine/states/entities.py:3-134]()
- [genesis/utils/array_class.py:16-23]()
- [genesis/utils/array_class.py:88-178]()
- [genesis/utils/array_class.py:92-127]()
- [genesis/utils/array_class.py:129-177]()
- [genesis/utils/array_class.py:184-255]()
- [genesis/utils/array_class.py:349-360]()
- [genesis/utils/array_class.py:522-546]()
- [tests/test_grad.py:16-94]()
- [tests/test_grad.py:19-99]()
- [tests/test_grad.py:75-93]()
- [tests/test_grad.py:96-98]()

---

# Page: Multi-Solver Architecture

# Multi-Solver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/entities/fem_entity.py
- genesis/engine/entities/hybrid_entity.py
- genesis/engine/entities/mpm_entity.py
- genesis/engine/entities/particle_entity.py
- genesis/engine/entities/pbd_entity.py
- genesis/engine/entities/sph_entity.py
- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py
- genesis/engine/solvers/fem_solver.py
- genesis/engine/solvers/mpm_solver.py
- genesis/engine/solvers/pbd_solver.py
- genesis/engine/solvers/sph_solver.py

</details>



This document describes Genesis's multi-solver architecture, which enables unified simulations across heterogeneous physics domains—such as rigid body dynamics (`RigidSolver`), finite element deformables (`FEMSolver`), material point method fluids/solids (`MPMSolver`), smoothed particle hydrodynamics (`SPHSolver`), position-based dynamics (`PBDSolver`), smoke/fluid solvers (`SFSolver`), and kinematic/tool solvers (`KinematicSolver`). The architecture orchestrates multiple distinct physics solvers and coordinates their interactions through a flexible coupling system managed by the top-level `Simulator` (`[genesis/engine/simulator.py:54-140]()`).

---

## 1. Architecture Overview and Solver Registry

Genesis implements a hierarchical architecture where the `Scene` acts as the overarching environment container (`[genesis/engine/scene.py:141-171]()`), and the `Simulator` manages all simulation substeps, active solvers, and the inter-solver coupler (`[genesis/engine/simulator.py:54-140]()`). Each solver inherits from the base `Solver` class (often mixing in `TimeBasedMixin` and `GravityMixin`) and operates on its own set of Quadrants-backed field structures (`[genesis/engine/solvers/base_solver.py:40-148]()`, `[genesis/engine/solvers/mpm_solver.py:28-154]()`, `[genesis/engine/solvers/fem_solver.py:25-156]()`).

### Diagram: Simulator and Solver Class Composition

```mermaid
graph TB
    subgraph "Scene & Simulator Space"
        Scene["Scene<br/>genesis.engine.scene.Scene"]
        Simulator["Simulator<br/>genesis.engine.simulator.Simulator"]
    end

    subgraph "Solver Registry & Base Classes"
        SolverBase["Solver<br/>genesis.engine.solvers.base_solver.Solver"]
        TimeMixin["TimeBasedMixin<br/>genesis.engine.solvers.base_solver.TimeBasedMixin"]
        GravityMixin["GravityMixin<br/>genesis.engine.solvers.base_solver.GravityMixin"]
    end

    subgraph "Specialized Solvers"
        RigidSolver["RigidSolver<br/>genesis.engine.solvers.RigidSolver"]
        KinematicSolver["KinematicSolver<br/>genesis.engine.solvers.KinematicSolver"]
        MPMSolver["MPMSolver<br/>genesis.engine.solvers.mpm_solver.MPMSolver"]
        SPHSolver["SPHSolver<br/>genesis.engine.solvers.sph_solver.SPHSolver"]
        PBDSolver["PBDSolver<br/>genesis.engine.solvers.pbd_solver.PBDSolver"]
        FEMSolver["FEMSolver<br/>genesis.engine.solvers.fem_solver.FEMSolver"]
        SFSolver["SFSolver<br/>genesis.engine.solvers.sf_solver.SFSolver"]
    end

    subgraph "Couplers"
        SAP["SAPCoupler<br/>genesis.engine.couplers.SAPCoupler"]
        Legacy["LegacyCoupler<br/>genesis.engine.couplers.LegacyCoupler"]
        IPC["IPCCoupler<br/>genesis.engine.couplers.IPCCoupler"]
    end

    Scene --> Simulator
    Simulator --> RigidSolver
    Simulator --> KinematicSolver
    Simulator --> MPMSolver
    Simulator --> SPHSolver
    Simulator --> PBDSolver
    Simulator --> FEMSolver
    Simulator --> SFSolver
    Simulator --> SAP
    Simulator --> Legacy
    Simulator --> IPC

    RigidSolver -.-> SolverBase
    MPMSolver -.-> SolverBase
    SPHSolver -.-> SolverBase
    PBDSolver -.-> SolverBase
    FEMSolver -.-> SolverBase

    SolverBase --> TimeMixin
    SolverBase --> GravityMixin
```

Sources: `[genesis/engine/scene.py:141-171]()`, `[genesis/engine/simulator.py:54-140]()`, `[genesis/engine/solvers/base_solver.py:40-148]()`, `[genesis/engine/solvers/mpm_solver.py:27-38]()`, `[genesis/engine/solvers/fem_solver.py:25-35]()`

---

## 2. Material Routing and Entity Dispatch

Genesis automatically routes physical entities to their corresponding physics solvers based on the entity's material declaration. When an entity is created via `Scene.add_entity()`, the request is dispatched to `Simulator._add_entity()`, which inspects the material inheritance hierarchy (`[genesis/engine/simulator.py:147-187]()`).

Because specialized material classes derive from broader base classes (e.g., `Rigid` derives from `Kinematic`, and `Hybrid` combines rigid and soft representations), the simulator queries candidate solvers in order of derivation specificity using each solver's `material_cls` attribute (`[genesis/engine/simulator.py:158-187]()`, `[genesis/engine/solvers/mpm_solver.py:30]()`, `[genesis/engine/solvers/fem_solver.py:26]()`). For `HybridEntity` instances, the entity itself splits components across both rigid and MPM/FEM solvers and registers bidirectional coupling structures (`[genesis/engine/entities/hybrid_entity.py:31-155]()`).

Sources: `[genesis/engine/simulator.py:147-187]()`, `[genesis/engine/solvers/mpm_solver.py:28-32]()`, `[genesis/engine/solvers/fem_solver.py:25-28]()`, `[genesis/engine/entities/hybrid_entity.py:31-155]()`

---

## 3. Inter-Solver Coupling Architecture

Interactions between disparate physical domains (such as rigid robots manipulating soft MPM objects, or clothing interacting with rigid links) are handled via pluggable coupler modules managed by the `Simulator` (`[genesis/engine/simulator.py:128-140]()`).

Genesis supports three primary coupling implementations:
1. `SAPCoupler`: Semi-Analytic Primal coupler that formulates unified multi-phase contact and constraint problems across solvers (`[genesis/engine/simulator.py:129-130]()`).
2. `LegacyCoupler`: Velocity-level coupling for simpler momentum exchanges (`[genesis/engine/simulator.py:131-132]()`).
3. `IPCCoupler`: Incremental Potential Contact coupler specialized for barrier-based contact handling in cloth and volumetric deformables (`[genesis/engine/simulator.py:133-134]()`).

Sources: `[genesis/engine/simulator.py:128-140]()`

---

## 4. Substep Execution and Data Flow

The `Simulator` coordinates time integration across all active solvers by dividing each global simulation step (`dt`) into multiple substeps (`substep_dt = dt / substeps`) (`[genesis/engine/simulator.py:75-78]()`). 

### Diagram: Substep Execution and Coupling Data Flow

```mermaid
graph TB
    subgraph "Simulation Step Entry"
        StepStart["Simulator.step()<br/>genesis.engine.simulator.Simulator"]
    end

    subgraph "Per-Substep Loop"
        SubstepStart["Substep Loop<br/>for cur_substep_local in range(substeps)"]
        PreCoupling["Pre-Coupling State Sync<br/>Simulator._coupler.pre_step()"]
        SolverIntegrate["Solver Integration Pass<br/>solver.substep() / P2G / G2P / Newton PCG"]
        InterSolverCouple["Inter-Solver Force/Contact Resolution<br/>SAPCoupler / IPCCoupler"]
        PostCoupling["Post-Substep Synchronization<br/>Update Global State Buffers"]
    end

    subgraph "State & Error Check"
        CheckErrno["Solver.update_errno() & check_errno()<br/>genesis.engine.solvers.base_solver.merge_errno"]
        StepComplete["Step Complete & Rollout Recording"]
    end

    StepStart --> SubstepStart
    SubstepStart --> PreCoupling
    PreCoupling --> SolverIntegrate
    SolverIntegrate --> InterSolverCouple
    InterSolverCouple --> PostCoupling
    PostCoupling --> CheckErrno
    CheckErrno --> StepComplete
```

Sources: `[genesis/engine/simulator.py:75-78]()`, `[genesis/engine/solvers/base_solver.py:85-97]()`, `[genesis/engine/solvers/mpm_solver.py:27-154]()`, `[genesis/engine/solvers/fem_solver.py:25-156]()`

---

## 5. State Management, Checkpointing, and Differentiability

State containers (`SimState`, `SimulatorCheckpoint`, and solver-specific state structs like `MPMSolverState`, `FEMSolverState`, `PBDSolverState`) aggregate variables across all active solvers (`[genesis/engine/states/solvers.py]()`, `[genesis/engine/solvers/base_solver.py:42-116]()`). 

- **Checkpoints**: Solvers implement `save_checkpoint()` and `load_checkpoint()` to store boundary states and zero-copy tensor views (`[genesis/engine/simulator.py:45-53]()`, `[genesis/engine/solvers/base_solver.py:99-116]()`).
- **Differentiable Rollouts**: The `RolloutGraph` tracks operations during forward simulation passes (`[genesis/engine/simulator.py:84-104]()`). When entering a backward pass (`begin_backward_pass`), gradients are reset across all active solvers (`solver.reset_grad()`), and error conditions are re-checked after adjoint propagation (`solver.check_errno()`) (`[genesis/engine/simulator.py:84-100]()`).

Sources: `[genesis/engine/simulator.py:45-104]()`, `[genesis/engine/solvers/base_solver.py:42-116]()`, `[genesis/engine/states/solvers.py]()`

---

# References to Key Classes and Methods

- `Scene`: `[genesis/engine/scene.py:141-171]()`
- `Simulator`: `[genesis/engine/simulator.py:54-140]()`
- `Solver` (Base): `[genesis/engine/solvers/base_solver.py:40-148]()`
- `MPMSolver`: `[genesis/engine/solvers/mpm_solver.py:27-154]()`
- `FEMSolver`: `[genesis/engine/solvers/fem_solver.py:25-156]()`
- `SPHSolver`: `[genesis/engine/solvers/sph_solver.py:18-158]()`
- `PBDSolver`: `[genesis/engine/solvers/pbd_solver.py:28-95]()`
- `HybridEntity`: `[genesis/engine/entities/hybrid_entity.py:31-155]()`

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/datatypes.py
- genesis/engine/materials/__init__.py
- genesis/options/__init__.py
- genesis/options/options.py
- genesis/options/solvers.py
- genesis/repr_base.py

</details>



The Configuration System in Genesis provides a hierarchical and extensible options framework for controlling simulation behavior, solver parameters, and inter-solver coupling strategies across the platform. It centralizes configuration into strongly typed classes, enabling both global scene-wide settings and fine-grained solver-specific customizations with runtime validation and clear override semantics.

This page documents the core options classes (`SimOptions`, solver-specific options, and coupler options), their parameters, validation logic via Pydantic, and the flow of configuration through the framework from user instantiation to runtime consumption.

---

## Overview and Architecture

The configuration system is layered hierarchically around three main categories of options, all inheriting from the base `Options` class defined in `genesis/options/options.py:12-28`():

- **Global Simulation Options** (`SimOptions`) — Defines overarching simulation parameters such as timestep, gravity vector, and gradient computation modes [genesis/options/solvers.py:18-55]().
- **Solver-Specific Options** — Customizes parameters for each physics solver including rigid bodies, FEM, MPM, SPH, PBD, and kinematics [genesis/options/__init__.py:4-18]().
- **Coupler Options** — Controls the interactions and coupling protocols between multiple solvers in multi-physics scenarios [genesis/options/solvers.py:56-160]().

The base class `Options` inherits from Pydantic's `BaseModel` and `RBC` (REPR Base Class), enforcing strict type checking (`strict=True`), forbidding extra attributes (`extra="forbid"`), and validating default values (`validate_default=True`) [genesis/options/options.py:12-28]().

### Configuration Hierarchy

Title: "ConfigurationHierarchy"

```mermaid
graph TB
    subgraph "ConfigurationHierarchy"
        SimOptions[""SimOptions (dt, substeps, gravity, requires_grad)""]
        
        subgraph "SolverOptions"
            RigidOptions[""RigidOptions (enable_collision, integrator, constraint_solver)""]
            FEMOptions[""FEMOptions (use_implicit_solver, damping, n_newton_iterations)""]
            MPMOptions[""MPMOptions (particle_size, grid_density, lower_bound, upper_bound)""]
            SPHOptions[""SPHOptions (particle_size, pressure_solver, hash_grid parameters)""]
            PBDOptions[""PBDOptions (particle_size, n_iterations)""]
            KinematicOptions[""KinematicOptions (enable_collision, enable_mujoco_compatibility)""]
        end
        
        subgraph "CouplerOptions"
            LegacyCouplerOptions[""LegacyCouplerOptions (rigid_mpm, rigid_sph, rigid_pbd, rigid_fem)""]
            SAPCouplerOptions[""SAPCouplerOptions (n_sap_iterations, hydroelastic_stiffness)""]
        end
        
        SimOptions --> RigidOptions
        SimOptions --> FEMOptions
        SimOptions --> MPMOptions
        SimOptions --> SPHOptions
        SimOptions --> PBDOptions
        SimOptions --> KinematicOptions
        
        SimOptions -.->|"overrides if solver option is None"| RigidOptions
        SimOptions -.->|"overrides if solver option is None"| FEMOptions
        SimOptions -.->|"overrides if solver option is None"| MPMOptions
        SimOptions -.->|"overrides if solver option is None"| SPHOptions
        SimOptions -.->|"overrides if solver option is None"| KinematicOptions
    end
```

Sources: [genesis/options/options.py:12-28](), [genesis/options/solvers.py:18-160](), [genesis/options/__init__.py:4-18]()

---

## Natural Language to Code Entity Mapping

This section bridges natural language descriptions of configuration subsystems with their concrete code definitions in the repository.

Title: "ConfigurationSubsystemToCodeEntityMapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLGlobal[""Global Simulation Setup""]
        NLSolver[""Rigid Body Tuning""]
        NLCoupling[""Multi-Solver Coupling""]
        NLValidation[""Options Validation Pipeline""]
    end
    subgraph "CodeEntitySpace"
        CE_SimOptions[""SimOptions in genesis/options/solvers.py:18-55""]
        CE_RigidOptions[""RigidOptions in genesis/options/solvers.py""]
        CE_SAP[""SAPCouplerOptions in genesis/options/solvers.py:98-160""]
        CE_OptionsBase[""Options base class in genesis/options/options.py:12-28""]
        CE_ValError[""Options._validation_error in genesis/options/options.py:43-111""]
    end
    NLGlobal --> CE_SimOptions
    NLSolver --> CE_RigidOptions
    NLCoupling --> CE_SAP
    NLValidation --> CE_ValError
    CE_SimOptions --> CE_OptionsBase
    CE_RigidOptions --> CE_OptionsBase
    CE_SAP --> CE_OptionsBase
```

Sources: [genesis/options/options.py:12-111](), [genesis/options/solvers.py:18-160]()

Title: "ConfigurationFlowAndValidationMapping"

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NLUserInstantiation[""User Options Instantiation""]
        NLPydanticVal[""Runtime Type Enforcement""]
        NLErrorHandling[""Informative Traceback Formatting""]
    end
    subgraph "CodeEntitySpace"
        CE_Init[""Options.__init__ in genesis/options/options.py:30-36""]
        CE_ConfigDict[""ConfigDict in genesis/options/options.py:28""]
        CE_ValidationError[""Options._validation_error in genesis/options/options.py:43-111""]
    end
    NLUserInstantiation --> CE_Init
    NLPydanticVal --> CE_ConfigDict
    NLErrorHandling --> CE_ValidationError
```

Sources: [genesis/options/options.py:28-111]()

---

## Core Configuration Classes

### SimOptions — Global Simulation Parameters

The `SimOptions` class encapsulates global parameters governing simulation behavior [genesis/options/solvers.py:18-55]().

**Parameters:**

| Parameter           | Type   | Default         | Description                                                     |
|---------------------|--------|-----------------|-----------------------------------------------------------------|
| `dt`                | float  | 1e-2            | Time duration (seconds) per simulation step [genesis/options/solvers.py:49]() |
| `substeps`          | int    | 1               | Number of substeps per simulation step [genesis/options/solvers.py:50]() |
| `gravity`           | tuple  | (0.0, 0.0, -9.81) | Gravity acceleration vector in N/kg [genesis/options/solvers.py:51]() |
| `floor_height`      | float  | 0.0             | Height of the floor in meters [genesis/options/solvers.py:52]() |
| `requires_grad`     | bool   | False           | Enables differentiable mode [genesis/options/solvers.py:53]() |

Sources: [genesis/options/solvers.py:18-55]()

### Solver-Specific and Coupler Options

Each physics solver implements dedicated subclasses of `Options` [genesis/options/solvers.py:1-915]():
- **RigidOptions**: Configures integrators, collision toggles, constraint solvers, tolerances, and iteration counts.
- **KinematicOptions**: Configures kinematic articulated trees and forward kinematics [genesis/options/__init__.py:5]().
- **FEMOptions**: Configures implicit/explicit integration, Rayleigh damping, Newton iterations, and PCG thresholds [genesis/options/__init__.py:7]().
- **MPMOptions**: Configures particle sizes, grid densities, bounding boxes, and coupling [genesis/options/__init__.py:10]().
- **SPHOptions**: Configures particle diameters, pressure solvers (`WCSPH` or `DFSPH`), and hash grid resolutions [genesis/options/__init__.py:16]().
- **PBDOptions**: Configures position-based constraint iteration counts [genesis/options/__init__.py:11]().
- **LegacyCouplerOptions**: Provides boolean flags for pairwise interactions between solvers (`rigid_mpm`, `rigid_sph`, `rigid_pbd`, `rigid_fem`, etc.) [genesis/options/solvers.py:64-96]().
- **SAPCouplerOptions**: Configures Drake's Semi-Analytic Primal contact solver parameters, including hydroelastic stiffness, PCG limits, and line search configurations [genesis/options/solvers.py:98-160]().

Sources: [genesis/options/solvers.py:1-160](), [genesis/options/__init__.py:4-18]()

---

## Configuration Flow and Validation Pipeline

Title: "ConfigurationFlowAndValidationPipeline"

```mermaid
graph TD
    subgraph "ValidationAndFlow"
        UserInst[""User Instantiates Options Classes""]
        PydanticBase[""Base Options Model in genesis/options/options.py:12-28""]
        ValError[""Validation Error Formatter in genesis/options/options.py:43-111""]
        AttrSet[""Options.__setattr__ in genesis/options/options.py:37-42""]
        SceneBuild[""Scene and Simulator Construction""]
    end
    UserInst --> PydanticBase
    PydanticBase -->|"ValidationError caught"| ValError
    UserInst --> AttrSet
    AttrSet -->|"ValidationError caught"| ValError
    PydanticBase --> SceneBuild
```

Sources: [genesis/options/options.py:12-111]()

**Execution Steps:**
1. **Instantiation:** Users instantiate configuration classes (`SimOptions`, `RigidOptions`, etc.) [genesis/options/options.py:30-36]().
2. **Pydantic Validation:** The `Options` base class validates parameters against type hints and bounds using Pydantic `ConfigDict(strict=True, extra="forbid", validate_default=True)` [genesis/options/options.py:28]().
3. **Error Interception:** Any validation failure during instantiation or attribute assignment (`__setattr__`) invokes `_validation_error` [genesis/options/options.py:43-111](), aggregating errors into readable tracebacks.
4. **Consumption:** Solvers and scenes read these validated options at initialization time.

Sources: [genesis/options/options.py:12-111]()

---

## Common Configuration Patterns

### Pattern 1: Basic Single-Solver Usage

```python
scene = gs.Scene(
    sim_options=gs.options.SimOptions(
        dt=1/60,
        substeps=2,
        gravity=(0, 0, -9.81)
    ),
    rigid_options=gs.options.RigidOptions(
        enable_collision=True,
        integrator=gs.integrator.implicitfast,
        constraint_solver=gs.constraint_solver.Newton,
        iterations=50
    )
)
```

Sources: [genesis/options/solvers.py:18-55]()

### Pattern 2: Differentiable Physics Configuration

```python
scene = gs.Scene(
    sim_options=gs.options.SimOptions(
        dt=0.01,
        substeps=5,
        requires_grad=True
    ),
    rigid_options=gs.options.RigidOptions(
        use_gjk_collision=True
    )
)
```

Sources: [genesis/options/solvers.py:18-55]()

Sources: [genesis/options/options.py:12-146](), [genesis/options/solvers.py:1-160](), [genesis/options/__init__.py:1-39]()

---

# Page: Physics Solvers

# Physics Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py

</details>



This document provides a high-level overview of Genesis's unified physics framework and the specialized solvers that address different physical phenomena. Physics solvers constitute the computational core of Genesis, implementing numerical methods tailored for rigid body dynamics, deformable materials, fluids, particle systems, and more.

The solvers operate under a multi-solver architecture coordinated by the `Simulator` class, enabling concurrent simulation of heterogeneous physics domains and their coupling. For details on each solver type, coupling mechanisms, and differentiability, refer to the child pages linked throughout this document.

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:1-190](), [genesis/options/solvers.py:17-122]()

---

## Unified Physics Framework

Genesis implements a consistent and extensible multi-solver framework wherein various physics solvers coexist and interact through defined coupling mechanisms. The framework defines a base `Solver` class extended by specialized solver implementations (`RigidSolver`, `FEMSolver`, `MPMSolver`, `SPHSolver`, `PBDSolver`, etc.).

```mermaid
graph TD
    subgraph "Framework Base"
        BS["Solver (genesis/engine/solvers/base_solver.py)"]
    end

    subgraph "Specialized Solvers"
        RS["RigidSolver (genesis/engine/solvers/rigid/rigid_solver.py)"]
        FS["FEMSolver (genesis/engine/solvers/fem_solver.py)"]
        MS["MPMSolver (genesis/engine/solvers/mpm_solver.py)"]
        SS["SPHSolver (genesis/engine/solvers/sph_solver.py)"]
        PS["PBDSolver (genesis/engine/solvers/pbd_solver.py)"]
    end

    BS --> RS
    BS --> FS
    BS --> MS
    BS --> SS
    BS --> PS
```
*Figure 1: Class hierarchy bridging abstract solver base to concrete code entities.*

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:1-190](), [genesis/engine/solvers/fem_solver.py:26-34](), [genesis/engine/solvers/mpm_solver.py:28-36](), [genesis/engine/solvers/sph_solver.py:20-27](), [genesis/engine/solvers/pbd_solver.py:28-43]()

---

## Rigid Body Dynamics

The `RigidSolver` class provides maximal coordinate rigid body simulation, fully supporting articulated mechanisms, collision detection, joint constraints, and multiple numerical integration schemes (`Euler`, `implicitfast`, `approximate_implicitfast`).

For comprehensive documentation on articulated systems, forward kinematics/dynamics, mass matrix factorization, islands, and hibernation, see [Rigid Body Dynamics](#3.1).

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:1-211](), [genesis/constants.py:60-72]()

---

## Collision Detection and BVH

Collision handling utilizes a two-phase detection pipeline (broad and narrow phase), accelerated by Bounding Volume Hierarchies (BVH) and support fields. Supported algorithms include MPR, GJK-EPA, and specialized box/capsule contact routines.

For details on the collision pipeline and acceleration structures, see [Collision Detection and BVH](#3.2).

Sources: [genesis/constants.py:121-155]()

---

## Constraint Solving and Contact Resolution

The `ConstraintSolver` architecture handles equality and inequality constraints, joint limits, friction cones, and no-slip conditions using first-order (CG) or second-order (Newton) algorithms.

```mermaid
graph TD
    subgraph "Constraint Solver Code Entities"
        CS["ConstraintSolver (genesis/engine/solvers/rigid/constraint/solver.py)"]
        F_UP["_func_update_constraint_forces (genesis/engine/solvers/rigid/constraint/solver_breakdown.py)"]
        F_QFRC["_func_update_qfrc_constraint_per_dof (genesis/engine/solvers/rigid/constraint/solver_breakdown.py)"]
    end

    CS --> F_UP
    CS --> F_QFRC
```
*Figure 2: Constraint resolution flow connecting solver orchestration to kernel functions.*

For detailed breakdowns of joint limits, friction cones, line search, and solver routines, see [Constraint Solving and Contact Resolution](#3.3).

Sources: [genesis/engine/solvers/rigid/constraint/solver.py:95-154](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:21-118]()

---

## Solver Coupling

Different solvers interact through coupling configurations and mechanisms such as Semi-Analytic Primal (SAP), Material Point Method / Rigid coupling, and legacy interaction pipelines. 

For details on multi-physics coupling architectures, see [Solver Coupling](#3.4).

Sources: [genesis/options/solvers.py:81-161]()

---

## Finite Element Method

The `FEMSolver` simulates deformable objects using tetrahedral elements, featuring implicit and explicit time integration, preconditioned conjugate gradient (PCG) solvers, line search with Armijo conditions, and vertex constraints.

```mermaid
graph TD
    subgraph "FEM Entities and Solvers"
        FE["FEMEntity (genesis/engine/entities/fem_entity.py)"]
        FS_CLS["FEMSolver (genesis/engine/solvers/fem_solver.py)"]
    end

    FS_CLS --> FE
```
*Figure 3: FEM entity-solver association.*

For comprehensive details on tetrahedralization, constitutive models, and constraints, see [Finite Element Method](#3.5).

Sources: [genesis/engine/solvers/fem_solver.py:26-68](), [genesis/engine/entities/fem_entity.py:120-170]()

---

## Material Point Method

The `MPMSolver` implements particle-grid interactions for continuous soft materials, granular flow, and snow using grid-based momentum equations and CPIC coupling.

For details on grid density management, particle states, and boundaries, see [Material Point Method](#3.6).

Sources: [genesis/engine/solvers/mpm_solver.py:28-82]()

---

## Particle-Based Solvers

Particle-based solvers include Smoothed Particle Hydrodynamics (`SPHSolver`) for fluid simulations (WCSPH/DFSPH) and Position-Based Dynamics (`PBDSolver`) for cloth, soft constraints, and particle dynamics.

For implementation details on SPH kernels, spatial hashing, and PBD constraint projections, see [Particle-Based Solvers](#3.7).

Sources: [genesis/engine/solvers/sph_solver.py:20-63](), [genesis/engine/solvers/pbd_solver.py:28-95]()

---

## Material Systems

Genesis defines material properties and definitions across distinct physics domains (Rigid, FEM.Elastic, MPM materials, PBD, SF, hybrid, kinematic).

For a complete description of material property schemas, see [Material Systems](#3.8).

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:17](), [genesis/engine/solvers/fem_solver.py:27](), [genesis/engine/solvers/mpm_solver.py:29]()

---

## Differentiable Physics and Gradients

Backward passes, adjoint solves, manual gradient kernels, differentiable GJK algorithms, and gradient test suites support optimization workflows.

For instructions and details on enabling gradients and running adjoint solves, see [Differentiable Physics and Gradients](#3.9).

Sources: [genesis/options/solvers.py:48-79]()

---

# Page: Rigid Body Dynamics

# Rigid Body Dynamics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/solvers/kinematic_solver.py
- genesis/engine/solvers/rigid/abd/accessor.py
- genesis/engine/solvers/rigid/abd/diff.py
- genesis/engine/solvers/rigid/abd/forward_dynamics.py
- genesis/engine/solvers/rigid/abd/forward_kinematics.py
- genesis/engine/solvers/rigid/abd/misc.py
- genesis/engine/solvers/rigid/constraint/island.py
- genesis/engine/solvers/rigid/constraint/solver.py
- genesis/engine/solvers/rigid/constraint/solver_breakdown.py
- genesis/engine/solvers/rigid/rigid_solver.py
- genesis/utils/array_class.py
- tests/rigid/test_islands.py

</details>



## Purpose and Scope

This page documents the **RigidSolver** and **KinematicSolver** components of Genesis, which handle simulation of rigid body systems including articulated robots, free-floating objects, and fixed obstacles [genesis/engine/solvers/rigid/rigid_solver.py:15-20](), [genesis/engine/solvers/kinematic_solver.py:154-162](). The `RigidSolver` extends `KinematicSolver` with physics capabilities such as collision detection, constraint solving, and forward/inverse dynamics [genesis/engine/solvers/kinematic_solver.py:154-162]().

For collision detection between rigid bodies, see [Collision Detection and BVH](#3.2). For constraint resolution, see [Constraint Solving and Contact Resolution](#3.3). For coupling with deformable solvers, see [Solver Coupling](#3.4).

Sources: `genesis/engine/solvers/rigid/rigid_solver.py:1-200](), `genesis/engine/solvers/kinematic_solver.py:154-168`()

---

## System Architecture & Multi-Solver Bridge

The rigid body simulation framework relies on a hierarchy of classes bridging high-level Python entities down to low-level Quadrants parallel execution kernels.

```mermaid
graph TB
    subgraph "Natural Language Space: Simulation Orchestration"
        Scene["Scene Orchestrator"]
        Simulator["Simulator Engine"]
    end

    subgraph "Code Entity Space: Solver Classes"
        SolverBase["Solver<br/>(genesis/engine/solvers/base_solver.py)"]
        KinematicSolver["KinematicSolver<br/>(genesis/engine/solvers/kinematic_solver.py)"]
        RigidSolver["RigidSolver<br/>(genesis/engine/solvers/rigid/rigid_solver.py)"]
        ConstraintSolver["ConstraintSolver<br/>(genesis/engine/solvers/rigid/constraint/solver.py)"]
        Collider["Collider<br/>(genesis/engine/solvers/rigid/collider/collider.py)"]
    end

    Scene --> Simulator
    Simulator --> RigidSolver
    SolverBase --> KinematicSolver
    KinematicSolver --> RigidSolver
    RigidSolver --> ConstraintSolver
    RigidSolver --> Collider
```

**Diagram: Bridging Simulation Orchestration to Solver Code Entities**

The `KinematicSolver` provides the foundation for articulated kinematic entities (forward kinematics, rendering, and state get/set operations) [genesis/engine/solvers/kinematic_solver.py:154-162](). The `RigidSolver` inherits from `KinematicSolver` and embeds a `ConstraintSolver` and `Collider` to perform full rigid body dynamics simulation [genesis/engine/solvers/rigid/rigid_solver.py:43-44](), [genesis/engine/solvers/kinematic_solver.py:154-162]().

Sources: `genesis/engine/solvers/rigid/rigid_solver.py:43-48](), `genesis/engine/solvers/kinematic_solver.py:154-162`()

---

## Configuration and State Representation

### Data Classification with `DataKind`

The rigid solver organizes its internal arrays and states using the `DataKind` enumeration, which categorizes arrays for checkpointing, serialization, and gradient backpropagation [genesis/utils/array_class.py:141-162]().

```mermaid
graph LR
    subgraph "DataKind Classification"
        CONSTANT["CONSTANT<br/>Computed once at build"]
        INFO["INFO<br/>Model parameters / setters"]
        STATE["STATE<br/>Configuration, velocities, forces"]
        DERIVED["DERIVED<br/>Recomputed via FK/FD"]
        SCRATCH["SCRATCH<br/>Step working memory"]
    end
```

**Diagram: DataKind Enumeration Layout**

The checkpoint mechanism captures `DataKind.INFO`, `DataKind.STATE`, and `DataKind.DERIVED` [genesis/utils/array_class.py:165-167]().

Sources: `genesis/utils/array_class.py:141-167`()

---

## Forward Kinematics, Velocity, and Acceleration

Forward kinematics computes link poses and transformation matrices from joint configurations (`qpos`) [genesis/engine/solvers/rigid/abd/forward_kinematics.py:77-91](). Spatial velocity propagation updates linear and angular velocities across kinematic chains [genesis/engine/solvers/rigid/abd/forward_kinematics.py:161-168](). 

Kernels such as `kernel_forward_kinematics` and `kernel_forward_velocity` execute these updates in parallel across environments (`envs_idx`) [genesis/engine/solvers/rigid/abd/forward_kinematics.py:130-168]().

Sources: `genesis/engine/solvers/rigid/abd/forward_kinematics.py:77-168](), `genesis/engine/solvers/rigid/rigid_solver.py:105-112`()

---

## Dynamics, Mass Matrix Factorization, and Integration

### Equations of Motion and Forward Dynamics

The rigid body dynamics solver computes joint accelerations and forces by solving the equations of motion [genesis/engine/solvers/rigid/abd/forward_dynamics.py:101-127]():

```
M(q) q̈ + C(q, q̇) q̇ + g(q) = τ_control + τ_constraint + τ_external
```

The core forward dynamics workflow is orchestrated by `func_forward_dynamics` [genesis/engine/solvers/rigid/abd/forward_dynamics.py:101-127]():
1. `kernel_compute_mass_matrix`: Evaluates the mass matrix $M(q)$ [genesis/engine/solvers/rigid/abd/forward_dynamics.py:84-97]().
2. `func_factor_mass`: Computes the factorization of the mass matrix [genesis/engine/solvers/rigid/abd/forward_dynamics.py:122]().
3. `func_torque_and_passive_force`: Accumulates Coriolis, centrifugal, and gravity forces [genesis/engine/solvers/rigid/abd/forward_dynamics.py:110]().
4. `func_compute_qacc`: Solves for accelerations `qacc` [genesis/engine/solvers/rigid/abd/forward_dynamics.py:126]().

Sources: `genesis/engine/solvers/rigid/abd/forward_dynamics.py:84-138`()

---

## Constraint Solving, Islands, and Hibernation

### Constraint Solver Architecture

The `ConstraintSolver` manages joint limits, contact constraints, friction losses, and equality constraints [genesis/engine/solvers/rigid/constraint/solver.py:118-156](). It computes constraint Jacobians and resolves active forces [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:77-101]().

To handle sparse interactions efficiently, the solver builds **islands** (connected components of interacting links and constraints) via partition logic functions [genesis/engine/solvers/rigid/constraint/island.py:12-42](). 

### Hibernation

When systems or individual islands come to rest, **hibernation** disables unnecessary kinematic and dynamic updates for inactive entities [genesis/engine/solvers/rigid/abd/misc.py:153-156](). Kernels such as `kernel_reset_hibernation` and `func_hibernate_island_if_settled` manage the sleep states of links and DOFs [genesis/engine/solvers/rigid/rigid_solver.py:124](), [genesis/engine/solvers/rigid/constraint/solver.py:17]().

Sources: `genesis/engine/solvers/rigid/constraint/solver.py:118-156](), `genesis/engine/solvers/rigid/constraint/solver_breakdown.py:77-101](), `genesis/engine/solvers/rigid/abd/forward_dynamics.py:42-60](), `genesis/engine/solvers/rigid/abd/misc.py:123-156`()

---

## Heterogeneous Simulation Support and Testing

Genesis supports heterogeneous morph variants sharing base link structures across parallel environments, managed via variant mapping helpers like `_balanced_variant_mapping` [genesis/engine/solvers/kinematic_solver.py:72-81]() and `_select_links_offset` [genesis/engine/solvers/kinematic_solver.py:83-94](). Partitioning behavior and island logic are explicitly verified through test suites such as `tests/rigid/test_islands.py` [tests/rigid/test_islands.py:67-168]().

Sources: `genesis/engine/solvers/kinematic_solver.py:72-94](), `tests/rigid/test_islands.py:67-168`()

---

# Page: Collision Detection and BVH

# Collision Detection and BVH

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/solvers/rigid/collider/box_contact.py
- genesis/engine/solvers/rigid/collider/collider.py
- genesis/engine/solvers/rigid/collider/constants.py
- genesis/engine/solvers/rigid/collider/contact.py
- genesis/engine/solvers/rigid/collider/diff_gjk.py
- genesis/engine/solvers/rigid/collider/epa.py
- genesis/engine/solvers/rigid/collider/gjk.py
- genesis/engine/solvers/rigid/collider/gjk_support.py
- genesis/engine/solvers/rigid/collider/mpr.py
- genesis/engine/solvers/rigid/collider/narrowphase.py
- genesis/engine/solvers/rigid/collider/support_field.py
- tests/rigid/test_collision.py
- tests/rigid/test_collision_nonconvex.py
- tests/rigid/test_dynamics.py
- tests/rigid/test_friction.py
- tests/rigid/test_narrowphase.py

</details>



## Purpose and Scope

This document explains Genesis's collision detection system, which identifies geometric intersections between rigid bodies and soft materials. The system uses a two-phase pipeline: broad-phase culling via Sweep-and-Prune or BVH (Bounding Volume Hierarchy), followed by narrow-phase algorithms (MPR, GJK-EPA, SDF-based, Box-Box) that compute precise contact information. The LBVH (Linear BVH) structure provides efficient spatial acceleration for multi-solver coupling scenarios.

Related pages: Rigid Body Dynamics, Constraint Solving and Contact Resolution, Solver Coupling.

Sources: `[genesis/engine/solvers/rigid/collider/collider.py:1-140]()`, `[genesis/engine/bvh.py:1-200]()`, `[genesis/engine/couplers/sap_coupler.py:1-40]()`

---

## System Architecture

The collision detection system is implemented in the `Collider` class (`[genesis/engine/solvers/rigid/collider/collider.py:67-162]()`) and consists of two main phases: broad-phase collision culling and narrow-phase contact detection. The `Collider` coordinates four core sub-components:
- `SDF`: Signed distance field generator for non-convex geometries (`[genesis/engine/solvers/rigid/collider/collider.py:84]()`).
- `MPR`: Minkowski Portal Refinement algorithm for convex-convex and terrain collision (`[genesis/engine/solvers/rigid/collider/collider.py:85]()`, `[genesis/engine/solvers/rigid/collider/mpr.py:11-45]()`).
- `GJK`: Gilbert-Johnson-Keerthi distance/intersection algorithm coupled with EPA (`[genesis/engine/solvers/rigid/collider/collider.py:86]()`, `[genesis/engine/solvers/rigid/collider/gjk.py:24-123]()`).
- `SupportField`: Directional support pre-computation table for fast vertex retrieval (`[genesis/engine/solvers/rigid/collider/collider.py:87]()`, `[genesis/engine/solvers/rigid/collider/support_field.py:17-44]()`).

### Collider System Overview

Diagram: Collider Class Hierarchy and Pipeline
```mermaid
graph TB
    subgraph "RigidSolver Integration"
        RigidSolver["RigidSolver"]
        Collider["Collider"]
        ColliderState["collider_state"]
    end
    
    subgraph "Broad Phase"
        UpdateAABB["kernel_update_geom_aabbs"]
        BroadPhase["func_broad_phase"]
        PairIdx["collision_pair_idx"]
        CollPairState["collider_state.active_buffer"]
    end
    
    subgraph "Narrow Phase Dispatch"
        ConvexConvex["func_narrow_phase_convex_specializations"]
        ConvexConvexGJKMPR["func_narrow_phase_diff_convex_vs_convex"]
        AnyTerrain["func_narrow_phase_any_vs_terrain"]
        NonconvexNonterrain["func_narrow_phase_nonconvex_vs_nonterrain"]
    end
    
    subgraph "Algorithm Modules"
        GJK["GJK"]
        MPR["MPR"]
        EPA["EPA"]
        SDF["SDF"]
        SupportField["SupportField"]
        BoxContact["BoxContact"]
        CapsuleContact["CapsuleContact"]
    end
    
    subgraph "Output"
        ContactData["contact_data"]
        GetContacts["get_contacts"]
    end
    
    RigidSolver --> Collider
    Collider --> ColliderState
    Collider --> UpdateAABB
    UpdateAABB --> BroadPhase
    PairIdx --> BroadPhase
    BroadPhase --> CollPairState
    
    CollPairState --> ConvexConvex
    CollPairState --> ConvexConvexGJKMPR
    CollPairState --> AnyTerrain
    CollPairState --> NonconvexNonterrain
    
    ConvexConvexGJKMPR --> GJK
    ConvexConvexGJKMPR --> MPR
    ConvexConvexGJKMPR --> EPA
    ConvexConvexGJKMPR --> SupportField
    
    ConvexConvex --> BoxContact
    ConvexConvex --> CapsuleContact
    
    AnyTerrain --> MPR
    AnyTerrain --> SupportField
    
    NonconvexNonterrain --> SDF
    
    GJK --> ContactData
    MPR --> ContactData
    EPA --> ContactData
    SDF --> ContactData
    BoxContact --> ContactData
    CapsuleContact --> ContactData
    
    ContactData --> GetContacts
```

Sources: `[genesis/engine/solvers/rigid/collider/collider.py:45-135]()`, `[genesis/engine/solvers/rigid/collider/gjk.py:1-40]()`, `[genesis/engine/solvers/rigid/collider/narrowphase.py:1-40]()`

### Collision Algorithm Selection

The system dynamically selects collision detection algorithms based on geometry types and configuration options (`[genesis/engine/solvers/rigid/collider/collider.py:83-99]()`). The choice is encoded via `CCD_ALGORITHM_CODE` (`[genesis/engine/solvers/rigid/collider/constants.py:8-20]()`).

Diagram: Algorithm Selection Logic
```mermaid
graph TB
    subgraph "Algorithm Selection Logic"
        Init["Collider.__init__"]
        Options["options.use_gjk_collision"]
        
        SelectAlgo{"Algorithm Selection"}
        
        GJK_CODE["CCD_ALGORITHM_CODE.GJK"]
        MJ_GJK_CODE["CCD_ALGORITHM_CODE.MJ_GJK"]
        MPR_CODE["CCD_ALGORITHM_CODE.MPR"]
        MJ_MPR_CODE["CCD_ALGORITHM_CODE.MJ_MPR"]
        
        GJKActive["GJK.is_active"]
        MPRActive["MPR.is_active"]
        SDFActive["SDF.is_active"]
        SupportActive["SupportField.is_active"]
    end
    
    Init --> Options
    Options --> SelectAlgo
    
    SelectAlgo -->|"use_gjk=True"| GJK_CODE
    SelectAlgo -->|"use_gjk=False"| MPR_CODE
    
    GJK_CODE --> GJKActive
    MPR_CODE --> MPRActive
    
    GJKActive --> SupportActive
    MPRActive --> SupportActive
    MPRActive --> SDFActive
```

Sources: `[genesis/engine/solvers/rigid/collider/collider.py:83-99]()`, `[genesis/engine/solvers/rigid/collider/constants.py:8-20]()`

---

## Collision Detection Pipeline

The collision detection process follows a structured pipeline that efficiently narrows down potential collision pairs before computing detailed contact points and normals (`[genesis/engine/solvers/rigid/collider/collider.py:368-461]()`, `[genesis/engine/solvers/rigid/collider/narrowphase.py:1-40]()`).

Diagram: Pipeline Execution Flow
```mermaid
sequenceDiagram
    participant RS as RigidSolver
    participant Col as Collider
    participant BP as Broad Phase
    participant NP as Narrow Phase
    participant Alg as Algorithms
    
    RS->>Col: detection()
    Col->>Col: kernel_update_geom_aabbs()
    Col->>BP: func_broad_phase()
    BP-->>Col: collision_pair_idx
    
    alt has_non_box_plane_convex_convex
        Col->>NP: func_narrow_phase_diff_convex_vs_convex()
        NP->>Alg: GJK/MPR + EPA
        Alg-->>NP: contact points
    end
    
    alt has_convex_specializations
        Col->>NP: func_narrow_phase_convex_specializations()
        NP->>Alg: BoxContact/CapsuleContact
        Alg-->>NP: contact points
    end
    
    alt has_terrain
        Col->>NP: func_narrow_phase_any_vs_terrain()
        NP->>Alg: MPR + SupportField
        Alg-->>NP: contact points
    end
    
    Col-->>RS: contact_data populated
```

Sources: `[genesis/engine/solvers/rigid/collider/collider.py:368-461]()`, `[genesis/engine/solvers/rigid/collider/narrowphase.py:1-40]()`

---

## Collision Filtering and Masking

Before narrow-phase collision detection, Genesis applies multiple filtering stages to eliminate invalid or unwanted collision pairs during `_compute_collision_pair_idx()` (`[genesis/engine/solvers/rigid/collider/collider.py:170-264]()`).

### Collision Filtering Criteria

| Filter Criterion | Check/Condition | Purpose | Code Location |
|---|---|---|---|
| **Same Link** | `link_a_idx == link_b_idx` | Geometries on same link never collide | `[genesis/engine/solvers/rigid/collider/collider.py:180-185]()` |
| **Self-Collision** | `entity_a == entity_b` | Disabled by default within entity | `[genesis/engine/solvers/rigid/collider/collider.py:185-190]()` |
| **Adjacent Links** | `link_b_idx == parent(link_a_idx)` | Avoid parent-child collisions | `[genesis/engine/solvers/rigid/collider/collider.py:190-195]()` |
| **Weld Constraints** | Welded pairs (equality constraint type WELD active) | Welded links cannot collide | `[genesis/engine/solvers/rigid/collider/collider.py:200-210]()` |
| **Fixed-Fixed** | Both links marked fixed | Two static objects do not collide | `[genesis/engine/solvers/rigid/collider/collider.py:215-220]()` |

Sources: `[genesis/engine/solvers/rigid/collider/collider.py:170-264]()`

---

## Broad Phase: Sweep and Prune & LBVH

The broad phase quickly eliminates geometry pairs that cannot possibly collide based on their axis-aligned bounding boxes (AABB). Genesis uses a sweep-and-prune algorithm implemented via Quadrants kernels (`[genesis/engine/solvers/rigid/collider/broadphase.py:75-150]()`), alongside an LBVH (`LBVH` in `[genesis/engine/bvh.py:73-200]()`) for multi-solver coupling scenarios.

Diagram: AABB Update and Broad Phase Workflow
```mermaid
graph LR
    subgraph "AABB Management"
        GeomState["geoms_state"]
        UpdateKernel["kernel_update_geom_aabbs"]
        CurrentAABB["geoms_state.AABB"]
    end
    
    subgraph "Broad Phase"
        CollPairIdx["collision_pair_idx"]
        BroadKernel["func_broad_phase"]
        CollState["collider_state"]
    end
    
    GeomState --> UpdateKernel
    UpdateKernel --> CurrentAABB
    CurrentAABB --> BroadKernel
    CollPairIdx --> BroadKernel
    BroadKernel --> CollState
```

Sources: `[genesis/engine/solvers/rigid/collider/broadphase.py:75-150]()`, `[genesis/engine/bvh.py:73-200]()`

---

## Narrow Phase Algorithms

After broad-phase culling, narrow-phase collision algorithms perform detailed intersection checks and contact point computation.

### GJK and EPA

GJK estimates the distance between convex shapes via iterative simplex expansion on the Minkowski difference (`[genesis/engine/solvers/rigid/collider/gjk.py:24-104]()`), and EPA refines the penetration depth when intersection is detected (`[genesis/engine/solvers/rigid/collider/epa.py:1-40]()`).

Diagram: GJK Algorithm Flow
```mermaid
graph TB
    subgraph "GJK Algorithm Flow"
        Init["Initialize simplex"]
        Support["Compute support point"]
        AddPoint["Add point to simplex"]
        CheckOrigin{"Simplex contains origin?"}
        UpdateSimplex["Update simplex"]
        UpdateDir["Update search direction"]
        CheckProgress{"Making progress?"}
        
        Collision["Return: COLLISION"]
        NoCollision["Return: SEPARATED"]
    end
    
    Init --> Support
    Support --> AddPoint
    AddPoint --> CheckOrigin
    CheckOrigin -->|Yes| Collision
    CheckOrigin -->|No| UpdateSimplex
    UpdateSimplex --> UpdateDir
    UpdateDir --> CheckProgress
    CheckProgress -->|Yes| Support
    CheckProgress -->|No| NoCollision
```

Sources: `[genesis/engine/solvers/rigid/collider/gjk.py:1-80]()`

### MPR

MPR directly computes penetration depth by refining a portal triangle on the Minkowski difference boundary (`[genesis/engine/solvers/rigid/collider/mpr.py:46-135]()`), providing high robustness for deep penetrations and terrain collisions.

Sources: `[genesis/engine/solvers/rigid/collider/mpr.py:1-120]()`

### SDF and Smooth Primitive Refinement

For non-convex meshes, SDF-based narrow-phase collision uses precomputed distance grids to provide signed distances and gradients (`[genesis/engine/solvers/rigid/collider/narrowphase.py:34-68]()`, `[genesis/utils/sdf.py:1-100]()`). Additionally, `func_apply_smooth_refinement` and `func_refine_smooth_contact_pos` analytically reconstruct contact positions for smooth primitives (spheres, capsules, cylinders, ellipsoids) to remove position-dependent bias and spurious torques (`[genesis/engine/solvers/rigid/collider/contact.py:20-116]()`).

Sources: `[genesis/engine/solvers/rigid/collider/narrowphase.py:34-145]()`, `[genesis/engine/solvers/rigid/collider/contact.py:20-132]()`

---

## Support Function System and Support Field

The support function computes the furthest point on a shape along a given direction (`[genesis/engine/solvers/rigid/collider/gjk_support.py:1-50]()`). To accelerate convex support queries on arbitrary meshes, `SupportField` precomputes spherical chart grids indexing supporting vertices per direction bin (`[genesis/engine/solvers/rigid/collider/support_field.py:17-44]()`, `_kernel_init_support` at `[genesis/engine/solvers/rigid/collider/support_field.py:116-144]()`).

Diagram: Support Function Dispatch
```mermaid
graph TB
    subgraph "Support Function Dispatch"
        Query["Support query"]
        GeomType{"Geometry Type"}
        
        BoxSupport["_func_support_box"]
        SphereSupport["_func_support_sphere"]
        MeshSupport["_func_support_mesh"]
        
        Transform["Apply transform"]
        Result["Support point in world space"]
    end
    
    Query --> GeomType
    GeomType -->|"BOX"| BoxSupport
    GeomType -->|"SPHERE"| SphereSupport
    GeomType -->|"MESH"| MeshSupport
    
    BoxSupport --> Transform
    SphereSupport --> Transform
    MeshSupport --> Transform
    Transform --> Result
```

Sources: `[genesis/engine/solvers/rigid/collider/support_field.py:10-108]()`, `[genesis/engine/solvers/rigid/collider/gjk_support.py:1-60]()`

---

## Configuration Options

The collision system is controlled via parameters passed through the solver options:

| Option | Type | Default | Description |
|---|---|---|---|
| `enable_collision` | bool | True | Enable/disable collision globally |
| `enable_multi_contact` | bool | True | Generate multiple contacts per pair |
| `use_gjk_collision` | bool | True | Use GJK vs MPR for convex collision |

Sources: `[genesis/engine/solvers/rigid/rigid_solver.py:90-110]()`, `[genesis/engine/solvers/rigid/collider/collider.py:53-86]()`

---

## Summary

Genesis employs a robust collision detection framework combining broad-phase spatial culling (via sweep-and-prune and LBVH) with multiple narrow-phase algorithms (GJK-EPA, MPR, SDF, smooth analytic refinement). The system supports flexible geometry types and multi-physics coupling scenarios with efficient GPU acceleration and differentiability support.

Sources: All cited files above in the document.

---

# Page: Constraint Solving and Contact Resolution

# Constraint Solving and Content Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/nyx_plugin_commit
- genesis/engine/solvers/rigid/constraint/linesearch.py
- genesis/engine/solvers/rigid/constraint/noslip.py
- genesis/engine/solvers/rigid/constraint/solver.py
- genesis/engine/solvers/rigid/constraint/solver_breakdown.py
- genesis/engine/solvers/rigid/rigid_solver.py
- genesis/utils/array_class.py
- genesis/utils/simt.py
- tests/rigid/test_constraints.py
- tests/sensors/test_api.py

</details>



This page details the constraint solver architecture, equality and inequality constraints, joint limits, friction cones, no-slip refinement, line search algorithms, and iterative solver engines (Conjugate Gradient and Newton methods) within Genesis's rigid body solver.

---

## Purpose and Scope

The constraint solver subsystem is responsible for enforcing bilateral (equality) and unilateral (inequality) constraints arising from articulated joints, contact interactions, joint limits, and friction losses. It computes Lagrange multiplier forces (`efc_force`) and joint accelerations (`qacc`) that satisfy physical constraints while adhering to complementarity and friction limits.

Sources: [genesis/engine/solvers/rigid/constraint/solver.py:95-154](), [genesis/engine/solvers/rigid/rigid_solver.py:43-52]()

---

## Solver Architecture and Code Mapping

The constraint solver coordinates its work across several modules, translating high-level physics specifications into Quadrants GPU/CPU kernels. 

### Diagram: Natural Language Space to Code Entity Space (Architecture)

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space"]
        A[""Constraint Solver Core""] --> B[""Equality & Inequality Constraints""]
        B --> C[""Line Search & Newton/CG Solvers""]
        C --> D[""Friction & No-Slip Refinement""]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        E["`genesis/engine/solvers/rigid/constraint/solver.py:ConstraintSolver`"] --> F["`genesis/engine/solvers/rigid/constraint/solver_breakdown.py:_func_update_constraint_forces`"]
        F --> G["`genesis/engine/solvers/rigid/constraint/linesearch.py`"]
        G --> H["`genesis/engine/solvers/rigid/constraint/noslip.py:func_solve_mass_block`"]
    end

    NaturalLanguageSpace ==> CodeEntitySpace

    style NaturalLanguageSpace fill:#f9f9f9,stroke:#333,stroke-width:2px
    style CodeEntitySpace fill:#f9f9f9,stroke:#333,stroke-width:2px
```

Sources: [genesis/engine/solvers/rigid/constraint/solver.py:95-154](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:64-100](), [genesis/engine/solvers/rigid/constraint/noslip.py:8-37]()

---

## Constraint State Data Structures

State management is centralized in `ConstraintState` (constructed via `genesis/utils/array_class.py`), which allocates GPU/CPU arrays for Jacobians (`jac`), reference accelerations (`aref`), regularization diagonals (`efc_D`, `diag`), and constraint forces (`efc_force`).

| Field | Shape | Description |
|:------|:------|:------------|
| `jac` | `(len_constraints, n_dofs, B)` | Constraint Jacobian matrix mapping velocity DOFs to constraint violations |
| `aref` | `(len_constraints, B)` | Reference acceleration per constraint (Baumgarte stabilization) |
| `efc_D` | `(len_constraints, B)` | Diagonal impedance/damping regularization terms |
| `diag` | `(len_constraints, B)` | Diagonal entries of the projected mass matrix in constraint space |
| `efc_force` | `(len_constraints, B)` | Lagrange multiplier forces for each constraint |
| `qacc` | `(n_dofs, B)` | Joint accelerations computed by the solver |
| `active` | `(len_constraints, B)` | Boolean mask indicating active inequality constraints |
| `n_constraints` | `(B,)` | Total active constraints per batch environment |

Sources: [genesis/engine/solvers/rigid/constraint/solver.py:128-154]()

---

## Equality and Inequality Constraints

Genesis categorizes constraints into bilateral equalities and unilateral inequalities.

### Equality Constraints (Bilateral)
Enforced exactly via linear equations on joint accelerations:
$$J_{eq} \cdot \mathbf{qacc} = \mathbf{aref}$$
Supported equality types include connection constraints, weld constraints, and joint mimic/equality constraints (`EQUALLY_TYPE`).

Sources: [genesis/constants.py:47-51](), [tests/rigid/test_mujoco_parity.py:20-77]()

### Inequality Constraints (Unilateral)
Applied conditionally based on complementarity conditions:
$$J_{ineq} \cdot \mathbf{qacc} \ge \mathbf{aref} \quad \text{if active}$$
These include contact normal constraints, joint limits, friction loss, and contact friction bounds.

Sources: [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:47-60]()

---

## Friction Cones and Contact Resolution

Friction can be modeled using either pyramidal or elliptic friction cones (`friction_cone`), trading numerical robustness for physical accuracy.

```mermaid
graph TB
    subgraph FrictionModels["Friction Cone Models"]
        Pyramidal["`gs.friction_cone.pyramidal`<br/>Approximated via pyramids; robust and fast"]
        Elliptic["`gs.friction_cone.elliptic`<br/>Exact Euclidean limit sqrt(f_t1^2 + f_t2^2) <= mu * f_n"]
    end

    subgraph ContactResolution["Contact Resolution Modes"]
        Convex["`gs.contact_resolution.convex`<br/>Smooth convex cost program"]
        Signorini["`gs.contact_resolution.signorini`<br/>Coulomb complementarity problem (Duburcq 2022)"]
    end

    Pyramidal --> Convex
    Elliptic --> Signorini

    style FrictionModels fill:#f9f9f9,stroke:#333,stroke-width:1px
    style ContactResolution fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [genesis/constants.py:73-118](), [tests/rigid/test_mujoco_parity.py:88-102]()

---

## Solver Algorithms: CG and Newton

Genesis provides two primary solvers selected via `gs.constraint_solver.CG` or `gs.constraint_solver.Newton`.

### Diagram: Solver Execution Flow
```mermaid
graph TB
    subgraph SolverExecution["Solver Execution Pipeline"]
        Start["`ConstraintSolver.__init__`"] --> UpdateForces["`_func_update_constraint_forces`"]
        UpdateForces --> QfrcUpdate["`_func_update_qfrc_constraint_per_dof`"]
        QfrcUpdate --> LineSearch["`linesearch` module execution"]
        LineSearch --> CheckConv["Convergence Check"]
        CheckConv -->|Not Converged| UpdateForces
        CheckConv -->|Converged| End["Finalize `qacc` and `efc_force`"]
    end

    style SolverExecution fill:#f9f9f9,stroke:#333,stroke-width:1px
```

Sources: [genesis/engine/solvers/rigid/constraint/solver.py:95-103](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:64-133]()

---

## Line Search and No-Slip Refinement

### Line Search
Managed via `genesis/engine/solvers/rigid/constraint/linesearch.py`, the line search performs bracketing and multi-candidate Newton step evaluations per island to guarantee objective decrease along the search direction.

Sources: [genesis/engine/solvers/rigid/constraint/linesearch.py:1-20]()

### No-Slip Friction Refinement
Implemented in `genesis/engine/solvers/rigid/constraint/noslip.py`, the no-slip solver utilizes block-diagonal LDL factorization (`func_solve_mass_block`) and graph coloring of constraint rows (`func_color_rows_batch`) to eliminate tangential sliding creep at resting contacts.

Sources: [genesis/engine/solvers/rigid/constraint/noslip.py:8-151]()

---

## Summary and Key Code Entities

| Concept / Subsystem | Primary Code Entities / Functions | File Location |
|:---|:---|:---|
| Constraint Solver Orchestration | `ConstraintSolver` | `genesis/engine/solvers/rigid/constraint/solver.py:95` |
| Constraint Force Updates | `_func_update_constraint_forces` | `genesis/engine/solvers/rigid/constraint/solver_breakdown.py:64` |
| DOF Force Reduction | `_func_update_qfrc_constraint_per_dof` | `genesis/engine/solvers/rigid/constraint/solver_breakdown.py:102` |
| Line Search Helpers | `func_list_range_start`, `func_row_p0_terms` | `genesis/engine/solvers/rigid/constraint/linesearch.py:35` |
| No-Slip Mass Block Solver | `func_solve_mass_block` | `genesis/engine/solvers/rigid/constraint/noslip.py:8` |
| Friction & Resolution Enums | `friction_cone`, `contact_resolution` | `genesis/constants.py:73-118` |

Sources: [genesis/engine/solvers/rigid/constraint/solver.py:95-103](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:64-133](), [genesis/engine/solvers/rigid/constraint/linesearch.py:35-120](), [genesis/engine/solvers/rigid/constraint/noslip.py:8-37](), [genesis/constants.py:73-118]()

---

# Page: Solver Coupling

# Solver Coupling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/bvh.py
- genesis/engine/couplers/ipc_coupler/coupler.py
- genesis/engine/couplers/ipc_coupler/data.py
- genesis/engine/couplers/ipc_coupler/utils.py
- genesis/engine/couplers/legacy_coupler.py
- genesis/engine/couplers/sap_coupler.py
- genesis/engine/materials/rigid.py

</details>



## Purpose and Scope

This page explains how Genesis coordinates interactions between different physics solvers through coupling mechanisms. Solver coupling enables multi-physics simulations where rigid bodies, deformable solids, fluids, and cloth interact realistically. Genesis provides three main coupling strategies: `LegacyCoupler`, `SAPCoupler`, and `IPCCoupler`, each offering different trade-offs in accuracy, stability, and performance.

For details on the individual physics solvers involved in coupling, see [Rigid Body Dynamics](#3.1), [Finite Element Method](#3.5), [Material Point Method](#3.6), and [Particle-Based Solvers](#3.7). For the overall multi-solver system, see [Multi-Solver Architecture](#2.4).

Sources: [genesis/engine/simulator.py:136-145](), [genesis/options/solvers.py:79-364]()

---

## Coupling Architecture Overview

### System Design

The core coupling in Genesis is managed by a `Coupler` component that bridges the `Simulator` and the various `Solver` instances. This `Coupler` is instantiated based on provided `CouplerOptions` and orchestrates inter-solver data exchange and constraint resolution within each simulation substep.

#### Coupler Integration in the Simulation Loop

```mermaid
graph TB
    Simulator["Simulator"]
    Coupler["Coupler"]
    subgraph "ActiveSolvers"
      RigidSolver["RigidSolver"]
      FEMSolver["FEMSolver"]
      MPMSolver["MPMSolver"]
      SPHSolver["SPHSolver"]
      PBDSolver["PBDSolver"]
      SFSolver["SFSolver"]
      ToolSolver["ToolSolver"]
    end

    Simulator -->|"step()"| StepLoop["StepLoop"]
    StepLoop -->|"1"| Preprocess["coupler.preprocess(f)"]
    Preprocess -->|"2"| PreCoupling["solver.substep_pre_coupling(f)"]
    PreCoupling -->|"3"| Couple["coupler.couple(f)"]
    Couple -->|"4"| PostCoupling["solver.substep_post_coupling(f)"]

    Couple -.->|"reads/writes"| RigidSolver
    Couple -.->|"reads/writes"| FEMSolver
    Couple -.->|"reads/writes"| MPMSolver
    Couple -.->|"reads/writes"| SPHSolver
    Couple -.->|"reads/writes"| PBDSolver
```

Sources: [genesis/engine/simulator.py:310-338]()

The `Simulator` manages the algorithmic flow during each substep and involves these key phases:

| Phase            | Method                   | Description                                   |
|------------------|--------------------------|-----------------------------------------------|
| 1. Preprocess    | `coupler.preprocess(f)`  | Prepare coupling data, collision state, etc.  |
| 2. Pre-coupling  | `solver.substep_pre_coupling(f)` | Each solver computes unconstrained updates   |
| 3. Coupling      | `coupler.couple(f)`      | Resolve constraints and inter-solver contact  |
| 4. Post-coupling | `solver.substep_post_coupling(f)`| Each solver applies coupling forces           |

Sources: [genesis/engine/simulator.py:310-338]()

### Coupler Instantiation

Coupler implementation is selected during `Simulator` construction from the `CouplerOptions` provided by the scene:

```mermaid
graph TB
    Scene["Scene.__init__"]
    Scene -->|"coupler_options"| Sim["Simulator.__init__"]

    Sim -->|"Type Check"| TypeCheck{CouplerOptionsType}

    TypeCheck -->|"SAPCouplerOptions"| SAP["SAPCoupler"]
    TypeCheck -->|"LegacyCouplerOptions"| Legacy["LegacyCoupler"]
    TypeCheck -->|"IPCCouplerOptions"| IPC["IPCCoupler"]
    TypeCheck -->|"Other"| Error["raise_exception"]

    SAP --> CouplerRef["sim._coupler"]
    Legacy --> CouplerRef
    IPC --> CouplerRef
```

Sources: [genesis/engine/simulator.py:136-145](), [genesis/engine/scene.py:89-112]()

Sources: [genesis/engine/simulator.py:136-145](), [genesis/engine/scene.py:89-112]()

---

## Coupling Mechanisms

### LegacyCoupler

The `LegacyCoupler` implements straightforward force-based solver coupling by selectively enabling or disabling pairwise interactions between active solvers [genesis/engine/couplers/legacy_coupler.py:22-52]().

#### Configuration Options Summary

| Option         | Default | Description                         |
| -------------- | ------- | --------------------------------- |
| `rigid_mpm`    | True    | Enables rigid-MPM force coupling  |
| `rigid_sph`    | True    | Enables rigid-SPH force coupling  |
| `rigid_pbd`    | True    | Enables rigid-PBD force coupling  |
| `rigid_fem`    | True    | Enables rigid-FEM force coupling  |
| `mpm_sph`      | True    | Enables MPM-SPH force coupling    |
| `mpm_pbd`      | True    | Enables MPM-PBD force coupling    |
| `fem_mpm`      | True    | Enables FEM-MPM force coupling    |
| `fem_sph`      | True    | Enables FEM-SPH force coupling    |

Sources: [genesis/options/solvers.py:79-111]()

#### Characteristics
- Simple force exchange model
- Low computational overhead
- May allow physical penetrations with stiff contacts
- Best for general multi-physics where approximate coupling suffices

Sources: [genesis/engine/couplers/legacy_coupler.py:22-25]()

---

### SAPCoupler

The `SAPCoupler` integrates the Semi-Analytic Primal (SAP) contact solver from Drake [genesis/engine/couplers/sap_coupler.py:141-152]() for sophisticated contact handling between rigid and deformable bodies utilizing hydroelastic contact models.

#### Key Features

- Hydroelastic contact resolving pressure fields for soft bodies
- Point contact model for rigid-rigid interactions using signed distance fields (SDFs)
- Preconditioned Conjugate Gradient (PCG) solver for linear constraints
- Line search to improve robustness

#### Configuration Parameters Overview

| Parameter                 | Default   | Description                              |
|---------------------------|-----------|----------------------------------------|
| `n_sap_iterations`        | 5         | Number of SAP solver iterations per substep |
| `n_pcg_iterations`        | 100       | Max PCG iterations                      |
| `n_linesearch_iterations` | 10        | Max line search iterations              |
| `sap_convergence_atol`    | 1e-6      | Absolute tolerance for convergence     |
| `sap_convergence_rtol`    | 1e-5      | Relative tolerance                      |
| `sap_taud`                | 0.1       | Dissipation timescale                   |
| `sap_beta`                | 1.0       | Contact normal regularization           |
| `sap_sigma`               | 1e-3      | Friction regularization                 |
| `hydroelastic_stiffness`  | 1e8       | Hydroelastic contact stiffness          |
| `point_contact_stiffness` | 1e8       | Point contact stiffness                 |

Sources: [genesis/options/solvers.py:113-184]()

#### Contact Configuration Options

| Parameter                  | Default  | Options       | Description                         |
|----------------------------|----------|---------------|-----------------------------------|
| `fem_floor_contact_type`   | `"tet"`  | `"tet"`, `"vert"`, `"none"` | Defines FEM-floor contact method     |
| `rigid_floor_contact_type` | `"tet"`  | `"tet"`, `"vert"`, `"none"` | Defines rigid-floor contact          |
| `rigid_rigid_contact_type` | `"tet"`  | `"tet"`, `"vert"`, `"none"` | Defines rigid-rigid contact          |
| `enable_fem_self_tet_contact` | True  | Boolean       | Enable FEM self-tetrahedral contact |
| `enable_rigid_fem_contact` | True     | Boolean       | Enable rigid-FEM contact coupling  |

Sources: [genesis/options/solvers.py:113-184]()

#### Contact Resolution Internal Flow

```mermaid
graph TB
    Start["coupler.couple"]
    Start --> Detect["ContactDetection"]

    Detect --> TypeCheck{ContactType}

    TypeCheck -->|"RigidFEM"| Hydroelastic["HydroelasticContact"]
    TypeCheck -->|"RigidRigid"| Point["PointContact"]
    TypeCheck -->|"FEMFEM"| TetContact["TetrahedralContact"]

    Hydroelastic --> SAPIter["SAPIterations"]
    Point --> SAPIter
    TetContact --> SAPIter

    SAPIter --> PCG["PCGSolve"]
    PCG --> LineSearch["LineSearch"]

    LineSearch --> Converged{Converged}
    Converged -->|"Yes"| ApplyForces["ApplyContactForces"]
    Converged -->|"No"| SAPIter

    ApplyForces --> End["End"]
```

Sources: [genesis/engine/couplers/sap_coupler.py:141-1000](), [genesis/options/solvers.py:113-184]()

---

### IPCCoupler

The `IPCCoupler` leverages the `libuipc` library to provide Incremental Potential Contact coupling suited for articulated rigid bodies, deformables, and cloth [genesis/engine/couplers/ipc_coupler/coupler.py:92-110]().

#### Features

- Supports articulated body dynamics with soft materials and cloth
- Continuous collision detection (CCD)
- Differentiable simulation compatible
- GPU acceleration via `libuipc`

#### Coupling Modes

The `Rigid` material's `coup_type` parameter [genesis/engine/materials/rigid.py:105]() determines how a `RigidEntity` interacts with the `IPCCoupler`.

- **`"external_articulation"`**: For fixed-base articulated robots. Joint positions are coupled at the DOF level using `ExternalArticulationConstraint` [genesis/engine/couplers/ipc_coupler/coupler.py:43]().
- **`"two_way_soft_constraint"`**: For floating-base robots. A `SoftTransformConstraint` [genesis/engine/couplers/ipc_coupler/coupler.py:44]() is used, and forces are exchanged bi-directionally. The `_animate_rigid_link` callback [genesis/engine/couplers/ipc_coupler/coupler.py:70-89]() updates the constraint target.
- **`"ipc_only"`**: For non-articulated objects. IPC fully controls the entity's dynamics (including gravity and collision), and Genesis copies resulting transforms (one-way coupling). Gravity compensation is automatically zeroed [genesis/engine/materials/rigid.py:116-123]().
- **`None`**: Auto-selected based on entity type by `default_coup_type` [genesis/engine/couplers/ipc_coupler/utils.py:31-37]().

Sources: [genesis/engine/materials/rigid.py:62-89](), [genesis/engine/couplers/ipc_coupler/utils.py:31-37](), [genesis/engine/couplers/ipc_coupler/coupler.py:43-44]()

---

## Simulation Flow with Coupling

### Substep Execution Flow

Each simulation step divides into multiple substeps, executing preprocessing, unconstrained solver updates, coupling resolution, and post-coupling force applications [genesis/engine/simulator.py:310-337]().

```mermaid
graph TB
    StepCall["scene.step"]
    StepCall --> ProcessInput["simulator.process_input"]

    ProcessInput --> SubstepLoop["SubstepLoop"]

    SubstepLoop --> Substep["simulator.substep"]

    Substep --> Phase1["Phase1_Preprocess"]
    Phase1 --> Phase2["Phase2_PreCoupling"]
    Phase2 --> Phase3["Phase3_Couple"]
    Phase3 --> Phase4["Phase4_PostCoupling"]

    Phase4 --> CheckCkpt{f_local_0}
    CheckCkpt -->|"Yes"| SaveCkpt["save_ckpt"]
    CheckCkpt -->|"No"| NextSubstep

    SaveCkpt --> NextSubstep["NextSubstep"]
    NextSubstep --> SubstepLoop
    SubstepLoop --> ClearForces["ClearForces"]
    ClearForces --> SensorStep["sensor_manager.step"]
```

Sources: [genesis/engine/simulator.py:262-286](), [genesis/engine/simulator.py:310-337]()

---

## Backward Pass for Differentiable Physics

When `requires_grad=True` in simulation, the backwards pass reverses coupling and solver updates through adjoint states or implicit differentiation [genesis/engine/simulator.py:288-297]().

- `LegacyCoupler`: Direct gradient transmission for force exchange
- `SAPCoupler`: Implicit differentiation through PCG solve
- `IPCCoupler`: Utilizes `libuipc`'s differentiable engine [genesis/engine/couplers/ipc_coupler/utils.py:157]()

Sources: [genesis/engine/simulator.py:288-297](), [genesis/engine/couplers/ipc_coupler/utils.py:157]()

---

## Configuration and Selection Guide

### Choosing a Coupler

| Scenario                  | Recommended Coupler      | Reason                                                  |
|---------------------------|-------------------------|---------------------------------------------------------|
| General multi-physics       | `LegacyCoupler`         | Simple, low-overhead, robust enough for many scenarios   |
| Rigid grasping + deformables| `SAPCoupler`            | High-quality hydroelastic and point contact             |
| Robot manipulation          | `SAPCoupler`            | Stability and accurate contact control                   |
| Cloth on articulated bodies | `IPCCoupler`            | Designed for complex articulated-body cloth interaction |
| Differentiable robotics     | `IPCCoupler`            | Differentiable simulation support                        |

Sources: [genesis/options/solvers.py:79-364]()

---

## Rigid-Only Optimization

For simulations consisting solely of rigid bodies without coupling, Genesis bypasses the full coupling mechanism for performance [genesis/engine/simulator.py:191-197]():

```python
if self._rigid_only and not self._requires_grad:
    for _ in range(self._substeps):
        self.rigid_solver.substep(self.cur_substep_local)
        self._cur_substep_global += 1
else:
    self.process_input(in_backward=in_backward)
    for _ in range(self._substeps):
        self.substep(self.cur_substep_local)
```

The `_rigid_only` flag is enabled when only `RigidSolver` is active and no SAP or IPC coupler is present.

Sources: [genesis/engine/simulator.py:191-197](), [genesis/engine/simulator.py:270-278]()

---

## Mapping of Natural Language Terms to Code Entities

### Genesis Coupling System

```mermaid
graph TD
    Scene["Scene"]
    Simulator["Simulator"]
    Coupler["Coupler"]
    SAPCoupler["SAPCoupler"]
    IPCCoupler["IPCCoupler"]
    LegacyCoupler["LegacyCoupler"]
    RigidSolver["RigidSolver"]
    FEMSolver["FEMSolver"]
    MPMSolver["MPMSolver"]
    SPHSolver["SPHSolver"]
    PBDSolver["PBDSolver"]

    Scene --> Simulator
    Simulator --> Coupler
    Coupler --> SAPCoupler
    Coupler --> IPCCoupler
    Coupler --> LegacyCoupler

    Simulator --> RigidSolver
    Simulator --> FEMSolver
    Simulator --> MPMSolver
    Simulator --> SPHSolver
    Simulator --> PBDSolver
```

Sources:  
- [genesis/engine/simulator.py:130-145]()  
- [genesis/engine/couplers/sap_coupler.py:140-159]()  
- [genesis/engine/couplers/ipc_coupler/coupler.py:93-125]()  
- [genesis/engine/couplers/legacy_coupler.py:30-41]()  

---

### IPCCoupler & libuipc Integration

```mermaid
graph TD
    GenesisRigid["RigidEntity"]
    GenesisFEM["FEMEntity"]
    IPCCoupler["IPCCoupler"]
    IPCEngine["Engine"]
    IPCWorld["World"]
    IPCScene["Scene"]
    ABDConstitution["AffineBodyConstitution"]
    StableNeoHookean["StableNeoHookean"]
    StrainLimitingBaraffWitkinShell["StrainLimitingBaraffWitkinShell"]
    SoftTransformConstraint["SoftTransformConstraint"]
    ExternalArticulationConstraint["ExternalArticulationConstraint"]
    _animate_rigid_link["_animate_rigid_link"]
    COUPLING_TYPE["COUPLING_TYPE"]

    GenesisRigid -->|"coup_type"| COUPLING_TYPE
    COUPLING_TYPE -->|"external_articulation"| ExternalArticulationConstraint
    COUPLING_TYPE -->|"two_way_soft_constraint"| SoftTransformConstraint
    COUPLING_TYPE -->|"two_way_soft_constraint"| _animate_rigid_link

    IPCCoupler --> IPCEngine
    IPCEngine --> IPCWorld
    IPCWorld --> IPCScene

    IPCScene --> ABDConstitution
    IPCScene --> StableNeoHookean
    IPCScene --> StrainLimitingBaraffWitkinShell
    IPCScene --> SoftTransformConstraint
    IPCScene --> ExternalArticulationConstraint

    GenesisRigid -->|"Registers as ABD"| ABDConstitution
    GenesisFEM -->|"Registers as STK"| StableNeoHookean
    GenesisFEM -->|"Registers as NKS"| StrainLimitingBaraffWitkinShell
```

Sources:  
- [genesis/engine/couplers/ipc_coupler/coupler.py:90-152]()  
- [genesis/engine/couplers/ipc_coupler/coupler.py:70-89]()  
- [genesis/engine/couplers/ipc_coupler/data.py:19-23]()  
- [genesis/engine/materials/rigid.py:13-14]()  
- [genesis/engine/couplers/ipc_coupler/utils.py:31-37]()  
- [genesis/engine/couplers/ipc_coupler/coupler.py:143-146]()

---

# Page: Finite Element Method

# Finite Element Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/entities/fem_entity.py
- genesis/engine/entities/hybrid_entity.py
- genesis/engine/entities/mpm_entity.py
- genesis/engine/entities/particle_entity.py
- genesis/engine/entities/pbd_entity.py
- genesis/engine/entities/sph_entity.py
- genesis/engine/materials/FEM/base.py
- genesis/engine/materials/FEM/elastic.py
- genesis/engine/materials/FEM/muscle.py
- genesis/engine/solvers/fem_solver.py
- genesis/engine/solvers/mpm_solver.py
- genesis/engine/solvers/pbd_solver.py
- genesis/engine/solvers/sph_solver.py
- tests/deformable/test_fem.py

</details>



This page documents the Finite Element Method (FEM) solver in Genesis, which simulates deformable solids using tetrahedral elements. The solver supports volumetric objects and cloth (triangle elements), with implicit and explicit time integration schemes, material models for elasticity and muscle actuation, and a system for vertex constraints enabling kinematic control and attachments.

---

## Architecture Overview

The FEM subsystem comprises three key components:

- **`FEMSolver`**: Implements FEM physics, state storage, integration, and constraints `[genesis/engine/solvers/fem_solver.py:25-52]`.
- **`FEMEntity`**: Represents an individual deformable object with vertex and element indexing into global solver arrays `[genesis/engine/entities/fem_entity.py:121-179]`.
- **Materials**: Define constitutive models and compute stress, energy, and derivatives `[genesis/engine/materials/FEM/base.py:15-66]`, `[genesis/engine/materials/FEM/elastic.py:20-83]`.

The solver works on global batched arrays of vertices, elements, and surface triangles, supporting simulation of multiple FEM entities efficiently in parallel.

### FEM Solver and Entity Relationship

```mermaid
graph TB
    Scene["Scene"]
    FEMSolver["FEMSolver<br/>genesis/engine/solvers/fem_solver.py"]
    
    subgraph EntityPool
        FEMEntity1["FEMEntity 1<br/>v_start=0, el_start=0"]
        FEMEntity2["FEMEntity 2<br/>v_start=N1, el_start=M1"]
        FEMEntity3["FEMEntity N<br/>v_start=N2, el_start=M2"]
    end
    
    subgraph GlobalSolverState
        elements_v["elements_v<br/>(vertex state)<br/>pos, vel"]
        elements_el["elements_el<br/>(element state)<br/>actu"]
        elements_i["elements_i<br/>(element info)<br/>el2v, mu, lam, B, V"]
        surface["surface<br/>(triangle info)<br/>tri2v, tri2el"]
    end
    
    subgraph MaterialModels
        Linear["Elastic<br/>genesis/engine/materials/FEM/elastic.py"]
        Corotated["LinearCorotated<br/>genesis/engine/materials/FEM/elastic.py"]
        NeoHookean["StableNeoHookean<br/>genesis/engine/materials/FEM/elastic.py"]
        Muscle["Muscle<br/>genesis/engine/materials/FEM/muscle.py"]
    end
    
    Scene --> FEMSolver
    FEMSolver --> elements_v
    FEMSolver --> elements_el
    FEMSolver --> elements_i
    FEMSolver --> surface
    
    FEMEntity1 --> elements_v
    FEMEntity2 --> elements_v
    FEMEntity3 --> elements_v
    
    FEMEntity1 -.material_idx.-> Linear
    FEMEntity2 -.material_idx.-> Corotated
    FEMEntity3 -.material_idx.-> Muscle
```

Sources:
`[genesis/engine/solvers/fem_solver.py:24-52]`, `[genesis/engine/solvers/fem_solver.py:93-176]`, `[genesis/engine/entities/fem_entity.py:121-179]`

The `FEMSolver` class is decorated with `@qd.data_oriented` indicating Quadrants-based GPU kernels handle all compute-intensive logic `[genesis/engine/solvers/fem_solver.py:24-26]`. Each `FEMEntity` references contiguous ranges of vertices and elements in global fields, enabling efficient batched operations.

Sources:
`[genesis/engine/solvers/fem_solver.py:24-26]`, `[genesis/engine/entities/fem_entity.py:120-179]`

---

## Entity Representation and Tetrahedralization

FEM entities define geometry either from primitives or imported meshes. Volumetric discretization is generated through tetrahedralization.

### Tetrahedralization Pipeline

```mermaid
graph LR
    Input["InputMesh<br/>(.obj, .stl, .urdf)<br/>SurfaceTriangles"]
    
    subgraph Preprocessing
        Load["Mesh Loading<br/>genesis/utils/mesh.py"]
        Transform["ApplyTransformations<br/>pos, scale, rotation"]
    end
    
    subgraph Tetrahedralization
        TetGen["TetGen via igl.tetrahedralize<br/>Options: maxvolume, minratio, nobisect"]
        Vertices["Vertices<br/>(N x 3 array)"]
        Elements["Tetrahedra<br/>(M x 4 array)"]
    end
    
    subgraph SurfaceExtraction
        Faces["Generate 4 faces per tet"]
        UniqueFaces["Identify unique faces"]
        SurfaceTriangles["SurfaceTriangles<br/>(K x 3 array)"]
    end
    
    FEMEntity["FEMEntity Creation<br/>genesis/engine/entities/fem_entity.py"]
    
    Input --> Load --> Transform --> TetGen --> Vertices
    TetGen --> Elements
    Elements --> Faces --> UniqueFaces --> SurfaceTriangles
    Vertices --> FEMEntity
    Elements --> FEMEntity
    SurfaceTriangles --> FEMEntity
```

Sources:
`[genesis/engine/entities/fem_entity.py:120-193]`, `[tests/deformable/test_fem.py:15-94]`

The mesh is tetrahedralized using `igl.tetrahedralize` (a wrapper around TetGen) supporting parameters:

- `maxvolume`: maximum allowed volume per tetrahedron (controls mesh resolution) `[tests/deformable/test_fem.py:16-30]`
- `minratio`: element quality, minimum radius-to-edge ratio `[tests/deformable/test_fem.py:24-30]`
- `nobisect`: disables bisection of input facets `[tests/deformable/test_fem.py:24-30]`

This process produces vertices and element connectivity needed for FEM simulation.

Sources:
`[tests/deformable/test_fem.py:15-156]`

---

## Material Models

Genesis supports several FEM material models encapsulated as classes, defining how stress, energy, and derivatives are computed. Supported models include:

- **Linear Elastic** `[genesis/engine/materials/FEM/elastic.py:39-42]`
- **Linear Corotated** `[genesis/engine/materials/FEM/elastic.py:39-42]`
- **Stable Neo-Hookean** `[genesis/engine/materials/FEM/elastic.py:39-42]`
- **Muscle** (actuated material extending elastic behavior) `[genesis/engine/materials/FEM/muscle.py:11-34]`

### Material Model Dispatch

Material classes implement methods to:

- Compute **PK1 stress tensor** given deformation gradients `[genesis/engine/materials/FEM/elastic.py:65-82]`.
- Compute **energy density** and its **gradient and Hessian** for implicit integration `[genesis/engine/materials/FEM/elastic.py:65-82]`.
- Support actuation and anisotropic effects for muscles `[genesis/engine/materials/FEM/muscle.py:41-56]`.

```mermaid
graph TB
    MaterialBase["Base FEM Material<br/>genesis/engine/materials/FEM/base.py"]

    Elastic["Elastic Material<br/>genesis/engine/materials/FEM/elastic.py"]
    Muscle["Muscle Material<br/>genesis/engine/materials/FEM/muscle.py"]

    Linear["Linear Model<br/>_update_stress_linear"]
    Corotated["Linear Corotated Model<br/>_update_stress_linear_corotated"]
    NeoHookean["Stable Neo-Hookean Model<br/>_update_stress_stable_neohookean"]

    Elastic --> Linear
    Elastic --> Corotated
    Elastic --> NeoHookean

    Muscle --> Elastic

    Linear --> StressUpdate["update_stress()"]
    Corotated --> StressUpdate
    NeoHookean --> StressUpdate
    Muscle --> StressUpdate

    Linear --> EnergyGrad["compute_energy_gradient_hessian()"]
    Corotated --> EnergyGrad
    NeoHookean --> EnergyGrad
    Muscle --> EnergyGrad
```

Sources:
`[genesis/engine/materials/FEM/base.py:15-109]`, `[genesis/engine/materials/FEM/elastic.py:20-144]`, `[genesis/engine/materials/FEM/muscle.py:11-56]`

### Physical Parameters

Common parameters for FEM materials:

| Parameter | Description | Typical Values |
|---|---|---|
| `E` | Young's Modulus (stiffness) | 1e3 - 1e8 Pa |
| `nu` | Poisson's Ratio | 0.0 - 0.5 |
| `rho` | Density (kg/m³) | 100 - 10000 |
| `model` | Constitutive model string | `"linear"`, `"linear_corotated"`, `"stable_neohookean"` |
| `friction_mu` | Friction coefficient for contact | 0.0 - 1.0 |
| `contact_resistance`| IPC contact resistance override | Optional |

The material's Lamé parameters (`mu` and `lam`) are computed internally from `E` and `nu` `[genesis/engine/materials/FEM/base.py:67-70]`.

Sources:
`[genesis/engine/materials/FEM/base.py:15-70]`, `[genesis/engine/materials/FEM/elastic.py:20-50]`

---

## Time Integration

The FEM solver implements two key integration methods:

- **Explicit Euler:** Forward integration suitable for small time steps `[genesis/engine/solvers/fem_solver.py:38-42]`.
- **Implicit Newton Method:** Backward integration with Newton/Raphson iterations for stability at larger steps `[genesis/engine/solvers/fem_solver.py:38-42]`.

### Integration Method Comparison

| Aspect | Explicit Euler | Implicit Newton |
|---|---|---|
| Stability | Conditionally stable | Unconditionally stable |
| Timestep | Very small (e.g., 1e-4 s) | Larger (e.g., 1e-2 s or more) |
| Computational Cost | Low per step | High per step (Newton + PCG + line search)|
| Complexity | Simple | Complex with gradient and Hessian |

**Configuration:**

- Set `use_implicit_solver=False` for explicit `[genesis/engine/solvers/fem_solver.py:38-42]`.
- Set `use_implicit_solver=True` to enable Newton solver `[genesis/engine/solvers/fem_solver.py:38-42]`.

### Implicit Newton Solver Flow

```mermaid
flowchart TB
    Start["BeginFEMTimestep<br/>Known x_n, v_n"]

    NewtonIter["NewtonIteration<br/>i=0"]
    ComputeEnergy["Compute total energy E(x)"]
    ComputeGradHess["Compute gradient g and Hessian H"]
    PCG["Solve H dx = -g using PCG"]
    LineSearch["Perform line search for step size alpha"]
    UpdateX["Update x := x + alpha dx"]
    CheckConverged{"Converged?<br/>||dx|| < threshold"}
    UpdateVel["Update velocity: v_{n+1} = (x_{n+1} - x_n) / dt"]

    End["EndTimestep<br/>x_{n+1}, v_{n+1}"]

    Start --> NewtonIter
    NewtonIter --> ComputeEnergy
    ComputeEnergy --> ComputeGradHess
    ComputeGradHess --> PCG
    PCG --> LineSearch
    LineSearch --> UpdateX
    UpdateX --> CheckConverged
    CheckConverged -- No --> NewtonIter
    CheckConverged -- Yes --> UpdateVel
    UpdateVel --> End
```

Sources:
`[genesis/engine/solvers/fem_solver.py:38-47]`

The Newton method solves for equilibrium by minimizing total energy (kinetic + elastic) using a linear solver (PCG) in each iteration. PCG uses preconditioners based on the Hessian diagonal blocks for efficiency `[genesis/engine/solvers/fem_solver.py:140-152]`.

### PCG Solver per-vertex state

The solver maintains the following PCG vectors per vertex during inner solves `[genesis/engine/solvers/fem_solver.py:140-152]`:

- `x`: current solution vector `[genesis/engine/solvers/fem_solver.py:143-143]`
- `r`: residual `[genesis/engine/solvers/fem_solver.py:144-144]`
- `z`: preconditioned residual `[genesis/engine/solvers/fem_solver.py:145-145]`
- `p`: conjugate search direction `[genesis/engine/solvers/fem_solver.py:146-146]`
- `Ap`: Hessian vector product for `p` `[genesis/engine/solvers/fem_solver.py:147-147]`
- Diagonal blocks and preconditioner matrices `[genesis/engine/solvers/fem_solver.py:141-142]`

This state is stored in fields of shape `(B, n_vertices)` for batched processing `[genesis/engine/solvers/fem_solver.py:155-163]`.

Sources:
`[genesis/engine/solvers/fem_solver.py:38-47]`, `[genesis/engine/solvers/fem_solver.py:140-163]`

---

## Vertex Constraints

The FEM solver supports both **hard** and **soft** vertex constraints on deformable meshes to enforce boundary conditions, kinematic targets, or attachments to rigid bodies.

### Constraint Data Structure

```mermaid
graph TB
    VCAPI["FEMEntity API<br/>set_vertex_constraints()"]
    VCStorage["vertex_constraints<br/>field per vertex per batch"]

    subgraph ConstraintInfo
        IsConstrained["is_constrained: bool"]
        TargetPos["target_position: vec3"]
        SoftFlag["is_soft_constraint: bool"]
        Stiffness["stiffness: float"]
        LinkIdx["link_idx: int"]
        LinkOffsetPos["link_offset_pos: vec3"]
    end

    VCAPI --> VCStorage
    VCStorage --> IsConstrained
    VCStorage --> TargetPos
    VCStorage --> SoftFlag
    VCStorage --> Stiffness
    VCStorage --> LinkIdx
    VCStorage --> LinkOffsetPos

    IsConstrained -->|If true| HardSoft["Apply constraints"]
    SoftFlag --> SoftHardDecision{"Soft or Hard"}
    SoftHardDecision --> SoftConstraint["Soft: apply spring force"]
    SoftHardDecision --> HardConstraint["Hard: override position"]

    LinkIdx --> IfLinked{"Is attached to rigid link?"}
    IfLinked -- Yes --> LinkAttachment["Transform offset by link pose"]
```

Sources:
`[genesis/engine/solvers/fem_solver.py:48-49]`, `[genesis/engine/entities/fem_entity.py:530-740]`

### Hard Constraints

Hard constraints fix vertex position exactly at the target after integration, typically used for fixed boundaries or precise kinematic control.

**Usage Example:**

```python
box.set_vertex_constraints(
    verts_idx=[5, 7],                 # vertex indices
    target_poss=target_positions,    # tensor shape (n_envs, n_vertices, 3)
    is_soft_constraint=False
)
```

The solver forcibly sets constrained vertex positions to targets and zeroes velocity.

### Soft Constraints

Soft constraints add spring-like forces pulling vertices toward the target positions with configurable stiffness, allowing compliant attachment or actuation.

**Usage Example:**

```python
box.set_vertex_constraints(
    verts_idx=verts_idx,
    target_poss=target_poss,
    is_soft_constraint=True,
    stiffness=1e1  # spring constant
)
```

The spring force equals `stiffness * (target_pos - current_pos)` added to vertex forces during integration.

### Rigid Link Attachment

Vertices can be attached to rigid body links (e.g. robot parts), where target positions are computed each step by transforming a local offset with the current link pose:

```
target_pos = link_pos + link_quat * link_offset_pos
```

This enables deformable meshes to move consistently with articulated rigid components.

Sources:
`[genesis/engine/solvers/fem_solver.py:48-49]`, `[genesis/engine/entities/fem_entity.py:530-740]`

---

## Solver Coupling with Other Systems

FEM solver cooperates with other physics solvers (rigid, MPM, SPH) via couplers that handle contact and interactions.

### Coupling Architecture

```mermaid
graph TB
    SceneStep["Scene.step()"]
    SubstepLoop["Per-substep loop"]

    RigidPre["RigidSolver.substep_pre_coupling()"]
    FEMPre["FEMSolver.substep_pre_coupling()"]
    MPMStep["MPMSolver.substep()"]

    Coupler["Coupler"]

    SAPCoupler["SAPCoupler<br/>Hydroelastic + Point Contact"]
    IPCCoupler["IPCCoupler<br/>Incremental Potential Contact"]
    LegacyCoupler["LegacyCoupler<br/>Simple force-based"]

    BroadPhase["Broad Phase<br/>AABB sweep"]
    NarrowPhase["Narrow Phase<br/>Tet-Tet, Tet-Floor"]

    SceneStep --> SubstepLoop
    SubstepLoop --> RigidPre
    SubstepLoop --> FEMPre
    SubstepLoop --> MPMStep

    RigidPre --> Coupler
    FEMPre --> Coupler
    MPMStep --> Coupler

    Coupler --> SAPCoupler
    Coupler --> IPCCoupler
    Coupler --> LegacyCoupler

    SAPCoupler --> BroadPhase
    IPCCoupler --> BroadPhase
    BroadPhase --> NarrowPhase
```

Sources:
`[genesis/engine/solvers/fem_solver.py:19-22]`, `[genesis/engine/entities/fem_entity.py:15-20]`

- **SAPCoupler**: Uses semi-analytic primal solver with hydroelastic and vertex-based contact resolution and PCG.
- **IPCCoupler**: Advanced incremental potential-based nonlinear solver with CCD.
- **LegacyCoupler**: Older simpler force-based coupling, mainly for FEM-MPM interactions.

Sources:
`[genesis/engine/solvers/fem_solver.py:19-22]`

---

## Configuration and Options

The FEM solver is configured primarily through `FEMOptions` and `SimOptions`.

| Parameter | Type | Default | Description |
|---|---|---|---|
| `dt` | float | None (inherit) | Timestep, inherited from SimOptions by default |
| `gravity` | 3-tuple float | None (inherit) | Gravity vector |
| `damping` | float | 100.0 | Global damping coefficient |
| `use_implicit_solver` | bool | False | Enable implicit integration with Newton solver |
| `enable_vertex_constraints` | bool | False | Enable vertex constraint system |
| `n_newton_iterations` | int | 20 | Max Newton iterations per substep |
| `newton_dx_threshold` | float | 1e-6 | Newton position change convergence threshold |
| `n_pcg_iterations` | int | 100 | Max PCG iterations per Newton step |
| `pcg_threshold` | float | 1e-6 | PCG residual norm convergence threshold |
| `n_linesearch_iterations` | int | 10 | Max line search steps per Newton iteration |
| `linesearch_c` | float | 1e-4 | Armijo linesearch condition parameter |
| `linesearch_tau` | float | 0.5 | Line search backtracking factor |
| `damping_alpha` | float | 0.0 | Rayleigh damping mass term |
| `damping_beta` | float | 0.0 | Rayleigh damping stiffness term |

Typical scene configuration examples:

- **Explicit simulation:**

```python
scene = gs.Scene(
    sim_options=gs.options.SimOptions(dt=1e-3, substeps=10),
    fem_options=gs.options.FEMOptions(
        use_implicit_solver=False,
        damping=100.0,
    ),
)
```

- **Implicit simulation:**

```python
scene = gs.Scene(
    sim_options=gs.options.SimOptions(dt=1/60, substeps=2),
    fem_options=gs.options.FEMOptions(
        use_implicit_solver=True,
        n_newton_iterations=20,
        n_pcg_iterations=100,
    ),
)
```

Sources:
`[genesis/engine/solvers/fem_solver.py:32-50]`

---

## State Queries and Control

`FEMEntity` instances expose APIs for querying and controlling the simulation state.

### Querying State

| Method | Description | Returns |
|---|---|---|
| `get_state()` | Full state object including positions, velocities | `FEMEntityState` (pos, vel tensors) |
| `get_pos()` | Vertex positions | Tensor `(n_envs?, n_vertices, 3)` |
| `get_vel()` | Vertex velocities | Tensor `(n_envs?, n_vertices, 3)` |
| `get_el2v()` | Element-to-vertex connectivity | Tensor `(n_elements, 4)` |

Example usage:

```python
state = fem.get_state()
positions = state.pos[0]         # Environment 0
velocities = state.vel[0, :100]  # First 100 vertices
```

### Control Methods

| Method | Parameters | Description |
|---|---|---|
| `set_position(pos)` | Position tensor or array | Set vertex positions |
| `set_velocity(vel)` | Velocity tensor or array | Set vertex velocities |
| `set_actuation(actu)` | Muscle actuation tensor | Set actuation for muscle materials |
| `set_vertex_constraints()`| Vertex indices and target positions | Apply vertex constraints |
| `remove_vertex_constraints()` | Vertex indices | Remove constraints on specified vertices |

Sources:
`[genesis/engine/entities/fem_entity.py:121-193]`

---

## Implementation Details

### Volume Scaling

For numerical stability, the FEM solver applies an internal volume scaling factor (`_vol_scale = 10,000`) `[genesis/engine/solvers/fem_solver.py:51-53]`. Element volumes and masses are stored scaled, improving conditioning during linear solves.

```python
self._vol_scale = float(1e4)  # genesis/engine/solvers/fem_solver.py:52-52
```

Sources:
`[genesis/engine/solvers/fem_solver.py:50-53]`

### Surface Rendering

The solver maintains separate surface mesh data to efficiently send up-to-date surface geometry to the visualizer `[genesis/engine/entities/fem_entity.py:25-109]`. Surface triangles correspond to the extracted mesh boundary from tetrahedral elements `[genesis/engine/entities/fem_entity.py:190-196]`.

Sources:
`[genesis/engine/entities/fem_entity.py:25-196]`

### Batched Environments

The solver supports simultaneous simulation of multiple parallel environments (batch dimension `B`) `[genesis/engine/solvers/fem_solver.py:70-75]`. Data fields such as vertex positions, velocities, and element states are stored with a batch dimension and updated in parallel by Quadrants kernels `[genesis/engine/solvers/fem_solver.py:155-174]`.

Sources:
`[genesis/engine/solvers/fem_solver.py:70-174]`

---

## Summary

Genesis's FEM solver provides a comprehensive system for simulating deformable solids with:

- Volumetric tetrahedral discretization via TetGen `[genesis/engine/entities/fem_entity.py:121-193]`
- Multiple hyperelastic and muscle material models `[genesis/engine/materials/FEM/base.py:15-109]`
- Implicit and explicit time integration schemes `[genesis/engine/solvers/fem_solver.py:38-48]`
- Flexible vertex constraint system including rigid link attachments `[genesis/engine/solvers/fem_solver.py:48-50]`
- Efficient coupling with rigid body and particle-based solvers `[genesis/engine/solvers/fem_solver.py:19-25]`
- Extensive support for batched parallel environments and GPU acceleration `[genesis/engine/solvers/fem_solver.py:25-74]`

Sources:
- `[genesis/engine/solvers/fem_solver.py:1-204]`
- `[genesis/engine/entities/fem_entity.py:20-193]`
- `[genesis/engine/materials/FEM/base.py:1-109]`
- `[genesis/engine/materials/FEM/elastic.py:1-144]`
- `[genesis/engine/materials/FEM/muscle.py:1-56]`

---

# Page: Material Point Method

# Material Point Method

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/entities/fem_entity.py
- genesis/engine/entities/hybrid_entity.py
- genesis/engine/entities/mpm_entity.py
- genesis/engine/entities/particle_entity.py
- genesis/engine/entities/pbd_entity.py
- genesis/engine/entities/sph_entity.py
- genesis/engine/materials/MPM/base.py
- genesis/engine/materials/MPM/elastic.py
- genesis/engine/materials/MPM/elasto_plastic.py
- genesis/engine/materials/MPM/liquid.py
- genesis/engine/materials/MPM/muscle.py
- genesis/engine/materials/MPM/sand.py
- genesis/engine/materials/MPM/snow.py
- genesis/engine/solvers/fem_solver.py
- genesis/engine/solvers/mpm_solver.py
- genesis/engine/solvers/pbd_solver.py
- genesis/engine/solvers/sph_solver.py

</details>



The Material Point Method (MPM) solver simulates continuum materials via a hybrid particle-grid approach where material information is stored on Lagrangian particles, and momentum equations are solved on an Eulerian background grid [genesis/engine/solvers/mpm_solver.py:1-40](). This enables robust modeling of large deformations, elastoplasticity, and multiphase behaviors including sand, snow, liquids, and soft tissues.

Related solvers include Rigid Body Dynamics ([Rigid Body Dynamics](#3.1)), Finite Element Method ([Finite Element Method](#3.5)), and particle-based solvers SPH/PBD ([Particle-Based Solvers](#3.7)).

---

## Overview

### Hybrid Particle-Grid Representation

The MPM solver advances simulation state through repeated substeps. Each substep executes a sequence of kernel operations that transfer information between particles and the computational grid [genesis/engine/solvers/mpm_solver.py:120-157]():

| Transfer Operation | Direction | Purpose |
|--------------------|-----------|---------|
| **P2G** (Particle → Grid) | Particles to Grid Nodes | Project particle masses, momentum, and forces onto the regular grid where PDE solve occurs |
| **G2P** (Grid → Particle) | Grid Nodes to Particles | Interpolate updated velocities and momenta back to particles for advection and constitutive updates |

Particles store material history such as deformation gradients and carry Lagrangian state, efficiently capturing complex material behavior without remeshing. The background Eulerian grid facilitates stable and efficient PDE resolution of momentum and force transfer.

Sources: [genesis/engine/solvers/mpm_solver.py:25-80]()

---

## Solver Architecture and Data Flow

```mermaid
graph TB
    subgraph "MPMSolver [genesis/engine/solvers/mpm_solver.py]"
        MPMSolver["MPMSolver<br/>@qd.data_oriented"]
        substep_pre["substep_pre_coupling(f)"]
        reset_grid["reset_grid_and_grad(f)"]
        compute_F_tmp["compute_F_tmp(f)"]
        svd_kernel["svd(f)"]
        p2g_kernel["p2g(f)"]
        substep_post["substep_post_coupling(f)"]
        g2p_kernel["g2p(f)"]
        apply_constraints["apply_particle_constraints(f)"]
    end
    
    subgraph "MPMParticles [genesis/engine/solvers/mpm_solver.py]"
        particles["particles<br/>pos, vel, C, F, U, S, V, Jp, actu"]
        particles_info["particles_info<br/>material_idx, mass, muscle_group, ..."]
    end
    
    subgraph "MPMGrid [genesis/engine/solvers/mpm_solver.py]"
        grid["grid<br/>mass, vel_in, vel_out"]
    end
    
    subgraph "MPMMaterials [genesis/engine/materials/MPM/]"
        update_F_S_Jp["@qd.func update_F_S_Jp(J, F_tmp, U, S, V, Jp)"]
        update_stress["@qd.func update_stress(U, S, V, F_new, Jp, actu, m_dir)"]
    end
    
    subgraph "MPMEntity [genesis/engine/entities/mpm_entity.py]"
        MPMEntity["MPMEntity"]
        get_state["get_state(): returns MPMEntityState"]
    end
    
    subgraph "Boundaries"
        CubeBoundary["CubeBoundary<br/>lower_bound, upper_bound, padding"]
    end
    
    MPMSolver --> substep_pre
    substep_pre --> reset_grid
    substep_pre --> compute_F_tmp
    substep_pre --> svd_kernel
    substep_pre --> p2g_kernel
    MPMSolver --> substep_post
    substep_post --> g2p_kernel
    substep_post --> apply_constraints
    
    p2g_kernel --> particles
    p2g_kernel --> particles_info
    p2g_kernel --> grid
    p2g_kernel --> update_F_S_Jp
    p2g_kernel --> update_stress
    
    g2p_kernel --> grid
    g2p_kernel --> particles
    
    MPMEntity --> get_state
    MPMEntity --> particles
    MPMEntity --> particles_info
    
    MPMSolver --> CubeBoundary
```

Sources: [genesis/engine/solvers/mpm_solver.py:26-80](), [genesis/engine/entities/mpm_entity.py:23-70]()

---

## Data Structures: Fields and Buffers

MPM simulation data consists of particle state, grid node state, and constraints. The fields use Quadrants data structures (`qd.field`) with structure of arrays for vectorization and differentiation support.

### Particle State Fields (Dynamic)

Declared in `init_particle_fields()` [genesis/engine/solvers/mpm_solver.py:86-131]():

| Field         | Type                              | Shape                              | Description                          |
|---------------|----------------------------------|----------------------------------|------------------------------------|
| `pos`         | Vector3 (`gs.qd_vec3`)            | `(substeps+1, n_particles, B)`   | Particle positions                  |
| `vel`         | Vector3                           | `(substeps+1, n_particles, B)`   | Particle velocities                 |
| `C`           | Matrix3x3                        | `(substeps+1, n_particles, B)`   | Affine velocity matrix (APIC)      |
| `F`           | Matrix3x3                        | `(substeps+1, n_particles, B)`   | Deformation gradient                |
| `F_tmp`       | Matrix3x3                        | `(substeps+1, n_particles, B)`   | Tentative deformation gradient     |
| `U`, `S`, `V` | Matrix3x3 (U, V) and diagonal (S) | `(substeps+1, n_particles, B)` | SVD components of `F_tmp`           |
| `Jp`          | scalar float                    | `(substeps+1, n_particles, B)`   | Plastic volume ratio tensor         |
| `actu`        | scalar float                    | `(substeps+1, n_particles, B)`   | Muscle activation value (0-1)       |

Sources: [genesis/engine/solvers/mpm_solver.py:86-131]()

---

## Simulation Pipeline

Simulation advances by iterating through substeps, each consisting of:

```mermaid
sequenceDiagram
    participant Simulator
    participant MPMSolver as MPMSolver
    participant Grid as grid
    participant Particles as particles
    participant Materials as MPM.Base
    participant Coupler as Simulator._coupler

    Simulator->>MPMSolver: substep_pre_coupling(f)
    MPMSolver->>Grid: reset_grid_and_grad(f)
    MPMSolver->>Particles: compute_F_tmp(f)
    MPMSolver->>Particles: svd(f)
    MPMSolver->>Materials: update_F_S_Jp(...)
    Materials-->>Particles: F_new, S_new, Jp_new
    MPMSolver->>Materials: update_stress(...)
    Materials-->>MPMSolver: stress tensor
    MPMSolver->>Grid: p2g(f)
    Simulator->>Coupler: couple(f)
    Simulator->>MPMSolver: substep_post_coupling(f)
    MPMSolver->>Grid: use vel_out for G2P
    MPMSolver->>Particles: g2p(f)
    MPMSolver->>Particles: apply_particle_constraints(f)
    MPMSolver->>Particles: copy updated states to frame f+1
```

Sources: [genesis/engine/solvers/mpm_solver.py:488-550]()

---

## Material Models Interface

The solver supports multiple MPM materials with consistent interfaces for deformation and stress updates. Each material class provides two key methods implemented as `@qd.func` [genesis/engine/materials/MPM/base.py:35-102]():

| Method | Purpose | Inputs | Outputs |
|-|-|-|-|
| `update_F_S_Jp(J, F_tmp, U, S, V, Jp)` | Project and clamp deformation gradients for plasticity or elasticity | Determinant J, trial deformation `F_tmp`, SVD components, plastic volume ratio Jp | Updated deformation `F_new`, singular values `S_new`, plastic volume `Jp_new` |
| `update_stress(U, S, V, F_new, Jp, actu, m_dir)` | Compute Cauchy stress tensor for current material state | SVD components, deformation gradient, plastic volume, muscle actuation, muscle fiber direction | Stress tensor (3×3) |

Sources: [genesis/engine/materials/MPM/base.py:93-102](), [genesis/engine/materials/MPM/elasto_plastic.py:44-71]()

---

# References

- `genesis/engine/solvers/mpm_solver.py`
- `genesis/engine/entities/mpm_entity.py`
- `genesis/engine/materials/MPM/`
- `genesis/options/solvers.py`

Sources: [genesis/engine/solvers/mpm_solver.py:1-1278](), [genesis/engine/entities/mpm_entity.py:10-328](), [genesis/engine/materials/MPM/base.py:30-102](), [genesis/engine/materials/MPM/elasto_plastic.py:10-71]()

---

# Page: Particle-Based Solvers

# Particle-Based Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/entities/emitter.py
- genesis/engine/materials/PBD/liquid.py
- genesis/engine/materials/PBD/particle.py
- genesis/engine/materials/SPH/base.py
- genesis/engine/materials/SPH/liquid.py
- genesis/engine/solvers/sf_solver.py
- genesis/utils/element.py
- genesis/utils/particle.py

</details>



This page documents the **SPH (Smoothed Particle Hydrodynamics)**, **PBD (Position-Based Dynamics)**, and **SF (Stable Fluids)** solvers within Genesis, alongside auxiliary particle samplers and emitters. These solvers simulate fluids, smoke, and cloth using particle-based and Eulerian grid methods. Unlike MPM [Material Point Method](#3.6), SPH and PBD use purely Lagrangian representations without background grids for solids and liquids, whereas SF uses an Eulerian grid for gaseous simulation. Rigid bodies are covered in [Rigid Body Dynamics](#3.1).

---

## Overview

Genesis supports specialized particle and fluid solver types designed for distinct physical phenomena:

- **SPH (Smoothed Particle Hydrodynamics)**: A Lagrangian method for fluid simulation using kernel-weighted interactions (`SPHSolver`), supporting WCSPH (Weakly Compressible SPH) and DFSPH (Divergence-Free SPH).
- **PBD (Position-Based Dynamics)**: A constraint-based solver (`PBDSolver`) applying positional constraints iteratively for simulating cloth, elastics, and particle-based liquids.
- **SF (Stable Fluids)**: An Eulerian grid-based solver (`SFSolver`) for gaseous and smoke simulation, handling advection, diffusion, and pressure projection via Jacobi iterations.

Sources: [genesis/engine/solvers/sph_solver.py:1-20](), [genesis/engine/solvers/pbd_solver.py:1-35](), [genesis/engine/solvers/sf_solver.py:8-12]()

---

## Solver Architecture

```mermaid
graph TB
    subgraph "Base Classes"
        Solver["Solver<br/>(base_solver.py)"]
    end

    subgraph "Particle and Fluid Solvers"
        SPHSolver["SPHSolver<br/>(sph_solver.py)"]
        PBDSolver["PBDSolver<br/>(pbd_solver.py)"]
        SFSolver["SFSolver<br/>(sf_solver.py)"]
    end

    subgraph "Entities and Emitters"
        SPHEntity["SPHEntity<br/>(sph_entity.py)"]
        PBDFreeParticleEntity["PBDFreeParticleEntity<br/>(pbd_entity.py)"]
        Emitter["Emitter<br/>(emitter.py)"]
    end

    Solver --> SPHSolver
    Solver --> PBDSolver
    Solver --> SFSolver

    SPHSolver --> SPHEntity
    PBDSolver --> PBDFreeParticleEntity
    SPHEntity --> Emitter
    PBDFreeParticleEntity --> Emitter
```

**Diagram: Particle-Based Solver Code Entity Architecture**

Sources: [genesis/engine/solvers/sph_solver.py:13-14](), [genesis/engine/solvers/pbd_solver.py:23-24](), [genesis/engine/solvers/sf_solver.py:8-10](), [genesis/engine/entities/emitter.py:10-35]()

---

## SPH Solver and Materials

### Overview and Implementation

The `SPHSolver` manages fluid particles and supports two pressure calculation regimes:
- **WCSPH (Weakly Compressible SPH):** Uses an explicit equation of state relating pressure to rest density (`rho`), stiffness (`stiffness`), and exponent (`exponent`).
- **DFSPH (Divergence-Free SPH):** Iterative solver enforcing incompressibility through velocity and density constraint steps.

SPH liquid materials are configured via the `Liquid` class [genesis/engine/materials/SPH/liquid.py:6-31]().

```mermaid
graph TB
    subgraph "Material Definition"
        SPHLiquid["Liquid<br/>(genesis/engine/materials/SPH/liquid.py:6-32)"]
    end

    subgraph "Solver Execution"
        SPHSolver["SPHSolver<br/>(sph_solver.py)"]
        InitParticles["init_particle_fields<br/>(sph_solver.py:64-122)"]
    end

    SPHLiquid --> SPHSolver
    SPHSolver --> InitParticles
```

**Diagram: SPH Material to Solver Mapping**

Sources: [genesis/engine/materials/SPH/liquid.py:6-31](), [genesis/engine/solvers/sph_solver.py:19-122]()

---

## PBD Solver and Materials

### Overview

The `PBDSolver` simulates cloth, volumetric elastic solids, and particle-based liquids. Material definitions include `Cloth`, `Elastic`, `Liquid` [genesis/engine/materials/PBD/liquid.py:16-36](), and `Particle` [genesis/engine/materials/PBD/particle.py:16-35]().

```mermaid
graph TB
    subgraph "PBD Materials"
        PBDLiquid["Liquid<br/>(genesis/engine/materials/PBD/liquid.py:16-37)"]
        PBDParticle["Particle<br/>(genesis/engine/materials/PBD/particle.py:16-36)"]
    end

    subgraph "PBDSolver Kernels"
        PBDSolver["PBDSolver<br/>(pbd_solver.py:28-40)"]
        Stretch["_kernel_solve_stretch<br/>(pbd_solver.py:395-413)"]
        Density["_kernel_solve_density<br/>(pbd_solver.py:493-506)"]
    end

    PBDLiquid --> Density
    PBDParticle --> PBDSolver
    PBDSolver --> Stretch
```

**Diagram: PBD Materials and Constraint Solving**

Sources: [genesis/engine/materials/PBD/liquid.py:16-36](), [genesis/engine/materials/PBD/particle.py:16-35](), [genesis/engine/solvers/pbd_solver.py:28-506]()

---

## Smoke / Stable Fluid (SF) Solver

### Eulerian Grid Implementation

The `SFSolver` implements an Eulerian grid-based stable fluid solver for gaseous and smoke simulation [genesis/engine/solvers/sf_solver.py:8-12](). It uses Quadrants data-oriented fields (`qd.data_oriented`) to manage grid attributes like velocity (`v`), divergence (`div`), pressure (`p`), and scalar concentration channels (`q`).

```mermaid
graph TB
    subgraph "SFSolver Fields & Initialization"
        Init["SFSolver.__init__<br/>(genesis/engine/solvers/sf_solver.py:18-34)"]
        Setup["setup_fields<br/>(genesis/engine/solvers/sf_solver.py:35-52)"]
    end

    subgraph "Simulation Kernels"
        Advect["advect_and_impulse<br/>(genesis/engine/solvers/sf_solver.py:101-122)"]
        Div["divergence<br/>(genesis/engine/solvers/sf_solver.py:124-148)"]
        Jacobi["pressure_jacobi<br/>(genesis/engine/solvers/sf_solver.py:88-99)"]
        Sub["subtract_gradient<br/>(genesis/engine/solvers/sf_solver.py:160-171)"]
    end

    Init --> Setup
    Setup --> Advect
    Advect --> Div
    Div --> Jacobi
    Jacobi --> Sub
```

**Diagram: Eulerian Stable Fluids Pipeline**

Sources: [genesis/engine/solvers/sf_solver.py:8-179]()

---

## Particle Emitters and Sampling Utilities

### Particle Generation and Samplers

Particles can be dynamically emitted into simulations via the `Emitter` class [genesis/engine/entities/emitter.py:10-33](). Emitters support droplet shapes such as `"circle"`, `"sphere"`, `"square"`, and `"rectangle"` [genesis/engine/entities/emitter.py:96-148]().

Particle sampling from meshes and geometry utilizes utilities in `genesis/utils/particle.py`, supporting random sampling (`trimesh_to_particles_simple`) and physics-based sampling (`trimesh_to_particles_pbs` based on Kugelstadt et al. [2021]) [genesis/utils/particle.py:48-165]().

Sources: [genesis/engine/entities/emitter.py:10-174](), [genesis/utils/particle.py:32-165]()

---

## Comparison Table

| Feature                 | SPH                                   | PBD                                   | SF (Stable Fluids)                    |
|-------------------------|---------------------------------------|---------------------------------------|---------------------------------------|
| Approach                | Force-based Lagrangian                | Position-based constraints            | Eulerian Grid                         |
| Incompressibility       | WCSPH / DFSPH                         | Density constraints                   | Pressure Projection (Jacobi)          |
| Target Domain           | Fluids                                | Cloth, Elastics, Liquids              | Smoke, Gaseous Media                  |
| Typical Timestep        | 1e-3 to 1e-2 s                        | 1e-3 to 5e-3 s                        | 1e-2 s                                |

Sources: [genesis/engine/solvers/sph_solver.py](), [genesis/engine/solvers/pbd_solver.py](), [genesis/engine/solvers/sf_solver.py]()

---

# Page: Material Systems

# Material Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/sensors/depth_camera_custom_vverts.py
- genesis/engine/couplers/ipc_coupler/coupler.py
- genesis/engine/couplers/ipc_coupler/data.py
- genesis/engine/couplers/ipc_coupler/utils.py
- genesis/engine/materials/PBD/cloth.py
- genesis/engine/materials/PBD/elastic.py
- genesis/engine/materials/base.py
- genesis/engine/materials/hybrid.py
- genesis/engine/materials/kinematic.py
- genesis/engine/materials/rigid.py

</details>



## Purpose and Scope

The Material System in Genesis defines the physical properties and behaviors associated with simulated entities. Each material specifies parameters relevant to its physics domain and binds to a corresponding solver, such as Rigid, FEM (Finite Element Method), MPM (Material Point Method), SPH (Smoothed Particle Hydrodynamics), PBD (Position-Based Dynamics), or hybrid frameworks. This modular approach allows entities in Genesis to exhibit distinct physical characteristics like elasticity, plasticity, viscosity, or actuation based on their assigned material.

Materials not only provide physical parameters but also define key computational behaviors (e.g., stress update rules, energy computations) via solver-specific interfaces and callbacks. These properties are critical for accurate simulations across various physics domains supported by Genesis.

Sources:
- [genesis/engine/materials/base.py:13-22]()
- [genesis/engine/materials/rigid.py:16-25]()

---

## Material Organization and Hierarchy

Materials in Genesis are organized by their solver domain under the `gs.materials` namespace following the convention:

```
gs.materials.<SolverType>.<MaterialName>
```

### Material-to-Solver Mapping

```mermaid
graph TB
    subgraph "Material Namespace"
        Materials["gs.materials"]
        
        MPMMaterials["gs.materials.MPM"]
        FEMMaterials["gs.materials.FEM"]
        SPHMaterials["gs.materials.SPH"]
        PBDMaterials["gs.materials.PBD"]
        RigidMaterials["gs.materials.Rigid"]
    end
    
    subgraph "Material Types"
        MPMElastic["Elastic<br/>(E, nu, rho)"]
        MPMSnow["Snow<br/>(E, nu, rho)"]
        MPMSand["Sand<br/>(E, nu, rho)"]
        MPMLiquid["Liquid<br/>(rho, gamma)"]
        MPMMuscle["Muscle<br/>(E, nu, rho)"]
        MPMElastoPlastic["ElastoPlastic<br/>(E, nu, rho)"]
        
        FEMElastic["Elastic<br/>(E, nu, rho)"]
        FEMMuscle["Muscle<br/>(E, nu, rho)"]
        FEMCloth["Cloth<br/>(stretch, bending)"]
        
        SPHLiquid["Liquid<br/>(rho, stiffness, mu, gamma)"]
        
        PBDCloth["Cloth<br/>(compliance, relaxation)"]
        PBDElastic["Elastic<br/>(volume_compliance)"]
        PBDLiquid["Liquid<br/>(density_relaxation)"]
        PBDParticle["Particle<br/>(no physics)"]
        
        RigidDefault["Rigid<br/>(mass, inertia, friction)"]
    end
    
    subgraph "Physics Solvers"
        MPMSolver["MPMSolver"]
        FEMSolver["FEMSolver"]
        SPHSolver["SPHSolver"]
        PBDSolver["PBDSolver"]
        RigidSolver["RigidSolver"]
    end
    
    Materials --> MPMMaterials
    Materials --> FEMMaterials
    Materials --> SPHMaterials
    Materials --> PBDMaterials
    Materials --> RigidMaterials
    
    MPMMaterials --> MPMElastic
    MPMMaterials --> MPMSnow
    MPMMaterials --> MPMSand
    MPMMaterials --> MPMLiquid
    MPMMaterials --> MPMMuscle
    MPMMaterials --> MPMElastoPlastic
    
    FEMMaterials --> FEMElastic
    FEMMaterials --> FEMMuscle
    FEMMaterials --> FEMCloth
    
    SPHMaterials --> SPHLiquid
    
    PBDMaterials --> PBDCloth
    PBDMaterials --> PBDElastic
    PBDMaterials --> PBDLiquid
    PBDMaterials --> PBDParticle
    
    RigidMaterials --> RigidDefault
    
    MPMElastic -.-> MPMSolver
    MPMSnow -.-> MPMSolver
    MPMSand -.-> MPMSolver
    MPMLiquid -.-> MPMSolver
    MPMMuscle -.-> MPMSolver
    MPMElastoPlastic -.-> MPMSolver
    
    FEMElastic -.-> FEMSolver
    FEMMuscle -.-> FEMSolver
    FEMCloth -.-> FEMSolver
    
    SPHLiquid -.-> SPHSolver
    
    PBDCloth -.-> PBDSolver
    PBDElastic -.-> PBDSolver
    PBDLiquid -.-> PBDSolver
    PBDParticle -.-> PBDSolver
    
    RigidDefault -.-> RigidSolver
```

Sources:
- [genesis/engine/materials/rigid.py:16-89]()
- [genesis/engine/materials/PBD/cloth.py:11-34]()
- [genesis/engine/materials/PBD/elastic.py:11-35]()

---

## Material Classes and Code Entity Space

To bridge natural language descriptions with code entities, the diagram below maps concrete class implementations and functions within the codebase to their respective domains.

```mermaid
graph TB
    subgraph "Code Entity Space"
        BaseMat["Material<br/>(genesis/engine/materials/base.py)"]
        RigidMat["Rigid<br/>(genesis/engine/materials/rigid.py)"]
        KinematicMat["Kinematic<br/>(genesis/engine/materials/kinematic.py)"]
        HybridMat["Hybrid<br/>(genesis/engine/materials/hybrid.py)"]
        PBDCloth["PBD.Cloth<br/>(genesis/engine/materials/PBD/cloth.py)"]
        PBDElastic["PBD.Elastic<br/>(genesis/engine/materials/PBD/elastic.py)"]
    end

    BaseMat --> RigidMat
    BaseMat --> KinematicMat
    BaseMat --> HybridMat
    BaseMat --> PBDCloth
    BaseMat --> PBDElastic
```

Sources:
- [genesis/engine/materials/base.py:13-22]()
- [genesis/engine/materials/rigid.py:16-110]()
- [genesis/engine/materials/kinematic.py:4-18]()
- [genesis/engine/materials/hybrid.py:13-47]()
- [genesis/engine/materials/PBD/cloth.py:11-43]()
- [genesis/engine/materials/PBD/elastic.py:11-45]()

---

## Material Properties and Implementation Details

### Rigid Materials
The `Rigid` class (`genesis.engine.materials.rigid.Rigid`) inherits from `Kinematic` and configures parameters for rigid body simulation, including density (`rho`), surface friction, torsional/rolling friction, signed distance field (SDF) generation options, gravity compensation, and multi-solver coupling parameters (`coup_type`, `coup_friction`, `coup_softness`) [genesis/engine/materials/rigid.py:16-110]().

- **`rho`**: Material density used for mass estimation when not specified by geometry. Defaults depend on MuJoCo compatibility modes [genesis/engine/materials/rigid.py:29-33]().
- **`coup_type`**: Specifies the coupling mode used by the IPC coupler (`'two_way_soft_constraint'`, `'external_articulation'`, or `'ipc_only'`) [genesis/engine/materials/rigid.py:13-14,62-72]().

Sources:
- [genesis/engine/materials/rigid.py:16-110]()

### PBD Materials
PBD materials include `Cloth` and `Elastic` volumetric materials [genesis/engine/materials/PBD/cloth.py:11-43](), [genesis/engine/materials/PBD/elastic.py:11-45]().
- **`Cloth`**: Defines 2D area density (`rho` in kg/m²), friction coefficients, stretch/bending compliance, and relaxation parameters [genesis/engine/materials/PBD/cloth.py:11-43]().
- **`Elastic`**: Defines 3D volumetric density (`rho` in kg/m³), friction, and compliance/relaxation factors for stretch, bending, and volume conservation [genesis/engine/materials/PBD/elastic.py:11-45]().

Sources:
- [genesis/engine/materials/PBD/cloth.py:11-43]()
- [genesis/engine/materials/PBD/elastic.py:11-45]()

### Kinematic and Hybrid Materials

- **`Kinematic`**: Visualization-only material for ghost or reference entities. Kinematic entities are rendered but do not participate in physics solvers or collision detection unless `use_visual_raycasting` is enabled [genesis/engine/materials/kinematic.py:4-18](), as shown in custom raycasting and sensor workflows [examples/sensors/depth_camera_custom_vverts.py:70-77]().
- **`Hybrid`**: Combines soft skin actuated by an inner rigid skeleton, supporting parameters like `damping`, `thickness`, and coupling coefficients [genesis/engine/materials/hybrid.py:13-47]().

Sources:
- [genesis/engine/materials/kinematic.py:4-18]()
- [genesis/engine/materials/hybrid.py:13-47]()
- [examples/sensors/depth_camera_custom_vverts.py:70-77]()

---

## Material Registration and Data Flow

```mermaid
sequenceDiagram
    participant User as User
    participant Scene as Scene
    participant Solver as Physics Solver
    participant Material as Material Class

    User->>Scene: add_entity(morph, material, surface)
    Scene->>Solver: add_entity(material)
    Solver->>Material: model_post_init(context)
    Material->>Solver: assign _idx & callbacks
    Solver->>Solver: register material in internal arrays
```

Sources:
- [genesis/engine/materials/rigid.py:126-128]()
- [genesis/engine/materials/base.py:13-22]()

---

# Page: Differentiable Physics and Gradients

# Differentiable Physics and Gradients

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/deformable/differentiable_push.py
- genesis/engine/solvers/rigid/constraint/backward.py
- genesis/grad/bridge.py
- tests/grad/conftest.py
- tests/grad/test_hybrid_push.py
- tests/grad/test_rigid_collision.py
- tests/grad/test_rigid_constraints.py
- tests/grad/test_rigid_dynamics.py
- tests/grad/test_rigid_optim.py
- tests/grad/utils.py

</details>



## Purpose and Scope
This page documents the differentiable physics engine infrastructure in Genesis, focusing on end-to-end gradient computation for optimization workflows across rigid, deformable, and hybrid domains. It covers the PyTorch autograd bridge (`RolloutGraph`, `OperationNode`), backward pass execution models, adjoint solves for constrained rigid systems (`func_solve_adjoint_u_cg_batch`, `kernel_solve_adjoint_u`), manual reverse-mode gradient kernels, collision/constraint differentiation (`test_rigid_collision.py`, `test_rigid_constraints.py`), and the gradient validation test suite (`assert_grad_matches_fd`).

---

## 1. Autograd Bridge and Rollout Graph Architecture
Genesis integrates physical simulations directly into PyTorch's autograd engine via `[genesis/grad/bridge.py]`. Operations performed on the scene state are recorded as nodes in a computation graph (`RolloutGraph`) where each operation takes a state handle and returns the next state handle [genesis/grad/bridge.py:47-75]().

The `OperationNode` class inherits from `torch.autograd.Function`, wrapping forward execution and reverse-mode adjoint propagation [genesis/grad/bridge.py:63-96](). The `RolloutGraph` class manages state handles, model handles, and recorder streams during rollouts [genesis/grad/bridge.py:98-142]().

```mermaid
graph TD
  UserScript["UserScript"] -->|CallStep| RolloutGraph["RolloutGraph"]
  RolloutGraph -->|RecordOperation| OperationNode["OperationNode"]
  OperationNode -->|ExecuteForward| ForwardOp["Operation.forward"]
  OperationNode -->|ExecuteBackward| BackwardOp["Operation.backward"]

  subgraph "Code Entities"
    RolloutGraph
    OperationNode
    Operation
  end
```
Sources: `[genesis/grad/bridge.py:47-142]()`

---

## 2. Backward Pass Architecture and State Caching
During forward rollouts in differentiable mode (`requires_grad=True`), intermediate states required for backward passes are cached. When a backward pass is triggered, the simulation replays or loads cached states to evaluate gradients correctly.

The testing infrastructure ensures that array overwrites during forward passes are properly tracked and saved by `LaunchRecorder` in `[tests/grad/conftest.py:step_overwrites]()` [tests/grad/conftest.py:16-112](). This guarantees that multi-step rollouts and optimization loops maintain exact gradient fidelity.

```mermaid
graph TD
  ForwardRollout["ForwardRollout"] -->|RecordLaunches| LaunchRecorder["LaunchRecorder"]
  LaunchRecorder -->|CheckOverwrites| StepOverwrites["step_overwrites"]
  StepOverwrites -->|ValidateCache| BackwardPass["RolloutGraph.backward"]

  subgraph "Code Entities"
    LaunchRecorder
    step_overwrites
  end
```
Sources: `[tests/grad/conftest.py:16-112]()`

---

## 3. Adjoint Solves and Constraint Gradients
When constraints such as joint limits, contact forces, or friction losses are active, standard backpropagation fails due to non-differentiable active-set switches. Genesis resolves this using the implicit function theorem and adjoint vector methods defined in `[genesis/engine/solvers/rigid/constraint/backward.py]` [genesis/engine/solvers/rigid/constraint/backward.py:1-123]().

The system solves the linear system $A u = g$ for the adjoint vector $u$, where $A = M + J^T \text{diag}(D) J$ is the primal Hessian on the active constraint set, $M$ is the mass matrix, $J$ is the constraint Jacobian, and $g = \frac{\partial L}{\partial \ddot{q}}$ [genesis/engine/solvers/rigid/constraint/backward.py:11-123](). Matrix-vector products $Ap$ are computed implicitly via `[genesis/engine/solvers/rigid/constraint/backward.py:func_matvec_Ap]()` [genesis/engine/solvers/rigid/constraint/backward.py:11-48](). Conjugate Gradient (CG) solves are performed in `[genesis/engine/solvers/rigid/constraint/backward.py:func_solve_adjoint_u_cg_batch]()` or via precomputed Cholesky factor re-use in `[genesis/engine/solvers/rigid/constraint/backward.py:kernel_solve_adjoint_u]()` [genesis/engine/solvers/rigid/constraint/backward.py:51-150]().

```mermaid
graph TD
  UpstreamSeed["dL_dqacc"] -->|SeedCG| SolveCG["func_solve_adjoint_u_cg_batch"]
  SolveCG -->|ComputeMatVec| MatVec["func_matvec_Ap"]
  MatVec -->|MassMatrixMultiply| MassMat["rigid_info.mass_mat"]
  MatVec -->|JacobianMultiply| JacMat["constraint_state.jac"]
  MatVec -->|UpdateAdjoint| AdjointVec["bw_u"]

  subgraph "Code Entities"
    SolveCG
    MatVec
  end
```
Sources: `[genesis/engine/solvers/rigid/constraint/backward.py:11-150]()`

---

## 4. Differentiable Collision Detection and Constraints
Collision processing and constraint resolution integrate with the gradient pipeline by assembling active constraint rows. As validated in `[tests/grad/test_rigid_constraints.py]()`, contact constraints, joint limits (`test_joint_limit_grad_matches_fd`), friction losses (`test_frictionloss_grad_matches_fd`), and equality constraints are fully differentiated [tests/grad/test_rigid_constraints.py:15-186](). Similarly, collision contact forces are verified against finite differences in `[tests/grad/test_rigid_collision.py]()` [tests/grad/test_rigid_collision.py:15-160]().

When constraints transition between active and inactive states, the adjoint method ensures that inactive paths inject no spurious gradients, preserving mathematical consistency with finite-difference approximations [tests/grad/test_rigid_constraints.py:71-97]().

Sources: `[tests/grad/test_rigid_constraints.py:15-186]`, `[tests/grad/test_rigid_collision.py:15-160]()`

---

## 5. Gradient Test Suite and Optimization Workflows
Genesis includes a comprehensive gradient test suite comparing analytic reverse-mode gradients against central finite differences (FD) via `[tests/grad/utils.py:assert_grad_matches_fd]()` and `[tests/grad/utils.py:make_diff_scene_pair]()` [tests/grad/utils.py:20-134](). Hybrid multi-solver coupling gradients (e.g., MPM-rigid pushing) are tested in `[tests/grad/test_hybrid_push.py]()` [tests/grad/test_hybrid_push.py:14-183]().

Optimization workflows such as trajectory recovery and goal pose optimization are validated in `[tests/grad/test_rigid_optim.py]()`. For instance, `test_reference_trajectory_recovery_converges` optimizes initial velocities or per-step control forces using `torch.optim.Adam` to match a reference rollout [tests/grad/test_rigid_optim.py:16-84]().

```mermaid
graph TD
  TestStart["test_reference_trajectory_recovery_converges"] -->|ForwardRollout| OptScene["scene_opt"]
  OptScene -->|ComputeLoss| LossCalc["loss_per_env"]
  LossCalc -->|BackwardPass| TorchGrad["loss.backward"]
  TorchGrad -->|OptimizerStep| AdamStep["torch.optim.Adam"]
  AdamStep -->|UpdateParameters| OptScene

  subgraph "Code Entities"
    OptScene
    AdamStep
  end
```
Sources: `[tests/grad/test_rigid_optim.py:16-84]`, `[tests/grad/utils.py:20-134]()`

---

# Page: Entity System

# Entity System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/entities/base_entity.py

</details>



## Purpose and Scope
The Entity System provides the primary architectural interface for representing physical objects—such as articulated robots, rigid bodies, deformable solids, particles, fluids, and static tools—within Genesis. An entity encapsulates geometry, material properties, visual appearance, and solver-specific state. This parent page provides an overview of how entities are structured (`genesis/engine/entities/base_entity.py:28-56]`), how geometries and assets are defined and loaded, and how states are queried and controlled. For deep technical details, refer to the child pages:
- [Entity Architecture and Types](#4.1)
- [Morphs and Geometry Definition](#4.2)
- [Asset Loading and Parsing](#4.3)
- [State Queries and Control](#4.4)

Sources: [genesis/engine/entities/base_entity.py:27-56]()

## Entity Architecture and Types
Genesis routes entity creation through `Scene.add_entity()`, dispatching to specific physics solvers based on the supplied `Material` [genesis/engine/entities/base_entity.py:32-55](). Each material type maps to a corresponding entity class managed by its respective solver (e.g., `RigidEntity` via `RigidSolver`, `FEMEntity` via `FEMSolver`).

**Diagram: Entity Routing and Class Hierarchy**
```mermaid
graph TB
    subgraph "EntityCreation"
        A["Scene.add_entity"] --> B["Entity.__init__"]
        B --> C["RigidEntity"]
    end
    subgraph "SolverMapping"
        E["RigidMaterial"] --> F["RigidSolver"]
        G["FEMMaterial"] --> H["FEMSolver"]
    end
    C -.-> E
    C -.-> G
```
Sources: [genesis/engine/entities/base_entity.py:27-56]()

For a comprehensive breakdown of entity hierarchies, component structures (`Links`, `Geoms`, `Joints`), heterogeneous variants, and lifecycles, see [Entity Architecture and Types](#4.1).

## Morphs and Geometry Definition
The `Morph` base class and its subclasses define the initial geometry, position, orientation, and offsets of an entity independently of backend solver choices [genesis/options/morphs.py:70-116](). Morphs encapsulate shape primitives (boxes, spheres, cylinders, planes), volumetric meshes, terrain generators, and file-based descriptions.

Underneath the morph layer, Genesis uses the `Mesh` class to wrap `trimesh.Trimesh` objects, handling operations like convexification, decimation, watertightening, and SDF caching [genesis/engine/mesh.py:31-72]().

**Diagram: Morph and Mesh Pipeline**
```mermaid
graph LR
    M["Morph"] --> N["Mesh"]
    N --> O["trimesh.Trimesh"]
    N --> P["convexify"]
    N --> Q["watertighten"]
    N --> R["decimate"]
```
Sources: [genesis/options/morphs.py:70-116](), [genesis/engine/mesh.py:31-72]()

For detailed documentation on primitive generation, mesh processing, and terrain options, see [Morphs and Geometry Definition](#4.2).

## Asset Loading and Parsing
Genesis supports loading complex multi-body systems and assets from standard file formats including URDF, MJCF (MuJoCo), USD, glTF, and raw mesh files. The asset pipeline parses hierarchy descriptions, resolves inertial properties, handles mesh conversions, and initializes link-joint trees.

For details on the asset loading workflows, parsers, and conversion utilities, see [Asset Loading and Parsing](#4.3).

Sources: [genesis/options/morphs.py:2-6]()

## State Queries and Control
Entities provide uniform interfaces to query spatial states (positions, quaternions, velocities) and configuration coordinates (`get_qpos()`, `get_qvel()`) across batched parallel environments. Control inputs (such as position, velocity, and force commands) are tracked using a decorator-based tape mechanism (`@tracked`) to support differentiable physics and gradient computations.

**Diagram: State Query and Control Flow**
```mermaid
graph TB
    S["Entity State Methods"] --> T["get_pos / get_quat"]
    S --> U["get_vel / get_ang"]
    V["Control Inputs"] --> W["tracked"]
    W --> X["_update_tgt"]
    X --> Y["RigidSolver"]
```
Sources: [genesis/engine/entities/base_entity.py:144-168]()

For complete documentation on querying states, contact info, control application, and domain randomization, see [State Queries and Control](#4.4).

---

# Page: Entity Architecture and Types

# Entity Architecture and Types

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/entities/rigid_entity/drone_entity.py
- genesis/engine/entities/rigid_entity/inertial.py
- genesis/engine/entities/rigid_entity/rigid_entity.py
- genesis/engine/entities/rigid_entity/rigid_equality.py
- genesis/engine/entities/rigid_entity/rigid_geom.py
- genesis/engine/entities/rigid_entity/rigid_joint.py
- genesis/engine/entities/rigid_entity/rigid_link.py

</details>



This page documents the entity system in Genesis, which provides the high-level representation of physical objects in a scene. Entities are the primary interface for users to create and interact with simulated objects, ranging from rigid robots and drones to deformable materials, fluids, and hybrid systems.

For information about the underlying physics solvers that entities interact with, see [Physics Solvers](#3). For details on how entities are created from file formats and geometric primitives, see [Morphs and Geometry Definition](#4.2) and [Asset Loading and Parsing](#4.3). For querying and controlling entity state at runtime, see [State Queries and Control](#4.4).

## Purpose and Scope

The entity architecture serves as the **abstraction layer** between user-facing scene objects and the underlying solver-specific data structures. An entity encapsulates:

- **Geometric representation** (collision and visual meshes)
- **Physical properties** (material, mass, inertia)
- **Structural hierarchy** (links, joints, degrees of freedom)
- **State management** (position, velocity, applied forces)

This document covers the entity type hierarchy, creation and routing logic, internal component structure, specialized entity types (such as `DroneEntity`), and lifecycle management.

Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:70-76](), [genesis/engine/entities/rigid_entity/drone_entity.py:9-121]()

## Entity Hierarchy and Types

Genesis supports multiple entity types, each corresponding to a specific physics domain and material type. The routing from user-specified materials to entity types occurs during entity creation and simulator binding.

### Entity Type Mapping

```mermaid
graph TB
    subgraph "UserAPI"
        AddEntity["Scene._add_entity(morph, material, surface)"]
    end
    
    subgraph "SimulatorRouter"
        Router["Simulator._add_entity()"]
    end
    
    subgraph "MaterialTypes"
        RigidMat["gs.materials.Rigid"]
        KinematicMat["gs.materials.Kinematic"]
        MPMMat["gs.materials.MPM.Base"]
        PBDMat["gs.materials.PBD.Base"]
        HybridMat["gs.materials.Hybrid"]
    end
    
    subgraph "EntityTypes"
        RigidEntity["RigidEntity"]
        KinematicEntity["KinematicEntity"]
        MPMEntity["MPMEntity"]
        PBDEntity["PBDEntity"]
        HybridEntity["HybridEntity"]
    end
    
    AddEntity --> Router
    Router --> RigidMat
    Router --> KinematicMat
    Router --> MPMMat
    Router --> PBDMat
    Router --> HybridMat
    
    RigidMat --> RigidEntity
    KinematicMat --> KinematicEntity
    MPMMat --> MPMEntity
    PBDMat --> PBDEntity
    HybridMat --> HybridEntity
    
    subgraph "Solvers"
        RigidSolver["RigidSolver"]
        KinematicSolver["KinematicSolver"]
        MPMSolver["MPMSolver"]
        PBDSolver["PBDSolver"]
    end
    
    RigidEntity -.managed by.-> RigidSolver
    KinematicEntity -.managed by.-> KinematicSolver
    MPMEntity -.managed by.-> MPMSolver
    PBDEntity -.managed by.-> PBDSolver
```
Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:34-76](), [genesis/engine/entities/rigid_entity/drone_entity.py:9-121]()

### Entity Type Characteristics

| Entity Type | Physics Domain | Key Features |
|-------------|---------------|--------------|
| `RigidEntity` | Rigid body dynamics | Links, joints, collision geoms, forward kinematics, full dynamics [genesis/engine/entities/rigid_entity/rigid_entity.py:34-76]() |
| `KinematicEntity` | Kinematic | Visualization-only, no dynamics, supports FK/IK [genesis/engine/entities/rigid_entity/rigid_entity.py:34-40]() |
| `DroneEntity` | Specialized Rigid | Inherits from `RigidEntity`, propeller RPM control, rotor thrust/moment computation, propeller visual animation [genesis/engine/entities/rigid_entity/drone_entity.py:9-121]() |
| `FEMEntity` | Deformable solids | Tetrahedral elements, implicit/explicit integration, vertex constraints |
| `MPMEntity` | Continuum materials | Particle-grid hybrid, material point method |
| `PBDEntity` | Soft constraints | Cloth, ropes, particles (Position-based dynamics) |
| `HybridEntity` | Rigid + soft coupling | Combines rigid core with MPM outer layer |

Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:34-76](), [genesis/engine/entities/rigid_entity/drone_entity.py:9-121]()

## RigidEntity and Specialized Rigid Entities

The base class for articulated rigid systems is `KinematicEntity`, which manages morphology, forward kinematics, Jacobians, and indices within the solver [genesis/engine/entities/rigid_entity/rigid_entity.py:34-76](). `RigidEntity` inherits from `KinematicEntity` as a type marker for physics-enabled entities [genesis/engine/entities/rigid_entity/rigid_entity.py:34-40]().

### DroneEntity: Aerial Simulation Support

`DroneEntity` subclasses `RigidEntity` to specialize in multirotor drone simulation [genesis/engine/entities/rigid_entity/drone_entity.py:9-12](). 

- **Propeller Tracking:** Identifies propeller links and visual geometries from its morphology descriptor (`DroneEntityDescription`) [genesis/engine/entities/rigid_entity/drone_entity.py:12-32]().
- **RPM Control & Thrust/Moment:** Exposes `set_propellers_rpm()` to set individual rotor speeds per environment step and delegates aerodynamic thrust/moment computations to the solver via `solver.set_drone_rpm()` [genesis/engine/entities/rigid_entity/drone_entity.py:40-76]().
- **Visual Animation:** Updates propeller visual geometry rotations via `update_propeller_vgeoms()` based on integrated revolution counts (`_propellers_revs`) [genesis/engine/entities/rigid_entity/drone_entity.py:77-87]().

Sources: [genesis/engine/entities/rigid_entity/drone_entity.py:9-121]()

## Internal Components of Rigid Entities

### Component Hierarchy

```mermaid
graph TD
    RigidEntity["RigidEntity<br/>(genesis/engine/entities/rigid_entity/rigid_entity.py)"]
    KinematicEntity["KinematicEntity<br/>(genesis/engine/entities/rigid_entity/rigid_entity.py)"]
    DroneEntity["DroneEntity<br/>(genesis/engine/entities/rigid_entity/drone_entity.py)"]
    RigidLink["KinematicLink / RigidLink<br/>(genesis/engine/entities/rigid_entity/rigid_link.py)"]
    RigidJoint["RigidJoint<br/>(genesis/engine/entities/rigid_entity/rigid_joint.py)"]
    RigidGeom["RigidGeom<br/>(genesis/engine/entities/rigid_entity/rigid_geom.py)"]
    RigidVisGeom["RigidVisGeom<br/>(genesis/engine/entities/rigid_entity/rigid_geom.py)"]
    RigidEquality["RigidEquality<br/>(genesis/engine/entities/rigid_entity/rigid_equality.py)"]
    Mesh["Mesh<br/>(genesis/engine/mesh.py)"]

    KinematicEntity -- "subclassed by" --> RigidEntity
    RigidEntity -- "subclassed by" --> DroneEntity
    RigidEntity -- "contains _links" --> RigidLink
    RigidEntity -- "contains _joints" --> RigidJoint
    RigidEntity -- "contains _equalities" --> RigidEquality
    RigidLink -- "contains _geoms" --> RigidGeom
    RigidLink -- "contains _vgeoms" --> RigidVisGeom
    RigidGeom -- "references mesh" --> Mesh
    RigidVisGeom -- "references mesh" --> Mesh

    subgraph "KinematicEntity Attributes"
        KE_idx_in_solver["_idx_in_solver"]
        KE_link_start["_link_start"]
        KE_joint_start["_joint_start"]
        KE_q_start["_q_start"]
        KE_dof_start["_dof_start"]
    end

    subgraph "DroneEntity Attributes"
        DE_n_propellers["_n_propellers"]
        DE_propellers_link_idx["_propellers_link_idx"]
        DE_propellers_spin["_propellers_spin"]
    end

    subgraph "RigidLink Attributes"
        RL_vgeoms["_vgeoms"]
        RL_variant_vgeom_ranges["_variant_vgeom_ranges"]
    end

    subgraph "RigidJoint Attributes"
        RJ_type["type"]
        RJ_dof_start["dof_start"]
        RJ_link_idx["_link_idx"]
    end

    subgraph "RigidGeom Attributes"
        RG_is_convex["_is_convex"]
        RG_active_envs_mask["active_envs_mask"]
    end

    KinematicEntity --> KE_idx_in_solver
    KinematicEntity --> KE_link_start
    KinematicEntity --> KE_joint_start
    KinematicEntity --> KE_q_start
    KinematicEntity --> KE_dof_start

    DroneEntity --> DE_n_propellers
    DroneEntity --> DE_propellers_link_idx
    DroneEntity --> DE_propellers_spin

    RigidLink --> RL_vgeoms
    RigidLink --> RL_variant_vgeom_ranges

    RigidJoint --> RJ_type
    RigidJoint --> RJ_dof_start
    RigidJoint --> RJ_link_idx

    RigidGeom --> RG_is_convex
    RigidGeom --> RG_active_envs_mask
```
Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:34-125](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-76](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-73](), [genesis/engine/entities/rigid_entity/rigid_joint.py:12-27](), [genesis/engine/entities/rigid_entity/drone_entity.py:9-121]()

### KinematicLink and RigidLink: The Rigid Body Unit

`KinematicLink` (and `RigidLink`) represents a single rigid body within an entity [genesis/engine/entities/rigid_entity/rigid_link.py:23-27]().

- **Fixed/Movable State:** Evaluates `_is_fixed` by traversing ancestor joints to determine whether geometry vertices are batched and updated per step or computed once at build time [genesis/engine/entities/rigid_entity/rigid_link.py:51-64]().
- **State Queries:** Exposes runtime functions such as `get_pos()`, `get_quat()`, `get_vel()`, and `get_ang()` with support for relative or world reference frames [genesis/engine/entities/rigid_entity/rigid_link.py:104-160]().

Sources: [genesis/engine/entities/rigid_entity/rigid_link.py:23-160]()

### RigidJoint: Connecting Links

`RigidJoint` defines the joints connecting child links to their parent links [genesis/engine/entities/rigid_entity/rigid_joint.py:12-15]().

- **Indexing & Transmission:** Tracks global and local indices, generalized coordinates (`_q_start`), and degrees of freedom (`_dof_start`) [genesis/engine/entities/rigid_entity/rigid_joint.py:17-26]().
- **Anchor Properties:** Provides `get_anchor_pos()` and `get_anchor_axis()` to evaluate transmission output coordinates in world space [genesis/engine/entities/rigid_entity/rigid_joint.py:67-86]().

Sources: [genesis/engine/entities/rigid_entity/rigid_joint.py:12-86]()

### RigidEquality: Equality Constraints

`RigidEquality` manages equality constraints (such as weld, joint coupling, or tendon-like constraints) between joints or links [genesis/engine/entities/rigid_entity/rigid_equality.py:6-12]().

- **Object References:** Tracks `_eq_obj1id` and `_eq_obj2id` [genesis/engine/entities/rigid_entity/rigid_equality.py:19-21]().
- **Solver Parameterization:** Supports setting and retrieving constraint solver parameters (`sol_params`) [genesis/engine/entities/rigid_entity/rigid_equality.py:26-41]().

Sources: [genesis/engine/entities/rigid_entity/rigid_equality.py:6-41]()

### RigidGeom: Collision Geometry

`RigidGeom` serves as the building block for collision detection and distance queries [genesis/engine/entities/rigid_entity/rigid_geom.py:29-33]().

- **Inertia and SDFs:** Computes analytic or mesh-based local inertial properties and Signed Distance Fields (`sdf_trimesh`) [genesis/engine/entities/rigid_entity/rigid_geom.py:108-126]().
- **Heterogeneous Masking:** Supports environment-specific activation masks (`active_envs_mask`) [genesis/engine/entities/rigid_entity/rigid_geom.py:66-68]().

Sources: [genesis/engine/entities/rigid_entity/rigid_geom.py:29-126]()

### Inertial Properties Composition

Link inertia is computed via `get_local_inertial_from_geom()` and composed across multiple geometries using `compose_inertial_properties()` with the parallel axis theorem [genesis/engine/entities/rigid_entity/inertial.py:26-122]().

Sources: [genesis/engine/entities/rigid_entity/inertial.py:26-122]()

## Particle, Deformable, and Hybrid Entities

Particle and continuum entities represent soft bodies, fluids, and deformable solids:

- **MPMEntity:** Manages material point method particles, sampling from morphs and binding to grid solvers [genesis/engine/entities/mpm_entity.py:24-111]().
- **PBDEntity:** Implements position-based dynamics entities like cloth and ropes [genesis/engine/entities/pbd_entity.py:11-25]().
- **FEMEntity:** Encapsulates tetrahedral volumetric meshes for elastic and plastic solid deformation.
- **HybridEntity:** Couples rigid cores with outer MPM/particle layers for musculo-skeletal or soft-contact systems [genesis/engine/entities/hybrid_entity.py:30-150]().

Sources: [genesis/engine/entities/mpm_entity.py:24-50](), [genesis/engine/entities/pbd_entity.py:11-25](), [genesis/engine/entities/hybrid_entity.py:30-50]()

## Entity State Queries and Control

Entities expose unified high-level APIs to query state (position, orientation, velocity, forces) and apply control inputs (joint torques, positions, velocities, or drone RPMs) across batched parallel environments through tensor broadcasting and sanitization helpers.

Sources: [genesis/engine/entities/rigid_entity/rigid_link.py:104-160](), [genesis/engine/entities/rigid_entity/drone_entity.py:40-76]()

---

# Page: Morphs and Geometry Definition

# Morphs and Geometry Definition

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/mesh.py
- genesis/ext/isaacgym/terrain_utils.py
- genesis/ext/urdfpy/urdf.py
- genesis/ext/urdfpy/utils.py
- genesis/options/morphs.py
- genesis/utils/mesh.py
- genesis/utils/terrain.py
- tests/rigid/test_terrain.py

</details>



## Purpose and Scope

This document explains the **Morph system** in Genesis, which provides a unified interface for defining geometry and initial pose across all physical entities. Morphs abstract away backend solver differences, enabling the same geometric definition to instantiate rigid bodies, deformable objects, or particle-based systems. This page details primitive shapes, file-based morph parsing (URDF, MJCF, USD, mesh files), procedural terrain generation, the mesh processing pipeline, and on-disk caching mechanisms.

---

## Morph System Architecture

### Class Hierarchy and Core Concepts

The morph system is built upon the base `Morph` class (`genesis/options/morphs.py`), which standardizes initial spatial parameters (`pos`, `quat`/`euler`), coordinate offsets (`offset_pos`, `offset_quat`), and processing flags (`visualization`, `collision`) [genesis/options/morphs.py:70-127](). 

```mermaid
graph TB
    Morph["Morph<br/>genesis/options/morphs.py:70-127"]
    
    subgraph Primitives["Primitive Morph Subsystem"]
        Primitive["Primitive<br/>genesis/options/morphs.py"]
        Box["Box<br/>genesis/options/morphs.py"]
        Cylinder["Cylinder<br/>genesis/options/morphs.py"]
        Sphere["Sphere<br/>genesis/options/morphs.py"]
        Plane["Plane<br/>genesis/options/morphs.py"]
    end
    
    subgraph FileBased["File-Based Morph Subsystem"]
        FileMorph["FileMorph<br/>genesis/options/morphs.py"]
        MeshMorph["Mesh<br/>genesis/options/morphs.py"]
        URDF["URDF<br/>genesis/options/morphs.py"]
        MJCF["MJCF<br/>genesis/options/morphs.py"]
        USD["USD<br/>genesis/options/morphs.py"]
    end
    
    subgraph Special["Specialized Morph Subsystem"]
        Terrain["Terrain<br/>genesis/options/morphs.py"]
        Drone["Drone<br/>genesis/options/morphs.py"]
    end
    
    TetGenMixin["TetGenMixin<br/>genesis/options/morphs.py:50-68"]
    
    Morph --> Primitive
    Morph --> FileMorph
    Morph --> Terrain
    Morph --> Drone
    
    Primitive --> Box
    Primitive --> Cylinder
    Primitive --> Sphere
    Primitive --> Plane
    
    FileMorph --> MeshMorph
    FileMorph --> URDF
    FileMorph --> MJCF
    FileMorph --> USD
    
    TetGenMixin -.mixin.-> Box
    TetGenMixin -.mixin.-> Cylinder
    TetGenMixin -.mixin.-> Sphere
    TetGenMixin -.mixin.-> MeshMorph
```

**Morph Lifecycle and Core Properties**
- `pos` and `quat`/`euler`: Define creation-time world pose. Orientation accepts either explicit quaternions (W-X-Y-Z convention) or extrinsic X-Y-Z Euler angles via model validation [genesis/options/morphs.py:119-157]().
- `offset_pos` and `offset_quat`/`offset_euler`: Compound a local body-frame transformation atop the primary pose, handling up-axis conversions without altering relative pose getters [genesis/options/morphs.py:122-156]().

| Property | Type | Default | Description |
|----------|------|---------|-------------|
| `pos` | `Vec3FType` | `(0.0, 0.0, 0.0)` | Initial position in meters |
| `quat` | `UnitVec4FType` | `None` | Quaternion (W-X-Y-Z) |
| `euler` | `Vec3FType` | `None` | Euler angles in degrees (X-Y-Z) |
| `visualization` | `StrictBool` | `True` | Whether entity is visualized |
| `collision` | `StrictBool` | `True` | Whether entity participates in contact |

Sources: [genesis/options/morphs.py:50-157]()

---

## Primitive Morphs

Primitive morphs define parametric shapes procedurally. They inherit from the `Primitive` options class and map directly to analytic collision primitives in solvers.

- **Box**: Cuboid defined either by `lower`/`upper` bounds or `pos`/`size` [genesis/options/morphs.py:70-127]().
- **Cylinder**: Defined by `radius` and `height`, aligned with the local Z-axis [genesis/options/morphs.py:70-127]().
- **Sphere**: Defined by a scalar `radius` [genesis/options/morphs.py:70-127]().
- **Plane**: Infinite collision plane with a finite visual representation, forcing fixed articulation [genesis/options/morphs.py:70-127]().

Sources: [genesis/options/morphs.py:70-127]()

---

## File-Based Morphs

`FileMorph` serves as the base class for asset-backed entities (`URDF`, `MJCF`, `USD`, and individual `Mesh` files). 

- **Mesh Optimizations**: Exposes flags like `convexify`, `decimate`, and convex decomposition using CoACD [genesis/options/morphs.py]() [genesis/utils/mesh.py:9]().
- **Coordinate Frames**: Automatically checks `file_meshes_are_zup`; if `False`, applies `Y_UP_TRANSFORM` [genesis/options/morphs.py](), [genesis/utils/mesh.py:36-38]().
- **Articulated Parsers**: `URDF` options integrate with `urdfpy` and `genesis.utils.urdf`, supporting fixed-link merging [genesis/options/morphs.py](), [genesis/ext/urdfpy/urdf.py:1-188](). `MJCF` options leverage MuJoCo XML parsing utilities [genesis/options/morphs.py]().

Sources: [genesis/options/morphs.py](), [genesis/utils/mesh.py:36-38](), [genesis/ext/urdfpy/urdf.py:1-188]()

---

## Mesh Processing Pipeline

The mesh pipeline (`genesis/engine/mesh.py` and `genesis/utils/mesh.py`) transforms raw file assets into solver-compatible triangle meshes, volumetric tetrahedral lattices, and Signed Distance Fields (SDFs).

```mermaid
graph TD
    File["AssetFile / Raw Arrays"] --> MorphOpts["FileMorph / Primitive Options<br/>(genesis/options/morphs.py)"]
    MorphOpts --> TrimeshLoad["trimesh.load_mesh() / Parser<br/>(genesis/utils/mesh.py)"]
    TrimeshLoad --> MeshClass["gs.Mesh<br/>(genesis/engine/mesh.py:107-178)"]
    
    subgraph ProcessingOps["Mesh Processing Pipeline (genesis/engine/mesh.py)"]
        MeshClass -- "convexify=True" --> Convexify["Mesh.convexify()<br/>(genesis/engine/mesh.py:107-178)"]
        MeshClass -- "decimate=True" --> Decimate["Mesh.decimate()<br/>(genesis/engine/mesh.py:107-178)"]
        MeshClass -- "watertighten" --> Watertight["Mesh.watertighten()<br/>(genesis/engine/mesh.py:107-178)"]
    end
    
    subgraph DerivedProperties["Derived Geometry & Physics"]
        MeshClass --> Inertial["InertialProperties<br/>(genesis/engine/mesh.py:32-37)"]
        Convexify --> RigidGeom["RigidGeom<br/>(genesis/engine/mesh.py:107-178)"]
        RigidGeom --> WallThick["mu.get_wall_thickness()<br/>(genesis/utils/mesh.py:87-132)"]
        WallThick --> SDFGen["SDF Grid Resolution & Cell Size<br/>(genesis/engine/mesh.py:40-53)"]
    end
```

- **Convex Decomposition & Hulls**: `Mesh.convexify()` converts general triangle soups into convex hulls via `trimesh.convex.convex_hull` [genesis/utils/mesh.py:71-84]().
- **Decimation**: Simplifies geometry via `fast_simplification` while preserving edge topology [genesis/engine/mesh.py:9-13]().
- **Inertial Properties**: The `InertialProperties` named tuple [genesis/engine/mesh.py:32-37]() computes mass, center of mass (`com`), and inertia tensor (`i`) from mesh volume integrals.
- **SDF Generation**: Non-convex rigid geoms calculate characteristic wall thickness using `mu.get_wall_thickness()` [genesis/utils/mesh.py:87-132]() to set anisotropic grid resolution without tunneling [genesis/engine/mesh.py:40-53]().

Sources: [genesis/engine/mesh.py:32-178](), [genesis/utils/mesh.py:9-13](), [genesis/utils/mesh.py:71-132]()

---

## Terrain Definition

The `Terrain` morph configures procedural heightfield generation for reinforcement learning environments [genesis/utils/terrain.py:19-152]().

- **Subterrain Layout**: Organizes environments into an `n_subterrains` grid of configurable `subterrain_types` (e.g., `flat_terrain`, `random_uniform_terrain`, `pyramid_sloped_terrain`, `discrete_obstacles_terrain`, `wave_terrain`, `stairs_terrain`, `stepping_stones_terrain`, `fractal_terrain`) [genesis/utils/terrain.py:24-151](), [genesis/ext/isaacgym/terrain_utils.py:14-40]().
- **Parsing**: `parse_terrain` builds height matrices and caches outputs [genesis/utils/terrain.py:19-152]().

Sources: [genesis/utils/terrain.py:19-152](), [genesis/ext/isaacgym/terrain_utils.py:14-40]()

---

## Caching System

To avoid expensive startup overhead, Genesis caches processed geometric assets on disk.

- **Cache Directories**: Managed via helper functions in `genesis/utils/misc.py` and `genesis/utils/cache.py`:
  - Convex decomposition: `get_cvx_cache()` [genesis/utils/mesh.py:23]()
  - Signed Distance Fields: `get_gsd_path()` [genesis/utils/mesh.py:25]()
  - Watertight wraps & wall thickness: `get_wt_cache()`, `get_wth_cache()` [genesis/utils/mesh.py:26-27]()
- **Versioning**: Caches incorporate version flags and file modification timestamps to invalidate stale entries automatically.

Sources: [genesis/utils/mesh.py:20-29]()

---

# Page: Asset Loading and Parsing

# Asset Loading and Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/contributing/USD_PARSER.md
- examples/usd/import_stage.py
- examples/usd/kitchen.py
- genesis/engine/entities/rigid_entity/description.py
- genesis/options/surfaces.py
- genesis/options/textures.py
- genesis/utils/collision.py
- genesis/utils/gltf.py
- genesis/utils/mjcf.py
- genesis/utils/path_planning.py
- genesis/utils/urdf.py
- genesis/utils/usd/UsdParserSpec.md
- genesis/utils/usd/usd_context.py
- genesis/utils/usd/usd_geometry.py
- genesis/utils/usd/usd_rigid_entity.py
- genesis/utils/usd/usd_stage.py
- genesis/utils/usd/usd_utils.py
- tests/parsers/conftest.py
- tests/parsers/test_mesh.py
- tests/parsers/test_usd.py
- tests/rigid/conftest.py
- tests/rigid/test_api.py
- tests/rigid/test_asset_loading.py
- tests/rigid/test_heterogeneous.py
- tests/rigid/test_kinematics.py

</details>



**Purpose**: Explain the asset pipeline for loading URDF, MJCF, USD, glTF, and mesh files, including parsing, inertial resolution, and conversion processes.

For information about how parsed assets are used to create entities, see [Entity Architecture and Types](#4.1). For details on how geometry is defined through morphs, see [Morphs and Geometry Definition](#4.2).

---

## Overview

Genesis supports loading robot descriptions and geometric assets from multiple file formats. The asset loading pipeline performs several key operations:

1.  **File parsing**: Reading and interpreting external file formats.
2.  **Geometry extraction**: Converting file representations to internal geometry structures.
3.  **Material parsing**: Extracting visual properties, textures, and PBR materials.
4.  **Mesh processing**: Convex decomposition, decimation, tetrahedralization, SDF generation.
5.  **Caching**: Storing processed results to avoid redundant computation.
6.  **Coordinate conversion**: Handling different coordinate system conventions (Y-up vs Z-up).

```mermaid
graph TB
    Files["External Files<br/>URDF, MJCF, USD, Mesh"]
    
    subgraph "File Format Parsers"
        URDFParser["URDF Parser<br/>genesis/utils/urdf.py:parse_urdf"]
        MJCFParser["MJCF Parser<br/>genesis/utils/mjcf.py:build_model"]
        USDParser["USD Parser<br/>genesis/utils/usd/usd_rigid_entity.py:_parse_link"]
        MeshParser["Mesh Parser<br/>trimesh / gltf_utils"]
    end
    
    subgraph "Internal Structures"
        LinkInfo["l_infos<br/>Link data"]
        JointInfo["links_j_infos<br/>Joint data"]
        GeomInfo["links_g_infos<br/>Geometry data"]
    end
    
    Files --> URDFParser
    Files --> MJCFParser
    Files --> USDParser
    Files --> MeshParser
    
    URDFParser --> LinkInfo
    URDFParser --> JointInfo
    URDFParser --> GeomInfo
    MJCFParser --> LinkInfo
    MJCFParser --> JointInfo
    MJCFParser --> GeomInfo
    USDParser --> LinkInfo
    USDParser --> JointInfo
    USDParser --> GeomInfo
```
*Figure 4.3.1: Overview of mapping external file formats to internal link, joint, and geometry structures.*

Sources: [genesis/utils/urdf.py:135-168](), [genesis/utils/mjcf.py:65-102](), [genesis/utils/usd/usd_rigid_entity.py:166-186]()

---

## Supported File Formats

Genesis supports the following asset file formats:

| Format | Extensions | Purpose | Parser Backend |
| :----- | :--------- | :------ | :------------- |
| URDF   | `.urdf`, `.xacro` | Robot descriptions | `urdfpy` + `xacro` [genesis/utils/urdf.py:57-90]() |
| MJCF   | `.xml`     | MuJoCo models | `mujoco` [genesis/utils/mjcf.py:8-10]() |
| USD    | `.usd`, `.usda`, `.usdc`, `.usdz` | Universal Scene Description | `pxr` (OpenUSD) [tests/parsers/conftest.py:20-25]() |
| Mesh   | `.obj`, `.stl`, `.dae` | Triangle meshes | `trimesh` [genesis/utils/urdf.py:6-7]() |
| GLTF   | `.glb`, `.gltf` | 3D scenes with materials | `trimesh` + `pygltflib` [genesis/utils/gltf.py:6-7]() |

Sources: [genesis/utils/urdf.py:57-90](), [genesis/utils/mjcf.py:8-10](), [tests/parsers/conftest.py:20-25](), [genesis/utils/gltf.py:6-7]()

---

## URDF and XACRO Parsing

The URDF parser converts ROS-standard URDF files into Genesis's internal representation. It supports XACRO macro expansion via the `xacro` package.

### XACRO Expansion

The `load_xacro` function [genesis/utils/urdf.py:57-90]() expands macros, properties, and includes in-memory. It resolves all relative mesh filenames to absolute paths before parsing into a `urdfpy.URDF` object.

### URDF Parsing Flow

The `parse_urdf` function [genesis/utils/urdf.py:135-177]() handles the core parsing logic. It first loads the URDF file using `urdfpy.URDF.load()` or `urdfpy.URDF._from_xml()` for inline XML content [genesis/utils/urdf.py:141-149](). If `morph.merge_fixed_links` is enabled, it calls `merge_fixed_links()` to combine links connected by fixed joints [genesis/utils/urdf.py:157-158]().

The function then iterates through the robot's links, extracting link information (`l_info`), joint information (`links_j_infos`), and geometry information (`links_g_infos`) [genesis/utils/urdf.py:160-169](). It also reorders links depth-first via `order_links_depth_first` to ensure contiguous index ranges for subtrees, which is crucial for the mass-matrix factorization in the solver [genesis/utils/urdf.py:93-132]().

```mermaid
graph TD
    A["gs.morphs.URDF"] --> B["parse_urdf() in genesis/utils/urdf.py:135"]
    B --> C["load_xacro() / urdfpy.URDF.load()"]
    C --> D["merge_fixed_links()"]
    D --> E["Extract l_infos, links_j_infos, links_g_infos"]
    E --> F["order_links_depth_first() in genesis/utils/urdf.py:93"]
```
*Figure 4.3.2: URDF and XACRO parsing pipeline execution path.*

Sources: [genesis/utils/urdf.py:57-177](), [genesis/utils/urdf.py:93-132]()

---

## MJCF Parsing Pipeline

Genesis uses MuJoCo's native parser to load MJCF files, then extracts the necessary information into its own data structures.

### MJCF Parsing Flow

The `build_model` function [genesis/utils/mjcf.py:65-119]() is central to MJCF parsing. It handles:
1.  **XML Parsing**: Accepts either a file path or inline XML content [genesis/utils/mjcf.py:72-91](). Detects if the input is a URDF file and wraps it in a `<mujoco>` element [genesis/utils/mjcf.py:96-100]().
2.  **Include Resolution**: Recursively parses and inlines `<include>` tags, rewriting mesh file paths [genesis/utils/mjcf.py:102-119]().
3.  **Ground Plane Exclusion**: Optionally removes ground planes defined directly under `worldbody` [genesis/utils/mjcf.py:120-128]().
4.  **Compiler Options**: Ensures `compiler` options are defined and sets absolute asset search directories (`assetdir`, `meshdir`, `texturedir`) [genesis/utils/mjcf.py:129-136]().
5.  **Default Options**: Sets default constraint solver time constants [genesis/utils/mjcf.py:138-155]().

Sources: [genesis/utils/mjcf.py:65-155]()

---

## USD Parsing Pipeline

Genesis provides advanced support for Universal Scene Description (USD) files, including USDZ decompression and material baking.

### USD Rigid Body Extraction

The parsing of rigid entities from USD involves mapping USD Physics schemas to Genesis structures. The `_parse_link` and related functions in `genesis/utils/usd/usd_rigid_entity.py` orchestrate this process [genesis/utils/usd/usd_rigid_entity.py:166-178](). Joint types and local positions/rotations are extracted using `_detect_generic_joint_type` and `_parse_joint_axis_pos` [genesis/utils/usd/usd_rigid_entity.py:84-164]().

Sources: [genesis/utils/usd/usd_rigid_entity.py:84-178]()

---

## Coordinate System and Scaling

Genesis internally uses a Z-up coordinate system. Assets provided in Y-up (common in GLTF/USD) are transformed during loading.

### Y-Up to Z-Up Conversion

Mesh scale and coordinate conventions are handled through morph parameters such as `file_meshes_are_zup` [tests/parsers/test_mesh.py:30-65](). Isotropic scaling is enforced when attaching meshes to articulated URDF systems, while non-isotropic scaling raises an exception [tests/parsers/test_mesh.py:68-82]().

Sources: [tests/parsers/test_mesh.py:30-82]()

---

## Material and Texture Pipeline

Genesis converts external material definitions (MuJoCo materials, USD Preview Surfaces, GLTF PBR) into a unified `Surface` and `Texture` system [genesis/options/surfaces.py:21-77]().

### Texture and Surface Options

The `Surface` base class encapsulates visual parameters such as color, opacity, roughness, metallic, and emissive properties, supporting shortcut resolution via Pydantic model validators [genesis/options/surfaces.py:21-129](). `ColorTexture` and `ImageTexture` manage single-color and image-map textures respectively [genesis/options/textures.py:58-120]().

Sources: [genesis/options/surfaces.py:21-129](), [genesis/options/textures.py:58-120]()

---

# Page: State Queries and Control

# State Queries and Control

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/rigid/accelerometer_duck.py
- examples/rigid/accelerometer_franka.py
- examples/rigid/control_mesh.py
- examples/rigid/domain_randomization.py
- examples/rigid/set_phys_attr.py
- examples/tutorials/position_control_comparison.py
- genesis/engine/entities/rigid_entity/rigid_entity.py
- genesis/engine/entities/rigid_entity/rigid_geom.py
- genesis/engine/entities/rigid_entity/rigid_link.py

</details>



## Purpose and Scope
This page documents the methods and patterns for querying and controlling simulation state in Genesis. It covers entity-level state access (positions, velocities, orientation, contacts), joint control, particle manipulation, physical attribute randomization for domain randomization, and heterogeneous entity configurations.

---

## Overview and State Architecture

Genesis provides a hierarchical state management system where users can query and control simulation state at multiple levels. The system handles massive parallelism by returning and accepting batched tensors (PyTorch or NumPy) aligned with the environment structure.

Diagram: Architecture Mapping from Natural Language to Code Entities
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        EntityAPI["EntityMethods<br/>'get_pos', 'set_qpos', 'control_dofs_*'"]
        SolverAPI["SolverDirectAccess<br/>'RigidSolver.qpos', 'mpm_solver.particles'"]
    end
    
    subgraph "CodeEntitySpace"
        KinematicEntity["KinematicEntity<br/>genesis/engine/entities/rigid_entity/rigid_entity.py:34"]
        KinematicLink["KinematicLink<br/>genesis/engine/entities/rigid_entity/rigid_link.py:23"]
        RigidGeom["RigidGeom<br/>genesis/engine/entities/rigid_entity/rigid_geom.py:29"]
    end
    
    subgraph "ComputeBackend"
        RigidSolverState["RigidSolverState<br/>qpos, dofs_vel, links_pos, links_quat"]
        DynState["DynState"]
        DynInfo["DynInfo"]
        RigidInfo["RigidInfo"]
        ConstraintState["ConstraintState"]
    end
    
    EntityAPI --> KinematicEntity
    EntityAPI --> KinematicLink
    EntityAPI --> RigidGeom
    
    SolverAPI --> RigidSolverState
    
    KinematicEntity --> RigidSolverState
    KinematicLink --> RigidSolverState
    RigidGeom --> RigidSolverState
    
    RigidSolverState --> DynState
    RigidSolverState --> DynInfo
    RigidSolverState --> RigidInfo
    RigidSolverState --> ConstraintState
```
Sources: `[genesis/engine/entities/rigid_entity/rigid_entity.py:34-74]`, `[genesis/engine/entities/rigid_entity/rigid_link.py:23-75]`, `[genesis/engine/entities/rigid_entity/rigid_geom.py:29-65]()`

---

## Rigid Entity State Queries

Rigid entities provide state query methods at the entity level (entire articulated system), link level (`KinematicLink` / `RigidLink`), and joint level (`RigidJoint`).

### Entity and Link State
The state of a rigid entity is defined by its configuration space (`qpos`) and velocity space (`dofs_velocity`).

```python
# Query base pose for floating or articulated entities
base_pos = robot.get_pos()  # shape: (n_envs, 3)
base_quat = robot.get_quat() # shape: (n_envs, 4)

# Query joint positions and velocities
dofs_pos = robot.get_dofs_position() # shape: (n_envs, n_dofs)
dofs_vel = robot.get_dofs_velocity() # shape: (n_envs, n_dofs)

# Query link-specific data
link = robot.get_link("RR_thigh")
link_mass = link.get_mass()
link_acc = robot.get_links_acc() # shape: (n_envs, n_links, 3)
```

The `KinematicEntity` and `RigidEntity` classes implement getters for base positions and orientations `[genesis/engine/entities/rigid_entity/rigid_entity.py:34-74]()`. Link-level queries such as `get_pos()`, `get_quat()`, `get_vel()`, and `get_ang()` are handled by `KinematicLink` `[genesis/engine/entities/rigid_entity/rigid_link.py:104-160]()`.

Sources: `[genesis/engine/entities/rigid_entity/rigid_entity.py:34-74]`, `[genesis/engine/entities/rigid_entity/rigid_link.py:104-160]()`

---

## Rigid Entity Control

Genesis supports multiple control modes managed through internal solver routines and PD controllers.

### Control Modes and Actuation
| Mode | Function | Description |
| :--- | :--- | :--- |
| **Position** | `control_dofs_position` | Set target DOF positions for PD control. |
| **Velocity** | `control_dofs_velocity` | Set target DOF velocities for PD control. |
| **Force** | `control_dofs_force` | Directly apply generalized forces/torques to DOFs. |
| **Position & Velocity** | `control_dofs_position_velocity` | Set target positions and velocities simultaneously for advanced tracking `[examples/tutorials/position_control_comparison.py:98-102]()`. |

```python
robot.control_dofs_position(target_positions, motors_dof_idx)
robot.control_dofs_velocity(target_velocities, motors_dof_idx)
robot.control_dofs_force(target_forces, motors_dof_idx)
```

Sources: `[examples/rigid/set_phys_attr.py:170-206]`, `[examples/tutorials/position_control_comparison.py:98-102]()`

---

## Physical Attribute Control and Domain Randomization

Domain randomization requires modifying physical parameters (mass, inertia, center of mass, and friction ratios) across parallel environments. To use per-environment attributes, batching options must be enabled during scene creation `[examples/rigid/domain_randomization.py:16-32]()`.

```python
# Enable batching for per-environment physical attributes
rigid_options = gs.options.RigidOptions(
    batch_links_info=True,
    batch_joints_info=True,
    batch_dofs_info=True,
)

# Randomize friction ratios
robot.set_friction_ratio(
    friction_ratio=0.5 + torch.rand(scene.n_envs, robot.n_links),
    links_idx_local=np.arange(0, robot.n_links),
)

# Randomize link masses and COM shifts
robot.set_links_mass(
    robot.get_links_mass() * (0.75 + 0.5 * torch.rand(scene.n_envs, robot.n_links, device=gs.device))
)
robot.set_links_COM(
    com=robot.get_links_COM() + (-0.05 + 0.1 * torch.rand(scene.n_envs, robot.n_links, 3, device=gs.device))
)
```

Sources: `[examples/rigid/domain_randomization.py:16-68]`, `[examples/rigid/set_phys_attr.py:21-31]()`

---

## Implementation Detail: Tracked Inputs

To support differentiable physics and record operations across substeps, Genesis uses tracking and gradient-enabled parameter wrappers on entity control and attribute methods `[genesis/engine/entities/rigid_entity/rigid_entity.py:34-74]()`.

Diagram: Control Input Dispatch and Tracking Flow
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        Call["robot.control_dofs_position()"]
    end

    subgraph "CodeEntitySpace"
        KinematicEntity["KinematicEntity<br/>genesis/engine/entities/rigid_entity/rigid_entity.py:34"]
        RigidLink["KinematicLink<br/>genesis/engine/entities/rigid_entity/rigid_link.py:23"]
    end

    subgraph "ComputeBackend"
        KernelCall["RigidSolverExecution"]
    end

    Call --> KinematicEntity
    KinematicEntity --> RigidLink
    RigidLink --> KernelCall
```
Sources: `[genesis/engine/entities/rigid_entity/rigid_entity.py:34-74]`, `[genesis/engine/entities/rigid_entity/rigid_link.py:23-75]()`

---

## State Query Summary Table

| Level | Query Method | Return Type | Description |
| :--- | :--- | :--- | :--- |
| **Entity** | `get_dofs_position()` | Tensor/Array | Articulated joint positions. |
| **Entity** | `get_dofs_velocity()` | Tensor/Array | Articulated joint velocities. |
| **Link** | `get_pos()` / `get_quat()` | Tensor/Array | Cartesian pose of the link origin `[genesis/engine/entities/rigid_entity/rigid_link.py:105-136]()`. |
| **Link** | `get_vel()` | Tensor/Array | Linear velocity of the link `[genesis/engine/entities/rigid_entity/rigid_link.py:139-156]()`. |
| **Link** | `get_ang()` | Tensor/Array | Angular velocity of the link `[genesis/engine/entities/rigid_entity/rigid_link.py:158-160]()`. |
| **Link** | `get_mass()` | Tensor/Array | Mass of the link. |

Sources: `[genesis/engine/entities/rigid_entity/rigid_entity.py:34-74]`, `[genesis/engine/entities/rigid_entity/rigid_link.py:104-160]()`

---

# Page: Visualization System

# Visualization System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/ext/pyrender/offscreen.py
- genesis/ext/pyrender/renderer.py
- genesis/ext/pyrender/viewer.py
- genesis/options/vis.py
- genesis/vis/rasterizer.py
- genesis/vis/rasterizer_context.py
- genesis/vis/viewer.py
- genesis/vis/visualizer.py

</details>



The purpose of the Visualization System is to provide comprehensive rendering capabilities for Genesis simulations, bridging physics states with visual representations. It supports real-time interactive viewing, offscreen camera sensors, segmentation masks, and multiple rendering backends.

For details on visualization architecture and pyrender scene graphs, see [Visualization Architecture](#5.1). For rendering backends, see [Rendering Backends](#5.2). For interactive controls and plugins, see [Interactive Viewer](#5.3). For camera sensors and offscreen capture, see [Camera System](#5.4). For visual materials and surface configurations, see [Visual Materials and Surfaces](#5.5).

---

## System Architecture

The visualization system follows a layered architecture where the `Visualizer` class (`genesis.vis.visualizer.Visualizer`) orchestrates multiple components: an optional interactive `Viewer` (`genesis.vis.viewer.Viewer`), a `RasterizerContext` (`genesis.vis.rasterizer_context.RasterizerContext`) for managing visual state, and rendering backends [genesis/vis/visualizer.py:31-107]().

Diagram: Visualization Component Architecture
```mermaid
graph TB
    Scene["Scene<br/>(genesis.engine.scene.Scene)"]
    Visualizer["Visualizer<br/>(genesis.vis.visualizer.Visualizer)"]
    
    subgraph "Interactive Display"
        Viewer["Viewer<br/>(genesis.vis.viewer.Viewer)"]
        PyRenderViewer["pyrender.Viewer<br/>(genesis.ext.pyrender.viewer.Viewer)"]
    end
    
    subgraph "Visual State Management"
        RasterizerContext["RasterizerContext<br/>(genesis.vis.rasterizer_context.RasterizerContext)"]
        PyRenderScene["pyrender.Scene<br/>(genesis.ext.pyrender.scene.Scene)"]
        JITRenderer["JITRenderer<br/>(genesis.ext.pyrender.jit_render.JITRenderer)"]
    end
    
    subgraph "Rendering Backends"
        Rasterizer["Rasterizer<br/>(genesis.vis.rasterizer.Rasterizer)"]
        RayTracer["RayTracer<br/>(genesis.vis.raytracer.Raytracer)"]
        BatchRenderer["BatchRenderer<br/>(genesis.vis.batch_renderer.BatchRenderer)"]
    end
    
    subgraph "Output Generation"
        Camera["Camera<br/>(genesis.vis.camera.Camera)"]
        OffscreenRenderer["OffscreenRenderer<br/>(genesis.ext.pyrender.offscreen.OffscreenRenderer)"]
        PyRenderRenderer["pyrender.Renderer<br/>(genesis.ext.pyrender.renderer.Renderer)"]
    end
    
    Scene --> Visualizer
    Visualizer --> Viewer
    Visualizer --> RasterizerContext
    Visualizer --> Rasterizer
    Visualizer --> RayTracer
    Visualizer --> BatchRenderer
    
    Viewer --> PyRenderViewer
    PyRenderViewer --> PyRenderRenderer
    
    RasterizerContext --> PyRenderScene
    RasterizerContext --> JITRenderer
    
    Rasterizer --> OffscreenRenderer
    Rasterizer --> PyRenderRenderer
    
    Camera --> Rasterizer
    Camera --> RayTracer
    Camera --> BatchRenderer
    
    PyRenderScene -.shared by.-> PyRenderViewer
    PyRenderScene -.shared by.-> Rasterizer
```
Sources: [genesis/vis/visualizer.py:26-107](), [genesis/vis/viewer.py:40-147](), [genesis/vis/rasterizer_context.py:97-173](), [genesis/ext/pyrender/viewer.py:57-152]()

---

## Visualization Architecture

The core of the rendering state is managed by `RasterizerContext` (`genesis.vis.rasterizer_context.RasterizerContext`), which maintains node registries for static geometry, dynamic frames, rigid bodies, and coordinate gizmos [genesis/vis/rasterizer_context.py:97-135](). It interfaces with `JITRenderer` (`genesis.ext.pyrender.jit_render.JITRenderer`) to batch-update object transforms directly on the GPU [genesis/vis/rasterizer_context.py:174]().

Diagram: Code Entity Mapping for Visualization Pipeline
```mermaid
graph LR
    VisOptions["VisOptions<br/>(genesis.options.vis.VisOptions)"] --> Visualizer["Visualizer<br/>(genesis.vis.visualizer.Visualizer)"]
    Visualizer --> RC["RasterizerContext<br/>(genesis.vis.rasterizer_context.RasterizerContext)"]
    RC --> JIT["JITRenderer<br/>(genesis.ext.pyrender.jit_render.JITRenderer)"]
    JIT --> ProgCache["ShaderProgramCache<br/>(genesis.ext.pyrender.shader_program.ShaderProgramCache)"]
    RC --> TrackedNodes["TrackedNodeList<br/>(genesis.vis.rasterizer_context.TrackedNodeList)"]
```
Sources: [genesis/vis/rasterizer_context.py:39-109](), [genesis/vis/visualizer.py:32-53]()

For details on node graphs, transform hierarchies, and the visualizer orchestration loop, see [Visualization Architecture](#5.1).

Sources: [genesis/vis/rasterizer_context.py:97-174](), [genesis/vis/visualizer.py:26-107]()

---

## Rendering Backends

Genesis integrates multiple rendering backends tailored for different simulation workflows:
- **Rasterizer**: Powered by OpenGL and `pyrender`, used for real-time interactive viewing and fast offscreen depth/segmentation passes [genesis/vis/rasterizer.py:25-54]().
- **RayTracer**: Powered by `LuisaRender` / `Nyx` for high-fidelity path tracing and photorealistic image generation [genesis/vis/visualizer.py:101-104]().
- **BatchRenderer**: Powered by `Madrona` for high-throughput parallel rendering across thousands of simultaneous environments [genesis/vis/visualizer.py:97-100]().

For a detailed breakdown of platform contexts, shader caches, and comparative benchmarks, see [Rendering Backends](#5.2).

Sources: [genesis/vis/rasterizer.py:25-54](), [genesis/vis/visualizer.py:97-104]()

---

## Interactive Viewer

The interactive viewer is built on `pyglet` and `pyrender` (`genesis.vis.viewer.Viewer`), providing real-time camera manipulation, mouse picking, tracking modes, and customizable UI overlays (`ImGuiOverlayPlugin`) [genesis/vis/viewer.py:40-58](). It synchronizes rendering across worker threads using `ViewerLock` [genesis/vis/viewer.py:29-38]() and paces simulation steps against wall-clock real time via `Rate` [genesis/vis/viewer.py:85]().

For full details on trackball controls, keybindings, and runtime plugins, see [Interactive Viewer](#5.3).

Sources: [genesis/vis/viewer.py:29-88]()

---

## Camera System

The `Camera` class (`genesis.vis.camera.Camera`) enables multi-sensor rendering from arbitrary viewpoints within environments. It supports offscreen image export in multiple modalities including RGB, linear depth, surface normals, and instance segmentation masks [genesis/vis/rasterizer.py:69-149]().

For instructions on configuring intrinsics/extrinsics, offscreen rendering, and image export formats, see [Camera System](#5.4).

Sources: [genesis/vis/rasterizer.py:69-149](), [genesis/vis/visualizer.py:135-159]()

---

## Visual Materials and Surfaces

Visual appearances are defined through the Surface system and material properties (such as PBR metallic-roughness parameters, textures, and simple material flags). These properties are parsed during asset loading and mapped into the pyrender material definitions [genesis/ext/pyrender/material.py:1-30]().

For details on texture maps, shader attributes, and surface configuration options, see [Visual Materials and Surfaces](#5.5).

Sources: [genesis/ext/pyrender/material.py:1-30]()

---

# Page: Visualization Architecture

# Visualization Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/ext/pyrender/constants.py
- genesis/ext/pyrender/jit_render.py
- genesis/ext/pyrender/light.py
- genesis/ext/pyrender/mesh.py
- genesis/ext/pyrender/node.py
- genesis/ext/pyrender/numba_gl_wrapper.py
- genesis/ext/pyrender/offscreen.py
- genesis/ext/pyrender/primitive.py
- genesis/ext/pyrender/renderer.py
- genesis/ext/pyrender/scene.py
- genesis/ext/pyrender/utils.py
- genesis/ext/pyrender/viewer.py
- genesis/options/vis.py
- genesis/vis/rasterizer.py
- genesis/vis/rasterizer_context.py
- genesis/vis/viewer.py
- genesis/vis/visualizer.py

</details>



## Purpose and Scope

This document describes Genesis's visualization architecture, focusing on how physical simulation state is transformed into renderable scene graphs. The architecture centers on the `Visualizer` class, which coordinates the `RasterizerContext` for scene node management and integrates with rendering backends and the interactive viewer.

For information about specific rendering backends (Rasterizer, RayTracer, BatchRenderer), see Rendering Backends. For details about the interactive viewer window, see Interactive Viewer. For camera configuration and rendering, see Camera System.

Sources: [genesis/vis/visualizer.py:26-41](), [genesis/vis/rasterizer_context.py:1-135]()

---

## Architecture Overview

The visualization system is organized into three main layers: the orchestration layer (`Visualizer`), the scene graph layer (`RasterizerContext`), and the rendering layer (backends and viewer).

### Component Relationships

```mermaid
graph TB
    Scene["Scene"]
    Sim["Simulator"]
    
    subgraph "VisualizationLayer"
        Visualizer["Visualizer (genesis/vis/visualizer.py)"]
        Context["RasterizerContext (genesis/vis/rasterizer_context.py)"]
        
        subgraph "RenderingComponents"
            Viewer["Viewer (genesis/vis/viewer.py)"]
            PyRenderViewer["pyrender.Viewer (genesis/ext/pyrender/viewer.py)"]
            Rasterizer["Rasterizer (genesis/vis/rasterizer.py)"]
            Raytracer["Raytracer"]
            BatchRenderer["BatchRenderer"]
        end
        
        subgraph "SceneGraph"
            PyRenderScene["pyrender.Scene (genesis/ext/pyrender/scene.py)"]
            Nodes["Scene Nodes (rigid_nodes, static_nodes, dynamic_nodes)"]
            JIT["JITRenderer (genesis/ext/pyrender/jit_render.py)"]
        end
    end
    
    subgraph "PhysicsEntities"
        RigidEntity["RigidEntity"]
        FEMEntity["FEMEntity"]
        MPMEntity["MPMEntity"]
        SPHEntity["SPHEntity"]
        PBDEntity["PBDEntity"]
    end
    
    Scene --> Visualizer
    Scene --> Sim
    Visualizer --> Context
    Visualizer --> Viewer
    Visualizer --> Rasterizer
    Visualizer --> Raytracer
    Visualizer --> BatchRenderer
    
    Context --> PyRenderScene
    Context --> Nodes
    Context --> JIT
    
    Viewer --> PyRenderViewer
    PyRenderViewer -.renders.-> PyRenderScene
    Rasterizer -.renders.-> PyRenderScene
    
    Sim --> RigidEntity
    Sim --> FEMEntity
    Sim --> MPMEntity
    Sim --> SPHEntity
    Sim --> PBDEntity
    
    RigidEntity -.converted to.-> Nodes
    FEMEntity -.converted to.-> Nodes
    MPMEntity -.converted to.-> Nodes
    SPHEntity -.converted to.-> Nodes
    PBDEntity -.converted to.-> Nodes
```

Sources: [genesis/vis/visualizer.py:26-107](), [genesis/vis/rasterizer_context.py:1-135](), [genesis/ext/pyrender/scene.py:31-46]()

---

## Visualizer Class

The `Visualizer` class ([genesis/vis/visualizer.py:27-30]()) serves as the top-level orchestrator for all visualization operations. It manages the lifecycle of the viewer, renderers, and the shared `RasterizerContext`.

### Key Responsibilities

| Responsibility | Implementation |
|---------------|----------------|
| **Context Management** | Creates and owns the `RasterizerContext` instance ([genesis/vis/visualizer.py:52]()) |
| **Viewer Management** | Initializes and controls the interactive `Viewer` ([genesis/vis/visualizer.py:89]()) |
| **Renderer Selection** | Instantiates the appropriate renderer (Rasterizer, RayTracer, or BatchRenderer) ([genesis/vis/visualizer.py:98-108]()) |
| **Camera Registry** | Maintains a list of all cameras in `self._cameras` ([genesis/vis/visualizer.py:42]()) |
| **Update Coordination** | Synchronizes visual state updates with physics simulation ([genesis/vis/visualizer.py:174-175]()) |

Sources: [genesis/vis/visualizer.py:27-108]()

### Initialization Flow

```mermaid
graph TB
    Init["Visualizer.__init__ (genesis/vis/visualizer.py)"]
    CheckDisplay["Try get display size"]
    CreateContext["Create RasterizerContext (genesis/vis/rasterizer_context.py)"]
    
    CreateViewer{"show_viewer?"}
    InitViewer["Create Viewer (genesis/vis/viewer.py)"]
    
    CreateRasterizer["Create Rasterizer (genesis/vis/rasterizer.py)"]
    
    SelectRenderer{"renderer_options type"}
    CreateBatch["Create BatchRenderer"]
    CreateRay["Create Raytracer"]
    UseRaster["Use Rasterizer"]
    
    InitCameraList["Initialize _cameras list"]
    
    Init --> CheckDisplay
    CheckDisplay --> CreateContext
    CreateContext --> CreateViewer
    
    CreateViewer -->|Yes| InitViewer
    CreateViewer -->|No| CreateRasterizer
    InitViewer --> CreateRasterizer
    
    CreateRasterizer --> SelectRenderer
    SelectRenderer -->|BatchRenderer| CreateBatch
    SelectRenderer -->|RayTracer| CreateRay
    SelectRenderer -->|Rasterizer| UseRaster
    
    CreateBatch --> InitCameraList
    CreateRay --> InitCameraList
    UseRaster --> InitCameraList
```

Sources: [genesis/vis/visualizer.py:31-108]()

### Build Process

The `build()` method coordinates initialization of all visualization components:

1.  **Context Building**: `self._context.build(self._scene)` initializes scene nodes.
2.  **Viewer Building**: `self._viewer.build(self._scene)` creates the OpenGL window.
3.  **Rasterizer Building**: `self._rasterizer.build()` prepares offscreen rendering [genesis/vis/rasterizer.py:35-43]().
4.  **Renderer Building**: Backend-specific initialization (RayTracer or BatchRenderer) [genesis/vis/visualizer.py:98-108]().
5.  **Camera Building**: All cameras are built via `camera.build()`.

Sources: [genesis/vis/visualizer.py:31-108](), [genesis/vis/rasterizer.py:35-43]()

---

## RasterizerContext

The `RasterizerContext` ([genesis/vis/rasterizer_context.py:1-135]()) manages the scene graph representation used by the Rasterizer and Viewer. It converts physics entities into renderable `pyrender` nodes.

### Core Data Structures

```mermaid
graph LR
    subgraph "NodeRegistries"
        rigid_nodes["rigid_nodes (dict)"]
        static_nodes["static_nodes (dict)"]
        dynamic_nodes["dynamic_nodes (dict)"]
        external_nodes["external_nodes (dict)"]
        link_frame_nodes["link_frame_nodes (dict)"]
        frustum_nodes["frustum_nodes (dict)"]
        vverts_nodes["vverts_nodes (dict)"]
    end
    
    subgraph "SceneState"
        buffer["buffer (update queue)"]
    end
    
    subgraph "Segmentation"
        seg_node_map["seg_node_map (dict)"]
        seg_color_map["seg_color_map (SegmentationColorMap)"]
    end
    
    subgraph "PyRenderIntegration"
        _scene["_scene (pyrender.Scene)"]
        jit["jit (JITRenderer)"]
    end
```

Sources: [genesis/vis/rasterizer_context.py:1-135]()

### Node Type Taxonomy

The context manages different categories of nodes based on their lifecycle and purpose:

| Node Type | Storage | Lifecycle | Purpose |
|-----------|---------|-----------|---------|
| **Rigid Nodes** | `rigid_nodes` | Persistent across simulation | Rigid body geoms, updated each frame [genesis/vis/rasterizer_context.py:29-38]() |
| **Static Nodes** | `static_nodes` | Persistent, per-environment | Tool entities, terrain |
| **Dynamic Nodes** | `dynamic_nodes` | Single timestep | Particle reconstructions (MPM/SPH/PBD/FEM) |
| **External Nodes** | `external_nodes` | User-controlled | Debug visualizations, user-added meshes |
| **Link Frame Nodes** | `link_frame_nodes` | Toggle-able | Coordinate frame visualizations |
| **Frustum Nodes** | `frustum_nodes` | Toggle-able | Camera frustum visualizations |
| **VVerts Nodes** | `vverts_nodes` | Per-environment, kinematic | Nodes for kinematic entities driven by `set_vverts` |

Sources: [genesis/vis/rasterizer_context.py:1-135]()

---

## Scene Node Creation Flow

The context creates scene nodes during the `build()` phase by processing each active solver's entities.

### Entity-to-Node Conversion

```mermaid
graph TB
    Build["RasterizerContext.build"]
    
    OnTool["on_tool (Tool entities)"]
    OnRigid["on_rigid (Rigid entities)"]
    OnMPM["on_mpm (MPM entities)"]
    OnSPH["on_sph (SPH entities)"]
    OnPBD["on_pbd (PBD entities)"]
    OnFEM["on_fem (FEM entities)"]
    
    CreateMesh["Create trimesh from geom"]
    CreatePyRenderMesh["pyrender.Mesh.from_trimesh"]
    AddNode["add_rigid_node or add_static_node"]
    RegisterSeg["create_node_seg (segmentation mapping)"]
    
    Build --> OnTool
    Build --> OnRigid
    Build --> OnMPM
    Build --> OnSPH
    Build --> OnPBD
    Build --> OnFEM
    
    OnRigid --> CreateMesh
    OnTool --> CreateMesh
    OnMPM --> CreateMesh
    
    CreateMesh --> CreatePyRenderMesh
    CreatePyRenderMesh --> AddNode
    AddNode --> RegisterSeg
```

Sources: [genesis/vis/rasterizer_context.py:1-135]()

### Rigid Entity Node Creation

For rigid entities, the context iterates through each link and its associated geometries. It extracts the mesh (either visual or collision based on the `Surface` configuration) and creates a `pyrender.Node`.

Sources: [genesis/vis/rasterizer_context.py:1-135]()

### Particle-Based Entity Node Creation

For MPM/SPH/PBD entities, the visualization mode determines node creation:

| Vis Mode | Node Type | Creation Time | Update Behavior |
|----------|-----------|---------------|-----------------|
| **particle** | Static | Build | Particle sphere instances, positions updated per frame |
| **recon** | Dynamic | Per frame | Surface reconstruction mesh created each timestep |
| **visual** | Dynamic | Per frame | Visual mesh vertices updated each timestep |

Sources: [genesis/vis/rasterizer_context.py:1-135]()

---

## Visual State Update Pipeline

The visualization system updates in sync with the physics simulation through the `update_visual_states()` method in the `Visualizer`.

### Update Flow Diagram

```mermaid
sequenceDiagram
    participant Scene
    participant Visualizer
    participant Context
    participant Solver
    participant JIT
    
    Scene->>Visualizer: update_visual_states(force_render)
    
    Note over Visualizer: Check if already updated this timestep
    
    Visualizer->>Visualizer: Update camera attachments and following
    
    Visualizer->>Solver: update_geoms_render_T()
    Visualizer->>Solver: update_vgeoms()
    Visualizer->>Solver: update_vgeoms_render_T()
    Visualizer->>Solver: update_render_fields()
    
    Visualizer->>Context: update(force)
    
    Context->>Context: clear_dynamic_nodes(outdated)
    Context->>Context: update_rigid(buffer_updates)
    Context->>Context: update_tool(buffer_updates)
    Context->>Context: update_mpm(buffer_updates)
    Context->>Context: update_sph(buffer_updates)
    Context->>Context: update_pbd(buffer_updates)
    Context->>Context: update_fem(buffer_updates)
    Context->>Context: update_vverts(buffer_updates)
    
    Context->>JIT: update_buffer(buffer_updates)
    Note over JIT: Upload transform matrices to GPU buffers
```

Sources: [genesis/vis/visualizer.py:174-242]()

### Buffer Update Mechanism

The context accumulates transform updates in a `buffer_updates` dictionary. Each update method adds entries to this buffer, which are then uploaded to the GPU via the `JITRenderer`.

Sources: [genesis/vis/rasterizer_context.py:1-135]()

---

## Segmentation System

The segmentation system maps scene nodes to unique identifiers for rendering segmentation masks.

### Segmentation Architecture

```mermaid
graph TB
    subgraph "SegmentationColorMap"
        key_map["key_map (dict)"]
        idxc_map["idxc_map (dict)"]
        idxc_to_color["idxc_to_color (array)"]
    end
    
    subgraph "NodeMapping"
        seg_node_map["seg_node_map (dict)"]
    end
    
    subgraph "SegmentationKeyGeneration"
        Level{"segmentation_level"}
        EntityLevel["entity.idx"]
        LinkLevel["(entity.idx, link.idx)"]
        GeomLevel["(entity.idx, link.idx, geom.idx)"]
    end
    
    Level -->|entity| EntityLevel
    Level -->|link| LinkLevel
    Level -->|geom| GeomLevel
    
    EntityLevel --> key_map
    LinkLevel --> key_map
    GeomLevel --> key_map
    
    key_map --> idxc_map
    key_map --> idxc_to_color
    
    seg_node_map -.uses.-> key_map
```

Sources: [genesis/vis/rasterizer_context.py:111-166]()

### Segmentation Levels

The `segmentation_level` option controls granularity:

-   **entity**: All parts of an entity share the same segmentation ID.
-   **link**: Each link in an articulated entity gets a unique ID.
-   **geom**: Each individual geometry gets a unique ID.

Sources: [genesis/vis/rasterizer_context.py:111-166]()

---

## Node Lifecycle Management

The context provides methods for dynamic node management throughout simulation.

### Node Addition Methods

| Method | Purpose | Implementation |
|--------|---------|-------------|
| `add_node()` | Add any object to pyrender.Scene | [genesis/vis/rasterizer_context.py:1-135]() |
| `add_rigid_node()` | Add rigid geom with segmentation | [genesis/vis/rasterizer_context.py:1-135]() |
| `add_static_node()` | Add persistent per-env node | [genesis/vis/rasterizer_context.py:1-135]() |
| `add_dynamic_node()` | Add single-frame node | [genesis/vis/rasterizer_context.py:1-135]() |
| `add_external_node()` | Add user-controlled node | [genesis/vis/rasterizer_context.py:1-135]() |

Sources: [genesis/vis/rasterizer_context.py:1-135]()

### Dynamic Node Cleanup

Dynamic nodes are automatically cleaned up using timestep tracking.

Sources: [genesis/vis/rasterizer_context.py:1-135]()

---

## Integration with Rendering Backends

The `RasterizerContext` and its `pyrender.Scene` are shared across multiple rendering paths.

### Rendering Path Integration

```mermaid
graph TB
    Context["RasterizerContext (genesis/vis/rasterizer_context.py)"]
    PyRenderScene["pyrender.Scene (genesis/ext/pyrender/scene.py)"]
    JIT["JITRenderer (genesis/ext/pyrender/jit_render.py)"]
    
    InteractiveViewer["Interactive Viewer (genesis/vis/viewer.py)"]
    OffscreenRasterizer["OffscreenRenderer (genesis/ext/pyrender/offscreen.py)"]
    CameraRasterizer["Camera Rendering (genesis/vis/rasterizer.py)"]
    
    Raytracer["Raytracer"]
    BatchRenderer["BatchRenderer"]
    
    Context --> PyRenderScene
    Context --> JIT
    
    PyRenderScene --> InteractiveViewer
    PyRenderScene --> OffscreenRasterizer
    PyRenderScene --> CameraRasterizer
    
    InteractiveViewer --> JIT
    OffscreenRasterizer --> JIT
    CameraRasterizer --> JIT
```

Sources: [genesis/vis/visualizer.py:88-108](), [genesis/vis/rasterizer.py:25-166]()

### Context Sharing Strategy

-   **Rasterizer and Viewer**: Both use the same `pyrender.Scene` from the context, with `JITRenderer` managing OpenGL state [genesis/vis/rasterizer.py:44-54](), [genesis/vis/viewer.py:133-151](). The `OffscreenRenderer` also uses the shared `pyrender.Scene` and `JITRenderer` for offscreen rendering tasks [genesis/ext/pyrender/offscreen.py:16-41]().
-   **RayTracer/BatchRenderer**: These backends receive the context but implement their own specialized rendering pipelines [genesis/vis/visualizer.py:98-108]().

Sources: [genesis/vis/visualizer.py:88-108](), [genesis/vis/rasterizer.py:25-54](), [genesis/ext/pyrender/offscreen.py:16-41]()

---

# Page: Rendering Backends

# Rendering Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- examples/rigid/single_franka_batch_render.py
- genesis/ext/pyrender/platforms/base.py
- genesis/ext/pyrender/platforms/cgl.py
- genesis/ext/pyrender/platforms/egl.py
- genesis/ext/pyrender/platforms/osmesa.py
- genesis/ext/pyrender/platforms/pyglet_platform.py
- genesis/ext/pyrender/shader_program.py
- genesis/options/renderers.py
- genesis/vis/batch_renderer.py
- genesis/vis/camera.py
- genesis/vis/raytracer.py

</details>



This page documents the rendering backends available in Genesis: the **Rasterizer** (OpenGL / custom PyRender), the **RayTracer** (`LuisaRender`), and the **BatchRenderer** (`Madrona`). It covers their architectural design, GL platform context initialization, shader management, and cross-backend comparison.

---

## Overview and Architectural Separation

Genesis separates the visualization system from the underlying rendering backends. The top-level `Camera` class (`[genesis/vis/camera.py:19-23]()`) delegates rendering requests to the active backend specified in the scene configuration `[genesis/options/renderers.py:42-48]()`. Depending on the user configuration and backend selection, the camera interacts with `_rasterizer`, `_raytracer`, or `_batch_renderer` `[genesis/vis/camera.py:120-123]()`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Camera["Camera<br/>genesis/vis/camera.py"]
        Visualizer["Visualizer<br/>genesis/vis/visualizer.py"]
        Rasterizer["Rasterizer<br/>genesis/vis/rasterizer.py"]
        Raytracer["Raytracer<br/>genesis/vis/raytracer.py"]
        BatchRenderer["BatchRenderer<br/>genesis/vis/batch_renderer.py"]
    end
    
    Camera -->|"_rasterizer"| Rasterizer
    Camera -->|"_raytracer"| Raytracer
    Camera -->|"_batch_renderer"| BatchRenderer
    Visualizer --> Rasterizer
    Visualizer --> Raytracer
    Visualizer --> BatchRenderer
```
**Backend Delegation Flow**

Sources: `[genesis/vis/camera.py:118-123]()`, `[genesis/vis/camera.py:148-152]()`

---

## Rasterizer Backend and GL Platform Contexts

The **Rasterizer** backend relies on a custom PyRender engine. When operating in headless or offscreen mode, it instantiates platform-specific contexts to manage OpenGL states without requiring an active visible window.

### Platform Context Hierarchy

The abstract base class `Platform` (`[genesis/ext/pyrender/platforms/base.py:5-10]()`) defines the uniform interface for context initialization (`init_context`), binding (`make_current`, `make_uncurrent`), context saving (`save_current_context`), and destruction (`delete_context`). Genesis implements four platform-specific subclasses:

1. **`EGLPlatform` (`[genesis/ext/pyrender/platforms/egl.py:129-130]()`)**: Initializes an offscreen OpenGL ES / OpenGL context via EGL. It probes devices using EGL extensions (`_eglQueryDevicesEXT`, `eglGetPlatformDisplayEXT`) to bind to specific GPUs `[genesis/ext/pyrender/platforms/egl.py:69-83]()`.
2. **`PygletPlatform` (`[genesis/ext/pyrender/platforms/pyglet_platform.py:11-14]()`)**: Renders on-screen or offscreen by instantiating a hidden $1 \times 1$ `pyglet.window.Window` configured with OpenGL target versions `[genesis/ext/pyrender/platforms/pyglet_platform.py:28-54]()`.
3. **`CGLPlatform` (`[genesis/ext/pyrender/platforms/cgl.py:54-61]()`)**: Manages headless contexts on macOS using Core Graphics Layer (`CGL`) APIs (`_CGLChoosePixelFormat`, `_CGLCreateContext`) to ensure rendering survives locked displays or headless virtual machines `[genesis/ext/pyrender/platforms/cgl.py:67-93]()`.
4. **`OSMesaPlatform` (`[genesis/ext/pyrender/platforms/osmesa.py:37-47]()`)**: Renders offscreen using Mesa's software rasterizer via OSMesa, selected automatically on headless Linux systems lacking EGL support `[genesis/ext/pyrender/platforms/osmesa.py:43-70]()`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Platform["Platform<br/>genesis/ext/pyrender/platforms/base.py"]
        EGLPlatform["EGLPlatform<br/>genesis/ext/pyrender/platforms/egl.py"]
        PygletPlatform["PygletPlatform<br/>genesis/ext/pyrender/platforms/pyglet_platform.py"]
        CGLPlatform["CGLPlatform<br/>genesis/ext/pyrender/platforms/cgl.py"]
        OSMesaPlatform["OSMesaPlatform<br/>genesis/ext/pyrender/platforms/osmesa.py"]
    end
    
    Platform <|-- EGLPlatform
    Platform <|-- PygletPlatform
    Platform <|-- CGLPlatform
    Platform <|-- OSMesaPlatform
```
**OpenGL Platform Inheritance**

Sources: `[genesis/ext/pyrender/platforms/base.py:5-41]()`, `[genesis/ext/pyrender/platforms/egl.py:129-138]()`, `[genesis/ext/pyrender/platforms/pyglet_platform.py:11-18]()`, `[genesis/ext/pyrender/platforms/cgl.py:54-61]()`, `[genesis/ext/pyrender/platforms/osmesa.py:37-51]()`

---

## Shader Programs and Shader Caching

The Rasterizer uses a dynamic shader loading and caching mechanism implemented via `ShaderProgramCache`, `NormalShaderCache`, and `ShaderProgram` (`[genesis/ext/pyrender/shader_program.py:16-95]()`). 

### Shader Compilation Flow

Shaders are loaded from GLSL files, macro-defines are substituted (`#ifdef` / `#ifndef` preprocessor remapping), and compiled into OpenGL program objects using PyOpenGL utilities `[genesis/ext/pyrender/shader_program.py:126-191]()`.

```mermaid
graph TB
    subgraph "Code Entity Space"
        Cache["ShaderProgramCache<br/>genesis/ext/pyrender/shader_program.py"]
        NormalCache["NormalShaderCache<br/>genesis/ext/pyrender/shader_program.py"]
        Prog["ShaderProgram<br/>genesis/ext/pyrender/shader_program.py"]
        Frag["mesh.frag<br/>genesis/ext/pyrender/shaders/mesh.frag"]
    end
    
    Cache -->|get_program| Prog
    NormalCache -->|get_program overrides| Prog
    Prog -->|_load shader source| Frag
```
**Shader Compilation Architecture**

Sources: `[genesis/ext/pyrender/shader_program.py:16-93]()`

The PBR fragment shader (`mesh.frag`) handles lighting calculations by parsing structures such as spot lights, directional lights, point lights, and material attributes, supporting metallic-roughness and specular-glossiness workflows `[genesis/ext/pyrender/shader_program.py:16-194]()`.

Sources: `[genesis/ext/pyrender/shader_program.py:16-194]()`

---

## RayTracer Backend

The **RayTracer** backend (`[genesis/vis/raytracer.py:123-131]()`) embeds `LuisaRender` (`LuisaRenderPy`) to generate path-traced, photorealistic imagery.

### Key Components

- **`Raytracer`**: Initializes the LuisaRender backend (`dx`, `metal`, `cuda`, or `cpu`) based on hardware availability and manages shape/light dictionaries `[genesis/vis/raytracer.py:123-187]()`.
- **`EnvironmentSphere`**: Encapsulates the scene with an emissive skybox sphere for environment map rendering `[genesis/vis/raytracer.py:29-33]()`.
- **`SphereLight` & `MeshLight`**: Defines analytic point/sphere light sources and emissive geometry meshes for HDR lighting support `[genesis/vis/raytracer.py:63-72]()`.

Sources: `[genesis/vis/raytracer.py:29-188]()`, `[genesis/options/renderers.py:63-139]()`

---

## BatchRenderer Backend

The **BatchRenderer** backend (`[genesis/vis/batch_renderer.py:15-21]()`) integrates Madrona (`gs_madrona`) to execute parallel rendering across multiple isolated simulation environments on the GPU `[examples/rigid/single_franka_batch_render.py:26-36]()`.

### Geometry Extraction

`GenesisGeomRetriever` extracts rigid solver vertices, indices, UV coordinates, and segmentation mapping information to populate Madrona's rendering buffers and handle heterogeneous entity visibility masks across parallel worlds `[genesis/vis/batch_renderer.py:34-116]()`.

Sources: `[genesis/vis/batch_renderer.py:1-160]()`, `[genesis/options/renderers.py:140-154]()`

---

## Backend Comparison and Summary

| Feature | Rasterizer | RayTracer | BatchRenderer |
|---------|------------|-----------|---------------|
| **Core Technology** | OpenGL / PyRender (`[genesis/ext/pyrender/platforms/base.py:5-10]()`) | `LuisaRender` (`[genesis/vis/raytracer.py:16-18]()`) | `Madrona` (`[genesis/vis/batch_renderer.py:15-21]()`) |
| **Primary Target** | Real-time / Offscreen | Photorealistic ray tracing | High-throughput parallel RL |
| **Multi-Environment** | Sequential loops | Sequential loops | Native parallel batching (`[genesis/vis/batch_renderer.py:110-117]()`) |
| **Shader System** | GLSL (`[genesis/ext/pyrender/shader_program.py:16-95]()`) | Path tracing kernels | Madrona graphics pipeline |

Sources: `[genesis/options/renderers.py:51-154]()`, `[genesis/vis/raytracer.py:123-188]()`, `[genesis/vis/batch_renderer.py:15-21]()`

---

# Page: Interactive Viewer

# Interactive Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .pre-commit-config.yaml
- examples/gui/imgui_joint_control.py
- examples/rigid/suction_cup.py
- examples/sensors/lidar_teleop.py
- examples/tutorials/IK_motion_planning_grasp.py
- examples/tutorials/batched_IK.py
- examples/tutorials/draw_debug.py
- examples/tutorials/pbd_cloth.py
- examples/viewer_plugin/mesh_point_selector.py
- examples/viewer_plugin/mouse_interaction.py
- genesis/_main.py
- genesis/engine/interactive_scene.py
- genesis/ext/pyrender/overlay/plugin.py
- genesis/ext/pyrender/trackball.py
- genesis/utils/raycast.py
- genesis/vis/keybindings.py
- genesis/vis/viewer_plugins/plugins/default_controls.py
- genesis/vis/viewer_plugins/plugins/mouse_interaction.py
- tests/rendering/test_imgui_overlay.py

</details>



## Purpose and Scope

The Interactive Viewer provides a real-time, interactive 3D visualization window for Genesis simulations. Built on top of `pyglet` and `OpenGL`, it features mouse-driven trackball camera controls, keyboard shortcuts (`Key` and `Keybind` in `[genesis/vis/keybindings.py:1-206]()`), an extensible plugin system supporting mouse interactions (`MouseInteractionPlugin` in `[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:27-145]()`), default controls (`DefaultControlsPlugin` in `[genesis/vis/viewer_plugins/plugins/default_controls.py:12-159]()`), and ImGui overlays (`ImGuiOverlayPlugin` in `[genesis/ext/pyrender/overlay/plugin.py:58-148]()`). 

For information on visualization architecture, see [Visualization Architecture](#5.1). For offscreen camera rendering, see [Camera System](#5.4).

Sources: `[genesis/vis/viewer.py:1-37]`, `[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:27-145]`, `[genesis/vis/viewer_plugins/plugins/default_controls.py:12-159]`, `[genesis/vis/keybindings.py:1-206]`, `[genesis/ext/pyrender/overlay/plugin.py:58-148]()`

---

## Architecture Overview

The Interactive Viewer bridges Genesis scene orchestration and Pyglet/PyOpenGL rendering through distinct wrapper classes and plugins.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        SceneManager["Scene Manager"]
        VisualizerEngine["Visualizer Engine"]
        CameraControls["Camera Controls"]
        EventRouting["Event Routing System"]
    end

    subgraph "CodeEntitySpace"
        Scene["gs.Scene\n(genesis/engine/scene.py)"]
        Visualizer["Visualizer\n(genesis/vis/visualizer.py)"]
        GenViewer["Viewer\n(genesis/vis/viewer.py)"]
        PyrenderViewer["pyrender.Viewer\n(genesis/ext/pyrender/viewer.py)"]
        Trackball["Trackball\n(genesis/ext/pyrender/trackball.py)"]
        Keybindings["Keybindings\n(genesis/vis/keybindings.py)"]
        Plugins["MouseInteractionPlugin\n(genesis/vis/viewer_plugins/plugins/mouse_interaction.py)"]
    end

    SceneManager --> Scene
    VisualizerEngine --> Visualizer
    Visualizer --> GenViewer
    GenViewer --> PyrenderViewer
    CameraControls --> Trackball
    EventRouting --> Keybindings
    EventRouting --> Plugins

    style Scene fill:none,stroke:#000,stroke-width:1px
    style Visualizer fill:none,stroke:#000,stroke-width:1px
    style GenViewer fill:none,stroke:#000,stroke-width:1px
    style PyrenderViewer fill:none,stroke:#000,stroke-width:1px
    style Trackball fill:none,stroke:#000,stroke-width:1px
    style Keybindings fill:none,stroke:#000,stroke-width:1px
    style Plugins fill:none,stroke:#000,stroke-width:1px
```

**Diagram: Natural Language to Code Entity Mapping for Viewer Subsystems**

| Component | Code Entity & Path | Role |
|-----------|--------------------|------|
| Genesis Wrapper | `genesis.vis.viewer.Viewer` (`[genesis/vis/viewer.py:40-366]()`) | Manages lifecycle, configuration, and entity tracking. |
| Pyrender Viewer | `pyrender.Viewer` (`[genesis/ext/pyrender/viewer.py:73-1403]()`) | Core Pyglet window, event dispatcher, and OpenGL context manager. |
| Trackball | `Trackball` (`[genesis/ext/pyrender/trackball.py:11-192]()`) | Computes camera transforms from mouse drag and scroll inputs. |
| Keybindings | `Key`, `Keybind` (`[genesis/vis/keybindings.py:1-206]()`) | Maps keyboard scancodes and modifier masks to callbacks. |
| Mouse Interaction | `MouseInteractionPlugin` (`[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:27-145]()`) | Raycasts and applies spring or positional drag forces to rigid links. |

Sources: `[genesis/vis/viewer.py:40-366]`, `[genesis/ext/pyrender/trackball.py:11-192]`, `[genesis/vis/keybindings.py:1-206]()`

---

## Window, OpenGL Context, and Threading Model

### Context Creation and Platform Support
The viewer initializes an OpenGL context via Pyglet. On Linux platforms, it cycles through candidate display platforms (`native`, `egl`, `glx`, `osmesa`) to support headless rendering, Docker containers, and desktop X11/Wayland servers. On macOS, initialization routines prevent GUI thread collisions.

### Threading Modes
Configured via `ViewerOptions.run_in_thread`:
- **Main Thread Mode (`run_in_thread=False`)**: The viewer updates synchronously when `scene.step()` or `viewer.update()` is called. This mode is mandatory on macOS due to OS windowing restrictions.
- **Background Thread Mode (`run_in_thread=True`)**: The viewer spawns an independent Pyglet event loop thread, keeping the GUI responsive while heavy simulation solvers execute on the main or compute thread.

Sources: `[tests/rendering/test_imgui_overlay.py:91-116]`, `[genesis/vis/viewer.py:99-161]()`

---

## Camera Control and Trackball Mechanics

The viewer's viewpoint is controlled by `Trackball` (`[genesis/ext/pyrender/trackball.py:11-52]()`), which translates 2D mouse movements into 3D camera poses orbiting a scene `target`.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        MouseInput["Mouse Drag & Scroll Input"]
        StateDispatch["Trackball State Machine"]
        PoseUpdate["Camera-to-World Pose Update"]
    end

    subgraph "CodeEntitySpace"
        DownMethod["Trackball.down()\n(genesis/ext/pyrender/trackball.py:80-91)"]
        DragMethod["Trackball.drag()\n(genesis/ext/pyrender/trackball.py:92-192)"]
        RotateState["Trackball.STATE_ROTATE\n(genesis/ext/pyrender/trackball.py:113-153)"]
        PanState["Trackball.STATE_PAN\n(genesis/ext/pyrender/trackball.py:169-177)"]
        ZoomState["Trackball.STATE_ZOOM\n(genesis/ext/pyrender/trackball.py:180-192)"]
        RollState["Trackball.STATE_ROLL\n(genesis/ext/pyrender/trackball.py:155-167)"]
    end

    MouseInput --> DownMethod
    DownMethod --> DragMethod
    DragMethod --> StateDispatch
    StateDispatch --> RotateState
    StateDispatch --> PanState
    StateDispatch --> ZoomState
    StateDispatch --> RollState
    RotateState --> PoseUpdate
    PanState --> PoseUpdate
    ZoomState --> PoseUpdate
    RollState --> PoseUpdate

    style DownMethod fill:none,stroke:#000,stroke-width:1px
    style DragMethod fill:none,stroke:#000,stroke-width:1px
    style RotateState fill:none,stroke:#000,stroke-width:1px
    style PanState fill:none,stroke:#000,stroke-width:1px
    style ZoomState fill:none,stroke:#000,stroke-width:1px
    style RollState fill:none,stroke:#000,stroke-width:1px
```

**Diagram: Trackball Camera Control Pipeline**

- **Rotation (`Trackball.STATE_ROTATE`)**: Computes azimuth and clamped elevation changes relative to world axes `[genesis/ext/pyrender/trackball.py:113-153]()`.
- **Panning (`Trackball.STATE_PAN`)**: Translates target and eye positions within the view plane scaled by scene bounding diagonal bounds `[genesis/ext/pyrender/trackball.py:169-177]()`.
- **Zooming (`Trackball.STATE_ZOOM`)**: Adjusts eye-to-target distance via exponential ratio clamping `[genesis/ext/pyrender/trackball.py:180-192]()`.
- **Rolling (`Trackball.STATE_ROLL`)**: Applies in-plane rotation around the camera z-axis `[genesis/ext/pyrender/trackball.py:155-167]()`.

Sources: `[genesis/ext/pyrender/trackball.py:11-192]()`

---

## Keybindings and Event Routing

Keyboard shortcuts are governed by `Key` and `Keybind` definitions (`[genesis/vis/keybindings.py:1-206]()`). Users register custom callbacks through `scene.viewer.register_keybinds(...)` (`[examples/sensors/lidar_teleop.py:150-165]()`).

Supported key actions include `KeyAction.PRESS`, `KeyAction.RELEASE`, and `KeyAction.HOLD` (e.g., teleoperation scripts binding arrow keys to continuous velocity adjustments).

Sources: `[genesis/vis/keybindings.py:1-206]`, `[examples/sensors/lidar_teleop.py:150-165]()`

---

## Viewer Plugins

### Mouse Interaction Plugin
`MouseInteractionPlugin` (`[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:27-145]()`) enables direct manipulation of rigid entities in the scene. 
- When the user left-clicks (`MouseButton.LEFT`) on a movable rigid link, a ray is cast to identify the hit geometry (`[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:121-128]()`).
- If `use_force=True`, a spring force is applied between the cursor drag plane and the grabbed link point, letting the physics solver handle constraints and gravity safely (`[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:33-44]()`).
- Links below `MIN_PICKABLE_MASS` (`1e-3` kg) are skipped to prevent numerical instability (`[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:23, 135-141]()`).

### Default Controls Plugin
`DefaultControlsPlugin` (`[genesis/vis/viewer_plugins/plugins/default_controls.py:12-53]()`) registers essential visualization shortcuts:
- `W`: Toggle world frame overlay (`[genesis/vis/viewer_plugins/plugins/default_controls.py:46, 78-84]()`).
- `H`: Toggle shadows (`[genesis/vis/viewer_plugins/plugins/default_controls.py:43, 71-76]()`).
- `D`: Cycle wireframe modes (`all_solid`, `all_wireframe`, `flip_wireframe`) (`[genesis/vis/viewer_plugins/plugins/default_controls.py:48, 133-153]()`).
- `R` / `S`: Trigger video recording or image capture if `imgui_bundle` is available (`[genesis/vis/viewer_plugins/plugins/default_controls.py:29-37]()`).

Sources: `[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:27-145]`, `[genesis/vis/viewer_plugins/plugins/default_controls.py:12-159]()`

---

## ImGui Overlay and Interactive Editing

When `ViewerOptions.enable_gui=True`, the viewer instantiates an `ImGuiOverlayPlugin` (`[genesis/ext/pyrender/overlay/plugin.py:58-148]()`) wrapping an `InteractiveScene` (`[genesis/engine/interactive_scene.py:27-120]()`). This subsystem provides:
- Live simulation pause, resume, and single-stepping controls.
- Real-time joint position and velocity sliders for articulated robots.
- Dynamic entity addition/removal and solver rebuilding without restarting the viewer window.

Sources: `[genesis/ext/pyrender/overlay/plugin.py:58-148]`, `[genesis/engine/interactive_scene.py:27-120]()`

---

## Configuration and Thread Synchronization

The viewer is parameterized via `gs.options.ViewerOptions`:

| Option | Default Type / Value | Description |
|--------|----------------------|-------------|
| `res` | `tuple` (Auto) | Viewport pixel resolution. |
| `refresh_rate` | `int` (60) | Target frame rate for UI redrawing. |
| `realtime_factor` | `float` (1.0) | Pacing ratio relative to wall-clock time. |
| `enable_gui` | `bool` (False) | Attaches ImGui control overlays. |
| `enable_default_keybinds` | `bool` (True) | Registers standard viewer shortcuts. |
| `camera_pos` | `tuple` `(3.5, 0.0, 2.5)` | Initial camera world coordinate position. |
| `camera_lookat` | `tuple` `(0.0, 0.0, 0.5)` | Initial target point the camera focuses on. |

To prevent data races between the physics simulation thread and the viewer render thread when `run_in_thread=True`, synchronization locks guard scene state queries and modifications.

Sources: `[tests/rendering/test_imgui_overlay.py:91-116]`, `[genesis/vis/viewer.py:29-45]()`

---

# Page: Camera System

# Camera System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/rigid/single_franka_batch_render.py
- examples/sensors/camera_as_sensor.py
- genesis/options/sensors/camera.py
- genesis/vis/batch_renderer.py
- genesis/vis/camera.py
- genesis/vis/raytracer.py
- tests/core/test_misc.py
- tests/rendering/test_offscreen.py

</details>



The purpose and scope of the Camera System is to provide comprehensive rendering and sensor capabilities for capturing RGB images, depth maps, segmentation masks, and surface normals across single or batched parallel environments. It bridges the visualizer and multiple rendering backends (`Rasterizer`, `Raytracer`, and `BatchRenderer`), supporting interactive viewing, offscreen sensor reads, and high-throughput data export.

Sources: [genesis/vis/camera.py:19-70](), [genesis/vis/raytracer.py:123-138](), [genesis/vis/batch_renderer.py:34-52]()

## Camera Architecture Overview

The camera system is centered around the `Camera` class (`genesis/vis/camera.py`), which interfaces with the visualizer and selects appropriate rendering backends based on scene options and whether debug or batched modes are enabled.

### Camera System Architecture
```mermaid
graph TB
    subgraph "Camera Management"
        Camera["Camera(RBC)<br/>genesis/vis/camera.py"]
        Visualizer["Visualizer<br/>genesis/vis/visualizer.py"]
    end

    subgraph "Rendering Backends"
        Rasterizer["rasterizer<br/>genesis/vis/rasterizer.py"]
        Raytracer["Raytracer<br/>genesis/vis/raytracer.py"]
        BatchRenderer["MadronaBatchRendererAdapter<br/>genesis/vis/batch_renderer.py"]
    end

    subgraph "Core Methods"
        Init["__init__()"]
        Build["build()"]
        Render["render()"]
        Attach["attach()"]
    end

    Camera --> Init
    Camera --> Build
    Camera --> Render
    Camera --> Attach
    Visualizer --> Camera
    Camera --> Rasterizer
    Camera --> Raytracer
    Camera --> BatchRenderer
```
Sources: [genesis/vis/camera.py:19-120](), [genesis/vis/raytracer.py:123-138](), [genesis/vis/batch_renderer.py:15-21]()

## Camera Models and Configuration

The `Camera` class supports projection models such as `"pinhole"`, `"thinlens"`, and `"fisheye"` [genesis/vis/camera.py:72-141](). Configuration parameters include resolution (`res`), position (`pos`), look-at target (`lookat`), field of view (`fov`), and clipping planes (`near`, `far`) [genesis/vis/camera.py:30-60](). Options classes such as `RasterizerCameraOptions`, `RaytracerCameraOptions`, and `BatchRendererCameraOptions` validate schema parameters via Pydantic [genesis/options/sensors/camera.py:26-152]().

### Configuration Flow
```mermaid
graph TB
    subgraph "Configuration Space"
        RastOpts["RasterizerCameraOptions<br/>genesis/options/sensors/camera.py"]
        RayOpts["RaytracerCameraOptions<br/>genesis/options/sensors/camera.py"]
    end

    subgraph "Logic Space"
        CameraInit["Camera.__init__()<br/>genesis/vis/camera.py"]
        CameraBuild["Camera.build()<br/>genesis/vis/camera.py"]
    end

    subgraph "Backend Space"
        AddCamRast["rasterizer.add_camera()<br/>genesis/vis/camera.py"]
        AddCamRay["raytracer.add_camera()<br/>genesis/vis/camera.py"]
    end

    RastOpts --> CameraInit
    RayOpts --> CameraInit
    CameraInit --> CameraBuild
    CameraBuild --> AddCamRast
    CameraBuild --> AddCamRay
```
Sources: [genesis/vis/camera.py:72-160](), [genesis/options/sensors/camera.py:26-152]()

## Rendering Pipeline Integration

Rendering is invoked via `camera.render()` or through scene-level rendering methods [genesis/vis/camera.py:365-410](). Depending on whether `BatchRenderer` or standard single-environment rendering is used, the call is routed to either Madrona-backed batch routines or individual rasterizer/raytracer camera pipelines. Offscreen rendering tests validate multi-channel output generation under both rasterizer and raytracer contexts [tests/rendering/test_offscreen.py:33-113]().

Sources: [genesis/vis/camera.py:365-410](), [genesis/vis/batch_renderer.py:242-260](), [tests/rendering/test_offscreen.py:33-113]()

## Camera Positioning and Movement

Cameras support rigid attachment to links using an optional transformation matrix (`offset_T`) [genesis/vis/camera.py:126-131](), allowing sensors to track moving robots or objects during simulation steps. Attachment parameters are configured via options classes when registering cameras as sensors [genesis/options/sensors/camera.py:46-52]().

Sources: [genesis/vis/camera.py:126-138](), [genesis/options/sensors/camera.py:46-52]()

## Output Formats and Export

The camera system outputs RGB images, depth maps, segmentation masks, and surface normals [genesis/vis/camera.py:19-21](). The `FrameImageExporter` and `as_grayscale_image` utilities process and export frames in parallel to disk [genesis/utils/image_exporter.py:14-82]().

### Export Pipeline
```mermaid
graph LR
    subgraph "Export Logic Space"
        RenderCall["camera.render()<br/>genesis/vis/camera.py"]
        Exporter["FrameImageExporter<br/>genesis/utils/image_exporter.py"]
        Grayscale["as_grayscale_image()<br/>genesis/utils/image_exporter.py"]
    end

    subgraph "File Space"
        PNG["PNG Files"]
        MP4["MP4 Files"]
    end

    RenderCall --> Exporter
    Exporter --> Grayscale
    Grayscale --> PNG
    Exporter --> MP4
```
Sources: [genesis/vis/camera.py:365-410](), [genesis/utils/image_exporter.py:14-134]()

## Backend Specifics

### Batch Renderer (Madrona)
The `GenesisGeomRetriever` extracts static mesh data, vertex buffers, and segmentation IDs to populate GPU memory for batched parallel rendering environments [genesis/vis/batch_renderer.py:34-105](). Quaternion orientations are transformed via `_transform_camera_quat` to align with Madrona's coordinate conventions [genesis/vis/batch_renderer.py:24-28]().

### Raytracer (LuisaRender)
The `Raytracer` initializes the `LuisaRenderPy` context with specified logging levels, tracing depths, and denoising options [genesis/vis/raytracer.py:123-187](). It manages environment spheres (`EnvironmentSphere`) and light objects (`SphereLight`, `MeshLight`) for path-traced visual outputs [genesis/vis/raytracer.py:29-120]().

Sources: [genesis/vis/batch_renderer.py:24-105](), [genesis/vis/raytracer.py:29-187]()

---

# Page: Visual Materials and Surfaces

# Visual Materials and Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/ext/pyrender/texture.py
- genesis/options/surfaces.py
- genesis/options/textures.py
- genesis/utils/gltf.py
- tests/parsers/conftest.py
- tests/parsers/test_mesh.py
- tests/parsers/test_usd.py

</details>



This page documents the Surface system, texture handling (PBR, simple materials), and visual appearance configuration in Genesis. The surface system controls the appearance of objects in rendered scenes, separating visual properties from underlying geometric shapes.

**Related Topics:** For mesh geometry definitions, see [4.2](). For rendering backends and camera systems, see [5.2]() and [5.4]().

---

## Overview

Genesis encapsulates visual material properties using the `Surface` base class and specialized `Texture` classes (`ColorTexture`, `ImageTexture`) defined within `genesis/options/surfaces.py` and `genesis/options/textures.py`. Surfaces define PBR (Physically Based Rendering) parameters such as color, roughness, metalness, and emission.

Sources: [genesis/options/surfaces.py:21-78](), [genesis/options/textures.py:22-56]()

---

## Surface Architecture and Shortcuts

The `Surface` class acts as a Pydantic-based options model (`Options`) that normalizes user inputs and resolves property shortcuts via the `_resolve_shortcuts` model validator `[genesis/options/surfaces.py:21-130]()`.

### Surface & Texture System Architecture

```mermaid
graph TB
    subgraph "genesis/options/surfaces.py"
        Surface["Surface"]
        DefaultSurf["Default"]
        MetalSurf["Metal"]
        GlassSurf["Glass"]
        PlasticSurf["Plastic"]
        RoughSurf["Rough"]
    end
    
    subgraph "genesis/options/textures.py"
        TextureBase["Texture"]
        ColorTex["ColorTexture"]
        ImageTex["ImageTexture"]
    end
    
    Surface -->|"has diffuse_texture"| TextureBase
    Surface -->|"has roughness_texture"| TextureBase
    Surface -->|"has metallic_texture"| TextureBase
    Surface -->|"has emissive_texture"| TextureBase
    
    ColorTex -->|"inherits"| TextureBase
    ImageTex -->|"inherits"| TextureBase
    
    DefaultSurf -->|"inherits"| Surface
    MetalSurf -->|"inherits"| Surface
    GlassSurf -->|"inherits"| Surface
    PlasticSurf -->|"inherits"| Surface
    RoughSurf -->|"inherits"| Surface
```

**Diagram: Surface System Code Mapping**

Shortcut fields (`color`, `opacity`, `roughness`, `metallic`, `emissive`) are automatically intercepted before model validation and wrapped into `ColorTexture` instances if they are not explicitly provided as texture objects `[genesis/options/surfaces.py:100-130]()`.

Sources: [genesis/options/surfaces.py:21-130](), [genesis/options/textures.py:22-96]()

---

## Texture Classes and Data Handling

Genesis provides two primary concrete texture classes under `genesis/options/textures.py`:

1. `ColorTexture`: Represents uniform single-color properties or scalar multipliers across a surface. Implements `check_dim`, `apply_cutoff`, and caches `is_black` `[genesis/options/textures.py:58-96]()`.
2. `ImageTexture`: Handles texture maps from file paths or NumPy arrays. It validates and normalizes input arrays, converting them to `uint8` or appropriate floating-point ranges, and handles asset path resolution through `genesis.utils.get_assets_dir()` `[genesis/options/textures.py:97-185]()`.

### Texture Encodings
- `srgb`: Applied to color and albedo textures where gamma correction is required `[genesis/options/textures.py:112-120]()`.
- `linear`: Applied to non-color data maps such as roughness, metalness, normal maps, and HDR/EXR illumination maps `[genesis/options/textures.py:112-120]`, `[genesis/options/textures.py:158-163]()`.

Sources: [genesis/options/textures.py:58-185]()

---

## File Format Integration and GLTF Parsing

When loading assets from formats like GLTF/GLB or USD, Genesis parses material descriptions into the internal `Surface` format using helper utilities in `genesis/utils/gltf.py`.

### GLTF to Genesis Surface Pipeline

```mermaid
graph TD
    subgraph "genesis/utils/gltf.py"
        GLBStruct["pygltflib.GLTF"]
        ParseMat["parse_glb_material"]
        GetImg["get_glb_image"]
        DecodeImg["_decode_glb_image"]
    end
    
    subgraph "genesis/options/textures.py"
        ImgTex["ImageTexture"]
        ColTex["ColorTexture"]
    end
    
    subgraph "genesis/options/surfaces.py"
        SurfaceObj["Surface"]
    end
    
    GLBStruct -->|"material_index"| ParseMat
    ParseMat -->|"normalTexture, pbrMetallicRoughness"| GetImg
    GetImg --> DecodeImg
    DecodeImg -->|"np.ndarray"| ImgTex
    ImgTex --> SurfaceObj
    ColTex --> SurfaceObj
```

**Diagram: Asset Material Parsing Flow**

The GLTF parser extracts metallic and roughness parameters (often packed into the same physical file channels) and unpacks them into independent `ImageTexture` structures `[genesis/utils/gltf.py:136-180]()`.

Sources: [genesis/utils/gltf.py:90-186]()

---

## Rendering Backend Integration

Visual surfaces are translated into rendering primitives compatible with backends like PyRender (`genesis/ext/pyrender`).

- **Texture Upload & Mipmapping:** The PyRender texture wrapper binds texture sources to OpenGL contexts (`_add_to_context`), generating mipmaps and flipping arrays along the Y axis to match OpenGL texture origin standards `[genesis/ext/pyrender/texture.py:183-205]()`.
- **Transparency Testing:** Textures evaluate transparency thresholds via `is_transparent()` to manage alpha blending passes during rasterization `[genesis/ext/pyrender/texture.py:149-157]()`.

Sources: [genesis/ext/pyrender/texture.py:18-213]()

---

# Page: Sensor Framework

# Sensor Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/sensors/base_sensor.py
- genesis/engine/sensors/camera.py
- genesis/engine/sensors/contact_force.py
- genesis/engine/sensors/imu.py
- genesis/engine/sensors/kinematic_tactile.py
- genesis/engine/sensors/raycaster.py
- genesis/engine/sensors/sensor_manager.py
- genesis/engine/sensors/temperature.py
- genesis/options/sensors/options.py

</details>





## Purpose and Scope

The Sensor Framework provides a unified system for measuring simulation state with realistic noise and delay characteristics. It supports proprioceptive sensors (IMU), exteroceptive sensors (contact, force, raycasting), rendering-based vision cameras, and specialized tactile/temperature probes, enabling realistic robotics and embodied AI applications.

For entity state queries without sensor characteristics, see [State Queries and Control](#4.4). For detailed technical specifications, refer to the child pages:
- [Sensor Architecture and Manager](#6.1) — Explain the `SensorManager`, sensor lifecycle, registration pattern, options schema, and shared metadata system.
- [Rigid Sensors](#6.2) — Document IMU (accelerometer, gyroscope, magnetometer), Contact, ContactForce, temperature, and probe sensors.
- [Raycaster and Vision Sensors](#6.3) — Explain `RaycasterSensor`, DepthCamera/LiDAR, ray casting patterns, and BVH integration for geometric queries.
- [Tactile Sensors](#6.4) — Document kinematic and point-cloud tactile sensors, surface distance probes, and their example workflows.
- [Sensor Noise and Delay Modeling](#6.5) — Detail the noise pipeline (bias, random walk, white noise, resolution quantization), delay implementation via ring buffers, and jitter.

Sources: [genesis/engine/sensors/base_sensor.py:1-150](), [genesis/engine/sensors/sensor_manager.py:1-79]()

## Architecture Overview

The sensor framework is built around three core components: `SensorManager` coordinates all sensors, individual `Sensor` subclasses implement measurement logic, and `SharedSensorMetadata` stores per-type shared data for efficient batch processing [genesis/engine/sensors/base_sensor.py:44-59](), [genesis/engine/sensors/sensor_manager.py:19-59]().

### Core Components Diagram

```mermaid
graph TB
    subgraph "User Interface"
        SceneAPI["scene.add_sensor(options)"]
        SensorRead["sensor.read()"]
        SensorReadGT["sensor.read_ground_truth()"]
    end
    
    subgraph "SensorManager"
        CreateSensor["create_sensor(sensor_options)"]
        Build["build()"]
        Step["step()"]
        ResetManager["reset(envs_idx)"]
        
        SensorsByType["_sensors_by_type:<br/>dict[Type[Sensor], list[Sensor]]"]
        SensorsMetadata["_sensors_metadata:<br/>dict[Type[Sensor], SharedSensorMetadata]"]
        GroundTruthCache["_ground_truth_intermediate_cache:<br/>dict[dtype, Tensor]"]
        MeasuredCache["_intermediate_cache:<br/>dict[dtype, Tensor]"]
        TimelineRing["_ground_truth_timeline_ring:<br/>dict[dtype, TensorRingBuffer]"]
    end
    
    subgraph "Sensor Registration"
        LazyDiscovery["_resolve_sensor_cls(options_cls)"]
        SensorTypesMap["SensorManager.SENSOR_TYPES_MAP"]
    end
    
    subgraph "Sensor Base Classes"
        Sensor["Sensor[OptionsT, ContextT, MetadataT]"]
        SharedSensorMetadata["SharedSensorMetadata"]
        SharedSensorContext["SharedSensorContext"]
        
        SensorMethods["_update_shared_cache()<br/>_get_cache_dtype()<br/>_get_return_format()"]
    end
    
    subgraph "Concrete Sensors"
        IMUSensor["IMUSensor"]
        ContactSensor["ContactSensor"]
        ContactForceSensor["ContactForceSensor"]
        RaycasterSensor["RaycasterSensor"]
        DepthCameraSensor["DepthCameraSensor"]
        KinematicTaxel["KinematicTaxel"]
        TemperatureGridSensor["TemperatureGridSensor"]
    end
    
    SceneAPI --> CreateSensor
    CreateSensor --> LazyDiscovery
    LazyDiscovery --> SensorTypesMap
    SensorTypesMap --> Sensor
    
    Build --> SensorsByType
    Build --> SensorsMetadata
    Build --> GroundTruthCache
    Build --> MeasuredCache
    
    Step --> GroundTruthCache
    Step --> MeasuredCache
    
    SensorRead --> MeasuredCache
    SensorReadGT --> GroundTruthCache
    
    Sensor --> SensorMethods
    Sensor --> SharedSensorMetadata
    Sensor --> SharedSensorContext
    
    IMUSensor --> Sensor
    ContactSensor --> Sensor
    ContactForceSensor --> Sensor
    RaycasterSensor --> Sensor
    DepthCameraSensor --> Sensor
    KinematicTaxel --> Sensor
    TemperatureGridSensor --> Sensor
```

Sources: [genesis/engine/sensors/sensor_manager.py:19-79](), [genesis/engine/sensors/base_sensor.py:44-150]()

### Registration Pattern

Sensors use a lazy discovery pattern. When `scene.add_sensor(options)` is called, the `SensorManager` resolves the corresponding sensor class by inspecting the generic parameters of the `SensorOptions` subclass [genesis/engine/sensors/sensor_manager.py:60-110]().

```python
class FakeSensorOptions(SensorOptions["FakeSensor"]):
    pass

class FakeSensor(Sensor[FakeSensorOptions, None, FakeSensorMetadata]):
    ...
```

The manager automatically discovers sensor classes from sibling modules of the options package to populate `SensorManager.SENSOR_TYPES_MAP` [genesis/engine/sensors/sensor_manager.py:82-126]().

For details, see [Sensor Architecture and Manager](#6.1).

Sources: [genesis/engine/sensors/sensor_manager.py:82-126]()

## Sensor Types

Genesis organizes sensors into several functional categories to handle diverse measurement tasks:

- **Rigid Sensors**: Includes `IMUSensor` for 9-axis inertial measurement, `ContactSensor` for boolean collision status, and `ContactForceSensor` for vector contact forces. For details, see [Rigid Sensors](#6.2).
- **Raycaster and Vision Sensors**: Includes `RaycasterSensor` for BVH-accelerated line/shape casting and `DepthCameraSensor` / camera options supporting Rasterizer, Raytracer, and BatchRenderer backends [genesis/engine/sensors/camera.py:1-45](), [genesis/options/sensors/options.py:1-45](). For details, see [Raycaster and Vision Sensors](#6.3).
- **Tactile Sensors**: Includes kinematic and point-cloud tactile taxels (`KinematicTaxel`), surface distance probes, and contact deformation models. For details, see [Tactile Sensors](#6.4).
- **Temperature Sensors**: Includes volumetric grids (`TemperatureGridSensor`) modeling thermal diffusion and contact heat generation. For details, see [Rigid Sensors](#6.2).

Sources: [genesis/engine/sensors/camera.py:1-45](), [genesis/options/sensors/options.py:1-45]()

## Sensor Noise and Delay Modeling

The framework implements a configurable hardware imperfection pipeline handled via `SimpleSensorMetadata` and `SensorOptions` [genesis/options/sensors/options.py:70-120](), [genesis/engine/sensors/base_sensor.py:76-97]().

### Noise Components

| Component | Class Property | Effect |
|-----------|----------------|--------|
| **Bias** | `metadata.bias` | Constant additive offset. |
| **Random Walk** | `metadata.random_walk` | Accumulated drift over time. |
| **White Noise** | `metadata.noise` | Random perturbation per step. |
| **Resolution** | `metadata.resolution` | Quantization to discrete steps. |
| **Delay** | `metadata.delays_ts` | Timesteps of history to read from. |
| **Jitter** | `metadata.jitter_ts` | Random variation in the delay amount. |

For details on buffer rings and stochastic noise generation, see [Sensor Noise and Delay Modeling](#6.5).

Sources: [genesis/engine/sensors/base_sensor.py:76-97](), [genesis/options/sensors/options.py:70-120]()

## Further Reading

For deep technical details, refer to the child pages:
- [Sensor Architecture and Manager](#6.1)
- [Rigid Sensors](#6.2)
- [Raycaster and Vision Sensors](#6.3)
- [Tactile Sensors](#6.4)
- [Sensor Noise and Delay Modeling](#6.5)

Sources: [genesis/engine/sensors/base_sensor.py:1-150](), [genesis/engine/sensors/sensor_manager.py:1-79]()

---

# Page: Sensor Architecture and Manager

# Sensor Architecture and Manager

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/sensors/__init__.py
- genesis/engine/sensors/base_sensor.py
- genesis/engine/sensors/camera.py
- genesis/engine/sensors/contact_force.py
- genesis/engine/sensors/imu.py
- genesis/engine/sensors/kinematic_tactile.py
- genesis/engine/sensors/raycaster.py
- genesis/engine/sensors/sensor_manager.py
- genesis/engine/sensors/temperature.py
- genesis/options/sensors/__init__.py
- genesis/options/sensors/options.py

</details>



## Purpose and Scope

This document describes the sensor framework architecture in Genesis, focusing on the `SensorManager` class [genesis/engine/sensors/sensor_manager.py:17-57](), sensor lifecycle management, the lazy options registration pattern [genesis/engine/sensors/sensor_manager.py:80-127](), the options schema hierarchy [genesis/options/sensors/options.py:69-172](), and the shared metadata and context system [genesis/engine/sensors/base_sensor.py:46-150](). Sensors provide a unified interface for measuring simulation state with support for realistic noise models, delays, and debug visualization.

**Sources:** [genesis/engine/sensors/sensor_manager.py:1-200](), [genesis/engine/sensors/base_sensor.py:1-150](), [genesis/options/sensors/options.py:69-172]()

---

## Architecture Overview & Manager Component

The sensor system relies on a manager-worker pattern coordinated by `SensorManager` [genesis/engine/sensors/sensor_manager.py:17-57](). All sensors of the same type share metadata structures and are updated together in batch loops to maximize tensor computation throughput on CPU/GPU backends.

### High-Level Component Diagram

```mermaid
graph TB
    Scene["Scene"] --> SensorManager["SensorManager<br/>(genesis/engine/sensors/sensor_manager.py)"]
    SensorManager --> SENSOR_TYPES_MAP["SensorManager.SENSOR_TYPES_MAP"]
    SensorManager --> create_sensor["SensorManager.create_sensor()"]
    create_sensor --> Sensor["Sensor<br/>(genesis/engine/sensors/base_sensor.py)"]
    SensorManager --> SharedSensorContext["SharedSensorContext<br/>(genesis/engine/sensors/base_sensor.py)"]
    SensorManager --> SharedSensorMetadata["SharedSensorMetadata<br/>(genesis/engine/sensors/base_sensor.py)"]
```

**Sources:** [genesis/engine/sensors/sensor_manager.py:17-77](), [genesis/engine/sensors/base_sensor.py:46-150]()

---

## Sensor Registration and Discovery Pattern

Genesis uses a lazy discovery pattern for sensor classes [genesis/engine/sensors/sensor_manager.py:80-127](). When a user invokes `scene.add_sensor(sensor_options)`, the `SensorManager.create_sensor()` function resolves the appropriate concrete `Sensor` implementation using `SensorManager._resolve_sensor_cls()` [genesis/engine/sensors/sensor_manager.py:58-62]().

### Resolution Steps

1. **Explicit Map Lookup**: Checks `SensorManager.SENSOR_TYPES_MAP` for an existing registration mapping an options class to a sensor class [genesis/engine/sensors/sensor_manager.py:82-84]().
2. **Generic Inspection**: Inspects `__orig_bases__` to identify the `Sensor` class parameter specified in the options type definition [genesis/engine/sensors/sensor_manager.py:96-103]().
3. **Dynamic Discovery**: Dynamically iterates over modules in the options package path to locate and load the implementation module if not already imported [genesis/engine/sensors/sensor_manager.py:112-125]().

### Built-in Mapping Examples

| Options Class | Sensor Class | Implementation File |
|---------------|--------------|---------------------|
| `Contact` | `ContactSensor` | [genesis/engine/sensors/contact_force.py]() |
| `IMU` | `IMUSensor` | [genesis/engine/sensors/imu.py]() |
| `RasterizerCameraOptions` | `RasterizerCameraSensor` | [genesis/engine/sensors/camera.py]() |

**Sources:** [genesis/engine/sensors/sensor_manager.py:80-127]()

---

## Sensor Lifecycle & Execution Flow

Sensors transition through explicit lifecycle phases managed across scene setup, simulation steps, and resets [genesis/engine/sensors/sensor_manager.py:58-77](), [genesis/engine/sensors/base_sensor.py:113-149]().

### Lifecycle State Machine

```mermaid
stateDiagram-v2
    [*] --> Creation: scene.add_sensor()
    Creation --> Resolution: _resolve_sensor_cls()
    Resolution --> Instantiation: create_sensor()
    Instantiation --> Build: sensor.build()
    Build --> Stepping: scene.build() completes
    Stepping --> Stepping: SensorManager.step()
    Stepping --> Reading: sensor.read()
    Reading --> Stepping
    Stepping --> Reset: scene.reset()
    Reset --> Stepping
```

**Sources:** [genesis/engine/sensors/sensor_manager.py:58-77](), [genesis/engine/sensors/base_sensor.py:113-149]()

---

## Options Schema Architecture

Sensor configuration is structured hierarchically using Pydantic-based options classes rooted at `SensorOptions` [genesis/options/sensors/options.py:69-122]().

```mermaid
graph TB
    Options["Options<br/>(genesis/options/options.py)"] --> SensorOptions["SensorOptions<br/>(genesis/options/sensors/options.py)"]
    SensorOptions --> KinematicMixin["KinematicSensorOptionsMixin<br/>(genesis/options/sensors/options.py)"]
    KinematicMixin --> RigidMixin["RigidSensorOptionsMixin<br/>(genesis/options/sensors/options.py)"]
    SensorOptions --> CameraBase["BaseCameraOptions<br/>(genesis/options/sensors/camera.py)"]
```

### Key Options Parameters

* `history_length`: Non-negative integer specifying buffer retention for temporal queries [genesis/options/sensors/options.py:90]().
* `delay`: Read delay in seconds [genesis/options/sensors/options.py:91]().
* `jitter`: Uniform random additive delay sampled in `[0, jitter)` [genesis/options/sensors/options.py:92]().
* `draw_debug`: Boolean flag to render debug shapes via the visualizer [genesis/options/sensors/options.py:93]().
* `entity_idx`: Global entity index assignment (`-1` for static elements) [genesis/options/sensors/options.py:95]().

**Sources:** [genesis/options/sensors/options.py:69-172]()

---

## Shared Metadata and Shared Context System

To minimize overhead, Genesis separates class-level state aggregation from cross-type resource sharing [genesis/engine/sensors/base_sensor.py:46-150]().

* **`SharedSensorMetadata`**: Aggregates time-related arrays and flags (`has_any_delay`, `has_any_jitter`) across all sensors of a **single type** [genesis/engine/sensors/base_sensor.py:46-61]().
* **`SimpleSensorMetadata`**: Extends shared metadata with imperfection fields (`resolution`, `bias`, `noise`, `random_walk`) [genesis/engine/sensors/base_sensor.py:78-98]().
* **`SharedSensorContext`**: Abstract base for resources shared across **different** sensor types (e.g., raycasting BVH acceleration structures owned by `SensorManager`) [genesis/engine/sensors/base_sensor.py:101-150]().

**Sources:** [genesis/engine/sensors/base_sensor.py:46-150]()

---

## Cache and Ring Buffer Pipeline

`SensorManager` maintains intermediate buffers, timeline ring buffers, and return-space caches to manage delays and history [genesis/engine/sensors/sensor_manager.py:31-57]().

### Pipeline Data Flow

```mermaid
graph LR
    GT["_ground_truth_intermediate_cache"] --> GTRing["_ground_truth_timeline_ring"]
    GTRing --> M_Ring["_measured_timeline_ring"]
    M_Ring --> ReturnRing["_measured_return_timeline_ring"]
    ReturnRing --> ReturnCache["_return_cache"]
```

### Buffer Components

| Buffer Field | Type | Description |
|--------------|------|-------------|
| `_ground_truth_intermediate_cache` | `dict[type[torch.dtype], torch.Tensor]` | Pre-`_post_process` intermediate storage space [genesis/engine/sensors/sensor_manager.py:30-31](). |
| `_measured_timeline_ring` | `dict[type[torch.dtype], TensorRingBuffer]` | Paired hardware/timeline ring buffers [genesis/engine/sensors/sensor_manager.py:41-42](). |
| `_measured_return_timeline_ring` | `dict[type[Sensor], TensorRingBuffer]` | Post-processing timeline rings for history/delay indexing [genesis/engine/sensors/sensor_manager.py:48-49](). |
| `_return_cache` | `dict[type[Sensor], torch.Tensor]` | Sliced destination exposed to user via `read()` [genesis/engine/sensors/sensor_manager.py:36](). |

**Sources:** [genesis/engine/sensors/sensor_manager.py:31-57]()

---

# Page: Rigid Sensors

# Rigid Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/sensors/base_sensor.py
- genesis/engine/sensors/camera.py
- genesis/engine/sensors/contact_force.py
- genesis/engine/sensors/imu.py
- genesis/engine/sensors/kinematic_tactile.py
- genesis/engine/sensors/raycaster.py
- genesis/engine/sensors/sensor_manager.py
- genesis/engine/sensors/temperature.py
- genesis/options/sensors/options.py
- genesis/utils/ring_buffer.py
- tests/ipc/test_rigid.py
- tests/sensors/test_imu.py

</details>



This page documents sensors that attach to rigid body entities to measure physical quantities like acceleration, contact forces, and tactile information. These sensors query state from the `RigidSolver` and can model realistic noise, bias, and delay. For raycasting and vision-based sensors, see [Raycaster and Vision Sensors](#6.3). For the overall sensor framework and manager, see [Sensor Architecture and Manager](#6.1).

## Overview

Rigid sensors are attached to specific links of `RigidEntity` objects and provide measurements of physical quantities in the simulation. Genesis provides several types of rigid sensors:

| Sensor Type | Measurement | Output Format | Typical Use Case |
|-------------|-------------|---------------|------------------|
| `IMU` | Linear acceleration, angular velocity, magnetic field | 3D vectors (`lin_acc`, `ang_vel`, `mag`) [genesis/engine/sensors/imu.py:117-121]() | Robot orientation and motion tracking |
| `Contact` | Binary contact detection | Boolean [genesis/engine/sensors/contact_force.py:147-150]() | Simple collision detection |
| `ContactForce` | Total contact force on link | 3D vector in local frame [genesis/engine/sensors/contact_force.py:61-101]() | Force feedback control |
| `KinematicTaxel` | Tactile penetration depth and spring-damper force | Per-probe penetration, force, torque [genesis/engine/sensors/kinematic_tactile.py:50-81]() | Robotic manipulation, tactile sensing |
| `TemperatureGrid` | 3D heat diffusion in rigid links | Temperature grid (Voxel-based) [genesis/engine/sensors/temperature.py:85-128]() | Thermal sensing and heat transfer |

All rigid sensors utilize a unified registration and update pipeline managed by the `SensorManager` [genesis/engine/sensors/sensor_manager.py:17-77]().

Sources: [genesis/engine/sensors/imu.py:25-80](), [genesis/engine/sensors/contact_force.py:61-101](), [genesis/engine/sensors/kinematic_tactile.py:50-81](), [genesis/engine/sensors/temperature.py:85-128](), [genesis/engine/sensors/sensor_manager.py:17-77]()

## Sensor Architecture

### Class Hierarchy

Genesis uses a mixin-based architecture to share functionality across sensor types, leveraging options mixins such as `KinematicSensorOptionsMixin` and `RigidSensorOptionsMixin` [genesis/options/sensors/options.py:123-172]().

```mermaid
graph TB
    Sensor["Sensor"]
    SimpleSensor["SimpleSensor"]
    RigidSensorMixin["RigidSensorMixin"]
    KinematicSensorMixin["KinematicSensorMixin"]
    IMUSensor["IMUSensor"]
    ContactSensor["ContactSensor"]
    ContactForceSensor["ContactForceSensor"]
    KinematicTaxel["KinematicTaxel"]
    TemperatureGridSensor["TemperatureGridSensor"]

    Sensor --> SimpleSensor
    SimpleSensor --> IMUSensor
    SimpleSensor --> ContactSensor
    SimpleSensor --> ContactForceSensor
    SimpleSensor --> KinematicTaxel
    SimpleSensor --> TemperatureGridSensor

    KinematicSensorMixin --> RigidSensorMixin
    RigidSensorMixin --> IMUSensor
    RigidSensorMixin --> ContactForceSensor
    RigidSensorMixin --> KinematicTaxel
    RigidSensorMixin --> TemperatureGridSensor
```

Sources: [genesis/engine/sensors/imu.py:123-152](), [genesis/engine/sensors/contact_force.py:147-152](), [genesis/engine/sensors/kinematic_tactile.py:20-39](), [genesis/engine/sensors/temperature.py:18-19](), [genesis/options/sensors/options.py:123-172]()

### Metadata and Shared State

All sensors of the same type share metadata through a `SharedSensorMetadata` object managed by `SensorManager` [genesis/engine/sensors/base_sensor.py:46-61]().

- `SharedSensorMetadata`: Base class for time-related state including `cache_sizes`, `delays_ts`, `history_lengths`, and `jitter_ts` [genesis/engine/sensors/base_sensor.py:46-61]().
- `SimpleSensorMetadata`: Extends base metadata with hardware imperfection parameters such as `resolution`, `bias`, `random_walk`, and `noise` [genesis/engine/sensors/base_sensor.py:78-99]().
- `RigidSensorMetadataMixin`: Adds rigid-specific state tensors for tracking attached links and offsets.

Sources: [genesis/engine/sensors/base_sensor.py:46-99](), [genesis/engine/sensors/imu.py:104-115](), [genesis/engine/sensors/contact_force.py:103-133]()

## Data Flow and Update Pipeline

The sensor update pipeline separates ground truth physics from measured noisy or delayed output via timeline rings (`TensorRingBuffer`) [genesis/engine/sensors/sensor_manager.py:38-49]().

### Update Cycle

```mermaid
graph TD
    Solver["RigidSolver"]
    Raw["_kernel_update_imu_raw_data"]
    GT_Ring["TensorRingBuffer"]
    Delay["_apply_delay"]
    Imperfections["_apply_hardware_imperfections"]
    Post["_post_process"]
    Read["read"]

    Solver --> Raw
    Raw --> GT_Ring
    GT_Ring --> Delay
    Delay --> Imperfections
    Imperfections --> Post
    Post --> Read
```

Sources: [genesis/engine/sensors/imu.py:25-80](), [genesis/engine/sensors/contact_force.py:61-101](), [genesis/engine/sensors/sensor_manager.py:38-49]()

## IMU Sensor

The `IMUSensor` provides linear acceleration, angular velocity, and magnetic field readings computed via `_kernel_update_imu_raw_data` [genesis/engine/sensors/imu.py:25-80]().

### IMU Physics Model
The accelerometer measures classical proper acceleration, accounting for gravity and spatial transport terms due to link position offsets [genesis/engine/sensors/imu.py:53-71]().

- **Linear Acceleration**: `local_acc = R_sensor^T * (a_link + alpha x r + omega x (omega x r) - g)` [genesis/engine/sensors/imu.py:69]()
- **Angular Velocity**: `local_ang = R_sensor^T * omega_link` [genesis/engine/sensors/imu.py:70]()
- **Magnetic Field**: `local_mag = R_sensor^T * mag_world` [genesis/engine/sensors/imu.py:71]()

Sources: [genesis/engine/sensors/imu.py:25-80]()

### Cross-Axis Coupling
IMUs support non-orthogonal axis misalignment modeling through `alignment_rot_matrix` [genesis/engine/sensors/imu.py:104-115](). The helper function `_get_cross_axis_coupling_to_alignment_matrix` converts scalars, vectors, or 3x3 rotation matrices into the required alignment tensor format [genesis/engine/sensors/imu.py:81-101]().

Sources: [genesis/engine/sensors/imu.py:81-115]()

## Contact and Force Sensors

### Contact Sensor
The `ContactSensor` evaluates whether an associated `RigidLink` participates in active contact pairs reported by the collider, returning boolean indicator tensors based on preconfigured thresholds [genesis/engine/sensors/contact_force.py:135-152]().

### Contact Force Sensor
The `ContactForceSensor` accumulates total contact forces acting on a specific link using `_kernel_get_contacts_forces` [genesis/engine/sensors/contact_force.py:61-101](). It transforms contact wrenches into the link's local frame while respecting counterpart link filters defined via `ContactFilterMetadataMixin` [genesis/engine/sensors/contact_force.py:26-59]().

Sources: [genesis/engine/sensors/contact_force.py:26-101](), [genesis/engine/sensors/contact_force.py:135-152]()

## Tactile and Probe Sensors

### Kinematic Taxel
`KinematicTaxel` and associated probe sensors evaluate contact penetration depths and spring-damper interactions [genesis/engine/sensors/kinematic_tactile.py:50-81](). The core penetration calculation is performed by `_func_query_contact_depth_penetration` utilizing Signed Distance Functions (SDF) [genesis/engine/sensors/kinematic_tactile.py:50-81](). Pre-filtering and optimization are handled by `_kernel_build_sensor_contact_idx` and `_kernel_build_sensor_geom_idx` [genesis/engine/sensors/kinematic_tactile.py:97-158]().

Sources: [genesis/engine/sensors/kinematic_tactile.py:50-158]()

## Temperature Sensors

The `TemperatureGrid` sensor models internal heat diffusion and thermal boundary conditions within rigid body voxel grids [genesis/engine/sensors/temperature.py:62-171]().

- **Diffusion**: Solved via batched semi-implicit Fast Fourier Transform (`_apply_diffusion_and_heat_generation`) with mirror padding to enforce Neumann (zero-flux) boundary conditions [genesis/engine/sensors/temperature.py:85-128]().
- **Surface and Contact Heat**: Computes polygon areas and heat transfer coefficients using utilities like `_qd_polygon_area_from_points_3d` [genesis/engine/sensors/temperature.py:130-171]().

Sources: [genesis/engine/sensors/temperature.py:62-171]()

---

# Page: Raycaster and Vision Sensors

# Raycaster and Vision Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/bvh.py
- genesis/engine/couplers/sap_coupler.py
- genesis/engine/sensors/point_cloud_tactile.py
- genesis/engine/sensors/probe.py
- genesis/engine/sensors/surface_distance_probe.py
- genesis/options/sensors/raycaster.py
- genesis/utils/raycast_qd.py
- genesis/vis/viewer_plugins/raycast.py
- tests/coupling/test_hybrid.py
- tests/rendering/test_interactive_viewer.py
- tests/sensors/test_raycaster.py
- tests/sensors/test_tactile.py

</details>



## Purpose and Scope

This page documents the raycasting sensor system and vision-based geometric query infrastructure in Genesis. The raycaster framework supports ray-casting sensors (`RaycasterSensor`), depth/LiDAR emulation, and visual/collision ray queries accelerated by a Linear Bounding Volume Hierarchy (`LBVH`). These capabilities enable range-based perception, obstacle detection, and interactive pick-and-place raycasting in simulation environments.

Sources: [genesis/engine/sensors/raycaster.py](), [genesis/engine/bvh.py:1-106](), [genesis/vis/viewer_plugins/raycast.py:34-149]()

---

## Architecture Overview

The raycaster architecture integrates spatial acceleration data structures with simulator solvers to perform parallel ray-triangle intersection queries across multiple environments.

### System Components and Code Mapping

The following diagram bridges natural language concepts to the underlying code entities (`RaycastContext`, `BVHContext`, `LBVH`, and ray-casting kernels) to aid in codebase navigation.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NS_Manager["Raycast Context Manager"]
        NS_BVH["Spatial Acceleration Tree"]
        NS_Kernel["Ray Intersector Kernel"]
    end

    subgraph "CodeEntitySpace"
        CE_Context["RaycastContext<br/>genesis/engine/sensors/raycaster.py"]
        CE_BVHContext["BVHContext<br/>genesis/engine/sensors/raycaster.py"]
        CE_LBVH["get_bvh_data<br/>genesis/engine/bvh.py"]
        CE_AABB["BVHState<br/>genesis/engine/bvh.py"]
        CE_CastKernel["bvh_ray_cast<br/>genesis/utils/raycast_qd.py"]
    end

    NS_Manager --> CE_Context
    CE_Context --> CE_BVHContext
    NS_BVH --> CE_LBVH
    CE_LBVH --> CE_AABB
    NS_Kernel --> CE_CastKernel
```

Title: "Raycasting Subsystem Architecture"

Sources: [genesis/engine/sensors/raycaster.py](), [genesis/engine/bvh.py:46-106](), [genesis/utils/raycast_qd.py:41-120]()

---

## RaycastContext and BVH Management

The `RaycastContext` is a shared context that manages per-simulator collision and visual raycast BVHs across active sensors.

### BVHContext Structure

Each active solver mesh category is tracked via a `BVHContext`:
- **`bvh`**: The `LBVH` instance managing hierarchical bounding boxes (`BVHData`) [genesis/engine/bvh.py:39-45]().
- **`aabb`**: The underlying AABB container tracking leaf bounds [genesis/engine/bvh.py:1-10]().
- **`maybe_static`**: Flag indicating whether geometry is static (fixed links), allowing Genesis to skip per-step BVH rebuilds.
- **`rebuild_subscriber`**: Lazy subscriber monitoring geometry updates (`set_pos`, `set_quat`, `set_vverts`) for static entries.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NL_Tree["Tree Setup and Leaf Sizing"]
        NL_State["State and Config Structs"]
    end

    subgraph "CodeEntitySpace"
        CE_GetBVH["get_bvh_data<br/>genesis/engine/bvh.py"]
        CE_BVHData["BVHData<br/>genesis/engine/bvh.py"]
        CE_BVHState["BVHState<br/>genesis/utils/array_class.py"]
        CE_StaticConfig["BVHStaticConfig<br/>genesis/utils/array_class.py"]
    end

    NL_Tree --> CE_GetBVH
    CE_GetBVH --> CE_BVHData
    CE_BVHData --> CE_BVHState
    CE_BVHData --> CE_StaticConfig
```

Title: "BVH Initialization and Data Flow"

Sources: [genesis/engine/bvh.py:39-106](), [genesis/engine/sensors/raycaster.py]()

---

## BVH Acceleration and Geometric Queries

Genesis implements a parallel Linear Bounding Volume Hierarchy (`LBVH`) [genesis/engine/bvh.py:1-10]() to accelerate intersection tests for rays and bounding boxes.

### Key Raycasting Kernels

Ray queries execute on GPU/CPU backends using Quadrants kernels defined in `genesis/utils/raycast_qd.py`:
- **`bvh_ray_cast`**: Performs non-recursive traversal of the BVH tree using a fixed stack (`STACK_SIZE = 64`) to find the closest triangle intersection [genesis/utils/raycast_qd.py:41-120]().
- **`ray_projection`**: Computes axis permutations and shear mappings for watertight ray testing [genesis/utils/raycast_qd.py:122-160]().
- **`ray_triangle_intersection`**: Executes the robust ray-triangle intersection algorithm [genesis/utils/raycast_qd.py:163-191]().

### Acceleration Pipeline

```mermaid
graph TD
    subgraph "Acceleration Setup"
        AABB_Class["BVHData<br/>genesis/engine/bvh.py"]
        LBVH_Class["get_bvh_data<br/>genesis/engine/bvh.py"]
    end

    subgraph "Traversal & Intersection"
        CastKernel["bvh_ray_cast<br/>genesis/utils/raycast_qd.py"]
        ProjKernel["ray_projection<br/>genesis/utils/raycast_qd.py"]
        TriIntersect["ray_triangle_intersection<br/>genesis/utils/raycast_qd.py"]
    end

    AABB_Class --> LBVH_Class
    LBVH_Class --> CastKernel
    CastKernel --> ProjKernel
    ProjKernel --> TriIntersect
```

Title: "Raycasting Acceleration Pipeline"

Sources: [genesis/engine/bvh.py:39-106](), [genesis/utils/raycast_qd.py:41-191]()

---

## Viewer Integration and Single-Ray Casting

The interactive viewer provides real-time cursor raycasting via the `Raycaster` class [genesis/vis/viewer_plugins/raycast.py:33-149](). It encapsulates batched ray targets and handles cross-environment reduction in PyTorch.

### Raycaster Target and Execution

- **`RaycastTarget`**: Associates a kinematic solver, `BVHState`, `BVHStaticConfig`, result buffers, and optional visual face masks [genesis/vis/viewer_plugins/raycast.py:22-32]().
- **`Raycaster.update()`**: Refreshes per-env vertex positions, AABBs, and rebuilds every BVH using `kernel_refresh_collision_bvh` or `kernel_refresh_visual_bvh` [genesis/vis/viewer_plugins/raycast.py:104-136]().
- **`Raycaster.cast()`**: Casts a single ray against the BVH of each environment in parallel and reduces across environments to return the closest `RayHit` [genesis/vis/viewer_plugins/raycast.py:137-149]().

Sources: [genesis/vis/viewer_plugins/raycast.py:22-149]()

---

## Ray Patterns and Configuration

Sensors and raycasters support multiple ray distribution configurations defined in option schemas [genesis/options/sensors/raycaster.py:1-187]`:
1. **`GridPattern`**: Planar 2D grid of rays in the sensor coordinate system defined by resolution, size, and direction [genesis/options/sensors/raycaster.py:58-100]().
2. **`SphericalPattern`**: Omni-directional configurations for LiDAR emulation, supporting uniform spacing via count (`n_points`, `fov`) or angular resolution [genesis/options/sensors/raycaster.py:146-187]().
3. **`RaycastPattern`**: Base class handling ray direction and start position buffers across return shapes [genesis/options/sensors/raycaster.py:11-54]().

Static optimization checks geometry mutations via `BVHContext` to bypass redundant per-step BVH rebuilds when geometry remains fixed.

Sources: [genesis/options/sensors/raycaster.py:1-187](), [genesis/engine/sensors/raycaster.py]()

---

# Page: Tactile Sensors

# Tactile Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/sensors/tactile_franka.py
- examples/sensors/tactile_sandbox.py
- genesis/engine/sensors/point_cloud_tactile.py
- genesis/engine/sensors/probe.py
- genesis/engine/sensors/surface_distance_probe.py
- genesis/options/recorders.py
- genesis/options/sensors/raycaster.py
- genesis/options/sensors/tactile.py
- genesis/recorders/base_recorder.py
- genesis/recorders/plotters.py
- genesis/recorders/recorder_manager.py
- genesis/utils/raycast_qd.py
- genesis/vis/viewer_plugins/raycast.py
- tests/coupling/test_hybrid.py
- tests/rendering/test_interactive_viewer.py
- tests/sensors/test_raycaster.py
- tests/sensors/test_tactile.py

</details>



Tactile sensors in Genesis provide rich information about contact interactions, enabling robots to perceive and react to their environment with greater fidelity. This page details the implementation of kinematic and point-cloud based tactile sensors, as well as surface distance probes. It covers their underlying mechanisms, data processing, and how they integrate into the Genesis simulation framework.

Sources: [genesis/engine/sensors/point_cloud_tactile.py:1-51](), [genesis/options/sensors/tactile.py:1-561]()

---

## Kinematic Tactile Sensors

Kinematic tactile sensors, such as `KinematicTaxelSensor` and `ContactDepthProbeSensor`, measure contact properties based on geometric penetration and predefined stiffness models. They are particularly useful for applications requiring precise contact force and depth information.

### Contact Depth Probe

The `ContactDepthProbeSensor` measures the maximum penetration depth of a probe into an object. It uses a dual-radius approach to calculate penetration, considering both a ground truth radius and a potentially noised measured radius.

#### Implementation Details

The core logic for querying contact depth penetration is encapsulated in the `_func_query_contact_depth_penetration` Quadrants function [genesis/engine/sensors/kinematic_tactile.py:49-81](). This function iterates over the unique opposing geometries in contact with the sensor's link and calculates the signed distance field (SDF) to determine penetration.

To efficiently process contacts, Genesis builds a compact list of contacts per sensor using `_kernel_build_sensor_contact_idx` [genesis/engine/sensors/kinematic_tactile.py:97-133]() and a deduplicated list of opposing geoms using `_kernel_build_sensor_geom_idx` [genesis/engine/sensors/kinematic_tactile.py:136-158](). These kernels run on Quadrants, leveraging GPU parallelism.

Sources: [genesis/engine/sensors/probe.py:1-146]()

### Kinematic Taxel

The `KinematicTaxelSensor` extends the concept of contact depth by modeling normal stiffness, normal damping, shear, and twist. It provides a more comprehensive force/torque reading based on probe penetration and deformation.

#### Implementation Details

`KinematicTaxelSensor` inherits from `ContactDepthQuerySensorMixin` and `ViscoelasticHysteresisMixin`, allowing it to leverage the contact depth query mechanism and apply viscoelastic hysteresis models to its readings [genesis/engine/sensors/tactile.py:54-83](). It also incorporates `SpatialCrosstalkMixin` for modeling mechanical coupling between taxels [genesis/options/sensors/tactile.py:105-155]().

The sensor calculates forces and torques based on the penetration depth and a set of configurable parameters like `normal_stiffness`, `normal_damping`, `shear_scalar`, and `twist_scalar` [genesis/options/sensors/tactile.py:105-155]().

Sources: [genesis/options/sensors/tactile.py:54-155]()

### Kinematic Tactile Sensor Architecture and Data Flow

```mermaid
graph TD
    SensorManager["SensorManager"] --> KinematicTaxelSensor["KinematicTaxelSensor / ContactDepthProbeSensor"]
    KinematicTaxelSensor --> ProbeSensorMixin["ProbeSensorMixin"]
    ProbeSensorMixin --> ProbeSensorMetadataMixin["ProbeSensorMetadataMixin"]
    ProbeSensorMetadataMixin --> QuadKernels["Quadrants Kernels"]
    QuadKernels --> BuildContactIdx["_kernel_build_sensor_contact_idx"]
    QuadKernels --> BuildGeomIdx["_kernel_build_sensor_geom_idx"]
    QuadKernels --> QueryPenetration["_func_query_contact_depth_penetration"]
    QueryPenetration --> SDFQueries["SDF Queries via collider_info.sdf"]
    QueryPenetration --> RawPenetration["Raw Penetration Data"]
    RawPenetration --> ViscoelasticHysteresisMixin["ViscoelasticHysteresisMixin"]
    ViscoelasticHysteresisMixin --> SpatialCrosstalkMixin["SpatialCrosstalkMixin"]
    SpatialCrosstalkMixin --> NoiseModel["Noise and Delay Modeling"]
    NoiseModel --> ProcessedData["Processed Sensor Data"]
    ProcessedData --> KinematicTaxelSensor
```
Title: "Kinematic Tactile Sensor Data Flow"
Sources:
[genesis/engine/sensors/probe.py:32-68]()
[genesis/options/sensors/tactile.py:54-155]()

---

## Point-Cloud Tactile Sensors

Point-cloud tactile sensors, such as `ElastomerTaxelSensor` and `ProximityTaxelSensor`, simulate the deformation of a compliant material (like an elastomer) or detect proximity based on sampled points on the surface of objects.

### Elastomer Taxel

The `ElastomerTaxelSensor` simulates the deformation of an elastomer layer, providing marker displacements as output. It uses a point cloud sampling approach to detect contact and then applies a hydro-shear dilation model to compute the elastomer's response.

#### Implementation Details

The `ElastomerTaxelSensor` samples points on the surface of tracked links using `sample_mesh_point_cloud` [genesis/utils/point_cloud.py](). These points are then used to query the closest points on contacting objects. The sensor leverages a chunked BVH (Bounding Volume Hierarchy) for efficient closest-point queries, built using `build_static_chunk_bvh` [genesis/engine/sensors/tactile_shared.py:290-300]().

The core of the elastomer simulation involves a hydro-shear dilation model governed by parameters such as `lambda_d` (dilation stiffness), `lambda_s` (shear stiffness), and `compressibility`. The `GridFFTMeta` NamedTuple [genesis/engine/sensors/point_cloud_tactile.py:86-108]() stores parameters for the grid FFT convolution used in the dilation process.

Sources: [genesis/engine/sensors/point_cloud_tactile.py:67-109]()

### Proximity Taxel

The `ProximityTaxelSensor` detects the proximity of objects to its probes. It uses a point cloud to sample the surface of tracked links and calculates forces and torques based on the distance to nearby objects.

#### Implementation Details

Similar to `ElastomerTaxelSensor`, `ProximityTaxelSensor` utilizes point cloud sampling and BVH traversal for efficient queries. It computes forces and torques based on `stiffness`, `shear_coupling`, and `twist_scalar` parameters. Candidate geometries are filtered per sensor using `_build_candidate_geom_mask` [genesis/engine/sensors/point_cloud_tactile.py:110-129]().

Sources: [genesis/engine/sensors/point_cloud_tactile.py:110-129]()

### Point-Cloud Tactile Sensor Architecture and Data Flow

```mermaid
graph TD
    SensorManager["SensorManager"] --> PointCloudSensor["ElastomerTaxelSensor / ProximityTaxelSensor"]
    PointCloudSensor --> ProbeSensorMixin["ProbeSensorMixin"]
    ProbeSensorMixin --> ProbeSensorMetadataMixin["ProbeSensorMetadataMixin"]
    ProbeSensorMetadataMixin --> PointSampling["sample_mesh_point_cloud"]
    PointSample["Sampled Points"] --> BVHBuild["build_static_chunk_bvh"]
    BVHBuild --> BVHData["ChunkedBVHData & BVHMetadata"]
    BVHData --> ClosestQueries["Closest Point Queries"]
    ClosestQueries --> HydroShear["GridFFTMeta & Hydro-Shear Dilation"]
    HydroShear --> Hysteresis["ViscoelasticHysteresisMixin"]
    Hysteresis --> Crosstalk["SpatialCrosstalkMixin"]
    Crosstalk --> NoiseDelay["Noise and Delay Modeling"]
    NoiseDelay --> ProcessedOutput["Processed Sensor Data"]
    ProcessedOutput --> PointCloudSensor
```
Title: "Point-Cloud Tactile Sensor Data Flow"
Sources:
[genesis/engine/sensors/point_cloud_tactile.py:86-129]()
[genesis/engine/sensors/probe.py:32-68]()

---

## Surface Distance Probes

The `SurfaceDistanceProbeSensor` measures the distance from a set of probes to the nearest surface of tracked objects. This is useful for non-contact proximity sensing or for obtaining a dense distance field around an object.

### Implementation Details

The `SurfaceDistanceProbeSensor` constructs a BVH over the triangles of tracked mesh geometries (`TriangleMeshBVH`) to efficiently locate the closest point on a surface for each probe [genesis/engine/sensors/surface_distance_probe.py:36-47](). 

The `append_sensor` method populates the BVH structure by combining triangles from all geoms of the tracked links using `build_static_chunk_bvh` [genesis/engine/sensors/tactile_shared.py:290-300](). The helper function `closest_point_on_triangle` [genesis/utils/raycast_qd.py]() is invoked in Quadrants to compute exact distances.

Sources: [genesis/engine/sensors/surface_distance_probe.py:36-142]()

### Surface Distance Probe Data Flow

```mermaid
graph TD
    SensorManager["SensorManager"] --> SurfaceProbe["SurfaceDistanceProbeSensor"]
    SurfaceProbe --> ProbeSensorMixin["ProbeSensorMixin"]
    ProbeSensorMixin --> ProbeSensorMetadataMixin["ProbeSensorMetadataMixin"]
    ProbeSensorMetadataMixin --> MeshBVH["TriangleMeshBVH (BVHMetadata)"]
    MeshBVH --> AppendSensor["append_sensor()"]
    AppendSensor --> ChunkGeoms["get_mesh_geom_chunks()"]
    ChunkGeoms --> BuildBVH["build_static_chunk_bvh()"]
    BuildBVH --> ClosestQueries["Closest Point Queries"]
    ClosestQueries --> TriangleKernel["closest_point_on_triangle()"]
    TriangleKernel --> DistanceOutput["Surface Distances & Nearest Points"]
    DistanceOutput --> NoiseModel["Noise and Delay Pipeline"]
    NoiseModel --> FinalData["Final Sensor Output"]
    FinalData --> SurfaceProbe
```
Title: "Surface Distance Probe Data Flow"
Sources:
[genesis/engine/sensors/surface_distance_probe.py:36-142]()
[genesis/engine/sensors/probe.py:32-68]()

---

# Page: Sensor Noise and Delay Modeling

# Sensor Noise and Delay Modeling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/sensors/base_sensor.py
- genesis/engine/sensors/camera.py
- genesis/engine/sensors/contact_force.py
- genesis/engine/sensors/imu.py
- genesis/engine/sensors/kinematic_tactile.py
- genesis/engine/sensors/raycaster.py
- genesis/engine/sensors/sensor_manager.py
- genesis/engine/sensors/temperature.py
- genesis/options/sensors/options.py
- genesis/utils/ring_buffer.py
- tests/ipc/test_rigid.py
- tests/sensors/test_imu.py

</details>



This document describes Genesis's sensor noise and delay modeling system, which simulates realistic measurement imperfections in sensors such as IMU, contact force, and tactile sensors. The noise pipeline applies multiple sources of error (bias, random walk, white noise, resolution quantization) and temporal effects (delay, jitter) to ground truth sensor readings.

For information about the overall sensor architecture and sensor types, see [Sensor Architecture and Manager](#6.1). For specific sensor implementations, see [Rigid Sensors](#6.2) and [Raycaster and Vision Sensors](#6.3).

## Overview

The noise and delay system is implemented through a pipeline that allows any sensor to incorporate realistic measurement characteristics. The system operates on shared sensor caches, applying noise models efficiently across all sensors of the same type in parallel.

```mermaid
graph TB
    subgraph "Ground_Truth_Computation"
        Physics["Physics Simulation State"]
        UpdateGT["_update_shared_cache()"]
        GTIntermediate["_ground_truth_intermediate_cache"]
    end
    
    subgraph "Temporal_Delay_System"
        TimelineRing["_measured_timeline_ring<br/>(TensorRingBuffer)"]
        DelayParams["delays_ts, jitter_ts"]
        History["history_length"]
    end
    
    subgraph "Hardware_Noise_Pipeline"
        ApplyHardware["_apply_hardware_imperfections()"]
        AddNoise["_add_noise_drift_bias()"]
        Quantize["_quantize_to_resolution()"]
        ReturnCache["_return_cache<br/>(Measured Data)"]
    end
    
    subgraph "Noise_Sources"
        Bias["Constant Bias"]
        WhiteNoise["White Noise"]
        RandomWalk["Random Walk Drift"]
        Resolution["Resolution Quantization"]
    end
    
    Physics --> UpdateGT
    UpdateGT --> GTIntermediate
    GTIntermediate --> TimelineRing
    TimelineRing --> ApplyHardware
    DelayParams --> ApplyHardware
    ApplyHardware --> AddNoise
    Bias --> AddNoise
    WhiteNoise --> AddNoise
    RandomWalk --> AddNoise
    AddNoise --> Quantize
    Resolution --> Quantize
    Quantize --> ReturnCache
```

**Diagram: Sensor Noise and Delay Pipeline Overview**

Sources: [genesis/engine/sensors/base_sensor.py:1-100](), [genesis/engine/sensors/sensor_manager.py:17-57]()

## Configuration Options

### SensorOptions

The `SensorOptions` class provides the base temporal configuration for all sensors.

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `history_length` | `NonNegativeInt` | `0` | Length of history to store in the return-space ring buffer. |
| `delay` | `NonNegativeFloat` | `0.0` | Read delay in seconds. Data read will be outdated by this amount. |
| `jitter` | `NonNegativeFloat` | `0.0` | Jitter in seconds modeled as random additive delay sampled uniformly in `[0, jitter)`. |

**Validation Rules:**
- `jitter` must be `<= delay` [genesis/options/sensors/options.py:103-105]().
- `delay` triggers a warning if it is not a multiple of simulation `dt` [genesis/options/sensors/options.py:112-119]().

Sources: [genesis/options/sensors/options.py:69-121]()

### SimpleSensorOptions

Analog sensors with noise characteristics inherit from `SimpleSensorOptions` (`genesis/options/sensors/options.py:171-200`()).

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `resolution` | `float` or array | `0.0` | Measurement resolution (smallest increment). |
| `bias` | `float` or array | `0.0` | Constant additive bias. |
| `noise` | `float` or array | `0.0` | Standard deviation of white noise. |
| `random_walk` | `float` or array | `0.0` | Standard deviation of bias drift accumulation. |

Sources: [genesis/options/sensors/options.py:171-200]()

## Shared Metadata Architecture

### SimpleSensorMetadata

The `SimpleSensorMetadata` class stores shared noise parameters for all sensors of a given type. This enables efficient parallel processing of noise application across batched environments (`genesis/engine/sensors/base_sensor.py:78-100`()).

```mermaid
graph LR
    subgraph "SimpleSensorMetadata"
        Resolution["resolution<br/>torch.Tensor (B, total_cache)"]
        Bias["bias<br/>torch.Tensor (B, total_cache)"]
        Noise["noise<br/>torch.Tensor (B, total_cache)"]
        RandomWalk["random_walk<br/>torch.Tensor (B, total_cache)"]
        CurRandomWalk["_cur_random_walk<br/>torch.Tensor (B, total_cache)"]
        JitterTS["jitter_ts<br/>torch.Tensor (B, n_sensors)"]
        HasDelay["has_any_delay: bool"]
        HasNoise["has_any_noise: bool"]
    end
```

**Diagram: SimpleSensorMetadata Tensors**

| Field | Shape | Type | Description |
|-------|-------|------|-------------|
| `resolution` | `(B, total_cache)` | `torch.Tensor` | Quantization resolution per element. |
| `bias` | `(B, total_cache)` | `torch.Tensor` | Constant bias per element. |
| `noise` | `(B, total_cache)` | `torch.Tensor` | White noise std dev per element. |
| `random_walk` | `(B, total_cache)` | `torch.Tensor` | Random walk std dev per element. |
| `_cur_random_walk` | `(B, total_cache)` | `torch.Tensor` | Accumulated random walk state. |
| `jitter_ts` | `(B, n_sensors)` | `torch.Tensor` | Jitter std dev in timesteps. |
| `has_any_delay` | N/A | `bool` | Flag to skip delay logic if zero for all sensors. |

Sources: [genesis/engine/sensors/base_sensor.py:46-100]()

## Delay Implementation

### Ring Buffer (`TensorRingBuffer`)

The `TensorRingBuffer` class is the core utility for storing historical sensor data (`genesis/utils/ring_buffer.py:6-23`()). It manages a circular buffer of tensors without reallocating memory each step.

```mermaid
graph TB
    subgraph "TensorRingBuffer"
        Buffer["buffer: torch.Tensor<br/>(N, B, cache_size)"]
        IdxPtr["_idx: torch.Tensor (0D)<br/>Current write pointer"]
    end
    
    subgraph "Core_Methods"
        Set["set(tensor)<br/>Writes to current _idx"]
        Rotate["rotate()<br/>Advances _idx = (_idx + 1) % N"]
        At["at(idx, ...)<br/>Reads relative to current"]
    end
    
    SensorManager["SensorManager.step()"] --> Rotate
    UpdateCache["_update_shared_cache()"] --> Set
    Read["Sensor.read()"] --> At
```

**Diagram: TensorRingBuffer Operations**

The `SensorManager` maintains several types of ring buffers (`genesis/engine/sensors/sensor_manager.py:38-51`()):
- `_ground_truth_timeline_ring`: Pre-transform ground truth data.
- `_measured_timeline_ring`: Post-transform, pre-noise data.
- `_measured_return_timeline_ring`: Post-everything data for history queries.

Sources: [genesis/utils/ring_buffer.py:6-158](), [genesis/engine/sensors/sensor_manager.py:17-57]()

### Delay Sampling

Delay is applied by sampling from the `_measured_return_timeline_ring` using the sensor's `delay_ts`.

```python
# Relative indexing logic in TensorRingBuffer
rel_idx = (self._idx - idx) % self.N
tensor = self.buffer[(rel_idx, *others_idx)]
```

If a sensor has a non-zero delay, `SensorManager` samples the ring buffer into the `_return_cache` during the step update.

Sources: [genesis/utils/ring_buffer.py:74-81](), [genesis/engine/sensors/sensor_manager.py:38-51]()

### Jitter Implementation

Jitter adds a random additive delay sampled uniformly in `[0, jitter_ts)` each step.
- Jitter is stored as a standard deviation/range in `jitter_ts` (`genesis/engine/sensors/base_sensor.py:54-54`()).
- It is sampled into `cur_jitter_ts` (if applicable) and added to the base `delay_ts` during sampling.

Sources: [genesis/engine/sensors/base_sensor.py:46-61](), [genesis/options/sensors/options.py:90-95]()

## Noise Application Pipeline

### Sequence of Imperfections

For sensors deriving from `SimpleSensor`, hardware imperfection transformations are applied to convert ground truth into measured data.

```mermaid
graph LR
    GT[Ground Truth] --> RW[Random Walk]
    RW --> WN[White Noise]
    WN --> Bias[Bias]
    Bias --> Quant[Quantization]
    Quant --> Measured[Measured Data]
```

**1. Random Walk Update**: Accumulate bias drift.
**2. White Noise**: Add per-sample random noise.
**3. Bias**: Add constant offset.
**4. Quantization**: Round to specified resolution.

Sources: [genesis/engine/sensors/base_sensor.py:101-150]()

## Update Flow and Data Movement

The `SensorManager` orchestrates the flow of data through these buffers every simulation step.

```mermaid
sequenceDiagram
    participant SM as SensorManager
    participant RB as TensorRingBuffer
    participant S as Sensor
    
    SM->>RB: rotate() all timeline rings
    SM->>S: _update_shared_cache()
    S->>S: Compute Physics GT
    S->>SM: Write to _ground_truth_intermediate_cache
    
    Note over SM, S: If uses_ring_pipeline:
    SM->>RB: set() current GT to _ground_truth_timeline_ring
    SM->>S: _apply_transform()
    S->>SM: Write to _measured_timeline_ring
    
    Note over SM, S: Final Post-Processing:
    SM->>S: _apply_hardware_imperfections() (Noise)
    SM->>S: _post_process() (Dtype/Shape conversion)
    SM->>RB: set() to _measured_return_timeline_ring
```

**Diagram: Sensor Data Update Sequence**

Sources: [genesis/engine/sensors/sensor_manager.py:17-77](), [genesis/engine/sensors/base_sensor.py:101-150]()

## Summary of Key Classes

| Class | File | Role |
|-------|------|------|
| `TensorRingBuffer` | `genesis/utils/ring_buffer.py` | Circular storage for delay and history. |
| `SensorManager` | `genesis/engine/sensors/sensor_manager.py` | Orchestrates batch updates and ring rotation. |
| `SimpleSensor` | `genesis/engine/sensors/base_sensor.py` | Implements the noise pipeline (`_apply_hardware_imperfections`). |
| `SimpleSensorMetadata` | `genesis/engine/sensors/base_sensor.py` | Container for batched noise/bias/resolution tensors. |
| `SensorOptions` | `genesis/options/sensors/options.py` | Base configuration for temporal parameters. |
| `SimpleSensorOptions` | `genesis/options/sensors/options.py` | Configuration for noise parameters. |

Sources: [genesis/engine/sensors/base_sensor.py:46-100](), [genesis/engine/sensors/sensor_manager.py:17-57](), [genesis/utils/ring_buffer.py:6-23](), [genesis/options/sensors/options.py:69-121]()

---

# Page: Utilities and Tools

# Utilities and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/logging/logger.py
- genesis/utils/geom.py
- genesis/utils/image_exporter.py
- tests/core/test_utils.py

</details>



This document provides an overview of the utility functions, data structures, and helper tools that support the Genesis simulation engine. These utilities bridge the gap between raw asset data (meshes, robot descriptions) and the optimized representations required by the compute backends.

For detailed documentation on specific sub-systems, refer to the child pages:
- [Geometric Utilities](#7.1) — Document 3D math utilities (quaternions, rotation matrices, transforms) with dual Quadrants/PyTorch/NumPy implementations.
- [Mesh Processing Pipeline](#7.2) — Explain mesh loading, convex decomposition, SDF generation, decimation, watertightening, tetrahedralization, and caching mechanisms.
- [Data Structures and Array Classes](#7.3) — Document the `array_class` module, `DataKind`, `StructRigidGlobalInfo`, state containers, datatypes and serialization helpers.
- [Path Planning and Inverse Kinematics](#7.4) — Explain the RRT implementation, inverse kinematics solver, collision checking integration, and motion planning utilities.
- [Compute Backend and Quadrants Integration](#7.5) — Document Quadrants kernel compilation, caching, backend selection (CPU/CUDA/ROCm/Metal), profiling tools, logging, and type system integration.
- [Recorders and Data Export](#7.6) — Document the recorder framework (plotters, file writers, video encoding) and recorder options for logging simulation data.

---

## System Utilities and Infrastructure

Genesis includes a suite of low-level utilities to manage the execution environment, hardware detection, error handling, and logging infrastructure.

### Hardware and Backend Detection
The system automatically detects available compute resources (CUDA, ROCm/HIP, Metal, or CPU) to configure the Quadrants and PyTorch backends.

```mermaid
graph TD
    subgraph "HardwareDetectionSpace"
        Init["gs.init()"]
        GetDev["get_device(backend)"]
        CPUInfo["cpuinfo.get_cpu_info()"]
        TorchDev["torch.cuda.is_available()"]
    end

    subgraph "CodeEntitySpace"
        B_CUDA["gs.cuda"]
        B_AMDGPU["gs.amdgpu"]
        B_METAL["gs.metal"]
        B_CPU["gs.cpu"]
    end

    Init --> GetDev
    GetDev --> CPUInfo
    GetDev --> TorchDev
    TorchDev -->|"torch.version.hip"| B_AMDGPU
    TorchDev -->|"torch.version.cuda"| B_CUDA
    TorchDev -->|"sys.platform == 'darwin'"| B_METAL
    CPUInfo --> B_CPU
```
Sources: [genesis/utils/misc.py:168-207](), [genesis/__init__.py:105-127]()

### State Validation Decorators
To ensure simulation integrity, Genesis uses Python decorators to enforce lifecycle states [genesis/utils/misc.py:114-144]():
- `@assert_initialized`: Ensures `gs.init()` was called before class instantiation [genesis/utils/misc.py:114-124]().
- `@assert_built`: Ensures the `Scene` or entity is built before calling simulation methods [genesis/utils/misc.py:137-144]().
- `@assert_unbuilt`: Prevents structural modifications after the scene has been finalized [genesis/utils/misc.py:127-134]().

---

## 7.1 Geometric Utilities

Genesis provides comprehensive 3D math and transformation routines implemented across Quadrants kernels, PyTorch tensors, and NumPy arrays. Functions such as quaternion conversions, Euler angle mappings, and rigid transformations support batched operations and automatic differentiation via Quadrants [genesis/utils/geom.py:1-207]().

For details, see [Geometric Utilities](#7.1).

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        InputVec["Vector & Rotation"]
        Conv["Quaternion / Euler / Matrix"]
        Transform["Spatial Transformations"]
    end

    subgraph "CodeEntitySpace"
        Q_XyzToQuat["gu.qd_xyz_to_quat"]
        Q_QuatToR["gu.qd_quat_to_R"]
        Q_Trans["gu.qd_transform_by_quat_fast"]
    end

    InputVec --> Conv
    Conv --> Q_XyzToQuat
    Conv --> Q_QuatToR
    Conv --> Transform
    Transform --> Q_Trans
```
Sources: [genesis/utils/geom.py:71-120](), [tests/core/test_utils.py:122-135]()

---

## 7.2 Mesh Processing Pipeline

The mesh pipeline handles the ingestion, simplification, convex decomposition (CoACD), signed distance field (SDF) generation, and tetrahedralization of 3D geometry assets. Results are cached persistently to accelerate subsequent startup phases.

For details, see [Mesh Processing Pipeline](#7.2).

Sources: [genesis/engine/mesh.py:17-418]()

---

## 7.3 Data Structures and Array Classes

The `array_class` module manages structured states and metadata arrays across CPU and GPU memory. It includes core state containers and descriptors such as `RigidInfo`, `DynState`, and `ConstraintState` [genesis/utils/array_class.py:1-146]().

For details, see [Data Structures and Array Classes](#7.3).

```mermaid
graph TD
    subgraph "DataStructureSpace"
        AC["genesis.utils.array_class"]
        RI["RigidInfo"]
        DS["DynState"]
        CS["ConstraintState"]
        DI["DynInfo"]
    end

    subgraph "CodeEntitySpace"
        RI_Struct["StructRigidGlobalInfo"]
        DS_Struct["DynStateContainer"]
        CS_Struct["ConstraintStateContainer"]
        DI_Struct["DynInfoContainer"]
    end

    AC --> RI
    AC --> DS
    AC --> CS
    AC --> DI
    RI --> RI_Struct
    DS --> DS_Struct
    CS --> CS_Struct
    DI --> DI_Struct
```
Sources: [genesis/utils/array_class.py:1-146]()

---

## 7.4 Path Planning and Inverse Kinematics

Path planning utilities provide algorithms like RRT (Rapidly-exploring Random Tree) combined with analytical and numerical inverse kinematics (IK) solvers integrated directly with collision checking modules.

For details, see [Path Planning and Inverse Kinematics](#7.4).

Sources: [tests/core/test_utils.py:1-32]()

---

## 7.5 Compute Backend and Quadrants Integration

The compute backend layer handles hardware abstraction, kernel compilation, caching, and dispatching via Quadrants. It supports multiple backends (CPU, CUDA, ROCm, Metal) and manages profiling, precision configurations, and formatted console logging via `GenesisFormatter` and `Logger` [genesis/logging/logger.py:13-74]().

For details, see [Compute Backend and Quadrants Integration](#7.5).

```mermaid
graph TD
    subgraph "LoggingAndBackendSpace"
        Log["genesis.logging.Logger"]
        Fmt["GenesisFormatter"]
        Cache["register_cache_clear"]
    end

    subgraph "CodeEntitySpace"
        L_Init["Logger.__init__"]
        L_Banner["Logger.banner"]
        F_Format["GenesisFormatter.format"]
    end

    Log --> L_Init
    Log --> L_Banner
    Fmt --> F_Format
```
Sources: [genesis/logging/logger.py:13-74](), [genesis/utils/geom.py:14]()

---

## 7.6 Recorders and Data Export

The recording framework allows users to log simulation streams, render videos, export frame images asynchronously via thread pools (`FrameImageExporter`), and generate real-time plots [genesis/utils/image_exporter.py:64-136]().

For details, see [Recorders and Data Export](#7.6).

```mermaid
graph LR
    subgraph "RecordingSpace"
        Exporter["FrameImageExporter"]
        ExportAll["export_frame_all_cameras"]
        ExportSingle["export_frame_single_camera"]
    end

    subgraph "CodeEntitySpace"
        Pool["ThreadPoolExecutor"]
        PILWrite["Image.save"]
    end

    Exporter --> ExportAll
    ExportAll --> ExportSingle
    ExportSingle --> Pool
    Pool --> PILWrite
```
Sources: [genesis/utils/image_exporter.py:64-136]()

---

## Caching System

Genesis implements persistent caching mechanisms to eliminate redundant computational overhead during asset loading and kernel compilation:
- **Geometric Cache**: Stores CoACD decomposition and tetrahedralization outputs in `.cache/genesis/` [genesis/utils/geom.py:14]().
- **Compute Cache**: Manages Quadrants compiled binaries and kernel artifacts [genesis/utils/geom.py:14]().

---

# Page: Geometric Utilities

# Geometric Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/logging/logger.py
- genesis/utils/geom.py
- genesis/utils/image_exporter.py
- tests/core/test_utils.py

</details>



This page documents Genesis's geometric transformation utilities, which provide a unified interface for rotation representations, spatial transformations, and coordinate frame conversions across multiple computational backends (Quadrants, NumPy, PyTorch).

**Scope**: This page covers geometric transformation functions in `genesis/utils/geom.py`. For mesh processing operations (decimation, convex decomposition, tetrahedralization), see [Mesh Processing Pipeline](#7.2).

---

## Overview and Multi-Backend Architecture

Genesis implements geometric transformations across three computational backends to support different execution contexts: physics kernels, data preprocessing, and learning pipelines.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserSpace[""User Geometric Request"" -->|"Rotations / Transforms"| BackendDispatch[""Multi-Backend Dispatcher""]
    end

    subgraph "Code Entity Space"
        BackendDispatch --> QdFunc[""qd_xyz_to_quat() / qd_transform_by_quat_fast()""<br/>genesis/utils/geom.py:21-119]
        BackendDispatch --> NpFunc[""np_xyz_to_quat() / _np_transform...""<br/>genesis/utils/geom.py:491-556]
        BackendDispatch --> TcFunc[""tc_xyz_to_quat() / _tc_transform...""<br/>genesis/utils/geom.py:524-540]
        
        QdFunc --> QdKernel[""@qd.kernel wrappers""<br/>tests/core/test_utils.py:42-88]
        NpFunc --> NumbaJIT[""@nb.jit(nopython=True)""<br/>genesis/utils/geom.py:491]
        TcFunc --> TorchScript[""@torch.jit.script""<br/>genesis/utils/geom.py:524]
    end

    Sources: genesis/utils/geom.py:21-119, tests/core/test_utils.py:42-88
```

**Diagram: Multi-Backend Geometric Utilities Architecture**

**Key Design Principles:**

1.  **Unified API**: Single function signature (`xyz_to_quat()`, `quat_to_R()`, etc.) automatically dispatches to the appropriate backend based on input type.
2.  **Performance Optimization**:
    *   Quadrants functions compiled to GPU kernels for physics simulation via `@qd.func` [genesis/utils/geom.py:21-119]().
    *   Numba JIT compilation for NumPy operations via `@nb.jit` [genesis/utils/geom.py:491-556]().
    *   TorchScript compilation for PyTorch operations via `@torch.jit.script` [genesis/utils/geom.py:524-540]().
3.  **Consistency**: All backends produce numerically identical results as verified by consistency tests [tests/core/test_utils.py:117-172]().

**Backend Usage Patterns:**

| Backend | Primary Use Case | Compilation | Precision |
| :------ | :--------------- | :---------- | :-------- |
| Quadrants | Physics solver kernels (GPU/CPU) | `@qd.func` → LLVM/SPIRV | `gs.qd_float` |
| NumPy | Asset loading, data preprocessing | `@nb.jit(nopython=True)` | `gs.np_float` |
| PyTorch | RL/ML pipelines, batch operations | `@torch.jit.script` | `gs.tc_float` |

Sources: [genesis/utils/geom.py:21-207](), [tests/core/test_utils.py:117-172]()

---

## Rotation Representations

Genesis supports multiple rotation representations with efficient conversions between them, mapping high-level mathematical concepts to concrete backend code entities:

```mermaid
graph TB
    subgraph "Natural Language Space"
        RotConcept[""3D Rotation Concepts"" -->|"Conversions"| TransformFlow[""Conversion Pipeline""]
    end

    subgraph "Code Entity Space"
        TransformFlow --> Q1[""qd_xyz_to_quat(xyz)""<br/>genesis/utils/geom.py:100-119]
        TransformFlow --> Q2[""qd_R_to_xyz(R, eps)""<br/>genesis/utils/geom.py:122-139]
        TransformFlow --> Q3[""qd_rotvec_to_R(rotvec, eps)""<br/>genesis/utils/geom.py:141-162]
        TransformFlow --> Q4[""qd_rotvec_to_quat(rotvec, eps)""<br/>genesis/utils/geom.py:164-187]
        TransformFlow --> Q5[""qd_rotvec_to_quat_grad_rotvec()""<br/>genesis/utils/geom.py:190-207]
    end

    Sources: genesis/utils/geom.py:100-207
```

**Diagram: Rotation Representation Conversion Entities**

### Quaternion Convention

Genesis uses the **scalar-first (w,x,y,z)** quaternion convention:
`q = [w, x, y, z] = [cos(θ/2), sin(θ/2) * axis]` [genesis/utils/geom.py:85-88]().

**Identity quaternion**: `[1, 0, 0, 0]` [genesis/utils/geom.py:185]().

**Quaternion operations:**
*   **Inverse**: `qd_inv_quat` returns inverted quaternion components [genesis/utils/geom.py:219-220]().
*   **Multiplication**: `qd_quat_mul` computes standard quaternion products [genesis/utils/geom.py:236-243]().
*   **Normalization**: `qd_transform_quat_by_quat` ensures unit quaternions [genesis/utils/geom.py:246-253]().

### Euler Angle Convention

Euler angles use **intrinsic x-y-z** (or roll-pitch-yaw) convention.

**Conversion to quaternion**: [genesis/utils/geom.py:100-119]()
```python
@qd.func
def qd_xyz_to_quat(xyz):
    """
    Convert intrinsic x-y-z Euler angles to quaternion.
    """
    ai, aj, ak = 0.5 * xyz[2], -0.5 * xyz[1], 0.5 * xyz[0]
    si, sj, sk = qd.sin(ai), qd.sin(aj), qd.sin(ak)
    ci, cj, ck = qd.cos(ai), qd.cos(aj), qd.cos(ak)
    # ...
```

**Gimbal lock handling**: `qd_R_to_xyz()` handles singular cases when evaluating `cy` against `eps` [genesis/utils/geom.py:123-138]().

### Rotation Vector (Axis-Angle)

Rotation vectors encode rotation as `θ * axis`.

**Quadrants implementation note**: [genesis/utils/geom.py:164-187]()
```python
@qd.func
def qd_rotvec_to_quat(rotvec, eps):
    # Uses norm_sqr() instead of norm() to avoid NaN gradients in autodiff
    thetasq = rotvec.norm_sqr()
    if thetasq > (eps**2):
        theta = qd.sqrt(thetasq)
        # ... conversion logic
```

### 6D Rotation Representation

Encodes rotations as the first two columns of a rotation matrix, useful for continuous learning tasks via Gram-Schmidt orthonormalization.

Sources: [genesis/utils/geom.py:21-207]()

---

## Core Transformation Functions

### Rotation Conversions

| Function | Input | Output | Backends |
| :------- | :---- | :----- | :------- |
| `quat_to_R(quat)` | Quat (N, 4) | Matrix (N, 3, 3) | NP, TC, QD |
| `R_to_quat(R)` | Matrix (N, 3, 3) | Quat (N, 4) | NP, TC, QD |
| `xyz_to_quat(xyz)` | Euler (N, 3) | Quat (N, 4) | NP, TC, QD |
| `quat_to_xyz(quat)` | Quat (N, 4) | Euler (N, 3) | NP, TC, QD |

Implementation: [genesis/utils/geom.py:21-207]().

### Spatial Transformations

**Quaternion-based transformations:**

| Function | Formula | Backends |
| :------- | :------ | :------- |
| `transform_by_quat_fast(v, q)` | `v' = q * v * q^-1` | NP, TC, QD |
| `transform_by_trans_quat_fast(p, t, q)`| `p' = q * p + t` | NP, TC, QD |

Implementation: [genesis/utils/geom.py:70-97]().

### Homogeneous Transformation Matrices (4x4)

Genesis uses 4x4 matrices `T` to combine rotation and translation for kinematic trees and spatial mapping.

Sources: [genesis/utils/geom.py:21-207]()

---

## Quadrants Implementation Details

Quadrants implementations use `@qd.func`, allowing them to be called from Quadrants kernels during physics simulation.

### Epsilon Handling for Numerical Stability

Functions accept an `eps` parameter to handle singularities, such as checking `cy > eps` in `qd_R_to_xyz()` [genesis/utils/geom.py:129-130]().

### Autodiff Considerations
Quadrants implementations specifically use `norm_sqr()` to avoid NaN gradients at zero rotation, which occurs with standard `norm()` operations [genesis/utils/geom.py:171-172](). The `qd_rotvec_to_quat_grad_rotvec` function provides an adjoint for `qd_rotvec_to_quat` that uses an epsilon-regularized surrogate to ensure finite and continuous gradients through `rotvec = 0` [genesis/utils/geom.py:190-207]().

### Special Quadrants Helpers
*   `qd_compare_sign(a, b)`: Returns sign comparisons for spatial constraints [genesis/utils/geom.py:21-31]().
*   `qd_is_equal_vec(a, b, eps)`: Component-wise vector equality check [genesis/utils/geom.py:34-40]().
*   `qd_vec_to_skew(vec)`: Skew-symmetric matrix generation [genesis/utils/geom.py:57-67]().

Sources: [genesis/utils/geom.py:21-207]()

---

## Testing and Consistency Verification

Genesis includes extensive tests to ensure numerical consistency across backends.

### Cross-Backend Consistency Tests
The test `test_geom_quadrants_vs_tensor_consistency` [tests/core/test_utils.py:117-172]() validates that Quadrants, NumPy, and PyTorch implementations match within tolerance bounds (`1e2 * gs.EPS`) [tests/core/test_utils.py:169-170](). The helper wrapper `_qd_kernel_wrapper` handles arity mapping for kernel execution [tests/core/test_utils.py:42-88]().

Sources: [tests/core/test_utils.py:42-172]()

---

# Page: Mesh Processing Pipeline

# Mesh Processing Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/engine/mesh.py
- genesis/options/morphs.py
- genesis/utils/mesh.py
- genesis/utils/sdf.py
- genesis/utils/watertighten.py

</details>



## Purpose and Scope

This document describes Genesis's mesh processing pipeline, which transforms raw geometric data from various file formats into optimized mesh representations suitable for physics simulation and rendering. The pipeline handles loading, validation, optimization (decimation, remeshing), collision preparation (convex decomposition), volumetric meshing (tetrahedralization), and Signed Distance Field (SDF) generation.

For information about how processed meshes are used to define entity geometry, see [Morphs and Geometry Definition](#4.2). For details on the `Mesh` class itself as a data container, see the class documentation in [genesis/engine/mesh.py](). For asset loading from URDF/MJCF/USD formats, see [Asset Loading and Parsing](#4.3).

---

## Pipeline Overview

The mesh processing pipeline transforms input geometry through multiple stages before use in simulation. The pipeline is driven by morph options (defined in [genesis/options/morphs.py]()) and executed by utility functions in [genesis/utils/mesh.py]() and methods in [genesis/engine/mesh.py]().

### Natural Language to Code Entity Mapping: Pipeline Flow

Title: "Mesh Processing Pipeline Flow"
```mermaid
graph TB
    subgraph "Input Formats [genesis/options/morphs.py]"
        GLTF["GLTF/GLB Files"]
        MeshF["OBJ/STL Files"]
        URDF["URDF Files"]
        MJCF["MJCF Files"]
    end
    
    subgraph "Parsing Layer [genesis/utils/mesh.py]"
        MeshParser["load_mesh()<br/>mu.load_mesh"]
        URDFParser["parse_urdf()<br/>urdf.py"]
        MJCFParser["build_model()<br/>mjcf.py"]
    end
    
    subgraph "Processing Logic [genesis/engine/mesh.py]"
        Convexify["convexify()"]
        Decimate["decimate()"]
        Watertight["watertighten()"]
        Remesh["remesh()"]
        Tetrahedralize["tetrahedralize()"]
    end
    
    subgraph "Caching System [genesis/utils/mesh.py]"
        HashKey["get_hashkey()"]
        CVXCache["get_cvx_cache()"]
        WTHCache["get_wth_cache()"]
    end
    
    subgraph "Simulation Entities [genesis/engine/entities]"
        RigidGeom["RigidEntity Geoms"]
        FEMGeom["FEMEntity Tet Mesh"]
    end
    
    GLTF --> MeshParser
    MeshF --> MeshParser
    URDF --> URDFParser
    MJCF --> MJCFParser
    
    MeshParser --> Convexify
    URDFParser --> Convexify
    MJCFParser --> Convexify
    
    Convexify --> HashKey
    HashKey --> CVXCache
    
    Convexify --> RigidGeom
    Watertight --> WTHCache
    Remesh --> FEMGeom
    Tetrahedralize --> FEMGeom
```
Sources: [genesis/utils/mesh.py:20-30](), [genesis/engine/mesh.py:107-178](), [genesis/options/morphs.py:50-160]()

---

## Core Data Structures

### MeshInfo and MeshInfoGroup

The `MeshInfo` class accumulates mesh data during parsing, allowing multiple mesh components to be aggregated before final mesh creation [genesis/utils/mesh.py:135-145]().

### Entity Relationship: Mesh Information Hierarchy

Title: "Mesh Information Hierarchy"
```mermaid
classDiagram
    class MeshInfo {
        +Surface surface
        +dict metadata
        +list verts
        +list faces
        +set_property()
    }
    
    class Mesh {
        +trimesh _mesh
        +Surface _surface
        +convexify()
        +decimate(face_num, agg)
        +watertighten(aggressiveness)
        +remesh(edge_len_abs, edge_len_ratio)
        +get_wall_thickness(quantile)
    }
    
    class InertialProperties {
        +float mass
        +Vec3FType com
        +Matrix3x3Type i
    }
    
    class SDFGrid {
        +np.ndarray value
        +np.ndarray grad
        +np.ndarray closest_verts_idx
        +float max_value
        +np.ndarray T_mesh_to_sdf
    }
    
    class SupportTable {
        +np.ndarray slots_vid
        +np.ndarray extras_vid
        +np.ndarray cells_n_extras
    }
    
    MeshInfo ..> Mesh : exports to
    Mesh ..> InertialProperties : computes
    Mesh ..> SDFGrid : generates
    Mesh ..> SupportTable : derives
```

| Class | Purpose | Key Attributes / Methods |
|-------|---------|--------------------------|
| `MeshInfo` | Accumulates mesh components during parsing | `surface`, `metadata`, `verts`, `faces`, `set_property()` [genesis/utils/mesh.py:135-145]() |
| `Mesh` | Genesis mesh wrapper around `trimesh.Trimesh` | `convexify()`, `decimate()`, `remesh()`, `watertighten()` [genesis/engine/mesh.py:107-178]() |
| `InertialProperties` | Stores intrinsic rigid body mass, COM, and inertia tensor | `mass`, `com`, `i` [genesis/engine/mesh.py:32-38]() |
| `SDFGrid` | Signed distance field sampled on a regular grid | `value`, `grad`, `closest_verts_idx`, `T_mesh_to_sdf` [genesis/engine/mesh.py:40-53]() |
| `SupportTable` | Support vertices for directions in support fields | `slots_vid`, `extras_vid`, `cells_n_extras` [genesis/engine/mesh.py:55-66]() |

Sources: [genesis/utils/mesh.py:135-145](), [genesis/engine/mesh.py:32-66]()

---

## File Format Loading and Coordinate Systems

Genesis supports multiple mesh file formats via `trimesh`, `igl`, and dedicated format parsers. 

- **Coordinate Systems:** Genesis internally uses a Z-up coordinate system [genesis/engine/mesh.py:159-168](). Assets authored in Y-up are transformed using `Y_UP_TRANSFORM` [genesis/utils/mesh.py:36-38]() when `is_mesh_zup` is set to `False` [genesis/engine/mesh.py:165-168]().
- **Volume and Geometry Validation:** Closed meshes have their signed volumes computed via `get_signed_volume()` [genesis/utils/mesh.py:57-68](), and convex hulls are generated using `convex_hull()` with planarity checks [genesis/utils/mesh.py:71-85]().

Sources: [genesis/utils/mesh.py:36-85](), [genesis/engine/mesh.py:159-168]()

---

## Processing Operations

### Convex Decomposition

Convex decomposition breaks non-convex meshes into multiple convex components for efficient collision detection using CoACD.
- **Implementation:** Integrated via `coacd` [genesis/utils/mesh.py:9]().
- **Caching:** Utilizes `get_cvx_cache()` to avoid redundant convex decomposition computations [genesis/utils/mesh.py:23-29]().

Sources: [genesis/utils/mesh.py:9](), [genesis/utils/mesh.py:23-29]()

### Watertighten and Wall Thickness Estimation

- **Watertighten:** Wraps triangle soups into closed manifold meshes using SDF dual contouring and feature-preserving quadric-error decimation [genesis/utils/watertighten.py:1-5](). Parameters like `MIN_PITCH_ABS`, `MAX_ALPHA`, and `MAX_CELLS_AXIS` govern the SDF lattice resolution [genesis/utils/watertighten.py:19-27]().
- **Wall Thickness:** `get_wall_thickness()` estimates a watertight mesh's characteristic wall thickness by probing local diameters with inward rays [genesis/utils/mesh.py:87-132](). Results are cached via `get_wth_cache()` [genesis/utils/mesh.py:27]().

Sources: [genesis/utils/watertighten.py:1-27](), [genesis/utils/mesh.py:27](), [genesis/utils/mesh.py:87-132]()

### Tetrahedralization (TetGen)

Tetrahedralization converts surface meshes into volumetric tetrahedral meshes for FEM simulation.
- **Mixin Configuration:** Configured via `TetGenMixin` which exposes parameters such as `order`, `mindihedral`, `minratio`, and `maxvolume` [genesis/options/morphs.py:50-68]().
- **Implementation:** Relies on `tetgen` [genesis/utils/mesh.py:13]().

Sources: [genesis/options/morphs.py:50-68](), [genesis/utils/mesh.py:13]()

### Signed Distance Field (SDF) Generation

SDF grids are constructed for rigid geometry collision queries.
- **SDF Class:** The `SDF` class builds SDF grids for rigid geoms, sharing grids across identical mesh instances [genesis/utils/sdf.py:15-34]().
- **Kernel Initialization:** `sdf_kernel_init_geom_fields` initializes geometry SDF fields on the compute backend [genesis/utils/sdf.py:74-88]().
- **World Queries:** `sdf_func_world` and `sdf_func_world_local` evaluate signed distance values from world coordinates [genesis/utils/sdf.py:119-150]().

Sources: [genesis/utils/sdf.py:15-150]()

---

## Caching Mechanisms

Genesis employs cache management classes (`OwnedCache`, `SizeCappedCache`) and specialized cache retrieval helpers (`get_cvx_cache`, `get_wt_cache`, `get_wth_cache`, `get_hashkey`) to persist processed geometry on disk and memory [genesis/utils/mesh.py:20-29](). Hashing is handled through `get_hashkey()` to track file modifications and configuration changes.

Sources: [genesis/utils/mesh.py:20-29]()

---

# Page: Data Structures and Array Classes

# Data Structures and Array Classes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- genesis/datatypes.py
- genesis/engine/solvers/rigid/constraint/solver.py
- genesis/engine/solvers/rigid/constraint/solver_breakdown.py
- genesis/engine/solvers/rigid/rigid_solver.py
- genesis/engine/states/entities.py
- genesis/engine/states/solvers.py
- genesis/options/options.py
- genesis/recorders/trajectory.py
- genesis/repr_base.py
- genesis/utils/array_class.py
- genesis/utils/serialization.py
- tests/rigid/test_serialization.py

</details>



The purpose and scope of this section is to document the `array_class` module, the `DataKind` enumeration, state containers like `StructRigidGlobalInfo` and `SimulatorCheckpoint`, custom datatypes, and serialization helpers that underpin Genesis's hardware-agnostic tensor allocation and solver state management.

Sources: [genesis/utils/array_class.py:1-42](), [genesis/engine/states/solvers.py:1-38]()

## Purpose and Backend Abstraction

Genesis operates on a backend-agnostic tensor system powered by **Quadrants**. The `array_class` module defines a unified interface for state containers using the `AutoInitMeta` metaclass and tensor factory functions (`V`, `V_VEC`, `V_MAT`) that dynamically select between `qd.Backend.NDARRAY` and `qd.Backend.FIELD` depending on the global `gs.use_ndarray` flag.

### Architecture Diagram: State Container Flow

Title: "Genesis State Container Architecture"
```mermaid
graph TB
    subgraph "BackendLayer"
        Backend["qd.Backend"]
        gs_use_ndarray["gs.use_ndarray"]
    end
    
    subgraph "TypeSystem[genesis/utils/array_class.py]"
        V["V()"]
        V_VEC["V_VEC()"]
        V_MAT["V_MAT()"]
        AutoInitMeta["AutoInitMeta"]
    end
    
    subgraph "StateContainers"
        RigidGlobalInfo["StructRigidGlobalInfo"]
        ConstraintState["ConstraintState"]
        DofsState["DofsState"]
        LinksState["LinksState"]
    end
    
    subgraph "Consumers"
        RigidSolver["RigidSolver[rigid_solver.py]"]
        ConstraintSolver["ConstraintSolver[solver.py]"]
    end
    
    gs_use_ndarray --> Backend
    Backend --> V
    Backend --> V_VEC
    Backend --> V_MAT
    V --> RigidGlobalInfo
    V_VEC --> ConstraintState
    AutoInitMeta --> RigidGlobalInfo
    AutoInitMeta --> ConstraintState
    RigidGlobalInfo --> RigidSolver
    ConstraintState --> ConstraintSolver
```
Sources: [genesis/utils/array_class.py:13-31](), [genesis/utils/array_class.py:43-98](), [genesis/engine/solvers/rigid/rigid_solver.py:10-14]()

## Core Array Utilities

The module provides helper functions to instantiate tensors conforming to the active backend and data types:

| Function | Return Type | Description |
|:---------|:------------|:------------|
| `V(*args, **kwargs)` | `qd.tensor` | Creates a standard tensor using the active backend. |
| `V_VEC(*args, **kwargs)` | `qd.Vector.tensor` | Creates a 3D vector tensor. |
| `V_MAT(*args, **kwargs)` | `qd.Matrix.tensor` | Creates a transformation matrix tensor. |
| `V_SCALAR_FROM(dtype, value)` | `qd.tensor` | Creates a 0-dim tensor initialized with a constant value. |

Sources: [genesis/utils/array_class.py:27-38](), [genesis/utils/array_class.py:129-139]()

## DataKind and DataItem

The `DataKind` `IntEnum` categorizes every array or scalar managed by physics solvers, dictating how checkpoints and trajectory recordings handle them.

| `DataKind` | Description |
|:-----------|:------------|
| `CONSTANT` | Arrays computed once from the scene description. |
| `INFO` | Model parameters modified via setters (mass, friction, gains, limits). |
| `STATE` | Reduced-space configuration, velocities, accelerations, controls, and warm starts. |
| `DERIVED` | Recomputed values from state (link poses, contact forces). |
| `SCRATCH` | Temporary working buffers written before reading during a step. |

Sources: [genesis/utils/array_class.py:141-162]()

## Rigid Body State Containers

Rigid body solvers utilize specialized structures to manage multi-environment articulated dynamics.

### `StructRigidGlobalInfo`

Stores global kinematic configurations, mass matrices, and awake entity tracking tables used during spatial acceleration and forward dynamics.

Sources: [genesis/utils/array_class.py:95-130](), [genesis/engine/solvers/rigid/rigid_solver.py:90-104]()

### `ConstraintState`

The `ConstraintState` container maintains buffers required by the LCP and nonlinear constraint solvers, including Jacobians, reference accelerations, diagonal mass inverses, active flags, and constraint forces (`efc_force`).

### Architecture Diagram: Constraint Data Flow

Title: "Constraint Solver Data Flow"
```mermaid
graph LR
    subgraph "Inputs"
        jac["jac"]
        aref["aref"]
        diag["diag"]
    end
    
    subgraph "Buffers[ConstraintState]"
        qacc["qacc"]
        grad["grad"]
        active["active"]
    end
    
    subgraph "Solvers[solver.py]"
        CG["ConjugateGradient"]
        Newton["NewtonSolver"]
    end
    
    jac --> CG
    aref --> CG
    diag --> CG
    jac --> Newton
    aref --> Newton
    diag --> Newton
    CG --> grad
    Newton --> grad
    grad --> qacc
    active --> qacc
```
Sources: [genesis/engine/solvers/rigid/constraint/solver.py:43-84](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:77-101]()

## State Containers

Dynamic simulation states are wrapped in high-level containers that support inspection and restoration.

### `SolverCheckpoint` and `SimulatorCheckpoint`

`SolverCheckpoint` stores arrays and configurations for an individual solver, while `SimulatorCheckpoint` aggregates solver states and step counters across all active simulation environments.

Sources: [genesis/engine/states/solvers.py:11-37]()

### Solver and Entity States

Solvers and entities expose state classes inheriting from `RBC` (REPR Base Class):

- **`SimState`**: Top-level container aggregating all solver states from a `Scene` simulator [genesis/engine/states/solvers.py:39-71]().
- **`KinematicSolverState`**: Stores `qpos`, `dofs_vel`, `links_pos`, and `links_quat` for kinematic entities [genesis/engine/states/solvers.py:73-95]().
- **`RigidSolverState`**: Holds generalized positions, velocities, accelerations, and link transforms for rigid bodies [genesis/engine/states/solvers.py:96-114]().
- **`MPMSolverState` & `MPMEntityState`**: Particle deformation gradients `F`, elastic invariants `Jp`, and velocities [genesis/engine/states/solvers.py:116-163](), [genesis/engine/states/entities.py:4-50]().
- **`SPHSolverState` & `SPHEntityState`**: SPH fluid particle positions and velocities [genesis/engine/states/solvers.py:164-194](), [genesis/engine/states/entities.py:52-79]().
- **`FEMSolverState` & `FEMEntityState`**: Deformable tetrahedral mesh vertex positions and velocities [genesis/engine/states/solvers.py:228-244](), [genesis/engine/states/entities.py:80-106]().
- **`RigidEntityState`**: Individual rigid body entity pose parameters [genesis/engine/states/entities.py:108-134]().

Sources: [genesis/engine/states/solvers.py:39-244](), [genesis/engine/states/entities.py:4-134]()

## Datatypes and Serialization Helpers

Genesis uses `pydantic` models for structured options (`genesis.options.options`) and serialization codecs (`genesis.utils.serialization`).

### `FrameField`

`FrameField` defines the binary layout of fields inside recorded trajectory frames (`genesis/recorders/trajectory.py`), mapping variable names to byte offsets, shapes, dtypes, and memory order layouts for zero-copy file export and recovery.

Sources: [genesis/recorders/trajectory.py:123-138]()

## Entity and Solver Integration

The following mapping links core solvers to their primary state representations:

| Solver | Key State Container | File Path |
|:-------|:--------------------|:----------|
| `RigidSolver` | `StructRigidGlobalInfo` | [genesis/engine/solvers/rigid/rigid_solver.py:10-15]() |
| `ConstraintSolver` | `ConstraintState` | [genesis/engine/solvers/rigid/constraint/solver.py:118-156]() |
| `KinematicSolver` | `KinematicSolverState` | [genesis/engine/states/solvers.py:73-95]() |

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:10-15](), [genesis/engine/solvers/rigid/constraint/solver.py:118-156](), [genesis/engine/states/solvers.py:73-95]()

---

# Page: Path Planning and Inverse Kinematics

# Path Planning and Inverse Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/rigid/diffik_controller.py
- examples/rigid/ik_custom_chain.py
- examples/rigid/ik_duck.py
- examples/rigid/ik_franka.py
- examples/rigid/ik_franka_batched.py
- examples/rigid/ik_shadow_hand.py
- examples/tutorials/advanced_IK_multilink.py
- genesis/engine/entities/rigid_entity/description.py
- genesis/engine/solvers/rigid/abd/inverse_kinematics.py
- genesis/utils/mjcf.py
- genesis/utils/path_planning.py
- genesis/utils/urdf.py
- tests/rigid/conftest.py
- tests/rigid/test_api.py
- tests/rigid/test_asset_loading.py
- tests/rigid/test_heterogeneous.py
- tests/rigid/test_kinematics.py

</details>



Path planning utilities provide motion planning algorithms for navigating robotic entities through collision-free paths in simulated environments. The system supports sampling-based planners (`RRT` and `RRTConnect`) that operate on entities managed by the rigid body solver, featuring GPU-accelerated collision detection via Quadrants and parallel planning across multiple environments.

Inverse kinematics (IK) functionality is also provided to compute joint configurations that achieve desired end-effector poses without mutating the active solver state through temporary scratch buffers.

For information about rigid body entities and their control, see [Entity System](#4). For collision detection mechanics, see [Collision Detection and BVH](#3.2).

## Overview

The path planning system is implemented in `genesis/utils/path_planning.py` and provides:

- **Sampling-based planners**: `RRT` and `RRTConnect` algorithms [genesis/utils/path_planning.py:17-1049]().
- **Collision-aware planning**: Integration with the rigid solver's collision detection pipeline [genesis/utils/path_planning.py:164-256]().
- **Parallel planning**: Support for batched planning across multiple environments [genesis/utils/path_planning.py:103-112]().
- **Path optimization**: Shortcut smoothing for trajectory refinement [genesis/utils/path_planning.py:258-299]().
- **Pick-and-place support**: Planning with attached objects via relative pose tracking [genesis/utils/path_planning.py:33-79]().

**Supported joint types**: The planner works with revolute, prismatic, and fixed joints. Free-floating (6-DOF) and spherical joints are not currently supported [genesis/utils/path_planning.py:24-28]().

The inverse kinematics solver is implemented in `genesis/engine/solvers/rigid/abd/inverse_kinematics.py` and provides:
- **Analytical Jacobian-based IK**: Solves for joint configurations (`qpos`) to reach a target end-effector pose [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:1-154]().
- **Scratch buffer operations**: Uses `func_forward_kinematics_scratch` and `func_jacobian_scratch` to avoid mutating solver state [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:17-154]().
- **Support for various joint types**: Handles revolute, prismatic, free, and spherical joints [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:65-124]().

Sources: [genesis/utils/path_planning.py:1-1120](), [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:1-154]()

## Class Architecture

The path planning system follows an inheritance hierarchy centered around `PathPlanner`:

```mermaid
classDiagram
    class PathPlanner {
        <<abstract>>
        -_entity
        -_solver: RigidSolver
        -PENETRATION_EPS
        +plan(qpos_goal, qpos_start)*
        +get_link_pose(robot_g_link_idx, obj_g_link_idx, envs_idx)
        +update_object(ee_link_idx, obj_link_idx, _pos, _quat, envs_idx)
        +get_exclude_geom_pairs(qposs, envs_idx)
        +check_collision(path, ignore_geom_pairs, envs_idx)
        +shortcut_path(path_mask, path, iterations)
        #_sanitize_qposs(qpos_goal, qpos_start, envs_idx)
    }
    
    class RRT {
        -_is_rrt_init: bool
        -_rrt_goal_bias: float
        -_rrt_max_nodes: int
        +plan(qpos_goal, qpos_start, resolution, timeout, max_nodes, smooth_path)
        #_init_rrt_fields(goal_bias, max_nodes, pos_tol, max_step_size)
        #_kernel_rrt_init(qpos_start, qpos_goal, envs_idx)
        #_kernel_rrt_step1(...)
        #_kernel_rrt_step2(...)
    }
    
    class RRTConnect {
        -_is_rrt_connect_init: bool
        -_rrt_goal_bias: float
        -_rrt_max_nodes: int
        +plan(qpos_goal, qpos_start, resolution, timeout, max_nodes, smooth_path)
        #_init_rrt_connect_fields(goal_bias, max_nodes, max_step_size)
        #_kernel_rrt_connect_init(qpos_start, qpos_goal, envs_idx)
        #_kernel_rrt_connect_step1(...)
        #_kernel_rrt_connect_step2(...)
    }
    
    PathPlanner <|-- RRT
    PathPlanner <|-- RRTConnect
```

**Key components**:

| Class | Purpose | Key Methods |
|-------|---------|-------------|
| `PathPlanner` | Abstract base providing common geometry, collision checking, and path smoothing utilities | `check_collision()`, `shortcut_path()`, `get_exclude_geom_pairs()` [genesis/utils/path_planning.py:17-35]() |
| `RRT` | Single-tree sampling-based planner | `plan()`, `_kernel_rrt_step1()`, `_kernel_rrt_step2()` [genesis/utils/path_planning.py:302-335]() |
| `RRTConnect` | Bidirectional tree planner for faster convergence | `plan()`, `_kernel_rrt_connect_step1()`, `_kernel_rrt_connect_step2()` [genesis/utils/path_planning.py:649-682]() |

Sources: [genesis/utils/path_planning.py:17-35](), [genesis/utils/path_planning.py:302-335](), [genesis/utils/path_planning.py:649-682]()

## RRT Algorithm

The `RRT` algorithm grows a single tree from the start configuration toward the goal by iteratively sampling random configurations and extending the tree via steering kernels.

### Algorithm Flow

```mermaid
flowchart TD
    Start["plan(qpos_goal, qpos_start)"] --> Init["_kernel_rrt_init()<br/>Initialize tree with start node"]
    Init --> Active{"Any active<br/>environments?"}
    Active -->|No| Extract["Extract path by<br/>backtracking parents"]
    Active -->|Yes| Step1["_kernel_rrt_step1()<br/>1. Sample random config<br/>2. Find nearest neighbor<br/>3. Steer toward sample<br/>4. Add new node"]
    
    Step1 --> UpdateObj{"Planning with<br/>attached object?"}
    UpdateObj -->|Yes| UpdateObjPos["update_object()<br/>Transform object to EE pose"]
    UpdateObj -->|No| Collision
    UpdateObjPos --> Collision["_kernel_detect_collision()<br/>Detect collisions"]
    
    Collision --> Step2["_kernel_rrt_step2()<br/>1. Check collision<br/>2. Remove node if collision<br/>3. Check if goal reached"]
    
    Step2 --> GoalCheck{"Goal reached<br/>in any env?"}
    GoalCheck -->|Yes| Deactivate["Mark environment inactive"]
    GoalCheck -->|No| Timeout
    Deactivate --> Timeout{"Timeout or<br/>max nodes?"}
    Timeout -->|No| Active
    Timeout -->|Yes| Extract
    
    Extract --> Smooth{"smooth_path?"}
    Smooth -->|Yes| Shortcut["shortcut_path()<br/>Iteratively refine path"]
    Smooth -->|No| Interpolate
    Shortcut --> Interpolate["align_waypoints_length()<br/>Resample to num_waypoints"]
    
    Interpolate --> FinalCheck["Final collision check<br/>on smoothed path"]
    FinalCheck --> Return["Return (path, is_invalid)"]
```

### RRT Data Structures

The RRT implementation uses Quadrants fields for GPU-accelerated tree management:

| Field | Shape | Purpose |
|-------|-------|---------|
| `_rrt_start_configuration` | `(n_qs, B)` | Start joint positions per environment |
| `_rrt_goal_configuration` | `(n_qs, B)` | Goal joint positions per environment |
| `_rrt_node_info` | `(max_nodes, B)` | Tree nodes storing `configuration` and `parent_idx` |
| `_rrt_tree_size` | `(B,)` | Current number of nodes in each tree |
| `_rrt_is_active` | `(B,)` | Whether each environment is still planning |
| `_rrt_goal_reached_node_idx` | `(B,)` | Index of node that reached goal |

Sources: [genesis/utils/path_planning.py:302-646]()

## RRT-Connect Algorithm

`RRTConnect` improves upon basic RRT by growing two trees simultaneously—one from the start and one from the goal—attempting to connect them in the middle.

### Tree Alternation and Connection

- **Forward Pass**: Grows the tree originating from the start configuration.
- **Backward Pass**: Grows the tree originating from the goal configuration.
- **Connection Criteria**: After adding a node, the algorithm checks if it lies within `max_step_size` of any node in the opposing tree, linking them via `parent_idx` and `child_idx` [genesis/utils/path_planning.py:814-876]().

Sources: [genesis/utils/path_planning.py:649-1049]()

## Collision Detection Integration

The path planner integrates directly with the rigid solver's broad-phase and narrow-phase collision detection system to validate configurations and interpolated paths.

### Collision Filtering

1. **Excluded Geom Pairs**: `get_exclude_geom_pairs()` ignores pairs that are inherently in contact (e.g., adjacent links) [genesis/utils/path_planning.py:114-150]().
2. **Penetration Threshold**: Contacts with `penetration < PENETRATION_EPS` are filtered out [genesis/utils/path_planning.py:22-23]().
3. **Entity Scope**: Only contacts involving the planning entity's geometry range (and attached objects, if applicable) trigger collision violations [genesis/utils/path_planning.py:223-256]().

Sources: [genesis/utils/path_planning.py:164-256]()

## Path Smoothing and Interpolation

The `shortcut_path()` method refines trajectories by attempting to bypass intermediate waypoints with linear interpolations [genesis/utils/path_planning.py:258-299]().

```python
@qd.kernel
def interpolate_path(
    self,
    path: qd.types.ndarray(),
    sample_ind: qd.types.ndarray(),
    mask: qd.types.ndarray(),
    tensor: qd.types.ndarray(),
):
    ...
```

Sources: [genesis/utils/path_planning.py:139-163](), [genesis/utils/path_planning.py:258-299]()

## Inverse Kinematics (IK) Solver

The IK solver computes the joint configuration (`qpos`) required for a specified end-effector link to reach a target position and orientation.

### IK Solver Architecture

```mermaid
graph TD
    IK_Start["inverse_kinematics(link, pos, quat)"] --> Init_Qpos["Initialize qpos"]
    Init_Qpos --> Loop_Iter["For each iteration"]
    Loop_Iter --> FK_Scratch["func_forward_kinematics_scratch()<br/>Compute FK on scratch buffers"]
    FK_Scratch --> Get_EE_Pose["Extract EE link pose"]
    Get_EE_Pose --> Compute_Error["Compute pose error"]
    Compute_Error --> Jacobian_Scratch["func_jacobian_scratch()<br/>Compute spatial Jacobian"]
    Jacobian_Scratch --> Solve_Delta_Q["Solve J * delta_q = error"]
    Solve_Delta_Q --> Update_Qpos["qpos = qpos + delta_q"]
    Update_Qpos --> Check_Convergence{"Converged?"}
    Check_Convergence -->|No| Loop_Iter
    Check_Convergence -->|Yes| Return_Qpos["Return final qpos"]
```

### Key Functions

- **`func_forward_kinematics_scratch`** [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:17-130](): Computes forward kinematics on temporary scratch buffers without mutating live solver states. Handles revolute, prismatic, free, and spherical joints.
- **`func_jacobian_scratch`** [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:133-154](): Calculates the spatial Jacobian ($6 \times n_{\text{dofs}}$) for the end-effector link using pre-computed scratch joint frames.

Sources: [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:1-154]()

## Usage Patterns

### Basic Path Planning

```python
franka = scene.add_entity(gs.morphs.MJCF(file="panda.xml"))
scene.build()

qpos_goal = franka.inverse_kinematics(link=end_effector, pos=target_pos, quat=target_quat)
path = franka.plan_path(qpos_goal=qpos_goal, num_waypoints=200)

for waypoint in path:
    franka.control_dofs_position(waypoint)
    scene.step()
```

Sources: [examples/tutorials/IK_motion_planning_grasp.py:63-73]()

## Integration with Genesis Systems

```mermaid
graph TD
    PathPlanner["PathPlanner<br/>(path_planning.py)"]
    IK_Solver["IK Solver<br/>(inverse_kinematics.py)"]
    RigidEntity["RigidEntity<br/>(rigid_entity.py)"]
    RigidSolver["RigidSolver<br/>(rigid_solver.py)"]
    
    PathPlanner --> RigidEntity
    PathPlanner --> RigidSolver
    IK_Solver --> RigidSolver
    RigidEntity --> IK_Solver
```

Sources: [genesis/utils/path_planning.py:1-15](), [genesis/engine/solvers/rigid/abd/inverse_kinematics.py:1-16]()

---

# Page: Compute Backend and Quadrants Integration

# Compute Backend and Quadrants Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/nyx_plugin_commit
- genesis/__init__.py
- genesis/engine/solvers/rigid/constraint/linesearch.py
- genesis/typing.py
- genesis/utils/misc.py
- genesis/utils/simt.py
- tests/conftest.py
- tests/core/test_quadrants.py
- tests/sensors/test_api.py

</details>



## Purpose and Scope

This page documents Genesis's compute backend architecture built on Quadrants, a JIT compilation framework for cross-platform GPU-accelerated physics simulation. It covers backend selection, kernel compilation, offline caching, memory management via zero-copy dlpack integration, SIMT warp/block primitives, and type system configuration.

**Sources:** `[genesis/__init__.py:1-54]()`, `[genesis/utils/misc.py:124-153]()`

---

## Overview and Architecture

Genesis abstracts hardware acceleration through **Quadrants**, compiling Python-decorated physics kernels (`@qd.kernel`, `@qd.func`) into optimized target binaries for CPU, NVIDIA CUDA, AMD ROCm, and Apple Metal.

```mermaid
graph TB
    subgraph "Natural Language Space"
        UserCode[""User Physics Scene Setup""]
        BackendSel[""Compute Backend Selection""]
        MemoryBridge[""Zero-Copy Memory Sharing""]
    end

    subgraph "Code Entity Space"
        InitFn[""gs.init() in genesis/__init__.py""]
        DeviceFn[""get_device() in genesis/__init__.py""]
        ZeroCopyCls[""ZeroCopyMode in genesis/utils/misc.py""]
        SimtMod[""qd_block_sum() in genesis/utils/simt.py""]
        TestStatic[""test_static() in tests/core/test_quadrants.py""]
    end

    UserCode --> InitFn
    BackendSel --> DeviceFn
    MemoryBridge --> ZeroCopyCls
    InitFn --> DeviceFn
    ZeroCopyCls --> TestStatic
    SimtMod --> TestStatic
```

**Diagram: Natural Language to Code Entity Mapping for Compute Backends**

**Sources:** `[genesis/__init__.py:56-126]`, `[genesis/utils/misc.py:124-153]`, `[tests/core/test_quadrants.py:141-180]()`

---

## Backend Selection and Initialization

Backend selection and hardware validation occur during the global initialization routine `gs.init()` defined in `[genesis/__init__.py:59-173]()`. If no backend is explicitly passed, Genesis inspects environment flags and tests candidate backends in order of preference: CUDA (`gs.constants.backend.cuda`), AMDGPU (`gs.constants.backend.amdgpu`), Metal (`gs.constants.backend.metal`), and CPU (`gs.constants.backend.cpu`).

```mermaid
graph TB
    Start[""gs.init() called""] --> CheckDebug{"debug == True?"}
    CheckDebug -->|Yes| CandCPU[""backend_candidates = [cpu]""]
    CheckDebug -->|No| CheckBackend{"backend is None or gpu?"}
    CheckBackend -->|Yes| CandGPU[""backend_candidates = [cuda, amdgpu, metal, cpu]""]
    CheckBackend -->|Specific| CandSpecific[""backend_candidates = [backend]""]

    CandCPU --> Loop[""Iterate backend_candidates""]
    CandGPU --> Loop
    CandSpecific --> Loop

    Loop --> CheckEnv{"QD_ENABLE_X == '0'?"}
    CheckEnv -->|Yes| Skip[""Skip candidate""]
    CheckEnv -->|No| GetDev[""get_device(_backend)""]
    Skip --> Loop
    GetDev --> Success{"Device available?"}
    Success -->|No| Loop
    Success -->|Yes| SetBackend[""globals()[backend] = backend""]

    SetBackend --> ZeroCopyInit[""Initialize ZeroCopyMode and Dtypes""]
    ZeroCopyInit --> Done[""Initialization complete""]
```

**Diagram: Backend Initialization Flow (`gs.init` in `genesis/__init__.py`)**

**Sources:** `[genesis/__init__.py:59-173]()`, `[genesis/utils/misc.py:124-153]()`

---

## Type System Integration

Precision configuration is handled globally during initialization. Depending on the `precision` argument (`'32'` or `'64'`), Genesis configures corresponding backend-agnostic type aliases.

| Genesis Alias | 32-Bit Precision | 64-Bit Precision |
|---------------|------------------|------------------|
| `gs.qd_float` | `qd.f32`         | `qd.f64`         |
| `gs.tc_float` | `torch.float32`  | `torch.float64`  |
| `gs.np_float` | `np.float32`     | `np.float64`     |
| `gs.qd_int`   | `qd.i32`         | `qd.i32`         |
| `gs.tc_int`   | `torch.int32`    | `torch.int32`    |
| `gs.np_int`   | `np.int32`       | `np.int32`       |

64-bit precision is explicitly restricted on Apple Metal architectures and will raise an exception if requested (`[genesis/__init__.py:161-166]()`). Integer types default universally to 32-bit (`[genesis/__init__.py:168-172]()`).

**Sources:** `[genesis/__init__.py:155-172]()`

---

## Array Modes and Memory Management

Genesis manages two primary array configurations for Quadrants structures:
1. **Dynamic Ndarray Mode**: Enabled by default (`GS_ENABLE_NDARRAY=1`), unless `performance_mode=True` is passed to `gs.init()` (`[genesis/__init__.py:117-120]()`).
2. **Static Field Mode**: Used in performance mode or when ndarrays are disabled.

Zero-copy memory sharing between Quadrants arrays and PyTorch tensors is controlled by the `ZeroCopyMode` class (`[genesis/utils/misc.py:124-153]()`).

```mermaid
graph TB
    subgraph "Memory Integration Flow"
        ZCM[""ZeroCopyMode(is_supported) in genesis/utils/misc.py""]
        CheckSup{"Backend & Device Match?"}
        ZCM --> CheckSup
        CheckSup -->|CUDA / MPS Match| Enabled[""Zero-Copy Active (DLPack view)""]
        CheckSup -->|Mismatch / Restricted| Disabled[""Fallback to Copy Operations""]
        Enabled --> TestQD[""qd_to_torch() in tests/core/test_quadrants.py""]
        Disabled --> TestQD
    end
```

**Diagram: Zero-Copy and Array Mode Architecture**

**Sources:** `[genesis/__init__.py:117-146]()`, `[genesis/utils/misc.py:124-153]()`, `[tests/core/test_quadrants.py:62-85]()`

---

## Kernel Compilation, Caching, and SIMT Utilities

Quadrants compiles kernels JIT and supports offline caching via environment variables such as `QD_OFFLINE_CACHE` and `QD_OFFLINE_CACHE_FILE_PATH` (`[tests/core/test_quadrants.py:168-170]()`). 

For low-level compute routines inside solvers (such as rigid constraint island updates), Genesis provides SIMT warp and block primitives in `[genesis/utils/simt.py:1-161]()`. For example, `qd_block_sum` performs parallel reductions across block lanes:

```python
@qd.func
def qd_block_sum(value, log2_size: qd.template() = 5):
    value_sum = qd.simt.subgroup.reduce_all_add_tiled(value, log2_size)
    return qd.simt.subgroup.shuffle(value_sum, qd.u32(qd.simt.subgroup.invocation_id() >> log2_size << log2_size))
```
*(Cited from `[genesis/utils/simt.py:7-19]()`)*

**Sources:** `[genesis/utils/simt.py:7-19]()`, `[tests/core/test_quadrants.py:141-180]()`

---

# Page: Recorders and Data Export

# Recorders and Data Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/rigid/hibernation.py
- examples/rigid/wrecking_ball.py
- examples/sensors/tactile_franka.py
- examples/sensors/tactile_sandbox.py
- genesis/options/profiling.py
- genesis/options/recorders.py
- genesis/options/sensors/tactile.py
- genesis/recorders/base_recorder.py
- genesis/recorders/file_writers.py
- genesis/recorders/plotters.py
- genesis/recorders/recorder_manager.py
- genesis/utils/tools.py
- genesis/utils/video_encoder.py
- tests/core/test_recorders.py

</details>



This page details Genesis's recorder framework, which provides a flexible mechanism for logging simulation data. It covers the core `Recorder` class, its management by `RecorderManager`, and various specialized recorders for plotting, file writing (CSV, NPZ, video, trajectory), and video encoding. The framework supports both synchronous and asynchronous data processing, allowing for efficient data export without blocking the main simulation thread.

## Recorder Framework Overview

The recorder framework in Genesis is built around the `Recorder` abstract base class `[genesis/recorders/base_recorder.py:17-20]()`. It defines a common interface for objects that sample data from the simulation at a specified frequency and process it. The `RecorderManager` `[genesis/recorders/recorder_manager.py:11-20]()` orchestrates the lifecycle of these recorders, including their creation, starting, stopping, and data sampling.

### Core Concepts

*   **`Recorder`**: The base class for all recorders `[genesis/recorders/base_recorder.py:17-20]()`. It defines methods for building, processing data, cleaning up resources, and resetting.
*   **`RecorderOptions`**: A Pydantic model defining common configuration options for recorders, such as sampling frequency (`hz`), buffer size, and buffer full wait time `[genesis/options/recorders.py:21-42]()`.
*   **`data_func`**: A callable provided to the recorder that returns the data to be recorded at each sample step `[genesis/recorders/base_recorder.py:25-28]()`. This function is executed on the main simulation thread.
*   **`process(data, cur_time)`**: An abstract method in `Recorder` that subclasses must implement to handle the sampled data `[genesis/recorders/base_recorder.py:58-69]()`. This method can run on the main thread or a background thread, depending on `run_in_thread`.
*   **`run_in_thread`**: A property indicating whether the recorder's `process` method should execute in a separate background thread `[genesis/recorders/base_recorder.py:102-111]()`. This is crucial for performance-intensive operations like video encoding or extensive file I/O, preventing them from blocking the simulation.
*   **`_data_queue`**: If `run_in_thread` is `True`, data sampled by `data_func` is placed into this queue for asynchronous processing by a dedicated thread `[genesis/recorders/base_recorder.py:35, 173]()`.

### Recorder Lifecycle

1.  **Initialization**: A recorder is instantiated with a `RecorderManager`, `RecorderOptions`, and a `data_func` `[genesis/recorders/base_recorder.py:25-28]()`.
2.  **Build**: The `build()` method is called, allowing the recorder to set up resources (e.g., open files, initialize plot windows) `[genesis/recorders/base_recorder.py:51-55]()`.
3.  **Start**: The `start()` method is called, which initiates the recording process. If `run_in_thread` is `True`, a background thread is started to process data from the queue `[genesis/recorders/base_recorder.py:143-147]()`.
4.  **Sampling and Processing**: During the simulation loop, the `RecorderManager` periodically calls the recorder's `record()` method `[genesis/recorders/recorder_manager.py:120-135]()`.
    *   `record()` executes `data_func()` to get the current data.
    *   If `run_in_thread` is `True`, the data is put into `_data_queue`.
    *   If `run_in_thread` is `False`, `process(data, cur_time)` is called directly on the main thread.
5.  **Stop**: The `stop()` method is called, which signals the background thread (if any) to finish processing remaining data, joins the thread, and then calls `cleanup()` `[genesis/recorders/base_recorder.py:150-160]()`.
6.  **Cleanup**: The `cleanup()` method is called to release resources `[genesis/recorders/base_recorder.py:71-78]()`.

### Recorder Data Flow

```mermaid
graph TD
    subgraph "Main Simulation Thread"
        A[SimulationLoop] --> B[RecorderManager.record]
        B --> C{Should Sample?}
        C -- Yes --> D[Call data_func]
        D --> E{run_in_thread?}
        E -- No --> F[Recorder.process]
        F --> G[ContinueSimulation]
    end

    subgraph "Background Recorder Thread"
        E -- Yes --> H[Put data into _data_queue]
        H --> I[_process_data_loop]
        I --> J[Get data from _data_queue]
        J --> K[Recorder.process]
        K --> L[Task Done]
    end

    subgraph "Lifecycle Management"
        M[RecorderManager.build] --> N[Recorder.build]
        N --> O[Recorder.start]
        O --> B
        B --> P[Recorder.stop]
        P --> Q[Recorder.cleanup]
    end
```
Sources:
* [genesis/recorders/base_recorder.py:17-20]()
* [genesis/recorders/recorder_manager.py:11-20]()
* [genesis/options/recorders.py:21-42]()
* [genesis/recorders/base_recorder.py:25-28]()
* [genesis/recorders/base_recorder.py:58-69]()
* [genesis/recorders/base_recorder.py:102-111]()
* [genesis/recorders/base_recorder.py:35]()
* [genesis/recorders/base_recorder.py:173]()
* [genesis/recorders/base_recorder.py:51-55]()
* [genesis/recorders/base_recorder.py:143-147]()
* [genesis/recorders/recorder_manager.py:120-135]()
* [genesis/recorders/base_recorder.py:150-160]()
* [genesis/recorders/base_recorder.py:71-78]()

## Plotters

Plotters are a type of recorder designed for visualizing simulation data in real-time or saving plots as images/videos using Matplotlib or PyQtGraph.

### `BasePlotter`

The `BasePlotter` class `[genesis/recorders/plotters.py:61-69]()` extends `Recorder` and provides common functionality for plotters, handling window display and video export.

*   **`_frames_buffer`**: A buffer to store rendered plot frames when `save_to_filename` is specified `[genesis/recorders/plotters.py:67]()`.
*   **`video_writer`**: If `save_to_filename` is provided in options, a `VideoFileWriter` is automatically created and managed by the `BasePlotter` to encode plot frames into a video `[genesis/recorders/plotters.py:72-81]`.
*   **`_update_plot()`**: Abstract method to update the plot visualization `[genesis/recorders/plotters.py:97-101]()`.
*   **`get_image_array()`**: Abstract method to capture the current plot as an RGB image array `[genesis/recorders/plotters.py:103-112]()`.

### Line Plotters and Vector Field Plotters

*   **`LinePlotHelper`**: Manages time-series data storage (`x_data` and `y_data`), history lengths, and subplot structuring `[genesis/recorders/plotters.py:115-120]()`.
*   **MPL Line Plotter (`MPLLinePlot` options)**: Uses Matplotlib for rendering line graphs and handles image capture for video generation `[genesis/options/recorders.py:171-214]()`.
*   **PyQt Line Plot (`PyQtLinePlot` options)**: Uses PyQtGraph for interactive, high-performance rendering `[genesis/options/recorders.py:217-220]()`.
*   **Vector Field Plotters (`MPLVectorFieldPlot`)**: Utilizes Matplotlib quivers and twist arc collections to visualize vector fields and rotational components `[genesis/tests/core/test_recorders.py:34-118]()`.

```mermaid
graph TD
    subgraph "Plotter Entity Space"
        BP[BasePlotter] --> MPLP[MPLLinePlotter]
        BP --> PyQtLP[PyQtLinePlotter]
        BP --> MPLVFP[MPLVectorFieldPlotter]
        LPH[LinePlotHelper] --> MPLP
        LPH --> PyQtLP
    end

    subgraph "Plotter Options Space"
        RO[RecorderOptions] --> BPO[BasePlotterOptions]
        BPO --> MPLP_Opt[MPLLinePlot]
        BPO --> PyQtLP_Opt[PyQtLinePlot]
        BPO --> MPLVFP_Opt[MPLVectorFieldPlot]
    end
```
Sources:
* [genesis/recorders/plotters.py:61-69]()
* [genesis/recorders/plotters.py:67]()
* [genesis/recorders/plotters.py:72-81]()
* [genesis/recorders/plotters.py:97-101]()
* [genesis/recorders/plotters.py:103-112]()
* [genesis/recorders/plotters.py:115-120]()
* [genesis/options/recorders.py:171-214]()
* [genesis/options/recorders.py:217-220]()
* [genesis/tests/core/test_recorders.py:34-118]()

## File Writers

File writers are recorders that save simulation data to various file formats, inheriting from `BaseFileWriter` `[genesis/recorders/file_writers.py:22-25]`.

### `BaseFileWriter`

*   **`build()`**: Ensures output directories exist before initialization `[genesis/recorders/file_writers.py:28-32]()`.
*   **`_initialize_writer()`**: Hook for subclasses to setup underlying file handles or encoders `[genesis/recorders/file_writers.py:37-38]()`.

### Specialized File Writers

*   **`VideoFileWriter`**: Uses `VideoEncoder` via `VideoFile` options to stream video frames asynchronously to disk `[genesis/recorders/file_writers.py:41-86]()`.
*   **`CSVFileWriter`**: Uses Python's `csv` module via `CSVFile` options to write tabular data row-by-row `[genesis/recorders/file_writers.py:88-147]()`.
*   **`NPZFileWriter`**: Buffers data in memory and serializes it to a compressed `.npz` archive upon cleanup `[genesis/recorders/file_writers.py:149-180]()`.
*   **`TrajectoryFile`**: Records full scene states into `.gstraj` files for precise simulation replay and state seeking `[genesis/options/recorders.py:133-170]()`.

```mermaid
graph TD
    subgraph "File Writer Entity Space"
        BFW[BaseFileWriter] --> VFW[VideoFileWriter]
        BFW --> CSFW[CSVFileWriter]
        BFW --> NPZFW[NPZFileWriter]
        VFW --> VE[VideoEncoder]
        CSFW --> CSV[csv.writer]
        NPZFW --> NPZ[np.savez_compressed]
    end

    subgraph "File Writer Options Space"
        BFWO[BaseFileWriterOptions] --> VF[VideoFile]
        BFWO --> CF[CSVFile]
        BFWO --> NPF[NPZFile]
        BFWO --> TF[TrajectoryFile]
    end
```
Sources:
* [genesis/recorders/file_writers.py:22-25]()
* [genesis/recorders/file_writers.py:28-32]()
* [genesis/recorders/file_writers.py:37-38]()
* [genesis/recorders/file_writers.py:41-86]()
* [genesis/recorders/file_writers.py:88-147]()
* [genesis/recorders/file_writers.py:149-180]()
* [genesis/options/recorders.py:133-170]()

## Video Encoding

The `VideoEncoder` class handles frame-by-frame video compression and multiplexing into containers using PyAV. It runs threaded operations to minimize simulation latency and automatically probes hardware-accelerated H.264 codecs when available.

Sources:
* [genesis/utils/video_encoder.py:1-120]()

---

# Page: Development and Testing

# Development and Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/contributing/ARCHITECTURE.md
- .github/contributing/CODING_CONVENTIONS.md
- .github/contributing/EXAMPLES.md
- .github/contributing/PULL_REQUESTS.md
- .github/contributing/TESTING.md
- .github/pull_request_template.md
- CLAUDE.md
- CODING_GUIDELINES.md
- genesis/constants.py
- genesis/engine/solvers/rigid/collider/broadphase.py
- tests/utils/assets.py

</details>



## Purpose and Scope

This document provides a high-level guide for developers contributing to the Genesis framework, covering development philosophies, coding standards, testing strategies, CI/CD pipelines, and validation infrastructure. It serves as an entry point to detailed child pages that document testing frameworks, MuJoCo parity validation, benchmarking, example applications, and reinforcement learning integration.

For related architectural details, see [Core Architecture](#2) and [Physics Solvers](#3).

Sources: [CODING_GUIDELINES.md:1-5](), [.github/contributing/TESTING.md:1-10]()

---

## Development Guidelines

Contributing to Genesis requires adhering to strict coding guidelines and priorities designed to maintain performance, numerical stability, and codebase cleanliness.

### Philosophy and Priorities

Genesis enforces specific trade-offs between initialization clarity and hot-path efficiency:
- **Code quality over source consistency**: Genesis conventions always take precedence over original patterns when porting external prototypes [CODING_GUIDELINES.md:12-13]().
- **Build time (maintainability first)**: Initialization code prioritizes clarity and public API usage [CODING_GUIDELINES.md:14-15]().
- **Runtime hot paths (efficiency first)**: Code executed every simulation step must minimize CPU-GPU transfers and use bulk vectorized operations [CODING_GUIDELINES.md:16-17]().
- **No legacy code**: Experimental subsystems and unused helpers are removed immediately rather than maintained for backward compatibility [CODING_GUIDELINES.md:18-19]().

Sources: [CODING_GUIDELines.md:10-19]()

### Naming and Data Access Conventions

Consistent naming and structured data access prevent review friction and maintainability debt:
- **Naming**: Use `snake_case` for variables and attributes (`link_idx`), fully spelled-out names (`joint_`), domain nouns (`entity`, `link`, `geom`), and boolean predicates with `is_` or `has_` prefixes (`is_hibernated`) [CODING_GUIDELINES.md:31-36]().
- **Data Access**: Use public getters during initialization and bulk tensor conversion utilities (`qd_to_numpy`/`qd_to_torch`) outside of tight hot paths [CLAUDE.md:43-48]().

Sources: [CODING_GUIDELINES.md:25-39](), [CLAUDE.md:43-48]()

---

## Testing and CI Architecture

The testing ecosystem integrates pytest-based verification, hardware fingerprinting, MuJoCo parity checks, and automated performance monitoring via GitHub Actions and Weights & Biases.

```mermaid
graph TB
    subgraph "Development & Testing Ecosystem"
        TestRunner["pytest Test Runner"]
        Validation["MuJoCo Parity Validation"]
        CI["GitHub Actions CI/CD"]
        WandB["Weights & Biases Monitoring"]
    end
    
    TestRunner --> Validation
    Validation --> CI
    CI --> WandB
    
    style TestRunner fill:#fff4e1
    style Validation fill:#fff4e1
    style CI fill:#fff4e1
    style WandB fill:#fff4e1
```
*Figure 1: High-level testing and CI/CD pipeline architecture linking local execution to regression tracking.*

Sources: [.github/contributing/TESTING.md:18-32](), [.github/workflows/alarm.yml:1-15]()

---

## 8.1 Testing Framework

The Genesis testing infrastructure relies on `pytest` combined with specialized fixtures, markers (`@pytest.mark.required`, `@pytest.mark.slow`, `@pytest.mark.benchmarks`), and asset management utilities from HuggingFace. Fixtures such as `initialize_genesis`, `backend`, and `precision` automatically configure the simulation context per test.

For detailed information on pytest configuration, fixtures, parameterization, and test suite organization, see [Testing Framework](#8.1).

Sources: [.github/contributing/TESTING.md:1-115](), [tests/utils/assets.py:104-171]()

---

## 8.2 Physics Validation Against MuJoCo

To ensure mathematical and physical correctness, Genesis runs continuous parity suites comparing its rigid solver against MuJoCo. This includes automated consistency checking of joint structures, mass matrices, gravity models, and contact dynamics across standard robotic benchmarks.

For details on the comparison methodology and validation test suite, see [Physics Validation Against MuJoCo](#8.2).

Sources: [tests/rigid/test_mujoco_parity.py:1-441]()

---

## 8.3 CI/CD and Benchmarking

The CI/CD pipeline runs on GitHub Actions, executing multi-backend test suites, memory profiling (`monitor_test_mem.py`), and automated performance regression detection via Weights & Biases (`alarm.py`). Performance metrics such as `runtime_fps` and `compile_time` are monitored continuously against strict thresholds.

For details on GitHub Actions workflows, regression detection rules, and benchmarking infrastructure, see [CI/CD and Benchmarking](#8.3).

Sources: [.github/workflows/alarm.yml:1-92](), [tests/monitor_test_mem.py:103-144]()

---

## 8.4 Example Applications

Genesis validates its public API surface through a rich collection of example applications spanning robotics, multi-physics coupling, and basic tutorials. These scripts double as integration tests executed automatically in headless environments.

For walkthroughs of example projects, drone simulations, collision diagnostics, and command-line conventions, see [Example Applications](#8.4).

Sources: [.github/contributing/EXAMPLES.md:1-82](), [tests/test_examples.py:1-104]()

---

## 8.5 RL Integration and Training

Genesis supports high-throughput parallel simulation tailored for reinforcement learning frameworks like `rsl-rl`. Custom environments for locomotion and manipulation leverage batched tensor operations to train robust control policies directly on GPU backends.

For a comprehensive guide on creating custom environments and training RL policies, see [RL Integration and Training](#8.5).

Sources: [.github/contributing/EXAMPLES.md:84-96](), [genesis/__init__.py:133-161]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CLAUDE.md
- CODING_GUIDELINES.md
- genesis/__init__.py
- genesis/constants.py
- genesis/engine/solvers/rigid/collider/broadphase.py
- genesis/utils/misc.py
- tests/conftest.py
- tests/test_examples.py
- tests/utils/assets.py

</details>



## Purpose and Scope

This document details Genesis's testing infrastructure, built on `pytest` and designed to validate physics simulation correctness, gradient computation, and cross-platform compatibility. The framework incorporates custom pytest hooks, automated hardware fingerprinting, resource isolation, asset downloading from Hugging Face, and continuous example integration testing.

Sources: [tests/conftest.py:1-25](), [tests/test_examples.py:1-55]()

---

## Test Execution Flow and Pytest Hooks

The test execution pipeline is governed by custom hooks in `tests/conftest.py`. When `pytest` starts, `pytest_cmdline_main` validates CLI arguments, enforces exclusive marker constraints (such as running benchmarks in isolation), and initializes process-level monitoring [tests/conftest.py:124-168]().

### Test Execution Pipeline
```mermaid
graph TB
    CLI[""pytest CLI""] --> Hooks[""pytest_cmdline_main""]
    Hooks --> Validate[""Validate Markers & Backend""]
    Validate --> Monitor[""Launch monitor_test_mem.py""]
    Monitor --> Collect[""Test Collection""]
    
    subgraph "Execution per Worker"
        Collect --> Setup[""pytest_runtest_setup""]
        Setup --> Device[""Detect GPU Backend & EGL""]
        Device --> Fixtures[""Load Session/Function Fixtures""]
        Fixtures --> Run[""Execute Test Function""]
    end
    
    Run --> Teardown[""Fixture Cleanup & GC""]
```
Sources: [tests/conftest.py:124-168]()

---

## Configuration, Skips, and Parametrization

Test parametrization and skip logic are centralized to ensure consistent reporting. 

### Canonical Skip Registry
To prevent scattered skip reasons in test files, `tests/conftest.py` maintains a canonical skip reason registry using `_skip_reason()`, normalizing trace locations to a single file line [tests/conftest.py:79-103]():
- `SKIP_NO_GPU`: Triggered when no GPU is detected [tests/conftest.py:91-91]().
- `SKIP_METAL_64BIT`: Triggered on Apple Metal GPUs when 64-bit precision is requested [tests/conftest.py:92-92]().
- `SKIP_BACKEND_UNAVAILABLE`: Triggered when a requested backend is missing [tests/conftest.py:96-96]().
- `SKIP_NO_IPC`: Triggered when the `uipc` module is unavailable [tests/conftest.py:101-101]().

### Parametrization ID Formatting
`pytest_make_parametrize_id` customizes how parametrized arguments appear in test run outputs, cleanly converting `Enum` types to their `.name` and classes to their qualified module paths [tests/conftest.py:116-122]().

Sources: [tests/conftest.py:79-122]()

---

## Test Organization and Fixtures

The testing framework provides shared fixtures for managing simulation scenes, backends, and error tolerances.

| Fixture / Constant | File | Description |
|--------------------|------|-------------|
| `backend` | `tests/conftest.py` | Returns the active backend (`gs.cpu`, `gs.cuda`, etc.). |
| `TOL_SINGLE` | `tests/conftest.py` | Error tolerance for 32-bit single precision (`5e-5`). |
| `TOL_DOUBLE` | `tests/conftest.py` | Error tolerance for 64-bit double precision (`1e-9`). |
| `initialize_genesis` | `tests/conftest.py` | Automatically initializes and tears down Genesis around tests. |

Sources: [tests/conftest.py:75-76](), [tests/conftest.py:500-525]()

---

## Asset Management and Dataset Caching

Physics and rendering tests rely on external assets (URDFs, MJCFs, meshes) retrieved from Hugging Face datasets via `tests/utils/assets.py` [tests/utils/assets.py:104-171]().

### Asset Pipeline
- **Revision Pinning**: `HUGGINGFACE_ASSETS_REVISION` pins snapshots to guarantee deterministic test environments [tests/utils/assets.py:24-25]().
- **Integrity Validation**: `get_hf_dataset` downloads assets using `snapshot_download` and validates file integrity (parsing XML structures with `ET.parse` and images with `Image.open`) [tests/utils/assets.py:123-160]().

Sources: [tests/utils/assets.py:24-25](), [tests/utils/assets.py:104-171]()

---

## Example Integration Testing

Genesis tests all user-facing examples automatically through `tests/test_examples.py` [tests/test_examples.py:1-105]().

### Example Testing Architecture
```mermaid
graph LR
    subgraph "Natural Language Space"
        UserScript[""Run All Example Scripts""]
        TimeoutCheck[""Monitor Execution Timeout""]
    end

    subgraph "Code Entity Space"
        Discovery[""test_example()""]
        Subproc[""subprocess.run(sys.executable, file)""]
        Env[""env['PYNPUT_BACKEND'] = 'dummy'""]
        Assert[""assert result.returncode == 0""]
    end

    UserScript --> Discovery
    Discovery --> Env
    Env --> Subproc
    Subproc --> TimeoutCheck
    TimeoutCheck --> Assert
```
- **Discovery**: `_discover_examples` scans the `examples/` directory against `ALLOW_PATTERNS` while omitting known problematic scripts in `IGNORE_SCRIPT_NAMES` [tests/test_examples.py:10-40]().
- **Execution**: Each example runs in an isolated subprocess with keyboard inputs disabled (`PYNPUT_BACKEND = "dummy"`) and a 600-second timeout [tests/test_examples.py:73-105]().

Sources: [tests/test_examples.py:10-105]()

---

## Differentiable Physics and Gradient Testing

To validate gradient computation in differentiable solvers, the framework compares analytical gradients against finite-difference approximations.

### Gradient Verification Mapping
```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_Opt[""Optimize Push Velocity to Reach Goal""]
        NL_Diff[""Compute Analytical vs Numerical Gradients""]
    end

    subgraph "Code Entity Space"
        Scene[""gs.Scene(requires_grad=True)""] --> Stick[""stick.set_velocity(v_i)""]
        Stick --> Solver[""rigid_solver / mpm_solver step""]
        Solver --> Loss[""loss = torch.pow(pos - goal, 2).sum()""]
        Loss --> Backward[""loss.backward()""]
        Backward --> Grad[""v_i.grad (Adjoint / Backward Pass)""]
    end

    NL_Opt -.-> Scene
    NL_Diff -.-> Backward
```
In tests such as `test_differentiable_push`, gradients with respect to initial actions are backpropagated through simulation steps, ensuring that `v_i.grad` reflects correct sensitivities [tests/rigid/test_dynamics.py:18-86]().

Sources: [tests/rigid/test_dynamics.py:18-86]()

---

# Page: Physics Validation Against MuJoCo

# Physics Validation Against MuJoCo

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- tests/rigid/test_collision.py
- tests/rigid/test_collision_nonconvex.py
- tests/rigid/test_dynamics.py
- tests/rigid/test_friction.py
- tests/rigid/test_mujoco_parity.py
- tests/utils/mujoco_parity.py
- tests/utils/simulators.py

</details>



## Purpose and Scope

This page documents the Genesis physics validation framework, which uses MuJoCo as a reference implementation to ensure the correctness of rigid body dynamics. The validation system compares Genesis and MuJoCo simulations step-by-step, verifying that model parameters, state variables, forces, and constraints match within numerical tolerances.

For information about the rigid body solver implementation itself, see **3.1 Rigid Body Dynamics**. For general testing infrastructure, see **8.1 Testing Framework**.

Sources: `tests/utils/mujoco_parity.py:11-17`

---

## Validation Philosophy

Genesis validates its rigid body physics by running identical simulations in both Genesis and MuJoCo, comparing results at multiple levels: model structure, physical parameters, and dynamic state. This approach ensures Genesis produces physically accurate results consistent with an established engine.

The validation framework utilizes three primary types of consistency checks:

1. **Model Consistency**: Verifying that physical parameters (mass, inertia, joint limits, etc.) are parsed and initialized identically.
2. **Data Consistency**: Comparing simulation state (positions, velocities, forces, contacts) at each timestep.
3. **Behavioral Consistency**: Ensuring system behavior matches over extended simulations.

Sources: `tests/utils/mujoco_parity.py:11-17`

---

## Validation Workflow

The following diagram illustrates the lifecycle of a validation test, from asset loading to numerical assertion.

### Validation Process Flow
```mermaid
graph TB
    subgraph "TestSetup"
        XMLFile["XMLFile"]
        BuildMJ["build_mujoco_sim"]
        BuildGS["build_genesis_sim"]
        MJSim["MjSim"]
        GSSim["GenesisScene"]
    end
    
    subgraph "ModelValidation"
        GetMapping["_get_model_mappings"]
        CheckModel["check_mujoco_model_consistency"]
        CompareParams["CompareParams"]
    end
    
    subgraph "SimulationLoop"
        InitState["init_paired_simulators"]
        StepLoop["StepLoop"]
        StepMJ["mj_step"]
        StepGS["scene_step"]
        CheckData["check_mujoco_data_consistency"]
        CompareState["CompareState"]
    end
    
    subgraph "ValidationResult"
        AssertClose["assert_allclose"]
        Pass["TestPass"]
        Fail["TestFail"]
    end
    
    XMLFile --> BuildMJ
    XMLFile --> BuildGS
    BuildMJ --> MJSim
    BuildGS --> GSSim
    
    MJSim --> GetMapping
    GSSim --> GetMapping
    GetMapping --> CheckModel
    CheckModel --> CompareParams
    CompareParams --> AssertClose
    
    MJSim --> InitState
    GSSim --> InitState
    InitState --> StepLoop
    StepLoop --> StepMJ
    StepLoop --> StepGS
    StepMJ --> CheckData
    StepGS --> CheckData
    CheckData --> CompareState
    CompareState --> AssertClose
    
    StepLoop -->|Continue| StepLoop
    AssertClose -->|Success| Pass
    AssertClose -->|Failure| Fail
```
Sources: `tests/utils/mujoco_parity.py:11-17`, `tests/utils/simulators.py:21-175`

---

## Model Building and Configuration

### Simulator Construction

Both simulators are built from the same XML file with matched configuration parameters. Genesis utilizes a custom MJCF parser to translate MuJoCo-specific tags into its internal entity system.

### Construction Logic
```mermaid
graph LR
    subgraph "SharedConfiguration"
        XML["URDFMJCFFile"]
        Params["CommonParameters"]
    end
    
    subgraph "MuJoCoBuild"
        MJBuild["build_mujoco_sim"]
        MJOptions["MjModelOpt"]
        MJData["mujoco_MjData"]
    end
    
    subgraph "GenesisBuild"
        GSScene["gs_Scene"]
        GSOptions["SimOptions_RigidOptions"]
        GSEntity["scene_add_entity"]
        GSBuild["scene_build"]
        GSSolver["RigidSolver"]
    end
    
    XML --> MJBuild
    Params --> MJOptions
    MJBuild --> MJOptions
    MJOptions --> MJData
    
    XML --> GSEntity
    Params --> GSOptions
    GSOptions --> GSScene
    GSEntity --> GSBuild
    GSBuild --> GSSolver
```
Sources: `tests/utils/simulators.py:21-175`

### Configuration Alignment

The `build_genesis_sim` function ensures Genesis matches MuJoCo's configuration:

| Parameter | MuJoCo Source | Genesis Target |
|-----------|---------------|----------------|
| Timestep | `mj_sim.model.opt.timestep` | `SimOptions.dt` [tests/utils/simulators.py:117-119]() |
| Gravity | `mj_sim.model.opt.gravity` | `SimOptions.gravity` [tests/utils/simulators.py:121]() |
| Solver | `mj_sim.model.opt.solver` | `RigidOptions.constraint_solver` [tests/utils/simulators.py:127]() |
| Integrator | `mj_sim.model.opt.integrator` | `RigidOptions.integrator` [tests/utils/simulators.py:126]() |
| Iterations | `mj_sim.model.opt.iterations` | `RigidOptions.iterations` [tests/utils/simulators.py:128]() |
| Tolerance | `mj_sim.model.opt.tolerance` | `RigidOptions.tolerance` [tests/utils/simulators.py:129]() |

Sources: `tests/utils/simulators.py:21-175`

---

## Index Mapping Between Systems

### Mapping Strategy

Genesis and MuJoCo may order entities differently. The validation framework establishes explicit mappings using joint and link names.

### Index Mapping System
```mermaid
graph TB
    subgraph "GenesisEntities"
        GSJoints["Joints"]
        GSBodies["Links"]
        GSDofs["DoFs"]
        GSQs["Qs"]
        GSGeoms["Geoms"]
    end
    
    subgraph "MappingFunctions"
        SearchJoint["_gs_search_by_joints_name"]
        SearchLink["_gs_search_by_links_name"]
        GetMappings["_get_model_mappings"]
    end
    
    subgraph "MuJoCoEntities"
        MJJoints["mj_joint"]
        MJBodies["mj_body"]
        MJDofs["mj_dofadr"]
        MJQs["mj_qposadr"]
        MJGeoms["mj_geom"]
    end
    
    GSJoints --> SearchJoint
    GSBodies --> SearchLink
    SearchJoint --> GetMappings
    SearchLink --> GetMappings
    
    MJJoints --> GetMappings
    MJBodies --> GetMappings
    
    GetMappings --> GSMaps["gs_maps"]
    GetMappings --> MJMaps["mj_maps"]
```
Sources: `tests/utils/mujoco_parity.py:17-176`

---

## Model Consistency Validation

The `check_mujoco_model_consistency` function verifies that mass, inertia, and solver parameters are identical across both engines.

### Verified Model Properties

| Category | Properties Checked | Code Reference |
|----------|-------------------|----------------|
| **Inertial** | `mass`, `com`, `inertia`, `ipos`, `iquat` | `tests/utils/mujoco_parity.py` |
| **DoF Params** | `damping`, `armature`, `stiffness`, `frictionloss` | `tests/utils/mujoco_parity.py` |
| **Solver Params**| `solref`, `solimp` for joints and geoms | `tests/utils/mujoco_parity.py` |
| **Body State** | `pos`, `quat` (relative to parent) | `tests/utils/mujoco_parity.py` |

Sources: `tests/utils/mujoco_parity.py:11-17`

---

## Data Consistency Validation

During each simulation step, `check_mujoco_data_consistency` compares the dynamic state of the two engines.

### Simulation State Comparison

| Quantity | Genesis Code Entity | MuJoCo Code Entity |
|----------|---------------------|-------------------|
| **Acceleration** | `dofs_state.qacc` | `data.qacc` `tests/utils/mujoco_parity.py` |
| **Smooth Forces**| `dofs_state.qf_smooth` | `data.qfrc_smooth` `tests/utils/mujoco_parity.py` |
| **Constraint Forces** | `dofs_state.qf_constraint` | `data.qfrc_constraint` `tests/utils/mujoco_parity.py` |
| **Mass Matrix** | `rigid_global_info.mass_mat` | `data.qM` `tests/utils/mujoco_parity.py` |
| **Contact Points** | `collider.get_contacts()` | `data.contact` `tests/utils/mujoco_parity.py` |

### Contact Detection Validation
Contact comparison requires sorting because engines may detect contacts in different orders. Genesis sorts contacts by their spatial position before comparing:
1. **Count Validation**: Assert `n_contacts` matches.
2. **Sorting**: Sort by position along the axis with maximum variation.
3. **Field Comparison**: Compare `pos`, `normal`, and `penetration`.

Sources: `tests/utils/mujoco_parity.py:11-17`

---

## Simulation Loop Execution

### Step-by-Step Validation

The function `simulate_and_check_mujoco_consistency` orchestrates the comparison:

1. **Initialize**: Set `qpos` and `qvel` for both engines.
2. **Forward Dynamics**: Run `mj_forward` and Genesis equivalent to sync forces.
3. **Step Loop**: For each timestep:
   - Call `scene.step()`.
   - Call `mujoco.mj_step()`.
   - Perform `check_mujoco_data_consistency`.

Sources: `tests/utils/mujoco_parity.py:11-17`

---

## Test Scenarios and Coverage

### Core Test Cases
The validation suite includes various mechanical configurations to test specific solver features.

| Test Case | System Description | Key Features Tested |
|-----------|--------------------|---------------------|
| `test_gravity` | Single sphere under gravity | Gravity application, link acceleration [tests/rigid/test_dynamics.py:18-86]() |
| `test_all_fixed` | Fixed cube | Static body behavior [tests/rigid/test_dynamics.py:90-117]() |
| `test_box_box_dynamics` | Stacked boxes | Multi-body contact, stability [tests/rigid/test_dynamics.py:119-142]() |
| `test_many_boxes_dynamics` | Many boxes falling | Broad-phase collision, performance [tests/rigid/test_dynamics.py:144-186]() |
| `test_equality_joint` | Joint equality constraints | Constraint solving, joint limits [tests/rigid/test_mujoco_parity.py:20-30]() |
| `test_equality_joint_mimic` | Mimic joint equality | Complex joint constraints [tests/rigid/test_mujoco_parity.py:32-47]() |
| `test_equality_link` | Weld/connect equality constraints | Fixed connections, kinematic chains [tests/rigid/test_mujoco_parity.py:49-77]() |
| `test_box_plane_dynamics` | Box on plane | Contact dynamics, friction cones [tests/rigid/test_mujoco_parity.py:79-112]() |
| `test_scene_aggregates_hold_across_entities` | Multiple free boxes and slider | Scene-level aggregates, inertial properties [tests/rigid/test_mujoco_parity.py:114-135]() |
| `test_frictionloss` | Hinge slide with frictionloss | Joint friction, damping [tests/rigid/test_mujoco_parity.py:137-145]() |
| `test_collision` | Tank and ball collision | Non-convex mesh collision, complex geometry [tests/rigid/test_collision_nonconvex.py:20-58]() |
| `test_nonwatertight_collision` | Spacecraft and box collision | Non-watertight mesh collision, robustness [tests/rigid/test_collision_nonconvex.py:60-112]() |
| `test_inner_corner_multi_contact` | Object wedged in L-mesh | Multi-contact resolution, stability [tests/rigid/test_collision_nonconvex.py:113-194]() |
| `test_set_dofs_frictionloss_physics` | Hinge slide with dof frictionloss | Joint friction, damping [tests/rigid/test_friction.py:15-60]() |
| `test_frictionloss_advanced` | Robot pushing box | Complex friction, contact stability [tests/rigid/test_friction.py:62-101]() |
| `test_static_friction` | Stack of boxes with static friction | Static friction models (noslip, elliptic), chain stability [tests/rigid/test_friction.py:102-140]() |

Sources: `tests/rigid/test_dynamics.py:1-186`, `tests/rigid/test_collision_nonconvex.py:1-194`, `tests/rigid/test_mujoco_parity.py:1-145`, `tests/rigid/test_friction.py:1-140`

---

## Summary

The physics validation framework provides:
* **Step-level precision**: Numerical assertions for every internal solver variable.
* **Solver coverage**: Validation for both CG and Newton-based constraint solvers.
* **Kinematic verification**: Correctness of Mass Matrix and Coriolis/Gravity bias terms.
* **Collision robustness**: Verified contact point generation across different geometries.

Sources: `tests/rigid/test_dynamics.py:1-186`, `tests/rigid/test_collision_nonconvex.py:1-194`, `tests/rigid/test_mujoco_parity.py:1-145`, `tests/rigid/test_friction.py:1-140`, `tests/utils/mujoco_parity.py:11-17`

---

# Page: CI/CD and Benchmarking

# CI/CD and Benchmarking

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/ISSUE_TEMPLATE/1-bug-report.yml
- .github/ISSUE_TEMPLATE/2-feature-request.yml
- .github/ISSUE_TEMPLATE/3-documentation.yml
- .github/ISSUE_TEMPLATE/config.yml
- .github/workflows/alarm.yml
- .github/workflows/examples.yml
- .github/workflows/generic.yml
- .github/workflows/production.yml
- .github/workflows/scripts/alarm.py
- .github/workflows/scripts/production_build.sh
- .gitignore
- genesis/utils/usd/usd_bake.py
- tests/benchmarks/test_rigid.py
- tests/monitor_test_mem.py
- tests/upload_benchmarks_table_to_wandb.py

</details>



This page documents Genesis's continuous integration and delivery (CI/CD) infrastructure, including automated testing workflows, performance benchmarking systems, and regression detection mechanisms. The CI/CD pipeline ensures code quality across multiple platforms and hardware backends while tracking performance metrics over time.

For information about the testing framework and test organization, see [Testing Framework](#8.1). For physics validation methodology, see [Physics Validation Against MuJoCo](#8.2).

## CI/CD Architecture Overview

Genesis employs a multi-tier CI/CD strategy with primary GitHub Actions workflows targeting different testing objectives and execution environments.

### CI/CD Pipeline Architecture

```mermaid
graph TB
    subgraph "Trigger_Events"
        PR["pull_request"]
        Push["push"]
        Release["release"]
        WorkflowRun["workflow_run"]
    end

    subgraph "GitHub_Actions_Workflows"
        Production[".github/workflows/production.yml"]
        Generic[".github/workflows/generic.yml"]
        Examples[".github/workflows/examples.yml"]
        Alarm[".github/workflows/alarm.yml"]
        NyxPlugin[".github/workflows/nyx_plugin.yml"]
    end

    subgraph "Execution_Environment"
        Slurm["SlurmCluster"]
        GitHubRunners["GitHubRunners"]
        GPU_T4_Runner["gpu-t4-4-core"]
    end

    subgraph "Test_Suites"
        UnitTests["pytest_unit_tests"]
        Benchmarks["pytest_benchmarks"]
        ExampleTests["pytest_examples"]
    end

    subgraph "Monitoring_And_Reporting"
        WandB["wandb_logger"]
        Artifacts["GitHub_Artifacts"]
        PRChecks["PR_Status_Checks"]
    end

    PR --> Production
    PR --> Generic
    PR --> Examples
    Push --> Production
    Release --> Generic

    Production -->|"workflow_run"| Alarm
    WorkflowRun --> NyxPlugin

    Production --> Slurm
    Generic --> GitHubRunners
    Examples --> GitHubRunners
    NyxPlugin --> GPU_T4_Runner

    Slurm --> UnitTests
    Slurm --> Benchmarks
    GitHubRunners --> UnitTests
    GitHubRunners --> ExampleTests

    Benchmarks --> Artifacts
    Benchmarks --> WandB

    Artifacts --> Alarm
    WandB --> Alarm

    Alarm --> PRChecks
    NyxPlugin --> PRChecks
```
Sources: [.github/workflows/production.yml:1-209](), [.github/workflows/generic.yml:1-194](), [.github/workflows/alarm.yml:1-191](), [.github/workflows/nyx_plugin.yml:1-141]()

## Production Workflow

The production workflow (`production.yml`) runs on self-hosted GPU infrastructure and executes comprehensive test suites including performance benchmarks.

### Workflow Configuration

| Configuration | Value | Purpose |
|--------------|--------|---------|
| Trigger | Pull requests and pushes to `main` | Validate code changes [.github/workflows/production.yml:3-10]() |
| Runner | `[self-hosted, coreweave, genesis-world]` | GPU-enabled hardware [.github/workflows/production.yml:146-150]() |
| Concurrency | Cancel in-progress runs for updated PRs | Resource optimization [.github/workflows/production.yml:38-42]() |
| Timeout | 60 minutes | Prevent hung jobs [.github/workflows/production.yml:50]() |
| Array Mode | `field` and `ndarray` | Test both computation modes [.github/workflows/production.yml:23-25]() |

Sources: [.github/workflows/production.yml:1-50]()

### Slurm Job Orchestration and Code Entities

```mermaid
graph LR
    subgraph "GitHub_Actions_Runner"
        Spawn["production.yml"]
        Monitor["alarm.yml"]
    end

    subgraph "Slurm_Cluster"
        Allocate["salloc_allocation"]
        Container["genesis_image_ver"]
        Execute["production_build.sh"]
    end

    subgraph "Test_Execution"
        UnitTest["pytest_backend_gpu"]
        Bench["tests/benchmarks/test_rigid.py"]
    end

    Spawn --> Allocate
    Allocate --> Container
    Container --> Execute
    Execute --> UnitTest
    UnitTest --> Bench
    Bench --> Monitor
```
Sources: [.github/workflows/production.yml:47-109](), [.github/workflows/scripts/production_build.sh:1-21]()

The workflow performs the following steps:
1. **Job Allocation**: Creates a Slurm allocation using `salloc` [.github/workflows/production.yml:72-76]().
2. **Container Setup**: Mounts workspace, UV cache, Genesis cache, and HuggingFace cache [.github/workflows/production.yml:56-64]().
3. **Environment Build**: Executes `[.github/workflows/scripts/production_build.sh:1-21]()` to install dependencies via `uv` [.github/workflows/scripts/production_build.sh:5-16]().
4. **Unit Testing**: Runs `pytest -v -ra --backend gpu --dev --forked ./tests` [.github/workflows/production.yml:103]().
5. **Benchmarking**: Executes benchmark suites [.github/workflows/production.yml:185-195]().
6. **Artifact Upload**: Stores `speed-test-*` and `mem-test-*` artifacts [.github/workflows/production.yml:197-209]().

Sources: [.github/workflows/production.yml:47-209](), [.github/workflows/scripts/production_build.sh:1-21]()

## Generic Workflow

The generic workflow (`generic.yml`) provides cross-platform validation across operating systems, Python versions, and compute backends.

### Test Matrix

- Operating Systems: Ubuntu x86/ARM, macOS, Windows [.github/workflows/generic.yml:24-41]()
- Python Versions: 3.10-3.13 [.github/workflows/generic.yml:25]()
- Compute Backends: CPU, GPU [.github/workflows/generic.yml:26-64]()
- Array Modes: `field`, `ndarray` [.github/workflows/generic.yml:27-72]()

Sources: [.github/workflows/generic.yml:17-83]()

### Quadrants Kernel Caching

```mermaid
graph LR
    subgraph "Cache_Generation"
        Platform["OS_Family"]
        Arch["Machine_Arch"]
        QDVer["quadrants_version"]
        Platform --> CacheKey
        Arch --> CacheKey
        QDVer --> CacheKey["cache_key_os_arch_version"]
    end

    subgraph "Cache_Operations"
        Restore["actions/cache/restore@v4"]
        RunTests["pytest_jit_compilation"]
        Save["actions/cache/save@v4"]
    end

    CacheKey --> Restore
    Restore --> RunTests
    RunTests --> Save
```
Sources: [.github/workflows/generic.yml:146-182]()

Cache configuration:
- Path: `.cache` directory [.github/workflows/generic.yml:163]()
- Key: `${OS_FAMILY}-${MACHINE_ARCH}-${QUADRANTS_VERSION}` [.github/workflows/generic.yml:164]()
- Restore Keys: Prefix matching for partial cache hits [.github/workflows/generic.yml:165-166]()

Sources: [.github/workflows/generic.yml:146-182]()

## Benchmark Infrastructure

Genesis benchmarks rigid body dynamics performance across scenarios, tracking runtime speed and memory consumption.

### Benchmark Execution Flow and Code Mapping

```mermaid
graph TB
    subgraph "Test_Execution_Code"
        Fixture["tests/benchmarks/test_rigid.py"]
        Build["scene.build()"]
        Warmup["DURATION_WARMUP=45s"]
        Record["DURATION_RECORD=15s"]
        Metrics["runtime_fps_realtime_factor"]
    end

    subgraph "Monitoring_Code"
        Monitor["tests/monitor_test_mem.py"]
        NvidiaSMI["get_cuda_usage()"]
        ProcScan["get_test_name_by_pid()"]
        MaxMem["max_mem_by_test"]
    end

    subgraph "Data_Collection"
        SpeedFile["speed_test_artifacts"]
        MemFile["mem_test_artifacts"]
        WandBLogger["wandb_api"]
    end

    Fixture --> Build
    Build --> Warmup
    Warmup --> Record
    Record --> Metrics

    Fixture --> Monitor
    Monitor --> NvidiaSMI
    NvidiaSMI --> ProcScan
    ProcScan --> MaxMem

    Metrics --> SpeedFile
    Metrics --> WandBLogger
    MaxMem --> MemFile
```
Sources: [tests/benchmarks/test_rigid.py:1-40](), [tests/monitor_test_mem.py:1-115](), [tests/upload_benchmarks_table_to_wandb.py:1-128]()

### Memory Monitoring

The memory monitoring system runs as a standalone process via `[tests/monitor_test_mem.py:1-144]`:
1. **GPU Memory Query**: Parses GPU memory via `get_cuda_usage()` [tests/monitor_test_mem.py:54-60]().
2. **Process Matching**: Uses `psutil` inside `get_test_name_by_pid()` to map PIDs to pytest test cases [tests/monitor_test_mem.py:63-81]().
3. **Tracking**: Records maximum memory per test via `format_result_line()` [tests/monitor_test_mem.py:84-90]().

Sources: [tests/monitor_test_mem.py:1-144]()

## Regression Detection (Alarm Workflow)

The alarm workflow (`alarm.yml`) runs after production benchmarks complete, comparing results against historical baselines in Weights & Biases (W&B).

### Analysis Pipeline and Tolerances

The script `[.github/workflows/scripts/alarm.py:1-559]()` performs:
1. **Parses Results**: Uses `parse_results_file()` [.github/workflows/scripts/alarm.py:112-155]().
2. **Fetches History**: Uses W&B API queries [.github/workflows/scripts/alarm.py:169-246]().
3. **Detects Regressions**: Evaluates metrics against thresholds [.github/workflows/scripts/alarm.py:395-499]().

Tolerances:
- Runtime FPS: 8% [.github/workflows/alarm.yml:99]()
- Compile Time: 30% [.github/workflows/alarm.yml:100]()
- Memory: 4% [.github/workflows/alarm.yml:101]()

Sources: [.github/workflows/scripts/alarm.py:1-559](), [.github/workflows/alarm.yml:68-107]()

## Examples Workflow

The examples workflow `[.github/workflows/examples.yml:1-79]()` executes `tests/test_examples.py` to validate example scripts against regressions and missing optional dependencies.

Sources: [.github/workflows/examples.yml:1-79]()

## Nyx Plugin Workflow

The `nyx_plugin.yml` workflow validates integration of the Nyx plugin with Genesis using `workflow_run` triggers.

Sources: [.github/workflows/nyx_plugin.yml:1-141](), [.github/nyx_plugin_commit:1-1]()

## Issue Templates

Genesis provides structured issue templates:
- Bug Report: `[.github/ISSUE_TEMPLATE/1-bug-report.yml:1-83]()`
- Feature Request: `[.github/ISSUE_TEMPLATE/2-feature-request.yml:1-51]()`
- Configuration: `[.github/ISSUE_TEMPLATE/config.yml:1-5]()`

Sources: [.github/ISSUE_TEMPLATE/1-bug-report.yml:1-83](), [.github/ISSUE_TEMPLATE/config.yml:1-5]()

## Troubleshooting

- Regression Alarms: Inspect `runtime_fps.csv` or `mem.csv` artifacts [.github/workflows/alarm.yml:139-149]().
- Slurm Failures: Check CoreWeave cluster status [.github/workflows/production.yml:51-86]().
- Nyx Plugin Failures: Inspect `.github/nyx_plugin_commit` hash validity [.github/workflows/nyx_plugin.yml:73-81]().

Sources: [.github/workflows/production.yml:51-86](), [.github/workflows/alarm.yml:139-149](), [.github/workflows/nyx_plugin.yml:73-81]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/collision/pyramid.py
- examples/collision/tower.py
- examples/coupling/cloth_attached_to_rigid.py
- examples/coupling/cloth_on_rigid.py
- examples/coupling/cut_dragon.py
- examples/coupling/flush_cubes.py
- examples/coupling/sand_wheel.py
- examples/coupling/sph_mpm.py
- examples/coupling/sph_rigid.py
- examples/coupling/water_wheel.py
- examples/drone/fly.py
- examples/drone/interactive_drone.py
- examples/rigid/control_franka.py
- examples/rigid/merge_entities.py
- examples/sap_coupling/fem_fixed_constraint.py
- examples/sap_coupling/fem_sphere_and_cube.py
- examples/sap_coupling/franka_grasp_fem_sphere.py
- examples/sap_coupling/franka_grasp_rigid_cube.py
- examples/speed_benchmark/anymal_c.py
- examples/tutorials/advanced_muscle.py
- examples/tutorials/control_your_robot.py

</details>



This document showcases example applications demonstrating Genesis's physics simulation capabilities. These examples illustrate single-solver simulations, multi-material coupling, robotics control, and collision diagnostics. The examples serve as practical demonstrations of the systems described in the Physics Solvers ([Physics Solvers](#3)), Entity System ([Entity System](#4)), and Visualization System ([Visualization System](#5)) documentation.

## Overview

Genesis includes a collection of example applications in the `examples/` directory that demonstrate:

- **Single-solver simulations**: Individual material types using dedicated solvers (Rigid, MPM, FEM, SPH, PBD).
- **Multi-material coupling**: Interaction between different physics solvers via SAP and coupling mechanisms (Rigid-MPM, Rigid-FEM, SPH-MPM).
- **Robotics applications**: Drone control, quadruped locomotion, robotic manipulation, and grasp planning.
- **Collision diagnostics**: Stress-testing large-scale contact resolution, stacking stability, and complex geometry collisions.

Each example follows a common structure:
1. **Initialization**: `gs.init()` with backend (CPU/GPU) and precision settings [examples/collision/tower.py:21]().
2. **Scene creation**: Configure `SimOptions`, solver-specific options (`RigidOptions`, `FEMOptions`, `MPMOptions`, `SAPCouplerOptions`), and viewer settings [examples/sap_coupling/franka_grasp_fem_sphere.py:20-43]().
3. **Entity addition**: Create entities with appropriate morphs (`URDF`, `MJCF`, `Mesh`, `Box`, `Sphere`, `Plane`) [examples/sap_coupling/franka_grasp_fem_sphere.py:45-65]().
4. **Scene building**: Call `scene.build()` to prepare simulation and allocate tensor buffers [examples/sap_coupling/franka_grasp_fem_sphere.py:67]().
5. **Simulation loop**: Step through time with `scene.step()` alongside control inputs or state updates [examples/sap_coupling/franka_grasp_fem_sphere.py:73-92]().

Sources: [examples/collision/tower.py:21](), [examples/sap_coupling/franka_grasp_fem_sphere.py:20-92]()

## Example Application Architecture

Diagram showing the bridging between high-level example application setup and low-level engine code entities.

```mermaid
graph TB
    subgraph "Example Application Space"
        Init["gs.init()"]
        Scene["gs.Scene()"]
        AddEntity["scene.add_entity()"]
        Build["scene.build()"]
        Step["scene.step()"]
    end
    
    subgraph "Code Entity Space"
        Simulator["genesis.engine.Simulator"]
        RigidSolver["genesis.engine.solvers.RigidSolver"]
        MPMSolver["genesis.engine.solvers.MPMSolver"]
        FEMEntity["genesis.engine.entities.FEMEntity"]
        RigidEntity["genesis.engine.entities.RigidEntity"]
    end
    
    Init --> Simulator
    Scene --> Simulator
    AddEntity --> FEMEntity
    AddEntity --> RigidEntity
    Build --> RigidSolver
    Step --> Simulator
    Simulator --> RigidSolver
    Simulator --> MPMSolver
```

**Example Application Mapping**: Association between high-level application calls and underlying engine entities.

Sources: [examples/sap_coupling/franka_grasp_fem_sphere.py:18-67]()

## Drone Simulation and Control

Genesis provides specialized support for drone simulation through entity morphs and aerodynamic models.

### Interactive and Automated Flight
- **Interactive Drone**: Uses keyboard inputs via `DroneController` [examples/drone/interactive_drone.py:9-33]() to adjust rotor RPMs in real time [examples/drone/interactive_drone.py:122](). Keybind callbacks handle directional forces and thrust increments [examples/drone/interactive_drone.py:99-107]().
- **Automated Flight**: Executes pre-recorded trajectories (`fly.py`) by directly assigning propeller RPM arrays across simulation timesteps [examples/drone/fly.py:41-173]().

```mermaid
graph LR
    subgraph "Interactive Logic"
        Controller["DroneController.update_rpms()"]
        SetProp["drone.set_propellers_rpm(rpms)"]
        SceneStep["scene.step()"]
    end
    
    Controller --> SetProp
    SetProp --> SceneStep
```

**Drone Control Flow**: Mapping from controller RPM updates to `drone` entity propulsions and simulation stepping.

Sources: [examples/drone/interactive_drone.py:9-126](), [examples/drone/fly.py:41-173]()

## Locomotion and Quadruped Control

Locomotion examples focus on high-frequency control, joint actuator configuration, and PD control loops.

- **Scene Setup**: Configures `SimOptions` with tight time steps and specialized solver options [examples/speed_benchmark/anymal_c.py:30-33]().
- **Actuation Setup**: Configures proportional-derivative (PD) gains (`kp`, `kv`) and torque limits for articulated joints [examples/rigid/merge_entities.py:88-100]().
- **Multi-Body Merging**: `merge_entities.py` demonstrates linking articulated sub-assemblies (e.g., attaching a Franka hand URDF/MJCF to a panda arm) using `hand.attach(franka, "attachment")` [examples/rigid/merge_entities.py:73]().

Sources: [examples/speed_benchmark/anymal_c.py:30-33](), [examples/rigid/merge_entities.py:73-100]()

## Robotic Manipulation and SAP Coupling

Robotics manipulation often interacts with deformable objects or rigid items via Genesis's Subspace Accelerated Particle (SAP) coupler framework.

### Franka Grasping Examples
- **Rigid Object Grasping**: `franka_grasp_rigid_cube.py` configures a Franka Panda robot grasping a rigid box using `SAPCouplerOptions` [examples/sap_coupling/franka_grasp_rigid_cube.py:27-58](). It performs IK targeting, force-controlled gripping, and lifting [examples/sap_coupling/franka_grasp_rigid_cube.py:70-85]().
- **Deformable FEM Sphere Grasping**: `franka_grasp_fem_sphere.py` couples a rigid Franka manipulator with a linear corotated elastic FEM sphere [examples/sap_coupling/franka_grasp_fem_sphere.py:45-64]() using tight convergence tolerances in `SAPCouplerOptions` [examples/sap_coupling/franka_grasp_fem_sphere.py:32-37]().
- **FEM Vertex Constraints**: `fem_fixed_constraint.py` demonstrates applying kinematic target constraints directly to FEM mesh vertices via `cube.set_vertex_constraints(verts_idx, target_poss)` [examples/sap_coupling/fem_fixed_constraint.py:74-77]().

Sources: [examples/sap_coupling/franka_grasp_rigid_cube.py:27-85](), [examples/sap_coupling/franka_grasp_fem_sphere.py:32-64](), [examples/sap_coupling/fem_fixed_constraint.py:74-77]()

## Multi-Physics and Collision Scenarios

Genesis excels at multi-physics coupling and stress-testing collision pipelines.

### Rigid Collisions and Stacking
- **Tower Stress-Test**: `tower.py` stacks up to 50 alternating layers of boxes and drops high-mass primitives or meshes (`duck.obj`) to test narrow-phase collision robustness [examples/collision/tower.py:41-85]().
- **Pyramid Stability**: `pyramid.py` builds parametric box pyramids under gravity with adjustable pile settings (`--pile-type static` or `falling`) [examples/collision/pyramid.py:9-54]().

### Coupled Multi-Domain Simulations
- **Sand-Wheel Interaction**: `sand_wheel.py` combines rigid wheels (`gs.materials.Rigid`) with an MPM sand emitter (`gs.materials.MPM.Sand()`) communicating via coupling friction and needs-coup flags [examples/coupling/sand_wheel.py:39-106]().
- **Cloth on Rigid Bodies**: `cloth_on_rigid.py` drops a PBD cloth mesh over a fixed frictionless rigid sphere [examples/coupling/cloth_on_rigid.py:44-64]().
- **Advanced Muscle Actuation**: `advanced_muscle.py` simulates actuated soft bodies using `MPM.Muscle` and `FEM.Muscle` materials with neo-Hookean models, applying dynamic actuation trajectories (`set_actuation`) [examples/tutorials/advanced_muscle.py:50-78]().

Sources: [examples/collision/tower.py:41-85](), [examples/collision/pyramid.py:9-54](), [examples/coupling/sand_wheel.py:39-106](), [examples/coupling/cloth_on_rigid.py:44-64](), [examples/tutorials/advanced_muscle.py:50-78]()

## Summary of Example Categories

| Category | Key Files | Solvers Used | Features |
| :--- | :--- | :--- | :--- |
| **Drone** | `interactive_drone.py`, `fly.py` | Rigid | Rotor aerodynamics, RPM control, trajectory playback |
| **Locomotion & Articulation** | `merge_entities.py`, `anymal_c.py` | Rigid | Entity attachment, high-frequency PD control |
| **Manipulation & SAP** | `franka_grasp_rigid_cube.py`, `franka_grasp_fem_sphere.py`, `fem_fixed_constraint.py` | Rigid, FEM, SAP Coupler | IK planning, force control, elastic FEM coupling, vertex constraints |
| **Collisions** | `tower.py`, `pyramid.py` | Rigid | Large-scale stacking, contact resolution, stress testing |
| **Multi-Physics Coupling** | `sand_wheel.py`, `cloth_on_rigid.py`, `advanced_muscle.py` | Rigid, MPM, PBD, FEM | Sand emitters, cloth draping, muscle actuation |

Sources: [examples/drone/interactive_drone.py](), [examples/drone/fly.py](), [examples/rigid/merge_entities.py](), [examples/speed_benchmark/anymal_c.py](), [examples/sap_coupling/franka_grasp_rigid_cube.py](), [examples/sap_coupling/franka_grasp_fem_sphere.py](), [examples/sap_coupling/fem_fixed_constraint.py](), [examples/collision/tower.py](), [examples/collision/pyramid.py](), [examples/coupling/sand_wheel.py](), [examples/coupling/cloth_on_rigid.py](), [examples/tutorials/advanced_muscle.py]()

---

# Page: RL Integration and Training

# RL Integration and Training

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/drone/README.md
- examples/drone/fly_route.py
- examples/drone/hover_env.py
- examples/drone/hover_eval.py
- examples/drone/hover_train.py
- examples/drone/quadcopter_controller.py
- examples/locomotion/backflip/double.pt
- examples/locomotion/backflip/readme.md
- examples/locomotion/backflip/single.pt
- examples/locomotion/go2_backflip.py
- examples/locomotion/go2_env.py
- examples/locomotion/go2_eval.py
- examples/locomotion/go2_train.py
- examples/manipulation/behavior_cloning.py
- examples/manipulation/grasp_env.py
- examples/manipulation/grasp_eval.py
- examples/manipulation/grasp_train.py

</details>



## Purpose and Scope

This document describes how to integrate Genesis with reinforcement learning (RL) frameworks and train policies for robotics tasks. It covers environment interface design, parallel environment support, integration with RL libraries (specifically `rsl-rl`), and the complete training/evaluation workflow for various domains including drones, locomotion, and manipulation.

For information about the underlying simulation engine, see [Core Architecture](#2). For sensor systems that provide observations, see [Sensor Framework](#6). For entity state queries and control, see [State Queries and Control](#4.4).

---

## Overview

Genesis provides a flexible foundation for RL training by:

1.  **Vectorized Parallel Environments**: Running thousands of environment instances in parallel on GPU.
2.  **Standard Interface**: Implementing patterns for `step()`, `reset()`, and observation/reward computation.
3.  **Framework Agnostic**: Compatible with any RL library that expects standard environment interfaces, such as `rsl-rl`.
4.  **High Performance**: Leveraging Genesis's GPU-accelerated physics and "Performance Mode" for high throughput.

The typical workflow involves creating a custom environment class that wraps a Genesis scene, defining observation/action spaces, implementing reward functions, and connecting to an RL training framework.

Sources: [examples/drone/README.md:30-78](), [examples/drone/hover_env.py:19-56](), [examples/locomotion/go2_env.py:15-75]()

---

## Environment Architecture

### Core Components

```mermaid
graph TB
    subgraph "RL Framework Layer"
        Trainer[""OnPolicyRunner (rsl-rl)""]
        Policy[""ActorCritic Neural Network""]
    end
    
    subgraph "Environment Layer"
        Env[""Custom Environment (HoverEnv, Go2Env, GraspEnv)""]
        Interface[""step(actions) reset() reset_idx(envs_idx)""]
        ObsBuf[""obs_buf Observation Tensors""]
        RewBuf[""rew_buf Reward Tensors""]
        ResetBuf[""reset_buf Done Flags""]
    end
    
    subgraph "Genesis Simulation Layer"
        Scene[""gs.Scene n_envs parallel instances""]
        Entities[""Entities (DroneEntity, RigidEntity)""]
        StateQueries[""get_pos() get_quat() get_vel()""]
        Actions[""set_propellers_rpm() set_dofs_kp() / set_dofs_kv()""]
    end
    
    subgraph "Reward System"
        RewardFuncs[""_reward_tracking_lin_vel() _reward_smooth() _reward_crash()""]
        RewardScales[""reward_scales dt-weighted""]
        EpisodeSums[""episode_sums Logging""]
    end
    
    Trainer -->|"actions"| Policy
    Policy -->|"actions"| Interface
    Interface -->|"step(actions)"| Env
    
    Env --> ObsBuf
    Env --> RewBuf
    Env --> ResetBuf
    Env --> RewardFuncs
    
    RewardFuncs --> RewardScales
    RewardScales --> RewBuf
    RewardFuncs --> EpisodeSums
    
    Env --> Scene
    Scene --> Entities
    Entities --> StateQueries
    Entities --> Actions
    
    StateQueries -.provides.-> ObsBuf
    Actions -.controls.-> Entities
    
    ObsBuf -->|"obs, rew, done, info"| Interface
    RewBuf -->|"obs, rew, done, info"| Interface
    ResetBuf -->|"obs, rew, done, info"| Interface
    Interface -->|"experience"| Trainer
```

**Diagram: RL Environment Architecture**

The environment sits between the RL training framework and Genesis simulation, translating between policy actions and simulation control, and computing observations and rewards from simulation state.

Sources: [examples/drone/hover_env.py:17-122](), [examples/locomotion/go2_env.py:15-75](), [examples/manipulation/grasp_env.py:25-188]()

---

## Environment Interface

### Standard Methods

A Genesis RL environment typically implements three core methods:

#### step(actions)

Executes one simulation step with the provided actions. It involves clipping actions, applying control to entities, stepping the scene, and updating buffers.

```mermaid
graph LR
    A[""actions (n_envs, n_actions)""]
    B[""Clip & Process Actions""]
    C[""Apply to Entities set_dofs_position() / rpm""]
    D[""scene.step()""]
    E[""Update State Buffers""]
    F[""Check Termination""]
    G[""Compute Rewards""]
    H[""Compute Observations""]
    I[""Return (obs, rew, done, info)""]
    
    A --> B
    B --> C
    C --> D
    D --> E
    E --> F
    F --> G
    G --> H
    H --> I
```

**Diagram: step() Method Workflow**

Sources: [examples/drone/hover_env.py:139-166](), [examples/locomotion/go2_env.py:155-200]()

#### reset() and reset_idx(envs_idx)

Environment reset is handled at two levels:

*   **`reset()`**: Resets all environments, typically called at the start of training [examples/drone/hover_env.py:125]().
*   **`reset_idx(envs_idx)`**: Resets specific environment instances mid-training when episodes terminate [examples/drone/hover_env.py:127-148]().

The `reset_idx()` method is critical for efficient vectorized training, allowing individual environments to reset independently without blocking others.

Sources: [examples/drone/hover_env.py:125-148](), [examples/locomotion/go2_env.py:242-269]()

### Buffer Management

Environments maintain persistent PyTorch tensors for all parallel instances, usually initialized in `__init__` or a helper:

| Buffer | Shape | Purpose |
| :--- | :--- | :--- |
| `obs_buf` | `(num_envs, num_obs)` | Current observations for all environments |
| `rew_buf` | `(num_envs,)` | Rewards for current step |
| `reset_buf` | `(num_envs,)` | Boolean/Int flags indicating episode termination |
| `episode_length_buf` | `(num_envs,)` | Steps elapsed in current episode |
| `actions` | `(num_envs, num_actions)` | Current actions applied |
| `last_actions` | `(num_envs, num_actions)` | Previous actions (for smoothness/rate rewards) |

Sources: [examples/drone/hover_env.py:109-122](), [examples/locomotion/go2_env.py:103-137](), [examples/manipulation/grasp_env.py:183-188]()

---

## Creating Custom Environments

### Environment Initialization

Create the scene and add entities. Call `scene.build(n_envs=num_envs)` to parallelize.

```python
# From examples/locomotion/go2_env.py:35-74
self.scene = gs.Scene(
    sim_options=gs.options.SimOptions(dt=self.dt, substeps=2),
    rigid_options=gs.options.RigidOptions(
        enable_self_collision=False,
        max_collision_pairs=20,
    ),
    show_viewer=show_viewer,
)
self.scene.add_entity(gs.morphs.URDF(file="urdf/plane/plane.urdf", fixed=True))
self.robot = self.scene.add_entity(gs.morphs.URDF(file="urdf/go2/urdf/go2.urdf"))
self.scene.build(n_envs=num_envs)
```

Sources: [examples/locomotion/go2_env.py:35-74](), [examples/drone/hover_env.py:40-99]()

### Reward Function Registration

Dynamically register reward functions with their scales during `__init__`:

```python
# From examples/drone/hover_env.py:101-106
self.reward_functions, self.episode_sums = dict(), dict()
for name in self.reward_scales.keys():
    self.reward_scales[name] *= self.dt # Weight by time
    self.reward_functions[name] = getattr(self, "_reward_" + name)
    self.episode_sums[name] = torch.zeros((self.num_envs,), device=gs.device, dtype=gs.tc_float)
```

Sources: [examples/drone/hover_env.py:101-106](), [examples/locomotion/go2_env.py:140-145]()

### State Synchronization

Query entity state and transform to local frames for observations:

```python
# From examples/drone/hover_env.py:153-162
self.base_pos[:] = self.drone.get_pos()
self.base_quat[:] = self.drone.get_quat()
inv_base_quat = inv_quat(self.base_quat)
self.base_lin_vel[:] = transform_by_quat(self.drone.get_vel(), inv_base_quat)
self.base_ang_vel[:] = transform_by_quat(self.drone.get_ang(), inv_base_quat)
```

Sources: [examples/drone/hover_env.py:153-162](), [examples/locomotion/go2_env.py:164-180]()

---

## Integration with RL Frameworks

### rsl-rl Integration

Genesis environments integrate with `rsl-rl` via the `OnPolicyRunner`.

```mermaid
graph TB
    subgraph "Training Script (hover_train.py)"
        InitGS[""gs.init() performance_mode=True""]
        CreateEnv[""HoverEnv() num_envs=8192""]
        GetCfg[""get_train_cfg() PPO Hyperparams""]
        Runner[""OnPolicyRunner() env, train_cfg, log_dir""]
        Learn[""runner.learn() num_learning_iterations""]
    end
    
    subgraph "OnPolicyRunner (rsl-rl)"
        Rollout[""Collect Rollouts num_steps_per_env""]
        Update[""Update Policy PPO Algorithm""]
        Save[""Save Checkpoint model_N.pt""]
    end
    
    InitGS --> CreateEnv
    CreateEnv --> GetCfg
    GetCfg --> Runner
    Runner --> Learn
    Learn --> Rollout
    Rollout --> Update
    Update --> Save
```

**Diagram: Training Workflow with rsl-rl**

Sources: [examples/drone/hover_train.py:114-157](), [examples/locomotion/go2_train.py:142-172]()

### Configuration Structure

Training requires dictionaries for the algorithm, actor, and critic.

```python
# From examples/drone/hover_train.py:20-35
train_cfg_dict = {
    "algorithm": {
        "class_name": "PPO",
        "learning_rate": 0.0003,
        "num_learning_epochs": 5,
        "num_mini_batches": 4,
    },
    "actor": {
        "class_name": "MLPModel",
        "hidden_dims": [128, 128],
        "activation": "tanh",
    },
    "num_steps_per_env": 100,
    "save_interval": 100,
}
```

Sources: [examples/drone/hover_train.py:20-60](), [examples/locomotion/go2_train.py:19-61]()

---

## Observations and Actions

### Observation Space Design

Observations are typically concatenated tensors of robot state, normalized by scales.

```python
# From examples/locomotion/go2_backflip.py:81-99
self.obs_buf = torch.cat(
    [
        self.base_ang_vel * self.obs_scales["ang_vel"],
        self.projected_gravity,
        (self.dof_pos - self.default_dof_pos) * self.obs_scales["dof_pos"],
        self.dof_vel * self.obs_scales["dof_vel"],
        self.actions,
        self.last_actions,
        torch.sin(phase),
        torch.cos(phase),
    ],
    axis=-1,
)
```

Sources: [examples/drone/hover_env.py:190-204](), [examples/locomotion/go2_backflip.py:81-99]()

### Action Space Design

Actions are mapped to low-level controls like joint PD targets or motor RPM.

*   **Drones**: `DroneEntity.set_propellers_rpm()` [examples/drone/hover_env.py:144]().
*   **Legged Robots**: `RigidEntity.set_dofs_position()` with PD gains set via `set_dofs_kp()` [examples/locomotion/go2_env.py:85-86]().

Sources: [examples/drone/hover_env.py:144](), [examples/locomotion/go2_env.py:85-86]()

---

## Reward Design

### Component Examples

| Component | Logic | Typical Use |
| :--- | :--- | :--- |
| **Tracking** | `exp(-dist^2 / sigma)` | Velocity tracking in locomotion [examples/locomotion/go2_train.py:120-125]() |
| **Smoothness** | `sum(square(actions - last_actions))` | Penalize jerky movements [examples/drone/hover_train.py:98]() |
| **Crash** | `reset_buf` boolean mask | Penalty for termination [examples/drone/hover_train.py:101]() |

Sources: [examples/drone/hover_train.py:96-102](), [examples/locomotion/go2_train.py:119-131]()

---

## Evaluation and Deployment

### Loading Trained Policies

Evaluation involves loading the saved checkpoint into the runner and extracting the inference policy.

```python
# From examples/drone/hover_eval.py:55-57
runner = OnPolicyRunner(env, train_cfg, log_dir, device=gs.device)
runner.load(os.path.join(log_dir, f"model_{args.ckpt}.pt"))
policy = runner.get_inference_policy(device=gs.device)
```

Sources: [examples/drone/hover_eval.py:55-57](), [examples/manipulation/grasp_eval.py:22-34]()

### Video Recording

The `Camera` or `Sensor` systems can be used to record evaluation rollouts.

```python
# From examples/drone/hover_eval.py:63-68
if args.record:
    env.cam.start_recording(save_to_filename="out/hover.mp4", fps=env_cfg["max_visualize_FPS"])
    for _ in range(max_sim_step):
        actions = policy(obs_dict)
        obs_dict, rews, dones, infos = env.step(actions)
    env.cam.stop_recording()
```

Sources: [examples/drone/hover_eval.py:63-68](), [examples/manipulation/grasp_eval.py:86-91]()

---

## Performance Optimization

### Best Practices

1.  **Performance Mode**: Set `performance_mode=True` in `gs.init()` to disable safety checks and maximize throughput [examples/drone/hover_train.py:130]().
2.  **Precision**: Use `precision="32"` for faster GPU arithmetic compared to 64-bit [examples/drone/hover_train.py:130]().
3.  **Vectorization**: Use large batch sizes (e.g., `num_envs=8192`) to saturate GPU compute [examples/drone/hover_train.py:124]().
4.  **Substepping**: Use the minimum number of substeps required for physical stability (e.g., `substeps=2`) to reduce computation per control step [examples/locomotion/go2_env.py:38]().

Sources: [examples/drone/hover_train.py:124-130](), [examples/locomotion/go2_env.py:36-39]()

---

## Advanced: Behavior Cloning

Genesis supports multi-stage training pipelines, such as training a privileged RL teacher followed by a vision-based BC student.

```mermaid
graph LR
    RL[""RL Stage (Privileged Obs)""]
    BC[""BC Stage (Vision Obs)""]
    Teacher[""Teacher Policy""]
    
    RL --> Teacher
    Teacher --> BC
```

**Diagram: Multi-Stage RL to BC Pipeline**

Sources: [examples/manipulation/grasp_train.py:21-115](), [examples/manipulation/grasp_eval.py:37-50]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- RELEASE.md
- genesis/engine/scene.py
- genesis/engine/simulator.py
- genesis/engine/solvers/base_solver.py
- genesis/engine/solvers/rigid/constraint/solver.py
- genesis/engine/solvers/rigid/constraint/solver_breakdown.py
- genesis/engine/solvers/rigid/rigid_solver.py
- genesis/utils/array_class.py
- genesis/version.py
- pyproject.toml

</details>



This page provides definitions of codebase-specific terms, jargon, abbreviations, and domain concepts required by onboarding engineers working with the Genesis codebase. It establishes precise mappings between high-level physical simulation concepts and their concrete implementations, classes, and functions within the repository.

---

## Core Simulation Concepts

### Scene
The top-level orchestrator and container for all physical entities, solvers, visualizers, and sensors within a simulation environment [genesis/engine/scene.py:140-144](). It manages the global build sequence, time stepping, and parallel environment layout.
*   **Implementation**: `Scene` class in `genesis/engine/scene.py` [genesis/engine/scene.py:140-143]().
*   **Key Functions**: `Scene.build()` [genesis/engine/scene.py:228-300]() initializes solvers and environments; `Scene.step()` [genesis/engine/scene.py:480-520]() advances the simulation.

Sources:
- `genesis/engine/scene.py`

---

### Solver
A specialized engine responsible for a specific physics domain (e.g., Rigid Body, FEM, MPM, SPH, PBD, SF). Genesis utilizes a multi-physics architecture where multiple solvers coexist and interact through a central simulator and coupler [genesis/engine/simulator.py:54-66]().
*   **Implementation**: Base class `Solver` in `genesis/engine/solvers/base_solver.py` [genesis/engine/solvers/base_solver.py:10-40]().
*   **Key Subclasses**: `RigidSolver` [genesis/engine/solvers/rigid/rigid_solver.py:118-125](), `FEMSolver`, `MPMSolver` [genesis/engine/simulator.py:108-112]().

Sources:
- `genesis/engine/solvers/base_solver.py`
- `genesis/engine/solvers/rigid/rigid_solver.py`
- `genesis/engine/simulator.py`

---

### Entity
The primary abstraction for physical objects. Entities represent high-level structures (such as robots, rigid objects, fluids, or deformable bodies) composed of lower-level primitives like links, geoms, and joints.
*   **Implementation**: Base class `Entity` in `genesis/engine/entities/base_entity.py` [genesis/engine/entities/base_entity.py:15-50]().
*   **Key Subclasses**: `RigidEntity`, `DroneEntity`, `HybridEntity` [genesis/engine/simulator.py:18-18]().

Sources:
- `genesis/engine/entities/base_entity.py`
- `genesis/engine/simulator.py`

---

### Morph
A geometric specification used to define the shape, file source (URDF, MJCF, mesh), or primitive parameters of an entity prior to building it into the simulation.
*   **Implementation**: `Morph` options classes in `genesis/options/morphs.py`.
*   **Key Types**: `gs.morphs.URDF`, `gs.morphs.MJCF`, `gs.morphs.Mesh`, `gs.morphs.Primitive` [README.md:35-35]().

Sources:
- `README.md`

---

## Rigid Body Dynamics Jargon

### ABD (Articulated Body Dynamics)
The recursive algorithm framework used for simulating multi-body articulated systems connected by joints. Genesis implements forward kinematics, forward dynamics, and mass matrix factorization within the ABD module [genesis/engine/solvers/rigid/rigid_solver.py:90-112]().
*   **Code Pointer**: `genesis/engine/solvers/rigid/abd/` directory.

Sources:
- `genesis/engine/solvers/rigid/rigid_solver.py`

---

### DOF (Degree of Freedom)
A single scalar coordinate representing a degree of freedom in an articulated joint or free body.
*   **Code Pointer**: Managed within `RigidSolver` state structures (`DynState`, `ConstraintState`) in `genesis/utils/array_class.py`.

Sources:
- `genesis/utils/array_class.py`

---

### Warmstart
An optimization initialization technique where constraint multipliers or solver guesses from the previous substep are reused as initial conditions for the current iteration to accelerate convergence.
*   **Implementation**: Categorized under `DataKind.STATE` or checkpoint states in `genesis/utils/array_class.py` [genesis/utils/array_class.py:141-162]().

Sources:
- `genesis/utils/array_class.py`

---

### Contact Island
A disjoint subset of bodies or links connected through active contacts and joints. Grouping constraints by islands permits independent parallel resolution across distinct clusters.
*   **Implementation**: `func_build_islands` and `func_group_constraints_by_island` in `genesis/engine/solvers/rigid/constraint/island.py` [genesis/engine/solvers/rigid/constraint/solver.py:27-37]().

Sources:
- `genesis/engine/solvers/rigid/constraint/solver.py`

---

## Technical & Infrastructure Terms

### Quadrants
The cross-platform compiler and domain-specific language (DSL) utilized by Genesis to lower Python kernel code into high-performance execution targets including CUDA, AMD ROCm, Apple Metal, and CPU backends [README.md:13-13]().
*   **Code Pointer**: Imported as `import quadrants as qd` [genesis/utils/array_class.py:12-12]().

Sources:
- `genesis/utils/array_class.py`
- `README.md`

---

### Zero-copy
A memory management mechanism enabling direct sharing of buffer memory between Quadrants tensor allocation and PyTorch tensors without redundant host-device duplication.
*   **Configuration**: `gs.use_zerocopy` flag [genesis/utils/array_class.py:19-21]().

Sources:
- `genesis/utils/array_class.py`

---

### DataKind
An `IntEnum` classifying every array and scalar yielded by solvers (`CONSTANT`, `INFO`, `STATE`, `DERIVED`, `SCRATCH`) to manage checkpointing, serialization, trajectory recording, and autodiff pipelines [genesis/utils/array_class.py:141-162]().
*   **Implementation**: `DataKind` in `genesis/utils/array_class.py` [genesis/utils/array_class.py:141-162]().

Sources:
- `genesis/utils/array_class.py`

---

## Rigid Body Collision and Constraint Jargon

### Collider
The subsystem responsible for broad-phase and narrow-phase collision detection between geoms, maintaining contact pairs and computing contact distances and normals.
*   **Implementation**: `Collider` class in `genesis/engine/solvers/rigid/collider/` [genesis/engine/solvers/rigid/rigid_solver.py:128-128]().

Sources:
- `genesis/engine/solvers/rigid/rigid_solver.py`

---

### GJK (Gilbert-Johnson-Keerthi)
A narrow-phase collision detection algorithm used to compute the minimum distance between convex polytopes.
*   **Implementation**: `gjk` module in `genesis/engine/solvers/rigid/collider/`.

Sources:
- `genesis/engine/solvers/rigid/collider/collider.py`

---

### MPR (Minkowski Portal Refinement)
A narrow-phase algorithm used alongside or as a fallback to GJK for robust penetration depth and contact point determination between convex shapes [RELEASE.md:26-27]().
*   **Implementation**: `mpr` module in `genesis/engine/solvers/rigid/collider/`.

Sources:
- `RELEASE.md`

---

### SDF (Signed Distance Field)
A spatial representation storing the signed shortest distance from any point to the nearest geometry surface, utilized for fast non-convex collision queries and terrain interaction [RELEASE.md:45-45]().
*   **Implementation**: `SDF` utility in `genesis/utils/sdf.py`.

Sources:
- `RELEASE.md`

---

### ConstraintSolver
The subsystem that formulates and solves equality and inequality constraints (contacts, joint limits, friction limits, equality welds) using iterative solvers such as Conjugate Gradient (CG) or Newton methods [genesis/engine/solvers/rigid/constraint/solver.py:118-132]().
*   **Implementation**: `ConstraintSolver` in `genesis/engine/solvers/rigid/constraint/solver.py` [genesis/engine/solvers/rigid/constraint/solver.py:118-118]().

Sources:
- `genesis/engine/solvers/rigid/constraint/solver.py`

---

## System Mapping Diagrams

### Natural Language Space to Code Entity Space (Physics Pipeline)

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        NL_SCENE["Simulation Scene"]
        NL_RIGID["Rigid Body Solver"]
        NL_COLLISION["Collision Detection"]
        NL_CONSTRAINT["Constraint Solver"]
        NL_COMPILER["Kernel Compiler"]
    end

    subgraph "Code_Entity_Space"
        CE_SCENE["Scene(genesis/engine/scene.py)"]
        CE_RIGID["RigidSolver(genesis/engine/solvers/rigid/rigid_solver.py)"]
        CE_COLLIDER["Collider(genesis/engine/solvers/rigid/collider/)"]
        CE_CONSTRAINT["ConstraintSolver(genesis/engine/solvers/rigid/constraint/solver.py)"]
        CE_QD["quadrants(qd)"]
    end

    NL_SCENE -->|"Initialized by"| CE_SCENE
    NL_RIGID -->|"Executed by"| CE_RIGID
    NL_COLLISION -->|"Handled by"| CE_COLLIDER
    NL_CONSTRAINT -->|"Resolved by"| CE_CONSTRAINT
    NL_COMPILER -->|"Lowers via"| CE_QD

    style CE_SCENE stroke-dasharray: 5 5
    style CE_RIGID stroke-dasharray: 5 5
    style CE_COLLIDER stroke-dasharray: 5 5
    style CE_CONSTRAINT stroke-dasharray: 5 5
    style CE_QD stroke-dasharray: 5 5
```
Sources:
- `genesis/engine/scene.py`
- `genesis/engine/solvers/rigid/rigid_solver.py`
- `genesis/engine/solvers/rigid/constraint/solver.py`
- `genesis/utils/array_class.py`

---

### Data Flow and State Management Mapping

```mermaid
graph LR
    subgraph "Concept_Space"
        CN_SIM["Simulator Orchestrator"]
        CN_KIND["Data Categorization"]
        CN_CHECKPOINT["Scene Checkpointing"]
    end

    subgraph "Code_Entity_Space"
        CE_SIM["Simulator(genesis/engine/simulator.py)"]
        CE_KIND["DataKind(genesis/utils/array_class.py)"]
        CE_CHK["SimulatorCheckpoint(genesis/engine/states/solvers.py)"]
    end

    CN_SIM -->|"Managed by"| CE_SIM
    CN_KIND -->|"Classified by"| CE_KIND
    CN_CHECKPOINT -->|"Serialized via"| CE_CHK

    style CE_SIM stroke-dasharray: 5 5
    style CE_KIND stroke-dasharray: 5 5
    style CE_CHK stroke-dasharray: 5 5
```
Sources:
- `genesis/engine/simulator.py`
- `genesis/utils/array_class.py`

---

## Common Abbreviations Table

| Abbreviation | Full Term | Context | Code Pointer |
| :--- | :--- | :--- | :--- |
| **FK** | Forward Kinematics | Computing Cartesian poses from joint coordinates | `genesis/engine/solvers/rigid/abd/forward_kinematics.py` |
| **FD** | Forward Dynamics | Computing accelerations from forces and velocities | `genesis/engine/solvers/rigid/abd/forward_dynamics.py` |
| **qpos** | Generalized Positions | Joint coordinate position vector | `genesis/utils/array_class.py` |
| **qvel** | Generalized Velocities | Joint coordinate velocity vector | `genesis/utils/array_class.py` |
| **qacc** | Generalized Accelerations | Joint coordinate acceleration vector | `genesis/utils/array_class.py` |
| **MJCF** | MuJoCo XML Format | XML specification format for robotic models | `pyproject.toml` |
| **URDF** | Unified Robot Description Format | Standard robot description file format | `pyproject.toml` |
| **SAP** | Semi-Analytical Primal | Multi-physics coupling and contact scheme | `genesis/engine/couplers/sap_coupler.py` |
| **GJK** | Gilbert-Johnson-Keerthi | Convex collision detection algorithm | `genesis/engine/solvers/rigid/collider/` |
| **MPR** | Minkowski Portal Refinement | Penetration depth collision algorithm | `genesis/engine/solvers/rigid/collider/` |
| **SDF** | Signed Distance Field | Spatial distance representation | `genesis/utils/sdf.py` |
| **CG** | Conjugate Gradient | Iterative constraint resolution method | `genesis/engine/solvers/rigid/constraint/` |
| **PBD** | Position-Based Dynamics | Particle-based deformable solver | `genesis/engine/solvers/pbd/` |
| **SPH** | Smoothed Particle Hydrodynamics | Fluid particle solver | `genesis/engine/solvers/sph/` |
| **FEM** | Finite Element Method | Solid deformable mechanics solver | `genesis/engine/solvers/fem/` |

Sources:
- `pyproject.toml`
- `genesis/utils/array_class.py`
- `genesis/engine/solvers/rigid/rigid_solver.py`