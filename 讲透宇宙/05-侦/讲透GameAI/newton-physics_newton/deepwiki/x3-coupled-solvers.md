<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Coupled Solvers · fetched 2026-11-12 -->

# Coupled Solvers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+rod-shape-config-6e9a23b1.fixed.md
- changelog/+steel-coupling-6e2b9d41.added.1.md
- changelog/+steel-coupling-6e2b9d41.added.2.md
- changelog/+steel-coupling-6e2b9d41.added.md
- changelog/+vbd-rod-migration-6e9a23b1.deprecated.md
- changelog/+vbd-rod-migration-6e9a23b1.removed.md
- changelog/4338.changed.1.md
- changelog/4338.changed.md
- newton/_src/solvers/coupled/interface.py
- newton/_src/solvers/coupled/solver_coupled_proxy.py
- newton/examples/cable/example_cable_initial_rest_pose.py
- newton/examples/multiphysics/example_mujoco_franka_vbd_cable_admm_solver.py
- newton/tests/steel/test_coupled.py
- newton/tests/test_admm_coupled_solver.py

</details>



## Purpose and Scope

The experimental coupled-solver framework in Newton provides a unified multi-physics simulation architecture. It integrates heterogeneous solver backends—such as `SolverMuJoCo` for articulated rigid bodies, `SolverSteel` for reduced-coordinate articulated systems [newton/tests/steel/test_coupled.py:4-19](), `SolverVBD` for cloth, cables, and soft bodies [newton/tests/test_admm_coupled_solver.py:22-29](), `SolverXPBD` for particle systems, and Implicit MPM for fluids and granular materials—within a single shared `Model` [newton/_src/solvers/coupled/solver_coupled.py:4-23](). 

This page documents the core orchestration classes (`SolverCoupled`), synchronous Augmented Lagrangian / Proximal-ADMM coupling (`SolverCoupledADMM`), asynchronous or lagged proxy coupling (`SolverCoupledProxy`), view-local model virtualization (`ModelView`), and solver-native coupling protocols (`CouplingInterface`).

Sources: [newton/_src/solvers/coupled/solver_coupled.py:4-23](), [newton/tests/steel/test_coupled.py:4-19](), [newton/tests/test_admm_coupled_solver.py:22-29]()

---

## Core Architecture and Orchestration

The coupled solver framework coordinates simulation sub-solvers grouped as **Entries**. Each entry owns a specific subset of model components (bodies, joints, particles, and shapes) and executes its solver logic against a virtualized view of the shared model.

### System Architecture to Code Mapping

The following diagram associates high-level multi-physics components with their concrete code implementations in Newton.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Articulated Rigid Robot"]
        B["Cloth and Cable Payloads"]
        C["Synchronous ADMM Orchestration"]
    end

    subgraph "Code Entity Space"
        A --> A1["SolverMuJoCo"]
        A --> A2["SolverSteel"]
        B --> B1["SolverVBD"]
        B --> B2["SolverXPBD"]
        C --> C1["SolverCoupledADMM"]
        
        C1 -- "manages entries" --> D["SolverCoupled.Entry"]
        D -- "wraps model via" --> E["ModelView"]
        E -- "references" --> F["Model"]
        
        A1 -- "steps" --> G["State"]
        B1 -- "steps" --> G
    end
