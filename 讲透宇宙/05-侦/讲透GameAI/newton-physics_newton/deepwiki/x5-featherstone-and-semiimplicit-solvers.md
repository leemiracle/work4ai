<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Featherstone and SemiImplicit Solvers · fetched 2026-11-12 -->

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

