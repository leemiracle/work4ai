<!-- source: DeepWiki mcp.deepwiki.com · repo amethyst/amethyst · page 3 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- Cargo.toml
- amethyst_animation/Cargo.toml
- amethyst_assets/Cargo.toml
- amethyst_audio/Cargo.toml
- amethyst_config/Cargo.toml
- amethyst_controls/Cargo.toml
- amethyst_core/Cargo.toml
- amethyst_derive/Cargo.toml
- amethyst_gltf/Cargo.toml
- amethyst_input/Cargo.toml
- amethyst_rendy/Cargo.toml
- amethyst_rendy/src/error.rs
- amethyst_rendy/src/lib.rs
- amethyst_rendy/src/pass/flat2d.rs
- amethyst_rendy/src/pass/pbr.rs
- amethyst_rendy/src/pod.rs
- amethyst_rendy/src/sprite/mod.rs
- amethyst_rendy/src/system.rs
- amethyst_tiles/Cargo.toml
- amethyst_ui/Cargo.toml
- amethyst_utils/Cargo.toml
- amethyst_window/Cargo.toml
- examples/rendy/main.rs

</details>



The Amethyst Rendering System provides a flexible, graph-based rendering architecture built on top of the `rendy` crate, which abstracts over graphics APIs like Vulkan and Metal. This page explains the core architecture of the rendering system, its components, and how they work together to render game scenes.

