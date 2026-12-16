<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · extra page Collision Detection · fetched 2026-11-19 -->

# Collision Detection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/solvers/rigid/collider/box_contact.py](genesis/engine/solvers/rigid/collider/box_contact.py)
- [genesis/engine/solvers/rigid/collider/collider.py](genesis/engine/solvers/rigid/collider/collider.py)
- [genesis/engine/solvers/rigid/collider/constants.py](genesis/engine/solvers/rigid/collider/constants.py)
- [genesis/engine/solvers/rigid/collider/contact.py](genesis/engine/solvers/rigid/collider/contact.py)
- [genesis/engine/solvers/rigid/collider/diff_gjk.py](genesis/engine/solvers/rigid/collider/diff_gjk.py)
- [genesis/engine/solvers/rigid/collider/epa.py](genesis/engine/solvers/rigid/collider/epa.py)
- [genesis/engine/solvers/rigid/collider/gjk.py](genesis/engine/solvers/rigid/collider/gjk.py)
- [genesis/engine/solvers/rigid/collider/gjk_support.py](genesis/engine/solvers/rigid/collider/gjk_support.py)
- [genesis/engine/solvers/rigid/collider/mpr.py](genesis/engine/solvers/rigid/collider/mpr.py)
- [genesis/engine/solvers/rigid/collider/multi_contact.py](genesis/engine/solvers/rigid/collider/multi_contact.py)
- [genesis/engine/solvers/rigid/collider/narrowphase.py](genesis/engine/solvers/rigid/collider/narrowphase.py)
- [genesis/engine/solvers/rigid/collider/support_field.py](genesis/engine/solvers/rigid/collider/support_field.py)
- [tests/rigid/test_collision.py](tests/rigid/test_collision.py)
- [tests/rigid/test_collision_nonconvex.py](tests/rigid/test_collision_nonconvex.py)
- [tests/rigid/test_dynamics.py](tests/rigid/test_dynamics.py)
- [tests/rigid/test_friction.py](tests/rigid/test_friction.py)
- [tests/rigid/test_narrowphase.py](tests/rigid/test_narrowphase.py)

</details>



The collision detection system in Genesis provides a high-performance, multi-stage pipeline designed for rigid body simulation. It supports traditional discrete collision detection, non-convex mesh-to-mesh contact via Signed Distance Fields (SDF), analytical primitives, and differentiable collision for gradient-based optimization. The system is implemented within the `Collider` class (`[genesis/engine/solvers/rigid/collider/collider.py:69-142]()`) and utilizes the Quadrants backend for GPU-accelerated parallel execution.

## Collision Pipeline Overview

The collision pipeline follows a broadphase-to-narrowphase architecture integrated directly into the `RigidSolver` execution loop:

1. **Broadphase**: Identifies potential colliding geometry pairs using Axis-Aligned Bounding Boxes (AABB) and filters based on collision masks, weld constraints, and hibernation status (`[genesis/engine/solvers/rigid/collider/broadphase.py](), [genesis/engine/solvers/rigid/collider/collider.py:82-101]()`).
2. **Narrowphase**: Performs precise geometric intersection tests, computing penetration depth, contact normals, and contact points using algorithms such as GJK, EPA, MPR, or SDF (`[genesis/engine/solvers/rigid/collider/narrowphase.py](), [genesis/engine/solvers/rigid/collider/gjk.py](), [genesis/engine/solvers/rigid/collider/mpr.py]()`).
3. **Multi-contact Generation**: Emits multiple contact points per pair to construct stable contact patches for complex and non-convex geometries (`[genesis/engine/solvers/rigid/collider/multi_contact.py]()`).
4. **Contact Management & Refinement**: Prunes, sorts, and applies analytical smooth refinement to contact positions to eliminate positional biases before passing data to the constraint solver (`[genesis/engine/solvers/rigid/collider/contact.py]()`).

### System Architecture: Code Entity Mapping

The following diagram bridges natural language subsystem concepts to their exact code entities within the codebase.

