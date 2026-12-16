<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Kamino Internals: Kinematics, Dynamics, and Linear Algebra · fetched 2026-11-12 -->

# Kamino Internals: Kinematics, Dynamics, and Linear Algebra

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- newton/_src/solvers/kamino/_src/core/conversions.py
- newton/_src/solvers/kamino/_src/solvers/metrics.py
- newton/_src/solvers/kamino/_src/utils/sparse.py
- newton/tests/kamino/test_kamino_core_shapes.py
- newton/tests/kamino/test_kamino_solver_kamino_lox.py
- newton/tests/kamino/test_kamino_solver_kamino_notify.py
- newton/tests/kamino/utils/print.py

</details>



This page documents Kamino's internal computational modules responsible for forward kinematics resolution, joint coordinate handling, constraint Jacobian construction, apparent inertia (Delassus operator) assembly, block-sparse linear algebra structures, and batched GPU factorization kernels (`LLTBlockedRCMSolver`, RCM reordering, and tiled Cholesky factorizations).

---

## 1. Forward Kinematics Solver

The forward kinematics subsystem resolves joint coordinates and body poses given target joint configurations or actuation inputs. It is managed by the `ForwardKinematicsSolver` class [newton/_src/solvers/kamino/_src/solvers/fk/solver.py:97-156]() and utilizes specialized Warp kernels for evaluation, Newton-Raphson iteration checks, and linear solves [newton/_src/solvers/kamino/_src/solvers/fk/kernels.py:96-120]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Forward Kinematics Pipeline"
        A["Solver Initialization"] --> B["Compute Joint Poses"]
        B --> C["Evaluate Constraint Residuals"]
        C --> D["Solve Linear System (CG / Semi-Sparse Cholesky)"]
        D --> E["Line Search & State Update"]
    end

    subgraph "CodeEntitySpace: FK Modules"
        A1["ForwardKinematicsSolver.__init__"]:::code
        B1["_compute_fk_joint_frames"]:::code
        C1["make_eval_joint_constraints_kernel"]:::code
        D1["CGSolver / SemiSparseBlockCholeskySolverBatched"]:::code
        E1["_apply_line_search_step"]:::code
    end

    A === A1
    B === B1
    C === C1
    D === D1
    E === E1

    classDef code font-family:monospace;
```

Sources: [newton/_src/solvers/kamino/_src/solvers/fk/solver.py:97-156](), [newton/_src/solvers/kamino/_src/solvers/fk/kernels.py:96-120]()

---

## 2. Kinematics Pipeline: Joints and Jacobians

Kamino models multi-body assemblies via generalized joint coordinates and spatial constraints. Joint coordinate correction handles rotational wrapping ($2\pi$ adjustments) and quaternion normalization to maintain numerical stability during integration [newton/_src/solvers/kamino/_src/kinematics/joints.py:59-158]().

The joint Jacobian implementation constructs 6x6 spatial constraint blocks mapping body velocities to constraint space (`build_full_joint_jacobian`) [newton/_src/solvers/kamino/_src/kinematics/jacobians.py:65-134()] for dense Jacobians (`DenseSystemJacobians`) or sparse representations (`SparseSystemJacobians`) [newton/_src/solvers/kamino/_src/solvers/metrics.py:90-91]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Kinematics & Jacobians"
        JC["Joint Coordinate Correction"] --> JM["Joint Type Mapping"]
        JM --> JB["Jacobian Matrix Assembly"]
    end

    subgraph "CodeEntitySpace: Kinematics Implementations"
        JC1["correct_rotational_coord"]:::code
        JM1["get_joint_coord_correction_function"]:::code
        JB1["build_full_joint_jacobian"]:::code
        JB2["DenseSystemJacobians"]:::code
        JB3["SparseSystemJacobians"]:::code
    end

    JC === JC1
    JM === JM1
    JB === JB1
    JB --> JB2
    JB --> JB3

    classDef code font-family:monospace;
```

Sources: [newton/_src/solvers/kamino/_src/kinematics/joints.py:59-158](), [newton/_src/solvers/kamino/_src/kinematics/jacobians.py:65-134](), [newton/_src/solvers/kamino/_src/solvers/metrics.py:90-91]()

---

## 3. Dynamics Pipeline: The Delassus Operator

The `DelassusOperator` class encapsulates the symmetric positive-definite (SPD) matrix representing apparent inertia within the active constraint space [newton/_src/solvers/kamino/_src/dynamics/delassus.py:5-61](). Elementwise dense build operations are parallelized across warp threads using upper-triangular indexing (`_build_delassus_elementwise_dense`) [newton/_src/solvers/kamino/_src/dynamics/delassus.py:155-166()] for dense Jacobians.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace: Delassus Pipeline"
        D1["Build Jacobians"] --> D2["Assemble Delassus Matrix"]
        D2 --> D3["Regularize Diagonal"]
        D3 --> D4["Cholesky Factorization & Linear Solve"]
    end

    subgraph "CodeEntitySpace: Delassus Classes & Kernels"
        C1["DenseSystemJacobians.build"]:::code
        C2["_build_delassus_elementwise_dense"]:::code
        C3["DelassusOperator.regularize"]:::code
        C4["DelassusOperator.solve"]:::code
    end

    D1 === C1
    D2 === C2
    D3 === C3
    D4 === C4

    classDef code font-family:monospace;
