<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 3 Physics Solvers · fetched 2026-11-19 -->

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

