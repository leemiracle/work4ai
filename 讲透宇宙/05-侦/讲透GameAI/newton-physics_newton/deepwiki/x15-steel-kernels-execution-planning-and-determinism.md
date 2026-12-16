<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Steel Kernels, Execution Planning, and Determinism · fetched 2026-11-12 -->

# Steel Kernels, Execution Planning, and Determinism

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-4d1f7c62.added.6.md
- changelog/+steel-4d1f7c62.added.8.md
- changelog/+steel-colored-longest-first-dbfd8957.added.md
- changelog/+steel-colored-same-articulation-5e2b9c41.added.md
- changelog/5152.skip
- newton/tests/steel/test_determinism.py
- newton/tests/steel/test_kernels.py
- newton/tests/steel/test_limits_drives.py
- newton/tests/steel/test_parent_wrench.py
- newton/tests/steel/test_propagation.py
- newton/tests/steel/test_sparse.py

</details>



## Purpose and Scope
This page provides a deep technical walkthrough of the internal machinery powering `SolverSteel`, Newton's reduced-coordinate articulated rigid-body Gauss-Seidel (PGS) solver. It covers execution planning (`_SteelModelPlan`, `_SteelTreePlan`, `_SteelExecutionPlan`), custom Warp kernels, sparse mass matrix and sparse PGS modules, propagation and colored contact responses, parent wrench propagation, and run-to-run determinism guarantees.

---

## 1. Execution Planning (`_SteelModelPlan`, `_SteelTreePlan`, `_SteelExecutionPlan`)

`SolverSteel` constructs rigorous execution plans at initialization time to configure launch configurations, memory footprints, tree hierarchies, and staging layouts for Warp kernels. 

- **`_SteelModelPlan`**: Captures global scene layouts, world replications, and index ranges across batched simulation environments [newton/tests/steel/test_kernels.py:60-74]().
- **`_SteelTreePlan`**: Encapsulates articulation tree topologies, depth-sorted linkage sequences, and ancestor masks necessary for recursive articulation operations [newton/tests/steel/test_propagation.py:25-29]().
- **`_SteelExecutionPlan`**: Manages kernel selection, launch dimensions, memory buffers, chunk sizes (`pgs_chunk_size`), thread allocations (`tile_threads`), and block dimensions (`serial_kernel_block_dim`) [newton/tests/steel/test_kernels.py:20-29]().

```mermaid
graph TD
    Model["newton.ModelBuilder"] -->|Finalize| SteelModel["SolverSteel Initialization"]
    SteelModel -->|Builds| ModelPlan["_SteelModelPlan"]
    SteelModel -->|Builds| TreePlan["_SteelTreePlan"]
    SteelModel -->|Compiles| ExecPlan["_SteelExecutionPlan"]
    ExecPlan -->|Configures| Launch["wp.launch / wp.launch_tiled"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 1: Execution planning architecture from model definition to Warp kernel dispatch.*

**Sources:** [newton/tests/steel/test_kernels.py:16-30](), [newton/tests/steel/test_propagation.py:25-29]()

---

## 2. Warp Kernels and Modular PGS Architecture

`SolverSteel` dispatches specialized Warp kernels depending on the chosen solve mode (`matrix_free` vs. `split`) and PGS kernel strategy (`loop`, `tiled`, `tiled_contact`, `streaming`) [newton/tests/steel/test_kernels.py:60-116](). 

### Row Families and Constraint Types
Constraints are assembled into dense or sparse row buffers following a strict ordering [newton/tests/steel/test_limits_drives.py:162-172]():
1. Joint limits (`PGS_CONSTRAINT_TYPE_JOINT_LIMIT`) [newton/tests/steel/test_limits_drives.py:17-22]()
2. Joint velocity limits (`PGS_CONSTRAINT_TYPE_JOINT_VELOCITY_LIMIT`) [newton/tests/steel/test_limits_drives.py:17-22]()
3. Contact rows (`PGS_CONSTRAINT_TYPE_CONTACT`) [newton/tests/steel/test_limits_drives.py:17-22]()
4. Friction rows (`PGS_CONSTRAINT_TYPE_FRICTION`) [newton/tests/steel/test_limits_drives.py:17-22]()
5. Torsion/Mimic/Target rows (`PGS_CONSTRAINT_TYPE_TORSION`, `PGS_CONSTRAINT_TYPE_MIMIC`) [newton/tests/steel/test_limits_drives.py:17-22]()

### Kernel Launch Configurations
- **`loop`**: Scalar loop kernel executed per constraint/articulation row (default on CPU) [newton/tests/steel/test_kernels.py:60-64]().
- **`tiled` / `tiled_contact`**: Shared-memory tiled kernels operating on thread blocks of size `tile_threads` (default 64) [newton/tests/steel/test_kernels.py:60-64]().
- **`streaming`**: Chunked streaming kernel utilizing `pgs_chunk_size` to balance memory bandwidth across large constraint arrays [newton/tests/steel/test_kernels.py:102-106]().

**Sources:** [newton/tests/steel/test_kernels.py:60-145](), [newton/tests/steel/test_limits_drives.py:17-31]()

---

## 3. Sparse Mass Matrix and Sparse PGS Modules

For complex multi-branch articulations (e.g., humanoid robots like ants or humanoids), `SolverSteel` switches to sparse factorization pathways managed by `_SparseMassMatrixPlan` [newton/tests/steel/test_determinism.py:78-85]().

- **`crba_fill_par_dof`**: Computes the Composite Rigid Body Algorithm (CRBA) mass matrix $H$ in parallel across degrees of freedom, guaranteeing bitwise-identical and symmetric mass matrices across launches [newton/tests/steel/test_determinism.py:27-28, 88-125]().
- **`solve_sparse_mass_matrix`**: Solves linear systems against sparse mass factors without incurring dense factorization overhead [newton/tests/steel/test_sparse.py:44-48]().
- **`_get_pgs_solve_sparse_kernel`**: Executes sparse Gauss-Seidel iterations over independent contact groups and articulation nodes [newton/tests/steel/test_sparse.py:32-50]().

```mermaid
graph TD
    CRBA["crba_fill_par_dof"] -->|Builds| MassMatrix["Sparse Mass Matrix H"]
    MassMatrix -->|Factorization| SparsePlan["_SparseMassMatrixPlan"]
    SparsePlan -->|Solves| SparseSolve["solve_sparse_mass_matrix"]
    SparseSolve -->|Inputs| SparsePGS["_get_pgs_solve_sparse_kernel"]

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
*Figure 2: Sparse mass matrix construction and sparse PGS solve pipeline.*

