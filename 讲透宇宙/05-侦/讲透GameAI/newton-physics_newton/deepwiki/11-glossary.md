<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · page 11 Glossary · fetched 2026-11-12 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+mjcf-joint-equality-endpoints-341e1a4f.fixed.md
- changelog/+steel-propagation-torsion-d1c09061.added.md
- changelog/3741.fixed.md
- changelog/5022.added.md
- docs/concepts/simulation_tuning_solvers.rst
- docs/solvers/vbd.rst
- newton/_src/sim/builder.py
- newton/_src/solvers/mujoco/equality.py
- newton/_src/solvers/mujoco/utils.py
- newton/_src/solvers/steel/contact_torsion_device.py
- newton/_src/solvers/steel/kernels.py
- newton/_src/solvers/steel/solver_steel.py
- newton/_src/solvers/vbd/solver_vbd.py
- newton/_src/utils/import_mjcf.py
- newton/tests/steel/_fixtures.py
- newton/tests/steel/test_torsion.py
- newton/tests/test_import_mjcf.py
- newton/tests/test_solver_vbd.py

</details>



## Purpose and Scope

This page provides definitions for codebase-specific terms, jargon, and architectural concepts used within the Newton physics engine. It serves as a reference for onboarding engineers to understand the mapping between physical simulation concepts and their specific implementations in Newton.

---

## Core Concepts

### Model
The `Model` represents the **static** (non-time-varying) definition of a physical system. It contains geometry, mass properties, joint hierarchies, and solver parameters that do not change during a typical simulation step.
*   **Implementation**: Defined in `newton/_src/sim/model.py` [newton/_src/sim/model.py:70-71]().
*   **Data Flow**: Built using `ModelBuilder` [newton/_src/sim/builder.py:150-174]() and then passed to `Solvers`.
*   **Key Class**: `Model` [newton/_src/sim/model.py:70-71]().

Sources: [newton/_src/sim/model.py:70-71](), [newton/_src/sim/builder.py:150-174]()

### State
The `State` object holds the **dynamic** (time-varying) data of the simulation, such as positions, velocities, and orientations.
*   **Implementation**: Defined in `newton/_src/sim/model.py` (as a return type of `model.state()`) [newton/_src/sim/model.py:31-31]().
*   **Key Class**: `State` [newton/_src/sim/model.py:31-31]().

Sources: [newton/_src/sim/model.py:25-35]()

### Control
The `Control` object stores actuation inputs, such as joint targets (position/velocity) and direct forces/torques applied to the system.
*   **Implementation**: Defined in `newton/_src/sim/model.py` (as a return type of `model.control()`) [newton/_src/sim/model.py:25-25]().
*   **Key Class**: `Control` [newton/_src/sim/model.py:25-25]().

Sources: [newton/_src/sim/model.py:20-30]()

### World Index
Newton supports multi-world simulation where multiple independent environments exist in the same `Model`.
*   **Index -1**: Global entities shared across all worlds (e.g., a static ground plane) [newton/_src/sim/builder.py:187-187]().
*   **Index 0, 1, ...**: Entities specific to a particular parallel environment [newton/_src/sim/builder.py:25-25]().

Sources: [newton/_src/sim/builder.py:25-187]()

---

## Code Entity Mapping

The following diagram bridges natural language simulation concepts to the specific classes and data structures found in the Newton codebase.

**System Architecture and Data Entities**
```mermaid
graph TD
    subgraph "Natural Language Space"
        A1["Simulation Scene"]
        A2["Physical Properties"]
        A3["Current Pose"]
        A4["Motor Commands"]
    end

    subgraph "Code Entity Space"
        A1 --> B1["ModelBuilder"]
        B1 -- "finalize()" --> B2["Model"]
        A2 --> B2
        A3 --> B3["State"]
        A4 --> B4["Control"]
        
        B2 -- "defines" --> B5["body_mass"]
        B2 -- "defines" --> B6["joint_type"]
        B3 -- "contains" --> B7["body_q"]
        B3 -- "contains" --> B8["body_qd"]
        B4 -- "contains" --> B9["joint_target_pos"]
    end
```
Sources: [newton/_src/sim/builder.py:150-174](), [newton/_src/sim/model.py:70-71](), [newton/_src/sim/model.py:25-31]()

---

## Technical Terms and Jargon

### Articulation
A set of rigid bodies connected by joints, typically forming a tree structure. Newton uses this for multi-body systems like robots.
*   **Pointer**: `Model.articulation_count` [newton/_src/sim/model.py:87-88]().

Sources: [newton/_src/sim/model.py:80-95]()

