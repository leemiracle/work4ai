<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 9 Glossary · fetched 2026-11-12 -->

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