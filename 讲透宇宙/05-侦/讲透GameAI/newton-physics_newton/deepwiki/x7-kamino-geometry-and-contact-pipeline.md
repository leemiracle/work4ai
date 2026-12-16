<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Kamino Geometry and Contact Pipeline · fetched 2026-11-12 -->

# Kamino Geometry and Contact Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+contact-normal-bins-7b1e9c42.fixed.md
- changelog/+newton-logging-diagnostics-4c8e1d27.changed.md
- newton/_src/geometry/contact_reduction.py
- newton/_src/solvers/kamino/_src/__init__.py
- newton/_src/solvers/kamino/_src/core/materials.py
- newton/_src/solvers/kamino/_src/geometry/contacts.py
- newton/_src/solvers/kamino/_src/kinematics/limits.py
- newton/_src/solvers/kamino/_src/linalg/core.py
- newton/_src/solvers/kamino/_src/solver_kamino_impl.py
- newton/_src/solvers/kamino/_src/solvers/fk/solver.py
- newton/_src/solvers/kamino/_src/solvers/lox/seed.py
- newton/_src/solvers/kamino/_src/utils/__init__.py
- newton/tests/kamino/test_kamino_geometry_margin_gap.py
- newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py
- newton/tests/test_contact_reduction.py

</details>



## Purpose and Scope

This page documents Kamino's (`SolverKamino`) unified geometry representation, primitive narrowphase, contact detection pipelines, margin and gap semantics, contact reduction algorithms, material property mixing, and its specialized test suite. Kamino provides two primary collision pipelines: an optimized primitive pipeline (`CollisionPipelinePrimitive`) and a unified GJK/MPR pipeline (`CollisionPipelineUnifiedKamino`) that supports meshes, heightfields, and signed distance fields (SDFs).

---

## 1. Unified Geometry Representation (`GeometriesModel` & `GeometriesData`)

Kamino represents geometry entities using a Structure-of-Arrays (SoA) layout optimized for GPU execution via Warp. Time-invariant geometry metadata is stored in `GeometriesModel`, while time-varying world poses are tracked in `GeometriesData`.

### Geometry Model and Data Containers

*   `GeometriesModel` [newton/_src/solvers/kamino/_src/core/geometry.py:41-212]() maintains host-side counts (`num_geoms`, `num_collidable`, `num_collidable_pairs`) and device arrays for identifiers (`wid`, `gid`, `bid`), shape types (`type`), flags (`flags`), pointers to raw geometry data (`ptr`), shape parameters (`params`), body-relative offsets (`offset`), collision groups (`group`), detection gaps (`gap`), shape margins (`margin`), and collidable/excluded pairs.
*   `GeometriesData` [newton/_src/solvers/kamino/_src/core/geometry.py:214-231]() stores the current world-space poses (`pose`) of all geometry entities.

Diagram: Unified Geometry Data Architecture (Code Entity Mapping)
```mermaid
graph TD
    ModelKamino["ModelKamino"] --> GeometriesModel["GeometriesModel"]
    GeometriesModel -->|"(num_geoms,)"| WidArr["wid: wp.array[wp.int32]"]
    GeometriesModel -->|"(num_geoms,)"| BidArr["bid: wp.array[wp.int32]"]
    GeometriesModel -->|"(num_geoms,)"| TypeArr["type: wp.array[wp.int32]"]
    GeometriesModel -->|"(num_collidable_pairs,)"| PairsArr["collidable_pairs: wp.array[wp.vec2i]"]
    
    DataKamino["DataKamino"] --> GeometriesData["GeometriesData"]
    GeometriesData -->|"(num_geoms,)"| PoseArr["pose: wp.array[wp.transformf]"]

    style ModelKamino fill:none,stroke:#333,stroke-width:2px
    style GeometriesModel fill:none,stroke:#333,stroke-width:2px
    style DataKamino fill:none,stroke:#333,stroke-width:2px
    style GeometriesData fill:none,stroke:#333,stroke-width:2px
```
Sources: [newton/_src/solvers/kamino/_src/core/geometry.py:41-231]()

---

## 2. Collision Detection Pipelines (`CollisionDetector`)

