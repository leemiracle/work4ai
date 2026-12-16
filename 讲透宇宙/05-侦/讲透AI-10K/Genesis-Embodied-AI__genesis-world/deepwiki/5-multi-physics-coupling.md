<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 5 Multi-Physics Coupling · fetched 2026-11-19 -->

# Multi-Physics Coupling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/bvh.py](genesis/engine/bvh.py)
- [genesis/engine/couplers/ipc_coupler/coupler.py](genesis/engine/couplers/ipc_coupler/coupler.py)
- [genesis/engine/couplers/ipc_coupler/data.py](genesis/engine/couplers/ipc_coupler/data.py)
- [genesis/engine/couplers/ipc_coupler/utils.py](genesis/engine/couplers/ipc_coupler/utils.py)
- [genesis/engine/couplers/legacy_coupler.py](genesis/engine/couplers/legacy_coupler.py)
- [genesis/engine/couplers/sap_coupler.py](genesis/engine/couplers/sap_coupler.py)
- [genesis/engine/materials/rigid.py](genesis/engine/materials/rigid.py)
- [tests/core/test_bvh.py](tests/core/test_bvh.py)

</details>



Genesis is designed to handle complex interactions between heterogeneous physical systems. The `Simulator` orchestrates multiple specialized solvers—such as `RigidSolver`, `MPMSolver`, `SPHSolver`, and `FEMSolver` [genesis/engine/simulator.py:117-124]()—and manages their interactions through a **Coupler** [genesis/engine/simulator.py:50-76](). The coupler is responsible for resolving contacts and force exchanges between entities belonging to different solvers during each simulation substep.

### Coupling Architecture

The coupling logic is abstracted into specialized coupler classes, selected based on the `coupler_options` provided to the `Simulator` [genesis/engine/simulator.py:142-152](). Genesis supports multiple coupling paradigms ranging from penalty-based SDF methods to high-fidelity incremental potential contact.

#### System Orchestration
In the simulation lifecycle, the `Simulator` manages the sequence of operations. While individual solvers handle their internal dynamics, the coupler intervenes to synchronize states.
- **Pre-coupling:** Preparing data structures like `LBVH` [genesis/engine/bvh.py:68-130]() or `SDF` fields [genesis/engine/materials/rigid.py:54-59]() for interaction detection.
- **Coupling:** Executing the interaction kernels (e.g., rigid-to-particle contact or SAP iterations).
- **Post-coupling:** Applying resolved impulses or updating velocities to the respective solvers' state fields.

#### Code Entity Mapping
The following diagram illustrates how the high-level `Simulator` maps to specific code entities for multi-physics interaction.

**Simulator to Coupler Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Sim["Simulator Orchestrator"]
        Coupler["Physics Coupler"]
    end

    subgraph "Code Entity Space (genesis/engine/)"
        SimulatorClass["Simulator (simulator.py)"]
        
        subgraph "Coupler Implementations"
            IPC["IPCCoupler (couplers/ipc_coupler/coupler.py)"]
            SAP["SAPCoupler (couplers/sap_coupler.py)"]
            Legacy["LegacyCoupler (couplers/legacy_coupler.py)"]
        end
    end

    Sim --> SimulatorClass
    SimulatorClass --> Coupler
    Coupler --> IPC
    Coupler --> SAP
    Coupler --> Legacy
```
Sources: [genesis/engine/simulator.py:116-152](), [genesis/engine/simulator.py:35-35]()

---

### IPC Coupler (Incremental Potential Contact)

The `IPCCoupler` is the primary interface for high-fidelity, guaranteed intersection-free coupling. It integrates Genesis with `libuipc` to handle interactions between Articulated Body Dynamics (ABD) and simplicial complexes (FEM/Cloth) [genesis/engine/couplers/ipc_coupler/coupler.py:92-98]().

- **Representation:** Maps rigid links to `AffineBodyConstitution` and deformable meshes to `SimplicialComplex` representations [genesis/engine/couplers/ipc_coupler/coupler.py:36-49]().
- **Coupling Types:** Supports `two_way_soft_constraint` for compliant interaction, `external_articulation` for direct solver integration, and `ipc_only` modes [genesis/engine/materials/rigid.py:62-72]().
- **Subscene Isolation:** Manages multi-environment simulations using `SubsceneElement` for efficient parallel execution [genesis/engine/couplers/ipc_coupler/coupler.py:131-135]().

For details, see [IPC Coupler (Incremental Potential Contact)](#5.1).

Sources: [genesis/engine/couplers/ipc_coupler/coupler.py:128-146](), [genesis/engine/simulator.py:147-148]()

---

### SAP & Legacy Couplers

Genesis provides alternative coupling mechanisms for particle-based and legacy rigid-body interactions.

#### SAP Coupler
The `SAPCoupler` uses a Semi-Analytic Primal (SAP) contact solver approach [genesis/engine/couplers/sap_coupler.py:165-176](). It is primarily used for rigid-FEM interactions and rigid-rigid tetrahedral contact.
- **Acceleration:** It leverages a Linear Bounding Volume Hierarchy (`LBVH`) [genesis/engine/bvh.py:46-51]() for efficient AABB intersection queries [genesis/engine/couplers/sap_coupler.py:15-15]().
- **Geometry:** Supports tetrahedral barycentric coordinate mapping for hydroelastic-style contact [genesis/engine/couplers/sap_coupler.py:142-162]().

#### Legacy Coupler
The `LegacyCoupler` handles interactions between particle-based solvers (MPM, SPH, PBD) and rigid bodies [genesis/engine/couplers/legacy_coupler.py:21-25]().
- **SDF-Based Interaction:** It utilizes Signed Distance Fields generated from rigid geometries to resolve collisions with particles [genesis/engine/materials/rigid.py:54-59]().
- **Force Fields:** Manages the exchange of momentum between particles and rigid bodies through penalty-based methods.

For details, see [SAP Coupler & Legacy Coupler](#5.2).

Sources: [genesis/engine/couplers/sap_coupler.py:165-176](), [genesis/engine/simulator.py:142-146](), [genesis/engine/bvh.py:46-51]()

---

### Solver-Coupler Interaction Flow

The interaction between the orchestrator and the couplers follows a data-oriented pattern. The `Simulator` manages solvers that own their respective state fields (e.g., `particles` in `MPMSolver` [genesis/engine/solvers/mpm_solver.py:114-116]() or `elements_v` in `FEMSolver` [genesis/engine/solvers/fem_solver.py:157-161]()).

**Substep Coupling Logic**
```mermaid
graph LR
    subgraph "Step Execution"
        SolverStep["Solver.step()"]
        CouplerStep["Coupler.couple()"]
    end

    subgraph "Data Structures"
        PState["ParticleState (mpm_solver.py)"]
        FState["FEMState (fem_solver.py)"]
        LBVH["LBVH (bvh.py)"]
        SDF["SDF (rigid.py)"]
    end

    SolverStep -->|Update Positions| PState
    SolverStep -->|Update Vertices| FState
    PState --> CouplerStep
    FState --> CouplerStep
    LBVH -->|Broadphase| CouplerStep
    SDF -->|Narrowphase/Legacy| CouplerStep
    CouplerStep -->|Impulse/Velocity Correction| SolverStep
```
Sources: [genesis/engine/solvers/mpm_solver.py:83-94](), [genesis/engine/solvers/fem_solver.py:93-96](), [genesis/engine/bvh.py:46-51]()

---