**Collision System Architecture Mapping**
```mermaid
graph TD
    Collider["Collider"] --> SDFComp["SDF"]
    Collider --> MPRComp["MPR"]
    Collider --> GJKComp["GJK"]
    Collider --> SupportFieldComp["SupportField"]
    Collider --> BroadphaseFunc["func_broad_phase"]
    BroadphaseFunc --> NarrowphaseFunc["func_narrow_phase_convex_vs_convex"]
    NarrowphaseFunc --> EPAFunc["func_epa"]
    NarrowphaseFunc --> MultiContactFunc["func_multi_contact"]
    MultiContactFunc --> ContactState["ColliderState"]

    Sources["Sources: [genesis/engine/solvers/rigid/collider/collider.py:69-110](), [genesis/engine/solvers/rigid/collider/gjk.py:24-112]()"]
```
Sources: [genesis/engine/solvers/rigid/collider/collider.py:69-110](), [genesis/engine/solvers/rigid/collider/gjk.py:24-112]()

---

## Broadphase & Pair Filtering

The broadphase stage reduces computational overhead by pruning non-intersecting geometry pairs before expensive narrowphase evaluations.

* **Static Configuration**: The `_init_static_config` method within `Collider` identifies whether to use GJK or MPR based on solver options and MuJoCo compatibility requirements (`[genesis/engine/solvers/rigid/collider/collider.py:161-170]()`).
* **Split Narrowphase**: Depending on hardware backends and gradient requirements, `Collider` configures split narrowphase execution across GPU thread cores (`[genesis/engine/solvers/rigid/collider/collider.py:92-109]()`).
* **Pair Filtering**: The system verifies link pair validity via collision masks and exclusion rules before scheduling narrowphase kernels.

Sources: [genesis/engine/solvers/rigid/collider/collider.py:82-110](), [genesis/engine/solvers/rigid/collider/broadphase.py]()

---

## Narrowphase Algorithms

Narrowphase dispatch is governed by geometry types and differentiation flags (`[genesis/engine/solvers/rigid/collider/narrowphase.py]()`).

### GJK & EPA
The **Gilbert-Johnson-Keerthi (GJK)** algorithm checks overlap between convex shapes (`[genesis/engine/solvers/rigid/collider/gjk.py:24-68]()`). When an intersection is confirmed (`GJK_RETURN_CODE.INTERSECT`), the **Expanding Polytope Algorithm (EPA)** computes penetration depth and contact normals (`[genesis/engine/solvers/rigid/collider/epa.py]()`). Configuration parameters such as `max_contacts_per_pair` and `tolerance` are managed inside `GJK` (`[genesis/engine/solvers/rigid/collider/gjk.py:71-104]()`).

### MPR (Minkowski Portal Refinement)
**MPR** serves as an alternative robust convex collision solver using portal refinement (`[genesis/engine/solvers/rigid/collider/mpr.py:11-26]()`). It dispatches extreme support queries via `support_driver` (`[genesis/engine/solvers/rigid/collider/mpr.py:168-183]()`) to handle primitives and convex meshes efficiently.

### SDF-based Detection
For non-convex geometry and terrains, Genesis utilizes Signed Distance Fields (`[genesis/utils/sdf.py]()`):
* **Sphere-vs-SDF**: `func_contact_sphere_sdf` queries the grid SDF at the sphere center (`[genesis/engine/solvers/rigid/collider/narrowphase.py:32-66]()`).
* **Polytope-vs-SDF**: `func_add_polytope_vertex_contacts_sdf` scans mesh vertices against the target SDF, preserving the deepest spatially diverse points (`[genesis/engine/solvers/rigid/collider/narrowphase.py:70-146]()`).

### Specialized Primitives
Analytical paths bypass iterative overhead for standard geometric combinations:
* **Sphere/Box/Plane/Capsule**: Handled via dedicated routines in `box_contact.py`, `capsule_contact.py`, and analytical support functions.

