<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Kamino Solver (Beta) · fetched 2026-11-12 -->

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