**Sources:** [newton/tests/steel/test_determinism.py:27-125](), [newton/tests/steel/test_sparse.py:32-50]()

---

## 4. Propagation and Colored Contact Responses

When configured with `articulated_contact_response="propagation"` or `"propagation_colored"`, contacts are solved as body-space rows derived from articulated-body inertia factorizations [changelog/+steel-4d1f7c62.added.8.md:1]().

- **`propagation`**: Computes per-iteration tree walks to update effective masses and responses dynamically [changelog/+steel-4d1f7c62.added.8.md:1]().
- **`propagation_colored`**: Batches contacts into independent color groups that share no bodies, enabling parallel sweeps without race conditions [changelog/+steel-4d1f7c62.added.8.md:1]().
- **Color Ordering & Staging**: Supports `propagation_color_order="longest_first"` to optimize sweeps where one body carries many contacts with differing row counts [changelog/+steel-colored-longest-first-dbfd8957.added.md:1](), and `propagation_same_articulation_rows=True` for handling contacts between two links of the same articulation [changelog/+steel-colored-same-articulation-5e2b9c41.added.1]().

**Sources:** [newton/tests/steel/test_propagation.py:15-30](), [changelog/+steel-4d1f7c62.added.8.md:1](), [changelog/+steel-colored-same-articulation-5e2b9c41.added.1](), [changelog/+steel-colored-longest-first-dbfd8957.added.1]()

---

## 5. Parent Wrenches and Impulse Accumulation

To support observables such as `BODY_PARENT_F`, `SolverSteel` tracks internal joint wrenches and spatial forces transmitted across kinematic hierarchies [newton/tests/steel/test_parent_wrench.py:4-16]().

- **`accumulate_connect_wrenches_from_impulses`**: Gathers solved constraint impulses and projects them back onto parent and child bodies [newton/tests/steel/test_parent_wrench.py:13-16]().
- **`populate_connect_J_for_size`**: Builds connection Jacobians mapped against body-space parent frames [newton/tests/steel/test_parent_wrench.py:13-16]().

**Sources:** [newton/tests/steel/test_parent_wrench.py:1-28]()

---

## 6. Run-to-Run Determinism

`SolverSteel` provides rigorous bitwise determinism guarantees when executed under Warp's `wp.DeterministicMode.RUN_TO_RUN` mode [newton/tests/steel/test_determinism.py:33]().

- **Batch Invariance**: Operations such as `crba_fill_par_dof` and row allocation kernels ensure that results do not vary across thread-block schedules or launch counts [newton/tests/steel/test_determinism.py:88-125]().
- **Overflow Handling**: Constraint capacity overflows and dropped rows are managed deterministically across batch worlds without introducing non-reproducible race conditions [newton/tests/steel/test_determinism.py:48-50]().

**Sources:** [newton/tests/steel/test_determinism.py:1-86]()

---

