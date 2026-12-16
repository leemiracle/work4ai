<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page Deformable Asset Import (Cloth, Volume, Cable) · fetched 2026-11-12 -->

# Deformable Asset Import (Cloth, Volume, Cable)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/4386.changed.md
- changelog/4386.fixed.1.md
- changelog/4386.fixed.md
- changelog/4695.added.md
- changelog/4695.fixed.md
- docs/concepts/usd_parsing.rst
- newton/_src/usd/utils.py
- newton/_src/utils/import_usd_deformable_attachments.py
- newton/_src/utils/import_usd_deformable_cloth.py
- newton/_src/utils/import_usd_deformable_utils.py
- newton/_src/utils/import_usd_deformable_visual.py
- newton/tests/_usd_deformable_test_utils.py
- newton/tests/test_import_usd.py
- newton/tests/test_import_usd_deformable_attachments.py
- newton/tests/test_import_usd_deformable_cable.py
- newton/tests/test_import_usd_deformable_cloth.py

</details>



## Purpose and Scope

This document details the Universal Scene Description (USD) deformable asset import pipeline implemented in `newton.ModelBuilder.add_usd`. Newton supports importing curve-deformable assets (cables and rods from `UsdGeom.BasisCurves`), volumetric bodies (soft bodies from `UsdGeom.TetMesh`), and surface-deformable assets (cloth from `UsdGeom.Mesh`), alongside proposal-based `PhysicsAttachment` constraints, visual mesh skinning (`PhysicsDeformablePoseAPI`), and `PhysicsElementCollisionFilter` rules.

Sources: `docs/concepts/usd_parsing.rst()`, `newton/_src/utils/import_usd_deformable_utils.py()`, `newton/_src/utils/import_usd_deformable_cloth.py()`

---

## Architecture and Data Flow of Deformable Imports

The USD import pipeline evaluates deformable assets during stage traversal via family-specific import passes managed through `_DeformableImportContext` defined in `newton/_src/utils/import_usd_deformable_utils.py`. When `ModelBuilder.add_usd()` runs, it dispatches prims to specialized sub-modules for cables, volumes, cloth, attachments, and visual skins, coordinating material resolution, mass distribution, and joint welding.

```mermaid
graph TD
    AddUSD["ModelBuilder.add_usd"] --> Context["_DeformableImportContext"]
    Context --> CablePass["import_usd_deformable_cable.py"]
    Context --> VolumePass["import_usd_deformable_volume.py"]
    Context --> ClothPass["import_usd_deformable_cloth.py"]
    Context --> AttachPass["import_usd_deformable_attachments.py"]
    Context --> VisualPass["import_usd_deformable_visual.py"]
    
    CablePass --> AddRod["ModelBuilder.add_rod"]
    VolumePass --> AddSoft["ModelBuilder.add_soft_mesh"]
    ClothPass --> AddCloth["ModelBuilder.add_cloth_mesh"]
    VisualPass --> AddVisual["ModelBuilder.add_deformable_visual_mesh"]

    subgraph CodeEntitySpace["Code Entity Space"]
        AddUSD
        Context
        CablePass
        VolumePass
        ClothPass
        AttachPass
        VisualPass
        AddRod
        AddSoft
        AddCloth
        AddVisual
    end

    class AddUSD,Context,CablePass,VolumePass,ClothPass,AttachPass,VisualPass,AddRod,AddSoft,AddCloth,AddVisual codeNode;
```

Sources: `newton/_src/utils/import_usd_deformable_utils.py()`, `newton/_src/utils/import_usd_deformable_cloth.py()`, `newton/_src/utils/import_usd_deformable_attachments.py()`, `newton/_src/utils/import_usd_deformable_visual.py()`

---

## Cable and Curve-Deformable Import (Rods)

Linear `UsdGeom.BasisCurves` prims carrying `PhysicsCurvesDeformableSimAPI` are imported as rods (chains of capsule bodies joined by rod and ball joints), compatible with solvers supporting curve/rod elements.

### Key Parsing Steps and Functions
1. **Topology & Thickness**: The importer reads `points`, `curveVertexCounts`, and thickness attributes (`curvesThickness` or legacy `thickness`) across constant, curve, or segment element types via `_read_deformable_element_array` [newton/_src/utils/import_usd_deformable_utils.py:92-181]().
2. **Contact & Material Resolution**: Cable contact parameters (friction, restitution, stiffness, and damping) are resolved via helper routines delegating to rigid collider material policies.
3. **Graph Welding**: `PhysicsAttachment` junctions between curve endpoints are resolved into shared rod graphs using union-find structures (`_UnionFind`), building unified articulation systems.