For information about sprite rendering, see [2D Tile Rendering](#3.3). For camera configuration, see [Camera System](#3.2).

## Architecture Overview

The rendering system in Amethyst uses a graph-based architecture that allows for flexible rendering pipelines and efficient rendering of different types of objects.

```mermaid
flowchart TD
    A["RenderingBundle"] --> B["GraphCreator"]
    B --> C["RenderGraph"]
    C --> D["Render Passes"]
    D --> E["Render Groups"]
    E --> F["Draw Commands"]
    
    G["ECS World"] --> H["Components"]
    H --> E
    
    I["Asset Storage"] --> J["Textures/Meshes"]
    J --> E
    
    K["Factory"] --- B
    L["Backend"] --- K
```

Sources: [amethyst_rendy/src/system.rs:46-59](), [amethyst_rendy/src/bundle.rs]()

Key components:
- **RenderingBundle**: Entry point for configuring the rendering system
- **GraphCreator**: Builds and manages the render graph
- **RenderGraph**: Organizes rendering operations into a directed graph
- **Render Passes**: Handle specific rendering tasks
- **Backend**: Rendering backend (Vulkan, Metal, etc.)

## Render Graph System

The render graph is the core of the rendering system, organizing rendering operations and their dependencies.

```mermaid
flowchart LR
    A["GraphCreator"] --> |"rebuild()"| B["GraphBuilder"]
    B --> |"build()"| C["Graph"]
    C --> |"run()"| D["Execute Graph"]
    
    E["RenderState"] --> F["graph: Option<Graph>"]
    E --> G["families: Families"]
    E --> H["graph_creator: G"]
    
    I["World"] --> C
    J["Resources"] --> C
    K["Factory"] --> C
```

Sources: [amethyst_rendy/src/system.rs:72-135]()

The rendering system follows a data-driven approach:
1. A `GraphCreator` implementation decides when to rebuild the graph
2. When rebuilding, it provides a configured `GraphBuilder`
3. The builder constructs a `Graph` with all rendering operations
4. Each frame, the graph is executed to render the scene

## Rendering Plugins

Amethyst provides several render plugins that handle specific rendering tasks:

| Plugin | Purpose | Source |
|--------|---------|--------|
| `RenderToWindow` | Renders to a window surface | amethyst_rendy/src/plugins/window.rs |
| `RenderPbr3D` | Physically-based rendering for 3D models | amethyst_rendy/src/plugins/pbr.rs |
| `RenderShaded3D` | Simplified shaded rendering for 3D models | amethyst_rendy/src/plugins/shaded.rs |
| `RenderFlat3D` | Unlit rendering for 3D models | amethyst_rendy/src/plugins/flat.rs |
| `RenderFlat2D` | Rendering for 2D sprites | amethyst_rendy/src/plugins/flat2d.rs |
| `RenderUi` | User interface rendering | amethyst_rendy/src/plugins/ui.rs |
| `RenderDebugLines` | Debug visualization | amethyst_rendy/src/plugins/debug_lines.rs |
| `RenderSkybox` | Sky/environment rendering | amethyst_rendy/src/plugins/skybox.rs |

Sources: [amethyst_rendy/src/lib.rs:96-118](), [examples/rendy/main.rs:640-649]()

## Render Passes and Groups

The rendering system uses a hierarchical structure of passes and groups to organize rendering operations:

```mermaid
flowchart TD
    A["RenderPlugin"] --> |"on_plan()"| B["RenderPlan"]
    B --> C["RenderGroup"]
    
    subgraph "Render Groups"
        D1["DrawFlat2D"] 
        D2["DrawPbr"]
        D3["DrawShaded"]
        D4["DrawFlat"]
        D5["DrawUi"]
        D6["DrawDebugLines"]
        D7["DrawSkybox"]
    end
    
    C --> D1
    C --> D2
    C --> D3
    C --> D4
    C --> D5
    C --> D6
    C --> D7
    
    E["prepare()"] --> D1
    F["draw_inline()"] --> D1
```

Sources: [amethyst_rendy/src/pass/flat2d.rs:101-210](), [amethyst_rendy/src/pass/pbr.rs:14-43]()

Each render group:
1. Prepares data for rendering during `prepare()`
2. Issues draw commands during `draw_inline()`
3. Cleans up resources during `dispose()`

## 2D Rendering

The 2D rendering system in Amethyst uses sprites and sprite sheets to render 2D graphics efficiently.

```mermaid
flowchart TD
    A["SpriteSheet"] --> B["texture: Handle<Texture>"]
    A --> C["sprites: Handle<Sprites>"]
    
    C --> D1["List(SpriteList)"]
    C --> D2["Grid(SpriteGrid)"]
    
    E["SpriteRender"] --> F["sprite_sheet: Handle<SpriteSheet>"]
    E --> G["sprite_number: usize"]
    
    H["DrawFlat2D"] --> I["prepare()"]
    I --> J["Process visible sprites"]
    H --> K["draw_inline()"]
    K --> L["Render sprites"]
```

Sources: [amethyst_rendy/src/sprite/mod.rs:11-134](), [amethyst_rendy/src/pass/flat2d.rs:36-203]()

Key components:
- **SpriteSheet**: Contains a texture and sprite definitions
- **Sprites**: Defines sprite positions within a texture (List or Grid)
- **SpriteRender**: Component that associates an entity with a sprite
- **DrawFlat2D**: Render group that draws opaque 2D sprites
- **DrawFlat2DTransparent**: Render group that draws transparent 2D sprites

## 3D Rendering

Amethyst supports multiple 3D rendering approaches, from simple unlit rendering to physically-based rendering (PBR).

```mermaid
flowchart TD
    A["Base3DPassDef"] --> B1["PbrPassDef"]
    A --> B2["ShadedPassDef"]
    A --> B3["FlatPassDef"]
    
    B1 --> C1["DrawPbr"]
    B1 --> C2["DrawPbrTransparent"]
    
    D["Material"] --> E["albedo: Handle<Texture>"]
    D --> F["emission: Handle<Texture>"]
    D --> G["normal: Handle<Texture>"]
    D --> H["metallic_roughness: Handle<Texture>"]
    D --> I["ambient_occlusion: Handle<Texture>"]
    D --> J["cavity: Handle<Texture>"]
```

Sources: [amethyst_rendy/src/pass/pbr.rs:14-52](), [amethyst_rendy/src/mtl.rs]()

Key components:
- **PbrPassDef**: Defines physically-based rendering
- **ShadedPassDef**: Defines simplified shaded rendering
- **FlatPassDef**: Defines unlit rendering
- **Material**: Defines surface properties for 3D objects

## Asset Processing

The rendering system includes systems for processing mesh and texture assets:

```mermaid
flowchart LR
    A["Asset File"] --> B["AssetLoader"]
    B --> C1["MeshProcessorSystem"]
    B --> C2["TextureProcessorSystem"]
    
    C1 --> D1["AssetStorage<Mesh>"]
    C2 --> D2["AssetStorage<Texture>"]
    
    E["Handle<Mesh>"] --> D1
    F["Handle<Texture>"] --> D2
    
    G["Rendering System"] --> E
    G --> F
```

Sources: [amethyst_rendy/src/system.rs:138-235]()

Key components:
- **MeshProcessorSystem**: Processes mesh data into GPU-compatible formats
- **TextureProcessorSystem**: Processes texture data into GPU-compatible formats
- **Handle<T>**: Reference to a loaded asset

## GPU Data Structures

The rendering system uses various GPU data structures (Plain Old Data, or POD) for efficient data transfer:

```mermaid
flowchart TD
    A["Pod Types"] --> B1["ViewArgs"]
    A --> B2["VertexArgs"]
    A --> B3["Environment"]
    A --> B4["Material"]
    A --> B5["SpriteArgs"]
    A --> B6["PointLight"]
    A --> B7["DirectionalLight"]
    A --> B8["SpotLight"]
```

Sources: [amethyst_rendy/src/pod.rs:22-417]()

These structures:
- Provide a direct mapping to GLSL shader uniforms and attributes
- Handle conversion between Rust types and GPU-compatible types
- Optimize data transfer between CPU and GPU

## Usage Example

To set up rendering in an Amethyst application, you add the `RenderingBundle` to your game data:

```rust
let game_data = GameDataBuilder::default()
    // Other systems...
    .add_bundle(
        RenderingBundle::<DefaultBackend>::new()
            .with_plugin(RenderToWindow::from_config_path(display_config_path)?)
            .with_plugin(RenderFlat2D::default())
            .with_plugin(RenderPbr3D::default())
            .with_plugin(RenderUi::default())
    )?;
```

Sources: [examples/rendy/main.rs:640-649]()

You can customize the rendering pipeline by:
1. Adding or removing render plugins
2. Configuring plugin parameters
3. Creating custom render plugins for specialized rendering

## Switchable Rendering

Amethyst allows dynamically switching between different rendering techniques:

```mermaid
flowchart LR
    A["RenderSwitchable3D"] --> B1["pbr: RenderPbr3D"]
    A --> B2["shaded: RenderShaded3D"] 
    A --> B3["flat: RenderFlat3D"]
    
    C["RenderMode"] --> D1["Flat"]
    C --> D2["Shaded"] 
    C --> D3["Pbr"]
    
    A --> |"on_plan(mode)"| E["Select appropriate plugin"]
```

Sources: [examples/rendy/main.rs:657-693]()

This allows for:
- Changing rendering quality at runtime
- Supporting multiple hardware capabilities
- Implementing artistic style changes

## Integration with the ECS

The rendering system integrates with Amethyst's Entity Component System (ECS):

1. Components like `Transform`, `Mesh`, `Material`, `SpriteRender` define renderable objects
2. The `SpriteVisibility` and `Visibility` resources determine what gets rendered
3. Render groups query the ECS for renderable entities
4. Changes to components automatically affect rendering

This architecture makes the rendering system data-driven and allows for efficient processing of rendering data in parallel with other game systems.

Sources: [amethyst_rendy/src/pass/flat2d.rs:114-158](), [amethyst_rendy/src/visibility.rs]()

---

