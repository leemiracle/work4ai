<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Broad Phase and Convex Collision Algorithms · fetched 2026-11-12 -->

# Broad Phase and Convex Collision Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+body-pair-contact-reduction-6c1d2e8a.added.md
- changelog/+small-hull-refinement-4bc239d1.fixed.md
- changelog/+triangle-box-ground-contact-3c7b1e92.fixed.md
- changelog/+vbd-edge-contact-reciprocity-63bf19a2.fixed.md
- docs/concepts/collisions.rst
- docs/concepts/determinism.rst
- newton/_src/geometry/contact_reduction_body_pairs.py
- newton/_src/geometry/contact_reduction_global.py
- newton/_src/geometry/narrow_phase.py
- newton/_src/geometry/penetration.py
- newton/_src/geometry/tri_mesh_collision.py
- newton/_src/sim/contacts.py
- newton/_src/solvers/coupled/solver_coupled.py
- newton/_src/solvers/featherstone/solver_featherstone.py
- newton/tests/test_collision_cloth.py
- newton/tests/test_convex_refinement_regressions.py
- newton/tests/test_coupled_solver.py

</details>



## Purpose and Scope

This page documents Newton's collision detection pipeline, focusing on broad phase spatial partitioning algorithms (Sweep-and-Prune and All-Pairs) and narrow phase convex and primitive collision solvers. It covers support mapping infrastructure, the Gilbert-Johnson-Keerthi (GJK) distance algorithm, Minkowski Portal Refinement (MPR), analytical penetration refinement, multi-contact manifold generation, and primitive collision routines.

Sources: `[newton/_src/geometry/narrow_phase.py:1-4303]()`, `[newton/_src/geometry/penetration.py:1-450]()`

---

## Broad Phase Collision Detection

Newton implements two primary broad phase algorithms to generate potential overlapping shape pairs: **Sweep and Prune (SAP)** for $O(N \log N)$ scaling in large scenes, and **All-Pairs (NxN)** for $O(N^2)$ evaluation in compact domains.

### Sweep and Prune (SAP) Implementation

The SAP broad phase projects shape Axis-Aligned Bounding Boxes (AABBs) onto a coordinate axis and maintains sorted intervals to detect overlaps efficiently `[newton/_src/geometry/broad_phase_sap.py:4-11]()`.

*   `_sap_project_aabb`: Projects lower and upper AABB bounds along a normalized direction vector, incorporating per-shape effective gaps and projected linear displacements over the collision update interval `[newton/_src/geometry/broad_phase_sap.py:47-80]()`.
*   `_sap_project_kernel`: GPU kernel that computes world-space projections for all shapes across batched simulation worlds `[newton/_src/geometry/broad_phase_sap.py:161-195]()`.
*   `_create_tile_sort_kernel`: Utilizes Warp shared memory tile primitives (`wp.tile_load`, `wp.tile_sort`, `wp.tile_store`) to perform fast in-place segmented sorting of projection keys within thread blocks `[newton/_src/geometry/broad_phase_sap.py:116-158]()`.
*   `binary_search_segment`: Searches sorted intervals to update overlap lists in logarithmic time `[newton/_src/geometry/broad_phase_sap.py:84-114]()`.

### All-Pairs (NxN) Implementation

The All-Pairs broad phase evaluates lower-triangular index combinations within each simulation world `[newton/_src/geometry/broad_phase_nxn.py:4-11]()`.

*   `_nxn_broadphase_kernel`: Maps global thread IDs to world-local index pairs using binary search over cumulative lower-triangular counts (`_find_world_and_local_id`) and lower-triangular index mapping (`_get_lower_triangular_indices`) `[newton/_src/geometry/broad_phase_nxn.py:77-162]()`.
*   `_nxn_broadphase_precomputed_pairs`: Evaluates collision checks against explicitly pre-computed shape pairs (`nxn_shape_pair`) `[newton/_src/geometry/broad_phase_nxn.py:31-74]()`.

### Common Filtering Infrastructure

Both broad phase algorithms share filtering utilities located in `broad_phase_common.py`:
*   `check_aabb_overlap_moving`: Tests moving AABB overlap with velocity extension `[newton/_src/geometry/broad_phase_common.py:23-23]()`.
*   `is_shape_pair_same_body_filtered`: Filters out shape pairs attached to the same rigid body `[newton/_src/geometry/broad_phase_common.py:26-26]()`.
*   `is_shape_pair_immovable_filtered`: Filters static-static or kinematic-kinematic pairs `[newton/_src/geometry/broad_phase_common.py:25-25]()`.
*   `write_pair`: Atomically appends valid candidate pairs to global output buffers `[newton/_src/geometry/broad_phase_common.py:30-30]()`.

