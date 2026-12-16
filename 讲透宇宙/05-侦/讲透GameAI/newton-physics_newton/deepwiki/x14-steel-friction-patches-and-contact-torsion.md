<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Steel Friction, Patches, and Contact Torsion · fetched 2026-11-12 -->

# Steel Friction, Patches, and Contact Torsion

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+steel-anchor-slip-60b6bc9a.fixed.md
- changelog/+steel-colored-friction-mode-6b2d91e4.added.md
- changelog/+steel-coulomb-newton-cone-9d4b27e1.fixed.md
- changelog/+steel-coupled-friction-regularization-3c8e51a7.fixed.md
- changelog/+steel-frozen-pair-carry-3f1d6a2e.fixed.md
- changelog/+steel-joint-friction-load-2f382936.added.md
- changelog/+steel-mfgs-friction-pair-sweep-5b2e8c14.changed.md
- changelog/5062.fixed.md
- newton/_src/solvers/steel/friction.py
- newton/_src/solvers/steel/friction_patches.py
- newton/tests/steel/test_friction.py

</details>



This page documents the friction and contact torsion subsystems in `SolverSteel`, covering Coulomb friction modes, solver-owned persistent friction patches and anchors, joint friction load modeling, and the experimental contact torsion (spin friction) features.

---

## 1. Friction Modes and Coupled Tangent Solvers

`SolverSteel` supports multiple friction modes that determine how normal and tangential forces are coupled during constraint resolution. The default mode (`"fixed_normal"`) treats normal impulses independently from tangential friction bounds during individual constraint evaluations, whereas advanced modes like `friction_mode="coulomb_newton"` couple normal and tangential updates across iterations [changelog/5062.fixed.md:1]().

The core solver relies on specialized Warp functions and CUDA snippets to evaluate the 2x2 friction quadratic on the Coulomb disk:
- `friction_pair_candidate()`: A Warp function that minimizes the two-tangent quadratic of a contact on the Coulomb disk for CPU and general kernels [newton/_src/solvers/steel/friction.py:29-43]().
- `FRICTION_PAIR_CUDA`: A native CUDA inline snippet spliced directly into Gauss-Seidel kernels to perform the exact same bounded solve with minimal register overhead [newton/_src/solvers/steel/friction.py:140-149]().

```mermaid
graph TD
    A["FrictionInputEval"] --> B["contact_tangent_basis"]
    B --> C{"SolveMode"}
    C -->|FixedNormal| D["FixedNormalSolve"]
    C -->|CoulombNewton| E["friction_pair_candidate"]
    E --> F["FRICTION_PAIR_CUDA"]
    D --> G["PGSConstraintUpdate"]
    E --> G
    F --> G

    sub_sources["Sources: newton/_src/solvers/steel/friction.py"]
```
Sources: [newton/_src/solvers/steel/friction.py:18-149]()

In `friction_mode="coulomb_newton"`, finite root searches are bounded to prevent tensile contact responses, and normal impulses are explicitly clamped at zero on matrix-free and colored propagation solves [changelog/5062.fixed.md:1](). Furthermore, `contact_regularization > 0` is restricted under non-fixed normal modes to prevent inconsistent coupled regularization [changelog/+steel-coupled-friction-regularization-3c8e51a7.fixed.md:1]().

---

## 2. Persistent Friction Patches and Anchors

Collision pipelines often generate redundant contact points across flat footprints or triangle mesh seams. `SolverSteel` implements solver-owned friction regions (`friction_patches.py`) that are independent of individual collision contact identities [newton/_src/solvers/steel/friction_patches.py:4-30](). 

### Key Structures and Data Flow
- `FrictionPatches`: Per-contact view structure containing weights, next pointers, world points, and phase vectors [newton/_src/solvers/steel/friction_patches.py:46-56]().
- `_PatchFrame`: Internal tracking buffers storing keys, indices, normals, displacements, materials, and anchor cache slots across frames [newton/_src/solvers/steel/friction_patches.py:58-93]().
- `_prepare()`: Warp kernel that initializes patch metadata, filters eligible contacts based on gap limits, and assigns body keys [newton/_src/solvers/steel/friction_patches.py:111-190]().

Each compatible region selects up to two friction locations (anchors) situated at the footprint's axial extremes along its principal axis. Tangential displacements and impulses persist across frames using the pose increment's $\text{SE}(3)$ logarithm [newton/_src/solvers/steel/friction_patches.py:18-23]().

```mermaid
graph TD
    A["CollisionPipelineContacts"] --> B["_prepare"]
    B --> C["_PatchFrameAllocation"]
    C --> D["FrictionPatchesStructure"]
    D --> E["link_patch_rows"]
    E --> F["seed_patch_impulses"]
    F --> G["finish_patch_impulses"]

    sub_sources["Sources: newton/_src/solvers/steel/friction_patches.py"]
```
Sources: [newton/_src/solvers/steel/friction_patches.py:16-21](), [newton/_src/solvers/steel/friction_patches.py:46-190]()

Users can configure anchor correction strength via `friction_anchor_beta` (e.g., setting it to `0.0` explicitly opts out of anchor states, keeping friction rows velocity-only) [newton/tests/steel/test_friction.py:158-163]().

---

## 3. Joint Friction Load Subsystem

`SolverSteel` introduces an experimental joint DOF attribute: `steel:joint_friction_load_coefficient` [changelog/+steel-joint-friction-load-2f382936.added.md:1](). 

When specified, this coefficient grows a joint's friction dynamically in proportion to the mechanical load transmitted across the joint. The underlying load term is constructed only when a positive coefficient is assigned during model building, avoiding overhead for unladen joints.

Sources: [changelog/+steel-joint-friction-load-2f382936.added.md:1]()

---

## 4. Experimental Contact Torsion (Spin Friction)

To model rotational resistance around the contact normal (spin friction), `SolverSteel` includes an experimental contact torsion subsystem. Torsion bounds are proportional to the normal impulse and an effective torsion radius configured via test fixtures and model descriptors (`set_torsion_radius`) [newton/tests/steel/_fixtures.py:43-44](). 

Torsion constraint rows are integrated directly into the matrix-free and Gauss-Seidel friction pair routines, coupling spin resistance alongside linear Coulomb sliding limits.

```mermaid
graph TD
    A["ModelBuilderShapes"] --> B["set_torsion_radius"]
    B --> C["SolverSteelMatrixFree"]
    C --> D["FRICTION_PAIR_CUDA"]
    D --> E["TorsionRowIntegration"]

    sub_sources["Sources: newton/tests/steel/_fixtures.py, newton/_src/solvers/steel/friction.py"]
```
Sources: [newton/tests/steel/_fixtures.py:43-44](), [newton/_src/solvers/steel/friction.py:140-149]()

---

