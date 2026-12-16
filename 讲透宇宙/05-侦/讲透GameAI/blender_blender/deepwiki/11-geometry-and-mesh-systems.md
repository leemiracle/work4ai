<!-- source: DeepWiki mcp.deepwiki.com · repo blender/blender · page 11 Geometry and Mesh Systems · fetched 2026-11-12 -->

# Geometry and Mesh Systems

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- scripts/startup/bl_operators/object_quick_effects.py
- source/blender/blenkernel/BKE_curves.hh
- source/blender/blenkernel/intern/curve_bezier.cc
- source/blender/blenkernel/intern/curve_catmull_rom.cc
- source/blender/blenkernel/intern/curve_nurbs.cc
- source/blender/blenkernel/intern/curves_geometry.cc
- source/blender/blenkernel/intern/curves_geometry_test.cc
- source/blender/blenkernel/intern/mesh.cc
- source/blender/blenlib/BLI_math_base.hh
- source/blender/blenlib/BLI_math_vector.hh
- source/blender/blenlib/intern/math_vec.cc
- source/blender/editors/object/object_transform.cc
- source/blender/editors/space_clip/tracking_ops_intern.hh
- source/blender/geometry/intern/transform.cc
- tests/files/modeling/geometry_nodes/curves/fillet_limit_radius.blend
- tools/triage/gitea_utils.py
- tools/triage/issues_module_listing.py

</details>



This page provides a high-level overview of Blender's core geometry data types, the BMesh editing kernel, the attribute system, and various geometry processing algorithms. Detailed explanations of each component are provided in linked child pages.

Blender handles several fundamental geometry types, including `Mesh`, `Curves`, `PointCloud`, and `GreasePencil`. These types are central to 3D modeling, sculpting, animation, and 2D drawing within Blender. A robust attribute system underpins these geometry types, allowing for flexible storage and manipulation of data associated with vertices, edges, faces, and other domains. For interactive editing, the BMesh kernel provides a powerful half-edge data structure and an operator system.

Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/BKE_curves.hh:150-168]()

## Geometry Data Types

Blender supports several distinct geometry data types, each optimized for different use cases. These types are managed as `ID` data-blocks, allowing them to be stored in `.blend` files and linked or appended via the library system.

