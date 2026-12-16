<!-- source: DeepWiki mcp.deepwiki.com · repo mapeditor/tiled · page 5 Rendering System · fetched 2026-11-12 -->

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

