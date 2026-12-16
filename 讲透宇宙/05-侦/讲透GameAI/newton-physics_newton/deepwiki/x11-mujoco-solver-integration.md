<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page MuJoCo Solver Integration · fetched 2026-11-12 -->

# MuJoCo Solver Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjw-batch-geom-aabb-7c1e4a2b.fixed.md
- changelog/+mujoco-cpu-fixed-root-mocap-7d2a91c4.fixed.md
- changelog/+mujoco-exact-mass-3e8b5c17.changed.md
- changelog/+mujoco-kinematic-switchable-roots-2f7c9a41.added.md
- changelog/+mujoco-kinematic-weld-5c1e8a2f.changed.md
- changelog/+namespace-alias-warning-location-6b2d9e41.fixed.md
- changelog/4516.deprecated.1.md
- docs/solvers/mujoco.rst
- newton/_src/sim/model.py
- newton/_src/solvers/coupled/model_view.py
- newton/_src/solvers/mujoco/constants.py
- newton/_src/solvers/mujoco/contacts.py
- newton/_src/solvers/mujoco/joint_springs.py
- newton/_src/solvers/mujoco/kernels.py
- newton/_src/solvers/mujoco/solver_mujoco.py
- newton/_src/utils/deprecation.py
- newton/tests/test_equality_constraints.py
- newton/tests/test_joint_springs.py
- newton/tests/test_mujoco_authoring.py
- newton/tests/test_mujoco_force_properties.py
- newton/tests/test_mujoco_solver.py

</details>



## Purpose and Scope

`SolverMuJoCo` provides Newton's integration with the GPU-accelerated [mujoco_warp](https://github.com/google-deepmind/mujoco_warp) backend `[newton/_src/solvers/mujoco/solver_mujoco.py:44-50]()`. It maps Newton's unified model representation, states, and control inputs into MuJoCo's native structures, executing batched physics steps on the GPU while maintaining bidirectional synchronization of states, contacts, and custom attributes.

---

## Architecture and Data Flow

`SolverMuJoCo` subclasses `SolverBase` `[newton/_src/solvers/mujoco/solver_mujoco.py:44-44]()` to manage the lifecycle of a MuJoCo simulation model inside Newton. At initialization, `_convert_to_mjc` compiles the core `Model` into a GPU-resident `MjWarpModel` and allocates `MjWarpData` buffers `[newton/_src/solvers/mujoco/solver_mujoco.py:745-1000]()`. During simulation, control inputs and states are mapped via Warp kernels before invoking `mujoco_warp.step`.

### Diagram: Natural Language Space to Code Entity Space (Execution Pipeline)

```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        ModelConversion["Model Conversion"]
        StateControlSync["State and Control Synchronization"]
        PhysicsStepping["Batched Physics Stepping"]
    end

    subgraph "CodeEntitySpace"
        SolverMuJoCoClass["newton.solvers.SolverMuJoCo"]
        ConvertMethod["SolverMuJoCo._convert_to_mjc"]
        ControlKernel["newton._src.solvers.mujoco.kernels.apply_mjc_control_kernel"]
        StepFunc["mujoco_warp.step"]
        StateKernel["newton._src.solvers.mujoco.kernels.convert_mj_coords_to_warp_kernel"]
    end

    ModelConversion --> SolverMuJoCoClass
    SolverMuJoCoClass --> ConvertMethod
    StateControlSync --> ControlKernel
    PhysicsStepping --> StepFunc
    StepFunc --> StateKernel
```
*Figure 1: Mapping high-level simulation phases to concrete `SolverMuJoCo` classes and Warp kernels.*

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:44-50](), [newton/_src/solvers/mujoco/solver_mujoco.py:745-1000](), [newton/_src/solvers/mujoco/kernels.py:76-88]()`

---

## Model Conversion and Entity Mappings

The translation layer links Newton's entity arrays to MuJoCo indices. These mappings are stored as 2D Warp arrays of shape `[nworld, entity_count]`.

| Array Name | Direction | Code Reference / Description |
|------------|-----------|------------------------------|
| `mjc_body_to_newton` | MJC → Newton | Maps MuJoCo body index to Newton body index `[newton/_src/solvers/mujoco/solver_mujoco.py:392-393]()` |
| `mjc_geom_to_newton_shape` | MJC → Newton | Maps MuJoCo geom index to Newton shape index `[newton/_src/solvers/mujoco/solver_mujoco.py:394-395]()` |
| `mjc_jnt_to_newton_jnt` | MJC → Newton | Maps MuJoCo joint index to Newton joint index `[newton/_src/solvers/mujoco/solver_mujoco.py:396-397]()` |
| `mjc_dof_to_newton_dof` | MJC → Newton | Maps MuJoCo DOF index to Newton DOF index `[newton/_src/solvers/mujoco/solver_mujoco.py:398-399]()` |
| `mjc_actuator_to_newton_axis` | MJC → Newton | Maps MuJoCo actuators to Newton control axes `[newton/_src/solvers/mujoco/solver_mujoco.py:404-405]()` |

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:384-413]()`

---

## Equality Constraints and Tendons

`SolverMuJoCo` exposes advanced structural constraints handled natively by MuJoCo's constraint engine:

