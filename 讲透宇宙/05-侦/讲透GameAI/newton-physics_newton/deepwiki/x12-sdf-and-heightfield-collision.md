<!-- source: DeepWiki mcp.deepwiki.com · repo newton-physics/newton · extra page SDF and Heightfield Collision · fetched 2026-11-12 -->

# SDF and Heightfield Collision

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- asv/benchmarks/simulation/bench_contacts.py
- changelog/+collision-dispatch-3c8017e2.fixed.md
- changelog/+mujoco-contact-conversion-6e73b104.fixed.md
- changelog/+plane-convex-query-5a9c37e2.changed.md
- changelog/4446.fixed.1.md
- changelog/4446.fixed.md
- newton/_src/geometry/broad_phase_nxn.py
- newton/_src/geometry/broad_phase_sap.py
- newton/_src/geometry/collision_convex.py
- newton/_src/geometry/collision_core.py
- newton/_src/geometry/contact_match.py
- newton/_src/sim/collide.py
- newton/tests/test_heightfield.py

</details>



## Purpose and Scope
This page documents the technical implementation of signed distance field (SDF) construction, sparse texturing, marching cubes isosurface extraction, SDF-based contact evaluation, heightfield spatial queries, and particle/soft-body SDF contacts within the Newton physics engine. These geometric representations allow GPU-accelerated collision detection and contact generation for complex meshes, terrain, and volumetric soft bodies.

---

## 1. Signed Distance Field (SDF) Construction and Representation
Newton supports two primary sparse SDF representations: NanoVDB-backed volumes (`SDFData`) and 3D CUDA texture-backed sparse grids (`TextureSDFData`). 

### Sparse Volume Structures
* `SDFData`: Encapsulates sparse narrow-band and coarse background SDF volumes sharing identical spatial extents [newton/_src/geometry/sdf_utils.py:46-73](). It tracks pointers for sparse and coarse volumes (`sparse_sdf_ptr`, `coarse_sdf_ptr`), bounding box centers, half-extents, voxel dimensions, and background values.
* `TextureSDFData`: Implements a GPU-accelerated sparse SDF using 3D CUDA textures (`coarse_texture`, `subgrid_texture`) alongside an indirection array (`subgrid_start_slots`) mapping coarse background cells to subgrid texture blocks [newton/_src/geometry/sdf_texture.py:126-163]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Conceptual SDF Representation"]
        A["Coarse Background Volume"] --> B["Narrow-Band High-Resolution Subgrid"]
        B --> C["Extrapolated Boundary Projection"]
    end

    subgraph CodeEntitySpace["Code Entity Implementation"]
        D["SDFData newton/_src/geometry/sdf_utils.py:46-73"] --> E["sample_sdf_extrapolated newton/_src/geometry/sdf_utils.py:75-124"]
        F["TextureSDFData newton/_src/geometry/sdf_texture.py:126-163"] --> G["texture_sample_sdf newton/_src/geometry/sdf_texture.py:93-112"]
    end

    NaturalLanguageSpace -.-> CodeEntitySpace
