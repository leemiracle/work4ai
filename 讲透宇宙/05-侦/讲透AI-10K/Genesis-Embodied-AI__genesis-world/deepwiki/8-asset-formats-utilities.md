<!-- source: DeepWiki mcp.deepwiki.com · repo Genesis-Embodied-AI/genesis-world · page 8 Asset Formats & Utilities · fetched 2026-11-19 -->

# Asset Formats & Utilities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [genesis/engine/entities/rigid_entity/description.py](genesis/engine/entities/rigid_entity/description.py)
- [genesis/logging/logger.py](genesis/logging/logger.py)
- [genesis/options/surfaces.py](genesis/options/surfaces.py)
- [genesis/options/textures.py](genesis/options/textures.py)
- [genesis/utils/geom.py](genesis/utils/geom.py)
- [genesis/utils/gltf.py](genesis/utils/gltf.py)
- [genesis/utils/mjcf.py](genesis/utils/mjcf.py)
- [genesis/utils/urdf.py](genesis/utils/urdf.py)
- [tests/core/test_misc.py](tests/core/test_misc.py)
- [tests/core/test_utils.py](tests/core/test_utils.py)
- [tests/parsers/conftest.py](tests/parsers/conftest.py)
- [tests/parsers/test_mesh.py](tests/parsers/test_mesh.py)
- [tests/parsers/test_usd.py](tests/parsers/test_usd.py)
- [tests/rendering/test_offscreen.py](tests/rendering/test_offscreen.py)
- [tests/rigid/conftest.py](tests/rigid/conftest.py)
- [tests/rigid/test_asset_loading.py](tests/rigid/test_asset_loading.py)
- [tests/rigid/test_heterogeneous.py](tests/rigid/test_heterogeneous.py)

</details>



Genesis provides a robust framework for importing, processing, and manipulating diverse 3D asset formats, translating robotics-standard URDFs, industry-standard USD models, and web-standard GLTF/GLB files into a unified internal representation used across all multi-physics solvers [genesis/utils/urdf.py:57-90](), [genesis/utils/mjcf.py:65-71](), [tests/parsers/test_usd.py:69-74](). This system is supported by mathematical and geometric utility libraries located in `genesis/utils/` that handle spatial transformations, kinematic tree ordering, and caching [genesis/utils/geom.py:1-15](), [genesis/utils/urdf.py:93-132]().

## Supported Asset Formats

Genesis abstracts asset loading through morphology option classes (`Morph`), allowing a single file to be ingested as a rigid body, particle system, or continuum entity [genesis/options/morphs.py:70-157]().

| Format Category | Supported Extensions | Primary Code Handler / Reference |
| :--- | :--- | :--- |
| **Robotics** | `.urdf`, `.xacro`, `.xml` (MJCF) | `genesis/utils/urdf.py`, `genesis/utils/mjcf.py` [genesis/utils/urdf.py:57-90](), [genesis/utils/mjcf.py:65-71]() |
| **Industry 3D** | `.usd`, `.usda`, `.usdc`, `.usdz` | `genesis/utils/usd/` [tests/parsers/test_usd.py:69-74]() |
| **Exchange** | `.glb`, `.gltf` | `genesis/utils/gltf.py` [genesis/utils/gltf.py:50-87]() |
| **Geometry** | `.obj`, `.stl`, `.dae` | `genesis/utils/mesh.py` [tests/parsers/test_mesh.py:31-31]() |

Sources: [genesis/utils/urdf.py:57-90](), [genesis/utils/mjcf.py:65-71](), [genesis/utils/gltf.py:50-87](), [tests/parsers/test_usd.py:69-74]()

## Asset Processing & Caching Pipeline

The ingestion pipeline converts raw files into simulation-ready meshes using `trimesh` and specialized processors such as CoACD for convex decomposition and TetGen for tetrahedralization [genesis/utils/mesh.py:1-36](), [genesis/engine/entities/rigid_entity/description.py:111-124](). To eliminate redundant computational overhead during scene initialization, Genesis implements an SHA256 hashing cache [genesis/utils/mesh.py:39-45]().

