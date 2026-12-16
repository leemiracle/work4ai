<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page USD Import · fetched 2026-11-12 -->

# USD Import

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changelog/+deprecate-actuator-torch-6e1c3b5a.deprecated.md
- changelog/4386.changed.md
- changelog/4386.fixed.1.md
- changelog/4386.fixed.md
- docs/concepts/actuators.rst
- docs/concepts/usd_parsing.rst
- docs/guide/installation.rst
- newton/_src/actuators/drives/drive_neural_lstm.py
- newton/_src/actuators/drives/drive_neural_mlp.py
- newton/_src/actuators/usd_parser.py
- newton/_src/actuators/utils.py
- newton/_src/usd/utils.py
- newton/_src/utils/import_usd.py
- newton/_src/utils/import_usd_deformable_cloth.py
- newton/_src/utils/import_usd_deformable_utils.py
- newton/_src/utils/import_usd_deformable_visual.py
- newton/tests/test_actuators.py
- newton/tests/test_import_usd.py
- newton/tests/test_import_usd_deformable_cloth.py

</details>



## Overview
Newton's USD import pipeline ingests Universal Scene Description (`.usd`, `.usda`, `.usdc`) assets into simulation models via `newton.ModelBuilder.add_usd()` [docs/concepts/usd_parsing.rst:29-32](), [newton/_src/utils/import_usd.py:136-177](). It processes standard OpenUSD `UsdPhysics` and `UsdGeom` schemas, applies configurable priority-based schema resolvers to normalize solver-specific attributes, handles collision filtering and groups, and parses experimental particle, cloth, volume, and cable deformable assets [docs/concepts/usd_parsing.rst:32-44](), [newton/_src/utils/import_usd.py:136-177]().

**USD Import Architecture**
```mermaid
graph TB
    Stage["UsdStage"]
    ParseUSD["parse_usd() <br/> newton/_src/utils/import_usd.py"]
    SRM["SchemaResolverManager <br/> newton/_src/usd/schema_resolver.py"]
    SRN["SchemaResolverNewton <br/> newton/_src/usd/schemas.py"]
    MB["ModelBuilder <br/> newton/_src/sim/builder.py"]
    ParseJoint["parse_joint() <br/> newton/_src/usd/_joints.py"]
    ParseColliders["_parse_colliders() <br/> newton/_src/usd/_colliders.py"]
    ApplyGroups["_apply_collision_groups() <br/> newton/_src/usd/_collision_filters.py"]
    Finalize["ModelBuilder.finalize() <br/> newton/_src/sim/builder.py"]
    Model["Model <br/> newton/_src/sim/model.py"]

    Stage --> ParseUSD
    ParseUSD --> SRM
    SRN -- "Priority 1" --> SRM
    SRM --> MB
    MB --> ParseJoint
    MB --> ParseColliders
    ParseColliders --> ApplyGroups
    MB --> Finalize
    Finalize --> Model
```
Sources: `docs/concepts/usd_parsing.rst:6-39]`, `newton/_src/utils/import_usd.py:136-177]`, `newton/_src/usd/schema_resolver.py:46-57]`, `newton/_src/usd/schemas.py:114-121]`, `newton/_src/usd/_joints.py:36-60]`, `newton/_src/usd/_colliders.py:43-75]`, `newton/_src/usd/_collision_filters.py:34-122]`

---

## Schema Resolution System
Standard `UsdPhysics` schemas provide base definitions for rigid bodies (`UsdPhysics.RigidBodyAPI`), collision shapes (`UsdPhysics.CollisionAPI`), joints, and materials [docs/concepts/usd_parsing.rst:15-21](). However, solvers like PhysX and MuJoCo define solver-specific attributes that require mapping [docs/concepts/usd_parsing.rst:23-26]().

`SchemaResolverManager` sequences multiple `SchemaResolver` implementations (such as `SchemaResolverNewton` and `SchemaResolverPhysx`) to resolve properties with priority [docs/concepts/usd_parsing.rst:35-37](), [newton/_src/usd/schema_resolver.py:46-57](), [newton/_src/usd/schemas.py:114-121](). Resolution policies handle properties like joint stiffness (`ke`) and damping (`kd`), converting sentinel values such as `+inf` and `-inf` to solver bounds using helpers like `_resolve_newton_limit_ke()` [newton/_src/usd/_resolution_policy.py:24-56]().

**Schema Resolution Data Flow**
```mermaid
graph LR
    Prim["Usd.Prim"] --> Manager["SchemaResolverManager <br/> newton/_src/usd/schema_resolver.py"]
    Manager --> ResNewton["SchemaResolverNewton <br/> newton/_src/usd/schemas.py"]
    Manager --> ResPhysx["SchemaResolverPhysx <br/> newton/_src/usd/schemas.py"]
    ResNewton --> Policy["_resolve_newton_limit_ke() <br/> newton/_src/usd/_resolution_policy.py"]
    ResPhysx --> Policy
    Policy --> Builder["ModelBuilder <br/> newton/_src/sim/builder.py"]
```
Sources: `docs/concepts/usd_parsing.rst:29-37]`, `newton/_src/usd/schema_resolver.py:46-57]`, `newton/_src/usd/schemas.py:114-121]`, `newton/_src/usd/_resolution_policy.py:24-56]`

