<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Implicit MPM Solver · fetched 2026-11-12 -->

# Implicit MPM Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/4711.added.1.md
- changelog/4711.added.md
- newton/_src/solvers/implicit_mpm/implicit_mpm_model.py
- newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py
- newton/_src/solvers/implicit_mpm/rasterized_collisions.py
- newton/tests/implicit_mpm/test_implicit_mpm_nodal_diagonalization.py
- newton/tests/test_implicit_mpm.py

</details>



## Purpose and Scope

The **Implicit MPM Solver** (`SolverImplicitMPM`) implements the Material Point Method for simulating granular materials, fluids, and deformable solids. This solver is designed for large-deformation continuum mechanics problems including sand, snow, mud, and other materials with complex yield behavior. It supports two-way coupling with rigid bodies and runs efficiently on both CPU and GPU using Warp's FEM and sparse linear algebra modules.

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:4-28](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:964-966]()

---

## Overview

The Material Point Method (MPM) is a hybrid Eulerian-Lagrangian approach where material is represented by Lagrangian particles that carry state (position, velocity, deformation), and computations are performed on an Eulerian background grid. Each time step transfers data from particles to the grid, solves momentum and constitutive equations on the grid, and transfers updated velocities back to particles.

Newton's implementation uses an **implicit formulation** with an iterative solver to handle stiff materials and large time steps.

### Key Features