```
Sources: [newton/_src/geometry/sdf_utils.py:46-73](), [newton/_src/geometry/sdf_texture.py:126-163]()

### Marching Cubes Isosurface Extraction
To extract triangle meshes from SDF volumes (particularly for hydroelastic contact manifolds), Newton utilizes marching cubes utility routines (`sdf_mc.py`). 
* `get_mc_tables`: Initializes lookup tables on the active device for case ranges, local triangle indices, edge-to-vertex mappings, and corner offsets [newton/_src/geometry/sdf_mc.py:63-116]().
* `mc_calc_face`: Evaluates zero-crossings across voxel edges using clamped interpolation parameters (`MC_EDGE_CLAMP_MIN`, `MC_EDGE_CLAMP_MAX`) to prevent vertex collapse and degenerate triangles [newton/_src/geometry/sdf_mc.py:181-250]().

Sources: [newton/_src/geometry/sdf_mc.py:63-116](), [newton/_src/geometry/sdf_mc.py:181-250]()

---

## 2. SDF-Based Contacts and Sampling
Querying signed distance fields handles points inside narrow bands, coarse background regions, and points completely outside volume extents via extrapolation.

### Extrapolated Sampling
* `sample_sdf_extrapolated`: Evaluates sparse grids within bounds, falls back to coarse volume samples when unallocated or near background thresholds, and projects out-of-bounds queries to surface boundaries, adding distance-to-boundary penalties [newton/_src/geometry/sdf_utils.py:75-124]().
* `sample_sdf_grad_extrapolated`: Simultaneously returns signed distance and analytic/finite-difference gradients pointing toward increasing distance [newton/_src/geometry/sdf_utils.py:127-187]().

### Texture Sampling Paths
`sdf_texture.py` exposes two distinct trilinear sampling paths:
1. Software path (`texture_sample_sdf` / `texture_sample_sdf_grad`): Performs four point-sampled reads for adjacent X samples followed by precise float32 trilinear blending. Preferred for hydroelastic contacts where precision directly feeds stress integration [newton/_src/geometry/sdf_texture.py:93-112]().
2. Hardware path (`texture_sample_sdf_hw` / `texture_sample_sdf_grad_hw`): Routes queries through GPU hardware texture units utilizing 8-bit fixed-point interpolation weights [newton/_src/geometry/sdf_texture.py:93-112]().

Sources: [newton/_src/geometry/sdf_utils.py:75-187](), [newton/_src/geometry/sdf_texture.py:93-112]()

---

## 3. Heightfield Queries and Terrain Representation
Heightfields provide efficient terrain representations for robotics and locomotion simulation.

### Elevation Loading and Rasterization
* `load_heightfield_elevation`: Parses grayscale PNG images (normalized to `[0, 1]`) or custom MuJoCo binary files containing `int32` dimensions (`nrow`, `ncol`) followed by `float32` payloads [newton/_src/utils/heightfield.py:14-61]().
* `rasterize_mesh_to_heightfield`: Casts downward rays onto triangle meshes across regular XY bounding boxes, returning an elevation grid (`heights`) and coordinate bounds [newton/_src/utils/heightfield.py:82-138]().

### Heightfield Metadata and Queries
* `HeightfieldData`: Stores per-shape metadata including data offsets into concatenated elevation arrays, row/column counts, half-extents (`hx`, `hy`), and vertical boundaries (`min_z`, `max_z`) [newton/_src/utils/heightfield.py:141-156]().
* `_heightfield_surface_query`: Evaluates signed distances to nearest triangle planes within heightfield extents, providing lateral distance bounds for narrow-phase culling [newton/_src/utils/heightfield.py:172-187]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Heightfield Terrain Representation"]
        A["Elevation Input PNG / Binary"] --> B["Rasterized Triangle Mesh"]
        B --> C["Elevation Grid Array"]
    end

    subgraph CodeEntitySpace["Heightfield Code Modules"]
        D["load_heightfield_elevation newton/_src/utils/heightfield.py:14-61"] --> F["HeightfieldData newton/_src/utils/heightfield.py:141-156"]
        E["rasterize_mesh_to_heightfield newton/_src/utils/heightfield.py:82-138"] --> F
        F --> G["_heightfield_surface_query newton/_src/utils/heightfield.py:172-187"]
    end

    NaturalLanguageSpace -.-> CodeEntitySpace
```
Sources: [newton/_src/utils/heightfield.py:14-61](), [newton/_src/utils/heightfield.py:82-138](), [newton/_src/utils/heightfield.py:141-156](), [newton/_src/utils/heightfield.py:172-187](), [newton/tests/test_heightfield.py:21-170]()

---

## 4. Particle and Soft SDF Contacts
For full-surface rigid-soft and particle-SDF interactions, local optimization routines avoid discrete contact artifacts by resolving penetration along SDF gradients.

* `eval_shape_sdf`: Dispatches geometry evaluation, returning lower-bound distances (`phi_lower`), accurate distances (`phi`), and unit outward normals (`grad`) for analytic primitives or volume textures [newton/_src/geometry/soft_contacts_sdf.py:64-136]().
* `optimize_edge_sdf`: Implements 1-D golden-section line searches (`SDF_EDGE_ITERS = 24`) to locate minimum signed distances along simplex edges [newton/_src/geometry/soft_contacts_sdf.py:139-157]().
* Local optimization helpers utilize fixed iteration counts to remain entirely CUDA-graph-capturable without dynamic control flow overheads [newton/_src/geometry/soft_contacts_sdf.py:39-47]().

Sources: [newton/_src/geometry/soft_contacts_sdf.py:39-47](), [newton/_src/geometry/soft_contacts_sdf.py:64-136](), [newton/_src/geometry/soft_contacts_sdf.py:139-157]()

---

