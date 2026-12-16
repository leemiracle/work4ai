<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Style3D Cloth Solver · fetched 2026-11-12 -->

# Style3D Cloth Solver

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+style3d-config-2f9a64c8.added.md
- changelog/+style3d-config-2f9a64c8.deprecated.md
- changelog/+style3d-config-2f9a64c8.fixed.md
- newton/_src/solvers/style3d/solver_style3d.py
- newton/examples/cloth/example_cloth_h1.py
- newton/examples/cloth/example_cloth_hanging.py
- newton/examples/cloth/example_cloth_style3d.py
- newton/tests/test_solver_style3d.py

</details>



## Purpose and Scope
This document provides a technical specification for the Style3D cloth solver backend (`SolverStyle3D`) implemented in Newton. It covers the projective dynamics mathematical formulation, model builder helpers, configuration options, solver architecture, GPU kernels for stretching and bending mechanics, PCG linear solver integration, and collision pipeline interfacing.

---

## 1. Mathematical Formulation
`SolverStyle3D` implements a Projective Dynamics (PD) based implicit-Euler cloth solver combining large-step integration with local-global alternating minimization [newton/_src/solvers/style3d/solver_style3d.py:59-102](). 

The non-linear implicit-Euler equation solved at each time step is:

$$\left(\frac{M}{dt^2} + H(x)\right) \Delta x = \frac{M}{dt^2}(x_{prev} + v_{prev} \cdot dt - x) + f_{ext}(x) + f_{int}(x)$$

Where:
- $M$: Mass matrix (`particle_masses`)
- $x$: Unsolved particle positions (`x_curr`)
- $H(x)$: State-dependent Hessian matrix of internal elastic energies [newton/_src/solvers/style3d/solver_style3d.py:59-102]()
- $P$: Constant PD-approximated Hessian matrix (`pd_diags`, `pd_non_diags`) [newton/_src/solvers/style3d/solver_style3d.py:59-102]()
- $f_{ext}, f_{int}$: External (gravity, user forces) and internal elastic forces

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:59-102]()`

---

## 2. Configuration and Model Builder
`SolverStyle3D` encapsulates runtime options within its nested `SolverStyle3D.Config` dataclass, supporting parameters such as `iterations`, `linear_iterations`, `drag_spring_stiff`, and `enable_mouse_dragging` [newton/_src/solvers/style3d/solver_style3d.py:126-155](). Iteration counts are validated at the start of each step to reject values below 1 [changelog/+style3d-config-2f9a64c8.fixed.md:1-3]().

Before constructing a model that uses `SolverStyle3D`, solver-specific attributes must be registered on the `ModelBuilder` instance [newton/_src/solvers/style3d/solver_style3d.py:95-95]() via `SolverStyle3D.register_custom_attributes(builder)`. Garment and cloth panels are constructed using helper functions that ingest 2D panel coordinates and 3D rest geometry.

```mermaid
graph TD
    MB["ModelBuilder"] -->|calls| RAC["SolverStyle3D.register_custom_attributes"]
    RAC -->|invokes| ACM["style3d.add_cloth_mesh"]
    RAC -->|invokes| ACG["style3d.add_cloth_grid"]
    ACM -->|populates| M["Model"]
    ACG -->|populates| M
    M -->|passed to| S3D["SolverStyle3D"]
```
*Sources: `[newton/_src/solvers/style3d/solver_style3d.py:95-155]()`, `[changelog/+style3d-config-2f9a64c8.fixed.md:1-3]()()*