```

Sources: [newton/_src/solvers/kamino/_src/dynamics/delassus.py:5-61](), [newton/_src/solvers/kamino/_src/dynamics/delassus.py:155-166]()

---

## 4. Linear Algebra Infrastructure: Sparse Matrices and Blocked Operations

Kamino implements a block-sparse matrix framework (`BlockSparseMatrices`) coupled with block data descriptors (`BlockDType`) [newton/tests/kamino/test_kamino_linalg_sparse.py:56-124()]. These structures define arbitrary block sizes (scalars, vectors, matrices) to optimize memory layouts and sparse matrix-vector products (`block_sparse_matvec`, `block_sparse_gemv`) on the GPU. The `sparseplot` utility [newton/_src/solvers/kamino/_src/utils/sparse.py:19-114]() can visualize the sparsity pattern of these matrices.

Sources: [newton/tests/kamino/test_kamino_linalg_sparse.py:56-124](), [newton/_src/solvers/kamino/_src/utils/sparse.py:19-114]()

---

## 5. Batched Factorization and Reordering Kernels

To solve linear systems efficiently across multiple simulation blocks or decoupled contact islands, Kamino implements batched Reverse Cuthill-McKee (RCM) reordering (`rcm_batch`) [newton/_src/solvers/kamino/_src/linalg/factorize/rcm_batch.py:4-53()] and RCM-reordered semi-sparse Blocked LLT solvers (`LLTBlockedRCMSolver`) [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked_rcm_solver.py:120-148()]. Tiled Cholesky factorization (`llt_blocked_factorize`) leverages Warp's tile primitives for shared-memory matrix factorization and in-place updates [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked.py:81-150()].

Sources: [newton/_src/solvers/kamino/_src/linalg/factorize/rcm_batch.py:4-53](), [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked_rcm_solver.py:120-148](), [newton/_src/solvers/kamino/_src/linalg/factorize/llt_blocked.py:81-150]()

---

## 6. Metrics and Logging

Kamino provides a `SolutionMetrics` class [newton/_src/solvers/kamino/_src/solvers/metrics.py:108-109]() to compute performance metrics assessing the physical plausibility and accuracy of simulation solutions. These metrics include residuals for Equations-of-Motion (`r_eom`), kinematic constraints (`r_kinematics`), joint limits (`r_cts_limits`), contacts (`r_cts_contacts`), and Nonlinear Complementarity Problem (NCP) residuals (`r_ncp_primal`, `r_ncp_dual`, `r_ncp_compl`, `r_vi_natmap`) [newton/_src/solvers/kamino/_src/solvers/metrics.py:144-186]().

Debugging utilities like `debug_print_model_size` and `debug_print_model_info` [newton/tests/kamino/utils/print.py:22-109]() are available to log detailed information about the Kamino model's internal sizes and counts.

Sources: [newton/_src/solvers/kamino/_src/solvers/metrics.py:108-109](), [newton/_src/solvers/kamino/_src/solvers/metrics.py:144-186](), [newton/tests/kamino/utils/print.py:22-109]()

---

## 7. Model Conversion and Structural Updates

The `conversions.py` module [newton/_src/solvers/kamino/_src/core/conversions.py:52-63]() handles the translation of Newton's `Model` into Kamino's internal `ModelKamino` representation. This includes converting rigid bodies, geometries, joints, and materials. Key aspects include:
*   **Immovability**: `compute_body_immovability_kernel` [newton/_src/solvers/kamino/_src/core/conversions.py:92-120]() determines if a body is immovable based on its mass, inertia, and flags. This decision is baked at build time and cannot change at runtime, enforced by `StructuralUpdateViolation.IMMOVABILITY_FLIP` [newton/_src/solvers/kamino/_src/core/conversions.py:82]().
*   **Inertia Masking**: `mask_body_inertia_kernel` [newton/_src/solvers/kamino/_src/core/conversions.py:122-141]() zeros out inverse mass and inertia for immovable bodies.
*   **Structural Update Validation**: `StructuralUpdateViolation` [newton/_src/solvers/kamino/_src/core/conversions.py:73-85]() enumerates conditions that would invalidate a structural update to the model, such as changes in dynamic constraints, joint limits, or actuation partitioning. These checks are crucial for maintaining the integrity of the Kamino solver's internal data structures [newton/tests/kamino/test_kamino_solver_kamino_notify.py:177-180]().
*   **Max Contacts**: `world_max_contacts_kernel` [newton/_src/solvers/kamino/_src/core/conversions.py:173-204]() calculates the maximum number of contacts per world based on shape pair types, using `max_contacts_for_shape_pair` [newton/_src/solvers/kamino/_src/core/conversions.py:199](). This ensures proper allocation for contact constraints. The `_max_contacts_for_shape_pair_impl` function [newton/tests/kamino/test_kamino_core_shapes.py:31]() verifies canonical ordering of shape types.

Sources: [newton/_src/solvers/kamino/_src/core/conversions.py:52-63](), [newton/_src/solvers/kamino/_src/core/conversions.py:92-120](), [newton/_src/solvers/kamino/_src/core/conversions.py:82](), [newton/_src/solvers/kamino/_src/core/conversions.py:122-141](), [newton/_src/solvers/kamino/_src/core/conversions.py:73-85](), [newton/tests/kamino/test_kamino_solver_kamino_notify.py:177-180](), [newton/_src/solvers/kamino/_src/core/conversions.py:173-204](), [newton/_src/solvers/kamino/_src/core/conversions.py:199](), [newton/tests/kamino/test_kamino_core_shapes.py:31]()

---

