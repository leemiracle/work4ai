# Page: Genesis Overview

# Genesis Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [CLAUDE.md](CLAUDE.md)
- [CODING_GUIDELINES.md](CODING_GUIDELINES.md)
- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [genesis/__init__.py](genesis/__init__.py)
- [genesis/engine/scene.py](genesis/engine/scene.py)
- [genesis/engine/simulator.py](genesis/engine/simulator.py)
- [genesis/engine/solvers/base_solver.py](genesis/engine/solvers/base_solver.py)
- [genesis/engine/states/solvers.py](genesis/engine/states/solvers.py)
- [genesis/utils/misc.py](genesis/utils/misc.py)
- [genesis/version.py](genesis/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



Genesis is a universal, generative physical AI platform designed for robotics, embodied AI, and physical simulation at scale [README.md:13-17](). It combines a unified multi-physics engine, photo-realistic rendering paths, and a cross-platform compilation backend into a cohesive Pythonic simulation interface [README.md:31-40]().

This page provides a high-level introduction to Genesis's architecture, design philosophy, and subsystems. For detailed installation guides, see [Getting Started & Installation](#1.1). For foundational abstractions, see [Core Concepts & Terminology](#1.2).

## System Philosophy

Genesis is built to unify disparate physical phenomena and compute backends under a single orchestrator. Its core design principles include:
*   **Performance**: Highly optimized execution scaling from single-device laptops to datacenter-grade hardware via parallelized backends [README.md:13-17]().
*   **Generality**: Native support for rigid bodies, continuum mechanics, particles, and finite element methods within a shared spatial scene [README.md:31-36]().
*   **Differentiability**: Support for end-to-end gradient tracking and adjoint methods powered by the underlying compilation backend [README.md:39-40]().
*   **Multi-Backend Support**: Cross-platform execution targeting CPU, CUDA, AMDGPU, and Apple Metal architectures [genesis/__init__.py:90-106](), [genesis/utils/misc.py:175-204]().

Sources: [README.md:13-40](), [genesis/__init__.py:90-106](), [genesis/utils/misc.py:175-204]()

## High-Level Architecture

The framework is organized hierarchically where the user-facing `Scene` manages a `Simulator`, which in turn orchestrates specialized physics `Solver` instances [genesis/engine/scene.py:141-171](), [genesis/engine/simulator.py:42-109](). Computation is lowered and compiled at runtime via **Quadrants**, a cross-platform compilation backend [README.md:32-39]().

### Core Components Hierarchy
The following diagram bridges the user-facing Python API to the underlying engine and compiler entities.

**Diagram: System Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space (User API)"
        A["gs.Scene"] --> B["gs.init()"]
        A --> C["scene.add_entity()"]
        A --> D["scene.build()"]
    end

    subgraph "Code Entity Space (System Internals)"
        B --> E["genesis.init"]
        E --> F["quadrants (qd) Backend"]
        
        C --> G["Entity (RigidEntity, MPMEntity, etc.)"]
        D --> H["Simulator"]
        
        H --> I["RigidSolver"]
        H --> J["MPMSolver"]
        H --> K["FEMSolver"]
        H --> L["PBDSolver"]
        
        M["Visualizer"] --- A
        M --> N["Rasterizer / RayTracer"]
    end
    
    style E stroke-dasharray: 5 5
    style H stroke-width:4px
```
Sources: [genesis/engine/scene.py:141-171](), [genesis/engine/simulator.py:42-109](), [genesis/__init__.py:59-174](), [README.md:32-39]()

## Key Capabilities

### 1. Multi-Physics Solvers
Genesis integrates specialized solvers to simulate heterogeneous material interactions within the same spatial environment [README.md:36-39](), [genesis/engine/simulator.py:72-93]():
*   **Rigid Body Solver**: Manages articulated body dynamics (ABD) and collision handling for complex robotic linkages [RELEASE.md:5-6]().
*   **Continuum & Particle Solvers**: Includes MPM for granular/fluid materials [README.md:56-57](), SPH for smooth fluids [README.md:58-59](), PBD for cloth and elastic structures [README.md:58-61](), and FEM for implicit finite element analysis [README.md:56-57]().
*   **Coupling Frameworks**: Integrates multi-physics interactions via specialized couplers such as `IPCCoupler`, `SAPCoupler`, and `LegacyCoupler` [genesis/engine/simulator.py:98-109]().

### 2. The Quadrants Backend
The framework leverages `quadrants` (`qd`) to compile physics kernels at runtime during the `scene.build()` phase [README.md:32-39](). It manages float/integer precision types (`qd_float`, `qd_int`) and zero-copy tensor sharing with deep learning frameworks [genesis/__init__.py:116-174]().

### 3. Rendering & Sensors
Genesis features an extensible visualization and rendering stack supporting rasterization, ray tracing, and batch rendering [README.md:36-39](). It exposes a comprehensive sensor framework including IMUs, cameras, and raycasting probes.

Sources: [README.md:32-40](), [genesis/__init__.py:116-174](), [genesis/engine/simulator.py:72-109]()

## Data Flow & Lifecycle

The simulation follows a structured execution lifecycle: initialization, scene configuration, compilation (`build`), and stepping [genesis/__init__.py:59-174](), [genesis/engine/scene.py:141-171]().

**Diagram: Simulation Lifecycle & Code Flow**
```mermaid
sequenceDiagram
    participant U as User Script
    participant G as genesis.init
    participant S as Scene
    participant SIM as Simulator
    participant QD as Quadrants Backend

    U->>G: init(backend=gs.gpu)
    G->>QD: Initialize qd_float / qd_int
    U->>S: Create Scene(sim_options)
    U->>S: add_entity(morph, material)
    U->>S: build()
    S->>SIM: Instantiate Solvers & Couplers
    SIM->>QD: Compile Physics Kernels (JIT)
    loop Simulation Loop
        U->>S: step()
        S->>SIM: substep()
        SIM->>QD: Execute Compiled Kernels
    end
```
Sources: [genesis/__init__.py:59-174](), [genesis/engine/scene.py:141-171](), [genesis/engine/simulator.py:42-109]()

## Project Structure

| Module Path | Core Responsibilities |
| :--- | :--- |
| `genesis.engine` | Simulation orchestration, containing `Scene`, `Simulator`, entities, and solvers [genesis/engine/scene.py:141-171](), [genesis/engine/simulator.py:42-45]() |
| `genesis.options` | Pydantic-based configuration models for scenes, solvers, and visualization [genesis/options/](). |
| `genesis.utils` | Geometry processing, tensor helpers, and hardware utility functions [genesis/utils/misc.py:1-33]() |
| `genesis.vis` | Visualization frontends, interactive viewers, and camera management [genesis/engine/scene.py:58-59]() |
| `genesis.recorders` | Asynchronous file writers for video streaming, CSV, and NPZ logging [pyproject.toml:27-31]() |

Sources: [genesis/engine/scene.py:1-60](), [genesis/engine/simulator.py:42-45](), [genesis/utils/misc.py:1-33](), [pyproject.toml:27-31]()

## Next Steps

For deeper exploration of specific subsystems, refer to the child pages:
*   **[Getting Started & Installation](#1.1)**: Installation guides, backend configuration, and running initial scripts.
*   **[Core Concepts & Terminology](#1.2)**: Detailed definitions of core abstractions (`Scene`, `Simulator`, `Morph`, `Material`, `Entity`, `Solver`, `Coupler`) and the scene lifecycle.

Sources: [README.md:30-41](), [RELEASE.md:1-30]()

---

# Page: Getting Started & Installation

# Getting Started & Installation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [examples/gui/imgui_joint_control.py](examples/gui/imgui_joint_control.py)
- [genesis/__init__.py](genesis/__init__.py)
- [genesis/_main.py](genesis/_main.py)
- [genesis/engine/interactive_scene.py](genesis/engine/interactive_scene.py)
- [genesis/ext/pyrender/overlay/plugin.py](genesis/ext/pyrender/overlay/plugin.py)
- [genesis/utils/misc.py](genesis/utils/misc.py)
- [genesis/version.py](genesis/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/rendering/test_imgui_overlay.py](tests/rendering/test_imgui_overlay.py)

</details>



This page covers the technical installation procedures, dependency configurations via `pyproject.toml`, hardware backend selection (CPU, CUDA, AMDGPU, Metal), framework initialization through `gs.init()`, and command-line execution using the `gs` CLI. Genesis is designed as a unified multi-physics platform for Robotics and Embodied AI [README.md:13-16]().

---

## Installation Methods & Dependencies

Genesis requires **Python >= 3.10 and < 3.14** [pyproject.toml:10](). The package metadata and dependency specifications are managed in `pyproject.toml` [pyproject.toml:5-80]().

### 1. Standard and Development Installation
Users can install the stable release from PyPI or set up an editable installation for development with the `dev` extra [README.md:5-6](), [pyproject.toml:82-114]().

```bash
# Standard installation from PyPI
pip install genesis-world

# Development installation from source repository
git clone https://github.com/Genesis-Embodied-AI/genesis-world.git
cd genesis-world
pip install -e ".[dev]"
```

### 2. Optional Extras
To minimize the footprint of base installations, specialized features and rendering pipelines are gated behind optional dependency groups defined in `pyproject.toml`:
*   `render`: Installs `imgui-bundle` and `pybind11` for the interactive graphical user interface and batch rendering pipelines [pyproject.toml:134-140]().
*   `usd`: Installs `usd-core==25.11` and `filelock` for Universal Scene Description parsing [pyproject.toml:141-146]().
*   `docs`: Sphinx and associated extensions for documentation builds [pyproject.toml:115-133]().

### Core Dependency Mapping
| Package / Module | Version Constraint | Technical Role in Genesis |
| :--- | :--- | :--- |
| `quadrants` | `==1.3.3` | Cross-platform JIT compilation and tensor backend [pyproject.toml:13](), [README.md:38](). |
| `mujoco` | `>=3.10.0,<3.11.0` | MJCF parsing, kinematics bridge, and solver consistency validation [pyproject.toml:106](). |
| `trimesh` | `>=4.8.2` | Mesh loading, spatial queries, and color conversions [pyproject.toml:19](). |
| `coacd` | Latest | Exact convex decomposition for complex collision meshes [pyproject.toml:65](). |
| `pyglet` | `>=1.5,!=2.1.8` | Window management and OpenGL context creation for visualizers [pyproject.toml:36](). |

Sources: [pyproject.toml:1-146](), [README.md:13-39]()

---

## Hardware Backends & Device Selection

Genesis dispatches tensor operations and physics kernels to hardware accelerators via the `quadrants` framework [README.md:38](). The backend resolution logic is implemented in `genesis/utils/misc.py` (`get_device`) and `genesis/__init__.py` (`init`) [genesis/utils/misc.py:175-204](), [genesis/__init__.py:59-110]().

### Supported Backends
*   **CPU (`gs.cpu`)**: Standard x86/ARM host execution [genesis/__init__.py:92]().
*   **CUDA (`gs.cuda`) / AMDGPU (`gs.amdgpu`)**: High-throughput GPU execution for NVIDIA (via CUDA/PyTorch) and AMD (via ROCm/HIP) [genesis/utils/misc.py:176-192]().
*   **Metal (`gs.metal`)**: Unified memory hardware acceleration on Apple Silicon via Apple MPS [genesis/utils/misc.py:182-183](), [genesis/utils/misc.py:200-204]().

Title: Hardware Backend Resolution Pipeline
```mermaid
graph TD
    INIT["gs.init(backend=...)"] --> CHECK{"backend specified?"}
    CHECK -->|Yes| EVAL["Evaluate specified backend candidate"]
    CHECK -->|No/GPU| CANDIDATES["Queue candidates: [cuda, amdgpu, metal, cpu]"]
    
    CANDIDATES --> GETDEV["get_device(backend)"]
    GETDEV --> TORCHCHECK{"torch.cuda.is_available()?"}
    TORCHCHECK -->|CUDA| RETCUDA["Return gs.cuda / gs.amdgpu device"]
    TORCHCHECK -->|No, Darwin| RETMETAL["Return gs.metal (MPS)"]
    TORCHCHECK -->|No GPU| RETCPU["Fallback to gs.cpu"]
    
    RET_FINAL["Set global gs.backend and gs.device"] --> QCONFIG["Configure Quadrants dtypes & zerocopy"]
```

Sources: [genesis/__init__.py:59-146](), [genesis/utils/misc.py:175-204]()

---

## Framework Initialization & CLI

### Framework Initialization with `gs.init()`
Before constructing any simulation scenes, the global framework state must be initialized via `gs.init()` [genesis/__init__.py:59-71](). This function configures the compute backend, precision (`32` or `64` bit), global random seeds, logging levels, and memory zero-copy flags [genesis/__init__.py:59-173]().

### The Genesis Command Line Interface (CLI)
Genesis exposes a command-line utility configured in `pyproject.toml` (`gs = "genesis._main:main"`) [pyproject.toml:148-149](). The CLI entry points are defined in `genesis/_main.py` [genesis/_main.py:169-175]().

*   `gs launch [file]` [genesis/_main.py:14](): Parses URDF, MJCF, Mesh, or USD assets and opens them within the interactive viewer equipped with an ImGui overlay [genesis/_main.py:14-87]().
*   `gs play [file]` [genesis/_main.py:106](): Instantiates an interactive scene containing default or user-provided assets and steps the physics engine [genesis/_main.py:106-146]().
*   `gs replay [file]` [genesis/_main.py:148](): Loads and replays saved trajectory files across specified environments [genesis/_main.py:148-153]().

Title: CLI Execution to Code Entity Flow
```mermaid
graph LR
    subgraph "Natural Language Space"
        CLICommand["'gs launch panda.xml'"]
        CLIPlay["'gs play'"]
    end

    subgraph "Code Entity Space"
        CLICommand --> MainFunc["genesis._main:main()"]
        MainFunc --> LaunchFunc["genesis._main:launch()"]
        LaunchFunc --> InitCall["gs.init()"]
        LaunchFunc --> SceneCreate["gs.Scene()"]
        SceneCreate --> BuildCall["scene.build()"]
        BuildCall --> ViewerLoop["scene.viewer.is_alive()"]
        
        CLIPlay --> PlayFunc["genesis._main:play()"]
        PlayFunc --> InitCall
        PlayFunc --> SceneCreate
    end
```

Sources: [pyproject.toml:148-149](), [genesis/_main.py:1-175]()

---

## Running Your First Simulation

A Genesis simulation follows a strict lifecycle: **Initialization $\rightarrow$ Scene Definition $\rightarrow$ Entity Addition $\rightarrow$ Compilation (Build) $\rightarrow$ Stepping Loop**.

### Basic Simulation Workflow
The script below demonstrates a minimal setup incorporating an interactive GUI using `ImGuiOverlayPlugin` [examples/gui/imgui_joint_control.py:14-69]().

```python
import genesis as gs
from genesis.ext.pyrender.overlay import ImGuiOverlayPlugin

# 1. Initialize framework state
gs.init(backend=gs.cpu)

# 2. Create Scene with GUI-enabled viewer options
scene = gs.Scene(
    viewer_options=gs.options.ViewerOptions(
        enable_gui=True,
    ),
    show_viewer=True,
)

# 3. Add entities via Morphs
plane = scene.add_entity(gs.morphs.Plane())
panda = scene.add_entity(gs.morphs.MJCF(file="xml/franka_emika_panda/panda.xml"))
box = scene.add_entity(gs.morphs.Box(pos=(0, 0, 1.0), size=(0.2, 0.2, 0.2)))

# 4. Compile physics solvers and construct spatial structures
scene.build()

# 5. Stepping loop
while scene.viewer.is_alive():
    scene.step()
```

Title: Simulation Lifecycle and Interactive Scene Orchestration
```mermaid
graph TD
    subgraph "Initialization Space"
        Init["gs.init()"] --> Scene["gs.Scene()"]
    end

    subgraph "Scene Definition Space"
        Scene --> AddPlane["scene.add_entity(Plane)"]
        Scene --> AddMJCF["scene.add_entity(MJCF)"]
        Scene --> AddBox["scene.add_entity(Box)"]
    end

    subgraph "Compilation & Execution Space"
        AddBox --> Build["scene.build()"]
        Build --> JIT["Quadrants JIT Compiler"]
        JIT --> StepLoop["scene.step()"]
        StepLoop --> GUI["InteractiveScene._pre_step()"]
        GUI --> Render["Viewer Rasterizer / ImGui"]
    end
```

Sources: [genesis/_main.py:13-14](), [genesis/engine/interactive_scene.py:41-119](), [examples/gui/imgui_joint_control.py:14-69]()

---

# Page: Core Concepts & Terminology

# Core Concepts & Terminology

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/constants.py](genesis/constants.py)
- [genesis/datatypes.py](genesis/datatypes.py)
- [genesis/engine/scene.py](genesis/engine/scene.py)
- [genesis/engine/simulator.py](genesis/engine/simulator.py)
- [genesis/engine/solvers/base_solver.py](genesis/engine/solvers/base_solver.py)
- [genesis/engine/states/solvers.py](genesis/engine/states/solvers.py)
- [genesis/options/options.py](genesis/options/options.py)
- [genesis/repr_base.py](genesis/repr_base.py)

</details>



## Purpose & Scope
This page defines the fundamental abstractions, architectural components, and technical terminology underpinning the Genesis framework. It details the core classes (`Scene`, `Simulator`, `Solver`, `Coupler`, `Entity`, `Morph`, `Material`), the `Quadrants` compilation backend, and the strict simulation lifecycle (`build` → `step` → `reset`).

Sources: [genesis/engine/scene.py:142-171](), [genesis/engine/simulator.py:42-54]()

---

## Architectural Abstractions & Code Entities

Genesis organizes simulation environments into a strict hierarchical structure, bridging conceptual physics elements to concrete computational classes.

**Concept Mapping: Scene and Physics Orchestration**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["TheWorld"]
        B["PhysicsEngine"]
        C["PhysicsAlgorithm"]
        D["ObjectOrRobot"]
        E["InterSolverCoupling"]
    end

    subgraph "Code Entity Space"
        A1["Scene"]
        B1["Simulator"]
        C1["Solver"]
        D1["Entity"]
        E1["BaseCoupler"]
    end

    A --- A1
    B --- B1
    C --- C1
    D --- D1
    E --- E1

    A1 -->|contains| B1["genesis.engine.simulator.Simulator"]
    B1 -->|manages| C1["genesis.engine.solvers.base_solver.Solver"]
    B1 -->|manages| E1["genesis.engine.couplers"]
    C1 -->|processes| D1["genesis.engine.entities.base_entity.Entity"]
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
```
Sources: [genesis/engine/scene.py:142-171](), [genesis/engine/simulator.py:42-110]()

### Scene (`gs.Scene`)
The `Scene` class acts as the top-level orchestrator for simulation environments. It manages options (`SceneOptions`), environment layout (`EnvironmentLayout`), entities, sensors, and the visualizer (`Visualizer`).
* **Key Methods:** `add_entity()`, `build()`, `step()`, `reset()`.
* **Implementation:** [genesis/engine/scene.py:142-170]()

### Simulator (`gs.Simulator`)
The `Simulator` coordinates solver execution, substep scheduling, force fields, and multi-physics coupling (`SAPCoupler`, `LegacyCoupler`, `IPCCoupler`).
* **Implementation:** [genesis/engine/simulator.py:42-118]()

### Solver (`gs.Solver`)
Solvers implement specific physics formulations. Multiple solvers can coexist in a single simulator instance, managed through `BaseSolver` and time-based mixins.
* **RigidSolver:** Handles rigid-body articulated mechanics (`RigidOptions`). [genesis/engine/simulator.py:74]()
* **MPMSolver:** Implements Material Point Method for continuum dynamics (`MPMOptions`). [genesis/engine/simulator.py:76]()
* **FEMSolver:** Implements Finite Element Method for deformable solids (`FEMOptions`). [genesis/engine/simulator.py:79]()
* **SPHSolver:** Smoothed Particle Hydrodynamics for fluids (`SPHOptions`). [genesis/engine/simulator.py:77]()
* **PBDSolver:** Position-Based Dynamics for cloth and particles (`PBDOptions`). [genesis/engine/simulator.py:78]()
* **ToolSolver:** Manages kinematically-controlled mesh tools (`ToolOptions`). [genesis/engine/simulator.py:73]()
* **KinematicSolver:** Manages purely kinematic entities. [genesis/engine/simulator.py:75]()
* **SFSolver:** Stable fluids solver. [genesis/engine/simulator.py:80]()

Sources: [genesis/engine/simulator.py:72-93]()

### Entity (`gs.Entity`)
An `Entity` represents any simulated object in the scene, instantiated by binding a geometric `Morph`, a physical `Material`, and a visual `Surface`.
* **Implementation:** [genesis/engine/entities/base_entity.py:13-52]()

### Morph & Material
* **Morph (`gs.options.morphs.Morph`):** Defines spatial geometry, topologies, and asset sources (e.g., primitives, URDF/MJCF files, meshes). [genesis/options/options.py:12-28]()
* **Material (`gs.materials.Material`):** Defines physical attributes (density, elasticity, friction coefficients) which determine the appropriate solver category. [genesis/engine/solvers/base_solver.py:14-16]()

Sources: [genesis/options/options.py:12-28](), [genesis/engine/solvers/base_solver.py:14-16]()

---

## Quadrants Backend & Memory Management

Genesis relies on the `quadrants` JIT compilation backend (`qd`) to compile high-performance simulation kernels. 

**Concept Mapping: Execution and Memory Backend**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["HardwareDeviceTarget"]
        B["CompilationFramework"]
        C["ZeroCopyTensorShare"]
    end

    subgraph "Code Entity Space"
        A1["SimOptions"]
        B1["QuadrantsBackend"]
        C1["TorchTensor"]
    end

    A --- A1
    B --- B1
    C --- C1

    A1 -->|configures| B1["quadrants as qd"]
    B1 -->|dispatches| C1["torch.Tensor memory"]
    
    style A1 stroke-width:2px
    style B1 stroke-width:2px
    style C1 stroke-width:2px
```
Sources: [genesis/engine/solvers/base_solver.py:10](), [genesis/engine/simulator.py:60-68]()

* **Quadrants Integration:** Kernels are JIT compiled and dispatched across CPU and GPU backends using `quadrants`. [genesis/engine/solvers/base_solver.py:10]()
* **Zero-Copy Architecture:** Tensors and solver buffers support zero-copy sharing between `quadrants` internal buffers and `torch.Tensor`, minimizing memory transfer overhead during simulation steps. [genesis/engine/states/solvers.py:12-25]()

Sources: [genesis/engine/solvers/base_solver.py:10](), [genesis/engine/states/solvers.py:12-25]()

---

## Simulation Lifecycle

The simulation lifecycle moves through explicit state transitions managed by `Scene` and `Simulator`.

**Simulation State Machine**
```mermaid
stateDiagram-v2
    [*] --> Initialized : gs.init()
    Initialized --> Built : scene.build()
    Built --> Stepping : scene.step()
    Stepping --> Stepping : sim.step() / substeps
    Stepping --> Resetting : scene.reset()
    Resetting --> Built
    Built --> [*] : gs.destroy()
```
Sources: [genesis/engine/scene.py:142-170](), [genesis/engine/simulator.py:119-169]()

1. **Initialization (`gs.init`):** Sets global backend, floating-point precision, and device contexts.
2. **Building (`scene.build()`):** Locks scene configuration (`is_built`), allocates tensor buffers across all active solvers, resolves kinematic trees, and compiles JIT kernels via `quadrants`. [genesis/engine/simulator.py:158-169]()
3. **Stepping (`scene.step()`):** Advances the simulation by time step `dt`, executing sub-stepping loops, solver-specific integration, and inter-solver coupling forces. [genesis/engine/simulator.py:63-65]()
4. **Resetting (`scene.reset()`):** Restores initial configurations or checkpoint states (`SimulatorCheckpoint`) across parallel environments (`n_envs`). [genesis/engine/states/solvers.py:12-37]()

Sources: [genesis/engine/simulator.py:119-169](), [genesis/engine/states/solvers.py:12-37]()

---

## Technical Terminology Reference

| Term | Definition | Code Reference |
| :--- | :--- | :--- |
| **Quadrants (`qd`)** | JIT compilation framework used for kernel generation and hardware execution dispatch. | [genesis/engine/solvers/base_solver.py:10]() |
| **RBC** | REPR Base Class providing structured string representations and property introspection. | [genesis/repr_base.py:8-14]() |
| **n_envs** | Number of parallel vectorized environments for batched simulation and RL training. | [genesis/engine/scene.py:87-94]() |
| **StateChange** | Enum classifying solver state updates (`GEOMETRY`, `DYNAMICS`, `MODEL`) for event broadcasting. | [genesis/engine/solvers/base_solver.py:34-46]() |
| **MutatedLinks** | Enum defining kinematic reach limits (`ALL`, `ARTICULATED`) for state mutation notifications. | [genesis/engine/solvers/base_solver.py:48-59]() |
| **SolverCheckpoint** | Container storing solver arrays and configurations for serialization and trajectory loading. | [genesis/engine/states/solvers.py:11-25]() |

Sources: [genesis/engine/solvers/base_solver.py:10-59](), [genesis/repr_base.py:8-14](), [genesis/engine/scene.py:87-94](), [genesis/engine/states/solvers.py:11-25]()

---

# Page: Scene & Simulation Architecture

# Scene & Simulation Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/scene.py](genesis/engine/scene.py)
- [genesis/engine/simulator.py](genesis/engine/simulator.py)
- [genesis/engine/solvers/base_solver.py](genesis/engine/solvers/base_solver.py)
- [genesis/engine/states/solvers.py](genesis/engine/states/solvers.py)

</details>



This page provides a high-level overview of the Genesis simulation hierarchy. The architecture is designed around a centralized `Scene` object that orchestrates a `Simulator`, which in turn manages multiple specialized physics solvers and their interactions.

## Hierarchy Overview

The Genesis architecture follows a strictly nested structure where the `gs.Scene` serves as the entry point for all simulation, visualization, and sensor management.

### System Component Diagram
The following diagram illustrates the relationship between the high-level API and the underlying code entities.

```mermaid
graph TD
    subgraph "Natural Language Space"
        SceneObj["Scene"]
        SimOrch["Simulator Orchestrator"]
        PhysSolv["Physics Solvers"]
        Coup["Multi-Physics Coupler"]
        SensMan["Sensor Manager"]
    end

    subgraph "Code Entity Space"
        Scene["gs.Scene"]
        Simulator["gs.engine.simulator.Simulator"]
        Coupler["gs.engine.couplers.BaseCoupler"]
        Sensors["gs.engine.sensors.SensorManager"]
        
        subgraph "Solvers (gs.engine.solvers)"
            Rigid["RigidSolver"]
            Kinematic["KinematicSolver"]
            MPM["MPMSolver"]
            PBD["PBDSolver"]
            FEM["FEMSolver"]
            SPH["SPHSolver"]
            Tool["ToolSolver"]
            SF["SFSolver"]
        end
    end

    SceneObj --> Scene
    SimOrch --> Simulator
    PhysSolv --> Rigid & Kinematic & MPM & PBD & FEM & SPH & Tool & SF
    Coup --> Coupler
    SensMan --> Sensors

    Scene -- "owns" --> Simulator [genesis/engine/scene.py:171-180]()
    Simulator -- "manages" --> Rigid & Kinematic & MPM & PBD & FEM & SPH & Tool & SF [genesis/engine/simulator.py:73-93]()
    Simulator -- "uses" --> Coupler [genesis/engine/simulator.py:98-108]()
    Simulator -- "coordinates" --> Sensors [genesis/engine/simulator.py:117]()
```
**Sources:** [genesis/engine/scene.py:171-180](), [genesis/engine/simulator.py:73-93](), [genesis/engine/simulator.py:98-108](), [genesis/engine/simulator.py:117]()

---

## 1. Scene Management (`gs.Scene`)
The `gs.Scene` is the primary interface for users [genesis/engine/scene.py:142-145](). It is responsible for:
- **Initialization**: Validating and storing simulation options such as `SimOptions`, `RigidOptions`, and `MPMOptions` [genesis/engine/scene.py:147-171]().
- **Entity Management**: Adding entities via `add_entity()`, which dispatches to the appropriate solver based on the material type [genesis/engine/simulator.py:119-152]().
- **Lifecycle Control**: Executing the `build()` phase for memory allocation and JIT compilation, `step()` for physics advancement, and `reset()` for state restoration.
- **Parallelization**: Managing multiple environments (`n_envs`) through the `Quadrants` backend.

For details, see [Scene Management (gs.Scene)](#2.1).

**Sources:** [genesis/engine/scene.py:142-171](), [genesis/engine/simulator.py:119-152]()

---

## 2. Simulator & Solver Orchestration
The `Simulator` acts as the engine's heart, coordinating the execution of active solvers [genesis/engine/simulator.py:42-54](). Key responsibilities include:
- **Substepping**: Managing the relationship between the global time step (`dt`) and solver-specific `substeps` [genesis/engine/simulator.py:63-66]().
- **Coupling Pipeline**: Orchestrating the interaction between different physical regimes through specialized couplers like `IPCCoupler`, `LegacyCoupler`, or `SAPCoupler` [genesis/engine/simulator.py:98-108]().
- **State Serialization**: Managing checkpoints and state dumping across all solvers using the `BaseSolver` interface [genesis/engine/states/solvers.py:11-37]().
- **Differentiable Simulation**: Handling gradient flow if `requires_grad` is enabled in `SimOptions` [genesis/engine/simulator.py:67]().

For details, see [Simulator & Solver Orchestration](#2.2).

### Execution Pipeline Diagram
This diagram maps the simulation loop logic to the internal code execution flow.

```mermaid
sequenceDiagram
    participant S as gs.Scene
    participant SIM as Simulator
    participant C as Coupler
    participant SOL as Solvers (Rigid/MPM/etc.)

    S->>SIM: step()
    loop substeps
        SIM->>SOL: pre_coupling_substep()
        SIM->>C: couple()
        SIM->>SOL: post_coupling_substep()
    end
    SIM->>S: update_visualizer()
```
**Sources:** [genesis/engine/simulator.py:63-66](), [genesis/engine/simulator.py:98-108](), [genesis/engine/states/solvers.py:11-37]()

---

## 3. Morphs & Geometry Pipeline
Geometry in Genesis is defined via `Morph` objects [genesis/engine/scene.py:45](). Before simulation begins, the geometry pipeline processes these morphs into solver-ready data:
- **Loading**: Parsing meshes, URDFs, or MJCFs [genesis/engine/simulator.py:119-152]().
- **Processing**: Performing convex decomposition for rigid bodies or tetrahedralization for FEM using trimesh and geometry utility extensions [genesis/engine/scene.py:19-23]().
- **Coordinate Mapping**: Ensuring consistency between different asset conventions (e.g., Y-up vs Z-up).

For details, see [Morphs & Geometry Pipeline](#2.3).

**Sources:** [genesis/engine/scene.py:19-23](), [genesis/engine/scene.py:45](), [genesis/engine/simulator.py:119-152]()

---

## 4. Materials & Surfaces
Materials define the physical behavior of entities and determine which solver will handle them [genesis/engine/simulator.py:132-148]().
- **Rigid/Kinematic**: Handled by the `RigidSolver` or `KinematicSolver` [genesis/engine/simulator.py:74-75]().
- **Deformable/Particle**: Handled by `MPMSolver`, `PBDSolver`, `SPHSolver`, or `FEMSolver` [genesis/engine/simulator.py:76-79]().
- **Visuals**: `Surface` and `Texture` options define how the geometry appears in the `Visualizer` or rendering pipelines [genesis/engine/scene.py:48]().

For details, see [Materials & Surfaces](#2.4).

**Sources:** [genesis/engine/scene.py:48](), [genesis/engine/simulator.py:74-79](), [genesis/engine/simulator.py:132-148]()

---

## Core Simulation Lifecycle

| Phase | Code Entity | Description |
| :--- | :--- | :--- |
| **Initialization** | `gs.init()` | Sets the global backend (CUDA/CPU/Metal) and precision. |
| **Construction** | `gs.Scene()` | Configures options and initializes the `Simulator` [genesis/engine/scene.py:142-171](). |
| **Addition** | `scene.add_entity()` | Creates `Entity` objects and registers them with specific solvers [genesis/engine/simulator.py:119-152](). |
| **Compilation** | `scene.build()` | Triggers `Quadrants` JIT compilation and memory allocation [genesis/engine/simulator.py:158-162](). |
| **Execution** | `scene.step()` | Advances the physics state by `dt`. |
| **Reset** | `scene.reset()` | Restores solvers to their initial state using cached checkpoints. |

**Sources:** [genesis/engine/scene.py:142-171](), [genesis/engine/simulator.py:119-162]()

---

# Page: Scene Management (gs.Scene)

# Scene Management (gs.Scene)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/rigid_entity/rigid_joint.py](genesis/engine/entities/rigid_entity/rigid_joint.py)
- [genesis/engine/scene.py](genesis/engine/scene.py)
- [genesis/engine/simulator.py](genesis/engine/simulator.py)
- [genesis/engine/solvers/base_solver.py](genesis/engine/solvers/base_solver.py)
- [genesis/engine/states/solvers.py](genesis/engine/states/solvers.py)
- [genesis/options/solvers.py](genesis/options/solvers.py)
- [genesis/utils/serialization.py](genesis/utils/serialization.py)

</details>



The `gs.Scene` class functions as the central orchestrator within Genesis. It encapsulates all components of a simulation environment, including the `Simulator` (which manages multiple physics solvers), all simulation entities, the sensor framework, and the visualization system (`Visualizer`) [genesis/engine/scene.py:143-171](). It serves as the primary Python API endpoint for defining, building, executing, and serializing a multi-physics simulation world.

Sources: [genesis/engine/scene.py:143-171]()

---

## Construction Options & Configuration

A `gs.Scene` instance is constructed by passing global configuration options and domain-specific solver options [genesis/engine/scene.py:147-171](). These options determine memory layouts, precision, substep counts, and solver behaviors before compilation.

### Key Options Classes

| Option Class | Target Subsystem / Parameter Role | File Citation |
| :--- | :--- | :--- |
| `SimOptions` | Overarching simulator settings: time step (`dt`), substeps, gravity, floor height, differentiable mode (`requires_grad`) | [genesis/options/solvers.py:18-60]() |
| `RigidOptions` | Articulated body dynamics solver parameters | [genesis/engine/scene.py:153-154]() |
| `MPMOptions` | Material Point Method solver configuration (grid bounds, particle size) | [genesis/engine/scene.py:155-156]() |
| `SPHOptions` | Smoothed Particle Hydrodynamics solver options | [genesis/engine/scene.py:157-158]() |
| `FEMOptions` | Finite Element Method solver options | [genesis/engine/scene.py:159-160]() |
| `SFOptions` | Stable Fluid solver options | [genesis/engine/scene.py:161-162]() |
| `PBDOptions` | Position-Based Dynamics solver options | [genesis/engine/scene.py:163-164]() |
| `ToolOptions` | Kinematically-controlled mesh tools solver options | [genesis/engine/scene.py:151-152]() |
| `BaseCouplerOptions` | Inter-solver coupling configurations (`LegacyCouplerOptions`, `SAPCouplerOptions`, `IPCCouplerOptions`) | [genesis/options/solvers.py:81-160]() |
| `VisOptions` / `ViewerOptions` | Visualization system and interactive GUI viewer properties | [genesis/engine/scene.py:167-170]() |

Sources: [genesis/engine/scene.py:147-171](), [genesis/options/solvers.py:18-160]()

---

## Entity Management (`add_entity`)

Entities are introduced to the scene via `scene.add_entity()`, which delegates entity creation and solver routing to the underlying `Simulator._add_entity()` method [genesis/engine/simulator.py:119-152](). 

The selection mechanism iterates through available physics solvers (`_solvers`), checking whether the entity's `Material` matches a solver's declared `material_cls` [genesis/engine/simulator.py:136-145](). The solver with the most derived material class claims and initializes the entity [genesis/engine/simulator.py:141-147]().

Title: "Entity Addition and Solver Routing Architecture"
```mermaid
graph TD
    subgraph "Natural Language Space (User API)"
        USER_ADD["scene.add_entity(morph, material, surface)"]
    end

    subgraph "Code Entity Space (Internal Engine)"
        SCENE_CALL["Scene.add_entity()"]
        SIM_ADD["Simulator._add_entity(morph, material, ...)"]
        SOLVER_LOOP["for candidate in self._solvers"]
        MATCH_CHECK["isinstance(material, candidate.material_cls)"]
        SOLVER_ALLOC["solver.add_entity(...)"]
        ENTITY_REG["self._entities.append(entity)"]
    end

    USER_ADD --> SCENE_CALL
    SCENE_CALL --> SIM_ADD
    SIM_ADD --> SOLVER_LOOP
    SOLVER_LOOP --> MATCH_CHECK
    MATCH_CHECK -->|Match Found| SOLVER_ALLOC
    SOLVER_ALLOC --> ENTITY_REG
```
Sources: [genesis/engine/scene.py:328-333](), [genesis/engine/simulator.py:119-152]()

---

## The Build Phase & Warm-Up Compilation

The `scene.build()` method transitions the scene from a mutable configuration state to an immutable, compiled simulation runtime.

### Build Workflow and Memory Allocation
1. **Environment Layout Resolution**: Configures `EnvironmentLayout` parameters, calculating total batch sizes (`_B`), environment grid spacing, and parallelization levels (`_para_level`) [genesis/engine/simulator.py:158-162]().
2. **Solver Initialization**: Each active solver allocates GPU/CPU tensors (`gs.Tensor`, `torch.Tensor`, or `quadrants` buffers) for its state variables based on the total counts of links, dofs, and particles across all environments.
3. **Warm-Up Compilation**: Genesis leverages JIT compilation via the `quadrants` backend. During `build()`, execution kernels are specialized and compiled for the target hardware backend (`CUDA`, `Metal`, or `CPU`), eliminating runtime compilation overhead during subsequent simulation steps.

Title: "Scene Build and JIT Compilation Pipeline"
```mermaid
graph TD
    subgraph "Natural Language Space"
        BUILD_CALL["scene.build(n_envs=64)"]
    end

    subgraph "Code Entity Space (Build Pipeline)"
        LAYOUT_RES["EnvironmentLayout Sizing"]
        SOLVER_BUILD["Simulator.build() -> Active Solvers"]
        TENSOR_ALLOC["GPU Memory Allocation (gs.Tensor / _B)"]
        QD_COMPILE["Quadrants JIT Kernel Compilation"]
    end

    BUILD_CALL --> LAYOUT_RES
    LAYOUT_RES --> SOLVER_BUILD
    SOLVER_BUILD --> TENSOR_ALLOC
    TENSOR_ALLOC --> QD_COMPILE
```
Sources: [genesis/engine/scene.py:534-545](), [genesis/engine/simulator.py:158-175]()

---

## Execution: `step()` and `reset()`

Once built, the scene manages execution loops via two primary methods:
* **`step()`**: Advances the simulation state by one time step (`dt`). This invokes the `Simulator` orchestration pipeline, executing pre-coupling, solver substeps, interaction coupling, and post-coupling updates [genesis/engine/scene.py:840-850]().
* **`reset(envs_idx)`**: Reverts the state of specified environments (`envs_idx`) to their initial configurations established during `build()`, resetting generalized coordinates, velocities, and actuator targets [genesis/engine/scene.py:804-815]().

Sources: [genesis/engine/scene.py:804-815](), [genesis/engine/scene.py:840-850]()

---

## Parallelization (`n_envs`)

Genesis achieves massive parallelism by vectorizing simulation environments into a batched tensor dimension (`_B`). 

When `n_envs > 1`, `EnvironmentLayout` determines spatial offsets using `env_spacing` and `n_envs_per_row` [genesis/engine/scene.py:87-95](). All solvers operate on batched tensors where the leading dimension corresponds to the environment index, allowing the underlying hardware to execute parallel physics updates without Python-level loops.

Sources: [genesis/engine/scene.py:87-95](), [genesis/engine/simulator.py:158-162]()

---

## State Management (`SimState`)

Dynamic states across all solvers can be queried via `scene.get_state()`, returning a unified `SimState` instance [genesis/engine/scene.py:868-870](). 

The `SimState` aggregates solver-specific state structures [genesis/engine/states/solvers.py:39-56]():
* `RigidSolverState`: Generalized coordinates (`qpos`), velocities (`dofs_vel`), accelerations (`dofs_acc`), link positions (`links_pos`), and orientations (`links_quat`) [genesis/engine/states/solvers.py:101-127]().
* `MPMSolverState`: Particle positions (`pos`), velocities (`vel`), deformation gradients (`F`), and volume ratios (`Jp`) [genesis/engine/states/solvers.py:149-197]().
* `KinematicSolverState`: Kinematic entity configurations [genesis/engine/states/solvers.py:73-95]().

Sources: [genesis/engine/scene.py:868-870](), [genesis/engine/states/solvers.py:39-197]()

---

# Page: Simulator & Solver Orchestration

# Simulator & Solver Orchestration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/tool_entity/tool_entity.py](genesis/engine/entities/tool_entity/tool_entity.py)
- [genesis/engine/scene.py](genesis/engine/scene.py)
- [genesis/engine/simulator.py](genesis/engine/simulator.py)
- [genesis/engine/solvers/base_solver.py](genesis/engine/solvers/base_solver.py)
- [genesis/engine/states/entities.py](genesis/engine/states/entities.py)
- [genesis/engine/states/solvers.py](genesis/engine/states/solvers.py)

</details>



The `Simulator` class serves as the central orchestration hub for all physics computations within a Genesis scene (`gs.Scene`) [genesis/engine/simulator.py:42-44](). It manages the lifecycle of multiple heterogeneous solvers (Rigid, MPM, SPH, FEM, PBD, Tool, SF, Kinematic), coordinates their interaction via specialized couplers (`SAPCoupler`, `IPCCoupler`, `LegacyCoupler`), and handles state serialization and gradient propagation across simulation steps [genesis/engine/simulator.py:73-108]().

## Simulator Architecture & Solver Management

The `Simulator` is initialized via `Scene.build()` and maintains active references to all available solver engines. It partitions the global time step (`dt`) into smaller simulation substeps (`substeps`) [genesis/engine/simulator.py:63-65]().

### Key Components
- **Solvers (`self._solvers`)**: A list containing `ToolSolver`, `RigidSolver`, `KinematicSolver`, `MPMSolver`, `SPHSolver`, `PBDSolver`, `FEMSolver`, and `SFSolver` [genesis/engine/simulator.py:82-93]().
- **Active Solvers (`self._active_solvers`)**: Dynamically filtered collection of solvers that have entities assigned to them [genesis/engine/simulator.py:95]()
- **Coupler (`self._coupler`)**: Manages inter-solver interactions using `SAPCoupler`, `LegacyCoupler`, or `IPCCoupler` [genesis/engine/simulator.py:98-108]().
- **Sensor Manager (`self._sensor_manager`)**: Coordinates physical and camera-based sensors [genesis/engine/simulator.py:117]().

```mermaid
graph TD
    SIM["Simulator (genesis/engine/simulator.py:Simulator)"] --> TS["ToolSolver (genesis/engine/simulator.py:ToolSolver)"]
    SIM --> RS["RigidSolver (genesis/engine/simulator.py:RigidSolver)"]
    SIM --> KS["KinematicSolver (genesis/engine/simulator.py:KinematicSolver)"]
    SIM --> MS["MPMSolver (genesis/engine/simulator.py:MPMSolver)"]
    SIM --> SS["SPHSolver (genesis/engine/simulator.py:SPHSolver)"]
    SIM --> PS["PBDSolver (genesis/engine/simulator.py:PBDSolver)"]
    SIM --> FS["FEMSolver (genesis/engine/simulator.py:FEMSolver)"]
    SIM --> SFS["SFSolver (genesis/engine/simulator.py:SFSolver)"]
    SIM --> CPL["Coupler (SAPCoupler / IPCCoupler / LegacyCoupler)"]
```
**Sources:** [genesis/engine/simulator.py:42-109]()

## The Substep Pipeline: Pre-Coupling, Coupling, Post-Coupling

Genesis executes a strict substep sequencing model to maintain numerical stability across multi-physics simulations. Each global step is broken into `substeps`, where each substep cycles through three distinct phases:

1. **Pre-Coupling Phase (`substep_pre_coupling`)**: Solvers perform independent local integration, advection, or kinematic updates. For instance, `ToolEntity` calls `advect(f)` [genesis/engine/entities/tool_entity/tool_entity.py:175-176](), while rigid and particle solvers update unconstrained velocities and positions.
2. **Coupling Phase (`couple`)**: The designated `Coupler` (`SAPCoupler`, `IPCCoupler`, or `LegacyCoupler`) resolves multi-physics contact, constraints, and momentum exchanges across boundaries.
3. **Post-Coupling Phase (`substep_post_coupling`)**: Solvers finalize position and velocity updates based on resolved contact forces, update internal spatial structures (such as bounding volume hierarchies or grid-particle mappings), and cache telemetry.

```mermaid
graph TD
    subgraph "SubstepExecution"
        STEP["Simulator.step()"] --> PRE["substep_pre_coupling()"]
        PRE --> CPL["Coupler.couple()"]
        CPL --> POST["substep_post_coupling()"]
    end

    subgraph "CodeEntities"
        PRE --> TE["ToolEntity.substep_pre_coupling() (genesis/engine/entities/tool_entity/tool_entity.py:175)"]
        CPL --> SAP["SAPCoupler.couple() (genesis/engine/couplers/sap_coupler.py)"]
        POST --> TE2["ToolEntity.substep_post_coupling() (genesis/engine/entities/tool_entity/tool_entity.py:181)"]
    end
```
**Sources:** [genesis/engine/simulator.py:63-65](), [genesis/engine/entities/tool_entity/tool_entity.py:175-185]()

## State Mutation, Notification, and the `@mutates` Decorator

The `BaseSolver` architecture uses the `@mutates` decorator to track scene-state modifications for caching, subscriber notifications, and gradient tracking [genesis/engine/solvers/base_solver.py:77-93]().

### State Changes & Filtered Links
- **`StateChange` Enum**: Categorizes mutations into `GEOMETRY` (kinematic/pose/vertices), `DYNAMICS` (velocities/momenta), and `MODEL` (mass, inertia, friction, gravity) [genesis/engine/solvers/base_solver.py:34-45]().
- **`MutatedLinks` Enum**: Controls granular propagation of state updates to link-filtered subscribers via `MutatedLinks.ALL`, `MutatedLinks.ARTICULATED`, or explicit index selections [genesis/engine/solvers/base_solver.py:48-59]().
- **Deferred Notification**: Nested tagged setter calls aggregate changes and trigger a single broadcast notification when the outermost method returns, avoiding redundant event loops [genesis/engine/solvers/base_solver.py:114-145]().

**Sources:** [genesis/engine/solvers/base_solver.py:34-145]()

## Gradient Checkpointing & Serialization

To support differentiable simulation and reverse-mode automatic differentiation (`requires_grad=True`), the simulator manages solver checkpoints and serialized state representations.

### Checkpoint Structures
- **`SimulatorCheckpoint`**: Holds global step counters and a dictionary of active `SolverCheckpoint` instances mapped by class name [genesis/engine/states/solvers.py:27-37]().
- **`SolverCheckpoint`**: Stores solver-specific array buffers (`arrays`), configuration metadata (`configs`), and associated data kinds (`kinds`) for restoring simulation states [genesis/engine/states/solvers.py:11-25]().

### Queried State Classes
Solver states expose tensor attributes mapped to PyTorch backend tensors with appropriate gradient tracking:

| State Class | Key Tracked Fields | Source File |
| :--- | :--- | :--- |
| `RigidSolverState` | `qpos`, `dofs_vel`, `dofs_acc`, `links_pos`, `links_quat`, `friction_ratio` | [genesis/engine/states/solvers.py:101-127]() |
| `KinematicSolverState` | `qpos`, `dofs_vel`, `links_pos`, `links_quat` | [genesis/engine/states/solvers.py:73-95]() |
| `MPMSolverState` | `pos`, `vel`, `C`, `F`, `Jp`, `active` | [genesis/engine/states/solvers.py:149-197]() |
| `SPHSolverState` | `pos`, `vel`, `active` | [genesis/engine/states/solvers.py:199-227]() |

**Sources:** [genesis/engine/states/solvers.py:11-227]()

## The BaseSolver Interface

Every solver inherits from the core framework providing uniform interfaces for state serialization, spatial queries, and step orchestration.

```mermaid
classDiagram
    class RBC {
        +repr_base()
    }
    class Simulator {
        +Scene scene
        +list solvers
        +Coupler coupler
        +build()
    }
    class Solver {
        +Simulator sim
        +Scene scene
        +build()
        +get_state()
        +save_ckpt()
        +load_ckpt()
    }
    class RigidSolver {
        +add_entity()
    }
    class MPMSolver {
        +add_entity()
    }

    RBC <|-- Simulator
    RBC <|-- Solver
    Simulator "1" *-- "many" Solver : manages
    Solver <|-- RigidSolver
    Solver <|-- MPMSolver
```
**Sources:** [genesis/engine/simulator.py:42-109](), [genesis/engine/solvers/base_solver.py:17-17]()

---

# Page: Morphs & Geometry Pipeline

# Morphs & Geometry Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rigid/convex_decomposition.py](examples/rigid/convex_decomposition.py)
- [genesis/engine/entities/rigid_entity/rigid_entity.py](genesis/engine/entities/rigid_entity/rigid_entity.py)
- [genesis/engine/entities/rigid_entity/rigid_geom.py](genesis/engine/entities/rigid_entity/rigid_geom.py)
- [genesis/engine/entities/rigid_entity/rigid_link.py](genesis/engine/entities/rigid_entity/rigid_link.py)
- [genesis/engine/mesh.py](genesis/engine/mesh.py)
- [genesis/options/morphs.py](genesis/options/morphs.py)
- [genesis/utils/mesh.py](genesis/utils/mesh.py)
- [genesis/utils/sdf.py](genesis/utils/sdf.py)
- [genesis/utils/watertighten.py](genesis/utils/watertighten.py)

</details>



## Purpose and Scope

The Morphs & Geometry Pipeline in Genesis defines, loads, and processes geometric data before handing it over to physics solvers. A `Morph` is a hybrid abstraction encapsulating both geometry (primitives, meshes, volumetric formats) and initial pose information [genesis/options/morphs.py:70-74](). This page details all supported morph types, the mesh loading and caching pipeline, convex decomposition (`coacd`), tetrahedralization (`TetGen`), decimation, and coordinate conventions.

Sources: [genesis/options/morphs.py:70-74]()

---

## Morph Types

All morphologies inherit from the base `gs.options.Morph` class [genesis/options/morphs.py:70-70](), which manages position, quaternion/euler orientation, offset transforms, and visualization/collision flags [genesis/options/morphs.py:117-126]().

### Shape Primitives
Analytical primitives serve as lightweight collision proxies or environment assets:
*   **Box**: Defined by box dimensions.
*   **Sphere**: Defined by radius.
*   **Cylinder**: Defined by radius and height.
*   **Plane**: Infinite boundary plane.

### File-Based & Specialized Morphs
*   **Mesh**: Loads external geometry files (`.obj`, `.stl`, `.dae`, `.glb`, `.gltf`) [genesis/options/morphs.py:46-47]() via `Mesh` [genesis/engine/mesh.py:88-127]().
*   **URDF & MJCF**: Loads articulated multibody systems, parsed into hierarchical links, joints, and geometries [genesis/options/morphs.py:39-41]().
*   **Drone**: Specialized configuration for multi-rotor simulation [genesis/options/morphs.py:463-465]().

**Natural Language to Code Entity Mapping: Morph Classes**
```mermaid
graph TD
    BaseMorph["gs.options.Morph"] --> BoxMorph["Box Morph"]
    BaseMorph --> SphereMorph["Sphere Morph"]
    BaseMorph --> CylinderMorph["Cylinder Morph"]
    BaseMorph --> PlaneMorph["Plane Morph"]
    BaseMorph --> FileMorph["gs.morphs.Mesh"]
    BaseMorph --> ArticulatedMorph["gs.morphs.URDF / gs.morphs.MJCF"]
    FileMorph --> MeshClass["genesis.engine.mesh.Mesh"]
    ArticulatedMorph --> KinematicEntity["genesis.engine.entities.rigid_entity.KinematicEntity"]
```
Sources: [genesis/options/morphs.py:39-47](), [genesis/options/morphs.py:70-126](), [genesis/engine/mesh.py:88-127](), [genesis/engine/entities/rigid_entity/rigid_entity.py:70-80]()

---

## Mesh Loading & Processing Pipeline

The `genesis.engine.mesh.Mesh` class wraps `trimesh.Trimesh` to handle mesh preprocessing, transformations, and caching [genesis/engine/mesh.py:88-113]().

### Coordinate Conventions (Z-up vs Y-up)
Genesis uses a **Z-up** coordinate framework internally. Many assets (e.g., GLTF/GLB) are authored in **Y-up**:
*   The `Mesh` constructor checks `is_mesh_zup` [genesis/engine/mesh.py:126-126]().
*   If `False`, it applies `mu.Y_UP_TRANSFORM` to rotate vertex coordinates into the Z-up convention [genesis/engine/mesh.py:146-149](), using the transformation matrix defined in [genesis/utils/mesh.py:49-51]().

### Decimation, Watertightening, and Caching
*   **Decimation**: Uses `fast_simplification` via `Mesh.decimate()` [genesis/engine/mesh.py:170-171]() targeting a specified face count and aggressiveness level [genesis/engine/mesh.py:103-110]().
*   **Watertightening**: Replaces open surface soups with closed manifold wraps via `Mesh.watertighten()` [genesis/engine/mesh.py:184-189](), utilizing dual contouring and QEM decimation [genesis/utils/watertighten.py:1-5]().
*   **Caching**: Derived mesh data is cached using `OwnedCache` and `SizeCappedCache` keyed on hashes of the underlying trimesh [genesis/engine/mesh.py:54-68]().

**Mesh Loading and Transformation Data Flow**
```mermaid
graph TD
    InputPath["Asset File Path"] --> TrimeshLoad["trimesh.load()"]
    TrimeshLoad --> MeshInit["genesis.engine.mesh.Mesh.__init__"]
    MeshInit --> CheckZup{"is_mesh_zup == False?"}
    CheckZup -- "Yes" --> ApplyTransform["Apply mu.Y_UP_TRANSFORM"]
    CheckZup -- "No" --> ScaleVerts["Apply Scale Vector"]
    ApplyTransform --> ScaleVerts
    ScaleVerts --> CheckDecimate{"decimate == True?"}
    CheckDecimate -- "Yes" --> DecimateMesh["fast_simplification.simplify()"]
    CheckDecimate -- "No" --> CheckConvex{"convexify == True?"}
    DecimateMesh --> CheckConvex
    CheckConvex -- "Yes" --> ConvexMesh["mu.convex_hull()"]
    CheckConvex -- "No" --> FinalMesh["Initialized genesis.engine.mesh.Mesh"]
    ConvexMesh --> FinalMesh
```
Sources: [genesis/engine/mesh.py:88-189](), [genesis/utils/mesh.py:46-51](), [genesis/utils/watertighten.py:1-5]()

---

## Convex Decomposition (CoACD)

For non-convex rigid geometries, Genesis performs approximate convex decomposition to generate valid collision hulls.
*   **Implementation**: Utilizes the `coacd` library [genesis/utils/mesh.py:12]() wrapped by `CoacdOptions` [genesis/options/misc.py:46-46]().
*   **Wall Thickness**: Computes characteristic wall thickness via `mu.get_wall_thickness()` [genesis/utils/mesh.py:105-124]() to configure signed distance field (SDF) bounds and prevent tunneling [genesis/engine/entities/rigid_entity/rigid_geom.py:148-154]().
*   **Disk Caching**: Results are stored in the convex decomposition cache directory (`get_cvx_cache_dir`) [genesis/utils/mesh.py:27]().

Sources: [genesis/utils/mesh.py:12-27](), [genesis/utils/mesh.py:105-124](), [genesis/options/misc.py:46-46](), [genesis/engine/entities/rigid_entity/rigid_geom.py:148-154]()

---

## Tetrahedralization (TetGen)

Volumetric solvers (such as FEM and MPM) require volumetric tetrahedral meshes.
*   **TetGen Integration**: Surface meshes are tetrahedralized using the `tetgen` python wrapper [genesis/utils/mesh.py:16]().
*   **Configuration**: Users configure meshing parameters via `TetGenMixin` [genesis/options/morphs.py:50-68](), exposing parameters like `order`, `mindihedral`, `minratio`, and `maxvolume`.
*   **Caching**: Volumetric meshes are cached on disk in the tet cache directory (`get_tet_cache_dir`) [genesis/utils/mesh.py:34]().

Sources: [genesis/utils/mesh.py:16-34](), [genesis/options/morphs.py:50-68]()

---

## Asset Parsing & Articulated Entity Geometry

Articulated entities loaded from URDF or MJCF files are parsed into link-joint-geom graphs [genesis/engine/entities/rigid_entity/rigid_entity.py:70-110]().
*   **Link Hierarchy**: `KinematicEntity` and `KinematicLink` maintain tree topologies where parent indices point to ancestor links [genesis/engine/entities/rigid_entity/rigid_link.py:23-49]().
*   **Geometry Attachment**: Each link contains visual geometries (`RigidVisGeom`) and collision geometries (`RigidGeom`) [genesis/engine/entities/rigid_entity/rigid_link.py:26-98](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-45]().
*   **SDF Construction**: `SDF` generates regular grid samples for rigid geoms, packing grid nodes and coarse representations for GPU collision queries [genesis/utils/sdf.py:15-71]().

Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:70-110](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-98](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-45](), [genesis/utils/sdf.py:15-71]()

---

# Page: Materials & Surfaces

# Materials & Surfaces

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/materials/FEM/base.py](genesis/engine/materials/FEM/base.py)
- [genesis/engine/materials/FEM/elastic.py](genesis/engine/materials/FEM/elastic.py)
- [genesis/engine/materials/FEM/muscle.py](genesis/engine/materials/FEM/muscle.py)
- [genesis/engine/materials/MPM/base.py](genesis/engine/materials/MPM/base.py)
- [genesis/engine/materials/MPM/elastic.py](genesis/engine/materials/MPM/elastic.py)
- [genesis/engine/materials/MPM/elasto_plastic.py](genesis/engine/materials/MPM/elasto_plastic.py)
- [genesis/engine/materials/MPM/liquid.py](genesis/engine/materials/MPM/liquid.py)
- [genesis/engine/materials/MPM/muscle.py](genesis/engine/materials/MPM/muscle.py)
- [genesis/engine/materials/MPM/sand.py](genesis/engine/materials/MPM/sand.py)
- [genesis/engine/materials/MPM/snow.py](genesis/engine/materials/MPM/snow.py)
- [genesis/engine/materials/PBD/cloth.py](genesis/engine/materials/PBD/cloth.py)
- [genesis/engine/materials/PBD/elastic.py](genesis/engine/materials/PBD/elastic.py)
- [genesis/engine/materials/PBD/liquid.py](genesis/engine/materials/PBD/liquid.py)
- [genesis/engine/materials/PBD/particle.py](genesis/engine/materials/PBD/particle.py)
- [genesis/engine/materials/SPH/base.py](genesis/engine/materials/SPH/base.py)
- [genesis/engine/materials/SPH/liquid.py](genesis/engine/materials/SPH/liquid.py)
- [genesis/engine/materials/base.py](genesis/engine/materials/base.py)
- [genesis/engine/materials/hybrid.py](genesis/engine/materials/hybrid.py)
- [genesis/options/surfaces.py](genesis/options/surfaces.py)
- [genesis/options/textures.py](genesis/options/textures.py)
- [genesis/utils/gltf.py](genesis/utils/gltf.py)
- [tests/core/test_misc.py](tests/core/test_misc.py)
- [tests/parsers/conftest.py](tests/parsers/conftest.py)
- [tests/parsers/test_mesh.py](tests/parsers/test_mesh.py)
- [tests/parsers/test_usd.py](tests/parsers/test_usd.py)
- [tests/rendering/test_offscreen.py](tests/rendering/test_offscreen.py)

</details>



## Purpose and Scope

This page defines the physical material models and visual surface properties across all solver types in Genesis (`Rigid`, `MPM`, `SPH`, `FEM`, `PBD`, `Tool`, `Hybrid`, `Kinematic`). Physical materials specify constitutive behaviors, elasticity parameters, density, and plasticity criteria under the `genesis.engine.materials` subsystem. Visual properties, including PBR textures, emission, and rendering modes, are managed by `gs.options.surfaces.Surface` and `gs.options.textures.Texture`.

Sources: [genesis/engine/materials/base.py:1-16](), [genesis/options/surfaces.py:21-77](), [genesis/options/textures.py:22-57]()

---

## Physical Materials

Physical materials inherit from the base `Material` class [genesis/engine/materials/base.py:9-16]() and implement solver-specific parameters, initialization routines, and GPU kernel functions using the **Quadrants** backend (`qd.data_oriented`, `qd.func`) [genesis/engine/materials/FEM/base.py:15-16]().

### 1. MPM Materials (Moving Least Squares MPM)
MPM materials control continuum mechanics, deformation gradients $F$, and plasticity. They use a sampling configuration defined in `genesis/engine/materials/MPM/base.py`.

| Material Class | Parameters | Description |
| :--- | :--- | :--- |
| `Elastic` | `E`, `nu`, `rho`, `model` | Linear corotation or Neo-Hookean elastic solids [genesis/engine/materials/MPM/elastic.py:13-43](). |
| `Liquid` | `E`, `nu`, `rho`, `viscous` | Weakly compressible fluid simulation with adjustable viscosity [genesis/engine/materials/MPM/liquid.py:12-38](). |
| `Snow` | `E`, `nu`, `rho`, `theta_c`, `theta_s` | Hardening and softening plasticity model for snow dynamics. |
| `Sand` | `E`, `nu`, `rho`, `friction_angle` | Drucker-Prager plasticity for granular mechanics. |
| `Muscle` | `E`, `nu`, `n_groups`, `stiffness` | Actuatable elastic material with fiber direction vectors. |
| `ElastoPlastic` | `yield_lower`, `yield_higher`, `use_von_mises`, `von_mises_yield_stress` | Supports von Mises yield criterion or explicit bounds clamping [genesis/engine/materials/MPM/elasto_plastic.py:13-39](). |

Sources: [genesis/engine/materials/MPM/base.py:18-32](), [genesis/engine/materials/MPM/elastic.py:13-43](), [genesis/engine/materials/MPM/elasto_plastic.py:13-39]()

### 2. FEM Materials (Finite Element Method)
FEM materials model volumetric soft bodies supporting Incremental Potential Contact (IPC) and hydroelastic contact [genesis/engine/materials/FEM/base.py:15-49]().

*   **Constitutive Models**: Implements `linear`, `stable_neohookean`, and `linear_corotated` via `genesis/engine/materials/FEM/elastic.py` [genesis/engine/materials/FEM/elastic.py:48-48]().
*   **Hessian Optimization**: The `hessian_invariant` flag determines whether the solver recomputes the Hessian matrix at every Newton iteration [genesis/engine/materials/FEM/base.py:39-49]().
*   **Dispatch Functions**: Subclasses bind `update_stress`, `compute_energy`, `compute_energy_gradient`, and `compute_energy_gradient_hessian` [genesis/engine/materials/FEM/base.py:51-57]().

Sources: [genesis/engine/materials/FEM/base.py:15-84](), [genesis/engine/materials/FEM/elastic.py:21-83]()

### 3. PBD Materials (Position Based Dynamics)
PBD materials handle performance-oriented cloth and volumetric soft bodies through constraint projection.
*   **Cloth**: 2D manifold structures with distance and bending constraints.
*   **Elastic**: 3D volumetric particles.
*   **Liquid**: Particle-based fluids with density and viscosity relaxation kernels [genesis/engine/materials/PBD/liquid.py:16-36]().

Sources: [genesis/engine/materials/PBD/liquid.py:1-36]()

### 4. SPH Materials (Smoothed Particle Hydrodynamics)
SPH liquid materials define fluid properties using smoothed particle interpolation.
*   **Parameters**: `rho` (rest density), `stiffness` and `exponent` (for Tait's equation of state), `mu` (viscosity), and `gamma` (surface tension) [genesis/engine/materials/SPH/liquid.py:6-31]().

Sources: [genesis/engine/materials/SPH/liquid.py:6-31]()

### 5. Specialized Materials
*   **Kinematic**: Non-simulated visual or kinematic reference entities.
*   **Hybrid**: Used for rigid-soft coupling (e.g., skeletal soft bodies).
*   **Tool**: Assigned to `ToolEntity` for kinematically driven mesh operations in differentiable workflows.

Sources: [genesis/engine/materials/hybrid.py:1-47]()

### Material Initialization & Dispatch
```mermaid
graph TD
    User["UserParameters(E,nu,rho)"] --> BaseInit["Base.model_post_init()"]
    BaseInit --> Lame["Compute Lame Constants (mu, lam)"]
    Lame --> Dispatch["Bind Dispatch Functions (qd.func)"]
    
    subgraph "Solver Execution Mapping"
        Dispatch --> US["update_stress"]
        Dispatch --> CE["compute_energy"]
        Dispatch --> UF["update_F_S_Jp (Plasticity)"]
    end
    
    Lame -- "mu = E / (2*(1+nu))" --> BaseInit
    Lame -- "lam = E*nu / ((1+nu)*(1-2*nu))" --> BaseInit

    style User stroke-width:2px
    style Dispatch stroke-dasharray: 5 5
```
Diagram: Material Initialization & Dispatch Pipeline
Sources: [genesis/engine/materials/MPM/base.py:80-92](), [genesis/engine/materials/FEM/base.py:67-83](), [genesis/engine/materials/MPM/elastic.py:32-43]()

---

## Surfaces & Textures

Visual properties are managed through `Surface` instances containing `Texture` objects under `genesis/options/surfaces.py` and `genesis/options/textures.py`.

### Texture Abstractions
*   **ColorTexture**: Stores single constant values or color tuples [genesis/options/textures.py:58-95]().
*   **ImageTexture**: Loads maps from image or HDR files (`.png`, `.jpg`, `.exr`, `.hdr`) supporting `srgb` and `linear` color spaces [genesis/options/textures.py:97-120]().
*   **BatchTexture**: Supports batched parallel environments with varying per-env textures [genesis/options/textures.py:15-15]().

### Surface Properties & Shortcuts
The `Surface` base class resolves user-friendly arguments into underlying texture attributes using Pydantic model validators [genesis/options/surfaces.py:21-129]().

| Property | Shortcut | Description |
| :--- | :--- | :--- |
| `diffuse_texture` | `color` | Albedo or base color map. |
| `roughness_texture`| `roughness`| Microfacet roughness value ([0.0, 1.0]). |
| `metallic_texture` | `metallic` | Metallic factor ([0.0, 1.0]). |
| `emissive_texture` | `emissive` | Emission color and intensity. |
| `vis_mode` | - | Visualization mode (`'visual'`, `'collision'`, `'particle'`, `'sdf'`, `'recon'`) [genesis/options/surfaces.py:55-77](). |

Sources: [genesis/options/surfaces.py:21-129](), [genesis/options/textures.py:22-120]()

### GLTF Material Parsing
The GLTF utility module (`genesis/utils/gltf.py`) extracts PBR definitions directly from `.gltf` and `.glb` assets, translating base color, metallic-roughness, normal, and emissive textures into Genesis `Surface` and `Texture` structures [genesis/utils/gltf.py:136-182]().

Sources: [genesis/utils/gltf.py:136-182]()

### Surface Entity Association Pipeline
```mermaid
graph LR
    Entity["gs.Entity"] --> Surface["gs.options.surfaces.Surface"]
    Surface --> Shortcuts["User Shortcuts(color, roughness, metallic)"]
    Shortcuts --> Resolve["Surface._resolve_shortcuts()"]
    Resolve --> TexObj["gs.options.textures.Texture"]
    
    subgraph "Internal Texture Instances"
        TexObj --> Diffuse["diffuse_texture"]
        TexObj --> Rough["roughness_texture"]
        TexObj --> Metal["metallic_texture"]
    end
    
    Diffuse --> Renderer["Rasterizer / RayTracer / BatchRenderer"]
```
Diagram: Surface Entity Association Pipeline
Sources: [genesis/options/surfaces.py:21-129](), [genesis/options/textures.py:20-117](), [genesis/utils/gltf.py:94-110]()

---

## Implementation Details

### Parameter Resolution & Validation
Material parameters and surface properties rely on Pydantic `model_validator` hooks. For instance, Lamé constants $\mu$ and $\lambda$ are automatically derived from Young's modulus $E$ and Poisson's ratio $\nu$ during `model_post_init` [genesis/engine/materials/FEM/base.py:67-70]().

Sources: [genesis/engine/materials/FEM/base.py:67-70](), [genesis/engine/materials/MPM/base.py:80-85]()

### Solver Integration via Quadrants
Physics materials execute calculations directly within GPU kernels via **Quadrants** decorators (`@qd.data_oriented`, `@qd.func`). This allows solver steps to evaluate constitutive stress updates and energy gradients efficiently without CPU-GPU synchronization overhead [genesis/engine/materials/FEM/elastic.py:11-21]().

Sources: [genesis/engine/materials/FEM/elastic.py:11-21](), [genesis/engine/materials/MPM/elasto_plastic.py:12-14]()

### Surface Reconstruction
Particle-based solvers (`MPM`, `SPH`, `PBD`) support surface mesh reconstruction for rendering using external backends (`splashsurf` or `openvdb`) governed by `recon_backend` and `foam_options` [genesis/options/surfaces.py:71-77]().

Sources: [genesis/options/surfaces.py:71-97]()

---

# Page: Physics Solvers

# Physics Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/fem_entity.py](genesis/engine/entities/fem_entity.py)
- [genesis/engine/solvers/fem_solver.py](genesis/engine/solvers/fem_solver.py)
- [genesis/engine/solvers/mpm_solver.py](genesis/engine/solvers/mpm_solver.py)
- [genesis/engine/solvers/pbd_solver.py](genesis/engine/solvers/pbd_solver.py)
- [genesis/engine/solvers/rigid/constraint/solver.py](genesis/engine/solvers/rigid/constraint/solver.py)
- [genesis/engine/solvers/rigid/constraint/solver_breakdown.py](genesis/engine/solvers/rigid/constraint/solver_breakdown.py)
- [genesis/engine/solvers/rigid/rigid_solver.py](genesis/engine/solvers/rigid/rigid_solver.py)
- [genesis/engine/solvers/sph_solver.py](genesis/engine/solvers/sph_solver.py)
- [genesis/utils/array_class.py](genesis/utils/array_class.py)

</details>



Genesis provides a comprehensive suite of high-performance physics solvers designed to handle diverse physical phenomena, ranging from articulated rigid bodies to complex multi-phase fluids, granular media, and soft deformable materials. Built entirely on top of the **Quadrants** backend (`quadrants`), all solvers support massive parallelization across CPU and GPU hardware, alongside native automatic differentiation for end-to-end gradient-based optimization [genesis/utils/array_class.py:19-21]().

This parent page outlines the core solver architecture, orchestration mechanisms, and data structures. For detailed information on specific solver implementations, refer to the child pages:
- Rigid Body Solver: [Rigid Body Solver](#3.1)
- Continuum & Particle Solvers: [Continuum & Particle Solvers (MPM, SPH, PBD, FEM, SF)](#3.2)
- Tool Solver & Differentiable Simulation: [Tool Solver & Differentiable Simulation](#3.3)

---

## Solver Orchestration & Substep Pipeline

The `Simulator` class orchestrates the execution order, lifecycle management, and cross-solver coupling for all active solvers within a `Scene` [genesis/engine/simulator.py:50-52](). During each simulation step, the simulator advances time through a series of substeps, invoking pre-coupling preparation, solver-internal stepping, coupler resolutions, and post-coupling updates [genesis/engine/simulator.py:117-151]().

### Natural Language to Code Entities: Orchestration Pipeline
The following diagram bridges the conceptual simulation control loop to the concrete code entities and functions responsible for execution.

```mermaid
graph TD
    subgraph "Simulation Control [genesis/engine/simulator.py]"
        SimStep["Simulator.step()"] --> SimSub["Simulator._step_substep()"]
    end

    subgraph "Solver Execution Lifecycle [genesis/engine/solvers/base_solver.py]"
        SimSub --> Pre["BaseSolver.pre_coupling_substep()"]
        Pre --> Solve["BaseSolver.step()"]
        Solve --> Couple["BaseCoupler.couple()"]
        Couple --> Post["BaseSolver.post_coupling_substep()"]
    end

    subgraph "Solver Implementations"
        Solve -.-> RS["RigidSolver [rigid/rigid_solver.py]"]
        Solve -.-> MS["MPMSolver [mpm_solver.py]"]
        Solve -.-> SS["SPHSolver [sph_solver.py]"]
        Solve -.-> PS["PBDSolver [pbd_solver.py]"]
        Solve -.-> FS["FEMSolver [fem_solver.py]"]
    end
```
Sources: [genesis/engine/simulator.py:117-151](), [genesis/engine/solvers/base_solver.py:1-15](), [genesis/options/solvers.py:45-50]()

---

## Rigid Body Solver

The `RigidSolver` is the primary engine for articulated body dynamics (ABD), managing complex kinematic trees, joint limits, equality constraints, and contact friction. It leverages data-oriented tensor layouts to evaluate forward dynamics and constraint updates efficiently.

*   **Articulated Body Dynamics**: Computes joint-space accelerations and updates states using specialized functions such as `func_forward_dynamics` [genesis/engine/solvers/rigid/abd/forward_dynamics.py:85-107]().
*   **Constraint Resolution**: Handles contacts, joint limits, and friction via the `ConstraintSolver` [genesis/engine/solvers/rigid/constraint/solver.py:89-102]().
*   **Contact Islands & Hibernation**: Automatically groups interacting bodies into contact islands and hibernates settled sub-trees to optimize performance [genesis/engine/solvers/rigid/rigid_solver.py:58-60]().

For deep technical details, data structures, substep pipelines, and the `KinematicSolver` base class, see [Rigid Body Solver](#3.1).

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:13-16](), [genesis/engine/solvers/rigid/constraint/solver.py:89-128](), [genesis/engine/solvers/rigid/abd/forward_dynamics.py:85-107]()

---

## Continuum & Particle Solvers (MPM, SPH, PBD, FEM, SF)

For simulating non-rigid, fluid, and deformable behaviors, Genesis provides a suite of continuum and particle-based solvers. Each solver manages specific material formulations and spatial discretizations:

| Solver | Primary Class | Target Materials | Key File Reference |
| :--- | :--- | :--- | :--- |
| **MPM** | `MPMSolver` | Snow, sand, multi-phase liquids, elastic bodies, muscle | [genesis/engine/solvers/mpm_solver.py:27-32]() |
| **SPH** | `SPHSolver` | High-fidelity weakly compressible/divergence-free fluids (WCSPH/DFSPH) | [genesis/engine/solvers/sph_solver.py:20-22]() |
| **PBD** | `PBDSolver` | Cloth, elastic membranes, particle liquids (XPBD) | [genesis/engine/solvers/pbd_solver.py:28-30]() |
| **FEM** | `FEMSolver` | Volumetric elastic solids, cloth via implicit Newton/CG methods | [genesis/engine/solvers/fem_solver.py:25-27]() |

For implementation details, particle-grid transfer operations (P2G/G2P), and solver internals, see [Continuum & Particle Solvers (MPM, SPH, PBD, FEM, SF)](#3.2).

Sources: [genesis/engine/solvers/mpm_solver.py:27-32](), [genesis/engine/solvers/sph_solver.py:20-22](), [genesis/engine/solvers/pbd_solver.py:28-30](), [genesis/engine/solvers/fem_solver.py:25-27]()

---

## Tool Solver & Differentiable Simulation

The `ToolSolver` handles kinematically-controlled mesh tools designed for robotic manipulation tasks and differentiable environments. It supports custom autograd types via `quadrants` and integrates with adjoint backward passes to compute gradients with respect to control inputs and tool trajectories.

*   **Custom Autograd**: Uses `gs.Tensor` and `gs.grad` bindings for seamless tracking across simulation boundaries [genesis/utils/array_class.py:13-26]().
*   **Adjoint Methods**: Employs specialized backward kernels like `kernel_prepare_backward_substep` to propagate sensitivities across substeps [genesis/engine/solvers/rigid/rigid_solver.py:85-90]().

For detailed coverage of differentiable physics workflows, see [Tool Solver & Differentiable Simulation](#3.3).

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:85-90](), [genesis/utils/array_class.py:13-26](), [genesis/engine/simulator.py:117-124]()

---

## Solver Data Structures & State Management

Solvers organize simulation variables into structured tensor arrays using `array_class` [genesis/utils/array_class.py:155-176](). This layout ensures high GPU cache locality and facilitates efficient checkpointing and trajectory recording across batched environments (`_B`).

### Natural Language to Code Entities: State Representation
The following diagram illustrates how conceptual solver states map to specific data structures defined in the codebase.

```mermaid
classDiagram
    class RigidSolver {
        +RigidInfo rigid_info
        +LinksState links_state
        +DofsState dofs_state
        +ConstraintSolver constraint_solver
    }

    class LinksState {
        +Tensor pos
        +Tensor quat
        +Tensor cd_vel
        +Tensor cd_ang
    }

    class DofsState {
        +Tensor qpos
        +Tensor vel
        +Tensor acc
        +Tensor ctrl_mode
    }

    class ConstraintState {
        +Tensor jac
        +Tensor efc_force
        +Tensor active
        +Tensor grad
    }

    RigidSolver --> LinksState : "Cartesian"
    RigidSolver --> DofsState : "Joint Space"
    RigidSolver --> ConstraintState : "Optimization / LCP"
```
Sources: [genesis/utils/array_class.py:155-176](), [genesis/engine/solvers/rigid/constraint/solver.py:146-157]()

---

## Kinematic Base Class

The `KinematicSolver` serves as the foundational base class for solvers that require kinematic tree traversal, forward kinematics (FK), and geometric updates (such as `RigidSolver`) [genesis/engine/solvers/rigid/rigid_solver.py:32-38](). It provides shared utility kernels for updating Cartesian spaces, transforming vertices, and managing link hierarchies without requiring full dynamic force balances.

For details on how kinematic entities and spatial transformations are processed, see [Rigid Body Solver](#3.1).

Sources: [genesis/engine/solvers/rigid/rigid_solver.py:32-38](), [genesis/engine/solvers/rigid/abd/forward_kinematics.py:104-119]()

---

# Page: Rigid Body Solver

# Rigid Body Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/rigid_entity/rigid_joint.py](genesis/engine/entities/rigid_entity/rigid_joint.py)
- [genesis/engine/solvers/kinematic_solver.py](genesis/engine/solvers/kinematic_solver.py)
- [genesis/engine/solvers/rigid/abd/accessor.py](genesis/engine/solvers/rigid/abd/accessor.py)
- [genesis/engine/solvers/rigid/abd/diff.py](genesis/engine/solvers/rigid/abd/diff.py)
- [genesis/engine/solvers/rigid/abd/forward_dynamics.py](genesis/engine/solvers/rigid/abd/forward_dynamics.py)
- [genesis/engine/solvers/rigid/abd/forward_kinematics.py](genesis/engine/solvers/rigid/abd/forward_kinematics.py)
- [genesis/engine/solvers/rigid/abd/inverse_kinematics.py](genesis/engine/solvers/rigid/abd/inverse_kinematics.py)
- [genesis/engine/solvers/rigid/abd/misc.py](genesis/engine/solvers/rigid/abd/misc.py)
- [genesis/engine/solvers/rigid/collider/broadphase.py](genesis/engine/solvers/rigid/collider/broadphase.py)
- [genesis/engine/solvers/rigid/constraint/solver.py](genesis/engine/solvers/rigid/constraint/solver.py)
- [genesis/engine/solvers/rigid/constraint/solver_breakdown.py](genesis/engine/solvers/rigid/constraint/solver_breakdown.py)
- [genesis/engine/solvers/rigid/rigid_solver.py](genesis/engine/solvers/rigid/rigid_solver.py)
- [genesis/options/solvers.py](genesis/options/solvers.py)
- [genesis/utils/array_class.py](genesis/utils/array_class.py)

</details>



The `RigidSolver` is the primary physics engine in Genesis for simulating Articulated Body Dynamics (ABD). It manages kinematic trees, forward dynamics, constraints, and physical interactions for rigid and kinematic entities. Built on top of the `quadrants` tensor backend, it achieves high throughput across CPU and GPU hardware backends.

As a parent page, this section provides a high-level overview of the rigid body architecture. For deep dives into specific subsystems, refer to the child pages:
- [Constraint Solver](#3.1.1)
- [Collision Detection](#3.1.2)

---

## Architecture Overview

The rigid body codebase is organized into a two-tier class hierarchy:

1. **`KinematicSolver`**: The base solver class responsible for articulated kinematic entities, forward kinematics (FK), joint-space and Cartesian state management, and rendering updates [genesis/engine/solvers/kinematic_solver.py:160-168]().
2. **`RigidSolver`**: Inherits from `KinematicSolver` and extends it with the complete physics pipeline, encompassing mass matrix factorization, forward dynamics, collision detection, and constraint resolution [genesis/engine/solvers/rigid/rigid_solver.py:31-34]().

### Data-Oriented Tensor Structures

Genesis employs specialized array classes and state structs to store simulation variables in contiguous GPU/CPU memory:

| Structure | Role & Contents |
| :--- | :--- |
| `RigidInfo` | Global runtime constants (time step `dt`, gravity) and environment indexing buffers. |
| `LinksState` | Cartesian poses (`pos`, `quat`), linear/angular velocities, and Center of Mass (COM) data [genesis/engine/solvers/rigid/abd/forward_dynamics.py:151-157](). |
| `DofsState` | Generalized coordinates (`qpos`), velocities (`vel`), accelerations (`acc`), and control forces [genesis/engine/solvers/rigid/abd/forward_dynamics.py:41-80](). |
| `GeomsState` | Collision geometry poses, friction parameters, and Axis-Aligned Bounding Boxes (AABBs). |
| `ConstraintState` | Jacobian matrices (`jac`), constraint space diagonals (`diag`), reference accelerations (`aref`), and solved impulses (`efc_force`) [genesis/engine/solvers/rigid/constraint/solver.py:101-157](). |

Title: Rigid Solver Entity Mapping
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Robot["ArticulatedRobot"]
        Physics["PhysicsStep"]
        Joints["JointsAndActuators"]
    end

    subgraph "CodeEntitySpace"
        Robot --> RE["RigidEntity"]
        RE --> RS["RigidSolver"]
        RS --> KS["KinematicSolver"]
        
        Physics --> FFD["func_forward_dynamics"]
        Physics --> FI["func_integrate"]
        
        Joints --> DS["DofsState"]
        Joints --> DI["DynInfo"]
        Joints --> ACT["func_torque_and_passive_force"]
    end

    RS -.->|manages| RE
    RS -.->|executes| FFD
    RS -.->|executes| FI
    RS -.->|owns| DS
    FFD -.->|calls| ACT
```
Sources: [genesis/engine/solvers/rigid/rigid_solver.py:31-34](), [genesis/engine/solvers/kinematic_solver.py:160-168](), [genesis/engine/solvers/rigid/abd/forward_dynamics.py:101-128]()

---

## The Substep Pipeline

Each simulation step executes one or more substeps within the `Simulator` orchestrator. The `RigidSolver` executes forward dynamics using the Articulated Body Algorithm (ABA) combined with constraint optimization.

### Stage 1: Kinematics, Dynamics & Constraints
1. **Forward Kinematics**: Computes link poses and Center of Mass (COM) positions based on current joint positions via `kernel_forward_kinematics_links_geoms` [genesis/engine/solvers/rigid/abd/forward_kinematics.py:45-68]().
2. **Mass Matrix & Factorization**: Assembles the joint-space mass matrix $M(q)$ using the Composite Rigid Body (CRB) method and factorizes it (Cholesky) [genesis/engine/solvers/rigid/abd/forward_dynamics.py:83-96]().
3. **Collision Detection**: The `Collider` module detects overlapping AABBs and generates contact manifolds. For full details, see [Collision Detection](#3.1.2) [genesis/engine/solvers/rigid/rigid_solver.py:141]().
4. **Constraint Resolution**: The `ConstraintSolver` formulates and solves joint limits, friction losses, equality constraints, and contact impulses. For full details, see [Constraint Solver](#3.1.1) [genesis/engine/solvers/rigid/constraint/solver.py:101-140]().

### Stage 2: Integration & Cartesian Update
1. **Acceleration Update**: Computes final joint accelerations by combining unconstrained dynamics with solved constraint impulses [genesis/engine/solvers/rigid/abd/forward_dynamics.py:101-127]().
2. **Integration**: Integrates joint velocities and positions via semi-implicit Euler or implicit damping schemes (`update_qvel`, `func_integrate`) [genesis/engine/solvers/rigid/abd/forward_dynamics.py:62-80]().
3. **Cartesian Update**: Updates link and geometry transforms for the next broadphase pass and downstream renderers (`func_update_cartesian_space`) [genesis/engine/solvers/rigid/abd/forward_kinematics.py:104-124]().

Title: Rigid Solver Substep Pipeline
```mermaid
sequenceDiagram
    participant S as Simulator
    participant RS as RigidSolver
    participant C as Collider
    participant CS as ConstraintSolver

    S->>RS: kernel_forward_dynamics()
    RS->>RS: func_forward_kinematics_batch
    RS->>RS: func_compute_mass_matrix
    RS->>C: broad_phase() & narrow_phase()
    RS->>CS: resolve()
    CS-->>RS: constraint_forces
    
    S->>RS: func_integrate()
    RS->>RS: update_qvel
    RS->>RS: update_qpos
    RS->>RS: func_update_cartesian_space
```
Sources: [genesis/engine/solvers/rigid/rigid_solver.py:31-142](), [genesis/engine/solvers/rigid/abd/forward_dynamics.py:83-138](), [genesis/engine/solvers/rigid/abd/forward_kinematics.py:45-124]()

---

## Advanced Features

### Hibernation & Contact Islands
To optimize performance in large multi-environment scenes, Genesis integrates automated body hibernation and contact island partitioning:
* **Hibernation**: When link velocities and accelerations remain below `hibernation_thresh_vel`, bodies are put to sleep, bypassing kinematics, dynamics, and collision updates [genesis/engine/solvers/rigid/abd/misc.py:124-150]().
* **Contact Islands**: The `ConstraintSolver` groups interacting bodies into `ContactIsland` components, enabling decoupled parallel solves per island [genesis/engine/solvers/rigid/constraint/island.py:24-33]().
* **Wakeup**: External wrench application or new collisions automatically trigger `func_wakeup_island` to revive sleeping kinematic chains [genesis/engine/solvers/rigid/abd/misc.py:35-54]().

### Differentiable Simulation
When `requires_grad=True` is enabled in `SimOptions`, the `RigidSolver` records intermediate states into adjoint caches (`kernel_save_adjoint_cache`) and executes manual backward kernels for forward dynamics and kinematics, supporting end-to-end gradient backpropagation [genesis/options/solvers.py:48-59](), [genesis/engine/solvers/rigid/abd/diff.py:83-90]().

Sources: [genesis/engine/solvers/rigid/rigid_solver.py](), [genesis/engine/solvers/rigid/abd/misc.py:35-150](), [genesis/engine/solvers/rigid/constraint/island.py]()

---

## Child Pages
- [Constraint Solver](#3.1.1) — How the ConstraintSolver resolves joint limits, contacts, and equality constraints.
- [Collision Detection](#3.1.2) — The full collision pipeline: broadphase (SAP), narrowphase (GJK/EPA/MPR/SDF), and multi-contact generation.

---

# Page: Constraint Solver

# Constraint Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/rigid_entity/rigid_equality.py](genesis/engine/entities/rigid_entity/rigid_equality.py)
- [genesis/engine/solvers/rigid/constraint/backward.py](genesis/engine/solvers/rigid/constraint/backward.py)
- [genesis/engine/solvers/rigid/constraint/island.py](genesis/engine/solvers/rigid/constraint/island.py)
- [genesis/engine/solvers/rigid/constraint/linesearch.py](genesis/engine/solvers/rigid/constraint/linesearch.py)
- [genesis/engine/solvers/rigid/constraint/noslip.py](genesis/engine/solvers/rigid/constraint/noslip.py)
- [genesis/engine/solvers/rigid/constraint/solver.py](genesis/engine/solvers/rigid/constraint/solver.py)
- [genesis/engine/solvers/rigid/constraint/solver_breakdown.py](genesis/engine/solvers/rigid/constraint/solver_breakdown.py)
- [genesis/engine/solvers/rigid/rigid_solver.py](genesis/engine/solvers/rigid/rigid_solver.py)
- [genesis/utils/array_class.py](genesis/utils/array_class.py)
- [tests/integration/test_integration.py](tests/integration/test_integration.py)
- [tests/rigid/test_constraints.py](tests/rigid/test_constraints.py)
- [tests/rigid/test_islands.py](tests/rigid/test_islands.py)

</details>



The **Constraint Solver** is a core subsystem of the `RigidSolver` responsible for resolving non-penetration contacts, joint limits, and equality constraints (such as welds) within Genesis `[genesis/engine/solvers/rigid/constraint/solver.py:101]`. It formulates these conditions as a constrained optimization problem, minimizing Gauss's Principle of Least Constraint subject to physical bounds. The solver utilizes iterative **Conjugate Gradient (CG)** and **Newton** methods, supported by a bracketing line search for stability and a specialized **noslip** post-processing phase to ensure zero-velocity at friction contact points `[genesis/engine/solvers/rigid/constraint/linesearch.py:1-20]`, `[genesis/engine/solvers/rigid/constraint/noslip.py:1-6]`.

## System Architecture & Entity Mapping

The constraint resolution process operates on tensor-oriented structures defined in `genesis/utils/array_class.py` and uses `quadrants` for GPU-accelerated kernel execution `[genesis/engine/solvers/rigid/rigid_solver.py:7-10]`.

The following diagram bridges the natural language concepts to their concrete code entities within the `genesis/engine/solvers/rigid/constraint/` package.

**Diagram: Constraint Solver Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Contact["Contact & Friction"]
        JointLimit["Joint Limits"]
        Equality["Equality Constraints"]
        NoSlip["Zero-Slip Friction"]
        Islands["Contact Islands"]
    end

    subgraph "Code Entity Space"
        CS["ConstraintSolver [solver.py:101]"]
        IS["Island Partitioning [island.py:20]"]
        NS["No-Slip Processing [noslip.py:8]"]
        BW["Adjoint Solver [backward.py:107]"]
        BD["Constraint Breakdown [solver_breakdown.py:22]"]
    end

    Contact --> CS
    JointLimit --> CS
    Equality --> CS
    NoSlip --> NS
    Islands --> IS
    
    CS -->|Uses| BD
    CS -->|Uses| NS
    CS -->|Differentiable| BW
    CS -->|Partitions| IS
```
Sources: [genesis/engine/solvers/rigid/constraint/solver.py:101](), [genesis/engine/solvers/rigid/constraint/island.py:20-41](), [genesis/engine/solvers/rigid/constraint/noslip.py:8-37](), [genesis/engine/solvers/rigid/constraint/backward.py:107-131](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:22-38]()

## Solver Lifecycle & Data Flow

The `ConstraintSolver` initializes during the `RigidSolver` build phase, allocating buffers in `ConstraintState` for Jacobians (`jac`), diagonal regularizers (`diag`), and reference accelerations (`aref`) `[genesis/engine/solvers/rigid/constraint/solver.py:146-157]`.

### Execution Pipeline

1. **Constraint Generation**: Jacobians and reference accelerations are populated from the `Collider` and joint states.
2. **Island Partitioning**: The coupling graph is partitioned into independent components via `func_build_islands` [genesis/engine/solvers/rigid/constraint/island.py:20-41]().
3. **Iterative Optimization**:
   * **Active Set Update**: Evaluates active constraints and friction states via `_func_update_constraint_forces` [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:77-120]().
   * **Search Direction**: Solves the linear system using CG or Newton steps.
   * **Line Search**: Evaluates candidate step sizes (`alpha`) using bracketing line search logic in `linesearch.py` `[genesis/engine/solvers/rigid/constraint/linesearch.py:1-20]`.
4. **No-Slip Post-Processing**: Enforces zero tangential velocity for static friction contacts `[genesis/engine/solvers/rigid/constraint/noslip.py:8-37]`.

**Diagram: Constraint Data Flow and Execution**
```mermaid
flowchart LR
    subgraph "Input State"
        J["jac [solver.py:155]"]
        A["aref [solver.py:157]"]
    end

    subgraph "Partition & Update"
        IS["func_build_islands [island.py:24]"]
        CF["_func_update_constraint_forces [solver_breakdown.py:77]"]
    end

    subgraph "Optimization & Post-Processing"
        LS["Linesearch Iteration [linesearch.py:1]"]
        NS["func_apply_Minv_rows [noslip.py:40]"]
    end

    J & A --> IS
    IS --> CF
    CF --> LS
    LS --> NS
```
Sources: [genesis/engine/solvers/rigid/constraint/solver.py:155-157](), [genesis/engine/solvers/rigid/constraint/island.py:24](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:77-120](), [genesis/engine/solvers/rigid/constraint/linesearch.py:1-20](), [genesis/engine/solvers/rigid/constraint/noslip.py:40-79]()

## Key Implementation Details

### Iterative Solvers & Line Search
Genesis supports two main constraint solver backends configured via `RigidOptions`:
* **Conjugate Gradient (CG)**: Minimizes quadratic cost implicitly without explicit matrix inversions `[genesis/engine/solvers/rigid/constraint/backward.py:51-62]`.
* **Newton Method**: Constructs local Hessians and leverages Cholesky factorization per island `[genesis/engine/solvers/rigid/constraint/backward.py:107-148]`.

The bracketing line search implemented in `linesearch.py` advances trial steps using a state machine (phases 0 to 3) to bracket and refine the optimal step size `alpha` `[genesis/engine/solvers/rigid/constraint/linesearch.py:14-20]`.

### GPU-Decomposed Solver Loops & Islands
To scale across GPU threads, constraints and DOFs are grouped into **Islands** (connected components of kinematic trees and contacts) `[genesis/engine/solvers/rigid/constraint/island.py:12-17]`.
* **Union-Find Partitioning**: `func_find_tree_root` and `func_union_trees` manage connected components deterministically `[genesis/engine/solvers/rigid/constraint/island.py:20-41]`.
* **Constraint Grouping**: `func_group_constraints_by_island` organizes rows so each island can be solved independently in parallel `[genesis/engine/solvers/rigid/constraint/island.py:132-143]`.

### No-Slip Post-Processing
The `noslip` module resolves tangential micro-slips by enforcing zero relative velocity at contact points:
* `func_solve_mass_block` executes LDLᵀ forward-backward substitution restricted to specific mass blocks `[genesis/engine/solvers/rigid/constraint/noslip.py:8-37]`.
* `func_apply_Minv_rows` computes $M^{-1} J^T$ over touched kinematic blocks for constraint rows `[genesis/engine/solvers/rigid/constraint/noslip.py:40-79]`.

Sources: [genesis/engine/solvers/rigid/constraint/backward.py:51-148](), [genesis/engine/solvers/rigid/constraint/linesearch.py:1-20](), [genesis/engine/solvers/rigid/constraint/island.py:12-41,132-143](), [genesis/engine/solvers/rigid/constraint/noslip.py:8-79]()

---

# Page: Collision Detection

# Collision Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/solvers/rigid/collider/box_contact.py](genesis/engine/solvers/rigid/collider/box_contact.py)
- [genesis/engine/solvers/rigid/collider/collider.py](genesis/engine/solvers/rigid/collider/collider.py)
- [genesis/engine/solvers/rigid/collider/constants.py](genesis/engine/solvers/rigid/collider/constants.py)
- [genesis/engine/solvers/rigid/collider/contact.py](genesis/engine/solvers/rigid/collider/contact.py)
- [genesis/engine/solvers/rigid/collider/diff_gjk.py](genesis/engine/solvers/rigid/collider/diff_gjk.py)
- [genesis/engine/solvers/rigid/collider/epa.py](genesis/engine/solvers/rigid/collider/epa.py)
- [genesis/engine/solvers/rigid/collider/gjk.py](genesis/engine/solvers/rigid/collider/gjk.py)
- [genesis/engine/solvers/rigid/collider/gjk_support.py](genesis/engine/solvers/rigid/collider/gjk_support.py)
- [genesis/engine/solvers/rigid/collider/mpr.py](genesis/engine/solvers/rigid/collider/mpr.py)
- [genesis/engine/solvers/rigid/collider/multi_contact.py](genesis/engine/solvers/rigid/collider/multi_contact.py)
- [genesis/engine/solvers/rigid/collider/narrowphase.py](genesis/engine/solvers/rigid/collider/narrowphase.py)
- [genesis/engine/solvers/rigid/collider/support_field.py](genesis/engine/solvers/rigid/collider/support_field.py)
- [tests/rigid/test_collision.py](tests/rigid/test_collision.py)
- [tests/rigid/test_collision_nonconvex.py](tests/rigid/test_collision_nonconvex.py)
- [tests/rigid/test_dynamics.py](tests/rigid/test_dynamics.py)
- [tests/rigid/test_friction.py](tests/rigid/test_friction.py)
- [tests/rigid/test_narrowphase.py](tests/rigid/test_narrowphase.py)

</details>



The collision detection system in Genesis provides a high-performance, multi-stage pipeline designed for rigid body simulation. It supports traditional discrete collision detection, non-convex mesh-to-mesh contact via Signed Distance Fields (SDF), analytical primitives, and differentiable collision for gradient-based optimization. The system is implemented within the `Collider` class (`[genesis/engine/solvers/rigid/collider/collider.py:69-142]()`) and utilizes the Quadrants backend for GPU-accelerated parallel execution.

## Collision Pipeline Overview

The collision pipeline follows a broadphase-to-narrowphase architecture integrated directly into the `RigidSolver` execution loop:

1. **Broadphase**: Identifies potential colliding geometry pairs using Axis-Aligned Bounding Boxes (AABB) and filters based on collision masks, weld constraints, and hibernation status (`[genesis/engine/solvers/rigid/collider/broadphase.py](), [genesis/engine/solvers/rigid/collider/collider.py:82-101]()`).
2. **Narrowphase**: Performs precise geometric intersection tests, computing penetration depth, contact normals, and contact points using algorithms such as GJK, EPA, MPR, or SDF (`[genesis/engine/solvers/rigid/collider/narrowphase.py](), [genesis/engine/solvers/rigid/collider/gjk.py](), [genesis/engine/solvers/rigid/collider/mpr.py]()`).
3. **Multi-contact Generation**: Emits multiple contact points per pair to construct stable contact patches for complex and non-convex geometries (`[genesis/engine/solvers/rigid/collider/multi_contact.py]()`).
4. **Contact Management & Refinement**: Prunes, sorts, and applies analytical smooth refinement to contact positions to eliminate positional biases before passing data to the constraint solver (`[genesis/engine/solvers/rigid/collider/contact.py]()`).

### System Architecture: Code Entity Mapping

The following diagram bridges natural language subsystem concepts to their exact code entities within the codebase.

**Collision System Architecture Mapping**
```mermaid
graph TD
    Collider["Collider"] --> SDFComp["SDF"]
    Collider --> MPRComp["MPR"]
    Collider --> GJKComp["GJK"]
    Collider --> SupportFieldComp["SupportField"]
    Collider --> BroadphaseFunc["func_broad_phase"]
    BroadphaseFunc --> NarrowphaseFunc["func_narrow_phase_convex_vs_convex"]
    NarrowphaseFunc --> EPAFunc["func_epa"]
    NarrowphaseFunc --> MultiContactFunc["func_multi_contact"]
    MultiContactFunc --> ContactState["ColliderState"]

    Sources["Sources: [genesis/engine/solvers/rigid/collider/collider.py:69-110](), [genesis/engine/solvers/rigid/collider/gjk.py:24-112]()"]
```
Sources: [genesis/engine/solvers/rigid/collider/collider.py:69-110](), [genesis/engine/solvers/rigid/collider/gjk.py:24-112]()

---

## Broadphase & Pair Filtering

The broadphase stage reduces computational overhead by pruning non-intersecting geometry pairs before expensive narrowphase evaluations.

* **Static Configuration**: The `_init_static_config` method within `Collider` identifies whether to use GJK or MPR based on solver options and MuJoCo compatibility requirements (`[genesis/engine/solvers/rigid/collider/collider.py:161-170]()`).
* **Split Narrowphase**: Depending on hardware backends and gradient requirements, `Collider` configures split narrowphase execution across GPU thread cores (`[genesis/engine/solvers/rigid/collider/collider.py:92-109]()`).
* **Pair Filtering**: The system verifies link pair validity via collision masks and exclusion rules before scheduling narrowphase kernels.

Sources: [genesis/engine/solvers/rigid/collider/collider.py:82-110](), [genesis/engine/solvers/rigid/collider/broadphase.py]()

---

## Narrowphase Algorithms

Narrowphase dispatch is governed by geometry types and differentiation flags (`[genesis/engine/solvers/rigid/collider/narrowphase.py]()`).

### GJK & EPA
The **Gilbert-Johnson-Keerthi (GJK)** algorithm checks overlap between convex shapes (`[genesis/engine/solvers/rigid/collider/gjk.py:24-68]()`). When an intersection is confirmed (`GJK_RETURN_CODE.INTERSECT`), the **Expanding Polytope Algorithm (EPA)** computes penetration depth and contact normals (`[genesis/engine/solvers/rigid/collider/epa.py]()`). Configuration parameters such as `max_contacts_per_pair` and `tolerance` are managed inside `GJK` (`[genesis/engine/solvers/rigid/collider/gjk.py:71-104]()`).

### MPR (Minkowski Portal Refinement)
**MPR** serves as an alternative robust convex collision solver using portal refinement (`[genesis/engine/solvers/rigid/collider/mpr.py:11-26]()`). It dispatches extreme support queries via `support_driver` (`[genesis/engine/solvers/rigid/collider/mpr.py:168-183]()`) to handle primitives and convex meshes efficiently.

### SDF-based Detection
For non-convex geometry and terrains, Genesis utilizes Signed Distance Fields (`[genesis/utils/sdf.py]()`):
* **Sphere-vs-SDF**: `func_contact_sphere_sdf` queries the grid SDF at the sphere center (`[genesis/engine/solvers/rigid/collider/narrowphase.py:32-66]()`).
* **Polytope-vs-SDF**: `func_add_polytope_vertex_contacts_sdf` scans mesh vertices against the target SDF, preserving the deepest spatially diverse points (`[genesis/engine/solvers/rigid/collider/narrowphase.py:70-146]()`).

### Specialized Primitives
Analytical paths bypass iterative overhead for standard geometric combinations:
* **Sphere/Box/Plane/Capsule**: Handled via dedicated routines in `box_contact.py`, `capsule_contact.py`, and analytical support functions.

**Narrowphase Dispatch and Function Mapping**
```mermaid
flowchart TD
    PairInput["CollisionPair"] --> TypeCheck{GeomType}
    TypeCheck -->|SphereSDF| SphereSDF["func_contact_sphere_sdf"]
    TypeCheck -->|PolytopeSDF| PolySDF["func_add_polytope_vertex_contacts_sdf"]
    TypeCheck -->|ConvexConvex| GJKMPRSelect{Algorithm}
    GJKMPRSelect -->|GJK| GJKExec["func_gjk / func_epa"]
    GJKMPRSelect -->|MPR| MPRExec["mpr_portal_dir"]
    SphereSDF --> SmoothRef["func_apply_smooth_refinement"]
    PolySDF --> SmoothRef
    GJKExec --> SmoothRef
    MPRExec --> SmoothRef
    SmoothRef --> StateStore["ColliderState"]

    Sources["Sources: [genesis/engine/solvers/rigid/collider/narrowphase.py:32-146](), [genesis/engine/solvers/rigid/collider/contact.py:93-132]()"]
```
Sources: [genesis/engine/solvers/rigid/collider/narrowphase.py:32-146](), [genesis/engine/solvers/rigid/collider/contact.py:93-132]()

---

## Multi-Contact Generation & Differentiable Collision

* **Multi-contact Generation**: For non-convex or complex bounding boxes, the system generates multiple contact points per pair (`n_contacts_per_nonconvex_pair`) to stabilize contact patches (`[genesis/engine/solvers/rigid/collider/narrowphase.py:101-105]()`).
* **Differentiable Collision**: When `requires_grad` is enabled, specialized routines (`func_narrow_phase_diff_convex_vs_convex`) compute analytic gradients through contact constraints (`[genesis/engine/solvers/rigid/collider/narrowphase.py:52](), [genesis/engine/solvers/rigid/collider/diff_gjk.py]()`).
* **Contact Pruning**: `func_clamp_prune_contacts` and cooperative pruning kernels limit contact counts while preserving spatial dispersion (`[genesis/engine/solvers/rigid/collider/contact.py:41-46]()`).

Sources: [genesis/engine/solvers/rigid/collider/collider.py:73-80](), [genesis/engine/solvers/rigid/collider/narrowphase.py:101-105]()

---

## Contact Management & State

Contact data is stored within a data-oriented `ColliderState` struct (`[genesis/engine/solvers/rigid/collider/collider.py:150]()`).

* **Smooth Refinement**: `func_apply_smooth_refinement` removes position-dependent biases introduced by iterative algorithms (GJK/MPR) on smooth primitives (spheres, ellipsoids, capsules, cylinders) by recalculating surface points analytically (`[genesis/engine/solvers/rigid/collider/contact.py:94-137]()`).
* **Zero-Copy Access**: When `gs.use_zerocopy` is active, zero-copy PyTorch tensor views are probed for contact attributes (positions, normals, forces, link indices) to eliminate data transfer overhead (`[genesis/engine/solvers/rigid/collider/collider.py:112-139]()`).

| Feature | Description | Key Code Reference |
| :--- | :--- | :--- |
| **SupportField** | Pre-computes spherical direction grids for $O(1)$ mesh support lookups. | `[genesis/engine/solvers/rigid/collider/support_field.py:23-50]()` |
| **Contact Caching** | Warm-starts constraint solvers using previous frame data. | `[genesis/engine/solvers/rigid/collider/collider.py:122-123]()` |
| **Contact Sorting** | Orders contact entries deterministically for stability. | `[genesis/engine/solvers/rigid/collider/collider.py:119]()`, `[genesis/engine/solvers/rigid/collider/constants.py:114-125]()` |
| **Perturbation** | Displaces geometries slightly to explore multi-contact manifolds. | `[genesis/engine/solvers/rigid/collider/collider.py:73-74]()` |

Sources: [genesis/engine/solvers/rigid/collider/contact.py:94-137](), [genesis/engine/solvers/rigid/collider/collider.py:112-139](), [genesis/engine/solvers/rigid/collider/support_field.py:23-50]()

---

# Page: Continuum & Particle Solvers (MPM, SPH, PBD, FEM, SF)

# Continuum & Particle Solvers (MPM, SPH, PBD, FEM, SF)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/fem_entity.py](genesis/engine/entities/fem_entity.py)
- [genesis/engine/solvers/fem_solver.py](genesis/engine/solvers/fem_solver.py)
- [genesis/engine/solvers/mpm_solver.py](genesis/engine/solvers/mpm_solver.py)
- [genesis/engine/solvers/pbd_solver.py](genesis/engine/solvers/pbd_solver.py)
- [genesis/engine/solvers/sf_solver.py](genesis/engine/solvers/sf_solver.py)
- [genesis/engine/solvers/sph_solver.py](genesis/engine/solvers/sph_solver.py)
- [genesis/utils/element.py](genesis/utils/element.py)
- [genesis/utils/particle.py](genesis/utils/particle.py)
- [tests/deformable/test_fem.py](tests/deformable/test_fem.py)
- [tests/particles/test_pbd.py](tests/particles/test_pbd.py)

</details>



This page provides an overview and deep dive into the non-rigid physics solvers implemented in Genesis. These subsystems handle deformable bodies, continuous media, fluids, and gaseous phenomena using various discretization methods including the Material Point Method (MPM), Smoothed Particle Hydrodynamics (SPH), Position Based Dynamics (PBD), Finite Element Method (FEM), and Eulerian Stable Fluids (SF).

## Solver Architecture Overview

All continuum and particle solvers inherit from the base `Solver` class (`GravityMixin`, `TimeBasedMixin`, `Solver`) `[genesis/engine/solvers/mpm_solver.py:28-28]()`, `[genesis/engine/solvers/fem_solver.py:25-26]()`, `[genesis/engine/solvers/pbd_solver.py:28-29]()`, `[genesis/engine/solvers/sph_solver.py:19-20]()`, `[genesis/engine/solvers/sf_solver.py:8-9]()`. They leverage the `quadrants` (`qd`) backend for data-oriented tensor structures, JIT kernel compilation, and batched simulation execution across multiple environments (`_B`).

### Logic Flow and Data Mapping

The following diagram illustrates how high-level continuum and particle solver abstractions map to specific code entities, data fields, and material classes within the Genesis codebase.

**Solver Entity Mapping**
```mermaid
graph TD
    subgraph "Solver Classes"
        MPMS["MPMSolver"]
        SPHS["SPHSolver"]
        PBDS["PBDSolver"]
        FEMS["FEMSolver"]
        SFS["SFSolver"]
    end

    subgraph "Data Fields (qd.field)"
        MPMS_P["self.particles"]
        MPMS_G["self.grid"]
        SPHS_P["self.particles"]
        PBDS_P["self.particles"]
        FEMS_V["self.elements_v"]
        SFS_G["self.grid"]
    end

    subgraph "Material Definitions"
        MAT_MPM["MPM.Base"]
        MAT_SPH["SPH.Base"]
        MAT_PBD["PBD.Base"]
        MAT_FEM["FEM.Base"]
        MAT_SF["SF.Base"]
    end

    MPMS --> MAT_MPM
    SPHS --> MAT_SPH
    PBDS --> MAT_PBD
    FEMS --> MAT_FEM
    SFS --> MAT_SF

    MPMS -- "P2G/G2P" --> MPMS_P
    MPMS -- "Grid-based" --> MPMS_G
    SPHS -- "Neighbor-based" --> SPHS_P
    PBDS -- "Constraint-based" --> PBDS_P
    FEMS -- "Implicit Newton" --> FEMS_V
    SFS -- "Eulerian" --> SFS_G
```
Sources: `[genesis/engine/solvers/mpm_solver.py:28-148]()`, `[genesis/engine/solvers/sph_solver.py:19-122]()`, `[genesis/engine/solvers/pbd_solver.py:28-166]()`, `[genesis/engine/solvers/fem_solver.py:25-176]()`, `[genesis/engine/solvers/sf_solver.py:8-52]()`

---

## 1. Material Point Method (MPM)

The `MPMSolver` `[genesis/engine/solvers/mpm_solver.py:28-28]()` implements a hybrid Lagrangian-Eulerian framework suited for large deformation phenomena such as hyperelastic solids, granular materials, snow, and multi-phase fluids.

### Key Implementation Details
- **Grid and Particle State Initialization:** Particles maintain dynamic states including position (`pos`), velocity (`vel`), affine velocity field (`C`), deformation gradient (`F`), and SVD components (`U`, `V`, `S`) `[genesis/engine/solvers/mpm_solver.py:85-96]()`. The background Eulerian grid tracks mass and momentum (`vel_in`, `vel_out`) `[genesis/engine/solvers/mpm_solver.py:130-134]()`.
- **P2G and G2P Transfers:** Momentum and mass are transferred between particles and grid nodes during Particle-to-Grid (P2G) and Grid-to-Particle (G2P) phases. The grid state arrays are sized according to local substeps `[genesis/engine/solvers/mpm_solver.py:137-139]()`.
- **Sparse Reset Optimization:** In forward-only execution modes, a sparse bookkeeping mechanism clears only the grid cells touched during P2G, minimizing unnecessary overhead across batched environments `[genesis/engine/solvers/mpm_solver.py:141-149]()`.
- **Constitutive Models & Actuation:** Muscle groups and active stresses are supported through dedicated fields like `actu` and `muscle_direction` `[genesis/engine/solvers/mpm_solver.py:102-110]()`.

### MPM Execution Pipeline

```mermaid
sequenceDiagram
    participant P as Particles (particles)
    participant G as Grid (grid)
    Note over P,G: Substep Initiation
    P->>G: P2G Transfer (Mass & Momentum)
    Note over G: Boundary Conditions & External Forces
    G->>P: G2P Transfer (Velocity & Position Update)
    Note over P: Stress Update & SVD Decomposition (F, U, V, S)
```
Sources: `[genesis/engine/solvers/mpm_solver.py:83-149]()`

---

## 2. Finite Element Method (FEM)

The `FEMSolver` `[genesis/engine/solvers/fem_solver.py:25-26]()` provides high-fidelity volumetric elasticity and cloth simulation using tetrahedral or triangular simplicial elements.

### Implicit Newton-CG Solver
When `_use_implicit_solver` is active, the solver resolves non-linear equilibrium equations using an iterative Newton-Raphson scheme paired with Preconditioned Conjugate Gradient (PCG):
- **Newton Iterations:** Controlled by `_n_newton_iterations` and `_newton_dx_threshold` `[genesis/engine/solvers/fem_solver.py:38-40]()`.
- **Linear Solver (PCG):** Solves the Hessian system using preconditioned residuals tracked in `pcg_state` `[genesis/engine/solvers/fem_solver.py:74-84]()`.
- **Line Search:** Enforces sufficient energy decrease per iteration using parameters like `_linesearch_c` and `_linesearch_tau` `[genesis/engine/solvers/fem_solver.py:43-45]()`.

### Volumetric and Surface Representation
- **Tetrahedralization & Mesh Processing:** Meshes are tetrahedralized into elements defined by vertex indices (`el2v`), Lamé parameters (`mu`, `lam`), rest volumes (`V`), and inverse deformation gradient matrices (`B`) `[genesis/engine/entities/fem_entity.py:120-193]()`, `[genesis/utils/element.py:9-22]()`.
- **Rigid-Deformable Coupling:** `FEMEntity` instances interact with rigid structures through coupler modules like `SAPCoupler` `[genesis/engine/entities/fem_entity.py:15-15]()`.

Sources: `[genesis/engine/solvers/fem_solver.py:25-176]`, `[genesis/engine/entities/fem_entity.py:120-193]()`, `[genesis/utils/element.py:9-22]()`

---

## 3. Position Based Dynamics (PBD)

The `PBDSolver` `[genesis/engine/solvers/pbd_solver.py:28-29]()` handles geometric constraints for multi-type entities including cloth (`CLOTH`), elastic solids (`ELASTIC`), and liquids (`LIQUID`) `[genesis/engine/solvers/pbd_solver.py:35-39]()`.

### Constraints and Solvers
- **Stretch/Distance Constraints:** Managed via `edges_info` maintaining rest lengths and compliance parameters `[genesis/engine/solvers/pbd_solver.py:168-176]()`.
- **Bending and Volume Constraints:** Higher-order bending and volumetric constraints are solved iteratively based on configuration limits (`_max_stretch_solver_iterations`, `_max_volume_solver_iterations`) `[genesis/engine/solvers/pbd_solver.py:48-52]()`.
- **Spatial Hashing & Reordering:** Employs a `SpatialHasher` and reordered particle structures (`particles_reordered`) for efficient neighbor lookups during density and viscosity projections `[genesis/engine/solvers/pbd_solver.py:81-86]`, `[genesis/engine/solvers/pbd_solver.py:155-163]()`.

Sources: `[genesis/engine/solvers/pbd_solver.py:28-179]()`

---

## 4. Smoothed Particle Hydrodynamics (SPH)

The `SPHSolver` `[genesis/engine/solvers/sph_solver.py:19-20]()` implements Lagrangian particle-based fluid dynamics.

### Pressure Solvers and Kernels
- **WCSPH and DFSPH:** Supports Weakly Compressible SPH and Divergence-Free SPH (`_pressure_solver`), maintaining density invariants and low compressibility via `dfsph_factor` `[genesis/engine/solvers/sph_solver.py:30-38]`, `[genesis/engine/solvers/sph_solver.py:70-73]()`.
- **Timestep Stability:** Automatically computes stable time increments based on support radius and dynamic viscosity (`mu`) to prevent instability `[genesis/engine/solvers/sph_solver.py:147-158]()`.

Sources: `[genesis/engine/solvers/sph_solver.py:19-122]()`

---

## 5. Stable Fluids (SF)

The `SFSolver` `[genesis/engine/solvers/sf_solver.py:8-9]()` provides Eulerian grid-based simulation for gaseous phenomena and smoke.

### Core Mechanics
- **Grid Fields:** Stores velocity (`v`), intermediate velocity (`v_tmp`), divergence (`div`), pressure (`p`), and jet-driven concentration quantities (`q`) in `self.grid` `[genesis/engine/solvers/sf_solver.py:38-46]()`.
- **Pressure Projection:** Implements a Jacobi iterative solver (`pressure_jacobi`) combined with divergence computation and gradient subtraction to enforce incompressibility `[genesis/engine/solvers/sf_solver.py:91-182]()`.

Sources: `[genesis/engine/solvers/sf_solver.py:8-182]()`

---

# Page: Tool Solver & Differentiable Simulation

# Tool Solver & Differentiable Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/locomotion/backflip/double.pt](examples/locomotion/backflip/double.pt)
- [examples/locomotion/backflip/readme.md](examples/locomotion/backflip/readme.md)
- [examples/locomotion/backflip/single.pt](examples/locomotion/backflip/single.pt)
- [examples/locomotion/go2_backflip.py](examples/locomotion/go2_backflip.py)
- [genesis/engine/solvers/tool_solver.py](genesis/engine/solvers/tool_solver.py)
- [genesis/grad/creation_ops.py](genesis/grad/creation_ops.py)
- [tests/grad/test_rigid_dynamics.py](tests/grad/test_rigid_dynamics.py)
- [tests/grad/test_rigid_optim.py](tests/grad/test_rigid_optim.py)

</details>



The purpose and scope of this page cover the `ToolSolver` implementation for kinematically-controlled mesh tools used in differentiable manipulation tasks, alongside the custom autograd type (`gs.Tensor`), the `gs.grad` module, adjoint methods, and end-to-end gradient flow across Genesis simulations [genesis/engine/solvers/tool_solver.py:19-24]().

---

## Tool Solver Architecture

The **ToolSolver** is a specialized solver designed for kinematically-controlled mesh tools used in differentiable manipulation tasks. It provides a mechanism for one-way differentiable coupling, allowing gradients to flow from non-rigid solvers (like MPM or PBD) back to the control inputs of a tool [genesis/engine/solvers/tool_solver.py:19-24]().

The `ToolSolver` manages `ToolEntity` objects, which represent rigid meshes that follow prescribed kinematic trajectories [genesis/engine/solvers/tool_solver.py:53-66](). Unlike the `RigidSolver`, which handles full multi-body dynamics and articulated constraints, the `ToolSolver` is optimized for cases where the tool's motion is the independent variable in a gradient-based optimization loop.

### Implementation and Lifecycle
The solver follows the standard Genesis `BaseSolver` interface via `TimeBasedMixin` and `Solver`, focusing on state synchronization, input processing, and gradient collection [genesis/engine/solvers/tool_solver.py:18-24]().

| Method | Role |
| :--- | :--- |
| `build()` | Initializes all managed `ToolEntity` instances [genesis/engine/solvers/tool_solver.py:41-45](). |
| `substep_pre_coupling()` | Updates tool states prior to coupling interactions [genesis/engine/solvers/tool_solver.py:95-97](). |
| `substep_post_coupling()` | Finalizes tool state after coupling interactions [genesis/engine/solvers/tool_solver.py:103-105](). |
| `pbd_collide()` | Handles geometric collision queries for particle/PBD entities [genesis/engine/solvers/tool_solver.py:131-135](). |
| `collect_output_grads()` | Aggregates gradients from downstream queried states for backpropagation [genesis/engine/solvers/tool_solver.py:115-121](). |
| `process_input()` / `process_input_grad()` | Handles input state processing and gradient propagation in backward passes [genesis/engine/solvers/tool_solver.py:87-93](). |

### Tool Solver Data Flow
The following diagram illustrates how natural language tool specifications and mesh assets map to code entities within the `ToolSolver` framework.

Title: Tool Solver Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Tool Command Velocity or Position"]
        B["Mesh Geometry Asset"]
    end

    subgraph "Code Entity Space"
        C["gs.engine.materials.Tool"]
        D["gs.engine.entities.tool_entity.tool_entity.ToolEntity"]
        E["gs.engine.solvers.tool_solver.ToolSolver"]
        F["gs.engine.states.solvers.ToolSolverState"]
    end

    A --> D
    B --> C
    C --> D
    D --> E
    E --> F
    F -- "Queried" --> H["SimState"]
```
Sources: [genesis/engine/solvers/tool_solver.py:19-79](), [genesis/engine/solvers/tool_solver.py:131-135]()

---

## Differentiable Simulation & Autograd

Genesis achieves end-to-end differentiability through a custom autograd system built on top of `gs.Tensor` and the `gs.grad` module, utilizing adjoint methods to backpropagate gradients through physics substeps.

### gs.Tensor and gs.grad
The `gs.Tensor` class is the primary data structure for differentiable variables, wrapping PyTorch tensors while tracking its associated `gs.Scene` to facilitate gradient flow back into the simulator [genesis/grad/creation_ops.py:10-80]().

The `gs.grad` module provides creation ops wrapped via `torch_op_wrapper` (such as `gs.tensor`, `gs.zeros`, `gs.ones`, `gs.rand`) that mirror PyTorch factories while ensuring tensors are allocated on `gs.device` and correctly registered with the Genesis scene [genesis/grad/creation_ops.py:11-86](). The helper `from_torch()` converts standard PyTorch tensors into Genesis leaf tensors with appropriate gradient detachment rules [genesis/grad/creation_ops.py:89-110]().

### Gradient Flow Pipeline
The simulation maintains state checkpoints when `requires_grad=True` is enabled in simulation options [tests/grad/test_rigid_optim.py:93-97](). When backward differentiation is invoked, solvers execute their respective backward passes in reverse chronological order.

Title: Differentiable Simulation Gradient Flow
```mermaid
graph LR
    subgraph "Forward Pass"
        F1["gs.Scene.step"] --> F2["ToolSolver.substep_pre_coupling"]
        F2 --> F3["ToolSolver.substep_post_coupling"]
    end

    subgraph "Backward Pass Adjoint"
        B1["gs.Tensor.backward"] --> B2["gs.Scene._backward"]
        B2 --> B3["ToolSolver.substep_post_coupling_grad"]
        B3 --> B4["ToolSolver.substep_pre_coupling_grad"]
        B4 --> B5["ToolSolver.process_input_grad"]
    end

    F1 -. "State Checkpointing" .-> B2
```
Sources: [genesis/engine/solvers/tool_solver.py:87-110](), [genesis/grad/creation_ops.py:58-110](), [tests/grad/test_rigid_optim.py:93-97]()

---

## Rigid Body Differentiation & Optimization

Genesis supports full differentiability for articulated rigid bodies, constraints, and optimization workflows (such as trajectory recovery and goal pose optimization).

### Optimization and Parameter Fitting
Gradient flow through rigid solvers enables optimization tasks like recovering reference trajectories by optimizing initial velocities or per-step control forces [tests/grad/test_rigid_optim.py:16-56](). Through iterative optimization loops using libraries like `torch.optim.Adam`, parameters are adjusted to minimize state divergence against target trajectories [tests/grad/test_rigid_optim.py:59-76]().

Title: Rigid Dynamics Gradient Entities
```mermaid
graph TD
    subgraph "Dynamics Concepts"
        A["Reference Trajectory Recovery"]
        B["Goal Pose Optimization"]
        C["Control Force Gradients"]
    end

    subgraph "Code Entity Space"
        D["tests.grad.test_rigid_optim.test_reference_trajectory_recovery_converges"]
        E["tests.grad.test_rigid_optim.test_goal_pose_optimization_converges"]
        F["genesis.engine.solvers.rigid_solver.RigidSolver"]
    end

    A --> D
    B --> E
    C --> F
    D --> F
    E --> F
```
Sources: [tests/grad/test_rigid_optim.py:16-135]()

### Tensor Interoperability Summary
Genesis provides seamless conversion utilities between Genesis tensors, PyTorch tensors, and NumPy arrays while managing gradient requirements and device placement.

| Code Entity | File Reference | Role |
| :--- | :--- | :--- |
| `gs.Tensor` | [genesis/grad/creation_ops.py:9-10]() | Custom autograd tensor representation linked with Genesis scenes. |
| `from_torch` | [genesis/grad/creation_ops.py:89-110]() | Converts PyTorch tensors into Genesis leaf tensors with detachment/grad options. |
| `ToolSolver.collect_output_grads` | [genesis/engine/solvers/tool_solver.py:115-121]() | Collects gradients from downstream queried states in the tool solver. |
| `ToolSolver.pbd_collide` | [genesis/engine/solvers/tool_solver.py:131-135]() | Handles collision queries for PBD entities interacting with tool meshes. |

Sources: [genesis/engine/solvers/tool_solver.py:87-135](), [genesis/grad/creation_ops.py:10-113](), [tests/grad/test_rigid_optim.py:16-135]()

---

# Page: Entities

# Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/base_entity.py](genesis/engine/entities/base_entity.py)
- [genesis/engine/entities/emitter.py](genesis/engine/entities/emitter.py)
- [genesis/engine/entities/mpm_entity.py](genesis/engine/entities/mpm_entity.py)
- [genesis/engine/entities/particle_entity.py](genesis/engine/entities/particle_entity.py)
- [genesis/engine/entities/pbd_entity.py](genesis/engine/entities/pbd_entity.py)
- [genesis/engine/entities/rigid_entity/rigid_entity.py](genesis/engine/entities/rigid_entity/rigid_entity.py)
- [genesis/engine/entities/rigid_entity/rigid_geom.py](genesis/engine/entities/rigid_entity/rigid_geom.py)
- [genesis/engine/entities/rigid_entity/rigid_link.py](genesis/engine/entities/rigid_entity/rigid_link.py)
- [genesis/engine/entities/sph_entity.py](genesis/engine/entities/sph_entity.py)
- [genesis/engine/mesh.py](genesis/engine/mesh.py)
- [genesis/options/morphs.py](genesis/options/morphs.py)
- [genesis/styles.py](genesis/styles.py)
- [genesis/utils/mesh.py](genesis/utils/mesh.py)

</details>



In Genesis, an **Entity** is the primary abstraction for any physical object within a `gs.Scene`. Entities serve as the bridge between high-level user definitions (like URDF files or mesh geometries) and the low-level physics solvers (Rigid, MPM, SPH, PBD, etc.) that simulate them.

## Entity Architecture Overview

The simulation lifecycle begins when a user calls `scene.add_entity()`. This method takes a `Morph` (defining geometry/structure) and a `Material` (defining physical properties) to instantiate a specific subclass of `Entity`. Each entity is assigned a unique `uid` and an index `idx` within the scene [genesis/engine/entities/base_entity.py:32-55]().

### Mapping Entities to Solvers
The choice of `Material` and `Morph` typically determines which solver will manage the entity's physics. The `Entity` base class maintains a reference to its assigned `solver` [genesis/engine/entities/base_entity.py:51-51]().

| Entity Category | Base Class | Primary Solvers | Typical Use Cases |
| :--- | :--- | :--- | :--- |
| **Rigid/Kinematic** | `KinematicEntity` | `RigidSolver`, `KinematicSolver` | Robots, props, static terrain, kinematic tools. |
| **Particle-based** | `ParticleEntity` | `MPMSolver`, `SPHSolver`, `PBDSolver` | Deformable objects, liquids, cloth, sand, snow. |
| **Specialized** | `FEMEntity`, `ToolEntity` | `FEMSolver`, `ToolSolver` | Volumetric elastic bodies, differentiable tools. |

### System Data Flow
The following diagram illustrates how user-defined assets are transformed into code entities and distributed to the appropriate simulation backends.

**Asset to Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language / Asset Space"
        A[""robot.urdf""]
        B[""water.obj""]
        C[""cloth.mesh""]
    end

    subgraph "Code Entity Space (genesis/engine/entities/)"
        RE["RigidEntity (rigid_entity.py)"]
        PE["MPMEntity (mpm_entity.py)"]
        PBD["PBD2DEntity (pbd_entity.py)"]
    end

    subgraph "Solver Space (genesis/engine/solvers/)"
        RS["RigidSolver (rigid_solver.py)"]
        MS["MPMSolver (mpm_solver.py)"]
        PS["PBDSolver (pbd_solver.py)"]
    end

    A -- "gs.morphs.URDF" --> RE
    B -- "gs.materials.Liquid" --> PE
    C -- "gs.materials.PBD.Cloth" --> PBD

    RE -- "add_entity()" --> RS
    PE -- "add_entity()" --> MS
    PBD -- "add_entity()" --> PS
```
Sources: [genesis/engine/entities/base_entity.py:27-56](), [genesis/engine/entities/rigid_entity/rigid_entity.py:70-92](), [genesis/engine/entities/mpm_entity.py:24-83](), [genesis/engine/entities/particle_entity.py:34-79]()

---

## Rigid & Kinematic Entities

`KinematicEntity` is the base class for articulated rigid-body systems, handling morphology, Forward Kinematics (FK), and Jacobians [genesis/engine/entities/rigid_entity/rigid_entity.py:70-92](). `RigidEntity` subclasses it to enable full dynamics.

- **Loading**: Supports URDF, MJCF, and other articulated formats through description parsing.
- **Data Model**: Managed through a hierarchy of `KinematicLink`/`RigidLink`, `RigidJoint`, and `RigidGeom` [genesis/engine/entities/rigid_entity/rigid_link.py:23-44](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-52]().
- **Inertia**: Computes mass properties from geometry or parses them from asset files [genesis/engine/entities/rigid_entity/rigid_link.py:23-45]().
- **Actuation**: Provides methods for PD control and force/velocity commands [genesis/engine/entities/rigid_entity/rigid_entity.py:112-125]().

For details, see [Rigid & Kinematic Entities](#4.1).

**Rigid Data Hierarchy**
```mermaid
graph BT
    subgraph "Entity Components (genesis/engine/entities/rigid_entity/)"
        RJ["RigidJoint"]
        RG["RigidGeom"]
        RL["RigidLink"]
    end

    subgraph "Top Level"
        RE["RigidEntity"]
    end

    RG --> RL
    RJ --> RL
    RL --> RE
```
Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:70-92](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-44](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-52]()

---

## Particle-Based Entities

Genesis uses a `ParticleEntity` base class for entities simulated by MPM, SPH, and PBD solvers [genesis/engine/entities/particle_entity.py:34-79]().

- **Sampling**: Supports multiple strategies including `regular`, `random`, and `pbs` (Poisson Disk Sampling) [genesis/engine/entities/particle_entity.py:149-175]().
- **MPMEntity**: Tracks deformation gradients and supports muscle actuation modes [genesis/engine/entities/mpm_entity.py:24-95]().
- **SPHEntity**: Optimized for fluids, tracking density and pressure [genesis/engine/entities/sph_entity.py:10-40]().
- **PBD Entities**: Specialized classes like `PBDBaseEntity` for cloth and elastic bodies [genesis/engine/entities/pbd_entity.py:11-15]().
- **Rendering**: Implements mesh skinning to visualize particle deformations on a surface mesh [genesis/engine/entities/particle_entity.py:84-91]().

For details, see [Particle-Based Entities (MPM, SPH, PBD)](#4.2).

Sources: [genesis/engine/entities/particle_entity.py:34-116](), [genesis/engine/entities/mpm_entity.py:24-95](), [genesis/engine/entities/sph_entity.py:10-40](), [genesis/engine/entities/pbd_entity.py:11-47]()

---

## Specialized Entities

Genesis supports several specialized entity types for specific simulation requirements:

- **FEMEntity**: Used for high-fidelity volumetric elastic simulation.
- **ToolEntity**: A specialized entity for differentiable manipulation, allowing gradients to flow through mesh kinematics.
- **DroneEntity**: A rigid entity extension with propeller thrust and torque models.
- **HybridEntity**: Designed for rigid-soft coupling, such as a rigid skeleton driving a soft MPM body.
- **Emitter**: A specialized object for dynamic particle generation during simulation [genesis/engine/entities/emitter.py:10-28]().

For details, see [Specialized Entities (FEM, Hybrid, Drone, Tool, Avatar)](#4.3).

Sources: [genesis/engine/entities/emitter.py:10-28](), [genesis/options/morphs.py:50-68]()

---

## Entity State & Lifecycle

The `Entity` lifecycle is tightly coupled with the `Scene` and `Solver` build process.

1.  **Morphing**: Geometries are defined using `gs.options.morphs`, which handle scale, initial pose, and coordinate transforms [genesis/options/morphs.py:70-128]().
2.  **Building**: During `scene.build()`, entities are added to their respective solvers where their fields (particles, links, geoms) are allocated [genesis/engine/entities/base_entity.py:119-121](), [genesis/engine/entities/particle_entity.py:182-187]().
3.  **State Querying**: Entities provide high-level APIs to query their current state (position, velocity, etc.) from the underlying solver's data-oriented fields [genesis/engine/entities/rigid_entity/rigid_link.py:104-160](), [genesis/engine/entities/sph_entity.py:122-138]().

Sources: [genesis/engine/entities/base_entity.py:32-72](), [genesis/engine/entities/particle_entity.py:34-116](), [genesis/options/morphs.py:70-128]()

---

# Page: Rigid & Kinematic Entities

# Rigid & Kinematic Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/rigid_entity/drone_entity.py](genesis/engine/entities/rigid_entity/drone_entity.py)
- [genesis/engine/entities/rigid_entity/inertial.py](genesis/engine/entities/rigid_entity/inertial.py)
- [genesis/engine/entities/rigid_entity/rigid_entity.py](genesis/engine/entities/rigid_entity/rigid_entity.py)
- [genesis/engine/entities/rigid_entity/rigid_geom.py](genesis/engine/entities/rigid_entity/rigid_geom.py)
- [genesis/engine/entities/rigid_entity/rigid_joint.py](genesis/engine/entities/rigid_entity/rigid_joint.py)
- [genesis/engine/entities/rigid_entity/rigid_link.py](genesis/engine/entities/rigid_entity/rigid_link.py)
- [genesis/engine/mesh.py](genesis/engine/mesh.py)
- [genesis/options/morphs.py](genesis/options/morphs.py)
- [genesis/options/solvers.py](genesis/options/solvers.py)
- [genesis/utils/mesh.py](genesis/utils/mesh.py)
- [genesis/utils/path_planning.py](genesis/utils/path_planning.py)
- [tests/grad/test_grad_tape.py](tests/grad/test_grad_tape.py)
- [tests/grad/test_rigid_collision.py](tests/grad/test_rigid_collision.py)
- [tests/rigid/test_api.py](tests/rigid/test_api.py)
- [tests/rigid/test_kinematics.py](tests/rigid/test_kinematics.py)

</details>



Purpose: RigidEntity and KinematicEntity: loading from URDF/MJCF, kinematic tree, FK/IK, state setters, actuator modeling, heterogeneous morphs, and the RigidLink/RigidGeom/RigidJoint data model.

Rigid and kinematic entities represent articulated systems in Genesis. While `KinematicEntity` provides the base for motion-only objects (visualization or kinematic scripts) [genesis/engine/entities/rigid_entity/rigid_entity.py:70-76](), `RigidEntity` extends this to full physics simulation using Articulated Body Dynamics (ABD). These entities are composed of a hierarchy of links, joints, and geometries, and support complex features like heterogeneous morphing for parallel environments.

## Entity Hierarchy & Data Model

The data model follows a tree-based structure where an entity is the root container for links, joints, and collision/visual geometries.

### Data Model Overview
| Component | Class | Role |
| :--- | :--- | :--- |
| **Entity** | `RigidEntity` / `KinematicEntity` | High-level handle for the articulated system [genesis/engine/entities/rigid_entity/rigid_entity.py:70-76](). |
| **Link** | `RigidLink` / `KinematicLink` | A single rigid body within the hierarchy. Stores inertial properties [genesis/engine/entities/rigid_entity/rigid_link.py:23-27](). |
| **Joint** | `RigidJoint` | Connects a link to its parent, defining degrees of freedom (DoFs) [genesis/engine/entities/rigid_entity/rigid_joint.py:12-16](). |
| **Geom** | `RigidGeom` | Collision primitive or mesh attached to a link [genesis/engine/entities/rigid_entity/rigid_geom.py:29-33](). |
| **Equality** | `RigidEquality` | Defines constraints between links or joints (e.g., weld, mimic) [genesis/engine/entities/rigid_entity/rigid_equality.py:5-8](). |

### System Mapping: Data Model to Code
The following diagram bridges the logical articulated structure to the internal Genesis implementation.

"Articulated System Architecture Mapping"
```mermaid
graph TD
    subgraph "Natural Language Space"
        Robot["Robot / Articulated System"]
        Bone["Bone / Link"]
        Articulation["Articulation / Joint"]
        Collision["Collision Shape"]
    end

    subgraph "Code Entity Space"
        RE["RigidEntity (rigid_entity.py)"]
        RL["RigidLink (rigid_link.py)"]
        RJ["RigidJoint (rigid_joint.py)"]
        RG["RigidGeom (rigid_geom.py)"]
        State["RigidEntityState (states/entities.py)"]
    end

    Robot --> RE
    Bone --> RL
    Articulation --> RJ
    Collision --> RG

    RE -- "owns" --> RL
    RL -- "connected by" --> RJ
    RL -- "contains" --> RG
    RE -- "state tracked by" --> State
```
Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:70-89](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-45](), [genesis/engine/entities/rigid_entity/rigid_joint.py:12-27](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-52](), [genesis/engine/states/entities.py]()

## Asset Loading (URDF & MJCF)

Genesis supports loading entities from standard formats. The loading process involves parsing the kinematic tree and initializing links and joints.

- **URDF**: Parsed via `urdfpy`. Genesis performs link ordering (depth-first) to ensure subtrees occupy contiguous index ranges, which is critical for mass-matrix factorization. Fixed links can be merged to optimize simulation.
- **MJCF**: Processed through a MuJoCo-compatible bridge. It handles recursive includes and rewrites asset paths to ensure consistency. It also manages default solver parameters like `solref`.
- **Heterogeneous Morphs**: If `morph_heterogeneous` is provided, Genesis allows parallel environments to have different variants of the same entity [genesis/engine/entities/rigid_entity/rigid_entity.py:84-88](). Variants must share the same topology (link/joint count).

### Inertial Computation
If inertial properties are missing in the asset, Genesis computes them analytically for primitives (Box, Sphere, Capsule, etc.) or using `trimesh` for meshes. Total link inertia is composed from multiple geometries using the parallel axis theorem.

Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:84-88](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-45](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-52]()

## Kinematics: FK & IK

The `KinematicEntity` provides the foundation for Forward Kinematics (FK) and Inverse Kinematics (IK).

### Forward Kinematics (FK)
FK computes the world-space pose of every link based on the joint positions (`qpos`). Users can set positions using `set_pos` or `set_dofs_position`. These methods are often `@tracked` to allow for differentiable simulation and gradient flow via the argument tracking wrapper [genesis/engine/entities/rigid_entity/rigid_entity.py:37-67]().

### Inverse Kinematics (IK)
Genesis implements IK to find joint configurations that satisfy target end-effector poses. The solver calculates the necessary `qpos` changes to reach a position and quaternion goal. Joint-level queries like `get_anchor_pos` and `get_anchor_axis` assist in identifying transformation targets in the world frame [genesis/engine/entities/rigid_entity/rigid_joint.py:67-86]().

Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:37-67](), [genesis/engine/entities/rigid_entity/rigid_joint.py:67-86]()

## Actuator Modeling & Control

Rigid entities support various control modes through their joints. Actuators are modeled with parameters like `stiffness` (Kp), `damping` (Kd), and solver parameters [genesis/engine/entities/rigid_entity/rigid_joint.py:87-102]().

### Control Modes
Genesis tracks specific keys for control commands:
- **Position Control**: `control_dofs_position` [genesis/engine/entities/rigid_entity/rigid_entity.py:118]()
- **Velocity Control**: `control_dofs_velocity` [genesis/engine/entities/rigid_entity/rigid_entity.py:117]()
- **Force Control**: `control_dofs_force` [genesis/engine/entities/rigid_entity/rigid_entity.py:116]()

These commands are gathered into per-link/per-dof tensors during the simulation build phase.

Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:112-120](), [genesis/engine/entities/rigid_entity/rigid_joint.py:87-102]()

## Data Flow: Morph to Solver

The following diagram illustrates how a high-level `Morph` is transformed into a simulated `RigidEntity` within a `RigidSolver`.

"Morph to RigidEntity Data Flow"
```mermaid
sequenceDiagram
    participant User as User Code
    participant Morph as gs.morphs.URDF/MJCF
    participant RE as RigidEntity
    participant Link as RigidLink
    participant Solver as RigidSolver

    User->>RE: Scene.add_entity(morph)
    RE->>RE: _load_model()
    RE->>RE: parse asset (urdf.py / mjcf.py)
    RE->>Link: Create Links & Joints
    Link->>Link: compose_inertial_properties()
    RE->>RE: build()
    RE->>Solver: Register link/joint starts
    Solver->>Solver: kernel_step()
    Solver-->>RE: Update RigidEntityState
```
Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:70-110](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-45]()

## Summary of Key Classes

| Class | Purpose | Key Data / Logic |
| :--- | :--- | :--- |
| `RigidEntity` | Articulated body physics handle. | Manages link/joint offsets and control targets [genesis/engine/entities/rigid_entity/rigid_entity.py:70-125](). |
| `RigidLink` | Physical link properties. | Composes mass and inertia from child geoms [genesis/engine/entities/rigid_entity/rigid_link.py:23-45](). |
| `RigidJoint` | Articulation constraints. | Stores PD gains, limits, and solver parameters [genesis/engine/entities/rigid_entity/rigid_joint.py:12-102](). |
| `RigidGeom` | Collision geometry. | Manages SDF generation and active environment masking [genesis/engine/entities/rigid_entity/rigid_geom.py:29-70](). |

Sources: [genesis/engine/entities/rigid_entity/rigid_entity.py:70-125](), [genesis/engine/entities/rigid_entity/rigid_link.py:23-45](), [genesis/engine/entities/rigid_entity/rigid_joint.py:12-102](), [genesis/engine/entities/rigid_entity/rigid_geom.py:29-70]()

---

# Page: Particle-Based Entities (MPM, SPH, PBD)

# Particle-Based Entities (MPM, SPH, PBD)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/base_entity.py](genesis/engine/entities/base_entity.py)
- [genesis/engine/entities/emitter.py](genesis/engine/entities/emitter.py)
- [genesis/engine/entities/mpm_entity.py](genesis/engine/entities/mpm_entity.py)
- [genesis/engine/entities/particle_entity.py](genesis/engine/entities/particle_entity.py)
- [genesis/engine/entities/pbd_entity.py](genesis/engine/entities/pbd_entity.py)
- [genesis/engine/entities/sph_entity.py](genesis/engine/entities/sph_entity.py)
- [genesis/styles.py](genesis/styles.py)
- [genesis/utils/element.py](genesis/utils/element.py)
- [genesis/utils/particle.py](genesis/utils/particle.py)

</details>



Particle-based entities in Genesis represent non-rigid objects—such as fluids, granular materials, and deformable bodies—using a Lagrangian particle representation. These entities are managed by the `ParticleEntity` base class and specialized into solver-specific implementations for MPM, SPH, and PBD.

---

## ParticleEntity Base Class & Mapping Architecture

The `ParticleEntity` class serves as the foundational abstraction for any entity simulated via particles [genesis/engine/entities/particle_entity.py:34-62](). It handles the mapping between an entity's local particle indices and the solver's global particle buffer, manages sampling strategies, and coordinates mesh skinning for visualization.

### Key Attributes
- `_particle_start`: The global index offset for this entity's particles within the solver's data structures [genesis/engine/entities/particle_entity.py:82]().
- `_n_particles`: Total number of particles sampled for this entity.
- `_vvert_start` / `_vface_start`: Offsets for visual vertices and faces used in skinning-based rendering [genesis/engine/entities/particle_entity.py:86-87]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["'A soft rubber ball'"]
        B["'Water from a tap'"]
    end

    subgraph "Code Entity Space (ParticleEntity)"
        Morph["gs.options.morphs.Mesh"]
        Material["gs.materials.MPM.Elastic"]
        Entity["MPMEntity"]
        Sampler["pu.trimesh_to_particles_simple"]
    end

    subgraph "Solver Space (Data Oriented)"
        Solver["MPMSolver"]
        Buffer["Solver.particles (qd.data_oriented)"]
        Idx["particle_start (Global Offset)"]
    end

    A --> Morph
    Morph --> Sampler
    Sampler --> Entity
    Material --> Entity
    Entity --> Idx
    Idx --> Buffer
    Solver --> Buffer
```
*Figure 4.2.1: Particle Entity Mapping Architecture linking natural language descriptors to data-oriented solver buffers.*

Sources: [genesis/engine/entities/particle_entity.py:30-111](), [genesis/utils/particle.py:48-82]().

---

## Particle Sampling Strategies

Genesis provides several strategies for converting geometric volumes (`Morph` objects) into discrete particles via `init_sampler()` and utility functions [genesis/engine/entities/particle_entity.py:149-175]().

| Sampler | Description | File Reference |
| :--- | :--- | :--- |
| `regular` | Samples particles on a regular grid within the signed distance field (SDF) of the mesh. | [genesis/utils/particle.py:47-51]() |
| `random` | Randomly distributes particles within the mesh volume using the global random generator. | [genesis/utils/particle.py:47-51]() |
| `pbs` | Physics-based sampler (Kugelstadt et al. 2021) for high-quality, uniform particle distribution. | [genesis/utils/particle.py:81-86]() |

The `pbs` sampler is supported on Linux x86 platforms and uses an external `VolumeSampling` binary to generate high-resolution particle lattices [genesis/utils/particle.py:89-91]().

Sources: [genesis/utils/particle.py:47-190](), [genesis/engine/entities/particle_entity.py:145-171]().

---

## MPMEntity (Moving Least Squares MPM)

`MPMEntity` handles continuum mechanics simulations [genesis/engine/entities/mpm_entity.py:24-50](). It tracks the deformation gradient `F`, its SVD components (`U, S, V`), and supports specialized materials like `MPM.Muscle` [genesis/engine/entities/mpm_entity.py:91-95]().

### Deformation and Actuation
MPM entities maintain history-dependent state variables in the solver buffers. For muscle materials, an `actu` (actuation) field scales stress along fiber directions [genesis/engine/entities/mpm_entity.py:91-95](). When initialized from a `MeshSet`, particles are automatically grouped by sub-mesh identifiers [genesis/engine/entities/mpm_entity.py:98-99]().

Sources: [genesis/engine/entities/mpm_entity.py:24-111](), [genesis/engine/solvers/mpm_solver.py:81-126]().

---

## SPHEntity (Smoothed Particle Hydrodynamics)

`SPHEntity` is designed for fluid simulations where particles directly represent the fluid volume [genesis/engine/entities/sph_entity.py:10-39]().

### Initialization
The entity passes material properties such as `rho` (rest density), `stiffness`, `exponent`, `mu` (viscosity), and `gamma` directly to the SPH solver's particle insertion kernel [genesis/engine/entities/sph_entity.py:68-80](). Visual skinning is disabled by default (`need_skinning=False`) as fluid rendering is handled via particle splatting or surface reconstruction [genesis/engine/entities/sph_entity.py:38]().

Sources: [genesis/engine/entities/sph_entity.py:10-39](), [genesis/engine/solvers/sph_solver.py:62-120]().

---

## PBD Entities (Position Based Dynamics)

Position-Based Dynamics entities inherit from `PBDBaseEntity` and are categorized by their internal connectivity [genesis/engine/entities/pbd_entity.py:11-14]().

### Connectivity Types
- **PBDFreeParticleEntity**: Independent particles without fixed element topology (e.g., granular material).
- **PBD2DEntity (Cloth)**: Particles connected in a 2D manifold defined by triangle faces (`vfaces_indices`) [genesis/engine/entities/pbd_entity.py:38-46]().
- **PBD3DEntity (Elastic)**: Particles connected in a 3D volumetric tetrahedral mesh [genesis/engine/entities/pbd_entity.py:153-156]().

### Coupling and Constraints
PBD entities support attaching particles to rigid bodies via `fix_particles_to_link()`, which invokes the simulation coupler to bind local particle indices to a `RigidLink` coordinate frame [genesis/engine/entities/pbd_entity.py:97-103](). UV coordinates and face buffers are synchronized for textured rendering [genesis/engine/entities/pbd_entity.py:20-46]().

Sources: [genesis/engine/entities/pbd_entity.py:11-143](), [genesis/engine/solvers/pbd_solver.py:115-164]().

---

## Mesh Skinning

For deformable entities (MPM, PBD) that require a smooth visual surface over discrete Lagrangian particles, Genesis implements a skinning pipeline:

1. **Support Computation**: During initialization, visual vertices (`vverts`) find their nearest neighboring particles within the entity [genesis/engine/entities/particle_entity.py:191-196]().
2. **Weight Assignment**: Skinning weights are computed based on inverse distance kernels relative to these support particles [genesis/engine/entities/particle_entity.py:203-207]().
3. **Deformation Update**: At each substep, visual vertex coordinates are interpolated from the current particle positions using the precomputed weights.

Sources: [genesis/engine/entities/particle_entity.py:191-215]().

---

## Emitter: Dynamic Particle Generation

The `Emitter` class coordinates runtime particle injection for fluid nozzles and continuous material sources [genesis/engine/entities/emitter.py:10-21]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["'A water nozzle spraying down at 1.0 m/s'"]
    end

    subgraph "Code Entity Space (Emitter)"
        Shape["droplet_shape ('circle', 'sphere', 'square')"]
        Speed["speed"]
        Emit["Emitter.emit()"]
    end

    subgraph "Solver Space"
        Sample["pu.cylinder_to_particles()"]
        SetPos["entity.set_particles_pos()"]
        SetVel["entity.set_particles_vel()"]
    end

    NL --> Shape
    Shape --> Emit
    Speed --> Emit
    Emit --> Sample
    Sample --> SetPos
    Sample --> SetVel
```
*Figure 4.2.2: Emitter pipeline translating high-level emission parameters into particle state updates.*

### Recycling Mechanism
Emitters manage particle allocation using a circular buffer index (`_next_particle`) [genesis/engine/entities/emitter.py:47](). When the emitted particle count exceeds `max_particles`, the pointer wraps around to zero, reusing pre-allocated particle slots [genesis/engine/entities/emitter.py:179-181]().

Sources: [genesis/engine/entities/emitter.py:10-182]().

---

# Page: Specialized Entities (FEM, Hybrid, Drone, Tool, Avatar)

# Specialized Entities (FEM, Hybrid, Drone, Tool, Avatar)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/hybrid_entity.py](genesis/engine/entities/hybrid_entity.py)
- [genesis/engine/entities/rigid_entity/drone_entity.py](genesis/engine/entities/rigid_entity/drone_entity.py)
- [genesis/engine/entities/rigid_entity/inertial.py](genesis/engine/entities/rigid_entity/inertial.py)
- [genesis/engine/entities/sf_entity.py](genesis/engine/entities/sf_entity.py)
- [genesis/engine/entities/tool_entity/tool_entity.py](genesis/engine/entities/tool_entity/tool_entity.py)
- [genesis/engine/materials/SF/__init__.py](genesis/engine/materials/SF/__init__.py)
- [genesis/engine/materials/SF/base.py](genesis/engine/materials/SF/base.py)
- [genesis/engine/materials/SF/smoke.py](genesis/engine/materials/SF/smoke.py)
- [genesis/engine/states/entities.py](genesis/engine/states/entities.py)
- [genesis/utils/hybrid.py](genesis/utils/hybrid.py)

</details>



This page details the specialized entity types in Genesis that extend beyond standard rigid or particle-based representations. These entities leverage specific solvers or coupling mechanisms to handle volumetric elasticity, complex rigid-soft interactions, aerodynamic propulsion models, stable fluid particles, and differentiable manipulation.

---

## FEMEntity: Volumetric Elastic Simulation

The `FEMEntity` represents deformable objects using tetrahedral elements. Unlike particle-based MPM or SPH, the Finite Element Method (FEM) in Genesis typically utilizes an implicit Newton-PCG solver for high-quality volumetric deformation.

### Data Structure and State Representation
When a mesh morph is added as an FEM entity, Genesis performs tetrahedralization to convert the surface mesh into a volume of tetrahedral elements. The dynamic state of an FEM entity is queried via `FEMEntityState`, which tracks vertex positions, velocities, and element active states [genesis/engine/states/entities.py:125-166]().

- **`elems`**: Stores the vertex indices for each tetrahedron.
- **`surface_triangles`**: Automatically extracted from the tetrahedral mesh for rendering and collision.
- **`FEM.Muscle`**: A specialized material that allows for fiber-aligned actuation, supported via `set_muscle` and `set_actuation` methods.
- **`FEMVisGeom`**: A decoupled visual geometry carrying a render mesh mapped to simulated vertices.

Sources: [genesis/engine/states/entities.py:125-166]()

---

## HybridEntity: Rigid-Soft Coupling

The `HybridEntity` encapsulates logic for initializing, coupling, and simulating a physically hybrid object composed of both rigid and soft components [genesis/engine/entities/hybrid_entity.py:30-52](). It is primarily used for skeletonization—where a soft mesh is driven by an underlying rigid skeleton—or for muscle-actuated robots.

### Coupling Logic and Initialization
Hybrid entities can be initialized via two distinct morph pathways:
1. **URDF-based (`gs.morphs.URDF`)**: Soft components are instantiated around the rigid links of a URDF [genesis/engine/entities/hybrid_entity.py:64-73]().
2. **Mesh-based (`gs.morphs.Mesh`)**: A rigid skeleton is automatically generated from a soft mesh via skeletonization utilities in `genesis.utils.hybrid` [genesis/engine/entities/hybrid_entity.py:90-109](), utilizing PyGEL3D graph structures [genesis/utils/hybrid.py:41-64]().

The coupling allows bi-directional force and motion interaction between rigid bodies and MPM/FEM particles. In URDF-based hybrids, Genesis configures `material_rigid.needs_coup` to establish communication channels with the particle solver [genesis/engine/entities/hybrid_entity.py:66-71]().

### System Data Flow: Hybrid Interaction & Code Mapping

The following diagram bridges natural language concepts of rigid-soft coupling to their concrete classes and methods in `genesis/engine/entities/hybrid_entity.py` and `genesis/utils/hybrid.py`.

**Title: Hybrid Entity Coupling Data Flow and Code Entity Mapping**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        R["RigidSkeleton"]
        S["SoftDeformableMesh"]
    end

    subgraph "CodeEntitySpace [genesis/engine/entities/hybrid_entity.py]"
        HE["HybridEntity(Entity)"]
        PR["part_rigid (RigidEntity)"]
        PS["part_soft (MPMEntity)"]
        CF["func_instantiate_rigid_soft_association"]
    end

    subgraph "UtilitySpace [genesis/utils/hybrid.py]"
        SKEL["skeletonization()"]
        RED["reduce_graph()"]
    end

    R -->|URDF Morph| PR
    S -->|Mesh Morph| SKEL
    SKEL --> RED
    RED --> PS
    HE --> PR
    HE --> PS
    HE --> CF
    PR -->|"augment_link_world_coords()"| PS
    PS -->|"update_soft_part()"| PR
```
Sources: [genesis/engine/entities/hybrid_entity.py:30-168](), [genesis/utils/hybrid.py:41-114]()

---

## DroneEntity: Aerodynamic Propulsion

`DroneEntity` inherits from `RigidEntity` to model multi-rotor aerial vehicles equipped with specialized propeller links and aerodynamic force generators [genesis/engine/entities/rigid_entity/drone_entity.py:9-33]().

### Thrust, Torque, and RPM Control
The physics governing `DroneEntity` relies on propulsion coefficients and rotational velocity tracking:
- **`KF` (Thrust Coefficient)**: Relates propeller angular velocity to upward thrust [genesis/engine/entities/rigid_entity/drone_entity.py:94-96]().
- **`KM` (Moment Coefficient)**: Relates propeller velocity to reactive aerodynamic torque [genesis/engine/entities/rigid_entity/drone_entity.py:98-100]().
- **`set_propellers_rpm(propellers_rpm)`**: The primary control interface. It validates input shapes, prevents duplicate calls within a single substep, updates revolution counters, and dispatches commands to `RigidSolver.set_drone_rpm()` [genesis/engine/entities/rigid_entity/drone_entity.py:40-76]().
- **`update_propeller_vgeoms()`**: Updates the visual geometry transforms of rotating propeller blades for rendering [genesis/engine/entities/rigid_entity/drone_entity.py:77-87]().

Sources: [genesis/engine/entities/rigid_entity/drone_entity.py:9-121]()

---

## ToolEntity: Differentiable Manipulation

The `ToolEntity` represents mesh-based tool bodies designed for kinematically-controlled interactions with deformable particles or fluids [genesis/engine/entities/tool_entity/tool_entity.py:22-55]().

### Key Characteristics & State Tracking
- **Kinematic & Gradient Management**: Tools are driven by position or velocity targets (`_tgt`) and support custom checkpointing (`save_ckpt`, `load_ckpt`) for differentiable simulation backward passes [genesis/engine/entities/tool_entity/tool_entity.py:69-174]().
- **`ToolEntityState`**: Queries the runtime dynamic attributes (`pos`, `quat`, `vel`, `ang`) across simulation batch dimensions (`_B`) [genesis/engine/states/entities.py:5-23]().
- **Substep Coupling**: Executes `substep_pre_coupling` (advection) and `substep_post_coupling` hooks to synchronize tool placement with collision detection [genesis/engine/entities/tool_entity/tool_entity.py:175-186]().

Sources: [genesis/engine/entities/tool_entity/tool_entity.py:22-191](), [genesis/engine/states/entities.py:5-23]()

---

## SFEntity: Stable Fluids Particles

`SFParticleEntity` (or stable fluids particle entities) inherits from `ParticleEntity` to manage particle representations in fluid simulations [genesis/engine/entities/sf_entity.py:4-14]().

- **Visualization & Coupling**: Particles added via `SFParticleEntity` can operate as purely visualization primitives or tracers within Eulerian fluid grids (e.g., using `Smoke` material) [genesis/engine/entities/sf_entity.py:16-29](), [genesis/engine/materials/SF/smoke.py:8-13]().
- **Bypassing Direct Solver Addition**: Overrides `_add_particles_to_solver` since fluid state is predominantly grid-based, using particles exclusively for rendering or advection markers [genesis/engine/entities/sf_entity.py:16-19]().

Sources: [genesis/engine/entities/sf_entity.py:4-35](), [genesis/engine/materials/SF/smoke.py:8-13]()

---

## AvatarEntity: Kinematic Characters

Kinematic avatar entities provide prescribed motion boundaries within a simulation scene.

- **Kinematic Solver Integration**: Avatars bypass Articulated Body Dynamics (ABD) force resolution, updating their joint states purely through kinematic transforms via the underlying kinematic solver.
- **Boundary Interaction**: They serve as moving kinematic obstacles that exert forces on MPM, SPH, FEM, or rigid solvers during multi-physics coupling steps.

Sources: [genesis/engine/simulator.py:119-172]()

---

## Code Entity Mapping

The following diagram maps high-level specialized entity concepts to their implementation classes, inheritance structures, and associated solver logic.

**Title: Specialized Entity Class Hierarchy and Solver Association**
```mermaid
classDiagram
    class Entity {
        <<Abstract>>
        +idx: int
        +solver: Solver
    }
    class RigidEntity {
        +get_pos()
        +get_quat()
    }
    class FEMEntity {
        +elems: np.ndarray
    }
    class DroneEntity {
        +set_propellers_rpm()
        +KF: float
        +KM: float
    }
    class HybridEntity {
        -part_rigid: RigidEntity
        -part_soft: MPMEntity
    }
    class ToolEntity {
        +mesh: Mesh
        +save_ckpt()
    }
    class SFParticleEntity {
        +update_particles()
    }

    Entity <|-- RigidEntity
    Entity <|-- FEMEntity
    RigidEntity <|-- DroneEntity
    Entity <|-- HybridEntity
    Entity <|-- ToolEntity
    Entity <|-- ParticleEntity
    ParticleEntity <|-- SFParticleEntity

    FEMEntity ..> FEMSolver : "Solved by"
    DroneEntity ..> RigidSolver : "Thrust/Torque in"
    HybridEntity ..> MPMSolver : "Coupled with"
    HybridEntity ..> RigidSolver : "Coupled with"
    ToolEntity ..> ToolSolver : "Controlled in"
    SFParticleEntity ..> StableFluids : "Visualized in"
```
Sources: [genesis/engine/entities/fem_entity.py](), [genesis/engine/entities/hybrid_entity.py](), [genesis/engine/entities/rigid_entity/drone_entity.py](), [genesis/engine/entities/tool_entity/tool_entity.py](), [genesis/engine/entities/sf_entity.py]()

---

# Page: Multi-Physics Coupling

# Multi-Physics Coupling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/bvh.py](genesis/engine/bvh.py)
- [genesis/engine/couplers/ipc_coupler/coupler.py](genesis/engine/couplers/ipc_coupler/coupler.py)
- [genesis/engine/couplers/ipc_coupler/data.py](genesis/engine/couplers/ipc_coupler/data.py)
- [genesis/engine/couplers/ipc_coupler/utils.py](genesis/engine/couplers/ipc_coupler/utils.py)
- [genesis/engine/couplers/legacy_coupler.py](genesis/engine/couplers/legacy_coupler.py)
- [genesis/engine/couplers/sap_coupler.py](genesis/engine/couplers/sap_coupler.py)
- [genesis/engine/materials/rigid.py](genesis/engine/materials/rigid.py)
- [tests/core/test_bvh.py](tests/core/test_bvh.py)

</details>



Genesis is designed to handle complex interactions between heterogeneous physical systems. The `Simulator` orchestrates multiple specialized solvers—such as `RigidSolver`, `MPMSolver`, `SPHSolver`, and `FEMSolver` [genesis/engine/simulator.py:117-124]()—and manages their interactions through a **Coupler** [genesis/engine/simulator.py:50-76](). The coupler is responsible for resolving contacts and force exchanges between entities belonging to different solvers during each simulation substep.

### Coupling Architecture

The coupling logic is abstracted into specialized coupler classes, selected based on the `coupler_options` provided to the `Simulator` [genesis/engine/simulator.py:142-152](). Genesis supports multiple coupling paradigms ranging from penalty-based SDF methods to high-fidelity incremental potential contact.

#### System Orchestration
In the simulation lifecycle, the `Simulator` manages the sequence of operations. While individual solvers handle their internal dynamics, the coupler intervenes to synchronize states.
- **Pre-coupling:** Preparing data structures like `LBVH` [genesis/engine/bvh.py:68-130]() or `SDF` fields [genesis/engine/materials/rigid.py:54-59]() for interaction detection.
- **Coupling:** Executing the interaction kernels (e.g., rigid-to-particle contact or SAP iterations).
- **Post-coupling:** Applying resolved impulses or updating velocities to the respective solvers' state fields.

#### Code Entity Mapping
The following diagram illustrates how the high-level `Simulator` maps to specific code entities for multi-physics interaction.

**Simulator to Coupler Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Sim["Simulator Orchestrator"]
        Coupler["Physics Coupler"]
    end

    subgraph "Code Entity Space (genesis/engine/)"
        SimulatorClass["Simulator (simulator.py)"]
        
        subgraph "Coupler Implementations"
            IPC["IPCCoupler (couplers/ipc_coupler/coupler.py)"]
            SAP["SAPCoupler (couplers/sap_coupler.py)"]
            Legacy["LegacyCoupler (couplers/legacy_coupler.py)"]
        end
    end

    Sim --> SimulatorClass
    SimulatorClass --> Coupler
    Coupler --> IPC
    Coupler --> SAP
    Coupler --> Legacy
```
Sources: [genesis/engine/simulator.py:116-152](), [genesis/engine/simulator.py:35-35]()

---

### IPC Coupler (Incremental Potential Contact)

The `IPCCoupler` is the primary interface for high-fidelity, guaranteed intersection-free coupling. It integrates Genesis with `libuipc` to handle interactions between Articulated Body Dynamics (ABD) and simplicial complexes (FEM/Cloth) [genesis/engine/couplers/ipc_coupler/coupler.py:92-98]().

- **Representation:** Maps rigid links to `AffineBodyConstitution` and deformable meshes to `SimplicialComplex` representations [genesis/engine/couplers/ipc_coupler/coupler.py:36-49]().
- **Coupling Types:** Supports `two_way_soft_constraint` for compliant interaction, `external_articulation` for direct solver integration, and `ipc_only` modes [genesis/engine/materials/rigid.py:62-72]().
- **Subscene Isolation:** Manages multi-environment simulations using `SubsceneElement` for efficient parallel execution [genesis/engine/couplers/ipc_coupler/coupler.py:131-135]().

For details, see [IPC Coupler (Incremental Potential Contact)](#5.1).

Sources: [genesis/engine/couplers/ipc_coupler/coupler.py:128-146](), [genesis/engine/simulator.py:147-148]()

---

### SAP & Legacy Couplers

Genesis provides alternative coupling mechanisms for particle-based and legacy rigid-body interactions.

#### SAP Coupler
The `SAPCoupler` uses a Semi-Analytic Primal (SAP) contact solver approach [genesis/engine/couplers/sap_coupler.py:165-176](). It is primarily used for rigid-FEM interactions and rigid-rigid tetrahedral contact.
- **Acceleration:** It leverages a Linear Bounding Volume Hierarchy (`LBVH`) [genesis/engine/bvh.py:46-51]() for efficient AABB intersection queries [genesis/engine/couplers/sap_coupler.py:15-15]().
- **Geometry:** Supports tetrahedral barycentric coordinate mapping for hydroelastic-style contact [genesis/engine/couplers/sap_coupler.py:142-162]().

#### Legacy Coupler
The `LegacyCoupler` handles interactions between particle-based solvers (MPM, SPH, PBD) and rigid bodies [genesis/engine/couplers/legacy_coupler.py:21-25]().
- **SDF-Based Interaction:** It utilizes Signed Distance Fields generated from rigid geometries to resolve collisions with particles [genesis/engine/materials/rigid.py:54-59]().
- **Force Fields:** Manages the exchange of momentum between particles and rigid bodies through penalty-based methods.

For details, see [SAP Coupler & Legacy Coupler](#5.2).

Sources: [genesis/engine/couplers/sap_coupler.py:165-176](), [genesis/engine/simulator.py:142-146](), [genesis/engine/bvh.py:46-51]()

---

### Solver-Coupler Interaction Flow

The interaction between the orchestrator and the couplers follows a data-oriented pattern. The `Simulator` manages solvers that own their respective state fields (e.g., `particles` in `MPMSolver` [genesis/engine/solvers/mpm_solver.py:114-116]() or `elements_v` in `FEMSolver` [genesis/engine/solvers/fem_solver.py:157-161]()).

**Substep Coupling Logic**
```mermaid
graph LR
    subgraph "Step Execution"
        SolverStep["Solver.step()"]
        CouplerStep["Coupler.couple()"]
    end

    subgraph "Data Structures"
        PState["ParticleState (mpm_solver.py)"]
        FState["FEMState (fem_solver.py)"]
        LBVH["LBVH (bvh.py)"]
        SDF["SDF (rigid.py)"]
    end

    SolverStep -->|Update Positions| PState
    SolverStep -->|Update Vertices| FState
    PState --> CouplerStep
    FState --> CouplerStep
    LBVH -->|Broadphase| CouplerStep
    SDF -->|Narrowphase/Legacy| CouplerStep
    CouplerStep -->|Impulse/Velocity Correction| SolverStep
```
Sources: [genesis/engine/solvers/mpm_solver.py:83-94](), [genesis/engine/solvers/fem_solver.py:93-96](), [genesis/engine/bvh.py:46-51]()

---

# Page: IPC Coupler (Incremental Potential Contact)

# IPC Coupler (Incremental Potential Contact)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/couplers/ipc_coupler/coupler.py](genesis/engine/couplers/ipc_coupler/coupler.py)
- [genesis/engine/couplers/ipc_coupler/data.py](genesis/engine/couplers/ipc_coupler/data.py)
- [genesis/engine/couplers/ipc_coupler/utils.py](genesis/engine/couplers/ipc_coupler/utils.py)
- [genesis/engine/materials/rigid.py](genesis/engine/materials/rigid.py)
- [tests/ipc/test_rigid.py](tests/ipc/test_rigid.py)
- [tests/sensors/test_imu.py](tests/sensors/test_imu.py)

</details>



The `IPCCoupler` integrates Genesis with **libuipc**, a backend providing Incremental Potential Contact (IPC) for robust, intersection-free multi-physics simulation. It enables unified contact handling between rigid bodies, FEM volumes, and thin shells (cloth).

## Overview and Purpose

The primary role of the `IPCCoupler` is to synchronize the state between the Genesis `RigidSolver` and `FEMSolver` with an underlying `uipc.core.World` [genesis/engine/couplers/ipc_coupler/coupler.py:128-130](). Unlike legacy couplers that use penalty forces or simplified geometric checks, the IPC coupler solves for a globally consistent state that guarantees no interpenetration by treating contact as a barrier potential.

Key capabilities include:
*   **Unified Contact:** Simultaneous handling of rigid-rigid, rigid-deformable, and deformable-deformable contacts [genesis/engine/couplers/ipc_coupler/coupler.py:92-98]().
*   **Multiple Coupling Modes:** Supports soft constraints, articulated joint-level coupling, and direct IPC control [genesis/engine/couplers/ipc_coupler/data.py:19-23]().
*   **Multi-Environment Support:** Efficiently manages multiple parallel environments by isolating them into IPC `Subscene` elements [genesis/engine/couplers/ipc_coupler/coupler.py:131-135]().

### Code Entity Bridge: Coupler Infrastructure

The following diagram maps high-level Genesis subsystems to the exact `libuipc` classes and internal functions invoked within `genesis/engine/couplers/ipc_coupler/coupler.py`.

```mermaid
graph TD
    subgraph "Genesis Space"
        GS_Scene["gs.Scene"] --> GS_Sim["Simulator"]
        GS_Sim --> IPCCpl["IPCCoupler"]
        IPCCpl --> RSol["RigidSolver"]
        IPCCpl --> FSol["FEMSolver"]
    end

    subgraph "libuipc Space"
        IPCCpl --> IPCWorld["World"]
        IPCCpl --> IPCScene["Scene"]
        IPCScene --> IPCSub["SubsceneElement"]
        IPCScene --> IPCTab["ConstitutionTabular"]
    end

    RSol -- "RigidLink / ABDState" --> IPCCpl
    FSol -- "SimplicialComplex" --> IPCCpl
    IPCCpl -- "update_coupling_forces" --> RSol
    IPCCpl -- "Nodal Positions" --> FSol

    style IPCCpl stroke-width:4px
```
Sources: [genesis/engine/couplers/ipc_coupler/coupler.py:100-168](), [genesis/engine/couplers/ipc_coupler/data.py:53-78]()

---

## Coupling Types and Material Configuration

Genesis entities interact with the IPC backend through one of three coupling modes, defined in the `COUPLING_TYPE` enum [genesis/engine/couplers/ipc_coupler/data.py:19-23]().

| Coupling Type | Description | Target Use Case |
| :--- | :--- | :--- |
| `two_way_soft_constraint` | Rigid links are represented as Affine Body Dynamics (ABD) in IPC. Genesis and IPC are coupled via spring-like forces based on the deviation between their states [genesis/engine/couplers/ipc_coupler/coupler.py:70-90](). | Floating-base robots, complex interaction with soft bodies. |
| `external_articulation` | Articulated bodies are coupled at the DOF (joint) level. IPC computes joint-space adjustments to resolve contacts [genesis/engine/couplers/ipc_coupler/coupler.py:173-175](). | Fixed-base robots, manipulators (e.g., Franka Panda). |
| `ipc_only` | The entity's dynamics (gravity, collision) are fully managed by IPC. Genesis merely copies the resulting transforms [genesis/engine/materials/rigid.py:62-72](). | Non-articulated rigid objects (cubes, tools). |

### Material Configuration
Users specify these modes via the `gs.materials.Rigid` class [genesis/engine/materials/rigid.py:105](). For `two_way_soft_constraint`, specific links can be filtered using `coup_links` [genesis/engine/materials/rigid.py:106](). Note that `ipc_only` requires `gravity_compensation` to be 0 in Genesis to avoid double-counting gravity, as IPC takes over the physics [genesis/engine/materials/rigid.py:116-123]().

Sources: [genesis/engine/materials/rigid.py:62-89](), [genesis/engine/materials/rigid.py:91-110](), [genesis/engine/couplers/ipc_coupler/data.py:19-23](), [genesis/engine/couplers/ipc_coupler/utils.py:31-38]()

---

## Implementation Details & Data Structures

### ABD Representation of Rigid Links
Rigid bodies are represented in IPC as **Affine Body Dynamics (ABD)**. Each Genesis `RigidLink` participating in coupling is converted into an ABD object in IPC [genesis/engine/couplers/ipc_coupler/coupler.py:140]().
*   **Geometry:** Genesis mesh/primitive geoms are converted to IPC `SimplicialComplex` structures [genesis/engine/couplers/ipc_coupler/coupler.py:163]().
*   **Inertia:** Link mass and inertia tensors are synchronized to ensure physical consistency [genesis/engine/couplers/ipc_coupler/data.py:69-73]().

### FEM and Cloth Simplicial Complexes
FEM entities (volumetric) and Cloth entities (thin shells) are integrated as simplicial complexes:
*   **FEM:** Uses `StableNeoHookean` constitutions [genesis/engine/couplers/ipc_coupler/coupler.py:141]().
*   **Cloth:** Uses `StrainLimitingBaraffWitkinShell` and `DiscreteShellBending` for thin-shell dynamics [genesis/engine/couplers/ipc_coupler/coupler.py:143-144]().

### Subscene Isolation
To support `n_envs > 1`, the coupler utilizes IPC's `Subscene` feature. Each environment is a separate `SubsceneElement` within the global `uipc.core.Scene` [genesis/engine/couplers/ipc_coupler/coupler.py:131-135](). This allows parallelizing the collision detection and resolution across multiple environments while maintaining strict isolation between them.

### Code Entity Bridge: Initialization Pipeline

The initialization and build process mapping across Genesis and libuipc classes is illustrated below.

```mermaid
graph TD
    BuildCall["gs.Scene.build()"] --> CouplerSetup["IPCCoupler.__init__()"]
    CouplerSetup --> CheckType{"Entity Type Inspection"}
    CheckType -- "RigidEntity" --> ABDCreate["AffineBodyConstitution"]
    CheckType -- "FEMEntity (3D)" --> StkCreate["StableNeoHookean"]
    CheckType -- "FEMEntity (Cloth)" --> NksCreate["StrainLimitingBaraffWitkinShell"]
    ABDCreate --> RegSub["SubsceneElement (env_idx)"]
    StkCreate --> RegSub
    NksCreate --> RegSub
    RegSub --> SceneBuild["uipc.core.Scene.build()"]
```
Sources: [genesis/engine/couplers/ipc_coupler/coupler.py:128-153](), [genesis/engine/couplers/ipc_coupler/utils.py:179-199]()

---

## The `couple()` Lifecycle

The IPC coupler operates within the simulator's substep loop.

1.  **Pre-Step Synchronization:**
    *   Update target transforms for `two_way_soft_constraint` links based on current Genesis rigid state [genesis/engine/couplers/ipc_coupler/coupler.py:70-90]().
    *   Update joint positions for `external_articulation` entities.
2.  **IPC Advance:**
    *   The `uipc.core.Engine` performs the incremental potential minimization to resolve contacts and advance the IPC world state [genesis/engine/couplers/ipc_coupler/coupler.py:129]().
3.  **Post-Step Force Injection:**
    *   **Coupling Forces:** For soft constraints, compute the force and torque required to pull Genesis rigid bodies toward the IPC ABD state using `update_coupling_forces` [genesis/engine/couplers/ipc_coupler/utils.py:60]().
    *   **State Transfer:** For `ipc_only` entities, copy the IPC transforms directly back to the Genesis `RigidSolver`.
    *   **FEM Update:** Synchronize nodal positions from IPC simplicial complexes back to the Genesis `FEMSolver`.

### Force Computation
The coupling forces are computed as:
$$F = (k_{trans} \cdot m) \cdot (x_{ipc} - x_{gen})$$
$$T = (k_{rot} \cdot I) \cdot \text{log}(R_{ipc} R_{gen}^T)$$
where $k$ represents the constraint strength scaled by $dt^2$ [genesis/engine/couplers/ipc_coupler/coupler.py:125-126](), and $m, I$ are the link's mass and inertia [genesis/engine/couplers/ipc_coupler/data.py:69-73]().

Sources: [genesis/engine/couplers/ipc_coupler/coupler.py:70-90](), [genesis/engine/couplers/ipc_coupler/utils.py:60](), [genesis/engine/couplers/ipc_coupler/data.py:53-78]()

---

## Configuration: `IPCCouplerOptions`

The coupler is configured via `gs.options.IPCCouplerOptions`. Key parameters include:

*   **`contact_d_hat`**: The distance at which the barrier potential starts to act. Crucial for stability relative to mesh resolution [genesis/engine/couplers/ipc_coupler/utils.py:141]().
*   **`constraint_strength_translation/rotation`**: Coefficients for the two-way coupling stiffness [genesis/engine/couplers/ipc_coupler/coupler.py:125-126]().
*   **`newton_tolerance`**: Convergence criteria for the underlying IPC Newton solver [genesis/engine/couplers/ipc_coupler/utils.py:124]().
*   **`contact_friction_enable`**: Boolean to toggle whether IPC handles friction during contact [genesis/engine/couplers/ipc_coupler/utils.py:142]().
*   **`contact_resistance`**: Global contact stiffness. Individual entities can override this via `gs.materials.Rigid(contact_resistance=...)` [genesis/engine/materials/rigid.py:109]().

Sources: [genesis/engine/couplers/ipc_coupler/coupler.py:125-135](), [genesis/engine/couplers/ipc_coupler/utils.py:98-158](), [genesis/engine/materials/rigid.py:91-110]()

---

# Page: SAP Coupler & Legacy Coupler

# SAP Coupler & Legacy Coupler

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/coupling/cloth_attached_to_rigid.py](examples/coupling/cloth_attached_to_rigid.py)
- [examples/coupling/cloth_on_rigid.py](examples/coupling/cloth_on_rigid.py)
- [examples/coupling/cut_dragon.py](examples/coupling/cut_dragon.py)
- [examples/coupling/flush_cubes.py](examples/coupling/flush_cubes.py)
- [examples/coupling/sand_wheel.py](examples/coupling/sand_wheel.py)
- [examples/coupling/sph_mpm.py](examples/coupling/sph_mpm.py)
- [examples/coupling/sph_rigid.py](examples/coupling/sph_rigid.py)
- [examples/coupling/water_wheel.py](examples/coupling/water_wheel.py)
- [examples/sap_coupling/fem_fixed_constraint.py](examples/sap_coupling/fem_fixed_constraint.py)
- [examples/sap_coupling/fem_sphere_and_cube.py](examples/sap_coupling/fem_sphere_and_cube.py)
- [examples/sap_coupling/franka_grasp_fem_sphere.py](examples/sap_coupling/franka_grasp_fem_sphere.py)
- [examples/sap_coupling/franka_grasp_rigid_cube.py](examples/sap_coupling/franka_grasp_rigid_cube.py)
- [examples/tutorials/advanced_muscle.py](examples/tutorials/advanced_muscle.py)
- [genesis/engine/bvh.py](genesis/engine/bvh.py)
- [genesis/engine/couplers/legacy_coupler.py](genesis/engine/couplers/legacy_coupler.py)
- [genesis/engine/couplers/sap_coupler.py](genesis/engine/couplers/sap_coupler.py)
- [tests/core/test_bvh.py](tests/core/test_bvh.py)

</details>



Multi-physics coupling in Genesis is managed by specialized coupler classes that bridge different solvers. The `SAPCoupler` implements a high-performance, semi-analytic contact model primarily for Rigid-FEM interactions, while the `LegacyCoupler` provides a unified interface for coupling MPM, SPH, and PBD solvers with rigid bodies using Signed Distance Fields (SDF).

Sources: `[genesis/engine/couplers/sap_coupler.py:165-176]()`, `[genesis/engine/couplers/legacy_coupler.py:21-25]()`

---

## SAP Coupler

The `SAPCoupler` is based on the Semi-Analytic Primal (SAP) contact solver [genesis/engine/couplers/sap_coupler.py:165-176](). It is designed for robust and differentiable contact between rigid bodies and FEM-based soft bodies. It uses a primal formulation that ensures stable contact resolution even with large time steps.

### BVH-Accelerated Collision Detection
To handle complex geometries efficiently, the SAP Coupler utilizes Linear Bounding Volume Hierarchies (LBVH) [genesis/engine/bvh.py:1-9]().
- **FEMSurfaceTetLBVH**: Manages AABBs for the surface tetrahedra of FEM entities.
- **RigidTetLBVH**: Manages AABBs for tetrahedralized rigid body geometries.

### Contact Types
The coupler supports multiple contact modalities, configurable via `SAPCouplerOptions` [genesis/engine/couplers/sap_coupler.py:182-199]():
- **Hydroelastic Contact**: Uses tetrahedral intersections to compute contact forces based on overlapping volumes, providing smoother gradients than point contact.
- **Point Contact**: Standard vertex-to-surface or vertex-to-floor contact.
- **Floor Contact**: Specialized kernels for `FEMFloorContactType` (TET, VERT, NONE) [genesis/engine/couplers/sap_coupler.py:79-87]() and `RigidFloorContactType` [genesis/engine/couplers/sap_coupler.py:89-97]().

### Implementation Details
The solver iterates through a sequence of optimization steps:
1. **Broadphase**: BVH query to find overlapping AABBs [genesis/engine/bvh.py:82-116]().
2. **Narrowphase**: Detailed geometric tests (e.g., `tri_barycentric` [genesis/engine/couplers/sap_coupler.py:108-138]() and `tet_barycentric` [genesis/engine/couplers/sap_coupler.py:141-162]()).
3. **Solver Loop**: Executes SAP iterations, which include Preconditioned Conjugate Gradient (PCG) and line search for convergence [genesis/engine/couplers/sap_coupler.py:187-198]().

Sources: `[genesis/engine/couplers/sap_coupler.py:79-199]()`, `[genesis/engine/bvh.py:1-116]()`

---

## Legacy Coupler

The `LegacyCoupler` [genesis/engine/couplers/legacy_coupler.py:21-25]() is the primary interface for coupling particle-based solvers (MPM, SPH, PBD) with rigid bodies. It relies heavily on Signed Distance Fields (SDF) to resolve collisions.

### Coupling Matrix
The `LegacyCoupler` manages interactions between solver pairs as initialized in `build()` [genesis/engine/couplers/legacy_coupler.py:43-52]():
- **Rigid-MPM**: Supports standard SDF-based coupling and CPIC (Contact Particle-In-Cell) for thin-shell rigid objects [genesis/engine/couplers/legacy_coupler.py:53-61]().
- **Rigid-SPH/PBD**: Uses SDF gradients to compute normals and penetration depths for particle-based fluids and cloth [genesis/engine/couplers/legacy_coupler.py:62-78]().
- **MPM-SPH/PBD**: Facilitates interactions between grid-based and particle-based solvers using shared stencil sizes [genesis/engine/couplers/legacy_coupler.py:87-92]().

### Core Logic: `_func_collide_with_rigid`
This function serves as the central logic for particle-rigid interaction [genesis/engine/couplers/legacy_coupler.py:122-152](). It iterates through all rigid geometries that have `needs_coup[i_g]` set to true [genesis/engine/couplers/legacy_coupler.py:137-151]() and applies collision impulses or velocity corrections via `_func_collide_with_rigid_geom` [genesis/engine/couplers/legacy_coupler.py:154-168]().

### Particle Attachment
For PBD-based cloth or elastic bodies, the coupler supports attaching particles to rigid links via `particle_attach_info`, which stores the target `link_idx` and `local_pos` [genesis/engine/couplers/legacy_coupler.py:79-86]().

Sources: `[genesis/engine/couplers/legacy_coupler.py:21-168]()`, `[examples/coupling/cloth_on_rigid.py:34-42]()`

---

## Architecture Diagrams

### System Entity Association
The following diagram bridges the high-level coupling concepts to the specific classes and data structures in the codebase.

```mermaid
graph TD
    subgraph "Coupler_Orchestration"
        SC["SAPCoupler"]
        LC["LegacyCoupler"]
    end

    subgraph "Rigid_Entities"
        RS["RigidSolver"]
        GEOM["GeomsState"]
    end

    subgraph "Deformable_Particle_Entities"
        FEM["FEMSolver"]
        MPM["MPMSolver"]
        SPH["SPHSolver"]
        PBD["PBDSolver"]
    end

    SC -->|"Rigid-FEM"| FEM
    SC -->|"Tet-Mesh_Collision"| RS
    LC -->|"Rigid-MPM"| MPM
    LC -->|"Rigid-SPH"| SPH
    LC -->|"Rigid-PBD"| PBD
    GEOM -->|"needs_coup"| LC
    GEOM -->|"needs_coup"| SC
```
Sources: `[genesis/engine/couplers/sap_coupler.py:165-186]()`, `[genesis/engine/couplers/legacy_coupler.py:21-42]`, `[genesis/engine/couplers/legacy_coupler.py:137-152]()`

### Collision Pipeline Data Flow
This diagram illustrates how data flows through the `SAPCoupler` during a simulation substep.

```mermaid
sequenceDiagram
    participant S as "Simulator"
    participant SAP as "SAPCoupler"
    participant BVH as "BVHData"
    participant RS as "RigidSolver"
    participant FS as "FEMSolver"

    S->>SAP: "couple()"
    SAP->>BVH: "build_bvh()"
    Note over BVH: "Computes Morton codes & Radix Sort"
    SAP->>BVH: "func_bvh_query_leaves()"
    BVH-->>SAP: "query_result (Contact Pairs)"
    
    loop "SAP Iterations"
        SAP->>SAP: "compute_contact_forces()"
        Note over SAP: "tri_barycentric / tet_barycentric"
        SAP->>RS: "apply_impulses()"
        SAP->>FS: "apply_forces()"
    end
    SAP-->>S: "Done"
```
Sources: `[genesis/engine/couplers/sap_coupler.py:108-162]()`, `[genesis/engine/bvh.py:39-105]()`

---

## Technical Specifications

### BVH Configuration
The Linear BVH (`LBVH`) uses a fixed stack size for GPU traversal and supports batched operations for multi-environment simulations.

| Parameter | Default Value | Description |
| :--- | :--- | :--- |
| `EXTENT_LANES` | 64 | Lanes reducing the extent of one tree [genesis/engine/bvh.py:32]() |
| `MAX_N_QUERY_RESULT_PER_AABB` | 32 | Estimated max contact pairs per query [genesis/engine/couplers/sap_coupler.py:54]() |
| `SORT_MAX_CHUNKS` | 64 | Max chunks of leaves counted and scattered in parallel [genesis/engine/bvh.py:36]() |

### Solver Constants
| Constant | Value | Description |
| :--- | :--- | :--- |
| `COS_ANGLE_THRESHOLD` | cos(5π/8) | Threshold for vector direction alignment [genesis/engine/couplers/sap_coupler.py:51]() |
| `CLAMPED_INV_DT` | 50.0 | Minimum effective frequency for coupling stability [genesis/engine/couplers/legacy_coupler.py:18]() |
| `MARCHING_TETS_EDGE_TABLE` | - | Lookup table for tetrahedral intersection edges [genesis/engine/couplers/sap_coupler.py:22-39]() |

Sources: `[genesis/engine/couplers/sap_coupler.py:22-54]()`, `[genesis/engine/bvh.py:32-36]`, `[genesis/engine/couplers/legacy_coupler.py:18]()`

---

# Page: Rendering & Visualization

# Rendering & Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rigid/single_franka_batch_render.py](examples/rigid/single_franka_batch_render.py)
- [genesis/ext/pyrender/offscreen.py](genesis/ext/pyrender/offscreen.py)
- [genesis/ext/pyrender/renderer.py](genesis/ext/pyrender/renderer.py)
- [genesis/ext/pyrender/viewer.py](genesis/ext/pyrender/viewer.py)
- [genesis/options/vis.py](genesis/options/vis.py)
- [genesis/vis/batch_renderer.py](genesis/vis/batch_renderer.py)
- [genesis/vis/camera.py](genesis/vis/camera.py)
- [genesis/vis/rasterizer.py](genesis/vis/rasterizer.py)
- [genesis/vis/rasterizer_context.py](genesis/vis/rasterizer_context.py)
- [genesis/vis/raytracer.py](genesis/vis/raytracer.py)
- [genesis/vis/viewer.py](genesis/vis/viewer.py)
- [genesis/vis/visualizer.py](genesis/vis/visualizer.py)

</details>



Genesis features a multi-backend rendering architecture designed to support both high-speed interactive visualization and photorealistic data generation. The system is managed by the `Visualizer` class, which orchestrates various rendering backends and the interactive viewer.

### Architecture Overview

The rendering system is decoupled from the physics solvers, allowing the same simulation state to be visualized through different backends. The `Visualizer` acts as the central manager for these subsystems [genesis/vis/visualizer.py:26-41]().

#### System Components
- **Visualizer**: Manages the lifecycle of the viewer and all renderers [genesis/vis/visualizer.py:26-31]().
- **RasterizerContext**: The bridge between simulation entities (Rigid, MPM, SPH, etc.) and rendering primitives. It maintains the scene graph and maps simulation state to `pyrender` nodes [genesis/vis/rasterizer_context.py:77-118]().
- **Viewer**: A Pyglet-based interactive window for real-time monitoring, supporting both main-thread and threaded execution [genesis/vis/viewer.py:40-78]().
- **Renderers**: Specific backends including a Numba-accelerated Rasterizer, a LuisaRender-based Ray Tracer, and a Madrona-based Batch Renderer [genesis/vis/visualizer.py:94-108]().

### Rendering Pipeline Logic

The following diagram illustrates how simulation entities are transformed into visual frames across different backends, bridging natural language concepts to concrete code entities.

**Entity to Visual Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Simulation Scene"]
        B["Interactive Window"]
        C["Camera Sensor"]
    end

    subgraph "Code Entity Space"
        A --> Scene["gs.Scene"]
        Scene --> Viz["gs.vis.Visualizer"]
        Viz --> RCtx["gs.vis.RasterizerContext"]
        
        RCtx --> |"Maps Entities to Nodes"| JIT["gs.ext.pyrender.jit_render.JITRenderer"]
        JIT --> |"Numba Kernels"| GL["OpenGL Primitives"]
        
        B --> View["gs.vis.Viewer"]
        View --> |"Uses"| RCtx
        
        C --> Cam["gs.vis.Camera"]
        Cam --> |"Dispatches to"| RBackend["Renderer Backend"]
        
        RBackend --> Rast["gs.vis.Rasterizer"]
        RBackend --> RT["gs.vis.Raytracer"]
        RBackend --> Batch["gs.vis.BatchRenderer"]
    end
```
Sources: [genesis/vis/visualizer.py:26-107](), [genesis/vis/rasterizer_context.py:135-175](), [genesis/vis/camera.py:148-163](), [genesis/vis/rasterizer_context.py:170-175]()

---

### Interactive Viewer & Rasterizer

The **Interactive Viewer** provides a real-time interface for observing simulations. It is built on top of `pyglet` and uses a custom **Rasterizer** backend. Key features include JIT-accelerated draw calls via `JITRenderer`, Physically Based Rendering (PBR) forward shading with shadow maps, platform contexts (EGL, CGL, OSMesa), and interactive debug overlays.

For details on configuration, platform contexts, and OpenGL internals, see [Interactive Viewer & Rasterizer](#6.1).

Sources: [genesis/ext/pyrender/viewer.py:70-182](), [genesis/vis/rasterizer_context.py:97-150](), [genesis/vis/viewer.py:40-150]().

---

### Camera, Ray Tracer & Batch Renderer

For high-quality data generation or massive parallel rendering, Genesis provides specialized backends:
- **Ray Tracer**: Powered by `LuisaRender` (`Raytracer`), supporting path tracing, complex materials, and emission maps [genesis/vis/visualizer.py:100-105]().
- **Batch Renderer**: Powered by `Madrona` (`BatchRenderer`), designed for reinforcement learning with thousands of parallel environments [genesis/vis/batch_renderer.py:15-21](), [genesis/vis/visualizer.py:98-101]().
- **Camera API**: Unified camera model (`Camera`) supporting pinhole, thinlens, and fisheye projections, as well as asynchronous frame export via `FrameImageExporter` [genesis/vis/camera.py:19-145](), [examples/rigid/single_franka_batch_render.py:104-106]().

For details on the RayTracer's LuisaRender integration, Madrona batch rendering, segmentation levels, and camera models, see [Camera, Ray Tracer & Batch Renderer](#6.2).

Sources: [genesis/vis/camera.py:19-145](), [genesis/vis/batch_renderer.py:15-21](), [genesis/vis/raytracer.py:123-188]().

---

### System Initialization Flow

The `Visualizer` is initialized during `gs.Scene.build()`. It selects the appropriate backend based on the `RendererOptions` provided and prepares the shared `RasterizerContext`.

**Initialization Sequence**
```mermaid
sequenceDiagram
    participant Scene as gs.Scene
    participant Viz as gs.vis.Visualizer
    participant RCtx as gs.vis.RasterizerContext
    participant Rend as Renderer

    Scene->>Viz: build()
    Viz->>RCtx: build(scene)
    RCtx->>RCtx: init_meshes()
    RCtx->>RCtx: update_visual_states()
    Viz->>Rend: build()
    Note over Rend: Compiles Shaders / JIT Kernels / GPU Buffers
    Viz->>Viz: reset()
    Viz->>RCtx: reset()
```
Sources: [genesis/vis/visualizer.py:174-177](), [genesis/vis/rasterizer_context.py:138-175](), [genesis/vis/rasterizer_context.py:162-164]()

### Configuration Summary

| Option Class | Purpose | Key Parameters |
| :--- | :--- | :--- |
| `ViewerOptions` | Interactive Window | `res`, `refresh_rate`, `camera_pos`, `enable_gui` |
| `VisOptions` | Global Visuals | `shadow`, `plane_reflection`, `background_color`, `segmentation_level` |
| `RayTracer` | Path Tracing | Configuration handled via `gs.renderers.RayTracer` |
| `BatchRenderer` | RL Parallel Rendering | Managed via `MadronaBatchRendererAdapter` |

Sources: [genesis/options/vis.py:22-83](), [genesis/options/vis.py:131-147](), [genesis/vis/batch_renderer.py:15-21](), [genesis/vis/visualizer.py:96-106]().

---

# Page: Interactive Viewer & Rasterizer

# Interactive Viewer & Rasterizer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/ext/pyrender/constants.py](genesis/ext/pyrender/constants.py)
- [genesis/ext/pyrender/jit_render.py](genesis/ext/pyrender/jit_render.py)
- [genesis/ext/pyrender/light.py](genesis/ext/pyrender/light.py)
- [genesis/ext/pyrender/mesh.py](genesis/ext/pyrender/mesh.py)
- [genesis/ext/pyrender/node.py](genesis/ext/pyrender/node.py)
- [genesis/ext/pyrender/numba_gl_wrapper.py](genesis/ext/pyrender/numba_gl_wrapper.py)
- [genesis/ext/pyrender/offscreen.py](genesis/ext/pyrender/offscreen.py)
- [genesis/ext/pyrender/platforms/base.py](genesis/ext/pyrender/platforms/base.py)
- [genesis/ext/pyrender/platforms/cgl.py](genesis/ext/pyrender/platforms/cgl.py)
- [genesis/ext/pyrender/platforms/egl.py](genesis/ext/pyrender/platforms/egl.py)
- [genesis/ext/pyrender/platforms/osmesa.py](genesis/ext/pyrender/platforms/osmesa.py)
- [genesis/ext/pyrender/platforms/pyglet_platform.py](genesis/ext/pyrender/platforms/pyglet_platform.py)
- [genesis/ext/pyrender/primitive.py](genesis/ext/pyrender/primitive.py)
- [genesis/ext/pyrender/renderer.py](genesis/ext/pyrender/renderer.py)
- [genesis/ext/pyrender/scene.py](genesis/ext/pyrender/scene.py)
- [genesis/ext/pyrender/shader_program.py](genesis/ext/pyrender/shader_program.py)
- [genesis/ext/pyrender/texture.py](genesis/ext/pyrender/texture.py)
- [genesis/ext/pyrender/utils.py](genesis/ext/pyrender/utils.py)
- [genesis/ext/pyrender/viewer.py](genesis/ext/pyrender/viewer.py)
- [genesis/vis/rasterizer.py](genesis/vis/rasterizer.py)
- [genesis/vis/rasterizer_context.py](genesis/vis/rasterizer_context.py)
- [genesis/vis/viewer.py](genesis/vis/viewer.py)
- [genesis/vis/viewer_plugins/plugins/default_controls.py](genesis/vis/viewer_plugins/plugins/default_controls.py)
- [genesis/vis/visualizer.py](genesis/vis/visualizer.py)

</details>



## Purpose and Scope

The Interactive Viewer and Rasterizer subsystem in Genesis delivers a high-performance, real-time 3D visualization and offscreen rendering pipeline. Built upon a Numba-accelerated fork of `pyrender`, it leverages `pyglet` for cross-platform window management and raw OpenGL for executing draw calls, PBR forward rendering, shadow mapping, and segmentation mask generation. 

Sources: `[genesis/vis/visualizer.py:27-44](), [genesis/vis/viewer.py:40-78](), [genesis/vis/rasterizer_context.py:97-135]()`

---

## System Architecture

The visualization stack connects the simulation orchestrator to rendering backends through three core abstraction layers: `Visualizer`, `RasterizerContext`, and `JITRenderer`.

### Visualization Data Flow & Component Mapping

The following diagram bridges the conceptual simulation structures to their underlying codebase entities across the visualization pipeline.

```mermaid
graph TD
    subgraph "Natural_Language_Space"
        SCENE["Simulation Scene"]
        PHYSICS["Physics Engine Sim"]
    end

    subgraph "Code_Entity_Space_Visualizer"
        VIS["Visualizer [genesis/vis/visualizer.py:27-44]"]
        RC["RasterizerContext [genesis/vis/rasterizer_context.py:97-135]"]
    end

    subgraph "Code_Entity_Space_Renderers"
        VIEW["Viewer [genesis/vis/viewer.py:40-64]"]
        RAST["Rasterizer [genesis/vis/rasterizer.py:25-33]"]
        JIT["JITRenderer [genesis/ext/pyrender/jit_render.py:78-85]"]
        OFF["OffscreenRenderer [genesis/ext/pyrender/offscreen.py:16-32]"]
    end

    SCENE -->|"instantiates"| VIS
    PHYSICS -->|"updates states"| RC
    VIS -->|"manages"| RC
    VIS -->|"creates"| VIEW
    VIS -->|"creates"| RAST
    RC -->|"populates nodes"| VIEW
    RC -->|"populates nodes"| RAST
    VIEW -->|"renders via"| JIT
    RAST -->|"uses"| OFF
    OFF -->|"executes"| JIT
```
Sources: `[genesis/vis/visualizer.py:27-108](), [genesis/vis/rasterizer_context.py:97-111](), [genesis/vis/rasterizer.py:14-33](), [genesis/ext/pyrender/offscreen.py:16-32]()`

---

## Interactive Viewer (`Viewer` & `Visualizer`)

The `Visualizer` class acts as the master coordinator for display windows, camera lists, and renderers `[genesis/vis/visualizer.py:27-44]()`. When `show_viewer=True`, it instantiates the `Viewer` wrapper around `pyrender.Viewer` `[genesis/vis/visualizer.py:68-89]()`.

### Key Features and Configuration
- **Threaded Execution:** On Linux and Windows, the viewer executes in a background thread (`run_in_thread=True`) to decouple GUI event processing from simulation stepping `[genesis/vis/visualizer.py:77-83]()`. On macOS, it runs synchronously due to platform windowing constraints `[genesis/vis/visualizer.py:84-86]()`.
- **Plugin Integration:** Automatically registers interactive extensions such as `DefaultControlsPlugin` and `ImGuiOverlayPlugin` `[genesis/vis/viewer.py:52-57]()`.
- **Platform Probing:** Iteratively tests available OpenGL context platforms (`egl`, `glx`, `wgl`, `osmesa`) during initialization to establish a valid rendering context `[genesis/vis/viewer.py:99-124]()`.

Sources: `[genesis/vis/visualizer.py:27-108](), [genesis/vis/viewer.py:40-153]()`

---

## Rasterizer Context (`RasterizerContext`)

The `RasterizerContext` translates raw simulation tensors (rigid body transforms, particle arrays) into visual geometry nodes (`pyrender.Node`) and manages segmentation mappings `[genesis/vis/rasterizer_context.py:97-135]()`.

### Data Mapping and Segmentation
- **Rigid Batches:** Groups rigid geoms by solver and visual mode into `RigidNodeBatch` structures for efficient pose uploads `[genesis/vis/rasterizer_context.py:24-33]`, `[genesis/vis/rasterizer_context.py:124-128]()`.
- **Segmentation Color Map:** Manages a `SegmentationColorMap` instance that assigns distinct, deterministic RGB values to every entity, link, and geometry index (`seg_key` to `seg_idxc`) for ground-truth segmentation tasks `[genesis/vis/rasterizer_context.py:34-96]()`.
- **Debug Overlays:** Instantiates visual markers for world coordinate frames, link frames, and camera frustums `[genesis/vis/rasterizer_context.py:120-134]()`.

Sources: `[genesis/vis/rasterizer_context.py:24-135](), [genesis/ext/pyrender/scene.py:31-88]()`

---

## JIT-Accelerated Renderer (`JITRenderer`)

The `JITRenderer` bypasses standard Python interpreter overhead during rendering loops by compiling uniform bindings and draw calls with `numba` `[genesis/ext/pyrender/jit_render.py:78-139]()`.

### JIT Execution Flow
The sequence below details how the `RasterizerContext` and `Rasterizer` interact with `JITRenderer` to stream buffer data and execute instanced draw calls via `GLWrapper`.

```mermaid
sequenceDiagram
    participant RC as RasterizerContext [genesis/vis/rasterizer_context.py]
    participant R as Renderer [genesis/ext/pyrender/renderer.py]
    participant JIT as JITRenderer [genesis/ext/pyrender/jit_render.py]
    participant GL as GLWrapper [genesis/ext/pyrender/numba_gl_wrapper.py]

    RC->>R: update(scene)
    R->>JIT: update_context(scene, flags)
    Note over JIT: Detect dirty buffers & sync poses
    JIT->>GL: glBufferSubData(streaming tensors)
    R->>JIT: forward_pass(...)
    JIT->>GL: glUseProgram(pid)
    JIT->>GL: glBindVertexArray(vaid)
    JIT->>GL: glDrawElementsInstanced(...)
```
Sources: `[genesis/vis/rasterizer_context.py:151-153](), [genesis/ext/pyrender/renderer.py:118-157](), [genesis/ext/pyrender/jit_render.py:78-115]()`

- **Instancing:** Aggregates identical geometries into `PlacedGroup` items, reducing draw call overhead using hardware instancing `[genesis/ext/pyrender/jit_render.py:21-27]()`.
- **Lighting and PBR:** Binds directional, spot, and point light buffers along with shadow maps directly into shader uniforms using JIT-compiled helpers like `bind_lighting` `[genesis/ext/pyrender/jit_render.py:142-184]()`.

Sources: `[genesis/ext/pyrender/renderer.py:118-189](), [genesis/ext/pyrender/jit_render.py:78-185]()`

---

## Platform Contexts & Offscreen Rendering (EGL/CGL/OSMesa)

When running headless or generating camera sensors without an interactive window, Genesis uses `OffscreenRenderer` and platform-specific context managers `[genesis/ext/pyrender/offscreen.py:16-32]()`.

- **Platform Resolution:** `OffscreenRenderer._create()` selects the active rendering platform (`egl` on Linux, `cgl` on macOS, or `pyglet`) based on `PYOPENGL_PLATFORM` environment settings `[genesis/ext/pyrender/offscreen.py:177-196]()`.
- **EGL Device Management:** The `EGLPlatform` handles headless GPU offloading, supporting device querying via `query_devices()` and surface creation using pbuffers `[genesis/ext/pyrender/platforms/egl.py:69-103]`, `[genesis/ext/pyrender/platforms/egl.py:129-215]()`.
- **Context Safety:** Methods `make_current()` and `make_uncurrent()` ensure thread-safe activation and cleanup of OpenGL contexts during multi-camera or asynchronous rendering passes `[genesis/ext/pyrender/offscreen.py:42-60]()`.

Sources: `[genesis/ext/pyrender/offscreen.py:42-64](), [genesis/ext/pyrender/offscreen.py:167-196](), [genesis/ext/pyrender/platforms/egl.py:129-215]()`

---

# Page: Camera, Ray Tracer & Batch Renderer

# Camera, Ray Tracer & Batch Renderer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [examples/rigid/single_franka_batch_render.py](examples/rigid/single_franka_batch_render.py)
- [genesis/options/renderers.py](genesis/options/renderers.py)
- [genesis/options/vis.py](genesis/options/vis.py)
- [genesis/utils/image_exporter.py](genesis/utils/image_exporter.py)
- [genesis/vis/batch_renderer.py](genesis/vis/batch_renderer.py)
- [genesis/vis/camera.py](genesis/vis/camera.py)
- [genesis/vis/raytracer.py](genesis/vis/raytracer.py)

</details>



Genesis provides a multi-backend rendering architecture designed for high-fidelity visualization, physically-based path tracing, and high-throughput batch rendering for Reinforcement Learning (RL). The system abstracts the complexity of different backends (OpenGL, LuisaRender, Madrona) into a unified `Camera` API.

## Camera API

The `Camera` class is the primary interface for visual data acquisition. It supports multiple camera models and can be used for both interactive visualization and as a sensor for simulation agents.

### Key Functions and Lifecycle
- **Initialization**: Configures resolution, FOV, and initial pose [genesis/vis/camera.py:72-111]().
- **Pose Management**:
    - `set_pose(pos, lookat, up)`: Manually sets the camera extrinsics.
    - `attach(link, offset_T)`: Parent-child binding where the camera follows a specific `RigidLink`.
    - `follow_entity(entity, ...)`: Dynamic tracking with optional smoothing and fixed axes.
- **Rendering**: The `render()` method triggers the active backend to produce RGB, depth, segmentation, or normal maps.
- **Recording**: `start_recording()` and `stop_recording()` handle video encoding via `VideoEncoder` [genesis/vis/camera.py:14]().

### Camera Models
Genesis supports three primary projection models [genesis/vis/camera.py:142-143]():
1.  **Pinhole**: Standard perspective projection.
2.  **Thinlens**: Simulates depth-of-field using `aperture` and `focus_dist` [genesis/vis/camera.py:42-45]().
3.  **Fisheye**: Wide-angle distortion, supported in the `BatchRenderer` [genesis/vis/batch_renderer.py:77]().

Sources: [genesis/vis/camera.py:19-144](), [genesis/vis/batch_renderer.py:77-81]()

---

## Rendering Backends

Genesis dispatches rendering commands to one of three backends based on the `scene.renderer` configuration.

### 1. Rasterizer (OpenGL)
The default backend for the interactive viewer and standard camera rendering. It uses a forward PBR pipeline.
- **Implementation**: Uses `RasterizerContext` to map simulation entities to OpenGL primitives.
- **Performance**: Optimized for single-environment visualization and low-latency feedback.
- **Features**: Supports shadow maps, reflective floors, and various light types (Directional, Point, Ambient).

### 2. Ray Tracer (LuisaRender)
A physically-based path tracer used for high-fidelity synthetic data generation.
- **Backend**: Integrates with `LuisaRenderPy` [genesis/vis/raytracer.py:16]().
- **Capabilities**: Supports denoising (`spp`, `denoise`), environment lighting via an environment surface, and complex material surfaces [genesis/vis/camera.py:48-53]().
- **Data Flow**: Rigid and deformable geometries are synced to the RayTracer's acceleration structures during the build and update phase.

### 3. Batch Renderer (Madrona)
Designed for massive parallelization in RL, capable of rendering thousands of environments simultaneously on a single GPU.
- **Backend**: Uses `gs_madrona` (`MadronaBatchRendererAdapter`) for hardware-accelerated batch rendering [genesis/vis/batch_renderer.py:16-18]().
- **Unified Memory**: Directly produces PyTorch tensors to avoid CPU-GPU transfer overhead [genesis/vis/batch_renderer.py:4-4]().
- **Constraints**: All batch renderer cameras must share the same resolution.

### Backend Logic Flow
```mermaid
graph TD
    A["gs.Scene(renderer=...)"] --> B{"Renderer Type"}
    B -- "gs.renderers.Rasterizer" --> C["Rasterizer Backend (OpenGL)"]
    B -- "gs.renderers.RayTracer" --> D["RayTracer Backend (LuisaRender)"]
    B -- "gs.renderers.BatchRenderer" --> E["BatchRenderer Backend (Madrona)"]
    
    C --> F["Camera.render()"]
    D --> F
    E --> F
    
    F --> G["RGB / Depth / Segmentation / Normals"]
```
Sources: [genesis/vis/batch_renderer.py:15-21](), [genesis/vis/camera.py:148-164](), [genesis/vis/raytracer.py:14-19]()

---

## Segmentation & Image Output

Genesis provides granular control over segmentation masks and data formats.

### Segmentation Levels
The `segmentation_level` determines the mask granularity [genesis/vis/batch_renderer.py:55-63]():
- **`entity`**: All parts of a single `Entity` share one ID.
- **`link`**: Each `RigidLink` has a unique ID.
- **`geom`**: Every individual geometry has a unique ID.

### Data Flow for Camera Sensors
The `Camera` can act as a sensor, producing visual outputs containing the rendered buffers.

```mermaid
graph LR
    subgraph "Code Entity Space"
        S["gs.Scene"] --> C["Camera"]
        C --> B["BatchRenderer / Rasterizer"]
        B --> GGR["GenesisGeomRetriever"]
        GGR --> SCM["SegmentationColorMap"]
    end

    subgraph "Natural Language Space"
        SCM -->|"Maps"| SEG["Segmentation ID"]
        B -->|"Produces"| RGB["RGB Tensor"]
        B -->|"Produces"| DEPTH["Depth Map"]
    end
```
Sources: [genesis/vis/batch_renderer.py:34-63]()

---

## Async I/O & Frame Exporting

To prevent rendering from bottlenecking simulation, Genesis includes the `FrameImageExporter` for asynchronous file writing [genesis/utils/image_exporter.py:64-75]().

### FrameImageExporter
This utility class manages a `ThreadPoolExecutor` to save rendered frames to disk as PNG files without blocking the main execution thread [genesis/utils/image_exporter.py:64-75]().

- **`export_frame_all_cameras`**: Handles multi-camera, multi-env batches in parallel [genesis/utils/image_exporter.py:76-136]().
- **`as_grayscale_image`**: Utility to normalize and discretize non-RGB data (like depth) into 8-bit grayscale for visualization [genesis/utils/image_exporter.py:14-61]().

### Data Export Pipeline
```mermaid
sequenceDiagram
    participant S as Simulation Loop
    participant C as Camera.render()
    participant E as FrameImageExporter
    participant T as ThreadPoolExecutor
    participant D as Disk (PNG)

    S->>C: Request Render
    C->>S: Return torch.Tensor
    S->>E: export_frame_single_camera(tensor)
    E->>T: Submit I/O Task
    T->>D: Write File
    Note over S,D: Main thread continues simulation
```
Sources: [genesis/utils/image_exporter.py:14-148]()

---

## Technical Implementation Details

| Component | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Batch Retrieval** | `GenesisGeomRetriever` | Extracts meshes/textures from `RigidSolver` for Madrona [genesis/vis/batch_renderer.py:34]() |
| **Segmentation Map** | `SegmentationColorMap` | Manages mapping between scene objects and color IDs [genesis/vis/batch_renderer.py:37]() |
| **Batch Transformation** | `_transform_camera_quat` | Converts quaternions to Madrona's Y-forward convention [genesis/vis/batch_renderer.py:24-27]() |
| **Video Encoding** | `VideoEncoder` | Handles FFmpeg/PyAV stream for `start_recording` [genesis/vis/camera.py:14]() |

Sources: [genesis/vis/batch_renderer.py:24-63](), [genesis/vis/camera.py:14-15]()

---

# Page: Sensors

# Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/sensors/__init__.py](genesis/engine/sensors/__init__.py)
- [genesis/engine/sensors/base_sensor.py](genesis/engine/sensors/base_sensor.py)
- [genesis/engine/sensors/camera.py](genesis/engine/sensors/camera.py)
- [genesis/engine/sensors/contact_force.py](genesis/engine/sensors/contact_force.py)
- [genesis/engine/sensors/imu.py](genesis/engine/sensors/imu.py)
- [genesis/engine/sensors/sensor_manager.py](genesis/engine/sensors/sensor_manager.py)
- [genesis/engine/sensors/temperature.py](genesis/engine/sensors/temperature.py)
- [genesis/options/sensors/__init__.py](genesis/options/sensors/__init__.py)
- [genesis/options/sensors/options.py](genesis/options/sensors/options.py)

</details>



The sensor framework in Genesis provides a high-performance, unified interface for gathering data from the simulation environment. It supports a wide range of modalities, including physical state sensors (IMU, contact, force), geometric sensors (Raycasters/Lidar), and visual sensors (Cameras).

The framework is designed for efficiency by batching updates for all sensors of the same type across multiple environments. Data is managed by the `SensorManager`, which maintains shared caches and handles asynchronous data retrieval with support for configurable delays and noise models.

---

### Sensor Architecture Overview

The sensor system is built upon a base `Sensor` class that uses a metadata-driven approach to manage shared state and batched computations. Sensors are automatically discovered at runtime based on the `SensorOptions` provided to the scene.

| Code Entity | Role |
| :--- | :--- |
| `gs.sensors.Sensor` | Base class for all sensors, defining the interface for `build()`, `reset()`, and `read()`. [genesis/engine/sensors/base_sensor.py:1-25]() |
| `gs.sensors.SensorManager` | Orchestrates all sensors in a `Scene`, managing shared caches and dispatching batch updates. [genesis/engine/sensors/sensor_manager.py:19-58]() |
| `gs.options.sensors.SensorOptions` | Pydantic-based configuration for sensor behavior (delay, jitter, history length). [genesis/options/sensors/options.py:69-95]() |
| `SharedSensorMetadata` | Stores data shared across all instances of a specific sensor type (e.g., ring buffer state). [genesis/engine/sensors/base_sensor.py:44-58]() |
| `SimpleSensorMetadata` | Per-class state for imperfection parameters (noise, bias, random walk, resolution). [genesis/engine/sensors/base_sensor.py:76-97]() |

#### System Entity Mapping: Sensors
```mermaid
graph TD
    subgraph "Natural Language Space"
        S["Sensor Instance"]
        M["Sensor Manager"]
        O["Sensor Configuration"]
        D["Sensor Data"]
    end

    subgraph "Code Entity Space"
        S_Class["genesis.engine.sensors.base_sensor.Sensor"]
        M_Class["genesis.engine.sensors.sensor_manager.SensorManager"]
        O_Class["genesis.options.sensors.options.SensorOptions"]
        D_Type["genesis.engine.sensors.base_sensor.DataT"]
    end

    S --> S_Class
    M --> M_Class
    O --> O_Class
    D --> D_Type

    M_Class -- "create_sensor" --> S_Class
    S_Class -- "uses" --> O_Class
    S_Class -- "read()" --> D_Type
```
Sources: [genesis/engine/sensors/base_sensor.py:1-25](), [genesis/options/sensors/options.py:69-95](), [genesis/engine/sensors/sensor_manager.py:19-58]()

---

### Physical Sensors

Physical sensors simulate analog and contact-based hardware attached to `RigidEntity` links. These sensors utilize specific mixins to handle common physical properties, such as `RigidSensorMixin` for physics-derived quantities and `KinematicSensorMixin` for purely kinematic outputs.

Available physical sensors include IMUs, contact force sensors, BVH-based raycasters, tactile sensors, and temperature grids. For detailed information on physical sensors, mixins, and sensor-specific solvers, see [Physical Sensors (IMU, Raycaster, Contact, Tactile, Proximity, Temperature)](#7.1).

Sources: [genesis/options/sensors/options.py:123-172](), [genesis/engine/sensors/imu.py:123-145](), [genesis/engine/sensors/contact_force.py:147-152]()

---

### Camera Sensor

Cameras in Genesis can be configured as sensors to provide visual observations integrated directly into the `SensorManager` pipeline. They support multiple rendering backends including Rasterizer, Raytracer, and BatchRenderer for massively parallel simulations.

For details on camera configurations, rendering backends, depth/segmentation/normal outputs, and point cloud generation, see [Camera Sensor](#7.2).

#### Sensor Data Flow
```mermaid
graph LR
    subgraph "Simulation"
        Solver["Rigid/Soft Solvers"]
    end

    subgraph "Sensor Pipeline"
        SM["SensorManager"]
        GTCache["_ground_truth_intermediate_cache"]
        Ring["TensorRingBuffer (Delay/History)"]
    end

    subgraph "Output"
        Read["sensor.read()"]
    end

    Solver -- "kernel_update" --> GTCache
    GTCache -- "rotate" --> Ring
    Ring -- "sample" --> Read
```
Sources: [genesis/engine/sensors/sensor_manager.py:19-58](), [genesis/engine/sensors/base_sensor.py:44-58]()

---

### Key Capabilities

| Feature | Description |
| :--- | :--- |
| **Lazy Discovery** | `SensorManager` automatically discovers sensor classes from the options class's generic parameters and sibling modules. [genesis/engine/sensors/sensor_manager.py:82-126]() |
| **Temporal Modeling** | Realistic modeling of hardware latency (`delay`) and timing instability (`jitter`) via ring buffers. [genesis/options/sensors/options.py:79-93](), [genesis/engine/sensors/base_sensor.py:44-58]() |
| **Hardware Imperfections** | Support for `noise`, `bias`, `random_walk`, and `resolution` (quantization) in `SimpleSensor`. [genesis/engine/sensors/base_sensor.py:76-97]() |
| **Debug Visualization** | Integrated debug drawing (e.g., ray lines or contact points) within the interactive viewer. [genesis/options/sensors/options.py:79-93]() |

Sources: [genesis/engine/sensors/sensor_manager.py:82-126](), [genesis/options/sensors/options.py:79-93](), [genesis/engine/sensors/base_sensor.py:76-97]()

---

# Page: Physical Sensors (IMU, Raycaster, Contact, Tactile, Proximity, Temperature)

# Physical Sensors (IMU, Raycaster, Contact, Tactile, Proximity, Temperature)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sensors/tactile_franka.py](examples/sensors/tactile_franka.py)
- [examples/sensors/tactile_sandbox.py](examples/sensors/tactile_sandbox.py)
- [genesis/engine/sensors/base_sensor.py](genesis/engine/sensors/base_sensor.py)
- [genesis/engine/sensors/camera.py](genesis/engine/sensors/camera.py)
- [genesis/engine/sensors/contact_force.py](genesis/engine/sensors/contact_force.py)
- [genesis/engine/sensors/imu.py](genesis/engine/sensors/imu.py)
- [genesis/engine/sensors/kinematic_tactile.py](genesis/engine/sensors/kinematic_tactile.py)
- [genesis/engine/sensors/point_cloud_tactile.py](genesis/engine/sensors/point_cloud_tactile.py)
- [genesis/engine/sensors/probe.py](genesis/engine/sensors/probe.py)
- [genesis/engine/sensors/raycaster.py](genesis/engine/sensors/raycaster.py)
- [genesis/engine/sensors/sensor_manager.py](genesis/engine/sensors/sensor_manager.py)
- [genesis/engine/sensors/surface_distance_probe.py](genesis/engine/sensors/surface_distance_probe.py)
- [genesis/engine/sensors/temperature.py](genesis/engine/sensors/temperature.py)
- [genesis/options/sensors/options.py](genesis/options/sensors/options.py)
- [genesis/utils/raycast_qd.py](genesis/utils/raycast_qd.py)
- [genesis/vis/viewer_plugins/raycast.py](genesis/vis/viewer_plugins/raycast.py)
- [tests/coupling/test_hybrid.py](tests/coupling/test_hybrid.py)
- [tests/rendering/test_dynamic_meshes.py](tests/rendering/test_dynamic_meshes.py)
- [tests/sensors/test_raycaster.py](tests/sensors/test_raycaster.py)
- [tests/sensors/test_tactile.py](tests/sensors/test_tactile.py)

</details>



Physical sensors in Genesis provide high-fidelity feedback from simulation environments. Built upon a unified `Sensor` base class (`genesis/engine/sensors/base_sensor.py:1-150`()), these sensors leverage specialized mixins for rigid body attachment, kinematic tracking, and hardware imperfection modeling. Designed for performance, batched physical sensors execute across multiple environments simultaneously using the `quadrants` (qd) backend.

## Sensor Architecture & Data Flow

The sensor system utilizes a data-oriented design pattern where all instances of a specific sensor class share a common ground truth cache and shared metadata structures. This layout permits efficient kernel-based batched updates across all environments in a single traversal pass.

### Base Classes and Mixins

- **`Sensor`**: The root abstract class for all sensor definitions. It manages slices within caches and coordinates return formats via `SensorManager` [genesis/engine/sensors/sensor_manager.py:23-79]().
- **`KinematicSensorMixin`**: A mixin for sensors whose outputs rely purely on kinematic attributes like position and orientation [genesis/options/sensors/options.py:123-145]().
- **`RigidSensorMixin`**: Extends kinematic mixins to sensors specifically bound to `RigidEntity` instances, handling local-to-world frame conversions for inertial and contact properties [genesis/options/sensors/options.py:160-172]().
- **`SimpleSensor`**: A base for sensors modeling imperfections such as quantization noise, additive bias, uniform jitter, and read delays [genesis/engine/sensors/base_sensor.py:76-97]().
- **`SensorManager`**: Orchestrates sensor lifecycles, lazy option discovery, cache allocation, and execution timing [genesis/engine/sensors/sensor_manager.py:19-79]().

### Sensor Data Pipeline

The following diagram bridges natural language sensor concepts to their underlying code entities and data flow structures.

```mermaid
graph TD
    subgraph "Physics_Solver_Space"
        RigidSolver["RigidSolver"] -->|LinksState/GeomsState| UpdateSharedCache["SensorManager._update_shared_cache"]
    end

    subgraph "Sensor_Engine_Space"
        UpdateSharedCache --> GTIntermediateCache["SensorManager._ground_truth_intermediate_cache"]
        GTIntermediateCache --> SimpleSensorProc["SimpleSensor._post_process"]
        SimpleSensorProc --> MeasuredRing["SensorManager._measured_return_timeline_ring"]
        MeasuredRing --> ReturnCache["SensorManager._return_cache"]
    end

    subgraph "User_Space"
        ReturnCache --> SensorRead["Sensor.read()"]
        SensorRead --> ReturnTuple["NamedTuple Return Data"]
    end

    style GTIntermediateCache stroke-dasharray: 5 5
    style ReturnCache stroke-dasharray: 5 5
```
Sources: [genesis/engine/sensors/sensor_manager.py:27-55](), [genesis/engine/sensors/base_sensor.py:43-150]()

---

## IMU Sensor (`IMUSensor`)

The `IMUSensor` models a complete 9-axis Inertial Measurement Unit (accelerometer, gyroscope, and magnetometer) with configurable cross-axis coupling (non-orthogonality) and noise/bias characteristics [genesis/engine/sensors/imu.py:123-138]().

- **Accelerometer**: Measures proper linear acceleration (including gravity subtraction) in the local sensor frame. It computes centripetal acceleration offsets when mounted away from link origins [genesis/engine/sensors/imu.py:53-69]().
- **Gyroscope**: Captures local angular velocity [genesis/engine/sensors/imu.py:70-70]().
- **Magnetometer**: Samples the local magnetic field vector relative to `magnetic_field_vector` [genesis/engine/sensors/imu.py:71-71]().
- **Implementation**: Raw kinematic and inertial states are processed inside `_kernel_update_imu_raw_data` via spatial acceleration transport equations [genesis/engine/sensors/imu.py:25-79]().

**IMU Code Entity Mapping**
```mermaid
classDiagram
    class IMUOptions {
        +acc_noise: float
        +gyro_bias: float
        +acc_cross_axis_coupling: CrossCouplingAxisType
    }
    class IMUSharedMetadata {
        +alignment_rot_matrix: Tensor
        +magnetic_field_vector: Tensor
        +acc_indices: Tensor
    }
    class IMUSensor {
        +_update_raw_data()
        +set_acc_cross_axis_coupling()
        +build()
    }
    IMUOptions <|-- IMUSensor
    IMUSharedMetadata <|-- IMUSensor
```
Sources: [genesis/engine/sensors/imu.py:104-122](), [genesis/engine/sensors/imu.py:123-153](), [genesis/options/sensors/options.py:254-282]()

---

## Raycaster Sensor (`RaycasterSensor`)

The `RaycasterSensor` performs batched ray-scene intersection tests against dynamic and static geometry using a Linear Bounding Volume Hierarchy (LBVH) [genesis/engine/sensors/raycaster.py:93-100]().

- **BVH Acceleration**: Utilizes `bvh_ray_cast` within the Quadrants backend to traverse hierarchy nodes efficiently [genesis/utils/raycast_qd.py:41-120]().
- **Static Geometry Optimization**: Entities flagged as static bypass per-step BVH rebuilds via `BVHContext` and `rebuild_subscriber` mechanisms, optimizing computation for large static environments [genesis/engine/sensors/raycaster.py:46-74]().
- **Watertight Intersection**: Implements robust ray-projection and ray-triangle tests (`ray_projection`, `ray_triangle_intersection`) to eliminate edge-crossing artifacts [genesis/utils/raycast_qd.py:123-173]().

Sources: [genesis/engine/sensors/raycaster.py:45-134](), [genesis/utils/raycast_qd.py:41-173]()

---

## Contact and Force Sensors

### `ContactSensor`
A discrete sensor returning boolean contact indicators for a specified `RigidLink` by inspecting the global `ColliderState` contact manifold [genesis/engine/sensors/contact_force.py:147-152]().

### `ContactForceSensor`
Computes net contact force vectors acting on target links [genesis/engine/sensors/contact_force.py:61-102]().
- **Implementation**: `_kernel_get_contacts_forces` scans active contacts, resolves link identifiers, and transforms contact force vectors into the local coordinate system of the sensor link [genesis/engine/sensors/contact_force.py:61-102]().
- **Filtering**: Integrates with `ContactFilterMetadataMixin` to omit forces generated by specific counterpart entities or ground planes [genesis/engine/sensors/contact_force.py:104-134]().

Sources: [genesis/engine/sensors/contact_force.py:61-102](), [genesis/engine/sensors/contact_force.py:104-134]()

---

## Tactile and Proximity Sensors

### `KinematicTactileSensor`
Simulates high-density taxel arrays using Signed Distance Fields (SDFs) or BVH queries to measure probe penetration depths along surface normals [genesis/engine/sensors/kinematic_tactile.py:49-81]().
- **Optimization Pass**: `_kernel_build_sensor_contact_idx` filters active contacts per sensor to minimize the search domain during depth evaluations [genesis/engine/sensors/kinematic_tactile.py:97-132]().

### `ProximitySensor` / Point Cloud Tactile (`ElastomerTaxel`)
Measures proximity and deformation across continuous elastomer surfaces or discrete probe layouts using chunks of BVH geometry [genesis/engine/sensors/point_cloud_tactile.py:31-52](). It supports spatial crosstalk and filtering options for soft-body manipulation tasks.

Sources: [genesis/engine/sensors/kinematic_tactile.py:49-132](), [genesis/engine/sensors/point_cloud_tactile.py:31-52]()

---

## Temperature Sensor (`TemperatureGrid`)

The `TemperatureGrid` sensor models internal heat dissipation and thermal conduction within a discretized 3D voxel grid attached to rigid links [genesis/engine/sensors/temperature.py:13-19]().

- **Spectral Diffusion Solver**: `_apply_diffusion_and_heat_generation` executes semi-implicit heat diffusion updates using batched real 3D Fast Fourier Transforms (`torch.fft.rfftn`) [genesis/engine/sensors/temperature.py:84-118]().
- **Boundary Conditions**: Employs mirror-padding to enforce zero-flux (Neumann) boundary conditions across grid edges without wrap-around artifacts [genesis/engine/sensors/temperature.py:108-116]().
- **Thermal Radiation & Generation**: Incorporates volumetric heat sources and Stefan-Boltzmann radiation terms ($q = \epsilon \sigma T^4$) [genesis/engine/sensors/temperature.py:27-30](), [genesis/engine/sensors/temperature.py:119-126]().

Sources: [genesis/engine/sensors/temperature.py:61-127]()

---

# Page: Camera Sensor

# Camera Sensor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/sensors/camera_as_sensor.py](examples/sensors/camera_as_sensor.py)
- [genesis/engine/sensors/base_sensor.py](genesis/engine/sensors/base_sensor.py)
- [genesis/engine/sensors/camera.py](genesis/engine/sensors/camera.py)
- [genesis/engine/sensors/contact_force.py](genesis/engine/sensors/contact_force.py)
- [genesis/engine/sensors/imu.py](genesis/engine/sensors/imu.py)
- [genesis/engine/sensors/sensor_manager.py](genesis/engine/sensors/sensor_manager.py)
- [genesis/engine/sensors/temperature.py](genesis/engine/sensors/temperature.py)
- [genesis/options/sensors/camera.py](genesis/options/sensors/camera.py)
- [genesis/options/sensors/options.py](genesis/options/sensors/options.py)
- [tests/sensors/test_camera.py](tests/sensors/test_camera.py)

</details>



## Purpose and Scope

The camera sensor subsystem in Genesis enables rendering-based data collection for robotic simulation and reinforcement learning tasks. While visualization cameras are managed via `scene.add_camera` [genesis/vis/camera.py:20-71](), camera sensors are instantiated as first-class sensors through `scene.add_sensor()` [genesis/engine/sensors/camera.py:1-19](). They support multiple rendering backends—OpenGL rasterization, LuisaRender raytracing, and Madrona GPU batch rendering—and provide outputs including RGB, depth, segmentation, and surface normals.

Sources: [genesis/engine/sensors/camera.py:1-19](), [genesis/vis/camera.py:20-71]()

---

## System Architecture & Entity Mapping

The camera sensor architecture separates user configuration options from backend-specific renderer implementations. The `SensorManager` orchestrates their lifecycle, while backend-specific shared metadata classes manage context and state across sensor instances [genesis/engine/sensors/sensor_manager.py:19-21](), [genesis/engine/sensors/camera.py:134-208]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        NaturalOptions["User Camera Options"]
        NaturalLogic["Camera Sensor Logic"]
        NaturalBackend["Rendering Backend Engine"]
    end

    subgraph "CodeEntitySpace"
        NaturalOptions --> OptionsClass["RasterizerCameraOptions<br/>RaytracerCameraOptions<br/>BatchRendererCameraOptions"]
        NaturalLogic --> SensorClass["RasterizerCameraSensor<br/>RaytracerCameraSensor<br/>BatchRendererCameraSensor"]
        NaturalBackend --> BackendImpl["Rasterizer<br/>Raytracer<br/>BatchRenderer"]
        
        OptionsClass -.->|instantiates| SensorClass
        SensorClass -->|renders via| BackendImpl
        SensorClass -->|stores state in| MetadataClass["RasterizerCameraSharedMetadata<br/>RaytracerCameraSharedMetadata<br/>BatchRendererCameraSharedMetadata"]
    end
```
Sources: [genesis/engine/sensors/camera.py:134-208](), [genesis/engine/sensors/sensor_manager.py:19-21](), [genesis/options/sensors/camera.py:71-147]()

---

## Rendering Backends & Options

Genesis provides three primary camera sensor options classes, corresponding to different rendering architectures:

| Backend | Options Class | Description | Key Parameters |
| :--- | :--- | :--- | :--- |
| **Rasterizer** | `RasterizerCameraOptions` | OpenGL-based forward renderer. | `res`, `pos`, `lookat`, `up`, `fov`, `near`, `far`, `lights` [genesis/options/sensors/camera.py:71-84]() |
| **Raytracer** | `RaytracerCameraOptions` | LuisaRender path-tracing backend. | `model` ("pinhole" / "thinlens"), `spp`, `denoise`, `aperture`, `focal_len` [genesis/options/sensors/camera.py:92-130]() |
| **Batch Renderer** | `BatchRendererCameraOptions` | Madrona-based GPU batch renderer. | `res`, `use_rasterizer`, `near`, `far` [genesis/options/sensors/camera.py:132-147]() |

Each options class inherits from `KinematicSensorOptionsMixin` [genesis/options/sensors/camera.py:26-26](), supporting both static world poses and dynamic attachment to entity links. Camera sensors explicitly reject `history_length > 0` because they render lazily on `read()` rather than storing steps in the shared sensor cache [genesis/options/sensors/camera.py:64-68]().

```mermaid
graph LR
    subgraph "ExecutionPipeline"
        SceneStep["scene.step()"] --> SensorRead["sensor.read()"]
        SensorRead --> LazyRender["Lazy Render Execution"]
        LazyRender --> CacheCheck["Check image_cache"]
        CacheCheck -->|Miss| ExecuteBackend["Backend Render Pass"]
        CacheCheck -->|Hit| ReturnCached["Return Cached Tensor"]
    end
```
Sources: [genesis/options/sensors/camera.py:26-147](), [genesis/engine/sensors/camera.py:134-186]()

---

## Attachment, Offsets, and Wrappers

Cameras can be mounted to any `KinematicEntity` or `RigidEntity` by specifying `entity_idx` and `link_idx_local` [genesis/options/sensors/camera.py:49-52](). 

- **Static Cameras**: When `entity_idx` is `-1` or `None`, the camera position (`pos`) and look-at point (`lookat`) are evaluated in the world coordinate frame [genesis/options/sensors/options.py:90-95](), [genesis/options/sensors/camera.py:34-38]().
- **Attached Cameras**: When attached to a link, offsets can be specified via `pos` and Euler angles, or overridden by a 4x4 transformation matrix `offset_T` [genesis/options/sensors/camera.py:46-48]().
- **Wrappers**: Backend wrappers (`RasterizerCameraWrapper`, `BatchRendererCameraWrapper`) manage coordinate transforms and projection matrices. Specifically, `BatchRendererCameraWrapper` computes world poses across parallel environments using `pos_lookat_up_to_T` and `T_to_quat` [genesis/engine/sensors/camera.py:96-129]().

Sources: [genesis/engine/sensors/camera.py:96-129](), [genesis/options/sensors/camera.py:34-53](), [genesis/options/sensors/options.py:90-95]()

---

## Data Output, Caching, and Point Clouds

Camera read operations bypass standard sensor ring buffers, returning frames directly via `CameraReturnType` [genesis/engine/sensors/camera.py:49-53]().

- **Lazy Evaluation & Caching**: Rendered frames are stored in an `image_cache` dictionary within the respective `SharedMetadata` instance (`RasterizerCameraSharedMetadata`, `RaytracerCameraSharedMetadata`, `BatchRendererCameraSharedMetadata`) [genesis/engine/sensors/camera.py:146-149]() keyed by sensor index and timestep. This ensures multiple calls to `read()` within the same simulation step do not trigger redundant render passes.
- **Point Cloud Generation**: Point clouds are generated downstream by unprojecting depth buffers using camera intrinsics derived from resolution (`res`) and field of view (`fov`) [genesis/vis/camera.py:97-112]().

Sources: [genesis/engine/sensors/camera.py:49-53](), [genesis/engine/sensors/camera.py:146-186](), [genesis/vis/camera.py:97-112]()

---

## Integration with SensorManager

Camera sensors integrate into the simulation framework via the `SensorManager` [genesis/engine/sensors/sensor_manager.py:19-21]():
1. **Dynamic Resolution**: `SensorManager._resolve_sensor_cls()` maps options classes (e.g., `RasterizerCameraOptions`) to their respective sensor implementation classes during `scene.add_sensor()` [genesis/engine/sensors/sensor_manager.py:60-86]().
2. **Metadata Allocation**: Shared metadata instances (`RasterizerCameraSharedMetadata`, etc.) are initialized during scene build to manage backend rendering contexts and lights [genesis/engine/sensors/camera.py:134-208]().
3. **Environment Slicing**: When `read(envs_idx=...)` is invoked, the sensor manager indexes into the batched tensor outputs corresponding to the requested parallel simulation environment.

Sources: [genesis.engine.sensors.sensor_manager:19-110](), [genesis/engine/sensors/camera.py:134-208]()

---

# Page: Asset Formats & Utilities

# Asset Formats & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/rigid_entity/description.py](genesis/engine/entities/rigid_entity/description.py)
- [genesis/logging/logger.py](genesis/logging/logger.py)
- [genesis/options/surfaces.py](genesis/options/surfaces.py)
- [genesis/options/textures.py](genesis/options/textures.py)
- [genesis/utils/geom.py](genesis/utils/geom.py)
- [genesis/utils/gltf.py](genesis/utils/gltf.py)
- [genesis/utils/mjcf.py](genesis/utils/mjcf.py)
- [genesis/utils/urdf.py](genesis/utils/urdf.py)
- [tests/core/test_misc.py](tests/core/test_misc.py)
- [tests/core/test_utils.py](tests/core/test_utils.py)
- [tests/parsers/conftest.py](tests/parsers/conftest.py)
- [tests/parsers/test_mesh.py](tests/parsers/test_mesh.py)
- [tests/parsers/test_usd.py](tests/parsers/test_usd.py)
- [tests/rendering/test_offscreen.py](tests/rendering/test_offscreen.py)
- [tests/rigid/conftest.py](tests/rigid/conftest.py)
- [tests/rigid/test_asset_loading.py](tests/rigid/test_asset_loading.py)
- [tests/rigid/test_heterogeneous.py](tests/rigid/test_heterogeneous.py)

</details>



Genesis provides a robust framework for importing, processing, and manipulating diverse 3D asset formats, translating robotics-standard URDFs, industry-standard USD models, and web-standard GLTF/GLB files into a unified internal representation used across all multi-physics solvers [genesis/utils/urdf.py:57-90](), [genesis/utils/mjcf.py:65-71](), [tests/parsers/test_usd.py:69-74](). This system is supported by mathematical and geometric utility libraries located in `genesis/utils/` that handle spatial transformations, kinematic tree ordering, and caching [genesis/utils/geom.py:1-15](), [genesis/utils/urdf.py:93-132]().

## Supported Asset Formats

Genesis abstracts asset loading through morphology option classes (`Morph`), allowing a single file to be ingested as a rigid body, particle system, or continuum entity [genesis/options/morphs.py:70-157]().

| Format Category | Supported Extensions | Primary Code Handler / Reference |
| :--- | :--- | :--- |
| **Robotics** | `.urdf`, `.xacro`, `.xml` (MJCF) | `genesis/utils/urdf.py`, `genesis/utils/mjcf.py` [genesis/utils/urdf.py:57-90](), [genesis/utils/mjcf.py:65-71]() |
| **Industry 3D** | `.usd`, `.usda`, `.usdc`, `.usdz` | `genesis/utils/usd/` [tests/parsers/test_usd.py:69-74]() |
| **Exchange** | `.glb`, `.gltf` | `genesis/utils/gltf.py` [genesis/utils/gltf.py:50-87]() |
| **Geometry** | `.obj`, `.stl`, `.dae` | `genesis/utils/mesh.py` [tests/parsers/test_mesh.py:31-31]() |

Sources: [genesis/utils/urdf.py:57-90](), [genesis/utils/mjcf.py:65-71](), [genesis/utils/gltf.py:50-87](), [tests/parsers/test_usd.py:69-74]()

## Asset Processing & Caching Pipeline

The ingestion pipeline converts raw files into simulation-ready meshes using `trimesh` and specialized processors such as CoACD for convex decomposition and TetGen for tetrahedralization [genesis/utils/mesh.py:1-36](), [genesis/engine/entities/rigid_entity/description.py:111-124](). To eliminate redundant computational overhead during scene initialization, Genesis implements an SHA256 hashing cache [genesis/utils/mesh.py:39-45]().

### Geometry Processing Flow
```mermaid
graph TD
    RawFile["RawFile_obj_urdf_glb"] --> TrimeshLoad["trimesh_load"]
    TrimeshLoad --> ProcType{"ProcessingType"}
    ProcType -- "RigidCollision" --> CoACD["CoACD_ConvexDecomposition"]
    ProcType -- "FEMSoft" --> TetGen["TetGen_Tetrahedralization"]
    ProcType -- "Particles" --> Sample["ParticleSampling"]
    CoACD --> CacheCVX["Cache_cvx"]
    TetGen --> CacheTET["Cache_tet"]
    Sample --> CachePTC["Cache_ptc"]
    CacheCVX & CacheTET & CachePTC --> EntityCreate["EntityCreation"]
```
Sources: [genesis/utils/mesh.py:1-36](), [genesis/engine/mesh.py:70-130]()

- **`.cvx`**: Convex decomposition output files [genesis/utils/mesh.py:24]().
- **`.tet`**: Tetrahedral volume meshes for FEM and PBD solvers [genesis/utils/mesh.py:31]().
- **`.gsd`**: Signed Distance Field (SDF) grid representations for broad/narrowphase collision queries [genesis/utils/mesh.py:27](), [genesis/engine/entities/rigid_entity/description.py:76-130]().
- **`.ptc`**: Pre-sampled particle coordinate files for continuum models [genesis/utils/mesh.py:28]().

Sources: [genesis/utils/mesh.py:21-36](), [genesis/engine/entities/rigid_entity/description.py:76-130]()

## Detailed Documentation

### [URDF, MJCF & XACRO Parsing](#8.1)
Handles the import of XML-based scene and robot descriptions. It details the MuJoCo XML bridge (`build_model`) [genesis/utils/mjcf.py:65-71](), XACRO macro expansion (`load_xacro`) [genesis/utils/urdf.py:57-90](), depth-first link re-ordering (`order_links_depth_first`) [genesis/utils/urdf.py:93-132](), and fixed-link collapsing [genesis/utils/urdf.py:156-159]().
For details, see [URDF, MJCF & XACRO Parsing](#8.1).

### [USD & GLTF/GLB Asset Support](#8.2)
Covers modern scene file ingestion. It describes the USD parsing pipeline (`UsdContext`, prim traversal) [tests/parsers/test_usd.py:21-26](), GLTF mesh and PBR material decoding (`parse_glb_material`) [genesis/utils/gltf.py:136-180](), Y-up to Z-up coordinate system conversions [tests/parsers/test_mesh.py:148-207](), and mesh caching mechanisms [genesis/utils/mesh.py:21-36]().
For details, see [USD & GLTF/GLB Asset Support](#8.2).

### [Geometry & Math Utilities](#8.3)
Documents `genesis/utils/geom.py`, which provides the core mathematical operations for the engine [genesis/utils/geom.py:1-15](). It details differentiable quaternion, rotation matrix, and Euler angle conversions, polar decomposition routines, SLERP interpolation, and multi-backend execution dispatch across NumPy, PyTorch, and Quadrants [genesis/utils/geom.py:58-205](), [tests/core/test_utils.py:118-170]().
For details, see [Geometry & Math Utilities](#8.3).

## System Entity Map

The following diagram associates high-level asset configuration structures with their underlying code entities and utility modules.

```mermaid
classDiagram
    class Morph {
        <<genesis.options.morphs>>
        +pos: Vec3F
        +quat: UnitVec4
        +collision: bool
        +_resolve_orientation()
    }
    class URDFMorph {
        <<genesis.options.morphs>>
        +file: str
        +fixed: bool
        +merge_fixed_links: bool
    }
    class MJCFMorph {
        <<genesis.options.morphs>>
        +file: str
        +exclude_ground_plane: bool
    }
    class Mesh {
        <<genesis.engine.mesh>>
        +trimesh: Trimesh
        +convexify()
        +watertighten()
    }
    class UsdContext {
        <<genesis.utils.usd.usd_context>>
        +_stage: UsdStage
        +get_prim_id()
    }

    Morph <|-- URDFMorph
    Morph <|-- MJCFMorph
    URDFMorph --> Mesh : "parses into"
    MJCFMorph --> Mesh : "parses into"
    UsdContext --> Mesh : "extracts geometry"
```
Sources: [genesis/options/morphs.py:70-157](), [genesis/utils/urdf.py:135-155](), [genesis/utils/mjcf.py:65-100](), [tests/parsers/test_usd.py:21-26]()

---

# Page: URDF, MJCF & XACRO Parsing

# URDF, MJCF & XACRO Parsing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/assets/urdf/plane/plane.urdf](genesis/assets/urdf/plane/plane.urdf)
- [genesis/assets/urdf/plane/plane_light.urdf](genesis/assets/urdf/plane/plane_light.urdf)
- [genesis/engine/entities/rigid_entity/description.py](genesis/engine/entities/rigid_entity/description.py)
- [genesis/ext/urdfpy/urdf.py](genesis/ext/urdfpy/urdf.py)
- [genesis/ext/urdfpy/utils.py](genesis/ext/urdfpy/utils.py)
- [genesis/utils/mjcf.py](genesis/utils/mjcf.py)
- [genesis/utils/urdf.py](genesis/utils/urdf.py)
- [tests/rigid/conftest.py](tests/rigid/conftest.py)
- [tests/rigid/test_asset_loading.py](tests/rigid/test_asset_loading.py)
- [tests/rigid/test_heterogeneous.py](tests/rigid/test_heterogeneous.py)

</details>



## Purpose and Scope
This page details how Genesis ingests, parses, and transforms robotic asset files—specifically **URDF**, **MJCF**, and **XACRO**—into Genesis's internal link, joint, and geometry representations. This subsystem relies on an intermediate MuJoCo bridge (`[genesis/utils/mjcf.py:65-168]()`), fixed-link merging routines (`[genesis/utils/urdf.py:156-159]()`), automated depth-first topology ordering (`[genesis/utils/urdf.py:93-132]()`), and the embedded `urdfpy` extension (`[genesis/ext/urdfpy/urdf.py:16-41]()`).

---

## Parsing Pipeline Overview

When a user passes a morph object to `gs.Scene.add_entity()`, the entity initiates its loading sequence, routing the asset file through `gs.utils.mjcf.build_model()` or `gs.utils.urdf.parse_urdf()`. 

### Asset Ingestion and Conversion Pipeline
```mermaid
graph TD
    AssetFile["RawAssetFile_URDF_MJCF_XACRO"] -->|"gs.Scene.add_entity()"| BuildModel["gs.utils.mjcf.build_model"]
    BuildModel --> CheckFormat{"IsURDFOrXacro"}
    CheckFormat -->|"Yes"| LoadXacro["gs.utils.urdf.load_xacro"]
    LoadXacro --> ParseUrdf["urdfpy.URDF._from_xml"]
    CheckFormat -->|"No"| MujocoParser["mujoco.MjModel.from_xml_string"]
    ParseUrdf --> MergeLinks["gs.utils.urdf.merge_fixed_links"]
    MergeLinks --> MujocoParser
    MujocoParser --> InternalRep["InternalLinkJointGeomInfo"]
```
**Sources:** `[genesis/utils/mjcf.py:65-168]`, `[genesis/utils/urdf.py:57-90]`, `[genesis/utils/urdf.py:135-159]()`

---

## The MuJoCo Bridge

Genesis leverages the `mujoco` Python bindings as a robust parsing and compilation backend for standard XML files via `gs.utils.mjcf.build_model` `[genesis/utils/mjcf.py:65-168]()`.

### Key Processing Steps in `build_model`
1. **Recursive Inclusion**: Parses `<include>` tags in MJCF assets, flattening sub-models and rewriting mesh paths relative to the top-level asset directory `[genesis/utils/mjcf.py:102-119]()`.
2. **Path Resolution**: Computes absolute asset search paths for meshes and textures using `assetdir`, `meshdir`, and `texturedir` compiler directives `[genesis/utils/mjcf.py:134-137]()`.
3. **Compiler Overrides**: For URDF inputs, enforces specific compilation parameters such as `fusestatic="false"`, `inertiafromgeom="false"`, and `autolimits="true"` to align with the `RigidSolver` `[genesis/utils/mjcf.py:167-172]()`.
4. **Time Constants**: Assigns default constraint solver parameters (e.g., `solref`, `solreflimit`) to `MIN_TIMECONST` if unspecified, preventing numerical singularities `[genesis/utils/mjcf.py:140-155]()`.

**Sources:** `[genesis/utils/mjcf.py:25-168]()`

---

## Fixed-Link Merging

To optimize simulation throughput, Genesis supports fusing rigid bodies connected by fixed joints into single links, thereby reducing active degrees of freedom (DoFs).

The function `merge_fixed_links()` traverses the kinematic hierarchy, aggregates mass and inertia tensors via `compose_inertial_properties`, and re-parents associated visual and collision geometries `[genesis/utils/urdf.py:156-159]()`.

**Sources:** `[genesis/utils/urdf.py:156-159]()`, `[genesis/engine/entities/rigid_entity/description.py:1-54]()`

---

## Frame Alignment and Inertia Computation

Genesis requires link representations to be ordered depth-first so that parent nodes precede their children in memory buffers, optimizing Forward Kinematics (FK) and factorization blocks.

### Topology Ordering and Entity Mapping
```mermaid
graph TD
    subgraph NaturalLanguageSpace
        UserInput["UserURDFModel"]
        LinkHierarchy["KinematicTreeSubtree"]
    end
    subgraph CodeEntitySpace
        RawInfo["l_infos_and_j_infos"]
        OrderFunc["gs.utils.urdf.order_links_depth_first"]
        EntityClass["KinematicEntity_RigidEntity"]
        SolverBuffer["RigidSolver_StateBuffers"]
    end
    UserInput --> RawInfo
    LinkHierarchy --> RawInfo
    RawInfo --> OrderFunc
    OrderFunc -->|"ordered_links_idx"| EntityClass
    EntityClass --> SolverBuffer
```
**Sources:** `[genesis/utils/urdf.py:93-132]`, `[genesis/engine/entities/rigid_entity/description.py:1-54]()`

### Inertia Handling
When inertial properties are missing from authored assets, Genesis computes them directly from geometry dimensions or applies default density parameters (`RHO_ROBOT`, `RHO_OBJECT`, `RHO_MUJOCO`) `[genesis/engine/entities/rigid_entity/description.py:39-54]()`.

**Sources:** `[genesis/utils/urdf.py:93-132]`, `[genesis/engine/entities/rigid_entity/description.py:39-54]()`

---

## XACRO Expansion

XACRO files are processed prior to URDF parsing using the external `xacro` library within `gs.utils.urdf.load_xacro` `[genesis/utils/urdf.py:57-90]()`.

1. **Macro & Property Resolution**: Expands all properties, substitution arguments, and conditionals via `xacro.process_file()` `[genesis/utils/urdf.py:80]()`.
2. **Absolute Path Mapping**: Converts relative mesh filenames into absolute paths using `urdfpy.utils.get_filename()` before serializing to an in-memory `urdfpy.URDF` object `[genesis/utils/urdf.py:83-90]()`.

**Sources:** `[genesis/utils/urdf.py:57-90]()`

---

## Implementation Details: `urdfpy` Extension

Genesis embeds a customized fork of `urdfpy` under `genesis.ext.urdfpy` to manage object-oriented URDF deserialization.

| Class Name | Module Path | Primary Role |
| :--- | :--- | :--- |
| `URDF` | `genesis.ext.urdfpy.urdf` | Root container holding lists of `links`, `joints`, and `materials` |
| `Link` | `genesis.ext.urdfpy.urdf` | Represents a link segment with `inertial`, `visuals`, and `collisions` |
| `Joint` | `genesis.ext.urdfpy.urdf` | Defines kinematic joints specifying `parent`, `child`, `limit`, and `axis` |
| `Inertial` | `genesis.ext.urdfpy.urdf` | Encapsulates mass properties (`mass`, `inertia`, `origin`) |

**Sources:** `[genesis/ext/urdfpy/urdf.py:1-41]()`, `[genesis/utils/urdf.py:135-155]()`

---

# Page: USD & GLTF/GLB Asset Support

# USD & GLTF/GLB Asset Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/contributing/USD_PARSER.md](.github/contributing/USD_PARSER.md)
- [.github/workflows/alarm.yml](.github/workflows/alarm.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/generic.yml](.github/workflows/generic.yml)
- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/scripts/production_build.sh](.github/workflows/scripts/production_build.sh)
- [.gitignore](.gitignore)
- [examples/usd/import_stage.py](examples/usd/import_stage.py)
- [examples/usd/kitchen.py](examples/usd/kitchen.py)
- [genesis/options/surfaces.py](genesis/options/surfaces.py)
- [genesis/options/textures.py](genesis/options/textures.py)
- [genesis/utils/collision.py](genesis/utils/collision.py)
- [genesis/utils/gltf.py](genesis/utils/gltf.py)
- [genesis/utils/usd/UsdParserSpec.md](genesis/utils/usd/UsdParserSpec.md)
- [genesis/utils/usd/usd_bake.py](genesis/utils/usd/usd_bake.py)
- [genesis/utils/usd/usd_context.py](genesis/utils/usd/usd_context.py)
- [genesis/utils/usd/usd_geometry.py](genesis/utils/usd/usd_geometry.py)
- [genesis/utils/usd/usd_rigid_entity.py](genesis/utils/usd/usd_rigid_entity.py)
- [genesis/utils/usd/usd_stage.py](genesis/utils/usd/usd_stage.py)
- [genesis/utils/usd/usd_utils.py](genesis/utils/usd/usd_utils.py)
- [tests/core/test_misc.py](tests/core/test_misc.py)
- [tests/parsers/conftest.py](tests/parsers/conftest.py)
- [tests/parsers/test_mesh.py](tests/parsers/test_mesh.py)
- [tests/parsers/test_usd.py](tests/parsers/test_usd.py)
- [tests/rendering/test_offscreen.py](tests/rendering/test_offscreen.py)

</details>



Genesis provides comprehensive support for modern 3D asset formats, specifically Universal Scene Description (USD/USDZ) and GL Transmission Format (GLTF/GLB). The asset pipeline is designed to handle complex kinematic chains, PBR (Physically Based Rendering) materials, and efficient geometry processing for various physics solvers.

## 1. USD/USDZ Import Pipeline

The USD import pipeline is managed through a centralized `UsdContext` and specialized parsing utilities. It supports loading full stages, including rigid bodies, joints, and complex geometry.

### 1.1. UsdContext
The `UsdContext` class serves as the orchestrator for USD parsing. It handles stage opening, coordinate system detection (Y-up vs. Z-up), and unit scaling [genesis/utils/usd/usd_context.py:68-91]().

Key responsibilities include:
*   **USDZ Decompression**: Automatically unpacks `.usdz` archives into a cache directory using `Sdf.ZipFile`. It ensures the first file in the package is a valid USD file [genesis/utils/usd/usd_context.py:32-55]().
*   **Transform Computation**: Resolves local-to-world transformations while accounting for the stage's `upAxis` and `metersPerUnit` [genesis/utils/usd/usd_context.py:141-143]().
*   **Omniverse Kit Integration**: If `omni.kit_app` is available and CUDA is detected, Genesis can perform material baking to ensure complex MDL materials are correctly converted to PBR textures [genesis/utils/usd/usd_context.py:99-109]().

### 1.2. Rigid Entity & Joint Parsing
The `usd_rigid_entity.py` module extracts kinematic trees from USD stages.

*   **Joint Detection**: The `_detect_generic_joint_type` function analyzes generic `PhysicsJoint` prims to determine their type (Revolute, Prismatic, Spherical, Fixed, or Free) by inspecting `DriveAPI` and `LimitAPI` configurations [genesis/utils/usd/usd_rigid_entity.py:83-120]().
*   **Link Properties**: Mass, center of mass, and diagonal inertia are extracted via the `UsdPhysics.MassAPI` and helper utilities like `usd_mass_to_float` and `usd_inertia_to_numpy` [genesis/utils/usd/usd_rigid_entity.py:22-29]().
*   **Coordinate Alignment**: Joint axes and positions are transformed from the USD local frames into the Genesis internal coordinate frame using `_parse_joint_axis_pos`, which handles `body0`/`body1` anchor relationships [genesis/utils/usd/usd_rigid_entity.py:123-162]().

### 1.3. Geometry & Mesh Extraction
The `usd_geometry.py` module processes `UsdGeom.Gprim` entities via `parse_prim_geoms` [genesis/utils/usd/usd_geometry.py:38-48]().

*   **Approximation Overrides**: Genesis maps `UsdPhysics.MeshCollisionAPI` tokens (e.g., `convexHull`, `convexDecomposition`) to internal collision post-processing flags like `convexify` and `decompose_error_threshold` [genesis/utils/usd/usd_geometry.py:18-24]().
*   **Mesh Triangulation**: Handles polygonal meshes by processing `FaceVertexCounts` and `FaceVertexIndices`. If `points_faces_varying` is detected (where normals/UVs are per-face-vertex), the mesh is rearranged to ensure data alignment [genesis/utils/usd/usd_geometry.py:94-108]().
*   **Geom Subsets**: Supports `UsdGeom.Subset`, allowing different materials to be applied to different parts of a single mesh by creating separate `subset_infos` [genesis/utils/usd/usd_geometry.py:110-133]().
*   **UV Processing**: Automatically flips the V-coordinate (`1.0 - uv[:, 1]`) to match standard OpenGL/Genesis conventions [genesis/utils/usd/usd_geometry.py:135-151]().

Title: USD Parsing Logic
```mermaid
graph TD
    A["gs.morphs.USD"] --> B["UsdContext"]
    B --> C{"Is .usdz?"}
    C -- "Yes" --> D["decompress_usdz"]
    C -- "No" --> E["Usd.Stage.Open"]
    D --> E
    E --> F["_parse_link"]
    E --> G["_detect_generic_joint_type"]
    E --> H["parse_prim_geoms"]
    F --> I["RigidEntity Generation"]
    G --> I
    H --> I
    I --> J["Mesh Caching (SHA256)"]
```
Sources: [genesis/utils/usd/usd_context.py:68-143](), [genesis/utils/usd/usd_rigid_entity.py:83-183](), [genesis/utils/usd/usd_geometry.py:38-165]()

---

## 2. GLTF/GLB Parsing

Genesis uses `pygltflib` to parse GLTF and GLB files, focusing on extracting high-fidelity PBR material data and mesh geometry [genesis/utils/gltf.py:9-10]().

### 2.1. Material Extraction
The `parse_glb_material` function maps GLTF material properties to the Genesis `Surface` model [genesis/utils/gltf.py:136-206]().

| GLTF Property | Genesis Mapping | Encoding |
| :--- | :--- | :--- |
| `baseColorTexture` | `surface.texture` | sRGB [genesis/utils/gltf.py:182]() |
| `metallicRoughnessTexture` | `metallic_texture` (B channel), `roughness_texture` (G channel) | Linear [genesis/utils/gltf.py:149-162]() |
| `normalTexture` | `normal_texture` | Linear [genesis/utils/gltf.py:118]() |
| `emissiveTexture` | `emissive_texture` | sRGB [genesis/utils/gltf.py:206]() |

### 2.2. Coordinate Conversion
GLTF uses a Y-up coordinate system. Genesis provides utilities in `genesis/utils/gltf.py` to extract buffer data from accessors and convert images from URIs to PIL objects for processing [genesis/utils/gltf.py:43-91](). The `Surface` class and texture objects then handle the PBR data for rendering [genesis/options/surfaces.py:21-77]().

Sources: [genesis/utils/gltf.py:43-206](), [genesis/options/surfaces.py:21-77]()

---

## 3. Mesh Caching System

To avoid redundant processing of heavy assets (convex decomposition, tetrahedralization, etc.), Genesis implements a robust caching system keyed by SHA256 hashes.

### 3.1. Particle Sampling Cache
The `trimesh_to_particles_simple` and `trimesh_to_particles_pbs` functions use a mesh-based hashing system (`msu.get_ptc_cache`) to store and retrieve sampled particle positions (`.ptc` files) [genesis/utils/particle.py:53-60]().

### 3.2. Cache File Formats
Processed assets are stored in specific directories within the user's cache folder, managed by utilities that identify files by their content hash:

*   **.cvx**: Results of convex decomposition (e.g., via `coacd`).
*   **.tet**: Tetrahedral meshes for FEM solvers.
*   **.rm**: Remeshed surface geometry.
*   **.ptc**: Sampled particle positions for MPM/SPH solvers [genesis/utils/particle.py:62-73]().

Title: Geometry Processing and Caching
```mermaid
graph LR
    subgraph NaturalLanguageSpace
        A["Input Mesh File"]
        B["Particle Sampler"]
        C["Convex Hull"]
    end

    subgraph CodeEntitySpace
        A --> D["trimesh.base.Trimesh"]
        D --> E["msu.get_ptc_cache"]
        E --> F["SHA256 Hash"]
        F --> G["trimesh_to_particles_simple"]
        F --> H["trimesh_to_particles_pbs"]
        
        G -- "Save/Load" --> I[".ptc File"]
        H -- "Save/Load" --> I
    end
```
Sources: [genesis/utils/particle.py:47-73](), [genesis/utils/particle.py:76-159]()

---

## 4. Summary of Key Classes & Functions

| Entity | Location | Role |
| :--- | :--- | :--- |
| `UsdContext` | `genesis/utils/usd/usd_context.py` | Manages USD stage lifecycle, transforms, and baking [genesis/utils/usd/usd_context.py:68]() |
| `Surface` | `genesis/options/surfaces.py` | Encapsulates visual information (PBR) for rendering [genesis/options/surfaces.py:21]() |
| `Texture` | `genesis/options/textures.py` | Base class for color and image-based texture maps [genesis/options/textures.py:20]() |
| `parse_glb_material` | `genesis/utils/gltf.py` | Extracts PBR textures and factors from GLB files [genesis/utils/gltf.py:136]() |
| `trimesh_to_particles_pbs` | `genesis/utils/particle.py` | Physics-based particle sampler with caching [genesis/utils/particle.py:76]() |

Sources: [genesis/utils/usd/usd_context.py:68-130](), [genesis/options/surfaces.py:21-77](), [genesis/options/textures.py:20-55](), [genesis/utils/gltf.py:136-206](), [genesis/utils/particle.py:76-159]()

---

# Page: Geometry & Math Utilities

# Geometry & Math Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/ext/isaacgym/terrain_utils.py](genesis/ext/isaacgym/terrain_utils.py)
- [genesis/logging/logger.py](genesis/logging/logger.py)
- [genesis/typing.py](genesis/typing.py)
- [genesis/utils/geom.py](genesis/utils/geom.py)
- [genesis/utils/ring_buffer.py](genesis/utils/ring_buffer.py)
- [genesis/utils/simt.py](genesis/utils/simt.py)
- [genesis/utils/terrain.py](genesis/utils/terrain.py)
- [tests/core/test_utils.py](tests/core/test_utils.py)
- [tests/rigid/test_terrain.py](tests/rigid/test_terrain.py)

</details>



The `genesis/utils/geom.py` library serves as the central hub for spatial transformations, rotation conversions, polar decomposition, SLERP, and geometric computations in Genesis. It is designed with a multi-backend dispatch pattern that allows the same geometric logic to execute across **NumPy** (CPU), **PyTorch** (Differentiable GPU), and **Quadrants** (JIT-compiled kernels). This ensures exact consistency between high-level Python API calls and low-level physics solver kernels. In addition to core geometry, Genesis provides specialized utility modules for terrain generation (`genesis/utils/terrain.py`), tensor ring buffering (`genesis/utils/ring_buffer.py`), and SIMT warp/subgroup primitives (`genesis/utils/simt.py`).

Sources: [genesis/utils/geom.py:1-206](), [genesis/utils/terrain.py:18-154](), [genesis/utils/ring_buffer.py:6-158](), [genesis/utils/simt.py:4-130]()

---

## Multi-Backend Dispatch Pattern

Genesis employs a unified interface for geometry functions. Functions defined in `genesis/utils/geom.py` check input types and dispatch to NumPy, PyTorch, or Quadrants implementations. The Quadrants backend uses the `@qd.func` decorator to define kernels that run inside JIT-compiled simulation loops [genesis/utils/geom.py:18-34]().

### Code Entity Mapping

**Diagram: Geometry Backend Dispatch**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Rot["RotationConversions"]
        Trans["RigidTransformations"]
        Decomp["PolarDecomposition"]
    end

    subgraph "CodeEntitySpace"
        Dispatch["BackendDispatcherLogic"]
        
        subgraph "NumPyBackend"
            NP_F["ndarrayFunctions"]
        end
        
        subgraph "PyTorchBackend"
            TC_F["TensorFunctions"]
        end
        
        subgraph "QuadrantsBackend"
            QD_F["qd_funcImplementations"]
            QD_K["qd_kernelWrappers"]
        end
    end

    Rot --> Dispatch
    Trans --> Dispatch
    Decomp --> Dispatch
    
    Dispatch -- "ndarray" --> NP_F
    Dispatch -- "Tensor" --> TC_F
    Dispatch -- "qd_func" --> QD_F
    QD_F --> QD_K
```
Sources: [genesis/utils/geom.py:18-34](), [tests/core/test_utils.py:118-171]()

---

## Rotation Conversions & Adjoints

The library provides comprehensive conversions between primary rotation representations: quaternions $[w, x, y, z]$, intrinsic $x-y-z$ Euler angles, $3 \times 3$ rotation matrices, rotation vectors (axis-angle), and 6D representations.

### Key Conversion Functions
| Conversion | Quadrants Equivalent | Implementation Detail |
| :--- | :--- | :--- |
| Euler $\rightarrow$ Quat | `qd_xyz_to_quat` | Intrinsic x-y-z conversion [genesis/utils/geom.py:87-106]() |
| Quat $\rightarrow$ Matrix | `qd_quat_to_R` | Converts quaternion to $3 \times 3$ rotation matrix [genesis/utils/geom.py:203-206]() |
| Matrix $\rightarrow$ Euler | `qd_R_to_xyz` | Handles gimbal lock via epsilon threshold [genesis/utils/geom.py:110-125]() |
| RotVec $\rightarrow$ Quat | `qd_rotvec_to_quat` | Uses squared norm (`norm_sqr`) to prevent NaN gradients, with first-order normalization [genesis/utils/geom.py:152-174]() |
| RotVec $\rightarrow$ Matrix | `qd_rotvec_to_R` | Implements Rodrigues' rotation formula [genesis/utils/geom.py:129-148]() |

**Implementation Note:** In Quadrants, `qd_rotvec_to_quat` utilizes `norm_sqr` instead of `norm` to avoid NaN gradients during backpropagation when $\theta = 0$ [genesis/utils/geom.py:155-157](). It applies first-order normalization (`quat *= 0.5 * (3.0 - quat.norm_sqr())`) [genesis/utils/geom.py:170-170](). For autodiff workflows, `qd_rotvec_to_quat_grad_rotvec` computes the explicit adjoint with respect to the rotation vector [genesis/utils/geom.py:178-200]().

Sources: [genesis/utils/geom.py:87-206]()

---

## Transformation Utilities & Optimized Operations

Genesis handles rigid body transformations using split translation and quaternion pairs, avoiding full homogeneous matrix allocations where possible.

### Optimized Transformation Flow
The `qd_transform_by_quat_fast` function performs vector rotation using cross products, avoiding numerical drift associated with non-normalized quaternions [genesis/utils/geom.py:58-76]().

**Diagram: Optimized Transformation Data Flow**
```mermaid
graph LR
    subgraph "Inputs"
        V["Vectorv"]
        Q["Quatqwqxqyqz"]
    end

    subgraph "InternalLogic"
        U["uVectorqxqyz"]
        T["t2.0ucrossv"]
        Res["vqwtuprost"]
    end

    V --> T
    Q --> U
    U --> T
    T --> Res
    Q --> Res
    V --> Res
```
Sources: [genesis/utils/geom.py:58-84]()

- **`qd_i_cross_vec` / `qd_j_cross_vec` / `qd_k_cross_vec`**: Optimized cross products with basis vectors [genesis/utils/geom.py:43-55]().
- **`qd_transform_by_trans_quat_fast`**: Combines rotation and translation [genesis/utils/geom.py:79-84]().
- **Polar Decomposition & SLERP**: Used in kinematics and interpolation routines (tested in `tests/core/test_utils.py:89-114`) for orthogonal matrix projections and smooth quaternion interpolation.

Sources: [genesis/utils/geom.py:43-84](), [tests/core/test_utils.py:89-114]()

---

## Terrain Generation Pipeline (`genesis/utils/terrain.py`)

The `parse_terrain` function parses `gs.morphs.Terrain` configurations and generates heightfields and meshes [genesis/utils/terrain.py:18-38](). 

### Supported Subterrain Types
- **Flat Terrain** [genesis/utils/terrain.py:89-90]()
- **Fractal Terrain**: Multi-level fractional Brownian motion noise (`fractal_terrain`) [genesis/utils/terrain.py:91-96](), [genesis/ext/isaacgym/terrain_utils.py:14-40]()
- **Random Uniform Terrain**: Noise smoothed via `cubic_spline_1d` (`random_uniform_terrain`) [genesis/utils/terrain.py:97-104](), [genesis/ext/isaacgym/terrain_utils.py:43-90]()
- **Sloped & Pyramid Sloped Terrain** [genesis/utils/terrain.py:105-114](), [genesis/ext/isaacgym/terrain_utils.py:93-145]()
- **Discrete Obstacles & Wave Terrain** [genesis/utils/terrain.py:115-128]()
- **Stairs & Pyramid Stairs Terrain** [genesis/utils/terrain.py:129-140]()
- **Stepping Stones Terrain** [genesis/utils/terrain.py:141-148]()

It caches generated heightfields to disk (`get_gnd_path`) to accelerate environment initialization [genesis/utils/terrain.py:40-63]().

Sources: [genesis/utils/terrain.py:18-154](), [genesis/ext/isaacgym/terrain_utils.py:14-145]()

---

## Tensor Ring Buffers (`genesis/utils/ring_buffer.py`)

`TensorRingBuffer` provides an efficient rolling buffer for `torch.Tensor`s without reallocating tensor memory at every simulation step [genesis/utils/ring_buffer.py:6-8]().

### Key Methods
- **`__init__(N, shape, dtype, buffer, idx)`**: Allocates or wraps a buffer of capacity `N` [genesis/utils/ring_buffer.py:25-45]().
- **`at(idx, *others_idx, copy, per_row)`**: Retrieves elements relative to the most recent update pointer, supporting advanced indexing and per-row slicing [genesis/utils/ring_buffer.py:46-90]().
- **`set(tensor)`**: Writes the given tensor into the current ring slot [genesis/utils/ring_buffer.py:102-112]().
- **`rotate()`**: Advances the internal index pointer modulo `N` [genesis/utils/ring_buffer.py:113-117]().
- **`__getitem__()`**: Enables slice-based sub-buffering views [genesis/utils/ring_buffer.py:128-158]().

Sources: [genesis/utils/ring_buffer.py:6-158]()

---

## SIMT & Subgroup Helpers (`genesis/utils/simt.py`)

The `genesis/utils/simt.py` module exposes Quadrants-based SIMT warp and subgroup primitives optimized for GPU parallel reduction and segmented operations [genesis/utils/simt.py:4-130]().

### Key Primitives
- **`qd_block_sum` / `qd_block_min` / `qd_block_max`**: Subgroup reduce-all operations across block lanes [genesis/utils/simt.py:4-17](), [genesis/utils/simt.py:30-48]().
- **`qd_block_scan`**: Inclusive prefix sum over warp lanes [genesis/utils/simt.py:19-28]().
- **`qd_lane_vector_get`**: Broadcasts vector components across block lanes [genesis/utils/simt.py:50-63]().
- **`qd_segment_bounds`, `qd_segmented_sum`, `qd_segmented_min`, `qd_segment_add`**: Segmented reduction primitives for handling variable-length contact and constraint chunks within warp threads [genesis/utils/simt.py:66-130]().

Sources: [genesis/utils/simt.py:4-130]()

---

# Page: Reinforcement Learning & Robotics Examples

# Reinforcement Learning & Robotics Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/locomotion/go2_env.py](examples/locomotion/go2_env.py)
- [examples/locomotion/go2_eval.py](examples/locomotion/go2_eval.py)
- [examples/locomotion/go2_train.py](examples/locomotion/go2_train.py)
- [examples/rigid/accelerometer_duck.py](examples/rigid/accelerometer_duck.py)
- [examples/rigid/accelerometer_franka.py](examples/rigid/accelerometer_franka.py)
- [examples/rigid/control_franka.py](examples/rigid/control_franka.py)
- [examples/rigid/control_mesh.py](examples/rigid/control_mesh.py)
- [examples/rigid/merge_entities.py](examples/rigid/merge_entities.py)
- [examples/rigid/set_phys_attr.py](examples/rigid/set_phys_attr.py)
- [examples/speed_benchmark/anymal_c.py](examples/speed_benchmark/anymal_c.py)
- [examples/tutorials/control_your_robot.py](examples/tutorials/control_your_robot.py)
- [examples/tutorials/position_control_comparison.py](examples/tutorials/position_control_comparison.py)
- [tests/test_examples.py](tests/test_examples.py)

</details>



Genesis is designed as a high-performance simulation platform for robotics and reinforcement learning (RL). By leveraging a massively parallelized architecture, it enables the training of complex behaviors—such as legged locomotion, vision-based manipulation, and agile drone flight—directly on the GPU.

This page provides an overview of how Genesis integrates with RL frameworks and specialized robotics controllers. For detailed implementations, refer to the child pages linked in each section.

## Integration Overview

Genesis provides a high-level `gs.Scene` API that allows users to initialize thousands of environments simultaneously using the `n_envs` parameter in `scene.build()` [examples/locomotion/go2_env.py:74-74](). This parallelization is critical for sample-efficient RL training, allowing the simulation to scale across GPU resources.

### Typical RL Workflow
1. **Environment Definition**: Subclassing or wrapping Genesis in a class (e.g., `Go2Env`, `HoverEnv`, `GraspEnv`) that manages a `gs.Scene` [examples/loc0motion/go2_env.py:35-56]().
2. **Scene Construction**: Adding entities like `gs.morphs.URDF`, `gs.morphs.Drone`, or `gs.morphs.Plane` [examples/locomotion/go2_env.py:59-72]().
3. **Observation & Reward Shaping**: Defining tensors for states (position, velocity, sensor data) and calculating rewards based on task objectives [examples/locomotion/go2_env.py:103-145]().
4. **Policy Training**: Interfacing with libraries like `rsl-rl` to run On-Policy algorithms such as PPO [examples/locomotion/go2_train.py:12-12]().

### RL Architecture Diagram

The following diagram illustrates the relationship between the Genesis simulation environment and the RL training loop.

"RL Training Pipeline"
```mermaid
graph LR
    subgraph "Training_Loop_rsl_rl"
        "OnPolicyRunner"["OnPolicyRunner"]
        "PPO_Algorithm"["PPO Algorithm"]
    end

    subgraph "Genesis_Environment"
        "gs_Scene"["gs.Scene (n_envs=B)"]
        "RigidEntity"["RigidEntity (Robot)"]
        "Reward_Funcs"["_reward_functions"]
        "Obs_Buffers"["Observation Buffers"]
    end

    "OnPolicyRunner" -- "actions" --> "gs_Scene"
    "gs_Scene" -- "step()" --> "RigidEntity"
    "RigidEntity" -- "get_pos/get_vel" --> "Obs_Buffers"
    "Obs_Buffers" -- "observations" --> "OnPolicyRunner"
    "RigidEntity" -- "state" --> "Reward_Funcs"
    "Reward_Funcs" -- "rewards" --> "OnPolicyRunner"
    "OnPolicyRunner" -- "optimize" --> "PPO_Algorithm"
```
Sources: [examples/locomotion/go2_train.py:164-173](), [examples/locomotion/go2_env.py:15-165]()

---

## Locomotion (Quadruped & Humanoid)

Genesis supports high-frequency articulated body dynamics required for legged locomotion. The `Go2Env` example demonstrates training a Unitree Go2 robot to walk using PD control (`set_dofs_kp`, `set_dofs_kv`) [examples/locomotion/go2_env.py:85-86]().

Key features include:
* **Parallel Execution**: Running thousands of instances of robots like Go2 or ANYmal in parallel [examples/speed_benchmark/anymal_c.py:28-29]().
* **Control Frequency**: Matching real-world robot control loops (e.g., 50Hz) while maintaining high-fidelity physics substeps [examples/locomotion/go2_env.py:24-39]().
* **Reward Shaping**: Penalizing high action rates and base instability while rewarding velocity tracking [examples/locomotion/go2_train.py:119-131]().

For details, see [Locomotion (Quadruped & Humanoid)](#9.1).

Sources: [examples/locomotion/go2_env.py:15-102](), [examples/locomotion/go2_train.py:64-110]()

---

## Manipulation & Grasping

For manipulation tasks, Genesis provides specialized setups integrating robot arms like the Franka Panda with kinematics, planning, and vision sensors. This environment supports both Reinforcement Learning and Behavior Cloning.

Key features include:
* **IK & Motion Planning**: Damped Least Squares IK and motion planning capabilities for end-effector control [examples/rigid/set_phys_attr.py:173-196]().
* **Vision-Based Control**: Batch rendering support for high-throughput visual observations.
* **Behavior Cloning & Policy Training**: Multi-task policy architectures capable of predicting robot actions from sensor inputs.

For details, see [Manipulation & Grasping](#9.2).

Sources: [examples/rigid/set_phys_attr.py:39-42](), [examples/tutorials/control_your_robot.py:24-29]()

---

## Drone Simulation

The `DroneEntity` in Genesis provides a specialized physics model for quadcopters, accounting for individual propeller RPM, thrust, and torque constants (`KF` and `KM`).

Key features include:
* **Hover Training**: Training agents to maintain stability at target coordinates by controlling propeller RPM.
* **Propeller Animation**: Visual geometry updates for propellers based on simulation revolutions.
* **Interactive Control**: Real-time modes allowing manual keyboard control of the drone's thrust and attitude.
* **PID Control**: Controller implementations for stable point-to-point flight without RL.

For details, see [Drone Simulation](#9.3).

Sources: [tests/test_examples.py:14-15]()

---

## System Entity Mapping

This diagram maps high-level robotics concepts to the specific Genesis code entities and files used in the examples, bridging natural language space to code entity space.

"Robotics System to Code Entity Mapping"
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        "Legged_Locomotion"["Legged Locomotion"]
        "Robot_Arm_Control"["Robot Arm Control"]
        "Aerial_Robotics"["Aerial Robotics"]
    end

    subgraph "Code_Entity_Space"
        "Go2Env"["Go2Env (go2_env.py)"]
        "GraspEnv"["GraspEnv (grasp_env.py)"]
        "DroneEntity"["DroneEntity (drone_entity.py)"]
        
        "RigidEntity"["RigidEntity (rigid_entity.py)"]
        "CameraSensor"["Camera Sensor (gs.add_sensor)"]
        "PIDController"["PIDController (quadcopter_controller.py)"]
    end

    "Legged_Locomotion" --> "Go2Env"
    "Robot_Arm_Control" --> "GraspEnv"
    "Aerial_Robotics" --> "DroneEntity"
    
    "Go2Env" --> "RigidEntity"
    "GraspEnv" --> "CameraSensor"
    "DroneEntity" --> "RigidEntity"
    "DroneEntity" --> "PIDController"
```
Sources: [examples/locomotion/go2_env.py:15-15](), [tests/test_examples.py:14-15]()

---

# Page: Locomotion (Quadruped & Humanoid)

# Locomotion (Quadruped & Humanoid)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/locomotion/backflip/double.pt](examples/locomotion/backflip/double.pt)
- [examples/locomotion/backflip/readme.md](examples/locomotion/backflip/readme.md)
- [examples/locomotion/backflip/single.pt](examples/locomotion/backflip/single.pt)
- [examples/locomotion/go2_backflip.py](examples/locomotion/go2_backflip.py)
- [examples/locomotion/go2_env.py](examples/locomotion/go2_env.py)
- [examples/locomotion/go2_eval.py](examples/locomotion/go2_eval.py)
- [examples/locomotion/go2_train.py](examples/locomotion/go2_train.py)
- [examples/rigid/domain_randomization.py](examples/rigid/domain_randomization.py)
- [genesis/ext/isaacgym/terrain_utils.py](genesis/ext/isaacgym/terrain_utils.py)
- [genesis/grad/creation_ops.py](genesis/grad/creation_ops.py)
- [genesis/utils/terrain.py](genesis/utils/terrain.py)
- [tests/rigid/test_terrain.py](tests/rigid/test_terrain.py)

</details>



This page details the implementation, scene setup, reward shaping, domain randomization, terrain generation, and reinforcement learning workflows for legged robots in Genesis. It focuses on the `Go2Env` quadruped environment, specialized backflip policies, and the `go2_train`/`go2_eval` execution pipelines using the `rsl-rl` library.

---

## Go2Env: Legged Locomotion Environment

The `Go2Env` class serves as the primary simulation environment for quadrupedal locomotion tasks (such as Unitree Go2 walking and agile behaviors). It configures the physical simulation scene, processes observation buffers, applies command sampling, and handles reward tracking.

### Scene Setup and Options
During initialization, `Go2Env` constructs a `gs.Scene` configured with specific solver tolerances, low collision pair limits to conserve memory, and explicit simulation frequency [examples/locomotion/go2_env.py:35-56]().
- **Control Rate**: Operates at a frequency of 50 Hz (`dt = 0.02`), matching real-world robot deployment parameters [examples/locomotion/go2_env.py:24]().
- **Substeps**: Configured with `substeps=2` to ensure stability during contact-rich foot strikes [examples/locomotion/go2_env.py:38]().
- **Collision Bounds**: Restricts collision checking via `max_collision_pairs=20` since locomotion policies typically involve sparse inter-link contacts [examples/locomotion/go2_env.py:40-44]().

### Diagram: Natural Language Space to Code Entity Space (`Go2Env`)
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Quadruped Locomotion Environment"] --> B["Scene Construction"]
        B --> C["PD Controller Setup"]
        C --> D["Observation & Reward Buffers"]
    end

    subgraph "Code Entity Space"
        E["examples/locomotion/go2_env.py:Go2Env.__init__"] --> F["gs.Scene(...)"]
        F --> G["gs.morphs.URDF(...)"]
        G --> H["robot.set_dofs_kp(...) & robot.set_dofs_kv(...)"]
        H --> I["Go2Env.reset() & Go2Env.step(...)"]
    end

    A -.-> E
    B -.-> F
    C -.-> H
    D -.-> I
```
Sources: [examples/locomotion/go2_env.py:15-146]()

### Data Flow and Control Architecture
Joint actuation uses proportional-derivative (PD) control. Target joint positions are commanded via filtered action vectors scaled by `action_scale` [examples/locomotion/go2_train.py:107](). Motor gains are explicitly assigned to identified degrees of freedom [examples/locomotion/go2_env.py:77-86]().

| Method / Attribute | Code Entity | Description |
| :--- | :--- | :--- |
| `set_dofs_kp` | `robot.set_dofs_kp` | Configures proportional gains for robot joints [examples/locomotion/go2_env.py:85]() |
| `set_dofs_kv` | `robot.set_dofs_kv` | Configures derivative (damping) gains for joints [examples/locomotion/go2_env.py:86]() |
| `control_dofs_position` | `robot.control_dofs_position` | Submits target position commands to the rigid solver |

Sources: [examples/locomotion/go2_env.py:75-90](), [examples/locomotion/go2_train.py:65-110]()

---

## Reward Shaping

Locomotion behaviors are guided by composite reward functions scaled dynamically by the control timestep (`dt`) [examples/locomotion/go2_env.py:139-142]().

### Reward Components
- **Tracking**: Exponential kernel penalties evaluating tracking error against linear velocity (`tracking_lin_vel`) and angular velocity (`tracking_ang_vel`) commands [examples/locomotion/go2_train.py:124-125]().
- **Stability**: Penalizes undesirable base vertical velocity (`lin_vel_z`) and height deviations from `base_height_target` [examples/locomotion/go2_train.py:126-127]().
- **Regularization**: Penalizes high action rates (`action_rate`) and excessive deviation from default joint angles (`similar_to_default`) [examples/locomotion/go2_train.py:128-130]().

Sources: [examples/locomotion/go2_env.py:138-145](), [examples/locomotion/go2_train.py:119-131]()

---

## Terrain Generation

Genesis includes a robust terrain generator located in `genesis/utils/terrain.py` that interfaces with `isaacgym_terrain_utils` to construct heterogeneous training grounds [genesis/utils/terrain.py:11-12]().

### Sub-Terrain Parsing Pipeline
The `parse_terrain()` function parses a grid configuration defined by `n_subterrains` and `subterrain_types`, caching generated height maps or building them proceduraly [genesis/utils/terrain.py:18-74]().

### Diagram: Natural Language Space to Code Entity Space (Terrain Generation)
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Heightfield Terrain Generation"] --> B["Sub-terrain Grid Configuration"]
        B --> C["Procedural Noise & Obstacles"]
    end

    subgraph "Code Entity Space"
        D["genesis/utils/terrain.py:parse_terrain"] --> E["isaacgym_terrain_utils.SubTerrain"]
        E --> F["fractal_terrain() / random_uniform_terrain() / sloped_terrain()"]
        F --> G["gs.morphs.Terrain"]
        G --> H["gs.Scene.add_entity(...)"]
    end

    A -.-> D
    B -.-> E
    C -.-> F
```
Sources: [genesis/utils/terrain.py:17-154](), [genesis/ext/isaacgym/terrain_utils.py:14-145]()

### Supported Sub-Terrain Types
- `flat_terrain`: Uniform flat foundation.
- `fractal_terrain`: Fractal noise generator via `fractal_terrain()` [genesis/ext/isaacgym/terrain_utils.py:14-40]().
- `random_uniform_terrain`: Uniform height variations via `random_uniform_terrain()` [genesis/ext/isaacgym/terrain_utils.py:43-90]().
- `pyramid_sloped_terrain`: Sloped platforms with central flat zones [genesis/ext/isaacgym/terrain_utils.py:113-145]().
- `discrete_obstacles_terrain`: Random rectangular block obstacles [genesis/ext/isaacgym/terrain_utils.py:148-175]().

Sources: [genesis/utils/terrain.py:89-148](), [genesis/ext/isaacgym/terrain_utils.py:14-145]()

---

## Domain Randomization

To bridge the simulation-to-reality gap, Genesis supports per-environment parameter randomization for physical attributes across parallel instances.

### Randomization APIs
- **Batch Link Information**: Must be enabled via `batch_links_info=True` in `gs.options.RigidOptions` to allocate per-environment physical property buffers [examples/rigid/domain_randomization.py:20-23]().
- **Friction**: Varied per link using `robot.set_friction_ratio()` [examples/rigid/domain_randomization.py:46-49]().
- **Mass and Inertia**: Modified via `robot.set_links_mass()`, `robot.set_links_COM()`, and `robot.set_links_inertia()` [examples/rigid/domain_randomization.py:58-68]().

Sources: [examples/rigid/domain_randomization.py:16-69]()

---

## Backflip Policies & Specialized Locomotion

Agile locomotion behaviors like backflips are implemented in specialised environments such as `BackflipEnv` (extending `Go2Env`) [examples/locomotion/go2_backflip.py:79]().

### Phase-Based Observations
`BackflipEnv` computes explicit phase variables relative to the episode duration to synchronize periodic motor trajectories with neural network policies [examples/locomotion/go2_backflip.py:80-97]().
$$\text{phase} = \pi \cdot \frac{t_{\text{episode}}}{T_{\text{max}}}$$
The observation vector appends sinusoidal and cosinusoidal phase projections ($\sin(\text{phase}), \cos(\text{phase}), \sin(\text{phase}/2)$, etc.) alongside base velocities and projected gravity [examples/locomotion/go2_backflip.py:80-97]().

Sources: [examples/locomotion/go2_backflip.py:79-106]()

---

## Training and Evaluation Workflow

The reinforcement learning pipeline integrates Genesis environments with the `rsl-rl` PPO library [examples/locomotion/go2_train.py:12-172]().

### Training Execution (`go2_train.py`)
1. **Initialization**: Configures Genesis with GPU execution, 32-bit precision, and performance flags [examples/locomotion/go2_train.py:164]().
2. **Environment Batching**: Instantiates `Go2Env` with a large environment count (`num_envs=4096`) [examples/locomotion/go2_train.py:147,166]().
3. **PPO Runner**: Passes the environment to `OnPolicyRunner` from `rsl-rl` to execute training iterations and checkpoint serialization [examples/locomotion/go2_train.py:170-172]().

### Evaluation Execution (`go2_eval.py`)
1. **Checkpoint Loading**: Loads saved configuration pickles and model weights (`model_{args.ckpt}.pt`) [examples/locomotion/go2_eval.py:31-45]().
2. **Inference Loop**: Runs single-environment visualization (`num_envs=1`, `show_viewer=True`) executing policy forward passes without gradient tracking [examples/locomotion/go2_eval.py:35-52]().

Sources: [examples/locomotion/go2_train.py:142-172](), [examples/locomotion/go2_eval.py:20-53]()

---

# Page: Manipulation & Grasping

# Manipulation & Grasping

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.pre-commit-config.yaml](.pre-commit-config.yaml)
- [examples/manipulation/behavior_cloning.py](examples/manipulation/behavior_cloning.py)
- [examples/manipulation/grasp_env.py](examples/manipulation/grasp_env.py)
- [examples/manipulation/grasp_eval.py](examples/manipulation/grasp_eval.py)
- [examples/manipulation/grasp_train.py](examples/manipulation/grasp_train.py)
- [examples/rigid/single_franka_envs.py](examples/rigid/single_franka_envs.py)
- [examples/rigid/suction_cup.py](examples/rigid/suction_cup.py)
- [examples/tutorials/IK_motion_planning_grasp.py](examples/tutorials/IK_motion_planning_grasp.py)
- [examples/tutorials/batched_IK.py](examples/tutorials/batched_IK.py)
- [examples/tutorials/draw_debug.py](examples/tutorials/draw_debug.py)
- [examples/tutorials/pbd_cloth.py](examples/tutorials/pbd_cloth.py)
- [genesis/ext/pyrender/trackball.py](genesis/ext/pyrender/trackball.py)
- [genesis/utils/path_planning.py](genesis/utils/path_planning.py)
- [tests/grad/test_grad_tape.py](tests/grad/test_grad_tape.py)
- [tests/grad/test_rigid_collision.py](tests/grad/test_rigid_collision.py)
- [tests/rigid/test_api.py](tests/rigid/test_api.py)
- [tests/rigid/test_kinematics.py](tests/rigid/test_kinematics.py)

</details>



Genesis provides a high-performance framework for robot manipulation, integrating Inverse Kinematics (IK), motion planning (RRT and RRTConnect), batch rendering for visual observations, and an end-to-end learning pipeline spanning reinforcement learning (RL) to vision-based behavior cloning (BC). The core orchestrator for these workflows is the `GraspEnv` environment setup.

Sources: [examples/manipulation/grasp_env.py:25-35](), [examples/tutorials/IK_motion_planning_grasp.py:1-16]()

---

## 1. GraspEnv Architecture

The `GraspEnv` class encapsulates the simulation state, environment reset logic, reward calculation, and sensor interfacing for multi-environment Franka Panda manipulation tasks [examples/manipulation/grasp_env.py:25-182]().

### Key Components
- **Franka Panda Setup**: Loaded via MJCF, configured with specific PD gains (`set_dofs_kp`, `set_dofs_kv`) and force ranges for joint control [examples/tutorials/IK_motion_planning_grasp.py:29-47]().
- **Vision Sensors**: Supports stereo RGB observation via `BatchRendererCameraOptions` (leveraging Madrona/LuisaRender when available on CUDA backends) or `RasterizerCameraOptions` [examples/manipulation/grasp_env.py:108-136]().
- **Reward Engineering**: Implements keypoint-based reward scales multiplied by control time-step (`ctrl_dt`) [examples/manipulation/grasp_env.py:172-178]().
- **Robot Abstraction**: Uses a `Manipulator` wrapper to manage end-effector tracking, link names, and actuation primitives [examples/manipulation/grasp_env.py:76-85]().

### Data Flow & Code Entity Mapping: Vision-Based Manipulation
This diagram bridges natural language functional concepts to exact codebase entities, showing how simulation feeds the observation and policy execution pipelines.

| Natural Language Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| **Scene Orchestrator** | `gs.Scene` | [examples/manipulation/grasp_env.py:50]() |
| **Rigid Solver** | `RigidSolver` | [genesis/utils/path_planning.py:20]() |
| **Camera Sensor** | `BatchRendererCameraOptions` / `RasterizerCameraOptions` | [examples/manipulation/grasp_env.py:113-116]() |
| **Path Planning** | `PathPlanner` | [genesis/utils/path_planning.py:17]() |
| **Behavior Cloning** | `BehaviorCloning` | [examples/manipulation/behavior_cloning.py:13]() |

```mermaid
graph TD
    subgraph "SimulationSpace"
        SC["gs.Scene"] --> RS["RigidSolver"]
        RS --> FR["FrankaEntity"]
        RS --> OBJ["BoxEntity"]
    end

    subgraph "ObservationPipeline"
        FR --> CAM["CameraSensor"]
        OBJ --> CAM
        CAM --> RGB["StereoRGBImages"]
        FR --> EE["ee_pose"]
    end

    subgraph "LearningAndPlanning"
        RGB --> BC["BehaviorCloning"]
        EE --> BC
        BC --> ACT["ActionsTensor"]
        ACT --> FR
    end

    subgraph "TeacherSupervision"
        FR --> IK["inverse_kinematics"]
        IK --> RRT["PathPlanner"]
        RRT --> TEACH["OnPolicyRunner"]
        TEACH -.-> BC
    end
```
Sources: [examples/manipulation/grasp_env.py:50-146](), [examples/manipulation/behavior_cloning.py:13-42](), [genesis/utils/path_planning.py:17-31]().

---

## 2. Kinematics & Motion Planning

Genesis includes built-in support for analytical and numerical Inverse Kinematics (IK) alongside sampling-based path planning algorithms.

### Inverse Kinematics (IK)
The `RigidEntity` exposes methods such as `inverse_kinematics()` and `inverse_kinematics_multilink()`. Algorithms like Damped Least Squares (`dls_ik`) iteratively minimize pose errors for target link frames (e.g., the `hand` link of the Franka Panda) [examples/tutorials/IK_motion_planning_grasp.py:52-56](), [examples/manipulation/grasp_train.py:138-139]().

### Path Planning & Execution
The `PathPlanner` abstract base class governs configuration-space navigation while accounting for collision pairs and joint limits [genesis/utils/path_planning.py:17-31]().

- **Collision Checking**: Uses `_kernel_detect_collision()` and `get_contacts()` to evaluate path waypoints against obstacles [genesis/utils/path_planning.py:114-135]().
- **Path Interpolation**: The `@qd.kernel`-decorated `interpolate_path()` method produces smooth joint space trajectories [genesis/utils/path_planning.py:136-159]().
- **Execution Workflow**: Planned waypoints are stepped through via `control_dofs_position()` and visualized using `scene.draw_debug_path()` [examples/tutorials/IK_motion_planning_grasp.py:64-72]().

Sources: [examples/tutorials/IK_motion_planning_grasp.py:52-72](), [genesis/utils/path_planning.py:17-159]()

---

## 3. Behavior Cloning (BC) Pipeline

The framework supports distilling privileged reinforcement learning policies into vision-based neural network controllers via behavior cloning.

### Architecture & Components
- **Vision Encoder**: A multi-layer convolutional network (`vision_encoder`) defined in configuration dictionaries to process RGB stereo inputs [examples/manipulation/grasp_train.py:73-99]().
- **Action Head & Pose Head**: Combines visual feature vectors with end-effector state observations to predict policy actions and regularize intermediate representations through object pose prediction [examples/manipulation/grasp_train.py:100-107]().

### System-to-Code Mapping: Grasp Training Pipeline
This diagram associates high-level training stages with specific codebase classes and configuration structures.

| Natural Language Concept | Code Entity | File Location |
| :--- | :--- | :--- |
| **RL Teacher Config** | `rl_cfg_dict` | [examples/manipulation/grasp_train.py:23]() |
| **PPO Trainer** | `OnPolicyRunner` | [examples/manipulation/grasp_train.py:13]() |
| **BC Runner** | `BehaviorCloning` | [examples/manipulation/behavior_cloning.py:13]() |
| **Experience Buffer** | `ExperienceBuffer` | [examples/manipulation/behavior_cloning.py:33]() |

```mermaid
graph LR
    subgraph "StageOnePrivilegedRL"
        RCFG["rl_cfg_dict"] --> PPO["OnPolicyRunner"]
        PPO --> TEACHER["TeacherPolicy"]
    end

    subgraph "StageTwoVisionBC"
        TEACHER --> COLL["_collect_with_rl_teacher"]
        COLL --> BUF["ExperienceBuffer"]
        BUF --> BATCH["get_batches"]
        BATCH --> POL["PolicyNetwork"]
        POL --> LOSS["_compute_pose_loss"]
    end

    subgraph "RuntimeExecution"
        POL --> STEP["env.step"]
    end
```
Sources: [examples/manipulation/grasp_train.py:21-115](), [examples/manipulation/behavior_cloning.py:13-162]()

---

## 4. Batch Rendering for Visual Observations

High-throughput manipulation training relies on GPU-accelerated batch rendering to eliminate CPU-GPU synchronization bottlenecks.

- **Madrona Integration**: When `gs_madrona` is detected under CUDA environments, `BatchRendererCameraOptions` provides parallelized rendering across thousands of parallel environments [examples/manipulation/grasp_env.py:112-115]().
- **Lazy Evaluation**: Sensor cameras execute rendering passes lazily upon calling `render()` or `read()`, avoiding wasted compute cycles on inactive environments [examples/manipulation/grasp_env.py:111-146]().
- **Recording Utilities**: Trajectory video exports are supported natively by attaching recorders to cameras via `scene.add_recorder()` prior to building the scene [examples/manipulation/grasp_env.py:158-166]().

Sources: [examples/manipulation/grasp_env.py:108-166](), [examples/manipulation/grasp_eval.py:86-91]()

---

# Page: Drone Simulation

# Drone Simulation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/drone/README.md](examples/drone/README.md)
- [examples/drone/fly.py](examples/drone/fly.py)
- [examples/drone/fly_route.py](examples/drone/fly_route.py)
- [examples/drone/hover_env.py](examples/drone/hover_env.py)
- [examples/drone/hover_eval.py](examples/drone/hover_eval.py)
- [examples/drone/hover_train.py](examples/drone/hover_train.py)
- [examples/drone/interactive_drone.py](examples/drone/interactive_drone.py)
- [examples/drone/quadcopter_controller.py](examples/drone/quadcopter_controller.py)
- [genesis/engine/entities/rigid_entity/drone_entity.py](genesis/engine/entities/rigid_entity/drone_entity.py)
- [genesis/engine/entities/rigid_entity/inertial.py](genesis/engine/entities/rigid_entity/inertial.py)

</details>



Drone simulation within Genesis relies on the specialized `DroneEntity` class [genesis/engine/entities/rigid_entity/drone_entity.py:9-10]() which extends `RigidEntity` to incorporate aerodynamic propeller thrust and torque dynamics. The subsystem supports reinforcement learning pipelines, interactive teleoperation via keyboard bindings, and cascaded PID controllers for precise multi-rotor trajectory tracking.

---

## 1. DroneEntity Internals & Aerodynamic Modeling

The `DroneEntity` class orchestrates the physical representation of multirotors by mapping propeller rotational speeds (RPM) to rigid body forces and torques. During model initialization, `_load_model()` parses aerodynamic parameters, identifies propeller link indices, locates visual geometries for rotor animation (`vgeoms`), and configures individual rotation directions (spin) [genesis/engine/entities/rigid_entity/drone_entity.py:12-33]().

### Thrust and Torque Formulation
The aerodynamic model leverages two primary coefficients extracted from the vehicle definition (e.g., Crazyflie 2.X via `urdf/drones/cf2x.urdf`):
*   **Thrust Coefficient ($K_f$):** Accessed via property `KF` [genesis/engine/entities/rigid_entity/drone_entity.py:94-96](), defining vertical force proportional to RPM squared.
*   **Moment Coefficient ($K_m$):** Accessed via property `KM` [genesis/engine/entities/rigid_entity/drone_entity.py:98-100](), defining yaw torque proportional to RPM squared.

Input RPM values are validated and passed through `set_propellers_rpm()`, which ensures single-invocation enforcement per simulation step and dispatches computations to the underlying physics solver [genesis/engine/entities/rigid_entity/drone_entity.py:40-76]().

```mermaid
graph TD
    UserCode["UserCode.set_propellers_rpm()"] --> DroneEnt["DroneEntity.set_propellers_rpm()"]
    DroneEnt --> Sanitize["RigidSolver._sanitize_io_variables()"]
    Sanitize --> RevUpdate["DroneEntity._propellers_revs"]
    DroneEnt --> SolverCall["RigidSolver.set_drone_rpm()"]
    SolverCall --> ApplyForce["RigidSolver.kernel_step()"]
    RevUpdate --> AnimUpdate["DroneEntity.update_propeller_vgeoms()"]
```
*Figure 1: Control flow bridging user control calls to the `RigidSolver` execution pipeline.*

**Sources:** [genesis/engine/entities/rigid_entity/drone_entity.py:9-121](), [examples/drone/README.md:91-97]()

---

## 2. Hover Training Environment (`HoverEnv`)

The reinforcement learning environment `HoverEnv` (`examples/drone/hover_env.py`) establishes a high-frequency control loop (100Hz, `dt=0.01`) optimized for parallelized GPU training across thousands of environments [examples/drone/hover_env.py:20-59]().

### Environment Initialization & Data Flow
`HoverEnv` initializes a `gs.Scene` configured with a `RigidOptions` instance using the `Newton` constraint solver [examples/drone/hover_env.py:40-49]() and loads a ground plane along with a `DroneEntity` parsed from `urdf/drones/cf2x.urdf` [examples/drone/hover_env.py:61-97](). Parallel simulation is activated by passing `n_envs=num_envs` to `scene.build()` [examples/drone/hover_env.py:99]().

```mermaid
graph TD
    Policy["OnPolicyRunner.learn()"] -- "actions (torch.Tensor)" --> StepFunc["HoverEnv.step()"]
    StepFunc -- "exec_actions" --> DroneSet["DroneEntity.set_propellers_rpm()"]
    DroneSet -- "propellers_rpm, KF, KM" --> Rslv["RigidSolver.set_drone_rpm()"]
    Rslv -- "Physics Step" --> SceneStep["Scene.step()"]
    SceneStep -- "Base Pose & Vel" --> ObsBuf["HoverEnv Observation Buffer"]
    ObsBuf -- "obs_dict" --> Policy
```
*Figure 2: Data flow mapping policy actions through `HoverEnv.step()` and `DroneEntity` into the Genesis physics solver.*

### Reward Design & Termination Conditions
The reward structure incorporates proximity to target waypoints, control smoothness penalties, angular velocity penalties, and crash termination rules [examples/drone/hover_train.py:64-111](). Episode termination occurs if the drone exceeds pitch/roll limits or travels outside designated workspace boundaries [examples/drone/hover_train.py:68-73]().

**Sources:** [examples/drone/hover_env.py:19-170](), [examples/drone/hover_train.py:19-111](), [examples/drone/README.md:30-79]()

---

## 3. Interactive Drone Control

Manual teleoperation is implemented via `DroneController` in `examples/drone/interactive_drone.py`, allowing real-time flight testing with keyboard inputs [examples/drone/README.md:7-20]().

### Controller Implementation Logic
The `DroneController` maintains a `thrust` scalar (base hover RPM, approximately 14475) and a `rotation_delta` to apply differential thrust across propeller pairs [examples/drone/interactive_drone.py:9-14](). 
*   Key bindings register callbacks (`add_direction()`, `accelerate()`, `decelerate()`) mapped to `KeyAction.HOLD` and `KeyAction.RELEASE` events [examples/drone/interactive_drone.py:73-107]().
*   `update_rpms()` clips directional inputs and computes rotor speeds clamped between `0` and `25000` RPM [examples/drone/interactive_drone.py:16-20]().

```mermaid
graph TD
    KeyInput["Keybind Callback (Key.UP/DOWN/LEFT/RIGHT)"] --> AddDir["DroneController.add_direction()"]
    SpaceKey["Key.SPACE / Key.LSHIFT"] --> ThrustMod["DroneController.accelerate() / decelerate()"]
    AddDir --> UpdateRPM["DroneController.update_rpms()"]
    ThrustMod --> UpdateRPM
    UpdateRPM --> SetRPM["DroneEntity.set_propellers_rpm()"]
    SetRPM --> StepSim["Scene.step()"]
```
*Figure 3: Interactive control pipeline linking viewer keybindings to `DroneEntity` updates.*

**Sources:** [examples/drone/interactive_drone.py:9-137](), [examples/drone/README.md:7-20]()

---

## 4. Quadcopter PID Controller

For stable point-to-point flight without reinforcement learning, `DronePIDController` (`examples/drone/quadcopter_controller.py`) provides a hierarchical control architecture [examples/drone/README.md:80-90]().

### Cascaded Control Loop & Mixer
The controller processes states in three nested loops managed by individual `PIDController` instances [examples/drone/quadcopter_controller.py:12-44]():
1.  **Position Loop:** Translates position errors into desired velocities (`vel_des_x`, `vel_des_y`, `vel_des_z`) [examples/drone/quadcopter_controller.py:68-74]().
2.  **Velocity Loop:** Computes velocity errors to yield horizontal acceleration adjustments (`x_vel_del`, `y_vel_del`) and vertical thrust (`thrust_des`) [examples/drone/quadcopter_controller.py:76-82]().
3.  **Attitude Loop:** Computes orientation errors against zero roll/pitch/yaw references to output moment adjustments (`roll_del`, `pitch_del`, `yaw_del`) [examples/drone/quadcopter_controller.py:84-90]().

The `__mixer` method combines these outputs with the base RPM to calculate individual rotor targets (`M1`, `M2`, `M3`, `M4`) [examples/drone/quadcopter_controller.py:56-61]().

**Sources:** [examples/drone/quadcopter_controller.py:1-94](), [examples/drone/fly_route.py:1-115]()

---

# Page: Data Recording & Telemetry

# Data Recording & Telemetry

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rigid/hibernation.py](examples/rigid/hibernation.py)
- [examples/rigid/wrecking_ball.py](examples/rigid/wrecking_ball.py)
- [genesis/options/profiling.py](genesis/options/profiling.py)
- [genesis/recorders/base_recorder.py](genesis/recorders/base_recorder.py)
- [genesis/recorders/file_writers.py](genesis/recorders/file_writers.py)
- [genesis/recorders/trajectory.py](genesis/recorders/trajectory.py)
- [genesis/utils/tools.py](genesis/utils/tools.py)
- [genesis/utils/video_encoder.py](genesis/utils/video_encoder.py)
- [tests/core/test_recorders.py](tests/core/test_recorders.py)
- [tests/rigid/test_serialization.py](tests/rigid/test_serialization.py)
- [tests/utils/assets.py](tests/utils/assets.py)

</details>



The `genesis.recorders` framework provides a unified system for capturing, processing, and visualizing simulation data. It is designed to handle high-frequency telemetry from sensors, camera streams, and internal solver states without significantly impacting simulation performance through the use of asynchronous background processing.

## Framework Architecture

The telemetry system is orchestrated by the `RecorderManager`, which lifecycle-manages various `Recorder` implementations. Users typically interact with this system via `gs.Scene.start_recording()` or `gs.Sensor.start_recording()`.

### Recorder Lifecycle and Management
- **`RecorderManager`**: Central orchestrator that maps `RecorderOptions` to specific `Recorder` classes [genesis/recorders/recorder_manager.py:9-17](). It manages the `build()`, `step()`, `reset()`, and `stop()` lifecycle of all active recorders [genesis/recorders/recorder_manager.py:51-88]().
- **`Recorder` Base Class**: Defines the interface for data collection. It supports an optional sampling frequency (`hz`) which is converted to `_steps_per_sample` based on the simulation `dt` [genesis/recorders/base_recorder.py:36-44]().
- **Async Processing**: When `run_in_thread` is enabled, the recorder initializes a `queue.Queue` and a `threading.Thread` [genesis/recorders/base_recorder.py:146-149](). Data is detached from the backend (e.g., GPU to CPU) at the simulation boundary before being enqueued [genesis/recorders/base_recorder.py:192-200]().
- **Synchronization**: The `sync()` method allows the main thread to block until the background processing queue is empty, ensuring all data is flushed before operations like `reset()` [genesis/recorders/base_recorder.py:160-182]().

### Telemetry Flow Diagram

The following diagram illustrates how data flows from the simulation entities/sensors into the recording backend.

"Telemetry Data Flow"
```mermaid
graph LR
    subgraph "Simulation Space"
        Scene["gs.Scene"]
        Sensor["gs.Sensor"]
        DataFunc["data_func()"]
    end

    subgraph "RecorderManager"
        Manager["RecorderManager"]
        Queue["queue.Queue"]
    end

    subgraph "Processing Space (Background Thread)"
        Proc["Recorder.process()"]
        Writer["File Writer / Plotter"]
    end

    Scene -- "step()" --> Manager
    Sensor -- "provides data" --> DataFunc
    DataFunc -- "yields T" --> Manager
    Manager -- "enqueue (detached)" --> Queue
    Queue -- "dequeue" --> Proc
    Proc -- "output" --> Writer
```
Sources: [genesis/recorders/recorder_manager.py:77-88](), [genesis/recorders/base_recorder.py:121-133](), [genesis/recorders/base_recorder.py:192-200]().

## File Writers

Genesis supports several persistent storage formats for telemetry and visual data. These writers inherit from `BaseFileWriter`, which handles common logic like automatic directory creation and filename incrementing during scene resets via the `save_on_reset` option [genesis/recorders/file_writers.py:22-52]().

| Writer | Primary Use Case | Key Code Entity |
| :--- | :--- | :--- |
| **Video** | Saving camera renders or plot animations via `VideoEncoder` (PyAV). | `VideoFileWriter` [genesis/recorders/file_writers.py:41-86]() |
| **CSV** | Tabular data and sensor readings using `csv.writer`. | `CSVFileWriter` [genesis/recorders/file_writers.py:88-147]() |
| **NPZ** | High-dimensional tensors and bulk simulation state. | `NPZFileWriter` [genesis/recorders/file_writers.py:149-180]() |

For implementation details on hardware-accelerated encoding and buffer management, see **[File Writers (Video, CSV, NPZ)](#10.1)**.

## Live Plotters

The framework includes real-time visualization tools to monitor simulation health and sensor data during execution. These plotters can either display a live window or stream their output directly into a video file by internally adding a `VideoFileWriter` [genesis/recorders/plotters.py:72-93]().

- **Line Plotters**: Support for both `PyQtGraph` (high performance) and `Matplotlib` backends to visualize scalars and vectors [genesis/recorders/plotters.py:30-44]().
- **Specialized Plotters**: Includes `MPLImagePlotter` for 2D data and `MPLVectorFieldPlotter` for visualizing forces or velocities, including curved twist arrows for torque visualization [genesis/recorders/plotters.py:20-23]().
- **Data Management**: The `LinePlotHelper` manages a rolling history buffer based on `history_length` and handles automatic subplot generation for dictionary-based data [genesis/recorders/plotters.py:127-184]().

For details on GUI integration and performance optimization, see **[Live Plotters & Viewer Plugins](#10.2)**.

## Code Entity Map

The following diagram maps the high-level user API to the internal recorder classes and their corresponding configuration options.

"Recorder Entity Mapping"
```mermaid
classDiagram
    class Scene {
        +start_recording(data_func, rec_options)
    }
    class RecorderManager {
        +RECORDER_TYPES_MAP
        +add_recorder()
    }
    class RecorderOptions {
        <<Options>>
        +hz
        +buffer_size
    }
    class VideoFile {
        <<Options>>
        +fps
        +codec
        +bitrate
    }
    class VideoFileWriter {
        <<Recorder>>
        +process()
        +encoder: VideoEncoder
    }

    Scene --> RecorderManager : "manages"
    RecorderManager ..> VideoFileWriter : "instantiates"
    VideoFile --|> BaseFileWriterOptions : "inherits"
    VideoFileWriter ..> VideoFile : "configured by"
```
Sources: [genesis/recorders/recorder_manager.py:19-48](), [genesis/options/recorders.py:21-60](), [genesis/recorders/file_writers.py:41-60]().

## Usage Example: Recording Sensor Data

A typical workflow involves defining a `data_func` that reads from a sensor and passing it to the scene's recording interface. The system handles the conversion of data types (e.g., PyTorch tensors to NumPy arrays) at the sampling boundary.

```python
# Record IMU data to an NPZ file
scene.start_recording(
    data_func=lambda: imu.read()._asdict(),
    rec_options=gs.recorders.NPZFile(filename="imu_data.npz"),
)

# Simultaneously plot the data using Matplotlib
scene.start_recording(
    data_func=lambda: imu.read().lin_acc,
    rec_options=gs.recorders.MPLLinePlot(title="Linear Acceleration"),
)
```
Sources: [tests/core/test_recorders.py:204-208](), [genesis/recorders/base_recorder.py:192-200]().

---

## Child Pages
- **[File Writers (Video, CSV, NPZ)](#10.1)**: Detailed coverage of `VideoFileWriter` (H.264 codec selection, PyAV streaming), `CSVFileWriter` (auto-headers), and `NPZFileWriter` (in-memory buffering).
- **[Live Plotters & Viewer Plugins](#10.2)**: Internals of `PyQtLinePlotter`, `MPLLinePlotter`, `LinePlotHelper` rolling buffers, and viewer interaction plugins.

---

# Page: File Writers (Video, CSV, NPZ)

# File Writers (Video, CSV, NPZ)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/rigid/hibernation.py](examples/rigid/hibernation.py)
- [examples/rigid/wrecking_ball.py](examples/rigid/wrecking_ball.py)
- [genesis/options/profiling.py](genesis/options/profiling.py)
- [genesis/recorders/base_recorder.py](genesis/recorders/base_recorder.py)
- [genesis/recorders/file_writers.py](genesis/recorders/file_writers.py)
- [genesis/recorders/trajectory.py](genesis/recorders/trajectory.py)
- [genesis/utils/serialization.py](genesis/utils/serialization.py)
- [genesis/utils/tools.py](genesis/utils/tools.py)
- [genesis/utils/video_encoder.py](genesis/utils/video_encoder.py)
- [tests/core/test_recorders.py](tests/core/test_recorders.py)
- [tests/rigid/test_serialization.py](tests/rigid/test_serialization.py)
- [tests/utils/assets.py](tests/utils/assets.py)

</details>



Genesis provides a specialized set of file writers within the `genesis.recorders` framework to handle the persistence of simulation data. These writers are designed for high-performance asynchronous I/O, supporting video streaming, structured telemetry, bulk numerical storage, and high-fidelity trajectory logging.

## Architecture and Data Flow

All file writers inherit from the `BaseFileWriter` class [genesis/recorders/file_writers.py:22-27](), which itself extends the base `Recorder` class [genesis/recorders/base_recorder.py:17-37](). The system utilizes a producer-consumer architecture where the simulation thread pushes data into a thread-safe queue, and a background processor thread handles disk I/O.

### Background Threading and Queue Logic
To minimize simulation latency, most recorders run asynchronously in a separate background thread:
- **Data Detachment**: Data passed into recorders is converted to host NumPy arrays using `data_to_array` to ensure PyTorch GPU tensors are detached before crossing thread boundaries [genesis/recorders/base_recorder.py:96-101]().
- **Queue Management**: The `Recorder` manages a `_data_queue` backed by `queue.Queue` with a configurable `buffer_size` [genesis/recorders/base_recorder.py:170-175]().
- **Thread Control**: The `run_in_thread` property dictates whether the `RecorderManager` spins up a background thread for a specific writer [genesis/recorders/file_writers.py:82-86](), [genesis/recorders/file_writers.py:144-147](), [genesis/recorders/file_writers.py:178-180]().
- **Lifecycle**: Recorders are orchestrated by the `RecorderManager` through `build()`, `start()`, `reset()`, and `stop()` calls [genesis/recorders/base_recorder.py:50-160]().

### File Writer Class Hierarchy
The following diagram maps the natural language concepts of file recording to the specific code entities in the Genesis framework.

**Entity Mapping: Recorder Hierarchy**
```mermaid
graph TD
    RecorderOptions["RecorderOptions"] --> BaseFileWriterOptions["BaseFileWriterOptions"]
    BaseFileWriterOptions --> VideoFile["VideoFile"]
    BaseFileWriterOptions --> CSVFile["CSVFile"]
    BaseFileWriterOptions --> NPZFile["NPZFile"]

    Recorder["Recorder"] --> BaseFileWriter["BaseFileWriter"]
    BaseFileWriter --> VideoFileWriter["VideoFileWriter"]
    BaseFileWriter --> CSVFileWriter["CSVFileWriter"]
    BaseFileWriter --> NPZFileWriter["NPZFileWriter"]

    RecorderManager["RecorderManager"] -- "manages" --> Recorder
```
Sources: [genesis/recorders/base_recorder.py:17-37](), [genesis/recorders/file_writers.py:22-180](), [genesis/options/recorders.py:1-152](), [genesis/recorders/recorder_manager.py:1-30]()

---

## VideoFileWriter

The `VideoFileWriter` utilizes the `VideoEncoder` utility [genesis/utils/video_encoder.py:79-107]() to stream frames directly to disk. It supports automatic hardware acceleration probing and efficient memory management.

### Key Features
- **Codec Selection**: Automatically probes for available H.264 hardware encoders in order of preference (`h264_videotoolbox`, `h264_nvenc`, `h264_vaapi`, `h264_qsv`) before falling back to the `libx264` software encoder [genesis/utils/video_encoder.py:20-26]().
- **Resolution Probing**: The `_probe_h264_codec` function performs a trial encoding of a single frame to verify that the selected hardware encoder supports the target resolution [genesis/utils/video_encoder.py:46-77]().
- **FPS Calculation**: If not explicitly specified, FPS is derived dynamically from simulation `dt` and `steps_per_sample` [genesis/recorders/file_writers.py:45-55]().
- **Asynchronous Encoding**: `VideoFileWriter` sets `run_in_thread = False` [genesis/recorders/file_writers.py:82-86]() because the underlying `VideoEncoder` manages its own internal background thread and bounded queue (`ENCODER_QUEUE_SIZE = 10`) [genesis/utils/video_encoder.py:39-42]().

### Data Requirements
- **Format**: Expects RGB image arrays `[H, W, 3]` [genesis/utils/video_encoder.py:160]().
- **Memory Safety**: The `process` method performs an unconditional `.copy()` on incoming frame data to allow asynchronous encoding while the simulation reuses its buffers [genesis/recorders/file_writers.py:68-72]().

Sources: [genesis/recorders/file_writers.py:41-86](), [genesis/utils/video_encoder.py:20-107]()

---

## CSVFileWriter

The `CSVFileWriter` provides a structured tabular format for logging telemetry data, such as sensor measurements or joint trajectories.

### Features
- **Header Management**: Supports custom headers or automatically generates headers from dictionary keys [genesis/recorders/file_writers.py:113-128]().
- **Data Flattening**: The `_sanitize_to_list` method flattens incoming NumPy arrays, sequences, and scalars into uniform lists suitable for CSV rows [genesis/recorders/file_writers.py:95-104]().
- **Flushing**: Configurable via `save_every_write` to flush the file stream immediately after each write, preventing data loss during unexpected crashes [genesis/recorders/file_writers.py:132-134]().

Sources: [genesis/recorders/file_writers.py:88-147]()

---

## NPZFileWriter

The `NPZFileWriter` is tailored for bulk numerical logging. Instead of streaming row-by-row, it buffers data in memory and writes a compressed `.npz` archive upon cleanup or reset.

### Implementation Details
- **Buffering**: Data is stored inside a `defaultdict(list)` data structure (`self.all_data`) [genesis/recorders/file_writers.py:151-164]().
- **Automatic Timestamps**: Automatically appends the simulation `cur_time` under the `"timestamp"` key [genesis/recorders/file_writers.py:157]().
- **Finalization**: During `cleanup()`, `np.savez_compressed` is invoked [genesis/recorders/file_writers.py:165-176](). If inhomogeneous shapes trigger a `ValueError`, it falls back gracefully to `dtype=object` [genesis/recorders/file_writers.py:170-172]().

Sources: [genesis/recorders/file_writers.py:149-180]()

---

## Trajectory Recorders (`.gstraj`)

Trajectory recorders log complete scene states frame-by-frame into `.gstraj` files. These files store scene descriptions followed by compressed chunks of state data using `zstandard` compression (`ZSTD_LEVEL = 1`, `ZSTD_THREADS = 4`) [genesis/recorders/trajectory.py:52-62](). Each chunk stores frames as block-sparse differences against previous frames (`BLOCK_SIZE = 256`), enabling efficient disk utilization and high-speed logging for replay and offline analysis [genesis/recorders/trajectory.py:113-116]().

Sources: [genesis/recorders/trajectory.py:1-121]()

---

## Implementation Mechanics

### Save on Reset Behavior
Writers inheriting from `BaseFileWriter` support the `save_on_reset` option. When triggered:
1. Active file handles are finalized and closed during `reset()` [genesis/recorders/base_recorder.py:81-95]().
2. Data structures are flushed and files are safely stored.

### Thread Synchronization
The following diagram illustrates the interaction between the Simulation Thread and the Background Recording Thread.

**Data Flow: Simulation to Disk**
```mermaid
sequenceDiagram
    participant Sim as "Simulation Thread"
    participant QM as "RecorderManager"
    participant Q as "Data Queue"
    participant BT as "Background Thread"
    participant FS as "File System"

    Sim->>QM: step(global_step)
    QM->>Sim: sample data_func()
    QM->>Q: put(data, timestamp)
    
    loop Async Processing
        Q->>BT: get()
        BT->>BT: process(data, timestamp)
        BT->>FS: write to disk (PyAV/CSV/NPZ)
    end

    Sim->>QM: stop()
    QM->>BT: join_thread()
    BT->>FS: finalize & close()
```
Sources: [genesis/recorders/base_recorder.py:115-168](), [genesis/recorders/file_writers.py:22-180]()

### Summary Table: Writer Capabilities

| Feature | VideoFileWriter | CSVFileWriter | NPZFileWriter |
| :--- | :--- | :--- | :--- |
| **Primary Use** | Visual rendering / Video export | Telemetry / Sensor logs | Bulk state / Trajectory data |
| **Storage Backend** | PyAV (FFmpeg) | Python `csv` module | `numpy.savez_compressed` |
| **Streaming** | Yes (Real-time) | Yes (Real-time) | No (Buffered in memory) |
| **Data Types** | `uint8` RGB arrays | Scalars, Dicts, Sequences | Numeric arrays, Dicts |
| **Extension** | `.mp4` | `.csv` | `.npz` |

Sources: [genesis/recorders/file_writers.py:22-180](), [genesis/options/recorders.py:1-152]()

---

# Page: Live Plotters & Viewer Plugins

# Live Plotters & Viewer Plugins

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [examples/gui/imgui_joint_control.py](examples/gui/imgui_joint_control.py)
- [examples/sensors/lidar_teleop.py](examples/sensors/lidar_teleop.py)
- [examples/viewer_plugin/mesh_point_selector.py](examples/viewer_plugin/mesh_point_selector.py)
- [examples/viewer_plugin/mouse_interaction.py](examples/viewer_plugin/mouse_interaction.py)
- [genesis/_main.py](genesis/_main.py)
- [genesis/engine/interactive_scene.py](genesis/engine/interactive_scene.py)
- [genesis/engine/sensors/tactile_shared.py](genesis/engine/sensors/tactile_shared.py)
- [genesis/ext/pyrender/overlay/plugin.py](genesis/ext/pyrender/overlay/plugin.py)
- [genesis/options/recorders.py](genesis/options/recorders.py)
- [genesis/options/sensors/tactile.py](genesis/options/sensors/tactile.py)
- [genesis/recorders/plotters.py](genesis/recorders/plotters.py)
- [genesis/utils/raycast.py](genesis/utils/raycast.py)
- [genesis/vis/keybindings.py](genesis/vis/keybindings.py)
- [genesis/vis/viewer_plugins/plugins/mouse_interaction.py](genesis/vis/viewer_plugins/plugins/mouse_interaction.py)
- [tests/rendering/test_imgui_overlay.py](tests/rendering/test_imgui_overlay.py)
- [tests/rendering/test_interactive_viewer.py](tests/rendering/test_interactive_viewer.py)

</details>



Genesis provides a robust framework for real-time data visualization, telemetry recording, and interactive simulation control. This system is divided into **Live Plotters**, which handle the streaming and rendering of scalar, image, and vector field telemetry, and **Viewer Plugins**, which extend the interactive 3D viewer with modular capabilities such as mouse-based physics manipulation (`MouseInteractionPlugin`), point selection, ImGui overlay panels (`ImGuiOverlayPlugin`), and raycast-accelerated interactions.

---

## Live Plotters

Live plotters are specialized `Recorder` subclasses designed to visualize simulation data in real-time. They support both `PyQtGraph` and `Matplotlib` backends and can optionally stream their rendered canvas output directly to video files via background writers.

### Architecture & Data Flow

Plotters rely on `LinePlotHelper` to manage rolling history buffers, ensuring visualization performance remains stable over extended execution runs `[genesis/recorders/plotters.py:115-126]()`. Data is sampled via user-defined `data_func` callables and processed asynchronously or synchronously through `RecorderManager` `[genesis/recorders/plotters.py:61-96]()`.

**Title: Plotter Data Processing Flow**
```mermaid
graph TD
    subgraph "Simulation Loop"
        A["Scene.step"] --> B["RecorderManager.step"]
    end

    subgraph "Data Acquisition"
        B --> C["data_func"]
        C --> D["data_to_array"]
    end

    subgraph "Processing and Buffering"
        D --> E["LinePlotHelper.process"]
        E --> F["RollingBuffer_history_length"]
    end

    subgraph "Rendering and Export"
        F --> G["_update_plot"]
        G --> H["GUIWindow_PyQtGraph_Or_Matplotlib"]
        G --> I["_frames_buffer"]
        I --> J["VideoFileWriter"]
    end
```
Sources: `[genesis/recorders/plotters.py:61-114]`, `[genesis/recorders/plotters.py:115-174]()`

### Plotter Implementations

1. **`PyQtLinePlotter`**: Built on top of `pyqtgraph`, offering high-performance real-time scalar plotting with minimal CPU overhead. It natively parses dictionary structures to set up multi-subplot grids `[genesis/recorders/plotters.py:228-335]()`.
2. **`MPLLinePlotter`**: Uses `matplotlib` for publication-quality rendering. It integrates canvas blitting to optimize drawing performance `[genesis/recorders/plotters.py:344-558]()`.
3. **`MPLImagePlotter`**: Stream renders 2D image arrays (such as camera buffers or depth maps) using `imshow` `[genesis/recorders/plotters.py:560-612]()`.
4. **`MPLVectorFieldPlotter`**: Renders 2D/3D spatial vector fields (e.g., tactile sensor displacement arrays) using `quiver` plots `[genesis/recorders/plotters.py:615-667]()`.

### Performance Optimizations

* **Matplotlib Blitting**: `MPLPlotter` implementations cache static background elements using `canvas.copy_from_bbox` and restore them via `canvas.restore_region` to bypass full-figure redraws `[genesis/recorders/plotters.py:465-485]()`.
* **Rolling Buffers**: `LinePlotHelper` limits internal data queues to `history_length`, avoiding memory leaks during long streaming sessions `[genesis/recorders/plotters.py:122-126]`, `[genesis/recorders/plotters.py:172-203]()`.

Sources: `[genesis/recorders/plotters.py:30-114]`, `[genesis/recorders/plotters.py:115-203]()`

---

## Viewer Plugins

Viewer plugins are modular components that attach to the `Viewer` instance. They intercept window events (mouse, keyboard) and inject custom render passes or physics interactions into the loop.

### Core Plugin Interface

The `ViewerPlugin` base class defines standard lifecycle hooks implemented by concrete plugins:
* `build(viewer, camera, scene)`: Initializes plugin resources when the viewer context is built `[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:85-94]()`.
* `on_mouse_press()`, `on_mouse_drag()`, `on_mouse_scroll()`: Handle input events `[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:95-120]()`.
* `on_draw()`: Called every frame for custom debug geometry or UI rendering.

### Raycasting Infrastructure

Plugins like `MouseInteractionPlugin` and mesh point selectors inherit from `RaycasterViewerPlugin`. They utilize a `Raycaster` object wrapping Bounding Volume Hierarchies (BVH) to resolve ray-mesh intersections across simulation environments `[genesis/vis/viewer_plugins/raycast.py:1-60]()`.

### Mouse Interaction Plugin

The `MouseInteractionPlugin` allows users to grab and drag rigid entities using a spring force model or direct position updates `[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:27-77]()`.

**Title: Mouse Interaction Code Entity Flow**
```mermaid
graph LR
    subgraph "Input Space"
        A["on_mouse_press"] --> B["_screen_position_to_ray"]
    end

    subgraph "Raycast Engine"
        B --> C["Raycaster.cast"]
        C --> D["RayHit_geom_link_position"]
    end

    subgraph "Interaction State"
        D --> E["_held_link"]
        E --> F["_update_drag_plane"]
    end

    subgraph "Physics Solver"
        F --> G["RigidLink.apply_force"]
    end
```
Sources: `[genesis/vis/viewer_plugins/plugins/mouse_interaction.py:95-190]`, `[genesis/vis/viewer_plugins/raycast.py:100-160]()`

### ImGui Overlays & Interactive Scene

The `ImGuiOverlayPlugin` provides an interactive control panel for simulation execution (play, pause, step, reset) and joint-level state inspection. It wraps the underlying simulation inside an `InteractiveScene` instance, queueing editing intent (such as scene rebuilds or joint adjustments) to be executed safely at the start of the next stepping thread iteration `[genesis/ext/pyrender/overlay/plugin.py:58-94]`, `[genesis/engine/interactive_scene.py:26-52]()`.

Sources: `[genesis/ext/pyrender/overlay/plugin.py:58-120]`, `[genesis/engine/interactive_scene.py:26-119]()`

---

## Keybindings System

Genesis provides a centralized keybinding manager handling named actions, modifier keys (`KeyMod.SHIFT`, `KeyMod.CTRL`, `KeyMod.ALT`), and trigger types `[genesis/vis/keybindings.py:1-256]()`.

### `Keybind` Actions

* `KeyAction.PRESS`: Triggered once when a key is pressed down `[genesis/vis/keybindings.py:237-238]()`.
* `KeyAction.RELEASE`: Triggered once when a key is released `[genesis/vis/keybindings.py:238-239]()`.
* `KeyAction.HOLD`: Triggered continuously every simulation step while the key remains depressed, making it suitable for continuous robot teleoperation `[genesis/vis/keybindings.py:240-241]()`.

Registrations are handled via `scene.viewer.register_keybinds()` using `Keybind` configurations mapped to pyglet-compatible `Key` enums `[genesis/vis/keybindings.py:19-230]`, `[tests/rendering/test_interactive_viewer.py:107-122]()`.

Sources: `[genesis/vis/keybindings.py:1-256]`, `[tests/rendering/test_interactive_viewer.py:100-125]()`

---

## Technical Data Summary

| Feature Category | Implementation Class | Primary Dependencies / Backends |
| :--- | :--- | :--- |
| **High-Perf Line Plot** | `PyQtLinePlotter` | `pyqtgraph` |
| **Quality Line Plot** | `MPLLinePlotter` | `matplotlib` (with blitting) |
| **Image Telemetry Stream** | `MPLImagePlotter` | `matplotlib.pyplot` |
| **Vector Field Stream** | `MPLVectorFieldPlotter` | `matplotlib.pyplot.quiver` |
| **Physics Mouse Dragging** | `MouseInteractionPlugin` | `Raycaster`, `RigidLink` |
| **GUI & Scene Control** | `ImGuiOverlayPlugin`, `InteractiveScene` | `imgui_bundle`, `pyrender` |
| **Keybindings Management** | `Keybind`, `Key` | Pyglet window event system |

Sources: `[genesis/recorders/plotters.py:1-35]`, `[genesis/ext/pyrender/overlay/plugin.py:58-110]`, `[genesis/vis/keybindings.py:1-40]()`

---

# Page: Testing, Benchmarking & CI/CD

# Testing, Benchmarking & CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/ISSUE_TEMPLATE/1-bug-report.yml](.github/ISSUE_TEMPLATE/1-bug-report.yml)
- [.github/ISSUE_TEMPLATE/2-feature-request.yml](.github/ISSUE_TEMPLATE/2-feature-request.yml)
- [.github/ISSUE_TEMPLATE/3-documentation.yml](.github/ISSUE_TEMPLATE/3-documentation.yml)
- [.github/ISSUE_TEMPLATE/config.yml](.github/ISSUE_TEMPLATE/config.yml)
- [.github/contributing/ARCHITECTURE.md](.github/contributing/ARCHITECTURE.md)
- [.github/contributing/CODING_CONVENTIONS.md](.github/contributing/CODING_CONVENTIONS.md)
- [.github/contributing/EXAMPLES.md](.github/contributing/EXAMPLES.md)
- [.github/contributing/PULL_REQUESTS.md](.github/contributing/PULL_REQUESTS.md)
- [.github/contributing/TESTING.md](.github/contributing/TESTING.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/alarm.yml](.github/workflows/alarm.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/generic.yml](.github/workflows/generic.yml)
- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/scripts/production_build.sh](.github/workflows/scripts/production_build.sh)
- [.gitignore](.gitignore)
- [CLAUDE.md](CLAUDE.md)
- [CODING_GUIDELINES.md](CODING_GUIDELINES.md)
- [genesis/utils/usd/usd_bake.py](genesis/utils/usd/usd_bake.py)

</details>



Genesis maintains a rigorous infrastructure for physics validation, performance monitoring, and automated deployment. This ensures that changes to the core `quadrants` kernels or the `Simulator` logic do not introduce physical inaccuracies or performance regressions.

## System Overview

The testing and CI/CD infrastructure is divided into three main layers: local unit testing via `pytest`, performance benchmarking with telemetry, and cloud-based CI/CD orchestration.

### 1. Physics Validation & Test Suite
The core test suite focuses on physical correctness and consistency. It includes automated comparisons against MuJoCo for rigid body dynamics, gradient checks for differentiable simulation, and specialized tests for deformable materials (MPM, SPH, PBD).

For details, see [Physics Validation & Test Suite](#11.1).

Sources: [.github/workflows/generic.yml:148-150]()

### 2. Performance Benchmarking & Alarms
Genesis tracks performance metrics (FPS, Compile Time, Memory) across various robot models and solvers, uploading telemetry to Weights & Biases (W&B) and checking regressions via automated alarm scripts.

For details, see [Performance Benchmarking & Regression Alarms](#11.2).

Sources: [.github/workflows/alarm.yml:84-107]()

### 3. CI/CD Workflows
The CI pipeline is orchestrated via GitHub Actions, utilizing high-performance nodes and container environments for testing.

Sources: [.github/workflows/production.yml:59-67](), [.github/workflows/generic.yml:17-26]()

---

## Code Entity Mapping

The following diagrams illustrate the relationship between workflow definitions, testing scripts, and contribution policy documents.

### CI/CD Orchestration to Code Mapping
```mermaid
graph TD
    subgraph "GitHub Actions Space"
        production_yml[".github/workflows/production.yml"] --> production_build_sh["production_build.sh"]
        alarm_yml[".github/workflows/alarm.yml"] --> alarm_py["alarm.py"]
        generic_yml[".github/workflows/generic.yml"] --> pytest_cli["pytest"]
    end

    subgraph "Testing & Monitoring Space"
        production_build_sh --> pytest_run["pytest (tests/)"]
        pytest_run --> test_rigid_benchmarks["test_rigid_benchmarks.py"]
        pytest_run --> test_rigid_physics["test_rigid_physics.py"]
    end

    subgraph "Metrics & Telemetry"
        test_rigid_benchmarks --> wandb_telemetry["W&B"]
        alarm_py --> wandb_telemetry
        alarm_py --> runtime_fps_csv["runtime_fps.csv"]
    end

    style production_yml stroke-dasharray: 5 5
    style alarm_yml stroke-dasharray: 5 5
    style generic_yml stroke-dasharray: 5 5
```
Sources: [.github/workflows/production.yml:1-10](), [.github/workflows/alarm.yml:94-107](), [.github/workflows/generic.yml:148-151]()

### Contribution and Coding Standards Mapping
```mermaid
graph TD
    subgraph "Policy & Guidelines Space"
        pull_requests_md["PULL_REQUESTS.md"] --> pre_commit["pre-commit"]
        coding_guidelines_md["CODING_GUIDELINES.md"] --> claude_md["CLAUDE.md"]
    end

    subgraph "Validation Space"
        pre_commit --> pytest_suite["pytest"]
        claude_md --> code_quality_checks["code_quality_checks"]
    end

    style pull_requests_md stroke-dasharray: 5 5
    style coding_guidelines_md stroke-dasharray: 5 5
```
Sources: [.github/contributing/PULL_REQUESTS.md:45-60](), [CLAUDE.md:1-48]()

---

## Contribution Guidelines & Coding Conventions

Contributors must adhere to strict guidelines specified in [.github/contributing/PULL_REQUESTS.md]() and `CLAUDE.md`. Key policies include:
- **No `getattr` / `hasattr`**: Use `None` initialization and `isinstance` checks instead [CLAUDE.md:5]().
- **Exact memory allocation**: Preallocation based on max size is prohibited; allocate the exact memory needed [CLAUDE.md:8]().
- **No reallocating quadrants data structures**: Size it once, when everything that determines its size is known [CLAUDE.md:9]().
- **Strongly typed structures**: Plain dicts for packing attributes are prohibited; use dataclasses or `NamedTuples` [CLAUDE.md:10]().
- **Vectorized operations**: Keep interop data as torch tensors or numpy arrays; numpy implementations must be fully vectorized [CLAUDE.md:7]().

Sources: [.github/contributing/PULL_REQUESTS.md:45-75](), [CLAUDE.md:1-36]()

---

## Related Pages
- [Physics Validation & Test Suite](#11.1)
- [Performance Benchmarking & Regression Alarms](#11.2)
- [Getting Started & Installation](#1.1)

---

# Page: Physics Validation & Test Suite

# Physics Validation & Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [genesis/__init__.py](genesis/__init__.py)
- [genesis/engine/solvers/rigid/collider/constants.py](genesis/engine/solvers/rigid/collider/constants.py)
- [genesis/engine/solvers/rigid/collider/mpr.py](genesis/engine/solvers/rigid/collider/mpr.py)
- [genesis/utils/misc.py](genesis/utils/misc.py)
- [genesis/version.py](genesis/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)
- [tests/core/test_quadrants.py](tests/core/test_quadrants.py)
- [tests/deformable/test_fem.py](tests/deformable/test_fem.py)
- [tests/grad/conftest.py](tests/grad/conftest.py)
- [tests/grad/test_rigid_constraints.py](tests/grad/test_rigid_constraints.py)
- [tests/particles/test_pbd.py](tests/particles/test_pbd.py)
- [tests/rigid/test_collision.py](tests/rigid/test_collision.py)
- [tests/rigid/test_collision_nonconvex.py](tests/rigid/test_collision_nonconvex.py)
- [tests/rigid/test_dynamics.py](tests/rigid/test_dynamics.py)
- [tests/rigid/test_friction.py](tests/rigid/test_friction.py)
- [tests/rigid/test_mujoco_parity.py](tests/rigid/test_mujoco_parity.py)
- [tests/rigid/test_narrowphase.py](tests/rigid/test_narrowphase.py)
- [tests/sensors/test_joint_torque.py](tests/sensors/test_joint_torque.py)
- [tests/utils/mujoco_parity.py](tests/utils/mujoco_parity.py)
- [tests/utils/simulators.py](tests/utils/simulators.py)

</details>



The Physics Validation & Test Suite in Genesis provides a rigorous framework for ensuring the accuracy, consistency, and performance of the multi-physics engine. It encompasses cross-engine validation against MuJoCo, unit testing for geometric and gradient operations, SPH density/pressure verification, integration tests for complex multi-solver scenarios, Quadrants compiler checks, and distributed execution using `pytest-xdist` with GPU affinity management.

Sources: [pyproject.toml:83-114](), [tests/conftest.py:28-171]()

---

## MuJoCo Consistency Framework

A primary validation mechanism for the `RigidSolver` is the MuJoCo consistency check. This suite ensures that Genesis's Articulated Body Dynamics (ABD) and contact resolution match the reference implementation in MuJoCo (`mujoco>=3.10.0,<3.11.0`) [pyproject.toml:106-106]().

### Core Validation Functions
The suite utilizes high-level functions defined in `tests/utils.py` to automate comparisons:
*   **`simulate_and_check_mujoco_consistency`**: Simulates a model in both Genesis and MuJoCo for a specified number of steps, comparing states (link positions, velocities, and joint positions) at each interval [tests/utils.py:688-757]().
*   **`check_mujoco_data_consistency`**: Compares internal data structures, such as mass matrices, Coriolis forces, and Jacobians, between the two engines [tests/utils.py:614-686]().
*   **`check_mujoco_model_consistency`**: Validates that the parsed kinematic tree and inertial properties in Genesis match the MuJoCo model [tests/utils.py:557-612]().

### Test Case Coverage
The validation suite covers a wide range of mechanical configurations through MJCF and URDF fixtures in `tests/rigid/test_mujoco_parity.py`:
*   **Basic Primitives**: Interactions involving boxes, spheres, and capsules on planes [tests/rigid/test_mujoco_parity.py:35-80]().
*   **Actuation & Control**: Consistency checks for motor, position, and velocity actuators [tests/rigid/test_mujoco_parity.py:100-140]().
*   **Complex Robots**: High-DOF systems like the Franka Panda, ANYmal C, and Unitree Go2 are tested for long-term integration stability [tests/rigid/test_mujoco_parity.py:150-200]().

Sources: [pyproject.toml:106-106](), [tests/utils.py:557-757](), [tests/rigid/test_mujoco_parity.py:35-200]().

---

## Gradient & Differentiable Simulation Tests

Genesis provides extensive tests for its differentiable physics engine, ensuring that gradients computed via the adjoint method or backpropagation through the simulation match finite-difference (FD) approximations.

### Gradient Matching Suite
Tests in `tests/grad/` validate the `gs.grad` module and solver sensitivity:
*   **`assert_grad_matches_fd`**: A utility function that perturbs simulation inputs (positions, velocities, forces) and compares the resulting gradient of a loss function against numerical differentiation [tests/grad/utils.py:22-85]().
*   **Kinematics Gradients**: `test_fk_grad_matches_fd` validates Forward Kinematics (FK) gradients for various joint types, including revolute, prismatic, spherical, and free joints [tests/grad/test_rigid_dynamics.py:26-119]().
*   **Dynamics Optimization**: `test_reference_trajectory_recovery_converges` uses `torch.optim.Adam` to recover initial velocities or control forces by minimizing trajectory error, demonstrating end-to-end gradient flow [tests/grad/test_rigid_optim.py:16-84]().

### Collision & Constraint Gradients
*   **Collision Gradients**: Validates gradients through contact normals and penetration depths for rigid bodies [tests/grad/test_rigid_collision.py:10-95]().
*   **Constraint Gradients**: Ensures gradients are correctly propagated through the iterative constraint solver for joint limits and equality constraints [tests/grad/test_rigid_constraints.py:15-110]().

Sources: [tests/grad/utils.py:22-85](), [tests/grad/test_rigid_dynamics.py:26-119](), [tests/grad/test_rigid_optim.py:16-84]().

---

## Geometric, BVH, & Collision Validation Tests

The collision testing pipeline (`tests/rigid/test_collision.py`, `tests/rigid/test_collision_nonconvex.py`) validates broadphase, narrowphase, and contact generation across primitives and complex meshes.

### Narrowphase & MPR Verification
*   **MPR Parameters & Tolerances**: The Minkowski Portal Refinement (`MPR`) solver is configured with strict thresholds (`CCD_EPS`, `CCD_TOLERANCE`, `CCD_ITERATIONS`) managed in `genesis/engine/solvers/rigid/collider/mpr.py` [genesis/engine/solvers/rigid/collider/mpr.py:15-26](). Scratch memory states are allocated via `MPR.activate()` [genesis/engine/solvers/rigid/collider/mpr.py:33-41]().
*   **Edge Cases & Drift Prevention**: `test_edge_cases` and `test_no_drift` verify that objects resting on inclined planes or complex meshes do not experience spurious kinetic energy buildup or positional drift [tests/rigid/test_collision.py:38-56](), [tests/rigid/test_collision.py:168-183]().
*   **Non-Convex & Multi-Contact Wedging**: `test_inner_corner_multi_contact` ensures that objects wedged into inner corners of non-convex meshes (such as an L-shaped barrier) generate valid multi-contact constraints rather than single-normal spurting [tests/rigid/test_collision_nonconvex.py:115-194]().

Sources: [genesis/engine/solvers/rigid/collider/mpr.py:15-41](), [tests/rigid/test_collision.py:38-183](), [tests/rigid/test_collision_nonconvex.py:115-194]().

---

## Deformable, SPH, & Friction Integration Tests

Physics integration tests check multi-body stability, material properties, and friction dynamics under loading conditions.

*   **Friction & Joint Losses**: `test_set_dofs_frictionloss_physics` verifies that joint friction losses correctly retard motion across time steps for hinged and sliding joints [tests/rigid/test_friction.py:19-60]().
*   **Static Friction & Cone Modes**: `test_static_friction` validates both pyramidal noslip post-processing steps and elliptic friction cone convergence for stacked boxes against vertical walls [tests/rigid/test_friction.py:103-140]().
*   **Box-Box Dynamics & Gravity**: `test_gravity` and `test_box_box_dynamics` ensure acceleration vectors and resting contact forces match analytical expectations [tests/rigid/test_dynamics.py:17-84](), [tests/rigid/test_dynamics.py:122-141]().

Sources: [tests/rigid/test_friction.py:19-140](), [tests/rigid/test_dynamics.py:17-141]().

---

## Quadrants & Compiler Validation Tests

Genesis relies on `quadrants` (`quadrants==1.3.3`) for cross-platform kernel compilation across CUDA, AMD ROCm, Apple Metal, Vulkan, and CPU [pyproject.toml:13](), [README.md:38]().
*   **Zero-Copy and Array Modes**: Tests in `tests/core/test_quadrants.py` validate zero-copy tensor sharing via DLPack and correctness across dynamic vs. static array modes (`use_ndarray`) [genesis/__init__.py:117-145]().
*   **Deterministic Execution**: Global configuration flags such as `use_deterministic_algorithms` ensure reproducible rollouts by settling runtime execution choices [genesis/__init__.py:150-152]().

Sources: [pyproject.toml:13](), [README.md:38](), [genesis/__init__.py:117-152]().

---

## Infrastructure, Distributed Execution & GPU Affinity

Genesis uses `pytest` integrated with `pytest-xdist` for distributed execution across CPU cores and GPUs [pyproject.toml:85-86]().

### GPU Affinity & Resource Management
The test runner suite manages resource allocation in `tests/conftest.py`:
*   **Distributed Workers**: Workers are managed via `pytest-xdist`. The suite detects worker execution using the `PYTEST_XDIST_WORKER` environment variable [tests/conftest.py:151-152]().
*   **GPU Backend Enforcement**: For benchmarks, the suite enforces the GPU backend and prevents execution on CPU to ensure performance metrics are valid [tests/conftest.py:168-173]().
*   **Headless Rendering & Display**: Headless execution is configured via `pyglet` and EGL drivers (`has_egl`, `has_display`) before importing Genesis [tests/conftest.py:28-73]().

### Snapshot Testing
Genesis utilizes `syrupy` for visual regression testing [pyproject.toml:97](). The `PNGImageSnapshotExtension` compares rendered output against gold-standard snapshots [tests/conftest.py:20-22](). Snapshot regeneration is forced to run serially as it is incompatible with `pytest-xdist` [tests/conftest.py:182-187]().

Sources: [pyproject.toml:85-97](), [tests/conftest.py:20-187]().

---

### System Flow Diagram: Physics Validation Pipeline

Title: "PhysicsValidationPipeline"
```mermaid
graph TD
    subgraph "ModelDefinition"
        A["MJCF/URDF Fixture"] --> B["xml_path fixture"]
    end

    subgraph "GenesisPipeline"
        B --> C["gs.Scene.add_entity"]
        C --> D["gs.Scene.build"]
        D --> E["RigidSolver.step"]
    end

    subgraph "MuJoCoPipeline"
        B --> F["mujoco.MjModel.from_xml_string"]
        F --> G["mujoco.mj_step"]
    end

    subgraph "ComparisonEngine"
        E --> H["simulate_and_check_mujoco_consistency"]
        G --> H
        H --> I["assert_allclose(qpos, qvel)"]
    end
```
Sources: [tests/utils.py:688-757](), [genesis/engine/scene.py:114-175]().

---

### Code Entity Map: Gradient & Collision Validation Logic

Title: "GradientAndCollisionValidationMapping"
```mermaid
graph LR
    subgraph "Test Suite"
        TS_FD["assert_grad_matches_fd"]
        TS_Optim["test_reference_trajectory_recovery"]
        TS_MPR["test_inner_corner_multi_contact"]
    end

    subgraph "Differentiable & Collider Core"
        G_Tape["gs.grad.Tape"]
        G_Adjoint["Adjoint Solver"]
        G_MPR["MPR.activate"]
    end

    TS_FD --> G_Tape
    TS_FD --> G_Adjoint
    G_Tape --> G_Adjoint
    TS_MPR --> G_MPR
    G_MPR --> TS_Optim
```
Sources: [tests/grad/utils.py:22-85](), [tests/grad/test_rigid_optim.py:48-57](), [genesis/engine/solvers/rigid/collider/mpr.py:33-41]().

---

# Page: Performance Benchmarking & Regression Alarms

# Performance Benchmarking & Regression Alarms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/genesis_image_ver](.github/genesis_image_ver)
- [.github/nyx_plugin_commit](.github/nyx_plugin_commit)
- [.github/workflows/alarm.yml](.github/workflows/alarm.yml)
- [.github/workflows/examples.yml](.github/workflows/examples.yml)
- [.github/workflows/generic.yml](.github/workflows/generic.yml)
- [.github/workflows/nyx_plugin.yml](.github/workflows/nyx_plugin.yml)
- [.github/workflows/production.yml](.github/workflows/production.yml)
- [.github/workflows/scripts/alarm.py](.github/workflows/scripts/alarm.py)
- [.github/workflows/scripts/production_build.sh](.github/workflows/scripts/production_build.sh)
- [.gitignore](.gitignore)
- [genesis/utils/usd/usd_bake.py](genesis/utils/usd/usd_bake.py)
- [tests/benchmarks/test_rigid.py](tests/benchmarks/test_rigid.py)
- [tests/gpu_info.py](tests/gpu_info.py)
- [tests/monitor_test_mem.py](tests/monitor_test_mem.py)
- [tests/upload_benchmarks_table_to_wandb.py](tests/upload_benchmarks_table_to_wandb.py)

</details>



The Genesis performance benchmarking suite provides a robust framework for tracking simulation throughput, compilation latency, and memory utilization across various hardware backends. This system is integrated into the CI/CD pipeline to detect performance regressions automatically using a specialized "Alarm" system that compares current PR metrics against historical baselines stored in Weights & Biases (W&B).

## Benchmark Suite Architecture

The primary entry point for benchmarking is the rigid body benchmark suite defined in `tests/benchmarks/test_rigid.py`, which sets up standardized scenes, measurement protocols, and historical options compatibility using git commit timestamps `[tests/benchmarks/test_rigid.py:38-106]()`.

### Scene Factories & Solver Options
The suite uses dynamic configuration functions like `get_rigid_solver_options()` and `get_file_morph_options()` to adjust solver tolerances, iteration counts, and decomposition parameters to ensure consistent evaluation across different historical revisions `[tests/benchmarks/test_rigid.py:38-105]`, `[tests/benchmarks/test_rigid.py:108-173]()`. The benchmark environments cover various robot morphologies, including legged locomotion, robotic manipulation, and high-DoF dexterous hands.

### Metrics Measurement
Benchmarks are executed to capture three primary dimensions of performance:
1.  **JIT Compilation Time**: The time taken for the `quadrants` backend to compile simulation kernels during initial scene building.
2.  **Runtime Throughput**: Measured in Frames Per Second (`runtime_fps`), representing simulation steps per second across parallel environments.
3.  **Memory Utilization**: Peak VRAM consumption tracked during execution (`max_mem_mb`) `[tests/monitor_test_mem.py:84-90]()`.

**Diagram: Benchmark Execution & Telemetry Flow**

```mermaid
graph TD
    subgraph "Natural Language Space"
        B_REQ["Benchmark Request"]
        M_COLL["Memory Polling"]
        T_UPLOAD["Telemetry Upload"]
    end

    subgraph "Code Entity Space"
        TS["test_rigid.py"]
        MON["monitor_test_mem.py"]
        WUB["upload_benchmarks_table_to_wandb.py"]
        G_BACK["detect_gpu_backend()"]
    end

    B_REQ --> TS
    TS --> MON
    MON --> G_BACK
    MON --> T_UPLOAD
    T_UPLOAD --> WUB
```
Sources: `[tests/benchmarks/test_rigid.py:38-105]()`, `[tests/monitor_test_mem.py:9-11]()`, `[tests/monitor_test_mem.py:54-60]()`, `[tests/upload_benchmarks_table_to_wandb.py:27-29]()`.

---

## Telemetry & Monitoring

### Memory Monitoring
Memory usage is tracked by a standalone background process implemented in `tests/monitor_test_mem.py`. It polls GPU memory usage at a fixed `CHECK_INTERVAL` of `2.0` seconds `[tests/monitor_test_mem.py:14-14]()`. 
*   **Backend Abstraction**: `get_cuda_usage()` invokes `detect_gpu_backend()` to interface with hardware backends `[tests/monitor_test_mem.py:54-60]()`.
*   **Process Attribution**: `get_test_name_by_pid()` uses `psutil` to inspect active `pytest` processes and extract test names from command lines `[tests/monitor_test_mem.py:63-81]()`.
*   **Data Aggregation**: `format_result_line()` structures peak memory metrics into pipe-delimited strings for downstream log parsers `[tests/monitor_test_mem.py:84-90]`.

### W&B Integration
Results are uploaded to Weights & Biases via `upload_benchmarks_table_to_wandb.py`, tracking commit hashes and distinct benchmark configuration identifiers.

| Metric | Code Identifier | Description |
| :--- | :--- | :--- |
| **FPS** | `runtime_fps` | Total steps per second across all parallel environments. |
| **Compile Time** | `compile_time` | Time spent in JIT kernel compilation and initialization. |
| **Memory** | `max_mem_mb` | Peak VRAM recorded by backend per-process queries `[tests/monitor_test_mem.py:54-60]()`. |

Sources: `[tests/monitor_test_mem.py:14-14]`, `[tests/monitor_test_mem.py:54-90]`, `[tests/upload_benchmarks_table_to_wandb.py:27-38]()`.

---

## Regression Alarm System

The Alarm system (`.github/workflows/scripts/alarm.py`) acts as a CI gatekeeper, comparing current pull request metrics against historical baselines fetched from W&B.

### Detection Logic
The script parses results files using `parse_results_file()`, mapping configuration strings into hashable `frozendict` objects via `config_params_str_to_fdict()` `[.github/workflows/scripts/alarm.py:48-64]`, `[.github/workflows/scripts/alarm.py:112-115]()`. Sorting and filtering are handled by `SortKey` based on configuration parameter dimensions `[.github/workflows/scripts/alarm.py:83-110]()`.
*   **Tolerance Levels**: Defined in `.github/workflows/alarm.yml`:
    *   `runtime-fps-regression-tolerance-pct`: `8` `[.github/workflows/alarm.yml:99-99]()`.
    *   `compile-time-regression-tolerance-pct`: `30` `[.github/workflows/alarm.yml:100-100]()`.
    *   `mem-regression-tolerance-pct`: `4` `[.github/workflows/alarm.yml:101-101]()`.
*   **Exit Status**: Exits with code `42` on regression, or `43` on large deviations `[.github/workflows/alarm.yml:106-107]()`.

**Diagram: Alarm System & CI Orchestration Flow**

```mermaid
graph LR
    subgraph "CI Orchestration"
        AW[".github/workflows/alarm.yml"]
        PW[".github/workflows/production.yml"]
    end

    subgraph "Logic & Data"
        SCR["alarm.py"]
        RES["parse_results_file()"]
        FDICT["config_params_str_to_fdict()"]
        SK["SortKey"]
    end

    PW -- "Artifacts" --> AW
    AW -- "Executes" --> SCR
    SCR --> RES
    RES --> FDICT
    FDICT --> SK
    SK --> WANDB[("W&B Cloud API")]
```
Sources: `[.github/workflows/alarm.yml:53-70]`, `[.github/workflows/scripts/alarm.py:48-64]`, `[.github/workflows/scripts/alarm.py:83-110]`, `[.github/workflows/scripts/alarm.py:112-115]()`.

---

## Slurm & CoreWeave CI Orchestration

Genesis utilizes an exclusive Slurm allocation on CoreWeave infrastructure via `.github/workflows/production.yml` to prevent noisy-neighbor variance during benchmarking.

### Environment Provisioning & Build
The `production_build.sh` script prepares the container environment:
1.  Installs `uv` for rapid dependency resolution `[.github/workflows/scripts/production_build.sh:5-6]()`.
2.  Configures CUDA PyTorch (`cu129`) to match the Slurm container driver `[.github/workflows/scripts/production_build.sh:13-13]()`.
3.  Installs Genesis with `dev`, `render`, and `usd` extras alongside `pyuipc` `[.github/workflows/scripts/production_build.sh:16-16]()`.

Sources: `[.github/workflows/production.yml:38-50]`, `[.github/workflows/scripts/production_build.sh:5-16]()`.

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [RELEASE.md](RELEASE.md)
- [genesis/__init__.py](genesis/__init__.py)
- [genesis/constants.py](genesis/constants.py)
- [genesis/engine/scene.py](genesis/engine/scene.py)
- [genesis/engine/simulator.py](genesis/engine/simulator.py)
- [genesis/engine/solvers/base_solver.py](genesis/engine/solvers/base_solver.py)
- [genesis/engine/solvers/rigid/constraint/solver.py](genesis/engine/solvers/rigid/constraint/solver.py)
- [genesis/engine/solvers/rigid/constraint/solver_breakdown.py](genesis/engine/solvers/rigid/constraint/solver_breakdown.py)
- [genesis/engine/solvers/rigid/rigid_solver.py](genesis/engine/solvers/rigid/rigid_solver.py)
- [genesis/engine/states/solvers.py](genesis/engine/states/solvers.py)
- [genesis/utils/array_class.py](genesis/utils/array_class.py)
- [genesis/utils/misc.py](genesis/utils/misc.py)
- [genesis/version.py](genesis/version.py)
- [pyproject.toml](pyproject.toml)
- [tests/conftest.py](tests/conftest.py)

</details>



This glossary defines fundamental terms, abbreviations, and domain-specific concepts used within the Genesis codebase. It provides a mapping between natural language descriptions and their technical implementations.

## Core Simulation Concepts

| Term | Definition | Code Pointer |
|:---|:---|:---|
| **Scene** | The top-level container for a simulation, orchestrating solvers, entities, and visualizers. | [genesis/engine/scene.py:142-2090]() |
| **Simulator** | The internal engine within a `Scene` that manages the execution and coupling of multiple physics solvers. | [genesis/engine/simulator.py:1-10]() |
| **Morph** | A hybrid representation of geometry and initial pose (e.g., Box, Mesh, URDF, MJCF). | [genesis/options/morphs.py:1-50]() |
| **Entity** | A physical object in the simulation instantiated from a Morph and managed by a specific Solver. | [genesis/engine/entities/base_entity.py:1-50]() |
| **KinematicEntity** | Base class for articulated systems providing FK, Jacobian, and IK, used for visualization or physics. | [genesis/engine/entities/rigid_entity.py:1-100]() |
| **Solver** | A computational backend responsible for simulating specific physics (Rigid, MPM, FEM, etc.). | [genesis/engine/solvers/base_solver.py:1-50]() |
| **Substep** | A single integration step within a simulation frame. A `step()` call may involve multiple substeps. | [genesis/engine/scene.py:1-50]() |
| **Coupler** | A module that handles interactions and force exchanges between different solvers (e.g., Rigid-Soft coupling). | [genesis/engine/scene.py:1-50]() |

**Sources:** [genesis/engine/scene.py:142-2090](), [genesis/engine/entities/rigid_entity.py:1-100](), [genesis/options/morphs.py:1-50]()

---

## Backend & Computation

### Quadrants (qd)
Genesis relies on **Quadrants**, a high-performance JIT-compiled backend for physics kernels. It provides data-oriented structures like `qd.Tensor`, `qd.Field`, and `qd.func` for differentiable programming. [genesis/__init__.py:14-21]()
- **Data Oriented:** Genesis uses data-oriented programming principles via the Quadrants compiler to execute optimized physics updates across hardware backends. [genesis/utils/array_class.py:1-40]()
- **Array Class:** Utility functions in `genesis/utils/array_class.py` provide factory methods like `V()` and `V_VEC()` for creating Quadrants-managed tensors. [genesis/utils/array_class.py:19-34]()

### Implementation Flow: Initialization
The following diagram shows how `gs.init()` configures the global state and selects the appropriate backend.

Title: Genesis Initialization and Backend Selection
```mermaid
graph TD
    A["gs.init()"] --> B["get_device()"]
    B --> C["Check CUDA/Metal/CPU"]
    C --> D["Set backend"]
    D --> E["Configure Quadrants"]
    E --> F["Set precision (f32/f64)"]
    F --> G["_initialized = True"]
    
    subgraph "Global_State_genesis/__init__.py"
        D["backend"]
        F["qd_float"]
        G["_initialized"]
    end

    subgraph "Device_Logic_genesis/utils/misc.py"
        B["get_device()"]
        C["torch.cuda.is_available()"]
    end
```
**Sources:** [genesis/__init__.py:59-174](), [genesis/utils/misc.py:175-204](), [genesis/utils/array_class.py:19-34]()

---

## Rigid Body Dynamics (ABD)

### Articulated Body Dynamics (ABD)
The `RigidSolver` implements ABD for simulating robotic systems with joints. [genesis/engine/solvers/rigid/rigid_solver.py:1-141]()
- **Link:** A rigid component of an articulated body, represented by links in kinematic trees. [genesis/engine/solvers/rigid/rigid_solver.py:1-141]()
- **Joint:** A connection between links (Revolute, Prismatic, Fixed, Free). [genesis/engine/solvers/rigid/constraint/solver.py:101-150]()
- **DOF (Degree of Freedom):** An independent parameter of a joint's motion. [genesis/engine/solvers/rigid/constraint/solver.py:101-150]()
- **Q-Position (qpos):** The generalized coordinates representing the state of all joints in the system. [genesis/engine/solvers/rigid/rigid_solver.py:1-141]()

### Data Structures
Genesis uses a data-oriented approach for rigid states, defined in solver states and specialized state classes.

| Class | Role | Code Pointer |
|:---|:---|:---|
| `RigidSolverState` | Top-level state container for the RigidSolver. | [genesis/engine/states/solvers.py:1-50]() |
| `ConstraintState` | Manages Jacobian matrices (`jac`), diagonals (`diag`), and solver variables for contact/joints. | [genesis/engine/solvers/rigid/constraint/solver.py:146-157]() |

**Sources:** [genesis/engine/solvers/rigid/rigid_solver.py:1-141](), [genesis/engine/states/solvers.py:1-50](), [genesis/engine/solvers/rigid/constraint/solver.py:146-157]()

---

## Physics Solvers Glossary

### MPM (Material Point Method)
Used for simulating continuum materials like sand, snow, and liquids.
- **P2G / G2P:** Particle-to-Grid and Grid-to-Particle transfers.
- **Deformation Gradient ($F$):** Tracks material deformation over time.

### Constraint Solver
Resolves contacts and joint limits using iterative methods. [genesis/engine/solvers/rigid/constraint/solver.py:101-157]()
- **Noslip:** A post-processing step to enforce zero slip at contacts, implemented in `noslip.py`. [genesis/engine/solvers/rigid/constraint/solver.py:36-36]()
- **Contact Island:** A group of connected entities used for parallelized constraint solving to improve convergence. [genesis/engine/solvers/rigid/constraint/solver.py:23-33]()
- **Elliptic Friction Cone:** A high-fidelity static friction model. [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:30-31]()

### Implementation: Rigid Physics Step
Title: Rigid Solver Substep Pipeline
```mermaid
graph TD
    A["RigidSolver.step()"] --> B["kernel_clear_external_force"]
    B --> C["func_forward_kinematics_batch"]
    C --> D["Collider.check_collisions()"]
    D --> E["ConstraintSolver.solve()"]
    E --> F["func_integrate()"]
    F --> G["func_update_geoms()"]

    subgraph "ABD_Kernels_genesis/engine/solvers/rigid/abd/"
        C["forward_kinematics.py"]
        F["forward_dynamics.py"]
    end

    subgraph "Constraint_Logic_genesis/engine/solvers/rigid/constraint/"
        E["solver.py"]
    end
```
**Sources:** [genesis/engine/solvers/rigid/rigid_solver.py:1-141](), [genesis/engine/solvers/rigid/constraint/solver.py:101-157]()

---

## Geometry & Assets

### Asset Formats
Supported formats defined in `pyproject.toml` and morph options: [pyproject.toml:1-80]()
- **URDF (.urdf):** Unified Robot Description Format.
- **MJCF (.xml):** MuJoCo XML format.
- **Mesh (.obj, .stl, .glb):** Standard 3D geometry formats.
- **USD (.usd, .usdz):** Universal Scene Description.

### Implementation: Mesh Loading Pipeline
Title: Asset to Entity Transformation
```mermaid
graph LR
    subgraph "File_Space"
        A[".urdf"]
        B[".xml (MJCF)"]
    end

    subgraph "Parsing_Logic_genesis/utils/"
        A --> C["urdf"]
        B --> D["mjcf"]
        C --> E["KinematicEntity._load_model()"]
        D --> E
    end

    subgraph "Entity_Space_genesis/engine/entities/"
        E --> F["RigidEntity"]
        E --> G["RigidGeom"]
        E --> H["RigidJoint"]
    end
```
**Sources:** [genesis/engine/scene.py:142-2090](), [pyproject.toml:1-80]()

---

## Mathematical & Utility Terms

- **SDF (Signed Distance Function):** A representation of geometry where each point stores its distance to the nearest surface. [genesis/engine/solvers/rigid/rigid_solver.py:1-141]()
- **Convex Decomposition (CoACD):** The process of breaking a complex concave mesh into multiple convex sub-meshes. [pyproject.toml:65-65]()
- **Tetrahedralization (TetGen):** Converting a surface mesh into a volumetric mesh of tetrahedra for FEM/PBD simulation. [pyproject.toml:52-52]()
- **Adjoint Method:** A technique used in differentiable simulation to compute gradients by backpropagating through time. [genesis/engine/solvers/rigid/rigid_solver.py:82-90]()

**Sources:** [genesis/engine/solvers/rigid/rigid_solver.py:82-141](), [pyproject.toml:52-65]()