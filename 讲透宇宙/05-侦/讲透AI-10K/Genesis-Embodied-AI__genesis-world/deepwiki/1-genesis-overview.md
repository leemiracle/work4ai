<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 1 Genesis Overview · fetched 2026-11-19 -->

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

