# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/codeql-analysis.yml
- .github/workflows/docs.yml
- .github/workflows/macos-latest.yml
- .github/workflows/packages.yml
- .github/workflows/ubuntu.yml
- .travis.yml
- NEWS.md
- README.md
- appveyor.yml
- dist/linux/push-to-itch.sh
- dist/macos/push-to-itch.sh
- docs/conf.py
- docs/index.rst
- docs/manual/export.rst
- docs/manual/images/preferences-general.png
- docs/manual/images/python-windows.png
- docs/manual/introduction.rst
- docs/manual/maps.rst
- docs/manual/python.rst
- docs/reference/support-for-tmx-maps.rst
- org.mapeditor.Tiled.appdata.xml
- snap/snapcraft.yaml
- src/plugins/gmx/gmxplugin.cpp
- tiled.qbs

</details>



This document provides a high-level overview of the Tiled Map Editor's architecture, core components, and how they interact. Tiled is a general-purpose tile map editor for creating and editing tile-based maps for games, with support for various map orientations, layer types, and flexible customization options.

For information about specific systems like terrain editing, see [Using Terrains](#6). For details about property editing, see [Property System](#2.3).

## Core Architecture

The following diagram illustrates the primary components and their relationships in Tiled:

```mermaid
graph TD
    subgraph "Application Layer"
        MainWindow["MainWindow"]
        DocumentManager["DocumentManager"]
        PreferencesSystem["Preferences System"]
        I18n["Internationalization"]
    end

    subgraph "Document Layer"
        Document["Document"]
        MapDocument["MapDocument"]
        TilesetDocument["TilesetDocument"]
        LayerModel["LayerModel"]
    end

    subgraph "View Layer"
        MapEditor["MapEditor"]
        TilesetEditor["TilesetEditor"]
        MapView["MapView"]
        TilesetView["TilesetView"]
        MapScene["MapScene"]
        TilesetDock["TilesetDock"]
        PropertiesWidget["PropertiesWidget"]
    end

    subgraph "Editing Tools"
        Tools["Tools System"]
        StampBrush["StampBrush"]
        TerrainBrush["TerrainBrush"]
        ObjectSelectionTool["ObjectSelectionTool"]
        BucketFillTool["BucketFillTool"]
        ShapeFillTool["ShapeFillTool"]
        AutoMapper["AutoMapper"]
    end

    subgraph "Rendering System"
        MapRenderer["MapRenderer"]
        OrthogonalRenderer["OrthogonalRenderer"]
        IsometricRenderer["IsometricRenderer"]
        HexagonalRenderer["HexagonalRenderer"]
        StaggeredRenderer["StaggeredRenderer"]
    end

    subgraph "Data Layer"
        Map["Map"]
        Tileset["Tileset"]
        Layer["Layer"]
        TileLayer["TileLayer"]
        ObjectGroup["ObjectGroup"]
        ImageLayer["ImageLayer"]
        GroupLayer["GroupLayer"]
    end

    subgraph "Extension System"
        ScriptManager["ScriptManager"]
        PluginManager["PluginManager"]
        FileFormat["FileFormat"]
    end

    MainWindow --> DocumentManager
    MainWindow --> MapEditor
    MainWindow --> TilesetEditor
    DocumentManager --> Document
    Document <|-- MapDocument
    Document <|-- TilesetDocument
    MapDocument --> Map
    TilesetDocument --> Tileset
    MapEditor --> MapView
    MapEditor --> Tools
    TilesetEditor --> TilesetView
    MapView --> MapScene
    MapScene --> MapRenderer
    MapRenderer <|-- OrthogonalRenderer
    MapRenderer <|-- IsometricRenderer
    MapRenderer <|-- HexagonalRenderer
    MapRenderer <|-- StaggeredRenderer
    Map --> Layer
    Layer <|-- TileLayer
    Layer <|-- ObjectGroup
    Layer <|-- ImageLayer
    Layer <|-- GroupLayer
    Tools --> StampBrush
    Tools --> TerrainBrush
    Tools --> ObjectSelectionTool
    Tools --> BucketFillTool
    Tools --> ShapeFillTool
    Tools --> AutoMapper
```

Sources: [tiled.qbs], [README.md]

## Document and Editing Pipeline

The document management system handles loading, saving, and tracking open documents, working closely with editing tools to provide a comprehensive editing experience:

```mermaid
flowchart TD
    subgraph "Document Management"
        MainWindow["MainWindow"] --> DocumentManager["DocumentManager"]
        DocumentManager --> MapDocument["MapDocument"]
        DocumentManager --> TilesetDocument["TilesetDocument"]
        MapDocument --> Map["Map"]
        TilesetDocument --> Tileset["Tileset"]
    end

    subgraph "Map Structure"
        Map --> Layers["Layers"]
        Layers --> TileLayer["TileLayer"]
        Layers --> ObjectGroup["ObjectGroup"]
        Layers --> ImageLayer["ImageLayer"]
        Layers --> GroupLayer["GroupLayer"]
        TileLayer --> Cell["Cells"]
        TileLayer --> Chunk["Chunks"]
        ObjectGroup --> MapObject["MapObjects"]
        Map --> Tilesets["Tilesets"]
    end

    subgraph "View Components"
        MapEditor["MapEditor"] --> MapView["MapView"]
        TilesetEditor["TilesetEditor"] --> TilesetView["TilesetView"]
        MapView --> MapScene["MapScene"]
        MapScene --> MapItem["MapItem"]
        MapItem --> ObjectSelectionItem["ObjectSelectionItem"]
        MainWindow --> MapEditor
        MainWindow --> TilesetEditor
    end

    subgraph "Editing Tools"
        Tools["Tool System"]
        Tools --> ObjectSelectionTool["ObjectSelectionTool"]
        Tools --> StampBrush["StampBrush"]
        Tools --> TerrainBrush["TerrainBrush"]
        Tools --> BucketFillTool["BucketFillTool"]
        Tools --> ShapeFillTool["ShapeFillTool"]
        AutomappingManager["AutomappingManager"] --> AutoMapper["AutoMapper"]
    end

    MapEditor --> Tools
    MapDocument <--> MapEditor
    TilesetDocument <--> TilesetEditor
    Tools --> MapScene
    MapScene --> MapDocument
    TilesetView --> TilesetDocument
    AutoMapper --> MapDocument
```

Sources: [src/tiled/mainwindow.cpp], [src/tiled/documentmanager.cpp], [src/tiled/abstracttool.cpp]

## Key Components

### Application and Document System

- **MainWindow**: The primary window containing all UI elements
- **DocumentManager**: Manages loading, saving, and switching between documents
- **Document**: Abstract base class for all document types
- **MapDocument**: Represents a map being edited
- **TilesetDocument**: Represents a tileset being edited

Each document type handles its specific data model (Map or Tileset) and maintains its undo stack for editing operations.

Sources: [src/tiled/mainwindow.cpp], [src/tiled/document.h], [src/tiled/mapdocument.h], [src/tiled/tilesetdocument.h]

### Map and Tileset Data Model

The core data structures for storing map and tileset information:

| Component | Description |
|-----------|-------------|
| `Map` | Container for layers, tilesets references, properties, and map metadata |
| `Tileset` | Collection of tiles with properties and terrain information |
| `Layer` | Base class for all layer types with common properties |
| `TileLayer` | Grid of cells containing tile references |
| `ObjectGroup` | Collection of map objects (rectangles, polygons, etc.) |
| `ImageLayer` | Layer containing a single image with positioning and properties |
| `GroupLayer` | Container for organizing other layers hierarchically |

Sources: [src/libtiled/map.h], [src/libtiled/tileset.h], [src/libtiled/layer.h], [src/libtiled/tilelayer.h], [src/libtiled/objectgroup.h], [src/libtiled/imagelayer.h], [src/libtiled/grouplayer.h]

### Rendering System

```mermaid
flowchart TD
    subgraph "Map Rendering"
        MapScene["MapScene"]
        MapItem["MapItem"]
        MapRenderer["MapRenderer"]
    end

    subgraph "Renderer Types"
        MapRenderer --> OrthogonalRenderer["OrthogonalRenderer"]
        MapRenderer --> IsometricRenderer["IsometricRenderer"]
        MapRenderer --> HexagonalRenderer["HexagonalRenderer"]
        MapRenderer --> StaggeredRenderer["StaggeredRenderer"]
    end

    subgraph "Layer Rendering"
        LayerItem["LayerItem"]
        TileLayerItem["TileLayerItem"] --> LayerItem
        ObjectGroupItem["ObjectGroupItem"] --> LayerItem
        ImageLayerItem["ImageLayerItem"] --> LayerItem
        GroupLayerItem["GroupLayerItem"] --> LayerItem
    end

    MapScene --> MapItem
    MapItem --> LayerItem
    MapItem --> MapRenderer
```

The `MapRenderer` class hierarchy handles:
- Converting between screen and tile coordinates
- Rendering tiles based on map orientation
- Supporting different map orientations (orthogonal, isometric, hexagonal, staggered)
- Handling layer opacity and visibility

Sources: [src/libtiled/maprenderer.h], [src/libtiled/orthogonalrenderer.h], [src/libtiled/isometricrenderer.h], [src/libtiled/hexagonalrenderer.h], [src/libtiled/staggeredrenderer.h]

### Editing Tools

```mermaid
flowchart TD
    subgraph "Tool Base Classes"
        AbstractTool["AbstractTool"]
        AbstractTileTool["AbstractTileTool"] --> AbstractTool
        AbstractObjectTool["AbstractObjectTool"] --> AbstractTool
    end

    subgraph "Tile Editing Tools"
        StampBrush["StampBrush"] --> AbstractTileTool
        TerrainBrush["TerrainBrush"] --> AbstractTileTool
        BucketFillTool["BucketFillTool"] --> AbstractTileTool
        ShapeFillTool["ShapeFillTool"] --> AbstractTileTool
        EraserTool["EraserTool"] --> AbstractTileTool
    end

    subgraph "Object Editing Tools"
        ObjectSelectionTool["ObjectSelectionTool"] --> AbstractObjectTool
        EditPolygonTool["EditPolygonTool"] --> AbstractObjectTool
        CreateObjectTool["CreateObjectTool"] --> AbstractObjectTool
    end
```

Each tool:
- Handles mouse and keyboard input
- Performs specific editing operations
- Creates appropriate undo commands
- Provides visual feedback during editing

Sources: [src/tiled/abstracttool.h], [src/tiled/abstracttiletool.h], [src/tiled/abstractobjecttool.h], [src/tiled/stampbrush.cpp], [src/tiled/terrainbrush.cpp], [src/tiled/bucketfilltool.cpp]

## File I/O System

The File I/O system handles loading and saving maps and tilesets in various formats:

```mermaid
flowchart LR
    subgraph "File I/O System"
        FileFormats["File Formats"]
        MapReader["MapReader"]
        MapWriter["MapWriter"]
        VariantToMapConverter["VariantToMapConverter"]
        MapToVariantConverter["MapToVariantConverter"]
    end

    subgraph "Data Models"
        Map["Map"]
        Tileset["Tileset"]
        Layer["Layer"]
    end

    subgraph "Document System"
        MapDocument["MapDocument"]
        TilesetDocument["TilesetDocument"]
        DocumentManager["DocumentManager"]
    end

    MapReader -->|"Reads TMX/TSX"| Map
    MapReader -->|"Reads TSX"| Tileset
    VariantToMapConverter -->|"Converts JSON"| Map
    VariantToMapConverter -->|"Converts JSON"| Tileset
    
    Map -->|"Writes TMX"| MapWriter
    Tileset -->|"Writes TSX"| MapWriter
    Map -->|"Converts to JSON"| MapToVariantConverter
    Tileset -->|"Converts to JSON"| MapToVariantConverter
    
    Map -->|"Creates"| MapDocument
    Tileset -->|"Creates"| TilesetDocument
    
    DocumentManager -->|"Loads"| MapReader
    DocumentManager -->|"Loads"| VariantToMapConverter
    DocumentManager -->|"Saves"| MapWriter
    DocumentManager -->|"Saves"| MapToVariantConverter
    
    FileFormats -->|"Implements"| MapReader
    FileFormats -->|"Implements"| MapWriter
```

Supported formats include:
- TMX/TSX: Native XML-based formats
- JSON: Alternative format with equivalent capabilities
- CSV: Simple tile layer format
- Various export formats for game engines (Godot, GameMaker, Defold, etc.)

Sources: [src/libtiled/mapreader.h], [src/libtiled/mapwriter.h], [src/libtiled/varianttomapconverter.h], [src/libtiled/maptovariantconverter.h], [src/plugins]

## Extension System

Tiled can be extended through plugins and scripting:

```mermaid
flowchart TD
    subgraph "Extension System"
        ScriptManager["ScriptManager"]
        ScriptModule["ScriptModule"]
        PluginManager["PluginManager"]
        QQmlEngine["QQmlEngine"]
    end

    subgraph "Editable Interfaces"
        EditableObject["EditableObject"]
        EditableAsset["EditableAsset"]
        EditableMap["EditableMap"]
        EditableTileset["EditableTileset"]
        EditableLayer["EditableLayer"]
        EditableTile["EditableTile"]
        EditableMapObject["EditableMapObject"]
    end

    subgraph "File Format System"
        FileFormat["FileFormat"]
        MapFormat["MapFormat"]
        TilesetFormat["TilesetFormat"]
        PluginFileFormat["Plugin-provided Format"]
        ScriptedFormat["Scripted Format"]
    end

    subgraph "Tool System"
        AbstractTool["AbstractTool"]
        ScriptedTool["ScriptedTool"]
    end

    ScriptManager --> ScriptModule
    ScriptManager --> QQmlEngine
    ScriptModule --> EditableAsset
    EditableObject <|-- EditableAsset
    EditableAsset <|-- EditableMap
    EditableAsset <|-- EditableTileset
    EditableObject <|-- EditableLayer
    EditableObject <|-- EditableTile
    EditableObject <|-- EditableMapObject
    
    PluginManager --> FileFormat
    FileFormat <|-- MapFormat
    FileFormat <|-- TilesetFormat
    MapFormat <|-- PluginFileFormat
    MapFormat <|-- ScriptedFormat
    
    AbstractTool <|-- ScriptedTool
    ScriptManager --> ScriptedTool
```

Key extension capabilities:
- JavaScript scripting API for automation and custom tools
- Plugin system for file formats and tools
- Python plugin support for additional extensions

Sources: [src/tiled/scriptmanager.cpp], [src/tiled/pluginmanager.cpp], [src/tiled/editableasset.h], [src/tiled/scriptedtool.h]

## Feature Highlights

### Terrain System

The Terrain system enables automatic tile transitions:
- Terrain Sets define patterns for transitions between terrain types
- TerrainBrush selects appropriate transition tiles automatically
- Supports corner, edge, and mixed transition types
- Terrain Fill Mode for random terrain-aware filling

Sources: [docs/manual/terrain.rst], [src/tiled/terrainbrush.cpp]

### Automapping

Automapping applies rules to automate tile placement:
- Rule maps define input patterns and output results
- Rules can be applied manually or while drawing
- Supports complex pattern matching with options for probability and overrides

Sources: [src/tiled/automapper.cpp], [src/tiled/automappingmanager.cpp]

### Project and World Support

Projects organize related resources:
- Project files track maps, tilesets, and settings
- World files define spatial relationships between maps
- Support for custom properties at the project level

Sources: [src/tiled/projectmanager.cpp], [src/tiled/worldmanager.cpp]

### Custom Properties

The custom property system allows for extended metadata:
- Properties can be attached to maps, layers, objects, and tiles
- Supports various data types (string, number, bool, color, file, object, class)
- Custom classes can define templates for property collections

Sources: [src/libtiled/properties.h], [src/tiled/propertytypeseditor.cpp]

## Building and Distribution

Tiled is built with:
- Qt framework (version 5.15.2+ required)
- C++17
- Qbs build system

Available on:
- Windows (installer, portable)
- macOS (Universal Binary)
- Linux (AppImage, Flatpak, snap, distribution packages)

Sources: [tiled.qbs], [README.md], [.github/workflows/macos-latest.yml], [.github/workflows/ubuntu.yml]

## Version Information

Current version is 1.11.2 (as of January 2025). Tiled follows semantic versioning with regular feature and bug fix releases.

Sources: [tiled.qbs:9-10], [docs/conf.py:69-72], [src/tiled/aboutdialog.cpp:47-54]

---

# Page: Core Architecture

# Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qbs/imports/TiledPlugin.qbs
- qbs/imports/TiledQtGuiApplication.qbs
- qbs/imports/TiledTest.qbs
- src/karchive/karchive.qbs
- src/libtiled/compression.cpp
- src/libtiled/compression.h
- src/libtiled/libtiled.qbs
- src/libtiledquick/libtiledquick.qbs
- src/plugins/rpmap/rpmap.qbs
- src/qtsingleapplication/qtsingleapplication.qbs
- src/tiled/documentmanager.cpp
- src/tiled/documentmanager.h
- src/tiled/layerdock.cpp
- src/tiled/layerdock.h
- src/tiled/layermodel.cpp
- src/tiled/layermodel.h
- src/tiled/mainwindow.cpp
- src/tiled/mainwindow.h
- src/tiled/mainwindow.ui
- src/tiled/mapdocument.cpp
- src/tiled/mapdocument.h
- src/tiled/mapdocumentactionhandler.cpp
- src/tiled/mapdocumentactionhandler.h
- src/tiled/preferences.cpp
- src/tiled/preferences.h
- src/tiled/preferencesdialog.cpp
- src/tiled/preferencesdialog.h
- src/tiled/preferencesdialog.ui
- src/tiledquick/tiledquick.qbs
- src/tiledquickplugin/tiledquickplugin.qbs

</details>



This document describes the high-level architecture of the Tiled Map Editor. It covers the main components that make up the application's core, how they interact with each other, and their responsibilities within the system. For information about specific editor features such as the rendering system, see [Rendering System](#5), or for the tool system, see [Tool System](#6).

## Core Components Overview

The Tiled Map Editor is built around a document-based architecture, where maps and tilesets are represented as documents managed by a central document manager. The application provides specialized editors for each document type, coordinated by a main window.

```mermaid
graph TD
    subgraph "Application Layer"
        MainWindow["MainWindow"]
        DocumentManager["DocumentManager"]
    end

    subgraph "Document Layer"
        Document["Document (Abstract Base)"]
        MapDocument["MapDocument"]
        TilesetDocument["TilesetDocument"]
    end

    subgraph "Editor Layer"
        Editor["Editor (Abstract Base)"]
        MapEditor["MapEditor"]
        TilesetEditor["TilesetEditor"]
    end

    subgraph "View Layer"
        MapView["MapView"]
        TilesetView["TilesetView"]
        Docks["Docks (Properties, Layers, etc.)"]
    end

    subgraph "Model Layer"
        LayerModel["LayerModel"]
        MapObjectModel["MapObjectModel"]
        TilesetModel["TilesetModel"]
    end

    MainWindow --> DocumentManager
    MainWindow --> MapEditor
    MainWindow --> TilesetEditor
    
    DocumentManager --> Document
    Document <|-- MapDocument
    Document <|-- TilesetDocument
    
    Editor <|-- MapEditor
    Editor <|-- TilesetEditor
    
    MapEditor --> MapView
    TilesetEditor --> TilesetView
    
    MapDocument --> LayerModel
    MapDocument --> MapObjectModel
    TilesetDocument --> TilesetModel
```

Sources:
- src/tiled/mainwindow.cpp:222-305
- src/tiled/documentmanager.cpp:85-128
- src/tiled/mapeditor.cpp:138-160
- src/tiled/tileseteditor.cpp:131-155

## Document System

The document system is the foundation of Tiled's architecture. It provides a consistent interface for working with different types of assets (maps and tilesets).

### Document Base Class

The `Document` class is an abstract base class that encapsulates common functionality for all document types:

- File management (path, format, last saved time)
- Undo/redo stack management
- Modified state tracking
- Property handling
- Current object tracking

```mermaid
classDiagram
    class Document {
        +DocumentType type
        +QString fileName
        +QUndoStack* undoStack
        +bool isModified
        +bool isReadOnly
        +Object* currentObject
        +save(fileName, error) bool
        +setFileName(fileName) void
        +setCurrentObject(object) void
        +checkIssues() void
        +createEditable() EditableAsset*
    }
    Document <|-- MapDocument
    Document <|-- TilesetDocument
    Document <|-- WorldDocument
    Document <|-- ProjectDocument

    class MapDocument {
        +std::unique_ptr<Map> map
        +LayerModel* layerModel
        +MapObjectModel* mapObjectModel
        +MapRenderer* renderer
        +Layer* currentLayer
        +resizeMap(size, offset) void
        +addLayer(layerType) Layer*
        +removeLayers(layers) void
        +setSelectedArea(area) void
        +setSelectedObjects(objects) void
    }

    class TilesetDocument {
        +SharedTileset tileset
        +TilesetWangSetModel* wangSetModel
        +QList<MapDocument*> mapDocuments
        +bool isEmbedded
        +addWangSet(wangSet) void
        +removeWangSet(wangSet) void
        +setTileImage(tile, image) void
        +setWangSetImage(wangSet, image) void
    }
```

Sources:
- src/tiled/document.h:47-180
- src/tiled/document.cpp:38-83

### MapDocument

The `MapDocument` class represents a map being edited in Tiled. It encapsulates:

- The map data structure
- Layer management
- Object selection
- Tileset management
- Region editing
- Map rendering

`MapDocument` serves as the model in the Model-View-Controller pattern for map editing. It provides interfaces to modify the map and emits signals when changes occur.

Sources:
- src/tiled/mapdocument.h:70-421
- src/tiled/mapdocument.cpp:91-130

### TilesetDocument

The `TilesetDocument` class represents a tileset being edited. Key responsibilities include:

- Managing the tileset data structure
- Tracking which maps use the tileset
- Wang set management
- Tile image management
- Tile collision editing

A special characteristic of `TilesetDocument` is that it can be "embedded" within a `MapDocument` or standalone. Embedded tilesets are saved as part of the map, while standalone tilesets are saved as separate files.

Sources:
- src/tiled/tilesetdocument.h:44-151
- src/tiled/tilesetdocument.cpp:62-102

## Document Management

The `DocumentManager` class serves as the central hub for document coordination within Tiled. It handles document lifecycle, document switching, and provides access to the current document.

```mermaid
sequenceDiagram
    participant MainWindow
    participant DocumentManager
    participant Document
    participant Editor

    MainWindow->>DocumentManager: openFile(fileName)
    DocumentManager->>DocumentManager: loadDocument(fileName)
    DocumentManager->>Document: create
    Document-->>DocumentManager: return document
    DocumentManager->>DocumentManager: addDocument(document)
    DocumentManager->>Editor: addDocument(document)
    DocumentManager->>DocumentManager: switchToDocument(document)
    DocumentManager->>Editor: setCurrentDocument(document)
    DocumentManager-->>MainWindow: document opened
```

Key responsibilities of the `DocumentManager` include:

- Loading and saving documents
- Managing the list of open documents
- Tracking the current document
- Switching between documents
- Coordinating with editors to display documents
- Managing the UI components for document display
- File system watching for external changes

Sources:
- src/tiled/documentmanager.h:61-289
- src/tiled/documentmanager.cpp:85-137
- src/tiled/documentmanager.cpp:543-599

## Editor System

Editors in Tiled handle the user interface for editing specific document types. The editor system consists of an abstract base class and specialized implementations for different document types.

### Editor Base Class

The `Editor` abstract base class defines the common interface for all editors:

- Document management
- UI components provision
- Standard action handling
- Layout management

### MapEditor

The `MapEditor` provides the interface for editing map documents. It manages:

- The map view and scene
- Editing tools
- Layer selection
- Tileset selection
- Map-specific docks (layers, objects, tilesets, etc.)
- Zooming functionality

```mermaid
graph TD
    subgraph "MapEditor Components"
        MapEditor["MapEditor"]
        ToolManager["ToolManager"]
        LayerDock["LayerDock"]
        TilesetDock["TilesetDock"]
        ObjectsDock["ObjectsDock"]
        PropertiesDock["PropertiesDock"]
        MapView["MapView"]
        MapScene["MapScene"]
    end

    subgraph "Tools"
        StampBrush["StampBrush"]
        WangBrush["WangBrush"]
        BucketFillTool["BucketFillTool"]
        Eraser["Eraser"]
        ObjectSelectionTool["ObjectSelectionTool"]
        EditPolygonTool["EditPolygonTool"]
    end

    MapEditor --> ToolManager
    MapEditor --> LayerDock
    MapEditor --> TilesetDock
    MapEditor --> ObjectsDock
    MapEditor --> PropertiesDock
    MapEditor --> MapView
    
    MapView --> MapScene
    
    ToolManager --> StampBrush
    ToolManager --> WangBrush
    ToolManager --> BucketFillTool
    ToolManager --> Eraser
    ToolManager --> ObjectSelectionTool
    ToolManager --> EditPolygonTool
```

Sources:
- src/tiled/mapeditor.h:71-226
- src/tiled/mapeditor.cpp:138-228
- src/tiled/mapeditor.cpp:329-405

### TilesetEditor

The `TilesetEditor` provides the interface for editing tileset documents. It manages:

- The tileset view
- Tile selection
- Tile editing tools
- Tile animation editing
- Tile collision editing
- Wang set editing

Sources:
- src/tiled/tileseteditor.h:55-170
- src/tiled/tileseteditor.cpp:131-196

## Main Window

The `MainWindow` class serves as the primary container for the application's UI. It coordinates between the document manager and the editors, manages the main menu and toolbar, and handles global actions.

```mermaid
graph TD
    subgraph "MainWindow Components"
        MainWindow["MainWindow"]
        MenuBar["Menu Bar"]
        ToolBars["Tool Bars"]
        CentralWidget["Central Widget"]
        StatusBar["Status Bar"]
        DocManager["DocumentManager"]
    end

    subgraph "Document Management"
        DocManager --> MapEditor["MapEditor"]
        DocManager --> TilesetEditor["TilesetEditor"]
        DocManager --> TabBar["TabBar"]
        DocManager --> UndoGroup["QUndoGroup"]
    end

    subgraph "Docks"
        LayerDock["LayerDock"]
        TilesetDock["TilesetDock"]
        ObjectsDock["ObjectsDock"]
        PropertiesDock["PropertiesDock"]
        TemplatesDock["TemplatesDock"]
        MiniMapDock["MiniMapDock"]
        WangDock["WangDock"]
        UndoDock["UndoDock"]
        ConsoleDock["ConsoleDock"]
        IssuesDock["IssuesDock"]
        ProjectDock["ProjectDock"]
    end

    MainWindow --> MenuBar
    MainWindow --> ToolBars
    MainWindow --> CentralWidget
    MainWindow --> StatusBar
    MainWindow --> DocManager
    
    MainWindow --> LayerDock
    MainWindow --> TilesetDock
    MainWindow --> ObjectsDock
    MainWindow --> PropertiesDock
    MainWindow --> TemplatesDock
    MainWindow --> MiniMapDock
    MainWindow --> WangDock
    MainWindow --> UndoDock
    MainWindow --> ConsoleDock
    MainWindow --> IssuesDock
    MainWindow --> ProjectDock
    
    CentralWidget --> DocManager
```

Key responsibilities of the `MainWindow` include:

- Setting up the document manager
- Creating and managing editors
- Building the menu structure
- Managing dockable widgets
- Handling global application actions (open, save, quit, etc.)
- Coordinating the undo system
- Managing application preferences
- Handling drag and drop operations

Sources:
- src/tiled/mainwindow.h:76-285
- src/tiled/mainwindow.cpp:222-477
- src/tiled/mainwindow.ui:4-586

## Action Handling

Tiled uses a system of action handlers to manage the various commands that can be executed on documents. The primary action handler for map documents is the `MapDocumentActionHandler`.

### MapDocumentActionHandler

The `MapDocumentActionHandler` manages actions related to map documents, including:

- Layer operations (add, remove, move, merge)
- Selection operations (select all, invert, none)
- Clipboard operations (cut, copy, paste)
- Map operations (resize, offset, properties)
- Object operations (add, remove, move)

This class follows the Singleton pattern and provides a global point of access to map document actions.

```mermaid
classDiagram
    class MapDocumentActionHandler {
        -static MapDocumentActionHandler* mInstance
        -MapDocument* mMapDocument
        -QAction* mActionSelectAll
        -QAction* mActionSelectNone
        -QAction* mActionAddTileLayer
        -QAction* mActionAddObjectGroup
        -QAction* mActionDuplicateLayers
        -QAction* mActionRemoveLayers
        +static instance() MapDocumentActionHandler*
        +setMapDocument(mapDocument) void
        +createNewLayerMenu() QMenu*
        +selectAll() void
        +selectNone() void
        +addTileLayer() void
        +addObjectGroup() void
        +duplicateLayers() void
        +removeLayers() void
    }
```

Sources:
- src/tiled/mapdocumentactionhandler.h:41-151
- src/tiled/mapdocumentactionhandler.cpp:59-173

## Model-View Architecture

Tiled heavily utilizes the Model-View architecture pattern from Qt for representing and interacting with document data.

### Layer Model

The `LayerModel` provides a model representation of the layers in a map for display in the layer dock. It allows:

- Viewing the layer hierarchy
- Selecting layers
- Changing layer visibility
- Changing layer lock state
- Reordering layers through drag and drop

```mermaid
graph TD
    subgraph "Layer System"
        LayerModel["LayerModel"]
        LayerView["LayerView"]
        LayerDock["LayerDock"]
        Map["Map"]
        Layer["Layer"]
        TileLayer["TileLayer"]
        ObjectGroup["ObjectGroup"]
        ImageLayer["ImageLayer"]
        GroupLayer["GroupLayer"]
    end

    LayerDock --> LayerView
    LayerView --> LayerModel
    LayerModel --> Map
    Map --> Layer
    Layer <|-- TileLayer
    Layer <|-- ObjectGroup
    Layer <|-- ImageLayer
    Layer <|-- GroupLayer
```

Sources:
- src/tiled/layermodel.cpp:39-47
- src/tiled/layerdock.cpp:52-95

## Dock Widgets

Tiled uses a system of dock widgets for various editor panels:

| Dock Widget | Purpose |
|-------------|---------|
| LayerDock | Displays and manages layers |
| PropertiesDock | Edits properties of selected objects |
| TilesetDock | Displays and selects tiles from tilesets |
| ObjectsDock | Displays and selects objects |
| TemplatesDock | Manages object templates |
| WangDock | Edits wang sets (terrain/corner sets) |
| MiniMapDock | Shows an overview of the map |
| UndoDock | Shows undo/redo history |
| ConsoleDock | Displays script console output |
| IssuesDock | Shows warnings and errors |
| ProjectDock | Displays project files |
| TileCollisionDock | Edits tile collision shapes |

These docks are created and managed by their respective editors and connected to the main window.

Sources:
- src/tiled/mainwindow.cpp:385-391
- src/tiled/mapeditor.cpp:229-250
- src/tiled/tileseteditor.cpp:142-146

## Summary

The core architecture of Tiled is built around a document-editor pattern where:

1. Documents (`MapDocument`, `TilesetDocument`) represent the data model
2. Editors (`MapEditor`, `TilesetEditor`) provide the UI for editing documents
3. The `DocumentManager` coordinates between documents and editors
4. The `MainWindow` serves as the container for the entire application
5. Specialized models (e.g., `LayerModel`, `MapObjectModel`) provide interfaces for viewing and modifying specific aspects of documents
6. Dock widgets provide specialized editing interfaces for different document components

This architecture provides a clean separation of concerns, enabling the addition of new document types, tools, and UI components without requiring major changes to the core system.

---

# Page: Main Window and Document Management

# Main Window and Document Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/documentmanager.cpp
- src/tiled/documentmanager.h
- src/tiled/mainwindow.cpp
- src/tiled/mainwindow.h
- src/tiled/mainwindow.ui
- src/tiled/preferences.cpp
- src/tiled/preferences.h
- src/tiled/preferencesdialog.cpp
- src/tiled/preferencesdialog.h
- src/tiled/preferencesdialog.ui

</details>



This page covers the top-level application shell (`MainWindow`) and the document lifecycle management system (`DocumentManager`). It explains how documents are opened, saved, closed, and switched between, how editors are registered per document type, and how UI actions are wired to document operations.

For information about the map editing canvas itself, see [Map Editing Interface](#3.1). For the `MapDocument` data model and its undo stack, see [Map Document System](#2.2). For application preferences, see [Preferences System](#3.4).

---

## Overview

The application shell consists of two cooperating singletons:

| Class | File | Role |
|---|---|---|
| `MainWindow` | `src/tiled/mainwindow.h` | Top-level `QMainWindow`; owns menus, toolbars, dock widgets, and action wiring |
| `DocumentManager` | `src/tiled/documentmanager.h` | Controls open documents; owns the tab bar, editor stack, and undo group |

`MainWindow` creates `DocumentManager` during construction and installs `DocumentManager::widget()` as the central widget. All document-facing UI state lives inside `DocumentManager`; `MainWindow` handles menu-level concerns.

**MainWindow/DocumentManager structural overview**

```mermaid
graph TD
    MW["MainWindow\n(QMainWindow)"]
    DM["DocumentManager\n(singleton)"]
    ME["MapEditor\n(Editor)"]
    TE["TilesetEditor\n(Editor)"]
    TB["mTabBar\n(TabBar / QTabBar)"]
    ES["mEditorStack\n(QStackedLayout)"]
    UG["mUndoGroup\n(QUndoGroup)"]
    FSW["mFileSystemWatcher\n(FileSystemWatcher)"]
    BLW["mBrokenLinksWidget"]
    FCW["mFileChangedWarning"]
    PD["ProjectDock"]
    CD["ConsoleDock"]
    ID["IssuesDock"]

    MW -->|"setCentralWidget"| DM
    MW -->|"owns"| ME
    MW -->|"owns"| TE
    MW -->|"setEditor(MapDocumentType)"| DM
    MW -->|"setEditor(TilesetDocumentType)"| DM
    MW -->|"owns"| PD
    MW -->|"owns"| CD
    MW -->|"owns"| ID

    DM --> TB
    DM --> ES
    DM --> UG
    DM --> FSW
    DM --> BLW
    DM --> FCW
    ES -->|"widget per type"| ME
    ES -->|"widget per type"| TE
```

Sources: [src/tiled/mainwindow.cpp:223-405](), [src/tiled/documentmanager.cpp:85-288](), [src/tiled/documentmanager.h:61-255]()

---

## MainWindow

### Construction and Initialization

`MainWindow` is constructed once; a static pointer `mInstance` provides global access via `MainWindow::instance()`.

Construction order matters:

1. `Ui::MainWindow` is set up via `mUi->setupUi(this)`.
2. All menus and actions are registered with `ActionManager` (e.g. `ActionManager::registerMenu`, `ActionManager::registerAction`).
3. `DocumentManager` is constructed — it uses some actions already registered above (specifically `NoEditorWidget`).
4. `MapEditor` and `TilesetEditor` are created and registered with `DocumentManager` via `setEditor()`.
5. `DocumentManager::widget()` becomes the central widget.
6. Dock widgets (`ProjectDock`, `ConsoleDock`, `IssuesDock`) are added.
7. Signals from `DocumentManager` are connected to `MainWindow` slots.

[src/tiled/mainwindow.cpp:223-405]()

### Action Registration

Every menu item and action is registered with `ActionManager` using a string identifier:

```
ActionManager::registerAction(mUi->actionSave, "Save");
ActionManager::registerMenu(mUi->menuFile, "File");
```

This allows scripts and plugins to look up actions by name (see [Scripting API](#7.1)). Keyboard shortcuts are assigned after registration. The undo and redo actions are generated from `DocumentManager::undoGroup()` and then also registered:

```
QUndoGroup *undoGroup = mDocumentManager->undoGroup();
QAction *undoAction = undoGroup->createUndoAction(this, tr("Undo"));
ActionManager::registerAction(undoAction, "Undo");
```

[src/tiled/mainwindow.cpp:249-382]()

### Window State Persistence

Window geometry and dock/toolbar layout are persisted using `Preferences`:

| Key | Setting path |
|---|---|
| `mainwindow/geometry` | Window size and position |
| `mainwindow/state` | Dock and toolbar arrangement |
| `mainwindow/locked` | Whether layout is locked |

`readSettings()` / `writeSettings()` handle restore and save respectively.

[src/tiled/mainwindow.cpp:111-115]()

### Document-Level File Operations

`MainWindow` handles user-facing file commands. Each method delegates to `DocumentManager`:

| `MainWindow` method | Action triggered | DocumentManager call |
|---|---|---|
| `openFile(fileName)` | Open dialog / drag-drop | `loadDocument()` + `addDocument()` |
| `saveFile()` | `actionSave` | `saveDocument(document)` |
| `saveFileAs()` | `actionSaveAs` | `saveDocumentAs(document)` |
| `closeFile()` | `actionClose` | emits `documentCloseRequested` |
| `closeAllFiles()` | `actionCloseAll` | `closeAllDocuments()` after `confirmAllSave()` |
| `reload()` | `actionReload` | `reloadCurrentDocument()` |
| `export_()` | `actionExport` | per-document export logic |

Before closing, `confirmSave()` checks for unsaved changes and prompts the user.

[src/tiled/mainwindow.cpp:537-545]()

---

## DocumentManager

### Singleton Access

`DocumentManager` has a private constructor; `MainWindow` is a `friend` and creates it. Global access is via `DocumentManager::instance()`.

[src/tiled/documentmanager.cpp:74-83]()

### Internal Layout Widget

`DocumentManager::widget()` returns a `QWidget` that contains:

- `mTabBar` — a `TabBar` (subclass of `QTabBar`) for switching documents
- `mFileChangedWarning` — a banner shown when the file on disk has changed
- `mBrokenLinksWidget` — a banner shown when tileset links are broken
- `mEditorStack` — a `QStackedLayout` whose pages are the editor widgets

**DocumentManager widget layout**

```mermaid
graph TD
    W["mWidget\n(QWidget)"]
    TB["mTabBar\n(TabBar)"]
    FCW["mFileChangedWarning\n(FileChangedWarning)"]
    BLW["mBrokenLinksWidget\n(BrokenLinksWidget)"]
    ES["mEditorStack\n(QStackedLayout)"]
    NEW["mNoEditorWidget\n(NoEditorWidget)"]
    MEW["MapEditor::editorWidget()"]
    TEW["TilesetEditor::editorWidget()"]

    W --> TB
    W --> FCW
    W --> BLW
    W --> ES
    ES --> NEW
    ES --> MEW
    ES --> TEW
```

Sources: [src/tiled/documentmanager.cpp:122-131]()

### Editor Registration

Editors are registered by document type:

```cpp
void DocumentManager::setEditor(Document::DocumentType documentType, Editor *editor)
```

The editor's widget is added to `mEditorStack`, and the type-to-editor mapping is stored in `mEditorForType`. When the current document changes, `currentIndexChanged()` switches both the active tab and the visible editor widget.

[src/tiled/documentmanager.cpp:309-317](), [src/tiled/documentmanager.h:246]()

### Document Lifecycle

**Document open/add flow**

```mermaid
sequenceDiagram
    participant MW as "MainWindow"
    participant DM as "DocumentManager"
    participant E as "Editor (MapEditor/TilesetEditor)"
    participant PM as "PluginManager"

    MW->>DM: "loadDocument(fileName)"
    DM->>PM: "find FileFormat for fileName"
    PM-->>DM: "MapFormat or TilesetFormat"
    DM->>DM: "MapDocument::load() or TilesetDocument::load()"
    DM-->>MW: "DocumentPtr"
    MW->>DM: "addDocument(documentPtr)"
    DM->>DM: "insertDocument(index, document)"
    DM->>DM: "mUndoGroup->addStack(document->undoStack())"
    DM->>E: "editor->addDocument(document)"
    DM->>DM: "mTabBar->insertTab(index)"
    DM->>DM: "switchToDocument(index)"
    DM-->>MW: "documentOpened signal"
```

Sources: [src/tiled/documentmanager.cpp:543-598](), [src/tiled/documentmanager.cpp:633-668]()

**Document close flow**

`closeDocumentAt(index)`:
1. Emits `documentAboutToClose`.
2. Removes from `mDocuments` and `mTabBar`.
3. Calls `editor->removeDocument()` for the appropriate editor.
4. For `MapDocument`: removes associated `TilesetDocument` references.
5. For `TilesetDocument`: removes from `TilesetDocumentsModel` if no map references remain.
6. Adds the file path to recent files via `Preferences::addRecentFile()`.

[src/tiled/documentmanager.cpp:862-888]()

### Document Switching

Three `switchToDocument` overloads exist:

| Signature | Behavior |
|---|---|
| `switchToDocument(int index)` | Sets tab bar index directly |
| `switchToDocument(const QString &fileName)` | Finds by canonical path, then switches |
| `switchToDocument(Document *document)` | Finds document pointer, then switches |
| `switchToDocument(MapDocument*, QPointF, qreal)` | Opens if not present, then centers view at given scale |

`switchToDocumentAndHandleSimiliarTileset()` additionally attempts to match layers and tilesets by name when switching between maps in a world.

[src/tiled/documentmanager.cpp:413-501]()

### Saving Documents

`saveDocument(Document*, const QString&)` emits `documentAboutToBeSaved`, calls `document->save()`, then emits `documentSaved`.

`saveDocumentAs(Document*)` prompts the user for a file path using format-specific filter helpers (`FormatHelper<MapFormat>` or `FormatHelper<TilesetFormat>`), assigns the chosen format to the document, then calls `saveDocument()`.

[src/tiled/documentmanager.cpp:676-795]()

### Undo Group

`DocumentManager` owns a single `QUndoGroup`. Each document's `QUndoStack` is added when the document is inserted and becomes active when the document tab is selected. The main window's Undo/Redo actions are created from this group:

```cpp
QUndoGroup *undoGroup = mDocumentManager->undoGroup();
QAction *undoAction = undoGroup->createUndoAction(this, tr("Undo"));
QAction *redoAction = undoGroup->createRedoAction(this, tr("Redo"));
```

[src/tiled/mainwindow.cpp:348-353](), [src/tiled/documentmanager.cpp:558]()

### File System Watching

`DocumentManager` uses `FileSystemWatcher` to detect external changes to open files. When a change is detected, `filesChanged()` is called and `mFileChangedWarning` is made visible, offering the user a **Reload** or **Ignore** option.

`reloadDocument(Document*)` re-reads the file from disk using the same format that was originally used to load it, then replaces the in-memory document data while preserving the view state where possible.

[src/tiled/documentmanager.cpp:142-143](), [src/tiled/documentmanager.h:213]()

### Broken Links

`BrokenLinksModel` tracks tileset references that can no longer be resolved on disk. It is refreshed when tilesets change or when template tilesets are replaced. The `BrokenLinksWidget` is shown automatically via a signal connection:

```cpp
connect(mBrokenLinksModel, &BrokenLinksModel::hasBrokenLinksChanged,
        mBrokenLinksWidget, &BrokenLinksWidget::setVisible);
```

[src/tiled/documentmanager.cpp:145-146]()

---

## Document Type and Editor Mapping

```mermaid
graph LR
    MDT["Document::MapDocumentType"]
    TDT["Document::TilesetDocumentType"]
    WDT["Document::WorldDocumentType"]
    PDT["Document::ProjectDocumentType"]

    ME["MapEditor"]
    TE["TilesetEditor"]
    NONE["(no editor registered)"]

    MDT -->|"mEditorForType"| ME
    TDT -->|"mEditorForType"| TE
    WDT --> NONE
    PDT --> NONE

    ME -->|"editorWidget()"| MEW["MapEditor widget\n(MapView + tools)"]
    TE -->|"editorWidget()"| TEW["TilesetEditor widget"]
```

Sources: [src/tiled/mainwindow.cpp:396-403](), [src/tiled/documentmanager.cpp:309-317]()

---

## Signals and Key Connections

**DocumentManager signals consumed by MainWindow**

| Signal | Handler | Effect |
|---|---|---|
| `currentDocumentChanged` | `MainWindow::documentChanged` | Updates window title and enabled actions |
| `currentEditorChanged` | `MainWindow::currentEditorChanged` | Updates status bar widgets for the new editor |
| `documentSaved` | `MainWindow::documentSaved` | Updates recent files, window title |
| `documentCloseRequested` | `MainWindow::closeDocument` | Calls `confirmSave` then `closeDocumentAt` |
| `reloadError` | `MainWindow::reloadError` | Shows error dialog |
| `fileOpenDialogRequested` | `MainWindow::openFileDialog` | Opens `QFileDialog` |

[src/tiled/mainwindow.cpp:800-950]() (approximately, see `MainWindow` constructor connections)

---

## Session Restore

On startup, `MainWindow::initializeSession()` reads the last session state, reopens previously open documents in their previous tab order, and restores the view center and zoom for each map. Loaded worlds are persisted in the session via `SessionOption<QStringList> mLoadedWorlds`.

On shutdown (`closeEvent`), `writeSettings()` and `DocumentManager::updateSession()` persist the current state.

[src/tiled/mainwindow.h:274](), [src/tiled/documentmanager.cpp:151-152]()

---

## Export Flow

`MainWindow` contains distinct export paths:

- `export_()` — repeats the last export using the previously chosen format and filename stored on the document.
- `exportAs()` — delegates to `exportMapAs()` or `exportTilesetAs()` based on the current document type.
- `exportAsImage()` — opens `ExportAsImageDialog` for PNG export of the current map.

The helper template `chooseExportDetails<Format>` (anonymous namespace in `mainwindow.cpp`) handles format selection from a `QFileDialog` and resolves the chosen file extension to a specific `FileFormat` plugin.

[src/tiled/mainwindow.cpp:119-196]()

---

# Page: Map Document System

# Map Document System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/layerdock.cpp
- src/tiled/layerdock.h
- src/tiled/layermodel.cpp
- src/tiled/layermodel.h
- src/tiled/mapdocument.cpp
- src/tiled/mapdocument.h
- src/tiled/mapdocumentactionhandler.cpp
- src/tiled/mapdocumentactionhandler.h

</details>



The Map Document System manages all state for an open map: the map data itself, layer selection, object selection, tile selection, the undo stack, and the Qt models backing the Layers panel. Its four primary classes are `MapDocument`, `MapDocumentActionHandler`, `LayerModel`, and `LayerDock`/`LayerView`.

For information about the underlying map data structures, see page 4.1.

## Overview

`MapDocument` extends the `Document` base class (shared with `TilesetDocument`) and owns the `Map` instance, the `LayerModel`, and the `MapRenderer`. `MapDocumentActionHandler` is a singleton that owns all `QAction` objects for layer and object operations and updates their enabled state whenever the document changes. `LayerModel` is a `QAbstractItemModel` wrapping the layer tree. `LayerDock` is the dockable panel that hosts `LayerView`, the tree view backed by `LayerModel`.

**Component overview**

```mermaid
classDiagram
    class Document {
        +fileName: QString
        +undoStack(): QUndoStack*
        +isModified(): bool
        +save(fileName): bool
        +changed signal
    }
    class MapDocument {
        +map(): Map*
        +currentLayer(): Layer*
        +selectedLayers(): QList~Layer*~
        +selectedArea(): QRegion
        +selectedObjects(): QList~MapObject*~
        +layerModel(): LayerModel*
        +mapObjectModel(): MapObjectModel*
        +renderer(): MapRenderer*
        +addLayer(layerType)
        +removeLayers(layers)
        +resizeMap(size, offset, removeObjects)
        +paintTileLayers(map, mergeable)
    }
    class LayerModel {
        +insertLayer(parent, index, layer)
        +takeLayerAt(parent, index): Layer*
        +toggleLayers(layers)
        +toggleLockLayers(layers)
        +toLayer(index): Layer*
    }
    class MapDocumentActionHandler {
        +instance(): MapDocumentActionHandler*
        +setMapDocument(doc)
        +actionAddTileLayer(): QAction*
        +actionRemoveLayers(): QAction*
        +actionMoveLayersUp(): QAction*
        +createNewLayerMenu(parent): QMenu*
    }
    class LayerDock {
        +setMapDocument(doc)
    }
    class LayerView {
        +setMapDocument(doc)
        +editLayerModelIndex(index)
    }
    Document <|-- MapDocument
    MapDocument *-- LayerModel
    MapDocument *-- "1" MapObjectModel
    MapDocument *-- "1" MapRenderer
    LayerDock *-- LayerView
    LayerView --> LayerModel : "via ReversingProxyModel"
    MapDocumentActionHandler --> MapDocument : "reads/calls"
```

Sources: [src/tiled/mapdocument.h:70-421](), [src/tiled/mapdocumentactionhandler.h:41-182](), [src/tiled/layermodel.h:40-118](), [src/tiled/layerdock.h:40-113]().

## Document Life Cycle

### Creation

A `MapDocument` is created in two ways:

1. **Loading from file** — via the static factory `MapDocument::load(fileName, format, error)`, which calls `MapFormat::read` and wraps the result.
2. **New map** — directly constructing `MapDocument(std::unique_ptr<Map>)`.

The constructor initialises the `LayerModel`, `MapObjectModel`, and `MapRenderer`, and sets the first layer as the current layer [src/tiled/mapdocument.cpp:95-135]().

### Loading and Saving

**Document load/save flow**

```mermaid
flowchart LR
    subgraph "Loading"
        A["MapDocument::load()"] --> B["MapFormat::read()"]
        B --> C["unique_ptr~Map~"]
        C --> D["MapDocument ctor"]
        D --> E["MapDocumentPtr"]
    end
    subgraph "Saving"
        F["MapDocument::save()"] --> G["MapFormat::write()"]
        G --> H["undoStack setClean()"]
        H --> I["saved() signal"]
    end
```

The reader and writer formats are stored as short-name strings (not pointers) so they survive plugin reloads. `readerFormat()` and `writerFormat()` resolve them at call time via `findFileFormat` [src/tiled/mapdocument.cpp:242-261]().

### Reloading

`MapDocument::reload()` reads the file again, then pushes a `ReloadMap` command onto the undo stack that calls `swapMap()` on both redo and undo. After the swap, the stack is marked clean and `mLastSaved` is updated [src/tiled/mapdocument.cpp:76-92](), [src/tiled/mapdocument.cpp:189-218]().

Sources: [src/tiled/mapdocument.cpp:95-240](), [src/tiled/mapdocument.h:93-120]().

## Map Editing Operations

### Layer Management

Every layer mutation is pushed onto the `QUndoStack` as a command. The table below maps each `MapDocument` method to the undo command(s) it creates:

| `MapDocument` method | Primary undo command(s) |
|---|---|
| `addLayer(layerType)` | `AddLayer` |
| `removeLayers(layers)` | `RemoveLayer` |
| `moveLayersUp(layers)` | `MoveLayer` |
| `moveLayersDown(layers)` | `MoveLayer` |
| `duplicateLayers(layers)` | `AddLayer` (per duplicate) |
| `mergeLayersDown(layers)` | `AddLayer` + `RemoveLayer` × 2 |
| `groupLayers(layers)` | `AddLayer` + `ReparentLayers` |
| `ungroupLayers(layers)` | `ReparentLayers` + optional `RemoveLayer` |
| `resizeMap(size, offset, remove)` | `ResizeTileLayer`, `ResizeMap`, `RemoveMapObjects`, `TransformMapObjects`, `ChangeSelectedArea` |
| `offsetMap(layers, offset, ...)` | `OffsetLayer` (per layer) |

After `addLayer()`, `editLayerNameRequested()` is emitted so the UI can immediately enter inline rename mode [src/tiled/mapdocument.cpp:568-598]().

**Layer operation flow**

```mermaid
flowchart LR
    ActionHandler["MapDocumentActionHandler\n(e.g. addTileLayer())"] --> MapDocMethod["MapDocument::addLayer()"]
    MapDocMethod --> CmdCreate["new AddLayer(...)"]
    CmdCreate --> UndoStack["QUndoStack::push()"]
    UndoStack --> CmdRedo["AddLayer::redo()"]
    CmdRedo --> LayerModel["LayerModel::insertLayer()"]
    LayerModel --> MapData["Map layer tree updated"]
    LayerModel --> Signal["layerAdded signal"]
    Signal --> MapDocument2["MapDocument::onLayerAdded()"]
    MapDocument2 --> UISignal["layerAdded / currentLayerChanged signals"]
```

Sources: [src/tiled/mapdocument.cpp:568-795](), [src/tiled/mapdocumentactionhandler.cpp:606-628]().

### Selection State

`MapDocument` tracks four independent selection concepts:

| Field | Type | Setter |
|---|---|---|
| `mCurrentLayer` | `Layer*` | `setCurrentLayer()` / `switchCurrentLayer()` |
| `mSelectedLayers` | `QList<Layer*>` | `setSelectedLayers()` / `switchSelectedLayers()` |
| `mSelectedObjects` | `QList<MapObject*>` | `setSelectedObjects()` |
| `mSelectedArea` | `QRegion` | `setSelectedArea()` — pushes `ChangeSelectedArea` |

`switchCurrentLayer()` and `switchSelectedLayers()` keep both fields consistent: switching the current layer also auto-selects it if not already in the selection [src/tiled/mapdocument.cpp:338-354]().

Sources: [src/tiled/mapdocument.h:130-250](), [src/tiled/mapdocument.cpp:313-354]().

### Tile Painting and Erasing

`paintTileLayers(map, mergeable, missingTilesets, paintedRegions)` matches source layers to target layers by name, creates new layers if needed, and pushes `PaintTileLayer` commands (with optional `AddLayer` and `AddTileset` as child commands). Setting `mergeable = true` allows consecutive paints to be merged into a single undo entry [src/tiled/mapdocument.cpp:1051-1155]().

`eraseTileLayers(region, allLayers, mergeable)` pushes `EraseTiles` commands for each selected tile layer that intersects the region [src/tiled/mapdocument.cpp:1157-1200]().

After painting, `regionEdited(region, layer)` is emitted for each modified tile layer.

Sources: [src/tiled/mapdocument.cpp:1051-1200](), [src/tiled/mapdocument.h:181-187]().

## Map Document and File Formats

`MapDocument` stores reader and writer formats as short-name strings (`mReaderFormat`, `mWriterFormat`). Accessors `readerFormat()` and `writerFormat()` resolve these strings to live `MapFormat*` pointers at call time using `findFileFormat<MapFormat>()`. A separate export format and export file name are stored directly on the `Map` struct (`map()->exportFormat`, `map()->exportFileName`) [src/tiled/mapdocument.cpp:242-283]().

| Accessor | Purpose |
|---|---|
| `readerFormat()` / `setReaderFormat()` | Format used to read the file (e.g. TMX, JSON) |
| `writerFormat()` / `setWriterFormat()` | Format used to save the file |
| `exportFormat()` / `setExportFormat()` | Format for one-off export (may differ from writer) |
| `lastExportFileName()` | File name of the last export |

Sources: [src/tiled/mapdocument.cpp:242-283](), [src/tiled/mapdocument.h:106-116]().

## Undo/Redo System

Every editing operation in `MapDocument` pushes a `QUndoCommand` subclass onto the `QUndoStack` owned by the base `Document` class. Multi-step operations use `beginMacro`/`endMacro` to group them into a single undo entry.

**Undo command routing**

```mermaid
flowchart TD
    UserAction["User input / QAction triggered"] --> Handler["MapDocumentActionHandler slot"]
    Handler --> DocMethod["MapDocument method"]
    DocMethod --> CmdNew["new QUndoCommand subclass"]
    CmdNew --> Push["undoStack()->push(cmd)"]
    Push --> Redo["cmd->redo()"]
    Redo --> ModelMutation["LayerModel / Map mutation"]
    ModelMutation --> Signals["MapDocument signals emitted"]
    Signals --> ViewUpdate["LayerView / MapScene update"]
```

Common undo command classes used by `MapDocument`:

| Command class | File | Operation |
|---|---|---|
| `AddLayer` / `RemoveLayer` | `addremovelayer.h` | Add or remove a layer |
| `MoveLayer` | `movelayer.h` | Move a layer up/down |
| `ReparentLayers` | `reparentlayers.h` | Drag-drop / group layers |
| `PaintTileLayer` | `painttilelayer.h` | Paint tiles |
| `EraseTiles` | `erasetiles.h` | Erase tiles |
| `ResizeMap` / `ResizeTileLayer` | `resizemap.h` / `resizetilelayer.h` | Resize |
| `OffsetLayer` | `offsetlayer.h` | Shift layer contents |
| `SetLayerVisible` | `changelayer.h` | Toggle visibility |
| `SetLayerLocked` | `changelayer.h` | Toggle lock |
| `SetLayerOpacity` | `changelayer.h` | Change opacity |
| `SetLayerName` | `changelayer.h` | Rename a layer |
| `ChangeSelectedArea` | `changeselectedarea.h` | Change tile selection |
| `ReloadMap` | `mapdocument.cpp` | Swap entire map on reload |
| `TransformMapObjects` | `transformmapobjects.h` | Move/rotate objects |
| `RemoveMapObjects` | `addremovemapobject.h` | Remove objects |

The `ReloadMap` command is special: both `redo()` and `undo()` call `MapDocument::swapMap()`, which atomically replaces the map data and resets all models [src/tiled/mapdocument.cpp:76-92]().

Sources: [src/tiled/mapdocument.cpp:76-92](), [src/tiled/mapdocumentactionhandler.cpp:391-480]().

## Document Components and Models

### LayerModel

`LayerModel` is a `QAbstractItemModel` with three columns:

| Column | `Qt::DisplayRole` / `Qt::EditRole` | `Qt::CheckStateRole` | Custom role |
|---|---|---|---|
| 0 | Layer name (editable) | — | — |
| 1 | — | Visibility (checked = visible) | — |
| 2 | — | Lock (checked = locked) | — |
| any | — | — | `OpacityRole` (Qt::UserRole) |

Setting data through the model (name, visibility, lock, opacity) always goes through the `QUndoStack` using `SetLayerName`, `SetLayerVisible`, `SetLayerLocked`, or `SetLayerOpacity` commands [src/tiled/layermodel.cpp:146-199]().

The model supports internal drag-and-drop via the MIME type `LAYERS_MIMETYPE`. Dropping layers pushes a `ReparentLayers` command [src/tiled/layermodel.cpp:282-326]().

`LayerModel` subscribes to `Document::changed` and updates specific cells on `LayerChangeEvent`, and resets on `DocumentAboutToReload` / `DocumentReloaded` [src/tiled/layermodel.cpp:581-613]().

Direct structural mutations (`insertLayer`, `takeLayerAt`, `replaceLayer`, `moveLayer`) are called by undo commands, not by the UI directly. They fire the proper `beginInsertRows`/`endInsertRows` notifications and emit `layerAdded` / `layerRemoved` signals [src/tiled/layermodel.cpp:380-447]().

Sources: [src/tiled/layermodel.h:40-118](), [src/tiled/layermodel.cpp:39-620]().

### MapObjectModel

`MapObjectModel` similarly provides a `QAbstractItemModel` for the Objects panel. `MapDocument` forwards its `rowsInserted`, `rowsRemoved`, and `rowsMoved` signals internally to emit `objectsInserted` and `objectsIndexChanged` [src/tiled/mapdocument.cpp:126-131]().

### MapRenderer

`MapRenderer` is created by `createRenderer()`, which inspects `Map::orientation()` and instantiates the appropriate subclass (`OrthogonalRenderer`, `IsometricRenderer`, `HexagonalRenderer`, etc.). It is recreated whenever the map orientation changes [src/tiled/mapdocument.h:211-217]().

Sources: [src/tiled/mapdocument.h:204-217](), [src/tiled/mapdocument.cpp:95-108]().

## MapDocumentActionHandler

`MapDocumentActionHandler` is a singleton (accessed via `instance()`) that owns every `QAction` related to map and layer editing. It is constructed once in `MapEditor` and remains alive for the application lifetime.

**Responsibilities:**

- Creates and registers all layer/object `QAction`s with `ActionManager` via `ActionManager::registerAction()` [src/tiled/mapdocumentactionhandler.cpp:205-234]().
- Calls `setMapDocument(doc)` when the active document changes. This disconnects the previous document's signals and reconnects to the new one.
- Calls `updateActions()` after any document signal that could affect enabled state (`layerAdded`, `layerRemoved`, `currentLayerChanged`, `selectedLayersChanged`, `selectedAreaChanged`, `selectedObjectsChanged`, and `MapChanged` for the `InfiniteProperty`) [src/tiled/mapdocumentactionhandler.cpp:277-307]().
- Provides `createNewLayerMenu()` and `createGroupLayerMenu()` used by `LayerDock` and other contexts [src/tiled/mapdocumentactionhandler.cpp:313-338]().
- Implements editing slots (`cut`, `copy`, `delete_`, `selectAll`, `selectInverse`, `selectNone`, and all layer/object operations) that delegate directly to the current `MapDocument`.

**Key action groups:**

| Group | Actions |
|---|---|
| Selection | `SelectAll`, `SelectInverse`, `SelectNone`, `CropToSelection`, `Autocrop` |
| Add layer | `AddTileLayer`, `AddObjectLayer`, `AddImageLayer`, `AddGroupLayer`, `LayerViaCopy`, `LayerViaCut` |
| Layer structure | `GroupLayers`, `UngroupLayers`, `DuplicateLayers`, `MergeLayersDown`, `RemoveLayers` |
| Layer order | `MoveLayersUp`, `MoveLayersDown`, `SelectPreviousLayer`, `SelectNextLayer`, `SelectAllLayers` |
| Layer visibility | `ToggleSelectedLayers`, `ToggleLockSelectedLayers`, `ToggleOtherLayers`, `ToggleLockOtherLayers` |
| Objects | `DuplicateObjects`, `RemoveObjects` |

Sources: [src/tiled/mapdocumentactionhandler.h:41-182](), [src/tiled/mapdocumentactionhandler.cpp:59-237]().

## LayerDock and LayerView

### LayerDock

`LayerDock` is a `QDockWidget` (title: "Layers"). Its layout is a `QVBoxLayout` with `LayerView` on top and a `QToolBar` on the bottom. The toolbar buttons are obtained directly from the `MapDocumentActionHandler` singleton:

- New layer dropdown (`createNewLayerMenu`)
- Move Up / Move Down
- Duplicate
- Remove
- Toggle Other Layers / Lock Other Layers
- Highlight Current Layer (from `ActionManager`)

When `editLayerNameRequested()` is emitted by `MapDocument` (after `addLayer()`), `LayerDock::editLayerName()` raises the dock and calls `LayerView::editLayerModelIndex()` to trigger inline editing [src/tiled/layerdock.cpp:139-148]().

Sources: [src/tiled/layerdock.cpp:52-155](), [src/tiled/layerdock.h:40-66]().

### LayerView

`LayerView` is a `QTreeView` that displays layers in reverse order (bottom of stack = top of map) using a `ReversingProxyModel` wrapping `LayerModel`.

**Column delegates:**

| Column | Delegate |
|---|---|
| 0 (name) | `BoldCurrentItemDelegate` — bolds the current layer row |
| 1 (visible) | `IconCheckDelegate(VisibilityIcon)` |
| 2 (locked) | `IconCheckDelegate(LockedIcon)` |

**Synchronisation with `MapDocument`:**

`LayerView` connects to `MapDocument::currentLayerChanged` and `selectedLayersChanged` to keep the view selection in sync with the document, and uses a `mUpdatingViewSelection` guard flag to break the feedback loop when the document itself initiates the change [src/tiled/layerdock.cpp:284-343]().

Conversely, when the user changes the view selection, `selectionChanged()` calls `MapDocument::setSelectedLayers()`, and `currentRowChanged()` calls `MapDocument::setCurrentLayer()` [src/tiled/layerdock.cpp:284-301]().

Group layer expand/collapse state is persisted in `MapDocument::expandedGroupLayers` (a `QSet<int>` of layer IDs) so it survives document reload [src/tiled/layerdock.cpp:254-282]().

**Context menu** (right-click on `LayerView`) is built from `MapDocumentActionHandler` actions and extended via `ActionManager::applyMenuExtensions` [src/tiled/layerdock.cpp:369-410]().

Sources: [src/tiled/layerdock.cpp:185-458](), [src/tiled/layerdock.h:72-113]().

## Events and Notifications

**`MapDocument` signal summary**

```mermaid
graph LR
    MD["MapDocument"]

    MD -->|"currentLayerChanged(Layer*)"| CL["LayerView\nMapDocumentActionHandler"]
    MD -->|"selectedLayersChanged()"| SL["LayerView\nMapDocumentActionHandler"]
    MD -->|"selectedObjectsChanged()"| SO["MapDocumentActionHandler\nObjectsDock"]
    MD -->|"selectedAreaChanged(region, region)"| SA["MapDocumentActionHandler\nMapScene"]
    MD -->|"layerAdded(Layer*)"| LA["MapDocumentActionHandler\nMapScene"]
    MD -->|"layerAboutToBeRemoved(parent, index)"| LBR["MapScene"]
    MD -->|"layerRemoved(Layer*)"| LR["MapDocumentActionHandler\nLayerView"]
    MD -->|"currentLayerChanged(Layer*)"| ELN["LayerDock::editLayerName\n(via editLayerNameRequested)"]
    MD -->|"regionEdited(region, layer)"| RE["AutomappingManager\nMapScene"]
    MD -->|"tilesetAdded/Removed/Replaced"| TS["TilesetDock\nMapScene"]
```

Sources: [src/tiled/mapdocument.h:275-378](), [src/tiled/mapdocument.cpp:113-134]().

## Integration with Other Systems

| System | Integration point |
|---|---|
| **DocumentManager** (page 2.1) | Opens/closes `MapDocument`; sets the active document on `MapDocumentActionHandler` and `LayerDock` |
| **MapEditor / MapScene** (page 3.1) | Connects to `MapDocument` signals to update the canvas; tools call `paintTileLayers`, `setSelectedObjects`, etc. |
| **TilesetDock** (page 3.2) | Subscribes to `tilesetAdded/Removed/Replaced` signals |
| **Property System** (page 2.3) | `MapDocument::currentObjects()` returns selected layers/objects for the properties panel |
| **Tool System** (page 6) | Tools hold a `MapDocument*` and push commands directly onto its undo stack |
| **Scripting API** (page 7.1) | `MapDocument::createEditable()` returns an `EditableMap` wrapping the document |
| **AutomappingManager** (page 6.3) | Subscribes to `regionEdited` to trigger rule application |

Sources: [src/tiled/mapdocument.cpp:298-301](), [src/tiled/mapdocumentactionhandler.cpp:277-307](), [src/tiled/layerdock.cpp:98-123]().

## Implementation Details

### Map Document and External Tilesets

A map document manages references to tilesets. External tilesets are shared among maps and loaded only once:

```cpp
for (const SharedTileset &tileset : map->tilesets()) {
    mGidMapper.insert(firstGid, tileset);
    firstGid += tileset->nextTileId();
}
```

### Document-level Undo Commands

Special commands like `ReloadMap` allow for swapping the entire map data structure while maintaining undo history:

```cpp
class ReloadMap : public QUndoCommand {
public:
    // ...
    void undo() override { mMapDocument->swapMap(mMap); }
    void redo() override { mMapDocument->swapMap(mMap); }
private:
    MapDocument *mMapDocument;
    std::unique_ptr<Map> mMap;
};
```

Sources: [src/tiled/mapdocument.cpp:72-88](). [src/tiled/tilesetdocument.cpp:41-57]().

## Conclusion

The Map Document System forms the central pillar of Tiled's editing capabilities, connecting the data model (`Map`, `Layer`, etc.) with the UI components through a comprehensive API and notification system. It manages document state, editing operations, and undo/redo functionality while providing models for UI representation.

---

# Page: Property System

# Property System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/object.cpp
- src/libtiled/object.h
- src/libtiled/objecttypes.cpp
- src/libtiled/objecttypes.h
- src/libtiled/properties.cpp
- src/libtiled/properties.h
- src/libtiled/propertytype.cpp
- src/libtiled/propertytype.h
- src/tiled/changeproperties.cpp
- src/tiled/changeproperties.h
- src/tiled/editableobject.cpp
- src/tiled/editableobject.h
- src/tiled/propertytypesmodel.cpp
- src/tiled/propertytypesmodel.h
- tests/properties/test_properties.cpp

</details>



The Tiled Property System enables attaching custom properties to any map element — maps, layers, tiles, tilesets, objects, Wang sets, and Wang colors. Properties are stored as named `QVariant` values and can carry type metadata through a `PropertyValue` wrapper. Users can define their own types (enums and classes) at the project level.

For information about editing properties in the UI, see page [3.3]().

## Overview

The property system spans two main libraries:

- **libtiled** — data model: `Object`, `Properties`, `PropertyType`, `PropertyValue`, `ExportContext`
- **tiled** — undo commands for mutations: `SetProperty`, `RemoveProperty`, `ChangeClassName`, etc.

**Property System Architecture:**

```mermaid
flowchart TD
    subgraph "libtiled"
        Object["Object"] -->|"mProperties"| Properties["Properties\n(QVariantMap)"]
        Properties -->|"may hold"| PropertyValue["PropertyValue"]
        PropertyValue -->|"typeId lookup"| PropertyTypes["PropertyTypes"]
        PropertyTypes -->|"contains"| PropertyType["PropertyType"]
        PropertyType --> EnumPT["EnumPropertyType"]
        PropertyType --> ClassPT["ClassPropertyType"]
        ExportContext["ExportContext"] -->|"uses"| PropertyTypes
        ExportContext -->|"converts"| Properties
    end

    subgraph "tiled - undo commands"
        SetProperty["SetProperty"]
        ChangeProperties["ChangeProperties"]
        RemoveProperty["RemoveProperty"]
        RenameProperty["RenameProperty"]
        ChangeClassName["ChangeClassName"]
    end
```

Sources: [src/libtiled/properties.h](), [src/libtiled/propertytype.h](), [src/libtiled/object.h](), [src/tiled/changeproperties.h]()

## Core Property Storage

### Properties Type Alias

`Properties` is a type alias, not a class:

```
using Properties = QVariantMap;
```

Values stored in a `Properties` map can be plain `QVariant`s (for built-in types) or `PropertyValue`-wrapped variants (for user-defined types).

Sources: [src/libtiled/properties.h:168]()

### Object Base Class

Every map element that can carry properties inherits from `Object` in `src/libtiled/object.h`. Key methods:

| Method | Description |
|---|---|
| `property(name)` | Returns the raw stored value |
| `setProperty(name, value)` | Sets a top-level property |
| `setProperty(path, value)` | Sets a nested member via `PropertyPath` |
| `resolvedProperty(name)` | Returns the value, falling back to template/tile/class |
| `resolvedProperties()` | Returns all properties including inherited ones |
| `inheritedProperties()` | Returns only inherited properties (class + template + tile) |
| `propertyTypes()` (static) | Returns the globally registered `PropertyTypes` |
| `setPropertyTypes(SharedPropertyTypes)` (static) | Sets the global type registry |

**Object class hierarchy:**

```mermaid
classDiagram
    class Object {
        +TypeId mTypeId
        +QString mClassName
        +Properties mProperties
        +property(name) QVariant
        +setProperty(name, value)
        +setProperty(path, value) bool
        +resolvedProperty(name) QVariant
        +resolvedProperties() QVariantMap
        +inheritedProperties() QVariantMap
        +propertyTypes() PropertyTypes
        +setPropertyTypes(SharedPropertyTypes)
    }
    class Map
    class Layer
    class Tileset
    class Tile
    class MapObject

    Object <|-- Map
    Object <|-- Layer
    Object <|-- Tileset
    Object <|-- Tile
    Object <|-- MapObject
```

Sources: [src/libtiled/object.h:41-182](), [src/libtiled/object.cpp:63-143]()

### Special Value Wrappers

Three `Q_GADGET` types handle non-trivial built-in property values:

| Class | Key Member | Purpose |
|---|---|---|
| `PropertyValue` | `QVariant value`, `int typeId` | Wraps a value with a reference to its user-defined type by ID |
| `FilePath` | `QUrl url` | Wraps a file URL; converts to/from relative path strings |
| `ObjectRef` | `int id` | Stores a map object ID for object-reference properties |

`PropertyValue::type()` looks up the `PropertyType` by `typeId` from the global `Object::propertyTypes()` registry. `PropertyValue::typeName()` returns the type's name string.

`initializeMetatypes()` registers Qt metatype converters so that `ObjectRef ↔ int` and `FilePath ↔ QString` conversions work transparently.

Sources: [src/libtiled/properties.h:44-95](), [src/libtiled/properties.cpp:368-484]()

### AggregatedProperties

When multiple objects are selected, the UI shows properties that may differ across objects. `AggregatedPropertyData` tracks:

- `mValue` — the first-seen value
- `mPresenceCount` — how many objects have this property
- `mValueConsistent` — whether all objects share the same value

```
using AggregatedProperties = QMap<QString, AggregatedPropertyData>;
```

`aggregateProperties(AggregatedProperties &, const Properties &)` merges one object's properties into the aggregate.

Sources: [src/libtiled/properties.h:132-175](), [src/libtiled/properties.cpp:288-303]()

## Property Types

### Built-in Types

The following primitive types map directly to Qt metatypes. Type name strings are used in serialized formats:

| Tiled Name | Qt Storage | Notes |
|---|---|---|
| `string` | `QString` | |
| `int` | `int` | |
| `float` | `double` | |
| `bool` | `bool` | |
| `color` | `QColor` | Serialized as `#aarrggbb` |
| `file` | `FilePath` | URL stored relative to map path |
| `object` | `ObjectRef` | Stored as integer object ID |
| `class` | `QVariantMap` | Inline class (no named type) |
| `list` | `QVariantList` | Ordered list of typed values |

`typeToName()` and the module-local `nameToType()` in `src/libtiled/properties.cpp` handle the string↔metatype mapping.

Sources: [src/libtiled/properties.cpp:305-350]()

### User-Defined Types: `PropertyType` Hierarchy

Users can define custom types at project level. These are stored in a `PropertyTypes` container (a `QVector<SharedPropertyType>`).

**PropertyType class hierarchy:**

```mermaid
classDiagram
    class PropertyType {
        +Type type
        +int id
        +QString name
        +isClass() bool
        +isEnum() bool
        +wrap(value) QVariant
        +toExportValue(value, context) ExportValue
        +toPropertyValue(value, context) QVariant
        +defaultValue() QVariant
        +toJson(context) QJsonObject
        +createFromJson(json) unique_ptr
    }
    class EnumPropertyType {
        +StorageType storageType
        +QStringList values
        +bool valuesAsFlags
    }
    class ClassPropertyType {
        +QVariantMap members
        +QColor color
        +int usageFlags
        +bool drawFill
        +bool memberValuesResolved
        +isPropertyValueType() bool
        +isClassFor(Object) bool
        +canAddMemberOfType(PropertyType) bool
    }
    PropertyType <|-- EnumPropertyType
    PropertyType <|-- ClassPropertyType
```

Sources: [src/libtiled/propertytype.h:62-177]()

### EnumPropertyType

`EnumPropertyType` represents a user-defined enumeration.

| Field | Type | Description |
|---|---|---|
| `storageType` | `StorageType` | `StringValue` or `IntValue` — whether exported as name string or integer index |
| `values` | `QStringList` | Ordered list of value names |
| `valuesAsFlags` | `bool` | If true, integer value is a bitmask; export is a comma-separated string of flag names |

When `storageType == StringValue` and `valuesAsFlags == true`, the export form is e.g. `"B,C"` and the in-memory form is an `int` bitmask.

Sources: [src/libtiled/propertytype.h:105-129](), [src/libtiled/propertytype.cpp:137-196]()

### ClassPropertyType

`ClassPropertyType` defines a named group of properties. It serves two roles controlled by `usageFlags`:

1. **Property value type** (`usageFlags & PropertyValueType`): Can be used as the value of a custom property on any object.
2. **Object class** (any of `LayerClass`, `MapObjectClass`, `MapClass`, etc.): Provides inherited default properties to objects whose `className` matches.

The `usageFlags` values mirror `Object::TypeId` values exactly:

| `ClassUsageFlag` | Hex | Corresponding `Object::TypeId` |
|---|---|---|
| `PropertyValueType` | `0x001` | — |
| `LayerClass` | `0x002` | `LayerType` |
| `MapObjectClass` | `0x004` | `MapObjectType` |
| `MapClass` | `0x008` | `MapType` |
| `TilesetClass` | `0x010` | `TilesetType` |
| `TileClass` | `0x020` | `TileType` |
| `WangSetClass` | `0x040` | `WangSetType` |
| `WangColorClass` | `0x080` | `WangColorType` |
| `ProjectClass` | `0x100` | `ProjectType` |

The `members` field is a `QVariantMap` where each value is a typed `QVariant` (including `PropertyValue`-wrapped values for members of user-defined types). Circular references between class types are detected and removed during `PropertyTypes::resolveMemberValues()`.

Sources: [src/libtiled/propertytype.h:134-177](), [src/libtiled/propertytype.cpp:239-473]()

### PropertyTypes Container

`PropertyTypes` manages the collection of user-defined types. It is held as a `SharedPropertyTypes` (`QSharedPointer<PropertyTypes>`) statically on `Object`.

Key methods:

| Method | Description |
|---|---|
| `add(SharedPropertyType)` | Adds a type, assigning a unique `id` if not set |
| `findTypeById(id)` | Lookup by numeric ID |
| `findTypeByName(name, usageFlags)` | Lookup by name and usage flag filter |
| `findPropertyValueType(name)` | Finds a type usable as a property value |
| `findClassFor(name, Object)` | Finds a class applicable to the given object's type |
| `loadFromJson(array, path)` | Loads all types from a JSON array; resolves member values |
| `toJson(path)` | Serializes all types to a JSON array |
| `merge(PropertyTypes)` | Merges another type set, updating member type IDs as needed |

Sources: [src/libtiled/propertytype.h:184-279](), [src/libtiled/propertytype.cpp:474-794]()

## ExportContext

`ExportContext` is the bridge between in-memory `Properties` and serialized file representations. It carries:

- A `const PropertyTypes &` — for resolving type names to IDs and vice versa
- A `QString mPath` — base directory for converting `FilePath` URLs to/from relative strings
- A `RecursiveBehavior` setting — controls how nested values are serialized

**`RecursiveBehavior` modes:**

| Mode | Used By | Description |
|---|---|---|
| `ValuesOnly` | Lua, JSON1 | Only raw values written; type info in lists is lost |
| `ListsAsExportValues` | JSON2 | List elements wrapped in `ExportValue` |
| `ExportValuesOnly` | XML (type registry) | Full `ExportValue` stored per member |

**Core conversion methods:**

- `toExportValue(QVariant)` → `ExportValue`: converts an in-memory value to its export representation
- `toPropertyValue(ExportValue)` → `QVariant`: converts a deserialized value back, resolving type names to `PropertyValue` instances

`ExportValue` (in `src/libtiled/propertytype.h`) carries three fields: `value` (raw serializable form), `typeName` (e.g. `"string"`, `"class"`), and `propertyTypeName` (user-defined type name, empty for built-in types).

Sources: [src/libtiled/properties.h:97-130](), [src/libtiled/properties.cpp:383-475](), [src/libtiled/propertytype.h:51-57]()

## Property Paths

`PropertyPath` provides a way to address nested members inside class-typed properties or list elements:

```
using PathElement = std::variant<QString, int>;
using PropertyPath = QVector<PathElement>;
```

- A `QString` element navigates into a `ClassPropertyType` member by name
- An `int` element navigates into a `QVariantList` element by index

`setPropertyMemberValue(Properties &, PropertyPath, QVariant)` applies a value at an arbitrary depth, delegating to `setNestedPropertyValue()` which recursively descends through class values and list elements.

`toPropertyPath(QStringList)` converts a list of name strings to a `PropertyPath`. `pathToString(PropertyPath)` formats it as `"member.nested[0].field"` for display.

Sources: [src/libtiled/properties.h:180-194](), [src/libtiled/properties.cpp:53-195]()

## Property Serialization

Properties are converted to and from JSON using `propertiesToJson()` / `propertiesFromJson()` for property arrays, and `valuesToJson()` / `valuesFromJson()` for value arrays inside lists. Both functions require an `ExportContext`.

**Property JSON round-trip:**

```mermaid
sequenceDiagram
    participant Mem as "Properties (in-memory)"
    participant EC as "ExportContext"
    participant JSON as "JSON Array"

    Mem->>EC: "toExportValue(value)"
    EC->>JSON: "object: {name, value, type, propertytype}"
    JSON->>EC: "toPropertyValue(ExportValue)"
    EC->>Mem: "QVariant with correct metatype / PropertyValue"
```

Each property JSON object has four fields: `name`, `value`, `type` (built-in type name), and `propertytype` (user-defined type name, or empty string).

`PropertyTypes::loadFromJson()` loads the type registry and then calls `resolveMemberValues()` for each class, replacing raw `QVariantMap` representations in `members` with fully typed `QVariant`s. The resolution is done in dependency order and guards against circular references.

Sources: [src/libtiled/properties.cpp:207-286](), [src/libtiled/propertytype.cpp:637-794]()

## Property UI System

The UI for editing properties is primarily provided by the `PropertiesWidget` and `PropertiesView` classes.

### Property Editing Architecture

```mermaid
classDiagram
    class Property {
        +QString name
        +virtual QVariant value()
        +virtual void setValue(QVariant)
        +virtual QWidget* createEditor(QWidget*)
    }
    
    class GroupProperty {
        +QVector<Property*> childProperties
    }
    
    class StringProperty
    class IntProperty
    class FloatProperty
    class BoolProperty
    class ColorProperty
    class FileProperty
    class ObjectRefProperty
    class EnumProperty
    
    Property <|-- GroupProperty
    Property <|-- StringProperty
    Property <|-- IntProperty
    Property <|-- FloatProperty
    Property <|-- BoolProperty
    Property <|-- ColorProperty
    Property <|-- FileProperty
    Property <|-- ObjectRefProperty
    Property <|-- EnumProperty
    
    class PropertiesWidget {
        +GroupProperty* rootProperty
        +PropertiesView* propertiesView
        +Document* document
    }
    
    class CustomProperties {
        +void setDocument(Document*)
        +void refresh()
    }
    
    PropertiesWidget --> Property
    GroupProperty <|-- CustomProperties
```

Each property type has a specialized `Property` subclass that knows how to display and edit values of that type. The `createEditor()` method returns an appropriate widget for editing the property value.

Sources: [src/tiled/propertieswidget.cpp:699-721](), [src/tiled/propertiesview.cpp:47-49]()

### Custom Properties

Custom properties are managed by the `CustomProperties` class, which is a specialized `GroupProperty` that dynamically generates child properties based on the custom properties of the selected object.

```mermaid
flowchart TD
    Document["Document"] --> CurrentObject["Current Object"]
    CurrentObject --> ObjectProperties["Object Properties"]
    ObjectProperties --> CustomProperties["Custom Properties"]
    CustomProperties --> PropertyEditors["Property Type Editors"]
```

The `PropertiesWidget` includes UI controls for adding, removing, and modifying custom properties.

Sources: [src/tiled/propertieswidget.cpp:476-556](), [src/tiled/variantmapproperty.cpp:44-46]()

## Undo Commands

All property mutations go through `QUndoCommand` subclasses defined in `src/tiled/changeproperties.h` / `.cpp`. These are pushed onto the document's undo stack through document methods (`Document::setProperty()`, `Document::removeProperty()`, etc.).

**Undo command hierarchy:**

```mermaid
classDiagram
    class QUndoCommand
    class ChangeClassName {
        -emitChangeEvent()
        +undo()
        +redo()
    }
    class ChangeProperties {
        -mDocument Document
        -mObject Object
        -mNewProperties Properties
        -swapProperties()
        +undo()
        +redo()
        +clone(parent) ChangeProperties
    }
    class SetProperty {
        -mPath PropertyPath
        -mValues QVariantList
        -mPreviousValues QVariantList
        +undo()
        +redo()
        +mergeWith(other) bool
    }
    class RemoveProperty {
        -mName QString
        -mPreviousValues QVector
        +undo()
        +redo()
    }
    class RenameProperty {
        "composite"
    }

    QUndoCommand <|-- ChangeClassName
    QUndoCommand <|-- ChangeProperties
    QUndoCommand <|-- SetProperty
    QUndoCommand <|-- RemoveProperty
    QUndoCommand <|-- RenameProperty
    RenameProperty --> RemoveProperty : "child command"
    RenameProperty --> SetProperty : "child command"
```

| Command | Description |
|---|---|
| `ChangeClassName` | Changes the `className` of one or more objects; emits `ObjectsChangeEvent` to connected map documents |
| `ChangeProperties` | Replaces the entire `Properties` map via swap |
| `SetProperty` | Sets one property (or nested member via `PropertyPath`) on one or more objects; consecutive edits to the same path/objects are merged |
| `RemoveProperty` | Removes a named property from one or more objects |
| `RenameProperty` | Composite: removes the old property name and re-adds with the new name, preserving per-object values |

`SetProperty::mergeWith()` allows rapid editing (e.g. dragging a slider) to collapse into a single undo step. It sets itself obsolete if the new value equals the original.

Sources: [src/tiled/changeproperties.h](), [src/tiled/changeproperties.cpp]()

## Property Inheritance

Properties on a `MapObject` may come from multiple sources. `Object::resolvedProperty()` searches in this order:

1. The object's own `mProperties`
2. If a `MapObject`: its template object's properties
3. If a `MapObject`: its tile's properties
4. The matching `ClassPropertyType`'s `members` (looked up by `className` and `TypeId`)

`Object::inheritedProperties()` returns a merged map of sources 2–4. `Object::resolvedProperties()` merges inherited with the object's own properties (own properties win).

**Property resolution order:**

```mermaid
flowchart TD
    Q["resolvedProperty(name)"] --> OwnCheck{"object has\nproperty?"}
    OwnCheck -->|"yes"| Own["return mProperties value"]
    OwnCheck -->|"no"| TemplateCheck{"is MapObject\nwith template?"}
    TemplateCheck -->|"yes"| Template["check templateObject->property(name)"]
    Template -->|"found"| ReturnTemplate["return template value"]
    Template -->|"not found"| TileCheck{"has tile?"}
    TemplateCheck -->|"no"| TileCheck
    TileCheck -->|"yes"| Tile["check tile->property(name)"]
    Tile -->|"found"| ReturnTile["return tile value"]
    Tile -->|"not found"| ClassCheck["findClassFor(className, object)"]
    TileCheck -->|"no"| ClassCheck
    ClassCheck --> ClassMember["return classType->members.value(name)"]
```

`classType()` on `Object` uses `PropertyTypes::findClassFor()`, which matches both the object's `className()` and its `TypeId` against `ClassPropertyType::usageFlags`.

Sources: [src/libtiled/object.cpp:43-122](), [src/libtiled/object.h:111-134]()

## Conclusion

The Property System in Tiled is a powerful mechanism for extending the data model with custom metadata. It provides a flexible type system, user-friendly editing interface, and robust serialization capabilities. This enables map designers to add game-specific data to their maps, facilitating better integration with game engines and custom tools.

---

# Page: User Interface Components

# User Interface Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/documentmanager.cpp
- src/tiled/documentmanager.h
- src/tiled/listedit.cpp
- src/tiled/listedit.h
- src/tiled/mainwindow.cpp
- src/tiled/mainwindow.h
- src/tiled/mainwindow.ui
- src/tiled/mapeditor.cpp
- src/tiled/mapeditor.h
- src/tiled/mapview.cpp
- src/tiled/mapview.h
- src/tiled/preferences.cpp
- src/tiled/preferences.h
- src/tiled/preferencesdialog.cpp
- src/tiled/preferencesdialog.h
- src/tiled/preferencesdialog.ui
- src/tiled/propertiesview.cpp
- src/tiled/propertiesview.h
- src/tiled/propertieswidget.cpp
- src/tiled/propertieswidget.h
- src/tiled/propertyeditorwidgets.cpp
- src/tiled/propertyeditorwidgets.h
- src/tiled/propertytypeseditor.cpp
- src/tiled/propertytypeseditor.h
- src/tiled/tilecollisiondock.cpp
- src/tiled/tilecollisiondock.h
- src/tiled/tilesetdock.cpp
- src/tiled/tilesetdock.h
- src/tiled/tileseteditor.cpp
- src/tiled/tileseteditor.h
- src/tiled/tilesetview.cpp
- src/tiled/tilesetview.h
- src/tiled/variantmapproperty.cpp
- src/tiled/variantmapproperty.h

</details>



This page provides a structural overview of Tiled's major UI subsystems and acts as an index to the detailed sub-pages for each. It covers the top-level window shell, the document/editor switching mechanism, the two concrete editors (`MapEditor` and `TilesetEditor`), and the dock widgets, property panels, and preference dialogs that compose the full application UI.

- For the underlying document and undo/redo model, see [Map Document System](#2.2).
- For how the canvas renders map data, see [Rendering System](#5).
- For how tools receive input and operate on the map, see [Tool System](#6).

---

## Architecture Overview

Tiled's UI is layered. `MainWindow` owns a `DocumentManager` as its central widget. `DocumentManager` holds a tab bar for open documents and a stacked editor layout that switches between a `MapEditor` and a `TilesetEditor` depending on the active document type.

Each `Editor` subclass owns an internal `QMainWindow` that provides independent dock layout management. This means the map editor and tileset editor each have their own dockable panel arrangements, saved separately.

**Top-level UI component structure:**

```mermaid
graph TD
    MainWindow["MainWindow"] -->|"setCentralWidget"| DM_Widget["DocumentManager::widget()"]
    MainWindow -->|"setEditor(MapDocumentType)"| MapEditor["MapEditor"]
    MainWindow -->|"setEditor(TilesetDocumentType)"| TilesetEditor["TilesetEditor"]
    MainWindow --> ProjectDock["ProjectDock"]
    MainWindow --> ConsoleDock["ConsoleDock"]
    MainWindow --> IssuesDock["IssuesDock"]
    DM_Widget --> TabBar["QTabBar (document tabs)"]
    DM_Widget --> EditorStack["QStackedLayout (editors)"]
    EditorStack --> ME_Widget["MapEditor::editorWidget()"]
    EditorStack --> TE_Widget["TilesetEditor::editorWidget()"]
```

Sources: [src/tiled/mainwindow.cpp:322-405](), [src/tiled/documentmanager.cpp:85-317]()

---

## MainWindow Shell

`MainWindow` ([src/tiled/mainwindow.h:76-277]()) is the singleton top-level `QMainWindow`. It is responsible for:

- Registering all menu actions with `ActionManager` (see `ActionManager::registerAction` calls at [src/tiled/mainwindow.cpp:249-383]())
- Instantiating `DocumentManager`, `MapEditor`, and `TilesetEditor`
- Hosting the globally visible docks: `ProjectDock` (left sidebar), `ConsoleDock`, and `IssuesDock` (both docked at the bottom, tabified)
- Wiring menu actions to document operations via `MapDocumentActionHandler`
- Holding a `PropertyTypesEditor` dialog instance accessible from the View menu
- Managing the status bar, including `NewsButton` and `IssuesCounter`

The `MainWindow` constructor [src/tiled/mainwindow.cpp:223-795]() first registers all `QAction` objects before constructing `DocumentManager`, because the `NoEditorWidget` shown when no document is open uses some of those actions.

**Global docks owned by MainWindow:**

| Dock | Class | Default Position |
|------|-------|-----------------|
| Project explorer | `ProjectDock` | Left |
| Script console | `ConsoleDock` | Bottom (tabbed) |
| Issues list | `IssuesDock` | Bottom (tabbed) |

Sources: [src/tiled/mainwindow.cpp:384-405](), [src/tiled/mainwindow.h:237-276]()

---

## DocumentManager and Editor Switching

`DocumentManager` ([src/tiled/documentmanager.h:61-]()) is a singleton that manages all open documents and owns the central widget. It contains:

- `mTabBar` — a `TabBar` (custom `QTabBar`) listing all open documents
- `mEditorStack` — a `QStackedLayout` containing each registered `Editor`'s widget
- `mFileChangedWarning` — a `FileChangedWarning` banner shown when a file is modified on disk
- `mBrokenLinksWidget` — a `BrokenLinksWidget` shown when assets have broken paths

The key method `setEditor(Document::DocumentType, Editor*)` [src/tiled/documentmanager.cpp:309-317]() adds the editor's widget to `mEditorStack` and stores it keyed by document type. When the active tab changes, `currentIndexChanged()` activates the matching editor and calls `editor->setCurrentDocument(doc)`.

**Document → Editor dispatch:**

```mermaid
sequenceDiagram
    participant User
    participant TabBar
    participant DocumentManager
    participant MapEditor
    participant TilesetEditor
    User ->> TabBar: "clicks tab"
    TabBar ->> DocumentManager: "currentIndexChanged()"
    DocumentManager ->> DocumentManager: "doc = mDocuments[index]"
    alt "doc->type() == MapDocumentType"
        DocumentManager ->> MapEditor: "setCurrentDocument(doc)"
        DocumentManager ->> MapEditor: "editorWidget() -> show"
    else "doc->type() == TilesetDocumentType"
        DocumentManager ->> TilesetEditor: "setCurrentDocument(doc)"
        DocumentManager ->> TilesetEditor: "editorWidget() -> show"
    end
```

Sources: [src/tiled/documentmanager.cpp:309-356](), [src/tiled/documentmanager.h:79-92]()

---

## Map Editing Interface

`MapEditor` ([src/tiled/mapeditor.h]()) handles all `MapDocument` instances. It creates a `MapView`/`MapScene` pair for each opened map, stored in `mWidgetForMap`. The map editor uses an internal `QMainWindow` (`mMainWindow`) to support independent dock arrangement.

**Dock panels within MapEditor:**

| Dock | Class | Default Area |
|------|-------|-------------|
| Layers | `LayerDock` | Right |
| Objects | `ObjectsDock` | Right |
| Properties | `PropertiesDock` | Right |
| Tilesets | `TilesetDock` | Bottom-right |
| Wang (terrain) | `WangDock` | Right |
| Templates | `TemplatesDock` | Right |
| Tile stamps | `TileStampsDock` | Right |
| Mini-map | `MiniMapDock` | Left |
| Undo history | `UndoDock` | Right |

The `ToolManager` is created inside `MapEditor` and all built-in tools are registered here [src/tiled/mapeditor.cpp:173-214](). A tools toolbar (`mToolsToolBar`) and a tool-specific toolbar (`mToolSpecificToolBar`) are added to the internal `QMainWindow`.

For full details on `MapEditor`, `MapView`, `MapScene`, and `MapItem`, see [Map Editing Interface](#3.1).

Sources: [src/tiled/mapeditor.cpp:139-311](), [src/tiled/mapeditor.h]()

---

## Tileset Editor

`TilesetEditor` ([src/tiled/tileseteditor.h]()) handles `TilesetDocument` instances. Like `MapEditor`, it has an internal `QMainWindow` (`mMainWindow`) to support independent docking, and manages a `QStackedWidget` of `TilesetView` instances — one per open tileset document.

**Dock panels within TilesetEditor:**

| Dock | Class | Notes |
|------|-------|-------|
| Properties | `PropertiesDock` | Shared class with MapEditor |
| Tile Collision | `TileCollisionDock` | Edit per-tile object groups |
| Wang (terrain) | `WangDock` | Shared class with MapEditor |
| Templates | `TemplatesDock` | Shared class with MapEditor |
| Undo history | `UndoDock` | Shared class with MapEditor |

The tileset editor also adds a toolbar with actions for adding/removing tiles, editing tileset parameters, toggling the animation editor, and toggling dynamic tile wrapping [src/tiled/tileseteditor.cpp:131-165]().

For full details on `TilesetEditor`, `TilesetDock`, `TilesetView`, and `TileCollisionDock`, see [Tileset Management](#3.2).

Sources: [src/tiled/tileseteditor.cpp:131-310](), [src/tiled/tileseteditor.h]()

---

## Tileset Dock

`TilesetDock` ([src/tiled/tilesetdock.h:64-]()) is a `QDockWidget` embedded in the `MapEditor`. It displays the tilesets used by the current map using:

- `TabBar` — one tab per tileset document
- `QStackedWidget` (the view stack) — one `TilesetView` per tileset
- `TilesetMenuButton` — a dropdown for selecting tilesets by name when there are too many tabs
- `FilterEdit` — an optional filter bar for narrowing the tab list

Tile selection in `TilesetDock` drives the active stamp for painting tools. The method `selectTilesInStamp()` [src/tiled/tilesetdock.cpp:375-388]() synchronizes the tile selection in the dock back to any stamp change that originated from the canvas.

`TilesetView` ([src/tiled/tilesetview.h]()) is a `QTableView` with a custom `TileDelegate` that renders tile images, film-strip overlays for animated tiles, selection highlighting, and Wang set overlays [src/tiled/tilesetview.cpp:83-279]().

Sources: [src/tiled/tilesetdock.cpp:179-327](), [src/tiled/tilesetview.cpp:83-338]()

---

## Property Editing Interface

`PropertiesWidget` ([src/tiled/propertieswidget.h]()) is hosted in `PropertiesDock` inside both `MapEditor` and `TilesetEditor`. It displays properties for the currently selected object and is backed by a tree of `Property` subclass instances rendered by `PropertiesView`.

**Property class hierarchy (code entities):**

```mermaid
graph TD
    Property["Property (base class)"] --> GroupProperty["GroupProperty"]
    Property --> StringProperty["StringProperty"]
    Property --> IntProperty["IntProperty"]
    Property --> BoolProperty["BoolProperty"]
    Property --> ColorProperty["ColorProperty"]
    Property --> EnumPropertyBase["EnumProperty<T>"]
    Property --> SizeProperty["SizeProperty"]
    Property --> PointFProperty["PointFProperty"]
    GroupProperty --> ObjectProperties["ObjectProperties"]
    ObjectProperties --> MapProperties["MapProperties"]
    ObjectProperties --> LayerProperties["LayerProperties (subclasses)"]
    ObjectProperties --> MapObjectProperties["MapObjectProperties"]
    ObjectProperties --> TilesetProperties["TilesetProperties"]
    ObjectProperties --> TileProperties["TileProperties"]
    GroupProperty --> VariantMapProperty["VariantMapProperty (custom props)"]
    GroupProperty --> VariantListProperty["VariantListProperty"]
```

`PropertiesWidget` constructs the appropriate `GroupProperty` tree based on the active document's `currentObject()`. Each object type (`Map`, `Layer`, `MapObject`, `Tile`, `Tileset`, `WangSet`, `WangColor`) has a dedicated `ObjectProperties` subclass defined in [src/tiled/propertieswidget.cpp]().

`PropertiesView` ([src/tiled/propertiesview.cpp]()) iterates the `Property` tree and creates inline editor widgets. Each `Property` subclass implements `createEditor(QWidget*)` to supply the appropriate widget (spin boxes, color pickers, combo boxes, etc.).

`VariantMapProperty` ([src/tiled/variantmapproperty.h]()) handles the user-defined custom properties section. It reads from `Object::properties()` and provides add/remove/rename operations backed by undo commands.

`PropertyTypesEditor` ([src/tiled/propertytypeseditor.h]()) is a separate top-level dialog (opened from the View menu) for managing project-level `ClassPropertyType` and `EnumPropertyType` definitions.

For full details, see [Property Editing Interface](#3.3).

Sources: [src/tiled/propertieswidget.cpp:480-730](), [src/tiled/propertiesview.cpp](), [src/tiled/variantmapproperty.cpp]()

---

## Preferences System

Application-wide settings are stored in and read from `Preferences` ([src/tiled/preferences.h:42-]()). `Preferences` is a singleton subclassing `QSettings`. Individual settings are accessed through typed getter/setter pairs and emit change signals that UI components subscribe to.

**Key preference categories:**

| Category | Example Keys | Used By |
|----------|-------------|---------|
| Grid display | `showGrid`, `gridColor`, `gridFine`, `gridMajor` | `MapScene`, `TilesetView` |
| Object labels | `objectLabelVisibility`, `labelForHoveredObject` | `MapScene` |
| Snapping | `snapToGrid`, `snapToFineGrid`, `snapToPixels` | Tools |
| Visual style | `applicationStyle`, `baseColor`, `selectionColor` | `TiledProxyStyle` |
| Storage | `layerDataFormat`, `safeSavingEnabled` | Serialization |
| Plugins | `Plugins/Enabled`, `Plugins/Disabled` | `PluginManager` |

The `Preference<T>` template class (used throughout the codebase) wraps a settings key with a typed default value and supports `onChange()` callbacks for reactive binding. `SessionOption<T>` similarly wraps per-session values.

`PreferencesDialog` ([src/tiled/preferencesdialog.cpp]()) is a `QDialog` opened via `Edit → Preferences`. It reads from `Preferences` on open and writes back immediately on change. Its UI is defined in [src/tiled/preferencesdialog.ui]() and covers tabs for: General, Interface, Plugins, and Export options.

For full details, see [Preferences System](#3.4).

Sources: [src/tiled/preferences.cpp:82-137](), [src/tiled/preferences.h:42-200](), [src/tiled/preferencesdialog.cpp:41-]()

---

## UI Styling

Tiled uses a custom `QProxyStyle` subclass (`TiledProxyStyle`) to override specific style behaviors. The `StyleHelper` singleton manages the base color and selection color theme, applying palette changes application-wide. Visual utilities shared across components live in the `Utils` namespace (`src/tiled/utils.h`), including DPI-scaled size helpers (`dpiScaled`, `smallIconSize`) and `setThemeIcon`.

`ColorButton` is a specialized `QToolButton` for color selection, used in the `PropertyTypesEditor` and `PropertiesWidget` for color properties.

For full details, see [UI Styling](#3.5).

Sources: [src/tiled/preferences.h:89-95](), [src/tiled/mainwindow.cpp:719-748]()

---

## Component Relationship Summary

**Code entities by subsystem:**

```mermaid
graph LR
    subgraph "src/tiled/mainwindow"
        MainWindow["MainWindow"]
    end
    subgraph "src/tiled/documentmanager"
        DocumentManager["DocumentManager"]
    end
    subgraph "src/tiled/mapeditor"
        MapEditor["MapEditor"]
        MapView["MapView"]
        MapScene["MapScene"]
        ToolManager["ToolManager"]
    end
    subgraph "src/tiled/tileseteditor"
        TilesetEditor["TilesetEditor"]
        TilesetView["TilesetView"]
        TileCollisionDock["TileCollisionDock"]
    end
    subgraph "src/tiled/propertieswidget"
        PropertiesDock["PropertiesDock"]
        PropertiesWidget["PropertiesWidget"]
        PropertiesView["PropertiesView"]
    end
    subgraph "src/tiled/tilesetdock"
        TilesetDock["TilesetDock"]
    end
    subgraph "src/tiled/preferences"
        Preferences["Preferences"]
        PreferencesDialog["PreferencesDialog"]
    end
    MainWindow --> DocumentManager
    MainWindow --> MapEditor
    MainWindow --> TilesetEditor
    MapEditor --> MapView
    MapEditor --> MapScene
    MapEditor --> ToolManager
    MapEditor --> TilesetDock
    MapEditor --> PropertiesDock
    TilesetEditor --> TilesetView
    TilesetEditor --> TileCollisionDock
    TilesetEditor --> PropertiesDock
    PropertiesDock --> PropertiesWidget
    PropertiesWidget --> PropertiesView
    MainWindow --> Preferences
    MainWindow --> PreferencesDialog
```

Sources: [src/tiled/mainwindow.cpp:223-405](), [src/tiled/mapeditor.cpp:139-311](), [src/tiled/tileseteditor.cpp:131-300](), [src/tiled/documentmanager.cpp:85-288]()

---

# Page: Map Editing Interface

# Map Editing Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/mapeditor.cpp
- src/tiled/mapeditor.h
- src/tiled/mapitem.cpp
- src/tiled/mapitem.h
- src/tiled/mapobjectitem.cpp
- src/tiled/mapobjectitem.h
- src/tiled/mapscene.cpp
- src/tiled/mapscene.h
- src/tiled/mapview.cpp
- src/tiled/mapview.h
- src/tiled/objectselectionitem.cpp
- src/tiled/objectselectionitem.h
- src/tiled/objectselectiontool.cpp
- src/tiled/objectselectiontool.h
- src/tiled/tilecollisiondock.cpp
- src/tiled/tilecollisiondock.h
- src/tiled/tilesetdock.cpp
- src/tiled/tilesetdock.h
- src/tiled/tileseteditor.cpp
- src/tiled/tileseteditor.h
- src/tiled/tilesetview.cpp
- src/tiled/tilesetview.h

</details>



## Overview

This page documents the interactive canvas for map editing: the `MapEditor`, `MapView`, `MapScene`, and `MapItem` classes, and the supporting graphics items that render layer content, map objects, and selection overlays.

This page covers how the map canvas is constructed, how views and scenes relate to documents, how tools receive mouse input, and how the scene graph hierarchy is organized. For the tool implementations themselves, see [Tool System](#6). For map data structures (layers, objects, tiles), see [Data Model](#4). For tileset browsing in the side panel, see [Tileset Management](#3.2). For the `MapDocument` and its undo/layer model, see [Map Document System](#2.2).

---

## Component Overview

| Class | File | Base Class | Role |
|---|---|---|---|
| `MapEditor` | `src/tiled/mapeditor.h` | `Editor` | Top-level controller for map editing: manages views, docks, and tools |
| `MapView` | `src/tiled/mapview.h` | `QGraphicsView` | Scrollable, zoomable viewport for a `MapScene` |
| `MapScene` | `src/tiled/mapscene.h` | `QGraphicsScene` | Scene holding `MapItem` instances; routes input events to the active tool |
| `MapItem` | `src/tiled/mapitem.h` | `QGraphicsObject` | Visual container for one map document's layers, grid, and selection overlays |
| `MapObjectItem` | `src/tiled/mapobjectitem.h` | `QGraphicsItem` | Renders a single `MapObject` |
| `ObjectSelectionItem` | `src/tiled/objectselectionitem.h` | `QGraphicsObject` | Renders selection outlines, name labels, and object reference arrows |

---

## Architecture

**Map Editing Canvas — Class Relationships**

```mermaid
classDiagram
    class MapEditor {
        +addDocument(Document*)
        +removeDocument(Document*)
        +setCurrentDocument(Document*)
        +resetLayout()
        +saveDocumentState(MapDocument*)
        +restoreDocumentState(MapDocument*)
        -mWidgetStack: QStackedWidget
        -mWidgetForMap: QHash~MapDocument_MapView~
        -mToolManager: ToolManager
        -mSelectedTool: AbstractTool
        -mCurrentMapDocument: MapDocument
    }
    class MapView {
        +setScene(MapScene*)
        +fitMapInView()
        +forceCenterOn(QPointF)
        +setToolCursor(QCursor)
        +unsetToolCursor()
        +updateViewRect()
        -mZoomable: Zoomable
        -mPannableViewHelper: PannableViewHelper
        -mPanningDriver: TileAnimationDriver
    }
    class MapScene {
        +setMapDocument(MapDocument*)
        +setSelectedTool(AbstractTool*)
        +setViewRect(QRectF)
        +refreshScene()
        +absolutePositionForLayer(Layer) QPointF
        +parallaxOffset(Layer) QPointF
        -mMapItems: QHash~MapDocument_MapItem~
        -mSelectedTool: AbstractTool
        -mParallaxEnabled: bool
        -mWorldsEnabled: bool
    }
    class MapItem {
        +setDisplayMode(DisplayMode)
        +updateLayerPositions()
        +setShowTileCollisionShapes(bool)
        -mMapDocument: MapDocumentPtr
        -mLayerItems: QMap~Layer_LayerItem~
        -mObjectSelectionItem: ObjectSelectionItem
        -mTileSelectionItem: TileSelectionItem
        -mDarkRectangle: QGraphicsRectItem
        -mBorderRectangle: QGraphicsRectItem
    }
    class ObjectSelectionItem {
        +updateItemPositions()
        -mObjectLabels: QHash~MapObject_MapObjectLabel~
        -mObjectOutlines: QHash~MapObject_MapObjectOutline~
        -mReferencesBySourceObject: QHash
    }
    MapEditor "1" --> "*" MapView : "mWidgetForMap"
    MapView "1" --> "1" MapScene : "owns (parent)"
    MapScene "1" --> "*" MapItem : "mMapItems"
    MapItem "1" --> "1" ObjectSelectionItem : "child item"
    MapItem "1" --> "*" LayerItem : "mLayerItems"
```

Sources: [src/tiled/mapeditor.h:71-180](), [src/tiled/mapscene.h:54-155](), [src/tiled/mapitem.h:50-120](), [src/tiled/objectselectionitem.h:44-110]()

---

## MapEditor

`MapEditor` implements the `Editor` interface and serves as the top-level controller for the map editing experience. It is instantiated once for the lifetime of the application and owns the `QMainWindow` used as the editor widget.

### Document–View Management

Each `MapDocument` gets exactly one `MapView`/`MapScene` pair when `addDocument` is called. The mapping is stored in `mWidgetForMap`.

[src/tiled/mapeditor.cpp:332-357]()

```
addDocument(MapDocument)
  → new MapView(mWidgetStack)
  → new MapScene(view)           // scene is parented to the view
  → scene.setMapDocument(mapDocument)
  → view.setScene(scene)
  → mWidgetForMap[mapDocument] = view
  → mWidgetStack.addWidget(view)
  → restoreDocumentState(mapDocument)
```

When switching the current document, `setCurrentDocument` updates every dock widget and the tool manager simultaneously.

[src/tiled/mapeditor.cpp:374-454]()

### Dock Widgets

`MapEditor` constructs and owns the following dock widgets, all parented to `mMainWindow`:

| Member | Type | Purpose |
|---|---|---|
| `mLayerDock` | `LayerDock` | Layer list and operations |
| `mPropertiesDock` | `PropertiesDock` | Properties of the current object |
| `mUndoDock` | `UndoDock` | Undo history |
| `mObjectsDock` | `ObjectsDock` | Object list |
| `mTemplatesDock` | `TemplatesDock` | Object templates |
| `mTilesetDock` | `TilesetDock` | Tileset browser |
| `mWangDock` | `WangDock` | Wang/terrain sets |
| `mMiniMapDock` | `MiniMapDock` | Minimap overview |
| `mTileStampsDock` | `TileStampsDock` | Named tile stamps |

The default layout is applied by `resetLayout()`, which positions docks into left/right areas and tabs overlapping ones together.

[src/tiled/mapeditor.cpp:552-593]()

### Toolbars

Three toolbars are managed:

- `mMainToolBar` — file, undo/redo, and document-level actions
- `mToolsToolBar` — one button per registered tool
- `mToolSpecificToolBar` — populated by the active tool via `AbstractTool::populateToolBar()`

### Tool Registration

All built-in tools are registered in the constructor and added to `mToolsToolBar` in order:

[src/tiled/mapeditor.cpp:173-214]()

Tile layer tools: `StampBrush`, `WangBrush`, `BucketFillTool`, `ShapeFillTool`, `Eraser`, `TileSelectionTool`, `MagicWandTool`, `SelectSameTileTool`

Object tools: `ObjectSelectionTool`, `ObjectReferenceTool`, `EditPolygonTool`, `CreateRectangleObjectTool`, `CreatePointObjectTool`, `CreateEllipseObjectTool`, `CreateCapsuleObjectTool`, `CreatePolygonObjectTool`, `CreateTileObjectTool`, `CreateTemplateTool`, `CreateTextObjectTool`

World/utility tools: `WorldMoveMapTool`, `LayerOffsetTool`

Plugin-contributed tools are appended at startup and wired to `PluginManager::objectAdded`/`objectRemoved` signals for dynamic registration.

### Document State Persistence

`saveDocumentState` and `restoreDocumentState` persist per-file state to the `Session`:

[src/tiled/mapeditor.cpp:602-646]()

| Key | Type | Content |
|---|---|---|
| `scale` | `qreal` | Zoom level |
| `viewCenter` | `QPointF` | Scene coordinate at view center |
| `selectedLayer` | `int` | Global layer index |
| `expandedGroupLayers` | `QSet<int>` | Expanded group layer indices |
| `expandedObjectLayers` | `QSet<int>` | Expanded object layer indices |

### Tool Switching

`setSelectedTool` is called by `ToolManager::selectedToolChanged`. It:
1. Disconnects cursor updates from the old tool
2. Calls `mapScene->setSelectedTool(tool)` on the current view's scene
3. Updates the viewport cursor
4. Clears `mToolSpecificToolBar` and calls `tool->populateToolBar(mToolSpecificToolBar)`

[src/tiled/mapeditor.cpp:648-678]()

Sources: [src/tiled/mapeditor.cpp:139-311](), [src/tiled/mapeditor.cpp:332-454](), [src/tiled/mapeditor.h:71-180]()

---

## MapView

`MapView` is a `QGraphicsView` subclass providing the scrollable, zoomable canvas for a `MapScene`.

### Zoom

Zoom is managed by a `Zoomable` instance (`mZoomable`). The `adjustScale` slot responds to `Zoomable::scaleChanged` and applies `QTransform::fromScale` to the view, then updates the scene rect with margins:

[src/tiled/mapview.cpp:182-202]()

A `QComboBox` for zoom levels is wired to the `Zoomable` by `MapEditor` when a document becomes current.

Pinch-to-zoom is supported natively via `grabGesture(Qt::PinchGesture)`.

### Scrolling and Panning

- `FlexibleScrollBar` replaces the default scroll bars, allowing scroll beyond the map boundary.
- `PannableViewHelper` provides middle-mouse drag and space-bar hold panning. When in `AutoPanning` mode, `setInteractive(false)` is called to suppress item interaction.
- `TileAnimationDriver` drives smooth auto-scroll via its `update` signal connected to `updatePanning`.
- Auto-scroll while painting at the edge of the view is driven by `PanDirections` flags.

[src/tiled/mapview.cpp:64-120]()

### View Rect Reporting

Every time the scroll position or zoom changes, `updateViewRect` computes the visible scene area and pushes it to `MapScene::setViewRect`. This is used for parallax offset calculations.

[src/tiled/mapview.cpp:250-262]()

### OpenGL Rendering

When `Preferences::useOpenGL()` is true, the viewport is replaced with a `QOpenGLWidget` with 4× MSAA:

[src/tiled/mapview.cpp:204-228]()

### Key Methods

| Method | Purpose |
|---|---|
| `fitMapInView()` | Fits the entire map into the current view size |
| `forceCenterOn(QPointF)` | Scrolls to center on a scene position |
| `setToolCursor(QCursor)` | Sets cursor from the active tool |
| `focusMapObject(MapObject*)` | Centers the view on a specific object |

Sources: [src/tiled/mapview.cpp:64-121](), [src/tiled/mapview.h:40-120]()

---

## MapScene

`MapScene` is a `QGraphicsScene` that holds one or more `MapItem` instances (one per visible map in a world) and routes all mouse and keyboard events to the currently active `AbstractTool`.

### Scene Population

`refreshScene()` rebuilds `mMapItems` by querying `WorldManager`:

[src/tiled/mapscene.cpp:282-337]()

**Map Editing Scene: refreshScene Logic**

```mermaid
flowchart TD
    A["refreshScene()"] --> B{"map in a World?"}
    B -- "yes" --> C["WorldManager: get contextMaps()"]
    C --> D["for each WorldMapEntry"]
    D --> E{"is primary map?"}
    E -- "yes" --> F["MapItem::Editable"]
    E -- "no" --> G["MapItem::ReadOnly"]
    F --> H["takeOrCreateMapItem()"]
    G --> H
    H --> I["set MapItem pos to world offset"]
    B -- "no" --> J["single MapItem::Editable"]
    I --> K["updateLayerPositions()"]
    J --> K
    K --> L["updateBackgroundColor()"]
    L --> M["updateSceneRect()"]
```

Non-primary `MapItem` instances are displayed dimmed (via `mDarkRectangle`) and are not interactive. The `enableWorlds` session option can toggle visibility of non-primary maps while keeping them loaded.

### Background Color

Background color resolution priority:
1. `mOverrideBackgroundColor` (if valid)
2. `mMapDocument->map()->backgroundColor()` (if valid)
3. System `QPalette::dark()` color

[src/tiled/mapscene.cpp:348-364]()

### Tool Event Routing

Mouse and keyboard events are forwarded to the active `AbstractTool`. The scene installs a global event filter (`qApp->installEventFilter(this)`) so that key events reach the tool even when the scene does not have focus.

[src/tiled/mapscene.cpp:485-553]()

```
MapScene::mousePressEvent  → mSelectedTool->mousePressed(event)
MapScene::mouseMoveEvent   → mSelectedTool->mouseMoved(pos, modifiers)
MapScene::mouseReleaseEvent→ mSelectedTool->mouseReleased(event)
MapScene::keyPressEvent    → mSelectedTool->keyPressed(event)
```

### Tool Activation

`setSelectedTool(AbstractTool*)` manages tool lifecycle on the scene:

[src/tiled/mapscene.cpp:171-198]()

1. Calls `mSelectedTool->mouseLeft()` if mouse is inside
2. Calls `mSelectedTool->deactivate(this)`
3. Sets `mSelectedTool = tool`
4. Calls `tool->activate(this)`
5. Calls `tool->modifiersChanged(currentModifiers)`
6. If mouse is inside, calls `tool->mouseEntered()` and `tool->mouseMoved(lastPos, modifiers)`

### Template Drag-and-Drop

`MapScene` accepts drag-and-drop of object template files (`.tx` files). The drop is only accepted when:
- An `ObjectGroup` layer is currently selected
- The dropped file loads a valid template via `TemplateManager::loadObjectTemplate`
- `mapDocument()->templateAllowed(objectTemplate)` returns true

On drop, an `AddMapObjects` command is pushed to the undo stack.

[src/tiled/mapscene.cpp:555-640]()

### Parallax Offset

Each layer's offset on screen is the sum of its `totalOffset()` and a parallax component:

[src/tiled/mapscene.cpp:226-277]()

```
parallaxOffset(layer) = (1.0 - layer.effectiveParallaxFactor()) * viewCenter
```

`absolutePositionForLayer` is used by items like `MapObjectOutline` and `MapObjectLabel` to position themselves correctly relative to their layer.

### Signals

| Signal | When emitted |
|---|---|
| `mapDocumentChanged(MapDocument*)` | Map document replaced |
| `sceneRefreshed()` | `refreshScene()` completed |
| `parallaxParametersChanged()` | View rect or parallax setting changed |
| `fontChanged()` | Scene font changed (affects label sizing) |

Sources: [src/tiled/mapscene.cpp:55-401](), [src/tiled/mapscene.h:54-165]()

---

## MapItem and Layer Items

`MapItem` is the root `QGraphicsObject` for one map document's visual content inside the scene. It is not painted itself (`ItemHasNoContents`) but owns all child items.

### Layer Item Hierarchy

**MapItem Scene Graph Structure**

```mermaid
flowchart TD
    MapItem["MapItem (mapitem.h)"] --> TileGridItem["TileGridItem\n(inner class)"]
    MapItem --> TileSelectionItem["TileSelectionItem\n(tileselectionitem.h)"]
    MapItem --> ObjectSelectionItem["ObjectSelectionItem\n(objectselectionitem.h)"]
    MapItem --> DarkRect["mDarkRectangle\n(QGraphicsRectItem)"]
    MapItem --> BorderRect["mBorderRectangle\n(QGraphicsRectItem)"]
    MapItem --> LayerItems["LayerItem children\n(mLayerItems)"]
    LayerItems --> TileLayerItem["TileLayerItem\n(tilelayeritem.h)"]
    LayerItems --> ImageLayerItem["ImageLayerItem\n(imagelayeritem.h)"]
    LayerItems --> ObjectGroupItem["ObjectGroupItem\n(objectgroupitem.h)"]
    LayerItems --> GroupLayerItem["GroupLayerItem\n(grouplayeritem.h)"]
    ObjectGroupItem --> MapObjectItem["MapObjectItem\n(mapobjectitem.h)"]
```

Sources: [src/tiled/mapitem.h:50-120](), [src/tiled/mapitem.cpp:131-170]()

### Display Modes

`MapItem` has two display modes:

| Mode | Usage | Visual Effect |
|---|---|---|
| `Editable` | The currently active map document | Full opacity, interactive |
| `ReadOnly` | Adjacent world maps | Dimmed via `mDarkRectangle`, non-interactive |

[src/tiled/mapitem.h:56-62]()

### TileGridItem

An inner class defined in `mapitem.cpp` that renders the tile grid overlay. It:
- Has an infinite bounding rect so it always covers the viewport
- Calls `MapRenderer::drawGrid()` in its `paint()` implementation
- Translates to match the current layer's offset (`mOffset`) before drawing
- Responds to `Preferences::showGrid`, `gridColor`, and `gridMajor` changes

[src/tiled/mapitem.cpp:59-128]()

### Layer Position Updates

`updateLayerPositions()` iterates `mLayerItems` and calls `MapScene::layerItemPosition(layer)` to set each item's position, taking into account:
- `layer.offset()` — the layer's local offset
- parallax factor — computed relative to the current view rect

[src/tiled/mapitem.cpp:160-168](), [src/tiled/mapscene.cpp:240-246]()

### Change Handling

`MapItem` listens to `MapDocument::changed` (via `documentChanged`) and responds to:
- `LayerChanged` — updates item positions and visibility
- `MapObjectsChanged` — syncs `MapObjectItem` state
- `LayerAdded` / `LayerAboutToBeRemoved` — creates/destroys layer items
- `TilesetTilePositioningChanged` — rebuilds tile layer items to match new tile sizes

[src/tiled/mapitem.cpp:157-170]()

---

## Object Display Items

### MapObjectItem

`MapObjectItem` is a `QGraphicsItem` for one `MapObject`. It does not accept mouse buttons directly — interaction is handled by the active tool. It does accept hover events to avoid blocking them at the `MapItem` level.

[src/tiled/mapobjectitem.cpp:42-51]()

**Rendering:** `paint()` delegates to `MapRenderer::drawMapObject()`, which handles all object shapes (rectangle, ellipse, polygon, text, tile). Composition mode is taken from the parent `ObjectGroup`.

**Sync:** `syncWithMapObject()` updates position, rotation, bounding rect, and tooltip from the `MapObject` data.

**Precise tile selection:** When `preciseTileObjectSelection` is enabled, `shape()` returns the actual tile outline (via `MapObject::tileObjectShape`) rather than the bounding box, for accurate hit testing.

[src/tiled/mapobjectitem.cpp:120-128]()

**Hover indicator mode:** When `mIsHoveredIndicator` is true (used inside `ObjectSelectionItem`), the item is rendered at reduced opacity with a dashed outline instead of the full color.

[src/tiled/mapobjectitem.cpp:105-113]()

### ObjectSelectionItem

`ObjectSelectionItem` is a transparent `QGraphicsObject` that overlays selection and annotation visuals. It contains three categories of child items:

| Child Type | Class | Condition |
|---|---|---|
| Marching-ant selection outlines | `MapObjectOutline` | Object is selected |
| Hover outline | `MapObjectItem` (hover mode) | Object is hovered |
| Name labels | `MapObjectLabel` | Label visibility setting |
| Reference arrows | `ObjectReferenceItem` | `Preferences::showObjectReferences()` |

[src/tiled/objectselectionitem.cpp:265-317]()

**MapObjectOutline** animates a marching-ants dashed border around selected objects using a `QTimerEvent` at 100 ms intervals.

[src/tiled/objectselectionitem.cpp:58-166]()

**MapObjectLabel** renders the object name in a rounded pill above the object bounds. Text color is derived from `MapObject::effectiveColor()`.

[src/tiled/objectselectionitem.cpp:169-262]()

`ObjectSelectionItem` subscribes to:
- `MapDocument::selectedObjectsChanged`
- `MapDocument::hoveredMapObjectChanged`
- `MapDocument::layerAdded` / `layerAboutToBeRemoved`
- `Preferences::objectLabelVisibilityChanged`
- `Preferences::showObjectReferencesChanged`
- `MapScene::parallaxParametersChanged` (via `itemChange`)

---

## Tool Input Flow

**Mouse Event Routing: User Input to Tool**

```mermaid
sequenceDiagram
    participant User as "User"
    participant MapView as "MapView"
    participant MapScene as "MapScene"
    participant AbstractTool as "AbstractTool"
    participant MapDocument as "MapDocument"

    User->>MapView: "mouse press/move/release"
    MapView->>MapScene: "QGraphicsView dispatches to scene"
    MapScene->>MapScene: "mousePressEvent / mouseMoveEvent"
    MapScene->>AbstractTool: "mousePressed(QGraphicsSceneMouseEvent*)"
    AbstractTool->>MapDocument: "undoStack()->push(command)"
    MapDocument-->>MapScene: "change signals → repaint"

    User->>MapView: "key event (via app event filter)"
    MapScene->>AbstractTool: "keyPressed(QKeyEvent*)"
```

Sources: [src/tiled/mapscene.cpp:485-553](), [src/tiled/mapscene.cpp:74-76]()

The global event filter installed on `qApp` lets the scene intercept key events even when the scene is not the focus widget — which is important because focus often sits in dock widgets while the user is drawing.

---

## Undo Stack Management

The active undo stack depends on the active tool. `MapEditor::updateActiveUndoStack()` resolves the correct stack in priority order:

[src/tiled/mapeditor.cpp:681-697]()

1. If the selected tool has its own undo stack (`AbstractTool::undoStack()`), use that.
2. Otherwise use `MapDocument::undoStack()`.
3. The resolved stack is set on both `UndoDock` and `DocumentManager::undoGroup()`.

This is called whenever the selected tool changes, the current document changes, or `WorldManager` changes (world editing uses a separate undo stack via `WorldMoveMapTool`).

---

## Signal Wiring Summary

**Key inter-component signal connections established in MapEditor constructor**

```mermaid
flowchart LR
    TilesetDock["TilesetDock"] -- "currentTileChanged" --> ToolManager["ToolManager::setTile"]
    TilesetDock -- "stampCaptured" --> MapEditor["MapEditor::setStamp"]
    StampBrush["StampBrush"] -- "stampChanged" --> MapEditor
    BucketFillTool["BucketFillTool"] -- "stampChanged" --> MapEditor
    WangDock["WangDock"] -- "currentWangSetChanged" --> StampBrush
    WangDock -- "currentWangSetChanged" --> BucketFillTool
    WangDock -- "currentWangSetChanged" --> WangBrush["WangBrush"]
    ToolManager -- "selectedToolChanged" --> MapEditor["MapEditor::setSelectedTool"]
    ToolManager -- "statusInfoChanged" --> StatusLabel["mStatusInfoLabel"]
    WidgetStack["mWidgetStack"] -- "currentChanged" --> MapEditor["currentWidgetChanged"]
```

Sources: [src/tiled/mapeditor.cpp:245-310]()

---

# Page: Tileset Management

# Tileset Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/mapeditor.cpp
- src/tiled/mapeditor.h
- src/tiled/mapview.cpp
- src/tiled/mapview.h
- src/tiled/tilecollisiondock.cpp
- src/tiled/tilecollisiondock.h
- src/tiled/tilesetdock.cpp
- src/tiled/tilesetdock.h
- src/tiled/tileseteditor.cpp
- src/tiled/tileseteditor.h
- src/tiled/tilesetview.cpp
- src/tiled/tilesetview.h

</details>



This page documents the Tileset Management system in Tiled, which provides the interface for viewing, selecting, and managing tilesets within the editor. For information about the underlying data structures of tilesets, see [Map and Tileset Structure](#4.1). For details about the map editing interface, see [Map Editing Interface](#3.1).

## System Overview

The Tileset Management system allows users to:
- View available tilesets in a dock widget
- Select tiles for use in the Map Editor
- Add, remove, embed, export, and modify tilesets
- Manage multiple tilesets with a tabbed interface
- Configure display options like zooming and tile wrapping

### Architecture

```mermaid
classDiagram
    class TilesetDock {
        -QTabBar* mTabBar
        -QStackedWidget* mViewStack
        -QToolBar* mToolBar
        -Tile* mCurrentTile
        -TileLayer* mCurrentTiles
        +setMapDocument()
        +currentTile()
        +currentTileset()
        +setCurrentTileset()
        +selectTiles()
    }
    
    class TilesetView {
        -Zoomable* mZoomable
        -bool mDrawGrid
        -bool mDynamicWrapping
        +setTilesetDocument()
        +setModel()
        +scale()
        +setDynamicWrapping()
        +updateBackgroundColor()
    }
    
    class TilesetModel {
        -TilesetDocument* mTilesetDocument
        +tileAt()
        +tileset()
    }
    
    class TilesetDocument {
        -SharedTileset mTileset
        +tileset()
        +fileName()
    }
    
    class MapDocument {
        -Map* mMap
        +map()
        +setCurrentObject()
    }
    
    TilesetDock *-- TilesetView : contains
    TilesetDock --> MapDocument : references
    TilesetDock o-- TilesetDocument : tracks
    TilesetView --> TilesetModel : displays data from
    TilesetView --> TilesetDocument : references
    TilesetModel --> TilesetDocument : gets data from
    MapDocument o-- TilesetDocument : contains
```

Sources: [src/tiled/tilesetdock.cpp:166-299](), [src/tiled/tilesetview.cpp:282-328](), [src/tiled/tilesetdock.h:63-106]()

## TilesetDock Component

The TilesetDock is the main UI component for tileset management, implemented as a QDockWidget that displays and manages tilesets.

### Structure and Layout

```mermaid
flowchart TD
    TilesetDock["TilesetDock (QDockWidget)"]
    TabBar["mTabBar (QTabBar)"]
    TilesetMenuButton["mTilesetMenuButton"]
    SuperViewStack["mSuperViewStack"]
    ViewStack["mViewStack (QStackedWidget)"]
    ToolBar["mToolBar (QToolBar)"]
    ZoomComboBox["mZoomComboBox"]
    
    TilesetDock --> TabBar
    TilesetDock --> TilesetMenuButton
    TilesetDock --> SuperViewStack
    TilesetDock --> ToolBar
    ToolBar --> ZoomComboBox
    
    SuperViewStack --> NoTilesetWidget["NoTilesetWidget (shown when no tilesets)"]
    SuperViewStack --> ViewStack
    
    ViewStack --> TilesetView1["TilesetView for Tileset 1"]
    ViewStack --> TilesetView2["TilesetView for Tileset 2"]
    ViewStack --> TilesetViewN["TilesetView for Tileset N"]
    
    subgraph "Toolbar Actions"
        ToolBar --> NewTileset["New Tileset"]
        ToolBar --> EmbedTileset["Embed Tileset"]
        ToolBar --> ExportTileset["Export Tileset"]
        ToolBar --> EditTileset["Edit Tileset"]
        ToolBar --> ReplaceTileset["Replace Tileset"]
        ToolBar --> RemoveTileset["Remove Tileset"]
        ToolBar --> DynamicWrappingToggle["Dynamic Wrapping Toggle"]
    end
```

Sources: [src/tiled/tilesetdock.cpp:166-299](), [src/tiled/tilesetdock.cpp:204-273]()

### Key Components

1. **Tab Bar**: Displays tabs for each loaded tileset and allows switching between them
2. **View Stack**: Contains TilesetView instances for each tileset
3. **Toolbar**: Provides actions for tileset operations
4. **Tileset Menu Button**: Shows a drop-down menu with additional tileset-related actions
5. **Zoom Control**: Allows adjusting the zoom level for the current tileset view

### Functionality

The TilesetDock provides the following key functionality:

| Function | Description |
|----------|-------------|
| Tileset Navigation | Switch between tilesets using tabs |
| Tile Selection | Select tiles for use in map editing |
| Tileset Operations | Add, remove, embed, export, or replace tilesets |
| Current Tile Tracking | Keeps track of the currently selected tile |
| Zoom Control | Adjust the display scale of tilesets |

Sources: [src/tiled/tilesetdock.cpp:300-392](), [src/tiled/tilesetdock.h:71-106]()

## TilesetView Component

The TilesetView is responsible for displaying the tiles in a tileset and handling user interactions with them. It extends the QTableView class to provide a grid-based view of tiles.

### Visual Representation

```mermaid
flowchart TD
    TilesetView["TilesetView (QTableView)"]
    TileDelegate["TileDelegate"]
    
    TilesetView --> TileDelegate
    
    subgraph "Features"
        GridDisplay["Grid Display"]
        ZoomSupport["Zoom Support"]
        DynamicWrapping["Dynamic Wrapping"]
        AnimationMarking["Animation Marking"]
        SelectionHandling["Selection Handling"]
        ContextMenu["Context Menu"]
    end
    
    TilesetView --> GridDisplay
    TilesetView --> ZoomSupport
    TilesetView --> DynamicWrapping
    TilesetView --> AnimationMarking
    TilesetView --> SelectionHandling
    TilesetView --> ContextMenu
    
    ZoomSupport --> Zoomable["Zoomable Helper"]
```

Sources: [src/tiled/tilesetview.cpp:282-328](), [src/tiled/tilesetview.h:37-63]()

### Key Features

1. **Tile Display**:
   - Renders tiles in a grid layout
   - Supports different tile sizes and orientations
   - Can mark animated tiles with a film strip indicator

2. **Zooming**:
   - Managed through a Zoomable helper class
   - Supports mouse wheel zooming
   - Maintains proper scaling of tile images

3. **Dynamic Wrapping**:
   - Can adjust column count based on view width
   - Optimizes display for collection tilesets

4. **Selection**:
   - Supports selecting single or multiple tiles
   - Emits signals when selection changes
   - Handles click and drag operations

5. **Context Menu**:
   - Provides actions for tile properties
   - Options for viewing tile images
   - Toggle for grid display

Sources: [src/tiled/tilesetview.cpp:347-433](), [src/tiled/tilesetview.cpp:737-813]()

## Tileset Operations

The system provides several operations for managing tilesets:

### Adding Tilesets

New tilesets can be added to a map through:
- Creating a new tileset
- Importing an external tileset
- Drag and drop from file system

The `newTileset()` action in TilesetDock triggers the creation of a new tileset through the global action system.

Sources: [src/tiled/tilesetdock.cpp:809-812]()

### Embedding and Exporting Tilesets

Tilesets can exist as external files or be embedded within a map:

- **Embed Tileset**: Converts an external tileset into an embedded one within the map
- **Export Tileset**: Extracts an embedded tileset to an external file

```mermaid
flowchart LR
    subgraph "External Tileset"
        ExternalTSX["External TSX File"]
    end
    
    subgraph "Map File"
        MapData["Map Data"]
        EmbeddedTileset["Embedded Tileset"]
    end
    
    ExternalTSX <-- "Embed" --> EmbeddedTileset
    EmbeddedTileset <-- "Export" --> ExternalTSX
    
    MapData --- EmbeddedTileset
    MapData --> ExternalTSX
```

Sources: [src/tiled/tilesetdock.cpp:1099-1170]()

### Replacing Tilesets

The `replaceTileset()` function allows replacing an existing tileset with another one from a file:

1. User selects a tileset to replace
2. System prompts for a new tileset file
3. The old tileset is replaced with the new one while maintaining tile references in the map

Sources: [src/tiled/tilesetdock.cpp:692-750]()

### Removing Tilesets

Tilesets can be removed from the map using the `removeTileset()` function:

1. If the tileset is in use by the map, a warning is displayed
2. If the user confirms removal, all references to the tileset's tiles are cleared from the map
3. The tileset is removed from the map's tileset list

Sources: [src/tiled/tilesetdock.cpp:755-807]()

## Tile Selection and Current Tile

### Selection Model

The TilesetView uses a QItemSelectionModel to handle tile selection. Key features include:

- Support for selecting multiple tiles
- Tracking the current tile (with focus)
- Synchronizing selection across multiple views when needed

```mermaid
sequenceDiagram
    participant User
    participant TilesetView
    participant SelectionModel
    participant TilesetDock
    participant MapDocument
    
    User->>TilesetView: Click on tile
    TilesetView->>SelectionModel: selectionChanged
    SelectionModel->>TilesetDock: currentChanged
    TilesetDock->>TilesetDock: setCurrentTile
    TilesetDock->>MapDocument: setCurrentObject
    TilesetDock->>TilesetDock: emit currentTileChanged
```

Sources: [src/tiled/tilesetdock.cpp:471-486](), [src/tiled/tilesetdock.cpp:571-570]()

### Current Tile Tracking

The TilesetDock maintains the current tile state:

1. `mCurrentTile`: Stores a pointer to the currently selected tile
2. `mCurrentTiles`: Stores a TileLayer containing all selected tiles (for multi-tile stamp creation)

When the selection changes, these are updated and appropriate signals are emitted.

Sources: [src/tiled/tilesetdock.cpp:814-850]()

## UI Features and Customization

### Zooming

The TilesetView implements zooming functionality:

- Uses the Zoomable helper class
- Supports mouse wheel zooming with Ctrl key
- Provides zoom level selection via combo box
- Preserves the zoom level per tileset between sessions

Sources: [src/tiled/tilesetview.cpp:434-451](), [src/tiled/tilesetview.cpp:689-732]()

### Dynamic Wrapping

Dynamic wrapping adjusts the column count based on the view width:

- When enabled, tiles are arranged to fit the width of the view
- When disabled, tiles maintain a fixed grid layout
- The setting is stored per tileset

```mermaid
flowchart LR
    subgraph "Dynamic Wrapping OFF"
        FixedGrid["Fixed Grid Layout"]
    end
    
    subgraph "Dynamic Wrapping ON"
        FlexGrid["Flexible Grid Layout"]
    end
    
    DynamicWrappingToggle["Dynamic Wrapping Toggle"] --> FixedGrid
    DynamicWrappingToggle --> FlexGrid
```

Sources: [src/tiled/tilesetview.cpp:388-415](), [src/tiled/tilesetview.cpp:884-909]()

### Grid Display

The TilesetView can optionally display a grid between tiles:

- Grid display is toggled through preferences
- When enabled, adds a 1-pixel spacing between tiles
- Grid state is stored globally for all tilesets

Sources: [src/tiled/tilesetview.cpp:880-885]()

## Integration with Map Document

The TilesetDock interacts with the current MapDocument to:

1. Display tilesets from the current map
2. Update when tilesets are added or removed from the map
3. Set the current object in the map document when a tile is selected
4. Provide selected tiles for use in map editing tools

```mermaid
sequenceDiagram
    participant MainWindow
    participant MapDocument
    participant TilesetDock
    participant TilesetView
    
    MainWindow->>TilesetDock: setMapDocument(mapDocument)
    TilesetDock->>TilesetDock: update available tilesets
    
    MapDocument->>TilesetDock: tilesetAdded/tilesetRemoved
    TilesetDock->>TilesetDock: update views
    
    TilesetView->>TilesetDock: tile selected
    TilesetDock->>MapDocument: setCurrentObject(tile)
    
    TilesetDock->>TilesetDock: emit stampCaptured
    MainWindow->>MapDocument: apply stamp to map
```

Sources: [src/tiled/tilesetdock.cpp:305-343](), [src/tiled/tilesetdock.cpp:814-835]()

## Special Features

### Drag and Drop Support

The TilesetDock supports dragging and dropping files to create new tilesets:

- Accepts file drops
- Extracts file paths from the drop event
- Emits a signal for the application to handle the dropped files

Sources: [src/tiled/tilesetdock.cpp:426-446]()

### Tileset Properties Editing

The context menu in TilesetView provides access to tile properties:

- Edit tile properties dialog
- Access to image source files
- Swap tiles functionality

Sources: [src/tiled/tilesetview.cpp:737-813](), [src/tiled/tilesetview.cpp:862-878]()

### Session Persistence

The system persists various settings across sessions:

- Tileset zoom levels
- Dynamic wrapping state
- Last used filters for tileset operations

This is managed through the Session class, which stores file-specific states.

Sources: [src/tiled/tilesetdock.cpp:580-608](), [src/tiled/tilesetdock.cpp:248-255]()

## Summary

The Tileset Management system in Tiled provides a comprehensive interface for working with tilesets. It allows users to view, select, and manage tilesets through an intuitive dock widget with tabs, providing essential functionality for the map creation workflow. The system integrates closely with the map document to ensure that tile selections are immediately available for use in the map editor.

---

# Page: Property Editing Interface

# Property Editing Interface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/listedit.cpp
- src/tiled/listedit.h
- src/tiled/propertiesview.cpp
- src/tiled/propertiesview.h
- src/tiled/propertieswidget.cpp
- src/tiled/propertieswidget.h
- src/tiled/propertyeditorwidgets.cpp
- src/tiled/propertyeditorwidgets.h
- src/tiled/propertytypeseditor.cpp
- src/tiled/propertytypeseditor.h
- src/tiled/variantmapproperty.cpp
- src/tiled/variantmapproperty.h

</details>



This page describes the property panel UI: `PropertiesWidget`, `PropertiesView`, the `Property` class hierarchy, the dynamic property containers (`VariantMapProperty`, `VariantListProperty`, `ClassProperty`), and the `PropertyTypesEditor` dialog. Together they form the panel used to view and edit properties of any selected map object, layer, tileset, Wang set, or the map itself.

For information about how properties are stored and typed in the data model, see the Property System ([2.3](#2.3)).

---

## High-Level Architecture

**System component overview**

```mermaid
graph TD
    PW["PropertiesWidget\nsrc/tiled/propertieswidget.h"]
    PV["PropertiesView\nsrc/tiled/propertiesview.h"]
    GP["GroupProperty"]
    OP["ObjectProperties subclasses\n(MapProperties, LayerProperties, etc.)"]
    CP["CustomProperties\n(extends VariantMapProperty)"]
    VMP["VariantMapProperty\nsrc/tiled/variantmapproperty.h"]
    VLP["VariantListProperty"]
    ClP["ClassProperty"]
    PTE["PropertyTypesEditor\nsrc/tiled/propertytypeseditor.h"]
    DOC["Document / MapDocument"]
    OBJ["Object (Map, Layer, MapObject, Tile...)"]

    PW --> PV
    PW --> GP
    GP --> OP
    GP --> CP
    CP --> VMP
    VMP --> VLP
    VMP --> ClP
    PV --> GP
    DOC --> OBJ
    OBJ --> OP
    OBJ --> CP
    PTE --> VMP
```

Sources: [src/tiled/propertieswidget.h:1-130](), [src/tiled/propertiesview.h:1-200](), [src/tiled/variantmapproperty.h:1-205]()

---

## Property Class Hierarchy

The entire property tree is built from subclasses of `Property`, defined in `propertiesview.h`.

**Property type hierarchy**

```mermaid
classDiagram
    class Property {
        +name() QString
        +toolTip() QString
        +isEnabled() bool
        +isDimmed() bool
        +isModified() bool
        +isSelected() bool
        +actions() Actions
        +createLabel(level, parent) QWidget
        +createEditor(parent) QWidget*
        +addContextMenuActions(menu)
    }
    class GroupProperty {
        +isExpanded() bool
        +setExpanded(bool)
        +addProperty(Property*)
        +insertProperty(int, Property*)
        +deleteProperty(Property*)
        +subProperties() QList~Property~
        +selectedSubProperties() QList~Property~
        +expandAll()
        +collapseAll()
    }
    class PropertyTemplate~Type~ {
        +value() Type
        +setValue(Type)
    }
    class StringProperty
    class MultilineStringProperty
    class UrlProperty
    class IntProperty
    class FloatProperty
    class BoolProperty
    class PointProperty
    class PointFProperty
    class SizeProperty
    class SizeFProperty
    class RectProperty
    class RectFProperty
    class ColorProperty
    class FontProperty
    class QtAlignmentProperty
    class BaseEnumProperty {
        +setEnumData(EnumData)
        +setEnumNames(QStringList)
        +setFlags(bool)
    }
    class EnumProperty~Enum~
    class Separator
    class VariantMapProperty
    class VariantListProperty
    class ClassProperty
    class AddValueProperty

    Property <|-- GroupProperty
    Property <|-- PropertyTemplate
    Property <|-- Separator
    GroupProperty <|-- VariantMapProperty
    GroupProperty <|-- VariantListProperty
    GroupProperty <|-- ClassProperty
    PropertyTemplate <|-- StringProperty
    StringProperty <|-- MultilineStringProperty
    PropertyTemplate <|-- UrlProperty
    PropertyTemplate <|-- IntProperty
    PropertyTemplate <|-- FloatProperty
    PropertyTemplate <|-- BoolProperty
    PropertyTemplate <|-- PointProperty
    PropertyTemplate <|-- PointFProperty
    PropertyTemplate <|-- SizeProperty
    PropertyTemplate <|-- SizeFProperty
    PropertyTemplate <|-- RectProperty
    PropertyTemplate <|-- RectFProperty
    PropertyTemplate <|-- ColorProperty
    PropertyTemplate <|-- FontProperty
    PropertyTemplate <|-- QtAlignmentProperty
    IntProperty <|-- BaseEnumProperty
    BaseEnumProperty <|-- EnumProperty
    Property <|-- AddValueProperty
```

Sources: [src/tiled/propertiesview.h:44-551]()

### Key `Property` Concepts

| Concept | Description |
|---|---|
| `DisplayMode` | Controls how the property row is rendered: `Default`, `NoLabel`, `Header`, `Separator`, `ChildrenOnly` |
| `Action` flags | Bitmask: `Reset`, `Remove`, `Add`, `AddDisabled`, `Select` — controls which action buttons appear per row |
| `dimmed` | Property exists only as a suggestion (e.g., class default not yet overridden) |
| `modified` | Property overrides a class/template default; renders the label bold |
| `selected` | Property row is selected (for copy/paste/rename operations) |

`PropertyTemplate<Type>` stores `get` and `set` as `std::function` callbacks, so the property itself holds no state. The callbacks reach back into the underlying document model.

Sources: [src/tiled/propertiesview.h:56-139](), [src/tiled/propertiesview.h:262-283]()

---

## PropertiesView

`PropertiesView` (in `propertiesview.h`) is a `QScrollArea` that holds the rendered property tree.

### Widget Creation

`setRootProperty(GroupProperty *root)` triggers a full rebuild of the visible widget tree. For each `Property` in the tree, `PropertiesView` calls `createPropertyWidgets()`, which assembles a row widget containing:

- **Label** — from `property->createLabel(level, parent)`, returns a `PropertyLabel`
- **Editor** — from `property->createEditor(parent)`, returns a type-specific widget
- **Action buttons** — Reset, Remove, Add `QToolButton` instances (only shown when relevant actions are set)

Children of a `GroupProperty` are placed inside a collapsible `children` widget that is shown or hidden via `setPropertyChildrenExpanded()`.

**PropertiesView widget composition per property row**

```mermaid
graph LR
    Row["rowWidget\nQWidget"]
    Label["label\nPropertyLabel"]
    Editor["editor\ntype-specific QWidget"]
    Reset["resetButton\nQToolButton"]
    Remove["removeButton\nQToolButton"]
    Add["addButton\nQToolButton"]
    Children["children\nQWidget (for GroupProperty)"]

    Row --> Label
    Row --> Editor
    Row --> Reset
    Row --> Remove
    Row --> Add
    Row --> Children
```

The internal `PropertyWidgets` struct [src/tiled/propertiesview.h:594-604]() tracks all these widgets per property for update and deletion.

### Keyboard Navigation and Selection

`PropertiesView` installs itself as an event filter on all child widgets. Key press events trigger `focusNextPrevProperty()` to move keyboard focus between rows. `Tab`/`Shift+Tab` move between label and editor within a row.

`setSelectedProperties()` and `selectedProperties()` support multi-selection for bulk operations (copy, paste, delete) in `PropertiesWidget`.

Sources: [src/tiled/propertiesview.h:556-640](), [src/tiled/propertiesview.cpp:1-100]()

---

## PropertiesWidget

`PropertiesWidget` (`propertieswidget.h`) is the top-level dock widget. It owns a `PropertiesView` and a toolbar with Add, Remove, and Rename actions.

**Responsibilities:**

- Listens to `Document::currentObjectChanged` to rebuild the displayed property tree
- Creates the appropriate `ObjectProperties` subclass and a `CustomProperties` group for the selected object
- Implements clipboard operations: `cut()`, `copy()`, `paste()`
- Handles the Add Property flow via `AddValueProperty` and `showAddValueProperty()`
- Shows a context menu with rename, remove, and copy actions

### Document Connection Flow

```mermaid
sequenceDiagram
    participant Doc as "Document"
    participant PW as "PropertiesWidget"
    participant PV as "PropertiesView"
    participant OP as "ObjectProperties subclass"
    participant CP as "CustomProperties"

    Doc->>PW: "currentObjectChanged(Object*)"
    PW->>PW: "currentObjectChanged()"
    PW->>OP: "new MapProperties / LayerProperties / ..."
    PW->>CP: "new CustomProperties"
    PW->>PV: "setRootProperty(mRootProperty)"
    PV->>PV: "createPropertyWidgets() for all properties"
```

Sources: [src/tiled/propertieswidget.h:47-130](), [src/tiled/propertieswidget.cpp:480-564]()

---

## Object-Specific Property Groups

Each selectable object type has a dedicated `ObjectProperties` subclass defined in `propertieswidget.cpp`. All extend `ObjectProperties`, which extends `GroupProperty` and holds a reference to the `Document` and `Object`.

| Class | Object Type | Notable Properties |
|---|---|---|
| `MapProperties` | `Map` | Orientation, size, tile size, hex side length, stagger axis/index, parallax origin, layer data format, background color |
| `LayerProperties` | `Layer` | ID (read-only), name, visible, locked, opacity, tint color, offset, parallax factor, blend mode |
| `TileLayerProperties` | `TileLayer` | (inherits `LayerProperties`) |
| `ObjectGroupProperties` | `ObjectGroup` | Draw order, color; inherits `LayerProperties` |
| `ImageLayerProperties` | `ImageLayer` | Image source, repeat X/Y, transparent color; inherits `LayerProperties` |
| `GroupLayerProperties` | `GroupLayer` | (inherits `LayerProperties`) |
| `MapObjectProperties` | `MapObject` | ID, template, name, type/class, position, size, rotation, tile flip, text properties |
| `TileProperties` | `Tile` | ID, width, height, tile image source (or `TilesetImageProperty`) |
| `TilesetProperties` | `Tileset` | Name, object alignment, tile offset, tile render size, fill mode, orientation, columns, image, transformation flags |
| `WangSetProperties` | `WangSet` | Name, type (Corner/Edge/Mixed) |
| `WangColorProperties` | `WangColor` | Name, color, probability |

Each subclass connects to `Document::changed` to update only the specific `Property` objects that correspond to the changed field, emitting `valueChanged()` on them rather than doing a full rebuild.

Example: `MapProperties::onChanged()` in [src/tiled/propertieswidget.cpp:897-947]() responds to `MapChangeEvent::property` and emits `valueChanged()` on precisely the affected property object.

### Enum Properties

Many properties use the typed `EnumProperty<Enum>` template, which calls the specialized `enumData<Enum>()` function to populate names and optional icons. The specializations for all Tiled enums are registered at the top of `propertieswidget.cpp`:

| Enum | Values |
|---|---|
| `Map::Orientation` | Orthogonal, Isometric, Oblique, Staggered, Hexagonal |
| `Map::LayerDataFormat` | CSV, XML, Base64, Base64Gzip, Base64Zlib, Base64Zstandard |
| `Map::RenderOrder` | Right Down, Right Up, Left Down, Left Up |
| `Map::StaggerAxis` | X, Y |
| `Map::StaggerIndex` | Odd, Even |
| `Tileset::Orientation` | Orthogonal, Isometric |
| `Tileset::TileRenderSize` | Tile Size, Map Grid Size |
| `Tileset::FillMode` | Stretch, Preserve Aspect Ratio |
| `ObjectGroup::DrawOrder` | Top Down, Manual |
| `WangSet::Type` | Corner, Edge, Mixed (with icons) |
| `BlendMode` | Normal, Add, Multiply, Screen, Overlay, ... |

Sources: [src/tiled/propertieswidget.cpp:69-235](), [src/tiled/propertieswidget.cpp:707-1019]()

---

## Custom Properties: VariantMapProperty

`VariantMapProperty` (`variantmapproperty.h`) is a `GroupProperty` whose child properties are generated at runtime from a `QVariantMap`. It is the backbone of user-defined custom properties.

### `setValue(QVariantMap value, QVariantMap suggestions)`

- `value` — the actual properties set on the object
- `suggestions` — properties suggested by the object's class type (shown dimmed if not overridden)

The method merges both maps and for each entry calls `createOrUpdateProperty()`. If the property type has changed, the old child property is deleted and recreated. Otherwise the existing widget is kept and `valueChanged()` is emitted on it.

**VariantMapProperty createProperty() dispatch**

```mermaid
flowchart TD
    Start["createProperty(path, get, set)"]
    TypeCheck{"value.userType()"}
    List["QMetaType::QVariantList\n→ VariantListProperty"]
    File["filePathTypeId()\n→ UrlProperty"]
    ObjRef["objectRefTypeId()\n→ ObjectRefProperty"]
    PV["propertyValueId()"]
    PT{"propertyType→type"}
    Class["PT_Class\n→ ClassProperty"]
    Enum["PT_Enum\n→ BaseEnumProperty"]
    Variant["else\n→ createVariantProperty()"]
    UnknownType["PT_Invalid\n→ (skipped)"]

    Start --> TypeCheck
    TypeCheck --> List
    TypeCheck --> File
    TypeCheck --> ObjRef
    TypeCheck --> PV
    TypeCheck --> Variant
    PV --> PT
    PT --> Class
    PT --> Enum
    PT --> UnknownType
```

The `createVariantProperty()` free function (declared in `propertiesview.h`) handles the remaining built-in Qt types: `bool`, `int`, `double`, `QString`, `QColor`, `QPoint`, `QPointF`, `QSize`, `QSizeF`, `QRect`, `QRectF`, `QFont`.

Sources: [src/tiled/variantmapproperty.cpp:203-297](), [src/tiled/variantmapproperty.cpp:139-180]()

### `CustomProperties` (inner class)

`CustomProperties` in `propertieswidget.cpp` extends both `VariantMapProperty` and `MapDocumentContext`. It:

- Connects to `Document::propertyAdded`, `propertyRemoved`, `propertyChanged`, `propertiesChanged` signals to call `refresh()` when the object's properties change
- Overrides `propertyTypesChanged()` to call `refresh()` when custom types are updated
- On `memberValueChanged`, routes the change to `ChangeProperty` undo commands via `setPropertyValue()`

Sources: [src/tiled/propertieswidget.cpp:480-564]()

---

## VariantListProperty

`VariantListProperty` is a `GroupProperty` driven by a `QVariantList`. Each list entry becomes a numbered child property named `[0]`, `[1]`, etc.

Its `createEditor()` returns a `ListEdit` widget, which shows a summary label (e.g., "3 items") and an **Add** drop-down. The drop-down is populated by `possiblePropertyValues()`, returning options based on the containing `ClassPropertyType` (accessed through `ClassMembersView::currentEditedClassType()`).

Mutation methods:
- `addValue(QVariant)` — appends an element
- `removeValueAt(int)` / `removeValuesAt(QList<int>)` — removes by index
- `insertValuesAt(int, QVariantList)` — inserts at a position

All mutations call `mSet` (the write-back function) then call `setValue(mGet())` to re-sync the child property tree.

Sources: [src/tiled/variantmapproperty.h:135-168](), [src/tiled/variantmapproperty.cpp:501-647]()

---

## ClassProperty

`ClassProperty` is a `GroupProperty` representing a single `ClassPropertyType` value. It is created by `createProperty()` when a `PropertyValue` wraps a class type.

Its constructor calls `createMembers(classType)`, which iterates `classType.members` and creates a child `Property` for each member using `createProperty()` recursively. Each member's "Reset" action (via `resetRequested`) sets that member's value to `QVariant()`, reverting it to the class default.

Sources: [src/tiled/variantmapproperty.cpp:453-498]()

---

## AddValueProperty

`AddValueProperty` creates a special row at the end of a property group used to add a new custom property or class member. It contains:

- A `LineEdit` for the property name
- A type-selector `ComboBox`

When the user presses Enter or clicks the confirm button, it emits `addRequested`. The parent handler (either `PropertiesWidget` or `PropertyTypesEditor`) reads `name()` and `value()` from the `AddValueProperty` and creates the real property.

Sources: [src/tiled/variantmapproperty.h:175-203]()

---

## PropertyTypesEditor

`PropertyTypesEditor` (`propertytypeseditor.h`) is a `QDialog` that allows users to define and manage custom property types (enums and classes). It is shown via **Edit → Custom Property Types**.

**Structure:**

| Panel | Contents |
|---|---|
| Left: Type list | `QTreeView` backed by `PropertyTypesModel`; toolbar with Add Enum, Add Class, Remove |
| Right: Details | `QFormLayout` (`mDetailsLayout`) filled dynamically based on selected type |

For **Enum** types, the details panel shows:
- Name edit
- Storage type combo box (int or string)
- "Values as flags" checkbox
- `QTreeView` (`mValuesView`) backed by `QStringListModel` for the value list

For **Class** types, the details panel shows:
- Name edit
- Color button
- "Use as property" checkbox
- "Draw fill" checkbox
- "Class of" popup button — opens a `QFrame` popup with checkboxes for `MapClass`, `LayerClass`, `MapObjectClass`, `TileClass`, `TilesetClass`, `WangColorClass`, `WangSetClass`
- `ClassMembersView` (a `PropertiesView` subclass) displaying a `VariantMapProperty` (`mMembersProperty`) for the class members

`ClassMembersView` extends `PropertiesView` to carry a `currentEditedClassType` pointer, enabling `VariantListProperty` editors to know which class they belong to for the Add Value menu.

Changes are applied immediately: `applyPropertyTypes()` calls `Preferences::instance()->emitPropertyTypesChanged()` and saves the project file.

**PropertyTypesEditor data flow**

```mermaid
sequenceDiagram
    participant User
    participant PTE as "PropertyTypesEditor"
    participant PTM as "PropertyTypesModel"
    participant VMP as "VariantMapProperty (mMembersProperty)"
    participant Prefs as "Preferences"
    participant Proj as "Project"

    User->>PTE: "Add Class / Rename / Add Member"
    PTE->>PTM: "addNewPropertyType() / setData()"
    PTM->>PTE: "dataChanged / nameChanged"
    PTE->>Prefs: "emitPropertyTypesChanged()"
    Prefs->>VMP: "propertyTypesChanged() → refresh"
    PTE->>Proj: "project.save()"
```

Sources: [src/tiled/propertytypeseditor.h:60-185](), [src/tiled/propertytypeseditor.cpp:117-405]()

---

## Editor Widgets

All editor widgets are defined in `propertyeditorwidgets.h/cpp`. They are purpose-built to integrate cleanly into the `PropertiesView`:

| Widget | Base | Purpose |
|---|---|---|
| `Slider` | `QSlider` | Ignores wheel events when unfocused |
| `LineEdit` | `QLineEdit` | Does not steal global Undo/Redo shortcuts |
| `ComboBox` | `QComboBox` | No wheel-focus, no undo override, emits `returnPressed` |
| `SpinBox` | `ExpressionSpinBox` | Full integer range, minimal width hint |
| `DoubleSpinBox` | `ExpressionDoubleSpinBox` | 9 decimal places, strips trailing zeros |
| `SizeEdit` | `QWidget` | Two `SpinBox` (W/H) in `PairwiseWrappingLayout` |
| `SizeFEdit` | `QWidget` | Two `DoubleSpinBox` (W/H) |
| `PointEdit` | `QWidget` | Two `SpinBox` (X/Y) |
| `PointFEdit` | `QWidget` | Two `DoubleSpinBox` (X/Y) |
| `RectEdit` | `QWidget` | Four `SpinBox` (X/Y/W/H) |
| `RectFEdit` | `QWidget` | Four `DoubleSpinBox` |
| `ColorEdit` | `LineEdit` | Hex text field + color icon action + `QColorDialog` picker |
| `ElidingLabel` | `QLabel` | Elides text, shows full text as tooltip |
| `PropertyLabel` | `ElidingLabel` | Draws branch indicator, toggles expand on click |
| `PropertyWidget` | `QWidget` | Selection highlight + focus rectangle for a property row |

`PairwiseWrappingLayout` is a private `QLayout` subclass that arranges label/widget pairs either two-per-row or one-per-row depending on available width. It is used by `SizeEdit`, `PointEdit`, `RectEdit`, and their `F` (float) variants.

Sources: [src/tiled/propertyeditorwidgets.h:40-428](), [src/tiled/propertyeditorwidgets.cpp:48-212]()

---

## Property State Signals

The `Property` base class uses Qt signals throughout to keep editors synchronized without polling:

| Signal | Emitted When |
|---|---|
| `valueChanged()` | The underlying value was changed from outside the editor |
| `nameChanged(QString)` | The property's display name was changed |
| `toolTipChanged(QString)` | Tooltip text changed |
| `enabledChanged(bool)` | Property was enabled or disabled |
| `dimmedChanged(bool)` | Dimmed state changed |
| `modifiedChanged(bool)` | Modified (bold) state changed |
| `selectedChanged(bool)` | Selection state changed |
| `actionsChanged(Actions)` | Action button set changed |
| `resetRequested()` | User clicked the Reset button |
| `removeRequested()` | User clicked the Remove button |
| `addRequested(bool)` | User clicked the Add button |

Each `createEditor()` implementation subscribes to `valueChanged()` to sync the editor widget, and connects editor widget signals back to `setValue()` to write back through the `set` callback into the undo stack.

Sources: [src/tiled/propertiesview.h:109-140](), [src/tiled/propertiesview.cpp:47-103]()

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/documentmanager.cpp
- src/tiled/documentmanager.h
- src/tiled/mainwindow.cpp
- src/tiled/mainwindow.h
- src/tiled/mainwindow.ui
- src/tiled/preferences.cpp
- src/tiled/preferences.h
- src/tiled/preferencesdialog.cpp
- src/tiled/preferencesdialog.h
- src/tiled/preferencesdialog.ui

</details>



The Preferences System in Tiled provides a mechanism for storing, retrieving, and modifying user settings. This system enables persistent configuration across application sessions and offers a consistent interface for all components of the application to access user preferences.

## Core Architecture

The Preferences System is built on top of Qt's `QSettings` framework but provides a specialized interface tailored to Tiled's needs. It follows the singleton pattern, ensuring that all parts of the application work with the same configuration instance.

Two distinct preference template types exist alongside the main `Preferences` class:
- **`Preference<T>`** — application-wide settings backed by `QSettings`
- **`SessionOption<T>`** — per-session settings that can change per project session

**Class relationships in the Preferences System**

```mermaid
classDiagram
    class QSettings {
        +value(key, defaultValue) QVariant
        +setValue(key, value) void
        +contains(key) bool
    }
    
    class Preferences {
        -mInstance Preferences*
        -mPortable bool
        -mObjectTypesFile QString
        -mStartupProject QString
        -mStartupSession QString
        +instance() Preferences*
        +deleteInstance() void
        +get(key, defaultValue) T
        +showGrid() bool
        +setShowGrid(bool) void
        +layerDataFormat() Map_LayerDataFormat
        +exportOptions() ExportOptions
        +dataLocation() QString
        +configLocation() QString
        +initialize() void
    }
    
    class PreferencesDialog {
        -mUi Ui_PreferencesDialog*
        -mLanguages QStringList
        +fromPreferences() void
        +languageSelected(index) void
        +styleComboChanged() void
        +retranslateUi() void
    }
    
    class PreferenceT["Preference~T~"] {
        -mKey const_char*
        -mDefault T
        +get() T
        +set(value) void
        +operatorT() T
        +operatorAssign(value) Preference
    }
    
    class SessionOptionT["SessionOption~T~"] {
        +onChange(callback) iterator
        +unregister(it) void
        +operatorT() T
        +operatorAssign(value) SessionOption
    }
    
    QSettings <|-- Preferences
    Preferences <-- PreferencesDialog : "reads/writes via instance()"
    Preferences <-- PreferenceT : "accesses via instance()"
    Preferences ..> SessionOptionT : "parallel per-session mechanism"
```

Sources: [src/tiled/preferences.h:34-281](), [src/tiled/preferences.cpp:38-58](), [src/tiled/preferencesdialog.h:37-59](), [src/tiled/mainwindow.cpp:111-115]()

## Preferences Storage and Access

Tiled's preferences are stored using either a system-dependent location (managed by Qt) or in a portable mode using a local `tiled.ini` file. The preference system supports various data types including boolean flags, integers, colors, font settings, and more complex types through Qt's variant system.

### Storage Locations

```mermaid
flowchart LR
    subgraph "Storage Locations"
        AppConfig["System App Config\n(QStandardPaths::AppConfigLocation)"]
        AppData["System App Data\n(QStandardPaths::AppDataLocation)"]
        PortableIni["Portable tiled.ini\n(application directory)"]
        PortableData["Portable data directory\n(next to tiled.ini)"]
    end
    
    subgraph "Preferences Object"
        PrefInstance["Preferences singleton"]
    end
    
    subgraph "Mode Decision"
        IsPortable{"Is Portable?"}
    end
    
    PrefInstance --> IsPortable
    IsPortable -- "Yes" --> PortableIni
    IsPortable -- "No" --> AppConfig
    
    PrefInstance -- "dataLocation()" --> IsPortable
    IsPortable -- "Yes" --> PortableData
    IsPortable -- "No" --> AppData
```

Sources: [src/tiled/preferences.cpp:43-51](), [src/tiled/preferences.cpp:757-777]()

### Core Accessor Pattern

The Preferences class provides two main patterns for accessing preference values:

1. **Direct accessors**: Specialized getter/setter methods for specific preferences
2. **Generic template accessor**: The `get<T>()` method for type-safe access to any preference

```mermaid
sequenceDiagram
    participant Component as "Tiled Component"
    participant Prefs as "Preferences"
    participant QSettings as "QSettings (parent)"
    
    Component->>Prefs: bool showGrid = showGrid()
    Prefs->>QSettings: value("Interface/ShowGrid", true)
    QSettings-->>Prefs: QVariant
    Prefs-->>Component: bool
    
    Component->>Prefs: setShowGrid(true)
    Prefs->>QSettings: setValue("Interface/ShowGrid", true)
    Prefs->>Component: emit showGridChanged(true)
    
    Component->>Prefs: get<QColor>("Interface/GridColor", Qt::black)
    Prefs->>QSettings: value("Interface/GridColor", Qt::black)
    QSettings-->>Prefs: QVariant
    Prefs-->>Component: QColor
```

Sources: [src/tiled/preferences.h:175-177](), [src/tiled/preferences.cpp:138-141](), [src/tiled/preferences.cpp:310-314]()

## Preference&lt;T&gt; Template Class

In addition to the core `Preferences` class, Tiled provides a template class `Preference<T>` [src/tiled/preferences.h:284-315]() that simplifies module-level access to specific settings. Each instance is constructed with a settings key string and an optional default value.

The template provides:
- Implicit conversion to `T` via `operator T()`, which calls `Preferences::instance()->get<T>(mKey, mDefault)`
- Assignment via `operator=`, which calls `Preferences::instance()->setValue(...)` directly

This pattern is used for persistent, application-wide settings such as window geometry. For example, `mainwindow.cpp` defines several of these at file scope inside a `preferences` namespace [src/tiled/mainwindow.cpp:111-115]().

## SessionOption&lt;T&gt; Template Class

`SessionOption<T>` is a parallel mechanism for settings that are scoped to the current session (typically per-project). Unlike `Preference<T>`, `SessionOption<T>` supports change callbacks via `onChange()` and `unregister()`.

The `bindToOption` helper function in `mainwindow.cpp` [src/tiled/mainwindow.cpp:198-216]() demonstrates the session option pattern: it synchronizes a checkable `QAction` with a `SessionOption<bool>`, keeping both in sync bidirectionally. Examples of session-scoped options include `AutomappingManager::automappingWhileDrawing` and `MapScene::enableWorlds` [src/tiled/mainwindow.cpp:432-433]().

| Feature | `Preference<T>` | `SessionOption<T>` |
|---|---|---|
| Storage | `QSettings` (global) | Session file (per project) |
| Change callbacks | No (use `Preferences` signals) | Yes (`onChange` / `unregister`) |
| Scope | Application-wide | Per-session / per-project |
| Typical use | UI geometry, style, language | View toggles, world state |

Sources: [src/tiled/preferences.h:284-315](), [src/tiled/mainwindow.cpp:111-115](), [src/tiled/mainwindow.cpp:198-216](), [src/tiled/mainwindow.cpp:432-433]()

## Categories of Preferences

Tiled's preferences are organized into several logical categories:

| Category | Key Prefix | Examples | Description |
|----------|------------|----------|-------------|
| Interface | "Interface/" | ShowGrid, GridColor, Language | Visual and UI settings |
| Storage | "Storage/" | LayerDataFormat, SafeSavingEnabled | File handling preferences |
| Export | "Export/" | EmbedTilesets, DetachTemplateInstances | Options for exporting maps |
| Startup | "Startup/" | RestorePreviousSession | Application startup behavior |
| Install | "Install/" | FirstRun, RunCount, CheckForUpdates | Installation and update settings |
| Project | "Project/" | RecentProjects, LastSession | Project-related preferences |
| Plugins | "Plugins/" | Enabled, Disabled | Plugin state management |

Sources: [src/tiled/preferences.cpp:138-543]()

## Preference Change Notifications

The Preferences class implements the Observer pattern through Qt's signals and slots mechanism. Components can connect to specific signals to be notified when preference values change.

```mermaid
sequenceDiagram
    participant UI as "UI Component"
    participant Prefs as "Preferences"
    participant Consumer as "Map Component"
    
    UI->>Prefs: setShowGrid(true)
    Prefs->>Prefs: setValue("Interface/ShowGrid", true)
    Prefs->>Consumer: emit showGridChanged(true)
    Consumer->>Consumer: update rendering
```

Sources: [src/tiled/preferences.h:214-252](), [src/tiled/preferences.cpp:310-314]()

## Preferences Dialog

`PreferencesDialog` [src/tiled/preferencesdialog.h:37-59]() is a `QDialog` subclass opened from `MainWindow::openPreferences()` via the **Edit → Preferences** menu action. It reads initial state in `fromPreferences()` and connects each widget directly to a setter on `Preferences::instance()`.

**`PreferencesDialog` tab structure and key widgets**

```mermaid
flowchart TD
    PrefsDialog["PreferencesDialog\n(preferencesdialog.cpp)"]
    
    subgraph "generalTab"
        SaveLoad["saveAndLoadGroupBox\n(reloadTilesetImages, restoreSession,\nsafeSaving, exportOnSave)"]
        Export["exportGroupBox\n(embedTilesets, detachTemplateInstances,\nresolveObjectTypesAndProperties, minimizeOutput)"]
        Updates["crashReportingAndUpdates\n(displayNewsCheckBox, displayNewVersionCheckBox,\nsendCrashReports)"]
    end
    
    subgraph "interfaceTab"
        InterfaceSettings["interfaceGroupBox\n(languageCombo, gridColor, backgroundFadeColor,\ngridFine, gridMajorX, gridMajorY, objectLineWidth, openGL)"]
        Behavior["updatesGroupBox\n(objectSelectionBehaviorCombo,\npreciseTileObjectSelection, wheelZoomsByDefault,\nautoScrolling, smoothScrolling, duplicateAddsCopy)"]
    end
    
    subgraph "keyboardTab"
        Keyboard["ShortcutSettingsPage\n(keyboard shortcut editor)"]
    end
    
    subgraph "updatesTab (Theme)"
        ThemeSettings["themeGroupBox\n(styleCombo, baseColor, selectionColor)"]
        FontSettings["fontGroupBox\n(fontComboBox, fontSize)"]
    end
    
    subgraph "pluginsTab"
        Plugins["pluginList (PluginListModel)\nextensionsPathEdit"]
    end
    
    PrefsDialog --> generalTab
    PrefsDialog --> interfaceTab
    PrefsDialog --> keyboardTab
    PrefsDialog --> updatesTab
    PrefsDialog --> pluginsTab
    
    generalTab --> SaveLoad
    generalTab --> Export
    generalTab --> Updates
    
    interfaceTab --> InterfaceSettings
    interfaceTab --> Behavior
    
    keyboardTab --> Keyboard
    updatesTab --> ThemeSettings
    updatesTab --> FontSettings
    pluginsTab --> Plugins
```

The dialog applies changes immediately — there is no apply/cancel cycle. Closing it with the **Close** button (`QDialogButtonBox::Close`) leaves all changes in effect.

Sources: [src/tiled/preferencesdialog.ui:21-637](), [src/tiled/preferencesdialog.cpp:41-184](), [src/tiled/preferencesdialog.h:37-59]()

## Initialization and Default Values

When the Preferences system initializes, it sets up default values for preferences that haven't been set yet. This ensures that all components can safely access preference values without checking for their existence first.

```mermaid
sequenceDiagram
    participant App as "Application"
    participant Prefs as "Preferences"
    participant TilesetMgr as "TilesetManager"
    participant PluginMgr as "PluginManager"
    
    App->>Prefs: instance()
    alt First call
        Prefs->>Prefs: new Preferences()
        Prefs->>Prefs: initialize()
        Prefs->>Prefs: Create data directory if needed
        Prefs->>TilesetMgr: setReloadTilesetsOnChange()
        Prefs->>TilesetMgr: setAnimateTiles()
        Prefs->>PluginMgr: setPluginState() for enabled/disabled plugins
        Prefs->>Prefs: Track usage information (runCount, etc.)
    end
    Prefs-->>App: Preferences instance
```

Sources: [src/tiled/preferences.cpp:81-136]()

## Common Preference Usage Patterns

There are four main patterns for how preferences are used throughout Tiled:

1. **Direct singleton access**: Components call `Preferences::instance()` and use typed getters like `showGrid()`, `gridColor()`, etc.
2. **Signal connections**: Components connect to `Preferences` signals such as `showGridChanged(bool)` or `gridColorChanged(QColor)` to react when values change. See [src/tiled/preferences.h:220-260]() for the full signal list.
3. **Initial setup**: Components read preference state at construction time. For example, `MainWindow` reads `preferences->showGrid()` and `preferences->snapToGrid()` during initialization to configure menu actions [src/tiled/mainwindow.cpp:420-429]().
4. **`Preference<T>` file-scope variables**: Module-level constants that provide typed read/write access to a specific key without going through typed methods.
5. **`bindToOption` + `SessionOption<T>`**: A helper that bidirectionally binds a `QAction` to a `SessionOption<bool>`, used for per-session toggle states [src/tiled/mainwindow.cpp:198-216]().

**How `MainWindow` wires UI actions to `Preferences` setters**

```mermaid
sequenceDiagram
    participant "QAction (toggled)" as action
    participant "MainWindow" as mw
    participant "Preferences::instance()" as prefs
    participant "Subscriber" as sub

    mw->>action: "connect toggled → setShowGrid()"
    action->>prefs: "setShowGrid(true)"
    prefs->>prefs: "setValue(Interface/ShowGrid, true)"
    prefs->>sub: "emit showGridChanged(true)"
    sub->>sub: "update rendering"
```

Sources: [src/tiled/mainwindow.cpp:555-576](), [src/tiled/mainwindow.cpp:420-429](), [src/tiled/mainwindow.cpp:198-216](), [src/tiled/preferences.cpp:310-314](), [src/tiled/preferencesdialog.cpp:86-111]()

## Integration with Other Systems

`Preferences` acts as a coordination point that propagates settings changes into dependent subsystems during both initialization and runtime.

**How `Preferences` propagates settings into subsystems**

```mermaid
flowchart TD
    Prefs["Preferences\n(preferences.cpp)"]
    Session["Session\n(session.cpp)"]
    TilesetMgr["TilesetManager\n(tilesetmanager.cpp)"]
    PluginMgr["PluginManager\n(pluginmanager.cpp)"]
    SaveFile["SaveFile\n(savefile.cpp)"]
    LangMgr["LanguageManager\n(languagemanager.cpp)"]
    DocMgr["DocumentManager\n(documentmanager.cpp)"]
    
    Prefs -- "addRecentFile() → Session::current()" --> Session
    Prefs -- "setReloadTilesetsOnChange()" --> TilesetMgr
    Prefs -- "setAnimateTiles()" --> TilesetMgr
    Prefs -- "setPluginState()" --> PluginMgr
    Prefs -- "setSafeSavingEnabled()" --> SaveFile
    Prefs -- "installTranslators() via setLanguage()" --> LangMgr
    Prefs -- "aboutToSwitchSession → updateSession()" --> DocMgr
```

`DocumentManager` connects to `Preferences::aboutToSwitchSession` to save the current open-document state before a session switch [src/tiled/documentmanager.cpp:151-152]().

Sources: [src/tiled/preferences.cpp:96-110](), [src/tiled/preferences.cpp:513-518](), [src/tiled/preferences.cpp:598-602](), [src/tiled/documentmanager.cpp:151-152]()

## Preference Types and Validation

Tiled's preference system handles various types of preferences, each with specific validation and conversion logic:

| Type | Example Preference | Notes |
|------|-------------------|-------|
| Boolean | showGrid, safeSavingEnabled | Simple toggle settings |
| Integer | gridFine, runCount | Numeric settings, sometimes with ranges |
| Double | objectLineWidth | Floating-point values |
| String | language, objectTypesFile | Text settings |
| Color | gridColor, selectionColor | Stored as color names |
| Enum | applicationStyle, objectLabelVisibility | Stored as integers |
| Font | customFont | Complex type handling |
| Size/Point | gridMajor | Multi-dimensional values |
| Date | firstRun, donationReminderTime | Stored as ISO date strings |
| StringList | recentProjects | Lists of string values |

Each preference accessor method in the Preferences class handles the appropriate conversions between the stored QVariant and the typed interface exposed to the application.

Sources: [src/tiled/preferences.cpp:138-543]()

---

# Page: UI Styling

# UI Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/colorbutton.cpp
- src/tiled/colorbutton.h
- src/tiled/stylehelper.cpp
- src/tiled/stylehelper.h
- src/tiled/tiledproxystyle.cpp
- src/tiled/tiledproxystyle.h
- src/tiled/utils.cpp
- src/tiled/utils.h

</details>



This page covers the visual styling subsystem in Tiled: the custom Qt style (`TiledProxyStyle`), the style lifecycle manager (`StyleHelper`), the `ColorButton` widget, and the `Utils` namespace utilities for DPI scaling, icon management, and geometry helpers. For the user-facing preferences that control which style is active, see the Preferences System [3.4]().

---

## Overview

Tiled supplements Qt's built-in styles with its own theming layer. Users can select between three modes: the system default, the plain Fusion style, or the Tiled-customized style. In the latter two cases, a custom palette is generated from a user-chosen base color and selection color. The `StyleHelper` singleton owns this lifecycle and reacts to preference changes. `TiledProxyStyle` implements the per-widget paint overrides on top of Fusion.

**Style selection flow**

```mermaid
flowchart TD
    Prefs["Preferences\n(applicationStyle,\nbaseColor,\nselectionColor)"]
    SH["StyleHelper::apply()"]
    SP["Preferences::SystemDefaultStyle\n→ platform style + default palette"]
    FP["Preferences::FusionStyle\n→ QStyleFactory::create(fusion)\n+ createPalette()"]
    TP["Preferences::TiledStyle\n→ QStyleFactory::create(fusion)\n+ TiledProxyStyle wrapper\n+ createPalette()"]
    APP["QApplication::setStyle()\nQApplication::setPalette()"]

    Prefs -->|"signal: applicationStyleChanged\nbaseColorChanged\nselectionColorChanged"| SH
    SH --> SP
    SH --> FP
    SH --> TP
    SP --> APP
    FP --> APP
    TP --> APP
```

Sources: [src/tiled/stylehelper.cpp:87-158]()

---

## StyleHelper

`StyleHelper` ([src/tiled/stylehelper.h:33-62]()) is a `QObject` singleton, initialized once at startup via `StyleHelper::initialize()`. It:

- Captures the platform's original style name (`mDefaultStyle`) and palette (`mDefaultPalette`) at construction so they can be restored if the user switches back to the system default.
- Connects to four `Preferences` signals to trigger `apply()` or `applyFont()` when settings change.
- Emits `styleApplied()` after each update so other components can react (e.g., clear cached pixmaps).

### Palette construction

`createPalette()` ([src/tiled/stylehelper.cpp:36-85]()) generates a `QPalette` from two inputs: a window base color and a highlight/selection color. The algorithm:

1. Extracts the HSV components of the window color.
2. Derives `Base`, `AlternateBase`, `Text`, `Light`, `Dark`, `Mid`, and `Midlight` roles by varying the value channel.
3. Sets `Highlight` and `HighlightedText` from the selection color, choosing white or black text depending on gray value.
4. On dark palettes, overrides `Link` / `LinkVisited` with light-sky-blue for readability.

### Font management

`applyFont()` ([src/tiled/stylehelper.cpp:161-174]()) checks `Preferences::useCustomFont()`. If enabled, it saves the current application font in `mDefaultFont` (only on the first call) and calls `QApplication::setFont()`. When the preference is disabled, it restores `mDefaultFont` if it was saved.

Sources: [src/tiled/stylehelper.cpp:87-178](), [src/tiled/stylehelper.h:33-62]()

---

## TiledProxyStyle

`TiledProxyStyle` ([src/tiled/tiledproxystyle.h:27-88]()) extends `QProxyStyle` wrapping a Fusion base style. It overrides specific paint methods to adjust colors, spacing, and shapes for Tiled's UI, particularly for dark palette support.

**Class structure**

```mermaid
classDiagram
    class QProxyStyle {
        +drawPrimitive()
        +drawControl()
        +drawComplexControl()
        +pixelMetric()
        +sizeFromContents()
        +subElementRect()
        +styleHint()
        +standardIcon()
    }
    class TiledProxyStyle {
        -mPalette : QPalette
        -mIsDark : bool
        -mDockClose : QIcon
        -mDockRestore : QIcon
        +TiledProxyStyle(palette, style)
        +setPalette(palette)
        +isDark() bool
        +drawPrimitive()
        +drawControl()
        +drawComplexControl()
        +pixelMetric()
        +sizeFromContents()
        +subElementRect()
        +styleHint()
        +standardIcon()
    }
    QProxyStyle <|-- TiledProxyStyle
```

Sources: [src/tiled/tiledproxystyle.h:27-88]()

### Dark mode detection

The constructor ([src/tiled/tiledproxystyle.cpp:326-334]()) sets `mIsDark` by checking whether the window color's value channel is ≤ 128. `setPalette()` ([src/tiled/tiledproxystyle.cpp:336-340]()) recalculates this whenever the palette changes. Downstream paint routines branch on `mIsDark` to pick appropriate outline and fill colors.

### Overridden elements

| Method | Overridden elements |
|---|---|
| `drawPrimitive` | `PE_FrameGroupBox`, `PE_FrameTabBarBase`, `PE_IndicatorCheckBox`, `PE_IndicatorTabClose`, `PE_PanelButtonCommand` |
| `drawControl` | `CE_Splitter`, `CE_MenuBarEmptyArea`, `CE_MenuItem`, `CE_ToolBar`, `CE_TabBarTabShape`, `CE_TabBarTabLabel`, `CE_ScrollBarAddLine`, `CE_ScrollBarSubLine`, `CE_ScrollBarSlider` |
| `drawComplexControl` | `CC_ScrollBar`, `CC_SpinBox`, `CC_ComboBox` |
| `pixelMetric` | `PM_DefaultFrameWidth`, `PM_TabBarTabHSpace`, scroll bar metrics |
| `sizeFromContents` | `CT_MenuItem`, `CT_ItemViewItem` |
| `subElementRect` | `SE_ItemViewItemText`, `SE_ItemViewItemDecoration`, `SE_ItemViewItemFocusRect` |
| `styleHint` | `SH_ScrollView_FrameOnlyAroundContents` |
| `standardIcon` | `SP_DockWidgetCloseButton`, `SP_TitleBarNormalButton` |

Sources: [src/tiled/tiledproxystyle.cpp:342-621](), [src/tiled/tiledproxystyle.h:37-73]()

### DPI scaling inside the style

`TiledProxyStyle` contains its own local `dpiScaled()` overloads ([src/tiled/tiledproxystyle.cpp:136-165]()) that accept a `QStyleOption *` and read the DPI from `option->fontMetrics.fontDpi()`. This is separate from the application-wide `Utils::dpiScaled()` described below. The base DPI is 96 on all platforms except macOS, where it is 72.

### Pixmap caching

Arrow icons and other repeated graphics are cached via `QPixmapCache` using a key built by `uniqueName()` ([src/tiled/tiledproxystyle.cpp:85-102]()). The key encodes style state flags, direction, active sub-controls, palette cache key, and widget size into a hex string to prevent stale cache hits across palette or DPI changes.

### Dock widget icons

The constructor loads `mDockClose` and `mDockRestore` from embedded resources (`://images/dock-close.png`, `://images/dock-restore.png`). These are returned by `standardIcon()` for `SP_DockWidgetCloseButton` and `SP_TitleBarNormalButton` so that dock close/restore buttons match the custom style.

Sources: [src/tiled/tiledproxystyle.cpp:326-334](), [src/tiled/tiledproxystyle.cpp:85-102](), [src/tiled/tiledproxystyle.cpp:114-120]()

---

## ColorButton

`ColorButton` ([src/tiled/colorbutton.h:33-62]()) is a `QToolButton` subclass that displays the currently selected color as an icon and opens a `QColorDialog` on click.

**Behavior**

- Icon size is set to twice the button icon width in height ratio: `QSize(defaultIconSize * 2, defaultIconSize)`.
- The icon is generated by `Utils::colorIcon()`, which fills a `QPixmap` with the color and draws a semi-transparent border.
- When no valid color is set, the button shows the text `"Not set"` instead of an icon.
- `setShowAlphaChannel(bool)` toggles `QColorDialog::ShowAlphaChannel` in the dialog options.
- On `QEvent::StyleChange`, the icon size is recalculated to match the new style's `PM_ButtonIconSize`.
- Emits `colorChanged(QColor)` whenever the color changes.

`ColorButton` is used in the preferences dialog for base color and selection color, and in property editors for color-type properties.

Sources: [src/tiled/colorbutton.cpp:30-83](), [src/tiled/colorbutton.h:33-62]()

---

## Utils Namespace

The `Utils` namespace ([src/tiled/utils.h](), [src/tiled/utils.cpp]()) is a collection of free functions used throughout the application. The styling-relevant subset is described below.

### DPI scaling

```mermaid
flowchart LR
    S1["Utils::defaultDpi()"] -->|"reads once from\nQGuiApplication::primaryScreen()"| S2["cached int (static local)"]
    S3["Utils::defaultDpiScale()"] -->|"logicalDotsPerInchX / 96.0"| S4["cached qreal (static local)"]
    S5["Utils::dpiScaled(value)"] -->|"value * defaultDpiScale()\n(no-op on macOS)"| S6["scaled value"]
    S5 --> OV1["overload: int"]
    S5 --> OV2["overload: qreal"]
    S5 --> OV3["overload: QSize"]
    S5 --> OV4["overload: QPoint"]
    S5 --> OV5["overload: QRectF"]
    S7["Utils::smallIconSize()"] -->|"dpiScaled(QSize(16,16))"| S8["cached QSize"]
```

Sources: [src/tiled/utils.cpp:378-442](), [src/tiled/utils.h:89-96]()

`defaultDpi()` and `defaultDpiScale()` both compute their result once using a `static` local and cache it for subsequent calls. On macOS, `dpiScaled()` returns the value unchanged because the OS handles scaling independently.

### Icon utilities

| Function | Description |
|---|---|
| `Utils::themeIcon(name)` | Wraps `QIcon::fromTheme()`. On Qt 6.3–6.5.0, applies an application-static `QHash` cache because Qt no longer caches null icons. |
| `Utils::setThemeIcon(t, name)` | Template; calls `themeIcon()` and sets the icon on `t` only on Linux. No-op on Windows/macOS. |
| `Utils::colorIcon(color, size)` | Creates a `QPixmap` filled with `color`, draws a semi-transparent black border, returns as `QIcon`. Used by `ColorButton`. |

Sources: [src/tiled/utils.cpp:269-302](), [src/tiled/utils.h:51-81]()

### Geometry utilities

| Function | Description |
|---|---|
| `Utils::screenRect(widget)` | Returns the available screen geometry for the screen containing `widget`. Uses `QScreen::virtualSiblingAt()`. |
| `Utils::popupGeometry(parent, popupSize)` | Computes the position for a popup below `parent`, flipping above if insufficient space, respecting RTL layout and screen edges. |
| `Utils::restoreGeometry(widget)` | Reads geometry (and, for `QMainWindow`, state) from `Preferences` using the widget's object name as the key. |
| `Utils::saveGeometry(widget)` | Writes geometry (and state) to `Preferences`. |

Sources: [src/tiled/utils.cpp:307-376](), [src/tiled/utils.h:83-87]()

### Zoom keyboard shortcut detection

Three functions inspect `QKeyEvent` values for zoom operations. These are used by map views and other zoomable widgets to handle platform-neutral key bindings.

| Function | Keys matched |
|---|---|
| `Utils::isZoomInShortcut(event)` | `QKeySequence::ZoomIn`, `+`, `=` |
| `Utils::isZoomOutShortcut(event)` | `QKeySequence::ZoomOut`, `-`, `_` |
| `Utils::isResetZoomShortcut(event)` | `Ctrl+0` |

Sources: [src/tiled/utils.cpp:444-474](), [src/tiled/utils.h:98-100]()

### File dialog and filter helpers

| Function | Description |
|---|---|
| `readableImageFormatsFilter()` | Builds a file dialog filter string for all readable image formats plus registered map formats. |
| `writableImageFormatsFilter()` | Builds a filter for writable image formats. |
| `cleanFilterList(filter)` | Extracts the glob patterns from a filter string like `"Images (*.png *.jpg)"`. |
| `fileNameMatchesNameFilter(path, filter)` | Tests a file path against a name filter string. |
| `firstExtension(filter)` | Returns the first extension from a filter string. |

Sources: [src/tiled/utils.cpp:54-143](), [src/tiled/utils.h:40-46]()

### Miscellaneous

- `Utils::addFileManagerActions(menu, fileName)` — adds "Copy File Path" and "Open Containing Folder…" actions to a context menu.
- `Utils::jsonSettingsFormat()` / `Utils::jsonSettings(fileName)` — register and use a JSON-backed `QSettings::Format`.
- `Utils::deleteAllFromLayout(layout)` — recursively removes and deletes all items and their widgets from a layout.
- `Utils::matchingScore(words, string)` / `Utils::matchingRanges(words, string)` — fuzzy string matching used in file picker UI components.

Sources: [src/tiled/utils.cpp:528-603](), [src/tiled/utils.h:102-116]()

---

## Component Relationships

```mermaid
flowchart TD
    Prefs["Preferences\n(applicationStyle, baseColor,\nselectionColor, useCustomFont, customFont)"]
    SH["StyleHelper\n(stylehelper.cpp)"]
    CP["createPalette()\n(stylehelper.cpp:36)"]
    TPS["TiledProxyStyle\n(tiledproxystyle.cpp)"]
    QFS["QStyle (Fusion base)"]
    QApp["QApplication\n::setStyle() / ::setPalette()"]
    CB["ColorButton\n(colorbutton.cpp)"]
    UCI["Utils::colorIcon()"]
    UDS["Utils::dpiScaled()"]
    WidgetsAll["All Tiled Widgets"]

    Prefs -->|"signals"| SH
    SH -->|"calls"| CP
    CP -->|"QPalette"| TPS
    CP -->|"QPalette (FusionStyle)"| QApp
    SH -->|"wraps"| TPS
    TPS -->|"wraps"| QFS
    SH -->|"QApplication::setStyle"| QApp
    QApp -->|"applies to"| WidgetsAll
    CB -->|"Utils::colorIcon()"| UCI
    WidgetsAll -->|"Utils::dpiScaled()\nUtils::smallIconSize()\nUtils::themeIcon()"| UDS
```

Sources: [src/tiled/stylehelper.cpp:108-158](), [src/tiled/tiledproxystyle.cpp:326-340](), [src/tiled/colorbutton.cpp:30-81](), [src/tiled/utils.cpp:378-442]()

---

# Page: Data Model

# Data Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/layer.cpp
- src/libtiled/layer.h
- src/libtiled/map.cpp
- src/libtiled/map.h
- src/libtiled/mapreader.cpp
- src/libtiled/maptovariantconverter.cpp
- src/libtiled/maptovariantconverter.h
- src/libtiled/mapwriter.cpp
- src/libtiled/objectgroup.cpp
- src/libtiled/objectgroup.h
- src/libtiled/tile.cpp
- src/libtiled/tile.h
- src/libtiled/tilelayer.cpp
- src/libtiled/tilelayer.h
- src/libtiled/tileset.cpp
- src/libtiled/tileset.h
- src/libtiled/varianttomapconverter.cpp
- src/libtiled/varianttomapconverter.h
- src/plugins/lua/luaplugin.cpp
- src/plugins/lua/luatablewriter.cpp
- src/plugins/lua/luatablewriter.h
- src/tiled/changemapproperty.h

</details>



This document describes the core data model of the Tiled Map Editor, focusing on how maps, layers, tilesets, and other components are represented internally in the codebase. For information about rendering and visualization of these elements, see [Rendering System](#5).

The Tiled data model is designed to represent various types of 2D tile-based maps, supporting different projections, infinite maps, and complex layer structures.

## Overview

The data model of Tiled is organized in a hierarchical structure with `Map` at the top level, containing layers and tilesets. Each component provides specific functionality and properties for representing different aspects of a tile map.

```mermaid
classDiagram
    class "Map" {
        +tilesets : QVector~SharedTileset~
        +layers : QList~Layer*~
        +orientation : Orientation
        +renderOrder : RenderOrder
        +width, height : int
        +tileWidth, tileHeight : int
        +infinite : bool
    }

    class "Layer" {
        +name : QString
        +x, y : int
        +opacity : qreal
        +visible : bool
        +locked : bool
        +offset : QPointF
        +parallaxFactor : QPointF
        +layerType() : TypeFlag
    }

    class "Tileset" {
        +name : QString
        +tileWidth, tileHeight : int
        +tileCount() : int
        +imageSource : QUrl
        +tiles : QList~Tile*~
        +wangSets : QList~WangSet*~
    }

    class "Tile" {
        +id : int
        +tileset : Tileset*
        +imageRect : QRect
        +frames : QVector~Frame~
        +objectGroup : ObjectGroup*
    }

    class "TileLayer" {
        +chunks : QHash~QPoint,Chunk~
        +width, height : int
    }

    class "ObjectGroup" {
        +objects : QList~MapObject*~
        +drawOrder : DrawOrder
        +color : QColor
    }

    class "ImageLayer" {
        +imageSource : QUrl
        +transparentColor : QColor
        +repeatX, repeatY : bool
    }

    class "GroupLayer" {
        +layers : QList~Layer*~
    }

    class "MapObject" {
        +id : int
        +name : QString
        +type : QString
        +x, y : qreal
        +width, height : qreal
        +rotation : qreal
        +shape : Shape
        +polygon : QPolygonF
    }

    class "Cell" {
        +tileset : Tileset*
        +tileId : int
        +flippedHorizontally : bool
        +flippedVertically : bool
        +flippedAntiDiagonally : bool
        +rotatedHexagonal120 : bool
    }

    class "Chunk" {
        +grid : QVector~Cell~
    }

    "Map" *-- "Layer" : contains
    "Map" *-- "Tileset" : references
    "Layer" <|-- "TileLayer"
    "Layer" <|-- "ObjectGroup"
    "Layer" <|-- "ImageLayer"
    "Layer" <|-- "GroupLayer"
    "GroupLayer" *-- "Layer" : contains
    "TileLayer" *-- "Chunk" : contains
    "Chunk" *-- "Cell" : contains
    "Cell" --> "Tile" : references
    "ObjectGroup" *-- "MapObject" : contains
    "Tileset" *-- "Tile" : contains
    "MapObject" --> "Tile" : may reference
```

Sources:
src/libtiled/map.h
src/libtiled/layer.h
src/libtiled/tileset.h
src/libtiled/tilelayer.h
src/libtiled/objectgroup.h

## Map

The `Map` class is the root container of the Tiled data model. It holds the overall map structure including:

- Basic map properties (size, tile size, background color)
- Map orientation (orthogonal, isometric, hexagonal, staggered)
- Collection of layers
- Collection of tilesets

```mermaid
classDiagram
    class "Map" {
        +Parameters parameters
        +orientation() : Orientation
        +renderOrder() : RenderOrder
        +width, height : int
        +tileWidth, tileHeight : int
        +infinite : bool
        +hexSideLength : int
        +staggerAxis : StaggerAxis
        +staggerIndex : StaggerIndex
        +backgroundColor : QColor
        +layers() : QList~Layer*~
        +tilesets() : QVector~SharedTileset~
    }

    class "Orientation" {
        <<enumeration>>
        Unknown
        Orthogonal
        Isometric
        Staggered
        Hexagonal
    }

    class "RenderOrder" {
        <<enumeration>>
        RightDown
        RightUp
        LeftDown
        LeftUp
    }

    class "StaggerAxis" {
        <<enumeration>>
        StaggerX
        StaggerY
    }

    class "StaggerIndex" {
        <<enumeration>>
        StaggerOdd
        StaggerEven
    }

    class "Layer" {
        +name : QString
        +x, y : int
        +opacity : qreal
        +visible : bool
    }

    class "Tileset" {
        +name : QString
        +tileWidth, tileHeight : int
        +tileCount() : int
    }

    "Map" --> "Orientation" : has
    "Map" --> "RenderOrder" : has
    "Map" --> "StaggerAxis" : has for hex/staggered
    "Map" --> "StaggerIndex" : has for hex/staggered
    "Map" *-- "Layer" : contains
    "Map" o-- "Tileset" : references
```

A Map can be either finite with a specific width and height, or infinite. Infinite maps store their content in chunks. Maps have different orientations that determine how tiles are arranged:

- **Orthogonal**: Traditional square grid
- **Isometric**: Diamond-shaped tiles in an isometric projection
- **Hexagonal**: Hexagonal tiles
- **Staggered**: Isometric-like view built from rectangular tiles

Sources:
src/libtiled/map.h:52-149
src/libtiled/map.cpp:44-67

## Layers

Layers organize the content of a map. There are four types of layers, all inheriting from the base `Layer` class:

```mermaid
classDiagram
    class "Layer" {
        +name : QString
        +x, y : int
        +opacity : qreal
        +visible : bool
        +locked : bool
        +offset : QPointF
        +parallaxFactor : QPointF
        +tintColor : QColor
        +blendMode : BlendMode
        +layerType() : TypeFlag
        +map() : Map*
        +parentLayer() : GroupLayer*
    }

    class "TileLayer" {
        +width, height : int
        +cellAt(x, y) : Cell
        +setCell(x, y, Cell)
        +chunks : QHash~QPoint,Chunk~
    }

    class "ObjectGroup" {
        +objects : QList~MapObject*~
        +drawOrder : DrawOrder
        +color : QColor
        +addObject(MapObject*)
        +objectAt(index) : MapObject*
    }

    class "ImageLayer" {
        +imageSource : QUrl
        +image : QPixmap
        +transparentColor : QColor
        +repeatX, repeatY : bool
    }

    class "GroupLayer" {
        +layers : QList~Layer*~
        +layerAt(index) : Layer*
        +layerCount() : int
        +insertLayer(index, Layer*)
    }

    Layer <|-- TileLayer
    Layer <|-- ObjectGroup
    Layer <|-- ImageLayer
    Layer <|-- GroupLayer
    GroupLayer *-- Layer
```

Common layer properties include:
- Position (x, y)
- Opacity
- Visibility
- Lock status
- Offset
- Parallax factor for scrolling effects
- Tint color
- Blend mode

Group layers can contain other layers of any type, allowing for complex organization of map elements.

Sources:
src/libtiled/layer.h:56-96
src/libtiled/tilelayer.h:219-274
src/libtiled/objectgroup.h:48-76
src/libtiled/layer.cpp:48-55

## Tilesets and Tiles

Tilesets are collections of tiles, which can be created either from a single tileset image or as a collection of individual tile images.

```mermaid
classDiagram
    class "Tileset" {
        +name : QString
        +tileWidth, tileHeight : int
        +tileSpacing : int
        +margin : int
        +columnCount : int
        +imageSource : QUrl
        +transparentColor : QColor
        +tileCount() : int
        +tileOffset : QPoint
        +orientation : Orientation
        +gridSize : QSize
        +objectAlignment : Alignment
        +wangSets : QList~WangSet*~
    }

    class "Tile" {
        +id : int
        +tileset : Tileset*
        +imageRect : QRect
        +imageSource : QUrl
        +probability : qreal
        +frames : QVector~Frame~
        +objectGroup : ObjectGroup*
    }

    class "TileRenderSize" {
        <<enumeration>>
        TileSize
        GridSize
    }

    class "FillMode" {
        <<enumeration>>
        Stretch
        PreserveAspectFit
    }

    class "Frame" {
        +tileId : int
        +duration : int
    }

    Tileset *-- Tile
    Tileset --> TileRenderSize
    Tileset --> FillMode
    Tile *-- Frame
```

A Tileset has several important properties:
- Tile dimensions (width and height)
- Spacing between tiles in the tileset image
- Margin around tiles in the tileset image
- Image source (for image-based tilesets)
- Transparent color for the image
- Tile offset for rendering

Tiles can have properties like:
- Animation frames
- Probability (for randomized placement)
- Custom collision shapes (via object group)
- Properties (string, number, boolean, color, etc.)

Sources:
src/libtiled/tileset.h:63-97
src/libtiled/tileset.cpp:40-54
src/libtiled/tile.h

## Tile Layers and Cells

Tile layers represent a grid of cells, with each cell potentially containing a tile.

```mermaid
classDiagram
    class "TileLayer" {
        +width, height : int
        +cellAt(x, y) : Cell
        +setCell(x, y, Cell)
        +chunks : QHash~QPoint,Chunk~
        +region(condition) : QRegion
    }

    class "Cell" {
        +tileset : Tileset*
        +tileId : int
        +isEmpty() : bool
        +tile() : Tile*
        +flippedHorizontally : bool
        +flippedVertically : bool
        +flippedAntiDiagonally : bool
        +rotatedHexagonal120 : bool
    }

    class "Chunk" {
        +cellAt(x, y) : Cell
        +setCell(x, y, Cell)
        +isEmpty() : bool
        +region(condition) : QRegion
    }

    TileLayer *-- Chunk : contains for infinite maps
    Chunk *-- Cell : contains grid of
    Cell --> "Tile" : references
```

For infinite maps, the tile data is stored in chunks (fixed-size grids of cells). Each chunk represents a section of the map. Regular (non-infinite) maps store cells directly in a 2D grid.

A `Cell` represents a tile instance in a tile layer and contains:
- Reference to a tileset and tile ID
- Flipping flags (horizontal, vertical, anti-diagonal)
- Rotation flag (for hexagonal maps)

These flipping and rotation flags allow reusing the same tile in different orientations without duplicating tile data.

Sources:
src/libtiled/tilelayer.h:64-165
src/libtiled/tilelayer.h:171-211
src/libtiled/tilelayer.h:219-274
src/libtiled/tilelayer.cpp:130-145

## Map Objects

Map objects are entities placed on object layers. They can have various shapes and properties:

```mermaid
classDiagram
    class "ObjectGroup" {
        +objects : QList~MapObject*~
        +drawOrder : DrawOrder
        +color : QColor
    }

    class "MapObject" {
        +id : int
        +name : QString
        +className : QString
        +x, y : qreal
        +width, height : qreal
        +rotation : qreal
        +visible : bool
        +shape : Shape
        +polygon : QPolygonF
        +cell : Cell
        +objectGroup : ObjectGroup*
    }

    class "Shape" {
        <<enumeration>>
        Rectangle
        Polygon
        Polyline
        Ellipse
        Text
        Point
    }

    ObjectGroup *-- MapObject
    MapObject --> Shape
    MapObject --> "Cell" : for tile objects
```

Object types include:
- Rectangle
- Ellipse
- Polygon
- Polyline
- Text
- Point
- Tile objects (which reference a tile)

Objects can be grouped in object groups with different drawing orders:
- TopDown: Objects are drawn based on their y-coordinate
- Index: Objects are drawn in the order they appear in the object list

Sources:
src/libtiled/objectgroup.h:48-76
src/libtiled/objectgroup.cpp:42-55
src/libtiled/mapobject.h

## Serialization

The Tiled data model can be serialized into several formats:

```mermaid
flowchart TD
    subgraph "Data Model"
        Map["Map"]
        Tileset["Tileset"]
        Layer["Layer"]
    end

    subgraph "XML Format (TMX/TSX)"
        MapReader["MapReader"]
        MapWriter["MapWriter"]
    end

    subgraph "JSON Format"
        VariantToMapConverter["VariantToMapConverter"]
        MapToVariantConverter["MapToVariantConverter"]
    end

    subgraph "Lua Format"
        LuaWriter["LuaWriter"]
        LuaPlugin["LuaPlugin"]
    end

    Map --> MapWriter --> XML["TMX files"]
    XML --> MapReader --> Map
    
    Map --> MapToVariantConverter --> QVariant["QVariant"]
    QVariant --> VariantToMapConverter --> Map
    
    Map --> LuaWriter --> Lua["Lua files"]
```

The main serialization methods are:

1. **XML Format**: The native TMX/TSX format using MapReader/MapWriter
2. **JSON Format**: Uses QVariant as an intermediate representation
3. **Lua Format**: Export to Lua tables

The serialization system is extensible, allowing plugins to add support for additional formats.

Sources:
src/libtiled/mapreader.cpp:31-154
src/libtiled/mapwriter.cpp:31-109
src/libtiled/maptovariantconverter.cpp:21-103
src/libtiled/varianttomapconverter.cpp:21-54
src/plugins/lua/luaplugin.cpp:107-201

## Property System

All major data model classes inherit from the `Object` class, which provides a property system:

```mermaid
classDiagram
    class "Object" {
        +properties : Properties
        +setProperty(name, value)
        +property(name) : QVariant
        +hasProperty(name) : bool
        +className() : QString
    }

    class "Map" {
        +tilesets : QVector~SharedTileset~
        +layers : QList~Layer*~
    }

    class "Layer" {
        +name : QString
        +visible : bool
    }

    class "Tileset" {
        +name : QString
        +tiles : QList~Tile*~
    }

    class "Tile" {
        +id : int
        +frames : QVector~Frame~
    }

    class "MapObject" {
        +name : QString
        +shape : Shape
    }

    Object <|-- Map
    Object <|-- Layer
    Object <|-- Tileset
    Object <|-- Tile
    Object <|-- MapObject
```

Properties are key-value pairs that can be attached to maps, layers, tilesets, tiles, and objects. The property system supports multiple data types:

| Type | Description |
|------|-------------|
| string | Text strings |
| int | Integer values |
| float | Floating-point numbers |
| bool | Boolean values |
| color | Color values (RGBA) |
| file | File references |
| object | References to other objects |
| class | Class name for categorization |

The property system is extensively used throughout the Tiled data model to store custom data that can be consumed by game engines.

Sources:
src/libtiled/properties.h
src/libtiled/object.h
src/libtiled/maptovariantconverter.cpp:360-373
src/libtiled/varianttomapconverter.cpp:162-197

## Wang Sets (Terrain/Auto-tiling)

Wang sets (previously called "terrain") provide a way to define auto-tiling rules:

```mermaid
classDiagram
    class "Tileset" {
        +wangSets : QList~WangSet*~
    }

    class "WangSet" {
        +name : QString
        +type : Type
        +colors : QList~WangColor*~
        +wangId(tileId) : WangId
        +setWangId(tileId, WangId)
    }

    class "WangColor" {
        +name : QString
        +color : QColor
        +imageId : int
        +probability : qreal
    }

    class "WangId" {
        +indexColor(index) : int
        +setIndexColor(index, color)
        +cornerColors()
        +edgeColors()
    }

    class "Type" {
        <<enumeration>>
        Corner
        Edge
        Mixed
    }

    Tileset *-- WangSet
    WangSet *-- WangColor
    WangSet --> WangId
    WangSet --> Type
```

Wang sets define a set of colors that can be assigned to the edges and/or corners of tiles. They are used to define auto-tiling rules, allowing for automatic selection of appropriate tiles based on neighboring tiles.

Sources:
src/libtiled/wangset.h
src/libtiled/tileset.cpp:400-407
src/libtiled/maptovariantconverter.cpp:347-357
src/libtiled/varianttomapconverter.cpp:472-534

## Summary

Tiled's data model is designed to represent a wide variety of tile-based maps with different orientations, projections, and structures. The key components include:

1. **Map**: The root container holding all map data
2. **Layers**: Different types of layers for tiles, objects, images, and grouping
3. **Tilesets and Tiles**: Definitions of tile graphics and properties
4. **TileLayers and Cells**: Grid-based storage of tile instances with transform information
5. **Objects**: Various entities with shapes, properties, and positions
6. **Properties**: Custom data attachable to most components
7. **Wang Sets**: Rules for auto-tiling and terrain transitions

This flexible data model allows Tiled to support many different game engines and to represent a wide variety of 2D game maps.

---

# Page: Map and Tileset Structure

# Map and Tileset Structure

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/map.cpp
- src/libtiled/map.h
- src/libtiled/mapreader.cpp
- src/libtiled/maptovariantconverter.cpp
- src/libtiled/maptovariantconverter.h
- src/libtiled/mapwriter.cpp
- src/libtiled/tile.cpp
- src/libtiled/tile.h
- src/libtiled/tileset.cpp
- src/libtiled/tileset.h
- src/libtiled/varianttomapconverter.cpp
- src/libtiled/varianttomapconverter.h
- src/plugins/lua/luaplugin.cpp
- src/plugins/lua/luatablewriter.cpp
- src/plugins/lua/luatablewriter.h
- src/tiled/changemapproperty.h

</details>



This document details the core data structures used to represent maps and tilesets in the Tiled map editor. It covers their class hierarchy, fundamental properties, relationships, and how these structures are stored and loaded from files. For information about how layers and objects are represented within maps, see [Layers and Objects](#4.2).

## Map Structure Overview

The `Map` class is the fundamental container for all map data in Tiled. It stores properties defining the map's appearance and organization, maintains a collection of layers containing the actual map content, and keeps track of all tilesets used by the map.

```mermaid
classDiagram
    class Map {
        +QString fileName
        +QString exportFileName
        +QString exportFormat
        -Parameters mParameters
        -QList~Layer*~ mLayers
        -QVector~SharedTileset~ mTilesets
        +layerCount() int
        +tileWidth() int
        +tileHeight() int
        +width() int
        +height() int
        +infinite() bool
        +orientation() Orientation
        +addLayer(Layer*)
        +insertLayer(int, Layer*)
        +addTileset(SharedTileset)
    }
    
    class Parameters {
        +Orientation orientation
        +RenderOrder renderOrder
        +int width
        +int height
        +int tileWidth
        +int tileHeight
        +bool infinite
        +int hexSideLength
        +StaggerAxis staggerAxis
        +StaggerIndex staggerIndex
        +QPointF parallaxOrigin
        +QColor backgroundColor
    }
    
    Map *-- Parameters
    Map o-- "0..*" Layer
    Map o-- "0..*" SharedTileset
```

Sources: [src/libtiled/map.h:58-714](), [src/libtiled/map.cpp:44-104]()

### Map Properties

Maps are defined by a set of core properties stored in the `Parameters` structure:

| Property | Type | Description |
|----------|------|-------------|
| orientation | Orientation | How tiles are displayed (Orthogonal, Isometric, Hexagonal, Staggered) |
| renderOrder | RenderOrder | The order tiles are rendered (RightDown, RightUp, LeftDown, LeftUp) |
| width/height | int | Dimensions of the map in tiles (for non-infinite maps) |
| tileWidth/tileHeight | int | Dimensions of each tile in pixels |
| infinite | bool | Whether the map has infinite bounds |
| hexSideLength | int | Side length for hexagonal maps |
| staggerAxis/staggerIndex | Enum | Staggering properties for isometric staggered and hexagonal maps |
| parallaxOrigin | QPointF | Reference point for parallax scrolling |
| backgroundColor | QColor | Background color of the map |

Sources: [src/libtiled/map.h:151-165](), [src/libtiled/map.cpp:49-66]()

### Map Layers

The map contains a list of layers, which can be of several types (TileLayer, ObjectGroup, ImageLayer, GroupLayer). Layers can be organized hierarchically using GroupLayer containers.

```mermaid
classDiagram
    class Map {
        +addLayer(Layer*)
        +insertLayer(int, Layer*)
        +layerCount() int
    }
    
    class Layer {
        +name() QString
        +opacity() qreal
        +visible() bool
        +locked() bool
        +offset() QPointF
        +className() QString
    }
    
    class TileLayer {
        +cellAt(x, y) Cell
        +region() QRegion
    }
    
    class ObjectGroup {
        +objects() QList~MapObject*~
        +addObject(MapObject*)
    }
    
    class ImageLayer {
        +imageSource() QUrl
        +image() QPixmap
    }
    
    class GroupLayer {
        +layerCount() int
        +layerAt(index) Layer*
        +addLayer(Layer*)
    }
    
    Map o-- Layer
    Layer <|-- TileLayer
    Layer <|-- ObjectGroup
    Layer <|-- ImageLayer
    Layer <|-- GroupLayer
    GroupLayer o-- Layer
```

Sources: [src/libtiled/map.h:173-195](), [src/libtiled/map.cpp:184-235]()

## Tileset Structure

A `Tileset` is a collection of tiles that can be used in maps. Tilesets in Tiled can be either image-based (where tiles are cut from a single image) or collection-based (where each tile has its own image).

```mermaid
classDiagram
    class Tileset {
        +QString name
        +QString fileName
        +QString exportFileName
        +QString exportFormat
        -int mTileWidth
        -int mTileHeight
        -int mTileSpacing
        -int mMargin
        -QList~Tile*~ mTiles
        -QMap~int, Tile*~ mTilesById
        -ImageReference mImageReference
        +tileWidth() int
        +tileHeight() int
        +tileSpacing() int
        +margin() int
        +tileOffset() QPoint
        +tileCount() int
        +findTile(id) Tile*
        +loadFromImage(QImage, source)
    }
    
    class Tile {
        -int mId
        -QPixmap mImage
        -QString mImageSource
        -QRect mImageRect
        -QSize mSize
        -ObjectGroup* mObjectGroup
        -QVector~Frame~ mFrames
        +id() int
        +image() QPixmap
        +imageSource() QUrl
        +probability() qreal
        +objectGroup() ObjectGroup*
        +frames() QVector~Frame~
    }
    
    class ImageReference {
        +QUrl source
        +QSize size
        +QColor transparentColor
        +QByteArray format
        +QByteArray data
    }
    
    class SharedTileset {
        // QSharedPointer wrapper
    }
    
    Tileset *-- ImageReference
    Tileset o-- "0..*" Tile
    SharedTileset --> Tileset
```

Sources: [src/libtiled/tileset.h:63-522](), [src/libtiled/tileset.cpp:40-61]()

### Tileset Properties

Tilesets are defined by several key properties:

| Property | Type | Description |
|----------|------|-------------|
| name | QString | Name of the tileset |
| fileName | QString | Path to the external tileset file (if any) |
| tileWidth/tileHeight | int | Base dimensions of tiles in the tileset |
| tileSpacing | int | Spacing between adjacent tiles in the tileset image |
| margin | int | Margin around tiles in the tileset image |
| imageSource | QUrl | Source of the tileset image (for image-based tilesets) |
| tileOffset | QPoint | Rendering offset applied to all tiles in the tileset |
| orientation | Orientation | Visual orientation of the tileset (Orthogonal, Isometric) |
| tileRenderSize | TileRenderSize | Whether to render at tile size or grid size |
| transformationFlags | TransformationFlags | Allowed transformations (flipping, rotation) |

Sources: [src/libtiled/tileset.h:122-170](), [src/libtiled/tileset.cpp:74-103]()

### Tile Properties

Each tile in a tileset can have individual properties:

| Property | Type | Description |
|----------|------|-------------|
| id | int | Unique identifier within the tileset |
| imageRect | QRect | Position and size of the tile in the tileset image |
| image | QPixmap | Individual image (for collection-based tilesets) |
| imageSource | QUrl | Source of the individual image |
| objectGroup | ObjectGroup* | Collision objects associated with the tile |
| frames | QVector\<Frame> | Animation frames for animated tiles |
| probability | qreal | Relative probability for random tile placement |

Sources: [src/libtiled/tileset.cpp:246-293](), [src/libtiled/tile.h]()

## Relationship Between Maps and Tilesets

Maps reference tilesets through `SharedTileset` objects (a `QSharedPointer` to a Tileset). This allows multiple maps to use the same tileset without duplicating the data in memory.

```mermaid
graph TB
    subgraph "Map Structure"
        Map1["Map"]
        Layers1["Layers"]
        TileLayer1["TileLayer"]
        Cell1["Cell (with GID)"]
    end
    
    subgraph "Shared Tilesets"
        SharedTileset1["SharedTileset"]
        SharedTileset2["SharedTileset"]
    end
    
    subgraph "Tileset Data"
        Tileset1["Tileset"]
        Tileset2["Tileset"]
        Tile1["Tile (ID: 0)"]
        Tile2["Tile (ID: 1)"]
        Tile3["Tile (ID: 0)"]
        Tile4["Tile (ID: 1)"]
    end
    
    Map1 --> Layers1
    Layers1 --> TileLayer1
    TileLayer1 --> Cell1
    
    Map1 --> SharedTileset1
    Map1 --> SharedTileset2
    
    SharedTileset1 --> Tileset1
    SharedTileset2 --> Tileset2
    
    Tileset1 --> Tile1
    Tileset1 --> Tile2
    Tileset2 --> Tile3
    Tileset2 --> Tile4
    
    Cell1 -. "References via GID" .-> Tile2
```

Sources: [src/libtiled/map.cpp:438-462](), [src/tiled/mapdocument.cpp:900-926]()

### Global Tile IDs (GIDs)

When a map references a tile, it uses a Global ID (GID) which is calculated based on:
1. The first GID assigned to the tileset
2. The local tile ID within the tileset

The `GidMapper` class handles the conversion between local tile IDs and global IDs. It also handles tile flipping flags encoded in the most significant bits of the GID.

Sources: [src/libtiled/gidmapper.h](), [src/libtiled/gidmapper.cpp]()

## Document System

The Tiled editor uses document classes to manage editable maps and tilesets:

```mermaid
classDiagram
    class Document {
        +fileName() QString
        +isModified() bool
        +undoStack() QUndoStack*
        +save(fileName, error)
        +setFileName(fileName)
    }
    
    class MapDocument {
        -std::unique_ptr~Map~ mMap
        -LayerModel* mLayerModel
        -MapObjectModel* mMapObjectModel
        -std::unique_ptr~MapRenderer~ mRenderer
        +map() Map*
        +layerModel() LayerModel*
        +currentLayer() Layer*
        +selectedLayers() QList~Layer*~
        +selectedObjects() QList~MapObject*~
    }
    
    class TilesetDocument {
        -SharedTileset mTileset
        -TilesetWangSetModel* mWangSetModel
        +tileset() Tileset*
        +wangSetModel() TilesetWangSetModel*
    }
    
    Document <|-- MapDocument
    Document <|-- TilesetDocument
```

Sources: [src/tiled/document.h:70-250](), [src/tiled/mapdocument.h:70-421](), [src/tiled/tilesetdocument.h:44-233]()

### MapDocument

The `MapDocument` class provides functionality for editing a map, including:
- Managing the current selection (layers, objects, areas)
- Handling map resizing, layer operations, and object manipulation
- Providing models for layers and objects to be used by views
- Tracking changes through an undo stack

Sources: [src/tiled/mapdocument.cpp:91-143](), [src/tiled/mapdocument.cpp:184-235]()

### TilesetDocument

The `TilesetDocument` class provides similar functionality for editing tilesets:
- Managing the tileset and its properties
- Handling operations on tiles and Wang sets
- Tracking changes through an undo stack

Sources: [src/tiled/tilesetdocument.cpp:62-89](), [src/tiled/tilesetdocument.cpp:105-178]()

## File Formats and Serialization

Tiled maps and tilesets can be stored in different formats, with TMX (XML) and JSON being the most common.

```mermaid
graph TD
    subgraph "Loading"
        File1["Map File (TMX/JSON)"] --> Reader["MapReader / VariantToMapConverter"]
        Reader --> MapObj["Map Object"]
        File2["Tileset File (TSX/JSON)"] --> TilesetReader["MapReader / VariantToMapConverter"]
        TilesetReader --> TilesetObj["Tileset Object"]
    end
    
    subgraph "Saving"
        MapObj2["Map Object"] --> Writer["MapWriter / MapToVariantConverter"]
        Writer --> File3["Map File (TMX/JSON)"]
        TilesetObj2["Tileset Object"] --> TilesetWriter["MapWriter / MapToVariantConverter"]
        TilesetWriter --> File4["Tileset File (TSX/JSON)"]
    end
```

### TMX Format

The TMX format is an XML-based format for storing maps and tilesets:

1. `MapReader`: Parses TMX/TSX files into Map/Tileset objects
2. `MapWriter`: Serializes Map/Tileset objects to TMX/TSX files

Key elements in a TMX file:
- `<map>`: Root element containing map properties
- `<tileset>`: Tileset information (embedded or referenced)
- `<layer>`: Tile layer with tile data
- `<objectgroup>`: Layer containing map objects
- `<imagelayer>`: Layer with a single image
- `<properties>`: Custom properties for various elements

Sources: [src/libtiled/mapreader.cpp:155-333](), [src/libtiled/mapwriter.cpp:195-280]()

### JSON Format

The JSON format is supported through:

1. `VariantToMapConverter`: Converts QVariant (from JSON) to Map/Tileset
2. `MapToVariantConverter`: Converts Map/Tileset to QVariant (for JSON)

Sources: [src/libtiled/varianttomapconverter.cpp:49-138](), [src/libtiled/maptovariantconverter.cpp:41-127]()

### Additional Formats

Tiled supports other export formats through plugins, like the Lua format for integration with game engines.

Sources: [src/plugins/lua/luaplugin.cpp:195-268]()

## Loading and Saving

The loading process:
1. Determine the file format based on extension or content
2. Parse the file into a Map or Tileset object
3. Load referenced tilesets for maps
4. Register the document with the document manager

The saving process:
1. Select the appropriate writer based on format
2. Serialize the Map or Tileset object
3. Write embedded tilesets or references to external tilesets
4. Write the file to disk

Sources: [src/tiled/mapdocument.cpp:144-178](), [src/libtiled/mapreader.cpp:155-205](), [src/libtiled/mapwriter.cpp:122-145]()

## Memory Management

Both maps and tilesets use smart pointers and reference counting for memory management:

- `std::unique_ptr<Map>`: Used within MapDocument as it has exclusive ownership
- `SharedTileset` (QSharedPointer<Tileset>): Used for tilesets as they can be shared between maps

Sources: [src/tiled/mapdocument.h:409-410](), [src/libtiled/tileset.h:53]()

---

# Page: Layers and Objects

# Layers and Objects

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/layer.cpp
- src/libtiled/layer.h
- src/libtiled/objectgroup.cpp
- src/libtiled/objectgroup.h
- src/libtiled/tilelayer.cpp
- src/libtiled/tilelayer.h

</details>



This page covers the in-memory data structures for the layer hierarchy and map objects in `libtiled`: the abstract `Layer` base class, its four concrete subtypes (`TileLayer`, `ObjectGroup`, `ImageLayer`, `GroupLayer`), the chunk-based cell storage mechanism in `TileLayer`, the `Cell` flip/rotation flags, and the `MapObject` ownership model inside `ObjectGroup`.

For information about the `Map` container that holds layers at the top level, see [4.1](#4.1). For how layers are rendered to screen, see [5](#5). For the UI panel that exposes layers to users, see [2.2](#2.2).

---

## Layer Class Hierarchy

Every layer type in Tiled shares a common abstract base class `Layer` ([src/libtiled/layer.h:56-281]()). The four concrete subtypes are distinguished by a `TypeFlag` bitmask stored in `mLayerType`.

**Layer type hierarchy**

```mermaid
classDiagram
    class Object
    class Layer {
        +TypeFlag mLayerType
        +int mId
        +QString mName
        +int mX
        +int mY
        +QPointF mOffset
        +QPointF mParallaxFactor
        +qreal mOpacity
        +QColor mTintColor
        +BlendMode mBlendMode
        +bool mVisible
        +bool mLocked
        +Map_ptr mMap
        +GroupLayer_ptr mParentLayer
        +clone() Layer_ptr
        +isEmpty() bool
        +usedTilesets() QSet
        +referencesTileset() bool
        +replaceReferencesToTileset()
        +canMergeWith() bool
        +mergedWith() Layer_ptr
    }
    class TileLayer {
        +int mWidth
        +int mHeight
        +QHash_Chunk mChunks
        +QRect mBounds
        +cellAt(x,y) Cell
        +setCell(x,y,cell)
        +flip(FlipDirection)
        +rotate(RotateDirection)
        +flipHexagonal(FlipDirection)
        +rotateHexagonal(RotateDirection,Map)
    }
    class ObjectGroup {
        +QList_MapObject mObjects
        +QColor mColor
        +DrawOrder mDrawOrder
        +addObject(MapObject_ptr)
        +removeObject(MapObject_ptr)
        +offsetObjects(offset,bounds,wrapX,wrapY)
    }
    class ImageLayer {
        +QString mImageSource
        +QPixmap mImage
    }
    class GroupLayer {
        +QList_Layer mLayers
        +addLayer(Layer_ptr)
        +layerAt(index) Layer_ptr
        +layerCount() int
    }
    Object <|-- Layer
    Layer <|-- TileLayer
    Layer <|-- ObjectGroup
    Layer <|-- ImageLayer
    Layer <|-- GroupLayer
    GroupLayer "1" o-- "0..*" Layer : "children"
```

Sources: [src/libtiled/layer.h:56-281](), [src/libtiled/tilelayer.h:219-541](), [src/libtiled/objectgroup.h:48-242]()

---

### Layer Type Flags

The `TypeFlag` enum allows testing the layer type without a `dynamic_cast`. The corresponding `asTileLayer()`, `asObjectGroup()`, `asImageLayer()`, `asGroupLayer()` methods return a safely down-cast pointer or `nullptr`.

| `TypeFlag` constant | Value | Concrete class |
|---|---|---|
| `TileLayerType` | `0x01` | `TileLayer` |
| `ObjectGroupType` | `0x02` | `ObjectGroup` |
| `ImageLayerType` | `0x04` | `ImageLayer` |
| `GroupLayerType` | `0x08` | `GroupLayer` |
| `AnyLayerType` | `0xFF` | (used for filters) |

Sources: [src/libtiled/layer.h:59-66]()

---

### Common Layer Properties

Every `Layer` instance stores the following fields regardless of its concrete type:

| Field | Type | Description |
|---|---|---|
| `mId` | `int` | Stable unique identifier within the map (does not change on rename or move) |
| `mName` | `QString` | Display name |
| `mX`, `mY` | `int` | Layer position in tile units |
| `mOffset` | `QPointF` | Additional pixel-space rendering offset |
| `mParallaxFactor` | `QPointF` | Scrolling speed multiplier (default `1.0, 1.0`) |
| `mOpacity` | `qreal` | Opacity in `[0.0, 1.0]` |
| `mTintColor` | `QColor` | Multiplicative tint applied during rendering |
| `mBlendMode` | `BlendMode` | Maps directly to `QPainter::CompositionMode` |
| `mVisible` | `bool` | Whether the layer is visible |
| `mLocked` | `bool` | Whether the layer is locked from editing |
| `mParentLayer` | `GroupLayer*` | `nullptr` for top-level layers |
| `mMap` | `Map*` | Owning map |

`effectiveOpacity()`, `effectiveTintColor()`, and `effectiveParallaxFactor()` walk the parent chain, multiplying values together, so a child layer inherits the visual properties of all ancestor `GroupLayer`s.

`isHidden()` returns `true` if this layer or any ancestor is not visible. `isUnlocked()` returns `true` only if neither this layer nor any ancestor is locked.

Sources: [src/libtiled/layer.h:75-281](), [src/libtiled/layer.cpp:61-179]()

---

## TileLayer

`TileLayer` ([src/libtiled/tilelayer.h:219-541]()) holds the tile grid for a map. It stores cells in a sparse, chunk-based structure to support both fixed-size and infinite maps.

### Chunk-Based Cell Storage

Rather than allocating a flat grid for the entire layer, `TileLayer` maintains a `QHash<QPoint, Chunk> mChunks` where each key is a chunk coordinate (tile coordinate divided by `CHUNK_SIZE`). A `Chunk` is a `CHUNK_SIZE × CHUNK_SIZE` flat array of `Cell` values stored in a `QVector<Cell>`.

`CHUNK_SIZE` (16 by default, defined by `CHUNK_BITS` shift constant) means each chunk covers a 16×16 tile region. Chunk coordinates are derived by right-shifting the tile coordinate by `CHUNK_BITS`.

**TileLayer internal storage**

```mermaid
graph TD
    TL["TileLayer"]
    TL -->|"mChunks: QHash<QPoint,Chunk>"| H["chunk hash"]
    TL -->|"mBounds: QRect"| B["bounding rect of\nall non-empty chunks"]
    H -->|"key QPoint(0,0)"| C0["Chunk(0,0)\nmGrid: QVector<Cell>\nsize=CHUNK_SIZE*CHUNK_SIZE"]
    H -->|"key QPoint(1,0)"| C1["Chunk(1,0)\nmGrid: QVector<Cell>"]
    H -->|"key QPoint(0,1)"| C2["Chunk(0,1)\nmGrid: QVector<Cell>"]
    C0 --> CE["Cell: _tileset* + _tileId + _flags"]
```

Sources: [src/libtiled/tilelayer.h:171-210](), [src/libtiled/tilelayer.h:534-619](), [src/libtiled/tilelayer.cpp:199-226]()

**Key accessors:**

- `cellAt(int x, int y)` — looks up the chunk via `findChunk`, then indexes within it using `x & CHUNK_MASK` and `y & CHUNK_MASK`. Returns `Cell::empty` for coordinates with no chunk.
- `setCell(int x, int y, const Cell &cell)` — creates a new chunk if needed, updates `mBounds`, and lazily invalidates `mUsedTilesets` via `mUsedTilesetsDirty`.
- `chunk(int x, int y)` — returns a reference to the chunk, creating it if absent (used internally by `setCell`).
- `findChunk(int x, int y)` — const lookup returning `nullptr` if the chunk does not exist.

The `mBounds` rect tracks the tightest axis-aligned bounding box of all allocated chunk rectangles in local coordinates. It is updated on `setCell` and rebuilt on `resize()` / `clear()`.

The `mUsedTilesets` cache is a `QSet<SharedTileset>` that is lazily rebuilt when `mUsedTilesetsDirty` is `true`. Any operation that removes a cell marks the cache dirty; adding a new cell with a new tileset adds it incrementally without dirtying.

Sources: [src/libtiled/tilelayer.cpp:199-226](), [src/libtiled/tilelayer.cpp:549-565](), [src/libtiled/tilelayer.h:608-656]()

---

### The Cell Type

`Cell` ([src/libtiled/tilelayer.h:64-165]()) is a small value type representing a single grid position. It stores:

- `_tileset*` — raw pointer to the owning `Tileset` (no ownership)
- `_tileId` — index of the tile within the tileset (`-1` for empty)
- `_flags` — bitmask of visual and metadata flags

`Cell::isEmpty()` returns `true` when `_tileset == nullptr`. The static `Cell::empty` instance serves as the canonical empty cell.

**Cell flag bits:**

| Flag constant | Bit | Meaning |
|---|---|---|
| `FlippedHorizontally` | `0x01` | Mirror tile left–right |
| `FlippedVertically` | `0x02` | Mirror tile top–bottom |
| `FlippedAntiDiagonally` | `0x04` | Mirror along anti-diagonal (used to encode 90° rotation) |
| `RotatedHexagonal120` | `0x08` | Additional 120° rotation for hexagonal maps |
| `Checked` | `0x10` | Internal automapping marker; not a visual flag |
| `VisualFlags` | `0x0F` | Mask of the four rendering-relevant flags |

The combination of `FlippedHorizontally`, `FlippedVertically`, and `FlippedAntiDiagonally` encodes all eight orientations of a tile (four rotations × two reflections), following the TMX format convention. See [8.1](#8.1) for how these map to the Global Tile ID flag bits in the file format.

Sources: [src/libtiled/tilelayer.h:76-141]()

---

### Cell Rotation and Flip Transforms

`Cell::rotate(RotateDirection)` and `TileLayer::rotate(RotateDirection)` / `TileLayer::flip(FlipDirection)` ensure that both tile positions and their per-cell flags remain consistent after a transformation.

For orthogonal maps, `Cell::rotate` uses a lookup table indexed by the 3-bit flag combination `(H, V, D)` to produce the correct new flag combination after 90° rotation:

```
rotateMasks[RotateRight][8] = { 5, 4, 1, 0, 7, 6, 3, 2 }
rotateMasks[RotateLeft][8]  = { 3, 2, 7, 6, 1, 0, 5, 4 }
```

[src/libtiled/tilelayer.cpp:45-62]()

For hexagonal maps, `rotateHexagonal` and `flipHexagonal` use a 4-bit mask that also includes `RotatedHexagonal120`, with correspondingly larger 16-entry lookup tables.

[src/libtiled/tilelayer.cpp:347-544]()

---

### TileLayer Operations Summary

| Method | Description |
|---|---|
| `copy(QRegion)` | Returns a new `TileLayer` containing a deep copy of the given region |
| `merge(QPoint, TileLayer*)` | Pastes a layer at `pos`, skipping empty source cells |
| `setCells(x, y, layer, area)` | Bulk copy cells from another layer within a region |
| `erase(QRegion)` | Sets all cells in a region to `Cell::empty` |
| `clear()` | Removes all chunks, resets bounds and tileset cache |
| `resize(QSize, QPoint offset)` | Reallocates content into a new size, shifting by offset |
| `offsetTiles(QPoint, QRect, wrapX, wrapY)` | Shifts tiles within bounds with optional wrapping |
| `flip(FlipDirection)` | Mirrors entire layer content and updates cell flags |
| `rotate(RotateDirection)` | Rotates 90°, swapping width/height |
| `computeDiffRegion(TileLayer&)` | Returns the region where two layers differ (for undo support) |
| `sortedChunksToWrite(chunkSize)` | Returns non-empty chunks sorted top-left for serialization |

Sources: [src/libtiled/tilelayer.h:390-530](), [src/libtiled/tilelayer.cpp:228-717]()

---

## ObjectGroup

`ObjectGroup` ([src/libtiled/objectgroup.h:48-242]()) is a `Layer` subtype that holds an ordered list of `MapObject` instances. The layer does not directly own the data models for the objects themselves — it manages raw pointers in `QList<MapObject*> mObjects` and deletes them in its destructor.

**ObjectGroup structure**

```mermaid
graph TD
    OG["ObjectGroup\n(Layer subclass)"]
    OG -->|"mObjects: QList<MapObject*>"| OBJ["MapObject instances\n(owned by ObjectGroup)"]
    OG -->|"mColor: QColor"| COL["editor highlight color"]
    OG -->|"mDrawOrder: DrawOrder"| DO["TopDownOrder | IndexOrder"]
    OBJ --> O1["MapObject\n id, name, position,\n size, shape, cell, ..."]
    OBJ --> O2["MapObject ..."]
```

Sources: [src/libtiled/objectgroup.h:48-242](), [src/libtiled/objectgroup.cpp:42-261]()

### Object Management

| Method | Description |
|---|---|
| `addObject(MapObject*)` | Appends; assigns a map-unique id if id == 0 |
| `insertObject(int index, MapObject*)` | Inserts at specific position (used by undo commands) |
| `removeObject(MapObject*)` | Detaches from group, returns former index; caller takes ownership |
| `removeObjectAt(int index)` | Same by index |
| `moveObjects(int from, int to, int count)` | Reorders objects within the list |
| `objectsBoundingRect()` | Returns the union of all object bounding boxes |
| `offsetObjects(offset, bounds, wholeMap, wrapX, wrapY)` | Translates objects, with optional wrap inside bounds |

When an object is inserted into an `ObjectGroup` that is attached to a `Map`, it receives a unique id from `mMap->takeNextObjectId()` if its id is currently 0.

Sources: [src/libtiled/objectgroup.cpp:57-111](), [src/libtiled/objectgroup.cpp:159-186]()

### Draw Order

`ObjectGroup::DrawOrder` controls the rendering order of objects within the group:

| Enum value | Serialized string | Behaviour |
|---|---|---|
| `TopDownOrder` | `"topdown"` | Objects drawn sorted by Y-coordinate (default) |
| `IndexOrder` | `"index"` | Objects drawn in their list order |
| `UnknownOrder` | `"unknown"` | Fallback for unrecognized values |

The `drawOrderToString` / `drawOrderFromString` free functions ([src/libtiled/objectgroup.cpp:238-261]()) handle serialization.

### Tileset References

`ObjectGroup::usedTilesets()` scans all objects for tile objects (objects with a non-empty `cell()`), collecting their tilesets. Similarly, `referencesTileset()` and `replaceReferencesToTileset()` iterate the object list to update or check tile references.

Sources: [src/libtiled/objectgroup.cpp:126-157]()

---

## ImageLayer

`ImageLayer` (referenced in [src/libtiled/layer.h:49]()) is a `Layer` subtype that holds a single image displayed at the layer's offset. It stores an image source path and a cached `QPixmap`. It does not use a tile grid or object list, and `isEmpty()` returns `false` when an image is loaded. Its common use case is a static background or foreground sprite.

---

## GroupLayer

`GroupLayer` (referenced in [src/libtiled/layer.h:47]()) is a `Layer` subtype that contains a nested list of child `Layer` instances. It allows hierarchical organization: a `GroupLayer` can contain any mix of `TileLayer`, `ObjectGroup`, `ImageLayer`, or further `GroupLayer` children.

Effective opacity, tint, and parallax factor for all descendant layers are computed by walking the parent chain in `Layer::effectiveOpacity()`, `effectiveTintColor()`, and `effectiveParallaxFactor()`.

Sources: [src/libtiled/layer.cpp:61-179]()

---

## LayerIterator

`LayerIterator` ([src/libtiled/layer.h:340-457]()) provides forward/backward traversal of the entire layer tree of a `Map` in draw order. It traverses children of `GroupLayer`s inline (depth-first), emitting the `GroupLayer` node _after_ its children on forward traversal.

It can be scoped to specific layer types by passing an `AnyLayerType` mask:

```cpp
LayerIterator it(map, Layer::TileLayerType | Layer::ObjectGroupType);
```

The iterator tracks a `mCurrentLayer` pointer and a `mSiblingIndex` to maintain position across the hierarchy. It supports use in range-based `for` loops.

**LayerIterator traversal order**

```mermaid
graph TD
    ROOT["Map root"]
    ROOT --> L1["TileLayer A"]
    ROOT --> GRP["GroupLayer G"]
    ROOT --> L4["TileLayer D"]
    GRP --> L2["TileLayer B"]
    GRP --> L3["ObjectGroup C"]

    ITER["LayerIterator forward order"]
    ITER -->|"1st"| N1["TileLayer A"]
    ITER -->|"2nd"| N2["TileLayer B"]
    ITER -->|"3rd"| N3["ObjectGroup C"]
    ITER -->|"4th"| N4["GroupLayer G"]
    ITER -->|"5th"| N5["TileLayer D"]
```

Sources: [src/libtiled/layer.h:340-457](), [src/libtiled/layer.cpp:241-395]()

The free functions `globalIndex(const Layer*)` and `layerAtGlobalIndex(const Map*, int)` use `LayerIterator` to convert between a layer pointer and its flat position in this traversal order.

---

## Relationships Between Core Data Types

**How layers, cells, and objects relate to the rest of the data model**

```mermaid
graph LR
    Map["Map"] -->|"layers(): QList<Layer*>"| Layer["Layer (abstract)"]
    Layer -->|"TileLayerType"| TL["TileLayer"]
    Layer -->|"ObjectGroupType"| OG["ObjectGroup"]
    Layer -->|"ImageLayerType"| IL["ImageLayer"]
    Layer -->|"GroupLayerType"| GL["GroupLayer"]

    TL -->|"mChunks"| Chunk["Chunk\n(16x16 Cell grid)"]
    Chunk -->|"mGrid"| Cell["Cell\n(_tileset*, _tileId, _flags)"]
    Cell -->|"_tileset"| Tileset["Tileset"]
    Cell -->|"_tileId"| Tile["Tile (via Tileset::findTile)"]

    OG -->|"mObjects"| MapObject["MapObject\n(id, name, pos, shape, cell)"]
    MapObject -->|"cell()"| Cell2["Cell (for tile objects)"]

    GL -->|"child layers"| Layer
```

Sources: [src/libtiled/layer.h](), [src/libtiled/tilelayer.h](), [src/libtiled/objectgroup.h]()

---

# Page: Wang Tiles

# Wang Tiles

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/wangset.cpp
- src/libtiled/wangset.h
- src/tiled/changewangsetdata.cpp
- src/tiled/changewangsetdata.h
- src/tiled/wangbrush.cpp
- src/tiled/wangbrush.h
- src/tiled/wangcolormodel.cpp
- src/tiled/wangcolormodel.h
- src/tiled/wangcolorview.cpp
- src/tiled/wangcolorview.h
- src/tiled/wangdock.cpp
- src/tiled/wangdock.h
- src/tiled/wangfiller.cpp
- src/tiled/wangfiller.h

</details>



This page covers the core data model for Wang tile terrain systems in Tiled: the `WangId`, `WangColor`, `WangTile`, and `WangSet` classes defined in `src/libtiled/wangset.h` and `src/libtiled/wangset.cpp`. These structures define the terrain connectivity rules that tiles carry and how those rules are organized within a tileset.

For the interactive tools that consume this data model (the Terrain Brush, `WangFiller`, `WangDock`, and `WangBrush`), see page [6.4](#6.4). For how Wang sets are serialized to TMX/JSON formats, see page [8.1](#8.1).

---

## Concept

A Wang set assigns a **color index** to each edge and corner of a tile. When painting, the engine finds tiles whose edge/corner colors match their neighbors. A `WangSet` is the container for these rules. It belongs to a `Tileset`, names its colors, and maps tile IDs to `WangId` values.

**Diagram: Core Wang data model**

```mermaid
classDiagram
    class WangId {
        -quint64 mId
        +BITS_PER_INDEX: 8
        +MAX_COLOR_COUNT: 254
        +NumIndexes: 8
        +edgeColor(index) int
        +cornerColor(index) int
        +indexColor(index) int
        +setEdgeColor(index, value)
        +setIndexColor(index, value)
        +rotated(rotations) WangId
        +flippedHorizontally() WangId
        +mask() WangId
        +hasWildCards() bool
    }

    class WangColor {
        -int mColorIndex
        -QString mName
        -QColor mColor
        -int mImageId
        -qreal mProbability
        -QVector~int~ mDistanceToColor
        +colorIndex() int
        +probability() qreal
        +distanceToColor(targetColor) int
    }

    class WangTile {
        -int mTileId
        -WangId mWangId
        +tileId() int
        +wangId() WangId
    }

    class WangSet {
        -Tileset* mTileset
        -QString mName
        -Type mType
        -WangId mTypeMask
        -QHash~int,WangId~ mTileIdToWangId
        -QVector~WangColor~ mColors
        +Corner
        +Edge
        +Mixed
        +setWangId(tileId, wangId)
        +wangIdOfTile(tile) WangId
        +wangIdOfCell(cell) WangId
        +wangIdIsUsed(wangId, mask) bool
        +transitionPenalty(colorA, colorB) int
        +isComplete() bool
    }

    class Tileset {
        +wangSetCount() int
        +wangSet(index) WangSet*
    }

    WangSet "1" --> "*" WangColor : mColors
    WangSet "1" --> "*" WangTile : mTileIdToWangId
    WangSet "*" --> "1" Tileset : mTileset
    WangSet ..> WangId : uses
    WangTile --> WangId
    WangColor --> WangSet : mWangSet (back-ref)
```

Sources: [src/libtiled/wangset.h:42-427]()

---

## WangId: Encoding Edge and Corner Colors

`WangId` is a 64-bit integer (`quint64`) that encodes a color index for each of the 8 surrounding positions of a tile. Each index occupies 8 bits (`BITS_PER_INDEX = 8`), giving a maximum color count of `(1 << 8) - 2 = 254` (`MAX_COLOR_COUNT`). Color `0` means "no color" (wildcard).

### Index Layout

The 8 positions are ordered and numbered clockwise starting from the top edge:

```
  7 | 0 | 1
  6 | . | 2
  5 | 4 | 3
```

| Index | Enum value | Type |
|-------|-----------|------|
| 0 | `Top` | Edge |
| 1 | `TopRight` | Corner |
| 2 | `Right` | Edge |
| 3 | `BottomRight` | Corner |
| 4 | `Bottom` | Edge |
| 5 | `BottomLeft` | Corner |
| 6 | `Left` | Edge |
| 7 | `TopLeft` | Corner |

Edges are even-numbered indexes; corners are odd-numbered. This is captured by `WangId::isCorner(index)`, which returns `index & 1`.

**Diagram: WangId bit layout (64 bits)**

```mermaid
block-beta
    columns 8
    block:b7["TopLeft\n(7)\nbits 63-56"]
    block:b6["Left\n(6)\nbits 55-48"]
    block:b5["BottomLeft\n(5)\nbits 47-40"]
    block:b4["Bottom\n(4)\nbits 39-32"]
    block:b3["BottomRight\n(3)\nbits 31-24"]
    block:b2["Right\n(2)\nbits 23-16"]
    block:b1["TopRight\n(1)\nbits 15-8"]
    block:b0["Top\n(0)\nbits 7-0"]
```

Sources: [src/libtiled/wangset.h:42-140](), [src/libtiled/wangset.cpp:46-77]()

### Accessing Colors

| Method | Description |
|--------|-------------|
| `indexColor(index)` | Raw 0–7 index access |
| `edgeColor(index)` | Access edge 0–3; maps to `indexColor(index * 2)` |
| `cornerColor(index)` | Access corner 0–3; maps to `indexColor(index * 2 + 1)` |
| `setIndexColor(index, value)` | Write via bitmask |
| `setGridColor(x, y, value)` | Write via 3×3 grid coordinate (0,0=TopLeft) |

Sources: [src/libtiled/wangset.cpp:46-118]()

### Masks

Pre-defined `quint64` masks select subsets of the 64-bit field:

| Mask | Covers |
|------|--------|
| `MaskEdges` | Top, Right, Bottom, Left |
| `MaskCorners` | TopRight, BottomRight, BottomLeft, TopLeft |
| `MaskTopSide` | TopLeft, Top, TopRight |
| `MaskRightSide` | TopRight, Right, BottomRight |
| `FULL_MASK` | All 8 indexes |

These masks are used when a `WangSet` is `Edge`-type (only `MaskEdges` is considered), `Corner`-type (only `MaskCorners`), or `Mixed` (`FULL_MASK`). The active mask is stored in `WangSet::mTypeMask`.

Sources: [src/libtiled/wangset.h:65-82]()

### Wildcards

An index value of `0` indicates no color is assigned (a wildcard). Several query methods exist:

- `hasWildCards()` — any index is 0
- `hasEdgeWildCards()` — any edge index is 0
- `hasCornerWildCards()` — any corner index is 0
- `mask()` — returns a `WangId` with bits set only where the index is non-zero
- `isEmpty()` — all indexes are 0

Sources: [src/libtiled/wangset.cpp:141-198]()

### Transformations

`WangId` supports geometric transformations to match tile flip/rotation flags:

| Method | Effect |
|--------|--------|
| `rotated(n)` | Rotate clockwise by `n × 90°`; shifts bits by `n * 2 * BITS_PER_INDEX` |
| `flipHorizontally()` / `flippedHorizontally()` | Swap Left/Right edges; mirror corners |
| `flipVertically()` / `flippedVertically()` | Flip horizontally then rotate 180° |
| `updateToAdjacent(adjacent, position)` | Copy matching indexes from an adjacent tile's `WangId` |

Sources: [src/libtiled/wangset.cpp:224-280]()

### String and Integer Serialization

- `toString()` / `fromString()` — comma-separated list of 8 color values (e.g. `"1,0,2,0,1,0,2,0"`)
- `toUint()` / `fromUint()` — 32-bit legacy format using 4 bits per index; provided for compatibility with older file formats

Sources: [src/libtiled/wangset.cpp:300-358]()

---

## WangColor

`WangColor` represents a single named terrain within a `WangSet`. It extends `Object`, meaning it can carry custom properties and a class name (see page [2.3](#2.3)).

| Field | Type | Description |
|-------|------|-------------|
| `mColorIndex` | `int` | 1-based index within the `WangSet` |
| `mName` | `QString` | Display name |
| `mColor` | `QColor` | UI color swatch |
| `mImageId` | `int` | Tile ID used as the icon, or -1 |
| `mProbability` | `qreal` | Weight for random tile selection |
| `mDistanceToColor` | `QVector<int>` | Transition distances, computed lazily |

Color indexes are 1-based; index 0 always means "no color". The maximum color count per `WangSet` is `WangId::MAX_COLOR_COUNT` = 254.

`WangColor` instances are owned by `WangSet` via `QVector<QSharedPointer<WangColor>> mColors`. A back-pointer `mWangSet` is maintained for reverse lookup.

Sources: [src/libtiled/wangset.h:195-242](), [src/libtiled/wangset.cpp:377-407]()

---

## WangTile

`WangTile` is a lightweight value type pairing a tile ID with a `WangId`:

```
WangTile(int tileId, WangId wangId)
```

It is used in sorted output (`sortedWangTiles()`) and for serialization. Sorting is by `tileId`. The primary internal storage in `WangSet` is the hash `mTileIdToWangId: QHash<int, WangId>` rather than a list of `WangTile` objects.

Sources: [src/libtiled/wangset.h:173-192](), [src/libtiled/wangset.cpp:752-765]()

---

## WangSet

`WangSet` is the central data structure. It belongs to a `Tileset`, holds a list of `WangColor` objects, and maps tile IDs to `WangId` values. It also extends `Object`.

### Types

```
enum Type { Corner, Edge, Mixed }
```

The type controls which indexes of a `WangId` are considered meaningful. Setting the type via `setType()` updates `mTypeMask` but does **not** modify existing `WangId` assignments; the mask is applied at query time.

| Type | Active indexes | `mTypeMask` |
|------|---------------|-------------|
| `Corner` | 4 corners | `MaskCorners` |
| `Edge` | 4 edges | `MaskEdges` |
| `Mixed` | All 8 | `FULL_MASK` |

Sources: [src/libtiled/wangset.cpp:433-452]()

### Tile Assignment

`setWangId(tileId, wangId)` inserts or updates the `mTileIdToWangId` map. Passing an empty `wangId` (all zeros) removes the assignment. Calling this method marks the cells cache and color distance cache as dirty.

`wangIdOfTile(tile)` performs a direct map lookup.

`wangIdOfCell(cell)` additionally applies any flip/rotation flags stored on the `Cell` (see page [4.2](#4.2)):

```
if (cell.flippedAntiDiagonally()) { wangId.rotate(1); wangId.flipHorizontally(); }
if (cell.flippedHorizontally())   { wangId.flipHorizontally(); }
if (cell.flippedVertically())     { wangId.flipVertically(); }
return wangId & typeMask();
```

Sources: [src/libtiled/wangset.cpp:540-804]()

### Transformation Variants and `wangIdsAndCells()`

`wangIdsAndCells()` returns a cached `QVector<WangIdAndCell>` used during tile selection. If the owning tileset has transformation flags set (`AllowRotate`, `AllowFlipHorizontally`, `AllowFlipVertically`), `recalculateCells()` generates rotated/flipped variants of each tile automatically. The `PreferUntransformed` flag skips a variant if an untransformed tile already covers the same `WangId`.

`cellsDirty()` also returns `true` when the tileset's `transformationFlags` have changed since the last recalculation.

Sources: [src/libtiled/wangset.cpp:573-659]()

### Color Distance and Transition Penalty

`recalculateColorDistances()` builds a shortest-path distance table between all color pairs by scanning all `mTileIdToWangId` entries. Two colors are directly connected (distance 1) when a tile uses both. Indirect connections are discovered iteratively.

`transitionPenalty(colorA, colorB)` exposes this table. A penalty of `-1` means no transition path exists. This is used by `WangFiller` to rank candidate tiles.

`maximumColorDistance()` returns the largest finite distance, used to size the correction search radius in `WangFiller`.

Sources: [src/libtiled/wangset.cpp:668-747]()

### Completeness

`completeSetSize()` computes the total number of unique full `WangId` combinations:

| Type | Formula |
|------|---------|
| `Corner` or `Edge` | `colorCount^4` |
| `Mixed` | `colorCount^8` |

`isComplete()` compares `mUniqueFullWangIdCount` (maintained in `recalculateCells`) against `completeSetSize()`. A complete set guarantees that `WangFiller` can always find a valid tile.

Sources: [src/libtiled/wangset.cpp:885-908]()

---

## Storage in Tileset

Each `Tileset` owns zero or more `WangSet` objects. The tileset provides access through `wangSetCount()` and `wangSet(index)`. `WangSet` holds a raw pointer back to its owning tileset via `mTileset`.

**Diagram: WangSet runtime relationships**

```mermaid
flowchart TD
    Tileset["Tileset\n(src/libtiled/tileset.h)"]
    WangSet["WangSet\n(src/libtiled/wangset.h)"]
    WangColor["WangColor\n(QSharedPointer)"]
    WangId["WangId\n(quint64 value type)"]
    TileIdMap["mTileIdToWangId\n(QHash&lt;int, WangId&gt;)"]
    CellsCache["mWangIdAndCells\n(QVector&lt;WangIdAndCell&gt;)"]
    Tile["Tile\n(src/libtiled/tile.h)"]

    Tileset -- "wangSet(0..N)" --> WangSet
    WangSet -- "mColors\n(1..254 entries)" --> WangColor
    WangSet -- "primary\nassignment store" --> TileIdMap
    TileIdMap -- "key: tileId\nvalue:" --> WangId
    WangSet -- "lazy cache\nwith transform variants" --> CellsCache
    Tileset -- "findTile(tileId)" --> Tile
    WangColor -- "mImageId ref" --> Tile
```

Sources: [src/libtiled/wangset.h:246-419](), [src/libtiled/wangset.cpp:409-419]()

---

## Undo Commands

Modifications to `WangSet` data go through `QUndoCommand` subclasses defined in `src/tiled/changewangsetdata.h`:

| Command class | Operation |
|---------------|-----------|
| `RenameWangSet` | Changes `WangSet::mName` |
| `ChangeWangSetType` | Changes `WangSet::mType` via `TilesetWangSetModel::setWangSetType` |
| `ChangeWangSetColorCount` | Adds or removes `WangColor` entries; also creates a child `ChangeTileWangId` command to invalidate any `WangId` references to removed colors |
| `RemoveWangSetColor` | Removes a single `WangColor` by index and stores it for undo |
| `SetWangSetImage` | Changes `WangSet::mImageTileId` |

All commands operate through `TilesetDocument` and `TilesetWangSetModel`, which emit change events to keep the UI in sync.

Sources: [src/tiled/changewangsetdata.h:35-131](), [src/tiled/changewangsetdata.cpp:33-187]()

---

## Summary of Key Methods

**Diagram: WangSet method responsibilities**

```mermaid
flowchart LR
    subgraph "Assignment"
        setWangId["setWangId(tileId, wangId)"]
        removeTileId["removeTileId(tileId)"]
    end
    subgraph "Lookup"
        wangIdOfTile["wangIdOfTile(tile)"]
        wangIdOfCell["wangIdOfCell(cell)"]
        wangIdIsValid["wangIdIsValid(wangId)"]
        wangIdIsUsed["wangIdIsUsed(wangId, mask)"]
    end
    subgraph "Candidates (used by WangFiller)"
        wangIdsAndCells["wangIdsAndCells()"]
        recalculateCells["recalculateCells()"]
    end
    subgraph "Transition scoring (used by WangFiller)"
        transitionPenalty["transitionPenalty(colorA, colorB)"]
        recalculateColorDistances["recalculateColorDistances()"]
        maximumColorDistance["maximumColorDistance()"]
    end
    subgraph "Completeness"
        isComplete["isComplete()"]
        completeSetSize["completeSetSize()"]
    end

    setWangId --> TileIdMap["mTileIdToWangId"]
    TileIdMap --> wangIdOfTile
    TileIdMap --> wangIdOfCell
    TileIdMap --> recalculateCells
    recalculateCells --> wangIdsAndCells
    TileIdMap --> recalculateColorDistances
    recalculateColorDistances --> transitionPenalty
    recalculateColorDistances --> maximumColorDistance
    wangIdsAndCells --> isComplete
    completeSetSize --> isComplete
```

Sources: [src/libtiled/wangset.h:285-322](), [src/libtiled/wangset.cpp:540-908]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/hexagonalrenderer.cpp
- src/libtiled/hexagonalrenderer.h
- src/libtiled/isometricrenderer.cpp
- src/libtiled/isometricrenderer.h
- src/libtiled/maprenderer.cpp
- src/libtiled/maprenderer.h
- src/libtiled/orthogonalrenderer.cpp
- src/libtiled/orthogonalrenderer.h
- src/libtiled/staggeredrenderer.cpp
- src/libtiled/staggeredrenderer.h

</details>



This page describes the rendering subsystem in `libtiled`, covering the `MapRenderer` abstract class, its concrete implementations for each map orientation, the `CellRenderer` utility, and the factory pattern used to select the appropriate renderer. This system is responsible for converting tile and object data from the data model into painted output on a Qt `QPainter` surface.

For how the renderer integrates with the interactive map canvas, see the Map Editing Interface page ([3.1](#3.1)). For the data structures that the renderer reads from, see Data Model ([4](#4)).

---

## Coordinate Systems

The rendering system operates with three distinct coordinate spaces. Understanding the distinction is essential to reading the coordinate conversion methods.

| Coordinate Space | Description | Example Use |
|---|---|---|
| **Tile coordinates** | Integer/fractional grid position in map cells | `QPoint(3, 2)` = third column, second row |
| **Pixel coordinates** | Logical coordinate space where `MapObject` positions are stored | Object at `(96.0, 64.0)` pixels |
| **Screen coordinates** | Final rendered position on the Qt paint surface | Actual pixel location in the viewport |

For `OrthogonalRenderer`, pixel and screen coordinates are identical (identity transforms). For `IsometricRenderer`, pixel coordinates represent positions in an isometric logical space that must be projected onto the screen. `HexagonalRenderer` also equates pixel and screen coordinates for tile purposes.

The six conversion methods that each renderer implements are:

- `pixelToTileCoords` / `tileToPixelCoords`
- `screenToTileCoords` / `tileToScreenCoords`
- `screenToPixelCoords` / `pixelToScreenCoords`

Sources: [src/libtiled/maprenderer.h:200-260](), [src/libtiled/orthogonalrenderer.cpp:506-538](), [src/libtiled/isometricrenderer.cpp:485-545]()

---

## Class Hierarchy

**Renderer class hierarchy diagram**

```mermaid
classDiagram
    class MapRenderer {
        <<abstract>>
        +boundingRect(QRect) QRect*
        +boundingRect(MapObject) QRectF*
        +shape(MapObject) QPainterPath*
        +interactionShape(MapObject) QPainterPath*
        +drawGrid(painter, rect, color, major)*
        +drawTileLayer(callback, exposed)*
        +drawTileLayer(painter, layer, exposed)
        +drawTileSelection(painter, region, color, exposed)*
        +drawMapObject(painter, object, colors)*
        +drawImageLayer(painter, layer, exposed)
        +drawPointObject(painter, color)
        +pixelToTileCoords(x, y) QPointF*
        +tileToPixelCoords(x, y) QPointF*
        +screenToTileCoords(x, y) QPointF*
        +tileToScreenCoords(x, y) QPointF*
        +screenToPixelCoords(x, y) QPointF*
        +pixelToScreenCoords(x, y) QPointF*
        +snapToGrid(pixelCoords, subdivisions)
        +mapBoundingRect() QRect
        +create(map) unique_ptr~MapRenderer~$
    }
    class OrthogonalRenderer {
        +pixel == screen identity
    }
    class IsometricRenderer {
        -transform() QTransform
        -pixelRectToScreenPolygon(rect) QPolygonF
        -tileRectToScreenPolygon(rect) QPolygonF
    }
    class HexagonalRenderer {
        +RenderParams (inner struct)
        +tileToScreenPolygon(x, y) QPolygonF
        +topLeft(x, y) QPoint
        +topRight(x, y) QPoint
        +bottomLeft(x, y) QPoint
        +bottomRight(x, y) QPoint
        +CellType = HexagonalCells
    }
    class StaggeredRenderer {
        +screenToTileCoords(x, y) override
        +CellType = OrthogonalCells
    }
    MapRenderer <|-- OrthogonalRenderer
    MapRenderer <|-- IsometricRenderer
    OrthogonalRenderer <|-- HexagonalRenderer
    HexagonalRenderer <|-- StaggeredRenderer
```

Sources: [src/libtiled/maprenderer.h:63-294](), [src/libtiled/orthogonalrenderer.h:39-85](), [src/libtiled/isometricrenderer.h:42-93](), [src/libtiled/hexagonalrenderer.h:44-116](), [src/libtiled/staggeredrenderer.h:75-88]()

---

## `MapRenderer` — Abstract Base Class

Defined in [src/libtiled/maprenderer.h:63-294]() and implemented in [src/libtiled/maprenderer.cpp]().

`MapRenderer` is the central abstraction. Every renderer holds a `const Map *mMap` and is constructed with it. All pure virtual methods must be implemented by each concrete subclass.

### Concrete Methods on the Base Class

The base class provides non-virtual implementations for operations that are shared across all orientations:

| Method | Description |
|---|---|
| `drawTileLayer(QPainter*, TileLayer*, QRectF)` | Iterates visible tiles and delegates to the virtual `drawTileLayer(RenderTileCallback, QRectF)` |
| `drawImageLayer(QPainter*, ImageLayer*, QRectF)` | Draws a repeating image layer with tint support |
| `drawPointObject(QPainter*, QColor)` | Draws the pin-shaped point object marker |
| `mapBoundingRect()` | Returns screen bounding rect of the full map |
| `snapToGrid(pixelCoords, subdivisions)` | Snaps to tile grid with optional subdivision |
| `pointShape(position)` | Returns `QPainterPath` for a point object marker |
| `pointInteractionShape(object)` | Returns `QPainterPath` for hit-testing a point object |
| `lineToPolygon(start, end)` | Converts a line to a 5-pixel-wide polygon for polyline hit-testing |

### Render Flags

`RenderFlag` is a bitmask enum used to toggle optional rendering features:

```
ShowTileObjectOutlines  = 0x1   // Outlines around tile objects
ShowTileCollisionShapes = 0x2   // Per-tile collision shape overlays
ShowTileAnimations      = 0x4   // Animate tiles (default: on)
```

The default value of `mFlags` is `ShowTileAnimations`. Flags are read using `testFlag(RenderFlag)` and written using `setFlag()` or `setFlags()`.

### `RenderTileCallback`

[src/libtiled/maprenderer.h:144]() defines:

```
using RenderTileCallback = std::function<void (QPoint, const QPointF &)>;
```

This callback is invoked for each tile that falls within the exposed rectangle. Arguments are the tile position (in tile coordinates) and the screen position. This decouples tile iteration from the actual rendering, allowing callers such as tools and automapping to hook into the traversal.

### `CellType` Enum

```
CellType { OrthogonalCells, HexagonalCells }
```

Set via `setCellType()` in the constructor of concrete renderers. `HexagonalRenderer` sets `HexagonalCells`; `StaggeredRenderer` resets it to `OrthogonalCells`. `CellRenderer` reads this to decide how to handle hex rotation flags on cells.

Sources: [src/libtiled/maprenderer.h:50-295](), [src/libtiled/maprenderer.cpp:144-360]()

---

## Factory Method

[src/libtiled/maprenderer.cpp:345-359]() implements:

```cpp
std::unique_ptr<MapRenderer> MapRenderer::create(const Map *map)
```

It switches on `map->orientation()` and constructs the appropriate concrete renderer:

**Factory dispatch diagram**

```mermaid
flowchart TD
    A["MapRenderer::create(map)"] --> B{"map->orientation()"}
    B -->|"Map::Isometric"| C["new IsometricRenderer(map)"]
    B -->|"Map::Staggered"| D["new StaggeredRenderer(map)"]
    B -->|"Map::Hexagonal"| E["new HexagonalRenderer(map)"]
    B -->|"Map::Oblique"| F["new ObliqueRenderer(map)"]
    B -->|"default"| G["new OrthogonalRenderer(map)"]
```

This method is called from `MapDocument`, tools, and the `CellRenderer` internally when rendering tile collision shapes (where a temporary 1×1 map is created with the tileset's orientation).

Sources: [src/libtiled/maprenderer.cpp:345-359]()

---

## Concrete Renderer Implementations

### `OrthogonalRenderer`

File: [src/libtiled/orthogonalrenderer.cpp](), [src/libtiled/orthogonalrenderer.h]()

The simplest renderer. Tiles are laid out in a rectangular grid. Pixel and screen coordinates are identical.

- `tileToScreenCoords(x, y)` = `(x * tileWidth, y * tileHeight)`
- `screenToTileCoords(x, y)` = `(x / tileWidth, y / tileHeight)`
- `drawTileLayer` respects `map()->renderOrder()`, supporting `RightDown`, `RightUp`, `LeftDown`, `LeftUp`
- `drawGrid` draws vertical and horizontal dashed lines, respecting finite map bounds
- `drawMapObject` handles all `MapObject::Shape` variants with shadow effects

### `IsometricRenderer`

File: [src/libtiled/isometricrenderer.cpp](), [src/libtiled/isometricrenderer.h]()

Renders diamond-shaped tiles. The map origin is offset horizontally by `height * tileWidth / 2`.

Key coordinate relations:
- `tileToScreenCoords(x, y)` = `((x-y) * tileWidth/2 + originX, (x+y) * tileHeight/2)`
- `screenToTileCoords(x, y)` = `(tileY + tileX, tileY - tileX)` after adjusting for origin
- `pixelToScreenCoords` applies the same isometric projection but uses `tileHeight` as the scale factor for both axes

Private helpers:
- `transform()` — returns a `QTransform` that rotates 45° and scales for use with ellipse/capsule objects
- `pixelRectToScreenPolygon()` — projects a pixel-space rectangle to a 4-point screen polygon
- `tileRectToScreenPolygon()` — projects a tile-space rectangle to a diamond polygon

`drawTileLayer` uses a diagonal traversal pattern, iterating in zigzag rows to maintain correct painter ordering.

### `HexagonalRenderer`

File: [src/libtiled/hexagonalrenderer.cpp](), [src/libtiled/hexagonalrenderer.h]()

Handles both pointy-topped (`StaggerY`) and flat-topped (`StaggerX`) hexagonal layouts, and supports `StaggerEven`/`StaggerOdd` row offset variants.

Uses the inner struct `RenderParams` computed from the map:

| Field | Description |
|---|---|
| `sideLengthX` / `sideLengthY` | Length of the flat side of a hexagon |
| `sideOffsetX` / `sideOffsetY` | Offset to the start of the flat side |
| `columnWidth` / `rowHeight` | Distance between adjacent columns/rows |
| `tileWidth` / `tileHeight` | Total bounding width/height of a hex cell |
| `staggerX` | Whether columns (X) are staggered |
| `staggerEven` | Whether even columns/rows are offset |

`screenToTileCoords` determines the nearest hex cell by computing the distance to center candidates of up to 4 neighboring cells.

`tileToScreenPolygon(x, y)` returns the 8-point polygon for a hexagonal tile at the given tile coordinates.

`snapToGrid` overrides the base to snap to hex vertices (and optionally the center when subdivisions > 1).

### `StaggeredRenderer`

File: [src/libtiled/staggeredrenderer.cpp](), [src/libtiled/staggeredrenderer.h]()

Extends `HexagonalRenderer` for isometric staggered maps. Tiles are isometric diamonds arranged in a staggered rectangular grid. The map has a rectangular bounding shape.

The only override is `screenToTileCoords`, which uses a different algorithm based on the isometric diamond geometry (line-slope comparisons on the tile corners) rather than the distance-to-center approach used by `HexagonalRenderer`.

`CellType` is reset to `OrthogonalCells` because tile flip/rotation flags on staggered maps follow the orthogonal convention.

---

## `CellRenderer`

Defined in [src/libtiled/maprenderer.h:325-352]() and implemented in [src/libtiled/maprenderer.cpp:418-665]().

`CellRenderer` is a stateful helper class that batches tile draw calls for performance. It uses `QPainter::drawPixmapFragments()` to submit multiple tile fragments in a single call.

**CellRenderer render flow diagram**

```mermaid
sequenceDiagram
    participant "Caller" as caller
    participant "CellRenderer" as cr
    participant "QPainter" as painter
    caller->>cr: "render(cell, pos, size, origin)"
    cr->>cr: "resolve animated frame via tile->currentFrameTile()"
    alt "tile == nullptr or image null"
        cr->>painter: "renderMissingImageMarker()"
    else "same tile as previous"
        cr->>cr: "append to mFragments"
    else "different tile"
        cr->>cr: "flush() previous tile"
        cr->>cr: "append to mFragments"
    end
    caller->>cr: "flush() (or destructor)"
    cr->>painter: "drawPixmapFragments(mFragments, tinted(image))"
    opt "ShowTileCollisionShapes"
        cr->>cr: "paintTileCollisionShapes()"
    end
```

### Key Implementation Details

- **Batching**: Fragments accumulate in `mFragments: QVector<QPainter::PixmapFragment>`. A flush occurs when the tile changes or the vector reaches `USHRT_MAX` entries.
- **Tinting**: The `tinted()` static function applies a color multiply + alpha blend to produce a tinted pixmap. Results are cached in a `QCache<TintedKey, QPixmap>` limited to 100 MB.
- **Flipping and rotation**: `Cell` flip flags (`flippedHorizontally`, `flippedVertically`, `flippedAntiDiagonally`) are translated into `fragment.scaleX`, `fragment.scaleY`, and `fragment.rotation`. Hex cells interpret `flippedAntiDiagonally` and `rotatedHexagonal120` as 60° and 120° rotations.
- **OpenGL workaround**: A Qt bug ([src/libtiled/maprenderer.cpp:526-533]()) causes `drawPixmapFragments` to be skipped for certain Qt versions when using OpenGL. In that case, `CellRenderer` falls back to individual `drawPixmap` calls with explicit transforms.
- **Collision shapes**: When `ShowTileCollisionShapes` is set and the tile has an `objectGroup`, `paintTileCollisionShapes()` creates a temporary 1×1 `Map` and `MapRenderer` to draw each collision object in the tile's local coordinate space, then transforms it to screen space using the fragment's transform.
- **Missing image**: If a tile has no image, `renderMissingImageMarker()` draws a black rectangle with a red X.
- **Aspect ratio**: When a tileset uses `Tileset::PreserveAspectFit` fill mode, the fragment's scale is set to `min(scaleX, scaleY)`.

### `CellRenderer::Origin`

```
Origin { TopLeft, BottomLeft }
```

Tile layers use `BottomLeft` (tiles render upward from the bottom-left corner). Object tiles use `TopLeft`. The `fragment.y` is adjusted accordingly.

Sources: [src/libtiled/maprenderer.cpp:418-665](), [src/libtiled/maprenderer.h:325-352]()

---

## Grid Drawing

Each renderer implements `drawGrid(QPainter*, QRectF, QColor, QSize gridMajor)`. The base class provides `setupGridPens()` which computes two dashed pens:

- `gridPen` — for minor grid lines
- `majorGridPen` — for lines at multiples of `gridMajor.width()` / `gridMajor.height()`

Both pens auto-fade when the grid cell is smaller than ~3 screen pixels (controlled by `mPainterScale`) to avoid visual noise at low zoom levels. The dash offset is aligned to the grid start position so dashes line up across tiles.

Sources: [src/libtiled/maprenderer.cpp:361-388](), [src/libtiled/orthogonalrenderer.cpp:228-271](), [src/libtiled/isometricrenderer.cpp:209-248](), [src/libtiled/hexagonalrenderer.cpp:94-279]()

---

## Object Rendering

`drawMapObject(QPainter*, MapObject*, MapObjectColors)` is implemented by each renderer. `MapObjectColors` carries a `main` color and a `fill` color.

Object shapes handled:

| `MapObject::Shape` | Rendered as |
|---|---|
| `Rectangle` | Filled/stroked rect; 20×20 square if null-sized |
| `Ellipse` | Ellipse (or rect if only one dimension is zero) |
| `Capsule` | Rounded rect with radius = min(w,h)/2 |
| `Polygon` | Filled polygon |
| `Polyline` | Stroked polyline with thick start point |
| `Text` | `QPainter::drawText` with `textData.font` and `textData.color` |
| `Point` | Pin marker via `drawPointObject()` |

All non-tile shapes are drawn with a black shadow offset for readability. The shadow offset distance scales inversely with `painterScale()` so it remains visually consistent across zoom levels.

For isometric maps, non-tile objects (rectangles, ellipses) are projected into screen space using `pixelRectToScreenPolygon()`. The outline becomes a 4-sided diamond shape.

Sources: [src/libtiled/orthogonalrenderer.cpp:344-504](), [src/libtiled/isometricrenderer.cpp:340-483]()

---

# Page: Tool System

# Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/abstractobjecttool.cpp
- src/tiled/abstractobjecttool.h
- src/tiled/abstracttilefilltool.cpp
- src/tiled/abstracttilefilltool.h
- src/tiled/abstracttiletool.cpp
- src/tiled/abstracttiletool.h
- src/tiled/abstracttool.cpp
- src/tiled/abstracttool.h
- src/tiled/bucketfilltool.cpp
- src/tiled/bucketfilltool.h
- src/tiled/capturestamphelper.cpp
- src/tiled/capturestamphelper.h
- src/tiled/eraser.cpp
- src/tiled/eraser.h
- src/tiled/mapitem.cpp
- src/tiled/mapitem.h
- src/tiled/mapobjectitem.cpp
- src/tiled/mapobjectitem.h
- src/tiled/mapscene.cpp
- src/tiled/mapscene.h
- src/tiled/objectselectionitem.cpp
- src/tiled/objectselectionitem.h
- src/tiled/objectselectiontool.cpp
- src/tiled/objectselectiontool.h
- src/tiled/scriptedaction.cpp
- src/tiled/scriptedaction.h
- src/tiled/scriptedtool.cpp
- src/tiled/scriptedtool.h
- src/tiled/shapefilltool.cpp
- src/tiled/shapefilltool.h
- src/tiled/stampbrush.cpp
- src/tiled/stampbrush.h
- src/tiled/toolmanager.cpp
- src/tiled/toolmanager.h

</details>



The Tiled Map Editor Tool System is the core framework that manages all interactive editing tools available to users in the editor. This includes object selection, tile painting, shape filling, terrain editing, and other operations that allow users to interact with and modify maps.

This page covers the architecture and functionality of the tool system itself, not the specifics of each individual tool. For information about tile painting tools specifically, see [Painting Tools](#6.2). For automapping, see [Automapping System](#6.3).

## Architecture Overview

All tools inherit from `AbstractTool` ([src/tiled/abstracttool.h]()). Two abstract intermediate classes specialize behavior for tile-layer editing and object-layer editing respectively. Concrete tools implement the specific editing logic.

**AbstractTool class hierarchy**

```mermaid
classDiagram
    class AbstractTool {
        +Id mId
        +QString mName
        +QIcon mIcon
        +QKeySequence mShortcut
        +Layer::TypeFlag mTargetLayerType
        +activate(MapScene*)
        +deactivate(MapScene*)
        +mouseEntered()
        +mouseLeft()
        +mouseMoved(QPointF, Qt::KeyboardModifiers)
        +mousePressed(QGraphicsSceneMouseEvent*)
        +mouseReleased(QGraphicsSceneMouseEvent*)
        +mouseDoubleClicked(QGraphicsSceneMouseEvent*)
        +modifiersChanged(Qt::KeyboardModifiers)
        +keyPressed(QKeyEvent*)
        +languageChanged()
        +mapDocumentChanged(MapDocument*, MapDocument*)
        +changeEvent(ChangeEvent)
        +updateEnabledState()
        +populateToolBar(QToolBar*)
        +setStatusInfo(QString)
        +toolManager() ToolManager*
        +mapScene() MapScene*
        +mapDocument() MapDocument*
        +currentLayer() Layer*
    }

    class AbstractTileTool {
        +BrushItem* mBrushItem
        +QPoint mTilePosition
        +TilePositionMethod mTilePositionMethod
        +tilePositionChanged(QPoint)
        +brushItem() BrushItem*
        +tilePosition() QPoint
        +currentTileLayer() TileLayer*
        +updateBrushVisibility()
        +updateStatusInfo()
    }

    class AbstractObjectTool {
        +SelectionBehavior enum
        +mapObjectsAt(QPointF) QList
        +topMostMapObjectAt(QPointF) MapObject*
        +filterMapObjects(QList)
        +currentObjectGroup() ObjectGroup*
        +showContextMenu(MapObject*, QPoint)
    }

    class AbstractTileFillTool {
        +FillMethod enum
        +mFillMethod
        +mStamp TileStamp
        +mWangSet WangSet*
        +updatePreview(QRegion)
        +clearOverlay()
        +applyPreview(QString)
        +populateToolBar(QToolBar*)
    }

    class ObjectSelectionTool {
        +Action enum
        +Mode enum
        +startSelecting()
        +startMoving()
        +startMovingOrigin()
        +startRotating()
        +startResizing()
        +finishMoving()
        +finishRotating()
        +finishResizing()
        +abortCurrentAction()
        +updateHandlesAndOrigin()
    }

    class StampBrush {
        +BrushBehavior enum
        +BrushState enum
        +mStamp TileStamp
        +beginPaint()
        +doPaint()
        +beginCapture()
        +endCapture()
        +setStamp(TileStamp)
        +setRandom(bool)
        +setWangFill(bool)
        +setWangSet(WangSet*)
    }

    class WangBrush {
        +BrushMode enum
        +setWangSet(WangSet*)
    }

    class BucketFillTool {
        +makeConnections()
        +clearConnections()
    }

    class ShapeFillTool {
        +ShapeType enum
    }

    class Eraser {
        +Mode enum
        +doErase(bool)
        +eraseArea() QRect
    }

    class ScriptedTool {
        +mScriptObject QJSValue
        +setName(QString)
        +setIcon(QString)
    }

    AbstractTool <|-- AbstractTileTool
    AbstractTool <|-- AbstractObjectTool
    AbstractTileTool <|-- AbstractTileFillTool
    AbstractTileTool <|-- StampBrush
    AbstractTileTool <|-- WangBrush
    AbstractTileTool <|-- Eraser
    AbstractTileTool <|-- ScriptedTool
    AbstractObjectTool <|-- ObjectSelectionTool
    AbstractTileFillTool <|-- BucketFillTool
    AbstractTileFillTool <|-- ShapeFillTool
```

Sources:
- [src/tiled/abstracttool.h:1-150]()
- [src/tiled/abstracttiletool.h:1-100]()
- [src/tiled/abstractobjecttool.h:1-100]()
- [src/tiled/abstracttilefilltool.h:1-100]()
- [src/tiled/objectselectiontool.h:42-190]()
- [src/tiled/stampbrush.h:43-170]()
- [src/tiled/bucketfilltool.h:1-60]()
- [src/tiled/shapefilltool.h:1-80]()
- [src/tiled/eraser.h:1-60]()
- [src/tiled/scriptedtool.h:1-100]()

## ToolManager

`ToolManager` ([src/tiled/toolmanager.h]()) is the central registry for all editing tools. It owns a `QActionGroup` in which each registered tool gets a `QAction`. The action group enforces mutual exclusivity — only one tool is active at a time.

| Method | Purpose |
|---|---|
| `registerTool(AbstractTool*)` | Adds a tool, creates its `QAction`, wires signals |
| `unregisterTool(AbstractTool*)` | Removes a tool and its action |
| `selectTool(AbstractTool*)` | Activates the given tool |
| `setMapDocument(MapDocument*)` | Propagates the active document to all tools |
| `createShortcuts(QWidget*)` | Creates `QShortcut` instances parented to a widget |
| `findTool<Tool>()` | Returns the first registered tool matching the type |
| `autoSwitchTool()` | Selects the best tool for the current layer type |

**Tool registration and activation flow**

```mermaid
sequenceDiagram
    participant "MapEditor" as MapEditor
    participant "ToolManager" as ToolManager
    participant "AbstractTool" as AbstractTool
    participant "MapScene" as MapScene

    MapEditor->>ToolManager: "registerTool(tool)"
    ToolManager->>AbstractTool: "setMapDocument(mapDocument)"
    ToolManager->>AbstractTool: "updateEnabledState()"
    ToolManager-->>MapEditor: "QAction*"

    MapEditor->>ToolManager: "selectTool(tool)"
    ToolManager->>ToolManager: "setSelectedTool(tool)"
    ToolManager->>MapScene: "setSelectedTool(tool)"
    MapScene->>AbstractTool: "activate(MapScene*)"
    AbstractTool-->>MapScene: "(sets up visual items)"
    ToolManager->>ToolManager: "emit selectedToolChanged(tool)"
```

### Layer-type Auto-switching

`ToolManager` remembers the last selected tool for each layer type in `mSelectedToolForLayerType`. When the user switches the current layer, `currentLayerChanged()` is called and `scheduleAutoSwitchTool()` queues a deferred call to `autoSwitchTool()`. This selects the most recently used tool for that layer type, or the first enabled tool if none is stored.

Each tool declares its target layer type via `AbstractTool::setTargetLayerType()`. `AbstractTool::updateEnabledState()` enables/disables the tool based on whether the current layer matches the declared target type.

### Shortcut Toggle Behavior

`createShortcuts()` replaces the shortcut on each `QAction` with a `QShortcut` instance. This enables a toggle behavior: pressing a shortcut when the tool is already selected switches back to `mPreviousSelectedTool` instead of re-selecting the same tool.

Sources:
- [src/tiled/toolmanager.h:44-135]()
- [src/tiled/toolmanager.cpp:34-370]()
- [src/tiled/abstracttool.h:1-150]()

## Tool System Integration

The Tool System connects `ToolManager`, `MapScene`, `MapDocument`, and the concrete tools. `MapScene` holds a reference to the currently active tool (`mSelectedTool`) and forwards all input events to it.

**Key relationships between tool system components**

```mermaid
flowchart TD
    ToolManager["ToolManager\n(toolmanager.h)"] -->|"registerTool / selectTool"| AbstractTool["AbstractTool\n(abstracttool.h)"]
    ToolManager -->|"setSelectedTool"| MapScene["MapScene\n(mapscene.h)"]
    MapScene -->|"activate / deactivate"| AbstractTool
    AbstractTool -->|"mapDocument()"| MapDocument["MapDocument\n(mapdocument.h)"]
    AbstractTool -->|"mapScene()"| MapScene
    MapScene -->|"contains"| MapItem["MapItem\n(mapitem.h)"]
    MapItem -->|"child item"| ObjectSelectionItem["ObjectSelectionItem\n(objectselectionitem.h)"]
    MapItem -->|"child item"| TileSelectionItem["TileSelectionItem"]
    AbstractTileTool["AbstractTileTool\n(abstracttiletool.h)"] -->|"adds/removes"| BrushItem["BrushItem\n(brushitem.h)"]
    MapScene -->|"dispatches mouse/key events to"| AbstractTool
    MapDocument -->|"undoStack()"| QUndoStack["QUndoStack"]
    AbstractTool -->|"push undo commands"| QUndoStack
```

Sources:
- [src/tiled/mapscene.cpp:171-204]()
- [src/tiled/mapscene.cpp:519-553]()
- [src/tiled/mapitem.cpp:131-205]()
- [src/tiled/toolmanager.cpp:60-130]()
- [src/tiled/abstracttiletool.cpp:61-71]()

## Tool Lifecycle

Every tool follows a lifecycle managed by `MapScene::setSelectedTool()`. When switching tools, the outgoing tool's `deactivate()` is called before the incoming tool's `activate()`.

**Tool activation/deactivation lifecycle**

```mermaid
stateDiagram-v2
    [*] --> "Inactive"
    "Inactive" --> "Active": "activate(MapScene*)"
    "Active" --> "Inactive": "deactivate(MapScene*)"

    "Active" --> "Hovering": "mouseEntered()"
    "Hovering" --> "Active": "mouseLeft()"

    "Hovering" --> "Pressed": "mousePressed()"
    "Pressed" --> "Hovering": "mouseReleased()"

    "Active" --> "Active": "keyPressed()"
    "Active" --> "Active": "modifiersChanged()"
    "Active" --> "Active": "changeEvent(ChangeEvent)"
```

Lifecycle phases:

1. **`activate(MapScene*)`** — Tool adds its visual items to the scene (e.g., `ObjectSelectionTool` adds resize/rotate handles; `AbstractTileTool` adds the `BrushItem`). Connections to `MapDocument` signals are established here.
2. **Input events** — `MapScene` dispatches `mousePressed()`, `mouseReleased()`, `mouseMoved()`, `mouseDoubleClicked()`, `keyPressed()` to the active tool directly.
3. **Modifier tracking** — `MapScene::eventFilter()` detects `QEvent::KeyPress`/`KeyRelease` globally and calls `modifiersChanged()` on the tool whenever keyboard modifiers change.
4. **Document changes** — `changeEvent(ChangeEvent&)` is called on the active tool when the `MapDocument` emits `changed()`, allowing tools to react (e.g., refreshing handles when objects move).
5. **`deactivate(MapScene*)`** — Visual items are removed from the scene, connections are torn down, and any in-progress action is aborted.

Sources:
- [src/tiled/objectselectiontool.cpp:364-404]()
- [src/tiled/stampbrush.cpp:70-83]()
- [src/tiled/abstracttiletool.cpp:61-71]()
- [src/tiled/mapscene.cpp:171-198]()
- [src/tiled/mapscene.cpp:637-656]()

## Event Handling

`MapScene` is the central dispatcher for all input events. It holds `mSelectedTool` and forwards events after Qt's own scene processing. Events consumed by graphics items (e.g., `MapObjectItem`) are not forwarded.

**Event dispatch path from MapScene to AbstractTool**

```mermaid
flowchart LR
    QGS["QGraphicsScene\nevent methods"] --> MapScene["MapScene\n(mapscene.cpp)"]
    MapScene -->|"mousePressEvent → mousePressed()"| Tool["AbstractTool\n(mSelectedTool)"]
    MapScene -->|"mouseReleaseEvent → mouseReleased()"| Tool
    MapScene -->|"mouseMoveEvent → mouseMoved()"| Tool
    MapScene -->|"mouseDoubleClickEvent → mouseDoubleClicked()"| Tool
    MapScene -->|"keyPressEvent → keyPressed()"| Tool
    AppEventFilter["app-level eventFilter\n(QEvent::KeyPress/Release)"] -->|"modifiersChanged()"| Tool
    MapScene -->|"Enter/Leave events → mouseEntered() / mouseLeft()"| Tool
```

Key details:
- `MapScene::mouseMoveEvent()` always calls `toolMouseMoved()`, which also re-checks modifier state.
- `MapScene::eventFilter()` is installed on `qApp` to capture global key events for modifier tracking without requiring focus.
- Mouse position is cached in `mLastMousePos` and replayed if `mSuppressMouseMoveEvents` was set during the event.

Sources:
- [src/tiled/mapscene.cpp:483-553]()
- [src/tiled/mapscene.cpp:637-670]()
- [src/tiled/mapscene.cpp:455-483]()

## Tool Types and Specializations

### Object Tools

Object tools target `Layer::ObjectGroupType` layers (set via `setTargetLayerType()` in the constructor). `AbstractObjectTool` provides the shared right-click context menu (via `showContextMenu()`), flip/rotate actions, and the `mapObjectsAt()` / `topMostMapObjectAt()` hit-test helpers.

| Tool class | Key behavior |
|---|---|
| `ObjectSelectionTool` | Rubber-band selection, drag move, rotate/resize via handles |
| `EditPolygonTool` | Per-vertex editing of polygon/polyline objects |
| `CreateObjectTool` | Inserts new `MapObject` instances |

`ObjectSelectionTool` adds `RotateHandle`, `ResizeHandle`, and `OriginIndicator` graphics items to the scene on `activate()` and removes them on `deactivate()`. The tool's internal `Action` enum (`NoAction`, `Selecting`, `Moving`, `MovingOrigin`, `Rotating`, `Resizing`) drives which update method is called during `mouseMoved()`.

Sources:
- [src/tiled/abstractobjecttool.h:40-100]()
- [src/tiled/abstractobjecttool.cpp:87-139]()
- [src/tiled/objectselectiontool.cpp:314-354]()
- [src/tiled/objectselectiontool.cpp:364-404]()
- [src/tiled/objectselectiontool.cpp:477-533]()

### Tile Tools

Tile tools target `Layer::TileLayerType`. `AbstractTileTool` handles the `BrushItem` lifecycle and converts screen coordinates to tile coordinates in `mouseMoved()` before calling `tilePositionChanged()`.

| Tool class | Key behavior |
|---|---|
| `StampBrush` | Places tile stamp patterns; supports Line/Circle modes; right-drag captures stamp |
| `Eraser` | Clears tiles; supports rectangle erase mode |
| `BucketFillTool` | Flood-fills contiguous tile regions; extends `AbstractTileFillTool` |
| `ShapeFillTool` | Fills rectangular/elliptical/diamond regions; extends `AbstractTileFillTool` |
| `WangBrush` | Paints Wang terrain tiles with automatic neighbor-aware transitions |
| `ScriptedTool` | Wraps a JavaScript object, delegating events to script callbacks |

`AbstractTileFillTool` handles the fill-method toggle (stamp/random/Wang) and shared stamp actions (flip, rotate). Concrete fill tools only need to implement `tilePositionChanged()` and `mousePressed()`.

Sources:
- [src/tiled/abstracttiletool.cpp:37-109]()
- [src/tiled/stampbrush.cpp:43-66]()
- [src/tiled/eraser.cpp:33-42]()
- [src/tiled/bucketfilltool.cpp:37-46]()
- [src/tiled/abstracttilefilltool.cpp:33-59]()
- [src/tiled/scriptedtool.cpp:42-80]()

### Scripted Tools

`ScriptedTool` ([src/tiled/scriptedtool.h]()) allows JavaScript scripts to register custom tools via the `tiled` scripting API. It extends `AbstractTileTool` and stores a `QJSValue mScriptObject`. On construction it reads `name`, `icon`, `toolBarActions`, `usesSelectedTiles`, `targetLayerType` from the script object's properties, then sets itself as the object's prototype so that script code can call methods like `map()` or `setStatusInfo()` directly.

Event methods (`activate`, `deactivate`, `mousePressed`, etc.) call the matching property on `mScriptObject` if it exists.

Sources:
- [src/tiled/scriptedtool.cpp:42-200]()
- [src/tiled/scriptedtool.h:1-100]()

## Tool Visualization

Tools provide visual feedback through `QGraphicsItem` subclasses added to `MapScene`:

| Visual element | Class | Used by |
|---|---|---|
| Tile paint preview | `BrushItem` | All `AbstractTileTool` subclasses |
| Wang fill preview | `WangBrushItem` (subclass of `BrushItem`) | `AbstractTileFillTool` subclasses |
| Object selection outlines | `MapObjectOutline` (inside `ObjectSelectionItem`) | Always-on when objects are selected |
| Object name labels | `MapObjectLabel` (inside `ObjectSelectionItem`) | Shown per preferences |
| Rotate handles | `RotateHandle` (inner class in `objectselectiontool.cpp`) | `ObjectSelectionTool` |
| Resize handles | `ResizeHandle` (inner class in `objectselectiontool.cpp`) | `ObjectSelectionTool` |
| Rotation origin | `OriginIndicator` (inner class in `objectselectiontool.cpp`) | `ObjectSelectionTool` |
| Rubber-band selection | `SelectionRectangle` | `ObjectSelectionTool` |

`ObjectSelectionItem` is a persistent graphics item that lives inside `MapItem` (created in `MapItem::MapItem()` for editable maps). It independently tracks selected objects, hover state, and object reference arrows, keeping these synchronized with `MapDocument` signals.

Sources:
- [src/tiled/abstracttiletool.cpp:61-71]()
- [src/tiled/objectselectiontool.cpp:138-308]()
- [src/tiled/objectselectiontool.cpp:364-405]()
- [src/tiled/objectselectionitem.h:44-130]()
- [src/tiled/objectselectionitem.cpp:265-320]()
- [src/tiled/mapitem.cpp:196-204]()

## Tool States and Behaviors

Most tools maintain internal state to track their current operational mode:

```cpp
// Example from StampBrush
enum class BrushBehavior {
    Neutral,        // nothing special
    Line,           // hold shift: a line
    Circle          // hold Shift + Ctrl: a circle
};

enum class BrushState {
    Free,           // nothing special: you can move ...
    StartSet,       // starting point set, endpoint not yet chosen
    Paint,          // Painting mode - moving the mouse paints tiles
    Capture         // capturing a stamp
};
```

These states determine how the tool responds to user input at any given moment.

Sources:
- [src/tiled/stampbrush.h:127-142]()
- [src/tiled/objectselectiontool.cpp:79-88]()
- [src/tiled/wangbrush.cpp:192-248]()

## Tool Parameters and Options

Tools expose configurable options through the toolbar:

```cpp
void StampBrush::populateToolBar(QToolBar *toolBar)
{
    mStampActions->populateToolBar(toolBar, mIsRandom, mIsWangFill);
}
```

This allows users to customize tool behavior (e.g., random stamp placement, wang filling options, selection modes).

Sources:
- [src/tiled/stampbrush.cpp:283-286]()
- [src/tiled/objectselectiontool.cpp:763-769]()

## Map Modifications and Undo Integration

All edits produced by tools go through `MapDocument`'s undo stack. Tools either call `MapDocument` helper methods (which internally create and push undo commands) or push `QUndoCommand` subclasses directly.

| Approach | Example |
|---|---|
| `MapDocument` helper | `mapDocument()->paintTileLayers(...)` — used by `StampBrush::doPaint()` |
| `MapDocument` helper | `mapDocument()->eraseTileLayers(...)` — used by `Eraser::doErase()` |
| Direct command push | `mapDocument()->undoStack()->push(new TransformMapObjects(...))` — used by `ObjectSelectionTool` for moves/rotations |
| Direct command push | `mapDocument()->undoStack()->push(new ChangeMapObject(...))` — used by `AbstractObjectTool` |

Tile paint operations support a `Mergeable` flag (e.g., in `StampBrush::doPaint()`), which causes the undo system to merge consecutive strokes into a single command so that a freehand paint stroke is one undo step rather than many.

Sources:
- [src/tiled/stampbrush.cpp:389-400]()
- [src/tiled/eraser.cpp:105-118]()
- [src/tiled/objectselectiontool.cpp:457-464]()
- [src/tiled/abstractobjecttool.cpp:379-399]()

## Summary

The Tiled Tool System provides a flexible and extensible framework for implementing various editing tools. With a clear class hierarchy and well-defined interfaces, it allows for a consistent user experience while supporting diverse editing operations.

Key aspects of the system include:
- A consistent event handling model
- Visual feedback through previews and handles
- State management for complex tool behaviors
- Integration with Tiled's undo/redo system
- Support for different types of map elements (tiles, objects)

These features enable Tiled to provide a comprehensive set of editing tools while maintaining a clean and maintainable codebase.

---

# Page: Selection and Manipulation Tools

# Selection and Manipulation Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/abstractobjecttool.cpp
- src/tiled/abstractobjecttool.h
- src/tiled/abstracttool.cpp
- src/tiled/abstracttool.h
- src/tiled/mapitem.cpp
- src/tiled/mapitem.h
- src/tiled/mapobjectitem.cpp
- src/tiled/mapobjectitem.h
- src/tiled/mapscene.cpp
- src/tiled/mapscene.h
- src/tiled/objectselectionitem.cpp
- src/tiled/objectselectionitem.h
- src/tiled/objectselectiontool.cpp
- src/tiled/objectselectiontool.h
- src/tiled/scriptedaction.cpp
- src/tiled/scriptedaction.h
- src/tiled/scriptedtool.cpp
- src/tiled/scriptedtool.h
- src/tiled/toolmanager.cpp
- src/tiled/toolmanager.h

</details>



This page covers the object selection and transformation tooling in Tiled: the `ObjectSelectionTool`, its base class `AbstractObjectTool`, the handle graphics items used for resize and rotation, the `ObjectSelectionItem` visual overlay system, and the `ToolManager` that governs tool registration, shortcut management, and layer-aware switching.

For tile painting tools (stamp, bucket fill, eraser), see [6.2](#6.2). For the Wang terrain brush, see [6.4](#6.4). For the general tool framework and `AbstractTool` base class, see [6](#6). For the map scene that routes input events to tools, see [3.1](#3.1).

---

## ToolManager

`ToolManager` ([src/tiled/toolmanager.h](), [src/tiled/toolmanager.cpp]()) is the central registry for all editing tools in a map editor instance. It owns a `QActionGroup` that enforces mutual exclusion between tools.

### Responsibilities

| Responsibility | Key method |
|---|---|
| Register a tool and create its toolbar action | `registerTool(AbstractTool*)` |
| Unregister a tool | `unregisterTool(AbstractTool*)` |
| Programmatically select a tool | `selectTool(AbstractTool*)` |
| Propagate the active `MapDocument` to all tools | `setMapDocument(MapDocument*)` |
| Create keyboard shortcuts with toggle behavior | `createShortcuts(QWidget*)` |
| Auto-switch to an appropriate tool when layer type changes | `autoSwitchTool()` / `scheduleAutoSwitchTool()` |
| Retranslate all tool names on language change | `retranslateTools()` |

### Layer-Aware Tool Switching

When the active layer type changes, `ToolManager::currentLayerChanged` stores the current tool for the old layer type in `mSelectedToolForLayerType` (a `QHash<Layer::TypeFlag, AbstractTool*>`), then schedules `autoSwitchTool()` via a queued connection. On invocation, `autoSwitchTool` first tries to restore the last-used tool for the new layer type; if that is not enabled, it falls back to `firstEnabledTool()`.

[src/tiled/toolmanager.cpp:328-359]()

### Shortcut Toggle Behavior

`createShortcuts` replaces the `QAction` shortcuts with `QShortcut` instances parented to the given widget. When a shortcut fires for an already-selected tool, it switches to `mPreviousSelectedTool` instead. This makes shortcut keys act as toggles between the two most recently used tools.

[src/tiled/toolmanager.cpp:233-266]()

**Tool registration and selection flow:**

```mermaid
flowchart TD
    TM["ToolManager"]
    AG["QActionGroup\n(exclusive)"]
    AT["AbstractTool"]
    SC["QShortcut\n(per tool)"]
    MS["MapScene\n.setSelectedTool()"]
    MD["MapDocument"]

    TM -- "registerTool()" --> AG
    TM -- "createShortcuts()" --> SC
    SC -- "activated → selectTool()" --> TM
    AG -- "triggered → actionTriggered()" --> TM
    TM -- "selectedToolChanged signal" --> MS
    TM -- "setMapDocument()" --> AT
    MD -- "currentLayerChanged" --> TM
    TM -- "autoSwitchTool()" --> AT
```

Sources: [src/tiled/toolmanager.h](), [src/tiled/toolmanager.cpp]()

---

## AbstractTool

`AbstractTool` ([src/tiled/abstracttool.h]()) is the base class for all editing tools. It is a `QObject` with properties exposed to the scripting API.

### Key Properties and Virtual Interface

| Member | Purpose |
|---|---|
| `id()` | Stable `Id` used as action key in `ActionManager` |
| `targetLayerType` | Bitmask of `Layer::TypeFlag`; tool auto-disables when current layer does not match |
| `activate(MapScene*)` | Called when the tool becomes active; stores `mMapScene` |
| `deactivate(MapScene*)` | Cleanup; clears `mMapScene` |
| `mousePressed/Released/Moved/DoubleClicked` | Input event handlers forwarded from `MapScene` |
| `modifiersChanged(Qt::KeyboardModifiers)` | Called when Shift/Alt/Ctrl state changes |
| `updateEnabledState()` | Recalculates `isEnabled()` based on `mMapDocument` and `targetLayerType` |
| `changeEvent(ChangeEvent&)` | Reacts to document change events |

`MapScene` routes all mouse and key events to the currently selected tool via `mSelectedTool`. See `MapScene::mousePressEvent` and friends in [src/tiled/mapscene.cpp:519-554]().

---

## AbstractObjectTool

`AbstractObjectTool` ([src/tiled/abstractobjecttool.h](), [src/tiled/abstractobjecttool.cpp]()) extends `AbstractTool` for tools that operate on object layers (`Layer::ObjectGroupType`). It provides:

- A standard right-click context menu (`showContextMenu`)
- Toolbar actions for flip-horizontal, flip-vertical, rotate-left, rotate-right (keyboard shortcuts: `X`, `Y`, `Shift+Z`, `Z`)
- Helper methods to query objects at a scene position
- Layer-selection filtering via the `SelectionBehavior` preference

### SelectionBehavior

`AbstractObjectTool::ourSelectionBehavior` is a persistent `Preference<SelectionBehavior>` with three values:

| Value | Behavior |
|---|---|
| `AllLayers` | Pick any unlocked object regardless of selected layers |
| `PreferSelectedLayers` | Prefer objects on selected layers, fall back to any layer |
| `SelectedLayers` | Only pick objects on currently selected layers |

This is consulted by `topMostMapObjectAt` and `mapObjectsAt` when resolving which object is under the cursor.

[src/tiled/abstractobjecttool.cpp:216-275]()

### Context Menu Operations

The right-click context menu is built in `showContextMenu` and offers:

- Duplicate objects (`Ctrl+D`)
- Remove objects
- Flip/rotate (also available via toolbar actions)
- Raise / Lower / Raise to Top / Lower to Bottom (Page Up/Down, Home, End)
- Save as template
- Detach from template
- Replace with template
- Reset instances
- Reset tile size
- Convert rectangles to polygons
- Apply collision shapes to selected tiles

[src/tiled/abstractobjecttool.cpp:477-800]() (approximate range; see the full file)

---

## ObjectSelectionTool

`ObjectSelectionTool` ([src/tiled/objectselectiontool.h](), [src/tiled/objectselectiontool.cpp]()) is the primary object manipulation tool, activated by the `S` key. It inherits from `AbstractObjectTool`.

### Action State Machine

The tool tracks its current operation through the `Action` enum:

```mermaid
stateDiagram-v2
    [*] --> "NoAction"
    "NoAction" --> "Selecting" : "drag on empty area"
    "NoAction" --> "Moving" : "drag on object / Alt+drag"
    "NoAction" --> "MovingOrigin" : "drag on OriginIndicator"
    "NoAction" --> "Rotating" : "drag on RotateHandle"
    "NoAction" --> "Resizing" : "drag on ResizeHandle"
    "Selecting" --> "NoAction" : "mouseReleased"
    "Moving" --> "NoAction" : "finishMoving()"
    "MovingOrigin" --> "NoAction" : "finishMovingOrigin()"
    "Rotating" --> "NoAction" : "finishRotating()"
    "Resizing" --> "NoAction" : "finishResizing()"
    "Moving" --> "NoAction" : "Escape → abortCurrentAction()"
    "Rotating" --> "NoAction" : "Escape → abortCurrentAction()"
    "Resizing" --> "NoAction" : "Escape → abortCurrentAction()"
```

[src/tiled/objectselectiontool.h:81-88](), [src/tiled/objectselectiontool.cpp:477-533]()

### Mode (Resize vs. Rotate)

When objects are selected, clicking a selected object a second time toggles between `Resize` mode and `Rotate` mode. In `Resize` mode, the eight `ResizeHandle` items are interactive; in `Rotate` mode, the four corner `RotateHandle` items are used. The `OriginIndicator` is always shown and can be repositioned by dragging.

[src/tiled/objectselectiontool.cpp:680-693]()

### Selection Rectangle

A rubber-band `SelectionRectangle` graphics item is added to the scene during `Selecting` and removed on mouse release. Two modes are supported and toggled via toolbar actions (`mSelectIntersected`, `mSelectContained`), stored in `ourSelectionMode` (`Preference<Qt::ItemSelectionMode>`):

| Mode | Qt constant | Behavior |
|---|---|---|
| Touch | `Qt::IntersectsItemShape` | Select objects that the rectangle touches |
| Enclose | `Qt::ContainsItemShape` | Only select objects fully inside the rectangle |

Holding `Alt` while dragging inverts the current mode.

[src/tiled/objectselectiontool.cpp:310-354]()

### Keyboard Movement

Arrow keys move selected objects by 1 unit. Holding `Shift` moves by one full tile size (width/height). The movement is submitted as a `TransformMapObjects` undo command.

[src/tiled/objectselectiontool.cpp:407-465]()

### Alt+Click and Right-Click Menus

- **Left-click + Alt**: Cycles through stacked objects at the click position, selecting the next unselected object in depth order.
- **Right-click + Alt**: Opens a menu listing all objects under the cursor by name or class, allowing direct selection or multi-selection with Shift/Ctrl.

[src/tiled/objectselectiontool.cpp:572-619](), [src/tiled/objectselectiontool.cpp:643-669]()

### Double-Click

Double-clicking a polygon or polyline object automatically switches the tool to `EditPolygonTool` via `toolManager()->selectTool(...)`.

[src/tiled/objectselectiontool.cpp:727-738]()

---

## Handle Graphics Items

Four internal `QGraphicsItem` subclasses implement the interactive transformation handles. All inherit from `Handle`, which sets `ItemIgnoresTransformations` so handles render at a fixed screen size regardless of zoom level.

**Class hierarchy and handle types:**

```mermaid
classDiagram
    direction TB
    class "QGraphicsItem" {
    }
    class "Handle" {
        +setUnderMouse(bool)
        #mUnderMouse : bool
    }
    class "OriginIndicator" {
        +paint()
    }
    class "RotateHandle" {
        -mArrow : QPainterPath
        +paint()
    }
    class "ResizeHandle" {
        -mAnchorPosition : AnchorPosition
        -mResizingOrigin : QPointF
        -mResizingLimitHorizontal : bool
        -mResizingLimitVertical : bool
        +anchorPosition() AnchorPosition
        +resizingOrigin() QPointF
        +paint()
    }

    "QGraphicsItem" <|-- "Handle"
    "Handle" <|-- "OriginIndicator"
    "Handle" <|-- "RotateHandle"
    "Handle" <|-- "ResizeHandle"
```

[src/tiled/objectselectiontool.cpp:138-307]()

### AnchorPosition Enum

Eight anchor positions are defined, driving both handle placement and resize direction constraints:

```
TopLeftAnchor    TopAnchor    TopRightAnchor
LeftAnchor                   RightAnchor
BottomLeftAnchor BottomAnchor BottomRightAnchor
```

Corner anchors (0–3) host `RotateHandle` items. All eight positions host `ResizeHandle` items. Edge-only anchors (Top, Bottom) constrain horizontal movement; Left/Right anchors constrain vertical movement.

[src/tiled/objectselectiontool.cpp:62-75](), [src/tiled/objectselectiontool.cpp:248-273]()

### Handle Position Update

`updateHandlesImpl(bool resetOriginIndicator)` computes the bounding rectangle of all selected objects in screen space (accounting for object rotation, layer offsets, and parallax), then positions all twelve handles and the origin indicator accordingly. For a single selected object, handles are oriented to match the object's rotation.

[src/tiled/objectselectiontool.cpp:980-1072]()

---

## Transformation Implementation

### Moving

`startMoving` records the initial position, size, polygon, and rotation of each selected object into `mMovingObjects`. During `updateMovingItems`, positions are updated live on the graphics items for visual feedback. On `finishMoving`, a single `TransformMapObjects` undo command is pushed to the `MapDocument`'s undo stack.

Snapping during move respects the `SnapHelper` (grid snapping, fine grid, and pixel snapping based on modifier keys).

[src/tiled/objectselectiontool.cpp:1100-1200]() (approximate range)

### Rotating

Rotation is computed relative to the `mOriginPos` (position of the `OriginIndicator`). The angle delta from the start angle to the current mouse angle is applied to each object's stored rotation. Holding `Ctrl` snaps rotation to 15-degree increments.

### Resizing

Resizing is handled differently for pixel-space objects (non-tile, non-text shapes) vs. screen-space objects (tile objects, text). For single-object selection, `updateResizingSingleItem` computes the new size and position analytically from the dragged handle and its opposite anchor (`resizingOrigin`). For multi-object selection, a uniform scale is applied.

---

## ObjectSelectionItem

`ObjectSelectionItem` ([src/tiled/objectselectionitem.h](), [src/tiled/objectselectionitem.cpp]()) is a `QGraphicsObject` owned by `MapItem` (z-value `10000 - 1`). It manages all visual overlays for the selected state — it does not itself draw anything but parents child items.

### Child Items Managed

| Item Type | Class | Purpose |
|---|---|---|
| Selection outline | `MapObjectOutline` | Animated marching-ants dashed border around selected objects |
| Hover outline | `MapObjectOutline` (role=`HoverIndicator`) | Static outline for the `aboutToBeSelected` preview set |
| Name label | `MapObjectLabel` | Rounded colored badge displaying `MapObject::name()` |
| Hover highlight | `MapObjectItem` | Semi-transparent object rendering when hovering |
| Object references | `ObjectReferenceItem` | Lines between objects connected by object-reference properties |

[src/tiled/objectselectionitem.h:122-129]()

### Label Visibility Modes

Three modes are controlled by `Preferences::objectLabelVisibility()`:

| Mode | Labels shown |
|---|---|
| `NoObjectLabels` | Only hovered object (if `labelForHoveredObject` pref is set) |
| `SelectedObjectLabels` | Selected objects + hovered |
| `AllObjectLabels` | Every object on visible, unhidden layers |

[src/tiled/objectselectionitem.cpp:794-828]()

### MapObjectOutline Rendering

`MapObjectOutline` animates a marching-ants effect by starting a `startTimer(100)` in its constructor (selection role only). Each tick increments `mOffset`, which shifts the dash pattern on the black dashed pen drawn over a solid white pen.

[src/tiled/objectselectionitem.cpp:58-166]()

### MapObjectLabel Rendering

`MapObjectLabel` positions itself above the object's bounding box center, using `QFontMetricsF` to measure the object name text. It draws a drop-shadow rounded rectangle followed by a colored rounded rectangle (object's effective color), then white text over black shadow text.

[src/tiled/objectselectionitem.cpp:169-262]()

---

## MapObjectItem

`MapObjectItem` ([src/tiled/mapobjectitem.h](), [src/tiled/mapobjectitem.cpp]()) is the `QGraphicsItem` that renders a `MapObject` in the scene. It lives inside the `ObjectGroupItem` hierarchy under `MapItem`.

Key behaviors:

- `syncWithMapObject()` updates position, rotation, bounding rect, tooltip, and visibility from the `MapObject` data.
- `shape()` returns a `QPainterPath` used for hit testing. For tile objects with `preciseTileObjectSelection` enabled, it delegates to `MapObject::tileObjectShape()` for pixel-accurate selection.
- `paint()` calls `MapRenderer::drawMapObject()`.
- When used as a hover indicator (`mIsHoveredIndicator = true`), it renders at reduced opacity with a dashed outline overlay.

[src/tiled/mapobjectitem.cpp:40-103]()

---

## Data Flow: Selection to Undo Command

The following diagram traces a resize gesture from mouse input to the undo stack.

```mermaid
sequenceDiagram
    participant "User" as U
    participant "MapScene" as MS
    participant "ObjectSelectionTool" as OST
    participant "ResizeHandle" as RH
    participant "MapObject" as MO
    participant "TransformMapObjects" as CMD
    participant "QUndoStack" as US

    U ->> MS: "mousePressEvent"
    MS ->> OST: "mousePressed(event)"
    OST ->> RH: "clicked handle detected"
    OST ->> OST: "mClickedResizeHandle set"
    U ->> MS: "mouseMoveEvent (drag)"
    MS ->> OST: "mouseMoved(pos, modifiers)"
    OST ->> OST: "startResizing()"
    OST ->> OST: "updateResizingItems(pos)"
    OST ->> MO: "setPosition() / setSize() live preview"
    U ->> MS: "mouseReleaseEvent"
    MS ->> OST: "mouseReleased(event)"
    OST ->> OST: "finishResizing()"
    OST ->> CMD: "new TransformMapObjects(doc, objects, states)"
    CMD ->> US: "push(command)"
```

Sources: [src/tiled/objectselectiontool.cpp](), [src/tiled/mapscene.cpp:519-554]()

---

## Component Relationships

```mermaid
classDiagram
    direction TB
    class "ToolManager" {
        +registerTool(AbstractTool)
        +selectTool(AbstractTool)
        +setMapDocument(MapDocument)
        +createShortcuts(QWidget)
        -mActionGroup : QActionGroup
        -mSelectedToolForLayerType : QHash
    }
    class "AbstractTool" {
        +activate(MapScene)
        +deactivate(MapScene)
        +mouseMoved()
        +mousePressed()
        +mouseReleased()
        +targetLayerType : int
        +updateEnabledState()
    }
    class "AbstractObjectTool" {
        +selectionBehavior() SelectionBehavior
        +filterMapObjects()
        +topMostMapObjectAt()
        +mapObjectsAt()
        +showContextMenu()
    }
    class "ObjectSelectionTool" {
        +activate(MapScene)
        +deactivate(MapScene)
        -mRotateHandles : RotateHandle[4]
        -mResizeHandles : ResizeHandle[8]
        -mOriginIndicator : OriginIndicator
        -mSelectionRectangle : SelectionRectangle
        -mAction : Action
        -mMode : Mode
        -updateHandlesImpl()
        -finishMoving()
        -finishRotating()
        -finishResizing()
    }
    class "Handle" {
        +setUnderMouse(bool)
    }
    class "RotateHandle" {
        -mArrow : QPainterPath
    }
    class "ResizeHandle" {
        -mAnchorPosition : AnchorPosition
        -mResizingOrigin : QPointF
    }
    class "OriginIndicator" {
    }
    class "ObjectSelectionItem" {
        -mObjectLabels : QHash
        -mObjectOutlines : QHash
        -mObjectHoverItems : QHash
        -mReferencesBySourceObject : QHash
        +updateItemPositions()
    }
    class "MapObjectItem" {
        +syncWithMapObject()
        +shape() QPainterPath
        +paint()
        -mObject : MapObject
    }
    class "MapObjectLabel" {
        +syncWithMapObject()
        +updateColor()
    }
    class "MapObjectOutline" {
        +syncWithMapObject()
        -mOffset : int
    }

    "AbstractTool" <|-- "AbstractObjectTool"
    "AbstractObjectTool" <|-- "ObjectSelectionTool"
    "ToolManager" --> "AbstractTool" : "manages"
    "Handle" <|-- "RotateHandle"
    "Handle" <|-- "ResizeHandle"
    "Handle" <|-- "OriginIndicator"
    "ObjectSelectionTool" --> "RotateHandle" : "owns [4]"
    "ObjectSelectionTool" --> "ResizeHandle" : "owns [8]"
    "ObjectSelectionTool" --> "OriginIndicator" : "owns"
    "ObjectSelectionItem" --> "MapObjectLabel" : "creates"
    "ObjectSelectionItem" --> "MapObjectOutline" : "creates"
    "ObjectSelectionItem" --> "MapObjectItem" : "hover indicator"
```

Sources: [src/tiled/abstracttool.h](), [src/tiled/abstractobjecttool.h](), [src/tiled/objectselectiontool.h](), [src/tiled/objectselectionitem.h](), [src/tiled/mapobjectitem.h](), [src/tiled/toolmanager.h]()

---

# Page: Painting Tools

# Painting Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/abstracttilefilltool.cpp
- src/tiled/abstracttilefilltool.h
- src/tiled/abstracttiletool.cpp
- src/tiled/abstracttiletool.h
- src/tiled/bucketfilltool.cpp
- src/tiled/bucketfilltool.h
- src/tiled/capturestamphelper.cpp
- src/tiled/capturestamphelper.h
- src/tiled/eraser.cpp
- src/tiled/eraser.h
- src/tiled/shapefilltool.cpp
- src/tiled/shapefilltool.h
- src/tiled/stampbrush.cpp
- src/tiled/stampbrush.h

</details>



This page documents the painting tools in the Tiled Map Editor, which provide various ways to place tiles on a map. It covers the StampBrush, WangBrush (Terrain Brush), BucketFillTool, and ShapeFillTool classes, along with their supporting systems. For information about selection and object manipulation tools, see [Selection and Manipulation Tools](#6.1).

## Overview of Painting Tool Architecture

Tiled's painting tools follow a hierarchical structure where specialized implementations inherit from common base classes. This ensures consistent behavior across tools while allowing each tool to implement its unique functionality.

```mermaid
classDiagram
    AbstractTileTool <|-- StampBrush
    AbstractTileTool <|-- WangBrush
    AbstractTileTool <|-- AbstractTileFillTool
    AbstractTileFillTool <|-- BucketFillTool
    AbstractTileFillTool <|-- ShapeFillTool
    
    class AbstractTileTool {
        +activate(scene)
        +deactivate(scene)
        +mousePressed(event)
        +mouseReleased(event)
        +tilePositionChanged(pos)
    }
    
    class StampBrush {
        -mBrushBehavior
        -mBrushState
        -mStamp
        +setStamp(stamp)
        +beginPaint()
        +doPaint()
        +beginCapture()
        +endCapture()
    }
    
    class WangBrush {
        -mBrushMode
        -mCurrentColor
        -mWangSet
        +setColor(color)
        +wangSetChanged(wangSet)
        +updateBrush()
    }
    
    class AbstractTileFillTool {
        -mFillMethod
        -mStamp
        -mWangSet
        +setFillMethod(method)
        +setStamp(stamp)
        +updatePreview(region)
    }
    
    class BucketFillTool {
        -mFillRegion
        +tilePositionChanged(pos)
    }
    
    class ShapeFillTool {
        -mCurrentShape
        -mToolBehavior
        +updateFillOverlay()
    }
```

Sources: src/tiled/stampbrush.h, src/tiled/wangbrush.h, src/tiled/abstracttilefilltool.h, src/tiled/bucketfilltool.h, src/tiled/shapefilltool.h

All painting tools implement common behaviors:
- Generating previews of what will be painted
- Handling mouse interactions
- Applying changes to the map
- Supporting undo functionality

## Stamp Brush

The Stamp Brush is the primary tool for placing tiles on a map. It allows users to paint with a "stamp" consisting of one or more tiles.

### States and Behaviors

The Stamp Brush operates in different states and behaviors based on user interaction:

```mermaid
stateDiagram-v2
    [*] --> Free
    Free --> Paint: Left click
    Free --> Capture: Right click
    Free --> StartSet: Left click (with Shift/Ctrl)
    Paint --> Free: Mouse release
    Capture --> Free: Right mouse release
    StartSet --> Free: Left mouse release
    
    state Free {
        [*] --> Neutral
        Neutral --> Line: Shift
        Neutral --> Circle: Shift+Ctrl
        Line --> Neutral: Modifiers released
        Circle --> Neutral: Modifiers released
    }
```

States:
- **Free**: Default state, preview shown at cursor position
- **Paint**: Active painting (left mouse button pressed)
- **Capture**: Capturing a new stamp from the map (right mouse button pressed)
- **StartSet**: Setting start point for line or circle drawing

Behaviors:
- **Neutral**: Standard painting behavior
- **Line**: Drawing a line of stamps (hold Shift)
- **Circle**: Creating a circle of stamps (hold Shift+Ctrl)

Sources: src/tiled/stampbrush.h:127-141

### Special Painting Modes

The Stamp Brush supports two special painting modes:

1. **Random Fill**: Randomly selects tiles from the stamp when painting
2. **Wang Fill**: Uses Wang rules to intelligently place tiles for terrain transitions

These modes are managed through the `mIsRandom` and `mIsWangFill` flags.

Sources: src/tiled/stampbrush.cpp:638-667

### Key Methods

| Method | Description |
|--------|-------------|
| `beginPaint()` | Starts the painting process |
| `doPaint()` | Applies the current stamp to the map |
| `beginCapture()` | Starts capturing a new stamp |
| `endCapture()` | Finalizes the capture of a new stamp |
| `updatePreview()` | Updates the brush preview |
| `drawPreviewLayer()` | Creates the preview layer for the brush |

Sources: src/tiled/stampbrush.cpp:303-322, src/tiled/stampbrush.cpp:346-357, src/tiled/stampbrush.cpp:387-582

## Wang (Terrain) Brush

The Wang Brush is specialized for painting terrain transitions. It works with Wang sets, which define how different terrain types transition into each other.

### Brush Modes

The Wang Brush operates in three modes:

```mermaid
flowchart TD
    A["WangBrush
    Modes"] --> B["PaintCorner
    (corner transitions)"]
    A --> C["PaintEdge
    (edge transitions)"]
    A --> D["PaintEdgeAndCorner
    (both transitions)"]
```

Modes:
- **PaintCorner**: Painting corner terrain transitions
- **PaintEdge**: Painting edge terrain transitions 
- **PaintEdgeAndCorner**: Painting both corner and edge transitions

Sources: src/tiled/wangbrush.h:55-60, src/tiled/wangbrush.cpp:191-201

### Wang Painting Mechanics

Wang painting works by setting Wang indices on tiles based on user interaction:

```mermaid
flowchart TD
    subgraph "Tile with Wang Indices"
        direction TB
        TL["7 (TopLeft)"] --- T["0 (Top)"] --- TR["1 (TopRight)"]
        L["6 (Left)"] --- C["Center"] --- R["2 (Right)"]
        BL["5 (BottomLeft)"] --- B["4 (Bottom)"] --- BR["3 (BottomRight)"]
    end
```

The Wang Brush allows painting these indices in different ways:
- In corner mode, corner indices (1, 3, 5, 7) are painted
- In edge mode, edge indices (0, 2, 4, 6) are painted
- In mixed mode, both types can be painted

Sources: src/libtiled/wangset.h:50-63, src/tiled/wangbrush.cpp:553-596

### Key Methods

| Method | Description |
|--------|-------------|
| `setColor(color)` | Sets the Wang color to paint with |
| `wangSetChanged(wangSet)` | Updates the brush when the Wang set changes |
| `updateBrush()` | Updates the brush preview |
| `updateBrushAt(filler, pos)` | Updates a specific position in the brush preview |
| `setCorner(vertexPos, color)` | Sets a corner color at the specified position |
| `setEdge(pos, index, color)` | Sets an edge color at the specified position |

Sources: src/tiled/wangbrush.cpp:184-201, src/tiled/wangbrush.cpp:463-571, src/tiled/wangfiller.cpp:74-130

## Bucket Fill Tool

The Bucket Fill Tool fills connected regions of tiles. It inherits from `AbstractTileFillTool` and specializes in flood-filling.

### Fill Methods

The Bucket Fill Tool supports three fill methods (inherited from `AbstractTileFillTool`):

1. **TileFill**: Fill with a specific tile or pattern
2. **RandomFill**: Fill with randomly selected tiles from a stamp
3. **WangFill**: Fill with tiles that create proper terrain transitions based on Wang rules

Sources: src/tiled/abstracttilefilltool.h:42-46

### Fill Region Computation

The tool computes the fill region based on:
- Connected tiles of the same type when clicking on a tile
- The current selection when holding Shift

The region computation is handled in the `tilePositionChanged()` method, which calculates the paintable fill region using the `TilePainter::computePaintableFillRegion()` method.

Sources: src/tiled/bucketfilltool.cpp:54-142

### Key Methods

| Method | Description |
|--------|-------------|
| `tilePositionChanged(tilePos)` | Computes the fill region and updates the preview |
| `mousePressed(event)` | Applies the fill when the mouse is clicked |
| `modifiersChanged(modifiers)` | Updates the fill behavior based on keyboard modifiers |
| `clearOverlay()` | Clears the preview overlay |

Sources: src/tiled/bucketfilltool.cpp:54-142, src/tiled/bucketfilltool.cpp:144-164

## Shape Fill Tool

The Shape Fill Tool creates filled shapes with tiles. It also inherits from `AbstractTileFillTool` and specializes in geometric shape creation.

### Supported Shapes

The Shape Fill Tool supports two shape types:

```mermaid
flowchart LR
    A["ShapeFillTool
    Shapes"] --> B["Rectangle
    (Rect)"]
    A --> C["Circle
    (Circle)"]
```

Source: src/tiled/shapefilltool.h:60-63

### Tool Behavior

The Shape Fill Tool has two behavior states:
- **Free**: Normal state, waiting for user to start drawing a shape
- **MakingShape**: Actively drawing a shape (after mouse press, before release)

Source: src/tiled/shapefilltool.h:55-58

### Key Methods

| Method | Description |
|--------|-------------|
| `mousePressed(event)` | Starts drawing a shape |
| `mouseReleased(event)` | Finalizes and applies the shape |
| `updateFillOverlay()` | Updates the preview of the shape being drawn |
| `setCurrentShape(shape)` | Changes the current shape type |

Sources: src/tiled/shapefilltool.cpp:85-132, src/tiled/shapefilltool.cpp:192-231

## Wang System

The Wang system provides the foundation for terrain transitions in Tiled. It consists of WangId, WangSet, and WangFiller classes.

### Wang ID Structure

Wang IDs define terrain transitions for each edge and corner of a tile:

```mermaid
flowchart TD
    subgraph "Wang ID Structure"
        direction TB
        A["7: TopLeft
        (corner)"] --- B["0: Top
        (edge)"] --- C["1: TopRight
        (corner)"]
        D["6: Left
        (edge)"] --- E["Center
        (tile)"] --- F["2: Right
        (edge)"]
        G["5: BottomLeft
        (corner)"] --- H["4: Bottom
        (edge)"] --- I["3: BottomRight
        (corner)"]
    end
```

Each index in a Wang ID represents a terrain type (color) for that position.

Sources: src/libtiled/wangset.h:50-63, src/libtiled/wangset.h:73-78

### Wang Sets

A Wang set defines a collection of Wang IDs along with the rules for terrain transitions. It supports three types:

- **Corner**: Only corner transitions are defined
- **Edge**: Only edge transitions are defined
- **Mixed**: Both corner and edge transitions are defined

Sources: src/libtiled/wangset.h:249-253

### Wang Filler

The Wang Filler is an algorithm that selects the best matching tiles based on Wang rules. It's used by painting tools in Wang Fill mode to create consistent terrain transitions.

```mermaid
flowchart TD
    A["WangFiller"] --> B["setRegion(region)"]
    A --> C["apply(target)"]
    A --> D["setWangIndex(pos, index, color)"]
    A --> E["setCorner(vertexPos, color)"]
    A --> F["setEdge(pos, index, color)"]
    G["findBestMatch(...)"] --> H["Selects appropriate tile"]
```

Key components of the Wang Filler:
- **CellInfo**: Stores desired Wang ID and mask for a cell
- **FillRegion**: Stores a grid of CellInfo and the region to fill
- **find methods**: Find the best matching tiles based on Wang rules

Sources: src/tiled/wangfiller.h:46-118, src/tiled/wangfiller.cpp:189-312, src/tiled/wangfiller.cpp:375-479

## Interaction Between Painting Tools and Wang System

The painting tools interact with the Wang system to enable intelligent terrain transitions:

```mermaid
flowchart TD
    A["Painting Tools"] --> B["StampBrush"]
    A --> C["WangBrush"]
    A --> D["BucketFillTool"]
    A --> E["ShapeFillTool"]
    
    B -- "setWangFill(true)" --> F["Wang System"]
    C -- "Direct use" --> F
    D -- "setFillMethod(WangFill)" --> F
    E -- "setFillMethod(WangFill)" --> F
    
    F --> G["WangId"]
    F --> H["WangSet"]
    F --> I["WangFiller"]
    
    I -- "apply(tileLayer)" --> J["Map"]
```

This integration allows all painting tools to leverage the Wang system for creating natural terrain transitions.

Sources: src/tiled/stampbrush.cpp:652-667, src/tiled/abstracttilefilltool.cpp:124-150, src/tiled/abstracttilefilltool.cpp:291-303

---

# Page: Automapping System

# Automapping System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/tiled/automapper.cpp
- src/tiled/automapper.h
- src/tiled/automapperwrapper.cpp
- src/tiled/automapperwrapper.h
- src/tiled/automappingmanager.cpp
- src/tiled/automappingmanager.h
- tests/automapping/ignore-empty-region/map-result.tmx
- tests/automapping/ignore-empty-region/map.tmx
- tests/automapping/ignore-empty-region/rules.tmx
- tests/automapping/ignore-empty-region/rules.txt
- tests/automapping/test_automapping.cpp

</details>



The Automapping System in Tiled enables automatic tile placement based on predefined rules. It allows map designers to set up pattern-matching rules that can automatically place tiles or objects when certain conditions are met in the map. This system greatly accelerates repetitive map construction tasks like adding decorations, creating transitions between different tile types, or ensuring correct tile connections.

For information about creating automapping rules in map files, see the user manual section on Automapping. This document focuses on the internal architecture and implementation of the automapping system.

## Core Architecture

The automapping system consists of several components that work together to compile rules, detect pattern matches, and apply corresponding changes to maps.

```mermaid
flowchart TD
    subgraph "Rule Definition"
        RuleMap["Rule Map"]
        RuleFile["Rules File (.txt)"]
    end

    subgraph "Automapping Core"
        AutomappingManager["AutomappingManager"]
        AutoMapper["AutoMapper"]
        AutoMapperWrapper["AutoMapperWrapper"]
        AutoMappingContext["AutoMappingContext"]
    end

    subgraph "Map Document"
        MapDocument["MapDocument"]
        UndoStack["UndoStack"]
    end

    RuleFile --> |"references"| RuleMap
    AutomappingManager --> |"loads"| RuleFile
    AutomappingManager --> |"creates"| AutoMapper
    AutomappingManager --> |"creates"| AutoMapperWrapper
    AutoMapper --> |"processes"| RuleMap
    AutoMapper --> |"applies to"| AutoMappingContext
    AutoMapperWrapper --> |"wraps changes from"| AutoMapper
    AutoMapperWrapper --> |"pushes to"| UndoStack
    MapDocument --> |"provides"| AutoMappingContext
    AutoMappingContext --> |"tracks changes to"| MapDocument
```

Sources: [src/tiled/automapper.h](), [src/tiled/automappingmanager.h](), [src/tiled/automapperwrapper.h]()

### AutomappingManager

The `AutomappingManager` is the central coordinator of the automapping system. It handles:

- Loading rule files and rule maps
- Processing rule sets based on map name filters
- Triggering automapping on regions
- Managing automapping while drawing
- Monitoring changes to rule files

It provides the main API for the UI to interact with the automapping system.

The `automappingWhileDrawing` member is a static `SessionOption<bool>` stored in `automappingmanager.cpp` at line 42. The `QFileSystemWatcher` (`mWatcher`) monitors all loaded rule files and `.txt` rule list files, triggering a reload on change. Map name filtering uses `mMapNameFilter` (a `QRegularExpression`) populated from `[glob*]` lines in the rules file.

**`AutomappingManager` class structure:**

```mermaid
classDiagram
    class AutomappingManager {
        +SessionOption~bool~ automappingWhileDrawing$
        -MapDocument mMapDocument
        -QVector~RuleMapReference~ mRuleMapReferences
        -unordered_map~QString,AutoMapper~ mLoadedAutoMappers
        -QString mRulesFile
        -QRegularExpression mMapNameFilter
        -QFileSystemWatcher mWatcher
        -bool mLoaded
        -bool mRulesFileOverride
        +setMapDocument(mapDocument, rulesFile)
        +refreshRulesFile(ruleFileOverride)
        +autoMap()
        +autoMapRegion(region)
        -onRegionEdited(where, touchedLayer)
        -autoMapInternal(where, touchedLayer)
        -findAutoMapper(filePath)
        -loadFile(filePath)
        -loadRulesFile(filePath)
        -loadRuleMap(filePath)
        -cleanUp()
    }
    class RuleMapReference {
        +QString filePath
        +QRegularExpression mapNameFilter
    }
    AutomappingManager --> RuleMapReference : "stores list of"
    AutomappingManager --> AutoMapper : "manages loaded"
```

Sources: [src/tiled/automappingmanager.cpp:42-373](), [src/tiled/automappingmanager.h:42-157]()

### AutoMapper

The `AutoMapper` class processes a single rule map and applies its rules to a target map. Its responsibilities include:

- Parsing rule map layers to identify input and output patterns
- Compiling rule sets for efficient matching
- Matching rules against target map regions
- Applying matched rules to modify the target map

Each `AutoMapper` instance corresponds to a single rule map file.

```mermaid
classDiagram
    class AutoMapper {
        -unique_ptr~Map~ mRulesMap
        -unique_ptr~MapRenderer~ mRulesMapRenderer
        -RuleMapSetup mRuleMapSetup
        -vector~Rule~ mRules
        -Options mOptions
        -RuleOptions mRuleOptions
        -TileLayer dummy
        +AutoMapper(rulesMap)
        +rulesMapFileName() QString
        +ruleLayerNameUsed(ruleLayerName) bool
        +prepareAutoMap(context)
        +autoMap(where, appliedRegion, context)
        +errorString() QString
        +warningString() QString
        -setupRuleMapProperties()
        -setupRuleMapLayers() bool
        -setupRules()
        -compileRule(inputSets, rule, context) bool
        -compileInputSet(index, inputSet, inputRegion, compileContext, context) bool
        -compileOutputSet(index, outputSet, outputRegion) bool
        -matchRule(rule, matchRegion, getCell, matched, context)
        -applyRule(rule, pos, applyContext, context)
        -copyTileRegion(srcLayer, rect, dstLayer, dstX, dstY, context)
        -copyMapRegion(rule, offset, outputSet, context)
    }
```

Sources: [src/tiled/automapper.cpp:146-674](), [src/tiled/automapper.h:278-490]()

### AutoMappingContext

The `AutoMappingContext` holds the context for an automapping operation, including:

- References to the target document and map
- Storage for new tilesets, layers, and map objects
- Tracking of changes to existing layers
- Mapping between input and output layers

It's used to collect changes during rule application before they're committed to the map.

`AutoMappingContext` is constructed once per automapping run and passed to all `AutoMapper` instances. It accumulates all changes so they can be applied atomically by `AutoMapperWrapper`. The `originalToOutputLayerMapping` field stores clones of modified tile layers; the diff is computed at apply time via `TileLayer::computeDiffRegion`.

```mermaid
classDiagram
    class AutoMappingContext {
        +MapDocument targetDocument
        +Map targetMap
        +QVector~SharedTileset~ newTilesets
        +vector~unique_ptr~Layer~~ newLayers
        +QVector~QVector~Entry~~ newMapObjects
        +QSet~MapObject~ mapObjectsToRemove
        +QHash~Layer,Properties~ changedProperties
        +unordered_map~TileLayer,unique_ptr~TileLayer~~ originalToOutputLayerMapping
        +QVector~TileLayer~ touchedTileLayers
        -QHash~QString,TileLayer~ inputLayers
        -QHash~QString,TileLayer~ outputTileLayers
        -QHash~QString,ObjectGroup~ outputObjectGroups
    }
```

Sources: [src/tiled/automapper.h:242-268]()

### AutoMapperWrapper

The `AutoMapperWrapper` class wraps the changes made by automapping into an undoable operation. It inherits from `PaintTileLayer` to allow merging with previous paint operations when automapping while drawing.

Sources: [src/tiled/automapperwrapper.cpp:38-157]()

## Rule Structure and Compilation

Rules in the automapping system are defined in rule maps and compiled into an optimized format for matching.

### Rule Map Components

A rule map consists of several types of layers:

1. **Input Layers**: Named `input_<name>` or `inputnot_<name>`, define patterns to match
2. **Output Layers**: Named `output_<name>`, define what to output when a match is found
3. **Region Layers**: Named `regions`, `regions_input`, or `regions_output`, define regions for rules
4. **Rule Options Layer**: Named `rule_options`, contains rectangle objects that set options for specific rules

```mermaid
flowchart TD
    subgraph "Rule Map"
        InputLayers["Input Layers\ninput_LayerName\ninputnot_LayerName"]
        OutputLayers["Output Layers\noutput_LayerName"]
        RegionLayers["Region Layers\nregions\nregions_input\nregions_output"]
        OptionsLayer["Rule Options Layer\nrule_options"]
    end

    subgraph "Compiled Rule"
        RuleInputSets["RuleInputSets"]
        RuleOutputSets["RuleOutputSets"]
        InputRegion["Input Region"]
        OutputRegion["Output Region"]
        Options["Rule Options"]
    end

    InputLayers --> |"compiled to"| RuleInputSets
    OutputLayers --> |"compiled to"| RuleOutputSets
    RegionLayers --> |"define"| InputRegion
    RegionLayers --> |"define"| OutputRegion
    OptionsLayer --> |"configure"| Options
```

Sources: [src/tiled/automapper.cpp:380-545]()

### Rule Compilation Process

The rule compilation process includes:

1. Setting up rule map properties
2. Identifying input and output layers
3. Creating coherent regions for rules
4. Compiling input and output patterns for each rule
5. Merging rule options from map and rule-specific options

```mermaid
flowchart TD
    SetupProperties["1. Setup Rule Map Properties"]
    SetupLayers["2. Setup Rule Map Layers"]
    SetupRules["3. Setup Rules"]
    CompileInput["4. Compile Input Sets"]
    CompileOutput["5. Compile Output Sets"]

    SetupProperties --> SetupLayers
    SetupLayers --> SetupRules
    SetupRules --> CompileInput
    SetupRules --> CompileOutput
    
    subgraph "Per Rule"
        CompileInput
        CompileOutput
    end
```

Sources: [src/tiled/automapper.cpp:146-674]()

### Match Types

The system recognizes several special match types for input tiles:

| Match Type | Description |
|------------|-------------|
| Tile | Matches a specific tile |
| Empty | Matches an empty cell |
| NonEmpty | Matches any non-empty cell |
| Other | Matches any tile not used in the rule |
| Negate | Inverts the condition at that position |
| Ignore | Doesn't affect matching, connects parts of a rule |

Sources: [src/tiled/automapper.cpp:83-111]()

### Compiled Rule Structures

After parsing, rule map data is compiled into compact structures for efficient matching. Two levels of structures exist:

**Parsed (rule map setup)** — populated by `setupRuleMapLayers()` and `setupRules()`:

| Struct | Role |
|--------|------|
| `RuleMapSetup` | Holds all parsed layer pointers: `mInputSets`, `mOutputSets`, `mLayerRegions`, `mRuleOptionsAreas`, etc. |
| `InputSet` | A named group of `InputConditions`. A rule matches when **any** input set matches |
| `InputConditions` | Conditions for one target layer: `listYes` (from `input_*` layers) and `listNo` (from `inputnot_*` layers) |
| `InputLayer` | Wraps a `const TileLayer*` with `strictEmpty` flag and `flagsMask` |
| `OutputSet` | A named group of `OutputLayer` references with a `probability` weight for random selection |

**Compiled (matching)** — produced by `compileRule()` / `compileInputSet()` / `compileOutputSet()`:

| Struct | Role |
|--------|------|
| `Rule` | Per-rule input/output `QRegion`, `RuleOptions`, and a `RandomPicker<RuleOutputSet>` for output selection |
| `RuleInputSet` | Flat arrays of `RuleInputLayer`, `RuleInputLayerPos`, and `MatchCell` packed for cache efficiency |
| `RuleOutputSet` | Lists of `RuleOutputTileLayer` and `RuleOutputMapObjects` to copy when a rule fires |
| `MatchCell` | Extends `Cell` with a `flagsMask` for flip-flag-aware comparison |

**Compiled rule data structure relationships:**

```mermaid
classDiagram
    class Rule {
        +QRegion inputRegion
        +QRegion outputRegion
        +RuleOptions options
        +optional~RuleOutputSet~ outputSet
        +RandomPicker~RuleOutputSet~ outputSets
    }
    class RuleInputSet {
        +QVector~RuleInputLayer~ layers
        +QVector~RuleInputLayerPos~ positions
        +QVector~MatchCell~ cells
    }
    class RuleOutputSet {
        +QVector~RuleOutputTileLayer~ tileOutputs
        +QVector~RuleOutputMapObjects~ objectOutputs
    }
    class RuleInputLayer {
        +TileLayer targetLayer
        +int posCount
    }
    class RuleInputLayerPos {
        +int x
        +int y
        +int anyCount
        +int noneCount
    }
    class MatchCell {
        +int flagsMask
    }
    Rule --> RuleInputSet : "compiled input"
    Rule --> RuleOutputSet : "compiled output"
    RuleInputSet --> RuleInputLayer
    RuleInputSet --> RuleInputLayerPos
    RuleInputSet --> MatchCell
```

Sources: [src/tiled/automapper.h:170-223](), [src/tiled/automapper.cpp:575-674]()

## Rule Matching and Application

The rule matching and application process is the core of the automapping system.

### Matching Process

```mermaid
flowchart TD
    PrepareAutoMap["1. Prepare AutoMap\nprepareAutoMap()"]
    SetupWorkLayers["2. Setup Work Map Layers\nsetupWorkMapLayers()"]
    
    AutoMap["3. Auto Map\nautoMap()"]
    
    IterateRules["4. Iterate Through Rules"]
    MatchRule["5. Match Rule\nmatchRule()"]
    CheckInput["6. Check Input Pattern"]
    
    ApplyRule["7. Apply Rule\napplyRule()"]
    CopyMapRegion["8. Copy Map Region\ncopyMapRegion()"]
    
    PrepareAutoMap --> SetupWorkLayers
    SetupWorkLayers --> AutoMap
    AutoMap --> IterateRules
    IterateRules --> MatchRule
    MatchRule --> CheckInput
    CheckInput --> |"match found"| ApplyRule
    ApplyRule --> CopyMapRegion
```

Sources: [src/tiled/automapper.cpp:675-735]()

### Rule Application

When a rule matches, the application process:

1. Selects which output set to use (random selection based on probabilities)
2. Copies tiles from output layers to the corresponding target layers
3. Creates map objects from output object groups
4. Applies any layer properties defined in the output layers

```mermaid
flowchart TD
    MatchFound["Match Found"]
    
    RandomSelect["Random Output Selection"]
    CopyTiles["Copy Tiles"]
    CreateObjects["Create Objects"]
    ApplyProperties["Apply Properties"]
    
    UpdateLayers["Update Target Layers"]
    
    MatchFound --> RandomSelect
    RandomSelect --> CopyTiles
    RandomSelect --> CreateObjects
    RandomSelect --> ApplyProperties
    
    CopyTiles --> UpdateLayers
    CreateObjects --> UpdateLayers
    ApplyProperties --> UpdateLayers
```

Sources: [src/tiled/automapper.cpp:410-467]()

## Configuration Options

The automapping system offers various configuration options at different levels.

### Map Properties

| Property | Type | Description |
|----------|------|-------------|
| DeleteTiles | boolean | Erase area covered by input before applying output |
| MatchOutsideMap | boolean | Match rules partially outside map boundaries |
| OverflowBorder | boolean | Treat outside tiles as copies of nearest inside tiles |
| WrapBorder | boolean | Wrap map around when matching near borders |
| MatchInOrder | boolean | Apply rules in order instead of concurrently |
| AutomappingRadius | number | Area to check when automapping while drawing |
| NoOverlappingRules | boolean | Legacy: sets the default `NoOverlappingOutput` for all rules in this map, but only when `NoOverlappingOutput` is not explicitly set via `rule_options` |

Sources: [src/tiled/automapper.cpp:229-275]()

### Layer Properties

| Property | Layer Type | Description |
|----------|------------|-------------|
| StrictEmpty / AutoEmpty | Input | Treat empty cells in this input layer as a positive match condition (the target cell must also be empty). Without this flag, empty cells in input layers are ignored |
| IgnoreHorizontalFlip | Input | Ignore the `Cell::FlippedHorizontally` flag when comparing tiles |
| IgnoreVerticalFlip | Input | Ignore the `Cell::FlippedVertically` flag when comparing tiles |
| IgnoreDiagonalFlip | Input | Ignore the `Cell::FlippedAntiDiagonally` flag when comparing tiles |
| IgnoreHexRotate120 | Input | Ignore the `Cell::RotatedHexagonal120` flag when comparing tiles |
| Probability | Output | Relative probability weight for random output set selection |

Sources: [src/tiled/automapper.cpp:277-346]()

### Rule-Specific Options

Set via rectangle objects on the `rule_options` layer:

| Option | Type | Description |
|--------|------|-------------|
| ModX | number | Only apply rule every N tiles horizontally |
| ModY | number | Only apply rule every N tiles vertically |
| OffsetX | number | Horizontal offset for ModX |
| OffsetY | number | Vertical offset for ModY |
| Probability | number | Chance that a rule applies (0-1) |
| NoOverlappingOutput | boolean | Prevent rule outputs from overlapping |
| Disabled | boolean | Temporarily disable the rule |
| IgnoreLock | boolean | Apply rule even to locked layers |

Sources: [src/tiled/automapper.cpp:349-373]()

## Integration with the Editor

The automapping system integrates with the Tiled editor in several ways.

### Manual Triggering

Users can manually trigger automapping via the *Map > AutoMap* action. This applies the loaded rules to either the selected area or the entire map.

```mermaid
sequenceDiagram
    participant UI as Editor UI
    participant Manager as AutomappingManager
    participant Wrapper as AutoMapperWrapper
    participant AutoMapper
    participant Context as AutoMappingContext
    participant Document as MapDocument
    
    UI->>Manager: autoMap()
    Manager->>Manager: autoMapInternal(region, nullptr)
    Manager->>Wrapper: new AutoMapperWrapper(...)
    Wrapper->>Context: new AutoMappingContext(mapDocument)
    
    loop For each AutoMapper
        Wrapper->>AutoMapper: prepareAutoMap(context)
        Wrapper->>AutoMapper: autoMap(region, appliedRegion, context)
    end
    
    Manager->>Document: "undoStack()->push(aw)"
```

Sources: [src/tiled/automappingmanager.cpp:57-82](), [src/tiled/automapperwrapper.cpp:38-157]()

### Automapping While Drawing

When enabled (*Map > AutoMap While Drawing*), automapping is automatically triggered after each change to the map. This is implemented through the `onRegionEdited` method of `AutomappingManager`.

Sources: [src/tiled/automappingmanager.cpp:89-93]()

### Rule File Loading

Rule files (usually `rules.txt`) are loaded based on:

1. Explicit override passed to `setMapDocument`
2. A `rules.txt` file in the same directory as the map
3. The project's automapping rules file

The rule file references the actual rule maps that contain the automapping rules.

Sources: [src/tiled/automappingmanager.cpp:323-352]()

## Key Implementation Details

### Rule File Format

A rule file is a simple text file with:
- Paths to rule maps
- Paths to other rule files
- Map name filters in square brackets (e.g., `[dungeon*]`)
- Comments starting with `#` or `//`

Rule maps are applied in the order they appear in the file (stored in `mRuleMapReferences`). Within each rule map, rules are sorted by their top-left bounding position. Rule ordering within a single map matters only when `MatchInOrder = true`.

Sources: [src/tiled/automappingmanager.cpp:194-270]()

### Efficient Matching

Several optimizations enable efficient rule matching:

1. **Compiled input sets**: `compileInputSet()` converts rule-map layers into flat `RuleInputSet` arrays with packed `anyOf`/`noneOf` cell lists per position. `optimizeAnyNoneOf()` deduplicates and intersects these lists, returning `false` early when a contradiction is detected (no match possible).
2. **Coherent region decomposition**: `setupRules()` calls `coherentRegions()` to split the union of all input and output cells into one connected region per rule. These regions are then sorted top-to-bottom, left-to-right by `compareRuleRegion()` for deterministic ordering.
3. **Concurrent vs. ordered matching**: With `MatchInOrder = false` (the default for modern rule maps), all rules are matched before any output is written. With `MatchInOrder = true`, each rule's output is visible to subsequent rules within the same `autoMap()` call.
4. **`GetCell` function pointer for border handling**: The type alias `AutoMapper::GetCell` selects among `getCell`, `getWrappedCell`, and `getBoundCell` at the start of `autoMap()` depending on `WrapBorder` and `OverflowBorder` options. This eliminates per-cell branching inside the matching loop.
5. **Map name filtering**: `autoMapInternal()` checks `mMapNameFilter` against the current map filename before invoking any `AutoMapper`, so irrelevant rule maps are bypassed entirely.
6. **Lazy loading**: `findAutoMapper()` caches `AutoMapper` instances by file path in `mLoadedAutoMappers`. File-system watching invalidates cache entries so modified rule maps are reloaded on next use.

Sources: [src/tiled/automapper.cpp:44-64](), [src/tiled/automapper.cpp:547-674](), [src/tiled/automapper.cpp:818-860](), [src/tiled/automappingmanager.cpp:101-165](), [src/tiled/automappingmanager.cpp:171-183]()

### Rule Application and Undo Support

The `AutoMapperWrapper` wraps all automapping changes into a single undoable operation. For automapping while drawing, this operation is mergeable with the preceding paint operation.

Sources: [src/tiled/automapperwrapper.cpp:38-157]()

The automapping system is a powerful feature that significantly enhances the efficiency of creating detailed maps in Tiled. It allows map designers to focus on overall design while automating the tedious details of tile placement and connections.

---

# Page: Wang Brush and Terrain Filling

# Wang Brush and Terrain Filling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/wangset.cpp
- src/libtiled/wangset.h
- src/tiled/changewangsetdata.cpp
- src/tiled/changewangsetdata.h
- src/tiled/wangbrush.cpp
- src/tiled/wangbrush.h
- src/tiled/wangcolormodel.cpp
- src/tiled/wangcolormodel.h
- src/tiled/wangcolorview.cpp
- src/tiled/wangcolorview.h
- src/tiled/wangdock.cpp
- src/tiled/wangdock.h
- src/tiled/wangfiller.cpp
- src/tiled/wangfiller.h

</details>



This page covers the interactive terrain-painting system in Tiled: the `WangBrush` tool, the `WangFiller` tile-selection algorithm, and the `WangDock` UI panel with its supporting model and view classes. For background on the underlying data structures (`WangSet`, `WangId`, `WangColor`) see page [4.3](#4.3). For the general tool framework that `WangBrush` plugs into, see page [6](#6).

---

## System Overview

The terrain brush system consists of three cooperating layers:

- **Tool layer** — `WangBrush` captures mouse events, computes which edges/corners the user intends to paint, and drives `WangFiller`.
- **Algorithm layer** — `WangFiller` maintains a grid of desired `WangId` constraints and selects the best-matching tile from the `WangSet` for each position.
- **UI layer** — `WangDock` lets the user browse Terrain Sets and select a terrain color, which is fed back to `WangBrush`.

**Component Relationship Diagram**

```mermaid
graph TD
    WD["WangDock\n(wangdock.h)"] -->|"currentWangSetChanged\nwangColorChanged"| WB["WangBrush\n(wangbrush.h)"]
    WB -->|"constructs & drives"| WF["WangFiller\n(wangfiller.h)"]
    WF -->|"reads constraints from"| WS["WangSet\n(wangset.h)"]
    WF -->|"reads background from"| TL["TileLayer\n(tilelayer.h)"]
    WF -->|"writes stamp to"| ST["SharedTileLayer (stamp)"]
    WB -->|"setTileLayer"| WBI["WangBrushItem\n(wangbrush.h)"]
    WBI -->|"setInvalidTiles"| WB
    WD --> WCM["WangColorModel\n(wangcolormodel.h)"]
    WD --> WCV["WangColorView\n(wangcolorview.h)"]
    WCV -->|"backed by"| WCM
    WCM -->|"reads"| WS
    WB -->|"PaintTileLayer cmd"| US["MapDocument::undoStack"]
```

Sources: [src/tiled/wangbrush.h:1-131](), [src/tiled/wangfiller.h:1-120](), [src/tiled/wangdock.h:1-148](), [src/tiled/wangcolormodel.h:1-81]()

---

## WangBrush Tool

`WangBrush` in [src/tiled/wangbrush.h:52-131]() extends `AbstractTileTool` and is registered as the **Terrain Brush** (keyboard shortcut `T`, icon `terrain-edit.png`).

### Brush Modes

The active brush mode depends on the selected `WangSet` type and the selected color:

| `BrushMode` enum | When active | What it paints |
|---|---|---|
| `PaintCorner` | Edge-only WangSet, or color used only at corners | The shared corner vertex of up to 4 tiles |
| `PaintEdge` | Corner-only WangSet, or color used only at edges | One directed edge shared between 2 tiles |
| `PaintEdgeAndCorner` | Mixed WangSet, or color used at both | All 8 indices of the tile (full tile) |
| `Idle` | No WangSet or color selected | Nothing |

The `wangSetChanged` and `setColor` methods in [src/tiled/wangbrush.cpp:204-222]() and [src/tiled/wangbrush.cpp:421-442]() update `mBrushMode` from `WangSet::effectiveTypeForColor()`.

### Modifier Keys

| Modifier | Effect |
|---|---|
| **Shift** | Switch `BrushBehavior` to `Line` — paint a straight line between two clicks |
| **Ctrl** | Toggle tile mode (XOR with the toolbar toggle state) |
| **Alt** | Enable rotational symmetry — every painted position also paints its 180° map-space mirror |

These are handled in `WangBrush::modifiersChanged` at [src/tiled/wangbrush.cpp:169-196]().

### Tile Mode vs. Sub-Tile Mode

**Sub-tile mode** (default): Mouse position within a tile is divided into a 3×3 grid in `WangBrush::mouseMoved` ([src/tiled/wangbrush.cpp:224-344]()) to determine which `WangId::Index` is targeted.

**Tile mode** (`mIsTileMode = true`, toggled by Ctrl or the toolbar button): The entire tile is treated as a single target. All edges or all corners (or all 8 indices) of the tile and its neighbors get the selected color. The toolbar action `mToggleFillFullTiles` persists the default for tile mode.

#### Sub-tile hit testing (non-hexagonal)

The local position within a tile (`tileLocalPos`) is used to select a `WangId::Index`:

```
WangId::indexByGrid(x, y) where x,y ∈ {0,1,2}:

  y
x 7|0|1
  6| |2
  5|4|3
```

For `PaintCorner`, the nearest grid corner (0.5 threshold on each axis) selects which tile vertex. For `PaintEdge`, diagonal comparison of `tileLocalPos.x` vs `tileLocalPos.y` selects the closest edge.

Sources: [src/tiled/wangbrush.cpp:224-343](), [src/libtiled/wangset.h:50-63]()

### Right-Click Color Capture

Right-clicking in `Free` behavior calls `captureHoverColor()` ([src/tiled/wangbrush.cpp:444-464]()). It reads the `Cell` at the mouse position from the current `TileLayer`, calls `WangSet::wangIdOfCell()`, extracts the color at `mWangIndex`, and emits `colorCaptured(int)` so `WangDock` can update its selection.

### Line Mode

When `mBrushBehavior == Line`, `updateBrush` calls `pointsOnLine(mLineStartPos, mPaintPoint, thin)` to get a list of tile positions, then calls `updateBrushAt(filler, pos)` for each point. In `PaintEdge` mode the edge direction is inferred from the direction between consecutive points ([src/tiled/wangbrush.cpp:548-566]()).

### Rotational Symmetry

If `mRotationalSymmetry` is set (Alt key), after the main fill region is computed, `updateBrush` ([src/tiled/wangbrush.cpp:572-600]()) iterates over the fill region and for each `(x, y)` also modifies `(mapWidth - x - 1, mapHeight - y - 1)` using `WangId::rotated(2)` to mirror the color assignments by 180°.

### Painting Sequence

**Brush stroke sequence diagram**

```mermaid
sequenceDiagram
    participant MS as "MapScene"
    participant WB as "WangBrush"
    participant WF as "WangFiller"
    participant WS as "WangSet"
    participant BI as "WangBrushItem"
    participant MD as "MapDocument"

    MS->>WB: "mouseMoved(pos, modifiers)"
    WB->>WB: "compute tilePos, wangIndex"
    WB->>WB: "stateChanged() → updateBrush()"
    WB->>WF: "construct WangFiller(wangSet, currentLayer, renderer)"
    WB->>WF: "updateBrushAt(filler, pos) × N"
    WF->>WF: "changePosition(), setCorner/setEdge()"
    WB->>WF: "apply(*stamp)"
    WF->>WS: "wangIdsAndCells()"
    WF->>WF: "findBestMatch() per cell"
    WF-->>WB: "invalidRegion()"
    WB->>BI: "setInvalidTiles(region)"
    WB->>BI: "setTileLayer(stamp, brushRegion)"
    MS->>WB: "mousePressed(LeftButton)"
    WB->>WB: "beginPaint() → doPaint(false)"
    WB->>MD: "undoStack()->push(PaintTileLayer)"
```

Sources: [src/tiled/wangbrush.cpp:466-619](), [src/tiled/wangbrush.cpp:482-511]()

---

## WangFiller Algorithm

`WangFiller` in [src/tiled/wangfiller.h:46-120]() is not a tool; it is a stateful helper that resolves a set of terrain constraints into actual tile placements.

### Key Data Structures

```
CellInfo {
    WangId desired;   // what WangId we want (or FULL_MASK if unconstrained)
    WangId mask;      // which index bits are actually constrained
}

FillRegion {
    Grid<CellInfo> grid;   // sparse grid of CellInfo
    QRegion region;        // which positions to process
}
```

`desired & mask` gives the hard constraints. Bits not set in `mask` are treated as preferences only (used for penalty scoring).

Sources: [src/tiled/wangfiller.h:49-61]()

### Setting Constraints

| Method | What it constrains |
|---|---|
| `setCorner(vertexPos, color)` | The `TopLeft` corner of 4 surrounding tiles at the vertex |
| `setEdge(pos, index, color)` | The edge at `index` on `pos`, and the opposite edge on the adjacent tile |
| `changePosition(pos)` | Initializes `CellInfo` from the background layer's existing tile |
| `setWangIndex(pos, index, color)` | Low-level: sets a single index on one tile |

Sources: [src/tiled/wangfiller.cpp:61-130]()

### `apply()` Flow

**WangFiller::apply() algorithm**

```mermaid
flowchart TD
    A["apply(TileLayer &target)"] --> B["Clip region to map bounds\n(if finite map)"]
    B --> C["If !correctionsEnabled:\nSeed border cells with wangIdFromSurroundings()"]
    C --> D["Compute bounds with margin = maximumColorDistance"]
    D --> E["For each (x,y) in region:\nresolve(x,y)"]
    E --> F["findBestMatch(target, grid, pos, cell)"]
    F --> G{"match found?"}
    G -- No --> H["mInvalidRegion += pos"]
    G -- Yes --> I["Mark cell as checked\nWrite to target layer"]
    I --> J["For each adjacent tile:\nupdateAdjacent(adjacentInfo, cellWangId, i)"]
    J --> K{"correctionsEnabled\n&& outside region\n&& mismatch?"}
    K -- Yes --> L["Append to corrections list"]
    K -- No --> M["Continue"]
    L --> N["Process corrections batch\n(repeat until empty)"]
    N --> E
    M --> O["Reset mFillRegion"]
```

Sources: [src/tiled/wangfiller.cpp:188-311]()

### `findBestMatch()` Scoring

For each candidate tile from `WangSet::wangIdsAndCells()`:

1. **Hard filter**: `(candidateWangId & mask) == (desired & mask)` must hold. If not, skip.
2. **Penalty scoring**: For each unmasked index, compute `WangSet::transitionPenalty(desiredColor, candidateColor)`. Sum across all 8 indices.
3. **Lowest penalty wins**. Ties are broken by weighted random selection using `WangSet::wangIdProbability()` × `Tile::probability()`.
4. **Forward check** (only when `!correctionsEnabled` and set is incomplete): before accepting, verify that each unchecked neighbor can still be satisfied given this candidate.

If the penalty is `-1` (no transition path exists), the candidate is rejected when corrections are enabled, or assigned `maximumColorDistance + 1` penalty when they are not.

Sources: [src/tiled/wangfiller.cpp:375-478]()

### Corrections Mode

`mCorrectionsEnabled` is set by `WangBrush::updateBrush()` just before calling `apply()` ([src/tiled/wangbrush.cpp:605]()). When enabled:

- The border seeding step is skipped (the hard constraints set by the brush drive the whole fill).
- After placing each tile, adjacent tiles **outside** the original region are checked; if they no longer match, they are added to `corrections` and re-resolved. This propagates terrain transitions outward until consistent.

---

## WangDock UI

`WangDock` in [src/tiled/wangdock.h:52-148]() is a `QDockWidget` titled "Terrain Sets". It adapts its behavior based on whether the active document is a `MapDocument` (browsing) or `TilesetDocument` (editing).

### Widget Hierarchy

**WangDock internal structure**

```mermaid
graph TD
    WDock["WangDock (QDockWidget)"] --> Stack["mStack (QStackedWidget)"]
    Stack --> NoWang["NoWangSetWidget\n(shown when no terrain sets)"]
    Stack --> Splitter["QSplitter (vertical)"]
    Splitter --> SetWidget["wangSetWidget"]
    SetWidget --> WSV["mWangSetView (WangSetView)"]
    SetWidget --> WSTBar["mWangSetToolBar\n(Add/Duplicate/Remove)"]
    Splitter --> TemplColorWidget["mTemplateAndColorWidget"]
    TemplColorWidget --> TabWidget["mTemplateAndColorView (QTabWidget)"]
    TabWidget --> ColorTab["Terrains tab → mWangColorWidget"]
    TabWidget --> PatternsTab["Patterns tab → mWangTemplateView"]
    ColorTab --> WCV["mWangColorView (WangColorView)"]
    ColorTab --> WCTBar["mWangColorToolBar\n(Add/Remove color)"]
    TemplColorWidget --> EraseBtn["mEraseWangIdsButton"]
```

Sources: [src/tiled/wangdock.cpp:127-301]()

### Document-Mode Differences

| Feature | `MapDocument` | `TilesetDocument` |
|---|---|---|
| Wang set toolbar | Hidden | Visible |
| Color toolbar | Hidden | Visible |
| `WangColorView` edit | Read-only | Editable |
| Patterns tab | Disabled | Enabled |
| Source model | `WangSetModel` (filtered by map's tilesets) | `TilesetWangSetModel` |

Sources: [src/tiled/wangdock.cpp:307-371]()

### Model Chain

```
WangSetModel / TilesetWangSetModel
    ↓ (proxy)
HasChildrenFilterModel (mWangSetProxyModel)
    ↓
WangSetView (mWangSetView)

WangColorModel (mWangColorModel, one per WangSet)
    ↓ (proxy)
QSortFilterProxyModel (mWangColorFilterModel)
    ↓
WangColorView (mWangColorView)
```

`mWangColorModel` is obtained from `TilesetDocument::wangColorModel(wangSet)` ([src/tiled/wangdock.cpp:578-579]()). When the `MapDocument` is active, the dock looks up the `TilesetDocument` for each tileset via `DocumentManager::instance()->findTilesetDocument()`.

### WangColorModel

`WangColorModel` in [src/tiled/wangcolormodel.h:34-81]() is a flat `QAbstractListModel`. Each row is one `WangColor`. Roles:

| Role | Value |
|---|---|
| `Qt::DisplayRole` | `WangColor::name()` |
| `Qt::DecorationRole` | Tile image crop (from `WangColor::imageId()`) |
| `WangColorModel::ColorRole` | `WangColor::color()` as `QColor` |

Inline rename via `setData(Qt::EditRole)` pushes a `ChangeWangColorName` undo command. Mutations (`setName`, `setImage`, `setColor`, `setProbability`) emit both `dataChanged` and a `WangColorChangeEvent` to connected map documents.

Sources: [src/tiled/wangcolormodel.cpp:36-172]()

### WangColorView and Rendering

`WangColorView` in [src/tiled/wangcolorview.h:29-54]() is a `QTreeView` using a custom `WangColorDelegate`. The delegate draws each entry as:

1. The tile image (`Qt::DecorationRole`) scaled to fill the icon area as background.
2. A colored triangle in the top-left corner (`WangColorModel::ColorRole`).

A context-menu "Pick Custom Color" opens a `QColorDialog` and emits `wangColorColorPicked(WangColor*, QColor)`.

Sources: [src/tiled/wangcolorview.cpp:38-93]()

---

## Undo Integration

All actual tile changes go through `PaintTileLayer` commands pushed to `MapDocument::undoStack()` in `WangBrush::doPaint()` ([src/tiled/wangbrush.cpp:482-511]()). While the mouse button is held down, successive `doPaint(true)` calls set `mergeable = true` so they collapse into a single undo step. When the button is released, the next call uses `mergeable = false` to seal the undo entry.

If the active `WangSet`'s tileset is not yet part of the map, an `AddTileset` command is prepended as a child command ([src/tiled/wangbrush.cpp:505-506]()).

Wang set property edits (rename, type change, color count, color removal) use their own dedicated undo commands from [src/tiled/changewangsetdata.h:1-131](): `RenameWangSet`, `ChangeWangSetType`, `ChangeWangSetColorCount`, `RemoveWangSetColor`, and `SetWangSetImage`.

Sources: [src/tiled/wangbrush.cpp:482-511](), [src/tiled/changewangsetdata.h:35-130]()

---

# Page: Extension System

# Extension System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/scripting-doc/index.d.ts
- qbs/imports/PythonProbe.qbs
- src/plugins/python/.gitignore
- src/plugins/python/python.qbs
- src/plugins/python/pythonbind.cpp
- src/plugins/python/pythonplugin.cpp
- src/plugins/python/pythonplugin.h
- src/plugins/python/qtbinding.py
- src/plugins/python/scripts/fotf.py
- src/plugins/python/scripts/lib/cpystruct.py
- src/plugins/python/scripts/lib/lbm.py
- src/plugins/python/scripts/lib/mappy_types.py
- src/plugins/python/scripts/lib/utils.py
- src/plugins/python/scripts/mappy.py
- src/plugins/python/scripts/pk2.py
- src/plugins/python/scripts/zst.py
- src/plugins/python/tiledbinding.py
- src/tiled/editablelayer.cpp
- src/tiled/editablelayer.h
- src/tiled/editablemap.cpp
- src/tiled/editablemap.h
- src/tiled/editablemapobject.cpp
- src/tiled/editablemapobject.h
- src/tiled/editabletile.cpp
- src/tiled/editabletile.h
- src/tiled/editabletileset.cpp
- src/tiled/editabletileset.h
- src/tiled/libtilededitor.qbs
- src/tiled/scriptmanager.cpp
- src/tiled/scriptmanager.h
- src/tiled/scriptmodule.cpp
- src/tiled/scriptmodule.h

</details>



Tiled's extension system supports two distinct mechanisms for extending the editor: **JavaScript scripting** (via an embedded QML/JS engine) and **C++ or Python plugins** (loaded as shared libraries). Together these allow adding custom file formats, tools, actions, and automation.

For details on the JavaScript scripting API, see page 7.1 (Scripting API). For details on C++ and Python plugins, see page 7.2 (Plugin System).

## Overview

The extension system enables:
- Custom actions and keyboard shortcuts
- Custom map and tileset file formats (read/write)
- Custom interactive tools in the map editor
- UI additions (dialogs, menu items)
- Reactive automation via signals (asset created, saved, etc.)
- Programmatic manipulation of maps, tilesets, layers, and objects

### Extension System Architecture

The core of the scripting system is the `ScriptManager` singleton, which manages a `QQmlEngine` and exposes Tiled's API via a `ScriptModule` instance registered as the global `tiled` object. C++ and Python plugins are loaded separately via `PluginManager`.

**Extension System — Key Classes and Relationships**

```mermaid
graph TD
    subgraph "src/tiled (scripting)"
        SM["ScriptManager\n(scriptmanager.cpp)"]
        SMod["ScriptModule\n(scriptmodule.cpp)"]
        QQml["QQmlEngine"]
        tiledGlobal["global: tiled"]
    end

    subgraph "User JS Extensions"
        JSFiles[".js / .mjs files"]
        ScriptedAction["ScriptedAction\n(scriptedaction.cpp)"]
        ScriptedMapFormat["ScriptedMapFormat\n(scriptedfileformat.cpp)"]
        ScriptedTool["ScriptedTool\n(scriptedtool.cpp)"]
    end

    subgraph "C++ / Python Plugins"
        PM["PluginManager"]
        PythonPlugin["PythonPlugin\n(pythonplugin.cpp)"]
        NativePlugins["Native MapFormat / TilesetFormat"]
    end

    SM --> QQml
    SM --> SMod
    QQml --> tiledGlobal
    SMod --> tiledGlobal
    JSFiles --> tiledGlobal
    tiledGlobal --> ScriptedAction
    tiledGlobal --> ScriptedMapFormat
    tiledGlobal --> ScriptedTool
    PM --> PythonPlugin
    PM --> NativePlugins
    PythonPlugin --> PM
```

Sources: [src/tiled/scriptmanager.cpp:100-153](), [src/tiled/scriptmanager.cpp:367-418](), [src/tiled/scriptmodule.cpp:57-75](), [src/plugins/python/pythonplugin.h:55-80]()

## Using Extensions

### Extension Locations

`ScriptManager` loads scripts from two primary locations:

| Location | Source |
|---|---|
| User extensions directory (e.g. `~/.config/tiled/extensions`) | Resolved from `Preferences::configLocation()` |
| Project extensions directory | Specified per-project; stored in `Project::mExtensionsPath` |

For each directory on the extensions path:
- Script files (`*.js`, `*.mjs`) at the top level are loaded directly.
- Each subdirectory is also scanned and treated as a separate extension.

The extension search paths are also registered as Qt search paths under the `ext:` prefix, allowing scripts to reference assets using `ext:icon.png`.

Sources: [src/tiled/scriptmanager.cpp:146-153](), [src/tiled/scriptmanager.cpp:260-298](), [src/tiled/scriptmanager.cpp:436-473]()

### Enabling Project Extensions

For security reasons, project extensions are disabled by default. When a project has an `mExtensionsPath` set and that path exists, `ScriptManager::refreshExtensionsPaths()` checks whether the project file is listed in the `Scripting/EnabledProjects` preference. If not, the project's extensions are suppressed and a `projectExtensionsSuppressedChanged` signal is emitted.

To enable project extensions, the user must explicitly grant permission (stored persistently in preferences). `ScriptManager::enableProjectExtensions()` adds the current project's file name to the enabled list.

Sources: [src/tiled/scriptmanager.cpp:436-488]()

### Extension Loading Process

**ScriptManager Initialization and Extension Loading**

```mermaid
sequenceDiagram
    participant SM as "ScriptManager"
    participant FS as "FileSystemWatcher"
    participant QE as "QQmlEngine"
    participant SMod as "ScriptModule"

    SM->>QE: "new QQmlEngine"
    SM->>SMod: "new ScriptModule"
    SM->>QE: "globalObject.setProperty(\"tiled\", ScriptModule)"
    SM->>QE: "Register: TileMap, Tileset, TileLayer, ... (meta-objects)"
    SM->>SM: "registerBase64 / registerDialog / registerFile / ..."
    SM->>SM: "loadExtensions()"

    loop "for each extensionPath"
        SM->>SM: "loadExtension(path)"
        SM->>FS: "mWatcher.addPath(path)"
        loop "for each *.js / *.mjs"
            SM->>SM: "evaluateFileOrLoadModule(file)"
            SM->>FS: "mWatcher.addPath(file)"
        end
    end

    Note over SM,FS: "File changes trigger scriptFilesChanged() → reset()"
```

When a watched file changes, `ScriptManager::scriptFilesChanged()` triggers `reset()`, which tears down and re-creates the engine and reloads all extensions. A `mResetTimer` (500 ms one-shot) coalesces rapid file-system events.

Sources: [src/tiled/scriptmanager.cpp:100-107](), [src/tiled/scriptmanager.cpp:260-298](), [src/tiled/scriptmanager.cpp:344-418](), [src/tiled/scriptmanager.cpp:430-434]()

## Scripting API

The JavaScript API is exposed through the global `tiled` object, which is an instance of `ScriptModule`. Full API details are in page 7.1; the table below summarizes the major capability groups.

**`ScriptModule` (`tiled` global) — API Surface**

```mermaid
graph TD
    tiledGlobal["ScriptModule\n(global: tiled)"]

    tiledGlobal --> AssetAccess["Asset Access\nactiveAsset, openAssets\nopen(), close(), reload()"]
    tiledGlobal --> Registration["Extension Registration\nregisterAction(id, cb)\nregisterMapFormat(name, obj)\nregisterTilesetFormat(name, obj)\nregisterTool(name, obj)\nextendMenu(id, items)"]
    tiledGlobal --> Dialogs["UI Interaction\nalert(), confirm(), prompt()\npromptOpenFile(), promptSaveFile()\nlog(), warn(), error()"]
    tiledGlobal --> Events["Signals\nassetCreated, assetOpened\nassetAboutToBeSaved, assetSaved\nassetAboutToBeClosed\nactiveAssetChanged"]
    tiledGlobal --> Utilities["Utilities\nfilePath(), objectRef()\ncolor(), cursor()\ncompress(), decompress()\nversionLessThan()"]
```

Sources: [src/tiled/scriptmodule.h:52-209](), [docs/scripting-doc/index.d.ts:1-20]()

### Editable Object Hierarchy

Scripts interact with maps, tilesets, layers, and objects through a hierarchy of "Editable" wrapper classes. These wrappers provide undo/redo integration—modifications push commands onto `MapDocument`'s or `TilesetDocument`'s undo stack.

**Editable Wrapper Class Hierarchy**

```mermaid
graph TD
    EditableObject["EditableObject\n(editableobject.h)"]
    EditableAsset["EditableAsset\n(editableasset.h)"]
    EditableMap["EditableMap\n(editablemap.h)\nJS: TileMap"]
    EditableTileset["EditableTileset\n(editabletileset.h)\nJS: Tileset"]
    EditableLayer["EditableLayer\n(editablelayer.h)\nJS: Layer"]
    EditableTileLayer["EditableTileLayer\nJS: TileLayer"]
    EditableObjectGroup["EditableObjectGroup\nJS: ObjectGroup"]
    EditableImageLayer["EditableImageLayer\nJS: ImageLayer"]
    EditableGroupLayer["EditableGroupLayer\nJS: GroupLayer"]
    EditableTile["EditableTile\n(editabletile.h)\nJS: Tile"]
    EditableMapObject["EditableMapObject\n(editablemapobject.h)\nJS: MapObject"]

    EditableObject --> EditableAsset
    EditableObject --> EditableLayer
    EditableObject --> EditableTile
    EditableObject --> EditableMapObject
    EditableAsset --> EditableMap
    EditableAsset --> EditableTileset
    EditableLayer --> EditableTileLayer
    EditableLayer --> EditableObjectGroup
    EditableLayer --> EditableImageLayer
    EditableLayer --> EditableGroupLayer
```

Sources: [src/tiled/editablemap.h:39-120](), [src/tiled/editabletileset.h:34-120](), [src/tiled/editablelayer.h:28-95](), [src/tiled/editabletile.h:30-90](), [src/tiled/editablemapobject.h:28-100]()

## Creating Extensions

### Summary of Registration Points

Scripts register extensions by calling methods on the `tiled` (`ScriptModule`) object. The table below shows the three primary registration methods and what they produce internally.

| Method | Internal class created | Stored in `ScriptModule` |
|---|---|---|
| `tiled.registerAction(id, callback)` | `ScriptedAction` | `mRegisteredActions` |
| `tiled.registerMapFormat(name, obj)` | `ScriptedMapFormat` | `mRegisteredMapFormats` |
| `tiled.registerTilesetFormat(name, obj)` | `ScriptedTilesetFormat` | `mRegisteredTilesetFormats` |
| `tiled.registerTool(name, obj)` | `ScriptedTool` | `mRegisteredTools` |

Sources: [src/tiled/scriptmodule.h:195-199](), [src/tiled/scriptmodule.cpp:399-470]()

### Custom Actions

`tiled.registerAction(id, callback)` creates a `ScriptedAction` and registers it with `ActionManager`. The returned action object can be configured and then placed in menus via `tiled.extendMenu()`.

```javascript
let action = tiled.registerAction("MyAction", function() {
    tiled.log("triggered");
});
action.text = "My Action";
action.shortcut = "Ctrl+Alt+M";
tiled.extendMenu("Edit", [{ action: "MyAction" }]);
```

Sources: [src/tiled/scriptmodule.cpp:399-425](), [src/tiled/scriptmodule.cpp:529-579]()

### Custom File Formats

`tiled.registerMapFormat(shortName, object)` and `tiled.registerTilesetFormat(shortName, object)` accept a JS object with `name`, `extension`, and optionally `read` and/or `write` functions. The capabilities (read/write) are inferred from which functions are present. See page 7.1 for the full format object specification.

```javascript
tiled.registerMapFormat("myformat", {
    name: "My Format",
    extension: "myf",
    read: function(fileName) { /* return TileMap */ },
    write: function(map, fileName) { /* write file */ }
});
```

Sources: [src/tiled/scriptmodule.cpp:427-453]()

### Custom Tools

`tiled.registerTool(name, object)` wraps a JS object as a `ScriptedTool`. The object can implement lifecycle callbacks (`activated`, `deactivated`) and pointer event handlers (`mousePressed`, `mouseReleased`, `mouseMoved`, `mouseDoubleClicked`). See page 7.1 for the full tool object specification.

```javascript
tiled.registerTool("MyTool", {
    name: "My Tool",
    activated: function() { tiled.log("on"); },
    mousePressed: function(button, x, y, modifiers) { }
});
```

Sources: [src/tiled/scriptmodule.cpp:455-470]()

### Event Handling

`ScriptModule` emits Qt signals that scripts can connect to using `.connect()`.

```javascript
tiled.assetAboutToBeSaved.connect(function(asset) {
    tiled.log("Saving: " + asset.fileName);
});
tiled.activeAssetChanged.connect(function(asset) {
    if (asset && asset.isTileMap)
        tiled.log("Now editing: " + asset.fileName);
});
```

Sources: [src/tiled/scriptmodule.h:159-169](), [src/tiled/scriptmodule.cpp:712-745]()

## Plugin System

In addition to JS extensions, Tiled supports native C++ plugins (shared libraries) loaded by `PluginManager`, and an embedded **Python plugin** (`PythonPlugin`) that bridges Python scripts into the same `MapFormat`/`TilesetFormat` infrastructure.

| Mechanism | Entry point | Typical use |
|---|---|---|
| C++ plugin | Implements `Tiled::Plugin` interface | Custom formats, deep integration |
| Python plugin | Extends `tiled.Plugin` or `tiled.TilesetPlugin` base class | Custom read/write formats in Python |
| JS extension | Calls `tiled.registerMapFormat()` etc. | Lightweight format handlers, automation |

The Python plugin (`src/plugins/python/pythonplugin.cpp`) embeds a Python interpreter, scans `~/.tiled/` for `*.py` files, and for each script file finds a class inheriting from `PythonScript` (exposed to Python as `tiled.Plugin`) or `PythonTilesetScript` (exposed as `tiled.TilesetPlugin`). These are then registered as `PythonMapFormat` or `PythonTilesetFormat` instances with `PluginManager`.

For full details on the plugin architecture, see page 7.2.

Sources: [src/plugins/python/pythonplugin.h:55-160](), [src/plugins/python/pythonplugin.cpp:49-172]()

## Technical Architecture

### ScriptManager

The `ScriptManager` is a singleton class responsible for:
- Initializing the JavaScript engine (QQmlEngine)
- Loading and evaluating scripts
- Watching script files for changes
- Handling script errors
- Managing the script environment lifecycle

Sources: [src/tiled/scriptmanager.h:43-149](), [src/tiled/scriptmanager.cpp:78-142]()

### ScriptModule

The `ScriptModule` exposes Tiled's API to JavaScript as the global `tiled` object. It:
- Provides access to Tiled's documents and assets
- Registers custom actions, formats, and tools
- Handles events and signals
- Provides utility functions

Sources: [src/tiled/scriptmodule.h:52-203](), [src/tiled/scriptmodule.cpp:57-73]()

### Integration with Tiled

The Extension System integrates with Tiled's document system to provide scripts with access to maps, tilesets, and other resources. This integration allows scripts to observe and modify Tiled's state.

```mermaid
graph TD
    ScriptManager["ScriptManager"]
    ScriptModule["ScriptModule"]
    DocumentManager["DocumentManager"]
    MapDocument["MapDocument"]
    TilesetDocument["TilesetDocument"]
    EditableMap["EditableMap"]
    EditableTileset["EditableTileset"]
    UndoStack["UndoStack"]
    
    ScriptManager --> ScriptModule
    ScriptModule <--> DocumentManager
    DocumentManager --> MapDocument
    DocumentManager --> TilesetDocument
    MapDocument --> EditableMap
    TilesetDocument --> EditableTileset
    EditableMap --> UndoStack
    EditableTileset --> UndoStack
```

Changes made through the Editable objects are recorded on Tiled's undo stack, allowing users to undo/redo changes made by scripts just like any other operation.

Sources: [src/tiled/scriptmodule.cpp:62-72](), [src/tiled/editablemap.cpp:57-62](), [src/tiled/editabletileset.cpp:53-58]()

## Conclusion

The Tiled Extension System provides a powerful way to customize and automate the Tiled Map Editor. With JavaScript extensions, you can add new features, support additional file formats, create custom tools, and automate repetitive tasks. The C++ plugin system offers even more advanced options for extending Tiled's functionality.

For more detailed information on writing scripts with the JavaScript API, see [Scripting API](#7.1).

Sources: [docs/scripting-doc/index.d.ts:1-1292]()

---

# Page: Scripting API

# Scripting API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- NEWS.md
- docs/conf.py
- docs/scripting-doc/index.d.ts
- org.mapeditor.Tiled.appdata.xml
- src/tiled/editablelayer.cpp
- src/tiled/editablelayer.h
- src/tiled/editablemap.cpp
- src/tiled/editablemap.h
- src/tiled/editablemapobject.cpp
- src/tiled/editablemapobject.h
- src/tiled/editabletile.cpp
- src/tiled/editabletile.h
- src/tiled/editabletileset.cpp
- src/tiled/editabletileset.h
- src/tiled/libtilededitor.qbs
- src/tiled/scriptmanager.cpp
- src/tiled/scriptmanager.h
- src/tiled/scriptmodule.cpp
- src/tiled/scriptmodule.h
- tiled.qbs

</details>



## Introduction

The Scripting API allows extending Tiled Map Editor with JavaScript. Scripts can implement custom map formats, create actions and tools, and automate workflows based on editor events. This document covers the technical architecture and key components of the scripting system. For information about the extension system in general, see page [7](), and for specific tool implementation details, see [6]().

TypeScript type definitions for the full API are available via the [`@mapeditor/tiled-api`](https://www.npmjs.com/package/@mapeditor/tiled-api) npm package. The canonical definitions live in [docs/scripting-doc/index.d.ts](), and the documentation comments in that file are the authoritative reference for all public API members.
</thinking>

Sources: [docs/scripting-doc/index.d.ts:1-20]()

## Architecture

The scripting system consists of several core components that bridge JavaScript with Tiled's internal architecture:

```mermaid
graph TD
    ScriptManager["ScriptManager\nSingleton managing JS engine"] --> QQmlEngine["QQmlEngine\nQt JavaScript runtime"]
    ScriptManager --> ScriptModule["ScriptModule\nExposed as 'tiled' global object"]
    
    ScriptModule --> EditableAsset["EditableAsset\nBase class for editable assets"]
    
    EditableAsset --> EditableMap["EditableMap\nWraps Map class"]
    EditableAsset --> EditableTileset["EditableTileset\nWraps Tileset class"]
    
    EditableMap --> EditableLayer["EditableLayer\nBase layer wrapper"]
    EditableLayer --> EditableTileLayer["EditableTileLayer"]
    EditableLayer --> EditableObjectGroup["EditableObjectGroup"]
    EditableLayer --> EditableGroupLayer["EditableGroupLayer"]
    EditableLayer --> EditableImageLayer["EditableImageLayer"]
    
    EditableObjectGroup --> EditableMapObject["EditableMapObject\nWraps MapObject"]
    EditableTileset --> EditableTile["EditableTile\nWraps Tile"]
    
    ScriptModule --> Registration["Extension Registration"]
    Registration --> ScriptedAction["ScriptedAction\nCustom actions"]
    Registration --> ScriptedTool["ScriptedTool\nCustom tools"]
    Registration --> ScriptedFileFormat["ScriptedFileFormat\nCustom formats"]
```

Sources: [src/tiled/scriptmanager.h:43-147](), [src/tiled/scriptmodule.h:52-204](), [src/tiled/editablemap.h:39-386](), [src/tiled/editabletileset.h:34-351](), [src/tiled/editablelayer.h:56-223]()

### ScriptManager

The `ScriptManager` is the core component that initializes and manages the JavaScript engine. It's implemented as a singleton:

```mermaid
classDiagram
    class ScriptManager {
        -QQmlEngine* mEngine
        -ScriptModule* mModule
        -FileSystemWatcher mWatcher
        -QString mExtensionsPath
        -QStringList mExtensionsPaths
        -int mTempCount
        +instance() ScriptManager&
        +evaluate(program, fileName, lineNumber) QJSValue
        +evaluateFile(fileName) QJSValue
        +loadExtensions() void
        +checkError(value) bool
    }
```

Key responsibilities:
- Initializes the QQmlEngine (JavaScript runtime)
- Evaluates script files and code
- Loads extensions from configured paths
- Handles script errors and exceptions
- Monitors script files for changes and reloads when needed

Sources: [src/tiled/scriptmanager.cpp:76-146](), [src/tiled/scriptmanager.cpp:365-417]()

### ScriptModule

The `ScriptModule` is exposed to JavaScript as the global `tiled` object. It serves as the primary interface between scripts and Tiled's functionality.

**ScriptModule — properties and methods exposed as the `tiled` global**

```mermaid
classDiagram
    class ScriptModule {
        +version String
        +qtVersion String
        +platform String
        +arch String
        +extensionsPath String
        +applicationDirPath String
        +projectFilePath String
        +scriptArguments QStringList
        +actions QStringList
        +menus QStringList
        +mapFormats QStringList
        +tilesetFormats QStringList
        +activeAsset EditableAsset_ptr
        +openAssets List
        +project EditableAsset_ptr
        +session ScriptSession_ptr
        +mapEditor MapEditor_ptr
        +tilesetEditor TilesetEditor_ptr
        +worlds List
        +open(fileName) EditableAsset_ptr
        +close(asset) bool
        +reload(asset) EditableAsset_ptr
        +alert(text, title) void
        +confirm(text, title) bool
        +prompt(label, text, title) String
        +log(text) void
        +warn(text, activated) void
        +error(text, activated) void
        +registerAction(id, callback) ScriptedAction_ptr
        +registerMapFormat(shortName, object) void
        +registerTilesetFormat(shortName, object) void
        +registerTool(shortName, object) QJSValue
        +extendMenu(idName, items) void
        +compress(data, method, level) QByteArray
        +decompress(data, method) QByteArray
        +color(name) QColor
        +filePath(path) FilePath
        +objectRef(id) ObjectRef
        +propertyValue(typeName, value) QVariant
        +cursor(shape) QCursor
        +versionLessThan(a, b) bool
        +trigger(actionName) void
        +executeCommand(name, inTerminal) void
        +loadWorld(fileName) void
        +unloadWorld(fileName) void
    }
```

Signals emitted by `ScriptModule` (all available in JavaScript via `.connect()`):

| Signal | Trigger |
|---|---|
| `assetCreated(asset)` | A new document is created |
| `assetOpened(asset)` | A document is opened |
| `assetReloaded(asset)` | A document is reloaded from disk |
| `assetAboutToBeSaved(asset)` | A document is about to be saved |
| `assetSaved(asset)` | A document has been saved |
| `assetAboutToBeClosed(asset)` | A document is about to be closed |
| `activeAssetChanged(asset)` | The active document changes |
| `worldsChanged()` | The set of loaded worlds changes |

Sources: [src/tiled/scriptmodule.h:53-209](), [src/tiled/scriptmodule.cpp:57-105](), [src/tiled/scriptmodule.cpp:390-572]()

## Editable Objects

The Editable* classes provide JavaScript-friendly wrappers around Tiled's internal data model. They handle undo/redo integration and ensure proper memory management.

### EditableMap

Wraps Tiled's `Map` class to provide scriptable access to map properties and operations:

```mermaid
classDiagram
    class EditableMap {
        +width int
        +height int
        +tileWidth int
        +tileHeight int
        +infinite bool
        +orientation Orientation
        +layers List~EditableLayer*~
        +tilesets List~EditableTileset*~
        +selectedLayers List~EditableLayer*~
        +selectedObjects List~EditableMapObject*~
        +layerAt(index) EditableLayer*
        +addLayer(layer) void
        +removeLayer(layer) void
        +addTileset(tileset) bool
        +removeTileset(tileset) bool
        +resize(size, offset, removeObjects) void
        +autoMap(region, rulesFile) void
    }
```

Key features:
- Properties for map dimensions and structure
- Layer and tileset management
- Selection management
- Coordinate conversion methods
- Automapping support

Sources: [src/tiled/editablemap.h:39-386](), [src/tiled/editablemap.cpp:51-193]()

### EditableTileset

Wraps Tiled's `Tileset` class for scripting access:

```mermaid
classDiagram
    class EditableTileset {
        +name String
        +tileWidth int
        +tileHeight int
        +tileCount int
        +imageFileName String
        +isCollection bool
        +tiles List~EditableTile*~
        +selectedTiles List~EditableTile*~
        +tile(id) EditableTile*
        +addTile() EditableTile*
        +removeTiles(tiles) void
        +loadFromImage(image, source) void
    }
```

Key features:
- Properties for tileset dimensions and structure
- Tile management methods
- Collection tileset support
- Image loading capabilities

Sources: [src/tiled/editabletileset.h:34-351](), [src/tiled/editabletileset.cpp:39-209]()

### EditableLayer (and subclasses)

Base class for all layer wrappers, with specialized subclasses for each layer type:

```mermaid
classDiagram
    class EditableLayer {
        +id int
        +name String
        +opacity float
        +visible bool
        +locked bool
        +offset QPointF
        +map EditableMap*
        +parentLayer EditableGroupLayer*
        +selected bool
    }
    
    EditableLayer <|-- EditableTileLayer
    EditableLayer <|-- EditableObjectGroup
    EditableLayer <|-- EditableGroupLayer
    EditableLayer <|-- EditableImageLayer
    
    class EditableTileLayer {
        +width int
        +height int
        +cell(x, y) Cell
        +region() region
        +fill(region, tile) void
        +erase(region) void
    }
    
    class EditableObjectGroup {
        +objects List~EditableMapObject*~
        +objectCount int
        +objectAt(index) EditableMapObject*
        +addObject(object) void
        +removeObject(object) void
    }
```

Sources: [src/tiled/editablelayer.h:56-223](), [src/tiled/editablelayer.cpp:32-251]()

### EditableMapObject

Provides scriptable access to map objects:

```mermaid
classDiagram
    class EditableMapObject {
        +id int
        +shape Shape
        +name String
        +x float
        +y float
        +width float
        +height float
        +rotation float
        +visible bool
        +polygon Array
        +text String
        +tile EditableTile*
        +selected bool
        +layer EditableObjectGroup*
    }
```

Key features:
- Properties for object positioning and appearance
- Shape-specific properties (polygon, text, tile)
- Selection state management

Sources: [src/tiled/editablemapobject.h:51-297](), [src/tiled/editablemapobject.cpp:35-142]()

### EditableTile

Wraps Tiled's `Tile` class for scripting access:

```mermaid
classDiagram
    class EditableTile {
        +id int
        +width int
        +height int
        +image ScriptImage*
        +imageFileName String
        +probability float
        +objectGroup EditableObjectGroup*
        +frames Array
        +animated bool
        +tileset EditableTileset*
        +setImage(image, fileName) void
    }
```

Key features:
- Properties for tile appearance and behavior
- Animation frame management
- Collision object support

Sources: [src/tiled/editabletile.h:35-168](), [src/tiled/editabletile.cpp:39-275]()

## Extension Points

The scripting API provides several ways to extend Tiled's functionality:

### Signal System

Scripts can hook into various editor events through the signal system:

```mermaid
sequenceDiagram
    participant Doc as DocumentManager
    participant SM as ScriptModule
    participant JS as JavaScript Callbacks
    
    Doc->>SM: documentCreated(document)
    SM->>JS: emit assetCreated(asset)
    
    Doc->>SM: documentOpened(document)
    SM->>JS: emit assetOpened(asset)
    
    Doc->>SM: documentSaved(document)
    SM->>JS: emit assetSaved(asset)
    
    Doc->>SM: currentDocumentChanged(document)
    SM->>JS: emit activeAssetChanged(asset)
```

Example connection:
```javascript
tiled.assetSaved.connect(function(asset) {
    tiled.log("Asset saved: " + asset.fileName);
});
```

Sources: [src/tiled/scriptmodule.cpp:705-738](), [docs/scripting-doc/index.d.ts:300-338]()

### Custom Actions

Scripts can register custom actions that appear in menus and toolbars:

```javascript
var action = tiled.registerAction("myExtension.myAction", function(action) {
    tiled.log("Custom action triggered!");
});

// Add to a menu
tiled.extendMenu("Edit", [
    { action: "myExtension.myAction" }
]);
```

Sources: [src/tiled/scriptmodule.cpp:390-418](), [src/tiled/scriptmodule.cpp:522-572]()

### Custom Tools

Scripts can create custom editing tools:

```javascript
tiled.registerTool("MyTool", {
    name: "My Custom Tool",
    icon: "my-tool-icon.png",
    activated: function() { /* Tool activated */ },
    deactivated: function() { /* Tool deactivated */ },
    mousePressed: function(button, x, y, modifiers) { /* Handle click */ }
});
```

Sources: [src/tiled/scriptmodule.cpp:448-463]()

### Custom File Formats

Scripts can implement custom map and tileset file formats:

```javascript
tiled.registerMapFormat("myformat", {
    name: "My Custom Format",
    extension: "mycustom",
    read: function(fileName) { /* Read map file */ },
    write: function(map, fileName) { /* Write map file */ }
});
```

Sources: [src/tiled/scriptmodule.cpp:420-446]()

## Data Types and Utilities

The API includes several utility types and helper classes. Primitive geometry types are plain JavaScript objects (interfaces), while the utility classes are instantiable.

### Geometry Interfaces

| Type | Description |
|---|---|
| `rect` | Object with `x`, `y`, `width`, `height`. Created with `Qt.rect()`. |
| `point` | Object with `x`, `y`. Created with `Qt.point()`. |
| `size` | Object with `width`, `height`. Created with `Qt.size()`. |
| `region` | Discrete region, typically of a `TileLayer`. Has `boundingRect`, `rects`, `contains()`, `add()`, `subtract()`, `intersect()`, `contiguousRegions()`. |
| `Polygon` | Alias for `point[]`; assigned to `MapObject.polygon`. |

### Property Value Types

| Type | Description |
|---|---|
| `FilePath` | File path property value. Has `url` (QUrl) and `localFile` (string). Created with `tiled.filePath()`. |
| `ObjectRef` | Object reference property value with `id`. Created with `tiled.objectRef()`. |
| `PropertyValue` | Typed property value for custom enum or class types. Has `value`, `typeId`, `typeName`. Created with `tiled.propertyValue()`. |
| `PropertyType` | Base for `EnumPropertyType` and `ClassPropertyType`; represents project-defined custom types. |

### File I/O

| Class | Source file | Description |
|---|---|---|
| `TextFile` | [src/tiled/scriptfile.cpp]() | Read/write text files. Requires `commit()` after writing. |
| `BinaryFile` | [src/tiled/scriptfile.cpp]() | Read/write binary files as `ArrayBuffer`. |

### UI and Interaction

| Class | Source file | Description |
|---|---|---|
| `ScriptDialog` | [src/tiled/scriptdialog.cpp]() | Build custom modal dialogs with widgets (labels, inputs, combos, checkboxes, sliders, file edits, radio groups). |
| `ScriptSession` | [src/tiled/scriptsession.cpp]() | Persistent key/value session storage. Accessed via `tiled.session`. |

### Image and Process

| Class | Source file | Description |
|---|---|---|
| `ScriptImage` | [src/tiled/scriptimage.cpp]() | Pixel-level image manipulation. Returned from `Tile.image`, `TileMap.toImage()`. |
| `ScriptProcess` | [src/tiled/scriptprocess.cpp]() | Launch and interact with external processes. |

### Geometry Helpers

| Class | Source file | Description |
|---|---|---|
| `ScriptGeometry` | [src/tiled/scriptgeometry.cpp]() | Static helpers for line and ellipse pixel enumeration. |
| `ScriptBase64` | [src/tiled/scriptbase64.cpp]() | Base64 encode/decode. Registered as global functions. |

All of these are registered during engine initialization in `ScriptManager::initialize()`.

Sources: [docs/scripting-doc/index.d.ts:34-975](), [src/tiled/scriptmanager.cpp:367-417](), [src/tiled/scriptfile.cpp](), [src/tiled/scriptdialog.cpp](), [src/tiled/scriptsession.cpp](), [src/tiled/scriptimage.cpp](), [src/tiled/scriptprocess.cpp](), [src/tiled/scriptgeometry.cpp](), [src/tiled/scriptbase64.cpp]()

## Script Execution Model

Scripts are loaded and executed through the following process:

```mermaid
flowchart TD
    A["Tiled startup"] --> B["ScriptManager.initialize()"]
    B --> C["Register utility classes\nand tiled object"]
    C --> D["ScriptManager.loadExtensions()"]
    D --> E["Find extension directories"]
    E --> F["Load .js files in extensions"]
    F --> G["evaluateFileOrLoadModule(file)"]
    G -->|".js file"| H["evaluateFile(file)"]
    G -->|"other module"| I["importModule(file)"]
    
    J["File change detected"] --> K["scriptFilesChanged()"] --> L["ScriptManager.reset()"] --> B
```

Sources: [src/tiled/scriptmanager.cpp:259-297](), [src/tiled/scriptmanager.cpp:367-417](), [src/tiled/scriptmanager.cpp:430-434]()

## See Also

- [Extension System](#7) for a general overview of Tiled's extension mechanisms
- [Tool System](#6) for details on how tools are implemented
- [Custom Properties](#2.3) for information about the property system

---

# Page: Plugin System

# Plugin System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- qbs/imports/PythonProbe.qbs
- qbs/imports/TiledPlugin.qbs
- qbs/imports/TiledQtGuiApplication.qbs
- qbs/imports/TiledTest.qbs
- src/karchive/karchive.qbs
- src/libtiled/compression.cpp
- src/libtiled/compression.h
- src/libtiled/libtiled.qbs
- src/libtiledquick/libtiledquick.qbs
- src/plugins/python/.gitignore
- src/plugins/python/python.qbs
- src/plugins/python/pythonbind.cpp
- src/plugins/python/pythonplugin.cpp
- src/plugins/python/pythonplugin.h
- src/plugins/python/qtbinding.py
- src/plugins/python/scripts/fotf.py
- src/plugins/python/scripts/lib/cpystruct.py
- src/plugins/python/scripts/lib/lbm.py
- src/plugins/python/scripts/lib/mappy_types.py
- src/plugins/python/scripts/lib/utils.py
- src/plugins/python/scripts/mappy.py
- src/plugins/python/scripts/pk2.py
- src/plugins/python/scripts/zst.py
- src/plugins/python/tiledbinding.py
- src/plugins/rpmap/rpmap.qbs
- src/qtsingleapplication/qtsingleapplication.qbs
- src/tiledquick/tiledquick.qbs
- src/tiledquickplugin/tiledquickplugin.qbs

</details>



The Tiled Plugin System allows developers to extend Tiled's functionality through JavaScript (or TypeScript) without modifying the core application. This system enables the creation of custom map formats, tileset formats, tools, and actions that seamlessly integrate with Tiled's interface. This page covers the architecture and usage of the plugin system.

For information about writing scripts in general, see [Scripting](#7.1).

## Architecture Overview

The plugin system in Tiled is built on a JavaScript engine that loads and manages extensions. At its core are two main components: the ScriptManager, which handles script loading and evaluation, and the ScriptModule, which provides the API that plugins use to interact with Tiled.

```mermaid
flowchart TD
    subgraph "Plugin System Core"
        ScriptManager["ScriptManager"]
        ScriptModule["ScriptModule"]
        QQmlEngine["QQmlEngine"]
        FileWatcher["FileSystemWatcher"]
    end

    subgraph "Extension Sources"
        UserExtensions["User Extensions Directory"]
        ProjectExtensions["Project Extensions"]
    end

    subgraph "Plugin Types"
        MapFormats["Map Formats"]
        TilesetFormats["Tileset Formats"]
        Tools["Tools"]
        Actions["Actions"]
        MenuExtensions["Menu Extensions"]
    end

    ScriptManager --> ScriptModule
    ScriptManager --> QQmlEngine
    ScriptManager --> FileWatcher
    
    UserExtensions --> ScriptManager
    ProjectExtensions --> ScriptManager
    
    ScriptModule --> MapFormats
    ScriptModule --> TilesetFormats
    ScriptModule --> Tools
    ScriptModule --> Actions
    ScriptModule --> MenuExtensions
```

Sources: [src/tiled/scriptmanager.cpp:78-167](), [src/tiled/scriptmodule.cpp:56-76]()

## Extension Loading Process

The ScriptManager discovers and loads extensions from two primary sources:
1. The global user extensions directory (~/.tiled/extensions)
2. Project-specific extensions directories (when a project is loaded)

Extensions are loaded when Tiled starts and can be dynamically reloaded when files change.

```mermaid
sequenceDiagram
    participant App as Tiled
    participant SM as ScriptManager
    participant FSW as FileSystemWatcher
    participant QQml as QQmlEngine
    participant Mod as ScriptModule
    
    App->>SM: initialize()
    SM->>SM: refreshExtensionsPaths()
    SM->>QQml: create engine
    SM->>Mod: create module
    SM->>SM: loadExtensions()
    
    loop For each extension path
        SM->>FSW: addPath(extensionPath)
        SM->>SM: loadExtension(extensionPath)
        loop For each JS file
            SM->>SM: evaluateFileOrLoadModule(jsFile)
            SM->>FSW: addPath(jsFile)
        end
    end
    
    FSW->>SM: pathsChanged(changedFiles)
    SM->>SM: reset()
```

Sources: [src/tiled/scriptmanager.cpp:260-298](). [src/tiled/scriptmanager.cpp:430-434]()

## Plugin Types

Tiled supports several types of plugins that extend different aspects of the application:

| Plugin Type | Description | Registration Method |
|-------------|-------------|---------------------|
| Map Format | Adds support for custom map file formats | `tiled.registerMapFormat()` |
| Tileset Format | Adds support for custom tileset file formats | `tiled.registerTilesetFormat()` |
| Tool | Adds new tools to the toolbox | `tiled.registerTool()` |
| Action | Creates custom commands that can be triggered from menus | `tiled.registerAction()` |

Each plugin type has a specific registration method and expected interface.

### Plugin Type Hierarchy

```mermaid
classDiagram
    class ScriptModule {
        +registerAction()
        +registerMapFormat()
        +registerTilesetFormat()
        +registerTool()
        +extendMenu()
    }
    
    class ScriptedAction {
        +id: string
        +text: string
        +shortcut: string
        +checkable: boolean
        +enabled: boolean
        +callback: function
    }
    
    class ScriptedFileFormat {
        +name: string
        +shortName: string
        +extension: string
        +read(): object
        +write(map, filename)
    }
    
    class ScriptedMapFormat {
        +read(): EditableMap
        +write(map, filename)
    }
    
    class ScriptedTilesetFormat {
        +read(): EditableTileset
        +write(tileset, filename)
    }
    
    class ScriptedTool {
        +name: string
        +activated()
        +deactivated()
        +mousePressed()
        +mouseReleased()
        +mouseMoved()
    }
    
    ScriptModule --> ScriptedAction
    ScriptModule --> ScriptedMapFormat
    ScriptModule --> ScriptedTilesetFormat
    ScriptModule --> ScriptedTool
    
    ScriptedFileFormat <|-- ScriptedMapFormat
    ScriptedFileFormat <|-- ScriptedTilesetFormat
```

Sources: [src/tiled/scriptmodule.cpp:392-462](), [src/tiled/scriptmodule.h:123-126]()

## Creating Plugins

### Map and Tileset Format Plugins

Map and tileset format plugins allow Tiled to read and write maps and tilesets in custom formats. The format objects must provide a name, a short name, a file extension, and the appropriate read and/or write methods.

Example of a map format plugin structure:

```js
// Define a map format plugin
const myMapFormat = {
    name: "My Map Format",
    shortName: "myformat",
    extension: "mmap",
    
    // Optional read function to import maps
    read: function(fileName) {
        // Read and parse the file
        // Return an EditableMap
    },
    
    // Optional write function to export maps
    write: function(map, fileName) {
        // Convert the map to the custom format
        // Write to the file
        return true; // Return success/failure
    }
};

// Register the format with Tiled
tiled.registerMapFormat("myformat", myMapFormat);
```

Similarly, tileset formats are registered with `tiled.registerTilesetFormat()`.

Sources: [src/tiled/scriptmodule.cpp:420-446]()

### Tool Plugins

Tool plugins add new tools to Tiled's toolbox. They can interact with the map editor through mouse and keyboard events.

```js
// Define a custom tool
const myTool = {
    name: "My Custom Tool",
    icon: "mytool-icon.png", // Path to the icon

    // Called when the tool is activated
    activated: function() {
        // Set up the tool
    },
    
    // Called when the tool is deactivated
    deactivated: function() {
        // Clean up
    },
    
    // Mouse event handlers
    mousePressed: function(button, x, y, modifiers) {
        // Handle mouse press event
    },
    
    mouseMoved: function(x, y, modifiers) {
        // Handle mouse move event
    },
    
    mouseReleased: function(button, x, y, modifiers) {
        // Handle mouse release event
    }
};

// Register the tool
tiled.registerTool("mytool", myTool);
```

Sources: [src/tiled/scriptmodule.cpp:448-462]()

### Action Plugins

Action plugins create custom commands that can be triggered from menus or keyboard shortcuts.

```js
// Register a custom action
const myAction = tiled.registerAction("MyAction", function(action) {
    // Code to execute when the action is triggered
    tiled.log("My action was triggered!");
});

// Configure the action
myAction.text = "My Custom Action";
myAction.shortcut = "Ctrl+Alt+M";
myAction.checkable = false;
myAction.enabled = true;

// Add the action to a menu
tiled.extendMenu("Edit", [
    { action: "MyAction" }
]);
```

Sources: [src/tiled/scriptmodule.cpp:392-418](), [src/tiled/scriptmodule.cpp:522-572]()

## Extension Management

### Extension Paths

The ScriptManager loads extensions from two main sources:

1. User extensions directory: `~/.tiled/extensions`
2. Project-specific extensions directory: specified in the project file

Project extensions can be enabled or disabled for security reasons.

```mermaid
flowchart TD
    subgraph "Extension Paths"
        direction LR
        UserDir["~/.tiled/extensions"]
        ProjectDir["Project-defined\nextensions directory"]
    end

    subgraph "ScriptManager"
        ExtensionsList["mExtensionsPaths"]
        FileWatcher["FileSystemWatcher"]
        LoadProcess["loadExtensions()"]
    end

    UserDir --> ExtensionsList
    ProjectDir --> ExtensionsList
    ExtensionsList --> LoadProcess
    LoadProcess --> FileWatcher
    FileWatcher -- "File changed" --> LoadProcess
```

Sources: [src/tiled/scriptmanager.cpp:436-473]()

### Security Considerations

Project extensions are disabled by default to prevent automatically executing untrusted code. Users must explicitly enable extensions for a project.

The enableProjectExtensions() method adds a project to the list of trusted projects:

```mermaid
sequenceDiagram
    participant User
    participant ScriptManager
    participant Project

    User->>ScriptManager: enableProjectExtensions()
    ScriptManager->>ScriptManager: Get current project
    ScriptManager->>ScriptManager: Add to scriptingEnabledProjects
    ScriptManager->>ScriptManager: refreshExtensionsPaths()
    ScriptManager->>Project: Load project extensions
```

Sources: [src/tiled/scriptmanager.cpp:475-488]()

## Plugin System Initialization

When Tiled starts, the ScriptManager initializes the script engine, sets up the global JavaScript objects, and loads the extensions. The initialization process creates a QQmlEngine for JavaScript evaluation and registers the Tiled API.

```mermaid
flowchart TD
    subgraph "Script Engine Initialization"
        CreateEngine["Create QQmlEngine"]
        CreateModule["Create ScriptModule"]
        SetupGlobals["Setup global objects"]
        RegisterTypes["Register API types"]
        LoadExtensions["Load extensions"]
    end

    CreateEngine --> CreateModule
    CreateModule --> SetupGlobals
    SetupGlobals --> RegisterTypes
    RegisterTypes --> LoadExtensions
```

The initialization registers all the available API classes for use in scripts:

```js
// Types available in the global scope
Tiled        // ScriptModule metaclass
tiled        // ScriptModule instance
AssetType    // Enum for asset types
BlendMode    // Enum for blend modes
GroupLayer   // EditableGroupLayer class
Image        // ScriptImage class
Layer        // EditableLayer class
// ... and many more
```

Sources: [src/tiled/scriptmanager.cpp:367-417]()

## Common Use Cases

### Custom File Formats

One of the most common uses for plugins is to add support for custom file formats. This allows Tiled to integrate with game engines and other tools that use custom map or tileset formats.

### Game Engine Integration

Tiled ships with several export plugins that integrate with popular game engines, such as:

- GameMaker Studio (GMX and YY formats)
- Godot (TSCN scenes)
- Defold
- And more

These plugins serve as examples of how to implement custom format plugins.

Sources: [src/plugins/gmx/gmxplugin.cpp:99-604](), [docs/reference/support-for-tmx-maps.rst:1-551]()

### UI Extensions

Plugins can extend Tiled's user interface by adding custom tools, actions, and menu items. This allows for specialized editing tools tailored to specific game development workflows.

## Conclusion

The Tiled Plugin System provides a powerful way to extend the functionality of the editor through JavaScript. By understanding the plugin system architecture and the available API, developers can create custom integrations, tools, and workflows that enhance Tiled for their specific needs.

For detailed API documentation, see the [Scripting API Reference](#7.1) which covers all available classes and methods that can be used when developing plugins.

---

# Page: File Formats

# File Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/index.rst
- docs/manual/export-custom.rst
- docs/manual/export-generic.rst
- docs/manual/export-image.rst
- docs/manual/export-other.rst
- docs/manual/export.rst
- docs/manual/images/export/stardew-valley-map.png
- docs/manual/images/preferences-general.png
- docs/manual/images/python-windows.png
- docs/manual/introduction.rst
- docs/manual/maps.rst
- docs/manual/python.rst
- docs/reference/global-tile-ids.rst
- docs/reference/json-map-format.rst
- docs/reference/support-for-tmx-maps.rst
- docs/reference/tmx-changelog.rst
- docs/reference/tmx-map-format.rst
- src/libtiled/map.cpp
- src/libtiled/map.h
- src/libtiled/mapreader.cpp
- src/libtiled/maptovariantconverter.cpp
- src/libtiled/maptovariantconverter.h
- src/libtiled/mapwriter.cpp
- src/libtiled/varianttomapconverter.cpp
- src/libtiled/varianttomapconverter.h
- src/plugins/gmx/gmxplugin.cpp
- src/plugins/lua/luaplugin.cpp
- src/plugins/lua/luatablewriter.cpp
- src/plugins/lua/luatablewriter.h
- src/tiled/changemapproperty.h

</details>



## Purpose and Scope

This page describes the map and tileset file formats supported by Tiled, the C++ serialization classes that implement them, tile data encoding options, and the Global Tile ID scheme used to reference tiles across formats. It covers both the native read/write formats (TMX/JSON) and the plugin-based export-only formats (Lua, GMX, etc.).

- For a detailed field-by-field specification of the TMX and JSON formats, see [TMX and JSON Formats](#8.1).
- For an in-depth look at the individual serialization C++ classes, see [Map Serialization](#8.2).
- For adding custom formats via JavaScript scripting, see [Scripting API](#7.1).
- For native C++ plugins and the Python plugin, see [Plugin System](#7.2).

---

## Supported Formats

Tiled groups formats into three categories:

| Category | Description |
|----------|-------------|
| **Native read/write** | Tiled can open and save these directly (TMX, JSON) |
| **Plugin export-only** | Available via compiled C++ plugins; write-only (Lua, GMX, Godot, etc.) |
| **Custom** | Registered at runtime via JavaScript or Python scripts |

### Format Reference Table

| Format | Extension(s) | Asset Types | Direction | Key Classes |
|--------|-------------|-------------|-----------|-------------|
| TMX | `.tmx` | Map | Read/Write | `MapReader`, `MapWriter` |
| TSX | `.tsx` | Tileset | Read/Write | `MapReader`, `MapWriter` |
| TX | `.tx` | Object Template | Read/Write | `MapReader`, `MapWriter` |
| JSON Map | `.tmj`, `.json` | Map | Read/Write | `MapToVariantConverter`, `VariantToMapConverter` |
| JSON Tileset | `.tsj`, `.json` | Tileset | Read/Write | `MapToVariantConverter`, `VariantToMapConverter` |
| Lua | `.lua` | Map, Tileset | Write only | `LuaPlugin`, `LuaWriter`, `LuaTableWriter` |
| GameMaker | `.room.gmx` | Map | Write only | `GmxPlugin` |

Sources: [src/libtiled/mapreader.cpp:62-154](), [src/libtiled/mapwriter.cpp:59-110](), [src/libtiled/maptovariantconverter.h:44-95](), [src/libtiled/varianttomapconverter.h:45-90](), [src/plugins/lua/luaplugin.cpp:59-111](), [src/plugins/gmx/gmxplugin.cpp:99-110]()

---

## Format-to-Implementation Mapping

**File formats and their implementing classes**

```mermaid
graph TD
    subgraph "Native XML Formats"
        tmx_file["&quot;.tmx / .tsx / .tx&quot;"]
    end
    subgraph "Native JSON Formats"
        json_file["&quot;.tmj / .tsj / .json&quot;"]
    end
    subgraph "Plugin Export Formats"
        lua_file["&quot;.lua&quot;"]
        gmx_file["&quot;.room.gmx&quot;"]
    end

    subgraph "libtiled (src/libtiled/)"
        MapReaderPrivate["MapReaderPrivate\nmapreader.cpp"]
        MapWriterPrivate["MapWriterPrivate\nmapwriter.cpp"]
        VariantToMapConverter["VariantToMapConverter\nvarianttomapconverter.cpp"]
        MapToVariantConverter["MapToVariantConverter\nmaptovariantconverter.cpp"]
    end

    subgraph "plugins (src/plugins/)"
        LuaWriter["LuaWriter\nluaplugin.cpp"]
        GmxPlugin["GmxPlugin\ngmxplugin.cpp"]
    end

    tmx_file -->|"read"| MapReaderPrivate
    MapReaderPrivate -->|"produces Map/Tileset"| Model["Map / Tileset"]
    Model -->|"write"| MapWriterPrivate
    MapWriterPrivate -->|"write"| tmx_file

    json_file -->|"read"| VariantToMapConverter
    VariantToMapConverter -->|"produces Map/Tileset"| Model
    Model -->|"write"| MapToVariantConverter
    MapToVariantConverter -->|"write"| json_file

    Model -->|"write"| LuaWriter
    LuaWriter --> lua_file

    Model -->|"write"| GmxPlugin
    GmxPlugin --> gmx_file
```

Sources: [src/libtiled/mapreader.cpp:156-206](), [src/libtiled/mapwriter.cpp:123-194](), [src/libtiled/varianttomapconverter.cpp:49-162](), [src/libtiled/maptovariantconverter.cpp:41-133](), [src/plugins/lua/luaplugin.cpp:113-201]()

---

## Native Formats: TMX and JSON

### TMX (Tile Map XML)

TMX is the primary XML-based format. Maps are stored in `.tmx`, tilesets in `.tsx`, and object templates in `.tx`. Reading uses Qt's `QXmlStreamReader`; writing uses `QXmlStreamWriter`.

A map file has this top-level structure:

```xml
<map version="1.10" orientation="orthogonal" width="20" height="15"
     tilewidth="32" tileheight="32" infinite="0" nextlayerid="4" nextobjectid="5">
  <editorsettings>
    <chunksize width="16" height="16"/>
    <export target="output.json" format="json"/>
  </editorsettings>
  <properties> ... </properties>
  <tileset firstgid="1" source="tiles.tsx"/>
  <layer id="1" name="Ground" width="20" height="15">
    <data encoding="base64" compression="zlib"> ... </data>
  </layer>
  <objectgroup id="2" name="Objects"> <object .../> </objectgroup>
  <imagelayer id="3" name="Background"> <image source="bg.png"/> </imagelayer>
  <group id="4" name="GroupLayer"> ... </group>
</map>
```

A standalone tileset file (`.tsx`) has a `<tileset>` root element (without `firstgid`).

### JSON Format

The JSON format mirrors TMX structure using objects and arrays. The `type` field on the root object distinguishes `"map"` from `"tileset"`.

The `MapToVariantConverter` class has a `mVersion` field controlling output compatibility:
- **Version 1** (Tiled ≤ 1.1): tile properties in separate `tileproperties`/`tilepropertytypes` maps keyed by string tile ID.
- **Version 2** (Tiled ≥ 1.2): `tiles` as an array of objects each with an `id` field; properties stored inline.

Sources: [src/libtiled/maptovariantconverter.h:44-48](), [src/libtiled/maptovariantconverter.cpp:280-350]()

---

## Tile Layer Data Encoding

The `Map::LayerDataFormat` enum [src/libtiled/map.h:116-123]() controls how GID arrays are encoded inside `<data>` elements (TMX) or `data` fields (JSON):

| `LayerDataFormat` Enum | TMX Attribute | Description |
|------------------------|---------------|-------------|
| `XML` | *(no attribute)* | One `<tile gid="N"/>` element per cell |
| `CSV` | `encoding="csv"` | Comma-separated GID integers |
| `Base64` | `encoding="base64"` | Raw 4-byte-per-cell binary, base64-encoded |
| `Base64Gzip` | `encoding="base64" compression="gzip"` | gzip-compressed, base64-encoded |
| `Base64Zlib` | `encoding="base64" compression="zlib"` | zlib-compressed, base64-encoded |
| `Base64Zstandard` | `encoding="base64" compression="zstd"` | Zstandard-compressed, base64-encoded |

The default format for new maps is `Base64Zlib`. `MapWriterPrivate` stores the active format in `mLayerDataFormat` and applies it in `writeTileLayerData()`.

Sources: [src/libtiled/map.h:116-123](), [src/libtiled/mapwriter.cpp:76](), [src/libtiled/mapwriter.cpp:587-633](), [src/libtiled/mapreader.cpp:931-1000]()

### Infinite Maps and Chunks

When `Map::infinite()` is `true`, tile layer data is broken into `<chunk>` sub-elements (TMX) or a `chunks` array (JSON). Each chunk records `x`, `y`, `width`, `height` in tile coordinates and contains tile data in the configured encoding. Default chunk size is 16×16 tiles, configurable via `<editorsettings><chunksize>`.

`MapWriterPrivate::writeTileLayer()` [src/libtiled/mapwriter.cpp:534-585]() calls `tileLayer.sortedChunksToWrite(mChunkSize)` to get the list of populated chunk rectangles before writing them.

Sources: [src/libtiled/mapwriter.cpp:565-584](), [src/libtiled/mapreader.cpp:340-370]()

---

## Global Tile IDs (GIDs)

Every tile cell in layer data is stored as a 32-bit unsigned integer called a Global Tile ID. The upper four bits encode flip and rotation flags; the remaining bits hold the tile's position within the global tileset address space.

| Bits | Flag |
|------|------|
| Bit 31 | Flip horizontally |
| Bit 30 | Flip vertically |
| Bit 29 | Flip diagonally (transpose) |
| Bit 28 | Rotate 120° (hexagonal maps only) |
| Bits 0–27 | Tileset `firstgid` + local tile index |

A GID of `0` represents an empty cell.

The `GidMapper` class manages the `firstgid`-to-`Tileset` mapping and provides the encoding/decoding functions `cellToGid()` and `gidToCell()`. Every serialization class maintains its own `GidMapper mGidMapper` instance, populated from the ordered tileset list as tilesets are processed.

**GID resolution across serialization classes**

```mermaid
graph LR
    subgraph "GidMapper (libtiled/gidmapper.h)"
        insert["insert(firstGid, tileset)"]
        cellToGid["cellToGid(cell) -> uint"]
        gidToCell["gidToCell(gid) -> Cell"]
    end

    MapWriterPrivate["MapWriterPrivate\n(mapwriter.cpp)"] --> insert
    MapWriterPrivate --> cellToGid

    MapReaderPrivate["MapReaderPrivate\n(mapreader.cpp)"] --> insert
    MapReaderPrivate --> gidToCell

    MapToVariantConverter["MapToVariantConverter\n(maptovariantconverter.cpp)"] --> insert
    MapToVariantConverter --> cellToGid

    VariantToMapConverter["VariantToMapConverter\n(varianttomapconverter.cpp)"] --> insert
    VariantToMapConverter --> gidToCell

    LuaWriter["LuaWriter\n(luaplugin.cpp)"] --> insert
    LuaWriter --> cellToGid
```

Sources: [src/libtiled/mapwriter.cpp:105](), [src/libtiled/mapreader.cpp:147](), [src/libtiled/maptovariantconverter.h:84](), [src/libtiled/varianttomapconverter.h:73](), [src/plugins/lua/luaplugin.cpp:103]()

---

## Embedded vs. External Tilesets

Both TMX and JSON support two tileset storage modes:

- **Embedded**: The full tileset definition appears inline inside the map file.
- **External**: The map file contains only `firstgid` and a relative `source` path. The tileset data is in a separate `.tsx` / `.tsj` file.

When writing, `MapWriterPrivate::writeTileset()` [src/libtiled/mapwriter.cpp:307-325]() checks `tileset.fileName()`. If non-empty, it writes only the `firstgid` + `source` attributes and returns without writing tileset content.

When reading an external tileset reference, `MapReaderPrivate::readTileset()` [src/libtiled/mapreader.cpp:451-464]() calls `p->readExternalTileset()`. If loading fails, it inserts a placeholder `Tileset` with `status = LoadingError` so the rest of the map can still load.

Sources: [src/libtiled/mapreader.cpp:372-470](), [src/libtiled/mapwriter.cpp:307-330](), [src/libtiled/varianttomapconverter.cpp:230-251](), [src/libtiled/maptovariantconverter.cpp:162-178]()

---

## Properties Serialization

Custom properties on maps, layers, objects, tiles, tilesets, and Wang sets are serialized differently per format:

| Format | Property Representation |
|--------|------------------------|
| **TMX** | `<properties>` container with `<property name="..." type="..." value="..."/>` children; class-typed properties have a nested `<properties>` child |
| **JSON (v2)** | `"properties"` array: `[{"name":"...","type":"...","value":...,"propertytype":"..."}]` |
| **Lua** | Flat `properties` table keyed by property name; object references written as `{id = N}` sub-tables |

Sources: [src/libtiled/mapreader.cpp:1475-1600](), [src/libtiled/mapwriter.cpp:870-930](), [src/libtiled/maptovariantconverter.cpp:364-420](), [src/plugins/lua/luaplugin.cpp:276-299]()

---

## Lua Export Format

The Lua plugin at `src/plugins/lua/luaplugin.cpp` provides two write-only formats: `LuaMapFormat` and `LuaTilesetFormat`. Output is a Lua file returning a table (`return { ... }`).

The `LuaWriter` class delegates all output to `LuaTableWriter` [src/plugins/lua/luatablewriter.cpp](), which manages indentation, comma placement, and quoting. Tile layer data behavior depends on the configured encoding:

- `XML` and `CSV`: tile GIDs are written as a Lua array (`data = {1, 2, 3, ...}`), using the `"lua"` encoding label.
- `Base64*`: tile data is base64-encoded (and optionally compressed), written as a string value.

Sources: [src/plugins/lua/luaplugin.cpp:545-641](), [src/plugins/lua/luatablewriter.cpp]()

---

## Editor Settings Persistence

The `<editorsettings>` element (TMX) / `"editorsettings"` object (JSON) stores data consumed only by the Tiled editor itself, not by importers:

| Setting | Field in Map | Description |
|---------|-------------|-------------|
| `chunksize` | `Map::chunkSize()` | Chunk dimensions for infinite maps |
| `export.target` | `Map::exportFileName` | Last export path |
| `export.format` | `Map::exportFormat` | Short name of the last export format |

These are written only when they differ from defaults [src/libtiled/mapwriter.cpp:252-272]().

Sources: [src/libtiled/map.h:76-78](), [src/libtiled/mapreader.cpp:340-370](), [src/libtiled/mapwriter.cpp:252-272]()

---

## Backwards Compatibility

The codebase handles several format migrations transparently on read:

| Issue | Version | Handling |
|-------|---------|----------|
| `type` vs `class` on tiles/objects | 1.9 → 1.10 | `FileFormat::classPropertyNameForObject()` selects the correct attribute name per compatibility version |
| Terrain types → WangSet | pre-1.5 | `readTilesetTerrainTypes()` converts `<terraintypes>` into a `WangSet::Corner` set |
| Old WangId hex encoding | pre-1.5 | `WangId::fromUint()` handles the old 32-bit hex format |
| Separate corner/edge Wang colors | pre-1.5 | `wangcornercolor`/`wangedgecolor` elements remapped to unified `wangcolor` with index remapping |
| TMW-style animation frame properties | legacy | `animation-frame0`/`animation-delay0` properties converted to `Tile::setFrames()` |

Sources: [src/libtiled/mapreader.cpp:725-863](), [src/libtiled/mapreader.cpp:581-599](), [src/plugins/lua/luaplugin.cpp:54-57]()

---

# Page: TMX and JSON Formats

# TMX and JSON Formats

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- docs/index.rst
- docs/manual/export-custom.rst
- docs/manual/export-generic.rst
- docs/manual/export-image.rst
- docs/manual/export-other.rst
- docs/manual/export.rst
- docs/manual/images/export/stardew-valley-map.png
- docs/manual/images/preferences-general.png
- docs/manual/images/python-windows.png
- docs/manual/introduction.rst
- docs/manual/maps.rst
- docs/manual/python.rst
- docs/reference/global-tile-ids.rst
- docs/reference/json-map-format.rst
- docs/reference/support-for-tmx-maps.rst
- docs/reference/tmx-changelog.rst
- docs/reference/tmx-map-format.rst
- src/plugins/gmx/gmxplugin.cpp

</details>



This page provides technical documentation for Tiled's native file formats: TMX (Tiled Map XML) and JSON (JavaScript Object Notation). These formats are used to store map and tileset data created with the Tiled map editor. For information about libraries and frameworks that support these formats, see [Support for TMX Maps](#8).

## Overview

Tiled uses two primary file formats for storing maps and tilesets:

1. **TMX**: An XML-based format that is Tiled's native format for maps (`.tmx` files) and tilesets (`.tsx` files)
2. **JSON**: An alternative format that provides the same functionality but in JSON syntax (`.tmj` for maps and `.tsj` for tilesets)

Both formats contain the same information but use different syntaxes, allowing developers to choose the format that best integrates with their tool chain.

### File Extensions

| Format | Maps | Tilesets | Object Templates |
|--------|------|----------|-----------------|
| TMX (XML) | `.tmx` | `.tsx` | `.tx` |
| JSON | `.tmj` (or `.json`) | `.tsj` (or `.json`) | `.tj` (or `.json`) |

External tilesets referenced from a `.tmx` file use a `source` attribute pointing to the `.tsx` file. The `firstgid` is stored in the map, not the tileset file.

**Format-to-class diagram (code entity bridge)**

```mermaid
flowchart TD
    subgraph "File Formats"
        TMX["TMX (.tmx/.tsx)"]
        JSON["JSON (.tmj/.tsj)"]
    end

    subgraph "Serialization (src/libtiled)"
        MapReader["MapReader\n(mapwriter.h / mapreader.cpp)"]
        MapWriter["MapWriter\n(mapwriter.h / mapwriter.cpp)"]
        VariantToMapConverter["VariantToMapConverter\n(varianttomapconverter.h)"]
        MapToVariantConverter["MapToVariantConverter\n(maptovariantconverter.h)"]
        GidMapper["GidMapper\n(gidmapper.h)"]
    end

    subgraph "In-Memory Model (src/libtiled)"
        Map["Map"]
    end

    TMX -->|"parsed by"| MapReader
    MapReader -->|"uses"| GidMapper
    MapWriter -->|"produces"| TMX
    Map -->|"serialized by"| MapWriter

    JSON -->|"parsed by"| VariantToMapConverter
    VariantToMapConverter -->|"uses"| GidMapper
    Map -->|"serialized by"| MapToVariantConverter
    MapToVariantConverter -->|"produces"| JSON

    MapReader --> Map
    VariantToMapConverter --> Map
```

Sources: [docs/reference/tmx-map-format.rst](), [docs/reference/json-map-format.rst]()

## Map Structure

Both formats represent the same underlying data structures, though they use different syntax. The following diagram maps format elements to their corresponding in-memory C++ classes in `src/libtiled`.

**Format elements mapped to libtiled classes**

```mermaid
flowchart LR
    subgraph "TMX element / JSON type → libtiled class"
        mapEl["&lt;map&gt; / map → Map\n(map.h)"]
        tilesetEl["&lt;tileset&gt; / tileset → Tileset\n(tileset.h)"]
        tileEl["&lt;tile&gt; / tile → Tile\n(tile.h)"]
        layerEl["&lt;layer&gt; / tilelayer → TileLayer\n(tilelayer.h)"]
        ogEl["&lt;objectgroup&gt; / objectgroup → ObjectGroup\n(objectgroup.h)"]
        imgEl["&lt;imagelayer&gt; / imagelayer → ImageLayer\n(imagelayer.h)"]
        grpEl["&lt;group&gt; / group → GroupLayer\n(grouplayer.h)"]
        objEl["&lt;object&gt; / object → MapObject\n(mapobject.h)"]
        wangEl["&lt;wangset&gt; / wangset → WangSet\n(wangset.h)"]
    end

    mapEl --> tilesetEl
    mapEl --> layerEl
    mapEl --> ogEl
    mapEl --> imgEl
    mapEl --> grpEl
    tilesetEl --> tileEl
    tilesetEl --> wangEl
    ogEl --> objEl
    grpEl --> layerEl
```

### Core Components

| TMX Element | JSON `type` / field | libtiled class | Notes |
|---|---|---|---|
| `<map>` | `"map"` root object | `Map` | Root container |
| `<tileset>` | `tilesets` array entry | `Tileset` | Can be inline or external |
| `<tile>` in tileset | `tiles` array entry | `Tile` | Per-tile metadata |
| `<layer>` | `"tilelayer"` | `TileLayer` | Grid of GIDs |
| `<objectgroup>` | `"objectgroup"` | `ObjectGroup` | Free-placed objects |
| `<imagelayer>` | `"imagelayer"` | `ImageLayer` | Background image |
| `<group>` | `"group"` | `GroupLayer` | Layer container |
| `<object>` | objects array entry | `MapObject` | Point/rect/polygon/text/tile |
| `<wangsets>` / `<wangset>` | `wangsets` array | `WangSet` | Terrain set definition |
| `<properties>` / `<property>` | `properties` array | `Properties` | Custom key-value pairs |

Sources: [docs/reference/tmx-map-format.rst](), [docs/reference/json-map-format.rst]()

## TMX Format

The TMX format is an XML-based format used by Tiled to store maps and tilesets. Maps are stored with a `.tmx` extension, while tilesets are stored with a `.tsx` extension.

### Key Elements

#### Map Element

The root element of a TMX map file is the `<map>` element, which contains attributes describing the map's basic properties:

```
<map version="1.8" tiledversion="1.8.0" orientation="orthogonal" 
     renderorder="right-down" width="10" height="10" tilewidth="32" 
     tileheight="32" infinite="0" nextlayerid="1" nextobjectid="1">
```

Key attributes include:
- `version`: The TMX format version
- `orientation`: Map orientation (orthogonal, isometric, staggered, hexagonal)
- `width` and `height`: Map dimensions in tiles
- `tilewidth` and `tileheight`: Dimensions of a single tile
- `infinite`: Whether the map has infinite dimensions

#### Tileset Element

Tilesets define the tiles that can be placed on the map:

```
<tileset firstgid="1" name="terrain" tilewidth="32" tileheight="32" spacing="0" margin="0">
    <image source="terrain.png" width="512" height="512"/>
</tileset>
```

Key attributes include:
- `firstgid`: The first global tile ID in this tileset
- `name`: The name of the tileset
- `tilewidth` and `tileheight`: Dimensions of a single tile

#### Layer Element

Tile layers contain the actual tile data:

```
<layer name="Ground" width="10" height="10">
    <data encoding="csv">
        1,2,3,4,5,6,7,8,9,10,
        11,12,13,14,15,16,17,18,19,20,
        <!-- ... more data ... -->
    </data>
</layer>
```

Key attributes include:
- `name`: The name of the layer
- `width` and `height`: Dimensions of the layer

The `<data>` element contains the tile data, which can be encoded in various formats (CSV, Base64, etc.) and optionally compressed.

#### Object Group Element

Object groups contain map objects:

```
<objectgroup name="Objects">
    <object id="1" name="Player" type="spawn" x="100" y="100" width="32" height="32"/>
</objectgroup>
```

Objects can have various shapes, including rectangles, ellipses, polygons, polylines, and points.

#### Wang Sets (TMX)

Wang sets define terrain connectivity rules for a tileset. They are stored inside `<tileset>` elements.

```xml
<wangsets>
  <wangset name="Terrain" type="corner" tile="-1">
    <properties>...</properties>
    <wangcolor name="Grass" color="#00aa00" tile="0" probability="1"/>
    <wangcolor name="Water" color="#0000ff" tile="5" probability="0.5"/>
    <wangtile tileid="0" wangid="1,0,1,0,1,0,1,0"/>
    <wangtile tileid="1" wangid="2,0,1,0,2,0,1,0"/>
  </wangset>
</wangsets>
```

Key `<wangset>` attributes:
- `name`: Name of the Wang set
- `class`: User-defined class (since 1.9)
- `tile`: Local tile ID of the representative tile
- `type`: `corner`, `edge`, or `mixed` (since 1.5)

Key `<wangcolor>` attributes:
- `name`, `class`, `color` (`#RRGGBB`), `tile`, `probability`

Key `<wangtile>` attributes:
- `tileid`: Local tile ID
- `wangid`: Comma-separated list of 8 color indexes (since 1.5) in order: top, top-right, right, bottom-right, bottom, bottom-left, left, top-left. Index 0 means unset.

#### Object Templates (TMX)

Object templates are stored in separate `.tx` files and referenced from objects using the `template` attribute:

```xml
<object id="3" template="diamond.tx" x="200" y="100"/>
```

A template file has the same structure as an `<object>` element, wrapped in a `<template>` root:

```xml
<?xml version="1.0" encoding="UTF-8"?>
<template>
  <tileset firstgid="1" source="terrain.tsx"/>
  <object name="Diamond" type="gem" width="32" height="32">
    <properties>
      <property name="value" type="int" value="10"/>
    </properties>
  </object>
</template>
```

Sources: [docs/reference/tmx-map-format.rst]()

## JSON Format

The JSON format is an alternative to TMX that provides the same functionality but uses JSON syntax. Maps are stored with a `.tmj` extension, while tilesets are stored with a `.tsj` extension.

### Key Elements

#### Map Object

The root object of a JSON map file contains properties describing the map:

```json
{
  "version": "1.8",
  "tiledversion": "1.8.0",
  "orientation": "orthogonal",
  "renderorder": "right-down",
  "width": 10,
  "height": 10,
  "tilewidth": 32,
  "tileheight": 32,
  "infinite": false,
  "nextlayerid": 1,
  "nextobjectid": 1,
  "layers": [],
  "tilesets": []
}
```

#### Tileset Object

Tilesets define the tiles that can be placed on the map:

```json
{
  "firstgid": 1,
  "name": "terrain",
  "tilewidth": 32,
  "tileheight": 32,
  "spacing": 0,
  "margin": 0,
  "image": "terrain.png",
  "imagewidth": 512,
  "imageheight": 512,
  "tiles": []
}
```

#### Layer Object

Tile layers contain the actual tile data:

```json
{
  "name": "Ground",
  "width": 10,
  "height": 10,
  "type": "tilelayer",
  "data": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
}
```

The `data` array contains global tile IDs that reference tiles in the tilesets.

#### Object Group

Object groups contain map objects:

```json
{
  "name": "Objects",
  "type": "objectgroup",
  "objects": [
    {
      "id": 1,
      "name": "Player",
      "type": "spawn",
      "x": 100,
      "y": 100,
      "width": 32,
      "height": 32
    }
  ]
}
```

#### Wang Sets (JSON)

Wang sets are stored in the `wangsets` array of a tileset object:

```json
{
  "wangsets": [
    {
      "name": "Terrain",
      "type": "corner",
      "tile": -1,
      "colors": [
        {
          "name": "Grass",
          "color": "#00aa00",
          "tile": 0,
          "probability": 1
        }
      ],
      "wangtiles": [
        {
          "tileid": 0,
          "wangid": [1, 0, 1, 0, 1, 0, 1, 0]
        }
      ]
    }
  ]
}
```

The `wangid` array has 8 entries ordered: top, top-right, right, bottom-right, bottom, bottom-left, left, top-left. A value of `0` means unset; `1` refers to the first Wang color.

#### Object Templates (JSON)

Template files (`.tj`) use the following structure:

```json
{
  "type": "template",
  "tileset": {
    "firstgid": 1,
    "source": "terrain.tsj"
  },
  "object": {
    "name": "Diamond",
    "type": "gem",
    "width": 32,
    "height": 32,
    "properties": [
      { "name": "value", "type": "int", "value": 10 }
    ]
  }
}
```

Objects referencing a template use the `template` field:

```json
{
  "id": 3,
  "template": "diamond.tj",
  "x": 200,
  "y": 100
}
```

Properties defined on the instance override template properties.

Sources: [docs/reference/json-map-format.rst]()

## Data Representation

### Tile Data Storage

In both formats, tile data can be stored in various ways:

#### TMX Tile Data

1. **XML Format** (deprecated):
   ```xml
   <data>
     <tile gid="1"/>
     <tile gid="2"/>
     <!-- ... more tiles ... -->
   </data>
   ```

2. **CSV Format**:
   ```xml
   <data encoding="csv">
     1,2,3,4,5,6,7,8,9,10,
     11,12,13,14,15,16,17,18,19,20
   </data>
   ```

3. **Base64 Format** (optionally compressed):
   ```xml
   <data encoding="base64" compression="zlib">
     eJxjYGBgYBzFo3gUj+JRPIpJxABVbAAtAA==
   </data>
   ```

#### JSON Tile Data

1. **Array Format**:
   ```json
   "data": [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20]
   ```

2. **Base64 Format** (optionally compressed):
   ```json
   "data": "eJxjYGBgYBzFo3gUj+JRPIpJxABVbAAtAA==",
   "encoding": "base64",
   "compression": "zlib"
   ```

### Global Tile IDs

Both formats use global tile IDs (GIDs) to reference tiles in layer data. A GID uniquely identifies a tile across all tilesets loaded by a map (but is only valid within that map).

Each tileset has a `firstgid` assigned when it is embedded in or referenced from a map. The first tileset always has `firstgid = 1`. A GID of `0` means the cell is empty.

```
local_tile_id = GID - firstgid_of_containing_tileset
```

To find which tileset a GID belongs to: select the tileset with the largest `firstgid` that is ≤ the GID.

**GID Bit Layout (32-bit unsigned integer)**

The four most significant bits of a GID are flip flags. The remaining 28 bits are the actual tile ID.

```mermaid
block-beta
  columns 8
  b32["Bit 32\n0x80000000\nHoriz flip"]:1
  b31["Bit 31\n0x40000000\nVert flip"]:1
  b30["Bit 30\n0x20000000\nDiag flip*"]:1
  b29["Bit 29\n0x10000000\nHex 120°**"]:1
  id["Bits 1–28: tile ID"]:4
```

\* In orthogonal/isometric maps, bit 30 is the anti-diagonal flip (swaps x/y axes, enabling 90° rotation). In hexagonal maps, it means 60° clockwise rotation.

\*\* Bit 29 is used only in hexagonal maps for 120° clockwise rotation. For non-hexagonal maps, it must still be cleared when reading the tile ID.

| Flag constant | Hex value | Bit | Meaning |
|---|---|---|---|
| `FLIPPED_HORIZONTALLY_FLAG` | `0x80000000` | 32 | Horizontal flip |
| `FLIPPED_VERTICALLY_FLAG` | `0x40000000` | 31 | Vertical flip |
| `FLIPPED_DIAGONALLY_FLAG` | `0x20000000` | 30 | Anti-diagonal flip / hex 60° |
| `ROTATED_HEXAGONAL_120_FLAG` | `0x10000000` | 29 | Hexagonal 120° rotation |

For orthogonal/isometric tiles, the order of operations when rendering is: diagonal flip first, then horizontal, then vertical.

For base64-encoded layer data, GIDs are stored as little-endian 32-bit unsigned integers. For CSV encoding, GIDs are written as decimal integers.

See [docs/reference/global-tile-ids.rst]() for a complete C++ parsing example using `GidMapper` (`src/libtiled/gidmapper.h`).

Sources: [docs/reference/tmx-map-format.rst](), [docs/reference/json-map-format.rst](), [docs/reference/global-tile-ids.rst]()

## Format Conversion

Tiled can read and write both TMX and JSON formats natively. The conversion is handled by separate classes per format. See page 8.2 for detailed serialization internals.

**Tile layer data encoding options**

| Encoding | Compression | TMX `<data>` attributes | JSON `encoding` / `compression` |
|---|---|---|---|
| Raw XML tiles | none | *(no attributes, deprecated)* | N/A |
| CSV | none | `encoding="csv"` | `"encoding":"csv"` |
| Base64 | none | `encoding="base64"` | `"encoding":"base64"` |
| Base64 | zlib | `encoding="base64" compression="zlib"` | `"encoding":"base64","compression":"zlib"` |
| Base64 | gzip | `encoding="base64" compression="gzip"` | `"encoding":"base64","compression":"gzip"` |
| Base64 | zstd | `encoding="base64" compression="zstd"` | `"encoding":"base64","compression":"zstd"` |

Base64-encoded data, after decoding (and optional decompression), is an array of 32-bit little-endian unsigned integers, one per tile cell in row-major order.

For infinite maps, tile data is split into `<chunk>` (TMX) or chunk objects (JSON), each with its own `x`, `y`, `width`, `height` and `data`.

To export a map as JSON: use *File > Export As* and select the JSON file type, or pass `--export-map` on the command line.

Sources: [docs/reference/json-map-format.rst:1-6](), [docs/reference/tmx-map-format.rst:441-488]()

## Properties and Custom Data

Both formats support custom properties on maps, tilesets, layers, objects, tiles, Wang sets, and Wang colors.

### TMX Properties

```xml
<properties>
  <property name="collision" type="bool" value="true"/>
  <property name="description" value="A description"/>
  <property name="color" type="color" value="#ff0000"/>
  <property name="spawnPoint" type="object" value="3"/>
  <property name="config" type="class" propertytype="EnemyConfig">
    <properties>
      <property name="hp" type="int" value="100"/>
    </properties>
  </property>
</properties>
```

### JSON Properties

```json
"properties": [
  { "name": "collision", "type": "bool", "value": true },
  { "name": "description", "type": "string", "value": "A description" },
  { "name": "color", "type": "color", "value": "#ffff0000" },
  { "name": "spawnPoint", "type": "object", "value": 3 },
  {
    "name": "config",
    "type": "class",
    "propertytype": "EnemyConfig",
    "value": { "hp": 100 }
  }
]
```

### Property Types

| `type` value | Value format | Since |
|---|---|---|
| `string` | string | 0.16 |
| `int` | integer | 0.16 |
| `float` | float | 0.16 |
| `bool` | boolean | 0.16 |
| `color` | `#AARRGGBB` string | 0.17 |
| `file` | relative path string | 0.17 |
| `object` | integer (object ID) | 1.4 |
| `class` | nested properties object | 1.8 |

The optional `propertytype` field stores the name of a user-defined custom property type (enum or class), used when `type` is `string`, `int`, or `class`.

Color values use `#AARRGGBB` format (alpha first). A fully opaque red is `#ffff0000`.

Sources: [docs/reference/tmx-map-format.rst](), [docs/reference/json-map-format.rst]()

## Format Evolution

The TMX format version is stored in the `version` attribute of the `<map>` element (e.g., `"1.8"`). The JSON format stores it in the top-level `version` field (saved as a string since 1.6). Both formats also store the Tiled application version in `tiledversion`.

### Notable Changes by Version

| Version | Change |
|---|---|
| 0.16 | `type` attribute on `<property>` (string, int, float, bool) |
| 0.17 | `color` and `file` property types |
| 1.0 | Group layers (`<group>`), text objects (`<text>`), tile `type` attribute |
| 1.1 | Infinite maps with `<chunk>`, object templates, Wang sets (`<wangsets>`) |
| 1.2 | Layer `id` attribute, map `nextlayerid` attribute |
| 1.3 | `<editorsettings>`, zstd compression, `compressionlevel` |
| 1.4 | `objectalignment` on tileset, `tintcolor` on layers, `object` property type |
| 1.5 | Wang set unification (`type`, `colors`), tile `<transformations>`, parallax (`parallaxx`/`parallaxy`) |
| 1.6 | JSON `version` saved as string instead of number |
| 1.8 | `class` property type, `parallaxoriginx`/`parallaxoriginy`, `repeatx`/`repeaty` on image layers, `propertytype` on properties |
| 1.9 | `class` attribute on map/tileset/layer/wangset/wangcolor; `tilerendersize`/`fillmode` on tileset; tile sub-rectangle (`x`,`y`,`width`,`height`) |
| 1.10 | `type` attribute on tile and object restored (was renamed to `class` in 1.9) |
| 1.11.1 | `imageheight`/`imagewidth` on image layers |
| 1.12 | `mode` (blend mode) on layers, capsule object shape, `opacity` on objects, oblique orientation |

For a complete changelog see [docs/reference/tmx-changelog.rst]().

Sources: [docs/reference/tmx-changelog.rst](), [docs/reference/json-map-format.rst:774-918]()

## Library Support

There are many libraries and frameworks available for reading and using TMX and JSON maps in different programming languages and game engines. See [Support for TMX Maps](#8) for a comprehensive list.

Popular options include:
- C++: libtiled (used by Tiled itself)
- C#: MonoGame.Extended, TiledSharp
- JavaScript: Various libraries for web games
- Python: PyTMX, pytmxlib
- Unity: SuperTiled2Unity
- Godot: Built-in support and plugins

These libraries allow developers to load and render Tiled maps in their games without having to parse the formats themselves.

Sources: docs/reference/support-for-tmx-maps.rst

## Export Options

### Export to TMX/JSON

Maps and tilesets can be exported in both TMX and JSON formats using the "File > Export As" menu option or the command line.

### Export to Other Formats

Tiled also supports exporting to various other formats through plugins:

```mermaid
flowchart TD
    Map["Map"] --> FileExporter["File Exporter"]
    FileExporter --> TMX["TMX (.tmx)"]
    FileExporter --> JSON["JSON (.tmj)"]
    FileExporter --> Godot["Godot (.tscn)"]
    FileExporter --> GameMaker["GameMaker (.room.gmx)"]
    FileExporter --> GameMakerStudio2["GameMaker Studio 2 (.yy)"]
    FileExporter --> Defold["Defold (.tilemap)"]
    FileExporter --> Custom["Custom formats via plugins"]
```

The export system can be extended using plugins written in JavaScript or Python.

Sources: docs/manual/export.rst, docs/manual/python.rst

## Best Practices

1. **Choose the right format for your needs**:
   - TMX is more human-readable and widely supported
   - JSON may integrate better with web technologies or certain game engines

2. **Organize your tilesets**:
   - Use separate tileset files (.tsx/.tsj) for reusable tilesets
   - Group related tiles together to improve organization

3. **Use properties effectively**:
   - Add custom properties to objects, tiles, and layers to store game-specific data
   - Use appropriate property types for your data

4. **Consider layer organization**:
   - Use group layers to organize related content
   - Name layers clearly for better maintainability

5. **Optimize for performance**:
   - Use compression for tile data in large maps
   - Consider chunking for infinite maps

Sources: docs/reference/tmx-map-format.rst, docs/reference/json-map-format.rst

---

# Page: Map Serialization

# Map Serialization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/libtiled/map.cpp
- src/libtiled/map.h
- src/libtiled/mapreader.cpp
- src/libtiled/maptovariantconverter.cpp
- src/libtiled/maptovariantconverter.h
- src/libtiled/mapwriter.cpp
- src/libtiled/varianttomapconverter.cpp
- src/libtiled/varianttomapconverter.h
- src/plugins/lua/luaplugin.cpp
- src/plugins/lua/luatablewriter.cpp
- src/plugins/lua/luatablewriter.h
- src/tiled/changemapproperty.h

</details>



This page covers the internal C++ classes responsible for reading and writing map and tileset data. It describes the XML serialization path (`MapReader`/`MapWriter`), the variant-based JSON path (`MapToVariantConverter`/`VariantToMapConverter`), the Lua plugin writer, and the `GidMapper` utility that is shared across all formats.

For the file format specifications themselves (element names, attribute names, encoding rules), see [TMX and JSON Formats](#8.1). For the plugin system that invokes these serializers, see [Plugin System](#7.2).

---

## Architecture Overview

Tiled's serialization layer sits between the in-memory data model (see [Map and Tileset Structure](#4.1)) and the file system. Three distinct paths exist:

**Serialization path diagram**

```mermaid
flowchart TD
    Map["Map / Tileset\n(in-memory)"]

    Map --> MWP["MapWriterPrivate\n(mapwriter.cpp)"]
    MWP --> TMX["TMX file (.tmx/.tsx)"]

    Map --> MVC["MapToVariantConverter\n(maptovariantconverter.cpp)"]
    MVC --> QV["QVariant tree"]
    QV --> JSON["JSON file (.tmj/.tsj)"]

    Map --> LW["LuaWriter\n(luaplugin.cpp)"]
    LW --> LTW["LuaTableWriter\n(luatablewriter.cpp)"]
    LTW --> LUA["Lua file (.lua)"]

    TMX --> MRP["MapReaderPrivate\n(mapreader.cpp)"]
    JSON --> VTC["VariantToMapConverter\n(varianttomapconverter.cpp)"]

    MRP --> Map2["Map / Tileset\n(in-memory)"]
    VTC --> Map2
```

Sources: [src/libtiled/mapreader.cpp:62-151](), [src/libtiled/mapwriter.cpp:59-107](), [src/libtiled/maptovariantconverter.h:45-95](), [src/libtiled/varianttomapconverter.h:45-119](), [src/plugins/lua/luaplugin.cpp:59-104]()

---

## GidMapper

`GidMapper` is shared by all three serialization paths. Its role is to translate between:

- A **Global Tile ID (GID)** — an integer that encodes both a tileset index and a local tile ID, plus flip/rotation flags in the high bits.
- A **`Cell`** — the in-memory representation of a placed tile.

During **writing**, a `GidMapper` is populated by iterating over the map's tilesets in order, assigning each a `firstGid`. The mapper then converts each `Cell` to a GID via `cellToGid()`.

During **reading**, the `GidMapper` is populated as each `<tileset>` element is encountered, mapping `firstGid → SharedTileset`. The mapper then converts GIDs back to `Cell` values via `gidToCell()`.

**GidMapper usage across serializers**

```mermaid
classDiagram
    class GidMapper {
        +insert(firstGid, tileset)
        +cellToGid(cell) unsigned
        +gidToCell(gid) Cell
        +encodeLayerData(tileLayer, format, bounds, level) QByteArray
        +decodeLayerData(tileLayer, data, format, bounds)
        +clear()
    }

    class MapWriterPrivate {
        -mGidMapper : GidMapper
        +writeMap()
        +writeTileset()
        +writeTileLayerData()
    }

    class MapReaderPrivate {
        -mGidMapper : GidMapper
        +readMap()
        +readTileset()
        +cellForGid(gid) Cell
    }

    class MapToVariantConverter {
        -mGidMapper : GidMapper
        +toVariant(map, dir) QVariant
        +addTileLayerData()
    }

    class VariantToMapConverter {
        -mGidMapper : GidMapper
        +toMap(variant, dir) Map
        +readTileLayerData()
    }

    class LuaWriter {
        -mGidMapper : GidMapper
        +writeMap()
        +writeTileLayerData()
    }

    MapWriterPrivate --> GidMapper
    MapReaderPrivate --> GidMapper
    MapToVariantConverter --> GidMapper
    VariantToMapConverter --> GidMapper
    LuaWriter --> GidMapper
```

Sources: [src/libtiled/mapwriter.cpp:104-106](), [src/libtiled/mapreader.cpp:147-148](), [src/libtiled/maptovariantconverter.h:93-94](), [src/libtiled/varianttomapconverter.h:116-118](), [src/plugins/lua/luaplugin.cpp:102-103]()

---

## XML Serialization (TMX)

### MapReader

`MapReader` is the public interface. It delegates all work to `MapReaderPrivate`, which holds a `QXmlStreamReader` and the `GidMapper`.

**Public API of `MapReader`:**

| Method | Description |
|---|---|
| `readMap(device, path)` | Parse a `.tmx` file from a `QIODevice` |
| `readTileset(device, path)` | Parse a `.tsx` tileset file |
| `readObjectTemplate(device, path)` | Parse a `.tx` template file |
| `errorString()` | Return the last error message |
| `resolveReference(ref, path)` | Resolve relative paths (virtual, overridable) |
| `readExternalTileset(path, error)` | Load an external tileset (virtual, overridable) |

**Reading sequence for a map:**

```mermaid
sequenceDiagram
    participant Caller
    participant MapReaderPrivate as "MapReaderPrivate"
    participant GidMapper

    Caller->>MapReaderPrivate: readMap(device, path)
    MapReaderPrivate->>MapReaderPrivate: readMap() — parse <map> attributes
    loop "for each <tileset>"
        MapReaderPrivate->>MapReaderPrivate: readTileset()
        MapReaderPrivate->>GidMapper: insert(firstGid, tileset)
    end
    loop "for each layer element"
        MapReaderPrivate->>MapReaderPrivate: tryReadLayer()
        alt "<layer>"
            MapReaderPrivate->>MapReaderPrivate: readTileLayer()
            MapReaderPrivate->>MapReaderPrivate: readTileLayerData()
            MapReaderPrivate->>GidMapper: gidToCell(gid) — per tile
        else "<objectgroup>"
            MapReaderPrivate->>MapReaderPrivate: readObjectGroup()
        else "<imagelayer>"
            MapReaderPrivate->>MapReaderPrivate: readImageLayer()
        else "<group>"
            MapReaderPrivate->>MapReaderPrivate: readGroupLayer()
        end
    end
    MapReaderPrivate-->>Caller: std::unique_ptr<Map>
```

Sources: [src/libtiled/mapreader.cpp:156-172](), [src/libtiled/mapreader.cpp:241-338](), [src/libtiled/mapreader.cpp:709-723]()

**External tilesets** are detected when the `<tileset>` element has a `source` attribute. `MapReaderPrivate::readTileset()` calls `p->readExternalTileset(absoluteSource, &error)` to load them. If loading fails, a placeholder tileset with `LoadingError` status is inserted so the map can still load.

[src/libtiled/mapreader.cpp:451-464]()

**Backwards compatibility:** `readTilesetTerrainTypes()` reads the legacy `<terraintypes>` element and converts it into a `WangSet` of type `Corner`. The legacy `wangcornercolor`/`wangedgecolor` elements within `<wangset>` are also handled, and their color indices are remapped to the unified color scheme.

[src/libtiled/mapreader.cpp:725-755](), [src/libtiled/mapreader.cpp:757-863]()

---

### MapWriter

`MapWriter` is the public interface; `MapWriterPrivate` does the work using `QXmlStreamWriter`.

**Key configuration fields on `MapWriterPrivate`:**

| Field | Default | Description |
|---|---|---|
| `mLayerDataFormat` | `Base64Zlib` | Tile data encoding |
| `mCompressionlevel` | `-1` | Compression level (`-1` = default) |
| `mDtdEnabled` | `false` | Write a DTD declaration |
| `mMinimize` | `false` | Suppress indentation/newlines |
| `mChunkSize` | `CHUNK_SIZE × CHUNK_SIZE` | Chunk dimensions for infinite maps |

[src/libtiled/mapwriter.cpp:75-81]()

**Writing sequence for a map:**

```mermaid
sequenceDiagram
    participant Caller
    participant MapWriterPrivate as "MapWriterPrivate"
    participant GidMapper

    Caller->>MapWriterPrivate: writeMap(map, device, path)
    MapWriterPrivate->>MapWriterPrivate: write <map> attributes
    loop "for each tileset"
        MapWriterPrivate->>MapWriterPrivate: writeTileset(w, tileset, firstGid)
        MapWriterPrivate->>GidMapper: insert(firstGid, tileset)
    end
    MapWriterPrivate->>MapWriterPrivate: writeLayers(layers)
    loop "for each layer"
        alt "TileLayer"
            MapWriterPrivate->>MapWriterPrivate: writeTileLayer()
            MapWriterPrivate->>MapWriterPrivate: writeTileLayerData()
            MapWriterPrivate->>GidMapper: cellToGid(cell) — per tile
        else "ObjectGroup"
            MapWriterPrivate->>MapWriterPrivate: writeObjectGroup()
        else "ImageLayer"
            MapWriterPrivate->>MapWriterPrivate: writeImageLayer()
        else "GroupLayer"
            MapWriterPrivate->>MapWriterPrivate: writeGroupLayer()
        end
    end
```

Sources: [src/libtiled/mapwriter.cpp:123-146](), [src/libtiled/mapwriter.cpp:196-287](), [src/libtiled/mapwriter.cpp:514-532]()

**External tilesets:** When `writeTileset()` is called and the tileset has a non-empty `fileName()`, it writes only `firstgid` and `source`, then returns immediately. The full tileset body is only written for embedded tilesets.

[src/libtiled/mapwriter.cpp:307-329]()

**Template instances:** `writeObject()` uses a `shouldWrite()` helper to skip writing properties that are unchanged from the template definition, keeping template instance output minimal.

[src/libtiled/mapwriter.cpp:714-717]()

---

### Tile Layer Data Encoding

Both `MapReaderPrivate` and `MapWriterPrivate` handle all encoding formats defined by `Map::LayerDataFormat`:

| Enum Value | `encoding` attr | `compression` attr | Description |
|---|---|---|---|
| `Map::XML` | _(none)_ | _(none)_ | One `<tile gid="..."/>` per cell |
| `Map::CSV` | `csv` | _(none)_ | Comma-separated GIDs as text |
| `Map::Base64` | `base64` | _(none)_ | Raw binary GIDs, base64-encoded |
| `Map::Base64Gzip` | `base64` | `gzip` | gzip-compressed, base64-encoded |
| `Map::Base64Zlib` | `base64` | `zlib` | zlib-compressed, base64-encoded |
| `Map::Base64Zstandard` | `base64` | `zstd` | zstandard-compressed, base64-encoded |

[src/libtiled/map.h:116-123](), [src/libtiled/mapreader.cpp:931-963](), [src/libtiled/mapwriter.cpp:541-633]()

For **infinite maps**, the layer data is split into `<chunk>` sub-elements, each with its own `x`, `y`, `width`, `height` attributes. `GidMapper::encodeLayerData()` and `decodeLayerData()` are called per-chunk.

[src/libtiled/mapwriter.cpp:565-584]()

---

## JSON/Variant Serialization

The JSON format uses a two-step process:

1. **Map ↔ `QVariant` tree** — performed by `MapToVariantConverter` / `VariantToMapConverter`
2. **`QVariant` tree ↔ JSON text** — performed by Qt's JSON facilities (not detailed here)

This intermediate `QVariant` representation mirrors the JSON structure exactly.

### MapToVariantConverter

Converts `Map`, `Tileset`, and `ObjectTemplate` instances to `QVariantMap`/`QVariantList` trees.

The `version` constructor parameter controls output compatibility:
- `version = 1`: JSON format from Tiled 1.1 and earlier (tile properties as a separate top-level object, `tiles` as a map keyed by string ID)
- `version = 2` (default): Simplified format from Tiled 1.2 onward (`tiles` as a list with an `id` field)

[src/libtiled/maptovariantconverter.h:48-50]()

**Key methods:**

| Method | Output type |
|---|---|
| `toVariant(map, dir)` | `QVariantMap` with keys: `type`, `version`, `orientation`, `layers`, `tilesets`, etc. |
| `toVariant(tileset, dir)` | `QVariantMap` with keys: `name`, `tilewidth`, `tileheight`, `tiles`, `wangsets`, etc. |
| `toVariant(objectTemplate, dir)` | `QVariantMap` with keys: `type`, `tileset`, `object` |
| `addTileLayerData(variant, layer, format, level, bounds)` | Adds `data` or `chunks` key to the layer variant |

[src/libtiled/maptovariantconverter.h:56-82]()

Properties are serialized by `addProperties()`, which calls `ExportContext::toExportValue()` to convert each `QVariant` property value to its export representation. For the version 1 format, `toVariant(properties)` and `propertyTypesToVariant(properties)` emit separate `tileproperties` and `tilepropertytypes` maps.

[src/libtiled/maptovariantconverter.cpp:365-394]()

---

### VariantToMapConverter

Converts a `QVariant` tree (produced by parsing JSON) back into `Map`, `Tileset`, and `ObjectTemplate` instances.

**Key methods:**

| Method | Returns |
|---|---|
| `toMap(variant, mapDir)` | `std::unique_ptr<Map>` |
| `toTileset(variant, directory)` | `SharedTileset` |
| `toObjectTemplate(variant, directory)` | `std::unique_ptr<ObjectTemplate>` |
| `toProperties(propertiesVariant, propertyTypesVariant)` | `Properties` |
| `errorString()` | `QString` |

[src/libtiled/varianttomapconverter.h:60-82]()

**Property reading** supports two JSON property formats:

- **Object format (v1.0):** `properties` is a `QVariantMap` of `name → value`; a parallel `propertytypes` map supplies type names.
- **Array format (v1.2+):** `properties` is a `QVariantList` where each entry is `{name, type, propertytype, value}`.

[src/libtiled/varianttomapconverter.cpp:164-195]()

**Backwards compatibility:** `toTileset()` reads both the old `tiles` object format (keyed by string IDs) and the new `tiles` list format. When the old format is detected, `tileset->resetTileOrder()` is called to ensure tiles are stored in the correct order.

[src/libtiled/varianttomapconverter.cpp:439-486]()

**Wang set backwards compatibility:** `toWangSet()` reads both the unified `colors` list (current) and the legacy `edgecolors`/`cornercolors` lists, remapping color indices accordingly.

[src/libtiled/varianttomapconverter.cpp:503-583]()

---

## Lua Plugin

The Lua plugin is a **write-only** format registered as `LuaMapFormat` and `LuaTilesetFormat`. It produces a Lua file containing a `return { ... }` table that mirrors the JSON structure.

**Class relationships:**

```mermaid
classDiagram
    class LuaPlugin {
        +initialize()
    }

    class LuaMapFormat {
        +write(map, fileName, options) bool
        +nameFilter() QString
        +shortName() QString
        -mError : QString
    }

    class LuaTilesetFormat {
        +write(tileset, fileName, options) bool
        +nameFilter() QString
        +shortName() QString
        -mError : QString
    }

    class LuaWriter {
        +writeMap(map)
        +writeTileset(tileset, firstGid, embedded)
        +writeWangSet(wangSet)
        +writeLayers(layers, format, compressionLevel, chunkSize)
        +writeTileLayer(tileLayer, format, compressionLevel, chunkSize)
        +writeTileLayerData(tileLayer, format, bounds, compressionLevel)
        +writeObjectGroup(objectGroup, key)
        +writeImageLayer(imageLayer)
        +writeGroupLayer(groupLayer, format, compressionLevel, chunkSize)
        +writeMapObject(mapObject)
        -mWriter : LuaTableWriter
        -mDir : QDir
        -mGidMapper : GidMapper
    }

    class LuaTableWriter {
        +writeStartTable()
        +writeEndTable()
        +writeKeyAndValue(key, value)
        +writeQuotedKeyAndValue(key, value)
        +writeStartReturnTable()
        +setSuppressNewlines(bool)
        +setMinimize(bool)
        -m_device : QIODevice
        -m_indent : int
    }

    LuaPlugin --> LuaMapFormat
    LuaPlugin --> LuaTilesetFormat
    LuaMapFormat --> LuaWriter
    LuaTilesetFormat --> LuaWriter
    LuaWriter --> LuaTableWriter
    LuaWriter --> GidMapper
```

Sources: [src/plugins/lua/luaplugin.cpp:107-201](), [src/plugins/lua/luatablewriter.h:32-99]()

`LuaTableWriter` is a low-level stateful writer for Lua tables. It tracks indentation depth, comma placement, and newline suppression. The `writeKeyAndValue()` family emits `key = value,` entries, while `writeStartTable()`/`writeEndTable()` manage nested `{ }` blocks.

[src/plugins/lua/luatablewriter.cpp:27-91]()

**Tile data encoding in Lua:** When the layer data format is `XML` or `CSV`, the Lua writer uses its own `"lua"` encoding label and emits tile GIDs as a plain Lua array table. For binary formats (`Base64`, `Base64Zlib`, etc.), it delegates to `GidMapper::encodeLayerData()` and writes the result as a base64 string.

[src/plugins/lua/luaplugin.cpp:613-641]()

---

## Editor Settings Persistence

Both XML and JSON serializers persist a small set of Tiled-specific editor settings inside an `editorsettings` element/key. These are not part of the public map format but are stored in the file to preserve user preferences across saves:

| Setting | XML element/attr | JSON key | Description |
|---|---|---|---|
| Chunk size | `<chunksize width height>` | `editorsettings.chunksize` | Infinite map chunk dimensions |
| Export target | `<export target>` | `editorsettings.export.target` | Last-used export file path |
| Export format | `<export format>` | `editorsettings.export.format` | Last-used export format name |

[src/libtiled/mapreader.cpp:340-370](), [src/libtiled/mapwriter.cpp:252-272](), [src/libtiled/maptovariantconverter.cpp:70-90](), [src/libtiled/varianttomapconverter.cpp:106]()

---

# Page: Internationalization

# Internationalization

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- translations/tiled_cs.ts
- translations/tiled_de.ts
- translations/tiled_en.ts
- translations/tiled_es.ts
- translations/tiled_fr.ts
- translations/tiled_he.ts
- translations/tiled_it.ts
- translations/tiled_ja.ts
- translations/tiled_nl.ts
- translations/tiled_pt.ts
- translations/tiled_ru.ts

</details>



Tiled supports multiple languages through its internationalization (i18n) system. This page documents how Tiled handles translations, the structure of translation files, and how to contribute new translations or improve existing ones.

## Overview of the Translation System

Tiled uses Qt's internationalization framework to provide a localized user interface. This allows the application to display text in the user's preferred language.

```mermaid
flowchart TD
    subgraph "Development Process"
        A["Source Code<br>with tr() calls"] -->|"lupdate tool"| B["Translation<br>Source Files (.ts)"]
        B -->|"Translators Edit"| C["Updated<br>Translation Files"]
        C -->|"lrelease tool"| D["Compiled<br>Translation Files (.qm)"]
    end
    subgraph "Runtime Process"
        E["User's System Locale"] -->|"Determines"| F["Selected Language"]
        F -->|"Load"| G["Appropriate .qm File"]
        G -->|"Install to"| H["QTranslator"]
        H -->|"Translates UI Text"| I["Localized Interface"]
    end
```

Sources: [translations/tiled_de.ts:1-2000](), [translations/translations.qbs:1-28]()

## Translation Files

All translation files are stored in the `translations/` directory with the naming convention `tiled_<language-code>.ts`, where `<language-code>` is a two-letter ISO language code (e.g., `de` for German).

### Currently Supported Languages

Tiled currently includes translations for the following languages:

| Language Code | Language Name |
|---------------|---------------|
| cs | Czech |
| de | German |
| en | English |
| es | Spanish |
| fr | French |
| he | Hebrew |
| it | Italian |
| ja | Japanese |
| nl | Dutch |
| pt | Portuguese |
| ru | Russian |

Some translations (Hindi, Latvian, Marathi) are disabled in the build because they're considered incomplete:

```
excludeFiles: [
    "tiled_hi.ts",
    "tiled_lv.ts",
    "tiled_mr.ts",
]
```

Sources: [translations/translations.qbs:1-28](), [.mailmap:1-22](), [AUTHORS:1-333]()

### Translation File Structure

Translation files are in XML format and follow the Qt Linguist Translation Source format. Each file contains:

1. Translation units organized by context (typically class names)
2. Original source strings in English
3. Corresponding translated strings
4. Location references to source files

Here's a simplified example from the German translation file:

```xml
<context>
    <name>AboutDialog</name>
    <message>
        <location filename="../src/tiled/aboutdialog.ui" line="+14"/>
        <source>About Tiled</source>
        <translation>Über Tiled</translation>
    </message>
</context>
```

Sources: [translations/tiled_de.ts:1-30](), [translations/tiled_fr.ts:1-30](), [translations/tiled_ru.ts:1-30]()

## How Translation Works in Code

### Marking Strings for Translation

In the Tiled source code, strings that need translation are marked using Qt's `tr()` function. For example:

```cpp
// In a class method
QString text = tr("About Tiled");

// Or in a UI file
<string>About Tiled</string>
```

The `tr()` function is a method of QObject that returns the translated version of the string if available, or the original string if no translation exists.

### Loading Translations at Runtime

```mermaid
sequenceDiagram
    participant "Application" as App
    participant "QTranslator" as Trans
    participant "QCoreApplication" as QApp
    participant "UI Components" as UI
    
    App->>Trans: "1. Create QTranslator"
    App->>Trans: "2. Load translation file based on locale"
    App->>QApp: "3. Install translator with installTranslator()"
    UI->>QApp: "4. Request translated text with tr()"
    QApp->>Trans: "5. Forward request to translator"
    Trans-->>UI: "6. Return translated text"
```

When Tiled starts, it:

1. Detects the user's system locale
2. Creates a `QTranslator` object
3. Loads the appropriate translation file
4. Installs the translator in the application

The application automatically uses the installed translator to translate all strings marked with `tr()`.

Sources: [translations/tiled_de.ts:1-145]()

## Contributing Translations

### Creating or Updating Translations

```mermaid
flowchart TD
    A["Choose a Language"] -->|"Language exists"| B["Download existing .ts file"]
    A -->|"New language"| C["Create new .ts file"]
    B --> D["Edit with Qt Linguist"]
    C --> D
    D --> E["Test translations"]
    E --> F["Submit changes"]
    F --> G["Translation included in next release"]
```

To contribute translations:

1. **Use Qt Linguist** - Qt Linguist is a specialized tool for editing translation files
2. **Follow Existing Patterns** - Maintain consistency with existing translations
3. **Preserve Placeholders** - Keep any `%1`, `%2`, etc. placeholders in the same order
4. **Respect Context** - Pay attention to the context where the string appears

Sources: [translations/tiled_de.ts:1-500](), [translations/tiled_fr.ts:1-500]()

### Translation Build Process

The translation files are built using the following process:

1. Translation source files (`.ts`) are created/updated using the `lupdate` tool
2. Translators edit these files using Qt Linguist
3. The translation files are compiled into binary `.qm` files using the `lrelease` tool
4. These `.qm` files are included in the Tiled distribution

The build configuration for translations is controlled by `translations.qbs`.

Sources: [translations/translations.qbs:1-28]()

## Special Considerations

### Right-to-Left Languages

For languages like Hebrew that use right-to-left (RTL) text, Qt provides built-in support for proper text direction. This includes:

- Automatic text direction based on language
- Mirroring of UI elements
- Proper handling of bidirectional text

### Handling Placeholders and Variables

When translating strings with placeholders like `%1`, `%2`, etc., it's important to keep these placeholders in the correct order or adjust the code accordingly. These placeholders are replaced at runtime with dynamic content.

Example:
```
<source>Failed to load project '%1'.</source>
<translation>Échec de chargement du projet '%1'.</translation>
```

Sources: [translations/tiled_fr.ts:60-65](), [translations/tiled_he.ts:60-65]()

## Localized Resources

In addition to text translations, Tiled may also use localized resources such as:

- Icons and graphics with text
- Documentation and help files
- Example files and templates

These resources may need separate localization processes outside the Qt translation system.

## Conclusion

Tiled's internationalization system makes the application accessible to users worldwide. By leveraging Qt's translation framework, Tiled provides a solid foundation for localization with minimal custom code. Contributing translations is a valuable way to improve Tiled's accessibility for users speaking different languages.

---

# Page: Build and Distribution

# Build and Distribution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/codeql-analysis.yml
- .github/workflows/docs.yml
- .github/workflows/macos-latest.yml
- .github/workflows/packages.yml
- .github/workflows/ubuntu.yml
- .mailmap
- .travis.yml
- AUTHORS
- README.md
- appveyor.yml
- dist/distribute.qbs
- dist/linux/push-to-itch.sh
- dist/macos/push-to-itch.sh
- dist/win/Custom_InstallDir.wxs
- dist/win/Custom_InstallDirDlg.wxs
- dist/win/installer.qbs
- dist/win/installer.wxs
- qbs/imports/TiledPlugin.qbs
- qbs/imports/TiledQtGuiApplication.qbs
- qbs/imports/TiledTest.qbs
- snap/snapcraft.yaml
- src/karchive/karchive.qbs
- src/libtiled/compression.cpp
- src/libtiled/compression.h
- src/libtiled/libtiled.qbs
- src/libtiledquick/libtiledquick.qbs
- src/plugins/rpmap/rpmap.qbs
- src/qtsingleapplication/qtsingleapplication.qbs
- src/tiledquick/tiledquick.qbs
- src/tiledquickplugin/tiledquickplugin.qbs
- translations/translations.qbs

</details>



This document provides an overview of Tiled's build system and distribution methods across supported platforms. It covers how to build Tiled from source, the CI infrastructure used for automated builds, and how releases are packaged and distributed.

## Build System Overview

Tiled uses the Qbs build system (replacing the previously supported qmake) to build the application across all supported platforms: Windows, macOS, and Linux. The project also maintains several CI pipelines for automated building and packaging.

```mermaid
flowchart TD
    subgraph "Source Code"
        Source["Tiled Source Code"]
    end

    subgraph "Build System"
        Qbs["Qbs Build System"]
    end

    subgraph "CI Pipelines"
        GH["GitHub Actions"]
        AV["AppVeyor"]
    end

    subgraph "Package Formats"
        Windows["Windows (.msi, .zip)"]
        macOS["macOS (.zip, .app)"]
        Linux["Linux (AppImage, snap)"]
    end

    Source --> Qbs
    Qbs --> GH
    Qbs --> AV
    GH --> Windows
    GH --> macOS
    GH --> Linux
    AV --> Windows
```

Sources: [tiled.qbs](), [.github/workflows/packages.yml](), [appveyor.yml]()

## Build Configuration

The main project is configured in `tiled.qbs`, which defines build options and references to subprojects.

### Key Build Properties

| Property | Description | Default |
|----------|-------------|---------|
| `version` | Tiled version | Environment variable or "1.11.2" |
| `snapshot` | Whether this is a snapshot build | Environment variable |
| `release` | Whether this is a release build | Environment variable |
| `libDir` | Library directory | "lib" |
| `windowsInstaller` | Build Windows installer | false |
| `staticZstd` | Use static Zstd library | false |
| `sentry` | Enable Sentry crash reporting | false |
| `dbus` | Enable D-Bus integration | true |

Sources: [tiled.qbs:9-22]()

### Project Structure

The Qbs project includes multiple subprojects for components like:

- Core libraries (libtiled, libtiledquick)
- Main application (tiledapp)
- Plugins (src/plugins)
- Command-line tools (tmxrasterizer, tmxviewer)
- Tests

Sources: [tiled.qbs:23-46]()

## CI and Build Automation

Tiled uses multiple CI systems for building and distributing packages.

```mermaid
flowchart TB
    subgraph "CI Trigger"
        Push["Git Push/Tag"]
    end

    subgraph "GitHub Actions"
        Versioning["Determine Version"]
        LinuxBuild["Linux Build"]
        macOSBuild["macOS Build"]
        WindowsBuild["Windows Build"]
        SnapBuild["Snap Build"]
        GitHubRelease["GitHub Release"]
        SentryRelease["Sentry Release"]
    end

    subgraph "AppVeyor"
        AVBuild["Windows Build"]
        SignPath["SignPath Signing"]
        FTP["FTP Upload"]
    end

    Push --> Versioning
    Versioning --> LinuxBuild
    Versioning --> macOSBuild
    Versioning --> WindowsBuild
    Versioning --> SnapBuild
    
    LinuxBuild --> GitHubRelease
    macOSBuild --> GitHubRelease
    WindowsBuild --> GitHubRelease
    
    Versioning --> SentryRelease
    
    Push --> AVBuild
    AVBuild --> SignPath
    SignPath --> FTP
```

Sources: [.github/workflows/packages.yml](), [appveyor.yml]()

### GitHub Actions

GitHub Actions is the primary CI system used for building packages for all platforms. The workflow is defined in [.github/workflows/packages.yml](). The workflow performs the following steps:

1. **Version Determination**: Tag-based (`v1.x.y` → `1.x.y`) or date-based (`YYYY.MM.DD`) for snapshots
2. **Build for Multiple Platforms**:
   - Windows: Qt 5.15.2 32-bit MinGW (`Windows-7-8_x86`) and Qt 6.10.1 64-bit MinGW (`Windows-10+_x86_64`)
   - Linux: AppImage using Qt 6.10.1, x86_64
   - macOS: Qt 5.15.2 x86_64 (`10.13-10.15`) and Qt 6.10.1 universal x86_64+arm64 (`11+`)
   - Linux Snap package
3. **Upload to GitHub Releases**: For tagged releases, creates a draft release with all artifacts
4. **Create Sentry Release**: For crash reporting integration

Sources: [.github/workflows/packages.yml:26-499]()

### AppVeyor

AppVeyor is used as an alternative CI system primarily for Windows builds. It supports:

1. Multiple Qt versions (5.15, 6.8)
2. Multiple compilers (MinGW, MSVC)
3. Digital signing via SignPath
4. FTP upload for snapshots

Sources: [appveyor.yml:1-125]()

## Platform-Specific Build Details

### Windows Builds

Tiled on Windows is built using both MinGW and MSVC compilers, with MSI installers created using the WiX Toolset.

#### Windows Installer Creation

The WiX-based installer:
- Packages Tiled application, libraries, and resources
- Includes Qt DLLs and plugins
- Configures file associations
- Creates Start Menu and optional Desktop shortcuts
- Installs examples and documentation

Sources: [dist/win/installer.wxs](), [dist/win/installer.qbs]()

### macOS Builds

The macOS build uses a matrix with two configurations:

| Suffix | Qt version | Architectures | Notes |
|--------|------------|---------------|-------|
| `10.13-10.15` | 5.15.2 | x86_64 | Intel only |
| `11+` | 6.10.1 | x86_64, arm64 | Universal binary; `qtimageformats` included |

Build process for each configuration:

1. Builds Zstandard as a static library with universal arch flags (`-arch arm64 -arch x86_64`)
2. Builds Tiled with Qbs using `qbs.architectures` for multi-arch targeting
3. Packages into a `.app` bundle with `macdeployqt`
4. Runs `dist/macos/fixup-install-names.rb` to correct library install names
5. If `SIGNING_ENABLED`: codesigns with `--options runtime`, notarizes via `xcrun notarytool`, staples ticket
6. Archives with `ditto -c -k --sequesterRsrc --keepParent`

Sources: [.github/workflows/packages.yml:201-324]()

### Linux Builds

Linux packages are created in two formats:

#### AppImage

1. Builds Tiled with Qbs using Qt 6.10.1 on Ubuntu 22.04
2. Uploads debug symbols and sources to Sentry (on `push` events)
3. Uses `linuxdeploy` and `linuxdeploy-plugin-qt` to bundle Qt dependencies
4. Produces a single `Tiled-VERSION_Linux_x86_64.AppImage` artifact

Sources: [.github/workflows/packages.yml:47-160]()

#### Snap Package

1. Uses the snapcraft system
2. Packages with desktop integration and confined permissions
3. Distributed through the Snap Store in beta/candidate channels

```mermaid
flowchart LR
    subgraph "Snap Package Structure"
        Tiled["Tiled (Plugin: make)"]
        QAseprite["QAseprite (Plugin: cmake)"]
        DesktopQt5["Desktop Qt5 (Plugin: make)"]
    end
    
    Tiled -->|depends on| DesktopQt5
    QAseprite -->|depends on| DesktopQt5
```

Sources: [snap/snapcraft.yaml](), [.github/workflows/packages.yml:176-214]()

## Versioning and Release Process

### Version Numbering

- **Release versions**: Extracted from git tag (e.g., `v1.11.2` → `1.11.2`)
- **Snapshot versions**: Uses date format (`YYYY.MM.DD`)
- **Windows MSI versions**: Uses `1.4.x` format for compatibility

Sources: [.github/workflows/packages.yml:34-39](), [appveyor.yml:45-49]()

### Release Workflow

1. Create a release tag starting with 'v' (e.g., `v1.11.2`)
2. GitHub Actions builds all packages
3. Artifacts are uploaded to GitHub release page as draft
4. Snap package is published to the candidate channel
5. Sentry release is created for error tracking
6. After review, the GitHub release is published

For snapshots:
1. Push to the snapshot branch
2. CI systems build the packages
3. AppVeyor uploads Windows installers via FTP
4. Snap package is published to the beta channel

Sources: [.github/workflows/packages.yml:451-499](), [appveyor.yml:88-124]()

## Dependencies and Requirements

Tiled has several external dependencies that are needed for building:

| Dependency | Use | Version (CI) |
|------------|-----|---------|
| Qt | UI framework | 5.15.2 or 6.10.1 |
| Qbs | Build system | 3.1.1 (GitHub Actions), 2.4.1 (AppVeyor) |
| CMake | Used to build Sentry and qaseprite | 3.31 |
| Zstandard | Tile data compression | Built from source (`facebook/zstd@release`) |
| Sentry Native | Crash reporting | 0.12.8 |
| qaseprite | Aseprite image format plugin | 1.0.3 |
| Python 3 | For Python plugin | 3.x dev headers |
| OpenSSL | Network encryption (Qt < 6.2 only) | 1.1.1 |
| WiX Toolset | Windows MSI installer | 3.x |

Sources: [.github/workflows/packages.yml:21-28](), [appveyor.yml:11-26]()

## Building Locally

To build Tiled locally:

1. Install Qt and Qbs
2. Clone the repository
3. Run Qbs build:
   ```
   qbs setup-toolchains --detect
   qbs config defaultProfile <your-profile>
   qbs build config:release
   ```

For specific platform instructions or additional build options, please refer to the README file included with the source code.

Sources: [.github/workflows/packages.yml:101-116](), [appveyor.yml:65-67]()

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- NEWS.md
- docs/conf.py
- org.mapeditor.Tiled.appdata.xml
- qbs/imports/TiledPlugin.qbs
- qbs/imports/TiledQtGuiApplication.qbs
- qbs/imports/TiledTest.qbs
- src/karchive/karchive.qbs
- src/libtiled/compression.cpp
- src/libtiled/compression.h
- src/libtiled/libtiled.qbs
- src/libtiledquick/libtiledquick.qbs
- src/plugins/rpmap/rpmap.qbs
- src/qtsingleapplication/qtsingleapplication.qbs
- src/tiledquick/tiledquick.qbs
- src/tiledquickplugin/tiledquickplugin.qbs
- tiled.qbs

</details>



This document details the build system of Tiled, explaining how the codebase is built, packaged, and distributed across different platforms. The build system includes configuration files, continuous integration pipelines, and packaging scripts that transform source code into distributable applications.

## Overview

Tiled uses multiple build systems and tools to create packages for various platforms:

```mermaid
graph TD
    SourceCode["Source Code Repository"] --> Qbs["Qbs Build System"]
    SourceCode --> GithubActions["GitHub Actions"]
    SourceCode --> AppVeyor["AppVeyor"]
    SourceCode --> SnapBuild["Snap Build"]
    
    Qbs --> MsiInstaller["Windows MSI Installer (WiX)"]
    Qbs --> AppBundle["macOS App Bundle"]
    
    GithubActions --> LinuxAppImage["Linux AppImage"]
    GithubActions --> MacOSBundle["macOS Bundle"]
    GithubActions --> WindowsMSI["Windows MSI"]
    
    AppVeyor --> WindowsMSI
    
    SnapBuild --> SnapPackage["Linux Snap Package"]
    
    LinuxAppImage --> Distribution["Distribution Channels"]
    MacOSBundle --> Distribution
    WindowsMSI --> Distribution
    SnapPackage --> Distribution
    
    Distribution --> GitHubReleases["GitHub Releases"]
    Distribution --> ItchIO["itch.io"]
```

Sources: [.github/workflows/packages.yml](), [appveyor.yml](), [snap/snapcraft.yaml](), [tiled.qbs]()

## Qbs Build System

Qbs (Qt Build Suite) is the primary build system used for Tiled development. It's designed to be flexible and efficient for Qt-based projects.

### Project Structure

The main Qbs project file is `tiled.qbs` in the root directory, which defines the build configuration and references other project files:

```mermaid
graph TD
    TiledQbs["tiled.qbs"] --> CoreLibs["Core Libraries"]
    TiledQbs --> Apps["Applications"]
    TiledQbs --> Tests["tests"]
    TiledQbs --> Docs["docs"]
    TiledQbs --> Distribution["dist/*.qbs"]
    
    subgraph "Core Libraries"
        CoreLibs --> LibTiled["src/libtiled"]
        CoreLibs --> KArchive["src/karchive"]
        CoreLibs --> QtSingleApp["src/qtsingleapplication"]
        CoreLibs --> LibTiledQuick["src/libtiledquick"]
    end

    subgraph "Applications"
        Apps --> EditorLib["src/tiled/libtilededitor.qbs"]
        Apps --> TiledApp["src/tiledapp"]
        Apps --> TmxViewer["src/tmxviewer"]
        Apps --> TmxRasterizer["src/tmxrasterizer"]
        Apps --> TerrainGenerator["src/terraingenerator"]
        Apps --> TiledQuick["src/tiledquick"]
        Apps --> Plugins["src/plugins"]
    end

    subgraph "Distribution"
        Distribution --> Archive["dist/archive.qbs"]
        Distribution --> Distribute["dist/distribute.qbs"]
        Distribution --> Installer["dist/win/installer.qbs"]
    end
```

Sources: [tiled.qbs:23-41]()

### Build Configuration Properties

The build process is controlled through properties defined in `tiled.qbs`:

| Property | Description |
|----------|-------------|
| `version` | Tiled version, from `TILED_VERSION` environment variable or default |
| `snapshot` | Flag indicating if this is a snapshot build |
| `release` | Flag indicating if this is a release build |
| `libDir` | Directory for libraries (default: "lib") |
| `installHeaders` | Whether to install header files (default: false) |
| `useRPaths` | Whether to use RPaths (default: true) |
| `windowsInstaller` | Whether to build the Windows installer (default: false) |
| `staticZstd` | Whether to statically link Zstd library (default: false) |
| `sentry` | Whether to include Sentry crash reporting (default: false) |
| `dbus` | Whether to include D-Bus support (default: true) |

Sources: [tiled.qbs:9-22]()

### Building Tiled with Qbs

The basic Qbs build command used across all CI systems:

```bash
qbs build config:release \
    [projects.Tiled.version:<version>] \
    [projects.Tiled.staticZstd:true] \
    [projects.Tiled.sentry:true] \
    [qbs.installPrefix:<prefix>]
```

Sources: [.github/workflows/packages.yml:143](), [appveyor.yml:67](), [snap/snapcraft.yaml:51]()

## CI/CD Pipelines

### GitHub Actions

GitHub Actions is the primary CI/CD pipeline, defined in `.github/workflows/packages.yml`. It builds packages for all supported platforms.

```mermaid
flowchart TD
    Trigger["Trigger (push/PR)"] --> VersionJob["version job:\nDetermine Tiled version"]
    
    VersionJob --> LinuxJob["linux job:\nBuild Linux AppImage"]
    VersionJob --> SnapJob["snap job:\nBuild Snap package"]
    VersionJob --> MacOSJob["macos job:\nBuild macOS App Bundle"]
    VersionJob --> WindowsJob["windows job:\nBuild Windows MSI"]
    
    LinuxJob --> GitHubRelease["github job:\nUpload to GitHub releases"]
    SnapJob --> SnapStore["Upload to Snap Store"]
    MacOSJob --> GitHubRelease
    WindowsJob --> GitHubRelease
    
    LinuxJob --> SentryRelease["sentry job:\nCreate Sentry release"]
    MacOSJob --> SentryRelease
    WindowsJob --> SentryRelease
```

The workflow builds:
- Linux AppImages (Qt 5 and Qt 6)
- Snap package
- macOS App Bundles (for 10.13-10.15 and 11+)
- Windows MSI installers (32-bit and 64-bit)

Sources: [.github/workflows/packages.yml:25-499]()

### AppVeyor

AppVeyor is used for Windows builds with different Qt versions and compiler configurations.

```yaml
environment:
  matrix:
    - QTDIR: C:\Qt\6.8\msvc2022_64      # 64-bit with MSVC
    - QTDIR: C:\Qt\6.8\mingw_64         # 64-bit with MinGW
    - QTDIR: C:\Qt\5.15\mingw81_32      # 32-bit with MinGW
```

Sources: [appveyor.yml:13-35]()

## Package Creation

### Windows Installer (WiX)

Windows installer creation uses the WiX Toolset through `dist/win/installer.qbs` and `dist/win/installer.wxs`:

```mermaid
flowchart LR
    QbsBuild["qbs build"] --> WindowsInstallerPackage["WindowsInstallerPackage\n(dist/win/installer.qbs)"]
    WindowsInstallerPackage --> WiXConfig["WiX Configuration\n(dist/win/installer.wxs)"]
    WindowsInstallerPackage --> CustomInstallDir["Custom_InstallDir.wxs"]
    WindowsInstallerPackage --> CustomInstallDirDlg["Custom_InstallDirDlg.wxs"]
    WiXConfig --> MSIFile["Tiled-*.msi"]
```

The installer includes:
- Tiled executables and libraries
- Qt libraries and plugins
- Translations
- Example projects
- Documentation

Sources: [dist/win/installer.qbs:1-119](), [dist/win/installer.wxs:1-487](), [dist/win/Custom_InstallDir.wxs](), [dist/win/Custom_InstallDirDlg.wxs]()

### Linux AppImage

Linux AppImages are created using `linuxdeploy` and the Qt plugin for linuxdeploy:

```bash
linuxdeploy-x86_64.AppImage --appdir AppDir --custom-apprun=dist/linux/AppRun --plugin qt
linuxdeploy-x86_64.AppImage --appdir AppDir --output appimage
```

The AppImage includes all necessary libraries, plugins, and resources to run Tiled on most Linux distributions.

Sources: [.github/workflows/packages.yml:154-168]()

### macOS App Bundle

The macOS App Bundle is created through Qbs and then packaged with `macdeployqt`:

```bash
qbs install --install-root install config:release qbs.architectures:<arches> qbs.installPrefix:""
macdeployqt install/Tiled.app -verbose=2
```

For release builds, the app is also signed and notarized:

```bash
codesign --deep --force --verify --verbose --sign Lindeijer --options runtime install/Tiled.app
xcrun notarytool submit --apple-id $NOTARIZATION_USERNAME --wait Tiled_for_notarization.zip
xcrun stapler staple install/Tiled.app
```

Sources: [.github/workflows/packages.yml:287-326]()

### Snap Package

The Snap package is built using Snapcraft:

```yaml
parts:
  tiled:
    plugin: make
    override-build: |
      qbs setup-toolchains --detect
      qbs build --jobs "${CRAFT_PARALLEL_BUILD_COUNT}" config:release qbs.installPrefix:"/usr" projects.Tiled.version:$(craftctl get version) projects.Tiled.useRPaths:false
      qbs install --install-root "${CRAFT_PART_INSTALL}" config:release
    source: .
```

Sources: [snap/snapcraft.yaml:43-73]()

## Distribution Channels

### GitHub Releases

For tagged versions, Tiled packages are uploaded to GitHub Releases:

```mermaid
flowchart TD
    BuildJobs["Build Jobs"] --> ReleaseJob["github job:\nUpload to GitHub releases"]
    ReleaseJob --> DraftRelease["Create Draft GitHub Release"]
    DraftRelease --> UploadAssets["Upload Build Artifacts"]
```

Sources: [.github/workflows/packages.yml:451-478]()

### itch.io

Linux AppImages and macOS bundles are also uploaded to itch.io using Butler:

```bash
./butler push --userversion=$TILED_VERSION Tiled thorbjorn/tiled:linux-64bit-snapshot
```

Sources: [dist/linux/push-to-itch.sh:1-6](), [dist/macos/push-to-itch.sh:1-8]()

### Sentry Integration

Tiled includes Sentry for crash reporting in release builds:

```yaml
- name: Create Sentry release
  uses: getsentry/action-release@v3
  env:
    SENTRY_AUTH_TOKEN: ${{ secrets.SENTRY_AUTH_TOKEN }}
  with:
    environment: releases
    release: tiled@${{ needs.version.outputs.version }}
```

Sources: [.github/workflows/packages.yml:479-499]()

## Version Management

Tiled version handling is managed consistently across build systems:

```mermaid
flowchart TD
    GitTag["Git Tag (v1.2.3)"] --> ReleaseVersion["Release Version: 1.2.3"]
    GitBranch["Git Branch"] --> SnapshotVersion["Snapshot Version: YYYY.MM.DD"]
    
    ReleaseVersion --> BuildSystems["Build Systems"]
    SnapshotVersion --> BuildSystems
    
    BuildSystems --> QbsProperty["Qbs: projects.Tiled.version"]
    BuildSystems --> AboutDialog["AboutDialog text"]
    BuildSystems --> AppData["AppData XML"]
```

Versions are passed as either environment variables or build parameters to all build systems:
- `TILED_VERSION`: The version number
- `TILED_RELEASE`: Set for tagged releases
- `TILED_SNAPSHOT`: Set for snapshot builds

Sources: [tiled.qbs:9-11](), [.github/workflows/packages.yml:17-22](), [appveyor.yml:46-49](), [src/tiled/aboutdialog.cpp:49-54]()

---

# Page: CI/CD and Release Workflows

# CI/CD and Release Workflows

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/codeql-analysis.yml
- .github/workflows/docs.yml
- .github/workflows/macos-latest.yml
- .github/workflows/packages.yml
- .github/workflows/ubuntu.yml
- .travis.yml
- README.md
- appveyor.yml
- dist/linux/push-to-itch.sh
- dist/macos/push-to-itch.sh
- snap/snapcraft.yaml

</details>



This page documents the continuous integration, packaging, and release pipelines used to build, test, sign, and distribute Tiled across Linux, macOS, and Windows. It covers the GitHub Actions workflows, AppVeyor CI configuration, and the legacy Travis CI setup.

For information about the QBS build system and how compilation is configured per-platform, see [Build System](#10.1). For the Windows installer structure and bundled file contents, see [Windows Installer and Packaging](#10.3).

---

## CI System Overview

Tiled uses three CI systems simultaneously, each with a distinct role:

| System | Config File | Primary Role |
|---|---|---|
| GitHub Actions | `.github/workflows/packages.yml` | Cross-platform package builds and release publication |
| GitHub Actions | `.github/workflows/ubuntu.yml` | Quick compile check on Ubuntu |
| GitHub Actions | `.github/workflows/macos-latest.yml` | Quick compile check on macOS (Homebrew) |
| GitHub Actions | `.github/workflows/codeql-analysis.yml` | Static security analysis (C++) |
| GitHub Actions | `.github/workflows/docs.yml` | Manual documentation build check |
| AppVeyor | `appveyor.yml` | Windows MSVC/MinGW builds, SignPath code signing |
| Travis CI | `.travis.yml` | Legacy; Linux and macOS compile verification |

Sources: [.github/workflows/packages.yml:1-30](), [appveyor.yml:1-10](), [.travis.yml:1-20]()

---

## GitHub Actions: `packages.yml`

The primary release pipeline. It runs on every push to `master`, every tag push, and on pull requests (excluding documentation-only changes).

### Trigger Conditions

[.github/workflows/packages.yml:3-19]()

```
push:
  branches: [master]
  tags: ['*']
  paths-ignore: ['docs/**', '**.md', 'appveyor.yml', '.travis.yml']
pull_request:
  paths-ignore: [same exclusions]
```

### Global Environment Variables

| Variable | Value / Source | Purpose |
|---|---|---|
| `QBS_VERSION` | `3.1.1` | Pins the QBS build tool version |
| `CMAKE_VERSION` | `3.31` | Pins CMake for dependency builds |
| `SENTRY_VERSION` | `0.12.8` | Pins `sentry-native` SDK version |
| `SENTRY_ORG` | `mapeditor` | Sentry organization slug |
| `SENTRY_PROJECT` | `tiled` | Sentry project slug |
| `TILED_RELEASE` | `true` if tag starts with `v` | Controls release vs. snapshot logic |
| `TILED_SNAPSHOT` | negation of `TILED_RELEASE` | Marks snapshot builds |
| `SIGNING_ENABLED` | from `secrets.SIGNING_ENABLED` | Gates macOS signing steps |

Sources: [.github/workflows/packages.yml:21-30]()

### Job Dependency Graph

**Workflow: packages.yml — Job Dependencies**

```mermaid
graph TD
  version["version\n(Determine version string)"]
  linux["linux\n(AppImage, ubuntu-22.04)"]
  snap["snap\n(snapcraft, ubuntu-latest)"]
  macos["macos\n(matrix: Qt5 + Qt6)"]
  windows["windows\n(matrix: 32-bit + 64-bit)"]
  github["github\n(Upload to GitHub Releases)"]
  sentry["sentry\n(Create Sentry release)"]

  version --> linux
  version --> snap
  version --> macos
  version --> windows
  linux --> github
  macos --> github
  windows --> github
  linux --> sentry
  macos --> sentry
  windows --> sentry
```

Sources: [.github/workflows/packages.yml:31-487]()

---

### Job: `version`

Runs on `ubuntu-latest`. Outputs `version` and `release` for use by all downstream jobs.

**Version determination logic:**

- If `TILED_RELEASE == 'true'` (tag `refs/tags/v*`): strip the leading `v` from the tag name.
- Otherwise: format the current date as `YYYY.MM.DD`.

Sources: [.github/workflows/packages.yml:32-46]()

---

### Job: `linux` (AppImage)

Runs on `ubuntu-22.04`. Produces `Tiled-<version>_Linux_x86_64.AppImage`.

**Step sequence:**

**AppImage Build — linux job steps**

```mermaid
flowchart TD
  A["actions/checkout@v6\n(repo + qaseprite submodule)"]
  B["apt install\n(libcurl, libfreetype, libfuse2, etc.)"]
  C["jurplel/install-qt-action@v4\n(Qt 6.10.1, linux_gcc_64, qtimageformats)"]
  D["hendrikmuhs/ccache-action@v1\n(max 250MB)"]
  E["jwlawson/actions-setup-cmake@v2\n(CMake 3.31)"]
  F["qbs setup-toolchains --detect\nqbs config defaultProfile x86_64-linux-gnu-gcc-11"]
  G["Build sentry-native\n(cmake, breakpad backend, install to /usr)"]
  H["Install qaseprite plugin\n(cmake, shared system libs)"]
  I["qbs install --install-root AppDir\n(config:release, sentry:true, separateDebugInformation:true)"]
  J["sentry-cli debug-files upload\n(on push to mapeditor/tiled only)"]
  K["linuxdeploy + linuxdeploy-plugin-qt\n(produces .AppImage)"]
  L["actions/upload-artifact@v6"]

  A --> B --> C --> D --> E --> F --> G --> H --> I --> J --> K --> L
```

**Key build flags:**

- `projects.Tiled.sentry:true` — enables the Sentry crash reporting integration
- `qbs.debugInformation:true` and `modules.cpp.separateDebugInformation:true` — produces `.debug` files for symbol upload
- `modules.cpp.compilerWrapper:ccache` — activates compiler caching
- `--exclude-library "*libpython3*"` — prevents Python runtime from being bundled into the AppImage

Sources: [.github/workflows/packages.yml:47-161]()

---

### Job: `snap`

Runs on `ubuntu-latest`. Uses `snapcore/action-build@v1` to build from `snap/snapcraft.yaml`.

The snap is published to the Snap Store automatically when pushing to `mapeditor/tiled`:

| Condition | Channel |
|---|---|
| Tag push (`TILED_RELEASE == true`) | `candidate` |
| Non-tag push | `beta` |

The `snap/snapcraft.yaml` defines three additional exposed commands alongside `tiled`: `tmxviewer`, `tmxrasterizer`, and `terraingenerator`.

Sources: [.github/workflows/packages.yml:162-199](), [snap/snapcraft.yaml:1-73]()

---

### Job: `macos`

Runs on `macos-latest` with a build matrix producing two separate app bundles:

| Matrix | Qt Version | Target OS | Architectures |
|---|---|---|---|
| `10.13-10.15` | 5.15.2 | macOS 10.13–10.15 | `x86_64` |
| `11+` | 6.10.1 | macOS 11+ | `x86_64,arm64` (universal) |

**macOS Build — macos job steps**

```mermaid
flowchart TD
  A["actions/checkout@v6\n(repo + qaseprite)"]
  B["jurplel/install-qt-action@v4\n(per-matrix Qt version, clang_64)"]
  C["jwlawson/actions-setup-cmake@v2"]
  D["brew install qbs\nqbs setup-toolchains --detect\nqbs setup-qt --detect"]
  E["Build zstd\n(git clone facebook/zstd, make libzstd.a, CFLAGS for universal)"]
  F["Install qaseprite\n(cmake, CMAKE_OSX_ARCHITECTURES per matrix)"]
  G["qbs install --install-root install\n(projects.Tiled.staticZstd:true, products.python.condition:false)"]
  H["macdeployqt install/Tiled.app\ndist/macos/fixup-install-names.rb"]
  I{"SIGNING_ENABLED == true"}
  J["timheuer/base64-to-file\n(decode secrets.MACOS_CERTIFICATE to certificate.p12)"]
  K["security import certificate.p12\n(create temp keychain)"]
  L["codesign --deep --force\nxcrun notarytool submit\nxcrun stapler staple"]
  M["ditto -c -k\n(create .zip archive)"]
  N["actions/upload-artifact@v6"]

  A --> B --> C --> D --> E --> F --> G --> H --> I
  I -- yes --> J --> K --> L --> M --> N
  I -- no --> M --> N
```

**Notable flags:**

- `products.python.condition:false` — disables the Python plugin on macOS builds
- `projects.Tiled.staticZstd:true` — statically links Zstandard (no system library assumed)
- Signing uses Apple Developer ID `Lindeijer` with hardened runtime (`--options runtime`) and `src/tiledapp/app.entitlements`

Sources: [.github/workflows/packages.yml:201-324]()

---

### Job: `windows`

Runs on `windows-latest` with a build matrix for two configurations:

| Matrix | Qt Version | Arch | Toolchain | Artifact Suffix |
|---|---|---|---|---|
| `Windows-7-8_x86` | 5.15.2 | 32-bit | MinGW 8.1 | `Windows-7-8_x86` |
| `Windows-10+_x86_64` | 6.10.1 | 64-bit | MinGW 13.1 | `Windows-10+_x86_64` |

**Windows Build — windows job steps**

```mermaid
flowchart TD
  A["actions/checkout@v6\n(repo + qaseprite)"]
  B["jurplel/install-qt-action@v4\n(Qt + MinGW toolchain)"]
  C["jwlawson/actions-setup-cmake@v2"]
  D["choco install qbs --version QBS_VERSION"]
  E["qbs setup-toolchains (mingw gcc)\nqbs setup-qt (qmake)\nqbs config defaultProfile qt"]
  F["Build zstd\n(git clone, mingw32-make libzstd.a)"]
  G["Install qaseprite\n(cmake MinGW Makefiles + laf patch)"]
  H["qbs build config:release\nprojects.Tiled.windowsInstaller:true\nprojects.Tiled.staticZstd:true\nTILED_MSI_VERSION=1.4.GITHUB_RUN_NUMBER"]
  I["mv release/installer*/Tiled-*.msi\nactions/upload-artifact (.msi)"]
  J["actions/upload-artifact\n(release/install-root/* as .zip)"]

  A --> B --> C --> D --> E --> F --> G --> H --> I
  H --> J
```

The MSI build is driven by `projects.Tiled.windowsInstaller:true`, which invokes the WiX toolchain during the QBS install step. See [Windows Installer and Packaging](#10.3) for details on the installer structure.

Sources: [.github/workflows/packages.yml:326-438]()

---

### Job: `github` (Release Publication)

Runs only when:
- Repository is `mapeditor/tiled`
- Event is `push`
- `needs.version.outputs.release == 'true'` (i.e., a `v*` tag was pushed)

Downloads all artifacts and creates a **draft** GitHub Release named `Tiled <version>` containing:

- `Tiled-<version>_Windows-10+_x86_64.msi`
- `Tiled-<version>_Windows-7-8_x86.msi`
- `Tiled-<version>_Linux_x86_64.AppImage`
- `Tiled-<version>_macOS-10.13-10.15.zip`
- `Tiled-<version>_macOS-11+.zip`

Uses `softprops/action-gh-release@v2` with `draft: true`, requiring a manual promotion step before the release becomes public.

Sources: [.github/workflows/packages.yml:440-466]()

---

### Job: `sentry`

Runs under the same conditions as `github`. Uses `getsentry/action-release@v3` to register a new release in the Sentry project `mapeditor/tiled` under the name `tiled@<version>`, tagged for the `releases` environment.

The Linux build job also uploads debug symbols and source files to Sentry separately via `sentry-cli debug-files upload`.

Sources: [.github/workflows/packages.yml:467-487](), [.github/workflows/packages.yml:134-142]()

---

## GitHub Actions: Compile-Check Workflows

These workflows provide fast feedback on pull requests and pushes without producing distribution packages.

### `ubuntu.yml`

[.github/workflows/ubuntu.yml:1-48]()

- Runs on `ubuntu-24.04`
- Installs Qt 5 packages from apt (`qtbase5-dev`, `libqt5svg5`, `qttools5-dev-tools`, `qtdeclarative5-dev`, `python3-dev`)
- Builds with `qbs build modules.cpp.compilerWrapper:ccache`
- No install or packaging step

### `macos-latest.yml`

[.github/workflows/macos-latest.yml:1-62]()

- Runs on `macos-latest`
- Installs `qbs` and `qttools` via Homebrew
- Builds with `qbs build config:release`
- Produces and uploads a `Tiled-*-macos.zip` artifact via `macdeployqt` and `dist/macos/fixup-install-names.rb`

### `docs.yml`

[.github/workflows/docs.yml:1-24]()

- Triggered only on pull requests that modify files under `docs/`
- Uses `ammaraskar/sphinx-action@8.2.3` to build the Sphinx documentation from `docs/`
- Uploads the rendered HTML as `Tiled-Manual-HTML` artifact

### `codeql-analysis.yml`

[.github/workflows/codeql-analysis.yml:1-54]()

- Runs on push/PR to `master` (C++ file changes) and on a weekly schedule (`cron: '0 22 * * 2'`)
- Uses `github/codeql-action` to analyze C++ sources
- Builds via `qbs build` on `ubuntu-22.04` after installing Qt 5 dev packages from apt

---

## AppVeyor CI

The `appveyor.yml` configuration targets Windows exclusively using Visual Studio 2022. It runs a matrix of two configurations:

| Config | Qt | Python | Toolchain | Releases pushed |
|---|---|---|---|---|
| `MSVC2022-x64` | `C:\Qt\6.9\msvc2022_64` | Python 3.12 x64 | MSVC 2022 | No (`PUSH_RELEASE: false`) |
| `mingw_64` | `C:\Qt\6.9\mingw_64` | Python 3.12 x64 | MinGW 13.1 | Yes (`PUSH_RELEASE: true`) |

**Build script logic** [appveyor.yml:41-67]():

1. Sets `TILED_VERSION` from tag name or date.
2. Builds `zstd` statically (MinGW config only).
3. Clones and builds `qaseprite` (applying `laf-msvc-dynamic-runtime.patch` for MSVC).
4. Runs `qbs build config:release projects.Tiled.windowsInstaller:true`.
5. Builds the Java utilities in `util/java` via Maven.

**Deployment targets** [appveyor.yml:84-121]():

| Provider | Trigger | Condition |
|---|---|---|
| SFTP to `update.mapeditor.org/snapshots-win` | `branch: snapshot` | MinGW config only |
| SignPath `test-signing` webhook | `branch: master` | MinGW config only |
| SignPath `release-signing` webhook | `branch: snapshot` | MinGW config only |
| SignPath `release-signing` webhook | Tag push | MinGW config only |

SignPath provides free code signing for open-source projects. The AppVeyor webhook triggers the signing pipeline for `.msi` installers.

Sources: [appveyor.yml:1-121]()

---

## Travis CI (Legacy)

The `.travis.yml` configuration is a legacy setup predating the GitHub Actions migration. It still exists in the repository and covers two jobs:

| OS | Compiler | Notable Steps |
|---|---|---|
| Linux (bionic) | gcc-7 | `qbs install`, `linuxdeployqt` AppImage, `cppcheck` static analysis |
| macOS (xcode12) | clang | `qbs install`, `macdeployqt`, `fixup-install-names.rb` |

Both jobs use a custom `dist/install-qt.sh` script to download Qt 5.15.2 and QtCreator 5.0.3 from Qt's CDN.

A Coverity Scan integration is also present (branch `coverity_scan`), running `qmake && make` for static analysis reporting to Coverity.

Sources: [.travis.yml:1-117]()

---

## Version Determination Logic

The version string is determined consistently across all CI systems:

```
if tag matches v*  →  version = tag name stripped of leading 'v'
else               →  version = YYYY.MM.DD (current date)
```

In `packages.yml`, this is encapsulated in the `version` job and surfaced via `needs.version.outputs.version` [.github/workflows/packages.yml:32-46](). AppVeyor implements the same logic using `APPVEYOR_REPO_TAG_NAME` [appveyor.yml:43-45](). Travis CI uses `TRAVIS_TAG` [.travis.yml:113-116]().

---

## Signing

### macOS Signing

Handled within the `macos` job in `packages.yml` when `SIGNING_ENABLED` is set. The flow uses:

- `secrets.MACOS_CERTIFICATE` — Base64-encoded `.p12` certificate
- `secrets.KEYCHAIN_PWD` — Temporary keychain password
- `secrets.NOTARIZATION_USERNAME` / `NOTARIZATION_PASSWORD` / `NOTARIZATION_TEAM` — Apple notarization credentials
- `codesign --deep --force --verify --verbose --sign Lindeijer --options runtime`
- `xcrun notarytool submit --wait` followed by `xcrun stapler staple`

Sources: [.github/workflows/packages.yml:291-314]()

### Windows Signing

Handled externally via the SignPath webhook in AppVeyor after the build completes. The signing policy is `test-signing` for development builds and `release-signing` for tagged and snapshot releases. The GitHub Actions Windows job does not include signing steps.

Sources: [appveyor.yml:97-121]()

---

## Snap Package Configuration

The `snap/snapcraft.yaml` defines three build parts:

| Part | Plugin | Role |
|---|---|---|
| `tiled` | `make` | Builds Tiled via QBS (`qbs.installPrefix:"/usr"`) |
| `qaseprite` | `cmake` | Builds the Aseprite plugin using shared system libs |
| `desktop-qt5` | `make` | Provides the desktop launch helper from `ubuntu/snapcraft-desktop-helpers` |

The snap uses `core24` as its base and `strict` confinement. The `tiled` part extracts the version string from `git describe`.

Sources: [snap/snapcraft.yaml:1-123]()

---

## End-to-End Release Flow

**Release pipeline for a v* tag push**

```mermaid
sequenceDiagram
  participant Dev as "Developer"
  participant GH as "GitHub (git push tag)"
  participant pkgsYml as "packages.yml"
  participant AppVeyor as "appveyor.yml"
  participant Sentry as "Sentry"
  participant SnapStore as "Snap Store"
  participant GHReleases as "GitHub Releases"

  Dev->>GH: "git push tag v1.x.y"
  GH->>pkgsYml: "Trigger (tag push)"
  pkgsYml->>pkgsYml: "job:version — compute version string"
  pkgsYml->>pkgsYml: "job:linux — build AppImage, upload symbols"
  pkgsYml->>pkgsYml: "job:snap — build + publish to candidate channel"
  pkgsYml->>pkgsYml: "job:macos (x2) — build, sign, notarize"
  pkgsYml->>pkgsYml: "job:windows (x2) — build .msi"
  pkgsYml->>GHReleases: "job:github — create draft release with all artifacts"
  pkgsYml->>Sentry: "job:sentry — create Sentry release tiled@v1.x.y"
  GH->>AppVeyor: "Trigger (tag push)"
  AppVeyor->>AppVeyor: "Build .msi + .7z"
  AppVeyor->>AppVeyor: "SignPath release-signing webhook"
  SnapStore-->>SnapStore: "snap promoted candidate -> stable manually"
  GHReleases-->>Dev: "Draft release — promoted manually"
```

Sources: [.github/workflows/packages.yml:440-487](), [appveyor.yml:84-121]()

---

# Page: Windows Installer and Packaging

# Windows Installer and Packaging

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .mailmap
- AUTHORS
- dist/distribute.qbs
- dist/win/Custom_InstallDir.wxs
- dist/win/Custom_InstallDirDlg.wxs
- dist/win/installer.qbs
- dist/win/installer.wxs
- translations/translations.qbs

</details>



This page covers the Windows-specific packaging pipeline for Tiled: the WiX-based `.msi` installer configuration, the QBS distribution script that stages files for bundling, and the complete set of files and components included in the Windows release package. For information on the CI/CD workflows that trigger and publish these builds, see [CI/CD and Release Workflows](#10.2). For the QBS build system itself, see [Build System](#10.1).

---

## Overview

The Windows packaging system has two layers:

1. **`dist/distribute.qbs`** — A QBS `Product` that copies Qt DLLs, Qt plugins, runtime DLLs, translations, examples, and license files into the install root directory.
2. **`dist/win/installer.wxs`** (driven by **`dist/win/installer.qbs`**) — A WiX source file that consumes the staged install root and produces a signed `.msi` installer.

Together these produce a self-contained installer that includes everything needed to run Tiled on a clean Windows machine.

---

## Repository Layout

```
dist/
├── distribute.qbs              # QBS product: stages files into install root
└── win/
    ├── installer.qbs           # QBS WindowsInstallerPackage build product
    ├── installer.wxs           # WiX source: component definitions and feature tree
    ├── Custom_InstallDir.wxs   # WiX UI fragment: dialog sequence definition
    ├── Custom_InstallDirDlg.wxs# WiX UI fragment: install dir dialog with shortcut checkbox
    ├── qt.conf                 # Qt plugin search path config bundled with executable
    ├── banner.bmp              # Installer banner image
    ├── dialog.bmp              # Installer background image
    └── gpl-2.0.rtf             # License shown in installer UI
```

Sources: [dist/distribute.qbs:1-5](), [dist/win/installer.qbs:1-10](), [dist/win/installer.wxs:1-10]()

---

## QBS Distribution Script (`distribute.qbs`)

The `distribute` product in [dist/distribute.qbs]() is a QBS `Product` of type `"installable"`. It activates only for Windows snapshot or release builds:

```
builtByDefault: (project.snapshot || project.release) && qbs.targetOS.contains("windows")
```

It collects files into groups that are each assigned an `installDir` using `qbs.installDir`.

**File Groups and Install Destinations**

| Group Name | Source Location | Install Destination |
|---|---|---|
| Examples | `../examples/**` | `examples/` |
| Python Scripts | `../src/plugins/python/scripts/**` | `examples/python/` |
| Qt DLLs | `Qt.core.binPath/` | `` (root) |
| Qt Icon Engine Plugins | `Qt.core.pluginPath/iconengines/` | `plugins/iconengines/` |
| Qt Image Format Plugins | `Qt.core.pluginPath/imageformats/` | `plugins/imageformats/` |
| Qt Platform Plugins | `Qt.core.pluginPath/platforms/` | `plugins/platforms/` |
| Qt Style Plugins | `Qt.core.pluginPath/styles/` | `plugins/styles/` |
| Qt TLS Plugins (Qt ≥ 6.2) | `Qt.core.pluginPath/tls/` | `plugins/tls/` |
| Qt Translations | `Qt.core.binPath/../translations/` | `translations/` |
| Runtime DLLs | MinGW toolchain path or `C:/windows/system32/` | `` (root) |
| OpenSSL DLLs (Qt < 6.2) | Configured `openSslPath` or default path | `` (root) |
| Misc Files | Repo root | `` (root) |

Sources: [dist/distribute.qbs:17-363]()

**Qt DLLs Included**

For all Qt versions: `QtXConcurrent`, `QtXCore`, `QtXGui`, `QtXNetwork`, `QtXQml`, `QtXSvg`, `QtXWidgets` (where X is the major version number). For Qt 6+: additionally `QtXOpenGL` and `QtXOpenGLWidgets`.

[dist/distribute.qbs:67-83]()

**Runtime DLL Selection**

| Toolchain | DLLs |
|---|---|
| MinGW x64 | `libstdc++-6.dll`, `libwinpthread-1.dll`, `libgcc_s_seh-1.dll` |
| MinGW x86 | `libstdc++-6.dll`, `libwinpthread-1.dll`, `libgcc_s_dw2-1.dll` |
| MSVC | `MSVCP120.DLL`, `MSVCR120.DLL` |

[dist/distribute.qbs:281-310]()

**OpenSSL Handling**

OpenSSL DLLs are included only when `Qt < 6.2`. Starting with Qt 6.2 the installer relies on the Windows SChannel backend instead.

[dist/distribute.qbs:312-338]()

---

## WiX Installer Build Integration (`installer.qbs`)

[dist/win/installer.qbs]() defines a `WindowsInstallerPackage` product that drives the WiX toolchain.

**Preprocessor Defines Passed to WiX**

| Define | Value |
|---|---|
| `Version` | `TILED_MSI_VERSION` env var or `project.version` |
| `InstallRoot` | `qbs.installRoot` |
| `QtDir` | `Qt.core.binPath/..` |
| `QtVersionMajor` | Qt major version |
| `QtVersionMinor` | Qt minor version |
| `RootDir` | `project.sourceDirectory` |
| `MingwDir` | MinGW toolchain parent (if MinGW) |
| `VcInstallDir` | MSVC toolchain path (if MSVC) |
| `VcUniversalCRT` | Set if MSVC compiler version ≥ 19 |
| `WindowsStylePlugin` | `qmodernwindowsstyle.dll` (Qt ≥ 6.7) or `qwindowsvistastyle.dll` |
| `Python` | Set if `PYTHONHOME` is defined and exists |
| `RpMap` | Set for non-MSVC builds |
| `AsepriteImageFormatPlugin` | Set if `qaseprite.dll` exists in Qt's imageformats |
| `OpenSsl111Dir` | OpenSSL 1.1.1 path (Qt < 6.2 only) |

[dist/win/installer.qbs:28-79]()

The product declares a `Rule` that creates a dummy `dummy.wxi` artifact tagged `wxi`. This forces the WiX compilation rule to wait until all `installable` dependencies (i.e., everything staged by `distribute.qbs` and the Tiled build targets) are complete before the installer is linked.

[dist/win/installer.qbs:92-118]()

**WiX Source Files**

| File | Role |
|---|---|
| `installer.wxs` | Product definition, directory structure, components, feature tree |
| `Custom_InstallDir.wxs` | UI dialog sequencing (`Custom_InstallDir` UI fragment) |
| `Custom_InstallDirDlg.wxs` | Install directory chooser dialog definition |

---

## WiX Installer Definition (`installer.wxs`)

### Product Identity

```
ProductName  = "Tiled"
Manufacturer = "mapeditor.org"
UpgradeCode  = "F7EEDD05-BBFC-4D6A-9BF6-98D3BA77F327"
```

The `UpgradeCode` is a fixed GUID that allows MSI to detect and upgrade existing installations. `MajorUpgrade AllowDowngrades="yes"` is set, permitting installation of older versions over newer ones.

[dist/win/installer.wxs:4-41]()

### Installation Directory

The default install path is `%ProgramFiles%\Tiled` (64-bit) or `%ProgramFiles(x86)%\Tiled` (32-bit), resolved by the `PlatformProgramFilesFolder` preprocessor variable.

The previously selected installation directory is persisted in the registry at:

```
HKLM\Software\mapeditor.org\Tiled  →  InstallDir (string)
```

A pattern using `SaveCmdLineValueINSTALLDIR` and `SetFromCmdLineValueINSTALLDIR` custom actions ensures that a command-line `INSTALLDIR` override is not overwritten when the registry value is read during an upgrade.

[dist/win/installer.wxs:53-72]()

### Component Hierarchy Diagram

**Component tree inside the `INSTALLDIR` directory**

```mermaid
graph TD
  INSTALLDIR["INSTALLDIR (Tiled)"]

  INSTALLDIR --> MainExecutable["Component: MainExecutable"]
  INSTALLDIR --> plugins_dir["Directory: plugins/"]
  INSTALLDIR --> translations_dir["Directory: translations/"]
  INSTALLDIR --> examples_dir["Directory: examples/"]

  plugins_dir --> tiled_dir["Directory: plugins/tiled/"]
  plugins_dir --> platforms_dir["Directory: plugins/platforms/"]
  plugins_dir --> iconengines_dir["Directory: plugins/iconengines/"]
  plugins_dir --> imageformats_dir["Directory: plugins/imageformats/"]
  plugins_dir --> styles_dir["Directory: plugins/styles/ (conditional)"]
  plugins_dir --> tls_dir["Directory: plugins/tls/ (Qt>=6.2)"]

  tiled_dir --> Plugins["Component: Plugins"]
  platforms_dir --> PlatformPlugins["Component: PlatformPlugins"]
  iconengines_dir --> IconEnginePlugins["Component: IconEnginePlugins"]
  imageformats_dir --> ImageFormatPlugins["Component: ImageFormatPlugins"]
  styles_dir --> StylePlugins["Component: StylePlugins"]
  tls_dir --> TlsPlugins["Component: TlsPlugins"]

  translations_dir --> Translations["Component: Translations"]

  examples_dir --> Examples["Component: Examples"]
  examples_dir --> sewer_automap["Directory: sewer_automap/"]
  examples_dir --> sticker_knight["Directory: sticker-knight/"]
  examples_dir --> python["Directory: python/"]

  sewer_automap --> AutomappingExample["Component: AutomappingExample"]
  sticker_knight --> StickerKnightExample["Component: StickerKnightExample"]
  python --> PythonPluginExample["Component: PythonPluginExample"]
```

Sources: [dist/win/installer.wxs:74-421]()

### Bundled Components Detail

#### `MainExecutable` Component

| File | Description |
|---|---|
| `tiled.exe` | Main editor executable; registered as KeyPath |
| `terraingenerator.exe` | Terrain generation utility |
| `libtiled.dll` | Core Tiled library |
| `tilededitor.dll` | Editor UI library |
| `tmxrasterizer.exe` | CLI map-to-image renderer |
| `tmxviewer.exe` | Map viewer utility |
| `qt.conf` | Qt plugin path configuration |
| `Qt6Concurrent.dll` … `Qt6Widgets.dll` | Required Qt modules |
| `Qt6OpenGL.dll`, `Qt6OpenGLWidgets.dll` | Qt 6 only |
| MinGW runtime DLLs | If built with MinGW |
| MSVC runtime DLLs | If built with MSVC |
| OpenSSL DLLs | If Qt < 6.2 and OpenSSL path available |
| `COPYING.txt`, `AUTHORS.txt`, `README.txt`, `NEWS.txt`, license files | Documentation |

[dist/win/installer.wxs:78-154]()

The `MainExecutable` component also writes:
- A Start Menu shortcut (`startmenuTiled`) via an `Advertise="yes"` `Shortcut` child of `tiled.exe`
- A `.tmx` file association (`ProgId Id='Tiled.tmx'`) mapping the `open` verb to `tiled.exe`
- A registry key at `HKLM\Software\mapeditor.org\Tiled` → `InstallDir`

#### `Plugins` Component (in `plugins/tiled/`)

| DLL | Plugin |
|---|---|
| `csv.dll` | CSV export |
| `defold.dll` | Defold format |
| `defoldcollection.dll` | Defold collection format |
| `droidcraft.dll` | DroidCraft format |
| `flare.dll` | Flare format |
| `gmx.dll` | GameMaker format |
| `json.dll` | JSON map format |
| `json1.dll` | JSON 1.x format |
| `lua.dll` | Lua format |
| `python.dll` | Python plugin (conditional: `Python` defined) |
| `replicaisland.dll` | Replica Island format |
| `rpd.dll` | RPD format |
| `rpmap.dll` | RPMap format (conditional: `RpMap` defined, non-MSVC only) |
| `tbin.dll` | tBin format |
| `tengine.dll` | T-Engine format |
| `tscn.dll` | Godot TSCN format |
| `yy.dll` | GameMaker Studio 2 YY format |

[dist/win/installer.wxs:156-184]()

#### `Translations` Component

Tiled `.qm` files for: `ar_DZ`, `bg`, `cs`, `de`, `en`, `es`, `fr`, `he`, `it`, `ja`, `nb`, `nl`, `pl`, `pt`, `pt_PT`, `ru`, `sv`, `th`, `tr`, `uk`, `zh_CN`, `zh_TW`.

Qt translations (subset) for: `cs`, `de`, `es`, `fr`, `he`, `ja`, `pl`, `pt`/`pt_BR`/`pt_PT`, `ru`, `sv`, `uk`, `zh_CN`, `zh_TW`.

Note: Qt 6.2+ splits Portuguese into `qt_pt_BR.qm` and `qt_pt_PT.qm`; earlier versions provide a single `qt_pt.qm`.

[dist/win/installer.wxs:226-271]()

#### Example Content

| Component | Source Path | Content |
|---|---|---|
| `Examples` | `$(var.RootDir)\examples\` | Base example maps and tilesets |
| `AutomappingExample` | `examples/sewer_automap/` | Automapping rule files |
| `StickerKnightExample` | `examples/sticker-knight/` | Root files (sprites, README, preview) |
| `StickerKnightExampleMap` | `examples/sticker-knight/map/` | Map assets and tileset |
| `StickerKnightExampleMapTemplates` | `examples/sticker-knight/map/templates/` | Object template files (`.tx`) |
| `StickerKnightExampleUi` | `examples/sticker-knight/ui/` | UI images and JSON |
| `PythonPluginExample` | `src/plugins/python/scripts/` | `fotf.py`, `mappy.py`, `pk2.py`, `zst.py` |
| `PythonPluginExampleLib` | `src/plugins/python/scripts/lib/` | `cpystruct.py`, `lbm.py`, etc. |

[dist/win/installer.wxs:272-419]()

---

## Installer Feature Tree

All components are collected under a single `Feature` element with `Id='Complete'`, meaning there is no optional component selection presented to the user. The `ConfigurableDirectory='INSTALLDIR'` attribute exposes the install path as configurable in the UI.

[dist/win/installer.wxs:439-462]()

---

## Installer UI and Dialog Flow

The installer UI is composed of three WiX fragments:

- `Custom_InstallDir` UI (defined in `Custom_InstallDir.wxs`) — overrides the standard `WixUI_InstallDir` sequence to add a custom dialog and desktop shortcut checkbox.
- `Custom_InstallDirDlg` dialog (defined in `Custom_InstallDirDlg.wxs`) — adds an `InstallShortcutCheckbox` control bound to the `INSTALLSHORTCUT` property.
- `WixUI_ErrorProgressText` UI ref — adds localized progress and error text.

**First-time install dialog sequence**

```mermaid
flowchart LR
  A["WelcomeDlg"] --> B["LicenseAgreementDlg"]
  B --> C["Custom_InstallDirDlg\n(path + shortcut checkbox)"]
  C --> D["VerifyReadyDlg"]
  D --> E["ProgressDlg"]
  E --> F["ExitDialog\n(Launch Tiled checkbox)"]
```

**Maintenance dialog sequence**

```mermaid
flowchart LR
  A["MaintenanceWelcomeDlg"] --> B["MaintenanceTypeDlg"]
  B --> C["Custom_InstallDirDlg"]
  C --> D["VerifyReadyDlg"]
```

Sources: [dist/win/Custom_InstallDir.wxs:53-76](), [dist/win/Custom_InstallDirDlg.wxs:8-31]()

**Desktop shortcut control**

The `INSTALLSHORTCUT` property defaults to `1` (shortcut created). It can be suppressed at install time by passing `INSTALLSHORTCUT=0` on the command line. The `Custom_InstallDirDlg` dialog surfaces this as a checkbox labeled "Create a desktop shortcut".

[dist/win/installer.wxs:47-48](), [dist/win/Custom_InstallDirDlg.wxs:24-28]()

---

## Build Flow Summary

**How the installer is produced end to end**

```mermaid
flowchart TD
  A["QBS build\n(tiled.qbs)"] -->|"produces application,\ndynamiclibrary artifacts"| B["distribute product\n(distribute.qbs)"]
  B -->|"stages files into\nqbs.installRoot"| C["Install Root Directory"]
  D["dist/win/installer.qbs\n(WindowsInstallerPackage)"] -->|"reads installables via\ndummy.wxi Rule"| C
  D -->|"passes wix.defines\n(Version, InstallRoot, QtDir...)"| E["WiX Toolchain\n(candle + light)"]
  F["installer.wxs"] --> E
  G["Custom_InstallDir.wxs"] --> E
  H["Custom_InstallDirDlg.wxs"] --> E
  E --> I["Tiled-VERSION_ARCH.msi"]
```

Sources: [dist/win/installer.qbs:6-119](), [dist/distribute.qbs:1-15](), [dist/win/installer.wxs:1-487]()

---

## Installer Properties and Registry Entries

| MSI Property | Value / Purpose |
|---|---|
| `ARPPRODUCTICON` | `tiled.exe` — icon shown in Programs and Features |
| `ARPURLINFOABOUT` | `https://www.mapeditor.org/` |
| `ARPNOREPAIR` | `yes` — hides the Repair button |
| `ARPNOMODIFY` | `1` — hides the Change button (set in `Custom_InstallDir.wxs`) |
| `ARPINSTALLLOCATION` | Set to `[INSTALLDIR]` after `InstallValidate` |
| `WIXUI_EXITDIALOGOPTIONALCHECKBOX` | `1` — enables "Launch Tiled" checkbox on exit dialog |
| `WIXUI_INSTALLDIR` | `INSTALLDIR` — points the UI to the configurable install path |

[dist/win/installer.wxs:43-51](), [dist/win/installer.wxs:464-484]()