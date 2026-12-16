<!-- source: DeepWiki mcp.deepwiki.com · repo FyroxEngine/Fyrox · page 6 Scene System · fetched 2026-11-12 -->

# Scene System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- examples/2d.rs
- fyrox-core/src/log.rs
- fyrox-core/src/pool/mod.rs
- fyrox-core/src/pool/multiborrow.rs
- fyrox-core/src/pool/payload.rs
- fyrox-graph/src/lib.rs
- fyrox-graphics/src/error.rs
- fyrox-impl/src/engine/error.rs
- fyrox-impl/src/resource/model/mod.rs
- fyrox-impl/src/scene/graph/mod.rs
- fyrox-impl/src/scene/mod.rs
- fyrox-impl/src/scene/node/mod.rs
- fyrox-ui/src/node/mod.rs

</details>



The Scene System in Fyrox Engine is a fundamental architecture that organizes and manages the game world. It provides structures for representing spatial relationships between objects, rendering mechanisms, and specialized subsystems for 2D and 3D game development. This page covers the core components of the Scene System, focusing on its organization and primary features.

For resource management details, see [Resource Management](#3). For specifics about the rendering pipeline, see [Rendering System](#5).

## Overview

The Scene System serves as the central organizing structure in Fyrox, managing game objects (referred to as nodes) in a hierarchical graph. It provides mechanisms for:

1. Organizing entities in a parent-child relationship
2. Transforming nodes in local and world space
3. Updating and rendering game objects
4. Supporting specialized node types for various game features
5. Managing cameras, lighting, and visual effects

```mermaid
graph TD
    subgraph "Scene System"
        Scene["Scene"] --> Graph["Scene Graph"]
        Graph --> Node["Node"]
        Node --> |"contains"|Component["Components"]
        Node --> |"may have"|Children["Child Nodes"]
        
        Scene --> |"manages"|Physics["Physics Simulation"]
        Scene --> |"contains"|Camera["Camera System"]
        Scene --> |"contains"|Light["Lighting System"]
        Scene --> |"may contain"|TileMap["TileMap System"]
        Scene --> |"may contain"|NavMesh["Navigation System"]
    end
```

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:53-84]()

## Scene Graph

The Scene Graph is the core data structure of the Scene System, organizing all game objects in a hierarchical tree. Each node in the graph can have a parent and multiple children, creating a transformation hierarchy.

```mermaid
classDiagram
    class Scene {
        +graph: Graph
        +update(dt: f32)
        +physics_step()
        +pre_render()
        +render(context)
    }
    
    class Graph {
        +root: Handle~Node~
        +base_nodes: Pool~Base~
        +add_node(node: Node) Handle~Node~
        +find_by_name(name: String) Handle~Node~
        +try_get(handle: Handle~Node~) Option~&Node~
        +try_get_mut(handle: Handle~Node~) Option~&mut Node~
    }
    
    class Node {
        +name: String
        +parent: Handle~Node~
        +children: Vec~Handle~Node~~
        +local_transform: Transform
        +update(context)
        +pre_render(context)
        +render(context)
        +global_transform() Matrix4~f32~
    }
    
    class Base {
        +name: String
        +parent: Handle~Node~
        +children: Vec~Handle~Node~~
        +local_transform: Transform
        +visibility: bool
    }
    
    Scene --> Graph
    Graph --> Node: contains
    Node --|> Base: extends
    Node --> Node: parent/child
```

The Scene Graph provides several key capabilities:

1. **Hierarchical Organization**: Nodes can be arranged in parent-child relationships, allowing for complex scene structures
2. **Transform Inheritance**: Child nodes inherit transforms from their parents
3. **Scene Traversal**: The graph can be traversed for operations like rendering, physics updates, and other scene-wide processes
4. **Node Management**: Nodes can be added, removed, and looked up by name or handle

Every node in the scene graph has a local transform that defines its position, rotation, and scale relative to its parent. The global transform of a node is calculated by combining its local transform with the global transform of its parent.

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:67-84]()

## Node System

The Node System provides different types of specialized nodes for building game worlds. Every node has a base structure with common properties and can be extended with components to add specific behaviors.

