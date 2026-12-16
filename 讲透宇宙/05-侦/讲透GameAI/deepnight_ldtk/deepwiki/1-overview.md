<!-- source: DeepWiki mcp.deepwiki.com · repo deepnight/ldtk · page 1 Overview · fetched 2026-11-12 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app/assets/css/app.min.css
- app/assets/css/app.scss
- app/assets/tpl/editAllAutoLayerRules.html
- app/assets/tpl/editLayerDefs.html
- app/assets/tpl/help.html
- app/assets/tpl/pages/editor.html
- app/assets/tpl/pages/home.html
- art/palettes/colorblind-16-32x.png
- art/palettes/colorblind-16.hex
- doc.hxml
- docs/CHANGELOG.md
- main.hxml
- renderer.debug.hxml
- renderer.hxml
- src/electron.common/MacroTools.hx
- src/electron.renderer/App.hx
- src/electron.renderer/EditorTypes.hx
- src/electron.renderer/data/DataTypes.hx
- src/electron.renderer/data/def/LayerDef.hx
- src/electron.renderer/data/inst/LayerInstance.hx
- src/electron.renderer/display/LevelRender.hx
- src/electron.renderer/misc/JsTools.hx
- src/electron.renderer/page/Editor.hx
- src/electron.renderer/page/Home.hx
- src/electron.renderer/ui/CommandPalette.hx
- src/electron.renderer/ui/modal/ContextMenu.hx
- src/electron.renderer/ui/modal/DebugMenu.hx
- src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx
- src/electron.renderer/ui/modal/panel/EditLayerDefs.hx
- src/electron.renderer/ui/modal/panel/Help.hx

</details>