---

## Articulations and Joint Parsing
Joints are extracted via `parse_joint()`, which processes parent-child articulation topologies, body transforms, limits, and actuator properties [docs/concepts/usd_parsing.rst:32-38](), [newton/_src/usd/_joints.py:36-133](). 

The `_UsdJointProperties` data structure collects sampled joint limit gains, armature, friction, damping, and velocity limits across resolvers [newton/_src/usd/_resolution_policy.py:125-185](). The importer converts authored degree-based angular values into radians internally [docs/concepts/usd_parsing.rst:40-44]().

Sources: `docs/concepts/usd_parsing.rst:40-44]`, `newton/_src/usd/_joints.py:36-175]`, `newton/_src/usd/_resolution_policy.py:125-185]`

---

## Collision Groups and Filtering
Collision shapes are processed via `_parse_colliders()`, which registers geometry types, material bindings (friction, restitution, contact stiffness/damping), and collision attributes [newton/_src/usd/_colliders.py:43-75]().

Filtering is resolved in two distinct passes:
1. `_apply_collision_groups()` evaluates `UsdPhysics.CollisionGroup` memberships and populates filter bitmasks or exclusion pairs [newton/_src/usd/_collision_filters.py:34-110]().
2. `_apply_filtered_pairs()` translates `physics:filteredPairs` relationships into explicit shape-level ignore rules [newton/_src/usd/_collision_filters.py:111-182]().

Additionally, signed distance field (SDF) parameters (`newton:sdfMaxResolution`, `newton:sdfNarrowBandInner`, `newton:sdfTextureFormat`) are parsed onto shape prims and deferred until `ModelBuilder.finalize()` [newton/tests/test_sdf_usd.py:91-144]().

Sources: `newton/_src/usd/_colliders.py:43-75]`, `newton/_src/usd/_collision_filters.py:34-183]`, `newton/tests/test_sdf_usd.py:91-144]`

---

## Particle and Deformable Asset Import
Newton supports particle sets and deformable assets through experimental schema extensions [docs/concepts/usd_parsing.rst:40-55]().

* **MPM Particle Import:** `UsdGeom.Points` prims governed by `NewtonPointsDeformableSimAPI` and `NewtonMPMSceneAPI` are parsed into particle buffers, incorporating `points`, `velocities`, `widths`, `physics:masses`, and `NewtonMPMMaterialAPI` parameters (e.g., Young's modulus, Poisson's ratio, elastic damping) [docs/concepts/usd_parsing.rst:56-88]().
* **Cloth and Volume Deformables:** `PhysicsSurfaceDeformableSimAPI` polygon meshes are imported as cloth elements via `_deformable_import_cloth()`, importing membrane properties, triangle topology, element thicknesses, and material color/opacity primvars [newton/_src/utils/import_usd_deformable_cloth.py:4-10](), [changelog/4386.fixed.md:1](). Volumetric tet-mesh deformables are processed analogously [newton/_src/utils/import_usd_deformable_volume.py:1-20]().
* **Cable and Rod Import:** Linear `UsdGeom.BasisCurves` are parsed into rod models via `_deformable_import_cable()`, utilizing element array validation helpers like `_read_deformable_element_array()` [newton/_src/utils/import_usd_deformable_cable.py:1-20](), [newton/_src/utils/import_usd_deformable_utils.py:92-176]().
* **Visual Graphics Integration:** Un-tagged graphics meshes under deformable bodies are bound to simulation geometries using `_deformable_import_visual()` and `_record_cable_visual_bind_poses()` [newton/_src/utils/import_usd_deformable_visual.py:1-128]().

**Deformable Import Architecture**
```mermaid
graph TB
    Context["_DeformableImportContext <br/> newton/_src/utils/import_usd_deformable_utils.py"]
    Scout["_scout_deformable_prims() <br/> newton/_src/utils/import_usd_deformable_utils.py"]
    Cloth["_deformable_import_cloth() <br/> newton/_src/utils/import_usd_deformable_cloth.py"]
    Volume["_deformable_import_volume() <br/> newton/_src/utils/import_usd_deformable_volume.py"]
    Cable["_deformable_import_cable() <br/> newton/_src/utils/import_usd_deformable_cable.py"]
    Visual["_deformable_import_visual() <br/> newton/_src/utils/import_usd_deformable_visual.py"]
    MB["ModelBuilder <br/> newton/_src/sim/builder.py"]

    Context --> Scout
    Scout --> Cloth
    Scout --> Volume
    Scout --> Cable
    Cloth --> MB
    Volume --> MB
    Cable --> MB
    Scout --> Visual
    Visual --> MB
```
Sources: `docs/concepts/usd_parsing.rst:40-128]`, `newton/_src/utils/import_usd_deformable_utils.py:1-11]`, `newton/_src/utils/import_usd_deformable_cloth.py:4-10]`, `newton/_src/utils/import_usd_deformable_visual.py:1-128]`, `newton/_src/utils/import_usd.py:56-74]`

---

