<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/Genesis · page 3 Physics Solvers · fetched 2026-11-12 -->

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

