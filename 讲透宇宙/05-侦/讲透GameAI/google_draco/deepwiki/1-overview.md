<!-- source: DeepWiki mcp.deepwiki.com · repo google/draco · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitignore
- CMakeLists.txt
- README.md
- cmake/draco_install.cmake
- cmake/draco_options.cmake
- cmake/draco_targets.cmake
- docs/_config.yml
- docs/index.md
- javascript/npm/draco3d/README.md
- javascript/npm/draco3dgltf/README.md

</details>



Draco is an open-source library for compressing and decompressing 3D geometric meshes and point clouds. It is designed to improve the storage and transmission of 3D graphics by significantly reducing file sizes without compromising visual fidelity. This enables faster downloads, quicker loading of 3D graphics in browsers, and reduced bandwidth requirements for VR and AR applications.

This wiki provides documentation for the Draco codebase, explaining its architecture, components, and usage.

## Core Architecture

Draco is organized into several key components that handle different aspects of 3D geometry compression and decompression, ranging from core data structures to specialized algorithms like EdgeBreaker.

### System Component Diagram
The following diagram maps high-level system components to their respective implementation areas within the repository.

```mermaid
flowchart TD
    subgraph "Core Library Components"
        Encoder["Encoder Classes<br>src/draco/compression"]
        Decoder["Decoder Classes<br>src/draco/compression"]
        Transcoder["draco_transcoder<br>src/draco/tools"]
        MeshStructures["Mesh Data Structures<br>src/draco/mesh"]
        PointCloudStructures["PointCloud Data Structures<br>src/draco/point_cloud"]
        FormatHandlers["Format I/O<br>src/draco/io"]
    end
    
    subgraph "User Interfaces"
        CLI["Command Line Tools<br>src/draco/tools"]
        CPPApi["C++ API"]
        JSApi["JavaScript API<br>src/draco/javascript"]
    end
    
    subgraph "Third-Party Integrations"
        Maya["Maya Plugin"]
        Unity["Unity Plugin"]
        ThreeJS["THREE.js Integration"]
    end
    
    Input["Input 3D Files<br>(OBJ, PLY, STL, glTF)"] --> FormatHandlers
    FormatHandlers --> Encoder
    Encoder --> DracoFile["Compressed .drc File"]
    DracoFile --> Decoder
    DracoFile --> Transcoder
    Decoder --> OutputMesh["Reconstructed Mesh/PointCloud"]
    Transcoder --> GltfOutput["glTF with Draco compression"]
    
    CLI --> Encoder
    CLI --> Decoder
    CLI --> Transcoder
    CPPApi --> Encoder
    CPPApi --> Decoder
    JSApi --> WebDecoder["draco_decoder.js"]
    
    MeshStructures --- Encoder
    MeshStructures --- Decoder
    PointCloudStructures --- Encoder
    PointCloudStructures --- Decoder
```

Sources: [CMakeLists.txt:92-151](), [javascript/npm/draco3d/README.md:15-29](), [javascript/npm/draco3dgltf/README.md:9-20]()

## Code Organization

The core functionality of Draco is implemented in C++ with interfaces for JavaScript (via Emscripten), command-line tools, and plugins.

### Data Model Entities
The following diagram illustrates the relationship between core C++ classes and the data flow during encoding/decoding.

```mermaid
classDiagram
    class GeometryAttribute {
        +attribute_type()
        +data_type()
        +num_components()
    }
    
    class PointAttribute {
        +indices_map_
        +GetAddress()
    }
    
    class PointCloud {
        +num_points_
        +AddAttribute()
        +attribute(attribute_id)
    }
    
    class Mesh {
        +num_faces_
        +SetFace(face_id, face)
        +GetFace(face_id)
    }
    
    class Encoder {
        +EncodeMeshToBuffer()
        +EncodePointCloudToBuffer()
    }
    
    class Decoder {
        +DecodeMeshFromBuffer()
        +DecodePointCloudFromBuffer()
    }
    
    GeometryAttribute <|-- PointAttribute
    PointCloud o-- PointAttribute : contains
    PointCloud <|-- Mesh
    Encoder ..> PointCloud : processes
    Decoder ..> PointCloud : reconstructs
```

Sources: [src/draco/attributes/geometry_attribute.h:32-150](), [src/draco/attributes/point_attribute.h:35-180](), [CMakeLists.txt:92-106]()

## Compression Pipeline

Draco uses a pipeline approach to compress and decompress 3D geometries, applying different techniques depending on whether the input is a mesh (with connectivity) or a point cloud.