**Narrowphase Dispatch and Function Mapping**
```mermaid
flowchart TD
    PairInput["CollisionPair"] --> TypeCheck{GeomType}
    TypeCheck -->|SphereSDF| SphereSDF["func_contact_sphere_sdf"]
    TypeCheck -->|PolytopeSDF| PolySDF["func_add_polytope_vertex_contacts_sdf"]
    TypeCheck -->|ConvexConvex| GJKMPRSelect{Algorithm}
    GJKMPRSelect -->|GJK| GJKExec["func_gjk / func_epa"]
    GJKMPRSelect -->|MPR| MPRExec["mpr_portal_dir"]
    SphereSDF --> SmoothRef["func_apply_smooth_refinement"]
    PolySDF --> SmoothRef
    GJKExec --> SmoothRef
    MPRExec --> SmoothRef
    SmoothRef --> StateStore["ColliderState"]

    Sources["Sources: [genesis/engine/solvers/rigid/collider/narrowphase.py:32-146](), [genesis/engine/solvers/rigid/collider/contact.py:93-132]()"]
```
Sources: [genesis/engine/solvers/rigid/collider/narrowphase.py:32-146](), [genesis/engine/solvers/rigid/collider/contact.py:93-132]()

---

## Multi-Contact Generation & Differentiable Collision

* **Multi-contact Generation**: For non-convex or complex bounding boxes, the system generates multiple contact points per pair (`n_contacts_per_nonconvex_pair`) to stabilize contact patches (`[genesis/engine/solvers/rigid/collider/narrowphase.py:101-105]()`).
* **Differentiable Collision**: When `requires_grad` is enabled, specialized routines (`func_narrow_phase_diff_convex_vs_convex`) compute analytic gradients through contact constraints (`[genesis/engine/solvers/rigid/collider/narrowphase.py:52](), [genesis/engine/solvers/rigid/collider/diff_gjk.py]()`).
* **Contact Pruning**: `func_clamp_prune_contacts` and cooperative pruning kernels limit contact counts while preserving spatial dispersion (`[genesis/engine/solvers/rigid/collider/contact.py:41-46]()`).

Sources: [genesis/engine/solvers/rigid/collider/collider.py:73-80](), [genesis/engine/solvers/rigid/collider/narrowphase.py:101-105]()

---

## Contact Management & State

Contact data is stored within a data-oriented `ColliderState` struct (`[genesis/engine/solvers/rigid/collider/collider.py:150]()`).

* **Smooth Refinement**: `func_apply_smooth_refinement` removes position-dependent biases introduced by iterative algorithms (GJK/MPR) on smooth primitives (spheres, ellipsoids, capsules, cylinders) by recalculating surface points analytically (`[genesis/engine/solvers/rigid/collider/contact.py:94-137]()`).
* **Zero-Copy Access**: When `gs.use_zerocopy` is active, zero-copy PyTorch tensor views are probed for contact attributes (positions, normals, forces, link indices) to eliminate data transfer overhead (`[genesis/engine/solvers/rigid/collider/collider.py:112-139]()`).

| Feature | Description | Key Code Reference |
| :--- | :--- | :--- |
| **SupportField** | Pre-computes spherical direction grids for $O(1)$ mesh support lookups. | `[genesis/engine/solvers/rigid/collider/support_field.py:23-50]()` |
| **Contact Caching** | Warm-starts constraint solvers using previous frame data. | `[genesis/engine/solvers/rigid/collider/collider.py:122-123]()` |
| **Contact Sorting** | Orders contact entries deterministically for stability. | `[genesis/engine/solvers/rigid/collider/collider.py:119]()`, `[genesis/engine/solvers/rigid/collider/constants.py:114-125]()` |
| **Perturbation** | Displaces geometries slightly to explore multi-contact manifolds. | `[genesis/engine/solvers/rigid/collider/collider.py:73-74]()` |

Sources: [genesis/engine/solvers/rigid/collider/contact.py:94-137](), [genesis/engine/solvers/rigid/collider/collider.py:112-139](), [genesis/engine/solvers/rigid/collider/support_field.py:23-50]()

---

