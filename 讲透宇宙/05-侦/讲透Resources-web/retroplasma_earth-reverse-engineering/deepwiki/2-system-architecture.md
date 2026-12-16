<!-- source: DeepWiki mcp.deepwiki.com · repo retroplasma/earth-reverse-engineering · page 2 System Architecture · fetched 2026-11-16 -->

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

