<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Contact Reduction and Matching · fetched 2026-11-12 -->

# Contact Routing and Matching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+contact-normal-bins-7b1e9c42.fixed.md
- newton/_src/geometry/contact_reduction.py
- newton/tests/kamino/test_kamino_geometry_mesh_heightfield.py
- newton/tests/test_contact_matching.py
- newton/tests/test_contact_reduction.py
- newton/tests/test_contact_reduction_body_pairs.py

</details>



This page documents Newton's collision post-processing systems: contact sorting (`[newton/_src/geometry/contact_sort.py]()`), global, body-pair, and hydroelastic contact reduction (`[newton/_src/geometry/contact_reduction.py]()`, `[newton/_src/geometry/contact_reduction_global.py]()`, `[newton/_src/geometry/contact_reduction_body_pairs.py]()`), contact matching with provenance (`[newton/_src/geometry/contact_match.py]()`), and the core `Contacts` data structure (`[newton/_src/sim/contacts.py:118-184]()`). These components distill large raw contact candidate sets from narrowphase, SDF, and hydroelastic queries into a stable, fixed-capacity set of constraint rows consumed by physics solvers.

Sources: `[newton/_src/geometry/contact_sort.py]()`, `[newton/_src/geometry/contact_reduction.py]()`, `[newton/_src/geometry/contact_reduction_global.py]()`, `[newton/_src/geometry/contact_reduction_body_pairs.py]`, `[newton/_src/geometry/contact_match.py]()`, `[newton/_src/sim/contacts.py:118-184]()`

---

## 1. Contact Sorting and Key Generation

Raw contact candidates generated across broadphase and narrowphase passes are unsorted and may exceed solver capacity. To ensure deterministic constraint processing and prioritize deepest or most stable contacts, Newton uses `ContactSorter` (`[newton/_src/geometry/contact_sort.py]()`) combined with bit-packed sort keys (`[newton/_src/geometry/contact_data.py:17-24]()`).

Sort keys pack shape indices, sub-keys, and flags into a 64-bit integer (`wp.int64`) via `make_contact_sort_key_with_bits` (`[newton/_src/geometry/contact_data.py:22-178]()`). This enables parallel radix sorting of contact buffers on the GPU prior to reduction and export, guaranteeing identical relative ordering across frames for stable scenes (`[newton/tests/test_contact_matching.py:99-127]()`).

```mermaid
flowchart TD
    Raw["RawContactCandidates"] --> Pack["make_contact_sort_key_with_bits\n(newton/_src/geometry/contact_data.py)"]
    Pack --> Sort["ContactSorter\n(newton/_src/geometry/contact_sort.py)"]
    Sort --> Reducer["ContactReductionStage\n(Global / BodyPair / Hydroelastic)"]
    
    subgraph CodeSpace ["Code Entity Space"]
      Pack
      Sort
      Reducer
    end

    Sources: newton/_src/geometry/contact_data.py, newton/_src/geometry/contact_sort.py, newton/tests/test_contact_matching.py
```

Sources: `[newton/_src/geometry/contact_data.py]`, `[newton/_src/geometry/contact_sort.py]`, `[newton/tests/test_contact_matching.py]`

---

## 2. Global, Body-Pair, and Hydroelastic Contact Reduction

Mesh-mesh SDF collisions, multi-shape compound colliders (such as multi-cylinder robot feet), and hydroelastic pressure field sampling generate thousands of raw candidate contacts per shape or body pair. Newton employs a multi-strategy reduction pipeline to prune redundant points while preserving contact patch geometry (stability against rolling and torsion).

### Reduction Strategies
As detailed in `[newton/_src/geometry/contact_reduction_global.py:4-51]()` and `[newton/_src/geometry/contact_reduction.py]()`, reduction operates across three distinct slot classes per normal bin (polyhedron face configured via `NORMAL_BINNING_POLYHEDRON`, default `icosahedron` with 20 bins `[newton/_src/geometry/contact_reduction.py:74-97]()`):
1. **Spatial Extreme Slots** (`NUM_SPATIAL_DIRECTIONS` per normal bin): Finds extreme points along evenly-spaced 2D scan directions on each face plane to capture support polygon boundaries (`[newton/_src/geometry/contact_reduction.py:30-41]()`). Gated by penetration depth thresholds (`[newton/_src/geometry/contact_reduction_global.py:97]()`).
2. **Per-Bin Max-Depth Slots** (1 per normal bin): Tracks the deepest contact unconditionally per normal bin, preventing deeply penetrating contacts from being dropped (`[newton/_src/geometry/contact_reduction.py:38-42]()`).
3. **Voxel-Based Depth Slots** (`NUM_VOXEL_DEPTH_SLOTS` total per pair): Independently tracks deepest contacts in a virtual voxel grid across the shape region (`[newton/_src/geometry/contact_reduction.py:43-49]()`).

