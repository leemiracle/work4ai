# Page: Overview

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

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- README.md
- app/assets/appIcon.png
- app/assets/css/app.min.css
- app/assets/css/app.scss
- app/assets/splash.html
- app/assets/tpl/editAllAutoLayerRules.html
- app/assets/tpl/editAppSettings.html
- app/assets/tpl/editLayerDefs.html
- app/assets/tpl/pages/editor.html
- app/assets/tpl/pages/home.html
- app/buildAssets/icon.ico
- art/palettes/colorblind-16-32x.png
- art/palettes/colorblind-16.hex
- docs/CHANGELOG.md
- main.hxml
- renderer.debug.hxml
- renderer.hxml
- src/electron.common/MacroTools.hx
- src/electron.common/Settings.hx
- src/electron.main/ElectronMain.hx
- src/electron.renderer/App.hx
- src/electron.renderer/EditorTypes.hx
- src/electron.renderer/data/DataTypes.hx
- src/electron.renderer/data/def/LayerDef.hx
- src/electron.renderer/data/inst/LayerInstance.hx
- src/electron.renderer/display/LevelRender.hx
- src/electron.renderer/misc/JsTools.hx
- src/electron.renderer/page/Editor.hx
- src/electron.renderer/page/Home.hx
- src/electron.renderer/page/Updating.hx
- src/electron.renderer/ui/CommandPalette.hx
- src/electron.renderer/ui/modal/ContextMenu.hx
- src/electron.renderer/ui/modal/DebugMenu.hx
- src/electron.renderer/ui/modal/dialog/EditAppSettings.hx
- src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx
- src/electron.renderer/ui/modal/panel/EditLayerDefs.hx

</details>



This document outlines the high-level architecture of LDtk (Level Designer Toolkit), explaining the main components and their interactions. For information about building the application from source, see [Build System](#1.2).

## Overall Architecture

LDtk follows the standard Electron architecture with separate main and renderer processes. It's primarily written in Haxe, which compiles to JavaScript for Electron.

```mermaid
graph TD
    subgraph "Electron Application"
        Main["Main Process<br>(ElectronMain.hx)"] <--> IPC["IPC Communication"]
        IPC <--> Renderer["Renderer Process<br>(App.hx)"]
        
        Renderer --> Pages["Pages"]
        Pages --> Editor["Editor<br>(Editor.hx)"]
        Pages --> Home["Home<br>(Home.hx)"]
        Pages --> CrashReport["CrashReport<br>(CrashReport.hx)"]
        
        Settings["Settings.hx"] --> Main
        Settings --> Renderer
    end
```

Sources: [src/electron.main/ElectronMain.hx](), [src/electron.renderer/App.hx](), [src/electron.renderer/page/Editor.hx](), [src/electron.renderer/page/Home.hx](), [src/electron.common/Settings.hx]()

## Main Process

The main process (`ElectronMain.hx`) is responsible for:
- Creating and managing the application window
- Handling system-level events
- Communicating with the renderer process via IPC (Inter-Process Communication)
- Managing application lifecycle events

```mermaid
graph TD
    subgraph "Main Process"
        ElectronMain["ElectronMain.hx"] --> CreateWindow["Create Browser Window"]
        ElectronMain --> SetupIPC["Setup IPC Handlers"]
        ElectronMain --> LoadSettings["Load Settings"]
        ElectronMain --> HandleAppEvents["Handle App Events"]
    end
    
    SetupIPC --> IPC["IPC to Renderer"]
```

Sources: [src/electron.main/ElectronMain.hx]()

## Renderer Process

The renderer process contains the actual editor interface and is organized as follows:

```mermaid
graph TD
    subgraph "Renderer Process"
        App["App.hx"] --> Boot["Boot.ME.s2d (Heaps Stage)"]
        App --> LoadPages["Load Pages"]
        App --> RegisterEvents["Register Events"]
        App --> HandleInput["Handle Input"]
        
        LoadPages --> EditorPage["Editor.hx"]
        LoadPages --> HomePage["Home.hx"]
        LoadPages --> CrashPage["CrashReport.hx"]
    end
```

Sources: [src/electron.renderer/App.hx]()

The `App` class is the main entry point for the renderer process. It:
- Initializes the application UI
- Manages page transitions
- Handles global events and keyboard input
- Manages settings and clipboard
- Tracks updates and application state

## Editor Structure

The `Editor` class represents the main editing interface and is the primary component users interact with:

```mermaid
graph TD
    subgraph "Editor (Editor.hx)"
        Editor["Editor"] --> GlobalEvents["GlobalEventDispatcher (ge)"]
        Editor --> Project["Project Reference"]
        Editor --> CurrentData["Current World/Level/Layer"]
        Editor --> Camera["Camera"]
        Editor --> RenderingSystem["Rendering System"]
        Editor --> ToolSystem["Tool System"]
        
        RenderingSystem --> WorldRender["WorldRender"]
        RenderingSystem --> LevelRender["LevelRender"]
        
        ToolSystem --> WorldTool["WorldTool"]
        ToolSystem --> PanTool["PanView Tool"]
        ToolSystem --> SelectionTool["SelectionTool"]
        ToolSystem --> LayerTools["Layer-specific Tools"]
    end
```

Sources: [src/electron.renderer/page/Editor.hx]()

Key components of the Editor:
- `GlobalEventDispatcher` (`ge`): Manages communication between components
- Project reference: The current project being edited
- Current world/level/layer references: Track what's currently being edited
- Camera: Manages viewport position and zoom
- WorldRender/LevelRender: Handle rendering of worlds and levels
- Tool system: Various tools for editing different aspects of the project

## Data Model

The data model represents the structure of a LDtk project:

```mermaid
graph TD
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
```

Sources: [src/electron.renderer/data/def/LayerDef.hx](), [src/electron.renderer/data/inst/LayerInstance.hx](), [src/electron.renderer/data/DataTypes.hx]()

The data model hierarchy:
- `Project`: Contains all project data (worlds, definitions)
- `Definitions`: Reusable definitions for layers, entities, etc.
- `World`: Collection of levels (supports multi-worlds since v1.3.0)
- `Level`: Individual game level containing layers
- `LayerInstance`: Actual content of a layer in a specific level
- `EntityInstance`: Entity placed in a layer

## Event System

Communication between components is primarily done through a global event system:

```mermaid
graph TD
    subgraph "Event System"
        Editor["Editor"] --> GlobalEventDispatcher["GlobalEventDispatcher (EditorTypes.hx)"]
        
        Tools["Tools"] --"1. Emit events"--> GlobalEventDispatcher
        UIComponents["UI Components"] --"1. Emit events"--> GlobalEventDispatcher
        
        GlobalEventDispatcher --"2. Notify listeners"--> Renderer["Rendering System"]
        GlobalEventDispatcher --"2. Notify listeners"--> UIUpdates["UI Updates"]
        GlobalEventDispatcher --"2. Notify listeners"--> DataUpdates["Data Model Updates"]
    end
```

Sources: [src/electron.renderer/EditorTypes.hx](), [src/electron.renderer/page/Editor.hx]()

The event system defined in `EditorTypes.hx` includes events for:
- Project selection and modifications
- Level selection and modifications
- Layer changes
- Entity changes
- Tool state changes
- UI updates

## Rendering System

The rendering system is responsible for displaying the project:

```mermaid
graph TD
    subgraph "Rendering System"
        Editor["Editor"] --> Camera["Camera"]
        Editor --> WorldRender["WorldRender"]
        Editor --> LevelRender["LevelRender"]
        
        LevelRender --> LayerRenders["Layer Renders"]
        
        GlobalEvents["GlobalEventDispatcher"] --"Invalidation events"--> WorldRender
        GlobalEvents --"Invalidation events"--> LevelRender
    end
```

Sources: [src/electron.renderer/display/LevelRender.hx](), [src/electron.renderer/page/Editor.hx]()

Key aspects of the rendering system:
- `Camera`: Manages viewport position, zoom, and transformations
- `WorldRender`: Renders the world view (all levels)
- `LevelRender`: Renders the current level with all its layers
- Each component listens for relevant events and updates its rendering accordingly

## Tool System

The tool system handles user interaction for editing:

```mermaid
graph TD
    subgraph "Tool System"
        Editor["Editor"] --> Tools["Tool Management"]
        
        Tools --> WorldTool["WorldTool"]
        Tools --> SelectionTool["SelectionTool"]
        Tools --> PanTool["PanView Tool"]
        Tools --> LayerTools["Layer-specific Tools"]
        
        LayerTools --> EntityTool["Entity Tool"]
        LayerTools --> TileTool["Tile Tool"]
        LayerTools --> IntGridTool["IntGrid Tool"]
        
        UserInput["User Input"] --> Tools
        Tools --"Emit events"--> GlobalEvents["GlobalEventDispatcher"]
    end
```

Sources: [src/electron.renderer/page/Editor.hx]()

The tool system:
- Interprets user input (mouse/keyboard)
- Modifies the data model based on user actions
- Emits events to update the UI and rendering
- Provides specialized tools for different layer types

## UI Components

The UI system manages panels, dialogs, and forms:

```mermaid
graph TD
    subgraph "UI System"
        App["App"] --> Modal["Modal System"]
        
        Modal --> Panel["Panel Base Class"]
        Modal --> Dialog["Dialog Base Class"]
        
        Panel --> EditLayerPanel["Edit Layer Definitions"]
        Panel --> EditEntityPanel["Edit Entity Definitions"]
        Panel --> EditRulesPanel["Edit Auto Layer Rules"]
        
        Dialog --> MessageDialog["Message Dialog"]
        Dialog --> InputDialog["Input Dialog"]
        Dialog --> SettingsDialog["Edit App Settings"]
    end
```

Sources: [src/electron.renderer/ui/modal/panel/EditLayerDefs.hx](), [src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx](), [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx](), [src/electron.renderer/ui/modal/ContextMenu.hx]()

UI components include:
- Modal windows for dialogs and panels
- Specialized panels for editing different aspects of the project
- Forms for editing properties
- Context menus for quick actions

## Command System and Navigation

LDtk provides a command system and keyboard shortcuts for navigation:

```mermaid
graph TD
    subgraph "Command System"
        App["App"] --> KeyBindings["Key Bindings"]
        App --> CommandPalette["Command Palette"]
        
        UserInput["Keyboard Input"] --> AppCommands["App Commands"]
        AppCommands --> ExecuteCommand["Execute Command"]
        
        CommandPalette --> AppCommands
    end
```

Sources: [src/electron.renderer/ui/CommandPalette.hx](), [src/electron.renderer/App.hx]()

The command system:
- Maps keyboard shortcuts to application commands
- Provides a command palette for quick access to functions
- Handles navigation between different parts of the interface

## File System Integration

LDtk interacts with the file system for project management:

```mermaid
graph TD
    subgraph "File System"
        Project["Project"] --> ProjectSaver["Project Saver"]
        Project --> ProjectLoader["Project Loader"]
        
        ProjectSaver --> JSONFile["JSON File (.ldtk)"]
        ProjectLoader --> JSONFile
        
        Project --> ExternalResources["External Resources"]
        ExternalResources --> Tilesets["Tileset Images"]
        ExternalResources --> EnumDefinitions["External Enum Files"]
    end
```

Sources: [src/electron.renderer/misc/JsTools.hx]()

File system integration handles:
- Loading and saving project files (in JSON format)
- Managing external resources like tilesets
- Handling backups and versioning
- Importing from and exporting to various formats

## Communication Flow

The overall flow of communication in LDtk can be summarized as:

1. User interacts with the editor using tools
2. Tools modify the data model (project, levels, etc.)
3. Changes trigger events through the GlobalEventDispatcher
4. Components listening to these events update their state and display
5. The renderer updates to show the changes

This event-driven architecture allows for a clean separation of concerns while maintaining reactivity throughout the application.

Sources: [src/electron.renderer/page/Editor.hx](), [src/electron.renderer/EditorTypes.hx]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/package-macos.yml
- .github/workflows/package-raspberry.yml
- .github/workflows/package-ubuntu-dev.yml
- .github/workflows/package-ubuntu.yml
- .github/workflows/test-windows.yml
- .gitignore
- .vscode/commandbar.json
- .vscode/launch.json
- .vscode/tasks.json
- README.md
- art/palettes/colorblind-16-32x.png
- art/palettes/colorblind-16.hex
- main.hxml
- renderer.debug.hxml
- renderer.hxml
- setup.hxml
- src/electron.common/MacroTools.hx

</details>



This document describes the build system used for compiling, testing, and packaging LDtk from source code. The build system uses Haxe and NPM to compile the source code into an Electron application that runs on Windows, macOS, and Linux.

## Requirements

To build LDtk from source, you need the following:

| Requirement | Description |
|-------------|-------------|
| [Haxe compiler](https://haxe.org) | An up-to-date and working Haxe install (version 4.3.3 or later recommended) |
| [NPM](https://nodejs.org/en/download/) | Package manager for JavaScript, bundled with NodeJS (version 14 or later recommended) |

Sources: [README.md:19-21]()

## Build Process Overview

LDtk is an Electron application with two main components that need to be compiled separately:

```mermaid
flowchart TD
    subgraph "Build Process"
        direction TB
        haxeSource["Haxe Source Code"] --> mainCompile["Main Process Compilation"]
        haxeSource --> renderCompile["Renderer Process Compilation"]
        
        mainCompile --> mainJS["app/assets/main.js"]
        renderCompile --> rendererJS["app/assets/js/renderer.js"]
        
        mainJS --> electron["Electron Application"]
        rendererJS --> electron
    end
```

Sources: [README.md:38-52](), [main.hxml](), [renderer.hxml]()

## Dependency Setup

Before building, you must set up the required dependencies:

1. Clone the repository and navigate to the root directory
2. Install required Haxe libraries:
   ```
   haxe setup.hxml
   ```
3. Install Electron and other NPM dependencies:
   ```
   cd app
   npm i
   ```

The `setup.hxml` file installs the following Haxe libraries:

```mermaid
flowchart LR
    subgraph "Haxe Dependencies"
        direction TB
        setup["setup.hxml"] --> ase["ase"]
        setup --> uuid["uuid"]
        setup --> format["format"]
        setup --> castle["castle"]
        setup --> heaps["heaps"]
        setup --> hxnodejs["hxnodejs"]
        setup --> electron["electron"]
        setup --> heapsAseprite["heaps-aseprite"]
        setup --> deepnightLibs["deepnightLibs"]
        setup --> ldtkHaxeApi["ldtk-haxe-api"]
    end
```

Sources: [README.md:24-34](), [setup.hxml]()

## Compilation Process

The compilation process involves building both the main and renderer processes:

### Main Process

The main process is the Electron backend that handles system-level operations:

```bash
# For debug build
haxe main.debug.hxml

# For release build
haxe main.hxml
```

This creates `app/assets/main.js`.

### Renderer Process

The renderer process contains the UI and editor functionality:

```bash
# For debug build
haxe renderer.debug.hxml

# For release build
haxe renderer.hxml
```

This creates `app/assets/js/renderer.js`.

The HXML files specify the compilation options:

| HXML File | Purpose | Output |
|-----------|---------|--------|
| main.hxml | Compiles the main Electron process | app/assets/main.js |
| main.debug.hxml | Debug version of main process | app/assets/main.js |
| renderer.hxml | Compiles the renderer process | app/assets/js/renderer.js |
| renderer.debug.hxml | Debug version of renderer process | app/assets/js/renderer.js |

Sources: [README.md:38-52](), [main.hxml](), [renderer.hxml](), [renderer.debug.hxml]()

## Running the Application

After compilation, you can run the application using:

```bash
cd app
npm run start
```

Sources: [README.md:68-73]()

## Build Configuration Files

The build process uses several configuration files:

```mermaid
graph TD
    subgraph "Build Configuration Files"
        direction TB
        main["main.hxml"] --> mainConfig["Main Process Config"]
        mainDebug["main.debug.hxml"] --> mainConfig
        
        renderer["renderer.hxml"] --> rendererConfig["Renderer Process Config"]
        rendererDebug["renderer.debug.hxml"] --> rendererConfig
        
        setup["setup.hxml"] --> dependencies["Dependencies Setup"]
        
        vscodeConfig["VSCode Config Files"] --> tasks[".vscode/tasks.json"]
        vscodeConfig --> launch[".vscode/launch.json"]
        vscodeConfig --> commandbar[".vscode/commandbar.json"]
    end
```

Sources: [main.hxml](), [renderer.hxml](), [renderer.debug.hxml](), [setup.hxml](), [.vscode/tasks.json](), [.vscode/launch.json](), [.vscode/commandbar.json]()

## Packaging for Distribution

LDtk can be packaged for different platforms:

### Windows

```bash
cd app
npm run pack-win
```

### macOS

```bash
cd app
npm run pack-macos
```

### Linux

```bash
cd app
npm run pack-linux-x86  # For x86 architecture
npm run pack-linux-arm64  # For ARM64 architecture (Raspberry Pi)
```

Sources: [.vscode/commandbar.json:42-48](), [.github/workflows/package-ubuntu.yml](), [.github/workflows/package-macos.yml](), [.github/workflows/package-raspberry.yml]()

## Continuous Integration

LDtk uses GitHub Actions for continuous integration and automated builds:

```mermaid
flowchart TD
    subgraph "GitHub Actions CI/CD"
        direction TB
        push["Git Push/PR"] --> branchCheck["Branch Check"]
        
        branchCheck --> master["Master Branch"]
        branchCheck --> dev["Dev Branch"]
        
        master --> testWindows["Test on Windows"]
        dev --> testWindows
        
        master --> packageUbuntu["Package for Ubuntu"]
        master --> packageMacOS["Package for macOS"]
        master --> packageRaspberry["Package for Raspberry Pi"]
        
        dev --> packageUbuntuDev["Package for Ubuntu (Dev)"]
        
        testWindows --> artifacts["Upload Artifacts"]
        packageUbuntu --> artifacts
        packageMacOS --> artifacts
        packageRaspberry --> artifacts
        packageUbuntuDev --> artifacts
    end
```

The main workflow files include:

| Workflow File | Purpose |
|---------------|---------|
| test-windows.yml | Tests the build on Windows |
| package-ubuntu.yml | Packages for Ubuntu |
| package-macos.yml | Packages for macOS |
| package-raspberry.yml | Packages for Raspberry Pi |
| package-ubuntu-dev.yml | Packages dev versions for Ubuntu |

Sources: [.github/workflows/test-windows.yml](), [.github/workflows/package-ubuntu.yml](), [.github/workflows/package-macos.yml](), [.github/workflows/package-raspberry.yml](), [.github/workflows/package-ubuntu-dev.yml]()

## Development Environment

VSCode is the recommended development environment for LDtk with several predefined tasks:

### VSCode Tasks

| Task | Description |
|------|-------------|
| Electron Renderer debug | Builds the renderer in debug mode |
| Electron Renderer release | Builds the renderer in release mode |
| Electron Main debug | Builds the main process in debug mode |
| Electron Main release | Builds the main process in release mode |

### Debug Configuration

The VSCode debug configuration allows debugging the renderer process through Chrome DevTools.

Sources: [.vscode/tasks.json](), [.vscode/launch.json](), [.vscode/commandbar.json]()

## Version Management

The build system includes tools for version management:

```mermaid
flowchart LR
    subgraph "Version Management"
        direction TB
        packageJson["app/package.json"] --> macroTools["MacroTools.hx"]
        macroTools --> getAppVersion["getAppVersion()"]
        macroTools --> dumpBuildVersion["dumpBuildVersionToFile()"]
        macroTools --> buildReleaseNotes["buildLatestReleaseNotes()"]
        
        getAppVersion --> rendererBuild["Renderer Build"]
        dumpBuildVersion --> lastBuildVersion["lastBuildVersion.txt"]
        buildReleaseNotes --> releaseNotes["app/buildAssets/release-notes.md"]
    end
```

The `MacroTools.hx` file provides macros for:
- Getting the app version from `package.json`
- Dumping the build version to a file
- Building release notes from the changelog

Sources: [src/electron.common/MacroTools.hx]()

## Summary

The LDtk build system uses Haxe and NPM to compile source code into an Electron application. The process involves building two main components: the main process and the renderer process. The system supports debug and release builds, as well as packaging for multiple platforms through a combination of NPM scripts and GitHub Actions workflows.

---

# Page: Core Concepts

# Core Concepts

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/editProject.html
- app/assets/tpl/entityInstanceEditor.html
- app/assets/tpl/levelInstanceForm.html
- app/assets/tpl/worldPanel.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- src/electron.renderer/Const.hx
- src/electron.renderer/GenericLevelElementGroup.hx
- src/electron.renderer/Tool.hx
- src/electron.renderer/WorldTool.hx
- src/electron.renderer/data/Level.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/display/Rulers.hx
- src/electron.renderer/display/WorldRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/tool/ResizeTool.hx
- src/electron.renderer/tool/SelectionTool.hx
- src/electron.renderer/tool/lt/EntityTool.hx
- src/electron.renderer/tool/lt/IntGridTool.hx
- src/electron.renderer/tool/lt/TileTool.hx
- src/electron.renderer/ui/Cursor.hx
- src/electron.renderer/ui/EntityInstanceEditor.hx
- src/electron.renderer/ui/LevelInstanceForm.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx

</details>



This document explains the fundamental data structures and organizational principles in LDtk. Understanding these core concepts is essential for effectively using the level editor and correctly interpreting the exported data in your game. For information about the editor interface, see [User Interface](#3), and for details about implementing specific features, refer to their respective documentation pages.

## Project Structure

Title: LDtk Project Structure

```mermaid
graph TD
    Project["Project"] --> Defs["Definitions"]
    Project --> Worlds["Worlds[]"]
    
    Defs --> LayerDefs["LayerDef[]"]
    Defs --> EntityDefs["EntityDef[]"]
    Defs --> TilesetDefs["TilesetDef[]"]
    Defs --> EnumDefs["EnumDef[]"]
    
    Worlds --> Levels["Level[]"]
    Levels --> LayerInsts["LayerInstance[]"]
    
    LayerInsts --> EntityInsts["EntityInstance[]"]
    LayerInsts --> GridTiles["GridTile[]"]
    LayerInsts --> IntGridValues["IntGrid values"]
    
    EntityInsts --> FieldInsts["FieldInstance[]"]
```

Sources: [src/electron.renderer/data/Project.hx:3-163](), [src/electron.renderer/data/Project.hx:629-700]()

In LDtk, the **Project** is the root container for all your level design data. It corresponds to a `.ldtk` file (or a main file plus external level files if using the external levels option). A Project contains:

- **Definitions**: Templates that define the properties of various elements (entities, layers, tilesets, enums)
- **Worlds**: Collections of levels with specific organizational layouts
- **Project settings**: Global settings like grid size, background colors, and identifier style

The project structure follows a definition/instance pattern, where definitions (templates) in the project are instantiated in actual levels. This separation allows for consistent reuse of elements across multiple levels.

## Worlds

Title: World Layouts and Organization

```mermaid
graph TD
    subgraph "WorldLayoutTypes"
        Free["Free\nLevels positioned anywhere"]
        GridVania["GridVania\nGrid-based organization"]
        LinearH["LinearHorizontal\nHorizontal sequence"]
        LinearV["LinearVertical\nVertical sequence"]
    end
    
    World["World"] --> Layout["worldLayout property"]
    Layout --> Free
    Layout --> GridVania
    Layout --> LinearH
    Layout --> LinearV
    
    World --> Levels["levels[]"]
    World --> worldGridWidth
    World --> worldGridHeight
```

Sources: [src/electron.renderer/WorldTool.hx:1-172](), [src/electron.renderer/ui/modal/panel/WorldPanel.hx:1-47]()

Worlds are collections of levels. An LDtk project can contain multiple worlds if the `MultiWorlds` flag is enabled. Each world has a layout that determines how levels are positioned:

1. **Free**: Levels can be placed anywhere in 2D space
2. **GridVania**: Levels are organized on a grid, ideal for metroidvania-style games
3. **Linear**: Levels are arranged in a horizontal or vertical sequence

Worlds can also have multiple depth layers through the `worldDepth` property, allowing levels to be positioned in "front" or "behind" other levels, creating a 3D-like organization. This is particularly useful for complex world maps with overlapping areas.

## Levels

Title: Level Structure and Properties

```mermaid
classDiagram
    class Level {
        +uid: Int
        +iid: String
        +identifier: String
        +worldX: Int
        +worldY: Int
        +worldDepth: Int
        +pxWid: Int
        +pxHei: Int
        +layerInstances: LayerInstance[]
        +fieldInstances: Map~Int, FieldInstance~
        +bgRelPath: String
        +getBgColor(): UInt
        +getNeighbours(): Level[]
    }
    
    Level --> "1..*" LayerInstance: "contains"
    Level --> "0..*" FieldInstance: "has properties"
```

Sources: [src/electron.renderer/data/Level.hx:3-50](), [src/electron.renderer/data/Level.hx:84-143]()

Levels represent individual screens or areas in your game. Each level has:

- **Position**: Where the level is placed in the world (`worldX`, `worldY`, `worldDepth`)
- **Dimensions**: The width and height in pixels (`pxWid`, `pxHei`)
- **Background**: Can be a color or an image (`bgColor`, `bgRelPath`)
- **Custom fields**: User-defined properties specific to this level
- **Layer instances**: The actual content of the level, organized in layers

Levels can have relationships with other levels in the world. The `getNeighbours()` method identifies adjacent or overlapping levels automatically, which is useful for determining level transitions in your game.

## Layers

Title: Layer Types in LDtk

```mermaid
graph TD
    subgraph "LayerTypes"
        IntGrid["IntGrid\nGrid with integer values"]
        Tiles["Tiles\nManual tile placement"]
        Entities["Entities\nGame objects"]
        Auto["AutoLayer\nRule-based tiles"]
    end
    
    LayerDef["LayerDef"] --> Type["type property"]
    Type --> IntGrid
    Type --> Tiles
    Type --> Entities
    Type --> Auto
    
    Level --> LayerInst["LayerInstance"]
    LayerInst -.-> LayerDef: "references"
```

Sources: [src/electron.renderer/display/LayerRender.hx:1-81](), [src/electron.renderer/display/WorldRender.hx:783-961]()

Layers are stacked components within levels, each serving a specific purpose:

1. **IntGrid**: A grid where each cell can have an integer value (often used for collision or other game logic)
2. **Tiles**: Contains manually placed tile graphics from a tileset
3. **Entities**: Contains entity instances (game objects)
4. **AutoLayer**: Automatically generates tiles based on rules applied to an IntGrid

Each layer has properties like:
- **Grid size**: The size of cells in the layer (can differ between layers)
- **Offset**: Pixel offset for the entire layer (useful for parallax effects)
- **Opacity**: Visual transparency in the editor
- **Rendering order**: Determined by the layer stack (bottom to top)

Layers with smaller grid sizes allow for more detailed placement, while layers with larger grid sizes are useful for broad structural elements.

## Entities

Title: Entity System Structure

```mermaid
classDiagram
    class EntityDef {
        +uid: Int
        +identifier: String
        +width: Int
        +height: Int
        +color: Int
        +fieldDefs: FieldDef[]
        +pivotX: Float
        +pivotY: Float
    }
    
    class EntityInstance {
        +iid: String
        +defUid: Int
        +x: Int
        +y: Int
        +width: Int
        +height: Int
        +fieldInstances: FieldInstance[]
    }
    
    class FieldDef {
        +uid: Int
        +identifier: String
        +type: FieldType
        +defaultValue: Dynamic
    }
    
    class FieldInstance {
        +defUid: Int
        +values: Dynamic[]
    }
    
    EntityDef --> "0..*" FieldDef: "defines fields"
    EntityInstance ..> "1" EntityDef: "based on"
    EntityInstance --> "0..*" FieldInstance: "has values"
    FieldInstance ..> "1" FieldDef: "references"
```

Sources: [src/electron.renderer/tool/lt/EntityTool.hx:1-24](), [src/electron.renderer/ui/EntityInstanceEditor.hx:1-5](), [app/extraFiles/samples/Entities.ldtk:16-54]()

Entities represent game objects like players, enemies, items, or interactive elements:

1. **EntityDef**: A template that defines an entity type
   - Contains field definitions (`fieldDefs`)
   - Sets default size, color, and pivot point

2. **EntityInstance**: An actual placement of an entity in a level
   - References its definition (`defUid`)
   - Has position (`x`, `y`) and potentially custom size
   - Contains field values (`fieldInstances`)

3. **Fields**: Custom properties with various types
   - Can be integers, floats, strings, enums, colors, points, etc.
   - Support for arrays of values
   - Can reference other entities (creating relationships)

Entities are placed on Entity layers and can be selected, moved, and edited in the level editor. The pivot point determines the origin for positioning and rotation.

## Auto-Layers and Rules

Title: Auto-Layer Rule System

```mermaid
graph TD
    IntGridLayer["IntGrid Layer\nLogical values"] --> RuleGroups["Rule Groups\nSets of related rules"]
    RuleGroups --> Rules["Rules\nPattern matching"]
    Rules --> Pattern["Pattern\nGrid matching condition"]
    Rules --> TileOutput["Tile Output\nVisual result"]
    
    TilesetDef["Tileset Definition"] --> TileOutput
    
    Rules --> AutoLayerTiles["Auto-generated tiles"]
```

Sources: [app/extraFiles/samples/AutoLayers_1_basic.ldtk:1-13](), [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:1-19]()

Auto-layers are a powerful feature that automatically generates tile visuals based on IntGrid values:

1. You define an **IntGrid** with values representing logical elements (walls, water, etc.)
2. You create **rules** that match specific patterns in the IntGrid
3. When a pattern matches, the rule places tiles from the associated tileset

This system separates logical structure from visual representation, enabling:
- Quick iteration on level designs
- Consistent visual styles across levels
- Complex visual details from simple logical layouts
- Reusable rule sets across multiple projects

Auto-layer rules can use pattern matching, randomization, and even perlin noise to create varied, organic-looking results from simple grid inputs.

## Fields System

Title: Field System and Types

```mermaid
graph TD
    subgraph "FieldLocation"
        LevelFields["Level Custom Fields"]
        EntityFields["Entity Custom Fields"]
    end
    
    subgraph "FieldTypes"
        Integer["Int"]
        Float["Float"]
        Boolean["Bool"]
        String["String"]
        Text["Multilines"]
        Color["Color"]
        Enum["Enum"]
        Point["Point"]
        Points["Points/Path"]
        EntityRef["Entity Reference"]
        Tile["Tile"]
    end
    
    FieldDef["FieldDef\nField definition"] --> FieldLocation["Field location"]
    FieldLocation --> LevelFields
    FieldLocation --> EntityFields
    
    FieldDef --> FieldType["Field type"]
    FieldType --> Integer
    FieldType --> Float
    FieldType --> Boolean
    FieldType --> String
    FieldType --> Text
    FieldType --> Color
    FieldType --> Enum
    FieldType --> Point
    FieldType --> Points
    FieldType --> EntityRef
    FieldType --> Tile
```

Sources: [src/electron.renderer/data/Level.hx:742-793](), [app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk:1-32]()

The field system provides customizable properties for both levels and entities:

1. **Level fields**: Custom properties attached to entire levels
2. **Entity fields**: Custom properties for entity instances
3. **Field types**: Various data types including:
   - Basic types (Int, Float, Bool, String)
   - Complex types (Color, Point, Path)
   - Reference types (Enum, Entity reference)
   - Visual types (Tile)

Fields can be:
- Required or optional
- Single values or arrays
- Displayed in various ways in the editor
- Exported to your game to control behaviors and properties

This flexible system allows you to attach any needed data to your levels and entities, making LDtk adaptable to almost any game's requirements.

## Project Settings and Export Options

Title: Project Settings and Export Options

```mermaid
graph TD
    Project["Project"] --> Settings["Project Settings"]
    Project --> ExportOptions["Export Options"]
    
    Settings --> GridSize["defaultGridSize"]
    Settings --> BgColor["bgColor"]
    Settings --> EntitySize["defaultEntityWidth/Height"]
    Settings --> Identifiers["identifierStyle"]
    
    ExportOptions --> JsonExport["JSON Export"]
    ExportOptions --> ImageExport["imageExportMode"]
    ExportOptions --> TiledExport["exportTiled"]
    ExportOptions --> Simplified["simplifiedExport"]
    
    JsonExport --> EmbeddedLevels["Embedded Levels"]
    JsonExport --> ExternalLevels["externalLevels"]
```

Sources: [src/electron.renderer/ui/modal/panel/EditProject.hx:1-53](), [src/electron.renderer/ui/ProjectSaver.hx:1-52](), [app/assets/tpl/editProject.html:1-245]()

LDtk offers various project-wide settings and export options:

1. **Visual settings**:
   - Default grid size (`defaultGridSize`)
   - Background colors (`bgColor`, `defaultLevelBgColor`)
   - Default entity dimensions

2. **Identifier style**:
   - Controls naming conventions (Capitalize, Uppercase, Lowercase, Free)
   - Affects all identifiers in the project

3. **Export options**:
   - JSON format (minified or pretty-printed)
   - External level files (`externalLevels`)
   - PNG image export (`imageExportMode`)
   - Tiled TMX export (`exportTiled`)
   - Simplified format (`simplifiedExport`)

4. **Backup settings**:
   - Automatic backups on save
   - Backup limitations and locations

These settings can be configured through the Project Settings panel and significantly impact how your project data is structured and exported.

## Data ID System and References

Title: Identifier Types and References

```mermaid
graph TD
    subgraph "IdentifierTypes"
        Uid["uid: Int\nInternal numeric ID"]
        Iid["iid: String\nUnique instance UUID"]
        Identifier["identifier: String\nHuman-readable name"]
    end
    
    Definition["Definitions\n(Defs)"] --> Uid
    Definition --> Identifier
    
    Instance["Instances\n(Actual elements)"] --> Iid
    Instance --> Identifier
    Instance --> DefRef["defUid\nReference to definition"]
    
    EntityRef["Entity Reference Field"] --> TargetIid["Target entity iid"]
```

Sources: [src/electron.renderer/data/Project.hx:480-536](), [src/electron.renderer/data/Level.hx:383-386]()

LDtk uses a comprehensive ID system to maintain references between elements:

1. **uid**: Numeric identifier for definitions (internal)
   - Used in references between definitions and instances

2. **iid**: String-based UUID for instances
   - Globally unique across the entire project
   - Used for entity references and level references
   - Stable across project modifications

3. **identifier**: Human-readable name
   - Used in code generation and game implementation
   - Must be unique within its scope
   - Follows the project's `identifierStyle` setting

This system allows for:
- Stable references even when reorganizing levels
- Human-readable names in exported data
- References between entities (like a button referencing a door)
- References between levels (for level-to-level relationships)

The project maintains internal caches (`entityIidsCache` and `reverseIidRefsCache`) to efficiently track and resolve these references.

## Conclusion

These core concepts form the foundation of LDtk's architecture. Understanding this hierarchy and the relationships between elements is essential for effectively designing levels and integrating LDtk with your game engine.

The separation between definitions and instances, the layered approach to level design, and the flexible field system all contribute to making LDtk a powerful tool for 2D level design across a wide range of game types and styles.

For more information on specific features, refer to the detailed documentation pages for [Layers](#2.3), [Entities](#2.4), [Fields](#2.5), [Tilesets](#2.6), and [Auto-Layers](#2.7).

---

# Page: Projects

# Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/assets/tpl/editProject.html
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/version.txt
- src/docGenerator/DocGenerator.hx
- src/electron.renderer/Const.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx

</details>



In LDtk, a project is the top-level container for all game level data. Projects manage the organizational structure, settings, definitions, and relationships between worlds, levels, layers, and entities. This document explains the core concepts of projects, how they're structured, and how they're saved and loaded.

For information about working with worlds and levels within a project, see [Worlds and Levels](#2.2).

## Project Structure

A project in LDtk consists of several key components:

1. **Worlds** - Containers for levels with specific layout rules
2. **Definitions** - Reusable definitions for entities, layers, tilesets, and enums
3. **Settings** - Configuration options for the project, including defaults and export options
4. **Metadata** - Identifiers, version information, and other project metadata

```mermaid
graph TD
    Project["Project"] --> Worlds["Worlds"]
    Project --> Definitions["Definitions"]
    Project --> Settings["Settings"]
    
    Worlds --> Levels["Levels"]
    Levels --> LayerInstances["Layer Instances"]
    LayerInstances --> EntityInstances["Entity Instances"]
    LayerInstances --> Tiles["Tiles"]
    
    Definitions --> EntityDefs["Entity Definitions"]
    Definitions --> LayerDefs["Layer Definitions"]
    Definitions --> TilesetDefs["Tileset Definitions"]
    Definitions --> EnumDefs["Enum Definitions"]
    
    Settings --> Colors["Colors"]
    Settings --> GridSize["Grid Size"]
    Settings --> ExportOptions["Export Options"]
```

Sources: [src/electron.renderer/data/Project.hx:1-99](). This diagram reflects the core structure maintained by the `Project` class, which contains worlds, definitions, and various settings.

## Project Identification

Each project has two types of identifiers:

1. **File Path (`filePath`)** - The location of the project file on disk
2. **Instance ID (`iid`)** - A unique UUID for the project, generated using V1 UUIDs

Projects also maintain version information:
- `jsonVersion` - The format version of the project file
- `appBuildId` - The build ID of LDtk that last saved the project

```
Project identity example:
- filePath: /path/to/MyGame.ldtk
- iid: 123e4567-e89b-12d3-a456-426614174000
- jsonVersion: "1.5.3"
```

Sources: [src/electron.renderer/data/Project.hx:12-18](), [src/electron.renderer/data/Project.hx:218-226]()

## Project Settings

LDtk projects have a wide range of configurable settings that affect editor behavior and export results:

### Basic Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `defaultGridSize` | Default grid size in pixels for new layers | 16 |
| `defaultLevelWidth` | Default width for new levels | 256 |
| `defaultLevelHeight` | Default height for new levels | 256 |
| `bgColor` | Project background color | #40465B |
| `defaultLevelBgColor` | Default level background color | #696a79 |
| `defaultEntityWidth` | Default width for new entities | 16 |
| `defaultEntityHeight` | Default height for new entities | 16 |
| `defaultPivotX` | Default X pivot (0-1) for new entities | 0 |
| `defaultPivotY` | Default Y pivot (0-1) for new entities | 0 |
| `levelNamePattern` | Pattern for new level names | "Level_%idx" |

Sources: [src/electron.renderer/data/Project.hx:4-9](), [src/electron.renderer/data/Project.hx:23-31](), [app/assets/tpl/editProject.html:185-223]()

### Export Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `externalLevels` | Store levels as separate .ldtkl files | false |
| `minifyJson` | Minify JSON output (remove whitespace) | false |
| `exportTiled` | Export levels as Tiled TMX files | false |
| `simplifiedExport` | Generate simplified JSON format alongside normal format | false |
| `imageExportMode` | Mode for PNG exports (None, OneImagePerLayer, OneImagePerLevel, LayersAndLevels) | None |
| `exportLevelBg` | Include level backgrounds in PNG exports | true |
| `pngFilePattern` | Naming pattern for PNG exports | varies by mode |

Sources: [src/electron.renderer/data/Project.hx:32-39](), [app/assets/tpl/editProject.html:14-82]()

### Advanced Settings

| Setting | Description | Default |
|---------|-------------|---------|
| `identifierStyle` | Naming convention for identifiers (Capitalize, Uppercase, Lowercase, Free) | Capitalize |
| `backupOnSave` | Create backups when saving | false |
| `backupLimit` | Maximum number of backups to keep | 10 |
| `flags` | Advanced feature flags (MultiWorlds, UseMultilinesType, etc.) | empty |
| `customCommands` | User-defined commands to run at specific times | empty |

Sources: [src/electron.renderer/data/Project.hx:40-49](), [app/assets/tpl/editProject.html:100-146](), [app/assets/tpl/editProject.html:228-254]()

## Project File System

LDtk projects can be configured to store data in various files and formats:

```mermaid
graph TD
    ProjectFile[".ldtk file"] --> Definitions["Definitions"]
    ProjectFile --> Worlds["Worlds"]
    ProjectFile --> Settings["Settings"]
    
    subgraph "External Resources"
        LevelDir["levels/ directory"]
        LevelFiles[".ldtkl files"]
        
        ImageDir["png/ directory"]
        ImageFiles["PNG exports"]
        
        TiledDir["tiled/ directory"]
        TiledFiles["TMX files"]
        
        SimplifiedDir["simplified/ directory"]
        SimplifiedFiles["Simplified JSON + PNGs"]
        
        BackupDir["backups/ directory"]
        BackupFiles["Backup files"]
    end
    
    ProjectFile -- "if externalLevels=true" --> LevelDir
    LevelDir --> LevelFiles
    
    ProjectFile -- "if imageExportMode!=None" --> ImageDir
    ImageDir --> ImageFiles
    
    ProjectFile -- "if exportTiled=true" --> TiledDir
    TiledDir --> TiledFiles
    
    ProjectFile -- "if simplifiedExport=true" --> SimplifiedDir
    SimplifiedDir --> SimplifiedFiles
    
    ProjectFile -- "if backupOnSave=true" --> BackupDir
    BackupDir --> BackupFiles
```

Sources: [src/electron.renderer/ui/ProjectSaver.hx:77-451]()

### Project JSON Format

The project file is stored in JSON format and follows the schema defined in [docs/JSON_SCHEMA.json]() with these main sections:

1. **Metadata** - `iid`, `jsonVersion`, `appBuildId`
2. **Definitions** - `defs` containing all project definitions
3. **Worlds** - Contains all worlds and levels (or in root for single-world projects)
4. **Settings** - All project settings described above

### External Level Files

When `externalLevels` is enabled, level data is stored in separate `.ldtkl` files instead of embedding them in the main project file. This improves performance when working with large projects and enables more efficient version control.

External level paths are determined by:
- The project name defines the level directory name
- Level filenames follow the pattern determined by level identifiers
- Optional prepending of indices based on settings

Sources: [src/electron.renderer/data/Project.hx:80-82](), [src/electron.renderer/data/Project.hx:102-105](), [src/electron.renderer/ui/ProjectSaver.hx:226-241]()

### Backups

When `backupOnSave` is enabled, LDtk creates backup copies of the project in a `backups` directory:

- Backups are stored in a timestamped subdirectory
- The number of backups kept is controlled by `backupLimit`
- Backups include both the main project file and any external level files
- Crash backups are created automatically even if `backupOnSave` is disabled

The backup path can be customized using `backupRelPath`.

Sources: [src/electron.renderer/data/Project.hx:84-100](), [src/electron.renderer/ui/ProjectSaver.hx:169-177]()

## Project Operations

### Project Creation

New projects are created using the static `createEmpty` method:

```haxe
Project.createEmpty(filePath:String)
```

This creates a new Project instance with:
- A unique UUID
- A default world with no levels
- Default settings for colors, grid size, etc.

Sources: [src/electron.renderer/data/Project.hx:207-215]()

### Project Loading

Projects are loaded through the `ProjectLoader` class, which:

1. Reads the project JSON file
2. Parses the JSON into a `ProjectJson` structure
3. Creates a `Project` instance using `Project.fromJson()`
4. Loads external levels if enabled
5. Initializes caches and references
6. Runs any `AfterLoad` custom commands

```mermaid
flowchart LR
    Start["Start Loading"] --> ReadJSON["Read JSON File"]
    ReadJSON --> ParseJSON["Parse JSON"]
    ParseJSON --> CreateProject["Create Project"]
    CreateProject --> LoadExternalLevels["Load External Levels"]
    LoadExternalLevels --> InitCaches["Initialize Caches"]
    InitCaches --> RunCommands["Run AfterLoad Commands"]
    RunCommands --> Done["Project Loaded"]
```

Sources: [src/electron.renderer/ui/ProjectLoader.hx:22-215](), [src/electron.renderer/data/Project.hx:262-373]()

### Project Saving

The `ProjectSaver` class handles saving projects through a state machine that progresses through multiple stages:

```mermaid
stateDiagram-v2
    [*] --> InQueue
    InQueue --> PreChecks
    PreChecks --> BeforeSavingActions
    BeforeSavingActions --> BeforeSavingCustomCommands
    BeforeSavingCustomCommands --> AutoLayers
    AutoLayers --> Backup
    Backup --> CheckLevelCache
    CheckLevelCache --> SavingMainFile
    SavingMainFile --> SavingExternLevels
    SavingExternLevels --> WritingImages
    WritingImages --> ExportingTiled
    ExportingTiled --> ExportingGMS
    ExportingGMS --> WritingSimplifiedFormat
    WritingSimplifiedFormat --> AfterSavingCustomCommands
    AfterSavingCustomCommands --> Done
    Done --> [*]
```

The saving process includes:
1. Running validation checks
2. Executing custom commands
3. Updating auto-layer cache if needed
4. Creating backups if enabled
5. Writing the main project file
6. Writing external level files if enabled
7. Exporting images in configured formats
8. Exporting to Tiled format if enabled
9. Generating simplified format if enabled
10. Running post-save custom commands

Sources: [src/electron.renderer/ui/ProjectSaver.hx:3-20](), [src/electron.renderer/ui/ProjectSaver.hx:94-451]()

### JSON Generation

When saving, the project is converted to JSON using the `toJson()` method:

```haxe
project.toJson() : ldtk.Json.ProjectJson
```

This method:
1. Converts all project settings to their JSON representation
2. Converts all worlds and their levels to JSON
3. Converts all definitions to JSON

The full JSON schema is defined in [docs/JSON_SCHEMA.json]().

Sources: [src/electron.renderer/data/Project.hx:630-698]()

## Error Handling

LDtk includes several error handling mechanisms for projects:

1. **Backup on crash** - If LDtk crashes while a project is open, it attempts to save a backup
2. **Project validation** - Checks for issues like missing external directories
3. **Error logging** - Records errors during loading and saving for troubleshooting

Sources: [src/electron.renderer/page/CrashReport.hx:92-121](), [src/electron.renderer/ui/ProjectLoader.hx:32-41]()

## Multi-World Support

Projects can optionally use multi-world mode, which allows multiple organizational spaces within a single project:

- Enabled through the `MultiWorlds` flag
- Each world can have its own layout (GridVania, Free, Linear)
- Worlds have separate level collections but share definitions
- Facilitates organization of large projects with distinct level areas

Sources: [src/electron.renderer/data/Project.hx:335-345](), [src/electron.renderer/ui/modal/panel/EditProject.hx:495-497]()

## Project Editing Interface

Projects are edited through the `EditProject` panel, which:
- Presents all configurable project settings in a user-friendly form
- Provides real-time feedback for setting changes
- Includes explanations for each setting
- Groups settings into logical sections (file options, workspace, advanced)

Sources: [src/electron.renderer/ui/modal/panel/EditProject.hx:1-538](), [app/assets/tpl/editProject.html:1-255]()

---

# Page: Worlds and Levels

# Worlds and Levels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/assets/tpl/entityInstanceEditor.html
- app/assets/tpl/levelInstanceForm.html
- app/assets/tpl/worldPanel.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/version.txt
- src/docGenerator/DocGenerator.hx
- src/electron.renderer/GenericLevelElementGroup.hx
- src/electron.renderer/Tool.hx
- src/electron.renderer/WorldTool.hx
- src/electron.renderer/data/Level.hx
- src/electron.renderer/display/Rulers.hx
- src/electron.renderer/display/WorldRender.hx
- src/electron.renderer/tool/ResizeTool.hx
- src/electron.renderer/tool/SelectionTool.hx
- src/electron.renderer/tool/lt/EntityTool.hx
- src/electron.renderer/tool/lt/IntGridTool.hx
- src/electron.renderer/tool/lt/TileTool.hx
- src/electron.renderer/ui/Cursor.hx
- src/electron.renderer/ui/EntityInstanceEditor.hx
- src/electron.renderer/ui/LevelInstanceForm.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx

</details>



This document explains the World and Level concepts in LDtk, including their relationship and the various world layout options. For information about Project settings, see [Projects](#2.1), and for details about layers within levels, see [Layers](#2.3).

## World Concept

A World in LDtk acts as a container for multiple levels. Each project can have one or more worlds (when Multi-worlds mode is enabled), and each world has its own layout settings that determine how levels are positioned relative to each other.

```mermaid
graph TD
    subgraph "Project Structure"
        Project["Project"]
        World1["World"]
        World2["World (if Multi-world enabled)"]
        Level1["Level"]
        Level2["Level"]
        Level3["Level"]
        Level4["Level"]
        
        Project --> World1
        Project --> World2
        World1 --> Level1
        World1 --> Level2
        World2 --> Level3
        World2 --> Level4
    end
```

Sources: [docs/JSON_DOC.md:52-67]()

### World Properties

Worlds have several key properties that define how they organize levels:

| Property | Type | Description |
|----------|------|-------------|
| `identifier` | String | User-defined unique identifier |
| `iid` | String | Unique instance identifier |
| `worldLayout` | Enum | Layout organization mode (Free, GridVania, LinearHorizontal, LinearVertical) |
| `worldGridWidth`/`worldGridHeight` | Int | Grid dimensions (for GridVania layout) |
| `defaultLevelWidth`/`defaultLevelHeight` | Int | Default dimensions for new levels |

Sources: [docs/JSON_DOC.md:58-67]()

### World Layouts

LDtk supports four different world layout modes that determine how levels are organized:

```mermaid
graph TD
    subgraph "World Layouts"
        Layout["worldLayout"]
        Free["Free Layout<br>Levels positioned anywhere<br>Using worldX, worldY"]
        GridVania["GridVania Layout<br>Levels aligned to grid<br>Using worldX, worldY"]
        LinearH["LinearHorizontal Layout<br>Levels arranged in sequence<br>worldX, worldY = -1"]
        LinearV["LinearVertical Layout<br>Levels stacked vertically<br>worldX, worldY = -1"]
        
        Layout --> Free
        Layout --> GridVania
        Layout --> LinearH
        Layout --> LinearV
    end
```

Sources: [docs/JSON_DOC.md:63-65](), [src/electron.renderer/data/Level.hx:155-162]()

- **Free**: Levels can be positioned anywhere in 2D space using `worldX` and `worldY` coordinates.
- **GridVania**: Levels are placed on a grid defined by `worldGridWidth` and `worldGridHeight`.
- **LinearHorizontal**: Levels are arranged horizontally in sequence (their `worldX` and `worldY` coordinates are set to -1).
- **LinearVertical**: Levels are arranged vertically in sequence (their `worldX` and `worldY` coordinates are set to -1).

In Free and GridVania layouts, levels can also have a `worldDepth` to create stacked/layered arrangements, allowing levels to appear above or below others.

Sources: [src/electron.renderer/display/WorldRender.hx:381-397]()

## Level Concept

A Level represents a discrete playable area in your game. Levels contain layers, entities, and various settings that define their appearance and behavior.

```mermaid
classDiagram
    class World {
        +String identifier
        +String iid
        +Array~Level~ levels
        +String worldLayout
        +Int worldGridWidth
        +Int worldGridHeight
    }
    
    class Level {
        +Int uid
        +String iid
        +String identifier
        +Int worldX
        +Int worldY
        +Int worldDepth
        +Int pxWid
        +Int pxHei
        +Array~LayerInstance~ layerInstances
        +Object __neighbours
        +getBgColor()
        +getNeighbours()
        +touches(Level)
        +overlaps(Level)
    }
    
    World "1" --> "*" Level : contains
```

Sources: [src/electron.renderer/data/Level.hx:1-55](), [docs/JSON_DOC.md:69-100]()

### Level Properties

Levels have numerous properties, including:

| Property | Type | Description |
|----------|------|-------------|
| `identifier` | String | User-defined unique identifier |
| `iid` | String | Unique instance identifier |
| `uid` | Int | Numeric unique identifier |
| `worldX`/`worldY` | Int | World coordinates in pixels (for Free/GridVania layouts) |
| `worldDepth` | Int | Depth index (higher = above, lower = below) |
| `pxWid`/`pxHei` | Int | Width and height in pixels |
| `bgColor` | String | Background color (hex format) |
| `layerInstances` | Array | All layer instances in the level |
| `__neighbours` | Array | Adjacent levels in world space |

Sources: [docs/JSON_DOC.md:79-96]()

### Level Coordinates and World Position

Each level has its own coordinate system (from 0,0 at the top-left) and is positioned within the world using `worldX` and `worldY` coordinates, which represent the top-left corner of the level in world space.

```mermaid
graph TD
    subgraph "Level Coordinates Example"
        World["World Space"]
        Level1["Level 1<br>worldX=100, worldY=50<br>worldDepth=0"]
        Level2["Level 2<br>worldX=356, worldY=50<br>worldDepth=0"]
        Level3["Level 3<br>worldX=100, worldY=306<br>worldDepth=-1"]
        
        World --> Level1
        World --> Level2
        World --> Level3
        
        style Level3 fill:#f9f9f9,stroke:#666,stroke-dasharray: 5 5
    end
```

Sources: [src/electron.renderer/data/Level.hx:12-15](), [src/electron.renderer/display/WorldRender.hx:379-724]()

### Level Depth System

The `worldDepth` property determines the stacking order of levels, creating a pseudo-3D arrangement:
- Default depth is 0
- Higher values (positive) place levels "above" others
- Lower values (negative) place levels "below" others

This system allows for creating multi-layered worlds, such as having underground areas, multiple floors in a building, or flying/overhead elements.

Sources: [src/electron.renderer/display/WorldRender.hx:702-726]()

## Level Neighbors

LDtk maintains information about which levels are adjacent to each other. This is particularly useful for gameplay transitions between levels or for generating connecting elements between them.

```mermaid
graph TD
    subgraph "Level Neighbor System"
        L1["Level (center)"]
        N["North neighbor<br>dir='n'"]
        S["South neighbor<br>dir='s'"]
        E["East neighbor<br>dir='e'"]
        W["West neighbor<br>dir='w'"]
        NW["Northwest<br>dir='nw'"]
        NE["Northeast<br>dir='ne'"]
        SW["Southwest<br>dir='sw'"]
        SE["Southeast<br>dir='se'"]
        Above["Above level<br>dir='>'"]
        Below["Below level<br>dir='<'"]
        Overlap["Overlapping level<br>dir='o'"]
        
        L1 --- N
        L1 --- S
        L1 --- E
        L1 --- W
        L1 --- NW
        L1 --- NE
        L1 --- SW
        L1 --- SE
        L1 --- Above
        L1 --- Below
        L1 --- Overlap
    end
```

Sources: [src/electron.renderer/data/Level.hx:87-142](), [docs/JSON_DOC.md:82]()

Neighbors are defined using direction indicators:
- Cardinal directions: `n`, `s`, `e`, `w` (North, South, East, West)
- Corner directions: `nw`, `ne`, `sw`, `se` (added in v1.5.3)
- Depth directions: `<` (neighbor at lower depth), `>` (neighbor at greater depth)
- Overlap: `o` (levels overlap at same world depth)

LDtk automatically calculates these neighbor relationships based on level positions, making it easier to create seamless transitions between levels in your game.

Sources: [docs/JSON_DOC.md:82]()

## Working with Worlds and Levels

### World Creation and Management

Worlds are typically managed through the World Panel in the LDtk editor. When Multi-worlds mode is enabled, you can create, rename, and delete worlds as needed.

Sources: [src/electron.renderer/ui/modal/panel/WorldPanel.hx:1-47]()

### Level Creation and Positioning

Levels can be created and positioned using the World Tool, which provides a visual interface for arranging levels within a world. In Free and GridVania layouts, levels can be dragged to position them.

```mermaid
flowchart TD
    subgraph "Level Creation Process"
        Start["Create Level Request"]
        Picker["LevelSpotPicker"]
        Create["Create Level at Position"]
        SetWorld["Set worldX, worldY, worldDepth"]
        AddToWorld["Add to World's levels array"]
        Notify["Emit LevelAdded Event"]
        
        Start --> Picker
        Picker --> Create
        Create --> SetWorld
        SetWorld --> AddToWorld
        AddToWorld --> Notify
    end
```

Sources: [src/electron.renderer/WorldTool.hx:47-103]()

### Level Navigation and Selection

The editor provides tools for navigating between levels, including:
- World view to see all levels at once
- Depth navigation (PageUp/PageDown) to move between layers
- Level selection to focus on a specific level

Sources: [src/electron.renderer/display/WorldRender.hx:132-169]()

## Implementation Details

The world and level system is implemented through several key classes:

1. **data.World**: Represents a world container with levels and layout settings
2. **data.Level**: Represents an individual level with properties and layer instances
3. **display.WorldRender**: Handles rendering worlds and levels in the editor
4. **WorldTool**: Provides UI tools for manipulating levels in world view

In the JSON format, worlds and levels follow the structure defined in the JSON schema, making it easy to parse and use the data in game engines.

Sources: [src/electron.renderer/data/Level.hx:146-216](), [src/electron.renderer/display/WorldRender.hx:23-54]()

## Multi-worlds Mode

LDtk provides a "Multi-worlds" advanced option that allows a single project to contain multiple worlds. When enabled:

- The project has a `worlds` array containing all worlds
- Each world has its own levels and layout settings
- World-related settings move from the project root to each world

This feature is useful for organizing different game areas (e.g., overworld, dungeons, special zones) or for managing different level arrangements in the same project.

Sources: [docs/JSON_DOC.md:24](), [docs/JSON_SCHEMA.json:84-92]()

---

# Page: Layers

# Layers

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
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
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



Layers are a fundamental concept in LDtk that allow you to organize the content of your levels. Similar to layers in image editing software, LDtk layers stack on top of each other to compose a complete level. Each layer has a specific type that determines what kind of content it can contain and how it behaves.

For information about layer rules and auto-layer generation, see [Auto-Layers](#2.7).

## Layer Types

LDtk supports four different types of layers, each with its own purpose and capabilities:

```mermaid
graph TD
    subgraph "Layer Types"
        IntGrid["IntGrid Layer"] --> |"Can be used as source for"| AutoLayer["Auto Layer"]
        Tiles["Tile Layer"]
        Entities["Entity Layer"]
    end

    IntGrid -->|"Contains"| IntValues["Integer Values<br>(0, 1, 2, ...)"]
    IntGrid -->|"Can be grouped into"| IntGroups["Value Groups"]
    
    Tiles -->|"Contains"| TileInstances["Tile Instances"]
    Tiles -->|"References"| Tileset["Tileset"]
    
    AutoLayer -->|"Uses rules to<br>generate"| GeneratedTiles["Generated Tiles"]
    AutoLayer -->|"References"| Tileset
    
    Entities -->|"Contains"| EntityInstances["Entity Instances"]
    Entities -->|"May filter by"| EntityTags["Entity Tags"]
```

Sources: [src/electron.renderer/ui/modal/panel/EditLayerDefs.hx:52-57](), [src/electron.renderer/data/def/LayerDef.hx:55-69]()

### IntGrid Layers

IntGrid layers contain a grid of integer values. Each cell can be assigned a value (1, 2, 3, etc.), which can represent different things such as:

- Collision types (solid, platform, water)
- Terrain types
- Gameplay zones

IntGrid values can be grouped together for more advanced rule-based generation using Auto Layers.

### Tile Layers

Tile layers allow you to place tiles from a tileset directly onto your level. Tiles are visual elements that can be used to create backgrounds, foregrounds, decorations, and more.

### Entity Layers

Entity layers contain instances of entities that you define in your project. Entities can represent:

- Player start positions
- Items
- Enemies
- Triggers
- Any other gameplay objects

Entity layers can be filtered by tags, allowing you to organize entities into logical groups.

### Auto Layers

Auto layers are special layers that generate tile content automatically based on rules. They use an IntGrid layer as a source and apply rules to convert integer values into visual tiles.

## Layer System Architecture

In LDtk, layers exist in two main forms: layer definitions and layer instances.

```mermaid
classDiagram
    class Project {
        worlds[]
        defs
    }
    
    class Definitions {
        layers[] : LayerDef
        entities[] : EntityDef
        tilesets[] : TilesetDef
    }
    
    class World {
        levels[]
    }
    
    class Level {
        layerInstances[]
    }
    
    class LayerDef {
        uid: Int
        type: LayerType
        identifier: String
        gridSize: Int
        tilesetDefUid: Int
        intGridValues[]
        autoRuleGroups[]
    }
    
    class LayerInstance {
        layerDefUid: Int
        levelId: Int
        intGrid: Map
        entityInstances[]
        gridTiles: Map
        autoTilesCache
    }
    
    Project "1" --> "1" Definitions
    Project "1" --> "1..*" World
    World "1" --> "1..*" Level
    Definitions "1" --> "0..*" LayerDef
    Level "1" --> "1..*" LayerInstance
    LayerInstance "1" --> "1" LayerDef : references
```

Sources: [src/electron.renderer/data/def/LayerDef.hx](), [src/electron.renderer/data/inst/LayerInstance.hx]()

### Layer Definitions

Layer definitions (`LayerDef`) define the structure and behavior of a layer. They are part of the project definitions and are shared across all levels in the project.

Key properties of layer definitions include:

| Property | Description |
| --- | --- |
| `uid` | Unique identifier for the layer |
| `type` | The type of the layer (IntGrid, Tiles, Entities, AutoLayer) |
| `identifier` | A human-readable name for the layer |
| `gridSize` | The size of the grid cells for this layer |
| `tilesetDefUid` | Reference to a tileset definition (for Tile and AutoLayer types) |
| `displayOpacity` | The opacity of the layer when displayed |
| `pxOffsetX/Y` | Pixel offset of the layer (for parallax effects) |
| `parallaxFactorX/Y` | Parallax scrolling factors |

Sources: [src/electron.renderer/data/def/LayerDef.hx:9-34]()

### Layer Instances

Layer instances (`LayerInstance`) represent the actual content of a layer within a specific level. They reference a layer definition and contain the actual data:

| Layer Type | Content Storage |
| --- | --- |
| IntGrid | `intGrid : Map<Int,Int>` - Maps coordinate IDs to integer values |
| Tiles | `gridTiles : Map<Int, Array<GridTileInfos>>` - Maps coordinate IDs to tile information |
| Entities | `entityInstances : Array<EntityInstance>` - List of entity instances |
| AutoLayer | `autoTilesCache` - Cache of auto-generated tiles |

Sources: [src/electron.renderer/data/inst/LayerInstance.hx:44-56]()

## Layer Rendering

Layers are rendered by the `LevelRender` class, which maintains a collection of layer renderers for each layer in the current level.

```mermaid
graph TD
    subgraph "Rendering System"
        Editor["Editor"] --> LevelRender["LevelRender"]
        LevelRender --> LayerRenders["LayerRenders Map<br>(by LayerDefUID)"]
        LayerRenders --> IntGridLayerRender["IntGridLayerRender"]
        LayerRenders --> TileLayerRender["TileLayerRender"]
        LayerRenders --> EntityLayerRender["EntityLayerRender"]
        LayerRenders --> AutoLayerRender["AutoLayerRender"]
    end
    
    LevelRender -->|"Invalidates"| InvalidateLayer["Invalidate Layer<br>(on changes)"]
    
    subgraph "Rendering Features"
        AsyncRender["Asynchronous Rendering"]
        GridView["Grid Visualization"]
        LayerOpacity["Layer Opacity"]
        DetailsRendering["Entity Details"]
    end
    
    LevelRender --> AsyncRender
    LevelRender --> GridView
    LevelRender --> LayerOpacity
    LevelRender --> DetailsRendering
```

Sources: [src/electron.renderer/display/LevelRender.hx:22-47]()

### Rendering Process

1. When a level is selected, the `LevelRender` creates renderers for each layer
2. Layers are rendered in order, with lower layers drawn first
3. Each layer type has its own specialized rendering:
   - IntGrid layers render colored cells
   - Tile layers render tiles from tilesets
   - Entity layers render entity instances
   - AutoLayers render tiles generated from rules

### Layer Visibility and Opacity

Layers can be toggled on/off and their opacity can be adjusted. This is useful for focusing on specific layers during editing.

```haxe
public var visible = true;
public var displayOpacity : Float = 1.0;
public var inactiveOpacity : Float = 1.0;
```

Sources: [src/electron.renderer/data/def/LayerDef.hx:20-21](), [src/electron.renderer/data/inst/LayerInstance.hx:20]()

## Working with Layers

### Layer Selection

In the editor, you can select layers using:
- The layer list in the sidebar
- Number keys (1-9)
- Function keys (F1-F10)

The selected layer becomes the active editing context. Tools and operations will affect only the active layer.

Sources: [src/electron.renderer/page/Editor.hx:553-575]()

### Layer Organization

Layers can be organized and filtered using tags. You can:
- Group layers by tags
- Filter the layer list using these tags
- Customize the UI color of layers

Sources: [src/electron.renderer/data/def/LayerDef.hx:22-23](), [src/electron.renderer/ui/modal/panel/EditLayerDefs.hx]()

### Layer Properties

Key layer properties that can be configured include:

| Property | Description |
| --- | --- |
| Grid Size | The size of grid cells within the layer |
| Opacity | The display opacity of the layer |
| Offset | Pixel offset for the layer (X/Y) |
| Parallax | Parallax scrolling factors |
| Tileset | Reference to a tileset (for Tile and Auto layers) |
| Required/Excluded Tags | For entity layers, filters which entities can be placed |

Sources: [src/electron.renderer/data/def/LayerDef.hx:16-38]()

### Special Layer Features

#### Asynchronous Rendering

For complex layers with many tiles or rules, you can enable "Asynchronous render" to improve editor performance. This delays the actual rendering of tiles by a few milliseconds after painting.

```haxe
public var useAsyncRender = false;
```

Sources: [src/electron.renderer/data/def/LayerDef.hx:34]()

#### IntGrid Value Groups

IntGrid values can be organized into groups, which is useful for creating advanced AutoLayer rules. For example, you might group "wall" values together to apply the same visual rules to all wall types.

Sources: [src/electron.renderer/data/inst/LayerInstance.hx:120-124]()

#### Layer Interaction Options

You can configure how layers behave when they're not the active layer:

```haxe
public var hideInList = false;
public var hideFieldsWhenInactive = false;
public var canSelectWhenInactive = true;
public var renderInWorldView = true;
```

Sources: [src/electron.renderer/data/def/LayerDef.hx:22-25]()

## Layer UI and Editing

The layer editing UI is accessed through the Edit Layer Definitions panel, which allows you to:
- Create new layers
- Edit layer properties
- Manage IntGrid values
- Configure AutoLayer rules
- Adjust visual settings

Sources: [app/assets/tpl/editLayerDefs.html](), [src/electron.renderer/ui/modal/panel/EditLayerDefs.hx]()

---

# Page: Entities

# Entities

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/editEntityDefs.html
- app/assets/tpl/editEnumDefs.html
- app/assets/tpl/editTilesetDefs.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- src/electron.renderer/data/Clipboard.hx
- src/electron.renderer/data/Definitions.hx
- src/electron.renderer/data/def/AutoLayerRuleGroupDef.hx
- src/electron.renderer/data/def/EnumDef.hx
- src/electron.renderer/data/def/TilesetDef.hx
- src/electron.renderer/ui/modal/panel/EditEntityDefs.hx
- src/electron.renderer/ui/modal/panel/EditEnumDefs.hx
- src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx

</details>



Entities in LDtk are customizable game objects that can be placed in levels, representing elements such as players, enemies, items, triggers, or any other interactive element in your game. This page explains how entities are defined, configured, and used within the LDtk editor.

For information about entity fields and their data types, see [Fields](#2.5).

## Entity System Overview

```mermaid
graph TB
    subgraph "Entity System"
        EntityDef["EntityDef<br>(Entity Definition)"]
        EntityInstance["EntityInstance<br>(Level Placement)"]
        FieldDef["FieldDef<br>(Custom Property Definition)"]
        FieldInstance["FieldInstance<br>(Property Values)"]
        
        EntityDef --> |"creates"| EntityInstance
        EntityDef --> |"contains"| FieldDef
        EntityInstance --> |"contains"| FieldInstance
        FieldDef --> |"defines"| FieldInstance
    end
    
    subgraph "Related Systems"
        Layer["LayerDef<br>(Entities Layer)"]
        Tags["Tags<br>(Organization)"]
        Tileset["TilesetDef<br>(Visual Representation)"]
        
        Layer --> |"contains"| EntityInstance
        Tags --> |"categorize"| EntityDef
        Tileset --> |"visualizes"| EntityDef
    end
```

Sources: [src/electron.renderer/data/Definitions.hx:336-424](), [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:17-28]()

## Entity Definitions

Entity definitions (`EntityDef`) are templates that define the properties and behaviors of entities. Each entity definition includes a unique identifier, visual settings, size constraints, and custom fields.

### Core Properties

| Property | Description |
|----------|-------------|
| `identifier` | Unique name used to identify the entity type |
| `uid` | Internal unique ID number |
| `width` / `height` | Default dimensions in pixels |
| `color` | Base color for editor rendering |
| `tags` | Array of tags for categorization |
| `maxCount` | Optional limit on instances per level/layer/world |
| `pivotX` / `pivotY` | Position of the anchor point (0-1 range) |
| `renderMode` | Visual representation (Rectangle, Ellipse, Tile, etc.) |

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:164-565](), [app/extraFiles/samples/Entities.ldtk:644-830]()

### Visual Representation

Entities can be visually represented in various ways:

```mermaid
flowchart TD
    EntityRenderMode["Entity Render Modes"]
    
    EntityRenderMode --> Rectangle["Rectangle<br>Simple colored rectangle"]
    EntityRenderMode --> Ellipse["Ellipse<br>Simple colored circle/oval"]
    EntityRenderMode --> Cross["Cross<br>Simple X shape"]
    EntityRenderMode --> Tile["Tile<br>Sprite from a tileset"]
    
    Tile --> TileRenderModes["Tile Render Modes"]
    TileRenderModes --> Cover["Cover<br>Cover bounds"]
    TileRenderModes --> FitInside["Fit Inside<br>Maintain aspect ratio"]
    TileRenderModes --> Repeat["Repeat<br>Tile pattern"]
    TileRenderModes --> Stretch["Stretch<br>Scale to bounds"]
    TileRenderModes --> FullSize["Full Size<br>Original size"]
    TileRenderModes --> NineSlice["Nine-Slice<br>Scalable with fixed corners"]
```

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:317-373](), [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:390-444]()

### Resizing Options

Entities can be configured to be resizable:

- `resizableX`: Allows width adjustment
- `resizableY`: Allows height adjustment
- `keepAspectRatio`: Maintains width/height ratio when resizing
- `minWidth`/`minHeight`: Minimum dimensions when resizing
- `maxWidth`/`maxHeight`: Maximum dimensions when resizing

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:219-279]()

### Entity Limits

You can set constraints on how many instances of an entity can exist:

- `maxCount`: Maximum number of instances (0 = unlimited)
- `limitScope`: Scope of the limitation (Per Level, Per Layer, Per World)
- `limitBehavior`: What happens when trying to exceed the limit:
  - `DiscardOldOnes`: Remove oldest instances
  - `PreventAdding`: Don't allow placing more
  - `MoveLastOne`: Move the existing instance instead of adding a new one

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:493-530]()

## Entity Instances

Entity instances are actual placements of entities in levels. Each instance references its entity definition and can have customized values for fields.

### Instance Properties

| Property | Description |
|----------|-------------|
| `__identifier` | Reference to the entity definition identifier |
| `__grid` | Grid-based coordinates |
| `__pivot` | Instance-specific pivot point (if customized) |
| `width` / `height` | Instance dimensions (can differ from def if resizable) |
| `defUid` | Reference to the entity definition UID |
| `fieldInstances` | Array of field values for this instance |

Sources: [app/extraFiles/samples/Entities.ldtk:16-29]()

## Entity Management

The LDtk editor provides a dedicated panel for managing entity definitions.

```mermaid
flowchart TD
    EntityEditor["Entity Editor UI"]
    
    EntityEditor --> EntityList["Entity List<br>Filtering & Selection"]
    EntityEditor --> EntityForm["Entity Form<br>Properties & Settings"]
    EntityEditor --> FieldEditor["Field Editor<br>Custom Properties"]
    EntityEditor --> Preview["Entity Preview"]
    
    EntityList --> Operations["Operations"]
    Operations --> Create["Create New"]
    Operations --> Duplicate["Duplicate"]
    Operations --> Delete["Delete"]
    Operations --> CopyPaste["Copy/Paste"]
    
    EntityForm --> BasicProps["Basic Properties<br>Name, Size, Color"]
    EntityForm --> RenderSettings["Render Settings<br>Visual Appearance"]
    EntityForm --> TagSettings["Tags<br>Organization"]
    EntityForm --> LimitSettings["Limit Settings<br>Instance Constraints"]
```

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:16-689](), [app/assets/tpl/editEntityDefs.html:1-193]()

### Creating and Managing Entities

To create a new entity:
1. Open the entity editor from the toolbar
2. Click the "+" button in the entity list
3. Set a unique identifier and configure properties
4. Add custom fields as needed

You can also use the "Presets" button to create common entity types like regions.

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:23-67]()

## Entity Tags

Tags provide a way to categorize and organize entities. They can also be used to filter which entities are allowed in specific layers.

### Using Tags

- Assign one or more tags to entity definitions
- Create entity layers that filter by required/excluded tags
- Group entities in the editor UI by tags
- Search and filter entities by tag

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:194-212](), [src/electron.renderer/data/Definitions.hx:427-494]()

## Entity Field System

Entities can have custom fields that define additional properties. These fields appear in the entity editor and can be edited for each instance.

### Field Types

- Basic types: Int, Float, String, Bool, Color
- Complex types: Enums, Entity References, File Paths, Points
- Array types: Any field can be an array of values

For detailed information about fields, see [Fields](#2.5).

Sources: [app/extraFiles/samples/Entities.ldtk:678-828]()

## Entity Integration with Layers

Entities exist within Entity Layers. These layers can be configured to filter which entity types they accept.

### Layer Filtering

Entity layers can be set up to:
- Require specific tags (only entities with these tags are allowed)
- Exclude specific tags (entities with these tags are not allowed)

Example from `Entities.ldtk`:
```
"requiredTags": [],
"excludedTags": [ "triggerable", "trigger" ],
```

These filtering rules help organize your level design by ensuring entities are placed in appropriate layers.

Sources: [app/extraFiles/samples/Entities.ldtk:73-77](), [app/extraFiles/samples/Entities.ldtk:109-111]()

## Table of Contents Export

Entities can be included in the project's Table of Contents for quick access:

```mermaid
flowchart LR
    EntityDef["EntityDef"] --> |"exportToToc = true"| TOC["JSON Table of Contents"]
    TOC --> EntityInstance["All instances"]
    TOC --> InstancesData["Instance data<br>Position, Size, Fields"]
```

When enabled, all instances of the entity will be listed in the table of contents in the JSON file, including their positions and field values. This is useful for quickly locating important entities like player start positions or checkpoints.

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:535-544](), [app/extraFiles/samples/Entities.ldtk:16-29]()

---

# Page: Fields

# Fields

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/assets/tpl/fieldDefsForm.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/version.txt
- src/docGenerator/DocGenerator.hx
- src/electron.renderer/data/def/EntityDef.hx
- src/electron.renderer/data/def/FieldDef.hx
- src/electron.renderer/data/inst/EntityInstance.hx
- src/electron.renderer/data/inst/FieldInstance.hx
- src/electron.renderer/display/EntityRender.hx
- src/electron.renderer/display/FieldInstanceRender.hx
- src/electron.renderer/ui/FieldDefsForm.hx
- src/electron.renderer/ui/FieldInstancesForm.hx

</details>



Fields are customizable properties that can be attached to entities or levels in LDtk. They provide a flexible way to store and display different types of data associated with your game elements. Whether you need to store simple values like integers and strings, or more complex data like references to other entities or custom tiles, LDtk's field system offers a powerful solution for defining game data.

For information about how to create and organize entities that use fields, see [Entities](#2.4).

## Field System Overview

Fields in LDtk follow a definition-instance pattern: field definitions (`FieldDef`) establish the structure and constraints of a field, while field instances (`FieldInstance`) hold the actual values for specific entities or levels.

```mermaid
flowchart TD
    subgraph "Field System"
        FieldDef["FieldDef\n(Field Definition)"] --> FieldInstance["FieldInstance\n(Field Values)"]
        FieldDef --> |"has properties"| FieldProps["Field Properties\n- Type\n- Default value\n- Constraints\n- Display options"]
        FieldInstance --> |"stores"| Values["Values\n(for entities/levels)"]
    end
    
    subgraph "Parents"
        Entity["Entity Definition"] --> |"contains"| FieldDef
        Level["Level"] --> |"contains"| FieldDef
        EntityInstance["Entity Instance"] --> |"contains"| FieldInstance
        LevelInstance["Level Instance"] --> |"contains"| FieldInstance
    end
    
    FieldInstance --> |"references"| FieldDef
```

Sources: [src/electron.renderer/data/def/FieldDef.hx](), [src/electron.renderer/data/inst/FieldInstance.hx]()

## Field Types

LDtk supports a wide range of field types to accommodate various gameplay needs:

| Type | Description | Example Use Case |
|------|-------------|-----------------|
| Int | Integer value | Health points, damage values |
| Float | Decimal value | Movement speed, physics parameters |
| String | Single-line text | Character names, simple descriptions |
| Text | Multi-line text | Dialog, long descriptions |
| Bool | Boolean value (true/false) | Toggles, flags |
| Color | Color value | Entity tint, light color |
| Enum | Value from a predefined list | Character class, item type |
| Point | Grid coordinates | Patrol point, spawn location |
| Path | File path | Custom script, external resource |
| EntityRef | Reference to another entity | Target, linked object |
| Tile | Tile from a tileset | Visual representation |

Fields can also be defined as arrays, allowing you to store multiple values of the same type.

```mermaid
classDiagram
    class FieldDef {
        +uid: Int
        +identifier: String
        +type: FieldType
        +isArray: Bool
        +canBeNull: Bool
        +defaultOverride: ValueWrapper
        +min: Null~Float~
        +max: Null~Float~
        +editorDisplayMode: FieldDisplayMode
        +...other properties
    }
    
    class FieldType {
        <<enumeration>>
        F_Int
        F_Float
        F_String
        F_Text
        F_Bool
        F_Color
        F_Enum
        F_Point
        F_Path
        F_EntityRef
        F_Tile
    }
    
    FieldDef --> FieldType
```

Sources: [src/electron.renderer/data/def/FieldDef.hx:14-53](), [docs/JSON_DOC.md:998-1022]()

## Field Definition Properties

When creating a field definition, you can configure various properties:

### Basic Properties

- **Identifier**: Unique name for the field
- **Type**: Data type of the field
- **Array**: Whether the field is a single value or an array
- **Can be null**: Whether the field can have null values
- **Default value**: Value used when no specific value is provided
- **Documentation**: Helpful notes about the field's purpose

### Type-Specific Properties

- **Int/Float**: Min/max values, display with prefix/suffix
- **String/Text**: Regular expression validation, multi-line options
- **Enum**: Which enum definition to use
- **Point**: Point rendering style
- **Path**: Accepted file types
- **EntityRef**: Reference constraints and linking style
- **Tile**: Associated tileset

```mermaid
flowchart TD
    subgraph "Field Definition Creation"
        CreateField["Create Field"] --> ChooseType["Choose Field Type"]
        ChooseType --> SetProperties["Set Basic Properties"]
        SetProperties --> SetTypeProps["Set Type-Specific Properties"]
        SetTypeProps --> SetDisplay["Configure Display Options"]
    end
    
    subgraph "Display Configuration"
        SetDisplay --> DisplayMode["Choose Display Mode\n- Hidden\n- ValueOnly\n- NameAndValue\n- etc."]
        SetDisplay --> DisplayPos["Choose Position\n- Above\n- Center\n- Beneath"]
        SetDisplay --> DisplayStyle["Set Visual Style\n- Scale\n- Color\n- Link style"]
    end
    
    subgraph "FieldDefsForm UI"
        UI["Field Definitions UI"] --> CreateSingle["Create Single Value Field"]
        UI --> CreateArray["Create Array Field"]
        UI --> EditExisting["Edit Existing Field"]
    end
```

Sources: [src/electron.renderer/ui/FieldDefsForm.hx:357-550](), [app/assets/tpl/fieldDefsForm.html:1-4]()

## Field Instances and Values

Field instances store the actual data values for each field defined in an entity or level. These instances reference their field definition and handle the parsing, validation, and storage of values.

### Value Storage

The `FieldInstance` class stores values in a flexible `ValueWrapper` format that can accommodate all field types:

```mermaid
classDiagram
    class FieldInstance {
        +defUid: Int
        +internalValues: Array~ValueWrapper~
        +getInt(arrayIdx): Int
        +getFloat(arrayIdx): Float
        +getString(arrayIdx): String
        +getBool(arrayIdx): Bool
        +getColor(arrayIdx): Int
        +getPoint(arrayIdx): Point
        +getFilePath(arrayIdx): String
        +getEnumValue(arrayIdx): String
        +getTileRect(arrayIdx): Rect
        +getEntityRefIid(arrayIdx): String
        +parseValue(arrayIdx, rawValue): Void
        +...other methods
    }
    
    class ValueWrapper {
        <<enumeration>>
        V_Int(v: Int)
        V_Float(v: Float)
        V_Bool(v: Bool)
        V_String(v: String)
        V_Color(v: Int)
        V_Point(cx: Int, cy: Int)
        V_EntityRef(entityIid: String, layerIid: String, levelIid: String, worldIid: String)
        V_TileRect(tileIds: Array~Int~, x: Int, y: Int, w: Int, h: Int)
    }
    
    FieldInstance --> ValueWrapper
```

Sources: [src/electron.renderer/data/inst/FieldInstance.hx:12](), [src/electron.renderer/data/inst/FieldInstance.hx:31-58]()

### Value Management

Field instances provide methods to:
- Get typed values (`getInt`, `getString`, etc.)
- Check if values are using defaults
- Parse and validate new values
- Convert values to display strings
- Handle array operations (add, remove, reorder)

## Field Display in the Editor

Fields can be displayed in various ways in the LDtk editor, both in forms and in the level editor view.

### Form Display

When editing an entity or level in the UI, fields are rendered in form elements appropriate to their type:
- Numbers use sliders or input fields
- Colors use color pickers
- Points use coordinate selectors or map picking
- Enums use dropdown selectors
- Etc.

```mermaid
flowchart TD
    subgraph "Field Editing UI"
        FieldForm["FieldInstancesForm"] --> ShowDefault["Show Default Value"]
        FieldForm --> EditValue["Edit Custom Value"]
        FieldForm --> ResetDefault["Reset to Default"]
    end
    
    subgraph "Field Type-Specific Editors"
        EditValue --> IntEditor["Int Editor\n(Slider + Input)"]
        EditValue --> ColorEditor["Color Editor\n(Color Picker)"]
        EditValue --> EnumEditor["Enum Editor\n(Dropdown)"]
        EditValue --> PointEditor["Point Editor\n(Coordinate Picker)"]
        EditValue --> EntityRefEditor["Entity Ref Editor\n(Entity Selector)"]
        EditValue --> OtherEditors["Other Type Editors"]
    end
    
    PointEditor --> PickTool["Point Pick Tool\n(On Level)"]
    EntityRefEditor --> RefPicker["Entity Reference\nPicker"]
```

Sources: [src/electron.renderer/ui/FieldInstancesForm.hx:137-633]()

### Visual Display in Levels

Fields can also be displayed visually on entities or levels in the editor view, with various display modes:

| Display Mode | Description |
|--------------|-------------|
| Hidden | Field is not shown |
| ValueOnly | Only the value is shown |
| NameAndValue | Field name and value are shown |
| EntityTile | Field value (tile/enum) replaces entity display |
| Points | Shows points as markers |
| PointPath | Shows connected path of points |
| RadiusPx | Shows a radius in pixels |
| RefLinkBetweenCenters | Shows link between entity centers |
| Array* | Special array count displays |

The position of fields can be configured to appear above, centered on, or beneath the entity.

```mermaid
flowchart TB
    subgraph "Entity with Fields"
        direction TB
        Above["Above Fields\n(identifier, status, etc.)"]
        Entity["Entity Core\n(visual representation)"]
        Beneath["Beneath Fields\n(stats, connections, etc.)"]
        
        Above --> Entity
        Entity --> Beneath
    end
    
    subgraph "Field Rendering"
        FieldRender["FieldInstanceRender"] --> RenderLabel["Render Field Label"]
        FieldRender --> RenderValue["Render Field Value"]
        FieldRender --> RenderSpecial["Render Special Visualizations\n(paths, links, radius)"]
    end
    
    Entity --> |"contains"| FieldRender
```

Sources: [src/electron.renderer/display/EntityRender.hx:291-308](), [src/electron.renderer/display/FieldInstanceRender.hx:211-426]()

## Special Field Visualizations

Some field types have special visual representations in the level editor:

### Point Fields

Point fields can be displayed as:
- Individual markers
- Connected points in a star pattern
- Sequential paths (with optional looping)

### Entity References

Entity reference fields create visual links between entities, which can be styled in different ways:
- Curved arrows
- Straight arrows
- Zigzag patterns
- Dashed lines

```mermaid
flowchart LR
    subgraph "Entity Reference Visualization"
        direction LR
        SourceEntity["Source Entity"] --> |"Reference Link"| TargetEntity["Target Entity"]
        
        subgraph "Link Styles"
            CurvedArrow["Curved Arrow"]
            StraightArrow["Straight Arrow"]
            ZigZag["Zig-zag"]
            DashedLine["Dashed Line"]
            ArrowsLine["Line of Arrows"]
        end
    end
    
    subgraph "Point Visualization"
        direction TB
        PointEntity["Entity with Points"]
        
        subgraph "Display Modes"
            Points["Individual Points"]
            PointStar["Star Pattern"]
            PointPath["Sequential Path"]
            PointPathLoop["Looping Path"]
        end
        
        PointEntity --> Points
        PointEntity --> PointStar
        PointEntity --> PointPath
        PointEntity --> PointPathLoop
    end
```

Sources: [src/electron.renderer/display/FieldInstanceRender.hx:31-208]()

## Field Integration with JSON Export

Fields are a key part of the LDtk JSON format, allowing game engines to access the custom data defined in the editor:

### JSON Representation

In the exported JSON, field instances are included in the entities and levels they belong to:

```
entityInstance {
    // Entity data
    fieldInstances: [
        {
            __identifier: "fieldName",
            __type: "FieldType",
            __value: "actual value or array of values",
            defUid: 123,
            // Other field metadata
        },
        // More fields...
    ]
}
```

The `__value` property contains the actual field data in a format appropriate to the field type.

### Field Types in JSON

Different field types are exported in specific formats:

- **Basic types** (Int, Float, Bool, String, Text): Exported as their native JSON types
- **Color**: Exported as a hexadecimal string (`"#rrggbb"`)
- **Enum**: Exported as a string representing the selected enum value
- **Point**: Exported as a GridPoint object with `cx` and `cy` properties
- **Tile**: Exported as a TilesetRect object
- **EntityRef**: Exported as an EntityReferenceInfos object with IIDs

For array fields, the `__value` is a JSON array containing values in the appropriate format.

Sources: [docs/JSON_DOC.md:164-173](), [docs/JSON_SCHEMA.json:445-498]()

## Working with Fields: Common Patterns

Here are some common patterns for working with fields in LDtk:

### Adding Fields to Entities/Levels

1. Open the entity/level definition panel
2. Go to the Fields section
3. Click "+ single value" or "+ array" to add a new field
4. Configure the field properties
5. Save changes

### Using Fields for Gameplay Configuration

Fields are ideal for configuring gameplay elements:
- Enemy stats (health, damage, speed)
- Item properties (value, weight, effects)
- Trigger settings (delay, conditions, effects)
- Level parameters (time limit, gravity, weather)

### Using Fields for Visual Customization

Fields can also control visual aspects:
- Custom entity appearance (using Tile fields)
- Color variations (using Color fields)
- Animation parameters (using Int/Float fields)
- Layer connections (using EntityRef fields)

### Using Fields for Level Design

Point and EntityRef fields are particularly useful for level design:
- Patrol paths for enemies (Point array)
- Spawn locations (Point fields)
- Connection between triggers and doors (EntityRef)
- Level checkpoint system (EntityRef chain)

## Conclusion

The Fields system in LDtk provides a powerful and flexible way to add custom data to your game entities and levels. By understanding the different field types, display options, and integration possibilities, you can create rich, data-driven game worlds that are easy to edit and export to your game engine.

Fields form a critical part of LDtk's entity system, allowing you to extend the built-in properties with custom data specific to your game's needs. Whether you're creating a simple platformer or a complex RPG, the field system gives you the tools to define, visualize, and export the data your game requires.

Sources: [src/electron.renderer/data/def/FieldDef.hx](), [src/electron.renderer/data/inst/FieldInstance.hx](), [src/electron.renderer/ui/FieldInstancesForm.hx](), [src/electron.renderer/display/FieldInstanceRender.hx]()

---

# Page: Tilesets

# Tilesets

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/icons/edit.svg
- app/assets/tpl/editEnumDefs.html
- app/assets/tpl/editTilesetDefs.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- src/electron.renderer/Lang.hx
- src/electron.renderer/data/Clipboard.hx
- src/electron.renderer/data/Definitions.hx
- src/electron.renderer/data/def/AutoLayerRuleGroupDef.hx
- src/electron.renderer/data/def/EnumDef.hx
- src/electron.renderer/data/def/TilesetDef.hx
- src/electron.renderer/ui/Tileset.hx
- src/electron.renderer/ui/ToolPalette.hx
- src/electron.renderer/ui/modal/dialog/TextEditor.hx
- src/electron.renderer/ui/modal/panel/EditEntityDefs.hx
- src/electron.renderer/ui/modal/panel/EditEnumDefs.hx
- src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx
- src/electron.renderer/ui/palette/EntityPalette.hx
- src/electron.renderer/ui/palette/IntGridPalette.hx
- src/electron.renderer/ui/palette/TilePalette.hx
- src/electron.renderer/ui/ts/TileTagger.hx
- src/electron.renderer/ui/ts/TileToolPicker.hx
- src/externs/codemirror/CodeMirror.hx

</details>



Tilesets are collections of graphics organized in a grid, used as the visual building blocks for level design in LDtk. They provide the graphical assets needed for tile layers, auto-layers, and entity rendering. This page documents the tileset system in LDtk, including how tilesets are defined, created, managed, and used throughout the application.

For information about how tilesets are used in Auto-Layers, see [Auto-Layers](#2.7).

## Tileset Definition Structure

A tileset in LDtk is represented by the `TilesetDef` class, which stores all the information needed to define and use a collection of tiles.

```mermaid
classDiagram
    class "TilesetDef" {
        +uid: Int
        +identifier: String
        +relPath: String
        +embedAtlas: EmbedAtlas
        +tileGridSize: Int
        +padding: Int
        +spacing: Int
        +pxWid: Int
        +pxHei: Int
        +tags: Tags
        +savedSelections: Array
        +customData: Map<Int, String>
        +tagsSourceEnumUid: Int
        +enumTags: Map
        +hasAtlasPointer()
        +isAtlasLoaded()
        +importAtlasImage()
        +removeAtlasImage()
        +buildPixelData()
    }
```

Sources: [src/electron.renderer/data/def/TilesetDef.hx:5-37]()

### Key Properties

- **identifier**: A unique name for the tileset
- **uid**: A unique ID number 
- **relPath**: The relative path to the tileset image file (for external images)
- **embedAtlas**: Reference to a built-in atlas (for embedded tilesets)
- **tileGridSize**: The size of each tile in pixels
- **padding**: Space between the atlas border and first tile in pixels
- **spacing**: Space between individual tiles in pixels
- **pxWid/pxHei**: Total dimensions of the atlas image
- **tags**: Tags for organizing tilesets
- **savedSelections**: Stored selections of tiles for quick access
- **customData**: Custom data associated with specific tiles
- **tagsSourceEnumUid**: Reference to an enum used for tile tagging
- **enumTags**: Mapping between enum values and tile IDs

Sources: [src/electron.renderer/data/def/TilesetDef.hx:8-36]()

## Tileset Sources

LDtk supports two types of tileset sources:

1. **External Image Files**: PNG images referenced by a relative path
2. **Embedded Atlases**: Built-in tilesets provided by LDtk

The method `hasAtlasPointer()` checks if a tileset has a valid source:

```haxe
public inline function hasAtlasPointer() return relPath!=null || embedAtlas!=null;
```

Sources: [src/electron.renderer/data/def/TilesetDef.hx:52-52]()

## Tileset Management

### Creating Tilesets

Tilesets are created using the `Definitions.createTilesetDef()` method, which initializes a new `TilesetDef` with a unique ID and adds it to the project.

```mermaid
graph TD
    subgraph "Tileset Creation Flow"
        CreateBtn["Create Button"] --> CreateMethod["createTilesetDef()"]
        CreateMethod --> NewTileset["New TilesetDef"]
        NewTileset --> AddToProject["Add to project.defs.tilesets"]
        AddToProject --> SetIdentifier["Generate unique identifier"]
        SetIdentifier --> TidyProject["Tidy project data"]
        TidyProject --> EmitEvent["Emit TilesetDefAdded event"]
    end
```

Sources: [src/electron.renderer/data/Definitions.hx:605-612](), [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx:19-26]()

### Importing Images

The `importAtlasImage` method handles loading image files for tilesets:

1. Validates the image path or embedded atlas reference
2. Updates the tileset path information
3. Loads the image and updates dimensions
4. Handles remapping of tile IDs if necessary (when replacing an existing image)

Sources: [src/electron.renderer/data/def/TilesetDef.hx:238-293](), [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx:149-182]()

### Editing Properties

The `EditTilesetDefs` panel provides UI for editing tileset properties:

- **Basic Properties**: Identifier, tags
- **Grid Settings**: Tile size, spacing, padding
- **Tile Tagging**: Associating enum values with tiles

When changing grid size, the `remapAllTileIdsAfterGridChange` method handles the conversion of tile coordinates from the old grid to the new one.

Sources: [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx:114-293](), [src/electron.renderer/data/def/TilesetDef.hx:311-313]()

### Deleting Tilesets

Tilesets can be deleted through the `removeTilesetDef` method, which removes the tileset from the project and updates all references.

Sources: [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx:34-40](), [src/electron.renderer/data/Definitions.hx:635-640]()

## Tileset Interactions Within LDtk

Tilesets are used throughout LDtk in various contexts:

```mermaid
graph TD
    subgraph "Data Model"
        TilesetDefs["Tileset Definitions"]
        LayerDefs["Layer Definitions"]
        EntityDefs["Entity Definitions"]
        Rules["Auto-Layer Rules"]
    end
    
    subgraph "UI Components"
        TilesetEditor["Tileset Editor Panel"]
        TileSelector["Tile Selector UI"]
        TilePicker["Tile Picker Component"]
    end
    
    TilesetDefs --"edited by"--> TilesetEditor
    TilesetDefs --"provides tiles for"--> LayerDefs
    TilesetDefs --"provides visuals for"--> EntityDefs
    TilesetDefs --"provides patterns for"--> Rules
    
    TilesetDefs --"visualized by"--> TileSelector
    TileSelector --"component of"--> TilePicker
    
    TilesetEditor --"updates"--> TilesetDefs
```

Sources: [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx:1-384](), [src/electron.renderer/ui/Tileset.hx:1-28]()

### Use in Tile Layers

Tile layers directly reference tilesets through the `tilesetDefUid` property. When creating a layer definition, if only one tileset exists, it's automatically assigned:

```haxe
// For a Tile layer
if( type==Tiles && tilesets.length==1 ) {
    var td = tilesets[0];
    l.gridSize = td.tileGridSize;
    l.tilesetDefUid = td.uid;
}
```

Sources: [src/electron.renderer/data/Definitions.hx:185-189]()

### Use in Entity Definitions

Entities can use tiles from tilesets for their visual representation. The `renderMode` property can be set to `Tile`, which allows selecting a tile from a tileset:

```haxe
// Tileset UID
curEntity.renderMode = Tile;
curEntity.tilesetId = Std.parseInt(raw);
```

The tileset-based rendering for entities supports different display modes, including:
- `FitInside`: Scales the tile to fit within entity bounds
- `Cover`: Scales the tile to cover the entity bounds 
- `Repeat`: Repeats the tile within the entity bounds
- `Stretch`: Stretches the tile to match entity dimensions
- `NineSlice`: Uses 9-slice scaling for flexible UI elements

Sources: [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:337-367](), [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:391-406]()

### Use in Auto-Layer Rules

Auto-layers use rules to automatically place tiles based on patterns. The rule definitions include references to specific tiles or tile selections from tilesets. These are used when the rule pattern matches in the level.

Sources: [app/extraFiles/samples/AutoLayers_1_basic.ldtk:294-382]()

## Advanced Features

### Tile Tagging

Tiles can be tagged using enums, allowing for semantic organization and programmatic access. This is configured through the tileset editor:

1. An enum is assigned as the tag source using the `tagsSourceEnumUid` property
2. Individual tiles are tagged with enum values
3. The `enumTags` property maintains a mapping between enum values and tile IDs

Sources: [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx:240-290](), [src/electron.renderer/data/def/TilesetDef.hx:125-144]()

### Saved Selections

Tilesets support saving selections for quick access. These are stored in the `savedSelections` property and can be recalled during editing.

Sources: [src/electron.renderer/data/def/TilesetDef.hx:16](), [src/electron.renderer/data/def/TilesetDef.hx:153-155]()

### Pixel Data Caching

LDtk optimizes tileset rendering and collision detection by caching pixel data:

- **opaqueTiles**: A vector of boolean values indicating if each tile is fully opaque
- **averageColorsCache**: A map storing the average color of each tile for quick rendering

This cached data is stored in the project file and used for efficient rendering and operations.

Sources: [src/electron.renderer/data/def/TilesetDef.hx:23-24](), [src/electron.renderer/data/def/TilesetDef.hx:157-172]()

## Tileset UI

The `Tileset` class provides the UI component for displaying and interacting with tilesets. It supports:

- Zooming and panning
- Tile selection
- View fitting
- Selection memory
- Cursor highlighting

```mermaid
graph TD
    subgraph "Tileset UI Components"
        Tileset["Tileset UI Component"] --> Wrapper["jWrapper (Main Container)"]
        Wrapper --> TilesetWrapper["jTilesetWrapper"]
        TilesetWrapper --> AtlasContainer["jAtlas (Atlas Container)"]
        AtlasContainer --> CursorLayer["jCursor (Cursor Layer)"]
        AtlasContainer --> SelectionLayer["jSelection (Selection Layer)"]
        AtlasContainer --> CanvasLayer["jCanvas (Canvas for Image)"]
        Wrapper --> InfoLayer["jInfos (Information Display)"]
    end
```

The UI supports different selection modes:
- `None`: No selection allowed
- `Single`: Select individual tiles
- `Rect`: Select rectangular regions of tiles
- `Stamp`: Select multiple tiles as a stamp

Sources: [src/electron.renderer/ui/Tileset.hx:7-28](), [src/electron.renderer/ui/Tileset.hx:46-76]()

## Integration with Project Definitions

Tilesets are managed within the `Definitions` class of a project, which provides methods for:

- Creating tilesets
- Duplicating and pasting tilesets
- Removing tilesets
- Accessing tilesets by ID or name
- Sorting tilesets

This integration ensures that tilesets are properly synchronized with other project elements.

Sources: [src/electron.renderer/data/Definitions.hx:8-10](), [src/electron.renderer/data/Definitions.hx:560-681]()

---

# Page: Auto-Layers

# Auto-Layers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/assets/tpl/ruleEditor.html
- app/assets/tpl/rulesWizard.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/version.txt
- res/atlas/icons.aseprite
- src/docGenerator/DocGenerator.hx
- src/electron.renderer/data/def/AutoLayerRuleDef.hx
- src/electron.renderer/form/input/BoolInput.hx
- src/electron.renderer/ui/RulePatternEditor.hx
- src/electron.renderer/ui/modal/dialog/RuleEditor.hx
- src/electron.renderer/ui/modal/dialog/RuleGroupRemap.hx
- src/electron.renderer/ui/modal/dialog/RulesWizard.hx
- tests/atlas/grassAndDirt.aseprite
- tests/grassAndDirt.ldtk

</details>



Auto-Layers are a powerful feature in LDtk that automatically generate tile visuals based on rules applied to patterns in another layer (typically an IntGrid layer). This enables efficient level design by automating the process of placing tiles according to logical patterns.

For information about manually placed tiles, see [Tilesets](#2.6). For general information about different layer types, see [Layers](#2.3).

## 1. Overview

Auto-Layers solve the problem of manually placing repetitive tiles for visual representation by automatically generating tiles based on defined rules. They create a visual layer that is derived from an underlying source layer.

```mermaid
graph TD
    subgraph "Auto-Layer Rule Definition"
        RuleDef["AutoLayerRuleDef"]
        Pattern["Pattern Matrix"]
        TileSelection["TileRect Selection"]
        RuleEditor["Rule Editor"]
        RulesWizard["Rules Wizard"]
    end
    
    subgraph "Rule Application"
        IntGridLayer["IntGrid Layer"] --> RuleMatching["Rule Matching"]
        RuleMatching --> TileGeneration["Tile Generation"]
        TileGeneration --> AutoLayerTiles["AutoLayer Tiles"]
    end
    
    RuleDef --> Pattern
    RuleDef --> TileSelection
    RulesWizard --> RuleDef
    RuleEditor --> RuleDef
    
    Pattern --> RuleMatching
    TileSelection --> TileGeneration
```

Sources: [docs/JSON_DOC.md:115-116](), [src/electron.renderer/data/def/AutoLayerRuleDef.hx:3-42]()

Key benefits include:
- Automatic visual updates when the source layer changes
- Consistent tile placement based on defined rules 
- Separation of logical structure (e.g., collision data) from visual representation
- Reduced manual tile placement work

## 2. Core Components

The Auto-Layer system consists of these key components:

```mermaid
classDiagram
    class AutoLayer {
        +identifier: String
        +autoSourceLayerDefUid: Int
        +tilesetDefUid: Int
        +autoRuleGroups: Array~AutoLayerRuleGroup~
    }
    
    class AutoLayerRuleGroup {
        +uid: Int
        +name: String
        +active: Boolean
        +isOptional: Boolean
        +rules: Array~AutoLayerRuleDef~
    }
    
    class AutoLayerRuleDef {
        +uid: Int
        +active: Boolean
        +size: Int
        +pattern: Array~Int~
        +tileRectsIds: Array~Array~Int~~
        +chance: Float
        +breakOnMatch: Boolean
        +tileMode: TileMode
        +flipX: Boolean
        +flipY: Boolean
        +perlinActive: Boolean
    }
    
    class TileMode {
        <<enumeration>>
        Single
        Stamp
    }
    
    AutoLayer --> AutoLayerRuleGroup : contains
    AutoLayerRuleGroup --> AutoLayerRuleDef : contains
    AutoLayerRuleDef --> TileMode : uses
```

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:3-42](), [docs/JSON_DOC.md:226-227]()

1. **Source Layer**: Typically an IntGrid layer that provides the data to match patterns against (referenced by `autoSourceLayerDefUid`)
2. **Rule Groups**: Collections of related rules (walls, decorations, etc.)
3. **Rules**: Pattern-matching instructions that determine which tiles to place
4. **Tile Output**: The tiles generated when patterns match

## 3. Rule System

Rules are the core of Auto-Layers. Each rule, defined by `AutoLayerRuleDef`, contains:

```mermaid
graph TD
    subgraph "Rule Components"
        P["Pattern<br>Matrix of integers"] --- C["Conditions<br>chance, perlin, etc."]
        P --- T["Tile Selection<br>tileRectsIds"]
        P --- O["Options<br>flipX, flipY, breakOnMatch"]
        T --- TM["Tile Mode<br>Single or Stamp"]
    end
    
    subgraph "Pattern Values"
        PV1["Positive Values<br>Match specific IntGrid values"]
        PV2["Zero<br>Match empty cells"]
        PV3["Negative Values<br>Don't care/wildcard"]
        PV4["Special Constants<br>AUTO_LAYER_ANYTHING"]
    end
```

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:9-40](), [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:1-30]()

### Pattern Definition

Patterns are defined as a matrix of integers, represented as a 1D array. For example, a 3×3 pattern would be:
```
[0,1,2,
 3,4,5,
 6,7,8]
```

Where each number represents what to match at that position relative to the current cell in the source layer. Special values include:
- Positive values: Match specific IntGrid values
- 0: Match empty cells
- -1: "Don't care" about this cell (wildcard)
- Constants like `AUTO_LAYER_ANYTHING`: Match any non-empty value

### Rule Properties

Key properties of rules include:
- `size`: Dimensions of the pattern (1×1, 3×3, 5×5, etc.)
- `chance`: Probability for the rule to apply (0.0-1.0)
- `breakOnMatch`: Whether to stop checking other rules after a match
- `tileMode`: Single (individual tiles) or Stamp (tile rectangles)
- `flipX`/`flipY`: Allow horizontal/vertical flipping when matching
- `tileRectsIds`: The tile(s) to place when the pattern matches

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:9-40]()

## 4. Rule Application Process

The rule application process follows this sequence:

```mermaid
sequenceDiagram
    participant SL as "Source Layer"
    participant RG as "Rule Groups"
    participant R as "Rules"
    participant T as "Tile Generator"
    
    loop For each cell in source layer
        SL->>RG: Get value at position
        loop For each rule group
            RG->>R: Process rules
            loop For each rule
                R->>R: Check pattern match
                alt Pattern matches and passes chance
                    R->>T: Generate tile(s)
                    alt breakOnMatch is true
                        R-->>RG: Stop checking rules for this cell
                    end
                end
            end
        end
    end
```

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:177-219](), [docs/JSON_DOC.md:115-116]()

During this process:
1. Each cell in the source layer is evaluated
2. For each cell, all applicable rules are checked in order
3. When a rule's pattern matches and passes probability check, the specified tile(s) are generated
4. If a rule has `breakOnMatch=true`, no further rules are checked for that cell

## 5. Advanced Features

### Tile Modes

Auto-Layers support two tile placement modes:
- **Single Mode**: Places individual tiles (default)
- **Stamp Mode**: Places rectangles of tiles as a single unit

Stamp mode is useful for complex structures that should be kept together, like multi-tile decorations or complex terrain features.

Sources: [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:106-147]()

### Optional Rules

Rules can be marked as optional using the `isOptional` flag in rule groups:

```mermaid
graph TD
    LDef["Layer Definition"] --> |"defines"| RG["Rule Groups"]
    RG --> |"contains"| OPT["Optional Rules<br>isOptional=true"]
    RG --> |"contains"| REQ["Required Rules<br>isOptional=false"]
    
    LInst["Layer Instance"] --> |"references"| LDef
    LInst --> |"selectively enables<br>via optionalRules array"| OPT
    LInst --> |"always uses"| REQ
```

Optional rules can be enabled/disabled per layer instance through the `optionalRules` array, which contains UIDs of enabled optional rules.

Sources: [docs/JSON_DOC.md:127-128]()

### Perlin Noise Integration

Rules can use Perlin noise to add variation by setting `perlinActive` to true:

```mermaid
graph LR
    R["Rule"] --> |"has"| P["Perlin Settings"]
    P --> PS["perlinSeed"]
    P --> PSC["perlinScale"]
    P --> PO["perlinOctaves"]
    P --> |"modifies"| CH["Rule Application Chance"]
```

Perlin noise provides coherent randomness for more natural-looking rule application, especially useful for scattered decorations or terrain variations.

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:36-40](), [src/electron.renderer/data/def/AutoLayerRuleDef.hx:84-93]()

### Special Placement Options

Additional options for fine-tuning rule application include:
- Checker mode (`checker` property): Apply rules in alternating patterns
- Position offsets (`xOffset`, `yOffset`, etc.): Shift where tiles are placed
- Random offsets (`tileRandomXMin`, etc.): Add small randomized positioning
- Modulo constraints (`xModulo`, `yModulo`): Apply rules at regular intervals

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:22-31]()

## 6. Rule Creation Tools

LDtk provides tools to help create Auto-Layer rules:

### Rule Editor

The rule editor is a UI for manually creating and editing rules:

```mermaid
graph TD
    RE["Rule Editor"] --> PS["Pattern Selection"]
    RE --> TS["Tile Selection"]
    RE --> OP["Options Configuration"]
    RE --> PR["Preview"]
```

The rule editor allows detailed control over all rule properties, including pattern definition, tile selection, and various options.

Sources: [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:1-54]()

### Rules Wizard

The rules wizard provides templates for common patterns like walls:

```mermaid
graph TD
    RW["Rules Wizard"] --> |"offers"| WT["Wall Templates"]
    WT --> WF["Wall Fragments<br>corners, straight sections, etc."]
    RW --> |"generates"| AR["Auto-Generated Rules"]
```

The wizard simplifies the creation of complex rule sets by automatically generating appropriate patterns and tile selections.

Sources: [src/electron.renderer/ui/modal/dialog/RulesWizard.hx:5-15]()

## 7. Best Practices

Based on the implementation and sample files:

1. **Organization**:
   - Group related rules together (walls, floors, decorations)
   - Use clear naming for rule groups
   - Keep essential structural rules separated from decorative ones

2. **Rule Creation**:
   - Use the Rules Wizard for common patterns
   - Start with essential structural rules before adding details
   - Keep rule patterns as simple as possible

3. **Optimization**:
   - Use `breakOnMatch` to prevent unnecessary rule checks
   - Limit the use of Perlin noise to where it's needed
   - Use the smallest pattern size that works for your needs

4. **Troubleshooting**:
   - Test rules with simple setups
   - Check rule order when unexpected results occur
   - Remember that later rules may be blocked by earlier ones with `breakOnMatch`

Sources: [app/extraFiles/samples/AutoLayers_1_basic.ldtk](), [app/extraFiles/samples/AutoLayers_2_stamps.ldtk](), [app/extraFiles/samples/Typical_2D_platformer_example.ldtk]()

---

# Page: User Interface

# User Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/css/app.min.css
- app/assets/css/app.scss
- app/assets/tpl/editAllAutoLayerRules.html
- app/assets/tpl/editLayerDefs.html
- app/assets/tpl/help.html
- app/assets/tpl/pages/editor.html
- app/assets/tpl/pages/home.html
- doc.hxml
- docs/CHANGELOG.md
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



This document provides an overview of the LDtk user interface system, explaining its architecture, core components, and interaction patterns. It covers the high-level UI organization and relationships between major UI subsystems. For more specific information about the editor interface, see [Editor UI](#3.1), for details about forms and panels see [Forms and Panels](#3.2), and for the tool system see [Tool System](#3.3).

## UI Architecture Overview

LDtk's user interface is built on an event-driven architecture with several key layers of components that work together to create a responsive editing experience.

```mermaid
flowchart TD
    subgraph "Application Structure"
        App["App (Main Application)"]
        Page["Page (Base UI Container)"]
        Editor["Editor (Main Editor Page)"]
        Home["Home (Start Page)"]
        CrashReport["CrashReport (Error Page)"]
        
        App --> Page
        Page --> Editor
        Page --> Home
        Page --> CrashReport
    end

    subgraph "UI Components"
        MainPanel["Main Panel"]
        ToolPalette["Tool Palette"]
        InstancePanel["Instance Panel"]
        LayerList["Layer List"]
        
        Modal["Modal System"]
        ContextMenu["Context Menus"]
        Forms["Forms & Inputs"]
        CommandPalette["Command Palette"]
        
        Editor --> MainPanel
        Editor --> ToolPalette
        Editor --> InstancePanel
        Editor --> LayerList
        Editor --> Modal
        Editor --> ContextMenu
        Editor --> CommandPalette
    end

    subgraph "Rendering System"
        LevelRender["Level Renderer"]
        WorldRender["World Renderer"]
        Camera["Camera"]
        Rulers["Rulers"]
        
        Editor --> LevelRender
        Editor --> WorldRender
        Editor --> Camera
        Editor --> Rulers
    end

    subgraph "Event System"
        GlobalEventDispatcher["Global Event Dispatcher"]
        Editor <--> GlobalEventDispatcher
        LevelRender <-- "Updates" --> GlobalEventDispatcher
        WorldRender <-- "Updates" --> GlobalEventDispatcher
        MainPanel <-- "Updates" --> GlobalEventDispatcher
    end
```

Sources: [src/electron.renderer/page/Editor.hx:1-596](), [src/electron.renderer/App.hx:1-189](), [src/electron.renderer/display/LevelRender.hx:1-67]()

## Page and Window Structure

LDtk is built with Electron and follows a multi-page application structure, with distinct pages for different application states:

1. **Home** - The start page showing recent projects and samples
2. **Editor** - The main editor interface for working with projects
3. **CrashReport** - Error reporting interface when problems occur

Each page has a specific layout and set of components, with the Editor being the most complex.

```mermaid
flowchart TD
    subgraph "Window Structure"
        direction TB
        AppWindow["Electron Window"]
        AppBody["Body (DOM Root)"]
        PageContainer["Page Container"]
        
        AppWindow --> AppBody
        AppBody --> PageContainer
        
        PageContainer --> HomeContent["Home Content"]
        PageContainer --> EditorContent["Editor Content"]
        PageContainer --> CrashContent["Crash Report Content"]
    end
    
    subgraph "Editor Structure"
        direction TB
        EditorContent --> Canvas["WebGL Canvas"]
        EditorContent --> MainPanel["Main Panel (Left)"]
        EditorContent --> EditOptions["Editing Options (Top)"]
        EditorContent --> InstancePanel["Instance Panel (Right)"]
        
        MainPanel --> LayerList["Layer List"]
        MainPanel --> ToolPalette["Tool Palette"]
        
        Canvas --> LevelView["Level View"]
        Canvas --> WorldView["World View"]
    end
```

Sources: [app/assets/tpl/pages/editor.html:1-19](), [app/assets/tpl/pages/home.html:1-16](), [src/electron.renderer/page/Home.hx:1-85](), [src/electron.renderer/page/Editor.hx:1-96]()

## Event System

LDtk uses a global event system to coordinate UI updates and respond to user actions and data changes. This event-driven architecture enables loose coupling between components.

```mermaid
flowchart LR
    subgraph "Event Sources"
        UserInput["User Input\n(Mouse/Keyboard)"]
        DataChanges["Data Changes\n(Project/Level/Layer)"]
        ToolActions["Tool Actions"]
        SystemEvents["System Events"]
    end
    
    subgraph "Event Dispatcher"
        GlobalEvents["GlobalEventDispatcher"]
    end
    
    subgraph "Event Handlers"
        Editor["Editor"]
        LevelRender["LevelRender"]
        WorldRender["WorldRender"]
        Panels["UI Panels"]
        Tools["Tool System"]
    end
    
    UserInput --> GlobalEvents
    DataChanges --> GlobalEvents
    ToolActions --> GlobalEvents
    SystemEvents --> GlobalEvents
    
    GlobalEvents --> Editor
    GlobalEvents --> LevelRender
    GlobalEvents --> WorldRender
    GlobalEvents --> Panels
    GlobalEvents --> Tools
```

Key event types include:
- **ViewportChanged** - Camera movement/zoom
- **ProjectSelected/Changed** - Project data updates
- **LevelSelected/Changed** - Level editing events
- **LayerEvents** - Layer definition and instance changes
- **EntityEvents** - Entity definition and instance changes
- **ToolEvents** - Tool selection and option changes

Sources: [src/electron.renderer/EditorTypes.hx:1-96](), [src/electron.renderer/page/Editor.hx:27-34](), [src/electron.renderer/display/LevelRender.hx:73-234]()

## Modal and Dialog System

LDtk has a comprehensive modal dialog system for displaying forms, panels, menus, and other UI elements. The modal system is designed to be stackable, allowing multiple modals to be open simultaneously.

```mermaid
classDiagram
    class Modal {
        +jModalAndMask: jQuery
        +jContent: jQuery
        +jFooter: jQuery
        +open()
        +close()
    }
    
    class Panel {
        +jPanel: jQuery
        +linkToButton()
    }
    
    class ContextMenu {
        +addAction()
        +addSeparator()
        +addTitle()
    }
    
    class Dialog {
        +buttons: Array
        +setAnchor()
    }
    
    class CommandPalette {
        +searchElements: Array
        +onSelect()
    }
    
    Modal <|-- Panel
    Modal <|-- ContextMenu
    Modal <|-- Dialog
    Modal <|-- CommandPalette
    
    class EditLayerDefs {
        +updateList()
        +select()
    }
    
    class EditAllAutoLayerRules {
        +updateFullPanel()
        +onCreateRule()
    }
    
    Panel <|-- EditLayerDefs
    Panel <|-- EditAllAutoLayerRules
```

The modal system provides:
- **Panels** - Non-modal interface panels for editing
- **ContextMenus** - Right-click menus for context-specific actions
- **Dialogs** - Confirmation and input dialogs
- **CommandPalette** - Global search and command interface

Sources: [src/electron.renderer/ui/modal/panel/EditLayerDefs.hx:1-68](), [src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx:1-86](), [src/electron.renderer/ui/modal/ContextMenu.hx:1-26](), [src/electron.renderer/ui/CommandPalette.hx:1-19]()

## Main Editor UI Components

The editor interface consists of several key UI regions:

1. **Main Panel** (left side) - Contains the layer list and tool palette
2. **Editing Options** (top) - Contextual options for the current tool
3. **Instance Panel** (right side) - For editing selected instances
4. **Canvas** - The main editing area with level or world view

```mermaid
flowchart TD
    subgraph "Editor UI Structure"
        direction LR
        MainPanel["Main Panel\n(Left)"]
        EditOptions["Editing Options\n(Top)"]
        Canvas["Canvas\n(Center)"]
        InstancePanel["Instance Panel\n(Right)"]
        
        subgraph "Main Panel Components"
            MainButtons["Main Buttons"]
            LayerList["Layer List"]
            ToolPalette["Tool Palette"]
            
            MainPanel --> MainButtons
            MainPanel --> LayerList
            MainPanel --> ToolPalette
        end
        
        subgraph "Canvas Components"
            LevelView["Level View"]
            WorldView["World View"]
            
            Canvas --> LevelView
            Canvas --> WorldView
        end
        
        subgraph "Instance Panel Components"
            EntityEditor["Entity Editor"]
            LevelEditor["Level Editor"]
            LayerEditor["Layer Editor"]
            
            InstancePanel --> EntityEditor
            InstancePanel --> LevelEditor
            InstancePanel --> LayerEditor
        end
    end
```

The main panel can be toggled between normal and "zen" modes (using the TAB key), allowing for more canvas space when needed.

Sources: [app/assets/tpl/pages/editor.html:1-19](), [src/electron.renderer/page/Editor.hx:14-66]()

## Rendering System

LDtk's UI includes a sophisticated rendering system for displaying levels and worlds. The rendering system consists of multiple layers:

```mermaid
flowchart TD
    subgraph "Rendering Hierarchy"
        direction TB
        Root["Root Container"]
        
        Root --> BgLayer["Background Layer"]
        Root --> MainLayer["Main Layer"]
        Root --> UILayer["UI Layer"]
        Root --> TopLayer["Top Layer"]
        
        BgLayer --> BgColor["Background Color"]
        BgLayer --> BgImage["Background Image"]
        
        MainLayer --> LayersWrapper["Layers Wrapper"]
        LayersWrapper --> LayerRenders["Layer Renders"]
        
        UILayer --> Bounds["Level Bounds"]
        UILayer --> Grid["Grid"]
        UILayer --> Rulers["Rulers"]
        
        TopLayer --> Cursor["Cursor"]
        TopLayer --> Temp["Temporary Graphics"]
    end
```

The rendering system is optimized with an invalidation mechanism that only redraws parts of the UI that have changed.

Sources: [src/electron.renderer/display/LevelRender.hx:40-66](), [src/electron.renderer/page/Editor.hx:49-102]()

## UI Styling System

LDtk has a comprehensive CSS-based styling system that defines the visual appearance of all UI components. The styling is organized in the `app.scss` file and includes definitions for:

- **Colors and themes** - Base colors and visual theme
- **Typography** - Fonts and text styles
- **Components** - Buttons, inputs, lists, etc.
- **Icons** - Vector icons for UI elements
- **Animations** - Visual feedback and transitions

A notable feature is the icon system, which provides a large set of built-in icons that are used throughout the interface.

Sources: [app/assets/css/app.scss:1-200]()

## UI Interaction Patterns

LDtk's UI is designed around several consistent interaction patterns:

1. **Tool-based editing** - Select a tool, then interact with the canvas
2. **Context menus** - Right-click for context-specific actions
3. **Command palette** - Global search and commands (CTRL+F)
4. **Keyboard shortcuts** - For common actions
5. **Drag and drop** - For arranging UI elements and level content

```mermaid
flowchart LR
    subgraph "User Input Flow"
        direction LR
        Input["User Input"]
        
        Input --> MouseInput["Mouse Input"]
        Input --> KeyboardInput["Keyboard Input"]
        
        MouseInput --> ClickHandling["Click Handling"]
        MouseInput --> DragHandling["Drag Handling"]
        MouseInput --> WheelHandling["Wheel Handling"]
        
        KeyboardInput --> ShortcutHandling["Shortcut Handling"]
        KeyboardInput --> ToolNavigation["Tool Navigation"]
        
        ClickHandling --> ToolAction["Tool Action"]
        ClickHandling --> UIInteraction["UI Interaction"]
        
        DragHandling --> CanvasPanning["Canvas Panning"]
        DragHandling --> ElementMoving["Element Moving"]
        
        WheelHandling --> Zooming["Zooming"]
        
        ShortcutHandling --> CommandExecution["Command Execution"]
        ToolNavigation --> ToolCycling["Tool Cycling (WASD)"]
    end
```

Sources: [src/electron.renderer/App.hx:192-230](), [src/electron.renderer/page/Editor.hx:518-594]()

## Help System

LDtk includes an integrated help system accessible from various parts of the UI:

1. **Tooltips** - Hover tooltips for UI elements
2. **Contextual help** - Help buttons in panels
3. **Help page** - Comprehensive help reference
4. **Online documentation links** - Links to web documentation

```mermaid
flowchart TD
    subgraph "Help System Components"
        direction TB
        HelpButton["Help Button"]
        HelpPage["Help Page"]
        Tooltips["Tooltips"]
        ContextualHelp["Contextual Help"]
        OnlineLinks["Online Documentation Links"]
        
        HelpButton --> HelpPage
        HelpPage --> OnlineLinks
        ContextualHelp --> OnlineLinks
    end
```

The help page includes keyboard shortcut references, video tutorials, and links to external resources.

Sources: [app/assets/tpl/help.html:1-39]()

## UI Adaptability

LDtk's UI can adapt to different workflows and preferences:

1. **Zen Mode** - Toggle with TAB to hide panels for more canvas space
2. **Customizable panels** - Resize and adjust panels
3. **Tool options** - Configure tool behavior
4. **View options** - Control grid, opacity, and other visual settings

These adaptability features allow users to optimize the interface for their specific workflows.

Sources: [src/electron.renderer/page/Editor.hx:160-226]()

## Conclusion

LDtk's user interface is a comprehensive system built on a flexible, event-driven architecture. It combines efficient rendering with responsive interaction patterns to create a powerful level editing experience. The modular design with loosely coupled components allows the system to scale while maintaining good performance.

For more detailed information on specific UI subsystems, refer to the following pages:
- [Editor UI](#3.1) - Details on the main editor interface
- [Forms and Panels](#3.2) - In-depth look at the form system
- [Tool System](#3.3) - Explanation of the tool interaction model
- [Help System](#3.4) - Documentation on the help and tooltips

---

# Page: Editor UI

# Editor UI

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



This page documents the main user interface components of the LDtk editor and how they interact. It covers the layout structure, canvas rendering, and major UI elements. For specific editing tools and their functionality, see [Tool System](#3.3), and for details about forms and panels, see [Forms and Panels](#3.2).

## Main Editor Layout

The LDtk editor interface is organized into several key regions:

```mermaid
graph TD
    subgraph "Editor Interface"
        MainPanel["Main Panel"]
        Canvas["Canvas/Editing Area"]
        EditOptions["Editing Options Bar"]
        MainPalette["Tool Palette"]
        Instance["Instance Panel"]
    end

    MainPanel --> ProjectButton["Project Settings Button"]
    MainPanel --> WorldButton["World Button"]
    MainPanel --> EditLevelButton["Edit Level Button"]
    MainPanel --> EditLayersButton["Edit Layers Button"]
    MainPanel --> EditEntitiesButton["Edit Entities Button"]
    MainPanel --> EditTilesetsButton["Edit Tilesets Button"]
    MainPanel --> EditEnumsButton["Edit Enums Button"]
    MainPanel --> HelpButton["Help Button"]
    MainPanel --> SettingsButton["Settings Button"]

    Canvas --> LevelContent["Level Content"]
    Canvas --> WorldContent["World Content"]
    Canvas --> Cursor["Cursor"]
    Canvas --> Grid["Grid"]
    Canvas --> Rulers["Rulers"]

    EditOptions --> ViewOptions["View Options"]
    EditOptions --> ToolOptions["Active Tool Options"] 

    MainPalette --> LayerList["Layer List"]
    MainPalette --> ToolPalette["Active Tool Palette"]

    Instance --> InstanceEditor["Selected Instance Editor"]
```

The editor UI is structured as a single-page application with different interactive regions, each responsible for specific editing functions. The main container is organized as a set of nested panels with specialized purposes.

Sources: 
- [app/assets/tpl/pages/editor.html:1-22]()
- [src/electron.renderer/page/Editor.hx:3-163]()

### Main Panel

The main panel is the top toolbar containing buttons for accessing different panels and functions:

- **Project Settings**: Opens the project configuration panel
- **World**: Toggles between world view and level view
- **Edit Level**: Opens the level properties panel
- **Edit Layers**: Opens the layer definitions panel
- **Edit Entities**: Opens the entity definitions panel
- **Edit Tilesets**: Opens the tileset management panel
- **Edit Enums**: Opens the enum definitions panel
- **Help**: Provides access to documentation
- **Settings**: Opens the application settings

This panel serves as the primary navigation hub for accessing all the major editing features of LDtk.

Sources:
- [src/electron.renderer/page/Editor.hx:174-212]()
- [app/assets/tpl/pages/editor.html:12-22]()

### Canvas Area

The canvas is the central editing area where levels and worlds are displayed and edited. It contains:

- The rendered level or world content
- Visual aids like grid and rulers
- The cursor for interaction feedback
- Editing tools visual feedback

The canvas handles all direct manipulation of level elements and provides visual feedback during editing operations.

Sources:
- [src/electron.renderer/page/Editor.hx:48-54]()
- [src/electron.renderer/display/LevelRender.hx:12-66]()

### Editing Options Bar

The editing options bar provides context-sensitive controls based on the current editing mode and selected tool. It dynamically updates to show relevant options for the active tool or view mode.

Sources:
- [app/assets/tpl/pages/editor.html:18-19]()
- [src/electron.renderer/page/Editor.hx:216-226]()

### Tool Palette and Layer List

The left sidebar contains:

- List of layers in the current level 
- Tool-specific palette (tiles, entities, etc.)
- Context-sensitive options for the selected layer or tool

This area adapts based on the current editing context and provides the primary tools for manipulating level content.

Sources:
- [src/electron.renderer/page/Editor.hx:7-10]()

### Instance Panel

When an entity or other element is selected, the instance panel displays properties and fields for that specific instance, allowing direct editing of its attributes.

Sources:
- [src/electron.renderer/ui/EntityInstanceEditor.hx:1-10]()

## Rendering System

LDtk uses a multi-layered rendering system to display levels and worlds:

```mermaid
graph TD
    subgraph "Editor Rendering System"
        Camera["Camera"]
        WorldRender["WorldRender"]
        LevelRender["LevelRender"]
        Rulers["Rulers"]
    end

    Camera --> ViewportManagement["Viewport Management"]
    Camera --> ZoomControl["Zoom Control"]
    Camera --> PanControl["Pan Control"]

    WorldRender --> WorldBackground["World Background"]
    WorldRender --> WorldGrid["World Grid"]
    WorldRender --> LevelPreviewRendering["Level Preview Rendering"]
    WorldRender --> WorldBounds["World Bounds"]

    LevelRender --> LayerRendering["Layer Rendering"]
    LevelRender --> GridRendering["Grid Rendering"]
    LevelRender --> EntityRendering["Entity Rendering"]
    LevelRender --> TileRendering["Tile Rendering"]

    LayerRenders["LayerRenders Map"] --> LevelRender
    WorldLevels["WorldLevels Map"] --> WorldRender
```

The rendering system is composed of several specialized components that work together to display the current editing context.

Sources:
- [src/electron.renderer/display/WorldRender.hx:23-97]()
- [src/electron.renderer/display/LevelRender.hx:12-66]()
- [src/electron.renderer/page/Editor.hx:50-54]()

### Camera System

The camera manages the viewport and handles user navigation through the level:

- Controls zoom level and pan position
- Manages the visible area of the world or level
- Handles transitions between different views
- Provides methods for fitting content to the viewport

Sources:
- [src/electron.renderer/page/Editor.hx:50]()

### Level Rendering

The `LevelRender` class handles rendering of individual levels:

- Manages layer rendering based on visibility and z-order
- Renders the grid, background, and bounds
- Handles invalidation and re-rendering when content changes
- Supports asynchronous rendering for performance

The level rendering system uses an invalidation mechanism to optimize redraws, only updating parts of the level that have changed.

Sources:
- [src/electron.renderer/display/LevelRender.hx:12-119]()

### World Rendering

The `WorldRender` class handles the world view, showing multiple levels in their relative positions:

- Renders level previews at their world positions
- Displays world grid and bounds
- Manages world depth layers (for multi-depth worlds)
- Provides visual feedback for level manipulation

Sources:
- [src/electron.renderer/display/WorldRender.hx:23-97]()

## UI Elements and Features

### Zen Mode

LDtk provides a "Zen Mode" (previously called "Compact Mode") that hides interface elements to maximize the editing area:

- Toggle with the `TAB` key
- Automatically hides the left panel
- Shows the panel temporarily when hovering near the edge
- Focuses attention on the canvas

Sources:
- [src/electron.renderer/page/Editor.hx:57]()
- [docs/CHANGELOG.md:141-149]()

### Grid System

The grid provides visual guidance for precise placement:

- Customizable grid size per layer
- Toggle with view options
- Adapts to zoom level for optimal visibility
- Shows both world grid and level grid in world view

Sources:
- [src/electron.renderer/display/LevelRender.hx:29]()
- [src/electron.renderer/display/WorldRender.hx:44-46]()

### Notifications and Status Information

The editor provides various forms of status feedback:

- Permanent notifications (top of screen)
- Mini notifications (bottom left)
- Update notifications (top right)
- Mouse coordinates display

These elements provide contextual information to help guide the user during editing.

Sources:
- [src/electron.renderer/page/Editor.hx:229-280]()
- [app/assets/css/app.scss:404-433]()

### Mouse Interaction

The editor provides visual feedback for mouse interactions:

- Custom cursors for different tools and operations
- Highlighting of elements under the cursor
- Coordinate display for precise positioning
- Drag and drop operations for moving elements

Sources:
- [src/electron.renderer/page/Editor.hx:101-102]()
- [src/electron.renderer/Tool.hx:1-4]()

## Interface Look and Feel

The LDtk editor uses a dark theme with accent colors to highlight interactive elements:

```mermaid
graph TD
    subgraph "UI Styling"
        Colors["Color Scheme"]
        Typography["Typography"]
        Controls["UI Controls"]
        Icons["Icon System"]
    end

    Colors --> DarkBackground["Dark Background (#1e2229)"]
    Colors --> AccentColor["Accent Color (Orange #ffcc00)"]
    Colors --> HighlightColor["Highlight Color (Green #79dd8a)"]
    Colors --> ErrorColor["Error Color (Red #e34d00)"]

    Typography --> RobotoFont["Roboto Font"]
    Typography --> Headings["Hierarchical Headings"]
    Typography --> Labels["Form Labels"]

    Controls --> Buttons["Buttons"]
    Controls --> Forms["Form Controls"]
    Controls --> Lists["List Views"]
    Controls --> Panels["Panels & Windows"]

    Icons --> Standard["Standard Icons"]
    Icons --> Layer["Layer Type Icons"]
    Icons --> Field["Field Type Icons"]
    Icons --> Tool["Tool Icons"]
```

The UI design follows a consistent theme with standardized components for a cohesive user experience.

Sources:
- [app/assets/css/app.scss:1-57]()
- [app/assets/css/app.scss:1213-1337]()

### Buttons and Controls

LDtk implements a variety of button styles for different contexts:

- Standard action buttons (red)
- Secondary buttons (gray/blue)
- Toggle buttons
- Icon buttons
- Context menu triggers

Each button type has specific styling and behavior appropriate to its function.

Sources:
- [app/assets/css/app.scss:155-342]()

### Lists and Selection

Lists are used throughout the interface for managing collections of items:

- Layer list
- Entity instances
- Tileset selections
- Recent projects
- Filter tags

Lists support selection, searching, and often include contextual actions.

Sources:
- [app/assets/css/app.scss:915-1097]()

### Forms and Fields

Form elements are styled consistently throughout the application:

- Text inputs
- Checkboxes
- Dropdown selects
- Color pickers
- Specialized controls (tile selection, pivot editor)

Forms use a consistent grid layout with labels and values.

Sources:
- [app/assets/css/app.scss:1631-1710]()

## Keyboard Navigation and Shortcuts

LDtk provides extensive keyboard shortcuts for efficient editing:

- Layer selection (number keys 1-9, F1-F10)
- Tool shortcuts (various letter keys)
- Navigation shortcuts (WASD or arrow keys)
- View shortcuts (space to fit view)
- Command palette (CTRL+P or CMD+P)
- UI toggles (tab for zen mode)

Keyboard shortcuts are designed to minimize the need for mouse interaction during editing.

Sources:
- [src/electron.renderer/page/Editor.hx:550-594]()
- [src/electron.renderer/App.hx:192-270]()

## Command Palette

LDtk features a command palette for quick access to functions:

- Access with CTRL+P or CMD+P
- Search for commands by name
- Execute actions without navigating menus
- Context-sensitive command filtering

The command palette provides an efficient alternative to navigating through UI components.

Sources:
- [src/electron.renderer/page/Editor.hx:642-650]()

## Integration with External Systems

The editor UI provides integration points with external systems:

- Project file loading/saving
- Image importing for tilesets
- Updates notification and installation
- External file watching for hot-reloading
- Command execution for custom workflows

These integrations allow the editor to work seamlessly with external resources and tools.

Sources:
- [src/electron.renderer/App.hx:301-397]()
- [src/electron.renderer/page/Editor.hx:311-372]()

## Key UI Interactions

```mermaid
sequenceDiagram
    participant User
    participant Canvas
    participant Tool
    participant Layer
    participant Panel
    
    User->>Canvas: Click on element
    Canvas->>Tool: Activate tool
    Tool->>Layer: Modify layer content
    Layer->>Canvas: Update rendering
    User->>Panel: Edit properties
    Panel->>Layer: Update instance data
    Layer->>Canvas: Update rendering
```

The interaction flow illustrates how user actions propagate through the UI components to update the level content and rendering.

Sources:
- [src/electron.renderer/Tool.hx:1-6]()
- [src/electron.renderer/page/Editor.hx:78-82]()

## Event System

LDtk uses a global event system to coordinate UI updates:

```mermaid
graph TD
    subgraph "Event System"
        GlobalEventDispatcher["GlobalEventDispatcher"]
        Editor["Editor"]
        WorldRender["WorldRender"]
        LevelRender["LevelRender"]
        Panels["UI Panels"]
        Tools["Editing Tools"]
    end

    Editor --"emits"--> GlobalEventDispatcher
    Tools --"emits"--> GlobalEventDispatcher
    
    GlobalEventDispatcher --"notifies"--> WorldRender
    GlobalEventDispatcher --"notifies"--> LevelRender
    GlobalEventDispatcher --"notifies"--> Panels
    GlobalEventDispatcher --"notifies"--> Editor
```

The event system decouples UI components, allowing them to respond to changes without direct dependencies.

Sources:
- [src/electron.renderer/page/Editor.hx:28-29]()
- [src/electron.renderer/EditorTypes.hx:2-57]()

## Conclusion

The LDtk Editor UI is a sophisticated system designed for efficient level editing. It combines multiple specialized components that work together to provide a responsive and intuitive editing experience. The interface adapts to different editing contexts and provides appropriate tools and feedback for each scenario.

Key strengths of the editor UI include:
- Flexible rendering system for both level and world editing
- Comprehensive tool system for different editing operations
- Consistent design language across all UI components
- Efficient keyboard shortcuts and command palette
- Extensible event system for coordinating UI updates

This architecture allows LDtk to provide a powerful yet accessible interface for level design across a wide range of game types.

---

# Page: Forms and Panels

# Forms and Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/editEntityDefs.html
- app/assets/tpl/editEnumDefs.html
- app/assets/tpl/editTilesetDefs.html
- app/assets/tpl/fieldDefsForm.html
- src/electron.renderer/data/Clipboard.hx
- src/electron.renderer/data/Definitions.hx
- src/electron.renderer/data/def/AutoLayerRuleGroupDef.hx
- src/electron.renderer/data/def/EntityDef.hx
- src/electron.renderer/data/def/EnumDef.hx
- src/electron.renderer/data/def/FieldDef.hx
- src/electron.renderer/data/def/TilesetDef.hx
- src/electron.renderer/data/inst/EntityInstance.hx
- src/electron.renderer/data/inst/FieldInstance.hx
- src/electron.renderer/display/EntityRender.hx
- src/electron.renderer/display/FieldInstanceRender.hx
- src/electron.renderer/ui/FieldDefsForm.hx
- src/electron.renderer/ui/FieldInstancesForm.hx
- src/electron.renderer/ui/modal/panel/EditEntityDefs.hx
- src/electron.renderer/ui/modal/panel/EditEnumDefs.hx
- src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx

</details>



This document describes the UI forms and panels system in LDtk, which enables users to create and edit project definitions and instances through specialized interfaces. These components handle editing entity properties, fields, tilesets, enums, and other project elements.

For information about the editor's main UI components, see [Editor UI](#3.1). For information on the tool system used for level editing, see [Tool System](#3.3).

## Overview

The Forms and Panels system in LDtk consists of two primary components:

1. **Forms**: Reusable UI components that allow editing properties of various data objects
   - `FieldInstancesForm`: For editing field values in entity instances or levels
   - `FieldDefsForm`: For defining field metadata for entities or levels

2. **Panels**: Modal dialog windows that contain forms and other UI elements
   - `EditEntityDefs`: For managing entity definitions 
   - `EditTilesetDefs`: For managing tileset definitions
   - `EditEnumDefs`: For managing enum definitions

These components work together to provide a comprehensive interface for editing all aspects of an LDtk project.

```mermaid
graph TD
    subgraph "UI Components"
        Panel["ui.modal.Panel"]
        EditEntityDefs["ui.modal.panel.EditEntityDefs"]
        EditTilesetDefs["ui.modal.panel.EditTilesetDefs"] 
        EditEnumDefs["ui.modal.panel.EditEnumDefs"]
        
        FieldDefsForm["ui.FieldDefsForm"]
        FieldInstancesForm["ui.FieldInstancesForm"]
        
        Panel --> EditEntityDefs
        Panel --> EditTilesetDefs
        Panel --> EditEnumDefs
        
        EditEntityDefs --> FieldDefsForm
    end
    
    subgraph "Data Model"
        EntityDef["data.def.EntityDef"]
        TilesetDef["data.def.TilesetDef"]
        EnumDef["data.def.EnumDef"]
        FieldDef["data.def.FieldDef"]
        
        EntityInstance["data.inst.EntityInstance"]
        FieldInstance["data.inst.FieldInstance"]
        
        EntityDef --> |"contains"|FieldDef
        EntityInstance --> |"contains"|FieldInstance
        FieldDef --> |"defines"|FieldInstance
    end
    
    EditEntityDefs <--> EntityDef
    EditTilesetDefs <--> TilesetDef
    EditEnumDefs <--> EnumDef
    FieldDefsForm <--> FieldDef
    FieldInstancesForm <--> FieldInstance
```

Sources:
- [src/electron.renderer/ui/FieldInstancesForm.hx](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/FieldInstancesForm.hx)
- [src/electron.renderer/ui/FieldDefsForm.hx](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/FieldDefsForm.hx)
- [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/modal/panel/EditEntityDefs.hx)
- [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx)
- [src/electron.renderer/ui/modal/panel/EditEnumDefs.hx](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/modal/panel/EditEnumDefs.hx)

## Form Components

### FieldInstancesForm

The `FieldInstancesForm` is responsible for editing actual field values within an entity instance or level. It dynamically creates the appropriate UI controls based on field types.

**Key features:**
- Supports all field types (Int, Float, String, Text, Bool, Color, Enum, Point, Path, EntityRef, Tile)
- Handles array fields (multiple values per field)
- Displays default values and allows overriding them
- Provides field-specific UI elements (color pickers, tile selectors, point editors, etc.)

```mermaid
graph TD
    subgraph "FieldInstancesForm Structure"
        FIF["FieldInstancesForm"]
        FIF --> |"creates"|FormFields["HTML Form Elements"]
        FIF --> |"manages"|UseDefault["Default Value Logic"]
        FIF --> |"supports"|ArrayMgmt["Array Field Management"]
        
        FormFields --> IntInput["Int/Float Inputs"]
        FormFields --> TextInput["String/Text Inputs"]
        FormFields --> ColorPicker["Color Picker"]
        FormFields --> EnumSelector["Enum Dropdown"]
        FormFields --> PointEditor["Point Coordinate Editor"]
        FormFields --> FileSelector["Path Selector"]
        FormFields --> EntityRefSelector["Entity Reference Selector"]
        FormFields --> TileSelector["Tile Selector"]
    end
    
    FIF <--> |"edits"|FieldInstance["data.inst.FieldInstance"]
    FieldInstance --> |"refers to"|FieldDef["data.def.FieldDef"]
```

The form's UI generation happens in the `renderForm()` method, which iterates through field definitions and creates appropriate input controls for each field type. The most complex part is in the `createFieldInput()` method [src/electron.renderer/ui/FieldInstancesForm.hx:137-638](), which handles the creation of different input types based on the field's type.

When field values change, the form fires events to update the entity instance and refresh the display.

Sources:
- [src/electron.renderer/ui/FieldInstancesForm.hx:11-953](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/FieldInstancesForm.hx)
- [src/electron.renderer/data/inst/FieldInstance.hx:1-923](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/inst/FieldInstance.hx)

### FieldDefsForm

The `FieldDefsForm` is responsible for creating and editing field definitions for entities or levels. While `FieldInstancesForm` deals with values, this form deals with the metadata that defines those fields.

**Key features:**
- Creates fields of various types
- Sets field properties (identifier, type, default value, constraints, etc.)
- Converts between field types
- Manages field arrays (min/max length)
- Supports reordering, duplicating, and deleting fields

```mermaid
flowchart TD
    subgraph "FieldDefsForm Components"
        FDF["FieldDefsForm"]
        FieldList["Field List UI"]
        FieldProperties["Field Properties UI"]
        
        FDF --> FieldList
        FDF --> FieldProperties
        
        FieldList --> |"select"|CurrentField["Current Field"]
        FieldList --> |"actions"|FieldActions["Add/Remove/Sort Fields"]
        
        FieldProperties --> |"edit"|FieldSettings["Type-specific Settings"]
        FieldProperties --> |"edit"|CommonProps["Common Properties"]
    end
    
    FDF <--> |"edits"|FieldDefArray["Array<FieldDef>"]
    FieldDefArray --> |"belongs to"|Parent["Entity/Level"]
```

The form is typically contained within a panel, such as `EditEntityDefs`. It provides a sidebar list of fields and a form area for editing the selected field's properties.

The most important methods are:
- `updateList()`: Refreshes the field list display [src/electron.renderer/ui/FieldDefsForm.hx:240-322]()
- `updateForm()`: Updates the form based on the selected field [src/electron.renderer/ui/FieldDefsForm.hx:357-792]()
- `onCreateField()`: Handles field creation [src/electron.renderer/ui/FieldDefsForm.hx:103-167]()

Sources:
- [src/electron.renderer/ui/FieldDefsForm.hx:10-792](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/FieldDefsForm.hx)
- [src/electron.renderer/data/def/FieldDef.hx:1-747](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/FieldDef.hx)
- [app/assets/tpl/fieldDefsForm.html:1-317](https://github.com/deepnight/ldtk/blob/master/app/assets/tpl/fieldDefsForm.html)

## Panel Components

Panels are modal windows that contain forms and other UI elements. They extend the base `ui.modal.Panel` class and provide specialized interfaces for editing different types of project definitions.

### EditEntityDefs Panel

The `EditEntityDefs` panel allows users to manage entity definitions. It shows a list of entities and provides a comprehensive form for editing their properties.

**Key features:**
- Lists all entities with filtering and grouping by tags
- Creates, duplicates, and deletes entities
- Edits entity properties (size, color, pivot point, render mode, etc.)
- Contains a `FieldDefsForm` for managing entity fields
- Provides entity visualization

```mermaid
flowchart TD
    subgraph "EditEntityDefs Panel"
        EED["EditEntityDefs"]
        EntityList["Entity List"]
        EntityProps["Entity Properties"]
        FieldsDef["FieldDefsForm"]
        Preview["Entity Preview"]
        
        EED --> EntityList
        EED --> EntityProps
        EED --> FieldsDef
        EED --> Preview
        
        EntityList --> |"select"|CurrentEntity["Current Entity"]
        
        EntityProps --> GeneralProps["General Properties"]
        EntityProps --> RenderProps["Rendering Properties"]
        EntityProps --> SizeProps["Size Properties"]
        EntityProps --> BehaviorProps["Behavior Properties"]
    end
    
    EED <--> |"edits"|EntityDefs["project.defs.entities"]
    CurrentEntity --> |"updates"|FieldsDef
    CurrentEntity --> |"updates"|Preview
```

The panel is initialized using the `editEntityDefs.html` template. When a user selects an entity from the list, the `selectEntity()` method updates all forms and previews to reflect that entity's properties.

Sources:
- [src/electron.renderer/ui/modal/panel/EditEntityDefs.hx:1-690](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/modal/panel/EditEntityDefs.hx)
- [src/electron.renderer/data/def/EntityDef.hx:1-499](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/EntityDef.hx)
- [app/assets/tpl/editEntityDefs.html:1-309](https://github.com/deepnight/ldtk/blob/master/app/assets/tpl/editEntityDefs.html)

### EditTilesetDefs Panel

The `EditTilesetDefs` panel allows users to manage tileset definitions. It provides interfaces for creating and editing tilesets, which are image-based resources used for tile layers and entity rendering.

**Key features:**
- Lists all tilesets
- Creates, duplicates, and deletes tilesets
- Edits tileset properties (image source, grid size, spacing, padding)
- Provides tileset preview with grid overlay
- Supports tagging and categorization of tiles

```mermaid
flowchart TD
    subgraph "EditTilesetDefs Panel"
        ETD["EditTilesetDefs"]
        TilesetList["Tileset List"]
        TilesetProps["Tileset Properties"]
        TileViewer["Tileset Viewer"]
        
        ETD --> TilesetList
        ETD --> TilesetProps
        ETD --> TileViewer
        
        TilesetList --> |"select"|CurrentTileset["Current Tileset"]
        
        TilesetProps --> ImageSource["Image Source"]
        TilesetProps --> GridSettings["Grid Settings"]
        TilesetProps --> TagSettings["Tags Settings"]
    end
    
    ETD <--> |"edits"|TilesetDefs["project.defs.tilesets"]
    CurrentTileset --> |"updates"|TileViewer
```

The panel is initialized using the `editTilesetDefs.html` template. It handles loading and displaying tileset images and provides tools for configuring the tile grid.

Sources:
- [src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx:1-328](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/modal/panel/EditTilesetDefs.hx)
- [src/electron.renderer/data/def/TilesetDef.hx:1-964](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/TilesetDef.hx)
- [app/assets/tpl/editTilesetDefs.html:1-96](https://github.com/deepnight/ldtk/blob/master/app/assets/tpl/editTilesetDefs.html)

### EditEnumDefs Panel

The `EditEnumDefs` panel allows users to manage enum definitions. It provides interfaces for creating and editing enums, which are used for dropdown-style field types.

**Key features:**
- Lists all enums
- Creates, duplicates, and deletes enums
- Edits enum properties (identifier, icon tileset)
- Manages enum values (add, remove, reorder)
- Supports importing enums from external sources

```mermaid
flowchart TD
    subgraph "EditEnumDefs Panel"
        EED["EditEnumDefs"]
        EnumList["Enum List"]
        EnumProps["Enum Properties"]
        ValueList["Enum Values List"]
        
        EED --> EnumList
        EED --> EnumProps
        EED --> ValueList
        
        EnumList --> |"select"|CurrentEnum["Current Enum"]
        
        EnumProps --> Identifier["Identifier"]
        EnumProps --> IconSettings["Icon Tileset"]
        EnumProps --> Tags["Tags"]
        
        ValueList --> |"manage"|Values["Enum Values"]
    end
    
    EED <--> |"edits"|EnumDefs["project.defs.enums"]
    CurrentEnum --> |"updates"|ValueList
```

The panel is initialized using the `editEnumDefs.html` template. It handles both internal enums and external enums imported from other files.

Sources:
- [src/electron.renderer/ui/modal/panel/EditEnumDefs.hx:1-505](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/modal/panel/EditEnumDefs.hx)
- [src/electron.renderer/data/def/EnumDef.hx:1-220](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/EnumDef.hx)
- [app/assets/tpl/editEnumDefs.html:1-68](https://github.com/deepnight/ldtk/blob/master/app/assets/tpl/editEnumDefs.html)

## Field Rendering

Field rendering is handled primarily by the `FieldInstanceRender` class, which translates field data into visual elements within the editor. It works closely with `EntityRender` to display fields around entities.

```mermaid
flowchart TD
    subgraph "Field Rendering System"
        FIR["FieldInstanceRender"]
        ER["EntityRender"]
        
        ER --> |"uses"|FIR
        
        FIR --> |"renders"|BasicDisplay["Basic Value Display"]
        FIR --> |"renders"|Links["Reference Links"]
        FIR --> |"renders"|Points["Point Visualizations"]
        FIR --> |"renders"|Paths["Point Paths"]
        FIR --> |"renders"|Radius["Radius Visualization"]
    end
    
    subgraph "Display Contexts"
        EntityCtx["Entity Context"]
        LevelCtx["Level Context"]
    end
    
    FieldValue["FieldInstance"]
    DisplayMode["Field Display Mode"]
    
    FIR <-- |"reads"|FieldValue
    FIR <-- |"follows"|DisplayMode
    FIR <-- |"adapts to"|EntityCtx
    FIR <-- |"adapts to"|LevelCtx
```

Field rendering supports various display modes:
- Simple value display (text, numbers, etc.)
- References as links between entities
- Points as visual markers
- Point paths as connected lines
- Radius visualization

The rendering system is dynamic and adapts based on field type, display mode, and context (entity or level).

Sources:
- [src/electron.renderer/display/FieldInstanceRender.hx:1-633](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/display/FieldInstanceRender.hx)
- [src/electron.renderer/display/EntityRender.hx:1-432](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/display/EntityRender.hx)

## Data Model Integration

The forms and panels manipulate data objects defined in the project's data model. The main classes involved are:

### FieldDef and FieldInstance

- `FieldDef`: Defines metadata for a field (type, constraints, display properties)
- `FieldInstance`: Stores actual values for a field in an entity or level instance

### EntityDef and EntityInstance

- `EntityDef`: Defines an entity type with its properties and field definitions
- `EntityInstance`: Represents an instance of an entity in a level with specific field values

### TilesetDef and EnumDef

- `TilesetDef`: Defines a tileset resource with its image and grid properties
- `EnumDef`: Defines an enumeration with its values and properties

The forms maintain these relationships:
- `FieldDefsForm` edits collections of `FieldDef` objects
- `FieldInstancesForm` edits collections of `FieldInstance` objects
- Panels edit collections of definition objects (entities, tilesets, enums)

Sources:
- [src/electron.renderer/data/def/FieldDef.hx:1-747](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/FieldDef.hx)
- [src/electron.renderer/data/inst/FieldInstance.hx:1-923](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/inst/FieldInstance.hx)
- [src/electron.renderer/data/def/EntityDef.hx:1-499](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/EntityDef.hx)
- [src/electron.renderer/data/inst/EntityInstance.hx:1-377](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/inst/EntityInstance.hx)
- [src/electron.renderer/data/def/TilesetDef.hx:1-964](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/TilesetDef.hx)
- [src/electron.renderer/data/def/EnumDef.hx:1-220](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/EnumDef.hx)

## Field Types and Rendering

LDtk supports a wide range of field types, each with specialized editing and rendering:

| Field Type | Editor UI | Rendering Options |
|------------|-----------|-------------------|
| Int | Numeric input with slider | Value display, Radius visualization |
| Float | Numeric input with slider | Value display, Radius visualization |
| String | Text input | Value display |
| Text | Multiline text editor | Value display |
| Bool | Checkbox | Value display |
| Color | Color picker | Value display with color preview |
| Enum | Dropdown with color coding | Value display with color coding |
| Point | Coordinate inputs with visual editor | Point marker, Star, Path, Path Loop |
| Path | File selector | Value display |
| EntityRef | Entity picker | Reference link between entities |
| Tile | Tile selector from tileset | Value display, Entity tile replacement |

Field rendering modes are controlled by the `editorDisplayMode` property in `FieldDef`, which determines how the field appears in the editor:

```mermaid
flowchart TD
    subgraph "Field Display Modes"
        Hidden["Hidden"]
        ValueOnly["Value Only"]
        NameAndValue["Name And Value"]
        Points["Points"]
        PointStar["Point Star"]
        PointPath["Point Path"]
        PointPathLoop["Point Path Loop"]
        RadiusPx["Radius (Pixels)"]
        RadiusGrid["Radius (Grid)"]
        EntityTile["Entity Tile"]
        LevelTile["Level Tile"]
        ArrayCount["Array Count"]
        RefLink["Reference Link"]
    end
    
    FieldDef["FieldDef"] --> |"editorDisplayMode"|DisplayMode["Display Mode"]
    DisplayMode --> Hidden
    DisplayMode --> ValueOnly
    DisplayMode --> NameAndValue
    DisplayMode --> Points
    DisplayMode --> PointStar
    DisplayMode --> PointPath
    DisplayMode --> PointPathLoop
    DisplayMode --> RadiusPx
    DisplayMode --> RadiusGrid
    DisplayMode --> EntityTile
    DisplayMode --> LevelTile
    DisplayMode --> ArrayCount
    DisplayMode --> RefLink
    
    FieldInstanceRender["FieldInstanceRender"] --> |"adapts to"|DisplayMode
```

Sources:
- [src/electron.renderer/data/def/FieldDef.hx:423-496](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/data/def/FieldDef.hx)
- [src/electron.renderer/display/FieldInstanceRender.hx:357-536](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/display/FieldInstanceRender.hx)

## Common Form Patterns

Several UI patterns are used consistently across the form system:

### Default Value Handling

Fields can use either default values or specific values. The `hideInputIfDefault` method [src/electron.renderer/ui/FieldInstancesForm.hx:43-127]() handles this by:

1. Detecting if a field is using its default value
2. Displaying a "Default" indicator instead of the input control
3. Allowing the user to click to override the default
4. Providing a "Reset to default" option for fields with custom values

### Type-Specific UI Controls

Each field type has custom UI controls generated in `createFieldInput` [src/electron.renderer/ui/FieldInstancesForm.hx:137-638]():

- Numeric fields get sliders and bounds checking
- Text fields get appropriate text inputs
- Enum fields get dropdown selectors with color coding
- Point fields get visual editing tools
- Entity references get special entity selectors

### Array Field Management

Array fields (those that can contain multiple values) have special UI treatment:

1. Values are displayed in a list
2. "Add" and "Remove" buttons allow modifying the list
3. Values can be reordered by drag-and-drop
4. Array-specific display modes can be used (point paths, count display)

Sources:
- [src/electron.renderer/ui/FieldInstancesForm.hx:800-951](https://github.com/deepnight/ldtk/blob/master/src/electron.renderer/ui/FieldInstancesForm.hx)

## Conclusion

The Forms and Panels system provides a comprehensive UI for editing all aspects of an LDtk project. It dynamically adapts to different data types and provides specialized interfaces for each component of the project.

The architecture follows clear separation of concerns:
- Data models define the structure and constraints of project elements
- Form components provide editing interfaces for these models
- Panel components organize related forms and provide context
- Rendering components visualize the data in the editor

Through this system, LDtk offers a powerful yet intuitive interface for level design, allowing users to define complex game elements through simple forms.

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/css/app.min.css
- app/assets/css/app.scss
- app/assets/icons/edit.svg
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
- src/electron.renderer/Lang.hx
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
- src/electron.renderer/ui/Tileset.hx
- src/electron.renderer/ui/ToolPalette.hx
- src/electron.renderer/ui/modal/ContextMenu.hx
- src/electron.renderer/ui/modal/DebugMenu.hx
- src/electron.renderer/ui/modal/dialog/TextEditor.hx
- src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx
- src/electron.renderer/ui/modal/panel/EditLayerDefs.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/palette/EntityPalette.hx
- src/electron.renderer/ui/palette/IntGridPalette.hx
- src/electron.renderer/ui/palette/TilePalette.hx
- src/electron.renderer/ui/ts/TileTagger.hx
- src/electron.renderer/ui/ts/TileToolPicker.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx
- src/externs/codemirror/CodeMirror.hx

</details>



The Tool System in LDtk is the framework responsible for handling user interactions with the editor interface. It manages how mouse and keyboard inputs translate into actions like selecting entities, placing tiles, drawing intgrids, or manipulating the world layout. This page describes the architecture and components of the Tool System.

For information about specific tools like the Entity Tool or Tile Tool, see their respective documentation pages.

## Tool Architecture Overview

The Tool System is built on a hierarchical structure with specialized tools for different contexts and layer types.

```mermaid
classDiagram
    class Process["dn.Process"]
    class Tool["Tool~T~"]
    class LayerTool["LayerTool~T~"]
    class WorldTool
    class PanTool["tool.PanView"]
    class SelectionTool["tool.SelectionTool"]
    class DoNothingTool["tool.lt.DoNothing"]
    class EntityTool["tool.lt.EntityTool"]
    class IntGridTool["tool.lt.IntGridTool"]
    class TileTool["tool.lt.TileTool"]
    
    Process <|-- Tool
    Tool <|-- LayerTool
    Process <|-- WorldTool
    Tool <|-- PanTool
    Tool <|-- SelectionTool
    
    LayerTool <|-- DoNothingTool
    LayerTool <|-- EntityTool
    LayerTool <|-- IntGridTool
    LayerTool <|-- TileTool
    
    note for Tool "Base class for all interactive tools"
    note for LayerTool "Base for layer-specific tools"
    note for WorldTool "Handles world view interactions"
```

Sources: [src/electron.renderer/Tool.hx](). [src/electron.renderer/Editor.hx:35-42](), [src/electron.renderer/tool/lt/EntityTool.hx:3-4]()

## Tool Management

The Editor class serves as the central hub for managing tools. It maintains references to various tool instances and determines which tool should be active based on the current context.

```mermaid
flowchart TD
    subgraph "Editor Tool Management"
        Editor["Editor"]
        Editor --> WorldTool
        Editor --> PanTool["tool.PanView"]
        Editor --> SelectionTool
        Editor --> ResizeTool
        Editor --> SpecialTool["specialTool (temporary override)"]
        Editor --> CurrentLayerTool["curTool (current layer tool)"]
        
        Editor --> LayerToolMap["allLayerTools Map"]
        LayerToolMap --> EntityTool
        LayerToolMap --> IntGridTool
        LayerToolMap --> TileTool
        
        UserInput["User Input (Mouse/Keyboard)"] --> Editor
        CurrentContext["Current Context\n(Selected Layer, Mode)"] --> Editor
    end
```

Sources: [src/electron.renderer/Editor.hx:35-42](), [src/electron.renderer/Editor.hx:580-594]()

## Tool Categories

The Tool System is organized into several categories of tools, each designed for specific types of interactions:

### Layer-specific Tools

These tools operate on specific layer types:

| Tool | Purpose | Layer Type |
|------|---------|------------|
| EntityTool | Create, select, and manipulate entities | Entity Layer |
| IntGridTool | Draw and edit integer grid values | IntGrid Layer |
| TileTool | Place and edit tiles | Tile Layer |
| DoNothingTool | Placeholder tool with no functionality | Any Layer |

### Global Tools

These tools operate independently of the current layer:

| Tool | Purpose |
|------|---------|
| WorldTool | Arrange levels in the world view |
| PanView | Pan and navigate around the view |
| SelectionTool | Select and manipulate groups of elements |
| ResizeTool | Resize levels or other elements |

Sources: [src/electron.renderer/Editor.hx:35-42](), [src/electron.renderer/WorldTool.hx](), [src/electron.renderer/tool/lt/EntityTool.hx]()

## Tool Activation Flow

The following diagram illustrates how input events are processed and routed to the appropriate tool:

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant CurrentTool as "Current Tool"
    participant SpecialTool as "Special Tool (if active)"
    participant WorldTool
    participant SelectionTool
    
    User->>Editor: Mouse/Keyboard Input
    
    alt In World Mode
        Editor->>WorldTool: Handle Input
    else In Level Mode
        alt Special Tool is Active
            Editor->>SpecialTool: Handle Input
        else Normal Mode
            Editor->>SelectionTool: Handle Input (first chance)
            Editor->>CurrentTool: Handle Input (if not handled)
        end
    end
```

Sources: [src/electron.renderer/Editor.hx:580-594](), [src/electron.renderer/Editor.hx:518-549]()

## Tool System Implementation

### Key Components

1. **Base Tool Classes**:
   - `Tool<T>`: The base class for all tools, handling common functionality like mouse events
   - `LayerTool<T>`: Extends `Tool<T>` for layer-specific operations

2. **Tool Management**:
   - Editor maintains a map of layer tools: `allLayerTools : Map<Int,tool.LayerTool<Dynamic>>`
   - Special tool concept: `specialTool : Null<Tool<Dynamic>>` can temporarily override normal tools

3. **User Input Handling**:
   - Input events are captured by the Editor and forwarded to appropriate tools
   - Tools implement methods like `onMouseDown()`, `onMouseMove()`, and `onKeyPress()`

Sources: [src/electron.renderer/Editor.hx:35-42](), [src/electron.renderer/Tool.hx]()

### Tool Selection Logic

The active tool is determined through a priority system:

1. If in world mode, `worldTool` is active
2. If a special tool is set, it takes precedence
3. Otherwise, the tool appropriate for the current layer type is used

The Editor's `curTool` getter provides the currently active layer tool based on the selected layer definition.

Sources: [src/electron.renderer/Editor.hx:35-42](), [src/electron.renderer/Editor.hx:580-594]()

## Tool UI Integration

Tools can provide their own UI elements in the editor sidebar, including:

1. **Tool Palettes**: Customizable interfaces for tool options
2. **Tool Options**: Configuration settings specific to each tool type
3. **Contextual UI**: UI elements that appear based on the current tool and selection

Tools can also have their palettes "popped out" into separate floating panels for easier access.

Sources: [src/electron.renderer/app/assets/css/app.scss:1329-1337](), [src/electron.renderer/Editor.hx:618-626]()

## Extending the Tool System

New tools can be added to LDtk by:

1. Creating a new class that extends `Tool<T>` or `LayerTool<T>`
2. Implementing required methods for input handling
3. Registering the tool with the Editor
4. Adding appropriate UI elements

The Tool System's modular architecture allows for easy extension with new functionality while maintaining a consistent user experience.

Sources: [src/electron.renderer/Tool.hx](), [src/electron.renderer/Editor.hx:35-42]()

## Example: EntityTool

The EntityTool is a layer-specific tool that manages entity creation, selection, and manipulation:

```mermaid
flowchart TD
    subgraph "EntityTool Functionality"
        Create["Create Entity\n(Click on empty space)"]
        Select["Select Entity\n(Click on entity)"]
        Move["Move Entity\n(Drag selected entity)"]
        Resize["Resize Entity\n(Drag entity handle)"]
        ChainRef["Chain Entity References\n(Special mode)"]
        
        Input["User Input"] --> IsRef{"Is Reference\nChaining?"}
        IsRef -->|Yes| ChainRef
        IsRef -->|No| IsSelected{"Is Entity\nSelected?"}
        
        IsSelected -->|Yes| DragAction{"Drag Action?"}
        DragAction -->|Move| Move
        DragAction -->|Resize| Resize
        
        IsSelected -->|No| EmptySpace{"Click on\nEmpty Space?"}
        EmptySpace -->|Yes| Create
        EmptySpace -->|No| Select
    end
```

Sources: [src/electron.renderer/tool/lt/EntityTool.hx](), [src/electron.renderer/ui/EntityInstanceEditor.hx]()

## Best Practices When Working with the Tool System

1. **Tool Coordination**: Tools should check for active selections before performing operations
2. **Input Management**: Use proper input event handling and respect user settings
3. **UI Integration**: Keep tool UI consistent with the rest of the editor
4. **Performance**: Tools should be optimized for real-time interactions

Sources: [src/electron.renderer/Editor.hx:580-594](), [src/electron.renderer/Tool.hx]()

---

# Page: Help System

# Help System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/help.html
- doc.hxml
- src/electron.renderer/ui/Tip.hx
- src/electron.renderer/ui/modal/panel/Help.hx
- tests/lab2.ldtk

</details>



The LDtk Help System provides users with contextual assistance, tooltips, keyboard shortcut references, and links to external documentation. This page documents the technical implementation of the help-related features in the LDtk editor, including the Help panel, tooltip system, and documentation integration.

## Overview

The Help System in LDtk consists of three primary components:

1. **Help Panel** - A comprehensive modal panel with keyboard shortcuts and links to resources
2. **Tooltip System** - Contextual tooltips that appear when hovering over UI elements
3. **Documentation Links** - Integration with external documentation resources

```mermaid
flowchart TB
    subgraph "Help System Components"
        HelpPanel["Help Panel<br>(ui.modal.panel.Help)"]
        TooltipSystem["Tooltip System<br>(ui.Tip)"]
        ExternalDocs["External Documentation<br>Links"]
    end

    subgraph "User Interactions"
        HKeypress["H Keypress"]
        ElementHover["Element Hover"]
        ButtonClick["Documentation<br>Button Click"]
    end

    HKeypress --> HelpPanel
    ElementHover --> TooltipSystem
    ButtonClick --> ExternalDocs
    
    HelpPanel --> HTMLTemplate["HTML Template<br>(help.html)"]
    TooltipSystem --> TipRendering["Tip Rendering"]
    ExternalDocs --> Browser["Web Browser"]
```

Sources: [src/electron.renderer/ui/modal/panel/Help.hx:1-61](), [src/electron.renderer/ui/Tip.hx:1-168](), [app/assets/tpl/help.html:1-181]()

## Help Panel

The Help panel is a modal dialog that provides users with an overview of keyboard shortcuts and links to documentation. It is implemented in the `ui.modal.panel.Help` class and uses a HTML template.

### Implementation

The Help panel:
1. Loads the HTML template (`help.html`)
2. Populates it with application-specific variables (URLs, app name, version)
3. Processes keyboard shortcut descriptors for visual display
4. Converts YouTube tutorial references into clickable thumbnails

```mermaid
sequenceDiagram
    participant User
    participant App as "App"
    participant HelpPanel as "ui.modal.panel.Help"
    participant Template as "help.html Template"
    participant YouTube as "YouTube Thumbnails"
    
    User->>App: Press "H" key
    App->>HelpPanel: Create new Help panel
    HelpPanel->>Template: Load template
    HelpPanel->>Template: Replace variables (app name, URLs)
    HelpPanel->>Template: Process keyboard shortcuts
    HelpPanel->>YouTube: Load video thumbnails
    HelpPanel->>User: Display Help panel
```

Sources: [src/electron.renderer/ui/modal/panel/Help.hx:3-61](), [app/assets/tpl/help.html:1-181]()

### Content Structure

The Help panel is organized into sections:

1. **Online Documentation** - Links to website, JSON format, release notes, and Discord
2. **Video Guides** - Embedded YouTube tutorial thumbnails
3. **Keyboard Shortcuts** - Organized by category:
   - Most important commands
   - General commands
   - Editing commands
   - Auto-layers
   - Tile layers
   - World mode

Each keyboard shortcut is displayed with a visual representation of the key(s) to press.

Sources: [app/assets/tpl/help.html:22-175]()

### Keyboard Shortcut Processing

The Help panel processes keyboard shortcuts in two ways:

1. **AppCommand References** - Commands referenced as `%CommandName%` are replaced with their corresponding keyboard shortcuts
2. **Direct Key References** - Key names in text are converted to visual key representations

```javascript
// Example shortcuts from help.html
%CommandPalette%    // AppCommand reference
%ToggleDetails%     // AppCommand reference
ctrl A              // Direct key reference
```

Sources: [src/electron.renderer/ui/modal/panel/Help.hx:23-42](), [app/assets/tpl/help.html:55-59]()

## Tooltip System

The tooltip system provides contextual help when users hover over UI elements. It is implemented in the `ui.Tip` class and supports various types of tooltips with different positioning options.

### Implementation

Tooltips are implemented through the `ui.Tip` class with three main usage patterns:

1. **Attached Tooltips** - Tooltips attached to specific UI elements using `Tip.attach()`
2. **Simple Tooltips** - Basic tooltips displayed at cursor position using `Tip.simpleTip()`
3. **Custom Tooltips** - Manually created tooltip instances

```mermaid
classDiagram
    class Tip {
        -jTip: JQuery
        -text: String
        +new(jTarget, str, keys, className, forceBelowPos)
        +clear(): void
        +setColor(c: Int): void
        +simpleTip(pageX, pageY, str): Tip
        +attach(jTarget, str, keys, className, forceBelow): void
        -hide(): void
    }
    
    class Process {
        +onDispose(): void
    }
    
    Process <|-- Tip
```

Sources: [src/electron.renderer/ui/Tip.hx:3-168]()

### Tooltip Positioning

Tooltips can be positioned in relation to their target elements using the `tip` attribute:

- `tip="left"` - Tooltip appears to the left of the element
- `tip="right"` - Tooltip appears to the right of the element
- `tip="top"` - Tooltip appears above the element
- `tip="bottom"` - Tooltip appears below the element

By default, tooltips appear below the element unless there isn't enough space, in which case they appear above.

Sources: [src/electron.renderer/ui/Tip.hx:54-90]()

### Tooltip Content Formatting

Tooltips support formatting options:

1. **Multi-line** - Content can be split over multiple lines using `\n`
2. **Bold Text** - Text can be made bold using `**bold text**` syntax
3. **Key Icons** - Key icons can be displayed alongside the tooltip text

Sources: [src/electron.renderer/ui/Tip.hx:26-51]()

## External Documentation

LDtk integrates with external documentation sources to provide comprehensive help resources to users.

### Documentation Resources

The Help panel links to several external documentation resources:

| Resource | Description | URL Variable |
|----------|-------------|-------------|
| Website | Official LDtk documentation | `docsUrl` |
| JSON Format | Documentation of the LDtk JSON format | `jsonUrl` |
| Release Notes | Changelog of LDtk releases | N/A (internal dialog) |
| Discord | LDtk community Discord server | `discordUrl` |

Sources: [app/assets/tpl/help.html:5-11](), [src/electron.renderer/ui/modal/panel/Help.hx:9-16]()

### JSON Documentation Generator

LDtk includes a documentation generator that creates:
- JSON schema files for validation
- Markdown documentation of the JSON format

This documentation is generated from type definitions in the code and made available through the help system.

Sources: [doc.hxml:1-13]()

## Video Tutorials

The Help panel includes embedded YouTube tutorial videos. These are represented as custom `<youtube>` tags in the HTML template, which are processed by the `Help` class to generate clickable thumbnail links.

```html
<youtube id="O1pmIImzEts" desc="General LDtk introduction by Gamefromscratch"></youtube>
<youtube id="ah5MLaU5m8s" desc="Unity integration by Cammin"></youtube>
```

Sources: [app/assets/tpl/help.html:14-17](), [src/electron.renderer/ui/modal/panel/Help.hx:44-58]()

## Integration with Application

The Help system is integrated into the application through UI events and keyboard shortcuts:

1. The Help panel is accessed via the `H` key
2. Tooltips are triggered by mouse hover events on UI elements
3. External documentation is accessed via buttons in the Help panel

The system is designed to provide context-sensitive help that adapts to the user's current activity in the editor.

Sources: [app/assets/tpl/help.html:49-50](), [src/electron.renderer/ui/Tip.hx:141-144]()

---

# Page: Data System

# Data System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/assets/tpl/editProject.html
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/version.txt
- src/docGenerator/DocGenerator.hx
- src/electron.renderer/Const.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx

</details>



The LDtk Data System is responsible for managing, storing, loading, saving, and exporting project data. This includes the internal data structures, file formats, backup mechanisms, and export options for LDtk projects. This document covers how LDtk handles project data throughout its lifecycle.

For information about specific data definitions like Layers, Entities, and Tilesets, see [Core Concepts](#2).

## Project Structure

The core of LDtk's data system is the `Project` class, which contains all data related to a single LDtk project. A project consists of:

1. Metadata (version info, settings, etc.)
2. Worlds and levels
3. Definitions (entities, layers, tilesets, enums)
4. Import/export settings

```mermaid
classDiagram
    class Project {
        filePath: dn.FilePath
        iid: String
        defs: Definitions
        worlds: Array~World~
        backupOnSave: Bool
        externalLevels: Bool
        exportTiled: Bool
        simplifiedExport: Bool
        generateUniqueId_UUID()
        toJson()
        clone()
        fixRelativePath()
    }
    
    class World {
        identifier: String
        iid: String
        levels: Array~Level~
        worldLayout: WorldLayout
    }
    
    class Level {
        identifier: String
        iid: String
        layerInstances: Array~LayerInstance~
        fieldInstances: Array~FieldInstance~
        bgRelPath: String
        externalRelPath: String
        toJson()
    }
    
    class Definitions {
        entities: Array~EntityDef~
        layers: Array~LayerDef~
        tilesets: Array~TilesetDef~
        enums: Array~EnumDef~
        externalEnums: Array~EnumDef~
    }
    
    Project "1" *-- "1" Definitions
    Project "1" *-- "1..*" World
    World "1" *-- "0..*" Level
```

Sources: [src/electron.renderer/data/Project.hx:1-772]()</file>, [docs/JSON_DOC.md:4-50]()

## JSON Data Format

LDtk projects are stored in JSON format. The structure consists of:

1. Root project data with metadata and settings
2. A definitions section containing all types (entities, layers, etc.)
3. Worlds containing levels
4. Levels containing layer instances

The schema is documented in `JSON_SCHEMA.json` and a human-readable version in `JSON_DOC.md`.

```mermaid
graph TD
    subgraph "LDtk JSON Root"
        ProjectSettings["Project Settings"]
        Defs["Definitions"]
        Worlds["Worlds Array"]
        Levels["Levels Array"]
        TOC["Table of Contents"]
    end
    
    subgraph "Definitions"
        EntityDefs["Entity Definitions"]
        LayerDefs["Layer Definitions"]
        TilesetDefs["Tileset Definitions"]
        EnumDefs["Enum Definitions"]
    end
    
    subgraph "Level Structure"
        LevelMetadata["Level Metadata"]
        LayerInstances["Layer Instances"]
        EntityInstances["Entity Instances"]
        FieldInstances["Field Instances"]
    end
    
    ProjectSettings --> Worlds
    ProjectSettings --> TOC
    ProjectSettings --> Defs
    ProjectSettings --> Levels
    
    Defs --> EntityDefs
    Defs --> LayerDefs
    Defs --> TilesetDefs
    Defs --> EnumDefs
    
    Worlds --> Levels
    Levels --> LevelMetadata
    Levels --> LayerInstances
    LayerInstances --> EntityInstances
    EntityInstances --> FieldInstances
```

Sources: [docs/JSON_DOC.md:1-205](), [docs/JSON_SCHEMA.json:1-395](), [docs/MINIMAL_JSON_SCHEMA.json:1-200]()

## Project Loading Process

Loading a project involves reading the JSON file, parsing it, and creating the appropriate in-memory structures.

```mermaid
sequenceDiagram
    participant App
    participant ProjectLoader
    participant NT as NT (File System)
    participant Project
    participant CommandRunner
    
    App->>ProjectLoader: new(filePath, onLoad, onError)
    ProjectLoader->>NT: checkPermissions(filePath)
    ProjectLoader->>NT: readFileString(filePath)
    NT-->>ProjectLoader: raw JSON string
    ProjectLoader->>ProjectLoader: parse JSON
    ProjectLoader->>Project: fromJson(filePath, json)
    
    alt externalLevels is true
        loop for each level
            ProjectLoader->>NT: readFileString(levelPath)
            NT-->>ProjectLoader: level JSON
            ProjectLoader->>Project: Level.fromJson(...)
        end
    end
    
    ProjectLoader->>Project: resetQuickLevelAccesses()
    ProjectLoader->>CommandRunner: runMultipleCommands(AfterLoad)
    ProjectLoader->>App: onLoad(project)
```

Project loading can encounter several error types:
- ProjectNotFound
- ExternalDirMissing
- FileRead
- JsonParse
- ProjectInit
- UnsupportedWinNetDrive

Sources: [src/electron.renderer/ui/ProjectLoader.hx:1-231]()

## Project Saving Process

Saving a project is a multi-step process handled by the `ProjectSaver` class, which uses a state machine to manage the saving workflow.

```mermaid
stateDiagram-v2
    [*] --> InQueue
    InQueue --> PreChecks
    PreChecks --> BeforeSavingActions
    BeforeSavingActions --> BeforeSavingCustomCommands
    BeforeSavingCustomCommands --> AutoLayers
    AutoLayers --> Backup
    Backup --> CheckLevelCache
    CheckLevelCache --> SavingMainFile
    SavingMainFile --> SavingExternLevels
    SavingExternLevels --> WritingImages
    WritingImages --> ExportingTiled
    ExportingTiled --> WritingSimplifiedFormat
    WritingSimplifiedFormat --> AfterSavingCustomCommands
    AfterSavingCustomCommands --> Done
    Done --> [*]
```

Key components of the saving process:
1. **Pre-Checks**: Verify file permissions and paths
2. **Before Actions**: Run custom commands and hooks
3. **Backup**: Create backups if enabled
4. **Level Caching**: Ensure levels are cached for faster saving
5. **File Writing**: Write the main file and external levels
6. **Exports**: Generate PNG images, Tiled files, and simplified format
7. **Post Actions**: Run after-save commands

Sources: [src/electron.renderer/ui/ProjectSaver.hx:1-55](), [src/electron.renderer/ui/ProjectSaver.hx:95-220]()

## Export Options

LDtk supports multiple export formats to integrate with different game engines and workflows.

| Export Format | Description | Configuration |
|--------------|-------------|---------------|
| Standard JSON | The complete project in LDtk's JSON format | Default export |
| External Levels | Separates level data into individual files | Set `externalLevels` to true |
| PNG Export | Exports visual representations as PNG images | Set `imageExportMode` to specify format |
| Tiled TMX | Exports to Tiled map editor format | Set `exportTiled` to true |
| Simplified Format | Streamlined JSON with just essential data | Set `simplifiedExport` to true |

The PNG export supports several modes:
- None: Don't export images
- OneImagePerLayer: Export each layer as a separate image
- OneImagePerLevel: Export each level as a merged image
- LayersAndLevels: Export both individual layers and merged levels

```mermaid
graph TD
    subgraph "Export Options"
        Main["Project JSON"]
        ExtLevels["External Level Files"]
        PNG["PNG Images"]
        Tiled["Tiled TMX"]
        Simplified["Simplified Format"]
    end
    
    subgraph "PNG Export Modes"
        PerLayer["One Per Layer"]
        PerLevel["One Per Level"]
        Both["Layers & Levels"]
    end
    
    Main --> ExtLevels
    Main --> PNG
    Main --> Tiled
    Main --> Simplified
    
    PNG --> PerLayer
    PNG --> PerLevel
    PNG --> Both
```

Sources: [src/electron.renderer/ui/modal/panel/EditProject.hx:104-328](), [app/assets/tpl/editProject.html:14-85]()

## Backup System

LDtk includes a robust backup system to protect against data loss:

1. **On-Save Backups**: Optional backups created whenever a project is saved
2. **Crash Backups**: Automatic backups created during crashes
3. **Backup Limit**: Configurable limit to control disk usage

Backups are stored in:
- Default location: `<projectDir>/<projectName>/backups/`
- Or a custom directory specified in project settings

The backup naming format is: `<projectId>_<dateTime>_<optional_suffix>`

```mermaid
flowchart TD
    Save["Save Project Action"]
    Check{"backupOnSave\nenabled?"}
    Dir["Create Backup Dir"]
    Clone["Clone Project"]
    Write["Write Backup Files"]
    Continue["Continue Save Process"]
    
    Save --> Check
    Check -->|Yes| Dir
    Check -->|No| Continue
    Dir --> Clone
    Clone --> Write
    Write --> Continue
```

Sources: [src/electron.renderer/ui/ProjectSaver.hx:169-177](), [src/electron.renderer/data/Project.hx:83-100](), [src/electron.renderer/page/CrashReport.hx:91-121]()

## Documentation and Schema Generation

LDtk automatically generates documentation and JSON schemas from the codebase:

1. **JSON_DOC.md**: Human-readable documentation of the JSON format
2. **JSON_SCHEMA.json**: Complete JSON schema for validation
3. **MINIMAL_JSON_SCHEMA.json**: Simplified schema without internal fields

The generation process:
1. Parse type definitions from the codebase
2. Extract field information and metadata
3. Generate Markdown documentation
4. Generate JSON schema
5. Generate minimal JSON schema

```mermaid
flowchart TD
    Source["Haxe Source Code"]
    XML["XML Type Definitions"]
    DocGen["DocGenerator"]
    MD["JSON_DOC.md"]
    Schema["JSON_SCHEMA.json"]
    MinSchema["MINIMAL_JSON_SCHEMA.json"]
    
    Source -->|Export Types| XML
    XML -->|Parse| DocGen
    DocGen -->|Generate| MD
    DocGen -->|Generate| Schema
    DocGen -->|Generate| MinSchema
```

Sources: [src/docGenerator/DocGenerator.hx:1-188](), [src/docGenerator/DocGenerator.hx:200-336](), [src/docGenerator/DocGenerator.hx:340-437]()

## Data Integration with Game Engines

The exported data is designed to be easily integrated with various game engines:

1. **JSON Parsing**: Standard format can be parsed in any engine
2. **Type Definitions**: Auto-generated type definitions for various languages (via quicktype)
3. **PNG Access**: Direct access to level layouts as images
4. **Simplified Format**: Easier integration with minimal parsing

```mermaid
graph LR
    subgraph "LDtk"
        Project["Project Data"]
        Export["Export System"]
    end
    
    subgraph "Game Engines"
        Unity["Unity"]
        Godot["Godot"]
        Custom["Custom Engine"]
    end
    
    Project --> Export
    Export -->|JSON| Unity
    Export -->|JSON| Godot
    Export -->|JSON| Custom
    Export -->|PNG| Unity
    Export -->|PNG| Godot
    Export -->|PNG| Custom
    Export -->|Simplified| Unity
    Export -->|Simplified| Godot
    Export -->|Simplified| Custom
```

Sources: [app/package.json:20-26](), [docs/JSON_DOC.md:1-30]()

## Constants and Configuration

The Data System uses several constants to define file extensions, default values, and other configuration options:

| Constant | Value | Purpose |
|----------|-------|---------|
| FILE_EXTENSION | "ldtk" | Project file extension |
| LEVEL_EXTENSION | "ldtkl" | Level file extension |
| DEFAULT_GRID_SIZE | 16 | Default grid size in pixels |
| DEFAULT_LEVEL_WIDTH | 256 | Default level width |
| DEFAULT_LEVEL_HEIGHT | 256 | Default level height |
| DEFAULT_BACKUP_LIMIT | 10 | Default number of backups to keep |

Sources: [src/electron.renderer/Const.hx:41-48](), [src/electron.renderer/data/Project.hx:4-9]()

---

# Page: Project Management

# Project Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/icons/ghost.svg
- app/assets/tpl/editProject.html
- app/assets/tpl/pages/crashReport.html
- src/electron.renderer/Const.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx

</details>



This document details the project file management capabilities of LDtk, including loading, saving, backup, and export functionalities. It covers how project data is structured, stored, and managed throughout the application lifecycle.

## Project Structure

An LDtk project is represented by the `Project` class which manages all settings, worlds, levels, and definitions. The project data structure is hierarchical, with projects containing worlds, which contain levels, which contain layer instances.

```mermaid
graph TD
    Project["Project"] --> FilePath["filePath: dn.FilePath"]
    Project --> Defs["defs: Definitions"]
    Project --> Worlds["worlds: Array<World>"]
    Project --> Settings["Project Settings"]
    
    Worlds --> Levels["levels: Array<Level>"]
    Levels --> LayerInstances["layerInstances: Array<LayerInstance>"]
    
    Defs --> EntityDefs["entities: Array<EntityDef>"]
    Defs --> LayerDefs["layers: Array<LayerDef>"]
    Defs --> TilesetDefs["tilesets: Array<TilesetDef>"]
    Defs --> EnumDefs["enums: Array<EnumDef>"]
    
    Settings --> ExportSettings["Export Settings"]
    ExportSettings --> ExternalLevels["externalLevels: Bool"]
    ExportSettings --> MinifyJson["minifyJson: Bool"]
    ExportSettings --> ExportTiled["exportTiled: Bool"]
    ExportSettings --> ImageExport["imageExportMode: Enum"]
    
    Settings --> BackupSettings["Backup Settings"]
    BackupSettings --> BackupOnSave["backupOnSave: Bool"]
    BackupSettings --> BackupLimit["backupLimit: Int"]
    BackupSettings --> BackupRelPath["backupRelPath: String"]
```

Sources:
- [src/electron.renderer/data/Project.hx:12-70]()</code> - Core Project class properties
- [src/electron.renderer/data/Project.hx:32-41]()</code> - Export settings
- [src/electron.renderer/data/Project.hx:44-47]()</code> - Backup settings

## Project Loading Process

Loading a project is handled by the `ProjectLoader` class, which implements a multi-step process to read and initialize project data.

```mermaid
sequenceDiagram
    participant App as "App"
    participant PL as "ProjectLoader"
    participant FS as "File System"
    participant Project as "Project"
    
    App->>PL: new ProjectLoader(filePath, onLoad, onError)
    PL->>FS: Read project file
    FS-->>PL: Raw JSON string
    PL->>PL: Parse JSON
    
    PL->>Project: Project.fromJson(filePath, json)
    
    alt externalLevels enabled
        PL->>FS: Read level files
        FS-->>PL: Level JSON
        PL->>Project: Load external level files
    end
    
    PL->>Project: resetQuickLevelAccesses()
    PL->>Project: Run AfterLoad custom commands
    PL-->>App: Call onLoad callback with Project
```

Key steps in the loading process:
1. Reading the project file from disk
2. Parsing the JSON data
3. Creating a Project instance using `Project.fromJson()`
4. Loading external level files if enabled
5. Initializing quick access maps for levels
6. Running any custom commands with the `AfterLoad` trigger

Sources:
- [src/electron.renderer/ui/ProjectLoader.hx:14-215]()</code> - ProjectLoader implementation
- [src/electron.renderer/data/Project.hx:262-374]()</code> - Project.fromJson method
- [src/electron.renderer/ui/ProjectLoader.hx:187-213]()</code> - Completion of loading process

## Project Saving Process

The `ProjectSaver` class implements a state machine that systematically saves project data through multiple stages.

```mermaid
stateDiagram-v2
    [*] --> InQueue: New ProjectSaver
    
    InQueue --> PreChecks: Begin saving
    PreChecks --> BeforeSavingActions: Path valid
    BeforeSavingActions --> BeforeSavingCustomCommands: Editor actions complete
    BeforeSavingCustomCommands --> AutoLayers: Custom commands executed
    AutoLayers --> Backup: AutoLayers checked
    Backup --> CheckLevelCache: Backup created (if enabled)
    CheckLevelCache --> SavingMainFile: Level cache rebuilt
    SavingMainFile --> SavingExternLevels: Main project file saved
    SavingExternLevels --> WritingImages: External levels saved
    WritingImages --> ExportingTiled: PNG exports created
    ExportingTiled --> ExportingGMS: Tiled export created
    ExportingGMS --> WritingSimplifiedFormat: GMS export created
    WritingSimplifiedFormat --> AfterSavingCustomCommands: Simplified format exported
    AfterSavingCustomCommands --> Done: Post-save commands executed
    
    Done --> [*]
```

The saving process includes:
1. Pre-flight checks for file permissions and path validity
2. Triggering "BeforeProjectSaving" events
3. Running custom commands with "BeforeSave" trigger
4. Processing AutoLayer rules
5. Creating backups (if enabled)
6. Rebuilding level caches
7. Saving the main project file
8. Saving external level files (if enabled)
9. Creating various exports based on settings
10. Running custom commands with "AfterSave" trigger

Sources:
- [src/electron.renderer/ui/ProjectSaver.hx:3-20]()</code> - SavingState enum defines the stages
- [src/electron.renderer/ui/ProjectSaver.hx:38-566]()</code> - ProjectSaver implementation
- [src/electron.renderer/ui/ProjectSaver.hx:96-522]()</code> - State handling in beginState method

## Backup System

LDtk includes a robust backup system to prevent data loss. Backups can be created automatically when saving or during application crashes.

```mermaid
graph TD
    Save["Save Project"] -->|If backupOnSave=true| CreateBackup["Create Backup"]
    CreateBackup --> BackupDir["Create timestamp directory in backup location"]
    BackupDir --> CopyFiles["Copy project & level files"]
    CopyFiles --> ManageBackups["Manage backup limit"]
    ManageBackups -->|If over backupLimit| RemoveOld["Remove oldest backups"]
    
    Crash["Application Crash"] --> EmergencyBackup["Create Emergency Backup"]
    EmergencyBackup --> CrashDir["Create '_crash' backup directory"]
    CrashDir --> SaveData["Save project data"]
```

Backup features include:
- Projects can be configured to automatically create backups on save
- Backup directories use a timestamped naming format: `projectId_YYYY-MM-DD_HH-MM-SS`
- Emergency backups created during crashes include "_crash" in the directory name
- Backups can be limited by the `backupLimit` setting (default: 10)
- Custom backup directory paths can be configured

Sources:
- [src/electron.renderer/data/Project.hx:44-46]()</code> - Backup settings
- [src/electron.renderer/data/Project.hx:84-101]()</code> - Backup path methods
- [src/electron.renderer/ui/ProjectSaver.hx:587-656]()</code> - backupProjectFiles method
- [src/electron.renderer/page/CrashReport.hx:91-121]()</code> - Emergency crash backup

## Export Capabilities

LDtk provides several export options to support different workflows and integrations.

### External Level Files

When enabled, each level is stored in a separate `.ldtkl` file instead of embedding all levels in the main project file. This improves version control workflows and reduces save times for large projects.

### PNG Export

LDtk can export level visuals as PNG images with three options:
- One image per layer: Each layer is exported as a separate PNG
- One image per level: Each level is exported as a composite PNG
- Both layers and levels: Both individual layer PNGs and composite level PNGs are created

```mermaid
flowchart TD
    Project["Project"] --> ExportSettings["Export Settings"]
    ExportSettings --> ImageExportMode["imageExportMode"]
    
    ImageExportMode --> |OneImagePerLayer| LayerPngs["Individual Layer PNGs"]
    ImageExportMode --> |OneImagePerLevel| LevelPngs["Composite Level PNGs"]
    ImageExportMode --> |LayersAndLevels| BothPngs["Both Layer and Level PNGs"]
    
    ExportSettings --> SimplifiedExport["simplifiedExport: Bool"]
    SimplifiedExport -->|true| SimplifiedDir["/simplified directory"]
    SimplifiedDir --> SimpleLevelPngs["Level PNGs"]
    SimplifiedDir --> SimpleLayerPngs["Layer PNGs"]
    SimplifiedDir --> SimpleJson["data.json"]
```

### Tiled Export

For compatibility with the Tiled map editor, LDtk can export TMX files:
- Each level is exported as a separate TMX file
- This allows using LDtk projects with engines that support Tiled but not LDtk

### Simplified Format

The simplified export provides an easy integration format for game engines:
- Each level gets a subdirectory with:
  - One PNG per layer
  - One composite PNG for the level
  - A `data.json` file with simplified level data
  - CSV files for IntGrid layers

Sources:
- [src/electron.renderer/ui/modal/panel/EditProject.hx:123-147]()</code> - External levels setting
- [src/electron.renderer/ui/modal/panel/EditProject.hx:246-276]()</code> - PNG export settings
- [src/electron.renderer/ui/modal/panel/EditProject.hx:321-334]()</code> - Tiled export setting
- [src/electron.renderer/ui/modal/panel/EditProject.hx:455-502]()</code> - Simplified format export
- [src/electron.renderer/ui/ProjectSaver.hx:455-502]()</code> - WritingSimplifiedFormat state

## Project Settings UI

The `EditProject` class provides a user interface for configuring all project management settings. It allows users to modify:

- File extension preferences
- Backup settings (enabled/disabled, limit, location)
- JSON minification
- Export options (external levels, PNG export, Tiled export, simplified format)
- Custom commands to run before/after saving or loading

```mermaid
graph TD
    EditProject["EditProject Panel"] --> ProjectForm["Project Form"]
    
    ProjectForm --> ExtraFiles["Extra Files Section"]
    ExtraFiles --> SimplifiedExport["Simplified Export"]
    ExtraFiles --> ExternalLevels["External Levels"]
    ExtraFiles --> PngExport["PNG Export"]
    ExtraFiles --> TiledExport["Tiled Export"]
    
    ProjectForm --> ProjectSettings["Project Settings Section"]
    ProjectSettings --> FileExtension["File Extension"]
    ProjectSettings --> BackupSettings["Backup Settings"]
    ProjectSettings --> JsonMinify["Minify JSON"]
    
    ProjectForm --> Commands["Custom Commands Section"]
    Commands --> CommandTriggers["Command Triggers"]
    CommandTriggers --> Manual["Manual"]
    CommandTriggers --> BeforeSave["BeforeSave"]
    CommandTriggers --> AfterSave["AfterSave"]
    CommandTriggers --> AfterLoad["AfterLoad"]
```

Sources:
- [app/assets/tpl/editProject.html:1-254]()</code> - Project settings UI template
- [src/electron.renderer/ui/modal/panel/EditProject.hx:3-537]()</code> - EditProject implementation

## Emergency Crash Recovery

If LDtk crashes, the `CrashReport` class attempts to save the current project state to prevent data loss:

1. Creates a special crash backup with "_crash" suffix in the directory name
2. Saves the current project data and any external level files
3. Registers the backup in recent projects for easy recovery
4. Informs the user about the backup location

Sources:
- [src/electron.renderer/page/CrashReport.hx:91-121]()</code> - Emergency backup implementation
- [app/assets/tpl/pages/crashReport.html:1-29]()</code> - Crash report UI

## Project File Format

LDtk projects are stored as JSON files with either a `.ldtk` extension (recommended) or `.json`. The project file includes:
- JSON header with app metadata
- Project settings and definitions
- World and level data (or references to external files)

When saving a project, the `ProjectSaver.prepareProjectSavingData` method generates the JSON data for both the main project file and any external level files.

Sources:
- [src/electron.renderer/Const.hx:74-82]()</code> - JSON header definition
- [src/electron.renderer/ui/ProjectSaver.hx:659-665]()</code> - JSON stringify method
- [src/electron.renderer/ui/ProjectSaver.hx:667-713]()</code> - prepareProjectSavingData method
- [src/electron.renderer/data/Project.hx:630-699]()</code> - Project.toJson method

---

# Page: JSON Format

# JSON Format

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/quicktype/LdtkJson.cpp
- docs/quicktype/LdtkJson.cs
- docs/quicktype/LdtkJson.go
- docs/quicktype/LdtkJson.js
- docs/quicktype/LdtkJson.py
- docs/quicktype/LdtkJson.rs
- docs/version.txt
- src/docGenerator/DocGenerator.hx

</details>



The LDtk JSON format serves as the core data structure for storing and exchanging level design projects created with the LDtk level editor. This document explains the structure and purpose of this format, which is essential for developers integrating LDtk content into their games or tools.

For information about project management and file operations, see [Project Management](#4.1).

## Purpose and Overview

The LDtk JSON format serves multiple roles:

1. The native file format for LDtk projects (`.ldtk` files)
2. An exchange format for integrating level designs into game engines
3. A structured format that enables code generation for various programming languages

LDtk provides both a full JSON schema for validation and a minimal schema focused on the most essential elements for game development. Additionally, the format supports external level files to help manage large projects efficiently.

## JSON Structure

The LDtk JSON format follows a hierarchical structure that reflects the organization of a level design project:

```mermaid
graph TD
    Root["LdtkJsonRoot"] --> ProjectSettings["Project Settings"]
    Root --> Worlds["worlds[]"]
    Root --> Levels["levels[]"]
    Root --> Defs["defs"]
    Root --> TOC["toc[]"]
    
    Levels --> Level1["Level 1"]
    Levels --> Level2["Level 2"]
    
    Level1 --> LayerInstances["layerInstances[]"]
    Level1 --> Fields["fieldInstances[]"]
    
    LayerInstances --> Layer1["IntGrid Layer"]
    LayerInstances --> Layer2["Entities Layer"]
    LayerInstances --> Layer3["Tiles Layer"]
    LayerInstances --> Layer4["AutoLayer"]
    
    Layer2 --> EntityInstances["entityInstances[]"]
    EntityInstances --> EntityFields["fieldInstances[]"]
    
    Defs --> EntityDefs["entities[]"]
    Defs --> LayerDefs["layers[]"]
    Defs --> TilesetDefs["tilesets[]"]
    Defs --> EnumDefs["enums[]"]
```

Sources: [docs/JSON_DOC.md:1-24](), [docs/JSON_SCHEMA.json:7-39]()

## Root Level Structure

The root level (`LdtkJsonRoot`) contains these key elements:

| Field | Type | Description |
|-------|------|-------------|
| `jsonVersion` | String | File format version |
| `worlds` | Array | Worlds containing levels (used with Multi-worlds feature) |
| `levels` | Array | All levels in the project |
| `defs` | Object | Definitions for all project components |
| `bgColor` | String | Project background color (hex format) |
| `externalLevels` | Boolean | If true, levels are stored in separate files |
| `iid` | String | Unique project identifier |

Sources: [docs/JSON_DOC.md:4-48](), [docs/JSON_SCHEMA.json:40-142]()

## Worlds and Levels

In the standard configuration, levels are stored directly in the project root. With the Multi-worlds feature enabled, levels are organized under world objects:

```mermaid
flowchart TD
    Project["Project Root"] --> Worlds["worlds[]"]
    Worlds --> World1["World {identifier, iid}"]
    World1 --> WorldSettings["worldGridWidth, worldGridHeight, worldLayout"]
    World1 --> Levels["levels[]"]
    
    Levels --> Level1["Level 1 {identifier, iid}"]
    Levels --> Level2["Level 2 {identifier, iid}"]
    
    Level1 --> LevelProperties["pxWid, pxHei, bgColor"]
    Level1 --> LayerInstances["layerInstances[]"]
    Level1 --> Coordinates["worldX, worldY, worldDepth"]
    
    Level1 -. "if externalLevels=true" .-> ExternalPath["externalRelPath"]
```

Sources: [docs/JSON_DOC.md:52-67](), [docs/JSON_DOC.md:69-100]()

### Level Structure

Each level contains:

| Field | Type | Description |
|-------|------|-------------|
| `identifier` | String | User-defined unique identifier |
| `iid` | String | Unique instance identifier |
| `pxWid`, `pxHei` | Int | Width and height in pixels |
| `layerInstances` | Array | Array of layer instances (null if external) |
| `fieldInstances` | Array | Custom field values for this level |
| `worldX`, `worldY` | Int | World coordinates in pixels |
| `externalRelPath` | String | Path to external level file (if applicable) |

Sources: [docs/JSON_DOC.md:69-100]()

## Definitions Section

The definitions section (`defs`) contains all metadata and templates used throughout the project:

```mermaid
graph TD
    Defs["defs"] --> EntityDefs["entities[]"]
    Defs --> LayerDefs["layers[]"]
    Defs --> TilesetDefs["tilesets[]"] 
    Defs --> EnumDefs["enums[]"]
    Defs --> LevelFields["levelFields[]"]
    
    EntityDefs --> EntityDef["EntityDefinition {uid, identifier}"]
    EntityDef --> EntityFieldDefs["fieldDefs[]"]
    
    LayerDefs --> LayerDef["LayerDefinition {uid, identifier}"]
    LayerDef --> GridSize["gridSize"]
    LayerDef --> IntGridValues["intGridValues[]"]
    
    TilesetDefs --> TilesetDef["TilesetDefinition {uid, identifier}"]
    TilesetDef --> TileProperties["tileGridSize, spacing, padding"]
    TilesetDef --> RelPath["relPath"]
```

Sources: [docs/JSON_DOC.md:194-207](), [docs/JSON_SCHEMA.json:642-708]()

### The Importance of Definitions

The `defs` section is crucial as it defines the types and properties of all elements used in levels. While most importers can focus on level instances, understanding definitions is essential for properly interpreting layer types, entity fields, and other project-specific settings.

## Layer Instances

Layer instances represent the actual data for a specific layer in a level:

| Field | Type | Layer Type | Description |
|-------|------|------------|-------------|
| `__identifier` | String | All | Layer definition identifier |
| `__type` | String | All | Layer type (IntGrid, Entities, Tiles, AutoLayer) |
| `__gridSize` | Int | All | Grid size in pixels |
| `entityInstances` | Array | Entities | Array of entity instances |
| `gridTiles` | Array | Tiles | Array of tile instances |
| `intGridCsv` | Array | IntGrid | CSV of int grid values |
| `autoLayerTiles` | Array | AutoLayer | Array of generated tiles |

Sources: [docs/JSON_DOC.md:102-129]()

## Entity Instances and Fields

Entity instances represent entities placed in an Entity layer:

```mermaid
graph TD
    EntityInstance["EntityInstance"] --> Identifier["__identifier: String"]
    EntityInstance --> IID["iid: String"]
    EntityInstance --> Position["px: [x,y]"]
    EntityInstance --> Grid["__grid: [x,y]"]
    EntityInstance --> Size["width, height: Int"]
    EntityInstance --> Fields["fieldInstances[]"]
    
    Fields --> Field1["FieldInstance"]
    Field1 --> FieldId["__identifier: String"]
    Field1 --> FieldType["__type: String"]
    Field1 --> FieldValue["__value: (varies by type)"]
```

Key fields in entity instances:

| Field | Type | Description |
|-------|------|-------------|
| `__identifier` | String | Entity definition identifier |
| `iid` | String | Unique instance identifier |
| `px` | Array[Int] | Pixel coordinates [x,y] |
| `fieldInstances` | Array | Custom field values |

Sources: [docs/JSON_DOC.md:144-161](), [docs/JSON_SCHEMA.json:504-641]()

### Field Instances

Field instances contain values for custom fields defined in entity or level definitions:

| Field | Type | Description |
|-------|------|-------------|
| `__identifier` | String | Field definition identifier |
| `__type` | String | Type (Int, Float, String, Enum, etc.) |
| `__value` | Varies | The actual value (type depends on `__type`) |

Sources: [docs/JSON_DOC.md:163-171](), [docs/JSON_SCHEMA.json:447-502]()

## External Level Files

For large projects, LDtk provides an option to store level data in separate files:

```mermaid
flowchart LR
    MainFile["project.ldtk"] --> Defs["All definitions"]
    MainFile --> LevelMeta["Level metadata"]
    LevelMeta --> ExternalPath["externalRelPath: String"]
    ExternalPath --> LevelFile["level_0000.ldtkl"]
    LevelFile --> LayerData["Full layer data"]
```

When `externalLevels` is enabled:
- The main project file contains all definitions and level metadata
- The `layerInstances` field in the main file is null
- Each level has an `externalRelPath` pointing to a `.ldtkl` file
- The `.ldtkl` file contains the complete level data

Sources: [docs/JSON_DOC.md:73-75]()

## Schema and Documentation Generation

LDtk's JSON schema and documentation are generated from the Haxe source code:

```mermaid
flowchart LR
    HaxeTypes["Haxe Type Definitions"] --> DocGenerator["DocGenerator.hx"]
    DocGenerator --> JSONSchema["JSON_SCHEMA.json"]
    DocGenerator --> MinSchema["MINIMAL_JSON_SCHEMA.json"]
    DocGenerator --> MarkdownDoc["JSON_DOC.md"]
    
    JSONSchema --> QuickType["npm run quicktype"]
    QuickType --> TypeDefs["Generated Type Definitions"]
    TypeDefs --> CS["C#"]
    TypeDefs --> JS["JavaScript"]
    TypeDefs --> PY["Python"]
    TypeDefs --> RS["Rust"]
    TypeDefs --> GO["Go"]
    TypeDefs --> CPP["C++"]
```

Sources: [src/docGenerator/DocGenerator.hx:1-9](), [src/docGenerator/DocGenerator.hx:84-187](), [app/package.json:20-26]()

## Schema Variants

LDtk provides two JSON schema variants:

1. **Full Schema** (`JSON_SCHEMA.json`): Comprehensive schema including all fields, even those primarily used by the editor.

2. **Minimal Schema** (`MINIMAL_JSON_SCHEMA.json`): Streamlined schema focusing on fields relevant for game developers, excluding editor-specific and deprecated fields.

Sources: [src/docGenerator/DocGenerator.hx:168-173](), [docs/JSON_SCHEMA.json:1-6](), [docs/MINIMAL_JSON_SCHEMA.json:1-6]()

## Versioning and Compatibility

The JSON format includes:

- `jsonVersion` field indicating the format version
- Deprecation markers in the schema and documentation
- Version badges indicating when fields were added, changed, or removed

This versioning system helps maintain backward compatibility while allowing the format to evolve.

Sources: [docs/JSON_DOC.md:1-2](), [docs/JSON_DOC.md:15-16](), [docs/version.txt:1]()

## Practical Usage

When integrating LDtk levels into your game, focus on:

1. **Parsing the JSON**: Using standard JSON parsers in your language
2. **Working with levels**: Processing the `levels` array
3. **Rendering layers**: Each layer type has specific data structures
4. **Entity instances**: Converting entity data into your game's entity system

For more complex projects, you may benefit from using the generated type definitions for your programming language, available in the `docs/quicktype/` directory.

Sources: [docs/quicktype/LdtkJson.cs:1-8](), [docs/quicktype/LdtkJson.js:1-9](), [docs/quicktype/LdtkJson.py:1-6](), [docs/quicktype/LdtkJson.rs:1-12](), [docs/quicktype/LdtkJson.go:1-7](), [docs/quicktype/LdtkJson.cpp:1-9]()

---

# Page: External Integrations

# External Integrations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/img/stripesLight.png
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- app/package.json
- docs/JSON_DOC.md
- docs/JSON_SCHEMA.json
- docs/MINIMAL_JSON_SCHEMA.json
- docs/quicktype/LdtkJson.cpp
- docs/quicktype/LdtkJson.cs
- docs/quicktype/LdtkJson.go
- docs/quicktype/LdtkJson.js
- docs/quicktype/LdtkJson.py
- docs/quicktype/LdtkJson.rs
- docs/version.txt
- src/docGenerator/DocGenerator.hx

</details>



This page documents how LDtk integrates with external game engines and development tools. This includes JSON format exporting, integration mechanisms with game engines, generated type definitions, and customizable export options.

For information about the internal LDtk project structure, see [Core Concepts](#2).

## JSON Format and Schema

LDtk primarily interfaces with external tools through its JSON file format, which follows a well-defined schema. This JSON data contains all project information, level layouts, entity properties, and definitions.

```mermaid
graph TD
    Root["LdtkJsonRoot"] --> Project["Project Settings"]
    Root --> Levels["Levels Array"]
    Root --> Defs["Definitions"]
    Root --> Worlds["Worlds Array"]
    Root --> Toc["Table of Contents"]
    
    Defs --> EntDefs["Entity Definitions"]
    Defs --> LayerDefs["Layer Definitions"]
    Defs --> TilesetDefs["Tileset Definitions"]
    Defs --> EnumDefs["Enum Definitions"]
    
    Levels --> LevelSettings["Level Settings"]
    Levels --> LayerInstances["Layer Instances"]
    
    LayerInstances --> EntityInstances["Entity Instances"]
    LayerInstances --> TileInstances["Tile Instances"]
    LayerInstances --> IntGridCsv["IntGrid Values"]
```

### Schema Generation

LDtk automatically generates JSON schema and documentation through the `DocGenerator` class. The system extracts type information directly from the codebase, ensuring the schema stays synchronized with the actual implementation.

```mermaid
flowchart TD
    TypeDefs["Haxe Type Definitions"] --> DocGen["DocGenerator.hx"]
    DocGen --> Schema["JSON_SCHEMA.json"]
    DocGen --> MinSchema["MINIMAL_JSON_SCHEMA.json"]
    DocGen --> DocMd["JSON_DOC.md"]
    DocGen --> VersionFile["version.txt"]

    Schema --> QuickType["QuickType Generator"]
    QuickType --> CSTypes["C# Types"]
    QuickType --> JSTypes["JavaScript Types"]
    QuickType --> PyTypes["Python Types"]
    QuickType --> RsTypes["Rust Types"]
    QuickType --> GoTypes["Go Types"]
    QuickType --> CppTypes["C++ Types"]
```

Sources: [src/docGenerator/DocGenerator.hx:82-188](), [app/package.json:20-26]()

### Standard vs. Minimal Schema

LDtk generates two versions of its JSON schema:

1. **Full Schema**: Complete documentation of all fields, including editor-specific ones
2. **Minimal Schema**: Excludes fields marked as `internal` or `deprecated`, optimized for game engine integration

Sources: [src/docGenerator/DocGenerator.hx:169-173](), [docs/MINIMAL_JSON_SCHEMA.json:1-20]()

## Type Definitions

To facilitate integration with various programming languages, LDtk automatically generates strongly-typed definitions using QuickType.

| Language | Output File | Command |
|----------|------------|---------|
| C# | LdtkJson.cs | qt-cs |
| JavaScript | LdtkJson.js | qt-js |
| Python | LdtkJson.py | qt-py |
| Rust | LdtkJson.rs | qt-rs |
| Go | LdtkJson.go | qt-go |
| C++ | LdtkJson.cpp | qt-cpp |

Type definitions are regenerated whenever the schema is updated, ensuring they remain consistent with the current format.

Sources: [app/package.json:20-26](), [docs/quicktype/LdtkJson.rs:1-20](), [docs/quicktype/LdtkJson.cs:1-15]()

## Export Options

LDtk offers several export options to facilitate integration with different game engines and workflows:

### External Levels

Setting `externalLevels` to `true` exports each level to a separate `.ldtkl` file, allowing levels to be loaded individually:

```mermaid
flowchart LR
    Project["Project.ldtk"] --> Defs["Definitions"]
    Project --> LvlRefs["Level References"]
    LvlRefs --> Level1["Level_0.ldtkl"]
    LvlRefs --> Level2["Level_1.ldtkl"]
    LvlRefs --> Level3["Level_2.ldtkl"]
```

Sources: [docs/JSON_DOC.md:66-77]()

### Tiled Export

When `exportTiled` is enabled, LDtk generates Tiled-compatible files alongside the LDtk JSON:

```mermaid
flowchart TD
    LDtk["LDtk Project"] --> LdtkJson["project.ldtk"]
    LDtk --> TiledTmx["project.tmx"]
    LDtk --> TiledTsx["tilesets.tsx"]
```

Sources: [docs/JSON_DOC.md:40]()

### Image Export

The `imageExportMode` setting controls how PNG images are exported:

| Mode | Description |
|------|-------------|
| None | No images exported |
| OneImagePerLayer | Each layer exported as separate image |
| OneImagePerLevel | Each level exported as single image |
| LayersAndLevels | Both layer and level images exported |

Sources: [docs/JSON_DOC.md:43]()

### Simplified Export

The `simplifiedExport` option generates a more compact JSON file that excludes editor-only fields, making it easier for game engines to parse:

```mermaid
flowchart LR
    LDtk["LDtk Editor"] --> FullJSON["Complete JSON"]
    LDtk --> SimpleJSON["Simplified JSON"]
    SimpleJSON --> GameEngine["Game Engine"]
```

Sources: [docs/JSON_DOC.md:48]()

## Custom Commands

LDtk allows defining custom command-line operations to automate integration with external tools. These commands can be triggered manually or at specific events.

Command structure:
```json
{
  "command": "node path/to/script.js",
  "when": "AfterSave"
}
```

Possible trigger values (`when`):
- `Manual`: Run when triggered manually
- `AfterLoad`: Run after project is loaded
- `BeforeSave`: Run before saving project
- `AfterSave`: Run after project is saved

This feature enables custom export workflows, build processes, or automation with external tools.

Sources: [docs/JSON_DOC.md:29]()

## Table of Contents (TOC)

LDtk can generate a Table of Contents containing references to entities marked with the `exportToToc` flag. This helps game engines quickly locate important entities without parsing the entire level data.

```mermaid
flowchart TD
    Project["LDtk Project"] --> TOC["Table of Contents"]
    TOC --> EntityRef1["Entity Reference 1"]
    TOC --> EntityRef2["Entity Reference 2"]
    EntityRef1 --> Position["World Position"]
    EntityRef1 --> CustomFields["Field Values"]
    EntityRef1 --> IIDs["Unique IDs"]
```

Sources: [docs/JSON_DOC.md:20](), [app/extraFiles/samples/Entities.ldtk:16-25]()

## Sample Projects

LDtk includes several sample projects demonstrating features relevant to external integrations:

1. **Entities**: Demonstrates entity structures and field types
2. **WorldMap_GridVania_layout**: Shows GridVania world layout
3. **Typical_TopDown_example**: Demonstrates top-down game structure
4. **Typical_2D_platformer_example**: Shows platformer structure
5. **SeparateLevelFiles**: Demonstrates external level files feature
6. **Test_file_for_API_showing_all_features**: Comprehensive sample for API testing

These samples can be used to test integration code with diverse features.

Sources: [app/extraFiles/samples/Entities.ldtk:1-50](), [app/extraFiles/samples/WorldMap_GridVania_layout.ldtk:1-50](), [app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk:11-70]()

## Integration Workflow

A typical workflow for integrating LDtk with a game engine involves:

```mermaid
flowchart TD
    Start["Configure Export Settings"] --> Export["Export to Desired Format"]
    Export --> Parse["Parse JSON Using Type Definitions"]
    Parse --> Convert["Convert to Engine Objects"]
    Convert --> Use["Use in Game"]
    
    Commands["Custom Commands"] --> |"Automate"| Export
    
    subgraph "Game Engine"
        Parse
        Convert
        Use
    end
    
    subgraph "LDtk Editor"
        Start
        Export
        Commands
    end
```

Sources: [docs/JSON_DOC.md:30-50]()

## Common Integration Patterns

The following patterns are frequently used when integrating LDtk with game engines:

1. **Direct JSON Parsing**: Parse the JSON file directly using the engine's JSON parser
2. **Generated Types**: Use the generated type definitions to deserialize the JSON
3. **Helper Libraries**: Use third-party libraries designed for specific engines
4. **Custom Pipeline Tools**: Create custom tools to convert LDtk data to engine-specific formats

The approach depends on the complexity of your project and the capabilities of your target engine.

Sources: [docs/JSON_SCHEMA.json:1-20](), [docs/quicktype/LdtkJson.rs:1-15]()

## Version Information

LDtk maintains version information in multiple locations:

- `jsonVersion` field in the JSON data
- `version.txt` file in the docs directory
- `appBuildId` in the JSON indicating the build number

This allows engines to handle different LDtk file versions appropriately.

Sources: [docs/version.txt:1](), [docs/JSON_DOC.md:18]()

---

# Page: Sample Projects

# Sample Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- tests/_empty.ldtk
- tests/atlas/collisions.png
- tests/cdbIcons.ldtk
- tests/lab1.ldtk
- tests/labRefs.ldtk
- tests/multiWorldsTest.ldtk

</details>



LDtk provides a collection of sample projects that demonstrate various features and capabilities of the level editor. These examples serve as both learning resources and starting points for your own projects. They showcase different world layouts, entity systems, auto-layer techniques, and other key features of LDtk.

## Overview of Sample Projects

LDtk includes several sample projects that cover different aspects of the editor's functionality. These projects are located in the `app/extraFiles/samples/` directory and can be loaded directly through the LDtk application.

```mermaid
graph TD
    subgraph "Sample Projects by Category"
        WorldLayouts["World Layouts"] --> GridVania["GridVania Layout"]
        WorldLayouts --> FreeLayout["Free Layout"]
        WorldLayouts --> LinearLayout["Linear Layout"]
        
        GameTypes["Game Types"] --> Platformer["2D Platformer"]
        GameTypes --> TopDown["Top-Down View"]
        
        Features["Features"] --> Entities["Entity Demonstrations"]
        Features --> AutoLayers["Auto-Layer Examples"]
        Features --> API["API Testing File"]
        Features --> Separate["Separate Level Files"]
    end
    
    GridVania --> |"Example"| WorldMap_GridVania["WorldMap_GridVania_layout.ldtk"]
    FreeLayout --> |"Example"| WorldMap_Free["WorldMap_Free_layout.ldtk"]
    
    Platformer --> |"Example"| PlatformerExample["Typical_2D_platformer_example.ldtk"]
    TopDown --> |"Example"| TopDownExample["Typical_TopDown_example.ldtk"]
    
    Entities --> |"Example"| EntitiesFile["Entities.ldtk"]
    AutoLayers --> |"Basic"| AutoLayers1["AutoLayers_1_basic.ldtk"]
    AutoLayers --> |"Stamps"| AutoLayers2["AutoLayers_2_stamps.ldtk"]
    AutoLayers --> |"Mosaic"| AutoLayers3["AutoLayers_3_Mosaic.ldtk"]
    AutoLayers --> |"More"| AutoLayersMore["...more examples"]
    
    API --> |"Example"| TestFile["Test_file_for_API_showing_all_features.ldtk"]
    Separate --> |"Example"| SeparateFiles["SeparateLevelFiles.ldtk"]
```

Sources: [app/extraFiles/samples/Entities.ldtk:1-1700](), [app/extraFiles/samples/WorldMap_GridVania_layout.ldtk:1-100](), [app/extraFiles/samples/Typical_TopDown_example.ldtk:1-100](), [app/extraFiles/samples/Typical_2D_platformer_example.ldtk:1-100](), [app/extraFiles/samples/WorldMap_Free_layout.ldtk:1-100](), [app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk:1-100](), [app/extraFiles/samples/AutoLayers_1_basic.ldtk:1-100](), [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:1-100](), [app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk:1-100](), [app/extraFiles/samples/SeparateLevelFiles.ldtk:1-100]()

## World Layout Examples

LDtk supports multiple world layout types, and the sample projects demonstrate these different approaches to organizing your game levels.

### GridVania Layout

The `WorldMap_GridVania_layout.ldtk` sample demonstrates the GridVania world layout, where levels are organized on a grid. This layout is particularly useful for metroidvania-style games or any game with a structured world map.

Key features demonstrated:
- Levels organized on a large grid with a clean navigational structure
- Multiple world layers (accessible via Page Up/Down)
- Proper level interconnections

```mermaid
graph TB
    subgraph "GridVania Layout Structure"
        WorldGrid["World Grid<br>(256x256 units)"]
        Level1["Level 1"]
        Level2["Level 2"]
        Level3["Level 3"]
        
        WorldGrid --- Level1
        WorldGrid --- Level2
        WorldGrid --- Level3
        
        Layer1["World Layer 1"]
        Layer2["World Layer 2"]
        
        Layer1 --- Level1
        Layer1 --- Level2
        Layer2 --- Level3
    end
```

Sources: [app/extraFiles/samples/WorldMap_GridVania_layout.ldtk:1-54](), [app/extraFiles/samples/WorldMap_GridVania_layout.ldtk:31-42]()

### Free Layout

The `WorldMap_Free_layout.ldtk` sample shows how levels can be positioned freely in 2D space. This layout provides maximum flexibility for designing non-linear world maps.

Key features demonstrated:
- Free positioning of levels in 2D space
- Multiple world layers for complex 3D-like arrangements
- Overlap between levels for creative world design

Sources: [app/extraFiles/samples/WorldMap_Free_layout.ldtk:1-40]()

## Game Type Examples

LDtk includes sample projects that demonstrate typical setups for common game genres.

### 2D Platformer

The `Typical_2D_platformer_example.ldtk` sample shows a configuration optimized for 2D platformers.

Key features demonstrated:
- Layer structure appropriate for platformers
- Auto-rendered walls with proper tile connections
- Entity placement for gameplay elements
- Collision layer setup

```mermaid
graph TD
    subgraph "2D Platformer Layer Structure"
        Entities["Entities Layer<br>(Player, Enemies, Items)"]
        Shadows["Wall_shadows Layer<br>(Decorative shadows)"]
        Collisions["Collisions Layer<br>(IntGrid with wall values)"]
        
        Collisions --> |"Auto-generates"| Shadows
        Collisions --> |"Defines"| Physics["Physics Boundaries"]
        Entities --> |"Interacts with"| Physics
    end
```

Sources: [app/extraFiles/samples/Typical_2D_platformer_example.ldtk:1-100](), [app/extraFiles/samples/Typical_2D_platformer_example.ldtk:40-57]()

### Top-Down View

The `Typical_TopDown_example.ldtk` sample demonstrates a setup for top-down view games.

Key features demonstrated:
- Vertical offset technique for the "Wall_tops" layer (-16px)
- Layer configuration for top-down perspective
- Auto-layer rules for walls, shadows, and decor
- Minimal tileset approach that maximizes visual variety

```mermaid
graph TD
    subgraph "Top-Down View Layer Structure"
        Entities["Entities Layer"]
        WallTops["Wall_tops Layer<br>(Vertical offset: -16px)"]
        Collisions["Collisions Layer<br>(IntGrid with values)"]
        
        Collisions --> |"Auto-generates"| WallTops
        Collisions --> |"Auto-generates"| Shadows["Shadows Layer"]
        Collisions --> |"Defines"| Physics["Physics Boundaries"]
    end
```

Sources: [app/extraFiles/samples/Typical_TopDown_example.ldtk:1-100](), [app/extraFiles/samples/Typical_TopDown_example.ldtk:54-55]()

## Entity Demonstration

The `Entities.ldtk` sample showcases entities and their custom field types, demonstrating how to create and configure various gameplay elements.

Key features demonstrated:
- Entity definitions with custom properties
- Array, enum, color, and point field types
- Entity referencing (e.g., triggers linked to other entities)
- Proper layer organization for entities

```mermaid
graph TD
    subgraph "Entity System Structure"
        EntityDefs["Entity Definitions"] --> |"Has Fields"| FieldDefs["Field Definitions<br>(Int, Bool, Enum, Array, etc.)"]
        EntityDefs --> |"Creates Instances"| EntityInstances["Entity Instances<br>(In Level)"]
        EntityInstances --> |"Contains"| FieldValues["Field Values"]
        
        EntityDefs --> PlayerStart["PlayerStart<br>(Max Count: 1)"]
        EntityDefs --> Enemy["Enemy<br>(With patrol points)"]
        EntityDefs --> Chest["Chest<br>(With contents)"]
        EntityDefs --> SpotLight["SpotLight<br>(Radius, colors, intensity)"]
    end
```

Sources: [app/extraFiles/samples/Entities.ldtk:1-1700](), [app/extraFiles/samples/Entities.ldtk:49-49](), [app/extraFiles/samples/Entities.ldtk:644-1347]()

## Auto-Layer Examples

LDtk provides several samples demonstrating the powerful auto-layer system, which allows automatic tile generation based on rules.

### Basic Auto-Layers

The `AutoLayers_1_basic.ldtk` sample introduces the auto-layer concept.

Key features demonstrated:
- Basic rule creation for auto-tiling
- IntGrid to visual tile conversion
- Rule-based tile generation

Sources: [app/extraFiles/samples/AutoLayers_1_basic.ldtk:1-100](), [app/extraFiles/samples/AutoLayers_1_basic.ldtk:40-42]()

### Stamps in Auto-Layers

The `AutoLayers_2_stamps.ldtk` sample shows how to use stamps, which are groups of tiles that are placed together through rules.

Key features demonstrated:
- Stamp definition and usage
- Complex multi-tile patterns
- Rule-based stamp placement

```mermaid
graph LR
    subgraph "Auto-Layer Stamp System"
        Rule["Rule definition"] --> |"Has"| Pattern["Pattern matrix<br>(e.g., 3x3 cells)"]
        Rule --> |"Outputs"| Stamp["Stamp<br>(Group of multiple tiles)"]
        
        IntGrid["IntGrid Value"] --> |"Matches"| Pattern
        Pattern --> |"Triggers"| RuleApplication["Rule application"]
        RuleApplication --> |"Places"| Stamp
    end
```

Sources: [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:1-100](), [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:40-41](), [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:72-164]()

### Complex Mosaics

The `AutoLayers_3_Mosaic.ldtk` sample demonstrates how rules can create complex but dynamic mosaics.

Key features demonstrated:
- Advanced rule patterns for creating intricate mosaics
- Tile selection and placement strategies
- Multi-rule combinations for complex results

Sources: [app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk:1-100](), [app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk:40-41]()

## Special Features

### Separate Level Files

The `SeparateLevelFiles.ldtk` sample demonstrates how to configure a project to store levels in separate files.

Key features demonstrated:
- External level file storage
- Project organization with separate files
- Transparent editing workflow despite file separation

```mermaid
graph TD
    subgraph "Separate Level Files Structure"
        MainFile["Main .ldtk File"] --> |"References"| LevelFile1["Level_0.ldtkl"]
        MainFile --> |"References"| LevelFile2["Level_1.ldtkl"]
        MainFile --> |"References"| LevelFile3["Level_2.ldtkl"]
        
        MainConfig["Configuration<br>externalLevels: true"] --> MainFile
    end
```

Sources: [app/extraFiles/samples/SeparateLevelFiles.ldtk:1-100](), [app/extraFiles/samples/SeparateLevelFiles.ldtk:30-31](), [app/extraFiles/samples/SeparateLevelFiles.ldtk:40-41]()

### API Testing File

The `Test_file_for_API_showing_all_features.ldtk` is a comprehensive file that includes examples of nearly all LDtk features, designed for testing API implementations.

Key features demonstrated:
- All field types and configurations
- Various layer types and settings
- Complete entity and rule definitions
- Multiple level configurations

Sources: [app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk:1-100](), [app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk:67-68]()

## Using Sample Projects

To use a sample project:

1. Open LDtk
2. Use File -> Open Sample to browse and load available samples
3. Explore the project structure, layers, entities, and rules
4. Experiment by modifying elements to understand their behavior
5. Use as a reference or starting point for your own projects

```mermaid
flowchart TD
    Start["Open LDtk"] --> OpenSample["File -> Open Sample"]
    OpenSample --> SelectSample["Select a sample project"]
    SelectSample --> Explore["Explore project structure"]
    Explore --> A["Examine Layers"]
    Explore --> B["Study Entities"]
    Explore --> C["Analyze Rules"]
    Explore --> D["Test World Navigation"]
    A --> Learn["Understand concepts"]
    B --> Learn
    C --> Learn
    D --> Learn
    Learn --> Create["Apply to your own projects"]
```

Sources: [app/extraFiles/samples/Entities.ldtk:1-50](), [app/extraFiles/samples/WorldMap_GridVania_layout.ldtk:1-50](), [app/extraFiles/samples/Typical_TopDown_example.ldtk:1-50]()

## Sample Project Structure Examination

Let's examine the structure of a typical sample project to understand the key components:

```mermaid
graph TD
    subgraph "LDtk Project Structure"
        Header["__header__<br>(Version, app info)"]
        WorldSettings["World Settings<br>(Layout, grid size)"]
        Definitions["Definitions<br>(Layers, entities, tilesets)"]
        Levels["Levels<br>(Individual game levels)"]
        
        Header --> ProjectFile["Project File (.ldtk)"]
        WorldSettings --> ProjectFile
        Definitions --> ProjectFile
        Levels --> ProjectFile
        
        Definitions --> LayerDefs["Layer Definitions"]
        Definitions --> EntityDefs["Entity Definitions"]
        Definitions --> TilesetDefs["Tileset Definitions"]
        Definitions --> EnumDefs["Enum Definitions"]
        
        LayerDefs --> IntGridLayerDef["IntGrid Layer Def"]
        LayerDefs --> EntityLayerDef["Entity Layer Def"]
        LayerDefs --> TileLayerDef["Tile Layer Def"]
        LayerDefs --> AutoLayerDef["Auto Layer Def"]
        
        AutoLayerDef --> RuleGroups["Rule Groups"]
        RuleGroups --> Rules["Individual Rules"]
        Rules --> Pattern["Rule Pattern"]
        Rules --> TileSelection["Tile Selection"]
    end
```

Sources: [app/extraFiles/samples/Entities.ldtk:1-50](), [app/extraFiles/samples/Entities.ldtk:52-643]()

## Integration with Code

When using these sample projects in your own game development, you'll typically load and parse the LDtk JSON format. Here's how the sample projects relate to the core data model in the codebase:

```mermaid
graph LR
    subgraph "LDtk JSON to Game Integration"
        LdtkFile["LDtk Project File"] --> |"Loads into"| Project["Project Data Structure"]
        Project --> |"Contains"| Worlds["Worlds"]
        Worlds --> |"Contains"| Levels["Levels"]
        Levels --> |"Contains"| LayerInstances["Layer Instances"]
        LayerInstances --> |"Contains"| EntityInstances["Entity Instances"]
        
        EntityInstances --> |"Read by"| GameEntityFactory["Game Entity Factory"]
        LayerInstances --> |"Read by"| TileMapRenderer["Tile Map Renderer"]
        Levels --> |"Read by"| LevelLoader["Level Loader"]
        
        GameEntityFactory --> |"Creates"| GameEntities["Game Entities"]
        TileMapRenderer --> |"Renders"| GameTilemap["Game Tilemap"]
        LevelLoader --> |"Initializes"| GameLevel["Game Level"]
    end
```

Sources: [app/extraFiles/samples/Entities.ldtk:1-50](), [app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk:1-50]()

## Conclusion

The sample projects included with LDtk provide a comprehensive overview of the editor's capabilities and serve as valuable learning resources. By examining and experimenting with these samples, you can quickly understand how to implement various game design patterns and leverage LDtk's powerful features in your own projects.

When starting a new project, consider which sample best matches your game type and use it as a foundation, adapting the layer structure, entity definitions, and auto-layer rules to suit your specific needs.

---

# Page: Rendering System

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

# Page: World Rendering

# World Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/entityInstanceEditor.html
- app/assets/tpl/levelInstanceForm.html
- app/assets/tpl/worldPanel.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- src/electron.renderer/GenericLevelElementGroup.hx
- src/electron.renderer/Tool.hx
- src/electron.renderer/WorldTool.hx
- src/electron.renderer/data/Level.hx
- src/electron.renderer/display/Rulers.hx
- src/electron.renderer/display/WorldRender.hx
- src/electron.renderer/tool/ResizeTool.hx
- src/electron.renderer/tool/SelectionTool.hx
- src/electron.renderer/tool/lt/EntityTool.hx
- src/electron.renderer/tool/lt/IntGridTool.hx
- src/electron.renderer/tool/lt/TileTool.hx
- src/electron.renderer/ui/Cursor.hx
- src/electron.renderer/ui/EntityInstanceEditor.hx
- src/electron.renderer/ui/LevelInstanceForm.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx

</details>



This page documents the World Rendering system in LDtk, which is responsible for visualizing worlds and their contained levels in the editor. The system handles various aspects like level placement visualization, world grid rendering, and depth management. For information about rendering individual level contents like layers and entities, see [Layer Rendering](#5.2) and [Entity Rendering](#5.3).

## Overview

The World Rendering system is implemented primarily in the `WorldRender` class, which manages the visualization of all world elements. It provides a high-level view of multiple levels arranged according to the project's world layout, with various visual aids to help users navigate and understand the world structure.

```mermaid
graph TD
    subgraph "Core Components"
        Editor["Editor"] --> WorldRender["WorldRender"]
        Editor --> Camera["Camera"]
        WorldRender --> WorldBg["World Background"]
        WorldRender --> WorldGrids["Grid Visualization"]
        WorldRender --> WorldLayers["Depth Layers"]
        WorldRender --> LevelRenderers["Level Renderers"]
    end
    
    subgraph "World View Elements"
        WorldBg
        WorldGrids --> SmallGrid["smallGrid"]
        WorldGrids --> LargeGrid["largeGrid"]
        Axes["axeH/axeV"]
        Title["World Title"]
        WorldBounds["World Boundaries"]
    end
    
    subgraph "Level Visualization"
        LevelRenderers --> LevelVisuals["Level Visuals"]
        LevelVisuals --> BgWrapper["Background"]
        LevelVisuals --> Outline["Level Outline"]
        LevelVisuals --> ContentRender["Simplified Content"]
        LevelVisuals --> Fields["Custom Fields"]
        LevelVisuals --> Identifier["Level Identifier"]
    end
```

Sources:
- `src/electron.renderer/display/WorldRender.hx:23-48`
- `src/electron.renderer/display/WorldRender.hx:55-97`

## Level Rendering Structure

Each level in the world view is represented by a `WorldLevelRender` structure that manages its visual representation:

```mermaid
classDiagram
    class WorldLevelRender {
        worldIid: String
        uid: Int
        rect: WorldRect
        
        bgWrapper: h2d.Object
        outline: h2d.Graphics
        render: h2d.Object
        edgeLayers: Map~Int, h2d.TileGroup~
        fadeMask: h2d.Bitmap
        identifier: h2d.ScaleGrid
        
        renderInvalidated: Bool
        fieldsInvalidated: Bool
        identifierInvalidated: Bool
        boundsInvalidated: Bool
        
        fieldsRender: h2d.Flow
    }
```

The structure tracks both visual elements and invalidation flags that indicate when different aspects need to be updated.

Sources:
- `src/electron.renderer/display/WorldRender.hx:3-21`
- `src/electron.renderer/display/WorldRender.hx:414-437`

## World Depth System

LDtk supports organizing levels at different depths within a world, creating a layered 3D-like visualization:

```mermaid
graph TD
    subgraph "World Depth Management"
        WorldRender["WorldRender"] --> worldLayers["worldLayers Map"]
        worldLayers --> Depth0["Depth 0 (Current)"]
        worldLayers --> DepthMinus1["Depth -1 (Above)"]
        worldLayers --> DepthPlus1["Depth +1 (Below)"]
        
        Depth0 --> LevelA["Level A"]
        Depth0 --> LevelB["Level B"]
        DepthMinus1 --> LevelC["Level C"]
        DepthPlus1 --> LevelD["Level D"]
    end
    
    subgraph "Visual Representation"
        LevelA --> FullVisibility["Normal Visibility"]
        LevelB --> FullVisibility
        LevelC --> ReducedOpacityAbove["Reduced Opacity (45%)"]
        LevelD --> ReducedOpacityBelow["Reduced Opacity (15%)"]
    end
```

Levels at different depths have adjusted visual styles to indicate their position in the world stack. This is managed by the `applyWorldDepth` and `sortWorldDepths` methods.

Sources:
- `src/electron.renderer/display/WorldRender.hx:380-407`
- `src/electron.renderer/display/WorldRender.hx:676-725`

## Rendering Process

The world rendering process involves multiple steps to create an efficient and responsive visualization:

```mermaid
flowchart TD
    subgraph "Initial Render"
        renderAll["renderAll()"] --> ClearOld["Clear Previous Renders"]
        ClearOld --> InitLevels["Initialize World Levels"]
        InitLevels --> InvalidateAll["Invalidate All Components"]
        InvalidateAll --> RenderComponents["Render World Components"]
    end
    
    subgraph "World Components"
        RenderComponents --> renderWorldBg["Render Background"]
        RenderComponents --> updateAxesPos["Position Axes"]
        RenderComponents --> renderGrids["Render Grids"]
        RenderComponents --> renderWorldBounds["Render Boundaries"]
        RenderComponents --> updateLayout["Update Layout"]
    end
    
    subgraph "Continuous Updates"
        postUpdate["postUpdate()"] --> ProcessInvalidations["Process Invalidations"]
        ProcessInvalidations --> RenderInvalidatedLevels["Render Invalidated Levels"]
        ProcessInvalidations --> UpdateInvalidatedBounds["Update Invalidated Bounds"]
        ProcessInvalidations --> UpdateInvalidatedFields["Update Invalidated Fields"]
        ProcessInvalidations --> UpdateInvalidatedIdentifiers["Update Invalidated Identifiers"]
    end
```

Sources:
- `src/electron.renderer/display/WorldRender.hx:441-465`
- `src/electron.renderer/display/WorldRender.hx:1100-1180`

## World Layout Types

LDtk supports different world layout types, each affecting how levels are positioned and rendered:

### Layout Visualization

```mermaid
graph TD
    subgraph "Layout Types"
        Free["Free Layout"]
        GridVania["GridVania Layout"]
        LinearH["Linear Horizontal"]
        LinearV["Linear Vertical"]
    end
    
    subgraph "Grid Rendering"
        Free --> SmallGrid["Small Grid Only"]
        GridVania --> BothGrids["Small + Large Grids"]
        LinearH --> NoGrids["No Grids"]
        LinearV --> NoGrids
    end
    
    subgraph "Level Positioning"
        Free --> FreePosition["Freely Positioned"]
        GridVania --> GridPosition["Grid-Based Position"]
        LinearH --> HorizontalLine["Fixed Horizontal Line"]
        LinearV --> VerticalLine["Fixed Vertical Line"]
    end
```

Each layout type is handled differently during rendering, particularly for grids and axes.

Sources:
- `src/electron.renderer/display/WorldRender.hx:560-611`
- `src/electron.renderer/WorldTool.hx:189-214`

## Level Visibility Management

The visibility of levels depends on the editor mode, selection state, and world depth:

```mermaid
flowchart TD
    updateLevelVisibility["updateLevelVisibility()"] --> CheckEditorMode["Check Editor Mode"]
    
    CheckEditorMode -->|World Mode| WorldModeVis["World Mode Visibility"]
    CheckEditorMode -->|Level Mode| LevelModeVis["Level Mode Visibility"]
    
    WorldModeVis --> CheckDepth["Check Level Depth"]
    CheckDepth -->|Same as Current| FullVis["Full Visibility"]
    CheckDepth -->|Different| AdjustOpacity["Adjust Opacity"]
    
    LevelModeVis --> CheckCurrent["Is Current Level?"]
    CheckCurrent -->|Yes| Hide["Hide (Shown in Level Render)"]
    CheckCurrent -->|No| CheckDist["Check Distance to Current"]
    
    CheckDist -->|Near| FadeNearby["Show Faded with Edge Tiles"]
    CheckDist -->|Far| HideFar["Hide Completely"]
```

Sources:
- `src/electron.renderer/display/WorldRender.hx:676-725`

## Level Content Rendering

When rendering levels in world view, a simplified version of the level content is displayed:

```mermaid
flowchart TD
    renderWorldLevel["renderWorldLevel()"] --> ClearLevel["Clear Level Renderers"]
    ClearLevel --> RenderBg["Render Background Elements"]
    RenderBg --> ProcessLayers["Process Layer Instances"]
    
    ProcessLayers --> RenderSimplified["Render Simplified Content"]
    RenderSimplified --> IntGrid["Simplified IntGrid"]
    RenderSimplified --> AutoLayer["Simplified AutoLayer"]
    RenderSimplified --> Tiles["Simplified Tiles"]
    
    ProcessLayers --> CheckCustomTile["Check Custom Tile Field"]
    CheckCustomTile -->|Present| RenderTile["Render Custom Tile"]
    
    ProcessLayers --> RenderBounds["Render Level Bounds"]
    RenderBounds --> SetupIdentifier["Setup Level Identifier"]
```

The world view uses pixel grids and average colors to represent level content efficiently.

Sources:
- `src/electron.renderer/display/WorldRender.hx:806-976`

## Nearby Tile Rendering

For better context when editing a level, LDtk can render edges of nearby levels:

```mermaid
flowchart TD
    subgraph "Nearby Tile Rendering"
        CheckOption["Check Nearby Tiles Option"] -->|Enabled| FindTouching["Find Touching Levels"]
        FindTouching --> RenderEdges["Render Edge Tiles"]
        
        RenderEdges --> CollectLayers["Collect Layer Instances"]
        CollectLayers --> FilterLayers["Filter Renderable Layers"]
        FilterLayers --> CheckCoords["Check Coordinates"]
        CheckCoords -->|In Edge Range| RenderTiles["Render Actual Tiles"]
    end
```

This feature shows actual tiles (not simplified representations) from nearby levels that are within a certain distance of the current level.

Sources:
- `src/electron.renderer/display/WorldRender.hx:836-890`

## Invalidation System

To optimize performance, the World Rendering system uses an invalidation mechanism:

```mermaid
flowchart TD
    GlobalEvent["Global Event"] --> onGlobalEvent["onGlobalEvent()"]
    onGlobalEvent --> InvalidationSystem["Invalidation System"]
    
    InvalidationSystem --> invalidateLevelRender["invalidateLevelRender()"]
    InvalidationSystem --> invalidateLevelFields["invalidateLevelFields()"]
    InvalidationSystem --> invalidateLevelBounds["boundsInvalidated"]
    InvalidationSystem --> invalidateLevelIdentifier["invalidateLevelIdentifier()"]
    
    postUpdate["postUpdate()"] --> ProcessFlags["Process Invalidation Flags"]
    ProcessFlags -->|renderInvalidated| RenderLevel["renderWorldLevel()"]
    ProcessFlags -->|fieldsInvalidated| RenderFields["renderFields()"]
    ProcessFlags -->|boundsInvalidated| UpdateBounds["updateLevelBounds()"]
    ProcessFlags -->|identifierInvalidated| UpdateIdentifier["updateLevelIdentifier()"]
```

This system ensures that only necessary elements are updated when changes occur, improving performance.

Sources:
- `src/electron.renderer/display/WorldRender.hx:322-375`
- `src/electron.renderer/display/WorldRender.hx:1100-1180`

## Integration with World Tool

The World Rendering system works closely with the World Tool, which handles user interactions:

```mermaid
graph TD
    subgraph "User Interactions"
        WorldTool["WorldTool"] --> MouseInteractions["Mouse Interactions"]
        MouseInteractions --> DragLevel["Drag Level"]
        MouseInteractions --> SelectLevel["Select Level"]
        MouseInteractions --> ContextMenu["Level Context Menu"]
    end
    
    subgraph "Rendering Updates"
        DragLevel --> EmitEvent["Emit WorldLevelMoved"]
        EmitEvent --> WorldRenderUpdate["WorldRender Updates"]
        WorldRenderUpdate --> InvalidateLevel["Invalidate Level"]
        WorldRenderUpdate --> RefreshRect["Refresh Level Rect"]
        WorldRenderUpdate --> UpdateLayout["Update Layout"]
    end
```

The World Tool handles operations like moving levels, and emits events that trigger appropriate updates in the rendering system.

Sources:
- `src/electron.renderer/WorldTool.hx:47-97`
- `src/electron.renderer/WorldTool.hx:287-340`
- `src/electron.renderer/display/WorldRender.hx:121-175`

## Level Instance Fields Rendering

Custom fields attached to levels are rendered in the world view:

```mermaid
flowchart TD
    renderFields["renderFields()"] --> CreateFieldsWrapper["Create Fields Wrapper"]
    CreateFieldsWrapper --> RenderFieldInstances["Render Field Instances"]
    RenderFieldInstances --> PositionFields["Position Fields Display"]
    
    PositionFields --> CheckWorldMode["Check World Mode"]
    CheckWorldMode -->|World Mode| WorldModePos["Position Based on Layout"]
    CheckWorldMode -->|Level Mode| LevelModePos["Position Above Level"]
    
    WorldModePos --> AdjustScale["Adjust Scale Based on Zoom"]
    AdjustScale --> ApplyPosition["Apply Final Position"]
```

Level fields are positioned differently depending on the world layout type and editor mode.

Sources:
- `src/electron.renderer/display/WorldRender.hx:782-804`
- `src/electron.renderer/display/WorldRender.hx:496-548`

## Conclusion

The World Rendering system in LDtk provides a comprehensive visualization of worlds and their contained levels. It efficiently handles different world layouts, depth systems, and level representations. The invalidation system ensures that only necessary elements are updated when changes occur, maintaining good performance even with complex worlds containing many levels.

---

# Page: Layer Rendering

# Layer Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/css/app.min.css
- app/assets/css/app.scss
- app/assets/tpl/editAllAutoLayerRules.html
- app/assets/tpl/editLayerDefs.html
- app/assets/tpl/editProject.html
- app/assets/tpl/pages/editor.html
- app/assets/tpl/pages/home.html
- docs/CHANGELOG.md
- src/electron.renderer/App.hx
- src/electron.renderer/Const.hx
- src/electron.renderer/EditorTypes.hx
- src/electron.renderer/data/DataTypes.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/data/def/LayerDef.hx
- src/electron.renderer/data/inst/LayerInstance.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/display/LevelRender.hx
- src/electron.renderer/misc/JsTools.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/page/Editor.hx
- src/electron.renderer/page/Home.hx
- src/electron.renderer/ui/CommandPalette.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/ContextMenu.hx
- src/electron.renderer/ui/modal/DebugMenu.hx
- src/electron.renderer/ui/modal/panel/EditAllAutoLayerRules.hx
- src/electron.renderer/ui/modal/panel/EditLayerDefs.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx

</details>



The Layer Rendering system in LDtk is responsible for visualizing all layer types (IntGrid, Tiles, Entities, AutoLayer) within the editor. This document explains how layers are rendered in the editor, including the rendering pipeline, layer types, z-ordering, and customization options. For information about world rendering, see [World Rendering](#5.1).

## Architecture Overview

The Layer Rendering system is built around several key components that work together to display layers in the editor.

```mermaid
flowchart TD
    subgraph "Display Classes"
        LevelRender["LevelRender"]
        LayerRender["LayerRender"]
        EntityRender["EntityRender"]
    end

    subgraph "Data Classes"
        LayerInstance["LayerInstance"]
        LayerDef["LayerDef"]
        EntityInstance["EntityInstance"]
    end

    subgraph "Rendering Control"
        Camera["Camera"]
        Settings["Settings"]
        GlobalEvents["GlobalEvents"]
    end

    LevelRender -->|"manages"| LayerRender
    LayerRender -->|"creates"| EntityRender
    LayerRender -.->|"renders"| LayerInstance
    LayerInstance -.->|"defined by"| LayerDef
    LayerInstance -->|"contains"| EntityInstance
    EntityRender -.->|"renders"| EntityInstance
    
    Camera -->|"affects"| LevelRender
    Settings -->|"configures"| LevelRender
    LevelRender -->|"listens to"| GlobalEvents
    LayerRender -->|"applies"| Camera
```

**Diagram: Layer Rendering Architecture**

Sources: [src/electron.renderer/display/LevelRender.hx](), [src/electron.renderer/display/LayerRender.hx](), [src/electron.renderer/data/inst/LayerInstance.hx](), [src/electron.renderer/data/def/LayerDef.hx]()

## Layer Rendering Process

The rendering process uses a hierarchical system to display layers with proper z-ordering, opacity, and other visual effects.

```mermaid
sequenceDiagram
    participant Editor
    participant LevelRender
    participant LayerRender
    participant LayerInstance
    participant EntityRender

    Editor->>LevelRender: invalidateLayer(li)
    Note over LevelRender: Marks layer for redraw
    
    Editor->>LevelRender: process()
    
    LevelRender->>LevelRender: renderBg()
    LevelRender->>LevelRender: renderGrid()
    
    loop for each invalidated layer
        LevelRender->>LayerRender: render(li)
        LayerRender->>LayerInstance: getTilesetDef()
        
        alt Layer Type = Tiles/AutoLayer
            LayerRender->>LayerRender: renderTiles()
        else Layer Type = IntGrid
            LayerRender->>LayerRender: renderIntGrid()
        else Layer Type = Entities
            LayerRender->>EntityRender: render()
            EntityRender->>EntityRender: renderShape() or renderTile()
        end
    end
    
    LevelRender->>LevelRender: renderUI()
```

**Diagram: Layer Rendering Process Flow**

Sources: [src/electron.renderer/display/LevelRender.hx:180-300](), [src/electron.renderer/display/LayerRender.hx:30-120]()

## Layer Types and Rendering Specifics

Each layer type in LDtk is rendered differently based on its characteristics:

| Layer Type | Rendering Method | Visual Representation | Special Properties |
|------------|------------------|------------------------|-------------------|
| IntGrid | Colored grid cells | Grid of colored squares | Value-based coloring |
| Tiles | Sprites from tileset | Tile images | Flips, rotations, opacity |
| Entities | Custom shapes/sprites | Various shapes or images | Custom colors, sizes, fields |
| AutoLayer | Generated tiles | Tile images | Rule-based generation, opacity, alpha |

### Z-Ordering and Depth Management

Layers are rendered based on their z-index in the project definition. The `LayerDef` class defines the layer's position in the stack, while the `LevelRender` class manages the rendering order.

```mermaid
flowchart TB
    subgraph "Layer Stack"
        direction TB
        L0["Top Layer (index 0)"]
        L1["Layer 1"]
        L2["Layer 2"]
        L3["Bottom Layer (index 3)"]
    end

    subgraph "Heaps Rendering"
        layersWrapper["h2d.Layers"]
        layer0["LayerRender.root (depth 0)"]
        layer1["LayerRender.root (depth 1)"]
        layer2["LayerRender.root (depth 2)"]
        layer3["LayerRender.root (depth 3)"]
    end

    L0 --> layer0
    L1 --> layer1
    L2 --> layer2
    L3 --> layer3

    layersWrapper --> layer0
    layersWrapper --> layer1
    layersWrapper --> layer2
    layersWrapper --> layer3
```

**Diagram: Layer Z-Ordering System**

Sources: [src/electron.renderer/display/LevelRender.hx:60-70](), [src/electron.renderer/data/def/LayerDef.hx:1-50]()

## Layer Visibility and Opacity

The layer rendering system supports various visibility and opacity settings:

1. **Layer Visibility**: Layers can be hidden completely
2. **Display Opacity**: The normal opacity of a layer when active
3. **Inactive Opacity**: The opacity when a layer is not selected
4. **Single Layer Mode**: Option to focus on a single layer

```mermaid
stateDiagram-v2
    [*] --> Visible
    
    state Visible {
        [*] --> Normal
        Normal --> Inactive: Other layer selected
        Inactive --> Normal: Layer selected
        
        state Normal {
            [*] --> RegularOpacity
            RegularOpacity: displayOpacity
        }
        
        state Inactive {
            [*] --> ReducedOpacity
            ReducedOpacity: inactiveOpacity
        }
    }
    
    Visible --> Hidden: Toggle visibility
    Hidden --> Visible: Toggle visibility
    
    state Hidden {
        [*] --> NotRendered
    }
```

**Diagram: Layer Visibility States**

Sources: [src/electron.renderer/data/def/LayerDef.hx:15-25](), [src/electron.renderer/display/LevelRender.hx:150-170]()

## Layer Invalidation

The layer rendering system uses an invalidation mechanism to efficiently update only the parts of layers that need to be redrawn. This improves performance, especially with complex levels.

When a change is made to a layer (like adding a tile or modifying an entity), the layer is marked as "invalidated." The `LevelRender` class maintains a list of invalidated layers and only renders those during the next frame.

```mermaid
flowchart LR
    subgraph "Invalidation Events"
        EditTool["Tool edits layer"]
        LayerSettingsChange["Layer settings changed"]
        RuleApplication["AutoLayer rule applied"]
        TilesetUpdate["Tileset updated"]
    end

    subgraph "Invalidation System"
        InvalidateLayer["invalidateLayer()"]
        InvalidateAll["invalidateAll()"]
        LayerInvalidations["layerInvalidations Map"]
    end

    subgraph "Rendering"
        RenderProcess["process()"]
        RenderLayer["renderLayer()"]
    end

    EditTool --> InvalidateLayer
    LayerSettingsChange --> InvalidateLayer
    RuleApplication --> InvalidateLayer
    TilesetUpdate --> InvalidateAll
    
    InvalidateLayer --> LayerInvalidations
    InvalidateAll --> LayerInvalidations
    
    LayerInvalidations --> RenderProcess
    RenderProcess --> RenderLayer
```

**Diagram: Layer Invalidation System**

Sources: [src/electron.renderer/display/LevelRender.hx:34-40](), [src/electron.renderer/display/LevelRender.hx:350-400]()

## Asynchronous Rendering

LDtk supports asynchronous rendering for auto-layers, which can significantly improve performance for complex projects with many rules.

```mermaid
sequenceDiagram
    participant LayerInstance
    participant LevelRender
    participant AsyncTmpRender
    participant HeapsScene

    LayerInstance->>LevelRender: useAsyncRender = true
    
    Note over LevelRender: Layer edited
    LevelRender->>LevelRender: invalidateLayer(li, true)
    
    LevelRender->>AsyncTmpRender: create temporary render target
    LevelRender->>LevelRender: delayer.addMs(applyRules, 100ms)
    
    Note over LevelRender: 100ms delay
    LevelRender->>LayerInstance: applyAllRules()
    LevelRender->>AsyncTmpRender: clear
    LevelRender->>HeapsScene: update with new tiles
```

**Diagram: Asynchronous Rendering Process**

Sources: [src/electron.renderer/display/LevelRender.hx:220-250](), [src/electron.renderer/data/def/LayerDef.hx:33]()

## Parallax Effects

Layers can have parallax effects applied to them, making them move at different speeds relative to the camera movement. This is controlled by the `parallaxFactorX` and `parallaxFactorY` properties.

```mermaid
flowchart TD
    subgraph "Camera Movement"
        CameraPos["Camera Position"]
    end
    
    subgraph "Layer Properties"
        ParallaxFactorX["parallaxFactorX"]
        ParallaxFactorY["parallaxFactorY"]
        ParallaxScaling["parallaxScaling"]
    end
    
    subgraph "Rendered Position"
        OffsetX["Parallax X Offset"]
        OffsetY["Parallax Y Offset"]
        LayerPos["Final Layer Position"]
    end
    
    CameraPos --> OffsetX
    CameraPos --> OffsetY
    ParallaxFactorX --> OffsetX
    ParallaxFactorY --> OffsetY
    ParallaxScaling --> OffsetX
    ParallaxScaling --> OffsetY
    
    OffsetX --> LayerPos
    OffsetY --> LayerPos
```

**Diagram: Parallax Calculation**

Sources: [src/electron.renderer/data/inst/LayerInstance.hx:35-38](), [src/electron.renderer/data/def/LayerDef.hx:26-29]()

## Layer Grid Rendering

For IntGrid layers and when the grid is enabled, the LevelRender system also handles rendering the grid lines. Grid rendering can be toggled on and off, and is controlled by the application settings.

```mermaid
flowchart TD
    subgraph "Grid Rendering"
        GridSettings["Grid Settings"]
        GridEnabled["Grid Enabled?"]
        GridSize["Grid Size"]
        ShowDetails["Show Details?"]
    end
    
    subgraph "Grid Graphics"
        GridGraphics["grid: h2d.Graphics"]
        RenderGrid["renderGrid()"]
    end
    
    GridSettings --> GridEnabled
    GridSettings --> GridSize
    GridSettings --> ShowDetails
    
    GridEnabled --> RenderGrid
    GridSize --> RenderGrid
    ShowDetails --> RenderGrid
    
    RenderGrid --> GridGraphics
```

**Diagram: Grid Rendering System**

Sources: [src/electron.renderer/display/LevelRender.hx:400-450](), [src/electron.renderer/EditorTypes.hx:103-104]()

## Customization Options

The Layer Rendering system offers several customization options that can be adjusted through the UI:

1. **Layer UI Color**: Each layer can have a custom UI color
2. **Display Opacity**: The opacity level for a layer when active
3. **Inactive Opacity**: The opacity level when a layer is not selected
4. **Hide in List**: Option to hide a layer in the layer list
5. **Render in World View**: Whether to show a layer in the world view
6. **Pixel Offsets**: Custom X/Y offsets for a layer
7. **Parallax Factors**: Control how a layer moves relative to camera

These settings can be configured in the Layer Definitions panel of the editor.

Sources: [src/electron.renderer/ui/modal/panel/EditLayerDefs.hx:1-100](), [src/electron.renderer/data/def/LayerDef.hx:15-30]()

## Performance Considerations

For large or complex projects, the Layer Rendering system includes several optimizations:

1. **Asynchronous Rendering**: Delay auto-layer rule application for smoother editing
2. **Partial Invalidation**: Only update parts of layers that have changed
3. **Visibility Culling**: Skip rendering of layers that are not visible
4. **Opacity Thresholds**: Skip rendering layers with opacity below a certain threshold

When working with large levels or complex auto-layer rules, enabling the "Asynchronous render" option in the layer settings can significantly improve performance.

Sources: [src/electron.renderer/display/LevelRender.hx:220-250](), [src/electron.renderer/data/def/LayerDef.hx:33]()

---

# Page: Entity Rendering

# Entity Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/entityInstanceEditor.html
- app/assets/tpl/fieldDefsForm.html
- app/assets/tpl/levelInstanceForm.html
- app/assets/tpl/worldPanel.html
- src/electron.renderer/GenericLevelElementGroup.hx
- src/electron.renderer/Tool.hx
- src/electron.renderer/WorldTool.hx
- src/electron.renderer/data/Level.hx
- src/electron.renderer/data/def/EntityDef.hx
- src/electron.renderer/data/def/FieldDef.hx
- src/electron.renderer/data/inst/EntityInstance.hx
- src/electron.renderer/data/inst/FieldInstance.hx
- src/electron.renderer/display/EntityRender.hx
- src/electron.renderer/display/FieldInstanceRender.hx
- src/electron.renderer/display/Rulers.hx
- src/electron.renderer/display/WorldRender.hx
- src/electron.renderer/tool/ResizeTool.hx
- src/electron.renderer/tool/SelectionTool.hx
- src/electron.renderer/tool/lt/EntityTool.hx
- src/electron.renderer/tool/lt/IntGridTool.hx
- src/electron.renderer/tool/lt/TileTool.hx
- src/electron.renderer/ui/Cursor.hx
- src/electron.renderer/ui/EntityInstanceEditor.hx
- src/electron.renderer/ui/FieldDefsForm.hx
- src/electron.renderer/ui/FieldInstancesForm.hx
- src/electron.renderer/ui/LevelInstanceForm.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx

</details>



This page documents how entities are visually represented in the LDtk editor. It covers the rendering of entity shapes, tiles, and field values attached to entities. For information about entity data structures and definitions, see [Entities](#2.4).

## Entity Rendering Architecture

The entity rendering system in LDtk is primarily handled by the `EntityRender` class, which renders both the core entity appearance and its associated fields. Each entity instance in the editor has its own dedicated `EntityRender` instance.

```mermaid
graph TD
    EntityRender["EntityRender class"] --> CoreRender["Core Rendering"]
    EntityRender --> FieldsRender["Field Rendering"]
    EntityRender --> LayoutSystem["Layout System"]
    
    CoreRender --> RenderCore["renderCore() method"]
    CoreRender --> VisualModes["Visual Modes"]
    CoreRender --> TileModes["Tile Render Modes"]
    
    VisualModes --> Rectangle["Rectangle"]
    VisualModes --> Ellipse["Ellipse"]
    VisualModes --> Cross["Cross"]
    VisualModes --> Tile["Tile-based"]
    
    TileModes --> Stretch["Stretch"]
    TileModes --> FitInside["Fit Inside"]
    TileModes --> Repeat["Repeat"]
    TileModes --> Cover["Cover"]
    TileModes --> FullSizeCropped["Full Size Cropped"]
    TileModes --> FullSizeUncropped["Full Size Uncropped"]
    TileModes --> NineSlice["Nine Slice"]
    
    FieldsRender --> Above["Fields Above"]
    FieldsRender --> Center["Fields Center"]
    FieldsRender --> Beneath["Fields Beneath"]
    FieldsRender --> FieldInstanceRender["FieldInstanceRender class"]
    
    LayoutSystem --> UpdateLayout["updateLayout() method"]
    LayoutSystem --> Positioning["Element Positioning"]
    LayoutSystem --> ZoomScaling["Camera Zoom Scaling"]
    LayoutSystem --> Visibility["Element Visibility"]
```

Sources:
- [display/EntityRender.hx:8-31]()
- [display/EntityRender.hx:104-279]()
- [display/EntityRender.hx:291-331]()
- [display/EntityRender.hx:350-406]()

## Rendering Process

The entity rendering process involves several key steps, from initialization to final display:

```mermaid
sequenceDiagram
    participant ER as EntityRender
    participant RC as renderCore
    participant RF as renderFields
    participant UL as updateLayout
    participant FIR as FieldInstanceRender
    
    ER->>ER: new(EntityInstance, LayerDef, parent)
    Note over ER: Initialize display containers
    ER->>ER: renderAll()
    ER->>RC: updateCore()
    RC-->>ER: Return core visual (wrapper, graphics)
    ER->>RF: renderFields()
    RF->>FIR: renderFields() for Above position
    RF->>FIR: renderFields() for Center position
    RF->>FIR: renderFields() for Beneath position
    RF->>RF: Render reference links
    RF->>RF: Render identifier label
    RF->>UL: updateLayout()
    UL-->>ER: Position all elements
```

Sources:
- [display/EntityRender.hx:30-55]()
- [display/EntityRender.hx:282-289]()
- [display/EntityRender.hx:97-103]()

## Core Entity Rendering

The `renderCore` method is responsible for drawing the basic visual representation of an entity based on its `EntityDef` settings:

### Shape-Based Rendering

For entities not using tiles, the renderer supports several basic shapes:

- **Rectangle**: Standard rectangular entity (with optional hollow mode)
- **Ellipse**: Circular or oval entities (with optional hollow mode)
- **Cross**: Simple X-shaped marker

### Tile-Based Rendering

For entities using tiles, several rendering modes are available:

- **Stretch**: Stretches the tile to fit the entity dimensions
- **FitInside**: Scales the tile proportionally to fit within entity bounds
- **Repeat**: Creates a tiled pattern filling the entity area
- **Cover**: Scales the tile to cover the entire entity area
- **FullSizeCropped**: Shows the tile at original size, cropped to entity bounds
- **FullSizeUncropped**: Shows the tile at original size, may extend beyond entity
- **NineSlice**: Uses the 9-slice scaling technique for UI-like elements

Sources:
- [display/EntityRender.hx:104-267]()
- [data/def/EntityDef.hx:24-29]()

## Field Rendering

Entity fields are rendered in one of three positions relative to the entity:

- **Above**: Displayed above the entity
- **Center**: Displayed in the center of the entity
- **Beneath**: Displayed below the entity

Field rendering is handled by the `FieldInstanceRender` class, which supports various display modes based on field type:

```mermaid
graph TD
    FieldInstanceRender["FieldInstanceRender"] --> DisplayModes["Display Modes"]
    FieldInstanceRender --> SpecialRenderers["Special Renderers"]
    
    DisplayModes --> ValueOnly["Value Only"]
    DisplayModes --> NameValue["Name and Value"]
    DisplayModes --> ArrayCount["Array Count"]
    
    SpecialRenderers --> PointRenderer["Point Rendering"]
    SpecialRenderers --> EntityRefRenderer["Entity Reference Links"]
    SpecialRenderers --> TileRenderer["Tile Replacement"]
    SpecialRenderers --> RadiusRenderer["Radius Visualization"]
    
    PointRenderer --> PointPath["Point Path"]
    PointRenderer --> PointStar["Point Star"]
    
    EntityRefRenderer --> LinkStyles["Link Styles"]
    LinkStyles --> ZigZag["ZigZag"]
    LinkStyles --> CurvedArrow["Curved Arrow"] 
    LinkStyles --> StraightArrow["Straight Arrow"]
    LinkStyles --> ArrowsLine["Arrows Line"]
    LinkStyles --> DashedLine["Dashed Line"]
```

Sources:
- [display/EntityRender.hx:291-347]()
- [display/FieldInstanceRender.hx:19-749]()
- [data/def/FieldDef.hx:19-23]()

### Smart Color System

Entities can have their appearance affected by field values using the "smart color" system:

- Fields with `useForSmartColor` set to `true` can override the entity's base color
- Color is used for entity outlines, field rendering, and other visual elements

Sources:
- [data/inst/EntityInstance.hx:198-206]()
- [data/def/FieldDef.hx:41]()

### Entity Reference Links

When an entity has a reference to another entity, visual links can be displayed:

- Links can use various styles (ZigZag, CurvedArrow, StraightArrow, etc.)
- Links can connect to entity centers or pivot points
- Cross-level references are supported for entities in different levels

Sources:
- [display/EntityRender.hx:311-330]()
- [display/FieldInstanceRender.hx:31-208]()
- [data/inst/EntityInstance.hx:155-167]()

## Layout System

The `updateLayout` method manages the positioning and visualization of all entity elements:

- Positions the entity at its world coordinates
- Adjusts field positions based on entity size and display position
- Scales elements based on camera zoom level
- Controls visibility based on active layer status

The layout system also handles:
- Alpha adjustments for inactive layers
- Scale adjustments when zooming
- Proper alignment of fields around the entity

Sources:
- [display/EntityRender.hx:350-404]()

## Invalidation and Performance

To optimize performance, the entity rendering system uses an invalidation mechanism:

```mermaid
graph TD
    EntityRender["EntityRender"] --> InvalidationFlags["Invalidation Flags"]
    InvalidationFlags --> CoreInvalidated["coreInvalidated"]
    InvalidationFlags --> LayoutInvalidated["layoutInvalidated"]
    InvalidationFlags --> FieldsRenderInvalidated["fieldsRenderInvalidated"]
    
    EntityRender --> PostUpdate["postUpdate() method"]
    PostUpdate --> CheckInvalidation["Check invalidation flags"]
    CheckInvalidation --> UpdateRenders["Update only what changed"]
    
    UpdateRenders --> UpdateCore["updateCore() if needed"]
    UpdateRenders --> RenderFields["renderFields() if needed"]
    UpdateRenders --> UpdateLayout["updateLayout() if needed"]
```

- Only update what needs to be updated (core, fields, layout)
- Updates are throttled to avoid redundant rendering
- Visibility checks prevent rendering offscreen entities

Sources:
- [display/EntityRender.hx:25-27]()
- [display/EntityRender.hx:407-430]()

## Global Event Handling

Entity renders respond to global events to keep their visual representation up-to-date:

- **WorldMode changes**: Update rendering when switching between level and world views
- **ViewportChanged**: Update when camera position or zoom changes
- **EntityDefChanged**: Update when entity definition is modified
- **LayerInstanceSelected**: Adjust opacity for active/inactive layers

Sources:
- [display/EntityRender.hx:68-94]()

## Integration with Editor

The entity rendering system integrates with the entity editor to provide immediate visual feedback:

- Selected entities are highlighted
- Field changes are immediately reflected in the render
- Entity modifications (size, position, etc.) update in real-time

Sources:
- [ui/EntityInstanceEditor.hx:1-55]()
- [ui/FieldInstancesForm.hx:137-165]()
- [tool/lt/EntityTool.hx:198-219]()

## Custom Field Form Rendering

While not part of the visual rendering in the level editor view, entity fields are also rendered in UI forms:

- `FieldInstancesForm` handles rendering fields in entity property panels
- Different input types are provided based on field type (color pickers, number inputs, etc.)
- Field validation is shown with visual feedback

Sources:
- [ui/FieldInstancesForm.hx:137-636]()
- [ui/FieldDefsForm.hx:357-636]()

---

# Page: Advanced Features

# Advanced Features

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/appIcon.png
- app/assets/splash.html
- app/assets/tpl/editAppSettings.html
- app/assets/tpl/ruleEditor.html
- app/assets/tpl/rulesWizard.html
- app/buildAssets/icon.ico
- res/atlas/icons.aseprite
- src/electron.common/Settings.hx
- src/electron.main/ElectronMain.hx
- src/electron.renderer/data/def/AutoLayerRuleDef.hx
- src/electron.renderer/form/input/BoolInput.hx
- src/electron.renderer/page/Updating.hx
- src/electron.renderer/ui/RulePatternEditor.hx
- src/electron.renderer/ui/modal/dialog/EditAppSettings.hx
- src/electron.renderer/ui/modal/dialog/RuleEditor.hx
- src/electron.renderer/ui/modal/dialog/RuleGroupRemap.hx
- src/electron.renderer/ui/modal/dialog/RulesWizard.hx
- tests/atlas/grassAndDirt.aseprite
- tests/grassAndDirt.ldtk

</details>



This page documents the advanced capabilities of LDtk that extend beyond the basic editing features. These features enable more complex workflows, automation, and customization options for experienced users. For information about basic concepts like projects, levels, and layers, see the [Core Concepts](#2) section.

## Auto-Layer Rules System

The Auto-Layer Rules system is one of LDtk's most powerful features, allowing automatic generation of tile layers based on patterns in IntGrid layers. This can dramatically speed up level creation by automating repetitive tile placement tasks like drawing walls, platforms, and decorations.

```mermaid
flowchart TD
    subgraph "Auto-Layer System Components"
        RuleDef["AutoLayerRuleDef"]
        RuleEditor["Rule Editor UI"]
        RulesWizard["Rules Wizard UI"]
        RuleGroupRemap["Rule Group Remapping"]
        RulePatternEditor["Pattern Editor"]
        
        IntGridLayer["IntGrid Layer"] --> AutoLayer["Auto Layer"]
        RuleDef --> RuleMatching["Rule Matching\nEngine"]
        RuleMatching --> TileGeneration["Tile Generation"]
        TileGeneration --> AutoLayer
        
        RuleEditor --> RuleDef
        RulesWizard --> RuleDef
        RulePatternEditor --> RuleDef
        RuleGroupRemap --> RuleDef
    end
```

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx](), [src/electron.renderer/ui/modal/dialog/RuleEditor.hx](), [src/electron.renderer/ui/modal/dialog/RulesWizard.hx](), [src/electron.renderer/ui/RulePatternEditor.hx]()

### Rule Definitions

Each auto-layer rule is defined by the `AutoLayerRuleDef` class and contains:

- A pattern matrix (grid of values) that defines what to match in the source layer
- Tile IDs to place when the pattern matches
- Properties like chance, symmetry (flip X/Y), and positioning offsets

```mermaid
classDiagram
    class AutoLayerRuleDef {
        +uid: Int
        +size: Int
        +pattern: Array~Int~
        +tileRectsIds: Array~Array~Int~~
        +chance: Float
        +breakOnMatch: Bool
        +flipX: Bool
        +flipY: Bool
        +tileMode: AutoLayerRuleTileMode
        +outOfBoundsValue: Null~Int~
        +matches(): Bool
        +tidy(): Bool
        +updateUsedValues()
    }
```

Rules use a matrix of values that define patterns to match:
- Positive values (e.g., `+1`): Cell must contain this specific IntGrid value
- Negative values (e.g., `-1`): Cell must NOT contain this specific IntGrid value
- Zero: Cell can contain any value ("don't care")
- Special value `AUTO_LAYER_ANYTHING`: Matches any non-zero value (or any zero value if negative)

Sources: [src/electron.renderer/data/def/AutoLayerRuleDef.hx:4-95](), [src/electron.renderer/data/def/AutoLayerRuleDef.hx:340-393]()

### Rule Editor

The Rule Editor provides a graphical interface for creating and editing auto-layer rules. It allows users to:

1. Define the pattern matrix using an intuitive grid interface
2. Select tiles to be placed when the pattern matches
3. Configure properties like symmetry, probability, and tile offset

```mermaid
flowchart TD
    subgraph "Rule Editor Interface"
        PatternGrid["Pattern Grid Editor"]
        TilePicker["Tile Selection"]
        ValuePalette["IntGrid Value Palette"]
        Properties["Rule Properties"]
        
        PatternGrid --> Rule["Rule Definition"]
        TilePicker --> Rule
        ValuePalette --> PatternGrid
        Properties --> Rule
    end
```

The rule editor displays a grid where each cell can be set to require or forbid specific IntGrid values. The center of the grid represents where the tile will be placed when the pattern matches.

Sources: [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:1-371](), [app/assets/tpl/ruleEditor.html:1-61]()

### Rules Wizard

For common patterns like walls, corners, and platforms, the Rules Wizard provides a simplified interface to create multiple related rules at once.

```mermaid
flowchart LR
    subgraph "Rules Wizard Process"
        SelectSource["Select IntGrid\nSource Value"] --> SelectOutput["Select Tile\nOutput Values"]
        SelectOutput --> ConfigureFragments["Configure Tile\nFragments"]
        ConfigureFragments --> GenerateRules["Generate\nRule Group"]
    end
```

The wizard defines a set of "wall fragments" (corner pieces, straight sections, etc.) and allows users to assign tiles to each fragment. It then automatically generates the appropriate rules with matching patterns.

Sources: [src/electron.renderer/ui/modal/dialog/RulesWizard.hx:5-61](), [src/electron.renderer/ui/modal/dialog/RulesWizard.hx:755-819](), [app/assets/tpl/rulesWizard.html:1-72]()

### Rule Pattern Editor

The pattern editor is a key component that provides the grid interface for defining rule patterns:

```mermaid
classDiagram
    class RulePatternEditor {
        +jRoot: JQuery
        -rule: AutoLayerRuleDef
        -sourceDef: LayerDef
        -layerDef: LayerDef
        -previewMode: Bool
        +new(rule, sourceDef, layerDef)
        -render()
    }
```

The pattern editor assigns meaning to different mouse buttons:
- Left click: Set "require this value" in a cell
- Right click: Set "forbid this value" in a cell
- Middle click: Clear the cell (don't care)

Sources: [src/electron.renderer/ui/RulePatternEditor.hx:1-253]()

### Rule Group Remapping

The Rule Group Remapping feature allows users to create variations of existing rule groups by:
- Remapping IntGrid values (e.g., changing walls from "stone" to "wood")
- Offsetting tile IDs to use different tilesets or tile regions
- Creating a new named rule group with the remapped values

This is particularly useful for creating visual variations of the same structural elements.

Sources: [src/electron.renderer/ui/modal/dialog/RuleGroupRemap.hx:1-226]()

## Settings Management

LDtk uses a comprehensive settings system that manages both application-wide settings and project-specific preferences.

```mermaid
flowchart TD
    subgraph "Settings System"
        GlobalSettings["Global Settings"] --> AppSettings["AppSettings Structure"]
        AppSettings --> Storage["LocalStorage"]
        
        ProjectSettings["Project-Specific\nSettings"] --> UIStates["UI States"]
        UIStates --> Storage
        
        ProjectTrust["Project Trust\nSystem"] --> TrustList["Trusted Projects List"]
        TrustList --> Storage
    end
```

Sources: [src/electron.common/Settings.hx:6-42](), [src/electron.common/Settings.hx:73-120]()

### Application Settings

LDtk stores a wide range of application settings, including:

| Setting Category | Examples |
|-----------------|----------|
| UI Appearance | `zenMode`, `grid`, `appUiScale`, `editorUiScale` |
| Behavior | `openLastProject`, `startFullScreen`, `autoInstallUpdates` |
| Performance | `useBestGPU`, `nearbyTilesRenderingDist` |
| Input | `mouseWheelSpeed`, `navigationKeys` |
| Visualization | `singleLayerMode`, `singleLayerModeIntensity`, `fieldsRender` |

The Settings UI allows users to customize these options through a graphical interface.

Sources: [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:1-256](), [app/assets/tpl/editAppSettings.html:1-190]()

### UI States

LDtk remembers UI configurations across sessions using a flexible UI state system:

```mermaid
classDiagram
    class Settings {
        +setUiStateInt(id, v, ?forProject)
        +getUiStateInt(id, ?forProject, def): Int
        +setUiStateBool(id, v, ?forProject)
        +getUiStateBool(id, ?forProject): Bool
        +storeUiDir(?project, uiId, path)
        +getUiDir(?project, uiId, ?defaultIfNotSet): String
    }
```

This system allows for:
- Global UI preferences (column counts, visibility toggles)
- Project-specific UI states
- Remembering file browser locations for different operations

Sources: [src/electron.common/Settings.hx:193-313]()

### Project Trust System

LDtk includes a trust system for projects that may contain external resources or custom extensions:

```mermaid
flowchart TD
    OpenProject["Open Project"] --> CheckTrust{"Is Project\nTrusted?"}
    CheckTrust -- "Yes" --> LoadNormally["Load Project\nNormally"]
    CheckTrust -- "No" --> CheckUntrusted{"Was Trust\nDecision Made?"}
    CheckUntrusted -- "No" --> AskUser["Prompt User\nAbout Trust"]
    CheckUntrusted -- "Yes" --> LoadSafely["Load Project\nWith Restrictions"]
    AskUser --> UserChoice{"User's\nChoice"}
    UserChoice -- "Trust" --> SetTrusted["Mark Project\nAs Trusted"]
    UserChoice -- "Don't Trust" --> SetUntrusted["Mark Project\nAs Untrusted"]
    SetTrusted --> LoadNormally
    SetUntrusted --> LoadSafely
```

Methods for managing project trust:
- `setProjectTrust(projectIid, trust)`
- `isProjectTrusted(projectIid)`
- `isProjectUntrusted(projectIid)`
- `wasProjectTrustAsked(projectIid)`

Sources: [src/electron.common/Settings.hx:159-210]()

## Multi-World Projects

LDtk supports organizing levels into multiple "worlds" within a single project, enabling better management of complex level collections.

```mermaid
flowchart TD
    Project["Project"] --> Definitions["Shared Definitions\n(Layers, Entities, Tilesets)"]
    Project --> World1["World 1"]
    Project --> World2["World 2"]
    Project --> WorldN["World N..."]
    
    World1 --> Level1_1["Level 1-1"]
    World1 --> Level1_2["Level 1-2"]
    
    World2 --> Level2_1["Level 2-1"]
    World2 --> Level2_2["Level 2-2"]
```

### Auto World Mode Switch

The application settings include an `autoWorldModeSwitch` option that controls when the editor automatically switches between world view and level view:

```
enum AutoWorldModeSwitch {
    Never;           // Never automatically switch between views
    ZoomOutOnly;     // Switch to world view when zooming out far enough
    ZoomInAndOut;    // Switch between views when zooming in or out
}
```

This setting helps users navigate between the level editing interface and the world overview more efficiently.

Sources: [src/electron.common/Settings.hx:61-65](), [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:45-59]()

## Error Handling and Crash Recovery

LDtk includes robust error handling and crash recovery mechanisms to prevent data loss and help troubleshoot issues.

### Application Startup and Error Handling

The application initialization process includes error handling for critical failures:

```mermaid
flowchart TD
    Start["Application Start"] --> AppReady["App Ready Event"]
    AppReady --> WindowInit["Window Initialization"]
    WindowInit --> LoadSettings["Load Settings"]
    LoadSettings --> OpenLastProject{"Open Last\nProject?"}
    
    OpenLastProject -- "Yes" --> TryOpenLast["Try Open Last Project"]
    TryOpenLast -- "Success" --> Ready["Editor Ready"]
    TryOpenLast -- "Fail" --> HandleError["Handle Error"]
    
    OpenLastProject -- "No" --> ShowHome["Show Home Screen"]
    ShowHome --> Ready
    
    HandleError --> LogError["Log Error Details"]
    LogError --> ShowError["Show Error to User"]
    ShowError --> Recover["Attempt Recovery"]
    Recover --> ShowHome
```

### Backup System

The application includes settings for automatic backups:
- `backupOnSave` - whether to create backups when saving
- `backupLimit` - maximum number of backup files to keep
- `backupRelPath` - relative path for backup storage

### Log System

LDtk maintains detailed logs that can be used for troubleshooting:
- The log can be accessed via the Settings panel
- Log files don't contain sensitive information
- Logs can be attached when reporting bugs

Sources: [src/electron.main/ElectronMain.hx:11-145](), [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:173-183]()

## Conclusion

LDtk's advanced features provide powerful tools for automating repetitive tasks, customizing the editing experience, and managing complex projects. The Auto-Layer Rules system in particular enables sophisticated procedural generation of tile layers, dramatically speeding up level design workflows.

Sources: [src/electron.common/Settings.hx](), [src/electron.renderer/data/def/AutoLayerRuleDef.hx](), [src/electron.renderer/ui/modal/dialog/RuleEditor.hx](), [src/electron.renderer/ui/modal/dialog/RulesWizard.hx](), [src/electron.renderer/ui/RulePatternEditor.hx]()

---

# Page: Auto-Layer Rules

# Auto-Layer Rules

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/ruleEditor.html
- app/assets/tpl/rulesWizard.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- res/atlas/icons.aseprite
- src/electron.renderer/data/def/AutoLayerRuleDef.hx
- src/electron.renderer/form/input/BoolInput.hx
- src/electron.renderer/ui/RulePatternEditor.hx
- src/electron.renderer/ui/modal/dialog/RuleEditor.hx
- src/electron.renderer/ui/modal/dialog/RuleGroupRemap.hx
- src/electron.renderer/ui/modal/dialog/RulesWizard.hx
- tests/atlas/grassAndDirt.aseprite
- tests/grassAndDirt.ldtk

</details>



Auto-Layer Rules are a powerful feature in LDtk that allow automatic generation of tiles based on pattern-matching against IntGrid layers. This enables level designers to create complex visual layouts by simply painting IntGrid values, with the actual tiles being automatically generated according to predefined rules. For information about Auto-Layers themselves (the layer type that uses these rules), see [Auto-Layers](#2.7).

## Rule System Overview

Auto-Layer Rules define how IntGrid values are converted into visible tiles. Each rule consists of a pattern matrix, one or more tiles to place when that pattern matches, and various configuration options.

```mermaid
graph TD
    subgraph "Rule Structure"
        Pattern["Pattern Matrix"] --> Matching["Pattern Matching"]
        Matching --> TileSelection["Tile Selection"]
        TileSelection --> TilePlacement["Tile Placement"]
        
        Options["Rule Options"] --> Matching
        Options --> TilePlacement
    end
    
    subgraph "Rule Processing"
        IntGridValue["IntGrid Value"] --> Evaluation["Rule Evaluation"]
        Evaluation --> RuleMatching["Rule Matching"]
        RuleMatching --> |"If matched"| TileGeneration["Tile Generation"]
        RuleMatching --> |"No match"| NextRule["Try Next Rule"]
        TileGeneration --> FinalTile["Final Auto-Layer Tile"]
    end
```

Sources: 
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx]()
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx]()

## Rule Definition Components

Each Auto-Layer rule consists of these essential components:

| Component | Description |
|-----------|-------------|
| Pattern Matrix | A grid (usually 3×3) of values defining what to match in the source layer |
| Tile Selection | The tile(s) to place when the pattern matches |
| Matching Options | Configurations for how pattern matching works (flip, rotation, etc.) |
| Placement Options | Settings affecting how tiles are placed (alpha, offsets, etc.) |
| Perlin Noise | Optional: Coherent noise for randomization |

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:7-43]()

## Pattern Matrix

The pattern matrix is the core of an Auto-Layer rule. It defines what configuration of IntGrid values will trigger the rule to place tiles.

```mermaid
graph TD
    subgraph "Pattern Matrix Example (3×3)"
        A["0"] --- B["1"] --- C["0"]
        D["0"] --- E["1"] --- F["0"]
        G["0"] --- H["1"] --- I["0"]
    end

    subgraph "Pattern Values"
        V1["Positive Value (e.g. 1)"] --> Match["Match specific value"]
        V2["Negative Value (e.g. -1)"] --> NotMatch["Match anything EXCEPT value"]
        V3["Zero (0)"] --> Empty["Match empty cell"]
        V4["Special (1000001)"] --> Any["Match ANY value (not empty)"]
    end
```

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:113-123]()
- [src/electron.renderer/ui/RulePatternEditor.hx]()

## Tile Modes

LDtk supports two primary modes for placing tiles with Auto-Layer rules:

### Single Mode
Places individual tiles independently when a pattern matches. This is useful for simple decorations or effects.

### Stamp Mode
Places predefined groups of tiles as a single unit. This is powerful for complex structures like buildings, platforms, or detailed environmental features.

```mermaid
graph LR
    subgraph "Tile Modes"
        Single["Single Mode"] --> S1["Places individual tiles"]
        Stamp["Stamp Mode"] --> S2["Places groups of tiles as a unit"]
    end
    
    subgraph "Configuration"
        M["TileMode Property"] --> Single
        M --> Stamp
        P["Pivot Settings"] --> Stamp
        TR["TileRectsIds"] --> ST["Storage structure"]
    end
```

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:19]()
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:105-116]()
- [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:80-112]()

## Rule Matching Options

Auto-Layer rules offer several options to control how pattern matching works:

| Option | Description |
|--------|-------------|
| `flipX`/`flipY` | Mirror the pattern horizontally/vertically |
| `xModulo`/`yModulo` | Apply rule only when cell coordinates match modulo values |
| `xOffset`/`yOffset` | Offset the pattern checking position |
| `checker` | Apply rule in a checkerboard pattern (None, Horizontal, Vertical) |
| `breakOnMatch` | Stop evaluating further rules when this one matches |
| `chance` | Probability (0-1) that the rule will apply when matched |
| `outOfBoundsValue` | How to treat cells outside level bounds |

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:16-32]()
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:356-362]()

## Rule Application Process

When LDtk applies Auto-Layer rules, it follows a systematic process:

```mermaid
flowchart TD
    Start["Start Processing"] --> Loop["For each grid cell in source layer"]
    Loop --> CheckRules["For each rule in priority order"]
    CheckRules --> EvalPattern["Evaluate pattern against current cell"]
    EvalPattern --> Decision{"Pattern matches?"}
    Decision -- "Yes" --> Random{"Random check (chance)"}
    Decision -- "No" --> NextRule["Try next rule"]
    Random -- "Success" --> PlaceTile["Place tile(s)"]
    Random -- "Fail" --> NextRule
    PlaceTile --> Break{"breakOnMatch?"}
    Break -- "Yes" --> NextCell["Move to next cell"]
    Break -- "No" --> NextRule
    NextRule --> MoreRules{"More rules?"}
    MoreRules -- "Yes" --> CheckRules
    MoreRules -- "No" --> NextCell
    NextCell --> MoreCells{"More cells?"}
    MoreCells -- "Yes" --> Loop
    MoreCells -- "No" --> End["End Processing"]
```

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:297-333]()

## Advanced Features

### Perlin Noise

Rules can use Perlin noise to create natural-looking randomness. This is useful for creating organic patterns like terrain transitions, vegetation distribution, or damage effects.

```haxe
perlinActive = true/false // Enable/disable Perlin noise
perlinSeed = 123456       // Seed for reproducibility
perlinScale = 0.2         // Scale of noise (smaller = more zoomed out)
perlinOctaves = 2         // Detail level
```

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:36-41]()
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:83-93]()

### Tile Placement Variations

Rules can add variation to placed tiles using:

| Feature | Description |
|---------|-------------|
| `tileXOffset`/`tileYOffset` | Fixed offset for placed tiles |
| `tileRandomXMin`/`tileRandomXMax` | Random X offset range |
| `tileRandomYMin`/`tileRandomYMax` | Random Y offset range |
| `alpha` | Transparency of placed tiles |

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:26-30]()
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:64-65]()

## Rule Groups

Rules in LDtk are organized into groups, which helps with organization and enables enabling/disabling sets of related rules.

```mermaid
graph TD
    subgraph "Rule Organization"
        LD["LayerDef"] --> |"contains"| RG["Rule Groups"]
        RG --> |"contains"| R1["Rule 1"]
        RG --> |"contains"| R2["Rule 2"]
        RG --> |"contains"| R3["Rule 3"]
    end
    
    subgraph "Group Properties"
        G["AutoLayerRuleGroupDef"] --> Name["name"]
        G --> Active["active"]
        G --> Optional["isOptional"]
        G --> Color["color"]
        G --> Icon["icon"]
        G --> UsesWizard["usesWizard"]
    end
```

Sources:
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:79-92]()
- [app/extraFiles/samples/Entities.ldtk:151-196]()

## Rules Wizard

LDtk includes a Rules Wizard that provides templates for common rule patterns. This makes it easier to create rules for typical game elements like walls, platforms, and decorations.

```mermaid
graph TD
    subgraph "Rules Wizard"
        Wizard["RulesWizard"] --> |"generates"| Templates["Rule Templates"]
        Templates --> |"creates"| Wall["Wall Rules"]
        Templates --> |"creates"| Platform["Platform Rules"]
        Templates --> |"creates"| Decoration["Decoration Rules"]
    end
    
    subgraph "Wall Rule Types"
        Wall --> WallFragments["Wall Fragments"]
        WallFragments --> Single["Single"]
        WallFragments --> Cross["Cross"]
        WallFragments --> Turn["Turn_NW/NE/SE/SW"]
        WallFragments --> Corner["Corners"]
        WallFragments --> TCross["T-Crosses"]
        WallFragments --> WallSeg["Wall Segments"]
    end
```

Sources:
- [src/electron.renderer/ui/modal/dialog/RulesWizard.hx:5-49]()
- [app/assets/tpl/rulesWizard.html]()

## Rule Editor Interface

The Rule Editor provides a user interface for creating and modifying Auto-Layer rules.

```mermaid
graph TD
    subgraph "Rule Editor Components"
        RE["RuleEditor"] --> PatternEditor["Pattern Editor Grid"]
        RE --> TileSettings["Tile Selection Settings"]
        RE --> ValuePalette["IntGrid Value Palette"]
        RE --> Options["Rule Options"]
    end
    
    subgraph "Editor Interactions"
        PatternEditor --> |"edit"| Pattern["Rule Pattern"]
        TileSettings --> |"select"| Tiles["Rule Tiles"]
        ValuePalette --> |"choose"| CurrentValue["Current IntGrid Value"]
        Options --> |"configure"| RuleProps["Rule Properties"]
    end
```

Sources:
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:101-217]()
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:221-320]()
- [app/assets/tpl/ruleEditor.html]()

## Common Rule Patterns

Auto-Layer rules are frequently used for these common patterns:

1. **Terrain edges**: Creating clean transitions between terrain types
2. **Wall structures**: Generating connected wall systems with proper corners and junctions
3. **Decorations**: Adding varied decorative elements based on underlying terrain
4. **Shadow effects**: Creating drop shadows or lighting effects
5. **Random variations**: Introducing varied tiles while maintaining overall coherence

Sources:
- [app/extraFiles/samples/Entities.ldtk:150-382]()
- [app/extraFiles/samples/WorldMap_GridVania_layout.ldtk:121-262]()
- [app/extraFiles/samples/Typical_TopDown_example.ldtk:121-560]()
- [app/extraFiles/samples/Typical_2D_platformer_example.ldtk:107-184]()

## Example Rule Configurations

### Basic Wall Rule
```
Pattern: 3×3 grid checking for walls surrounding a central wall tile
Tile Mode: Single
Tiles: Wall center tile
Options: breakOnMatch=true
```

### Terrain Transition Rule
```
Pattern: Look for terrain type A above, terrain type B below
Tile Mode: Single
Tiles: Transition tile between A and B
Options: chance=0.8 for some randomization
```

### Decorative Stamp Rule
```
Pattern: Match empty cells surrounded by specific terrain
Tile Mode: Stamp
Tiles: A 2×2 decorative element (tree, rock, etc.)
Options: perlinActive=true for natural distribution
```

Sources:
- [app/extraFiles/samples/AutoLayers_1_basic.ldtk:72-105]()
- [app/extraFiles/samples/AutoLayers_2_stamps.ldtk:72-112]()
- [app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk]()

## Implementation Details

The AutoLayerRuleDef class handles the core functionality of rules, including:

- Pattern definition and matching
- Rule application logic
- Serialization to/from JSON
- Various helper methods for rule operations

The RuleEditor dialog provides the user interface for editing rules, while the RulesWizard offers templates for common rule patterns.

Rule patterns are stored in a 1D array but represent a 2D grid, with helpers for accessing pattern values by coordinates.

Sources:
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:113-123]()
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:143-180]()
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:13-54]()

## Best Practices

1. **Start simple**: Begin with basic rules and add complexity as needed
2. **Use rule groups**: Organize related rules into logical groups
3. **Consider rule order**: Rules are evaluated in order, so place more specific rules before general ones
4. **Use breakOnMatch strategically**: Helps control which rules take precedence
5. **Leverage the Rules Wizard**: For common patterns, start with wizard templates and customize as needed
6. **Test iteratively**: Make small changes and test frequently to understand rule interactions

Sources:
- [src/electron.renderer/ui/modal/dialog/RuleEditor.hx:73-92]()
- [src/electron.renderer/data/def/AutoLayerRuleDef.hx:9-11]()

---

# Page: Settings Management

# Settings Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/appIcon.png
- app/assets/splash.html
- app/assets/tpl/editAppSettings.html
- app/assets/tpl/editProject.html
- app/buildAssets/icon.ico
- src/electron.common/Settings.hx
- src/electron.main/ElectronMain.hx
- src/electron.renderer/Const.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/page/Updating.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/dialog/EditAppSettings.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx

</details>



## Purpose and Scope

This document describes the settings management system in LDtk, covering both application-wide settings and project-specific settings. It explains how settings are stored, accessed, and modified throughout the application. For information about specific project configurations like layer settings or entity definitions, see [Core Concepts](#2).

## Overview

LDtk implements two separate but related settings systems:

1. **Application Settings**: Global preferences affecting the editor regardless of which project is open
2. **Project Settings**: Configuration specific to individual projects

```mermaid
graph TD
    subgraph "Settings Systems"
        AppSettings["Application Settings\n(global preferences)"]
        ProjectSettings["Project Settings\n(per-project configuration)"]
    end
    
    subgraph "Storage"
        AppStorage["Local Storage\n(JSON file in user data dir)"]
        ProjectStorage["Project File\n(.ldtk file)"]
    end
    
    subgraph "UI Components"
        AppSettingsUI["EditAppSettings Dialog"]
        ProjectSettingsUI["EditProject Panel"]
    end
    
    User --> AppSettingsUI
    User --> ProjectSettingsUI
    
    AppSettingsUI --> AppSettings
    ProjectSettingsUI --> ProjectSettings
    
    AppSettings --> AppStorage
    ProjectSettings --> ProjectStorage
```

Sources: [src/electron.common/Settings.hx:1-347](), [src/electron.renderer/data/Project.hx:1-100]()

## Application Settings System

### Structure and Storage

Application settings are managed by the `Settings` class and stored in a JSON file in the user's application data directory.

```mermaid
classDiagram
    class Settings {
        +v: AppSettings
        +new()
        +save()
        +getAppZoomFactor()
        +getNearbyTilesRenderingDistPx()
        +isProjectTrusted()
        +setProjectTrust()
        +setUiStateInt()
        +getUiStateInt()
        +setUiStateBool()
        +getUiStateBool()
    }
    
    class AppSettings {
        +lastKnownVersion: String
        +zenMode: Bool
        +grid: Bool
        +useBestGPU: Bool
        +startFullScreen: Bool
        +autoInstallUpdates: Bool
        +blurMask: Bool
        +navigationKeys: NavigationKeys
        +openLastProject: Bool
        +appUiScale: Float
        +editorUiScale: Float
        +mouseWheelSpeed: Float
        +recentProjects: Array~String~
        +projectTrusts: Array~TrustEntry~
    }
    
    Settings --> "1" AppSettings : contains
```

Sources: [src/electron.common/Settings.hx:6-42](), [src/electron.common/Settings.hx:73-156]()

### Key Application Settings Categories

| Category | Setting Examples | Description |
|----------|------------------|-------------|
| UI Preferences | `appUiScale`, `editorUiScale`, `zenMode`, `blurMask` | Control the appearance of the application |
| Editing Behavior | `mouseWheelSpeed`, `navigationKeys`, `emptySpaceSelection` | Control how the editor responds to input |
| Performance | `useBestGPU` | Control performance settings |
| Project History | `openLastProject`, `lastProject`, `recentProjects` | Track recent project usage |
| Security | `projectTrusts` | Store trusted/untrusted status for project commands |

Sources: [src/electron.common/Settings.hx:6-42](), [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:10-254]()

### UI State System

The application maintains UI states (like collapsed panels, visibility toggles) through a generic system:

```haxe
uiStates: Array<{ id:String, val:Int }>
```

These can be global or project-specific, and are queried through helper methods:

```haxe
settings.getUiStateBool(UiState.ShowProjectColors);
settings.setUiStateBool(UiState.HideSamplesOnHome, true);
```

Sources: [src/electron.common/Settings.hx:39](), [src/electron.common/Settings.hx:213-275]()

### Security: Project Trust System

LDtk includes a trust system for project commands that can execute shell commands, protecting users from potentially malicious code:

```mermaid
graph TD
    subgraph "Project Trust Flow"
        Command["Custom Command Execution\n(from project file)"]
        Check["Trust Check"]
        Prompt["Prompt User"]
        Execute["Execute Command"]
        Deny["Deny Execution"]
        
        Command --> Check
        Check -->|"Trusted"| Execute
        Check -->|"Untrusted"| Deny
        Check -->|"Unknown"| Prompt
        Prompt -->|"User Allows"| Execute
        Prompt -->|"User Denies"| Deny
    end
```

Sources: [src/electron.common/Settings.hx:159-190](), [src/electron.renderer/ui/modal/panel/EditProject.hx:351-407]()

### Settings UI

The Application Settings dialog (`EditAppSettings`) provides a UI for changing global preferences:

- Uses HTML templates from `app/assets/tpl/editAppSettings.html`
- Updates settings immediately when changed with `onSettingChanged()`
- Some settings require a restart to take effect (marked with `needRestart`)

Sources: [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:10-254](), [app/assets/tpl/editAppSettings.html:1-190]()

## Project Settings System

### Structure and Storage

Project settings are stored within each project file and managed by the `Project` class:

```mermaid
classDiagram
    class Project {
        +filePath: dn.FilePath
        +defaultGridSize: Int
        +defaultEntityWidth: Int
        +defaultEntityHeight: Int
        +bgColor: UInt
        +defaultLevelBgColor: UInt
        +minifyJson: Bool
        +externalLevels: Bool
        +exportTiled: Bool
        +simplifiedExport: Bool
        +backupOnSave: Bool
        +backupLimit: Int
        +identifierStyle: IdentifierStyle
        +customCommands: Array~CustomCommand~
        +getImageExportMode()
        +hasFlag()
        +setFlag()
    }
```

Sources: [src/electron.renderer/data/Project.hx:3-73]()

### Key Project Settings Categories

| Category | Setting Examples | Description |
|----------|------------------|-------------|
| Visual Defaults | `defaultGridSize`, `defaultEntityWidth`, `bgColor` | Default visual properties for new elements |
| Export Options | `minifyJson`, `externalLevels`, `exportTiled`, `imageExportMode` | Control how project data is exported |
| Backup Settings | `backupOnSave`, `backupLimit`, `backupRelPath` | Control project backup behavior |
| Naming Conventions | `identifierStyle`, `levelNamePattern` | Control naming patterns in the project |
| Custom Commands | `customCommands` | User-defined scripts that run at specific points |

Sources: [src/electron.renderer/data/Project.hx:23-49](), [src/electron.renderer/ui/modal/panel/EditProject.hx:1-537]()

### Project Flags System

LDtk uses a flexible flag system for boolean project settings:

```haxe
var flags: Map<ldtk.Json.ProjectFlag, Bool>;
```

These flags are accessed through helper methods:

```haxe
project.hasFlag(MultiWorlds);
project.setFlag(PrependIndexToLevelFileNames, true);
```

Important project flags include:
- `MultiWorlds`: Enable support for multiple worlds 
- `PrependIndexToLevelFileNames`: Add indices to level filenames
- `ExportPreCsvIntGridFormat`: Export using legacy format
- `UseMultilinesType`: Use different field type for multiline text

Sources: [src/electron.renderer/data/Project.hx:41](), [src/electron.renderer/data/Project.hx:380-404](), [src/electron.renderer/ui/modal/panel/EditProject.hx:6-12]()

### Settings UI

The Project Settings panel (`EditProject`) provides a UI for changing project-specific settings:

- Uses HTML templates from `app/assets/tpl/editProject.html`
- Updates settings immediately when changed
- Suggests saving the project when certain settings are changed
- Includes special editors for patterns (level naming, PNG export)

Sources: [src/electron.renderer/ui/modal/panel/EditProject.hx:1-537](), [app/assets/tpl/editProject.html:1-255]()

## Settings Persistence

### Application Settings Persistence

Application settings are automatically saved whenever they change:

```mermaid
sequenceDiagram
    participant User
    participant EditAppSettings as "EditAppSettings Dialog"
    participant Settings as "Settings Class"
    participant Storage as "LocalStorage"
    participant Disk as "Settings File"
    
    User->>EditAppSettings: Change setting
    EditAppSettings->>Settings: onSettingChanged()
    Settings->>Storage: save()
    Storage->>Disk: Write JSON
    EditAppSettings->>User: Update UI
```

Sources: [src/electron.common/Settings.hx:345-346](), [src/electron.renderer/ui/modal/dialog/EditAppSettings.hx:248-255]()

### Project Settings Persistence

Project settings are saved with the project file using the `ProjectSaver` system:

```mermaid
sequenceDiagram
    participant User
    participant Editor as "Editor"
    participant ProjectSaver as "ProjectSaver"
    participant Project as "Project Class"
    participant Disk as "Project File (.ldtk)"
    
    User->>Editor: Save Project
    Editor->>ProjectSaver: new(project)
    ProjectSaver->>ProjectSaver: prepareProjectSavingData()
    ProjectSaver->>Project: toJson()
    Project->>ProjectSaver: project JSON
    ProjectSaver->>ProjectSaver: jsonStringify()
    ProjectSaver->>Disk: Write JSON
```

Sources: [src/electron.renderer/ui/ProjectSaver.hx:656-713]()

## Initialization Flow

Application settings are loaded at application startup:

```mermaid
graph TD
    Start["Application Start"] --> MainInit["ElectronMain.main()"]
    MainInit --> LoadSettings["settings = new Settings()"]
    LoadSettings --> ReadStorage["ls.readObject()"]
    ReadStorage --> ApplySettings["Apply initial settings\n(e.g., GPU selection)"]
    ApplySettings --> WindowInit["Create main window"]
    WindowInit --> ApplyWindow["Apply window settings\n(e.g., zoom factor)"]
```

Sources: [src/electron.main/ElectronMain.hx:11-13](), [src/electron.main/ElectronMain.hx:103-104]()

Project settings are loaded when a project is opened:

```mermaid
graph TD
    OpenProject["Open Project"] --> ProjectLoader["ProjectLoader.new()"]
    ProjectLoader --> ReadJSON["Read project JSON"]
    ReadJSON --> ParseJSON["Parse JSON"]
    ParseJSON --> CreateProject["Project.fromJson()"]
    CreateProject --> LoadExternal["Load external levels\n(if enabled)"]
```

Sources: [src/electron.renderer/ui/ProjectLoader.hx:42-102](), [src/electron.renderer/ui/ProjectLoader.hx:100-102]()

## Emergency Settings Recovery

If LDtk crashes, it attempts to:

1. Save a backup of the current project (with "crash" suffix)
2. Disable automatic loading of the last project on next startup

```haxe
// Try to disable last project auto-reload
try {
    settings.v.lastProject = null;
    settings.save();
}
catch(_) {}
```

Sources: [src/electron.renderer/page/CrashReport.hx:123-128]()

## Integration Points

Settings are integrated throughout the codebase:

- **Application startup**: Settings determine GPU usage, window size, etc.
- **UI rendering**: Settings affect scaling, colors, and display options
- **Editor behavior**: Settings control navigation, selection behavior, etc.
- **Project export**: Settings determine export formats and options
- **Project backups**: Settings control automatic backup behavior

Sources: [src/electron.main/ElectronMain.hx:14-16](), [src/electron.renderer/display/LayerRender.hx:128-132]()

---

# Page: Multi-World Projects

# Multi-World Projects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/tpl/entityInstanceEditor.html
- app/assets/tpl/levelInstanceForm.html
- app/assets/tpl/worldPanel.html
- app/extraFiles/samples/AutoLayers_1_basic.ldtk
- app/extraFiles/samples/AutoLayers_2_stamps.ldtk
- app/extraFiles/samples/AutoLayers_3_Mosaic.ldtk
- app/extraFiles/samples/AutoLayers_4_Assistant.ldtk
- app/extraFiles/samples/AutoLayers_5_Advanced.ldtk
- app/extraFiles/samples/AutoLayers_6_OptionalRules.ldtk
- app/extraFiles/samples/Entities.ldtk
- app/extraFiles/samples/SeparateLevelFiles.ldtk
- app/extraFiles/samples/Test_file_for_API_showing_all_features.ldtk
- app/extraFiles/samples/Typical_2D_platformer_example.ldtk
- app/extraFiles/samples/Typical_TopDown_example.ldtk
- app/extraFiles/samples/WorldMap_Free_layout.ldtk
- app/extraFiles/samples/WorldMap_GridVania_layout.ldtk
- src/electron.renderer/GenericLevelElementGroup.hx
- src/electron.renderer/Tool.hx
- src/electron.renderer/WorldTool.hx
- src/electron.renderer/data/Level.hx
- src/electron.renderer/display/Rulers.hx
- src/electron.renderer/display/WorldRender.hx
- src/electron.renderer/tool/ResizeTool.hx
- src/electron.renderer/tool/SelectionTool.hx
- src/electron.renderer/tool/lt/EntityTool.hx
- src/electron.renderer/tool/lt/IntGridTool.hx
- src/electron.renderer/tool/lt/TileTool.hx
- src/electron.renderer/ui/Cursor.hx
- src/electron.renderer/ui/EntityInstanceEditor.hx
- src/electron.renderer/ui/LevelInstanceForm.hx
- src/electron.renderer/ui/modal/panel/LevelInstancePanel.hx
- src/electron.renderer/ui/modal/panel/WorldPanel.hx
- src/electron.renderer/ui/vp/LevelSpotPicker.hx
- tests/_empty.ldtk
- tests/atlas/collisions.png
- tests/cdbIcons.ldtk
- tests/lab1.ldtk
- tests/labRefs.ldtk
- tests/multiWorldsTest.ldtk

</details>



Multi-World Projects is a feature in LDtk that allows you to organize your levels into separate "worlds" within a single project file. This enables better organization of complex games with multiple distinct areas, chapters, or sections. Each world maintains its own collection of levels and can have different layout settings.

Sources: [src/electron.renderer/ui/modal/panel/WorldPanel.hx:13-14](), [src/electron.renderer/display/WorldRender.hx:487-488]()

## World Structure

In LDtk, the hierarchy for Multi-World Projects follows this structure:

```mermaid
graph TD
    A["Project"] --> B1["World 1"]
    A --> B2["World 2"]
    A --> B3["World 3"]
    
    B1 --> C1["Level 1.1"]
    B1 --> C2["Level 1.2"]
    
    B2 --> D1["Level 2.1"]
    B2 --> D2["Level 2.2"]
    B2 --> D3["Level 2.3"]
    
    B3 --> E1["Level 3.1"]
```

Each world contains its own unique identifier, settings, and a collection of levels. Worlds are separate containers that help organize related levels together.

Sources: [src/electron.renderer/data/Level.hx:589-609]()

## Enabling Multi-World Support

Multi-World support is controlled by a project flag. By default, new projects only have a single world. To enable multiple worlds:

1. The project needs to have the `MultiWorlds` flag set
2. When this flag is enabled, the world management UI becomes accessible
3. Without this flag, the world bar in the UI is hidden

Sources: [src/electron.renderer/ui/modal/panel/WorldPanel.hx:13-14]()

## World Layouts

LDtk supports four different world layouts, each organizing levels in specific ways:

```mermaid
graph TD
    subgraph "World Layouts"
        A["WorldLayout"] --> B["Free"]
        A --> C["GridVania"]
        A --> D["LinearHorizontal"]
        A --> E["LinearVertical"]
    end
```

### Free Layout

In Free layout, levels can be positioned anywhere in 2D space. This gives complete freedom in organizing the world map.

### GridVania Layout

GridVania organizes levels on a large grid. Levels snap to grid positions but can still be arranged with flexibility. This layout is useful for metroidvania-style games.

### LinearHorizontal Layout

Levels are arranged horizontally in a sequence, like chapters in a book. The exact position of levels is automatically determined.

### LinearVertical Layout

Similar to LinearHorizontal, but levels are arranged vertically in sequence.

Sources: [src/electron.renderer/WorldTool.hx:189-213](), [app/extraFiles/samples/WorldMap_GridVania_layout.ldtk:31](), [app/extraFiles/samples/WorldMap_Free_layout.ldtk:17]()

## World Depth

Worlds in LDtk can have multiple depth layers, creating a pseudo-3D organization:

```mermaid
graph TD
    subgraph "World Depth Layers"
        A["World"] --> B["Depth Layer -1"]
        A --> C["Depth Layer 0 (Default)"]
        A --> D["Depth Layer 1"]
    end
    
    B --> E["Background Levels"]
    C --> F["Main Levels"]
    D --> G["Foreground Levels"]
```

- Each level has a `worldDepth` property determining its layer
- Levels with different depths are rendered with transparency/opacity differences
- Navigation between depth layers is possible using Page Up/Down keys

Sources: [src/electron.renderer/display/WorldRender.hx:381-407](), [src/electron.renderer/display/WorldRender.hx:702-726]()

## Managing Worlds

### Creating and Deleting Worlds

Worlds can be created via the World Panel UI:

```mermaid
flowchart LR
    A["World Panel"] --> B["Create World"]
    A --> C["Delete World"]
    A --> D["Change World Settings"]
    B --> E["New World with Default Settings"]
    C --> F["Delete Current World (if not last)"]
```

- New worlds are created with default settings
- The last world in a project cannot be deleted
- Deleting a world removes all levels contained within it

Sources: [src/electron.renderer/ui/modal/panel/WorldPanel.hx:16-47]()

### World Navigation

The UI allows switching between worlds:

1. Dropdown menu to select active world
2. Right-click context menu in world view to switch worlds
3. When switching, the editor centers on the selected world

Sources: [src/electron.renderer/ui/modal/panel/WorldPanel.hx:158-169](), [src/electron.renderer/WorldTool.hx:107-120]()

## Working with Levels in Multiple Worlds

### Moving Levels Between Worlds

Levels can be moved from one world to another:

```mermaid
sequenceDiagram
    participant "Source World" as SW
    participant "Level" as L
    participant "Target World" as TW
    
    SW->>L: Contains level
    L->>L: moveToWorld(target)
    L->>SW: Remove from source
    L->>TW: Add to target
    SW->>SW: reorganizeWorld()
    TW->>TW: reorganizeWorld()
```

The context menu in World Mode provides options to move a level to a different world.

Sources: [src/electron.renderer/data/Level.hx:596-609](), [src/electron.renderer/WorldTool.hx:122-142]()

### Level Identifier Management

When using multiple worlds, level identifiers can be prefixed with the world's identifier:

- The title display changes to show the world identifier when multiple worlds are enabled
- This helps distinguish levels with the same name across different worlds

Sources: [src/electron.renderer/display/WorldRender.hx:487-488]()

## Rendering Multiple Worlds

The `WorldRender` class handles rendering worlds and their levels:

```mermaid
flowchart TD
    A["WorldRender"] --> B["Render Current World"]
    B --> C["Render Background"]
    B --> D["Render Levels"]
    B --> E["Render World Title"]
    B --> F["Render Grids"]
    
    D --> G["Level Instances"]
    G --> H["Level Graphics"]
    G --> I["Level Fields"]
    G --> J["Level Identifiers"]
```

When the world changes, the renderer clears existing level instances and rebuilds them for the new world.

Sources: [src/electron.renderer/display/WorldRender.hx:140-144](), [src/electron.renderer/display/WorldRender.hx:441-469]()

## Implementation Details

### World-Level Connections

In the codebase, a level maintains a reference to its parent world:

```mermaid
classDiagram
    class Level {
        _project: Project
        _world: World
        uid: Int
        iid: String
        identifier: String
        worldX: Int
        worldY: Int
        worldDepth: Int
        isInWorld(w:World): Boolean
        moveToWorld(target:World): Boolean
    }
    
    class World {
        iid: String
        identifier: String
        levels: Level[]
        worldLayout: WorldLayout
        removeLevel(l:Level): Boolean
        addLevel(l:Level): Void
        reorganizeWorld(): Void
    }
    
    Level "many" --o "1" World
```

- Each level has a `_world` reference pointing to its parent world
- The `isInWorld(w:World)` method checks if a level belongs to a specific world
- When moving a level, both worlds are reorganized to maintain consistency

Sources: [src/electron.renderer/data/Level.hx:4-6](), [src/electron.renderer/data/Level.hx:589-609]()

### Navigation in World View

In the World View mode:

- Double-clicking a level enters that level for editing
- Panning and zooming allow navigation around the world
- Page Up/Down keys navigate between world depth layers
- World grid settings control the snapping behavior when positioning levels

Sources: [src/electron.renderer/WorldTool.hx:219-224](), [src/electron.renderer/display/WorldRender.hx:166]()

## UI Elements for Multi-World Management

The World Panel provides interface controls for:

1. Switching between worlds (dropdown)
2. Creating new worlds
3. Deleting worlds
4. Managing world settings (layout, grid size)
5. Navigating levels within the active world

Sources: [src/electron.renderer/ui/modal/panel/WorldPanel.hx:143-179]()

## Moving Levels Between Worlds

When moving a level to another world:

1. Level is first removed from its source world
2. Level is added to the target world
3. Level's world reference is updated
4. Both worlds are reorganized based on their world layout settings
5. The editor updates to reflect the changes
6. Neighboring levels in both worlds are updated to recognize changes

Sources: [src/electron.renderer/data/Level.hx:596-609](), [src/electron.renderer/WorldTool.hx:122-142]()

## World Layout Impact on Level Positioning

The world layout affects how levels are positioned and moved:

- In Free and GridVania layouts, levels can be freely positioned
- In LinearHorizontal and LinearVertical layouts, levels are automatically arranged in sequence
- When moving levels in linear layouts, their position in the sequence can change
- When dragging levels, different snapping behaviors apply based on the layout

Sources: [src/electron.renderer/WorldTool.hx:189-213](), [src/electron.renderer/WorldTool.hx:252-392]()

---

# Page: Error Handling and Crash Recovery

# Error Handling and Crash Recovery

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- app/assets/icons/ghost.svg
- app/assets/tpl/editProject.html
- app/assets/tpl/pages/crashReport.html
- src/electron.renderer/Const.hx
- src/electron.renderer/data/Project.hx
- src/electron.renderer/display/LayerRender.hx
- src/electron.renderer/page/CrashReport.hx
- src/electron.renderer/ui/ProjectLoader.hx
- src/electron.renderer/ui/ProjectSaver.hx
- src/electron.renderer/ui/modal/panel/EditProject.hx

</details>



This document details LDtk's error handling systems and crash recovery mechanisms that help preserve user data during errors and crashes. The system provides safeguards against data loss through various backup strategies and comprehensive error handling.

## Overview

LDtk implements multiple layers of error handling and recovery to ensure data integrity:

1. **Project backup system** - Configurable automatic backups when saving
2. **Crash recovery** - Emergency saving of unsaved work during crashes
3. **Structured error handling** - During project loading and saving
4. **User-friendly error messages** - Clear feedback about problems and recovery options

### Error Handling Architecture

```mermaid
graph TD
    subgraph "Error Handling Components"
        EH["Error Handling"] --> BU["Backup System"]
        EH --> LD["Loading Error Handling"]
        EH --> SV["Saving Error Handling"] 
        EH --> CR["Crash Recovery"]
    end
    
    subgraph "Backup System"
        BU --> BA["Automatic Backups"]
        BU --> BM["Backup Management"]
        BU --> CB["Crash Backups"]
    end
    
    subgraph "Loading Error Handling"
        LD --> LET["Error Types"]
        LD --> LER["Recovery Strategies"]
        LD --> LEF["User Feedback"]
    end
    
    subgraph "Saving Error Handling"
        SV --> SSM["State Machine"]
        SV --> SER["Error Detection"]
        SV --> SRV["Recovery Options"]
    end
    
    subgraph "Crash Recovery"
        CR --> CRD["Crash Detection"]
        CR --> CRI["Crash Report UI"]
        CR --> CRB["Automatic Backups"]
    end
```

Sources:
- [src/electron.renderer/page/CrashReport.hx]()
- [src/electron.renderer/ui/ProjectSaver.hx]()
- [src/electron.renderer/ui/ProjectLoader.hx]()
- [src/electron.renderer/data/Project.hx]()

## Project Backup System

LDtk provides a robust backup system that creates copies of projects during save operations to prevent data loss.

### Backup Configuration

Users can configure the backup system through the project settings panel:

| Setting | Description | Default |
|---------|-------------|---------|
| Backup on save | Enable/disable automatic backups | Disabled |
| Backup limit | Maximum number of backups to keep | 10 |
| Backup location | Custom backup directory | `[project]/backups` |

The UI displays a warning for large projects with backups disabled: "It's recommended to enable backups for large or important projects."

### Backup Directory Structure

Backups use a consistent naming convention:
```
[project]/backups/[projectId]_[date]_[time]/
```

For crash backups, the suffix "_crash" is added:
```
[project]/backups/[projectId]_[date]_[time]_crash/
```

### Backup Management Process

```mermaid
flowchart TD
    A["Begin Save Process"] --> B{"Is backupOnSave enabled?"}
    B -->|"Yes"| C["Create backup directory with timestamp"]
    B -->|"No"| G["Skip backup"]
    
    C --> D["Copy project files to backup directory"]
    D --> E{"Backup count > backupLimit?"}
    E -->|"Yes"| F["Remove oldest backups"]
    E -->|"No"| G
    
    G --> H["Continue save process"]
```

Sources:
- [src/electron.renderer/ui/ProjectSaver.hx:587-656]()
- [src/electron.renderer/ui/modal/panel/EditProject.hx:155-207]()
- [src/electron.renderer/data/Project.hx:84-101]()
- [app/assets/tpl/editProject.html:100-116]()

## Crash Recovery

The crash recovery system activates when an unhandled exception occurs, attempting to preserve unsaved work.

### Crash Handling Flow

```mermaid
sequenceDiagram
    participant App as "App.ME"
    participant Error as "Unhandled Error"
    participant CR as "CrashReport"
    participant FS as "File System"
    participant UI as "CrashReport UI"
    
    Error->>App: Exception thrown
    App->>App: Catch at application level
    App->>App: destroyAllExcept([CrashReport, App.ME])
    App->>App: cancelEverything()
    App->>CR: new CrashReport(error, activeProcesses, unsavedProject)
    CR->>FS: App.LOG.flushToFile()
    
    alt unsavedProject != null
        CR->>FS: Create crash backup directory
        CR->>FS: Save project main file
        CR->>FS: Save external level files
        CR->>App: Register in recent projects
    end
    
    CR->>UI: Display error message
    CR->>UI: Show backup status
    CR->>UI: Provide copy/report/restart options
```

### Crash Report Interface

When a crash occurs, LDtk displays a dedicated crash report screen that:

1. Shows the error message and type
2. Indicates if a backup was successfully created
3. Provides buttons to:
   - Copy error details to clipboard (for reporting)
   - Report the issue on GitHub
   - Restart the application

### Crash Backup Implementation

During a crash, if an unsaved project is open, the system:

1. Builds a special backup path with the "_crash" suffix
2. Creates the backup directory
3. Saves the main project file
4. Saves all external level files
5. Registers the backup in the recent projects list

This ensures that even in the worst-case scenario, users can recover their work.

Sources:
- [src/electron.renderer/page/CrashReport.hx:6-133]()
- [src/electron.renderer/page/CrashReport.hx:92-115]() - Crash backup creation
- [app/assets/tpl/pages/crashReport.html]()

## Error Handling During Loading

LDtk implements structured error handling during project loading to handle various failure scenarios.

### Loading Error Types

The system defines specific error types for different loading failures:

```haxe
enum LoadingError {
    ProjectNotFound;
    ExternalDirMissing(relPath:String);
    FileRead(err:String);
    JsonParse(err:String);
    ProjectInit(err:String);
    UnsupportedWinNetDrive;
}
```

### Loading Process and Error Handling

```mermaid
flowchart TD
    Start["ProjectLoader.new()"] --> CheckPath["Check file path"]
    CheckPath --> ReadFile["Read JSON file"]
    ReadFile --> ParseJSON["Parse JSON"]
    ParseJSON --> CreateProject["Create Project instance"]
    
    subgraph "External Levels"
        CreateProject --> CheckExternal["Check external levels"]
        CheckExternal --> LoadExternals["Load external level files"]
        LoadExternals --> FixPaths["Fix broken paths if needed"]
    end
    
    FixPaths --> InitAccess["Reset quick level accesses"]
    InitAccess --> RunCommands["Run AfterLoad commands"]
    RunCommands --> Complete["Loading complete"]
    
    CheckPath -- "Error" --> HandleErr1["Error: ProjectNotFound"]
    ReadFile -- "Error" --> HandleErr2["Error: FileRead"]
    ParseJSON -- "Error" --> HandleErr3["Error: JsonParse"]
    CreateProject -- "Error" --> HandleErr4["Error: ProjectInit"]
    CheckExternal -- "Error" --> HandleErr5["Error: ExternalDirMissing"]
    
    subgraph "Error Handling"
        HandleErr1 --> ShowError["Display error message"]
        HandleErr2 --> ShowError
        HandleErr3 --> ShowError
        HandleErr4 --> ShowError
        HandleErr5 --> ShowError
    end
```

### Recovery Strategies

The loading system implements several recovery strategies:

1. **Version compatibility handling**: Automatically upgrading older project formats
2. **External level recovery**: Creating new empty levels when files are missing
3. **Path fixing**: Detecting and fixing renamed project paths
4. **Permission checking**: Verifying system access before attempting operations

Sources:
- [src/electron.renderer/ui/ProjectLoader.hx:12-244]()
- [src/electron.renderer/ui/ProjectLoader.hx:22-31]() - Error handling setup
- [src/electron.renderer/ui/ProjectLoader.hx:217-244]() - Error display logic
- [src/electron.renderer/data/Project.hx:262-373]() - Project initialization with error handling

## Error Handling During Saving

LDtk uses a state machine approach for project saving, with comprehensive error handling at each step.

### Saving State Machine

```mermaid
stateDiagram-v2
    [*] --> InQueue
    InQueue --> PreChecks
    PreChecks --> BeforeSavingActions
    BeforeSavingActions --> BeforeSavingCustomCommands
    BeforeSavingCustomCommands --> AutoLayers
    AutoLayers --> Backup
    Backup --> CheckLevelCache
    CheckLevelCache --> SavingMainFile
    SavingMainFile --> SavingExternLevels
    SavingExternLevels --> WritingImages
    WritingImages --> ExportingTiled
    ExportingTiled --> ExportingGMS
    ExportingGMS --> WritingSimplifiedFormat
    WritingSimplifiedFormat --> AfterSavingCustomCommands
    AfterSavingCustomCommands --> Done
    Done --> [*]
    
    state "Error Handling" as Error {
        ShowModal --> RetryOption
        ShowModal --> SaveAsOption
        ShowModal --> OpenFolderOption
        ShowModal --> CancelOption
    }
    
    PreChecks --> Error: Permission issues
    SavingMainFile --> Error: Write error
    SavingExternLevels --> Error: Write error
    WritingImages --> Error: Image creation error
```

### Error Detection and Handling

The saving system checks for various errors:

1. **Filesystem permissions**: Verifies write permissions before attempting to save
2. **Windows network drives**: Detects and warns about potential issues with network drives
3. **Directory conflicts**: Checks if directories exist or need to be created
4. **Write failures**: Handles errors when writing files fails

### Error Recovery Options

When errors occur during saving, users are presented with multiple recovery options:

1. **Retry**: Attempt the save operation again
2. **Save as...**: Save to a different location
3. **Open project folder**: Examine the filesystem directly
4. **Cancel**: Abort the save operation

Sources:
- [src/electron.renderer/ui/ProjectSaver.hx:3-20]() - Saving states
- [src/electron.renderer/ui/ProjectSaver.hx:66-93]() - Error display
- [src/electron.renderer/ui/ProjectSaver.hx:96-184]() - State machine implementation
- [src/electron.renderer/ui/ProjectSaver.hx:119-147]() - PreChecks error handling

## Advanced Features

### Automated State Recovery

When loading projects, LDtk attempts to maintain compatibility with older versions:

1. **Version detection**: Identifies projects created with older LDtk versions
2. **Auto-upgrading**: Automatically updates older project formats to current format
3. **Recommending re-saving**: Suggests re-saving projects to fully update them

```mermaid
graph TD
    A["Load Project"] --> B{"Is project from older version?"}
    B -->|"Yes"| C["Mark for re-saving"]
    B -->|"No"| F["Continue normal loading"]
    
    C --> D["Load with compatibility mode"]
    D --> E["Suggest re-saving to user"]
    E --> F
    
    F --> G["Complete loading"]
```

### Windows Network Drive Handling

LDtk specially handles Windows network drives (paths starting with `\\`), which can cause performance issues:

1. Detects network drives during path checks
2. Warns users about potential performance and permission issues
3. Provides guidance on using local paths instead

### External File Consistency

The system maintains consistency between the main project file and external files:

1. **Relationship checks**: Verifies relationships between files
2. **Path repairs**: Attempts to fix broken paths
3. **Missing file handling**: Creates replacement files or provides error messages for missing content

Sources:
- [src/electron.renderer/ui/ProjectLoader.hx:76-94]() - Version checking
- [src/electron.renderer/ui/ProjectLoader.hx:119-166]() - External level loading
- [src/electron.renderer/ui/ProjectSaver.hx:119-147]() - Network drive checking
- [src/electron.renderer/data/Project.hx:191-204]() - Path fixing

## Conclusion

LDtk's error handling and crash recovery system is designed to protect user data through multiple layers of safeguards:

1. **Preventive measures**: Backups and permission checks
2. **Recovery options**: Crash backups and error recovery strategies
3. **Clear user feedback**: Detailed error messages and recovery guidance

These systems work together to ensure that even when errors occur, user data is preserved and recovery is possible.