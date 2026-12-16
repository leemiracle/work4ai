<!-- source: DeepWiki mcp.deepwiki.com · repo retroplasma/earth-reverse-engineering · page 5 Protocol Buffer Definitions · fetched 2026-11-16 -->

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