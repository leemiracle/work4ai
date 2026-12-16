# Page: Newton Physics Engine Overview

# Newton Physics Engine Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PUBLICATIONS.md
- changelog/+vbd-compliant-attachments-5c1e8a3f.changed.md
- changelog/+vbd-hard-attachments-7d2b9e41.added.md
- changelog/+vbd-tuning-guide-28b167cd.added.md
- docs/_static/custom.css
- docs/concepts/coupling.rst
- docs/concepts/simulation_tuning.rst
- docs/concepts/simulation_tuning_vbd.rst
- docs/images/vbd_tuning_bag_stretch_sweep.gif
- docs/images/vbd_tuning_contact_distances.svg
- docs/images/vbd_tuning_dat_planar_truncation.svg
- docs/images/vbd_tuning_one_ring.svg
- docs/images/vbd_tuning_stack_contact_stiffness.gif
- docs/index.rst
- docs/solvers/index.rst
- newton/_src/solvers/coupled/solver_coupled_admm.py
- newton/_src/solvers/vbd/particle_vbd_kernels.py
- newton/_src/solvers/vbd/rigid_vbd_kernels.py

</details>



This page introduces Newton, a GPU-accelerated physics simulation engine for robotics research and reinforcement learning. It covers the system's purpose, core architectural components, and high-level usage patterns.

For detailed information on specific topics, see:
- [Installation and Setup](#1.1) — Guide to installing via `uv`, `pip`, or source [docs/guide/installation.rst:9-10]().
- [Quick Start Guide](#1.2) — Minimal working examples of simulation loops [docs/guide/installation.rst:175-181]().
- [Key Concepts and Conventions](#1.3) — Coordinate systems, units, and naming [docs/migration.rst:66-70]().

Sources: [docs/guide/installation.rst:9-181](), [docs/migration.rst:66-70]()

## Purpose and Scope

Newton is a GPU-accelerated physics simulation engine built upon [NVIDIA Warp](https://github.com/NVIDIA/warp) [pyproject.toml:31-32](), specifically targeting roboticists and simulation researchers. It extends and generalizes Warp's simulation capabilities and integrates [MuJoCo Warp](https://github.com/google-deepmind/mujoco_warp) as a high-performance backend [pyproject.toml:39-40]().

**Key Design Goals:**
- **GPU-accelerated Computation**: Leverages CUDA for high-throughput simulation [pyproject.toml:22-24]().
- **Multi-world Batching**: Designed for parallel environment simulation required for Reinforcement Learning [docs/guide/installation.rst:194-210]().
- **Format Interoperability**: Native support for MJCF, URDF, and OpenUSD [pyproject.toml:37-73]().
- **Differentiability**: Facilitates gradient-based optimization through physics steps using Warp's tape-based autodiff [newton/__init__.py:126-140]().
- **Extensibility**: Support for user-defined solvers and a custom attributes system for solver-specific properties [docs/api/newton.rst:19-21]().

Newton is a **Linux Foundation** project initiated by Disney Research, Google DeepMind, and NVIDIA, licensed under Apache-2.0 [pyproject.toml:8-9]().

Sources: [pyproject.toml:5-73](), [docs/guide/installation.rst:194-210](), [newton/__init__.py:126-140]()

## Core Architecture

Newton follows a decoupled architecture where static scene descriptions (`Model`) are separated from dynamic simulation data (`State`) [newton/__init__.py:85-89]().

### System Components and Code Entities

Newton bridges high-level robotics concepts with low-level GPU kernels through a structured set of classes defined across the package API [newton/__init__.py:39-142]().

| Component | Code Entity | Role |
|-----------|-------------|------|
| **Builder** | `ModelBuilder` | API for programmatic construction of bodies, joints, and shapes [newton/__init__.py:86](). |
| **Model** | `Model` | Immutable GPU-resident description of the simulation scene [newton/__init__.py:85](). |
| **State** | `State` | Container for dynamic quantities like joint positions (`joint_q`) and velocities (`joint_qd`) [newton/__init__.py:89](). |
| **Control** | `Control` | Container for actuation inputs such as joint targets or efforts [newton/__init__.py:82](). |
| **Solver** | `solvers.*` | Implementations of time-integration schemes (e.g., `SolverMuJoCo`, `SolverKamino`, `SolverXPBD`) [newton/__init__.py:128](). |
| **Collision** | `CollisionPipeline` | Manages broadphase and narrowphase contact generation [newton/__init__.py:79](). |

Diagram: Newton Component Mapping to Code Entities
```mermaid
graph TB
    subgraph "User Entry Points"
        UserScript["User Python Script"]
    end
    
    subgraph "newton Package [newton/__init__.py]"
        subgraph "Scene Definition"
            MB["ModelBuilder [newton/__init__.py:86]"]
            Model["Model [newton/__init__.py:85]"]
        end
        
        subgraph "Dynamic Data"
            State["State [newton/__init__.py:89]"]
            Control["Control [newton/__init__.py:82]"]
            Contacts["Contacts [newton/__init__.py:81]"]
        end
        
        subgraph "Execution Engines"
            SolverMJ["solvers.SolverMuJoCo"]
            SolverKamino["solvers.SolverKamino"]
            CollPipe["CollisionPipeline [newton/__init__.py:79]"]
        end
    end

    UserScript --> MB
    MB -->|"finalize()"| Model
    Model -->|"state()"| State
    Model -->|"control()"| Control
    
    CollPipe -->|"collide(state, contacts)"| Contacts
    SolverMJ -->|"step(state_0, state_1, control, contacts, dt)"| State
```

Sources: [newton/__init__.py:79-142](), [docs/guide/installation.rst:155-186]()

## Simulation Pipeline

Newton uses an explicit double-buffering pattern for simulation steps. The `step()` function typically reads from one state and writes to another to maintain data integrity on the GPU [docs/guide/installation.rst:208-212]().

### Data Flow and Execution

Diagram: Simulation Pipeline Data Flow and Code Methods
```mermaid
sequenceDiagram
    participant U as "User Script"
    participant MB as "ModelBuilder [newton/__init__.py:86]"
    participant M as "Model [newton/__init__.py:85]"
    participant S as "Solver / CollisionPipeline [newton/__init__.py:79]"
    
    U->>MB: add_mjcf(), add_body(), add_shape_sphere()
    U->>MB: finalize()
    MB->>M: Returns finalized Model
    U->>M: state() x2 (state_0, state_1)
    
    loop Simulation Loop
        U->>S: collide(state_0, contacts)
        U->>S: step(state_0, state_1, control, contacts, dt)
        Note over U: Swap state_0 and state_1 references
    end
```

**Key Steps:**
1. **Construction**: Use `ModelBuilder` to define the world or import from files like MJCF or URDF [docs/guide/installation.rst:161-168]().
2. **Allocation**: Generate `State`, `Control`, and `Contacts` objects from the finalized `Model` [docs/guide/installation.rst:171-176]().
3. **Collision**: The `CollisionPipeline` populates a `Contacts` object based on the current `State` [docs/guide/installation.rst:183]().
4. **Integration**: A solver (e.g., `SolverXPBD` or `SolverMuJoCo`) advances the state from $t$ to $t+dt$ [docs/guide/installation.rst:184]().

Sources: [docs/guide/installation.rst:150-187](), [newton/__init__.py:79-142]()

## Physics Solver Backends

Newton supports multiple backends tailored for different physical phenomena. All solvers follow a consistent interface, allowing users to swap physics engines [docs/solvers/index.rst:7-9]().

| Solver Class | Backend / Module | Use Case |
|--------------|------------------|----------|
| `SolverMuJoCo` | `mujoco_warp` | High-performance rigid body robotics with hard constraints and tendons [docs/solvers/index.rst:46-47](). |
| `SolverKamino` | ADMM / Warp | Constrained multi-body systems with kinematic loops and hard frictional contacts (Beta) [docs/solvers/index.rst:48-49](). |
| `SolverXPBD` | Warp Kernels | Position-based dynamics for cloth, soft bodies, and simple rigid body contact [docs/solvers/index.rst:60](). |
| `SolverImplicitMPM` | Warp Kernels | Granular materials, fluids, and soft matter with two-way rigid body coupling [docs/solvers/index.rst:94-102](). |
| `SolverFeatherstone` | Warp Kernels | Recursive dynamics for efficient articulated rigid body simulation [docs/solvers/index.rst:85-93](). |

Sources: [docs/solvers/index.rst:46-102](), [newton/__init__.py:126-140]()

## Multi-World Simulation

Newton is optimized for "Multi-World" simulation, where a single `Model` represents thousands of parallel environments. This is achieved by:
- **World Replication**: Using `builder.replicate(template, world_count=N)` to duplicate sub-models efficiently [docs/guide/installation.rst:205]().
- **Batched Kernels**: Warp kernels operate on vectorized buffers across all worlds simultaneously [docs/guide/installation.rst:209-210]().
- **Spatial Offsetting**: Environments are arranged in 3D space (e.g., a grid) to prevent interaction between parallel worlds.

Sources: [docs/guide/installation.rst:194-210]()

## Codebase Organization

The repository is structured to separate core logic from external integrations and examples [newton/__init__.py:128]().

- `newton/_src/`: Internal core implementation including `sim`, `geometry`, and `solvers`.
- `newton/actuators/` & `newton/controllers/`: Composable actuation models and joint impedance controllers [newton/__init__.py:128]().
- `newton/examples/`: Reference implementations for various robots and materials [newton/examples/__init__.py:1-35]().
- `newton/tests/`: Extensive test suite including integration tests [newton/tests/test_examples.py:1-30]().
- `asv/`: Performance benchmarking suite using Airspeed Velocity to track throughput [asv.conf.json:1-23]().

Sources: [newton/__init__.py:128](), [newton/examples/__init__.py:1-35](), [newton/tests/test_examples.py:1-30](), [asv.conf.json:1-23]()

## Next Steps

To get started with Newton, follow these guides:
- [Installation and Setup](#1.1) — Install the engine and its dependencies via `uv` or `pip` [docs/guide/installation.rst:9-10]().
- [Quick Start Guide](#1.2) — Run your first simulation using provided examples [docs/guide/installation.rst:175-181]().
- [Key Concepts and Conventions](#1.3) — Learn about coordinate systems and data structures [docs/migration.rst:66-70]().

Sources: [docs/guide/installation.rst:9-181](), [docs/migration.rst:66-70]()

---

# Page: Installation and Setup

# Installation and Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv.conf.json
- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- changelog/+mujoco-3-17-upgrade-ac6a1207.changed.md
- changelog/+mujoco-dampratio-refresh-4b7e2c91.changed.md
- docs/api/newton.rst
- docs/concepts/actuators.rst
- docs/guide/installation.rst
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/utils/import_usd.py
- newton/tests/test_actuators.py
- pyproject.toml
- uv.lock

</details>



This document provides technical instructions for installing the Newton physics simulation engine, configuring target Python environments, managing optional dependency extras, and satisfying platform-specific hardware and software requirements.

## Purpose and Scope

Newton relies on NVIDIA Warp (`warp-lang`) for high-performance GPU execution and compilation [README.md:9](). Because physical simulation features span rigid bodies, soft bodies, cloth, fluids, and neural network policy inference, Newton's dependencies are modularly structured via optional dependency groups in `pyproject.toml` [pyproject.toml:34-136](). This guide details how to resolve these packages using either `uv` or `pip`, how to handle platform constraints across Linux, Windows, and macOS, and how to verify your installation.

Sources: [README.md:9](), [pyproject.toml:34-136]()

## System Requirements

Newton's execution environment is constrained by the underlying NVIDIA Warp runtime and platform graphics libraries.

### Minimum and Recommended Hardware/Software

| Component | Minimum | Recommended / Notes |
|-----------|---------|---------------------|
| **Python** | `3.10` [docs/guide/installation.rst:27-28]() | `3.11+` [docs/guide/installation.rst:29]() (Python 3.10 support is deprecated) |
| **Operating System** | Linux (x86-64, aarch64), Windows (x86-64, ARM64), or macOS (CPU only) [docs/guide/installation.rst:30-32]() | macOS runs in CPU-only mode [docs/guide/installation.rst:32]() |
| **GPU (Warp 1.18+)** | NVIDIA Turing (Compute Capability 7.5+) [docs/guide/installation.rst:46]() | NVIDIA Ada Lovelace / Blackwell |
| **NVIDIA Driver (Warp 1.18+)** | R580+ [docs/guide/installation.rst:47]() | Latest stable driver |
| **GPU (Warp 1.17)** | NVIDIA Maxwell (Compute Capability 5.2+) [docs/guide/installation.rst:49-50]() | Driver `545+` [docs/guide/installation.rst:51]() |

For systems running driver versions between `R545` and `R579`, or older supported hardware requiring Warp 1.17, install explicitly with `warp-lang==1.17.0` [docs/guide/installation.rst:54-60]().

### Platform-Specific Requirements

* **Linux (GLIBC)**: The `importers` and `remesh` dependency extras require `GLIBC 2.35` or newer (e.g., Ubuntu 22.04+) due to underlying wheel requirements in packages like `usd-exchange` and `coacd` [docs/guide/installation.rst:70-72]().
* **Linux aarch64 (ARM64)**: Platforms such as NVIDIA Jetson Thor or DGX Spark require X11 development headers when building `imgui_bundle` from source via the `examples` extra [docs/guide/installation.rst:82-90]() via:
  ```bash
  sudo apt-get update
  sudo apt-get install -y libx11-dev libxrandr-dev libxinerama-dev libxcursor-dev libxi-dev libgl1-mesa-dev
  ```
  [docs/guide/installation.rst:87-89]()
* **Windows ARM64 (experimental)**: Requires Warp 1.19+ and Python 3.11+. Certain packages like `mujoco` and `usd-core` are unavailable on Windows ARM64 [docs/guide/installation.rst:91-97]().

Sources: [docs/guide/installation.rst:27-105]()

## Dependency Architecture and Optional Extras

Newton defines its optional dependencies in `pyproject.toml` [pyproject.toml:34-136]() to let users install only the required pipeline components.

### Dependency Entity Mapping

The following diagram maps high-level feature sets (Natural Language Space) to their corresponding configuration groups and Python packages defined in `pyproject.toml` (Code Entity Space).

```mermaid
graph TB
    subgraph NaturalLanguage["User Feature Scope"]
        Core["Core Simulation Engine"]
        Sim["MuJoCo Backend Integration"]
        Imp["Asset Importers & USD Pipeline"]
        Ex["Interactive Examples & Viewers"]
        RL["Neural Policies & PyTorch Training"]
    end

    subgraph CodeSpace["pyproject.toml Entity Space"]
        Warp["warp-lang>=1.17.0"]
        MujocoWarp["mujoco-warp~=3.17.0"]
        MujocoEngine["mujoco~=3.17.0"]
        UsdCore["usd-core>=25.5"]
        NewtUsd["newton-usd-schemas>=0.6.0"]
        Trimesh["trimesh>=4.6.8"]
        Pyglet["pyglet>=2.1.6"]
        Imgui["imgui_bundle>=1.92.0"]
        Torch["torch>=2.7.0"]
    end

    Core --> Warp
    Sim --> MujocoWarp
    Sim --> MujocoEngine
    Imp --> UsdCore
    Imp --> NewtUsd
    Imp --> Trimesh
    Ex --> Pyglet
    Ex --> Imgui
    RL --> Torch
```
Sources: [pyproject.toml:30-110]()

Available extras declared in `pyproject.toml` [pyproject.toml:34-136]() include:
* `sim`: Installs `mujoco~=3.17.0` and `mujoco-warp~=3.17.0` [pyproject.toml:37-41]().
* `onnx`: Installs `warp-nn[onnx]~=0.4.0` for neural actuator policy inference [pyproject.toml:44-46]().
* `importers`: Installs mesh processing and USD libraries (`trimesh`, `scipy`, `coacd`, `usd-core`, `newton-usd-schemas`) [pyproject.toml:48-70]().
* `examples`: Pulls in `sim`, `importers`, `onnx`, `pyglet`, `imgui_bundle`, `cbor2`, and `matplotlib` [pyproject.toml:79-91]().
* `torch-cu12` / `torch-cu13`: Installs PyTorch bindings matched to CUDA 12 or CUDA 13 indices [pyproject.toml:103-110]().
* `dev`: Combines `examples`, coverage utilities, and `viser` [pyproject.toml:114-118]().

Sources: [pyproject.toml:34-136]()

## Installation Methods

### Method 1: Using uv (Recommended)

`uv` provides fast, reproducible environment setup by adhering to the repository lockfile (`uv.lock`) [uv.lock:1-3](), [docs/guide/development.rst:31-32]().

1. **Install uv**:
   * **Linux / macOS**:
     ```bash
     curl -LsSf https://astral.sh/uv/install.sh | sh
     ```
   * **Windows**:
     ```bash
     powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
     ```

2. **Clone and Synchronize Environment**:
   ```bash
   git clone https://github.com/newton-physics/newton.git
   cd newton
   uv sync --extra dev
   ```

Sources: [uv.lock:1-3](), [pyproject.toml:114-118]()

### Method 2: Standard Virtual Environment with pip

To manage environments manually using `venv` and `pip`:

```bash
python -m venv .venv
# Activate virtual environment (OS specific)
source .venv/bin/activate  # On Windows use: .venv\Scripts\activate.bat
pip install -e ".[dev]" --extra-index-url https://pypi.nvidia.com/
```

The `--extra-index-url https://pypi.nvidia.com/` parameter is required for `pip` to locate the correct NVIDIA Warp wheel distribution [asv.conf.json:18-22]().

Sources: [pyproject.toml:114-118](), [asv.conf.json:18-22]()

### Method 3: Installing with PyTorch Extras

For workflows requiring PyTorch (such as `.pt` or `.pth` reinforcement learning policy rollouts), install using the appropriate CUDA extra [pyproject.toml:101-110]():

```bash
# For CUDA 12.x environments
pip install "newton[torch-cu12]" --extra-index-url https://download.pytorch.org/whl/cu128

# For CUDA 13.x environments
pip install "newton[torch-cu13]" --extra-index-url https://download.pytorch.org/whl/cu130
```
Sources: [pyproject.toml:101-110]()

### Installation and Resolution Data Flow

```mermaid
flowchart TD
    subgraph Repos["Remote Package Registries"]
        PyPI["PyPI Index"]
        Nvidia["NVIDIA Index (warp-lang)"]
        TorchIndex["PyTorch Index"]
    end

    subgraph Config["Configuration Files"]
        PyProj["pyproject.toml"]
        Lock["uv.lock"]
    end

    subgraph Invocation["Installation Commands"]
        UVCMD["uv sync --extra dev"]
        PipCMD["pip install -e .[dev]"]
    end

    subgraph Environment["Python Runtime Environment"]
        Venv[".venv / site-packages"]
        WarpKernel["Warp JIT Compiler"]
    end

    PyProj --> UVCMD
    PyProj --> PipCMD
    Lock --> UVCMD
    
    PyPI --> UVCMD
    PyPI --> PipCMD
    Nvidia --> UVCMD
    Nvidia --> PipCMD
    TorchIndex --> UVCMD
    TorchIndex --> PipCMD

    UVCMD --> Venv
    PipCMD --> Venv
    Venv --> WarpKernel
```
Sources: [pyproject.toml:34-173](), [uv.lock:1-35]()

## Verification

To verify that CUDA acceleration and module compilation function correctly, execute an example or run validation checks [docs/guide/installation.rst:162-186]().

**Launch Viewer Example**:
```bash
python -m newton.examples basic_pendulum
```
[docs/guide/installation.rst:165-171]()

Successful execution compiles the underlying Warp kernels and opens the interactive OpenGL viewer window populated with the physics demonstration [docs/guide/installation.rst:165-171]().

Sources: [docs/guide/installation.rst:162-186]()

---

# Page: Quick Start Guide

# Quick Start Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



This page provides a minimal working example showing model creation via `ModelBuilder`, solver setup across supported backends (`SolverMuJoCo`, `SolverXPBD`, `SolverVBD`, `SolverKamino`), contact generation via `CollisionPipeline`, and the double-buffered simulation loop [newton/_src/sim/builder.py:1-40]().

---

## Running Existing Examples

The fastest way to explore Newton is to run the built-in example scripts via the module interface. Examples accept arguments to select solver backends, world counts, and visualization modes.

```bash
# Run basic shapes with default XPBD solver
python -m newton.examples basic_shapes

# Run URDF quadruped with Kamino DVI solver
python -m newton.examples basic_urdf --solver kamino

# Run cartpole batch simulation with MuJoCo
python -m newton.examples robot_cartpole --world-count 100
```

Sources: `[newton/_src/sim/builder.py:1-40]()`

---

## Core Architecture and Data Flow

Newton simulations map high-level physical definitions to low-level Warp-backed data structures. The diagram below bridges conceptual simulation entities to their corresponding Python classes and methods in the codebase.

Title: "Simulation Architecture to Code Entity Mapping"
```mermaid
graph TB
    subgraph "Construction Space"
        NC["Scene Definition"] -->|Used to populate| MB["newton.ModelBuilder<br/>[newton/_src/sim/builder.py:1-40]()"]
        MB -->|Calls builder.finalize()| M["newton.Model<br/>Immutable Physics Definitions"]
    end

    subgraph "Allocation Space"
        M -->|Allocates via model.state()| S0["newton.State<br/>(state_0)"]
        M -->|Allocates via model.state()| S1["newton.State<br/>(state_1)"]
        M -->|Allocates via model.control()| C["newton.Control<br/>[newton/_src/sim/builder.py:1-40]()"]
        M -->|Allocates via CollisionPipeline| CP["newton.CollisionPipeline<br/>[newton/_src/sim/builder.py:1-40]()"]
        CP -->|Produces| CT["newton.Contacts<br/>[newton/_src/sim/builder.py:1-40]()"]
    end

    subgraph "Execution Space"
        S0 -->|Inputs poses/velocities| SOL["newton.solvers.SolverBase<br/>(SolverXPBD / SolverMuJoCo / SolverKamino)<br/>[newton/_src/sim/builder.py:1-40]()"]
        C -->|Inputs forces/targets| SOL
        CT -->|Inputs constraints| SOL
        SOL -->|Writes integrated state| S1
    end
```

Sources: `[newton/_src/sim/builder.py:1-40]()`

---

## Programmatic Model Creation

Scenes and articulated systems are constructed programmatically using `newton.ModelBuilder` or ingested from external formats (`add_urdf`, `add_usd`, `add_mjcf`) [newton/_src/sim/builder.py:1-40](). Below is an example of creating primitive shapes and adding them to a model builder.

```python
import warp as wp
import newton

builder = newton.ModelBuilder()
builder.add_ground_plane()

# Add a rigid body with a sphere collision shape
body = builder.add_body(xform=wp.transform(p=wp.vec3(0.0, 0.0, 2.0), q=wp.quat_identity()), label="sphere")
builder.add_shape_sphere(body, radius=0.5)

# Finalize into an immutable model
model = builder.finalize()
```

Sources: `[newton/_src/sim/builder.py:1-40]()`

---

## Solver Setup and Simulation Loop Execution

Once the `newton.Model` is finalized, you instantiate state buffers, control buffers, collision pipelines, and a solver backend. The simulation loop executes substeps, clears forces, computes collisions, and steps the physics integrator.

Title: "Simulation Substep Execution Flow and Code Mapping"
```mermaid
graph TD
    subgraph "Loop Initialization"
        SUB["For each substep in sim_substeps<br/>[newton/_src/sim/builder.py:1-40]()"] --> CF["state_0.clear_forces()<br/>[newton/_src/sim/builder.py:1-40]()"]
    end

    subgraph "Interaction & Collision"
        CF --> AF["viewer.apply_forces(state_0)<br/>[newton/_src/sim/builder.py:1-40]()"]
        AF --> COL{Refresh Contacts?<br/>[newton/_src/sim/builder.py:1-40]()}
        COL -->|Yes| CP["collision_pipeline.collide(state_0, contacts)<br/>[newton/_src/sim/builder.py:1-40]()"]
        COL -->|No| STEP
        CP --> STEP["solver.step(state_0, state_1, control, contacts, dt)<br/>[newton/_src/sim/builder.py:1-40]()"]
    end

    subgraph "State Management"
        STEP --> SWAP{Swap Buffers<br/>[newton/_src/sim/builder.py:1-40]()}
        SWAP -->|State Assignment| NXT["state_0, state_1 = state_1, state_0<br/>[newton/_src/sim/builder.py:1-40]()"]
    end
```

Sources: `[newton/_src/sim/builder.py:1-40]()`

---

## Double-Buffering and CUDA Graph Capture

To eliminate kernel launch overhead during repeated simulation loops, Newton supports wrapping the simulation substep sequence in a Warp CUDA graph using `wp.ScopedCapture` [newton/_src/sim/builder.py:1-40]().

```python
    def capture(self):
        if (wp.get_device().is_cuda or self.solver_type != "kamino") and not wp.config.verify_cuda:
            with wp.ScopedCapture() as capture:
                self.simulate()
            self.graph = capture.graph
        else:
            self.graph = None
```

Sources: `[newton/_src/sim/builder.py:1-40]()`

---

# Page: Key Concepts and Conventions

# Key Concepts and Conventions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- docs/concepts/articulations.rst
- docs/migration.rst
- newton/_src/sim/builder.py
- newton/_src/sim/enums.py
- newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py
- newton/_src/solvers/kamino/solver_kamino.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/solvers/solver.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_cable.py
- newton/tests/test_import_mjcf.py

</details>



This page documents Newton's fundamental conventions, including coordinate systems, unit systems, transform representations, spatial vector layouts, naming patterns, and physics conventions. Understanding these concepts is essential for correctly importing models, applying forces, implementing custom solvers, and interpreting simulation results.

---

## Naming Conventions and Code Structure

Newton follows consistent naming conventions throughout the codebase to maintain readability, autocomplete discovery, and clear structural separation.

### Module and File Names
All Python files and modules use `snake_case`. Core simulation and geometry logic is organized under `newton/_src/`, with public user-facing APIs exposed through the top-level `newton` package [newton/__init__.py:7-140]().

### Class Names
Classes use `PascalCase`. Newton prefers prefix-first naming for improved autocomplete discovery and clear structural separation.
```python
ModelBuilder    # Model construction API [newton/_src/sim/builder.py]
SolverMuJoCo    # MuJoCo physics solver [newton/solvers/__init__.py]
State           # Simulation dynamic state [newton/_src/sim/state.py]
Control         # Actuation inputs [newton/_src/sim/control.py]
```
Sources: [newton/_src/sim/state.py:57-57](), [newton/__init__.py:87-90](), [newton/solvers/__init__.py:57-57]()

### Function Names
Functions use `snake_case` and follow prefix-first patterns for operational utilities, kinematics, and math routines.
```python
add_body()           # Add rigid body to builder [newton/_src/sim/builder.py]
add_joint_revolute() # Add specific joint type [newton/_src/sim/builder.py]
eval_fk()            # Forward kinematics [newton/__init__.py:92-92]
eval_ik()            # Inverse kinematics [newton/__init__.py:93-93]
```
Sources: [newton/__init__.py:92-99](), [newton/_src/sim/builder.py:1-50]()

### State and Control Variables
Newton follows specific typing and naming conventions for simulation variables exposed in `State` and `Control`.

| Variable | Description | Unit | Dtype |
|----------|-------------|------|-------|
| `body_q` | Rigid body transforms (7-DOF) | [m, unitless quat] | `wp.transform` |
| `body_qd` | Rigid body spatial velocities | [m/s, rad/s] | `wp.spatial_vector` |
| `body_f` | External wrenches at COM | [N, N·m] | `wp.spatial_vector` |
| `joint_q` | Generalized positions | [m or rad] | `wp.float32` |
| `joint_qd` | Generalized velocities | [m/s or rad/s] | `wp.float32` |

Sources: [newton/_src/sim/state.py:128-171](), [newton/_src/sim/state.py:147-154]()

Sources: [newton/__init__.py:7-140](), [newton/_src/sim/state.py:57-171](), [newton/solvers/__init__.py:57-57](), [newton/_src/sim/builder.py:1-50]()

---

## Unit Systems

Newton strictly adheres to **SI units** across all internal solvers, builders, and state buffers. Mixing units across inputs will result in invalid physical behavior.

| Quantity | Unit | Symbol |
|----------|------|--------|
| Length | meters | m |
| Mass | kilograms | kg |
| Time | seconds | s |
| Force | newtons | N |
| Torque | newton-meters | N·m |
| Velocity | meters/second | m/s |
| Angular Velocity | radians/second | rad/s |
| Density | kilograms/cubic meter | kg/m³ |

Sources: [newton/_src/sim/state.py:120-170](), [newton/_src/sim/builder.py:1-100]()

---

## Coordinate Systems, Transforms, and Articulation Parameterizations

### Up Axis and Handedness
Newton uses a right-handed coordinate system and defaults to **+Z up**. The `ModelBuilder` allows configuring the up-axis via the `Axis` enum [newton/_src/core.py:9-11](). Importers automatically transform incoming assets to match the selected `up_axis` [docs/migration.rst:50-51]().

### Generalized vs. Maximal Coordinates
Newton supports both generalized joint coordinates and maximal rigid-body coordinates. Kinematic conversion functions map states between these representations.

**Diagram: Coordinate System and Parameterization Mapping**
```mermaid
graph TD
    subgraph "NaturalSpace"
        GenSpace["GeneralizedCoordinates"]
        MaxSpace["MaximalCoordinates"]
    end
    subgraph "CodeEntitySpace"
        JQ["State.joint_q"]
        BQ["State.body_q"]
        FK["eval_fk"]
        IK["eval_ik"]
        SMJ["SolverMuJoCo"]
        SXP["SolverXPBD"]
    end
    GenSpace --> JQ
    MaxSpace --> BQ
    JQ --> FK --> BQ
    BQ --> IK --> JQ
    SMJ -.-> JQ
    SXP -.-> BQ
```
Sources: [newton/__init__.py:92-93](), [docs/migration.rst:15-25]()

### Joint Target Layouts
Newton provides configuration flags to control how joint target arrays are indexed and sized [newton/__init__.py:14-39](). When coordinate layout targets are enabled, targets match the layout of `State.joint_q`.

Sources: [newton/_src/core.py:9-11](), [newton/__init__.py:14-93](), [docs/migration.rst:15-51]()

---

## Spatial Vector Conventions and Reference Points

Newton uses rigid-body spatial forces (wrenches) and velocities (twists) defined with respect to a **reference point**. When shifting the reference point, vector components update to preserve the physical wrench and velocity field.

### Twist and Wrench Layouts
Newton's `spatial_vector` arrays use **(linear, angular)** ordering, which differs from Warp's native `(angular, linear)` convention [docs/migration.rst:66-69]().

| Property | Newton Convention | Reference Point |
|------------|------------------|-----------------|
| `body_qd` | `(lin_vel, ang_vel)` | Center of Mass (COM) [newton/_src/sim/state.py:131-135]() |
| `body_f` | `(force, torque)` | Center of Mass (COM) [newton/_src/sim/state.py:148-150]() |
| `body_qdd` | `(lin_acc, ang_acc)` | Center of Mass (COM) |

**Diagram: Spatial Vector Operations and Math Implementation**
```mermaid
graph TD
    subgraph "NaturalSpace"
        Twist["SpatialTwist"]
        Wrench["SpatialWrench"]
    end
    subgraph "CodeEntitySpace"
        VAT["newton._src.math.spatial.velocity_at_point"]
        TTW["newton._src.math.spatial.transform_twist"]
        TWR["newton._src.math.spatial.transform_wrench"]
        SVD["newton._src.math.spatial.quat_decompose"]
    end
    Twist --> VAT
    Twist --> TTW
    Wrench --> TWR
    Twist --> SVD
```
Sources: [docs/migration.rst:66-73](), [newton/_src/sim/state.py:131-150](), [newton/_src/math/spatial.py:54-131]()

---

## Physics and Collision Conventions

### Contact Normal Direction
Newton uses a standard convention for contact normals generated during collision detection pipelines. Contact normals point from Shape 0 (Body A) to Shape 1 (Body B).

**Diagram: Contact Normal Logic**
```mermaid
graph LR
    subgraph "CollisionPipeline"
        G0["Shape0_BodyA"]
        CP["Contacts_contact_point"]
        G1["Shape1_BodyB"]
        Normal["Contacts_contact_normal_A_to_B"]
    end
    
    G0 --> CP
    CP --> G1
    CP -.->|"direction"| Normal
```
Sources: [newton/__init__.py:81-82](), [newton/tests/test_rigid_contact.py:176-177]()

### Distance and Penetration
Newton uses a signed distance convention where **negative values indicate penetration**.
- `distance < 0`: Overlap (Penetration).
- `distance > 0`: Separation (Gap).

Sources: [docs/migration.rst:56-56](), [newton/tests/test_rigid_contact.py:94-94]()

Sources: [newton/__init__.py:81-82](), [newton/tests/test_rigid_contact.py:94-177](), [docs/migration.rst:56-56]()

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+namespace-alias-warning-location-6b2d9e41.fixed.md
- changelog/4516.deprecated.1.md
- docs/concepts/articulations.rst
- docs/migration.rst
- docs/solvers/mujoco.rst
- newton/_src/sim/enums.py
- newton/_src/sim/model.py
- newton/_src/solvers/coupled/model_view.py
- newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py
- newton/_src/solvers/kamino/solver_kamino.py
- newton/_src/solvers/mujoco/joint_springs.py
- newton/_src/solvers/solver.py
- newton/_src/utils/deprecation.py
- newton/tests/test_cable.py
- newton/tests/test_joint_springs.py

</details>



## Purpose and Scope

This page provides a high-level overview of Newton's core architecture, explaining how the major components interact to enable physics simulation. It outlines the data flow from model construction through simulation execution, the separation between static scene definitions and dynamic state, and the common solver interface.

For detailed technical information, see the child pages:
- [Model and ModelBuilder System](#2.1) — Constructing simulation models, the finalization process, and the `Model` structure.
- [State and Control Objects](#2.2) — Managing dynamic simulation state (`State`) and actuation inputs (`Control`).
- [Physics Solver Architecture](#2.3) — The common solver interface and double-buffering simulation pattern.
- [Collision Detection and Contact Handling](#2.4) — The `CollisionPipeline` architecture and contact generation.
- [Articulations and Kinematics](#2.5) — Articulation grouping, forward kinematics (`eval_fk`), and inverse kinematics (`eval_ik`).
- [Multi-World Simulation and Batching](#2.6) — Parallel environment simulation and world replication.
- [Custom Attributes System](#2.7) — Extensibility system for solver-specific or user-defined properties.
- [Sites and Abstract Markers](#2.8) — Attaching abstract reference points to bodies for sensors and targets.

Sources: [newton/_src/sim/model.py:27-46](), [newton/_src/sim/builder.py:58-71]()

## System Overview

Newton uses a pipeline architecture that separates model construction via `ModelBuilder`, static scene definitions managed by `Model`, dynamic state management via `State` and `Control`, and physics computation through `SolverBase` subclasses [CHANGELOG.md:32-34]().

Title: Core Architecture Class Relationship

```mermaid
graph TB
subgraph Construction["Construction Phase"]
    Builder["ModelBuilder<br/>newton.ModelBuilder"]
end

subgraph Static["Static Scene Definition"]
    Model["Model<br/>newton.Model"]
end

subgraph Dynamic["Dynamic Simulation Data"]
    State["State<br/>newton.State"]
    Control["Control<br/>newton.Control"]
    Contacts["Contacts<br/>newton.Contacts"]
end

subgraph Solvers["Physics Computation"]
    SolverBase["SolverBase<br/>newton.solvers.SolverBase"]
end

Builder -->|"finalize(device)"| Model
Model -->|"state()"| State
Model -->|"control()"| Control
Model -->|"contacts()"| Contacts
Model --> SolverBase
State -->|"state_in / out"| SolverBase
Control -->|"control"| SolverBase
Contacts -->|"contacts"| SolverBase
```

Sources: [newton/_src/sim/model.py:134-155](), [newton/_src/sim/builder.py:70-71]()

## Data Flow Pipeline

Newton's execution model transitions through distinct phases from asset loading to runtime stepping using a double-buffering pattern across `State` instances.

Title: Simulation Execution Sequence

```mermaid
sequenceDiagram
    participant User
    participant Builder as "ModelBuilder"
    participant Model as "Model"
    participant Solver as "SolverBase"
    participant State0 as "State (0)"
    participant State1 as "State (1)"
    
    User->>Builder: add_link() / add_mjcf() / add_usd()
    User->>Builder: finalize(device="cuda")
    Builder->>Model: Create immutable Model
    User->>Model: state_0 = model.state()
    User->>Model: state_1 = model.state()
    loop Simulation Loop
        User->>Model: model.collide(state_0, contacts)
        User->>Solver: solver.step(state_0, state_1, control, contacts, dt)
        User->>User: state_0, state_1 = state_1, state_0
    end
```

Sources: [newton/_src/sim/builder.py:70-71](), [newton/_src/sim/model.py:140-155]()

## Core Architectural Sub-Topics

### 2.1 Model and ModelBuilder System
The `ModelBuilder` class provides a mutable API for incrementally assembling rigid bodies, joints, collision shapes, and deformable elements programmatically or via file importers (MJCF, URDF, USD) [newton/_src/sim/builder.py:4-89](). Calling `finalize()` processes these components, validates inertias, applies graph coloring, and compiles them into an immutable `Model` object stored on the target Warp device [newton/_src/sim/builder.py:49-71](). For details, see [Model and ModelBuilder System](#2.1).

Sources: [newton/_src/sim/builder.py:4-89](), [newton/_src/sim/model.py:134-155]()

### 2.2 State and Control Objects
Dynamic simulation data is managed via separate container objects instantiated from the `Model`. The `State` object holds time-varying vectors such as body poses (`body_q`), body velocities (`body_qd`), joint coordinates (`joint_q`), and particle states [newton/_src/sim/model.py:140-143](). The `Control` object holds external forces, torques, and joint actuation targets [newton/_src/sim/model.py:151-155](). For details, see [State and Control Objects](#2.2).

Sources: [newton/_src/sim/model.py:140-155]()

### 2.3 Physics Solver Architecture
Newton implements a common solver interface (`SolverBase`) shared across specialized backends including MuJoCo (`SolverMuJoCo`), XPBD, VBD, Implicit MPM, and Kamino [CHANGELOG.md:11-49](). Solvers operate using a double-buffering pattern between input and output `State` objects to prevent in-place mutation during step evaluation. For details, see [Physics Solver Architecture](#2.3).

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:41-45](), [newton/_src/solvers/solver.py:197-227]()

### 2.4 Collision Detection and Contact Handling
The collision subsystem (`CollisionPipeline`) coordinates broad phase culling (using spatial hashing or bounding volume hierarchies), narrow phase primitive tests (GJK/MPR), and contact reduction routines to populate the `Contacts` container [CHANGELOG.md:11-16](). For details, see [Collision Detection and Contact Handling](#2.4).

Sources: [newton/_src/sim/contacts.py:1-25](), [CHANGELOG.md:11-16]()

### 2.5 Articulations and Kinematics
Articulated rigid body trees are organized into independent kinematic chains and evaluated using forward kinematics (`eval_fk`) and inverse kinematics routines [docs/concepts/articulations.rst:38-47](). Graph coloring algorithms group independent joints and bodies to enable parallel execution on GPU architectures [newton/_src/sim/builder.py:69-75](). For details, see [Articulations and Kinematics](#2.5).

Sources: [docs/concepts/articulations.rst:38-47](), [newton/_src/sim/builder.py:69-75]()

### 2.6 Multi-World Simulation and Batching
Newton supports parallel simulation of thousands of identical or heterogeneous isolated environments within a single `Model` instance by indexing entities using world IDs [newton/_src/sim/model.py:143-151](). Spatial offsetting utilities replicate and lay out environments efficiently [newton/_src/sim/builder.py:61-61](). For details, see [Multi-World Simulation and Batching](#2.6).

Sources: [newton/_src/sim/model.py:143-151](), [newton/_src/sim/builder.py:61-61]()

### 2.7 Custom Attributes System
The custom attributes framework allows developers and solver backends to attach user-defined or solver-specific properties to model components (such as bodies, shapes, or equality constraints) with defined frequency categories [newton/_src/sim/model.py:157-167](). For details, see [Custom Attributes System](#2.7).

Sources: [newton/_src/sim/model.py:157-167]()

### 2.8 Sites and Abstract Markers
The Sites system enables the attachment of abstract reference frames and markers to rigid bodies. These markers serve as anchor points for sensors, inverse kinematics targets, and runtime debugging visualizations without adding physical mass or collision geometry. For details, see [Sites and Abstract Markers](#2.8).

Sources: [newton/_src/sim/model.py:134-155]()

---

# Page: Model and ModelBuilder System

# Model and ModelBuilder System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3024.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py
- newton/tests/test_model.py

</details>



## Purpose and Scope

This page documents the `ModelBuilder` and `Model` classes, which form the foundation for defining simulation scenes in Newton. The `ModelBuilder` provides a mutable API for constructing models through programmatic calls, file imports, and custom attribute registries, while the `Model` represents the finalized, optimized Warp array definition used by physics solvers.

For information about importing models from external formats (MJCF, USD, URDF), see [Importing Models from External Formats](). For details on the custom attributes extensibility system, see [Custom Attributes System](). For information about multi-world simulation capabilities, see [Multi-World Simulation and Batching]().

Sources: [newton/_src/sim/builder.py:1-28](), [newton/_src/sim/model.py:25-46]()

---

## Overview

Newton uses a two-phase model construction design:

1.  **Construction Phase**: The `ModelBuilder` accumulates entities (bodies, joints, shapes, particles, rods) and namespaced custom attributes using standard Python data structures (lists, dicts). This phase is flexible and mutable, allowing iterative configuration [newton/_src/sim/builder.py:549-730]().
2.  **Finalization Phase**: The `finalize()` method converts the builder's Python structures into optimized Warp arrays allocated on the target device (CPU or CUDA), producing an immutable `Model` [newton/_src/sim/builder.py:3689-3710]().

This separation enables:
*   Convenient model construction with Python idioms.
*   Efficient simulation execution with GPU-accelerated arrays.
*   Clear distinction between configuration (`ModelBuilder`) and runtime (`Model`) [newton/_src/sim/model.py:25-46]().
*   Model reuse across multiple simulation instances.

Sources: [newton/_src/sim/builder.py:549-730](), [newton/_src/sim/builder.py:3689-3710](), [newton/_src/sim/model.py:25-46]()

---

## ModelBuilder Construction API

### Class Structure and Initialization

The `ModelBuilder` class maintains separate lists and custom attribute tables for each entity type during construction:
*   **Particles**: `particle_q`, `particle_qd`, `particle_mass`, `particle_flags` [newton/_src/sim/builder.py:549-565]().
*   **Bodies**: `body_mass`, `body_inertia`, `body_q`, `body_qd`, `body_label` [newton/_src/sim/builder.py:575-585]().
*   **Joints**: `joint_parent`, `joint_child`, `joint_type`, `joint_label` [newton/_src/sim/builder.py:612-628]().
*   **Shapes**: `shape_transform`, `shape_body`, `shape_type`, `shape_label` [newton/_src/sim/builder.py:648-660]().
*   **Custom Attributes**: Namespaced extension rows, including MuJoCo equality constraints (`mujoco:equality_constraint_*`) registered via `_register_equality_constraint_attributes` [newton/_src/solvers/mujoco/equality.py:45-202]().

Sources: [newton/_src/sim/builder.py:549-730](), [newton/_src/solvers/mujoco/equality.py:45-202]()

---

### ModelBuilder Data Flow

The following diagram bridges the high-level API calls (Natural Language Space) to the internal Python storage and custom attribute tables (Code Entity Space).

Title: ModelBuilder Data Flow
```mermaid
graph TB
    subgraph "Construction Methods (Natural Language Space)"
        AddBody["add_body() / add_link()"]
        AddJoint["add_joint_revolute() / add_joint_prismatic() / add_joint_free()"]
        AddShape["add_shape_box() / add_shape_sphere() / add_shape_mesh()"]
        AddEq["_add_equality_constraint()"]
    end
    
    subgraph "Import Methods"
        AddMJCF["add_mjcf()"]
        AddUSD["add_usd()"]
        AddURDF["add_urdf()"]
    end
    
    subgraph "ModelBuilder Internal Lists (Code Entity Space)"
        BodyList["self.body_mass<br/>self.body_inertia<br/>self.body_q"]
        JointList["self.joint_parent<br/>self.joint_child<br/>self.joint_type"]
        ShapeList["self.shape_body<br/>self.shape_type<br/>self.shape_transform"]
        CustomAttrList["self.custom_attributes<br/>mujoco:equality_constraint_*"]
    end
    
    subgraph "Finalization"
        Finalize["finalize(device)"]
        ModelObj["newton.Model instance"]
    end
    
    AddBody --> BodyList
    AddJoint --> JointList
    AddShape --> ShapeList
    AddEq --> CustomAttrList
    
    AddMJCF --> AddBody
    AddMJCF --> AddJoint
    AddMJCF --> AddShape
    AddMJCF --> AddEq
    AddUSD --> AddBody
    AddUSD --> AddJoint
    AddUSD --> AddShape
    AddURDF --> AddBody
    AddURDF --> AddJoint
    AddURDF --> AddShape
    
    BodyList --> Finalize
    JointList --> Finalize
    ShapeList --> Finalize
    CustomAttrList --> Finalize
    
    Finalize --> ModelObj
```

Sources: [newton/_src/sim/builder.py:88-174](), [newton/_src/sim/builder.py:549-730](), [newton/_src/sim/builder.py:3689-3710](), [newton/_src/solvers/mujoco/equality.py:45-60]()

---

### Programmatic Construction Methods

#### Bodies and Links
Bodies are rigid bodies with mass, inertia, and pose, assigned indices sequentially [newton/_src/sim/builder.py:1193-1278]().
*   `add_body()`: Create a body with explicit inertial properties [newton/_src/sim/builder.py:1193-1250]().
*   `add_link()`: Alias for `add_body()`, commonly used for articulated systems [newton/_src/sim/builder.py:1252-1278]().

#### Joints
Joints connect bodies and define kinematic constraints [newton/_src/sim/builder.py:1631-2098]().

| Method | JointType | DOFs | Description |
| :--- | :--- | :--- | :--- |
| `add_joint_revolute()` | `REVOLUTE` | 1 | Single rotation axis [newton/_src/sim/builder.py:1631-1678](). |
| `add_joint_prismatic()` | `PRISMATIC` | 1 | Single translation axis [newton/_src/sim/builder.py:1680-1725](). |
| `add_joint_ball()` | `BALL` | 3 | Spherical joint with optional damping [newton/_src/sim/builder.py:1774-1815](). |
| `add_joint_fixed()` | `FIXED` | 0 | Rigid connection [newton/_src/sim/builder.py:1727-1772](). |
| `add_joint_free()` | `FREE` | 6 | Floating body (3 trans + 3 rot) [newton/_src/sim/builder.py:1817-1863](). |

#### Shapes
Shapes define collision geometry and visual appearance [newton/_src/sim/builder.py:2252-2799]().

| Method | GeoType | Parameters |
| :--- | :--- | :--- |
| `add_shape_box()` | `BOX` | `hx`, `hy`, `hz` (half-extents) [newton/_src/sim/builder.py:2311-2358](). |
| `add_shape_sphere()` | `SPHERE` | `radius` [newton/_src/sim/builder.py:2252-2309](). |
| `add_shape_capsule()` | `CAPSULE` | `radius`, `half_height` [newton/_src/sim/builder.py:2360-2410](). |
| `add_shape_mesh()` | `MESH` | `mesh` (Mesh object) [newton/_src/sim/builder.py:2572-2634](). |

Sources: [newton/_src/sim/builder.py:1193-1278](), [newton/_src/sim/builder.py:1631-2098](), [newton/_src/sim/builder.py:2252-2799]()

---

## Finalization Process

The `finalize()` method transforms the builder's Python data structures into the immutable `Model` [newton/_src/sim/builder.py:3689-4253](). During finalization, inertia validation rules (such as compiler bounds `boundmass`, `boundinertia`, and `balanceinertia`) are applied [newton/tests/test_import_mjcf.py:64-89]().

Title: Finalization Logic Flow
```mermaid
graph TB
    Start["ModelBuilder.finalize(device)"]
    
    subgraph "Validation & Topology"
        ValidateInertia["verify_and_correct_inertia()"]
        TopSort["topological_sort(joints)"]
    end
    
    subgraph "Data Transformation"
        Alloc["Allocate wp.array on device"]
        Pack["Pack Python lists into Warp arrays"]
        Inertia["compute_inertia_shape() for all geoms"]
    end
    
    subgraph "Optimization"
        BVH["wp.Mesh.build_bvh() for meshes"]
        Coloring["color_rigid_bodies() for parallel solvers"]
    end
    
    subgraph "Output"
        ModelInit["Model instance created"]
    end
    
    Start --> ValidateInertia
    ValidateInertia --> TopSort
    TopSort --> Alloc
    Alloc --> Pack
    Pack --> Inertia
    Inertia --> BVH
    BVH --> Coloring
    Coloring --> ModelInit
```

Sources: [newton/_src/sim/builder.py:3689-4253](), [newton/tests/test_import_mjcf.py:64-89](), [newton/_src/sim/graph_coloring.py:65-66]()

---

## Model Structure

The `Model` class is a container of Warp arrays representing the static simulation environment [newton/_src/sim/model.py:25-46]().

### Model Entity Arrays

| Category | Key Arrays |
| :--- | :--- |
| **Particles** | `particle_q`, `particle_qd`, `particle_mass` [newton/_src/sim/model.py:140-145](). |
| **Bodies** | `body_q`, `body_qd`, `body_mass`, `body_inertia` [newton/_src/sim/model.py:173-182](). |
| **Joints** | `joint_type`, `joint_parent`, `joint_child`, `joint_axis` [newton/_src/sim/model.py:210-221](). |
| **Shapes** | `shape_body`, `shape_transform`, `shape_type` [newton/_src/sim/model.py:270-276](). |

### Collision Filtering
Collision filters are stored as a sorted, unique 1-D `int64` array of pair codes [newton/_src/sim/model.py:72-78](). Mutating `Model.shape_collision_filter_pairs` after finalization is deprecated; filters should be configured on the `ModelBuilder` [newton/_src/sim/model.py:36-40]().

### Runtime Objects
The `Model` provides factory methods for mutable simulation objects:
*   `state()`: Creates a `State` containing dynamic positions and velocities [newton/_src/sim/model.py:579-597]().
*   `control()`: Creates a `Control` for actuation inputs [newton/_src/sim/model.py:606-625]().
*   `contacts()`: Creates a `Contacts` object for collision output [newton/_src/sim/model.py:634-652]().

Sources: [newton/_src/sim/model.py:134-331](), [newton/_src/sim/model.py:579-652](), [newton/_src/sim/model.py:72-78]()

---

# Page: State and Control Objects

# State and Control Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+namespace-alias-warning-location-6b2d9e41.fixed.md
- changelog/4516.deprecated.1.md
- docs/solvers/mujoco.rst
- newton/_src/sim/model.py
- newton/_src/solvers/coupled/model_view.py
- newton/_src/solvers/mujoco/joint_springs.py
- newton/_src/utils/deprecation.py
- newton/tests/test_joint_springs.py

</details>



This page documents the **State** and **Control** data structures in Newton, which together represent all dynamic simulation variables and user inputs during runtime. The `State` object holds time-varying physical quantities (positions, velocities, forces), while the `Control` object encapsulates user-specified inputs such as joint target positions and feedforward forces.

---

## Overview: State and Control in the Simulation Loop

The `State` and `Control` objects are central to Newton's simulation execution model. A typical simulation loop uses two `State` objects (for double-buffering) and one `Control` object, alternating reading from one state and writing to the other.

**Diagram: State and Control Data Flow in Simulation Loop**

```mermaid
graph TB
    Model["Model"]
    
    subgraph Initialization ["Initialization"]
        CreateState["Model.state()"]
        CreateControl["Model.control()"]
        Model --> CreateState
        Model --> CreateControl
    end
    
    subgraph SimulationLoop ["Simulation Loop Iteration"]
        State0["state_0"]
        State1["state_1"]
        Control["Control"]
        
        User["User Code"]
        User -->|"Set Inputs"| Control
        User -->|"Control.joint_f.assign()"| Control
        User -->|"Control.joint_target_q.assign()"| Control
        
        Collide["collision_pipeline.collide()"]
        State0 --> Collide
        Contacts["Contacts"]
        Collide --> Contacts
        
        SolverStep["solver.step()"]
        State0 -->|"Read: body_q, body_qd, joint_q, joint_qd"| SolverStep
        Control -->|"Read: joint_f, joint_target_q/qd"| SolverStep
        Contacts --> SolverStep
        
        SolverStep -->|"Write: Updated positions/velocities"| State1
        
        Swap["Buffer Swap: state_0, state_1 = state_1, state_0"]
        State1 --> Swap
        Swap --> State0
    end
    
    CreateState --> State0
    CreateState --> State1
    CreateControl --> Control
```

**Sources:**
- [newton/_src/sim/state.py:50-110]()

---

## State Object Structure

The `State` object represents the time-varying state of a `Model` in a simulation [newton/_src/sim/state.py:50-59](). It is typically created via `Model.state()`.

### State Attributes

**Table: State Object Attributes**

| Attribute | Shape | Type | Description |
|-----------|-------|------|-------------|
| **Particle State** | | | |
| `particle_q` | `(particle_count,)` | `wp.vec3` | 3D positions [m] [newton/_src/sim/state.py:111-113]() |
| `particle_qd` | `(particle_count,)` | `wp.vec3` | 3D velocities [m/s] [newton/_src/sim/state.py:114-116]() |
| `particle_f` | `(particle_count,)` | `wp.vec3` | 3D forces [N] [newton/_src/sim/state.py:117-119]() |
| **Rigid Body State** | | | |
| `body_q` | `(body_count,)` | `wp.transform` | Transforms (7-DOF) [m, quat] [newton/_src/sim/state.py:120-122]() |
| `body_qd` | `(body_count,)` | `wp.spatial_vector` | Velocities (linear, angular) in world frame [newton/_src/sim/state.py:123-128]() |
| `body_f` | `(body_count,)` | `wp.spatial_vector` | External wrench in world frame at COM [newton/_src/sim/state.py:139-146]() |
| **Joint State** | | | |
| `joint_q` | `(joint_coord_count,)` | `wp.float32` | Generalized positions [newton/_src/sim/state.py:160-162]() |
| `joint_qd` | `(joint_dof_count,)` | `wp.float32` | Generalized velocities |

### Newton Twist Conventions

Newton follows standard conventions for spatial vectors:
- **Twist Ordering**: `body_qd` stores `(linear, angular)` velocities [newton/_src/sim/state.py:123-128]().
- **Linear velocity**: Velocity of the body's center of mass (COM) in world coordinates [newton/_src/sim/state.py:123-126]().
- **Angular velocity**: Angular velocity of the body in world coordinates [newton/_src/sim/state.py:123-127]().

### Extended and Namespaced State Attributes

Optional attributes can be requested or defined via namespaced containers [newton/_src/sim/state.py:68-82](). Custom attributes and solver-specific metrics (such as `mujoco:qfrc_actuator`) are accessible directly via namespace attributes on the `State` instance [newton/tests/test_state_assign.py:50-90]().

**Table: Extended State Attributes**

| Attribute | Metadata Frequency | Type | Description |
|-----------|--------------------|------|-------------|
| `body_qdd` | `BODY` | `wp.spatial_vector` | Rigid body spatial accelerations (deprecated in favor of `SolverObservables`) [newton/_src/sim/state.py:69-72]() |
| `body_parent_f` | `BODY` | `wp.spatial_vector` | Incoming joint wrenches referenced to COM (deprecated) [newton/_src/sim/state.py:69-72]() |
| `mujoco:qfrc_actuator` | `JOINT_DOF` | `wp.float32` | Actuator forces in generalized coordinates [newton/_src/sim/state.py:69-72]() |

**Sources:**
- [newton/_src/sim/state.py:50-163]()
- [newton/tests/test_state_assign.py:50-135]()

---

## Control Object Structure

The `Control` object holds time-varying inputs such as joint torques and PD targets.

### Joint Actuation Targets

**Table: Control Actuation Attributes**

| Attribute | Shape | Type | Description |
|-----------|-------|------|-------------|
| `joint_f` | `(joint_dof_count,)` | `wp.float32` | Feedforward generalized forces/torques |
| `joint_target_q` | `(joint_coord_count,)` | `wp.float32` | Target generalized positions (for PD control) |
| `joint_target_qd` | `(joint_dof_count,)` | `wp.float32` | Target generalized velocities |

### Custom Control Attributes

Newton's control system supports custom user attributes declared through the `ModelBuilder` interface, allowing task-specific control inputs to be batched alongside standard simulation controls.

**Sources:**
- [newton/_src/sim/state.py:50-163]()

---

## Usage Patterns

### Double-Buffering and State Copying

Newton uses a double-buffering pattern for simulation steps. The `assign()` method copies `wp.array` attributes from one state into another, validating presence across namespaced and custom attributes [newton/_src/sim/state.py:12-48]().

```python
# Synchronizing states
state_0.assign(state_1) # Copies all wp.array attributes from state_1 to state_0
```

### Articulation Kinematics

To bridge between generalized (joint) and maximal (body) coordinates, Newton provides evaluation functions:

**Diagram: Coordinate System Bridge**

```mermaid
graph LR
    subgraph "Generalized Space"
        JQ["State.joint_q"]
        JQD["State.joint_qd"]
    end
    
    subgraph "Maximal Space"
        BQ["State.body_q"]
        BQD["State.body_qd"]
    end
    
    JQ -->|"eval_fk()"| BQ
    JQD -->|"eval_fk()"| BQD
    
    BQ -->|"eval_ik()"| JQ
    BQD -->|"eval_ik()"| JQD
```

- `eval_fk`: Computes body transforms and velocities from joint state.
- `eval_ik`: Computes joint positions and velocities from body state.

### Force Application

External forces can be applied to `body_f` (world-frame wrench at COM) or `joint_f` (generalized forces).

- **Body Force**: `state.body_f` expects a `spatial_vector` (linear force, torque) referenced at the body COM [newton/_src/sim/state.py:139-146]().
- **Joint Force**: `control.joint_f` expects generalized forces corresponding to joint DOFs.

**Sources:**
- [newton/_src/sim/state.py:12-48]()
- [newton/_src/sim/state.py:139-146]()
- [newton/tests/test_state_assign.py:50-135]()

---

# Page: Physics Solver Architecture

# Physics Solver Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-4d1f7c62.added.13.md
- changelog/+vbd-compliant-attachments-5c1e8a3f.changed.md
- changelog/+vbd-hard-attachments-7d2b9e41.added.md
- docs/concepts/coupling.rst
- docs/concepts/solver_observables.rst
- docs/solvers/index.rst
- newton/_src/solvers/coupled/solver_coupled_admm.py
- newton/_src/solvers/vbd/particle_vbd_kernels.py
- newton/_src/solvers/vbd/rigid_vbd_kernels.py

</details>



## Purpose and Scope

This page explains Newton's common physics solver interface, solver observables, the double-buffering simulation pattern, and the shared integration routines defined in `SolverBase` [newton/_src/solvers/solver.py:194-202](). It serves as a parent overview for all dynamics backends. For deep technical details on individual solver algorithms, consult the per-solver child pages:

- [MuJoCo Solver Integration](#2.3.1) — Document `SolverMuJoCo` including `mujoco_warp` backend, configuration options, equality constraints, tendons, and sleeping.
- [XPBD and VBD Solvers](#2.3.2) — Document position-based (`SolverXPBD`) and vertex block descent (`SolverVBD`) dynamics solvers for cloth, soft bodies, rods, and rigid contacts.
- [Featherstone and SemiImplicit Solvers](#2.3.3) — Document recursive dynamics (`SolverFeatherstone`) and semi-implicit Euler (`SolverSemiImplicit`) solvers for rigid body simulation, plus inverse dynamics.
- [Implicit MPM Solver](#2.3.4) — Document the Material Point Method solver (`SolverImplicitMPM`) for granular materials, fluids, and soft matter with rigid body coupling.
- [Kamino Solver (Beta)](#2.3.5) — Document `SolverKamino` for constrained multi-body systems with kinematic loops and hard frictional contacts; note Beta status.
- [Coupled Solvers](#2.3.6) — Document the experimental coupled-solver framework (`SolverCoupled`, `SolverCoupledADMM`, `SolverCoupledProxy`) combining rigid bodies, cloth, MPM, and cables across solver backends.
- [Style3D Cloth Solver](#2.3.7) — Document the Style3D solver backend for garment/cloth simulation including its builder, cloth model, linear solver, and kernels.
- [Steel Solver](#2.3.8) — Overview of `SolverSteel`, the reduced-coordinate articulated rigid-body PGS solver: solve modes (matrix-free/split), articulated contact responses, execution planning, and configuration.

Sources: [newton/_src/solvers/solver.py:194-202](), [newton/solvers.py:6-15]()

---

## Solver Interface (`SolverBase`) and Observables

Newton's solver architecture separates the static scene definition ([Model and ModelBuilder System](#2.1)) from the dynamic simulation state ([State and Control Objects](#2.2)) via the abstract base class `SolverBase` [newton/_src/solvers/solver.py:194-202](). All concrete solvers implement a uniform `step()` method signature that advances the system forward by a time step `dt`, along with support for optional solver observables [newton/_src/solvers/solver.py:190-202](), [docs/concepts/solver_observables.rst:16-35]().

```mermaid
classDiagram
    class SolverBase {
        <<abstract>>
        +__init__(model: Model)
        +step(state_in: State, state_out: State, control: Control, contacts: Contacts, dt: float, observables: Observables)*
        +observables(kinds: set, contacts: Contacts) Observables
        +notify_model_changed(flags: int)
    }
    
    class SolverXPBD {
        +step(...)
    }
    
    class SolverFeatherstone {
        +step(...)
    }

    class SolverMuJoCo {
        +step(...)
    }

    class SolverSteel {
        +step(...)
    }
    
    SolverBase <|-- SolverXPBD
    SolverBase <|-- SolverFeatherstone
    SolverBase <|-- SolverMuJoCo
    SolverBase <|-- SolverSteel
```
*Figure 1: Class hierarchy linking solver abstractions to concrete code entities in `newton.solvers`.*

Quantities produced by a solver that are not strictly required to advance the primary state (such as spatial accelerations `BODY_QDD`, parent joint wrenches `BODY_PARENT_F`, or contact forces `CONTACT_F`) are managed via `SolverBase.Observables` [docs/concepts/solver_observables.rst:16-48](). Callers request specific observable kinds by passing a set of `ObservableKind` flags into the solver's `observables()` factory method [docs/concepts/solver_observables.rst:16-35]().

Sources: [newton/_src/solvers/solver.py:190-202](), [docs/concepts/solver_observables.rst:16-48]()

---

## Double-Buffering Simulation Pattern

To avoid read-after-write hazards during GPU execution and to support differentiable simulation pipelines where gradients flow across distinct state tensors, Newton enforces a strict double-buffering pattern. Solvers read exclusively from an input state (`state_in: State`) and write their outputs to a distinct output state (`state_out: State`) [newton/_src/solvers/solver.py:190-202]().

```mermaid
sequenceDiagram
    participant App as "Application Script"
    participant Solver as "SolverBase (newton.solvers)"
    participant StateIn as "state_in (State)"
    participant StateOut as "state_out (State)"
    
    Note over App: Simulation Loop Step
    App->>Solver: step(state_in, state_out, control, contacts, dt)
    Solver->>StateIn: Read body_q, body_qd, joint_q
    Note over Solver: Execute constraint projection & integration kernels
    Solver->>StateOut: Write updated body_q_new, body_qd_new
    Solver-->>App: Return None
    Note over App: Swap References<br/>state_in, state_out = state_out, state_in
```
*Figure 2: Sequence of data flow between application code, solver steps, and double-buffered state instances.*

Sources: [newton/_src/solvers/solver.py:190-202](), [newton/tests/test_solver_xpbd.py:116-122]()

---

## Shared Integration Kernels

`SolverBase` provides baseline Warp utility functions and kernels for semi-implicit Euler integration of rigid bodies (`integrate_rigid_body`, `integrate_bodies`) and free particles (`integrate_particles`) [newton/_src/solvers/solver.py:27-176](). These routines manage gravity application, velocity clamping (`v_max`), Coriolis correction, and angular damping prior to specialized constraint projection steps.

Sources: [newton/_src/solvers/solver.py:27-176]()

---

## Domain Randomization Support

Solvers implement `notify_model_changed(flags: int)` to handle updates to physical parameters (such as mass matrices, link inertias, or joint limits) during domain randomization without requiring full solver reallocation or pipeline recompilation [newton/_src/solvers/solver.py:194-202]().

Sources: [newton/_src/solvers/solver.py:194-202]()

---

## Solver Backend Overviews & Child Links

### 1. MuJoCo Solver Integration
`SolverMuJoCo` binds Newton models to the high-performance `mujoco_warp` backend, supporting generalized coordinates, equality constraints, and tendons. For complete details, see [MuJoCo Solver Integration](#2.3.1).

### 2. XPBD and VBD Solvers
`SolverXPBD` and `SolverVBD` implement position-based dynamics and vertex block descent for cloth, soft bodies, rods, and robust rigid contact handling. For complete details, see [XPBD and VBD Solvers](#2.3.2).

### 3. Featherstone and SemiImplicit Solvers
`SolverFeatherstone` executes recursive articulated rigid-body dynamics using Featherstone's algorithm, while `SolverSemiImplicit` provides standard unconstrained symplectic Euler integration. For complete details, see [Featherstone and SemiImplicit Solvers](#2.3.3).

### 4. Implicit MPM Solver
`SolverImplicitMPM` implements the Material Point Method for simulating granular materials, fluids, and soft matter coupled directly with rigid bodies. For complete details, see [Implicit MPM Solver](#2.3.4).

### 5. Kamino Solver (Beta)
`SolverKamino` provides advanced constrained multi-body simulation featuring kinematic loops and hard frictional contacts via Proximal-ADMM and DVI solvers. Note its Beta status. For complete details, see [Kamino Solver (Beta)](#2.3.5).

### 6. Coupled Solvers
The experimental coupled-solver framework (`SolverCoupled`, `SolverCoupledADMM`, `SolverCoupledProxy`) bridges disparate physical solvers (rigid bodies, cloth, MPM, and cables). For complete details, see [Coupled Solvers](#2.3.6).

### 7. Style3D Cloth Solver
`SolverStyle3D` integrates specialized garment and cloth simulation models with dedicated linear solvers and GPU kernels. For complete details, see [Style3D Cloth Solver](#2.3.7).

### 8. Steel Solver
`SolverSteel` provides a reduced-coordinate articulated rigid-body Projected Gauss-Seidel (PGS) solver supporting matrix-free and split execution modes, articulated contact responses, execution planning, and sleeping islands. For complete details, see [Steel Solver](#2.3.8).

Sources: [newton/solvers.py:6-15](), [docs/api/newton_solvers.rst:7-10]()

---

# Page: MuJoCo Solver Integration

# MuJoCo Solver Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjw-batch-geom-aabb-7c1e4a2b.fixed.md
- changelog/+mujoco-cpu-fixed-root-mocap-7d2a91c4.fixed.md
- changelog/+mujoco-exact-mass-3e8b5c17.changed.md
- changelog/+mujoco-kinematic-switchable-roots-2f7c9a41.added.md
- changelog/+mujoco-kinematic-weld-5c1e8a2f.changed.md
- changelog/+namespace-alias-warning-location-6b2d9e41.fixed.md
- changelog/4516.deprecated.1.md
- docs/solvers/mujoco.rst
- newton/_src/sim/model.py
- newton/_src/solvers/coupled/model_view.py
- newton/_src/solvers/mujoco/constants.py
- newton/_src/solvers/mujoco/contacts.py
- newton/_src/solvers/mujoco/joint_springs.py
- newton/_src/solvers/mujoco/kernels.py
- newton/_src/solvers/mujoco/solver_mujoco.py
- newton/_src/utils/deprecation.py
- newton/tests/test_equality_constraints.py
- newton/tests/test_joint_springs.py
- newton/tests/test_mujoco_authoring.py
- newton/tests/test_mujoco_force_properties.py
- newton/tests/test_mujoco_solver.py

</details>



## Purpose and Scope

`SolverMuJoCo` provides Newton's integration with the GPU-accelerated [mujoco_warp](https://github.com/google-deepmind/mujoco_warp) backend `[newton/_src/solvers/mujoco/solver_mujoco.py:44-50]()`. It maps Newton's unified model representation, states, and control inputs into MuJoCo's native structures, executing batched physics steps on the GPU while maintaining bidirectional synchronization of states, contacts, and custom attributes.

---

## Architecture and Data Flow

`SolverMuJoCo` subclasses `SolverBase` `[newton/_src/solvers/mujoco/solver_mujoco.py:44-44]()` to manage the lifecycle of a MuJoCo simulation model inside Newton. At initialization, `_convert_to_mjc` compiles the core `Model` into a GPU-resident `MjWarpModel` and allocates `MjWarpData` buffers `[newton/_src/solvers/mujoco/solver_mujoco.py:745-1000]()`. During simulation, control inputs and states are mapped via Warp kernels before invoking `mujoco_warp.step`.

### Diagram: Natural Language Space to Code Entity Space (Execution Pipeline)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ModelConversion["Model Conversion"]
        StateControlSync["State and Control Synchronization"]
        PhysicsStepping["Batched Physics Stepping"]
    end

    subgraph "CodeEntitySpace"
        SolverMuJoCoClass["newton.solvers.SolverMuJoCo"]
        ConvertMethod["SolverMuJoCo._convert_to_mjc"]
        ControlKernel["newton._src.solvers.mujoco.kernels.apply_mjc_control_kernel"]
        StepFunc["mujoco_warp.step"]
        StateKernel["newton._src.solvers.mujoco.kernels.convert_mj_coords_to_warp_kernel"]
    end

    ModelConversion --> SolverMuJoCoClass
    SolverMuJoCoClass --> ConvertMethod
    StateControlSync --> ControlKernel
    PhysicsStepping --> StepFunc
    StepFunc --> StateKernel
```
*Figure 1: Mapping high-level simulation phases to concrete `SolverMuJoCo` classes and Warp kernels.*

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:44-50](), [newton/_src/solvers/mujoco/solver_mujoco.py:745-1000](), [newton/_src/solvers/mujoco/kernels.py:76-88]()`

---

## Model Conversion and Entity Mappings

The translation layer links Newton's entity arrays to MuJoCo indices. These mappings are stored as 2D Warp arrays of shape `[nworld, entity_count]`.

| Array Name | Direction | Code Reference / Description |
|------------|-----------|------------------------------|
| `mjc_body_to_newton` | MJC → Newton | Maps MuJoCo body index to Newton body index `[newton/_src/solvers/mujoco/solver_mujoco.py:392-393]()` |
| `mjc_geom_to_newton_shape` | MJC → Newton | Maps MuJoCo geom index to Newton shape index `[newton/_src/solvers/mujoco/solver_mujoco.py:394-395]()` |
| `mjc_jnt_to_newton_jnt` | MJC → Newton | Maps MuJoCo joint index to Newton joint index `[newton/_src/solvers/mujoco/solver_mujoco.py:396-397]()` |
| `mjc_dof_to_newton_dof` | MJC → Newton | Maps MuJoCo DOF index to Newton DOF index `[newton/_src/solvers/mujoco/solver_mujoco.py:398-399]()` |
| `mjc_actuator_to_newton_axis` | MJC → Newton | Maps MuJoCo actuators to Newton control axes `[newton/_src/solvers/mujoco/solver_mujoco.py:404-405]()` |

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:384-413]()`

---

## Equality Constraints and Tendons

`SolverMuJoCo` exposes advanced structural constraints handled natively by MuJoCo's constraint engine:

- **Equality Constraints**: Supports `CONNECT`, `WELD`, `JOINT`, and `mimic` constraint types (`_EqType`) `[newton/_src/solvers/mujoco/solver_mujoco.py:105-106]`, `[newton/_src/solvers/mujoco/enums.py:27-32]()`. These are registered via `_register_equality_constraint_attributes` `[newton/_src/solvers/mujoco/equality.py:64-64]()` and evaluated during updates via `update_eq_data_and_active_kernel` `[newton/_src/solvers/mujoco/solver_mujoco.py:118-119]()`.
- **Tendons**: Fixed and spatial tendons are parsed into MuJoCo's tendon arrays, supporting transmission scaling and limit solrefs via `update_tendon_properties_kernel` `[newton/_src/solvers/mujoco/solver_mujoco.py:134-135]()`.

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:105-135](), [newton/_src/solvers/mujoco/equality.py:64-64]()`

---

## Coordinate System Transformations

Newton and MuJoCo differ in quaternion conventions (`xyzw` vs `wxyz`) and velocity coordinate frames. Conversion kernels bridge these formats before and after stepping.

### Diagram: Natural Language Space to Code Entity Space (Coordinate Mapping)

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NewtonQuat["Newton Quaternion xyzw"]
        MuJoCoQuat["MuJoCo Quaternion wxyz"]
        WorldVelocity["World-Frame Angular Velocity"]
        BodyVelocity["Body-Frame Angular Velocity"]
    end

    subgraph "CodeEntitySpace"
        WarpToMjKernel["newton._src.solvers.mujoco.kernels.convert_warp_coords_to_mj_kernel"]
        MjToWarpKernel["newton._src.solvers.mujoco.kernels.convert_mj_coords_to_warp_kernel"]
    end

    NewtonQuat --> WarpToMjKernel
    WorldVelocity --> WarpToMjKernel
    WarpToMjKernel --> MuJoCoQuat
    WarpToMjKernel --> BodyVelocity

    MuJoCoQuat --> MjToWarpKernel
    BodyVelocity --> MjToWarpKernel
    MjToWarpKernel --> NewtonQuat
    MjToWarpKernel --> WorldVelocity
```
*Figure 2: Mapping abstract coordinate spaces to low-level conversion kernels.*

Sources: `[newton/_src/solvers/mujoco/kernels.py:83-88]()`

---

## Custom Attributes and Dynamic Model Updates

MuJoCo configuration parameters are exposed through the `mujoco` custom attribute namespace on the `Model`.

### Registered Custom Attributes

| Attribute Name | Frequency | MuJoCo Parameter Role |
|----------------|-----------|------------------------|
| `condim` | SHAPE | Contact dimensionality (1, 3, 4, 6) `[newton/_src/solvers/mujoco/solver_mujoco.py:181-182]()` |
| `geom_priority` | SHAPE | Priority value used in contact parameter mixing `[newton/_src/solvers/mujoco/solver_mujoco.py:186-187]()` |
| `geom_solref` | SHAPE | Constraint solver reference `(timeconst, dampratio)` `[newton/_src/solvers/mujoco/solver_mujoco.py:196-197]()` |
| `gravcomp` | BODY | Per-body gravity compensation scale `[newton/_src/solvers/mujoco/solver_mujoco.py:221-222]()` |
| `limit_margin` | JOINT_DOF | Joint limit margin `[newton/_src/solvers/mujoco/solver_mujoco.py:236-237]()` |
| `eq_active` | EQUALITY | Boolean constraint activation state `[newton/_src/solvers/mujoco/solver_mujoco.py:291-292]()` |

### Dynamic Model Updates

Runtime modifications—such as domain randomization—are processed via `notify_model_changed()`, which triggers targeted updates through kernels like `update_solver_options_kernel` and `update_body_mass_ipos_kernel` without reallocating solver memory buffers `[newton/_src/solvers/mujoco/solver_mujoco.py:112-133]()`.

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:153-325](), [newton/_src/solvers/mujoco/solver_mujoco.py:546-618]()`

---

## Configuration Options, Sleeping, and Performance

`SolverMuJoCo` supports several configuration knobs and built-in subsystems:

- **Solver Tolerances & Iterations**: Convergence parameters (`tolerance`, `ls_tolerance`, `iterations`, `ls_iterations`) are passed during `SolverMuJoCo` instantiation and applied directly to `mjw_model.opt` `[newton/tests/test_mujoco_solver.py:127-143]()`.
- **Sleeping and Wake Propagation**: Inactive articulated trees leverage sleeping states managed by `reset_sleeping_state_kernel`, `restore_sleeping_state_kernel`, and `wake_changed_trees_kernel` to optimize computational load across idle simulation steps `[newton/_src/solvers/mujoco/solver_mujoco.py:101-136]()`.
- **Contact Handling**: Users can choose between native collision detection (`use_mujoco_contacts=True`) or passing external contacts generated by Newton's collision pipeline (`use_mujoco_contacts=False`) `[newton/_src/solvers/mujoco/solver_mujoco.py:375-376](), [newton/_src/solvers/mujoco/kernels.py:84-84]()`.

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:101-136](), [newton/_src/solvers/mujoco/solver_mujoco.py:375-376](), [newton/tests/test_mujoco_solver.py:127-143]()`

---

# Page: XPBD and VBD Solvers

# XPBD and VBD Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+vbd-compliant-attachments-5c1e8a3f.changed.md
- changelog/+vbd-hard-attachments-7d2b9e41.added.md
- changelog/5022.added.md
- docs/concepts/coupling.rst
- docs/solvers/index.rst
- docs/solvers/vbd.rst
- newton/_src/solvers/coupled/solver_coupled_admm.py
- newton/_src/solvers/vbd/particle_vbd_kernels.py
- newton/_src/solvers/vbd/rigid_vbd_kernels.py
- newton/_src/solvers/vbd/solver_vbd.py
- newton/_src/solvers/xpbd/solver_xpbd.py
- newton/tests/test_solver_vbd.py

</details>



## Purpose and Scope

This page documents Newton's position-based and optimization-based implicit dynamics solvers: **Extended Position-Based Dynamics (`SolverXPBD`)** and **Vertex Block Descent (`SolverVBD`)** [newton/_src/solvers/xpbd/solver_xpbd.py:52-58](), [newton/_src/solvers/vbd/solver_vbd.py:168-180](). These solvers handle cloth, volumetric soft bodies, rigid bodies, rods, cables, and complex contact interactions on the GPU using Warp.

---

## Overview

Newton provides optimization and position-based integrators designed for deformable and rigid multiphysics simulation:

*   **XPBD (`SolverXPBD`)**: An Extended Position-Based Dynamics solver utilizing compliance-based constraint projections [newton/_src/solvers/xpbd/solver_xpbd.py:52-58](). It provides fast convergence for interactive cloth and basic rigid/soft body setups.
*   **VBD (`SolverVBD`)**: A unified implicit solver based on Vertex Block Descent (VBD) for particle domains (cloth/soft bodies) and Augmented Vertex Block Descent (AVBD) / Compliant Augmented Lagrangian (ALM) for rigid bodies and joints [newton/_src/solvers/vbd/solver_vbd.py:168-180](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:10-15](). It supports advanced nonlinear elasticity, plastic bending/twist (Dahl hysteresis model), and contact matching [newton/_src/solvers/vbd/solver_vbd.py:168-180](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:58-60]().

### Solver Comparison

| Feature | XPBD (`SolverXPBD`) | VBD (`SolverVBD`) |
| :--- | :--- | :--- |
| **Algorithm Type** | Compliance-based position projection [newton/_src/solvers/xpbd/solver_xpbd.py:52-58]() | Implicit Vertex Block Descent optimization [newton/_src/solvers/vbd/solver_vbd.py:168-180]() |
| **Primary Use Case** | Interactive cloth, fast rigid bodies | High-fidelity cloth, volumetric tets, cables with hysteresis |
| **Joint Support** | Standard joints (PRISMATIC, REVOLUTE, BALL, FIXED, FREE, DISTANCE, D6) [newton/_src/solvers/xpbd/solver_xpbd.py:99-100]() | Standard joints + `ROD` joints [newton/_src/solvers/vbd/solver_vbd.py:155]() |
| **Deformable Model** | Distance springs, tetrahedra [newton/_src/solvers/xpbd/solver_xpbd.py:32-37]() | St. Venant-Kirchhoff, Neo-Hookean, dihedral bending [newton/_src/solvers/vbd/particle_vbd_kernels.py:184-225]() |
| **Special Features** | Velocity-level restitution manifolds [newton/_src/solvers/xpbd/restitution_kernels.py:42-47]() | Dahl friction hysteresis for rods/cables, Compliant ALM [newton/_src/solvers/vbd/rigid_vbd_kernels.py:10-15]() |

Sources: [newton/_src/solvers/xpbd/solver_xpbd.py:52-106](), [newton/_src/solvers/vbd/solver_vbd.py:168-180](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:10-15]()

---

## XPBD Solver Architecture

`SolverXPBD` implements position-based dynamics with compliance. It predicts particle and rigid body positions using semi-implicit integration, iteratively projects constraints, and updates velocities incrementally [newton/_src/solvers/xpbd/solver_xpbd.py:52-58](), [newton/_src/solvers/xpbd/kernels.py:21-39]().

### Diagram: SolverXPBD Code Entity Mapping

```mermaid
graph TB
    subgraph "Natural Language Space"
        A["Predict Positions"] --> B["Constraint Iteration Loop"]
        B --> C["Solve Springs & Tets"]
        B --> D["Solve Joints & Mimics"]
        B --> E["Solve Particle/Shape Contacts"]
        C --> F["Apply Position Deltas"]
        D --> F
        E --> F
        F --> G["Update Velocities"]
    end

    subgraph "Code Entity Space"
        AS["SolverXPBD.step()"] --> BS["kernels.copy_kinematic_body_state_kernel"]
        BS --> CS["solve_springs / solve_tetrahedra"]
        BS --> DS["solve_body_joints / solve_joint_mimics"]
        BS --> ES["solve_particle_shape_contacts"]
        CS --> FS["apply_particle_deltas / apply_body_deltas"]
        DS --> FS
        ES --> FS
        FS --> GS["update_body_velocities"]
    end
```

Sources: [newton/_src/solvers/xpbd/solver_xpbd.py:57-126](), [newton/_src/solvers/xpbd/kernels.py:21-39]()

### XPBD Contact and Friction
`SolverXPBD` evaluates particle-particle and particle-shape contact constraints using relative velocities to properly handle frictional damping [newton/_src/solvers/xpbd/kernels.py:205-215](). Restitution is optionally handled via dedicated manifold kernels in `restitution_kernels.py` [newton/_src/solvers/xpbd/restitution_kernels.py:42-47]().

Sources: [newton/_src/solvers/xpbd/kernels.py:205-215](), [newton/_src/solvers/xpbd/restitution_kernels.py:42-47]()

---

## VBD Solver Architecture

`SolverVBD` is a unified implicit optimization solver supporting particle systems (cloth, soft bodies) via VBD and rigid body assemblies via Augmented Vertex Block Descent (AVBD) or Compliant ALM [newton/_src/solvers/vbd/solver_vbd.py:168-180](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:10-15]().

### Diagram: SolverVBD Code Entity Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        VBD_Step["Advance VBD Simulation Step"] --> ParticleStep["Solve Particle Deformables VBD"]
        VBD_Step --> RigidStep["Solve Rigid Bodies & Contacts AVBD"]
        ParticleStep --> ElasticSolve["Evaluate Elasticity & Hessians"]
        RigidStep --> RigidSolve["Accumulate Contacts & Step Duals"]
    end

    subgraph "Code Entity Space"
        VS["SolverVBD.step()"] --> PF["particle_vbd_kernels.forward_step"]
        VS --> RF["rigid_vbd_kernels.forward_step_rigid_bodies"]
        PF --> PE["particle_vbd_kernels.solve_elasticity"]
        RF --> RS["rigid_vbd_kernels.solve_rigid_body"]
        RS --> DU["rigid_vbd_kernels.update_duals_joint"]
    end
```

Sources: [newton/_src/solvers/vbd/solver_vbd.py:168-180](), [newton/_src/solvers/vbd/particle_vbd_kernels.py:58-63](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:86-106]()

### Compliant ALM and Hard Attachments
Rigid joints and particle-body attachments in `SolverVBD` can run through a compliant augmented-Lagrangian formulation (`use_compliant_alm=True`), pairing finite material stiffness with multiplier updates to prevent ill-conditioned penalties [newton/_src/solvers/vbd/rigid_vbd_kernels.py:10-15](), [changelog/+vbd-compliant-attachments-5c1e8a3f.changed.md:1](). Hard particle-body attachments with `stiffness=math.inf` are fully supported via `ModelBuilder.add_attachment_particle_body()` [changelog/+vbd-hard-attachments-7d2b9e41.added.md:1]().

Sources: [newton/_src/solvers/vbd/rigid_vbd_kernels.py:10-15](), [changelog/+vbd-hard-attachments-7d2b9e41.added.md:1](), [changelog/+vbd-compliant-attachments-5c1e8a3f.changed.md:1]()

### Cable Simulation and Dahl Model
`SolverVBD` includes native support for `ROD` joints and discrete elastic rod formulations [newton/_src/solvers/vbd/solver_vbd.py:155]() combined with the **Dahl friction hysteresis model** for plastic bending and twisting [newton/_src/solvers/vbd/rigid_vbd_kernels.py:85-106](). Key kernels include:
*   `compute_rod_dahl_parameters`: Initializes strain thresholds [newton/_src/solvers/vbd/rigid_vbd_kernels.py:85]().
*   `update_rod_dahl_state`: Evolves internal frictional states [newton/_src/solvers/vbd/rigid_vbd_kernels.py:105]().

Sources: [newton/_src/solvers/vbd/solver_vbd.py:155](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:85-106]()

---

## Rigid Body and Particle Coupling

Both solvers provide two-way coupling between particles and rigid bodies through distinct mechanisms.

| Feature | XPBD Coupling (`SolverXPBD`) | VBD Coupling (`SolverVBD`) |
| :--- | :--- | :--- |
| **Coupling Mechanism** | Simultaneous position correction projection on particles and bodies [newton/_src/solvers/xpbd/kernels.py:34-37]() | Penalty-based accumulation with dual multiplier updates [newton/_src/solvers/vbd/solver_vbd.py:62-65]() |
| **Contact Kernels** | `solve_particle_shape_contacts` [newton/_src/solvers/xpbd/kernels.py:34]() | `accumulate_body_particle_contacts_per_body` [newton/_src/solvers/vbd/rigid_vbd_kernels.py:76]() |
| **Dual State Update** | None (pure position projection) | `update_duals_body_particle_contacts` [newton/_src/solvers/vbd/rigid_vbd_kernels.py:102]() |

Sources: [newton/_src/solvers/xpbd/kernels.py:34-37](), [newton/_src/solvers/vbd/solver_vbd.py:62-65](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:76-102]()

---

## Solver Configuration Parameters

### `SolverXPBD` Parameters
*   `iterations`: Number of position-projection iterations per time step (default `2`) [newton/_src/solvers/xpbd/solver_xpbd.py:139]().
*   `soft_body_relaxation`: Relaxation scale for volumetric/tetrahedral constraints [newton/_src/solvers/xpbd/solver_xpbd.py:140]().
*   `joint_linear_relaxation` / `joint_angular_relaxation`: Relaxation factors for linear and angular joints [newton/_src/solvers/xpbd/solver_xpbd.py:142-143]().
*   `enable_restitution`: Toggles velocity-level restitution manifold processing [newton/_src/solvers/xpbd/solver_xpbd.py:119]().

Sources: [newton/_src/solvers/xpbd/solver_xpbd.py:135-147]()

### `SolverVBD` Parameters
*   `rigid_compliant_alm`: Enables the compliant augmented Lagrangian formulation for rigid joints and contacts [newton/_src/solvers/vbd/solver_vbd.py:14-15]().
*   `iterations`: Fixed iteration count per step (defaults to USD `newton:maxSolverIterations` if authored) [changelog/5022.added.md:1]().

Sources: [newton/_src/solvers/vbd/solver_vbd.py:14-15](), [changelog/5022.added.md:1]()

---

# Page: Featherstone and SemiImplicit Solvers

# Featherstone and SemiImplicit Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv/benchmarks/simulation/bench_actuators.py
- changelog/+inverse-dynamics-parallel-rnea-4b7d2e91.changed.md
- newton/_src/sim/inverse_dynamics.py
- newton/_src/solvers/featherstone/kernels.py
- newton/_src/solvers/semi_implicit/solver_semi_implicit.py

</details>



This page documents the recursive dynamics solver (`SolverFeatherstone`) and the semi-implicit Euler solver (`SolverSemiImplicit`) used for rigid body, particle, and soft body simulation in Newton, alongside the inverse dynamics subsystem used for recursive Newton-Euler algorithm (RNEA) computations. While `SolverFeatherstone` provides high-fidelity articulated robot simulation using reduced (generalized) coordinates via the Composite Rigid Body Algorithm (CRBA), `SolverSemiImplicit` offers a maximal-coordinate (Cartesian) symplectic Euler integration path suitable for particles, simple bodies, and baseline comparisons.

Sources: `[newton/_src/solvers/featherstone/solver_featherstone.py:57-133]`, `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:32-70]`, `[newton/_src/sim/inverse_dynamics.py:1-156]()`

---

## High-Level Solver Overview

Newton provides these solvers to address different simulation fidelity and performance trade-offs:

| Solver / System | Coordinates | Implementation Strategy | Key Advantage |
| :--- | :--- | :--- | :--- |
| **`SolverFeatherstone`** | Reduced (Generalized) | Recursive Composite Rigid Body Algorithm (CRBA) | No joint drift; $O(n)$ complexity for trees |
| **`SolverSemiImplicit`** | Maximal (Cartesian) | Symplectic Euler Integration | Simple implementation; native particle/soft-body support |
| **Inverse Dynamics** | Reduced / Articulated | Recursive Newton-Euler Algorithm (RNEA) | Fast bias force computation (`g(q)`, `C(q, q_dot)`) |

Both solvers inherit from `SolverBase` `[newton/_src/solvers/solver.py:194-202]()` and implement the standard `step()` execution interface.

Sources: `[newton/_src/solvers/featherstone/solver_featherstone.py:61-89]`, `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:35-46]`, `[newton/_src/sim/inverse_dynamics.py:65-144]()`

---

## SolverFeatherstone: Reduced-Coordinate Dynamics

`SolverFeatherstone` implements the Composite Rigid Body Algorithm (CRBA) described by Roy Featherstone `[newton/_src/solvers/featherstone/solver_featherstone.py:61-66]()`. It represents the system state using joint positions `joint_q` and velocities `joint_qd`, eliminating redundant degrees of freedom and enforcing joint constraints exactly by construction `[newton/_src/solvers/featherstone/solver_featherstone.py:67-71]()`.

### Algorithm Pipeline

The solver follows a multi-pass recursive execution structure to compute joint accelerations $\ddot{q}$ (`joint_qdd`). The `step()` method coordinates several specialized Warp kernels:

### Featherstone Execution Pipeline
```mermaid
graph TD
    subgraph "Preprocessing"
        Inertia["compute_spatial_inertia"]
        CoM["compute_com_transforms"]
    end

    subgraph "Forward Pass"
        FK["eval_rigid_fk"]
        Vel["eval_fk_with_velocity_conversion"]
    end

    subgraph "Dynamics Pass"
        Mass["eval_rigid_mass"]
        ID["eval_rigid_id"]
        Tau["eval_rigid_tau"]
    end

    subgraph "System Solve"
        Matrix["create_inertia_matrix_kernel"]
        Cholesky["eval_dense_cholesky_batched"]
        Solve["eval_dense_solve_batched"]
    end

    subgraph "Integration"
        Int["integrate_generalized_joints"]
    end

    Inertia --> FK
    FK --> Vel
    Vel --> Mass
    Mass --> ID
    ID --> Tau
    Tau --> Matrix
    Matrix --> Cholesky
    Cholesky --> Solve
    Solve --> Int
```

Sources: `[newton/_src/solvers/featherstone/solver_featherstone.py:57-120]`, `[newton/_src/solvers/featherstone/kernels.py:22-52]()`

### Spatial Algebra and Joint Models

The solver utilizes 6D spatial vectors and matrices. Mass properties are converted to spatial inertia matrices via `compute_spatial_inertia` `[newton/_src/solvers/featherstone/kernels.py:22-41]()`. Center of mass transforms are tracked using `compute_com_transforms` `[newton/_src/solvers/featherstone/kernels.py:44-53]()`. Supported joint types include `PRISMATIC`, `REVOLUTE`, `BALL`, `FIXED`, `FREE`, and `D6`.

Sources: `[newton/_src/solvers/featherstone/solver_featherstone.py:90-106]`, `[newton/_src/solvers/featherstone/kernels.py:22-53]()`

---

## SolverSemiImplicit: Baseline Integration

`SolverSemiImplicit` provides a maximal-coordinate integration path using symplectic Euler. It evaluates forces in Cartesian space and integrates body poses and particle states directly.

### Implementation Flow

The `step()` routine executes the following evaluation stages:
1.  **Elastic Forces**: Evaluates springs, triangle bending, and tetrahedral FEM forces `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:172-184]()`.
2.  **Joint Forces**: Applies penalty-based joint attachment and limit forces via `eval_body_joint_forces` `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:192]()`.
3.  **Contact Forces**: Computes penalty-based forces for particle-particle, particle-body, and body-body contacts `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:202-217]()`.
4.  **Integration**: Updates states using `integrate_bodies` and `integrate_particles` `[newton/_src/solvers/solver.py:28-176]()`.

Sources: `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:124-217]`, `[newton/_src/solvers/solver.py:28-176]()`

---

## Inverse Dynamics Subsystem

Newton provides an inverse dynamics utility built on top of the recursive Newton-Euler algorithm (RNEA). This subsystem computes passive bias forces such as gravity compensation `g(q)` and Coriolis/centrifugal forces `C(q, q_dot) * q_dot` via functions like `eval_inverse_dynamics_passive()`.

### Scratch Buffers and Data Flow

Allocations for RNEA passes are managed by `_InverseDynamicsScratchBuffer` `[newton/_src/sim/inverse_dynamics.py:65-77]()`. It maintains per-body and per-DOF arrays (`body_I_m`, `joint_qd_internal`, `body_v_s`, `body_f_s`, etc.) alongside constant-zero inputs for decoupled compensation passes `[newton/_src/sim/inverse_dynamics.py:119-144]()`.

### Parallel RNEA Execution on CUDA

On CUDA devices and trees featuring a valid level schedule, inverse dynamics evaluates RNEA with *one thread per joint* instead of one thread per articulation `[changelog/+inverse-dynamics-parallel-rnea-4b7d2e91.changed.md:1]()`. CPU execution and non-tree articulations fall back to the per-articulation traversal path.

Sources: `[newton/_src/sim/inverse_dynamics.py:19-156]`, `[changelog/+inverse-dynamics-parallel-rnea-4b7d2e91.changed.md:1]()`

---

## Technical Comparison and Code Entity Map

| Feature | `SolverFeatherstone` | `SolverSemiImplicit` | Inverse Dynamics (`eval_inverse_dynamics_passive`) |
| :--- | :--- | :--- | :--- |
| **Joint Stability** | Exact (Reduced Coordinates) | Penalty-based (Maximal) | Exact analytical evaluation (RNEA) |
| **Floating Bases** | Requires explicit `add_joint_free` `[newton/_src/solvers/featherstone/solver_featherstone.py:76-81]()` | Automatic (Free maximal bodies) | Supported via spatial transforms `[newton/_src/sim/inverse_dynamics.py:33-64]()` |
| **Particle Support** | Delegates to SemiImplicit kernels `[newton/_src/solvers/featherstone/solver_featherstone.py:88]()` | Native `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:120-122]()` | N/A (Rigid body joints only) |
| **Matrix Operations** | Batched Cholesky and GEMM `[newton/_src/solvers/featherstone/kernels.py:41-43]()` | Element-wise force accumulation | Linear passes / RNEA kernel traversals |

Sources: `[newton/_src/solvers/featherstone/solver_featherstone.py:61-106]`, `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:35-62]`, `[newton/_src/sim/inverse_dynamics.py:65-156]()`

### Solver and Dynamics Architecture Code Map
```mermaid
classDiagram
    class SolverBase {
        +integrate_bodies()
        +integrate_particles()
    }
    class SolverFeatherstone {
        +eval_rigid_fk()
        +eval_rigid_id()
        +eval_rigid_mass()
        +integrate_generalized_joints()
    }
    class SolverSemiImplicit {
        +eval_spring_forces()
        +eval_body_joint_forces()
        +eval_body_contact_forces()
    }
    class _InverseDynamicsScratchBuffer {
        +body_I_m
        +joint_qd_internal
        +zeros_dof
        +zero_gravity
    }

    SolverBase <|-- SolverFeatherstone
    SolverBase <|-- SolverSemiImplicit
    _InverseDynamicsScratchBuffer ..> eval_inverse_dynamics_passive : "allocates scratch"
```

Sources: `[newton/_src/solvers/solver.py:194-202]`, `[newton/_src/solvers/featherstone/solver_featherstone.py:61-139]`, `[newton/_src/solvers/semi_implicit/solver_semi_implicit.py:35-75]`, `[newton/_src/sim/inverse_dynamics.py:65-144]()`

---

# Page: Implicit MPM Solver

# Implicit MPM Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/4711.added.1.md
- changelog/4711.added.md
- newton/_src/solvers/implicit_mpm/implicit_mpm_model.py
- newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py
- newton/_src/solvers/implicit_mpm/rasterized_collisions.py
- newton/tests/implicit_mpm/test_implicit_mpm_nodal_diagonalization.py
- newton/tests/test_implicit_mpm.py

</details>



## Purpose and Scope

The **Implicit MPM Solver** (`SolverImplicitMPM`) implements the Material Point Method for simulating granular materials, fluids, and deformable solids. This solver is designed for large-deformation continuum mechanics problems including sand, snow, mud, and other materials with complex yield behavior. It supports two-way coupling with rigid bodies and runs efficiently on both CPU and GPU using Warp's FEM and sparse linear algebra modules.

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:4-28](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:964-966]()

---

## Overview

The Material Point Method (MPM) is a hybrid Eulerian-Lagrangian approach where material is represented by Lagrangian particles that carry state (position, velocity, deformation), and computations are performed on an Eulerian background grid. Each time step transfers data from particles to the grid, solves momentum and constitutive equations on the grid, and transfers updated velocities back to particles.

Newton's implementation uses an **implicit formulation** with an iterative solver to handle stiff materials and large time steps.

### Key Features

- **Multiple material models**: Drucker-Prager plasticity with pressure-dependent yield surfaces, hardening, and viscous behavior [newton/_src/solvers/implicit_mpm/rheology_solver_kernels.py:39-83](), [newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py:210-231]().
- **Grid types**: Sparse (GPU hash-based), dense, or fixed grids for different performance trade-offs [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1195-1242]().
- **Transfer schemes**: APIC (Affine Particle-In-Cell) or PIC for particle-grid communication [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1267-1292]().
- **Collision handling**: Rasterized mesh colliders with friction and adhesion [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:45-95](), [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:535-589](), and per-shape/per-face collider materials (`changelog/4711.added.1.md:1-5]()).
- **Two-way coupling**: Forces from particles affect rigid bodies and vice versa via the `CouplingInterface`, including external per-particle forces via `State.particle_f` [changelog/4711.added.md:1](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:27-28]().

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1-100](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:48-89](), [changelog/4711.added.md:1](), [changelog/4711.added.1.md:1-4]()

---

## Architecture Overview

The following diagram maps the high-level system components to their corresponding code entities.

```mermaid
graph TB
    subgraph "Public API [solver_implicit_mpm.py]"
        SolverIMPM["SolverImplicitMPM"]
        Config["SolverImplicitMPM.Config"]
        
        SolverIMPM -->|"uses"| Config
    end
    
    subgraph "Core Data [implicit_mpm_model.py]"
        MPMModel["ImplicitMPMModel"]
        Scratchpad["ImplicitMPMScratchpad"]
        Collider["Collider @wp.struct"]
        
        MPMModel -->|"contains"| Collider
    end
    
    subgraph "Warp FEM Integration"
        PicQuad["fem.PicQuadrature"]
        Grid["fem.Geometry"]
        VelSpace["_velocity_basis"]
        StrainSpace["_strain_basis"]
        
        PicQuad -->|"samples at"| ParticlePos["particle_q"]
        Grid -->|"defines"| VelSpace
        Grid -->|"defines"| StrainSpace
    end
    
    subgraph "Solvers [solve_rheology.py]"
        RheoSolver["solve_rheology()"]
        MomentumData["MomentumData"]
        RheologyData["RheologyData"]
        
        RheoSolver -->|"updates"| MomentumData
        RheoSolver -->|"uses"| RheologyData
    end
    
    SolverIMPM -->|"creates"| MPMModel
    SolverIMPM -->|"allocates"| Scratchpad
    SolverIMPM -->|"calls"| RheoSolver
    
    Scratchpad -->|"rebuilds"| VelSpace
    Scratchpad -->|"rebuilds"| StrainSpace
```

**Diagram: Core Architecture and Code Mapping**

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:122-213](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:232-268](), [newton/_src/solvers/implicit_mpm/solve_rheology.py:187-214]()

---

## Key Classes and Data Structures

### SolverImplicitMPM

The main solver class implementing the `SolverBase` interface.

| Method | Purpose |
|--------|---------|
| `__init__(model, config)` | Initialize solver with model and configuration [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:967-1056](). |
| `step(state_0, state_1, ...)` | Advance simulation by one time step, applying external forces like `State.particle_f` [changelog/4711.added.md:1](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1156-1387](). |
| `register_custom_attributes(builder)` | Register MPM material attributes on `ModelBuilder` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1069-1126](). |
| `setup_collider(...)` | Configure collision parameters, rigid body coupling, and per-face/per-shape collider materials [changelog/4711.added.1.md:1-4](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1436-1501](). |
| `project_outside(...)` | Project particles outside colliders [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1388-1435](). |
| `collect_collider_impulses(...)` | Extract impulses applied to colliders [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1502-1540](). |

### SolverImplicitMPM.Config

Configuration dataclass with solver parameters.

| Field | Default | Description |
|-------|---------|-------------|
| `voxel_size` | `0.1` | Grid cell size in meters [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:910](). |
| `max_iterations` | `250` | Maximum stress solver iterations [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:915](). |
| `tolerance` | `1.0e-5` | Convergence tolerance [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:916](). |
| `grid_type` | `"sparse"` | Grid implementation: `"sparse"`, `"dense"`, or `"fixed"` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:911](). |
| `transfer_scheme` | `"apic"` | Particle-grid transfer: `"apic"` or `"pic"` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:921](). |
| `solver` | `"jacobi"` | Iterative solver choice: `"jacobi"`, `"gs"`, `"cg"`, `"cr"`, or `"gmres"` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:914](). |

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:902-962](), [newton/_src/solvers/implicit_mpm/solve_rheology.py:17-18]()

---

## Simulation Pipeline

The following sequence diagram illustrates the internal data flow during a `step()` call.

```mermaid
sequenceDiagram
    participant S as SolverImplicitMPM
    participant G as Background Grid
    participant R as solve_rheology
    participant C as rasterize_collider
    
    S->>G: rebuild_grid()
    Note over S, G: Transfer P2G
    S->>G: integrate_mass()
    S->>G: integrate_velocity()
    
    Note over S, C: Rasterize Colliders
    S->>C: rasterize_collider()
    C-->>S: collider_sdf, collider_velocity
    
    Note over S, R: Grid Solve
    S->>R: build matrices
    loop Iterations
        S->>R: solve_rheology() / solve_local_stress()
    end
    S->>R: solve_nodal_friction()
    
    Note over S, G: Transfer G2P
    S->>G: advect_particles()
    S->>G: update_particle_strains()
```

**Diagram: MPM Solver Step Sequence**

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1156-1387](), [newton/_src/solvers/implicit_mpm/solve_rheology.py:445-655]()

### Detailed Step Breakdown

#### 1. Grid Construction and P2G Transfer
The solver builds a grid (Sparse, Dense, or Fixed) based on particle positions [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1195-1242](). Particle mass, velocity, external forces (`State.particle_f`), and constitutive parameters are integrated onto grid nodes using integrands like `integrate_mass()`, `integrate_velocity()`, and `integrate_elastic_parameters()` [changelog/4711.added.md:1](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1243-1324](), [newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py:120-150]().

#### 2. Momentum and Stress Solve
The core implicit solve computes grid velocities and stresses. This is handled by `solve_rheology()`, which implements iterative solvers (Gauss-Seidel, Jacobi, or Krylov methods like CG/GMRES) to project stresses onto the yield surface defined by `YieldParamVec` [newton/_src/solvers/implicit_mpm/solve_rheology.py:445-655](), [newton/_src/solvers/implicit_mpm/rheology_solver_kernels.py:39-53]().

#### 3. Collision Response
Colliders are rasterized to the grid nodes using `rasterize_collider()` [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:535-589]() with support for per-shape attributes (`mpm:collider_adhesion`, `mpm:collider_projection_threshold`) and per-face materials [changelog/4711.added.1.md:1-4](). Nodal friction is solved via `solve_nodal_friction()`, which adjusts grid velocities to satisfy non-penetration and Coulomb friction constraints [newton/_src/solvers/implicit_mpm/solve_rheology.py:702-746]().

#### 4. G2P Transfer and Advection
Updated grid velocities are interpolated back to particles. Positions are updated via `advect_particles()` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1364-1378](). Particle deformation gradients (strains) are updated in `update_particle_strains()` using the computed grid velocity gradient [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:316-399]().

---

## Material Models and Custom Attributes

MPM parameters are stored in the `mpm` namespace of the model. These are registered using `SolverImplicitMPM.register_custom_attributes()` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1069-1126]().

| Attribute | Code Symbol | Description |
|-----------|-------------|-------------|
| Friction | `mpm:friction` | Internal friction angle for Drucker-Prager yield [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:315](). |
| Young's Modulus | `mpm:young_modulus` | Elastic stiffness [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:307](). |
| Hardening | `mpm:hardening` | Volumetric hardening/softening factor [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:321](). |
| Yield Pressure | `mpm:yield_pressure` | Compressive yield limit [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:317](). |
| Viscosity | `mpm:viscosity` | Dynamic viscosity for fluid behavior [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:323](). |
| Collider Adhesion | `mpm:collider_adhesion` | Adhesion coefficient for shape colliders [changelog/4711.added.1.md:1-4](). |
| Projection Threshold | `mpm:collider_projection_threshold` | Projection threshold fraction for shape colliders [changelog/4711.added.1.md:1-4](). |

Sources: [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:307-326](), [newton/_src/solvers/implicit_mpm/rheology_solver_kernels.py:39-53](), [changelog/4711.added.1.md:1-4]()

---

## Sparse Grid Rebuilds

When using `grid_type="sparse"`, the solver can dynamically rebuild the NanoVDB grid topology to follow the particles. This is controlled by hierarchy capacity settings in the `Config` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:923-936]().

- **`max_active_cell_count`**: Maximum number of voxels in the sparse grid [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:923]().
- **Capacity Errors**: If the particle distribution exceeds the reserved sparse capacity, a `RuntimeError` is raised via `_sparse_grid_rebuild_error()` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:112-142]().

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:112-171](), [newton/tests/test_implicit_mpm_rebuildable_sparse.py:116-171]()

---

## Visualization and Grain Rendering

For high-quality visualization, the solver supports "Grain Rendering". This involves sampling multiple points (grains) per simulation particle to represent the material volume more accurately.

- **`sample_render_grains()`**: Initializes a 2D array of grain positions per particle [newton/_src/solvers/implicit_mpm/render_grains.py:119-151]().
- **`update_render_grains()`**: Advects grains using grid velocities and projects them to stay within the deformed particle shape using an ellipsoidal approximation [newton/_src/solvers/implicit_mpm/render_grains.py:154-210]().

Sources: [newton/_src/solvers/implicit_mpm/render_grains.py:1-211](), [newton/examples/mpm/example_mpm_grain_rendering.py:43-65]()

---

# Page: Kamino Solver (Beta)

# Kamino Solver (Beta)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+kamino-compliance-59fe216a.added.md
- docs/solvers/kamino.rst
- newton/_src/solvers/kamino/_src/core/geometry.py
- newton/_src/solvers/kamino/_src/core/joints.py
- newton/_src/solvers/kamino/_src/core/math.py
- newton/_src/solvers/kamino/_src/core/model.py
- newton/_src/solvers/kamino/_src/core/shapes.py
- newton/_src/solvers/kamino/_src/dynamics/delassus.py
- newton/_src/solvers/kamino/_src/dynamics/dual.py
- newton/_src/solvers/kamino/_src/integrators/euler.py
- newton/_src/solvers/kamino/_src/integrators/moreau.py
- newton/_src/solvers/kamino/_src/linalg/linear.py
- newton/_src/solvers/kamino/_src/solvers/common.py
- newton/_src/solvers/kamino/_src/solvers/lox/problem.py
- newton/_src/solvers/kamino/_src/solvers/lox/solver.py
- newton/tests/kamino/test_kamino_gimbal.py

</details>



The Kamino solver is a specialized physics backend for simulating complex multi-body systems, particularly those featuring kinematic loops, under-/overactuation, joint limits, and hard frictional contacts [newton/_src/solvers/kamino/solver_kamino.py:113-116](). Developed in collaboration with **Disney Research**, it supports advanced forward-dynamics solution backends including **Proximal-ADMM (PADMM)**, **Projected DVI**, and the **LOX** splitting solver [newton/_src/solvers/kamino/solver_kamino.py:117-122](), [newton/_src/solvers/kamino/_src/solvers/lox/solver.py:110-119]().

The solver is currently in **Beta** status and is exposed via `SolverKamino` [newton/_src/solvers/kamino/solver_kamino.py:110-131]().

Sources: [newton/_src/solvers/kamino/solver_kamino.py:110-131](), [newton/_src/solvers/kamino/_src/solvers/lox/solver.py:110-119]()

---

## Overview and Implementation

Kamino formulates forward dynamics as a Nonlinear Complementarity Problem (NCP) over bilateral kinematic joint constraints, bounded-multiplier constraints, and unilateral joint-limit and contact constraints [newton/_src/solvers/kamino/solver_kamino.py:117-122](). Unlike recursive algorithms that break down under kinematic loops, Kamino treats constraints globally using dense or sparse linear algebra backends, making it well-suited for parallel linkages, four-bar mechanisms, and complex robotic assemblies.

### Key Components

| Component | Class / Entity | Responsibility |
| :--- | :--- | :--- |
| **Main Solver** | `SolverKamino` | Public interface and configuration entry point for the physics backend [newton/_src/solvers/kamino/solver_kamino.py:110-113](). |
| **Model Container** | `ModelKamino` | Encapsulates time-invariant metadata, entity counts, and topology per world [newton/_src/solvers/kamino/_src/core/model.py:58-84](). |
| **Data Container** | `DataKamino` | Holds dynamic state, forces, and constraint variables across worlds [newton/_src/solvers/kamino/_src/core/data.py](). |
| **Dual Problem** | `DualProblem` | Formulates forward dynamics in constraint reactions and post-event velocities [newton/_src/solvers/kamino/_src/dynamics/dual.py:28](). |
| **Integrators** | `IntegratorEuler` / `IntegratorMoreauJean` | Time-stepping managers handling semi-implicit Euler and Moreau-Jean midpoint integration [newton/_src/solvers/kamino/_src/integrators/euler.py:198](), [newton/_src/solvers/kamino/_src/integrators/moreau.py:204](). |

### System Architecture Diagram

The following diagram illustrates the relationship between user configuration, the main solver entry point, time integrators, and core internal dual-solving structures.

**Kamino Solver Architecture**
```mermaid
graph TD
    SK["SolverKamino"] -->|Configures| IMPL["SolverKaminoImpl"]
    SKC["SolverKamino.Config"] -->|Builds| SK
    IMPL -->|Executes| INT["IntegratorEuler / IntegratorMoreauJean"]
    IMPL -->|Manages| PADMM["PADMMSolver"]
    IMPL -->|Manages| DVI["DVISolver"]
    IMPL -->|Manages| LOX["LOXSolver"]
    PADMM -->|Solves Dual| DP["DualProblem"]
    DVI -->|Solves Dual| DP
    LOX -->|Solves Splitting| LP["LOXProblem"]
    DP -->|Accesses Model| MK["ModelKamino"]
    DP -->|Updates Data| DK["DataKamino"]
```
Sources: [newton/_src/solvers/kamino/solver_kamino.py:110-121](), [newton/_src/solvers/kamino/_src/dynamics/dual.py:28](), [newton/_src/solvers/kamino/_src/core/model.py:58-84](), [newton/_src/solvers/kamino/_src/integrators/euler.py:198](), [newton/_src/solvers/kamino/_src/integrators/moreau.py:204]().

---

## Solver Backends and Time Integration

Kamino provides multiple algorithmic solver backends and integration schemes to balance performance and physical accuracy for non-smooth dynamics:

1. **Proximal-ADMM (`PADMMSolver`)**: Utilizes Proximal-ADMM with Nesterov acceleration to solve the convexified dual problem [newton/_src/solvers/kamino/_src/solvers/padmm/solver.py:76-83](). It handles large numbers of frictional contacts and joint limits robustly and supports CUDA graph capture.
2. **Projected DVI (`DVISolver`)**: An opt-in backend using direct bilateral block factorizations combined with graph-colored projected Gauss-Seidel (PGS) or accelerated projected gradient descent (APGD).
3. **LOX Solver (`LOXSolver`)**: A persistent contact-splitting solver designed for rigid-body models with complex frictional constraints [newton/_src/solvers/kamino/_src/solvers/lox/solver.py:110-119]().
4. **Integration Schemes**: Supports both Semi-Implicit Euler (`IntegratorEuler`) [newton/_src/solvers/kamino/_src/integrators/euler.py:198]() and Moreau-Jean midpoint integration (`IntegratorMoreauJean`) [newton/_src/solvers/kamino/_src/integrators/moreau.py:204]() with log-map body pose updates.

Sources: [newton/_src/solvers/kamino/solver_kamino.py:117-122](), [newton/_src/solvers/kamino/_src/solvers/padmm/solver.py:76-83](), [newton/_src/solvers/kamino/_src/solvers/dvi/solver.py:72-85](), [newton/_src/solvers/kamino/_src/solvers/lox/solver.py:110-119](), [newton/_src/solvers/kamino/_src/integrators/euler.py:198](), [newton/_src/solvers/kamino/_src/integrators/moreau.py:204]().

---

## Constraint Compliance and Stabilization

Kamino incorporates advanced constraint stabilization and compliance parameters managed via `DualProblemConfigStruct` [newton/_src/solvers/kamino/_src/dynamics/dual.py:97-123](). It supports shared constraint recovery times and per-group recovery-speed caps for linear and angular rows, alongside opt-in implicit contact-normal and joint-limit compliance derived from model stiffness and damping [changelog/+kamino-compliance-59fe216a.added.md:1](). Baumgarte stabilization parameters (`alpha`, `beta`, `gamma`) and penetration margins (`delta`) ensure stable handling of bilateral joints, limits, and contacts [newton/_src/solvers/kamino/_src/dynamics/dual.py:102-111]().

Sources: [newton/_src/solvers/kamino/_src/dynamics/dual.py:97-123](), [changelog/+kamino-compliance-59fe216a.added.md:1]()

---

## Child Pages

For granular details regarding Kamino's internals, geometry pipelines, and mathematical formulations, refer to the following child pages:

- [Kamino Internals: Kinematics, Dynamics, and Linear Algebra](#2.3.5.1) — Details Kamino's internal modules including forward kinematics solvers, joint parameterizations, dense and sparse constraint Jacobians, the Delassus operator, and batched LLT/RCM sparse factorization kernels.
- [Kamino Geometry and Contact Pipeline](#2.3.5.2) — Covers Kamino's unified geometry representation, primitive narrowphase routines, contact detection algorithms, material management, and verification test suites.

Sources: [newton/_src/solvers/kamino/solver_kamino.py:110-132]()

---

# Page: Kamino Internals: Kinematics, Dynamics, and Linear Algebra

# Kamino Internals: Kinematics, Dynamics, and Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newton/_src/solvers/kamino/_src/core/conversions.py
- newton/_src/solvers/kamino/_src/solvers/metrics.py
- newton/_src/solvers/kamino/_src/utils/sparse.py
- newton/tests/kamino/test_kamino_core_shapes.py
- newton/tests/kamino/test_kamino_solver_kamino_lox.py
- newton/tests/kamino/test_kamino_solver_kamino_notify.py
- newton/tests/kamino/utils/print.py

</details>



This page documents Kamino's internal computational modules responsible for forward kinematics resolution, joint coordinate handling, constraint Jacobian construction, apparent inertia (Delassus operator) assembly, block-sparse linear algebra structures, and batched GPU factorization kernels (`LLTBlockedRCMSolver`, RCM reordering, and tiled Cholesky factorizations).

---

## 1. Forward Kinematics Solver

The forward kinematics subsystem resolves joint coordinates and body poses given target joint configurations or actuation inputs. It is managed by the `ForwardKinematicsSolver` class [newton/_src/solvers/kamino/_src/solvers/fk/solver.py:97-156]() and utilizes specialized Warp kernels for evaluation, Newton-Raphson iteration checks, and linear solves [newton/_src/solvers/kamino/_src/solvers/fk/kernels.py:96-120]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Forward Kinematics Pipeline"
        A["Solver Initialization"] --> B["Compute Joint Poses"]
        B --> C["Evaluate Constraint Residuals"]
        C --> D["Solve Linear System (CG / Semi-Sparse Cholesky)"]
        D --> E["Line Search & State Update"]
    end

    subgraph "CodeEntitySpace: FK Modules"
        A1["ForwardKinematicsSolver.__init__"]:::code
        B1["_compute_fk_joint_frames"]:::code
        C1["make_eval_joint_constraints_kernel"]:::code
        D1["CGSolver / SemiSparseBlockCholeskySolverBatched"]:::code
        E1["_apply_line_search_step"]:::code
    end

    A === A1
    B === B1
    C === C1
    D === D1
    E === E1

    classDef code font-family:monospace;
```

Sources: [newton/_src/solvers/kamino/_src/solvers/fk/solver.py:97-156](), [newton/_src/solvers/kamino/_src/solvers/fk/kernels.py:96-120]()

---

## 2. Kinematics Pipeline: Joints and Jacobians

Kamino models multi-body assemblies via generalized joint coordinates and spatial constraints. Joint coordinate correction handles rotational wrapping ($2\pi$ adjustments) and quaternion normalization to maintain numerical stability during integration [newton/_src/solvers/kamino/_src/kinematics/joints.py:59-158]().

The joint Jacobian implementation constructs 6x6 spatial constraint blocks mapping body velocities to constraint space (`build_full_joint_jacobian`) [newton/_src/solvers/kamino/_src/kinematics/jacobians.py:65-134()] for dense Jacobians (`DenseSystemJacobians`) or sparse representations (`SparseSystemJacobians`) [newton/_src/solvers/kamino/_src/solvers/metrics.py:90-91]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Kinematics & Jacobians"
        JC["Joint Coordinate Correction"] --> JM["Joint Type Mapping"]
        JM --> JB["Jacobian Matrix Assembly"]
    end

    subgraph "CodeEntitySpace: Kinematics Implementations"
        JC1["correct_rotational_coord"]:::code
        JM1["get_joint_coord_correction_function"]:::code
        JB1["build_full_joint_jacobian"]:::code
        JB2["DenseSystemJacobians"]:::code
        JB3["SparseSystemJacobians"]:::code
    end

    JC === JC1
    JM === JM1
    JB === JB1
    JB --> JB2
    JB --> JB3

    classDef code font-family:monospace;
```

Sources: [newton/_src/solvers/kamino/_src/kinematics/joints.py:59-158](), [newton/_src/solvers/kamino/_src/kinematics/jacobians.py:65-134](), [newton/_src/solvers/kamino/_src/solvers/metrics.py:90-91]()

---

## 3. Dynamics Pipeline: The Delassus Operator

The `DelassusOperator` class encapsulates the symmetric positive-definite (SPD) matrix representing apparent inertia within the active constraint space [newton/_src/solvers/kamino/_src/dynamics/delassus.py:5-61](). Elementwise dense build operations are parallelized across warp threads using upper-triangular indexing (`_build_delassus_elementwise_dense`) [newton/_src/solvers/kamino/_src/dynamics/delassus.py:155-166()] for dense Jacobians.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Delassus Pipeline"
        D1["Build Jacobians"] --> D2["Assemble Delassus Matrix"]
        D2 --> D3["Regularize Diagonal"]
        D3 --> D4["Cholesky Factorization & Linear Solve"]
    end

    subgraph "CodeEntitySpace: Delassus Classes & Kernels"
        C1["DenseSystemJacobians.build"]:::code
        C2["_build_delassus_elementwise_dense"]:::code
        C3["DelassusOperator.regularize"]:::code
        C4["DelassusOperator.solve"]:::code
    end

    D1 === C1
    D2 === C2
    D3 === C3
    D4 === C4

    classDef code font-family:monospace;
```

Sources: [newton/_src/solvers/kamino/_src/dynamics/delassus.py:5-61](), [newton/_src/solvers/kamino/_src/dynamics/delassus.py:155-166]()

---

## 4. Linear Algebra Infrastructure: Sparse Matrices and Blocked Operations

Kamino implements a block-sparse matrix framework (`BlockSparseMatrices`) coupled with block data descriptors (`BlockDType`) [newton/tests/kamino/test_kamino_linalg_sparse.py:56-124()]. These structures define arbitrary block sizes (scalars, vectors, matrices) to optimize memory layouts and sparse matrix-vector products (`block_sparse_matvec`, `block_sparse_gemv`) on the GPU. The `sparseplot` utility [newton/_src/solvers/kamino/_src/utils/sparse.py:19-114]() can visualize the sparsity pattern of these matrices.

Sources: [newton/tests/kamino/test_kamino_linalg_sparse.py:56-124](), [newton/_src/solvers/kamino/_src/utils/sparse.py:19-114]()

---

## 5. Batched Factorization and Reordering Kernels

To solve linear systems efficiently across multiple simulation blocks or decoupled contact islands, Kamino implements batched Reverse Cuthill-McKee (RCM) reordering (`rcm_batch`) [newton/_src/solvers/kamino/_src/linalg/factorize/rcm_batch.py:4-53()] and RCM-reordered semi-sparse Blocked LLT solvers (`LLTBlockedRCMSolver`) [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked_rcm_solver.py:120-148()]. Tiled Cholesky factorization (`llt_blocked_factorize`) leverages Warp's tile primitives for shared-memory matrix factorization and in-place updates [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked.py:81-150()].

Sources: [newton/_src/solvers/kamino/_src/linalg/factorize/rcm_batch.py:4-53](), [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked_rcm_solver.py:120-148](), [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked.py:81-150]()

---

## 6. Metrics and Logging

Kamino provides a `SolutionMetrics` class [newton/_src/solvers/kamino/_src/solvers/metrics.py:108-109]() to compute performance metrics assessing the physical plausibility and accuracy of simulation solutions. These metrics include residuals for Equations-of-Motion (`r_eom`), kinematic constraints (`r_kinematics`), joint limits (`r_cts_limits`), contacts (`r_cts_contacts`), and Nonlinear Complementarity Problem (NCP) residuals (`r_ncp_primal`, `r_ncp_dual`, `r_ncp_compl`, `r_vi_natmap`) [newton/_src/solvers/kamino/_src/solvers/metrics.py:144-186]().

Debugging utilities like `debug_print_model_size` and `debug_print_model_info` [newton/tests/kamino/utils/print.py:22-109]() are available to log detailed information about the Kamino model's internal sizes and counts.

Sources: [newton/_src/solvers/kamino/_src/solvers/metrics.py:108-109](), [newton/_src/solvers/kamino/_src/solvers/metrics.py:144-186](), [newton/tests/kamino/utils/print.py:22-109]()

---

## 7. Model Conversion and Structural Updates

The `conversions.py` module [newton/_src/solvers/kamino/_src/core/conversions.py:52-63]() handles the translation of Newton's `Model` into Kamino's internal `ModelKamino` representation. This includes converting rigid bodies, geometries, joints, and materials. Key aspects include:
*   **Immovability**: `compute_body_immovability_kernel` [newton/_src/solvers/kamino/_src/core/conversions.py:92-120]() determines if a body is immovable based on its mass, inertia, and flags. This decision is baked at build time and cannot change at runtime, enforced by `StructuralUpdateViolation.IMMOVABILITY_FLIP` [newton/_src/solvers/kamino/_src/core/conversions.py:82]().
*   **Inertia Masking**: `mask_body_inertia_kernel` [newton/_src/solvers/kamino/_src/core/conversions.py:122-141]() zeros out inverse mass and inertia for immovable bodies.
*   **Structural Update Validation**: `StructuralUpdateViolation` [newton/_src/solvers/kamino/_src/core/conversions.py:73-85]() enumerates conditions that would invalidate a structural update to the model, such as changes in dynamic constraints, joint limits, or actuation partitioning. These checks are crucial for maintaining the integrity of the Kamino solver's internal data structures [newton/tests/kamino/test_kamino_solver_kamino_notify.py:177-180]().
*   **Max Contacts**: `world_max_contacts_kernel` [newton/_src/solvers/kamino/_src/core/conversions.py:173-204]() calculates the maximum number of contacts per world based on shape pair types, using `max_contacts_for_shape_pair` [newton/_src/solvers/kamino/_src/core/conversions.py:199](). This ensures proper allocation for contact constraints. The `_max_contacts_for_shape_pair_impl` function [newton/tests/kamino/test_kamino_core_shapes.py:31]() verifies canonical ordering of shape types.

Sources: [newton/_src/solvers/kamino/_src/core/conversions.py:52-63](), [newton/_src/solvers/kamino/_src/core/conversions.py:92-120](), [newton/_src/solvers/kamino/_src/core/conversions.py:82](), [newton/_src/solvers/kamino/_src/core/conversions.py:122-141](), [newton/_src/solvers/kamino/_src/core/conversions.py:73-85](), [newton/tests/kamino/test_kamino_solver_kamino_notify.py:177-180](), [newton/_src/solvers/kamino/_src/core/conversions.py:173-204](), [newton/_src/solvers/kamino/_src/core/conversions.py:199](), [newton/tests/kamino/test_kamino_core_shapes.py:31]()

---

# Page: Kamino Geometry and Contact Pipeline

# Kamino Geometry and Contact Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+contact-normal-bins-7b1e9c42.fixed.md
- changelog/+newton-logging-diagnostics-4c8e1d27.changed.md
- newton/_src/geometry/contact_reduction.py
- newton/_src/solvers/kamino/_src/__init__.py
- newton/_src/solvers/kamino/_src/core/materials.py
- newton/_src/solvers/kamino/_src/geometry/contacts.py
- newton/_src/solvers/kamino/_src/kinematics/limits.py
- newton/_src/solvers/kamino/_src/linalg/core.py
- newton/_src/solvers/kamino/_src/solver_kamino_impl.py
- newton/_src/solvers/kamino/_src/solvers/fk/solver.py
- newton/_src/solvers/kamino/_src/solvers/lox/seed.py
- newton/_src/solvers/kamino/_src/utils/__init__.py
- newton/tests/kamino/test_kamino_geometry_margin_gap.py
- newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py
- newton/tests/test_contact_reduction.py

</details>



## Purpose and Scope

This page documents Kamino's (`SolverKamino`) unified geometry representation, primitive narrowphase, contact detection pipelines, margin and gap semantics, contact reduction algorithms, material property mixing, and its specialized test suite. Kamino provides two primary collision pipelines: an optimized primitive pipeline (`CollisionPipelinePrimitive`) and a unified GJK/MPR pipeline (`CollisionPipelineUnifiedKamino`) that supports meshes, heightfields, and signed distance fields (SDFs).

---

## 1. Unified Geometry Representation (`GeometriesModel` & `GeometriesData`)

Kamino represents geometry entities using a Structure-of-Arrays (SoA) layout optimized for GPU execution via Warp. Time-invariant geometry metadata is stored in `GeometriesModel`, while time-varying world poses are tracked in `GeometriesData`.

### Geometry Model and Data Containers

*   `GeometriesModel` [newton/_src/solvers/kamino/_src/core/geometry.py:41-212]() maintains host-side counts (`num_geoms`, `num_collidable`, `num_collidable_pairs`) and device arrays for identifiers (`wid`, `gid`, `bid`), shape types (`type`), flags (`flags`), pointers to raw geometry data (`ptr`), shape parameters (`params`), body-relative offsets (`offset`), collision groups (`group`), detection gaps (`gap`), shape margins (`margin`), and collidable/excluded pairs.
*   `GeometriesData` [newton/_src/solvers/kamino/_src/core/geometry.py:214-231]() stores the current world-space poses (`pose`) of all geometry entities.

Diagram: Unified Geometry Data Architecture (Code Entity Mapping)
```mermaid
graph TD
    ModelKamino["ModelKamino"] --> GeometriesModel["GeometriesModel"]
    GeometriesModel -->|"(num_geoms,)"| WidArr["wid: wp.array[wp.int32]"]
    GeometriesModel -->|"(num_geoms,)"| BidArr["bid: wp.array[wp.int32]"]
    GeometriesModel -->|"(num_geoms,)"| TypeArr["type: wp.array[wp.int32]"]
    GeometriesModel -->|"(num_collidable_pairs,)"| PairsArr["collidable_pairs: wp.array[wp.vec2i]"]
    
    DataKamino["DataKamino"] --> GeometriesData["GeometriesData"]
    GeometriesData -->|"(num_geoms,)"| PoseArr["pose: wp.array[wp.transformf]"]

    style ModelKamino fill:none,stroke:#333,stroke-width:2px
    style GeometriesModel fill:none,stroke:#333,stroke-width:2px
    style DataKamino fill:none,stroke:#333,stroke-width:2px
    style GeometriesData fill:none,stroke:#333,stroke-width:2px
```
Sources: [newton/_src/solvers/kamino/_src/core/geometry.py:41-231]()

---

## 2. Collision Detection Pipelines (`CollisionDetector`)

Kamino exposes a unified collision detection manager, `CollisionDetector` [newton/_src/solvers/kamino/_src/geometry/detector.py:47](), which supports two operational pipelines through `CollisionPipelineType`:

1.  **`PRIMITIVE`** (`CollisionPipelineType.PRIMITIVE`): Uses an explicit broad-phase over pre-computed collision shape pairs combined with Newton's specialized primitive narrowphase colliders [newton/_src/solvers/kamino/_src/geometry/primitive/pipeline.py:38]().
2.  **`UNIFIED`** (`CollisionPipelineType.UNIFIED`): Wraps Newton's unified collision detection infrastructure [newton/_src/solvers/kamino/_src/geometry/unified.py]() supporting `NXN`, `SAP`, or `EXPLICIT` broad-phase modes and GJK/MPR narrowphase for complex geometries, meshes, and heightfields [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21]().

Diagram: Collision Pipeline Architecture (Code Entity Mapping)
```mermaid
graph TD
    CollisionDetector["CollisionDetector"] -->|Config: pipeline='primitive'| CollisionPipelinePrimitive["CollisionPipelinePrimitive"]
    CollisionDetector -->|Config: pipeline='unified'| CollisionPipelineUnifiedKamino["CollisionPipelineUnifiedKamino"]
    
    CollisionPipelinePrimitive -->|Broadphase| primitive_broadphase_explicit["primitive_broadphase_explicit"]
    CollisionPipelinePrimitive -->|Narrowphase| primitive_narrowphase["primitive_narrowphase"]
    
    CollisionPipelineUnifiedKamino -->|Broadphase| BroadPhaseSAP["BroadPhaseSAP / NXN / Explicit"]
    CollisionPipelineUnifiedKamino -->|Narrowphase| NarrowPhase["NarrowPhase (GJK/MPR)"]
    NarrowPhase -->|Custom Writer| _write_contact_unified_kamino["_write_contact_unified_kamino"]

    style CollisionDetector fill:none,stroke:#333,stroke-width:2px
    style CollisionPipelinePrimitive fill:none,stroke:#333,stroke-width:2px
    style CollisionPipelineUnifiedKamino fill:none,stroke:#333,stroke-width:2px
    style _write_contact_unified_kamino fill:none,stroke:#333,stroke-width:2px
```
Sources: [newton/_src/solvers/kamino/_src/geometry/detector.py:64-80](), [newton/_src/solvers/kamino/_src/geometry/primitive/pipeline.py:38-44](), [newton/_src/solvers/kamino/_src/geometry/unified.py:53-178](), [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21]()

---

## 3. Margin, Gap, and Narrowphase Semantics

Kamino strictly separates **margin** (rest offset) from **gap** (detection threshold):
*   **Margin**: A per-shape surface offset (pairwise additive: $\text{margin}_A + \text{margin}_B$) that defines the resting separation distance between shapes [newton/tests/kamino/test_kamino_geometry_margin_gap.py:5-11]().
*   **Gap**: An additional detection distance on top of margin. Contacts are generated when the surface distance is within $\text{margin} + \text{gap}$, but the physical resting position is controlled solely by the margin [newton/tests/kamino/test_kamino_geometry_margin_gap.py:5-11]().

Sources: [newton/tests/kamino/test_kamino_geometry_margin_gap.py:5-11]()

---

## 4. Contact Representation, Modes, and Reduction (`ContactsKamino`)

Discrete contacts are managed by `ContactsKamino` and stored via the Structure-of-Arrays container `ContactsKaminoData` [newton/_src/solvers/kamino/_src/geometry/contacts.py:193]().

### Contact Constants and Configurations

*   `DEFAULT_WORLD_MAX_CONTACTS`: `128` (maximum contacts per world) [newton/_src/solvers/kamino/_src/geometry/contacts.py:78]().
*   `DEFAULT_GEOM_PAIR_MAX_CONTACTS`: `12` (maximum contacts per geometry pair) [newton/_src/solvers/kamino/_src/geometry/contacts.py:85]().
*   `DEFAULT_TRIANGLE_MAX_PAIRS`: `1_000_000` (maximum mesh triangle pairs) [newton/_src/solvers/kamino/_src/geometry/contacts.py:93]().
*   `DEFAULT_GEOM_PAIR_CONTACT_GAP`: `1e-5` meters [newton/_src/solvers/kamino/_src/geometry/contacts.py:100]().
*   `MAX_CONTACTS_PER_PAIR`: `255` (hard architectural limit for contact reduction slots) [newton/_src/geometry/contact_reduction.py:84-86]().

### Contact Modes

The `ContactMode` enumeration defines discrete contact states used by solvers [newton/_src/solvers/kamino/_src/geometry/contacts.py:121]():

| Enum Member | Value | Description |
| :--- | :---: | :--- |
| `INACTIVE` | `-1` | Contact is separated (inactive). |
| `OPENING` | `0` | Contact was previously closed and is now separating. |
| `STICKING` | `1` | Contact is persisting without relative tangential motion. |
| `SLIDING` | `2` | Contact is persisting with relative tangential motion. |

`ContactMode.make_compute_mode_func` generates Warp device functions to evaluate contact modes dynamically from local contact velocities [newton/_src/solvers/kamino/_src/geometry/contacts.py:155-190]().

### Contact Reduction Strategy

When complex meshes and polyhedra collide, contact reduction selects a representative subset (up to `MAX_CONTACTS_PER_PAIR`) using three complementary strategies [newton/_src/geometry/contact_reduction.py:24-49]():
1.  **Spatial Extreme Slots**: Finds extreme contacts in evenly-spaced 2D scan directions on each normal bin's face plane (`NUM_NORMAL_BINS` $\times$ `NUM_SPATIAL_DIRECTIONS`) [newton/_src/geometry/contact_reduction.py:31-36]().
2.  **Per-Bin Max-Depth Slots**: Tracks the deepest contact unconditionally for each normal bin (`NUM_NORMAL_BINS` $\times 1$) [newton/_src/geometry/contact_reduction.py:37-41]().
3.  **Voxel-Based Depth Slots**: Divides the mesh into a virtual voxel grid where each voxel tracks its deepest contact (`NUM_VOXEL_DEPTH_SLOTS`) [newton/_src/geometry/contact_reduction.py:42-49]().

Sources: [newton/_src/solvers/kamino/_src/geometry/contacts.py:78-190](), [newton/_src/geometry/contact_reduction.py:24-86]()

---

## 5. Material Properties and Mixing (`MaterialManager`)

Material properties for friction and restitution are managed by `MaterialManager` and represented through descriptors and pairwise configuration containers.

*   `MaterialDescriptor`: Holds extrinsic properties (`restitution`, `static_friction`, `dynamic_friction`) for individual registered materials [newton/_src/solvers/kamino/_src/core/materials.py:117-191]().
*   `MaterialPairProperties`: Explicitly defines interaction properties between material pairs [newton/_src/solvers/kamino/_src/core/materials.py:195]().
*   `MaterialMixMode` [newton/_src/solvers/kamino/_src/core/materials.py:73-95]() defines heuristic combining rules when pair properties are derived from individual materials:
    *   `AVERAGE` (`0`)
    *   `MULTIPLY` (`1`)
    *   `MAX` (`2`)
    *   `MIN` (`3`)
    *   `GEOMETRIC_AVERAGE` (`4`): Computes $\sqrt{a \times b}$.

Sources: [newton/_src/solvers/kamino/_src/core/materials.py:73-191]()

---

## 6. Geometry and Contact Test Suite

Kamino includes a dedicated test suite verifying collision pipelines, narrowphase solvers, contact counts, margins, gaps, and mesh/heightfield ingestion.

*   `test_kamino_geometry_unified.py` [newton/tests/kamino/test_kamino_geometry_unified.py:1-191]() exercises `CollisionPipelineUnifiedKamino` using all broad-phase backends against expected contact dictionaries.
*   `test_kamino_geometry_mesh_heightfield.py`: Validates mesh and heightfield collision support and solver integration via `ModelKamino.from_newton()` [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21]().
*   `test_kamino_geometry_margin_gap.py`: Verifies margin and gap semantics in the primitive narrowphase pipeline [newton/tests/kamino/test_kamino_geometry_margin_gap.py:4-11]().

Sources: [newton/tests/kamino/test_kamino_geometry_unified.py:1-191](), [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21](), [newton/tests/kamino/test_kamino_geometry_margin_gap.py:4-11]()

---

# Page: Coupled Solvers

# Coupled Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+rod-shape-config-6e9a23b1.fixed.md
- changelog/+steel-coupling-6e2b9d41.added.1.md
- changelog/+steel-coupling-6e2b9d41.added.2.md
- changelog/+steel-coupling-6e2b9d41.added.md
- changelog/+vbd-rod-migration-6e9a23b1.deprecated.md
- changelog/+vbd-rod-migration-6e9a23b1.removed.md
- changelog/4338.changed.1.md
- changelog/4338.changed.md
- newton/_src/solvers/coupled/interface.py
- newton/_src/solvers/coupled/solver_coupled_proxy.py
- newton/examples/cable/example_cable_initial_rest_pose.py
- newton/examples/multiphysics/example_mujoco_franka_vbd_cable_admm_solver.py
- newton/tests/steel/test_coupled.py
- newton/tests/test_admm_coupled_solver.py

</details>



## Purpose and Scope

The experimental coupled-solver framework in Newton provides a unified multi-physics simulation architecture. It integrates heterogeneous solver backends—such as `SolverMuJoCo` for articulated rigid bodies, `SolverSteel` for reduced-coordinate articulated systems [newton/tests/steel/test_coupled.py:4-19](), `SolverVBD` for cloth, cables, and soft bodies [newton/tests/test_admm_coupled_solver.py:22-29](), `SolverXPBD` for particle systems, and Implicit MPM for fluids and granular materials—within a single shared `Model` [newton/_src/solvers/coupled/solver_coupled.py:4-23](). 

This page documents the core orchestration classes (`SolverCoupled`), synchronous Augmented Lagrangian / Proximal-ADMM coupling (`SolverCoupledADMM`), asynchronous or lagged proxy coupling (`SolverCoupledProxy`), view-local model virtualization (`ModelView`), and solver-native coupling protocols (`CouplingInterface`).

Sources: [newton/_src/solvers/coupled/solver_coupled.py:4-23](), [newton/tests/steel/test_coupled.py:4-19](), [newton/tests/test_admm_coupled_solver.py:22-29]()

---

## Core Architecture and Orchestration

The coupled solver framework coordinates simulation sub-solvers grouped as **Entries**. Each entry owns a specific subset of model components (bodies, joints, particles, and shapes) and executes its solver logic against a virtualized view of the shared model.

### System Architecture to Code Mapping

The following diagram associates high-level multi-physics components with their concrete code implementations in Newton.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Articulated Rigid Robot"]
        B["Cloth and Cable Payloads"]
        C["Synchronous ADMM Orchestration"]
    end

    subgraph "Code Entity Space"
        A --> A1["SolverMuJoCo"]
        A --> A2["SolverSteel"]
        B --> B1["SolverVBD"]
        B --> B2["SolverXPBD"]
        C --> C1["SolverCoupledADMM"]
        
        C1 -- "manages entries" --> D["SolverCoupled.Entry"]
        D -- "wraps model via" --> E["ModelView"]
        E -- "references" --> F["Model"]
        
        A1 -- "steps" --> G["State"]
        B1 -- "steps" --> G
    end
```
Sources: [newton/_src/solvers/coupled/solver_coupled.py:215-250](), [newton/tests/steel/test_coupled.py:12-19](), [newton/tests/test_admm_coupled_solver.py:30-34]()

---

## Model Views and Ownership Partitioning

Simulations instantiate a single global `Model`. Sub-solvers do not receive the raw parent model directly; instead, they operate on an instance of `ModelView` [docs/concepts/coupling.rst:52-58]().

- **Copy-on-Write Semantics**: `ModelView` delegates attribute reads to the parent model unless a view-local override is registered, allowing couplers to mask, immobilize, or re-scale subsets of endpoints without duplicating global model buffers [docs/concepts/coupling.rst:92-97]().
- **Entry Configuration**: A `SolverCoupled.Entry` instance defines the partition of bodies, particles, and joints assigned to a specific solver backend [docs/concepts/coupling.rst:59-81]().
- **State Reconciliation**: Following individual solver steps, `SolverCoupled` reconciles modified endpoint states back into the shared output state buffer (`state_out`) to prevent write conflicts across solver boundaries [docs/concepts/coupling.rst:75-81]().

Sources: [docs/concepts/coupling.rst:52-97]()

---

## Synchronous ADMM Coupling (`SolverCoupledADMM`)

When simulations require hard non-penetration or bilateral constraints across distinct solver backends (e.g., a robotic manipulator interacting with a cloth sheet or cable payload), `SolverCoupledADMM` provides a synchronous Alternating Direction Method of Multipliers (ADMM) iterative scheme [docs/concepts/coupling.rst:45-47]().

### Configuration Parameters
`SolverCoupledADMM.Config` accepts several tuning fields to govern convergence across solver partitions:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `iterations` | `int` | Number of inner ADMM consensus iterations per simulation step [newton/tests/test_admm_coupled_solver.py:124-124](). |
| `rho` | `float` | Augmented Lagrangian penalty parameter enforcing velocity and position consensus [newton/tests/test_admm_coupled_solver.py:125-125](). |
| `gamma` | `float` | Over-relaxation coefficient applied during dual variable updates [newton/tests/test_admm_coupled_solver.py:126-126](). |
| `baumgarte` | `float` | Stabilization coefficient used for constraint drift correction [newton/tests/test_admm_coupled_solver.py:127-127](). |

Sources: [newton/tests/test_admm_coupled_solver.py:120-158](), [docs/concepts/coupling.rst:45-47]()

---

## Asynchronous Proxy Coupling (`SolverCoupledProxy`)

`SolverCoupledProxy` implements a virtual-inertia coupling scheme tailored for lagged or staggered multi-solver pipelines [docs/concepts/coupling.rst:43-48](). One solver serves as the primary source of truth, while destination solvers receive virtual proxy bodies or particles.

### Key Data Structures and Mechanisms
- `_ProxyEntityMapping`: Manages runtime mappings from source entities to destination proxy entities, tracking global proxy IDs and coupling forces [newton/_src/solvers/coupled/solver_coupled_proxy.py:36-67]().
- **Aitken Acceleration**: Dynamically updates relaxation parameters via kernels such as `_update_aitken_relaxation_kernel` and `_blend_aitken_forces_kernel` to preserve stability during stiff interactions [newton/_src/solvers/coupled/solver_coupled_proxy.py:185-210]().
- **Feedback Harvesting**: Collects contact wrenches generated on proxy bodies and injects them as feedback forces into the source solver [docs/concepts/coupling.rst:126-128]().

### Proxy Coupling Architecture to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Primary Source Solver"]
        B["Proxy Coupling Orchestrator"]
        C["Destination Sub-Solver"]
    end

    subgraph "Code Entity Space"
        A -- "provides state" --> B
        B -- "_ProxyEntityMapping" --> D["_ProxyEntityMapping"]
        B -- "synchronizes" --> C
        C -- "computes contacts" --> E["Contacts"]
        E -- "harvests wrenches" --> F["_blend_aitken_forces_kernel"]
        F -- "injects feedback" --> A
    end
```
Sources: [newton/_src/solvers/coupled/solver_coupled_proxy.py:36-67](), [newton/_src/solvers/coupled/solver_coupled_proxy.py:185-210]()

---

## Coupling Protocol and Effective Mass Hooks (`CouplingInterface`)

Solvers participating in coupled simulations inherit :class:`~newton.solvers.experimental.coupled.interface.CouplingInterface` to expose hooks for state synchronization, wrench harvesting, and effective mass evaluation [docs/concepts/coupling.rst:102-109]().

### Core Interface Methods
- `coupling_eval_effective_mass(endpoint_kind, endpoint_index, endpoint_local_pos, out)`: Evaluates scalar effective masses for coupling endpoints [newton/_src/solvers/coupled/interface.py:139-153]().
- `coupling_eval_effective_mass_block(endpoint_kind, endpoint_index, endpoint_local_pos, out_mass, out_inertia)`: Evaluates effective mass and inertia tensors for articulated bodies or particles [newton/_src/solvers/coupled/interface.py:191-198]().
- `coupling_notify_input_state_update(state, flags, *, iteration_restart, dt)`: Notifies an entry solver when public state arrays or force buffers are modified by the coupler [newton/_src/solvers/coupled/interface.py:43-44]().
- `coupling_notify_iteration_restarts(enabled)`: Informs entry solvers whether the orchestrator can restart a step's solve [newton/_src/solvers/coupled/interface.py:45-45]().

Sources: [newton/_src/solvers/coupled/interface.py:40-92](), [newton/_src/solvers/coupled/interface.py:117-153]()

---

# Page: Style3D Cloth Solver

# Style3D Cloth Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+style3d-config-2f9a64c8.added.md
- changelog/+style3d-config-2f9a64c8.deprecated.md
- changelog/+style3d-config-2f9a64c8.fixed.md
- newton/_src/solvers/style3d/solver_style3d.py
- newton/examples/cloth/example_cloth_h1.py
- newton/examples/cloth/example_cloth_hanging.py
- newton/examples/cloth/example_cloth_style3d.py
- newton/tests/test_solver_style3d.py

</details>



## Purpose and Scope
This document provides a technical specification for the Style3D cloth solver backend (`SolverStyle3D`) implemented in Newton. It covers the projective dynamics mathematical formulation, model builder helpers, configuration options, solver architecture, GPU kernels for stretching and bending mechanics, PCG linear solver integration, and collision pipeline interfacing.

---

## 1. Mathematical Formulation
`SolverStyle3D` implements a Projective Dynamics (PD) based implicit-Euler cloth solver combining large-step integration with local-global alternating minimization [newton/_src/solvers/style3d/solver_style3d.py:59-102](). 

The non-linear implicit-Euler equation solved at each time step is:

$$\left(\frac{M}{dt^2} + H(x)\right) \Delta x = \frac{M}{dt^2}(x_{prev} + v_{prev} \cdot dt - x) + f_{ext}(x) + f_{int}(x)$$

Where:
- $M$: Mass matrix (`particle_masses`)
- $x$: Unsolved particle positions (`x_curr`)
- $H(x)$: State-dependent Hessian matrix of internal elastic energies [newton/_src/solvers/style3d/solver_style3d.py:59-102]()
- $P$: Constant PD-approximated Hessian matrix (`pd_diags`, `pd_non_diags`) [newton/_src/solvers/style3d/solver_style3d.py:59-102]()
- $f_{ext}, f_{int}$: External (gravity, user forces) and internal elastic forces

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:59-102]()`

---

## 2. Configuration and Model Builder
`SolverStyle3D` encapsulates runtime options within its nested `SolverStyle3D.Config` dataclass, supporting parameters such as `iterations`, `linear_iterations`, `drag_spring_stiff`, and `enable_mouse_dragging` [newton/_src/solvers/style3d/solver_style3d.py:126-155](). Iteration counts are validated at the start of each step to reject values below 1 [changelog/+style3d-config-2f9a64c8.fixed.md:1-3]().

Before constructing a model that uses `SolverStyle3D`, solver-specific attributes must be registered on the `ModelBuilder` instance [newton/_src/solvers/style3d/solver_style3d.py:95-95]() via `SolverStyle3D.register_custom_attributes(builder)`. Garment and cloth panels are constructed using helper functions that ingest 2D panel coordinates and 3D rest geometry.

```mermaid
graph TD
    MB["ModelBuilder"] -->|calls| RAC["SolverStyle3D.register_custom_attributes"]
    RAC -->|invokes| ACM["style3d.add_cloth_mesh"]
    RAC -->|invokes| ACG["style3d.add_cloth_grid"]
    ACM -->|populates| M["Model"]
    ACG -->|populates| M
    M -->|passed to| S3D["SolverStyle3D"]
```
*Sources: `[newton/_src/solvers/style3d/solver_style3d.py:95-155]()`, `[changelog/+style3d-config-2f9a64c8.fixed.md:1-3]()()*

### Key Attribute Helpers
- `add_cloth_mesh`: Constructs mesh-based garments using 2D UV panel layout combined with 3D rest coordinates, computing anisotropic stretching and bending matrices [newton/_src/examples/cloth/example_cloth_style3d.py:69-83]().
- `add_cloth_grid`: Generates structured planar grid topologies with specified cell dimensions and mass properties [newton/_src/examples/cloth/example_cloth_hanging.py:116-116]().

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:95-155](), [changelog/+style3d-config-2f9a64c8.fixed.md:1-3](), [newton/_src/examples/cloth/example_cloth_style3d.py:69-83](), [newton/_src/examples/cloth/example_cloth_hanging.py:116-116]()`

---

## 3. Solver Architecture and Data Flow
`SolverStyle3D` inherits from `SolverBase` [newton/_src/solvers/style3d/solver_style3d.py:59-59]() and manages internal buffers for non-linear updates, velocity corrections, and precomputed PD matrices [newton/_src/solvers/style3d/solver_style3d.py:126-160]().

```mermaid
graph TD
    S3D["SolverStyle3D.step"] -->|calls| ISK["init_step_kernel"]
    ISK -->|calls| NSK["nonlinear_step_kernel"]
    NSK -->|solves via| PCG["PcgSolver.solve"]
    PCG -->|uses| SME["SparseMatrixELL"]
    NSK -->|evaluates| COL["Collision.collide"]
    COL -->|updates| UV["update_velocity"]
```
*Sources: `[newton/_src/solvers/style3d/solver_style3d.py:59-160]`, `[newton/_src/solvers/style3d/kernels.py:18-30]()()*

### Initialization and Precomputation
During instantiation, `SolverStyle3D` extracts the `style3d` attribute container from `Model`, filters out zero-mass particles via `deactivate_zero_mass_particles_kernel` [newton/_src/solvers/style3d/solver_style3d.py:20-20](), and builds constant local PD matrix structures (`PDMatrixBuilder`, `SparseMatrixELL`) [newton/_src/solvers/style3d/solver_style3d.py:16-31]().

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:16-31](), [newton/_src/solvers/style3d/kernels.py:20-20]()`

---

## 4. Kernels and Mechanics Subsystems
The simulation step executes specialized Warp kernels for stretching, bending, and inertia initialization [newton/_src/solvers/style3d/kernels.py:18-30]().

### Stretching Mechanics
Stretching forces are evaluated via `eval_stretch_kernel` using deformation gradients over triangles with anisotropic stiffness coefficients (`tri_aniso_ke`) [newton/_src/solvers/style3d/kernels.py:21-23]().

### Bending Mechanics
Bending forces follow the isometric bending model implemented in `eval_bend_kernel`, utilizing edge rest areas and cotangent weights [newton/_src/solvers/style3d/kernels.py:21-21]().

### Inertia and Right-Hand Side Setup
`init_step_kernel` populates initial inertial positions, static diagonal components, and time-step velocities [newton/_src/solvers/style3d/kernels.py:24-25](). `init_rhs_kernel` computes the right-hand-side residual vector for the linear system [newton/_src/solvers/style3d/kernels.py:24-24]().

Sources: `[newton/_src/solvers/style3d/kernels.py:18-30]()`

---

## 5. Linear Solver and Preconditioning
Linear sub-problems within each non-linear iteration are solved using a Preconditioned Conjugate Gradient (`PcgSolver`) operating on a sparse ELLPack matrix representation (`SparseMatrixELL`) [newton/_src/solvers/style3d/solver_style3d.py:31-31](). Preconditioning is prepared via `prepare_jacobi_preconditioner_kernel` to accelerate convergence [newton/_src/solvers/style3d/solver_style3d.py:27-28]().

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:27-31]()`

---

## 6. Collision Pipeline Integration
`SolverStyle3D` integrates with Newton's `CollisionPipeline` through the `Collision` helper class (`newton._src.solvers.style3d.collision.Collision`) [newton/_src/solvers/style3d/solver_style3d.py:17-17](). Contact constraints generated by the pipeline are factored into the diagonal Hessian updates and position projections during solver iterations.

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:17-17], [newton/_src/solvers/style3d/collision.py:1-1]()`

---

# Page: Steel Solver

# Steel Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-propagation-torsion-d1c09061.added.md
- changelog/+steel-rigid-body-linear-damping-5b2e91c4.added.md
- changelog/+steel-rigid-body-linear-damping-5b2e91c4.fixed.md
- docs/concepts/simulation_tuning_solvers.rst
- newton/_src/solvers/steel/contact_torsion_device.py
- newton/_src/solvers/steel/kernels.py
- newton/_src/solvers/steel/solver_steel.py
- newton/tests/steel/_fixtures.py
- newton/tests/steel/test_articulation.py
- newton/tests/steel/test_options.py
- newton/tests/steel/test_torsion.py

</details>



## Purpose and Scope

`SolverSteel` is a reduced-coordinate articulated rigid-body physics solver built on Warp kernels, implementing a Projected Gauss-Seidel (PGS) constraint solver optimized for GPU execution [newton/_src/solvers/steel/solver_steel.py:1-26](). It supports complex articulated trees, closed kinematic loops via constraint rows [newton/tests/steel/test_articulation.py:120-133](), GPU-accelerated friction patches [newton/_src/solvers/steel/friction_patches.py:1-37](), implicit contact compliance [newton/_src/solvers/steel/solver_steel.py:27](), and passive-island sleeping [newton/tests/steel/_fixtures.py:4-21]().

This is a parent page providing a high-level overview of `SolverSteel` architecture, solve modes, and configuration parameters. For detailed technical information, refer to the child pages:
- [Steel Kernels, Execution Planning, and Determinism](#2.3.8.1)
- [Steel Friction, Patches, and Contact Torsion](#2.3.8.2)
- [Steel Contact Compliance and Capacity Management](#2.3.8.3)
- [Steel Sleeping and Wake Propagation](#2.3.8.4)

Sources: `newton/_src/solvers/steel/solver_steel.py:1-26`, `newton/tests/steel/test_articulation.py:120-133`, `newton/_src/solvers/steel/friction_patches.py:1-37`

---

## Architecture and Solve Modes

`SolverSteel` operates in two primary execution modes controlled by the `solve_mode` parameter: `matrix_free` and `split` [newton/tests/steel/test_options.py:84-85](). The matrix-free mode evaluates effective mass and responses on-the-fly using Warp parallel primitives without materializing global dense Delassus operators, while the split mode segments calculations for alternative host-device fallback configurations or specific debugging workflows.

```mermaid
graph TD
    A["Model"] --> B["SolverSteel"]
    B --> C["solve_mode=matrix_free"]
    B --> D["solve_mode=split"]
    C --> E["Warp Kernels"]
    D --> E
    E --> F["PGS Constraint Solver"]
    
    subD["Code Entities"]
    style subD fill:none,stroke:none
    click B "https://github.com/newton-physics/newton/blob/main/newton/_src/solvers/steel/solver_steel.py"
    click E "https://github.com/newton-physics/newton/blob/main/newton/_src/solvers/steel/kernels.py"
```
*Figure 1: High-level architectural data flow for `SolverSteel` connecting configuration parameters to execution paths.*

Sources: `newton/_src/solvers/steel/solver_steel.py:1-26`, `newton/tests/steel/test_options.py:84-85`

---

## Execution Planning and Kernels

The solver structures its execution pipeline using internal plan objects (`_SteelModelPlan`, `_SteelTreePlan`, `_SteelExecutionPlan`) that organize articulations, sparse mass matrices, and propagation modules. Warp kernels handle sparse mass matrix factorization, velocity prediction, position correction, and parallel constraint propagation.

For a comprehensive discussion on execution plans, sparse mass structures, propagation algorithms, parent wrenches, and run-to-run determinism guarantees, see [Steel Kernels, Execution Planning, and Determinism](#2.3.8.1).

Sources: `newton/_src/solvers/steel/solver_steel.py:38-193`, `newton/_src/solvers/steel/kernels.py:1-73`

---

## Friction, Patches, and Contact Torsion

To prevent jitter and realistic sliding behavior, `SolverSteel` includes a persistent friction patch subsystem that anchors contact points over multiple simulation steps [newton/_src/solvers/steel/friction_patches.py:1-37](). It computes joint friction loads [newton/_src/solvers/steel/solver_steel.py:136]() and supports an experimental contact torsion (spin friction) subsystem governed by parameters such as `steel:min_torsional_patch_radius` [changelog/+steel-propagation-torsion-d1c09061.added.md:1]().

For details on friction modes, persistent friction patches, anchor allocation, and spin friction, see [Steel Friction, Patches, and Contact Torsion](#2.3.8.2).

Sources: `newton/_src/solvers/steel/solver_steel.py:29-36`, `changelog/+steel-propagation-torsion-d1c09061.added.md:1`

---

## Contact Compliance and Capacity Management

Contacts in `SolverSteel` support implicit compliance through parameters like constraint gamma, bias, and Constraint Force Mixing (CFM) [newton/_src/solvers/steel/solver_steel.py:27](). Restitution handling and constraint row capacities are managed dynamically using watermarks and overflow latches to handle dense collision scenarios without crashing kernel memory buffers.

For deeper coverage of compliant contacts, restitution models, watermarks, overflow handling, and contact reduction, see [Steel Contact Compliance and Capacity Management](#2.3.8.3).

Sources: `newton/_src/solvers/steel/solver_steel.py:27`, `newton/tests/steel/_fixtures.py:23-49`

---

## Sleeping and Wake Propagation

To improve performance in scenes with resting objects, `SolverSteel` implements a passive-island sleeping mechanism. This system clusters bodies using union-find algorithms based on quiet time, support detection, and velocity thresholds, freezing inactive islands while providing robust wake APIs to reactivate them upon external disturbances.

For details on union-find island clustering, support detection, vetoes, and wakeup routines, see [Steel Sleeping and Wake Propagation](#2.3.8.4).

Sources: `newton/tests/steel/_fixtures.py:4-21`

---

## Configuration and Custom Attributes

`SolverSteel` accepts a variety of configuration options during initialization and supports custom attributes registered via `SolverSteel.register_custom_attributes(builder)` [newton/tests/steel/test_options.py:40-52](). These attributes include damping parameters like `steel:rigid_body_angular_damping` [newton/tests/steel/test_options.py:45]() and `steel:rigid_body_linear_damping` [changelog/+steel-rigid-body-linear-damping-5b2e91c4.added.md:1](), as well as velocity limits imported from USD schemas [newton/tests/steel/test_options.py:141-159]().

```mermaid
graph TD
    A["ModelBuilder"] -->|"register_custom_attributes()"| B["Model.steel Namespace"]
    B --> C["rigid_body_angular_damping"]
    B --> D["rigid_body_linear_damping"]
    B --> E["min_torsional_patch_radius"]
    B --> F["rigid_body_max_linear_velocity"]
    
    subgraph "Code Components"
        A
        B
        C
        D
        E
        F
    end
```
*Figure 2: Association between the model builder, custom attributes, and runtime attributes consumed by `SolverSteel`.*

Sources: `newton/tests/steel/test_options.py:40-159`, `changelog/+steel-rigid-body-linear-damping-5b2e91c4.added.md:1`

---

# Page: Steel Kernels, Execution Planning, and Determinism

# Steel Kernels, Execution Planning, and Determinism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-4d1f7c62.added.6.md
- changelog/+steel-4d1f7c62.added.8.md
- changelog/+steel-colored-longest-first-dbfd8957.added.md
- changelog/+steel-colored-same-articulation-5e2b9c41.added.md
- changelog/5152.skip
- newton/tests/steel/test_determinism.py
- newton/tests/steel/test_kernels.py
- newton/tests/steel/test_limits_drives.py
- newton/tests/steel/test_parent_wrench.py
- newton/tests/steel/test_propagation.py
- newton/tests/steel/test_sparse.py

</details>



## Purpose and Scope
This page provides a deep technical walkthrough of the internal machinery powering `SolverSteel`, Newton's reduced-coordinate articulated rigid-body Gauss-Seidel (PGS) solver. It covers execution planning (`_SteelModelPlan`, `_SteelTreePlan`, `_SteelExecutionPlan`), custom Warp kernels, sparse mass matrix and sparse PGS modules, propagation and colored contact responses, parent wrench propagation, and run-to-run determinism guarantees.

---

## 1. Execution Planning (`_SteelModelPlan`, `_SteelTreePlan`, `_SteelExecutionPlan`)

`SolverSteel` constructs rigorous execution plans at initialization time to configure launch configurations, memory footprints, tree hierarchies, and staging layouts for Warp kernels. 

- **`_SteelModelPlan`**: Captures global scene layouts, world replications, and index ranges across batched simulation environments [newton/tests/steel/test_kernels.py:60-74]().
- **`_SteelTreePlan`**: Encapsulates articulation tree topologies, depth-sorted linkage sequences, and ancestor masks necessary for recursive articulation operations [newton/tests/steel/test_propagation.py:25-29]().
- **`_SteelExecutionPlan`**: Manages kernel selection, launch dimensions, memory buffers, chunk sizes (`pgs_chunk_size`), thread allocations (`tile_threads`), and block dimensions (`serial_kernel_block_dim`) [newton/tests/steel/test_kernels.py:20-29]().

```mermaid
graph TD
    Model["newton.ModelBuilder"] -->|Finalize| SteelModel["SolverSteel Initialization"]
    SteelModel -->|Builds| ModelPlan["_SteelModelPlan"]
    SteelModel -->|Builds| TreePlan["_SteelTreePlan"]
    SteelModel -->|Compiles| ExecPlan["_SteelExecutionPlan"]
    ExecPlan -->|Configures| Launch["wp.launch / wp.launch_tiled"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Execution planning architecture from model definition to Warp kernel dispatch.*

**Sources:** [newton/tests/steel/test_kernels.py:16-30](), [newton/tests/steel/test_propagation.py:25-29]()

---

## 2. Warp Kernels and Modular PGS Architecture

`SolverSteel` dispatches specialized Warp kernels depending on the chosen solve mode (`matrix_free` vs. `split`) and PGS kernel strategy (`loop`, `tiled`, `tiled_contact`, `streaming`) [newton/tests/steel/test_kernels.py:60-116](). 

### Row Families and Constraint Types
Constraints are assembled into dense or sparse row buffers following a strict ordering [newton/tests/steel/test_limits_drives.py:162-172]():
1. Joint limits (`PGS_CONSTRAINT_TYPE_JOINT_LIMIT`) [newton/tests/steel/test_limits_drives.py:17-22]()
2. Joint velocity limits (`PGS_CONSTRAINT_TYPE_JOINT_VELOCITY_LIMIT`) [newton/tests/steel/test_limits_drives.py:17-22]()
3. Contact rows (`PGS_CONSTRAINT_TYPE_CONTACT`) [newton/tests/steel/test_limits_drives.py:17-22]()
4. Friction rows (`PGS_CONSTRAINT_TYPE_FRICTION`) [newton/tests/steel/test_limits_drives.py:17-22]()
5. Torsion/Mimic/Target rows (`PGS_CONSTRAINT_TYPE_TORSION`, `PGS_CONSTRAINT_TYPE_MIMIC`) [newton/tests/steel/test_limits_drives.py:17-22]()

### Kernel Launch Configurations
- **`loop`**: Scalar loop kernel executed per constraint/articulation row (default on CPU) [newton/tests/steel/test_kernels.py:60-64]().
- **`tiled` / `tiled_contact`**: Shared-memory tiled kernels operating on thread blocks of size `tile_threads` (default 64) [newton/tests/steel/test_kernels.py:60-64]().
- **`streaming`**: Chunked streaming kernel utilizing `pgs_chunk_size` to balance memory bandwidth across large constraint arrays [newton/tests/steel/test_kernels.py:102-106]().

**Sources:** [newton/tests/steel/test_kernels.py:60-145](), [newton/tests/steel/test_limits_drives.py:17-31]()

---

## 3. Sparse Mass Matrix and Sparse PGS Modules

For complex multi-branch articulations (e.g., humanoid robots like ants or humanoids), `SolverSteel` switches to sparse factorization pathways managed by `_SparseMassMatrixPlan` [newton/tests/steel/test_determinism.py:78-85]().

- **`crba_fill_par_dof`**: Computes the Composite Rigid Body Algorithm (CRBA) mass matrix $H$ in parallel across degrees of freedom, guaranteeing bitwise-identical and symmetric mass matrices across launches [newton/tests/steel/test_determinism.py:27-28, 88-125]().
- **`solve_sparse_mass_matrix`**: Solves linear systems against sparse mass factors without incurring dense factorization overhead [newton/tests/steel/test_sparse.py:44-48]().
- **`_get_pgs_solve_sparse_kernel`**: Executes sparse Gauss-Seidel iterations over independent contact groups and articulation nodes [newton/tests/steel/test_sparse.py:32-50]().

```mermaid
graph TD
    CRBA["crba_fill_par_dof"] -->|Builds| MassMatrix["Sparse Mass Matrix H"]
    MassMatrix -->|Factorization| SparsePlan["_SparseMassMatrixPlan"]
    SparsePlan -->|Solves| SparseSolve["solve_sparse_mass_matrix"]
    SparseSolve -->|Inputs| SparsePGS["_get_pgs_solve_sparse_kernel"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Sparse mass matrix construction and sparse PGS solve pipeline.*

**Sources:** [newton/tests/steel/test_determinism.py:27-125](), [newton/tests/steel/test_sparse.py:32-50]()

---

## 4. Propagation and Colored Contact Responses

When configured with `articulated_contact_response="propagation"` or `"propagation_colored"`, contacts are solved as body-space rows derived from articulated-body inertia factorizations [changelog/+steel-4d1f7c62.added.8.md:1]().

- **`propagation`**: Computes per-iteration tree walks to update effective masses and responses dynamically [changelog/+steel-4d1f7c62.added.8.md:1]().
- **`propagation_colored`**: Batches contacts into independent color groups that share no bodies, enabling parallel sweeps without race conditions [changelog/+steel-4d1f7c62.added.8.md:1]().
- **Color Ordering & Staging**: Supports `propagation_color_order="longest_first"` to optimize sweeps where one body carries many contacts with differing row counts [changelog/+steel-colored-longest-first-dbfd8957.added.md:1](), and `propagation_same_articulation_rows=True` for handling contacts between two links of the same articulation [changelog/+steel-colored-same-articulation-5e2b9c41.added.1]().

**Sources:** [newton/tests/steel/test_propagation.py:15-30](), [changelog/+steel-4d1f7c62.added.8.md:1](), [changelog/+steel-colored-same-articulation-5e2b9c41.added.1](), [changelog/+steel-colored-longest-first-dbfd8957.added.1]()

---

## 5. Parent Wrenches and Impulse Accumulation

To support observables such as `BODY_PARENT_F`, `SolverSteel` tracks internal joint wrenches and spatial forces transmitted across kinematic hierarchies [newton/tests/steel/test_parent_wrench.py:4-16]().

- **`accumulate_connect_wrenches_from_impulses`**: Gathers solved constraint impulses and projects them back onto parent and child bodies [newton/tests/steel/test_parent_wrench.py:13-16]().
- **`populate_connect_J_for_size`**: Builds connection Jacobians mapped against body-space parent frames [newton/tests/steel/test_parent_wrench.py:13-16]().

**Sources:** [newton/tests/steel/test_parent_wrench.py:1-28]()

---

## 6. Run-to-Run Determinism

`SolverSteel` provides rigorous bitwise determinism guarantees when executed under Warp's `wp.DeterministicMode.RUN_TO_RUN` mode [newton/tests/steel/test_determinism.py:33]().

- **Batch Invariance**: Operations such as `crba_fill_par_dof` and row allocation kernels ensure that results do not vary across thread-block schedules or launch counts [newton/tests/steel/test_determinism.py:88-125]().
- **Overflow Handling**: Constraint capacity overflows and dropped rows are managed deterministically across batch worlds without introducing non-reproducible race conditions [newton/tests/steel/test_determinism.py:48-50]().

**Sources:** [newton/tests/steel/test_determinism.py:1-86]()

---

# Page: Steel Friction, Patches, and Contact Torsion

# Steel Friction, Patches, and Contact Torsion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-anchor-slip-60b6bc9a.fixed.md
- changelog/+steel-colored-friction-mode-6b2d91e4.added.md
- changelog/+steel-coulomb-newton-cone-9d4b27e1.fixed.md
- changelog/+steel-coupled-friction-regularization-3c8e51a7.fixed.md
- changelog/+steel-frozen-pair-carry-3f1d6a2e.fixed.md
- changelog/+steel-joint-friction-load-2f382936.added.md
- changelog/+steel-mfgs-friction-pair-sweep-5b2e8c14.changed.md
- changelog/5062.fixed.md
- newton/_src/solvers/steel/friction.py
- newton/_src/solvers/steel/friction_patches.py
- newton/tests/steel/test_friction.py

</details>



This page documents the friction and contact torsion subsystems in `SolverSteel`, covering Coulomb friction modes, solver-owned persistent friction patches and anchors, joint friction load modeling, and the experimental contact torsion (spin friction) features.

---

## 1. Friction Modes and Coupled Tangent Solvers

`SolverSteel` supports multiple friction modes that determine how normal and tangential forces are coupled during constraint resolution. The default mode (`"fixed_normal"`) treats normal impulses independently from tangential friction bounds during individual constraint evaluations, whereas advanced modes like `friction_mode="coulomb_newton"` couple normal and tangential updates across iterations [changelog/5062.fixed.md:1]().

The core solver relies on specialized Warp functions and CUDA snippets to evaluate the 2x2 friction quadratic on the Coulomb disk:
- `friction_pair_candidate()`: A Warp function that minimizes the two-tangent quadratic of a contact on the Coulomb disk for CPU and general kernels [newton/_src/solvers/steel/friction.py:29-43]().
- `FRICTION_PAIR_CUDA`: A native CUDA inline snippet spliced directly into Gauss-Seidel kernels to perform the exact same bounded solve with minimal register overhead [newton/_src/solvers/steel/friction.py:140-149]().

```mermaid
graph TD
    A["FrictionInputEval"] --> B["contact_tangent_basis"]
    B --> C{"SolveMode"}
    C -->|FixedNormal| D["FixedNormalSolve"]
    C -->|CoulombNewton| E["friction_pair_candidate"]
    E --> F["FRICTION_PAIR_CUDA"]
    D --> G["PGSConstraintUpdate"]
    E --> G
    F --> G

    sub_sources["Sources: newton/_src/solvers/steel/friction.py"]
```
Sources: [newton/_src/solvers/steel/friction.py:18-149]()

In `friction_mode="coulomb_newton"`, finite root searches are bounded to prevent tensile contact responses, and normal impulses are explicitly clamped at zero on matrix-free and colored propagation solves [changelog/5062.fixed.md:1](). Furthermore, `contact_regularization > 0` is restricted under non-fixed normal modes to prevent inconsistent coupled regularization [changelog/+steel-coupled-friction-regularization-3c8e51a7.fixed.md:1]().

---

## 2. Persistent Friction Patches and Anchors

Collision pipelines often generate redundant contact points across flat footprints or triangle mesh seams. `SolverSteel` implements solver-owned friction regions (`friction_patches.py`) that are independent of individual collision contact identities [newton/_src/solvers/steel/friction_patches.py:4-30](). 

### Key Structures and Data Flow
- `FrictionPatches`: Per-contact view structure containing weights, next pointers, world points, and phase vectors [newton/_src/solvers/steel/friction_patches.py:46-56]().
- `_PatchFrame`: Internal tracking buffers storing keys, indices, normals, displacements, materials, and anchor cache slots across frames [newton/_src/solvers/steel/friction_patches.py:58-93]().
- `_prepare()`: Warp kernel that initializes patch metadata, filters eligible contacts based on gap limits, and assigns body keys [newton/_src/solvers/steel/friction_patches.py:111-190]().

Each compatible region selects up to two friction locations (anchors) situated at the footprint's axial extremes along its principal axis. Tangential displacements and impulses persist across frames using the pose increment's $\text{SE}(3)$ logarithm [newton/_src/solvers/steel/friction_patches.py:18-23]().

```mermaid
graph TD
    A["CollisionPipelineContacts"] --> B["_prepare"]
    B --> C["_PatchFrameAllocation"]
    C --> D["FrictionPatchesStructure"]
    D --> E["link_patch_rows"]
    E --> F["seed_patch_impulses"]
    F --> G["finish_patch_impulses"]

    sub_sources["Sources: newton/_src/solvers/steel/friction_patches.py"]
```
Sources: [newton/_src/solvers/steel/friction_patches.py:16-21](), [newton/_src/solvers/steel/friction_patches.py:46-190]()

Users can configure anchor correction strength via `friction_anchor_beta` (e.g., setting it to `0.0` explicitly opts out of anchor states, keeping friction rows velocity-only) [newton/tests/steel/test_friction.py:158-163]().

---

## 3. Joint Friction Load Subsystem

`SolverSteel` introduces an experimental joint DOF attribute: `steel:joint_friction_load_coefficient` [changelog/+steel-joint-friction-load-2f382936.added.md:1](). 

When specified, this coefficient grows a joint's friction dynamically in proportion to the mechanical load transmitted across the joint. The underlying load term is constructed only when a positive coefficient is assigned during model building, avoiding overhead for unladen joints.

Sources: [changelog/+steel-joint-friction-load-2f382936.added.md:1]()

---

## 4. Experimental Contact Torsion (Spin Friction)

To model rotational resistance around the contact normal (spin friction), `SolverSteel` includes an experimental contact torsion subsystem. Torsion bounds are proportional to the normal impulse and an effective torsion radius configured via test fixtures and model descriptors (`set_torsion_radius`) [newton/tests/steel/_fixtures.py:43-44](). 

Torsion constraint rows are integrated directly into the matrix-free and Gauss-Seidel friction pair routines, coupling spin resistance alongside linear Coulomb sliding limits.

```mermaid
graph TD
    A["ModelBuilderShapes"] --> B["set_torsion_radius"]
    B --> C["SolverSteelMatrixFree"]
    C --> D["FRICTION_PAIR_CUDA"]
    D --> E["TorsionRowIntegration"]

    sub_sources["Sources: newton/tests/steel/_fixtures.py, newton/_src/solvers/steel/friction.py"]
```
Sources: [newton/tests/steel/_fixtures.py:43-44](), [newton/_src/solvers/steel/friction.py:140-149]()

---

# Page: Steel Contact Compliance and Capacity Management

# Steel Contact Compliance and Capacity Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-4d1f7c62.added.5.md
- changelog/+steel-colored-contact-compliance-3f8a62c1.added.md
- changelog/+steel-constraint-status-snapshot-2a7c9e41.added.md
- changelog/+steel-mfgs-dense-row-latency-9c4d1e72.changed.md
- changelog/+steel-mfgs-row-phase-0827dad1.changed.md
- changelog/+steel-propagation-constraint-max-6b1e2d47.added.md
- changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md
- changelog/5063.fixed.md
- newton/_src/solvers/steel/contact_compliance.py
- newton/_src/solvers/steel/contact_torsion.py
- newton/tests/steel/test_capacity.py
- newton/tests/steel/test_compliance.py
- newton/tests/steel/test_contact_reduction.py
- newton/tests/steel/test_contacts.py

</details>



This page documents the implicit compliant contact mechanics, restitution rules, constraint row capacity management, watermarks, error and overflow latches, and contact reduction workflows within Newton's reduced-coordinate articulated rigid-body solver, `SolverSteel`.

---

## 1. Implicit Compliant Contacts and Material Coefficients

`SolverSteel` supports implicit unilateral compliant contacts, transforming rigid complementarity conditions into softened material interactions using constraint force mixing (CFM) parameters. For signed separation $\phi$, separating velocity $u$, and impulse $\lambda$, the contact force law is expressed as:

$$F = \max(0, -k \phi_{\text{next}} - c u_{\text{next}})$$

The compliance compliance scalar $\gamma$ (inverse effective stiffness/mass term) and velocity bias are defined as:

$$\gamma = \frac{1}{h(h k + c)}, \quad \text{bias} = \frac{k\phi}{h k + c}$$

where $h$ is the time step (`dt`), $k$ is the contact stiffness $[N/m]$, and $c$ is the damping coefficient $[N \cdot s/m]$. During Gauss-Seidel sweeps, the term $\gamma \lambda$ is added directly to the compliant normal residuals, enabling fully graph-capturable execution.

Hydroelastic contact stiffness values are area- and pressure-weighted $[N/m]$ rather than bulk stiffness values $[N/m^3]$. Friction weighting is applied once to the existing pair coefficient, bounding the friction cone by the compliant normal impulse.

```mermaid
graph TD
    subcode["Code Entity Space"]
        A["newton.solvers.SolverSteel"] --> B["newton._src.solvers.steel.contact_compliance.start_step"]
        B --> C["newton._src.solvers.steel.contact_compliance.ComplianceBuffers"]
        C --> D["newton._src.solvers.steel.kernels.prepare_world_contact_rows"]
    end
    subnl["Natural Language Space"]
        E["Host Input Validation"] --> F["Compute gamma and bias"]
        F --> G["Kernel Sweep with residual += gamma * lambda"]
    end
    A -.-> E
    C -.-> F
    D -.-> G
```

Sources:
- `newton/_src/solvers/steel/contact_compliance.py:4-18`
- `newton/_src/solvers/steel/contact_compliance.py:68-93`
- `newton/tests/steel/test_compliance.py:71-114`

---

## 2. Restitution Handling and Constraints

When contact compliance is enabled (`contact_compliance=True`), strict verification configurations require shape restitution to be zero. Non-zero restitution introduces explicit bounce velocities that conflict with the implicit dashpot/spring formulation unless explicitly managed. 

If restitution is non-zero under strict compliance configurations, `contact_compliance` routines raise a `ValueError` with error code `_RESTITUTION`.

```mermaid
graph TD
    subcode["Code Entity Space"]
        H["newton._src.solvers.steel.contact_compliance.validate_configuration"] --> I["newton._src.solvers.steel.contact_compliance._RESTITUTION"]
    end
    subnl["Natural Language Space"]
        J["Check Shape Restitution"] --> K["Reject Non-Zero Restitution for Compliant Rows"]
    end
    H -.-> J
    I -.-> K
```

Sources:
- `newton/_src/solvers/steel/contact_compliance.py:48-65`
- `newton/_src/solvers/steel/contact_compliance.py:95-111`

---

## 3. Constraint Row Capacities and Allocation Limits

`SolverSteel` bounds the maximum number of constraint rows across different families to pre-allocate device buffers and ensure safe kernel execution without dynamic memory allocation during stepping. 

The primary capacity limits configured via constructor arguments include:
- `articulation_constraint_max`: Bounds internal joint and articulated contact rows.
- `free_body_constraint_max`: Bounds unarticulated free-body and floating contact rows.
- `propagation_constraint_max`: Sizes the propagation row family independently when using `"propagation"` or `"propagation_colored"` contact responses.

If an allocation exceeds these boundaries during collision processing, the solver flags a constraint row overflow.

```mermaid
graph TD
    subcode["Code Entity Space"]
        L["newton.solvers.SolverSteel.__init__"] --> M["newton._src.solvers.steel.kernels.allocate_world_contact_slots"]
        M --> N["newton.tests.steel.test_capacity.test_capacity_failure_is_observable"]
    end
    subnl["Natural Language Space"]
        O["Configure Row Maximums"] --> P["Allocate Contact Slots per World"]
        P --> Q["Detect Overflow and Flag World-Local Errors"]
    end
    L -.-> O
    M -.-> P
    N -.-> Q
```

Sources:
- `newton/tests/steel/test_capacity.py:32-76`
- `newton/tests/steel/test_capacity.py:82-120`
- `changelog/+steel-propagation-constraint-max-6b1e2d47.added.md`

---

## 4. Watermarks and Capacity Monitoring

The solver monitors peak constraint row consumption via watermark inspection utilities. The method `SolverSteel.constraint_row_watermarks()` retrieves historical peak usage for each constraint family.

**CUDA Graph Capture Restriction:** Calling `constraint_row_watermarks()` or inspecting properties like `SolverSteel.compliance_contact_count` and `SolverSteel.compliance_skipped_contact_count` during CUDA graph capture with `row_watermark=True` or `contact_compliance=True` raises a `RuntimeError`. These functions perform synchronous device-to-host reads, which invalidate active CUDA graph captures.

Sources:
- `changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md`
- `changelog/5063.fixed.md`

---

## 5. Overflow Latches and Error Reporting

`SolverSteel` utilizes device-side status codes to record validation and capacity errors asynchronously during Warp kernel execution. 

### Status Codes and Error Mapping
Status codes are tracked via an integer array where code values correspond to specific failure modes:
- `_INPUT_OVERFLOW`: Contact input exceeds maximum limits.
- `_ROW_OVERFLOW`: Solver row allocations exceeded.
- `_RESTITUTION`: Restitution violation under compliance mode.
- `_INVALID_STIFFNESS`: Non-finite or negative contact stiffness.
- `_UNMAPPED` / `_BEYOWN_ROWS`: Routing failures for compliant contacts.

### Verification APIs
- `SolverSteel.check_constraint_capacity()`: Inspects latched device errors on the host and raises appropriate exceptions (`RuntimeError` or `ValueError`).
- `SolverSteel.snapshot_constraint_status()`: Snapshots the current constraint status enqueued at a specific point in execution, allowing deferred checks without waiting for subsequent steps.
- `SolverSteel.reset(state)`: Clears latched error flags and re-initializes solver states.

```mermaid
graph TD
    subcode["Code Entity Space"]
        R["newton.solvers.SolverSteel.step"] --> S["newton._src.solvers.steel.contact_compliance._STATUS_CODES"]
        S --> T["newton.solvers.SolverSteel.check_constraint_capacity"]
        T --> U["newton.solvers.SolverSteel.snapshot_constraint_status"]
    end
    subnl["Natural Language Space"]
        V["Execute Warp Kernels"] --> W["Latch Status Codes on Device Buffer"]
        W --> X["Host Check and Exception Raising"]
        X --> Y["Snapshot Status & Reset Handling"]
    end
    R -.-> V
    S -.-> W
    T -.-> X
    U -.-> Y
```

Sources:
- `newton/_src/solvers/steel/contact_compliance.py:30-65`
- `newton/tests/steel/test_capacity.py:121-144`
- `changelog/+steel-constraint-status-snapshot-2a7c9e41.added.md`

---

## 6. Contact Reduction and Hydroelastic Integration

Contact generation relies on integration with the `CollisionPipeline` and hydroelastic configuration structures (`HydroelasticSDF.Config`). 

When `reduce_contacts=True`, contact reduction algorithms (such as moment matching and anchor contact generation) reduce redundant contact witnesses while preserving contact wrenches. `SolverSteel` consumes these reduced contacts, mapping stiffness, damping, and friction arrays directly into compliant constraint rows.

Sources:
- `newton/tests/steel/test_compliance.py:71-93`
- `newton/tests/steel/test_contact_reduction.py`

---

# Page: Steel Sleeping and Wake Propagation

# Steel Sleeping and Wake Propagation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-colored-sleeping-7c2e4a91.added.md
- changelog/+steel-colored-sleeping-mask-5b81e0c2.changed.md
- changelog/+steel-masked-reset-sleep-history-7e13dc03.fixed.md
- changelog/+steel-mesh-surface-velocity-3f1c9a2e.added.md
- newton/_src/solvers/steel/sleeping.py
- newton/tests/steel/test_sleeping.py

</details>



This page documents the experimental passive-island sleeping and wake propagation subsystem implemented in `SolverSteel` [newton/_src/solvers/steel/sleeping.py](). It covers passive island clustering using union-find, quiet time thresholds, vetoes, support detection, frozen body handling, and wake propagation APIs.

---

## Purpose and Scope

The `SolverSteel` sleeping subsystem allows static or quiescent collections of articulated rigid bodies and shapes to "sleep," bypassing expensive articulated dynamics, constraint solves, and integration steps. The system uses a passive-island approach where interacting bodies form clusters. When all bodies in an island remain below linear and angular velocity thresholds for a configured quiet time, the island freezes. Waking is driven by external forces, contacts, joint limits, or non-finite inputs, propagating through islands via collision and joint topology.

---

## Sleep State Management and Configuration

Sleeping is managed via the `_SleepState` class [newton/_src/solvers/steel/sleeping.py](). It is initialized when `enable_sleeping=True` is passed to `SolverSteel`.

### Configuration Requirements and Guards
The sleeping subsystem enforces strict requirements on the simulation model and solver configuration. Attempting to mix sleeping with incompatible options raises a `ValueError` [newton/_src/solvers/steel/sleeping.py:25-31]:
* Requires a rigid, non-differentiable model (`model.requires_grad == False` and `particle_count == 0`).
* Disallows warm-starting (`contact_warmstart == False`) and velocity-only iterations (`velocity_iterations == 0`).
* Requires at least one articulation (`articulation_count > 0`).

---

## Union-Find Island Clustering and Quiet Time

Islands are clustered dynamically based on articulation connectivity, joint structures, and active frictional/rigid contacts. 

```
+-----------------------------------------------------------------+
|                      Model & Contact Pipeline                   |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|             _SleepState (newton/_src/solvers/steel/sleeping.py) |
|  - Check velocity thresholds (linear_threshold, angular)        |
|  - Track quiet_age & step_asleep per articulation               |
+-----------------------------------------------------------------+
                                 |
                                 v
+-----------------------------------------------------------------+
|                     Union-Find Clustering                       |
|  - Cluster articulated trees into islands                       |
|  - Evaluate root_ready, root_veto, and root_supported           |
+-----------------------------------------------------------------+
                                 |
         +-----------------------+-----------------------+
         | (All quiet & supported)                       | (Awake / Vetoed)
         v                                               v
+-----------------------------+         +-----------------------------+
|    Freeze Island (Sleep)    |         |     Run Full Dynamics       |
|  - Skip dynamics & solvers  |         |  - Propagate wakes          |
|  - Cache parent wrenches    |         |  - Update body_awake flags  |
+-----------------------------+         +-----------------------------+
```

Sources: `newton/_src/solvers/steel/sleeping.py`

### Quiet Time and Thresholds
Each articulation maintains a `quiet_age` timer [newton/_src/solvers/steel/sleeping.py:57]. If an articulation's velocities remain below `sleep_linear_threshold` and `sleep_angular_threshold`, its quiet age increments. Once `quiet_age >= sleep_quiet_time`, the articulation becomes a candidate for sleeping.

---

## Support Detection, Vetoes, and Frozen Bodies

An island cannot sleep freely in mid-air unless anchored or properly supported.
* **Support Detection**: `root_supported` tracks whether an island is grounded or anchored to the world, preventing floating objects from falsely falling asleep in free flight (`test_free_flight_cannot_sleep`) [newton/tests/steel/test_sleeping.py:122-128].
* **Vetoes**: External forces, non-finite inputs (like `NaN` forces tested in `test_nonfinite_force_wakes_and_propagates`) [newton/tests/steel/test_sleeping.py:95-106], or sudden constraint violations issue a veto (`root_veto`), forcing the island to wake up immediately.
* **Frozen Bodies**: When an articulation or island sleeps, its transforms and wrenches are frozen. `SolverSteel` maintains parent wrench histories (`parent_wrenches`, `last_parent_wrenches`) to feed consistent reaction forces back into resting contacts without recomputing full articulated dynamics.

---

## Wake APIs and Observables

The sleeping state exposes observables to monitor and query body/island wake states.

### Observable Kinds
* `SolverSteel.ObservableKind.BODY_AWAKE`: Returns a boolean Warp/NumPy array of shape `(body_count,)` indicating whether each rigid body is currently awake (`test_separated_boxes_sleep_and_force_wakes_one`) [newton/tests/steel/test_sleeping.py:70-93].

### Wake Propagation Triggers
Bodies or islands can be forced awake through several mechanisms:
1. **External Force Application**: Assigning non-zero external forces (`body_f`) to a sleeping body immediately marks its island awake on the subsequent step.
2. **Solver Reset**: Calling `solver.reset(state)` resets all asleep counters and awakens all islands (`test_reset_and_gravity_change_wake`) [newton/tests/steel/test_sleeping.py:108-120].
3. **Gravity or Model Changes**: Modifying model properties via `notify_model_changed(ModelFlags.MODEL_PROPERTIES)` triggers a global wake propagation.

---

## Summary of Test Coverage

The sleeping behavior is validated under `newton/tests/steel/test_sleeping.py`, covering:
* Disabling sleeping and verifying absence of sleep allocations (`test_disabled_allocates_no_state`) [newton/tests/steel/test_sleeping.py:61-68].
* Independent box sleeping and targeted waking (`test_separated_boxes_sleep_and_force_wakes_one`) [newton/tests/steel/test_sleeping.py:70-93].
* Handling non-finite forces (`test_nonfinite_force_wakes_and_propagates`) [newton/tests/steel/test_sleeping.py:95-106].
* Gravity changes and resets (`test_reset_and_gravity_change_wake`) [newton/tests/steel/test_sleeping.py:108-120].
* Free flight restrictions (`test_free_flight_cannot_sleep`) [newton/tests/steel/test_sleeping.py:122-128].
* Configuration error guards (`test_invalid_options`) [newton/tests/steel/test_sleeping.py:130-148].

Sources: `newton/tests/steel/test_sleeping.py`, `newton/_src/solvers/steel/sleeping.py`

---

# Page: Collision Detection and Contact Handling

# Collision Detection and Contact Handling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv/benchmarks/simulation/bench_contacts.py
- changelog/+collision-dispatch-3c8017e2.fixed.md
- changelog/+mujoco-contact-conversion-6e73b104.fixed.md
- changelog/+plane-convex-query-5a9c37e2.changed.md
- newton/_src/geometry/broad_phase_nxn.py
- newton/_src/geometry/broad_phase_sap.py
- newton/_src/geometry/collision_convex.py
- newton/_src/geometry/collision_core.py
- newton/_src/geometry/contact_match.py
- newton/_src/sim/collide.py
- newton/_src/sim/shape_contact_pairs.py
- newton/tests/test_collision_pipeline.py
- newton/tests/test_shape_contact_pairs.py

</details>



## Purpose and Scope

This document provides a high-level overview of Newton's GPU-accelerated collision detection and contact handling system (`CollisionPipeline`) [newton/_src/sim/collide.py:44](). The collision pipeline is responsible for culling non-overlapping geometry pairs, computing narrow-phase contact geometry, reducing raw samples, and formatting contact descriptors for downstream physics solvers.

As a parent page, this section introduces the core architectural components. For deep technical details, refer to the following child pages:
- **Broad Phase and Convex Collision Algorithms**: [Broad Phase and Convex Collision Algorithms](#2.4.1) — covers SAP/NxN broad phase, GJK/MPR simplex solvers, support functions, and primitive routines.
- **Contact Reduction and Matching**: [Contact Reduction and Matching](#2.4.2) — covers contact sorting, global/hydroelastic contact reduction, contact matching with provenance, and the `Contacts` data structure.
- **SDF and Heightfield Collision**: [SDF and Heightfield Collision](#2.4.3) — covers signed distance field construction, SDF contacts, and heightfield/particle queries.

---

## Collision Pipeline Architecture

The collision pipeline coordinates the flow of collision data from world transforms down to solver-ready contact buffers [newton/_src/sim/collide.py:44](). 

Diagram: Collision Pipeline Architecture and Code Mapping
```mermaid
graph TD
    subgraph "Collision Pipeline Architecture"
        Model["Model<br/>newton/_src/sim/model.py"] --> BP["BroadPhaseSAP / BroadPhaseAllPairs<br/>newton/_src/geometry/broad_phase_*.py"]
        BP --> NP["NarrowPhase<br/>newton/_src/geometry/narrow_phase.py"]
        NP --> CR["GlobalContactReducer<br/>newton/_src/geometry/contact_reduction_global.py"]
        CR --> Match["ContactMatcher<br/>newton/_src/geometry/contact_match.py"]
        Match --> Contacts["Contacts<br/>newton/_src/sim/contacts.py"]
    end

    style Model fill:none
    style BP fill:none
    style NP fill:none
    style CR fill:none
    style Match fill:none
    style Contacts fill:none
```
Sources: [newton/_src/sim/collide.py:44](), [newton/_src/geometry/broad_phase_sap.py:15](), [newton/_src/geometry/broad_phase_nxn.py:14](), [newton/_src/geometry/narrow_phase.py:38](), [newton/_src/geometry/contact_match.py:27](), [newton/_src/sim/contacts.py:54]()

---

## Broad Phase and Convex Collision

The broad phase quickly eliminates shape pairs whose Axis-Aligned Bounding Boxes (AABBs) do not overlap, feeding candidate pairs into the narrow phase.

- **Broad Phase Backends**: Newton provides `BroadPhaseSAP` (Sweep-and-Prune), `BroadPhaseAllPairs` ($O(N^2)$), and `BroadPhaseExplicit` (user-defined pair lists) [newton/_src/geometry/broad_phase_sap.py:15](), [newton/_src/geometry/broad_phase_nxn.py:4]().
- **Narrow Phase Primitives**: Analytic pairs bypass general convex solvers via optimized primitives in `_ANALYTIC_PRIMITIVE_PAIRS` [newton/_src/sim/collide.py:154]().
- **Convex Solvers**: General convex shapes utilize **MPR** (Minkowski Portal Refinement) for penetrations and **GJK** (Gilbert-Johnson-Keerthi) for separations [newton/_src/geometry/collision_convex.py:7-11]().

For detailed algorithms, support functions, and multicontact generation, see [Broad Phase and Convex Collision Algorithms](#2.4.1).

Sources: [newton/_src/geometry/broad_phase_sap.py:15](), [newton/_src/geometry/broad_phase_nxn.py:4](), [newton/_src/sim/collide.py:154](), [newton/_src/geometry/collision_convex.py:7-11]()

---

## Contact Reduction, Matching, and Data Structure

When complex geometry or dense meshes collide, thousands of raw contact candidates are generated. Newton manages these through a robust reduction and matching framework:

- **Contact Reduction**: The `GlobalContactReducer` clusters raw points into a bounded set using spatial extremes and voxel-based depth slots [newton/_src/geometry/contact_reduction_global.py:54]().
- **Contact Matching**: The `ContactMatcher` maintains frame-to-frame contact correspondences using binary search on sorted contact keys and atomic uniqueness claims [newton/_src/geometry/contact_match.py:27]().
- **Data Structure**: The `Contacts` class manages buffers for contact positions, normals, margins, and optional extended attributes [newton/_src/sim/contacts.py:54]().

Diagram: Contact Data Flow and Code Mapping
```mermaid
graph LR
    subgraph "Contact Data Flow"
        Raw["RawContacts"] --> Reducer["GlobalContactReducer<br/>newton/_src/geometry/contact_reduction_global.py"]
        Reducer --> Sorter["ContactSorter<br/>newton/_src/geometry/contact_sort.py"]
        Sorter --> Matcher["ContactMatcher<br/>newton/_src/geometry/contact_match.py"]
        Matcher --> Out["Contacts<br/>newton/_src/sim/contacts.py"]
    end

    style Raw fill:none
    style Reducer fill:none
    style Sorter fill:none
    style Matcher fill:none
    style Out fill:none
```
Sources: [newton/_src/geometry/contact_match.py:27](), [newton/_src/geometry/contact_sort.py:34](), [newton/_src/sim/contacts.py:54]()

For sorting strategies, reduction configurations, and matcher internals, see [Contact Reduction and Matching](#2.4.2).

---

## SDF and Heightfield Collision

For complex static or dynamic environments, polygon-by-polygon collision can become a bottleneck. Newton provides optimized volumetric and terrain representations:

- **Signed Distance Fields (SDF)**: Precomputed via mesh utilities, SDFs provide $O(1)$ distance queries and support high-fidelity **hydroelastic** pressure-field contacts [newton/_src/geometry/sdf_hydroelastic.py:39]().
- **Heightfields**: Specialized acceleration structures support large-scale terrain collision and ray queries [newton/_src/utils/heightfield.py:61]().
- **Soft and Particle Collisions**: Edge, face, and particle-based soft-rigid contact routines handle deformable interaction [newton/_src/sim/collide.py:40-41]().

For SDF generation scripts, Marching Cubes integration, and heightfield query parameters, see [SDF and Heightfield Collision](#2.4.3).

Sources: [newton/_src/geometry/sdf_hydroelastic.py:39](), [newton/_src/utils/heightfield.py:61](), [newton/_src/sim/collide.py:40-41]()

---

# Page: Broad Phase and Convex Collision Algorithms

# Broad Phase and Convex Collision Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+body-pair-contact-reduction-6c1d2e8a.added.md
- changelog/+small-hull-refinement-4bc239d1.fixed.md
- changelog/+triangle-box-ground-contact-3c7b1e92.fixed.md
- changelog/+vbd-edge-contact-reciprocity-63bf19a2.fixed.md
- docs/concepts/collisions.rst
- docs/concepts/determinism.rst
- newton/_src/geometry/contact_reduction_body_pairs.py
- newton/_src/geometry/contact_reduction_global.py
- newton/_src/geometry/narrow_phase.py
- newton/_src/geometry/penetration.py
- newton/_src/geometry/tri_mesh_collision.py
- newton/_src/sim/contacts.py
- newton/_src/solvers/coupled/solver_coupled.py
- newton/_src/solvers/featherstone/solver_featherstone.py
- newton/tests/test_collision_cloth.py
- newton/tests/test_convex_refinement_regressions.py
- newton/tests/test_coupled_solver.py

</details>



## Purpose and Scope

This page documents Newton's collision detection pipeline, focusing on broad phase spatial partitioning algorithms (Sweep-and-Prune and All-Pairs) and narrow phase convex and primitive collision solvers. It covers support mapping infrastructure, the Gilbert-Johnson-Keerthi (GJK) distance algorithm, Minkowski Portal Refinement (MPR), analytical penetration refinement, multi-contact manifold generation, and primitive collision routines.

Sources: `[newton/_src/geometry/narrow_phase.py:1-4303]()`, `[newton/_src/geometry/penetration.py:1-450]()`

---

## Broad Phase Collision Detection

Newton implements two primary broad phase algorithms to generate potential overlapping shape pairs: **Sweep and Prune (SAP)** for $O(N \log N)$ scaling in large scenes, and **All-Pairs (NxN)** for $O(N^2)$ evaluation in compact domains.

### Sweep and Prune (SAP) Implementation

The SAP broad phase projects shape Axis-Aligned Bounding Boxes (AABBs) onto a coordinate axis and maintains sorted intervals to detect overlaps efficiently `[newton/_src/geometry/broad_phase_sap.py:4-11]()`.

*   `_sap_project_aabb`: Projects lower and upper AABB bounds along a normalized direction vector, incorporating per-shape effective gaps and projected linear displacements over the collision update interval `[newton/_src/geometry/broad_phase_sap.py:47-80]()`.
*   `_sap_project_kernel`: GPU kernel that computes world-space projections for all shapes across batched simulation worlds `[newton/_src/geometry/broad_phase_sap.py:161-195]()`.
*   `_create_tile_sort_kernel`: Utilizes Warp shared memory tile primitives (`wp.tile_load`, `wp.tile_sort`, `wp.tile_store`) to perform fast in-place segmented sorting of projection keys within thread blocks `[newton/_src/geometry/broad_phase_sap.py:116-158]()`.
*   `binary_search_segment`: Searches sorted intervals to update overlap lists in logarithmic time `[newton/_src/geometry/broad_phase_sap.py:84-114]()`.

### All-Pairs (NxN) Implementation

The All-Pairs broad phase evaluates lower-triangular index combinations within each simulation world `[newton/_src/geometry/broad_phase_nxn.py:4-11]()`.

*   `_nxn_broadphase_kernel`: Maps global thread IDs to world-local index pairs using binary search over cumulative lower-triangular counts (`_find_world_and_local_id`) and lower-triangular index mapping (`_get_lower_triangular_indices`) `[newton/_src/geometry/broad_phase_nxn.py:77-162]()`.
*   `_nxn_broadphase_precomputed_pairs`: Evaluates collision checks against explicitly pre-computed shape pairs (`nxn_shape_pair`) `[newton/_src/geometry/broad_phase_nxn.py:31-74]()`.

### Common Filtering Infrastructure

Both broad phase algorithms share filtering utilities located in `broad_phase_common.py`:
*   `check_aabb_overlap_moving`: Tests moving AABB overlap with velocity extension `[newton/_src/geometry/broad_phase_common.py:23-23]()`.
*   `is_shape_pair_same_body_filtered`: Filters out shape pairs attached to the same rigid body `[newton/_src/geometry/broad_phase_common.py:26-26]()`.
*   `is_shape_pair_immovable_filtered`: Filters static-static or kinematic-kinematic pairs `[newton/_src/geometry/broad_phase_common.py:25-25]()`.
*   `write_pair`: Atomically appends valid candidate pairs to global output buffers `[newton/_src/geometry/broad_phase_common.py:30-30]()`.

### Broad Phase Code Entity Flow

Title: Broad Phase Execution Mapping to Code Entities

```mermaid
graph TD
  ModelGeom["Model Geometry Data"] --> SAPKernel["_sap_project_kernel"]
  ModelGeom --> NXNKernel["_nxn_broadphase_kernel"]
  SAPKernel --> SortKernel["_create_tile_sort_kernel"]
  SortKernel --> BinSearch["binary_search_segment"]
  NXNKernel --> FindWorld["_find_world_and_local_id"]
  FindWorld --> TriIndices["_get_lower_triangular_indices"]
  BinSearch --> OverlapCheck["check_aabb_overlap_moving"]
  TriIndices --> OverlapCheck
  OverlapCheck --> Filter["is_shape_pair_same_body_filtered"]
  Filter --> WritePair["write_pair"]
  WritePair --> OutputBuffer["candidate_pair Buffer"]
```
Sources: `[newton/_src/geometry/broad_phase_sap.py:47-195]()`, `[newton/_src/geometry/broad_phase_nxn.py:31-193]()`, `[newton/_src/geometry/broad_phase_common.py:1-32]()`

---

## Support Functions and Primitive Shapes

Convex collision algorithms (GJK and MPR) rely on support mapping functions that compute the furthest point of a convex shape in a given direction `[newton/_src/geometry/support_function.py:4-13]()`.

### Shape Descriptors

*   `GenericShapeData`: A minimal struct describing primitive geometries (BOX, SPHERE, CAPSULE, ELLIPSOID, CYLINDER, CONE, PLANE, TRIANGLE, CONVEX_MESH) with fields `shape_type`, `scale`, `auxiliary`, `center`, and `shape_index` `[newton/_src/geometry/support_function.py:108-132]()`.
*   `SupportMapDataProvider` and `AcceleratedSupportMapDataProvider`: Provide model-owned support acceleration structures, including octahedral lookup tables (`support_lut`) and adjacency lists (`support_neighbors`) for fast $O(1)$ seed lookup and edge-walking on convex meshes `[newton/_src/geometry/support_function.py:69-84]()`.

### Directional Support and Acceleration

*   `_octahedral_support_seed`: Maps support directions onto an octahedral parameterization to seed fast vertex lookups `[newton/_src/geometry/support_function.py:145-159]()`.
*   `_support_map_convex_mesh`: Performs accelerated edge-walking over mesh topology to locate precise support vertices `[newton/_src/geometry/support_function.py:162-183]()`.

Sources: `[newton/_src/geometry/support_function.py:1-183]()`

---

## Convex Collision Solvers: GJK, MPR, and Penetration Refinement

Newton uses a fused MPR and GJK collision approach (`collision_convex.py`) combined with dedicated analytical penetration routines (`penetration.py`) to handle both separating and penetrating convex pairs robustly `[newton/_src/geometry/collision_convex.py:4-14]()`, `[newton/_src/geometry/penetration.py:4-10]()`.

### GJK Simplex Solver

The Gilbert-Johnson-Keerthi algorithm computes the minimum distance between separated convex shapes by building a simplex (1-4 vertices) within the Minkowski difference $A - B$ `[newton/_src/geometry/simplex_solver.py:9-31]()`.

*   **Storage Convention (`Mat83f`)**: Simplex vertices are stored in an `(8, 3)` matrix where each vertex occupies two consecutive `vec3` slots: `v[2*i]` stores $B$ (point on shape B) and `v[2*i + 1]` stores $BtoA$ (vector $A - B$) `[newton/_src/geometry/simplex_solver.py:58-68]()`.
*   `closest_segment` / `closest_triangle`: Computes barycentric coordinates and projection sub-algorithms with degeneracy guards to locate the closest point on simplex edges and faces `[newton/_src/geometry/simplex_solver.py:102-186]()`.

### Minkowski Portal Refinement (MPR)

MPR computes penetration depth and witness points for overlapping shapes directly, eliminating the need for an expensive Expanding Polytope Algorithm (EPA) pass `[newton/_src/geometry/mpr.py:14-32]()`.

*   `create_support_map_function`: Builds Minkowski support mapping and geometric center functions `[newton/_src/geometry/mpr.py:59-160]()`.
*   `create_solve_mpr`: Factory function generating portal construction and refinement routines `[newton/_src/geometry/mpr.py:163-186]()`.

### Analytical Penetration and Refinement

For box-box, box-triangle, and box-hull combinations, `penetration.py` provides closed-form separating axis theorem (SAT) scans and certificate-based normal optimization:
*   `box_polyhedron_pair`: Identifies pairs requiring minimum-depth certificates `[newton/_src/geometry/penetration.py:28-41]()`.
*   `_box_box_depth`: Evaluates 15 candidate axes (face normals and edge cross products) to return the minimum penetration depth and direction for box pairs `[newton/_src/geometry/penetration.py:105-134]()`.
*   `_box_hull_partial`: Scans extreme vertex projections and hull facets in parallel across GPU threads to restore throughput for small convex hulls `[newton/_src/geometry/penetration.py:163-178]()`, `[changelog/+small-hull-refinement-4bc239d1.fixed.md:1]()`.

### Narrow Phase Code Entity Flow

Title: Narrow Phase Convex and Primitive Pipeline Mapping to Code Entities

```mermaid
graph TD
  PairData["ConvexPairQueryData"] --> Triage{"box_polyhedron_pair?"}
  Triage -->|Yes| BoxPenetration["_box_box_depth / _box_hull_partial"]
  Triage -->|No| MPR["create_solve_mpr"]
  MPR --> Overlap{"Shapes Overlapping?"}
  Overlap -->|Yes| PenetrationResult["Extract Depth & Normal"]
  Overlap -->|No| GJK["solve_gjk"]
  GJK --> DistanceResult["Extract Witness & Distance"]
  BoxPenetration --> Manifold["create_build_manifold"]
  PenetrationResult --> Manifold
  DistanceResult --> Manifold
  Manifold --> Writer["ContactWriterData"]
```
Sources: `[newton/_src/geometry/narrow_phase.py:142-186]()`, `[newton/_src/geometry/penetration.py:28-178]()`, `[newton/_src/geometry/mpr.py:1-186]()`, `[changelog/+small-hull-refinement-4bc239d1.fixed.md:1]()`

---

## Multicontact Manifold Generation

When convex shapes collide, generating multiple contact points is crucial for numerical stability in stacking and rolling simulations.

*   `multicontact.py` implements polygon clipping and manifold construction algorithms translated from Jitter Physics 2 `[newton/_src/geometry/multicontact.py:4-15]()`.
*   `signed_area`: Computes twice the signed area of triangle projections to test point-in-polygon orientations robustly `[newton/_src/geometry/multicontact.py:63-84]()`.
*   `ray_plane_intersection`: Computes ray-plane intersections for contact clipping `[newton/_src/geometry/multicontact.py:88-115]()`.
*   `IncrementalPlaneTracker`: Tracks the largest area quadrilateral or triangle across incoming contact points to define stable contact manifolds `[newton/_src/geometry/multicontact.py:134-164]()`.

Sources: `[newton/_src/geometry/multicontact.py:1-164]()`

---

## Primitive Collision Routines

For standard analytical primitives, Newton provides dedicated, highly optimized closed-form collision routines in `collision_primitive.py` `[newton/_src/geometry/collision_primitive.py:14-25]()`.

| Routine Function | Description | Return Signature |
| :--- | :--- | :--- |
| `collide_plane_sphere` | Half-space plane vs. sphere collision | `tuple[float, wp.vec3]` |
| `collide_sphere_sphere` | Sphere vs. sphere analytical distance and normal | `tuple[float, wp.vec3, wp.vec3]` |
| `collide_sphere_capsule` | Sphere vs. capsule segment distance calculation | `tuple[float, wp.vec3, wp.vec3]` |
| `collide_capsule_capsule` | Segment-segment closest points for capsules | `tuple[wp.vec2, wp.types.matrix((2, 3), wp.float32), wp.vec3]` |

Conventions:
*   **Normal**: Points from the first geometry into the second geometry (unit length) `[newton/_src/geometry/collision_primitive.py:17-17]`.
*   **Position**: Midpoint between the two contacting surfaces `[newton/_src/geometry/collision_primitive.py:18-18]`.
*   **Distance**: Negative for penetration, positive for separation, zero for touching `[newton/_src/geometry/collision_primitive.py:19-19]`.

Sources: `[newton/_src/geometry/collision_primitive.py:1-201]()`

---

# Page: Contact Reduction and Matching

# Contact Routing and Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+contact-normal-bins-7b1e9c42.fixed.md
- newton/_src/geometry/contact_reduction.py
- newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py
- newton/tests/test_contact_matching.py
- newton/tests/test_contact_reduction.py
- newton/tests/test_contact_reduction_body_pairs.py

</details>



This page documents Newton's collision post-processing systems: contact sorting (`[newton/_src/geometry/contact_sort.py]()`), global, body-pair, and hydroelastic contact reduction (`[newton/_src/geometry/contact_reduction.py]()`, `[newton/_src/geometry/contact_reduction_global.py]()`, `[newton/_src/geometry/contact_reduction_body_pairs.py]()`), contact matching with provenance (`[newton/_src/geometry/contact_match.py]()`), and the core `Contacts` data structure (`[newton/_src/sim/contacts.py:118-184]()`). These components distill large raw contact candidate sets from narrowphase, SDF, and hydroelastic queries into a stable, fixed-capacity set of constraint rows consumed by physics solvers.

Sources: `[newton/_src/geometry/contact_sort.py]()`, `[newton/_src/geometry/contact_reduction.py]()`, `[newton/_src/geometry/contact_reduction_global.py]()`, `[newton/_src/geometry/contact_reduction_body_pairs.py]`, `[newton/_src/geometry/contact_match.py]()`, `[newton/_src/sim/contacts.py:118-184]()`

---

## 1. Contact Sorting and Key Generation

Raw contact candidates generated across broadphase and narrowphase passes are unsorted and may exceed solver capacity. To ensure deterministic constraint processing and prioritize deepest or most stable contacts, Newton uses `ContactSorter` (`[newton/_src/geometry/contact_sort.py]()`) combined with bit-packed sort keys (`[newton/_src/geometry/contact_data.py:17-24]()`).

Sort keys pack shape indices, sub-keys, and flags into a 64-bit integer (`wp.int64`) via `make_contact_sort_key_with_bits` (`[newton/_src/geometry/contact_data.py:22-178]()`). This enables parallel radix sorting of contact buffers on the GPU prior to reduction and export, guaranteeing identical relative ordering across frames for stable scenes (`[newton/tests/test_contact_matching.py:99-127]()`).

```mermaid
flowchart TD
    Raw["RawContactCandidates"] --> Pack["make_contact_sort_key_with_bits\n(newton/_src/geometry/contact_data.py)"]
    Pack --> Sort["ContactSorter\n(newton/_src/geometry/contact_sort.py)"]
    Sort --> Reducer["ContactReductionStage\n(Global / BodyPair / Hydroelastic)"]
    
    subgraph CodeSpace ["Code Entity Space"]
      Pack
      Sort
      Reducer
    end

    Sources: newton/_src/geometry/contact_data.py, newton/_src/geometry/contact_sort.py, newton/tests/test_contact_matching.py
```

Sources: `[newton/_src/geometry/contact_data.py]`, `[newton/_src/geometry/contact_sort.py]`, `[newton/tests/test_contact_matching.py]`

---

## 2. Global, Body-Pair, and Hydroelastic Contact Reduction

Mesh-mesh SDF collisions, multi-shape compound colliders (such as multi-cylinder robot feet), and hydroelastic pressure field sampling generate thousands of raw candidate contacts per shape or body pair. Newton employs a multi-strategy reduction pipeline to prune redundant points while preserving contact patch geometry (stability against rolling and torsion).

### Reduction Strategies
As detailed in `[newton/_src/geometry/contact_reduction_global.py:4-51]()` and `[newton/_src/geometry/contact_reduction.py]()`, reduction operates across three distinct slot classes per normal bin (polyhedron face configured via `NORMAL_BINNING_POLYHEDRON`, default `icosahedron` with 20 bins `[newton/_src/geometry/contact_reduction.py:74-97]()`):
1. **Spatial Extreme Slots** (`NUM_SPATIAL_DIRECTIONS` per normal bin): Finds extreme points along evenly-spaced 2D scan directions on each face plane to capture support polygon boundaries (`[newton/_src/geometry/contact_reduction.py:30-41]()`). Gated by penetration depth thresholds (`[newton/_src/geometry/contact_reduction_global.py:97]()`).
2. **Per-Bin Max-Depth Slots** (1 per normal bin): Tracks the deepest contact unconditionally per normal bin, preventing deeply penetrating contacts from being dropped (`[newton/_src/geometry/contact_reduction.py:38-42]()`).
3. **Voxel-Based Depth Slots** (`NUM_VOXEL_DEPTH_SLOTS` total per pair): Independently tracks deepest contacts in a virtual voxel grid across the shape region (`[newton/_src/geometry/contact_reduction.py:43-49]()`).

### Reducer Modules
- **`GlobalContactReducer`** (`[newton/_src/geometry/contact_reduction_global.py:54]()`): Uses a GPU hashtable-based tracking system keyed on `(shape_a, shape_b, bin_id)` to manage contacts globally across the GPU without block-level synchronization constraints.
- **`BodyPairReduction`** (`[newton/_src/geometry/contact_reduction_body_pairs.py:31]()`): Prunes multi-shape body pairs (e.g. feet with multiple primitive colliders generating redundant candidate points) down to representative patch supports (`[newton/tests/test_contact_reduction_body_pairs.py:4-21]()`).
- **`HydroelasticContactReduction`** (`[newton/_src/geometry/contact_reduction_hydroelastic.py:56]()`): Specifically tailored for hydroelastic contact patches extracted via Marching Cubes (`[newton/_src/geometry/sdf_hydroelastic.py]()`), using `HydroelasticReductionConfig` (`[newton/_src/geometry/contact_reduction_hydroelastic.py:57]()`) to bin pressure contributions and export stable manifold points.

```mermaid
flowchart LR
    Candidates["RawCandidatesAndVoxels"] --> GlobalRed["GlobalContactReducer\n(newton/_src/geometry/contact_reduction_global.py)"]
    Candidates --> BodyRed["BodyPairReduction\n(newton/_src/geometry/contact_reduction_body_pairs.py)"]
    Candidates --> HydroRed["HydroelasticContactReduction\n(newton/_src/geometry/contact_reduction_hydroelastic.py)"]
    GlobalRed --> Export["ExportReducedContacts\n(export_reduced_contacts_kernel)"]
    BodyRed --> Export
    HydroRed --> Export
    Export --> Final["ReducedContactsBuffer"]

    subgraph CodeSpace ["Code Entity Space"]
      GlobalRed
      BodyRed
      HydroRed
    end

    Sources: newton/_src/geometry/contact_reduction_global.py, newton/_src/geometry/contact_reduction_body_pairs.py, newton/_src/geometry/contact_reduction_hydroelastic.py, newton/_src/geometry/sdf_hydroelastic.py
```

Sources: `[newton/_src/geometry/contact_reduction.py]`, `[newton/_src/geometry/contact_reduction_global.py]`, `[newton/_src/geometry/contact_reduction_body_pairs.py]`, `[newton/_src/geometry/contact_reduction_hydroelastic.py]`, `[newton/_src/geometry/sdf_hydroelastic.py]`, `[newton/tests/test_contact_reduction.py]`, `[newton/tests/test_contact_reduction_body_pairs.py]`

---

## 3. Contact Matching with Provenance

To maintain temporal coherence across simulation substeps (essential for warm-starting friction, Baumgarte stabilization, and constraint solvers), Newton implements contact matching via `ContactMatcher` (`[newton/_src/geometry/contact_match.py:14]()`).

Contact matching tracks contact provenance by associating contacts generated in the current substep with persistent contact IDs or previous-frame slot indices (`[newton/tests/test_contact_matching.py:82-127]()`). When contact matching is enabled (`contact_matching="latest"` or `True` in `CollisionPipeline`, `[newton/tests/test_contact_matching.py:71]()`), the matcher compares body-local surface coordinates and normal alignments to preserve Lagrange multiplier states across collision updates, returning `MATCH_NOT_FOUND` for newly created contacts (`[newton/tests/test_contact_matching.py:82-96]()`) and index mappings for persistent contacts (`[newton/tests/test_contact_matching.py:99-127]()`).

Sources: `[newton/_src/geometry/contact_match.py]`, `[newton/tests/test_contact_matching.py]`

---

## 4. The Contacts Data Structure

The `Contacts` class (`[newton/_src/sim/contacts.py:118-184]()`) manages GPU memory buffers for both rigid and soft body collisions. It acts as the primary data exchange bridge between the `CollisionPipeline` (`[newton/_src/sim/collide.py:44]()`) and physics solvers.

### Key Buffers and Configuration
- **Capacities**: `rigid_contact_max` and `soft_contact_max` define maximum allocation limits (`[newton/_src/sim/contacts.py:165-166]()`).
- **Kinematic Data**: Stores shape indices (`out_shape0`, `out_shape1`), world-space contact points (`out_point0`, `out_point1`), local surface offsets (`out_offset0`, `out_offset1`), and unit contact normals (`out_normal`) (`[newton/_src/sim/collide.py:108-115]()`).
- **Per-Contact Properties**: Optional arrays for custom contact stiffness (`out_stiffness`), damping (`out_damping`), and friction scaling (`out_friction`) (`[newton/_src/sim/collide.py:121-123]()`).
- **Extended Attributes**: Supports optional solver-produced attributes such as contact force history and matching indices (`EXTENDED_ATTRIBUTES`, `[newton/_src/sim/contacts.py:132]()`).

```mermaid
classDiagram
    class Contacts {
        +int rigid_contact_max
        +int soft_contact_max
        +wp.array out_shape0
        +wp.array out_shape1
        +wp.array out_point0
        +wp.array out_point1
        +wp.array out_normal
        +wp.array out_margin0
        +wp.array out_margin1
        +wp.array out_stiffness
        +wp.array out_damping
        +wp.array out_friction
        +validate_extended_attributes()
    }
    class CollisionPipeline {
        +contacts() Contacts
    }
    class Model {
        <<simulation model>>
    }
    CollisionPipeline --> Contacts : "allocates & populates"
    CollisionPipeline --> Model : "queries geometry"

    Sources: newton/_src/sim/contacts.py, newton/_src/sim/collide.py
```

Sources: `[newton/_src/sim/contacts.py]`, `[newton/_src/sim/collide.py]`

---

# Page: SDF and Heightfield Collision

# SDF and Heightfield Collision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv/benchmarks/simulation/bench_contacts.py
- changelog/+collision-dispatch-3c8017e2.fixed.md
- changelog/+mujoco-contact-conversion-6e73b104.fixed.md
- changelog/+plane-convex-query-5a9c37e2.changed.md
- changelog/4446.fixed.1.md
- changelog/4446.fixed.md
- newton/_src/geometry/broad_phase_nxn.py
- newton/_src/geometry/broad_phase_sap.py
- newton/_src/geometry/collision_convex.py
- newton/_src/geometry/collision_core.py
- newton/_src/geometry/contact_match.py
- newton/_src/sim/collide.py
- newton/tests/test_heightfield.py

</details>



## Purpose and Scope
This page documents the technical implementation of signed distance field (SDF) construction, sparse texturing, marching cubes isosurface extraction, SDF-based contact evaluation, heightfield spatial queries, and particle/soft-body SDF contacts within the Newton physics engine. These geometric representations allow GPU-accelerated collision detection and contact generation for complex meshes, terrain, and volumetric soft bodies.

---

## 1. Signed Distance Field (SDF) Construction and Representation
Newton supports two primary sparse SDF representations: NanoVDB-backed volumes (`SDFData`) and 3D CUDA texture-backed sparse grids (`TextureSDFData`). 

### Sparse Volume Structures
* `SDFData`: Encapsulates sparse narrow-band and coarse background SDF volumes sharing identical spatial extents [newton/_src/geometry/sdf_utils.py:46-73](). It tracks pointers for sparse and coarse volumes (`sparse_sdf_ptr`, `coarse_sdf_ptr`), bounding box centers, half-extents, voxel dimensions, and background values.
* `TextureSDFData`: Implements a GPU-accelerated sparse SDF using 3D CUDA textures (`coarse_texture`, `subgrid_texture`) alongside an indirection array (`subgrid_start_slots`) mapping coarse background cells to subgrid texture blocks [newton/_src/geometry/sdf_texture.py:126-163]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Conceptual SDF Representation"]
        A["Coarse Background Volume"] --> B["Narrow-Band High-Resolution Subgrid"]
        B --> C["Extrapolated Boundary Projection"]
    end

    subgraph CodeEntitySpace["Code Entity Implementation"]
        D["SDFData newton/_src/geometry/sdf_utils.py:46-73"] --> E["sample_sdf_extrapolated newton/_src/geometry/sdf_utils.py:75-124"]
        F["TextureSDFData newton/_src/geometry/sdf_texture.py:126-163"] --> G["texture_sample_sdf newton/_src/geometry/sdf_texture.py:93-112"]
    end

    NaturalLanguageSpace -.-> CodeEntitySpace
```
Sources: [newton/_src/geometry/sdf_utils.py:46-73](), [newton/_src/geometry/sdf_texture.py:126-163]()

### Marching Cubes Isosurface Extraction
To extract triangle meshes from SDF volumes (particularly for hydroelastic contact manifolds), Newton utilizes marching cubes utility routines (`sdf_mc.py`). 
* `get_mc_tables`: Initializes lookup tables on the active device for case ranges, local triangle indices, edge-to-vertex mappings, and corner offsets [newton/_src/geometry/sdf_mc.py:63-116]().
* `mc_calc_face`: Evaluates zero-crossings across voxel edges using clamped interpolation parameters (`MC_EDGE_CLAMP_MIN`, `MC_EDGE_CLAMP_MAX`) to prevent vertex collapse and degenerate triangles [newton/_src/geometry/sdf_mc.py:181-250]().

Sources: [newton/_src/geometry/sdf_mc.py:63-116](), [newton/_src/geometry/sdf_mc.py:181-250]()

---

## 2. SDF-Based Contacts and Sampling
Querying signed distance fields handles points inside narrow bands, coarse background regions, and points completely outside volume extents via extrapolation.

### Extrapolated Sampling
* `sample_sdf_extrapolated`: Evaluates sparse grids within bounds, falls back to coarse volume samples when unallocated or near background thresholds, and projects out-of-bounds queries to surface boundaries, adding distance-to-boundary penalties [newton/_src/geometry/sdf_utils.py:75-124]().
* `sample_sdf_grad_extrapolated`: Simultaneously returns signed distance and analytic/finite-difference gradients pointing toward increasing distance [newton/_src/geometry/sdf_utils.py:127-187]().

### Texture Sampling Paths
`sdf_texture.py` exposes two distinct trilinear sampling paths:
1. Software path (`texture_sample_sdf` / `texture_sample_sdf_grad`): Performs four point-sampled reads for adjacent X samples followed by precise float32 trilinear blending. Preferred for hydroelastic contacts where precision directly feeds stress integration [newton/_src/geometry/sdf_texture.py:93-112]().
2. Hardware path (`texture_sample_sdf_hw` / `texture_sample_sdf_grad_hw`): Routes queries through GPU hardware texture units utilizing 8-bit fixed-point interpolation weights [newton/_src/geometry/sdf_texture.py:93-112]().

Sources: [newton/_src/geometry/sdf_utils.py:75-187](), [newton/_src/geometry/sdf_texture.py:93-112]()

---

## 3. Heightfield Queries and Terrain Representation
Heightfields provide efficient terrain representations for robotics and locomotion simulation.

### Elevation Loading and Rasterization
* `load_heightfield_elevation`: Parses grayscale PNG images (normalized to `[0, 1]`) or custom MuJoCo binary files containing `int32` dimensions (`nrow`, `ncol`) followed by `float32` payloads [newton/_src/utils/heightfield.py:14-61]().
* `rasterize_mesh_to_heightfield`: Casts downward rays onto triangle meshes across regular XY bounding boxes, returning an elevation grid (`heights`) and coordinate bounds [newton/_src/utils/heightfield.py:82-138]().

### Heightfield Metadata and Queries
* `HeightfieldData`: Stores per-shape metadata including data offsets into concatenated elevation arrays, row/column counts, half-extents (`hx`, `hy`), and vertical boundaries (`min_z`, `max_z`) [newton/_src/utils/heightfield.py:141-156]().
* `_heightfield_surface_query`: Evaluates signed distances to nearest triangle planes within heightfield extents, providing lateral distance bounds for narrow-phase culling [newton/_src/utils/heightfield.py:172-187]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Heightfield Terrain Representation"]
        A["Elevation Input PNG / Binary"] --> B["Rasterized Triangle Mesh"]
        B --> C["Elevation Grid Array"]
    end

    subgraph CodeEntitySpace["Heightfield Code Modules"]
        D["load_heightfield_elevation newton/_src/utils/heightfield.py:14-61"] --> F["HeightfieldData newton/_src/utils/heightfield.py:141-156"]
        E["rasterize_mesh_to_heightfield newton/_src/utils/heightfield.py:82-138"] --> F
        F --> G["_heightfield_surface_query newton/_src/utils/heightfield.py:172-187"]
    end

    NaturalLanguageSpace -.-> CodeEntitySpace
```
Sources: [newton/_src/utils/heightfield.py:14-61](), [newton/_src/utils/heightfield.py:82-138](), [newton/_src/utils/heightfield.py:141-156](), [newton/_src/utils/heightfield.py:172-187](), [newton/tests/test_heightfield.py:21-170]()

---

## 4. Particle and Soft SDF Contacts
For full-surface rigid-soft and particle-SDF interactions, local optimization routines avoid discrete contact artifacts by resolving penetration along SDF gradients.

* `eval_shape_sdf`: Dispatches geometry evaluation, returning lower-bound distances (`phi_lower`), accurate distances (`phi`), and unit outward normals (`grad`) for analytic primitives or volume textures [newton/_src/geometry/soft_contacts_sdf.py:64-136]().
* `optimize_edge_sdf`: Implements 1-D golden-section line searches (`SDF_EDGE_ITERS = 24`) to locate minimum signed distances along simplex edges [newton/_src/geometry/soft_contacts_sdf.py:139-157]().
* Local optimization helpers utilize fixed iteration counts to remain entirely CUDA-graph-capturable without dynamic control flow overheads [newton/_src/geometry/soft_contacts_sdf.py:39-47]().

Sources: [newton/_src/geometry/soft_contacts_sdf.py:39-47](), [newton/_src/geometry/soft_contacts_sdf.py:64-136](), [newton/_src/geometry/soft_contacts_sdf.py:139-157]()

---

# Page: Articulations and Kinematics

# Articulations and Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv/benchmarks/simulation/bench_actuators.py
- changelog/+fk-serial-chains-b5090fad.fixed.md
- changelog/+inverse-dynamics-parallel-rnea-4b7d2e91.changed.md
- newton/_src/sim/articulation.py
- newton/_src/sim/articulation_cuda.py
- newton/_src/sim/inverse_dynamics.py
- newton/_src/solvers/featherstone/kernels.py
- newton/tests/test_eval_fk.py

</details>



This page covers Newton's articulated rigid body systems, focusing on multi-body kinematics, joint constraint mechanisms, joint mimic relationships, forward/inverse kinematics computation, inverse dynamics, and graph coloring algorithms for parallel scheduling. Newton supports both generalized (reduced) and maximal coordinate parameterizations across multiple solver backends.

Sources: `[newton/_src/sim/articulation.py:4-18]`, `[newton/_src/sim/graph_coloring.py:12-42]`

---

## 1. Articulation Grouping and Joint Taxonomy

Newton groups rigid bodies into articulated trees or loops via `newton.ModelBuilder` and manages them through articulation index arrays (`model.articulation_start`, `model.articulation_end`). Each joint specifies local transforms (`parent_xform`, `child_xform`) and degrees of freedom via `newton.JointType`.

```mermaid
graph TD
    subgraph "Natural Language Space: Articulation Systems"
        ArtTree["Articulated Tree Topology"]
        JointTax["Joint Types and DOFs"]
    end

    subgraph "Code Entity Space: Model and Enums"
        Model["Model [newton._src.sim.model.Model]"]
        JointType["JointType [newton._src.sim.enums.JointType]"]
        ArtStart["articulation_start [newton._src.sim.model.Model.articulation_start]"]
        ArtEnd["articulation_end [newton._src.sim.model.Model.articulation_end]"]
    end

    ArtTree --> Model
    Model --> ArtStart
    Model --> ArtEnd
    JointTax --> JointType
```
Sources: `[newton/_src/sim/enums.py:14-14]`, `[newton/_src/sim/model.py:87-87]`

### Joint Coordinate Representation Table

| Joint Type | `joint_q` DOFs | `joint_qd` DOFs | Implementation Kernel Function |
|------------|----------------|-----------------|--------------------------------|
| `FIXED` | 0 | 0 | `jcalc_transform` `[newton/_src/solvers/featherstone/kernels.py:173-175]()` |
| `REVOLUTE` | 1 | 1 | `jcalc_transform` `[newton/_src/solvers/featherstone/kernels.py:158-162]()` |
| `PRISMATIC` | 1 | 1 | `jcalc_transform` `[newton/_src/solvers/featherstone/kernels.py:152-156]()` |
| `BALL` | 4 (quaternion) | 3 (angular velocity) | `jcalc_transform` `[newton/_src/solvers/featherstone/kernels.py:164-171]()` |
| `FREE` | 7 (pos + quat) | 6 (spatial twist) | `jcalc_transform` `[newton/_src/solvers/featherstone/kernels.py:177-188]()` |
| `DISTANCE` | 7 | 6 | `jcalc_transform` `[newton/_src/solvers/featherstone/kernels.py:177-188]()` |
| `D6` | up to 6 | up to 6 | `jcalc_transform` `[newton/_src/solvers/featherstone/kernels.py:190-235]()` |

Sources: `[newton/_src/solvers/featherstone/kernels.py:142-238]`, `[newton/_src/sim/enums.py:86-86]`

---

## 2. Forward Kinematics (`eval_fk`)

Forward kinematics computes body poses (`body_q`) and spatial velocities (`body_qd`) from generalized joint coordinates (`joint_q`) and velocities (`joint_qd`). Newton supports both serial execution kernels and CUDA-accelerated tiled level-parallel kernels.

```mermaid
graph TD
    subgraph "Natural Language Space"
        FKEval["Forward Kinematics Evaluation"]
        CUDAOpt["CUDA Tiled vs Serial Execution"]
    end

    subgraph "Code Entity Space"
        EvalFK["eval_articulation_fk [newton._src.sim.articulation]"]
        CreateTile["create_eval_articulation_fk_tile [newton._src.sim.articulation_cuda]"]
        PrefersTiled["_fk_prefers_tiled [newton._src.sim.articulation]"]
        TestEvalFK["TestEvalFK [newton/tests/test_eval_fk.py]"]
    end

    FKEval --> EvalFK
    CUDAOpt --> CreateTile
    CUDAOpt --> PrefersTiled
    EvalFK --> TestEvalFK
```
Sources: `[newton/_src/sim/articulation.py:4-18]`, `[newton/tests/test_eval_fk.py:12-17]`, `[newton/_src/sim/articulation_cuda.py:20-145]`

- **Serial vs. Tiled Execution**: For chain articulations or small level widths on CUDA, Newton prefers the serial forward-kinematics kernel (`eval_articulation_fk`), which outperforms level-parallel kernels at typical batch sizes `[changelog/+fk-serial-chains-b5090fad.fixed.md:1-2]`.
- **Tiled Kernel (`eval_articulation_fk_tile`)**: Utilizes shared memory ping-ponged buffers (`FK_TILE_MAX_LEVEL_WIDTH = 512`) to stage parent transforms across articulation levels with warp-level tile primitives `[newton/_src/sim/articulation_cuda.py:10-145]`.

Sources: `[newton/_src/sim/articulation.py:4-18]`, `[newton/tests/test_eval_fk.py:12-186]`, `[newton/_src/sim/articulation_cuda.py:10-145]`, `[changelog/+fk-serial-chains-b5090fad.fixed.md:1-2]`

---

## 3. Inverse Kinematics (`eval_ik`) and Rotational Decompositions

Inverse kinematics extracts generalized joint coordinates and velocities from relative body orientations and twists using specialized decomposition functions such as `compute_3d_rotational_dofs` and `invert_3d_rotational_dofs` `[newton/_src/sim/articulation.py:107-198]`.

- **Rotational DOFs**: Handles arbitrary orthogonal axis triples, including left-handed bases (such as the XYZ Euler decomposition and hip conventions in humanoid models) `[newton/_src/sim/articulation.py:131-198]`.

Sources: `[newton/_src/sim/articulation.py:107-198]`, `[newton/tests/test_eval_fk.py:1-25]`

---

## 4. Inverse Dynamics

Newton implements recursive Newton-Euler algorithm (RNEA) routines via `eval_inverse_dynamics_passive` and `_InverseDynamicsScratchBuffer` to compute bias forces (`g(q)` and `C(q, q_dot) * q_dot`) `[newton/_src/sim/inverse_dynamics.py:65-156]`.

- **Parallel RNEA on CUDA**: Speeds up `gravity_force` and `coriolis_force` evaluations by dispatching RNEA with one thread per joint instead of one thread per articulation (yielding ~14x speedups for 1024 G1 robots) `[changelog/+inverse-dynamics-parallel-rnea-4b7d2e91.changed.md:1-2]`.

Sources: `[newton/_src/sim/inverse_dynamics.py:19-156]`, `[changelog/+inverse-dynamics-parallel-rnea-4b7d2e91.changed.md:1-2]`

---

## 5. Joint Mimic Relationships

Joint mimic constraints enforce linear coupling between follower and reference joints, expressed as:
$$q_{\text{follower}} = c_0 + c_1 \cdot q_{\text{reference}}$$

- **Featherstone Solver Integration**: Reduces composite mass matrices and joint force vectors using `reduce_mimic_inertia` and `reduce_mimic_forces`, and expands accelerations via `expand_mimic_accelerations` `[newton/_src/solvers/featherstone/kernels.py:73-184]`.

Sources: `[newton/_src/solvers/featherstone/kernels.py:73-184]`

---

## 6. Graph Coloring and Parallel Scheduling

To execute parallel updates over particle networks, mesh topologies, and constraint graphs without data hazards, Newton provides graph coloring utilities in `newton._src.sim.graph_coloring`.

- **Coloring Functions**: `color_graph`, `validate_graph_coloring`, and `convert_to_color_groups` partition graph nodes for batched solver dispatch `[newton/_src/sim/graph_coloring.py:12-42]`.

Sources: `[newton/_src/sim/graph_coloring.py:12-42]`, `[newton/tests/test_coloring.py:101-119]`

---

# Page: Multi-World Simulation and Batching

# Multi-World Simulation and Batching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+body-shape-variants-5c1e8a37.added.md
- changelog/+camera-traversal-5f3c94a1.fixed.md
- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- docs/concepts/worlds.rst
- newton/_src/geometry/broad_phase_common.py
- newton/_src/geometry/bvh.py
- newton/_src/geometry/raycast.py
- newton/_src/sensors/sensor_camera_render/raytrace.py
- newton/_src/sensors/sensor_camera_render/render_context.py
- newton/_src/sensors/sensor_tiled_camera.py
- newton/_src/sim/body_variants.py
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



## Purpose and Scope

This page documents Newton's multi-world simulation system, which enables efficient batched parallel simulation of multiple independent worlds within a single `Model` object. The multi-world architecture organizes entities (particles, bodies, shapes, joints, articulations, and equality constraints) into index-based groups that can be simulated in parallel on the GPU while sharing common data layouts and kernels [docs/concepts/worlds.rst:9-11](). This capability is essential for large-scale reinforcement learning (RL) and multi-robot policy training.

Sources: [docs/concepts/worlds.rst:9-11]()

---

## Core Concepts

### World Indexing

Every primary simulation entity in a Newton `Model` is associated with a world index:

| World Index | Meaning | Use Case |
|-------------|---------|----------|
| `-1` | Global entities | Ground planes, static walls, or shared obstacles that interact with all worlds [docs/concepts/worlds.rst:35-38]() |
| `0, 1, 2, ...` | World-specific entities | Independent instances of robots, dynamic objects, or isolated environments [docs/concepts/worlds.rst:35-38]() |

The multi-world architecture fulfills several architectural requirements:
1. **Collision Isolation**: Entities in different active worlds (indices `>= 0`) do not generate contact pairs against one another, restricting broad-phase tests to intra-world interactions plus global-to-world interactions.
2. **Spatial Arrangement**: The `replicate()` API positions cloned sub-builders along configured 2D or 3D grids [newton/tests/test_builder_replicate.py:21-109]().
3. **Data Partitioning**: Warp arrays store per-world starts and counts, allowing kernels to index specific environments efficiently [docs/concepts/worlds.rst:130-137]().

**Diagram: Multi-World Entity Organization to Code Entities**
```mermaid
graph TB
    subgraph NaturalLanguage["Natural Language Space"]
        GlobalWorld["Global World (-1)"]
        EnvZero["World 0 (Environment 0)"]
        EnvOne["World 1 (Environment 1)"]
    end

    subgraph CodeEntitySpace["Code Entity Space"]
        MB["ModelBuilder"]
        ModelObj["Model"]
        BodyWorldArr["body_world: wp.array[int]"]
        ShapeWorldArr["shape_world: wp.array[int]"]
        JointWorldArr["joint_world: wp.array[int]"]
    end

    GlobalWorld -->|"builder.add_ground_plane()"| MB
    EnvZero -->|"builder.begin_world()"| MB
    EnvOne -->|"builder.begin_world()"| MB
    MB -->|"builder.finalize()"| ModelObj
    ModelObj --> BodyWorldArr
    ModelObj --> ShapeWorldArr
    ModelObj --> JointWorldArr
```
Sources: [docs/concepts/worlds.rst:9-79](), [newton/tests/test_builder_replicate.py:111-120]()

---

## World Assignment and Replication

### Context-Based Grouping

The `ModelBuilder` class handles world assignment when entities are appended [docs/concepts/worlds.rst:34-35](). Calling `begin_world()` transitions the builder context to a new world index, while `end_world()` closes it [docs/concepts/worlds.rst:38-41](). Entities added before the first `begin_world()` or after the final `end_world()` default to the global world (`-1`) [docs/concepts/worlds.rst:38]().

### Template Replication

For homogeneous multi-world setups, `ModelBuilder.replicate()` or `ModelBuilder.add_world()` copies an existing sub-builder multiple times, applying rotation, translation offset, and label transformations [docs/concepts/worlds.rst:81](), [newton/_src/sim/builder.py:1-40]().

Sources: [docs/concepts/worlds.rst:34-82](), [newton/_src/sim/builder.py:1-40](), [newton/tests/test_builder_replicate.py:19-110]()

---

## Spatial Offsetting and Grid Layout

When replicating builders, Newton computes 3D spatial offsets using `compute_world_offsets()` based on the specified `spacing` vector [newton/_src/sim/builder.py:87-87](), [newton/tests/test_builder_replicate.py:16]().

### Layout Rules

| Non-Zero Dimensions in `spacing` | Resulting Layout |
|-----------------------------------|------------------|
| 1 active axis (e.g., `(dx, 0, 0)`) | 1D linear array along that axis |
| 2 active axes (e.g., `(dx, dy, 0)`) | 2D grid layout in the plane |
| 3 active axes (e.g., `(dx, dy, dz)`) | 3D volumetric grid |

**Diagram: Spatial Offsetting Data Flow**
```mermaid
graph LR
    subgraph Input["Input Parameters"]
        Spacing["spacing: tuple/vector"]
        Count["world_count: int"]
    end

    subgraph Functions["Code Functions"]
        ComputeOffsets["compute_world_offsets()"]
        Replicate["ModelBuilder.replicate()"]
    end

    subgraph Output["Transformed Entities"]
        Xforms["Body & Joint Transforms"]
        Velocities["Rotated Body & Free Joint Velocities"]
    end

    Spacing --> ComputeOffsets
    Count --> ComputeOffsets
    ComputeOffsets --> Replicate
    Replicate --> Xforms
    Replicate --> Velocities
```
Sources: [newton/_src/sim/builder.py:87-87](), [newton/tests/test_builder_replicate.py:16]()

---

## World Storage and Metadata

Once `ModelBuilder.finalize()` executes, the resulting `Model` stores flat Warp arrays mapping every entity to its respective world [docs/concepts/worlds.rst:89-91]().

### Entity-to-World Arrays

| Model Attribute | Array Datatype | Description |
|----------------|----------------|-------------|
| `particle_world` | `wp.array[int]` | World index per particle [docs/concepts/worlds.rst:94]() |
| `body_world` | `wp.array[int]` | World index per rigid body [docs/concepts/worlds.rst:95]() |
| `shape_world` | `wp.array[int]` | World index per collision shape [docs/concepts/worlds.rst:96]() |
| `joint_world` | `wp.array[int]` | World index per joint [docs/concepts/worlds.rst:97]() |
| `articulation_world` | `wp.array[int]` | World index per articulation [docs/concepts/worlds.rst:98]() |

Additionally, per-world start indices (`body_world_start`, `joint_dof_world_start`, etc.) use a `world_count + 2` layout to track entity ranges for each world as well as the global world [docs/concepts/worlds.rst:121-136]().

Sources: [docs/concepts/worlds.rst:89-136]()

---

## Selection, Articulation Views, and Shape Variants

Batched operations on subsets of worlds or articulations are managed through the `ArticulationView` interface, which maps logical view indices to global model indices. Furthermore, experimental per-world body shape variants can be declared via `ModelBuilder.add_body_variants()` and selected at runtime using `Model.select_body_variants()`, allowing flexible geometry configuration across different worlds [changelog/+body-shape-variants-5c1e8a37.added.md:1]().

**Diagram: Selection and Masking Architecture**
```mermaid
graph TB
    subgraph CodeLayer["Selection & Masking Code"]
        View["ArticulationView"]
        EvalFK["eval_fk() / eval_mimic()"]
        MaskKernel["_eval_joint_mimic_state()"]
    end

    View -->|"provides articulation indices"| EvalFK
    EvalFK -->|"applies mask / indices arrays"| MaskKernel
    MaskKernel -->|"updates target subset in-place"| StateArrays["State (joint_q, joint_qd)"]
```
Sources: [changelog/+body-shape-variants-5c1e8a37.added.md:1](), [newton/tests/test_builder_replicate.py:19-109]()

---

## Collision Detection and Broad Phase Batching

Multi-world collision detection relies on partitioning broad-phase algorithms (such as Sweep and Prune) so that collision checks are constrained within world boundaries.

**Diagram: Broad-Phase World Isolation**
```mermaid
graph TB
    subgraph Inputs["Collision Pipeline Input"]
        AABB["AABBs: wp.array[wp.vec3]"]
        ShapeWorld["shape_world: wp.array[int]"]
    end

    subgraph Kernels["Broad-Phase Execution"]
        SapProj["_sap_project_kernel"]
        Sort["tile_sort_kernel"]
        Filter["World-ID Masking"]
    end

    subgraph Output["Output"]
        Pairs["rigid_contact_pairs"]
    end

    AABB --> SapProj
    ShapeWorld --> SapProj
    SapProj --> Sort
    Sort --> Filter
    Filter --> Pairs
```
Sources: [docs/concepts/worlds.rst:9-11]()

---

# Page: Custom Attributes System

# Custom Attributes System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+coordinate-target-layout-6d72b8e4.removed.md
- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3183.added.md
- changelog/3183.changed.3.md
- changelog/3183.changed.md
- changelog/3741.fixed.md
- changelog/3800.removed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



## Purpose and Scope

The Custom Attributes System provides an extensibility mechanism for adding solver-specific or user-defined properties to Newton's core simulation objects (`Model`, `State`, `Control`, `Contacts`). This system enables solvers like MuJoCo to store proprietary parameters (e.g., equality constraint solref, solimp, target kinds) alongside Newton's standard attributes while maintaining clean separation through namespacing [newton/_src/solvers/mujoco/equality.py:4-12]().

This document covers:
- Registration and declaration of custom attributes on model builders.
- Attribute frequency, assignment categories, and namespacing.
- Value parsing and transformation during MJCF and USD model imports.
- Finalization and array allocation across simulation objects.

Sources: [newton/_src/solvers/mujoco/equality.py:4-12]()

## Core Data Structures and Registration

Custom attributes are declared using `ModelBuilder` methods and managed via attribute specifications that define their frequency, assignment, data type, default values, and namespaces [newton/_src/solvers/mujoco/equality.py:45-73]().

For example, MuJoCo equality constraint attributes are registered using `_register_equality_constraint_attributes`, which allocates namespaced fields under the `mujoco` namespace [newton/_src/solvers/mujoco/equality.py:45-62]().

```mermaid
classDiagram
    class "ModelBuilder" {
        +add_custom_attribute(ca)
        +add_custom_frequency(freq)
        +finalize()
    }
    class "CustomAttribute" {
        +str name
        +type dtype
        +str frequency
        +AttributeAssignment assignment
        +str namespace
        +Any default
    }
    class "Model" {
        +dict custom_attributes
    }
    
    ModelBuilder --> "declares" CustomAttribute : "uses"
    ModelBuilder --> "produces" Model : "finalizes into"
```

Sources: [newton/_src/solvers/mujoco/equality.py:45-73]()

## System Architecture

```mermaid
graph TB
    subgraph "Registration"
        Reg["_register_equality_constraint_attributes()"]
        Builder["ModelBuilder"]
        Reg -->|"adds attributes"| Builder
    end
    
    subgraph "Parsing"
        Parse["parse_custom_attributes()"]
        Utils["mjc_eq_custom_attrs()"]
        Parse --> Utils
    end
    
    subgraph "Finalization"
        Finalize["ModelBuilder.finalize()"]
        Model["Model"]
        Finalize -->|"allocates arrays"| Model
    end

    Builder --> Finalize
```

Sources: [newton/_src/solvers/mujoco/equality.py:45-73](), [newton/_src/solvers/mujoco/utils.py:47-60](), [newton/_src/utils/import_utils.py:50-51]()

## Value Parsing and Transformation

During model ingestion from formats like MJCF or USD, custom parsers extract format-specific metadata and map them into the custom attribute dictionary [newton/_src/utils/import_utils.py:50-51](). 

Functions such as `mjc_eq_solref` and `mjc_eq_solimp` extract solver-specific parameters (e.g., time constants, damping ratios, impedance bounds) from parsed custom attribute dictionaries or fall back to default values [newton/_src/solvers/mujoco/utils.py:37-44]().

```mermaid
graph LR
    subgraph "Input Parsing"
        XML["MJCF XML / USD File"] --> Parse["parse_custom_attributes()"]
    end
    
    subgraph "Attribute Extractors"
        Parse --> Solref["mjc_eq_solref()"]
        Parse --> Solimp["mjc_eq_solimp()"]
        Parse --> Custom["mjc_eq_custom_attrs()"]
    end
    
    subgraph "Builder State"
        Custom --> Builder["ModelBuilder"]
    end
```

Sources: [newton/_src/solvers/mujoco/utils.py:37-60](), [newton/_src/utils/import_utils.py:50-51]()

## Finalization and Array Creation

When `ModelBuilder.finalize()` is invoked, all registered custom attributes are materialized into Warp arrays or Python structures based on their specified data types and assignment targets (`MODEL`, `STATE`, `CONTROL`, or `CONTACT`). Namespaced attributes are automatically grouped under their respective namespace attribute containers (e.g., `model.mujoco.*`) on the finalized `Model` instance [newton/_src/solvers/mujoco/equality.py:45-56]().

Sources: [newton/_src/solvers/mujoco/equality.py:45-56]()

---

# Page: Sites and Abstract Markers

# Sites and Abstract Markers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



**Sites** are abstract reference points attached to bodies (or the world frame) that do not participate in physics simulation or collision detection. They serve as lightweight markers for attaching sensors, defining frames of reference for measurements, routing tendons, and providing debugging visualization.

## Overview and Implementation

Sites are internally implemented as a special type of shape with the `ShapeFlags.SITE` flag set [newton/_src/sim/builder.py](). This allows them to leverage the existing shape infrastructure while maintaining distinct behavioral invariants:

*   **No Collision**: Sites are filtered out from collision detection and never generate contacts.
*   **No Mass**: Sites have zero density and do not contribute to the inertia or mass of their parent body.
*   **Visibility**: Sites can be rendered using geometric primitives (sphere, box, capsule, etc.) for debugging or kept invisible for runtime efficiency.

### Data Flow: Site to Code Entity Space

The following diagram illustrates how abstract "Sites" in a user's model map to specific internal representations and their consumption by the sensor system.

**Site System Architecture**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A[""Site" (Abstract Marker)"]
        B["Reference Frame"]
    end

    subgraph "Code Entity Space"
        C["ModelBuilder.add_site()"]
        D["ShapeFlags.SITE"]
        E["Model.shape_flags"]
        F["SensorIMU / SensorFrameTransform"]
        G["compute_sensor_imu_kernel"]
    end

    A -->|"Created via"| C
    C -->|"Sets flag"| D
    D -->|"Stored in"| E
    E -->|"Validated by"| F
    F -->|"Launches"| G
    B -->|"Defined by"| A
```
Sources: [newton/_src/sim/builder.py]()

## Creating Sites

Sites are primarily created using the `ModelBuilder.add_site()` method or by passing `as_site=True` to standard shape creation methods.

### Programmatic Creation
When using `add_site()`, the site is attached to a body and given a local transform. Attaching a site to `body=-1` places it in the global world frame.

| Method | Key Arguments | Purpose |
| :--- | :--- | :--- |
| `add_site()` | `body`, `xform`, `label`, `type`, `visible` | Explicit site creation with visualization options. |
| `add_shape_sphere()` | `as_site=True` | Creates a spherical site. |
| `add_shape_box()` | `as_site=True` | Creates a box-shaped site. |

When `as_site=True` is used, the shape is automatically configured with zero density and `collision_group=0`.

### Importing from External Formats
*   **MJCF**: MuJoCo `<site>` elements are mapped directly to Newton sites, preserving type, size, and spatial properties. The import configuration handles the conversion of site-specific attributes like `size` and `rgba`.
*   **USD**: Sites are identified by either the `NewtonSiteAPI` or the `MjcSiteAPI` schema applied to geometric primitives. Both schemas are recognized equivalently by the importer.

Sources: [newton/_src/sim/builder.py](), [newton/_src/utils/import_mjcf.py]()

## Usage in Sensor Systems

Sites are the primary attachment points for sensors that require a specific spatial frame.

### SensorIMU
The `SensorIMU` class measures linear acceleration and angular velocity at specified site frames.
*   **Acceleration**: Computed using `body_qdd` (spatial acceleration), accounting for gravity and centripetal terms.
*   **Gyroscope**: Extracts the angular component of `body_qd` (spatial velocity) and rotates it into the site frame.

### SensorFrameTransform
The `SensorFrameTransform` computes the relative transform $X_{ro} = X_{wr}^{-1} \cdot X_{wo}$ between a reference site ($r$) and a target object ($o$).
*   **Reference Frames**: Must be valid sites.
*   **Targets**: Can be any shape or site index.

**Sensor Data Flow**
```mermaid
graph LR
    subgraph "Inputs (Model/State)"
        H["Model.shape_transform"]
        I["State.body_q"]
        J["State.body_qdd"]
    end

    subgraph "Processing (Kernels)"
        K["compute_shape_transforms_kernel"]
        L["compute_sensor_imu_kernel"]
    end

    subgraph "Outputs (Sensors)"
        M["SensorIMU.accelerometer"]
        N["SensorFrameTransform.transforms"]
    end

    H --> K
    I --> K
    K --> L
    J --> L
    L --> M
    K --> N
```
Sources: [newton/_src/sim/builder.py]()

## Solver Interoperability

When using `SolverMuJoCo`, Newton sites are automatically exported to MuJoCo's native site representation, allowing them to be used with MuJoCo's internal sensor and actuator systems. 

The export process maps Newton `GeoType` to MuJoCo site types. The runtime synchronization updates site poses and scales when model properties change via `notify_model_changed` [newton/tests/test_import_mjcf.py]().

Sources: [newton/_src/sim/builder.py](), [newton/tests/test_import_mjcf.py]()

---

# Page: Working with Models

# Working with Models

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



This page provides an overview of the model creation and asset ingestion systems in Newton. Building simulation scenes involves accumulating geometric, kinematic, and physical definitions using the `ModelBuilder` class [newton/_src/sim/builder.py:4-4](), which compiles them into an immutable `Model` object suitable for batched GPU execution [newton/_src/sim/model.py:134-142]().

As a parent page, this document outlines the high-level approaches and links to dedicated child pages for deep technical details:
- For file-format specific ingestion (MJCF, USD, URDF, and deformables), see [Importing Models from External Formats](#3.1).
- For procedural construction using builder methods, see [Creating Models Programmatically](#3.2).
- For geometry types, collision properties, and BVH setup, see [Geometry System and Shapes](#3.3).
- For physical parameters like friction, restitution, and stiffness, see [Material Properties and Physics Parameters](#3.4).
- For batched state access and operations on articulated trees, see [ArticulationView Selection API](#3.5).

---

## Model Creation Architecture

Newton supports two primary workflows for assembling simulation models: importing from standard file formats and programmatic construction via the Python API [newton/_src/sim/builder.py:4-4](). Both workflows populate the same underlying `ModelBuilder` state arrays, ensuring a unified representation before finalization [newton/_src/sim/model.py:134-142]().

**Diagram: "ModelConstructionPipeline"**
```mermaid
graph TB
    subgraph "Asset Sources"
        USD[""USD Files (*.usda, *.usd)""]
        URDF[""URDF Files (*.urdf)""]
        MJCF[""MJCF Files (*.xml)""]
        API[""Programmatic API (Python)""]
    end
    
    subgraph "Builder Layer"
        BUILDER[""ModelBuilder (newton/_src/sim/builder.py)""]
    end
    
    subgraph "Compilation"
        FINALIZE[""finalize() (newton/_src/sim/model.py)""]
    end
    
    subgraph "Runtime Representation"
        MODEL[""Model (newton/_src/sim/model.py)""]
    end
    
    USD --> BUILDER
    URDF --> BUILDER
    MJCF --> BUILDER
    API --> BUILDER
    
    BUILDER --> FINALIZE
    FINALIZE --> MODEL
```
Sources: [newton/_src/sim/builder.py:4-4](), [newton/_src/sim/model.py:134-142]()

---

## Importing Models from External Formats

External file parsers allow loading industry-standard robot descriptions and scene files directly into a `ModelBuilder` instance [newton/_src/sim/builder.py:4-4](). Newton supports USD (including physics schemas and deformables), URDF (link-joint hierarchies), and MJCF (MuJoCo XML with constraints, actuators, and compiler balance settings via `parse_mjcf` and `ModelBuilder.add_mjcf`) [newton/_src/utils/import_mjcf.py:24-36]().

**Diagram: "ImportParserBridge"**
```mermaid
graph LR
    subgraph "External Format Parsers"
        MJCF_PARSER[""parse_mjcf (newton/_src/utils/import_mjcf.py)""]
        USD_RESOLVER[""SchemaResolver (newton/_src/usd/schema_resolver.py)""]
    end
    
    subgraph "Builder Integration"
        BUILDER[""ModelBuilder (newton/_src/sim/builder.py)""]
        EQ_REG[""_register_equality_constraint_attributes (newton/_src/solvers/mujoco/equality.py)""]
    end
    
    MJCF_PARSER --> BUILDER
    USD_RESOLVER --> BUILDER
    BUILDER --> EQ_REG
```
Sources: [newton/_src/sim/builder.py:4-4](), [newton/_src/utils/import_mjcf.py:24-36](), [newton/_src/solvers/mujoco/equality.py:45-73]()

For detailed configuration options, schema resolvers, and import flags, see [Importing Models from External Formats](#3.1).

Sources: [newton/_src/sim/builder.py:4-4](), [newton/_src/utils/import_mjcf.py:24-36](), [newton/_src/solvers/mujoco/equality.py:45-73]()

---

## Creating Models Programmatically

For procedural generation, custom mechanisms, or reinforcement learning environments, models can be constructed directly using the `ModelBuilder` API [newton/_src/sim/builder.py:4-4](). Methods such as `add_body()`, `add_joint_*()`, and `add_shape_*()` allow fine-grained control over links, joints, and collision geometry.

For a complete guide on programmatic construction and graph assembly, see [Creating Models Programmatically](#3.2).

Sources: [newton/_src/sim/builder.py:4-4]()

---

## Geometry System and Shapes

Newton's geometry system supports rigid primitives (boxes, spheres, capsules, cylinders, planes), triangle meshes, Signed Distance Fields (SDFs), and heightfields [newton/_src/sim/builder.py:43-58](). Shapes are attached to rigid bodies and decorated with collision flags and spatial transformations.

For details on mesh utilities, BVH acceleration, and volumetric representations, see [Geometry System and Shapes](#3.3).

Sources: [newton/_src/sim/builder.py:43-58]()

---

## Material Properties and Physics Parameters

Physical behavior at contact interfaces and joints is governed by material attributes such as Coulomb friction (`mu`), torsional/rolling friction, restitution, and contact stiffness/damping (`ke`, `kd`) [newton/_src/sim/builder.py:100-120](). These parameters can be configured globally via default configurations or overridden per-shape, with inertia verification and validation handled by internal kernel utilities [newton/_src/geometry/inertia.py:71-79]().

For an in-depth explanation of physical parameters and solver application, see [Material Properties and Physics Parameters](#3.4).

Sources: [newton/_src/sim/builder.py:100-120](), [newton/_src/geometry/inertia.py:71-79]()

---

## ArticulationView Selection API

Once a model containing articulated trees is finalized, the `ArticulationView` interface provides batched access to joint states, generalized coordinates, and control forces across specific articulation subsets. It manages caching and layout validation for high-performance parallel simulation.

For code examples and interface documentation, see [ArticulationView Selection API](#3.5).

Sources: [newton/_src/sim/builder.py:4-4]()

---

# Page: Importing Models from External Formats

# Importing Models from External Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- changelog/4386.changed.md
- changelog/4386.fixed.1.md
- changelog/4386.fixed.md
- docs/concepts/usd_parsing.rst
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/usd/utils.py
- newton/_src/utils/import_mjcf.py
- newton/_src/utils/import_usd_deformable_cloth.py
- newton/_src/utils/import_usd_deformable_utils.py
- newton/_src/utils/import_usd_deformable_visual.py
- newton/tests/test_import_mjcf.py
- newton/tests/test_import_usd.py
- newton/tests/test_import_usd_deformable_cloth.py

</details>



This page provides a high-level overview of Newton's model import system. Newton supports loading complex articulated systems, collision geometries, and physical parameters from industry-standard robotics and graphics formats: **URDF** (Unified Robot Description Format), **MJCF** (MuJoCo XML), and **USD** (Universal Scene Description).

These import capabilities are integrated into the `ModelBuilder` system [newton/_src/sim/builder.py:1-40](), allowing users to combine imported assets with programmatically created entities in a single simulation scene.

For detailed documentation on specific formats, see the following child pages:
- [MJCF Import](#3.1.1) — Detailed documentation of MuJoCo XML format import including includes, defaults, assets, materials, actuators, and tendons [newton/tests/test_import_mjcf.py:63-112]().
- [USD Import](#3.1.2) — Document USD import including UsdPhysics schemas, articulations, collision groups, schema resolvers, and custom attributes [docs/concepts/usd_parsing.rst:29-45]().
- [URDF Import](#3.1.3) — Document URDF import including link-joint structure, inertial properties, and visual/collision geometry.
- [Deformable Asset Import (Cloth, Volume, Cable)](#3.1.4) — Document USD deformable importers for cloth, volumetric bodies, cables, and attachments, plus TetMesh ingestion [docs/concepts/usd_parsing.rst:46-94]().

## Model Import Architecture

The import system bridges external file definitions to the internal `ModelBuilder` state [newton/_src/sim/builder.py:1-40](). Each format has a dedicated parser that translates format-specific schemas into Newton's unified representation.

### Logic Flow from File to ModelBuilder

The following diagram illustrates how external files are processed and mapped to internal code entities within `ModelBuilder` and its parser modules.

**Model Import Pipeline**
```mermaid
graph TD
    subgraph "External Files"
        F_URDF["URDF (.urdf)"]
        F_MJCF["MJCF (.xml)"]
        F_USD["USD (.usd/.usda/.usdc)"]
    end

    subgraph "Format Parsers"
        P_URDF["parse_urdf()"]
        P_MJCF["_load_and_expand_mjcf()<br/>[newton/_src/utils/import_mjcf.py:26]"]
        P_USD["parse_usd()<br/>[docs/concepts/usd_parsing.rst:32]"]
    end

    subgraph "Newton ModelBuilder API"
        MB_BODY["ModelBuilder.add_link()<br/>[newton/_src/sim/builder.py:127]"]
        MB_JOINT["ModelBuilder.add_joint_*()<br/>[newton/_src/sim/builder.py:1-40]"]
        MB_SHAPE["ModelBuilder.add_shape_*()<br/>[newton/_src/sim/builder.py:1-40]"]
        MB_ATTR["ModelBuilder.add_custom_attribute()<br/>[newton/_src/sim/builder.py:64]"]
    end

    F_URDF --> P_URDF
    F_MJCF --> P_MJCF
    F_USD --> P_USD

    P_URDF --> MB_BODY
    P_URDF --> MB_JOINT
    P_URDF --> MB_SHAPE

    P_MJCF --> MB_BODY
    P_MJCF --> MB_JOINT
    P_MJCF --> MB_SHAPE
    P_MJCF --> MB_ATTR

    P_USD --> MB_BODY
    P_USD --> MB_JOINT
    P_USD --> MB_SHAPE
    P_USD --> MB_ATTR

    MB_BODY --> FINAL["ModelBuilder.finalize()<br/>[newton/tests/test_import_usd.py:74]"]
    MB_JOINT --> FINAL
    MB_SHAPE --> FINAL
```
Sources: [newton/_src/sim/builder.py:1-127](), [newton/_src/utils/import_mjcf.py:26-45](), [docs/concepts/usd_parsing.rst:29-45]()

## Supported Formats Overview

Newton provides a consistent interface across different formats while respecting the unique features of each format.

| Format | Extension | Primary Use Case | Key Features Supported |
| :--- | :--- | :--- | :--- |
| **URDF** | `.urdf` | Standard Robotics | Link-Joint trees, mesh visuals/collisions, basic dynamics. |
| **MJCF** | `.xml` | Reinforcement Learning | Equality constraints [newton/_src/solvers/mujoco/equality.py:45-60](), tendons, complex actuators. |
| **USD** | `.usd`, `.usda` | Simulation & Graphics | `UsdPhysics` schemas, Articulations, Deformable bodies (cables, cloth) [docs/concepts/usd_parsing.rst:46-94](). |

Sources: [newton/_src/sim/builder.py:1-40](), [docs/concepts/usd_parsing.rst:11-30]()

### Common Import Options

While each format has specific arguments, several core options are shared across the `add_urdf()`, `add_mjcf()`, and `add_usd()` methods in `ModelBuilder` [newton/_src/sim/builder.py:1-40]():

*   **Transform Application**: Allows placing the imported model at a specific world-space transform.
*   **Base Joint Control**: Determines if the root of the model is attached to the world via a free joint or a fixed joint.
*   **Fixed Joint Collapse**: Merges rigidly connected bodies into a single link to improve simulation performance.
*   **Massless Root Handling**: Specifically for MJCF, massless fixed roots are collapsed or merged with massive child links to ensure well-conditioned articulation trees [newton/_src/utils/import_mjcf.py:48-49]().

Sources: [newton/_src/sim/builder.py:1-40](), [newton/_src/utils/import_mjcf.py:48-49]()

## Resource and Asset Resolution

Importing models often requires resolving external assets like meshes (`.obj`, `.stl`) or textures. Newton handles various URI schemes and local path resolutions via path resolver utilities.

**Asset Resolution Mapping**
```mermaid
graph LR
    subgraph "Asset References"
        REF_LOCAL["Local Paths<br/>"'.\/meshes\/link.obj'\""]
        REF_PKG["Package URIs<br/>"'package:\/\/robot_description\/...'"""]
        REF_URL["Web URLs<br/>"'https:\/\/assets.com\/...'"""]
    end

    subgraph "Resolution Logic"
        RES_FILE["_default_path_resolver<br/>[newton/_src/utils/import_mjcf.py:164-174]"]
        RES_ROB["resolve_robotics_uri_py"]
        RES_USD["resolve_usd_from_url"]
    end

    subgraph "Newton Geometry System"
        GEO_MESH["Mesh<br/>[newton/_src/sim/builder.py:61]"]
        GEO_HFIELD["Heightfield<br/>[newton/_src/sim/builder.py:83]"]
    end

    REF_LOCAL --> RES_FILE
    REF_PKG --> RES_ROB
    REF_URL --> RES_USD

    RES_FILE --> GEO_MESH
    RES_ROB --> GEO_MESH
    RES_USD --> GEO_MESH
```
Sources: [newton/_src/sim/builder.py:61](), [newton/_src/utils/import_mjcf.py:164-174]()

### URI Support
*   **`package://`**: Newton resolves ROS-style package URIs through dedicated path mapping utilities.
*   **`http(s)://`**: Remote assets in USD imports are validated and fetched via URL resolution handlers.

Sources: [docs/concepts/usd_parsing.rst:29-45]()

## Schema Resolvers and Physics Metadata

For USD imports, Newton uses a **Schema Resolver** system to bridge the gap between different physics authoring standards (e.g., PhysX, MuJoCo, and Newton-specific extensions) [docs/concepts/usd_parsing.rst:25-38]().

*   **Newton Schema**: Resolves `newton:` prefixed attributes for specialized engine features like joint armatures or specific solver parameters [docs/concepts/usd_parsing.rst:35-45]().
*   **Custom Attributes**: The importer populates `ModelBuilder` custom attribute tables with solver-specific data (e.g., `mujoco:eq_solref`) that Newton solvers use to configure their internal state [newton/_src/solvers/mujoco/equality.py:45-60]().
*   **Deformable Bodies**: Newton supports import of deformable body schemas, mapping them to cables, cloth, or volumetric soft bodies [docs/concepts/usd_parsing.rst:46-94]().

For details on individual format parsers, refer to [MJCF Import](#3.1.1), [USD Import](#3.1.2), [URDF Import](#3.1.3), and [Deformable Asset Import (Cloth, Volume, Cable)](#3.1.4).

Sources: [newton/_src/solvers/mujoco/equality.py:45-60](), [docs/concepts/usd_parsing.rst:25-94]()

---

# Page: MJCF Import

# MJCF Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/+mjcf-materials-7d2a9c41.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py
- newton/tests/test_menagerie_mujoco.py

</details>



## Purpose and Scope

This page documents Newton's MuJoCo XML (MJCF) import system, which converts MuJoCo scene descriptions into Newton `Model` objects via `ModelBuilder.add_mjcf()` [newton/_src/utils/import_mjcf.py:1-52](), [newton/_src/sim/builder.py:1662-1710](). MJCF is the native XML format used by the MuJoCo physics engine. For general information about importing models from external formats, see [Importing Models from External Formats](#3.1).

The MJCF importer supports:
- Recursive `<include>` expansion and asset path resolution using `meshdir` and `texturedir` [newton/_src/utils/import_mjcf.py:74-174]()
- Class-based default inheritance hierarchy and merging [newton/_src/utils/import_mjcf.py:200-250]()
- Asset resolution including binary `.msh` mesh loading (`_load_mujoco_msh()`), reference poses (`_parse_mesh_ref_pose()`), and inline vertex/face/normal data [newton/_src/utils/import_mjcf.py:86-142](), [changelog.md:21]()
- Material properties, base-color texture layers, mesh roughness, and metallic parameters [changelog/+mjcf-materials-7d2a9c41.fixed.md:1-2]()
- Compiler options for bounds and inertia balancing (`boundmass`, `boundinertia`, `balanceinertia`) [newton/tests/test_import_mjcf.py:64-169](), [changelog/3741.fixed.md:1]()
- Actuator shortcut defaults (`_ACTUATOR_SHORTCUT_DEFAULTS`), gain/bias types, and `ctrl_direct` mapping [newton/_src/utils/import_mjcf.py:63-77](), [newton/_src/solvers/mujoco/solver_mujoco.py:153-181]()
- Equality constraints (Weld, Connect, Joint, Mimic) and custom attribute routing [newton/_src/solvers/mujoco/utils.py:109-193](), [newton/_src/solvers/mujoco/equality.py:45-202]()

Sources: [newton/_src/utils/import_mjcf.py:1-174](), [newton/_src/solvers/mujoco/solver_mujoco.py:153-324]()

## MJCF Parsing Entry Point and Data Flow

The MJCF import functionality is exposed through `ModelBuilder.add_mjcf()`, which invokes `parse_mjcf()` to parse the XML hierarchy [newton/_src/utils/import_mjcf.py:1-52]().

### Parsing Pipeline
Title: "MJCF Import Pipeline (`parse_mjcf` / `ModelBuilder.add_mjcf`)"
```mermaid
graph TB
    UserCode["UserCode"] --> AddMJCF["ModelBuilder.add_mjcf"]
    AddMJCF --> ParseMJCF["parse_mjcf"]
    ParseMJCF --> LoadExpand["_load_and_expand_mjcf"]
    LoadExpand --> ParseRoot["ParseRootElement"]
    
    ParseRoot --> Compiler["CompilerSettings"]
    ParseRoot --> Assets["AssetDefinitions"]
    ParseRoot --> Defaults["ClassDefaults"]
    ParseRoot --> WorldBody["WorldBodyTree"]
    
    Compiler --> AngleUnits["angle: degree/radian"]
    Compiler --> Bounds["boundmass/boundinertia/balanceinertia"]
    
    Assets --> Meshes["mesh elements and binary .msh loader"]
    Assets --> Textures["texture layers and materials"]
    
    Defaults --> ClassTree["BuildClassHierarchy"]
    ClassTree --> MergeDefaults["MergeInheritedDefaults"]
    
    WorldBody --> Bodies["ParseBodyElements"]
    Bodies --> Geoms["ParseGeomElements"]
    Bodies --> Joints["ParseJointElements"]
    Bodies --> Actuators["ParseActuators"]
```
Sources: [newton/_src/utils/import_mjcf.py:74-250](), [newton/_src/sim/builder.py:1662-1710]()

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source` | `str` | Required | MJCF filename or XML string content |
| `xform` | `Transform \| None` | `None` | Root transform to apply |
| `floating` | `bool \| None` | `None` | If `True`, creates floating base. If `None`, uses free joint if found in MJCF |
| `scale` | `float` | `1.0` | Uniform scaling factor |
| `up_axis` | `AxisType` | `Axis.Z` | Up axis of MJCF scene |
| `parse_meshes` | `bool` | `True` | Whether to load mesh geometries |
| `parse_sites` | `bool` | `True` | Whether to load site elements |
| `ctrl_direct` | `bool` | `False` | If `True`, maps actuators to MuJoCo-native control arrays |

Sources: [newton/_src/utils/import_mjcf.py:180-217]()

## Includes, Defaults, and Asset Resolution

MJCF files support modular organization through recursive inclusion and default class hierarchies.

### Recursive Include Expansion and Compiler Settings
The helper `_load_and_expand_mjcf()` processes `<include>` elements recursively, resolving relative paths against the base directory or `meshdir`/`texturedir` compiler settings [newton/_src/utils/import_mjcf.py:74-174](). The compiler block also governs validation rules:
- `balanceinertia`: When enabled, balances invalid or non-positive principal inertia components to match native MuJoCo compilation [newton/tests/test_import_mjcf.py:64-85]().
- `boundmass` and `boundinertia`: Applies lower bounds on authored mass and inertia tensors prior to validation [newton/tests/test_import_mjcf.py:157-169](), [changelog/3741.fixed.md:1]().

### Asset Loading and Mesh Management
Meshes can reference external Wavefront `.obj` files, binary MuJoCo `.msh` files via `_load_mujoco_msh()`, or be defined inline [newton/_src/utils/import_mjcf.py:86-120](). Mesh reference poses are parsed and applied via `_parse_mesh_ref_pose()` and `_apply_mesh_ref_pose()`, accounting for `refpos`, `refquat`, and scaling [newton/_src/utils/import_mjcf.py:122-162](). The `maxhullvert` attribute limits convex hull vertex complexity during decomposition [newton/_src/utils/import_mjcf.py:164-165]().

Sources: [newton/_src/utils/import_mjcf.py:74-174](), [newton/tests/test_import_mjcf.py:64-169]()

## Materials, Textures, and Contact Dynamics

Newton maps MJCF material definitions and contact parameters to solver-specific attributes.

### Materials and Textures
Materials preserve base-color texture layers, roughness, and metallic properties while maintaining lazy texture loading [changelog/+mjcf-materials-7d2a9c41.fixed.md:1-2](). If an MJCF mesh asset supplies neither a color nor a base-color texture, mesh-file appearance is preserved [changelog/+mjcf-materials-7d2a9c41.fixed.md:2]().

### Solref, Solimp, and Friction Translation
- **solref**: Parsed as a 2-element vector `[timeconst, dampratio]`, converted to contact stiffness (`ke`) and damping (`kd`) [newton/_src/utils/import_mjcf.py:311-315]().
- **solimp**: Parsed as a 5-element vector `[dmin, dmax, width, midpoint, power]` stored under the `mujoco:geom_solimp` custom attribute [newton/_src/solvers/mujoco/utils.py:42-44]().
- **Friction**: Three-component sliding, torsional, and rolling friction map directly to `shape_material_mu`, `shape_material_mu_torsional`, and `shape_material_mu_rolling` [newton/_src/utils/import_mjcf.py:321-323]().

Sources: [newton/_src/utils/import_mjcf.py:311-323](), [changelog/+mjcf-materials-7d2a9c41.fixed.md:1-2]()

## Inertia and Validation

Inertial properties are parsed from `<inertial>` tags supporting `diaginertia` or `fullinertia` specifications [newton/_src/utils/import_mjcf.py:425-460](). When a quaternion is provided, the inertia tensor is rotated via the sandwich product $R I R^T$ [newton/_src/utils/import_mjcf.py:441-458](). Newton's builder validates principal moments against physical triangle inequalities [newton/_src/sim/builder.py:483-486](), respecting compiler balance flags [newton/tests/test_import_mjcf.py:64-85]().

Sources: [newton/_src/utils/import_mjcf.py:425-460](), [newton/tests/test_import_mjcf.py:64-85]()

## Actuators and Custom Attributes System

Newton's custom attributes system registers MuJoCo solver parameters using `SolverMuJoCo.register_custom_attributes()` [newton/_src/solvers/mujoco/solver_mujoco.py:155-324](). Actuators apply shortcut defaults defined in `_ACTUATOR_SHORTCUT_DEFAULTS` (such as position, velocity, and muscle shortcuts) [newton/_src/utils/import_mjcf.py:63-77]().

### Code Entity Association: Actuators and Custom Attributes
Title: "Actuator and Custom Attribute Mapping (`SolverMuJoCo` & `ModelBuilder`)"
```mermaid
graph LR
    Reg["SolverMuJoCo.register_custom_attributes"] --> Builder["ModelBuilder"]
    Builder --> Model["Model"]
    
    subgraph "CustomAttributes"
        Geom["mujoco:geom_solimp"]
        Body["mujoco:gravcomp"]
        Eq["mujoco:eq_solref"]
    end
    
    Model --> Geom
    Model --> Body
    Model --> Eq
    
    subgraph "Actuator Mapping"
        Act["MJCF Actuator"] -- "ctrl_direct=False" --> JT["control.joint_target_pos"]
        Act -- "ctrl_direct=True" --> CD["control.mujoco.ctrl"]
    end
```
Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:153-324](), [newton/_src/utils/import_mjcf.py:63-77](), [newton/_src/sim/model.py:48-105]()

### Control Modes
- **JOINT_TARGET**: Maps actuation commands to Newton's standard target arrays like `joint_target_pos` [newton/_src/solvers/mujoco/solver_mujoco.py:162]().
- **CTRL_DIRECT**: Maps directly to MuJoCo-native `ctrl` buffers for motors or general actuators [newton/_src/solvers/mujoco/solver_mujoco.py:163]().

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:153-181](), [newton/_src/utils/import_mjcf.py:63-77]()

## Equality Constraints and Tendons

Equality constraints (Connect, Weld, Joint, Mimic) parsed from MJCF are mapped through helper utilities such as `mjc_add_equality_loop_joint()` and `mjc_add_equality_mimic()` [newton/_src/solvers/mujoco/utils.py:109-193](). 
- **Joint/Mimic Equalities**: Omitted polynomial terms default to MuJoCo's `0 1 0 0 0` standard [newton/_src/solvers/mujoco/utils.py:63-70](), [changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md:1](). Equalities between scalar joints become Newton mimic constraints, while other configurations remain as authoritative MuJoCo equality rows with associated custom metadata [newton/_src/solvers/mujoco/utils.py:178-193](), [newton/_src/solvers/mujoco/equality.py:45-202]().
- **Tendons**: Spatial and fixed tendon structures are parsed and converted into Newton's tendon subsystem representations, enabling tendon routing and constraint tracking across supported solvers [newton/_src/sim/builder.py:114]().

Sources: [newton/_src/solvers/mujoco/utils.py:63-193](), [newton/_src/solvers/mujoco/equality.py:45-202](), [changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md:1]()

---

# Page: USD Import

# USD Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- changelog/4386.changed.md
- changelog/4386.fixed.1.md
- changelog/4386.fixed.md
- docs/concepts/actuators.rst
- docs/concepts/usd_parsing.rst
- docs/guide/installation.rst
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/usd/utils.py
- newton/_src/utils/import_usd.py
- newton/_src/utils/import_usd_deformable_cloth.py
- newton/_src/utils/import_usd_deformable_utils.py
- newton/_src/utils/import_usd_deformable_visual.py
- newton/tests/test_actuators.py
- newton/tests/test_import_usd.py
- newton/tests/test_import_usd_deformable_cloth.py

</details>



## Overview
Newton's USD import pipeline ingests Universal Scene Description (`.usd`, `.usda`, `.usdc`) assets into simulation models via `newton.ModelBuilder.add_usd()` [docs/concepts/usd_parsing.rst:29-32](), [newton/_src/utils/import_usd.py:136-177](). It processes standard OpenUSD `UsdPhysics` and `UsdGeom` schemas, applies configurable priority-based schema resolvers to normalize solver-specific attributes, handles collision filtering and groups, and parses experimental particle, cloth, volume, and cable deformable assets [docs/concepts/usd_parsing.rst:32-44](), [newton/_src/utils/import_usd.py:136-177]().

**USD Import Architecture**
```mermaid
graph TB
    Stage["UsdStage"]
    ParseUSD["parse_usd() <br/> newton/_src/utils/import_usd.py"]
    SRM["SchemaResolverManager <br/> newton/_src/usd/schema_resolver.py"]
    SRN["SchemaResolverNewton <br/> newton/_src/usd/schemas.py"]
    MB["ModelBuilder <br/> newton/_src/sim/builder.py"]
    ParseJoint["parse_joint() <br/> newton/_src/usd/_joints.py"]
    ParseColliders["_parse_colliders() <br/> newton/_src/usd/_colliders.py"]
    ApplyGroups["_apply_collision_groups() <br/> newton/_src/usd/_collision_filters.py"]
    Finalize["ModelBuilder.finalize() <br/> newton/_src/sim/builder.py"]
    Model["Model <br/> newton/_src/sim/model.py"]

    Stage --> ParseUSD
    ParseUSD --> SRM
    SRN -- "Priority 1" --> SRM
    SRM --> MB
    MB --> ParseJoint
    MB --> ParseColliders
    ParseColliders --> ApplyGroups
    MB --> Finalize
    Finalize --> Model
```
Sources: `docs/concepts/usd_parsing.rst:6-39]`, `newton/_src/utils/import_usd.py:136-177]`, `newton/_src/usd/schema_resolver.py:46-57]`, `newton/_src/usd/schemas.py:114-121]`, `newton/_src/usd/_joints.py:36-60]`, `newton/_src/usd/_colliders.py:43-75]`, `newton/_src/usd/_collision_filters.py:34-122]`

---

## Schema Resolution System
Standard `UsdPhysics` schemas provide base definitions for rigid bodies (`UsdPhysics.RigidBodyAPI`), collision shapes (`UsdPhysics.CollisionAPI`), joints, and materials [docs/concepts/usd_parsing.rst:15-21](). However, solvers like PhysX and MuJoCo define solver-specific attributes that require mapping [docs/concepts/usd_parsing.rst:23-26]().

`SchemaResolverManager` sequences multiple `SchemaResolver` implementations (such as `SchemaResolverNewton` and `SchemaResolverPhysx`) to resolve properties with priority [docs/concepts/usd_parsing.rst:35-37](), [newton/_src/usd/schema_resolver.py:46-57](), [newton/_src/usd/schemas.py:114-121](). Resolution policies handle properties like joint stiffness (`ke`) and damping (`kd`), converting sentinel values such as `+inf` and `-inf` to solver bounds using helpers like `_resolve_newton_limit_ke()` [newton/_src/usd/_resolution_policy.py:24-56]().

**Schema Resolution Data Flow**
```mermaid
graph LR
    Prim["Usd.Prim"] --> Manager["SchemaResolverManager <br/> newton/_src/usd/schema_resolver.py"]
    Manager --> ResNewton["SchemaResolverNewton <br/> newton/_src/usd/schemas.py"]
    Manager --> ResPhysx["SchemaResolverPhysx <br/> newton/_src/usd/schemas.py"]
    ResNewton --> Policy["_resolve_newton_limit_ke() <br/> newton/_src/usd/_resolution_policy.py"]
    ResPhysx --> Policy
    Policy --> Builder["ModelBuilder <br/> newton/_src/sim/builder.py"]
```
Sources: `docs/concepts/usd_parsing.rst:29-37]`, `newton/_src/usd/schema_resolver.py:46-57]`, `newton/_src/usd/schemas.py:114-121]`, `newton/_src/usd/_resolution_policy.py:24-56]`

---

## Articulations and Joint Parsing
Joints are extracted via `parse_joint()`, which processes parent-child articulation topologies, body transforms, limits, and actuator properties [docs/concepts/usd_parsing.rst:32-38](), [newton/_src/usd/_joints.py:36-133](). 

The `_UsdJointProperties` data structure collects sampled joint limit gains, armature, friction, damping, and velocity limits across resolvers [newton/_src/usd/_resolution_policy.py:125-185](). The importer converts authored degree-based angular values into radians internally [docs/concepts/usd_parsing.rst:40-44]().

Sources: `docs/concepts/usd_parsing.rst:40-44]`, `newton/_src/usd/_joints.py:36-175]`, `newton/_src/usd/_resolution_policy.py:125-185]`

---

## Collision Groups and Filtering
Collision shapes are processed via `_parse_colliders()`, which registers geometry types, material bindings (friction, restitution, contact stiffness/damping), and collision attributes [newton/_src/usd/_colliders.py:43-75]().

Filtering is resolved in two distinct passes:
1. `_apply_collision_groups()` evaluates `UsdPhysics.CollisionGroup` memberships and populates filter bitmasks or exclusion pairs [newton/_src/usd/_collision_filters.py:34-110]().
2. `_apply_filtered_pairs()` translates `physics:filteredPairs` relationships into explicit shape-level ignore rules [newton/_src/usd/_collision_filters.py:111-182]().

Additionally, signed distance field (SDF) parameters (`newton:sdfMaxResolution`, `newton:sdfNarrowBandInner`, `newton:sdfTextureFormat`) are parsed onto shape prims and deferred until `ModelBuilder.finalize()` [newton/tests/test_sdf_usd.py:91-144]().

Sources: `newton/_src/usd/_colliders.py:43-75]`, `newton/_src/usd/_collision_filters.py:34-183]`, `newton/tests/test_sdf_usd.py:91-144]`

---

## Particle and Deformable Asset Import
Newton supports particle sets and deformable assets through experimental schema extensions [docs/concepts/usd_parsing.rst:40-55]().

* **MPM Particle Import:** `UsdGeom.Points` prims governed by `NewtonPointsDeformableSimAPI` and `NewtonMPMSceneAPI` are parsed into particle buffers, incorporating `points`, `velocities`, `widths`, `physics:masses`, and `NewtonMPMMaterialAPI` parameters (e.g., Young's modulus, Poisson's ratio, elastic damping) [docs/concepts/usd_parsing.rst:56-88]().
* **Cloth and Volume Deformables:** `PhysicsSurfaceDeformableSimAPI` polygon meshes are imported as cloth elements via `_deformable_import_cloth()`, importing membrane properties, triangle topology, element thicknesses, and material color/opacity primvars [newton/_src/utils/import_usd_deformable_cloth.py:4-10](), [changelog/4386.fixed.md:1](). Volumetric tet-mesh deformables are processed analogously [newton/_src/utils/import_usd_deformable_volume.py:1-20]().
* **Cable and Rod Import:** Linear `UsdGeom.BasisCurves` are parsed into rod models via `_deformable_import_cable()`, utilizing element array validation helpers like `_read_deformable_element_array()` [newton/_src/utils/import_usd_deformable_cable.py:1-20](), [newton/_src/utils/import_usd_deformable_utils.py:92-176]().
* **Visual Graphics Integration:** Un-tagged graphics meshes under deformable bodies are bound to simulation geometries using `_deformable_import_visual()` and `_record_cable_visual_bind_poses()` [newton/_src/utils/import_usd_deformable_visual.py:1-128]().

**Deformable Import Architecture**
```mermaid
graph TB
    Context["_DeformableImportContext <br/> newton/_src/utils/import_usd_deformable_utils.py"]
    Scout["_scout_deformable_prims() <br/> newton/_src/utils/import_usd_deformable_utils.py"]
    Cloth["_deformable_import_cloth() <br/> newton/_src/utils/import_usd_deformable_cloth.py"]
    Volume["_deformable_import_volume() <br/> newton/_src/utils/import_usd_deformable_volume.py"]
    Cable["_deformable_import_cable() <br/> newton/_src/utils/import_usd_deformable_cable.py"]
    Visual["_deformable_import_visual() <br/> newton/_src/utils/import_usd_deformable_visual.py"]
    MB["ModelBuilder <br/> newton/_src/sim/builder.py"]

    Context --> Scout
    Scout --> Cloth
    Scout --> Volume
    Scout --> Cable
    Cloth --> MB
    Volume --> MB
    Cable --> MB
    Scout --> Visual
    Visual --> MB
```
Sources: `docs/concepts/usd_parsing.rst:40-128]`, `newton/_src/utils/import_usd_deformable_utils.py:1-11]`, `newton/_src/utils/import_usd_deformable_cloth.py:4-10]`, `newton/_src/utils/import_usd_deformable_visual.py:1-128]`, `newton/_src/utils/import_usd.py:56-74]`

---

# Page: URDF Import

# URDF Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



This page documents Newton's URDF (Unified Robot Description Format) import system, which parses URDF XML files and constructs simulation models. For MJCF import, see [3.1.1](). For USD import, see [3.1.2](). For general model construction concepts, see [2.1]().

## Overview

The URDF import system converts robot descriptions from URDF XML format into Newton's internal representation via the `ModelBuilder` API. URDF organizes robots as a tree of rigid bodies (links) connected by joints, with associated geometry, inertial properties, and material definitions.

**Entry Point**: `parse_urdf()` function in `[newton/_src/utils/import_urdf.py:62-84]().`

**Primary Use Cases**:
- Importing robot models from ROS/ROS2 ecosystems.
- Loading standard robot descriptions (URDF is widely supported).
- Hierarchical model composition using the `parent_body` parameter.

Sources: `[newton/_src/utils/import_urdf.py:62-168]()`, `[newton/_src/sim/builder.py:100-180]()`

## URDF Structure and Newton Mapping

The following diagram illustrates how URDF XML elements are mapped to Newton `ModelBuilder` API calls.

### URDF to Newton Entity Mapping
```mermaid
graph TB
    subgraph "URDF XML Structure"
        Robot["<robot> Root element"]
        Link1["<link name='base'> Rigid body definition"]
        Link2["<link name='arm'> Rigid body definition"]
        Joint["<joint name='j1' type='revolute'> Kinematic connection"]
        
        Inertial["<inertial> mass, COM, inertia"]
        Visual["<visual> appearance geometry"]
        Collision["<collision> physics geometry"]
        
        Geometry["<geometry> box, sphere, cylinder, mesh"]
        Material["<material> color, texture"]
        Origin["<origin xyz='...' rpy='...'> local transform"]
        
        Robot --> Link1
        Robot --> Link2
        Robot --> Joint
        Link1 --> Inertial
        Link1 --> Visual
        Link1 --> Collision
        Visual --> Geometry
        Visual --> Material
        Visual --> Origin
        Collision --> Geometry
    end
    
    subgraph "Newton ModelBuilder"
        Builder["ModelBuilder"]
        Body["add_body() / add_link()"]
        JointAPI["add_joint_revolute() / add_joint_prismatic() / add_joint_fixed()"]
        Shape["add_shape_box() / add_shape_sphere() / add_shape_mesh()"]
        Articulation["add_articulation()"]
        
        Builder --> Body
        Builder --> JointAPI
        Builder --> Shape
        Builder --> Articulation
    end
    
    Link1 -.-> Body
    Link2 -.-> Body
    Joint -.-> JointAPI
    Geometry -.-> Shape
    Inertial -.-> Body
```

Sources: `[newton/_src/utils/import_urdf.py:62-168]().`

**Mapping Details**:

| URDF Element | Newton API | Notes |
|--------------|-----------|-------|
| `<link>` | `add_body()` / `add_link()` | Creates rigid body with mass and inertia |
| `<joint type="revolute">` | `add_joint_revolute()` | 1-DOF rotational joint |
| `<joint type="prismatic">` | `add_joint_prismatic()` | 1-DOF translational joint |
| `<joint type="continuous">` | `add_joint_revolute()` | Unlimited rotation (no limits) |
| `<joint type="fixed">` | `add_joint_fixed()` | 0-DOF weld |
| `<joint type="floating">` | `add_joint_free()` | 6-DOF free motion |
| `<visual><geometry>` | `add_shape_*()` | Visual geometry (no collision) |
| `<collision><geometry>` | `add_shape_*()` | Collision geometry |
| `<inertial>` | Body mass/COM/inertia | Inertial properties |

Sources: `[newton/_src/utils/import_urdf.py:62-168]()`, `[newton/_src/sim/builder.py:2840-2882]().`

## Function Signature and Parameters

The primary interface is `parse_urdf`, which handles the orchestration of the parsing pipeline.

```python
def parse_urdf(
    builder: ModelBuilder,
    source: str,
    *,
    xform: Transform | None = None,
    floating: bool | None = None,
    base_joint: dict | None = None,
    parent_body: int = -1,
    # ... additional parameters
)
```

### Base Joint Configuration

The `floating`, `base_joint`, and `parent_body` parameters control how the root link connects to the world or parent body. Newton validates these parameters via `_validate_base_joint_params`.

| Configuration | Result |
|--------------|--------|
| `floating=None, parent_body=-1` | FIXED joint to world (URDF default) `[newton/_src/utils/import_urdf.py:102]()` |
| `floating=True, parent_body=-1` | FREE joint to world (6 DOF) `[newton/_src/utils/import_urdf.py:103]()` |
| `floating=False, parent_body=-1` | FIXED joint to world (explicit) `[newton/_src/utils/import_urdf.py:105]()` |
| `base_joint={...}, parent_body=-1` | Custom joint to world `[newton/_src/utils/import_urdf.py:108]()` |
| `floating=False, parent_body=<idx>` | FIXED joint to parent body `[newton/_src/utils/import_urdf.py:151]()` |
| `base_joint={...}, parent_body=<idx>` | Custom joint to parent body `[newton/_src/utils/import_urdf.py:154]()` |

Sources: `[newton/_src/utils/import_urdf.py:62-164]().`

### Key Parameters

| Parameter | Type | Default | Description |
|-----------|------|---------|-------------|
| `source` | `str` | Required | URDF file path or XML string content `[newton/_src/utils/import_urdf.py:89]()` |
| `scale` | `float` | `1.0` | Uniform scale factor applied to all lengths `[newton/_src/utils/import_urdf.py:165]()` |
| `up_axis` | `AxisType` | `Axis.Z` | URDF up-axis (for capsule/cylinder orientation) `[newton/_src/utils/import_urdf.py:173]()` |
| `parse_visuals_as_colliders` | `bool` | `False` | Use `<visual>` geometry for collision `[newton/_src/utils/import_urdf.py:167]()` |
| `ignore_inertial_definitions` | `bool` | `False` | Compute inertia from geometry instead `[newton/_src/utils/import_urdf.py:176]()` |
| `joint_ordering` | `str \| None` | `"dfs"` | Joint tree traversal: `"dfs"`, `"bfs"`, or `None` `[newton/_src/utils/import_urdf.py:177]()` |
| `collapse_fixed_joints` | `bool` | `False` | Merge fixed joints into parent bodies `[newton/_src/utils/import_urdf.py:179]()` |

Sources: `[newton/_src/utils/import_urdf.py:62-184]().`

## Parsing Pipeline

The pipeline follows a structured data flow from raw XML to a finalized `Articulation` in Newton.

### URDF Import Data Flow
```mermaid
graph TD
    Start["parse_urdf()"]
    ValidateParams["_validate_base_joint_params"]
    LoadXML["Load URDF XML"]
    
    ResolveURIs["_resolve_robotics_uri"]
    ParseRobot["Parse <robot>"]
    
    subgraph "Link Processing"
        ExtractLinks["Extract <link>"]
        ParseInertial["Parse <inertial>"]
        ParseVisual["Parse <visual>"]
        ParseCollision["Parse <collision>"]
        CreateBodies["builder.add_body()"]
    end
    
    subgraph "Joint Processing"
        ExtractJoints["Extract <joint>"]
        BuildGraph["Build parent-child graph"]
        TopoSort["topological_sort"]
        CreateJoints["builder.add_joint_*()"]
    end
    
    subgraph "Finalization"
        CustomAttrs["parse_custom_attributes"]
        BaseJoint["Add base joint"]
        SelfCollision["Configure collision filtering"]
        CollapseFixed["collapse_fixed_joints"]
        CreateArtic["builder.add_articulation()"]
    end
    
    Start --> ValidateParams
    ValidateParams --> LoadXML
    LoadXML --> ResolveURIs
    ResolveURIs --> ParseRobot
    ParseRobot --> ExtractLinks
    ParseRobot --> ExtractJoints
    
    ExtractLinks --> ParseInertial
    ParseInertial --> ParseVisual
    ParseVisual --> ParseCollision
    ParseCollision --> CreateBodies
    
    ExtractJoints --> BuildGraph
    BuildGraph --> TopoSort
    TopoSort --> CreateJoints
    
    CreateBodies --> CustomAttrs
    CreateJoints --> CustomAttrs
    CustomAttrs --> BaseJoint
    BaseJoint --> SelfCollision
    SelfCollision --> CollapseFixed
    CollapseFixed --> CreateArtic
    CreateArtic --> End["Return"]
```

Sources: `[newton/_src/utils/import_urdf.py:62-84]().`, `[newton/_src/utils/topology.py:31]().`, `[newton/_src/utils/import_utils.py:24-25]().`

## Link Import (Rigid Bodies)

### Inertial Properties

URDF `<inertial>` elements define mass, center of mass, and inertia tensor. Newton constructs a 3x3 inertia matrix from the six unique components (`ixx`, `ixy`, `ixz`, `iyy`, `iyz`, `izz`) and applies any rotational offset from the `<origin>` element.

If `ignore_inertial_definitions` is set to `True`, Newton will compute inertia from geometry instead `[newton/_src/utils/import_urdf.py:176]().`

Sources: `[newton/_src/utils/import_urdf.py:176]().`

### Geometry Import

URDF supports primitives (Box, Sphere, Cylinder, Capsule) and Meshes.

| URDF Type | Newton Call | Parameter Mapping |
|-----------|------------|-------------------|
| `<box size="x y z">` | `add_shape_box()` | `hx=x/2, hy=y/2, hz=z/2` |
| `<sphere radius="r">` | `add_shape_sphere()` | `radius=r` |
| `<cylinder radius="r" length="l">` | `add_shape_cylinder()` | `radius=r, half_height=l/2` |
| `<capsule radius="r" length="l">` | `add_shape_capsule()` | `radius=r, half_height=l/2` |
| `<mesh filename="..." scale="...">` | `add_shape_mesh()` | Load from file, apply scale |

**Mesh Loading**: Newton uses `load_meshes_from_file` to handle external mesh assets like `.obj`, `.stl`, or `.dae` `[newton/_src/utils/import_urdf.py:29]().`

Sources: `[newton/_src/utils/import_urdf.py:29]().`, `[newton/_src/utils/import_urdf.py:167-172]().`

## Joint Import

### Joint Configuration

URDF joints specify parent-child relationships and local frames. Newton parses these to set `parent_xform` and joint axes.

**Parsed Attributes**:
- **Parent/Child**: Resolved from link names.
- **Dynamics**: Damping and friction are mapped to the joint's physical properties.
- **Limits**: Lower, upper, effort, and velocity limits are parsed from the `<limit>` tag.

Sources: `[newton/_src/utils/import_urdf.py:62-184]().`

### Joint Actuation

Newton infers actuator mode from gains and limits:
- **POSITION_VELOCITY**: Can be forced using `force_position_velocity_actuation=True` `[newton/_src/utils/import_urdf.py:182]().`
- **EFFORT**: Default mode if limits are present but gains are zero.

Sources: `[newton/_src/utils/import_urdf.py:62-184]().`

## URI Resolution

URDF files reference external resources (meshes, textures) via URIs. Newton uses a resolution logic to find these files on disk or download them.

- **Package URIs**: Require `resolve_robotics_uri_py` package `[newton/_src/utils/import_urdf.py:37-39]().`
- **HTTP URIs**: Downloaded to temporary files via `download_asset_tmpfile()` `[newton/_src/utils/import_urdf.py:51-59]().`
- **Relative Paths**: Resolved relative to the directory containing the URDF file.

Sources: `[newton/_src/utils/import_urdf.py:37-59]().`

## Joint Tree Traversal

Newton reorders joints for efficient simulation using topological sorting `[newton/_src/utils/topology.py:31]().`

| Mode | Description |
|------|-------------|
| `"dfs"` (default) | Depth-first search traversal `[newton/_src/utils/import_urdf.py:77]().` |
| `"bfs"` | Breadth-first search traversal `[newton/_src/utils/import_urdf.py:77]().` |
| `None` | Preserve the order as defined in the XML file `[newton/_src/utils/import_urdf.py:77]().` |

Sources: `[newton/_src/utils/import_urdf.py:77]()`, `[newton/_src/utils/topology.py:31]().`

## Advanced Features

### Fixed Joint Collapsing

When `collapse_fixed_joints=True`, Newton merges child bodies into parent bodies if they are connected by a fixed joint. This reduces the number of degrees of freedom in the simulation `[newton/_src/utils/import_urdf.py:79]().`

Sources: `[newton/_src/utils/import_urdf.py:79]().`

### Collision Filtering

- **Self-Collisions**: Controlled by `enable_self_collisions`. If `True`, self-collisions are enabled for the imported articulation `[newton/_src/utils/import_urdf.py:75]().`

Sources: `[newton/_src/utils/import_urdf.py:75]().`

### Custom Attributes

URDF import supports custom attributes through the `parse_custom_attributes()` utility. This allows users to include solver-specific or user-defined properties in the URDF XML that Newton will recognize and store `[newton/_src/utils/import_utils.py:25]().`

Sources: `[newton/_src/utils/import_urdf.py:75-80]()`, `[newton/_src/utils/import_utils.py:25]().`

---

# Page: Deformable Asset Import (Cloth, Volume, Cable)

# Deformable Asset Import (Cloth, Volume, Cable)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/4386.changed.md
- changelog/4386.fixed.1.md
- changelog/4386.fixed.md
- changelog/4695.added.md
- changelog/4695.fixed.md
- docs/concepts/usd_parsing.rst
- newton/_src/usd/utils.py
- newton/_src/utils/import_usd_deformable_attachments.py
- newton/_src/utils/import_usd_deformable_cloth.py
- newton/_src/utils/import_usd_deformable_utils.py
- newton/_src/utils/import_usd_deformable_visual.py
- newton/tests/_usd_deformable_test_utils.py
- newton/tests/test_import_usd.py
- newton/tests/test_import_usd_deformable_attachments.py
- newton/tests/test_import_usd_deformable_cable.py
- newton/tests/test_import_usd_deformable_cloth.py

</details>



## Purpose and Scope

This document details the Universal Scene Description (USD) deformable asset import pipeline implemented in `newton.ModelBuilder.add_usd`. Newton supports importing curve-deformable assets (cables and rods from `UsdGeom.BasisCurves`), volumetric bodies (soft bodies from `UsdGeom.TetMesh`), and surface-deformable assets (cloth from `UsdGeom.Mesh`), alongside proposal-based `PhysicsAttachment` constraints, visual mesh skinning (`PhysicsDeformablePoseAPI`), and `PhysicsElementCollisionFilter` rules.

Sources: `docs/concepts/usd_parsing.rst()`, `newton/_src/utils/import_usd_deformable_utils.py()`, `newton/_src/utils/import_usd_deformable_cloth.py()`

---

## Architecture and Data Flow of Deformable Imports

The USD import pipeline evaluates deformable assets during stage traversal via family-specific import passes managed through `_DeformableImportContext` defined in `newton/_src/utils/import_usd_deformable_utils.py`. When `ModelBuilder.add_usd()` runs, it dispatches prims to specialized sub-modules for cables, volumes, cloth, attachments, and visual skins, coordinating material resolution, mass distribution, and joint welding.

```mermaid
graph TD
    AddUSD["ModelBuilder.add_usd"] --> Context["_DeformableImportContext"]
    Context --> CablePass["import_usd_deformable_cable.py"]
    Context --> VolumePass["import_usd_deformable_volume.py"]
    Context --> ClothPass["import_usd_deformable_cloth.py"]
    Context --> AttachPass["import_usd_deformable_attachments.py"]
    Context --> VisualPass["import_usd_deformable_visual.py"]
    
    CablePass --> AddRod["ModelBuilder.add_rod"]
    VolumePass --> AddSoft["ModelBuilder.add_soft_mesh"]
    ClothPass --> AddCloth["ModelBuilder.add_cloth_mesh"]
    VisualPass --> AddVisual["ModelBuilder.add_deformable_visual_mesh"]

    subgraph CodeEntitySpace["Code Entity Space"]
        AddUSD
        Context
        CablePass
        VolumePass
        ClothPass
        AttachPass
        VisualPass
        AddRod
        AddSoft
        AddCloth
        AddVisual
    end

    class AddUSD,Context,CablePass,VolumePass,ClothPass,AttachPass,VisualPass,AddRod,AddSoft,AddCloth,AddVisual codeNode;
```

Sources: `newton/_src/utils/import_usd_deformable_utils.py()`, `newton/_src/utils/import_usd_deformable_cloth.py()`, `newton/_src/utils/import_usd_deformable_attachments.py()`, `newton/_src/utils/import_usd_deformable_visual.py()`

---

## Cable and Curve-Deformable Import (Rods)

Linear `UsdGeom.BasisCurves` prims carrying `PhysicsCurvesDeformableSimAPI` are imported as rods (chains of capsule bodies joined by rod and ball joints), compatible with solvers supporting curve/rod elements.

### Key Parsing Steps and Functions
1. **Topology & Thickness**: The importer reads `points`, `curveVertexCounts`, and thickness attributes (`curvesThickness` or legacy `thickness`) across constant, curve, or segment element types via `_read_deformable_element_array` [newton/_src/utils/import_usd_deformable_utils.py:92-181]().
2. **Contact & Material Resolution**: Cable contact parameters (friction, restitution, stiffness, and damping) are resolved via helper routines delegating to rigid collider material policies.
3. **Graph Welding**: `PhysicsAttachment` junctions between curve endpoints are resolved into shared rod graphs using union-find structures (`_UnionFind`), building unified articulation systems.

```mermaid
graph TD
    BasisCurves["UsdGeom.BasisCurves"] --> ReadTopo["_read_deformable_element_array"]
    ReadTopo --> ResolveMat["_resolve_cable_contact"]
    ResolveMat --> BuildRod["ModelBuilder.add_rod"]
    BuildRod --> ShapeList["path_cable_map"]

    subgraph CodeEntitySpace["Code Entity Space"]
        BasisCurves
        ReadTopo
        ResolveMat
        BuildRod
        ShapeList
    end

    class BasisCurves,ReadTopo,ResolveMat,BuildRod,ShapeList codeNode;
```

Sources: `newton/_src/utils/import_usd_deformable_utils.py()`, `newton/_src/utils/import_usd_deformable_cloth.py()`, `newton/tests/test_import_usd_deformable_cable.py()`

---

## Volumetric Bodies and TetMesh Ingestion

Volumetric soft bodies are ingested from `UsdGeom.TetMesh` primitives annotated with `PhysicsVolumeDeformableSimAPI`. The volume importer bypasses non-simulation graphics geometry and maps valid tetrahedral meshes to soft body simulation structures via `ModelBuilder.add_soft_mesh`.

### Volumetric Import Workflow
* **Mesh Caching**: Caches and validates tetrahedral topologies using `get_tetmesh_cached()`, rejecting malformed or out-of-range tetrahedron indices with a warning [newton/_src/utils/import_usd_deformable_volume.py()()].
* **Custom Attributes**: Ingests registered custom attributes across `PARTICLE`, `TETRAHEDRON`, and `TRIANGLE` frequencies.
* **Mass & Density**: Resolves density via `_resolve_deformable_density()` and applies particle masses using `_apply_particle_masses()` [newton/_src/utils/import_usd_deformable_utils.py()()].

Sources: `docs/concepts/usd_parsing.rst()`, `newton/_src/utils/import_usd_deformable_utils.py()`

---

## Cloth and Surface Deformables

Surface deformables utilize `UsdGeom.Mesh` primitives marked with `PhysicsSurfaceDeformableSimAPI`. The importer extracts vertices, faces, vertex counts, and bending constraints, mapping them into Newton's cloth data structures (`ModelBuilder.add_cloth_mesh`) [newton/_src/utils/import_usd_deformable_cloth.py()()].

### Material, Thickness, and Appearance Mapping
* **Triangulation**: Quad and n-gon faces are fan-triangulated via `fan_triangulate_faces()` to ensure compatibility with triangular cloth elements [newton/_src/usd/_mesh_loading.py()()].
* **Thickness and Moduli**: Surface thicknesses are resolved via `_surface_thickness_samples()`, and structural stretch, shear, and bend stiffnesses are computed through `_resolve_surface_structural_stiffnesses()` [newton/_src/utils/import_usd_deformable_cloth.py:69-172]().
* **Color and Opacity**: Display colors and opacities are imported from bound materials (evaluating `UsdPreviewSurface` shaders) or `displayColor`/`displayOpacity` primvars onto every generated triangle [newton/_src/utils/import_usd_deformable_cloth.py()()]. Graphics materials bound to `GeomSubset`s are ignored with a logged warning [newton/_src/utils/import_usd_deformable_cloth.py()()].

Sources: `newton/_src/utils/import_usd_deformable_cloth.py()`, `newton/_src/usd/_mesh_loading.py()`, `changelog/4386.fixed.md()`

---

## Deformable Attachments and Element Collision Filters

Newton parses USD `PhysicsAttachment` and `PhysicsElementCollisionFilter` primitives to link deformable bodies or suppress self-collisions between specific elements [newton/_src/utils/import_usd_deformable_attachments.py()()].

* **Attachments**: Point-to-point or point-to-transform attachments generate constraints or ball joints between cables/cloth/volume particles and rigid bodies or xform targets (`_deformable_import_attachments`) [newton/_src/utils/import_usd_deformable_attachments.py:37-159](). Infinite stiffness (`math.inf`) or unauthored stiffness selects hard joint constraints [newton/_src/utils/import_usd_deformable_attachments.py()()].
* **Collision Filters**: `PhysicsElementCollisionFilter` prims populate shape collision filter pairs on the builder to restrict collisions between paired curve or surface elements.

Sources: `newton/_src/utils/import_usd_deformable_attachments.py()`, `newton/tests/test_import_usd_deformable_attachments.py()`

---

# Page: Creating Models Programmatically

# Creating Models Programmatically

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py
- newton/tests/test_tendon_builder.py

</details>



This page describes how to construct simulation models from scratch using the `ModelBuilder` API [newton/_src/sim/builder.py:150](). For importing models from external file formats (URDF, MJCF, USD), see Importing Models from External Formats. For detailed information about shape types and geometry definitions, see Geometry System and Shapes.

## ModelBuilder Overview

The `ModelBuilder` class is the primary helper for building simulation models at runtime [newton/_src/sim/builder.py:150](). It represents the scene using standard Python data structures which are convenient for construction but unsuitable for high-performance simulation. Calling `finalize()` converts these structures into a simulation-ready, immutable `Model` object [newton/_src/sim/builder.py:102]().

### Construction Data Flow

```mermaid
graph LR
    ModelBuilder["ModelBuilder()"] -->|"add_body()<br/>add_shape_box()<br/>add_joint_revolute()<br/>add_particle()"| BuilderEntities["Builder Entities"]
    BuilderEntities -->|"Optional:<br/>color()<br/>replicate()"| IntermediateProcessing["Intermediate Processing"]
    IntermediateProcessing -->|"finalize(device)"| ModelFinal["Model (Immutable wp.array)"]
```
Sources: [newton/_src/sim/builder.py:150-200](), [newton/_src/sim/model.py:43-56]()

---

## Creating Rigid Bodies and Links

Newton distinguishes between **bodies** and **links** in its construction API. While they share the same underlying representation, the naming helps distinguish between standalone objects and members of an articulation.

### Bodies vs Links

| Method | Purpose | Typical Usage |
|--------|---------|---------------|
| `add_body()` | Generic rigid body | Free-floating objects, static obstacles, ground plane [newton/examples/basic/example_basic_shapes.py:57]() |
| `add_link()` | Articulated body member | Robot links, kinematic chains, mechanisms [newton/tests/test_mujoco_solver.py:66]() |

Both methods accept parameters for physical properties:
- `xform`: The initial pose (transform) of the body [newton/_src/sim/builder.py:93]().
- `mass`: The mass of the body in kg [newton/tests/test_mujoco_solver.py:101]().
- `inertia`: The 3x3 inertia tensor [newton/tests/test_mujoco_solver.py:101]().
- `com`: The center of mass relative to the body frame [newton/tests/test_mujoco_solver.py:101]().

**Mass and Inertia Properties**
Newton can either accept explicit inertia tensors or compute them automatically from attached shapes. If shapes with non-zero `density` are added to a body with zero mass, Newton computes the aggregate inertia during `finalize()` [newton/_src/sim/builder.py:39-48]().

Sources: [newton/_src/sim/builder.py:93-115](), [newton/tests/test_mujoco_solver.py:101-105](), [newton/examples/basic/example_basic_shapes.py:57-82]()

---

## Adding Shapes and Geometry Mapping

Shapes define collision geometry, visual representation, and volume for mass computation. Each shape is attached to a body (or body `-1` for the static world) [newton/examples/basic/example_basic_shapes.py:58]().

### Geometry API Mapping

```mermaid
graph TB
    subgraph NaturalLanguageSpace["Natural Language Space (Geometry)"]
        Box["Box"]
        Sphere["Sphere"]
        Capsule["Capsule"]
        Cylinder["Cylinder"]
        Ellipsoid["Ellipsoid"]
        MeshGeo["Mesh/3D Model"]
    end
    
    subgraph CodeEntitySpace["Code Entity Space (ModelBuilder API)"]
        AddBox["add_shape_box()"]
        AddSphere["add_shape_sphere()"]
        AddCapsule["add_shape_capsule()"]
        AddCylinder["add_shape_cylinder()"]
        AddEllipsoid["add_shape_ellipsoid()"]
        AddMesh["add_shape_mesh()"]
    end
    
    Box --- AddBox
    Sphere --- AddSphere
    Capsule --- AddCapsule
    Cylinder --- AddCylinder
    Ellipsoid --- AddEllipsoid
    MeshGeo --- AddMesh
```
Sources: [newton/_src/sim/builder.py:39-48](), [newton/examples/basic/example_basic_shapes.py:40-90]()

### Shape Configuration
The `ShapeConfig` object (or `default_shape_cfg`) controls physical properties:
- `mu`: Friction coefficient [newton/examples/basic/example_basic_shapes.py:40]().
- `ke` / `kd`: Contact stiffness and damping [newton/examples/basic/example_basic_shapes.py:43-44]().
- `flags`: Controls if the shape is visible or collidable using `ShapeFlags` [newton/tests/test_import_mjcf.py:90-96]().

Sources: [newton/_src/sim/builder.py:39-48](), [newton/examples/basic/example_basic_shapes.py:40-90](), [newton/tests/test_import_mjcf.py:85-106]()

---

## Defining Joints and Articulations

Joints constrain the relative motion between a `parent` body and a `child` body [newton/tests/test_mujoco_solver.py:102]().

### Joint API Mapping

```mermaid
graph TB
    subgraph JointNatural["Natural Language Space (Joints)"]
        FixedJoint["Fixed Constraint"]
        RevoluteJoint["Hinge / Revolute Joint"]
        PrismaticJoint["Slider / Prismatic Joint"]
        BallJoint["Ball-and-Socket Joint"]
        FreeJoint["Free Floating Joint"]
    end
    
    subgraph JointCode["Code Entity Space (ModelBuilder API)"]
        AddFixed["add_joint_fixed()"]
        AddRev["add_joint_revolute()"]
        AddPris["add_joint_prismatic()"]
        AddBall["add_joint_ball()"]
        AddFree["add_joint_free()"]
    end
    
    FixedJoint --- AddFixed
    RevoluteJoint --- AddRev
    PrismaticJoint --- AddPris
    BallJoint --- AddBall
    FreeJoint --- AddFree
```
Sources: [newton/_src/sim/enums.py:58-62](), [newton/tests/test_mujoco_solver.py:68-102]()

### Joint Types

| Joint Type | Method | Degrees of Freedom |
|------------|--------|--------------------|
| **Fixed** | `add_joint_fixed()` | 0 |
| **Revolute** | `add_joint_revolute()` | 1 (Rotation) [newton/tests/test_mujoco_solver.py:102]() |
| **Prismatic** | `add_joint_prismatic()` | 1 (Translation) [newton/tests/test_model.py:146]() |
| **Ball** | `add_joint_ball()` | 3 (Rotation) [CHANGELOG.md:24]() |
| **Free** | `add_joint_free()` | 6 (3 Trans + 3 Rot) [newton/tests/test_mujoco_solver.py:68]() |

**Joint Frames and Targets**
Joints are defined by transforms relative to the parent and child body frames. Newton supports joint damping via `add_joint_ball(damping=...)` [CHANGELOG.md:24]().

**Creating Articulations**
An articulation is a group of joints forming a kinematic tree. Use `add_articulation(joint_indices)` to group joints [newton/tests/test_mujoco_solver.py:69](). This is required for solvers that use recursive dynamics or specialized multi-body algorithms.

Sources: [newton/_src/sim/enums.py:58-62](), [newton/tests/test_mujoco_solver.py:68-102](), [newton/tests/test_model.py:127-158](), [CHANGELOG.md:24]()

---

## Constructing Tendons

Newton provides programmatic support for building tendons via `add_tendon()`, which accepts a sequence of `TendonGuide` objects [newton/tests/test_tendon_builder.py:22-26]() to define multi-point pathways spanning bodies or fixed world coordinates (`body=-1`) [newton/tests/test_tendon_builder.py:24-25]().

### Tendon Builder API Mapping

```mermaid
graph TB
    subgraph TendonNatural["Natural Language Space (Tendons)"]
        TendonPath["Multi-body Tendon Path"]
        TendonSegment["Tendon Segments & Spans"]
        WorldGuide["Fixed World Guides"]
    end
    
    subgraph TendonCode["Code Entity Space (ModelBuilder API)"]
        AddTendon["add_tendon()"]
        TendonGuideClass["TendonGuide()"]
        AddWorld["add_world() / replicate()"]
    end
    
    TendonPath --- AddTendon
    TendonSegment --- TendonGuideClass
    WorldGuide --- AddWorld
```
Sources: [newton/_src/sim/builder.py:114](), [newton/tests/test_tendon_builder.py:20-56]()

Each guide can specify spatial offsets, axes, and span-level attributes such as compliance, damping, or rest length [newton/tests/test_tendon_builder.py:81](). The first guide defines the origin and cannot take incoming-span parameters [newton/tests/test_tendon_builder.py:77-84]().

Sources: [newton/_src/sim/builder.py:114](), [newton/tests/test_tendon_builder.py:17-133]()

---

## World Organization and Replication

`ModelBuilder` supports organizing entities into independent "worlds" for parallelizing simulations [CHANGELOG.md:25]().

### Replication API
The `replicate()` method clones a `ModelBuilder` containing a single world $N$ times. It supports an explicit `xforms` argument for positioning replicated worlds [CHANGELOG.md:17]().

```python
# Replicate a robot 100 times with explicit offsets
builder.replicate(robot_builder, world_count=100, xforms=world_offsets)
```

Sources: [newton/_src/sim/builder.py:202-208](), [CHANGELOG.md:17]()

---

## Finalizing the Model

The `finalize()` method performs the final assembly:
1. Validates the kinematic tree and inertia properties [newton/_src/sim/builder.py:50]().
2. Computes aggregate mass properties for bodies from their shapes.
3. Allocates `wp.array` buffers on the target `device` [newton/tests/test_mujoco_solver.py:79]().
4. Builds Shape BVHs based on configuration settings [CHANGELOG.md:23]().

```python
model = builder.finalize(device="cuda")
```

Sources: [newton/_src/sim/builder.py:70-71](), [newton/tests/test_mujoco_solver.py:79-83](), [CHANGELOG.md:23]()

---

# Page: Geometry System and Shapes

# Geometry System and Shapes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+body-pair-contact-reduction-6c1d2e8a.added.md
- changelog/+convex-hull-winding-7b2f5772.changed.md
- changelog/+convex-hull-winding-7b2f5772.fixed.md
- changelog/+small-hull-refinement-4bc239d1.fixed.md
- docs/concepts/collisions.rst
- docs/concepts/determinism.rst
- newton/_src/geometry/_convex_cache.py
- newton/_src/geometry/contact_reduction_body_pairs.py
- newton/_src/geometry/contact_reduction_global.py
- newton/_src/geometry/narrow_phase.py
- newton/_src/geometry/utils.py
- newton/_src/sim/contacts.py
- newton/_src/solvers/coupled/solver_coupled.py
- newton/_src/solvers/featherstone/solver_featherstone.py
- newton/tests/test_coupled_solver.py
- newton/tests/test_remesh_convex_hull.py

</details>



## Purpose and Scope

This page documents Newton's geometry system, detailing supported geometric types (`GeoType`), analytical primitive shapes, mesh data structures and convex hull utilities, mesh caches, Bounding Volume Hierarchies (BVH), signed distance fields (SDFs), heightfields, procedural terrain generation, broad-phase bounding radius computations (`compute_shape_radius`), and collision properties.

Sources: [newton/_src/geometry/types.py:70-131](), [newton/_src/geometry/utils.py:25-130]()

---

## Geometry Type Enumeration (`GeoType`)

Newton classifies geometric shapes into an integer enumeration, `GeoType`, which governs narrow-phase collision dispatch, raycasting, and rendering pipelines [newton/_src/geometry/types.py:70-131](). Shapes are divided into analytical primitives (defined by mathematical parameters) and explicit data-driven structures (meshes and heightfields).

```mermaid
graph TB
    subgraph "Natural Language Space"
        PrimitiveShapes["Analytical Primitives<br/>(Sphere, Box, Cylinder, etc.)"]
        ExplicitShapes["Explicit Data-Driven<br/>(TriMesh, ConvexMesh, Heightfield)"]
        Specialized["Specialized Volumes<br/>(Gaussian, Plane)"]
    end

    subgraph "Code Entity Space: GeoType Enum"
        GT["GeoType (IntEnum)<br/>[newton/_src/geometry/types.py:70-131]"]
        Primitives["SPHERE(3), CAPSULE(4)<br/>CYLINDER(6), BOX(7)<br/>CONE(9), ELLIPSOID(5)<br/>PLANE(1)"]
        Explicit["MESH(8)<br/>CONVEX_MESH(10)<br/>HFIELD(2)"]
        Gaussian["GAUSSIAN(11)"]
    end

    PrimitiveShapes --> GT
    ExplicitShapes --> GT
    Specialized --> GT
    
    GT --> Primitives
    GT --> Explicit
    GT --> Gaussian
```
Sources: [newton/_src/geometry/types.py:70-131]()

The table below summarizes the supported `GeoType` members:

| `GeoType` Value | Name | Description |
|-----------------|------|-------------|
| `0` | `NONE` | Placeholder / unassigned geometry [newton/_src/geometry/types.py:78-79]() |
| `1` | `PLANE` | Infinite or finite plane [newton/_src/geometry/types.py:81-82]() |
| `2` | `HFIELD` | Height field terrain grid [newton/_src/geometry/types.py:84-85]() |
| `3` | `SPHERE` | Sphere primitive [newton/_src/geometry/types.py:87-88]() |
| `4` | `CAPSULE` | Cylinder with hemispherical end-caps [newton/_src/geometry/types.py:90-91]() |
| `5` | `ELLIPSOID` | Ellipsoid with three semi-axes [newton/_src/geometry/types.py:93-94]() |
| `6` | `CYLINDER` | Right circular cylinder primitive [newton/_src/geometry/types.py:96-97]() |
| `7` | `BOX` | Axis-aligned box [newton/_src/geometry/types.py:99-100]() |
| `8` | `MESH` | Triangle mesh [newton/_src/geometry/types.py:102-103]() |
| `9` | `CONE` | Cone primitive [newton/_src/geometry/types.py:105-106]() |
| `10` | `CONVEX_MESH` | Convex hull approximation [newton/_src/geometry/types.py:108-109]() |
| `11` | `GAUSSIAN` | Gaussian splat volume [newton/_src/geometry/types.py:111-112]() |

Properties such as `is_primitive` and `is_explicit` provide compile-time or runtime inspection of shape categories [newton/_src/geometry/types.py:114-131]().

Sources: [newton/_src/geometry/types.py:70-131]()

---

## Primitive Shapes and Inertia Computation

Analytical primitives are parameterized by dimensions (e.g., radius, half-height, half-extents). Newton calculates mass, center of mass (COM), and inertia tensors via dedicated helper routines in `newton._src.geometry.inertia`.

### Analytical Inertia Functions
- **Spheres**: Computed via `compute_inertia_sphere(density, radius)`, returning mass, local COM (`(0,0,0)`), and diagonal inertia tensors [newton/_src/geometry/inertia.py:78-97]().
- **Capsules**: Computed via `compute_inertia_capsule(density, radius, half_height)` for z-axis aligned cylindrical segments with hemispherical caps [newton/_src/geometry/inertia.py:118-148]().
- **Cylinders**: Computed via `compute_inertia_cylinder(density, radius, half_height, barrel_radius)` supporting optional side-profile barrel curvature [newton/_src/geometry/inertia.py:151-187]().

### Inertia Verification and Correction
To prevent simulation instability caused by degenerate or invalid user-authored properties, Newton verifies and corrects mass matrices and inertia tensors:
1. Negative masses are clamped to zero with a warning [newton/tests/test_inertia_validation.py:19-31]().
2. Inertia diagonal elements or eigenvalues below absolute/relative thresholds are adjusted [newton/tests/test_inertia_validation.py:46-61]().
3. Triangle inequalities ($I_{xx} + I_{yy} \ge I_{zz}$, etc.) are balanced when `balance_inertia=True` in `ModelBuilder` [newton/tests/test_inertia_validation.py:81-122]().

```mermaid
graph TB
    subgraph "Natural Language Space"
        InertiaInput["Raw Mass & Inertia Tensor"]
        Validation["Verification & Correction Pipeline"]
        ValidOutput["Physically Validated Body Properties"]
    end

    subgraph "Code Entity Space: Inertia Verification"
        VerifyFunc["verify_and_correct_inertia()<br/>[newton/_src/geometry/inertia.py]"]
        CheckMass["Clamp Negative Mass<br/>[newton/tests/test_inertia_validation.py:19]"]
        CheckEvals["Eigenvalue Positivity Check<br/>[newton/tests/test_inertia_validation.py:46]"]
        CheckTriangle["Triangle Inequality Balance<br/>[newton/tests/test_inertia_validation.py:81]"]
    end

    InertiaInput --> VerifyFunc
    VerifyFunc --> CheckMass
    CheckMass --> CheckEvals
    CheckEvals --> CheckTriangle
    CheckTriangle --> ValidOutput
```
Sources: [newton/_src/geometry/inertia.py:78-187](), [newton/tests/test_inertia_validation.py:16-122]()

---

## Mesh Geometry, Convex Hulls, and Mesh Caches

The `Mesh` class encapsulates triangle geometry, texture coordinates, face winding, and physical attributes [newton/_src/geometry/types.py:133-195]().

### Mesh Configuration & Requirements
- **Winding Order**: Triangle indices must follow a counter-clockwise (CCW) winding order when viewed externally. The collision pipeline derives outward-facing normals from this order; incorrect winding leads to back-face culling failures and pass-through tunneling [newton/_src/geometry/types.py:141-144]().
- **Inertia Computation**: When `compute_inertia=True`, Newton assumes a closed manifold with density `1.0` to integrate volume, center of mass, and inertia tensors [newton/_src/geometry/types.py:146-150,198-200]().
- **Convex Hulls**: Meshes can generate convex hull approximations governed by `maxhullvert` (default 64 vertices) [newton/_src/geometry/types.py:173-174](). Convex hull remeshing (`Mesh.compute_convex_hull()`, `newton.utils.remesh_mesh(method="convex_hull")`, and `ModelBuilder.approximate_meshes()`) provides optimized routines for hulls with many faces.

### Mesh Utilities and Caches
Newton provides high-performance utility functions for mesh processing running on Warp and CPU:
- `compute_vertex_normals`: Computes per-vertex normal vectors by accumulating face normals via atomic additions and normalizing them (`[newton/_src/utils/mesh.py:68-135]()`).
- `smooth_vertex_normals_by_position`: Averages normals across vertices sharing identical spatial coordinates within an epsilon tolerance (`[newton/_src/utils/mesh.py:177-184]()`).
- `compute_obb_candidates`: Computes Oriented Bounding Box (OBB) candidates around principal inertia axes (`[newton/_src/geometry/utils.py:25-73]()`).
- **Convex and Mesh Caches**: Internal caching mechanisms (e.g., `_convex_cache.py`) store computed convex decompositions, BVH trees, and preprocessed mesh attributes to eliminate redundant CPU/GPU build overhead across model instantiations.

Sources: [newton/_src/geometry/types.py:133-205](), [newton/_src/utils/mesh.py:68-184](), [newton/_src/geometry/utils.py:25-73]()

---

## Signed Distance Fields (SDFs) and Hydroelastic Properties

Signed Distance Fields provide volumetric distance representations used for particle collision, soft body coupling, and hydroelastic contact generation.

### SDF Representation Layers
1. **Sparse Narrow-Band SDF (`SDF`)**: Stores high-resolution narrow-band distance data near object boundaries using NanoVDB or similar sparse grids [newton/_src/geometry/sdf_utils.py:34-45]().
2. **Coarse Background Grid**: Covers full bounding volumes to support extrapolation and broad-phase queries [newton/_src/geometry/sdf_utils.py:47-50]().
3. **Texture-Based SDFs (`TextureSDFData`)**: GPU-accelerated representation using CUDA 3D textures, a coarse background 3D texture, a packed subgrid texture, and an indirection mapping array [newton/_src/geometry/sdf_texture.py:127-162]().
4. **Hydroelastic Properties (`HydroelasticSDF`)**: Encodes pressure fields and volumetric compliance parameters for smooth contact resolution across penetrating surfaces [newton/_src/geometry/sdf_hydroelastic.py:1-60]().

```mermaid
graph LR
    subgraph "Natural Language Space"
        SpatialQuery["Spatial Query Position"]
        SDFEval["SDF Evaluation & Extrapolation"]
    end

    subgraph "Code Entity Space: SDF Sampling"
        QueryPos["query_pos (wp.vec3)"]
        CheckBand["In Narrow Band?"]
        SampleSparse["sample_sdf_grad_extrapolated()<br/>[newton/_src/geometry/sdf_utils.py:115]"]
        SampleCoarse["Coarse Background Grid<br/>[newton/_src/geometry/sdf_utils.py:47]"]
        Extrapolate["Project to Boundary<br/>+ Distance Offset"]
    end

    SpatialQuery --> QueryPos
    QueryPos --> CheckBand
    CheckBand -- Yes --> SampleSparse
    CheckBand -- No --> SampleCoarse
    CheckBand -- Out of Bounds --> Extrapolate
```
Sources: [newton/_src/geometry/sdf_utils.py:34-174](), [newton/_src/geometry/sdf_texture.py:127-162](), [newton/_src/geometry/sdf_hydroelastic.py:1-60]()

---

## Heightfields, Terrain, and BVH Acceleration

### Heightfields and Procedural Terrains
- `Heightfield`: Represents height field terrain maps defined by dimensions `hx`, `hy`, height bounds (`min_z`, `max_z`), and a 2D height array [newton/_src/geometry/types.py:84-85]() (see `newton/_src/geometry/terrain_generator.py`).
- `create_mesh_heightfield` and `create_mesh_terrain`: Procedurally generate triangulated mesh terrain structures from elevation maps [newton/_src/geometry/terrain_generator.py:31-32]().

### BVH (Bounding Volume Hierarchy) Acceleration
For triangle meshes that do not have a precomputed SDF, Newton utilizes Warp's BVH acceleration structures (`TriMeshCollisionInfo`) to execute fast on-the-fly raycasting, proximity queries, and narrow-phase distance lookups [newton/_src/sim/contacts.py:13]().

Sources: [newton/_src/geometry/types.py:84-85](), [newton/_src/geometry/terrain_generator.py:31-32](), [newton/_src/sim/contacts.py:13]()

---

## Broad-Phase Bounding Radii and Collision Properties

Newton utilizes `compute_shape_radius` to calculate the enclosing sphere radius for broad-phase collision detection (SAP or all-pairs) [newton/_src/geometry/utils.py:75-130](). Collision properties (such as collision groups, bitmasks, friction coefficients `mu`, torsional friction `kf`, and restitution) are attached to each shape definition and managed via `ShapeFlags`.

```mermaid
graph TB
    subgraph "Natural Language Space"
        ShapeInput["Shape Type & Scale/Extents"]
        RadiusCalc["Enclosing Bounding Radius Calculation"]
    end

    subgraph "Code Entity Space: Broadphase Sizing"
        RadiusFunc["compute_shape_radius()<br/>[newton/_src/geometry/utils.py:75]"]
        PrimitiveBranch["Primitive Switch:<br/>Sphere, Box, Capsule, Cylinder"]
        MeshBranch["Mesh/Convex AABB Diagonal<br/>[newton/_src/geometry/utils.py:96]"]
        HFieldBranch["Heightfield Bounding Sphere<br/>[newton/_src/geometry/utils.py:112]"]
    end

    ShapeInput --> RadiusFunc
    RadiusFunc --> PrimitiveBranch
    RadiusFunc --> MeshBranch
    RadiusFunc --> HFieldBranch
```
Sources: [newton/_src/geometry/utils.py:75-130](), [newton/_src/geometry/flags.py:1-50]()

---

# Page: Material Properties and Physics Parameters

# Material Properties and Physics Parameters

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+inertia-validation-6a89e3c1.added.md
- changelog/+inertia-validation-6a89e3c1.changed.md
- changelog/+inertia-validation-6a89e3c1.fixed.md
- changelog/5037.fixed.md
- docs/concepts/mass_inertia.rst
- newton/_src/geometry/inertia.py
- newton/tests/test_inertia.py
- newton/tests/test_inertia_validation.py

</details>



This page documents the physical material properties and simulation parameters that control the behavior of bodies, shapes, and joints in Newton. These properties define how objects interact through contact, how joints behave, and how solvers compute dynamics.

For information about geometric shape definitions, see Geometry System and Shapes. For solver-specific integration settings, see Physics Solver Architecture.

---

## Overview

Newton provides three primary mechanisms for configuring physics parameters:

1. **Shape material properties** via `ModelBuilder.ShapeConfig` — defines contact mechanics, friction, and collision behavior [newton/_src/sim/builder.py:153-223]().
2. **Joint DOF properties** via `ModelBuilder.JointDofConfig` — defines joint limits, drives, and passive dynamics [newton/_src/sim/builder.py:294-366]().
3. **Inertial Properties** — defines mass distribution, center of mass (CoM), and inertia tensors for rigid bodies [newton/_src/sim/builder.py:410-441]() and [newton/_src/geometry/inertia.py:1-192]().

### Material System Architecture
The following diagram illustrates how material properties flow from configuration objects into the finalized `Model` and eventually to the physics solvers, bridging high-level specifications to internal code structures.

Diagram: Material Property Flow to Model Entities
```mermaid
graph TB
    subgraph "Material_Property_System"
        ShapeConfig["ModelBuilder.ShapeConfig"]
        JointConfig["ModelBuilder.JointDofConfig"]
    end
    
    subgraph "Assignment_Methods"
        Programmatic["builder.add_shape_*"]
        MJCF["parse_mjcf"]
        USD["parse_usd"]
        URDF["parse_urdf"]
    end
    
    subgraph "Model_Entities"
        Model["Model<br/>shape_material_ke<br/>shape_material_mu<br/>joint_limit_ke"]
    end
    
    ShapeConfig --> Programmatic
    JointConfig --> Programmatic
    
    MJCF --> Model
    USD --> Model
    URDF --> Model
    Programmatic --> Model
    
    Model --> Solver["Physics Solver"]
```
Sources: [newton/_src/sim/builder.py:153-366](), [newton/_src/utils/import_mjcf.py:1-50]()

---

## Shape Material Properties

Shape material properties are configured via the `ModelBuilder.ShapeConfig` class and control contact mechanics, friction, and collision behavior.

### Contact Mechanics Parameters

| Parameter | Type | Default | Used By | Description |
| :--- | :--- | :--- | :--- | :--- |
| `ke` | float | 2.5e3 | SemiImplicit, Featherstone, MuJoCo | Contact elastic stiffness (force per unit penetration) |
| `kd` | float | 100.0 | SemiImplicit, Featherstone, MuJoCo | Contact damping coefficient (force per unit velocity) |
| `kf` | float | 1000.0 | SemiImplicit, Featherstone | Friction damping coefficient |
| `restitution` | float | 0.0 | XPBD | Coefficient of restitution (bounce) |

The normal force $F_n$ in penalty-based solvers is typically computed as $F_n = k_e \cdot \delta + k_d \cdot v_n$, where $\delta$ is penetration depth and $v_n$ is normal velocity. In `SolverVBD`, contact is handled via a compliant Augmented Lagrangian Method (ALM) where stiffness $k$ and a numerical conditioning metric $\rho$ combine to form an effective stiffness $k_{eff} = k \cdot \rho / (k + \rho)$ [newton/_src/solvers/vbd/rigid_vbd_kernels.py:110-129]().

Sources: [newton/_src/sim/builder.py:153-223](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:110-158](), [newton/tests/test_rigid_contact.py:84-94]()

### Friction Properties

| Parameter | Type | Default | Used By | Description |
| :--- | :--- | :--- | :--- | :--- |
| `mu` | float | 0.5 | All solvers | Coefficient of sliding friction (Coulomb friction) |
| `torsional_friction` | float | 0.25 | XPBD, MuJoCo | Resistance to spinning at contact point |
| `rolling_friction` | float | 0.0005 | XPBD, MuJoCo | Resistance to rolling motion |

**Friction Combination Rule:**
When two shapes collide, Newton typically uses a combination rule depending on the solver backend. For `SolverVBD`, friction involves a Dahl model for hysteresis in specific cable/rod scenarios, while standard rigid contact uses Coulomb tangents [newton/_src/solvers/vbd/rigid_vbd_kernels.py:147-158]().

Sources: [newton/_src/sim/builder.py:168-175](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:62-80]()

---

## Body Inertial Properties and Validation

Every dynamic rigid body in Newton requires positive mass and a physically meaningful inertia tensor for stable simulation. Newton provides three ways to assign these properties: direct specification via `ModelBuilder.add_link()`, density-based inference from shapes via `ModelBuilder.ShapeConfig`, or file import (USD, MJCF, URDF) [docs/concepts/mass_inertia.rst:9-18]().

### Mass and Inertia Computation
When shapes with density are added to a body, Newton computes mass, center of mass (CoM), and inertia tensors analytically or via mesh integration (e.g., `compute_inertia_sphere`, `compute_inertia_box`, `compute_inertia_capsule`, `compute_inertia_mesh`) [newton/_src/geometry/inertia.py:132-192]().
- **Mass Addition**: Shape masses are summed into `body_mass`.
- **Center of Mass**: Recomputed as the mass-weighted average of the existing body COM and the shape's COM.
- **Inertia Tensor**: Shifted using the parallel-axis (Steiner's) theorem and accumulated [docs/concepts/mass_inertia.rst:87-95]().

### Validation and Correction at Finalization
During `ModelBuilder.finalize()`, Newton validates and corrects mass and inertia properties using configurable tolerances:
- `inertia_relative_tolerance` and `inertia_absolute_tolerance`: Define bounds for checking non-physical or degenerate eigenvalues [changelog/+inertia-validation-6a89e3c1.added.md:1]().
- `inertia_correction`: Controls the repair strategy for tensors with near-zero or negative eigenvalues [changelog/+inertia-validation-6a89e3c1.added.md:1]().
- `finalize(skip_validation_inertia=True)`: Skips inertia validation stages while still computing derived inverse properties [changelog/+inertia-validation-6a89e3c1.added.md:1]().
- Inverse properties are derived via `compute_body_inverses_kernel`, utilizing float64 intermediates (`_inverse_inertia_wp`) to prevent underflow/overflow for small float32 tensors [newton/_src/geometry/inertia.py:52-99](), [changelog/+inertia-validation-6a89e3c1.fixed.md:1]().

Diagram: Inertia Validation and Inverse Computation Pipeline
```mermaid
graph TB
    subgraph "Builder_Finalize"
        Finalize["ModelBuilder.finalize"]
        Validate["verify_and_correct_inertia"]
    end
    
    subgraph "Inertia_Helpers"
        Eig["_eig_inertia (float64)"]
        Inv["_inverse_inertia_wp"]
        Kernel["compute_body_inverses_kernel"]
    end
    
    subgraph "Model_Output"
        InvMass["Model.body_inv_mass"]
        InvInertia["Model.body_inv_inertia"]
    end
    
    Finalize --> Validate
    Validate --> Eig
    Eig --> Inv
    Inv --> Kernel
    Kernel --> InvMass
    Kernel --> InvInertia
```
Sources: [newton/_src/geometry/inertia.py:52-99](), [newton/tests/test_inertia_validation.py:34-88](), [docs/concepts/mass_inertia.rst:161-181]()

---

## Joint and DOF Properties

Joint properties are configured via `ModelBuilder.JointDofConfig` and control joint limits, target drives, and passive dynamics.

### Joint Axis and Drive Configuration

Diagram: Joint DOF Logic to Code Entity Mapping
```mermaid
graph TB
    subgraph "Joint_DOF_Logic"
        Axis["joint_axis"]
        Limits["Joint Limits<br/>limit_lower, limit_upper"]
        Drive["Target Drive<br/>target_ke, target_kd"]
        Passive["Passive Dynamics<br/>armature, friction"]
    end
    
    subgraph "Code_Entity_Mapping"
        ModelArrays["Model.joint_axis<br/>Model.joint_target_ke<br/>Model.joint_target_kd<br/>Model.joint_friction"]
    end

    Axis --> ModelArrays
    Limits --> ModelArrays
    Drive --> ModelArrays
    Passive --> ModelArrays
```
Sources: [newton/_src/sim/builder.py:294-366]()

**Joint Limit Model:**
When joint position $q$ exceeds limits, a restoring force is applied based on `limit_ke` and `limit_kd` [newton/_src/sim/builder.py:318-325]().

**Target Drive Model (PD Control):**
The target drive applies a force/torque based on the control mode. In `POSITION_VELOCITY` mode, it computes:
$F_{drive} = k_e \cdot (q_{target} - q) + k_d \cdot (\dot{q}_{target} - \dot{q})$ [newton/_src/sim/builder.py:326-346]().

Sources: [newton/_src/sim/builder.py:294-366](), [newton/tests/test_joint_drive.py:38-53](), [newton/tests/test_joint_controllers.py:35-70]()

---

## Actuators and Effort Limits

Newton supports effort limits and velocity limits on joints, which are enforced by the solver [newton/tests/test_joint_controllers.py:178-200]().

| Parameter | Description |
| :--- | :--- |
| `effort_limit` | Maximum force/torque the actuator can apply [newton/_src/sim/builder.py:307-308]() |
| `velocity_limit` | Maximum allowed joint velocity [newton/_src/sim/builder.py:309-310]() |

### Rod Joint Parameters
For `JointType.ROD`, the parameters are mapped to specific slots:
- Slot 0: `STRETCH`
- Slot 1: `SHEAR`
- Slot 2: `BEND`
- Slot 3: `TWIST`
These use `joint_target_ke` and `joint_target_kd` for physical stiffness and damping [newton/docs/concepts/articulations.rst:58-68]().

Sources: [newton/_src/sim/builder.py:300-315](), [newton/docs/concepts/articulations.rst:58-68](), [newton/_src/solvers/vbd/solver_vbd.py:160-170]()

---

## Implementation Details

### Property Update Notification
When material properties are modified dynamically (e.g., during domain randomization), the solver must be notified to refresh internal caches. For example, `SolverVBD` caches rod values in solver-owned buffers and requires `ModelFlags.JOINT_DOF_PROPERTIES` to refresh them [newton/_src/solvers/vbd/solver_vbd.py:168-170]().

Sources: [newton/_src/solvers/vbd/solver_vbd.py:158-172](), [newton/tests/test_joint_drive.py:181-186]()

---

# Page: ArticulationView Selection API

# ArticulationView Selection API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+fk-serial-chains-b5090fad.fixed.md
- newton/_src/sim/articulation.py
- newton/_src/sim/articulation_cuda.py
- newton/tests/test_eval_fk.py

</details>



## Purpose and Scope

The ArticulationView Selection API provides a high-level interface for performing batched operations on specific subsets of articulations within a model. While low-level kinematic functions like `eval_articulation_fk` [newton/_src/sim/articulation.py:12-12]() and specialized tiled evaluation kernels like `create_eval_articulation_fk_tile` [newton/_src/sim/articulation_cuda.py:20-21]() support batching, masking, and parallel execution across GPU thread blocks, the `ArticulationView` class encapsulates these selections. It provides a structured way to access and modify joint positions, velocities, forces, and other attributes in a vectorized manner across multiple simulation worlds.

Sources: [newton/_src/sim/articulation.py:12-12](), [newton/_src/sim/articulation_cuda.py:20-21]()

## ArticulationView Architecture and Selection Logic

An `ArticulationView` is defined by a selection of articulations from a `Model`. This selection is typically created using string patterns that match articulation labels, compiled regular expressions, or explicit indices.

The selection mechanism resolves labels into indices, organizes them by world, and automatically calculates total Degrees of Freedom (DoF) and coordinates (`q`) for the selected group.

**Entity Mapping Diagram**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        Pattern["Pattern: 'ant_*' or re.compile()"]
        Exclude["exclude_joint_types / include_links"]
    end

    subgraph "CodeEntitySpace"
        AV["ArticulationView"]
        Model["Model"]
        State["State"]
    end

    subgraph "InternalMapping"
        Labels["articulation_label"]
        IdxMap["view_to_model_map"]
        DofMap["joint_dof_start / count"]
        MaskK["eval_articulation_fk"]
    end

    Pattern -->|match_labels| AV
    Exclude -->|filter| AV
    AV -->|references| Model
    AV -->|slices| State
    Model --> Labels
    AV --> IdxMap
    AV --> DofMap
    AV --> MaskK
```
Sources: [newton/_src/sim/articulation.py:12-12](), [newton/_src/sim/articulation_cuda.py:20-21]()

## Implementation and Data Flow

The API uses specialized Warp kernels to perform gather and scatter operations between global simulation arrays and view-specific layouts. For forward kinematics and state evaluation, Newton supports both serial chain execution and level-parallel tiled execution (`create_eval_articulation_fk_tile`) depending on batch size and tree topology [newton/_src/sim/articulation_cuda.py:20-21](), [changelog/+fk-serial-chains-b5090fad.fixed.md:1]().

### Data Flow for State Access
When retrieving joint positions or velocities, the view maps view-local indices to global model arrays and stages them into structured buffers.

**Kernel Execution Flow**

```mermaid
graph LR
    subgraph "GlobalState"
        JQ["state.joint_q"]
        JD["state.joint_qd"]
    end

    subgraph "Kernels"
        KSerial["eval_articulation_fk"]
        KTiled["eval_articulation_fk_tile"]
    end

    subgraph "ViewBuffer"
        VB["ArticulationView Buffer"]
    end

    JQ --> KSerial
    JD --> KSerial
    KSerial --> VB
    KTiled --> VB
```
Sources: [newton/_src/sim/articulation.py:12-12](), [newton/_src/sim/articulation_cuda.py:20-21](), [changelog/+fk-serial-chains-b5090fad.fixed.md:1]()

## Key Functions and Usage

The `ArticulationView` interface provides structured accessors for retrieving and updating simulation states across selected articulations:
- Root transforms and body poses.
- Joint position coordinates (`joint_q`) [newton/_src/sim/articulation_cuda.py:35-35]().
- Joint velocities (`joint_qd`) [newton/_src/sim/articulation_cuda.py:36-36]().
- Custom model attributes via frequency mappings.

Sources: [newton/_src/sim/articulation_cuda.py:35-36]()

## Caching and Lifetime Management

`ArticulationView` employs caching mechanisms to optimize repeated attribute access. Returned `wp.array` buffers maintain references to underlying allocations while holding weak references to source objects like `Model` and `State`. This allows unused source objects to be garbage collected safely while preserving valid tensor views.

**Caching and Lifetime Diagram**

```mermaid
graph TD
    UserCode["User Code"]
    AV["ArticulationView"]
    Model["Model"]
    State["State"]
    CachedBuffer["Cached wp.array Buffer"]

    UserCode -->|Creates| AV
    AV -.->|WeakRef| Model
    AV -.->|WeakRef| State
    AV -->|Caches| CachedBuffer
    CachedBuffer -->|StrongRef| ModelArr["Model / State Array"]
    UserCode -->|HoldsRef| CachedBuffer
```
Sources: [newton/_src/sim/articulation.py:12-12]()

## Differentiability and Execution Backends

The selection API integrates with Warp's automatic differentiation system. Furthermore, execution strategies dynamically select between serial chain evaluation and tiled parallel evaluation (`create_eval_articulation_fk_tile`) to optimize performance across diverse GPU architectures and batch configurations [newton/_src/sim/articulation_cuda.py:20-21](), [changelog/+fk-serial-chains-b5090fad.fixed.md:1]().

Sources: [newton/_src/sim/articulation_cuda.py:20-21](), [changelog/+fk-serial-chains-b5090fad.fixed.md:1]()

---

# Page: Inverse Kinematics

# Inverse Kinematics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+fk-serial-chains-b5090fad.fixed.md
- newton/_src/sim/articulation.py
- newton/_src/sim/articulation_cuda.py
- newton/tests/test_eval_fk.py

</details>



This page provides a high-level overview of Newton's inverse kinematics (IK) system, which solves for joint configurations that achieve desired end-effector poses. The IK system is primarily used for robot manipulation tasks where you need to compute joint angles to reach target positions and orientations in workspace. 

For detailed documentation on solvers, optimizers, and objective types, see [IK Solver and Objectives](#4.1). For practical implementations and usage patterns, see [IK Usage Examples](#4.2).

**Sources:** [newton/ik.py:1-30](), [newton/_src/sim/ik/ik_solver.py:196-224]()

---

## System Overview

Newton's IK system provides an iterative solver that computes joint configurations to satisfy multiple simultaneous objectives. The system is designed for real-time robotics applications and supports GPU acceleration via Warp kernels [newton/_src/sim/ik/ik_common.py:79-104](), batch solving across multiple independent problems [newton/_src/sim/ik/ik_solver.py:199-202](), and flexible optimization backends.

The subsystem relies on articulated models and kinematic evaluations to iteratively refine joint positions (`joint_q`) until objective residuals are minimized.

**Sources:** [newton/_src/sim/ik/ik_solver.py:196-224](), [newton/_src/sim/ik/ik_common.py:79-104]()

---

## IK Workflow and Architecture

The typical workflow involves initializing an `IKSolver` with a target `Model` and a collection of objectives, then repeatedly stepping the solver in a control loop to update joint targets for simulation [newton/_src/sim/ik/ik_solver.py:196-224]().

Diagram: IK System Architecture and Control Loop Integration
```mermaid
graph TB
    subgraph "Control Loop"
        A["User Code / Target Pose"] --> B["Update Objectives<br/>(IKObjective)"]
        B --> C["IKSolver.step()<br/>(Iterative Refinement)"]
        C --> D["Output Joint Configuration<br/>joint_q"]
        D --> E["Simulation Control<br/>Control.joint_target_pos"]
    end

    subgraph "IK Solver Subsystem"
        F["class IKSolver"] --> G["Optimizer Backend<br/>(IKOptimizerLM / IKOptimizerLBFGS)"]
        G --> H["Residual Evaluation<br/>compute_costs"]
        H --> I["Kinematic Forward Pass<br/>eval_fk_batched"]
    end

    C --> F
```
**Sources:** [newton/_src/sim/ik/ik_solver.py:196-224](), [newton/_src/sim/ik/ik_lm_optimizer.py:22-38](), [newton/_src/sim/ik/ik_lbfgs_optimizer.py:105-128]()

---

## Child Pages

The IK system is documented in detail across the following child pages:

- **[IK Solver and Objectives](#4.1)**: Documents `IKSolver`, Levenberg-Marquardt (`IKOptimizerLM`) and L-BFGS (`IKOptimizerLBFGS`) optimizers, and objective classes (`IKObjectivePosition`, `IKObjectiveRotation`, `IKObjectiveJointLimit`) along with their usage [newton/_src/sim/ik/ik_solver.py:1-224](), [newton/_src/sim/ik/ik_objectives.py:1-158]().
- **[IK Usage Examples](#4.2)**: Walks through practical application examples including Franka robotic arms, H1 humanoids, custom objective definitions, and multi-object stacking scenarios [newton/ik.py:1-30]().

For implementation details and solver configurations, refer to the respective child sections.

**Sources:** [newton/ik.py:1-30](), [newton/_src/sim/ik/ik_solver.py:1-224](), [newton/_src/sim/ik/ik_objectives.py:1-158]()

---

# Page: IK Solver and Objectives

# IK Solver and Objectives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+fk-serial-chains-b5090fad.fixed.md
- newton/_src/sim/articulation.py
- newton/_src/sim/articulation_cuda.py
- newton/tests/test_eval_fk.py

</details>



This page documents Newton's inverse kinematics (IK) system, which solves for joint configurations that achieve desired end-effector poses. The IK solver operates independently from the physics simulation and is typically used to generate joint target positions for controller inputs.

## System Overview

Newton's IK system provides a constraint-based solver that computes joint configurations to satisfy multiple simultaneous objectives. The solver uses iterative optimization with configurable Jacobian computation methods and supports batched solving across multiple independent problems.

### Code Entity Map

```mermaid
graph TB
    Model["Model<br/>newton.Model"]
    IKSolver["IKSolver<br/>newton.ik.IKSolver"]
    
    subgraph Objectives["Objective Functions (newton.ik.IKObjective)"]
        PosObj["IKObjectivePosition<br/>Target Cartesian position"]
        RotObj["IKObjectiveRotation<br/>Target orientation"]
        JointLimitObj["IKObjectiveJointLimit<br/>Joint range constraints"]
    end
    
    subgraph Optimizers["Optimizer Backends"]
        LM["IKOptimizerLM<br/>Levenberg-Marquardt"]
        LBFGS["IKOptimizerLBFGS<br/>Quasi-Newton"]
    end
    
    JointQ["joint_q<br/>wp.array2d<br/>(n_batch, joint_coord_count)"]
    
    Model --> IKSolver
    Objectives --> IKSolver
    IKSolver --> Optimizers
    
    JointQ -->|input/output| IKSolver
    IKSolver -->|"step()"| JointQ
    
    style IKSolver stroke-width:3px
    style JointQ stroke-width:2px
```
**IK System Architecture**: The solver takes a model definition and multiple objectives, delegating to an optimizer to update joint positions.

Sources: [newton/ik.py:1-30](), [newton/_src/sim/ik/ik_solver.py:196-225](), [newton/_src/sim/ik/ik_objectives.py:15-28]()

## IKSolver Class

The `IKSolver` class serves as a high-level frontend that manages sampling, optimization, and seed selection. It expands base problems into multiple candidate seeds to avoid local minima [newton/_src/sim/ik/ik_solver.py:199-202]().

### Constructor Parameters

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `Model` | Shared articulation model definition. [newton/_src/sim/ik/ik_solver.py:205]() |
| `n_problems` | `int` | Number of base IK problems to solve in parallel. [newton/_src/sim/ik/ik_solver.py:206]() |
| `objectives` | `Sequence[IKObjective]` | List of objective instances. [newton/_src/sim/ik/ik_solver.py:207]() |
| `optimizer` | `IKOptimizer` | Backend choice: `LM` or `LBFGS`. [newton/_src/sim/ik/ik_solver.py:208]() |
| `sampler` | `IKSampler` | Seed generation strategy: `GAUSS`, `UNIFORM`, `ROBERTS`, or `NONE`. [newton/_src/sim/ik/ik_solver.py:210]() |
| `n_seeds` | `int` | Number of candidate seeds per base problem. [newton/_src/sim/ik/ik_solver.py:211]() |
| `jacobian_mode` | `IKJacobianType` | Jacobian backend: `ANALYTIC`, `AUTODIFF`, or `MIXED`. [newton/_src/sim/ik/ik_solver.py:209]() |

### Sampling Strategies

The `IKSampler` enum defines how initial joint configurations are generated:
*   **`NONE`**: Disables sampling and uses the input seed as-is [newton/_src/sim/ik/ik_solver.py:35-36]().
*   **`GAUSS`**: Perturbs the input seed with Gaussian noise, clamped to joint limits [newton/_src/sim/ik/ik_solver.py:38-39]().
*   **`ROBERTS`**: Uses a deterministic low-discrepancy (Roberts) sequence over joint limits [newton/_src/sim/ik/ik_solver.py:41-42]().
*   **`UNIFORM`**: Samples each bounded joint uniformly within its limits [newton/_src/sim/ik/ik_solver.py:43-44]().

Sources: [newton/_src/sim/ik/ik_solver.py:32-47](), [newton/_src/sim/ik/ik_solver.py:197-225]()

## Objective Types

Newton provides several built-in objective types. Each contributes residuals to a global system that the optimizer minimizes. All objective types inherit from `IKObjective` [newton/_src/sim/ik/ik_objectives.py:15]().

### IKObjectivePosition
Constraints the Cartesian position of a link. It produces 3 residuals (x, y, z error).
*   **Implementation**: Computes $weight \cdot (p_{target} - p_{actual})$ [newton/_src/sim/ik/ik_objectives.py:177-180]().
*   **Usage**: `IKObjectivePosition(link_index, link_offset, target_positions)` [newton/_src/sim/ik/ik_objectives.py:200-208]().

### IKObjectiveRotation
Constraints link orientation using quaternion distance.
*   **Implementation**: Produces 3 residuals representing the rotation vector error [newton/_src/sim/ik/ik_objectives.py:274-285]().
*   **Usage**: `IKObjectiveRotation(link_index, link_offset_rotation, target_rotations)` [newton/_src/sim/ik/ik_objectives.py:305-313]().

### IKObjectiveJointLimit
Applies soft constraints to keep joint positions within specified limits.
*   **Implementation**: Penalizes values outside $[lower, upper]$ bounds [newton/_src/sim/ik/ik_objectives.py:393-404]().
*   **Usage**: `IKObjectiveJointLimit(joint_limit_lower, joint_limit_upper, weight)` [newton/_src/sim/ik/ik_objectives.py:419-425]().

### Custom Objectives
Users can define custom objectives by subclassing `IKObjective` and implementing `compute_residuals`, `compute_jacobian_autodiff`, and optionally `supports_analytic` and `compute_jacobian_analytic` [newton/_src/sim/ik/ik_objectives.py:61-156](). This is useful for tasks like collision avoidance.

```python
class CustomObjective(ik.IKObjective):
    def residual_dim(self):
        return 1 # Example: single residual

    def compute_residuals(self, body_q, joint_q, model, residuals, start_idx, problem_idx):
        # Implement custom residual computation, e.g., a Warp kernel launch
        # wp.launch(_custom_residual_kernel, dim=body_q.shape[0], ...)
        pass

    def compute_jacobian_autodiff(self, tape, model, jacobian, start_idx, dq_dof):
        # Implement autodiff Jacobian computation
        pass
```

Sources: [newton/_src/sim/ik/ik_objectives.py:15-158]()

## Optimizer Backends

### Levenberg-Marquardt (LM)
The `IKOptimizerLM` uses a trust-region approach, adjusting a damping factor $\lambda$ based on the ratio of actual to predicted cost reduction ($\rho$) [newton/_src/sim/ik/ik_lm_optimizer.py:41-50]().
*   **Accept/Reject**: Steps are accepted if $\rho \ge \rho_{min}$ [newton/_src/sim/ik/ik_lm_optimizer.py:49]().
*   **Update**: $\lambda$ is decreased on success and increased on failure [newton/_src/sim/ik/ik_lm_optimizer.py:71-81]().
*   **DOF Masking**: Supports an optional `joint_dof_mask` to fix specific degrees of freedom during optimization. Quaternion-integrated joints (free/ball/distance) must be masked all-or-nothing [newton/_src/sim/ik/ik_lm_optimizer.py:144-150]().

### L-BFGS
The `IKOptimizerLBFGS` maintains a limited-memory quasi-Newton approximation of the Hessian and performs a parallel line search [newton/_src/sim/ik/ik_lbfgs_optimizer.py:107-110]().
*   **Line Search**: Tests multiple `line_search_alphas` in parallel to find an optimal step size [newton/_src/sim/ik/ik_lbfgs_optimizer.py:122-123]().
*   **History**: Retains `history_len` correction pairs `(s, y)` to estimate the inverse Hessian [newton/_src/sim/ik/ik_lbfgs_optimizer.py:118-120]().

Sources: [newton/_src/sim/ik/ik_lm_optimizer.py:121-191](), [newton/_src/sim/ik/ik_lbfgs_optimizer.py:105-128]()

## Integration and Usage

### Basic Solving Pattern
The typical workflow involves setting targets, stepping the solver, and visualizing the results.

```python
# 1. Setup
solver = ik.IKSolver(model=model, n_problems=1, objectives=[pos_obj, rot_obj])

# 2. Update targets (e.g., from a gizmo)
pos_obj.set_target_position(0, wp.vec3(0.5, 0.0, 0.5))

# 3. Solve
solver.step(joint_q, joint_q, iterations=24)

# 4. Update state for rendering
newton.eval_fk(model, model.joint_q, model.joint_qd, state)
```

### Jacobian Modes
Newton supports different methods for computing the Jacobian matrix $J = \frac{\partial r}{\partial q}$:
1.  **`AUTODIFF`**: Uses Warp's reverse-mode autodiff for every objective [newton/_src/sim/ik/ik_common.py:21-22]().
2.  **`ANALYTIC`**: Uses analytic Jacobians for objectives that support them [newton/_src/sim/ik/ik_common.py:24-25]().
3.  **`MIXED`**: Uses analytic Jacobians where available, otherwise uses autodiff [newton/_src/sim/ik/ik_common.py:27-28]().

### Performance Optimization
For real-time performance on GPU, the solver step can be captured into a CUDA graph to eliminate kernel launch overhead.

```python
def capture(self):
    if wp.get_device().is_cuda:
        with wp.ScopedCapture() as capture:
            self.solver.step(self.joint_q, self.joint_q, iterations=self.ik_iters)
        self.graph = capture.graph

def step(self):
    if self.graph:
        wp.capture_launch(self.graph)
    else:
        self.solver.step(...)
```

Sources: [newton/tests/test_ik.py:700-709](), [newton/_src/sim/ik/ik_common.py:16-28]()

## Data Flow Diagram

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Solver as "IKSolver"
    participant Opt as "IKOptimizer (LM/LBFGS)"
    participant Obj as "IKObjectives"
    participant FK as "eval_fk_batched"

    App->>Solver: step(joint_q_in)
    Solver->>Solver: Generate Seeds (Sampler)
    loop Iterations
        Opt->>FK: Compute body transforms (body_q)
        Opt->>Obj: compute_residuals(body_q, joint_q)
        Opt->>Obj: compute_jacobian (Analytic/Autodiff)
        Opt->>Opt: Solve Linear System (JᵀJ + λI)Δq = -Jᵀr
        Opt->>Opt: Update joint_q
    end
    Solver->>Solver: Select Best Seed (Lowest Cost)
    Solver->>App: joint_q_out
```

**IK Execution Data Flow**: Sequence of calls during an `IKSolver.step()` execution loop across optimizers, objectives, and forward kinematics.

Sources: [newton/_src/sim/ik/ik_solver.py:196-225](), [newton/_src/sim/ik/ik_lm_optimizer.py:83-106](), [newton/_src/sim/ik/ik_common.py:79-104]()

---

# Page: IK Usage Examples

# IK Usage Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+fk-serial-chains-b5090fad.fixed.md
- newton/_src/sim/articulation.py
- newton/_src/sim/articulation_cuda.py
- newton/tests/test_eval_fk.py

</details>



This page provides a detailed walkthrough of several Inverse Kinematics (IK) usage examples within the Newton physics engine. The examples cover common robotics scenarios, including controlling a Franka Panda arm, a Unitree H1 humanoid, implementing custom IK objectives for collision avoidance, and performing a cube-stacking task. Each example demonstrates how to set up IK problems, define objectives, and integrate the IK solver into a simulation loop.

Sources:
* [newton/examples/ik/example_ik_franka.py:1-150]()
* [newton/examples/ik/example_ik_h1.py:1-177]()

## Franka Panda Arm IK Example

The `example_ik_franka.py` example demonstrates basic IK control for a Franka Emika FR3 arm. The goal is to control the end-effector (TCP) position and orientation using `IKObjectivePosition` and `IKObjectiveRotation` objectives.

### Implementation Details

1. **Model Setup**: A Franka FR3 arm is loaded from a URDF file and a ground plane is added. The base of the robot is fixed (`floating=False`) [newton/examples/ik/example_ik_franka.py:36-40]().
   ```python
   builder = newton.ModelBuilder()
   builder.add_urdf(
       newton.utils.download_asset("franka_emika_panda") / "urdf/fr3_franka_hand.urdf",
       floating=False,
   )
   builder.add_ground_plane()
   self.model = builder.finalize()
   ```
2. **End-Effector (EE) Definition**: The end-effector is identified by its body index, `self.ee_index = 10`, which corresponds to the `fr3_hand_tcp` link [newton/examples/ik/example_ik_franka.py:63](). An initial transform `self.ee_tf` is captured from the robot's initial state to serve as the initial target for the IK gizmo [newton/examples/ik/example_ik_franka.py:66-67]().
3. **IK Objectives**:
   * **Position Objective**: An `ik.IKObjectivePosition` is created, targeting the `self.ee_index` link with a zero offset. The initial target position is set to the current end-effector position [newton/examples/ik/example_ik_franka.py:76-80]().
   * **Rotation Objective**: An `ik.IKObjectiveRotation` is created for the same link, with an identity offset rotation. The initial target rotation is set to the current end-effector orientation [newton/examples/ik/example_ik_franka.py:83-87]().
   * **Joint Limit Objective**: An `ik.IKObjectiveJointLimit` is added to keep joint configurations within their physical bounds, with a weight of `10.0` [newton/examples/ik/example_ik_franka.py:90-94]().
4. **IK Solver Setup**: An `ik.IKSolver` is initialized with the model, `n_problems=1`, and the list of defined objectives [newton/examples/ik/example_ik_franka.py:100-106]().
5. **Simulation Loop**:
   * In each `step()`, the `_push_targets_from_gizmos()` method updates the IK objectives with the latest position and rotation from the interactive viewer gizmo [newton/examples/ik/example_ik_franka.py:123-128]().
   * The `solver.step()` method is called to compute the new joint configuration [newton/examples/ik/example_ik_franka.py:120]().
   * In `render()`, forward kinematics is evaluated to update the robot state [newton/examples/ik/example_ik_franka.py:147-152]().

Sources:
* [newton/examples/ik/example_ik_franka.py:36-152]()

### Data Flow

Title: Franka IK Data Flow and Code Mapping

```mermaid
graph TD
    UserInteraction["Interactive Viewer Gizmo"] --> PushTargets["_push_targets_from_gizmos()"]
    PushTargets --> PosObj["IKObjectivePosition.set_target_position()"]
    PushTargets --> RotObj["IKObjectiveRotation.set_target_rotation()"]
    PosObj --> Solver["IKSolver.step()"]
    RotObj --> Solver
    Solver --> SolvedJoints["joint_q (solved)"]
    SolvedJoints --> FK["eval_articulation_fk() / eval_fk()"]
    FK --> State["State (updated body_q)"]
    State --> Viewer["Viewer.log_state()"]
    State --> Gizmo["Viewer.log_gizmo(snap_to=solved_tcp_pose)"]
```

Sources:
* [newton/examples/ik/example_ik_franka.py:120-152]()

## Unitree H1 Humanoid IK Example

The `example_ik_h1.py` example demonstrates IK control for a Unitree H1 humanoid robot, targeting multiple end-effectors simultaneously: left/right hands and left/right feet.

### Implementation Details

1. **Model Setup**: A Unitree H1 robot is loaded from an MJCF file, and a ground plane is added [newton/examples/ik/example_ik_h1.py:38-42]().
2. **End-Effectors Definition**: Four end-effectors are defined as a list of `(name, link_index)` tuples: `left_hand` (index 16), `right_hand` (index 33), `left_foot` (index 5), and `right_foot` (index 10) [newton/examples/ik/example_ik_h1.py:57-62]().
3. **IK Objectives**: For each end-effector, an `ik.IKObjectivePosition` and an `ik.IKObjectiveRotation` are created and stored in `self.pos_objs` and `self.rot_objs` [newton/examples/ik/example_ik_h1.py:77-96](). A joint limit objective is also included [newton/examples/ik/example_ik_h1.py:99-103]().
4. **IK Solver Setup**: The `ik.IKSolver` is initialized with all objectives for `n_problems=1` [newton/examples/ik/example_ik_h1.py:109-114]().
5. **Simulation Loop**: `_push_targets_from_gizmos()` updates targets, `solver.step()` computes joint configurations, and `eval_fk()` updates the state [newton/examples/ik/example_ik_h1.py:129-161]().

Sources:
* [newton/examples/ik/example_ik_h1.py:38-161]()

### Data Flow

Title: H1 Humanoid IK Data Flow

```mermaid
graph TD
    A["Viewer Gizmo Interaction (4 EEs)"] --> B["_push_targets_from_gizmos()"]
    B --> C["IKObjectivePosition.set_target_position() (x4)"]
    B --> D["IKObjectiveRotation.set_target_rotation() (x4)"]
    C --> E["IKSolver.step()"]
    D --> E
    E --> F["joint_q (solved)"]
    F --> G["newton.eval_fk()"]
    G --> H["State (updated body_q)"]
    H --> I["Viewer.log_state()"]
    H --> K["Viewer.log_gizmo(snap_to=solved_ee_pose) (x4)"]
```

Sources:
* [newton/examples/ik/example_ik_h1.py:129-161]()

## Custom IK Objective Example

The `example_ik_custom.py` demonstrates how to implement a custom IK objective for collision avoidance using a Franka arm and an interactive sphere obstacle.

### `CollisionSphereAvoidObjective` Class

1. **`_collision_residuals` Kernel**: Calculates penetration penalties using a smooth `softplus` function based on distance and margin [newton/examples/ik/example_ik_custom.py:30-59]().
2. **`CollisionSphereAvoidObjective` Class Definition**: Inherits from `ik.IKObjective` [newton/examples/ik/example_ik_custom.py:73](), implements `residual_dim()`, `compute_residuals()`, and `set_obstacle_center()` [newton/examples/ik/example_ik_custom.py:80-130]().

Sources:
* [newton/examples/ik/example_ik_custom.py:30-130]()

### Data Flow

Title: Custom IK Objective Data Flow

```mermaid
graph TD
    A1["Viewer Gizmo (EE Target)"] --> B["_push_targets_from_gizmos()"]
    A2["Viewer Gizmo (Obstacle)"] --> B
    B --> C["IKObjectivePosition.set_target_position()"]
    B --> D["IKObjectiveRotation.set_target_rotation()"]
    B --> E["CollisionSphereAvoidObjective.set_obstacle_center()"]
    C --> F["IKSolver.step()"]
    D --> F
    E --> F
    F --> G["joint_q (solved)"]
    G --> H["newton.eval_fk()"]
    H --> I["State (updated body_q)"]
    I --> J["Viewer.log_state()"]
    I --> L["Viewer.log_gizmo(snap_to=solved_tcp_pose)"]
    I --> M["Viewer.log_gizmo(obstacle_pos)"]
```

Sources:
* [newton/examples/ik/example_ik_custom.py:250-280]()

## Cube Stacking IK Example

The `example_ik_cube_stacking.py` demonstrates stacking multiple cubes using a Franka Panda arm across multiple simulated worlds, combining IK with a state machine.

### Task Management

Managed via `set_target_pose_kernel` and `advance_task_kernel` [newton/examples/ik/example_ik_cube_stacking.py:26-182]().

Sources:
* [newton/examples/ik/example_ik_cube_stacking.py:26-182]()

### Data Flow

Title: Cube Stacking Task and IK Execution Flow

```mermaid
graph TD
    TaskState["Task State (task_idx, task_time_elapsed)"] --> SetTarget["set_target_pose_kernel"]
    SetTarget --> InterpPos["ee_pos_target_interpolated"]
    SetTarget --> InterpRot["ee_rot_target_interpolated"]
    SetTarget --> GripTarg["gripper_target"]
    InterpPos --> PosObj["IKObjectivePosition.set_target_position()"]
    InterpRot --> RotObj["IKObjectiveRotation.set_target_rotation()"]
    PosObj --> Solver["IKSolver.step()"]
    RotObj --> Solver
    Solver --> SolvedJoints["joint_q (solved)"]
    SolvedJoints --> Broadcast["broadcast_ik_solution_kernel"]
    Broadcast --> Actuators["joint_targets"]
    Actuators --> PhysSolver["Solver.step()"]
    PhysSolver --> SimState["body_q (simulated)"]
    SimState --> AdvTask["advance_task_kernel"]
    AdvTask --> TaskState
    SimState --> FK["eval_fk()"]
    FK --> State["State (updated body_q)"]
    State --> Viewer["Viewer.log_state()"]
    State --> Render["Rendered Robots & Cubes"]
```

Sources:
* [newton/examples/ik/example_ik_cube_stacking.py:350-398]()

---

# Page: Rendering and Visualization

# Rendering and Visualization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/aws_gpu_tests.yml
- changelog/+rtx-dependency-update-7e3ac901.fixed.md
- changelog/977.changed.md
- docs/guide/visualization.rst
- newton/_src/viewer/viewer.py
- newton/_src/viewer/viewer_rtx.py
- newton/_src/viewer/viewer_usd.py
- newton/tests/test_viewer_rtx.py
- newton/tests/test_viewer_usd.py

</details>



Newton provides a unified visualization and rendering architecture centered around the `ViewerBase` abstract class [newton/_src/viewer/viewer.py:125](). This system supports diverse backends ranging from real-time interactive OpenGL windows to headless file recording, USD scene export, and web-based viewers. All viewers share a common API for managing models, logging simulation states, and rendering geometric primitives, shapes, contacts, and custom meshes.

For a comprehensive overview of the viewer system architecture, see the high-level description below, and refer to the child pages for implementation specifics:
- [ViewerGL - Interactive OpenGL Viewer](#5.1) — Real-time OpenGL viewer including camera controls, picking, UI overlays, plotting, and rendering features.
- [Alternative Viewer Backends](#5.2) — Backends including `ViewerRTX`, `ViewerRerun`, `ViewerUSD`, `ViewerViser`, `ViewerFile`, and `ViewerNull`.
- [Viewer Architecture and Implementation](#5.3) — Viewer internals including layers, shape batching, instancing, picking/raycasting, and multi-world offsetting.

**Viewer System Architecture**
```mermaid
graph TB
    subgraph "ViewerBase Abstract Interface [newton/_src/viewer/viewer.py]"
        set_model["set_model(model)"]
        begin_frame["begin_frame(time)"]
        log_state["log_state(state)"]
        log_mesh["log_mesh(name, points, indices)"]
        log_instances["log_instances(name, mesh, xforms)"]
        log_lines["log_lines(name, starts, ends)"]
        log_points["log_points(name, points, radii)"]
        end_frame["end_frame()"]
    end
    
    subgraph "Concrete Viewer Implementations"
        ViewerGL["ViewerGL [newton/_src/viewer/viewer_gl.py]<br/>Interactive OpenGL"]
        ViewerRTX["ViewerRTX [newton/_src/viewer/viewer_rtx.py]<br/>Path-traced RTX"]
        ViewerUSD["ViewerUSD [newton/_src/viewer/viewer_usd.py]<br/>USD File Export"]
    end
    
    subgraph "Physics Data Sources"
        Model["newton.Model"]
        State["newton.State"]
    end
    
    ViewerGL -.implements.-> set_model
    ViewerRTX -.implements.-> set_model
    ViewerUSD -.implements.-> set_model
    
    Model --> set_model
    State --> log_state
```
Sources: [newton/_src/viewer/viewer.py:125-175](), [newton/_src/viewer/viewer_gl.py:198-207](), [newton/_src/viewer/viewer_rtx.py:140-160](), [newton/_src/viewer/viewer_usd.py:77-115]()

---

## Common Viewer Workflow

All concrete viewer implementations follow a standardized lifecycle consisting of initialization, per-frame state logging, and cleanup.

**Viewer Execution Pipeline**
```mermaid
sequenceDiagram
    participant User
    participant Viewer as ViewerBase [newton/_src/viewer/viewer.py]
    participant Model as newton.Model
    participant State as newton.State
    
    User->>Viewer: viewer.set_model(model)
    Viewer->>Viewer: clear_model() & initialize layers
    
    loop Simulation Loop
        User->>Viewer: viewer.begin_frame(time)
        User->>Viewer: viewer.log_state(state)
        Viewer->>Viewer: Update body transforms & render shapes
        User->>Viewer: viewer.end_frame()
    end
    
    User->>Viewer: viewer.close()
    Viewer->>Viewer: Release window/file resources
```
Sources: [newton/_src/viewer/viewer.py:125-175](), [docs/guide/visualization.rst:90-101]()

### 1. Initialization and Model Setup
The viewer is instantiated with backend-specific configuration options (such as window dimensions, frame rates, or output paths) [newton/_src/viewer/viewer_usd.py:90-115](). Calling `set_model(model)` registers the physics model, allocates rendering buffers, sets up shape instance batches, and initializes rendering layers [newton/_src/viewer/viewer.py:125-165]().

### 2. Per-Frame Logging
During the simulation loop, each frame begins with `begin_frame(time)` to update timestamps and reset transient visual markers [newton/_src/viewer/viewer.py:128](). `log_state(state)` evaluates body poses, particle positions, and shape transforms on the GPU, transmitting updated data to the underlying graphics engine or file stream. Frames conclude with `end_frame()` [docs/guide/visualization.rst:95]().

### 3. Cleanup and Teardown
When simulation terminates, calling `close()` or letting the viewer go out of scope flushes active recordings, saves output files (e.g., USD or JSON state logs), and destroys window contexts or GPU handles.

Sources: [newton/_src/viewer/viewer.py:125-175](), [newton/_src/viewer/viewer_usd.py:90-115](), [docs/guide/visualization.rst:90-101]()

---

## Viewer Backends Overview

Newton supplies multiple viewer backends tailored to different operational requirements. For detailed documentation on each backend, refer to the child pages:

- **[ViewerGL - Interactive OpenGL Viewer](#5.1)**: Real-time native window viewer using `pyglet` and `imgui_bundle`, featuring built-in camera navigation, picking, plotting, and UI overlays [newton/_src/viewer/viewer_gl.py:198-207]().
- **[Alternative Viewer Backends](#5.2)**: Covers offline and specialized export backends including `ViewerRTX` (NVIDIA OVRTX path tracing) [newton/_src/viewer/viewer_rtx.py:140-160](), `ViewerUSD` (UsdGeom scene export) [newton/_src/viewer/viewer_usd.py:77-115](), `ViewerRerun` (Rerun.io telemetry) [docs/guide/visualization.rst:46](), `ViewerViser` (Web/Jupyter visualization) [docs/guide/visualization.rst:49](), `ViewerFile` (binary/JSON state recording) [docs/guide/visualization.rst:35](), and `ViewerNull` (headless execution) [docs/guide/visualization.rst:52]().

Sources: [newton/_src/viewer/viewer_gl.py:198-207](), [newton/_src/viewer/viewer_rtx.py:140-160](), [newton/_src/viewer/viewer_usd.py:77-115](), [docs/guide/visualization.rst:35-55]()

---

## Viewer Architecture and Implementation

The internal architecture of the viewer subsystem relies on high-performance GPU kernels, structured instancing, layer management, and multi-world spatial offsets.

For deep technical details on these internals—including shape batching, instancing buffers, raycasting/picking algorithms, and multi-world offset computations—see **[Viewer Architecture and Implementation](#5.3)**.

Sources: [newton/_src/viewer/viewer.py:60-140](), [newton/_src/viewer/viewer_gl.py:118-195]()

---

# Page: ViewerGL - Interactive OpenGL Viewer

# ViewerGL - Interactive OpenGL Viewer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+viewer-gl-init-cleanup-175294b8.fixed.md
- changelog/+viewer-gl-min-version-f538024c.changed.md
- changelog/+viewer-gl-msaa-window-config-ff823100.fixed.md
- newton/_src/viewer/gl/opengl.py
- newton/_src/viewer/viewer_gl.py
- newton/tests/test_viewer_controls.py
- newton/tests/test_viewer_get_frame.py

</details>



`ViewerGL` is Newton's real-time OpenGL-based visualization backend for interactive simulation development and debugging. It provides camera navigation, object picking, wind forces, performance overlays, and an extensible ImGui-based UI for model introspection. This viewer is designed for local development workflows where immediate visual feedback and interaction are essential.

For alternative visualization backends, see:
- Alternative Viewer Backends for `ViewerRerun`, `ViewerUSD`, `ViewerViser`, and `ViewerNull`
- Viewer Architecture and Implementation for shared base functionality across all viewer types

---

## Architecture and Class Hierarchy

`ViewerGL` extends `ViewerBase` and implements the complete viewer interface with OpenGL rendering and GLFW window management. The architecture separates concerns into distinct components for rendering, interaction, and UI.

Title: ViewerGL Component Relationship Map
```mermaid
graph TB
    ViewerBase["ViewerBase<br/>(viewer.py)"]
    ViewerGL["ViewerGL<br/>(viewer_gl.py)"]
    RendererGL["RendererGL<br/>(gl/opengl.py)"]
    Camera["Camera<br/>(camera.py)"]
    Picking["Picking<br/>(picking.py)"]
    Wind["Wind<br/>(wind.py)"]
    ViewerGui["ViewerGui<br/>(viewer_gui.py)"]
    
    ViewerBase -->|"inherits"| ViewerGL
    ViewerGL -->|"owns"| RendererGL
    ViewerGL -->|"owns"| Camera
    ViewerGL -->|"owns"| Picking
    ViewerGL -->|"owns"| Wind
    ViewerGL -->|"owns"| ViewerGui
    
    MeshGL["MeshGL"]
    LinesGL["LinesGL"]
    MeshInstancerGL["MeshInstancerGL"]
    
    RendererGL -->|"manages"| MeshGL
    RendererGL -->|"manages"| LinesGL
    RendererGL -->|"manages"| MeshInstancerGL
```
Sources: [newton/_src/viewer/viewer_gl.py:161-207](), [newton/_src/viewer/viewer.py:30-196]()

### Key Components

| Component | Class/File | Purpose |
|-----------|-----------|---------|
| **ViewerGL** | `viewer_gl.py:161` | Main viewer implementation with OpenGL rendering |
| **RendererGL** | `gl/opengl.py:180` | Low-level OpenGL rendering, shader management, PBR lighting |
| **Camera** | `camera.py` | First-person camera with WASD navigation and mouse look |
| **Picking** | `picking.py` | Ray-cast object selection and spring-based manipulation |
| **Wind** | `wind.py` | Apply uniform wind forces to dynamic bodies |
| **ViewerGui** | `viewer_gui.py` | ImGui integration for overlay panels and controls |
| **MeshGL** | `gl/opengl.py:180` | Single mesh with VBO/VAO/EBO, supports textures |
| **LinesGL** | `gl/opengl.py:382` | Batch line rendering with per-line colors |
| **MeshInstancerGL** | `gl/opengl.py:507` | Instanced mesh rendering with per-instance transforms/colors |

Sources: [newton/_src/viewer/viewer_gl.py:161-207](), [newton/_src/viewer/gl/opengl.py:180-230]()

---

## Initialization, MSAA, and Window Configuration

### Constructor Parameters and Window Config

`ViewerGL` initializes its window, OpenGL context, and rendering buffers upon instantiation. If initialization fails or the OpenGL driver version is older than 3.3, it cleans up resources and raises appropriate exceptions (such as `ContextException`) to prevent leaving windows open in the background [changelog/+viewer-gl-min-version-f538024c.changed.md:1](), [changelog/+viewer-gl-init-cleanup-175294b8.fixed.md:1]().

Scene anti-aliasing (MSAA) handles cases where the driver offers no multi-sampled window config by falling back safely and requesting window configurations matching the sample count used by the scene renderer [changelog/+viewer-gl-msaa-window-config-ff823100.fixed.md:1]().

Sources: [newton/_src/viewer/viewer_gl.py](), [changelog/+viewer-gl-msaa-window-config-ff823100.fixed.md:1](), [changelog/+viewer-gl-min-version-f538024c.changed.md:1](), [changelog/+viewer-gl-init-cleanup-175294b8.fixed.md:1]()

---

## Camera System

The camera uses a first-person control scheme with keyboard movement and mouse look. Camera speed defaults to `4.0` meters per second and validates finite non-negative values [newton/tests/test_viewer_controls.py:139-169]().

### Camera Controls

| Input | Action |
|-------|--------|
| **W/S** | Move forward/backward |
| **A/D** | Strafe left/right |
| **Q/E** | Move down/up |
| **Mouse Drag** | Rotate view (pitch/yaw) |
| **Mouse Scroll** | Adjust camera speed |

Sources: [newton/tests/test_viewer_controls.py:139-169]()

---

## Interactive Features and Picking

Object picking enables mouse-based selection and manipulation of dynamic bodies using raycasting and spring forces.

Title: Picking Pipeline and Execution Flow
```mermaid
graph TD
    subgraph "Interaction Space"
        MousePress["on_mouse_press<br/>(viewer_gl.py)"]
        PickingPick["Picking.pick<br/>(picking.py)"]
    end
    
    subgraph "Physics & Computation Space"
        RayCast["ray_intersect_shape<br/>(raycast.py)"]
        ComputePick["compute_pick_state_kernel<br/>(kernels.py)"]
        UpdatePick["update_pick_target_kernel<br/>(kernels.py)"]
        ApplyForce["apply_picking_force_kernel<br/>(kernels.py)"]
        BodyForce["State.body_f"]
    end
    
    MousePress -->|"ray_start, ray_dir"| PickingPick
    PickingPick --> RayCast
    RayCast -->|"hit_body"| ComputePick
    ComputePick -->|"PickingState"| UpdatePick
    UpdatePick --> ApplyForce
    ApplyForce -->|"wp.atomic_add"| BodyForce
```
Sources: [newton/_src/viewer/viewer_gl.py](), [newton/_src/viewer/picking.py]()

---

## Rendering System and Pipeline

### Rendering Lifecycle

Newton's GL viewer manages shape transformations through Warp kernels and renders via `RendererGL` [newton/_src/viewer/viewer_gl.py:80-160]().

Title: Frame Rendering and Shape Transformation Pipeline
```mermaid
graph TD
    subgraph "Frame Lifecycle (viewer_gl.py)"
        BeginFrame["begin_frame(time)"]
        LogState["log_state(state)"]
        EndFrame["end_frame()"]
    end
    
    subgraph "Internal Processing"
        UpdateXform["_compute_shape_vbo_xforms<br/>(viewer_gl.py)"]
        Draw["RendererGL.render<br/>(gl/opengl.py)"]
    end
    
    LogState --> UpdateXform
    UpdateXform --> Draw
    Draw --> EndFrame
```
Sources: [newton/_src/viewer/viewer_gl.py:80-160](), [newton/_src/viewer/gl/opengl.py]()

---

## UI and Overlay System

`ViewerGL` integrates Dear ImGui via `ViewerGui` to present interactive controls, inspection panels, time-series plotting, and performance diagnostics. ImGui time deltas and DPI scaling are managed across frames, ensuring robust recovery on callback exceptions [newton/tests/test_viewer_controls.py:26-138]().

Sources: [newton/tests/test_viewer_controls.py:26-138](), [newton/_src/viewer/viewer_gui.py]()

---

## Offscreen Rendering and Frame Capture

`ViewerGL` supports capturing the framebuffer as a Warp array or NumPy array via pixel buffer objects (PBOs) and `get_frame()` [newton/tests/test_viewer_get_frame.py:80-141](). When rendering is paused or during headless execution, frame states remain stable and can be retrieved or validated across window resizes [newton/tests/test_viewer_get_frame.py:80-141]().

Sources: [newton/tests/test_viewer_get_frame.py:80-141](), [newton/_src/viewer/viewer_gl.py]()

---

## Key Methods Reference

### Lifecycle and Frame Methods

| Method | Description |
|--------|-------------|
| `begin_frame(time)` | Start frame, set simulation time, clear previous frame data [newton/tests/test_viewer_get_frame.py:95-96]() |
| `log_state(state)` | Process and buffer model bodies and particles for rendering [newton/tests/test_viewer_get_frame.py:110]() |
| `end_frame()` | Finalize rendering, swap buffers, and process UI events [newton/tests/test_viewer_get_frame.py:96]() |
| `get_frame()` | Retrieve the current rendered frame as an array [newton/tests/test_viewer_get_frame.py:98]() |
| `set_rendering_paused(paused)` | Pause or resume rendering updates [newton/tests/test_viewer_get_frame.py:94]() |

Sources: [newton/tests/test_viewer_get_frame.py:80-141](), [newton/_src/viewer/viewer_gl.py]()

---

# Page: Alternative Viewer Backends

# Alternative Viewer Backends

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/aws_gpu_tests.yml
- changelog/+rtx-dependency-update-7e3ac901.fixed.md
- changelog/977.changed.md
- docs/guide/visualization.rst
- newton/_src/viewer/viewer.py
- newton/_src/viewer/viewer_file.py
- newton/_src/viewer/viewer_rtx.py
- newton/_src/viewer/viewer_usd.py
- newton/tests/test_viewer_rtx.py
- newton/tests/test_viewer_usd.py

</details>



## Purpose and Scope

This page documents Newton's alternative viewer backends (`ViewerRTX`, `ViewerRerun`, `ViewerUSD`, `ViewerViser`, `ViewerFile`, and `ViewerNull`) defined alongside the interactive OpenGL viewer. These backends support use cases ranging from real-time ray-traced rendering and web-based remote visualization to offline timeline analysis, Universal Scene Description (`.usd`) export, serialization to disk, and headless CI/CD performance benchmarking. For real-time OpenGL rendering, see ViewerGL - Interactive OpenGL Viewer. For internal rendering pipelines, shape batching, and instancing details, see Viewer Architecture and Implementation.

Sources: [docs/guide/visualization.rst:9-10](), [newton/_src/viewer/viewer.py:102-115]()

---

## Overview and Backend Selection

Newton provides multiple viewer backends inheriting from the abstract base class `ViewerBase` [newton/_src/viewer/viewer.py:125-125](). Each backend caters to distinct workflows:

| Backend | Primary Use Case | Output Type | Interactive |
|---------|-----------------|-------------|-------------|
| `ViewerRTX` | High-fidelity ray-traced rendering | Real-time display | Yes |
| `ViewerRerun` | Analysis and debugging with timeline | Rerun.io web/native | Yes (timeline scrubbing) |
| `ViewerUSD` | Recording to Universal Scene Description | `.usd` file | No (playback in DCC tools) |
| `ViewerViser` | Web-based remote viewing | Web browser | Yes (camera controls) |
| `ViewerFile` | Recording simulation to disk | `.json` / `.bin` (CBOR2) | No (replay only) |
| `ViewerNull` | Headless testing and CI/CD | None | No |

Sources: [newton/_src/viewer/viewer.py:102-115](), [newton/_src/viewer/viewer_rtx.py:140-149](), [newton/_src/viewer/viewer_usd.py:77-84](), [newton/_src/viewer/viewer_file.py:34-45]()

---

## Viewer Backend Architecture and Class Hierarchy

All viewer backends implement the interface defined by `ViewerBase` [newton/_src/viewer/viewer.py:125-130](), managing shared state such as `device`, `picking_enabled`, and `_layers`. The following diagram maps the logical viewer components to their implementation classes in the codebase.

```mermaid
classDiagram
    class ViewerBase {
        <<abstract>>
        +wp.device device
        +dict _layers
        +Layer layer
        +clear_model()*
        +begin_frame(time)*
        +end_frame()*
        +log_state(state)
        +log_mesh(name, points, indices)*
        +log_instances(name, mesh, xforms, scales)*
        +log_lines(name, starts, ends, colors)*
        +log_points(name, points, radii, colors)*
        +close()*
    }
    
    class ViewerGL {
        +RendererGL renderer
        +Camera camera
        +Picking picking
        +ViewerGui ui
    }

    class ViewerRTX {
        +ovrtx.Viewer _viewer
        +ovstage.Stage _stage
        +bool headless
    }
    
    class ViewerRerun {
        +str app_id
        +bool keep_historical_data
        +show_notebook()
    }
    
    class ViewerUSD {
        +str output_path
        +Usd.Stage stage
        +int fps
    }
    
    class ViewerViser {
        +ViserServer _server
        +str url
        +dict _scene_handles
    }

    class ViewerFile {
        +str output_path
        +RingBuffer _frames
        +ArrayCache _cache
    }
    
    class ViewerNull {
        +int num_frames
        +bool benchmark
        +benchmark_result()
    }
    
    ViewerBase <|-- ViewerGL
    ViewerBase <|-- ViewerRTX
    ViewerBase <|-- ViewerRerun
    ViewerBase <|-- ViewerUSD
    ViewerBase <|-- ViewerViser
    ViewerBase <|-- ViewerFile
    ViewerBase <|-- ViewerNull
```

Sources: [newton/_src/viewer/viewer.py:125-142](), [newton/_src/viewer/viewer_rtx.py:140-150](), [newton/_src/viewer/viewer_usd.py:77-90](), [newton/_src/viewer/viewer_file.py:39-45]()

---

## ViewerRTX: High-Fidelity Ray-Traced Rendering

`ViewerRTX` inherits from `ViewerUSD` [newton/_src/viewer/viewer_rtx.py:140-140]() and integrates with NVIDIA's Omniverse RTX Renderer (`ovrtx`) and `ovstage` libraries for real-time ray-traced visualization.

### Key Features and Implementation
- **Borrowed Stage**: Can render an existing USD stage by binding simulation bodies to prims on that stage using `write_prim_world_matrices` and `write_transforms` CUDA kernels [newton/_src/viewer/viewer_rtx.py:60-109](), [newton/tests/test_viewer_rtx.py:62-71](). This requires `ovrtx` and `ovstage` packages [newton/tests/test_viewer_rtx.py:24-25]().
- **Headless Operation**: Supports headless execution for server-side generation or automated verification [newton/tests/test_viewer_rtx.py:43-43]().
- **Runtime Updates**: Updates rigid-body transforms and deforming-mesh vertices efficiently via `ovstage` without rebuilding the USD stage on every frame [newton/_src/viewer/viewer_rtx.py:140-149]().

Sources: [newton/_src/viewer/viewer_rtx.py:60-149](), [newton/tests/test_viewer_rtx.py:24-94]()

---

## ViewerRerun: Timeline-Based Analysis

`ViewerRerun` targets the [Rerun.io](https://www.rerun.io/) visualization ecosystem, designed for live streaming and offline multi-modal inspection.

### Key Features
- **Historical Data Management**: Governed by `keep_historical_data` [newton/_src/viewer/viewer_rerun.py:148-151](). Disabling historical storage keeps memory consumption bounded during extended simulation runs.
- **Environment Detection**: Detects Jupyter notebook contexts automatically via `is_jupyter_notebook()` to initialize inline web displays [newton/_src/viewer/viewer_rerun.py:19-25]().
- **Texture Alignment**: Automatically normalizes and transforms texture UVs to match Rerun's top-left image origin convention [newton/_src/viewer/viewer_rerun.py:68-76]().

Sources: [newton/_src/viewer/viewer_rerun.py:19-160]()

---

## ViewerUSD: Universal Scene Description Export

`ViewerUSD` records simulation frames into a standard `.usd` file for interoperability with DCC tools like Omniverse, Houdini, and Blender.

### Implementation Details
- **Stage Initialization**: Instantiates a `Usd.Stage` [newton/_src/viewer/viewer_usd.py:134-136]() configured with specified frames per second, start time codes [newton/_src/viewer/viewer_usd.py:137-139](), and up-axis preferences (`X`, `Y`, or `Z`) [newton/_src/viewer/viewer_usd.py:141-147]().
- **Native Gprims**: Exports primitive shapes (spheres, capsules, cylinders, cones, boxes, and ellipsoids) as native `UsdGeom` Gprims instead of discrete triangle meshes [changelog/977.changed.md:1]().
- **Point Instancing**: Utilizes `UsdGeom.PointInstancer` for efficient scene representation of repeated geometry [newton/_src/viewer/viewer_usd.py:158-171]().
- **Atomic Texture Writing**: Writes embedded texture assets using temporary files (`tempfile.mkstemp`) followed by atomic replacement (`os.replace`) to avoid partial read issues by external DCC parsers [newton/_src/viewer/viewer_usd.py:183-202]().

Sources: [newton/_src/viewer/viewer_usd.py:119-202](), [changelog/977.changed.md:1]()

---

## ViewerViser: Web-Based Remote Viewing

`ViewerViser` interfaces with the `viser` library to expose an interactive web server interface directly from Python simulation scripts.

### Features
- **Remote Access**: Exposes public or local network URLs for remote browser visualization [newton/_src/viewer/viewer_viser.py:170-173]().
- **Scene Handles**: Maps Newton shapes and particle sets to `viser` scene primitives for batched transform updates [newton/_src/viewer/viewer_viser.py:154-160]().
- **Interactive Plotting**: Supports time-series data logging via `log_scalar()` with rolling buffers to render live charts in the browser control panel [newton/_src/viewer/viewer_viser.py:135-141]().

Sources: [newton/_src/viewer/viewer_viser.py:24-190]()

---

## ViewerFile: Serialization and Recording to Disk

`ViewerFile` provides serialization support, flushing simulation states and geometric definitions to disk in JSON or binary CBOR2 formats.

### Core Data Structures
- `RingBuffer`: A fixed-capacity buffer implementing a list-like interface that overwrites oldest entries upon saturation, used for managing sliding window recordings [newton/_src/viewer/viewer_file.py:39-68]().
- `ArrayCache`: Assigns monotonically increasing integer IDs to unique assets (such as meshes and textures) to avoid redundant serialization during repeated logging cycles [newton/_src/viewer/viewer_file.py:130-165]().

Sources: [newton/_src/viewer/viewer_file.py:39-165]()

---

## ViewerNull: Headless Benchmarking and Testing

`ViewerNull` is a zero-overhead, no-op backend designed for headless execution, automated testing, and performance profiling.

- **Benchmarking**: When initialized with `benchmark=True`, measures execution frames per second (FPS) using `wp.synchronize()` and `time.perf_counter()` following a warmup phase [newton/_src/viewer/viewer_null.py:139-146]().
- **Stub Methods**: Implements empty bodies for all logging and drawing routines to eliminate runtime overhead during headless batch jobs [newton/_src/viewer/viewer_null.py:60-95]().

Sources: [newton/_src/viewer/viewer_null.py:18-95](), [newton/_src/viewer/viewer_null.py:133-182]()

---

## Data Flow and State Synchronization

The following diagram illustrates how simulation data flows from the `Model` and `State` into the alternative viewer backends, highlighting multi-world spatial offsetting and transform pipeline execution.

```mermaid
graph TD
    subgraph "Simulation Domain"
        M["newton.Model"] --> S["newton.State"]
        S --> |"q_pos / q_rot"| FK["eval_fk()"]
    end

    subgraph "Viewer Logic (ViewerBase)"
        FK --> LS["log_state(state)"]
        LS --> WO["compute_world_offsets()"]
        WO --> KERN["_compute_shape_vbo_xforms kernel"]
    end

    subgraph "Backend Implementation"
        KERN --> |"World Transforms"| B0["ViewerRTX.log_instances()"]
        KERN --> |"World Transforms"| B1["ViewerRerun.log_instances()"]
        KERN --> |"World Transforms"| B2["ViewerUSD.log_instances()"]
        KERN --> |"World Transforms"| B3["ViewerViser.log_instances()"]
    end
```

Sources: [newton/_src/viewer/viewer.py:125-142](), [newton/_src/viewer/viewer_usd.py:77-90](), [newton/_src/viewer/viewer_rtx.py:60-109]()

---

## Summary of Backend Features

| Feature | `ViewerGL` | `ViewerRTX` | `ViewerRerun` | `ViewerUSD` | `ViewerViser` | `ViewerNull` |
| :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Interactive** | Yes | Yes | Partial | No | Yes | No |
| **Headless** | Yes | Yes | Yes | Yes | Yes | Yes |
| **Notebooks** | No | No | Yes | No | Yes | No |
| **Persistence** | No | No | Optional | File | Optional | No |
| **Plotting** | No | No | Yes | No | Yes | No |

Sources: [newton/_src/viewer/viewer.py:125-142](), [newton/_src/viewer/viewer_rtx.py:140-149](), [newton/_src/viewer/viewer_usd.py:77-90](), [newton/_src/viewer/viewer_file.py:34-45](), [newton/_src/viewer/viewer_null.py:18-58]()

---

# Page: Viewer Architecture and Implementation

# Viewer Architecture and Implementation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+viewer-gl-init-cleanup-175294b8.fixed.md
- changelog/+viewer-gl-min-version-f538024c.changed.md
- changelog/+viewer-gl-msaa-window-config-ff823100.fixed.md
- changelog/977.changed.md
- newton/_src/viewer/gl/opengl.py
- newton/_src/viewer/viewer.py
- newton/_src/viewer/viewer_gl.py
- newton/_src/viewer/viewer_usd.py
- newton/tests/test_viewer_controls.py
- newton/tests/test_viewer_get_frame.py
- newton/tests/test_viewer_usd.py

</details>



This page documents the internal architecture and implementation of Newton's viewer system, focusing on the base abstraction layer, shape batching/instancing mechanisms, multi-world spatial offsetting, and specialized rendering optimizations. For usage information about specific viewer backends, see [ViewerGL - Interactive OpenGL Viewer](#5.1) and [Alternative Viewer Backends](#5.2).

## Overview

Newton's viewer system is built on an abstract base class (`ViewerBase`) that defines a common API for logging geometric primitives, mesh instances, and simulation state. Concrete backend implementations inherit from this base and provide rendering through different technologies (OpenGL, Rerun.io, USD, Viser, etc.). The architecture separates the concerns of shape management (batching, instancing, transform updates) from backend-specific rendering logic.

### Viewer System Architecture

Title: Viewer Architecture and Implementation
```mermaid
graph TB
    subgraph "Core Abstraction Layer"
        ViewerBase["ViewerBase<br/>newton/_src/viewer/viewer.py"]
        Layer["Layer<br/>newton/_src/viewer/viewer.py"]
    end

    subgraph "Backend Implementations"
        ViewerGL["ViewerGL<br/>OpenGL real-time"]
        ViewerRTX["ViewerRTX<br/>NVIDIA OVRTX"]
        ViewerRerun["ViewerRerun<br/>Rerun.io logging"]
        ViewerUSD["ViewerUSD<br/>USD export"]
        ViewerViser["ViewerViser<br/>Browser-based WebGL"]
        ViewerNull["ViewerNull<br/>Headless/Benchmark"]
    end

    subgraph "Shape Management"
        ShapeInstances["ShapeInstances<br/>inner class"]
        GeometryCache["_geometry_cache<br/>geometry hash → mesh path"]
    end

    subgraph "Multi-World Support"
        WorldOffsets["world_offsets<br/>wp.array(vec3)"]
        ComputeOffsets["compute_world_offsets<br/>newton/utils.py"]
    end

    subgraph "Warp Kernels"
        UpdateXforms["update_shape_xforms<br/>kernels.py"]
        RepackColors["repack_shape_colors<br/>kernels.py"]
        ComputeShapeVBOXforms["_compute_shape_vbo_xforms<br/>viewer_gl.py"]
    end

    ViewerBase --> Layer
    Layer --> ShapeInstances
    ViewerBase --> GeometryCache
    ViewerBase --> WorldOffsets

    ViewerBase -.inherits.-> ViewerGL
    ViewerBase -.inherits.-> ViewerRTX
    ViewerBase -.inherits.-> ViewerRerun
    ViewerBase -.inherits.-> ViewerUSD
    ViewerBase -.inherits.-> ViewerViser
    ViewerBase -.inherits.-> ViewerNull

    ShapeInstances --> UpdateXforms
    ViewerBase --> RepackColors
    WorldOffsets --> UpdateXforms
    ViewerGL --> ComputeShapeVBOXforms
```
Sources: [newton/_src/viewer/viewer.py:49-70](), [newton/_src/viewer/viewer.py:102-127](), [newton/_src/viewer/viewer_gl.py:178-196](), [newton/_src/viewer/viewer_rtx.py:154-164](), [docs/guide/visualization.rst:27-54]()

## ViewerBase and Layer System

`ViewerBase` manages the lifecycle of simulation visualization. A key feature is the `Layer` system, which allows multiple models or solvers to be rendered in the same viewer independently.

### Layer Management
Each `Layer` represents a single model/solver rendering output. It owns shape-instance batches, world offsets, and visibility toggles [newton/_src/viewer/viewer.py:60-70]().
- **Name Prefixing**: Layers use a `layer_id` to prefix backend object names (e.g., `/layers/my_robot/mesh`), preventing collisions in backends like USD or Rerun [newton/_src/viewer/viewer.py:96-100]().
- **Layer Transforms**: Each layer can have a `wp.transform` applied to all its contents, allowing side-by-side comparisons of different simulation runs [newton/_src/viewer/viewer.py:70-70]().

Sources: [newton/_src/viewer/viewer.py:60-100]()

### Core Responsibilities

| Responsibility | Implementation | Purpose |
|----------------|----------------|---------|
| **Shape Batching** | `_populate_shapes()` | Groups shapes by geometry for instanced rendering [newton/_src/viewer/viewer.py:1260-1310]() |
| **Geometry Caching** | `_geometry_cache` | Deduplicates mesh assets using geometry hash keys [newton/_src/viewer/viewer.py:164-164]() |
| **Transform Updates** | `ShapeInstances.update()` | Computes world-space transforms per frame [newton/_src/viewer/viewer.py:1169-1200]() |
| **World Offsetting** | `world_offsets` | Spatially separates parallel environments [newton/_src/viewer/viewer.py:177-178]() |

Sources: [newton/_src/viewer/viewer.py:125-178]()

## Shape Batching and Instancing System

The batching system groups shapes that share the same geometry into `ShapeInstances` objects. Each unique geometry is identified by a hash derived from its type, scale, and source data.

### Geometry Hashing and Instance Creation

Title: Geometry Batching Pipeline
```mermaid
graph TB
    Shape["Shape from Model<br/>geo_type, geo_scale,<br/>geo_thickness"]

    HashCompute["_hash_geometry()<br/>hash(geo_type, geo_scale, thickness)"]

    Shape --> HashCompute

    GeoCacheCheck{"Geometry<br/>exists?"}
    HashCompute --> GeoCacheCheck

    GeoCacheCheck -->|"No"| CreateMesh["_populate_geometry()<br/>backend.log_mesh()"]
    GeoCacheCheck -->|"Yes"| ReuseMesh["Reuse cached path"]

    CreateMesh --> GeometryCache["_geometry_cache[geo_hash] = mesh_path"]

    InstanceCheck{"ShapeInstances<br/>exists?"}
    GeometryCache --> InstanceCheck

    InstanceCheck -->|"No"| CreateInstance["Create new ShapeInstances<br/>for this batch"]
    InstanceCheck -->|"Yes"| AddToInstance["Add to existing batch"]
```
Sources: [newton/_src/viewer/viewer.py:1260-1310](), [newton/_src/viewer/viewer.py:1335-1400]()

### ShapeInstances Class

The `ShapeInstances` class accumulates per-instance data and computes world-space transforms during rendering.

| Field | Type | Purpose |
|-------|------|---------|
| `parents` | `wp.array(int)` | Body index for each shape (-1 for static) [newton/_src/viewer/viewer.py:1169-1169]() |
| `xforms` | `wp.array(transform)` | Local transforms relative to parent body [newton/_src/viewer/viewer.py:1170-1170]() |
| `world_xforms` | `wp.array(transform)` | Computed world-space transforms (output buffer) [newton/_src/viewer/viewer.py:1174-1174]() |

Sources: [newton/_src/viewer/viewer.py:1169-1200]()

### Transform Update Pipeline

Each frame, `ShapeInstances.update()` launches the `update_shape_xforms` kernel to compute world-space transforms by composing body transforms with local shape transforms and applying world offsets and layer transforms.

Title: Frame Update Sequence
```mermaid
sequenceDiagram
    participant Viewer as ViewerBase
    participant Instances as ShapeInstances
    participant Kernel as update_shape_xforms
    participant Backend as Viewer Backend

    Viewer->>Instances: update(state, world_offsets, layer_xform)
    Instances->>Kernel: Launch update_shape_xforms
    
    Note over Kernel: world_xform = body_q[parent] * local_xform<br/>Apply world_offsets[shape_world]<br/>Apply layer_xform
    
    Kernel->>Instances: Write world_xforms
    Instances-->>Viewer: world_xforms ready
    Viewer->>Backend: log_instances(name, mesh, world_xforms, ...)
```
Sources: [newton/_src/viewer/viewer.py:1210-1255](), [newton/_src/viewer/kernels.py:158-185]()

## Multi-World Rendering

Multi-world support allows Newton to render parallel simulation environments by applying spatial offsets to each world's geometry.

### World Offset Computation

The viewer automatically computes a grid layout for multiple worlds if offsets are not manually provided.

1.  **Estimate Extents**: `estimate_world_extents` kernel finds the min/max bounds of all shapes in each world [newton/_src/viewer/kernels.py:198-227]().
2.  **Grid Layout**: `compute_world_offsets` (from `newton.utils`) arranges worlds in a 2D grid based on the estimated spacing [newton/_src/viewer/viewer.py:20-20]().
3.  **Kernel Application**: The `update_shape_xforms` kernel adds the corresponding `world_offsets[wi]` to the position of every shape in world `wi` [newton/_src/viewer/kernels.py:181-181]().

Sources: [newton/_src/viewer/viewer.py:20-28](), [newton/_src/viewer/kernels.py:158-185]()

## Interactive Picking System

The `Picking` system allows users to interact with bodies via mouse dragging in the viewer [newton/_src/viewer/picking.py:24-24]().

- **Raycasting**: When a user clicks, `ray_intersect_shape` is used to find the hit body [newton/_src/geometry/raycast.py:382-427]().
- **Force Application**: The `apply_picking_force_kernel` computes a spring-damper force to pull the `picked_point_local` toward the `picking_target_world` [newton/_src/viewer/kernels.py:63-128]().
- **Adaptive Clamping**: Forces are clamped based on `pick_effective_mass` to prevent instability on light objects while allowing enough force to move entire articulations [newton/_src/viewer/picking.py:84-88](), [newton/_src/viewer/kernels.py:102-111]().

Sources: [newton/_src/viewer/picking.py:17-163](), [newton/_src/viewer/kernels.py:63-128](), [newton/_src/geometry/raycast.py:382-427]()

## Backend Implementations

### ViewerGL (OpenGL)
ViewerGL uses `MeshInstancerGL` for high-performance rendering [newton/_src/viewer/viewer_gl.py:24](). It features a specialized `_compute_shape_vbo_xforms` kernel that prepares `mat44` transform matrices directly for GPU VBOs, including mesh scaling [newton/_src/viewer/viewer_gl.py:110-176]().

### ViewerRTX (NVIDIA OVRTX)
`ViewerRTX` builds a USD scene and uses the OVRTX renderer for real-time path-traced rendering. It updates rigid-body transforms and deforming-mesh vertices via the OVRTX attribute interface or OVStage [newton/_src/viewer/viewer_rtx.py:154-164](). It uses `write_transforms` and `write_prim_world_matrices` kernels to efficiently update transforms for the renderer [newton/_src/viewer/viewer_rtx.py:73-121]().

### ViewerRerun
Logs simulation data to the Rerun.io visualization tool. It manages mesh assets and uses `rr.InstancePoses3D` for efficient transform updates of instanced geometry.

### ViewerUSD
Creates a USD stage and uses `UsdGeom.PointInstancer` to visualize simulation frames. It supports time-sampled transforms for high-fidelity recording.

Sources: [newton/_src/viewer/viewer_gl.py:110-176](), [newton/_src/viewer/viewer_rtx.py:73-121](), [newton/_src/viewer/viewer_rtx.py:154-164]()

---

# Page: Sensors and Perception

# Sensors and Perception

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deformable-visual-cleanup-4f1c8e2b.skip
- changelog/3223.added.md
- changelog/4457.added.md
- docs/concepts/deformable_objects.rst
- newton/_src/geometry/deformable_visual.py
- newton/_src/geometry/deformable_visual_binding.py
- newton/_src/sensors/sensor_camera.py

</details>



Newton provides a GPU-accelerated sensor system for generating synthetic perception data and physical measurements from simulations. The system includes high-fidelity ray-traced visual sensors and physical sensors for robotics, such as IMUs and contact force sensors.

---

## System Architecture

The sensor system is divided into visual perception (ray-tracing) and physical measurements. Visual sensors leverage Warp-based ray tracing to render data across multiple worlds simultaneously, while physical sensors interface directly with the simulation state and solver outputs.

### Component Diagram

```mermaid
graph TB
    subgraph "User API"
        SCamera["SensorCamera<br/>newton.sensors.SensorCamera"]
        SC["SensorContact<br/>newton.sensors.SensorContact"]
        SIMU["SensorIMU<br/>newton.sensors.SensorIMU"]
        SFT["SensorFrameTransform<br/>newton.sensors.SensorFrameTransform"]
    end

    subgraph "Core Rendering"
        RC["RenderContext<br/>newton._src.sensors.sensor_camera_render.RenderContext"]
        Render["render_megakernel<br/>newton._src.sensors.sensor_camera_render.render"]
        Utils["Utils<br/>newton._src.sensors.sensor_camera_render.Utils"]
    end

    subgraph "Acceleration Structures"
        BVH["BVH Logic<br/>newton.geometry"]
        RayCast["raytrace_closest_hit<br/>newton._src.sensors.sensor_camera_render.raytrace"]
    end

    subgraph "Physical Measurement"
        Contacts["Contacts<br/>newton.sim.Contacts"]
        FK["eval_fk<br/>newton.sim.eval_fk"]
        SolverObservables["SolverObservables<br/>newton.solvers.observables.SolverObservables"]
    end

    subgraph "Newton Data"
        Model["Model<br/>newton.sim.Model"]
        State["State<br/>newton.sim.State"]
        DeformableVisuals["DeformableVisuals<br/>newton.geometry.deformable_visual.DeformableVisuals"]
    end

    Model --> SCamera
    Model --> SC
    Model --> SIMU
    Model --> SFT
    SCamera --> RC
    State --> SCamera
    State --> SC
    State --> SIMU
    State --> SFT
    State --> DeformableVisuals

    RC --> BVH
    RC --> Render
    RC --> Utils

    SC --> Contacts
    SC --> SolverObservables
    SIMU --> SolverObservables
    SFT --> FK

    Render --> RayCast
    RayCast -.queries.-> WarpBVH["wp.Bvh"]
    SCamera --> DeformableVisuals

```

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126](), [newton/_src/sensors/sensor_camera.py:134-136](), [newton/_src/geometry/deformable_visual.py:161-177]()

---

## Visual Perception

The primary visual sensor is `SensorCamera`, which provides a high-performance, batched rendering pipeline. The previously available `SensorTiledCamera` is now deprecated.

### Camera Sensors and Warp Raytracing
`SensorCamera` uses Warp-based ray tracing to render various image channels: `color` (RGBA), `hdr_color` (vec3f), `depth` (float32), `forward_depth` (float32), `normal` (vec3f), `albedo` (uint32), and `shape_index` (uint32). It supports multi-world rendering by leveraging a grouped BVH structure where each simulation world is treated as a separate group. `SensorCamera` renders one view per world-space camera transform passed to its `update()` method [newton/_src/sensors/sensor_camera.py:77-79](). The caller is responsible for providing camera-space rays and per-view transforms, which can be computed from USD camera data using helper methods like `compute_camera_rays_pinhole_usd()` and `compute_camera_transforms_usd()`.

`SensorCamera` also supports rendering deformable visual meshes, which are skinned from the state each frame. These meshes can render with their UV textures if `RenderConfig.enable_textures` is set [newton/_src/sensors/sensor_camera.py:88-91](). The scene can be lit by a default light created via `create_default_light()` and hemispheric ambient light set via `set_ambient_light()` [newton/_src/sensors/sensor_camera.py:95-96]().

For details, see [Camera Sensors and Warp Raytracing](#6.1).

**Key Features:**
*   **Multi-World Batching:** Renders all worlds and cameras in a single "megakernel" launch.
*   **Output Channels:** Supports semantic segmentation via `shape_index` and physical measurements like `depth` and `normal`.
*   **Acceleration:** Uses `wp.Bvh` for shapes and particles, requiring explicit `refit` calls during the simulation loop.
*   **USD Integration:** Provides utilities to compute camera rays and transforms directly from USD stage cameras.
*   **Deformable Visuals:** Renders deformable visual meshes, which are fixed visual geometry attached to simulation elements [newton/_src/geometry/deformable_visual.py:21-22]().

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126](), [newton/_src/sensors/sensor_camera.py:88-91](), [newton/_src/sensors/sensor_camera.py:95-96](), [changelog/4457.added.md:1](), [newton/_src/geometry/deformable_visual.py:21-22]()

---

## Physical Sensors

Newton provides several sensors to measure the physical state of the simulation, essential for robotics control loops and reinforcement learning.

### IMU, Contact, and Frame Transform Sensors
These sensors extract information from the `State` and `SolverObservables` objects produced by the physics solvers.

*   **SensorContact:** Measures total or per-counterpart contact forces. It aggregates spatial forces into a `force_matrix` for fine-grained interaction detection and can compute force-weighted contact positions. It relies on `SolverObservables` for contact force data.
*   **SensorIMU:** Simulates accelerometer and gyroscope data by accessing `State.body_qdd` for rigid-body accelerations at specific `Site` locations.
*   **SensorFrameTransform:** Computes relative transforms between shapes or sites with respect to reference frames.

For details, see [IMU, Contact, and Frame Transform Sensors](#6.2).

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126]()

---

## Data Flow Pipeline

Newton sensors follow a consistent initialization and update pattern to bridge simulation state with perception data.

```mermaid
sequenceDiagram
    participant Sim as Physics Solver
    participant State as State / SolverObservables
    participant Sensor as Sensor Object
    participant User as User Code

    Note over Sim, State: Physics Step
    Sim->>State: solver.step(state_0, state_1, ..., observables)
    
    Note over State, Sensor: Perception Update
    User->>Sensor: sensor.update(state, observables)
    
    alt Visual Sensor (SensorCamera)
        Sensor->>Sensor: sync_transforms(state)
        Sensor->>Sensor: launch render_megakernel
    else Physical Sensor (e.g., SensorContact)
        Sensor->>Sensor: accumulate_contact_forces_kernel(observables.contact_f, ...)
    end
    
    Sensor-->>User: wp.array (Images, Forces, IMU data)
```

**Sources:** [newton/_src/sensors/sensor_camera.py:70-126]()

---

## Child Pages

*   [Camera Sensors and Warp Raytracing](#6.1) — Document `SensorCamera` and the deprecated `SensorTiledCamera`, the Warp raytrace render contexts, output types (color, depth, normal, HDR), textures, and BVH acceleration
*   [IMU, Contact, and Frame Transform Sensors](#6.2) — Document `SensorIMU`, `SensorContact`, `SensorFrameTransform`, and `SensorRaycast` with configuration and usage patterns

---

# Page: Camera Sensors and Warp Raytracing

# Camera Sensors and Warp Raytracing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+body-shape-variants-5c1e8a37.added.md
- changelog/+camera-traversal-5f3c94a1.fixed.md
- changelog/+deformable-visual-cleanup-4f1c8e2b.skip
- changelog/3223.added.md
- changelog/4457.added.md
- docs/concepts/deformable_objects.rst
- docs/concepts/worlds.rst
- newton/_src/geometry/broad_phase_common.py
- newton/_src/geometry/bvh.py
- newton/_src/geometry/deformable_visual.py
- newton/_src/geometry/deformable_visual_binding.py
- newton/_src/geometry/raycast.py
- newton/_src/sensors/sensor_camera.py
- newton/_src/sensors/sensor_camera_render/raytrace.py
- newton/_src/sensors/sensor_camera_render/render_context.py
- newton/_src/sensors/sensor_tiled_camera.py
- newton/_src/sim/body_variants.py

</details>



This document describes Newton's GPU-accelerated raytracing sensor system for generating synthetic camera images. The system produces color, depth, normal, and semantic segmentation outputs suitable for machine learning training, particularly sim-to-real vision tasks. For interactive visualization of simulations, see [Viewer Architecture and Implementation](#5.3).

The raytracing system is implemented using NVIDIA Warp kernels and supports:
- Multiple primitive shapes (box, sphere, capsule, cylinder, cone, plane, mesh, ellipsoid, and Gaussian splats) [newton/_src/sensors/sensor_camera_render/raytrace.py:129-174](), [newton/_src/geometry/raycast.py:80-206]()
- BVH (Bounding Volume Hierarchy) acceleration for efficient ray queries across multiple worlds [newton/_src/sensors/sensor_camera_render/raytrace.py:103-117]()
- Shading with support for lighting and ambient calculations [newton/_src/sensors/sensor_camera.py:94-96](), [newton/_src/sensors/sensor_camera_render/render_context.py:145-155]()
- Texture mapping for realistic materials using hardware-accelerated texture sampling [newton/_src/sensors/sensor_camera.py:144-161](), [newton/_src/sensors/sensor_camera_render/render_context.py:103-106]()
- Batch rendering of multiple cameras across multiple worlds in a single pass [newton/_src/sensors/sensor_camera.py:70-85]()

## System Architecture

The raytracing sensor system is organized into distinct layers: a user-facing API (`SensorCamera`), scene management (`RenderContext`), and GPU-accelerated ray intersection and rendering kernels (`raytrace.py`).

### Logic to Code Entity Map

The following diagram maps high-level rendering concepts to the specific classes and modules in the `newton` codebase.

```mermaid
graph TB
    subgraph "User Interface Layer"
        SC["SensorCamera<br/>(sensor_camera.py)"]
        TC["SensorTiledCamera<br/>(sensor_tiled_camera.py)"]
    end
    
    subgraph "Scene Management"
        RC["RenderContext<br/>(render_context.py)"]
        Config["RenderConfig<br/>(types.py)"]
    end
    
    subgraph "Acceleration & Geometry"
        BVH["mark_inactive_bvh_shapes<br/>(geometry/bvh.py)"]
        RI["_ray_intersect_mesh_smooth<br/>(sensor_camera_render/raytrace.py)"]
    end
    
    subgraph "GPU Execution"
        Hit["closest_hit_shape<br/>(sensor_camera_render/raytrace.py)"]
    end
    
    SC --> RC
    TC --> RC
    RC --> Config
    RC --> BVH
    Hit --> RI
```
**Sources**: [newton/_src/sensors/sensor_camera.py:70-137](), [newton/_src/sensors/sensor_tiled_camera.py:50-93](), [newton/_src/sensors/sensor_camera_render/render_context.py:64-162](), [newton/_src/sensors/sensor_camera_render/raytrace.py:38-164]()

## SensorCamera API and Deprecated SensorTiledCamera

The `SensorCamera` class provides the primary interface for raytraced rendering. It manages the `RenderContext`, handles camera ray generation, and provides convenience methods for creating output buffers [newton/_src/sensors/sensor_camera.py:70-126](). 

The previously used `SensorTiledCamera` is deprecated as of Newton 1.7 and will be removed in a future release; users should use `SensorCamera` instead [newton/_src/sensors/sensor_tiled_camera.py:36-39](). `SensorTiledCamera` does not support body variants, whereas `SensorCamera` fully supports variant-based shape updates [newton/_src/sensors/sensor_tiled_camera.py:132-133]().

### Initialization and Parameters

`SensorCamera` is initialized with a simulation model and optional render configurations:

| Parameter | Type | Description |
|-----------|------|-------------|
| `model` | `Model` | Newton simulation model to render [newton/_src/sensors/sensor_camera.py:149-151]() |
| `default_clear_data` | `ClearData` | Clear values used when updating without explicit overrides [newton/_src/sensors/sensor_camera.py:152-153]() |
| `default_render_config` | `RenderConfig` | Raytrace rendering settings [newton/_src/sensors/sensor_camera.py:154-156]() |
| `load_textures` | `bool` | Whether to load shape and visual mesh textures [newton/_src/sensors/sensor_camera.py:157-161]() |
| `deformable_surface_mode` | `DeformableSurfaceMode` | Which deformable surfaces to upload and render [newton/_src/sensors/sensor_camera.py:162-166]() |

**Sources**: [newton/_src/sensors/sensor_camera.py:138-166]()

## RenderContext: Scene Management

The `RenderContext` class maintains all GPU resources required for rendering. It populates shape, triangle, and texture data from a `Model` instance [newton/_src/sensors/sensor_camera_render/render_context.py:64-106]().

### Scene Data Management
- **Shapes & Variants**: Tracks shape render types, mesh data IDs, and texture overrides via dedicated gather kernels like `_gather_variant_render_data` [newton/_src/sensors/sensor_camera_render/render_context.py:35-57](). Heightfields and convex hulls are remapped to triangle meshes to leverage optimized ray-mesh intersection paths [newton/_src/sensors/sensor_camera_render/render_context.py:58-62]().
- **BVH Acceleration**: Ray queries utilize BVH structures stored on `Model`, filtered via per-world group roots [newton/_src/sensors/sensor_camera_render/render_context.py:92-99]().
- **Lights and Ambient Lighting**: Manages active light buffers, types, cast shadow flags, positions, orientations, colors, and hemispheric ambient sky/ground colors [newton/_src/sensors/sensor_camera_render/render_context.py:145-155]().

**Sources**: [newton/_src/sensors/sensor_camera_render/render_context.py:34-162]()

## BVH Acceleration and Raytracing

Ray intersection queries rely heavily on Warp BVH queries and custom ray-primitive intersection routines implemented in `raytrace.py` and `raycast.py`.

```mermaid
graph TB
    subgraph "Ray Query Execution"
        Query["wp.bvh_query_ray<br/>(raytrace.py)"] --> Next["wp.bvh_query_next"]
        Next --> Check{"Shape Active?"}
        Check -- Inactive --> Next
        Check -- Active --> TypeCheck{"GeoType?"}
        TypeCheck -- MESH --> MeshIntersect["_ray_intersect_mesh_smooth"]
        TypeCheck -- GAUSSIAN --> Gauss["Gaussian Accumulation"]
        TypeCheck -- OTHER --> ShapeIntersect["ray_intersect_shape"]
    end
```

### Key Acceleration Functions
- **Dynamic World-Group Traversal**: Ray traversal loops over world groups dynamically (retaining performance across Warp versions by avoiding unrolling loops that inflate register pressure) [newton/_src/sensors/sensor_camera_render/raytrace.py:103-107]() [changelog/+camera-traversal-5f3c94a1.fixed.md:1]().
- **Smooth Mesh Intersections**: `_ray_intersect_mesh_smooth` wraps standard mesh raycasting and interpolates vertex normals using barycentric coordinates if vertex normals are provided [newton/_src/sensors/sensor_camera_render/raytrace.py:38-71]().
- **Inactive Shape Masking**: Kernels like `mark_inactive_bvh_shapes` update BVH leaf nodes when shapes become hidden or inactive, using `BVH_SHAPE_INACTIVE` sentinels to skip traversal efficiently [newton/_src/geometry/bvh.py:178-190]().

**Sources**: [newton/_src/sensors/sensor_camera_render/raytrace.py:38-164](), [newton/_src/geometry/bvh.py:178-190](), [changelog/+camera-traversal-5f3c94a1.fixed.md:1]()

## Output Types and Validation

`SensorCamera` validates ray outputs and image dimensions prior to dispatching render routines [newton/_src/sensors/sensor_camera.py:36-68](). Supported outputs include standard color images, linear HDR color, depth, forward depth, surface normals, unshaded albedo, and shape segmentation indices [newton/_src/sensors/sensor_tiled_camera.py:57-65]().

**Sources**: [newton/_src/sensors/sensor_camera.py:36-68](), [newton/_src/sensors/sensor_tiled_camera.py:57-65]()

---

# Page: IMU, Contact, and Frame Transform Sensors

# IMU, Contact, and Frame Transform Sensors

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deformable-visual-cleanup-4f1c8e2b.skip
- changelog/3223.added.md
- changelog/4457.added.md
- docs/concepts/deformable_objects.rst
- newton/_src/geometry/deformable_visual.py
- newton/_src/geometry/deformable_visual_binding.py
- newton/_src/sensors/sensor_camera.py

</details>



Sensors in Newton provide a mechanism to extract physical measurements and synthetic observations from simulation state and solver outputs [docs/concepts/sensors.rst:7-9](). They compute derived quantities such as linear accelerations, contact forces, and relative poses, which are critical for robotics control, reinforcement learning, and state estimation [docs/concepts/sensors.rst:7-9]().

Most sensors follow a standard lifecycle:
1. **Initialization**: Configure the sensor with the `Model` and specify target entities (bodies, shapes, or sites) [docs/concepts/sensors.rst:15-16]().
2. **Update**: Execute `sensor.update(state, ...)` within the simulation loop to compute measurements [docs/concepts/sensors.rst:16-17]().
3. **Access**: Retrieve results from the sensor's Warp array attributes [docs/concepts/sensors.rst:17-18]().

Sources: [docs/concepts/sensors.rst:7-18]()

---

## Sensor Architecture and Data Flow

Newton sensors are designed to execute computations in parallel via GPU-accelerated Warp kernels [docs/concepts/sensors.rst:20-22](). They frequently depend on **Solver Observables** (e.g., `BODY_QDD` for accelerations or `CONTACT_F` for contact forces) requested from the active solver backend [docs/concepts/sensors.rst:20-23]().

### Entity Selection via Label Matching
Sensors use a flexible selection system to identify target objects using indices or string patterns [docs/concepts/sensors.rst:76-83]():
* **Indices**: A list of integers (e.g., `[0, 3, 7]`).
* **Patterns**: Single strings or lists of strings supporting wildcards (e.g., `"foot_*"` or `["*Plate*", "*Flap*"]`) via `match_labels` [docs/concepts/sensors.rst:79-84](), [newton/_src/sensors/sensor_imu.py:149-153]().
* **Regex**: Compiled regular expressions for complex matching [docs/concepts/sensors.rst:83-85]().

### Data Flow Diagram
The following diagram maps natural language sensor concepts to their underlying code entities and data dependencies.

**Sensor Data Flow Architecture**
```mermaid
graph TD
    subgraph "Model Definition"
        ModelBuilder["ModelBuilder"]
        Model["Model"]
    end

    subgraph "Simulation Runtime"
        State["State (body_q, body_qd)"]
        Solver["SolverMuJoCo"]
        SolverObservables["SolverObservables (BODY_QDD, CONTACT_F)"]
        Contacts["Contacts (rigid_contact_shape0, rigid_contact_force)"]
    end

    subgraph "Sensors Code Space"
        SensorIMU["SensorIMU"]
        SensorContact["SensorContact"]
        SensorFrameTransform["SensorFrameTransform"]
    end

    ModelBuilder -->|"finalize()"| Model
    Model -->|"state()"| State
    Solver -->|"observables(flags)"| SolverObservables
    Solver -->|"step(state, ..., observables)"| SolverObservables
    Solver -->|"step(state, ..., contacts)"| Contacts

    SensorIMU -->|"update(state, observables)"| SolverObservables
    SensorContact -->|"update(state, contacts, observables)"| Contacts
    SensorContact -->|"update(state, contacts, observables)"| SolverObservables
    SensorFrameTransform -->|"update(state)"| State

    SensorIMU -->|"accelerometer, gyroscope"| IMUOutput["wp.array"]
    SensorContact -->|"total_force, force_matrix"| ContactOutput["wp.array"]
    SensorFrameTransform -->|"transforms"| FrameTransformOutput["wp.array"]
```
Sources: [docs/concepts/sensors.rst:10-28](), [newton/_src/sensors/sensor_imu.py:127-128](), [newton/_src/sensors/sensor_contact.py:202-207](), [newton/_src/sensors/sensor_frame_transform.py:81-82]()

---

## SensorIMU (Inertial Measurement Unit)

`SensorIMU` measures linear acceleration (specific force) and angular velocity at specified `Site` frames [newton/_src/sensors/sensor_imu.py:72-77]().

### Implementation Details
The sensor requires the `BODY_QDD` solver observable to compute rigid-body accelerations [newton/_src/sensors/sensor_imu.py:127-128](). The calculation accounts for gravity and the offset between the body center of mass (CoM) and the sensor site [newton/_src/sensors/sensor_imu.py:53-65]().

* **Linear Acceleration**: Computed as `wp.quat_rotate_inv(q, acc_lin)` where `acc_lin` includes the body acceleration, gravity compensation, and centripetal components [newton/_src/sensors/sensor_imu.py:60-68]().
* **Angular Velocity**: Computed by rotating the body angular velocity into the site's local frame [newton/_src/sensors/sensor_imu.py:69-69]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `accelerometer` | `wp.array(dtype=wp.vec3)` | Linear acceleration [m/s²] in sensor frame, shape `(n_sensors,)` [newton/_src/sensors/sensor_imu.py:121-122](). |
| `gyroscope` | `wp.array(dtype=wp.vec3)` | Angular velocity [rad/s] in sensor frame, shape `(n_sensors,)` [newton/_src/sensors/sensor_imu.py:124-125](). |
| `solver_observable_flags` | `frozenset` | Required solver observables: `SolverObservableFlags.BODY_QDD` [newton/_src/sensors/sensor_imu.py:127-128](). |

> [!NOTE]
> Setting `request_state_attributes=True` in older versions is deprecated. Pass `SolverObservables` explicitly to `update()` [newton/_src/sensors/sensor_imu.py:177-180]().

Sources: [newton/_src/sensors/sensor_imu.py:16-70](), [newton/_src/sensors/sensor_imu.py:121-128](), [newton/tests/test_sensor_imu.py:125-130]()

---

## SensorContact (Force Measurement)

`SensorContact` aggregates contact forces acting on a set of **sensing objects** (bodies or shapes) [newton/_src/sensors/sensor_contact.py:202-203](). It can report a simple total force or a detailed per-counterpart force breakdown [newton/_src/sensors/sensor_contact.py:205-207]().

### Logic and Kernels
The sensor processes the `Contacts` object populated by the solver. It uses `accumulate_contact_forces_kernel` to atomically sum forces based on shape indices [newton/_src/sensors/sensor_contact.py:67-90]().

* **Total Force**: Sum of all contact forces acting on the sensing object [newton/_src/sensors/sensor_contact.py:111-118]().
* **Force Matrix**: A 2D array of shape `(n_sensing, n_counterparts)` where entry `[i, j]` is the force on sensing object `i` from counterpart `j` [newton/_src/sensors/sensor_contact.py:121-132]().
* **Friction Decomposition**: Forces are decomposed into normal and tangential (friction) components [newton/_src/sensors/sensor_contact.py:100-105]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `total_force` | `wp.array(dtype=wp.vec3)` | Total contact force on each sensing object [newton/_src/sensors/sensor_contact.py:270-271](). |
| `total_force_friction` | `wp.array(dtype=wp.vec3)` | Total friction force on each sensing object [newton/_src/sensors/sensor_contact.py:273-274](). |
| `force_matrix` | `wp.array2d(dtype=wp.vec3)` | Per-counterpart contact forces [newton/_src/sensors/sensor_contact.py:276-277](). |
| `force_matrix_friction` | `wp.array2d(dtype=wp.vec3)` | Per-counterpart friction forces [newton/_src/sensors/sensor_contact.py:279-280](). |
| `position_matrix` | `wp.array2d(dtype=wp.vec3)` | Force-weighted average contact position for each sensing-counterpart pair [newton/_src/sensors/sensor_contact.py:282-283](). |
| `solver_observable_flags` | `frozenset` | Required solver observables: `SolverObservableFlags.CONTACT_F` [newton/_src/sensors/sensor_contact.py:285-286](). |

### Configuration Parameters
* `sensing_shapes`: Shapes to monitor for forces [newton/_src/sensors/sensor_contact.py:228-228]().
* `counterpart_shapes`: Shapes to use as columns in the force matrix [newton/_src/sensors/sensor_contact.py:231-231]().
* `measure_total`: Boolean to enable/disable `total_force` array allocation [newton/_src/sensors/sensor_contact.py:233-233]().

Sources: [newton/_src/sensors/sensor_contact.py:67-157](), [newton/examples/sensors/example_sensor_contact.py:49-61](), [newton/tests/test_sensor_contact.py:85-92]()

---

## SensorFrameTransform (Relative Pose)

`SensorFrameTransform` computes the relative transform between a set of target shapes and reference sites [newton/_src/sensors/sensor_frame_transform.py:81-82](). This is commonly used for end-effector tracking relative to a base or object-to-gripper pose estimation.

### Computation
The sensor computes the relative transform $X_{ro} = X_{wr}^{-1} \cdot X_{wo}$ via `compute_relative_transforms_kernel` [newton/_src/sensors/sensor_frame_transform.py:48-79](), where:
* $X_{wo}$: World transform of the target object [newton/_src/sensors/sensor_frame_transform.py:73-73]().
* $X_{wr}$: World transform of the reference site [newton/_src/sensors/sensor_frame_transform.py:74-74]().
* $X_{ro}$: Resulting transform of the object expressed in the reference frame [newton/_src/sensors/sensor_frame_transform.py:77-78]().

If multiple targets are specified but only one reference site is provided, the reference site is broadcast to all targets [newton/_src/sensors/sensor_frame_transform.py:183-184]().

| Attribute | Type | Description |
| :--- | :--- | :--- |
| `transforms` | `wp.array(dtype=wp.transform)` | Relative transforms [m, unitless quaternion], shape `(N,)` [newton/_src/sensors/sensor_frame_transform.py:95-96](). |

Sources: [newton/_src/sensors/sensor_frame_transform.py:48-79](), [newton/_src/sensors/sensor_frame_transform.py:81-98]()

---

## Sites and Abstract Markers

**Sites** are abstract reference points that do not participate in physics simulation or collision detection [docs/concepts/sites.rst:7-9](). They are primarily used as sensor attachment points (IMU, camera) or frames of reference for measurements [docs/concepts/sites.rst:9-12]().

### MJCF and USD Integration
* **MJCF**: MuJoCo sites are mapped directly to Newton sites [docs/concepts/sites.rst:113-114]().
* **USD**: Sites are identified by `NewtonSiteAPI` or `MjcSiteAPI` schemas applied to geometric primitives [docs/concepts/sites.rst:143-146]().
* **SolverMuJoCo**: Newton sites are automatically exported to MuJoCo's native site representation for interoperability [docs/concepts/sites.rst:186-187]().

**Site and Sensor Entity Association**
```mermaid
graph LR
    subgraph "ModelBuilder API"
        AddSite["ModelBuilder.add_site()"]
        AddShape["ModelBuilder.add_shape_*()"]
    end

    subgraph "Model Representation"
        Body["Model.body_*"]
        Site["Model Shape (ShapeFlags.SITE)"]
    end

    subgraph "Sensor Instances"
        IMU["SensorIMU"]
        FT["SensorFrameTransform"]
    end

    AddSite --> Site
    AddShape --> Site
    Body -->|"parent body"| Site
    Site -->|"reference frame"| IMU
    Site -->|"reference frame"| FT
```
Sources: [docs/concepts/sites.rst:28-54](), [docs/concepts/sites.rst:72-85](), [newton/_src/sensors/sensor_imu.py:171-178](), [newton/_src/sensors/sensor_frame_transform.py:171-175]()

---

## Summary of Sensor Requirements

| Sensor | Solver Observables Required |
| :--- | :--- |
| `SensorIMU` | `SolverObservableFlags.BODY_QDD` [newton/_src/sensors/sensor_imu.py:127-128]() |
| `SensorContact` | `SolverObservableFlags.CONTACT_F` [newton/_src/sensors/sensor_contact.py:285-286]() |
| `SensorFrameTransform` | None (uses `State.body_q`) [newton/_src/sensors/sensor_frame_transform.py:21-21]() |

> [!IMPORTANT]
> Solver-dependent sensors expose `solver_observable_flags`. These flags should be combined and passed to the solver's `observables()` method to allocate the necessary data structures before executing `sensor.update()` [docs/concepts/sensors.rst:20-23]().

Sources: [docs/concepts/sensors.rst:20-23](), [newton/_src/sensors/sensor_imu.py:127-128](), [newton/_src/sensors/sensor_contact.py:285-286](), [newton/_src/sensors/sensor_frame_transform.py:21-21]()

---

# Page: Actuators and Controllers

# Actuators and Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- changelog/+remove-actuator-controller-7c3e9a1f.removed.md
- docs/api/newton_actuators.rst
- docs/concepts/actuators.rst
- docs/guide/installation.rst
- newton/_src/actuators/actuator.py
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/utils/import_usd.py
- newton/actuators.py
- newton/tests/test_actuator_drive_api.py
- newton/tests/test_actuators.py

</details>



The Actuator and Controller subsystems provide a composable, GPU-accelerated framework for computing joint effort from simulation state and control targets [docs/concepts/actuators.rst:6-19](). These systems are designed to be modular, allowing users to chain together delay models, control laws, physical clamping constraints, and higher-level controllers or tendon networks for complex robotics tasks.

Each `Actuator` and controller instance is **vectorized**, meaning a single object can process a batch of Degrees of Freedom (DOF) indices across multiple parallel environments [docs/concepts/actuators.rst:21-23](). This architecture is highly efficient for Reinforcement Learning (RL) workflows and large-scale robotics simulations.

## System Architecture

The actuator pipeline follows a fixed execution order: **Delay → Drive → Clamping → Scatter-Add** [docs/concepts/actuators.rst:30-44](). This pipeline is typically registered during model construction using `ModelBuilder.add_actuator()` [docs/concepts/actuators.rst:85-88]().

### Pipeline Components
*   **Delay**: Optionally delays command inputs (control targets and feedforward terms) by *N* actuator timesteps before they reach the drive, modeling communication or processing latency [docs/concepts/actuators.rst:45-51]().
*   **Drive**: Computes raw actuator effort [N or N·m] from the current simulator state and control targets via concrete control laws like PD, PID, or neural network policies [docs/concepts/actuators.rst:53-57]().
*   **Clamping**: Clamps raw effort based on motor-limit modeling, applying post-drive output limits such as symmetric maximum effort bounds, velocity-dependent saturation, or position-dependent lookup tables [docs/concepts/actuators.rst:59-64]().
*   **Scatter-Add**: The final computed effort is accumulated into the global simulation control arrays [newton/_src/actuators/actuator.py:33-53]().

### Actuator Pipeline and Code Entities
The following diagram maps the logical pipeline to the primary code entities involved in the process.

```mermaid
graph LR
    subgraph "InputSpace"
        State["newton.State"]
        Control["newton.Control"]
    end

    subgraph "ActuatorPipeline"
        D["newton.actuators.Delay"] --> DR["newton.actuators.DriveBase"]
        DR --> CL["newton.actuators.ClampingBase[]"]
    end

    subgraph "EffortAccumulation"
        SA["_scatter_add_kernel"]
    end

    State -- "joint_q, joint_qd" --> DR
    Control -- "target_pos, target_vel" --> D
    CL -- "clamped_f" --> SA
    SA -- "accumulate" --> Control
```
Sources: [docs/concepts/actuators.rst:30-70](), [newton/_src/actuators/actuator.py:33-53]()

## Subsystems Overview

### Actuator Architecture and Drives
The core actuator subsystem centers on the modular `Actuator` class composition, incorporating delay buffers, pluggable drive implementations (such as `DrivePD` and `DrivePID`), and clamping stages (`ClampingMaxEffort`, `ClampingDCMotor`, `ClampingPositionBased`). It handles vectorized batch operations over DOF indices and supports USD actuator parsing [docs/concepts/actuators.rst:134-142](), [newton/_src/actuators/actuator.py:166-183](), [newton/_src/actuators/usd_parser.py:31-53]().

For details, see [Actuator Architecture and Drives](#7.1).

### Neural Network Drives and ONNX Runtime
Newton provides graph-capturable neural network drives (`DriveNeuralMLP`, `DriveNeuralLSTM`, and `DriveNeuralGRU`) for policy inference. Powered by Newton's Warp-backed ONNX runtime, these drives execute pre-trained policies directly on the GPU without dependency on heavy frameworks like PyTorch during simulation loops [newton/_src/actuators/drives/drive_neural_mlp.py:177-199](), [newton/_src/actuators/drives/drive_neural_lstm.py:111-135]().

For details, see [Neural Network Drives and ONNX Runtime](#7.2).

### Joint Impedance Controllers
The `newton.controllers` module offers advanced model-based and model-free joint impedance controllers via the `ControllerBase` interface. These controllers support joint selection, gravity and Coriolis compensation, and full CUDA graph compatibility for high-performance control pipelines.

For details, see [Joint Impedance Controllers](#7.3).

### Operational Space and Differential IK Controllers
This subsystem handles operational-space control and differential inverse kinematics. It covers motion projection techniques, task-space impedance laws, one-sided Jacobi SVD solvers, and the internal mechanics of differential IK controllers.

For details, see [Operational Space and Differential IK Controllers](#7.4).

### Tendons
The tendon subsystem provides builder APIs, rolling routing frames, tendon states, and dedicated simulation kernels. It integrates tightly with MuJoCo and VBD solvers to model cable-driven mechanisms, transmissions, and complex wrapping constraints.

For details, see [Tendons](#7.5).

Sources: [docs/concepts/actuators.rst:6-23](), [newton/_src/actuators/usd_parser.py:31-53]()

## Integration with USD
Actuators and their associated components can be defined directly in USD files using specialized API schemas. The USD parser (`newton/_src/actuators/usd_parser.py`) translates these schemas into concrete runtime objects [newton/_src/actuators/usd_parser.py:21-40]().

*   **Drives**: `NewtonPDControlAPI`, `NewtonPIDControlAPI`, `NewtonNeuralControlAPI` [newton/_src/actuators/usd_parser.py:157-160]()
*   **Clamping**: `NewtonMaxEffortClampingAPI`, `NewtonDCMotorClampingAPI`, `NewtonPositionBasedClampingAPI` [newton/_src/actuators/usd_parser.py:161-164]()
*   **Delay**: `NewtonActuatorDelayAPI` [newton/_src/actuators/usd_parser.py:165-166]()

Sources: [newton/_src/actuators/usd_parser.py:21-40](), [newton/_src/actuators/usd_parser.py:157-166]()

---

# Page: Actuator Architecture and Drives

# Actuator Architecture and Drives

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- changelog/+remove-actuator-controller-7c3e9a1f.removed.md
- docs/api/newton_actuators.rst
- docs/concepts/actuators.rst
- docs/guide/installation.rst
- newton/_src/actuators/actuator.py
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/utils/import_usd.py
- newton/actuators.py
- newton/tests/test_actuator_drive_api.py
- newton/tests/test_actuators.py

</details>



The Newton actuator subsystem provides a modular and GPU-accelerated framework for computing joint efforts from simulation state and control targets [docs/concepts/actuators.rst:8-13](). Actuators are designed to be composable, differentiable, and vectorized to support high-throughput reinforcement learning (RL) workflows [docs/concepts/actuators.rst:21-28]().

## Actuator Composition and Pipeline

An `Actuator` is a composed object consisting of an optional **Delay**, a **Drive**, and a list of **Clamping** stages [newton/_src/actuators/actuator.py:35-40](). This pipeline transforms high-level control targets into physical joint efforts applied to the simulation.

### Data Flow Architecture

The actuator execution follows a strict sequence to model latency, control laws, and physical motor constraints.

| Stage | Code Entity | Responsibility |
| :--- | :--- | :--- |
| **Delay Read** | `Delay` | Retrieves delayed command inputs (targets/feedforward) from a circular buffer [newton/_src/actuators/delay.py:116-123](). |
| **Drive** | `DriveBase` | Computes raw effort [N or Nm] based on the control law (e.g., PD, PID, Neural) [newton/_src/actuators/drives/base.py:20-26](). |
| **Clamping** | `ClampingBase` | Applies effort limits or motor saturation models (e.g., DC motor back-EMF) [newton/_src/actuators/clamping/base.py:9-12](). |
| **Scatter-Add** | `_scatter_add_kernel` | Accumulates computed efforts into the global `joint_f` array [newton/_src/actuators/actuator.py:34-46](). |
| **State Update** | `Actuator.step` | Writes new targets to the delay buffer and updates drive state (e.g., LSTM hidden state) [newton/_src/actuators/actuator.py:228-232](). |

### Actuator Component Mapping

The following diagram bridges the conceptual actuator components to their implementation classes.

Diagram: Actuator Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Concepts"
        A["Actuator Model"]
        B["Input Latency"]
        C["Control Law"]
        D["Motor Limits"]
    end

    subgraph "Code Entities (newton.actuators)"
        A1["Actuator"]
        B1["Delay"]
        C1["DrivePD"]
        C2["DrivePID"]
        C3["DriveNeuralMLP"]
        C4["DriveNeuralLSTM"]
        C5["DriveNeuralGRU"]
        D1["ClampingMaxEffort"]
        D2["ClampingDCMotor"]
        D3["ClampingPositionBased"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- C2
    C --- C3
    C --- C4
    C --- C5
    D --- D1
    D --- D2
    D --- D3
```
Sources: [newton/_src/actuators/actuator.py:35-40](), [newton/actuators.py:22-36](), [docs/concepts/actuators.rst:32-44]()

## Drives

Drives define the control law used to compute raw effort. Newton provides both classical and neural-network-based drives. The `Controller*` class names are deprecated aliases for `Drive*` classes [docs/concepts/actuators.rst:75-81]().

### DrivePD and DrivePID
The `DrivePD` computes effort using the equation:
`f = const_effort + feedforward + kp * (target_pos - q) + kd * (target_vel - qd)` [newton/_src/actuators/drives/drive_pd.py:25-25]().

`DrivePID` adds an integral term `ki * integral_error` with built-in anti-windup clamping [newton/_src/actuators/drives/drive_pid.py:110-117](). It is stateful and requires a `DrivePID.State` object to store the accumulated error [newton/_src/actuators/drives/drive_pid.py:124-129]().

### Neural Drives
Neural drives use `warp_nn` to execute inference directly on the GPU, avoiding host-device round trips [newton/_src/actuators/utils.py:86-92](). Note that Torch-based checkpoints are deprecated in favor of ONNX (`.onnx`) exports [newton/_src/actuators/drives/drive_neural_mlp.py:187-192](), [newton/_src/actuators/drives/drive_neural_lstm.py:188-190]().
*   **DriveNeuralMLP**: Gathers position and velocity error history into a feature vector for a Multi-Layer Perceptron [newton/_src/actuators/drives/drive_neural_mlp.py:170-192]().
*   **DriveNeuralLSTM**: Maintains hidden and cell states across timesteps to capture temporal dependencies [newton/_src/actuators/drives/drive_neural_lstm.py:111-134]().
*   **DriveNeuralGRU**: Similar to LSTM, maintains hidden state across timesteps [newton/_src/actuators/drives/drive_neural_gru.py:109-135]().

Neural drives support metadata-driven scaling for inputs (position/velocity) and outputs (effort) [newton/_src/actuators/utils.py:114-140]().

Sources: [newton/_src/actuators/drives/drive_neural_mlp.py:170-192](), [newton/_src/actuators/drives/drive_neural_lstm.py:111-134](), [newton/_src/actuators/drives/drive_neural_gru.py:109-135](), [newton/_src/actuators/utils.py:114-140](), [newton/_src/actuators/drives/drive_pd.py:25-25](), [newton/_src/actuators/drives/drive_pid.py:110-117](), [newton/_src/actuators/drives/drive_pid.py:124-129](), [docs/concepts/actuators.rst:75-81]()

## Vectorized Batch Operation

Actuators are designed for RL workflows where thousands of environments are simulated in parallel. Instead of one object per joint, a single `Actuator` instance operates on a batch of Degrees of Freedom (DOF) using index arrays [docs/concepts/actuators.rst:21-24]().

### DOF Indexing and Scatter-Add
The `Actuator` class uses several index arrays to map its internal vectorized operations to the global simulation state:
*   `indices`: Global DOF indices for velocity-shaped arrays (`joint_qd`, `joint_f`) [newton/_src/actuators/actuator.py:179-179]().
*   `pos_indices`: Indices for coordinate-shaped arrays (`joint_q`) [newton/_src/actuators/actuator.py:180-180]().
*   `target_pos_indices`: Indices for control targets in the `Control` object [newton/_src/actuators/actuator.py:182-186]().
*   `effort_indices`: Indices for effort output, allowing for coupled transmissions [newton/_src/actuators/actuator.py:187-187]().

Because multiple actuators might contribute to the same joint force, Newton uses a **scatter-add** model. The `_scatter_add_kernel` ensures that efforts are accumulated into the `joint_f` output array rather than overwriting it [newton/_src/actuators/actuator.py:34-46]().

Diagram: Vectorized Data Flow
```mermaid
graph LR
    subgraph "Global Simulation State (Warp Arrays)"
        Q["state.joint_q"]
        QD["state.joint_qd"]
        T["control.joint_target_q"]
    end

    subgraph "Actuator Vectorized Step"
        direction TB
        Read["Delay.read()"]
        Drive["DriveBase.compute()"]
        Clamp["ClampingBase.apply()"]
    end

    subgraph "Effort Accumulation"
        SA["_scatter_add_kernel"]
        F["control.joint_f"]
    end

    Q -- "pos_indices" --> Read
    QD -- "indices" --> Read
    T -- "target_pos_indices" --> Read
    Read --> Drive --> Clamp --> SA
    SA -- "effort_indices" --> F
```
Sources: [newton/_src/actuators/actuator.py:179-187](), [newton/_src/actuators/actuator.py:34-46](), [docs/concepts/actuators.rst:66-70]()

## Delay and Stateful Actuators

The `Delay` component implements a circular buffer of depth `max_delay` [newton/_src/actuators/delay.py:116-129](). It allows per-DOF lag values, enabling a single actuator group to simulate heterogeneous communication latencies.

### Stateful Stepping
Actuators that use `Delay`, `DrivePID`, or neural drives (`DriveNeuralLSTM`, `DriveNeuralGRU`) are **stateful**. To support differentiable simulation and clean state transitions, Newton uses a double-buffering pattern for actuator state [newton/_src/actuators/actuator.py:61-84]().

```python
# Simulation loop example
state_0 = model.actuators[0].state()
state_1 = model.actuators[0].state()

for i in range(steps):
    # Zero effort before accumulation
    sim_control.joint_f.zero_()
    
    # Step actuator (reads from state_0, writes to state_1)
    model.actuators[0].step(sim_state, sim_control, state_0, state_1, dt=0.01)
    
    # Swap buffers
    state_0, state_1 = state_1, state_0
```
Sources: [newton/_src/actuators/delay.py:132-169](), [newton/_src/actuators/actuator.py:61-84](), [docs/concepts/actuators.rst:173-186]()

## USD Integration

Actuators can be defined directly in USD stages using Applied API Schemas. The `ActuatorParsed` class stores the results of the `parse_actuator_prim` function, which maps USD attributes to Newton drive and clamping arguments [newton/_src/actuators/usd_parser.py:32-43]().

Supported schemas include:
*   `NewtonPDControlAPI` -> `DrivePD` [newton/_src/actuators/usd_parser.py:157-169]()
*   `NewtonPIDControlAPI` -> `DrivePID` [newton/_src/actuators/usd_parser.py:158-170]()
*   `NewtonNeuralControlAPI` -> `_resolve_neural_drive` (picks MLP, LSTM, or GRU) [newton/_src/actuators/usd_parser.py:112-142]()
*   `NewtonMaxEffortClampingAPI` -> `ClampingMaxEffort` [newton/_src/actuators/usd_parser.py:161-172]()
*   `NewtonDCMotorClampingAPI` -> `ClampingDCMotor` [newton/_src/actuators/usd_parser.py:162-173]()
*   `NewtonPositionBasedClampingAPI` -> `ClampingPositionBased` [newton/_src/actuators/usd_parser.py:163-174]()
*   `NewtonActuatorDelayAPI` -> `Delay` [newton/_src/actuators/usd_parser.py:165-175]()

The `parse_actuator_prim` function uses `Usd.SchemaRegistry` to identify authored `newton:` attributes and convert them to snake_case arguments for the runtime classes [newton/_src/actuators/usd_parser.py:62-90]().

Sources: [newton/_src/actuators/usd_parser.py:32-43](), [newton/_src/actuators/usd_parser.py:62-90](), [newton/_src/actuators/usd_parser.py:112-142](), [newton/_src/actuators/usd_parser.py:157-175]()

---

# Page: Neural Network Drives and ONNX Runtime

# Neural Network Drives and ONNX Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- docs/concepts/actuators.rst
- docs/guide/installation.rst
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/utils/import_usd.py
- newton/tests/test_actuators.py

</details>



This page documents Newton's neural network drives, specifically `DriveNeuralMLP`, `DriveNeuralLSTM`, and `DriveNeuralGRU` [newton/_src/actuators/usd_parser.py:19](), which are used for policy inference. It covers their implementation using Newton's Warp-backed ONNX Runtime, the process of ONNX export, and how graph-capturable inference is achieved. These drives enable the deployment of policies trained in frameworks like PyTorch directly on the GPU within Newton's simulation loop.

The system is built around two primary components:
1.  **`OnnxRuntime`**: A lightweight inference engine that executes ONNX graphs using custom Warp kernels (`newton/_src/utils/onnx.py`) [newton/_src/actuators/utils.py:14]().
2.  **Neural Drives**: High-level actuator components (`DriveNeuralMLP`, `DriveNeuralLSTM`, `DriveNeuralGRU`) that manage observation history, state tracking, and scaling [newton/_src/actuators/usd_parser.py:19]().

### System Architecture

The following diagram illustrates the data flow from a USD-defined actuator through the neural drive and into the inference runtime, mapping natural language concepts to code entities.

Title: "Neural Control Data Flow"
```mermaid
graph TD
    subgraph "USDAssetSpace"
        USD["NewtonNeuralControlAPI"]
        META["MetadataJSON"]
        ONNX_FILE["policy.onnx"]
    end

    subgraph "CodeEntitySpace"
        PARSER["parse_actuator_prim"]
        MLP_DRIVE["DriveNeuralMLP"]
        LSTM_DRIVE["DriveNeuralLSTM"]
        GRU_DRIVE["DriveNeuralGRU"]
        STATE["DriveBaseState"]
    end

    subgraph "InferenceEngine"
        L_CHKP["load_checkpoint"]
        WNN["OnnxRuntime"]
    end

    USD -->|"defines"| PARSER
    META -->|"configures"| PARSER
    PARSER -->|"instantiates"| MLP_DRIVE
    PARSER -->|"instantiates"| LSTM_DRIVE
    PARSER -->|"instantiates"| GRU_DRIVE
    ONNX_FILE -->|"loaded by"| L_CHKP
    
    MLP_DRIVE -->|"calls"| WNN
    LSTM_DRIVE -->|"calls"| WNN
    GRU_DRIVE -->|"calls"| WNN
    L_CHKP -->|"returns"| WNN
    STATE -->|"provides input"| MLP_DRIVE
    STATE -->|"provides input"| LSTM_DRIVE
    STATE -->|"provides input"| GRU_DRIVE
```
Sources: `[docs/concepts/actuators.rst:30-44](), [newton/_src/actuators/drives/drive_neural_mlp.py:177-200](), [newton/_src/actuators/utils.py:52-90]()`

---

## Inference Backends

Newton's neural drives support two primary execution backends depending on the file format of the checkpoint.

### Warp-NN (ONNX)
For `.onnx` files, Newton uses the `warp_nn` runtime [newton/_src/actuators/utils.py:83-88](). This is the preferred path for high-performance deployment as it is fully graph-capturable and runs entirely within Warp's kernel ecosystem, eliminating host-side dispatch overhead.
Sources: `[newton/_src/actuators/utils.py:78-90]()`, `[docs/guide/installation.rst:172-175]()`

### PyTorch (PT2)
Newton supports loading PyTorch checkpoints (`.pt`, `.pth`, `.pt2`) directly [newton/_src/actuators/utils.py:45-80]().
*   **PT2**: Saved via `torch.export.save()`, this is the modern preferred Torch format [newton/_src/actuators/utils.py:182-185]().
*   **TorchScript**: Legacy `.pt` files saved via `torch.jit.save()` are deprecated in Newton 1.8 and no longer supported; models must be re-exported with `torch.export.save()` [newton/_src/actuators/utils.py:182-185]().

When a Torch checkpoint is used, the drive maintains tensors as `torch.Tensor` objects and performs inference using the Torch backend [newton/_src/actuators/drives/drive_neural_lstm.py:142-160]() (deprecated in Newton 1.8 per changelog `[changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md:1]()`).
Sources: `[newton/_src/actuators/utils.py:78-90](), [newton/_src/actuators/drives/drive_neural_mlp.py:177-192](), [changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md:1]()`

---

## Neural Drives

Neural drives act as the bridge between physics state (positions, velocities) and the inference runtime.

### DriveNeuralMLP
`DriveNeuralMLP` implements a standard Multi-Layer Perceptron policy with support for observation history (frame stacking).

*   **State Management**: Maintains `pos_error_history` and `vel_history` buffers of shape `[history_length, actuator_count]` [newton/_src/actuators/drives/drive_neural_mlp.py:204-210]().
*   **Input Assembly**: `_assemble_net_input_kernel` gathers errors from specified historical timesteps (`input_idx`) and scales them [newton/_src/actuators/drives/drive_neural_mlp.py:54-88]().
*   **History Rolling**: `_roll_history_kernel` shifts the history buffer each step [newton/_src/actuators/drives/drive_neural_mlp.py:91-107]().
*   **Implicit Mode**: ONNX-based MLP drives support per-step network linearization to participate in the simulator's implicit solve (`prepare_implicit`) [newton/_src/actuators/drives/drive_neural_mlp.py:177-199]().
Sources: `[newton/_src/actuators/drives/drive_neural_mlp.py:34-217]()`

### DriveNeuralLSTM
`DriveNeuralLSTM` provides recurrent policy execution where temporal state is maintained across steps.

*   **Recurrent State**: Stores `hidden` and `cell` states in `DriveNeuralLSTM.State` [newton/_src/actuators/drives/drive_neural_lstm.py:138-146]().
*   **Inference**: Feeds current error, previous hidden state, and previous cell state into the runtime, updating internal state with new outputs [newton/_src/actuators/drives/drive_neural_lstm.py:111-134]().
*   **Reset**: Recurrent states support batched resets using a boolean mask [newton/_src/actuators/drives/drive_neural_lstm.py:147-174]().
Sources: `[newton/_src/actuators/drives/drive_neural_lstm.py:32-174]()`

### DriveNeuralGRU
`DriveNeuralGRU` implements Gated Recurrent Unit policies supporting multi-feature input specifications, normalization via metadata means/stds, and gate reordering between ONNX and Warp-NN layouts [newton/_src/actuators/utils.py:114-140]().
Sources: `[newton/_src/actuators/utils.py:114-140]()`

---

## ONNX Export and Metadata

To use a model with Newton, it must be exported with metadata specifying input/output scaling and architecture parameters.

### Metadata Specification
Newton reads JSON metadata from the ONNX model's `metadata_props` field under the key `"metadata"` [newton/_src/actuators/utils.py:92-104]().

| Key | Type | Description |
| :--- | :--- | :--- |
| `model_type` | `str` | `"mlp"`, `"lstm"`, or `"gru"`. Used by `_resolve_neural_drive` to select the class [newton/_src/actuators/usd_parser.py:112-141](). |
| `pos_scale` | `float` | Multiplier for position error inputs [newton/_src/actuators/utils.py:114-140](). |
| `vel_scale` | `float` | Multiplier for velocity inputs [newton/_src/actuators/utils.py:114-140](). |
| `effort_scale` | `float` | Multiplier to convert network output to physical effort units [newton/_src/actuators/utils.py:114-140](). |
| `input_idx` | `list[int]` | (MLP only) Historical timestep indices [newton/_src/actuators/drives/drive_neural_mlp.py:54-88](). |
| `num_layers` | `int` | (LSTM/GRU only) Number of recurrent layers [newton/_src/actuators/drives/drive_neural_lstm.py:124](). |
| `hidden_size` | `int` | (LSTM/GRU only) Hidden state dimension [newton/_src/actuators/drives/drive_neural_lstm.py:124](). |

### Export and Parsing
The USD parser inspects checkpoints via `_resolve_neural_drive` and `load_metadata`, mapping USD API schemas to runtime drive classes [newton/_src/actuators/usd_parser.py:62-142]().

Title: "Code Entity Relationship: Parsing to Runtime"
```mermaid
graph LR
    subgraph "newton._src.actuators.usd_parser"
        direction LR
        PARSE["_resolve_neural_drive"]
    end

    subgraph "newton._src.actuators.utils"
        LOAD_META["load_metadata"]
        LOAD_CHKP["load_checkpoint"]
    end

    subgraph "warp_nn.runtime"
        RT_CLASS["OnnxRuntime"]
    end

    PARSE -->|"calls"| LOAD_META
    LOAD_CHKP -->|"returns"| RT_CLASS
    LOAD_META -.->|"JSON metadata"| PARSE
```
Sources: `[newton/_src/actuators/usd_parser.py:112-142](), [newton/_src/actuators/utils.py:52-90]()`

---

## Implementation Details

### Data Scaling
Neural networks operate on normalized data. Newton applies scaling on-device within input/output kernels:
*   **Input Scaling**: `(target_pos[tpi] - positions[pi]) * pos_scale` [newton/_src/actuators/drives/drive_neural_lstm.py:48]().
*   **Output Scaling**: `src[row, col] * scale` [newton/_src/actuators/drives/drive_neural_lstm.py:53-63]().

### Memory and Stateful Drives
Stateful drives require double-buffered state management for temporal consistency across simulation steps. `DriveBase.State` subclasses maintain history and hidden state tensors/Warp arrays, implementing `reset()` methods with optional environment masks [newton/_src/actuators/drives/drive_neural_mlp.py:203-217](), [newton/_src/actuators/drives/drive_neural_lstm.py:138-174]().
Sources: `[newton/_src/actuators/drives/drive_neural_mlp.py:203-217](), [newton/_src/actuators/drives/drive_neural_lstm.py:138-174]()`

### Graph-Capturable Inference
The Warp-NN backend for ONNX models is fully CUDA graph-compatible. Input assembly, network execution, and output scaling execute within Warp kernels, allowing entire inference passes to be captured into CUDA graphs to minimize host dispatch latency.
Sources: `[docs/concepts/actuators.rst:186-187]()`

---

# Page: Joint Impedance Controllers

# Joint Impedance Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+remove-actuator-controller-7c3e9a1f.removed.md
- docs/api/newton_actuators.rst
- newton/_src/actuators/actuator.py
- newton/actuators.py
- newton/tests/test_actuator_drive_api.py

</details>



The `newton.controllers` module provides high-level, GPU-accelerated control laws for robot articulations. The primary focus is on **Joint Impedance Control**, which allows robots to interact compliantly with their environment by modulating the relationship between joint positions and efforts. This module is currently experimental [docs/api/newton_controllers.rst:13](), [newton/controllers.py:10]().

Newton provides two primary implementations:
1.  **`ControllerJointImpedance`**: A model-based controller that internally computes mass matrices and gravity/Coriolis compensation using Newton's dynamics engine [newton/_src/controllers/impl/joint_impedance/model_based.py:4-13]().
2.  **`ControllerJointImpedanceModelFree`**: A pure control law that expects dynamics terms to be provided as inputs, suitable for cases where dynamics are computed by external models or specialized solvers [newton/_src/controllers/impl/joint_impedance/model_free.py:4-14]().

Sources: [docs/api/newton_controllers.rst:13](), [newton/controllers.py:10](), [newton/_src/controllers/impl/joint_impedance/model_based.py:4-13](), [newton/_src/controllers/impl/joint_impedance/model_free.py:4-14]()

---

## Controller Interface

All controllers implement the `ControllerBase` abstract interface [newton/_src/controllers/__init__.py:4](). This interface enforces a consistent pattern for data flow and CUDA graph compatibility.

| Method | Description |
| :--- | :--- |
| `input()` | Allocates a fresh typed input struct for the controller. |
| `output()` | Allocates a fresh typed output struct. |
| `step(...)` | Executes the control law, reading from `inputs` and writing to `outputs`. |
| `is_graphable()` | Returns whether the controller's `step` can be captured in a CUDA graph. |

### Data Flow and Ports
Controllers use **compact ports**. While a simulation might have hundreds of degrees of freedom (DOFs), a controller often only acts on a subset.
*   **Compact Layout**: Buffers are sized to the number of controlled DOFs (`total_controlled_dofs`). Robot 0's DOFs appear first, followed by Robot 1's, etc [newton/_src/controllers/impl/joint_impedance/model_free.py:70-71]().
*   **Indexed Views**: To bridge the gap between simulation-sized arrays and compact controller ports, Newton uses `wp.indexedarray`. Users bind views like `control.joint_f[controller.qd_start]` to controller outputs [newton/_src/controllers/impl/joint_impedance/model_based.py:61-63]() for scatter operations, or `state.joint_q[ctrl.q_start]` for gather operations [newton/_src/controllers/impl/joint_impedance/model_free.py:63-64](). These views are live and graph-capturable [newton/_src/controllers/impl/joint_impedance/model_free.py:65-66]().

### System Architecture Diagram
This diagram shows how the `ControllerBase` interface connects to specific implementations and the underlying Warp kernels.

**Controller Implementation Hierarchy**
```mermaid
graph TD
    subgraph "Interface Space"
        CB["ControllerBase"]
    end

    subgraph "Entity Space (newton.controllers)"
        CJI["ControllerJointImpedance"]
        CJIMF["ControllerJointImpedanceModelFree"]
    end

    subgraph "Kernel Space (_common.py)"
        PD["_pd_term_kernel"]
        BMM["_block_matrix_vector_multiply_kernel"]
        ADD["_add_term_kernel"]
        PS["_port_source"]
        PDES["_port_destination"]
        WP["_write_port"]
    end

    CB --> CJI
    CB --> CJIMF
    CJI -- "delegates to" --> CJIMF
    CJIMF -- "launches" --> PD
    CJIMF -- "launches" --> BMM
    CJIMF -- "launches" --> ADD
    CJIMF -- "uses" --> PS
    CJIMF -- "uses" --> PDES
    CJIMF -- "uses" --> WP
```
Sources: [newton/_src/controllers/__init__.py:4](), [newton/_src/controllers/impl/joint_impedance/model_based.py:33](), [newton/_src/controllers/impl/joint_impedance/model_free.py:46](), [newton/_src/controllers/impl/joint_impedance/model_free.py:37-42]()

---

## Model-Based Impedance Control

`ControllerJointImpedance` is the standard choice for most robotics applications within Newton. It leverages the `Model` object to compute physics terms automatically [newton/_src/controllers/impl/joint_impedance/model_based.py:35-42]().

### The Control Law
The controller implements the following impedance law [newton/_src/controllers/impl/joint_impedance/model_based.py:85-90]():

$$\tau = [M(q) \text{ if use_inertia_decoupling else } I] \cdot (\ddot{q}_{des} + K_p(q_{des} - q) + K_d(\dot{q}_{des} - \dot{q})) + [C(q, \dot{q})\dot{q} \text{ if use_coriolis_compensation else } 0] + [g(q) \text{ if use_gravity_compensation else } 0]$$

### Key Features
*   **Joint Selection**: Supports label-matching patterns (globs or regex) to select which joints to control [newton/_src/controllers/impl/joint_impedance/model_based.py:45-54](). The `resolve_joint_selection` utility is used for this [newton/_src/controllers/impl/joint_impedance/model_based.py:27]().
*   **Heterogeneous Fleets**: Can control multiple robots with different DOF counts in a single batch [newton/_src/controllers/impl/joint_impedance/model_based.py:74-79]().
*   **Automatic Filtering**: By default, it skips non-actuatable joints (like `Fixed` or multi-DOF types) in the selected articulations [newton/_src/controllers/impl/joint_impedance/model_based.py:101-105]().
*   **Dynamics Integration**: Calls `eval_fk`, `eval_mass_matrix`, and `eval_inverse_dynamics_passive` internally [newton/_src/controllers/impl/joint_impedance/model_based.py:7-12]().

### Data Flow Diagram
This diagram maps the `Inputs` and `Outputs` structs to the internal dynamics evaluation functions.

**Model-Based Controller Data Flow**
```mermaid
graph LR
    subgraph "Inputs Struct"
        Q["joint_q"]
        QD["joint_qd"]
        QDes["joint_q_des"]
        QDDes["joint_qd_des"]
        QDDFF["joint_qdd"]
        Stiffness["stiffness"]
        Damping["damping"]
    end

    subgraph "Internal Processing"
        FK["eval_fk"]
        MM["eval_mass_matrix"]
        ID["eval_inverse_dynamics_passive"]
        GATHER_MM["_gather_mass_matrix_blocks_kernel"]
    end

    subgraph "Outputs Struct"
        Tau["joint_f"]
    end

    Q --> FK
    QD --> FK
    FK --> MM
    FK --> ID
    MM -- "Full Mass Matrix" --> GATHER_MM
    GATHER_MM -- "Controlled Block M(q)" --> CJIMF["ControllerJointImpedanceModelFree"]
    ID -- "g(q) + C(q,qd)qd" --> CJIMF
    QDes --> CJIMF
    QDDes --> CJIMF
    QDDFF --> CJIMF
    Stiffness --> CJIMF
    Damping --> CJIMF
    CJIMF --> Tau
```
Sources: [newton/_src/controllers/impl/joint_impedance/model_based.py:35-42](), [newton/_src/controllers/impl/joint_impedance/model_based.py:85-90](), [newton/_src/controllers/impl/joint_impedance/model_based.py:45-54](), [newton/_src/controllers/impl/joint_impedance/model_based.py:27](), [newton/_src/controllers/impl/joint_impedance/model_based.py:74-79](), [newton/_src/controllers/impl/joint_impedance/model_based.py:101-105](), [newton/_src/controllers/impl/joint_impedance/model_based.py:7-13](), [newton/_src/controllers/impl/joint_impedance/model_based.py:124-142](), [newton/_src/controllers/impl/joint_impedance/model_based.py:37-40](), [newton/_src/controllers/impl/joint_impedance/model_based.py:29]()

---

## Model-Free Impedance Control

`ControllerJointImpedanceModelFree` provides the raw mathematical implementation of the impedance law without dependency on a `newton.Model` [newton/_src/controllers/impl/joint_impedance/model_free.py:4-14]().

### The Control Law
The impedance law implemented is [newton/_src/controllers/impl/joint_impedance/model_free.py:18-23]():

$$\tau = [M(q) \text{ if use_inertia_decoupling else } I] \cdot (\ddot{q}_{des} + K_p(q_{des} - q) + K_d(\dot{q}_{des} - \dot{q})) + [C(q, \dot{q})\dot{q} \text{ if use_coriolis_compensation else } 0] + [g(q) \text{ if use_gravity_compensation else } 0]$$

### Usage Requirements
The caller is responsible for populating the `Inputs` struct with all required dynamics terms every step [newton/_src/controllers/impl/joint_impedance/model_free.py:46-49]():
*   **`mass_matrix`**: Per-robot mass matrices, padded to `max_controlled_dofs` [newton/_src/controllers/impl/joint_impedance/model_free.py:138]().
*   **`gravity_force`**: Compact generalized gravity forces [newton/_src/controllers/impl/joint_impedance/model_free.py:134-135]().
*   **`coriolis_force`**: Compact generalized Coriolis forces [newton/_src/controllers/impl/joint_impedance/model_free.py:136-137]().

This controller is highly efficient for RL environments where dynamics terms might be approximated or learned.

Sources: [newton/_src/controllers/impl/joint_impedance/model_free.py:4-14](), [newton/_src/controllers/impl/joint_impedance/model_free.py:18-23](), [newton/_src/controllers/impl/joint_impedance/model_free.py:46-49](), [newton/_src/controllers/impl/joint_impedance/model_free.py:138](), [newton/_src/controllers/impl/joint_impedance/model_free.py:134-135](), [newton/_src/controllers/impl/joint_impedance/model_free.py:136-137](), [newton/_src/controllers/impl/joint_impedance/model_free.py:44-79](), [newton/_src/controllers/impl/joint_impedance/model_free.py:115-138]()

---

## Implementation Details

### Warp Kernels
The controllers rely on specialized Warp kernels for performance and graph compatibility. These kernels are located in `_common.py` within the `impl` directory.

| Kernel | Role |
| :--- | :--- |
| `_pd_term_kernel` | Computes $K_p \Delta q + K_d \Delta \dot{q}$ for every controlled DOF [newton/_src/controllers/impl/_common.py:20-31](). |
| `_block_matrix_vector_multiply_kernel` | Multiplies the per-robot mass matrix blocks by the PD acceleration vector [newton/_src/controllers/impl/_common.py:43-60](). |
| `_add_term_kernel` | Adds a source term (e.g., gravity, Coriolis, feedforward) to the output [newton/_src/controllers/impl/_common.py:33-41](). |
| `_gather_mass_matrix_blocks_kernel` | Extracts the controlled DOF sub-blocks from a full model mass matrix [newton/_src/controllers/impl/joint_impedance/model_based.py:29](). |
| `_port_source` / `_port_destination` / `_write_port` | Utilities for reading from and writing to controller ports, handling `wp.array` and `wp.indexedarray` types for CUDA graph compatibility [newton/_src/controllers/impl/_common.py:62-141](). |

### CUDA Graph Compatibility
To ensure controllers can be captured in CUDA graphs:
1.  **Avoid `wp.copy`**: Standard copies are not recordable when using non-contiguous views. The controllers use `_port_source` and `_write_port` which select specialized kernels based on the array type [newton/_src/controllers/impl/_common.py:62-141]().
2.  **Persistent Binding**: Users should bind input/output arrays once before capture. The `indexedarray` views will track changes to the underlying simulation data during graph replay [newton/_src/controllers/impl/joint_impedance/model_free.py:61-62]().

### Validation
Newton provides internal helpers to validate array shapes, dtypes, and devices (e.g., ensuring all buffers are on the same GPU) using `_validate_array` [newton/_src/controllers/utils.py:13-41]().

Sources: [newton/_src/controllers/impl/_common.py:1-141](), [newton/_src/controllers/utils.py:1-59](), [newton/_src/controllers/impl/joint_impedance/model_free.py:35](), [newton/_src/controllers/impl/joint_impedance/model_based.py:28]()

---

# Page: Operational Space and Differential IK Controllers

# Operational Space and Differential IK Controllers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+fk-serial-chains-b5090fad.fixed.md
- changelog/+remove-actuator-controller-7c3e9a1f.removed.md
- docs/api/newton_actuators.rst
- newton/_src/actuators/actuator.py
- newton/_src/sim/articulation.py
- newton/_src/sim/articulation_cuda.py
- newton/actuators.py
- newton/tests/test_actuator_drive_api.py
- newton/tests/test_eval_fk.py

</details>



This page details the implementation of operational-space (model-based and model-free) controllers and differential inverse kinematics (IK) controllers within the Newton physics engine. It covers the core concepts, data flow, key Warp kernels, and the one-sided Jacobi SVD solver used for inverse Jacobian computations.

## Operational Space Controllers

Operational-space control, also known as task-space impedance control, allows for specifying desired forces and motions in a Cartesian space (the "operational space") rather than directly in joint space. Newton provides both model-based and model-free variants of this controller.

### Core Concepts

The operational space controller calculates joint torques (`tau`) based on desired task-space forces (`F_motion`, `F_wrench`), gravity compensation, and null-space control. All task-space quantities, such as the Jacobian, operational-space mass matrix (Lambda), PD terms, and selection masks, are computed and combined in the operational frame. This approach ensures that the rotation cancels out in `J^T @ (...)` sandwiches, making the calculations exact even when rotating the Jacobian into the operational frame [newton/_src/controllers/impl/operational_space/model_free.py:24-31]().

The motion law for the controller is defined as:
`F_motion = [Lambda if use_inertia_decoupling else I] · Omega · (Kp·pose_error + Kd·twist_error)` [newton/_src/controllers/impl/operational_space/model_free.py:34-35]()

Where:
*   `pose_error`/`twist_error` are the position/orientation and linear/angular velocity errors between the current and desired tool pose/twist, computed in the operational frame.
*   `Kp`/`Kd` are per-axis gains in the operational frame.
*   `Omega` is the generalized task specification matrix, which can mask linear and angular components independently using `S_f` (linear selection) and `S_tau` (angular selection) [newton/_src/controllers/impl/operational_space/model_free.py:46-60]().

The wrench law, when enabled, is:
`F_wrench = Omega_complement · ([desired_wrench if use_wrench_feedforward else 0] + [Kp·(desired_wrench - measured_wrench) if use_wrench_feedback else 0])` [newton/_src/controllers/impl/operational_space/model_free.py:71-74]()

The total joint torque is then `tau = J^T · F_motion + J^T · F_wrench` [newton/_src/controllers/impl/operational_space/model_free.py:89-90]().
Gravity compensation (`inputs.gravity_force`) and null-space control (`tau_null = N · [M(q)·a_posture if use_inertia_decoupling else a_posture]`) can also be added [newton/_src/controllers/impl/operational_space/model_free.py:95-104]().

### Model-Free Operational Space Controller

The `ControllerOperationalSpaceModelFree` class [newton/_src/controllers/impl/operational_space/model_free.py:111-111]() implements the operational-space impedance control law, requiring the caller to supply kinematics and dynamics terms. This includes the Jacobian, operational-space mass matrix, and gravity forces.

**Inputs and Outputs:**
*   **Inputs:** `joint_q`, `joint_qd`, `jacobian_tool_world`, `mass_matrix_inv_blocks`, `gravity_force`, `coriolis_force`, `tool_pose_world`, `tool_twist_world`, `desired_tool_pose_operational`, `desired_twist_operational`, `motion_stiffness`, `motion_damping`, `operational_frame_pose_world`, `linear_selection_frame_operational`, `angular_selection_frame_operational`, `motion_selection_axes`, `wrench_selection_axes`, `desired_wrench_world`, `measured_wrench_world`, `wrench_stiffness`, `wrench_damping`, `joint_q_des_null`, `joint_qd_des_null`, `null_space_stiffness`, `null_space_damping`.
*   **Outputs:** `joint_f` (joint torques).

**Key Kernels and Data Flow:**
1.  **Pose Error Calculation:** `_pose_error_kernel` [newton/_src/controllers/impl/_common.py:40-97]() computes the 6D pose error between the current and desired tool poses.
2.  **Jacobian Rotation:** `_rotate_jacobian_to_frame_kernel` [newton/_src/controllers/impl/operational_space/_common.py:94-127]() rotates the world-frame Jacobian into the operational frame.
3.  **Operational Space Mass Matrix:** If `use_inertia_decoupling` is enabled, the operational-space mass matrix `Lambda` is computed. This involves `_jacobian_times_jacobian_transpose_kernel` [newton/_src/controllers/impl/operational_space/_common.py:137-169]() to get `J M^-1 J^T`, and then `_make_invert_spd_block_kernel` [newton/_src/controllers/impl/_common.py:300-349]() (via `_SPDInverse`) to invert it.
4.  **Motion Projection:** `_apply_generalized_task_specification_matrix_kernel` [newton/_src/controllers/impl/operational_space/_common.py:200-233]() applies the `Omega` matrix for motion projection.
5.  **Null-Space Projector:** If `use_null_space_control` is enabled, `_null_space_projector_kernel` [newton/_src/controllers/impl/_common.py:400-459]() computes the null-space projector `N`.

```mermaid
graph TD
    subgraph "ControllerOperationalSpaceModelFree.step()"
        A["Inputs"] --> B["_pose_error_kernel"];
        B --> C["_rotate_jacobian_to_frame_kernel"];
        C --> D["_jacobian_times_jacobian_transpose_kernel"];
        D --> E["_SPDInverse (Lambda)"];
        E --> F["_apply_generalized_task_specification_matrix_kernel (Omega)"];
        F --> G["_pd_term_kernel (F_motion)"];
        H["Wrench Inputs"] --> I["Wrench Law"];
        G & I --> J["Sum Forces"];
        J --> K["_jacobian_transpose_force_kernel"];
        K --> L["_add_term_kernel (Gravity/Coriolis)"];
        L --> M["_null_space_projector_kernel (Null-space)"];
        M --> N["Outputs.joint_f"];
    end
```
**Diagram: Model-Free Operational Space Controller Data Flow**
Sources: [newton/_src/controllers/impl/operational_space/model_free.py:34-104](), [newton/_src/controllers/impl/_common.py:40-97](), [newton/_src/controllers/impl/operational_space/_common.py:94-127](), [newton/_src/controllers/impl/operational_space/_common.py:137-169](), [newton/_src/controllers/impl/_common.py:300-349](), [newton/_src/controllers/impl/operational_space/_common.py:200-233](), [newton/_src/controllers/impl/_common.py:400-459]()

### Model-Based Operational Space Controller

The `ControllerOperationalSpace` class [newton/_src/controllers/impl/operational_space/model_based.py:34-34]() builds upon the model-free variant by internally computing the necessary kinematics and dynamics terms from a `Model` instance.

**Key Features:**
*   **Joint Selection:** Uses `resolve_joint_selection` to determine which DOFs are controlled, supporting label-matching for articulations and joints [newton/_src/controllers/impl/operational_space/model_based.py:48-53]().
*   **Tool Selection:** Uses `resolve_tool_sites` to identify the control point (tool site) on each robot [newton/_src/controllers/impl/operational_space/model_based.py:55-59]().
*   **Kinematics and Dynamics Evaluation:** On each step, it calls `newton.eval_fk` to get body poses, `newton.eval_jacobian` to get the Jacobian, and `newton.eval_mass_matrix` (if `use_inertia_decoupling` is true) to get the mass matrix [newton/_src/controllers/impl/operational_space/model_based.py:8-9]().
*   **Tool Pose and Twist:** `_tool_pose_and_twist_kernel` [newton/_src/controllers/impl/operational_space/_common.py:64-90]() computes the world pose and twist of the selected tool site.
*   **Jacobian Shifting:** `_shift_jacobian_to_tool_kernel` [newton/_src/controllers/impl/_common.py:100-119]() shifts the Jacobian from the body's center of mass (COM) to the tool point.
*   **Delegation:** After computing these terms, it delegates the control law execution to an internal `ControllerOperationalSpaceModelFree` instance [newton/_src/controllers/impl/operational_space/model_based.py:10-11]().

```mermaid
graph TD
    subgraph "ControllerOperationalSpace.step()"
        A["Model, State"] --> B["eval_fk"];
        B --> C["_tool_pose_and_twist_kernel"];
        C --> D["tool_pose_world, tool_twist_world"];

        A --> E["eval_jacobian"];
        E --> F["_shift_jacobian_to_tool_kernel"];
        F --> G["jacobian_tool_world"];

        A --> H["eval_mass_matrix (if enabled)"];
        H --> I["_gather_mass_matrix_blocks_kernel"];
        I --> J["mass_matrix_inv_blocks"];

        A --> K["eval_inverse_dynamics_passive (Gravity/Coriolis)"];
        K --> L["gravity_force, coriolis_force"];

        D & G & J & L --> M["ControllerOperationalSpaceModelFree.step()"];
        M --> N["Outputs.joint_f"];
    end
```
**Diagram: Model-Based Operational Space Controller Data Flow**
Sources: [newton/_src/controllers/impl/operational_space/model_based.py:8-11](), [newton/_src/controllers/impl/operational_space/model_based.py:48-59](), [newton/_src/controllers/impl/operational_space/_common.py:64-90](), [newton/_src/controllers/impl/_common.py:100-119]()

## Differential IK Controllers

Differential IK controllers compute joint velocities (`q̇`) that achieve a desired task-space velocity (`ė`). They are often used for real-time control where small, incremental movements are desired.

### Core Concepts

Differential IK methods typically involve solving an inverse Jacobian problem: `ė = J q̇`, where `J` is the task Jacobian, `q̇` is the joint velocity, and `ė` is the task-space velocity error. Since `J` is often not square or invertible, various pseudo-inverse techniques are employed.

The `DifferentialIKMethod` enum [newton/_src/controllers/impl/differential_ik/_common.py:37-65]() defines several methods for solving the inverse Jacobian problem:
*   `DAMPED_LEAST_SQUARES`: `q̇ = bandwidth · Jᵀ(JJᵀ + λ²I)⁻¹e`. This is the default and uses a fixed `damping` parameter.
*   `PSEUDO_INVERSE`: Zero-damping Moore-Penrose pseudo-inverse (`λ = 0`). Requires the robot to have at least as many controlled DOFs as its task dimension.
*   `TRANSPOSE`: `q̇ = bandwidth · Jᵀe`, which avoids matrix inversion.
*   `ADAPTIVE_DAMPING`: Damped least squares with `λ` computed adaptively based on `JJᵀ`'s smallest eigenvalue (Maciejewski-Klein singularity-robust damping).
*   `TRUNCATED_SVD`: Per-direction pseudo-inverse using `JJᵀ`'s full eigendecomposition, where singular values below a `truncated_svd_threshold` are dropped.

The `_gather_task_error_kernel` [newton/_src/controllers/impl/differential_ik/_common.py:104-134]() is crucial for handling per-axis weighting. It gathers only the active (non-zero weighted) axes of the 6D pose error into a compact representation, ensuring that zero-weighted axes are structurally excluded from calculations.

### One-Sided Jacobi SVD Solver

A key component for several differential IK methods (Damped Least Squares, Pseudo-Inverse, Adaptive Damping, Truncated SVD) is the Singular Value Decomposition (SVD) of the task Jacobian. Newton implements a one-sided Jacobi SVD solver, `_svd_one_sided_jacobi_kernel` [newton/_src/controllers/impl/differential_ik/_common.py:30-34](), for this purpose.

**Why One-Sided Jacobi?**
The one-sided Jacobi method is preferred over an eigendecomposition of `JᵀJ` (which is `JJᵀ` in the context of `JJᵀ + λ²I`) because it avoids squaring the condition number of the matrix. This is particularly important for ill-conditioned matrices or when dealing with small singular values, as squaring the condition number can lead to significant loss of precision in float32 arithmetic [newton/tests/test_controllers_one_sided_jacobi_svd_solver.py:100-109](). The one-sided Jacobi method directly computes `J = U S Vᵀ`, where `U` and `V` are orthogonal matrices and `S` is a diagonal matrix of singular values.

**Implementation Details:**
*   The `_svd_one_sided_jacobi_kernel` [newton/_src/controllers/impl/differential_ik/_common.py:30-34]() takes a batch of `(m, n)` matrices and returns `U`, `S`, and `V`.
*   It uses a `_JACOBI_SVD_TOL` (1.0e-6) for convergence and `_JACOBI_SVD_MAX_SWEEPS` (30) as a safety cap [newton/_src/controllers/impl/differential_ik/_common.py:33-34]().
*   The solver is robust to non-square matrices and zero-padding beyond the actual number of columns [newton/tests/test_controllers_one_sided_jacobi_svd_solver.py:67-77](), [newton/tests/test_controllers_one_sided_jacobi_svd_solver.py:132-137]().
*   It accurately recovers singular values even for ill-conditioned matrices where singular values span several orders of magnitude [newton/tests/test_controllers_one_sided_jacobi_svd_solver.py:99-128]().

```mermaid
graph TD
    subgraph "Differential IK Solver (e.g., Damped Least Squares)"
        A["Task Jacobian J"] --> B["_svd_one_sided_jacobi_kernel"];
        B --> C["U, S, V (from J = U S Vᵀ)"];
        C --> D["Compute (JJᵀ + λ²I)⁻¹ using SVD components"];
        D --> E["Multiply by Jᵀ and error e"];
        E --> F["Joint Velocities q̇"];
    end
```
**Diagram: One-Sided Jacobi SVD in Differential IK**
Sources: [newton/_src/controllers/impl/differential_ik/_common.py:30-34](), [newton/tests/test_controllers_one_sided_jacobi_svd_solver.py:100-109]()

### Model-Free Differential IK Controller

The `ControllerDifferentialIKModelFree` class [newton/_src/controllers/impl/differential_ik/model_free.py:34-34]() implements differential IK, requiring the caller to provide the task Jacobian and other relevant terms.

**Inputs and Outputs:**
*   **Inputs:** `joint_q`, `joint_qd`, `jacobian_tool_world`, `tool_pose_world`, `desired_tool_pose_world`, `axis_weight`, `damping`, `bandwidth`, `adaptive_damping_min`, `adaptive_damping_max`, `adaptive_damping_threshold`, `truncated_svd_threshold`, `joint_q_des_null`, `joint_qd_des_null`, `null_space_stiffness`, `null_space_damping`.
*   **Outputs:** `joint_qd_des` (desired joint velocities).

**Key Kernels and Data Flow:**
1.  **Pose Error:** `_pose_error_kernel` [newton/_src/controllers/impl/_common.py:40-97]() computes the 6D pose error.
2.  **Gather Active Error:** `_gather_task_error_kernel` [newton/_src/controllers/impl/differential_ik/_common.py:104-134]() extracts and weights the active axes of the pose error.
3.  **Inverse Jacobian Solve:** Depending on the `DifferentialIKMethod` selected, one of the following kernels is used:
    *   `_svd_one_sided_jacobi_kernel` [newton/_src/controllers/impl/differential_ik/_common.py:30-34]() for Damped Least Squares, Pseudo-Inverse, Adaptive Damping, and Truncated SVD.
    *   `_transpose_solve_kernel` [newton/_src/controllers/impl/differential_ik/_common.py:770-799]() for the Transpose method.
4.  **Null-Space Control:** If enabled, `_null_space_projector_kernel` [newton/_src/controllers/impl/_common.py:400-459]() is used to project a secondary joint-space task into the null space of the primary task.

### Model-Based Differential IK Controller

The `ControllerDifferentialIK` class [newton/_src/controllers/impl/differential_ik/model_based.py:34-34]() is the model-based variant, internally computing the tool pose, twist, and Jacobian from a `Model` instance.

**Key Features:**
*   **Joint and Tool Selection:** Similar to the operational-space controller, it uses `resolve_joint_selection` and `resolve_tool_sites` [newton/_src/controllers/impl/differential_ik/model_based.py:48-59]().
*   **Kinematics Evaluation:** Calls `eval_fk` and `eval_jacobian` on the model each step [newton/_src/controllers/impl/differential_ik/model_based.py:8-9]().
*   **Tool Pose and Jacobian Shifting:** Uses `_tool_pose_kernel` [newton/_src/controllers/impl/differential_ik/_common.py:76-87]() (for pose only) and `_shift_jacobian_to_tool_kernel` [newton/_src/controllers/impl/_common.py:100-119]() to get the tool-point Jacobian.
*   **Delegation:** Delegates the core differential IK logic to an internal `ControllerDifferentialIKModelFree` instance [newton/_src/controllers/impl/differential_ik/model_based.py:10-11]().

Sources:
* [newton/_src/controllers/impl/operational_space/model_free.py:24-111]()
* [newton/_src/controllers/impl/_common.py:40-459]()
* [newton/_src/controllers/impl/operational_space/_common.py:64-233]()
* [newton/_src/controllers/impl/operational_space/model_based.py:8-59]()
* [newton/_src/controllers/impl/differential_ik/_common.py:30-134]()
* [newton/tests/test_controllers_one_sided_jacobi_svd_solver.py:67-137]()
* [newton/_src/controllers/impl/differential_ik/model_free.py:34-34]()
* [newton/_src/controllers/impl/differential_ik/model_based.py:8-59]()

---

# Page: Tendons

# Tendons

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+tendon-rolling-frame-548d879d.fixed.md
- newton/_src/solvers/tendon_kernels.py
- newton/tests/test_tendon_builder.py
- newton/tests/test_tendon_state.py
- newton/tests/test_tendon_vbd.py

</details>



The tendon subsystem in Newton provides a comprehensive framework for modeling routed linear constraints such as cables, pull-wires, strings, and capstans. Tendons support multiple guide types—including fixed anchors, pinholes, and rolling capstan cylinders—allowing force and motion transmission between distant rigid bodies or the global world frame. This leaf page details the builder APIs, solver-neutral geometry kernels, state history management (including rolling frames), and integration within XPBD, VBD, and MuJoCo solvers.

---

## 1. Builder APIs and Model Representation

Models with routed tendons are constructed programmatically via `ModelBuilder.add_tendon()`, which accepts a sequence of `TendonGuide` specifications [newton/tests/test_tendon_builder.py:17-27](). Each `TendonGuide` defines attachment points, guide geometry types, compliance parameters, damping coefficients, and rest lengths [newton/tests/test_tendon_state.py:47-68]().

Guides can be attached to moving rigid bodies (`body >= 0`) or anchored to the static world (`body = -1`) [newton/_src/solvers/tendon_kernels.py:16-20](). When finalized into a `Model`, the builder flattens these routes into model-level structural arrays such as `tendon_start`, `tendon_guide_body`, `tendon_guide_offset`, `tendon_guide_axis`, and `tendon_guide_radius` [newton/tests/test_tendon_builder.py:123-130]().

### Model Building and Entity Flow
```mermaid
graph TD
    A["ModelBuilder"] -->|"add_tendon"| B["TendonGuideList"]
    B -->|"finalize"| C["ModelRepresentation"]
    C -->|"tendon_start"| D["ModelTendonStartArray"]
    C -->|"tendon_guide_body"| E["ModelGuideBodyArray"]
    C -->|"tendon_guide_offset"| F["ModelGuideOffsetArray"]
    C -->|"tendon_guide_axis"| G["ModelGuideAxisArray"]
```
Sources: [newton/tests/test_tendon_builder.py:17-56](), [newton/tests/test_tendon_state.py:44-70]()

---

## 2. Tendon State, History, and Rolling Frames

Tendon simulation state must maintain material history across solver steps to prevent cumulative rounding errors on stationary or slowly moving rollers [changelog/+tendon-rolling-frame-548d879d.fixed.md:1](). The state manages mutable tracking arrays including `tendon_segment_rest_length`, `tendon_segment_rolling_delta_l`, `tendon_segment_rolling_delta_r`, and guide activation history [newton/tests/test_tendon_state.py:81-88]().

Kernel routines handle loading and saving this trajectory history:
- `load_tendon_history`: Seeds newly created states from authored routes [newton/_src/solvers/tendon_kernels.py:143-170]().
- `save_tendon_history`: Stores accepted material and routing history without exporting solver scratch space [newton/_src/solvers/tendon_kernels.py:173-198]().
- `snapshot_tendon_guide_active`: Snapshots dynamic state while preserving fixed route ownership [newton/_src/solvers/tendon_kernels.py:113-126]().

### State Snapshot and History Flow
```mermaid
graph TD
    SubroutineLoad["load_tendon_history"] -->|"SeedReady"| StateCheck["InitializedCheck"]
    StateCheck -->|"Ready"| ActiveState["tendon_guide_active"]
    StateCheck -->|"Unready"| InitialState["initial_active"]
    SubroutineSave["save_tendon_history"] -->|"Store"| OutHistory["out_rest / out_left / out_right"]
    SubroutineSnapshot["snapshot_tendon_guide_active"] -->|"FlagCheck"| DynamicCheck["TendonGuideFlags.DYNAMIC"]
```
Sources: [newton/_src/solvers/tendon_kernels.py:113-198](), [newton/tests/test_tendon_state.py:80-98](), [changelog/+tendon-rolling-frame-548d879d.fixed.md:1]()

---

## 3. Solver-Neutral Tendon Geometry Kernels

Geometry evaluations for wrapping, tangents, and arc lengths are implemented as solver-neutral Warp functions in `newton/_src/solvers/tendon_kernels.py` [newton/_src/solvers/tendon_kernels.py:4-12](). 

Key mathematical functions include:
- `tangent_point_circle`: Computes the tangent point on a circular rolling guide from an external point [newton/_src/solvers/tendon_kernels.py:30-60]().
- `signed_arc_length`: Calculates the signed arc length between old and new contact points on a circular rolling guide [newton/_src/solvers/tendon_kernels.py:63-87]().
- `wrapped_arc_length`: Evaluates unsigned arc length between two points across a circular guide [newton/_src/solvers/tendon_kernels.py:90-111]().
- `tendon_material_tension`: Evaluates unilateral tendon tension from linear compliance and rest length [newton/_src/solvers/tendon_kernels.py:24-27]().

---

## 4. Solver Integration (MuJoCo, VBD, and XPBD)

Tendons are fully integrated into the primary Newton solver backends (`SolverXPBD`, `SolverVBD`, and the MuJoCo backend) [newton/tests/test_tendon_state.py:74-76](). 

In the VBD rigid solver (`SolverVBD`), tendon constraints interact with joint limits and articulated constraints through specialized sweep kernels configured via parameters like `tendon_max_sweeps` and `tendon_settle_tol` [newton/tests/test_tendon_vbd.py:29-39](). When no tendons are present, VBD optimizes execution paths by selecting non-tendon specialized codepaths [newton/tests/test_tendon_vbd.py:86-98]().

### Solver and Kernel Integration Mapping
```mermaid
graph TD
    ModelDef["ModelBuilder.add_tendon"] -->|"Finalize"| SolverInit["SolverVBD / SolverXPBD"]
    SolverInit -->|"Evaluate Geometry"| KernelTangent["tangent_point_circle"]
    SolverInit -->|"Compute Arc"| KernelArc["signed_arc_length"]
    KernelArc -->|"Evaluate Tension"| KernelTension["tendon_material_tension"]
    KernelTension -->|"Constraint Correction"| SolverStep["solver.step"]
```
Sources: [newton/tests/test_tendon_state.py:74-76](), [newton/tests/test_tendon_vbd.py:29-98](), [newton/_src/solvers/tendon_kernels.py:15-111]()

---

# Page: Example Applications

# Example Applications

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- changelog/+mujoco-sleeping-gallery-a1b2c3d4.skip
- docs/images/examples/example_mujoco_sleeping.jpg

</details>



This page provides a high-level overview of Newton's collection of example applications, which serve as integration tests, demonstrations of solver capabilities, and learning resources for robot simulation, cloth, soft bodies, granular materials, and multi-physics coupling.

For detailed descriptions of specific examples, refer to the category-specific child pages:
- [Basic Physics Examples](#8.1) — Primitive shapes, joints, pendulums, heightfields, conveyors, URDF loading, plotting, and viewer basics
- [Robot Manipulation Examples](#8.2) — Franka Panda, Allegro hand, UR10, IK-based control, grasping, and hydroelastic contacts
- [Robot Locomotion Examples](#8.3) — ANYmal C/D, G1, H1, and policy-based control with terrain interaction
- [Cloth and Soft Body Examples](#8.4) — Sagging, bending, twist, rollers, Style3D, Franka/H1 interaction, and volumetric soft bodies
- [MPM Granular Material Examples](#8.5) — Sand, snow, mud, grain rendering, and two-way coupling with robots
- [Sensor and Perception Examples](#8.6) — Multi-world camera rendering, contact sensors, and IMU sensors
- [Cable Simulation Examples](#8.7) — Cable and rod simulation, bundles with Dahl friction hysteresis, piles, twists, and Y-junctions using the VBD solver
- [Differentiable Simulation Examples](#8.8) — Gradient-based optimization of initial conditions, spring constants, and control policies using `wp.Tape()`
- [Kamino Solver Examples](#8.9) — Four-bar linkages, heterogeneous assemblies, domain randomization, and RL locomotion with kinematic loops (Beta status)
- [Multiphysics and Coupled Solver Examples](#8.10) — Coupled combinations of MuJoCo, VBD, XPBD, MPM, Kamino, and cable models via coupled/ADMM/proxy solvers
- [Steel Solver Examples](#8.11) — Determinism arms, sleeping demos, and execution configuration options for the Steel solver

## Example Execution System

Newton provides a unified command-line interface for discovering and running examples via the `newton.examples` entry point [README.md:29](). The execution flow resolves short names to target scripts using the internal browser utility.

### Example Discovery and Execution Flow

The mapping between user input strings and module execution is managed by `_ExampleBrowser` and executed via `runpy`.

```mermaid
graph TB
    CLI["UserCommand<br/>python -m newton.examples &lt;name&gt;"] --> Main["newton.examples.main()"]
    Main --> Browser["_ExampleBrowser"]
    Browser -->|"Scans"| ScanDir["newton/examples/"]
    Main -->|"Resolves"| RunModule["runpy.run_module()"]
    RunModule --> TargetScript["example_basic_urdf.py"]
    TargetScript --> ExampleClass["Example.__init__()"]
    ExampleClass --> StepLoop["run() loop"]
    StepLoop --> Step["Example.step()"]
    StepLoop --> Render["Example.render()"]

    style CLI fill:none,stroke:#000,stroke-width:2px
    style Browser fill:none,stroke:#000,stroke-width:2px
    style TargetScript fill:none,stroke:#000,stroke-width:2px
```
Sources: [newton/examples/__init__.py:25-35](), [README.md:27-30]()

### Running Examples

Examples can be executed using the installed package or source environment:

```bash
# Run via python module entry point
python -m newton.examples basic_shapes

# Run with a specific solver backend override
python -m newton.examples basic_shapes --solver vbd

# Describe example specification before running
python -m newton.examples --describe robot_omniwheel
```
Sources: [README.md:34-40]()

## Example Infrastructure

Examples follow a standardized class-based layout. The script initializes a physics model using `ModelBuilder`, finalizes it into a `Model`, and runs stepping loops inside an interactive or headless session.

### Example Class Composition

```mermaid
graph LR
    Init["Example.__init__()"] --> Builder["newton.ModelBuilder()"]
    Builder -->|"add_body() / add_shape()"| BuildPass["Model Construction"]
    BuildPass --> Finalize["builder.finalize()"]
    Finalize --> Model["newton.Model"]
    Model --> Solver["newton.solvers.SolverXPBD()"]
    
    subgraph "Simulation Execution"
        Loop["run() loop"] --> Step["Example.step()"]
        Step --> SolverStep["solver.step()"]
        SolverStep --> State["newton.State"]
    end
    
    Model --> Loop

    style Builder fill:none,stroke:#000,stroke-width:2px
    style Solver fill:none,stroke:#000,stroke-width:2px
    style Model fill:none,stroke:#000,stroke-width:2px
```
Sources: [newton/examples/robot/example_robot_cartpole.py:40](), [newton/examples/__init__.py:19]()

### CUDA Graph Optimization

To eliminate Python dispatch overhead and kernel launch bottlenecks, performance-sensitive examples record execution graphs during an initialization phase using `wp.ScopedCapture()` and replay them during the simulation step via `wp.capture_launch()`.

Sources: [newton/examples/__init__.py:19]()

## Asset Management

Examples automatically locate or fetch required external USD, URDF, or MJCF assets using built-in path resolution and download helpers.

| Utility Function | Purpose | Location |
|------------------|---------|----------|
| `get_asset()` | Locates bundled assets inside `newton/examples/assets/` | [newton/examples/__init__.py:33-34]() |
| `download_external_git_folder()` | Fetches remote models from git repositories | [newton/examples/__init__.py:54-65]() |

Sources: [newton/examples/__init__.py:29-35](), [newton/examples/__init__.py:54-65]()

## Testing and Validation

Newton runs its example suite as automated integration tests. The test infrastructure located in `newton/tests/test_examples.py` executes each example headlessly to verify state convergence.

1. **Device Matrix**: Tests execute across CPU and CUDA backends [newton/tests/test_examples.py:45]().
2. **Headless Execution**: Invokes examples with `--viewer null` to bypass GUI rendering requirements [newton/tests/test_examples.py:49]().
3. **State Assertion**: Validates expected states using `test_body_state()` and `test_particle_state()` helpers [newton/examples/__init__.py:68-193]().

Sources: [newton/tests/test_examples.py:132-175](), [newton/examples/__init__.py:68-193]()

---

# Page: Basic Physics Examples

# Basic Physics Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- changelog/+mujoco-sleeping-gallery-a1b2c3d4.skip
- changelog/4446.fixed.1.md
- changelog/4446.fixed.md
- docs/images/examples/example_mujoco_sleeping.jpg
- newton/tests/test_heightfield.py

</details>



## Purpose and Scope

This page documents the basic physics examples that demonstrate Newton's fundamental capabilities and common usage patterns. These examples serve as entry points for new users to understand:

- Creating simulation models programmatically using `ModelBuilder`.
- Importing models from external formats like URDF.
- Setting up physics solvers such as `SolverXPBD` and `SolverVBD`.
- Running simulation loops with proper state management and double-buffering.
- Visualizing simulations using different viewer backends.

Sources: [README.md:46-105](), [newton/examples/basic/example_basic_shapes.py:5-15](), [newton/examples/basic/example_basic_pendulum.py:5-12]()

## Running Basic Examples

Basic examples are located in the `newton/examples/basic/` directory. They are typically executed via the `newton.examples` module runner.

```bash
# Run individual examples
python -m newton.examples basic_pendulum
python -m newton.examples basic_shapes
python -m newton.examples basic_urdf
python -m newton.examples basic_joints
```

Common command-line options supported by the example framework:

| Option | Description | Default |
|--------|-------------|---------|
| `--num-frames` | Number of simulation frames to run | Example-specific |
| `--viewer` | Viewer backend: `gl`, `rerun`, `usd`, `null` | `gl` |
| `--device` | Compute device: `cpu`, `cuda` | `cuda` |
| `--solver` | Solver type: `xpbd`, `vbd` | `xpbd` |
| `--test` | Run in test mode (minimal duration, no UI) | `False` |

Sources: [README.md:27-30](), [newton/tests/test_heightfield.py:21-25](), [newton/examples/basic/example_basic_shapes.py:11-12]()

## Example Structure and Common Pattern

### Basic Simulation Workflow

All basic examples follow a common pattern that separates model construction (mutable phase) using `newton.ModelBuilder` from simulation execution (immutable phase) using `newton.Model`.

**Diagram: Basic Newton Simulation Workflow**

```mermaid
graph TB
    subgraph "Model Construction (ModelBuilder)"
        [Builder_Init] --> [Add_Bodies_Links]
        [Add_Bodies_Links] --> [Add_Shapes_Joints]
        [Add_Shapes_Joints] --> ["builder.finalize()"]
    end
    
    subgraph "Simulation Setup"
        ["builder.finalize()"] --> [Model_Object]
        [Model_Object] --> [Create_Solver]
        [Model_Object] --> ["model.state() (0)"]
        [Model_Object] --> ["model.state() (1)"]
        [Model_Object] --> ["collision_pipeline.contacts()"]
    end
    
    subgraph "Simulation Loop (Substepping)"
        ["state_0.clear_forces()"] --> ["collision_pipeline.collide()"]
        ["collision_pipeline.collide()"] --> ["solver.step()"]
        ["solver.step()"] --> [State_Swap]
        [State_Swap] -. "repeat for substeps" .-> ["state_0.clear_forces()"]
    end
    
    [Model_Object] --> ["state_0.clear_forces()"]
    [Create_Solver] --> ["solver.step()"]
```

Sources: [newton/examples/basic/example_basic_shapes.py:38-120](), [newton/examples/basic/example_basic_pendulum.py:32-82]()

### Key Classes and Their Roles

The relationship between construction APIs and simulation objects is central to Newton's architecture.

**Diagram: Core Newton Classes and Relationships**

```mermaid
graph LR
    subgraph "Construction API"
        ["newton.ModelBuilder"]
    end
    
    subgraph "Simulation Objects"
        ["newton.Model"]
        ["newton.State"]
        ["newton.Control"]
        ["newton.Contacts"]
    end
    
    subgraph "Physics Solvers"
        ["newton.solvers.SolverXPBD"]
        ["newton.solvers.SolverVBD"]
        ["newton.solvers.SolverKamino"]
        ["newton.solvers.SolverMuJoCo"]
    end
    
    ["newton.ModelBuilder"] -- "finalize()" --> ["newton.Model"]
    ["newton.Model"] -- "state()" --> ["newton.State"]
    ["newton.Model"] -- "control()" --> ["newton.Control"]
    ["newton.CollisionPipeline(model).contacts()"] -- "creates" --> ["newton.Contacts"]
    
    ["newton.Model"] --> ["newton.solvers.SolverXPBD"]
    ["newton.Model"] --> ["newton.solvers.SolverVBD"]
    ["newton.Model"] --> ["newton.solvers.SolverKamino"]
    ["newton.Model"] --> ["newton.solvers.SolverMuJoCo"]
    
    ["newton.State"] --> ["newton.solvers.SolverXPBD"]
    ["newton.State"] --> ["newton.solvers.SolverVBD"]
    ["newton.State"] --> ["newton.solvers.SolverKamino"]
    ["newton.State"] --> ["newton.solvers.SolverMuJoCo"]
```

Sources: [newton/examples/basic/example_basic_shapes.py:102-119](), [newton/examples/basic/example_basic_pendulum.py:70-82]()

## Example: Primitive Shapes

The `basic_shapes` example demonstrates programmatic creation of collision shapes using the `newton.ModelBuilder()` API. It highlights how to configure different geometries and solver-specific parameters.

### Supported Primitive Types

Newton supports several primitive shapes via `ModelBuilder` methods:

| Shape Type | Method | Key Parameters |
|------------|--------|------------|
| **Sphere** | `add_shape_sphere()` | `radius` |
| **Ellipsoid** | `add_shape_ellipsoid()` | `rx`, `ry`, `rz` |
| **Capsule** | `add_shape_capsule()` | `radius`, `half_height` |
| **Cylinder** | `add_shape_cylinder()` | `radius`, `half_height` |
| **Box** | `add_shape_box()` | `hx`, `hy`, `hz` (half-extents) |
| **Mesh** | `add_shape_mesh()` | `mesh` (loaded via `newton.usd.get_mesh`) |
| **Cone** | `add_shape_cone()` | `radius`, `half_height` |

Sources: [newton/examples/basic/example_basic_shapes.py:55-96]()

### Shape Configuration

Physical properties are controlled via `ShapeConfig`. Different solvers often require different tuning for stability and realism:

```python
# VBD requires specific stiffness and damping parameters
if self.solver_type == "vbd":
    builder.default_shape_cfg.ke = 1.0e8
    builder.default_shape_cfg.kd = 5.0e5
else:
    # XPBD torsional/rolling friction defaults
    builder.default_shape_cfg.mu_torsional = 0.01
    builder.default_shape_cfg.mu_rolling = 3e-3
```

Sources: [newton/examples/basic/example_basic_shapes.py:42-48]()

## Example: Basic URDF

The `basic_urdf` example demonstrates importing a complex multi-body articulation from a URDF file and replicating it to create a batched simulation.

### URDF Loading and Batched Replication

The example uses `add_urdf()` to load a quadruped and `replicate()` to create multiple independent instances in the same world.

```python
# Load single quadruped
quadruped.add_urdf(
    newton.examples.get_asset("quadruped.urdf"),
    xform=wp.transform(wp.vec3(0.0, 0.0, 0.7), wp.quat_identity()),
    floating=True,
    ignore_inertial_definitions=True
)

# Replicate to create many instances
scene = newton.ModelBuilder()
scene.replicate(quadruped, self.world_count)
scene.add_ground_plane(cfg=quadruped.default_shape_cfg)
self.model = scene.finalize()
```

Sources: [README.md:76-78]()

## Example: Basic Joints

The `basic_joints` example demonstrates creating different joint types: `BALL`, `PRISMATIC`, and `REVOLUTE`.

### Joint Initialization and Articulations

Joints are grouped into articulations for recursive dynamics or constrained solvers. Initial positions are set in the `joint_q` array.

```python
# REVOLUTE joint
j_revolute = builder.add_joint_revolute(...)
builder.add_articulation([j_fixed_rev, j_revolute], label="revolute_articulation")
builder.joint_q[-1] = wp.pi * 0.5 

# PRISMATIC joint
j_prismatic = builder.add_joint_prismatic(..., axis=wp.vec3(0.0, 0.0, 1.0), limit_lower=-0.3, limit_upper=0.3)
builder.add_articulation([j_fixed_pri, j_prismatic], label="prismatic_articulation")

# BALL joint
j_ball = builder.add_joint_ball(...)
builder.add_articulation([j_fixed_ball, j_ball], label="ball_articulation")
builder.joint_q[-4:] = wp.quat_rpy(0.5, 0.6, 0.7) 
```

Sources: [README.md:104-106]()

## Example: Basic Pendulum

The `basic_pendulum` example demonstrates setting up a simple double pendulum using `newton.ModelBuilder()`. It showcases the creation of links and revolute joints.

```python
# Create first link
link_0 = builder.add_link()
builder.add_shape_box(link_0, hx=hx, hy=hy, hz=hz)

# Create second link
link_1 = builder.add_link()
builder.add_shape_box(link_1, hx=hx, hy=hy, hz=hz)

# Add joints
j0 = builder.add_joint_revolute(
    parent=-1,
    child=link_0,
    axis=wp.vec3(0.0, 1.0, 0.0),
    parent_xform=wp.transform(p=wp.vec3(0.0, 0.0, 5.0), q=rot),
    child_xform=wp.transform(p=wp.vec3(-hx, 0.0, 0.0), q=wp.quat_identity()),
)
j1 = builder.add_joint_revolute(
    parent=link_0,
    child=link_1,
    axis=wp.vec3(0.0, 1.0, 0.0),
    parent_xform=wp.transform(p=wp.vec3(hx, 0.0, 0.0), q=wp.quat_identity()),
    child_xform=wp.transform(p=wp.vec3(-hx, 0.0, 0.0), q=wp.quat_identity()),
)

# Create articulation from joints
builder.add_articulation([j0, j1], label="pendulum")
```

Sources: [newton/examples/basic/example_basic_pendulum.py:45-71]()

## Example: Basic Heightfield

The `basic_heightfield` example demonstrates creating terrain using a heightfield and dropping objects onto it, utilizing the `Heightfield` class and `add_shape_heightfield` method.

### Heightfield Generation

A wave-like heightfield can be generated using NumPy or loaded from assets, normalized, and added via `ModelBuilder`.

```python
# Create a wave-like heightfield terrain
nrow, ncol = 50, 50
hx, hy = 5.0, 5.0
x = np.linspace(-hx, hx, ncol)
y = np.linspace(-hy, hy, nrow)
xx, yy = np.meshgrid(x, y)
elevation = np.sin(xx * 1.0) * np.cos(yy * 1.0) * 0.5

hfield = newton.Heightfield(
    data=elevation,
    nrow=nrow,
    ncol=ncol,
    hx=hx,
    hy=hy,
)
builder.add_shape_heightfield(heightfield=hfield)
```

Sources: [newton/tests/test_heightfield.py:24-101]()

## Example: Basic Conveyor

The `basic_conveyor` example demonstrates building a baggage-claim style conveyor belt with prescribed joint motion and dynamic "bags".

### Conveyor Belt Construction

The conveyor belt is created as a mesh attached to a kinematic root link with a revolute joint. Its motion is prescribed by a Warp kernel.

```python
# Create annular prism mesh for the belt
belt_mesh = create_annular_prism_mesh(
    inner_radius=belt_inner_radius,
    outer_radius=belt_outer_radius,
    z_min=BELT_CENTER_Z - BELT_HALF_THICKNESS,
    z_max=BELT_CENTER_Z + BELT_HALF_THICKNESS,
    segments=BELT_MESH_SEGMENTS,
    color=(0.2, 0.2, 0.2),
    roughness=0.8,
    metallic=0.0,
)

# Add kinematic root body for the belt
belt_root_body = builder.add_body(
    xform=wp.transform(p=wp.vec3(0.0, 0.0, 0.0), q=wp.quat_identity()),
    label="conveyor_belt_root",
    is_kinematic=True,
)
builder.add_shape_mesh(belt_root_body, mesh=belt_mesh, cfg=belt_cfg)

# Add revolute joint to rotate the belt
self.belt_joint_idx = builder.add_joint_revolute(
    parent=-1,
    child=belt_root_body,
    axis=wp.vec3(0.0, 0.0, 1.0),
    parent_xform=wp.transform(p=wp.vec3(0.0, 0.0, 0.0), q=wp.quat_identity()),
    child_xform=wp.transform(p=wp.vec3(0.0, 0.0, 0.0), q=wp.quat_identity()),
    label="conveyor_belt_joint",
)
```

Sources: [README.md:109-112]()

### Conveyor Forces Example

The `basic_conveyor_forces` example demonstrates a more advanced conveyor system where tangential forces are applied based on contact normal forces and a velocity field, rather than direct belt friction.

**Diagram: Conveyor Forces Workflow**

```mermaid
graph TD
    A[Simulation Step] --> B{Collision Detection}
    B --> C[Get Contact Forces (Solver Observables)]
    C --> D[Identify Belt-Body Contacts]
    D --> E[Compute Target Velocity Field]
    E --> F[Compute Coulomb-Clamped Tangential Force/Torque]
    F --> G[Apply Forces to Bodies (state_0.body_force)]
    G --> H[Solver Step]
```

Sources: [README.md:109-112]()

## Example: Basic Plotting

The `basic_plotting` example demonstrates how to access and plot per-step simulation diagnostics from solvers like MuJoCo.

### Accessing Solver Diagnostics

The example collects metrics such as solver iteration count, kinetic and potential energy, and active constraint count from the solver data structure.

```python
# Per-step diagnostics
self.log_iterations: list[float] = []
self.log_energy_kinetic: list[float] = []
self.log_energy_potential: list[float] = []
self.log_nefc: list[float] = []

# Max across worlds: worst-case solver cost.
niter_np = d.solver_niter.numpy() if hasattr(d.solver_niter, "numpy") else d.solver_niter
self.log_iterations.append(float(np.max(niter_np)))
```

Sources: [README.md:81-84]()

## Viewer Basics

The `ViewerGL` provides interactive visualization with camera controls, picking, and UI overlays.

### Camera Control

The viewer's camera can be programmatically set using `viewer.set_camera()`.

```python
self.viewer.set_camera(
    pos=wp.vec3(10.0, -1.3, 2.0),
    pitch=0.0,
    yaw=-180.0,
)
if hasattr(self.viewer, "camera"):
    self.viewer.camera.fov = 70.0
```

Sources: [README.md:81-84]()

### DPI Scaling

The `ViewerGL` UI automatically handles DPI scaling for high-resolution displays to ensure widgets and fonts are rendered at appropriate sizes.

Sources: [README.md:81-84]()

## Simulation Loop and State Management

All examples utilize a `simulate()` method that performs substepping and state swapping (double-buffering).

### Double-Buffered Step

The simulation advances from `state_0` to `state_1`. After the step, the references are swapped.

```python
def simulate(self):
    for _ in range(self.sim_substeps):
        self.state_0.clear_forces()
        
        # Detect collisions and update contact cache
        self.collision_pipeline.collide(self.state_0, self.contacts)
        
        # Step solver
        self.solver.step(self.state_0, self.state_1, self.control, self.contacts, self.sim_dt)

        # Swap states for next substep
        self.state_0, self.state_1 = self.state_1, self.state_0
```

Sources: [newton/examples/basic/example_basic_shapes.py:140-150]()

### CUDA Graph Capture

On CUDA devices, the simulation loop can be captured into a CUDA graph using `wp.ScopedCapture()` to eliminate CPU kernel launch overhead.

Sources: [newton/examples/basic/example_basic_shapes.py:134-137]()

## Validation and Testing

Newton provides utilities to validate the state of bodies and particles. The `test_body_state` function in `newton.examples` allows passing a lambda to verify poses or velocities against expected values.

Sources: [newton/tests/test_heightfield.py:21-25]()

---

# Page: Robot Manipulation Examples

# Robot Manipulation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/3741.fixed.md
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/utils/import_mjcf.py
- newton/tests/test_import_mjcf.py

</details>



This page documents Newton's robot manipulation examples, which demonstrate pick-and-place tasks, dexterous manipulation, inverse kinematics for reaching, and contact-rich manipulation scenarios. These examples showcase industrial manipulators (Franka Panda, UR10), dexterous hands (Allegro), and high-fidelity mesh-to-mesh interactions using Signed Distance Fields (SDFs).

## Overview of Manipulation Examples

Newton provides manipulation examples spanning single-arm reaching tasks to multi-object tabletop scenarios. These examples demonstrate model importers (URDF, MJCF, USD), inverse kinematics solvers, and hydroelastic contacts for compliant grasping.

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_ARM["Robot Arm Examples"]
        NL_HAND["Dexterous Hand"]
        NL_ASSEMBLY["Precision Assembly"]
    end

    subgraph "CodeEntitySpace"
        CE_CUBE["example_ik_cube_stacking.py"]
        CE_PANDA["example_robot_panda_hydro.py"]
        CE_ALLEGRO["example_robot_allegro_hand.py"]
        CE_UR10["example_robot_ur10.py"]
        CE_NUT["example_nut_bolt_hydro.py"]
    end

    NL_ARM --> CE_CUBE
    NL_ARM --> CE_PANDA
    NL_ARM --> CE_UR10
    NL_HAND --> CE_ALLEGRO
    NL_ASSEMBLY --> CE_NUT
```

**Sources:** [newton/examples/ik/example_ik_cube_stacking.py:5-13](), [newton/examples/robot/example_robot_panda_hydro.py:5-13](), [newton/examples/contacts/example_nut_bolt_hydro.py:5-11](), [newton/examples/robot/example_robot_allegro_hand.py:5-18]()

## Inverse Kinematics (IK) and Task Planning

Newton's manipulation examples frequently combine high-level task scheduling with low-level IK solvers to achieve complex behaviors.

### Cube Stacking Example
The `example_ik_cube_stacking.py` demonstrates hierarchical task planning for a cube stacking task [newton/examples/ik/example_ik_cube_stacking.py:5-13]().
- **Task Scheduling**: Uses an `enum` `TaskType` to define states: `APPROACH`, `GRASP`, `LIFT`, `RELEASE`, etc. [newton/examples/ik/example_ik_cube_stacking.py:26-36]().
- **State Machine**: The `advance_task_kernel` checks if the current end-effector position error is `< 0.001` meters and rotation error is `< 0.5` degrees before progressing to the next task index [newton/examples/ik/example_ik_cube_stacking.py:157-178]().
- **Interpolation**: The `set_target_pose_kernel` performs SLERP for rotations and linear interpolation for positions to ensure smooth motion between task waypoints [newton/examples/ik/example_ik_cube_stacking.py:122-126]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_TASK["Task Scheduling & Interpolation"]
        NL_IK["Inverse Kinematics Solver"]
    end
    subgraph "CodeEntitySpace"
        CE_STATE["advance_task_kernel"]
        CE_INTERP["set_target_pose_kernel"]
        CE_SOLVER["IKSolver"]
    end
    NL_TASK --> CE_STATE
    NL_TASK --> CE_INTERP
    NL_IK --> CE_SOLVER
```

**Sources:** [newton/examples/ik/example_ik_cube_stacking.py:26-36](), [newton/examples/ik/example_ik_cube_stacking.py:38-132](), [newton/examples/ik/example_ik_cube_stacking.py:134-184]()

## Robot Arm and Hand Examples

Newton provides examples for common robot manipulators, demonstrating their integration and control within the simulation environment.

### Franka Panda Arm
The `example_robot_panda_hydro.py` showcases a Franka Panda arm performing pick-and-place tasks using hydroelastic contacts [newton/examples/robot/example_robot_panda_hydro.py:5-13]().
- **Model Loading**: The Panda arm is loaded from a URDF file using `builder.add_urdf()` [newton/examples/robot/example_robot_panda_hydro.py:99-104]().
- **Hydroelastic Configuration**: The gripper fingers are configured with hydroelastic properties by building SDFs for their meshes and setting `ShapeFlags.HYDROELASTIC` [newton/examples/robot/example_robot_panda_hydro.py:110-130]().
- **IK-based Control**: The example uses inverse kinematics to control the end-effector pose, with the `broadcast_ik_solution_kernel` transferring IK solutions to joint targets [newton/examples/robot/example_robot_panda_hydro.py:46-57]().

### Allegro Hand
The `example_robot_allegro_hand.py` demonstrates dexterous manipulation with an Allegro hand [newton/examples/robot/example_robot_allegro_hand.py:5-18]().
- **Model Loading**: The Allegro hand is loaded from a USD file using `allegro_hand.add_usd()` [newton/examples/robot/example_robot_allegro_hand.py:95-103]().
- **Joint Control**: The `move_hand` kernel animates the finger joints with a sinusoidal trajectory and applies a continuous rotation to the fixed root joint [newton/examples/robot/example_robot_allegro_hand.py:29-60]().
- **Dynamic Model Updates**: The example demonstrates updating the solver about changes in the joint parent transform by calling `self.solver.notify_model_changed(ModelFlags.JOINT_PROPERTIES)` [newton/examples/robot/example_robot_allegro_hand.py:12-13]().

### UR10 Robot
The `example_robot_ur10.py` demonstrates the UR10 robot arm.
- **Model Loading**: The UR10 is loaded from a USD file.
- **Joint Control**: Similar to other robot examples, it configures joint target modes and gains for position control.

**Sources:** [newton/examples/robot/example_robot_panda_hydro.py:46-57](), [newton/examples/robot/example_robot_panda_hydro.py:99-104](), [newton/examples/robot/example_robot_panda_hydro.py:110-130](), [newton/examples/robot/example_robot_allegro_hand.py:5-18](), [newton/examples/robot/example_robot_allegro_hand.py:29-60](), [newton/examples/robot/example_robot_allegro_hand.py:95-103]()

## Hydroelastic Contacts for Manipulation

Newton's hydroelastic contact model is designed for high-fidelity manipulation where force distribution over surfaces is critical for stable grasping and assembly.

### Panda Hydroelastic Pick-and-Place
The `example_robot_panda_hydro.py` demonstrates compliant manipulation using mesh-based SDF hydroelastic contacts [newton/examples/robot/example_robot_panda_hydro.py:5-13]().
- **SDF Building**: The example iterates through finger bodies and builds SDFs for their meshes with `mesh.build_sdf()` to enable hydroelastic queries [newton/examples/robot/example_robot_panda_hydro.py:122-126]().
- **Stiffness Modeling**: Stiffness is defined via `ShapeConfig(kh=1e11)` [newton/examples/robot/example_robot_panda_hydro.py:76-80]().
- **Mesh Approximation**: Non-manipulation shapes are converted to convex hulls to optimize performance, while fingers retain high-resolution hydroelastic meshes [newton/examples/robot/example_robot_panda_hydro.py:131-134]().

### Precision Assembly: Nut and Bolt
The `example_nut_bolt_hydro.py` demonstrates precision threading tasks using hydroelastic contacts [newton/examples/contacts/example_nut_bolt_hydro.py:5-11]().
- **Custom Pressure Laws**: Users can supply a Warp `@wp.func` to define custom pressure-depth relationships, such as the `linear_pressure` function provided in the example [newton/examples/contacts/example_nut_bolt_hydro.py:75-78]().
- **Deterministic Accumulation**: To avoid non-deterministic behavior from GPU thread scheduling, the hydroelastic system can use fixed-point accumulation for per-bin aggregates [newton/_src/geometry/contact_reduction_hydroelastic.py:79-85]().

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        NL_HYDRO["Hydroelastic Grasping"]
        NL_REDUCE["Contact Reduction"]
    end
    subgraph "CodeEntitySpace"
        CE_SDF["mesh.build_sdf"]
        CE_SHAPE["ShapeFlags.HYDROELASTIC"]
        CE_REDUCE["GlobalContactReducer"]
    end
    NL_HYDRO --> CE_SDF
    NL_HYDRO --> CE_SHAPE
    NL_REDUCE --> CE_REDUCE
```

**Sources:** [newton/examples/robot/example_robot_panda_hydro.py:71-85](), [newton/examples/contacts/example_nut_bolt_hydro.py:75-78](), [newton/_src/geometry/sdf_hydroelastic.py:4-28](), [newton/_src/geometry/contact_reduction_hydroelastic.py:4-23]()

## Global Contact Reduction

For complex manipulation scenes, Newton uses a global hashtable-based contact reduction system to manage the high volume of contacts generated by SDF-SDF and hydroelastic pairs.

- **Spatial Extreme Slots**: Builds a support polygon boundary for stable stacking [newton/_src/geometry/contact_reduction_global.py:24-26]().
- **Per-Bin Max-Depth**: Tracks the deepest contact per normal direction, critical for gear-like interactions and threading [newton/_src/geometry/contact_reduction_global.py:28-31]().
- **Voxel-Based Depth**: Tracks deepest contacts per mesh-local voxel region to prevent sudden contact jumps [newton/_src/geometry/contact_reduction_global.py:33-36]().
- **Implementation**: Uses `hashtable_find_or_insert` with atomic operations to select winning contacts across the entire GPU [newton/_src/geometry/contact_reduction_global.py:59-63]().

**Sources:** [newton/_src/geometry/contact_reduction_global.py:4-51](), [newton/_src/geometry/contact_reduction_hydroelastic.py:4-23]()

---

# Page: Robot Locomotion Examples

# Robot Locomotion Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- docs/concepts/actuators.rst
- docs/guide/installation.rst
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/utils/import_usd.py
- newton/tests/test_actuators.py

</details>



This page documents Newton's locomotion examples, which demonstrate legged robots performing standing, balancing, and walking behaviors. These examples showcase simulation of quadrupeds (ANYmal C/D, Go2) and humanoids (H1, G1, generic humanoid) using policy-based control, multi-physics coupling, and terrain interaction.

---

## 1. Overview of Locomotion Examples

Newton provides several locomotion examples that utilize `SolverMuJoCo` for high-performance physics and support multi-world batch simulation for reinforcement learning workflows.

| Example | Robot Type | Behavior | Policy Source | Command |
|---------|-----------|----------|---------------|---------|
| `robot_anymal_d` | Quadruped | Standing/Settling | None | `python -m newton.examples robot_anymal_d` |
| `robot_anymal_c_walk` | Quadruped | Walking | PhysX RL (ONNX) | `python -m newton.examples robot_anymal_c_walk` |
| `robot_h1` | Humanoid | Standing/Settling | None | `python -m newton.examples robot_h1` |
| `robot_g1` | Humanoid | Standing/Settling | None | `python -m newton.examples robot_g1` |
| `robot_policy` | Multiple | Keyboard Control | IsaacLab RL (ONNX) | `python -m newton.examples robot_policy --robot g1_29dof` |
| `selection_articulations`| Mixed | Batch Control | Random | `python -m newton.examples selection_articulations` |
| `mpm_anymal` | Quadruped | Sand Locomotion | PhysX RL + MPM | `python -m newton.examples mpm_anymal` |

Sources: [newton/examples/robot/example_robot_anymal_d.py:9-11](), [newton/examples/robot/example_robot_anymal_c_walk.py:7-10](), [newton/examples/robot/example_robot_h1.py:7-10](), [newton/examples/robot/example_robot_g1.py:7-10](), [newton/examples/robot/example_robot_policy.py:7-13](), [newton/examples/selection/example_selection_articulations.py:7-12](), [newton/examples/mpm/example_mpm_anymal.py:7-11]()

---

## 2. Example Architecture & System-to-Code Mapping

The locomotion system bridges high-level RL policies with low-level physics simulation through a structured data flow. Policies are loaded via Newton's Warp-backed `OnnxRuntime`, eliminating dependencies on heavy frameworks like PyTorch during simulation execution.

### Locomotion System Architecture

```mermaid
graph TB
    subgraph "AssetLoading"
        ASSET_DL["newton.utils.download_asset()"]
        BUILD_USD["ModelBuilder.add_usd()"]
        BUILD_URDF["ModelBuilder.add_urdf()"]
    end
    
    subgraph "ModelConstruction"
        MB["newton.ModelBuilder"]
        MJ_ATTR["SolverMuJoCo.register_custom_attributes()"]
        KAMINO_ATTR["SolverKamino.register_custom_attributes()"]
        REPLICATE["ModelBuilder.replicate()"]
    end
    
    subgraph "ControlAndPolicy"
        ONNX_RT["warp_nn.runtime.OnnxRuntime"]
        OBS_KERN["_compute_obs_kernel"]
        TARGET_KERN["_build_joint_target_q_kernel"]
        CTRL["newton.Control"]
    end
    
    subgraph "SimulationCore"
        SOLVER_MJ["newton.solvers.SolverMuJoCo"]
        SOLVER_KAMINO["newton.solvers.SolverKamino"]
        STATE["newton.State"]
        STEP["Solver.step()"]
    end

    ASSET_DL --> BUILD_USD
    ASSET_DL --> BUILD_URDF
    BUILD_USD --> MB
    BUILD_URDF --> MB
    MJ_ATTR --> MB
    KAMINO_ATTR --> MB
    MB --> REPLICATE
    REPLICATE --> SOLVER_MJ
    REPLICATE --> SOLVER_KAMINO
    
    ONNX_RT --> CTRL
    STATE --> OBS_KERN
    OBS_KERN --> ONNX_RT
    TARGET_KERN --> CTRL
    CTRL --> STEP
    STEP --> STATE
```
Sources: [newton/examples/robot/example_robot_anymal_c_walk.py:188-191](), [newton/examples/robot/example_robot_policy.py:133-138](), [newton/examples/robot/example_robot_anymal_d.py:36-53](), [newton/examples/robot/example_robot_h1.py:37-51](), [newton/examples/robot/example_robot_anymal_c_walk.py:27-83](), [newton/examples/robot/example_robot_allegro_hand.py:86-87](), [newton/examples/robot/example_robot_h1.py:41-42](), [newton/examples/robot/example_robot_g1.py:37-38]()

---

## 3. Standing and Settling Examples

These examples demonstrate robots reaching equilibrium under gravity. They verify physical constants (stiffness, damping, friction, joint limits) before deploying active RL policies.

### Implementation Patterns
1. **Asset Loading**: Robots are imported from USD or URDF using `ModelBuilder` [newton/examples/robot/example_robot_anymal_d.py:48-53]().
2. **Mesh Approximation**: Complex visual and collision meshes are simplified using `approximate_meshes("bounding_box")` to accelerate narrowphase collision detection for humanoids like H1 and G1 [newton/examples/robot/example_robot_h1.py:58-59]().
3. **Solver Tuning**: `SolverMuJoCo` is instantiated with explicit capacity bounds such as `njmax` and `nconmax` [newton/examples/robot/example_robot_h1.py:106-108]().
4. **Validation**: Test utilities like `newton.examples.test_body_state` ensure the robot settles stably without interpenetrating the ground plane [newton/tests/test_anymal_reset.py:53-55]().

Sources: [newton/examples/robot/example_robot_anymal_d.py:74-83](), [newton/examples/robot/example_robot_h1.py:52-54](), [newton/examples/robot/example_robot_g1.py:69-82](), [newton/examples/robot/example_robot_h1.py:58-59](), [newton/examples/robot/example_robot_h1.py:106-108](), [newton/tests/test_anymal_reset.py:53-55]()

---

## 4. Walking with Policy: ANYmal C Walk

The ANYmal C walk example illustrates executing a pre-trained reinforcement learning policy inside Newton using an ONNX runtime.

### Observation Computation Flow
The policy expects a normalized observation vector combining body orientation, linear velocity, angular velocity, joint positions, and previous actions. The custom Warp kernel `_compute_obs_kernel` generates these inputs entirely on-device [newton/examples/robot/example_robot_anymal_c_walk.py:45-83]().

### Policy Data Flow Sequence

```mermaid
sequenceDiagram
    participant S as newton.State
    participant K as _compute_obs_kernel
    participant P as OnnxRuntime
    participant C as newton.Control

    S->>K: joint_q, joint_qd, gravity_w
    Note over K: wp.quat_rotate_inv() to Body Frame
    Note over K: Reorder Joints (lab_to_mujoco_idx)
    K->>P: obs (wp.array2d)
    P->>C: actions (wp.array2d)
    Note over C: _build_joint_target_q_kernel reordering
```
Sources: [newton/examples/robot/example_robot_anymal_c_walk.py:23-24](), [newton/examples/robot/example_robot_anymal_c_walk.py:45-83](), [newton/examples/robot/example_robot_anymal_c_walk.py:27-43]()

---

## 5. Multi-Physics Coupling (MPM Granular Interaction)

The `mpm_anymal` example extends quadruped locomotion by introducing two-way coupling with granular terrain (sand) via `SolverImplicitMPM` [newton/examples/mpm/example_mpm_anymal.py:146-151]().

- **Selective Collision Filtering**: To maintain high performance, collision detection is restricted specifically to the robot's lower limbs (shanks and feet) [newton/examples/mpm/example_mpm_anymal.py:73-77]().
- **Dual Solver Architecture**: `SolverMuJoCo` computes articulated rigid body dynamics, while `SolverImplicitMPM` solves particle-based continuum mechanics [newton/examples/mpm/example_mpm_anymal.py:146-151]().
- **Force Feedback**: Interaction forces computed from particle deformation are fed back to rigid bodies using `compute_body_forces` [newton/examples/mpm/example_mpm_twoway_coupling.py:187-205]().

Sources: [newton/examples/mpm/example_mpm_anymal.py:7-11](), [newton/examples/mpm/example_mpm_anymal.py:146-151](), [newton/examples/mpm/example_mpm_anymal.py:73-77]()

---

## 6. Batch Control with ArticulationView

Newton provides the `ArticulationView` interface to manage batched multi-world simulations for reinforcement learning and domain randomization.

### Key Capabilities
- **Batch State Access**: Retrieve or update generalized coordinates (`joint_q`, `joint_qd`) and forces across parallel simulation worlds in a single batched call [newton/examples/selection/example_selection_articulations.py:153-162]().
- **Runtime Domain Randomization**: Modify friction coefficients (`mu`) and link inertias dynamically [newton/examples/selection/example_selection_materials.py:43-52]().
- **Selective Resets**: Use boolean selection masks to reset individual simulation environments that have failed or terminated [newton/examples/selection/example_selection_articulations.py:43-63]().

### ArticulationView Entity Mapping

| Code Entity | Purpose | File Reference |
|-------------|---------|----------------|
| `ArticulationView` | High-level batch manager | [newton/selection/__init__.py:8]() |
| `get_attribute()` | Batch read from State/Model | [newton/examples/selection/example_selection_articulations.py:166]() |
| `set_attribute()` | Batch write to State/Control | [newton/examples/selection/example_selection_cartpole.py:112]() |
| `get_root_transforms()` | Access base poses for all worlds | [newton/examples/selection/example_selection_articulations.py:163]() |

Sources: [newton/examples/selection/example_selection_articulations.py:137-162](), [newton/examples/selection/example_selection_materials.py:103-138](), [newton/examples/selection/example_selection_articulations.py:163](), [newton/examples/selection/example_selection_articulations.py:166](), [newton/examples/selection/example_selection_cartpole.py:112]()

---

## 7. Multi-Robot Policy & Keyboard Control

The `robot_policy` example provides a unified execution harness supporting multiple robot architectures (G1, Go2, ANYmal) with interactive keyboard velocity steering.

### Implementation Details
- **RobotConfig Registry**: A structured dataclass pairing robot identifiers with corresponding USD assets and policy checkpoints [newton/examples/robot/example_robot_policy.py:36-43]().
- **Graph-Capturable Inference**: Inference runs via `warp_nn.runtime.OnnxRuntime` inside `wp.ScopedCapture` blocks, reducing CPU dispatch overhead [newton/examples/robot/example_robot_policy.py:87-124]().
- **Interactive Commands**: Keyboard inputs map directly to linear and angular velocity commands fed into the active policy:
  - `i` / `k`: Forward / Backward velocity.
  - `j` / `l`: Lateral velocity.
  - `u` / `o`: Yaw rate steering.

Sources: [newton/examples/robot/example_robot_policy.py:46-71](), [newton/examples/robot/example_robot_policy.py:133-168](), [newton/examples/robot/example_robot_policy.py:74-113]()

---

# Page: Cloth and Soft Body Examples

# Cloth and Soft Body Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+style3d-config-2f9a64c8.added.md
- changelog/+style3d-config-2f9a64c8.deprecated.md
- changelog/+style3d-config-2f9a64c8.fixed.md
- changelog/5022.added.md
- docs/solvers/vbd.rst
- newton/_src/solvers/vbd/solver_vbd.py
- newton/examples/cloth/example_cloth_h1.py
- newton/examples/cloth/example_cloth_hanging.py
- newton/examples/cloth/example_cloth_style3d.py
- newton/tests/test_solver_style3d.py
- newton/tests/test_solver_vbd.py

</details>



## Purpose and Scope

This page documents the cloth and soft body simulation examples available in Newton, demonstrating the capabilities of position-based (`SolverXPBD`), velocity-based (`SolverVBD`), and projective dynamics (`SolverStyle3D`) solvers for deformable materials [newton/examples/cloth/example_cloth_hanging.py:44-52](). These examples showcase various cloth behaviors including stretching, bending, self-collision, complex robot-cloth interaction, and volumetric soft body simulation.

For detailed information about the solver implementations, see XPBD and VBD Solvers and Style3D Cloth Solver. For information about programmatic model construction using `ModelBuilder`, see Creating Models Programmatically.

Sources: `newton/examples/cloth/example_cloth_hanging.py:16-20]`, `newton/examples/cloth/example_cloth_franka.py:1-18]`, `newton/examples/cloth/example_cloth_h1.py:1-15]`

---

## Cloth and Soft Body Simulation Architecture

Newton represents deformable materials as particle-based systems. Cloth is modeled as triangle meshes where particles reside at vertices, while volumetric soft bodies are modeled using tetrahedral (tet) meshes.

### System Mapping

The following diagram maps high-level simulation concepts to specific Python classes and functions in the codebase.

Title: "Deformable Simulation Entity Mapping"
```mermaid
graph TB
    subgraph "Model Construction"
        MB["ModelBuilder"]
        AddClothMesh["add_cloth_mesh()"]
        AddSoftMesh["add_soft_mesh()"]
        AddClothGrid["add_cloth_grid()"]
    end

    subgraph "Simulation State"
        State["State"]
        ParticleQ["particle_q: wp.array[wp.vec3]"]
        ParticleQd["particle_qd: wp.array[wp.vec3]"]
        ParticleFlags["particle_flags: wp.uint32"]
    end

    subgraph "Solvers and Pipeline"
        SolverVBD["SolverVBD"]
        SolverStyle3D["SolverStyle3D"]
        SolverXPBD["SolverXPBD"]
        CollisionPipeline["CollisionPipeline"]
    end

    MB --> AddClothMesh
    MB --> AddSoftMesh
    MB --> AddClothGrid
    AddClothMesh --> State
    AddSoftMesh --> State
    AddClothGrid --> State
    State --> SolverVBD
    State --> SolverStyle3D
    State --> SolverXPBD
    CollisionPipeline --> SolverVBD
```

Sources: `newton/examples/cloth/example_cloth_hanging.py:67-115]`, `newton/examples/cloth/example_cloth_style3d.py:60-74]`, `newton/tests/test_solver_style3d.py:53-72]`

---

## Cloth Examples

### Robot-Cloth Interaction (Franka and H1)

These examples demonstrate two-way coupling between articulated robots and cloth:

- **Franka Panda arm (`example_cloth_franka.py`)**: Uses `SolverVBD` for a T-shirt. The simulation runs in centimeter scale (100x) for better numerical behavior of the VBD solver, then uses `viz_scale` to convert back to meters for visualization.
- **H1 Humanoid (`example_cloth_h1.py`)**: Uses `SolverStyle3D` for a jacket. It demonstrates feeding interpolated robot kinematics from an `ik.IKSolver` into the cloth collision pipeline [newton/examples/cloth/example_cloth_h1.py:7-11]().

Sources: `newton/examples/cloth/example_cloth_franka.py:7-15]`, `newton/examples/cloth/example_cloth_h1.py:163-176]`

### Projective Dynamics (Style3D)

`example_cloth_style3d.py` demonstrates the high-performance projective dynamics solver optimized for garments, utilizing the `SolverStyle3D.Config` configuration interface [changelog/+style3d-config-2f9a64c8.added.md:1-4]().

**Key Features:**
- **Anisotropic Stiffness**: Separate stiffness values for warp and weft directions via `tri_aniso_ke` and `edge_aniso_ke` [newton/examples/cloth/example_cloth_style3d.py:81-82]().
- **UV Space Rest States**: Uses `panel_verts` (UV coordinates) to define the rest configuration of the cloth, allowing for realistic draping of complex patterns [newton/examples/cloth/example_cloth_style3d.py:74-76]().

Sources: `newton/examples/cloth/example_cloth_style3d.py:59-83]`, `newton/examples/cloth/example_cloth_h1.py:81-95]`, `changelog/+style3d-config-2f9a64c8.added.md:1-4]`

### Advanced Cloth Mechanics
- **Twisting (`example_cloth_twist.py`)**: Shows a cloth mesh being twisted by rotating boundary particles marked as inactive via `ParticleFlags.ACTIVE`. This tests `SolverVBD` handling of extreme self-contact and folding.
- **Rollers (`example_cloth_rollers.py`)**: A rolled cloth mesh that unrolls as the inner seam rotates using custom rotation kernels.
- **Poker Cards (`example_cloth_poker_cards.py`)**: Simulates 52 cards using high bending stiffness (`edge_ke = 1.0e2`) to maintain rigid shapes while allowing natural stacking and interaction.
- **Bending (`example_cloth_bending.py`)**: Demonstrates a curved cloth mesh maintaining its shape under gravity due to bending stiffness parameters `edge_ke` and `edge_kd`.

Sources: `newton/examples/cloth/example_cloth_hanging.py:16-20]`, `newton/tests/test_solver_style3d.py:82-163]`

---

## Soft Body and Multiphysics Examples

Newton supports volumetric soft bodies using tetrahedral meshes and the Stable Neo-Hookean material model.

### Volumetric Soft Bodies
- **Neo-Hookean Model**: Implemented via functions like `evaluate_volumetric_neo_hookean_force_and_hessian`, computing forces based on Lamé parameters ($\mu$, $\lambda$) [newton/tests/test_solver_vbd.py:34]().
- **Stacking and Interaction**: Demonstrates multiphysics coupling between different deformable types and rigid constraints using `SolverVBD`.

Sources: `newton/tests/test_solver_vbd.py:28-38]`, `newton/_src/solvers/vbd/solver_vbd.py:167-183]`

---

## Solver Comparison and Configuration

`example_cloth_hanging.py` allows for direct comparison of different solvers on a standard hanging grid.

| Solver | Characteristics | Typical Substeps | File Reference |
| :--- | :--- | :--- | :--- |
| `SolverVBD` | Velocity-based, highly stable for self-collision | 10 | [newton/examples/cloth/example_cloth_hanging.py:49]() |
| `SolverXPBD` | Position-based, fast and versatile | 10 | [newton/examples/cloth/example_cloth_hanging.py:49]() |
| `SolverStyle3D` | Projective dynamics, optimized for garments | 2 | [newton/examples/cloth/example_cloth_hanging.py:46-47]() |
| `SolverSemiImplicit` | Force-based, requires small timesteps | 32 | [newton/examples/cloth/example_cloth_hanging.py:45]() |

Sources: `newton/examples/cloth/example_cloth_hanging.py:44-52]`, `newton/examples/cloth/example_cloth_hanging.py:119-148]`

---

## Self-Collision and Contact Parameters

Deformable contact is configured via `Model` parameters and solver-specific flags:

Title: "Contact Configuration and Data Flow"
```mermaid
graph LR
    subgraph "Contact Configuration"
        Model["Model"]
        Ke["soft_contact_ke"]
        Kd["soft_contact_kd"]
        Mu["soft_contact_mu"]
    end

    subgraph "Execution Pipeline"
        CollPipe["CollisionPipeline.collide()"]
        SolverVBD["SolverVBD.step()"]
        SolverStyle3D["SolverStyle3D.step()"]
        Contacts["Contacts"]
    end

    Model --> Ke
    Model --> Kd
    Model --> Mu
    Ke --> SolverVBD
    Kd --> SolverVBD
    Mu --> CollPipe
    CollPipe --> Contacts
    Contacts --> SolverVBD
    Contacts --> SolverStyle3D
```

**Key Parameters:**
- **Self-Collision**: Enabled in `SolverVBD` via `particle_enable_self_contact=True` with specified `particle_self_contact_margin` and `particle_self_contact_gap` [newton/examples/cloth/example_cloth_hanging.py:144-147]().
- **Soft Contact Stiffness**: Controlled by `model.soft_contact_ke` and `model.soft_contact_kd` for both particle-particle and particle-shape interactions [newton/examples/cloth/example_cloth_hanging.py:124-126](), [newton/examples/cloth/example_cloth_style3d.py:126-128]().
- **Solver Configuration**: `SolverStyle3D` options are grouped under `SolverStyle3D.Config` [changelog/+style3d-config-2f9a64c8.added.md:1-4]().

Sources: `newton/examples/cloth/example_cloth_hanging.py:124-147]`, `newton/examples/cloth/example_cloth_style3d.py:125-134]`, `changelog/+style3d-config-2f9a64c8.added.md:1-4]`

---

# Page: MPM Granular Material Examples

# MPM Granular Material Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/4711.added.1.md
- changelog/4711.added.md
- newton/_src/solvers/implicit_mpm/implicit_mpm_model.py
- newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py
- newton/_src/solvers/implicit_mpm/rasterized_collisions.py
- newton/tests/test_implicit_mpm.py

</details>



This page documents example applications demonstrating the Material Point Method (MPM) solver (`SolverImplicitMPM`) for simulating granular materials, soft matter, and their interaction with rigid bodies. These examples showcase sand, snow, mud, and other deformable materials with realistic constitutive behavior including plasticity, friction, and cohesion.

For technical details about the `SolverImplicitMPM` implementation, see [Implicit MPM Solver](#2.3.4).

## Overview

Newton includes several MPM example applications that progressively demonstrate solver capabilities:

| Example | File | Key Features |
|---------|------|--------------|
| Basic Granular | `example_mpm_granular.py` | Sand collapse with static colliders (cube, wedge, concave) |
| Robot Locomotion | `example_mpm_anymal.py` | ANYmal C walking on sand with policy control |
| Two-Way Coupling | `example_mpm_twoway_coupling.py` | Rigid bodies interacting with deformable sand bed |
| Multi-Material | `example_mpm_multi_material.py` | Sand, snow, and mud with distinct rheologies in one scene |
| Grain Rendering | `example_mpm_grain_rendering.py` | High-resolution sub-particle visualization |

All examples follow a common structure: register custom attributes via `SolverImplicitMPM.register_custom_attributes()`, emit particles using `ModelBuilder.add_particle_grid()`, configure solver options, and step through simulation with optional CUDA graph capture for performance.

Sources: [newton/examples/mpm/example_mpm_granular.py:16-126](), [newton/examples/mpm/example_mpm_twoway_coupling.py:88-181](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:47-61]()

## Common Example Structure

```mermaid
graph TB
    subgraph "InitializationPhase"
        Register["SolverImplicitMPM.register_custom_attributes()"]
        EmitParticles["ModelBuilder.add_particle_grid()"]
        AddColliders["ModelBuilder.add_shape_*"]
        Finalize["ModelBuilder.finalize()"]
        
        Register --> EmitParticles
        EmitParticles --> AddColliders
        AddColliders --> Finalize
    end
    
    subgraph "SolverSetup"
        Options["SolverImplicitMPM.Config()"]
        CreateSolver["SolverImplicitMPM()"]
        SetupCollider["SolverImplicitMPM.setup_collider()"]
        
        Finalize --> Options
        Options --> CreateSolver
        CreateSolver --> SetupCollider
    end
    
    subgraph "SimulationLoop"
        Step["SolverImplicitMPM.step()"]
        Project["SolverImplicitMPM.project_outside()"]
        Swap["State Swap"]
        
        SetupCollider --> Step
        Step --> Project
        Project --> Swap
        Swap --> Step
    end
    
    subgraph "CustomAttributes"
        YoungModulus["mpm:young_modulus"]
        Friction["mpm:friction"]
        YieldPressure["mpm:yield_pressure"]
        Hardening["mpm:hardening"]
    end
    
    Register -.registers.-> YoungModulus
    Register -.registers.-> Friction
    Register -.registers.-> YieldPressure
    Register -.registers.-> Hardening
```

**Diagram: MPM Example Initialization and Simulation Flow**

All MPM examples must call `SolverImplicitMPM.register_custom_attributes()` before adding particles to register per-particle material properties in the `model.mpm` namespace [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:47-61](). Particles are emitted using `ModelBuilder.add_particle_grid()` with optional custom material attributes [newton/tests/test_implicit_mpm.py:58-60](). The solver is created with a `SolverImplicitMPM.Config` instance that controls grid resolution, iteration limits, and numerical schemes [newton/examples/mpm/example_mpm_granular.py:47-48]().

Sources: [newton/examples/mpm/example_mpm_granular.py:28-48](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:47-61](), [newton/tests/test_implicit_mpm.py:58-60]()

## Example: Basic Granular Material

The `example_mpm_granular.py` demonstrates sand collapsing onto various obstacle geometries. The example accepts extensive command-line configuration for both material rheology and solver numerics [newton/examples/mpm/example_mpm_granular.py:16-116]().

```mermaid
graph LR
    subgraph "CodeEntities"
        Main["Example.__init__()"]
        EmitFunc["Example.emit_particles()"]
        SimFunc["Example.simulate()"]
        
        Main --> EmitFunc
        Main --> SimFunc
    end
    
    subgraph "SceneConfiguration"
        Particles["Particle Grid<br/>emit_lo to emit_hi"]
        Collider["Collider Geometry<br/>cube/wedge/concave"]
        GroundPlane["Ground Plane<br/>mu=0.5"]
        
        EmitFunc --> Particles
        Main --> Collider
        Main --> GroundPlane
    end
    
    subgraph "MaterialParameters"
        YM["mpm:young_modulus"]
        Nu["mpm:poisson_ratio"]
        Mu["mpm:friction"]
        YP["mpm:yield_pressure"]
        TYR["mpm:tensile_yield_ratio"]
        
        YM -.assigned.-> ModelMPM["model.mpm.*"]
        Nu -.assigned.-> ModelMPM
        Mu -.assigned.-> ModelMPM
        YP -.assigned.-> ModelMPM
        TYR -.assigned.-> ModelMPM
    end
    
    subgraph "SolverOptions"
        VoxelSize["voxel_size"]
        GridType["grid_type"]
        MaxIter["max_iterations"]
        Tolerance["tolerance"]
        
        VoxelSize -.assigned.-> MPMConfig["SolverImplicitMPM.Config"]
        GridType -.assigned.-> MPMConfig
        MaxIter -.assigned.-> MPMConfig
        Tolerance -.assigned.-> MPMConfig
    end
```

**Diagram: Basic Granular Example Structure and Code Mapping**

### Particle Emission

Particles are emitted in a 3D grid pattern. The `particles_per_cell` parameter determines spatial resolution relative to `voxel_size`. Particles are jittered randomly within their cell to avoid grid artifacts.

```python
@staticmethod
def emit_particles(builder: newton.ModelBuilder, args):
    density = args.density
    voxel_size = args.voxel_size
    
    particles_per_cell = 3
    particle_lo = np.array(args.emit_lo)
    particle_hi = np.array(args.emit_hi)
    # ... calculates mass and radius ...
    builder.add_particle_grid(
        pos=wp.vec3(particle_lo),
        # ...
        cell_x=cell_size[0],
        cell_y=cell_size[1],
        cell_z=cell_size[2],
        mass=mass,
        jitter=2.0 * radius,
        radius_mean=radius,
    )
```

Sources: [newton/examples/mpm/example_mpm_granular.py:194-219](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:187-198]()

### Simulation Loop with Graph Capture

When using `grid_type="fixed"`, the MPM solver operates on a statically allocated grid, enabling CUDA graph capture for zero-overhead kernel launches [newton/examples/mpm/example_mpm_granular.py:129-135](). The `project_outside()` call handles particle-collider penetration resolution using Coulomb friction [newton/examples/mpm/example_mpm_granular.py:140](), leveraging functions defined in `rasterized_collisions.py` [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:13-18]().

```python
def capture(self):
    self.graph = None
    if wp.get_device().is_cuda and self.solver.grid_type == "fixed":
        # ... check substeps ...
        with wp.ScopedCapture() as capture:
            self.simulate()
        self.graph = capture.graph

def simulate(self):
    for _ in range(self.sim_substeps):
        self.solver.step(self.state_0, self.state_1, None, None, self.sim_dt)
        self.solver.project_outside(self.state_1, self.state_1, self.sim_dt)
        self.state_0, self.state_1 = self.state_1, self.state_0
```

Sources: [newton/examples/mpm/example_mpm_granular.py:127-142](), [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:13-18]()

## Example: Robot Locomotion on Sand

The `example_mpm_anymal.py` couples a quadruped robot with an MPM sand simulation. The robot uses `SolverMuJoCo` while sand uses `SolverImplicitMPM`.

```mermaid
graph TB
    subgraph "ANYmalExampleStructure"
        ANYmalExample["Example class"]
        ImportURDF["builder.add_urdf()"]
        EmitSand["_spawn_particles()"]
        PolicyLoad["OnnxRuntime inference"]
        
        ANYmalExample --> ImportURDF
        ANYmalExample --> EmitSand
        ANYmalExample --> PolicyLoad
    end
    
    subgraph "DualSolverArchitecture"
        MuJoCoSolver["SolverMuJoCo"]
        MPMSolver["SolverImplicitMPM"]
        
        MuJoCoSolver -.simulates.-> Robot["ANYmal C Robot"]
        MPMSolver -.simulates.-> Sand["Sand Particles"]
    end
    
    subgraph "CollisionConfiguration"
        DisableNonShank["Disable COLLIDE_PARTICLES<br/>for non-shank bodies"]
        SetupCollider["Collider.setup_collider()"]
        
        DisableNonShank --> SetupCollider
    end
```

**Diagram: ANYmal-Sand Coupling Architecture**

### Selective Collision Filtering

Only the robot's shank (lower leg) bodies collide with sand particles. This reduces computational cost by limiting particle-shape queries to bodies that actually contact the ground.

```python
for body in range(builder.body_count):
    if "SHANK" not in builder.body_label[body]:
        for shape in builder.body_shapes[body]:
            builder.shape_flags[shape] = builder.shape_flags[shape] & ~newton.ShapeFlags.COLLIDE_PARTICLES
```

Sources: [newton/examples/mpm/example_mpm_anymal.py:73-77](), [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:58-116]()

### Dual Time Stepping

The robot steps multiple times per frame, while sand steps once at `frame_dt`. This exploits different stability requirements: rigid body dynamics benefits from smaller timesteps, while MPM's implicit formulation is stable at larger timesteps.

```python
def simulate_robot(self):
    for _ in range(self.sim_substeps):
        self.state_0.clear_forces()
        self.solver.step(self.state_0, self.state_1, self.control, contacts=None, dt=self.sim_dt)
        self.state_0, self.state_1 = self.state_1, self.state_0

def simulate_sand(self):
    # sand step (in-place on frame dt)
    self.mpm_solver.step(self.state_0, self.state_0, contacts=None, control=None, dt=self.frame_dt)
```

Sources: [newton/examples/mpm/example_mpm_anymal.py:237-247]()

## Example: Two-Way Coupling

The `example_mpm_twoway_coupling.py` demonstrates bidirectional force exchange between rigid bodies and deformable sand. External per-particle forces (`State.particle_f`) are supported natively by `SolverImplicitMPM` [changelog/4711.added.md:1](), and per-shape/per-face collider materials manage friction and adhesion [changelog/4711.added.1.md:1-4]().

```mermaid
graph TB
    subgraph "CouplingDataFlow"
        ColliderSetup["SolverImplicitMPM.setup_collider()"]
        CollectImpulses["collect_collider_impulses()"]
        ComputeForces["compute_body_forces() kernel"]
        SubtractForces["subtract_body_force() kernel"]
        
        ColliderSetup -.reads.-> RigidModel["Model (Rigid Bodies)"]
        MPMSolver["SolverImplicitMPM"] -.outputs.-> CollectImpulses
        CollectImpulses --> ComputeForces
        ComputeForces -.applies to.-> BodyF["state_0.body_f"]
        BodyF --> SubtractForces
    end
```

**Diagram: Two-Way Coupling Data Flow**

### Impulse Collection and Force Conversion

After each MPM step, nodal impulses are collected and converted to body forces [newton/examples/mpm/example_mpm_twoway_coupling.py:168](). Impulses from multiple grid nodes are accumulated atomically per body, computing both forces and torques about the body center of mass [newton/examples/mpm/example_mpm_twoway_coupling.py:25-56]().

```python
@wp.kernel
def compute_body_forces(
    dt: float,
    collider_ids: wp.array[int],
    collider_impulses: wp.array[wp.vec3],
    collider_impulse_pos: wp.array[wp.vec3],
    body_ids: wp.array[int],
    body_q: wp.array[wp.transform],
    body_com: wp.array[wp.vec3],
    body_f: wp.array[wp.spatial_vector],
):
    # ... calculates f_world = collider_impulses[i] / dt ...
    # ... calculates torque r x f_world ...
    wp.atomic_add(body_f, body_index, wp.spatial_vector(f_world, wp.cross(r, f_world)))
```

Sources: [newton/examples/mpm/example_mpm_twoway_coupling.py:25-56](), [changelog/4711.added.md:1]()

### Velocity Correction for Complementarity

Before each MPM step, previously applied sand forces are subtracted from body velocities to allow the MPM solver to compute total impulses required for frictional contact boundary conditions [newton/examples/mpm/example_mpm_twoway_coupling.py:58-87]().

```python
@wp.kernel
def subtract_body_force(
    dt: float,
    body_q: wp.array[wp.transform],
    body_qd: wp.array[wp.spatial_vector],
    body_f: wp.array[wp.spatial_vector],
    body_inv_inertia: wp.array[wp.mat33],
    body_inv_mass: wp.array[float],
    body_q_res: wp.array[wp.transform],
    body_qd_res: wp.array[wp.spatial_vector],
):
    # Remove previously applied force
    f = body_f[body_id]
    delta_v = dt * body_inv_mass[body_id] * wp.spatial_top(f)
    # ...
    body_qd_res[body_id] = body_qd[body_id] - wp.spatial_vector(delta_v, delta_w)
```

Sources: [newton/examples/mpm/example_mpm_twoway_coupling.py:58-87]()

## Example: High-Resolution Grain Rendering

The `example_mpm_grain_rendering.py` demonstrates sub-particle visualization by spawning multiple "grains" per simulation particle [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:40-61](). Grains passively follow particle motion with affine (APIC) and grid-based (PIC) advection [newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py:107-120]().

```mermaid
graph TB
    subgraph "GrainRenderingPipeline"
        InitGrains["sample_render_grains()<br/>Initialize per-particle grains"]
        UpdateFrames["update_particle_frames()<br/>Track deformation gradient"]
        AdvectGrains["update_render_grains()<br/>APIC + PIC advection"]
        ProjectGrains["Project grains to ellipsoid"]
        
        InitGrains --> UpdateFrames
        UpdateFrames --> AdvectGrains
        AdvectGrains --> ProjectGrains
    end
```

**Diagram: Grain Rendering Pipeline**

### Grain Advection and Projection

Grains are advanced by composing two motions: a particle-local affine update using the velocity gradient, and a grid-based interpolation from the velocity field [newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py:176-195]().

```python
def update_render_grains(
    state_prev: newton.State,
    state: newton.State,
    grains: wp.array,
    particle_radius: wp.array,
    dt: float,
    # ...
):
    # 1. APIC-like advection from particle velocity gradient
    wp.launch(advect_grains_from_particles, ...)
    
    # 2. PIC advection from grid velocity field
    fem.interpolate(advect_grains, ...)
    
    # 3. Project grains back to ellipsoidal particle boundary
    wp.launch(project_grains, ...)
```

Sources: [newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py:176-195](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:40-61]()

## Material Parameter Reference

All MPM examples use custom attributes registered in the `model.mpm` namespace. Parameters are either scalar (applied uniformly) or per-particle arrays managed by `ImplicitMPMModel` [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:47-61]() and tested via `test_implicit_mpm.py` [newton/tests/test_implicit_mpm.py:142-175]().

### Custom Attribute Registration

```python
@staticmethod
def register_custom_attributes(builder: newton.ModelBuilder):
    # Elastic parameters
    builder.register_particle_custom_attributes("mpm:young_modulus", default=1.0e15)
    builder.register_particle_custom_attributes("mpm:poisson_ratio", default=0.3)
    # Plastic parameters
    builder.register_particle_custom_attributes("mpm:friction", default=0.68)
    builder.register_particle_custom_attributes("mpm:yield_pressure", default=1.0e12)
    # Collider specific attributes
    builder.register_shape_custom_attributes("mpm:collider_adhesion", default=0.0)
    builder.register_shape_custom_attributes("mpm:collider_projection_threshold", default=0.01)
```

Sources: [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:47-61](), [newton/tests/test_implicit_mpm.py:142-175](), [changelog/4711.added.1.md:1-4]()

---

# Page: Sensor and Perception Examples

# Sensor and Perception Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deformable-visual-cleanup-4f1c8e2b.skip
- changelog/3223.added.md
- changelog/4457.added.md
- docs/concepts/deformable_objects.rst
- newton/_src/geometry/deformable_visual.py
- newton/_src/geometry/deformable_visual_binding.py
- newton/_src/sensors/sensor_camera.py

</details>



This page documents example applications that demonstrate Newton's sensor and perception capabilities, specifically focusing on the `SensorCamera` for generating synthetic vision data, as well as `SensorContact` and `SensorIMU` for physical measurements. These examples illustrate practical usage patterns for rendering RGB images, depth maps, surface normals, and handling multi-world data flows.

For technical details about the `SensorCamera` implementation and raytracing architecture, see Camera Sensors and Warp Raytracing. For physical measurement sensors like IMU and contact sensors, see IMU, Contact, and Frame Transform Sensors.

## Example: Multi-World Camera Rendering

The primary vision example demonstrates simultaneous rendering across multiple worlds using GPU-accelerated raytracing. This pattern is essential for parallelized reinforcement learning where thousands of environment instances must generate visual observations efficiently.

**Sources:** [newton/examples/sensors/example_sensor_camera.py:1-12]()

### Example Architecture

The following diagram bridges the high-level scene construction to the code entities responsible for rendering.

```mermaid
graph TB
    subgraph "Scene_Construction"
        RobotURDF["Robot URDF<br/>fr3_franka_hand.urdf"]
        Primitives["Geometric Primitives<br/>spheres, boxes, capsules"]
        Meshes["Mesh Assets<br/>bunny.usd"]
        GroundPlane["Ground Plane"]
        Gaussians["3D Gaussians<br/>PLY Assets"]
    end
    
    subgraph "Model_Setup"
        ModelBuilder["newton.ModelBuilder"]
        RobotURDF --> ModelBuilder
        Primitives --> ModelBuilder
        Meshes --> ModelBuilder
        GroundPlane --> ModelBuilder
        Gaussians --> ModelBuilder
        ModelBuilder -->|"finalize()"| Model["newton.Model<br/>world_count"]
        Model --> State["newton.State<br/>particle_q"]
    end
    
    subgraph "Sensor_Configuration"
        RenderConfig["SensorCamera.RenderConfig<br/>output_color_space<br/>render_order"]
        RenderConfig --> SensorInit["SensorCamera(model, default_render_config)"]
        Model --> SensorInit
        SensorInit --> Sensor["SensorCamera"]
    end
    
    subgraph "Render_Inputs"
        CameraRays["camera_rays<br/>SensorCamera.compute_camera_rays_pinhole()"]
        CameraTransforms["camera_transforms<br/>wp.array[wp.transformf]"]
        Sensor --> CameraRays
        Sensor --> CameraTransforms
    end
    
    subgraph "Render_Outputs"
        ColorImage["color_image<br/>(V, H, W) uint32"]
        DepthImage["depth_image<br/>(V, H, W) float32"]
        NormalImage["normal_image<br/>(V, H, W) vec3f"]
        ShapeIndexImage["shape_index_image<br/>(V, H, W) uint32"]
        HDRImage["hdr_color_image<br/>(V, H, W) vec3f"]
    end
    
    subgraph "Rendering_Loop"
        Sync["_render_context.update(state)"]
        Update["update(<br/>state,<br/>camera_transforms,<br/>camera_rays,<br/>color_image=color<br/>)"]
        State --> Sync
        Sync --> Update
        Update --> ColorImage
    end
```

**Sources:** [newton/examples/sensors/example_sensor_camera.py:106-112](), [newton/_src/sensors/sensor_camera.py:120-169](), [newton/_src/sensors/sensor_camera_render/render_context.py:156-159]()

### World Population and Randomization

The example demonstrates procedural world generation with randomized geometry placement. Each world receives a random subset of objects:

| Object Type | Code Implementation | Placement Strategy |
|--------------|-------------------|-------------------|
| **Cylinder** | `add_shape_cylinder` | 50% probability at `(0, -4, 0.5)` |
| **Sphere** | `add_shape_sphere` | 50% probability at `(-2, -2, 0.5)` |
| **Capsule** | `add_shape_capsule` | 50% probability at `(-4, 0, 0.75)` |
| **Box** | `add_shape_box` | 50% probability at `(-2, 2, 0.5)` |
| **Mesh** | `add_shape_mesh` | 50% probability (Bunny mesh) |
| **Gaussian** | `add_shape_gaussian` | Optional PLY import via `Gaussian.create_from_ply` |
| **Robot** | `add_builder(robot_builder)` | Always present in each world |

**Sources:** [newton/examples/sensors/example_sensor_camera.py:148-184]()

### Output Modalities

The `SensorCamera` supports various image channels per (world, camera) pair. These are rendered via a unified raytracing kernel that handles lighting and output packing.

1.  **color**: RGBA shaded image (`uint32`). [newton/_src/sensors/sensor_camera.py:169-169]()
2.  **hdr_color**: Linear shaded RGB image (`vec3f`). [newton/_src/sensors/sensor_camera.py:169-169]()
3.  **depth**: Ray-hit distance in meters (`float32`). Negative indicates no hit. [newton/_src/sensors/sensor_camera.py:169-169]()
4.  **forward_depth**: Hit distance projected onto camera forward axis (`float32`). [newton/_src/sensors/sensor_camera.py:169-169]()
5.  **normal**: Surface normal at hit point in world space (`vec3f`). [newton/_src/sensors/sensor_camera.py:169-169]()
6.  **albedo**: Unshaded surface color (`uint32`). [newton/_src/sensors/sensor_camera.py:169-169]()
7.  **shape_index**: The unique shape ID per pixel (`uint32`). [newton/_src/sensors/sensor_camera.py:169-169]()

**Sources:** [newton/_src/sensors/sensor_camera.py:169-169]()

### Data Flow and Tiling

The `SensorCamera`'s `update` method takes `camera_transforms` as a `wp.array[wp.transformf]` where the leading dimension determines the number of views. The output images are allocated with a leading dimension corresponding to `view_count`.

```mermaid
graph LR
    subgraph "Camera_Update_Inputs"
        State["newton.State"]
        CameraTransforms["wp.array[wp.transformf]<br/>(view_count,)"]
        CameraRays["wp.array4d[wp.vec3f]<br/>(H, W, sample_count, 2)"]
    end

    subgraph "Camera_Update_Outputs"
        ColorImage["wp.array[wp.uint32]<br/>(view_count, H, W)"]
        DepthImage["wp.array[wp.float32]<br/>(view_count, H, W)"]
        OtherImages[...]
    end

    State --> SensorCamera.update
    CameraTransforms --> SensorCamera.update
    CameraRays --> SensorCamera.update
    SensorCamera.update --> ColorImage
    SensorCamera.update --> DepthImage
    SensorCamera.update --> OtherImages
```

**Sources:** [newton/_src/sensors/sensor_camera.py:108-108](), [newton/_src/sensors/sensor_camera.py:169-169]()

### Rendering Heightfields and Particles

The sensor system extends beyond rigid primitives and meshes:
- **Heightfields**: These are triangulated internally. The `RenderContext` remaps `GeoType.HFIELD` to `GeoType.MESH` to reuse the optimized mesh ray-intersection path without extra branching cost in the kernel. [newton/_src/sensors/sensor_camera_render/render_context.py:92-99]()
- **Particles**: Standalone particles (e.g., granular material) are rendered as spheres. However, particles referenced by triangle or tetrahedral topology (deformables) are rendered through the triangle mesh path to ensure visual consistency. [newton/_src/sensors/sensor_camera_render/render_context.py:101-120]()

**Sources:** [newton/_src/sensors/sensor_camera_render/render_context.py:92-120]()

### Lighting and Materials

The perception system supports basic lighting and material assignment through the `SensorCamera` class:
- **Lights**: Supports `SPOTLIGHT` and `DIRECTIONAL` light types. `SensorCamera.create_default_light()` can be used to add a default light source. [newton/_src/sensors/sensor_camera_render/types.py:12-21](), [newton/_src/sensors/sensor_camera.py:101-101]()
- **Materials**: Surfaces can be assigned simple colors, textures, or procedurally generated checkerboard patterns. [newton/_src/sensors/sensor_camera.py:138-141]()
- **Texture Projection**: For shapes without authored UV coordinates, the renderer supports `CUBIC` (project from dominant axis) and `TRIPLANAR` (blend samples from three axes) projection modes. [newton/_src/sensors/sensor_camera_render/types.py:43-51]()

**Sources:** [newton/_src/sensors/sensor_camera.py:101-101](), [newton/_src/sensors/sensor_camera.py:138-141](), [newton/_src/sensors/sensor_camera_render/types.py:12-21](), [newton/_src/sensors/sensor_camera_render/types.py:43-51]()

## Example: Contact Sensor

The `SensorContact` class is used to evaluate contact forces between bodies or shapes, including per-counterpart breakdowns. This is useful for detecting interactions, applying control based on tactile feedback, or analyzing contact dynamics.

**Sources:** [newton/examples/sensors/example_sensor_contact.py:7-11]()

### Implementation Details

The `SensorContact` operates by processing the `Contacts` data structure generated by the collision pipeline. It can aggregate total forces on sensing bodies/shapes or provide a matrix of forces between specified sensing and counterpart shapes.

```mermaid
graph TD
    Model["newton.Model"] --> CollisionPipeline["newton.CollisionPipeline(model)"]
    CollisionPipeline --> Contacts["newton.Contacts"]

    subgraph "SensorContact_Initialization"
        SensorContactInit["SensorContact(model, sensing_shapes, counterpart_shapes, measure_total)"]
        Model --> SensorContactInit
        SensorContactInit --> SensorContactInstance["SensorContact"]
    end

    subgraph "Update_Loop"
        State["newton.State"]
        SolverObservables["SolverObservables<br/>(CONTACT_F, BODY_PARENT_F)"]
        SensorContactInstance -->|"update(state, contacts, observables)"| SensorContactUpdate["SensorContact.update()"]
        Contacts --> SensorContactUpdate
        SolverObservables --> SensorContactUpdate
    end

    subgraph "Internal_Kernels"
        SensorContactUpdate --> AccumulateForces["accumulate_contact_forces_kernel"]
        AccumulateForces --> ForceMatrix["force_matrix<br/>(sensing_shapes, counterpart_shapes, 3)"]
        AccumulateForces --> TotalForce["total_force<br/>(sensing_shapes, 3)"]
        AccumulateForces --> PositionMatrix["position_matrix<br/>(sensing_shapes, counterpart_shapes, 3)"]
        PositionMatrix --> NormalizePositions["normalize_contact_positions_kernel"]
    end
```

**Sources:** [newton/_src/sensors/sensor_contact.py:22-173](), [newton/examples/sensors/example_sensor_contact.py:52-67]()

### Key Features

-   **Label Matching**: Sensors can be configured using label patterns (glob or regex) to select specific bodies, shapes, or sites. [docs/concepts/sensors.rst:72-104]()
-   **Total Force Measurement**: `total_force` and `total_force_friction` provide the sum of contact forces on each sensing shape. [newton/_src/sensors/sensor_contact.py:89-96]()
-   **Per-Counterpart Force Matrices**: `force_matrix` and `force_matrix_friction` store forces between sensing shapes and specified counterpart shapes. [newton/_src/sensors/sensor_contact.py:99-110]()
-   **Force-Weighted Contact Positions**: `position_matrix` provides the force-weighted average contact position for each sensing-counterpart pair. [newton/_src/sensors/sensor_contact.py:112-134]()
-   **Solver Observables**: `SensorContact` leverages `SolverObservables` to efficiently retrieve contact forces from the solver. This is the recommended approach over `request_contact_attributes=True`. [docs/concepts/sensors.rst:20-24](), [newton/_src/sensors/sensor_contact.py:12-13]()

The example `example_sensor_contact.py` demonstrates how to use `SensorContact` to light up plates when touched by specific objects (cube or sphere) by checking per-counterpart forces. [newton/examples/sensors/example_sensor_contact.py:98-105]()

**Sources:** [newton/examples/sensors/example_sensor_contact.py:98-105](), [newton/_src/sensors/sensor_contact.py:89-134](), [docs/concepts/sensors.rst:20-24](), [docs/concepts/sensors.rst:72-104]()

## Example: IMU Sensor

The `SensorIMU` class measures linear acceleration and angular velocity at specified site frames. This is crucial for simulating robot navigation, control, and state estimation.

**Sources:** [docs/concepts/sensors.rst:115-115]()

### Usage Pattern

The `SensorIMU` follows the common sensor pattern:
1.  **Initialization**: Create `SensorIMU` instance, specifying the model and target sites.
2.  **Update**: Call `imu.update(state, observables=observables)` during the simulation loop.
3.  **Access**: Read results from `imu.accelerometer` and `imu.gyroscope` (Warp arrays).

```mermaid
graph TD
    Model["newton.Model"] --> ModelBuilder["newton.ModelBuilder"]
    ModelBuilder --> AddSite["add_site(body, label='imu_0')"]
    AddSite --> FinalizeModel["finalize()"]
    FinalizeModel --> Model

    subgraph "SensorIMU_Initialization"
        SensorIMUInit["SensorIMU(model, sites='imu_*', request_state_attributes=False)"]
        Model --> SensorIMUInit
        SensorIMUInit --> IMUSensor["SensorIMU"]
    end

    subgraph "Simulation_Loop"
        Solver["newton.solvers.SolverMuJoCo"]
        State["newton.State"]
        Observables["SolverObservables"]

        Solver -->|"step(state, ..., observables)"| StateUpdate["State Update"]
        StateUpdate --> IMUSensorUpdate["IMUSensor.update(state, observables)"]
        IMUSensorUpdate --> Accelerometer["imu.accelerometer<br/>(n_sensors, 3)"]
        IMUSensorUpdate --> Gyroscope["imu.gyroscope<br/>(n_sensors, 3)"]
    end
```

**Sources:** [docs/concepts/sensors.rst:30-69]()

### Key Attributes

-   `accelerometer`: Linear acceleration in the site's frame.
-   `gyroscope`: Angular velocity in the site's frame.

The `SensorIMU` also uses label matching for selecting sites, similar to `SensorContact`. [docs/concepts/sensors.rst:72-104]()

**Sources:** [docs/concepts/sensors.rst:59-60](), [docs/concepts/sensors.rst:72-104]()

---

# Page: Cable Simulation Examples

# Cable Simulation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+rod-shape-config-6e9a23b1.fixed.md
- changelog/+vbd-rod-migration-6e9a23b1.deprecated.md
- changelog/+vbd-rod-migration-6e9a23b1.removed.md
- changelog/4338.changed.1.md
- changelog/4338.changed.md
- docs/concepts/articulations.rst
- docs/migration.rst
- newton/_src/sim/enums.py
- newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py
- newton/_src/solvers/kamino/solver_kamino.py
- newton/_src/solvers/solver.py
- newton/examples/cable/example_cable_initial_rest_pose.py
- newton/examples/multiphysics/example_mujoco_franka_vbd_cable_admm_solver.py
- newton/tests/steel/test_coupled.py
- newton/tests/test_cable.py

</details>



This page documents cable and rod simulation examples in the Newton engine, focusing on advanced configurations like cable bundles with Dahl friction hysteresis, helical twisting, and Y-junction topologies. These simulations primarily utilize the **Vertex Block Descent (VBD)** solver for its robust handling of coupled rigid-particle systems and specialized rod joint mechanics.

Sources: [docs/concepts/articulations.rst:52-94](), [newton/tests/test_cable.py:1-26]()

## Solver Selection and Rod Support

Cable simulations in Newton are typically implemented using the `JointType.ROD` type (formerly referred to as `CABLE` in some contexts). Newton uses "cable" for the modeled object and "rod" for this discrete stretch/shear/bend/twist representation [docs/concepts/articulations.rst:52-55]().

`SolverVBD` is the primary solver for rod dynamics [docs/concepts/articulations.rst:93-94](). It treats rods as a sequence of rigid bodies connected by constraints that resolve stretch, shear, bend, and twist.

| Feature | SolverVBD | SolverXPBD | SolverMuJoCo |
| :--- | :--- | :--- | :--- |
| **ROD Joints** | Native Support | Limited Support | Not Supported |
| **Dahl Hysteresis** | Supported via Kernels [newton/_src/solvers/vbd/rigid_vbd_kernels.py:99]() | Not Supported | Not Supported |
| **Coupling** | Two-way Rigid-Particle | Two-way Rigid-Particle | Limited (via Tendons) |

Sources: [newton/_src/solvers/vbd/solver_vbd.py:168-184](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:99](), [docs/concepts/articulations.rst:89-94]()

## Implementation Architecture

Cable simulations represent rods as a series of rigid bodies (typically capsules) connected by `ROD` joints. Unlike conventional joints, `ROD` joints in VBD are maximal-coordinate states advanced by the solver's internal block descent steps.

### System Entity Mapping

The following diagram bridges high-level cable concepts to specific code entities.

**Cable Simulation Entity Map**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["CableSegment"]
        B["BendingStiffness"]
        C["PlasticHysteresis"]
        D["BranchingJunction"]
        E["CablePile"]
        F["CableDrivenMechanism"]
    end

    subgraph "CodeEntitySpace"
        A1["ModelBuilder.add_rod"]
        B1["JointType.ROD"]
        C1["compute_rod_dahl_parameters"]
        D1["update_rod_dahl_state"]
        E1["SolverVBD"]
        F1["compute_rigid_contact_forces"]
        G1["example_cable_cross_slide_table.py"]
    end

    A --- A1
    B --- B1
    C --- C1
    C --- D1
    B1 --- E1
    C1 --- E1
    D --- A1
    E --- F1
    F --- G1
```
Sources: [newton/_src/solvers/vbd/solver_vbd.py:62-80](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:62](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:99](), [newton/examples/cable/example_cable_y_junction.py](), [newton/examples/cable/example_cable_pile.py](), [newton/examples/cable/example_cable_cross_slide_table.py]()

## Dahl Friction Hysteresis

The Dahl model is used to simulate bending plasticity and hysteresis in cable bundles. This captures the "memory effect" where a cable does not fully return to its original shape after cyclic loading, which is critical for realistic wire harness simulation.

### Implementation Details
`SolverVBD` tracks an internal state for each rod joint to compute bending plasticity:
1.  **Parameter Computation**: The solver calculates Dahl parameters using `compute_rod_dahl_parameters` [newton/_src/solvers/vbd/rigid_vbd_kernels.py:83]().
2.  **State Update**: After each iteration, the internal hysteresis state is updated via `update_rod_dahl_state` [newton/_src/solvers/vbd/rigid_vbd_kernels.py:99]().

### Example: Cable Bundle Hysteresis
The example `example_cable_bundle_hysteresis.py` demonstrates a bundle of 7 cables arranged in a concentric ring pattern. It registers custom attributes on the `ModelBuilder` to enable the Dahl model in the solver.

**Data Flow for Dahl Hysteresis**
```mermaid
sequenceDiagram
    participant App as "example_cable_bundle_hysteresis.py"
    participant MB as "ModelBuilder"
    participant VBD as "SolverVBD"
    participant Kern as "rigid_vbd_kernels"

    App->>MB: "register_custom_attributes"
    App->>MB: "add_rod"
    MB->>VBD: "__init__"
    loop "SimulationStep"
        VBD->>Kern: "compute_rod_dahl_parameters"
        VBD->>Kern: "solve_rigid_body"
        VBD->>Kern: "update_rod_dahl_state"
    end
```
Sources: [newton/examples/cable/example_cable_bundle_hysteresis.py](), [newton/_src/solvers/vbd/solver_vbd.py:62-80](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:83](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:99]()

## Helical Cables and Twisting

Twist propagation is simulated by maintaining reference frames across segments. The `example_cable_twist.py` demonstrates twist propagation through sharp 90-degree turns.

### Helical Geometry Generation
The geometry generation creates a zigzag path and uses parallel transport to maintain reference frames [newton/examples/cable/example_cable_twist.py:56-119]().
*   **Parallel Transport**: `rod.compute_frames` generates quaternions that prevent unwanted "spinning" of the cable's cross-section [newton/examples/cable/example_cable_twist.py:118]().
*   **Dynamic Spinning**: A custom kernel `spin_first_capsules_kernel` rotates the first segment of a cable, propagating torsion along the length of the rod [newton/examples/cable/example_cable_twist.py:29-53]().

Sources: [newton/examples/cable/example_cable_twist.py:29-119]()

## Y-Junction Configurations

Complex cable topologies, such as branching harnesses, are supported by connecting multiple rods to a shared rigid body node.

### Implementation: Y-Junction
In `example_cable_y_junction.py`, a symmetric 3-way junction is created.
1.  **Topology Definition**: The junction is formed by creating a central "hub" body.
2.  **Branching**: Multiple calls to `add_rod` connect different cable branches to this shared hub.
3.  **Junction Physics**: `SolverVBD` resolves the coupled constraints between the hub and all connected rod segments, allowing forces and moments to distribute across the branches.

Sources: [newton/examples/cable/example_cable_y_junction.py]()

## Cable Piles

The `example_cable_pile.py` demonstrates complex cable-to-cable contact and settling behavior. It creates a pile of cables with alternating orientations and sinusoidal waviness to test multi-body contact resolution, stacking stability, and friction in dense cable assemblies.

### Implementation Details
*   **Layered Construction**: Cables are added in layers with alternating X/Y orientations and an initial Z offset [newton/examples/cable/example_cable_pile.py:116-162]().
*   **Waviness**: Sinusoidal waviness is applied to the cable geometry to introduce more complex initial conditions and contact points [newton/examples/cable/example_cable_pile.py:146-150]().
*   **Contact Handling**: `SolverVBD` handles the numerous rigid-body contacts between cable segments using `compute_rigid_contact_forces` [newton/_src/solvers/vbd/rigid_vbd_kernels.py:79](). The `CollisionPipeline` is configured with `contact_matching="sticky"` to improve stability for persistent contacts [newton/examples/cable/example_cable_pile.py:167]().

Sources: [newton/examples/cable/example_cable_pile.py:116-167](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:79]()

## Cable-Driven Mechanisms

The `example_cable_cross_slide_table.py` demonstrates a cable-driven cross-slide table, inspired by a Simscape Multibody example. This example showcases the interaction of cables with pulleys and guides in a closed-loop system.

### Implementation Details
*   **Pulleys and Guides**: The mechanism uses a combination of fixed, revolute, and prismatic joints to define the motion of table components. Pulleys are added as rigid bodies with specific material properties [newton/examples/cable/example_cable_cross_slide_table.py:167-198]().
*   **Cable Routing**: A closed cable loop is constructed, wrapping around multiple pulleys and guides.
*   **Input Driving**: The `drive_input_pulleys` kernel controls the rotation of two input pulleys, which in turn drives the entire cable system and the cross-slide table [newton/examples/cable/example_cable_cross_slide_table.py:52-114]().
*   **Contact and Friction**: `SolverVBD` handles contacts between the cable segments and the pulleys/guides, including friction, to simulate realistic cable wrapping and motion.

Sources: [newton/examples/cable/example_cable_cross_slide_table.py:52-198]()

## Summary of Key Functions

| Function/Kernel | Role | Location |
| :--- | :--- | :--- |
| `compute_rod_dahl_parameters` | Computes plasticity limits for rod bending | [newton/_src/solvers/vbd/rigid_vbd_kernels.py:83]() |
| `update_rod_dahl_state` | Updates the internal hysteresis state | [newton/_src/solvers/vbd/rigid_vbd_kernels.py:99]() |
| `init_rod_rest_bend_twist` | Initializes the rest configuration for rod bending | [newton/_src/solvers/vbd/rigid_vbd_kernels.py:87]() |
| `evaluate_rod_stretch_shear_force_hessian` | Evaluates linear elastic forces for rods | [newton/tests/test_cable.py:24]() |
| `compute_rigid_contact_forces` | Computes forces for rigid body contacts | [newton/_src/solvers/vbd/rigid_vbd_kernels.py:79]() |
| `spin_first_capsules_kernel` | Applies continuous twist to the first segment | [newton/examples/cable/example_cable_twist.py:29-53]() |
| `drive_input_pulleys` | Drives kinematic input pulleys | [newton/examples/cable/example_cable_cross_slide_table.py:52-114]()

Sources: [newton/_src/solvers/vbd/rigid_vbd_kernels.py:79-99](), [newton/tests/test_cable.py:24](), [newton/examples/cable/example_cable_twist.py:29-53](), [newton/examples/cable/example_cable_cross_slide_table.py:52-114]()

---

# Page: Differentiable Simulation Examples

# Differentiable Simulation Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newton/_src/solvers/semi_implicit/solver_semi_implicit.py

</details>



This page documents differentiable simulation examples within the Newton physics engine. The purpose of these examples is to demonstrate how to leverage NVIDIA Warp's `wp.Tape()` and autodiff capabilities for gradient-based optimization of initial conditions, material parameters, spring constants, and control policies. These workflows propagate gradients through complex physics steps, including contact handling, rigid-body trajectories, and soft-body deformations.

---

## Core Differentiable Workflow

The differentiable simulation pattern in Newton typically follows a structured sequence:
1. **Model Finalization**: Creating the `newton.Model` with `requires_grad=True` [newton/examples/diffsim/example_diffsim_ball.py:86-86]().
2. **State Allocation**: Pre-allocating a sequence of `newton.State` objects to store the trajectory for the backward pass [newton/examples/diffsim/example_diffsim_ball.py:97-97]().
3. **Tape Recording**: Wrapping the simulation loop inside a `wp.Tape()` context to record operations [newton/examples/diffsim/example_diffsim_ball.py:121-124]().
4. **Loss Computation**: Defining a scalar loss (e.g., distance to target) and calling `tape.backward(loss)` [newton/examples/diffsim/example_diffsim_ball.py:124-134]().
5. **Optimization**: Updating parameters using computed gradients via `wp.launch()` or `warp.optim` [newton/examples/diffsim/example_diffsim_ball.py:155-158]().

### System Architecture: Differentiable Optimization Loop

**Differentiable Optimization Data Flow**
```mermaid
graph TD
    subgraph "ParameterSpace"
        PARAMS["ModelParametersAndInitialStates"]
        OPT["warp.optim (Adam/SGD)"]
    end

    subgraph "SimulationSpace_wpTape"
        MODEL["newton.Model (requires_grad=True)"]
        SOLVER["newton.solvers.SolverSemiImplicit"]
        STATES["ListOfnewton.State"]
        COLLISION["newton.CollisionPipeline"]
    end

    subgraph "ObjectiveSpace"
        LOSS_KERN["loss_kernel (wp.kernel)"]
        LOSS["ScalarLoss (wp.array)"]
    end

    PARAMS --> MODEL
    MODEL --> SOLVER
    SOLVER -->|step| STATES
    COLLISION -->|collide| STATES
    STATES --> LOSS_KERN
    LOSS_KERN --> LOSS
    LOSS -->|tape.backward| PARAMS
    PARAMS --> OPT
    OPT -->|Update| PARAMS
```
Sources: [newton/examples/diffsim/example_diffsim_ball.py:121-124](), [newton/examples/diffsim/example_diffsim_bear.py:210-215](), [newton/examples/diffsim/example_diffsim_soft_body.py:143-143]()

---

## Differentiable Contact Kinematics

Newton features a refined system for handling gradients through rigid contacts. While narrow-phase collision detection itself is non-differentiable (discrete), Newton reconstructs differentiable kinematic quantities from the "frozen" contact geometry [newton/_src/geometry/differentiable_contacts.py:4-11]().

### `eval_rigid_contact_kinematics`
The function `newton.eval_rigid_contact_kinematics()` allows users to compute differentiable contact distances and world-space points [newton/_src/sim/contact_kinematics.py:35-43]().
- **Gradient Flow**: Gradients flow through the body poses (`state.body_q`) to the computed distances and points [newton/_src/sim/contact_kinematics.py:49-51]().
- **Frozen Normal**: The world-space contact normal is treated as a constant (frozen) from the narrow-phase and does not provide orientation gradients [newton/_src/geometry/differentiable_contacts.py:51-52]().
- **Implementation**: The underlying `rigid_contact_kinematics_kernel` transforms body-local contact points into world space using the differentiable `body_q` [newton/_src/geometry/differentiable_contacts.py:30-60]().

**Contact Kinematics Entity Mapping**
```mermaid
graph LR
    subgraph "PhysicsState"
        STATE_Q["State.body_q (wp.array)"]
    end

    subgraph "CollisionGeometry"
        CONTACTS["newton.Contacts"]
        LOCAL_P["contact_point0/1 (Local)"]
    end

    subgraph "DifferentiableInterface"
        EVAL_FUNC["eval_rigid_contact_kinematics()"]
        AUG_KERN["rigid_contact_kinematics_kernel()"]
    end

    STATE_Q --> EVAL_FUNC
    CONTACTS --> EVAL_FUNC
    LOCAL_P --> AUG_KERN
    EVAL_FUNC --> AUG_KERN
    AUG_KERN -->|Differentiable| OUT_DIST["out_distance"]
    AUG_KERN -->|Differentiable| OUT_P_WORLD["out_point0/1_world"]
```
Sources: [newton/_src/sim/contact_kinematics.py:35-56](), [newton/_src/geometry/differentiable_contacts.py:30-60](), [newton/tests/test_differentiable_contacts.py:67-80]()

---

## Initial Condition Optimization

These examples focus on optimizing the starting state (position or velocity) of objects to achieve a specific target behavior.

### Ball Bouncing (`diffsim_ball`)
Optimizes the initial velocity of a single particle so that it bounces off a wall and the floor to hit a 3D target [newton/examples/diffsim/example_diffsim_ball.py:7-12]().
- **Solver**: `SolverSemiImplicit` [newton/examples/diffsim/example_diffsim_ball.py:94-94]().
- **Collision Pipeline**: Uses `CollisionPipeline` with `requires_grad=True` to enable differentiable contact handling [newton/examples/diffsim/example_diffsim_ball.py:101-106]().

### Cloth Target Hitting (`diffsim_cloth`)
Optimizes the initial velocity of a 16x16 cloth grid so that its center of mass reaches a target position [newton/examples/diffsim/example_diffsim_cloth.py:7-12]().
- **Loss**: Square distance between the final center of mass (CoM) and the target [newton/examples/diffsim/example_diffsim_cloth.py:35-40]().
- **Implementation**: Uses `com_kernel` to compute the average position across all particles [newton/examples/diffsim/example_diffsim_cloth.py:27-32]().

Sources: [newton/examples/diffsim/example_diffsim_ball.py:1-169](), [newton/examples/diffsim/example_diffsim_cloth.py:1-172]()

---

## Parameter and Control Optimization

### Spring Cage Rest Lengths (`diffsim_spring_cage`)
Optimizes the rest lengths of springs connecting a central particle to a cage of fixed points [newton/examples/diffsim/example_diffsim_spring_cage.py:7-9]().
- **Verification**: The `check_grad()` method compares analytic gradients from `wp.Tape` against numeric finite-difference gradients to ensure accuracy [newton/examples/diffsim/example_diffsim_spring_cage.py:156-178]().

### Soft Body Material Parameters (`diffsim_soft_body`)
Optimizes Lamé parameters ($k_\mu$, $k_\lambda$) of a tetrahedral mesh to control its bouncing trajectory [newton/examples/diffsim/example_diffsim_soft_body.py:7-12]().
- **Optimization Strategy**: Supports isotropic (global) or anisotropic (per-tetrahedron) material optimization [newton/examples/diffsim/example_diffsim_soft_body.py:109-122]().
- **Bounds**: Employs `enforce_constraint_kernel` to maintain parameters within physically valid ranges [newton/examples/diffsim/example_diffsim_soft_body.py:59-65]().

### Differentiable Control: The Running Bear (`diffsim_bear`)
Trains a soft-body bear to run by optimizing a single-layer neural network that outputs tetrahedron activations [newton/examples/diffsim/example_diffsim_bear.py:7-13]().
- **Network**: Implemented via a `network` kernel using `wp.tile_matmul` for efficiency [newton/examples/diffsim/example_diffsim_bear.py:70-82]().
- **Training**: Uses the `warp.optim.Adam` optimizer to update weights based on CoM momentum loss [newton/examples/diffsim/example_diffsim_bear.py:200-200]().

Sources: [newton/examples/diffsim/example_diffsim_spring_cage.py:1-200](), [newton/examples/diffsim/example_diffsim_soft_body.py:1-220](), [newton/examples/diffsim/example_diffsim_bear.py:1-230]()

---

## Model Predictive Control (MPC)

The `diffsim_drone` example demonstrates real-time control via differentiable simulation [newton/examples/diffsim/example_diffsim_drone.py:7-10]().

### Drone MPC Implementation
The controller continuously optimizes a propeller thrust trajectory over a sliding horizon.
- **Batched Rollouts**: Simulates multiple potential trajectories in parallel using world replication [newton/examples/diffsim/example_diffsim_drone.py:78-90]().
- **Cost Formulation**: Combines position error, upright orientation, and control effort costs [newton/examples/diffsim/example_diffsim_drone.py:93-149]().
- **SDF-Based Obstacles**: Evaluates a `collision_cost` kernel using primitive SDFs (box, sphere, mesh) to penalize proximity to obstacles [newton/examples/diffsim/example_diffsim_drone.py:152-204]().

**Drone MPC Data Flow**
```mermaid
graph LR
    subgraph "ControlLoop"
        MPC_CONTROLLER["Example (diffsim_drone)"]
        TAPE["wp.Tape"]
    end

    subgraph "CostKernels"
        DRONE_COST["drone_cost()"]
        COLL_COST["collision_cost()"]
    end

    subgraph "GeometrySDFs"
        SDF_S["sdf_sphere()"]
        SDF_B["sdf_box()"]
        SDF_C["sdf_capsule()"]
        SDF_CY["sdf_cylinder()"]
        SDF_CO["sdf_cone()"]
        SDF_M["sdf_mesh()"]
        SDF_P["sdf_plane()"]
    end

    MPC_CONTROLLER --> TAPE
    TAPE --> DRONE_COST
    TAPE --> COLL_COST
    COLL_COST --> SDF_S
    COLL_COST --> SDF_B
    COLL_COST --> SDF_C
    COLL_COST --> SDF_CY
    COLL_COST --> SDF_CO
    COLL_COST --> SDF_M
    COLL_COST --> SDF_P
```
Sources: [newton/examples/diffsim/example_diffsim_drone.py:93-204](), [newton/examples/diffsim/example_diffsim_drone.py:23-23]()

---

## Performance Optimization

### CUDA Graph Capture
Optimization iterations often involve the exact same sequence of kernels. Examples use `wp.ScopedCapture()` to record the forward and backward passes into a `wp.graph` [newton/examples/diffsim/example_diffsim_ball.py:116-120](). Launching the graph via `wp.capture_launch(self.graph)` significantly reduces CPU overhead [newton/examples/diffsim/example_diffsim_ball.py:143-144]().

### Tiled Operations
For neural network inference within the simulation loop, `diffsim_bear` utilizes Warp's tiling API (`wp.tile_load`, `wp.tile_matmul`, `wp.tile_store`) to perform high-performance GEMM operations directly on the GPU [newton/examples/diffsim/example_diffsim_bear.py:70-82]().

Sources: [newton/examples/diffsim/example_diffsim_ball.py:116-120](), [newton/examples/diffsim/example_diffsim_bear.py:70-82]()

---

# Page: Kamino Solver Examples

# Kamino Solver Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newton/_src/solvers/kamino/examples/__init__.py
- newton/_src/solvers/kamino/examples/rl/example_rl_bipedal.py
- newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py

</details>



The Kamino solver (`SolverKamino`) is a high-performance physics backend designed for simulating complex mechanical assemblies. It is particularly effective for systems featuring **kinematic loops**, **under-/overactuation**, and **hard frictional contacts** [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:5-9]().

The solver utilizes a **Proximal-ADMM (PADMM)** algorithm or a **Projected DVI** (Differential Variational Inequality) solver to handle forward dynamics formulated as a Nonlinear Complementarity Problem (NCP) [newton/_src/solvers/kamino/_src/solvers/dvi/solver.py:61-70]().

> [!IMPORTANT]
> The Kamino solver is currently in **Beta** status. The API and internal implementation are subject to significant changes in future releases [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:1-11]().

---

## Kamino Example Infrastructure & Utilities

The Kamino examples package (`newton._src.solvers.kamino.examples`) provides common helper utilities for managing output directories, headless execution, and progress tracking across all example scripts.

### Key Utility Functions
*   `get_examples_output_path()`: Resolves and caches the preferred output folder for example artifacts, falling back to `<cwd>/kamino_examples_output/` if the package directory is read-only [newton/_src/solvers/kamino/examples/__init__.py:20-46]().
*   `run_headless()`: Executes a simulation loop in headless mode for a fixed number of steps (`example.max_steps`), synchronizing Warp and updating progress metrics [newton/_src/solvers/kamino/examples/__init__.py:54-64]().
*   `print_progress_bar()`: Renders a terminal progress bar with estimated time of arrival (ETA) and estimated FPS [newton/_src/solvers/kamino/examples/__init__.py:66-103]().

**Kamino Utility Code Mapping**
```mermaid
graph TD
    subgraph "Execution Runner Space"
        A["run_headless"] --> B["example.step_once"]
        A --> C["print_progress_bar"]
    end

    subgraph "Storage Space"
        D["get_examples_output_path"] --> E["kamino_examples_output"]
        D --> F["output/"]
    end
```
Sources: [newton/_src/solvers/kamino/examples/__init__.py:20-103]()

---

## System Architecture and Implementation

The Kamino solver implementation manages multi-world simulations by duplicating model builders and executing solvers in parallel on the GPU using Warp [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:88-93]().

### Data Flow and Components
The solver manages several specialized data containers and sub-solvers to handle different physical phenomena:

*   **DualProblem**: Formulates the constrained dynamics as a dual optimization problem [newton/_src/solvers/kamino/_src/solvers/dvi/solver.py:81-81]().
*   **DVISolver**: A projected DVI solver for dual forward-dynamics problems, enforcing bilateral rows (zero velocity), limit rows (nonnegative complementarity), and contact rows (Coulomb-cone complementarity) [newton/_src/solvers/kamino/_src/solvers/dvi/solver.py:61-65]().
*   **SparseDVIPath**: An optimized execution path that avoids materializing dense Delassus matrices by using matrix-free operator products [newton/_src/solvers/kamino/_src/solvers/dvi/sparse.py:105-106]().
*   **CollisionPipeline**: Used to generate contacts that are then passed to the solver's `step()` function [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:103-137]().

### Component Mapping
The following diagram illustrates the relationship between high-level simulation concepts and the specific Kamino code entities.

**Kamino Code Entity Relationship**
```mermaid
graph TD
    subgraph "Simulation Interface"
        A["SolverKamino"] --> B["DVISolver"]
        A --> C["PADMMSolver"]
    end

    subgraph "Execution Paths"
        B --> D["SparseDVIPath"]
        D --> E["BlockSparseMatrixFreeDelassusOperator"]
    end

    subgraph "State & Data Management"
        F["DataKamino"] --> G["DVIData"]
        G --> H["DVIState"]
        G --> I["DualSolution"]
    end

    subgraph "Constraint Kernels"
        B --> J["_solve_dvi_inequalities_colored_pgs"]
        B --> K["_compute_dvi_status_residuals"]
        D --> L["_map_active_contacts"]
    end
```
Sources: [newton/_src/solvers/kamino/_src/solvers/dvi/solver.py:58-85](), [newton/_src/solvers/kamino/_src/solvers/dvi/sparse.py:48-67](), [newton/_src/solvers/kamino/_src/solvers/dvi/types.py:149-163]()

---

## Example 1: Four-Bar Linkage
The four-bar linkage is a classic example of a kinematic loop. Systems are built either from a USD asset or programmatically using builders [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:55-57]().

### Implementation Details
*   **Loop Closure**: The solver handles loop closures through bilateral constraints. The `LLTB` or `LLTBRCM` linear solvers are typically used to solve these constraints directly within the iteration [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:28-30]().
*   **Compliance**: Joint targets can be made compliant by adjusting joint target stiffness and damping directly on the model.
*   **Contact Management**: Contacts are generated via the `CollisionPipeline` and passed to the solver's update routines [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:103-137]().

Sources: [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:28-57]()

---

## Example 2: Heterogeneous Assemblies
Heterogeneous assemblies demonstrate simulating multiple different mechanisms (four-bar linkages, nunchaku, pendulums, cartpoles) within a single unified multi-world model.

### Data Flow for Heterogeneous Systems
The `ModelBuilder` aggregates diverse components, and `SolverKamino` processes them in a single batched execution.

**Heterogeneous State Data Flow**
```mermaid
graph LR
    subgraph "Model Aggregation"
        B1["FourBarBuilder"] --> MB["ModelBuilder"]
        B2["CartpoleBuilder"] --> MB
        B3["PendulumBuilder"] --> MB
    end

    subgraph "Solver Input"
        MB --> MODEL["Model::finalize()"]
        MODEL --> S0["state_0"]
        MODEL --> CTRL["control"]
    end

    subgraph "Kamino Processing"
        S0 --> SOLVE["SolverKamino::step()"]
        CTRL --> SOLVE
        SOLVE --> S1["state_1"]
    end
```
Sources: [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:88-93]()

---

## Example 3: Domain Randomization and Mechanical Variants
Domain randomization (DR) with the Kamino solver involves simulating multiple instances of a robot or mechanism with varied physical properties or initial conditions across different parallel worlds.

### Implementation Details for Domain Randomization
*   **Multi-World Model**: A single `ModelBuilder` is used to create a multi-world model by duplicating a base robot builder for the desired number of worlds [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:88-93]().
*   **Randomization**: The framework allows varying parameters such as joint properties, body masses, and friction coefficients per world.
*   **Solver Configuration**: `SolverKamino.Config` enables sparse dynamics and sparse Jacobians to optimize performance with complex models [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:105-107]().

Sources: [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:88-107]()

---

## Example 4: RL Locomotion with Kinematic Loops
Advanced bipedal and quadrupedal locomotion examples (such as `example_rl_bipedal.py` and `example_rl_drlegs.py`) run trained reinforcement learning policies (e.g., via `WarpOnnxPolicy`) on robots using the Kamino solver with implicit PD joint control [newton/_src/solvers/kamino/examples/rl/example_rl_bipedal.py:5-34](), [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:5-32]().

### Locomotion Kernels and Simulation Pipeline
*   `_set_pd_gains_kernel`: Sets joint-level proportional-derivative (PD) gains and armature values per DOF index [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:65-79]().
*   `_build_observation_kernel`: Constructs observation vectors on the GPU, factoring in root transformation, path tracking error, command velocities, phase embeddings, and action histories [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:82-175]().
*   **Terrain Generation**: `_make_terrain_fn` generates smooth heightfield surfaces using low-frequency sinusoidal waves for walking evaluation [newton/_src/solvers/kamino/examples/rl/example_rl_bipedal.py:104-152]().
*   **Pushable Objects**: `_make_balls_fn` introduces dynamic sphere obstacles into the scene to test robust contact handling and disturbance rejection [newton/_src/solvers/kamino/examples/rl/example_rl_bipedal.py:169-185]().

**RL Locomotion Pipeline Entity Mapping**
```mermaid
graph TD
    subgraph "Policy & Control"
        A["WarpOnnxPolicy"] --> B["JoystickController"]
        B --> C["_build_observation_kernel"]
    end

    subgraph "Physics & Simulation"
        D["RigidBodySim"] --> E["SolverKamino"]
        E --> F["_set_pd_gains_kernel"]
        E --> G["_make_terrain_fn"]
    end

    subgraph "Execution Runner"
        H["SimulationRunner"] --> A
        H --> D
    end
```
Sources: [newton/_src/solvers/kamino/examples/rl/example_rl_bipedal.py:30-185](), [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:28-175]()

---

## Configuration and Tuning
The `SolverKamino.Config` object provides fine-grained control over numerical methods [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:103-118]().

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `dynamics_solver` | `str` | `padmm` (default) or `dvi` for different numerical behaviors [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:27-27](). |
| `linear_solver_type` | `str` | `LLTB`, `LLTBRCM`, `CR`, or `CG` for bilateral constraints [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:28-30](). |
| `use_fk_solver` | `bool` | Enables the internal FK solver for loop consistency [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:109-109](). |
| `sparse_jacobian` | `bool` | Whether to use sparse representations for system Jacobians [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:107-107](). |
| `dvi.tolerance` | `float` | Tolerance for iterate-change stopping and terminal DVI residuals [newton/_src/solvers/kamino/_src/solvers/dvi/types.py:28-28](). |
| `dvi.regularization` | `float` | Diagonal regularization for projected Gauss-Seidel updates in DVI [newton/_src/solvers/kamino/_src/solvers/dvi/types.py:31-31](). |
| `dvi.max_alternating_iterations` | `int` | Outer projected-inequality blocks for DVI [newton/_src/solvers/kamino/_src/solvers/dvi/types.py:38-38](). |
| `dvi.inequality_sweeps_per_iteration` | `int` | Projected sweeps for unilateral inequalities in DVI [newton/_src/solvers/kamino/_src/solvers/dvi/types.py:41-41](). |

Sources: [newton/_src/solvers/kamino/examples/rl/example_rl_drlegs.py:103-137](), [newton/_src/solvers/kamino/_src/solvers/dvi/types.py:25-48]()

---

# Page: Multiphysics and Coupled Solver Examples

# Multiphysics and Coupled Solver Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+rod-shape-config-6e9a23b1.fixed.md
- changelog/+vbd-rod-migration-6e9a23b1.deprecated.md
- changelog/+vbd-rod-migration-6e9a23b1.removed.md
- changelog/4338.changed.1.md
- changelog/4338.changed.md
- newton/examples/cable/example_cable_initial_rest_pose.py
- newton/examples/multiphysics/example_mujoco_franka_vbd_cable_admm_solver.py
- newton/tests/steel/test_coupled.py
- newton/tests/test_admm_coupled_solver.py

</details>



This page documents Newton's experimental multiphysics and coupled solver framework. This framework allows for the combination of different physics solvers within a single simulation, enabling complex interactions between various material models and simulation algorithms. This is particularly useful for scenarios where different parts of a scene are best handled by specialized solvers, such as rigid body mechanisms coupled with deformable cloth, particles interacting with granular materials, or articulated chains modeled via MuJoCo, Steel, or Kamino.

The framework provides mechanisms for partitioning models, distributing state, and reconciling results across multiple solver backends. It supports both lagged (proxy) and fixed-iteration (ADMM) coupling methods.

Sources:
* `newton/tests/steel/test_coupled.py:4-19`
* `newton/tests/test_admm_coupled_solver.py:4-8`

## Coupled Solver Architecture

The coupled solver framework is designed to allow different physics solvers to operate on distinct parts of a single `newton.Model` while exchanging forces, poses, and constraint information. This is achieved through a shared `Model` and the concept of `ModelView` objects.

The core components of the coupled solver architecture are:

*   `newton.solvers.experimental.coupled.ModelView`: A view-local overlay on a shared `Model`. Each sub-solver receives a `ModelView` that provides access to the global model topology but allows for view-local overrides and deactivation of non-owned dynamic endpoints.
*   `newton.solvers.experimental.coupled.CouplingInterface`: A protocol implemented by solvers that require custom coupled behavior. This interface defines hooks for solvers to report interface forces, handle state updates, and provide effective mass estimates.
*   `newton.solvers.experimental.coupled.SolverCoupled`: The base class for partitioning models, distributing state, stepping entries, and reconciling results. It manages per-entry substeps, force input copying, and collision visibility.
*   `newton.solvers.experimental.coupled.SolverCoupledProxy`: Implements a lagged or staggered proxy coupling wrapper. It represents an endpoint owned by one solver as a proxy in another, allowing for one-way interactions within a substep that converge over iterations.
*   `newton.solvers.experimental.coupled.SolverCoupledADMM`: Implements a fixed-iteration ADMM (Alternating Direction Method of Multipliers) coupling wrapper. This solver handles model-derived joints, attachments, and collision-detected contacts as ADMM constraints.

### Model Partitioning and Ownership

A coupled simulation begins with a single `newton.Model`. This model is then partitioned among multiple sub-solvers. Each sub-solver is defined by a `SolverCoupled.Entry` object [newton/tests/test_admm_coupled_solver.py:136-151]().

```python
entry = SolverCoupled.Entry(
    name="soft",
    solver=lambda view: SolverVBD(model=view, iterations=20),
    bodies=soft_body_ids,
    particles=cloth_particle_ids,
    shapes=cloth_shape_ids,
    substeps=2,
)
```
Sources:
* `newton/tests/test_admm_coupled_solver.py:136-151`

Each `Entry` specifies:
*   `name`: A unique identifier for the sub-solver.
*   `solver`: A factory function that creates the sub-solver, receiving a `ModelView` as input.
*   `bodies`, `particles`, `joints`, `shapes`: Lists of indices indicating which components of the global `Model` are "owned" by this sub-solver.

During initialization, `SolverCoupled` creates a `ModelView` for each entry. This `ModelView` allows the sub-solver to see the entire model topology but restricts its direct modifications to only the components it owns. Non-owned dynamic endpoints are deactivated within the view where appropriate. After a top-level simulation step, only the owned outputs are reconciled back into the shared `state_out`. This prevents conflicts if multiple solvers were to attempt to modify the same component.

Sources:
* `newton/tests/steel/test_coupled.py:13-19`
* `newton/tests/test_admm_coupled_solver.py:30-33`

### Coupling Hooks

The `newton.solvers.experimental.coupled.CouplingInterface` defines a set of hooks that solvers can implement to provide custom behavior for coupling. These hooks allow solvers to expose internal state or force computation mechanisms that are not part of the public `State` arrays.

Key coupling hooks include:
*   `coupling_notify_input_state_update()`: Notifies a solver that public state arrays or force-input buffers have been changed by the coupler.
*   `coupling_eval_gravity_acceleration()`: Allows a solver to report the body and particle acceleration it applies internally for gravity-like forces.
*   `coupling_rewind_proxy_body()` and `coupling_rewind_proxy_particle()`: Used by proxy couplers to prepare proxy velocities before a lagged proxy pass.
*   `coupling_harvest_proxy_wrenches()` and `coupling_harvest_proxy_particle_forces()`: Allow a destination solver to report feedback forces from solver-native contact or transfer data.
*   `coupling_prepare_proxy_contacts()`: Lets a destination solver filter or prepare proxy-local contacts before its step.
*   `coupling_eval_effective_mass()` and `coupling_eval_effective_mass_block()`: Enable a solver to provide endpoint effective mass instead of using raw model mass and inertia.

Force injection is handled by writing into public `state.body_f`, `state.particle_f`, and `control.joint_f` buffers, followed by a normal solver step.

Sources:
* `newton/_src/solvers/coupled/interface.py:1-40`
* `newton/tests/steel/test_coupled.py:13-19`

### Coupled Solver Workflow

The general workflow for coupled solvers involves:
1.  **Model Construction**: A single `newton.Model` is built containing all entities for the multiphysics simulation.
2.  **Solver Instantiation**: `SolverCoupled`, `SolverCoupledProxy`, or `SolverCoupledADMM` is instantiated with a list of `SolverCoupled.Entry` objects, each defining a sub-solver and its owned components.
3.  **Simulation Loop**: In each simulation step:
    *   The top-level coupled solver manages the distribution of state to sub-solvers.
    *   Sub-solvers perform their individual `step()` operations on their respective `ModelView`s.
    *   Coupling mechanisms (proxy or ADMM) exchange information and forces between sub-solvers.
    *   Results from owned components are reconciled back into the global `State`.

#### Coupled Solver Workflow Diagram

```mermaid
graph TD
    subgraph "Initialization"
        A["newton.ModelBuilder"] --> B["Build Global Model"]
        B --> C["SolverCoupled.Entry List"]
        C --> D["SolverCoupled / Proxy / ADMM"]
        D --> E["Create ModelView for each Entry"]
        E --> F["Instantiate Sub-Solvers (SolverMuJoCo, SolverSteel, SolverVBD)"]
    end

    subgraph "Simulation Loop (Each Step)"
        G["Global State (state_in)"] --> H["Distribute State to ModelViews"]
        H --> I1["Sub-Solver 1 (e.g. SolverSteel)"]
        H --> I2["Sub-Solver 2 (e.g. SolverVBD)"]
        I1 --> J1["Sub-Solver 1 Output"]
        I2 --> J2["Sub-Solver 2 Output"]
        J1 --> K["Coupling Mechanism (Proxy/ADMM)"]
        J2 --> K
        K --> I1
        K --> I2
        J1 --> L["Reconcile Owned Outputs"]
        J2 --> L
        L --> G
    end
```
Title: Coupled Solver Workflow
Sources:
* `newton/tests/steel/test_coupled.py:87-119`
* `newton/tests/test_admm_coupled_solver.py:136-158`

## `SolverCoupledProxy`

`SolverCoupledProxy` implements a lagged or staggered coupling approach. In this method, an object owned by one solver (the "source") is represented as a "proxy" in another solver (the "destination"). The destination solver solves its local problem against this proxy, and then feedback forces are returned to the source solver in a subsequent pass or iteration. This is suitable for one-way interactions that can converge over repeated lagged iterations.

### Proxy Coupling Mechanism

The `SolverCoupledProxy.Config` defines how proxies are set up. A `SolverCoupledProxy.Proxy` object specifies:
*   `source`: The name of the entry owning the original object.
*   `destination`: The name of the entry that will receive the proxy.
*   `bodies`, `joints`: The specific bodies and joints to be proxied.
*   `mass_scale`: A scaling factor for the proxy's virtual inertia.
*   `mode`: The coupling mode (e.g., `staggered` or `lagged`).
*   `proxy_relaxation`: A relaxation factor for proxy updates.
*   `collision_pipeline`: A custom collision pipeline for the proxy.

The destination solver receives a proxy body or particle with scaled virtual inertia. It then solves its local problem, and internal hooks are used to report feedback forces back to the source solver.

Sources:
* `newton/tests/steel/test_coupled.py:87-119`

### Example: Steel Rigid Bodies Coupled with VBD Cloth

As validated in `newton/tests/steel/test_coupled.py`, `SolverCoupledProxy` can combine a rigid body solver (`SolverSteel`) with a cloth or soft-body solver (`SolverVBD`) [newton/tests/steel/test_coupled.py:87-119](). 

In this setup:
*   A rigid box or assembly is managed by `SolverSteel` (`solve_mode="matrix_free"`).
*   A cloth grid or cable network is managed by `SolverVBD`.
*   Proxies bridge contact and momentum transfer between the rigid bodies and particles, maintaining patch friction history across iterations [newton/tests/steel/test_coupled.py:163-178]().

Sources:
* `newton/tests/steel/test_coupled.py:26-119`
* `newton/tests/steel/test_coupled.py:163-178`

## `SolverCoupledADMM`

`SolverCoupledADMM` implements a fixed-iteration ADMM (Alternating Direction Method of Multipliers) coupling approach. This method is used for coupling model-derived joints, attachments, and collision-detected contacts as ADMM constraints. It provides a more robust and convergent coupling for certain types of interactions compared to proxy coupling.

### ADMM Coupling Mechanism

The `SolverCoupledADMM.Config` specifies parameters for the ADMM iterations, including:
*   `iterations`: The number of ADMM iterations.
*   `rho`: The penalty parameter.
*   `gamma`: The relaxation parameter.
*   `baumgarte`: A Baumgarte stabilization factor.
*   `rigid_contact_matching`: Strategy for matching rigid contacts.
*   `contact_matching_pos_threshold`, `contact_matching_normal_dot_threshold`, `contact_matching_force_scale`: Parameters for contact matching.

The ADMM solver works by iteratively solving sub-problems for each solver and then updating Lagrange multipliers and auxiliary variables to enforce coupling constraints.

Sources:
* `newton/tests/test_admm_coupled_solver.py:120-158`

### Example: Rigid-VBD ADMM Coupled Solver

The `example_mujoco_vbd_admm_solver.py` and related tests demonstrate `SolverCoupledADMM` with rigid bodies interacting with VBD cloth or XPBD payloads [newton/tests/test_admm_coupled_solver.py:120-158]().

In these examples:
*   A MuJoCo solver (`mjc` entry) handles articulated robot arms or rigid primitives.
*   A VBD or XPBD solver handles deformable structures, cloths, or cable chains.
*   `SolverCoupledADMM` converts cross-solver couplings and contacts into ADMM constraints, ensuring high accuracy and preventing interpenetration during grasping and manipulation.

Sources:
* `newton/tests/test_admm_coupled_solver.py:120-158`
* `newton/examples/multiphysics/example_mujoco_franka_vbd_cable_admm_solver.py:155-188`

## Multiphysics Examples

Newton provides several examples demonstrating the use of coupled solvers for various multiphysics scenarios.

### MuJoCo, VBD, XPBD, and Steel Coupling

*   **Rigid-VBD Coupled Solver (`example_mujoco_vbd_coupled_solver.py`)**:
    *   **Description**: Rigid boxes and articulated chains (MuJoCo/Kamino/Steel) interact with cloth sheets and soft bodies (VBD). Contact forces from deformables feed back to rigid bodies via `SolverCoupledProxy`.
    *   **Key Features**: Demonstrates proxy coupling for rigid-deformable interaction, including soft body contacts.

*   **Rigid-XPBD Coupled Solver (`example_mujoco_xpbd_coupled_solver.py`)**:
    *   **Description**: Similar to the VBD example, but with cloth or payloads simulated by XPBD. Contact forces feed back to rigid bodies via proxy coupling.

*   **MuJoCo Franka + Rigid Chain ADMM Pick-and-Place (`example_mujoco_franka_vbd_cable_admm_solver.py`)**:
    *   **Description**: A Franka arm (MuJoCo) tracks an IK sequence while gripping a rigid payload chain (XPBD by default, VBD cable as an alternative). `SolverCoupledADMM` handles rigid-rigid contacts between the robot and payload across batched simulation worlds.
    *   **Key Features**: Demonstrates ADMM coupling for contact resolution, IK-driven robot control, and multi-world parallel scaling.

Sources:
* `newton/examples/multiphysics/example_mujoco_franka_vbd_cable_admm_solver.py:4-25`
* `newton/tests/steel/test_coupled.py:26-119`

### Cable and Rod Multiphysics Examples

*   **Cable Initial and Rest Poses (`example_cable_initial_rest_pose.py`)**:
    *   **Description**: Demonstrates cables with helical versus straight initial and structural-rest geometries, highlighting VBD rod material responses under bending and stretching.
    *   **Key Features**: Isolates angular material response from initial stretch using `newton.Rod` and `SolverVBD`.

Sources:
* `newton/examples/cable/example_cable_initial_rest_pose.py:4-23`

---

# Page: Steel Solver Examples

# Steel Solver Examples

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-colored-sleeping-mask-5b81e0c2.changed.md
- changelog/+steel-mesh-surface-velocity-3f1c9a2e.added.md
- changelog/+steel-propagation-torsion-d1c09061.added.md
- docs/concepts/simulation_tuning_solvers.rst
- newton/_src/solvers/steel/contact_torsion_device.py
- newton/_src/solvers/steel/kernels.py
- newton/_src/solvers/steel/sleeping.py
- newton/_src/solvers/steel/solver_steel.py
- newton/tests/steel/_fixtures.py
- newton/tests/steel/test_sleeping.py
- newton/tests/steel/test_torsion.py

</details>



## Purpose and Scope

This page documents the example patterns, test fixtures, and configuration options associated with `SolverSteel` in Newton [newton/_src/solvers/steel/solver_steel.py:26](). `SolverSteel` is a reduced-coordinate articulated rigid-body Projected Gauss-Seidel (PGS) solver designed for GPU-accelerated simulation on Warp. This document explains how the example test suites (such as determinism arm benchmarks and sleeping demos) exercise `SolverSteel` configuration parameters including solve modes, passive-island sleeping, persistent friction patches, and contact torsion.

Sources:
- `newton/_src/solvers/steel/solver_steel.py:26-26`
- `newton/tests/steel/test_sleeping.py:1-5`

---

## Steel Solver Configuration Overview

`SolverSteel` exposes numerous configuration options that balance performance, constraint accuracy, and physical behaviors. Examples and test fixtures configure these parameters via constructor arguments or model builder flags.

The primary configuration surfaces include:
- `solve_mode`: Controls whether the solver runs in `matrix_free` or split modes [newton/tests/steel/test_sleeping.py:42]().
- `enable_sleeping`: Activates passive-island sleeping subsystems (`_SleepState`) [newton/_src/solvers/steel/sleeping.py:4](), [newton/tests/steel/test_sleeping.py:43]().
- `friction_anchor_beta`: Controls persistent friction patch compliance [newton/tests/steel/test_sleeping.py:46]().
- `articulated_contact_response`: Selects contact propagation strategies such as `propagation` or `propagation_colored` [changelog/+steel-propagation-torsion-d1c09061.added.md:1]().
- `contact_torsion_device`: Enables device-side preparation for contact spin/torsion rows [changelog/+steel-propagation-torsion-d1c09061.added.md:1]().

```mermaid
graph TD
    subcode["Code Entity Space"]
    A["SolverSteel Constructor\n`newton.solvers.SolverSteel`"] --> B["Matrix-Free / Split Solver Loop\n`SolverSteel.step`"]
    A --> C["Sleeping Manager\n`_SleepState`\n`newton/_src/solvers/steel/sleeping.py`"]
    A --> D["Torsion & Friction Modules\n`enable_device_torsion`\n`newton/_src/solvers/steel/contact_torsion_device.py`"]
    C --> E["Union-Find Island Clustering\n`Sleeping Integration`"]
    
    sublang["Natural Language Space"]
    N1["Steel Configuration Options"] --> A
    N2["Sleeping Demos"] --> C
    N3["Determinism & Articulations"] --> B
```
*Figure 1: Bridge from Natural Language Configuration Concepts to `SolverSteel` Code Entities.*

Sources:
- `newton/_src/solvers/steel/solver_steel.py:26-26`
- `newton/_src/solvers/steel/sleeping.py:4-4`
- `newton/_src/solvers/steel/contact_torsion_device.py:3-13`
- `newton/tests/steel/test_sleeping.py:41-47`
- `changelog/+steel-propagation-torsion-d1c09061.added.md:1-1`

---

## Determinism Arms and Simulation Options

Determinism benchmarks and multi-articulation fixtures (such as four-bar linkages and articulated arms defined in `newton/tests/steel/_fixtures.py`) test `SolverSteel` under run-to-run determinism constraints [newton/tests/steel/_fixtures.py:71](). 

`SolverSteel` rejects models requiring gradients (`requires_grad=True`), ensuring that Warp kernel execution avoids tracking tape gradients, which stabilizes floating-point reduction order across runs [newton/_src/solvers/steel/kernels.py:19]().

Key parameters exercised in determinism and articulation examples:
- `iterations` and `velocity_iterations`: Set inner PGS constraint loop limits and velocity-only correction passes [newton/tests/steel/test_torsion.py:76]().
- `baumgarte`: Controls position error correction mixing factors [newton/tests/steel/test_torsion.py:78]().
- `contact_warmstart`: Reuses accumulated impulses across time steps, toggled off in precision-sensitive drop tests [newton/tests/steel/test_torsion.py:81]().

```mermaid
graph TD
    ModelInit["ModelBuilder Finalization\n`ModelBuilder.finalize`"] --> SetupSteel["SolverSteel Initialization\n`SolverSteel(...)`"]
    SetupSteel --> CheckGrad["Check `requires_grad == False`\n`newton/_src/solvers/steel/kernels.py`"]
    CheckGrad --> MatrixFree["Matrix-Free Propagation Path\n`pgs_solve_mf_loop`"]
    MatrixFree --> PGS["PGS Constraint Loop\n`pgs_solve_loop`"]
    PGS --> StateUpdate["State Propagation\n`State`"]
```
*Diagram 2: Execution Flow for Articulated Models in `SolverSteel`.*

Sources:
- `newton/_src/solvers/steel/solver_steel.py:26-26`
- `newton/_src/solvers/steel/kernels.py:19-21`
- `newton/tests/steel/_fixtures.py:71-124`
- `newton/tests/steel/test_torsion.py:73-85`

---

## Sleeping Demos and Passive-Island Mechanics

The Steel sleeping demo and unit tests (`newton/tests/steel/test_sleeping.py`) validate passive-island sleeping and collision-driven wake propagation [newton/tests/steel/test_sleeping.py:4](). 

### Implementation of `_SleepState`

When `enable_sleeping=True` is passed to `SolverSteel`, the solver allocates a `_SleepState` instance [newton/tests/steel/test_sleeping.py:43](), [newton/_src/solvers/steel/sleeping.py:19](). 
- **Thresholds**: Requires finite, positive `linear_threshold` and `angular_threshold`, alongside a `quiet_time` duration [newton/_src/solvers/steel/sleeping.py:21]().
- **Constraints**: Sleeping is restricted to non-differentiable rigid models without particle counts, contact warm-starting, or velocity-only iterations [newton/_src/solvers/steel/sleeping.py:25]().
- **Island Clustering**: Uses union-find island clustering to group connected bodies and articulations into sleep islands (`body_island`, `art_awake`, `root_awake`) [newton/_src/solvers/steel/sleeping.py:61]().

### Wake Propagation and External Forces

As demonstrated in `test_separated_boxes_sleep_and_force_wakes_one`, independent resting boxes transition to a sleeping state after satisfying velocity thresholds for the specified `quiet_time` [newton/tests/steel/test_sleeping.py:70](). 
- When an external force or NaN disturbance is applied to a sleeping body (`states[0].body_f`), the wake propagation pipeline detects the active wrench, wakes the associated island, and resumes dynamic integration [newton/tests/steel/test_sleeping.py:83]().
- Resetting the solver or modifying gravity via `model.set_gravity(...)` automatically forces a global wake state across all islands [newton/tests/steel/test_sleeping.py:108]().

Sources:
- `newton/_src/solvers/steel/sleeping.py:4-122`
- `newton/tests/steel/test_sleeping.py:41-120`

---

## Advanced Steel Example Subsystems: Friction, Torsion, and Surfaces

Advanced configuration examples in `SolverSteel` exercise specialized contact and friction sub-pipelines:

### Contact Torsion (Spin Friction)
Enabled via `articulated_contact_response="propagation"` or `"propagation_colored"`, combined with `contact_torsion_device=True` and `velocity_iterations=0` [changelog/+steel-propagation-torsion-d1c09061.added.md:1](). Contact torsion adds bounded angular rows per contact group about the surface normal, simulating spin resistance [newton/_src/solvers/steel/kernels.py:47](). Device-side preparation routines (`newton/_src/solvers/steel/contact_torsion_device.py`) manage buffer allocations and group budgets for these rows [newton/_src/solvers/steel/contact_torsion_device.py:3]().

### Mesh Surface Velocity
`SolverSteel` supports mesh surface velocities (`Mesh.enable_surface_velocity`) [changelog/+steel-mesh-surface-velocity-3f1c9a2e.added.md:1](). Static moving mesh belts correctly transport resting bodies across all friction modes and articulated contact responses. Persistent friction anchors automatically track moving surfaces, and surface motion keeps contacting bodies awake [changelog/+steel-mesh-surface-velocity-3f1c9a2e.added.md:1]().

Sources:
- `newton/_src/solvers/steel/kernels.py:47-49`
- `newton/_src/solvers/steel/contact_torsion_device.py:1-13`
- `changelog/+steel-propagation-torsion-d1c09061.added.md:1-1`
- `changelog/+steel-mesh-surface-velocity-3f1c9a2e.added.md:1-2`

---

# Page: Advanced Topics

# Advanced Topics

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PUBLICATIONS.md
- changelog/+vbd-tuning-guide-28b167cd.added.md
- docs/_static/custom.css
- docs/concepts/simulation_tuning.rst
- docs/concepts/simulation_tuning_vbd.rst
- docs/images/vbd_tuning_bag_stretch_sweep.gif
- docs/images/vbd_tuning_contact_distances.svg
- docs/images/vbd_tuning_dat_planar_truncation.svg
- docs/images/vbd_tuning_one_ring.svg
- docs/images/vbd_tuning_stack_contact_stiffness.gif
- docs/index.rst

</details>



This page covers advanced Newton Physics features and optimization techniques for experienced users that extend beyond basic simulation setup. These topics include efficient model updates, graph acceleration, high-fidelity contact models, differentiable simulation, tuning workflows, and determinism guarantees.

## Domain Randomization with notify_model_changed

Newton supports efficient domain randomization for Reinforcement Learning (RL) and robust control through a targeted notification system. When model parameters such as mass, friction, or joint gains are modified, the `notify_model_changed` method alerts solvers to recompute internal caches and auxiliary data without requiring a full model reconstruction. This is coordinated via `ModelFlags` to specify precisely which properties have changed.

For details, see [Domain Randomization with notify_model_changed](#9.1).

Sources: [newton/_src/sim/__init__.py:15-15](), [newton/_src/sim/model.py:36-40]()

## CUDA Graph Optimization

To eliminate Python overhead and kernel launch latency in repeated simulations, Newton supports CUDA graph capture. This allows an entire simulation substep or a sequence of steps to be recorded using `wp.ScopedCapture` and replayed as a single GPU operation via `wp.capture_launch`, significantly increasing throughput for massive parallel environments. Solvers such as `SolverMuJoCo` and `SolverXPBD` implement capture-safety rules to support this acceleration.

For details, see [CUDA Graph Optimization](#9.2).

### CUDA Graph Capture Workflow
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        START["StartScopedCapture"]
        LOOP["SubstepLoop"]
        END["EndScopedCapture"]
    end

    subgraph "CodeEntitySpace"
        WP_CAPTURE["wp.ScopedCapture()"]
        SOLVER_STEP["SolverBase.step()"]
        GRAPH_OBJ["capture.graph"]
        LAUNCH["wp.capture_launch(graph)"]
    end

    START --> WP_CAPTURE
    LOOP --> SOLVER_STEP
    END --> GRAPH_OBJ
    GRAPH_OBJ --> LAUNCH
```

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:156-163]()

## Performance Optimization and Profiling

Experienced users can tune solver iterations, line-search parameters, and GPU utilization to find the optimal balance between physical accuracy and wall-clock time. Solvers provide options such as convergence tolerances and iteration counts. Newton also supports batched operations for multi-world simulation to maximize GPU occupancy.

For details, see [Performance Optimization and Profiling](#9.3).

| Optimization Target | Code Entity | Purpose |
|---------------------|-------------|---------|
| Solver Convergence | `tolerance`, `iterations` | Balance accuracy vs. speed [docs/solvers/mujoco.rst:107-109]() |
| Line Search | `ls_iterations`, `ls_tolerance` | Improve stability in complex contacts [docs/solvers/mujoco.rst:107-109]() |
| Collision Batching | `ModelBuilder.replicate()` | Parallel environment simulation [newton/_src/sim/builder.py:25-25]() |
| Contact Capacity | `shape_pairs_max` | Cap candidate-pair buffers in `CollisionPipeline` [newton/_src/sim/collide.py:100-100]() |

Sources: [docs/solvers/mujoco.rst:107-109](), [newton/_src/sim/builder.py:25-25](), [newton/_src/sim/collide.py:100-100]()

## Hydroelastic Contact Model

Newton integrates hydroelastic contact models for high-fidelity interaction, particularly useful for soft-object manipulation and compliant grasping. This model computes contact forces by intersecting Signed Distance Field (SDF) volumes rather than relying on point-based approximations, providing continuous force and moment distributions across contact patches.

For details, see [Hydroelastic Contact Model](#9.4).

Sources: [newton/__init__.py:51-51]()

## Collision Filtering and Groups

In complex scenes or multi-world simulations, fine-grained control over which objects interact is critical. Newton's `CollisionPipeline` uses bitmasks, group IDs, and filtering pairs to enable or disable collisions between specific sets of shapes using `ShapeFlags` and `add_shape_collision_filter_pair`.

For details, see [Collision Filtering and Groups](#9.5).

### Collision Pipeline Mapping
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        S1["ShapeA"]
        S2["ShapeB"]
        RULE["FilterRule"]
    end

    subgraph "CodeEntitySpace"
        FLAGS["ShapeFlags.COLLIDE_SHAPES"]
        FILTER["Model.shape_collision_filter_pairs"]
        MASK["geom_conaffinity / geom_contype"]
        PIPE["CollisionPipeline.collide()"]
    end

    S1 --> FLAGS
    S2 --> FLAGS
    RULE --> FILTER
    FLAGS --> PIPE
    FILTER --> PIPE
    MASK --> PIPE
```

Sources: [newton/__init__.py:57-57](), [newton/__init__.py:80-80](), [newton/_src/sim/model.py:36-40](), [newton/_src/sim/builder.py:189-192]()

## Differentiable Simulation and Gradient Computation

Newton exposes the underlying differentiability of the Warp execution framework, allowing for gradient-based optimization of initial conditions, control policies, and physical parameters. By using `wp.Tape()`, users can backpropagate through entire simulation trajectories across rigid body, cloth, and MPM physics modules.

For details, see [Differentiable Simulation and Gradient Computation](#9.6).

Sources: [newton/_src/sim/__init__.py:4-4]()

## Simulation Tuning Guide

Newton provides a symptom-driven diagnostic workflow for tuning physics simulations. This includes adjusting contact parameters, tolerances, and per-solver configuration knobs for backends like MuJoCo, VBD, and Steel to address issues such as persistent penetration, jitter, or explosive motion.

For details, see [Simulation Tuning Guide](#9.7).

Sources: [docs/solvers/mujoco.rst:107-109]()

## Determinism

To ensure reproducible research and reliable debugging, Newton provides determinism guarantees via `wp.DeterministicMode.RUN_TO_RUN`. This controls atomic operations and parallel reduction behaviors within Warp kernels, accompanied by cross-solver determinism test suites.

For details, see [Determinism](#9.8).

Sources: [docs/concepts/determinism.rst:1-10]()

---

# Page: Domain Randomization with notify_model_changed

# Domain Randomization with notify_model_changed

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjw-batch-geom-aabb-7c1e4a2b.fixed.md
- newton/_src/solvers/kamino/_src/core/conversions.py
- newton/_src/solvers/mujoco/kernels.py
- newton/_src/solvers/mujoco/solver_mujoco.py
- newton/tests/kamino/test_kamino_core_shapes.py
- newton/tests/kamino/test_kamino_solver_kamino_notify.py
- newton/tests/kamino/utils/print.py
- newton/tests/test_mujoco_force_properties.py
- newton/tests/test_mujoco_solver.py

</details>



## Purpose and Scope

This page documents Newton's dynamic model update system, which enables domain randomization for reinforcement learning by allowing efficient modification of model properties during simulation without recreating the solver. This system is essential for sim-to-real transfer, where varying physical properties helps policies generalize to real-world conditions.

**Related pages:**
- For solver architecture and initialization, see [2.3.1. MuJoCo Solver Integration]()
- For custom attributes that can be randomized, see [2.7. Custom Attributes System]()
- For the solver API in general, see [2.3. Physics Solver Architecture]()

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:1-192](), [newton/tests/test_mujoco_solver.py:1-175]()

## Overview

The `notify_model_changed` method allows you to update model properties after solver initialization and inform the solver which properties have changed. The solver then efficiently synchronizes only the modified data with its internal backend (e.g., MuJoCo) without requiring full re-initialization [newton/_src/solvers/mujoco/solver_mujoco.py:1-192](). This mechanism is implemented in `SolverBase` and overridden by specific solvers.

**Key benefits:**
- **Performance**: Update only changed properties, not the entire model.
- **Flexibility**: Randomize different property types independently.
- **Multi-world support**: Updates apply to all parallel environments simultaneously [newton/tests/test_mujoco_force_properties.py:29-60]().

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:1-192](), [newton/tests/test_mujoco_force_properties.py:29-60]()

## SolverNotifyFlags

The `SolverNotifyFlags` enum defines which property categories can be updated. Multiple flags can be combined using bitwise OR (`|`).

| Flag | Properties Affected | Example Use Case |
|------|---------------------|------------------|
| `BODY_INERTIAL_PROPERTIES` | `body_mass`, `body_com`, `body_inertia`, `body_inv_mass`, `body_inv_inertia`, custom attributes like `mujoco.gravcomp` | Randomize robot link masses and inertias |
| `JOINT_PROPERTIES` | `joint_X_p`, `joint_X_c`, `joint_q` (initial positions), `joint_parent_xform` | Adjust joint frame transforms, animate root joint transforms |
| `JOINT_DOF_PROPERTIES` | `joint_armature`, `joint_friction`, `joint_effort_limit`, `joint_velocity_limit`, `joint_target_ke`, `joint_target_kd`, `joint_limit_ke`, `joint_limit_kd`, `joint_limit_lower`, `joint_limit_upper`, custom attributes like `mujoco.solimplimit` | Randomize joint damping and limits |
| `SHAPE_PROPERTIES` | `shape_transform`, `shape_scale`, `shape_collision_radius`, `shape_material_mu`, `shape_material_ke`, `shape_material_kd`, `shape_material_torsional_friction`, `shape_material_rolling_friction`, custom attributes like `mujoco.geom_solimp` | Randomize friction coefficients and contact parameters |
| `MODEL_PROPERTIES` | `gravity`, other global parameters | Vary gravity magnitude or direction |
| `EQUALITY_CONSTRAINT_PROPERTIES` | Equality constraint parameters, custom attributes like `mujoco.eq_solref` | Adjust constraint stiffness |
| `ALL` | All of the above | Full model randomization |

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:1-192](), [newton/tests/test_mujoco_force_properties.py:62-106]()

## Usage Pattern

The standard workflow for domain randomization involves modifying the `Model` arrays and calling `notify_model_changed` on the solver instance.

```python
# 1. Create model and solver
model = builder.finalize()
solver = SolverMuJoCo(model)
state_in = model.state()
state_out = model.state()

# 2. Training loop
for episode in range(num_episodes):
    # 3. Randomize model properties in Newton's Model arrays
    new_masses = np.random.uniform(0.5, 2.0, size=model.body_count)
    model.body_mass.assign(new_masses)
    
    new_friction = np.random.uniform(0.3, 1.5, size=model.joint_dof_count)
    model.joint_friction.assign(new_friction)
    
    # 4. Notify solver to sync these specific changes to the backend
    solver.notify_model_changed(
        SolverNotifyFlags.BODY_INERTIAL_PROPERTIES | 
        SolverNotifyFlags.JOINT_DOF_PROPERTIES
    )
    
    # 5. Reset state and run episode
    state_in.clear_forces()
    for step in range(episode_steps):
        solver.step(state_in, state_out, control, contacts, dt)
        state_in, state_out = state_out, state_in
```

Sources: [newton/tests/test_mujoco_solver.py:117-144](), [newton/tests/test_mujoco_force_properties.py:62-106]()

## Data Flow for Dynamic Updates

The following diagram illustrates how updates flow from the `Model` to the backend via specific kernels.

Title: "Model Update Data Flow"
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        UserMod["ModifyModelArrays"]
        UserNotify["CallNotifyModelChanged"]
    end

    subgraph "NewtonModelSpace"
        M_Mass["model.body_mass"]
        M_Inertia["model.body_inertia"]
        M_Friction["model.joint_friction"]
        M_JointXform["model.joint_parent_xform"]
    end

    subgraph "SolverLogicCodeEntitySpace"
        S_Notify["SolverMuJoCo.notify_model_changed"]
        S_Inertial["SolverMuJoCo._update_model_inertial_properties"]
        S_DOF["SolverMuJoCo._update_joint_dof_properties"]
        S_Joint["SolverMuJoCo._update_joint_properties"]
    end

    subgraph "WarpKernels"
        K_Mass["update_body_mass_ipos_kernel"]
        K_Inertia["update_body_inertia_kernel"]
        K_DOF["update_dof_properties_kernel"]
        K_JointXform["update_joint_properties_kernel"]
    end

    subgraph "BackendMjWModel"
        B_Mass["mjw_model.body_mass"]
        B_Ipos["mjw_model.body_ipos"]
        B_Inertia["mjw_model.body_inertia"]
        B_Friction["mjw_model.dof_frictionloss"]
        B_JointXform["mjw_model.jnt_qpos0"]
    end

    UserMod --> M_Mass
    UserMod --> M_Inertia
    UserMod --> M_Friction
    UserMod --> M_JointXform
    
    UserNotify --> S_Notify
    
    S_Notify -->|BODY_INERTIAL_PROPERTIES| S_Inertial
    S_Notify -->|JOINT_DOF_PROPERTIES| S_DOF
    S_Notify -->|JOINT_PROPERTIES| S_Joint
    
    S_Inertial --> K_Mass
    S_Inertial --> K_Inertia
    S_DOF --> K_DOF
    S_Joint --> K_JointXform
    
    K_Mass --> B_Mass
    K_Mass --> B_Ipos
    K_Inertia --> B_Inertia
    K_DOF --> B_Friction
    K_JointXform --> B_JointXform
```

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:1-192](), [newton/_src/solvers/mujoco/kernels.py:1-125]()

## Code Entity Mapping

This diagram maps specific Newton properties to their counterparts in the MuJoCo backend through the solver's update methods.

Title: "Property Mapping to Backend"
```mermaid
graph LR
    subgraph "NewtonModel"
        M1["model.body_mass"]
        M2["model.body_com"]
        M3["model.body_inertia"]
        M4["model.joint_armature"]
        M5["model.joint_friction"]
        M6["model.shape_material_mu"]
        M7["model.mujoco.gravcomp"]
        M8["model.joint_parent_xform"]
        M9["model.joint_child_xform"]
    end
    
    subgraph "UpdateMethods"
        S1["SolverMuJoCo.notify_model_changed"]
        S2["_update_model_inertial_properties"]
        S3["_update_joint_dof_properties"]
        S4["_update_geom_properties"]
        S5["_update_joint_properties"]
    end
    
    subgraph "MuJoCoWarp"
        B1["mjw_model.body_mass"]
        B2["mjw_model.body_ipos"]
        B3["mjw_model.body_inertia"]
        B4["mjw_model.body_iquat"]
        B5["mjw_model.dof_armature"]
        B6["mjw_model.dof_frictionloss"]
        B7["mjw_model.geom_friction"]
        B8["mjw_model.body_gravcomp"]
        B9["mjw_model.jnt_qpos0"]
        B10["mjw_model.jnt_qpos0_quat"]
    end
    
    M1 --> S1
    M2 --> S1
    M3 --> S1
    M4 --> S1
    M5 --> S1
    M6 --> S1
    M7 --> S1
    M8 --> S1
    M9 --> S1
    
    S1 -->|BODY_INERTIAL_PROPERTIES| S2
    S1 -->|JOINT_DOF_PROPERTIES| S3
    S1 -->|SHAPE_PROPERTIES| S4
    S1 -->|JOINT_PROPERTIES| S5
    
    S2 --> B1
    S2 --> B2
    S2 --> B3
    S2 --> B4
    S2 --> B8
    S3 --> B5
    S3 --> B6
    S4 --> B7
    S5 --> B9
    S5 --> B10
```

Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:1-192](), [newton/_src/solvers/mujoco/kernels.py:1-125]()

## Detailed Property Support

### Body Inertial Properties

Update body mass, center of mass, inertia tensors, and gravity compensation [newton/_src/solvers/mujoco/kernels.py:1-125](). 

**Coordinate transformations:** Newton's center of mass (`body_com`) is transformed to MuJoCo's `body_ipos` based on the model's coordinate frame conventions [newton/_src/solvers/mujoco/kernels.py:1-125](). 

**Inertia Tensors:** Newton stores full 3x3 inertia matrices. The `update_body_inertia_kernel` extracts principal moments and axes [newton/_src/solvers/mujoco/kernels.py:1-125]().

Sources: [newton/_src/solvers/mujoco/kernels.py:1-125](), [newton/tests/test_mujoco_solver.py:146-175]()

### Joint DOF Properties

Update joint-level parameters such as armature, friction, and effort limits.

**Indexing:** These properties are per-DOF (Degree of Freedom). The solver uses model indexing to map joint-level Newton properties to flattened DOF arrays [newton/_src/solvers/mujoco/solver_mujoco.py:1-192]().

Sources: [newton/_src/solvers/mujoco/kernels.py:1-125](), [newton/tests/test_mujoco_force_properties.py:62-106]()

### Joint Properties

Update joint frame transforms (`joint_X_p`, `joint_X_c`) and initial joint positions (`joint_q`) [newton/_src/solvers/mujoco/kernels.py:1-125]().

Sources: [newton/_src/solvers/mujoco/kernels.py:1-125]()

### Shape Properties

Update collision shape parameters including friction coefficients and contact stiffness [newton/_src/solvers/mujoco/kernels.py:1-125]().

Sources: [newton/_src/solvers/mujoco/kernels.py:1-125](), [newton/tests/test_mujoco_solver.py:78-144]()

## Performance and Optimization

### CUDA Graph Compatibility

Updates via `notify_model_changed` involve kernel launches and are therefore **not compatible** with CUDA graph capture if they occur *inside* the captured region [newton/tests/test_mujoco_force_properties.py:62-106](). 

**Recommended Workflow:**
1. Randomize properties and call `notify_model_changed`.
2. Capture the simulation loop into a CUDA graph.
3. Replay the graph for multiple steps with fixed randomized properties.

Sources: [newton/tests/test_mujoco_force_properties.py:62-106](), [newton/_src/solvers/mujoco/solver_mujoco.py:1-192]()

### Batching and Multi-World

When using multi-world simulation, model arrays contain entries for all worlds. The solver kernels handle batched updates efficiently across all parallel environments [newton/tests/test_mujoco_force_properties.py:29-60]().

Sources: [newton/tests/test_mujoco_force_properties.py:29-60](), [newton/_src/solvers/mujoco/solver_mujoco.py:1-192]()

---

# Page: CUDA Graph Optimization

# CUDA Graph Optimization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-4d1f7c62.added.5.md
- changelog/+steel-constraint-status-snapshot-2a7c9e41.added.md
- changelog/+steel-mfgs-dense-row-latency-9c4d1e72.changed.md
- changelog/+steel-mfgs-row-phase-0827dad1.changed.md
- changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md
- changelog/5022.added.md
- docs/solvers/vbd.rst
- newton/_src/solvers/steel/contact_torsion.py
- newton/_src/solvers/vbd/solver_vbd.py
- newton/tests/steel/test_capacity.py
- newton/tests/steel/test_contacts.py
- newton/tests/test_solver_vbd.py

</details>



## Purpose and Scope

This document explains how to use CUDA graphs in Newton to maximize GPU performance by eliminating kernel launch overhead. CUDA graph capture allows Newton to record a sequence of GPU operations once and replay them repeatedly with minimal CPU involvement. This page covers CUDA graph capture patterns, solver-specific integration rules, and capture-safety constraints for advanced solvers like `SolverVBD` and `SolverSteel`.

**Sources:** [docs/tutorials/01_robotics.ipynb:30-33](), [docs/solvers/vbd.rst:119-128](), [changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md:1]()

---

## CUDA Graph Fundamentals

CUDA graphs capture a sequence of GPU kernels and their dependencies into a replayable execution graph. Instead of launching kernels individually from the CPU (which incurs driver and synchronization overhead), the entire graph is launched as a single operation.

### Performance Benefits

| Benefit | Description |
|---------|-------------|
| **Reduced Launch Overhead** | Eliminates per-kernel CPU→GPU synchronization costs. |
| **Fixed Memory Addresses** | Pre-allocated device memory enables faster execution via optimized driver paths. |
| **Batched Submission** | Entire operation sequence submitted as one unit to the GPU command processor. |
| **Predictable Performance** | Removes variability from CPU-side kernel launch timing. |

### Prerequisites

CUDA graphs in Newton require:
1. **CUDA-capable device**: `wp.get_device().is_cuda` must be `True`.
2. **Memory pool support**: `wp.is_mempool_enabled(device)` must be `True`.
3. **Fixed memory layout**: No dynamic allocations can occur inside the captured block.

**Sources:** [docs/tutorials/01_robotics.ipynb:30-33]()

---

## Capture and Replay Pattern

The following diagram illustrates the lifecycle of a CUDA graph within a Newton simulation loop, linking high-level concepts directly to Warp and solver code entities.

**Diagram: CUDA Graph Lifecycle and Code Mapping**
```mermaid
graph TB
subgraph "Initialization & Capture"
    A["wp.is_mempool_enabled(device)"] --> B["wp.ScopedCapture()"]
    B --> C["SolverVBD.step() / SolverSteel.step()"]
    C --> D["wp.Capture.graph"]
end

subgraph "Simulation Loop Replay"
    E["State / Control Buffer Update"] --> F["wp.capture_launch(graph)"]
    F --> G["GPU Execution"]
    G --> E
end

D --> E
```
**Sources:** [docs/tutorials/01_robotics.ipynb:30-33](), [docs/solvers/vbd.rst:119-128]()

### Implementation Example

The standard pattern for CUDA graph optimization in Newton follows this structure:

```python
device = wp.get_device()
use_cuda_graph = device.is_cuda

if use_cuda_graph:
    with wp.ScopedCapture() as capture:
        for _ in range(sim_substeps):
            solver.step(state_in, state_out, control, contacts, sim_dt)
            state_in, state_out = state_out, state_in
    substep_graph = capture.graph

if use_cuda_graph and substep_graph:
    wp.capture_launch(substep_graph)
```

**Sources:** [docs/tutorials/01_robotics.ipynb:30-33]()

---

## Solver and Actuator Optimization

A key feature of Newton's CUDA graph support is the ability to capture complex simulation pipelines, including solver internal updates, collision detection, and actuator logic.

**Diagram: Entity Association - Actuator and Solver Capture**
```mermaid
classDiagram
    class ScopedCapture {
        +__enter__()
        +__exit__()
    }
    class SolverVBD {
        +step(state_in, state_out, control, contacts, dt)
    }
    class SolverSteel {
        +step(state_in, state_out, control, contacts, dt)
    }
    class CollisionPipeline {
        +collide(state, contacts)
    }

    ScopedCapture ..> SolverVBD : "Captures step()"
    ScopedCapture ..> SolverSteel : "Captures step()"
    SolverVBD --> CollisionPipeline : "Uses contacts"
    SolverSteel --> CollisionPipeline : "Uses contacts"
```
**Sources:** [docs/solvers/vbd.rst:119-128](), [newton/tests/steel/test_capacity.py:32-48]()

---

## Capture-Safety Rules in VBD and Steel

Certain solvers impose strict pre-allocation and execution constraints to remain CUDA-graph-safe.

### VBD Capture-Safety (`SolverVBD`)
When using CUDA graph capture with `SolverVBD`:
1. **Contact Pre-sizing**: Body-body contact state must be pre-sized from the pipeline's published rigid contact maximum, and body-particle contact state from the particle-shape pair count [docs/solvers/vbd.rst:119-128]().
2. **Memory Pool**: If contacts grow during capture, Warp's stream-ordered memory pool must be enabled; otherwise, the solver raises an error requiring pre-sizing [docs/solvers/vbd.rst:119-128]().
3. **Warm-start Buffers**: When `rigid_contact_history=True`, warm-start buffers must be allocated prior to capture by initializing the `CollisionPipeline` before the solver (or running an uncaptured warm-up step) [docs/solvers/vbd.rst:119-128]().

### Steel Capture-Safety (`SolverSteel`)
When using CUDA graph capture with `SolverSteel`:
1. **Watermark Restrictions**: Calling `SolverSteel.constraint_row_watermarks()` during CUDA graph capture with `row_watermark=True` raises a `RuntimeError` because it performs a host read of device memory, which invalidates active graph captures [changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md:1]().
2. **Contact Torsion**: Experimental contact torsion utilizes device preparation routines (`contact_torsion_device`) that support CUDA graph capture natively without host-side intervention [changelog/+steel-4d1f7c62.added.5.md:1]().

**Sources:** [docs/solvers/vbd.rst:119-128](), [changelog/+steel-row-watermarks-capture-4c9e2b71.fixed.md:1](), [changelog/+steel-4d1f7c62.added.5.md:1]()

---

## Memory Allocation Constraints and Notification

CUDA graphs are static. Any operation performing a new memory allocation will cause capture failure or graph invalidation.

| Property Change | Notification Method | Capture Impact |
| :--- | :--- | :--- |
| **Joint/Body Topology** | `notify_model_changed` | **Requires Re-capture** due to altered kernel dimensions [docs/tutorials/01_robotics.ipynb:30-33](). |
| **Solver Options** | `update_solver_options_kernel` | **Compatible** if tolerances or iteration counts change without structural shifts [docs/tutorials/01_robotics.ipynb:30-33](). |
| **Dynamic State** | `State.joint_q` updates | **Fully Compatible**; operates on pre-allocated buffers [docs/tutorials/01_robotics.ipynb:30-33](). |

**Sources:** [docs/tutorials/01_robotics.ipynb:30-33]()

---

# Page: Performance Optimization and Profiling

# Performance Optimization and Profiling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv/benchmarks/simulation/bench_cloth.py
- asv/tests/test_benchmark_simulation.py
- newton/_src/solvers/kamino/_src/utils/profiles.py

</details>



## Purpose and Scope

This document covers performance optimization techniques, benchmarking infrastructure, and profiling tools for Newton simulations. Topics include solver configuration tuning, device selection, performance profiling via Airspeed Velocity (ASV), and advanced metrics tracking. For CUDA graph optimization specifically (which eliminates kernel launch overhead in repeated simulations), see [9.2 CUDA Graph Optimization](). For multi-world simulation architecture and batching strategies, see [2.6 Multi-World Simulation and Batching]().

Sources: [asv/benchmarks/simulation/bench_mujoco.py:22-24](), [asv/benchmarks/simulation/bench_cloth.py:1-20]()

---

## Solver Configuration and Tuning

### Iteration Counts and Limits

Physics solvers balance accuracy and performance through iteration parameters and constraint capacities. The `SolverMuJoCo` class exposes parameters that control solver convergence, search steps, and memory allocations for constraints and contact pairs [asv/benchmarks/benchmark_mujoco.py:116-177]().

| Parameter | Type | Description |
|-----------|------|-------------|
| `njmax` | `int` | Maximum number of scalar constraints (contacts + equality) [asv/benchmarks/benchmark_mujoco.py:120-120]() |
| `nconmax` | `int` | Maximum number of contact pairs [asv/benchmarks/benchmark_mujoco.py:121-121]() |
| `iterations` | `int` | Maximum solver iterations per physics step |
| `ls_iterations` | `int` | Maximum line search iterations for Newton-Raphson solver |

The benchmarking suite defines model-specific capacity limits to optimize memory footprints and execution throughput [asv/benchmarks/benchmark_mujoco.py:116-177]():
*   **Humanoid**: `njmax=80`, `nconmax=25` [asv/benchmarks/benchmark_mujoco.py:120-121]()
*   **G1 Humanoid**: `njmax=210`, `nconmax=35` [asv/benchmarks/benchmark_mujoco.py:128-129]()
*   **Kitchen Scene**: `njmax=3800`, `nconmax=900` [asv/benchmarks/benchmark_mujoco.py:169-170]()

Sources: [asv/benchmarks/benchmark_mujoco.py:116-177](), [asv/benchmarks/simulation/bench_mujoco.py:26-41]()

### Solver-Specific Options and Friction Models

Newton supports selecting solver backends and algorithmic configurations tailored to rigid, soft-body, or deformable dynamics [asv/benchmarks/benchmark_mujoco.py:116-177]():

| Option | Values | Impact |
|--------|--------|--------|
| `solver` | `"newton"`, `"cg"` | `"newton"` provides high accuracy for multi-body constraint resolution [asv/benchmarks/benchmark_mujoco.py:118-118]() |
| `integrator` | `"implicitfast"` | Preferred integration scheme for stable, high-speed execution [asv/benchmarks/benchmark_mujoco.py:119-119]() |
| `cone` | `"pyramidal"`, `"elliptic"` | `"pyramidal"` improves speed; `"elliptic"` improves physical accuracy [asv/benchmarks/benchmark_mujoco.py:122-165]() |

Sources: [asv/benchmarks/benchmark_mujoco.py:116-177]()

---

## Device Selection and Memory Management

### GPU vs CPU Execution

Newton relies on NVIDIA Warp for GPU acceleration. Minimum hardware requirements include a Compute Capability 5.0+ GPU and Driver 545+ [docs/guide/installation.rst:33-38]().

*   **GPU (Default)**: Optimized for parallel multi-world simulations. Benchmarks use `@skip_benchmark_if(wp.get_cuda_device_count() == 0)` to verify device presence [asv/benchmarks/setup/bench_model.py:48-48]().
*   **CPU**: Used primarily for debugging, unit testing, and fallback baseline measurement, configured via `wp.ScopedDevice("cpu")` [asv/benchmarks/setup/bench_model.py:193-193]().

### Memory Profiling and Model Finalization

Memory usage, particularly during heavy allocation phases like `ModelBuilder.finalize()`, is tracked via `peakmem_` benchmarks [asv/benchmarks/setup/bench_model.py:190-200]().

```python
def peakmem_initialize_model_cpu(self, robot, world_count):
    gc.collect()
    with wp.ScopedDevice("cpu"):
        builder = Example.create_model_builder(robot, world_count, randomize=True, seed=123)
        model = builder.finalize() # Measures peak RAM consumption
    del model
```

Sources: [docs/guide/installation.rst:33-41](), [asv/benchmarks/setup/bench_model.py:190-200]()

---

## Benchmarking with Airspeed Velocity (ASV)

Newton uses [Airspeed Velocity](https://asv.readthedocs.io/) to track regression and throughput across simulation backends [AGENTS.md:27-29](). The test suite uses isolated process discovery (`TestSimulationBenchmarks._discover_benchmarks`) to load benchmarks without polluting global Warp configurations [asv/tests/test_benchmark_simulation.py:63-105]().

### Performance Metrics Tracked

1.  **Throughput**: Measured in `Hz` (steps per second) or `ms/step` [asv/benchmarks/simulation/bench_mujoco.py:164-180]()
2.  **Real-Time Factor (RTF)**: Ratio of simulated time to wall-clock time [asv/benchmarks/simulation/bench_mujoco.py:189-194]()
3.  **Solver Convergence**: Tracked via `solver_niter_mean` and `solver_niter_max` [asv/benchmarks/simulation/bench_mujoco.py:30-40]()
4.  **Stability**: Tracked via `step_time_cv_pct` (coefficient of variation) to flag timing jitter [asv/benchmarks/simulation/bench_mujoco.py:181-187]()

### Benchmark Association Diagram

```mermaid
graph TD
    subgraph "Benchmark Runner Space"
        ASV_Runner["asv_runner.discovery.disc_benchmarks"]
        TestSim["TestSimulationBenchmarks._discover_benchmarks"]
    end

    subgraph "Newton Code Space"
        Example_Class["Example Class (benchmark_mujoco.Example)"]
        Metrics["benchmark_metrics.SimulationMetrics"]
        Validator["benchmark_metrics.validate_simulation_state"]
        Tracer["newton.utils.EventTracer"]
    end

    ASV_Runner --> TestSim
    TestSim --> Example_Class
    Example_Class --> Metrics
    Metrics --> Validator
    Example_Class --> Tracer
```
Sources: [asv/tests/test_benchmark_simulation.py:67-105](), [asv/benchmarks/simulation/bench_mujoco.py:22-40]()

---

## Profiling and Throughput Analysis

### EventTracer and Performance Profiles

The `EventTracer` utility (`newton.utils`) provides instrumentation to measure specific execution intervals inside a simulation step [asv/benchmarks/benchmark_mujoco.py:24-24](). Additionally, for multi-solver comparisons, the `PerformanceProfile` class (`newton._src.solvers.kamino._src.utils.profiles.PerformanceProfile`) computes performance profiles based on Dolan-Moré ratios [newton/_src/solvers/kamino/_src/utils/profiles.py:68-115]():

$$\rho_s(\tau) = \frac{1}{|P|} \left| \left\{ p \in P : r_{p,s} \le \tau \right\} \right|$$

### Throughput Execution Flow

```mermaid
sequenceDiagram
    participant B as "bench_mujoco.py"
    participant E as "Example"
    participant S as "SolverMuJoCo"
    participant W as "Warp (GPU)"

    B->>E: "step()"
    activate E
    E->>S: "step(state_0, state_1, ...)"
    activate S
    S->>W: "Launch Physics Kernels"
    W-->>S: "Kernels Finished"
    deactivate S
    E-->>B: "Step Complete"
    deactivate E
    B->>B: "time.perf_counter() synchronization"
```
Sources: [asv/benchmarks/simulation/bench_mujoco.py:195-202](), [asv/benchmarks/simulation/bench_quadruped_xpbd.py:44-49]()

---

## Performance Best Practices

1.  **Warm-up Iterations**: Execute warm-up steps before gathering timing statistics to account for JIT kernel compilation and memory residency. Benchmarks typically default to 60 warm-up cycles [asv/benchmarks/simulation/bench_mujoco.py:134-162]().
2.  **CUDA Graph Capture**: For repetitive control loops (e.g., reinforcement learning policy rollouts), enable `use_cuda_graph=True` to bypass Python launch overhead [asv/benchmarks/simulation/bench_mujoco.py:63-63]().
3.  **Headless Rendering**: When profiling pure simulation throughput, use `ViewerNull` or run with `ViewerGL(headless=True)` to prevent window presentation from acting as a bottleneck [asv/benchmarks/simulation/bench_cloth.py:22-22](), [asv/benchmarks/setup/bench_model.py:103-103]().
4.  **Separating Compilation from Execution**: Leverage dedicated setup benchmarks (`FastInitializeModel`) to isolate model compilation time from runtime dynamics [asv/benchmarks/setup/bench_model.py:160-189]().

Sources: [asv/benchmarks/simulation/bench_mujoco.py:134-162](), [asv/benchmarks/simulation/bench_cloth.py:22-22](), [asv/benchmarks/setup/bench_model.py:160-189]()

---

# Page: Hydroelastic Contact Model

# Hydroelastic Contact Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+body-pair-contact-reduction-6c1d2e8a.added.md
- changelog/+small-hull-refinement-4bc239d1.fixed.md
- changelog/+steel-colored-contact-compliance-3f8a62c1.added.md
- changelog/5063.fixed.md
- docs/concepts/collisions.rst
- docs/concepts/determinism.rst
- newton/_src/geometry/contact_reduction_body_pairs.py
- newton/_src/geometry/contact_reduction_global.py
- newton/_src/geometry/narrow_phase.py
- newton/_src/sim/contacts.py
- newton/_src/solvers/coupled/solver_coupled.py
- newton/_src/solvers/featherstone/solver_featherstone.py
- newton/_src/solvers/steel/contact_compliance.py
- newton/tests/steel/test_compliance.py
- newton/tests/test_coupled_solver.py

</details>



## Purpose and Scope

Newton's hydroelastic contact model treats colliding surfaces as compliant bodies rather than rigid objects. This approach generates distributed forces across contact patches, providing superior stability for manipulation tasks, complex mesh-mesh intersections, and scenarios where discrete point contacts would lead to jitter or numerical instability. By sampling contacts across the contact surface, it improves fidelity in torsional friction and force distribution [docs/concepts/collisions.rst:17-19]().

For information about rigid point-based contact detection, see Collision Detection and Contact Handling. For solver-specific contact handling, see Physics Solver Architecture.

Sources: [docs/concepts/collisions.rst:17-19]()

---

## Overview

### Hydroelastic vs Point Contacts

Traditional rigid body models generate point contacts at discrete locations. Hydroelastic contacts instead:

1.  **Represent shapes as compliant volumes** with a defined stiffness $k_h$ [newton/_src/geometry/sdf_hydroelastic.py:22-23]().
2.  **Compute contact surfaces** (zero-isosurfaces) where shapes overlap [newton/_src/geometry/sdf_hydroelastic.py:12-15]().
3.  **Distribute forces** across the surface based on penetration depth and area [newton/_src/geometry/sdf_hydroelastic.py:16-17]().
4.  **Generate pressure fields** that produce both net force and moment balance [newton/_src/geometry/contact_reduction_global.py:4-9]().

### System Architecture and Code Mapping

The following diagram maps high-level hydroelastic concepts to concrete classes and functions within the codebase.

**Diagram: Hydroelastic Code Entity Mapping**
```mermaid
graph TB
    subgraph "Model Building"
        ModelBuilder["ModelBuilder"]
        ShapeConfig["ShapeConfig(is_hydroelastic=True, kh=...)"]
    end

    subgraph "Pipeline & Geometry"
        CollisionPipeline["CollisionPipeline"]
        HydroelasticSDF["HydroelasticSDF"]
        GlobalContactReducer["GlobalContactReducer"]
    end

    subgraph "Solvers"
        SolverSteel["SolverSteel"]
        SolverMuJoCo["SolverMuJoCo"]
    end

    ModelBuilder --> ShapeConfig
    ShapeConfig --> CollisionPipeline
    CollisionPipeline --> HydroelasticSDF
    HydroelasticSDF --> GlobalContactReducer
    GlobalContactReducer --> SolverSteel
    GlobalContactReducer --> SolverMuJoCo
```
Sources: [docs/concepts/collisions.rst:70-75](), [newton/_src/geometry/sdf_hydroelastic.py:10-28](), [newton/_src/geometry/contact_reduction_global.py:4-51]()

---

## Configuration

### Enabling Hydroelastic Contacts

Hydroelasticity is enabled via `ShapeConfig` during model building. Primitives (boxes, spheres) can have their SDFs generated automatically via `ShapeConfig` SDF parameters, while meshes require an explicit `build_sdf()` call [docs/concepts/collisions.rst:70-75]().

| Parameter | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `is_hydroelastic` | `bool` | `False` | Enable hydroelastic contact for this shape [newton/examples/contacts/example_nut_bolt_hydro.py:53]() |
| `kh` | `float` | `1e9` | Hydroelastic stiffness (N/m³) [newton/_src/geometry/sdf_hydroelastic.py:22]() |
| `sdf_max_resolution` | `int` | `32` | Maximum SDF voxel resolution [newton/examples/robot/example_robot_panda_hydro.py:72]() |
| `sdf_narrow_band_range` | `tuple` | `(-0.1, 0.1)` | Range for SDF distance computation [newton/examples/robot/example_robot_panda_hydro.py:73]() |
| `gap` | `float` | `0.0` | Collision margin/gap [newton/examples/contacts/example_nut_bolt_hydro.py:49]() |

### Collision Pipeline Setup

The `CollisionPipeline` manages the hydroelastic life cycle using `HydroelasticSDF.Config` [newton/_src/geometry/sdf_hydroelastic.py:23-27]().

```python
# Pipeline configuration
sdf_config = HydroelasticSDF.Config(
    output_contact_surface=True, # For visualization
    reduce_contacts=True,        # Aggregates hundreds of points into ~10
    anchor_contact=True          # Adds synthetic contact at center of pressure
)

pipeline = newton.CollisionPipeline(
    model,
    sdf_hydroelastic_config=sdf_config
)
```
Sources: [docs/concepts/collisions.rst:70-75](), [newton/_src/geometry/sdf_hydroelastic.py:22-27]()

---

## Implementation Details

### SDF Generation and Marching Cubes

The core algorithm identifies "iso-voxels" where the zero-isosurface between two SDFs exists [newton/_src/geometry/sdf_hydroelastic.py:13-15]().

1.  **Broadphase**: OBB intersection tests identify candidate shape pairs [newton/_src/geometry/sdf_hydroelastic.py:12]().
2.  **Octree Refinement**: Hierarchical subdivision isolates the contact region [newton/_src/geometry/sdf_hydroelastic.py:13-14]().
3.  **Marching Cubes**: Extract contact surface triangles from iso-voxels [newton/_src/geometry/sdf_hydroelastic.py:15]().
4.  **Contact Generation**: Generate contacts at triangle centroids with force proportional to penetration depth and surface area [newton/_src/geometry/sdf_hydroelastic.py:16-17]().

### Contact Reduction Strategy

Hydroelastic contacts can generate thousands of raw triangles. `GlobalContactReducer` uses a hashtable-based tracking system to select the "best" contacts across the entire GPU [newton/_src/geometry/contact_reduction_global.py:4-9]().

**Reduction Logic**:
*   **Spatial Extreme Slots**: Builds a support polygon boundary for stable stacking [newton/_src/geometry/contact_reduction_global.py:24-26]().
*   **Per-Bin Max-Depth**: Tracks the deepest contact per normal direction, critical for gear-like contacts [newton/_src/geometry/contact_reduction_global.py:28-31]().
*   **Voxel-Based Slots**: Ensures early detection at mesh centers to prevent contact jumps [newton/_src/geometry/contact_reduction_global.py:33-36]().

**Diagram: Hydroelastic Reduction Flow**
```mermaid
graph LR
    subgraph "Reduction Pipeline"
        RawContacts["Raw Triangles / Voxels"] --> GlobalContactReducer["GlobalContactReducer"]
        GlobalContactReducer --> HashTable["HashTable<br/>hashtable_find_or_insert"]
        HashTable --> SelectedSlots["Selected Contact Slots"]
    end
```
Sources: [newton/_src/geometry/contact_reduction_global.py:4-51](), [newton/_src/geometry/sdf_hydroelastic.py:12-17]()

---

## Force Computation

### Pressure and Stiffness

Hydroelastic contacts model compliant surfaces. The aggregate force for a patch is calculated as:
$$\mathbf{F}_{agg} = \sum (\text{area} \times \text{pressure} \times \mathbf{n})$$
[newton/_src/geometry/contact_reduction_global.py:4-9]()

The aggregate stiffness is then derived:
$$k_{stiffness} = \frac{|\mathbf{F}_{agg}|}{\text{total\_depth}}$$
[newton/_src/solvers/steel/contact_compliance.py:68-79]()

### Deterministic Fixed-Point Accumulation

Floating-point addition is non-associative, leading to non-deterministic results with parallel `atomic_add` operations. To ensure determinism, Newton uses fixed-point accumulation for hydroelastic aggregates [docs/concepts/determinism.rst:79-84]().

1.  **Exponent Recording**: A first pass records the maximum absolute contribution's binary exponent using `atomic_max`.
2.  **Accumulation**: A second pass shifts each contribution onto the entry's fixed-point grid and accumulates it as an `int64`.

Sources: [docs/concepts/determinism.rst:79-84]()

---

## Use Cases and Examples

### Manipulation (Panda Robot)

Hydroelastic contacts are essential for stable grasping. In the Panda example, the hand and fingers are configured with SDFs to allow compliant interaction [docs/concepts/collisions.rst:136-142]().

```python
# Set SDF collisions on panda hand and fingers
finger_body_indices = {find_body("fr3_leftfinger"), find_body("fr3_rightfinger"), find_body("fr3_hand")}
for shape_idx, body_idx in enumerate(builder.shape_body):
    if body_idx in finger_body_indices:
        builder.shape_flags[shape_idx] |= newton.ShapeFlags.HYDROELASTIC
```
Sources: [docs/concepts/collisions.rst:136-142]()

### Precision Assembly (Nut and Bolt)

The nut and bolt example demonstrates mesh-mesh SDF collisions with high resolution to capture thread geometry [docs/concepts/collisions.rst:136-142]().

*   **SDF Resolution**: 128 [docs/concepts/collisions.rst:136-142]().
*   **Stiffness**: $10^{11}$ N/m³ for rigid-like interaction [docs/concepts/collisions.rst:136-142]().
*   **Solver Compatibility**: Works with `SolverMuJoCo` and `SolverXPBD` [docs/concepts/collisions.rst:136-142]().

Sources: [docs/concepts/collisions.rst:136-142]()

---

# Page: Collision Filtering and Groups

# Collision Filtering and Groups

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv/benchmarks/simulation/bench_contacts.py
- changelog/+collision-dispatch-3c8017e2.fixed.md
- changelog/+mujoco-contact-conversion-6e73b104.fixed.md
- changelog/+plane-convex-query-5a9c37e2.changed.md
- newton/_src/geometry/broad_phase_nxn.py
- newton/_src/geometry/broad_phase_sap.py
- newton/_src/geometry/collision_convex.py
- newton/_src/geometry/collision_core.py
- newton/_src/geometry/contact_match.py
- newton/_src/sim/collide.py
- newton/_src/sim/shape_contact_pairs.py
- newton/tests/test_shape_contact_pairs.py

</details>



This page documents Newton's collision filtering system, which controls which shapes can generate contacts during collision detection. Newton provides three complementary filtering mechanisms: **world-based filtering** for multi-environment isolation, **collision group filtering** for category-based rules, and **explicit shape pair exclusions** for fine-grained control, managed via topology summary structures like `_ShapeContactPairs`.

For general collision detection concepts and pipeline architecture, see [2.4](). This page focuses specifically on filtering mechanisms that prevent certain shape pairs from being tested for collision.

## Overview and Topology Summaries

Newton's collision filtering operates at the broad phase level and during contact topology summarization, culling shape pairs before narrow phase contact generation. The system evaluates independent criteria for each potential shape pair:

1.  **World compatibility**: Shapes must belong to compatible simulation worlds.
2.  **Group compatibility**: Collision groups must permit interaction.
3.  **Pair exclusion**: The pair must not appear in the explicit exclusion list.

The collision topology summary is managed by the `_ShapeContactPairs` class (`[newton/_src/sim/shape_contact_pairs.py:26-46]()`), which computes exact pair counts and active filters using vectorized numpy routines without immediately materializing dense pair arrays during finalization (`[newton/tests/test_shape_contact_pairs.py:129-144]()`).

### Filtering Pipeline Logic

The following diagram illustrates the filtering cascade within the collision pipeline, mapping natural language concepts to their respective code modules and functions.

| Diagram: Collision Filtering Pipeline and Code Entities |
| :--- |
| ```mermaid
graph TB
    subgraph "Natural Language Concepts"
        BP["Broad Phase AABB Culling"]
        WF["World Index Filter"]
        GF["Collision Group Filter"]
        PF["Shape Pair Exclusion Filter"]
    end

    subgraph "Code Entity Space"
        BP_SAP["BroadPhaseSAP / BroadPhaseAllPairs newton/_src/geometry/"]
        TWGP["test_world_and_group_pair newton/_src/geometry/broad_phase_common.py:180-206"]
        TGP["test_group_pair newton/_src/geometry/broad_phase_common.py:144-177"]
        SCP["_ShapeContactPairs newton/_src/sim/shape_contact_pairs.py:26-65"]
    end

    BP --> BP_SAP
    WF --> TWGP
    GF --> TGP
    PF --> SCP

    BP_SAP -->|"overlap"| TWGP
    TWGP -->|"world ok"| TGP
    TGP -->|"group ok"| SCP
``` |

Sources: [newton/_src/geometry/broad_phase_common.py:144-206](), [newton/_src/sim/shape_contact_pairs.py:26-65](), [newton/tests/test_shape_contact_pairs.py:129-144]()

## World-Based Filtering

World indices enable **multi-world simulation**, where multiple independent environments coexist in a single model without inter-world collision interactions. This is essential for parallel reinforcement learning and batched robot control scenarios.

### World Index Semantics

| World Index | Collision Behavior |
| :--- | :--- |
| `-1` | **Global entities**: Collide with shapes in all worlds (e.g., shared ground plane). |
| `0, 1, 2, ...` | **World-specific entities**: Only collide with shapes in the same world or global entities. |

The world filtering rule is implemented in `test_world_and_group_pair` (`[newton/_src/geometry/broad_phase_common.py:180-206]()`) and evaluated during topology construction in `_ShapeContactPairs._active_filters` (`[newton/_src/sim/shape_contact_pairs.py:53-65]()`).

| Diagram: World and Group Filter Code Logic |
| :--- |
| ```mermaid
flowchart TD
    Start["_active_filters(active) newton/_src/sim/shape_contact_pairs.py:53"]
    CheckWorld{"world_a == world_b or global?"}
    CheckGroup{"group_a > 0?"}
    PosGroup{"group_a == group_b or group_b < 0?"}
    NegGroup{"group_a != group_b?"}
    Keep["Keep Pair"]
    Discard["Discard Pair"]

    Start --> CheckWorld
    CheckWorld -->|"Yes"| CheckGroup
    CheckWorld -->|"No"| Discard
    CheckGroup -->|"Yes"| PosGroup
    CheckGroup -->|"No"| NegGroup
    PosGroup -->|"Yes"| Keep
    PosGroup -->|"No"| Discard
    NegGroup -->|"Yes"| Keep
    NegGroup -->|"No"| Discard
``` |

Sources: [newton/_src/geometry/broad_phase_common.py:180-206](), [newton/_src/sim/shape_contact_pairs.py:53-65]()

## Collision Group Filtering

Collision groups provide **category-based filtering** within a world. Each shape has a single `collision_group` integer that determines which other groups it can collide with.

### Group Interaction Rules

The `test_group_pair()` function (`[newton/_src/geometry/broad_phase_common.py:144-177]`) and `_ShapeContactPairs` enforce signed group rules:

*   **Positive groups** (`1, 2, 3, ...`) only collide with shapes in the **same positive group** or **any negative group** (`< 0`).
*   **Negative groups** (`-1, -2, -3, ...`) collide with any positive group or **different negative groups** (i.e., `group_a != group_b`).
*   Group `0` disables all collisions unconditionally.

Sources: [newton/_src/geometry/broad_phase_common.py:144-177](), [newton/_src/sim/shape_contact_pairs.py:47-65]()

## Shape Pair Exclusions and Topology

Shape pair exclusions provide **explicit pairwise filtering**, overriding group-based rules. This is essential for disabling adjacent body collisions in articulations or specific problematic pairs.

### Exclusions in `_ShapeContactPairs`

Excluded pairs are managed through the model builder and collected into `_ShapeCollisionFilterPairs` (`[newton/_src/sim/model.py:14]()`), which integrates with `_ShapeContactPairs._active_filters` (`[newton/_src/sim/shape_contact_pairs.py:53-65]()`). On the GPU broad phase level, pairs are checked via binary search using `is_pair_excluded()` (`[newton/_src/geometry/broad_phase_common.py:94-126]()`).

| Diagram: Pair Exclusion and Topology Mapping |
| :--- |
| ```mermaid
graph TD
    subgraph "Entities"
        Builder["ModelBuilder.add_shape_collision_filter_pair newton/tests/test_shape_contact_pairs.py:41"]
        Pack["_pack_shape_pair_codes newton/_src/sim/model.py:14"]
        FilterClass["_ShapeContactPairs newton/_src/sim/shape_contact_pairs.py:26"]
        Check["is_pair_excluded newton/_src/geometry/broad_phase_common.py:94"]
    end

    Builder --> Pack
    Pack --> FilterClass
    FilterClass -->|"filter_pairs array"| Check
``` |

Sources: [newton/_src/sim/model.py:14](), [newton/_src/sim/shape_contact_pairs.py:26-65](), [newton/_src/geometry/broad_phase_common.py:94-126](), [newton/tests/test_shape_contact_pairs.py:41]()

## USD Collision Filtering and MuJoCo Mask Compilation

Newton supports importing collision filtering rules defined in USD files and MuJoCo MJCF files.

### USD `physics:filteredPairs` and Collision Groups
*   `_collect_filtered_pairs` (`[newton/_src/usd/_collision_filters.py:21-32]()`) collects explicit `physics:filteredPairs` relationships from USD prims.
*   `_apply_collision_groups` (`[newton/_src/usd/_collision_filters.py:35-109]()`) processes `UsdPhysics.CollisionGroup` schemas, computes collision group tables, and translates them into Newton shape filter pairs.

### MuJoCo Mask Compilation
When importing from MJCF, Newton translates MuJoCo's bitwise `contype` and `conaffinity` system into Newton's signed group and exclusion pair system via `compile_collision_masks` (`[newton/_src/solvers/mujoco/collision_masks.py:30-51]()`).

Sources: [newton/_src/usd/_collision_filters.py:21-109](), [newton/_src/solvers/mujoco/collision_masks.py:30-51]()

## Performance Considerations

*   **Group Filter**: O(1) integer comparison. Negligible overhead.
*   **World Filter**: O(1) integer comparison. Segmentation in broad phase reduces the total number of pairs tested by only iterating over relevant world slices (`[newton/_src/geometry/broad_phase_common.py:208-215]()`).
*   **Pair Exclusion**: O(log N) binary search where N is the number of excluded pairs (`[newton/_src/geometry/broad_phase_common.py:94-126]()`).

Sources: [newton/_src/geometry/broad_phase_common.py:94-215]()

---

# Page: Differentiable Simulation and Gradient Computation

# Differentiable Simulation and Gradient Computation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newton/_src/solvers/semi_implicit/solver_semi_implicit.py
- newton/_src/solvers/xpbd/solver_xpbd.py

</details>



Newton leverages the underlying [NVIDIA Warp](https://github.com/NVIDIA/warp) framework to provide end-to-end differentiable physics. By utilizing Warp's tape-based automatic differentiation (autodiff), Newton can compute gradients of simulation outputs (e.g., final object positions, velocities, or custom loss functions) with respect to any simulation input, including initial conditions, material properties, and control signals.

## Core Concepts and Implementation

Differentiable simulation in Newton relies on the `wp.Tape()` object, which records every kernel launch during the forward simulation pass [newton/examples/diffsim/example_diffsim_ball.py:121-126](). This recorded tape is then played backward to propagate gradients from a scalar loss function back to the input parameters [newton/examples/diffsim/example_diffsim_ball.py:124-124]().

### Data Flow for Gradient Computation

The typical workflow for a differentiable simulation task follows these steps:
1. **Model Initialization**: Create a `Model` with `requires_grad=True` to allocate gradient buffers for physical parameters like spring rest lengths or masses [newton/examples/diffsim/example_diffsim_ball.py:86]().
2. **State Allocation**: Initialize a sequence of `State` objects (often one per timestep to store intermediate activations for the backward pass) with `requires_grad=True` [newton/examples/diffsim/example_diffsim_bear.py:155-156]().
3. **Forward Pass**: Execute the simulation loop within a `wp.Tape()` context [newton/examples/diffsim/example_diffsim_ball.py:122-123]().
4. **Loss Evaluation**: Compute a scalar loss (e.g., distance to a target) using a Warp kernel [newton/examples/diffsim/example_diffsim_ball.py:27-30]().
5. **Backward Pass**: Call `tape.backward(loss)` to compute gradients [newton/examples/diffsim/example_diffsim_ball.py:124]().
6. **Optimization**: Update parameters using the computed `.grad` attributes, often via `warp.optim` optimizers like Adam or SGD [newton/examples/diffsim/example_diffsim_soft_body.py:133-137]().

### Gradient Flow Diagram

**Newton Differentiable Pipeline**
```mermaid
graph TD
    Input["InitialStateAndParameters"] --> SolverStep1["SolverStep_t0"]
    SolverStep1 --> SolverStep2["SolverStep_t1"]
    SolverStep2 --> SolverStepN["SolverStep_tN"]
    SolverStepN --> LossKernel["LossKernel"]
    LossKernel -.->|"tape.backward(loss)"| GradN["GradAtStateN"]
    GradN -.-> Grad2["GradAtState1"]
    Grad2 -.-> Grad1["GradAtState0"]
    Grad1 -.-> ParamGrad["ParameterGradients"]
    ParamGrad --> Optimizer["OptimizerAdamSGD"]
    Optimizer --> Input
```
Sources: [newton/examples/diffsim/example_diffsim_ball.py:121-124](), [newton/examples/diffsim/example_diffsim_bear.py:210-215]()

Sources: [newton/examples/diffsim/example_diffsim_ball.py:1-158](), [newton/examples/diffsim/example_diffsim_bear.py:1-213]()

## Key Classes and Functions

### Simulation Entities
| Code Entity | Role in Differentiability | Source |
| :--- | :--- | :--- |
| `wp.Tape` | Records kernel operations for the backward pass. | [newton/examples/diffsim/example_diffsim_ball.py:121]() |
| `newton.Model` | Holds global parameters and their gradients. | [newton/examples/diffsim/example_diffsim_ball.py:86]() |
| `newton.State` | Holds dynamic data (`q`, `qd`) and their gradients for each timestep. | [newton/examples/diffsim/example_diffsim_bear.py:156]() |
| `newton.CollisionPipeline` | Manages differentiable contact constraints when `requires_grad=True`. | [newton/examples/diffsim/example_diffsim_ball.py:101-106]() |
| `newton.eval_rigid_contact_kinematics()` | Evaluates differentiable contact distances and points. | [newton/_src/solvers/semi_implicit/kernels_contact.py:35-43]() |
| `newton.solvers.SolverSemiImplicit` | Solver supporting gradient flow through force evaluations. | [newton/examples/diffsim/example_diffsim_ball.py:94]() |
| `newton.solvers.SolverXPBD` | Solver supporting gradient flow through constraint projections. | [newton/_src/solvers/xpbd/solver_xpbd.py:122-127]() |
| `newton.solvers.SolverFeatherstone` | Solver supporting gradient flow through rigid body dynamics. | [newton/_src/solvers/featherstone/solver_featherstone.py:141-149]() |

### Code Entity Association

**Differentiable Simulation Code Entities**
```mermaid
graph LR
    subgraph "Physics Engine"
        Model["newton.Model"]
        State["newton.State"]
        SolverSemiImplicit["newton.solvers.SolverSemiImplicit"]
        SolverXPBD["newton.solvers.SolverXPBD"]
        SolverFeatherstone["newton.solvers.SolverFeatherstone"]
        Collisions["newton.CollisionPipeline"]
        ContactKinematics["eval_rigid_contact_kinematics"]
    end

    subgraph "Autodiff Engine Warp"
        Tape["wp.Tape"]
        Array["wp.array"]
        Optim["warp.optim.Adam"]
    end

    Model --- Array
    State --- Array
    Tape -.-> SolverSemiImplicit
    Tape -.-> SolverXPBD
    Tape -.-> SolverFeatherstone
    Tape -.-> Collisions
    Tape -.-> ContactKinematics
    Optim --> Array
```
Sources: [newton/examples/diffsim/example_diffsim_ball.py:86-106](), [newton/examples/diffsim/example_diffsim_bear.py:146-198](), [newton/_src/solvers/semi_implicit/kernels_contact.py:35-43](), [newton/_src/solvers/xpbd/solver_xpbd.py:122-127](), [newton/_src/solvers/featherstone/solver_featherstone.py:141-149]()

Sources: [newton/examples/diffsim/example_diffsim_ball.py:86-106](), [newton/examples/diffsim/example_diffsim_bear.py:146-198]()

## Differentiable Contacts

Newton provides specialized support for differentiating through rigid body contacts. While narrow-phase collision detection kernels are typically non-differentiable (to save memory and performance), Newton uses a "frozen geometry" approach to reconstruct differentiable quantities [newton/_src/solvers/semi_implicit/kernels_contact.py:4-17]().

### `eval_rigid_contact_kinematics`
The function `eval_rigid_contact_kinematics()` re-reads frozen contact geometry (body-local points, world normals) and reconstructs world-space quantities through differentiable body transforms `body_q` [newton/_src/solvers/semi_implicit/kernels_contact.py:7-10](). This provides first-order tangent-plane gradients of contact distance and world-space contact points with respect to body poses [newton/_src/solvers/semi_implicit/kernels_contact.py:12-16]().

**Note:** Gradients flow through the contact points and distance, but the contact normal direction is considered frozen and does not contribute orientation gradients [newton/_src/solvers/semi_implicit/kernels_contact.py:50-52]().

Sources: [newton/_src/solvers/semi_implicit/kernels_contact.py:35-80]()

## Optimization Use Cases

### Parameter Optimization
Newton can optimize physical constants such as:
* **Initial Conditions**: Optimizing initial velocity `particle_qd` to hit a target [newton/examples/diffsim/example_diffsim_ball.py:148-155]().
* **Material Properties**: Optimizing Lame parameters (`k_mu`, `k_lambda`) for soft bodies by differentiating through the `tet_materials` array [newton/examples/diffsim/example_diffsim_soft_body.py:108-126]().
* **Spring Constants**: Optimizing spring rest lengths to pull a particle to a target position [newton/examples/diffsim/example_diffsim_spring_cage.py:7-10]().

### Control and Policy Optimization
Newton supports training neural network controllers directly through the physics engine:
* **Locomotion**: Training a tetrahedral "bear" to run by optimizing a single-layer network that outputs tet activations [newton/examples/diffsim/example_diffsim_bear.py:7-14]().
* **Model Predictive Control (MPC)**: Continuously optimizing control trajectories for a drone to reach targets via gradient-based rollouts [newton/examples/diffsim/example_diffsim_drone.py:7-9]().

Sources: [newton/examples/diffsim/example_diffsim_ball.py:148-155](), [newton/examples/diffsim/example_diffsim_soft_body.py:108-126](), [newton/examples/diffsim/example_diffsim_bear.py:7-14]()

## Performance and Optimization

### CUDA Graph Capture
For repeated forward-backward passes, Newton supports capturing the entire tape execution into a CUDA Graph. This eliminates Python overhead and kernel launch latency [newton/examples/diffsim/example_diffsim_ball.py:116-119]().

```python
with wp.ScopedCapture() as capture:
    self.forward_backward()
self.graph = capture.graph
```
Sources: [newton/examples/diffsim/example_diffsim_ball.py:116-121](), [newton/examples/diffsim/example_diffsim_bear.py:209-213]()

### Solver Considerations
Different solvers provide varying levels of gradient stability:
* **SolverSemiImplicit**: Provides clean analytic gradients through force kernels like `eval_spring_forces` or `eval_bending_forces` [newton/examples/diffsim/example_diffsim_ball.py:94]().
* **SolverXPBD**: Gradients flow through iterative constraint projections. While useful, XPBD's approximate nature means gradients are also approximate. For example, `solve_particle_shape_contacts` [newton/_src/solvers/xpbd/kernels.py:121-149]() and `apply_particle_shape_restitution` [newton/_src/solvers/xpbd/kernels.py:37-61]() are key kernels in XPBD that contribute to the gradient flow for particle-shape interactions.
* **SolverFeatherstone**: Supports gradient computation for articulated rigid body dynamics. Kernels like `reduce_mimic_inertia` [newton/_src/solvers/featherstone/kernels.py:67-79]() and `reduce_mimic_forces` [newton/_src/solvers/featherstone/kernels.py:132-141]() are involved in propagating gradients through joint mimic constraints.

Sources: [newton/examples/diffsim/example_diffsim_ball.py:1-158](), [newton/_src/solvers/xpbd/kernels.py:37-149](), [newton/_src/solvers/featherstone/kernels.py:67-141]()

---

# Page: Simulation Tuning Guide

# Simulation Tuning Guide

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PUBLICATIONS.md
- changelog/+steel-4d1f7c62.added.13.md
- changelog/+steel-propagation-torsion-d1c09061.added.md
- changelog/+vbd-tuning-guide-28b167cd.added.md
- docs/_static/custom.css
- docs/concepts/simulation_tuning.rst
- docs/concepts/simulation_tuning_solvers.rst
- docs/concepts/simulation_tuning_vbd.rst
- docs/concepts/solver_observables.rst
- docs/images/vbd_tuning_bag_stretch_sweep.gif
- docs/images/vbd_tuning_contact_distances.svg
- docs/images/vbd_tuning_dat_planar_truncation.svg
- docs/images/vbd_tuning_one_ring.svg
- docs/images/vbd_tuning_stack_contact_stiffness.gif
- docs/index.rst
- newton/_src/solvers/steel/contact_torsion_device.py
- newton/_src/solvers/steel/kernels.py
- newton/_src/solvers/steel/solver_steel.py
- newton/tests/steel/_fixtures.py
- newton/tests/steel/test_torsion.py

</details>



This guide provides a symptom-driven diagnostic workflow for tuning physics simulations in Newton. Effective tuning requires a "diagnose before tuning" approach, identifying whether instabilities or inaccuracies arise from contact parameters, solver-specific configurations, or model definitions.

## Diagnostic Workflow

Physics tuning is a process of reducing one failure mode at a time. Start with the smallest scene that reproduces the issue, verify the model scale and mass properties, then follow the order appropriate to the diagnosed symptom [docs/concepts/simulation_tuning.rst:11-13]().

### Diagnose Before Tuning

Before changing any parameter, classify the problem. Most "soft contact" symptoms are not contact problems [docs/concepts/simulation_tuning.rst:37-39]():

*   **Initialization / geometry:** initial penetration, collision-vs-visual mesh mismatch, wrong joint state [docs/concepts/simulation_tuning.rst:41-42]().
*   **Control:** a bad controller or IK target, step changes in drive targets [docs/concepts/simulation_tuning.rst:43-43]().
*   **Model:** bad mass or effective inertia; a missing drive import; or missing friction, damping, and reflected actuator inertia where physically expected [docs/concepts/simulation_tuning.rst:44-46]().
*   **Capacity:** too few contact or constraint rows for the scene [docs/concepts/simulation_tuning.rst:47-47]().
*   **Contact / solver:** only after the above are ruled out [docs/concepts/simulation_tuning.rst:48-48]().

Three principles guide every change [docs/concepts/simulation_tuning.rst:50-50]():

1.  **Rule out non-contact issues before tuning contact.** Do not hide a model or control problem by raising contact stiffness [docs/concepts/simulation_tuning.rst:51-52]().
2.  **Tune physical parameters before solver options.** Solver iterations, line-search iterations, and tolerances affect *convergence*; they are not a substitute for correct geometry, mass, drives, and contact parameters [docs/concepts/simulation_tuning.rst:53-56]().
3.  **Harder is not always more stable.** A harder contact (smaller penetration, closer to a hard constraint) can be *less* stable: excessive stiffness, high plateau impedance, or too large a timestep cause jitter, energy injection, or poor solver conditioning. Tune to task metrics, not to a single penetration number [docs/concepts/simulation_tuning.rst:57-61]().

Sources: [docs/concepts/simulation_tuning.rst:11-61]()

### Tuning Order

For contact-dominated rigid-body and articulation problems, use this order [docs/concepts/simulation_tuning.rst:65-66]():

1.  **Simplify the scene.** Test the robot, mechanism, gripper, or object in isolation before tuning the full environment [docs/concepts/simulation_tuning.rst:67-68]().
2.  **Validate the model.** Check SI units, shape dimensions, mass, inertia, joint axes, joint limits, and unintended self-collisions. Inspect collision geometry and contact normals with viewer debugging tools rather than assuming collision geometry matches visual geometry [docs/concepts/simulation_tuning.rst:69-73]().
3.  **Choose the contact representation.** Prefer primitives for speed. Use SDF or hydroelastic contacts when contact patch quality, force distribution, or non-convex geometry matters [docs/concepts/simulation_tuning.rst:74-76]().
4.  **Set the timestep.** Reduce the simulation `dt` or increase substeps before raising stiffness. A smaller `dt` is usually the most reliable stability improvement, but it is also expensive [docs/concepts/simulation_tuning.rst:77-80]().
5.  **Tune solver convergence.** If the selected solver exposes iterations or tolerances, increase them in a bounded sweep (for example, double the iterations) and stop when an increase reduces the constraint residual by less than a small margin you set in advance (a few percent); further iterations then cost runtime without meaningful accuracy [docs/concepts/simulation_tuning.rst:81-86]().
6.  **Tune contacts.** Adjust stiffness, damping, friction, contact margins, gaps, contact count, and collision refresh cadence [docs/concepts/simulation_tuning.rst:87-88]().
7.  **Tune joints and drives.** Use realistic drive stiffness and damping. Add target rate limits in control code. Use supported model features such as effort limits, armature, or joint friction only where the selected solver supports them [docs/concepts/simulation_tuning.rst:89-92]().
8.  **Optimize performance last.** Reduce collision frequency, contact count, solver iterations, or substeps only after the behavior is acceptable [docs/concepts/simulation_tuning.rst:93-94]().

Sources: [docs/concepts/simulation_tuning.rst:65-94]()

### Symptom Table

| Symptom | Try first | Then try | Main cost |
| :--- | :--- | :--- | :--- |
| Persistent penetration | Reduce `dt`; increase substeps; verify contact normals, margins, and collision geometry. | Increase solver iterations if available; increase contact stiffness within stability limits; use SDF or hydroelastic contacts for complex meshes. | Runtime |
| Jitter or explosive motion | Lower contact or drive stiffness; add damping; check for overlapping shapes, unintended self-collision, and conflicting or overconstrained constraints. | Clamp or rate-limit commands in control code; use supported effort limits or armature when physically justified; reduce mass and inertia ratios. | Fidelity |

Sources: [docs/concepts/simulation_tuning.rst:130-143]()

---

## Shared Concepts Across Solvers

Newton solvers do not expose one shared set of tuning parameters. Treat these as shared concepts, then map them to the solver-specific API. Before using a tuning option, confirm that the active solver supports it through its constructor, configuration object, or documented model attributes [docs/concepts/simulation_tuning_solvers.rst:25-31]().

*   **Time stepping**: `frame_dt`, `sim_substeps`, and the derived `sim_dt` [docs/concepts/simulation_tuning_solvers.rst:36-37]().
*   **Contact materials and collision setup**: `default_shape_cfg.ke`, `default_shape_cfg.kd`, `default_shape_cfg.kf`, `default_shape_cfg.mu`, `soft_contact_ke`, `soft_contact_kd`, `soft_contact_mu`, contact `margin` and `gap`, and collision pipeline options like `broad_phase`, `reduce_contacts`, and `contact_matching` [docs/concepts/simulation_tuning_solvers.rst:38-44]().
*   **Drives and articulated models**: `joint_target_ke`, `joint_target_kd`, `joint_armature`, and `joint_effort_limit` where supported [docs/concepts/simulation_tuning_solvers.rst:45-47]().

Sources: [docs/concepts/simulation_tuning_solvers.rst:25-50]()

---

## Per-Solver Tuning Knobs

### Vertex Block Descent (VBD) Solver (`SolverVBD`)
`SolverVBD` is a unified implicit solver based on Vertex Block Descent where cloth, soft bodies, rigid bodies, and contacts are solved in a single loop.
*   **`iterations`**: Primary loop sweep count. Increase for harder constraints [docs/concepts/simulation_tuning_solvers.rst:140-140]().
*   **`rigid_compliant_alm`**: Defaults to `True`; controls the augmented Lagrangian penalty for compliant constraints [changelog/4338.changed.md:1-1]().
*   **`rigid_avbd_alpha` / `rigid_avbd_gamma`**: Control the augmented Lagrangian penalty scaling for rigid constraints [docs/concepts/simulation_tuning_solvers.rst:140-141]().
*   **`rigid_contact_history`**: Enables persistent contact matching and history to improve stacking stability [docs/concepts/simulation_tuning_solvers.rst:141-141]().
*   **`particle_radius` / `particle_contact_margin`**: Control particle self-contact boundaries [docs/concepts/simulation_tuning_solvers.rst:141-142]().

Sources: [docs/concepts/simulation_tuning_solvers.rst:140-142](), [changelog/4338.changed.md:1-1]()

### Extended Position Based Dynamics Solver (`SolverXPBD`)
`SolverXPBD` uses positional constraint projections.
*   **`iterations`**: Primary iteration limit to reduce residual position error [docs/concepts/simulation_tuning_solvers.rst:138-139]().
*   **`rigid_contact_relaxation`**: Controls contact softness and convergence rate.
*   **`joint_linear_compliance` / `joint_angular_compliance`**: Sets joint compliance values.

Sources: [docs/concepts/simulation_tuning_solvers.rst:138-139]()

### MuJoCo Solver (`SolverMuJoCo`)
`SolverMuJoCo` provides MuJoCo and MuJoCo Warp backend semantics.
*   **`iterations`** and **`ls_iterations`**: Control main solver and line-search steps [docs/concepts/simulation_tuning_solvers.rst:130-132]().
*   **`solver`** and **`integrator`**: Choose calculation backends (e.g., CG, Newton) and integration schemes [docs/concepts/simulation_tuning_solvers.rst:130-132]().
*   **`cone`** and **`impratio`**: Friction cone approximations and impulse-to-force ratios [docs/concepts/simulation_tuning_solvers.rst:130-132]().

Sources: [docs/concepts/simulation_tuning_solvers.rst:130-132]()

### Steel Reduced-Coordinate Articulated Rigid-Body Solver (`SolverSteel`)
`SolverSteel` is a matrix-free / split-mode Projected Gauss-Seidel (PGS) solver optimized for articulated mechanisms and large contact scenes [newton/_src/solvers/steel/solver_steel.py:1-49]().
*   **`solve_mode`**: Selects between `"matrix_free"` and split iteration modes [newton/tests/steel/test_torsion.py:73-75]().
*   **`articulated_contact_response`**: Supports propagation and colored propagation responses [changelog/+steel-propagation-torsion-d1c09061.added.md:1-1]().
*   **`min_torsional_patch_radius`**: Configures experimental contact spin/torsion friction patches [changelog/+steel-propagation-torsion-d1c09061.added.md:1-1]().

Sources: [newton/_src/solvers/steel/solver_steel.py:1-49](), [changelog/+steel-propagation-torsion-d1c09061.added.md:1-1]()

---

## Solver Observables

Quantities produced by a solver without advancing simulation state belong in `newton.solvers.SolverObservables`. Request specific arrays by composing `newton.solvers.SolverObservableFlags` members [docs/concepts/solver_observables.rst:16-20]().

```python
from newton.solvers import SolverObservableFlags, SolverMuJoCo

solver = SolverMuJoCo(model)
observables = solver.observables(
    {
        SolverObservableFlags.BODY_QDD,
        SolverObservableFlags.BODY_PARENT_F,
    }
)

solver.step(state_in, state_out, control, contacts, dt, observables=observables)
acceleration = observables.body_qdd
parent_wrench = observables.body_parent_f
```
Sources: [docs/concepts/solver_observables.rst:23-36]()

### Standard Observables

| Flag and field | Description | Solvers |
| :--- | :--- | :--- |
| `BODY_QDD` / `observables.body_qdd` | Rigid-body center-of-mass spatial accelerations in world frame | `SolverMuJoCo` (Warp backend), `SolverKamino` [docs/concepts/solver_observables.rst:114-118]() |
| `BODY_PARENT_F` / `observables.body_parent_f` | Incoming parent-joint wrenches on rigid bodies | `SolverMuJoCo`, `SolverFeatherstone`, `SolverXPBD` [docs/concepts/solver_observables.rst:120-125]() |
| `CONTACT_F` / `observables.contact_f` | Contact spatial forces aligned with bound contacts | `SolverMuJoCo`, `SolverXPBD`, `SolverVBD`, `SolverKamino` [docs/concepts/solver_observables.rst:127-131]() |

Sources: [docs/concepts/solver_observables.rst:114-131]()

---

## Symptom-to-Code Architecture and Data Flow

### Symptom-to-Parameter Mapping
The following diagram links diagnostic symptoms directly to specific configuration parameters and code structures.

```mermaid
graph TD
    subgraph "SimulationSymptoms"
        S1["ExcessivePenetration"]
        S2["JitteringOrExplosion"]
        S3["JointDrift"]
        S4["UnstableStacking"]
    end

    subgraph "CodeEntities"
        P1["Model.shape_material_ke"]
        P2["SolverVBD.iterations"]
        P3["Model.joint_target_ke"]
        P4["SolverVBD.rigid_contact_history"]
        P5["ModelBuilder.default_shape_cfg.margin"]
        P6["ModelBuilder.default_shape_cfg.gap"]
        P7["Model.shape_material_kd"]
    end

    S1 --> P1
    S1 --> P2
    S1 --> P5
    S1 --> P6
    S2 --> P1
    S2 --> P7
    S3 --> P3
    S3 --> P2
    S4 --> P4
```
Sources: [docs/concepts/simulation_tuning.rst:137-148](), [docs/concepts/simulation_tuning_solvers.rst:38-44](), [docs/concepts/simulation_tuning_solvers.rst:139-141]()

### VBD Solver Internal Data Flow
This diagram illustrates how authored parameters feed into internal solver kernels and update simulation state variables.

```mermaid
graph LR
    subgraph "InputSpace"
        A["Model.joint_target_ke"]
        B["Model.joint_target_kd"]
        C["Model.shape_material_mu"]
        D["SolverVBD.rigid_avbd_alpha"]
        E["SolverVBD.rigid_avbd_gamma"]
        F["Model.tri_ke"]
        G["Model.edge_ke"]
    end

    subgraph "SolverKernels"
        K1["VBD_Kernel_UpdateRigidBody"]
        K2["VBD_Kernel_ComputeContactForces"]
        K3["VBD_Kernel_ComputeClothForces"]
    end

    subgraph "OutputState"
        O1["State.body_q"]
        O2["State.body_qd"]
        O3["State.particle_q"]
        O4["State.particle_qd"]
    end

    A --> K1
    B --> K1
    C --> K2
    D --> K1
    E --> K1
    F --> K3
    G --> K3

    K1 --> O1
    K1 --> O2
    K2 --> O1
    K2 --> O2
    K3 --> O3
    K3 --> O4
```
Sources: [docs/concepts/simulation_tuning_vbd.rst:83-89](), [docs/solvers/vbd.rst:9-14]()

---

## Advanced Tuning: Rods and Cables

Cables and rods modeled via `ROD` joints require specific tuning across their internal DOFs (Stretch, Shear, Bend, Twist):
*   **Stiffness Selection**: Controlled via `joint_target_ke` where indices correspond to:
    *   `slot 0`: Stretch
    *   `slot 1`: Shear
    *   `slot 2`: Bend
    *   `slot 3`: Twist
*   **Body Frame Origin**: Default `body_frame_origin` is `"com"`. Set `body_frame_origin="start"` to reference the start-node body frame [changelog/4338.changed.1.md:1-1]().

Sources: [changelog/4338.changed.1.md:1-1]()

---

# Page: Determinism

# Determinism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+body-pair-contact-reduction-6c1d2e8a.added.md
- changelog/+small-hull-refinement-4bc239d1.fixed.md
- changelog/+steel-4d1f7c62.added.8.md
- changelog/+steel-colored-same-articulation-5e2b9c41.added.md
- changelog/5152.skip
- docs/concepts/collisions.rst
- docs/concepts/determinism.rst
- newton/_src/geometry/contact_reduction_body_pairs.py
- newton/_src/geometry/contact_reduction_global.py
- newton/_src/geometry/narrow_phase.py
- newton/_src/sim/contacts.py
- newton/_src/solvers/coupled/solver_coupled.py
- newton/_src/solvers/featherstone/solver_featherstone.py
- newton/tests/determinism/test_solver_determinism.py
- newton/tests/steel/test_determinism.py
- newton/tests/steel/test_kernels.py
- newton/tests/steel/test_limits_drives.py
- newton/tests/steel/test_parent_wrench.py
- newton/tests/steel/test_propagation.py
- newton/tests/test_coupled_solver.py
- newton/tests/test_unittest_utils.py
- newton/tests/unittest_utils.py

</details>



This page details the determinism guarantees, run-to-run consistency mechanisms, deterministic solver configuration options, and cross-solver verification frameworks within the Newton physics engine. It covers how Warp's deterministic modes (`wp.DeterministicMode.RUN_TO_RUN`), spatial ordering pipelines, and parallel reduction routines ensure bitwise reproducibility across simulation steps and hardware configurations [newton/tests/steel/test_determinism.py:1-40]().

Sources: [newton/tests/steel/test_determinism.py:1-40]()

---

## 1. Determinism Guarantees and `wp.DeterministicMode.RUN_TO_RUN`

Newton relies on NVIDIA Warp (`wp`) to execute GPU-accelerated parallel kernels. Standard parallel execution on GPUs introduces floating-point non-associativity due to atomic additions and asynchronous thread scheduling across blocks. To eliminate non-determinism caused by race conditions in parallel reduction and constraint accumulation, Newton integrates with Warp's execution modes, specifically `wp.DeterministicMode.RUN_TO_RUN` [newton/tests/steel/test_determinism.py:33-34]().

When run-to-run determinism is enabled:
- Parallel reductions (such as global mass matrix assembly, collision contact sorting, and contact reduction) utilize deterministic reduction algorithms or sorted sparse atomic layout patterns.
- Spatial sorting pipelines guarantee that contact pairs and articulation constraints are processed in a stable, predictable order regardless of thread block launch schedules.

Sources: [newton/tests/steel/test_determinism.py:33-87]()

---

## 2. Deterministic Solver Options and Configuration

Different solver backends (such as `SolverSteel` [newton/tests/steel/test_kernels.py:18-30](), MuJoCo [newton/tests/steel/test_determinism.py:1-30](), and Featherstone) expose specific configuration flags to control determinism vs. raw throughput trade-offs.

### Matrix-Free and Split Solve Configurations
For articulated rigid body solvers like `SolverSteel`, determinism requires strict structuring of constraint row capacities and sorting. Key configuration options include:
- `articulation_constraint_max` and `free_body_constraint_max`: Fixed upper bounds on constraint slots per world/island, preventing dynamic memory reallocation race conditions and ensuring buffer indexing remains static [newton/tests/steel/test_determinism.py:41-75]().
- `warn_constraint_overflow`: Controls whether dropped rows during constraint buffer saturation trigger warnings or maintain silent, deterministic truncation [newton/tests/steel/test_determinism.py:48-50]().
- `contact_warmstart` and `velocity_iterations`: Ensures impulse histories are matched through deterministic contact matching and carried across steps in a fixed sequence [newton/tests/steel/test_determinism.py:72-74]().

```mermaid
graph TD
    ModelInit["ModelBuilder Finalization"] --> SetupSolver["SolverSteel Initialization"]
    SetupSolver --> SetCaps["Set articulation_constraint_max & free_body_constraint_max"]
    SetCaps --> PipelineCollide["CollisionPipeline(deterministic=True)"]
    PipelineCollide --> RunStep["solver.step() with wp.DeterministicMode.RUN_TO_RUN"]
    
    subD["Deterministic Pipeline Execution"]
    RunStep --> SortContacts["Deterministic Contact Sorting"]
    SortContacts --> BuildRows["Build Joint Limits & Contacts"]
    BuildRows --> PGS["PGS / Matrix-Free Iterative Solve"]
    
    Sources: newton/tests/steel/test_determinism.py:41-87, newton/tests/steel/test_propagation.py:117-128
```
Sources: [newton/tests/steel/test_determinism.py:41-87](), [newton/tests/steel/test_propagation.py:117-128]()

---

## 3. Collision Pipeline and Contact Sorting Determinism

Collision detection pipelines (`CollisionPipeline`) implement deterministic contact generation to ensure that contact pairs passed to downstream solvers maintain consistent sorting keys [newton/tests/steel/test_propagation.py:117-128](). 

- **Contact Sorting**: Broadphase and narrowphase contact pairs are assigned composite sort keys using bit-packed shape indices and sub-keys [newton/_src/geometry/narrow_phase.py:41-52]().
- **Global Contact Reduction**: Reducers such as `GlobalContactReducer` [newton/_src/geometry/narrow_phase.py:53-68]() use deterministic hashing and spatial binning to collapse redundant manifold points without depending on non-deterministic thread completion order.

```mermaid
graph TD
    NarrowPhase["NarrowPhase Collision Output"] --> PackKeys["make_contact_sort_key_with_bits"]
    PackKeys --> SortPipeline["ContactSorter & GlobalContactReducer"]
    SortPipeline --> DeterministicArray["Sorted Contacts Array (contact_path, contact_slot)"]
    DeterministicArray --> SolverInput["SolverSteel Step Input"]

    Sources: newton/_src/geometry/narrow_phase.py:41-69, newton/tests/steel/test_propagation.py:117-128
```
Sources: [newton/_src/geometry/narrow_phase.py:41-69](), [newton/tests/steel/test_propagation.py:117-128]()

---

## 4. Cross-Solver Determinism Tests and Verification

Newton includes comprehensive test suites dedicated to verifying bitwise reproducibility and cross-solver agreement [newton/tests/steel/test_determinism.py:88-126]().

- **Batch Invariance (`test_crba_fill_par_dof_is_batch_invariant`)**: Verifies that identical articulated bodies evaluated in parallel batches produce bitwise-identical, symmetric mass matrices across multiple kernel launches [newton/tests/steel/test_determinism.py:88-126]().
- **Full Reset Replay (`test_full_reset_matches_fresh_solver`)**: Asserts that replaying a simulation trajectory after a full reset matches a fresh solver instance bit-for-bit [newton/tests/steel/test_determinism.py:164-168]().
- **Bitwise Assertions (`_assert_bitwise`)**: Utilizes strict NumPy array comparisons (`np.testing.assert_array_equal`) on joint positions (`joint_q`) and velocities (`joint_qd`) across distinct kernel launch configurations and block dimensions [newton/tests/steel/test_kernels.py:43-75]().

Sources: [newton/tests/steel/test_determinism.py:88-168](), [newton/tests/steel/test_kernels.py:43-75]()

---

# Page: Development and Contributing

# Development and Contributing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CODEOWNERS
- asv.conf.json
- changelog/+mujoco-3-17-upgrade-ac6a1207.changed.md
- changelog/+mujoco-dampratio-refresh-4b7e2c91.changed.md
- docs/api/newton.rst
- pyproject.toml
- uv.lock

</details>



This page provides an overview of Newton's development workflow and contribution process. Newton uses modern Python tooling (`uv`, `ruff`, `pre-commit`) and GitHub Actions CI/CD to maintain code quality and reliability across platforms.

## Prerequisites and Legal Requirements

Before contributing, please review the Contributor License Agreement (CLA) and contribution guidelines at `[CONTRIBUTING.md:7]()`. All participation is bound by the Linux Foundation Code of Conduct `[CONTRIBUTING.md:3]()`.

**Development Requirements:**
- **Python 3.10** or higher (3.11+ recommended) `[pyproject.toml:29]()`
- **Git** for version control
- **uv** package manager (recommended) `[pyproject.toml:2]`
- **NVIDIA GPU** with Compute capability 5.0+ (Maxwell) and Driver 545+ for GPU-accelerated features `[pyproject.toml:22-26]()`

Sources: `[pyproject.toml:2-29]`, `[CONTRIBUTING.md:3-7]`

## Repository Structure

Newton's repository follows a standard Python project layout:

| Directory | Purpose |
|-----------|---------|
| `newton/` | Core library source code `[pyproject.toml:6]` |
| `newton/examples/` | Example applications demonstrating Newton capabilities `[newton/examples/__init__.py:1]()` |
| `newton/tests/` | Test suite using Python's `unittest` framework `[newton/tests/test_examples.py:1]()` |
| `docs/` | Sphinx documentation source files `[docs/api/newton.rst:1]()` |
| `.github/workflows/` | GitHub Actions CI/CD workflow definitions `[.github/workflows/ci.yml:1]()` |
| `pyproject.toml` | Project metadata, dependencies, and tool configuration `[pyproject.toml:1-184]()` |
| `uv.lock` | Locked dependency versions for reproducible environments `[uv.lock:1-3]()` |

Sources: `[pyproject.toml:1-184]`, `[uv.lock:1-3]`, `[newton/examples/__init__.py:1]`, `[newton/tests/test_examples.py:1]`, `[docs/api/newton.rst:1]`, `[.github/workflows/ci.yml:1]`

## Quick Start for Contributors

This section provides the minimal workflow to start contributing. For detailed setup instructions, see [Development Environment Setup](#10.1).

### 1. Fork and Clone
```bash
git clone https://github.com/YOUR_USERNAME/newton.git
cd newton
```

### 2. Set Up Development Environment
Using `uv` (recommended):
```bash
# Sync development environment with dev extras
uv sync --extra dev
```

Using `pip` in a virtual environment:
```bash
python -m venv .venv
source .venv/bin/activate
pip install -e ".[dev]" --extra-index-url https://pypi.nvidia.com/
```

Sources: `[pyproject.toml:114-118]()`

### 3. Make Changes and Validate
```bash
# Run tests locally
uv run --extra dev -m newton.tests

# Run linting/formatting via pre-commit
uvx pre-commit run -a
```

Sources: `[pyproject.toml:114-118]()`, `[.github/workflows/ci.yml:1-185]()`

## Development Workflow Overview

The development workflow bridges local coding with automated cloud validation by mapping local workspace actions directly to package targets and modules.

Diagram: Local Development to Test Execution Mapping
```mermaid
flowchart TD
    subgraph Local_Workspace["Local Workspace (Natural Language Space)"]
        direction TB
        A["Sync Dependencies"] --> B["Run Code Formatting"]
        B --> C["Execute Unit Tests"]
    end

    subgraph Code_Entity_Space["Code Entity Space"]
        direction TB
        D["uv_sync[\"uv sync --extra dev\"]"] --> E["pre_commit_run[\"uvx pre-commit run -a\"]"]
        E --> F["newton_tests[\"uv run --extra dev -m newton.tests\"]"]
    end

    A --- D
    B --- E
    C --- F
```
Sources: `[pyproject.toml:114-118]`, `[.github/workflows/ci.yml:1-185]`

## CI/CD Pipeline Overview

Newton uses GitHub Actions for continuous integration. The pipeline validates cross-platform support and dependency resolution. For details, see [CI/CD Pipeline Architecture](#10.3).

Diagram: CI/CD Pipeline Architecture Mapping
```mermaid
flowchart TB
    subgraph Triggers["Pipeline Triggers (Natural Language Space)"]
        Push["Push to main branch"]
        PR["Pull Request"]
        Tag["Tag v* Release"]
    end

    subgraph Code_Entities["Workflow Code Entities (.github/workflows/)"]
        direction TB
        CI_Workflow["ci.yml"] --> CompatJob["python-compatibility-test"]
        CompatJob --> InstallJob["dependency-install-test"]
        InstallJob --> UnitTestJob["newton-unittests"]
        
        Release_Workflow["release.yml"] --> BuildWheel["build_wheel"]
        BuildWheel --> PublishPyPI["publish-to-pypi"]
        BuildWheel --> GithubRelease["create-github-release"]
    end

    Push --> CI_Workflow
    PR --> CI_Workflow
    Tag --> Release_Workflow
```
Sources: `[.github/workflows/ci.yml:1-101]`, `[.github/workflows/release.yml:1-93]`

### Supported Test Platforms
Newton's CI pipeline validates code across multiple platforms:

| Platform | Runner Type | Purpose |
|----------|-------------|---------|
| **Ubuntu Latest** | GitHub Hosted | Primary Linux testing `[.github/workflows/ci.yml:62]()` |
| **Ubuntu ARM** | `ubuntu-24.04-arm` | ARM64 architecture (e.g., Jetson) validation `[.github/workflows/ci.yml:63]()` |
| **Windows Latest** | GitHub Hosted | Windows platform support `[.github/workflows/ci.yml:64]()` |
| **macOS Latest** | GitHub Hosted | macOS (CPU-only) support `[.github/workflows/ci.yml:65]()` |

Sources: `[.github/workflows/ci.yml:57-67]()`

## Detailed Contributing Guide

This page provides a high-level overview. Detailed information is organized into the following subsections:

| Page | Topic | Description |
|------|-------|-------------|
| [Development Environment Setup](#10.1) | Setup | Installing `uv`, managing `uv.lock`, and system dependencies `[pyproject.toml:1-184]()` |
| [Testing Framework](#10.2) | Testing | `unittest` organization, parallel execution, and coverage `[pyproject.toml:116]()` |
| [CI/CD Pipeline Architecture](#10.3) | Automation | GitHub Actions for PRs, docs deployment, and releases `[.github/workflows/ci.yml:1-185]()` |
| [Benchmarking with ASV](#10.4) | Performance | Tracking regressions using Airspeed Velocity `[asv.conf.json:1-23]()` |
| [Code Quality Tools and Standards](#10.5) | Standards | Ruff configuration, docstring styles, and naming conventions `[pyproject.toml:177-182]()` |
| [Documentation and API Reference Generation](#10.6) | Documentation | Sphinx build, API reference generation, and changelog workflow `[docs/api/newton.rst:1-85]()` |

Sources: `[pyproject.toml:1-184]`, `[.github/workflows/ci.yml:1-185]`, `[asv.conf.json:1-24]`, `[docs/api/newton.rst:1-86]`

## Code Quality Standards

Newton maintains strict coding standards to ensure maintainability and performance. For details, see [Code Quality Tools and Standards](#10.5).

- **Commit Messages**: Use imperative mood (e.g., "Fix X", not "Fixed X") `[CONTRIBUTING.md:7]()`.
- **Internal Modules**: `newton/_src/` is private; user-facing symbols must be exposed via public modules `[CONTRIBUTING.md:77]()`.
- **Formatting**: `Ruff` is used for Python linting and code formatting `[pyproject.toml:177-182]`.
- **Pre-commit**: Local code must pass `pre-commit` checks including `ruff`, `uv-lock`, and `typos` `[.github/workflows/ci.yml:1-185]()`.

Sources: `[pyproject.toml:177-182]`, `[CONTRIBUTING.md:7-77]`, `[.github/workflows/ci.yml:1-185]`

## Testing Overview

Newton uses a custom test runner that wraps `unittest`. For details, see [Testing Framework](#10.2).

- **Parallelism**: Runs in parallel processes by default to optimize execution time `[pyproject.toml:114-118]()`.
- **Isolating Tests**: Use the `-k` argument to filter specific tests (e.g., `test_examples`) `[pyproject.tests:1]()`.
- **Device Caching**: CI utilizes `actions/cache` to persist Warp kernel caches across runs `[.github/workflows/ci.yml:127-135]()`.

Sources: `[pyproject.toml:114-118]`, `[.github/workflows/ci.yml:127-135]`

## Documentation Workflow

Documentation is built using Sphinx and deployed to GitHub Pages. For details, see [Documentation and API Reference Generation](#10.6).

- **Environment**: Sphinx build requires `pandoc` for processing Jupyter notebooks `[pyproject.toml:131-133]()`.
- **API Generation**: `docs/generate_api.py` automatically discovers public modules from `newton.__all__` `[docs/api/newton.rst:1-25]()`.
- **Verification**: Pull requests verify that API docs are up-to-date by running verification targets and checking for git diffs `[.github/workflows/ci.yml:1-185]()`.

Sources: `[pyproject.toml:131-133]`, `[docs/api/newton.rst:1-25]`, `[.github/workflows/ci.yml:1-185]`

---

# Page: Development Environment Setup

# Development Environment Setup

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv.conf.json
- changelog/+mujoco-3-17-upgrade-ac6a1207.changed.md
- changelog/+mujoco-dampratio-refresh-4b7e2c91.changed.md
- docs/api/newton.rst
- pyproject.toml
- uv.lock

</details>



This page guides you through setting up a Newton development environment using `uv`, managing dependencies via lockfiles, and configuring pre-commit hooks for code quality. Newton is a GPU-accelerated physics engine, and its development environment is optimized for high-performance simulation workflows.

---

## Overview of Development Workflow

Newton uses **uv** as its primary package manager and workflow tool. The setup involves cloning the repository, synchronizing a virtual environment with specific "extras" (optional dependency groups), and installing git hooks to enforce coding standards.

### Environment Setup Flow

```mermaid
graph TB
    Clone["Clone Repository<br/>'git clone https://github.com/newton-physics/newton.git'"]
    InstallUV["Install uv<br/>'curl -LsSf https://astral.sh/uv/install.sh | sh'"]
    Sync["Sync Dependencies<br/>'uv sync --extra dev'"]
    PreCommit["Install Pre-commit Hooks<br/>'uvx pre-commit install'"]
    IDE["Configure IDE<br/>'Ruff + BasedPyright'"]
    Ready["Development Ready"]
    
    Clone --> InstallUV
    InstallUV --> Sync
    Sync --> PreCommit
    PreCommit --> IDE
    IDE --> Ready
```

**Sources:** [pyproject.toml:114-118]()

---

## Prerequisites and System Requirements

Newton requires a modern Python environment and specific hardware for GPU features.

| Requirement | Minimum | Notes |
|-------------|---------|-------|
| **Python** | 3.10 | 3.11+ recommended |
| **OS** | Linux (x86-64, aarch64), Windows (x86-64), or macOS (CPU only) | macOS has no GPU acceleration |
| **NVIDIA GPU** | Compute capability 7.5+ (Turing) for Warp 1.18+ | Older GPUs (Compute 5.2+ Maxwell) supported with Warp 1.17 |
| **NVIDIA Driver** | R580+ for Warp 1.18+ | R545+ for Warp 1.17 |
| **uv** | Latest | Recommended for dependency management |

**Sources:** [pyproject.toml:29]()

---

## Installing uv and Newton

The `uv` tool handles virtual environments and pins exact dependency versions using `uv.lock` [uv.lock:1-3]().

### 1. Install uv
**Linux/macOS:**
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh
```
**Windows:**
```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

### 2. Clone and Sync
```bash
git clone https://github.com/newton-physics/newton.git
cd newton
uv sync --extra dev
```
The `dev` extra includes simulation, importers, visualization, and testing tools [pyproject.toml:114-118]().

**Sources:** [pyproject.toml:114-118]()

---

## Dependency Group Architecture

Newton's dependencies are modularized to keep the core installation lightweight while providing rich features for importers and visualization [pyproject.toml:34-145]().

### Dependency Relationships

```mermaid
graph TD
    subgraph "Core Package"
        Newton[""newton"<br/>"warp-lang">=1.17.0"]
    end

    subgraph "Simulation & Assets"
        Sim[""sim"<br/>"mujoco-warp"~=3.17.0<br/>"mujoco"~=3.17.0"]
        Importers[""importers"<br/>"usd-core"<br/>"trimesh"<br/>"scipy"<br/>"coacd""]
        ONNX[""onnx"<br/>"warp-nn[onnx]"~=0.4.0"]
    end

    subgraph "Application Layer"
        Examples[""examples"<br/>"newton[sim]"<br/>"newton[importers]"<br/>"newton[onnx]"<br/>"pyglet"<br/>"imgui_bundle"<br/>"GitPython""]
        RTX[""rtx"<br/>"newton[importers]"<br/>"pyglet"<br/>"ovrtx"<br/>"ovstage""]
        Dev[""dev"<br/>"newton[examples]"<br/>"coverage[toml]"<br/>"viser""]
        Docs[""docs"<br/>"newton[importers]"<br/>"sphinx"<br/>"myst-parser"<br/>"GitPython""]
        Notebook[""notebook"<br/>"newton[examples]"<br/>"rerun-sdk[notebook]"<br/>"jupyterlab""]
    end

    subgraph "Machine Learning"
        Torch12[""torch-cu12"<br/>"newton[examples]"<br/>"torch">=2.7.0"]
        Torch13[""torch-cu13"<br/>"newton[examples]"<br/>"torch">=2.10.0"]
    end

    Newton --> Sim
    Newton --> Importers
    Newton --> ONNX
    Examples --> Dev
    Examples --> Torch12
    Examples --> Torch13
    RTX --> Dev
    Docs --> Dev
    Notebook --> Dev
```

**Sources:** [pyproject.toml:30-145](), [pyproject.toml:160-165](), [uv.lock:1-31]()

---

## Code Quality and Pre-commit Hooks

Newton uses **Ruff** for linting and formatting, **typos** for spell checking, and `uv lock` to ensure the lockfile stays updated.

### Configuration
- **Ruff**: Configured in `pyproject.toml` with a line length of 120 [pyproject.toml:177-181]().
- **Lockfile Management**: `uv.lock` pins exact versions of all dependencies for reproducibility [uv.lock:1-3]().

### Setup and Manual Checks
```bash
# Install pre-commit hooks
uvx pre-commit install

# Run all hooks manually via uvx
uvx pre-commit run -a

# Update a specific dependency in the lockfile
uv lock -P warp-lang --prerelease allow
```

**Sources:** [pyproject.toml:177-181](), [uv.lock:1-3]()

---

## Building and Testing

Newton utilizes `uv_build` as the build backend [pyproject.toml:1-3]().

### Running Tests
The test suite supports parallel execution and is based on `unittest`.
```bash
# Run all tests
uv run --extra dev -m newton.tests

# Run with specific torch extra for RL policy tests
uv run --extra dev --extra torch-cu12 -m newton.tests

# Run a specific test case
uv run --extra dev -m newton.tests.test_examples -k test_basic.example_basic_shapes
```

### Benchmarking
Newton uses **Airspeed Velocity (ASV)** for performance tracking [asv.conf.json:1-10]().
```bash
# Run benchmarks
uvx --with virtualenv asv run --launch-method spawn main^!
```

**Sources:** [pyproject.toml:1-3](), [asv.conf.json:1-23]()

---

## Summary of Key Commands

| Task | Command |
|------|---------|
| **Initial Setup** | `uv sync --extra dev` |
| **Install Pre-commit Hooks** | `uvx pre-commit install` |
| **List Examples** | `uv run -m newton.examples --list` |
| **Run Example** | `uv run -m newton.examples basic_pendulum` |
| **Run Tests** | `uv run --extra dev -m newton.tests` |
| **Run Benchmarks** | `uvx --with virtualenv asv run --launch-method spawn main^!` |
| **Update Lockfile (specific package)** | `uv lock -P warp-lang --prerelease allow` |
| **Update Lockfile (all packages)** | `uv lock -U` |

**Sources:** [pyproject.toml:114-118](), [asv.conf.json:1-23]()

---

# Page: Testing Framework

# Testing Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newton/tests/determinism/test_solver_determinism.py
- newton/tests/test_unittest_utils.py
- newton/tests/unittest_utils.py

</details>



## Purpose and Scope

This document details Newton's testing infrastructure, covering test organization, the parallel test runner and sharding mechanism, the `unittest_utils` module, device selection strategies, determinism testing, and output validation patterns. Newton utilizes a dynamic test generation pattern to ensure physical simulations and Warp kernels are rigorously validated across CPU and multiple CUDA device architectures without code duplication.

Sources: [newton/tests/unittest_utils.py:1-87](), [newton/tests/determinism/test_solver_determinism.py:1-68]()

---

## Test Execution Entry Point and Parallel Runner

Newton tests are orchestrated through `newton.tests`, leveraging a modified parallel runner derived from `unittest-parallel` located in `newton/tests/thirdparty/unittest_parallel.py`. 

### Command-Line Options
- `-j`, `--jobs`: Number of worker processes (defaults to all available cores) [newton/tests/thirdparty/unittest_parallel.py:174-179]().
- `-m`, `--maxjobs`: Maximum concurrent worker processes (defaults to 8) [newton/tests/thirdparty/unittest_parallel.py:180-185]().
- `-k`: Filter tests matching a substring pattern [newton/tests/thirdparty/unittest_parallel.py:147-153]().
- `--strict-warnings`: Escalates `DeprecationWarning` and warnings originating from `newton.*` modules to errors, while supporting allowlisted deprecation exceptions [newton/tests/unittest_utils.py:67-86]().
- `--junit-report-xml`: Exports execution results in JUnit XML format [newton/tests/thirdparty/unittest_parallel.py:186-188]().

```bash
# Execute test suite across all unique GPU architectures
python -m newton.tests --jobs 4 --strict-warnings
```

Sources: [newton/tests/thirdparty/unittest_parallel.py:126-192](), [newton/tests/unittest_utils.py:67-86]()

---

## Test Architecture and Sharding

The parallel runner spawns worker processes that execute test cases discovered via `unittest.TestLoader.discover()` [newton/tests/thirdparty/unittest_parallel.py:71-125](). The test utility system dynamically generates test methods per device using `add_function_test()`.

### Newton Testing System Architecture
```mermaid
graph TB
    subgraph "Execution_Layer"
        Runner["unittest_parallel.main()"]
        Discovery["unittest.TestLoader.discover()"]
    end
    
    subgraph "Device_Selection"
        Strategy["unittest_utils.get_selected_cuda_test_devices()"]
        Basic["'basic'"]
        Unique["'unique'"]
        Unique2x["'unique_or_2x'"]
    end
    
    subgraph "Test_Generation"
        AddFunc["unittest_utils.add_function_test()"]
        TestCase["unittest_utils.NewtonTestCase"]
    end

    Runner --> Discovery
    Discovery --> Strategy
    Strategy --> Basic
    Strategy --> Unique
    Strategy --> Unique2x
    Discovery --> AddFunc
    AddFunc --> TestCase
```

Sources: [newton/tests/thirdparty/unittest_parallel.py:71-125](), [newton/tests/unittest_utils.py:136-210]()

---

## Device Selection Strategy

Device allocation is managed by `get_selected_cuda_test_devices()` in `newton/tests/unittest_utils.py`, governed by the global `test_mode` variable [newton/tests/unittest_utils.py:61-188]().

### Device Selection Modes

| Mode | Behavior | Use Case |
|------|----------|----------|
| `basic` | CPU + first CUDA device (`cuda:0`) [newton/tests/unittest_utils.py:154-159]() | Fast local checks |
| `unique` | CPU + one device per unique CUDA architecture [newton/tests/unittest_utils.py:160-166]() | Multi-arch validation |
| `unique_or_2x` | Unique architectures, augmented with a second GPU if only one architecture exists [newton/tests/unittest_utils.py:168-174]() | **Default** CI/CD configuration |
| `all` | All available CPU and CUDA devices [newton/tests/unittest_utils.py:181-188]() | Exhaustive testing |

Sources: [newton/tests/unittest_utils.py:61-188]()

---

## Determinism and Solver Testing

Solver bit-for-bit determinism is validated under `wp.DeterministicMode.RUN_TO_RUN` within `newton/tests/determinism/test_solver_determinism.py` [newton/tests/determinism/test_solver_determinism.py:25-35]().

### Isolated Subprocess Execution
Because deterministic Warp kernels and GPU runtime execution states persist for the lifetime of a Python process, determinism tests invoke solver rollouts inside isolated subprocesses via `_run_isolated()` [newton/tests/determinism/test_solver_determinism.py:37-67]().

```mermaid
sequenceDiagram
    participant Test as "test_particle_determinism()"
    participant Subproc as "_run_isolated()"
    participant Worker as "Warp Kernel Runtime"
    
    Test->>Subproc: "Spawn isolated Python process"
    Subproc->>Worker: "_check_particle_determinism(device, solver_name)"
    Worker->>Worker: "Run rollout pass 1 (snapshot states)"
    Worker->>Worker: "Run rollout pass 2 (snapshot states)"
    Worker-->>Subproc: "Assert numpy array equality"
    Subproc-->>Test: "Exit code 0 on success"
```

Sources: [newton/tests/determinism/test_solver_determinism.py:25-146]()

---

## Validation Patterns and Output Assertions

Tests inheriting from `NewtonTestCase` are subject to strict output contracts and warning enforcement policies [newton/tests/test_unittest_utils.py:72-170]().

- **Output Regular Expressions**: Tests can assert expected stdout/stderr output using `expectOutputRegex()` or allow optional output via `allowOutputRegex()` [newton/tests/test_unittest_utils.py:125-161]().
- **Strict Warnings**: When enabled via `--strict-warnings`, any unallowlisted `DeprecationWarning` or warning originating from `newton.*` modules triggers a test failure [newton/tests/test_unittest_utils.py:22-70](). Allowlisted deprecation messages are explicitly replayed after validation [newton/tests/test_unittest_utils.py:90-113]().

Sources: [newton/tests/unittest_utils.py:67-137](), [newton/tests/test_unittest_utils.py:22-170]()

---

# Page: CI/CD Pipeline Architecture

# CI/CD Pipeline Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/CODEOWNERS
- .github/workflows/aws_gpu_tests.yml
- changelog/+rtx-dependency-update-7e3ac901.fixed.md
- docs/guide/visualization.rst
- newton/_src/viewer/viewer_rtx.py
- newton/tests/test_viewer_rtx.py

</details>



## Purpose and Scope

This document describes the continuous integration and continuous deployment (CI/CD) infrastructure for Newton (`https://github.com/newton-physics/newton`). The system uses GitHub Actions to automate multi-platform testing across CPU and NVIDIA GPU architectures, manage documentation deployment, run performance benchmarks, and handle package releases. A key component of the pipeline is its dynamic integration with AWS EC2 to spin up GPU runners for physics validation and kernel caching.

Sources: [.github/workflows/ci.yml:1-15](), [.github/workflows/aws_gpu_tests.yml:1-15]()

---

## Workflow Architecture Overview

Newton's CI/CD strategy orchestrates localized checks, cloud-based GPU validation, and release pipelines.

### Workflow Integration Architecture
```mermaid
graph TD
    subgraph "Triggers"
        PR["PullRequest"]
        PushMain["PushToMain"]
        Tag["TagVRelease"]
        Sched["ScheduledNightly"]
    end

    subgraph "Orchestration Workflows"
        W_PR["ci.yml"]
        W_REL["release.yml"]
        W_SCHED["scheduled_nightly.yml"]
    end

    subgraph "Execution Environments"
        GHA["GitHubActionsCPU"]
        AWS["AWSEC2GPU"]
    end

    PR --> W_PR
    PushMain --> W_PR
    Tag --> W_REL
    Sched --> W_SCHED

    W_PR --> GHA
    W_PR --> W_AWS_TEST["aws_gpu_tests.yml"]
    
    W_SCHED --> W_MIN_DEP["minimum_deps_tests.yml"]
    W_SCHED --> W_WARP_NIGHT["warp_nightly_tests.yml"]
    W_SCHED --> W_AWS_BENCH["aws_gpu_benchmarks.yml"]
    
    W_AWS_TEST --> AWS
    W_MIN_DEP --> AWS
    W_WARP_NIGHT --> AWS
    W_AWS_BENCH --> AWS
```
Sources: [.github/workflows/ci.yml:7-25](), [.github/workflows/aws_gpu_tests.yml:4-8](), [.github/workflows/release.yml:7-10](), [.github/workflows/scheduled_nightly.yml:1-10]()

---

## Core CI Components

### 1. Multi-Platform CPU Testing (`ci.yml`)
The core validation suite runs across multiple operating systems and Python versions to ensure portability.

* **Python Compatibility**: Executes tests via `newton.tests.test_python_compatibility` across Python 3.10 through 3.14 on `ubuntu-latest` [.github/workflows/ci.yml:47-56]().
* **Dependency Validation**: Runs `uv sync --dry-run` to check `pyproject.toml` dependency resolution on `ubuntu-latest`, `ubuntu-24.04-arm`, `windows-latest`, and `macos-latest` [.github/workflows/ci.yml:58-91]().
* **Unit Test Execution**: Runs unit tests via `uv run --extra dev -m newton.tests` [.github/workflows/ci.yml:150](). On ARM runners, necessary graphics libraries (`libx11-dev`, `libgl1-mesa-dev`) are installed [.github/workflows/ci.yml:117-121]().

Sources: [.github/workflows/ci.yml:1-279]()

### 2. AWS GPU Infrastructure (`aws_gpu_tests.yml`)
Because physics and Warp kernels require NVIDIA hardware, Newton provisions on-demand AWS EC2 GPU instances using `machulav/ec2-github-runner` [.github/workflows/aws_gpu_tests.yml:1-8]().

### GPU Runner Lifecycle
```mermaid
sequenceDiagram
    participant GHA as "GitHubActions"
    participant AWS_API as "ConfigureAWSCredentials"
    participant EC2 as "InstanceG7e2xlarge"
    participant Codecov as "Codecov"

    GHA->>AWS_API: "AssumeRole"
    GHA->>AWS_API: "StartEC2Runner"
    AWS_API->>EC2: "ProvisionInstance"
    EC2->>GHA: "RegisterSelfHostedRunner"
    GHA->>EC2: "uv run --extra torch-cu13 -m newton.tests"
    Note over EC2: Executes Warp CUDA Kernels
    EC2->>Codecov: "UploadCoverageXML"
    GHA->>AWS_API: "TerminateEC2Runner"
```
Sources: [.github/workflows/aws_gpu_tests.yml:96-131](), [.github/workflows/aws_gpu_tests.yml:206-211]()

* **Instance Configuration**: Defaults to `g7e.2xlarge` with fallback support for `g6e.2xlarge` [.github/workflows/aws_gpu_tests.yml:15-17]().
* **Cache Management**: Restores Warp JIT caches at `/actions-runner/.cache/warp` to avoid redundant compilation [.github/workflows/aws_gpu_tests.yml:173-178]().

Sources: [.github/workflows/aws_gpu_tests.yml:1-456]()

### 3. Benchmarking with ASV (`aws_gpu_benchmarks.yml`)
Performance regression tracking uses Airspeed Velocity (ASV) on dedicated GPU instances.
* Compares performance between a reference commit and `base_ref` [.github/workflows/aws_gpu_benchmarks.yml:135-136]().
* Configures benchmark environments using `uvx asv machine --yes` [.github/workflows/aws_gpu_benchmarks.yml:159-160]().

Sources: [.github/workflows/aws_gpu_benchmarks.yml:1-285]()

---

## Documentation Deployment

Documentation is built using Sphinx (`sphinx-build -W`) and deployed to GitHub Pages [.github/workflows/docs-dev.yml:47](), [.github/workflows/docs-release.yml:80]().

| Target | Workflow File | Trigger Event | Destination URL Path |
| :--- | :--- | :--- | :--- |
| **Development** | `docs-dev.yml` | Push to `main` | `/latest/` |
| **Release** | `docs-release.yml` | Tag `v*` | `/stable/` and `/<version>/` |

* **Versioning**: Release documentation updates the version switcher via `scripts/ci/update_docs_switcher.py` [.github/workflows/docs-release.yml:125-129]().
* **API Check**: Pull requests verify documentation generation via `python docs/generate_api.py` [.github/workflows/pr.yml:75-80]().

Sources: [.github/workflows/docs-dev.yml:1-108](), [.github/workflows/docs-release.yml:1-171](), [.github/workflows/pr.yml:75-82]()

---

## Scheduled and Specialized Testing

* **Scheduled Nightly Tests (`scheduled_nightly.yml`)**: Runs daily at 9 AM UTC to check for `warp-lang` nightly updates and trigger multi-GPU tests, benchmark cache fills, and minimum dependency suites [.github/workflows/scheduled_nightly.yml:1-111]().
* **Minimum Dependency Testing (`minimum_deps_tests.yml`)**: Resolves lowest direct dependencies via `uv sync --resolution lowest-direct` on AWS EC2 instances [.github/workflows/minimum_deps_tests.yml:135-138]().
* **Pre-commit Hooks**: Defined in `.pre-commit-config.yaml`, enforcing `ruff`, `typos`, and code formatting standards [.pre-commit-config.yaml:32-66]().
* **License Verification (`pr_license_check.yml`)**: Validates Apache-2.0 and CC-BY-4.0 license headers using `apache/skywalking-eyes/header` [.github/workflows/pr_license_check.yml:36-50]().

Sources: [.github/workflows/scheduled_nightly.yml:1-282](), [.github/workflows/minimum_deps_tests.yml:1-258](), [.pre-commit-config.yaml:1-67](), [.github/workflows/pr_license_check.yml:1-50]()

---

## Release and Distribution

Releases are triggered by Git tags via `release.yml`.
1. **Wheel Build**: Builds Python distributions using `uv build --wheel` [.github/workflows/release.yml:33-34]().
2. **PyPI Publishing**: Uploads packages to PyPI via `pypa/gh-action-pypi-publish` under a protected environment [.github/workflows/release.yml:41-64]().
3. **GitHub Release**: Creates a draft GitHub release with attached wheel artifacts using `gh release create` [.github/workflows/release.yml:66-93]().

Sources: [.github/workflows/release.yml:1-93]()

---

# Page: Benchmarking with ASV

# Benchmarking with ASV

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv.conf.json
- asv/benchmarks/simulation/bench_cloth.py
- asv/tests/test_benchmark_simulation.py
- changelog/+mujoco-3-17-upgrade-ac6a1207.changed.md
- changelog/+mujoco-dampratio-refresh-4b7e2c91.changed.md
- docs/api/newton.rst
- pyproject.toml
- uv.lock

</details>



This document describes Newton's performance benchmarking infrastructure using the Airspeed Velocity (ASV) framework. It covers configuration, benchmark organization, execution, and technical implementation of simulation, setup, and compilation benchmarks.

## Overview

Newton uses [Airspeed Velocity](https://asv.readthedocs.io/) (ASV) to track performance across commits. ASV automatically checks out different git revisions, builds the project, runs benchmarks, and generates performance comparison reports. This enables tracking regressions and improvements over time [asv.conf.json:1-23]().

The benchmarking suite measures:
- **Simulation Throughput**: Step times across different solvers (`SolverMuJoCo`, `SolverKamino`, XPBD) and robot types [asv/benchmarks/simulation/bench_mujoco.py:128-138]().
- **Initialization Cost**: Model initialization and solver setup times via `ModelBuilder.finalize()` [asv/benchmarks/setup/bench_model.py:30-78]().
- **Cold Start Times**: Kernel compilation and module loading overhead [asv/benchmarks/compilation/bench_example_load.py:21-40]().
- **Metric Tracking**: Convergence iterations, real-time factors, and coefficient of variation for step jitter [asv/benchmarks/simulation/bench_mujoco.py:26-40]().

Sources: [asv/benchmarks/simulation/bench_mujoco.py:26-138](), [asv/benchmarks/setup/bench_model.py:30-78](), [asv/benchmarks/compilation/bench_example_load.py:21-40](), [asv.conf.json:1-23]()

## Configuration and CI Integration

ASV configuration is stored in `asv.conf.json` at the repository root. Key configuration parameters include `benchmark_dir`, `results_dir`, `html_dir`, and `default_benchmark_timeout` [asv.conf.json:1-23]().

| Parameter | Value | Description |
|-----------|-------|-------------|
| `benchmark_dir` | `"asv/benchmarks"` | Directory containing benchmark definitions [asv.conf.json:10-10]() |
| `results_dir` | `"asv/results"` | Raw benchmark results [asv.conf.json:12-12]() |
| `html_dir` | `"asv/html"` | Generated HTML reports [asv.conf.json:13-13]() |
| `default_benchmark_timeout` | `600` | Default timeout in seconds [asv.conf.json:15-15]() |

### Build and Install Pipeline
ASV builds Newton from source for each benchmarked commit. The `install_command` ensures specific versions of dependencies (Warp, MuJoCo, PyTorch) are installed before Newton itself [asv.conf.json:17-22]().

Sources: [asv.conf.json:1-23](), [pyproject.toml:170-170]()

## Benchmark Organization

Newton organizes benchmarks into logical categories within the `asv/benchmarks` directory.

### Data Flow and Module Relationships
The following diagram illustrates how the benchmarking harness (`asv_runner`) interacts with benchmark modules (`simulation/bench_*.py`, `setup/bench_model.py`), shared definitions (`benchmark_mujoco.py`), and Newton engine components (`ModelBuilder`, `Model`, `SolverMuJoCo`, `SolverKamino`).

```mermaid
graph TD
    subgraph "ASV Harness"
        Runner["asv_runner"]
        Discovery["disc_benchmarks()"]
    end

    subgraph "Newton Benchmarks"
        SimBench["bench_mujoco.py / bench_kamino.py"]
        SetupBench["setup/bench_model.py"]
        SharedMJ["benchmark_mujoco.py"]
        Metrics["SimulationMetrics"]
    end

    subgraph "Newton Engine"
        MB["ModelBuilder"]
        Model["Model"]
        SolverMJ["SolverMuJoCo"]
        SolverKamino["SolverKamino"]
    end

    Runner --> SimBench
    SimBench --> SharedMJ
    SharedMJ --> MB
    MB --> Model
    Model --> SolverMJ
    Model --> SolverKamino
    SimBench --> Metrics
    Metrics --> SolverMJ
    Discovery --> SimBench
```

**Benchmark Categories:**

- **simulation/**: Runtime performance of physics simulation. Includes `bench_mujoco.py` for rigid bodies [asv/benchmarks/simulation/bench_mujoco.py:128-138](), `bench_kamino.py` for constrained multi-body systems [asv/benchmarks/simulation/bench_kamino.py:122-127](), and `bench_cloth.py` for soft bodies [asv/benchmarks/simulation/bench_cloth.py:23-41]().
- **setup/**: Initialization costs for models via `ModelBuilder.finalize()` [asv/benchmarks/setup/bench_model.py:53-54](), solvers, and viewers. This also includes `bench_sdf.py` for SDF generation [asv/benchmarks/setup/bench_sdf.py:153-164]().
- **compilation/**: Cold start performance including kernel compilation and module loading [asv/benchmarks/compilation/bench_example_load.py:26-41]().

Sources: [asv/benchmarks/simulation/bench_mujoco.py:128-138](), [asv/benchmarks/simulation/bench_kamino.py:122-127](), [asv/benchmarks/simulation/bench_cloth.py:23-41](), [asv/benchmarks/setup/bench_model.py:53-54](), [asv/benchmarks/setup/bench_sdf.py:153-164](), [asv/benchmarks/compilation/bench_example_load.py:26-41]()

## Key Performance Indicators (KPI)

Newton uses specific prefixes to categorize benchmarks by duration and importance.

| Prefix | Purpose | Typical Scale | Example |
|--------|---------|---------------|---------|
| `Fast` | Rapid iteration checks | 256 Worlds | `FastDRLegs` [asv/benchmarks/simulation/bench_kamino.py:167-173]() |
| `Kpi` | Deep performance tracking | 8192 Worlds | `KpiInitializeModel` [asv/benchmarks/setup/bench_model.py:78-81]() |
| `Slow` | Cold-start / Cache-clearing | 1 Frame | `SlowExampleRobotAnymal` [asv/benchmarks/compilation/bench_example_load.py:15-41]() |

### Simulation Metrics Tracking
Newton tracks more than just execution time. The `_SimulationMetricTracks` and `_SimulationMetricTracksMuJoCo` classes provide specific trackers:
- `track_solver_niter_mean`: Average solver iterations per step [asv/benchmarks/simulation/bench_mujoco.py:30-33]().
- `track_real_time_factor`: Simulation speed relative to wall clock [asv/benchmarks/simulation/bench_mujoco.py:195-195]().
- `track_step_time_cv_pct`: Coefficient of variation to detect simulation jitter [asv/benchmarks/simulation/bench_mujoco.py:187-193]().

Sources: [asv/benchmarks/simulation/bench_mujoco.py:30-195](), [asv/benchmarks/simulation/bench_kamino.py:167-173](), [asv/benchmarks/setup/bench_model.py:78-81]()

## Implementation Details

### Simulation Benchmarking with CUDA Graphs
To measure pure solver performance without Python overhead, simulation benchmarks use `wp.capture_launch()` with pre-captured CUDA graphs.

```mermaid
sequenceDiagram
    participant B as "Benchmark Setup"
    participant W as "DRLegsBenchmarkWorkload"
    participant G as "wp.capture_begin"
    participant S as "SolverKamino"

    B->>W: "Initialize Workload"
    W->>S: "create_solver()"
    W->>G: "wp.capture_begin()"
    G->>S: "step()"
    W->>G: "wp.capture_end()"
    Note over B, S: "Benchmark Execution Loop"
    loop "num_frames"
        B->>G: "wp.capture_launch()"
    end
    B->>S: "wp.synchronize_device()"
```

The `_FastBenchmark` class in Kamino benchmarks captures the `graph` and `reset_graph` during `setup()` [asv/benchmarks/simulation/bench_kamino.py:124-125]() and executes them in `time_simulate()` [asv/benchmarks/simulation/bench_kamino.py:133-138]().

### Setup and Initialization
Benchmarks in `asv/benchmarks/setup/bench_model.py` track the latency of building large-scale environments.
- `time_initialize_model`: Measures `builder.finalize()` which converts the high-level `ModelBuilder` into a low-level `Model` [asv/benchmarks/setup/bench_model.py:171-174]().
- `time_initialize_solver`: Measures the time to allocate solver-specific GPU buffers [asv/benchmarks/setup/bench_model.py:107-110]().
- `peakmem_initialize_model_cpu`: Tracks peak memory usage (RSS) during model construction [asv/benchmarks/setup/bench_model.py:200-200]().

The `FastBuildSdf` benchmark in `asv/benchmarks/setup/bench_sdf.py` measures the time taken to build Signed Distance Fields (SDFs) from meshes. It uses an icosphere with approximately 5120 triangles, representative of typical collision meshes. The benchmark builds multiple SDFs per timing sample to amortize GPU boost-clock and thermal transients [asv/benchmarks/setup/bench_sdf.py:153-164](). The `_build_sdf` helper function ensures that the edge-simplification pass, which is unrelated to the SDF build time, is skipped when supported [asv/benchmarks/setup/bench_sdf.py:31-41]().

### Compilation Benchmarks
These benchmarks measure the time required to load the engine and compile kernels from scratch. The `setup()` method calls `wp.clear_kernel_cache()` and `wp.clear_lto_cache()` to invalidate all cached artifacts [asv/benchmarks/compilation/bench_example_load.py:22-23](). The benchmark then executes an example via `subprocess.run()` to capture the full process lifetime [asv/benchmarks/compilation/bench_example_load.py:39-40]().

Sources: [asv/benchmarks/simulation/bench_kamino.py:124-138](), [asv/benchmarks/setup/bench_model.py:107-200](), [asv/benchmarks/setup/bench_sdf.py:31-164](), [asv/benchmarks/compilation/bench_example_load.py:22-40]()

## Summary of Tracked Robots and Scenes

| Robot/Scene | Solver | World Count | Metric Source |
|-------------|--------|-------------|---------------|
| `humanoid` | MuJoCo | 8192 | `bench_mujoco.py` [asv/benchmarks/simulation/bench_mujoco.py:117-124]() |
| `dr_legs` | Kamino | 4096 | `bench_kamino.py` [asv/benchmarks/simulation/bench_kamino.py:193-198]() |
| `anymal` | MuJoCo | 1 | `bench_anymal.py` [asv/benchmarks/simulation/bench_anymal.py:69-72]() |
| `franka_cabinet`| MuJoCo | 4096 | `bench_model.py` [asv/benchmarks/setup/bench_model.py:185-188]() |
| `quadruped` | XPBD | 200 | `bench_quadruped_xpbd.py` [asv/benchmarks/simulation/bench_quadruped_xpbd.py:51-54]() |

Sources: [asv/benchmarks/simulation/bench_mujoco.py:117-124](), [asv/benchmarks/simulation/bench_kamino.py:193-198](), [asv/benchmarks/simulation/bench_anymal.py:69-72](), [asv/benchmarks/setup/bench_model.py:185-188](), [asv/benchmarks/simulation/bench_quadruped_xpbd.py:51-54]()

---

# Page: Code Quality Tools and Standards

# Code Quality Tools and Standards

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .agents/skills/release-notes/SKILL.md
- changelog/+namespace-alias-warning-location-6b2d9e41.fixed.md
- changelog/4516.deprecated.1.md
- docs/solvers/mujoco.rst
- newton/_src/sim/model.py
- newton/_src/solvers/coupled/model_view.py
- newton/_src/solvers/mujoco/joint_springs.py
- newton/_src/utils/deprecation.py
- newton/tests/test_joint_springs.py

</details>



This page documents the code quality tools, static analysis configurations, deprecation policies, coding guidelines, and agent skill sets used in the Newton codebase to maintain consistency, type safety, documentation validity, and long-term API stability.

## Code Quality Tools Overview

Newton employs a suite of automated code quality tools integrated into local development workflows via `pre-commit` hooks and CI pipelines on GitHub Actions, managed through `uv` [[.agents/skills/release-notes/SKILL.md:9-10](), [.pre-commit-config.yaml:17-67]()]. 

### Quality Control Mapping

The following diagram associates high-level quality goals with the precise code entities and tools responsible for enforcing them.

"Quality Control Mapping"
```mermaid
graph TB
    subgraph "Natural Language Space"
        STYLE["Consistent Style"]
        BUGS["Static Bug Detection"]
        TYPES["Type Safety"]
        DOCS["Valid Documentation"]
        SPELL["Correct Spelling"]
        PATCH_USAGE["Correct Patch Usage"]
    end

    subgraph "Code Entity Space"
        RUFF["ruff-pre-commit<br/>(Linter/Formatter)"]
        PYRIGHT["basedpyright<br/>(Type Checker)"]
        TYPOS["crate-ci/typos<br/>(Spell Checker)"]
        SPHINX["docs/conf.py<br/>(Doc Generator)"]
        PRECOMMIT[".pre-commit-config.yaml<br/>(Hook Manager)"]
        WARP_SYN["scripts/check_warp_array_syntax.py"]
        NO_PATCH_SYS["no-patch-dict-sys-modules<br/>(grep hook)"]
    end

    STYLE --- RUFF
    BUGS --- RUFF
    TYPES --- PYRIGHT
    DOCS --- SPHINX
    SPELL --- TYPOS
    PATCH_USAGE --- NO_PATCH_SYS
    
    PRECOMMIT --> RUFF
    PRECOMMIT --> TYPOS
    PRECOMMIT --> WARP_SYN
    PRECOMMIT --> NO_PATCH_SYS
    
    subgraph "Configuration Files"
        PYPROJ["pyproject.toml"]
        UVLOCK["uv.lock"]
    end
    
    RUFF -.-> PYPROJ
    TYPOS -.-> PYPROJ
    PYRIGHT -.-> PYPROJ
```

Sources: [.pre-commit-config.yaml:17-67]()

---

## Ruff Linting and Formatting

`Ruff` serves as Newton's unified linter and code formatter.

### Configuration and Execution
* **Linting:** Integrated via the `ruff` pre-commit hook with automatic fixing enabled (`--fix`) for style violations and common errors [.pre-commit-config.yaml:32-38]().
* **Formatting:** Enforced via `ruff-format` to maintain identical syntax formatting across all modules [.pre-commit-config.yaml:40]().
* **Local Run:** Developers run linting and checks locally using `uvx pre-commit run -a` [.agents/skills/release-notes/SKILL.md:9-10]().

Sources: [.pre-commit-config.yaml:32-40](), [.agents/skills/release-notes/SKILL.md:9-10]()

---

## Typos Spell Checker and basedpyright Configuration

### Typos Spell Checker
The `crate-ci/typos` pre-commit hook scans codebase source files, docstrings, and documentation for spelling mistakes [.pre-commit-config.yaml:48-52](). It is configured to ignore build artifacts, binary files, and non-Python assets [.pre-commit-config.yaml:52]().

### basedpyright Static Type Checking
Newton uses `basedpyright` for static type checking. Configuration settings are housed within `pyproject.toml`, defining strict type-checking parameters, module include/exclude paths, and typing stub paths. Type safety is especially critical around NVIDIA Warp array annotations and multi-backend solver model views.

Sources: [.pre-commit-config.yaml:48-52]()

---

## Deprecation Policy, Allowlists, and Warnings

To safely evolve APIs (such as transitioning joint spring attributes or namespace properties), Newton implements a strict deprecation policy using utility helpers defined in `newton/_src/utils/deprecation.py` [newton/_src/utils/deprecation.py:1-140]().

### Deprecation Mechanisms
1. **Warning Generation (`warn_deprecation`)**: 
   The function `warn_deprecation(message)` inspects current call stacks to bypass internal Newton forwarding frames, ensuring that `NewtonDeprecationWarning` points directly to caller user code [newton/_src/utils/deprecation.py:18-33]().
2. **Unavailable and Removed Attributes (`UnavailableAttribute`, `RemovedAttribute`)**:
   Attributes slated for removal are converted into data descriptors that intercept reads, writes, and deletions, raising an `AttributeError` with explicit migration instructions rather than silently failing [newton/_src/utils/deprecation.py:35-90]().
3. **Namespaced Aliases**:
   Namespaced attributes (e.g., legacy MuJoCo attributes like `Model.mujoco.dof_passive_stiffness`) issue deprecation warnings and point users to canonical core arrays (`Model.joint_stiffness`) [newton/_src/solvers/mujoco/joint_springs.py:29-55]().

Sources: [newton/_src/utils/deprecation.py:1-140](), [newton/_src/solvers/mujoco/joint_springs.py:29-55]()

---

## Coding Standards and Conventions

### Warp Syntax Standards
A custom validation script, `scripts/check_warp_array_syntax.py`, checks for correct Warp array type signatures during pre-commit [.pre-commit-config.yaml:53-60]().
* **Bracket Syntax:** Use bracket syntax `wp.array[wp.vec3]` or `wp.array2d[float]`. Parenthesized instantiation like `wp.array(dtype=...)` is prohibited in kernel signatures.
* **Array Dimensions:** Use `wp.array[X]` instead of deprecated `wp.array1d[X]` shorthand.
* **Implicit Synchronization:** Avoid calling `wp.synchronize()` immediately prior to `.numpy()` calls since `.numpy()` performs a synchronous copy implicitly.

### Test Isolation and `patch.dict(sys.modules)`
The `no-patch-dict-sys-modules` hook prevents direct usage of `patch.dict(sys.modules)` in tests [.pre-commit-config.yaml:61-67](). Direct patching of `sys.modules` can inadvertently purge module references (such as compiled Warp extensions) mid-test. Tests should instead rely on `patch_sys_module`.

Sources: [.pre-commit-config.yaml:53-67]()

---

## Agent Skills and Guidelines

Newton integrates specialized AI assistant guidelines under `.agents/` and `.claude/` directories to govern automated code contributions, reviews, and release notes generation.

### Agent Skill Structure

"Agent Skill Architecture"
```mermaid
graph TB
    subgraph "Agent Integration Space"
        AGENTS_ROOT[".agents/"]
        CLAUDE_ROOT[".claude/"]
        RELEASE_SKILL[".agents/skills/release-notes/SKILL.md"]
        REVIEW_SKILL[".agents/skills/code-review-newton/SKILL.md"]
        CLAUDE_REVIEW[".claude/skills/code-review-newton/SKILL.md"]
    end

    subgraph "Execution Guidelines"
        COMMIT_RULES["Imperative Commit Messages<br/>(e.g., 'Fix X')"]
        PRE_COMMIT["Pre-commit Validation<br/>(uvx pre-commit run -a)"]
        API_AUDIT["Public API Audit"]
        RELEASE_WORKFLOW["Towncrier Changelog Workflow"]
    end

    AGENTS_ROOT --> RELEASE_SKILL
    AGENTS_ROOT --> REVIEW_SKILL
    CLAUDE_ROOT --> CLAUDE_REVIEW
    
    RELEASE_SKILL --> RELEASE_WORKFLOW
    REVIEW_SKILL --> COMMIT_RULES
    CLAUDE_REVIEW --> PRE_COMMIT
```

Sources: [.agents/skills/release-notes/SKILL.md:1-10]()

### Key Agent Instructions
* **Branching & Commits:** Agents must perform work in feature branches and format commit messages in the imperative mood with strict line length limits [.agents/skills/release-notes/SKILL.md:1-10]().
* **Validation:** Before submitting changes, agents must verify that regression tests fail without the fix and run `uvx pre-commit run -a` locally [.agents/skills/release-notes/SKILL.md:9-10]().
* **Release Drafting:** When drafting release notes or changelogs, agents utilize Towncrier sources and avoid mentioning internal audit metadata or release candidates [.agents/skills/release-notes/SKILL.md:33-43]().

Sources: [.agents/skills/release-notes/SKILL.md:1-43]()

---

# Page: Documentation and API Reference Generation

# Documentation and API Reference Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- PUBLICATIONS.md
- asv.conf.json
- changelog/+mujoco-3-17-upgrade-ac6a1207.changed.md
- changelog/+mujoco-dampratio-refresh-4b7e2c91.changed.md
- changelog/+steel-4d1f7c62.added.md
- changelog/+vbd-tuning-guide-28b167cd.added.md
- changelog/4516.added.md
- changelog/4516.changed.1.md
- changelog/4516.changed.2.md
- changelog/4516.changed.3.md
- changelog/4516.changed.md
- changelog/4516.deprecated.md
- docs/_static/custom.css
- docs/api/newton.rst
- docs/concepts/simulation_tuning.rst
- docs/concepts/simulation_tuning_vbd.rst
- docs/images/vbd_tuning_bag_stretch_sweep.gif
- docs/images/vbd_tuning_contact_distances.svg
- docs/images/vbd_tuning_dat_planar_truncation.svg
- docs/images/vbd_tuning_one_ring.svg
- docs/images/vbd_tuning_stack_contact_stiffness.gif
- docs/index.rst
- pyproject.toml
- uv.lock

</details>



This page details the processes and tools used to generate the Newton physics engine documentation and API reference. It covers the Sphinx build system configured in `docs/conf.py`, the `docs/generate_api.py` script for autosummary generation, custom Sphinx extensions in `docs/_ext/`, the integration of Jupyter notebooks for tutorials via `nbsphinx`, and the workflow for managing changelogs and releases [pyproject.toml:120-136]().

## Sphinx Documentation Build

The Newton documentation is built using Sphinx, converting reStructuredText (`.rst`) and MyST Markdown files into HTML and other output formats. The core build configuration is defined in `docs/conf.py`.

### Configuration (`docs/conf.py`)

The Sphinx configuration file establishes project metadata, extensions, and build behaviors:

*   **Project Metadata**: Project title, copyright, author, and release version are dynamically resolved or set to align with the core package configuration defined in `pyproject.toml` [pyproject.toml:5-10]().
*   **Import Paths**: The `docs/` directory and its `_ext/` subdirectory are added to the Python path to allow Sphinx to load custom documentation extensions.
*   **Extensions**: The build pipeline loads various extensions including `myst_parser`, `nbsphinx`, `sphinx.ext.autodoc`, `sphinx.ext.napoleon`, `sphinx.ext.intersphinx`, `sphinx.ext.autosummary`, `sphinx.ext.extlinks`, `sphinx.ext.githubpages`, `sphinx.ext.doctest`, `sphinx.ext.mathjax`, `sphinx.ext.linkcode`, `sphinxcontrib.mermaid`, `sphinx_copybutton`, `sphinx_design`, `sphinx_tabs.tabs`, and custom extensions (`autodoc_filter`, `autodoc_wpfunc`, `experimental`) [pyproject.toml:120-136]().
*   **Notebook Execution**: `nbsphinx` executes embedded Jupyter notebooks automatically during the build (`nbsphinx_execute = "auto"`) with configured timeouts and prolog injection for downloading, GitHub links, and Colab opening [pyproject.toml:120-136]().
*   **Pandoc Integration**: `nbsphinx` requires Pandoc for notebook conversion; a helper function checks for bundled or system Pandoc binaries [pyproject.toml:120-136]().

### Custom Extensions

Newton implements custom extensions within `docs/_ext/` to tailor Sphinx output:
*   `autodoc_filter`: Adjusts `sphinx.ext.autodoc` behavior for dataclass fields, ensuring observable fields with attribute docstrings and `None` defaults are documented while private members remain hidden [pyproject.toml:120-136]().
*   `autodoc_wpfunc`: Handles documentation formatting for Warp kernel functions.
*   `experimental`: Provides directives to mark experimental features across manuals and API references.

Sources:
* `pyproject.toml` [pyproject.toml:120-136]()

---

## API Reference Generation (`generate_api.py`)

The `docs/generate_api.py` script automatically generates reStructuredText files for the public API modules exposed by Newton. These files leverage the `autosummary` directive to produce structured API reference pages.

### Workflow

1.  **Module Discovery**: The script imports the top-level `newton` package and iterates through `newton.__all__` [docs/api/newton.rst:1-85]().
2.  **Validation**: It invokes helper functions like `public_symbols()` to guarantee that modules strictly enforce public exports via `__all__` [docs/api/newton.rst:1-85]().
3.  **RST Generation**: For each public module, `write_module_page()` generates a `.rst` file inside `docs/api/` containing `py:module`, `currentmodule`, and `autosummary` directives [docs/api/newton.rst:1-85]().
4.  **Stub Creation**: Sphinx processes these files during the build to emit stub pages under `docs/api/_generated/` [docs/api/newton.rst:27-57]().

### Diagram: API Reference Generation Flow

```mermaid
graph TD
    UserRun["User run: python docs/generate_api.py"] --> ImportPkg["Import newton package: newton/__init__.py"]
    ImportPkg --> ReadAll["Read newton.__all__"]
    ReadAll --> IterateMod["For each module in newton.__all__"]
    IterateMod --> ValidateSym["Call public_symbols()"]
    ValidateSym --> WriteRst["Generate docs/api/<module>.rst"]
    WriteRst --> SphinxBuild["Sphinx Build Process: docs/conf.py"]
    SphinxBuild --> GenStubs["Generate docs/api/_generated/<symbol>.rst"]
    GenStubs --> EmitHtml["Emit HTML Documentation"]

    subgraph "Code Entity Space"
        InitPy["newton/__init__.py"]
        GenApiPy["docs/generate_api.py"]
        NewRst["docs/api/newton.rst"]
        ConfPy["docs/conf.py"]
    end

    InitPy --> ReadAll
    GenApiPy --> UserRun
    NewRst --> WriteRst
    ConfPy --> SphinxBuild
```

Sources:
* `docs/api/newton.rst` [docs/api/newton.rst:1-85]()

---

## Tutorials and Notebook Integration

Jupyter notebooks function as interactive tutorials within the documentation. Processed via `nbsphinx`, they execute computational cells during documentation builds and embed outputs directly into HTML pages. Dynamic prologs inject links for Google Colab, GitHub, and local downloads.

Sources:
* `pyproject.toml` [pyproject.toml:120-136]()

---

## Changelog and Release Workflow

Newton follows PEP 440 versioning, sourcing package versions from `pyproject.toml` [pyproject.toml:5-10]().

### Release Process

1.  **Changelog Management**: Changelog entries and pending changes are tracked via Towncrier fragments [pyproject.toml:120-136]().
2.  **Public API Audits**: Prior to tagging releases, the `release-audit` helper tool checks public symbol tables, deprecation warnings, and experimental annotations [pyproject.toml:120-136]().
3.  **Version Bumping**: Package version strings are updated in `pyproject.toml`, followed by running `docs/generate_api.py` to synchronize generated reference stubs [pyproject.toml:5-10]().
4.  **Tagging and CI/CD**: Pushing release tags triggers GitHub Actions workflows (`release.yml`) to build distributions, publish packages, and deploy documentation [pyproject.toml:120-136]().

### Diagram: Release Documentation Workflow

```mermaid
graph TD
    Commit["Developer Commit Changes"] --> Towncrier["Add Towncrier Changelog Fragment"]
    Towncrier --> Audit["Run release-audit Skill"]
    Audit --> GenApi["Run uv run docs/generate_api.py"]
    GenApi --> VersionBump["Bump Version in pyproject.toml"]
    VersionBump --> TagRelease["Push Tag vX.Y.ZrcN"]
    TagRelease --> GithubActions["Trigger release.yml Workflow"]
    GithubActions --> Publish["Publish Wheel & Deploy Documentation"]

    subgraph "Code Entity Space"
        PyProj["pyproject.toml"]
        GenScript["docs/generate_api.py"]
        ReleaseDoc["docs/guide/release.rst"]
    end

    PyProj --> VersionBump
    GenScript --> GenApi
```

Sources:
* `pyproject.toml` [pyproject.toml:5-10](), [pyproject.toml:120-136]()

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/+steel-propagation-torsion-d1c09061.added.md
- changelog/3741.fixed.md
- changelog/5022.added.md
- docs/concepts/simulation_tuning_solvers.rst
- docs/solvers/vbd.rst
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/solvers/steel/contact_torsion_device.py
- newton/_src/solvers/steel/kernels.py
- newton/_src/solvers/steel/solver_steel.py
- newton/_src/solvers/vbd/solver_vbd.py
- newton/_src/utils/import_mjcf.py
- newton/tests/steel/_fixtures.py
- newton/tests/steel/test_torsion.py
- newton/tests/test_import_mjcf.py
- newton/tests/test_solver_vbd.py

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, jargon, and architectural concepts used within the Newton physics engine. It serves as a reference for onboarding engineers to understand the mapping between physical simulation concepts and their specific implementations in Newton.

---

## Core Concepts

### Model
The `Model` represents the **static** (non-time-varying) definition of a physical system. It contains geometry, mass properties, joint hierarchies, and solver parameters that do not change during a typical simulation step.
*   **Implementation**: Defined in `newton/_src/sim/model.py` [newton/_src/sim/model.py:70-71]().
*   **Data Flow**: Built using `ModelBuilder` [newton/_src/sim/builder.py:150-174]() and then passed to `Solvers`.
*   **Key Class**: `Model` [newton/_src/sim/model.py:70-71]().

Sources: [newton/_src/sim/model.py:70-71](), [newton/_src/sim/builder.py:150-174]()

### State
The `State` object holds the **dynamic** (time-varying) data of the simulation, such as positions, velocities, and orientations.
*   **Implementation**: Defined in `newton/_src/sim/model.py` (as a return type of `model.state()`) [newton/_src/sim/model.py:31-31]().
*   **Key Class**: `State` [newton/_src/sim/model.py:31-31]().

Sources: [newton/_src/sim/model.py:25-35]()

### Control
The `Control` object stores actuation inputs, such as joint targets (position/velocity) and direct forces/torques applied to the system.
*   **Implementation**: Defined in `newton/_src/sim/model.py` (as a return type of `model.control()`) [newton/_src/sim/model.py:25-25]().
*   **Key Class**: `Control` [newton/_src/sim/model.py:25-25]().

Sources: [newton/_src/sim/model.py:20-30]()

### World Index
Newton supports multi-world simulation where multiple independent environments exist in the same `Model`.
*   **Index -1**: Global entities shared across all worlds (e.g., a static ground plane) [newton/_src/sim/builder.py:187-187]().
*   **Index 0, 1, ...**: Entities specific to a particular parallel environment [newton/_src/sim/builder.py:25-25]().

Sources: [newton/_src/sim/builder.py:25-187]()

---

## Code Entity Mapping

The following diagram bridges natural language simulation concepts to the specific classes and data structures found in the Newton codebase.

**System Architecture and Data Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["Simulation Scene"]
        A2["Physical Properties"]
        A3["Current Pose"]
        A4["Motor Commands"]
    end

    subgraph "Code Entity Space"
        A1 --> B1["ModelBuilder"]
        B1 -- "finalize()" --> B2["Model"]
        A2 --> B2
        A3 --> B3["State"]
        A4 --> B4["Control"]
        
        B2 -- "defines" --> B5["body_mass"]
        B2 -- "defines" --> B6["joint_type"]
        B3 -- "contains" --> B7["body_q"]
        B3 -- "contains" --> B8["body_qd"]
        B4 -- "contains" --> B9["joint_target_pos"]
    end
```
Sources: [newton/_src/sim/builder.py:150-174](), [newton/_src/sim/model.py:70-71](), [newton/_src/sim/model.py:25-31]()

---

## Technical Terms and Jargon

### Articulation
A set of rigid bodies connected by joints, typically forming a tree structure. Newton uses this for multi-body systems like robots.
*   **Pointer**: `Model.articulation_count` [newton/_src/sim/model.py:87-88]().

Sources: [newton/_src/sim/model.py:80-95]()

### MJCF (MuJoCo XML)
A model description format used by the MuJoCo physics engine. Newton provides a robust importer that maps MuJoCo tags to Newton attributes.
*   **Pointer**: `parse_mjcf` [newton/_src/utils/import_mjcf.py:180-200]().

Sources: [newton/_src/utils/import_mjcf.py:175-210]()

### mujoco_warp
The primary GPU-accelerated backend for Newton's `SolverMuJoCo`. It provides Warp-based kernels for MuJoCo's physics logic.
*   **Pointer**: `SolverMuJoCo` [docs/solvers/mujoco.rst:9-13]().

Sources: [docs/solvers/mujoco.rst:5-15]()

### Custom Attributes
A system for attaching arbitrary data to model components (bodies, joints, etc.) that can be consumed by solvers or user scripts.
*   **AttributeAssignment**: Determines if data lives on `Model`, `State`, `Control`, or `Contacts` [newton/_src/sim/model.py:130-130]().
*   **AttributeFrequency**: Defines the array size based on entity counts (e.g., `JOINT_DOF`, `BODY`) [newton/_src/sim/model.py:131-131]().

Sources: [newton/_src/sim/model.py:125-135]()

### Solref / Solimp
MuJoCo-specific solver parameters for contact and constraint handling.
*   **Solref**: Time constant and damping ratio. Newton provides a conversion function `convert_solref` [newton/_src/solvers/mujoco/kernels.py:192-207]().
*   **Solimp**: Solver impedance parameters [newton/_src/solvers/mujoco/kernels.py:186-186]().

Sources: [newton/_src/solvers/mujoco/kernels.py:180-210]()

### Armature
Artificial isotropic inertia added to a body's diagonal inertia tensor to improve numerical stability in implicit solvers.
*   **Note**: Direct use of `armature` parameters is being deprecated in favor of adding inertia directly [newton/_src/sim/builder.py:86-89]().

Sources: [newton/_src/sim/builder.py:80-95]()

### GeoType
An enumeration representing the geometric primitive types supported by Newton.
*   **Values**: Includes `SPHERE`, `BOX`, `CAPSULE`, `CYLINDER`, `CONE`, `MESH`, `CONVEX_MESH`, `PLANE`, `HFIELD`, `SDF`, `GAUSSIAN`, `TET_MESH`. [newton/__init__.py:50-58]()
*   **Usage**: Used to define the shape of collision and visual geometries in a `Model`. For example, `GeoType.BOX` for a box shape [newton/tests/test_collision_pipeline.py:155]().
*   **Mapping**: Some `GeoType`s are mapped to MuJoCo equivalents, while others are tessellated or unsupported [docs/solvers/mujoco.rst:110-154]().

Sources: [newton/__init__.py:50-58](), [newton/tests/test_collision_pipeline.py:150-160](), [docs/solvers/mujoco.rst:110-154]()

### NarrowPhase
A component of the collision detection pipeline responsible for computing detailed contact information (points, normals, penetrations) for pairs of potentially colliding shapes identified by the broad phase.
*   **Implementation**: The `NarrowPhase` class is defined in `newton/_src/geometry/narrow_phase.py` [newton/_src/geometry/narrow_phase.py:33]().
*   **Functionality**: It uses various algorithms, including GJK/MPR for convex shapes [newton/_src/geometry/narrow_phase.py:19-21]() and specialized primitive collision routines [newton/_src/geometry/narrow_phase.py:26-37](). It also handles SDF-based contacts for meshes and heightfields [newton/_src/geometry/sdf_contact.py:64-69]().
*   **Data Flow**: Takes shape pairs and their transforms, and outputs `ContactData` [newton/_src/geometry/narrow_phase.py:38-49]().
*   **Key Functions**: `_append_work_index_compacted` [newton/_src/geometry/narrow_phase.py:103-118]() and `_append_pair_compacted` [newton/_src/geometry/narrow_phase.py:120-131]() are used for efficient work item management.

Sources: [newton/_src/geometry/narrow_phase.py:19-50](), [newton/_src/geometry/sdf_contact.py:60-75]()

### VBD (Vertex Block Descent) / AVBD (Augmented VBD)
A class of implicit solvers used in Newton, particularly for deformable bodies and rigid bodies.
*   **SolverVBD**: The main solver class implementing VBD for particles (cloth, soft bodies) and AVBD for rigid bodies [newton/_src/solvers/vbd/solver_vbd.py:168-175]().
*   **Compliant ALM**: A finite-material formulation for structural joints, drives, limits, and body-body contacts, supported by `SolverVBD` [newton/_src/solvers/vbd/solver_vbd.py:180-184]().
*   **Kernels**: The solver relies on a set of Warp kernels for particle VBD (`particle_vbd_kernels`) [newton/_src/solvers/vbd/particle_vbd_kernels.py:1-61]() and rigid VBD (`rigid_vbd_kernels`) [newton/_src/solvers/vbd/rigid_vbd_kernels.py:1-100]().
*   **Contact History**: `RigidContactHistory` [newton/_src/solvers/vbd/rigid_vbd_kernels.py:64-65]() is used to manage contact state across simulation steps.

Sources: [newton/_src/solvers/vbd/solver_vbd.py:165-190](), [newton/_src/solvers/vbd/particle_vbd_kernels.py:1-65](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:60-75]()

---

## Solver Workflow

Newton solvers follow a double-buffering pattern where the simulation progresses from `state_in` to `state_out`.

**Solver Execution Flow**
```mermaid
sequenceDiagram
    participant U as "User Script"
    participant S as "SolverMuJoCo"
    participant K as "kernels.py"
    participant MW as "mujoco_warp"

    U->>S: "step(state_in, state_out, control, dt)"
    S->>K: "apply_mjc_control_kernel()"
    Note over S,K: "Map Newton Control to MJW arrays"
    S->>MW: "step()"
    MW-->>S: "Updated Physics Data"
    S->>K: "convert_mj_coords_to_warp_kernel()"
    Note over S,K: "Sync MJW results back to state_out"
    S-->>U: "Done"
```
Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:40-45](), [newton/_src/solvers/mujoco/kernels.py:68-75]()

---

## Collision Pipeline

The `CollisionPipeline` orchestrates the broad-phase and narrow-phase collision detection, contact generation, and reduction.

**Collision Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Collision Pipeline"
        CP["CollisionPipeline"]
        BP["BroadPhase (SAP/NxN)"]
        NP["NarrowPhase"]
        CR["Contact Reduction (GlobalContactReducer)"]
        C["Contacts"]
    end

    M["Model"] --> CP
    S["State"] --> CP
    CP --> BP: "shape_transforms, shape_aabbs"
    BP --> NP: "potential_shape_pairs"
    NP --> CR: "raw_contact_data"
    CR --> C: "reduced_contacts"
    C --> Solvers: "contact_forces"
```
Sources: [newton/_src/sim/collide.py:40-50](), [newton/_src/geometry/broad_phase_nxn.py:1-15](), [newton/_src/geometry/broad_phase_sap.py:1-15](), [newton/_src/geometry/narrow_phase.py:33-50](), [newton/_src/geometry/contact_reduction_global.py:50-60]()

---

## Summary Table of Key Classes

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **ModelBuilder** | [newton/_src/sim/builder.py:150-174]() | Helper for procedural scene construction. |
| **JointType** | [newton/_src/sim/enums.py:61-70]() | Enum for REVOLUTE, PRISMATIC, BALL, FREE, etc. |
| **BodyFlags** | [newton/_src/sim/enums.py:55-60]() | Bitmask for body properties (e.g., Kinematic, Static). |
| **ShapeFlags** | [newton/_src/geometry/flags.py:40-50]() | Bitmask for shape roles (COLLIDE_SHAPES, VISUAL, SITE). |
| **GeoType** | [newton/__init__.py:50-58]() | Enum for geometric primitive types (SPHERE, BOX, MESH, etc.). |
| **CollisionPipeline** | [newton/__init__.py:75-85]() | Orchestrates broad-phase and narrow-phase collision detection. |
| **NarrowPhase** | [newton/_src/geometry/narrow_phase.py:33-40]() | Computes detailed contact information for shape pairs. |
| **SolverVBD** | [newton/_src/solvers/vbd/solver_vbd.py:168-178]() | Implicit solver using Vertex Block Descent for particles and rigid bodies. |
| **SolverMuJoCo** | [newton/_src/solvers/mujoco/solver_mujoco.py:40-50]() | Interface to the MuJoCo Warp GPU backend. |
| **SchemaResolver** | [newton/_src/usd/schema_resolver.py:50-60]() | Maps USD schemas to Newton properties during import. |

Sources: [newton/_src/sim/builder.py:150-174](), [newton/_src/sim/enums.py:55-70](), [newton/_src/geometry/flags.py:40-50](), [newton/__init__.py:50-85](), [newton/_src/geometry/narrow_phase.py:33-40](), [newton/_src/solvers/vbd/solver_vbd.py:168-178](), [newton/_src/solvers/mujoco/solver_mujoco.py:40-50](), [newton/_src/usd/schema_resolver.py:50-60]()