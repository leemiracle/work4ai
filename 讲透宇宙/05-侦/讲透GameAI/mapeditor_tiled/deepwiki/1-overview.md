<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 1 Overview · fetched 2026-11-12 -->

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

