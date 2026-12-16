# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/README.md](client/README.md)
- [exporter/README.md](exporter/README.md)
- [header.png](header.png)
- [proto/README.md](proto/README.md)

</details>



The Earth Reverse Engineering repository is a system designed to reverse-engineer Google Earth's 3D satellite mode. It allows users to view and export 3D geographical data from Google's servers without using photogrammetry or graphics debuggers.

## Purpose and Scope

This project focuses on reverse-engineering undocumented parts of Google Earth's 3D satellite mode, including:
- URL structures used to request data
- Octree data structures and conversion from geographic coordinates
- Protobuf formats of assets and metadata
- Postprocessing steps (e.g., unpacking of meshes and textures)

For information about building and running the 3D client, see [Client](#3), and for details on exporting 3D models, see [Exporter](#4).

Sources: [README.md:3-11]()

## System Architecture

The system consists of several interconnected components that work together to retrieve, process, and visualize terrain data from Google's servers.

### System Components Diagram

```mermaid
graph TD
    subgraph "Core Components"
        client["Client Renderer (main.cpp)"]
        exporter["OBJ Exporter (dump_obj.js)"]
        proto["Protocol Definitions (rocktree.proto)"]
    end
    
    subgraph "External Services"
        googleEarth["Google Earth Servers (kh.google.com)"]
    end
    
    subgraph "Client Components"
        renderer["3D Renderer"]
        downloader["Data Downloader (rocktree_http.h)"]
        dataProcessor["Data Processor (rocktree_decoder.h)"]
    end
    
    subgraph "Data Structures"
        rocktree["Rocktree Octree Structure"]
        planetoid["PlanetoidMetadata"]
        bulkMeta["BulkMetadata"]
        nodeData["NodeData"]
    end
    
    googleEarth --> downloader
    client --> renderer
    client --> downloader
    client --> dataProcessor
    exporter --> downloader
    
    downloader --> planetoid
    downloader --> bulkMeta
    downloader --> nodeData
    
    proto --> dataProcessor
    
    planetoid --> rocktree
    bulkMeta --> rocktree
    nodeData --> rocktree
    
    dataProcessor --> renderer
    rocktree --> renderer
    rocktree --> exporter
```

Sources: [README.md:12-14](), [client/README.md:1-4](), [exporter/README.md:1-4](), [proto/README.md:1-1]()

## Data Flow and Processing

The system obtains and processes 3D data through a series of steps, following a hierarchical data structure known as an octree.

### Data Processing Flow

```mermaid
flowchart LR
    subgraph "Data Retrieval"
        A["Request PlanetoidMetadata"]
        B["Request BulkMetadata"]
        C["Request NodeData"]
    end
    
    subgraph "Data Processing"
        D["Parse Protobuf Data"]
        E["Process Meshes"]
        F["Process Textures"]
    end
    
    subgraph "Output"
        G["Render in 3D Viewer"]
        H["Export as OBJ"]
    end
    
    A --> B
    B --> C
    C --> D
    D --> E
    D --> F
    E --> G
    F --> G
    E --> H
    F --> H
```

Sources: [README.md:19-35](), [README.md:38-62]()

## Octree Data Structure

The geographical data is organized in an octree hierarchical structure, allowing for efficient storage and retrieval of different detail levels.

### Octree Structure

```mermaid
graph TD
    Root["PlanetoidMetadata"] --> BulkRoot["Root BulkMetadata"]
    BulkRoot --> Bulk1["BulkMetadata 1"]
    BulkRoot --> Bulk2["BulkMetadata 2"]
    BulkRoot --> BulkDots["..."]
    BulkRoot --> Bulk8["BulkMetadata 8"]
    
    Bulk1 --> Node1["NodeData"]
    Bulk1 --> SubBulk1["Sub-BulkMetadata"]
    
    Node1 --> Mesh1["Mesh (XYZ, UV, mask, normals)"]
    Node1 --> Textures1["Textures (JPG, CRN-DXT1)"]
```

Sources: [README.md:40-41](), [README.md:42-45](), [README.md:54-57]()

## Main Components

### Client

The client component is a C++ application that renders 3D geographical data fetched from Google Earth. It's available in two versions:
- Native application (tested on macOS)
- WebAssembly (both single-threaded and multi-threaded versions)

The client handles:
- Fetching data from Google's servers
- Parsing Protobuf data
- Processing meshes and textures
- 3D rendering with camera controls (Mouse, W, A, S, D, and Shift key for boost)

Sources: [client/README.md:1-17](), [client/README.md:9-10]()

### Exporter

The exporter component is a JavaScript application that extracts 3D models from Google Earth and saves them in OBJ format with associated textures (BMP and JPG). It can:
- Convert latitude and longitude to octant paths
- Dump 3D models at different levels of detail
- Optionally dump raw data and JSON

Octants can be found in several ways:
- Using the provided `lat_long_to_octant.js` script
- Using third-party utilities that take bounding box coordinates
- Manually by examining network requests in the browser's developer tools

Sources: [exporter/README.md:1-25]()

### Protocol Buffer Definitions

The Protocol Buffer definitions (in `rocktree.proto`) define the data structures used to decode the data from Google Earth's servers. Some data is still packed after decoding protobuf, requiring additional post-processing steps defined in `rocktree_decoder.h` and `rocktree_ex.h`.

Sources: [proto/README.md:1-1]()

## Data Communication

### URL Structure

The system communicates with Google's servers using a specific URL structure to request different types of data:

```
"https://kh.google.com/rt/🅐/🅑"
 - 🅐: planet
       - "earth"
       - "mars"
       - ...
 - 🅑: resource
       - "PlanetoidMetadata"
       - "BulkMetadata/pb=!1m2!1s❶!2u❷"
          - ❶: octant path
          - ❷: epoch
       - "NodeData/pb=!1m2!1s❸!2u❹!2e❺(!3u❻)!4b0"
          - ❸: octant path
          - ❹: epoch
          - ❺: texture format
          - ❻: imagery epoch (sometimes)
```

Sources: [README.md:19-35]()

### Resource Roles and Data Flow

The following table explains the role of each resource type in the system:

| Resource | Role | Contains |
|----------|------|----------|
| PlanetoidMetadata | Points to first BulkMetaData | Root epoch information |
| BulkMetaData | Points to other BulkMetaData and NodeData | Oriented Bounding Box (OBB), epochs of underlying resources |
| NodeData | Contains actual 3D data | Meshes (packed XYZ, UV, octant mask, normals), Textures (JPG, CRN-DXT1) |

Sources: [README.md:42-45](), [README.md:54-61]()

### Versioning

BulkMetaData and NodeData are versioned using epoch numbers:
- PlanetoidMetadata provides the epoch of the first BulkMetaData
- BulkMetaData provides epochs of underlying resources
- The current version of a resource can be determined recursively

Sources: [README.md:47-51]()

## Implementation Status

The project has successfully implemented:
- A Flycam client (C++, both native and WebAssembly)
- A Model exporter (JS, works without photogrammetry or graphics debuggers)

These components have been tested with various regions and cities, allowing users to view and extract 3D geographical data from Google Earth.

Sources: [README.md:5-14]()

---

# Page: System Architecture

# System Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/main.cpp](client/main.cpp)
- [header.png](header.png)
- [proto/README.md](proto/README.md)
- [proto/rocktree.proto](proto/rocktree.proto)

</details>



This page documents the high-level architecture of the Earth Reverse Engineering system, which enables retrieval, processing, and visualization of 3D geographical data from Google Earth's servers. It covers the major components, their relationships, and the data flow through the system. For detailed information about the Octree Data Structure used to organize geographical data, see [Octree Data Structure](#2.1). For URL structure details, see [URL Structure and Data Retrieval](#2.2).

## High-Level Architecture Overview

The Earth Reverse Engineering project consists of several key components that work together to retrieve, process, and visualize 3D terrain data.

**Architecture Diagram**
```mermaid
graph TD
    subgraph "Core Components"
        client["Client Renderer (main.cpp)"]
        exporter["OBJ Exporter (dump_obj.js)"]
        proto["Protocol Definitions (rocktree.proto)"]
    end
    
    subgraph "External Services"
        googleEarth["Google Earth Servers"]
    end
    
    subgraph "Client Components"
        renderer["3D Renderer (OpenGL)"]
        downloader["Data Downloader (rocktree_http.h)"]
        dataProcessor["Data Processor (rocktree_ex.h)"]
    end
    
    subgraph "Data Structures"
        rocktree["Rocktree Octree Structure"]
        planetoid["PlanetoidMetadata"]
        bulkMeta["BulkMetadata"]
        nodeData["NodeData"]
    end
    
    googleEarth --> downloader
    client --> renderer
    client --> downloader
    client --> dataProcessor
    exporter --> downloader
    
    downloader --> planetoid
    downloader --> bulkMeta
    downloader --> nodeData
    
    proto --> dataProcessor
    
    planetoid --> rocktree
    bulkMeta --> rocktree
    nodeData --> rocktree
    
    dataProcessor --> renderer
    rocktree --> renderer
    rocktree --> exporter
```

Sources: [README.md:5-15](), [client/main.cpp:30-45](), [proto/rocktree.proto:1-5]()

The system consists of these main components:

1. **Client Renderer**: A C++ application that renders 3D geographical data retrieved from Google Earth servers. It handles user input, camera movement, frustum culling, and rendering of 3D meshes.

2. **Data Downloader**: Handles HTTP requests to Google Earth servers to retrieve various types of data (PlanetoidMetadata, BulkMetadata, NodeData).

3. **Data Processor**: Processes protobuf-encoded data and post-processes meshes and textures.

4. **Protocol Definitions**: Defines the structure of data exchanged with Google Earth servers using Protocol Buffers.

5. **OBJ Exporter**: Allows exporting 3D models from Google Earth in OBJ format.

## Data Flow and Processing

The system retrieves and processes 3D data through a hierarchical workflow that follows the octree data structure.

**Data Flow Diagram**
```mermaid
flowchart LR
    subgraph "Data Retrieval"
        A["getPlanetoid()"]
        B["getBulk()"]
        C["getNode()"]
    end
    
    subgraph "Data Processing"
        D["populatePlanetoid()"]
        E["processMeshes()"]
        F["processTextures()"]
    end
    
    subgraph "Rendering"
        G["drawPlanet()"]
        H["bufferMesh()"]
        I["bindAndDrawMesh()"]
    end
    
    A --> D
    D --> B
    B --> C
    C --> E
    C --> F
    E --> H
    F --> H
    H --> I
    I --> G
```

Sources: [client/main.cpp:31-45](), [client/main.cpp:93-405]()

The data flow process works as follows:

1. **Initial Request**: The system begins by requesting the `PlanetoidMetadata` for the planet (e.g., Earth).
   
2. **Metadata Processing**: After receiving the planetoid metadata, the system populates the root `BulkMetadata` node of the octree.
   
3. **Recursive Data Retrieval**: The system recursively traverses the octree, requesting additional `BulkMetadata` and `NodeData` as needed.
   
4. **Mesh and Texture Processing**: When `NodeData` is received, meshes and textures are decoded and processed.
   
5. **Rendering**: Processed meshes and textures are buffered into GPU memory and rendered based on the camera position and view frustum.

The client implements a level-of-detail (LOD) system that selects the appropriate detail level based on the distance from the camera to each node, ensuring efficient rendering.

## Component Relationships

The following diagram illustrates the key files and their relationships within the codebase:

**Component Relationship Diagram**
```mermaid
graph LR
    subgraph "Client Components"
        main["main.cpp"]
        rocktreeTypes["rocktree_types.h"]
        rocktreeEx["rocktree_ex.h"]
        rocktreeUtil["rocktree_util.h"]
        rocktreeHttp["rocktree_http.h"]
    end
    
    subgraph "Protocol Definitions"
        proto["rocktree.proto"]
    end
    
    subgraph "Exporter Components"
        dumpObj["dump_obj.js"]
        latLongToOctant["lat_long_to_octant.js"]
    end
    
    main --> rocktreeTypes
    main --> rocktreeEx
    main --> rocktreeUtil
    rocktreeUtil --> rocktreeHttp
    rocktreeEx --> proto
    dumpObj --> latLongToOctant
```

Sources: [client/main.cpp:23-24](), [proto/README.md:1-2]()

## Rendering Pipeline

The client's rendering pipeline manages the process of fetching, processing, and displaying 3D data:

**Rendering Pipeline Diagram**
```mermaid
flowchart TD
    Start["Start drawPlanet()"] --> CheckData{"Planetoid Downloaded?"}
    CheckData -->|"No"| End["End"]
    CheckData -->|"Yes"| UpdateCamera["Update Camera Position"]
    
    UpdateCamera --> CalculateMatrices["Calculate View & Projection Matrices"]
    CalculateMatrices --> GetFrustum["Calculate Frustum Planes"]
    
    GetFrustum --> CullingLOD["Perform Frustum Culling & LOD Selection"]
    CullingLOD --> DownloadNodes["Request Missing Node Downloads"]
    DownloadNodes --> UnbufferObsolete["Unbuffer Obsolete Nodes"]
    UnbufferObsolete --> PurgeObsolete["Purge Obsolete Bulks"]
    
    PurgeObsolete --> RenderNodes["Render Visible Nodes"]
    RenderNodes --> End
```

Sources: [client/main.cpp:93-405]()

The rendering pipeline performs these key steps:

1. **Camera Update**: Processes user input to update the camera position and orientation.
   
2. **Frustum Calculation**: Computes the view frustum planes for culling.
   
3. **Node Selection**: Determines which nodes to render based on the view frustum and level-of-detail criteria.
   
4. **Data Requests**: Initiates downloads for missing node data.
   
5. **Resource Management**: Unbuffers obsolete nodes and purges obsolete bulk data to conserve memory.
   
6. **Rendering**: Buffers and renders visible nodes.

## Resource Management

The system employs a sophisticated resource management strategy to ensure efficient memory use while maintaining visual quality.

**Resource Management Table**

| Resource Type | Management Strategy | Implementation |
|---------------|---------------------|----------------|
| Bulk Metadata | Purge obsolete bulks | Post-order DFS traversal to identify and remove bulks no longer in view |
| Node Data | Unbuffer obsolete nodes | Remove meshes and textures from memory for nodes no longer visible |
| GPU Buffers | On-demand buffering | Buffer meshes only when needed for rendering |
| Texture Memory | Format selection | Choose appropriate texture format based on capabilities |

Sources: [client/main.cpp:298-357]()

The system implements a "buffer on demand" approach where 3D meshes are only loaded into GPU memory when they're about to be rendered. This is managed in the `drawPlanet()` function:

```
for (auto kv = potential_nodes.rbegin(); kv != potential_nodes.rend(); ++kv) {
    auto node = kv->second;
    // buffer, bind, draw
    for (auto &mesh : node->meshes) {
        if (!mesh.buffered) bufferMesh(mesh);
        bindAndDrawMesh(mesh, mask_map[full_path], ctx);
    }
}
```

Sources: [client/main.cpp:376-404]()

## Build System and Platform Support

The system is designed to support both native and WebAssembly builds, allowing it to run on desktop platforms and in web browsers.

**Platform Support Table**

| Platform | Graphics API | Build System | Entry Point |
|----------|--------------|--------------|------------|
| Desktop (Windows/Linux) | OpenGL 2.1+ via GLAD | Native compiler | main() function |
| Desktop (macOS) | OpenGL 2.1+ | Native compiler | main() function |
| Web Browsers | WebGL 1.0 (GLES2) | Emscripten | emscripten_set_main_loop_arg() |

Sources: [client/main.cpp:7-18](), [client/main.cpp:429-494]()

The main loop is implemented differently based on the platform:

```cpp
#ifdef EMSCRIPTEN
    emscripten_set_main_loop_arg([](void* _ctx){	
        auto ctx = (gl_ctx_t *)_ctx;
        mainloop(*ctx);
    }, (void *)ctx, 0, 1);
#else
    while (!quit) mainloop(*ctx);
#endif
```

Sources: [client/main.cpp:478-486]()

This architecture allows the same core code to run both natively on desktop platforms and compiled to WebAssembly for web browsers.

---

# Page: Octree Data Structure

# Octree Data Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/rocktree_ex.h](client/rocktree_ex.h)
- [client/rocktree_types.h](client/rocktree_types.h)
- [header.png](header.png)
- [proto/README.md](proto/README.md)

</details>



## Purpose and Scope

This document details the octree data structure used in the Earth Reverse Engineering project for organizing geographical data. The octree forms the fundamental hierarchical organization mechanism for all 3D satellite data retrieved from Google Earth servers. This page focuses on the data structure implementation and relationships between different components of the octree. For information about how data is retrieved using this structure, see [URL Structure and Data Retrieval](#2.2).

Sources: [README.md:38-46]()

## Octree Fundamentals

An octree is a tree data structure where each internal node has exactly eight children, making it the 3D equivalent of a quadtree. In the context of geographical data, the octree efficiently organizes 3D terrain and building data at various levels of detail.

```mermaid
graph TD
    subgraph "Octree Division Concept"
        Root["Root Cube"] --> O1["Octant 1"]
        Root --> O2["Octant 2"]
        Root --> O3["Octant 3"]
        Root --> O4["Octant 4"]
        Root --> O5["Octant 5"]
        Root --> O6["Octant 6"]
        Root --> O7["Octant 7"]
        Root --> O8["Octant 8"]
        
        O1 --> O1_1["Octant 1-1"]
        O1 --> O1_2["Octant 1-2"]
        O1 --> O1_dots["..."]
        O1 --> O1_8["Octant 1-8"]
    end
```

Sources: [README.md:38-41]()

## Three-Tier Resource Hierarchy

The Earth Reverse Engineering project organizes geographical data in a three-tier resource hierarchy within the octree structure.

```mermaid
graph TD
    PM["PlanetoidMetadata"] -->|"points to"| RBM["Root BulkMetadata"]
    RBM -->|"points to"| BM1["BulkMetadata 1"]
    RBM -->|"points to"| BM2["BulkMetadata 2"]
    RBM -->|"points to"| BMx["..."]
    RBM -->|"points to"| BM8["BulkMetadata 8"]
    
    BM1 -->|"points to"| ND1["NodeData 1"]
    BM1 -->|"points to"| ND2["NodeData 2"]
    BM1 -->|"points to"| BM1_1["Sub BulkMetadata"]
    
    ND1 -->|"contains"| Mesh["Meshes"]
    ND1 -->|"contains"| Tex["Textures"]
```

1. **PlanetoidMetadata**: Serves as the root of the octree, containing information about the planet (like its radius) and pointing to the first BulkMetadata.

2. **BulkMetadata**: Acts as internal nodes in the octree. Each BulkMetadata can point to:
   - Other BulkMetadata nodes (for deeper levels of the octree)
   - NodeData entities containing actual 3D data
   
3. **NodeData**: Contains the actual 3D asset data:
   - Meshes (vertices, indices, UV coordinates)
   - Textures (in JPG or CRN-DXT1 format)

Sources: [README.md:42-45](), [client/rocktree_types.h:9-109]()

## Code Implementation

The octree is implemented through the `rocktree_t` structure and its nested components:

```mermaid
classDiagram
    class rocktree_t {
        +float radius
        +bulk_t* root_bulk
        +PlanetoidMetadata _metadata
        +bool downloaded
    }
    
    class bulk_t {
        +BulkMetadataRequest request
        +dl_state dl_state
        +bulk_t* parent
        +Vector3f head_node_center
        +BulkMetadata _metadata
        +int busy_ctr
        +map~string, node_t~ nodes
        +map~string, bulk_t~ bulks
    }
    
    class node_t {
        +NodeDataRequest request
        +bool can_have_data
        +dl_state dl_state
        +bulk_t* parent
        +float meters_per_texel
        +OrientedBoundingBox obb
        +NodeData _data
        +Matrix4d matrix_globe_from_mesh
        +vector~mesh_t~ meshes
    }
    
    class mesh_t {
        +vector~uint8_t~ vertices
        +vector~uint16_t~ indices
        +Vector2f uv_offset
        +Vector2f uv_scale
        +vector~uint8_t~ texture
        +texture_format texture_format
        +int texture_width
        +int texture_height
        +GLuint buffers
        +bool buffered
    }
    
    rocktree_t "1" *-- "1" bulk_t : contains
    bulk_t "1" *-- "many" bulk_t : contains
    bulk_t "1" *-- "many" node_t : contains
    node_t "1" *-- "many" mesh_t : contains
```

The `rocktree_t` structure maintains a pointer to the root `bulk_t`, which represents the root BulkMetadata. Each `bulk_t` can contain multiple child `bulk_t` objects and `node_t` objects, representing the internal and leaf nodes of the octree, respectively.

Sources: [client/rocktree_types.h:9-109]()

## Octant Paths and Hierarchical Addressing

Every node in the octree is identified by an octant path, which is a string of digits (0-7) that uniquely identifies the node's position in the octree hierarchy.

```mermaid
graph TD
    subgraph "Octant Path Addressing"
        R["Root (empty path)"] --> O0["Octant 0"]
        R --> O1["Octant 1"]
        R --> O2["Octant 2"]
        R --> Od["..."]
        R --> O7["Octant 7"]
        
        O0 --> O00["Octant 00"]
        O0 --> O01["Octant 01"]
        O0 --> O02["Octant 02"]
        O0 --> O0d["..."]
        O0 --> O07["Octant 07"]
        
        O00 --> O000["Octant 000"]
        O00 --> O001["Octant 001"]
        O00 --> O00d["..."]
    end
```

Each digit in the path represents a specific octant choice at each level of the tree:
- The empty path `""` represents the root
- A path like `"012"` represents:
  - Take octant 0 from the root
  - Take octant 1 from the previous node
  - Take octant 2 from the previous node

Sources: [README.md:27-29](), [client/rocktree_ex.h:5-55]()

## Versioning with Epochs

The octree data structure incorporates versioning through epoch numbers:

```mermaid
graph LR
    subgraph "Versioning Mechanism"
        PM["PlanetoidMetadata"] -->|"provides epoch for"| RBM["Root BulkMetadata"]
        RBM -->|"provides epochs for"| Child["Child Resources"]
        Child -->|"recursively determine"| Current["Current Version"]
    end
```

- PlanetoidMetadata provides the epoch of the first BulkMetadata
- Each BulkMetadata provides epochs for its underlying resources
- The current version of any resource can be determined recursively
- Both BulkMetadata and NodeData are versioned using epoch numbers

This versioning mechanism ensures that the client always fetches the most up-to-date data, and can handle changes to the geographical data over time.

Sources: [README.md:47-51]()

## Data Population Process

The creation and population of the octree happens through three main functions:

1. **populatePlanetoid**: Initializes the root of the octree with PlanetoidMetadata
   ```
   - Creates the root bulk
   - Sets the planet radius
   - Marks the planetoid as downloaded
   ```

2. **populateBulk**: Processes BulkMetadata to create child nodes and bulks
   ```
   - Creates node_t objects for nodes with data
   - Creates bulk_t objects for deeper octree levels
   - Sets up request parameters for child resources
   ```

3. **populateNode**: Processes NodeData to extract mesh and texture information
   ```
   - Unpacks indices, vertices, and texture coordinates
   - Processes texture data (JPG or CRN-DXT1)
   - Sets up GPU buffers for rendering
   ```

Sources: [client/rocktree_ex.h:5-133]()

## Node Data Content

NodeData contains the actual 3D assets represented as meshes and textures:

```mermaid
graph TD
    subgraph "NodeData Structure"
        ND["NodeData"] --> M["Meshes"]
        ND --> MTM["Matrix (globe_from_mesh)"]
        
        M --> V["Vertices (packed XYZ)"]
        M --> I["Indices"]
        M --> UV["UV Coordinates"]
        M --> OM["Octant Mask"]
        M --> N["Normals"]
        M --> T["Textures"]
        
        T --> JPG["JPG Format"]
        T --> CRN["CRN-DXT1 Format"]
    end
```

1. **Meshes**: 
   - Packed XYZ coordinates (vertices)
   - Indices defining triangles
   - UV coordinates for texturing
   - Octant mask for octree-based culling
   - Normal vectors for lighting

2. **Textures**:
   - JPG format for standard textures
   - CRN-DXT1 format for compressed textures

3. **Transformation Matrix**:
   - Matrix for transforming from mesh-local coordinates to globe coordinates

Sources: [README.md:53-57](), [client/rocktree_types.h:44-66](), [client/rocktree_ex.h:69-133]()

## Download States and Resource Management

The octree implementation includes resource management through download states:

| Download State | Value | Description |
|----------------|-------|-------------|
| dl_state_stub | 1 | Resource is known but not yet downloaded |
| dl_state_downloading | 2 | Resource is currently being downloaded |
| dl_state_downloaded | 4 | Resource has been successfully downloaded |

Both `bulk_t` and `node_t` structures implement methods to manage these states:
- `setNotDownloadedYet()`
- `setStartedDownloading()`
- `setFinishedDownloading()`
- `setFailedDownloading()`
- `setDeleted()`

Additionally, a `busy_ctr` counter in `bulk_t` tracks how many child resources are currently being downloaded, allowing for efficient resource management and cleanup.

Sources: [client/rocktree_types.h:3-43](), [client/rocktree_types.h:69-95]()

## BulkMetadata Oriented Bounding Box

Each node in the octree has an Oriented Bounding Box (OBB) that defines its spatial extent:

```mermaid
graph TD
    subgraph "Oriented Bounding Box"
        BMD["BulkMetadata"] -->|"contains"| OBB["OrientedBoundingBox"]
        OBB -->|"used for"| SC["Spatial Culling"]
        OBB -->|"used for"| LO["Lat/Long to Octant Conversion"]
    end
```

The OBB serves two main purposes:
1. Defining the spatial extent of a node for culling during rendering
2. Converting between latitude/longitude coordinates and octant paths

This spatial indexing is a crucial part of the octree's efficiency, allowing the system to quickly determine which octree nodes contain the geographical features of interest.

Sources: [README.md:58-62](), [client/rocktree_types.h:45]()

## Summary

The octree data structure in the Earth Reverse Engineering project provides an efficient way to organize, retrieve, and render geographical data at multiple levels of detail. The implementation consists of three main resource types (PlanetoidMetadata, BulkMetadata, and NodeData) organized in a hierarchical octree, with proper versioning through epochs. The structure allows for efficient spatial queries, level-of-detail selection, and resource management.

Sources: [README.md:38-62](), [client/rocktree_types.h:9-109](), [client/rocktree_ex.h:5-133]()

---

# Page: URL Structure and Data Retrieval

# URL Structure and Data Retrieval

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [client/http.h](client/http.h)
- [client/rocktree_http.h](client/rocktree_http.h)
- [client/rocktree_util.h](client/rocktree_util.h)
- [header.png](header.png)
- [proto/README.md](proto/README.md)

</details>



This page documents the URL structure used by the Earth Reverse Engineering project to request data from Google Earth's servers and explains how the client fetches and processes this data. The system communicates with Google's servers to retrieve different types of 3D geographical data organized in an octree structure. For information about the octree data structure itself, see [Octree Data Structure](#2.1).

## URL Structure Overview

The system uses a consistent URL pattern to request different types of data from Google's servers. All requests are made to a base URL followed by a planet type and a resource type with various parameters.

**URL Structure Diagram**

```mermaid
graph TD
    BaseURL["Base URL: kh.google.com/rt/"] --> PlanetType["Planet Type"]
    PlanetType --> ResourceType["Resource Type"]
    
    PlanetType --- Earth["earth"]
    PlanetType --- Mars["mars"]
    PlanetType --- Other["..."]
    
    ResourceType --- PM["PlanetoidMetadata"]
    ResourceType --- BM["BulkMetadata/pb=!1m2!1s{octant_path}!2u{epoch}"]
    ResourceType --- ND["NodeData/pb=!1m2!1s{octant_path}!2u{epoch}!2e{texture_format}(!3u{imagery_epoch})!4b0"]
```

Sources: [README.md:16-35]()

### Resource Types

| Resource Type | URL Format | Description | Parameters |
|--------------|------------|------------|------------|
| PlanetoidMetadata | `PlanetoidMetadata` | Initial metadata about the planet, contains the entry point to the octree | None |
| BulkMetadata | `BulkMetadata/pb=!1m2!1s{octant_path}!2u{epoch}` | Metadata about a specific octant, contains pointers to other BulkMetadata and NodeData | octant_path, epoch |
| NodeData | `NodeData/pb=!1m2!1s{octant_path}!2u{epoch}!2e{texture_format}(!3u{imagery_epoch})!4b0` | Actual 3D data (meshes and textures) for a specific octant | octant_path, epoch, texture_format, [imagery_epoch] |

Parameters explained:
- `octant_path`: Path in the octree hierarchy (e.g., "0", "02", "021")
- `epoch`: Version number of the data
- `texture_format`: Format of the textures (e.g., 1 for JPG, 6 for CRN_DXT1)
- `imagery_epoch`: Optional parameter specifying the imagery version

Sources: [README.md:16-35](), [client/rocktree_util.h:45-83]()

## URL Construction

The codebase constructs URLs for different resource types using specific functions that format the URL with the required parameters.

**URL Construction Implementation**

```mermaid
flowchart LR
    subgraph "PlanetoidMetadata"
        PM["fetchData(\"PlanetoidMetadata\", i, thunk)"]
    end
    
    subgraph "BulkMetadata"
        BM1["char *url_buf = new char[200]"] --> 
        BM2["sprintf(url_buf, \"BulkMetadata/pb=!1m2!1s%s!2u%d\", path, epoch)"] --> 
        BM3["fetchData(url_buf, i, thunk)"]
    end
    
    subgraph "NodeData"
        ND1["char *url_buf = new char[200]"] --> 
        ND2["sprintf(url_buf, \"NodeData/pb=!1m2!1s%s!2u%d!2e%d!4b0\" or with imagery_epoch)"] --> 
        ND3["fetchData(url_buf, i, thunk)"]
    end
```

Sources: [client/rocktree_util.h:104](), [client/rocktree_util.h:162-165](), [client/rocktree_util.h:227-233]()

### PlanetoidMetadata URL
The URL for PlanetoidMetadata is simply "PlanetoidMetadata", appended to the base URL:
```
https://kh.google.com/rt/earth/PlanetoidMetadata
```

### BulkMetadata URL
For BulkMetadata, the URL is constructed using the `sprintf` function in the `getBulk` method:
```c
sprintf(url_buf, "BulkMetadata/pb=!1m2!1s%s!2u%d", path, epoch);
```

Example URL:
```
https://kh.google.com/rt/earth/BulkMetadata/pb=!1m2!1s021!2u2748
```

### NodeData URL
For NodeData, the URL is constructed based on whether an imagery epoch is required:
```c
if (!req.has_imagery_epoch()) {		
    sprintf(url_buf, "NodeData/pb=!1m2!1s%s!2u%d!2e%d!4b0", path, req.node_key().epoch(), req.texture_format());
} else {
    sprintf(url_buf, "NodeData/pb=!1m2!1s%s!2u%d!2e%d!3u%d!4b0", path, req.node_key().epoch(), req.texture_format(), req.imagery_epoch());
}
```

Example URL:
```
https://kh.google.com/rt/earth/NodeData/pb=!1m2!1s021!2u2748!2e6!4b0
```

Sources: [client/rocktree_util.h:227-233]()

## Data Retrieval Functions

The system implements three main functions for requesting different types of data from Google's servers. Each function constructs the appropriate URL and delegates the actual HTTP request to a common `fetchData` function.

**Data Retrieval Functions**

```mermaid
classDiagram
    class getPlanetoid {
        +void getPlanetoid(std::function<void(std::unique_ptr<PlanetoidMetadata>)> cb)
        -Uses fetchData("PlanetoidMetadata", i, thunk)
    }
    
    class getBulk {
        +void getBulk(BulkMetadataRequest req, rocktree_t::bulk_t *b, std::function<void(std::unique_ptr<BulkMetadata>)> cb)
        -Constructs URL with octant path and epoch
        -Uses fetchData(url_buf, i, thunk)
    }
    
    class getNode {
        +void getNode(NodeDataRequest req, rocktree_t::node_t *n, std::function<void(std::unique_ptr<NodeData>)> cb)
        -Constructs URL with octant path, epoch, texture format
        -Optionally includes imagery epoch
        -Uses fetchData(url_buf, i, thunk)
    }
    
    class fetchData {
        +void fetchData(const char* path, int i, void (*thunk)(int i, int error, uint8_t *d, size_t l))
        -Platform-specific HTTP implementation
        -Caching logic for native builds
    }
    
    getPlanetoid --> fetchData: uses
    getBulk --> fetchData: uses
    getNode --> fetchData: uses
```

Sources: [client/rocktree_util.h:84-105](), [client/rocktree_util.h:114-180](), [client/rocktree_util.h:183-250]()

### getPlanetoid Function
The `getPlanetoid` function fetches the PlanetoidMetadata, which contains information about the planet and serves as the entry point to the octree structure:

```c
void getPlanetoid(std::function<void(std::unique_ptr<PlanetoidMetadata>)> cb)
```

This function creates a callback handler and calls `fetchData` with the URL "PlanetoidMetadata". When the data is received, it parses the protobuf message and passes the result to the provided callback.

Sources: [client/rocktree_util.h:84-105]()

### getBulk Function
The `getBulk` function retrieves BulkMetadata for a specific octant:

```c
void getBulk(BulkMetadataRequest req, rocktree_t::bulk_t *b, std::function<void(std::unique_ptr<BulkMetadata>)> cb)
```

It constructs a URL using the octant path and epoch from the request, then calls `fetchData`. Upon receiving the data, it processes the BulkMetadata protobuf and populates the provided `bulk_t` object.

Sources: [client/rocktree_util.h:114-180]()

### getNode Function
The `getNode` function fetches NodeData (meshes and textures) for a specific octant:

```c
void getNode(NodeDataRequest req, rocktree_t::node_t *n, std::function<void(std::unique_ptr<NodeData>)> cb)
```

It constructs a URL based on the NodeDataRequest parameters (octant path, epoch, texture format, and optionally imagery epoch), then calls `fetchData`. When the data is received, it processes the NodeData protobuf and populates the provided `node_t` object.

Sources: [client/rocktree_util.h:183-250]()

## HTTP Implementation

The `fetchData` function handles the actual HTTP requests to Google's servers. The implementation differs based on the build platform:

**HTTP Request Handling**

```mermaid
flowchart TB
    Start["fetchData(path, i, thunk)"] --> Platform{"Platform?"}
    Platform -->|"Emscripten (WebAssembly)"| EmFetch["Use emscripten_fetch API"]
    Platform -->|"Native"| CheckCache["Check cache for data"]
    CheckCache -->|"Cache hit"| ReturnCache["Return cached data"]
    CheckCache -->|"Cache miss"| HTTPFetch["Use http_get function"]
    HTTPFetch --> Cache["Store in cache"]
    
    EmFetch --> Callback["Call thunk callback with data"]
    ReturnCache --> Callback
    Cache --> Callback
```

Sources: [client/rocktree_http.h:1-44](), [client/rocktree_http.h:46-147]()

### WebAssembly Implementation
For WebAssembly builds using Emscripten, the `fetchData` function uses the `emscripten_fetch` API to make asynchronous HTTP requests:

```c
void fetchData(const char* path, int i, void (*thunk)(int i, int error, uint8_t *d, size_t l)) {
    const char* base_url = "https://kh.google.com/rt/earth/";
    char* url = (char*)malloc(strlen(base_url) + strlen(path) + 1);
    strcpy(url, base_url); strcat(url, path);

    emscripten_fetch_attr_t attr;
    emscripten_fetch_attr_init(&attr);
    // ... set up fetch attributes and callbacks
    emscripten_fetch(&attr, url);
}
```

Sources: [client/rocktree_http.h:25-43]()

### Native Implementation
For native builds, the `fetchData` function uses a custom HTTP implementation from `http.h` and includes caching support:

```c
void fetchData(const char* path, int i, void (*thunk)(int i, int error, uint8_t *d, size_t l)) {
    // Check cache first
    char *cache_path = (char*)malloc(cache_pfx_len + strlen(path) + 1);
    sprintf(cache_path, "%s%s", cache_pfx, path);
    if (use_cache && readFile(cache_path, &data, &len)) {
        thunk(i, 0, data, len);
        return;
    }
    
    // Make HTTP request
    const char* base_url = "http://kh.google.com/rt/earth/";
    char* url = (char*)malloc(strlen(base_url) + strlen(path) + 1);
    strcpy(url, base_url); strcat(url, path);
    
    http_t* request = http_get(url, NULL);
    // ... process request and handle response
    
    // Cache the result
    if (use_cache) {
        writeFile(cache_path, data, len);
    }
}
```

Sources: [client/rocktree_http.h:58-117]()

## Data Retrieval Flow

The complete data retrieval process follows a hierarchical pattern matching the octree structure of the data:

**Data Retrieval Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant getPlanetoid
    participant getBulk
    participant getNode
    participant fetchData
    participant GoogleServer as "Google Earth Server"
    
    Client->>getPlanetoid: Request PlanetoidMetadata
    getPlanetoid->>fetchData: "PlanetoidMetadata"
    fetchData->>GoogleServer: HTTP GET request
    GoogleServer-->>fetchData: Response with PlanetoidMetadata
    fetchData-->>getPlanetoid: Parse protobuf
    getPlanetoid-->>Client: PlanetoidMetadata object
    
    Client->>getBulk: Request root BulkMetadata
    getBulk->>fetchData: "BulkMetadata/pb=!1m2!1s{path}!2u{epoch}"
    fetchData->>GoogleServer: HTTP GET request
    GoogleServer-->>fetchData: Response with BulkMetadata
    fetchData-->>getBulk: Parse protobuf
    getBulk-->>Client: BulkMetadata object
    
    Client->>getBulk: Request child BulkMetadata
    getBulk->>fetchData: "BulkMetadata/pb=!1m2!1s{child_path}!2u{epoch}"
    fetchData->>GoogleServer: HTTP GET request
    GoogleServer-->>fetchData: Response with child BulkMetadata
    fetchData-->>getBulk: Parse protobuf
    getBulk-->>Client: Child BulkMetadata object
    
    Client->>getNode: Request NodeData
    getNode->>fetchData: "NodeData/pb=!1m2!1s{path}!2u{epoch}!2e{format}!4b0"
    fetchData->>GoogleServer: HTTP GET request
    GoogleServer-->>fetchData: Response with NodeData
    fetchData-->>getNode: Parse protobuf
    getNode-->>Client: NodeData object with meshes and textures
```

Sources: [client/rocktree_util.h:84-250]()

1. The client first requests the PlanetoidMetadata using `getPlanetoid`.
2. The PlanetoidMetadata contains information about the root of the octree, which the client uses to request the root BulkMetadata with `getBulk`.
3. The root BulkMetadata contains pointers to child octants, which the client may request based on visibility and level-of-detail requirements.
4. For octants that need to be rendered, the client requests the actual 3D data (meshes and textures) using `getNode`.

This process is asynchronous, with callbacks used to handle responses. The client manages the dependencies between different types of data and decides which octants to request based on the camera position, view frustum, and level-of-detail settings.

## Geographic Coordinate to Octant Conversion

To request data for a specific location, geographic coordinates (latitude, longitude) need to be converted to an octant path. The `latLonToOctant` function performs this conversion:

```mermaid
flowchart TB
    Start["latLonToOctant(lat, lon, octant)"] --> InitOctant["Initialize octant"]
    InitOctant --> CheckLat{"Check latitude"}
    CheckLat -->|"lat < 0"| South["Set South hemisphere flags"]
    CheckLat -->|"lat >= 0"| North["Set North hemisphere flags"]
    
    South --> CheckLon{"Check longitude"}
    North --> CheckLon
    
    CheckLon --> SetQuadrant["Set initial quadrant"]
    SetQuadrant --> Subdivide["Subdivide recursively for remaining levels"]
    Subdivide --> Convert["Convert octant values to ASCII"]
    Convert --> Return["Return octant path"]
```

Sources: [client/rocktree_util.h:257-295]()

The function divides the world into quadrants based on latitude and longitude, then recursively subdivides each quadrant to create a hierarchical octant path:

```c
void latLonToOctant(double lat, double lon, char octant[MAX_LEVEL + 1]) {
    octant[0] = 0;
    octant[1] = 0;
    llbounds_t box;

    // Set initial quadrant based on latitude
    if (lat < 0.0) { octant[1] |= 2; box.n = 0.0; box.s = -90.0;}
    else { octant[0] |= 2; box.n = 90.0; box.s = 0.0; }

    // Set initial quadrant based on longitude
    if (lon < -90.0) { box.w = -180.0; box.e = -90.0; }
    else if (lon < 0.0) { octant[1] |= 1; box.w = -90.0; box.e = 0.0; }
    else if (lon < 90.0) { octant[0] |= 1; box.w = 0.0; box.e = 90.0; }
    else { octant[0] |= 1; octant[1] |= 1; box.w = 90.0; box.e = 180.0; }

    // Recursive subdivision
    int level = MAX_LEVEL;
    for (int i = 2; i < level; i++) {
        // [Subdivision code...]
    }

    // Convert to ASCII
    for (int i = 0; i < level; i++) octant[i] += '0';
    octant[MAX_LEVEL] = 0;
}
```

Sources: [client/rocktree_util.h:257-295]()

This function allows the client to request data for specific geographic locations by converting latitude and longitude to the corresponding octant path in the hierarchical data structure.

## Summary

The Earth Reverse Engineering project uses a well-defined URL structure to request different types of 3D geographical data from Google Earth's servers. The system follows these key principles:

1. All requests are made to the base URL "https://kh.google.com/rt/" followed by a planet type and resource type.
2. There are three main resource types: PlanetoidMetadata, BulkMetadata, and NodeData.
3. The data is organized in an octree structure, with PlanetoidMetadata as the entry point, BulkMetadata providing hierarchy information, and NodeData containing actual 3D meshes and textures.
4. The client implements three functions (`getPlanetoid`, `getBulk`, and `getNode`) that construct appropriate URLs and handle the requests.
5. The actual HTTP requests are handled by a common `fetchData` function, with different implementations for WebAssembly and native builds.
6. Geographic coordinates can be converted to octant paths using the `latLonToOctant` function.

This URL structure and data retrieval process allows the client to efficiently fetch and render 3D geographical data from Google Earth's servers.

---

# Page: Client

# Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/README.md](client/README.md)
- [client/main.cpp](client/main.cpp)

</details>



The Client is a 3D viewer component of the Earth Reverse Engineering project that renders geographical data retrieved from Google Earth servers. It allows users to explore and navigate 3D terrain in real-time using a fly camera interface. This document describes the architecture, rendering pipeline, data management, and usage of the Client component.

For information on exporting 3D models, see [Exporter](#4).

## Architecture Overview

The Client is built as a standalone application using SDL2 for window management and input handling, and OpenGL for 3D rendering. It communicates with Google Earth servers to download geographical data on-demand based on the current view.

```mermaid
flowchart TD
    subgraph "Client Components"
        mainLoop["Main Loop\n(mainloop)"]
        renderer["Renderer\n(drawPlanet)"]
        dataLoader["Data Loader\n(loadPlanet)"]
        glInit["OpenGL Initialization\n(initGL)"]
    end
    
    subgraph "External Components"
        google["Google Earth Servers"]
        planetoid["Planetoid Data Structure"]
    end
    
    subgraph "User Interaction"
        input["User Input\n(Keyboard/Mouse)"]
    end
    
    mainLoop --> renderer
    renderer --> planetoid
    planetoid <--> google
    dataLoader --> planetoid
    glInit --> renderer
    input --> mainLoop
```

Sources: [client/main.cpp:30-45](), [client/main.cpp:89-106](), [client/main.cpp:407-427](), [client/main.cpp:429-494]()

## Client Initialization Process

The Client follows a specific initialization sequence to set up the rendering environment and load initial data before entering the main rendering loop.

```mermaid
sequenceDiagram
    participant main as "main()"
    participant SDL as "SDL"
    participant GL as "OpenGL"
    participant loadPlanet as "loadPlanet()"
    participant Server as "Google Earth Servers"
    
    main->>SDL: SDL_Init(SDL_INIT_VIDEO)
    main->>SDL: SDL_CreateWindow()
    main->>SDL: SDL_GL_CreateContext()
    main->>GL: initGL()
    main->>loadPlanet: loadPlanet()
    loadPlanet->>Server: getPlanetoid()
    Server-->>loadPlanet: PlanetoidMetadata
    loadPlanet->>Server: getBulk(root_bulk)
    main->>SDL: SDL_SetRelativeMouseMode(TRUE)
    main->>main: Enter main loop
```

Sources: [client/main.cpp:429-494](), [client/main.cpp:30-45](), [client/main.cpp:47-87]()

## Rendering Pipeline

The rendering pipeline handles the process of drawing the terrain based on the camera position and view. It implements level-of-detail (LOD) selection and frustum culling to efficiently render only what's visible.

### Rendering Pipeline Flow

```mermaid
flowchart TD
    start["Start drawPlanet()"]
    checkData{"Planetoid Downloaded?"}
    updateCamera["Update Camera Position"]
    calcMatrix["Calculate View & Projection Matrices"]
    getFrustum["Calculate Frustum Planes"]
    cullingLOD["Perform Frustum Culling & LOD Selection"]
    downloadNodes["Request Missing Node Downloads"]
    unbufferNodes["Unbuffer Obsolete Nodes"]
    purgeObsolete["Purge Obsolete Bulks"]
    renderVisible["Render Visible Nodes"]
    end["End drawPlanet()"]
    
    start --> checkData
    checkData -->|No| end
    checkData -->|Yes| updateCamera
    updateCamera --> calcMatrix
    calcMatrix --> getFrustum
    getFrustum --> cullingLOD
    cullingLOD --> downloadNodes
    downloadNodes --> unbufferNodes
    unbufferNodes --> purgeObsolete
    purgeObsolete --> renderVisible
    renderVisible --> end
```

Sources: [client/main.cpp:93-405]()

### Key Rendering Components

The main rendering function (`drawPlanet`) manages several key operations:

1. **Camera Management**: Updates camera position based on user input (WASD keys and mouse)
2. **View Frustum Calculation**: Determines what is potentially visible to the camera
3. **Node Selection**: Uses breadth-first search to find nodes that should be rendered
4. **Level of Detail**: Selects appropriate detail level based on distance and screen space
5. **Resource Management**: Unbuffers meshes and purges data that's no longer needed
6. **OpenGL Rendering**: Buffers, binds, and draws meshes with appropriate transformations

Sources: [client/main.cpp:93-405]()

## Data Management

The Client uses a hierarchical data structure to manage geographical data at different detail levels.

### Data Structure Hierarchy

```mermaid
classDiagram
    class rocktree_t {
        PlanetoidMetadata* metadata
        bulk_t* root_bulk
        bool downloaded
    }
    
    class bulk_t {
        BulkMetadata* metadata
        map~string, node_t*~ nodes
        map~string, bulk_t*~ bulks
        dl_state_t dl_state
        setStartedDownloading()
        setDeleted()
    }
    
    class node_t {
        NodeData* _data
        vector~mesh_t~ meshes
        obb_t obb
        Matrix4d matrix_globe_from_mesh
        dl_state_t dl_state
        bool can_have_data
        setStartedDownloading()
        setDeleted()
    }
    
    class mesh_t {
        vector vertices
        vector indices
        GLuint vbo
        GLuint ibo
        GLuint texture
        bool buffered
    }
    
    rocktree_t "1" --> "1" bulk_t: root_bulk
    bulk_t "1" --> "*" bulk_t: bulks
    bulk_t "1" --> "*" node_t: nodes
    node_t "1" --> "*" mesh_t: meshes
```

Sources: [client/main.cpp:29-33](), [client/main.cpp:93-118](), [client/main.cpp:192-404]()

### Data Fetching and Caching

The Client dynamically fetches data from Google Earth servers based on the current camera position and view. It implements a caching mechanism to avoid redundant downloads.

1. **Initial Load**: Fetches PlanetoidMetadata and root BulkMetadata
2. **On-Demand Loading**: Downloads additional BulkMetadata and NodeData as needed
3. **Resource Management**: 
   - Unbuffers obsolete meshes to free GPU memory
   - Purges obsolete bulk data to free system memory

Sources: [client/main.cpp:192-368]()

## User Interface and Controls

The Client provides a first-person-style camera interface for navigating the 3D terrain.

| Control | Action |
|---------|--------|
| Mouse movement | Rotate camera view |
| W | Move forward |
| A | Move left |
| S | Move backward |
| D | Move right |
| Shift | Speed boost |
| Escape | Exit application |

The movement speed automatically scales with altitude, allowing for efficient navigation at different heights.

Sources: [client/main.cpp:110-186](), [client/README.md:9-9]()

## Building and Running the Client

The Client can be compiled for both native platforms and WebAssembly.

### Native Build (macOS, Linux, Windows)

1. Clone the repository with submodules
2. Install dependencies: g++, SDL2, protobuf, and GLEW
3. Build using the build script: `./build.sh`
4. Run the application: `./main`

### WebAssembly Build

The Client can also be compiled to WebAssembly for running in web browsers. Two versions are available:
- Single-threaded version
- Multi-threaded version (currently requires Chrome due to SharedArrayBuffer support)

Sources: [client/README.md:5-17]()

## Future Improvements

Several enhancements are planned for the Client:

1. Improved download order for node data
2. Ability to abort in-progress downloads
3. More efficient branch purging
4. Web worker implementation for WebAssembly version instead of shared memory

Sources: [client/README.md:19-27](), [client/main.cpp:198-202]()

## Technical Details

### OpenGL Shader Implementation

The Client uses a simple shader program that handles the rendering of textured meshes. The vertex shader transforms vertices based on the model-view-projection matrix and applies UV mapping. The fragment shader samples from the texture to determine pixel color.

Sources: [client/main.cpp:47-87]()

### Memory Management Strategy

The Client implements a sophisticated memory management approach to handle the potentially unlimited size of terrain data:

1. **Node Culling**: Uses frustum culling to avoid processing nodes outside the view
2. **Obsolescence Detection**: Tracks which nodes are no longer needed based on current view
3. **GPU Resource Management**: Unbuffers meshes that are no longer visible
4. **Data Purging**: Removes obsolete bulk data from memory when no longer needed

Sources: [client/main.cpp:299-368]()

---

# Page: Rendering Pipeline

# Rendering Pipeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/main.cpp](client/main.cpp)

</details>



The rendering pipeline in the Earth Reverse Engineering project is responsible for transforming the hierarchical 3D octree data into a visual representation on screen. This document details how the client component processes, culls, and renders the 3D geographical data retrieved from Google Earth's servers.

For information about data retrieval and management, see [Data Management](#3.2).

## Overview

The rendering pipeline follows a standard real-time 3D rendering approach, enhanced with specialized techniques for handling planetary-scale data. It implements frustum culling, level-of-detail (LOD) selection, and efficient resource management to optimize performance.

```mermaid
flowchart TD
    Start["drawPlanet() begins"] --> CheckData{"Planetoid\ndownloaded?"}
    CheckData -->|"No"| End["End drawing cycle"]
    CheckData -->|"Yes"| UpdateCamera["Update camera position and direction"]
    
    UpdateCamera --> CalculateMatrices["Calculate view & projection matrices"]
    CalculateMatrices --> GetFrustum["Calculate frustum planes"]
    
    GetFrustum --> CullingLOD["Perform frustum culling & LOD selection"]
    CullingLOD --> DownloadNodes["Request missing node downloads"]
    DownloadNodes --> UnbufferObsolete["Unbuffer obsolete nodes"]
    UnbufferObsolete --> PurgeObsolete["Purge obsolete bulks"]
    
    PurgeObsolete --> RenderNodes["Render visible nodes"]
    RenderNodes --> End
```

Sources: [client/main.cpp:93-405]()

## Initialization

The rendering pipeline begins with initialization of the OpenGL context, shader programs, and loading the planet data.

### OpenGL Context Setup

The system initializes the OpenGL context with appropriate configurations for both desktop and WebAssembly (Emscripten) targets:

```mermaid
flowchart TD
    Start["main()"] --> InitSDL["Initialize SDL"]
    InitSDL --> SetGLAttributes["Set OpenGL attributes"]
    SetGLAttributes --> CreateWindow["Create SDL window"]
    CreateWindow --> CreateGLContext["Create OpenGL context"]
    CreateGLContext --> InitGLAD["Initialize GLAD (if needed)"]
    InitGLAD --> InitGL["Call initGL()"]
    InitGL --> LoadPlanet["Call loadPlanet()"]
    LoadPlanet --> MainLoop["Enter main loop"]
```

Sources: [client/main.cpp:429-486](), [client/main.cpp:47-87]()

### Shader Program

The rendering pipeline uses a single shader program with support for:
- Vertex transformation
- Texture coordinates transformation
- Octant masking for selective rendering of node octants

Sources: [client/main.cpp:47-87]()

## Camera System

The camera system is responsible for navigating the 3D world and determining what parts of the planet should be visible.

### Camera Controls

Camera movement is achieved through:
- WASD keys for position control
- Mouse for orientation control
- Altitude-based speed adjustment for efficient navigation at different heights

```mermaid
flowchart LR
    Input["User Input"] --> MouseInput["Mouse Input"]
    Input --> KeyboardInput["Keyboard Input"]
    
    MouseInput --> CalculateYawPitch["Calculate yaw/pitch\n(lines 153-168)"]
    CalculateYawPitch --> UpdateDirection["Update direction vector"]
    
    KeyboardInput --> CalculateMovement["Calculate movement\n(lines 170-185)"]
    CalculateMovement --> UpdateEyePosition["Update eye position"]
    
    UpdateEyePosition --> ViewMatrix["Calculate view matrix\nlookAt()"]
    UpdateDirection --> ViewMatrix
```

Sources: [client/main.cpp:110-188]()

### View and Projection Matrices

The pipeline calculates appropriate view and projection matrices:

1. **View Matrix**: Based on eye position, view direction, and up vector
2. **Projection Matrix**: Using horizon-aware near/far plane calculation
3. **Combined ViewProjection Matrix**: Used for transformations and frustum culling

Sources: [client/main.cpp:141-188]()

## Node Selection and Culling

The renderer uses an octree traversal algorithm to efficiently select which nodes to render.

### Frustum Culling

Nodes outside the view frustum are excluded from rendering using an oriented bounding box (OBB) test:

```mermaid
flowchart TD
    Start["Node Traversal"] --> GetFrustum["Calculate frustum planes\nfrom viewprojection matrix"]
    GetFrustum --> TraverseOctree["Traverse octree breadth-first"]
    TraverseOctree --> NodeCheck{"Node exists?"}
    NodeCheck -->|"No"| NextNode["Try next node"]
    NodeCheck -->|"Yes"| FrustumTest{"OBB inside\nfrustum?"}
    FrustumTest -->|"No"| NextNode
    FrustumTest -->|"Yes"| LODCheck
    
    LODCheck{"Meets LOD\ncriteria?"} -->|"No"| NextNode
    LODCheck -->|"Yes"| AddToSelected["Add to selected nodes"]
    AddToSelected --> DownloadCheck{"Node downloaded?"}
    DownloadCheck -->|"No"| RequestDownload["Request node download"]
    DownloadCheck -->|"Yes"| NextNode
    
    NextNode --> MoreNodes{"More nodes\nto check?"}
    MoreNodes -->|"Yes"| TraverseOctree
    MoreNodes -->|"No"| EndSelection["End selection process"]
```

Sources: [client/main.cpp:190-297]()

### Level of Detail (LOD) Selection

The system selects appropriate detail levels based on:
1. Node distance from the camera
2. Node's texels-per-meter ratio
3. Screen resolution factors

This ensures that detailed models are only used when their detail would be visible to the user.

Sources: [client/main.cpp:242-271]()

## Resource Management

The pipeline includes sophisticated resource management to handle the streaming nature of the data.

### Node and Bulk Management

1. **Node Unbuffering**: Removes GPU resources for nodes that are no longer in view
2. **Bulk Purging**: Removes bulk data that is no longer needed, using post-order traversal

```mermaid
flowchart TD
    Start["Resource Management"] --> UnbufferNodes["Unbuffer obsolete nodes\n(lines 299-336)"]
    UnbufferNodes --> TraverseBulks["Traverse bulk hierarchy"]
    TraverseBulks --> CheckRelevance{"Bulk still\nrelevant?"}
    CheckRelevance -->|"No"| CheckBusy{"Busy counter\n== 0?"}
    CheckBusy -->|"Yes"| PurgeBulk["Purge bulk data\n(lines 351-355)"]
    CheckBusy -->|"No"| KeepBulk["Keep bulk temporarily"]
    CheckRelevance -->|"Yes"| KeepBulk
    
    PurgeBulk --> NextBulk["Process next bulk"]
    KeepBulk --> NextBulk
    NextBulk --> MoreBulks{"More bulks?"}
    MoreBulks -->|"Yes"| TraverseBulks
    MoreBulks -->|"No"| End["End resource management"]
```

Sources: [client/main.cpp:299-371]()

## Mesh Rendering

The actual rendering of mesh data involves several steps to optimize performance.

### Octant Masking

The pipeline uses an octant masking technique to prevent double-rendering of areas:
1. Higher detail nodes mask out corresponding octants in parent nodes
2. This prevents z-fighting and redundant rendering
3. Implemented as a bit mask in the shader

Sources: [client/main.cpp:374-390]()

### Mesh Buffer Management

For each visible node:
1. Calculate the transformation matrix
2. Buffer mesh data if not already buffered
3. Bind and draw the mesh with appropriate octant mask

```mermaid
flowchart TD
    Start["Render Nodes"] --> ForEachNode["For each selected node"]
    ForEachNode --> CheckDownloaded{"Node\ndownloaded?"}
    CheckDownloaded -->|"No"| NextNode["Process next node"]
    CheckDownloaded -->|"Yes"| CheckMask{"Check octant mask"}
    
    CheckMask -->|"Fully masked"| NextNode
    CheckMask -->|"Not fully masked"| CalcTransform["Calculate transform matrix"]
    CalcTransform --> ForEachMesh["For each mesh in node"]
    
    ForEachMesh --> IsBuffered{"Mesh\nbuffered?"}
    IsBuffered -->|"No"| BufferMesh["Buffer mesh data"]
    IsBuffered -->|"Yes"| BindDraw["Bind and draw mesh"]
    BufferMesh --> BindDraw
    
    BindDraw --> NextMesh["Next mesh"]
    NextMesh --> MoreMeshes{"More meshes?"}
    MoreMeshes -->|"Yes"| ForEachMesh
    MoreMeshes -->|"No"| NextNode
    
    NextNode --> MoreNodes{"More nodes?"}
    MoreNodes -->|"Yes"| ForEachNode
    MoreNodes -->|"No"| End["End rendering"]
```

Sources: [client/main.cpp:376-404]()

## Main Rendering Loop

The main rendering loop ties everything together, handling input, time management, and rendering:

```mermaid
flowchart TD
    Start["mainloop()"] --> HandleEvents["Handle SDL events"]
    HandleEvents --> UpdateTimer["Calculate delta time"]
    UpdateTimer --> DrawPlanet["Call drawPlanet()"]
    DrawPlanet --> SwapBuffers["Swap buffers"]
    SwapBuffers --> End["Return to loop"]
```

Sources: [client/main.cpp:408-427]()

## Performance Considerations

The rendering pipeline includes several optimizations:

1. **Adaptive Speed**: Movement speed adjusts based on altitude
2. **Resource Cleanup**: Regular unbuffering of obsolete nodes and purging of bulks
3. **Progressive Loading**: Nodes are streamed based on visibility and importance
4. **Frustum Culling**: Only nodes potentially visible are processed
5. **LOD Management**: Detail levels are selected based on distance and visibility

Sources: [client/main.cpp:170-172](), [client/main.cpp:299-371](), [client/main.cpp:190-286]()

## Technical Implementation Details

### Key Structures and Functions

| Component | Description | Location |
|-----------|-------------|----------|
| `drawPlanet()` | Main rendering function | [client/main.cpp:93-405]() |
| `initGL()` | OpenGL setup function | [client/main.cpp:47-87]() |
| `mainloop()` | Main loop handling function | [client/main.cpp:408-427]() |
| `getFrustumPlanes()` | Calculates view frustum planes for culling | Referenced in [client/main.cpp:190]() |
| `bufferMesh()` / `unbufferMesh()` | Manage GPU resources for mesh data | Referenced in [client/main.cpp:327](), [client/main.cpp:400]() |
| `bindAndDrawMesh()` | Renders a mesh with octant masking | Referenced in [client/main.cpp:401]() |

Sources: [client/main.cpp]()

---

# Page: Data Management

# Data Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [client/rocktree_ex.h](client/rocktree_ex.h)
- [client/rocktree_http.h](client/rocktree_http.h)
- [client/rocktree_types.h](client/rocktree_types.h)
- [client/rocktree_util.h](client/rocktree_util.h)

</details>



This page documents how the Earth Reverse Engineering client manages hierarchical 3D geographical data, including downloading, processing, caching, and resource lifecycle management. The data management system is responsible for retrieving octree data from Google's servers, parsing protobuf messages, and organizing the data into efficient memory structures for rendering.

For information about the rendering pipeline that consumes this data, see [Rendering Pipeline](#3.1).

## Data Structures

The client uses a hierarchical set of data structures to represent the 3D world data, organized in an octree pattern:

```mermaid
classDiagram
    direction TB
    class "rocktree_t" {
        float radius
        atomic<bool> downloaded
        bulk_t* root_bulk
        unique_ptr<PlanetoidMetadata> _metadata
    }
    
    class "bulk_t" {
        BulkMetadataRequest request
        atomic<dl_state> dl_state
        bulk_t* parent
        Vector3f head_node_center
        unique_ptr<BulkMetadata> _metadata
        atomic<int> busy_ctr
        map<string, unique_ptr<node_t>> nodes
        map<string, unique_ptr<bulk_t>> bulks
    }
    
    class "node_t" {
        NodeDataRequest request
        bool can_have_data
        atomic<dl_state> dl_state
        bulk_t* parent
        float meters_per_texel
        OrientedBoundingBox obb
        unique_ptr<NodeData> _data
        Matrix4d matrix_globe_from_mesh
        vector<mesh_t> meshes
    }
    
    class "mesh_t" {
        vector<uint8_t> vertices
        vector<uint16_t> indices
        Vector2f uv_offset
        Vector2f uv_scale
        vector<uint8_t> texture
        texture_format texture_format
        int texture_width
        int texture_height
        GLuint vertex_buffer
        GLuint index_buffer
        GLuint texture_buffer
        bool buffered
    }
    
    "rocktree_t" --> "bulk_t" : contains
    "bulk_t" --> "node_t" : contains
    "bulk_t" --> "bulk_t" : contains sub-bulks
    "node_t" --> "mesh_t" : contains
```

These structures form the core of the data management system:

1. **rocktree_t**: The root container for all planet data
2. **bulk_t**: Contains metadata for a section of the octree and manages child nodes and sub-bulks
3. **node_t**: Represents a single 3D tile, containing meshes and transformation data
4. **mesh_t**: Contains the actual 3D geometry and texture data for rendering

Sources: [client/rocktree_types.h:9-109]()

## Download State Management

The system manages download states through an enumeration that tracks the lifecycle of each data element:

```mermaid
stateDiagram-v2
    direction LR
    [*] --> "dl_state_stub" : initialization
    "dl_state_stub" --> "dl_state_downloading" : setStartedDownloading()
    "dl_state_downloading" --> "dl_state_downloaded" : setFinishedDownloading()
    "dl_state_downloading" --> "dl_state_stub" : setFailedDownloading()
    "dl_state_downloaded" --> "dl_state_stub" : setDeleted()
```

Each bulk and node has its own download state, which is managed through atomic operations to ensure thread safety.

The parent-child relationship between bulks and nodes is used to track ongoing operations through a busy counter (`busy_ctr`). When a child node or bulk starts downloading, it increments its parent's busy counter, and decrements it when the download is completed or fails.

Sources: [client/rocktree_types.h:3-7](), [client/rocktree_types.h:21-42](), [client/rocktree_types.h:74-95]()

## Data Download and Processing Flow

The client follows a hierarchical download process, starting with the planetoid metadata and progressively loading more detailed data:

```mermaid
flowchart TD
    subgraph "Download Process"
        A["getPlanetoid()"] --> B["populatePlanetoid()"]
        B --> C["getBulk() for root"]
        C --> D["populateBulk()"]
        D --> E["getNode() for visible nodes"]
        E --> F["populateNode()"]
    end
    
    subgraph "Data Structures"
        G["PlanetoidMetadata"] --> H["BulkMetadata"]
        H --> I["NodeData"]
        I --> J["Meshes & Textures"]
    end
    
    A -.-> G
    C -.-> H
    E -.-> I
    F -.-> J
```

The process begins with `getPlanetoid()`, which fetches the top-level planetoid metadata. After the planetoid is populated, the system downloads bulk metadata for the root node and any child nodes that are needed, and then downloads node data for visible nodes based on the camera position and frustum.

Sources: [client/rocktree_util.h:86-105](), [client/rocktree_util.h:114-180](), [client/rocktree_util.h:183-250](), [client/rocktree_ex.h:57-67](), [client/rocktree_ex.h:5-55](), [client/rocktree_ex.h:69-133]()

## Multi-Threaded Data Management

The system uses thread pools to manage concurrent downloading and processing of data:

```mermaid
flowchart LR
    subgraph "Main Thread"
        A["Render Loop"]
        B["Request Data"]
    end
    
    subgraph "Web Thread Pool"
        C["fetchData(BulkMetadata)"]
        D["fetchData(NodeData)"]
    end
    
    subgraph "Processing Thread Pool"
        E["populateBulk()"]
        F["populateNode()"]
    end
    
    A --> B
    B --> C
    B --> D
    C --> E
    D --> F
    E --> A
    F --> A
```

Two thread pools are used:
1. **Web Thread Pool** - Handles HTTP requests to download data from Google's servers
2. **Processing Thread Pool** - Parses protobuf data and populates the data structures

This architecture allows the main thread to continue rendering while data is downloaded and processed in the background, maintaining smooth performance.

Sources: [client/rocktree_util.h:107-111](), [client/rocktree_util.h:142-157](), [client/rocktree_util.h:208-221]()

## HTTP Request Formation

The system constructs specific HTTP requests to retrieve data from Google's servers:

| Data Type | URL Pattern | Function |
|-----------|-------------|----------|
| PlanetoidMetadata | `https://kh.google.com/rt/earth/PlanetoidMetadata` | `getPlanetoid()` |
| BulkMetadata | `https://kh.google.com/rt/earth/BulkMetadata/pb=!1m2!1s{path}!2u{epoch}` | `getBulk()` |
| NodeData | `https://kh.google.com/rt/earth/NodeData/pb=!1m2!1s{path}!2u{epoch}!2e{texture_format}!4b0` | `getNode()` |

The URL parameters are constructed based on the node path, epoch, and texture format. For nodes with imagery epochs, an additional parameter is added to the URL.

Sources: [client/rocktree_util.h:162-165](), [client/rocktree_util.h:229-233](), [client/rocktree_http.h:26-27](), [client/rocktree_http.h:80-82]()

## Data Population Process

When data is downloaded, it's parsed and populated into the appropriate data structures:

```mermaid
flowchart TD
    subgraph "PlanetoidMetadata Population"
        A["populatePlanetoid()"] --> B["Create root_bulk"]
        B --> C["Set radius"]
        C --> D["Set downloaded flag"]
    end
    
    subgraph "BulkMetadata Population"
        E["populateBulk()"] --> F["Process node_metadata"]
        F --> G["Create node_t instances"]
        F --> H["Create child bulk_t instances"]
        G --> I["Set node properties"]
        H --> J["Set bulk properties"]
    end
    
    subgraph "NodeData Population"
        K["populateNode()"] --> L["Set matrix_globe_from_mesh"]
        L --> M["Process meshes"]
        M --> N["Unpack vertices & indices"]
        M --> O["Unpack texture coordinates"]
        M --> P["Unpack textures"]
    end
```

The population process unpacks and transforms the protobuf data into the client's internal data structures, preparing it for rendering.

Sources: [client/rocktree_ex.h:5-55](), [client/rocktree_ex.h:57-67](), [client/rocktree_ex.h:69-133]()

## Caching System

In native builds, the system includes a caching mechanism that stores downloaded data to disk to avoid redundant downloads:

```mermaid
flowchart TD
    A["fetchData()"] --> B{Check cache}
    B -->|Cache hit| C["Load from cache"]
    B -->|Cache miss| D["Download from server"]
    D --> E["Store in cache"]
    C --> F["Return data"]
    E --> F
```

The cache is organized in a directory structure with separate folders for different data types:
- `cache/BulkMetadata/` - For bulk metadata
- `cache/NodeData/` - For node data

PlanetoidMetadata is not cached, as it's small and rarely changes.

Sources: [client/rocktree_http.h:52-76](), [client/rocktree_http.h:128-147]()

## Data Request Creation

The system creates standardized request objects to fetch data:

```mermaid
flowchart LR
    subgraph "Request Creation"
        A["createBulkMetadataRequest()"] --> B["BulkMetadataRequest"]
        C["createNodeDataRequest()"] --> D["NodeDataRequest"]
    end
    
    subgraph "Request Parameters"
        E["path"]
        F["epoch"]
        G["texture_format"]
        H["imagery_epoch (optional)"]
    end
    
    E --> A
    F --> A
    E --> C
    F --> C
    G --> C
    H --> C
```

These request objects encapsulate the parameters needed to fetch specific data from Google's servers, following the URL patterns mentioned earlier.

Sources: [client/rocktree_util.h:27-28](), [client/rocktree_util.h:34-42](), [client/rocktree_util.h:44-83]()

## Resource Management

The system manages memory through smart pointers and explicit lifecycle methods:

```mermaid
flowchart TD
    A["Node Creation"] --> B["setNotDownloadedYet()"]
    B --> C["setStartedDownloading()"]
    C --> D{Download Success?}
    D -->|Yes| E["setFinishedDownloading()"]
    D -->|No| F["setFailedDownloading()"]
    E --> G["Render/Process"]
    G --> H{Still needed?}
    H -->|No| I["setDeleted()"]
    H -->|Yes| G
```

Memory is managed through:
1. **std::unique_ptr** - For automatically managing memory of data structures
2. **Reference counting** - Through the `busy_ctr` mechanism
3. **Explicit state management** - Through the download state enum and state transition methods

This ensures that resources are properly acquired and released as needed, preventing memory leaks.

Sources: [client/rocktree_types.h:21-42](), [client/rocktree_types.h:74-95](), [client/rocktree_types.h:47-67]()

## Geographic Coordinate Conversion

The system includes functionality to convert geographic coordinates (latitude, longitude) to octant paths:

```mermaid
flowchart TD
    A["latLonToOctant()"] --> B["Initialize octant"]
    B --> C["Determine quadrant"]
    C --> D["Divide recursively"]
    D --> E["Convert to ASCII"]
```

This conversion is used to determine which parts of the octree to request based on the geographic area the user is viewing.

Sources: [client/rocktree_util.h:252-295]()

## Key Interactions with Other Components

The data management system interacts with other components of the Earth Reverse Engineering project:

```mermaid
flowchart LR
    subgraph "Data Management"
        A["getPlanetoid()"]
        B["getBulk()"]
        C["getNode()"]
        D["populateBulk()"]
        E["populateNode()"]
    end
    
    subgraph "Rendering Pipeline"
        F["drawPlanet()"]
        G["drawNode()"]
    end
    
    subgraph "Network Layer"
        H["fetchData()"]
    end
    
    F --> A
    F --> B
    F --> C
    H --> D
    H --> E
    D --> F
    E --> G
```

The data management system serves as the bridge between the network layer and the rendering pipeline, ensuring that the necessary data is available for rendering when needed.

Sources: [client/rocktree_util.h:86-105](), [client/rocktree_util.h:114-180](), [client/rocktree_util.h:183-250]()

---

# Page: Building the Client

# Building the Client

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitmodules](.gitmodules)
- [client/README.md](client/README.md)
- [client/build.sh](client/build.sh)

</details>



This document provides detailed instructions for compiling the Earth Reverse Engineering client, both for native platforms and as WebAssembly for web browsers. For information about the client's rendering pipeline, see [Rendering Pipeline](#3.1), and for details about client data management, see [Data Management](#3.2).

## Overview of the Build System

The client component uses a shell script-based build system to compile the C++ codebase into either a native executable or WebAssembly. The build process handles the compilation of the main application code, dependencies, and Protocol Buffer definitions.

```mermaid
flowchart TD
    start["Build Process Start"]
    checkMode{"Build Mode?"}
    
    native["Native Build"]
    emscripten["WebAssembly Build"]
    
    protobufNative["Generate C++ from Protobuf (protoc)"]
    protobufEmscripten["Generate C++ from Protobuf (emscripten protobuf)"]
    
    crnNative["Compile CRN Library (g++)"]
    crnEmscripten["Compile CRN Library (emcc)"]
    
    compileNative["Compile Main Application (C++)
    - SDL2
    - Protobuf
    - GLEW
    - OpenGL
    - Eigen"]
    
    compileEmscripten["Compile Main Application (emcc)
    - SDL2
    - Fetch API
    - Protobuf
    - Eigen
    - Threading support"]
    
    output["Executable / WebAssembly Output"]
    
    start --> checkMode
    checkMode -->|"./build.sh"| native
    checkMode -->|"./build.sh emscripten"| emscripten
    
    native --> protobufNative
    emscripten --> protobufEmscripten
    
    protobufNative --> crnNative
    protobufEmscripten --> crnEmscripten
    
    crnNative --> compileNative
    crnEmscripten --> compileEmscripten
    
    compileNative --> output
    compileEmscripten --> output
```

Sources: [client/build.sh:1-31]()

## Prerequisites

### Native Build Dependencies

To build the client natively, you need the following dependencies:

| Dependency | Purpose | Installation (macOS) |
|------------|---------|----------------------|
| Git with submodules | Source code management | `brew install git` |
| C++ Compiler (g++) | Code compilation | Included with Xcode Command Line Tools |
| SDL2 | Window management and input handling | `brew install sdl2` |
| Protocol Buffers | Data serialization | `brew install protobuf` |
| GLEW | OpenGL extension loading | `brew install glew` |
| OpenGL | 3D graphics rendering | Included with macOS |
| Eigen | Linear algebra operations | Included as Git submodule |

### WebAssembly Build Dependencies

For WebAssembly builds, you need:

| Dependency | Purpose | Installation |
|------------|---------|-------------|
| Emscripten SDK | WebAssembly compiler toolchain | Follow instructions at emscripten.org |
| Emscripten-compatible Protobuf | Protocol Buffer support for Emscripten | Configured through `config_emscripten.sh` |
| Node.js | For hosting and testing | `brew install node` (macOS) |

Sources: [client/README.md:11-17](), [client/build.sh:3-12]()

## Building the Client Natively

The native build process has been tested on macOS but should work on other Unix-like systems with appropriate modifications.

### Step 1: Clone the Repository with Submodules

```bash
git clone --recursive https://github.com/retroplasma/earth-reverse-engineering.git
cd earth-reverse-engineering
```

If you've already cloned the repository without submodules, initialize them with:

```bash
git submodule update --init --recursive
```

### Step 2: Install Dependencies

On macOS:

```bash
brew install sdl2 protobuf glew
```

On Linux (Ubuntu/Debian):

```bash
sudo apt-get install libsdl2-dev libprotobuf-dev protobuf-compiler libglew-dev
```

### Step 3: Build the Client

From the repository root:

```bash
cd client
./build.sh
```

The build script will:
1. Generate C++ code from Protocol Buffer definitions
2. Compile the CRN texture library
3. Compile the main application with appropriate flags for your platform

### Step 4: Run the Client

After successful compilation, run the client with:

```bash
./main
```

```mermaid
flowchart LR
    subgraph "Native Build Process"
        direction LR
        build["./build.sh"]
        proto["protoc --cpp_out=client proto/rocktree.proto"]
        crn["Compile CRN (g++)"]
        compile["C++ Compiler (Native)"]
        executable["./main (Executable)"]
        
        build --> proto
        proto --> crn
        crn --> compile
        compile --> executable
    end
```

Sources: [client/README.md:13-17](), [client/build.sh:13-29]()

## Building for WebAssembly

The client can be compiled to WebAssembly to run in web browsers using Emscripten.

### Step 1: Set Up Emscripten

Install the Emscripten SDK by following the instructions at the official Emscripten website. Once installed, activate the Emscripten environment:

```bash
source /path/to/emsdk/emsdk_env.sh
```

### Step 2: Configure Emscripten Protobuf

Create a file named `config_emscripten.sh` in the client directory with paths to your Emscripten-compatible Protobuf installation:

```bash
# Example config_emscripten.sh
export EMSCRIPTEN_PROTOBUF_SRC=/path/to/protobuf/src
export EMSCRIPTEN_PROTOBUF_LIB=/path/to/protobuf/lib/libprotobuf.a
export EMSCRIPTEN_PROTOBUF_EXE=/path/to/protobuf/bin/protoc
```

### Step 3: Build the WebAssembly Client

From the client directory:

```bash
./build.sh emscripten
```

The build script will:
1. Source your Emscripten configuration
2. Generate C++ code from Protocol Buffer definitions using the Emscripten-compatible Protobuf
3. Compile the CRN texture library with Emscripten
4. Compile the main application with Emscripten, enabling SDL2, the Fetch API, and multithreading

### Step 4: Serve the WebAssembly Client

After compilation, you'll have `main.html`, `main.js`, and `main.wasm` files. Serve these using a web server:

```bash
python -m http.server
```

Then access the client at `http://localhost:8000/main.html`

```mermaid
flowchart LR
    subgraph "WebAssembly Build Process"
        direction LR
        build["./build.sh emscripten"]
        config["config_emscripten.sh"]
        proto["Emscripten Protobuf"]
        crn["Compile CRN (emcc)"]
        compile["Emscripten Compiler"]
        output["main.html, main.js, main.wasm"]
        
        build --> config
        config --> proto
        proto --> crn
        crn --> compile
        compile --> output
    end
```

Sources: [client/build.sh:3-12](), [client/README.md:5-7]()

## Build Configuration Options

### Native Build Flags

The native build uses the following key compiler flags:

| Flag Category | Flags |
|---------------|-------|
| C++ Standard | `--std=c++14` |
| Include Paths | `-I.` `-I./eigen/` (plus SDL2/Protobuf/GLEW paths) |
| Platform-specific (macOS) | OpenGL framework, GLEW |
| Platform-specific (Linux) | `-lGL -lm -ldl` |

### WebAssembly Build Flags

The Emscripten compiler uses specific flags to configure the WebAssembly output:

| Flag | Purpose |
|------|---------|
| `-O2` | Optimization level |
| `-s USE_SDL=2` | Enable SDL2 support |
| `-s FETCH=1` | Enable Fetch API for network requests |
| `-s TOTAL_MEMORY=1073741824` | Allocate 1GB of memory |
| `-s USE_PTHREADS=1` | Enable multithreading support |
| `-s PTHREAD_POOL_SIZE=4` | Configure 4 worker threads |

Sources: [client/build.sh:9-12](), [client/build.sh:18-28]()

## Client Dependencies and Architecture

The client relies on several key dependencies that are assembled during the build process:

```mermaid
flowchart TD
    subgraph "Client Dependencies"
        main["main.cpp (Application Entry Point)"]
        eigen["Eigen (Linear Algebra Library)"]
        sdl["SDL2 (Window Management)"]
        protobuf["Protocol Buffers (Data Serialization)"]
        crn["CRN (Crunch Texture Library)"]
        gl["OpenGL/WebGL (Rendering)"]
        
        main --> eigen
        main --> sdl
        main --> protobuf
        main --> crn
        main --> gl
    end
    
    subgraph "Build Artifacts"
        native["Native Executable (./main)"]
        wasm["WebAssembly (main.html, main.js, main.wasm)"]
    end
    
    build["build.sh"]
    build --> native
    build --> wasm
```

Sources: [client/build.sh:1-31](), [.gitmodules:1-4]()

## Troubleshooting Common Build Issues

### Missing Dependencies

If you encounter errors about missing headers or libraries:

- For native builds, ensure all required packages are installed
- For Emscripten builds, verify your `config_emscripten.sh` paths

### Submodule Initialization

If you see errors related to missing Eigen headers, check if submodules are properly initialized:

```bash
git submodule update --init --recursive
```

### WebAssembly Multithreading Support

The multithreaded WebAssembly build currently only works in Chrome due to SharedArrayBuffer requirements. For broader compatibility, you may need to modify the build options to disable threading.

Sources: [client/README.md:6-7](), [client/README.md:19-27]()

## Demo Versions

The repository provides links to WebAssembly demos:

- Single-threaded version: Runs in most modern browsers
- Multi-threaded version: Currently requires Chrome due to SharedArrayBuffer support

Both versions support the same controls: Mouse for looking around, W/A/S/D for movement, and Shift key for speed boost.

Sources: [client/README.md:5-9]()

---

# Page: Exporter

# Exporter

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [exporter/README.md](exporter/README.md)
- [exporter/dump_obj.js](exporter/dump_obj.js)

</details>



The Exporter component in the Earth Reverse Engineering project extracts 3D models from Google Earth's data and saves them as OBJ files with textures and materials. Unlike the [Client](#3) which renders the data in real-time, the Exporter processes and exports the data for use in external 3D modeling applications.

## Architecture Overview

The Exporter follows a pipeline pattern, retrieving data from Google's servers, processing it, and exporting it to standard 3D file formats.

```mermaid
flowchart TD
    subgraph "Exporter Pipeline"
        A["Geographic Coordinates"] --> B["Octant Identification"]
        B --> C["Data Retrieval"]
        C --> D["Node Processing"]
        D --> E["3D Model Export"]
    end
    
    subgraph "Output Files"
        E --> F["OBJ Files"]
        E --> G["MTL Files"]
        E --> H["Texture Images"]
    end
```

Sources: [exporter/dump_obj.js](), [exporter/README.md]()

## Key Components

The Exporter system consists of two primary JavaScript files that work together to extract 3D models from Google Earth:

```mermaid
graph TD
    A["lat_long_to_octant.js"] -->|"Provides octant path"| B["dump_obj.js"]
    
    subgraph "dump_obj.js"
        C["getPlanetoid()"] -->|"Gets root data"| D["initNodeSearch()"]
        D -->|"Recursively searches"| E["checkNodeAtNodePath()"]
        E -->|"Finds nodes"| F["getNode()"]
        F -->|"Downloads node data"| G["writeNodeOBJ()"]
        G -->|"Processes geometry"| H["writeMeshOBJ()"]
        H -->|"Exports"| I["OBJ/MTL/Textures"]
    end
```

Sources: [exporter/dump_obj.js:7-14](), [exporter/dump_obj.js:16-20](), [exporter/dump_obj.js:21-53]()

### 1. Octant Finder (lat_long_to_octant.js)

Converts geographical coordinates (latitude/longitude) to octant paths in Google Earth's octree structure. This component serves as the entry point for users to locate specific areas for export.

### 2. Model Exporter (dump_obj.js)

The main component that handles:
- Retrieving the data from Google Earth servers
- Traversing the octree structure to find and download nodes
- Processing meshes and textures
- Converting data to OBJ/MTL format
- Saving files to disk

Sources: [exporter/dump_obj.js]()

## Data Flow

The Exporter processes data through several distinct stages:

```mermaid
sequenceDiagram
    participant User
    participant OctantFinder as "lat_long_to_octant.js"
    participant Exporter as "dump_obj.js"
    participant GE as "Google Earth Servers"
    participant FS as "File System"
    
    User->>OctantFinder: Provide lat/long coordinates
    OctantFinder->>User: Return octant path
    User->>Exporter: Execute with octant path and max level
    
    Exporter->>GE: Request PlanetoidMetadata
    GE->>Exporter: Return PlanetoidMetadata
    
    Note over Exporter: Initialize OBJ context
    
    loop For each node in octree (recursive search)
        Exporter->>GE: Request BulkMetadata
        GE->>Exporter: Return BulkMetadata
        Exporter->>GE: Request NodeData
        GE->>Exporter: Return NodeData
        Exporter->>Exporter: Process node data
        Exporter->>FS: Write node to OBJ/MTL/textures
    end
    
    Exporter->>User: Report completion
```

Sources: [exporter/dump_obj.js:21-53](), [exporter/dump_obj.js:56-134]()

## Implementation Details

### Octree Traversal Algorithm

The Exporter uses a recursive search algorithm with parallel execution to efficiently traverse the octree structure:

1. Starting from a specified octant path, it recursively explores all child octants up to the maximum level
2. For each octant path, it checks if a node exists at that path
3. If found, it downloads the node data and continues exploring its children
4. When all eight children of a node have been processed, it exports the parent node

The algorithm uses a semaphore to limit the number of parallel searches, balancing performance with resource utilization.

Sources: [exporter/dump_obj.js:57-111](), [exporter/dump_obj.js:316-344]()

### Node Data Checking

Before downloading a node, the system verifies its existence by checking the corresponding bulk metadata:

```mermaid
graph TD
    A["checkNodeAtNodePath()"] -->|"Get root epoch"| B["Iterate through path levels"]
    B -->|"For each level"| C{"Bulk metadata exists?"}
    C -->|"Yes"| D["Get bulk metadata"]
    C -->|"No"| E["Return null"]
    D --> F{"Node exists at index?"}
    F -->|"Yes"| G["Return bulk and index"]
    F -->|"No"| E
```

Sources: [exporter/dump_obj.js:114-134]()

### OBJ Export Process

The conversion to OBJ format involves several steps:

1. **Initialization**: Creating the base OBJ and MTL files
2. **Mesh Processing**: For each mesh in a node:
   - Transform vertices using the node's transformation matrix
   - Process normals and UV coordinates
   - Generate faces from indices
3. **Texture Processing**: Decode textures and save as image files
4. **Material Definition**: Create material references in MTL file linking to textures

Sources: [exporter/dump_obj.js:138-312]()

## Usage Instructions

The Exporter is used through a two-step command-line process:

### 1. Find the octant path for a geographical location:

```
node lat_long_to_octant.js <latitude> <longitude>
```

Example:
```
node lat_long_to_octant.js 37.420806884765625 -122.08419799804688
```

### 2. Export the 3D model for that octant:

```
node dump_obj.js <octant_path> <max_level> [options]
```

Example:
```
node dump_obj.js 20527061605273514 20
```

### Optional Parameters:

| Option | Description |
|--------|-------------|
| `--dump-json` | Export raw node data as JSON |
| `--dump-raw` | Export raw binary data |
| `--parallel-search` | Enable parallel search (default: 16 concurrent branches) |

Sources: [exporter/README.md:1-25](), [exporter/dump_obj.js:12-13]()

## Output Structure

The exported files are organized in the `./downloaded_files` directory:

```
downloaded_files/
├── obj/
│   └── <octant>-<max_level>-<epoch>/
│       ├── model.obj         # 3D model geometry
│       ├── model.mtl         # Material definitions
│       └── tex_*.jpg/bmp     # Texture images
├── json/                     # (if --dump-json is used)
└── raw/                      # (if --dump-raw is used)
```

The resulting OBJ files can be imported into 3D modeling applications such as Blender.

Sources: [exporter/dump_obj.js:10-13](), [exporter/README.md:14]()

## Integration with the Overall System

The Exporter uses the same core data retrieval mechanisms as the [Client](#3) component but redirects the output to files instead of rendering. It relies on the [Protocol Buffer Definitions](#5) to decode the data from Google Earth's servers.

```mermaid
graph TD
    subgraph "Earth Reverse Engineering System"
        A["Client (#3)"] -->|"Real-time rendering"| B["3D Display"]
        C["Exporter (#4)"] -->|"File export"| D["OBJ Files"]
        E["Protocol Definitions (#5)"] -->|"Provides data structures"| A
        E -->|"Provides data structures"| C
        F["Octree Data Structure (#2.1)"] -->|"Defines hierarchy"| A
        F -->|"Defines hierarchy"| C
    end
```

Sources: [exporter/dump_obj.js:16-18]()

---

# Page: Protocol Buffer Definitions

# Protocol Buffer Definitions

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [proto/rocktree.proto](proto/rocktree.proto)

</details>



## Purpose and Scope

This page documents the Protocol Buffer (protobuf) definitions used in the Earth Reverse Engineering project. These definitions, primarily contained in the `proto/rocktree.proto` file, specify the data formats used to communicate with Google Earth's servers and decode the received binary data. Understanding these protocol buffer definitions is essential for working with the data structures that represent 3D geographical information in the project.

Sources: [proto/rocktree.proto]()

## What are Protocol Buffers?

Protocol Buffers are a language-neutral, platform-neutral mechanism for serializing structured data, developed by Google. In the Earth Reverse Engineering project, protocol buffers serve as the interface definition between the client and Google Earth's servers, providing a compact binary format that is efficient for both serialization and deserialization.

Key advantages of using Protocol Buffers in this project:
- Compact binary representation, reducing bandwidth usage
- Strongly typed messages that help ensure data integrity
- Forward and backward compatibility
- Support for nested message structures that match the hierarchical nature of geographical data

Sources: [proto/rocktree.proto]()

## Message Type Hierarchy

The protocol buffer definitions form a hierarchy that reflects the structure of the 3D geographical data:

```mermaid
graph TD
    subgraph "Root Metadata"
        PM["PlanetoidMetadata"]
    end
    
    subgraph "Node Information"
        NM["NodeMetadata"]
        NK["NodeKey"]
        BM["BulkMetadata"]
        ND["NodeData"]
    end
    
    subgraph "3D Assets"
        M["Mesh"]
        T["Texture"]
        TD["TextureData"]
    end
    
    subgraph "Other Data"
        C["Copyright"]
        CS["Copyrights"]
    end
    
    PM --> NM
    BM --> NM
    BM --> NK
    ND --> M
    ND --> NK
    M --> T
    TD --> T
    TD --> NK
    CS --> C
```

Sources: [proto/rocktree.proto]()

## Request-Response Protocol

The client interacts with Google Earth's servers through a series of requests and responses defined by the protocol buffer messages:

```mermaid
sequenceDiagram
    participant Client
    participant Server
    
    Client->>Server: BulkMetadataRequest(NodeKey)
    Server->>Client: BulkMetadata
    Note over Client,Server: Retrieves metadata for a node and its children
    
    Client->>Server: NodeDataRequest(NodeKey, texture_format, imagery_epoch)
    Server->>Client: NodeData
    Note over Client,Server: Retrieves 3D data for a specific node
    
    Client->>Server: TextureDataRequest(NodeKey, texture_format, view_direction)
    Server->>Client: TextureData
    Note over Client,Server: Retrieves texture data for a specific node
    
    Client->>Server: CopyrightRequest(epoch)
    Server->>Client: Copyrights
    Note over Client,Server: Retrieves copyright information
```

Sources: [proto/rocktree.proto:5-28]()

## Key Message Types

### Request Messages

These message types are used to make requests to Google Earth's servers:

| Message Type | Purpose | Key Fields |
|--------------|---------|------------|
| `BulkMetadataRequest` | Request metadata for a node and its children | `node_key` |
| `NodeDataRequest` | Request 3D data for a node | `node_key`, `texture_format`, `imagery_epoch` |
| `TextureDataRequest` | Request texture data | `node_key`, `texture_format`, `view_direction` |
| `CopyrightRequest` | Request copyright information | `epoch` |

Sources: [proto/rocktree.proto:5-28]()

### Response Messages

These message types represent the responses from Google Earth's servers:

| Message Type | Purpose | Key Fields |
|--------------|---------|------------|
| `BulkMetadata` | Contains metadata for multiple nodes | `node_metadata`, `head_node_key`, `head_node_center` |
| `NodeData` | Contains 3D data for a node | `matrix_globe_from_mesh`, `meshes`, `node_key` |
| `TextureData` | Contains texture data | `node_key`, `textures` |
| `Copyrights` | Contains copyright information | `copyrights` |
| `PlanetoidMetadata` | Contains metadata about the planetoid | `root_node_metadata`, `radius` |

Sources: [proto/rocktree.proto:30-157]()

### Component Messages

These message types are used as components in other message types:

| Message Type | Purpose | Key Fields |
|--------------|---------|------------|
| `NodeKey` | Identifies a node in the octree | `path`, `epoch` |
| `NodeMetadata` | Contains metadata for a node | `path_and_flags`, `epoch`, `oriented_bounding_box` |
| `Mesh` | Contains 3D geometry data | `vertices`, `indices`, `texture` |
| `Texture` | Contains texture data | `data`, `format`, `width`, `height` |
| `Copyright` | Contains copyright information | `id`, `text` |

Sources: [proto/rocktree.proto:15-18](), [proto/rocktree.proto:41-60](), [proto/rocktree.proto:73-107](), [proto/rocktree.proto:109-135](), [proto/rocktree.proto:146-150]()

## Detailed Message Definitions

### Node Identification and Metadata

The `NodeKey` message type is fundamental, as it identifies a specific node in the octree:

```protobuf
message NodeKey {
    optional string path = 1;  // Octant path string (e.g., "02301032")
    optional uint32 epoch = 2; // Version number
}
```

The `path` field contains a string of digits (0-7) representing the octant path from the root of the octree to the specific node. Each digit indicates which of the eight children to traverse at that level.

The `NodeMetadata` message type contains metadata about a node:

```protobuf
message NodeMetadata {
    optional uint32 path_and_flags = 1;   // Encodes both path and node flags
    optional uint32 epoch = 2;            // Version number
    optional bytes oriented_bounding_box = 3;  // Node bounding box
    optional float meters_per_texel = 4;  // Resolution information
    // ... additional fields ...
    
    enum Flags {
        RICH3D_LEAF = 1;    // Node has 3D data
        RICH3D_NODATA = 2;  // Node has no 3D data
        LEAF = 4;           // Node is a leaf node
        NODATA = 8;         // Node has no data
        USE_IMAGERY_EPOCH = 16; // Use imagery epoch from this metadata
    }
}
```

Sources: [proto/rocktree.proto:15-18](), [proto/rocktree.proto:41-60]()

### 3D Geometry and Textures

The `Mesh` message type contains the 3D geometry data for a node:

```protobuf
message Mesh {
    optional bytes vertices = 1;        // Vertex coordinates
    optional bytes indices = 3;         // Vertex indices for triangles
    optional bytes texture_coords = 2;  // Texture coordinates
    repeated Texture texture = 6;       // Textures for this mesh
    // ... additional fields ...
    
    enum Layer {
        OVERGROUND = 0;
        TERRAIN_BELOW_WATER = 1;
        TERRAIN_ABOVE_WATER = 2;
        // ... additional layers ...
    }
}
```

The `Texture` message type contains texture data for a mesh:

```protobuf
message Texture {
    repeated bytes data = 1;           // Texture image data
    optional Format format = 2;        // Compression format
    optional uint32 width = 3;         // Width in pixels
    optional uint32 height = 4;        // Height in pixels
    optional ViewDirection view_direction = 5; // View direction for view-dependent textures
    
    enum Format {
        JPG = 1;
        DXT1 = 2;
        ETC1 = 3;
        PVRTC2 = 4;
        PVRTC4 = 5;
        CRN_DXT1 = 6;
    }
    
    enum ViewDirection {
        NADIR = 0;     // Straight down
        NORTH_45 = 1;  // 45 degrees from north
        EAST_45 = 2;   // 45 degrees from east
        SOUTH_45 = 3;  // 45 degrees from south
        WEST_45 = 4;   // 45 degrees from west
    }
}
```

Sources: [proto/rocktree.proto:73-107](), [proto/rocktree.proto:109-135]()

## Mapping to Octree Structure

The protocol buffer messages map directly to the octree data structure used to represent 3D geographical data as described in the [Octree Data Structure](#2.1) page. Here's how they relate:

```mermaid
graph TD
    A["PlanetoidMetadata (Root)"] --> B["BulkMetadata (Internal Node)"]
    B --> C["NodeData (Leaf Node 1)"]
    B --> D["NodeData (Leaf Node 2)"]
    B --> E["BulkMetadata (Internal Node)"]
    E --> F["NodeData (Leaf Node 3)"]
    E --> G["NodeData (Leaf Node 4)"]
    
    C --> H["Mesh"]
    H --> I["Texture"]
    D --> J["Mesh"]
    J --> K["Texture"]
```

1. `PlanetoidMetadata`: Represents the root of the octree and contains global metadata such as the planetoid radius.
2. `BulkMetadata`: Contains metadata for multiple nodes, typically an internal node and its immediate children.
3. `NodeData`: Contains the actual 3D data for a specific node, typically a leaf node.
4. `NodeKey`: Used to identify a specific node in the octree by its path and epoch.

The client traverses the octree by following this process:
1. Request `PlanetoidMetadata` to get the root node metadata
2. Request `BulkMetadata` for the root node to get metadata for its children
3. Recursively request `BulkMetadata` for child nodes of interest
4. Request `NodeData` for leaf nodes that need to be rendered

Sources: [proto/rocktree.proto:30-39](), [proto/rocktree.proto:62-71](), [proto/rocktree.proto:152-157]()

## Data Flow in the Client

The client uses these protocol buffer definitions to communicate with Google Earth's servers and process the received data:

```mermaid
flowchart TD
    A["Client Application"] --> B["Create Request (NodeDataRequest, etc.)"]
    B --> C["Send HTTP Request to Google Earth Servers"]
    C --> D["Receive Binary Response"]
    D --> E["Deserialize with Protocol Buffers"]
    E --> F["Process Message (NodeData, etc.)"]
    F --> G1["Extract 3D Meshes and Textures"]
    F --> G2["Update Internal Octree Structure"]
    G1 --> H1["Render 3D View"]
    G1 --> H2["Export to OBJ Format"]
```

The protocol buffer compiler generates code that allows the client to:
1. Create request messages to send to Google Earth's servers
2. Parse binary responses into structured message objects
3. Access the fields of these message objects to extract the 3D data

When `.proto` files are compiled, they generate corresponding `.pb.h` and `.pb.cc` files that are used by the client code to serialize and deserialize the protocol buffer messages.

Sources: [proto/rocktree.proto]()

## Binary Encoding Details

Protocol Buffers encode data fields efficiently for transmission and storage. For the Earth Reverse Engineering project, the following encoding patterns are noteworthy:

### Packed Repeated Fields

Several fields are marked as `[packed = true]`, which provides a more compact encoding for repeated numeric fields:

```protobuf
repeated double head_node_center = 3 [packed = true];
repeated float meters_per_texel = 4 [packed = true];
```

### Binary Blobs

3D geometry data is often stored as binary blobs using the `bytes` type:

```protobuf
optional bytes vertices = 1;
optional bytes indices = 3;
optional bytes texture_coords = 2;
```

These binary blobs typically contain tightly packed arrays of numerical data that must be interpreted according to specific formats defined in the client code.

### Enumerations

Enumerations are used to define sets of related constants:

```protobuf
enum Format {
    JPG = 1;
    DXT1 = 2;
    ETC1 = 3;
    PVRTC2 = 4;
    PVRTC4 = 5;
    CRN_DXT1 = 6;
}
```

These enumerations help the client interpret the data correctly and make appropriate processing decisions.

Sources: [proto/rocktree.proto:33-34](), [proto/rocktree.proto:74-79](), [proto/rocktree.proto:113-120]()

## Summary

The Protocol Buffer definitions in the Earth Reverse Engineering project define the data structures used to communicate with Google Earth's servers. They encode requests for 3D geographical data and decode the responses, providing a structured representation that the client can use for rendering or exporting.

Key points:
- Protocol Buffers provide a compact, efficient serialization format
- The primary message types include requests, responses, and component messages
- The message hierarchy reflects the octree structure used to organize geographical data
- Binary data fields contain 3D geometry and texture data that requires additional processing

By understanding these protocol buffer definitions, developers can gain insight into how the Earth Reverse Engineering project communicates with Google Earth's servers and processes the received data.

Sources: [proto/rocktree.proto]()