```mermaid
graph TD
    BasisCurves["UsdGeom.BasisCurves"] --> ReadTopo["_read_deformable_element_array"]
    ReadTopo --> ResolveMat["_resolve_cable_contact"]
    ResolveMat --> BuildRod["ModelBuilder.add_rod"]
    BuildRod --> ShapeList["path_cable_map"]

    subgraph CodeEntitySpace["Code Entity Space"]
        BasisCurves
        ReadTopo
        ResolveMat
        BuildRod
        ShapeList
    end

    class BasisCurves,ReadTopo,ResolveMat,BuildRod,ShapeList codeNode;
```

Sources: `newton/_src/utils/import_usd_deformable_utils.py()`, `newton/_src/utils/import_usd_deformable_cloth.py()`, `newton/tests/test_import_usd_deformable_cable.py()`

---

## Volumetric Bodies and TetMesh Ingestion

Volumetric soft bodies are ingested from `UsdGeom.TetMesh` primitives annotated with `PhysicsVolumeDeformableSimAPI`. The volume importer bypasses non-simulation graphics geometry and maps valid tetrahedral meshes to soft body simulation structures via `ModelBuilder.add_soft_mesh`.

### Volumetric Import Workflow
* **Mesh Caching**: Caches and validates tetrahedral topologies using `get_tetmesh_cached()`, rejecting malformed or out-of-range tetrahedron indices with a warning [newton/_src/utils/import_usd_deformable_volume.py()()].
* **Custom Attributes**: Ingests registered custom attributes across `PARTICLE`, `TETRAHEDRON`, and `TRIANGLE` frequencies.
* **Mass & Density**: Resolves density via `_resolve_deformable_density()` and applies particle masses using `_apply_particle_masses()` [newton/_src/utils/import_usd_deformable_utils.py()()].

Sources: `docs/concepts/usd_parsing.rst()`, `newton/_src/utils/import_usd_deformable_utils.py()`

---

## Cloth and Surface Deformables

Surface deformables utilize `UsdGeom.Mesh` primitives marked with `PhysicsSurfaceDeformableSimAPI`. The importer extracts vertices, faces, vertex counts, and bending constraints, mapping them into Newton's cloth data structures (`ModelBuilder.add_cloth_mesh`) [newton/_src/utils/import_usd_deformable_cloth.py()()].

### Material, Thickness, and Appearance Mapping
* **Triangulation**: Quad and n-gon faces are fan-triangulated via `fan_triangulate_faces()` to ensure compatibility with triangular cloth elements [newton/_src/usd/_mesh_loading.py()()].
* **Thickness and Moduli**: Surface thicknesses are resolved via `_surface_thickness_samples()`, and structural stretch, shear, and bend stiffnesses are computed through `_resolve_surface_structural_stiffnesses()` [newton/_src/utils/import_usd_deformable_cloth.py:69-172]().
* **Color and Opacity**: Display colors and opacities are imported from bound materials (evaluating `UsdPreviewSurface` shaders) or `displayColor`/`displayOpacity` primvars onto every generated triangle [newton/_src/utils/import_usd_deformable_cloth.py()()]. Graphics materials bound to `GeomSubset`s are ignored with a logged warning [newton/_src/utils/import_usd_deformable_cloth.py()()].

Sources: `newton/_src/utils/import_usd_deformable_cloth.py()`, `newton/_src/usd/_mesh_loading.py()`, `changelog/4386.fixed.md()`

---

## Deformable Attachments and Element Collision Filters

Newton parses USD `PhysicsAttachment` and `PhysicsElementCollisionFilter` primitives to link deformable bodies or suppress self-collisions between specific elements [newton/_src/utils/import_usd_deformable_attachments.py()()].

* **Attachments**: Point-to-point or point-to-transform attachments generate constraints or ball joints between cables/cloth/volume particles and rigid bodies or xform targets (`_deformable_import_attachments`) [newton/_src/utils/import_usd_deformable_attachments.py:37-159](). Infinite stiffness (`math.inf`) or unauthored stiffness selects hard joint constraints [newton/_src/utils/import_usd_deformable_attachments.py()()].
* **Collision Filters**: `PhysicsElementCollisionFilter` prims populate shape collision filter pairs on the builder to restrict collisions between paired curve or surface elements.

Sources: `newton/_src/utils/import_usd_deformable_attachments.py()`, `newton/tests/test_import_usd_deformable_attachments.py()`

---