### Geometry Processing Flow
```mermaid
graph TD
    RawFile["RawFile_obj_urdf_glb"] --> TrimeshLoad["trimesh_load"]
    TrimeshLoad --> ProcType{"ProcessingType"}
    ProcType -- "RigidCollision" --> CoACD["CoACD_ConvexDecomposition"]
    ProcType -- "FEMSoft" --> TetGen["TetGen_Tetrahedralization"]
    ProcType -- "Particles" --> Sample["ParticleSampling"]
    CoACD --> CacheCVX["Cache_cvx"]
    TetGen --> CacheTET["Cache_tet"]
    Sample --> CachePTC["Cache_ptc"]
    CacheCVX & CacheTET & CachePTC --> EntityCreate["EntityCreation"]
```
Sources: [genesis/utils/mesh.py:1-36](), [genesis/engine/mesh.py:70-130]()

- **`.cvx`**: Convex decomposition output files [genesis/utils/mesh.py:24]().
- **`.tet`**: Tetrahedral volume meshes for FEM and PBD solvers [genesis/utils/mesh.py:31]().
- **`.gsd`**: Signed Distance Field (SDF) grid representations for broad/narrowphase collision queries [genesis/utils/mesh.py:27](), [genesis/engine/entities/rigid_entity/description.py:76-130]().
- **`.ptc`**: Pre-sampled particle coordinate files for continuum models [genesis/utils/mesh.py:28]().

Sources: [genesis/utils/mesh.py:21-36](), [genesis/engine/entities/rigid_entity/description.py:76-130]()

## Detailed Documentation

### [URDF, MJCF & XACRO Parsing](#8.1)
Handles the import of XML-based scene and robot descriptions. It details the MuJoCo XML bridge (`build_model`) [genesis/utils/mjcf.py:65-71](), XACRO macro expansion (`load_xacro`) [genesis/utils/urdf.py:57-90](), depth-first link re-ordering (`order_links_depth_first`) [genesis/utils/urdf.py:93-132](), and fixed-link collapsing [genesis/utils/urdf.py:156-159]().
For details, see [URDF, MJCF & XACRO Parsing](#8.1).

### [USD & GLTF/GLB Asset Support](#8.2)
Covers modern scene file ingestion. It describes the USD parsing pipeline (`UsdContext`, prim traversal) [tests/parsers/test_usd.py:21-26](), GLTF mesh and PBR material decoding (`parse_glb_material`) [genesis/utils/gltf.py:136-180](), Y-up to Z-up coordinate system conversions [tests/parsers/test_mesh.py:148-207](), and mesh caching mechanisms [genesis/utils/mesh.py:21-36]().
For details, see [USD & GLTF/GLB Asset Support](#8.2).

### [Geometry & Math Utilities](#8.3)
Documents `genesis/utils/geom.py`, which provides the core mathematical operations for the engine [genesis/utils/geom.py:1-15](). It details differentiable quaternion, rotation matrix, and Euler angle conversions, polar decomposition routines, SLERP interpolation, and multi-backend execution dispatch across NumPy, PyTorch, and Quadrants [genesis/utils/geom.py:58-205](), [tests/core/test_utils.py:118-170]().
For details, see [Geometry & Math Utilities](#8.3).

## System Entity Map

The following diagram associates high-level asset configuration structures with their underlying code entities and utility modules.

```mermaid
classDiagram
    class Morph {
        <<genesis.options.morphs>>
        +pos: Vec3F
        +quat: UnitVec4
        +collision: bool
        +_resolve_orientation()
    }
    class URDFMorph {
        <<genesis.options.morphs>>
        +file: str
        +fixed: bool
        +merge_fixed_links: bool
    }
    class MJCFMorph {
        <<genesis.options.morphs>>
        +file: str
        +exclude_ground_plane: bool
    }
    class Mesh {
        <<genesis.engine.mesh>>
        +trimesh: Trimesh
        +convexify()
        +watertighten()
    }
    class UsdContext {
        <<genesis.utils.usd.usd_context>>
        +_stage: UsdStage
        +get_prim_id()
    }

    Morph <|-- URDFMorph
    Morph <|-- MJCFMorph
    URDFMorph --> Mesh : "parses into"
    MJCFMorph --> Mesh : "parses into"
    UsdContext --> Mesh : "extracts geometry"
```
Sources: [genesis/options/morphs.py:70-157](), [genesis/utils/urdf.py:135-155](), [genesis/utils/mjcf.py:65-100](), [tests/parsers/test_usd.py:21-26]()

---

