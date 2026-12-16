<!-- source: DeepWiki mcp.deepwiki.com · repo retroplasma/earth-reverse-engineering · page 4 Exporter · fetched 2026-11-16 -->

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