```mermaid
graph TD
    subgraph "Node Hierarchy"
        Base["Base (Common Properties)"]
        Node["Node (Abstract)"]
        
        Base --> Node
        
        Node --> Camera["Camera"]
        Node --> Light["Light"]
        Node --> Mesh["Mesh"]
        Node --> TileMap["TileMap"]
        Node --> Sound["Sound"]
        Node --> ParticleSystem["ParticleSystem"]
        Node --> NavMesh["Navigation Mesh"]
        
        Light --> PointLight["Point Light"]
        Light --> SpotLight["Spot Light"]
        Light --> DirectionalLight["Directional Light"]
        
        Camera --> PerspectiveCamera["Perspective Camera"]
        Camera --> OrthographicCamera["Orthographic Camera"]
    end
```

### Base Properties

All nodes share common properties defined in the `Base` structure:

- **Name**: Identifying string for the node
- **Parent**: Handle to the parent node
- **Children**: List of handles to child nodes
- **Local Transform**: Position, rotation, and scale relative to parent
- **Visibility**: Flag controlling whether the node is rendered

### Node Types

The Scene System provides various specialized node types:

1. **Camera**: Defines viewports into the scene (perspective or orthographic)
2. **Light**: Provides illumination (point, spot, or directional)
3. **Mesh**: Renders 3D or 2D geometry
4. **TileMap**: Creates 2D worlds using tiles (described in more detail below)
5. **NavMesh**: Enables pathfinding for AI entities
6. **Sound**: Plays audio in 3D space
7. **ParticleSystem**: Renders particle effects

Each node type implements specific functionality through the NodeTrait interface, which defines methods for updating, rendering, and other specialized behaviors.

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:72-82](), [examples/2d.rs:60-131]()

## Camera System

The Camera System defines viewports that determine how the scene is rendered. Cameras capture the scene from specific positions and projections, rendering to the screen or render targets.

```mermaid
classDiagram
    class Camera {
        +projection: Projection
        +view_matrix: Matrix4~f32~
        +projection_matrix: Matrix4~f32~
        +calculate_view_matrix()
        +calculate_projection_matrix()
    }
    
    class Projection {
        <<enumeration>>
        Perspective(PerspectiveProjection)
        Orthographic(OrthographicProjection)
    }
    
    class PerspectiveProjection {
        +fov: f32
        +aspect_ratio: f32
        +z_near: f32
        +z_far: f32
    }
    
    class OrthographicProjection {
        +vertical_size: f32
        +z_near: f32
        +z_far: f32
    }
    
    Camera --> Projection
    Projection --> PerspectiveProjection
    Projection --> OrthographicProjection
```

Key features of the Camera System:

1. **Multiple Projection Types**: Supports both perspective and orthographic projections
2. **View and Projection Matrices**: Generates matrices for transforming scene objects into view space
3. **Frustum Culling**: Optimizes rendering by discarding objects outside the camera's view
4. **Camera Controllers**: Can be extended with controllers for player movement, cinematic sequences, etc.

In 2D games, orthographic cameras are typically used to provide a flat view of the scene, while 3D games generally use perspective cameras to create depth.

The code example in `examples/2d.rs` demonstrates creating an orthographic camera for a 2D scene:

```rust
let camera = CameraBuilder::new(BaseBuilder::new())
    .with_projection(Projection::Orthographic(OrthographicProjection {
        z_near: -0.1,
        z_far: 16.0,
        vertical_size: 2.0,
    }))
    .build(&mut scene.graph);
```

Sources: [examples/2d.rs:63-69]()

## TileMap System

The TileMap System is a specialized feature for 2D game development that allows creating game worlds using small reusable tiles. This system is particularly useful for creating platformers, top-down games, and other 2D genres.

