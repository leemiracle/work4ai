<!-- source: DeepWiki mcp.deepwiki.com · repo HeapsIO/heaps · page 4 2D Framework · fetched 2026-11-12 -->

# 2D Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- h2d/Bitmap.hx
- h2d/BlendMode.hx
- h2d/Console.hx
- h2d/Drawable.hx
- h2d/Flow.hx
- h2d/Font.hx
- h2d/Graphics.hx
- h2d/HtmlText.hx
- h2d/RenderContext.hx
- h2d/ScaleGrid.hx
- h2d/Scene.hx
- h2d/Slider.hx
- h2d/Sprite.hx
- h2d/SpriteBatch.hx
- h2d/Text.hx
- h2d/TextInput.hx
- h2d/Tile.hx
- h2d/TileGroup.hx
- h2d/domkit/BaseComponents.hx
- h2d/domkit/InitComponents.hx
- h2d/domkit/Object.hx
- h2d/domkit/Style.hx
- h3d/shader/Base2d.hx
- h3d/shader/ColorKey.hx
- samples/Domkit.hx
- samples/Input.hx
- samples/ScaleMode2D.hx

</details>



The 2D Framework provides the core 2D rendering system in Heaps. It consists of a scene graph hierarchy rooted at `h2d.Scene`, a tile-based rendering system, layout management via `h2d.Flow`, text rendering with `h2d.Text` and `h2d.HtmlText`, and event handling through `h2d.Interactive`. All 2D content is rendered through `h2d.RenderContext` which manages draw calls, shader compilation, and GPU state. For 3D rendering capabilities, see [3D Framework](#5).

## Architecture Overview

The 2D Framework uses a scene graph hierarchy where `h2d.Object` is the base class for all elements, `h2d.Drawable` extends Object for visual elements, and `h2d.Scene` (itself a `h2d.Layers`) serves as the root container. The rendering process flows from `h2d.Scene` through `h2d.RenderContext` to the GPU drivers.

**2D Class Hierarchy**
```mermaid
classDiagram
    direction TB
    class Object["h2d.Object"] {
      +x,y: Float
      +rotation: Float
      +scaleX,scaleY: Float
      +alpha: Float
      +visible: Bool
      +parent: Object
      +children: Array~Object~
      +addChild(s: Object)
      +removeChild(s: Object)
      +getBounds(): Bounds
      +sync(ctx: RenderContext)
      +drawRec(ctx: RenderContext)
    }
    class Layers["h2d.Layers"] {
      +add(s: Object, layer: Int)
      +ysort(layer: Int)
    }
    class Drawable["h2d.Drawable"] {
      +color: h3d.Vector4
      +smooth: Bool
      +tileWrap: Bool
      +shaders: hxsl.ShaderList
      +addShader(s: Shader)
      +draw(ctx: RenderContext)
      +emitTile(ctx, tile)
    }
    class Bitmap["h2d.Bitmap"] {
      +tile: h2d.Tile
      +width,height: Float
    }
    class Text["h2d.Text"] {
      +text: String
      +font: h2d.Font
      +textAlign: Align
      +letterSpacing: Float
      +maxWidth: Float
      +glyphs: TileGroup
    }
    class Graphics["h2d.Graphics"] {
      +beginFill(color, alpha)
      +drawRect(x,y,w,h)
      +drawCircle(x,y,radius)
      +lineStyle(size,color)
      +endFill()
      +content: GraphicsContent
    }
    class TileGroup["h2d.TileGroup"] {
      +add(x,y,tile)
      +addColor(x,y,color,tile)
      +clear()
      +content: TileLayerContent
    }
    class Flow["h2d.Flow"] {
      +layout: FlowLayout
      +padding: Int
      +horizontalAlign: FlowAlign
      +overflow: FlowOverflow
      +reflow()
      +getProperties(e): FlowProperties
    }
    class Interactive["h2d.Interactive"] {
      +width,height: Float
      +onPush,onRelease: Event~Void
      +onClick: Event~Void
      +focus(),blur()
    }
    class Scene["h2d.Scene"] {
      +width,height: Int
      +scaleMode: ScaleMode
      +camera: Camera
      +renderer: RenderContext
      +addEventListener(f)
    }

    Object <|-- Layers
    Object <|-- Drawable
    Object <|-- Flow
    Object <|-- Interactive
    Layers <|-- Scene
    Drawable <|-- Bitmap
    Drawable <|-- Text
    Drawable <|-- Graphics
    Drawable <|-- TileGroup
```

Sources: [h2d/Object.hx:8-149](), [h2d/Drawable.hx:8-55](), [h2d/Scene.hx:105-255](), [h2d/Bitmap.hx:9-16](), [h2d/Text.hx:60-138](), [h2d/Graphics.hx:163-218](), [h2d/TileGroup.hx:145-189](), [h2d/Flow.hx:221-546](), [h2d/Interactive.hx:58-222]()

## Core Components

### Object: The Base Class

`h2d.Object` provides the core scene graph functionality. Key members include:

- Transform: `x`, `y`, `rotation`, `scaleX`, `scaleY` [h2d/Object.hx:27-62]()
- Hierarchy: `parent`, `children`, `addChild()`, `removeChild()` [h2d/Object.hx:88-132]()
- Matrix: `matA`, `matB`, `matC`, `matD` (2D transformation matrix) [h2d/Object.hx:64-68]()
- Absolute position: `absX`, `absY` (world-space coordinates) [h2d/Object.hx:70-71]()

**Transform Update Flow**
```mermaid
flowchart LR
    A["Set x/y/rotation/scale"] --> B["posChanged = true"]
    B --> C["Scene.sync()"]
    C --> D["Object.sync(ctx)"]
    D --> E["syncPos()"]
    E --> F["Calculate matA-D"]
    F --> G["Calculate absX, absY"]
    G --> H["Mark children posChanged"]
    H --> I["Recurse to children"]
```

The transformation matrix is recalculated in `syncPos()` when `posChanged` is true. The matrix represents the combined scale, rotation, and translation transforms. Child objects inherit their parent's transformation, creating a hierarchical coordinate system.

Sources: [h2d/Object.hx:149-194](), [h2d/Object.hx:463-504]()

### Scene: The Root Container

`h2d.Scene` extends `h2d.Layers` and serves as the root of the 2D scene graph. Key responsibilities:

- **Viewport Management**: `width`, `height`, `viewportScaleX/Y`, `viewportA/D/X/Y` [h2d/Scene.hx:110-158]()
- **Camera System**: `cameras` array, `interactiveCamera` for events [h2d/Scene.hx:194-318]()
- **Scaling Modes**: `scaleMode` controls viewport behavior [h2d/Scene.hx:185-186]()
- **Event Handling**: `handleEvent()`, `dispatchEvent()`, `getInteractive()` [h2d/Scene.hx:524-582]()
- **Rendering**: Uses `h2d.RenderContext` (accessible via `renderer` property) [h2d/Scene.hx:220-284]()

**Scene Scaling Modes**

| Mode | Description | Use Case |
|------|-------------|----------|
| `Resize` | Scene size matches window size | Dynamic layouts |
| `Stretch(w,h)` | Fixed scene size, stretched to window | Simple pixel art |
| `LetterBox(w,h,int,ha,va)` | Fixed size, scaled with aspect ratio | Pixel-perfect with borders |
| `Fixed(w,h,zoom,ha,va)` | Fixed size and zoom | Exact control |
| `Zoom(level)` | Scene size = ceil(window / level) | Pixel scaling |
| `AutoZoom(minW,minH,int)` | Dynamic size with minimum bounds | Responsive pixel art |

The `checkResize()` method recalculates viewport parameters based on the current `scaleMode` and window size, updating `viewportA/D/X/Y` values used by `h2d.RenderContext` for coordinate transformation. For details, see [Scene and Rendering](#4.1).

Sources: [h2d/Scene.hx:27-100](), [h2d/Scene.hx:333-423]()

### Drawable: Visual Elements

`h2d.Drawable` extends `h2d.Object` as the base class for renderable elements. Key features:

- **Color Tint**: `color` (h3d.Vector4) - RGBA multiplier [h2d/Drawable.hx:13]()
- **Filtering**: `smooth` - bilinear vs nearest filtering [h2d/Drawable.hx:20]()
- **Shaders**: `shaders` (hxsl.ShaderList) - custom shader pipeline [h2d/Drawable.hx:46]()
- **Blending**: Inherits `blendMode` from Object [h2d/Object.hx:106-107]()

Important methods:
- `addShader(s)` / `removeShader(s)` - Shader management [h2d/Drawable.hx:167-181]()
- `emitTile(ctx, tile)` - Core tile rendering method [h2d/Drawable.hx:184-187]()
- `adjustColor(col)` - Apply color matrix effects [h2d/Drawable.hx:107-119]()

**2D Rendering Pipeline**
```mermaid
flowchart TB
    A["h3d.Engine.render()"] --> B["Scene.render()"]
    B --> C["RenderContext.begin()"]
    C --> D["Scene.sync(ctx)"]
    D --> E["Object.sync() recursive"]
    E --> F["Scene.drawRec(ctx)"]
    F --> G["Object.drawRec() recursive"]
    G --> H["Drawable.draw(ctx)"]
    H --> I["Drawable.emitTile(ctx)"]
    I --> J["RenderContext.drawTile()"]
    J --> K["h3d.impl.Driver commands"]
    F --> L["RenderContext.end()"]
```

The `emitTile()` method is the core rendering primitive, called by most drawable subclasses. It transforms the tile coordinates into screen space and queues draw commands in `RenderContext`.

Sources: [h2d/Drawable.hx:8-55](), [h2d/Drawable.hx:167-187](), [h2d/RenderContext.hx:174-245]()

## Visual Elements

### Tile System

`h2d.Tile` represents a textured quad region for rendering. Core properties:

- **Texture Region**: `x`, `y`, `width`, `height` - position/size in texture [h2d/Tile.hx:36-56]()
- **UV Coordinates**: `u`, `v`, `u2`, `v2` - normalized texture coordinates [h2d/Tile.hx:18-21]()
- **Visual Offset**: `dx`, `dy` - rendering offset for anchoring [h2d/Tile.hx:26-30]()
- **Texture Reference**: `innerTex` (h3d.mat.Texture) - underlying texture [h2d/Tile.hx:16]()

**Tile Creation and Manipulation**

| Method | Description |
|--------|-------------|
| `fromTexture(tex)` | Create tile from entire texture [h2d/Tile.hx:442-444]() |
| `fromColor(col,w,h,alpha)` | Create solid color tile [h2d/Tile.hx:469-476]() |
| `fromBitmap(bmp)` | Create from BitmapData [h2d/Tile.hx:480-482]() |
| `sub(x,y,w,h,dx,dy)` | Create sub-region [h2d/Tile.hx:157-159]() |
| `center()` | Center tile origin [h2d/Tile.hx:166-168]() |
| `split(w,h)` | Split into grid [h2d/Tile.hx:281-299]() |
| `flipX()` / `flipY()` | Flip texture coords [h2d/Tile.hx:181-192]() |

The UV coordinates (`u`, `v`, `u2`, `v2`) are automatically calculated from texture-space coordinates in `setTexture()`. For details, see [Tile System](#4.2).

Sources: [h2d/Tile.hx:14-233](), [h2d/Tile.hx:442-482]()

### Bitmap

`h2d.Bitmap` renders a single `h2d.Tile`. It's the simplest drawable but inefficient for many sprites.

**Core Properties**
- `tile`: The tile to render [h2d/Bitmap.hx:15]()
- `width` / `height`: Optional scaling (maintains aspect if only one set) [h2d/Bitmap.hx:23-34]()

The `draw()` method calls `emitTile(ctx, tile)` which queues the tile for batch rendering. For rendering many tiles efficiently, use `h2d.TileGroup` or `h2d.SpriteBatch`.

Sources: [h2d/Bitmap.hx:9-68]()

## Text Rendering

### h2d.Text

`h2d.Text` renders text using bitmap fonts (`h2d.Font`). Text is built into a `TileGroup` of character glyphs positioned according to font metrics.

**Core Properties**

| Property | Type | Purpose |
|----------|------|---------|
| `font` | h2d.Font | Bitmap font with character tiles [h2d/Text.hx:64]() |
| `text` | String | Text to render [h2d/Text.hx:68]() |
| `textColor` | Int | RGB color (alpha from Drawable) [h2d/Text.hx:72]() |
| `textAlign` | Align | Left/Right/Center/MultilineRight/MultilineCenter [h2d/Text.hx:101]() |
| `maxWidth` | Float | Word-wrap width [h2d/Text.hx:79]() |
| `letterSpacing` | Float | Extra horizontal spacing [h2d/Text.hx:105]() |
| `lineSpacing` | Float | Extra vertical spacing [h2d/Text.hx:109]() |
| `dropShadow` | Object | Shadow effect {dx, dy, color, alpha} [h2d/Text.hx:84]() |

For details on text layout and formatting, see [Text Rendering](#4.4).

### h2d.Font

`h2d.Font` represents a bitmap font with character glyphs stored as tiles. Fonts can be standard bitmap fonts or Signed Distance Field (SDF) fonts for high-quality scaling [h2d/Font.hx:109-137]().

### h2d.HtmlText

`h2d.HtmlText` extends `h2d.Text` with HTML tag support, including color changes, bold/italic styles, inline images, and hyperlinks [h2d/HtmlText.hx:46-248]().

### h2d.TextInput

`h2d.TextInput` provides an editable text field with cursor management, selection, and history (undo/redo) [h2d/TextInput.hx:11-87]().

Sources: [h2d/Text.hx:60-145](), [h2d/Text.hx:397-543](), [h2d/Font.hx:100-156](), [h2d/HtmlText.hx:46-248](), [h2d/TextInput.hx:11-87]()

## Graphics

`h2d.Graphics` provides vector drawing with GPU tessellation. Geometry is stored in `GraphicsContent` and uploaded as vertex buffers.

**Drawing API**

| Method | Purpose |
|--------|---------|
| `beginFill(color, alpha)` | Start fill area [h2d/Graphics.hx:1023-1033]() |
| `lineStyle(size, color, alpha)` | Set line stroke [h2d/Graphics.hx:1011-1021]() |
| `drawRect(x,y,w,h)` | Rectangle [h2d/Graphics.hx:1049-1077]() |
| `drawCircle(x,y,radius)` | Circle [h2d/Graphics.hx:1079-1104]() |
| `lineTo(x,y)` / `moveTo(x,y)` | Path commands [h2d/Graphics.hx:949-964]() |
| `endFill()` | Finish fill area [h2d/Graphics.hx:1035-1047]() |
| `clear()` | Clear all graphics [h2d/Graphics.hx:228-241]() |

Sources: [h2d/Graphics.hx:154-218](), [h2d/Graphics.hx:949-1171](), [h2d/Graphics.hx:30-151]()

## Layout System

`h2d.Flow` provides automatic layout with support for padding, spacing, alignment, and overflow. It positions children based on `layout` mode and recalculates on property changes via `reflow()`.

**Flow Layout Modes**

| Mode | Description | Behavior |
|------|-------------|----------|
| `Horizontal` | Left to right | Items flow horizontally, wrapping with `multiline` [h2d/Flow.hx:49]() |
| `Vertical` | Top to bottom | Items flow vertically, wrapping with `multiline` [h2d/Flow.hx:58]() |
| `Stack` | Independent | Items positioned independently, no auto-layout [h2d/Flow.hx:62]() |

**Overflow Modes**

| Mode | Description |
|------|-------------|
| `Expand` | Flow expands to fit content [h2d/Flow.hx:72]() |
| `Limit` | Content can exceed bounds visually [h2d/Flow.hx:78]() |
| `Hidden` | Content clipped to bounds [h2d/Flow.hx:84]() |
| `Scroll` | Scrollable with `scrollPosY` [h2d/Flow.hx:88]() |

For details on UI layout and domkit integration, see [UI Components](#4.3).

Sources: [h2d/Flow.hx:6-89](), [h2d/Flow.hx:221-546](), [h2d/Flow.hx:97-216](), [h2d/Flow.hx:1173-1875]()

## Interactivity

`h2d.Interactive` handles mouse/touch events for 2D objects. Interactives are registered with `h2d.Scene` and sorted by scene hierarchy depth to ensure correct event ordering.

**Event System Flow**
```mermaid
flowchart LR
    A["hxd.Window input"] --> B["hxd.SceneEvents"]
    B --> C["Scene.handleEvent(e)"]
    C --> D["Find Interactive via<br/>scene.interactive array"]
    D --> E["Check bounds + visibility"]
    E --> F["Interactive.handleEvent(e)"]
    F --> G["Call event callbacks<br/>(onPush, onClick, etc)"]
    G --> H["Event propagation<br/>if !e.cancel"]
```

**Event Callbacks**

| Callback | When Called |
|----------|-------------|
| `onPush` | Mouse/touch down [h2d/Interactive.hx:169-176]() |
| `onRelease` | Mouse/touch up [h2d/Interactive.hx:177-183]() |
| `onClick` | Complete click (push + release) [h2d/Interactive.hx:184-191]() |
| `onOver` | Mouse enters area [h2d/Interactive.hx:157-162]() |
| `onOut` | Mouse leaves area [h2d/Interactive.hx:163-167]() |

For details on event handling and propagation, see [Interactive Elements](#4.5).

Sources: [h2d/Interactive.hx:58-222](), [h2d/Scene.hx:524-582](), [h2d/Scene.hx:656-704]()

## DomKit Integration

The 2D Framework integrates with DomKit for declarative UI with CSS-like styling. `h2d.domkit.Style` manages the loading and application of CSS rules to `h2d.Object` hierarchies [h2d/domkit/Style.hx:9-53]().

**Custom Property Parsers**

`h2d.domkit.BaseComponents.CustomParser` extends DomKit's CSS parser with 2D-specific types:
- `parseTile()` - Tile from path or color [h2d/domkit/BaseComponents.hx:93-127]()
- `parseFont()` - Font loading with SDF support [h2d/domkit/BaseComponents.hx:189-263]()
- `parseAlign()` - Flow alignment [h2d/domkit/BaseComponents.hx:138-186]()

Sources: [h2d/domkit/BaseComponents.hx:7-527](), [h2d/domkit/Style.hx:9-165]()

## Batch Rendering Optimization

For performance-critical rendering of many sprites, Heaps provides batching classes that reduce draw calls.

### h2d.TileGroup

`h2d.TileGroup` batches tiles with identical texture into single draw calls. Tiles are stored as quads in `TileLayerContent` vertex buffers [h2d/TileGroup.hx:145-265]().

### h2d.SpriteBatch

`h2d.SpriteBatch` extends TileGroup with per-element state via `BatchElement`, allowing individual transformations and visibility toggles [h2d/SpriteBatch.hx:26-94]().

### h2d.ScaleGrid

`h2d.ScaleGrid` provides 9-slice scaling for UI elements, internally using `TileGroup` to render the corner, edge, and center regions [h2d/ScaleGrid.hx:9-299]().

Sources: [h2d/TileGroup.hx:145-265](), [h2d/SpriteBatch.hx:26-94](), [h2d/ScaleGrid.hx:9-299]()

## Summary

The 2D Framework provides a comprehensive set of tools for creating interactive 2D applications:

- A flexible scene graph architecture
- Efficient rendering of images, text, and shapes
- A powerful layout system
- Event-driven interactivity
- Integration with styling systems
- Performance optimization options

This combination makes it suitable for a wide range of applications, from simple interfaces to complex 2D games.

---