### Key Attribute Helpers
- `add_cloth_mesh`: Constructs mesh-based garments using 2D UV panel layout combined with 3D rest coordinates, computing anisotropic stretching and bending matrices [newton/_src/examples/cloth/example_cloth_style3d.py:69-83]().
- `add_cloth_grid`: Generates structured planar grid topologies with specified cell dimensions and mass properties [newton/_src/examples/cloth/example_cloth_hanging.py:116-116]().

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:95-155](), [changelog/+style3d-config-2f9a64c8.fixed.md:1-3](), [newton/_src/examples/cloth/example_cloth_style3d.py:69-83](), [newton/_src/examples/cloth/example_cloth_hanging.py:116-116]()`

---

## 3. Solver Architecture and Data Flow
`SolverStyle3D` inherits from `SolverBase` [newton/_src/solvers/style3d/solver_style3d.py:59-59]() and manages internal buffers for non-linear updates, velocity corrections, and precomputed PD matrices [newton/_src/solvers/style3d/solver_style3d.py:126-160]().

```mermaid
graph TD
    S3D["SolverStyle3D.step"] -->|calls| ISK["init_step_kernel"]
    ISK -->|calls| NSK["nonlinear_step_kernel"]
    NSK -->|solves via| PCG["PcgSolver.solve"]
    PCG -->|uses| SME["SparseMatrixELL"]
    NSK -->|evaluates| COL["Collision.collide"]
    COL -->|updates| UV["update_velocity"]
```
*Sources: `[newton/_src/solvers/style3d/solver_style3d.py:59-160]`, `[newton/_src/solvers/style3d/kernels.py:18-30]()()*

### Initialization and Precomputation
During instantiation, `SolverStyle3D` extracts the `style3d` attribute container from `Model`, filters out zero-mass particles via `deactivate_zero_mass_particles_kernel` [newton/_src/solvers/style3d/solver_style3d.py:20-20](), and builds constant local PD matrix structures (`PDMatrixBuilder`, `SparseMatrixELL`) [newton/_src/solvers/style3d/solver_style3d.py:16-31]().

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:16-31](), [newton/_src/solvers/style3d/kernels.py:20-20]()`

---

## 4. Kernels and Mechanics Subsystems
The simulation step executes specialized Warp kernels for stretching, bending, and inertia initialization [newton/_src/solvers/style3d/kernels.py:18-30]().

### Stretching Mechanics
Stretching forces are evaluated via `eval_stretch_kernel` using deformation gradients over triangles with anisotropic stiffness coefficients (`tri_aniso_ke`) [newton/_src/solvers/style3d/kernels.py:21-23]().

### Bending Mechanics
Bending forces follow the isometric bending model implemented in `eval_bend_kernel`, utilizing edge rest areas and cotangent weights [newton/_src/solvers/style3d/kernels.py:21-21]().

### Inertia and Right-Hand Side Setup
`init_step_kernel` populates initial inertial positions, static diagonal components, and time-step velocities [newton/_src/solvers/style3d/kernels.py:24-25](). `init_rhs_kernel` computes the right-hand-side residual vector for the linear system [newton/_src/solvers/style3d/kernels.py:24-24]().

Sources: `[newton/_src/solvers/style3d/kernels.py:18-30]()`

---

## 5. Linear Solver and Preconditioning
Linear sub-problems within each non-linear iteration are solved using a Preconditioned Conjugate Gradient (`PcgSolver`) operating on a sparse ELLPack matrix representation (`SparseMatrixELL`) [newton/_src/solvers/style3d/solver_style3d.py:31-31](). Preconditioning is prepared via `prepare_jacobi_preconditioner_kernel` to accelerate convergence [newton/_src/solvers/style3d/solver_style3d.py:27-28]().

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:27-31]()`

---

## 6. Collision Pipeline Integration
`SolverStyle3D` integrates with Newton's `CollisionPipeline` through the `Collision` helper class (`newton._src.solvers.style3d.collision.Collision`) [newton/_src/solvers/style3d/solver_style3d.py:17-17](). Contact constraints generated by the pipeline are factored into the diagonal Hessian updates and position projections during solver iterations.

Sources: `[newton/_src/solvers/style3d/solver_style3d.py:17-17], [newton/_src/solvers/style3d/collision.py:1-1]()`

---

