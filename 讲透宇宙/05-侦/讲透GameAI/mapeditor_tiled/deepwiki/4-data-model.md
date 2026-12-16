<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 4 Data Model · fetched 2026-11-12 -->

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

