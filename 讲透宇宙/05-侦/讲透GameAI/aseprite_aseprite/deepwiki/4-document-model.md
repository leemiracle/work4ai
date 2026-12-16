<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 4 Document Model · fetched 2026-11-12 -->

# Document Model

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/script/api_version.h
- src/app/script/app_object.cpp
- src/app/script/app_theme_object.cpp
- src/app/script/canvas_widget.cpp
- src/app/script/canvas_widget.h
- src/app/script/cel_class.cpp
- src/app/script/dialog_class.cpp
- src/app/script/engine.cpp
- src/app/script/engine.h
- src/app/script/image_class.cpp
- src/app/script/layer_class.cpp
- src/app/script/palette_class.cpp
- src/app/script/site_class.cpp
- src/app/script/slice_class.cpp
- src/app/script/sprite_class.cpp
- src/app/script/tag_class.cpp
- src/app/ui/editor/editor.cpp
- src/app/ui/editor/editor.h
- src/app/ui/editor/editor_state.h
- src/app/ui/editor/moving_pixels_state.cpp
- src/app/ui/editor/moving_pixels_state.h
- src/app/ui/editor/pixels_movement.cpp
- src/app/ui/editor/pixels_movement.h
- src/app/ui/editor/standby_state.cpp
- src/app/ui/editor/standby_state.h
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



The document model is the core data structure system that represents sprite files in memory. It defines the hierarchy and relationships between `Doc`, `Sprite`, `Layer`, `Cel`, `Frame`, `Image`, and `Palette` objects. All sprite editing, rendering, and persistence operations work through this model.

## Core Object Hierarchy

The document model uses a hierarchical structure with `doc::Object` as the base class. All major components inherit from this class and are identified by unique `ObjectId` values for reference tracking and undo/redo support.

**Hierarchy of Document Model Classes**

```mermaid
classDiagram
    class Object {
        <<abstract>>
        +id() ObjectId
        +type() ObjectType
    }
    
    class WithUserData {
        <<abstract>>
        +userData() UserData
    }
    
    Object <|-- WithUserData
    
    WithUserData <|-- Sprite
    WithUserData <|-- Layer
    WithUserData <|-- Cel
    WithUserData <|-- Tag
    WithUserData <|-- Slice
    WithUserData <|-- Tileset
    
    Object <|-- Image
    Object <|-- Palette
    Object <|-- Mask
    
    class Doc {
        -Sprite* m_sprite
        -Mask* m_mask
        -Transformation m_transformation
        +sprite() Sprite*
        +mask() Mask*
    }
    
    Doc o-- "1" Sprite
    Doc o-- "0..1" Mask
    
    class Sprite {
        -ImageSpec m_spec
        -LayerGroup* m_root
        -frame_t m_frames
        +width() int
        +height() int
        +colorMode() ColorMode
        +root() LayerGroup*
    }
    
    Sprite o-- "1" LayerGroup
    Sprite o-- "*" Palette
    Sprite o-- "*" Tag
    Sprite o-- "*" Slice
    Sprite o-- "*" Tileset
    
    class Layer {
        <<abstract>>
        +name() string
        +sprite() Sprite*
        +parent() LayerGroup*
        +cel(frame_t) Cel*
    }
    
    Layer <|-- LayerImage
    Layer <|-- LayerGroup
    Layer <|-- LayerTilemap
    
    class Cel {
        +layer() Layer*
        +frame() frame_t
        +position() gfx::Point
        +opacity() int
        +image() Image*
    }
    
    Layer o-- "*" Cel
    Cel o-- "1" Image
    
    class Image {
        +pixelFormat() PixelFormat
        +width() int
        +height() int
        +getPixel(x, y) color_t
    }
    
    class Palette {
        +size() int
        +getEntry(i) color_t
        +setEntry(i, color_t)
    }
```

Sources: [src/doc/object.h](), [src/doc/sprite.h](), [src/doc/layer.h](), [src/doc/cel.h](), [src/doc/image.h](), [src/doc/palette.h](), [src/app/doc.h]()

## Primary Components

The document model consists of these primary components, each detailed in its own sub-page:

### Doc (app::Doc)

`app::Doc` is the top-level container that wraps a `doc::Sprite` and provides document-level functionality including undo/redo history, file path tracking, and the selection mask. The `Doc` class bridges the application layer (`app::`) with the core document layer (`doc::`).

Key members:
- `m_sprite`: The sprite being edited
- `m_mask`: The current selection mask
- `m_transaction`: Current undo transaction (if any)
- `m_transformation`: Active transformation state for moving pixels

Sources: [src/app/doc.h](), [src/app/doc.cpp]()