Kamino exposes a unified collision detection manager, `CollisionDetector` [newton/_src/solvers/kamino/_src/geometry/detector.py:47](), which supports two operational pipelines through `CollisionPipelineType`:

1.  **`PRIMITIVE`** (`CollisionPipelineType.PRIMITIVE`): Uses an explicit broad-phase over pre-computed collision shape pairs combined with Newton's specialized primitive narrowphase colliders [newton/_src/solvers/kamino/_src/geometry/primitive/pipeline.py:38]().
2.  **`UNIFIED`** (`CollisionPipelineType.UNIFIED`): Wraps Newton's unified collision detection infrastructure [newton/_src/solvers/kamino/_src/geometry/unified.py]() supporting `NXN`, `SAP`, or `EXPLICIT` broad-phase modes and GJK/MPR narrowphase for complex geometries, meshes, and heightfields [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21]().

Diagram: Collision Pipeline Architecture (Code Entity Mapping)
```mermaid
graph TD
    CollisionDetector["CollisionDetector"] -->|Config: pipeline='primitive'| CollisionPipelinePrimitive["CollisionPipelinePrimitive"]
    CollisionDetector -->|Config: pipeline='unified'| CollisionPipelineUnifiedKamino["CollisionPipelineUnifiedKamino"]
    
    CollisionPipelinePrimitive -->|Broadphase| primitive_broadphase_explicit["primitive_broadphase_explicit"]
    CollisionPipelinePrimitive -->|Narrowphase| primitive_narrowphase["primitive_narrowphase"]
    
    CollisionPipelineUnifiedKamino -->|Broadphase| BroadPhaseSAP["BroadPhaseSAP / NXN / Explicit"]
    CollisionPipelineUnifiedKamino -->|Narrowphase| NarrowPhase["NarrowPhase (GJK/MPR)"]
    NarrowPhase -->|Custom Writer| _write_contact_unified_kamino["_write_contact_unified_kamino"]

    style CollisionDetector fill:none,stroke:#333,stroke-width:2px
    style CollisionPipelinePrimitive fill:none,stroke:#333,stroke-width:2px
    style CollisionPipelineUnifiedKamino fill:none,stroke:#333,stroke-width:2px
    style _write_contact_unified_kamino fill:none,stroke:#333,stroke-width:2px
```
Sources: [newton/_src/solvers/kamino/_src/geometry/detector.py:64-80](), [newton/_src/solvers/kamino/_src/geometry/primitive/pipeline.py:38-44](), [newton/_src/solvers/kamino/_src/geometry/unified.py:53-178](), [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21]()

---

## 3. Margin, Gap, and Narrowphase Semantics

Kamino strictly separates **margin** (rest offset) from **gap** (detection threshold):
*   **Margin**: A per-shape surface offset (pairwise additive: $\text{margin}_A + \text{margin}_B$) that defines the resting separation distance between shapes [newton/tests/kamino/test_kamino_geometry_margin_gap.py:5-11]().
*   **Gap**: An additional detection distance on top of margin. Contacts are generated when the surface distance is within $\text{margin} + \text{gap}$, but the physical resting position is controlled solely by the margin [newton/tests/kamino/test_kamino_geometry_margin_gap.py:5-11]().

Sources: [newton/tests/kamino/test_kamino_geometry_margin_gap.py:5-11]()

---

## 4. Contact Representation, Modes, and Reduction (`ContactsKamino`)

Discrete contacts are managed by `ContactsKamino` and stored via the Structure-of-Arrays container `ContactsKaminoData` [newton/_src/solvers/kamino/_src/geometry/contacts.py:193]().

### Contact Constants and Configurations

*   `DEFAULT_WORLD_MAX_CONTACTS`: `128` (maximum contacts per world) [newton/_src/solvers/kamino/_src/geometry/contacts.py:78]().
*   `DEFAULT_GEOM_PAIR_MAX_CONTACTS`: `12` (maximum contacts per geometry pair) [newton/_src/solvers/kamino/_src/geometry/contacts.py:85]().
*   `DEFAULT_TRIANGLE_MAX_PAIRS`: `1_000_000` (maximum mesh triangle pairs) [newton/_src/solvers/kamino/_src/geometry/contacts.py:93]().
*   `DEFAULT_GEOM_PAIR_CONTACT_GAP`: `1e-5` meters [newton/_src/solvers/kamino/_src/geometry/contacts.py:100]().
*   `MAX_CONTACTS_PER_PAIR`: `255` (hard architectural limit for contact reduction slots) [newton/_src/geometry/contact_reduction.py:84-86]().