### MJCF (MuJoCo XML)
A model description format used by the MuJoCo physics engine. Newton provides a robust importer that maps MuJoCo tags to Newton attributes.
*   **Pointer**: `parse_mjcf` [newton/_src/utils/import_mjcf.py:180-200]().

Sources: [newton/_src/utils/import_mjcf.py:175-210]()

### mujoco_warp
The primary GPU-accelerated backend for Newton's `SolverMuJoCo`. It provides Warp-based kernels for MuJoCo's physics logic.
*   **Pointer**: `SolverMuJoCo` [docs/solvers/mujoco.rst:9-13]().

Sources: [docs/solvers/mujoco.rst:5-15]()

### Custom Attributes
A system for attaching arbitrary data to model components (bodies, joints, etc.) that can be consumed by solvers or user scripts.
*   **AttributeAssignment**: Determines if data lives on `Model`, `State`, `Control`, or `Contacts` [newton/_src/sim/model.py:130-130]().
*   **AttributeFrequency**: Defines the array size based on entity counts (e.g., `JOINT_DOF`, `BODY`) [newton/_src/sim/model.py:131-131]().

Sources: [newton/_src/sim/model.py:125-135]()

### Solref / Solimp
MuJoCo-specific solver parameters for contact and constraint handling.
*   **Solref**: Time constant and damping ratio. Newton provides a conversion function `convert_solref` [newton/_src/solvers/mujoco/kernels.py:192-207]().
*   **Solimp**: Solver impedance parameters [newton/_src/solvers/mujoco/kernels.py:186-186]().

Sources: [newton/_src/solvers/mujoco/kernels.py:180-210]()

### Armature
Artificial isotropic inertia added to a body's diagonal inertia tensor to improve numerical stability in implicit solvers.
*   **Note**: Direct use of `armature` parameters is being deprecated in favor of adding inertia directly [newton/_src/sim/builder.py:86-89]().

Sources: [newton/_src/sim/builder.py:80-95]()

### GeoType
An enumeration representing the geometric primitive types supported by Newton.
*   **Values**: Includes `SPHERE`, `BOX`, `CAPSULE`, `CYLINDER`, `CONE`, `MESH`, `CONVEX_MESH`, `PLANE`, `HFIELD`, `SDF`, `GAUSSIAN`, `TET_MESH`. [newton/__init__.py:50-58]()
*   **Usage**: Used to define the shape of collision and visual geometries in a `Model`. For example, `GeoType.BOX` for a box shape [newton/tests/test_collision_pipeline.py:155]().
*   **Mapping**: Some `GeoType`s are mapped to MuJoCo equivalents, while others are tessellated or unsupported [docs/solvers/mujoco.rst:110-154]().

Sources: [newton/__init__.py:50-58](), [newton/tests/test_collision_pipeline.py:150-160](), [docs/solvers/mujoco.rst:110-154]()

### NarrowPhase
A component of the collision detection pipeline responsible for computing detailed contact information (points, normals, penetrations) for pairs of potentially colliding shapes identified by the broad phase.
*   **Implementation**: The `NarrowPhase` class is defined in `newton/_src/geometry/narrow_phase.py` [newton/_src/geometry/narrow_phase.py:33]().
*   **Functionality**: It uses various algorithms, including GJK/MPR for convex shapes [newton/_src/geometry/narrow_phase.py:19-21]() and specialized primitive collision routines [newton/_src/geometry/narrow_phase.py:26-37](). It also handles SDF-based contacts for meshes and heightfields [newton/_src/geometry/sdf_contact.py:64-69]().
*   **Data Flow**: Takes shape pairs and their transforms, and outputs `ContactData` [newton/_src/geometry/narrow_phase.py:38-49]().
*   **Key Functions**: `_append_work_index_compacted` [newton/_src/geometry/narrow_phase.py:103-118]() and `_append_pair_compacted` [newton/_src/geometry/narrow_phase.py:120-131]() are used for efficient work item management.

Sources: [newton/_src/geometry/narrow_phase.py:19-50](), [newton/_src/geometry/sdf_contact.py:60-75]()

### VBD (Vertex Block Descent) / AVBD (Augmented VBD)
A class of implicit solvers used in Newton, particularly for deformable bodies and rigid bodies.
*   **SolverVBD**: The main solver class implementing VBD for particles (cloth, soft bodies) and AVBD for rigid bodies [newton/_src/solvers/vbd/solver_vbd.py:168-175]().
*   **Compliant ALM**: A finite-material formulation for structural joints, drives, limits, and body-body contacts, supported by `SolverVBD` [newton/_src/solvers/vbd/solver_vbd.py:180-184]().
*   **Kernels**: The solver relies on a set of Warp kernels for particle VBD (`particle_vbd_kernels`) [newton/_src/solvers/vbd/particle_vbd_kernels.py:1-61]() and rigid VBD (`rigid_vbd_kernels`) [newton/_src/solvers/vbd/rigid_vbd_kernels.py:1-100]().
*   **Contact History**: `RigidContactHistory` [newton/_src/solvers/vbd/rigid_vbd_kernels.py:64-65]() is used to manage contact state across simulation steps.

