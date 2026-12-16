<!-- source: DeepWiki mcp.deepwiki.com · repo GothicKit/ZenKit · extra page Way Networks · fetched 2026-11-16 -->

# Way Networks

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [include/zenkit/World.hh](include/zenkit/World.hh)
- [include/zenkit/world/WayNet.hh](include/zenkit/world/WayNet.hh)
- [src/World.cc](src/World.cc)
- [src/world/WayNet.cc](src/world/WayNet.cc)
- [tests/TestWorld.cc](tests/TestWorld.cc)

</details>



Way networks provide NPC navigation and pathfinding capabilities in Gothic worlds. A way network (`WayNet`) consists of waypoints (`WayPoint`) connected by edges, forming a directed graph that NPCs use to navigate through the game world.

For information about the broader world structure that contains way networks, see [World Structure](#3.1.1). For details about NPC entities that use way networks for navigation, see [VOB Types Reference](#3.2.2).

## Data Structure

Way networks are represented by two primary classes: `WayPoint` and `WayNet`.

**Class Hierarchy**

```mermaid
classDiagram
    class Object {
        <<abstract>>
        +load(ReadArchive& r, GameVersion version)
        +save(WriteArchive& w, GameVersion version)
    }
    
    class WayPoint {
        +string name
        +int32_t water_depth
        +bool under_water
        +Vec3 position
        +Vec3 direction
        +bool free_point
        +load(ReadArchive& r, GameVersion version)
        +save(WriteArchive& w, GameVersion version)
    }
    
    class WayNet {
        +vector~shared_ptr~WayPoint~~ points
        +vector~pair~shared_ptr~WayPoint~, shared_ptr~WayPoint~~~ edges
        +load(ReadArchive& r, GameVersion version)
        +save(WriteArchive& w, GameVersion version)
    }
    
    Object <|-- WayPoint
    Object <|-- WayNet
    WayNet o-- WayPoint : contains
```

Sources: [include/zenkit/world/WayNet.hh:16-44]()

### WayPoint Structure

The `WayPoint` class represents a single navigation point in the world. Each waypoint contains spatial information and environmental properties.

| Member | Type | Description |
|--------|------|-------------|
| `name` | `std::string` | Identifier for the waypoint (e.g., "LOCATION_28_07", "CASTLE_MOVEMENT_STRAIGHT3") |
| `water_depth` | `std::int32_t` | Depth of water at this waypoint (0 if not in water) |
| `under_water` | `bool` | Whether the waypoint is underwater |
| `position` | `Vec3` | 3D coordinates of the waypoint in world space |
| `direction` | `Vec3` | Normalized direction vector indicating waypoint orientation |
| `free_point` | `bool` | Internal flag indicating whether the waypoint is a standalone point |

Sources: [include/zenkit/world/WayNet.hh:16-28](), [tests/TestWorld.cc:312-325]()

### WayNet Structure

The `WayNet` class represents the complete navigation graph as an adjacency list structure.

| Member | Type | Description |
|--------|------|-------------|
| `points` | `std::vector<std::shared_ptr<WayPoint>>` | All waypoints in the network |
| `edges` | `std::vector<std::pair<std::shared_ptr<WayPoint>, std::shared_ptr<WayPoint>>>` | Directed edges connecting waypoints |

Sources: [include/zenkit/world/WayNet.hh:30-44](), [tests/TestWorld.cc:308-310]()

## Graph Structure

The way network forms a directed graph where waypoints are nodes and edges define traversable paths between them.

**Graph Representation**

```mermaid
graph LR
    subgraph "WayNet Graph Structure"
        WP1["WayPoint A<br/>position: Vec3<br/>direction: Vec3"]
        WP2["WayPoint B<br/>position: Vec3<br/>direction: Vec3"]
        WP3["WayPoint C<br/>position: Vec3<br/>direction: Vec3"]
        WP4["WayPoint D<br/>position: Vec3<br/>direction: Vec3"]
        
        WP1 -->|"Edge (A→B)"| WP2
        WP2 -->|"Edge (B→C)"| WP3
        WP1 -->|"Edge (A→D)"| WP4
        WP3 -->|"Edge (C→D)"| WP4
    end
    
    subgraph "points vector"
        P1["points[0] = WP_A"]
        P2["points[1] = WP_B"]
        P3["points[2] = WP_C"]
        P4["points[3] = WP_D"]
    end
    
    subgraph "edges vector"
        E1["edges[0] = (WP_A, WP_B)"]
        E2["edges[1] = (WP_B, WP_C)"]
        E3["edges[2] = (WP_A, WP_D)"]
        E4["edges[3] = (WP_C, WP_D)"]
    end
```

Sources: [include/zenkit/world/WayNet.hh:39-43](), [src/world/WayNet.cc:36-47]()

### Free Points vs Edge Points

Waypoints can exist in two categories:

- **Free Points**: Standalone waypoints stored in the `points` vector with `free_point = true`. These are directly serialized during save operations.
- **Edge Points**: Waypoints that only exist as part of edges. If a waypoint is referenced by fewer than 3 shared pointers, it's added to the `points` vector during loading.

Sources: [src/world/WayNet.cc:32-47]()

## Serialization Format

Way networks are serialized as part of the world archive under the object name "WayNet".

**Serialization Flow**

```mermaid
flowchart TD
    subgraph "Loading (WayNet::load)"
        L1["Read waynetVersion (int)"]
        L2["Read numWaypoints (int)"]
        L3["Load numWaypoints WayPoint objects<br/>Set free_point = true"]
        L4["Read numWays (int)"]
        L5["For each edge:<br/>- Read wayl WayPoint<br/>- Read wayr WayPoint<br/>- Add to edges vector"]
        L6["If use_count < 3,<br/>add to points vector"]
        
        L1 --> L2 --> L3 --> L4 --> L5 --> L6
    end
    
    subgraph "Saving (WayNet::save)"
        S1["Write waynetVersion = 1"]
        S2["Count free points<br/>(free_point == true)"]
        S3["Write numWaypoints (count)"]
        S4["Save all free point WayPoint objects"]
        S5["Write numWays (edges.size)"]
        S6["For each edge:<br/>- Write wayl WayPoint<br/>- Write wayr WayPoint"]
        
        S1 --> S2 --> S3 --> S4 --> S5 --> S6
    end
```

Sources: [src/world/WayNet.cc:26-73]()

### Archive Format Details

The `WayNet` serialization format consists of:

1. **Version Header**: `waynetVersion` (always 1)
2. **Free Points Section**:
   - `numWaypoints`: Count of standalone waypoints
   - Array of `WayPoint` objects (free points)
3. **Edges Section**:
   - `numWays`: Count of edges
   - For each edge: `wayl` (left waypoint) and `wayr` (right waypoint)

Each `WayPoint` serializes as:
- `wpName`: String identifier
- `waterDepth`: Integer depth value
- `underWater`: Boolean flag
- `position`: Vec3 world coordinates
- `direction`: Vec3 direction vector

Sources: [src/world/WayNet.cc:10-24](), [src/world/WayNet.cc:50-73]()

## Integration with World

Way networks are loaded as a named component of the world structure during world deserialization.

**World Loading Sequence**

```mermaid
sequenceDiagram
    participant World
    participant ReadArchive as "ReadArchive"
    participant WayNet
    
    World->>ReadArchive: read_object_begin("oCWorld:zCWorld")
    
    loop For each world component
        ReadArchive->>ReadArchive: read_object_begin(hdr)
        
        alt hdr.object_name == "WayNet"
            World->>ReadArchive: read_object<WayNet>(version)
            ReadArchive->>WayNet: WayNet::load(r, version)
            WayNet->>WayNet: Load waypoints and edges
            WayNet-->>World: way_net shared_ptr
        else hdr.object_name == "MeshAndBsp"
            World->>World: Load mesh and BSP
        else hdr.object_name == "VobTree"
            World->>World: Load VOBs
        end
    end
```

Sources: [src/World.cc:128-129](), [include/zenkit/World.hh:85-86]()

### World Member Access

The `World` class exposes the way network through a shared pointer:

```cpp
std::shared_ptr<WayNet> way_net;
```

This allows multiple components to reference the same way network without ownership concerns. In save games and regular world files, the way network is always present.

Sources: [include/zenkit/World.hh:86](), [src/World.cc:218-220]()

## Usage Patterns

**Accessing Waypoints**

```mermaid
flowchart LR
    subgraph "Load World"
        W1["World world;<br/>world.load(stream)"]
        W2["auto& waynet = *world.way_net"]
    end
    
    subgraph "Access Points"
        P1["waynet.points.size()<br/>(e.g., 2784 points)"]
        P2["auto& wp = *waynet.points[i]"]
        P3["wp.name<br/>wp.position<br/>wp.direction"]
    end
    
    subgraph "Access Edges"
        E1["waynet.edges.size()<br/>(e.g., 3500 edges)"]
        E2["auto& [from, to] = waynet.edges[i]"]
        E3["from->position<br/>to->position"]
    end
    
    W1 --> W2
    W2 --> P1
    W2 --> E1
    P1 --> P2 --> P3
    E1 --> E2 --> E3
```

Sources: [tests/TestWorld.cc:307-326]()

### Typical Access Pattern

To iterate through all waypoints in a loaded world:

```cpp
for (const auto& wp : world.way_net->points) {
    // Access waypoint properties
    const std::string& name = wp->name;
    const Vec3& pos = wp->position;
    const Vec3& dir = wp->direction;
    bool underwater = wp->under_water;
}
```

To iterate through all edges (connections):

```cpp
for (const auto& [from, to] : world.way_net->edges) {
    // Calculate path between waypoints
    Vec3 path_vector = to->position - from->position;
    float distance = glm::length(path_vector);
}
```

Sources: [include/zenkit/world/WayNet.hh:40-43](), [tests/TestWorld.cc:308-325]()

## Version Compatibility

The way network format is consistent across Gothic 1 and Gothic 2. The `waynetVersion` field in the serialized format is always set to 1, and the structure remains unchanged between game versions.

Sources: [src/world/WayNet.cc:27](), [src/world/WayNet.cc:51]()

---