### Contact Modes

The `ContactMode` enumeration defines discrete contact states used by solvers [newton/_src/solvers/kamino/_src/geometry/contacts.py:121]():

| Enum Member | Value | Description |
| :--- | :---: | :--- |
| `INACTIVE` | `-1` | Contact is separated (inactive). |
| `OPENING` | `0` | Contact was previously closed and is now separating. |
| `STICKING` | `1` | Contact is persisting without relative tangential motion. |
| `SLIDING` | `2` | Contact is persisting with relative tangential motion. |

`ContactMode.make_compute_mode_func` generates Warp device functions to evaluate contact modes dynamically from local contact velocities [newton/_src/solvers/kamino/_src/geometry/contacts.py:155-190]().

### Contact Reduction Strategy

When complex meshes and polyhedra collide, contact reduction selects a representative subset (up to `MAX_CONTACTS_PER_PAIR`) using three complementary strategies [newton/_src/geometry/contact_reduction.py:24-49]():
1.  **Spatial Extreme Slots**: Finds extreme contacts in evenly-spaced 2D scan directions on each normal bin's face plane (`NUM_NORMAL_BINS` $\times$ `NUM_SPATIAL_DIRECTIONS`) [newton/_src/geometry/contact_reduction.py:31-36]().
2.  **Per-Bin Max-Depth Slots**: Tracks the deepest contact unconditionally for each normal bin (`NUM_NORMAL_BINS` $\times 1$) [newton/_src/geometry/contact_reduction.py:37-41]().
3.  **Voxel-Based Depth Slots**: Divides the mesh into a virtual voxel grid where each voxel tracks its deepest contact (`NUM_VOXEL_DEPTH_SLOTS`) [newton/_src/geometry/contact_reduction.py:42-49]().

Sources: [newton/_src/solvers/kamino/_src/geometry/contacts.py:78-190](), [newton/_src/geometry/contact_reduction.py:24-86]()

---

## 5. Material Properties and Mixing (`MaterialManager`)

Material properties for friction and restitution are managed by `MaterialManager` and represented through descriptors and pairwise configuration containers.

*   `MaterialDescriptor`: Holds extrinsic properties (`restitution`, `static_friction`, `dynamic_friction`) for individual registered materials [newton/_src/solvers/kamino/_src/core/materials.py:117-191]().
*   `MaterialPairProperties`: Explicitly defines interaction properties between material pairs [newton/_src/solvers/kamino/_src/core/materials.py:195]().
*   `MaterialMixMode` [newton/_src/solvers/kamino/_src/core/materials.py:73-95]() defines heuristic combining rules when pair properties are derived from individual materials:
    *   `AVERAGE` (`0`)
    *   `MULTIPLY` (`1`)
    *   `MAX` (`2`)
    *   `MIN` (`3`)
    *   `GEOMETRIC_AVERAGE` (`4`): Computes $\sqrt{a \times b}$.

Sources: [newton/_src/solvers/kamino/_src/core/materials.py:73-191]()

---

## 6. Geometry and Contact Test Suite

Kamino includes a dedicated test suite verifying collision pipelines, narrowphase solvers, contact counts, margins, gaps, and mesh/heightfield ingestion.

*   `test_kamino_geometry_unified.py` [newton/tests/kamino/test_kamino_geometry_unified.py:1-191]() exercises `CollisionPipelineUnifiedKamino` using all broad-phase backends against expected contact dictionaries.
*   `test_kamino_geometry_mesh_heightfield.py`: Validates mesh and heightfield collision support and solver integration via `ModelKamino.from_newton()` [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21]().
*   `test_kamino_geometry_margin_gap.py`: Verifies margin and gap semantics in the primitive narrowphase pipeline [newton/tests/kamino/test_kamino_geometry_margin_gap.py:4-11]().

Sources: [newton/tests/kamino/test_kamino_geometry_unified.py:1-191](), [newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py:4-21](), [newton/tests/kamino/test_kamino_geometry_margin_gap.py:4-11]()

---

