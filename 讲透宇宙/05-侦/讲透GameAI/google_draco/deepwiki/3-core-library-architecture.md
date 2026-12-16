<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 3 Core Library Architecture · fetched 2026-11-12 -->

# Core Library Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/draco/attributes/geometry_attribute.h
- src/draco/attributes/geometry_indices.h
- src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_predictor_base.h
- src/draco/compression/decode.cc
- src/draco/compression/point_cloud/point_cloud_decoder.cc
- src/draco/core/bit_utils.h
- src/draco/core/bounding_box.cc
- src/draco/core/bounding_box.h
- src/draco/core/decoder_buffer.h
- src/draco/core/draco_index_type.h
- src/draco/core/macros.h
- src/draco/core/status.h
- src/draco/core/status_test.cc
- src/draco/core/vector_d_test.cc
- src/draco/mesh/corner_table.cc
- src/draco/mesh/corner_table.h
- src/draco/mesh/mesh.h
- src/draco/point_cloud/point_cloud.cc
- src/draco/point_cloud/point_cloud.h

</details>



Draco's core library provides the foundation for efficient 3D geometry compression and decompression. It implements essential data structures and algorithms for processing meshes and point clouds, with support for various attributes like positions, normals, colors, and texture coordinates.

This page provides an overview of the core architecture components, their relationships, and how data flows through the system. For information about specific compression algorithms, see [Mesh and Point Cloud Compression](#3.1). For details about file format handling, see [I/O and Format Support](#3.3).

## System Overview

Draco's architecture is built around a modular design that separates concerns while providing a cohesive pipeline for compression and decompression.

```mermaid
graph TD
    subgraph "Core Library Architecture"
        Core["Core Utilities"]
        Attributes["Attribute System"]
        PointCloud["Point Cloud Representation"]
        Mesh["Mesh Representation"]
        CompressionPC["Point Cloud Compression"]
        CompressionMesh["Mesh Compression"]
        IO["I/O System"]
        Metadata["Metadata Handling"]
    end
    
    Core --> Attributes
    Core --> PointCloud
    Core --> CompressionPC
    Core --> CompressionMesh
    Core --> IO
    Core --> Metadata
    
    Attributes --> PointCloud
    PointCloud --> Mesh
    
    PointCloud --> CompressionPC
    Mesh --> CompressionMesh
    
    CompressionPC --> IO
    CompressionMesh --> IO
    
    Metadata --> PointCloud
    Metadata --> Mesh
```

Sources: [src/draco/point_cloud/point_cloud.h:15-32](), [src/draco/mesh/mesh.h:48-51]()

## Core Utilities

The core module (`src/draco/core/`) provides fundamental utilities and data structures used throughout the library. This includes memory management, error reporting via `Status`, and bit-level stream manipulation.

```mermaid
classDiagram
    class DecoderBuffer {
        -data_: char*
        -pos_: int64_t
        -bit_mode_: bool
        +Init(data, data_size)
        +Decode(out_val)
        +StartBitDecoding(decode_size, out_size)
        +DecodeLeastSignificantBits32(nbits, out_value)
    }
    
    class BitUtils {
        <<Utility>>
        +MostSignificantBit(n)
        +ReverseBits32(n)
        +ConvertSignedIntToSymbol(val)
        +ConvertSymbolToSignedInt(val)
    }
    
    class Status {
        -code_: Code
        -error_msg_: string
        +ok() bool
        +code() Code
        +error_msg_string() string
    }

    class BoundingBox {
        -min_point_: Vector3f
        -max_point_: Vector3f
        +Update(new_point)
        +Size() Vector3f
        +Center() Vector3f
    }
    
    DecoderBuffer -- BitUtils : uses
```

Key utilities include:

| Component | Purpose |
|-----------|---------|
| `DecoderBuffer` | Wrapper around input data providing byte-aligned and bit-aligned decoding [src/draco/core/decoder_buffer.h:30-30]() |
| `Status` | Class for holding return codes and error messages [src/draco/core/status.h:26-26]() |
| `BoundingBox` | Computing axis-aligned bounding boxes for 3D points [src/draco/core/bounding_box.h:23-23]() |
| `BitUtils` | Bit manipulation and symbol mapping for entropy coding [src/draco/core/bit_utils.h:18-19]() |
| `IndexType` | Template for creating strongly typed indices (e.g., `PointIndex`, `FaceIndex`) to prevent logic bugs [src/draco/core/draco_index_type.h:64-64]() |

Sources: [src/draco/core/decoder_buffer.h:30-121](), [src/draco/core/status.h:26-80](), [src/draco/core/bit_utils.h:33-123](), [src/draco/core/draco_index_type.h:15-49](), [src/draco/core/bounding_box.h:23-74]()

## Attribute System

The attribute system manages geometric data such as positions, normals, and texture coordinates. It decouples the raw data storage in buffers from the semantic meaning of the geometry.

```mermaid
classDiagram
    class GeometryAttribute {
        +Type: enum
        -buffer_: DataBuffer*
        -byte_stride_: int64_t
        -byte_offset_: int64_t
        -num_components_: uint8_t
        +Init(attribute_type, buffer, ...)
        +GetValue(att_index, out_data)
        +GetAddress(att_index)
    }
    
    class PointAttribute {
        -indices_map_: IndexMap
        -unique_id_: uint32_t
        +SetIdentityMapping()
        +SetExplicitMapping(num_points)
        +MapValue(point_index)
    }
    
    GeometryAttribute <|-- PointAttribute : Inherits/Extends
```

The attribute system provides:

1.  **GeometryAttribute**: Accesses data stored in a `DataBuffer`. It defines the `Type` (POSITION, NORMAL, COLOR, etc.) and the layout (stride, offset, data type) [src/draco/attributes/geometry_attribute.h:43-73]().
2.  **PointAttribute**: Extends generic attributes to handle the mapping between `PointIndex` and `AttributeValueIndex`. This allows multiple points to share the same attribute value (e.g., for indexed geometry) [src/draco/point_cloud/point_cloud.cc:150-170]().
3.  **Strongly Typed Indices**: Uses `AttributeValueIndex`, `PointIndex`, and `FaceIndex` to ensure type safety during geometry processing [src/draco/attributes/geometry_indices.h:26-35]().

Sources: [src/draco/attributes/geometry_attribute.h:33-73](), [src/draco/attributes/geometry_indices.h:26-47](), [src/draco/point_cloud/point_cloud.cc:134-182]()

## Geometry Representations

Draco uses two primary data structures for representing 3D geometry: `PointCloud` and `Mesh`.

```mermaid
classDiagram
    class PointCloud {
        -num_points_: PointIndex::ValueType
        -attributes_: vector<unique_ptr<PointAttribute>>
        -named_attribute_index_: array<vector<int>>
        +NumPoints()
        +AddAttribute(pa)
        +GetNamedAttribute(type)
    }
    
    class Mesh {
        -faces_: IndexTypeVector<FaceIndex, Face>
        -attribute_data_: vector<AttributeData>
        +AddFace(face)
        +SetNumFaces(num_faces)
        +CornerToPointId(ci)
    }
    
    PointCloud <|-- Mesh : Inherits
```

### Point Cloud
The `PointCloud` class is the base representation. It stores a collection of points, where each point is associated with one or more `PointAttribute` objects [src/draco/point_cloud/point_cloud.h:32-32](). It tracks attributes by unique IDs and by semantic types [src/draco/point_cloud/point_cloud.cc:56-100]().

### Mesh
The `Mesh` class extends `PointCloud` by adding connectivity data in the form of faces (triangles) [src/draco/mesh/mesh.h:51-51](). 
- **Faces**: A collection of `PointIndex` triplets [src/draco/mesh/mesh.h:53-53]().
- **Attribute Element Types**: Meshes can define if an attribute is per-vertex, per-corner, or per-face [src/draco/mesh/mesh.h:37-46]().
- **Traversal**: Provides utilities like `CornerToPointId` to navigate the relationship between face corners and point data [src/draco/mesh/mesh.h:142-152]().

Sources: [src/draco/point_cloud/point_cloud.cc:27-100](), [src/draco/mesh/mesh.h:37-152]()

## Compression and I/O

The core architecture supports a modular compression pipeline. While the specific algorithms are detailed in child pages, the architecture defines the interfaces for:

- **Encoding/Decoding**: High-level entry points for converting between geometry objects and compressed bitstreams.
- **Prediction Schemes**: Frameworks for reducing data entropy before entropy coding (e.g., Parallelogram prediction) [src/draco/compression/attributes/prediction_schemes/mesh_prediction_scheme_geometric_normal_predictor_base.h:25-25]().
- **Format Support**: I/O components for reading/writing standard formats like OBJ, PLY, and glTF [src/draco/mesh/mesh.h:26-31]().

For details, see [Mesh and Point Cloud Compression](#3.1) and [I/O and Format Support](#3.3).

Sources: [src/draco/compression/decode.cc:20-40](), [src/draco/compression/point_cloud/point_cloud_decoder.cc:20-50]()

## Summary

The Draco core library provides a robust, type-safe framework for 3D data. By separating attributes from connectivity and providing optimized stream buffers, it enables high-performance compression across various platforms.

Sources: [src/draco/core/draco_index_type.h:15-20](), [src/draco/mesh/mesh.h:48-51](), [src/draco/point_cloud/point_cloud.h:32-32]()

---