```
Sources: [newton/_src/solvers/coupled/solver_coupled.py:215-250](), [newton/tests/steel/test_coupled.py:12-19](), [newton/tests/test_admm_coupled_solver.py:30-34]()

---

## Model Views and Ownership Partitioning

Simulations instantiate a single global `Model`. Sub-solvers do not receive the raw parent model directly; instead, they operate on an instance of `ModelView` [docs/concepts/coupling.rst:52-58]().

- **Copy-on-Write Semantics**: `ModelView` delegates attribute reads to the parent model unless a view-local override is registered, allowing couplers to mask, immobilize, or re-scale subsets of endpoints without duplicating global model buffers [docs/concepts/coupling.rst:92-97]().
- **Entry Configuration**: A `SolverCoupled.Entry` instance defines the partition of bodies, particles, and joints assigned to a specific solver backend [docs/concepts/coupling.rst:59-81]().
- **State Reconciliation**: Following individual solver steps, `SolverCoupled` reconciles modified endpoint states back into the shared output state buffer (`state_out`) to prevent write conflicts across solver boundaries [docs/concepts/coupling.rst:75-81]().

Sources: [docs/concepts/coupling.rst:52-97]()

---

## Synchronous ADMM Coupling (`SolverCoupledADMM`)

When simulations require hard non-penetration or bilateral constraints across distinct solver backends (e.g., a robotic manipulator interacting with a cloth sheet or cable payload), `SolverCoupledADMM` provides a synchronous Alternating Direction Method of Multipliers (ADMM) iterative scheme [docs/concepts/coupling.rst:45-47]().

### Configuration Parameters
`SolverCoupledADMM.Config` accepts several tuning fields to govern convergence across solver partitions:

| Parameter | Type | Description |
| :--- | :--- | :--- |
| `iterations` | `int` | Number of inner ADMM consensus iterations per simulation step [newton/tests/test_admm_coupled_solver.py:124-124](). |
| `rho` | `float` | Augmented Lagrangian penalty parameter enforcing velocity and position consensus [newton/tests/test_admm_coupled_solver.py:125-125](). |
| `gamma` | `float` | Over-relaxation coefficient applied during dual variable updates [newton/tests/test_admm_coupled_solver.py:126-126](). |
| `baumgarte` | `float` | Stabilization coefficient used for constraint drift correction [newton/tests/test_admm_coupled_solver.py:127-127](). |

Sources: [newton/tests/test_admm_coupled_solver.py:120-158](), [docs/concepts/coupling.rst:45-47]()

---

## Asynchronous Proxy Coupling (`SolverCoupledProxy`)

`SolverCoupledProxy` implements a virtual-inertia coupling scheme tailored for lagged or staggered multi-solver pipelines [docs/concepts/coupling.rst:43-48](). One solver serves as the primary source of truth, while destination solvers receive virtual proxy bodies or particles.

### Key Data Structures and Mechanisms
- `_ProxyEntityMapping`: Manages runtime mappings from source entities to destination proxy entities, tracking global proxy IDs and coupling forces [newton/_src/solvers/coupled/solver_coupled_proxy.py:36-67]().
- **Aitken Acceleration**: Dynamically updates relaxation parameters via kernels such as `_update_aitken_relaxation_kernel` and `_blend_aitken_forces_kernel` to preserve stability during stiff interactions [newton/_src/solvers/coupled/solver_coupled_proxy.py:185-210]().
- **Feedback Harvesting**: Collects contact wrenches generated on proxy bodies and injects them as feedback forces into the source solver [docs/concepts/coupling.rst:126-128]().

### Proxy Coupling Architecture to Code Mapping

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Primary Source Solver"]
        B["Proxy Coupling Orchestrator"]
        C["Destination Sub-Solver"]
    end

    subgraph "Code Entity Space"
        A -- "provides state" --> B
        B -- "_ProxyEntityMapping" --> D["_ProxyEntityMapping"]
        B -- "synchronizes" --> C
        C -- "computes contacts" --> E["Contacts"]
        E -- "harvests wrenches" --> F["_blend_aitken_forces_kernel"]
        F -- "injects feedback" --> A
    end
```
Sources: [newton/_src/solvers/coupled/solver_coupled_proxy.py:36-67](), [newton/_src/solvers/coupled/solver_coupled_proxy.py:185-210]()

---

## Coupling Protocol and Effective Mass Hooks (`CouplingInterface`)

Solvers participating in coupled simulations inherit :class:`~newton.solvers.experimental.coupled.interface.CouplingInterface` to expose hooks for state synchronization, wrench harvesting, and effective mass evaluation [docs/concepts/coupling.rst:102-109]().

### Core Interface Methods
- `coupling_eval_effective_mass(endpoint_kind, endpoint_index, endpoint_local_pos, out)`: Evaluates scalar effective masses for coupling endpoints [newton/_src/solvers/coupled/interface.py:139-153]().
- `coupling_eval_effective_mass_block(endpoint_kind, endpoint_index, endpoint_local_pos, out_mass, out_inertia)`: Evaluates effective mass and inertia tensors for articulated bodies or particles [newton/_src/solvers/coupled/interface.py:191-198]().
- `coupling_notify_input_state_update(state, flags, *, iteration_restart, dt)`: Notifies an entry solver when public state arrays or force buffers are modified by the coupler [newton/_src/solvers/coupled/interface.py:43-44]().
- `coupling_notify_iteration_restarts(enabled)`: Informs entry solvers whether the orchestrator can restart a step's solve [newton/_src/solvers/coupled/interface.py:45-45]().

Sources: [newton/_src/solvers/coupled/interface.py:40-92](), [newton/_src/solvers/coupled/interface.py:117-153]()

---