### Reducer Modules
- **`GlobalContactReducer`** (`[newton/_src/geometry/contact_reduction_global.py:54]()`): Uses a GPU hashtable-based tracking system keyed on `(shape_a, shape_b, bin_id)` to manage contacts globally across the GPU without block-level synchronization constraints.
- **`BodyPairReduction`** (`[newton/_src/geometry/contact_reduction_body_pairs.py:31]()`): Prunes multi-shape body pairs (e.g. feet with multiple primitive colliders generating redundant candidate points) down to representative patch supports (`[newton/tests/test_contact_reduction_body_pairs.py:4-21]()`).
- **`HydroelasticContactReduction`** (`[newton/_src/geometry/contact_reduction_hydroelastic.py:56]()`): Specifically tailored for hydroelastic contact patches extracted via Marching Cubes (`[newton/_src/geometry/sdf_hydroelastic.py]()`), using `HydroelasticReductionConfig` (`[newton/_src/geometry/contact_reduction_hydroelastic.py:57]()`) to bin pressure contributions and export stable manifold points.

```mermaid
flowchart LR
    Candidates["RawCandidatesAndVoxels"] --> GlobalRed["GlobalContactReducer\n(newton/_src/geometry/contact_reduction_global.py)"]
    Candidates --> BodyRed["BodyPairReduction\n(newton/_src/geometry/contact_reduction_body_pairs.py)"]
    Candidates --> HydroRed["HydroelasticContactReduction\n(newton/_src/geometry/contact_reduction_hydroelastic.py)"]
    GlobalRed --> Export["ExportReducedContacts\n(export_reduced_contacts_kernel)"]
    BodyRed --> Export
    HydroRed --> Export
    Export --> Final["ReducedContactsBuffer"]

    subgraph CodeSpace ["Code Entity Space"]
      GlobalRed
      BodyRed
      HydroRed
    end

    Sources: newton/_src/geometry/contact_reduction_global.py, newton/_src/geometry/contact_reduction_body_pairs.py, newton/_src/geometry/contact_reduction_hydroelastic.py, newton/_src/geometry/sdf_hydroelastic.py
```

Sources: `[newton/_src/geometry/contact_reduction.py]`, `[newton/_src/geometry/contact_reduction_global.py]`, `[newton/_src/geometry/contact_reduction_body_pairs.py]`, `[newton/_src/geometry/contact_reduction_hydroelastic.py]`, `[newton/_src/geometry/sdf_hydroelastic.py]`, `[newton/tests/test_contact_reduction.py]`, `[newton/tests/test_contact_reduction_body_pairs.py]`

---

## 3. Contact Matching with Provenance

To maintain temporal coherence across simulation substeps (essential for warm-starting friction, Baumgarte stabilization, and constraint solvers), Newton implements contact matching via `ContactMatcher` (`[newton/_src/geometry/contact_match.py:14]()`).

Contact matching tracks contact provenance by associating contacts generated in the current substep with persistent contact IDs or previous-frame slot indices (`[newton/tests/test_contact_matching.py:82-127]()`). When contact matching is enabled (`contact_matching="latest"` or `True` in `CollisionPipeline`, `[newton/tests/test_contact_matching.py:71]()`), the matcher compares body-local surface coordinates and normal alignments to preserve Lagrange multiplier states across collision updates, returning `MATCH_NOT_FOUND` for newly created contacts (`[newton/tests/test_contact_matching.py:82-96]()`) and index mappings for persistent contacts (`[newton/tests/test_contact_matching.py:99-127]()`).

Sources: `[newton/_src/geometry/contact_match.py]`, `[newton/tests/test_contact_matching.py]`

---

## 4. The Contacts Data Structure

The `Contacts` class (`[newton/_src/sim/contacts.py:118-184]()`) manages GPU memory buffers for both rigid and soft body collisions. It acts as the primary data exchange bridge between the `CollisionPipeline` (`[newton/_src/sim/collide.py:44]()`) and physics solvers.

### Key Buffers and Configuration
- **Capacities**: `rigid_contact_max` and `soft_contact_max` define maximum allocation limits (`[newton/_src/sim/contacts.py:165-166]()`).
- **Kinematic Data**: Stores shape indices (`out_shape0`, `out_shape1`), world-space contact points (`out_point0`, `out_point1`), local surface offsets (`out_offset0`, `out_offset1`), and unit contact normals (`out_normal`) (`[newton/_src/sim/collide.py:108-115]()`).
- **Per-Contact Properties**: Optional arrays for custom contact stiffness (`out_stiffness`), damping (`out_damping`), and friction scaling (`out_friction`) (`[newton/_src/sim/collide.py:121-123]()`).
- **Extended Attributes**: Supports optional solver-produced attributes such as contact force history and matching indices (`EXTENDED_ATTRIBUTES`, `[newton/_src/sim/contacts.py:132]()`).

```mermaid
classDiagram
    class Contacts {
        +int rigid_contact_max
        +int soft_contact_max
        +wp.array out_shape0
        +wp.array out_shape1
        +wp.array out_point0
        +wp.array out_point1
        +wp.array out_normal
        +wp.array out_margin0
        +wp.array out_margin1
        +wp.array out_stiffness
        +wp.array out_damping
        +wp.array out_friction
        +validate_extended_attributes()
    }
    class CollisionPipeline {
        +contacts() Contacts
    }
    class Model {
        <<simulation model>>
    }
    CollisionPipeline --> Contacts : "allocates & populates"
    CollisionPipeline --> Model : "queries geometry"

    Sources: newton/_src/sim/contacts.py, newton/_src/sim/collide.py
```

Sources: `[newton/_src/sim/contacts.py]`, `[newton/_src/sim/collide.py]`

---

