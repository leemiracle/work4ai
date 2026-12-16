<!-- source: DeepWiki mcp.deepwiki.com · repo deepnight/ldtk · page 5 Rendering System · fetched 2026-11-12 -->

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/css/app.min.css
- app/assets/css/app.scss
- app/assets/tpl/editAllAutoLayerRules.html
- app/assets/tpl/editLayerDefs.html
- app/assets/tpl/entityInstanceEditor.html
- app/assets/tpl/levelInstanceForm.html
- app/assets/tpl/pages/editor.html
- app/assets/tpl/pages/home.html
- app/assets/tpl/worldPanel.html
- docs/CHANGELOG.md
- src/electron.renderer/App.hx
- src/electron.renderer/EditorTypes.hx
- src/electron.renderer/GenericLevelElementGroup.hx
- src/electron.renderer/Tool.hx
- src/electron.renderer/WorldTool.hx
- src/electron.renderer/data/DataTypes.hx
- src/electron.renderer/data/Level.hx
- src/electron.renderer/data/def/LayerDef.hx
- src/electron.renderer/data/inst/LayerInstance.hx
- src/electron.renderer/display/LevelRender.hx
- src/electron.renderer/display/Rulers.hx
- src/electron.renderer/display/WorldRender.hx
- src/electron.renderer/misc/JsTools.hx
- src/electron.renderer/page/Editor.hx
- src/electron.renderer/page/Home.hx
- src/electron.renderer/tool/ResizeTool.hx
- src/electron.renderer/tool/SelectionTool.hx
- src/electron.renderer/tool/lt/EntityTool.hx
- src/electron.renderer/tool/lt/IntGridTool.hx
- src/electron.renderer/tool/lt/TileTool.hx
- src/electron.renderer/ui/CommandPalette.hx
- src/electron.renderer/ui/Cursor.hx
- src/electron.renderer/ui/EntityInstanceEditor.hx
- src/electron.renderer/ui/LevelInstanceForm.hx
- src/electron.renderer/ui/modal/ContextMenu.hx
- src/electron.renderer/ui/modal/DebugMenu.hx
- src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx
- src/electron.renderer/ui/modal/panel/EditLayerDefs.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx

</details>



