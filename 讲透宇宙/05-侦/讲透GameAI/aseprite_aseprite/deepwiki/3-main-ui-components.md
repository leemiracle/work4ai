<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 3 Main UI Components · fetched 2026-11-12 -->

# Main UI Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/editor/editor.cpp
- src/app/ui/editor/editor.h
- src/app/ui/editor/editor_state.h
- src/app/ui/editor/moving_pixels_state.cpp
- src/app/ui/editor/moving_pixels_state.h
- src/app/ui/editor/pixels_movement.cpp
- src/app/ui/editor/pixels_movement.h
- src/app/ui/editor/standby_state.cpp
- src/app/ui/editor/standby_state.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h

</details>



This document provides an overview of Aseprite's primary application UI elements: the Editor, Timeline, ColorBar, ContextBar, and StatusBar. These components form the main interface through which users interact with sprites and documents.

For detailed information about the UI framework that underpins these components (event handling, widget hierarchy, rendering), see [UI Framework](#2). For information about document data structures (sprites, layers, frames), see [Document Model](#4).

## Overview

Aseprite's main UI consists of five primary components that work together to provide sprite editing functionality:

- **Editor** (`Editor`) - The canvas widget where sprites are displayed and edited
- **Timeline** (`Timeline`) - Frame and layer management interface
- **ColorBar** (`ColorBar`) - Color and tile palette selection
- **ContextBar** - Tool-specific settings and controls (detailed in [Context Bar and Tool Settings](#3.4))
- **StatusBar** (`StatusBar`) - Contextual information display

These components communicate through the observer pattern, watching changes to the active document, site (layer/frame), and editor state.

Sources: [src/app/ui/editor/editor.h:79-83](), [src/app/ui/timeline/timeline.h:69-78](), [src/app/ui/color_bar.h:50-55](), [src/app/ui/status_bar.h:47-49]()

## Main UI Component Architecture

```mermaid
graph TB
    subgraph "Application Layer"
        App["App"]
        UIContext["UIContext<br/>(Active Site Management)"]
        MainWindow["MainWindow"]
    end
    
    subgraph "Main UI Components"
        Editor["Editor<br/>app::Editor"]
        Timeline["Timeline<br/>app::Timeline"]
        ColorBar["ColorBar<br/>app::ColorBar"]
        ContextBar["ContextBar<br/>app::ContextBar"]
        StatusBar["StatusBar<br/>app::StatusBar"]
    end
    
    subgraph "Document Layer"
        Doc["Doc"]
        Sprite["Sprite"]
        Layer["Layer"]
        Frame["frame_t"]
    end
    
    subgraph "UI Framework"
        Manager["ui::Manager<br/>(Event Loop)"]
        Widget["ui::Widget"]
        View["ui::View<br/>(Scrolling)"]
    end
    
    MainWindow -->|contains| Editor
    MainWindow -->|contains| Timeline
    MainWindow -->|contains| ColorBar
    MainWindow -->|contains| ContextBar
    MainWindow -->|contains| StatusBar
    
    Editor -->|observes| Doc
    Timeline -->|observes| Doc
    Timeline -->|observes| Editor
    ColorBar -->|observes| Doc
    StatusBar -->|observes| Doc
    
    Editor -->|displays| Sprite
    Timeline -->|modifies| Layer
    Timeline -->|modifies| Frame
    
    UIContext -->|tracks active| Editor
    UIContext -->|tracks active| Layer
    UIContext -->|tracks active| Frame
    
    Manager -->|dispatches events to| Editor
    Manager -->|dispatches events to| Timeline
    Manager -->|dispatches events to| ColorBar
    
    Widget <|-- Editor
    Widget <|-- Timeline
    Widget <|-- ColorBar
    Widget <|-- StatusBar
    
    View -->|scrolls| Editor
    View -->|scrolls| Timeline
```

**Main UI Component Relationships**

This diagram shows how the five main UI components fit into Aseprite's architecture. Each component inherits from `ui::Widget` and observes document changes, while `UIContext` coordinates the active site (document, sprite, layer, frame) across all components.

Sources: [src/app/ui/editor/editor.h:79-83](), [src/app/ui/timeline/timeline.h:69-78](), [src/app/ui/color_bar.h:50-55](), [src/app/ui/status_bar.h:47-49](), [src/app/ui/editor/editor.cpp:144-216]()

## Editor Widget

The `Editor` class ([src/app/ui/editor/editor.h:79-83]()) is the central canvas widget where sprite content is rendered and edited. It manages:

- **Rendering**: Sprite display with zoom, tiled mode, onionskin, and grid overlays
- **State Machine**: Delegates user interaction to `EditorState` subclasses (see [Editor Widget](#3.1))
- **View Management**: Scroll position, zoom level, and viewport bounds
- **Tool Integration**: Coordinates with active tool and drawing states

Key class members:

| Member | Type | Purpose |
|--------|------|---------|
| `m_state` | `EditorStatePtr` | Current interaction state (standby, drawing, moving pixels, etc.) |
| `m_document` | `Doc*` | Active document being edited |
| `m_sprite` | `Sprite*` | Active sprite in the editor |
| `m_layer` | `Layer*` | Active layer |
| `m_frame` | `frame_t` | Active frame |
| `m_proj` | `render::Projection` | Zoom and pixel ratio settings |
| `m_brushPreview` | `BrushPreview` | Brush cursor preview |

The editor uses a **state machine pattern** where `EditorState` subclasses handle specific interaction modes:
- `StandbyState` - Default idle state
- `DrawingState` - Active drawing with tools
- `MovingPixelsState` - Transforming selection
- `ScrollingState` - Panning the view
- `ZoomingState` - Zooming with mouse

Sources: [src/app/ui/editor/editor.h:79-240](), [src/app/ui/editor/editor.cpp:144-216](), [src/app/ui/editor/standby_state.h:28-85]()

## Timeline Component

```mermaid
graph TB
    subgraph "Timeline Widget"
        Timeline["Timeline<br/>app::Timeline"]
        AniControls["AniControls<br/>(Play Controls)"]
        Range["Range<br/>view::Range"]
        TimelineAdapter["TimelineAdapter<br/>view::TimelineAdapter"]
    end
    
    subgraph "Timeline State Machine"
        State["State<br/>(enum)"]
        StateStandby["STATE_STANDBY"]
        StateSelecting["STATE_SELECTING_CELS"]
        StateMoving["STATE_MOVING_RANGE"]
        StateResizingTag["STATE_RESIZING_TAG_LEFT/RIGHT"]
        
        State -->|one of| StateStandby
        State -->|one of| StateSelecting
        State -->|one of| StateMoving
        State -->|one of| StateResizingTag
    end
    
    subgraph "Hit Testing"
        Hit["Hit Structure"]
        HitPart["part: PART_CEL, PART_LAYER, PART_TAG, etc."]
        HitLayer["layer: layer_t"]
        HitFrame["frame: col_t"]
        
        Hit -->|contains| HitPart
        Hit -->|contains| HitLayer
        Hit -->|contains| HitFrame
    end
    
    subgraph "Data Structures"
        Row["Row<br/>(Layer Display)"]
        DrawCelData["DrawCelData<br/>(Cel Iteration)"]
    end
    
    Timeline -->|contains| AniControls
    Timeline -->|maintains| Range
    Timeline -->|uses| TimelineAdapter
    Timeline -->|current state| State
    Timeline -->|performs| Hit
    Timeline -->|renders with| Row
    Timeline -->|renders with| DrawCelData
    
    TimelineAdapter -->|converts| VirtualFrames["Virtual Frames<br/>(UI)"]
    TimelineAdapter -->|to/from| RealFrames["Real Frames<br/>(Sprite)"]
```

**Timeline Architecture**

The `Timeline` class ([src/app/ui/timeline/timeline.h:69-78]()) provides frame and layer management through a complex hit-testing and state machine system. It uses `view::TimelineAdapter` to convert between virtual UI frames and real sprite frames.

Sources: [src/app/ui/timeline/timeline.h:69-207](), [src/app/ui/timeline/timeline.cpp:229-283]()

### Timeline Key Features

- **Frame/Layer Selection**: Supports range selection with `view::Range` containing selected layers and frames
- **Drag and Drop**: Move or copy cels, layers, and frames with state-based tracking
- **Tag Visualization**: Displays animation tags with band layout and collision detection
- **Cel Drawing**: Optimized rendering with `DrawCelData` structure for linked cel detection

Key state values ([src/app/ui/timeline/timeline.cpp:78-111]()):

| State | Purpose |
|-------|---------|
| `STATE_STANDBY` | Default state, waiting for input |
| `STATE_SELECTING_LAYERS` | Dragging to select multiple layers |
| `STATE_SELECTING_FRAMES` | Dragging to select multiple frames |
| `STATE_SELECTING_CELS` | Dragging to select cel range |
| `STATE_MOVING_RANGE` | Drag-and-drop operation in progress |
| `STATE_MOVING_TAG` | Repositioning an animation tag |
| `STATE_RESIZING_TAG_LEFT/RIGHT` | Adjusting tag boundaries |

Sources: [src/app/ui/timeline/timeline.cpp:78-111](), [src/app/ui/timeline/timeline.h:87-111]()

## ColorBar and Palette Management

```mermaid
graph TB
    subgraph "ColorBar Component"
        ColorBar["ColorBar<br/>app::ColorBar"]
        PaletteView["PaletteView<br/>Palette Display"]
        TilesView["PaletteView<br/>Tileset Display"]
        
        FgColor["m_fgColor<br/>ColorButton"]
        BgColor["m_bgColor<br/>ColorButton"]
        FgTile["m_fgTile<br/>TileButton"]
        BgTile["m_bgTile<br/>TileButton"]
        
        Selector["Color Selector"]
        Spectrum["ColorSpectrum"]
        Wheel["ColorWheel"]
        TintShadeTone["ColorTintShadeTone"]
    end
    
    subgraph "Adapter Pattern"
        AbstractAdapter["AbstractPaletteViewAdapter"]
        PaletteAdapter["PaletteViewAdapter<br/>(doc::Palette)"]
        TilesetAdapter["TilesetViewAdapter<br/>(doc::Tileset)"]
        
        AbstractAdapter <|-- PaletteAdapter
        AbstractAdapter <|-- TilesetAdapter
    end
    
    subgraph "Mode Management"
        TilemapMode["TilemapMode<br/>m_tilemapMode"]
        Pixels["Pixels<br/>(Edit Colors)"]
        Tiles["Tiles<br/>(Edit Tile Indices)"]
        
        TilemapMode -->|one of| Pixels
        TilemapMode -->|one of| Tiles
    end
    
    ColorBar -->|contains| PaletteView
    ColorBar -->|contains| TilesView
    ColorBar -->|contains| FgColor
    ColorBar -->|contains| BgColor
    ColorBar -->|contains| FgTile
    ColorBar -->|contains| BgTile
    ColorBar -->|switches between| Selector
    
    Selector -->|can be| Spectrum
    Selector -->|can be| Wheel
    Selector -->|can be| TintShadeTone
    
    PaletteView -->|uses| PaletteAdapter
    TilesView -->|uses| TilesetAdapter
    
    ColorBar -->|tracks| TilemapMode
    TilemapMode -->|shows| PaletteView
    TilemapMode -->|or shows| TilesView
```

**ColorBar Architecture**

The `ColorBar` ([src/app/ui/color_bar.h:50-55]()) manages both color palette and tileset selection. It uses the adapter pattern through `AbstractPaletteViewAdapter` to allow `PaletteView` to display either colors or tiles.

Sources: [src/app/ui/color_bar.h:50-160](), [src/app/ui/color_bar.cpp:142-381](), [src/app/ui/palette_view.cpp:64-92]()

### ColorBar Components

**Color Buttons** ([src/app/ui/color_bar.cpp:158-159]()):
- `m_fgColor` / `m_bgColor` - Foreground and background color selection
- `ColorButton` class allows picking colors from display or screen
- Emits `BeforeChange` and `Change` signals on color modification

**Palette View** ([src/app/ui/palette_view.h:78-82]()):
- Reusable widget for displaying and selecting from a palette
- Supports edit mode with drag-and-drop reordering
- `PaletteViewDelegate` interface for notifications
- Adapter pattern allows showing either `doc::Palette` or `doc::Tileset`

**Mode Switching** ([src/app/ui/color_bar.cpp:539-605]()):
- `TilemapMode::Pixels` - Edit pixel colors
- `TilemapMode::Tiles` - Edit tile indices for tilemap layers
- `TilesetMode` - Controls how new tiles are added (Manual/Auto/Stack)

Sources: [src/app/ui/color_bar.cpp:142-381](), [src/app/ui/palette_view.h:78-151](), [src/app/ui/color_button.cpp:47-69]()

## StatusBar Component

The `StatusBar` class ([src/app/ui/status_bar.h:47-49]()) displays contextual information about the current tool, sprite position, colors, and application state.

**Indicators System** ([src/app/ui/status_bar.cpp:65-561]()):
- Dynamic indicator widgets created on-demand
- `TextIndicator` - Displays formatted text (position, size, frame info)
- `IconIndicator` - Shows icons (tool, backup status)
- `ColorIndicator` - Shows color swatches
- `TileIndicator` - Shows tile preview

**Key Methods**:

| Method | Purpose |
|--------|---------|
| `setStatusText()` | Display temporary message with timeout |
| `showTip()` | Show user tips and notifications |
| `showColor()` | Display color information with preview |
| `showTile()` | Display tile information with preview |
| `updateFromEditor()` | Sync with active editor state |

The status bar uses an **incremental update system** ([src/app/ui/status_bar.cpp:277-343]()) where indicators are reused between updates to avoid widget recreation and layout thrashing.

Sources: [src/app/ui/status_bar.h:47-105](), [src/app/ui/status_bar.cpp:65-561]()

## Inter-Component Communication

The main UI components communicate through several patterns:

### Observer Pattern

All main components implement observer interfaces to watch for changes:

```mermaid
graph LR
    subgraph "Observable"
        Doc["Doc<br/>(Document)"]
        Editor["Editor"]
        UIContext["UIContext<br/>(Active Site)"]
    end
    
    subgraph "Observers"
        Timeline["Timeline<br/>DocObserver<br/>EditorObserver<br/>ContextObserver"]
        ColorBar["ColorBar<br/>ContextObserver<br/>DocObserver"]
        StatusBar["StatusBar<br/>ContextObserver<br/>DocObserver"]
    end
    
    Doc -->|notifies| Timeline
    Doc -->|notifies| ColorBar
    Doc -->|notifies| StatusBar
    
    Editor -->|notifies| Timeline
    Editor -->|notifies| StatusBar
    
    UIContext -->|notifies| Timeline
    UIContext -->|notifies| ColorBar
    UIContext -->|notifies| StatusBar
```

**Observer Pattern Usage**

Components observe document changes, editor state changes, and active site changes to stay synchronized.

Sources: [src/app/ui/timeline/timeline.h:69-78](), [src/app/ui/color_bar.h:50-55](), [src/app/ui/status_bar.h:47-49]()

### Active Site Coordination

`UIContext` maintains the active `Site` which contains:
- Active document (`Doc*`)
- Active sprite (`Sprite*`)
- Active layer (`Layer*`)
- Active frame (`frame_t`)
- Selected range (`view::Range`)

When the user changes the layer or frame in the Timeline, it calls `Editor::setLayer()` or `Editor::setFrame()`, which triggers `UIContext::notifyActiveSiteChanged()`, updating all observers.

Sources: [src/app/ui/timeline/timeline.cpp:445-468](), [src/app/ui/timeline/timeline.cpp:470-513](), [src/app/ui/editor/editor.cpp:365-416]()

### Signal-Based Communication

Components emit signals for loosely-coupled communication:

| Component | Signal | Purpose |
|-----------|--------|---------|
| `ColorBar` | `ChangeSelection` | Palette selection changed |
| `PaletteView` | `FocusOrClick` | User interacted with palette |
| `ColorButton` | `BeforeChange` / `Change` | Color is about to change / changed |
| `Timeline` | (via observers) | Range selection changed |

Sources: [src/app/ui/color_bar.h:135](), [src/app/ui/palette_view.cpp:373-374](), [src/app/ui/color_button.cpp:90-107]()

## UI Layout and Docking

Each main component implements the `Dockable` interface ([src/app/ui/color_bar.h:129-133]()) to specify where it can be docked:

- **Editor**: Typically center/main area (not dockable)
- **Timeline**: Can dock at `TOP | BOTTOM | LEFT | RIGHT | EXPANSIVE`
- **ColorBar**: Can dock at `LEFT | RIGHT | EXPANSIVE`
- **StatusBar**: Typically bottom (can dock at `TOP | BOTTOM | LEFT | RIGHT`)

The UI framework's `View` class ([src/app/ui/editor/editor.cpp:507-588]()) manages scrolling for components like the Editor and Timeline, while `ui::Manager` handles top-level layout and event dispatch.

Sources: [src/app/ui/color_bar.h:129-133](), [src/app/ui/status_bar.h:128-132](), [src/app/ui/timeline/timeline.h:162-166]()

---