```mermaid
classDiagram
    class TileMap {
        +tile_set: InheritableVariable~Option~TileSetResource~~
        +tiles: InheritableVariable~Option~TileMapDataResource~~
        +tile_scale: InheritableVariable~Vector2~f32~~
        +active_brush: InheritableVariable~Option~TileMapBrushResource~~
        +before_effects: Vec~TileMapEffectRef~
        +after_effects: Vec~TileMapEffectRef~
        +get_tile_at(position: Vector2~i32~) Option~Tile~
        +set_tile_at(position: Vector2~i32~, handle: TileDefinitionHandle)
        +clear()
    }
    
    class TileSet {
        +pages: TileGridMap~TileSetPage~
        +colliders: Vec~TileSetColliderLayer~
        +properties: Vec~TileSetPropertyLayer~
        +get_tile_render_data(handle: TileDefinitionHandle) Option~TileRenderData~
        +has_tile_at(page: Vector2~i32~, tile: Vector2~i32~) bool
    }
    
    class TileMapBrush {
        +tile_set: Option~TileSetResource~
        +pages: TileGridMap~TileMapBrushPage~
        +macros: BrushMacroInstanceList
        +tile_set() Option~TileSetResource~
        +has_tile_at(page: Vector2~i32~, tile: Vector2~i32~) bool
    }
    
    class Tile {
        +position: Vector2~i32~
        +definition_handle: TileDefinitionHandle
    }
    
    class TileDefinitionHandle {
        +page: Vector2~i16~
        +tile: Vector2~i16~
        +is_empty() bool
        +page() Vector2~i32~
        +tile() Vector2~i32~
    }
    
    TileMap --> TileSet: references
    TileMap --> "0..*" Tile: contains
    TileMap --> TileMapBrush: can use
    Tile --> TileDefinitionHandle: references
    TileMapBrush --> TileSet: references
```

### Key Components

The TileMap System consists of several interrelated components:

#### TileMap

The `TileMap` is a node type that represents a 2D grid of tiles. It references a `TileSet` resource that defines the appearance and properties of the tiles.

Key properties of TileMap:
- **TileSet**: Source of tile definitions
- **Tiles**: Collection of tiles with their positions
- **TileScale**: Size scaling for rendering tiles
- **Effects**: Processing hooks for custom rendering

#### TileSet

The `TileSet` is a resource that stores definitions for all tiles used in a TileMap. It organizes tiles into pages, with each tile having a unique identifier based on its page and position.

Key features of TileSet:
- **Pages**: Collections of tile definitions organized into pages
- **Colliders**: Define collision shapes for tiles
- **Properties**: Define custom properties for gameplay mechanics

#### TileMapBrush

The `TileMapBrush` is a tool for painting tiles onto a TileMap. It represents a collection of tiles arranged in a specific shape.

Key features of TileMapBrush:
- **TileSet**: Reference to the TileSet containing tile definitions
- **Pages**: Collections of brush patterns
- **Macros**: Automated tools for complex tile arrangements

#### TileDefinitionHandle

The `TileDefinitionHandle` is a unique identifier for a tile within a TileSet. It combines the page coordinates and tile coordinates to locate a specific tile definition.

Sources: [fyrox-impl/src/scene/tilemap/mod.rs:940-1025](), [fyrox-impl/src/scene/tilemap/tileset.rs:105-145](), [fyrox-impl/src/scene/tilemap/brush.rs:241-344](), [fyrox-impl/src/scene/tilemap/tile_source.rs:82-212]()

## TileMap Editor Integration

The Fyrox Engine includes a comprehensive editor for TileMaps, allowing designers to create and edit 2D worlds visually.

```mermaid
graph TD
    subgraph "TileMap Editor System"
        TileMapEditorPlugin["TileMapEditorPlugin"]
        TileSetEditor["TileSetEditor"]
        TileMapPanel["TileMapPanel"]
        PaletteWidget["PaletteWidget"]
        
        TileMapEditorPlugin --> TileSetEditor
        TileMapEditorPlugin --> TileMapPanel
        
        TileSetEditor --> PaletteWidget: "uses for tile selection"
        TileMapPanel --> PaletteWidget: "uses for tile selection"
        
        TileDrawState["TileDrawState (shared)"]
        
        TileMapEditorPlugin --> TileDrawState: "manages"
        TileSetEditor --> TileDrawState: "reads/writes"
        TileMapPanel --> TileDrawState: "reads/writes"
        PaletteWidget --> TileDrawState: "reads/writes"
        
        DrawingMode["DrawingMode"]
        DrawingMode --> TileDrawState: "part of"
    end
```

### Editor Components

The TileMap Editor consists of several integrated components:

#### TileMapEditorPlugin

The main plugin that integrates TileMap editing into the Fyrox Editor. It manages the TileMap interaction mode, the TileMap panel, and the TileSet editor.

#### TileSetEditor

A window for editing TileSets and TileMapBrushes. It provides tools for creating and modifying tile definitions, including their visual appearance, collision shapes, and properties.

#### TileMapPanel

A control panel for editing TileMaps. It provides tools for painting tiles, erasing tiles, filling areas, and other tile manipulation operations.

