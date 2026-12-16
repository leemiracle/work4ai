<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 1 Overview · fetched 2026-11-12 -->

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

