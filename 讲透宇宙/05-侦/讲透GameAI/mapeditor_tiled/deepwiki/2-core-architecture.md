<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 2 Core Architecture · fetched 2026-11-12 -->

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

