<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · extra page Constraint Solver · fetched 2026-11-19 -->

# Constraint Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/rigid_entity/rigid_equality.py](genesis/engine/entities/rigid_entity/rigid_equality.py)
- [genesis/engine/solvers/rigid/constraint/backward.py](genesis/engine/solvers/rigid/constraint/backward.py)
- [genesis/engine/solvers/rigid/constraint/island.py](genesis/engine/solvers/rigid/constraint/island.py)
- [genesis/engine/solvers/rigid/constraint/linesearch.py](genesis/engine/solvers/rigid/constraint/linesearch.py)
- [genesis/engine/solvers/rigid/constraint/noslip.py](genesis/engine/solvers/rigid/constraint/noslip.py)
- [genesis/engine/solvers/rigid/constraint/solver.py](genesis/engine/solvers/rigid/constraint/solver.py)
- [genesis/engine/solvers/rigid/constraint/solver_breakdown.py](genesis/engine/solvers/rigid/constraint/solver_breakdown.py)
- [genesis/engine/solvers/rigid/rigid_solver.py](genesis/engine/solvers/rigid/rigid_solver.py)
- [genesis/utils/array_class.py](genesis/utils/array_class.py)
- [tests/integration/test_integration.py](tests/integration/test_integration.py)
- [tests/rigid/test_constraints.py](tests/rigid/test_constraints.py)
- [tests/rigid/test_islands.py](tests/rigid/test_islands.py)

</details>



The **Constraint Solver** is a core subsystem of the `RigidSolver` responsible for resolving non-penetration contacts, joint limits, and equality constraints (such as welds) within Genesis `[genesis/engine/solvers/rigid/constraint/solver.py:101]`. It formulates these conditions as a constrained optimization problem, minimizing Gauss's Principle of Least Constraint subject to physical bounds. The solver utilizes iterative **Conjugate Gradient (CG)** and **Newton** methods, supported by a bracketing line search for stability and a specialized **noslip** post-processing phase to ensure zero-velocity at friction contact points `[genesis/engine/solvers/rigid/constraint/linesearch.py:1-20]`, `[genesis/engine/solvers/rigid/constraint/noslip.py:1-6]`.

## System Architecture & Entity Mapping

The constraint resolution process operates on tensor-oriented structures defined in `genesis/utils/array_class.py` and uses `quadrants` for GPU-accelerated kernel execution `[genesis/engine/solvers/rigid/rigid_solver.py:7-10]`.

The following diagram bridges the natural language concepts to their concrete code entities within the `genesis/engine/solvers/rigid/constraint/` package.

**Diagram: Constraint Solver Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Contact["Contact & Friction"]
        JointLimit["Joint Limits"]
        Equality["Equality Constraints"]
        NoSlip["Zero-Slip Friction"]
        Islands["Contact Islands"]
    end

    subgraph "Code Entity Space"
        CS["ConstraintSolver [solver.py:101]"]
        IS["Island Partitioning [island.py:20]"]
        NS["No-Slip Processing [noslip.py:8]"]
        BW["Adjoint Solver [backward.py:107]"]
        BD["Constraint Breakdown [solver_breakdown.py:22]"]
    end

    Contact --> CS
    JointLimit --> CS
    Equality --> CS
    NoSlip --> NS
    Islands --> IS
    
    CS -->|Uses| BD
    CS -->|Uses| NS
    CS -->|Differentiable| BW
    CS -->|Partitions| IS
