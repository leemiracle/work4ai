<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Steel Solver · fetched 2026-11-12 -->

# Steel Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-propagation-torsion-d1c09061.added.md
- changelog/+steel-rigid-body-linear-damping-5b2e91c4.added.md
- changelog/+steel-rigid-body-linear-damping-5b2e91c4.fixed.md
- docs/concepts/simulation_tuning_solvers.rst
- newton/_src/solvers/steel/contact_torsion_device.py
- newton/_src/solvers/steel/kernels.py
- newton/_src/solvers/steel/solver_steel.py
- newton/tests/steel/_fixtures.py
- newton/tests/steel/test_articulation.py
- newton/tests/steel/test_options.py
- newton/tests/steel/test_torsion.py

</details>



## Purpose and Scope

`SolverSteel` is a reduced-coordinate articulated rigid-body physics solver built on Warp kernels, implementing a Projected Gauss-Seidel (PGS) constraint solver optimized for GPU execution [newton/_src/solvers/steel/solver_steel.py:1-26](). It supports complex articulated trees, closed kinematic loops via constraint rows [newton/tests/steel/test_articulation.py:120-133](), GPU-accelerated friction patches [newton/_src/solvers/steel/friction_patches.py:1-37](), implicit contact compliance [newton/_src/solvers/steel/solver_steel.py:27](), and passive-island sleeping [newton/tests/steel/_fixtures.py:4-21]().

This is a parent page providing a high-level overview of `SolverSteel` architecture, solve modes, and configuration parameters. For detailed technical information, refer to the child pages:
- [Steel Kernels, Execution Planning, and Determinism](#2.3.8.1)
- [Steel Friction, Patches, and Contact Torsion](#2.3.8.2)
- [Steel Contact Compliance and Capacity Management](#2.3.8.3)
- [Steel Sleeping and Wake Propagation](#2.3.8.4)

Sources: `newton/_src/solvers/steel/solver_steel.py:1-26`, `newton/tests/steel/test_articulation.py:120-133`, `newton/_src/solvers/steel/friction_patches.py:1-37`

---

## Architecture and Solve Modes

`SolverSteel` operates in two primary execution modes controlled by the `solve_mode` parameter: `matrix_free` and `split` [newton/tests/steel/test_options.py:84-85](). The matrix-free mode evaluates effective mass and responses on-the-fly using Warp parallel primitives without materializing global dense Delassus operators, while the split mode segments calculations for alternative host-device fallback configurations or specific debugging workflows.

```mermaid
graph TD
    A["Model"] --> B["SolverSteel"]
    B --> C["solve_mode=matrix_free"]
    B --> D["solve_mode=split"]
    C --> E["Warp Kernels"]
    D --> E
    E --> F["PGS Constraint Solver"]
    
    subD["Code Entities"]
    style subD fill:none,stroke:none
    click B "https://github.com/newton-physics/newton/blob/main/newton/_src/solvers/steel/solver_steel.py"
    click E "https://github.com/newton-physics/newton/blob/main/newton/_src/solvers/steel/kernels.py"
```
*Figure 1: High-level architectural data flow for `SolverSteel` connecting configuration parameters to execution paths.*

Sources: `newton/_src/solvers/steel/solver_steel.py:1-26`, `newton/tests/steel/test_options.py:84-85`

---

## Execution Planning and Kernels

The solver structures its execution pipeline using internal plan objects (`_SteelModelPlan`, `_SteelTreePlan`, `_SteelExecutionPlan`) that organize articulations, sparse mass matrices, and propagation modules. Warp kernels handle sparse mass matrix factorization, velocity prediction, position correction, and parallel constraint propagation.

For a comprehensive discussion on execution plans, sparse mass structures, propagation algorithms, parent wrenches, and run-to-run determinism guarantees, see [Steel Kernels, Execution Planning, and Determinism](#2.3.8.1).

Sources: `newton/_src/solvers/steel/solver_steel.py:38-193`, `newton/_src/solvers/steel/kernels.py:1-73`

---

## Friction, Patches, and Contact Torsion

To prevent jitter and realistic sliding behavior, `SolverSteel` includes a persistent friction patch subsystem that anchors contact points over multiple simulation steps [newton/_src/solvers/steel/friction_patches.py:1-37](). It computes joint friction loads [newton/_src/solvers/steel/solver_steel.py:136]() and supports an experimental contact torsion (spin friction) subsystem governed by parameters such as `steel:min_torsional_patch_radius` [changelog/+steel-propagation-torsion-d1c09061.added.md:1]().

For details on friction modes, persistent friction patches, anchor allocation, and spin friction, see [Steel Friction, Patches, and Contact Torsion](#2.3.8.2).

Sources: `newton/_src/solvers/steel/solver_steel.py:29-36`, `changelog/+steel-propagation-torsion-d1c09061.added.md:1`

---

## Contact Compliance and Capacity Management

Contacts in `SolverSteel` support implicit compliance through parameters like constraint gamma, bias, and Constraint Force Mixing (CFM) [newton/_src/solvers/steel/solver_steel.py:27](). Restitution handling and constraint row capacities are managed dynamically using watermarks and overflow latches to handle dense collision scenarios without crashing kernel memory buffers.

For deeper coverage of compliant contacts, restitution models, watermarks, overflow handling, and contact reduction, see [Steel Contact Compliance and Capacity Management](#2.3.8.3).

Sources: `newton/_src/solvers/steel/solver_steel.py:27`, `newton/tests/steel/_fixtures.py:23-49`

---

## Sleeping and Wake Propagation

To improve performance in scenes with resting objects, `SolverSteel` implements a passive-island sleeping mechanism. This system clusters bodies using union-find algorithms based on quiet time, support detection, and velocity thresholds, freezing inactive islands while providing robust wake APIs to reactivate them upon external disturbances.

For details on union-find island clustering, support detection, vetoes, and wakeup routines, see [Steel Sleeping and Wake Propagation](#2.3.8.4).

Sources: `newton/tests/steel/_fixtures.py:4-21`

---

## Configuration and Custom Attributes

`SolverSteel` accepts a variety of configuration options during initialization and supports custom attributes registered via `SolverSteel.register_custom_attributes(builder)` [newton/tests/steel/test_options.py:40-52](). These attributes include damping parameters like `steel:rigid_body_angular_damping` [newton/tests/steel/test_options.py:45]() and `steel:rigid_body_linear_damping` [changelog/+steel-rigid-body-linear-damping-5b2e91c4.added.md:1](), as well as velocity limits imported from USD schemas [newton/tests/steel/test_options.py:141-159]().

```mermaid
graph TD
    A["ModelBuilder"] -->|"register_custom_attributes()"| B["Model.steel Namespace"]
    B --> C["rigid_body_angular_damping"]
    B --> D["rigid_body_linear_damping"]
    B --> E["min_torsional_patch_radius"]
    B --> F["rigid_body_max_linear_velocity"]
    
    subgraph "Code Components"
        A
        B
        C
        D
        E
        F
    end
```
*Figure 2: Association between the model builder, custom attributes, and runtime attributes consumed by `SolverSteel`.*

Sources: `newton/tests/steel/test_options.py:40-159`, `changelog/+steel-rigid-body-linear-damping-5b2e91c4.added.md:1`

---