### Sprite (doc::Sprite)

`doc::Sprite` is the central container representing the entire document canvas. It contains collections of all layers, frames, palettes, tags, slices, and tilesets. Every sprite has dimensions, a color mode, and a root layer group.

The `Sprite` class is accessed in code through:
- `Editor::sprite()` returns the active sprite
- `Site::sprite()` provides sprite from the current context
- Script API via `app.sprite` or `Sprite.new()`

See [Sprite Structure](#4.1) for details.

Sources: [src/doc/sprite.h](), [src/doc/sprite.cpp](), [src/app/ui/editor/editor.cpp:149](), [src/app/script/sprite_class.cpp]()

### Layer (doc::Layer)

Layers organize content hierarchically. The `Layer` class is abstract with three concrete types:
- `LayerImage`: Regular raster layers
- `LayerGroup`: Folders containing other layers
- `LayerTilemap`: Layers using tile indices referencing a tileset

Each layer maintains a collection of cels (one per frame where content exists) and properties like name, opacity, and blend mode.

See [Layers and Layer Hierarchy](#4.2) for details.

Sources: [src/doc/layer.h](), [src/doc/layer_image.h](), [src/doc/layer_tilemap.h](), [src/app/script/layer_class.cpp]()

### Frame (doc::frame_t)

Frames are represented by `frame_t` (a typedef for `int`). Each frame has a duration in milliseconds and can contain multiple cels (one per layer). Frame numbering is zero-based.

See [Frames, Tags, and Animation](#4.4) for details.

Sources: [src/doc/frame.h](), [src/app/ui/editor/editor.cpp:418-440]()

### Cel (doc::Cel)

`Cel` represents the intersection of a specific layer and frame. Each cel has:
- Position (x, y offset from sprite origin)
- Opacity (0-255)
- Reference to an `Image` containing pixel data
- Optional z-index for depth ordering

Cels can be linked across frames to share the same image data.

See [Cels and Images](#4.3) for details.

Sources: [src/doc/cel.h](), [src/doc/cel.cpp](), [src/app/script/cel_class.cpp]()

### Image (doc::Image)

`Image` stores raw pixel data in one of three formats:
- RGB (32 bits per pixel)
- Grayscale (16 bits per pixel) 
- Indexed (8 bits per pixel)

Images are reference-counted and can be shared between cels. The `Image` class provides pixel-level access and manipulation methods.

See [Cels and Images](#4.3) for details.

Sources: [src/doc/image.h](), [src/doc/image.cpp](), [src/app/script/image_class.cpp]()

### Palette (doc::Palette)

`Palette` contains an ordered collection of colors (RGBA values). Indexed-color sprites reference palette entries by index. Each frame can have its own palette, enabling palette animation.

See [Palettes and Color Management](#4.5) for details.

Sources: [src/doc/palette.h](), [src/doc/palette.cpp](), [src/app/script/palette_class.cpp]()

## Cel-Layer-Frame Relationship

The key relationship in the document model is how layers, frames, and cels intersect. A cel exists at the intersection of a specific layer and frame:

**Layer-Frame-Cel Intersection Model**

```mermaid
graph TD
    Sprite["doc::Sprite"]
    
    subgraph "Layer Tree"
        Root["LayerGroup (root)"]
        L1["Layer 'Background'"]
        L2["Layer 'Character'"]
        L3["LayerGroup 'Effects'"]
        L4["Layer 'Particles'"]
    end
    
    subgraph "Frame Timeline"
        F0["Frame 0\n100ms"]
        F1["Frame 1\n100ms"]
        F2["Frame 2\n150ms"]
    end
    
    subgraph "Cels (Layer+Frame Intersections)"
        C00["Cel(L1,F0)\nImage*\npos:(0,0)"]
        C01["Cel(L1,F1)\nlinked to C00"]
        C02["Cel(L1,F2)\nlinked to C00"]
        
        C10["Cel(L2,F0)\nImage*\npos:(10,5)"]
        C11["Cel(L2,F1)\nImage*\npos:(12,5)"]
        C12["Cel(L2,F2)\nImage*\npos:(14,5)"]
        
        C40["Cel(L4,F1)\nImage*\npos:(0,0)"]
    end
    
    Sprite --> Root
    Root --> L1
    Root --> L2
    Root --> L3
    L3 --> L4
    
    Sprite --> F0
    Sprite --> F1
    Sprite --> F2
    
    L1 -.frame 0.-> C00
    L1 -.frame 1.-> C01
    L1 -.frame 2.-> C02
    
    L2 -.frame 0.-> C10
    L2 -.frame 1.-> C11
    L2 -.frame 2.-> C12
    
    L4 -.frame 1.-> C40
```

In code, this relationship is accessed via:
- `Layer::cel(frame_t)` returns the cel at a specific frame
- `Sprite::getCel(Layer*, frame_t)` queries the sprite
- `Cel::layer()` and `Cel::frame()` return the parent layer and frame

Sources: [src/doc/sprite.h](), [src/doc/layer.h](), [src/doc/cel.h]()

## Auxiliary Components

Beyond the core hierarchy, the document model includes auxiliary components for animation, selection, and organization:

| Component | Class | Purpose | Details |
|-----------|-------|---------|---------|
| Tags | `doc::Tag` | Animation segments | Define named frame ranges with loop direction | See [Frames, Tags, and Animation](#4.4) |
| Slices | `doc::Slice` | Region markers | Define named rectangular regions per frame | See [Sprite Structure](#4.1) |
| Tilesets | `doc::Tileset` | Tile collections | Store reusable tile images for tilemaps | See [Tilemap Support](#4.6) |
| Mask | `doc::Mask` | Selection | Defines selected pixels as a bitmap | See [Selection System](#5.6) |
| Grid | `doc::Grid` | Snap guides | Defines grid for snapping and tile alignment | See [Sprite Structure](#4.1) |
| User Data | `doc::UserData` | Metadata | Custom text and color attached to objects | All `WithUserData` objects |

Sources: [src/doc/tag.h](), [src/doc/slice.h](), [src/doc/tileset.h](), [src/doc/mask.h](), [src/doc/grid.h](), [src/doc/user_data.h]()

## Accessing Document Data

Document data is accessed through several patterns depending on context:

### Site Pattern

`app::Site` is the primary way to access the current editing context:

```mermaid
graph LR
    Context["app::Context"] --> Site["app::Site"]
    
    Site --> Doc["document()"]
    Site --> Sprite["sprite()"]
    Site --> Layer["layer()"]
    Site --> Frame["frame()"]
    Site --> Cel["cel()"]
    Site --> Image["image()"]
    
    Doc -.returns.-> Doc2["Doc*"]
    Sprite -.returns.-> Sprite2["Sprite*"]
    Layer -.returns.-> Layer2["Layer*"]
    Frame -.returns.-> Frame2["frame_t"]
    Cel -.returns.-> Cel2["Cel*"]
    Image -.returns.-> Image2["Image*"]
```

Usage in code:
- `Editor::getSite()` returns the editor's current site
- `Context::activeSite()` returns the active document site
- Commands receive a `Context*` and call `activeSite()`

Sources: [src/app/site.h](), [src/app/ui/editor/editor.cpp:442-478](), [src/app/script/site_class.cpp]()

### Direct Object Access

Individual document objects are accessed via parent references:
- `Sprite::root()` returns the root layer group
- `Layer::cel(frame_t)` returns a cel at a frame
- `Cel::image()` returns the cel's image
- `Sprite::palette(frame_t)` returns the palette at a frame

Sources: [src/doc/sprite.h](), [src/doc/layer.h](), [src/doc/cel.h]()

### Object IDs

All document objects have unique `ObjectId` values obtained via `id()`. These IDs are used for:
- Undo/redo tracking
- Object lookup via `doc::get<T>(ObjectId)`
- Script API references

Sources: [src/doc/object.h](), [src/doc/object_id.h]()

## Document Modification

All modifications to document objects must be wrapped in transactions for undo/redo support:

**Transaction-Based Modification Pattern**

```mermaid
graph TD
    UI["UI Action or Command"] --> Tx["Tx (Transaction)"]
    
    Tx --> Cmd1["cmd::SetLayerName"]
    Tx --> Cmd2["cmd::AddCel"]
    Tx --> Cmd3["cmd::ClearImage"]
    Tx --> Cmd4["cmd::SetPalette"]
    
    Cmd1 --> Execute["execute()"]
    Cmd2 --> Execute
    Cmd3 --> Execute
    Cmd4 --> Execute
    
    Execute --> DocModel["Document Model\n(Sprite, Layer, Cel, Image)"]
    
    Tx --> Commit["commit()"]
    Commit --> DocUndo["DocUndo\n(Undo Stack)"]
    
    DocUndo --> Undo["undo()"]
    DocUndo --> Redo["redo()"]
    
    Undo --> Revert["cmd::undo()"]
    Redo --> Reapply["cmd::redo()"]
    
    Revert --> DocModel
    Reapply --> DocModel
```

Key classes:
- `app::Tx`: RAII transaction wrapper that auto-commits on success
- `app::Transaction`: Underlying transaction that collects commands
- `app::DocUndo`: Manages undo/redo stack
- `cmd::*`: Individual undoable commands in `src/app/cmd/`

Example usage pattern:
```cpp
Tx tx(context, "Change Layer Name");
tx(new cmd::SetLayerName(layer, newName));
tx.commit();
```

Sources: [src/app/tx.h](), [src/app/transaction.h](), [src/app/doc_undo.h](), [src/app/cmd/]()

## Memory Management and Ownership

The document model uses several ownership patterns:

### Object Lifetime

- `doc::Object` subclasses are heap-allocated with manual lifetime management
- `Doc` owns its `Sprite` and deletes it on destruction
- `Sprite` owns its root `LayerGroup`, all `Palette` instances, and collections
- `Layer` instances are owned by their parent `LayerGroup`
- `Cel` instances are owned by their parent `Layer`
- `Image` instances use reference counting via `ImageRef`

### Reference Counting

`Image` objects use `base::Ref<Image>` (typedef `ImageRef`) for reference counting:
- Multiple cels can share the same image (linked cels)
- Images are deleted when the last reference is released
- This enables efficient storage of static frames

### Object Identity

Every `doc::Object` has a unique `ObjectId` assigned on creation:
- IDs persist across undo/redo operations
- Used for object lookup via `doc::get<T>(ObjectId)`
- Used in scripting API to maintain references

Sources: [src/doc/object.h](), [src/doc/image_ref.h](), [src/doc/object_id.h](), [src/app/doc.cpp]()

## Integration with Other Systems

The document model integrates with several other major systems in Aseprite:

### Editor System

The `Editor` class maintains references to document model objects and tracks the current editing state:

```cpp
class Editor {
  Doc* m_document;
  Sprite* m_sprite;
  Layer* m_layer;
  frame_t m_frame;
  // ...
};
```

The editor calls `getSite()` to package these into a `Site` object for commands and operations.

See [Editor Widget](#3.1) for details on the editor system.

Sources: [src/app/ui/editor/editor.h:429-432](), [src/app/ui/editor/editor.cpp:442-478]()

### Rendering System

`render::Render` traverses the document model to composite the final image:
1. Iterates through visible layers in the sprite
2. For each layer, gets the cel at the current frame
3. Composites each cel's image using layer blend mode and opacity
4. Applies onionskin, tiled mode, and other effects

See [Editor and Drawing Pipeline](#2) for the rendering flow.

Sources: [src/render/render.h](), [src/render/render.cpp]()

### Scripting API

The Lua scripting engine exposes the document model through wrapper classes:
- `Sprite` wraps `doc::Sprite`
- `Layer` wraps `doc::Layer`
- `Cel` wraps `doc::Cel`
- `Image` wraps `doc::Image`
- `Palette` wraps `doc::Palette`

Each wrapper stores the `ObjectId` and retrieves the object via `doc::get<T>()`.

See [Scripting System](#7) for the complete API.

Sources: [src/app/script/sprite_class.cpp](), [src/app/script/layer_class.cpp](), [src/app/script/cel_class.cpp](), [src/app/script/image_class.cpp](), [src/app/script/palette_class.cpp]()

### File I/O System

The ASE file format directly mirrors the document model structure with chunk types for layers, cels, palettes, tags, etc. The `AseFormat` class reads and writes these chunks to reconstruct the document model.

See [File I/O System](#6) for file format details.

Sources: [src/app/file/ase_format.cpp]()

### Transformation System

When users transform selections, `PixelsMovement` manages the transformation of image data:
- Stores original image and mask
- Applies `Transformation` (translate, rotate, scale, skew)
- Generates preview via `ExtraCel`
- Commits changes back to document via transaction

See [Pixel Movement and Transformation](#5.5) for details.

Sources: [src/app/ui/editor/pixels_movement.h](), [src/app/ui/editor/pixels_movement.cpp](), [src/app/transformation.h]()

## Summary

The Document Model is the backbone of Aseprite's sprite editing capabilities, providing a flexible and comprehensive structure for managing pixel art and animation data. By organizing data in a hierarchical manner with clear relationships, it enables efficient editing, rendering, and file I/O operations.

Sources: [src/doc/CMakeLists.txt](https://github.com/aseprite/aseprite/blob/main/src/doc/CMakeLists.txt), [src/app/ui/editor/pixels_movement.h](https://github.com/aseprite/aseprite/blob/main/src/app/ui/editor/pixels_movement.h), [src/app/crash/read_document.cpp](https://github.com/aseprite/aseprite/blob/main/src/app/crash/read_document.cpp), [src/app/crash/write_document.cpp](https://github.com/aseprite/aseprite/blob/main/src/app/crash/write_document.cpp)

---