### Mesh
The `Mesh` data type (`Mesh` struct) is the primary representation for polygonal models. It stores vertices, edges, and faces, along with various attributes. The `Mesh` struct includes legacy `CustomData` arrays (`vert_data`, `edge_data`, `face_data`, `corner_data`) [source/blender/blenkernel/intern/mesh.cc:94-98](), and an `attribute_storage` wrapper for modern attribute management [source/blender/blenkernel/intern/mesh.cc:100-100](). It also maintains a `MeshRuntime` instance for transient caches like normals and bounding boxes [source/blender/blenkernel/intern/mesh.cc:101-101]().
For details, see [Mesh and Attribute System](#11.1).

### Curves
The `Curves` data type (`CurvesGeometry` class [source/blender/blenkernel/BKE_curves.hh:156-156]()) represents spline-based geometry, used for hair, ropes, and procedural curvilinear elements. It stores control points and curve offsets, along with attributes like `position`, `radius`, and `tilt`. 
For details, see [Grease Pencil and Curves](#11.3).

### PointCloud
The `PointCloud` data type (`PointCloud` struct) is designed for storing large collections of points. It primarily stores point positions and can have various attributes per point, managed via the `AttributeStorage` system [source/blender/geometry/intern/transform.cc:47-51]().

### Grease Pencil
The `GreasePencil` data type (v3) organizes drawings into layers and groups. Strokes are stored as `CurvesGeometry` within drawing blocks, allowing them to leverage the same attribute and curve processing pipelines [source/blender/geometry/intern/transform.cc:69-78]().
For details, see [Grease Pencil and Curves](#11.3).

Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/BKE_curves.hh:156-168](), [source/blender/geometry/intern/transform.cc:47-78]()

## BMesh Editing Kernel

The BMesh kernel is a mesh editing system that operates on a half-edge data structure. This structure provides efficient access to topological relationships between vertices, edges, and faces.

### BMesh Data Structure
BMesh uses a representation where elements like `BMVert`, `BMEdge`, `BMFace`, and `BMLoop` are linked via pointers. This allows for complex topological changes during interactive modeling. The BMesh system is used in "Edit Mode" where the mesh is converted from the standard `Mesh` DNA structure into a `BMesh` for editing.

### Operators and Selection
BMesh operations are exposed through an operator system. Selection state is handled via flags and dedicated selection functions. BMesh also supports a custom data system that mirrors the `CustomData` system used in standard meshes.

For details, see [BMesh Editing Kernel](#11.2).

Sources: [source/blender/blenkernel/intern/mesh.cc:142-143]()

## Attribute System

Blender's attribute system provides a flexible way to store arbitrary data on various domains of geometry (`Point`, `Edge`, `Face`, `Corner`, `Curve`).

### CustomData and AttributeStorage
Historically, Blender used `CustomData` for storing per-element data. The modern system uses `AttributeStorage` [source/blender/blenkernel/intern/mesh.cc:100-100](), which stores generic attributes efficiently. Domains correspond to different topological levels of the underlying geometry.

### Attribute Access API
The system provides a unified access layer via `AttributeAccessor` and `MutableAttributeAccessor` [source/blender/geometry/intern/transform.cc:47-49](). Functions bridge DNA types to C++ types, allowing procedural access to data like UVs, colors, and weights across different geometry types.

For details, see [Mesh and Attribute System](#11.1).

Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/geometry/intern/transform.cc:47-51]()

## Geometry Processing Algorithms

### Realization and Joining
Geometry realization (e.g., in Geometry Nodes) involves flattening instances into a single mesh, curve, or point cloud. Joining operations merge vertex groups, positions, and normals, often requiring coordinate space transformations handled by `math::transform_points` [source/blender/geometry/intern/transform.cc:60-67]().

### Remeshing and Normals
Blender provides various remeshing algorithms and spatial acceleration structures (such as the PBVH for sculpting). Normal processing includes handling custom loop normals and transforming normals during geometry modifications.

For details, see [Geometry Nodes Processing and BLI Foundations](#11.4).

Sources: [source/blender/geometry/intern/transform.cc:60-67]()

## System Architecture Diagram

```mermaid
graph TD
    subgraph "Editor Layer (ED)"
        ED_obj["ed::object (object_transform.cc)"]
    end

    subgraph "Geometry Processing (GEO)"
        GEO_trans["geometry::transform (transform.cc)"]
    end

    subgraph "Kernel Layer (BKE)"
        BKE_mesh["BKE_mesh (mesh.cc)"]
        BKE_curves["BKE_curves (curves_geometry.cc)"]
    end

    subgraph "Data Layer (DNA)"
        Mesh_DNA["Mesh (DNA_mesh_types.h)"]
        Curves_DNA["Curves (DNA_curves_types.h)"]
    end

    ED_obj --> GEO_trans
    GEO_trans --> BKE_mesh
    GEO_trans --> BKE_curves
    
    BKE_mesh -- "manages" --> Mesh_DNA
    BKE_curves -- "manages" --> Curves_DNA
```
**Geometry and Mesh Systems Architecture**
Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/intern/curves_geometry.cc:67-79](), [source/blender/geometry/intern/transform.cc:60-67]()

## Code Entity Relationship Diagram

```mermaid
graph TD
    subgraph "DNA Structures"
        Mesh["Mesh (DNA_mesh_types.h)"]
        Curves["Curves (DNA_curves_types.h)"]
        PointCloud["PointCloud (DNA_pointcloud_types.h)"]
    end

    subgraph "BKE Logic"
        AttrStorage["AttributeStorage (BKE_attribute_storage.hh)"]
        CurvesGeometry["CurvesGeometry (BKE_curves.hh)"]
        MeshRuntime["MeshRuntime (BKE_mesh_runtime.hh)"]
    end

    subgraph "Math & Processing"
        MutableAttrAccessor["MutableAttributeAccessor (BKE_attribute.hh)"]
        TransformPoints["transform_points (GEO_transform.hh)"]
    end

    Mesh *-- AttrStorage : "attribute_storage"
    Mesh *-- MeshRuntime : "runtime"
    CurvesGeometry *-- AttrStorage : "attribute_storage"
    
    MutableAttrAccessor -- "queries" --> AttrStorage
    TransformPoints -- "updates" --> MutableAttrAccessor
```
**Geometry System Code Entities**
Sources: [source/blender/blenkernel/intern/mesh.cc:90-105](), [source/blender/blenkernel/BKE_curves.hh:156-178](), [source/blender/geometry/intern/transform.cc:60-67]()

---