Sources: [newton/_src/solvers/vbd/solver_vbd.py:165-190](), [newton/_src/solvers/vbd/particle_vbd_kernels.py:1-65](), [newton/_src/solvers/vbd/rigid_vbd_kernels.py:60-75]()

---

## Solver Workflow

Newton solvers follow a double-buffering pattern where the simulation progresses from `state_in` to `state_out`.

**Solver Execution Flow**
```mermaid
sequenceDiagram
    participant U as "User Script"
    participant S as "SolverMuJoCo"
    participant K as "kernels.py"
    participant MW as "mujoco_warp"

    U->>S: "step(state_in, state_out, control, dt)"
    S->>K: "apply_mjc_control_kernel()"
    Note over S,K: "Map Newton Control to MJW arrays"
    S->>MW: "step()"
    MW-->>S: "Updated Physics Data"
    S->>K: "convert_mj_coords_to_warp_kernel()"
    Note over S,K: "Sync MJW results back to state_out"
    S-->>U: "Done"
```
Sources: [newton/_src/solvers/mujoco/solver_mujoco.py:40-45](), [newton/_src/solvers/mujoco/kernels.py:68-75]()

---

## Collision Pipeline

The `CollisionPipeline` orchestrates the broad-phase and narrow-phase collision detection, contact generation, and reduction.

**Collision Pipeline Data Flow**
```mermaid
graph TD
    subgraph "Collision Pipeline"
        CP["CollisionPipeline"]
        BP["BroadPhase (SAP/NxN)"]
        NP["NarrowPhase"]
        CR["Contact Reduction (GlobalContactReducer)"]
        C["Contacts"]
    end

    M["Model"] --> CP
    S["State"] --> CP
    CP --> BP: "shape_transforms, shape_aabbs"
    BP --> NP: "potential_shape_pairs"
    NP --> CR: "raw_contact_data"
    CR --> C: "reduced_contacts"
    C --> Solvers: "contact_forces"
```
Sources: [newton/_src/sim/collide.py:40-50](), [newton/_src/geometry/broad_phase_nxn.py:1-15](), [newton/_src/geometry/broad_phase_sap.py:1-15](), [newton/_src/geometry/narrow_phase.py:33-50](), [newton/_src/geometry/contact_reduction_global.py:50-60]()

---

## Summary Table of Key Classes

| Term | Code Pointer | Description |
| :--- | :--- | :--- |
| **ModelBuilder** | [newton/_src/sim/builder.py:150-174]() | Helper for procedural scene construction. |
| **JointType** | [newton/_src/sim/enums.py:61-70]() | Enum for REVOLUTE, PRISMATIC, BALL, FREE, etc. |
| **BodyFlags** | [newton/_src/sim/enums.py:55-60]() | Bitmask for body properties (e.g., Kinematic, Static). |
| **ShapeFlags** | [newton/_src/geometry/flags.py:40-50]() | Bitmask for shape roles (COLLIDE_SHAPES, VISUAL, SITE). |
| **GeoType** | [newton/__init__.py:50-58]() | Enum for geometric primitive types (SPHERE, BOX, MESH, etc.). |
| **CollisionPipeline** | [newton/__init__.py:75-85]() | Orchestrates broad-phase and narrow-phase collision detection. |
| **NarrowPhase** | [newton/_src/geometry/narrow_phase.py:33-40]() | Computes detailed contact information for shape pairs. |
| **SolverVBD** | [newton/_src/solvers/vbd/solver_vbd.py:168-178]() | Implicit solver using Vertex Block Descent for particles and rigid bodies. |
| **SolverMuJoCo** | [newton/_src/solvers/mujoco/solver_mujoco.py:40-50]() | Interface to the MuJoCo Warp GPU backend. |
| **SchemaResolver** | [newton/_src/usd/schema_resolver.py:50-60]() | Maps USD schemas to Newton properties during import. |

Sources: [newton/_src/sim/builder.py:150-174](), [newton/_src/sim/enums.py:55-70](), [newton/_src/geometry/flags.py:40-50](), [newton/__init__.py:50-85](), [newton/_src/geometry/narrow_phase.py:33-40](), [newton/_src/solvers/vbd/solver_vbd.py:168-178](), [newton/_src/solvers/mujoco/solver_mujoco.py:40-50](), [newton/_src/usd/schema_resolver.py:50-60]()