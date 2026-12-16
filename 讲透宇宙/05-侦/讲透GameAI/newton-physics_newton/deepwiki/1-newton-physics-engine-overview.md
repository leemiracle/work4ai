<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 1 Newton Physics Engine Overview · fetched 2026-11-12 -->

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

