<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page XPBD and VBD Solvers · fetched 2026-11-12 -->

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