- **Multiple material models**: Drucker-Prager plasticity with pressure-dependent yield surfaces, hardening, and viscous behavior [newton/_src/solvers/implicit_mpm/rheology_solver_kernels.py:39-83](), [newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py:210-231]().
- **Grid types**: Sparse (GPU hash-based), dense, or fixed grids for different performance trade-offs [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1195-1242]().
- **Transfer schemes**: APIC (Affine Particle-In-Cell) or PIC for particle-grid communication [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1267-1292]().
- **Collision handling**: Rasterized mesh colliders with friction and adhesion [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:45-95](), [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:535-589](), and per-shape/per-face collider materials (`changelog/4711.added.1.md:1-5]()).
- **Two-way coupling**: Forces from particles affect rigid bodies and vice versa via the `CouplingInterface`, including external per-particle forces via `State.particle_f` [changelog/4711.added.md:1](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:27-28]().

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1-100](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:48-89](), [changelog/4711.added.md:1](), [changelog/4711.added.1.md:1-4]()

---

## Architecture Overview

The following diagram maps the high-level system components to their corresponding code entities.

```mermaid
graph TB
    subgraph "Public API [solver_implicit_mpm.py]"
        SolverIMPM["SolverImplicitMPM"]
        Config["SolverImplicitMPM.Config"]
        
        SolverIMPM -->|"uses"| Config
    end
    
    subgraph "Core Data [implicit_mpm_model.py]"
        MPMModel["ImplicitMPMModel"]
        Scratchpad["ImplicitMPMScratchpad"]
        Collider["Collider @wp.struct"]
        
        MPMModel -->|"contains"| Collider
    end
    
    subgraph "Warp FEM Integration"
        PicQuad["fem.PicQuadrature"]
        Grid["fem.Geometry"]
        VelSpace["_velocity_basis"]
        StrainSpace["_strain_basis"]
        
        PicQuad -->|"samples at"| ParticlePos["particle_q"]
        Grid -->|"defines"| VelSpace
        Grid -->|"defines"| StrainSpace
    end
    
    subgraph "Solvers [solve_rheology.py]"
        RheoSolver["solve_rheology()"]
        MomentumData["MomentumData"]
        RheologyData["RheologyData"]
        
        RheoSolver -->|"updates"| MomentumData
        RheoSolver -->|"uses"| RheologyData
    end
    
    SolverIMPM -->|"creates"| MPMModel
    SolverIMPM -->|"allocates"| Scratchpad
    SolverIMPM -->|"calls"| RheoSolver
    
    Scratchpad -->|"rebuilds"| VelSpace
    Scratchpad -->|"rebuilds"| StrainSpace
```

**Diagram: Core Architecture and Code Mapping**

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:122-213](), [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:232-268](), [newton/_src/solvers/implicit_mpm/solve_rheology.py:187-214]()

---

## Key Classes and Data Structures

### SolverImplicitMPM

The main solver class implementing the `SolverBase` interface.

| Method | Purpose |
|--------|---------|
| `__init__(model, config)` | Initialize solver with model and configuration [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:967-1056](). |
| `step(state_0, state_1, ...)` | Advance simulation by one time step, applying external forces like `State.particle_f` [changelog/4711.added.md:1](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1156-1387](). |
| `register_custom_attributes(builder)` | Register MPM material attributes on `ModelBuilder` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1069-1126](). |
| `setup_collider(...)` | Configure collision parameters, rigid body coupling, and per-face/per-shape collider materials [changelog/4711.added.1.md:1-4](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1436-1501](). |
| `project_outside(...)` | Project particles outside colliders [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1388-1435](). |
| `collect_collider_impulses(...)` | Extract impulses applied to colliders [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1502-1540](). |

### SolverImplicitMPM.Config

Configuration dataclass with solver parameters.

| Field | Default | Description |
|-------|---------|-------------|
| `voxel_size` | `0.1` | Grid cell size in meters [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:910](). |
| `max_iterations` | `250` | Maximum stress solver iterations [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:915](). |
| `tolerance` | `1.0e-5` | Convergence tolerance [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:916](). |
| `grid_type` | `"sparse"` | Grid implementation: `"sparse"`, `"dense"`, or `"fixed"` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:911](). |
| `transfer_scheme` | `"apic"` | Particle-grid transfer: `"apic"` or `"pic"` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:921](). |
| `solver` | `"jacobi"` | Iterative solver choice: `"jacobi"`, `"gs"`, `"cg"`, `"cr"`, or `"gmres"` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:914](). |

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:902-962](), [newton/_src/solvers/implicit_mpm/solve_rheology.py:17-18]()

---

## Simulation Pipeline

The following sequence diagram illustrates the internal data flow during a `step()` call.

```mermaid
sequenceDiagram
    participant S as SolverImplicitMPM
    participant G as Background Grid
    participant R as solve_rheology
    participant C as rasterize_collider
    
    S->>G: rebuild_grid()
    Note over S, G: Transfer P2G
    S->>G: integrate_mass()
    S->>G: integrate_velocity()
    
    Note over S, C: Rasterize Colliders
    S->>C: rasterize_collider()
    C-->>S: collider_sdf, collider_velocity
    
    Note over S, R: Grid Solve
    S->>R: build matrices
    loop Iterations
        S->>R: solve_rheology() / solve_local_stress()
    end
    S->>R: solve_nodal_friction()
    
    Note over S, G: Transfer G2P
    S->>G: advect_particles()
    S->>G: update_particle_strains()
```

**Diagram: MPM Solver Step Sequence**

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1156-1387](), [newton/_src/solvers/implicit_mpm/solve_rheology.py:445-655]()

### Detailed Step Breakdown

#### 1. Grid Construction and P2G Transfer
The solver builds a grid (Sparse, Dense, or Fixed) based on particle positions [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1195-1242](). Particle mass, velocity, external forces (`State.particle_f`), and constitutive parameters are integrated onto grid nodes using integrands like `integrate_mass()`, `integrate_velocity()`, and `integrate_elastic_parameters()` [changelog/4711.added.md:1](), [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1243-1324](), [newton/_src/solvers/implicit_mpm/implicit_mpm_solver_kernels.py:120-150]().

#### 2. Momentum and Stress Solve
The core implicit solve computes grid velocities and stresses. This is handled by `solve_rheology()`, which implements iterative solvers (Gauss-Seidel, Jacobi, or Krylov methods like CG/GMRES) to project stresses onto the yield surface defined by `YieldParamVec` [newton/_src/solvers/implicit_mpm/solve_rheology.py:445-655](), [newton/_src/solvers/implicit_mpm/rheology_solver_kernels.py:39-53]().

#### 3. Collision Response
Colliders are rasterized to the grid nodes using `rasterize_collider()` [newton/_src/solvers/implicit_mpm/rasterized_collisions.py:535-589]() with support for per-shape attributes (`mpm:collider_adhesion`, `mpm:collider_projection_threshold`) and per-face materials [changelog/4711.added.1.md:1-4](). Nodal friction is solved via `solve_nodal_friction()`, which adjusts grid velocities to satisfy non-penetration and Coulomb friction constraints [newton/_src/solvers/implicit_mpm/solve_rheology.py:702-746]().

#### 4. G2P Transfer and Advection
Updated grid velocities are interpolated back to particles. Positions are updated via `advect_particles()` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1364-1378](). Particle deformation gradients (strains) are updated in `update_particle_strains()` using the computed grid velocity gradient [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:316-399]().

---

## Material Models and Custom Attributes

MPM parameters are stored in the `mpm` namespace of the model. These are registered using `SolverImplicitMPM.register_custom_attributes()` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:1069-1126]().

| Attribute | Code Symbol | Description |
|-----------|-------------|-------------|
| Friction | `mpm:friction` | Internal friction angle for Drucker-Prager yield [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:315](). |
| Young's Modulus | `mpm:young_modulus` | Elastic stiffness [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:307](). |
| Hardening | `mpm:hardening` | Volumetric hardening/softening factor [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:321](). |
| Yield Pressure | `mpm:yield_pressure` | Compressive yield limit [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:317](). |
| Viscosity | `mpm:viscosity` | Dynamic viscosity for fluid behavior [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:323](). |
| Collider Adhesion | `mpm:collider_adhesion` | Adhesion coefficient for shape colliders [changelog/4711.added.1.md:1-4](). |
| Projection Threshold | `mpm:collider_projection_threshold` | Projection threshold fraction for shape colliders [changelog/4711.added.1.md:1-4](). |

Sources: [newton/_src/solvers/implicit_mpm/implicit_mpm_model.py:307-326](), [newton/_src/solvers/implicit_mpm/rheology_solver_kernels.py:39-53](), [changelog/4711.added.1.md:1-4]()

---

## Sparse Grid Rebuilds

When using `grid_type="sparse"`, the solver can dynamically rebuild the NanoVDB grid topology to follow the particles. This is controlled by hierarchy capacity settings in the `Config` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:923-936]().

- **`max_active_cell_count`**: Maximum number of voxels in the sparse grid [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:923]().
- **Capacity Errors**: If the particle distribution exceeds the reserved sparse capacity, a `RuntimeError` is raised via `_sparse_grid_rebuild_error()` [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:112-142]().

Sources: [newton/_src/solvers/implicit_mpm/solver_implicit_mpm.py:112-171](), [newton/tests/test_implicit_mpm_rebuildable_sparse.py:116-171]()

---

## Visualization and Grain Rendering

For high-quality visualization, the solver supports "Grain Rendering". This involves sampling multiple points (grains) per simulation particle to represent the material volume more accurately.

- **`sample_render_grains()`**: Initializes a 2D array of grain positions per particle [newton/_src/solvers/implicit_mpm/render_grains.py:119-151]().
- **`update_render_grains()`**: Advects grains using grid velocities and projects them to stay within the deformed particle shape using an ellipsoidal approximation [newton/_src/solvers/implicit_mpm/render_grains.py:154-210]().

Sources: [newton/_src/solvers/implicit_mpm/render_grains.py:1-211](), [newton/examples/mpm/example_mpm_grain_rendering.py:43-65]()

---