- **Equality Constraints**: Supports `CONNECT`, `WELD`, `JOINT`, and `mimic` constraint types (`_EqType`) `[newton/_src/solvers/mujoco/solver_mujoco.py:105-106]`, `[newton/_src/solvers/mujoco/enums.py:27-32]()`. These are registered via `_register_equality_constraint_attributes` `[newton/_src/solvers/mujoco/equality.py:64-64]()` and evaluated during updates via `update_eq_data_and_active_kernel` `[newton/_src/solvers/mujoco/solver_mujoco.py:118-119]()`.
- **Tendons**: Fixed and spatial tendons are parsed into MuJoCo's tendon arrays, supporting transmission scaling and limit solrefs via `update_tendon_properties_kernel` `[newton/_src/solvers/mujoco/solver_mujoco.py:134-135]()`.

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:105-135](), [newton/_src/solvers/mujoco/equality.py:64-64]()`

---

## Coordinate System Transformations

Newton and MuJoCo differ in quaternion conventions (`xyzw` vs `wxyz`) and velocity coordinate frames. Conversion kernels bridge these formats before and after stepping.

### Diagram: Natural Language Space to Code Entity Space (Coordinate Mapping)

```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        NewtonQuat["Newton Quaternion xyzw"]
        MuJoCoQuat["MuJoCo Quaternion wxyz"]
        WorldVelocity["World-Frame Angular Velocity"]
        BodyVelocity["Body-Frame Angular Velocity"]
    end

    subgraph "CodeEntitySpace"
        WarpToMjKernel["newton._src.solvers.mujoco.kernels.convert_warp_coords_to_mj_kernel"]
        MjToWarpKernel["newton._src.solvers.mujoco.kernels.convert_mj_coords_to_warp_kernel"]
    end

    NewtonQuat --> WarpToMjKernel
    WorldVelocity --> WarpToMjKernel
    WarpToMjKernel --> MuJoCoQuat
    WarpToMjKernel --> BodyVelocity

    MuJoCoQuat --> MjToWarpKernel
    BodyVelocity --> MjToWarpKernel
    MjToWarpKernel --> NewtonQuat
    MjToWarpKernel --> WorldVelocity
```
*Figure 2: Mapping abstract coordinate spaces to low-level conversion kernels.*

Sources: `[newton/_src/solvers/mujoco/kernels.py:83-88]()`

---

## Custom Attributes and Dynamic Model Updates

MuJoCo configuration parameters are exposed through the `mujoco` custom attribute namespace on the `Model`.

### Registered Custom Attributes

| Attribute Name | Frequency | MuJoCo Parameter Role |
|----------------|-----------|------------------------|
| `condim` | SHAPE | Contact dimensionality (1, 3, 4, 6) `[newton/_src/solvers/mujoco/solver_mujoco.py:181-182]()` |
| `geom_priority` | SHAPE | Priority value used in contact parameter mixing `[newton/_src/solvers/mujoco/solver_mujoco.py:186-187]()` |
| `geom_solref` | SHAPE | Constraint solver reference `(timeconst, dampratio)` `[newton/_src/solvers/mujoco/solver_mujoco.py:196-197]()` |
| `gravcomp` | BODY | Per-body gravity compensation scale `[newton/_src/solvers/mujoco/solver_mujoco.py:221-222]()` |
| `limit_margin` | JOINT_DOF | Joint limit margin `[newton/_src/solvers/mujoco/solver_mujoco.py:236-237]()` |
| `eq_active` | EQUALITY | Boolean constraint activation state `[newton/_src/solvers/mujoco/solver_mujoco.py:291-292]()` |

### Dynamic Model Updates

Runtime modifications—such as domain randomization—are processed via `notify_model_changed()`, which triggers targeted updates through kernels like `update_solver_options_kernel` and `update_body_mass_ipos_kernel` without reallocating solver memory buffers `[newton/_src/solvers/mujoco/solver_mujoco.py:112-133]()`.

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:153-325](), [newton/_src/solvers/mujoco/solver_mujoco.py:546-618]()`

---

## Configuration Options, Sleeping, and Performance

`SolverMuJoCo` supports several configuration knobs and built-in subsystems:

- **Solver Tolerances & Iterations**: Convergence parameters (`tolerance`, `ls_tolerance`, `iterations`, `ls_iterations`) are passed during `SolverMuJoCo` instantiation and applied directly to `mjw_model.opt` `[newton/tests/test_mujoco_solver.py:127-143]()`.
- **Sleeping and Wake Propagation**: Inactive articulated trees leverage sleeping states managed by `reset_sleeping_state_kernel`, `restore_sleeping_state_kernel`, and `wake_changed_trees_kernel` to optimize computational load across idle simulation steps `[newton/_src/solvers/mujoco/solver_mujoco.py:101-136]()`.
- **Contact Handling**: Users can choose between native collision detection (`use_mujoco_contacts=True`) or passing external contacts generated by Newton's collision pipeline (`use_mujoco_contacts=False`) `[newton/_src/solvers/mujoco/solver_mujoco.py:375-376](), [newton/_src/solvers/mujoco/kernels.py:84-84]()`.

Sources: `[newton/_src/solvers/mujoco/solver_mujoco.py:101-136](), [newton/_src/solvers/mujoco/solver_mujoco.py:375-376](), [newton/tests/test_mujoco_solver.py:127-143]()`

---