LDtk (Level Designer Toolkit) is a modern, efficient, and open-source 2D level editor focused on user-friendliness. This document provides a high-level overview of the LDtk application architecture, core components, and how they interact to provide a comprehensive level editing experience. For more detailed information about building the application from source, see [Build System](#1.2).

## System Purpose and Scope

LDtk serves as a comprehensive 2D level design tool that enables game developers to:
- Create and organize multi-level game worlds
- Design levels using various layer types (IntGrid, Tiles, Entities, AutoLayer)
- Define game entities with customizable properties
- Automate tile placement with rule-based systems
- Export level data as structured JSON for game engine integration

This overview focuses on the application's architecture and core systems. For detailed information about specific concepts like projects, levels, and layers, see [Core Concepts](#2).

## Application Architecture

```mermaid
graph TD
    subgraph "Electron Application"
        Main["Main Process\n(ElectronMain)"] <--> IPC["IPC Communication"]
        IPC <--> Renderer["Renderer Process\n(App.hx)"]
        
        Renderer --> Pages["Pages"]
        
        subgraph "Pages"
            Editor["Editor\n(page.Editor)"]
            Home["Home\n(page.Home)"]
            CrashReport["CrashReport"]
        end
        
        Settings["Settings.hx"] --> Main
        Settings --> Renderer
    end
    
    subgraph "Editor Components"
        Editor --> Camera["Camera"]
        Editor --> LevelRender["LevelRender"]
        Editor --> WorldRender["WorldRender"]
        Editor --> CommandPalette["CommandPalette"]
        Editor --> GlobalEvents["GlobalEventDispatcher"]
    end
    
    subgraph "Data Model"
        Project["Project"] --> Definitions["Definitions"]
        Project --> Worlds["Worlds"]
        Worlds --> Levels["Levels"]
        Levels --> LayerInstances["Layer Instances"]
        LayerInstances --> EntityInstances["Entity Instances"]
        
        Definitions --> LayerDefs["Layer Definitions"]
        Definitions --> EntityDefs["Entity Definitions"]
        Definitions --> TilesetDefs["Tileset Definitions"]
        Definitions --> EnumDefs["Enum Definitions"]
    end
    
    subgraph "Tool System"
        Editor --> ToolSystem["Tool System"]
        ToolSystem --> LayerTools["Layer Tools"]
        ToolSystem --> WorldTool["World Tool"]
        ToolSystem --> SelectionTool["Selection Tool"]
        
        LayerTools --> TileTool["Tile Tool"]
        LayerTools --> EntityTool["Entity Tool"]
        LayerTools --> IntGridTool["IntGrid Tool"]
    end
    
    Editor <--> Project
    Project <--> FileSystem["File System\n(ProjectSaver/Loader)"]
```

Sources: [src/electron.renderer/page/Editor.hx:1-40](), [src/electron.renderer/App.hx:1-45](), [src/electron.renderer/EditorTypes.hx:1-20]()

LDtk is built on Electron, which provides a framework for creating desktop applications with web technologies. The application follows a traditional Electron architecture with separate main and renderer processes, communicating through IPC (Inter-Process Communication).

## Core Components

### Pages

The application has three main pages:

1. **Home** (`page.Home`) - The landing page showing recent projects, samples, and import/new project options
2. **Editor** (`page.Editor`) - The main editing interface where users create and edit levels
3. **CrashReport** - Displayed when the application encounters an error

The `Editor` is the central component of the application, managing user interactions, tools, and coordinating the display of levels and worlds.

Sources: [src/electron.renderer/page/Home.hx:1-20](), [src/electron.renderer/page/Editor.hx:1-50]()

### Event System

LDtk employs an event-driven architecture with a `GlobalEventDispatcher` that enables loose coupling between components. Events communicate changes between different parts of the system:

```mermaid
graph LR
    User["User Action"] --> EventSystem["GlobalEventDispatcher"]
    
    EventSystem --> ProjectEvents["Project Events\n- ProjectSelected\n- ProjectSettingsChanged\n- ProjectSaved"]
    EventSystem --> LevelEvents["Level Events\n- LevelSelected\n- LevelResized\n- LevelSettingsChanged"]
    EventSystem --> LayerEvents["Layer Events\n- LayerInstanceSelected\n- LayerDefChanged\n- LayerRuleChanged"]
    EventSystem --> EntityEvents["Entity Events\n- EntityInstanceAdded\n- EntityDefChanged"]
    EventSystem --> UIEvents["UI Events\n- ViewportChanged\n- ShowDetailsChanged"]
    
    ProjectEvents --> Components["UI Components"]
    LevelEvents --> Components
    LayerEvents --> Components
    EntityEvents --> Components
    UIEvents --> Components
```

Sources: [src/electron.renderer/EditorTypes.hx:1-100](), [src/electron.renderer/page/Editor.hx:28-40]()

### Rendering System

The rendering system visualizes levels and worlds through several key components:

1. **LevelRender** - Handles rendering the active level, including layers, grid, and UI elements
2. **WorldRender** - Renders the world view showing all levels and their relationships
3. **Camera** - Manages viewport position, zoom level, and parallax effects

These components work together to provide a real-time visual representation of the project data.

Sources: [src/electron.renderer/display/LevelRender.hx:1-50](), [src/electron.renderer/page/Editor.hx:50-66]()

## Data Model

The data model represents the structure of game levels and related assets. The core data entities include:

```mermaid
classDiagram
    Project "1" --> "*" World
    Project "1" --> "1" Definitions
    World "1" --> "*" Level
    Level "1" --> "*" LayerInstance
    LayerInstance "1" --> "*" EntityInstance
    LayerInstance "1" --> "*" GridTile
    
    Definitions "1" --> "*" LayerDef
    Definitions "1" --> "*" EntityDef
    Definitions "1" --> "*" TilesetDef
    Definitions "1" --> "*" EnumDef
    
    LayerDef -- LayerInstance: instantiates
    EntityDef -- EntityInstance: instantiates
    
    class Project {
        worlds: Array<World>
        defs: Definitions
        filePath: FilePath
        backupOnSave: Bool
        jsonVersion: String
    }
    
    class World {
        iid: String
        levels: Array<Level>
        worldLayout: WorldLayout
    }
    
    class Level {
        uid: Int
        iid: String
        worldX: Int
        worldY: Int
        pxWid: Int
        pxHei: Int
        layerInstances: Array<LayerInstance>
    }
    
    class LayerInstance {
        iid: String
        layerDefUid: Int
        gridTiles: Map
        intGrid: Map
        entityInstances: Array<EntityInstance>
        autoTilesCache: Map
    }
    
    class EntityInstance {
        iid: String
        defUid: Int
        x: Int
        y: Int
        fieldInstances: Array<FieldInstance>
    }
```

Sources: [src/electron.renderer/data/inst/LayerInstance.hx:1-30](), [src/electron.renderer/data/def/LayerDef.hx:1-30]()

The data model follows a clear separation between definitions and instances:

- **Definitions** define types and properties (e.g., `LayerDef`, `EntityDef`)
- **Instances** represent actual objects in levels (e.g., `LayerInstance`, `EntityInstance`)

This distinction enables a template-based workflow that promotes reusability and consistency across levels.

## Tool System

The tool system handles user interactions with the editor canvas, enabling operations like tile placement, entity creation, and selection:

```mermaid
graph TD
    Editor --> Tools["Tool System"]
    
    Tools --> LayerTools["LayerTools"]
    Tools --> SelectionTool["SelectionTool"]
    Tools --> PanTool["PanView"]
    Tools --> WorldTool["WorldTool"]
    
    LayerTools --> IntGridTool["IntGridTool"]
    LayerTools --> TileTool["TileTool"]
    LayerTools --> EntityTool["EntityTool"]
    LayerTools --> DoNothing["DoNothing"]
    
    IntGridTool --> ToolPalette["Tool Palette"]
    TileTool --> ToolPalette
    EntityTool --> ToolPalette
    
    subgraph "User Interactions"
        ToolPalette --> MouseEvents["Mouse Events"]
        ToolPalette --> KeyboardEvents["Keyboard Events"]
    end
    
    MouseEvents --> EditActions["Edit Actions"]
    KeyboardEvents --> EditActions
    
    EditActions --> DataChanges["Changes to Data Model"]
```

Sources: [src/electron.renderer/page/Editor.hx:36-43](), [src/electron.renderer/page/Editor.hx:600-650]()

Tools are specialized for each layer type and provide features like:
- Drawing IntGrid values
- Placing and selecting tiles
- Creating and modifying entities
- Manipulating the world layout

## Auto-Layer Rules System

One of LDtk's most powerful features is the auto-layer system, which generates tiles automatically based on rules applied to IntGrid layers:

```mermaid
graph TD
    IntGrid["IntGrid Layer"] --> RuleMatcher["Rule Matcher"]
    AutoLayerRules["Auto-Layer Rules"] --> RuleMatcher
    TilesetDef["Tileset Definition"] --> TileGenerator["Tile Generator"]
    
    RuleMatcher --> TileGenerator
    TileGenerator --> AutoTiles["Generated Tiles"]
    
    subgraph "Rule Definition"
        PatternEditor["Pattern Editor"]
        TileSelection["Tile Selection"]
        RuleAssistant["Rule Assistant"]
        
        PatternEditor --> AutoLayerRules
        TileSelection --> AutoLayerRules
        RuleAssistant --> AutoLayerRules
    end
    
    AutoTiles --> Rendering["Layer Rendering"]
```

Sources: [src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx:1-40](), [src/electron.renderer/data/inst/LayerInstance.hx:50-56]()

The auto-layer system uses:
- Pattern-based rules that match configurations of IntGrid values
- Rule groups that can be enabled/disabled based on conditions
- A caching system for efficient rendering
- A rule assistant that simplifies the creation of common tile patterns

## JSON Export System

LDtk projects are saved as JSON files, with a well-defined schema to facilitate integration with game engines:

```mermaid
graph LR
    Project["Project Data"] --> ProjectSaver["ProjectSaver"]
    ProjectSaver --> JSONFile["LDtk JSON File (.ldtk)"]
    
    JSONFile --> GameEngine["Game Engine Integration"]
    
    subgraph "Export Options"
        FullJSON["Complete JSON"]
        SimplifiedJSON["Simplified JSON"]
        LevelJSONs["Separate Level JSONs"]
    end
    
    Project --> FullJSON
    Project --> SimplifiedJSON
    Project --> LevelJSONs
```

Sources: [src/electron.renderer/ui/ProjectSaver.hx](), [src/electron.renderer/data/inst/LayerInstance.hx:204-270]()

The JSON format includes:
- Complete project structure (worlds, levels, layers)
- Definitions of all entities, layers, tilesets, and enums
- Layer instances with IntGrid values, tiles, and entity positions
- Custom field values for levels and entities

## User Interface

The LDtk user interface is designed for efficiency and ease of use:

1. **Main Panel** - Contains buttons for accessing project, world, level, and definition settings
2. **Layer List** - Shows all layers in the current level with visibility toggles
3. **Tool Palette** - Displays options for the active tool (tile selection, IntGrid values, etc.)
4. **Canvas** - The main editing area showing the current level or world
5. **Panels** - Modal windows for editing definitions and settings

Sources: [app/assets/tpl/pages/editor.html:1-20](), [app/assets/tpl/editLayerDefs.html:1-20]()

The interface supports keyboard shortcuts, context menus, and drag-and-drop operations to streamline the level design workflow.

## Conclusion

LDtk provides a comprehensive set of tools for 2D level design, with a well-structured architecture that separates concerns between data, UI, and tools. The event-driven approach and clear separation between definitions and instances enable a flexible and powerful workflow.

For more detailed information about specific aspects of LDtk, refer to the following sections:
- [Architecture](#1.1) - Detailed technical architecture
- [Core Concepts](#2) - Projects, levels, layers, and entities
- [User Interface](#3) - UI components and interaction patterns
- [Data System](#4) - Project management and JSON format
- [Rendering System](#5) - How LDtk renders projects, worlds, and levels

---