### Broad Phase Code Entity Flow

Title: Broad Phase Execution Mapping to Code Entities

```mermaid
graph TD
  ModelGeom["Model Geometry Data"] --> SAPKernel["_sap_project_kernel"]
  ModelGeom --> NXNKernel["_nxn_broadphase_kernel"]
  SAPKernel --> SortKernel["_create_tile_sort_kernel"]
  SortKernel --> BinSearch["binary_search_segment"]
  NXNKernel --> FindWorld["_find_world_and_local_id"]
  FindWorld --> TriIndices["_get_lower_triangular_indices"]
  BinSearch --> OverlapCheck["check_aabb_overlap_moving"]
  TriIndices --> OverlapCheck
  OverlapCheck --> Filter["is_shape_pair_same_body_filtered"]
  Filter --> WritePair["write_pair"]
  WritePair --> OutputBuffer["candidate_pair Buffer"]
```
Sources: `[newton/_src/geometry/broad_phase_sap.py:47-195]()`, `[newton/_src/geometry/broad_phase_nxn.py:31-193]()`, `[newton/_src/geometry/broad_phase_common.py:1-32]()`

---

## Support Functions and Primitive Shapes

Convex collision algorithms (GJK and MPR) rely on support mapping functions that compute the furthest point of a convex shape in a given direction `[newton/_src/geometry/support_function.py:4-13]()`.

### Shape Descriptors

*   `GenericShapeData`: A minimal struct describing primitive geometries (BOX, SPHERE, CAPSULE, ELLIPSOID, CYLINDER, CONE, PLANE, TRIANGLE, CONVEX_MESH) with fields `shape_type`, `scale`, `auxiliary`, `center`, and `shape_index` `[newton/_src/geometry/support_function.py:108-132]()`.
*   `SupportMapDataProvider` and `AcceleratedSupportMapDataProvider`: Provide model-owned support acceleration structures, including octahedral lookup tables (`support_lut`) and adjacency lists (`support_neighbors`) for fast $O(1)$ seed lookup and edge-walking on convex meshes `[newton/_src/geometry/support_function.py:69-84]()`.

### Directional Support and Acceleration

*   `_octahedral_support_seed`: Maps support directions onto an octahedral parameterization to seed fast vertex lookups `[newton/_src/geometry/support_function.py:145-159]()`.
*   `_support_map_convex_mesh`: Performs accelerated edge-walking over mesh topology to locate precise support vertices `[newton/_src/geometry/support_function.py:162-183]()`.

Sources: `[newton/_src/geometry/support_function.py:1-183]()`

---

## Convex Collision Solvers: GJK, MPR, and Penetration Refinement

Newton uses a fused MPR and GJK collision approach (`collision_convex.py`) combined with dedicated analytical penetration routines (`penetration.py`) to handle both separating and penetrating convex pairs robustly `[newton/_src/geometry/collision_convex.py:4-14]()`, `[newton/_src/geometry/penetration.py:4-10]()`.

### GJK Simplex Solver

The Gilbert-Johnson-Keerthi algorithm computes the minimum distance between separated convex shapes by building a simplex (1-4 vertices) within the Minkowski difference $A - B$ `[newton/_src/geometry/simplex_solver.py:9-31]()`.

*   **Storage Convention (`Mat83f`)**: Simplex vertices are stored in an `(8, 3)` matrix where each vertex occupies two consecutive `vec3` slots: `v[2*i]` stores $B$ (point on shape B) and `v[2*i + 1]` stores $BtoA$ (vector $A - B$) `[newton/_src/geometry/simplex_solver.py:58-68]()`.
*   `closest_segment` / `closest_triangle`: Computes barycentric coordinates and projection sub-algorithms with degeneracy guards to locate the closest point on simplex edges and faces `[newton/_src/geometry/simplex_solver.py:102-186]()`.

### Minkowski Portal Refinement (MPR)

MPR computes penetration depth and witness points for overlapping shapes directly, eliminating the need for an expensive Expanding Polytope Algorithm (EPA) pass `[newton/_src/geometry/mpr.py:14-32]()`.