```mermaid
flowchart TD
    subgraph "Compression Pipeline"
        Input["Input 3D Model"] --> ReadMesh["draco::ReadMeshFromFile"]
        ReadMesh --> TypeCheck["Detect Geometry Type"]
        TypeCheck -->|"Mesh"| MeshPrep["Prepare Mesh"]
        TypeCheck -->|"Point Cloud"| AttrEncode["draco::AttributesEncoder"]
        MeshPrep --> ConnEncode["Connectivity Encoding"]
        MeshPrep --> MeshAttrEncode["Mesh Attributes Encoding"]
        ConnEncode --> EdgeBreaker["EdgeBreaker Algorithm"]
        ConnEncode --> Sequential["Sequential Algorithm"]
        EdgeBreaker & Sequential --> Entropy1["Entropy Encoding"]
        MeshAttrEncode & AttrEncode --> Prediction["Prediction Schemes"]
        Prediction --> Quantization["draco::AttributeQuantizationTransform"]
        Quantization --> Entropy2["Attribute Entropy Encoding"]
        Entropy1 & Entropy2 --> Metadata["draco::Metadata"]
        Metadata --> DracoFile["Draco File (.drc)"]
    end
    
    subgraph "Decompression Pipeline"
        DracoFile --> ParseHeader["draco::DecoderBuffer"]
        ParseHeader --> DecodeType["Detect Geometry Type"]
        DecodeType -->|"Mesh"| DecodeConn["Decode Connectivity"]
        DecodeType -->|"Point Cloud"| DecodeAttr["draco::AttributesDecoder"]
        DecodeConn --> DecoderAlgo["EdgeBreaker/Sequential Decoder"]
        DecoderAlgo --> DecodeAttr
        DecodeAttr --> Transform["Apply Attribute Transforms"]
        Transform --> Reconstruct["Reconstruct Geometry"]
        Reconstruct --> Output["Output 3D Model"]
    end
```

Sources: [CMakeLists.txt:93-151](), [javascript/npm/draco3d/README.md:19-27](), [javascript/npm/draco3dgltf/README.md:61-63]()

## Key Features

1.  **Mesh Compression**:
    *   Connectivity encoding using EdgeBreaker or Sequential algorithms.
    *   Attribute compression with prediction and quantization.
2.  **Point Cloud Compression**:
    *   Efficient encoding of position, color, normal, and custom attributes.
    *   kD-tree based point cloud encoding.
3.  **Attribute Compression**:
    *   Supports positions, normals, colors, texture coordinates, and generic attributes.
    *   Configurable quantization levels for precision control (e.g., `NORMAL` quantization defaults to 8 [README.md:121-121]()).
4.  **Format Support**:
    *   Input/Output: OBJ, PLY, STL, and glTF via the `draco_transcoder` [README.md:71-73]().
5.  **Metadata Support**:
    *   Partial support for glTF extensions like `EXT_mesh_features` and `EXT_structural_metadata` [README.md:45-46]().

Sources: [README.md:148-152](), [javascript/npm/draco3d/README.md:19-27](), [cmake/draco_options.cmake:79-86]()

## Platform Support and Integration

Draco is designed to work across multiple platforms. The library can be built as a static or shared library [cmake/draco_install.cmake:63-84]().

*   **Web Integration**: JavaScript and WebAssembly (WASM) decoders are hosted on GStatic for optimized browser caching [README.md:101-107]().
*   **Plugins**: Official support for Maya and Unity plugins [cmake/draco_install.cmake:86-92]().
*   **Node.js**: NPM packages `draco3d` and `draco3dgltf` provide Node.js compatible wrappers for encoding and decoding [javascript/npm/draco3d/README.md:33-36]().

Sources: [README.md:129-133](), [cmake/draco_install.cmake:54-61](), [javascript/npm/draco3dgltf/README.md:9-12]()

## Command Line Tools

Draco includes several executable tools:

| Tool | Purpose |
| :--- | :--- |
| `draco_encoder` | Compresses 3D models (OBJ, PLY) into `.drc` files. |
| `draco_decoder` | Decompresses `.drc` files into OBJ or PLY. |
| `draco_transcoder` | Handles glTF assets, including bitstream-specific features [README.md:75-77](). |

Sources: [cmake/draco_install.cmake:54-61](), [README.md:71-73]()

## Versioning

Draco follows a versioned release cycle. Major updates often include performance improvements (e.g., 200% increase in NPM performance in v1.4.0 [README.md:117-117]()) and security fixes.

*   **Current Version**: 1.5.7 [README.md:17-17]().
*   **Bitstream Compatibility**: The `DRACO_GLTF_BITSTREAM` flag limits features to those defined in the Draco glTF specification [README.md:75-77]().

Sources: [README.md:17-23](), [cmake/draco_options.cmake:119-121]()

---

