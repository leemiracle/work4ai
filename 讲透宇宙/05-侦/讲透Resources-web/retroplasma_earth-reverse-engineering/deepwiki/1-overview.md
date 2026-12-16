<!-- source: DeepWiki mcp.deepwiki.com · repo retroplasma/earth-reverse-engineering · page 1 Overview · fetched 2026-11-16 -->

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

