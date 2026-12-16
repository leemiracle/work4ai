<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 12 Glossary · fetched 2026-11-19 -->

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