*   `create_support_map_function`: Builds Minkowski support mapping and geometric center functions `[newton/_src/geometry/mpr.py:59-160]()`.
*   `create_solve_mpr`: Factory function generating portal construction and refinement routines `[newton/_src/geometry/mpr.py:163-186]()`.

### Analytical Penetration and Refinement

For box-box, box-triangle, and box-hull combinations, `penetration.py` provides closed-form separating axis theorem (SAT) scans and certificate-based normal optimization:
*   `box_polyhedron_pair`: Identifies pairs requiring minimum-depth certificates `[newton/_src/geometry/penetration.py:28-41]()`.
*   `_box_box_depth`: Evaluates 15 candidate axes (face normals and edge cross products) to return the minimum penetration depth and direction for box pairs `[newton/_src/geometry/penetration.py:105-134]()`.
*   `_box_hull_partial`: Scans extreme vertex projections and hull facets in parallel across GPU threads to restore throughput for small convex hulls `[newton/_src/geometry/penetration.py:163-178]()`, `[changelog/+small-hull-refinement-4bc239d1.fixed.md:1]()`.

### Narrow Phase Code Entity Flow

Title: Narrow Phase Convex and Primitive Pipeline Mapping to Code Entities

```mermaid
graph TD
  PairData["ConvexPairQueryData"] --> Triage{"box_polyhedron_pair?"}
  Triage -->|Yes| BoxPenetration["_box_box_depth / _box_hull_partial"]
  Triage -->|No| MPR["create_solve_mpr"]
  MPR --> Overlap{"Shapes Overlapping?"}
  Overlap -->|Yes| PenetrationResult["Extract Depth & Normal"]
  Overlap -->|No| GJK["solve_gjk"]
  GJK --> DistanceResult["Extract Witness & Distance"]
  BoxPenetration --> Manifold["create_build_manifold"]
  PenetrationResult --> Manifold
  DistanceResult --> Manifold
  Manifold --> Writer["ContactWriterData"]
```
Sources: `[newton/_src/geometry/narrow_phase.py:142-186]()`, `[newton/_src/geometry/penetration.py:28-178]()`, `[newton/_src/geometry/mpr.py:1-186]()`, `[changelog/+small-hull-refinement-4bc239d1.fixed.md:1]()`

---

## Multicontact Manifold Generation

When convex shapes collide, generating multiple contact points is crucial for numerical stability in stacking and rolling simulations.

*   `multicontact.py` implements polygon clipping and manifold construction algorithms translated from Jitter Physics 2 `[newton/_src/geometry/multicontact.py:4-15]()`.
*   `signed_area`: Computes twice the signed area of triangle projections to test point-in-polygon orientations robustly `[newton/_src/geometry/multicontact.py:63-84]()`.
*   `ray_plane_intersection`: Computes ray-plane intersections for contact clipping `[newton/_src/geometry/multicontact.py:88-115]()`.
*   `IncrementalPlaneTracker`: Tracks the largest area quadrilateral or triangle across incoming contact points to define stable contact manifolds `[newton/_src/geometry/multicontact.py:134-164]()`.

Sources: `[newton/_src/geometry/multicontact.py:1-164]()`

---

## Primitive Collision Routines

For standard analytical primitives, Newton provides dedicated, highly optimized closed-form collision routines in `collision_primitive.py` `[newton/_src/geometry/collision_primitive.py:14-25]()`.

| Routine Function | Description | Return Signature |
| :--- | :--- | :--- |
| `collide_plane_sphere` | Half-space plane vs. sphere collision | `tuple[float, wp.vec3]` |
| `collide_sphere_sphere` | Sphere vs. sphere analytical distance and normal | `tuple[float, wp.vec3, wp.vec3]` |
| `collide_sphere_capsule` | Sphere vs. capsule segment distance calculation | `tuple[float, wp.vec3, wp.vec3]` |
| `collide_capsule_capsule` | Segment-segment closest points for capsules | `tuple[wp.vec2, wp.types.matrix((2, 3), wp.float32), wp.vec3]` |

Conventions:
*   **Normal**: Points from the first geometry into the second geometry (unit length) `[newton/_src/geometry/collision_primitive.py:17-17]`.
*   **Position**: Midpoint between the two contacting surfaces `[newton/_src/geometry/collision_primitive.py:18-18]`.
*   **Distance**: Negative for penetration, positive for separation, zero for touching `[newton/_src/geometry/collision_primitive.py:19-19]`.

Sources: `[newton/_src/geometry/collision_primitive.py:1-201]()`

---