#### PaletteWidget

A widget for displaying and selecting tiles. It shows the available tiles in a grid and allows the user to select tiles for painting.

#### TileDrawState

A shared state that coordinates the actions between the different editor components. It tracks the currently selected tiles, the active drawing mode, and other editing state.

#### DrawingMode

The different modes for drawing tiles:
- **Draw**: Paint tiles onto the TileMap
- **Erase**: Remove tiles from the TileMap
- **FloodFill**: Fill connected areas with the same tile type
- **Pick**: Select tiles from the TileMap
- **RectFill**: Fill rectangular areas with tiles
- **NineSlice**: Create borders and fills using nine-slice scaling
- **Line**: Draw lines of tiles

Sources: [editor/src/plugins/tilemap/mod.rs:290-317](), [editor/src/plugins/tilemap/tileset.rs:68-96](), [editor/src/plugins/tilemap/panel.rs:112-166](), [editor/src/plugins/tilemap/palette.rs:72-77]()

## Navigation System

The Navigation System provides pathfinding capabilities for AI-controlled entities. It uses a Navigation Mesh (NavMesh) to define the walkable areas of the scene and calculate optimal paths.

```mermaid
graph TD
    subgraph "Navigation System"
        NavMesh["Navigation Mesh"] --> Pathfinding["Pathfinding Algorithms"]
        NavMesh --> NavMeshGeneration["NavMesh Generation"]
        
        NavMesh --> Areas["Walkable Areas"]
        NavMesh --> Obstacles["Obstacles"]
        
        Pathfinding --> AStar["A* Algorithm"]
        Pathfinding --> FunnelAlgorithm["Funnel Algorithm"]
        
        NavAgent["Navigation Agent"] --> NavMesh
        NavAgent --> Path["Calculated Path"]
        NavAgent --> PathFollowing["Path Following Behavior"]
    end
```

Key features of the Navigation System:

1. **Navigation Mesh**: Defines walkable areas and obstacles
2. **Pathfinding Algorithms**: Calculates optimal paths between points
3. **Navigation Agents**: Entities that can follow calculated paths
4. **Dynamic Obstacles**: Support for moving obstacles that affect pathfinding

The Navigation System is integrated with the TileMap System, allowing for automatic generation of navigation meshes from tile-based levels.

## Scene Management Lifecycle

The Scene System defines a lifecycle for scene management that handles initialization, updates, and rendering. Understanding this lifecycle is essential for properly integrating game logic.

```mermaid
sequenceDiagram
    participant Engine
    participant Scene
    participant Graph
    participant Nodes
    participant Physics
    
    Engine->>Scene: update(dt)
    
    Scene->>Graph: pre_update(dt)
    Graph->>Nodes: pre_update(dt)
    
    Scene->>Physics: step()
    
    Scene->>Graph: update(dt)
    Graph->>Nodes: update(dt)
    
    Engine->>Scene: pre_render()
    Scene->>Graph: pre_render()
    Graph->>Nodes: pre_render()
    
    Engine->>Scene: render(context)
    Scene->>Graph: render(context)
    Graph->>Nodes: render(context)
```

The scene lifecycle consists of these main phases:

1. **Pre-Update**: Prepares nodes for the physics step
2. **Physics Step**: Simulates physics for the scene
3. **Update**: Updates node logic after physics
4. **Pre-Render**: Prepares nodes for rendering
5. **Render**: Renders nodes to the screen

Each node in the scene graph participates in this lifecycle, with different node types implementing specialized behavior for each phase.

## Conclusion

The Scene System is a fundamental component of the Fyrox Engine, providing a flexible and powerful framework for organizing game worlds. Through its hierarchical scene graph, specialized node types, and integrated subsystems like TileMap and Navigation, it offers a comprehensive solution for both 2D and 3D game development.

Key strengths of the Scene System include:

1. **Hierarchical Organization**: The scene graph provides a natural way to organize game objects
2. **Component-Based Architecture**: Nodes can be extended with components for specialized behavior
3. **Rich Node Types**: Built-in support for cameras, lights, tiles, and other game elements
4. **Integration with Editor**: Comprehensive tools for visual editing of scenes and tile maps
5. **Extensibility**: Ability to create custom node types and components for specific game needs

Understanding the Scene System is essential for effective development with Fyrox, as it forms the foundation upon which game worlds are built.

---