This page provides an overview of the LDtk rendering system, which is responsible for displaying levels, worlds, entities, and UI components on screen. The rendering system handles both world-level visualization (showing multiple levels in relation to each other) and detailed level editing views. For information about specific rendering features like auto-layer rule rendering, see [Auto-Layer Rules](#6.1).

## Core Rendering Components

The LDtk rendering system consists of several key components that work together to display the editor's contents:

```mermaid
graph TD
    subgraph "Editor Process"
        Editor["Editor class"]
        Camera["Camera"]
        WorldRender["WorldRender"]
        LevelRender["LevelRender"]
        Rulers["Rulers"]
    end
    
    Editor --> WorldRender
    Editor --> LevelRender
    Editor --> Camera
    Editor --> Rulers
    
    WorldRender --> WorldLevels["World Level Renders"]
    LevelRender --> LayerRenders["Layer Renders"]
    
    Camera --> WorldRender
    Camera --> LevelRender
```

Sources:
- [src/electron.renderer/page/Editor.hx:50-56]()
- [src/electron.renderer/display/WorldRender.hx:3-22]()
- [src/electron.renderer/display/LevelRender.hx:3-11]()

The rendering system follows a hierarchical structure:

- **Editor**: Coordinates all rendering processes and contains the world and level renderers
- **Camera**: Manages view position, zoom, and viewport settings
- **WorldRender**: Renders the world view showing all levels in their spatial relationships
- **LevelRender**: Renders the active level with all its layers when editing a specific level
- **Layer Renderers**: Specialized renderers for each layer type (IntGrid, Tiles, Entities, etc.)

## Rendering Modes

LDtk has two primary rendering modes that serve different purposes:

```mermaid
graph LR
    subgraph "Rendering Modes"
        WorldMode["World Mode"]
        LevelMode["Level Mode"]
    end
    
    WorldMode --> WorldRender["WorldRender active<br>LevelRender paused"]
    LevelMode --> LevelRender["LevelRender active<br>WorldRender visible but inactive"]
    
    Event["ToggleWorldMode event"] --> Switch["Switch between modes"]
    Switch --> WorldMode
    Switch --> LevelMode
```

Sources:
- [src/electron.renderer/page/Editor.hx:47-48]()
- [src/electron.renderer/display/LevelRender.hx:74-97]()
- [src/electron.renderer/display/WorldRender.hx:122-139]()

### World Mode
When in World Mode, the `WorldRender` component is active, showing all levels positioned within the world. This allows users to:
- View and arrange the relative positions of all levels
- Manage level connections and relationships
- See a high-level overview of the project structure

### Level Mode
In Level Mode, the `LevelRender` component takes over, displaying the currently selected level with all its layers. This mode is used for:
- Detailed editing of level contents
- Placing and manipulating tiles and entities
- Configuring layer properties and settings

The mode can be toggled using the `C_ToggleWorldMode` command, typically bound to the `SHIFT+W` or `~` keys.

## WorldRender System

The `WorldRender` class is responsible for rendering the world view, including all levels and their spatial relationships.

```mermaid
flowchart TD
    WorldRender["WorldRender class"]
    WorldLayers["World Layers (by depth)"]
    WorldLevels["World Level Renders"]
    
    WorldRender --> WorldLayers
    WorldLayers --> WorldLevels
    
    WorldLevels --> |"Components per level"| LevelComponents
    
    subgraph LevelComponents
        bgWrapper["Background Wrapper"]
        outline["Level Outline"]
        render["Level Render"]
        fadeMask["Fade Mask"]
        identifier["Level Identifier"]
        fieldsRender["Fields Render"]
    end
```

Sources:
- [src/electron.renderer/display/WorldRender.hx:22-50]()
- [src/electron.renderer/display/WorldRender.hx:396-437]()

Key features of the WorldRender system:

1. **Level Representation**: Each level is represented by a `WorldLevelRender` object containing various visual elements
2. **Depth Management**: Levels are organized in depth layers to support the Z-ordering of levels
3. **Level Field Display**: Custom level fields can be displayed in the world view
4. **Grid System**: The world includes customizable grid rendering to aid level placement
5. **Level Highlighting**: The current level is highlighted in the world view

## LevelRender System

The `LevelRender` class manages the rendering of the active level and all its layers during level editing.

```mermaid
flowchart TD
    LevelRender["LevelRender class"]
    layersWrapper["Layers Wrapper"]
    layerRenders["Layer Renders"]
    
    LevelRender --> layersWrapper
    layersWrapper --> layerRenders
    
    LevelRender --> UI["UI Elements"]
    
    subgraph UI
        bgColor["Background Color"]
        bgImage["Background Image"]
        bounds["Level Bounds"]
        grid["Level Grid"]
        temp["Temporary Graphics"]
    end
    
    layerRenders --> InvalidationSystem["Invalidation System"]
```

Sources:
- [src/electron.renderer/display/LevelRender.hx:12-65]()
- [src/electron.renderer/display/LevelRender.hx:33-40]()

The LevelRender system includes:

1. **Layer Management**: Manages rendering of all layer types (IntGrid, Tiles, Entities, AutoLayer)
2. **Background Rendering**: Handles level background color and image
3. **Grid Rendering**: Renders the level grid based on current settings
4. **Bounds Display**: Shows the level boundaries
5. **Temporary Graphics**: Provides tools for debugging and temporary visual elements

## Invalidation System

Both rendering systems use an invalidation mechanism to efficiently update only what has changed, rather than redrawing everything each frame:

```mermaid
flowchart LR
    subgraph "Event Sources"
        UserAction["User Actions"]
        ToolEdits["Tool Edits"]
        DataChanges["Data Changes"]
    end
    
    subgraph "Event System"
        GlobalEvents["Global Event System"]
    end
    
    subgraph "Invalidation"
        WorldInvalidation["WorldRender Invalidation"]
        LevelInvalidation["LevelRender Invalidation"]
    end
    
    UserAction --> GlobalEvents
    ToolEdits --> GlobalEvents
    DataChanges --> GlobalEvents
    
    GlobalEvents --> WorldInvalidation
    GlobalEvents --> LevelInvalidation
    
    WorldInvalidation --> WorldPartialUpdate["Update affected world elements"]
    LevelInvalidation --> LayerPartialUpdate["Update affected level elements"]
```

Sources:
- [src/electron.renderer/display/WorldRender.hx:320-375]()
- [src/electron.renderer/display/LevelRender.hx:73-150]()

### WorldRender Invalidation
- `invalidateLevelRender`: Marks a level for visual redraw
- `invalidateLevelFields`: Marks a level's custom fields for update
- `invalidateLevelIdentifier`: Triggers a redraw of a level's identifier
- `invalidateAll`: Marks all levels for complete redraw

### LevelRender Invalidation
- `invalidateLayer`: Marks a specific layer for redraw
- `invalidateUiAndBg`: Updates UI elements and background
- `invalidateGrid`: Updates the grid rendering
- `invalidateAll`: Triggers a complete redraw of the level

## Layer Rendering

Different layer types require specialized rendering approaches:

### IntGrid Layer Rendering
- Renders cells based on integer values
- Maps values to colors defined in layer settings
- Supports optional grid value display

### Tile Layer Rendering
- Efficiently batches tiles for rendering
- Handles tile rotation and flipping
- Manages tileset resources

### Entity Layer Rendering
- Renders entities according to their defined visual styles
- Supports tile-based, shape-based, and custom entity rendering
- Displays entity fields when appropriate

### AutoLayer Rendering
- Processes rules to generate tile output
- Caches results for performance
- Updates when source data changes

Sources:
- [src/electron.renderer/data/inst/LayerInstance.hx:39-60]()
- [src/electron.renderer/display/LevelRender.hx:336-450]()

## Special Rendering Features

### Asynchronous Rendering

The rendering system supports asynchronous updates for complex operations:

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant AutoLayer as "AutoLayer System"
    participant LevelRender
    
    User->>Editor: Edit IntGrid value
    Editor->>AutoLayer: Apply rules
    Note over AutoLayer: Process rules asynchronously
    AutoLayer-->>LevelRender: Update visual cache
    LevelRender-->>Editor: Display updated tiles
```

Sources:
- [src/electron.renderer/data/def/LayerDef.hx:33]()
- [src/electron.renderer/display/LevelRender.hx:336-362]()

The `useAsyncRender` property on layers enables asynchronous tile updates, which delays rendering by a few milliseconds after editing to maintain responsiveness during complex operations.

### Parallax Effects

The rendering system supports parallax scrolling for layers:

- `parallaxFactorX` and `parallaxFactorY`: Control the amount of parallax effect
- `parallaxScaling`: Determines whether zoom affects parallax
- Camera computes parallax offsets when rendering layers

Sources:
- [src/electron.renderer/data/def/LayerDef.hx:26-29]()
- [src/electron.renderer/data/inst/LayerInstance.hx:34-38]()

### Transparency Settings

Several opacity settings affect how layers are rendered:

- `displayOpacity`: Normal opacity of a layer
- `inactiveOpacity`: Opacity when the layer is not the active one
- Single layer mode: Emphasizes the active layer by reducing opacity of others

Sources:
- [src/electron.renderer/data/def/LayerDef.hx:19-20]()

## Performance Considerations

The rendering system includes several optimizations to maintain performance:

1. **Invalidation System**: Only updates what has changed
2. **Auto-layer Caching**: Caches rule outputs to avoid reprocessing
3. **Asynchronous Rendering**: Processes complex updates in the background
4. **Visibility Culling**: Only renders what's visible in the viewport

Sources:
- [src/electron.renderer/page/Editor.hx:389-406]()
- [src/electron.renderer/data/inst/LayerInstance.hx:45-56]()

For large projects, enabling the asynchronous rendering option for complex auto-layers can significantly improve editing performance.

---