```
Sources: [genesis/engine/solvers/rigid/constraint/solver.py:101](), [genesis/engine/solvers/rigid/constraint/island.py:20-41](), [genesis/engine/solvers/rigid/constraint/noslip.py:8-37](), [genesis/engine/solvers/rigid/constraint/backward.py:107-131](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:22-38]()

## Solver Lifecycle & Data Flow

The `ConstraintSolver` initializes during the `RigidSolver` build phase, allocating buffers in `ConstraintState` for Jacobians (`jac`), diagonal regularizers (`diag`), and reference accelerations (`aref`) `[genesis/engine/solvers/rigid/constraint/solver.py:146-157]`.

### Execution Pipeline

1. **Constraint Generation**: Jacobians and reference accelerations are populated from the `Collider` and joint states.
2. **Island Partitioning**: The coupling graph is partitioned into independent components via `func_build_islands` [genesis/engine/solvers/rigid/constraint/island.py:20-41]().
3. **Iterative Optimization**:
   * **Active Set Update**: Evaluates active constraints and friction states via `_func_update_constraint_forces` [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:77-120]().
   * **Search Direction**: Solves the linear system using CG or Newton steps.
   * **Line Search**: Evaluates candidate step sizes (`alpha`) using bracketing line search logic in `linesearch.py` `[genesis/engine/solvers/rigid/constraint/linesearch.py:1-20]`.
4. **No-Slip Post-Processing**: Enforces zero tangential velocity for static friction contacts `[genesis/engine/solvers/rigid/constraint/noslip.py:8-37]`.

**Diagram: Constraint Data Flow and Execution**
```mermaid
flowchart LR
    subgraph "Input State"
        J["jac [solver.py:155]"]
        A["aref [solver.py:157]"]
    end

    subgraph "Partition & Update"
        IS["func_build_islands [island.py:24]"]
        CF["_func_update_constraint_forces [solver_breakdown.py:77]"]
    end

    subgraph "Optimization & Post-Processing"
        LS["Linesearch Iteration [linesearch.py:1]"]
        NS["func_apply_Minv_rows [noslip.py:40]"]
    end

    J & A --> IS
    IS --> CF
    CF --> LS
    LS --> NS
```
Sources: [genesis/engine/solvers/rigid/constraint/solver.py:155-157](), [genesis/engine/solvers/rigid/constraint/island.py:24](), [genesis/engine/solvers/rigid/constraint/solver_breakdown.py:77-120](), [genesis/engine/solvers/rigid/constraint/linesearch.py:1-20](), [genesis/engine/solvers/rigid/constraint/noslip.py:40-79]()

## Key Implementation Details

### Iterative Solvers & Line Search
Genesis supports two main constraint solver backends configured via `RigidOptions`:
* **Conjugate Gradient (CG)**: Minimizes quadratic cost implicitly without explicit matrix inversions `[genesis/engine/solvers/rigid/constraint/backward.py:51-62]`.
* **Newton Method**: Constructs local Hessians and leverages Cholesky factorization per island `[genesis/engine/solvers/rigid/constraint/backward.py:107-148]`.

The bracketing line search implemented in `linesearch.py` advances trial steps using a state machine (phases 0 to 3) to bracket and refine the optimal step size `alpha` `[genesis/engine/solvers/rigid/constraint/linesearch.py:14-20]`.

### GPU-Decomposed Solver Loops & Islands
To scale across GPU threads, constraints and DOFs are grouped into **Islands** (connected components of kinematic trees and contacts) `[genesis/engine/solvers/rigid/constraint/island.py:12-17]`.
* **Union-Find Partitioning**: `func_find_tree_root` and `func_union_trees` manage connected components deterministically `[genesis/engine/solvers/rigid/constraint/island.py:20-41]`.
* **Constraint Grouping**: `func_group_constraints_by_island` organizes rows so each island can be solved independently in parallel `[genesis/engine/solvers/rigid/constraint/island.py:132-143]`.

### No-Slip Post-Processing
The `noslip` module resolves tangential micro-slips by enforcing zero relative velocity at contact points:
* `func_solve_mass_block` executes LDLᵀ forward-backward substitution restricted to specific mass blocks `[genesis/engine/solvers/rigid/constraint/noslip.py:8-37]`.
* `func_apply_Minv_rows` computes $M^{-1} J^T$ over touched kinematic blocks for constraint rows `[genesis/engine/solvers/rigid/constraint/noslip.py:40-79]`.

Sources: [genesis/engine/solvers/rigid/constraint/backward.py:51-148](), [genesis/engine/solvers/rigid/constraint/linesearch.py:1-20](), [genesis/engine/solvers/rigid/constraint/island.py:12-41,132-143](), [genesis/engine/solvers/rigid/constraint/noslip.py:8-79]()

---

