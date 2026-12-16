# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h
- third_party/CMakeLists.txt

</details>



Aseprite is a pixel art editor and animation tool. The codebase is written primarily in C++ and organized as a layered architecture with clear separation between the UI framework, document model, drawing tools, and platform abstraction. The application uses a custom UI library, supports Lua scripting, handles multiple image formats, and provides advanced pixel-art specific features like tilemap editing, palette management, and animation timeline controls.

For detailed information about the high-level architecture and design patterns, see [Architecture](#1.1). For information about how the project is built and how XML/INI configurations are converted to C++ code, see [Build System and Code Generation](#1.2). For details on how user preferences, UI text, and keyboard shortcuts are managed, see [Configuration System](#1.3).

## Repository Structure

The Aseprite repository follows a modular structure where subsystems are separated into distinct directories:

```
aseprite/
├── src/
│   ├── app/           # Main application logic
│   ├── ui/            # Custom UI framework
│   ├── doc/           # Document model (Sprite, Layer, Cel, Image)
│   ├── render/        # Rendering engine
│   ├── filters/       # Image filters and effects
│   ├── dio/           # Document I/O for .aseprite format
│   └── ...
├── data/
│   ├── strings/       # Internationalization (en.ini, etc.)
│   ├── gui.xml        # Keyboard shortcuts and menu definitions
│   ├── pref.xml       # Preferences schema
│   └── extensions/    # Default theme and extensions
├── third_party/       # External dependencies
└── laf/               # Low-level abstraction framework
```

The `src/` directory contains the core application modules. The `data/` directory holds configuration files and resources that are processed at build time. The `third_party/` directory contains vendored dependencies like libpng, zlib, and others. The `laf/` subdirectory provides OS abstraction for window management, graphics, and input handling.

Sources: [CMakeLists.txt:1-267](), [src/CMakeLists.txt:1-267](), [.gitmodules:1-50]()

## Application Entry Point and Core Classes

The application entry point is defined in `src/main/main.cpp`. The main class hierarchy starts with `app::App`, which initializes the UI system via `ui::Manager` and manages the document collection.

### Application Lifecycle Diagram

```mermaid
graph TB
    main["main.cpp::main()"]
    App["app::App"]
    Manager["ui::Manager"]
    MainWindow["app::MainWindow"]
    UIContext["app::UIContext"]
    Docs["app::Docs"]
    
    main -->|"creates and runs"| App
    App -->|"initializes"| Manager
    App -->|"creates"| MainWindow
    App -->|"manages"| UIContext
    App -->|"tracks"| Docs
    
    Manager -->|"contains"| MainWindow
    UIContext -->|"provides active"| Docs
    Docs -->|"holds collection of"| Doc["app::Doc"]
    Doc -->|"contains"| Sprite["doc::Sprite"]
```

The `ui::Manager` class is responsible for the event loop, message dispatch, and widget hierarchy management. It processes OS events from `os::EventQueue`, converts them to UI messages, and dispatches them to widgets. The manager maintains references to the focused widget, mouse widget, and capture widget.

Sources: [src/app/app.cpp](), [src/ui/manager.cpp:1-1100](), [src/ui/manager.h:1-200]()

## Major Subsystems

Aseprite is organized into several major subsystems that work together:

### Subsystem Overview Diagram

```mermaid
graph LR
    subgraph "UI Layer"
        Manager["ui::Manager<br/>Event Loop"]
        Editor["app::Editor<br/>Canvas Widget"]
        Timeline["app::Timeline<br/>Frame/Layer UI"]
        ColorBar["app::ColorBar<br/>Palette UI"]
    end
    
    subgraph "Application Layer"
        App["app::App<br/>Application Core"]
        Context["app::Context<br/>Document Manager"]
        Commands["app::Commands<br/>Command Registry"]
    end
    
    subgraph "Document Layer"
        Doc["app::Doc"]
        Sprite["doc::Sprite"]
        Layer["doc::Layer"]
        Cel["doc::Cel"]
        Image["doc::Image"]
    end
    
    subgraph "Tools Layer"
        ToolLoop["tools::ToolLoop<br/>Drawing Operation"]
        Ink["tools::Ink<br/>Blending Mode"]
        Controller["tools::Controller<br/>Input Handler"]
    end
    
    Manager -->|"dispatches messages to"| Editor
    Manager -->|"contains"| Timeline
    Manager -->|"contains"| ColorBar
    
    App -->|"uses"| Context
    App -->|"initializes"| Manager
    Context -->|"tracks"| Doc
    Commands -->|"execute on"| Context
    
    Editor -->|"displays"| Sprite
    Editor -->|"creates"| ToolLoop
    
    Doc -->|"contains"| Sprite
    Sprite -->|"contains"| Layer
    Layer -->|"contains"| Cel
    Cel -->|"references"| Image
    
    ToolLoop -->|"uses"| Ink
    ToolLoop -->|"uses"| Controller
```

Sources: [src/app/app.cpp](), [src/ui/manager.cpp:1-100](), [src/app/context.cpp](), [src/app/doc.cpp]()

### UI Framework

The UI framework is a custom widget toolkit located in `src/ui/`. Key classes include:

- **`ui::Manager`**: Central event loop and message dispatcher. Manages the widget tree, input focus, mouse capture, and rendering.
- **`ui::Widget`**: Base class for all UI components. Handles layout, events, painting, and parent-child relationships.
- **`ui::Window`**: Top-level container widget that can be moved, resized, and closed.
- **`ui::Message`**: Base class for all UI messages (mouse, keyboard, paint, etc.).

The manager runs a three-phase event loop:
1. **Event Collection**: Convert OS events to UI messages via `generateMessagesFromOSEvents()`
2. **Message Dispatch**: Send messages to appropriate widgets via `dispatchMessages()`
3. **Rendering**: Invalidate dirty regions, generate paint messages, and flip displays via `flushRedraw()`

Sources: [src/ui/manager.cpp:348-450](), [src/ui/widget.cpp:1-100](), [src/ui/message.cpp:1-50]()

### Document Model

The document model represents the sprite data structure. The core hierarchy is:

- **`app::Doc`**: Top-level document container with undo/redo history
- **`doc::Sprite`**: Root sprite object containing dimensions, color mode, pixel ratio, frames, layers, palettes
- **`doc::Layer`**: Layer hierarchy (regular layers, groups, tilemaps)
- **`doc::Cel`**: Links a Layer, Frame, and Image together at specific coordinates
- **`doc::Image`**: Actual pixel data storage
- **`doc::Palette`**: Color palette (can change per frame in indexed mode)
- **`doc::Tileset`**: Tile definitions for tilemap layers

Sources: [src/app/doc.cpp](), [src/doc/sprite.cpp](), [src/doc/layer.cpp](), [src/doc/cel.cpp]()

### Drawing and Tool System

The drawing system uses a pluggable architecture where tool execution is decomposed into separate components:

- **`tools::ToolLoop`**: Orchestrates a drawing operation from start to finish
- **`tools::ToolLoopManager`**: Manages the tool loop lifecycle and stroke processing
- **`tools::Controller`**: Interprets input (freehand, line, shape, etc.)
- **`tools::Intertwine`**: Generates interpolated points between input samples
- **`tools::PointShape`**: Defines brush shape (circle, square, custom)
- **`tools::Ink`**: Determines pixel blending mode (simple, alpha compositing, shading, etc.)

The `app::Editor` widget uses a state machine pattern with states like `StandbyState`, `DrawingState`, and `MovingPixelsState` to handle different interaction modes.

Sources: [src/tools/tool_loop.cpp](), [src/tools/tool_loop_manager.cpp](), [src/ui/editor/editor.cpp](), [src/ui/editor/drawing_state.cpp]()

## Configuration and Code Generation

Aseprite uses a code generation approach for configuration files. Three key files are processed at build time:

| File | Purpose | Generated Output |
|------|---------|------------------|
| `data/strings/en.ini` | UI text strings | `strings.ini.h`, `command_ids.ini.h` |
| `data/gui.xml` | Keyboard shortcuts and menus | Used at runtime, validated at build |
| `data/pref.xml` | Preferences schema | `pref.xml.h`, `pref.xml.cpp` |
| `data/extensions/aseprite-theme/theme.xml` | Theme definitions | `theme.xml.h` |

The `gen` executable (built from `src/gen/`) reads these files and generates C++ headers and source files. This provides compile-time type safety for preferences, strings, and theme properties.

### Code Generation Flow

```mermaid
graph LR
    GenTool["gen executable<br/>(src/gen/)"]
    
    StringsINI["data/strings/en.ini<br/>UI Text Definitions"]
    GuiXML["data/gui.xml<br/>Shortcuts & Menus"]
    PrefXML["data/pref.xml<br/>Preferences Schema"]
    ThemeXML["theme.xml<br/>Theme Definitions"]
    
    StringsH["strings.ini.h<br/>Generated Strings"]
    CommandH["command_ids.ini.h<br/>Command IDs"]
    PrefH["pref.xml.h<br/>Preferences Types"]
    PrefCPP["pref.xml.cpp<br/>Preferences Impl"]
    ThemeH["theme.xml.h<br/>Theme Constants"]
    
    StringsINI -->|"processed by"| GenTool
    GuiXML -->|"processed by"| GenTool
    PrefXML -->|"processed by"| GenTool
    ThemeXML -->|"processed by"| GenTool
    
    GenTool -->|"generates"| StringsH
    GenTool -->|"generates"| CommandH
    GenTool -->|"generates"| PrefH
    GenTool -->|"generates"| PrefCPP
    GenTool -->|"generates"| ThemeH
    
    AppCode["app-lib<br/>Application Code"]
    StringsH --> AppCode
    CommandH --> AppCode
    PrefH --> AppCode
    PrefCPP --> AppCode
    ThemeH --> AppCode
```

The CMake build system orchestrates this code generation process before compiling the main application.

Sources: [src/app/CMakeLists.txt:6-88](), [CMakeLists.txt:1-50](), [data/strings/en.ini:1-100](), [data/gui.xml:1-100](), [data/pref.xml:1-150]()

## Scripting System

Aseprite includes a Lua scripting engine that provides comprehensive automation capabilities. The scripting system is located in `src/app/script/` and exposes:

- **Document manipulation**: `app::script::SpriteClass`, `app::script::LayerClass`, `app::script::CelClass`, `app::script::ImageClass`
- **UI creation**: `app::script::DialogClass`, `app::script::CanvasWidget`
- **Application control**: `app::script::AppObject` (the global `app` object), command execution, transactions

The `app::script::Engine` class manages the Lua state, registers classes, and provides the bridge between Lua and C++. All document modifications go through transactions to ensure undo/redo support.

Sources: [src/app/script/engine.cpp](), [src/app/script/app_object.cpp](), [src/app/script/sprite_class.cpp]()

## File I/O System

The file I/O system uses a modular architecture where different file formats are handled by `FileFormat` implementations:

- **`app::FileOp`**: Orchestrates load/save operations
- **`app::FileFormat`**: Abstract interface for format handlers
- **`app::FileFormatsManager`**: Registry of available formats
- **`app::FileAbstractImage`**: Provides on-the-fly transformations (scaling, cropping)

Supported formats include: `.aseprite` (native), `.png`, `.gif`, `.webp`, `.jpeg`, `.bmp`, `.tga`, `.psd`, and others. Format implementations are in `src/app/file/`.

Sources: [src/app/file/file.cpp](), [src/app/file/file_format.cpp](), [src/app/CMakeLists.txt:139-163]()

## Build System Overview

Aseprite uses CMake as its build system. The main build process:

1. Configure dependencies (zlib, libpng, giflib, etc.) in `third_party/CMakeLists.txt`
2. Build the `gen` tool from `src/gen/`
3. Run `gen` to process XML/INI configuration files
4. Build core libraries: `doc-lib`, `ui-lib`, `render-lib`, `filters-lib`
5. Build the main `app-lib` library
6. Link the final `aseprite` executable

The build system supports multiple configurations (Debug, Release, RelWithDebInfo, Profile) and various optional features controlled by CMake options like `ENABLE_SCRIPTING`, `ENABLE_WEBP`, `ENABLE_PSD`, etc.

### Build Dependencies

```mermaid
graph TB
    CMake["CMake Build System"]
    
    ThirdParty["third_party/<br/>External Deps"]
    GenExe["gen<br/>Code Generator"]
    
    ConfigFiles["Configuration Files<br/>*.xml, *.ini"]
    GeneratedCode["Generated C++ Code<br/>*.xml.h, *.xml.cpp"]
    
    CoreLibs["Core Libraries<br/>doc-lib, ui-lib, render-lib"]
    AppLib["app-lib<br/>Main Application Library"]
    Aseprite["aseprite<br/>Executable"]
    
    CMake -->|"builds"| ThirdParty
    CMake -->|"builds"| GenExe
    
    GenExe -->|"processes"| ConfigFiles
    ConfigFiles -->|"generates"| GeneratedCode
    
    ThirdParty --> CoreLibs
    CoreLibs --> AppLib
    GeneratedCode --> AppLib
    
    AppLib --> Aseprite
    ThirdParty --> Aseprite
```

Sources: [CMakeLists.txt:1-100](), [src/CMakeLists.txt:1-50](), [third_party/CMakeLists.txt:1-152](), [src/app/CMakeLists.txt:1-100]()

## Key Design Patterns

The codebase employs several design patterns consistently:

| Pattern | Usage | Example Classes |
|---------|-------|-----------------|
| **Observer** | UI panels observe document/context changes | `app::Timeline`, `app::ColorBar`, `app::StatusBar` |
| **State** | Editor interaction modes | `app::EditorState`, `app::StandbyState`, `app::DrawingState` |
| **Strategy** | Pluggable tool components | `tools::Ink`, `tools::Controller`, `tools::Intertwine` |
| **Command** | User actions with undo/redo | `app::Command`, `app::Cmd` classes in `src/app/cmd/` |
| **Factory** | File format registry | `app::FileFormatsManager` |
| **Singleton** | Application-wide services | `app::App`, `app::Preferences` |

The command pattern is particularly important: all modifying operations on documents are implemented as `app::Cmd` subclasses (in `src/app/cmd/`) that can be undone and redone. The `app::Transaction` class groups multiple commands into an atomic operation.

Sources: [src/app/commands/command.cpp](), [src/app/cmd.cpp](), [src/ui/editor/standby_state.cpp](), [src/tools/ink.cpp]()

## Thread Safety and UI Assertions

The UI system is single-threaded. UI operations must occur on the main thread, which is verified using `assert_ui_thread()` macros throughout the codebase. The manager stores the main thread ID during initialization and validates it on critical operations.

Background operations use the `app::Job` class to perform work on a separate thread while displaying progress UI on the main thread. The `base::concurrent_queue` is used to safely enqueue messages from other threads to the UI thread.

Sources: [src/ui/system.cpp:35-36](), [src/ui/manager.cpp:88-89](), [src/ui/manager.cpp:350-376]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- src/app/ui/editor/editor.cpp
- src/app/ui/editor/editor.h
- src/app/ui/editor/editor_state.h
- src/app/ui/editor/moving_pixels_state.cpp
- src/app/ui/editor/moving_pixels_state.h
- src/app/ui/editor/pixels_movement.cpp
- src/app/ui/editor/pixels_movement.h
- src/app/ui/editor/standby_state.cpp
- src/app/ui/editor/standby_state.h
- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h
- third_party/CMakeLists.txt

</details>



## Purpose and Scope

This page describes Aseprite's high-level architecture, including its layered structure, major subsystems, core design patterns, and how components interact. For details on the build system and code generation from XML/INI files, see [Build System and Code Generation](#1.2). For configuration file structure, see [Configuration System](#1.3).

The architecture follows a clear separation between the UI framework, application logic, and document model, with well-defined patterns for state management, event handling, and extensibility.

## Layered Architecture

Aseprite is organized into three primary architectural layers:

```mermaid
graph TB
    subgraph "UI Layer"
        Manager["ui::Manager<br/>Event Loop & Dispatch"]
        Widget["ui::Widget<br/>Base Component"]
        Window["ui::Window<br/>Top-level Containers"]
        Graphics["ui::Graphics<br/>Rendering Context"]
        Theme["SkinTheme<br/>Visual Styling"]
    end
    
    subgraph "Application Layer"
        App["app::App<br/>Application Singleton"]
        Context["app::Context<br/>Document Management"]
        UIContext["app::UIContext<br/>Active Document State"]
        Commands["app::Commands<br/>Command Registry"]
        Editor["app::Editor<br/>Canvas Widget"]
        Timeline["app::Timeline<br/>Frame/Layer Control"]
    end
    
    subgraph "Document Model Layer"
        Doc["app::Doc<br/>Document Wrapper"]
        Sprite["doc::Sprite<br/>Animation Container"]
        Layer["doc::Layer<br/>Layer Hierarchy"]
        Cel["doc::Cel<br/>Layer+Frame+Image"]
        Image["doc::Image<br/>Pixel Data"]
    end
    
    Manager --> Widget
    Widget --> Theme
    App --> Context
    App --> Commands
    Context --> Doc
    Editor --> Sprite
    Timeline --> Sprite
    Doc --> Sprite
    Sprite --> Layer
    Layer --> Cel
    Cel --> Image
```

**UI Layer**: Provides the windowing system, event handling, widget hierarchy, and rendering infrastructure. Built on the `laf` (Los Alamos Framework) library with abstractions over native OS primitives.

**Application Layer**: Contains domain-specific logic for sprite editing, including the editor canvas, tool system, timeline, and command execution. Bridges the UI layer with the document model.

**Document Model Layer**: Represents the core data structures for sprites, layers, frames, cels, and images. This layer is independent of UI concerns and can be used headlessly.

**Sources**: [src/ui/manager.cpp:1-289](), [src/app/ui/editor/editor.cpp:1-216](), [src/ui/widget.cpp:1-118]()

## Core Subsystems

### Application Core

```mermaid
graph LR
    App["app::App"]
    Context["app::Context"]
    UIContext["app::UIContext"]
    DocView["app::DocView"]
    Doc["app::Doc"]
    
    App -->|"singleton instance"| Context
    Context -->|"manages"| Doc
    UIContext -->|"extends"| Context
    UIContext -->|"tracks active"| DocView
    DocView -->|"wraps"| Doc
```

The application core manages global state and document lifecycle:

- **`app::App`**: Application singleton that initializes subsystems, manages the main window, and coordinates shutdown. Accessible via `App::instance()`.
- **`app::Context`**: Manages the collection of open documents and provides access to the currently active document/site.
- **`app::UIContext`**: Extends `Context` with UI-specific state tracking, including the active editor, layer, frame, and selection.
- **`app::Doc`**: Wrapper around `doc::Sprite` that adds undo/redo, file path tracking, color profile management, and observer notifications.

**Sources**: [src/app/CMakeLists.txt:257-261](), [data/strings/en.ini:1-100]()

### UI Framework (Manager and Event Loop)

```mermaid
graph TB
    OS["OS Event Queue<br/>os::EventQueue"]
    Manager["ui::Manager<br/>generateMessages()"]
    WidgetTree["Widget Hierarchy"]
    Messages["Message Queue"]
    Display["Display Surface"]
    
    OS -->|"OS events"| Manager
    Manager -->|"1. generateMessages()"| Messages
    Manager -->|"2. dispatchMessages()"| WidgetTree
    Manager -->|"3. flushRedraw()"| WidgetTree
    WidgetTree -->|"paint messages"| Display
    Manager -->|"4. flipDisplay()"| Display
```

The `ui::Manager` implements a three-phase event loop:

1. **Event Collection**: `generateMessages()` converts OS events into UI messages and queues them
2. **Message Dispatch**: `dispatchMessages()` routes messages to widgets, which may invalidate regions
3. **Rendering**: `flushRedraw()` generates paint messages for dirty regions, widgets draw to the back buffer, then `flipDisplay()` presents to screen

**Sources**: [src/ui/manager.cpp:348-376](), [src/ui/manager.cpp:186-298]()

### Editor State Machine

```mermaid
graph LR
    Editor["app::Editor"]
    StandbyState["StandbyState<br/>Default Idle"]
    DrawingState["DrawingState<br/>Active Drawing"]
    MovingPixelsState["MovingPixelsState<br/>Transformation"]
    ScrollingState["ScrollingState<br/>Panning"]
    
    Editor -->|"delegates to"| StandbyState
    StandbyState -->|"tool starts"| DrawingState
    StandbyState -->|"selection drag"| MovingPixelsState
    StandbyState -->|"middle mouse"| ScrollingState
    DrawingState -->|"complete"| StandbyState
    MovingPixelsState -->|"commit"| StandbyState
    ScrollingState -->|"release"| StandbyState
```

The `app::Editor` widget delegates mouse/keyboard interaction to an `EditorState` using the State pattern. States are managed in a stack (`m_statesHistory`), allowing states to temporarily push new states and return to previous ones.

Key states:
- **`StandbyState`**: Default state, handles tool selection, symmetry handles, and initial mouse input
- **`DrawingState`**: Created when drawing with painting tools, manages the `ToolLoop`
- **`MovingPixelsState`**: Handles transforming selections (move, rotate, scale, skew)
- **`ScrollingState`** / **`ZoomingState`**: Handle view navigation

**Sources**: [src/app/ui/editor/editor.cpp:268-346](), [src/app/ui/editor/standby_state.cpp:81-114]()

## Major Design Patterns

### Observer Pattern

The observer pattern is extensively used for reactive updates:

| Observable | Observers | Notification Method | Use Case |
|-----------|-----------|-------------------|----------|
| `doc::Sprite` | `app::DocObserver` | `onAddLayer()`, `onRemoveLayer()`, etc. | UI updates when document changes |
| `app::Preferences` | Signal handlers | `AfterChange` signal | Preference changes trigger UI refresh |
| `app::Context` | `app::ContextObserver` | `onActiveSiteChange()` | Track active document/layer/frame |
| `tools::ActiveToolManager` | `tools::ActiveToolObserver` | `onActiveToolChange()` | Update UI when tool changes |

**Sources**: [src/app/ui/editor/editor.cpp:180-215](), [data/pref.xml:1-149]()

### State Pattern

The State pattern is used for managing context-dependent behavior:

**Editor States**: The `app::Editor` uses `EditorState` implementations to handle different interaction modes. Each state overrides methods like `onMouseDown()`, `onMouseMove()`, `onKeyDown()` to provide state-specific behavior.

**Keyboard Contexts**: The `KeyboardShortcuts` system uses `KeyContext` enum to determine which shortcuts are active (e.g., `Normal`, `Selection`, `Transformation`).

**Sources**: [src/app/ui/editor/editor.h:1-50](), [data/gui.xml:1-50]()

### Strategy Pattern

The Strategy pattern enables pluggable algorithms:

**Tool Loop Components**: The `ToolLoop` system decomposes drawing operations into strategies:
- **`Controller`**: Interprets mouse input (e.g., freehand, line, rectangle)
- **`Intertwine`**: Determines how points are connected (e.g., `FirstPoint`, `AsLines`, `AsPixelPerfect`)
- **`PointShape`**: Defines brush shape application (circle, square, custom)
- **`Ink`**: Specifies pixel blending mode (simple, alpha blend, eraser, selection)

```mermaid
graph TB
    ToolLoop["app::ToolLoop"]
    Controller["tools::Controller<br/>Input Interpretation"]
    Intertwine["tools::Intertwine<br/>Stroke Algorithm"]
    PointShape["tools::PointShape<br/>Brush Shape"]
    Ink["tools::Ink<br/>Pixel Blending"]
    
    ToolLoop -->|"uses"| Controller
    ToolLoop -->|"uses"| Intertwine
    ToolLoop -->|"uses"| PointShape
    ToolLoop -->|"uses"| Ink
```

**Sources**: [src/app/ui/editor/editor.cpp:30-36](), [src/app/CMakeLists.txt:584-593]()

### Command Pattern

All user actions are encapsulated as commands:

- **`Command`** base class: Each menu item, keyboard shortcut, or script action is a `Command` subclass
- **`Commands`** registry: Maintains the singleton registry of all commands by ID
- **`Params`**: Commands accept parameters for flexibility (e.g., `Zoom` command with `percentage` param)
- **Undo/Redo**: Commands that modify documents wrap changes in transactions for undo support

**Sources**: [src/app/commands/commands_list.h:1-100](), [data/strings/en.ini:202-500]()

### Factory Pattern

The Factory pattern is used for format handling:

**FileFormat System**: `FileFormatsManager` maintains a registry of `FileFormat` implementations (GIF, PNG, WebP, etc.). Each format registers itself and declares capabilities (read, write, support for layers, animation, etc.).

```mermaid
graph TB
    FileFormatsManager["app::FileFormatsManager"]
    FileFormat["app::FileFormat<br/>Interface"]
    GifFormat["app::GifFormat"]
    PngFormat["app::PngFormat"]
    WebPFormat["app::WebPFormat"]
    
    FileFormatsManager -->|"registry"| FileFormat
    FileFormat <|--.|"implements"| GifFormat
    FileFormat <|--.|"implements"| PngFormat
    FileFormat <|--.|"implements"| WebPFormat
```

**Sources**: [src/app/CMakeLists.txt:140-163](), [CMakeLists.txt:93-96]()

## Document Model Structure

```mermaid
graph TB
    Doc["app::Doc<br/>Document + Undo"]
    Sprite["doc::Sprite<br/>Size, ColorMode, PixelRatio"]
    Layer["doc::Layer<br/>Abstract Base"]
    LayerImage["doc::LayerImage<br/>Raster Layer"]
    LayerGroup["doc::LayerGroup<br/>Folder"]
    LayerTilemap["doc::LayerTilemap<br/>Tilemap Layer"]
    Frame["doc::frame_t<br/>Frame Index"]
    Cel["doc::Cel<br/>Layer + Frame + Position"]
    Image["doc::Image<br/>Pixel Buffer"]
    Palette["doc::Palette<br/>Color Table"]
    
    Doc -->|"contains"| Sprite
    Sprite -->|"has root"| LayerGroup
    LayerGroup -->|"contains"| Layer
    Layer -->|"subclass"| LayerImage
    Layer -->|"subclass"| LayerGroup
    Layer -->|"subclass"| LayerTilemap
    LayerImage -->|"has cels at frames"| Cel
    Cel -->|"references"| Image
    Sprite -->|"has per-frame"| Palette
```

The document model is hierarchical and frame-based:

- **`doc::Sprite`**: Top-level container with dimensions, color mode, pixel ratio, and frames
- **`doc::Layer`**: Abstract base for layer types (image, group, tilemap, reference)
- **`doc::Cel`**: Links a layer, frame, and image together with position and opacity
- **`doc::Image`**: Raw pixel buffer (RGB, Grayscale, Indexed, or Tilemap)
- **`doc::Palette`**: Per-frame color table for indexed mode

**Sources**: [src/app/CMakeLists.txt:269-363]()

## Code Generation and Build System

```mermaid
graph LR
    XML["data/pref.xml<br/>data/gui.xml<br/>data/strings/en.ini"]
    Gen["gen Executable<br/>Code Generator"]
    GeneratedH["Generated .h/.cpp<br/>Type-safe C++ Code"]
    AppLib["app-lib Target"]
    
    XML -->|"input"| Gen
    Gen -->|"generates"| GeneratedH
    GeneratedH -->|"compiled into"| AppLib
```

Aseprite uses declarative configuration files that are converted to C++ code at build time:

- **`data/pref.xml`**: Defines preference types and structure → generates `pref.xml.h` and `pref.xml.cpp`
- **`data/gui.xml`**: Defines keyboard shortcuts and menus → used by `KeyboardShortcuts` at runtime
- **`data/strings/en.ini`**: UI text strings → generates `strings.ini.h` for i18n
- **`data/extensions/aseprite-theme/theme.xml`**: Theme definitions → generates `theme.xml.h`

The `gen` executable parses these files and outputs type-safe C++ code, enabling compile-time validation of configuration references.

**Sources**: [src/app/CMakeLists.txt:1-88](), [src/CMakeLists.txt:75-83](), [data/pref.xml:1-50]()

## Application Lifecycle

### Initialization

```mermaid
sequenceDiagram
    participant Main as main()
    participant App as app::App
    participant Manager as ui::Manager
    participant MainWindow as MainWindow
    participant Context as UIContext
    
    Main->>App: Create instance
    App->>Manager: Create with native window
    Manager->>Manager: Initialize event queue
    App->>MainWindow: Create and initialize
    MainWindow->>Context: Create UIContext
    App->>App: Load preferences
    App->>App: Initialize modules (gui, tools, palette)
    App->>MainWindow: openWindows()
    MainWindow->>Manager: addChild(window)
```

Initialization sequence:
1. `main()` creates the `app::App` singleton
2. `App` creates `ui::Manager` with a native OS window
3. `App` initializes subsystems: GUI, tools, palettes, extensions
4. `App` loads preferences from INI files
5. `MainWindow` is created and opened, containing the main UI layout
6. `Manager::run()` enters the main event loop

**Sources**: [src/app/CMakeLists.txt:257-267](), [src/ui/manager.cpp:192-251]()

### Main Event Loop

The main loop in `Manager::run()` continuously:
1. Waits for OS events or timers
2. Calls `generateMessages()` to convert events to UI messages
3. Calls `dispatchMessages()` to deliver messages to widgets
4. Calls `flushRedraw()` to paint dirty regions
5. Calls `flipAllDisplays()` to present to screen

The loop continues until all top-level windows are closed.

**Sources**: [src/ui/manager.cpp:301-313](), [src/ui/manager.cpp:348-376]()

### Shutdown

On shutdown:
1. Windows are closed, triggering cleanup of their widgets
2. `Manager` destructor removes all message filters and pending messages
3. `App` destructor saves preferences and releases resources
4. Widget destructors propagate through the hierarchy

**Sources**: [src/ui/manager.cpp:254-289]()

## Key Component Interactions

### Drawing Flow

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant DrawingState
    participant ToolLoopImpl
    participant ToolLoopManager
    participant Image
    participant Doc
    
    User->>Editor: Mouse down (with tool)
    Editor->>DrawingState: Create state
    DrawingState->>ToolLoopImpl: Create ToolLoop
    ToolLoopImpl->>ToolLoopManager: Execute loop
    loop Each mouse move
        ToolLoopManager->>Image: Apply brush/ink
        ToolLoopManager->>Editor: Invalidate canvas
    end
    User->>Editor: Mouse up
    ToolLoopManager->>Doc: Commit transaction
    DrawingState->>Editor: Return to StandbyState
```

When the user draws:
1. `Editor` receives mouse input in `StandbyState`
2. `StandbyState` creates a `DrawingState` and pushes it
3. `DrawingState` creates a `ToolLoopImpl` with tool configuration
4. `ToolLoopManager` executes the loop, calling `ToolLoop` methods for each point
5. The `Ink` applies pixels to the `Image` using the `PointShape`
6. On completion, changes are committed to the `Doc` via a transaction

**Sources**: [src/app/ui/editor/standby_state.cpp:116-200](), [src/app/ui/editor/drawing_state.cpp:1-50]()

### Selection Transformation

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant MovingPixelsState
    participant PixelsMovement
    participant Transformation
    participant ExtraCel
    
    User->>Editor: Drag selection
    Editor->>MovingPixelsState: Create state
    MovingPixelsState->>PixelsMovement: Create movement
    PixelsMovement->>ExtraCel: Create preview layer
    loop Mouse move
        User->>MovingPixelsState: Update position/rotation
        MovingPixelsState->>Transformation: Update matrix
        PixelsMovement->>ExtraCel: Render transformed pixels
        MovingPixelsState->>Editor: Invalidate
    end
    User->>MovingPixelsState: Commit (Enter)
    PixelsMovement->>Doc: Apply transformation
    MovingPixelsState->>Editor: Return to StandbyState
```

Selection transformations:
1. User drags a selection, creating `MovingPixelsState`
2. `PixelsMovement` extracts pixels into an `ExtraCel` (preview layer)
3. `Transformation` matrix tracks position, rotation, scale, and skew
4. During interaction, the transformed pixels are rendered in the `ExtraCel`
5. On commit, pixels are stamped back into the document

**Sources**: [src/app/ui/editor/moving_pixels_state.cpp:1-100](), [src/app/ui/editor/pixels_movement.cpp:1-100]()

## Extensibility Points

Aseprite provides several extension mechanisms:

| Extension Point | Mechanism | Example Use |
|----------------|-----------|-------------|
| **Commands** | Subclass `Command` | Custom menu items, shortcuts |
| **Tools** | Tool definitions in data files | Custom drawing tools |
| **File Formats** | Implement `FileFormat` | Import/export new formats |
| **Scripting** | Lua API via `app::script::Engine` | Automation, custom dialogs |
| **Themes** | XML theme definitions | Custom visual styles |
| **Extensions** | Extension packages | Palettes, scripts, dithering matrices |

**Sources**: [src/app/CMakeLists.txt:176-254](), [src/app/extensions.cpp:1-50]()

---

# Page: Build System and Code Generation

# Build System and Code Generation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- third_party/CMakeLists.txt

</details>



The Aseprite build system manages the compilation and linking process for the Aseprite pixel art editor using CMake. A key component is the `gen` tool, which converts declarative XML and INI configuration files into type-safe C++ code at build time. This document explains the CMake build system architecture, the code generation pipeline, and how declarative configurations become compiled code.

## Build System Architecture

The build system is based on CMake, which provides a cross-platform way to configure and generate platform-specific build files.

```mermaid
graph TD
    subgraph "Build System Structure"
        RootCMake["Root CMakeLists.txt"]
        SrcCMake["src/CMakeLists.txt"]
        AppCMake["src/app/CMakeLists.txt"]
        ThirdPartyCMake["third_party/CMakeLists.txt"]
        
        RootCMake --> SrcCMake
        RootCMake --> ThirdPartyCMake
        SrcCMake --> AppCMake
    end
    
    subgraph "Build Outputs"
        BinDir["bin/ directory\n(executables)"]
        LibDir["lib/ directory\n(libraries)"]
        DataDir["bin/data/ directory\n(resources)"]
        
        AppCMake --> AppLib["app-lib target"]
        SrcCMake --> Aseprite["aseprite executable"]
        AppLib --> Aseprite
        Aseprite --> BinDir
        AppLib --> LibDir
    end
    
    subgraph "Third-Party Libraries"
        ThirdPartyCMake --> Libs["Library Targets\n(zlib, libpng, curl, etc.)"]
        Libs --> LibDir
    end

    subgraph "Resource Files"
        DataFiles["data/ directory"]
        DataFiles --> DataDir
    end
```

Sources: [CMakeLists.txt](), [src/CMakeLists.txt](), [src/app/CMakeLists.txt](), [third_party/CMakeLists.txt]()

The build system is organized into several CMake files that handle different aspects of the build process:

1. **Root CMakeLists.txt**: The main entry point that defines project-wide settings, build options, and includes other CMake files.
2. **src/CMakeLists.txt**: Sets compiler flags, adds subdirectories for libraries, and defines the main executable target.
3. **src/app/CMakeLists.txt**: Defines the `app-lib` target, which contains most of Aseprite's functionality.
4. **third_party/CMakeLists.txt**: Manages the building of third-party dependencies.

## Dependency Management

Aseprite uses Git submodules to manage many of its dependencies, which are mostly stored in the `third_party` directory.

```mermaid
graph TD
    subgraph "Dependency Sources"
        Submodules["Git Submodules"]
        SystemLibs["System Libraries"]
    end
    
    subgraph "Configuration Options"
        USE_SHARED["USE_SHARED_* Options"]
        ENABLE["ENABLE_* Options"]
    end
    
    subgraph "Dependency Resolution"
        USE_SHARED --> |false| BuildFromSource["Build from Source"]
        USE_SHARED --> |true| UseSystem["Use System Libraries"]
        
        Submodules --> BuildFromSource
        SystemLibs --> UseSystem
        
        ENABLE --> |Controls which| FeatureDeps["Feature Dependencies"]
    end
    
    subgraph "Build Integration"
        BuildFromSource --> InternalLibs["Internal Library Targets"]
        UseSystem --> LinkedLibs["Linked System Libraries"]
        
        InternalLibs --> AppLib["app-lib Target"]
        LinkedLibs --> AppLib
        FeatureDeps --> AppLib
        
        AppLib --> Aseprite["aseprite Executable"]
    end
```

Sources: [CMakeLists.txt:67-77](), [third_party/CMakeLists.txt:11-27](), [.gitmodules]()

The build system provides options to either use system libraries or build dependencies from source:

| Option | Description |
|--------|-------------|
| `USE_SHARED_ZLIB` | Use system zlib library instead of building from source |
| `USE_SHARED_LIBPNG` | Use system libpng instead of building from source |
| `USE_SHARED_CURL` | Use system curl library instead of building from source |
| `USE_SHARED_GIFLIB` | Use system GIF library instead of building from source |
| `USE_SHARED_FREETYPE` | Use system FreeType library instead of building from source |
| `USE_SHARED_HARFBUZZ` | Use system HarfBuzz library instead of building from source |
| `USE_SHARED_PIXMAN` | Use system Pixman library instead of building from source |
| `USE_SHARED_TINYXML` | Use system TinyXML2 library instead of building from source |
| `USE_SHARED_TINYEXIF` | Use system TinyEXIF library instead of building from source |
| `USE_SHARED_CMARK` | Use system cmark library instead of building from source |

## Build Options and Features

The build system offers numerous compile-time options to customize Aseprite's functionality:

```mermaid
graph TD
    subgraph "Input"
        BuildOptions["Build Configuration"]
    end
    
    subgraph "CMake Options"
        FeatureOptions["Feature Options\n(ENABLE_*)"]
        DependencyOptions["Dependency Options\n(USE_SHARED_*)"]
        PlatformOptions["Platform Options"]
        BuildType["Build Type\n(Debug, Release, etc.)"]
    end
    
    subgraph "Output"
        FeatureSet["Enabled Features"]
        Dependencies["Selected Dependencies"]
        Optimizations["Optimization Level"]
    end
    
    BuildOptions --> FeatureOptions
    BuildOptions --> DependencyOptions
    BuildOptions --> PlatformOptions
    BuildOptions --> BuildType
    
    FeatureOptions --> FeatureSet
    DependencyOptions --> Dependencies
    BuildType --> Optimizations
    PlatformOptions --> FeatureSet
```

Sources: [CMakeLists.txt:67-98](), [src/app/CMakeLists.txt:115-184]()

### Feature Options

| Option | Default | Description |
|--------|---------|-------------|
| `ENABLE_ASEPRITE_EXE` | ON | Build the main Aseprite executable |
| `ENABLE_UPDATER` | ON | Include automatic update checking functionality |
| `ENABLE_SCRIPTING` | ON | Enable Lua scripting support |
| `ENABLE_WEBSOCKET` | ON | Enable WebSocket support for scripting |
| `ENABLE_WEBP` | ON | Enable WebP file format support |
| `ENABLE_PSD` | OFF | Enable experimental PSD file format support |
| `ENABLE_STEAM` | OFF | Compile with Steam integration |
| `ENABLE_TRIAL_MODE` | OFF | Compile the trial version (limited functionality) |
| `ENABLE_TESTS` | OFF | Compile unit tests |
| `ENABLE_BENCHMARKS` | OFF | Compile benchmarks |
| `ENABLE_DEVMODE` | OFF | Compile version for developers |
| `ENABLE_SENTRY` | OFF | Use Sentry SDK to report crashes |

### Build Types

- **Debug**: Full debugging symbols, no optimization
- **Release**: Optimized build, no debugging information
- **RelWithDebInfo**: Optimized build with debugging information
- **Profile**: Special build for profiling (with `-pg` flags on GCC or `/PROFILE` on MSVC)

## The gen Tool

The `gen` executable is the core code generation tool that converts declarative configuration files into type-safe C++ code. It is built as part of the build process (or can be specified via `GEN_EXE` if already available).

Sources: [src/CMakeLists.txt:75-83]()

The `gen` tool is invoked during the CMake configuration phase with different command-line arguments to process different file types:

| Input File | gen Argument | Output File(s) | Purpose |
|------------|--------------|----------------|---------|
| `data/widgets/*.xml` | `--input <file> --widgetid <name>` | `<name>.xml.h` | Generate widget class definitions |
| `data/pref.xml` | `--input <file> --pref-h` | `pref.xml.h` | Generate preference type definitions |
| `data/pref.xml` | `--input <file> --pref-cpp` | `pref.xml.cpp` | Generate preference implementation |
| `data/extensions/aseprite-theme/theme.xml` | `--input <file> --theme` | `theme.xml.h` | Generate theme constants |
| `data/strings/en.ini` | `--input <file> --strings` | `strings.ini.h` | Generate string resource accessors |
| `data/strings/en.ini` | `--input <file> --command-ids` | `command_ids.ini.h` | Generate command ID constants |

Sources: [src/app/CMakeLists.txt:6-78]()

## Code Generation Pipeline

#### Code Generation Pipeline Overview

```mermaid
graph TD
    subgraph "Declarative Configurations"
        WidgetXML["data/widgets/*.xml<br/>UI Widget Definitions"]
        PrefXML["data/pref.xml<br/>Preferences Schema"]
        ThemeXML["data/extensions/aseprite-theme/theme.xml<br/>Theme Definitions"]
        StringsINI["data/strings/en.ini<br/>UI Strings"]
        GuiXML["data/gui.xml<br/>Shortcuts & Menus"]
    end
    
    subgraph "gen Tool Processing"
        GenExe["gen executable"]
        
        WidgetXML -->|"--widgetid"| GenExe
        PrefXML -->|"--pref-h/--pref-cpp"| GenExe
        ThemeXML -->|"--theme"| GenExe
        StringsINI -->|"--strings/--command-ids"| GenExe
    end
    
    subgraph "Generated C++ Code"
        WidgetHeaders["widget.xml.h files<br/>Type-safe widget classes"]
        PrefHeader["pref.xml.h<br/>Preferences struct"]
        PrefImpl["pref.xml.cpp<br/>Preferences impl"]
        ThemeHeader["theme.xml.h<br/>Theme constants"]
        StringsHeader["strings.ini.h<br/>Strings::get() methods"]
        CommandIds["command_ids.ini.h<br/>Command enum"]
        
        GenExe --> WidgetHeaders
        GenExe --> PrefHeader
        GenExe --> PrefImpl
        GenExe --> ThemeHeader
        GenExe --> StringsHeader
        GenExe --> CommandIds
    end
    
    subgraph "Compilation"
        AppLib["app-lib target"]
        
        WidgetHeaders --> AppLib
        PrefHeader --> AppLib
        PrefImpl --> AppLib
        ThemeHeader --> AppLib
        StringsHeader --> AppLib
        CommandIds --> AppLib
    end
    
    GuiXML -.runtime loading.-> AppLib
```

Sources: [src/app/CMakeLists.txt:6-88]()

The code generation happens during the CMake configure phase. Each declarative file is processed by the `gen` tool to produce type-safe C++ code that is then compiled into the `app-lib` target.

### Widget Generation

Widget XML files in `data/widgets/` define UI dialog structures declaratively. The `gen` tool converts these into C++ header files with strongly-typed classes.

For each widget XML file like `options.xml`, the build system runs:

```cmake
add_custom_command(
  OUTPUT ${output_fn}
  COMMAND ${GEN_EXE} --input ${widget_file} --widgetid ${widget_name} > ${output_fn}.tmp
  COMMAND ${CMAKE_COMMAND} -E copy_if_different ${output_fn}.tmp ${output_fn}
  MAIN_DEPENDENCY ${widget_file}
  DEPENDS ${GEN_DEP})
```

This generates a header file (e.g., `options.xml.h`) containing a class that provides type-safe accessors to all widgets defined in the XML.

Sources: [src/app/CMakeLists.txt:6-20](), [data/widgets/options.xml:1-10]()

### Preferences Generation

The `data/pref.xml` file defines the application's preference schema using XML. The `gen` tool processes it twice:

1. **Header generation** (`--pref-h`): Creates `pref.xml.h` with C++ struct definitions for all preference sections and options, with proper types (int, bool, string, enums, etc.)

2. **Implementation generation** (`--pref-cpp`): Creates `pref.xml.cpp` with serialization/deserialization code for loading and saving preferences to INI files

Example preference definition from XML:
```xml
<option id="screen_scale" type="int" default="0" />
<option id="gpu_acceleration" type="bool" default="false" />
```

The generated code provides type-safe access:
```cpp
Preferences::instance().general.screenScale()  // returns int
Preferences::instance().general.gpuAcceleration()  // returns bool
```

Sources: [src/app/CMakeLists.txt:22-43](), [data/pref.xml:152-156]()

### Theme Data Generation

The theme XML defines colors, dimensions, styles, and sprite sheet coordinates. The `gen` tool converts this into C++ constants in `theme.xml.h`:

```cmake
add_custom_command(
  OUTPUT ${output_fn}
  COMMAND ${GEN_EXE} --input ${theme_xml} --theme > ${output_fn}.tmp
  COMMAND ${CMAKE_COMMAND} -E copy_if_different ${output_fn}.tmp ${output_fn}
  MAIN_DEPENDENCY ${theme_xml}
  DEPENDS ${GEN_DEP})
```

This allows the code to reference theme elements with compile-time constants rather than string lookups.

Sources: [src/app/CMakeLists.txt:45-55]()

### String Resource Generation

The `data/strings/en.ini` file contains all UI text strings organized by section. The `gen` tool generates two outputs:

1. **strings.ini.h**: Creates the `Strings` class with static methods to access each string, providing type-safe string access with compile-time validation

2. **command_ids.ini.h**: Extracts command names from the strings file and generates command ID enums used throughout the application

The generated `Strings` class maps sections and keys to C++ methods:

```ini
[commands]
About = About
AddColor = Add {0} Color to Palette
```

Becomes accessible as:
```cpp
Strings::commands_About()
Strings::commands_AddColor()
```

Sources: [src/app/CMakeLists.txt:57-78](), [data/strings/en.ini:202-204]()

### Translation Validation

The build system also runs a translation check that validates all translation files against the reference `en.ini` file and ensures widget XML files reference valid string keys:

```cmake
add_custom_command(
  OUTPUT ${output_fn}
  COMMAND ${GEN_EXE} --widgets-dir "${SOURCE_DATA_DIR}/widgets/" 
                     --strings-dir "${SOURCE_DATA_DIR}/strings/" 
                     --gui-file "${SOURCE_DATA_DIR}/gui.xml" 
                     >${output_fn}
  DEPENDS ${GEN_DEP} ${widget_files} ${string_files} "${SOURCE_DATA_DIR}/gui.xml")
```

This generates `check-translations.txt` as a build-time validation step.

Sources: [src/app/CMakeLists.txt:80-88]()

## Type Safety Benefits

The code generation approach provides several benefits:

1. **Compile-time validation**: Typos in preference names or string keys become compilation errors rather than runtime errors
2. **Refactoring support**: IDEs can find all usages of generated symbols when refactoring
3. **Type safety**: Generated code enforces correct types (int, bool, string) for preferences
4. **Auto-completion**: IDEs can provide auto-completion for generated accessors
5. **Documentation**: Generated headers serve as documentation of available preferences and strings

For example, accessing a preference that doesn't exist causes a compilation error, and the compiler will suggest valid alternatives based on the generated struct members.

## Conditional Compilation

The build system uses conditional compilation to enable or disable features based on CMake options. This is implemented through preprocessor definitions and conditional source file inclusion.

#### Feature Toggle Pattern

When a feature like scripting is enabled, the build system:

1. Defines a preprocessor symbol (e.g., `-DENABLE_SCRIPTING`)
2. Links required libraries
3. Adds feature-specific source files to the build

Example for scripting support:

```cmake
if(ENABLE_SCRIPTING)
  target_link_libraries(app-lib lua lauxlib lualib)
  target_compile_definitions(app-lib PUBLIC -DENABLE_SCRIPTING)

  if(ENABLE_WEBSOCKET)
    target_link_libraries(app-lib ixwebsocket)
    target_compile_definitions(app-lib PUBLIC -DENABLE_WEBSOCKET)
    target_sources(app-lib PRIVATE script/websocket_class.cpp)
  endif()
  
  target_sources(app-lib PRIVATE
    commands/cmd_developer_console.cpp
    commands/cmd_run_script.cpp
    script/engine.cpp
    # ... more scripting files ...
  )
endif()
```

The corresponding C++ code uses conditional compilation to include feature-specific commands:

```cpp
#ifdef ENABLE_SCRIPTING
FOR_EACH_COMMAND(Debugger)
FOR_EACH_COMMAND(DeveloperConsole)
FOR_EACH_COMMAND(OpenScriptFolder)
FOR_EACH_COMMAND(RunScript)
#endif // ENABLE_SCRIPTING
```

Sources: [src/app/CMakeLists.txt:176-253](), [src/app/commands/commands_list.h:187-192]()

This pattern is repeated for other features like WebP support, PSD support, data recovery, and Steam integration.

## Building Aseprite from Source

To build Aseprite from source:

1. **Clone the repository with submodules**:
   ```
   git clone --recursive https://github.com/aseprite/aseprite.git
   ```

2. **Create a build directory**:
   ```
   mkdir build
   cd build
   ```

3. **Configure the build with CMake**:
   ```
   cmake -DCMAKE_BUILD_TYPE=RelWithDebInfo ..
   ```

4. **Build the project**:
   ```
   cmake --build .
   ```

The build outputs are organized as follows:
- The main `aseprite` executable in `bin/`
- Library files in `lib/`
- Data files in `bin/data/`

## Installation

The build system provides an installation target to install Aseprite on the system:

```
cmake --build . --target install
```

This installs:
- The executable to the system's binary directory
- Data files to `share/aseprite` on Unix-like systems

Sources: [src/CMakeLists.txt:198-202]()

## Resource Files

The build system copies necessary data files from the source tree to the `bin/data/` directory. This includes:

- UI widget definitions
- Theme files
- Palette data
- Extensions
- Documentation

Additionally, if `ENABLE_I18N_STRINGS` is enabled, it clones the translation strings repository into `bin/data/strings.git`.

Sources: [src/CMakeLists.txt:103-167]()

---

# Page: Configuration System

# Configuration System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- third_party/CMakeLists.txt

</details>



## Purpose and Scope

The Configuration System manages Aseprite's declarative configuration files that define UI text, keyboard shortcuts, menus, and user preferences. These files use human-readable formats (INI, XML) and are converted to type-safe C++ code at build time by the `gen` tool. This page documents the structure and build-time processing of these configuration files.

For information about the build system and CMake setup, see [Build System and Code Generation](#1.2). For runtime preference management and the `Preferences` singleton class, see [Preferences System](#8.1).

## System Overview

The Configuration System consists of three primary declarative files and a code generation pipeline:

```mermaid
graph TB
    subgraph "Declarative Configuration Files"
        StringsINI["data/strings/en.ini<br/>UI Text Strings"]
        GuiXML["data/gui.xml<br/>Shortcuts & Menus"]
        PrefXML["data/pref.xml<br/>Preferences Schema"]
        WidgetXML["data/widgets/*.xml<br/>Widget Definitions"]
    end
    
    subgraph "Code Generation (Build Time)"
        GenTool["gen executable<br/>(src/gen/)"]
        CMake["CMake Build System"]
        
        CMake -->|"invokes during build"| GenTool
    end
    
    subgraph "Generated C++ Code"
        StringsH["strings.ini.h<br/>String Constants"]
        CommandIdsH["command_ids.ini.h<br/>Command ID Enum"]
        PrefH["pref.xml.h<br/>Preference Types"]
        PrefCPP["pref.xml.cpp<br/>Preference Implementation"]
        WidgetH["*.xml.h<br/>Widget IDs"]
    end
    
    subgraph "Runtime Application Code"
        Strings["app::Strings<br/>i18n/strings.cpp"]
        Commands["app::Commands<br/>commands/commands.cpp"]
        Preferences["app::Preferences<br/>pref/preferences.cpp"]
        Widgets["UI Widgets<br/>ui/*.cpp"]
    end
    
    StringsINI -->|"--strings"| GenTool
    StringsINI -->|"--command-ids"| GenTool
    GuiXML -.defines shortcuts for.-> Commands
    PrefXML -->|"--pref-h"| GenTool
    PrefXML -->|"--pref-cpp"| GenTool
    WidgetXML -->|"--widgetid"| GenTool
    
    GenTool -->|generates| StringsH
    GenTool -->|generates| CommandIdsH
    GenTool -->|generates| PrefH
    GenTool -->|generates| PrefCPP
    GenTool -->|generates| WidgetH
    
    StringsH -->|"included by"| Strings
    CommandIdsH -->|"included by"| Commands
    PrefH -->|"included by"| Preferences
    PrefCPP -->|"compiled into"| Preferences
    WidgetH -->|"included by"| Widgets
```

**Sources:** [src/app/CMakeLists.txt:1-88](), [CMakeLists.txt:184-240]()

## strings.ini - UI Text and Localization

### File Structure

The `data/strings/en.ini` file contains all user-facing text strings organized into sections by feature or UI component. Each section uses INI format with `key = value` pairs.

```ini
[section_name]
key = Text value with {0} placeholders
multi_line_key = First line
                 Second line

[commands]
CommandName = Menu Text
CommandName_Shortcut = Modifier+Key
```

### Key Sections

| Section | Purpose | Example Keys |
|---------|---------|--------------|
| `[commands]` | Command names and descriptions | `NewFile`, `SaveFile`, `Undo` |
| `[alerts]` | Dialog messages and warnings | `save_sprite_changes`, `overwrite_existent_file` |
| `[general]` | Common UI elements | `ok`, `cancel`, `yes`, `no` |
| `[color_bar]` | Color bar widget text | `fg`, `bg`, `edit_color` |
| `[options]` | Preferences dialog labels | `section_general`, `screen_scaling` |
| `[keyboard_shortcuts]` | Shortcut editor labels | `header_action`, `header_key` |

**Sources:** [data/strings/en.ini:1-2997]()

### Code Generation

The `gen` tool processes `en.ini` to create two header files:

**strings.ini.h** - Defines `Strings` namespace with accessor methods:

```cpp
// Generated code structure (example)
namespace app {
namespace Strings {
  std::string commands_new_file();
  std::string commands_save_file();
  std::string general_ok();
}
}
```

**command_ids.ini.h** - Generates `CommandId` enum from `[commands]` section entries:

```cpp
// Generated code structure (example)
enum class CommandId {
  NewFile,
  SaveFile,
  Undo,
  // ... all commands from strings/en.ini [commands]
};
```

Build configuration:

```cmake
# Generate strings.ini.h
add_custom_command(
  OUTPUT strings.ini.h
  COMMAND ${GEN_EXE} --input ${strings_en_ini} --strings > strings.ini.h.tmp
  MAIN_DEPENDENCY ${SOURCE_DATA_DIR}/strings/en.ini
)

# Generate command_ids.ini.h  
add_custom_command(
  OUTPUT command_ids.ini.h
  COMMAND ${GEN_EXE} --input ${strings_en_ini} --command-ids > command_ids.ini.h.tmp
  MAIN_DEPENDENCY ${SOURCE_DATA_DIR}/strings/en.ini
  DEPENDS ${GEN_DEP} commands/commands_list.h
)
```

**Sources:** [src/app/CMakeLists.txt:57-78](), [src/app/i18n/strings.cpp:1-100]()

### Runtime Usage

The `app::Strings` singleton loads the appropriate language file at startup and provides formatted string access:

```cpp
// Accessing strings in application code
std::string title = Strings::options_title();
std::string msg = Strings::alerts_save_sprite_changes();

// Strings with placeholders use fmt formatting
std::string formatted = Strings::commands_zoom_set("100");
```

Localization files for other languages are stored in `data/strings/*.ini` and follow the same structure as `en.ini`.

**Sources:** [src/app/i18n/strings.cpp:1-200](), [data/strings/en.ini:1-100]()

## gui.xml - Keyboard Shortcuts and Menus

### File Structure

The `data/gui.xml` file defines keyboard shortcuts, action modifiers, and mouse wheel behavior. It is organized into contexts that determine when shortcuts are active.

```mermaid
graph LR
    GuiXML["gui.xml"]
    
    subgraph "Top-Level Elements"
        KeyboardSection["&lt;keyboard&gt;<br/>Shortcut Definitions"]
        MenuSection["&lt;menu&gt;<br/>Menu Structure"]
    end
    
    subgraph "Keyboard Shortcuts"
        CommandKeys["&lt;commands&gt;<br/>Menu/Command Shortcuts"]
        ToolKeys["&lt;tools&gt;<br/>Tool Selection"]
        ModifierKeys["&lt;action_modifiers&gt;<br/>Key Modifiers"]
        WheelKeys["&lt;mouse_wheel&gt;<br/>Wheel Actions"]
    end
    
    subgraph "Shortcut Contexts"
        Normal["Normal<br/>(default editor)"]
        Selection["Selection<br/>(active selection)"]
        Transformation["Transformation<br/>(moving/scaling)"]
        FramesSelection["FramesSelection<br/>(timeline range)"]
    end
    
    GuiXML --> KeyboardSection
    GuiXML --> MenuSection
    
    KeyboardSection --> CommandKeys
    KeyboardSection --> ToolKeys
    KeyboardSection --> ModifierKeys
    KeyboardSection --> WheelKeys
    
    CommandKeys --> Normal
    CommandKeys --> Selection
    CommandKeys --> Transformation
    CommandKeys --> FramesSelection
```

**Sources:** [data/gui.xml:1-100]()

### Keyboard Shortcut Definitions

Shortcuts are defined with `<key>` elements that specify the command, shortcut keys, and optional parameters:

```xml
<!-- Command shortcuts -->
<key command="NewFile" shortcut="Ctrl+N" mac="Cmd+N" />
<key command="SaveFile" shortcut="Ctrl+S" mac="Cmd+S" />

<!-- Commands with parameters -->
<key command="Zoom" shortcut="1">
  <param name="percentage" value="100" />
</key>

<!-- Context-specific shortcuts -->
<key command="MoveMask" shortcut="Left" context="Selection">
  <param name="target" value="content" />
  <param name="direction" value="left" />
  <param name="units" value="pixel" />
  <param name="quantity" value="1" />
</key>

<!-- Tool selection shortcuts -->
<tools>
  <key tool="pencil" shortcut="B" />
  <key tool="eraser" shortcut="E" />
  <key tool="eyedropper" shortcut="I" />
</tools>
```

### Key Contexts

| Context | When Active | Example Shortcuts |
|---------|-------------|-------------------|
| `Normal` | Default editor state | Layer/frame navigation, tools |
| `Selection` | Active selection exists | Move selection content, copy |
| `Transformation` | Transforming pixels | Apply/cancel, undo |
| `TranslatingSelection` | Moving selection | Fine movement, snap to grid |
| `ScalingSelection` | Scaling selection | Maintain aspect, scale from center |
| `RotatingSelection` | Rotating selection | Angle snap |
| `FramesSelection` | Timeline range selected | Set loop section |

**Sources:** [data/gui.xml:590-1014](), [src/app/ui/keyboard_shortcuts.cpp:1-300]()

### Action Modifiers

Action modifiers are special key states that affect tool behavior:

```xml
<action_modifiers>
  <key id="CopySelection" shortcut="Ctrl" />
  <key id="SnapToGrid" shortcut="Shift" />
  <key id="AngleSnap" shortcut="Shift" />
  <key id="MaintainAspectRatio" shortcut="Shift" />
  <key id="MoveOrigin" shortcut="Alt" />
  <key id="AddSelection" shortcut="Shift" />
  <key id="SubtractSelection" shortcut="Alt" />
  <key id="AutoSelectLayer" shortcut="Ctrl" />
</action_modifiers>
```

These modifiers are checked at runtime by tools and editor states to alter behavior without requiring explicit key bindings.

**Sources:** [data/gui.xml:993-1014]()

### Mouse Wheel Configuration

The mouse wheel section defines scrolling, zooming, and other wheel-based actions:

```xml
<mouse_wheel>
  <key id="zoom" shortcut="Wheel" />
  <key id="hscroll" shortcut="Shift+Wheel" />
  <key id="frame" shortcut="Alt+Wheel" />
  <key id="brush_size" shortcut="Ctrl+Wheel" />
</mouse_wheel>
```

Users can customize wheel behavior in the Preferences dialog, which writes to their local configuration file.

**Sources:** [data/gui.xml:944-992]()

### Runtime Loading

The `KeyboardShortcuts` class loads `gui.xml` at startup and provides shortcut lookup:

```cpp
// KeyboardShortcuts loads and parses gui.xml
class KeyboardShortcuts {
  void importFile(const std::string& filename);
  const Keys& getCommandKeys(const char* commandId) const;
  Key* tool(const std::string& toolId);
  Key* actionModifier(const std::string& modifierId);
};

// Manager processes shortcuts in the event loop
class CustomizedGuiManager : public ui::Manager {
  bool processMessage(ui::Message* msg) override;
  // Checks KeyboardShortcuts for matching key combinations
};
```

**Sources:** [src/app/ui/keyboard_shortcuts.h:1-100](), [src/app/ui/keyboard_shortcuts.cpp:1-500]()

## pref.xml - Preferences Schema

### Schema Definition

The `data/pref.xml` file defines the complete preferences structure using XML. It specifies data types, sections, options, default values, and whether preferences are global or document-specific.

```mermaid
graph TB
    PrefXML["data/pref.xml"]
    
    subgraph "Type Definitions"
        EnumTypes["&lt;types&gt;<br/>&lt;enum&gt; definitions"]
        
        RightClickMode["RightClickMode<br/>PAINT_BGCOLOR, PICK_FGCOLOR, ERASE..."]
        BrushType["BrushType<br/>CIRCLE, SQUARE, LINE"]
        BgType["BgType<br/>CHECKERED_16x16, CHECKERED_8x8..."]
        ColorProfileBehavior["ColorProfileBehavior<br/>DISABLE, EMBEDDED, CONVERT..."]
    end
    
    subgraph "Preference Sections"
        GlobalSection["&lt;global&gt;<br/>Application-wide Preferences"]
        DocSection["&lt;doc&gt;<br/>Document-specific Preferences"]
        ToolSection["&lt;tool&gt;<br/>Per-tool Preferences"]
    end
    
    subgraph "Section Structure"
        Section["&lt;section id='name'&gt;"]
        Option["&lt;option id='key' type='T' default='val'/&gt;"]
    end
    
    PrefXML --> EnumTypes
    PrefXML --> GlobalSection
    PrefXML --> DocSection
    PrefXML --> ToolSection
    
    EnumTypes --> RightClickMode
    EnumTypes --> BrushType
    EnumTypes --> BgType
    EnumTypes --> ColorProfileBehavior
    
    GlobalSection --> Section
    DocSection --> Section
    ToolSection --> Section
    Section --> Option
```

**Sources:** [data/pref.xml:1-150]()

### Type System

Preferences use strongly-typed options defined in the `<types>` section:

```xml
<types>
  <!-- Enum type definition -->
  <enum id="RightClickMode">
    <value id="DEFAULT" value="0" />
    <value id="PAINT_BGCOLOR" value="0" />
    <value id="PICK_FGCOLOR" value="1" />
    <value id="ERASE" value="2" />
    <value id="SCROLL" value="3" />
  </enum>
  
  <enum id="BrushPreview">
    <value id="NONE" value="0" />
    <value id="EDGES" value="1" />
    <value id="FULL" value="2" />
    <value id="FULLALL" value="3" />
  </enum>
</types>
```

Supported option types include:
- Built-in C++ types: `bool`, `int`, `double`, `std::string`
- Enum types defined in `<types>`
- Application types: `app::Color`, `doc::ColorMode`, `doc::BrushPattern`, `tools::InkType`

**Sources:** [data/pref.xml:7-149]()

### Global Preferences

Global preferences apply application-wide and persist in the user's configuration directory:

```xml
<global>
  <section id="general">
    <option id="language" type="std::string" default="&quot;en&quot;" />
    <option id="screen_scale" type="int" default="0" />
    <option id="ui_scale" type="int" default="1" />
    <option id="gpu_acceleration" type="bool" default="false" />
    <option id="show_home" type="bool" default="true" />
    <option id="visible_timeline" type="bool" default="false" />
  </section>
  
  <section id="editor" text="Editor">
    <option id="zoom_with_wheel" type="bool" default="true" />
    <option id="right_click_mode" type="RightClickMode" default="RightClickMode::PAINT_BGCOLOR" />
    <option id="auto_select_layer" type="bool" default="false" />
  </section>
  
  <section id="cursor">
    <option id="cursor_color" type="app::Color" default="app::Color::fromMask()" />
    <option id="brush_preview" type="BrushPreview" default="BrushPreview::FULL" />
  </section>
</global>
```

**Sources:** [data/pref.xml:151-450]()

### Document-Specific Preferences

Document preferences can be overridden per-document and are stored in `.aseprite` files:

```xml
<doc>
  <section id="grid">
    <option id="bounds" type="gfx::Rect" default="gfx::Rect(0, 0, 16, 16)" />
  </section>
  
  <section id="bg">
    <option id="type" type="BgType" default="BgType::CHECKERED_16x16" />
    <option id="size" type="gfx::Size" default="gfx::Size(16, 16)" />
    <option id="zoom" type="bool" default="true" />
    <option id="color1" type="app::Color" default="app::Color::fromRgb(128, 128, 128)" />
    <option id="color2" type="app::Color" default="app::Color::fromRgb(192, 192, 192)" />
  </section>
  
  <section id="show">
    <option id="selection_edges" type="bool" default="true" />
    <option id="grid" type="bool" default="false" />
    <option id="pixel_grid" type="bool" default="true" />
    <option id="layer_edges" type="bool" default="false" />
    <option id="auto_guides" type="bool" default="false" />
  </section>
</doc>
```

**Sources:** [data/pref.xml:627-753]()

### Tool Preferences

Tool-specific preferences are organized by tool category:

```xml
<tool id="freehand" text="Freehand Tools">
  <section id="freehand">
    <option id="algorithm" type="tools::FreehandAlgorithm" default="tools::FreehandAlgorithm::DEFAULT" />
  </section>
</tool>

<tool id="spray" text="Spray">
  <section id="spray">
    <option id="width" type="int" default="16" />
    <option id="speed" type="int" default="32" />
  </section>
</tool>
```

**Sources:** [data/pref.xml:755-1050]()

## Code Generation with gen Tool

### Generated C++ Types

The `gen` tool transforms `pref.xml` into strongly-typed C++ classes with automatic serialization:

**pref.xml.h** - Header file with nested class structure:

```cpp
// Generated structure (simplified example)
namespace app {
namespace gen {

class GlobalPref {
public:
  class General {
  public:
    std::string language();
    void language(const std::string& v);
    int screenScale();
    void screenScale(int v);
    // ... more options
  };
  
  class Editor {
  public:
    bool zoomWithWheel();
    void zoomWithWheel(bool v);
    RightClickMode rightClickMode();
    void rightClickMode(RightClickMode v);
    // ... more options
  };
  
  General& general();
  Editor& editor();
  // ... more sections
};

class DocPref {
  // Similar structure for document preferences
};

class ToolPref {
  // Similar structure for tool preferences
};

} // namespace gen
} // namespace app
```

**pref.xml.cpp** - Implementation with INI serialization:

```cpp
// Generated code handles loading/saving to INI format
void GlobalPref::General::load(const cfg::CfgFile& cfg) {
  m_language = cfg.getValue("general", "language", "en");
  m_screenScale = cfg.getValue("general", "screen_scale", 0);
  // ... load all options
}

void GlobalPref::General::save(cfg::CfgFile& cfg) {
  cfg.setValue("general", "language", m_language);
  cfg.setValue("general", "screen_scale", m_screenScale);
  // ... save all options
}
```

Build commands:

```cmake
# Generate pref.xml.h
add_custom_command(
  OUTPUT pref.xml.h
  COMMAND ${GEN_EXE} --input ${pref_xml} --pref-h > pref.xml.h.tmp
  MAIN_DEPENDENCY ${SOURCE_DATA_DIR}/pref.xml
  DEPENDS ${GEN_DEP}
)

# Generate pref.xml.cpp
add_custom_command(
  OUTPUT pref.xml.cpp
  COMMAND ${GEN_EXE} --input ${pref_xml} --pref-cpp > pref.xml.cpp.tmp
  MAIN_DEPENDENCY ${SOURCE_DATA_DIR}/pref.xml
  DEPENDS ${GEN_DEP}
)
```

**Sources:** [src/app/CMakeLists.txt:22-43]()

### gen Tool Implementation

The `gen` executable is a standalone program built during the CMake configure phase:

```cmake
if(GEN_EXE)
  # Use pre-built gen executable
  add_executable(gen IMPORTED)
  set_target_properties(gen PROPERTIES IMPORTED_LOCATION ${GEN_EXE})
  set(GEN_DEP)
else()
  # Build gen from source
  add_subdirectory(gen)
  set(GEN_EXE ${CMAKE_BINARY_DIR}/bin/gen)
  set(GEN_DEP gen)
endif()
```

The `gen` tool command-line interface:

| Flag | Input | Output | Purpose |
|------|-------|--------|---------|
| `--strings` | `strings/en.ini` | `strings.ini.h` | String constant accessors |
| `--command-ids` | `strings/en.ini` | `command_ids.ini.h` | Command ID enum |
| `--pref-h` | `pref.xml` | `pref.xml.h` | Preference class declarations |
| `--pref-cpp` | `pref.xml` | `pref.xml.cpp` | Preference class implementations |
| `--widgetid` | `widgets/*.xml` | `*.xml.h` | Widget ID constants |
| `--theme` | `theme.xml` | `theme.xml.h` | Theme constants |

**Sources:** [src/CMakeLists.txt:75-83](), [src/app/CMakeLists.txt:6-88]()

## Runtime Preferences Access

### Preferences Singleton

The `app::Preferences` class provides runtime access to all preferences through the generated types:

```cpp
class Preferences {
public:
  static Preferences& instance();
  
  // Global preferences
  GlobalPref& global();
  
  // Document-specific preferences (uses global as fallback)
  DocumentPreferences& document(const Doc* doc);
  
  // Tool-specific preferences
  ToolPreferences& tool(const Tool* tool);
};

// Usage examples
Preferences& prefs = Preferences::instance();

// Access global preferences
int uiScale = prefs.general().uiScale();
bool showGrid = prefs.editor().showGrid();

// Access document preferences
DocumentPreferences& docPrefs = prefs.document(activeDoc);
gfx::Rect gridBounds = docPrefs.grid().bounds();
app::Color bgColor1 = docPrefs.bg().color1();

// Modify preferences
prefs.editor().autoSelectLayer(true);
docPrefs.show().pixelGrid(false);
```

**Sources:** [src/app/pref/preferences.h:1-100](), [src/app/pref/preferences.cpp:1-300]()

### Preference Observers

The preferences system uses the observer pattern to notify UI components of changes:

```cpp
// Widgets can observe preference changes
class OptionsWindow : public ui::Window {
  void setupObservers() {
    m_pref.general().screenScale.AfterChange.connect(
      [this] { onScreenScaleChange(); });
    
    m_docPref.show().grid.AfterChange.connect(
      [this] { updateGridDisplay(); });
  }
};

// Document preferences trigger redraws
class Editor : public ui::Widget {
  void onPreferenceChanged() {
    // Preference changed, invalidate display
    invalidate();
  }
};
```

**Sources:** [src/app/commands/cmd_options.cpp:1-100](), [src/app/commands/cmd_show.cpp:1-270]()

### Persistence

Preferences are automatically saved to INI files in the user's configuration directory:

| Preference Scope | File Location | Description |
|------------------|---------------|-------------|
| Global | `~/.config/aseprite/aseprite.ini` | Application-wide settings |
| Document | `path/to/file.aseprite` | Embedded in document file |
| Tool | `~/.config/aseprite/aseprite.ini` | Per-tool settings in `[tool.{name}]` sections |

The generated code handles serialization:
- Load: Parse INI file, convert to typed values, apply defaults
- Save: Convert typed values to strings, write INI format
- Validation: Type checking, range validation, enum verification

**Sources:** [src/app/pref/preferences.cpp:1-500](), [src/app/ini_file.cpp:1-200]()

---

# Page: UI Framework

# UI Framework

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h

</details>



The Aseprite UI Framework is a custom widget toolkit built specifically for pixel art editing workflows. It provides the foundation for all user interface elements, handling event processing, rendering, widget management, and visual styling. The framework is implemented entirely in the `src/ui/` directory and forms the base layer upon which application-specific UI components are built.

The UI Framework consists of several interconnected subsystems documented in detail on the following pages:
- **Event Loop and Message System** ([2.1](#2.1)): Message generation, dispatch, and the event processing cycle
- **Widget Hierarchy and Lifecycle** ([2.2](#2.2)): Widget parent-child relationships, focus, and garbage collection  
- **Rendering System** ([2.3](#2.3)): Graphics context, dirty rectangles, and display flipping
- **Theming and Styling** ([2.4](#2.4)): Theme XML, Style composition, and widget appearance
- **Keyboard Shortcuts and Input** ([2.5](#2.5)): Keyboard shortcut system and input handling

## Core Architecture

The UI Framework is centered around three fundamental concepts: the `Manager` (event coordinator), `Widget` hierarchy (UI component tree), and message-based event processing.

### Core Components Diagram

```mermaid
graph TB
    subgraph "ui::Manager"
        Manager["ui::Manager<br/>(kManagerWidget)"]
        EventLoop["Event Loop<br/>run(), generateMessages()"]
        Dispatch["Message Dispatch<br/>dispatchMessages(), pumpQueue()"]
        FocusMgr["Focus/Mouse/Capture<br/>setFocus(), setMouse(), setCapture()"]
    end
    
    subgraph "Widget Hierarchy"
        Widget["ui::Widget<br/>(base class)"]
        Window["ui::Window<br/>(kWindowWidget)"]
        Button["ui::Button<br/>(kButtonWidget)"]
        Entry["ui::Entry<br/>(kEntryWidget)"]
        View["ui::View<br/>(kViewWidget)"]
        OtherWidgets["Menu, CheckBox, Label, Box..."]
    end
    
    subgraph "Display & Rendering"
        Display["ui::Display"]
        NativeWindow["os::Window<br/>(native window)"]
        Graphics["ui::Graphics"]
        Surface["os::Surface<br/>(back buffer)"]
    end
    
    subgraph "Message System"
        Message["ui::Message<br/>(base class)"]
        MouseMessage["ui::MouseMessage"]
        KeyMessage["ui::KeyMessage"]
        PaintMessage["ui::PaintMessage"]
        TimerMessage["ui::TimerMessage"]
    end
    
    Manager -->|"contains"| Display
    Manager -->|"sends to"| Message
    Message -->|"delivered to"| Widget
    Widget -->|"parent-child"| Widget
    Widget -->|"subclass"| Window
    Widget -->|"subclass"| Button
    Widget -->|"subclass"| Entry
    Widget -->|"subclass"| View
    Widget -->|"subclass"| OtherWidgets
    Window -->|"can own"| Display
    Display -->|"wraps"| NativeWindow
    Widget -->|"draws via"| Graphics
    Graphics -->|"renders to"| Surface
    Message -->|"subclass"| MouseMessage
    Message -->|"subclass"| KeyMessage
    Message -->|"subclass"| PaintMessage
    Message -->|"subclass"| TimerMessage
```

Sources: [src/ui/manager.h:34-241](), [src/ui/widget.h:49-488](), [src/ui/window.h:24-149](), [src/ui/message.h:31-334](), [src/ui/display.h]()

### ui::Manager - The Event Coordinator

The `ui::Manager` class is the root of the widget hierarchy and coordinates all UI operations. It inherits from `Widget` and serves multiple critical roles:

**Key Responsibilities:**
- **Event Loop**: Runs the main UI loop via `run()` and `MessageLoop`
- **Message Generation**: Converts OS events to UI messages via `generateMessagesFromOSEvents()`
- **Message Dispatch**: Distributes messages to widgets via `dispatchMessages()` and `pumpQueue()`
- **Input State**: Tracks `focus_widget`, `mouse_widget`, and `capture_widget` globals
- **Display Management**: Owns the primary `Display` and coordinates multiple displays
- **Garbage Collection**: Defers widget deletion via `addToGarbage()` and `collectGarbage()`

The Manager implements a three-phase event cycle:
1. **Event Collection**: Poll OS events and generate messages (`generateMessages()`)
2. **Message Dispatch**: Deliver messages to target widgets (`dispatchMessages()`)
3. **Rendering**: Flush dirty regions and flip displays (`flushRedraw()`, `flipAllDisplays()`)

Sources: [src/ui/manager.h:34-241](), [src/ui/manager.cpp:192-289](), [src/ui/manager.cpp:300-376](), [src/ui/manager.cpp:853-882]()

### ui::Widget - The Base UI Component

`ui::Widget` is the abstract base class for all UI elements. Every visible component inherits from Widget and participates in the parent-child hierarchy.

**Core Widget Properties:**
- `m_type`: Widget type identifier (e.g., `kButtonWidget`, `kWindowWidget`)
- `m_flags`: State flags from [src/ui/base.h]() (HIDDEN, SELECTED, DISABLED, HAS_FOCUS, etc.)
- `m_bounds`: Position and size in parent coordinates
- `m_parent`: Parent widget pointer
- `m_children`: List of child widgets
- `m_theme`: Theme for visual styling
- `m_updateRegion`: Dirty region for repainting

**Key Widget Methods:**
- `addChild()` / `removeChild()`: Manage child widgets
- `setBounds()`: Set position/size, triggers `onResize()`
- `invalidate()`: Mark widget as needing repaint
- `onProcessMessage()`: Virtual method for handling messages
- `onPaint()`: Virtual method for rendering

Widgets are managed through reference counting and the Manager's garbage collection system to prevent use-after-free issues.

Sources: [src/ui/widget.h:49-488](), [src/ui/widget.cpp:69-118](), [src/ui/base.h:14-54]()

### ui::Window - Top-Level Containers

`ui::Window` represents top-level UI containers that can either share the main display or own their own native window.

**Window Types:**
- `DesktopWindow`: The main application window
- `WithTitleBar`: Modal dialogs with title bar and close button  
- `WithoutTitleBar`: Borderless popup windows

**Key Features:**
- Can own a `Display` (wrapping an `os::Window`) or share the Manager's display
- Supports moving, resizing (via `m_isMoveable`, `m_isSizeable`)
- Hit testing for window chrome (title bar, resize borders)
- Foreground/background window management

When `get_multiple_displays()` is true, windows can create their own native OS windows for multi-window workflows.

Sources: [src/ui/window.h:24-149](), [src/ui/window.cpp:108-186](), [src/ui/system.cpp:192-200]()

### ui::Display - Screen Surface Wrapper

`ui::Display` wraps an `os::Window` native window and manages the rendering surface:

**Responsibilities:**
- Wraps `os::Window` for native window management
- Tracks the contained widget (usually a `Window`)
- Manages display scaling and GPU acceleration
- Accumulates invalid regions for efficient repainting
- Flips the back buffer to the screen

Each Display maintains a reference to its native window and can be queried from the native window via `os::Window::userData<Display>()`.

Sources: [src/ui/manager.cpp:292-298](), [src/ui/manager.cpp:327-346]()

## Message-Based Event Processing

The UI Framework uses a message-based architecture where all events (mouse, keyboard, paint, etc.) are represented as `Message` objects that flow through the system.

### Message Flow Diagram

```mermaid
sequenceDiagram
    participant OS as os::EventQueue
    participant Manager as ui::Manager
    participant Queue as msg_queue
    participant Widget as ui::Widget
    
    Note over OS,Widget: Phase 1: Event Collection
    OS->>Manager: os::Event (MouseMove, KeyDown, etc.)
    Manager->>Manager: generateMessagesFromOSEvents()
    Manager->>Queue: enqueueMessage(new MouseMessage)
    
    Note over OS,Widget: Phase 2: Message Dispatch
    Manager->>Manager: dispatchMessages()
    Manager->>Manager: pumpQueue()
    Manager->>Queue: Iterate messages
    Queue->>Widget: sendMessage(msg)
    Widget->>Widget: onProcessMessage(msg)
    Widget->>Widget: invalidate() if needed
    
    Note over OS,Widget: Phase 3: Rendering
    Manager->>Manager: flushRedraw()
    Manager->>Widget: Generate PaintMessages
    Widget->>Widget: onPaint(Graphics*)
    Manager->>Manager: flipAllDisplays()
```

Sources: [src/ui/manager.cpp:348-376](), [src/ui/manager.cpp:411-619](), [src/ui/manager.cpp:853-882]()

### Message Types

The message system includes several specialized message classes in [src/ui/message.h]():

| Message Type | Class | Purpose |
|--------------|-------|---------|
| `kMouseDownMessage` | `MouseMessage` | Mouse button pressed |
| `kMouseUpMessage` | `MouseMessage` | Mouse button released |
| `kMouseMoveMessage` | `MouseMessage` | Mouse cursor moved |
| `kMouseWheelMessage` | `MouseMessage` | Mouse wheel scrolled |
| `kKeyDownMessage` | `KeyMessage` | Key pressed |
| `kKeyUpMessage` | `KeyMessage` | Key released |
| `kPaintMessage` | `PaintMessage` | Widget needs repainting |
| `kTimerMessage` | `TimerMessage` | Timer elapsed |
| `kFocusEnterMessage` | `FocusMessage` | Widget gained focus |
| `kFocusLeaveMessage` | `FocusMessage` | Widget lost focus |

Messages can propagate through the widget hierarchy via `setPropagateToChildren()` and `setPropagateToParent()` flags.

Sources: [src/ui/message.h:15-334](), [src/ui/message_type.h:15-66]()

## Widget State and Input Management

The Manager maintains three global widget pointers that control input routing:

### Input State Diagram

```mermaid
stateDiagram-v2
    [*] --> NoFocus: Application starts
    NoFocus --> WidgetFocused: setFocus(widget)
    WidgetFocused --> NoFocus: freeFocus()
    WidgetFocused --> OtherFocus: setFocus(other)
    
    state WidgetFocused {
        [*] --> FocusStop: Widget has FOCUS_STOP
        FocusStop --> [*]: HAS_FOCUS enabled
    }
    
    note right of WidgetFocused
        focus_widget global
        Receives keyboard events
    end note
    
    [*] --> NoMouse: Mouse outside window
    NoMouse --> MouseOver: Mouse enters widget
    MouseOver --> NoMouse: Mouse leaves widget
    MouseOver --> Captured: captureMouse()
    Captured --> MouseOver: releaseMouse()
    
    state Captured {
        [*] --> CaptureLocked: HAS_CAPTURE flag set
        CaptureLocked --> [*]: capture_widget receives all mouse events
    }
```

**focus_widget**: The widget receiving keyboard input. Set via `Manager::setFocus()`. Widgets must have the `FOCUS_STOP` flag to receive focus. When focus changes, `kFocusLeaveMessage` and `kFocusEnterMessage` are sent with the `HAS_FOCUS` flag updated accordingly.

**mouse_widget**: The widget under the mouse cursor. Automatically updated as the mouse moves via `Manager::updateMouseWidgets()`. The widget receives `kMouseEnterMessage` and `kMouseLeaveMessage` with the `HAS_MOUSE` flag.

**capture_widget**: The widget that has captured mouse input. Set via `Manager::setCapture()`. While captured, all mouse events go to this widget regardless of cursor position. Common for drag operations and button clicks.

Sources: [src/ui/manager.cpp:942-1169](), [src/ui/base.h:15-38]()

## Common Widget Types

The UI Framework provides many built-in widget types for common UI patterns:

### Built-In Widget Classes

| Widget Class | Type Constant | Purpose |
|--------------|---------------|---------|
| `ui::Manager` | `kManagerWidget` | Root widget, event coordinator |
| `ui::Window` | `kWindowWidget` | Top-level container with optional title bar |
| `ui::Button` | `kButtonWidget` | Clickable button |
| `ui::CheckBox` | `kCheckWidget` | Toggle checkbox |
| `ui::RadioButton` | `kRadioWidget` | Mutually exclusive radio button |
| `ui::Entry` | `kEntryWidget` | Text input field |
| `ui::Label` | `kLabelWidget` | Static text display |
| `ui::Box` | `kBoxWidget` | Layout container (horizontal/vertical) |
| `ui::View` | `kViewWidget` | Scrollable viewport |
| `ui::Menu` | `kMenuWidget` | Menu container |
| `ui::MenuItem` | `kMenuItemWidget` | Individual menu item |
| `ui::Separator` | `kSeparatorWidget` | Visual separator line |

Widget types are defined in [src/ui/widget_type.h]() and used for type identification and theme lookup.

Sources: [src/ui/button.h:26-88](), [src/ui/menu.h:27-173](), [src/ui/window.h:24-149]()

## Layout System

The layout system in Aseprite handles the positioning and sizing of widgets within their parent containers. Key concepts:

- Each widget has bounds (position and size)
- Widgets can contain child widgets
- Layout is typically managed by the parent widget
- Several layout mechanisms are available (Box, Grid, etc.)

Widgets provide methods for layout management:
- setBounds/getBounds: Set/get the widget position and size
- setMinSize/setMaxSize: Set size constraints
- clientBounds: Get the area available for child widgets
- layout(): Recalculate layout for a widget and its children

Sources: [src/ui/widget.cpp:774-824](). [src/ui/widget.cpp:719-764]().

## Common UI Components

### Entry

The Entry widget provides text input functionality:
- Text editing with cursor navigation
- Selection support
- Copy/paste support
- Customizable appearance

Sources: [src/ui/entry.cpp:46-82](). [src/ui/entry.cpp:256-498]().

### Tabs

The Tabs widget manages multiple tab views:
- Support for adding/removing tabs
- Tab selection
- Drag-and-drop tab reordering
- Customizable tab appearance

Sources: [src/app/ui/tabs.cpp:48-243](). [src/app/ui/tabs.cpp:458-535]().

### MainWindow

The MainWindow is the primary application window that hosts all major UI components:
- Menubar, toolbars, and status bar
- Workspace for document views
- Timeline and other specialized panels

The MainWindow coordinates the overall layout of the application interface.

Sources: [src/app/ui/main_window.cpp:85-168](). [src/app/ui/main_window.cpp:106-168]().

## Graphics and Rendering

The UI system uses the Graphics class for rendering UI elements. Key features:

- Drawing primitives (lines, rectangles, text)
- Image rendering
- Clipping
- Coordinate transformation
- Double buffering for smooth rendering

The render pipeline:
1. Manager identifies dirty regions
2. PaintMessages are generated for widgets in dirty regions
3. Widgets receive onPaint events and render using Graphics
4. Double-buffered rendering prevents flickering
5. The display is flipped to show the updated UI

```mermaid
sequenceDiagram
    participant Manager
    participant Widget
    participant Graphics
    participant Surface as OS::Surface
    participant Display
    
    Manager->>Manager: flushRedraw()
    Manager->>Widget: sendPaintMessages()
    Widget->>Widget: onPaint(PaintEvent)
    Widget->>Graphics: drawRect/Text/etc.
    Graphics->>Surface: renderPrimitives
    Manager->>Manager: flipAllDisplays()
    Manager->>Display: flipDisplay()
    Display->>Surface: flip()
```

Sources: [src/ui/graphics.cpp:42-86](). [src/ui/graphics.cpp:125-245](). [src/ui/manager.cpp:853-882]().

## Multi-Display Support

Aseprite's UI system supports multiple displays, allowing windows to be detached into separate OS windows:

- Windows can have their own Display or share the main display
- Each Display wraps an os::Window for native window management
- Manager coordinates multiple displays and handles event routing

Sources: [src/ui/manager.cpp:190-210](). [src/ui/system.cpp:73-118]().

## Scaling and HiDPI Support

The UI system includes comprehensive support for scaling to accommodate high-DPI displays:

- UI scaling factor (guiscale) for interface elements
- Screen scaling for native window content
- Dynamic scaling adjustment
- Automatic scaling of graphics and text

Sources: [src/ui/manager.cpp:327-345](). [src/ui/scale.h](). [src/app/ui/skin/skin_theme.cpp:435-520]().

## Conclusion

The UI System in Aseprite provides a flexible, themable widget toolkit designed specifically for the needs of a pixel art editor. It follows established UI design patterns while incorporating specialized features for graphics editing. The hierarchical widget system, coupled with the message-based event handling and theme customization, creates a foundation for building complex interfaces that remain maintainable and extensible.

Sources: [src/ui/manager.cpp](). [src/ui/widget.cpp](). [src/ui/theme.cpp](). [src/app/ui/skin/skin_theme.cpp]().

---

# Page: Event Loop and Message System

# Event Loop and Message System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h

</details>



The Event Loop and Message System is the heart of Aseprite's UI framework, coordinating all user interactions and UI updates. The `ui::Manager` class implements a three-phase event loop that continuously processes operating system events, dispatches messages to widgets, and renders updates to the screen.

## Overview

The event loop operates in three distinct phases that repeat continuously while the application runs:

1. **Event Collection**: OS events (mouse, keyboard, timers) are converted to UI messages
2. **Message Dispatch**: Messages are delivered to target widgets for processing
3. **Rendering**: Invalidated widget regions are repainted and flipped to the display

**Event Loop Architecture Diagram**

```mermaid
graph TD
    OSEvents["os::Event<br/>(from os::EventQueue)"]
    Manager["ui::Manager"]
    GenerateMessages["generateMessages()"]
    DispatchMessages["dispatchMessages()"]
    FlushRedraw["flushRedraw()"]
    FlipDisplays["flipAllDisplays()"]
    
    OSEvents --> GenerateMessages
    GenerateMessages --> |"msg_queue"| DispatchMessages
    DispatchMessages --> |"invalidate regions"| FlushRedraw
    FlushRedraw --> |"kPaintMessage"| DispatchMessages
    DispatchMessages --> FlipDisplays
    FlipDisplays --> OSEvents
    
    Manager -.->|"owns"| GenerateMessages
    Manager -.->|"owns"| DispatchMessages
    Manager -.->|"owns"| FlushRedraw
    Manager -.->|"owns"| FlipDisplays
```

Sources: [src/ui/manager.cpp:300-313](), [src/ui/manager.cpp:348-376](), [src/ui/manager.cpp:853-882]()
</thinking>

## Manager Class and Event Loop

The `ui::Manager` class is the central coordinator of the event loop. It inherits from `Widget` and serves as the root of the widget hierarchy, while also managing the message queue and event processing.

**Manager Event Loop Components**

```mermaid
graph TD
    Manager["ui::Manager"]
    EventQueue["os::EventQueue*<br/>m_eventQueue"]
    MessageQueue["Messages msg_queue<br/>(static)"]
    ConcurrentQueue["base::concurrent_queue<br/>concurrent_msg_queue"]
    Display["Display m_display"]
    
    Manager -->|"polls"| EventQueue
    Manager -->|"processes"| MessageQueue
    Manager -->|"receives from other threads"| ConcurrentQueue
    Manager -->|"owns"| Display
    ConcurrentQueue -->|"transferred to"| MessageQueue
```

Sources: [src/ui/manager.h:34-35](), [src/ui/manager.cpp:91-94](), [src/ui/manager.cpp:192-251]()

### Main Event Loop

The main event loop is implemented in `Manager::run()`, which uses a `MessageLoop` to continuously pump messages until all windows are closed:

```cpp
void Manager::run() {
  MessageLoop loop(this);
  
  if (first_time) {
    first_time = false;
    invalidate();
    set_mouse_cursor(kArrowCursor);
  }
  
  while (!children().empty())
    loop.pumpMessages();
}
```

The `MessageLoop::pumpMessages()` method calls:
1. `generateMessages()` - collects events and creates messages
2. `dispatchMessages()` - processes the message queue and renders

Sources: [src/ui/manager.cpp:300-313]()

### Widget State Tracking

The Manager maintains global state for three special widget references (stored as static variables, not members of Manager):

| Variable | Purpose |
|----------|---------|
| `focus_widget` | Widget that receives keyboard input |
| `mouse_widget` | Widget currently under the mouse pointer |
| `capture_widget` | Widget that has captured the mouse (receives all mouse events) |

These are managed through methods like `setFocus()`, `setMouse()`, `setCapture()`, `freeFocus()`, `freeMouse()`, and `freeCapture()`.

Sources: [src/ui/manager.cpp:107-109](), [src/ui/manager.cpp:942-999](), [src/ui/manager.cpp:1001-1049]()

## Phase 1: Event Collection and Message Generation

The first phase converts operating system events into UI messages.

### generateMessages()

The `generateMessages()` method orchestrates message creation from multiple sources:

**Message Generation Sources**

```mermaid
graph TD
    GenerateMessages["generateMessages()"]
    ConcurrentQueue["concurrent_msg_queue<br/>(other threads)"]
    OSEvents["generateMessagesFromOSEvents()"]
    Timers["Timer::pollTimers()"]
    MessageQueue["msg_queue"]
    
    ConcurrentQueue -->|"try_pop()"| GenerateMessages
    OSEvents --> GenerateMessages
    Timers --> GenerateMessages
    GenerateMessages --> MessageQueue
```

Sources: [src/ui/manager.cpp:348-376]()

### generateMessagesFromOSEvents()

This method polls the operating system event queue and converts `os::Event` objects into UI messages:

**OS Event to Message Conversion**

```mermaid
graph LR
    subgraph "OS Events"
        MouseMove["os::Event::MouseMove"]
        MouseDown["os::Event::MouseDown"]
        MouseUp["os::Event::MouseUp"]
        KeyDown["os::Event::KeyDown"]
        KeyUp["os::Event::KeyUp"]
        ResizeWindow["os::Event::ResizeWindow"]
        CloseWindow["os::Event::CloseWindow"]
    end
    
    subgraph "UI Messages"
        MouseMoveMsg["kMouseMoveMessage"]
        MouseDownMsg["kMouseDownMessage"]
        MouseUpMsg["kMouseUpMessage"]
        KeyDownMsg["kKeyDownMessage"]
        KeyUpMsg["kKeyUpMessage"]
        ResizeMsg["kResizeDisplayMessage"]
        CloseMsg["kCloseDisplayMessage"]
    end
    
    MouseMove --> MouseMoveMsg
    MouseDown --> MouseDownMsg
    MouseUp --> MouseUpMsg
    KeyDown --> KeyDownMsg
    KeyUp --> KeyUpMsg
    ResizeWindow --> ResizeMsg
    CloseWindow --> CloseMsg
```

The method loops calling `m_eventQueue->getEvent(osEvent, timeout)` until no more events are available. For each event, it creates the appropriate message type and calls `enqueueMessage()`.

Sources: [src/ui/manager.cpp:411-619]()

### Key Event Handlers

The Manager has specialized handlers for different event types:

| Handler Method | Purpose |
|----------------|---------|
| `handleMouseMove()` | Updates mouse widget and creates `kMouseMoveMessage` |
| `handleMouseDown()` | Handles window z-order and creates `kMouseDownMessage` |
| `handleMouseUp()` | Creates `kMouseUpMessage` |
| `handleMouseDoubleClick()` | Creates `kDoubleClickMessage` |
| `handleMouseWheel()` | Creates `kMouseWheelMessage` |
| `handleTouchMagnify()` | Creates `kTouchMagnifyMessage` |

Each handler updates internal state (like `mouse_widget`) and calls `enqueueMessage()` with the created message.

Sources: [src/ui/manager.cpp:621-736]()

## Message Types and Classes

Messages are represented by classes derived from the `Message` base class, which provides common fields like type, recipient, modifiers, and display.

### Core Message Types

The `MessageType` enum defines all message types in the system:

| MessageType | Description | Message Class |
|-------------|-------------|---------------|
| `kOpenMessage` | Window is opened | `Message` |
| `kCloseMessage` | Window is closed | `Message` |
| `kCloseDisplayMessage` | User wants to close application | `Message` |
| `kResizeDisplayMessage` | Display/window resized | `Message` |
| `kPaintMessage` | Widget needs repainting | `PaintMessage` |
| `kTimerMessage` | Timer timeout occurred | `TimerMessage` |
| `kKeyDownMessage` | Key pressed | `KeyMessage` |
| `kKeyUpMessage` | Key released | `KeyMessage` |
| `kMouseDownMessage` | Mouse button pressed | `MouseMessage` |
| `kMouseUpMessage` | Mouse button released | `MouseMessage` |
| `kMouseMoveMessage` | Mouse moved | `MouseMessage` |
| `kMouseWheelMessage` | Mouse wheel scrolled | `MouseMessage` |
| `kDoubleClickMessage` | Mouse double-clicked | `MouseMessage` |
| `kMouseEnterMessage` | Mouse entered widget | `MouseMessage` |
| `kMouseLeaveMessage` | Mouse left widget | `MouseMessage` |
| `kSetCursorMessage` | Widget should set cursor | `MouseMessage` |
| `kFocusEnterMessage` | Widget gained focus | `FocusMessage` |
| `kFocusLeaveMessage` | Widget lost focus | `FocusMessage` |
| `kTouchMagnifyMessage` | Pinch zoom gesture | `TouchMessage` |
| `kDropFilesMessage` | Files dropped on window | `DropFilesMessage` |

Sources: [src/ui/message_type.h:15-62]()

### Message Class Hierarchy

**Message Inheritance Structure**

```mermaid
graph TD
    Message["Message<br/>(base class)"]
    KeyMessage["KeyMessage<br/>scancode, unicodeChar"]
    MouseMessage["MouseMessage<br/>position, button, pressure"]
    PaintMessage["PaintMessage<br/>rect, count"]
    TimerMessage["TimerMessage<br/>timer, count"]
    FocusMessage["FocusMessage<br/>oldFocus, newFocus"]
    TouchMessage["TouchMessage<br/>position, magnification"]
    CallbackMessage["CallbackMessage<br/>callback function"]
    DropFilesMessage["DropFilesMessage<br/>file paths"]
    
    Message --> KeyMessage
    Message --> MouseMessage
    Message --> PaintMessage
    Message --> TimerMessage
    Message --> FocusMessage
    Message --> TouchMessage
    Message --> CallbackMessage
    Message --> DropFilesMessage
```

Sources: [src/ui/message.h:31-334]()

### Message Base Class

The `Message` class provides:
- `type()` - message type identifier
- `recipient()` - target widget
- `display()` - display where event occurred
- `modifiers()` - keyboard modifiers (Shift, Ctrl, Alt, etc.)
- `propagateToChildren()` / `propagateToParent()` - propagation flags
- `commonAncestor()` - used for Enter/Leave message pairs

Sources: [src/ui/message.h:31-84](), [src/ui/message.cpp:23-65]()

### Mouse Messages

`MouseMessage` contains mouse-specific information:
- `position()` - mouse position relative to the display
- `button()` - which mouse button (Left, Right, Middle, X1, X2)
- `pointerType()` - pointer type (Mouse, Pen, Touch, Cursor)
- `pressure()` - stylus pressure (0.0 to 1.0)
- `wheelDelta()` - wheel scroll amount
- `screenPosition()` - absolute screen coordinates

Sources: [src/ui/message.h:166-223]()

### Key Messages

`KeyMessage` contains keyboard-specific information:
- `scancode()` - physical key code
- `unicodeChar()` - Unicode character produced
- `repeat()` - repeat count (0 = first press)
- `isDeadKey()` - whether this is a dead key

Sources: [src/ui/message.h:128-147]()

## Phase 2: Message Dispatch

The second phase delivers messages to their target widgets for processing.

### dispatchMessages()

The `dispatchMessages()` method orchestrates message dispatch and rendering:

**Dispatch and Render Flow**

```mermaid
graph TD
    DispatchMessages["dispatchMessages()"]
    PumpQueue["pumpQueue()"]
    CheckRedraw{"redrawState<br/>or messages?"}
    FlushRedraw["flushRedraw()"]
    PumpQueueAgain["pumpQueue()<br/>(paint messages)"]
    FlipDisplays["flipAllDisplays()"]
    
    DispatchMessages --> PumpQueue
    PumpQueue --> CheckRedraw
    CheckRedraw -->|"yes"| FlushRedraw
    CheckRedraw -->|"no"| DispatchMessages
    FlushRedraw --> PumpQueueAgain
    PumpQueueAgain --> FlipDisplays
```

The method uses a `redrawState` variable to coordinate window closing with rendering:
- `RedrawState::Normal` - normal operation
- `RedrawState::AWindowHasJustBeenClosed` - delay paint message generation
- `RedrawState::RedrawDelayed` - generate paint messages next cycle
- `RedrawState::ClosingApp` - skip all rendering

Sources: [src/ui/manager.cpp:853-882](), [src/ui/manager.cpp:64-72]()

### pumpQueue()

The `pumpQueue()` method processes the message queue, delivering messages to widgets:

1. Iterates through `msg_queue`
2. For each message, calls `sendMessageToWidget()`
3. Moves processed messages to `used_msg_queue`
4. After iteration, deletes messages from `used_msg_queue`

**Message Processing with Filters**

```mermaid
graph TD
    PumpQueue["pumpQueue()"]
    Message["msg from msg_queue"]
    Filters{"Check msg_filters"}
    SendToFilter["Send to filter widget"]
    SendToRecipient["sendMessageToWidget()<br/>(recipient)"]
    UsedQueue["Move to used_msg_queue"]
    
    PumpQueue --> Message
    Message --> Filters
    Filters -->|"has filter"| SendToFilter
    Filters -->|"no filter"| SendToRecipient
    SendToFilter --> SendToRecipient
    SendToRecipient --> UsedQueue
```

Message filters allow widgets to intercept messages before they reach their intended recipient. Filters are registered with `addMessageFilter()`.

Sources: [src/ui/manager.cpp:1219-1331]()

### sendMessageToWidget()

This method delivers a message to a widget and its children/parents based on propagation flags:

1. **Propagate to children**: If `propagateToChildren()` is true, recursively send to all visible enabled children first
2. **Send to recipient**: Call `recipient->sendMessage(msg)`, which invokes `onProcessMessage()`
3. **Propagate to parent**: If `propagateToParent()` is true, send to parent up to `commonAncestor()`

Sources: [src/ui/manager.cpp:1333-1382]()

### Widget::sendMessage()

Widgets receive messages through their `sendMessage()` method, which:
1. Calls `onProcessMessage(msg)` (virtual method)
2. Returns true if message was handled

Widgets override `onProcessMessage()` to handle specific message types. Common patterns:
- Switch on `msg->type()`
- Cast message to specific type (e.g., `static_cast<MouseMessage*>(msg)`)
- Process the message
- Return true if handled, otherwise call parent's `onProcessMessage()`

Sources: [src/ui/widget.cpp:1384-1396]()

## Phase 3: Rendering

The third phase generates paint messages for invalidated regions and flips the display.

### Widget Invalidation

Widgets mark themselves for redrawing by calling `invalidate()` or `invalidateRect()`:

**Invalidation Propagation**

```mermaid
graph TD
    Widget["Widget::invalidate()"]
    OnInvalidateRegion["onInvalidateRegion()"]
    UpdateRegion["m_updateRegion<br/>(accumulated)"]
    SetDirtyFlag["Set DIRTY flag"]
    PropagateToParent["Propagate DIRTY to parents"]
    ManagerInvalidate["Manager adds to<br/>m_updateRegion"]
    
    Widget --> OnInvalidateRegion
    OnInvalidateRegion --> UpdateRegion
    OnInvalidateRegion --> SetDirtyFlag
    SetDirtyFlag --> PropagateToParent
    PropagateToParent --> ManagerInvalidate
```

The `DIRTY` flag is propagated up the widget hierarchy so the Manager knows which branches need repainting.

Sources: [src/ui/widget.cpp:1342-1382]()

### flushRedraw()

The `flushRedraw()` method traverses dirty widgets and generates `PaintMessage` instances:

1. Start with widgets that have the `DIRTY` flag
2. Clear the `DIRTY` flag and add widget to processing queue
3. For each widget in the queue:
   - Add dirty children to queue
   - Intersect `m_updateRegion` with drawable area
   - For each rectangle in the region, create a `PaintMessage`
   - Enqueue the paint message
   - Add region to display's invalid region
   - Clear the widget's `m_updateRegion`

**Paint Message Creation**

```mermaid
graph TD
    FlushRedraw["Manager::flushRedraw()"]
    DirtyWidget["Widget with DIRTY flag"]
    UpdateRegion["Widget::m_updateRegion"]
    DrawableRegion["getDrawableRegion()"]
    Intersection["Intersect regions"]
    CreatePaintMsg["PaintMessage for each rect"]
    EnqueueMsg["enqueueMessage()"]
    DisplayInvalid["Display::addInvalidRegion()"]
    
    FlushRedraw --> DirtyWidget
    DirtyWidget --> UpdateRegion
    UpdateRegion --> DrawableRegion
    DrawableRegion --> Intersection
    Intersection --> CreatePaintMsg
    CreatePaintMsg --> EnqueueMsg
    CreatePaintMsg --> DisplayInvalid
```

Sources: [src/ui/widget.cpp:1124-1184]()

### Paint Message Processing

When a widget receives a `kPaintMessage`, it calls `onPaint()`:

1. Widget receives `kPaintMessage` in `onProcessMessage()`
2. Creates `PaintEvent` with the message's rectangle
3. Calls `onPaint(ev)`
4. Widget draws itself using the provided `Graphics` object
5. Theme draws widget decorations if applicable

Sources: [src/ui/widget.cpp:1237-1292]()

### flipAllDisplays()

After all paint messages are processed, `flipAllDisplays()` presents the rendered content:

**Display Flipping**

```mermaid
graph TD
    FlipAllDisplays["Manager::flipAllDisplays()"]
    MainDisplay["m_display.flipDisplay()"]
    CheckMultiple{"get_multiple_displays()?"}
    IterateWindows["Iterate children<br/>(Windows)"]
    WindowDisplay["window->display()->flipDisplay()"]
    
    FlipAllDisplays --> MainDisplay
    FlipAllDisplays --> CheckMultiple
    CheckMultiple -->|"yes"| IterateWindows
    CheckMultiple -->|"no"| FlipAllDisplays
    IterateWindows --> WindowDisplay
```

The `Display::flipDisplay()` method updates the screen with the accumulated invalid regions. In multi-display mode, each window with its own display is flipped independently.

Sources: [src/ui/manager.cpp:315-325]()

## Special Message Handling

### Mouse Widget Tracking

The Manager tracks which widget is under the mouse cursor and generates `kMouseEnterMessage` and `kMouseLeaveMessage` as the mouse moves:

**Mouse Enter/Leave Generation**

```mermaid
graph TD
    UpdateMouse["updateMouseWidgets()"]
    PickWidget["pick() from screenPos"]
    OldWidget["Previous mouse_widget"]
    NewWidget["Picked widget"]
    Compare{"Same widget?"}
    SendLeave["Send kMouseLeaveMessage<br/>to old widget"]
    UpdateMouseWidget["Set mouse_widget = new"]
    SendEnter["Send kMouseEnterMessage<br/>to new widget"]
    
    UpdateMouse --> PickWidget
    UpdateMouse --> OldWidget
    PickWidget --> NewWidget
    OldWidget --> Compare
    NewWidget --> Compare
    Compare -->|"no"| SendLeave
    SendLeave --> UpdateMouseWidget
    UpdateMouseWidget --> SendEnter
    Compare -->|"yes"| UpdateMouse
```

The `setMouse()` method handles the transition:
1. Send `kMouseLeaveMessage` to old `mouse_widget` (propagates to parent until common ancestor)
2. Update `mouse_widget` to new widget
3. Send `kMouseEnterMessage` to new `mouse_widget` (propagates to parent until common ancestor)
4. Generate `kSetCursorMessage` for the new widget

Sources: [src/ui/manager.cpp:796-851](), [src/ui/manager.cpp:1001-1049]()

### Focus Management

Focus changes generate `kFocusEnterMessage` and `kFocusLeaveMessage`:

**Focus Transfer Flow**

```mermaid
graph TD
    SetFocus["setFocus(widget)"]
    CheckChange{"focus_widget<br/>!= widget?"}
    FindAncestor["findLowestCommonAncestor()"]
    SendLeave["Send kFocusLeaveMessage<br/>Clear HAS_FOCUS flags"]
    UpdateFocus["Set focus_widget"]
    SendEnter["Send kFocusEnterMessage<br/>Set HAS_FOCUS flags"]
    
    SetFocus --> CheckChange
    CheckChange -->|"yes"| FindAncestor
    CheckChange -->|"no"| SetFocus
    FindAncestor --> SendLeave
    SendLeave --> UpdateFocus
    UpdateFocus --> SendEnter
```

The `HAS_FOCUS` flag is set on all ancestors up to the common ancestor, allowing parents to know when a descendant has focus.

Sources: [src/ui/manager.cpp:957-999]()

### Mouse Capture

When a widget captures the mouse (typically on mouse down):
1. Call `captureMouse()` / `Manager::setCapture()`
2. `capture_widget` is set to the widget
3. All mouse events are sent to `capture_widget` regardless of mouse position
4. Native window captures the mouse cursor
5. On release, call `releaseMouse()` / `Manager::freeCapture()`

Capture is commonly used for dragging operations where the mouse might leave the widget bounds.

Sources: [src/ui/manager.cpp:1051-1089](), [src/ui/widget.cpp:1434-1440]()

### Timer Messages

Timers generate `kTimerMessage` periodically:
1. `Timer::pollTimers()` is called during `generateMessages()`
2. For each elapsed timer, creates `TimerMessage` with accumulated tick count
3. Messages are enqueued and delivered to the timer's target widget

Sources: [src/ui/timer.cpp:59-91]()

## Entry Widget Example

As an example of how the different parts of the UI framework work together, let's look at the `Entry` widget, which provides text input functionality:

```mermaid
graph TD
    Entry["ui::Entry"]
    
    subgraph "Entry Components"
        TextState["Text State<br>- text<br>- caret position<br>- selection"]
        TextRendering["Text Rendering<br>- font<br>- text blob"]
        InputHandling["Input Handling<br>- keyboard<br>- mouse"]
        Commands["Text Commands<br>- insert<br>- delete<br>- copy/paste"]
    end
    
    Entry --> TextState
    Entry --> TextRendering
    Entry --> InputHandling
    InputHandling --> Commands
    Commands --> TextState
```

The `Entry` widget demonstrates several important aspects of the UI framework:
- It extends the base `Widget` class
- It handles keyboard and mouse input
- It maintains internal state (text, caret, selection)
- It draws itself using the theme system
- It processes commands like copy/paste using the system clipboard

Sources: [src/ui/entry.cpp:46-84](). [src/ui/entry.cpp:256-498](). [src/ui/entry.cpp:531-605]().

## Conclusion

The UI framework in Aseprite provides a comprehensive system for building and managing graphical user interfaces. It uses a widget-based architecture with message passing for event handling, and a theming system for visual customization. Understanding this framework is essential for working with or extending Aseprite's user interface.

For more information about specific UI components, refer to other sections of this documentation.

Sources: [src/ui/manager.cpp](). [src/ui/widget.cpp](). [src/ui/theme.cpp](). [src/app/ui/skin/skin_theme.cpp]().

---

# Page: Widget Hierarchy and Lifecycle

# Widget Hierarchy and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h

</details>



## Purpose and Scope

This page documents the hierarchical structure of widgets in the UI framework and their lifecycle management. It covers the `ui::Widget` base class, parent-child relationships, window management under `ui::Manager`, widget state (focus, mouse, capture), and the complete lifecycle from construction through garbage collection.

For information about event processing and message dispatch, see [Event Loop and Message System](#2.1). For rendering details, see [Rendering System](#2.3). For theming and visual appearance, see [Theming and Styling](#2.4).

## Widget Base Class

The `ui::Widget` class is the fundamental building block of all UI elements. Every interactive component (buttons, windows, text boxes, etc.) inherits from this base class.

### Core Widget Properties

```mermaid
classDiagram
    class Widget {
        -WidgetType m_type
        -string m_id
        -int m_flags
        -Theme* m_theme
        -Style* m_style
        -Rect m_bounds
        -Widget* m_parent
        -int m_parentIndex
        -WidgetsList m_children
        -Region m_updateRegion
        +type() WidgetType
        +id() string
        +flags() int
        +parent() Widget*
        +children() WidgetsList
        +bounds() Rect
        +isVisible() bool
        +isEnabled() bool
        +hasFocus() bool
        +hasMouse() bool
        +hasCapture() bool
    }
```

Each widget maintains:
- **Type and Identity**: `m_type` identifies the widget type (button, window, etc.), `m_id` is an optional string identifier for finding widgets by name
- **Flags**: `m_flags` stores boolean properties like `HIDDEN`, `DISABLED`, `SELECTED`, `HAS_FOCUS`, `HAS_MOUSE`, `HAS_CAPTURE`, `FOCUS_STOP`, `DECORATIVE`, `DIRTY`, etc.
- **Position and Size**: `m_bounds` stores the widget's rectangle in parent coordinates
- **Hierarchy**: `m_parent` points to the parent widget, `m_parentIndex` stores position in parent's children list, `m_children` is the list of child widgets
- **Rendering**: `m_updateRegion` tracks dirty areas needing repaint

**Sources:** [src/ui/widget.h:49-488](), [src/ui/widget.cpp:69-118](), [src/ui/base.h:14-54]()

## Widget Hierarchy Structure

Widgets are organized in a tree structure where each widget can have multiple children and one parent (except the root `Manager`).

```mermaid
graph TD
    Manager["Manager<br/>(kManagerWidget)<br/>Root of widget tree"]
    Window1["Window<br/>(kWindowWidget)<br/>Top-level container"]
    Window2["Window<br/>(Desktop Window)"]
    Button["Button<br/>(kButtonWidget)"]
    Box["Box<br/>(Container)"]
    Label1["Label"]
    Label2["Label"]
    Entry["Entry<br/>(Text Input)"]
    
    Manager --> Window1
    Manager --> Window2
    Window1 --> Button
    Window1 --> Box
    Box --> Label1
    Box --> Entry
    Window2 --> Label2
    
    style Manager fill:#f9f9f9
    style Window1 fill:#f9f9f9
    style Window2 fill:#f9f9f9
```

### Parent-Child Relationships

The parent-child relationship is maintained through:
- `m_parent` pointer in each widget points to its parent
- `m_children` vector in parent contains all child widgets in order
- `m_parentIndex` stores the child's position in parent's `m_children` vector for O(1) access

Key navigation methods:
- `parent()` - Returns parent widget or `nullptr` for root
- `children()` - Returns const reference to children list
- `window()` - Traverses up to find containing `Window`
- `manager()` - Traverses up to find root `Manager`
- `nextSibling()` / `previousSibling()` - Navigate among siblings
- `firstChild()` / `lastChild()` - Access boundary children

**Sources:** [src/ui/widget.h:157-214](), [src/ui/widget.cpp:432-584]()

### Adding and Removing Children

```mermaid
sequenceDiagram
    participant P as Parent Widget
    participant C as Child Widget
    participant M as Manager
    
    Note over P,C: Adding Child
    P->>C: addChild(child)
    C->>C: Remove from old parent if any
    P->>P: Append to m_children
    P->>C: Set m_parent = this
    P->>C: Set m_parentIndex
    
    Note over P,C: Removing Child
    P->>M: removeMessagesFor(child, kPaintMessage)
    P->>M: freeWidget(child)
    P->>P: Erase from m_children
    P->>P: Update parentIndex for remaining children
    C->>C: Set m_parent = nullptr
```

Operations for managing children:
- `addChild(Widget* child)` - Adds widget to end of children list, removing from previous parent if any
- `removeChild(Widget* child)` - Removes widget from children, frees it from manager, updates remaining indices
- `removeAllChildren()` - Removes all children
- `insertChild(int index, Widget* child)` - Inserts child at specific position
- `replaceChild(Widget* oldChild, Widget* newChild)` - Swaps one child for another maintaining position
- `moveChildTo(Widget* thisChild, Widget* toThisPosition)` - Reorders children

When a child is removed, the manager is notified to:
1. Remove pending paint messages for the widget
2. Free the widget from manager state (focus, mouse, capture)
3. Clear the widget's parent reference

**Sources:** [src/ui/widget.cpp:586-713](), [src/ui/widget.h:209-214]()

## Manager and Window Management

The `ui::Manager` is the root of the widget hierarchy and manages all top-level windows.

### Manager as Root Widget

```mermaid
graph TD
    Manager["Manager<br/>type: kManagerWidget<br/>Owns Display<br/>Manages event loop"]
    Display["Display<br/>Native window wrapper<br/>Rendering surface"]
    Window1["Window 1<br/>(Foreground)"]
    Window2["Window 2<br/>(Background)"]
    Window3["Desktop Window<br/>(isDesktop=true)"]
    
    Manager -->|"m_display"| Display
    Manager -->|"children()[0]"| Window1
    Manager -->|"children()[1]"| Window2
    Manager -->|"children()[n]"| Window3
    
    Window1 -.->|"getTopWindow()"| Manager
    Window3 -.->|"getDesktopWindow()"| Manager
```

The Manager:
- Inherits from `Widget` with type `kManagerWidget`
- Contains a `Display` object wrapping the native OS window
- Direct children are `Window` widgets only
- Maintains a static `m_defaultManager` singleton pointer
- Manages global state: focus widget, mouse widget, capture widget

Key manager functions:
- `getTopWindow()` - Returns first child (top-most window in Z-order)
- `getDesktopWindow()` - Returns window with `isDesktop()` flag
- `getForegroundWindow()` - Returns window with `isForeground()` flag or desktop
- `getTopWindow()`, `getMouse()`, `getCapture()` - Access global widget state

**Sources:** [src/ui/manager.h:34-241](), [src/ui/manager.cpp:86-289](), [src/ui/manager.cpp:908-956]()

### Window Z-Order Management

Windows are stored in the Manager's children list with Z-order significance:
- Index 0 = top-most window
- Higher indices = further back in Z-order
- Desktop window is always last

When a window is clicked, it may be brought to the front via `handleWindowZOrder()`:

```mermaid
sequenceDiagram
    participant User
    participant Manager
    participant Window
    
    User->>Manager: Click on background window
    Manager->>Manager: handleWindowZOrder()
    Manager->>Manager: Check if can change Z-order
    Note over Manager: Cannot change if:<br/>- Window is desktop<br/>- Window is foreground<br/>- Top window is foreground
    Manager->>Manager: removeChild(window)
    Manager->>Manager: insertChild(0, window) or insertChild(pos)
    Manager->>Window: invalidate()
```

Windows marked `isOnTop()` are kept before regular windows in Z-order.

**Sources:** [src/ui/manager.cpp:738-792](), [src/ui/window.cpp:108-162]()

## Widget State Management

The Manager maintains three key global widget pointers representing current user interaction state.

### Focus, Mouse, and Capture State

```mermaid
stateDiagram-v2
    [*] --> NoFocus: App starts
    NoFocus --> WidgetA: setFocus(WidgetA)
    WidgetA --> WidgetB: setFocus(WidgetB)
    WidgetB --> NoFocus: freeFocus()
    
    state NoFocus {
        [*]
    }
    
    state WidgetA {
        HAS_FOCUS: flag set
        kFocusEnterMessage: sent
    }
    
    state WidgetB {
        HAS_FOCUS: flag set
        kFocusLeaveMessage: sent to A
        kFocusEnterMessage: sent to B
    }
```

Three global widget pointers tracked by Manager:
- **focus_widget**: Widget that has keyboard focus (receives key events), marked with `HAS_FOCUS` flag
- **mouse_widget**: Widget under mouse cursor, marked with `HAS_MOUSE` flag
- **capture_widget**: Widget capturing mouse (receives all mouse events), marked with `HAS_CAPTURE` flag

### Focus Management

Focus transitions generate `kFocusEnterMessage` and `kFocusLeaveMessage`:

```mermaid
sequenceDiagram
    participant M as Manager
    participant OldW as Old Focus Widget
    participant Ancestor as Common Ancestor
    participant NewW as New Focus Widget
    
    M->>M: setFocus(NewW)
    M->>M: Find common ancestor
    M->>OldW: kFocusLeaveMessage
    Note over OldW: propagateToParent = true
    M->>OldW: Remove HAS_FOCUS flag
    M->>M: focus_widget = NewW
    M->>NewW: kFocusEnterMessage
    Note over NewW: propagateToParent = true
    M->>NewW: Set HAS_FOCUS flag
```

Focus restrictions:
- Only widgets with `FOCUS_STOP` flag can receive focus
- Cannot focus `HIDDEN`, `DISABLED`, or `DECORATIVE` widgets
- Focus changes can come from keyboard (Tab), mouse clicks, or programmatic `setFocus()` calls
- `FocusMessage` includes a `Source` enum indicating how focus was acquired

**Sources:** [src/ui/manager.cpp:957-999](), [src/ui/message.h:99-126]()

### Mouse Tracking

The `mouse_widget` updates as the mouse moves. When it changes:

```mermaid
sequenceDiagram
    participant M as Manager
    participant OldW as Old Mouse Widget
    participant NewW as New Mouse Widget
    
    M->>M: Mouse moves
    M->>M: pick(mousePos) to find widget
    M->>M: setMouse(NewW)
    M->>OldW: kMouseLeaveMessage
    M->>M: mouse_widget = NewW
    M->>NewW: kMouseEnterMessage
    M->>NewW: kSetCursorMessage
```

Important considerations:
- If a widget has capture, `mouse_widget` stays as the captured widget
- `IGNORE_MOUSE` flag causes widgets to be transparent to picking
- Decorative widgets use special positioning logic

**Sources:** [src/ui/manager.cpp:1001-1049](), [src/ui/manager.cpp:796-851]()

### Mouse Capture

When a widget captures the mouse (typically on mouse down):

```mermaid
graph LR
    A["Widget A<br/>HAS_MOUSE<br/>Mouse down event"] --> B["Widget A<br/>HAS_CAPTURE<br/>Captures mouse"]
    B --> C["Widget A<br/>Receives all mouse events<br/>Even outside bounds"]
    C --> D["Widget A<br/>Mouse released<br/>Release capture"]
    D --> E["Normal mouse tracking<br/>resumes"]
```

Capture behavior:
- `setCapture(Widget*)` - Captures mouse to widget, calls `os::Window::captureMouse()`
- `freeCapture()` - Releases capture, calls `os::Window::releaseMouse()`
- While captured, the widget receives all mouse events regardless of mouse position
- Capture is automatically released when widget becomes hidden/disabled or is removed

**Sources:** [src/ui/manager.cpp:1051-1143](), [src/ui/manager.cpp:643-665]()

## Widget Lifecycle

Widgets go through several lifecycle stages from creation to destruction.

### Construction and Initialization

```mermaid
sequenceDiagram
    participant Code
    participant Widget
    participant Theme
    participant Manager
    
    Code->>Widget: new Widget(type)
    Widget->>Widget: Constructor
    Note over Widget: Set m_type, m_flags<br/>Initialize m_bounds, etc.
    Widget->>Widget: details::addWidget(this)
    Note over Widget: Add to global widget list
    
    Code->>Widget: initTheme()
    Widget->>Theme: onInitTheme(event)
    Note over Theme: Set style, fonts, borders<br/>Calculate sizes
    Widget->>Widget: Set INITIALIZED flag
    
    Code->>Manager: window->openWindow()
    Manager->>Manager: Add window to children
    Manager->>Widget: sendMessage(kOpenMessage)
```

Lifecycle stages:
1. **Construction**: Widget constructor initializes basic properties, registers widget globally via `details::addWidget()`
2. **Theme Initialization**: `initTheme()` is called to apply theme styling via `onInitTheme()`, sets `INITIALIZED` flag
3. **Layout**: `layout()` and `setBounds()` position and size the widget
4. **Opening**: When added to visible hierarchy, receives `kOpenMessage`

**Sources:** [src/ui/widget.cpp:69-137](), [src/ui/widget.h:52-61]()

### Widget Flags and State

Widgets maintain state through flags defined in `ui/base.h`:

| Flag | Meaning |
|------|---------|
| `HIDDEN` | Widget is not visible or clickable |
| `DISABLED` | Widget is visible but not usable |
| `SELECTED` | Widget is in selected/pressed state |
| `HAS_FOCUS` | Widget has keyboard focus |
| `HAS_MOUSE` | Mouse is over widget |
| `HAS_CAPTURE` | Widget has captured mouse |
| `FOCUS_STOP` | Widget can receive focus via Tab key |
| `FOCUS_MAGNET` | Widget wants focus when window opens |
| `DECORATIVE` | Widget is theme decoration (positioned differently) |
| `DIRTY` | Widget needs repaint |
| `INITIALIZED` | Widget has been initialized by theme |
| `IGNORE_MOUSE` | Widget doesn't process mouse messages |

Visibility and enabled state cascade through hierarchy:
- `isVisible()` returns true only if widget AND all ancestors are not `HIDDEN` and widget is under a visible Manager
- `isEnabled()` returns true only if widget AND all ancestors are not `DISABLED`

**Sources:** [src/ui/base.h:14-54](), [src/ui/widget.cpp:248-396]()

### Destruction and Garbage Collection

Widget destruction is deferred to avoid destroying widgets while they're being processed in the message loop.

```mermaid
sequenceDiagram
    participant Code
    participant Widget
    participant Manager
    participant GC as Garbage Collector
    
    Code->>Widget: deferDelete() or delete
    
    alt Direct delete
        Widget->>Widget: ~Widget() destructor
        Widget->>Widget: Delete all children first
        loop For each child
            Widget->>Widget: delete child
        end
        Widget->>Manager: freeWidget(this)
        Widget->>Manager: removeMessagesFor(this)
        Widget->>Widget: Remove from parent
        Widget->>Widget: details::removeWidget(this)
    else Deferred delete
        Widget->>Manager: addToGarbage(this)
        Note over Manager: Widget added to m_garbage list
        
        Manager->>Manager: collectGarbage()
        Note over Manager: Called when safe:<br/>- No pending messages<br/>- No active message pump
        Manager->>GC: Delete garbage widgets
        loop For each garbage widget
            GC->>Widget: delete widget
        end
        Manager->>Manager: m_garbage.clear()
    end
```

Destructor order ensures safety:
1. **Delete children first**: `~Widget()` deletes all children before breaking manager relationships
2. **Break manager relationships**: Calls `manager()->freeWidget(this)` to clear focus/mouse/capture if held
3. **Remove messages**: Calls `manager()->removeMessagesFor(this)` to remove pending messages
4. **Remove from parent**: Calls `m_parent->removeChild(this)` if has parent
5. **Unregister**: Calls `details::removeWidget(this)` to remove from global widget list

The garbage collection mechanism prevents crashes from deleting widgets during message processing:
- `deferDelete()` adds widget to `Manager::m_garbage` list
- `collectGarbage()` is called when message queue is empty and no active pumping
- Safe deletion points are when `used_msg_queue.empty()` and timeout allows

**Sources:** [src/ui/widget.cpp:88-127](), [src/ui/manager.cpp:253-289](), [src/ui/manager.cpp:891-895](), [src/ui/manager.cpp:1206-1373]()

### Widget Finding and Picking

Finding widgets in the hierarchy:

```mermaid
graph TD
    A["Finding Methods"] --> B["findChild(id)"]
    A --> C["findSibling(id)"]
    A --> D["pick(point)"]
    A --> E["pickFromScreenPos(screenPos)"]
    
    B --> B1["Searches this widget's children<br/>recursively by id"]
    C --> C1["Searches window's children<br/>by id"]
    D --> D1["Returns deepest visible widget<br/>at point in local coords"]
    E --> E1["Converts screen pos to local<br/>then calls pick()"]
```

Methods for locating widgets:
- `findChild(const char* id)` - Recursively searches children for widget with matching `id`
- `findChildT<T>(const char* id)` - Template version that returns typed pointer
- `findSibling(const char* id)` - Searches all children in containing window
- `pick(const gfx::Point& pt)` - Hit-tests point against widget hierarchy, returns deepest visible widget containing point
- `pickFromScreenPos(const gfx::Point& screenPos)` - Converts screen coordinates to local and picks

Picking algorithm traverses from parent to children, testing each widget's bounds and recursing into children to find the deepest (most specific) widget at the point. Widgets with `IGNORE_MOUSE` flag are skipped during picking.

**Sources:** [src/ui/widget.cpp:520-584](), [src/ui/widget.h:186-207]()

---

# Page: Rendering System

# Rendering System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/file/psd_format.cpp
- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/graphics.cpp
- src/ui/graphics.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h

</details>



## Purpose and Scope

The Rendering System manages how UI widgets are drawn to the screen in Aseprite. It encompasses invalidation tracking (dirty rectangles), paint message generation, the Graphics rendering context, and final display flipping. This system ensures efficient updates by only redrawing changed regions and maintains proper rendering order for overlapping widgets.

For information about the event loop and message dispatch that triggers rendering, see [Event Loop and Message System](#2.1). For widget hierarchy and lifecycle management, see [Widget Hierarchy and Lifecycle](#2.2). For theming and visual styling of widgets, see [Theming and Styling](#2.4).

## Core Components

### Graphics Class

The `ui::Graphics` class is the primary rendering context used by widgets to draw themselves. It wraps an `os::Surface` and provides coordinate transformation, clipping, and drawing operations.

```mermaid
graph TB
    Graphics["ui::Graphics<br/>(Rendering Context)"]
    Surface["os::Surface<br/>(Back Buffer)"]
    Display["ui::Display<br/>(Screen Manager)"]
    Widget["ui::Widget<br/>(UI Component)"]
    
    Graphics -->|"wraps"| Surface
    Graphics -->|"belongs to"| Display
    Widget -->|"draws via"| Graphics
    Graphics -->|"tracks dirty bounds"| Display
    
    subgraph "Drawing Operations"
        DrawOps["drawRect()<br/>fillRect()<br/>drawLine()<br/>drawSurface()<br/>drawText()"]
    end
    
    subgraph "State Management"
        StateOps["save()/restore()<br/>clipRect()<br/>setMatrix()"]
    end
    
    Graphics -->|"provides"| DrawOps
    Graphics -->|"provides"| StateOps
```

**Sources:** [src/ui/graphics.h:47-173](), [src/ui/graphics.cpp:42-73]()

The Graphics class is constructed with a Display and Surface reference, plus optional delta offsets (`m_dx`, `m_dy`) for coordinate transformation. All drawing operations are offset by these deltas, allowing parent widgets to provide coordinate systems to children.

| Component | Purpose | Key Methods |
|-----------|---------|-------------|
| `m_surface` | Target rendering surface (back buffer) | `getInternalSurface()` |
| `m_dx, m_dy` | Coordinate transformation offsets | `getInternalDeltaX/Y()` |
| `m_display` | Associated display for dirty tracking | `display()` |
| `m_dirtyBounds` | Accumulated dirty region during drawing | `dirty()` |

**Sources:** [src/ui/graphics.h:166-173](), [src/ui/graphics.cpp:42-72]()

### Drawing Operations

Graphics provides high-level drawing primitives that automatically:
1. Transform coordinates by `m_dx`/`m_dy` offsets
2. Lock the surface for pixel access
3. Track dirty bounds for display updates

```mermaid
graph LR
    Widget["Widget::onPaint()"]
    Graphics["Graphics::fillRect()"]
    Transform["Offset by m_dx, m_dy"]
    Lock["os::SurfaceLock"]
    Draw["Surface::drawRect()"]
    Dirty["Track dirty bounds"]
    
    Widget -->|"calls"| Graphics
    Graphics --> Transform
    Transform --> Dirty
    Dirty --> Lock
    Lock --> Draw
```

**Sources:** [src/ui/graphics.cpp:266-277](), [src/ui/graphics.cpp:158-176]()

Common drawing operations include:
- **Rectangles**: `drawRect()`, `fillRect()` - with Paint or gfx::Color
- **Lines**: `drawLine()`, `drawHLine()`, `drawVLine()`
- **Surfaces**: `drawSurface()`, `drawRgbaSurface()` - blit operations
- **Text**: `drawText()`, `drawUIText()`, `drawTextBlob()`
- **Regions**: `fillRegion()`, `fillAreaBetweenRects()`

**Sources:** [src/ui/graphics.h:78-150](), [src/ui/graphics.cpp:160-473]()

## Invalidation System

The invalidation system tracks which parts of the UI need to be redrawn. Widgets accumulate dirty regions, which are later intersected with their drawable areas to generate paint messages.

```mermaid
graph TB
    InvalidateCall["widget->invalidate()"]
    SetDirty["Set DIRTY flag"]
    UpdateRegion["Add to m_updateRegion"]
    PropagateUp["Propagate to parent"]
    ManagerInvalidate["Manager tracks dirty widgets"]
    
    InvalidateCall --> SetDirty
    InvalidateCall --> UpdateRegion
    SetDirty --> PropagateUp
    PropagateUp --> ManagerInvalidate
    
    subgraph "Widget State"
        DirtyFlag["DIRTY flag bit"]
        Region["m_updateRegion<br/>(gfx::Region)"]
    end
    
    SetDirty -.-> DirtyFlag
    UpdateRegion -.-> Region
```

**Sources:** [src/ui/widget.cpp:1124-1184](), [src/ui/manager.cpp:854-882]()

### Widget Invalidation

When a widget needs to be redrawn, it calls one of the invalidation methods:

```mermaid
sequenceDiagram
    participant Widget
    participant Manager
    participant Display
    
    Widget->>Widget: invalidate()
    Widget->>Widget: set DIRTY flag
    Widget->>Widget: add bounds to m_updateRegion
    Widget->>Manager: onInvalidateRegion()
    Manager->>Display: addInvalidRegion()
    
    Note over Widget: DIRTY flag set<br/>m_updateRegion updated
    Note over Manager: Knows which widgets need paint
```

**Sources:** [src/ui/widget.cpp:1310-1328](), [src/ui/manager.cpp:1205-1244]()

Invalidation can occur at three levels:
1. **Full widget**: `invalidate()` - invalidates entire widget bounds
2. **Rectangle**: `invalidateRect(rc)` - invalidates specific rectangle
3. **Region**: `invalidateRegion(rgn)` - invalidates complex region

All methods:
- Set the `DIRTY` flag on the widget
- Add the area to `m_updateRegion`
- Call `onInvalidateRegion()` which propagates to parent and eventually Manager
- For Manager, also updates the Display's invalid region

**Sources:** [src/ui/widget.cpp:1310-1328](), [src/ui/manager.cpp:1205-1244]()

### Dirty Flag Propagation

The `DIRTY` flag propagates up the widget hierarchy to ensure parent widgets know when children need repainting:

```mermaid
graph BT
    Child1["Child Widget<br/>DIRTY=1"]
    Child2["Child Widget<br/>DIRTY=0"]
    Parent["Parent Widget<br/>DIRTY=1"]
    Manager["Manager<br/>(tracks dirty root)"]
    
    Child1 -.->|"setDirtyFlag()"| Parent
    Child2 --> Parent
    Parent -.->|"propagates"| Manager
```

**Sources:** [src/ui/widget.cpp:1329-1338]()

The `setDirtyFlag()` method:
1. Sets `DIRTY` flag on the widget
2. Calls `setDirtyFlag()` on parent recursively
3. Stops at Manager (root widget)

This ensures `Manager::flushRedraw()` can walk the tree and find all dirty widgets efficiently.

**Sources:** [src/ui/widget.cpp:1329-1338]()

## Paint Message Generation

The `flushRedraw()` process converts dirty widgets and their update regions into `PaintMessage` instances that are dispatched to widgets.

```mermaid
graph TB
    FlushRedraw["Manager::flushRedraw()"]
    Queue["Queue of dirty widgets"]
    CheckDirty["Check DIRTY flag"]
    GetDrawable["getDrawableRegion()"]
    Intersect["Intersect with m_updateRegion"]
    CreateMsg["Create PaintMessage for each rect"]
    Enqueue["enqueueMessage()"]
    DisplayDirty["Display::addInvalidRegion()"]
    
    FlushRedraw --> Queue
    Queue --> CheckDirty
    CheckDirty -->|"visible"| GetDrawable
    GetDrawable --> Intersect
    Intersect -->|"for each rect"| CreateMsg
    CreateMsg --> Enqueue
    Intersect --> DisplayDirty
    
    subgraph "Widget::flushRedraw()"
        Queue
        CheckDirty
        GetDrawable
    end
```

**Sources:** [src/ui/widget.cpp:1124-1184](), [src/ui/manager.cpp:854-882]()

### The flushRedraw Process

When `Manager::dispatchMessages()` determines rendering is needed, it calls `Manager::flushRedraw()` which calls `Widget::flushRedraw()` on itself (the root):

1. **Queue Processing**: Process widgets with `DIRTY` flag using breadth-first traversal
2. **Visibility Check**: Skip hidden widgets
3. **Child Processing**: Add dirty children to queue (propagate down)
4. **Region Calculation**: For each dirty widget with non-empty `m_updateRegion`:
   - Get drawable region (intersects with parent bounds, clips top windows, etc.)
   - Intersect drawable region with `m_updateRegion`
5. **Message Generation**: Create `PaintMessage` for each rectangle in the intersected region
   - Messages include a `count` parameter (counts down to 0 for the last message)
6. **Display Tracking**: Add the final region to Display's invalid region for flipping
7. **Cleanup**: Clear `m_updateRegion` on each processed widget

**Sources:** [src/ui/widget.cpp:1124-1184]()

### Drawable Region Calculation

The `getDrawableRegion()` method determines the actual visible area of a widget by applying multiple clipping operations:

```mermaid
graph TB
    Start["getDrawableRegion()"]
    GetRegion["Get widget region<br/>(bounds or window mask)"]
    CutTop["Cut top windows<br/>(kCutTopWindows flag)"]
    CutChildren["Cut children areas<br/>(unless kUseChildArea)"]
    ClipParents["Intersect with parent bounds<br/>(up to Manager)"]
    ClipView["Intersect with View viewport<br/>(if inside a View)"]
    Result["Final drawable region"]
    
    Start --> GetRegion
    GetRegion --> CutTop
    CutTop --> CutChildren
    CutChildren --> ClipParents
    ClipParents --> ClipView
    ClipView --> Result
```

**Sources:** [src/ui/widget.cpp:877-954]()

The method takes `DrawableRegionFlags`:
- `kCutTopWindows`: Subtract regions of windows on top
- `kUseChildArea`: Include child areas (normally excluded)

This ensures widgets only draw in their visible portions, accounting for overlapping windows, parent clipping, and scroll viewports.

**Sources:** [src/ui/widget.cpp:877-954]()

## Rendering Pipeline

Once paint messages are dispatched, widgets render themselves through the `onPaint()` event handler. The rendering order and transparency handling ensure proper visual composition.

```mermaid
sequenceDiagram
    participant Manager
    participant Widget
    participant Graphics
    participant Surface
    participant Display
    
    Manager->>Manager: flushRedraw()
    Manager->>Widget: sendMessage(PaintMessage)
    Widget->>Widget: onProcessMessage()
    Widget->>Widget: paintEvent(Graphics)
    
    alt Widget is transparent
        Widget->>Widget: enableFlags(HIDDEN)
        Widget->>Parent: parent->paint(Graphics, region)
        Note over Parent: Draw parent background
        Widget->>Widget: disableFlags(HIDDEN)
    end
    
    Widget->>Widget: onPaint(PaintEvent)
    Widget->>Graphics: fillRect(), drawText(), etc.
    Graphics->>Surface: Lock and draw
    Graphics->>Display: Track dirty bounds
    
    Note over Manager: After all paint messages...
    Manager->>Display: flipDisplay()
    Display->>Display: Present back buffer to screen
```

**Sources:** [src/ui/widget.cpp:1237-1292](), [src/ui/manager.cpp:854-882]()

### Paint Event Handling

When a widget receives a `kPaintMessage`, the dispatch flows through several stages:

1. **Message Reception**: `Widget::onProcessMessage()` receives `kPaintMessage`
2. **Paint Event Call**: Calls `Widget::paintEvent()` with Graphics context
3. **Transparency Handling**: If `isTransparent()`:
   - Temporarily hide widget (`HIDDEN` flag)
   - Call parent's `paint()` to draw background
   - Restore widget visibility
4. **Widget Drawing**: Call `onPaint(PaintEvent)` where widget draws itself
5. **Region Tracking**: Graphics accumulates dirty bounds

**Sources:** [src/ui/widget.cpp:1237-1292]()

### Transparent Widget Rendering

Widgets with the `TRANSPARENT` flag need their parent rendered first as a background:

```mermaid
graph TB
    PaintCall["paintEvent(graphics)"]
    CheckTrans["isTransparent()?"]
    Hide["Set HIDDEN flag"]
    GetParent["Find parent widget"]
    DrawParent["parent->paint(graphics, region)"]
    Restore["Clear HIDDEN flag"]
    DrawSelf["onPaint(ev)"]
    
    PaintCall --> CheckTrans
    CheckTrans -->|"yes"| Hide
    Hide --> GetParent
    GetParent --> DrawParent
    DrawParent --> Restore
    CheckTrans -->|"no"| DrawSelf
    Restore --> DrawSelf
```

**Sources:** [src/ui/widget.cpp:1239-1287]()

The transparency mechanism:
- Temporarily hides the widget to prevent infinite recursion
- Requests parent to paint its background through the clip region
- For Windows with own displays, fills with transparent color
- Ensures proper compositing of semi-transparent UI elements

**Sources:** [src/ui/widget.cpp:1239-1287]()

### Rendering Order

Widgets are painted in a specific order determined by the `paint()` method that uses a queue-based traversal:

1. **Queue Initialization**: Start with root widget
2. **Visibility Check**: Skip hidden widgets
3. **Child Queueing**: Add all visible children to queue
4. **Region Intersection**: Intersect widget's drawable region with the requested paint region
5. **Graphics Creation**: Create offset Graphics context for widget bounds
6. **Paint Call**: Call `paintEvent()` for each rectangle in intersected region

**Sources:** [src/ui/widget.cpp:1196-1235]()

This ensures:
- Parents are painted before children
- Only visible portions are rendered
- Each widget has its own coordinate system (via Graphics offsets)

**Sources:** [src/ui/widget.cpp:1196-1235]()

## Display Flipping and Back-Buffering

The final stage of rendering is presenting the back buffer to the screen. The Display manages the back buffer surface and flipping operations.

```mermaid
graph TB
    FlushRedraw["Manager::flushRedraw()"]
    PaintMsgs["Process paint messages"]
    PumpQueue["Manager::pumpQueue()"]
    Accumulate["Display accumulates<br/>dirty regions"]
    FlipAll["Manager::flipAllDisplays()"]
    FlipOne["Display::flipDisplay()"]
    InvalidRegion["Get invalid region"]
    DrawToScreen["os::Window::invalidateRegion()"]
    Present["OS presents back buffer"]
    
    FlushRedraw --> PaintMsgs
    PaintMsgs --> Accumulate
    PaintMsgs --> PumpQueue
    PumpQueue --> FlipAll
    FlipAll --> FlipOne
    FlipOne --> InvalidRegion
    InvalidRegion --> DrawToScreen
    DrawToScreen --> Present
    
    subgraph "Manager::dispatchMessages()"
        FlushRedraw
        PumpQueue
        FlipAll
    end
```

**Sources:** [src/ui/manager.cpp:854-882](), [src/ui/manager.cpp:315-325]()

### Display Flipping Process

After paint messages are processed, `Manager::flipAllDisplays()` updates all native windows:

1. **Flip Main Display**: `m_display.flipDisplay()`
2. **Flip Window Displays**: For each window with own display, call `window->display()->flipDisplay()`

Each Display's `flipDisplay()` method:
- Retrieves the invalid region accumulated during rendering
- Calls `os::Window::invalidateRegion()` to mark OS-level dirty areas
- The OS/windowing system presents the back buffer to the screen

**Sources:** [src/ui/manager.cpp:315-325](), [src/ui/display.cpp:221-235]()

### Three-Phase Rendering Cycle

The complete rendering cycle in `Manager::dispatchMessages()`:

| Phase | Description | Key Operations |
|-------|-------------|----------------|
| **1. Event Collection** | Gather OS events and generate messages | `generateMessages()` |
| **2. Message Dispatch** | Process messages, widgets invalidate | `pumpQueue()` |
| **3. Rendering** | Generate paint messages, render, flip | `flushRedraw()`, `pumpQueue()`, `flipAllDisplays()` |

**Sources:** [src/ui/manager.cpp:854-882]()

### Dirty Bounds Tracking

Graphics automatically tracks dirty bounds during drawing operations:

```mermaid
sequenceDiagram
    participant Widget
    participant Graphics
    participant Surface
    participant Display
    
    Widget->>Graphics: fillRect(color, rect)
    Graphics->>Graphics: dirty(offsetRect)
    Note over Graphics: Accumulate in m_dirtyBounds
    Graphics->>Surface: Lock and draw
    
    Note over Graphics: During ~Graphics() destructor
    Graphics->>Display: dirtyRect(m_dirtyBounds)
    Display->>Display: Add to invalid region
```

**Sources:** [src/ui/graphics.cpp:66-72](), [src/ui/graphics.cpp:266-277]()

Each drawing operation calls `Graphics::dirty()` which:
- Offsets the rectangle by `m_dx`/`m_dy`
- Accumulates into `m_dirtyBounds`
- On Graphics destruction, passes dirty bounds to Display via `dirtyRect()`

**Sources:** [src/ui/graphics.cpp:66-72](), [src/ui/graphics.cpp:532-555]()

## Double-Buffering

Widgets can opt into double-buffering via the `DOUBLE_BUFFERED` flag. This creates a separate back-buffer for the widget, useful for complex rendering or animations.

```mermaid
graph TB
    NormalWidget["Normal Widget"]
    DoubleBuffered["DOUBLE_BUFFERED Widget"]
    DirectSurface["Manager's Surface<br/>(Display back buffer)"]
    TempSurface["Widget's os::Surface<br/>(Temporary buffer)"]
    
    NormalWidget -->|"draws to"| DirectSurface
    DoubleBuffered -->|"1. draws to"| TempSurface
    DoubleBuffered -->|"2. blits to"| DirectSurface
    
    Note["Graphics::getGraphics()<br/>creates temp surface if needed"]
    DoubleBuffered -.-> Note
```

**Sources:** [src/ui/widget.cpp:1340-1361]()

The `Widget::getGraphics()` method:
- Checks `DOUBLE_BUFFERED` flag
- If set, creates a temporary `os::Surface` for the clip bounds
- Returns Graphics wrapping this temp surface
- Widget draws to temp surface
- Temp surface is blitted to main display surface

**Sources:** [src/ui/widget.cpp:1340-1361]()

## Key Classes and Methods Reference

| Class | Key Methods | Purpose |
|-------|-------------|---------|
| `ui::Graphics` | `fillRect()`, `drawText()`, `drawSurface()` | Rendering context with coordinate transformation |
| `ui::Widget` | `invalidate()`, `flushRedraw()`, `onPaint()` | Base class for all UI elements with paint support |
| `ui::Manager` | `flushRedraw()`, `flipAllDisplays()`, `dispatchMessages()` | Orchestrates rendering pipeline |
| `ui::Display` | `addInvalidRegion()`, `flipDisplay()`, `dirtyRect()` | Manages display surface and invalid regions |
| `ui::PaintMessage` | `rect()`, `count()` | Message containing region to paint |

**Sources:** [src/ui/graphics.h:47-173](), [src/ui/widget.h:295-320](), [src/ui/manager.h:34-153](), [src/ui/display.h:1-100](), [src/ui/message.h:149-164]()

---

# Page: Theming and Styling

# Theming and Styling

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/extensions/aseprite-theme/dark/sheet.png
- data/extensions/aseprite-theme/dark/theme.xml
- data/extensions/aseprite-theme/sheet.png
- data/extensions/aseprite-theme/theme.xml
- src/app/commands/apply.cpp
- src/app/ui/skin/skin_theme.cpp
- src/app/ui/skin/skin_theme.h
- src/ui/style.cpp
- src/ui/style.h
- src/ui/theme.cpp
- src/ui/theme.h

</details>



This document describes the theming and styling system used to define the visual appearance of Aseprite's user interface. The system uses declarative XML definitions combined with sprite sheets to create scalable, state-aware UI themes.

For information about the UI rendering system, see [Rendering System](#2.3). For widget hierarchy and lifecycle, see [Widget Hierarchy and Lifecycle](#2.2).

## Architecture Overview

The theming system consists of several interconnected components:

```mermaid
graph TB
    subgraph "Theme Definition"
        ThemeXML["theme.xml<br/>Visual Definitions"]
        FontsXML["fonts.xml<br/>Font Definitions"]
        SheetPNG["sheet.png<br/>Sprite Sheet Image"]
    end
    
    subgraph "Build System"
        GenTool["gen executable<br/>Code Generator"]
        ThemeHeader["theme.xml.h<br/>Generated C++ Code"]
        
        GenTool -->|"reads"| ThemeXML
        GenTool -->|"generates"| ThemeHeader
    end
    
    subgraph "Runtime Theme Management"
        SkinTheme["SkinTheme<br/>Theme Manager"]
        Style["ui::Style<br/>Widget Style"]
        Layer["Style::Layer<br/>Rendering Layer"]
        SkinPart["SkinPart<br/>Sprite Region"]
        
        SkinTheme -->|"manages"| Style
        Style -->|"composed of"| Layer
        SkinTheme -->|"provides"| SkinPart
        Layer -->|"references"| SkinPart
    end
    
    subgraph "Widget Rendering"
        Widget["ui::Widget"]
        Graphics["ui::Graphics"]
        ThemeBase["ui::Theme"]
        
        Widget -->|"uses"| Style
        ThemeBase -->|"paints via"| Graphics
        SkinTheme -->|"inherits"| ThemeBase
    end
    
    ThemeXML -.->|"defines"| Style
    ThemeXML -.->|"defines"| SkinPart
    FontsXML -.->|"defines fonts"| SkinTheme
    SheetPNG -.->|"sliced into"| SkinPart
    SkinTheme -->|"applies to"| Widget
```

**Theme Definition and Loading Flow Diagram**

Sources: [src/app/ui/skin/skin_theme.cpp:1-1085](), [src/app/ui/skin/skin_theme.h:1-232](), [src/ui/theme.h:1-206](), [data/extensions/aseprite-theme/theme.xml:1-900]()

## Theme Definition Files

### theme.xml Structure

The `theme.xml` file is the primary definition file for a theme. It contains five main sections:

| Section | Purpose | Key Attributes |
|---------|---------|----------------|
| `<fonts>` | Define font mappings for UI elements | `id`, `font`, `size`, `mnemonics` |
| `<dimensions>` | Define standard measurements (scrollbar size, tab height, etc.) | `id`, `value` |
| `<colors>` | Define color palette for all UI elements | `id`, `value` (hex color) |
| `<parts>` | Define sprite sheet regions for visual elements | `id`, `x`, `y`, `w`, `h`, `focusx`, `focusy` |
| `<styles>` | Define widget styles composed of layers | `id`, `extends`, `margin`, `border`, `padding`, `font` |

**Example theme.xml structure:**

```xml
<theme name="Default" screenscaling="2" uiscaling="1">
    <fonts>
        <font id="default" font="Aseprite"/>
        <font id="mini" font="Aseprite Mini" mnemonics="off"/>
    </fonts>
    <dimensions>
        <dim id="scrollbar_size" value="12"/>
        <dim id="tabs_height" value="17"/>
    </dimensions>
    <colors>
        <color id="text" value="#000000"/>
        <color id="face" value="#d3cbbe"/>
    </colors>
    <parts>
        <part id="button_normal" x="48" y="0" w1="4" w2="6" w3="4" h1="4" h2="6" h3="6"/>
        <part id="cursor_normal" x="80" y="0" w="16" h="16" focusx="0" focusy="0"/>
    </parts>
    <styles>
        <style id="button">
            <background part="button_normal" state=""/>
            <background part="button_hot" state="mouse"/>
            <text color="button_normal_text" align="center middle"/>
        </style>
    </styles>
</theme>
```

Sources: [data/extensions/aseprite-theme/theme.xml:1-900](), [src/app/ui/skin/skin_theme.cpp:510-1085]()

### Sprite Sheet Parts

Parts define regions in the sprite sheet image. They support two formats:

**1. Simple Parts** - Single rectangular region:
- Attributes: `x`, `y`, `w`, `h`
- Used for icons, cursors, and non-scalable elements

**2. 9-Slice Parts** - Scalable borders with center:
- Attributes: `x`, `y`, `w1`, `w2`, `w3`, `h1`, `h2`, `h3`
- Creates 8 border regions (NW, N, NE, E, SE, S, SW, W) plus center
- Allows widgets to scale without distorting corners

```mermaid
graph LR
    subgraph "9-Slice Part Layout"
        NW["NW<br/>w1×h1"]
        N["N<br/>w2×h1"]
        NE["NE<br/>w3×h1"]
        W["W<br/>w1×h2"]
        C["Center<br/>w2×h2"]
        E["E<br/>w3×h2"]
        SW["SW<br/>w1×h3"]
        S["S<br/>w2×h3"]
        SE["SE<br/>w3×h3"]
    end
    
    NW --> N --> NE
    W --> C --> E
    SW --> S --> SE
```

**9-Slice Part Structure**

Sources: [src/app/ui/skin/skin_theme.cpp:690-744](), [data/extensions/aseprite-theme/theme.xml:151-154]()

### Font Loading

Fonts are loaded from `fonts.xml` and can be of three types:

| Font Type | Attribute | Description |
|-----------|-----------|-------------|
| SpriteSheet | `type="spritesheet"` | Bitmap fonts from image files |
| TrueType | `type="truetype"` | TTF/OTF fonts with platform-specific paths |
| System | `system="..."` | System-installed fonts by family name |

Font loading process:
1. Load fonts from `fonts/fonts.xml` via `loadFontData()`
2. Load theme-specific fonts from `theme.xml`
3. Override with user preferences if configured

Sources: [src/app/ui/skin/skin_theme.cpp:435-454](), [src/app/ui/skin/skin_theme.cpp:532-593](), [src/app/ui/skin/skin_theme.cpp:204-359]()

### Code Generation

The `gen` tool processes `theme.xml` at build time to generate `theme.xml.h`, which provides type-safe C++ accessors for theme resources. This allows the theme system to validate resource IDs at compile time.

```mermaid
graph LR
    ThemeXML["theme.xml"] -->|"gen tool"| GeneratedH["theme.xml.h"]
    GeneratedH -->|"provides accessors"| SkinTheme["SkinTheme class"]
    SkinTheme -->|"inherits"| ThemeFile["ThemeFile&lt;SkinTheme&gt;"]
    ThemeFile -->|"generated methods"| Accessors["styles.button()<br/>colors.text()<br/>dimensions.scrollbarSize()"]
```

**Code Generation Flow**

Sources: [src/app/ui/skin/skin_theme.h:50-51](), Diagram 1 from high-level architecture

## SkinTheme Class

`SkinTheme` is the main theme manager that loads and provides access to all theme resources.

### Key Responsibilities

```mermaid
graph TB
    SkinTheme["SkinTheme"]
    
    SkinTheme -->|"loads & manages"| Resources["Resources"]
    Resources --> Fonts["Fonts<br/>default, mini, custom"]
    Resources --> Colors["Colors<br/>by ID"]
    Resources --> Dimensions["Dimensions<br/>by ID"]
    Resources --> Parts["SkinParts<br/>sprite regions"]
    Resources --> Styles["Styles<br/>by ID"]
    Resources --> Cursors["Cursors<br/>by type/name"]
    
    SkinTheme -->|"provides"| Sheet["Sprite Sheets"]
    Sheet --> ScaledSheet["m_sheet<br/>scaled"]
    Sheet --> UnscaledSheet["m_unscaledSheet<br/>original"]
```

**SkinTheme Resource Management**

Sources: [src/app/ui/skin/skin_theme.h:58-227](), [src/app/ui/skin/skin_theme.cpp:379-402]()

### Loading Process

The theme loading process follows this sequence:

1. **Load default theme** - `loadAll(defaultThemeId)` loads the base theme
2. **Load selected theme** - If user selected a different theme, load it on top
3. **Backward compatibility** - Copy missing styles from default theme
4. **Apply user preferences** - Override fonts if user configured custom fonts

```mermaid
sequenceDiagram
    participant Prefs as Preferences
    participant ST as SkinTheme
    participant BC as BackwardCompatibility
    participant FS as File System
    
    Prefs->>ST: onRegenerateTheme()
    ST->>ST: loadAll(defaultTheme, backward)
    ST->>FS: Find theme path
    ST->>ST: loadSheet()
    Note over ST: Load sheet.png<br/>Create scaled version
    ST->>ST: loadXml(backward)
    Note over ST: Parse theme.xml<br/>Load fonts, colors, parts, styles
    
    alt User theme selected
        ST->>BC: copyingStyles()
        ST->>ST: loadAll(selectedTheme, backward)
        BC->>BC: removeExistentStyles()
        BC->>BC: copyMissingStyles()
        Note over BC: Ensure all default<br/>styles exist
    end
    
    ST->>Prefs: Check custom fonts
    alt Custom fonts configured
        ST->>ST: Override default/mini fonts
    end
```

**Theme Loading Sequence**

Sources: [src/app/ui/skin/skin_theme.cpp:404-433](), [src/app/ui/skin/skin_theme.cpp:456-469](), [src/app/ui/skin/skin_theme.cpp:73-140]()

### Resource Accessor Methods

`SkinTheme` provides several methods to access theme resources at runtime:

| Method | Returns | Purpose |
|--------|---------|---------|
| `getStyleById(id)` | `ui::Style*` | Get style by string ID |
| `getPartById(id)` | `SkinPartPtr` | Get sprite sheet part by ID |
| `getColorById(id)` | `gfx::Color` | Get color by ID |
| `getDimensionById(id)` | `int` | Get dimension by ID (scaled) |
| `getCursorById(id)` | `ui::Cursor*` | Get cursor by ID |
| `getStandardCursor(type)` | `ui::Cursor*` | Get standard cursor by type |
| `getDefaultFont()` | `text::FontRef` | Get default UI font |
| `getMiniFont()` | `text::FontRef` | Get mini font |

Sources: [src/app/ui/skin/skin_theme.h:123-176](), [src/app/ui/skin/skin_theme.cpp:362-377]()

## Style System

### ui::Style Class

The `ui::Style` class defines the visual properties of a widget. Styles are composed of multiple layers that render in sequence.

```mermaid
classDiagram
    class Style {
        -string m_id
        -Border m_margin
        -Border m_border
        -Border m_padding
        -Size m_minSize
        -Size m_maxSize
        -Size m_gap
        -FontRef m_font
        -bool m_mnemonics
        -Layers m_layers
        +margin() Border
        +border() Border
        +padding() Border
        +font() FontRef
        +layers() Layers
        +addLayer(layer)
    }
    
    class Layer {
        <<inner class>>
        -Type m_type
        -int m_flags
        -int m_align
        -Color m_color
        -SurfaceRef m_icon
        -SurfaceRef m_spriteSheet
        -Rect m_spriteBounds
        -Rect m_slicesBounds
        -Point m_offset
        +type() Type
        +flags() int
        +color() Color
        +icon() Surface
    }
    
    class LayerType {
        <<enumeration>>
        kBackground
        kBackgroundBorder
        kBorder
        kIcon
        kText
        kNewLayer
    }
    
    Style "1" *-- "many" Layer
    Layer --> LayerType
```

**Style and Layer Class Structure**

Sources: [src/ui/style.h:31-151](), [src/ui/style.cpp:34-93]()

### Layer Types and Composition

Each style contains multiple layers that are rendered in order. Layer types determine what each layer renders:

| Layer Type | Purpose | Key Properties |
|------------|---------|----------------|
| `kBackground` | Solid background or tiled pattern | `color`, `spriteSheet`, `spriteBounds` |
| `kBackgroundBorder` | Background with automatic border inset | `spriteBounds`, `slicesBounds` |
| `kBorder` | Widget border using 9-slice | `spriteBounds`, `slicesBounds` |
| `kIcon` | Icon image | `icon`, `align`, `offset` |
| `kText` | Text rendering | `color`, `align`, `offset` |
| `kNewLayer` | Insertion point marker | Internal use only |

**Layer XML Example:**
```xml
<style id="button">
    <background-border part="button_normal"/>
    <text color="button_normal_text" align="center middle"/>
</style>
```

Sources: [src/ui/style.h:35-43](), [src/ui/theme.cpp:398-601]()

### State-Dependent Rendering

Layers can be conditional based on widget state flags:

| Flag | Condition | Binary Value |
|------|-----------|--------------|
| `kMouse` | Widget has mouse hover | 1 |
| `kFocus` | Widget has keyboard focus | 2 |
| `kSelected` | Widget is selected | 4 |
| `kDisabled` | Widget is disabled | 8 |
| `kCapture` | Widget has mouse capture | 16 |

Multiple flags can be combined. The rendering system selects the most specific matching layer for each layer type.

```xml
<style id="button">
    <!-- Default state -->
    <background part="button_normal" state=""/>
    <!-- Mouse hover -->
    <background part="button_hot" state="mouse"/>
    <!-- Selected (pressed) -->
    <background part="button_selected" state="selected"/>
    <!-- Disabled -->
    <background part="button_normal" state="disabled"/>
    <text color="disabled" state="disabled"/>
</style>
```

Sources: [src/ui/style.h:46](), [src/ui/theme.cpp:47-78](), [src/ui/theme.cpp:106-129]()

## Widget Styling and Painting

### Style Application

Widgets receive their style during initialization via `Theme::initWidget()`:

```mermaid
sequenceDiagram
    participant W as Widget
    participant T as Theme
    participant S as Style
    
    W->>T: initWidget(widget)
    T->>T: Determine widget type
    T->>S: Lookup or create style
    T->>W: setStyle(style)
    T->>W: setFont(font)
    
    alt ScrollBar widget
        T->>W: setThumbStyle(thumbStyle)
    end
```

**Widget Style Initialization**

Sources: [src/ui/theme.cpp:156-191](), [src/app/ui/skin/skin_theme.cpp:1-1085]()

### Painting Pipeline

The painting process renders each layer in sequence:

```mermaid
graph TB
    Paint["paintWidget()"]
    Info["Create PaintWidgetPartInfo"]
    Paint --> Info
    
    Info --> GetFlags["Get style flags from<br/>widget state"]
    GetFlags --> ForEach["for_each_layer()"]
    
    ForEach --> SelectLayer["Select best matching<br/>layer for state"]
    SelectLayer --> PaintLayer["paintLayer()"]
    
    PaintLayer --> Type{Layer Type?}
    
    Type -->|Background| DrawBg["Draw background<br/>fill or pattern"]
    Type -->|BackgroundBorder| DrawBgBorder["Draw 9-slice<br/>update bounds"]
    Type -->|Border| DrawBorder["Draw 9-slice border"]
    Type -->|Icon| DrawIcon["Draw icon surface"]
    Type -->|Text| DrawText["Draw text with font"]
    
    DrawBg --> UpdateRC["Update render rect"]
    DrawBgBorder --> UpdateRC
    DrawBorder --> UpdateRC
    DrawIcon --> UpdateRC
    DrawText --> UpdateRC
    
    UpdateRC --> NextLayer{More layers?}
    NextLayer -->|Yes| SelectLayer
    NextLayer -->|No| Done["Painting complete"]
```

**Widget Painting Pipeline**

Sources: [src/ui/theme.cpp:249-305](), [src/ui/theme.cpp:383-601]()

### 9-Slice Rendering

The `drawSlices()` function handles scalable rendering of bordered elements:

1. **Corner slices** - Drawn at fixed size from sprite sheet
2. **Edge slices** - Stretched or tiled along edges
3. **Center slice** - Stretched or tiled to fill interior (optional)

The `slicesBounds` rectangle defines the interior region in the sprite sheet. This region determines how much to inset the rendered bounds.

Sources: [src/ui/theme.cpp:143-149](), [src/app/ui/skin/skin_theme.cpp:690-744](), [src/ui/theme.cpp:401-485]()

## Size Calculation

### Metrics Calculation

The theme calculates widget sizes by examining all layers:

```mermaid
graph TB
    CalcSize["calcSizeHint(widget, style)"]
    CalcSize --> Init["Initialize:<br/>borderHint = 0<br/>textHint = 0<br/>iconHint = 0"]
    
    Init --> Loop["For each layer"]
    Loop --> Measure["measureLayer()"]
    
    Measure --> LayerType{Layer Type?}
    
    LayerType -->|Background/Border| UpdateBorder["Update borderHint<br/>from slicesBounds"]
    LayerType -->|Text| UpdateText["Calculate text size<br/>Update textHint"]
    LayerType -->|Icon| UpdateIcon["Get icon size<br/>Update iconHint"]
    
    UpdateBorder --> NextLayer{More layers?}
    UpdateText --> NextLayer
    UpdateIcon --> NextLayer
    
    NextLayer -->|Yes| Loop
    NextLayer -->|No| Combine["Combine hints"]
    
    Combine --> Result["sizeHint = padding +<br/>max(textHint, iconHint) +<br/>borderHint"]
```

**Size Hint Calculation Flow**

The final size respects `minSize` and `maxSize` constraints from the style definition.

Sources: [src/ui/theme.cpp:603-707](), [src/ui/theme.cpp:629-697]()

## Theme Preferences and Scaling

### UI Scaling

Themes can specify preferred scaling factors:

| Attribute | Purpose | Default |
|-----------|---------|---------|
| `screenscaling` | Recommended screen pixel density multiplier | -1 (unspecified) |
| `uiscaling` | Recommended UI element scale factor | -1 (unspecified) |

When loading a theme, dimensions and sprite coordinates are multiplied by the current `guiscale()` value. The theme stores both scaled and unscaled versions of resources.

Sources: [src/app/ui/skin/skin_theme.cpp:516-529](), [src/app/ui/skin/skin_theme.h:62-63]()

### User Font Overrides

Users can override theme fonts via preferences. The preference system stores `FontInfo` objects that specify:
- Font family name or file path
- Font size
- Antialiasing and hinting settings

```mermaid
graph LR
    Prefs["Preferences<br/>pref.theme.font<br/>pref.theme.miniFont"]
    Prefs --> Check{Custom font?}
    Check -->|No| UseTheme["Use theme font"]
    Check -->|Yes| LoadCustom["Load custom font<br/>from FontInfo"]
    LoadCustom --> Override["Override default/mini font"]
    UseTheme --> Apply["Apply to widgets"]
    Override --> Apply
```

**Font Override Flow**

Sources: [src/app/ui/skin/skin_theme.cpp:606-621](), [src/app/ui/skin/skin_theme.h:65-66]()

## Extension and Customization

### Creating Custom Themes

To create a custom theme:

1. **Create theme directory structure:**
   ```
   extensions/my-theme/
   ├── package.json
   ├── theme.xml
   └── sheet.png
   ```

2. **Define package.json:**
   ```json
   {
     "name": "my-theme",
     "displayName": "My Theme",
     "version": "1.0",
     "categories": ["Themes"]
   }
   ```

3. **Create theme.xml** with required sections (fonts, dimensions, colors, parts, styles)

4. **Create sheet.png** with all visual elements arranged according to part definitions

5. **Install to extensions directory** or package as `.aseprite-extension`

Sources: [src/app/ui/skin/skin_theme.cpp:66](), [src/app/ui/skin/skin_theme.cpp:463-468]()

### Style Inheritance

Styles support inheritance via the `extends` attribute:

```xml
<style id="base_button">
    <background-border part="button_normal"/>
    <text color="button_normal_text" align="center middle"/>
</style>

<style id="special_button" extends="base_button">
    <!-- Inherits layers from base_button -->
    <!-- Override specific layers -->
    <text color="special_text" align="center middle"/>
</style>
```

The derived style inherits all layers from the base style, then applies its own layer definitions on top.

Sources: [src/app/ui/skin/skin_theme.cpp:797-800](), [src/ui/style.cpp:34-47]()

### Backward Compatibility

The `BackwardCompatibility` class ensures themes missing certain styles can still function by copying missing style definitions from the default theme:

1. During default theme load, clone all `<style>` elements
2. During custom theme load, remove existent styles from cloned set
3. Copy remaining (missing) styles to custom theme's XML

This allows older themes to work with newer Aseprite versions that may require additional styles.

Sources: [src/app/ui/skin/skin_theme.cpp:73-140](), [src/app/ui/skin/skin_theme.cpp:786-789]()

---

# Page: Keyboard Shortcuts and Input

# Keyboard Shortcuts and Input

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/commands/cmd_keyboard_shortcuts.cpp
- src/app/modules/gui.cpp
- src/app/modules/gui.h
- src/app/ui/key.cpp
- src/app/ui/key.h
- src/app/ui/key_context.h
- src/app/ui/keyboard_shortcuts.cpp
- src/app/ui/keyboard_shortcuts.h
- src/app/ui/keyboard_shortcuts_tests.cpp
- src/ui/shortcut.cpp
- src/ui/shortcut.h

</details>



## Purpose and Scope

This document describes the keyboard shortcuts and input system in Aseprite, which maps keyboard inputs to commands, tools, and editor actions. The system handles shortcut definition, context-sensitive key bindings, user customization, and the execution flow from key press to action. For information about the broader event processing system, see [Event Loop and Message System](#2.1). For details on specific editor interactions, see [Editor Widget](#3.1).

## Architecture Overview

The keyboard shortcuts system consists of several layers:

1. **Low-level shortcuts** (`ui::Shortcut`) - Represents a key combination (modifiers + scancode/unicode)
2. **Application shortcuts** (`app::Key` and `app::AppShortcut`) - Associates shortcuts with commands, tools, or actions
3. **Shortcut manager** (`app::KeyboardShortcuts`) - Registry and lookup for all shortcuts
4. **Input processor** (`CustomizedGuiManager`) - Converts keyboard messages to shortcut execution
5. **Configuration files** (`gui.xml`, user keys file) - Persistent storage of shortcut definitions

```mermaid
graph TB
    subgraph "Input Layer"
        OS["Operating System<br/>Keyboard Events"]
        Manager["ui::Manager<br/>Event Loop"]
        CustomMgr["CustomizedGuiManager<br/>processKey()"]
    end
    
    subgraph "Shortcut System"
        KbShortcuts["KeyboardShortcuts<br/>Singleton Instance"]
        Key["Key<br/>Binding Definition"]
        AppShortcut["AppShortcut<br/>Key+Modifiers+Source"]
        UIShortcut["ui::Shortcut<br/>Key Representation"]
    end
    
    subgraph "Configuration"
        GuiXML["gui.xml<br/>Default Shortcuts"]
        UserKeys["user.aseprite-keys<br/>User Customizations"]
    end
    
    subgraph "Actions"
        Commands["Commands<br/>Command Registry"]
        ToolBox["ToolBox<br/>Tool Registry"]
        KeyAction["KeyAction Enums<br/>Editor Modifiers"]
    end
    
    OS --> Manager
    Manager -->|"kKeyDownMessage"| CustomMgr
    CustomMgr -->|"findBestKeyFromMessage()"| KbShortcuts
    
    GuiXML -.->|"importFile()"| KbShortcuts
    UserKeys -.->|"importFile()"| KbShortcuts
    
    KbShortcuts -->|"contains"| Key
    Key -->|"has list of"| AppShortcut
    AppShortcut -->|"wraps"| UIShortcut
    
    Key -->|"executes"| Commands
    Key -->|"selects"| ToolBox
    Key -->|"sets"| KeyAction
    
    CustomMgr -->|"executeCommand()"| Commands
    CustomMgr -->|"selectTool()"| ToolBox
```

**Diagram: Keyboard Shortcuts System Architecture**

Sources: [src/app/modules/gui.cpp:84-104](), [src/app/ui/keyboard_shortcuts.h:23-99](), [src/app/ui/key.h:136-211]()

## Core Data Structures

### KeyboardShortcuts Class

`KeyboardShortcuts` is a singleton that maintains the registry of all keyboard shortcuts. It provides methods to look up shortcuts by command, tool, or action, and handles the priority system when multiple shortcuts match.

```mermaid
classDiagram
    class KeyboardShortcuts {
        -Keys m_keys
        +instance() KeyboardShortcuts*
        +command(commandName, params, context) KeyPtr
        +tool(tool) KeyPtr
        +quicktool(tool) KeyPtr
        +action(action, context) KeyPtr
        +wheelAction(action) KeyPtr
        +dragAction(action) KeyPtr
        +findBestKeyFromMessage(msg, context) KeyPtr
        +importFile(filename, source)
        +exportFile(filename)
        +reset()
        +UserChange signal
    }
    
    class Key {
        -KeyType m_type
        -AppShortcuts m_adds
        -AppShortcuts m_dels
        -KeyContext m_keycontext
        -Command* m_command
        -Params m_params
        -Tool* m_tool
        -KeyAction m_action
        -WheelAction m_wheelAction
        -DragVector m_dragVector
        +shortcuts() AppShortcuts
        +add(shortcut, source, globalKeys)
        +disableShortcut(shortcut, source)
        +isPressed(msg, context) AppShortcut*
        +hasShortcut(shortcut) bool
        +fitsContext(context) bool
    }
    
    class AppShortcut {
        -KeySource m_source
        -Shortcut base
        +source() KeySource
        +fitsBetterThan(currentContext, ...) bool
    }
    
    class Shortcut {
        -KeyModifiers m_modifiers
        -KeyScancode m_scancode
        -int m_unicodeChar
        +toString() string
        +isPressed(modifiers, scancode, unicode) bool
        +isPressed() bool
    }
    
    KeyboardShortcuts "1" --> "*" Key : manages
    Key "1" --> "*" AppShortcut : contains
    AppShortcut --|> Shortcut : inherits
```

**Diagram: Core Keyboard Shortcut Classes**

Sources: [src/app/ui/keyboard_shortcuts.h:23-99](), [src/app/ui/key.h:136-211](), [src/ui/shortcut.h:22-53]()

### Key Types and Contexts

The system supports different types of key bindings through `KeyType`:

| KeyType | Purpose | Example |
|---------|---------|---------|
| `Command` | Execute a command | Ctrl+Z → Undo |
| `Tool` | Select a tool | B → Pencil tool |
| `Quicktool` | Temporarily switch tool | Hold Space → Hand tool |
| `Action` | Modify tool behavior | Shift → Add to selection |
| `WheelAction` | Mouse wheel action | Ctrl+Wheel → Zoom |
| `DragAction` | Mouse drag simulation | Alt+Drag → Pick color |

Each key can be associated with a `KeyContext` that determines when it's active:

```mermaid
graph LR
    Any["KeyContext::Any<br/>(always active)"]
    Normal["KeyContext::Normal<br/>(default state)"]
    SelectionTool["KeyContext::SelectionTool<br/>(selection tool active)"]
    Transformation["KeyContext::Transformation<br/>(moving pixels)"]
    
    Any -.->|"fallback"| Normal
    Normal -.->|"when selection active"| SelectionTool
    SelectionTool -.->|"during transform"| Transformation
    
    subgraph "Context Hierarchy"
        Any
        Normal
        SelectionTool
        Transformation
    end
    
    subgraph "Other Contexts"
        TranslatingSelection["TranslatingSelection"]
        ScalingSelection["ScalingSelection"]
        RotatingSelection["RotatingSelection"]
        MoveTool["MoveTool"]
        FreehandTool["FreehandTool"]
        ShapeTool["ShapeTool"]
        FramesSelection["FramesSelection"]
    end
```

**Diagram: KeyContext Hierarchy**

Sources: [src/app/ui/key_context.h:14-69](), [src/app/ui/keyboard_shortcuts.cpp:545-577]()

## Input Processing Flow

When a user presses a key, the following sequence occurs:

```mermaid
sequenceDiagram
    participant User
    participant OS as "Operating System"
    participant Manager as "ui::Manager"
    participant CustomMgr as "CustomizedGuiManager"
    participant KbShortcuts as "KeyboardShortcuts"
    participant Key as "Key Instance"
    participant Command as "Command/Tool/Action"
    
    User->>OS: Press Key
    OS->>Manager: OS Keyboard Event
    Manager->>Manager: generateMessages()
    Manager->>CustomMgr: onProcessMessage(kKeyDownMessage)
    
    alt Has Foreground Window
        CustomMgr->>Manager: Process as normal widget input
    else No Foreground Window
        CustomMgr->>CustomMgr: processKey(msg)
        CustomMgr->>KbShortcuts: findBestKeyFromMessage(msg)
        
        KbShortcuts->>KbShortcuts: getCurrentKeyContext()
        KbShortcuts->>KbShortcuts: Iterate through all Keys
        
        loop For each Key
            KbShortcuts->>Key: isPressed(msg, context)
            Key->>Key: Check if shortcuts match
            Key-->>KbShortcuts: Best matching AppShortcut
        end
        
        KbShortcuts-->>CustomMgr: Best Key found
        
        alt Key is Command
            CustomMgr->>Command: executeCommandFromMenuOrShortcut()
        else Key is Tool
            CustomMgr->>ToolBox: selectTool()
        else Key is Quicktool
            Note over CustomMgr: Handled in EditorState
        end
    end
```

**Diagram: Input Processing Sequence**

Sources: [src/app/modules/gui.cpp:476-577](), [src/app/modules/gui.cpp:681-755](), [src/app/ui/keyboard_shortcuts.cpp:579-604]()

### CustomizedGuiManager Processing

The `CustomizedGuiManager` class extends `ui::Manager` to add application-specific keyboard handling:

**Key Methods:**
- `onProcessMessage()` - Entry point for all messages, dispatches to `processKey()` for keyboard input
- `processKey()` - Looks up the shortcut and executes the appropriate action

```mermaid
graph TB
    onProcessMessage["onProcessMessage(msg)"]
    checkMsgType{"msg->type() == kKeyDownMessage?"}
    callBase["Manager::onProcessMessage(msg)"]
    processKey["processKey(msg)"]
    findKey["keys->findBestKeyFromMessage(msg)"]
    checkKeyType{"key->type()"}
    
    onProcessMessage --> checkMsgType
    checkMsgType -->|"No"| callBase
    checkMsgType -->|"Yes"| callBase
    callBase -->|"Not handled"| processKey
    
    processKey --> findKey
    findKey -->|"No key found"| returnFalse["return false"]
    findKey -->|"Key found"| checkKeyType
    
    checkKeyType -->|"KeyType::Tool"| selectTool["selectTool()<br/>Return true"]
    checkKeyType -->|"KeyType::Command"| executeCommand["executeCommandFromMenuOrShortcut()<br/>Return true"]
    checkKeyType -->|"KeyType::Quicktool"| doNothing["Do nothing<br/>(handled elsewhere)"]
```

**Diagram: processKey() Flow**

Sources: [src/app/modules/gui.cpp:681-755]()

## Shortcut Definition and Loading

### Configuration Files

Shortcuts are loaded from two primary sources:

1. **gui.xml** - Default application shortcuts (read-only)
2. **user.aseprite-keys** - User customizations (read/write)

The loading process merges these files with a priority system based on `KeySource`:

| KeySource | Priority | Purpose |
|-----------|----------|---------|
| `Original` | 1 (lowest) | Built-in defaults from gui.xml |
| `ExtensionDefined` | 2 | Shortcuts from installed extensions |
| `UserDefined` | 3 (highest) | User customizations |

```mermaid
graph TB
    subgraph "Shortcut Loading"
        GuiXML["gui.xml<br/>(Original)"]
        ExtXML["extension/keys.xml<br/>(ExtensionDefined)"]
        UserKeys["user.aseprite-keys<br/>(UserDefined)"]
    end
    
    subgraph "KeyboardShortcuts"
        ImportFile["importFile()"]
        KeyInstance["Key Instance"]
        Adds["m_adds<br/>(Added shortcuts)"]
        Dels["m_dels<br/>(Removed shortcuts)"]
        Shortcuts["shortcuts()<br/>(Computed final list)"]
    end
    
    GuiXML -->|"KeySource::Original"| ImportFile
    ExtXML -->|"KeySource::ExtensionDefined"| ImportFile
    UserKeys -->|"KeySource::UserDefined"| ImportFile
    
    ImportFile --> KeyInstance
    KeyInstance --> Adds
    KeyInstance --> Dels
    
    Adds --> Shortcuts
    Dels --> Shortcuts
    
    Shortcuts -->|"1. Add Original"| FinalList["Final Shortcuts"]
    Shortcuts -->|"2. Remove/Add ExtensionDefined"| FinalList
    Shortcuts -->|"3. Remove/Add UserDefined"| FinalList
```

**Diagram: Shortcut Loading and Merging**

Sources: [src/app/ui/keyboard_shortcuts.cpp:120-328](), [src/app/ui/key.cpp:416-451]()

### XML Structure

The `gui.xml` and user shortcuts files use this structure:

```xml
<keyboard version="1">
  <commands>
    <key command="Undo" shortcut="Ctrl+Z" />
    <key command="Redo" shortcut="Ctrl+Y" />
    <key command="MoveMask" shortcut="Ctrl+T" context="SelectionTool" />
  </commands>
  
  <tools>
    <key tool="pencil" shortcut="B" />
    <key tool="hand" shortcut="H" />
  </tools>
  
  <quicktools>
    <key tool="eyedropper" shortcut="Alt" />
  </quicktools>
  
  <actions>
    <key action="AddSelection" shortcut="Shift" context="SelectionTool" />
  </actions>
  
  <wheel>
    <key action="Zoom" shortcut="Ctrl" />
    <key action="VScroll" shortcut="" />
  </wheel>
  
  <drag>
    <key action="HScroll" shortcut="Space" vector="4.0,0.0" />
  </drag>
</keyboard>
```

Sources: [src/app/ui/keyboard_shortcuts.cpp:120-328]()

## Context-Sensitive Shortcuts

The system determines the current context dynamically based on application state:

**getCurrentKeyContext() Logic:**

```mermaid
graph TD
    Start["getCurrentKeyContext()"]
    CheckMovingPixels{"Editor is<br/>moving pixels?"}
    CheckMaskVisible{"Document has<br/>visible mask?"}
    CheckSelectionInk{"Active tool has<br/>selection ink?"}
    CheckRange{"Timeline has<br/>frame range?"}
    
    Start --> CheckMovingPixels
    CheckMovingPixels -->|"Yes"| ReturnTransformation["Return<br/>KeyContext::Transformation"]
    CheckMovingPixels -->|"No"| CheckMaskVisible
    
    CheckMaskVisible -->|"Yes"| CheckSelectionInk
    CheckMaskVisible -->|"No"| CheckRange
    
    CheckSelectionInk -->|"Yes"| ReturnSelectionTool["Return<br/>KeyContext::SelectionTool"]
    CheckSelectionInk -->|"No"| CheckRange
    
    CheckRange -->|"Yes"| ReturnFramesSelection["Return<br/>KeyContext::FramesSelection"]
    CheckRange -->|"No"| ReturnNormal["Return<br/>KeyContext::Normal"]
```

**Diagram: Context Determination**

Sources: [src/app/ui/keyboard_shortcuts.cpp:545-577]()

### Context Fallback

When looking up shortcuts, the system checks multiple contexts in order:

1. **Specific context** (e.g., `Transformation`) - Most specific
2. **Parent context** (e.g., `SelectionTool`) - Intermediate
3. **Normal context** - General fallback
4. **Any context** - Global shortcuts

This is implemented in `Key::fitsContext()`:

Sources: [src/app/ui/key.cpp:466-487]()

## Shortcut Prioritization

When multiple shortcuts match, the system selects the best one using `AppShortcut::fitsBetterThan()`:

**Priority Rules:**
1. **User-defined** shortcuts override extension/original shortcuts in the same context
2. **Specific context** beats general context within the same source
3. **User-defined `Any` context** overrides all app-defined contexts
4. **More specific context** wins (e.g., `Transformation` > `SelectionTool` > `Normal`)

```mermaid
graph TB
    subgraph "Scenario: Esc key pressed in Transformation context"
        Key1["Key: Cancel<br/>Context: Any<br/>Source: Original"]
        Key2["Key: Undo<br/>Context: Transformation<br/>Source: Original"]
        Key3["Key: Zoom<br/>Context: Any<br/>Source: UserDefined"]
        
        Comparison["fitsBetterThan() comparisons"]
        
        Key1 --> Comparison
        Key2 --> Comparison
        Key3 --> Comparison
        
        Comparison --> Winner["Winner: Zoom<br/>(UserDefined Any beats all)"]
    end
    
    subgraph "Without User Override"
        Key1b["Key: Cancel<br/>Context: Any<br/>Source: Original"]
        Key2b["Key: Undo<br/>Context: Transformation<br/>Source: Original"]
        
        Comparison2["fitsBetterThan() comparisons"]
        
        Key1b --> Comparison2
        Key2b --> Comparison2
        
        Comparison2 --> Winner2["Winner: Undo<br/>(Specific context)"]
    end
```

**Diagram: Shortcut Priority Examples**

Sources: [src/app/ui/key.cpp:298-322](), [src/app/ui/keyboard_shortcuts.cpp:579-604]()

## Special Key Types

### Quicktools

Quicktools allow temporary tool switching while a key is held. They are queried directly rather than being processed as commands:

Sources: [src/app/ui/keyboard_shortcuts.cpp:623-644]()

### Action Modifiers

`KeyAction` enums modify tool behavior (e.g., Shift to add to selection). They are checked using `getCurrentActionModifiers()`:

```mermaid
graph LR
    EditorState["EditorState"]
    GetModifiers["getCurrentActionModifiers(context)"]
    CheckKeys["Check all Action keys"]
    Flags["Return OR'd KeyAction flags"]
    
    EditorState -->|"Query during<br/>mouse event"| GetModifiers
    GetModifiers --> CheckKeys
    CheckKeys --> Flags
    
    subgraph "Example Actions"
        AddSelection["KeyAction::AddSelection"]
        SnapToGrid["KeyAction::SnapToGrid"]
        MaintainAspect["KeyAction::MaintainAspectRatio"]
    end
    
    Flags -.-> AddSelection
    Flags -.-> SnapToGrid
    Flags -.-> MaintainAspect
```

**Diagram: Action Modifier Query**

Sources: [src/app/ui/keyboard_shortcuts.cpp:646-657](), [src/app/ui/key.h:45-67]()

### Wheel and Drag Actions

Mouse wheel behavior can be customized with modifiers (e.g., Ctrl+Wheel to zoom). The system stores default mappings and user customizations:

- **WheelAction** - Actions triggered by mouse wheel with modifiers
- **DragAction** - Simulates wheel actions with mouse drag (includes `DragVector` for direction/magnitude)

Sources: [src/app/ui/keyboard_shortcuts.cpp:659-689](), [src/app/ui/keyboard_shortcuts.cpp:731-773]()

## Shortcut Customization UI

The keyboard shortcuts customization dialog (`KeyboardShortcutsWindow`) provides a UI for managing shortcuts. It's implemented in [src/app/commands/cmd_keyboard_shortcuts.cpp:481-979]().

**Key Features:**
- Search functionality to filter shortcuts
- Organized by sections (Menus, Commands, Tools, Actions, Wheel, Drag)
- Add/change/delete shortcuts with visual feedback
- Import/export shortcuts to `.aseprite-keys` files
- Reset to defaults

```mermaid
graph TB
    subgraph "UI Components"
        Window["KeyboardShortcutsWindow"]
        Search["SearchBox"]
        Sections["Section Tabs"]
        ListBoxes["ListBox per section"]
        KeyItem["KeyItem<br/>(displays shortcut)"]
    end
    
    subgraph "User Actions"
        AddBtn["Add Button"]
        ChangeBtn["Change Button"]
        DeleteBtn["Delete Button"]
        ImportBtn["Import"]
        ExportBtn["Export"]
        ResetBtn["Reset"]
    end
    
    Window --> Search
    Window --> Sections
    Sections --> ListBoxes
    ListBoxes --> KeyItem
    
    KeyItem -->|"Mouse hover"| AddBtn
    KeyItem -->|"Mouse hover"| ChangeBtn
    KeyItem -->|"Mouse hover"| DeleteBtn
    
    Window --> ImportBtn
    Window --> ExportBtn
    Window --> ResetBtn
    
    AddBtn --> SelectShortcut["SelectShortcut Dialog"]
    ChangeBtn --> SelectShortcut
    
    SelectShortcut -->|"Capture key"| KeyMessage["Wait for key press"]
    KeyMessage --> ValidateConflict["Check conflicts"]
    ValidateConflict --> UpdateKey["Key::add()"]
```

**Diagram: Keyboard Shortcuts UI**

Sources: [src/app/commands/cmd_keyboard_shortcuts.cpp:481-979]()

## Integration Points

### With Commands

Commands are executed through `UIContext::executeCommandFromMenuOrShortcut()`:

Sources: [src/app/modules/gui.cpp:733-744]()

### With Tools

Tools are selected through `ToolBar::selectTool()`:

Sources: [src/app/modules/gui.cpp:729]()

### With Menu Items

Menu items display their shortcuts via `AppMenuItem::setKey()`:

Sources: [src/app/commands/cmd_keyboard_shortcuts.cpp:1048-1052]()

## Testing

The keyboard shortcuts system includes comprehensive tests in [src/app/ui/keyboard_shortcuts_tests.cpp]() that verify:
- Basic shortcut lookup and execution
- Context-specific shortcut selection
- User-defined shortcut priority over defaults
- Context hierarchy and fallback behavior
- Specific edge cases (e.g., same key in different contexts)

Sources: [src/app/ui/keyboard_shortcuts_tests.cpp:1-185]()

---

# Page: Main UI Components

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

# Page: Editor Widget

# Editor Widget

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/ui/editor/editor.cpp
- src/app/ui/editor/editor.h
- src/app/ui/editor/editor_state.h
- src/app/ui/editor/moving_pixels_state.cpp
- src/app/ui/editor/moving_pixels_state.h
- src/app/ui/editor/pixels_movement.cpp
- src/app/ui/editor/pixels_movement.h
- src/app/ui/editor/standby_state.cpp
- src/app/ui/editor/standby_state.h

</details>



## Purpose and Scope

The Editor Widget is the central canvas component where users view and interact with sprites. It manages sprite rendering at various zoom levels, implements a state machine for different interaction modes (drawing, transforming, scrolling), and coordinates input handling with the active tool system.

This document covers the `Editor` class and its state machine architecture. For information about:
- Specific drawing operations and tool loops, see [Tool Loop System](#5.1)
- Timeline frame/layer management, see [Timeline](#3.2)
- Tool configuration UI, see [Context Bar and Tool Settings](#3.4)

**Sources:** [src/app/ui/editor/editor.h:1-532](), [src/app/ui/editor/editor.cpp:1-216]()

---

## Editor State Machine Architecture

The Editor uses the **State Pattern** to manage different interaction modes. Each state handles mouse, keyboard, and other events differently, allowing the editor to switch between behaviors like drawing, transforming selections, scrolling, and zooming.

```mermaid
stateDiagram-v2
    [*] --> StandbyState: Editor Created
    
    StandbyState --> DrawingState: Mouse Down + Tool Selected
    StandbyState --> MovingPixelsState: Transform Selection
    StandbyState --> ScrollingState: Middle Mouse / Space+Drag
    StandbyState --> ZoomingState: Zoom Gesture
    StandbyState --> MovingCelState: Move Cel Ink Active
    
    DrawingState --> StandbyState: Mouse Up / Complete Stroke
    MovingPixelsState --> StandbyState: Drop Pixels / Cancel
    ScrollingState --> StandbyState: Release Mouse
    ZoomingState --> StandbyState: Complete Zoom
    MovingCelState --> StandbyState: Drop Cel
    
    MovingPixelsState --> ScrollingState: Scroll While Transforming
    ScrollingState --> MovingPixelsState: Return from Scroll
    
    note right of StandbyState
        Default idle state
        Shows brush preview
        Handles tool selection
    end note
    
    note right of MovingPixelsState
        Pixel transformation
        Selection moving
        Handles/rotation UI
    end note
```

**State Lifecycle:**

1. **onLeaveState()**: Called when transitioning away, decides if state should be kept in history
2. **onEnterState()**: Called when state becomes active
3. **onBeforePopState()**: Called before removal from history

**Sources:** [src/app/ui/editor/editor_state.h:47-158](), [src/app/ui/editor/editor.cpp:268-336]()

---

## Editor Class Overview

The `Editor` class ([src/app/ui/editor/editor.h:79-528]()) inherits from `ui::Widget` and implements several observer interfaces:

### Class Declaration

```mermaid
classDiagram
    class Editor {
        -EditorStatePtr m_state
        -EditorStatesHistory m_statesHistory
        -Doc* m_document
        -Sprite* m_sprite
        -Layer* m_layer
        -frame_t m_frame
        -render::Projection m_proj
        -BrushPreview m_brushPreview
        -EditorDecorator* m_decorator
        -EditorRender m_renderEngine
        +setState(EditorStatePtr)
        +backToPreviousState()
        +setZoom(Zoom)
        +setLayer(Layer*)
        +setFrame(frame_t)
        +getSite() Site
        +screenToEditor(Point) Point
        +editorToScreen(Point) Point
    }
    
    class ui_Widget {
        <<ui framework>>
    }
    
    class DocObserver {
        <<interface>>
        +onColorSpaceChanged()
        +onSpritePixelRatioChanged()
        +onBeforeRemoveLayer()
    }
    
    class ActiveToolObserver {
        <<interface>>
        +onActiveToolChange()
    }
    
    class EditorState {
        <<abstract>>
        +onMouseDown()
        +onMouseMove()
        +onKeyDown()
        +onEnterState()
        +onLeaveState()
    }
    
    Editor --|> ui_Widget
    Editor --|> DocObserver
    Editor --|> ActiveToolObserver
    Editor o-- EditorState: current state
    Editor o-- BrushPreview
    Editor o-- render_Projection: zoom/scaling
```

**Key Responsibilities:**

- **Document Binding**: Tracks active `Doc`, `Sprite`, `Layer`, and `frame_t`
- **State Management**: Maintains current `EditorState` and history stack
- **Rendering**: Coordinates sprite rendering through `EditorRender`
- **Input Routing**: Dispatches events to active state
- **Coordinate Transformation**: Converts between screen and sprite coordinates
- **Observation**: Monitors document changes and tool changes

**Sources:** [src/app/ui/editor/editor.h:79-528](), [src/app/ui/editor/editor.cpp:144-235]()

---

## Core Editor Components

### Projection and Coordinate Systems

The Editor maintains a `render::Projection` object ([src/app/ui/editor/editor.h:433]()) that handles:

- **Zoom levels**: Scale factor for displaying sprites
- **Pixel ratio**: Non-square pixel aspect ratios
- **Coordinate transformation**: Bidirectional conversion between screen and sprite space

```mermaid
graph LR
    subgraph "Screen Space"
        A["Mouse Position<br/>(display pixels)"]
    end
    
    subgraph "Editor Widget"
        B["screenToEditor()"]
        C["m_proj.remove()"]
        D["editorToScreen()"]
        E["m_proj.apply()"]
    end
    
    subgraph "Sprite Space"
        F["Sprite Coordinates<br/>(canvas pixels)"]
    end
    
    A -->|"msg->position()"| B
    B -->|"apply padding"| C
    C --> F
    F --> E
    E -->|"add padding"| D
    D --> A
```

**Key Methods:**

- `screenToEditor(gfx::Point)` → sprite coordinates ([src/app/ui/editor/editor.cpp:1356-1363]())
- `editorToScreen(gfx::Point)` → screen coordinates ([src/app/ui/editor/editor.cpp:1386-1393]())
- `setZoom(render::Zoom)` → updates zoom level ([src/app/ui/editor/editor.cpp:480-495]())

**Sources:** [src/app/ui/editor/editor.h:153-184](), [src/app/ui/editor/editor.cpp:480-495](), [src/app/ui/editor/editor.cpp:1356-1393]()

### Rendering Pipeline

The Editor uses a shared `EditorRender` engine ([src/app/ui/editor/editor.h:522]()) to draw sprites:

```mermaid
sequenceDiagram
    participant W as ui::Widget System
    participant E as Editor
    participant R as EditorRender
    participant S as os::Surface
    
    W->>E: onPaint(PaintEvent)
    E->>E: drawSpriteClipped(Region)
    
    loop For each dirty rectangle
        E->>E: drawSpriteUnclippedRect()
        E->>E: drawOneSpriteUnclippedRect()
        
        E->>R: setupBackground()
        E->>R: setOnionskin()
        E->>R: setExtraImage()
        
        E->>R: renderSprite(surface, sprite, frame)
        R->>S: Render to temporary surface
        
        E->>S: drawSurface() with sampling
    end
    
    E->>E: drawGrid()
    E->>E: drawSlices()
    E->>E: drawMask()
    E->>E: Decorator::postRenderDecorator()
```

**Rendering Features:**

- **Onionskin**: Previous/next frame ghosting ([src/app/ui/editor/editor.cpp:688-711]())
- **Extra Cel**: Temporary overlay for brush preview and transformations ([src/app/ui/editor/editor.cpp:713-731]())
- **Tiled Mode**: Repeating sprite display for seamless patterns ([src/app/ui/editor/editor.cpp:1004-1025]())
- **Grid/Pixel Grid**: Overlays for alignment ([src/app/ui/editor/editor.cpp:829-867]())
- **Selection Mask**: Marching ants animation ([src/app/ui/editor/editor.cpp:1092-1129]())

**Sources:** [src/app/ui/editor/editor.cpp:590-950](), [src/app/ui/editor/editor.cpp:1072-1089]()

### Decorator System

`EditorDecorator` ([src/app/ui/editor/editor.h:427]()) provides a plugin mechanism for drawing overlays:

- **Transform Handles**: Drawn by `StandbyState::Decorator`
- **Symmetry Guides**: Visual indicators for symmetry mode
- **Custom State Decorators**: States can provide their own decorators

**Sources:** [src/app/ui/editor/editor.h:132-134](), [src/app/ui/editor/editor.cpp:348-363]()

---

## StandbyState - Default Interaction State

`StandbyState` ([src/app/ui/editor/standby_state.h:28-106]()) is the default state when no other operation is active. It handles:

### Responsibilities

```mermaid
graph TD
    SS["StandbyState"]
    
    SS --> BP["Show Brush Preview"]
    SS --> TL["Start Tool Loop on Mouse Down"]
    SS --> TS["Transform Selection"]
    SS --> SC["Start Scrolling"]
    SS --> ZM["Start Zooming"]
    SS --> CM["Move Cel (Move Ink)"]
    SS --> SL["Slice Manipulation"]
    SS --> ED["Eyedropper"]
    
    TS --> TH["Transform Handles Detection"]
    TS --> SE["Selection Edge Detection"]
    TS --> MPS["→ MovingPixelsState"]
    
    TL --> DS["→ DrawingState"]
    SC --> SCS["→ ScrollingState"]
    ZM --> ZMS["→ ZoomingState"]
    CM --> MCS["→ MovingCelState"]
```

### Mouse Down Decision Tree

The `onMouseDown()` method ([src/app/ui/editor/standby_state.cpp:116-336]()) implements a complex decision tree:

1. **Symmetry Handles**: Check if clicking symmetry adjustment handles
2. **Scroll/Zoom**: Check for middle-mouse or modifier keys
3. **Cel Movement**: If `isCelMovement()` ink is active
4. **Eyedropper**: If eyedropper ink is active
5. **Slice Tool**: If slice ink and clicking slice bounds
6. **Text Tool**: If text ink
7. **Selection Transform**: If selection tool and clicking handles/edges/inside selection
8. **Start Drawing**: Default action for image layers

**Key Method:**

- `startDrawingState()` ([src/app/ui/editor/standby_state.cpp:607-632]()): Creates tool loop and transitions to `DrawingState`

**Sources:** [src/app/ui/editor/standby_state.h:28-106](), [src/app/ui/editor/standby_state.cpp:116-336]()

### Decorator for Transform Handles

The nested `StandbyState::Decorator` class ([src/app/ui/editor/standby_state.h:65-89]()) draws:

```mermaid
graph LR
    subgraph "Selection Transform UI"
        TH["TransformHandles"]
        TH --> NW["NW Corner"]
        TH --> N["N Edge"]
        TH --> NE["NE Corner"]
        TH --> W["W Edge"]
        TH --> E["E Edge"]
        TH --> SW["SW Corner"]
        TH --> S["S Edge"]
        TH --> SE["SE Corner"]
        TH --> ROT["Rotation Handles"]
    end
    
    subgraph "Symmetry UI"
        SH["Symmetry Handles"]
        SH --> HZ["Horizontal Axis"]
        SH --> VT["Vertical Axis"]
    end
    
    Decorator -->|"manages"| TH
    Decorator -->|"draws"| SH
```

**Sources:** [src/app/ui/editor/standby_state.h:65-89](), [src/app/ui/editor/standby_state.cpp:844-949]()

---

## MovingPixelsState - Transformation State

`MovingPixelsState` ([src/app/ui/editor/moving_pixels_state.h:31-134]()) handles interactive pixel transformation (move, scale, rotate, skew) when the user manipulates a selection.

### Architecture

```mermaid
classDiagram
    class MovingPixelsState {
        -PixelsMovementPtr m_pixelsMovement
        -DelayedMouseMove m_delayedMouseMove
        -Editor* m_editor
        -bool m_discarded
        -KeyAction m_lockedKeyAction
        +translate(PointF delta)
        +rotate(double angle)
        +flip(FlipType)
        +updateTransformation(Transformation)
    }
    
    class PixelsMovement {
        -Image* m_originalImage
        -Mask* m_initialMask
        -Transformation m_currentData
        -ExtraCelRef m_extraCel
        -vector~InnerCmd~ m_innerCmds
        +catchImage(pos, handle)
        +moveImage(pos, modifier)
        +dropImage()
        +flipImage(FlipType)
        +rotate(angle)
        +shift(dx, dy)
    }
    
    class Transformation {
        -RectF m_bounds
        -double m_angle
        -double m_skew
        -PointF m_pivot
        +transformedCorners()
    }
    
    class StandbyState {
        <<parent>>
    }
    
    class EditorObserver {
        <<interface>>
    }
    
    class ContextBarObserver {
        <<interface>>
    }
    
    class TimelineObserver {
        <<interface>>
    }
    
    MovingPixelsState --|> StandbyState
    MovingPixelsState ..|> EditorObserver
    MovingPixelsState ..|> ContextBarObserver
    MovingPixelsState ..|> TimelineObserver
    MovingPixelsState o-- PixelsMovement
    PixelsMovement o-- Transformation
```

### Lifecycle and Responsibilities

**Entry:** Created by `StandbyState::transformSelection()` ([src/app/ui/editor/standby_state.cpp:695-774]())

**During Transformation:**
1. Catches image at handle position
2. Tracks mouse movement with modifiers (Shift, Ctrl, etc.)
3. Updates `Transformation` in real-time
4. Renders preview via `ExtraCel`
5. Updates context bar with transformation parameters

**Exit:**
- **Drop Pixels**: Commits transformation to document
- **Cancel**: Discards changes
- **Discard**: For cut operations

**Sources:** [src/app/ui/editor/moving_pixels_state.h:31-134](), [src/app/ui/editor/moving_pixels_state.cpp:63-141]()

### Input Handling

The state interprets mouse movement based on the active `HandleType`:

```mermaid
graph TD
    MM["Mouse Move Event"]
    
    MM --> DM{Is Dragging?}
    DM -->|No| SP["Use StandbyState::onMouseMove()"]
    DM -->|Yes| CM["onCommitMouseMove()"]
    
    CM --> DT["Determine Transform Type"]
    
    DT --> MP["MovePixelsHandle<br/>→ Translate"]
    DT --> SC["Scale Handles<br/>→ Scale/Flip"]
    DT --> RT["Rotate Handles<br/>→ Rotate"]
    DT --> SK["Skew Handles<br/>→ Skew"]
    
    MP --> MOD["Apply Modifiers"]
    SC --> MOD
    RT --> MOD
    SK --> MOD
    
    MOD --> SG["SnapToGrid"]
    MOD --> AS["AngleSnap"]
    MOD --> AR["MaintainAspectRatio"]
    MOD --> FC["FineControl"]
    MOD --> LA["LockAxis"]
    
    MOD --> PM["m_pixelsMovement->moveImage()"]
```

**Modifier Keys** ([src/app/ui/editor/moving_pixels_state.cpp:406-433]()):

| Modifier | Effect |
|----------|--------|
| `KeyAction::SnapToGrid` | Snap transformation to grid |
| `KeyAction::AngleSnap` | Snap rotation to 15° increments |
| `KeyAction::MaintainAspectRatio` | Lock width/height ratio |
| `KeyAction::ScaleFromCenter` | Scale from pivot instead of opposite corner |
| `KeyAction::LockAxis` | Lock to horizontal or vertical movement |
| `KeyAction::FineControl` | Sub-pixel precision (must be re-pressed) |

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:381-445]()

### Context Bar Integration

The state updates the context bar continuously to show:
- Transformation bounds (x, y, width, height)
- Scale percentages
- Rotation angle
- Aspect ratio

It also observes `ContextBarObserver::onDropPixels()` to handle OK/Cancel button clicks ([src/app/ui/editor/moving_pixels_state.cpp:548-559]()).

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:492-542](), [src/app/ui/editor/moving_pixels_state.cpp:548-559]()

---

## PixelsMovement Helper

`PixelsMovement` ([src/app/ui/editor/pixels_movement.h:50-235]()) encapsulates the logic for transforming pixels interactively. It's used by `MovingPixelsState` but can also be used programmatically.

### Core Concepts

```mermaid
graph TB
    subgraph "Initialization"
        OM["Original Image<br/>(from mask or clipboard)"]
        IM["Initial Mask"]
        IT["Initial Transformation"]
    end
    
    subgraph "Tracking State"
        CT["Current Transformation"]
        CM["Current Mask"]
        IC["Inner Commands<br/>(Clear, Flip, Shift, Stamp)"]
    end
    
    subgraph "Preview"
        EC["ExtraCel"]
        TR["Transformed Image<br/>(rotated/scaled)"]
    end
    
    subgraph "Commit"
        TX["Transaction"]
        CC["Commit to Cels"]
        UM["Update Mask"]
    end
    
    OM --> CT
    IM --> CM
    IT --> CT
    
    CT --> IC
    IC --> TR
    TR --> EC
    
    EC -.preview.-> Editor
    
    CT --> TX
    IC --> TX
    TX --> CC
    TX --> UM
```

### Transformation Types

The `moveImage()` method ([src/app/ui/editor/pixels_movement.cpp:366-676]()) handles different transformation types based on `HandleType`:

| Handle | Operation | Math |
|--------|-----------|------|
| `MovePixelsHandle` | Translate | `bounds.offset(dx, dy)` |
| `ScaleNWHandle` ... `ScaleSEHandle` | Scale/Flip | Adjust bounds based on pivot |
| `RotateNWHandle` ... `RotateSEHandle` | Rotate | Calculate angle from atan2 |
| `SkewNHandle` ... `SkewEHandle` | Skew | Shift opposite edges parallel |

**Complex Math:**

- **Rotation**: Uses `std::atan2()` to calculate angle between mouse positions relative to pivot
- **Aspect Ratio**: Projects mouse movement onto vector from pivot to preserve ratio
- **Skew**: Calculates parallelogram transformations with vector projections

**Sources:** [src/app/ui/editor/pixels_movement.cpp:366-789]()

### Multi-Cel Support

When `editMultipleCels()` returns true ([src/app/ui/editor/pixels_movement.cpp:177-182]()), the transformation is applied to all cels in the selected range.

**Inner Commands** track the sequence of operations so they can be replayed on each cel:

```mermaid
graph LR
    A["User Action"] --> IC["InnerCmd Created"]
    IC --> T1["Applied to Active Cel"]
    IC --> T2["Reproduced on Other Cels"]
    
    subgraph "InnerCmd Types"
        Clear["Clear: m_innerCmds.push(MakeClear())"]
        Flip["Flip: MakeFlip(FlipType)"]
        Shift["Shift: MakeShift(dx, dy, angle)"]
        Stamp["Stamp: MakeStamp(Transformation)"]
    end
```

**Sources:** [src/app/ui/editor/pixels_movement.cpp:177-182](), [src/app/ui/editor/pixels_movement.h:210-234]()

### Rendering Transformations

The `redrawExtraImage()` method ([src/app/ui/editor/pixels_movement.cpp:791-918]()) generates the preview:

1. Determine if using fast mode (skip RotSprite algorithm)
2. Choose rotation algorithm from preferences
3. Calculate transformed corners
4. Render using `drawImage()` or `drawParallelogram()`
5. Update `ExtraCel` with result

**RotSprite** ([src/app/ui/editor/pixels_movement.cpp:838-862]()): High-quality pixel art rotation algorithm, disabled during fast dragging for performance.

**Sources:** [src/app/ui/editor/pixels_movement.cpp:791-918]()

### Transaction and Commit

When `dropImage()` is called ([src/app/ui/editor/pixels_movement.cpp:1008-1161]()):

1. Reproduce all inner commands on each editable cel
2. Create `ExpandCelCanvas` for each cel
3. Apply transformation
4. Commit canvas patches
5. Update document mask
6. Trim empty regions

The `Tx` member ([src/app/ui/editor/pixels_movement.h:183]()) manages undo/redo automatically.

**Sources:** [src/app/ui/editor/pixels_movement.cpp:1008-1161]()

---

## State History and Navigation

The Editor maintains a state history stack ([src/app/ui/editor/editor.h:419]()) for nested temporary states:

```mermaid
graph TB
    subgraph "States History Stack"
        S1["StandbyState (base)"]
        S2["MovingPixelsState"]
        S3["ScrollingState (temporary)"]
    end
    
    S1 -.kept in history.-> S2
    S2 -.kept in history.-> S3
    
    S3 -->|"backToPreviousState()"| S2
    S2 -->|"drop pixels"| S1
    
    Note["Temporary states return<br/>to previous state.<br/>Non-temporary states<br/>may discard previous."]
```

**Key Methods:**

- `setState(EditorStatePtr)` ([src/app/ui/editor/editor.cpp:268-336]()): Push new state
- `backToPreviousState()` ([src/app/ui/editor/editor.cpp:343-346]()): Pop to previous
- `EditorState::isTemporalState()` ([src/app/ui/editor/editor_state.h:56]()): Controls history retention

**Sources:** [src/app/ui/editor/editor.h:419-420](), [src/app/ui/editor/editor.cpp:268-346]()

---

## Integration with Other Systems

### Document and Site

The Editor maintains a `Site` ([src/app/ui/editor/editor.cpp:442-471]()) that encapsulates:

- Active `Doc*`, `Sprite*`, `Layer*`, `frame_t`
- Timeline range (if enabled)
- Selected slices
- Tilemap/tileset mode

The `getSite()` method is used throughout the application to determine context for commands.

**Sources:** [src/app/ui/editor/editor.cpp:442-471]()

### Tool System

The Editor observes `ActiveToolManager` ([src/app/ui/editor/editor.cpp:180-189]()) and calls `state->onActiveToolChange()` when tools change. This allows states to drop pixels or cancel operations when incompatible tools are selected.

**Sources:** [src/app/ui/editor/editor.cpp:180-189](), [src/app/ui/editor/moving_pixels_state.cpp:250-275]()

### Context Bar

The Editor coordinates with `ContextBar` to:

- Display tool-specific settings (see [Context Bar and Tool Settings](#3.4))
- Show transformation parameters during `MovingPixelsState`
- Update sampling visibility based on zoom

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:118-119](), [src/app/ui/editor/editor.cpp:486-488]()

### Brush Preview

The `BrushPreview` ([src/app/ui/editor/editor.h:439]()) shows the brush cursor. It's hidden during:

- `MovingPixelsState` (transformation uses ExtraCel instead)
- States where `requireBrushPreview()` returns false

**Sources:** [src/app/ui/editor/editor.h:439](), [src/app/ui/editor/editor.cpp:154]()

---

## Summary

The Editor Widget implements a sophisticated state machine architecture that enables:

| Component | Purpose |
|-----------|---------|
| `Editor` | Main canvas widget, coordinates all subsystems |
| `EditorState` | Abstract base for interaction modes |
| `StandbyState` | Default idle state, starts operations |
| `MovingPixelsState` | Interactive pixel transformation with handles |
| `PixelsMovement` | Transformation logic and multi-cel support |
| `EditorRender` | Sprite rendering with effects |
| `render::Projection` | Coordinate transformation and zoom |

The state pattern allows clean separation of concerns, with each state handling its specific interaction model while delegating to parent states for common functionality.

**Sources:** [src/app/ui/editor/editor.h:1-532](), [src/app/ui/editor/editor.cpp:1-290](), [src/app/ui/editor/standby_state.cpp:1-840](), [src/app/ui/editor/moving_pixels_state.cpp:1-686](), [src/app/ui/editor/pixels_movement.cpp:1-1300]()

---

# Page: Timeline

# Timeline

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h

</details>



The Timeline is the primary UI component for managing frames, layers, cels, and animation tags in Aseprite. It provides a spreadsheet-like interface where rows represent layers and columns represent frames, with cels appearing at their intersections. The Timeline also handles playback controls, range selection, drag-and-drop operations, and hierarchical layer display.

For information about the animation playback controls embedded in the Timeline, see [AniControls](#3.2.1). For the broader UI framework that Timeline is built upon, see [UI Framework](#2).

## Architecture Overview

The `Timeline` class is defined in [src/app/ui/timeline/timeline.h:69-510]() and implemented in [src/app/ui/timeline/timeline.cpp](). It inherits from multiple base classes to integrate with various subsystems:

```mermaid
graph TB
    Timeline["Timeline"]
    Widget["ui::Widget"]
    ScrollableViewDelegate["ui::ScrollableViewDelegate"]
    TimelineObserver["obs::observable<TimelineObserver>"]
    ContextObserver["ContextObserver"]
    DocsObserver["DocsObserver"]
    DocObserver["DocObserver"]
    EditorObserver["EditorObserver"]
    InputChainElement["InputChainElement"]
    TagProvider["TagProvider"]
    Dockable["Dockable"]
    
    Timeline --> Widget
    Timeline --> ScrollableViewDelegate
    Timeline --> TimelineObserver
    Timeline --> ContextObserver
    Timeline --> DocsObserver
    Timeline --> DocObserver
    Timeline --> EditorObserver
    Timeline --> InputChainElement
    Timeline --> TagProvider
    Timeline --> Dockable
```

**Sources:** [src/app/ui/timeline/timeline.h:69-78]()

The Timeline observes multiple systems to stay synchronized:
- **Document changes**: Layer/frame additions, cel modifications, tag updates
- **Editor state**: Current layer/frame, playback state
- **Context**: Active site changes (sprite, layer, frame)
- **Input chain**: Cut/copy/paste operations

## Core Data Structures

### Row Structure

The `Timeline::Row` structure [src/app/ui/timeline/timeline.h:260-274]() represents a visible layer in the Timeline's hierarchical display:

```cpp
struct Row {
    Layer* m_layer;           // The layer this row represents
    int m_level;              // Indentation level (for hierarchy)
    LayerFlags m_inheritedFlags;  // Visibility/editable flags from parents
};
```

The `m_rows` vector [src/app/ui/timeline/timeline.h:454]() contains all visible rows, regenerated when layers are added/removed or groups are collapsed/expanded via `regenerateRows()` [src/app/ui/timeline/timeline.cpp:2234-2274]().

**Sources:** [src/app/ui/timeline/timeline.h:260-274](), [src/app/ui/timeline/timeline.cpp:2234-2274]()

### Hit Testing Structure

The `Timeline::Hit` structure [src/app/ui/timeline/timeline.h:229-244]() identifies which timeline element the user interacted with:

```cpp
struct Hit {
    int part;           // PART_HEADER_FRAME, PART_CEL, PART_TAG, etc.
    layer_t layer;      // Row index (-1 if not a layer)
    col_t frame;        // Column index (virtual frame)
    ObjectId tag;       // Tag ID if applicable
    int band;           // Tag band index
};
```

Hit testing is performed by `hitTest()` [src/app/ui/timeline/timeline.cpp:2579-2792](), which converts mouse coordinates to timeline elements by checking bounds for headers, layers, cels, and tags.

**Sources:** [src/app/ui/timeline/timeline.h:229-244](), [src/app/ui/timeline/timeline.cpp:2579-2792]()

### Virtual vs Real Frames

The Timeline uses a `TimelineAdapter` [src/app/ui/timeline/timeline.h:427]() to convert between:
- **Virtual frames** (`col_t`): Column indices in the timeline display
- **Real frames** (`fr_t`): Actual sprite frame indices

This abstraction allows the Timeline to show only frames within selected tags when tag bands are collapsed:

```mermaid
graph LR
    subgraph "Virtual Frames (Display)"
        V0["col 0"]
        V1["col 1"]
        V2["col 2"]
        V3["col 3"]
    end
    
    subgraph "Real Frames (Sprite)"
        R0["frame 0"]
        R1["frame 1"]
        R5["frame 5"]
        R6["frame 6"]
    end
    
    V0 --> R0
    V1 --> R1
    V2 --> R5
    V3 --> R6
    
    TimelineAdapter["TimelineAdapter<br/>toRealFrame(col)<br/>toColFrame(fr)"]
```

The adapter is created/updated in `updateTimelineAdapter()` [src/app/ui/timeline/timeline.cpp:3625-3666]().

**Sources:** [src/app/ui/timeline/timeline.h:427](), [src/app/ui/timeline/timeline.cpp:3625-3666]()

## UI Layout and Components

### Overall Structure

The Timeline's visual layout consists of several distinct regions:

```mermaid
graph TB
    subgraph Timeline["Timeline Widget"]
        Top["Top Bar<br/>(Onionskin, Gear)"]
        Header["Frame Headers<br/>(Frame numbers, tags)"]
        Layers["Layer Headers<br/>(Eye, Lock, Names)"]
        Grid["Cel Grid<br/>(Cels at layer+frame)"]
        AniControls["AniControls<br/>(Play/Stop buttons)"]
        HBar["Horizontal Scrollbar"]
        VBar["Vertical Scrollbar"]
    end
    
    Top -.positioned at top.-> Header
    Layers -.left side.-> Grid
    Header -.top of grid.-> Grid
    AniControls -.bottom.-> Timeline
```

**Sources:** [src/app/ui/timeline/timeline.cpp:229-269]()

### Bounds Calculation

Key functions compute bounds for different Timeline regions:

| Function | Returns | Purpose |
|----------|---------|---------|
| `getLayerHeadersBounds()` | `gfx::Rect` | Left column showing layer names/icons |
| `getFrameHeadersBounds()` | `gfx::Rect` | Top row showing frame numbers |
| `getCelsBounds()` | `gfx::Rect` | Main grid area for cels |
| `getOnionskinFramesBounds()` | `gfx::Rect` | Onionskin range handles |
| `getPartBounds(Hit)` | `gfx::Rect` | Bounds of a specific element |

**Sources:** [src/app/ui/timeline/timeline.cpp:3167-3233]()

### Rendering Pipeline

The `onPaint()` method [src/app/ui/timeline/timeline.cpp:1693-1921]() renders the Timeline in layers:

1. **Background**: Fill with theme background color
2. **Separators**: Vertical line between layer names and cel grid
3. **Top bar**: Onionskin controls and gear button
4. **Headers**: Frame numbers, layer names/icons
5. **Cels**: Draw cel content, links, and decorations
6. **Tags**: Draw tag bands with colored borders
7. **Range outline**: Highlight selected frames/layers/cels
8. **Drop target**: Visual feedback during drag-and-drop
9. **Clipboard range**: Marching ants for clipboard selection

**Sources:** [src/app/ui/timeline/timeline.cpp:1693-1921]()

### Part Constants

Timeline regions are identified by constants [src/app/ui/timeline/timeline.cpp:78-105]():

```cpp
enum {
    PART_HEADER_EYE,           // Eye icon (visibility)
    PART_HEADER_PADLOCK,       // Padlock icon (editable)
    PART_HEADER_CONTINUOUS,    // Continuous icon
    PART_HEADER_GEAR,          // Configuration menu
    PART_HEADER_ONIONSKIN,     // Onionskin toggle
    PART_HEADER_FRAME,         // Frame number header
    PART_ROW_TEXT,             // Layer name
    PART_ROW_EYE_ICON,         // Layer visibility icon
    PART_CEL,                  // Individual cel
    PART_TAG,                  // Tag body
    PART_TAG_LEFT,             // Tag resize handle (left)
    PART_TAG_RIGHT,            // Tag resize handle (right)
    // ...
};
```

**Sources:** [src/app/ui/timeline/timeline.cpp:78-105]()

## State Machine

The Timeline uses a state machine to handle different interaction modes [src/app/ui/timeline/timeline.h:87-111]():

```mermaid
stateDiagram-v2
    [*] --> STATE_STANDBY
    
    STATE_STANDBY --> STATE_SELECTING_LAYERS: Click layer header
    STATE_STANDBY --> STATE_SELECTING_FRAMES: Click frame header
    STATE_STANDBY --> STATE_SELECTING_CELS: Click cel
    STATE_STANDBY --> STATE_MOVING_SEPARATOR: Drag separator
    STATE_STANDBY --> STATE_MOVING_RANGE: Drag range outline
    STATE_STANDBY --> STATE_SHOWING_LAYERS: Drag eye icon
    STATE_STANDBY --> STATE_LOCKING_LAYERS: Drag lock icon
    STATE_STANDBY --> STATE_MOVING_TAG: Drag tag
    STATE_STANDBY --> STATE_RESIZING_TAG_LEFT: Drag tag left edge
    STATE_STANDBY --> STATE_RESIZING_TAG_RIGHT: Drag tag right edge
    
    STATE_SELECTING_LAYERS --> STATE_STANDBY: Mouse up
    STATE_SELECTING_FRAMES --> STATE_STANDBY: Mouse up
    STATE_SELECTING_CELS --> STATE_STANDBY: Mouse up
    STATE_MOVING_RANGE --> STATE_STANDBY: Drop
    STATE_SHOWING_LAYERS --> STATE_STANDBY: Mouse up
    STATE_MOVING_TAG --> STATE_STANDBY: Mouse up
```

The state determines how mouse movement and release are handled in `onProcessMessage()` [src/app/ui/timeline/timeline.cpp:618-1482]().

**Sources:** [src/app/ui/timeline/timeline.h:87-111](), [src/app/ui/timeline/timeline.cpp:618-1482]()

### State Transitions

Mouse down events set the state based on the clicked part [src/app/ui/timeline/timeline.cpp:647-948]():

```cpp
switch (m_hot.part) {
    case PART_HEADER_FRAME:
        m_state = STATE_SELECTING_FRAMES;
        handleRangeMouseDown(msg, Range::kFrames, m_layer, m_clk.frame);
        break;
    
    case PART_ROW_TEXT:
        m_state = STATE_SELECTING_LAYERS;
        handleRangeMouseDown(msg, Range::kLayers, m_rows[m_clk.layer].layer(), m_frame);
        break;
    
    case PART_CEL:
        m_state = STATE_SELECTING_CELS;
        handleRangeMouseDown(msg, Range::kCels, m_rows[m_clk.layer].layer(), m_clk.frame);
        break;
    
    case PART_RANGE_OUTLINE:
        m_state = STATE_MOVING_RANGE;
        break;
}
```

**Sources:** [src/app/ui/timeline/timeline.cpp:647-948]()

## Range Selection System

The Timeline manages a `VirtualRange` [src/app/ui/timeline/timeline.h:440]() that tracks selected layers and frames. The range can be in three types:

| Range Type | Description | Visual |
|------------|-------------|--------|
| `Range::kFrames` | Selected frames (all layers) | Vertical column highlight |
| `Range::kLayers` | Selected layers (all frames) | Horizontal row highlight |
| `Range::kCels` | Rectangular selection of cels | Grid highlight |

**Sources:** [src/app/ui/timeline/timeline.h:440]()

### Range Operations

```mermaid
graph TB
    HandleMouseDown["handleRangeMouseDown()<br/>(start selection)"]
    HandleMouseMove["handleRangeMouseMove()<br/>(extend selection)"]
    PrepareMove["prepareToMoveRange()<br/>(save relative position)"]
    MoveRange["moveRange()<br/>(apply new range)"]
    SetVirtualRange["setVirtualRange()"]
    SetRealRange["setRealRange()"]
    
    HandleMouseDown --> HandleMouseMove
    HandleMouseMove --> SetVirtualRange
    PrepareMove --> MoveRange
    MoveRange --> SetVirtualRange
    SetRealRange --> SetVirtualRange
    
    SetVirtualRange -.updates.-> m_range["m_range (VirtualRange)"]
```

Key functions:
- `handleRangeMouseDown()` [src/app/ui/timeline/timeline.cpp:2879-2965](): Initializes range selection
- `handleRangeMouseMove()` [src/app/ui/timeline/timeline.cpp:2967-3020](): Updates range during drag
- `prepareToMoveRange()` [src/app/ui/timeline/timeline.cpp:524-544](): Saves active layer/frame offset before move
- `moveRange()` [src/app/ui/timeline/timeline.cpp:546-577](): Applies moved range and updates active layer/frame

**Sources:** [src/app/ui/timeline/timeline.cpp:2879-3020](), [src/app/ui/timeline/timeline.cpp:524-577]()

### Range Locking

The range can be temporarily locked during commands:

```cpp
void Timeline::lockRange() { ++m_rangeLocks; }
void Timeline::unlockRange() { 
    --m_rangeLocks;
    ASSERT(m_rangeLocks >= 0);
}
```

When locked (`m_rangeLocks > 0`), the range is preserved across operations. This is used during clipboard operations and layer/frame manipulations.

**Sources:** [src/app/ui/timeline/timeline.cpp:2077-2087]()

## Tag Display and Management

### Tag Bands

Tags are organized into "bands" [src/app/ui/timeline/timeline.h:457-459]() to avoid overlapping when multiple tags cover the same frames:

```mermaid
graph LR
    subgraph "Tag Band 0"
        Tag1["Walk<br/>(frames 0-5)"]
    end
    subgraph "Tag Band 1"
        Tag2["Run<br/>(frames 3-8)"]
    end
    subgraph "Tag Band 2"
        Tag3["Jump<br/>(frames 6-10)"]
    end
    
    Frames["Frames: 0 1 2 3 4 5 6 7 8 9 10"]
```

The `regenerateTagBands()` function [src/app/ui/timeline/timeline.cpp:3545-3623]() assigns each tag to a band, ensuring tags in the same band don't overlap. The Timeline can focus on a specific band (`m_tagFocusBand`) to filter visible frames.

**Sources:** [src/app/ui/timeline/timeline.h:457-459](), [src/app/ui/timeline/timeline.cpp:3545-3623]()

### Tag Interaction

Users can interact with tags through several hit test parts:

- **PART_TAG**: Clicking the tag body can move it [src/app/ui/timeline/timeline.cpp:933-936]()
- **PART_TAG_LEFT**: Dragging left edge resizes from start [src/app/ui/timeline/timeline.cpp:937-942]()
- **PART_TAG_RIGHT**: Dragging right edge resizes from end [src/app/ui/timeline/timeline.cpp:943-947]()
- **PART_TAG_SWITCH_BAND_BUTTON**: Switches focused tag band [src/app/ui/timeline/timeline.cpp:1459-1470]()

Tag modifications are stored in `m_resizeTagData` [src/app/ui/timeline/timeline.h:502-507]() during interaction and committed on mouse up.

**Sources:** [src/app/ui/timeline/timeline.cpp:933-947](), [src/app/ui/timeline/timeline.cpp:1459-1470](), [src/app/ui/timeline/timeline.h:502-507]()

## Cel Drawing and Linked Cels

The `drawCel()` method [src/app/ui/timeline/timeline.cpp:3306-3476]() renders individual cels with several visual features:

```mermaid
graph TB
    DrawCel["drawCel()"]
    DrawThumbnail["Draw thumbnail<br/>(if zoom > 1)"]
    DrawFrame["Draw cel frame<br/>(border/background)"]
    DrawLinks["drawCelLinkDecorators()<br/>(link indicators)"]
    
    DrawCel --> DrawThumbnail
    DrawCel --> DrawFrame
    DrawCel --> DrawLinks
    
    DrawLinks --> LeftArrow["← (links to left)"]
    DrawLinks --> RightArrow["→ (links to right)"]
    DrawLinks --> ContinuousIcon["≈ (continuous)"]
```

Linked cels (cels sharing the same image data) are indicated by decorators. The `DrawCelData` structure [src/app/ui/timeline/timeline.h:227]() contains iterators to find linked cels efficiently.

**Sources:** [src/app/ui/timeline/timeline.cpp:3306-3476](), [src/app/ui/timeline/timeline.h:227]()

### Cel Overlay (Thumbnails)

When `m_zoom > 1`, the Timeline can display cel thumbnails [src/app/ui/timeline/timeline.cpp:1927-1982]():

- Thumbnails appear on hover (controlled by `m_thumbnailsOverlayVisible`)
- Position offset by `m_thumbnailsOverlayDirection` for visibility
- Bounds computed by `updateCelOverlayBounds()` [src/app/ui/timeline/timeline.cpp:3858-3922]()
- Rendered by `drawCelOverlay()` [src/app/ui/timeline/timeline.cpp:3924-3982]()

Zoom is controlled via preferences and the Timeline's gear menu, stored in `m_zoom` [src/app/ui/timeline/timeline.h:431]().

**Sources:** [src/app/ui/timeline/timeline.cpp:1927-1982](), [src/app/ui/timeline/timeline.cpp:3858-3982](), [src/app/ui/timeline/timeline.h:431]()

## Layer Hierarchy and Collapsing

Layers are displayed hierarchically with indentation based on their nesting level. The `for_each_expanded_layer()` helper [src/app/ui/timeline/timeline.cpp:120-142]() recursively walks the layer tree, respecting collapsed groups:

```cpp
for_each_expanded_layer(sprite->root(), [this](Layer* layer, int level, LayerFlags flags) {
    m_rows.push_back(Row(layer, level, flags));
}, 0);
```

Collapsed groups don't iterate their children, so they don't appear in `m_rows`. Clicking the continuous icon on a group toggles its collapsed state [src/app/ui/timeline/timeline.cpp:854-869]().

**Sources:** [src/app/ui/timeline/timeline.cpp:120-142](), [src/app/ui/timeline/timeline.cpp:854-869]()

### Layer Flags Propagation

The `LayerFlags` parameter in `Row` [src/app/ui/timeline/timeline.h:273]() tracks inherited visibility/editability:

- Child layers inherit invisible/locked states from parents
- `parentVisible()` and `parentEditable()` check inherited flags [src/app/ui/timeline/timeline.h:267-268]()
- Disabled controls are rendered with a dimmed appearance

**Sources:** [src/app/ui/timeline/timeline.h:267-268](), [src/app/ui/timeline/timeline.h:273]()

## Integration with Editor and Context

### Observer Pattern

The Timeline observes multiple components to stay synchronized:

```mermaid
graph LR
    Timeline["Timeline"]
    
    Timeline -.observes.-> Doc["Doc<br/>(layer/frame changes)"]
    Timeline -.observes.-> Editor["Editor<br/>(active layer/frame)"]
    Timeline -.observes.-> Context["Context<br/>(active site)"]
    Timeline -.observes.-> DocsCollection["DocsCollection<br/>(document removal)"]
    
    Doc -.notifies.-> Timeline
    Editor -.notifies.-> Timeline
    Context -.notifies.-> Timeline
```

Key observer implementations:
- `onAddLayer()`, `onRemoveLayer()`: Regenerate rows [src/app/ui/timeline/timeline.cpp:2089-2147]()
- `onAddFrame()`, `onRemoveFrame()`: Regenerate columns [src/app/ui/timeline/timeline.cpp:2149-2170]()
- `onAfterFrameChanged()`, `onAfterLayerChanged()`: Update active indicators [src/app/ui/timeline/timeline.cpp:2197-2232]()
- `onActiveSiteChange()`: Sync with context changes [src/app/ui/timeline/timeline.cpp:1598-1619]()

**Sources:** [src/app/ui/timeline/timeline.cpp:2089-2232](), [src/app/ui/timeline/timeline.cpp:1598-1619]()

### Active Layer/Frame Synchronization

The Timeline maintains `m_layer` and `m_frame` [src/app/ui/timeline/timeline.h:437-438]() which must stay synchronized with the Editor:

- `setLayer()` [src/app/ui/timeline/timeline.cpp:445-468](): Updates active layer, expands parent groups
- `setFrame()` [src/app/ui/timeline/timeline.cpp:470-514](): Updates active frame, handles onionskin invalidation
- Both methods propagate changes to `m_editor` if they differ

**Sources:** [src/app/ui/timeline/timeline.h:437-438](), [src/app/ui/timeline/timeline.cpp:445-514]()

## Input Chain and Clipboard Operations

The Timeline implements `InputChainElement` [src/app/ui/timeline/timeline.h:76]() to handle clipboard operations:

| Method | Description |
|--------|-------------|
| `onCanCut()` | Returns true if range is selected |
| `onCanCopy()` | Returns true if range is selected |
| `onCanPaste()` | Returns true if clipboard has compatible data |
| `onCut()` | Copies range to clipboard and clears |
| `onCopy()` | Copies range to clipboard |
| `onPaste()` | Pastes from clipboard to current position |
| `onClear()` | Clears selected range without copying |

The clipboard timer (`m_clipboard_timer`) [src/app/ui/timeline/timeline.h:478]() triggers marching ants animation around the copied range [src/app/ui/timeline/timeline.cpp:623-644]().

**Sources:** [src/app/ui/timeline/timeline.h:76](), [src/app/ui/timeline/timeline.h:478](), [src/app/ui/timeline/timeline.cpp:623-644]()

### Copy/Cut/Paste Flow

```mermaid
sequenceDiagram
    participant User
    participant Timeline
    participant Clipboard
    participant DocRangeOps
    
    User->>Timeline: Press Ctrl+C
    Timeline->>Timeline: onCopy()
    Timeline->>Clipboard: setRange(m_document, m_range)
    Timeline->>Timeline: activateClipboardRange()
    Timeline->>Timeline: Start m_clipboard_timer
    
    User->>Timeline: Press Ctrl+V
    Timeline->>Timeline: onPaste()
    Timeline->>Clipboard: getDocumentRangeInfo()
    Timeline->>DocRangeOps: copy_range()
    Timeline->>Timeline: clearClipboardRange()
```

**Sources:** [src/app/ui/timeline/timeline.cpp:1513-1596]()

## Scrolling and Viewport Management

The Timeline implements `ScrollableViewDelegate` [src/app/ui/timeline/timeline.h:70]() to manage scrolling:

- `visibleSize()`: Returns viewport dimensions [src/app/ui/timeline/timeline.cpp:3668-3674]()
- `viewScroll()`: Returns current scroll position [src/app/ui/timeline/timeline.cpp:3676-3681]()
- `setViewScroll()`: Updates scroll position [src/app/ui/timeline/timeline.cpp:3683-3694]()
- `updateScrollBars()`: Recalculates scrollbar ranges [src/app/ui/timeline/timeline.cpp:3510-3543]()

The viewport is tracked in `m_viewportArea` [src/app/ui/timeline/timeline.h:430](), and scrollbars are `m_hbar`/`m_vbar` [src/app/ui/timeline/timeline.h:428-429]().

**Sources:** [src/app/ui/timeline/timeline.h:70](), [src/app/ui/timeline/timeline.h:428-430](), [src/app/ui/timeline/timeline.cpp:3510-3694]()

### Auto-scrolling During Operations

During drag operations, the Timeline auto-scrolls when the mouse approaches edges:

- `showCel()` [src/app/ui/timeline/timeline.cpp:3763-3799](): Scrolls to make a specific cel visible
- `showCurrentCel()` [src/app/ui/timeline/timeline.cpp:3801-3804](): Scrolls to active cel
- Called during `STATE_MOVING_RANGE` to follow the drag [src/app/ui/timeline/timeline.cpp:1054-1096]()

**Sources:** [src/app/ui/timeline/timeline.cpp:3763-3804](), [src/app/ui/timeline/timeline.cpp:1054-1096]()

## Configuration and Preferences

Timeline behavior is controlled by preferences accessed through `timelinePref()` [src/app/ui/timeline/timeline.cpp:4070-4073]() and `docPref()` [src/app/ui/timeline/timeline.cpp:4075-4078]():

| Preference | Type | Purpose |
|------------|------|---------|
| `timelinePref().keepSelection()` | bool | Preserve range when switching editors |
| `docPref().thumbnails.enabled()` | bool | Show cel thumbnails |
| `docPref().thumbnails.zoom()` | double | Thumbnail zoom level (1.0-10.0) |
| `docPref().onionskin.active()` | bool | Enable onionskin overlay |
| `docPref().timeline.firstFrame()` | int | First frame number to display |

The gear button (`PART_HEADER_GEAR`) [src/app/ui/timeline/timeline.cpp:1201-1218]() opens `ConfigureTimelinePopup` for additional settings.

**Sources:** [src/app/ui/timeline/timeline.cpp:4070-4078](), [src/app/ui/timeline/timeline.cpp:1201-1218]()

---

# Page: Color Bar and Palette View

# Color Selection

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h

</details>



This document provides a comprehensive overview of Aseprite's color selection system, which allows users to choose, manage, and edit colors through various UI components. For information about the document color model, see [Document Model](#3).

## Overview

The Color Selection system consists of several interconnected components that enable users to select colors through different methods. The main components include:

- **ColorBar**: The main UI widget containing color selectors and palette management tools
- **PaletteView**: Widget for displaying and interacting with color palettes
- **Color Selectors**: Various specialized tools for selecting colors (wheel, spectrum, etc.)
- **Color Representation**: Internal mechanisms for storing and converting color values

## ColorBar

The `ColorBar` is the main UI component that houses all color selection tools and serves as the central hub for color management in Aseprite. It's implemented as a singleton that can be accessed via `ColorBar::instance()`.

![ColorBar Layout](https://i.imgur.com/placeholder.png)

The ColorBar consists of several sections:
- Top section with buttons for palette management and editing
- Palette view for selecting colors from a palette grid
- Color selector area showing one of several color picker tools
- Bottom area with foreground/background color buttons and alpha slider

```mermaid
graph TD
    subgraph "ColorBar Component Structure"
        ColorBar["ColorBar (main widget)"]
        PalHBox["m_palHBox (palette controls)"]
        TilesHBox["m_tilesHBox (tilemap controls)"]
        Splitter["m_splitter (main layout)"]
        
        subgraph "Palette Controls"
            EditPal["m_editPal (edit mode toggle)"]
            Buttons["m_buttons (palette options)"]
        end
        
        subgraph "Tilemap Controls"
            TilesButton["m_tilesButton"]
            TilesetModeButtons["m_tilesetModeButtons"]
        end
        
        subgraph "Main Content"
            PalettePlaceholder["m_palettePlaceholder"]
            SelectorPlaceholder["m_selectorPlaceholder"]
        end
        
        subgraph "Palette Area"
            SplitterPalTil["m_splitterPalTil"]
            PaletteView["m_paletteView"]
            TilesView["m_tilesView"]
        end
        
        subgraph "Color Selectors"
            TintShadeTone["m_tintShadeTone"]
            Spectrum["m_spectrum"]
            Wheel["m_wheel"]
        end
        
        subgraph "Color Buttons"
            ColorHelpers["m_colorHelpers"]
            FgColor["m_fgColor"]
            BgColor["m_bgColor"]
            TilesHelpers["m_tilesHelpers"]
            FgTile["m_fgTile"]
            BgTile["m_bgTile"]
        end
        
        ColorBar --> PalHBox
        ColorBar --> TilesHBox
        ColorBar --> Splitter
        ColorBar --> ColorHelpers
        ColorBar --> TilesHelpers
        
        PalHBox --> EditPal
        PalHBox --> Buttons
        
        TilesHBox --> TilesButton
        TilesHBox --> TilesetModeButtons
        
        Splitter --> PalettePlaceholder
        Splitter --> SelectorPlaceholder
        
        PalettePlaceholder --> SplitterPalTil
        SplitterPalTil --> PaletteView
        SplitterPalTil --> TilesView
        
        SelectorPlaceholder --> TintShadeTone
        SelectorPlaceholder --> Spectrum
        SelectorPlaceholder --> Wheel
        
        ColorHelpers --> FgColor
        ColorHelpers --> BgColor
        TilesHelpers --> FgTile
        TilesHelpers --> BgTile
    end
```

Sources:
- src/app/ui/color_bar.h:49-292
- src/app/ui/color_bar.cpp:138-268

The ColorBar provides several key methods for managing colors:

1. **Color Access Methods**:
   - `getFgColor()/getBgColor()`: Retrieve current foreground/background colors
   - `setFgColor()/setBgColor()`: Set new foreground/background colors

2. **Color Selector Management**:
   - `getColorSelector()`: Gets current color selector type
   - `setColorSelector()`: Changes the active color selector

3. **Mode Management**:
   - `setEditMode()`: Toggles palette editing mode
   - `setTilemapMode()`: Toggles between pixel and tile editing

The ColorBar observes the active document and responds to changes in the color mode, active layer, and other document properties.

Sources:
- src/app/ui/color_bar.cpp:387-447
- src/app/ui/color_bar.cpp:648-714

## Palette Management

The `PaletteView` widget is responsible for displaying and managing color palettes in a grid format. It handles selection, editing, and manipulation of palette entries.

```mermaid
graph TD
    subgraph "PaletteView Functionality"
        PaletteView["PaletteView"]
        Adapter["AbstractPaletteViewAdapter"]
        ColorPalAdapter["PaletteViewAdapter"]
        TileAdapter["TilesetViewAdapter"]
        
        PaletteView --> Adapter
        Adapter --> ColorPalAdapter
        Adapter --> TileAdapter
        
        PaletteView -- "selectColor()" --> Selection["Color Selection"]
        PaletteView -- "deselect()" --> Selection
        PaletteView -- "setSelectedEntries()" --> Selection
        
        PaletteView -- "cutToClipboard()" --> Editing["Palette Editing"]
        PaletteView -- "copyToClipboard()" --> Editing
        PaletteView -- "pasteFromClipboard()" --> Editing
        PaletteView -- "clearSelection()" --> Editing
        
        PaletteView -- "setColumns()" --> Layout["Layout Management"]
        PaletteView -- "setBoxSize()" --> Layout
    end
```

Sources:
- src/app/ui/palette_view.h:78-184
- src/app/ui/palette_view.cpp:346-505

Key features of the PaletteView include:

1. **Selection**:
   - Single color selection
   - Range selection with shift+click
   - Multiple selection with ctrl+click
   - Direct indexing with `selectColor(index)`

2. **Editing Operations**:
   - Cut/Copy/Paste color entries
   - Drag and drop to rearrange colors
   - Palette resizing

3. **Dual Mode Support**:
   - Works with both regular color palettes
   - Can display and manage tileset entries in tilemap mode

The PaletteView works through an adapter pattern, where concrete adapters (`PaletteViewAdapter` and `TilesetViewAdapter`) provide functionality for different types of content.

Sources:
- src/app/ui/palette_view.cpp:63-91
- src/app/ui/palette_view.cpp:95-184
- src/app/ui/palette_view.cpp:188-342

## Color Selectors

The `ColorSelector` class hierarchy provides various tools for selecting colors through different methods. The base `ColorSelector` class defines the common interface and behavior for all selectors.

```mermaid
classDiagram
    Widget <|-- ColorSelector
    IColorSource <|.. ColorSelector
    ColorSelector <|-- ColorWheel
    ColorSelector <|-- ColorSpectrum
    ColorSelector <|-- ColorTintShadeTone
    
    class Widget {
        +ui::Widget methods
    }
    
    class IColorSource {
        +getColorByPosition(Point): Color
    }
    
    class ColorSelector {
        -m_color: app::Color
        -m_paintFlags: int
        +selectColor(Color)
        +getColorByPosition(Point): Color
        +onPaintMainArea(Graphics, Rect)*
        +onPaintBottomBar(Graphics, Rect)*
        +getMainAreaColor(int, int, int, int): Color*
        +getBottomBarColor(int, int): Color*
        +ColorChange: Signal
    }
    
    class ColorWheel {
        -m_colorModel: ColorModel
        -m_harmony: Harmony
        -m_discrete: bool
        +setColorModel(ColorModel)
        +setHarmony(Harmony)
        +setDiscrete(bool)
    }
    
    class ColorSpectrum {
        +getMainAreaColor(int, int, int, int): Color
        +getBottomBarColor(int, int): Color
    }
    
    class ColorTintShadeTone {
        -m_hueWithSatValue: bool
        +getMainAreaColor(int, int, int, int): Color
        +getBottomBarColor(int, int): Color
    }
```

Sources:
- src/app/ui/color_selector.h:39-149
- src/app/ui/color_wheel.h:17-87
- src/app/ui/color_spectrum.h:15-43
- src/app/ui/color_tint_shade_tone.h:18-48

### Types of Color Selectors

Aseprite provides three main types of color selectors:

1. **ColorWheel**:
   - Circular wheel for selecting hue and saturation
   - Central area for value/lightness
   - Multiple color models: RGB, RYB, and Normal Map
   - Color harmony selection (complementary, triadic, etc.)
   - Discrete or continuous color selection

2. **ColorSpectrum**:
   - Rectangular spectrum showing hue and lightness
   - Bottom bar for saturation control
   - HSL color model based

3. **ColorTintShadeTone**:
   - Rectangular area showing saturation and value variations
   - Bottom bar for hue selection
   - Specialized for creating tints, shades, and tones

Each selector implements abstract methods from the base `ColorSelector` class to provide its unique behavior.

Sources:
- src/app/ui/color_wheel.cpp:51-590
- src/app/ui/color_spectrum.cpp:34-178
- src/app/ui/color_tint_shade_tone.cpp:28-218

## Color Selection Workflow

The color selection workflow involves interactions between several components:

```mermaid
sequenceDiagram
    participant User
    participant ColorBar as "ColorBar"
    participant PaletteView as "PaletteView"
    participant ColorSelector as "ActiveColorSelector"
    participant App as "Application"
    
    User->>ColorBar: Select Color Selector Type
    ColorBar->>ColorSelector: setColorSelector(type)
    
    alt Select from Palette
        User->>PaletteView: Click Color Entry
        PaletteView->>ColorBar: onPaletteViewIndexChange(index)
        ColorBar->>ColorBar: setFgColor/setBgColor
    else Select from Color Selector
        User->>ColorSelector: Click/Drag on Selector
        ColorSelector->>ColorBar: ColorChange Signal(color)
        ColorBar->>ColorBar: setFgColor/setBgColor
    end
    
    ColorBar->>App: Change Event Propagation
    App->>User: Update UI with New Color
```

The process flow includes:

1. User interacts with either the palette view or a color selector
2. The component processes the interaction and determines a color
3. The color is passed to the ColorBar via events or signals
4. The ColorBar updates the appropriate color (FG/BG) based on which mouse button was used
5. Change events propagate through the application

This design allows for a consistent color selection experience regardless of which method is used to pick colors.

Sources:
- src/app/ui/color_bar.cpp:1016-1049
- src/app/ui/color_selector.cpp:306-343

## Color Rendering and Display

The color selection system includes utilities for displaying colors in the UI:

```mermaid
graph TD
    subgraph "Color Display Utilities"
        DrawColor["draw_color()"]
        DrawColorButton["draw_color_button()"]
        DrawAlphaSlider["draw_alpha_slider()"]
        DrawCheckeredGrid["draw_checkered_grid()"]
        
        DrawColor -->|Used by| DrawColorButton
        DrawCheckeredGrid -->|Used by| DrawColor
        DrawCheckeredGrid -->|Used by| DrawAlphaSlider
    end
    
    subgraph "Color UI Components"
        ColorBar["ColorBar"]
        PaletteView["PaletteView"]
        ColorSelectors["Color Selectors"]
        
        ColorBar -->|Uses| DrawColorButton
        ColorBar -->|Uses| DrawAlphaSlider
        PaletteView -->|Uses| DrawColor
        ColorSelectors -->|Use| DrawAlphaSlider
    end
```

Sources:
- src/app/modules/gfx.h:31-64
- src/app/modules/gfx.cpp:78-352

Key rendering functions include:

1. **draw_color()**: Renders a color in a rectangular area
2. **draw_color_button()**: Renders a color button with borders and highlights
3. **draw_alpha_slider()**: Renders the alpha transparency slider
4. **draw_checkered_grid()**: Renders the transparency checkerboard pattern

These functions handle various color formats and transparency, ensuring that colors are displayed correctly in the UI.

## Performance Optimizations

The color selection system includes several optimizations:

1. **Background Rendering**: Color selectors use a dedicated thread for rendering to avoid blocking the UI.
2. **Selective Redrawing**: Only areas that need updating are redrawn when color parameters change.
3. **Adaptive Detail**: Color selectors can adjust their detail level based on performance requirements.

The `Painter` class in `ColorSelector` manages background rendering by:
- Creating a rendering thread when needed
- Processing render requests in a queue
- Delivering completed surfaces to the UI thread

Sources:
- src/app/ui/color_selector.cpp:74-234

## Integration with Document Model

The color selection system integrates with the document model through:

1. **Active Site Observation**: The ColorBar observes the active site (document, sprite, layer) and updates accordingly.
2. **Palette Synchronization**: Changes to the document palette are reflected in the UI.
3. **Tilemap Support**: Special handling for tilemap layers, showing tile selection instead of colors.

This integration ensures that color selection is always contextually appropriate for the current document state.

Sources:
- src/app/ui/color_bar.cpp:646-714

## Conclusion

Aseprite's color selection system provides a comprehensive set of tools for selecting and managing colors. The modular design allows for different selection methods to coexist while maintaining a consistent user experience. The system is well-integrated with the document model and includes performance optimizations for a responsive UI.

---

# Page: Context Bar and Tool Settings

# Context Bar and Tool Settings

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/app_brushes.cpp
- src/app/app_brushes.h
- src/app/commands/filters/cels_target.h
- src/app/commands/filters/filter_target_buttons.cpp
- src/app/commands/filters/filter_target_buttons.h
- src/app/ui/brush_popup.cpp
- src/app/ui/brush_popup.h
- src/app/ui/button_set.cpp
- src/app/ui/button_set.h
- src/app/ui/context_bar.cpp
- src/app/ui/context_bar.h
- src/app/ui/timeline/ani_controls.cpp
- src/app/xml_document.cpp
- src/app/xml_document.h

</details>



## Purpose and Scope

The Context Bar provides tool-specific configuration UI that dynamically adapts based on the currently active tool. It displays and manages settings such as brush size, opacity, tolerance, ink type, and other tool-specific parameters. The Context Bar synchronizes these settings with the application's preference system and observes tool changes to update its interface accordingly.

For information about the broader UI framework that hosts the Context Bar, see [UI Framework](#2). For details about the tools themselves and how they execute drawing operations, see [Drawing and Tool System](#5). For preference persistence, see [Preferences and Configuration](#8).

---

## Architecture Overview

The Context Bar system consists of three main layers: the `ContextBar` container widget, tool-specific field widgets, and the underlying `ButtonSet` reusable component. The architecture emphasizes dynamic UI composition where fields are shown/hidden based on the active tool.

```mermaid
graph TB
    subgraph "Main Components"
        ContextBar["ContextBar<br/>(HBox container)"]
        ActiveTool["tools::Tool"]
        Preferences["Preferences<br/>(tool-specific)"]
        AppBrushes["AppBrushes<br/>(brush management)"]
    end
    
    subgraph "Field Widgets"
        BrushType["BrushTypeField<br/>(ButtonSet)"]
        BrushSize["BrushSizeField<br/>(IntEntry)"]
        InkType["InkTypeField<br/>(ButtonSet)"]
        InkOpacity["InkOpacityField<br/>(AlphaEntry)"]
        Tolerance["ToleranceField<br/>(IntEntry)"]
        Dynamics["DynamicsField<br/>(ButtonSet)"]
        OtherFields["...other tool-specific fields"]
    end
    
    subgraph "UI Components"
        ButtonSet["ButtonSet<br/>(Grid-based button container)"]
        BrushPopup["BrushPopup<br/>(brush selection)"]
    end
    
    ContextBar -->|"contains"| BrushType
    ContextBar -->|"contains"| BrushSize
    ContextBar -->|"contains"| InkType
    ContextBar -->|"contains"| InkOpacity
    ContextBar -->|"contains"| Tolerance
    ContextBar -->|"contains"| Dynamics
    ContextBar -->|"contains"| OtherFields
    
    ContextBar -->|"observes"| ActiveTool
    ContextBar -->|"reads/writes"| Preferences
    ContextBar -->|"uses"| AppBrushes
    
    BrushType -.inherits from.-> ButtonSet
    InkType -.inherits from.-> ButtonSet
    Dynamics -.inherits from.-> ButtonSet
    
    BrushType -->|"opens"| BrushPopup
    BrushPopup -->|"uses"| AppBrushes
    
    Preferences -.persists.-> BrushSize
    Preferences -.persists.-> InkOpacity
    Preferences -.persists.-> Tolerance
```

**Sources:** [src/app/ui/context_bar.h:62-227](), [src/app/ui/context_bar.cpp:88-2530]()

---

## ButtonSet Component

`ButtonSet` is a reusable grid-based button container that serves as the foundation for many Context Bar controls. It provides multi-item selection with configurable behavior and is used extensively for tool option toggles.

### ButtonSet Class Structure

```mermaid
classDiagram
    class ButtonSet {
        +MultiMode m_multiMode
        +bool m_offerCapture
        +bool m_triggerOnMouseUp
        +addItem(text, style) Item*
        +addItem(icon, style) Item*
        +selectedItem() int
        +setSelectedItem(index)
        +deselectItems()
        +setMultiMode(mode)
        +ItemChange signal
        +RightClick signal
        #onItemChange(item)
        #onSelectItem(item, focusItem, msg)
    }
    
    class Item {
        +SkinPartPtr m_icon
        +setIcon(icon)
        +buttonSet() ButtonSet*
        #onClick()
        #onRightClick()
        #onPaint(ev)
        #onProcessMessage(msg)
    }
    
    class Grid {
        <<ui framework>>
    }
    
    ButtonSet --|> Grid
    ButtonSet *-- Item : contains
```

### Multi-Selection Modes

The `ButtonSet::MultiMode` enum defines three selection behaviors:

| Mode | Behavior | Use Case |
|------|----------|----------|
| `One` | Only one item can be selected (radio button) | Mutually exclusive options (e.g., ink types) |
| `Set` | Each item is independent (checkbox) | Independent toggles (e.g., channel filters) |
| `OneOrMore` | Single-click selects one, Ctrl+click for multiple | Flexible selection (e.g., layers) |

**Sources:** [src/app/ui/button_set.h:21-85](), [src/app/ui/button_set.cpp:194-385]()

---

## ContextBar Class Hierarchy

The `ContextBar` class implements multiple interfaces to integrate with the application's observation and docking systems.

```mermaid
classDiagram
    class ContextBar {
        -ZoomButtons* m_zoomButtons
        -BrushTypeField* m_brushType
        -BrushSizeField* m_brushSize
        -InkTypeField* m_inkType
        -InkOpacityField* m_inkOpacity
        -ToleranceField* m_tolerance
        -DynamicsField* m_dynamics
        -doc::BrushRef m_activeBrush
        +updateForActiveTool()
        +updateForTool(tool)
        +setActiveBrush(brush)
        +activeBrush(tool, ink) BrushRef
        +createBrushSlotFromPreferences() BrushSlot
        +setInkType(type)
        +getDynamics() DynamicsOptions
    }
    
    class DocObserverWidget {
        <<template HBox>>
        +onDocChange(doc)
    }
    
    class ActiveToolObserver {
        <<interface>>
        +onActiveToolChange(tool)
    }
    
    class ContextBarObserver {
        <<observable interface>>
    }
    
    class Dockable {
        <<interface>>
        +dockableAt() int
        +dockHandleSide() int
    }
    
    ContextBar --|> DocObserverWidget
    ContextBar ..|> ActiveToolObserver
    ContextBar ..|> ContextBarObserver
    ContextBar ..|> Dockable
```

The `ContextBar` uses the observer pattern to respond to tool changes. When `onActiveToolChange()` is called, it updates the visibility and state of field widgets to match the new tool's requirements.

**Sources:** [src/app/ui/context_bar.h:62-69](), [src/app/ui/context_bar.cpp:1634-2530]()

---

## Tool-Specific Field Classes

The `ContextBar` contains numerous nested classes that encapsulate individual tool settings. Each field class manages its own UI and synchronizes with preferences.

### Common Field Types

```mermaid
graph LR
    subgraph "Numeric Entry Fields"
        BrushSize["BrushSizeField<br/>IntEntry<br/>1-255 px"]
        BrushAngle["BrushAngleField<br/>IntEntry<br/>-180 to 180°"]
        Tolerance["ToleranceField<br/>IntEntry<br/>0-255"]
        SprayWidth["SprayWidthField<br/>IntEntry<br/>1-32"]
        SpraySpeed["SpraySpeedField<br/>IntEntry<br/>1-100"]
    end
    
    subgraph "Button-Based Fields"
        BrushType["BrushTypeField<br/>ButtonSet<br/>opens BrushPopup"]
        InkType["InkTypeField<br/>ButtonSet<br/>opens ink menu"]
        Pivot["PivotField<br/>ButtonSet<br/>9 positions"]
        Dynamics["DynamicsField<br/>ButtonSet<br/>opens DynamicsPopup"]
    end
    
    subgraph "Specialized Fields"
        InkOpacity["InkOpacityField<br/>AlphaEntry<br/>0-255"]
        InkShades["InkShadesField<br/>HBox<br/>color shading"]
        TransformFields["TransformationFields<br/>HBox<br/>position/size/rotation"]
    end
```

### Field Implementation Pattern

Most field classes follow a common pattern:

1. **Inherit from UI widget** (e.g., `IntEntry`, `ButtonSet`)
2. **Override `onValueChange()`** to write to preferences
3. **Check `g_updatingFromCode` flag** to prevent feedback loops
4. **Read from `Preferences::instance().tool(tool)`**

Example structure from `BrushSizeField`:

```mermaid
sequenceDiagram
    participant User
    participant BrushSizeField
    participant Preferences
    participant ContextBar
    
    User->>BrushSizeField: Changes value
    BrushSizeField->>BrushSizeField: onValueChange()
    BrushSizeField->>BrushSizeField: Check g_updatingFromCode
    BrushSizeField->>Preferences: tool(activeTool).brush.size(value)
    Note over Preferences: Preference saved
    Note over ContextBar: Other observers notified
```

**Sources:** [src/app/ui/context_bar.cpp:255-271](), [src/app/ui/context_bar.cpp:273-297](), [src/app/ui/context_bar.cpp:352-367]()

---

## Brush Management Integration

The Context Bar integrates tightly with the `AppBrushes` system for brush selection and management.

### BrushTypeField and BrushPopup

The `BrushTypeField` displays the current brush and opens the `BrushPopup` when clicked.

```mermaid
graph TB
    BrushTypeField["BrushTypeField"]
    BrushPopup["BrushPopup"]
    AppBrushes["AppBrushes"]
    StandardBrushes["StandardBrushes<br/>(Circle, Square, Line)"]
    CustomBrushes["CustomBrushes<br/>(User-defined slots)"]
    
    BrushTypeField -->|"onClick"| BrushPopup
    BrushPopup -->|"queries"| AppBrushes
    AppBrushes -->|"provides"| StandardBrushes
    AppBrushes -->|"provides"| CustomBrushes
    
    BrushPopup -->|"regenerate() creates ButtonSet"| CustomBrushes
    BrushPopup -->|"displays in grid"| StandardBrushes
```

### Brush Slot System

Brushes can be saved to numbered slots with associated settings:

| Slot Flag | Description | Stored In |
|-----------|-------------|-----------|
| `BrushType` | Brush shape (circle, square, image) | `BrushSlot::Flags` |
| `BrushSize` | Diameter in pixels | Tool preferences |
| `BrushAngle` | Rotation angle | Tool preferences |
| `FgColor` | Foreground color | Application state |
| `BgColor` | Background color | Application state |
| `ImageColor` | Use brush's original colors | Brush data |
| `InkType` | Blending mode | Tool preferences |
| `InkOpacity` | Alpha value | Tool preferences |
| `Shade` | Color gradient | Shading system |
| `PixelPerfect` | Enable pixel-perfect mode | Tool preferences |
| `Locked` | Prevent modification | Slot metadata |

When a brush slot is selected, `ContextBar::setActiveBrushBySlot()` applies all flagged settings:

```mermaid
sequenceDiagram
    participant User
    participant BrushPopup
    participant ContextBar
    participant Preferences
    participant AppBrushes
    
    User->>BrushPopup: Clicks brush slot
    BrushPopup->>ContextBar: setActiveBrushBySlot(slot)
    ContextBar->>AppBrushes: getBrushSlot(slot)
    AppBrushes-->>ContextBar: BrushSlot with flags
    
    alt Has BrushType flag
        ContextBar->>Preferences: tool.brush.type = slot.brush.type
    end
    
    alt Has BrushSize flag
        ContextBar->>Preferences: tool.brush.size = slot.brush.size
    end
    
    alt Has InkType flag
        ContextBar->>Preferences: tool.ink = slot.inkType
    end
    
    ContextBar->>ContextBar: updateForActiveTool()
    Note over ContextBar: UI reflects new settings
```

**Sources:** [src/app/ui/context_bar.cpp:157-253](), [src/app/ui/brush_popup.cpp:355-467](), [src/app/app_brushes.cpp:210-296]()

---

## Preference Synchronization

The Context Bar maintains bidirectional synchronization with the `Preferences` system. The global flag `g_updatingFromCode` prevents infinite update loops.

### Update Flow Diagram

```mermaid
graph TB
    subgraph "User Initiates Change"
        UserInput["User modifies field"]
        FieldWidget["Field Widget<br/>(e.g., BrushSizeField)"]
        Pref["Preferences::instance()<br/>.tool(tool).brush.size"]
    end
    
    subgraph "Programmatic Change"
        ToolChange["Tool changes"]
        ContextBar["ContextBar::updateForTool()"]
        ReadPref["Read from Preferences"]
        UpdateUI["Update field values<br/>with g_updatingFromCode=true"]
    end
    
    UserInput --> FieldWidget
    FieldWidget -->|"onValueChange()"| CheckFlag{g_updatingFromCode?}
    CheckFlag -->|"false"| Pref
    CheckFlag -->|"true"| Skip["Skip (prevent loop)"]
    
    ToolChange --> ContextBar
    ContextBar --> ReadPref
    ReadPref --> UpdateUI
    UpdateUI -.->|"setValue()"| FieldWidget
    FieldWidget -.->|"triggers onValueChange()"| CheckFlag
```

### Key Synchronization Points

The Context Bar reads preferences in these scenarios:

1. **Tool Change**: `onActiveToolChange()` → `updateForActiveTool()` → reads all tool preferences
2. **Document Change**: `onDocChange()` → updates document-specific fields
3. **Site Change**: `onActiveSiteChange()` → updates layer/frame-specific settings

The Context Bar writes preferences when:

1. **Field Modified**: Each field's `onValueChange()` writes to `Preferences::instance().tool(tool)`
2. **Brush Selected**: `setActiveBrushBySlot()` applies slot settings to preferences
3. **Ink Type Changed**: `setInkType()` updates ink preferences (possibly for all tools if shared)

**Sources:** [src/app/ui/context_bar.cpp:95](), [src/app/ui/context_bar.cpp:260-270](), [src/app/ui/context_bar.cpp:1634-2530]()

---

## Dynamic UI Updates

The Context Bar dynamically shows/hides fields based on the active tool's requirements. The `updateForActiveTool()` method orchestrates this process.

### Tool-Specific Field Visibility

```mermaid
graph TD
    UpdateForTool["updateForActiveTool()"]
    GetTool["Get active tool"]
    CheckToolType{Tool Type?}
    
    UpdateForTool --> GetTool
    GetTool --> CheckToolType
    
    CheckToolType -->|"Pencil/Brush"| ShowBrush["Show:<br/>- BrushType<br/>- BrushSize<br/>- BrushAngle<br/>- InkType<br/>- InkOpacity<br/>- Dynamics"]
    
    CheckToolType -->|"Eraser"| ShowEraser["Show:<br/>- BrushSize<br/>- BrushType<br/>- InkType (limited)"]
    
    CheckToolType -->|"Paint Bucket"| ShowBucket["Show:<br/>- Tolerance<br/>- Contiguous<br/>- PaintBucketSettings"]
    
    CheckToolType -->|"Selection"| ShowSelection["Show:<br/>- SelectionMode<br/>- TransparentColor<br/>- Pivot<br/>- RotAlgorithm"]
    
    CheckToolType -->|"Spray"| ShowSpray["Show:<br/>- BrushType<br/>- SprayWidth<br/>- SpraySpeed"]
    
    CheckToolType -->|"Text"| ShowText["Show:<br/>- FontSelector"]
    
    CheckToolType -->|"Moving Pixels"| ShowTransform["Show:<br/>- TransformationFields<br/>- DropPixels"]
```

### Field Initialization Pattern

Fields are created once during `ContextBar` construction but their visibility is toggled dynamically:

1. **Construction**: All possible fields are allocated and added as children
2. **Initial Hide**: Fields start hidden (not in layout)
3. **Tool Change**: `updateForActiveTool()` shows/hides fields via `setVisible()`
4. **Layout Update**: Parent widget relayouts to accommodate visible fields

Example from the code:

```mermaid
sequenceDiagram
    participant ContextBar
    participant Tool
    participant BrushType
    participant InkType
    participant Manager
    
    Note over ContextBar: Tool changes to Pencil
    ContextBar->>Tool: getInk()
    ContextBar->>Tool: getController()
    ContextBar->>Tool: getPointShape()
    
    alt Tool uses brushes
        ContextBar->>BrushType: setVisible(true)
    end
    
    alt Tool uses ink
        ContextBar->>InkType: setVisible(true)
        ContextBar->>InkType: setInkTypeIcon(inkType)
    end
    
    ContextBar->>ContextBar: layout()
    ContextBar->>Manager: invalidate()
    Note over Manager: UI redraws with new fields
```

**Sources:** [src/app/ui/context_bar.cpp:1634-2530]()

---

## Specialized Field Components

### TransformationFields

The `TransformationFields` class provides real-time editing of pixel transformation parameters during a `MovingPixelsState`:

```mermaid
classDiagram
    class TransformationFields {
        -CustomEntry m_x
        -CustomEntry m_y
        -CustomEntry m_w
        -CustomEntry m_h
        -CustomEntry m_angle
        -CustomEntry m_skew
        -Transformation m_t
        +update(transformation)
        -onChangePos(newBounds)
        -onChangeSize(newBounds)
        -onChangeAngle()
        -onChangeSkew()
        -updateEditor()
    }
    
    class CustomEntry {
        +onFormatExprFocusLeave(buf)
        +onProcessMessage(msg)
    }
    
    class ExprEntry {
        <<evaluates expressions>>
    }
    
    TransformationFields *-- CustomEntry
    CustomEntry --|> ExprEntry
```

When the user modifies transformation fields, the changes are immediately applied to the active `Editor`'s transformation state, providing live preview.

**Sources:** [src/app/ui/context_bar.cpp:963-1139]()

### InkShadesField

The `InkShadesField` manages color shading sequences for the shading ink type:

- Displays a row of colors as a gradient
- Can be populated from palette selection
- Supports reversing the shade order
- Saves custom shades to configuration for reuse
- Creates `doc::Remap` objects for the shading algorithm

**Sources:** [src/app/ui/context_bar.cpp:523-691]()

### DynamicsField

The `DynamicsField` provides access to pressure-sensitive drawing dynamics:

```mermaid
graph LR
    DynamicsButton["DynamicsField<br/>(ButtonSet)"]
    DynamicsPopup["DynamicsPopup"]
    Options["Options:<br/>- Stabilizer<br/>- Size dynamics<br/>- Angle dynamics<br/>- Gradient<br/>- Pressure thresholds"]
    Preferences["Preferences<br/>tool.dynamics"]
    
    DynamicsButton -->|"onClick"| DynamicsPopup
    DynamicsPopup -->|"displays"| Options
    Options -->|"saves to"| Preferences
    DynamicsButton -->|"getDynamics()"| Preferences
```

The dynamics are used by the tool loop system to modulate brush properties based on stylus pressure and velocity.

**Sources:** [src/app/ui/context_bar.cpp:1141-1275]()

---

## ButtonSet Usage Patterns

The `ButtonSet` component is used throughout the Context Bar in different configurations:

### Configuration Examples

| Field | Columns | Multi-Mode | Trigger | Purpose |
|-------|---------|------------|---------|---------|
| `ZoomButtons` | 3 | One | MouseUp | Zoom to 100%, center, fit screen |
| `BrushTypeField` | 1 | One | MouseUp | Open brush popup |
| `InkTypeField` | 1 | One | MouseDown | Open ink menu |
| `PaintBucketSettings` | 1 | One | MouseDown | Open settings menu |
| `PivotField` | 1 | One | MouseDown | Open pivot position menu |
| `FilterTargetButtons` | 4 | Set | MouseDown | Toggle RGBA/Index channels |

### Trigger-On-Mouse-Up Pattern

For single-item ButtonSets that open popups, the trigger-on-mouse-up pattern is used:

```mermaid
sequenceDiagram
    participant User
    participant ButtonSetItem
    participant ButtonSet
    participant Popup
    
    User->>ButtonSetItem: Mouse Down
    ButtonSetItem->>ButtonSetItem: captureMouse()
    ButtonSetItem->>ButtonSet: onSelectItem(this, true, msg)
    Note over ButtonSetItem: Item appears selected
    
    User->>ButtonSetItem: Mouse Up (still over item)
    ButtonSetItem->>ButtonSetItem: releaseMouse()
    ButtonSetItem->>ButtonSetItem: onClick()
    ButtonSetItem->>ButtonSet: onItemChange(this)
    ButtonSet->>Popup: showPopup()
    
    Note over Popup: Popup displays
    
    ButtonSetItem->>ButtonSet: deselectItems()
    Note over ButtonSetItem: Item returns to normal state
```

This pattern is enabled via `setTriggerOnMouseUp(true)` and prevents the button from staying visually selected after opening a popup.

**Sources:** [src/app/ui/button_set.cpp:106-182](), [src/app/ui/context_bar.cpp:97-141]()

---

## Summary Table: Key Classes and Responsibilities

| Class | Location | Responsibility |
|-------|----------|----------------|
| `ContextBar` | [src/app/ui/context_bar.h:62](), [src/app/ui/context_bar.cpp:1634]() | Main container; orchestrates field visibility; manages active brush |
| `ButtonSet` | [src/app/ui/button_set.h:21](), [src/app/ui/button_set.cpp:194]() | Reusable grid of clickable items with multi-selection support |
| `ButtonSet::Item` | [src/app/ui/button_set.h:23](), [src/app/ui/button_set.cpp:48]() | Individual button within ButtonSet; handles mouse events |
| `BrushTypeField` | [src/app/ui/context_bar.cpp:157]() | Displays current brush; opens BrushPopup |
| `BrushPopup` | [src/app/ui/brush_popup.h:19](), [src/app/ui/brush_popup.cpp:355]() | Popup for selecting standard and custom brushes |
| `AppBrushes` | [src/app/app_brushes.h:21](), [src/app/app_brushes.cpp:182]() | Manages standard brushes and custom brush slots; persists to XML |
| `BrushSizeField` | [src/app/ui/context_bar.cpp:255]() | IntEntry for brush diameter; syncs with tool preferences |
| `InkTypeField` | [src/app/ui/context_bar.cpp:467]() | ButtonSet that opens ink menu; displays current ink icon |
| `InkOpacityField` | [src/app/ui/context_bar.cpp:693]() | AlphaEntry for opacity; supports shared ink preferences |
| `InkShadesField` | [src/app/ui/context_bar.cpp:523]() | Manages color shade sequences; creates Remap for shading |
| `ToleranceField` | [src/app/ui/context_bar.cpp:352]() | IntEntry for flood fill tolerance |
| `DynamicsField` | [src/app/ui/context_bar.cpp:1141]() | ButtonSet that opens DynamicsPopup for pressure settings |
| `TransformationFields` | [src/app/ui/context_bar.cpp:963]() | Live editing of position, size, rotation, skew during pixel movement |

---

# Page: Status Bar and UI Panels

# Status Bar and UI Panels

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h
- src/ui/base.h
- src/ui/button.cpp
- src/ui/button.h
- src/ui/fit_bounds.cpp
- src/ui/fit_bounds.h
- src/ui/keys.h
- src/ui/manager.cpp
- src/ui/manager.h
- src/ui/menu.cpp
- src/ui/menu.h
- src/ui/message.cpp
- src/ui/message.h
- src/ui/message_type.h
- src/ui/system.cpp
- src/ui/system.h
- src/ui/viewport.cpp
- src/ui/viewport.h
- src/ui/widget.cpp
- src/ui/widget.h
- src/ui/window.cpp
- src/ui/window.h

</details>



## Overview

Aseprite's UI panels provide contextual information and controls for editing operations. The `StatusBar` displays real-time information about the current tool, selection, and document state, while specialized panels like the `Timeline`, `ColorBar`, and `ContextBar` provide focused interfaces for their respective domains. This page documents how these panels observe application state and update their display to reflect the current editing context.

For information about the Document Model that these panels display, see [Document Model](#4). For information about the Editor widget, see [Editor Widget](#3.1). For information about the Timeline, see [Timeline](#3.2). For information about the ColorBar, see [Color Bar and Palette View](#3.3). For information about the ContextBar, see [Context Bar and Tool Settings](#3.4).

## Architecture Overview

The UI panels in Aseprite use the observer pattern extensively to stay synchronized with application state changes. Panels observe the `Editor`, `Doc`, and `UIContext` to update their display when the active document, layer, frame, or tool changes.

### UI Panels Architecture

```mermaid
graph TB
    subgraph "Main UI Panels"
        StatusBar["StatusBar<br/>app::StatusBar"]
        Timeline["Timeline<br/>app::Timeline"]
        ColorBar["ColorBar<br/>app::ColorBar"]
        ContextBar["ContextBar<br/>app::ContextBar"]
    end
    
    subgraph "Observation Targets"
        Editor["Editor<br/>app::Editor"]
        Doc["Doc<br/>app::Doc"]
        UIContext["UIContext<br/>app::UIContext"]
        ActiveTool["ActiveToolManager<br/>tools::ActiveToolManager"]
    end
    
    subgraph "Observer Interfaces"
        ContextObserver["ContextObserver<br/>app::ContextObserver"]
        DocObserver["DocObserver<br/>app::DocObserver"]
        EditorObserver["EditorObserver<br/>app::EditorObserver"]
        ActiveToolObserver["ActiveToolObserver<br/>tools::ActiveToolObserver"]
    end
    
    StatusBar -.implements.-> ContextObserver
    StatusBar -.implements.-> DocObserver
    StatusBar -.implements.-> ActiveToolObserver
    Timeline -.implements.-> ContextObserver
    Timeline -.implements.-> DocObserver
    Timeline -.implements.-> EditorObserver
    ColorBar -.implements.-> ContextObserver
    ColorBar -.implements.-> DocObserver
    ContextBar -.implements.-> ContextObserver
    ContextBar -.implements.-> EditorObserver
    
    ContextObserver -.observes.-> UIContext
    DocObserver -.observes.-> Doc
    EditorObserver -.observes.-> Editor
    ActiveToolObserver -.observes.-> ActiveTool
    
    UIContext --> Editor
    UIContext --> Doc
    Editor --> Doc
```

Sources: [src/app/ui/status_bar.h:47-50](), [src/app/ui/timeline/timeline.h:69-78](), [src/app/ui/color_bar.h:50-55](), [src/app/context_observer.h:1-40](), [src/app/doc_observer.h:1-50]()

## StatusBar

The `StatusBar` displays contextual information at the bottom of the main window, including the current tool, color, cursor position, selection info, and document state. It uses a dynamic indicator system to show different information based on the current context.

### StatusBar Structure

```mermaid
graph TB
    subgraph "StatusBar Components"
        SB["StatusBar<br/>app::StatusBar"]
        Indicators["Indicators<br/>HBox container"]
        AboutBox["AboutStatusBar<br/>About info"]
        ZoomEntry["ZoomEntry<br/>Zoom controls"]
        FrameControls["Frame controls"]
    end
    
    subgraph "Indicator Types"
        TextIndicator["TextIndicator<br/>Text display"]
        IconIndicator["IconIndicator<br/>Icon display"]
        ColorIndicator["ColorIndicator<br/>Color swatch"]
        TileIndicator["TileIndicator<br/>Tile preview"]
    end
    
    SB --> Indicators
    SB --> AboutBox
    SB --> ZoomEntry
    SB --> FrameControls
    Indicators --> TextIndicator
    Indicators --> IconIndicator
    Indicators --> ColorIndicator
    Indicators --> TileIndicator
    
    subgraph "Information Sources"
        Editor["Editor<br/>Cursor position"]
        ActiveTool["ActiveTool<br/>Tool info"]
        Doc["Doc<br/>Document state"]
        Context["Context<br/>Active site"]
    end
    
    SB -.observes.-> Editor
    SB -.observes.-> ActiveTool
    SB -.observes.-> Doc
    SB -.observes.-> Context
```

Sources: [src/app/ui/status_bar.h:47-82](), [src/app/ui/status_bar.cpp:65-410]()

### Dynamic Indicators System

The `StatusBar` uses a flexible indicator system implemented in the `StatusBar::Indicators` class. Indicators are reused and updated dynamically based on what information needs to be displayed.

**Indicator Generation Flow:**

```mermaid
sequenceDiagram
    participant Caller
    participant StatusBar
    participant Indicators
    participant IndicatorsGen as IndicatorsGeneration
    
    Caller->>StatusBar: showColor(color)
    StatusBar->>Indicators: startIndicators()
    StatusBar->>IndicatorsGen: Create generator
    IndicatorsGen->>Indicators: add(icon)
    IndicatorsGen->>Indicators: add(color)
    IndicatorsGen->>Indicators: add(text)
    StatusBar->>Indicators: endIndicators()
    Indicators->>Indicators: Remove unused indicators
    Indicators->>Indicators: layout()
```

Sources: [src/app/ui/status_bar.cpp:263-410](), [src/app/ui/status_bar.cpp:412-501]()

The indicator system supports four types of indicators:

| Indicator Type | Purpose | Implementation |
|----------------|---------|----------------|
| `TextIndicator` | Display text information | [src/app/ui/status_bar.cpp:108-142]() |
| `IconIndicator` | Display icon images | [src/app/ui/status_bar.cpp:144-193]() |
| `ColorIndicator` | Display color swatches | [src/app/ui/status_bar.cpp:195-228]() |
| `TileIndicator` | Display tile previews | [src/app/ui/status_bar.cpp:230-261]() |

### Status Display Methods

The `StatusBar` provides multiple methods for displaying different types of information:

**Common Display Methods:**

| Method | Purpose | File Reference |
|--------|---------|----------------|
| `showColor(msecs, color)` | Display color information | [src/app/ui/status_bar.cpp:597-611]() |
| `showTile(msecs, tile)` | Display tile information | [src/app/ui/status_bar.cpp:613-621]() |
| `setStatusText(msecs, text)` | Display custom text | [src/app/ui/status_bar.cpp:564-582]() |
| `showTip(msecs, msg)` | Display tooltip message | [src/app/ui/status_bar.cpp:584-595]() |
| `showDefaultText()` | Show default document info | [src/app/ui/status_bar.cpp:531-539]() |

Sources: [src/app/ui/status_bar.h:60-80](), [src/app/ui/status_bar.cpp:531-621]()

### StatusBar Text Generation

The `StatusBar` generates contextual text based on the current editing state. The text includes information about:

- Current tool name and shortcut
- Cursor position (x, y coordinates)
- Selection size and bounds
- Document dimensions
- Zoom level
- Frame information

**Status Text Composition:**

```mermaid
graph LR
    subgraph "Information Components"
        Tool["Tool name + shortcut"]
        Pos["Cursor position"]
        Sel["Selection info"]
        Doc["Document size"]
        Zoom["Zoom level"]
        Frame["Frame number"]
    end
    
    subgraph "Generators"
        Gen["IndicatorsGeneration"]
    end
    
    Tool --> Gen
    Pos --> Gen
    Sel --> Gen
    Doc --> Gen
    Zoom --> Gen
    Frame --> Gen
    
    Gen --> Display["Status Bar Display"]
```

Sources: [src/app/ui/status_bar.cpp:623-754]()

## Panel Observer Patterns

UI panels use the observer pattern to stay synchronized with application state. Each panel implements specific observer interfaces to receive notifications about state changes.

### Observer Interface Implementation

```mermaid
graph TB
    subgraph "Timeline Observers"
        TL["Timeline"]
        TL_CO["ContextObserver"]
        TL_DO["DocsObserver"]
        TL_DCO["DocObserver"]
        TL_EO["EditorObserver"]
    end
    
    subgraph "ColorBar Observers"
        CB["ColorBar"]
        CB_CO["ContextObserver"]
        CB_DO["DocObserver"]
    end
    
    subgraph "StatusBar Observers"
        SB["StatusBar"]
        SB_CO["ContextObserver"]
        SB_DO["DocObserver"]
        SB_ATO["ActiveToolObserver"]
    end
    
    TL -.implements.-> TL_CO
    TL -.implements.-> TL_DO
    TL -.implements.-> TL_DCO
    TL -.implements.-> TL_EO
    
    CB -.implements.-> CB_CO
    CB -.implements.-> CB_DO
    
    SB -.implements.-> SB_CO
    SB -.implements.-> SB_DO
    SB -.implements.-> SB_ATO
    
    subgraph "Event Methods"
        onActiveSiteChange["onActiveSiteChange()"]
        onGeneralUpdate["onGeneralUpdate()"]
        onAfterFrameChanged["onAfterFrameChanged()"]
        onAfterLayerChanged["onAfterLayerChanged()"]
        onActiveToolChange["onActiveToolChange()"]
    end
    
    TL_CO --> onActiveSiteChange
    TL_DCO --> onGeneralUpdate
    TL_EO --> onAfterFrameChanged
    TL_EO --> onAfterLayerChanged
    SB_ATO --> onActiveToolChange
```

Sources: [src/app/ui/timeline/timeline.h:69-78](), [src/app/ui/color_bar.h:50-55](), [src/app/ui/status_bar.h:47-50]()

### Observer Event Flow

When a document change occurs, the notification flow follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant Doc
    participant UIContext
    participant Timeline
    participant ColorBar
    participant StatusBar
    
    User->>Editor: Change frame
    Editor->>Doc: setFrame()
    Doc->>Doc: notifyObservers()
    Doc->>Timeline: onAfterFrameChanged()
    Timeline->>Timeline: invalidate()
    Doc->>StatusBar: onGeneralUpdate()
    StatusBar->>StatusBar: updateFromEditor()
    
    User->>Editor: Change layer
    Editor->>UIContext: setActiveLayer()
    UIContext->>Timeline: onActiveSiteChange()
    Timeline->>Timeline: setLayer()
    UIContext->>ColorBar: onActiveSiteChange()
    ColorBar->>ColorBar: updateFromSite()
    UIContext->>StatusBar: onActiveSiteChange()
    StatusBar->>StatusBar: showDefaultText()
```

Sources: [src/app/ui/timeline/timeline.cpp:256-259](), [src/app/ui/timeline/timeline.cpp:2735-2762](), [src/app/ui/color_bar.cpp:1309-1450](), [src/app/ui/status_bar.cpp:765-779]()

## Panel Update Mechanisms

UI panels update their display through various mechanisms depending on the type of change that occurred.

### Update Triggers

**Timeline Update Triggers:**

| Trigger | Observer Method | Action |
|---------|----------------|--------|
| Layer added/removed | `onAddLayer()`, `onBeforeRemoveLayer()` | Regenerate layer rows | 
| Frame added/removed | `onAddFrame()`, `onRemoveFrame()` | Regenerate column structure |
| Cel added/removed | `onAddCel()`, `onAfterRemoveCel()` | Invalidate affected regions |
| Layer visibility changed | `onAfterLayerVisibilityChange()` | Update eye icons |
| Active layer changed | `onActiveSiteChange()` | Update selection highlight |
| Active frame changed | `onAfterFrameChanged()` | Update frame highlight |

Sources: [src/app/ui/timeline/timeline.cpp:2682-2762]()

**ColorBar Update Triggers:**

| Trigger | Observer Method | Action |
|---------|----------------|--------|
| Active site changed | `onActiveSiteChange()` | Update tileset view |
| Palette changed | `onAppPaletteChange()` | Refresh palette display |
| Tileset changed | `onTilesetChanged()` | Update tiles view |

Sources: [src/app/ui/color_bar.cpp:1309-1450]()

### Invalidation and Redraw

Panels use different strategies for updating their display:

**Full Regeneration:**
- Used when the structure changes significantly (e.g., layers added/removed)
- Calls `regenerateRows()` or `regenerateCols()` in `Timeline`
- Rebuilds internal data structures

**Partial Invalidation:**
- Used for visual-only changes (e.g., layer name changed)
- Calls `invalidate()` or `invalidateHit()` with specific regions
- Triggers repaint without rebuilding structures

**Timer-Based Updates:**
- `ColorBar` uses `m_redrawTimer` for clipboard range animation
- Delays updates to reduce frequent redraws

Sources: [src/app/ui/timeline/timeline.cpp:2497-2551](), [src/app/ui/color_bar.cpp:623-645]()

### Display Synchronization

```mermaid
sequenceDiagram
    participant DocChange as Document Change
    participant Doc as Doc
    participant Observers as Panel Observers
    participant Panel as UI Panel
    participant Manager as ui::Manager
    participant Display as Display
    
    DocChange->>Doc: Modify document
    Doc->>Doc: notifyObservers()
    Doc->>Observers: on*Event()
    Observers->>Panel: Update internal state
    Panel->>Panel: invalidate()
    Panel->>Manager: Enqueue paint message
    Note over Manager: Next event loop iteration
    Manager->>Manager: flushRedraw()
    Manager->>Panel: sendMessage(kPaintMessage)
    Panel->>Panel: onPaint()
    Panel->>Display: Draw to back buffer
    Manager->>Display: flipDisplay()
    Display->>Display: Present to screen
```

Sources: [src/ui/manager.cpp:854-882](), [src/app/ui/timeline/timeline.cpp:2497-2551]()

## Panel Layout and Docking

UI panels in Aseprite can be docked to different sides of the main window and support flexible layout arrangements.

### Dockable Interface

Panels that can be docked implement the `Dockable` interface, which specifies where the panel can be docked:

```mermaid
graph LR
    subgraph "Docking Positions"
        TOP["TOP"]
        BOTTOM["BOTTOM"]
        LEFT["LEFT"]
        RIGHT["RIGHT"]
        EXPANSIVE["EXPANSIVE"]
    end
    
    subgraph "Dockable Panels"
        Timeline["Timeline<br/>TOP | BOTTOM | LEFT | RIGHT | EXPANSIVE"]
        ColorBar["ColorBar<br/>LEFT | RIGHT | EXPANSIVE"]
        StatusBar["StatusBar<br/>BOTTOM | EXPANSIVE"]
    end
    
    Timeline -.can dock to.-> TOP
    Timeline -.can dock to.-> BOTTOM
    Timeline -.can dock to.-> LEFT
    Timeline -.can dock to.-> RIGHT
    ColorBar -.can dock to.-> LEFT
    ColorBar -.can dock to.-> RIGHT
    StatusBar -.can dock to.-> BOTTOM
```

Sources: [src/app/ui/timeline/timeline.h:163-166](), [src/app/ui/color_bar.h:129-133](), [src/app/ui/status_bar.h:114-120]()

### Panel Size Management

Each panel manages its size and layout differently:

**Timeline:**
- Adjustable separator between layer list and cel grid
- Horizontal and vertical scrollbars for navigation
- Remembers separator position in preferences

**ColorBar:**
- Splitter between palette/tiles and color selector
- Adjustable box size for palette entries
- Remembers layout in preferences

**StatusBar:**
- Fixed height with dynamic indicator layout
- Indicators expand/contract based on content
- About box and zoom controls on right side

Sources: [src/app/ui/timeline/timeline.cpp:244-275](), [src/app/ui/color_bar.cpp:231-259](), [src/app/ui/status_bar.cpp:263-410]()

### Panel Visibility

Panels can be shown or hidden through commands and preferences:

```mermaid
sequenceDiagram
    participant User
    participant Command
    participant Workspace
    participant Panel
    participant Preferences
    
    User->>Command: Execute toggle command
    Command->>Workspace: getPanel(type)
    alt Panel is visible
        Command->>Panel: setVisible(false)
        Panel->>Preferences: Save visibility state
    else Panel is hidden
        Command->>Panel: setVisible(true)
        Panel->>Preferences: Save visibility state
        Panel->>Panel: layout()
    end
```

Sources: [src/app/commands/cmd_toggle_timeline_bar.cpp:1-48]()

## Panel Interaction with Editor

Panels interact with the `Editor` to display and modify the current editing context. The interaction is bidirectional: panels observe the editor and also send updates back to it.

### Editor to Panel Communication

```mermaid
graph TB
    subgraph "Editor State Changes"
        FrameChange["Frame changed"]
        LayerChange["Layer changed"]
        ZoomChange["Zoom changed"]
        ToolChange["Tool changed"]
        MouseMove["Mouse moved"]
    end
    
    subgraph "Panel Updates"
        TimelineFrame["Timeline highlights frame"]
        TimelineLayer["Timeline highlights layer"]
        StatusZoom["StatusBar shows zoom"]
        StatusTool["StatusBar shows tool"]
        StatusPos["StatusBar shows position"]
    end
    
    FrameChange --> TimelineFrame
    LayerChange --> TimelineLayer
    ZoomChange --> StatusZoom
    ToolChange --> StatusTool
    MouseMove --> StatusPos
    
    subgraph "Notification Mechanism"
        EditorObserver["EditorObserver::onAfterFrameChanged()"]
        ContextObserver["ContextObserver::onActiveSiteChange()"]
    end
    
    FrameChange --> EditorObserver
    LayerChange --> ContextObserver
    EditorObserver --> TimelineFrame
    ContextObserver --> TimelineLayer
```

Sources: [src/app/ui/timeline/timeline.cpp:2735-2762](), [src/app/ui/status_bar.cpp:765-779]()

### Panel to Editor Communication

Panels can modify the editor state through direct method calls:

**Timeline to Editor:**
- `setFrame()`: Changes the active frame
- `setLayer()`: Changes the active layer
- Both trigger editor repaints and observer notifications

**ColorBar to Editor:**
- `setFgColor()` / `setBgColor()`: Changes active colors
- `setFgTile()` / `setBgTile()`: Changes active tiles
- Updates reflected in editor's color selection

Sources: [src/app/ui/timeline/timeline.cpp:470-514](), [src/app/ui/color_bar.cpp:404-448]()

## Panel Rendering

UI panels render their content using the `ui::Graphics` context provided by the UI framework. Each panel implements `onPaint()` to draw its specific content.

### Timeline Rendering

The `Timeline` uses a complex rendering system that draws:

1. **Header**: Frame numbers and controls
2. **Layer List**: Layer names and icons
3. **Cel Grid**: Cells with content indicators
4. **Tags**: Animation tag markers

**Timeline Rendering Flow:**

```mermaid
graph TB
    onPaint["Timeline::onPaint(PaintEvent)"]
    
    onPaint --> drawTop["drawTop()<br/>Frame controls"]
    onPaint --> drawHeader["drawHeader()<br/>Frame numbers"]
    onPaint --> drawLayers["drawLayer(layerIdx)<br/>Layer names"]
    onPaint --> drawCels["drawCel(layerIdx, col)<br/>Cel content"]
    onPaint --> drawTags["drawTags()<br/>Animation tags"]
    onPaint --> drawOutline["drawRangeOutline()<br/>Selection"]
    
    drawCels --> drawCelLink["drawCelLinkDecorators()<br/>Link indicators"]
```

Sources: [src/app/ui/timeline/timeline.cpp:1593-1726]()

### StatusBar Rendering

The `StatusBar` rendering is handled by the indicator system:

1. **Indicators**: Each indicator type implements `onPaint()`
2. **Layout**: Indicators are arranged in left and right areas
3. **Background**: Uses theme colors for background

**Indicator Rendering:**

| Indicator | Rendering Method |
|-----------|-----------------|
| `TextIndicator` | Draws text using theme font and color |
| `IconIndicator` | Draws icon bitmap, optionally colored |
| `ColorIndicator` | Draws color swatch using `draw_color_button()` |
| `TileIndicator` | Draws tile preview using `draw_tile_button()` |

Sources: [src/app/ui/status_bar.cpp:126-261]()

### ColorBar Rendering

The `ColorBar` delegates most rendering to its child widgets:

- `PaletteView`: Renders the palette grid
- `Splitter`: Renders the separator between sections
- Color selector widgets: Render the color picker interface

Sources: [src/app/ui/color_bar.cpp:636-654]()

## Conclusion

The tabs and panels system provides a flexible interface for working with multiple documents and views in Aseprite. It allows users to organize their workspace through tab navigation, dragging and dropping, and panel splitting. The system's architecture is designed to provide a responsive and intuitive user experience while maintaining a clean separation of concerns between different components.

---

# Page: Document Model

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

# Page: Sprite Structure

# Sprite Structure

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
- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



This document describes the `doc::Sprite` class, which serves as the central container for all visual and temporal elements of an animation or image in Aseprite. It covers sprite properties (dimensions, color mode, pixel ratio), the sprite's role as a container for layers/frames/palettes/tags/slices/tilesets, and sprite creation and initialization.

For information about the layer hierarchy within a sprite, see [Layers and Layer Hierarchy](#4.2). For details on how pixel data is stored and linked to layers and frames, see [Cels and Images](#4.3). For frame sequencing and animation tags, see [Frames, Tags, and Animation](#4.4).

## The Sprite Class

The `doc::Sprite` class represents a complete image or animation project. Each sprite is owned by a `Doc` (document) and contains all visual elements, temporal information, and metadata for the project.

```mermaid
graph TB
    Doc["Doc<br/>(app::Doc)"]
    Sprite["Sprite<br/>(doc::Sprite)"]
    Context["Context<br/>(app::Context)"]
    
    Doc -->|"owns (unique_ptr)"| Sprite
    Doc -->|"managed by"| Context
    Sprite -->|"document()"| Doc
    
    subgraph "Creation Flow"
        ImageSpec["ImageSpec<br/>(width, height, colorMode, transparentColor)"]
        MakeStdSprite["Sprite::MakeStdSprite(spec, ncolors)"]
        DocConstructor["new Doc(sprite)"]
        
        ImageSpec -->|"passed to"| MakeStdSprite
        MakeStdSprite -->|"returns"| Sprite
        Sprite -->|"passed to"| DocConstructor
    end
```

**Sources:** [src/app/script/sprite_class.cpp:75-149](), [src/app/script/sprite_class.cpp:259-271]()

The sprite is typically accessed through the active `Site` in a `Context`. When a document is created, it takes ownership of a sprite instance. The sprite maintains a back-reference to its owning document via `sprite->document()`.

## Core Sprite Properties

The sprite stores fundamental properties that define the canvas and color characteristics:

| Property | Type | Description | Access Pattern |
|----------|------|-------------|----------------|
| Width | `int` | Canvas width in pixels | `sprite->width()` |
| Height | `int` | Canvas height in pixels | `sprite->height()` |
| Color Mode | `doc::ColorMode` | RGB, Indexed, Grayscale, or Tilemap | `sprite->pixelFormat()` / `sprite->colorMode()` |
| Pixel Ratio | `gfx::PixelRatio` | Non-square pixel aspect ratio | `sprite->pixelRatio()` |
| Transparent Color | `doc::color_t` | Mask color for indexed mode | `sprite->transparentColor()` |
| Total Frames | `doc::frame_t` | Number of animation frames | `sprite->totalFrames()` |

**Sources:** [src/app/script/sprite_class.cpp:75-149](), [src/app/ui/status_bar.cpp:1-707]()

### Color Modes

Aseprite supports four color modes, defined in `doc::ColorMode`:

```mermaid
graph LR
    ColorMode["ColorMode Enum"]
    RGB["RGB<br/>(32-bit RGBA)"]
    GRAYSCALE["GRAYSCALE<br/>(16-bit Value+Alpha)"]
    INDEXED["INDEXED<br/>(8-bit palette index)"]
    TILEMAP["TILEMAP<br/>(tile indices)"]
    
    ColorMode --> RGB
    ColorMode --> GRAYSCALE
    ColorMode --> INDEXED
    ColorMode --> TILEMAP
```

**Sources:** [src/app/script/engine.cpp:260-268]()

Each mode determines how pixel data is stored in images and which operations are available. RGB uses 32 bits per pixel with full color and alpha. Grayscale stores 16-bit value and alpha. Indexed uses 8-bit palette indices. Tilemap stores tile references for tile-based editing (see [Tilemap Support](#4.6)).

### ImageSpec

Sprite creation requires a `doc::ImageSpec` that packages the initial configuration:

```mermaid
graph TB
    ImageSpec["ImageSpec"]
    ColorMode["colorMode: ColorMode"]
    Width["width: int"]
    Height["height: int"]
    MaskColor["maskColor: color_t"]
    ColorSpace["colorSpace: ColorSpaceRef"]
    
    ImageSpec -->|contains| ColorMode
    ImageSpec -->|contains| Width
    ImageSpec -->|contains| Height
    ImageSpec -->|contains| MaskColor
    ImageSpec -->|contains| ColorSpace
    
    SpriteCreation["Sprite::MakeStdSprite(spec, ncolors)"]
    ImageSpec -.passed to.-> SpriteCreation
```

**Sources:** [src/app/script/sprite_class.cpp:85-132](), [src/app/script/image_class.cpp:114-196]()

## Sprite as a Container

The sprite acts as the root container for all document elements. It provides access to layers, frames, palettes, tags, slices, and tilesets:

```mermaid
graph TB
    Sprite["Sprite<br/>(doc::Sprite)"]
    
    Root["root()<br/>LayerGroup"]
    Palette["palette(frame)<br/>Palette"]
    Tags["tags()<br/>Tags collection"]
    Slices["slices()<br/>Slices collection"]
    Tilesets["tilesets()<br/>Tilesets"]
    
    Sprite -->|"contains"| Root
    Sprite -->|"has per-frame"| Palette
    Sprite -->|"contains"| Tags
    Sprite -->|"contains"| Slices
    Sprite -->|"contains"| Tilesets
    
    Root -->|"contains hierarchy of"| Layers["Layer objects"]
    
    subgraph "Frame Dimension"
        Frame0["frame 0"]
        Frame1["frame 1"]
        FrameN["frame N"]
    end
    
    Palette -.indexed by.-> Frame0
    Palette -.indexed by.-> Frame1
    Palette -.indexed by.-> FrameN
```

**Sources:** [src/app/script/sprite_class.cpp:1-700](), [src/app/ui/timeline/timeline.cpp:229-384]()

### Layer Hierarchy

The sprite's root is a `doc::LayerGroup` accessed via `sprite->root()`. All layers exist within this tree structure. Layers can be regular image layers, groups, or tilemaps. The sprite itself does not directly store a flat list of layers—they are organized hierarchically under the root group.

**Sources:** [src/app/script/sprite_class.cpp:344-368](), [src/app/ui/timeline/timeline.cpp:118-142]()

For details on layer types and hierarchy, see [Layers and Layer Hierarchy](#4.2).

### Frames

Frames represent the temporal dimension of the sprite. Each frame has an associated duration (in milliseconds) and can have cels on various layers. The sprite stores the total number of frames via `sprite->totalFrames()` and provides iteration:

```mermaid
graph LR
    Sprite["sprite"]
    Frames["Frame Sequence<br/>0 to totalFrames()-1"]
    Layer["Layer"]
    Cel["Cel(frame, image)"]
    
    Sprite -->|"frame dimension"| Frames
    Layer -->|"cel(frame)"| Cel
    Cel -.associated with.-> Frames
```

**Sources:** [src/app/script/sprite_class.cpp:398-453](), [src/app/ui/timeline/timeline.cpp:470-514]()

For frame management, tags, and animation, see [Frames, Tags, and Animation](#4.4).

### Palettes

Each sprite can have a palette associated with each frame, accessed via `sprite->palette(frame_t)`. This allows for palette animation in indexed color mode. The palette defines the color table for indexed images.

**Sources:** [src/app/script/sprite_class.cpp:273-305](), [src/app/ui/color_bar.cpp:273-305]()

For palette management and color handling, see [Palettes and Color Management](#4.5).

### Tags

Tags (accessed via `sprite->tags()`) define named animation segments within the frame sequence. Each tag has a from-frame, to-frame, animation direction, and optional color/name.

**Sources:** [src/app/script/sprite_class.cpp:534-569](), [src/app/ui/timeline/timeline.cpp:597-616]()

### Slices

Slices (accessed via `sprite->slices()`) define rectangular regions of interest, often used for exporting sprite sheets or defining UI elements like 9-slice regions.

**Sources:** [src/app/script/sprite_class.cpp:571-586]()

### Tilesets

For tilemap layers, the sprite contains tilesets (accessed via `sprite->tilesets()`). Each tileset is a collection of tile images that can be referenced by tilemap layers.

**Sources:** [src/app/ui/color_bar.cpp:690-702](), [src/app/ui/palette_view.cpp:335-344]()

For details on tilemap support, see [Tilemap Support](#4.6).

## Sprite Creation and Initialization

Sprites are created using the factory method `Sprite::MakeStdSprite()`:

```mermaid
sequenceDiagram
    participant Client
    participant ImageSpec
    participant Sprite
    participant Doc
    participant Context
    
    Client->>ImageSpec: Create spec (width, height, colorMode)
    Client->>Sprite: MakeStdSprite(spec, ncolors)
    Sprite->>Sprite: Create internal structures
    Sprite->>Sprite: Create root LayerGroup
    Sprite->>Sprite: Add background layer (if needed)
    Sprite->>Sprite: Create initial palette
    Sprite-->>Client: Return unique_ptr<Sprite>
    Client->>Doc: new Doc(sprite.get())
    Client->>Sprite: release() ownership to Doc
    Client->>Context: Add document
```

**Sources:** [src/app/script/sprite_class.cpp:75-149](), [src/app/script/app_object.cpp:59-110]()

The standard sprite creation initializes:
1. A root `LayerGroup`
2. Optionally, a background layer (depending on color mode and settings)
3. An initial palette (256 colors for indexed mode, default RGB palette otherwise)
4. The first frame (frame 0)

### Background Layer Behavior

For indexed color mode sprites, a background layer is typically created by default. The background layer is non-transparent and fills the entire canvas. This behavior differs from RGB/Grayscale modes where the initial layer is transparent.

**Sources:** [src/app/script/sprite_class.cpp:455-507]()

## Sprite Modification Operations

The sprite supports various modification operations, typically executed through commands or transactions:

### Resizing

Sprite resizing changes the canvas dimensions and scales all content. This is implemented via `CommandId::SpriteSize()`:

**Sources:** [src/app/script/sprite_class.cpp:160-184]()

### Cropping

Cropping reduces the sprite bounds to a specified rectangle, removing content outside the crop region:

**Sources:** [src/app/script/sprite_class.cpp:186-209]()

### Layer/Frame Management

Operations for adding/removing layers and frames are provided through the `DocApi`:

```mermaid
graph TB
    Sprite["Sprite"]
    DocApi["DocApi<br/>(app/doc_api.h)"]
    Transaction["Transaction / Tx"]
    
    Commands["Commands"]
    
    Sprite -->|"modified via"| DocApi
    DocApi -->|"wrapped in"| Transaction
    
    Commands -.uses.-> DocApi
    
    subgraph "Layer Operations"
        AddLayer["addLayer(parent, layer, after)"]
        RemoveLayer["removeLayer(layer)"]
    end
    
    subgraph "Frame Operations"
        AddFrame["addFrame(sprite, frame)"]
        RemoveFrame["removeFrame(sprite, frame)"]
    end
    
    DocApi --> AddLayer
    DocApi --> RemoveLayer
    DocApi --> AddFrame
    DocApi --> RemoveFrame
```

**Sources:** [src/app/script/sprite_class.cpp:344-453]()

### Flattening

The flatten operation merges all visible layers into a single layer, implemented via `cmd::FlattenLayers`:

**Sources:** [src/app/script/sprite_class.cpp:328-342]()

## Sprite in the UI Context

In the UI, sprites are displayed and manipulated through editors and the timeline:

```mermaid
graph TB
    UIContext["UIContext"]
    ActiveSite["activeSite()"]
    Doc["Doc"]
    Sprite["Sprite"]
    Editor["Editor<br/>(Canvas view)"]
    Timeline["Timeline<br/>(Frame/Layer UI)"]
    
    UIContext -->|"provides"| ActiveSite
    ActiveSite -->|"references"| Doc
    ActiveSite -->|"references"| Sprite
    Doc -->|"owns"| Sprite
    
    Editor -->|"displays"| Sprite
    Timeline -->|"controls"| Sprite
    
    Editor -->|"observes"| Doc
    Timeline -->|"observes"| Doc
```

**Sources:** [src/app/ui/timeline/timeline.cpp:317-384](), [src/app/ui/status_bar.cpp:1-707]()

The `Editor` widget renders the sprite content, while the `Timeline` widget provides frame and layer management UI. Both observe the document for changes to stay synchronized.

---

# Page: Layers and Layer Hierarchy

# Layers and Frames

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
- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



This document describes how layers and frames are implemented in the Aseprite codebase, including their structure, relationships, and serialization. Layers and frames form the foundation of sprite organization and animation in Aseprite, with cels connecting these two systems together.

For information about the Sprite structure that contains layers and frames, see [Sprite Structure](#3.1).
For information about cels and images, see [Cels and Images](#3.3).

## Layer System Overview

Aseprite uses a hierarchical layer system to organize sprite content. Layers are stored in a tree structure, allowing for layer groups that can contain other layers.

```mermaid
graph TD
    Sprite["Sprite"] --> Root["LayerGroup (root)"]
    Root --> L1["LayerImage"]
    Root --> G1["LayerGroup"]
    Root --> LT["LayerTilemap"]
    G1 --> L2["LayerImage"]
    G1 --> L3["LayerImage"]
```

Sources: [src/doc/CMakeLists.txt:47-52](), [src/doc/layer.h]()

### Layer Types

Aseprite has three main layer types, all inheriting from the base `Layer` class:

1. **LayerImage**: The standard layer type that can contain cels with image data
2. **LayerGroup**: A container for other layers, creating a hierarchy
3. **LayerTilemap**: A specialized layer type that references a tileset and contains tilemaps instead of regular images

```mermaid
classDiagram
    Layer <|-- LayerGroup
    Layer <|-- LayerImage
    LayerImage <|-- LayerTilemap
    
    class Layer {
        +flags: LayerFlags
        +name: string
        +userData: UserData
        +isVisible(): bool
        +isEditable(): bool
        +isCollapsed(): bool
    }
    
    class LayerGroup {
        +layers: LayerList
        +addLayer()
        +removeLayer()
        +layersCount(): int
    }
    
    class LayerImage {
        +blendMode: BlendMode
        +opacity: int
        +getCel(frame): Cel
        +getCels(): CelList
    }
    
    class LayerTilemap {
        +tilesetIndex: tileset_index
    }
```

Sources: [src/doc/layer.cpp](), [src/doc/layer_tilemap.cpp]()

### Layer Properties

Layers have multiple properties represented as flags:

```
LayerFlags:
- Visible: Layer is visible
- Editable: Layer can be edited
- LockMovement: Layer position is locked
- Background: Layer is the background
- PreferLinkedCels: Prefer linked cels when copying
- Collapsed: Group is collapsed
- Reference: Layer is a reference layer
```

Each layer also contains:
- A name
- User data (for custom properties)
- A UUID (when enabled)
- Parent-child relationships for hierarchical organization

Sources: [src/doc/layer.h](), [src/doc/user_data.h](), [src/doc/layer_io.cpp:39-110]()

## Frame System

Unlike layers, frames aren't represented by explicit classes in Aseprite but rather as indices (`frame_t`) in a sequence. The Sprite class manages frame information including:

- Total number of frames
- Frame durations (milliseconds per frame)
- Frame tags (labels and properties for frame ranges)

```mermaid
graph TD
    Sprite --> FramesList["Frames (frame_t indices)"]
    Sprite --> TagsList["Tags (frame ranges)"]
    Sprite --> DurationsList["Frame Durations"]
    
    FramesList --> Frame1["Frame 1"]
    FramesList --> Frame2["Frame 2"]
    FramesList --> FrameN["Frame N"]
    
    DurationsList --> Dur1["Duration 1"]
    DurationsList --> Dur2["Duration 2"]
    DurationsList --> DurN["Duration N"]
    
    TagsList --> Tag1["Tag 1 (frames x-y)"]
    TagsList --> Tag2["Tag 2 (frames i-j)"]
```

Sources: [src/ase_format.cpp:385-406](), [src/dio/aseprite_decoder.cpp:63-67]()

## Cel System: Connecting Layers and Frames

Cels are the bridge between layers and frames, representing content at a specific frame for a specific layer.

```mermaid
graph LR
    subgraph "Documents Structure"
        Sprite --> Layers["Layer List"] 
        Sprite --> Frames["Frame List"]
        Layers --> Layer1["Layer 1"]
        Layers --> Layer2["Layer 2"]
        
        Layer1 --> Cel1["Cel (frame 1)"]
        Layer1 --> Cel2["Cel (frame 3)"]
        Layer2 --> Cel3["Cel (frame 1)"]
        Layer2 --> Cel4["Cel (frame 2)"]
        
        Cel1 --> CelData1["CelData (Image)"]
        Cel2 --> CelData2["CelData (Image)"]
        Cel3 --> CelData3["CelData (Image)"]
        Cel4 --> Link["Link to Cel3's data"]
    end
```

Key characteristics of cels:
- A cel belongs to a single layer
- A cel is associated with a specific frame
- A cel can contain image data (in CelData) or be a link to another cel
- Linked cels share the same image data, allowing for efficient storage
- Cels have position coordinates (x, y) within the sprite canvas
- Cels have opacity and z-index (for layer ordering adjustments)

Sources: [src/app/ui/timeline/timeline.cpp:652-693](), [src/dio/aseprite_decoder.cpp:164-176]()

## Frames and Layer Visualization

The Timeline UI component visualizes the relationship between layers and frames, allowing for manipulation of both dimensions.

```mermaid
graph TD
    subgraph "Timeline UI"
        TimelineObj["Timeline"] --> Headers["Headers Section"]
        TimelineObj --> CelsMatrix["Cels Matrix"]
        TimelineObj --> Tags["Tags Section"]
        
        Headers --> LayerHeaders["Layer Headers"]
        Headers --> FrameHeaders["Frame Headers"]
        
        CelsMatrix --> Cell1["Cel UI (Layer 1, Frame 1)"]
        CelsMatrix --> Cell2["Cel UI (Layer 1, Frame 2)"]
        CelsMatrix --> Cell3["Cel UI (Layer 2, Frame 1)"]
        CelsMatrix --> Cell4["Cel UI (Layer 2, Frame 2)"]
    end
```

The Timeline component handles:
- Layer visibility and properties (via icons in layer headers)
- Frame navigation and selection
- Cel selection, movement, and copying
- Tag management
- Range selection (for multiple layers/frames/cels)

Sources: [src/app/ui/timeline/timeline.h:74-498](), [src/app/ui/timeline/timeline.cpp:80-196]()

## Serialization in the ASE File Format

Layers and frames are serialized in the ASE file format with specific chunks:

```mermaid
graph TD
    ASEFile["ASE File"] --> Header["File Header\n(frames count)"]
    ASEFile --> FramesSection["Frames Section"]
    
    FramesSection --> Frame1["Frame 1 Header"]
    FramesSection --> Frame2["Frame 2 Header"]
    
    Frame1 --> Chunk1["Chunks for Frame 1"]
    Frame2 --> Chunk2["Chunks for Frame 2"]
    
    Chunk1 --> LayerChunks["Layer Chunks (first frame only)"]
    Chunk1 --> CelChunks1["Cel Chunks"]
    Chunk1 --> PaletteChunk1["Palette Chunk"]
    
    Chunk2 --> CelChunks2["Cel Chunks"]
    Chunk2 --> PaletteChunk2["Palette Chunk (if changed)"]
    
    LayerChunks --> Layer1["Layer 1 Data"]
    LayerChunks --> Layer2["Layer 2 Data"]
    
    CelChunks1 --> Cel1["Cel Data (L1,F1)"]
    CelChunks1 --> Cel2["Cel Data (L2,F1)"]
    
    CelChunks2 --> Cel3["Cel Data (L1,F2)"]
    CelChunks2 --> Cel4["Cel Data (L2,F2)"]
```

Key aspects of the serialization:
1. The file header contains the total frame count
2. Layer definitions only appear in the first frame's chunks
3. Each frame has its own set of cel chunks
4. Cels can be raw, compressed, or linked to other cels
5. Frame duration is stored in each frame's header
6. Layer properties (visibility, editability, etc.) are stored in layer chunks

Sources: [src/ase_format.cpp:384-499](), [src/dio/aseprite_decoder.cpp:98-175](), [docs/ase-file-specs.md:162-206]()

### Layer Chunk Format

The layer chunk in the ASE file format stores:
- Layer flags (visibility, editability, etc.)
- Layer type (image, group, tilemap)
- Child level (for hierarchy)
- Blend mode and opacity
- Layer name
- Tileset index (for tilemap layers)
- UUID (if enabled)

Sources: [docs/ase-file-specs.md:162-206](), [src/dio/aseprite_decoder.cpp:546-630]()

### Frame and Cel Storage

Frames are represented by frame headers containing:
- Size in bytes
- Magic number
- Number of chunks
- Frame duration in milliseconds

Cels are stored in chunks containing:
- Layer index
- Position (x, y)
- Opacity
- Cel type (raw, compressed, linked)
- Z-index
- Image data or link information

Sources: [docs/ase-file-specs.md:102-125](), [docs/ase-file-specs.md:209-248](), [src/dio/aseprite_decoder.cpp:819-827]()

## Document Recovery

The recovery system for layers and frames includes:
- Independent serialization of layer structures
- Storage of parent-child relationships for layer hierarchy
- Recovery of cels with their associated image data
- Maintenance of frame count and durations

This allows documents to be recovered even if they were not properly saved.

Sources: [src/app/crash/read_document.cpp:445-513](), [src/app/crash/write_document.cpp:132-288]()

## User Interface Interaction

The Timeline widget is the primary interface for interacting with layers and frames:

```mermaid
graph TD
    TimelineUI["Timeline UI"] --> Selection["Selection Management"]
    TimelineUI --> Navigation["Layer/Frame Navigation"]
    TimelineUI --> Editing["Layer/Frame Editing"]
    
    Selection --> LayerSel["Layer Selection"]
    Selection --> FrameSel["Frame Selection"]
    Selection --> CelSel["Cel Selection"]
    Selection --> RangeSel["Range Selection"]
    
    Editing --> LayerProps["Layer Properties\n(visibility, editability)"]
    Editing --> FrameDur["Frame Duration"]
    Editing --> CelProps["Cel Properties\n(position, opacity)"]
    Editing --> DragDrop["Drag and Drop"]
```

Key UI interactions:
- Clicking on layer headers to select/modify layers
- Clicking on frame headers to select/navigate frames
- Clicking on cels to select specific layer+frame combinations
- Drag and drop operations for moving/copying cels
- Range selection for operating on multiple layers/frames/cels
- Layer properties management (visibility, locking, etc.)

Sources: [src/app/ui/timeline/timeline.cpp:614-840](), [src/app/ui/timeline/timeline.cpp:967-1189]()

## Technical Implementation Details

### Layer Organization in Memory

Layers are stored in a hierarchical structure:
- The Sprite contains a root LayerGroup
- Each LayerGroup contains a LayerList of child layers
- Each LayerImage (including LayerTilemap) contains a map of cels indexed by frame

Sources: [src/app/crash/read_document.cpp:281-316](), [src/doc/layer_io.cpp:40-106]()

### Virtual vs. Real Frames

The Timeline UI works with "virtual frames" which are then converted to "real frames" in the Sprite:
- Virtual frames (col_t): Indices used in the Timeline UI
- Real frames (frame_t): Actual frame indices in the Sprite
- The TimelineAdapter handles conversion between these two frame types

Sources: [src/app/ui/timeline/timeline.h:77-82](), [src/app/ui/timeline/timeline.cpp:512-518]()

### Range Selection

The Timeline supports selecting ranges of:
- Layers
- Frames
- Cels (combinations of layers and frames)

This allows for batch operations on multiple elements.

Sources: [src/app/ui/timeline/timeline.cpp:520-585](), [src/app/ui/timeline/timeline.h:122-135]()

## Conclusion

The layers and frames systems in Aseprite form the foundation of sprite organization and animation. Layers provide spatial organization through a hierarchical structure, while frames provide temporal organization for animations. Cels connect these two systems, representing content at specific layer/frame intersections.

The implementations are optimized for both memory efficiency (through linked cels) and performance (through specialized data structures), while providing a flexible foundation for Aseprite's sprite editing capabilities.

---

# Page: Cels and Images

# Cels and Images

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



This document explains the cel and image system in Aseprite, which forms the core of how pixel data is organized and manipulated within the application. Cels and images are fundamental components of the document model, providing the structure needed for both static pixel art and animations.

For information about the overall document structure, see [Document Model](#3).

## Core Concepts

In Aseprite, cels and images work together but serve distinct purposes in the document hierarchy:

- **Image**: Represents the actual pixel data (a bitmap)
- **Cel**: Links an image to a specific position, frame, and layer in the sprite

The relationship between these components is critical to understanding how Aseprite handles animation, layers, and editing operations.

```mermaid
graph TD
    subgraph "Document Model Hierarchy"
        Sprite["Sprite"]
        Layer["Layer"]
        Frame["Frame"]
        Cel["Cel"]
        CelData["CelData"]
        Image["Image"]
        
        Sprite --> Layer
        Sprite --> Frame
        Layer --> Cel
        Frame --> Cel
        Cel --> CelData
        CelData --> Image
    end
```

Sources: [src/doc/CMakeLists.txt:1-96](), [src/app/ui/editor/editor.h:1-512]()

### Key Relationships

- A **Sprite** contains multiple **Layers** and **Frames**
- A **Cel** is positioned at the intersection of a **Layer** and a **Frame**
- Each **Cel** references a **CelData** object, which in turn contains an **Image**
- Multiple **Cels** can share the same **Image** through different **CelData** objects (for animation reuse)

## Image Class

The `Image` class represents the actual pixel data as a bitmap. It is the foundational element that stores color information.

```mermaid
classDiagram
    class Image {
        -PixelFormat format
        -int width
        -int height
        -pixel_t* pixels
        +getPixel(int x, int y)
        +putPixel(int x, int y, pixel_t color)
        +clear(pixel_t color)
        +copy(const Image* src)
    }
```

Sources: [src/app/ui/editor/tool_loop_impl.cpp:649-699](), [src/dio/aseprite_decoder.cpp:487-504]()

### Image Properties

| Property | Description |
|----------|-------------|
| `format` | Pixel format (RGB, Grayscale, Indexed) |
| `width` | Width in pixels |
| `height` | Height in pixels |
| `pixels` | Pointer to the actual pixel data |

### Pixel Formats

Images in Aseprite can have one of three pixel formats:

1. **RGB/RGBA (32-bit)**: Each pixel has red, green, blue, and alpha components
2. **Grayscale (16-bit)**: Each pixel has value and alpha components
3. **Indexed (8-bit)**: Each pixel is an index into a color palette

```mermaid
graph TD
    subgraph "Image Pixel Storage"
        RGB["RGBA Format (32-bit)"]
        Gray["Grayscale Format (16-bit)"]
        Idx["Indexed Format (8-bit)"]
        
        RGB --> RGBA["Red, Green, Blue, Alpha (4 bytes)"]
        Gray --> VA["Value, Alpha (2 bytes)"]
        Idx --> Index["Index into palette (1 byte)"]
    end
```

Sources: [src/app/file/ase_format.cpp:40-46](), [src/app/ui/editor/editor.cpp:632-647]()

## Cel Class

The `Cel` class represents a drawable element at a specific frame and layer. It connects an image to a position in the animation timeline.

```mermaid
classDiagram
    class Cel {
        -frame_t frame
        -int x
        -int y
        -int opacity
        -CelData* data
        +Image* image()
        +void setImage(Image* image)
        +gfx::Rect bounds()
        +bool isLinked()
    }
```

Sources: [src/app/ui/editor/standby_state.cpp:527-534]()

### Cel Properties

| Property | Description |
|----------|-------------|
| `frame` | The animation frame this cel belongs to |
| `x, y` | Position of the cel relative to the sprite origin |
| `opacity` | Transparency level (0-255) |
| `data` | Reference to the CelData containing the image |

### Cel Types

There are several types of cels in Aseprite:

1. **Regular Cel**: A standard cel with its own image data
2. **Linked Cel**: References another cel's image (for reusing content across frames)
3. **Compressed Cel**: Uses compressed image data in the file format

## CelData

The `CelData` class serves as an intermediary between `Cel` and `Image`. It allows multiple cels to share the same image data.

```mermaid
graph TD
    subgraph "Multiple Cels Sharing an Image"
        Cel1["Cel (Frame 1)"]
        Cel2["Cel (Frame 2)"]
        CelData1["CelData"]
        Image1["Image"]
        
        Cel1 --> CelData1
        Cel2 --> CelData1
        CelData1 --> Image1
    end
```

Sources: [src/app/ui/editor/pixels_movement.cpp:111-127]()

This sharing mechanism is crucial for:
- Memory efficiency (not duplicating identical frames)
- Animation techniques (reusing images across frames)
- Linking cels for simultaneous editing

## Rendering Pipeline

When Aseprite renders the canvas, it processes cels and images through several stages:

### 1. Editor Rendering

The `Editor` class in Aseprite is responsible for rendering cels and images to the screen:

```mermaid
flowchart TD
    A["Editor::drawSpriteUnclippedRect"] --> B["Editor::drawOneSpriteUnclippedRect"]
    B --> C["Get image region to render"]
    C --> D["Setup RenderEngine"]
    D --> E["Render image with effects"]
    E --> F["Draw to screen"]
```

Sources: [src/app/ui/editor/editor.cpp:570-784]()

### 2. Cel Compositing

Multiple cels from different layers are composited together:

1. Start with background layer (if present)
2. Process each visible layer from bottom to top
3. For each layer, find the cel at the current frame
4. Apply the cel's opacity and blending mode
5. Render the cel's image at its position

## Cel Creation and Manipulation

Cels and images can be manipulated through several mechanisms in Aseprite:

### Creating and Editing

The `ToolLoop` system handles the creation and modification of pixel data:

```mermaid
flowchart TD
    A["ToolLoop"] --> B["ToolLoopManager"]
    B --> C["Editor::drawingState"]
    C --> D["Modify Image"]
    D --> E["Update Cel"]
    E --> F["Refresh Display"]
```

Sources: [src/app/ui/editor/tool_loop_impl.cpp:465-571](), [src/app/tools/tool_loop_manager.cpp:43-87]()

### Moving Pixels

The `PixelsMovement` class manages operations like moving, rotating, and scaling selections:

```mermaid
flowchart TD
    A["PixelsMovement"] --> B["Create temporary image"]
    B --> C["Apply transformation"]
    C --> D["Use ExtraCel for preview"]
    D --> E["Commit changes to original cel"]
```

Sources: [src/app/ui/editor/pixels_movement.cpp:110-169](), [src/app/ui/editor/moving_pixels_state.cpp:61-87]()

## Storage in File Format

Cels and images are stored in the Aseprite (.ase/.aseprite) file format using a chunk-based structure:

### Cel Chunks

The ASE file format stores cels in dedicated chunks:

```mermaid
flowchart TD
    A["Cel Chunk (0x2005)"] --> B["Layer Index (WORD)"]
    B --> C["X Position (SHORT)"]
    C --> D["Y Position (SHORT)"]
    D --> E["Opacity (BYTE)"]
    E --> F["Cel Type (WORD)"]
    F -->|0| G["Raw Cel"]
    F -->|1| H["Linked Cel"]
    F -->|2| I["Compressed Image Cel"]
    G --> G1["Width (WORD)"]
    G1 --> G2["Height (WORD)"]
    G2 --> G3["Pixel Data"]
    H --> H1["Frame Position (WORD)"]
    I --> I1["Width (WORD)"]
    I1 --> I2["Height (WORD)"]
    I2 --> I3["Compressed Data"]
```

Sources: [src/app/file/ase_format.cpp:181-191](), [src/dio/aseprite_decoder.cpp:164-176]()

### Image Compression

Images can be stored in compressed format using zlib compression, which is particularly important for large sprites or animations.

## Common Operations

Here are some common operations involving cels and images:

| Operation | Description | Key Classes/Methods |
|-----------|-------------|---------------------|
| Creating a new cel | Add a cel to a layer at a specific frame | `Layer::addCel()` |
| Editing pixel data | Modify the contents of an image | `ToolLoop`, `putPixel()` |
| Moving a cel | Change a cel's position | `Cel::setPosition()` |
| Copying a cel | Create a duplicate of a cel | `Cel::createCopy()` |
| Linking cels | Make multiple cels share the same image | `Cel::setLink()` |
| Rendering a cel | Draw a cel's image to the screen | `Editor::drawOneSpriteUnclippedRect()` |

Sources: [src/app/ui/editor/standby_state.cpp:183-234](), [src/app/ui/editor/drawing_state.cpp:61-137]()

## Interactions with Other Systems

The cel and image system interfaces with other parts of Aseprite:

1. **Layers**: Cels belong to specific layers in the sprite
2. **Timeline**: Cels are organized by frame in the animation timeline
3. **Tools**: Drawing tools modify image data through the ToolLoop system
4. **Selection**: Selections can be used to isolate regions of images for editing
5. **File I/O**: Cels and images are saved and loaded from ASE files

Cels and images form the foundation of Aseprite's document model, enabling both static pixel art creation and frame-by-frame animation through a flexible, efficient structure.

Sources: [src/app/ui/editor/editor.cpp:144-164](), [src/app/ui/editor/pixels_movement.cpp:250-295]()

---

# Page: Frames, Tags, and Animation

# Frames, Tags, and Animation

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
- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



This document describes the frame, tag, and animation systems in Aseprite's document model. Frames are the fundamental temporal units that compose an animation, while tags define named segments of frames with specific animation properties. This page covers the data structures and relationships in the `doc` namespace that represent frames and tags, as well as how they interact with the sprite model.

For information about sprite structure and properties, see [Sprite Structure](#4.1). For layer and cel management, see [Layers and Layer Hierarchy](#4.2) and [Cels and Images](#4.3). For UI components that display frames and tags, see [Timeline](#3.2).

## Frame Management

Frames in Aseprite are represented as zero-based indices of type `doc::frame_t`. Unlike layers or cels, frames are not stored as discrete objects; instead, a sprite maintains a frame count and associated per-frame properties.

### Frame Model

```mermaid
graph TB
    Sprite["doc::Sprite"]
    FrameCount["m_frames (totalFrames)"]
    FrameDurations["m_frlens (frame durations)"]
    Tags["doc::Tags collection"]
    
    Sprite -->|contains| FrameCount
    Sprite -->|contains| FrameDurations
    Sprite -->|contains| Tags
    
    FrameDurations -->|"indexed by frame_t"| Duration["duration in msecs"]
    Tags -->|"contains"| Tag["doc::Tag objects"]
    Tag -->|"references"| FrameRange["fromFrame to toFrame"]
```

**Frame Operations Diagram**

```mermaid
graph LR
    AddFrame["addFrame()"]
    RemoveFrame["removeFrame()"]
    SetDuration["setFrameDuration()"]
    GetDuration["frameDuration()"]
    
    AddFrame -->|"inserts at position"| FrameArray["Frame array"]
    RemoveFrame -->|"removes from position"| FrameArray
    SetDuration -->|"updates m_frlens"| FrameArray
    GetDuration -->|"reads m_frlens"| FrameArray
    
    FrameArray -->|"affects"| Cels["doc::Cel positions"]
    FrameArray -->|"affects"| Tags["doc::Tag ranges"]
```

Sources: [src/doc/sprite.h](), [src/doc/sprite.cpp](), [src/app/script/sprite_class.cpp:398-453]()

### Frame Indexing and Ranges

The `doc::frame_t` type represents frame indices, typically starting from 0. The sprite maintains the total number of frames and provides access to frame-specific properties:

- `totalFrames()` - Returns the total number of frames in the sprite
- `frameDuration(frame_t frame)` - Returns duration in milliseconds for a specific frame
- `setFrameDuration(frame_t frame, int msecs)` - Sets the duration for a frame
- `lastFrame()` - Returns the index of the last frame (totalFrames - 1)

The `doc::SelectedFrames` class represents a selection of non-contiguous frames, used extensively in the Timeline UI for frame range operations.

Sources: [src/doc/sprite.h](), [src/doc/selected_frames.h](), [src/app/script/sprite_class.cpp:398-438]()

## Frame Duration

Each frame can have an individual duration specified in milliseconds. This allows for variable-speed animation where some frames display longer than others. The default frame duration is typically 100ms but can be configured.

### Duration Storage

```mermaid
graph TB
    Sprite["doc::Sprite"]
    Frlens["std::vector<int> m_frlens"]
    
    Sprite -->|"owns"| Frlens
    
    Frame0["frame 0: 100ms"]
    Frame1["frame 1: 150ms"]
    Frame2["frame 2: 50ms"]
    
    Frlens -->|"index 0"| Frame0
    Frlens -->|"index 1"| Frame1
    Frlens -->|"index 2"| Frame2
    
    AnimPlayer["Animation Player"]
    AnimPlayer -->|"reads durations"| Frlens
    
    SetFrameDur["setFrameDuration()"]
    SetFrameDur -->|"modifies"| Frlens
```

Sources: [src/doc/sprite.h](), [src/doc/sprite.cpp]()

### Frame Duration Operations

Frame durations are modified through the `DocApi` when inside a transaction, ensuring proper undo/redo support. The `doc::Sprite::setFrameDuration()` method updates the duration vector directly, but when called from commands, it's wrapped in undo commands.

Sources: [src/app/doc_api.cpp](), [src/app/script/sprite_class.cpp:398-438]()

## Tags

Tags (also called frame tags or animation tags) are named ranges of frames that define animation segments. Each tag specifies a start frame, end frame, animation direction, color, and name. Tags enable organizing complex animations into logical segments like "walk", "jump", "attack", etc.

### Tag Structure

```mermaid
graph TB
    Tag["doc::Tag"]
    Props["Tag Properties"]
    
    Tag -->|"has"| Props
    
    FromFrame["frame_t m_from"]
    ToFrame["frame_t m_to"]
    AniDir["doc::AniDir m_aniDir"]
    Color["color_t m_color"]
    Name["std::string m_name"]
    Repeat["int m_repeat"]
    
    Props -->|"contains"| FromFrame
    Props -->|"contains"| ToFrame
    Props -->|"contains"| AniDir
    Props -->|"contains"| Color
    Props -->|"contains"| Name
    Props -->|"contains"| Repeat
    
    AniDir -->|"can be"| Forward["FORWARD"]
    AniDir -->|"can be"| Reverse["REVERSE"]
    AniDir -->|"can be"| PingPong["PING_PONG"]
    AniDir -->|"can be"| PingPongRev["PING_PONG_REVERSE"]
```

Sources: [src/doc/tag.h](), [src/doc/tag.cpp](), [src/doc/anidir.h]()

### Tag Collection

Tags are stored in a `doc::Tags` collection owned by the sprite. The collection maintains tags in order and provides lookup methods:

- `getByName(const std::string& name)` - Find tag by name
- `add(Tag* tag)` - Add a new tag to the collection
- `remove(Tag* tag)` - Remove a tag from the collection

```mermaid
graph LR
    Sprite["doc::Sprite"]
    TagsCollection["doc::Tags m_tags"]
    
    Sprite -->|"owns"| TagsCollection
    
    Tag1["Tag: 'walk' (0-7)"]
    Tag2["Tag: 'jump' (8-15)"]
    Tag3["Tag: 'idle' (16-20)"]
    
    TagsCollection -->|"contains"| Tag1
    TagsCollection -->|"contains"| Tag2
    TagsCollection -->|"contains"| Tag3
    
    GetByName["getByName()"]
    GetByName -->|"searches"| TagsCollection
    
    AddTag["cmd::AddTag"]
    RemoveTag["cmd::RemoveTag"]
    
    AddTag -->|"modifies with undo"| TagsCollection
    RemoveTag -->|"modifies with undo"| TagsCollection
```

Sources: [src/doc/tags.h](), [src/doc/tags.cpp](), [src/app/script/sprite_class.cpp:534-569]()

### Creating and Modifying Tags

Tags are created through the `doc::Tag` constructor and added to the sprite's tag collection. When modifications are needed, commands ensure proper undo/redo:

- `cmd::AddTag` - Adds a tag to the sprite
- `cmd::RemoveTag` - Removes a tag from the sprite
- `cmd::SetTagRange` - Modifies the frame range of an existing tag
- `cmd::SetTagName` - Changes the tag's name
- `cmd::SetTagAniDir` - Changes the animation direction
- `cmd::SetTagColor` - Changes the tag's color

Sources: [src/app/cmd/add_tag.h](), [src/app/cmd/remove_tag.h](), [src/app/cmd/set_tag_range.h](), [src/app/script/sprite_class.cpp:534-547](), [src/app/script/tag_class.cpp]()

## Animation Direction

The `doc::AniDir` enum defines how frames within a tag are played during animation:

| Direction | Value | Behavior |
|-----------|-------|----------|
| `FORWARD` | 0 | Plays frames from start to end |
| `REVERSE` | 1 | Plays frames from end to start |
| `PING_PONG` | 2 | Plays forward, then backward, creating a seamless loop |
| `PING_PONG_REVERSE` | 3 | Plays backward, then forward |

### Animation Direction Flow

```mermaid
graph TB
    Forward["FORWARD<br/>0→1→2→3→0→1→..."]
    Reverse["REVERSE<br/>3→2→1→0→3→2→..."]
    PingPong["PING_PONG<br/>0→1→2→3→2→1→0→1→..."]
    PingPongRev["PING_PONG_REVERSE<br/>3→2→1→0→1→2→3→2→..."]
    
    Tag["doc::Tag"]
    Tag -->|"aniDir = FORWARD"| Forward
    Tag -->|"aniDir = REVERSE"| Reverse
    Tag -->|"aniDir = PING_PONG"| PingPong
    Tag -->|"aniDir = PING_PONG_REVERSE"| PingPongRev
    
    Player["Animation Player"]
    Player -->|"reads"| Tag
    Player -->|"applies"| Direction["Frame Sequence"]
```

Sources: [src/doc/anidir.h](), [src/doc/tag.h](), [src/app/script/engine.cpp:272-277]()

### Loop Tags

The `app::get_loop_tag()` function returns a special tag that represents the entire sprite when no specific tag is active. This is used by animation playback systems to provide a default animation range. The `app::get_animation_tag()` function returns the tag that contains a given frame.

```mermaid
graph TB
    GetAnimTag["get_animation_tag(sprite, frame)"]
    GetLoopTag["get_loop_tag(sprite)"]
    
    GetAnimTag -->|"searches tags"| Tags["sprite->tags()"]
    GetAnimTag -->|"returns tag containing frame"| FoundTag["doc::Tag*"]
    GetAnimTag -->|"or nullptr"| NoTag["nullptr"]
    
    GetLoopTag -->|"creates virtual tag"| LoopTag["Tag covering all frames"]
    LoopTag -->|"from"| FirstFrame["0"]
    LoopTag -->|"to"| LastFrame["sprite->lastFrame()"]
```

Sources: [src/app/loop_tag.h](), [src/app/loop_tag.cpp](), [src/app/ui/timeline/timeline.cpp:597-616]()

## Frame Sequences and Iteration

The `doc::SelectedFrames` class provides iteration over selected frame ranges, supporting operations on non-contiguous frame selections. This is particularly useful for Timeline operations and batch processing.

### SelectedFrames Structure

```mermaid
graph TB
    SelectedFrames["doc::SelectedFrames"]
    Ranges["std::vector<Range>"]
    
    SelectedFrames -->|"contains"| Ranges
    
    Range1["Range: 0-5"]
    Range2["Range: 10-15"]
    Range3["Range: 20-25"]
    
    Ranges -->|"element 0"| Range1
    Ranges -->|"element 1"| Range2
    Ranges -->|"element 2"| Range3
    
    Insert["insert(frame)"]
    Clear["clear()"]
    Contains["contains(frame)"]
    
    Insert -->|"adds to"| Ranges
    Clear -->|"empties"| Ranges
    Contains -->|"searches"| Ranges
    
    Iterator["SelectedFrames::iterator"]
    Iterator -->|"iterates over"| AllFrames["All selected frames"]
```

Sources: [src/doc/selected_frames.h](), [src/doc/selected_frames.cpp]()

### Iteration Patterns

Frame iteration is commonly performed using `doc::SelectedFrames` for complex selections or simple loops for contiguous ranges:

```
// Iterate over tag frames
for (frame_t f = tag->fromFrame(); f <= tag->toFrame(); ++f) {
  // Process frame f
}

// Iterate over selected frames
for (frame_t f : selectedFrames) {
  // Process frame f
}
```

Sources: [src/doc/selected_frames.h](), [src/app/ui/timeline/timeline.cpp]()

## Virtual vs Real Frames

The Timeline UI uses a concept of "virtual frames" and "real frames" to support displaying tags in a non-linear arrangement. The `view::TimelineAdapter` class handles the conversion between these two representations.

### Frame Conversion Architecture

```mermaid
graph TB
    RealFrames["Real Frames<br/>(doc::frame_t)<br/>Physical sprite frames"]
    VirtualFrames["Virtual Frames<br/>(view::col_t)<br/>Timeline display columns"]
    
    Adapter["view::TimelineAdapter"]
    
    RealFrames -->|"toColFrame()"| Adapter
    Adapter -->|"returns col_t"| VirtualFrames
    
    VirtualFrames -->|"toRealFrame()"| Adapter
    Adapter -->|"returns frame_t"| RealFrames
    
    Sprite["doc::Sprite"]
    Timeline["Timeline UI"]
    
    Sprite -->|"stores"| RealFrames
    Timeline -->|"displays"| VirtualFrames
    
    Range["view::Range"]
    VirtualRange["Uses virtual frames"]
    RealRange["Uses real frames"]
    
    Range -->|"can be"| VirtualRange
    Range -->|"can be"| RealRange
    
    ToVirtual["to_virtual_range()"]
    ToReal["to_real_range()"]
    
    RealRange -->|"converts via"| ToVirtual
    ToVirtual -->|"returns"| VirtualRange
    
    VirtualRange -->|"converts via"| ToReal
    ToReal -->|"returns"| RealRange
```

Sources: [src/view/timeline_adapter.h](), [src/view/timeline_adapter.cpp](), [src/app/ui/timeline/timeline.h:80-85](), [src/app/ui/timeline/timeline.cpp:516-522]()

### Real and Virtual Ranges

The `view::Range` class represents a selection that can be expressed in either virtual or real frames. The Timeline maintains ranges in virtual coordinates but converts them to real coordinates when performing document operations:

- `Timeline::virtualRange()` - Returns the current range in virtual frames
- `Timeline::realRange()` - Converts and returns the range in real sprite frames
- `to_virtual_range(adapter, range)` - Converts real to virtual
- `to_real_range(adapter, range)` - Converts virtual to real

Sources: [src/view/range.h](), [src/app/ui/timeline/timeline.h:125-136](), [src/app/ui/timeline/timeline.cpp:516-522]()

## Scripting API

The Lua scripting API exposes frame and tag functionality through several classes:

### Frame Operations in Scripts

```mermaid
graph TB
    SpriteAPI["Sprite (Lua)"]
    
    NewFrame["sprite:newFrame(n)"]
    DeleteFrame["sprite:deleteFrame(n)"]
    NewEmptyFrame["sprite:newEmptyFrame(n)"]
    
    SpriteAPI -->|"methods"| NewFrame
    SpriteAPI -->|"methods"| DeleteFrame
    SpriteAPI -->|"methods"| NewEmptyFrame
    
    NewFrame -->|"copies frame"| DocAPI["doc::DocApi"]
    DeleteFrame -->|"removes frame"| DocAPI
    NewEmptyFrame -->|"creates empty"| DocAPI
    
    DocAPI -->|"creates"| AddFrameCmd["cmd::AddFrame"]
    DocAPI -->|"creates"| RemoveFrameCmd["cmd::RemoveFrame"]
    
    AddFrameCmd -->|"modifies"| SpriteFrames["Sprite frames"]
    RemoveFrameCmd -->|"modifies"| SpriteFrames
    
    Properties["Sprite Properties"]
    Properties -->|"frames (table)"| FramesTable["Access all frames"]
    Properties -->|"frames[n] (Frame)"| FrameAccess["Individual frame"]
```

Sources: [src/app/script/sprite_class.cpp:398-453](), [src/app/script/engine.h]()

### Tag Operations in Scripts

```mermaid
graph TB
    SpriteAPI["Sprite (Lua)"]
    TagAPI["Tag (Lua)"]
    
    NewTag["sprite:newTag(from, to)"]
    DeleteTag["sprite:deleteTag(tag)"]
    
    SpriteAPI -->|"methods"| NewTag
    SpriteAPI -->|"methods"| DeleteTag
    
    NewTag -->|"creates"| AddTagCmd["cmd::AddTag"]
    DeleteTag -->|"creates"| RemoveTagCmd["cmd::RemoveTag"]
    
    TagProperties["Tag Properties"]
    TagAPI -->|"has"| TagProperties
    
    TagProperties -->|".fromFrame"| FromProp["tag start frame"]
    TagProperties -->|".toFrame"| ToProp["tag end frame"]
    TagProperties -->|".aniDir"| AniDirProp["animation direction"]
    TagProperties -->|".color"| ColorProp["tag color"]
    TagProperties -->|".name"| NameProp["tag name"]
    TagProperties -->|".sprite"| SpriteProp["owner sprite"]
    
    SetRange["cmd::SetTagRange"]
    SetRange -->|"updates"| FromProp
    SetRange -->|"updates"| ToProp
```

Sources: [src/app/script/sprite_class.cpp:534-569](), [src/app/script/tag_class.cpp](), [src/app/script/engine.cpp:272-277]()

## Integration with Document Commands

Frame and tag operations in the UI are implemented as commands that operate on the document model:

| Command | Purpose | Key Classes |
|---------|---------|-------------|
| `NewFrame` | Adds a new frame | `cmd::AddFrame` |
| `RemoveFrame` | Deletes a frame | `cmd::RemoveFrame` |
| `FrameProperties` | Modifies frame duration | `cmd::SetFrameDuration` |
| `NewTag` | Creates a tag | `cmd::AddTag` |
| `RemoveTag` | Deletes a tag | `cmd::RemoveTag` |
| `FrameTagProperties` | Modifies tag properties | `cmd::SetTagName`, `cmd::SetTagAniDir`, etc. |

All commands ensure proper undo/redo support through the `doc::Tx` transaction system.

Sources: [src/app/commands/](), [src/app/cmd/](), [src/app/script/sprite_class.cpp]()

---

# Page: Palettes and Color Management

# Palettes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/file/psd_format.cpp
- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h
- src/ui/graphics.cpp
- src/ui/graphics.h

</details>



This document describes the palette system in Aseprite, which is core to managing indexed colors and an essential part of the document model. For information about palette UI functionality, see [Color Selection](#2.6).

## Overview of Palettes in Aseprite

Palettes in Aseprite are collections of colors that can contain up to thousands of entries (though traditionally limited to 256 colors in indexed mode). Each sprite can have multiple palettes, typically one per frame, though most sprites use a single palette across all frames. Palettes are essential for indexed color mode, where each pixel stores an index into the palette rather than full RGB values.

```mermaid
graph TD
    subgraph "Document Model"
        Doc["Document"]
        Sprite["Sprite"]
        Pal["Palette"]
        Layer["Layer"]
        Cel["Cel"]
        Img["Image"]
    end
    
    Doc --> Sprite
    Sprite --> Pal
    Sprite --> Layer
    Layer --> Cel
    Cel --> Img
    
    subgraph "For Indexed Images"
        Img -. "references colors\nvia indices" .-> Pal
    end
```

Sources: [src/doc/CMakeLists.txt:58](), [src/doc/palette.cpp](), [src/app/file/ase_format.cpp:426-444]()

## Palette Data Structure

The heart of the palette system is the `doc::Palette` class, which maintains a collection of colors and their properties. Each palette can be associated with a specific frame and has a transparent color index used in indexed mode.

```mermaid
classDiagram
    class Palette {
        +Palette(int size)
        +frame_t frame()
        +int size()
        +color_t getEntry(int index)
        +void setEntry(int index, color_t color)
        +void resize(int size)
        +void addEntry(color_t color)
        +void removeEntry(int index)
        +int countDiff(const Palette* other)
        +void makeBlack()
        -std::vector~color_t~ m_colors
        -frame_t m_frame
        -std::string m_filename
        -UserData m_userData
    }
```

Sources: [src/doc/palette.cpp](), [src/doc/CMakeLists.txt:58]()

## Color Operations

Palettes support several operations including:

- Adding/removing colors
- Modifying existing colors
- Sorting colors by various attributes (hue, saturation, brightness, etc.)
- Creating color gradients
- Remapping colors when a palette changes
- Importing/exporting to various formats

```mermaid
graph TD
    subgraph "Palette Operations"
        Create["Create Palette"]
        Modify["Modify Colors"]
        Sort["Sort Colors"]
        Remap["Remap Images"]
    end
    
    Create --> Modify
    Modify --> Sort
    Modify --> Remap
    
    subgraph "Sort Options"
        SortHue["Sort by Hue"]
        SortSat["Sort by Saturation"]
        SortBri["Sort by Brightness"]
        SortLum["Sort by Luminance"]
    end
    
    Sort --> SortHue
    Sort --> SortSat
    Sort --> SortBri
    Sort --> SortLum
```

Sources: [src/doc/sort_palette.cpp](), [src/app/ui/color_bar.cpp:783-787]()

## Palette Integration with Images

For indexed color images, each pixel stores an index (typically 8-bit, allowing up to 256 colors) that references a position in the palette. When the image is displayed, the indexed value is translated to its corresponding RGB color from the palette.

```mermaid
graph LR
    subgraph "Indexed Image"
        Pixel1["Pixel (value: 3)"]
        Pixel2["Pixel (value: 5)"]
    end
    
    subgraph "Palette"
        Entry3["Entry 3: RGB(255,0,0)"]
        Entry5["Entry 5: RGB(0,255,0)"]
    end
    
    Pixel1 --> Entry3
    Pixel2 --> Entry5
    
    subgraph "Display"
        RedPixel["Red Pixel"]
        GreenPixel["Green Pixel"]
    end
    
    Entry3 --> RedPixel
    Entry5 --> GreenPixel
```

Sources: [src/app/color_utils.cpp](), [src/doc/image.cpp]()

## Palette in File Format

The ASE file format has dedicated chunks for storing palette data. There are multiple palette chunk types for backward compatibility:

1. New palette chunk (0x2019) - Supports alpha and >256 colors
2. Old palette chunk (0x0004) - For backward compatibility
3. Old palette chunk (0x0011) - Even older format

```mermaid
graph TD
    subgraph "ASE File Structure"
        Header["File Header"]
        Frame["Frame"]
        PaletteChunk["Palette Chunk (0x2019)"]
    end
    
    Header --> Frame
    Frame --> PaletteChunk
    
    subgraph "Palette Chunk Structure"
        Size["Palette Size"]
        FirstIndex["First Index to Change"]
        LastIndex["Last Index to Change"]
        Entries["Palette Entries"]
    end
    
    PaletteChunk --> Size
    PaletteChunk --> FirstIndex
    PaletteChunk --> LastIndex
    PaletteChunk --> Entries
    
    subgraph "Entry Structure"
        Flags["Entry Flags"]
        R["Red (0-255)"]
        G["Green (0-255)"]
        B["Blue (0-255)"]
        A["Alpha (0-255)"]
        Name["Color Name (optional)"]
    end
    
    Entries --> Flags
    Entries --> R
    Entries --> G
    Entries --> B
    Entries --> A
    Flags -- "if has name" --> Name
```

Sources: [src/docs/ase-file-specs.md:346-360](), [src/app/file/ase_format.cpp:767-789](), [src/dio/aseprite_decoder.cpp:514-544]()

## Palette UI Components

The Aseprite UI provides several components for interacting with palettes:

```mermaid
classDiagram
    class ColorBar {
        -PaletteView m_paletteView
        -ButtonSet m_editPal
        -ButtonSet m_buttons
        -ColorButton m_fgColor
        -ColorButton m_bgColor
        +getFgColor() Color
        +getBgColor() Color
        +setPalette(Palette*, text) void
    }
    
    class PaletteView {
        -Palette* m_palette
        -PalettePicks m_selectedEntries
        -int m_currentEntry
        -State m_state
        +selectColor(index) void
        +getSelectedEntry() int
    }
    
    class AbstractPaletteViewAdapter {
        +size() int
        +drawEntry(...) void
        +paletteChange(...) void
    }
    
    ColorBar *-- PaletteView
    PaletteView *-- AbstractPaletteViewAdapter
```

The `ColorBar` contains the `PaletteView` which displays palette entries and handles user interactions such as:
- Selecting colors for foreground/background
- Modifying palette entries
- Rearranging entries via drag and drop
- Importing/exporting palette data

Sources: [src/app/ui/color_bar.cpp:105-179](), [src/app/ui/palette_view.cpp:346-395]()

## Palette Remapping

When a palette is modified, images using that palette may need to be remapped to preserve their appearance. Aseprite includes utilities for generating remap tables and applying them to images:

```mermaid
graph TD
    subgraph "Palette Change"
        Original["Original Palette"]
        Modified["Modified Palette"]
        RemapTable["Remap Table"]
    end
    
    Original --> RemapTable
    Modified --> RemapTable
    
    subgraph "Image Remapping"
        SourceImg["Source Image"]
        RemapOp["Remap Operation"]
        DestImg["Destination Image"]
    end
    
    RemapTable --> RemapOp
    SourceImg --> RemapOp
    RemapOp --> DestImg
```

The `Remap` class generates mappings from old color indices to new ones, and functions like `remap_image()` apply these mappings to image data.

Sources: [src/app/ui/color_bar.cpp:829-915](), [src/doc/remap.cpp]()

## User Data in Palettes

Palettes can also contain user data, which allows storing additional metadata like:
- Color names
- Color categories
- Custom color properties

This user data is stored in the file format and can be accessed programmatically.

Sources: [src/doc/user_data.h:50-213](), [src/doc/user_data_io.cpp]()

## Integration with Tilemap System

The palette system also integrates with Aseprite's tilemap system, allowing for palette-based tile rendering and management. The `ColorBar` includes controls for both palette management and tile selection.

Sources: [src/app/ui/color_bar.cpp:540-602](), [src/app/ui/palette_view.cpp:188-342]()

## Conclusion

The palette system in Aseprite is a fundamental part of its document model, particularly for indexed color images. It provides comprehensive color management capabilities while maintaining compatibility with traditional pixel art workflows. The system is designed to be flexible, supporting both traditional 256-color indexed palettes and larger palettes with alpha channel support.

---

# Page: Tilemap Support

# Tilemap Support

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
- src/app/ui/color_bar.cpp
- src/app/ui/color_bar.h
- src/app/ui/color_button.cpp
- src/app/ui/color_button.h
- src/app/ui/color_popup.cpp
- src/app/ui/color_popup.h
- src/app/ui/palette_view.cpp
- src/app/ui/palette_view.h
- src/app/ui/status_bar.cpp
- src/app/ui/status_bar.h
- src/app/ui/timeline/timeline.cpp
- src/app/ui/timeline/timeline.h
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



## Purpose and Scope

This document describes Aseprite's tilemap functionality, which allows users to create sprite-based levels or scenes by reusing tiles from a tileset. This feature is particularly useful for game development, pixel art maps, and reducing file sizes by reusing image components. For information about general sprite structure, see [Sprite Structure](#3.1), and for layer management, see [Layers and Frames](#3.2).

## Core Concepts

In Aseprite's tilemap system, there are several key components:

### Tilemaps and Tilesets

```mermaid
classDiagram
    class Sprite {
        +tilesets(): Tilesets*
    }
    
    class Tilesets {
        +get(tileset_index): Tileset*
        +add(Tileset*)
        +size(): int
    }
    
    class Tileset {
        +grid: Grid
        +size(): int
        +get(tile_index): Image*
        +findTileIndex(Image*, tile_index&): bool
    }
    
    class Layer {
        <<abstract>>
    }
    
    class LayerImage {
        <<extends Layer>>
    }
    
    class LayerTilemap {
        <<extends LayerImage>>
        +tilesetIndex(): tileset_index
        +tileset(): Tileset*
    }
    
    class Image {
    }
    
    class Grid {
        +tileSize: Size
    }
    
    Sprite "1" --> "1" Tilesets: owns
    Tilesets "1" --> "0..*" Tileset: contains
    Sprite "1" --> "1..*" Layer: has
    Layer <|-- LayerImage
    LayerImage <|-- LayerTilemap
    LayerTilemap --> Tileset: references
    Tileset "1" --> "0..*" Image: contains tiles
    Tileset "1" --> "1" Grid: has
```

Sources: [doc/tileset.h](), [doc/layer_tilemap.h](), [doc/sprite.h]()

- **Tile**: A small rectangular image that can be reused multiple times
- **Tileset**: A collection of tile images with consistent dimensions
- **Tilemap Layer**: A special layer type that contains a grid of references to tiles from a tileset
- **Empty Tile**: Every tileset has a special empty tile (index 0) which represents transparent/no tile

## Tilemap User Interface

Aseprite integrates tilemaps into its user interface through several components:

```mermaid
classDiagram
    class ColorBar {
        -TilemapMode m_tilemapMode
        -TilesetMode m_tilesetMode
        -TileButton m_fgTile
        -TileButton m_bgTile
        -PaletteView m_tilesView
        +setTilemapMode(TilemapMode)
        +setTilesetMode(TilesetMode)
        +tilemapMode(): TilemapMode
        +tilesetMode(): TilesetMode
    }
    
    class TilemapMode {
        <<enumeration>>
        Pixels
        Tiles
    }
    
    class TilesetMode {
        <<enumeration>>
        Manual
        Auto
        Stack
    }
    
    class PaletteView {
        +selectColor(int)
        +selectRange(int, int)
        +isTiles(): bool
    }
    
    class TilesetViewAdapter {
        +tileset(): Tileset*
        +size(): int
    }
    
    class TileButton {
        +setTile(tile_t)
        +getTile(): tile_index
    }
    
    ColorBar "1" --> "1" TilemapMode: uses
    ColorBar "1" --> "1" TilesetMode: uses
    ColorBar "1" --> "2" TileButton: has fg/bg
    ColorBar "1" --> "1" PaletteView: has tiles view
    PaletteView "1" --> "1" TilesetViewAdapter: uses when showing tiles
```

Sources: [src/app/ui/color_bar.h:95-103](), [src/app/ui/color_bar.cpp:142-224](), [src/app/ui/palette_view.h:43-92]()

### Tilemap Button

When a tilemap layer is active, the color bar displays a button to toggle between two modes:

1. **Pixels Mode (TilemapMode::Pixels)**: Edit the individual pixels of tiles directly
2. **Tiles Mode (TilemapMode::Tiles)**: Place tiles from the tileset onto the tilemap grid

The toggle button uses different styles to indicate the current mode:
- In Pixels mode, shows the standard pixel editing icon
- In Tiles mode, shows the tiles icon with a highlighted background

### Tileset Mode Buttons

Next to the tilemap toggle are buttons for the three tileset modes:

1. **Manual Mode (TilesetMode::Manual)**: Users manually create and manage tiles
2. **Auto Mode (TilesetMode::Auto)**: Aseprite automatically creates new tiles when you draw unique patterns
3. **Stack Mode (TilesetMode::Stack)**: Similar to auto mode but organizes related tiles together

Sources: [src/app/ui/color_bar.cpp:804-807](), [src/app/ui/color_bar.cpp:817-821](), [app/tileset_mode.h]()

### Tiles View

The tiles view reuses the `PaletteView` component but adapts it to display tiles instead of colors through the `TilesetViewAdapter`. This view shows all tiles from the active tileset and allows selection of tiles for placement.

Sources: [src/app/ui/palette_view.cpp:188-346](), [src/app/ui/color_bar.cpp:150-151]()

### Foreground/Background Tile

Similar to foreground/background colors, Aseprite maintains foreground and background tiles for placement. These are displayed in the color bar's helpers section when in Tiles mode.

Sources: [src/app/ui/color_bar.cpp:273-276](), [src/app/ui/color_bar.cpp:424-447](), [src/app/ui/tile_button.h]()

## Tile Data Structure

Each tile in a tilemap is stored as a 32-bit value with the following structure:

```mermaid
flowchart TB
    subgraph "Tile Value (32-bit)"
        tileId["Tile ID (29 bits)"]
        flipX["Flip X (1 bit)"]
        flipY["Flip Y (1 bit)"]
        flipD["Diagonal Flip (1 bit)"]
    end
    
    subgraph "Tileset"
        tile0["Tile #0 (Empty)"]
        tile1["Tile #1"]
        tile2["Tile #2"]
        tileN["Tile #N"]
    end
    
    tileId -- "References" --> tile2
    
    subgraph "Transformations"
        normal["Normal"]
        hFlip["Horizontal Flip"]
        vFlip["Vertical Flip"]
        dFlip["Diagonal Flip (swap X/Y)"]
    end
    
    flipX -- "Controls" --> hFlip
    flipY -- "Controls" --> vFlip
    flipD -- "Controls" --> dFlip
```

Sources: [docs/ase-file-specs.md:239-246](), [doc/tile.h]()

The tile value uses bitmasks to separate the tile ID from transformation flags:
- The lower 29 bits typically store the tile index
- Upper bits store flags for horizontal, vertical, and diagonal flipping

## File Format

Tilemap data is stored in the .ase/.aseprite file format using specialized chunks:

```mermaid
flowchart TD
    subgraph "ASE/ASEPRITE File"
        header["Header"]
        frame1["Frame 1"]
    end
    
    subgraph "Chunks in Frame 1"
        tilesetChunk["Tileset Chunk (0x2022)"]
        layerChunk["Layer Chunk (0x2004)"]
        celChunk["Cel Chunk (0x2005)"]
    end
    
    frame1 --> tilesetChunk
    frame1 --> layerChunk
    frame1 --> celChunk
    
    subgraph "Tileset Chunk Content"
        tilesetId["Tileset ID"]
        gridWidth["Grid Width (Tile Width)"]
        gridHeight["Grid Height (Tile Height)"]
        tileCount["Number of Tiles"]
        compression["Compression Method"]
        tileImages["Compressed Tile Images"]
    end
    
    subgraph "Layer Chunk Content (Type=2)"
        layerFlags["Layer Flags"]
        layerType["Layer Type = 2 (Tilemap)"]
        tilesetIndex["Tileset Index"]
    end
    
    subgraph "Cel Chunk Content (Type=3)"
        celPosition["X, Y Position"]
        celWidth["Width (in tiles)"]
        celHeight["Height (in tiles)"]
        bitsPerTile["Bits Per Tile (32)"]
        tileBitmasks["Tile ID/Flip Bitmasks"]
        compressedData["ZLIB Compressed Tile Data"]
    end
    
    tilesetChunk --> tilesetId
    tilesetChunk --> gridWidth
    tilesetChunk --> gridHeight
    tilesetChunk --> tileCount
    tilesetChunk --> compression
    tilesetChunk --> tileImages
    
    layerChunk --> layerFlags
    layerChunk --> layerType
    layerChunk --> tilesetIndex
    
    celChunk --> celPosition
    celChunk --> celWidth
    celChunk --> celHeight
    celChunk --> bitsPerTile
    celChunk --> tileBitmasks
    celChunk --> compressedData
```

Sources: [docs/ase-file-specs.md:230-235](), [docs/ase-file-specs.md:166-178](), [docs/ase-file-specs.md:227-248]()

## Tilemap Workflow

```mermaid
flowchart LR
    createTilemap["Create Tilemap Layer"]
    selectMode["Select Tilemap Mode"]
    createTiles["Create/Import Tiles"]
    selectTile["Select Tile from Tileset"]
    placeTile["Place Tile on Map"]
    editTile["Edit Tile Pixels"]
    
    createTilemap --> selectMode
    selectMode -- "Manual Mode" --> createTiles
    selectMode -- "Auto/Stack Mode" --> placeTile
    createTiles --> selectTile
    selectTile --> placeTile
    placeTile -- "Switch to Pixels Mode" --> editTile
    editTile -- "Switch to Tiles Mode" --> placeTile
```

Sources: [src/app/ui/color_bar.cpp:540-556](), [src/app/ui/color_bar.cpp:804-807]()

### Creating a Tilemap Layer

To work with tilemaps in Aseprite:

1. Create a new tilemap layer (Layer menu → New → New Tilemap Layer)
2. Choose a grid size for the tileset (the dimensions of each tile)
3. Switch between Pixels mode and Tiles mode using the toggle in the color bar

### Editing Tiles

- In Pixels mode, edits to a tile will affect all instances of that tile in the tilemap
- In Tiles mode, you place tiles onto the grid using the standard drawing tools

### Tileset Management

Depending on the selected Tileset Mode:

- **Manual**: You explicitly create and manage all tiles in the tileset
- **Auto**: Aseprite automatically creates new tiles when you draw unique patterns
- **Stack**: Similar to Auto but organizes related tiles together

### Tile Selection and Placement

- Left-click a tile in the tiles view to select it as the foreground tile
- Right-click a tile to select it as the background tile
- Use drawing tools to place the selected tile on the tilemap

## Implementation Details

### Remapping Tiles

When a tileset is modified (tiles added/removed), existing tilemaps that use the tileset need to be updated. This is handled by the `onRemapTilesButtonClick` function in ColorBar, which creates a remapping between the old and new tilesets.

The remap process:
1. Compares the old tileset with the current tileset
2. Creates a `Remap` object mapping old tile indices to new ones
3. Checks if the remap can be done without modifying tilemaps (invertible remap)
4. If not invertible, creates new tilemap images with remapped tiles

Sources: [src/app/ui/color_bar.cpp:931-998]()

### Custom Tile Management

Aseprite supports custom tile management plugins through the `Sprite::tileManagementPlugin()` system, which can modify how tiles are created and organized. When a custom tile management plugin is active:
- Only Manual tileset mode is available
- Tilemap mode is automatically set to Pixels mode
- Auto and Stack modes are disabled

Sources: [src/app/ui/color_bar.cpp:546-550](), [src/app/ui/color_bar.cpp:618-623](), [src/app/ui/color_bar.cpp:678-682]()

### Tilemap Rendering

Tilemaps are rendered by converting tile indices to actual pixels for display. Each tile can have transformations applied (flip X, flip Y, diagonal flip) before rendering. The `TilemapTraits` class provides specialized pixel access for tilemap data.

Sources: [doc/image_traits.h](), [render/render.cpp]()

## Scripting API

Aseprite provides a comprehensive Lua scripting API for working with tilesets and tilemaps:

### Tileset Creation and Management

Diagram: Tileset Script API Flow

```mermaid
flowchart TB
    subgraph "Lua Script"
        spriteNew["sprite = app.activeSprite"]
        newTileset["tileset = sprite:newTileset()"]
        newTile["tileIndex = tileset:tile(index)"]
        getTile["image = tileset:getTile(index)"]
    end
    
    subgraph "Script Engine"
        spriteClass["Sprite_newTileset()"]
        tilesetClass["Tileset_tile()"]
        getTileFunc["Tileset_getTile()"]
    end
    
    subgraph "Core Classes"
        docSprite["doc::Sprite"]
        docTilesets["doc::Tilesets"]
        docTileset["doc::Tileset"]
        docImage["doc::Image"]
        cmdAddTileset["cmd::AddTileset"]
        cmdAddTile["cmd::AddTile"]
    end
    
    spriteNew --> spriteClass
    newTileset --> spriteClass
    newTile --> tilesetClass
    getTile --> getTileFunc
    
    spriteClass --> cmdAddTileset
    tilesetClass --> cmdAddTile
    getTileFunc --> docImage
    
    cmdAddTileset --> docTilesets
    cmdAddTile --> docTileset
    docTilesets --> docTileset
    docTileset --> docImage
```

Sources: [src/app/script/sprite_class.cpp:588-649](), [src/app/script/sprite_class.cpp:651-675](), [src/app/script/tileset_class.cpp]()

### Sprite Tileset Operations

```lua
-- Create a new tileset with grid dimensions
local tileset = sprite:newTileset(grid)

-- Create a new tileset with explicit size
local tileset = sprite:newTileset(grid, numTiles)

-- Delete a tileset
sprite:deleteTileset(tileset)
sprite:deleteTileset(tilesetIndex)

-- Access tilesets
local tilesets = sprite.tilesets
local count = #sprite.tilesets
```

Sources: [src/app/script/sprite_class.cpp:588-649](), [src/app/script/sprite_class.cpp:651-675]()

### Layer Tilemap Properties

When working with tilemap layers in scripts:

```lua
-- Check if layer is a tilemap
if layer.isTilemap then
    -- Get the tileset used by this layer
    local tileset = layer.tileset
    
    -- Get tileset index
    local tilesetIndex = layer.tilesetIndex
end
```

Sources: [src/app/script/layer_class.cpp]()

### TilemapMode and TilesetMode Enums

The script engine exposes the tilemap modes as enums:

```lua
-- TilemapMode enum values
TilemapMode.PIXELS  -- Edit pixel data of tiles
TilemapMode.TILES   -- Place tiles on the map

-- TilesetMode enum values
TilesetMode.MANUAL  -- Manually manage tiles
TilesetMode.AUTO    -- Automatically create unique tiles
TilesetMode.STACK   -- Stack mode for organizing tiles
```

Sources: [src/app/script/engine.cpp:321-332]()

### Site Tilemap Properties

The active site in scripts can have tilemap-specific properties:

```lua
local site = app.site
local tilemapMode = site.tilemapMode
local tilesetMode = site.tilesetMode
```

Sources: [src/app/script/site_class.cpp]()

## Technical Reference

### Key Classes

| Class | Purpose |
|-------|---------|
| `doc::Tileset` | Manages a collection of tile images with consistent dimensions |
| `doc::LayerTilemap` | Special layer type that contains a tilemap referencing a tileset |
| `doc::TilemapTraits` | Provides specialized pixel access for tilemap data |
| `TilesetViewAdapter` | Adapts the PaletteView to display tiles instead of colors |
| `TileButton` | UI control for displaying and selecting the current tile |

### Key Enums

| Enum | Values | Purpose |
|------|--------|---------|
| `TilemapMode` | `Pixels`, `Tiles` | Controls whether editing individual pixels or placing tiles |
| `TilesetMode` | `Manual`, `Auto`, `Stack` | Controls how tiles are created and organized |

### Key Functions

| Function | Purpose |
|----------|---------|
| `ColorBar::setTilemapMode()` | Switches between Pixels and Tiles modes |
| `ColorBar::setTilesetMode()` | Changes how tiles are created and organized |
| `ColorBar::updateFromTilemapMode()` | Updates UI based on current tilemap mode |
| `ColorBar::onRemapTilesButtonClick()` | Handles remapping tilemaps when tilesets change |

Sources: [src/app/ui/color_bar.cpp:538-555](), [src/app/ui/color_bar.cpp:615-633](), [src/app/ui/color_bar.cpp:558-604](), [src/app/ui/color_bar.cpp:918-996]()

---

# Page: Drawing and Tool System

# Drawing and Tool System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/crash/write_document.h
- src/app/tools/controller.h
- src/app/tools/controllers.h
- src/app/tools/intertwine.cpp
- src/app/tools/intertwine.h
- src/app/tools/intertwiners.h
- src/app/tools/tool_loop.h
- src/app/tools/tool_loop_manager.cpp
- src/app/tools/tool_loop_manager.h
- src/app/ui/editor/delayed_mouse_move.cpp
- src/app/ui/editor/delayed_mouse_move.h
- src/app/ui/editor/drawing_state.cpp
- src/app/ui/editor/drawing_state.h
- src/app/ui/editor/tool_loop_impl.cpp
- src/app/ui/editor/tool_loop_impl.h
- src/doc/algo.cpp
- src/doc/algo.h
- src/doc/image_io.cpp
- src/doc/image_io.h

</details>



The Drawing and Tool System in Aseprite provides the core functionality for painting, drawing shapes, and modifying pixels. It implements a modular architecture where tools are composed of pluggable components (Controller, Intertwine, PointShape, Ink) that work together through the ToolLoop interface to transform user input into pixel modifications.

This page provides an overview of the drawing system architecture. Detailed information about specific subsystems can be found in:
- [Tool Loop System (5.1)](#5.1) - ToolLoop interface and ToolLoopManager orchestration
- [Tool Components (5.2)](#5.2) - Controller, Intertwine, PointShape, and Ink components
- [Drawing Algorithms (5.3)](#5.3) - Low-level line, ellipse, and shape algorithms
- [Brush System (5.4)](#5.4) - Brush management and custom brushes
- [Pixel Movement and Transformation (5.5)](#5.5) - Selection transformation system
- [Selection and Clipboard (5.6)](#5.6) - Selection tools and clipboard operations

## Architecture Overview

The drawing system uses a strategy pattern where tools are decomposed into four main components: Controller (interprets input), Intertwine (connects points), PointShape (defines brush shape), and Ink (blends pixels). These components are orchestrated by `ToolLoopManager` through the `ToolLoop` interface.

**Tool Execution Flow: User Input to Pixel Modification**

```mermaid
graph TB
    UserInput["User Input<br/>(Mouse Movement)"]
    DrawingState["DrawingState"]
    ToolLoopManager["ToolLoopManager"]
    ToolLoop["ToolLoop<br/>(ToolLoopImpl)"]
    
    subgraph "Tool Components"
        Controller["Controller<br/>(e.g. FreehandController,<br/>TwoPointsController)"]
        Intertwine["Intertwine<br/>(e.g. IntertwineAsLines,<br/>IntertwineAsPixelPerfect)"]
        PointShape["PointShape<br/>(e.g. BrushPointShape,<br/>FloodFillPointShape)"]
        Ink["Ink<br/>(e.g. PaintInk,<br/>EraserInk)"]
    end
    
    ExpandCelCanvas["ExpandCelCanvas<br/>(getSrcImage,<br/>getDstImage)"]
    ImageModification["Image Pixel<br/>Modification"]
    
    UserInput -->|"pointer"| DrawingState
    DrawingState -->|"movement()"| ToolLoopManager
    ToolLoopManager -->|"uses"| ToolLoop
    
    ToolLoop -->|"getController()"| Controller
    Controller -->|"Stroke points"| ToolLoopManager
    ToolLoopManager -->|"getIntertwine()"| Intertwine
    Intertwine -->|"joinStroke()/<br/>fillStroke()"| PointShape
    PointShape -->|"transformPoint()"| Ink
    Ink -->|"inkHline()"| ExpandCelCanvas
    ExpandCelCanvas --> ImageModification
```

Sources: [src/app/ui/editor/drawing_state.cpp:62-78](), [src/app/tools/tool_loop_manager.cpp:43-83](), [src/app/ui/editor/tool_loop_impl.cpp:86-282]()

## Key Classes and Interfaces

### ToolLoop Interface

The `ToolLoop` interface ([src/app/tools/tool_loop.h:69-272]()) is the central abstraction that provides all information and operations needed during a tool operation. It gives access to:
- Document/Sprite/Layer/Frame being modified
- Source and destination images for the operation
- Tool components (Ink, Controller, Intertwine, PointShape)
- Tool settings (opacity, tolerance, colors, brush)
- Commit/rollback operations

**ToolLoop Implementation Classes**

| Class | Purpose | Location |
|-------|---------|----------|
| `ToolLoopImpl` | Main implementation for drawing operations | [src/app/ui/editor/tool_loop_impl.cpp:591-765]() |
| `SelectionToolLoopImpl` | Specialized for selection tools | [src/app/ui/editor/tool_loop_impl.cpp:770-857]() |
| `PreviewToolLoopImpl` | For UI preview operations | [src/app/ui/editor/tool_loop_impl.cpp:1035-1083]() |

### ToolLoopManager

`ToolLoopManager` ([src/app/tools/tool_loop_manager.h:45-106]()) orchestrates the tool execution lifecycle:

1. **prepareLoop()** - Initializes tool components
2. **pressButton()** - Handles mouse button press, starts stroke
3. **movement()** - Processes mouse movement, updates stroke
4. **releaseButton()** - Handles button release, finalizes stroke
5. **end()** - Commits or rolls back the operation

The manager maintains the `Stroke` (sequence of points) and delegates to tool components to process it.

Sources: [src/app/tools/tool_loop_manager.cpp:43-71](), [src/app/tools/tool_loop_manager.cpp:73-141]()

### Tool Components

Each tool is composed of four pluggable components that define its behavior:

**Component Responsibilities**

```mermaid
graph LR
    Stroke["User Stroke<br/>(sequence of points)"]
    
    Controller["Controller<br/>interprets input"]
    Intertwine["Intertwine<br/>connects points"]
    PointShape["PointShape<br/>applies brush shape"]
    Ink["Ink<br/>blends pixels"]
    
    Stroke -->|"raw points"| Controller
    Controller -->|"transformed stroke"| Intertwine
    Intertwine -->|"interpolated points"| PointShape
    PointShape -->|"affected pixels"| Ink
    Ink -->|"final colors"| Image["Modified Image"]
```

**Component Implementations by Type**

| Component | Examples | Purpose |
|-----------|----------|---------|
| **Controller** | `FreehandController`, `TwoPointsController`, `OnePointController` | Interprets mouse input into point sequences |
| **Intertwine** | `IntertwineAsLines`, `IntertwineAsPixelPerfect`, `IntertwineAsRectangles` | Connects stroke points into continuous paths |
| **PointShape** | `BrushPointShape`, `FloodFillPointShape`, `TilePointShape` | Defines affected pixel area at each point |
| **Ink** | `PaintInk`, `EraserInk`, `SelectionInk`, `ShadingInk` | Determines how pixels are modified |

Sources: [src/app/tools/controller.h:24-66](), [src/app/tools/intertwine.h:24-63](), [src/app/tools/point_shapes.h](), [src/app/tools/inks.h]()

## Tool Execution Lifecycle

When a user draws with a tool, the system follows a precise sequence of operations:

**Tool Operation Sequence**

```mermaid
sequenceDiagram
    participant User
    participant DrawingState
    participant ToolLoopManager
    participant Controller
    participant Intertwine
    participant PointShape
    participant Ink
    participant DstImage
    
    Note over User,DstImage: 1. Initialization
    User->>DrawingState: Mouse Down
    DrawingState->>ToolLoopManager: prepareLoop(pointer)
    ToolLoopManager->>Controller: prepareController()
    ToolLoopManager->>Intertwine: prepareIntertwine()
    ToolLoopManager->>PointShape: preparePointShape()
    ToolLoopManager->>Ink: prepareInk()
    
    Note over User,DstImage: 2. First Point
    DrawingState->>ToolLoopManager: pressButton(pointer)
    ToolLoopManager->>Controller: pressButton(stroke, pt)
    Controller->>ToolLoopManager: Add point to stroke
    ToolLoopManager->>ToolLoopManager: doLoopStep(false)
    
    Note over User,DstImage: 3. Mouse Movement
    User->>DrawingState: Mouse Move
    DrawingState->>ToolLoopManager: movement(pointer)
    ToolLoopManager->>Controller: movement(stroke, pt)
    Controller->>ToolLoopManager: Update stroke
    ToolLoopManager->>ToolLoopManager: doLoopStep(false)
    
    Note over ToolLoopManager,DstImage: Inside doLoopStep()
    ToolLoopManager->>Controller: getStrokeToInterwine()
    Controller->>ToolLoopManager: Return stroke subset
    ToolLoopManager->>Intertwine: joinStroke(stroke)
    Intertwine->>PointShape: transformPoint(pt)
    PointShape->>Ink: inkHline(x1, y, x2)
    Ink->>DstImage: Write pixels
    
    Note over User,DstImage: 4. Release
    User->>DrawingState: Mouse Up
    DrawingState->>ToolLoopManager: releaseButton(pointer)
    ToolLoopManager->>Controller: releaseButton(stroke, pt)
    ToolLoopManager->>ToolLoopManager: doLoopStep(true)
    DrawingState->>ToolLoopManager: end()
    ToolLoopManager->>DrawingState: commit or rollback
```

Sources: [src/app/ui/editor/drawing_state.cpp:81-123](), [src/app/tools/tool_loop_manager.cpp:73-141](), [src/app/tools/tool_loop_manager.cpp:212-295]()

### Step-by-Step Breakdown

1. **Preparation Phase** ([src/app/tools/tool_loop_manager.cpp:73-83]())
   - Tool loop manager prepares all components
   - Ink, Controller, Intertwine, and PointShape are initialized
   - Initial stroke is created

2. **Point Collection** ([src/app/tools/tool_loop_manager.cpp:94-141]())
   - Controller interprets each mouse event into `Stroke::Pt` points
   - Points include position, size, angle, pressure, and gradient values
   - Different controllers produce different point sequences (e.g., freehand vs. line)

3. **Point Interpolation** ([src/app/tools/intertwine.cpp:25-161]())
   - Intertwine connects stroke points into a continuous path
   - `IntertwineAsLines` uses line algorithms to fill gaps between points
   - `IntertwineAsPixelPerfect` removes corners for smoother strokes

4. **Shape Application** ([src/app/tools/point_shapes.h]())
   - PointShape determines which pixels are affected at each stroke point
   - `BrushPointShape` applies the brush pattern
   - `FloodFillPointShape` fills contiguous regions

5. **Pixel Blending** ([src/app/tools/inks.h]())
   - Ink determines final pixel colors using the selected blending mode
   - `PaintInk` applies colors with opacity
   - `EraserInk` removes pixels
   - Ink operates on horizontal spans (hlines) for efficiency

Sources: [src/app/tools/tool_loop_manager.cpp:73-295](), [src/app/tools/intertwine.cpp:1-161]()

## Drawing Context: ExpandCelCanvas

The `ExpandCelCanvas` class ([src/app/util/expand_cel_canvas.h]()) provides a temporary drawing surface for tools. It manages source and destination images, handles cel boundaries, and supports preview modes.

**ExpandCelCanvas Responsibilities**

```mermaid
graph TB
    ToolLoop["ToolLoop"]
    ExpandCelCanvas["ExpandCelCanvas"]
    
    subgraph "Managed Images"
        SrcCanvas["Source Canvas<br/>(read-only reference)"]
        DstCanvas["Destination Canvas<br/>(modified by tools)"]
        OriginalCel["Original Cel Image"]
    end
    
    subgraph "Operations"
        Validate["validateSrcImage()<br/>validateDstImage()"]
        Invalidate["invalidateDstImage()"]
        CopyValid["copyValidDstToSrcImage()"]
        Commit["commit()"]
        Rollback["rollback()"]
    end
    
    ToolLoop -->|"getSrcImage()"| ExpandCelCanvas
    ToolLoop -->|"getDstImage()"| ExpandCelCanvas
    ExpandCelCanvas --> SrcCanvas
    ExpandCelCanvas --> DstCanvas
    ExpandCelCanvas --> OriginalCel
    
    ExpandCelCanvas --> Validate
    ExpandCelCanvas --> Invalidate
    ExpandCelCanvas --> CopyValid
    ExpandCelCanvas --> Commit
    ExpandCelCanvas --> Rollback
```

Key operations:
- **validateSrcImage()** - Copies pixels from the original cel to the source canvas for a region
- **validateDstImage()** - Ensures destination canvas matches source for a region before drawing
- **invalidateDstImage()** - Marks destination region as needing refresh (for Last trace policy tools)
- **copyValidDstToSrcImage()** - Copies painted pixels to source (for Overlap trace policy)
- **commit()** - Applies destination changes to the original cel
- **rollback()** - Discards all changes

Sources: [src/app/util/expand_cel_canvas.h](), [src/app/ui/editor/tool_loop_impl.cpp:606-656]()

## Trace Policies

Trace policies determine how successive tool strokes accumulate:

| Trace Policy | Behavior | Used By |
|--------------|----------|---------|
| `TracePolicy::Accumulate` | Each stroke adds to previous strokes | Freehand tools (Pencil, Brush) |
| `TracePolicy::Last` | Only the last stroke is visible | Shape tools (Line, Rectangle, Ellipse) |
| `TracePolicy::Overlap` | Strokes blend with themselves | Jumble, Spray tools |

**Implementation in doLoopStep()**

```mermaid
graph TD
    Start["doLoopStep(lastStep)"]
    GetStroke["Get stroke from controller"]
    
    CheckPolicy{"Trace Policy?"}
    
    Last["TracePolicy::Last"]
    InvalidateDst["invalidateDstImage()<br/>(clear previous)"]
    
    Overlap["TracePolicy::Overlap"]
    
    Accumulate["TracePolicy::Accumulate"]
    
    ValidateDst["validateDstImage()<br/>(ensure clean canvas)"]
    ApplyStroke["Apply stroke via Intertwine"]
    
    CheckOverlap{"Is Overlap?"}
    CopyDstToSrc["copyValidDstToSrcImage()<br/>(accumulate for next stroke)"]
    
    UpdateDirty["updateDirtyArea()"]
    End["End"]
    
    Start --> GetStroke
    GetStroke --> CheckPolicy
    
    CheckPolicy -->|"Last"| Last
    CheckPolicy -->|"Overlap"| Overlap
    CheckPolicy -->|"Accumulate"| Accumulate
    
    Last --> InvalidateDst
    InvalidateDst --> ValidateDst
    
    Overlap --> ValidateDst
    Accumulate --> ValidateDst
    
    ValidateDst --> ApplyStroke
    ApplyStroke --> CheckOverlap
    
    CheckOverlap -->|"Yes"| CopyDstToSrc
    CheckOverlap -->|"No"| UpdateDirty
    CopyDstToSrc --> UpdateDirty
    UpdateDirty --> End
```

Sources: [src/app/tools/tool_loop_manager.cpp:212-295](), [src/app/tools/trace_policy.h]()

## Component Examples

### Controller Examples

Controllers convert raw mouse input into stroke points with different behaviors:

**FreehandController** ([src/app/tools/controllers.h:55-106]())
- Directly maps each mouse position to a stroke point
- Returns only the last two points to `ToolLoopManager` (since previous points are already painted)
- Used by: Pencil, Brush, Eraser tools

**TwoPointsController** ([src/app/tools/controllers.h:109-315]())
- Maintains two points: start and end
- Supports modifiers: Square Aspect (snap to angle), From Center, Rotate Shape
- Updates second point on mouse movement
- Used by: Line, Rectangle, Ellipse tools

**OnePointController** ([src/app/tools/controllers.h:369-399]())
- Single-point operation (no dragging)
- Does not snap to grid
- Used by: Magic Wand, Paint Bucket tools

Sources: [src/app/tools/controllers.h:55-399]()

### Intertwine Examples

Intertwiners connect stroke points into continuous paths:

**IntertwineAsLines** ([src/app/tools/intertwiners.h:83-166]())
- Connects points using line algorithms (`algo_line_perfect` or `algo_line_continuous`)
- Supports filled shapes via polygon fill
- Discards first point in freehand tools to avoid double-painting
- Used by: Pencil, Line, Polygon tools

**IntertwineAsPixelPerfect** ([src/app/tools/intertwiners.h:446-763]())
- Removes corner points to create smooth L-shaped strokes
- Maintains history of affected areas to restore when points are removed
- Special handling for line brushes to avoid gaps
- Used by: Pencil tool with Pixel Perfect mode

**IntertwineAsRectangles** ([src/app/tools/intertwiners.h:168-296]())
- Draws rectangle outlines or filled rectangles
- Supports rotation via `getShapeAngle()`
- Used by: Rectangle tool

Sources: [src/app/tools/intertwiners.h:83-763]()

### PointShape and Ink Interaction

**Brush Application Flow**

```mermaid
graph TB
    StrokePt["Stroke Point<br/>(x, y, size, angle, pressure)"]
    PointShape["PointShape::transformPoint()"]
    
    CheckSymmetry{"Has Symmetry?"}
    ApplySymmetry["Generate symmetric points"]
    
    GetBrush["Get brush pattern"]
    IteratePixels["Iterate over brush pixels"]
    
    InkHline["Ink::inkHline(x1, y, x2)"]
    BlendPixels["Blend pixels with opacity"]
    WriteDst["Write to destination image"]
    
    StrokePt --> PointShape
    PointShape --> CheckSymmetry
    
    CheckSymmetry -->|"Yes"| ApplySymmetry
    CheckSymmetry -->|"No"| GetBrush
    ApplySymmetry --> GetBrush
    
    GetBrush --> IteratePixels
    IteratePixels --> InkHline
    InkHline --> BlendPixels
    BlendPixels --> WriteDst
```

Sources: [src/app/tools/point_shapes.h](), [src/app/tools/intertwine.cpp:58-122]()

## Tool Configuration and Parameters

Tool behavior is configured through `ToolLoopParams` ([src/app/ui/editor/tool_loop_impl.h:31-52]()) and preferences:

**Tool Parameters**

| Parameter | Source | Purpose |
|-----------|--------|---------|
| `tool` | Active tool selection | Determines which tool to execute |
| `ink` | Tool's default or user-selected ink | Defines pixel blending mode |
| `controller` | Tool's default or modified by Shift+click | Interprets input (freehand vs. line, etc.) |
| `brush` | Active brush from ContextBar | Defines shape and size |
| `fg`/`bg` colors | ColorBar | Primary and secondary colors |
| `opacity` | Tool preferences | Transparency level (0-255) |
| `tolerance` | Tool preferences | Flood fill tolerance |
| `contiguous` | Tool preferences | Whether flood fill respects boundaries |
| `freehandAlgorithm` | Tool preferences | Default, Pixel Perfect, or Dots mode |

Sources: [src/app/ui/editor/tool_loop_impl.h:31-52](), [src/app/ui/editor/tool_loop_impl.cpp:72-81]()

## Dynamics and Stabilization

Modern stylus input provides pressure and velocity data that can modulate brush properties:

**Dynamic Modulation** ([src/app/tools/tool_loop_manager.cpp:390-464]())
- **Pressure**: Modulates size, angle, or gradient based on stylus pressure
- **Velocity**: Modulates properties based on mouse/stylus speed
- **Thresholds**: Min/max pressure and velocity thresholds filter sensor noise

**Mouse Stabilization** ([src/app/tools/tool_loop_manager.cpp:170-189]())
- Smooths jittery mouse input by averaging positions
- Configurable stabilizer factor (higher = more smoothing)
- Can be disabled for precise pixel control

Sources: [src/app/tools/tool_loop_manager.cpp:170-189](), [src/app/tools/tool_loop_manager.cpp:390-464](), [src/app/tools/dynamics.h]()

## Symmetry Support

Tools can paint symmetrically across axes:

**Symmetry Generation** ([src/app/tools/intertwine.cpp:64-82]())

```mermaid
graph LR
    MainStroke["Main Stroke<br/>(user input)"]
    Symmetry["Symmetry::generateStrokes()"]
    
    subgraph "Generated Strokes"
        S1["Original Stroke"]
        S2["Horizontal Reflection"]
        S3["Vertical Reflection"]
        S4["Diagonal Reflection"]
    end
    
    Paint["Paint all strokes"]
    
    MainStroke --> Symmetry
    Symmetry --> S1
    Symmetry --> S2
    Symmetry --> S3
    Symmetry --> S4
    
    S1 --> Paint
    S2 --> Paint
    S3 --> Paint
    S4 --> Paint
```

The `Symmetry` class ([src/app/tools/symmetry.h]()) transforms the main stroke into multiple reflected strokes based on user-configured axes.

Sources: [src/app/tools/symmetry.h](), [src/app/tools/intertwine.cpp:64-82]()

## Drawing Algorithms

Low-level algorithms handle geometric primitives. See [Drawing Algorithms (5.3)](#5.3) for details.

**Key Algorithms**

| Algorithm | Purpose | Location |
|-----------|---------|----------|
| `algo_line_perfect` | Predictable line rasterization for grid alignment | [src/doc/algo.cpp:23-65]() |
| `algo_line_continuous` | Smooth lines for freehand drawing | [src/doc/algo.cpp:122-144]() |
| `algo_ellipse` | Ellipse outline drawing | [src/doc/algo.cpp:230-298]() |
| `algo_ellipsefill` | Filled ellipse drawing | [src/doc/algo.cpp:300-352]() |
| `algo_spline` | Bezier curve rasterization | [src/doc/algo.cpp]() |

Sources: [src/doc/algo.h:19-99](), [src/doc/algo.cpp:23-352]()

## Integration with Document System

Tool operations are wrapped in transactions for undo/redo support:

**Transaction Flow**

```mermaid
graph TB
    CreateToolLoop["create_tool_loop()"]
    ToolLoopImpl["ToolLoopImpl constructor"]
    CreateTx["Create Tx transaction"]
    CreateExpandCel["Create ExpandCelCanvas"]
    
    UserDrawing["User draws..."]
    ModifyDstImage["Modify destination image"]
    
    Commit{"Commit or Cancel?"}
    
    CommitPath["ToolLoopImpl::commit()"]
    ExpandCelCommit["ExpandCelCanvas::commit()"]
    TxCommit["Tx::commit()"]
    DocUndo["Add to DocUndo"]
    
    RollbackPath["ToolLoopImpl::rollback()"]
    ExpandCelRollback["ExpandCelCanvas::rollback()"]
    
    CreateToolLoop --> ToolLoopImpl
    ToolLoopImpl --> CreateTx
    ToolLoopImpl --> CreateExpandCel
    
    CreateExpandCel --> UserDrawing
    UserDrawing --> ModifyDstImage
    ModifyDstImage --> Commit
    
    Commit -->|"Commit"| CommitPath
    Commit -->|"Cancel"| RollbackPath
    
    CommitPath --> ExpandCelCommit
    ExpandCelCommit --> TxCommit
    TxCommit --> DocUndo
    
    RollbackPath --> ExpandCelRollback
```

Sources: [src/app/ui/editor/tool_loop_impl.cpp:669-724](), [src/app/tx.h]()

## Summary

The Aseprite editing system provides a flexible and extensible framework for manipulating pixel art. Its state-based design allows for specialized handling of different editing operations, while the tool loop system provides a consistent interface for all tools. The integration of components like inks, controllers, intertwines, and point shapes enables a wide variety of editing behaviors.

The system's modular architecture makes it possible to add new tools, inks, and editing behaviors without changing the core mechanisms, which has allowed Aseprite to evolve its editing capabilities over time.

---

# Page: Tool Loop System

# Tool Loop System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/crash/write_document.h
- src/app/tools/controller.h
- src/app/tools/controllers.h
- src/app/tools/intertwine.cpp
- src/app/tools/intertwine.h
- src/app/tools/intertwiners.h
- src/app/tools/tool_loop.h
- src/app/tools/tool_loop_manager.cpp
- src/app/tools/tool_loop_manager.h
- src/app/ui/editor/delayed_mouse_move.cpp
- src/app/ui/editor/delayed_mouse_move.h
- src/app/ui/editor/drawing_state.cpp
- src/app/ui/editor/drawing_state.h
- src/app/ui/editor/tool_loop_impl.cpp
- src/app/ui/editor/tool_loop_impl.h
- src/doc/algo.cpp
- src/doc/algo.h
- src/doc/image_io.cpp
- src/doc/image_io.h

</details>



The Tool Loop System is the execution engine for drawing and editing operations in Aseprite. It orchestrates the interaction between user input, tool components (Controller, Intertwine, PointShape, Ink), and the document model during active drawing operations. This page documents the `ToolLoop` interface, `ToolLoopManager` orchestration, and the lifecycle of a tool execution session.

For information about tool components (Controller, Intertwine, PointShape, Ink), see [Tool Components](#5.2). For information about the Editor that creates tool loops, see [Editor Widget](#3.1).

## Architecture Overview

The Tool Loop System bridges user interaction in the Editor with pixel manipulation through tool components:

**ToolLoop System Architecture**
```mermaid
graph TB
    subgraph "Editor State"
        DrawingState["DrawingState"]
        DelayedMouseMove["DelayedMouseMove"]
    end
    
    subgraph "Tool Loop Core"
        ToolLoop["ToolLoop<br/>(interface)"]
        ToolLoopManager["ToolLoopManager"]
        ToolLoopImpl["ToolLoopImpl"]
        PaintToolLoopBase["PaintToolLoopBase"]
        ToolLoopBase["ToolLoopBase"]
    end
    
    subgraph "Tool Components"
        Controller["Controller"]
        Intertwine["Intertwine"]
        PointShape["PointShape"]
        Ink["Ink"]
    end
    
    subgraph "Document Manipulation"
        ExpandCelCanvas["ExpandCelCanvas"]
        Image["Image (dst/src)"]
        Tx["Transaction (Tx)"]
    end
    
    DrawingState -->|creates| ToolLoopImpl
    DrawingState -->|creates| ToolLoopManager
    ToolLoopManager -->|orchestrates| ToolLoop
    DelayedMouseMove -->|filters input| DrawingState
    
    ToolLoopImpl --|implements| ToolLoop
    ToolLoopImpl --|extends| PaintToolLoopBase
    PaintToolLoopBase --|extends| ToolLoopBase
    
    ToolLoop -->|provides| Controller
    ToolLoop -->|provides| Intertwine
    ToolLoop -->|provides| PointShape
    ToolLoop -->|provides| Ink
    
    ToolLoopManager -->|calls| Controller
    ToolLoopManager -->|calls| Intertwine
    Intertwine -->|calls| PointShape
    PointShape -->|calls| Ink
    
    ToolLoopImpl -->|uses| ExpandCelCanvas
    ExpandCelCanvas -->|manages| Image
    ToolLoopImpl -->|uses| Tx
    
    style ToolLoop fill:#e1f5ff
    style ToolLoopManager fill:#ffe1e1
    style DrawingState fill:#fff5e1
```

Sources:
- [src/app/tools/tool_loop.h:69-272]()
- [src/app/tools/tool_loop_manager.h:45-107]()
- [src/app/ui/editor/drawing_state.h:28-107]()
- [src/app/ui/editor/tool_loop_impl.h:31-76]()

## ToolLoop Interface

The `ToolLoop` interface is the central contract that provides context and operations for a drawing session. It acts as a data provider and coordinator between the Editor state and tool components.

**ToolLoop Interface Structure**
```mermaid
classDiagram
    class ToolLoop {
        <<interface>>
        +commit() void
        +rollback() void
        +getTool() Tool*
        +getBrush() Brush*
        +sprite() Sprite*
        +getLayer() Layer*
        +getFrame() frame_t
        +getSrcImage() Image*
        +getDstImage() Image*
        +getFloodFillSrcImage() Image*
        +getInk() Ink*
        +getController() Controller*
        +getPointShape() PointShape*
        +getIntertwine() Intertwine*
        +getTracePolicy() TracePolicy
        +validateSrcImage(rgn) void
        +validateDstImage(rgn) void
        +invalidateDstImage() void
        +copyValidDstToSrcImage(rgn) void
        +updateDirtyArea(rgn) void
        +getFgColor() color_t
        +getBgColor() color_t
        +getOpacity() int
        +getTolerance() int
        +useMask() bool
        +getMask() Mask*
    }
    
    ToolLoop <|.. ToolLoopImpl
    ToolLoop <|.. SelectionToolLoopImpl
    ToolLoop <|.. PreviewToolLoopImpl
    
    class ToolLoopImpl {
        -m_expandCelCanvas: ExpandCelCanvas
        -m_tx: Tx
        -m_filled: bool
        -m_useMask: bool
        +commit() void
        +rollback() void
        +getCel() Cel*
        +getSrcImage() Image*
        +getDstImage() Image*
    }
    
    class SelectionToolLoopImpl {
        -m_floodfillSrcImage: Image*
        +isSelectionToolLoop() bool
        +addSelectionToolPoint(rc) void
        +clearSelectionToolMask(finalStep) void
    }
```

The `ToolLoop` interface provides two categories of operations:

1. **Context Access**: Read-only access to document state (sprite, layer, frame, colors, brush, preferences)
2. **Image Operations**: Manage source/destination images and validate regions during drawing

| Method Category | Key Methods | Purpose |
|-----------------|-------------|---------|
| Tool Components | `getInk()`, `getController()`, `getPointShape()`, `getIntertwine()` | Access active tool components |
| Document Context | `sprite()`, `getLayer()`, `getFrame()`, `getBrush()` | Access document structure |
| Image Access | `getSrcImage()`, `getDstImage()`, `getFloodFillSrcImage()` | Access working images |
| Image Validation | `validateSrcImage()`, `validateDstImage()`, `invalidateDstImage()` | Manage dirty regions |
| Color & Settings | `getFgColor()`, `getBgColor()`, `getOpacity()`, `getTolerance()` | Access drawing parameters |
| Transaction | `commit()`, `rollback()` | Finalize or cancel operation |

Sources:
- [src/app/tools/tool_loop.h:69-272]()
- [src/app/ui/editor/tool_loop_impl.cpp:86-450]()

## ToolLoop Implementations

There are three main implementations of the `ToolLoop` interface:

### ToolLoopImpl (Standard Drawing)

`ToolLoopImpl` is used for standard paint/erase operations. It uses `ExpandCelCanvas` to manage temporary images for preview and final rendering.

Key features:
- Creates `ExpandCelCanvas` to provide source/destination images
- Manages transaction (`Tx`) for undo/redo
- Supports filled shapes and spray width configuration
- Handles mask visibility for constrained drawing

**ToolLoopImpl Construction Flow**
```mermaid
sequenceDiagram
    participant create_tool_loop
    participant ToolLoopImpl
    participant ExpandCelCanvas
    participant Tx
    
    create_tool_loop->>ToolLoopImpl: new ToolLoopImpl(editor, site, params)
    ToolLoopImpl->>Tx: Create transaction
    ToolLoopImpl->>ExpandCelCanvas: Create with site, layer, tiled mode
    ExpandCelCanvas-->>ToolLoopImpl: Provides src/dst images
    ToolLoopImpl->>ToolLoopImpl: Configure fill, spray, mask settings
    ToolLoopImpl-->>create_tool_loop: Return ToolLoop*
```

Sources:
- [src/app/ui/editor/tool_loop_impl.cpp:591-657]()
- [src/app/ui/editor/tool_loop_impl.cpp:669-723]()

### SelectionToolLoopImpl (Selection Tools)

`SelectionToolLoopImpl` is optimized for selection tools with a different implementation strategy:

Key differences:
- Uses a separate selection mask in the Editor
- No `ExpandCelCanvas` (selections don't modify cel pixels)
- Implements `isSelectionToolLoop()` to return true
- Provides `addSelectionToolPoint()` and `clearSelectionToolMask()` methods

This implementation is used when `Preferences::instance().experimental.useSelectionToolLoop()` is enabled for selection and slice inks.

Sources:
- [src/app/ui/editor/tool_loop_impl.cpp:770-857]()
- [src/app/ui/editor/tool_loop_impl.cpp:979-987]()

### PreviewToolLoopImpl (Preview Rendering)

`PreviewToolLoopImpl` is used for preview rendering without modifying the document. It's used by the brush preview system.

Sources:
- [src/app/ui/editor/tool_loop_impl.cpp:1035-1114]()

## Factory Functions

Three factory functions create `ToolLoop` instances for different scenarios:

| Factory Function | Purpose | Created By |
|------------------|---------|------------|
| `create_tool_loop()` | Standard UI drawing | `DrawingState` in Editor |
| `create_tool_loop_for_script()` | Scripting API (`app.useTool`) | Script engine |
| `create_tool_loop_preview()` | Brush preview rendering | `BrushPreview` |

Sources:
- [src/app/ui/editor/tool_loop_impl.cpp:870-998]()
- [src/app/ui/editor/tool_loop_impl.cpp:1005-1028]()
- [src/app/ui/editor/tool_loop_impl.cpp:1116-1142]()

## ToolLoopManager

The `ToolLoopManager` orchestrates the execution of a tool loop by coordinating tool components and managing the stroke lifecycle.

**ToolLoopManager Responsibilities**
```mermaid
graph TB
    ToolLoopManager["ToolLoopManager"]
    
    subgraph "Input Processing"
        prepareLoop["prepareLoop(pointer)"]
        pressButton["pressButton(pointer)"]
        movement["movement(pointer)"]
        releaseButton["releaseButton(pointer)"]
    end
    
    subgraph "Stroke Management"
        m_stroke["m_stroke (accumulated points)"]
        getSpriteStrokePt["getSpriteStrokePt()"]
        snapToGrid["snapToGrid()"]
        adjustPointWithDynamics["adjustPointWithDynamics()"]
    end
    
    subgraph "Execution"
        doLoopStep["doLoopStep(lastStep)"]
        calculateDirtyArea["calculateDirtyArea()"]
        validateImages["validate src/dst images"]
        executeIntertwine["execute intertwine & ink"]
    end
    
    ToolLoopManager --> prepareLoop
    ToolLoopManager --> pressButton
    ToolLoopManager --> movement
    ToolLoopManager --> releaseButton
    
    pressButton --> getSpriteStrokePt
    movement --> getSpriteStrokePt
    getSpriteStrokePt --> snapToGrid
    getSpriteStrokePt --> adjustPointWithDynamics
    getSpriteStrokePt --> m_stroke
    
    pressButton --> doLoopStep
    movement --> doLoopStep
    releaseButton --> doLoopStep
    
    doLoopStep --> calculateDirtyArea
    doLoopStep --> validateImages
    doLoopStep --> executeIntertwine
```

### Key ToolLoopManager Methods

| Method | When Called | Purpose |
|--------|-------------|---------|
| `prepareLoop()` | Tool activation | Initialize ink, controller, intertwine, pointshape |
| `pressButton()` | Mouse down | Add point to stroke, notify controller, execute first step |
| `movement()` | Mouse move | Add point to stroke, execute step (with stabilizer filtering) |
| `releaseButton()` | Mouse up | Finalize stroke, execute final step with fill if needed |
| `doLoopStep()` | After each input | Calculate dirty area, validate images, execute drawing |
| `cancel()` | Esc key or conflict | Mark for rollback |
| `end()` | Loop completion | Commit or rollback based on cancel state |

Sources:
- [src/app/tools/tool_loop_manager.h:45-107]()
- [src/app/tools/tool_loop_manager.cpp:43-71]()
- [src/app/tools/tool_loop_manager.cpp:94-168]()

### doLoopStep Execution

The `doLoopStep()` method is the core execution routine called after each input event:

**doLoopStep Flow**
```mermaid
sequenceDiagram
    participant TLM as ToolLoopManager
    participant Controller
    participant Symmetry
    participant Intertwine
    participant PointShape
    participant Ink
    participant ToolLoop
    
    TLM->>Controller: getStrokeToInterwine()
    Controller-->>TLM: Return stroke points
    TLM->>Symmetry: generateStrokes() (if enabled)
    Symmetry-->>TLM: Return symmetrical strokes
    TLM->>TLM: calculateDirtyArea(strokes)
    TLM->>ToolLoop: validateSrcImage(dirtyArea)
    TLM->>ToolLoop: validateDstImage(dirtyArea)
    
    alt Filled or Last Step
        TLM->>ToolLoop: invalidateDstImage()
    end
    
    TLM->>Intertwine: joinStroke() or fillStroke()
    Intertwine->>PointShape: transformPoint() for each point
    PointShape->>Ink: inkHline() for each scanline
    Ink->>ToolLoop: Modify dst image pixels
    
    alt Overlap Trace Policy
        TLM->>ToolLoop: copyValidDstToSrcImage()
    end
    
    TLM->>ToolLoop: validateDstTileset(dirtyArea)
    TLM->>ToolLoop: updateDirtyArea(dirtyArea)
```

Sources:
- [src/app/tools/tool_loop_manager.cpp:212-295]()

### Input Processing with Dynamics

The `ToolLoopManager` processes raw pointer input and applies transformations:

1. **Grid Snapping**: If snap-to-grid is enabled, points are adjusted to grid vertices
2. **Dynamics**: Pen pressure and velocity sensors modify brush size, angle, and gradient
3. **Stabilization**: Mouse stabilizer filters jittery input for smooth curves

**Dynamics Processing**
```mermaid
graph LR
    RawPointer["Raw Pointer<br/>(x, y, pressure, velocity)"]
    snapToGrid["snapToGrid()"]
    adjustPointWithDynamics["adjustPointWithDynamics()"]
    StrokePt["Stroke::Pt<br/>(x, y, size, angle, gradient)"]
    
    RawPointer --> snapToGrid
    snapToGrid --> adjustPointWithDynamics
    adjustPointWithDynamics --> StrokePt
    
    subgraph "Dynamic Sensors"
        Pressure["Pressure Sensor<br/>(0.0-1.0)"]
        Velocity["Velocity Sensor<br/>(0.0-1.0)"]
    end
    
    adjustPointWithDynamics -.applies.-> Pressure
    adjustPointWithDynamics -.applies.-> Velocity
```

The dynamics system can modify:
- **Size**: Brush size based on pressure or velocity
- **Angle**: Brush angle based on pressure or velocity  
- **Gradient**: Color gradient parameter for gradient ink

Sources:
- [src/app/tools/tool_loop_manager.cpp:369-464]()
- [src/app/tools/tool_loop_manager.cpp:297-309]()

## DrawingState Integration

The `DrawingState` is the Editor state that creates and manages the `ToolLoop` and `ToolLoopManager` during active drawing.

**DrawingState Lifecycle**
```mermaid
stateDiagram-v2
    [*] --> StandbyState: Tool selected
    StandbyState --> DrawingState: Mouse down
    
    state DrawingState {
        [*] --> CreateToolLoop
        CreateToolLoop --> CreateManager
        CreateManager --> InitToolLoop
        InitToolLoop --> WaitingInput
        
        WaitingInput --> ProcessMove: Mouse move
        ProcessMove --> WaitingInput
        
        WaitingInput --> ProcessRelease: Mouse up
        ProcessRelease --> [*]
    }
    
    DrawingState --> StandbyState: Complete or Cancel
    StandbyState --> [*]
```

### DrawingState Key Methods

| Method | Input Event | Action |
|--------|-------------|--------|
| Constructor | Tool activation | Create `ToolLoop`, `ToolLoopManager` |
| `initToolLoop()` | First input | Call `prepareLoop()`, `pressButton()`, setup preview |
| `onMouseDown()` | Mouse down | Call `pressButton()`, handle button changes |
| `onMouseMove()` | Mouse move | Call `movement()` via `DelayedMouseMove` |
| `onMouseUp()` | Mouse up | Call `releaseButton()`, cleanup, return to Standby |
| `onKeyUp()` | Esc key | Call `cancel()`, destroy loop |
| `destroyLoop()` | Cleanup | Call `end()`, remove preview, delete manager/loop |

### DelayedMouseMove

The `DelayedMouseMove` helper filters rapid mouse movements to reduce redundant processing for tools with `TracePolicy::Last` (like Line, Rectangle, Ellipse).

**DelayedMouseMove Filtering**
```mermaid
sequenceDiagram
    participant Editor
    participant DrawingState
    participant DelayedMouseMove
    participant Timer
    participant ToolLoopManager
    
    Editor->>DrawingState: onMouseMove() [rapid events]
    DrawingState->>DelayedMouseMove: onMouseMove()
    DelayedMouseMove->>DelayedMouseMove: updateSpritePos()
    DelayedMouseMove->>Timer: start() [if not running]
    
    Note over Timer: 5ms delay for Last policy tools
    
    Timer->>DelayedMouseMove: Tick
    DelayedMouseMove->>DrawingState: onCommitMouseMove()
    DrawingState->>ToolLoopManager: movement()
```

The delay interval is determined by `TracePolicy`:
- **TracePolicy::Last** (Line, Rectangle, etc.): 5ms delay to coalesce rapid movements
- **TracePolicy::Accumulate** (Pencil, Brush, etc.): 0ms delay for immediate response

Sources:
- [src/app/ui/editor/drawing_state.cpp:48-60]()
- [src/app/ui/editor/drawing_state.cpp:244-278]()
- [src/app/ui/editor/delayed_mouse_move.cpp:22-111]()

## Tool Execution Flow

The complete flow from user input to pixel modification:

**Complete Tool Execution Sequence**
```mermaid
sequenceDiagram
    participant User
    participant Editor
    participant DrawingState
    participant ToolLoopManager
    participant Controller
    participant Intertwine
    participant PointShape
    participant Ink
    participant Image
    
    User->>Editor: Mouse down
    Editor->>DrawingState: Create with ToolLoop
    DrawingState->>ToolLoopManager: Create with ToolLoop
    DrawingState->>ToolLoopManager: prepareLoop(pointer)
    ToolLoopManager->>Controller: prepareController()
    ToolLoopManager->>Intertwine: prepareIntertwine()
    ToolLoopManager->>PointShape: preparePointShape()
    ToolLoopManager->>Ink: prepareInk()
    
    DrawingState->>ToolLoopManager: pressButton(pointer)
    ToolLoopManager->>Controller: pressButton(stroke, pt)
    ToolLoopManager->>ToolLoopManager: doLoopStep(false)
    ToolLoopManager->>Intertwine: joinStroke(stroke)
    Intertwine->>PointShape: transformPoint(pt) for each point
    PointShape->>Ink: inkHline(x1, y, x2) for each scanline
    Ink->>Image: Modify pixels
    
    loop Mouse movement
        User->>Editor: Mouse move
        Editor->>DrawingState: onMouseMove()
        DrawingState->>ToolLoopManager: movement(pointer)
        ToolLoopManager->>Controller: movement(stroke, pt)
        ToolLoopManager->>ToolLoopManager: doLoopStep(false)
        Note over Intertwine,Image: Same drawing flow
    end
    
    User->>Editor: Mouse up
    Editor->>DrawingState: onMouseUp()
    DrawingState->>ToolLoopManager: releaseButton(pointer)
    ToolLoopManager->>Controller: releaseButton(stroke, pt)
    ToolLoopManager->>ToolLoopManager: doLoopStep(true)
    Note over ToolLoopManager: Final step with fill if configured
    
    DrawingState->>ToolLoopManager: end()
    alt Not Canceled
        ToolLoopManager->>DrawingState: ToolLoop->commit()
    else Canceled
        ToolLoopManager->>DrawingState: ToolLoop->rollback()
    end
```

Sources:
- [src/app/ui/editor/drawing_state.cpp:62-129]()
- [src/app/ui/editor/drawing_state.cpp:151-241]()
- [src/app/tools/tool_loop_manager.cpp:94-203]()

## UI Integration

### ContextBar

The `ContextBar` is the UI component that provides controls for the active tool. It dynamically updates to show relevant settings based on the selected tool:

- For brush tools: brush size, opacity, angle
- For selection tools: selection mode, transparency options
- For fill tools: tolerance, contiguous options

The ContextBar observes the active tool and updates its UI elements accordingly.

```cpp
void ContextBar::updateForTool(tools::Tool* tool)
{
  // Show/hide UI elements based on the tool's properties
  if (tool->getPointShape(0)->isFloodFill()) {
    m_tolerance->setVisible(true);
    m_contiguous->setVisible(true);
  }
  else {
    m_tolerance->setVisible(false);
    m_contiguous->setVisible(false);
  }
  
  // More UI updates...
}
```

Sources:
- [src/app/ui/context_bar.cpp:64-1129]()
- [src/app/ui/context_bar.h:61-220]()

### BrushPreview

The `BrushPreview` class handles the visualization of the tool cursor in the editor. It changes the appearance based on the active tool:

- For brush tools: Shows the brush shape and boundaries
- For selection tools: Shows a crosshair cursor
- For other tools: Shows appropriate cursors

The preview adapts to the tool's properties to provide visual feedback during usage.

Sources:
- [src/app/ui/editor/brush_preview.cpp:109-874]()
- [src/app/ui/editor/brush_preview.h:40-133]()

### BrushPopup and ButtonSet

The `BrushPopup` provides the UI for selecting brushes:

- Standard brushes (circle, square, line)
- Custom brushes (user-created or preset)
- Brush slot management (save, load, delete)

The popup uses the `ButtonSet` component to organize brush options.

Sources:
- [src/app/ui/brush_popup.cpp:355-408]()
- [src/app/ui/button_set.cpp:190-206]()

## Extending the Tool System

There are several ways to extend Aseprite's tool system:

1. **Create custom brushes**: New brushes can be created and added to the brush slots

2. **Implement new ink types**: Subclass the appropriate Ink base class and implement the pixel processing logic

3. **Add new point shapes or intertwiners**: Create new subclasses to define how points are drawn or connected

4. **Configure tool behaviors**: The `tools.xml` file can be modified to change tool properties and behaviors

Sources:
- [src/app/app_brushes.cpp:355-492]()
- [src/app/tools/tool_box.cpp:486-566]()

## Summary

The Tool System in Aseprite is a flexible and modular architecture that separates different aspects of tool behavior into distinct components:

- **Inks** determine how pixels are modified
- **Controllers** handle user input
- **PointShapes** define the shape of each point
- **Intertwiners** connect points into shapes

This separation allows for great flexibility in creating different tools by mixing and matching these components. The UI integration through the ContextBar and BrushPreview ensures that users have intuitive control over the tools.

---

# Page: Tool Components

# Tool Components

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/crash/write_document.h
- src/app/tools/controller.h
- src/app/tools/controllers.h
- src/app/tools/intertwine.cpp
- src/app/tools/intertwine.h
- src/app/tools/intertwiners.h
- src/app/tools/tool_loop.h
- src/app/tools/tool_loop_manager.cpp
- src/app/tools/tool_loop_manager.h
- src/app/ui/editor/delayed_mouse_move.cpp
- src/app/ui/editor/delayed_mouse_move.h
- src/app/ui/editor/drawing_state.cpp
- src/app/ui/editor/drawing_state.h
- src/app/ui/editor/tool_loop_impl.cpp
- src/app/ui/editor/tool_loop_impl.h
- src/doc/algo.cpp
- src/doc/algo.h
- src/doc/image_io.cpp
- src/doc/image_io.h

</details>



This page documents the four pluggable components that define tool behavior in Aseprite: **Controller**, **Intertwine**, **PointShape**, and **Ink**. These components use the Strategy pattern to allow different tools to combine behaviors. For information about how these components are orchestrated during tool execution, see [Tool Loop System](#5.1). For low-level drawing algorithms used by these components, see [Drawing Algorithms](#5.3).

## Overview

Every tool operation in Aseprite is decomposed into four independent, pluggable components:

| Component | Responsibility | Examples |
|-----------|---------------|----------|
| **Controller** | Interprets mouse input into stroke points | Freehand, TwoPoints, OnePoint |
| **Intertwine** | Converts stroke into pixel positions | AsLines, AsPixelPerfect, AsRectangles |
| **PointShape** | Defines brush shape at each position | Brush, FloodFill, Spray |
| **Ink** | Applies pixels to destination image | Paint, Erase, Selection, Blur |

This decomposition allows tools to be composed from different combinations. For example, the Pencil tool uses `FreehandController` + `IntertwineAsLines` + `BrushPointShape` + `PaintInk`, while the Rectangle tool uses `TwoPointsController` + `IntertwineAsRectangles` + `BrushPointShape` + `PaintInk`.

Sources: [src/app/tools/tool_loop_impl.cpp:86-180](), [src/app/tools/tool_loop.h:52-272]()

## Component Architecture

```mermaid
graph TB
    subgraph "User Input Layer"
        Mouse["Mouse Events<br/>(position, button, pressure)"]
    end
    
    subgraph "ToolLoop Orchestration"
        TLM["ToolLoopManager<br/>Movement Coordination"]
        TL["ToolLoop Interface<br/>Component Access"]
    end
    
    subgraph "Tool Components (Strategy Pattern)"
        Controller["Controller<br/>Input → Stroke"]
        Intertwine["Intertwine<br/>Stroke → Pixels"]
        PointShape["PointShape<br/>Brush Application"]
        Ink["Ink<br/>Pixel Blending"]
    end
    
    subgraph "Stroke Data"
        Stroke["Stroke<br/>Point Collection"]
        StrokePt["Stroke::Pt<br/>(x, y, size, angle, gradient)"]
    end
    
    subgraph "Image Output"
        DstImage["Destination Image"]
        SrcImage["Source Image"]
    end
    
    Mouse --> TLM
    TLM --> Controller
    TLM --> TL
    
    TL --> Controller
    TL --> Intertwine
    TL --> PointShape
    TL --> Ink
    
    Controller --> Stroke
    Stroke --> StrokePt
    Stroke --> Intertwine
    
    Intertwine --> PointShape
    PointShape --> Ink
    Ink --> DstImage
    Ink --> SrcImage
```

Sources: [src/app/tools/tool_loop.h:69-272](), [src/app/tools/tool_loop_manager.cpp:43-466]()

## Controller Component

The `Controller` class interprets raw mouse input into a `Stroke` (sequence of points). Controllers determine whether a tool draws continuously (freehand), between two points (line/rectangle), or at a single point (magic wand).

### Controller Interface

```mermaid
classDiagram
    class Controller {
        <<interface>>
        +canSnapToGrid() bool
        +isFreehand() bool
        +isOnePoint() bool
        +isTwoPoints() bool
        +prepareController(loop)
        +pressButton(loop, stroke, pt)
        +releaseButton(stroke, pt) bool
        +movement(loop, stroke, pt)
        +getStrokeToInterwine(input, output)
        +getStatusBarText(loop, stroke, text)
        +getLastPoint() Stroke::Pt
        +handleTracePolicy() bool
        +getTracePolicy() TracePolicy
        +getShapeAngle() double
    }
    
    class FreehandController {
        -m_last: Stroke::Pt
        +isFreehand() bool
        +pressButton(): adds pt to stroke
        +movement(): adds pt to stroke
        +getStrokeToInterwine(): last 2 points
    }
    
    class TwoPointsController {
        -m_first: Stroke::Pt
        -m_center: Stroke::Pt
        -m_angle: double
        +isTwoPoints() bool
        +pressButton(): adds 2 pts
        +movement(): updates second pt
        +handles square aspect modifier
        +handles from-center modifier
    }
    
    class OnePointController {
        +canSnapToGrid() false
        +isOnePoint() bool
        +pressButton(): adds single pt
        +movement(): no-op
    }
    
    class PointByPointController {
        +pressButton(): adds 2 pts
        +releaseButton(): continues if dragged
        +movement(): updates last pt
    }
    
    class LineFreehandController {
        -m_controller: Controller*
        -m_twoPoints: TwoPointsController
        -m_freehand: FreehandController
        +switches between modes
        +Shift+click for line preview
    }
    
    Controller <|-- FreehandController
    Controller <|-- TwoPointsController
    Controller <|-- OnePointController
    Controller <|-- PointByPointController
    Controller <|-- LineFreehandController
```

Sources: [src/app/tools/controller.h:19-69](), [src/app/tools/controllers.h:16-532]()

### Controller Implementations

#### FreehandController

Used by: Pencil, Eraser, Blur tools when drawing continuously.

Key characteristics:
- Adds every mouse position to the stroke
- Returns last two points to `Intertwine` for incremental drawing
- Uses `TracePolicy::Accumulate` to build up the stroke progressively

Sources: [src/app/tools/controllers.h:55-106]()

#### TwoPointsController

Used by: Line, Rectangle, Ellipse tools.

Key features:
- Maintains first point on press, updates second point on movement
- Handles `kSquareAspect` modifier for constrained aspect ratios:
  - Lines: snaps to angles (0°, 26.565°, 45°, 63.435°, 90°)
  - Shapes: constrains to square dimensions
- Handles `kFromCenter` modifier to draw from center outward
- Handles `kRotateShape` modifier for rotated shapes
- Snaps to grid tiles for selection tools

Sources: [src/app/tools/controllers.h:109-315]()

#### OnePointController

Used by: Magic Wand, Paint Bucket (flood fill tools).

Characteristics:
- `canSnapToGrid()` returns false (flood fill shouldn't snap)
- Single point determines fill origin
- No stroke accumulation

Sources: [src/app/tools/controllers.h:369-399]()

#### LineFreehandController

Used by: Pencil tool with Shift+click for straight lines.

Behavior:
- First click uses `TwoPointsController` for line preview
- Subsequent movement switches to `FreehandController`
- Returns `TracePolicy::Last` during line preview phase
- Allows drawing multiple connected line segments with Shift held

Sources: [src/app/tools/controllers.h:467-531]()

### Stroke Structure

Controllers populate a `Stroke` object with `Stroke::Pt` entries:

| Field | Type | Purpose |
|-------|------|---------|
| `x, y` | int | Sprite coordinates |
| `size` | float | Brush size (can vary with dynamics) |
| `angle` | float | Brush angle (can vary with dynamics) |
| `gradient` | float | Gradient position for ink (0.0-1.0) |
| `pressure` | float | Stylus pressure (used by dynamics) |

Sources: [src/app/tools/stroke.h](), [src/app/tools/tool_loop_impl.cpp:369-388]()

## Intertwine Component

The `Intertwine` class converts a `Stroke` (user-defined points) into the actual pixel positions where the `PointShape` should be applied. Intertwiners define how points are connected and whether shapes are filled.

### Intertwine Interface

```mermaid
classDiagram
    class Intertwine {
        <<interface>>
        +snapByAngle() bool
        +prepareIntertwine(loop)
        +joinStroke(loop, stroke)
        +fillStroke(loop, stroke)
        +getStrokeBounds(loop, stroke) Rect
        +forceTilemapRegionToValidate() Region
        #doTransformPoint(pt, loop)
        #doPointshapeStrokePt(pt, loop)
        #doPointshapePoint(x, y, loop)$ 
        #doPointshapePointDynamics(x, y, data)$
        #doPointshapeHline(x1, y, x2, loop)$
        #doPointshapeLine(a, b, loop)$
        #getLineAlgo(loop, a, b)$ AlgoLineWithAlgoPixel
    }
    
    class LineData {
        +loop: ToolLoop*
        +a: Stroke::Pt
        +b: Stroke::Pt
        +pt: Stroke::Pt
        +t: float
        +step: float
        +doStep(x, y): interpolates dynamics
    }
    
    class IntertwineNone {
        +joinStroke(): applies points as-is
        +fillStroke(): same as joinStroke
    }
    
    class IntertwineAsLines {
        -m_firstStroke: bool
        +snapByAngle() true
        +joinStroke(): connects points with lines
        +fillStroke(): polygon fill
        +skips first pixel in freehand mode
    }
    
    class IntertwineAsPixelPerfect {
        -m_pts: Stroke
        -m_savedAreas: vector~SavedArea~
        -m_tempTileset: Tileset*
        +snapByAngle() true
        +joinStroke(): removes L-corner pixels
        +savePointshapeStrokePtArea()
        +restoreLastPts()
    }
    
    class IntertwineAsRectangles {
        +joinStroke(): draws rectangle outline
        +fillStroke(): fills rectangle
        +handles rotation via angle
    }
    
    class IntertwineAsEllipses {
        +joinStroke(): draws ellipse outline
        +fillStroke(): fills ellipse
        +handles rotation via angle
    }
    
    Intertwine <|-- IntertwineNone
    Intertwine <|-- IntertwineAsLines
    Intertwine <|-- IntertwineAsPixelPerfect
    Intertwine <|-- IntertwineAsRectangles
    Intertwine <|-- IntertwineAsEllipses
    Intertwine --> LineData
```

Sources: [src/app/tools/intertwine.h:17-67](), [src/app/tools/intertwiners.h:18-764]()

### Intertwine Implementations

#### IntertwineNone

Simplest intertwiner - applies the `PointShape` at each stroke point without connecting them. Used for spray tool or when dots are desired.

Sources: [src/app/tools/intertwiners.h:38-47]()

#### IntertwineAsLines

Connects stroke points with lines using a line algorithm. Key features:

1. **Line Algorithm Selection**: Chooses between `algo_line_perfect` and `algo_line_continuous` based on modifiers:
   - `algo_line_perfect`: Used when snap-to-grid or square-aspect modifier active
   - `algo_line_continuous`: Default for smooth freehand drawing

2. **First Stroke Optimization**: Skips first pixel in freehand tools when using `TracePolicy::Last` to avoid double-drawing when Shift+clicking

3. **Filled Mode**: Uses `doc::algorithm::polygon()` to fill the enclosed shape

4. **Dynamics Interpolation**: Uses `LineData` to interpolate brush size, angle, and gradient between points

Sources: [src/app/tools/intertwiners.h:83-166](), [src/app/tools/intertwine.cpp:117-159]()

#### IntertwineAsPixelPerfect

Special intertwiner for "pixel perfect" freehand drawing that removes redundant pixels in L-shaped corners:

```mermaid
graph LR
    subgraph "Normal Line"
        A1["●"] --> A2["●"]
        A2 --> A3["●"]
        A3 --> A4["●"]
    end
    
    subgraph "Pixel Perfect (removes corner)"
        B1["●"] --> B2["●"]
        B2 -.removed.-> B3["◌"]
        B2 --> B4["●"]
    end
```

Algorithm:
1. Generates complete line between points
2. Identifies pixels at L-corners (point between two orthogonal segments)
3. Saves the image area before drawing each point
4. Removes L-corner pixels by restoring saved areas
5. For tilemaps in Manual mode: maintains temporary tileset with modifications

The pixel removal condition (lines 552-560):
- Point `c` has neighbors at `c-1` and `c+1`
- One neighbor is horizontal, one is vertical
- The point forms an L-corner

Sources: [src/app/tools/intertwiners.h:446-763]()

#### IntertwineAsRectangles and IntertwineAsEllipses

Shape intertwiners that interpret two-point strokes as shapes:

**IntertwineAsRectangles**:
- `joinStroke()`: Draws four edges of rectangle
- `fillStroke()`: Fills interior with horizontal lines
- Supports rotation via `getShapeAngle()`

**IntertwineAsEllipses**:
- Uses `algo_ellipse()` / `algo_ellipsefill()` from [Drawing Algorithms](#5.3)
- Supports rotation via `draw_rotated_ellipse()`
- Overrides `getStrokeBounds()` to account for rotation

Sources: [src/app/tools/intertwiners.h:168-296](), [src/app/tools/intertwiners.h:298-400]()

### Line Algorithm Selection

The `getLineAlgo()` function selects the appropriate line drawing algorithm:

```mermaid
graph TD
    Start["getLineAlgo(loop, a, b)"]
    
    CheckBrush{"Is brush type == kLineBrushType<br/>AND size > 1?"}
    CheckAngle{"Different angles<br/>OR angle creates gaps?"}
    NeedFix["needsFixForLineBrush = true"]
    NoFix["needsFixForLineBrush = false"]
    
    CheckModifiers{"Square aspect<br/>OR snap to grid?"}
    
    Perfect["algo_line_perfect<br/>(or _with_fix_for_line_brush)"]
    Continuous["algo_line_continuous<br/>(or _with_fix_for_line_brush)"]
    
    Start --> CheckBrush
    CheckBrush -->|Yes| CheckAngle
    CheckBrush -->|No| NoFix
    CheckAngle -->|Yes| NeedFix
    CheckAngle -->|No| NoFix
    
    NeedFix --> CheckModifiers
    NoFix --> CheckModifiers
    
    CheckModifiers -->|Yes| Perfect
    CheckModifiers -->|No| Continuous
```

The "fix for line brush" variants add extra pixels at direction changes to prevent gaps when using line-shaped brushes at angles.

Sources: [src/app/tools/intertwine.cpp:124-159]()

## PointShape Component

The `PointShape` component defines what brush shape is applied at each pixel position determined by the `Intertwine`. PointShapes handle brush rendering, symmetry, and tiled mode wrapping.

### PointShape Responsibilities

1. **Brush Application**: Renders the brush image/shape at specified coordinates
2. **Symmetry**: Applies symmetry transformations to brush stamps
3. **Tiled Mode**: Wraps brush application across sprite boundaries
4. **Modified Area**: Calculates dirty rectangles for optimization

The base class provides `transformPoint()` which calls the abstract `processPointShape()` method:

```mermaid
graph TB
    Transform["transformPoint(loop, pt)"]
    
    Symmetry["Apply Symmetry<br/>Generate strokes for each<br/>symmetry axis"]
    
    ProcessBase["processPointShape(loop, pt)"]
    ProcessDerived["Derived class implements:<br/>BrushPointShape<br/>FloodFillPointShape<br/>SprayPointShape"]
    
    TiledWrap["Wrap positions<br/>via TiledModeHelper"]
    
    Transform --> Symmetry
    Symmetry --> TiledWrap
    TiledWrap --> ProcessBase
    ProcessBase --> ProcessDerived
```

Common implementations include:
- **BrushPointShape**: Stamps the current brush at each position
- **FloodFillPointShape**: Performs flood fill algorithm
- **SprayPointShape**: Applies spray pattern with random distribution
- **TilePointShape**: Draws tiles in tilemap mode

Sources: [src/app/tools/point_shape.h](), [src/app/tools/intertwine.cpp:58-92]()

## Ink Component

The `Ink` component determines how pixels are blended or applied to the destination image. Inks implement different compositing modes, selection operations, and special effects.

### Ink Types

Inks are categorized by their `InkType` enumeration:

| InkType | Purpose | Modifies Image | Examples |
|---------|---------|----------------|----------|
| `DEFAULT` / `SIMPLE` | Standard painting | Yes | Copy, Alpha Compositing |
| `ALPHA_COMPOSITING` | Blends with alpha | Yes | Paint with transparency |
| `COPY_COLOR` | Overwrites pixels | Yes | Replace mode |
| `LOCK_ALPHA` | Preserves alpha | Yes | Paint without changing transparency |
| `SHADING` | Applies shade remap | Yes | Shading ink with remap |
| `SELECTION` | Modifies selection | No (mask only) | Selection tools |
| `ERASER` | Erases pixels | Yes | Eraser tool |
| `REPLACE` | Replaces specific color | Yes | Replace color |
| `BLUR` / `JUMBLE` | Pixel operations | Yes | Blur, Jumble effects |

### Ink Interface

Key methods:
- `isPaint()`, `isSelection()`, `isEraser()`, `isEffect()`: Type queries
- `needsSpecialSourceArea()`: True for inks requiring larger source region (blur)
- `createSpecialSourceArea()`: Expands source region for effects
- `prepareInk()`: Initialize ink for stroke (e.g., gradient setup)
- `prepareForStrokes()`: Process multiple strokes (symmetry)
- `inkHline()`: Core pixel blending operation for horizontal line

### Ink Components Integration

Inks are configured in `ToolLoopBase` constructor:

```mermaid
graph LR
    Params["ToolLoopParams<br/>inkType, opacity, fg, bg"]
    
    CreateInk["ink->clone()<br/>Create ink instance"]
    
    Prepare["prepareInk(loop)<br/>Initialize for operation"]
    
    Process["prepareForStrokes(strokes)<br/>Handle symmetry"]
    
    Apply["inkHline(x1, y, x2)<br/>Blend pixels"]
    
    Params --> CreateInk
    CreateInk --> Prepare
    Prepare --> Process
    Process --> Apply
```

Special cases:
- **Selection inks**: Don't modify destination image, only the mask
- **Shading ink**: Uses `getShadingRemap()` from context bar
- **Gradient ink**: Uses gradient interpolation between fg/bg colors
- **Effect inks** (blur, jumble): Read from source, apply effect, write to destination

Sources: [src/app/tools/tool_loop_impl.cpp:161-182](), [src/app/tools/tool_loop.h:237-245]()

## Component Interaction Flow

### Complete Drawing Operation

```mermaid
sequenceDiagram
    participant User
    participant TLM as ToolLoopManager
    participant Ctrl as Controller
    participant Inter as Intertwine
    participant PS as PointShape
    participant Ink as Ink
    participant Img as Image
    
    User->>TLM: pressButton(pointer)
    TLM->>Ctrl: pressButton(stroke, pt)
    Ctrl->>Ctrl: Add pt to stroke
    
    User->>TLM: movement(pointer)
    TLM->>Ctrl: movement(stroke, pt)
    Ctrl->>Ctrl: Add/update points
    
    TLM->>TLM: doLoopStep(false)
    TLM->>Ctrl: getStrokeToInterwine(stroke)
    Ctrl-->>TLM: filtered stroke
    
    TLM->>Inter: joinStroke(loop, stroke)
    
    loop For each line segment
        Inter->>Inter: getLineAlgo()
        Inter->>Inter: Interpolate dynamics
        Inter->>PS: transformPoint(pt)
        
        loop For symmetry axes
            PS->>PS: Apply symmetry
            PS->>PS: processPointShape(pt)
            
            loop For brush pixels
                PS->>Ink: inkHline(x1, y, x2)
                Ink->>Img: Blend pixels
            end
        end
    end
    
    User->>TLM: releaseButton(pointer)
    TLM->>Ctrl: releaseButton(pt)
    TLM->>TLM: doLoopStep(true)
    TLM->>Inter: fillStroke() [if filled]
```

Sources: [src/app/tools/tool_loop_manager.cpp:212-295]()

## Component Selection in ToolLoopImpl

The `ToolLoopBase` constructor demonstrates how components are selected and configured:

```mermaid
graph TB
    ToolParams["ToolLoopParams<br/>tool, ink, controller, brush"]
    
    GetComponents["Get tool components:<br/>pointShape = tool->getPointShape(button)<br/>intertwine = tool->getIntertwine(button)<br/>controller = params.controller"]
    
    TileCheck{"isTilemapMode()"}
    AdjustPS["Use TilePointShape<br/>instead of regular"]
    
    TraceCheck{"tracePolicy == Accumulate?"}
    FreehandCheck{"controller->isFreehand()?"}
    SelectInter["Select Intertwine:<br/>AsLines, AsPixelPerfect, None"]
    
    DynamicsCheck{"Has dynamics?"}
    GetDynamics["contextBar->getDynamics()"]
    
    SymmetryCheck{"Symmetry enabled?"}
    CreateSym["new Symmetry(mode, xAxis, yAxis)"]
    
    ToolParams --> GetComponents
    GetComponents --> TileCheck
    TileCheck -->|Yes| AdjustPS
    TileCheck -->|No| TraceCheck
    AdjustPS --> TraceCheck
    
    TraceCheck -->|Yes| FreehandCheck
    FreehandCheck -->|Yes| SelectInter
    SelectInter --> DynamicsCheck
    
    DynamicsCheck -->|Yes| GetDynamics
    GetDynamics --> SymmetryCheck
    SymmetryCheck -->|Yes| CreateSym
```

Key selection logic:

1. **Tiles Mode Adjustment** (lines 208-225): Uses `TilePointShape` for tilemap layers
2. **Intertwine Selection** (lines 233-257): Chooses intertwine based on `FreehandAlgorithm` preference
3. **Dynamics Configuration** (lines 227-231): Retrieves dynamics from context bar if applicable
4. **Symmetry Setup** (lines 260-265): Creates symmetry wrapper if enabled
5. **Ink-specific adjustments** (lines 267-278): Disables opacity for certain inks, configures shading

Sources: [src/app/tools/tool_loop_impl.cpp:138-281]()

## Component Configuration by Tool

Common tool configurations:

| Tool | Controller | Intertwine | PointShape | Ink |
|------|-----------|------------|------------|-----|
| Pencil | Freehand | AsLines / AsPixelPerfect | Brush | Paint |
| Line | TwoPoints | AsLines | Brush | Paint |
| Rectangle | TwoPoints | AsRectangles | Brush | Paint |
| Ellipse | TwoPoints | AsEllipses | Brush | Paint |
| Contour | TwoPoints | AsLines | Brush | Paint |
| Polygon | PointByPoint | AsLines | Brush | Paint |
| Magic Wand | OnePoint | None | FloodFill | Selection |
| Paint Bucket | OnePoint | None | FloodFill | Paint |
| Spray | Freehand | None | Spray | Paint |
| Eraser | Freehand | AsLines | Brush | Eraser |
| Blur | Freehand | AsLines | Brush | Blur |
| Marquee | TwoPoints | AsRectangles | Brush | Selection |

Sources: [src/app/tools/tool.cpp](), [src/app/tools/tool_loop_impl.cpp:863-991]()

## Dynamics and Interpolation

Tool components support dynamic brush parameters that vary along the stroke:

### Dynamics System

Stroke points contain dynamic parameters:
- `size`: Brush size (interpolated via `LineData`)
- `angle`: Brush angle (interpolated via `LineData`)  
- `gradient`: Position in gradient (0.0-1.0)
- `pressure`: Stylus pressure input

The `LineData` structure performs interpolation:

| Field | Purpose |
|-------|---------|
| `a, b` | Start and end points of line segment |
| `pt` | Current interpolated point |
| `t` | Interpolation parameter (0.0-1.0) |
| `step` | Increment per pixel |

The `doStep()` method performs linear interpolation:
```
pt.size = (1-t) * a.size + t * b.size
pt.angle = (1-t) * a.angle + t * b.angle
pt.gradient = (1-t) * a.gradient + t * b.gradient
```

Sources: [src/app/tools/intertwine.cpp:30-51](), [src/app/tools/intertwiners.h:20-36]()

### Applying Dynamics

The `ToolLoopManager` adjusts stroke points with dynamics in `adjustPointWithDynamics()`:

1. **Pressure Sensing**: Maps raw pressure to normalized range (0.0-1.0) with thresholds
2. **Velocity Sensing**: Calculates velocity magnitude and normalizes
3. **Size Dynamics**: `size = (1-sensor) * minSize + sensor * maxSize`
4. **Angle Dynamics**: Similar interpolation for angle
5. **Gradient Dynamics**: Sets gradient value for gradient ink

Sensors can be `Static`, `Pressure`, or `Velocity` for each parameter.

Sources: [src/app/tools/tool_loop_manager.cpp:397-464]()

## Trace Policies

Components cooperate based on the `TracePolicy`:

| Policy | Behavior | Used By |
|--------|----------|---------|
| `Accumulate` | Add new pixels to existing | Freehand tools |
| `Last` | Redraw entire stroke each frame | Shape tools (preview) |
| `Overlap` | Copy dst→src after each step | Jumble, Blur |

The policy affects:
- **Intertwine**: `AsLines` skips first pixel when accumulating
- **ToolLoopManager**: Invalidates dst image for `Last` policy
- **Controller**: `LineFreehandController` switches policies

Sources: [src/app/tools/tool_loop_manager.cpp:212-295](), [src/app/tools/intertwiners.h:104-140]()

## Special Cases

### Tilemap Mode

When `isTilemapMode() == true`:
- PointShape switches to `TilePointShape`
- Ink must support tilemap operations
- Grid snapping uses tile boundaries
- Pixel-perfect mode maintains temporary tileset

Sources: [src/app/tools/tool_loop_impl.cpp:208-225]()

### Selection Tools

Selection tools have special behavior:
- Ink type is `SELECTION`
- Don't modify destination image
- Only modify document mask via `setMask()`
- Preview shown with `NEG_BW` blend mode
- Can use `isSelectionToolLoop()` for special handling

Sources: [src/app/tools/tool_loop_impl.cpp:603-621](), [src/app/tools/tool_loop_impl.cpp:770-857]()

### Line Brush Fix

Line brushes (rectangular brushes) require special handling to avoid gaps when drawing at angles. Both `algo_line_perfect` and `algo_line_continuous` have `_with_fix_for_line_brush` variants that add extra pixels at direction changes.

The fix is needed when:
- Brush type is `kLineBrushType`
- Brush size > 1
- Different angles at endpoints, or angle creates gaps

Sources: [src/app/tools/intertwine.cpp:129-144](), [doc/algo.cpp:73-118]()

---

# Page: Drawing Algorithms

# Drawing Algorithms

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/crash/write_document.h
- src/app/tools/controller.h
- src/app/tools/controllers.h
- src/app/tools/intertwine.cpp
- src/app/tools/intertwine.h
- src/app/tools/intertwiners.h
- src/app/tools/tool_loop.h
- src/app/tools/tool_loop_manager.cpp
- src/app/tools/tool_loop_manager.h
- src/app/ui/editor/delayed_mouse_move.cpp
- src/app/ui/editor/delayed_mouse_move.h
- src/app/ui/editor/drawing_state.cpp
- src/app/ui/editor/drawing_state.h
- src/app/ui/editor/tool_loop_impl.cpp
- src/app/ui/editor/tool_loop_impl.h
- src/doc/algo.cpp
- src/doc/algo.h
- src/doc/image_io.cpp
- src/doc/image_io.h

</details>



## Purpose and Scope

This document describes the low-level drawing algorithms used by Aseprite to render geometric primitives (lines, ellipses, splines) on the canvas. These algorithms determine which pixels are painted when drawing strokes, and are used by the Tool Loop system to execute drawing operations.

For information about how tools orchestrate these algorithms during user interaction, see [Tool Loop System](#5.1). For details on how strokes are composed from multiple primitives, see [Tool Components](#5.2).

## Architecture Overview

Aseprite's drawing algorithms follow a **callback-based architecture** where algorithms accept function pointers that are invoked for each pixel or scanline to be drawn. This design decouples the geometric calculation (which pixels to draw) from the rendering operation (how to draw them).

```mermaid
graph TB
    subgraph "Algorithm Layer (doc/algo.cpp)"
        AlgoLine["algo_line_perfect()<br/>algo_line_continuous()"]
        AlgoEllipse["algo_ellipse()<br/>algo_ellipsefill()"]
        AlgoSpline["algo_spline()"]
    end
    
    subgraph "Callback Types (doc/algo.h)"
        AlgoPixel["AlgoPixel<br/>void(*)(int x, int y, void* data)"]
        AlgoHLine["AlgoHLine<br/>void(*)(int x1, int y, int x2, void* data)"]
        AlgoLineFunc["AlgoLine<br/>void(*)(int x1, int y1, int x2, int y2, void* data)"]
    end
    
    subgraph "Integration Layer (app/tools/intertwine.cpp)"
        doPointshapePoint["Intertwine::doPointshapePoint()"]
        doPointshapeHline["Intertwine::doPointshapeHline()"]
        doPointshapeLine["Intertwine::doPointshapeLine()"]
    end
    
    subgraph "Tool Layer (app/tools/intertwiners.h)"
        IntertwineAsLines["IntertwineAsLines::joinStroke()"]
        IntertwineAsEllipses["IntertwineAsEllipses::joinStroke()"]
        IntertwineAsBezier["IntertwineAsBezier::joinStroke()"]
    end
    
    AlgoLine -->|calls| AlgoPixel
    AlgoEllipse -->|calls| AlgoPixel
    AlgoEllipse -->|calls| AlgoHLine
    AlgoSpline -->|calls| AlgoLineFunc
    
    doPointshapePoint -.implements.-> AlgoPixel
    doPointshapeHline -.implements.-> AlgoHLine
    doPointshapeLine -.implements.-> AlgoLineFunc
    
    IntertwineAsLines -->|uses| AlgoLine
    IntertwineAsEllipses -->|uses| AlgoEllipse
    IntertwineAsBezier -->|uses| AlgoSpline
```

**Sources:** [src/doc/algo.h:1-102](), [src/app/tools/intertwine.h:1-68](), [src/app/tools/intertwiners.h:1-765]()

## Line Drawing Algorithms

### Algorithm Types

Aseprite implements **two distinct line algorithms** with different characteristics:

| Algorithm | Function | Use Case | Characteristics |
|-----------|----------|----------|-----------------|
| **Perfect Line** | `algo_line_perfect()` | Grid-aligned drawing | Predictable, symmetric, works well with grids and tiled mode |
| **Continuous Line** | `algo_line_continuous()` | Freehand drawing | Smooth, continuous strokes across multiple segments |

**Sources:** [src/doc/algo.h:23-49](), [src/doc/algo.cpp:23-144]()

### Perfect Line Algorithm

The perfect line algorithm creates **predictable, symmetric lines** that align well with pixel grids. It uses a modified Bresenham approach where the height or width determines the primary iteration axis.

```mermaid
graph LR
    Start["algo_line_perfect(x1, y1, x2, y2)"]
    
    CheckAxis{"abs(y2-y1) > abs(x2-x1)?"}
    
    IterateY["Iterate over Y-axis<br/>(swap x,y)"]
    IterateX["Iterate over X-axis<br/>(normal)"]
    
    CalcError["Calculate error accumulator<br/>e += h<br/>if e >= w: y += dy, e -= w"]
    
    DrawPixel["Call AlgoPixel callback<br/>for each (x,y)"]
    
    Start --> CheckAxis
    CheckAxis -->|Yes| IterateY
    CheckAxis -->|No| IterateX
    IterateY --> CalcError
    IterateX --> CalcError
    CalcError --> DrawPixel
```

Key implementation details from [src/doc/algo.cpp:23-65]():

- **Line 29-35**: Swaps axes if height > width to ensure consistent stepping
- **Line 37-41**: Calculates width, height, and direction vectors
- **Line 43-48**: Initializes error accumulator; moves `x2` one extra pixel to use `!=` operator
- **Line 51-64**: Main loop accumulates error `h/w` per step; when error exceeds width, advances perpendicular axis

**Sources:** [src/doc/algo.cpp:23-65]()

### Continuous Line Algorithm

The continuous line algorithm implements **Bresenham's line algorithm** for smooth, continuous strokes. Based on Alois Zingl's MIT-licensed implementation.

```mermaid
graph LR
    Start["algo_line_continuous(x0, y0, x1, y1)"]
    
    Init["dx = abs(x1-x0), sx = sign(x1-x0)<br/>dy = -abs(y1-y0), sy = sign(y1-y0)<br/>err = dx + dy"]
    
    Loop["Loop forever"]
    
    DrawPixel["Call AlgoPixel(x0, y0)"]
    
    CheckX{"e2 >= dy?"}
    TestXDone{"x0 == x1?"}
    AdvanceX["err += dy<br/>x0 += sx"]
    
    CheckY{"e2 <= dx?"}
    TestYDone{"y0 == y1?"}
    AdvanceY["err += dx<br/>y0 += sy"]
    
    Start --> Init
    Init --> Loop
    Loop --> DrawPixel
    DrawPixel --> CheckX
    CheckX -->|Yes| TestXDone
    TestXDone -->|Yes| End[Break]
    TestXDone -->|No| AdvanceX
    CheckX -->|No| CheckY
    AdvanceX --> CheckY
    CheckY -->|Yes| TestYDone
    TestYDone -->|Yes| End
    TestYDone -->|No| AdvanceY
    AdvanceY --> Loop
```

Key differences from perfect line:

- Uses error value `e2 = 2 * err` for both axis decisions
- Can advance both axes in same iteration
- Produces visually smoother multi-segment strokes

**Sources:** [src/doc/algo.cpp:120-144]()

### Line Brush Fixes

Both algorithms have **specialized versions** (`_with_fix_for_line_brush`) that draw extra pixels at corners to avoid gaps when using line-shaped brushes.

```mermaid
graph TB
    RegularAlgo["Regular line algorithm"]
    FixedAlgo["Line brush fix algorithm"]
    
    CornerDetect{"Perpendicular axis<br/>advanced?"}
    
    ExtraPixel["Draw extra pixel<br/>at (x, y)<br/>before advancing"]
    
    NormalDraw["Draw pixel"]
    
    RegularAlgo --> NormalDraw
    FixedAlgo --> CornerDetect
    CornerDetect -->|Yes| ExtraPixel
    CornerDetect -->|No| NormalDraw
    ExtraPixel --> NormalDraw
```

The fix is applied at [src/doc/algo.cpp:107-116]() for the continuous algorithm and [src/doc/algo.cpp:73-117]() for the perfect algorithm. When the perpendicular axis advances (indicating a corner), an extra pixel is drawn to fill the gap that would otherwise appear with line brushes.

**Sources:** [src/doc/algo.cpp:73-118](), [src/doc/algo.cpp:148-181]()

## Algorithm Selection

The choice between perfect and continuous line algorithms depends on several factors:

```mermaid
graph TD
    Start["Intertwine::getLineAlgo()"]
    
    CheckLineBrush{"Brush type ==<br/>kLineBrushType?"}
    
    CheckAngle{"Angle dynamics<br/>or angle != 0?"}
    
    NeedsFix["needsFixForLineBrush = true"]
    NoFix["needsFixForLineBrush = false"]
    
    CheckModifiers{"SquareAspect modifier<br/>OR<br/>SnapToGrid enabled?"}
    
    UsePerfect["Return algo_line_perfect<br/>(or _with_fix variant)"]
    UseContinuous["Return algo_line_continuous<br/>(or _with_fix variant)"]
    
    Start --> CheckLineBrush
    CheckLineBrush -->|Yes| CheckAngle
    CheckLineBrush -->|No| NoFix
    CheckAngle -->|Yes| NeedsFix
    CheckAngle -->|No| NoFix
    NeedsFix --> CheckModifiers
    NoFix --> CheckModifiers
    CheckModifiers -->|Yes| UsePerfect
    CheckModifiers -->|No| UseContinuous
```

**Selection logic** from [src/app/tools/intertwine.cpp:125-159]():

1. **Line 129-144**: Determines if line brush fix is needed based on brush type, size, and angle
2. **Line 146-152**: Prefers perfect algorithm when:
   - `kSquareAspect` modifier is active (Shift key for angle snapping)
   - Snap to Grid is enabled
3. **Line 153-158**: Otherwise uses continuous algorithm for smooth freehand strokes

**Sources:** [src/app/tools/intertwine.cpp:125-159]()

## Ellipse Algorithms

### Basic Ellipse Drawing

Ellipses are drawn using a modified **midpoint ellipse algorithm** based on Alois Zingl's work. The algorithm supports:

- Outlined ellipses (`algo_ellipse`)
- Filled ellipses (`algo_ellipsefill`)  
- Optional straight horizontal/vertical pixel extensions

```mermaid
graph TB
    Start["algo_ellipse(x0, y0, x1, y1, hPixels, vPixels)"]
    
    Adjust["adjust_ellipse_args()<br/>Condition swapped points<br/>Calculate diameters<br/>Manual adjustments for specific sizes"]
    
    InitBresenham["Initialize Bresenham parameters:<br/>a = width, b = height<br/>dx = 4(1-a)b², dy = 4(b1+1)a²<br/>err = dx + dy + b1·a²"]
    
    MainLoop["Main ellipse loop:<br/>Draw 4 quadrant points<br/>Update error e2 = 2·err<br/>Advance x0/x1 or y0/y1"]
    
    FlatFix["Handle flat ellipse cases<br/>Draw remaining pixels"]
    
    Extensions["Draw straight pixel extensions<br/>(if hPixels > 0 or vPixels > 0)"]
    
    Start --> Adjust
    Adjust --> InitBresenham
    InitBresenham --> MainLoop
    MainLoop --> FlatFix
    FlatFix --> Extensions
```

**Key implementation details:**

- [src/doc/algo.cpp:184-223](): The `adjust_ellipse_args()` function handles coordinate conditioning and calculates straight pixel extensions
- [src/doc/algo.cpp:230-298](): Main ellipse algorithm uses quadrant symmetry to draw 4 pixels per iteration
- [src/doc/algo.cpp:277-297](): Handles edge cases and adds straight pixel extensions for rectangular shapes

**Sources:** [src/doc/algo.cpp:184-298](), [src/doc/algo.cpp:300-352]()

### Rotated Ellipses

For rotated ellipses, Aseprite uses **rational Bezier segments** to approximate the rotation:

```mermaid
graph LR
    Start["draw_rotated_ellipse(cx, cy, a, b, angle)"]
    
    CalcParams["Calculate rotation parameters:<br/>xd = a²<br/>yd = b²<br/>s = sin(angle), c = cos(angle)<br/>zd = (xd - yd) · s"]
    
    CalcBounds["Calculate bounding box<br/>considering rotation"]
    
    DrawRect["draw_rotated_ellipse_rect()<br/>Uses 4 rational Bezier segments"]
    
    BezierSeg["draw_quad_rational_bezier_seg()<br/>Draws each quadrant"]
    
    Start --> CalcParams
    CalcParams --> CalcBounds
    CalcBounds --> DrawRect
    DrawRect --> BezierSeg
```

The implementation at [src/doc/algo.cpp:469-503]() calculates the rotated bounding box and delegates to `draw_rotated_ellipse_rect()`, which uses four rational Bezier curve segments to approximate the rotated ellipse.

**Sources:** [src/doc/algo.cpp:354-503]()

## Spline (Bezier Curve) Algorithm

Aseprite implements **cubic Bezier spline** drawing using a recursive subdivision approach:

```mermaid
graph TB
    Start["algo_spline(x0, y0, x1, y1, x2, y2, x3, y3)"]
    
    CalcParams["Calculate control points<br/>and curve parameters"]
    
    CheckFlat{"Curve is flat enough?<br/>(maxDist <= tolerance)"}
    
    Subdivide["Subdivide curve:<br/>Calculate midpoint<br/>Recursively draw<br/>two half-curves"]
    
    DrawLine["Draw line segment<br/>from p0 to p3<br/>(base case)"]
    
    Start --> CalcParams
    CalcParams --> CheckFlat
    CheckFlat -->|No| Subdivide
    CheckFlat -->|Yes| DrawLine
    Subdivide --> Start
```

The implementation at [src/doc/algo.cpp:505-622]() uses adaptive subdivision: it recursively splits the curve into smaller segments until each segment is approximately linear (within a tolerance threshold), then draws lines between the subdivision points.

**Sources:** [src/doc/algo.cpp:505-622]()

## Integration with Tool System

### Callback Functions

The `Intertwine` class provides callback implementations that connect low-level algorithms to the tool system:

| Callback | Signature | Purpose |
|----------|-----------|---------|
| `doPointshapePoint` | `(int x, int y, ToolLoop*)` | Draw a single point with current brush |
| `doPointshapeHline` | `(int x1, int y, int x2, ToolLoop*)` | Draw horizontal line for fill operations |
| `doPointshapeLine` | `(Stroke::Pt a, Stroke::Pt b, ToolLoop*)` | Draw line with dynamics (size, angle, gradient) |

**Sources:** [src/app/tools/intertwine.cpp:86-122](), [src/app/tools/intertwine.h:41-63]()

### Dynamic Parameters

The `LineData` structure tracks **interpolated parameters** along line segments:

```mermaid
graph LR
    Start["LineData(loop, pointA, pointB)"]
    
    CalcSteps["steps = max(abs(dx), abs(dy)) + 1<br/>step = 1.0 / steps"]
    
    Interpolate["For each pixel:<br/>t += step<br/>ti = 1 - t<br/>size = ti·a.size + t·b.size<br/>angle = ti·a.angle + t·b.angle<br/>gradient = ti·a.gradient + t·b.gradient"]
    
    Apply["Call doPointshapeStrokePt()<br/>with interpolated parameters"]
    
    Start --> CalcSteps
    CalcSteps --> Interpolate
    Interpolate --> Apply
```

Implementation at [src/app/tools/intertwine.cpp:30-51]() handles linear interpolation of brush parameters (size, angle, gradient) across the stroke, enabling dynamic brush effects.

**Sources:** [src/app/tools/intertwine.cpp:30-51](), [src/app/tools/intertwine.h:41-47]()

### Intertwiner Usage Example

The `IntertwineAsLines` class demonstrates how algorithms are invoked:

```mermaid
graph TB
    JoinStroke["IntertwineAsLines::joinStroke()"]
    
    SinglePoint{"stroke.size == 1?"}
    
    DrawPoint["doPointshapeStrokePt(stroke[0])"]
    
    MultiPoint["Iterate consecutive points:<br/>for c = 0 to size-2"]
    
    GetAlgo["getLineAlgo(loop, stroke[c], stroke[c+1])"]
    
    PrepareLineData["LineData(loop, stroke[c], stroke[c+1])"]
    
    CallAlgo["lineAlgo(x1, y1, x2, y2,<br/>lineData,<br/>addPointsWithoutDuplicatingLastOne)"]
    
    DrawResult["Draw all points in pts"]
    
    JoinStroke --> SinglePoint
    SinglePoint -->|Yes| DrawPoint
    SinglePoint -->|No| MultiPoint
    MultiPoint --> GetAlgo
    GetAlgo --> PrepareLineData
    PrepareLineData --> CallAlgo
    CallAlgo --> DrawResult
```

**Sources:** [src/app/tools/intertwiners.h:83-140]()

## Special Cases

### Pixel-Perfect Mode

The `IntertwineAsPixelPerfect` intertwiner removes corner pixels to create clean L-shaped corners:

- Detects points where `(x[i-1], y[i-1])` and `(x[i+1], y[i+1])` form an L-shape with `(x[i], y[i])`
- Erases the middle point if it's redundant
- Maintains saved image areas to restore when removing points

Implementation at [src/app/tools/intertwiners.h:446-763]() includes special handling for tilemaps in manual mode.

**Sources:** [src/app/tools/intertwiners.h:446-763]()

### Symmetry Support

All drawing operations support symmetry transformation via `doPointshapeStrokePt()`:

```mermaid
graph TB
    Transform["doPointshapeStrokePt(pt, loop)"]
    
    CheckSym{"loop->getSymmetry()<br/>!= nullptr?"}
    
    GenStrokes["symmetry->generateStrokes()<br/>Create strokes for all<br/>symmetry axes"]
    
    DrawSym["For each symmetric stroke:<br/>doTransformPoint()"]
    
    DrawDirect["doTransformPoint(pt, loop)"]
    
    Transform --> CheckSym
    CheckSym -->|Yes| GenStrokes
    CheckSym -->|No| DrawDirect
    GenStrokes --> DrawSym
```

Implementation at [src/app/tools/intertwine.cpp:58-83]() converts points to sprite coordinates, applies symmetry transformations, and draws each symmetric copy.

**Sources:** [src/app/tools/intertwine.cpp:58-83]()

---

# Page: Brush System

# Brush System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/app_brushes.cpp
- src/app/app_brushes.h
- src/app/commands/filters/cels_target.h
- src/app/commands/filters/filter_target_buttons.cpp
- src/app/commands/filters/filter_target_buttons.h
- src/app/ui/brush_popup.cpp
- src/app/ui/brush_popup.h
- src/app/ui/button_set.cpp
- src/app/ui/button_set.h
- src/app/ui/context_bar.cpp
- src/app/ui/context_bar.h
- src/app/ui/timeline/ani_controls.cpp
- src/app/xml_document.cpp
- src/app/xml_document.h

</details>



The Brush System in Aseprite manages the collection of available brushes, both standard (built-in) and custom (user-defined). It handles brush storage, persistence to XML files, and provides UI components for brush selection. The system allows users to save their favorite brush configurations including not just brush shape and size, but also associated settings like colors, ink type, and opacity.

## Overview

The Brush System consists of several key components:

1. **AppBrushes**: Manages the collection of standard and custom brushes
2. **BrushSlot**: Stores individual brush configurations with flags indicating which properties to apply
3. **BrushPopup**: UI component for displaying and selecting brushes
4. **XML Persistence**: Saves/loads custom brushes to user configuration files

Diagram: Brush System Architecture

```mermaid
flowchart TD
    subgraph "Brush Management"
        AppBrushes["AppBrushes"]
        StandardBrushes["m_standard<br/>doc::Brushes (3 brushes)"]
        CustomSlots["m_slots<br/>BrushSlots (vector)"]
    end

    subgraph "Storage"
        BrushSlot["BrushSlot"]
        BrushRef["BrushRef (doc::Brush)"]
        Flags["BrushSlot::Flags"]
    end

    subgraph "UI Components"
        BrushPopup["BrushPopup<br/>PopupWindow"]
        BrushTypeField["ContextBar::BrushTypeField"]
        ButtonSet["ButtonSet<br/>m_standardBrushes<br/>m_customBrushes"]
    end

    subgraph "Persistence"
        XMLFile["user.aseprite-brushes"]
        LoadSave["load() / save()"]
    end

    AppBrushes --> StandardBrushes
    AppBrushes --> CustomSlots
    CustomSlots --> BrushSlot
    BrushSlot --> BrushRef
    BrushSlot --> Flags
    
    BrushTypeField --> BrushPopup
    BrushPopup --> ButtonSet
    BrushPopup --> AppBrushes
    
    AppBrushes --> LoadSave
    LoadSave --> XMLFile
```

Sources: [src/app/app_brushes.h:21-59](), [src/app/app_brushes.cpp:182-201](), [src/app/ui/brush_popup.h:19-36](), [src/app/ui/context_bar.cpp:157-253]()

## AppBrushes - Brush Management

The `AppBrushes` class is the central manager for all brushes in Aseprite. It maintains two separate collections:

1. **Standard Brushes** (`m_standard`): Three built-in brush types
2. **Custom Brush Slots** (`m_slots`): User-created brush configurations

Diagram: AppBrushes Class Structure

```mermaid
classDiagram
    class AppBrushes {
        -doc::Brushes m_standard
        -BrushSlots m_slots
        -string m_userBrushesFilename
        +slot_id addBrushSlot(BrushSlot)
        +void removeBrushSlot(slot_id)
        +void removeAllBrushSlots()
        +bool hasBrushSlot(slot_id)
        +BrushSlot getBrushSlot(slot_id)
        +void setBrushSlot(slot_id, BrushSlot)
        +void lockBrushSlot(slot_id)
        +void unlockBrushSlot(slot_id)
        +bool isBrushSlotLocked(slot_id)
        +getStandardBrushes() Brushes
        +getBrushSlots() BrushSlots
        -void init()
        -void load(string)
        -void save(string)
    }
    
    class BrushSlots {
        <<typedef vector~BrushSlot~>>
    }
    
    AppBrushes --> BrushSlots
    AppBrushes --> "obs::signal" : ItemsChange
```

### Key Methods

| Method | Purpose |
|--------|---------|
| `addBrushSlot()` | Adds a custom brush, returns slot ID (1-based index) |
| `removeBrushSlot()` | Removes a brush slot, erases trailing empty slots |
| `getBrushSlot()` | Retrieves brush configuration for given slot |
| `lockBrushSlot()` | Marks a slot as locked (persistent) |
| `isBrushSlotLocked()` | Checks if a slot is locked |

The class emits an `ItemsChange` signal whenever the brush collection changes, allowing UI components to update accordingly.

Sources: [src/app/app_brushes.h:21-59](), [src/app/app_brushes.cpp:182-296]()

## BrushSlot - Brush Storage

A `BrushSlot` represents a stored brush configuration. It can contain a brush and associated settings like colors, ink type, opacity, and more. Importantly, each property is optional - flags determine which properties should be applied when the slot is activated.

### BrushSlot Flags

The flags system allows selective application of brush properties:

| Flag | Property |
|------|----------|
| `BrushType` | Brush type (circle, square, line, image) |
| `BrushSize` | Brush diameter in pixels |
| `BrushAngle` | Brush rotation angle |
| `FgColor` | Foreground color |
| `BgColor` | Background color |
| `ImageColor` | Use image colors for image brushes |
| `InkType` | Ink type (simple, alpha compositing, etc.) |
| `InkOpacity` | Opacity value (0-255) |
| `Shade` | Shade/gradient for shading ink |
| `PixelPerfect` | Pixel-perfect mode flag |
| `Locked` | Slot is persistent (saved to XML) |

When a brush slot is activated via `ContextBar::setActiveBrushBySlot()`, only the properties with corresponding flags set are applied to the active tool's preferences.

Diagram: BrushSlot Flag Usage

```mermaid
flowchart LR
    BrushSlot["BrushSlot"] --> Flags["flags()"]
    Flags --> Check{"Check each flag"}
    
    Check -->|"BrushType set"| ApplyType["Apply brush type"]
    Check -->|"BrushSize set"| ApplySize["Apply brush size"]
    Check -->|"FgColor set"| ApplyFg["Apply fg color"]
    Check -->|"InkType set"| ApplyInk["Apply ink type"]
    Check -->|"etc."|ApplyOther["..."]
    
    ApplyType --> ToolPref["Tool Preferences"]
    ApplySize --> ToolPref
    ApplyFg --> ToolPref
    ApplyInk --> ToolPref
    ApplyOther --> ToolPref
```

Sources: [src/app/app_brushes.cpp:298-426](), [src/app/ui/context_bar.cpp:143-253]()

## Standard Brushes

The three standard brushes are initialized in `AppBrushes::init()`:

```cpp
m_standard[0] = BrushRef(new Brush(kCircleBrushType, 7, 0));
m_standard[1] = BrushRef(new Brush(kSquareBrushType, 7, 0));
m_standard[2] = BrushRef(new Brush(kLineBrushType, 7, 44));
```

These brushes are always available and cannot be modified or deleted. They appear at the top of the `BrushPopup` interface.

| Index | Type | Size | Angle |
|-------|------|------|-------|
| 0 | Circle | 7px | 0° |
| 1 | Square | 7px | 0° |
| 2 | Line | 7px | 44° |

Sources: [src/app/app_brushes.cpp:302-306]()

## Custom Brush Slots

Custom brush slots are user-created configurations stored in the `m_slots` vector. Users can create custom slots by:

1. Configuring desired brush settings in the Context Bar
2. Clicking the "+" button in the BrushPopup
3. The current configuration is captured via `ContextBar::createBrushSlotFromPreferences()`

### Slot Management

Slots are identified by a 1-based slot ID (`slot_id` typedef for `int`). The system manages slots efficiently:

- Empty slots can be reused when adding new brushes
- Removing a slot marks it as empty
- Trailing empty slots are automatically pruned
- Locked slots persist across sessions via XML

Diagram: Slot Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Empty
    Empty --> Unlocked : addBrushSlot()
    Unlocked --> Locked : lockBrushSlot()
    Locked --> Unlocked : unlockBrushSlot()
    Unlocked --> Empty : removeBrushSlot()
    Locked --> Empty : removeBrushSlot()
    Empty --> [*] : Trailing slots pruned
    
    note right of Locked
        Saved to XML
        Persists across sessions
    end note
```

Sources: [src/app/app_brushes.cpp:210-296](), [src/app/ui/brush_popup.cpp:241-249]()

## BrushPopup - UI Component

The `BrushPopup` class provides the user interface for selecting brushes. It displays both standard and custom brushes in a popup window.

Diagram: BrushPopup Structure

```mermaid
classDiagram
    class BrushPopup {
        -ui::VBox m_box
        -ButtonSet m_standardBrushes
        -ButtonSet* m_customBrushes
        +BrushPopup()
        +void setBrush(Brush*)
        +void regenerate(Display*, Point)
        +static createSurfaceForBrush(BrushRef, bool) SurfaceRef
        -void onBrushChanges()
    }
    
    class SelectBrushItem {
        -BrushSlot m_brush
        -int m_slot
        -void onClick()
    }
    
    class BrushShortcutItem {
        -int m_slot
        -void onClick()
    }
    
    class BrushOptionsItem {
        -BrushPopup* m_popup
        -int m_slot
        -void onClick()
    }
    
    class NewCustomBrushItem {
        -void onClick()
    }
    
    BrushPopup --> ButtonSet : contains
    ButtonSet --> SelectBrushItem : items
    ButtonSet --> BrushShortcutItem : items
    ButtonSet --> BrushOptionsItem : items
    ButtonSet --> NewCustomBrushItem : items
```

### Layout Structure

The popup is organized as follows:

1. **Standard Brushes Row**: 3 columns showing circle, square, and line brushes
2. **Separator**: Horizontal line
3. **Custom Brushes Grid**: 3 columns per row
   - Column 1: Brush preview (SelectBrushItem)
   - Column 2: Keyboard shortcut text (BrushShortcutItem)
   - Column 3: Options menu button (BrushOptionsItem)
4. **New Brush Row**: Spans 2 columns with "+" button and options

### Brush Item Types

| Item Class | Purpose | Actions |
|------------|---------|---------|
| `SelectBrushItem` | Displays brush preview, selects on click | Calls `setActiveBrushBySlot()` |
| `BrushShortcutItem` | Shows keyboard shortcut | Opens keyboard shortcuts dialog |
| `BrushOptionsItem` | Gear icon for options | Opens menu for save/lock/delete |
| `NewCustomBrushItem` | "+" button to add brush | Adds current config as new slot |

Sources: [src/app/ui/brush_popup.cpp:355-467](), [src/app/ui/brush_popup.h:19-36]()

### Brush Surface Generation

The static method `BrushPopup::createSurfaceForBrush()` generates visual representations of brushes for display in the UI. It:

1. Limits brush size to 9x9 pixels maximum for display
2. Converts brush image to a surface using current palette
3. Applies GUI scaling
4. Returns an `os::SurfaceRef` for rendering

Sources: [src/app/ui/brush_popup.cpp:469-524]()

## XML Persistence

Custom brush slots are persisted to an XML file at `user.aseprite-brushes` in the user's configuration directory. Only locked slots are saved.

### XML Structure

Each brush slot is saved as a `<brush>` element with the following optional children:

Diagram: XML Brush Element Structure

```mermaid
flowchart TD
    BrushElem["&lt;brush&gt;"]
    BrushElem --> Attrs["Attributes:<br/>type, size, angle,<br/>imagecolor"]
    BrushElem --> Image["&lt;image&gt;<br/>Base64 encoded<br/>pixel data"]
    BrushElem --> Mask["&lt;mask&gt;<br/>Base64 encoded<br/>mask bitmap"]
    BrushElem --> FgColor["&lt;fgcolor&gt;<br/>Color string"]
    BrushElem --> BgColor["&lt;bgcolor&gt;<br/>Color string"]
    BrushElem --> InkType["&lt;inktype&gt;<br/>Ink type ID"]
    BrushElem --> InkOpacity["&lt;inkopacity&gt;<br/>0-255"]
    BrushElem --> Shade["&lt;shade&gt;<br/>Shade string"]
    BrushElem --> PixelPerfect["&lt;pixelperfect&gt;<br/>true/false"]
```

### Image Encoding

Brush images are encoded in XML using Base64. The format varies by pixel format:

| Format | Encoding |
|--------|----------|
| RGBA | 4 bytes per pixel: R, G, B, A |
| Grayscale | 2 bytes per pixel: V, A |
| Indexed | 1 byte per pixel: index |
| Bitmap | 1 byte per pixel: 0 or 1 |

### Load/Save Process

Diagram: XML Persistence Flow

```mermaid
sequenceDiagram
    participant App as Application
    participant AB as AppBrushes
    participant XML as XMLDocument
    participant File as user.aseprite-brushes
    
    Note over App,File: Initialization
    App->>AB: Constructor
    AB->>AB: init()
    AB->>File: Check if exists
    alt File exists
        AB->>XML: open_xml(filename)
        XML->>File: Load and parse
        XML-->>AB: XMLDocument
        AB->>AB: Parse &lt;brush&gt; elements
        AB->>AB: Populate m_slots
    end
    
    Note over App,File: Shutdown
    App->>AB: Destructor
    AB->>XML: Create XMLDocument
    AB->>AB: Iterate m_slots
    loop For each locked slot
        AB->>XML: Add &lt;brush&gt; element
        AB->>XML: Write attributes
        AB->>XML: Encode and write images
    end
    AB->>XML: save_xml(doc, filename)
    XML->>File: Write to disk
```

Sources: [src/app/app_brushes.cpp:320-429](), [src/app/app_brushes.cpp:432-518](), [src/app/app_brushes.cpp:38-179]()

## Integration with Context Bar

The Context Bar integrates the brush system through the `BrushTypeField` class, which displays the current brush and opens the `BrushPopup` when clicked.

Diagram: Context Bar Brush Integration

```mermaid
flowchart LR
    ContextBar["ContextBar"] --> BrushTypeField["BrushTypeField<br/>(ButtonSet)"]
    BrushTypeField --> BrushIcon["Brush Icon<br/>(SkinPart)"]
    BrushTypeField --> BrushPopup["BrushPopup"]
    
    BrushTypeField --> Click{"User clicks"}
    Click --> SwitchPopup["switchPopup()"]
    SwitchPopup --> Open["openPopup()"]
    SwitchPopup --> Close["closePopup()"]
    
    Open --> Regenerate["regenerate()<br/>Rebuild custom brushes"]
    Open --> ShowPopup["Show popup window"]
    
    BrushPopup --> SelectBrush["User selects brush"]
    SelectBrush --> SetActive["setActiveBrushBySlot()"]
    SetActive --> UpdateIcon["updateBrush()"]
    UpdateIcon --> BrushIcon
```

### Key Methods in ContextBar

| Method | Purpose |
|--------|---------|
| `setActiveBrush(BrushRef)` | Sets the active brush directly |
| `setActiveBrushBySlot(Tool*, int)` | Activates a brush slot, applying its flags |
| `activeBrush(Tool*, Ink*)` | Returns the current active brush |
| `createBrushSlotFromPreferences()` | Captures current settings as a BrushSlot |
| `discardActiveBrush()` | Reverts to default brush |

### Brush Type Field

The `BrushTypeField` displays a visual preview of the current brush. It updates the icon whenever:
- The active tool changes
- The brush size changes
- The brush angle changes
- A different brush slot is selected

Sources: [src/app/ui/context_bar.cpp:157-253](), [src/app/ui/context_bar.h:79-82]()

## Brush Slot Parameters

When saving or configuring a brush slot, users can choose which properties to include via the Brush Slot Parameters dialog. This is shown when clicking the gear icon next to a custom brush.

### Configurable Parameters

The dialog presents checkboxes for each property:

| Parameter | Effect When Enabled |
|-----------|---------------------|
| Brush Type | Switching to this slot changes brush type |
| Brush Size | Switching to this slot changes brush size |
| Brush Angle | Switching to this slot changes brush angle |
| Foreground Color | Switching to this slot changes foreground color |
| Background Color | Switching to this slot changes background color |
| Image Color | For image brushes, use stored image colors |
| Ink Type | Switching to this slot changes ink type |
| Ink Opacity | Switching to this slot changes opacity |
| Shade | Switching to this slot changes shade gradient |
| Pixel Perfect | Switching to this slot changes pixel perfect mode |

Users can create specialized slots. For example:
- A slot that only changes the foreground color
- A slot that changes brush size and angle but not type
- A slot that only toggles pixel perfect mode

The flags are stored with the brush slot and respected when the slot is activated.

Sources: [src/app/ui/brush_popup.cpp:153-238](), [src/app/ui/brush_popup.cpp:293-350]()

## Keyboard Shortcuts

Custom brush slots support keyboard shortcuts for quick access. The `BrushShortcutItem` displays the current shortcut for each slot in the popup.

When clicking on the shortcut text, the keyboard shortcuts dialog opens, filtered to the relevant brush slot command. The command format is:

```
ChangeBrush change=custom slot=N
```

Where `N` is the 1-based slot number.

Shortcuts are managed through the `KeyboardShortcuts` system and persist across sessions in the keyboard shortcuts configuration file.

Sources: [src/app/ui/brush_popup.cpp:127-151](), [src/app/ui/brush_popup.cpp:428-436]()

## Preferences and Configuration

User preferences significantly affect the brush preview behavior. The key preferences include:

| Preference | Effect on Preview |
|------------|------------------|
| `cursor.brushPreview` | Controls type of preview (none, edges, full, fullall, fullnedges) |
| `cursor.paintingCursorType` | Simple crosshair vs complex preview |
| `cursor.cursorColor` | Color used for cursor rendering |
| `cursor.snapToGrid` | Affects cursor positioning |
| `show.brushPreview` | Can disable brush preview entirely |

The preferences are checked in the `show()` method to determine which preview types to enable.

Sources: [src/app/ui/editor/brush_preview.cpp:242-266]()

## Performance Considerations

The Brush Preview system employs several optimizations:

1. **Cursor Caching**: Frequently used cursors are cached to avoid regeneration
2. **Clipping Regions**: Updates only necessary parts of the screen
3. **Conditional Preview Types**: Only creates the preview components needed
4. **Smart Redraw**: Only redraws when necessary

Memory usage is primarily determined by:
- Size of the cursor caches (constant)
- Size of the preview area (varies with brush size)
- Complexity of the brush (image brushes use more memory)

Sources: [src/app/ui/editor/brush_preview.cpp:61-87](). [src/app/ui/editor/brush_preview.cpp:163-166]()

## Key Methods

The most important methods in the `BrushPreview` class are:

| Method | Purpose |
|--------|---------|
| `show(gfx::Point screenPos)` | Displays the brush preview at the given screen position |
| `hide()` | Removes the brush preview from the screen |
| `redraw()` | Updates the brush preview (calls hide() then show()) |
| `discardBrushPreview()` | Removes ExtraCel without full cleanup |
| `createBoundaries()` | Generates brush boundary visuals |
| `createCrosshairCursor()` | Creates and potentially caches crosshair cursors |
| `createUILayer()` | Sets up the UI layer for drawing boundaries |

Sources: [src/app/ui/editor/brush_preview.cpp:151-583](). [src/app/ui/editor/brush_preview.h:82-107]()

## Helper Class: HideBrushPreview

The system includes a helpful RAII-style class `HideBrushPreview` that temporarily hides a brush preview and restores it upon destruction:

```cpp
// Example usage:
{
  HideBrushPreview hide(myBrushPreview);
  // Brush preview is hidden
  // Do something that shouldn't show the brush
} // Preview is automatically restored here
```

This is useful in operations that need to temporarily hide the brush preview, such as taking screenshots or performing rendering operations.

Sources: [src/app/ui/editor/brush_preview.h:146-167]()

---

# Page: Pixel Movement and Transformation

# Pixel Movement and Transformation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/app/ui/editor/editor.cpp
- src/app/ui/editor/editor.h
- src/app/ui/editor/editor_state.h
- src/app/ui/editor/moving_pixels_state.cpp
- src/app/ui/editor/moving_pixels_state.h
- src/app/ui/editor/pixels_movement.cpp
- src/app/ui/editor/pixels_movement.h
- src/app/ui/editor/standby_state.cpp
- src/app/ui/editor/standby_state.h

</details>



## Purpose and Scope

This document describes the pixel movement and transformation system, which handles interactive manipulation of selected pixels or clipboard content in the sprite editor. This includes moving, scaling, rotating, skewing, and flipping image regions. The system provides real-time preview, undo/redo support, and can operate on multiple cels simultaneously.

For information about the selection tools that create the mask boundaries, see [Selection and Clipboard](#5.6). For details about the drawing tool loop that renders strokes, see [Tool Loop System](#5.1).

**Sources:** [src/app/ui/editor/pixels_movement.h:1-249](), [src/app/ui/editor/moving_pixels_state.h:1-139]()

---

## System Architecture

The pixel movement system consists of two primary components that work together to provide interactive transformations:

### Core Components

```mermaid
graph TB
    subgraph "Editor State Layer"
        StandbyState["StandbyState"]
        MovingPixelsState["MovingPixelsState<br/>(EditorState)"]
    end
    
    subgraph "Transformation Engine"
        PixelsMovement["PixelsMovement<br/>Transform Helper"]
        Transformation["Transformation<br/>Matrix & Bounds"]
        InnerCmds["InnerCmd Vector<br/>Operation Replay"]
    end
    
    subgraph "Document Layer"
        ExtraCel["ExtraCel<br/>Preview Layer"]
        Mask["Mask<br/>Selection Bounds"]
        Image["Image<br/>Pixel Data"]
        Tx["Tx<br/>Transaction"]
    end
    
    subgraph "UI Components"
        Editor["Editor"]
        ContextBar["ContextBar<br/>Transform Controls"]
        TransformHandles["TransformHandles<br/>Interactive Handles"]
    end
    
    StandbyState -->|"user starts drag"| MovingPixelsState
    MovingPixelsState -->|"creates & manages"| PixelsMovement
    PixelsMovement -->|"uses"| Transformation
    PixelsMovement -->|"records"| InnerCmds
    PixelsMovement -->|"renders to"| ExtraCel
    PixelsMovement -->|"reads"| Mask
    PixelsMovement -->|"transforms"| Image
    PixelsMovement -->|"commits via"| Tx
    
    MovingPixelsState -->|"displays in"| Editor
    MovingPixelsState -->|"updates"| ContextBar
    MovingPixelsState -->|"uses for interaction"| TransformHandles
    
    Editor -->|"shows"| ExtraCel
```

**Diagram: High-Level Architecture of Pixel Movement System**

`PixelsMovement` is the core engine that performs transformations, manages the preview, and handles transaction commits. `MovingPixelsState` is the interactive editor state that translates user input into transformation operations.

**Sources:** [src/app/ui/editor/pixels_movement.h:45-235](), [src/app/ui/editor/moving_pixels_state.h:31-134](), [src/app/ui/editor/standby_state.cpp:695-774]()

---

## PixelsMovement Class

`PixelsMovement` is the core helper class that manages the transformation lifecycle. It is created when the user begins transforming pixels and destroyed when the transformation is committed or discarded.

### Initialization

```mermaid
sequenceDiagram
    participant User
    participant StandbyState
    participant Site
    participant PixelsMovement
    participant Doc
    
    User->>StandbyState: Click and drag selection
    StandbyState->>Site: new_image_from_mask()
    Site-->>StandbyState: tmpImage
    StandbyState->>PixelsMovement: new PixelsMovement(context, site, tmpImage, mask, "Transformation")
    PixelsMovement->>PixelsMovement: Initialize Transformation from mask bounds
    PixelsMovement->>PixelsMovement: Create ExtraCel for preview
    PixelsMovement->>Doc: setTransformation(currentData)
    PixelsMovement->>PixelsMovement: redrawExtraImage()
    PixelsMovement->>PixelsMovement: redrawCurrentMask()
```

**Diagram: PixelsMovement Initialization Sequence**

**Sources:** [src/app/ui/editor/pixels_movement.cpp:110-169](), [src/app/ui/editor/standby_state.cpp:723-761]()

### Key Responsibilities

| Responsibility | Methods | Description |
|---------------|---------|-------------|
| **Transformation Management** | `setTransformation()`, `getTransformation()` | Maintains the current transformation state (bounds, angle, pivot, skew) |
| **Interactive Manipulation** | `catchImage()`, `catchImageAgain()`, `moveImage()`, `dropImageTemporarily()`, `dropImage()` | Handles the drag-drop lifecycle |
| **Operation Recording** | `flipImage()`, `rotate()`, `shift()` | Records operations as `InnerCmd` for replay |
| **Preview Rendering** | `redrawExtraImage()`, `redrawCurrentMask()` | Updates the ExtraCel with transformed pixels |
| **Transaction Management** | `cutMask()`, `copyMask()`, `stampImage()`, `discardImage()` | Manages undo/redo via `Tx` |
| **Multi-Cel Support** | `editMultipleCels()`, `getEditableCels()`, `gotoFrame()` | Handles transformations across multiple cels |

**Sources:** [src/app/ui/editor/pixels_movement.h:51-235](), [src/app/ui/editor/pixels_movement.cpp:110-1166]()

### Drag Lifecycle

The drag lifecycle tracks the state of interactive manipulation:

1. **Catch Image** (`catchImage()` or `catchImageAgain()`): User presses mouse button on a handle or selection
2. **Dragging** (`isDragging()` returns true): User moves mouse while button is pressed; `moveImage()` is called repeatedly
3. **Drop Temporarily** (`dropImageTemporarily()`): User releases mouse button; image stays in new position but uncommitted
4. **Re-catch** (Optional): User can grab the image again to continue transforming
5. **Drop Image** (`dropImage()`): Final commit to document via transaction
6. **Discard Image** (`discardImage()`): Cancel the transformation

**Sources:** [src/app/ui/editor/pixels_movement.h:90-108](), [src/app/ui/editor/pixels_movement.cpp:346-364]()

---

## MovingPixelsState Class

`MovingPixelsState` is an `EditorState` that provides the interactive user interface for pixel transformations. It bridges user input (mouse, keyboard) to `PixelsMovement` operations.

### State Lifecycle

```mermaid
stateDiagram-v2
    [*] --> StandbyState
    
    StandbyState --> MovingPixelsState: User drags selection<br/>or transformation handle
    
    MovingPixelsState --> MovingPixelsState: Mouse move /<br/>Transform image
    
    MovingPixelsState --> ScrollingState: User scrolls<br/>(temporal state)
    ScrollingState --> MovingPixelsState: Scroll complete
    
    MovingPixelsState --> StandbyState: dropPixels()<br/>Commit transformation
    
    MovingPixelsState --> StandbyState: discardImage()<br/>Cancel transformation
    
    StandbyState --> [*]
```

**Diagram: MovingPixelsState Lifecycle**

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:63-140](), [src/app/ui/editor/moving_pixels_state.cpp:199-248]()

### Mouse Interaction Handling

The state processes mouse events to manipulate the transformation:

| Event | Handler | Behavior |
|-------|---------|----------|
| **Mouse Down** | `onMouseDown()` | Checks for handle hit, re-catches image if over selection, or drops pixels if outside |
| **Mouse Up** | `onMouseUp()` | Calls `dropImageTemporarily()` to commit current position temporarily |
| **Mouse Move** | `onMouseMove()` + `onCommitMouseMove()` | Uses `DelayedMouseMove` for smooth updates; calls `moveImage()` with modifiers |
| **Set Cursor** | `onSetCursor()` | Shows move cursor when dragging, otherwise delegates to `StandbyState` |

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:277-395](), [src/app/ui/editor/moving_pixels_state.cpp:397-445]()

### Keyboard Modifiers

Keyboard modifiers change the behavior of transformations during dragging:

```mermaid
graph LR
    KeyAction["KeyAction Flags"]
    
    SnapToGrid["SnapToGrid<br/>Snap to grid"]
    AngleSnap["AngleSnap<br/>Snap rotation angle"]
    MaintainAspectRatio["MaintainAspectRatio<br/>Constrain proportions"]
    ScaleFromCenter["ScaleFromCenter<br/>Scale from pivot"]
    LockAxis["LockAxis<br/>Constrain to X or Y"]
    FineControl["FineControl<br/>Sub-pixel precision"]
    
    KeyAction --> SnapToGrid
    KeyAction --> AngleSnap
    KeyAction --> MaintainAspectRatio
    KeyAction --> ScaleFromCenter
    KeyAction --> LockAxis
    KeyAction --> FineControl
    
    SnapToGrid -.->|"applied in"| MoveImage["moveImage()"]
    AngleSnap -.->|"applied in"| MoveImage
    MaintainAspectRatio -.->|"applied in"| MoveImage
    ScaleFromCenter -.->|"applied in"| MoveImage
    LockAxis -.->|"applied in"| MoveImage
    FineControl -.->|"applied in"| MoveImage
```

**Diagram: Keyboard Modifier System**

The modifiers are combined into a `MoveModifier` bitmask and passed to `PixelsMovement::moveImage()`.

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:397-445](), [src/app/ui/editor/pixels_movement.h:52-60]()

---

## Transformation Model

The transformation is represented by the `Transformation` class, which encapsulates all parameters needed to transform an image region.

### Transformation Parameters

```mermaid
classDiagram
    class Transformation {
        +gfx::RectF bounds()
        +double angle()
        +gfx::PointF pivot()
        +double skew()
        +Corners transformedCorners()
        +void displacePivotTo(gfx::PointF)
    }
    
    class Corners {
        +gfx::PointF LEFT_TOP
        +gfx::PointF RIGHT_TOP
        +gfx::PointF RIGHT_BOTTOM
        +gfx::PointF LEFT_BOTTOM
        +gfx::PointF PIVOT
    }
    
    Transformation --> Corners : calculates
```

**Diagram: Transformation Data Structure**

| Parameter | Type | Description |
|-----------|------|-------------|
| **bounds** | `gfx::RectF` | The bounding rectangle in sprite coordinates (can have negative width/height if flipped) |
| **angle** | `double` | Rotation angle in radians |
| **pivot** | `gfx::PointF` | The pivot point for rotation and scaling (in sprite coordinates) |
| **skew** | `double` | Skew angle for shearing transformation |
| **cornerThick** | `float` | Thickness of corner handles (varies for tilemap vs pixel mode) |

**Sources:** [src/app/transformation.h](), [src/app/ui/editor/pixels_movement.cpp:136-140]()

### Handle Types

Interactive manipulation uses handles that the user can drag:

```mermaid
graph TB
    NoHandle["NoHandle"]
    
    MovePixelsHandle["MovePixelsHandle<br/>Drag entire selection"]
    
    ScaleHandles["Scale Handles"]
    ScaleNWHandle["ScaleNWHandle"]
    ScaleNHandle["ScaleNHandle"]
    ScaleNEHandle["ScaleNEHandle"]
    ScaleWHandle["ScaleWHandle"]
    ScaleEHandle["ScaleEHandle"]
    ScaleSWHandle["ScaleSWHandle"]
    ScaleSHandle["ScaleSHandle"]
    ScaleSEHandle["ScaleSEHandle"]
    
    RotateHandles["Rotate Handles"]
    RotateNWHandle["RotateNWHandle"]
    RotateNEHandle["RotateNEHandle"]
    RotateSWHandle["RotateSWHandle"]
    RotateSEHandle["RotateSEHandle"]
    
    SkewHandles["Skew Handles"]
    SkewNHandle["SkewNHandle"]
    SkewWHandle["SkewWHandle"]
    SkewSHandle["SkewSHandle"]
    SkewEHandle["SkewEHandle"]
    
    PivotHandle["PivotHandle<br/>Reposition pivot"]
    
    ScaleHandles --> ScaleNWHandle
    ScaleHandles --> ScaleNHandle
    ScaleHandles --> ScaleNEHandle
    ScaleHandles --> ScaleWHandle
    ScaleHandles --> ScaleEHandle
    ScaleHandles --> ScaleSWHandle
    ScaleHandles --> ScaleSHandle
    ScaleHandles --> ScaleSEHandle
    
    RotateHandles --> RotateNWHandle
    RotateHandles --> RotateNEHandle
    RotateHandles --> RotateSWHandle
    RotateHandles --> RotateSEHandle
    
    SkewHandles --> SkewNHandle
    SkewHandles --> SkewWHandle
    SkewHandles --> SkewSHandle
    SkewHandles --> SkewEHandle
```

**Diagram: Handle Type Hierarchy**

The `TransformHandles` class (`transform_handles.h`) is responsible for drawing these handles and hit-testing which handle is under the mouse cursor.

**Sources:** [src/app/ui/editor/handle_type.h](), [src/app/ui/editor/standby_state.cpp:431-589]()

---

## Transformation Operations

`PixelsMovement` supports several types of transformations, each modifying the `Transformation` object differently.

### Move Operation

Moving translates the selection bounds without changing size, angle, or skew.

```mermaid
sequenceDiagram
    participant User
    participant MovingPixelsState
    participant PixelsMovement
    participant Transformation
    
    User->>MovingPixelsState: Drag with MovePixelsHandle
    MovingPixelsState->>PixelsMovement: moveImage(pos, MoveModifier)
    PixelsMovement->>PixelsMovement: Calculate delta (dx, dy)
    alt SnapToGrid enabled
        PixelsMovement->>PixelsMovement: snap_to_grid()
    end
    PixelsMovement->>Transformation: bounds.offset(dx, dy)
    PixelsMovement->>Transformation: pivot.offset(dx, dy)
    PixelsMovement->>PixelsMovement: redrawExtraImage()
```

**Diagram: Move Operation Flow**

In tilemap mode, movement snaps to the grid dimensions automatically.

**Sources:** [src/app/ui/editor/pixels_movement.cpp:376-429]()

### Scale Operation

Scaling changes the bounds size by dragging corner or edge handles.

```mermaid
graph TB
    DragHandle["User drags scale handle"]
    
    CalcPivot["Calculate pivot point<br/>(opposite corner or custom pivot)"]
    
    ProjectDelta["Project mouse delta<br/>onto handle direction"]
    
    CheckModifiers{"Modifiers?"}
    
    MaintainAspect["Maintain aspect ratio<br/>Scale uniformly"]
    FreeScale["Free scale<br/>Scale independently"]
    
    SnapTilemap{"Tilemap mode?"}
    SnapToGrid["Snap corners to grid"]
    NoSnap["No snapping"]
    
    UpdateBounds["Update bounds with<br/>new corner positions"]
    
    Redraw["redrawExtraImage()"]
    
    DragHandle --> CalcPivot
    CalcPivot --> ProjectDelta
    ProjectDelta --> CheckModifiers
    CheckModifiers -->|"MaintainAspectRatio"| MaintainAspect
    CheckModifiers -->|"Normal"| FreeScale
    MaintainAspect --> SnapTilemap
    FreeScale --> SnapTilemap
    SnapTilemap -->|"Yes"| SnapToGrid
    SnapTilemap -->|"No"| NoSnap
    SnapToGrid --> UpdateBounds
    NoSnap --> UpdateBounds
    UpdateBounds --> Redraw
```

**Diagram: Scale Operation Logic**

**Sources:** [src/app/ui/editor/pixels_movement.cpp:432-548]()

### Rotate Operation

Rotation calculates the angle between the handle, pivot, and mouse position.

**Rotation Formula:**
```
angle = atan2(mouseY - pivotY, mouseX - pivotX) - atan2(catchY - pivotY, catchX - pivotX)
```

With angle snap enabled, the angle is snapped to common pixel art angles (26.565°, 45°, 63.435°, 90°, etc.).

**Sources:** [src/app/ui/editor/pixels_movement.cpp:550-589](), [src/app/ui/editor/pixels_movement.cpp:220-231]()

### Skew Operation

Skewing shears the image along one axis. The implementation moves one edge of the bounding parallelogram while keeping the opposite edge fixed.

```mermaid
graph LR
    Initial["A --- B<br/>|     |<br/>C --- D"]
    
    SkewNorth["Move AB edge:<br/>A' -- B'<br/> |     |<br/> C --- D"]
    
    SkewWest["Move AC edge:<br/>A' -- B<br/> |     |<br/>C' -- D"]
    
    Initial -->|"SkewNHandle"| SkewNorth
    Initial -->|"SkewWHandle"| SkewWest
```

**Diagram: Skew Handle Effects**

The skew angle is calculated by comparing the angle of the transformed edge vector against the original bounds.

**Sources:** [src/app/ui/editor/pixels_movement.cpp:591-718]()

### Flip and Shift Operations

**Flip** mirrors the image horizontally or vertically by calling `doc::algorithm::flip_image()` on the original image.

**Shift** wraps the image content by a pixel offset, useful for tileable textures. It uses `doc::algorithm::shift_image()`.

Both operations are recorded as `InnerCmd` entries for replay on other cels.

**Sources:** [src/app/ui/editor/pixels_movement.cpp:200-248](), [src/app/ui/editor/pixels_movement.cpp:80-108]()

---

## Preview and Rendering

The transformation preview is rendered to the document's `ExtraCel`, allowing real-time feedback without modifying the actual sprite data.

### ExtraCel Rendering Pipeline

```mermaid
sequenceDiagram
    participant PixelsMovement
    participant ExtraCel
    participant Image
    participant RenderEngine
    participant Editor
    
    PixelsMovement->>PixelsMovement: redrawExtraImage()
    PixelsMovement->>ExtraCel: Get or create extra cel
    PixelsMovement->>Image: Create temporary image for transformed pixels
    
    alt Fast Mode (dragging)
        PixelsMovement->>Image: Simple nearest-neighbor transform
        Note over PixelsMovement: Fast feedback during interaction
    else Quality Mode (static)
        alt Rotation with RotSprite
            PixelsMovement->>Image: doc::algorithm::rotsprite_image()
            Note over PixelsMovement: High-quality anti-aliased rotation
        else Standard transformation
            PixelsMovement->>Image: drawParallelogram() with bilinear
        end
    end
    
    PixelsMovement->>ExtraCel: Set image
    ExtraCel->>RenderEngine: Extra cel ready
    RenderEngine->>Editor: Composite extra cel over sprite
    Editor->>Editor: Display result
```

**Diagram: ExtraCel Rendering Pipeline**

**Sources:** [src/app/ui/editor/pixels_movement.cpp:772-1008](), [src/app/ui/editor/pixels_movement.cpp:189-198]()

### Fast Mode vs Quality Mode

| Mode | When Active | Rendering Method | Performance |
|------|-------------|------------------|-------------|
| **Fast Mode** | During dragging (`m_fastMode = true`) | Nearest-neighbor sampling | Very fast, instant feedback |
| **Quality Mode** | When transformation is static | RotSprite algorithm for rotations, bilinear for scaling | Slower, high-quality anti-aliasing |

Fast mode is enabled via `setFastMode(true)` when the user starts dragging and disabled when they release the mouse. If a rotation requires RotSprite, `m_needsRotSpriteRedraw` is set to trigger a quality redraw when fast mode ends.

**Sources:** [src/app/ui/editor/pixels_movement.cpp:189-198](), [src/app/ui/editor/pixels_movement.cpp:772-1008]()

### Mask Rendering

The selection mask is also transformed to match the image transformation:

```mermaid
graph TB
    InitialMask["m_initialMask<br/>Original mask bounds"]
    CurrentMask["m_currentMask<br/>Transformed mask"]
    
    Transformation["Transformation<br/>Current transform state"]
    
    DrawMask["drawMask()<br/>Rasterize transformed mask"]
    
    UpdateDoc["updateDocumentMask()<br/>cmd::SetMask"]
    
    Doc["Document"]
    
    InitialMask --> DrawMask
    Transformation --> DrawMask
    DrawMask --> CurrentMask
    CurrentMask --> UpdateDoc
    UpdateDoc --> Doc
```

**Diagram: Mask Transformation Flow**

**Sources:** [src/app/ui/editor/pixels_movement.cpp:1010-1064](), [src/app/ui/editor/pixels_movement.cpp:1098-1114]()

---

## Transaction Management and Undo/Redo

`PixelsMovement` integrates with Aseprite's transaction system (`Tx`) to ensure all changes are undoable.

### Transaction Lifecycle

```mermaid
stateDiagram-v2
    [*] --> TxOpen: PixelsMovement constructed
    
    TxOpen --> Recording: User performs operations
    
    Recording --> Recording: flipImage(), rotate(), shift()<br/>Records InnerCmd
    
    Recording --> TxCommit: dropImage()
    Recording --> TxRollback: discardImage()
    
    TxCommit --> [*]: Changes saved to document
    TxRollback --> [*]: Changes discarded
```

**Diagram: Transaction State Machine**

**Sources:** [src/app/ui/editor/pixels_movement.cpp:110-169](), [src/app/ui/editor/pixels_movement.cpp:719-771]()

### InnerCmd Replay System

To support multi-cel editing and frame changes, `PixelsMovement` records all operations as `InnerCmd` objects:

```mermaid
classDiagram
    class InnerCmd {
        <<union>>
        +Type type
        +union data
    }
    
    class Type {
        <<enumeration>>
        None
        Clear
        Flip
        Shift
        Stamp
    }
    
    class FlipData {
        +FlipType type
    }
    
    class ShiftData {
        +int dx
        +int dy
        +double angle
    }
    
    class StampData {
        +Transformation* transformation
    }
    
    InnerCmd --> Type
    InnerCmd --> FlipData
    InnerCmd --> ShiftData
    InnerCmd --> StampData
```

**Diagram: InnerCmd Structure**

When the user changes frames or when multi-cel editing is active, `reproduceAllTransformationsWithInnerCmds()` replays all recorded operations on each editable cel.

**Sources:** [src/app/ui/editor/pixels_movement.h:206-234](), [src/app/ui/editor/pixels_movement.cpp:1198-1348]()

### Multi-Cel Support

When timeline range is enabled and `editMultipleCels()` returns true, transformations are applied to all cels in the range:

```mermaid
sequenceDiagram
    participant User
    participant PixelsMovement
    participant Frame1_Cel
    participant Frame2_Cel
    participant Frame3_Cel
    
    User->>PixelsMovement: Perform transformation
    PixelsMovement->>PixelsMovement: Record InnerCmd
    PixelsMovement->>PixelsMovement: getEditableCels()
    
    loop For each editable cel
        alt Is active cel
            PixelsMovement->>Frame2_Cel: Apply transformation directly
        else Other cel
            PixelsMovement->>Frame1_Cel: reproduceAllTransformationsWithInnerCmds()
            PixelsMovement->>Frame3_Cel: reproduceAllTransformationsWithInnerCmds()
        end
    end
```

**Diagram: Multi-Cel Transformation Application**

**Sources:** [src/app/ui/editor/pixels_movement.cpp:177-182](), [src/app/ui/editor/pixels_movement.cpp:1198-1348]()

---

## Integration with Editor Components

### ContextBar Integration

The `ContextBar` displays transformation controls and is updated by `MovingPixelsState`:

```mermaid
graph LR
    MovingPixelsState["MovingPixelsState"]
    ContextBar["ContextBar"]
    
    DropPixelsField["Drop Pixels Buttons<br/>(OK/Cancel)"]
    TransformFields["Transformation Fields<br/>(Position, Size, Angle)"]
    
    MovingPixelsState -->|"onEnterState()"| ContextBar
    MovingPixelsState -->|"updateForMovingPixels()"| ContextBar
    
    ContextBar --> DropPixelsField
    ContextBar --> TransformFields
    
    DropPixelsField -->|"onDropPixels(OK)"| MovingPixelsState
    DropPixelsField -->|"onDropPixels(CANCEL)"| MovingPixelsState
```

**Diagram: ContextBar Integration**

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:117-120](), [src/app/ui/editor/moving_pixels_state.cpp:514-516]()

### Timeline Integration

`MovingPixelsState` observes the timeline to handle frame changes:

```mermaid
sequenceDiagram
    participant Timeline
    participant MovingPixelsState
    participant PixelsMovement
    
    Timeline->>MovingPixelsState: onBeforeRangeChanged()
    
    alt canHandleFrameChange()
        MovingPixelsState->>MovingPixelsState: Allow frame change
    else Cannot handle
        MovingPixelsState->>PixelsMovement: dropImage()
        Note over MovingPixelsState: Exit state
    end
    
    Timeline->>MovingPixelsState: onBeforeFrameChanged()
    MovingPixelsState->>PixelsMovement: gotoFrame(deltaFrame)
    PixelsMovement->>PixelsMovement: reproduceAllTransformationsWithInnerCmds()
    PixelsMovement->>PixelsMovement: redrawExtraImage()
```

**Diagram: Timeline Frame Change Handling**

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:608-628](), [src/app/ui/editor/pixels_movement.cpp:1162-1196]()

### Command Integration

When a command is executed while in `MovingPixelsState`, the state observes the `BeforeCommandExecution` event:

| Command Type | Behavior |
|--------------|----------|
| **Flip commands** | Intercepted and delegated to `PixelsMovement::flipImage()` |
| **Rotate commands** | Intercepted and delegated to `PixelsMovement::rotate()` |
| **Move commands** | Intercepted and delegated to `MovingPixelsState::translate()` |
| **Other commands** | Drop pixels (commit transformation) before executing command |

**Sources:** [src/app/ui/editor/moving_pixels_state.cpp:644-737]()

---

## Tilemap Mode Considerations

When transforming tilemap layers, the system operates in tiles instead of pixels:

### Differences in Tilemap Mode

| Aspect | Pixel Mode | Tilemap Mode |
|--------|-----------|--------------|
| **Grid Snapping** | Optional | Always enabled (snaps to tile grid) |
| **Rotation** | Full 360° rotation | Disabled (tiles cannot be rotated arbitrarily) |
| **Skewing** | Supported | Disabled (tiles cannot be skewed) |
| **Scaling** | Free scaling | Snaps to tile boundaries |
| **Handle Thickness** | `CORNER_THICK_FOR_PIXELS_MODE` | `CORNER_THICK_FOR_TILEMAP_MODE` (larger for tiles) |

The tilemap mode is locked during pixel movement to prevent mode switching mid-transformation.

**Sources:** [src/app/ui/editor/pixels_movement.cpp:129-135](), [src/app/ui/editor/pixels_movement.cpp:379-395](), [src/app/ui/editor/pixels_movement.cpp:523-536]()

---

## Entry Points and Usage

### Programmatic Transformation

External code can programmatically initiate transformations:

```mermaid
graph TB
    Command["Command or Extension"]
    
    StandbyState["StandbyState"]
    
    StartSelectionTransformation["startSelectionTransformation()<br/>(move, angle)"]
    
    StartFlipTransformation["startFlipTransformation()<br/>(flipType)"]
    
    CreatePixelsMovement["Create PixelsMovement"]
    
    EnterMovingPixelsState["Enter MovingPixelsState"]
    
    Command --> StandbyState
    StandbyState --> StartSelectionTransformation
    StandbyState --> StartFlipTransformation
    
    StartSelectionTransformation --> CreatePixelsMovement
    StartFlipTransformation --> CreatePixelsMovement
    
    CreatePixelsMovement --> EnterMovingPixelsState
```

**Diagram: Programmatic Transformation Entry Points**

**Sources:** [src/app/ui/editor/standby_state.h:54-56](), [src/app/ui/editor/standby_state.cpp:674-694]()

### Interactive Transformation

Users initiate transformations through the editor:

1. **Select region** with selection tool (creates mask)
2. **Click and drag selection** to move pixels
3. **Click and drag handle** to scale/rotate/skew
4. **Press Ctrl+T** or similar shortcuts to enter transformation mode
5. **Double-click selection** to start transformation

**Sources:** [src/app/ui/editor/standby_state.cpp:270-304](), [src/app/ui/editor/moving_pixels_state.cpp:277-362]()

---

## Key Classes and Files

| Class/File | Purpose |
|------------|---------|
| `PixelsMovement` | Core transformation engine; manages ExtraCel preview, transaction, and rendering |
| `MovingPixelsState` | Interactive editor state for pixel manipulation |
| `Transformation` | Data structure holding transformation parameters (bounds, angle, pivot, skew) |
| `TransformHandles` | Draws and hit-tests interactive transformation handles |
| `InnerCmd` | Records operations for replay across multiple cels |
| `ExtraCel` | Preview layer for showing transformed pixels without modifying sprite |
| `StandbyState::transformSelection()` | Entry point for starting pixel movement |
| `new_image_from_mask()` | Utility to extract selected pixels into a new image |

**Sources:** [src/app/ui/editor/pixels_movement.h:45-248](), [src/app/ui/editor/moving_pixels_state.h:31-138](), [src/app/transformation.h](), [src/app/ui/editor/transform_handles.h](), [src/app/extra_cel.h]()

---

# Page: Selection and Clipboard

# Clipboard Operations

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



This document describes the clipboard system in Aseprite, focusing on how cut, copy, and paste operations work within the application. It explains the internal clipboard architecture, data flow during clipboard operations, and how manipulating pasted content is handled. For information about importing images, see [File Format and I/O](#5).

## Clipboard Architecture

The clipboard system in Aseprite is designed to handle both internal clipboard operations and optional interaction with the operating system's native clipboard. It supports various data types including images, text, tilemaps, palettes, and selections.

```mermaid
classDiagram
    class Clipboard {
        -Data* m_data
        -static Clipboard* g_instance
        +instance() Clipboard*
        +setClipboardText(string)
        +getClipboardText(string&)
        +hasClipboardText()
        +setData(Image*, Mask*, Palette*, Tileset*)
        +copyFromDocument(Site, bool)
        +cut(ContextWriter&)
        +copy(ContextReader&)
        +copyMerged(ContextReader&)
        +paste(Context*, bool, Point*)
        +clearContent()
    }
    
    class "Clipboard::Data" {
        +string text
        +ImageRef image
        +shared_ptr~Palette~ palette
        +ImageRef tilemap
        +shared_ptr~Tileset~ tileset
        +PalettePicks picks
        +shared_ptr~Mask~ mask
        +ClipboardRange range
        +format() ClipboardFormat
    }
    
    class ClipboardRange {
        +setRange(Doc*, DocRange&)
        +document() Doc*
        +range() DocRange
    }
    
    Clipboard *-- "Clipboard::Data" : contains
    "Clipboard::Data" *-- ClipboardRange : contains
```

The `Clipboard` class is implemented as a singleton, with a single global instance accessed via `Clipboard::instance()`. It manages a `Data` struct that stores different types of clipboard content.

Sources: src/app/util/clipboard.cpp:166-177, src/app/util/clipboard.cpp:91-152

### Clipboard Data Types

The clipboard can store the following types of data:

| Data Type | Description | Storage in `Clipboard::Data` |
|-----------|-------------|------------------------------|
| Text | Simple text strings | `text` string member |
| Image | RGB/Grayscale/Indexed image data | `image` ImageRef member |
| Tilemap | Tilemap layer data | `tilemap` ImageRef member |
| Palette | Color palette data | `palette` shared_ptr member |
| Tileset | Set of tiles for tilemaps | `tileset` shared_ptr member |
| Mask | Selection information | `mask` shared_ptr member |
| Range | Selected layers/frames | `range` ClipboardRange member |

The `format()` method of the `Data` struct determines what type of data is currently in the clipboard, returning a `ClipboardFormat` enum value.

Sources: src/app/util/clipboard.cpp:137-151

### Native Clipboard Integration

Aseprite can optionally use the system's native clipboard, controlled by a preference setting:

```mermaid
flowchart TB
    start["Clipboard Operation"]
    check["use_native_clipboard()?"]
    native["Use OS Clipboard APIs"]
    internal["Use Internal Clipboard"]
    
    start --> check
    check -- "Yes" --> native
    check -- "No" --> internal
```

When native clipboard support is enabled:
- Text operations use `clip::set_text()` and `clip::get_text()`
- Image operations use `setNativeBitmap()` and `getNativeBitmap()`

This allows for copying and pasting between Aseprite and other applications.

Sources: src/app/util/clipboard.cpp:154-157, src/app/util/clipboard.cpp:180-209

## Cut, Copy and Paste Operations

### Copy Operation

The copy operation extracts data from the current document and stores it in the clipboard:

```mermaid
sequenceDiagram
    participant User
    participant Clipboard
    participant Document
    participant SystemClipboard
    
    User->>Clipboard: copy(reader)
    Clipboard->>Document: copyFromDocument(site)
    Document-->>Clipboard: Returns image/mask/palette
    Clipboard->>Clipboard: setData(image, mask, palette)
    alt Native clipboard enabled
        Clipboard->>SystemClipboard: setNativeBitmap()
    end
```

When copying, the selected content is extracted from the document and stored in the clipboard. If the native clipboard is enabled, the content is also stored in the system clipboard.

Sources: src/app/util/clipboard.cpp:361-370, src/app/util/clipboard.cpp:246-284

### Cut Operation

The cut operation copies content to the clipboard and then removes it from the document:

```mermaid
sequenceDiagram
    participant User
    participant Clipboard
    participant Document
    participant Tx
    
    User->>Clipboard: cut(writer)
    Clipboard->>Document: copyFromDocument(site)
    Document-->>Clipboard: Returns image/mask/palette
    Clipboard->>Tx: New transaction "Cut"
    Clipboard->>Document: clearMaskFromCels(tx, doc, site, cels)
    Tx->>Document: commit()
    Document->>Document: generateMaskBoundaries()
    Document->>Document: update_screen_for_document()
```

The cut process first copies the selected content just like the copy operation, but then removes the selected pixels from the document using a transaction.

Sources: src/app/util/clipboard.cpp:336-359, src/app/util/clipboard.cpp:308-333

### Paste Operation

The paste operation takes content from the clipboard and adds it to the current document:

```mermaid
flowchart TD
    start["paste(context, interactive, position)"]
    format["Determine format()"]
    image["Format is Image?"]
    tilemap["Format is Tilemap?"]
    range["Format is DocRange?"]
    palette["Format is PaletteEntries?"]
    pasteImage["pasteImage(site, image, mask, position)"]
    movingPixels["Enter MovingPixelsState"]
    
    start --> format
    format --> image
    image -- Yes --> pasteImage --> movingPixels
    image -- No --> tilemap
    tilemap -- Yes --> pasteImage --> movingPixels
    tilemap -- No --> range
    range -- Yes --> range_action["Paste range to document"]
    range -- No --> palette
    palette -- Yes --> palette_action["Paste palette entries"]
```

When pasting, the system checks the format of the clipboard data and handles it accordingly. For images and tilemaps, the content is pasted as a new cel or merged with an existing one, and then the application enters the `MovingPixelsState` to allow the user to manipulate the pasted content.

Sources: src/app/util/clipboard.cpp:441-649

## Moving Pixels State

After pasting an image, Aseprite enters a special state called `MovingPixelsState` that allows the user to manipulate the pasted content before committing it to the document.

```mermaid
stateDiagram-v2
    [*] --> StandbyState
    StandbyState --> MovingPixelsState: Paste image
    MovingPixelsState --> MovingPixelsState: Move/rotate/flip/scale pixels
    MovingPixelsState --> StandbyState: Commit changes (Enter key)
    MovingPixelsState --> StandbyState: Discard changes (Esc key)
```

The `MovingPixelsState` uses a `PixelsMovement` object to handle the transformation of the pasted pixels:

```mermaid
classDiagram
    class MovingPixelsState {
        -PixelsMovementPtr m_pixelsMovement
        -bool m_canceled
        +translate(PointF)
        +rotate(double)
        +flip(FlipType)
        +shift(int, int)
        +updateTransformation(Transformation)
    }
    
    class PixelsMovement {
        -Image* m_originalImage
        -Mask* m_initialMask
        -Mask* m_currentMask
        -Transformation m_initialData
        -Transformation m_currentData
        +catchImage(PointF, HandleType)
        +moveImage(PointF, MoveModifier)
        +stampImage()
        +dropImage()
        +flipImage(FlipType)
        +rotate(double)
    }
    
    MovingPixelsState *-- PixelsMovement
```

### Pixel Movement Operations

During the `MovingPixelsState`, the user can perform various operations on the pasted pixels:

| Operation | Method | Description |
|-----------|--------|-------------|
| Move | `translate()` | Move the pixels to a new position |
| Rotate | `rotate()` | Rotate the pixels by an angle |
| Flip | `flip()` | Mirror the pixels horizontally or vertically |
| Scale | `updateTransformation()` | Resize the pixels |

These operations are implemented by the `PixelsMovement` class, which maintains the original image and a transformed version that is displayed to the user.

Sources: src/app/ui/editor/moving_pixels_state.cpp:140-166, src/app/ui/editor/pixels_movement.cpp:217-231, src/app/ui/editor/pixels_movement.cpp:250-296

### Handling Mouse and Keyboard Input

The `MovingPixelsState` handles mouse and keyboard input to allow the user to manipulate pasted pixels:

- Mouse movement with the left button pressed moves the pixels
- Keyboard shortcuts can trigger rotation, flipping, and scaling operations
- The Enter key commits the changes
- The Esc key discards the changes

```mermaid
flowchart TD
    input["Mouse/Keyboard Input"]
    subgraph MovingPixelsState
        movement["movement(pointer)"]
        pressButton["pressButton(pointer)"]
        releaseButton["releaseButton(pointer)"]
        keyDown["onKeyDown(msg)"]
    end
    subgraph PixelsMovement
        catchImage["catchImage(pt, handle)"]
        moveImage["moveImage(pt, modifier)"]
        rotate["rotate(angle)"]
        flip["flip(type)"]
    end
    
    input --> movement
    input --> pressButton
    input --> releaseButton
    input --> keyDown
    
    pressButton --> catchImage
    movement --> moveImage
    keyDown --> rotate
    keyDown --> flip
```

Sources: src/app/ui/editor/moving_pixels_state.cpp:295-444, src/app/ui/editor/moving_pixels_state.cpp:483-525

## Clipboard Integration with Drawing Tools

The clipboard system integrates with Aseprite's drawing tools through the `ToolLoopImpl` and `DrawingState` classes.

### Drawing Tools and Selection

When using selection tools, the selected area can be cut, copied, or pasted:

```mermaid
flowchart TD
    subgraph Editor
        standby["StandbyState"]
        drawing["DrawingState"]
        moving["MovingPixelsState"]
    end
    
    subgraph ToolLoop
        toolLoop["ToolLoopImpl"]
        controller["Controller"]
        ink["Ink"]
    end
    
    standby --> drawing: "Mouse down with selection tool"
    drawing --> toolLoop: "Creates tool loop"
    toolLoop --> ink: "Uses selection ink"
    ink --> moving: "Selection ready for cut/copy"
```

When a selection tool is used, it creates a mask in the document. This mask is then used by clipboard operations to determine what area to cut or copy.

Sources: src/app/ui/editor/standby_state.cpp:116-337, src/app/ui/editor/tool_loop_impl.cpp:465-472

### Clipboard Operations in Tool Loop

During a tool loop, clipboard operations can be triggered:

1. Cut: The selected area is copied to the clipboard and then cleared from the document
2. Copy: The selected area is copied to the clipboard
3. Paste: The clipboard content is inserted into the document and a new `MovingPixelsState` is entered

These operations are typically triggered by keyboard shortcuts or menu commands, which are processed by the editor's state system.

Sources: src/app/ui/editor/drawing_state.cpp:290-344

## Technical Implementation Details

### Key Classes and Methods

| Class/Method | Purpose |
|--------------|---------|
| `Clipboard` | Singleton class that manages the clipboard data and operations |
| `Clipboard::Data` | Struct that stores the different types of clipboard content |
| `PixelsMovement` | Handles the transformation of pixels during paste operations |
| `MovingPixelsState` | Editor state that allows manipulation of pasted pixels |
| `StandbyState` | Base editor state that handles clipboard shortcuts |
| `Editor::pasteImage()` | Method to paste an image into the editor |

### Handling Large Images and Optimization

When handling large images or tilemaps, Aseprite optimizes the clipboard operations by:

1. Using a fast mode for pixel movement that reduces the quality of transformations during interactive manipulation
2. Only redrawing the affected areas of the screen when manipulating pasted content
3. Using a render timer to throttle updates during pixel movement

```cpp
void PixelsMovement::setFastMode(const bool fastMode)
{
  bool redraw = (m_fastMode && !fastMode);
  m_fastMode = fastMode;
  if (m_needsRotSpriteRedraw && redraw) {
    redrawExtraImage();
    update_screen_for_document(m_document);
    m_needsRotSpriteRedraw = false;
  }
}
```

Sources: src/app/ui/editor/pixels_movement.cpp:189-199

### Internal Commands for Clipboard Operations

Internally, clipboard operations are implemented using the command pattern:

1. `cut()`: Create a transaction, copy content to clipboard, clear mask from cels
2. `copy()`: Copy content to clipboard
3. `paste()`: Check content format, create new cel or modify existing, enter moving pixels state

These commands ensure that clipboard operations are properly undoable and integrated with the rest of the application.

Sources: src/app/util/clipboard.cpp:336-359, src/app/util/clipboard.cpp:361-370, src/app/util/clipboard.cpp:441-649

---

# Page: File I/O System

# File I/O System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/widgets/export_file.xml
- data/widgets/webp_options.xml
- src/app/commands/cmd_save_file.cpp
- src/app/commands/cmd_save_file.h
- src/app/file/bmp_format.cpp
- src/app/file/file.cpp
- src/app/file/file.h
- src/app/file/file_format.cpp
- src/app/file/file_format.h
- src/app/file/fli_format.cpp
- src/app/file/gif_format.cpp
- src/app/file/ico_format.cpp
- src/app/file/jpeg_format.cpp
- src/app/file/pcx_format.cpp
- src/app/file/png_format.cpp
- src/app/file/tga_format.cpp
- src/app/file/webp_format.cpp
- src/app/file/webp_options.h
- src/app/ui/export_file_window.cpp
- src/app/ui/export_file_window.h
- src/app/ui/layer_frame_comboboxes.cpp
- src/app/ui/layer_frame_comboboxes.h
- src/doc/frames_sequence.cpp
- src/doc/frames_sequence_tests.cpp

</details>



The File I/O System handles loading and saving documents in various file formats. It provides a pluggable architecture where format implementations register with a central manager, and file operations are orchestrated through a unified interface that supports background execution and progress reporting.

## System Architecture

The File I/O system consists of four major subsystems working together to provide file operations:

**System Architecture Diagram**
```mermaid
graph TB
    subgraph "UI Layer"
        SaveCmd["SaveFileCommand<br/>SaveFileCopyAsCommand"]
        ExportWin["ExportFileWindow"]
        FileDialog["File Selection Dialog"]
    end
    
    subgraph "File Operation Core"
        FileOp["FileOp<br/>Operation orchestration"]
        FileOpROI["FileOpROI<br/>Region of interest"]
        AbstractImage["FileAbstractImage<br/>On-the-fly transforms"]
        SaveJob["SaveFileJob<br/>Background thread"]
    end
    
    subgraph "Format System"
        FFManager["FileFormatsManager<br/>Registry"]
        FileFormat["FileFormat<br/>Base interface"]
        
        GifFormat["GifFormat"]
        PngFormat["PngFormat"]
        WebPFormat["WebPFormat"]
        JpegFormat["JpegFormat"]
        BmpFormat["BmpFormat"]
        AseFormat["AseFormat"]
        
        FileFormat <|-- GifFormat
        FileFormat <|-- PngFormat
        FileFormat <|-- WebPFormat
        FileFormat <|-- JpegFormat
        FileFormat <|-- BmpFormat
        FileFormat <|-- AseFormat
    end
    
    subgraph "Document Model"
        Doc["Doc"]
        Sprite["Sprite"]
    end
    
    SaveCmd --> ExportWin
    SaveCmd --> FileDialog
    ExportWin --> FileOpROI
    SaveCmd --> FileOp
    
    FileOp --> FileOpROI
    FileOp --> SaveJob
    FileOp --> FFManager
    FileOp --> AbstractImage
    
    FFManager --> FileFormat
    FileFormat --> Doc
    Doc --> Sprite
    
    style FileOp fill:#f9f9f9
    style FileFormat fill:#f9f9f9
    style FFManager fill:#f9f9f9
```

The subsystems are documented in detail on the following pages:
- **[File Operations](#6.1)**: `FileOp`, `FileOpROI`, `FileAbstractImage`, background job execution
- **[File Format System](#6.2)**: `FileFormat` interface, `FileFormatsManager`, format registration
- **[Export System and Options](#6.3)**: `ExportFileWindow`, export configuration UI
- **[Format Implementations](#6.4)**: Specific format details (GIF, PNG, WebP, JPEG, etc.)
- **[Sprite Sheet Export](#6.5)**: Sprite sheet generation and packing

Sources: [src/app/file/file.h:69-344](), [src/app/file/file_format.h:45-91](), [src/app/commands/cmd_save_file.cpp:47-88](), [src/app/ui/export_file_window.cpp:32-98]()
</old_str>

<old_str>
## Load and Save Workflows

### Loading Workflow

**File Loading Process Diagram**
```mermaid
flowchart TD
    Start["load_document() called"] --> CreateOp["FileOp::createLoadDocumentOperation()"]
    CreateOp --> DetectFmt["Format detection<br/>via FileFormatsManager"]
    DetectFmt --> SeqCheck{"Sequence<br/>support?"}
    SeqCheck -- "Yes" --> SeqDialog["Show sequence dialog<br/>if multiple files found"]
    SeqCheck -- "No" --> SingleFile["Single file operation"]
    SeqDialog --> PrepSeq["Prepare sequence<br/>m_seq.filename_list"]
    SingleFile --> Operate["FileOp::operate()"]
    PrepSeq --> Operate
    Operate --> FormatLoad["FileFormat::onLoad()"]
    FormatLoad --> CreateDoc["FileOp::createDocument()"]
    CreateDoc --> Done["FileOp::done()"]
    Done --> PostLoad["FileOp::postLoad()<br/>Color profile, grid"]
    PostLoad --> Return["Return Doc*"]
```

The loading process handles:
- **Format detection**: Via file extension or content inspection
- **Sequence handling**: Multiple numbered files (e.g., `frame001.png`, `frame002.png`)
- **Progress reporting**: Through `IFileOpProgress` interface
- **Error handling**: Detailed error messages via `setError()`
- **Post-processing**: Color profile handling, grid setup

Sources: [src/app/file/file.cpp:210-235](), [src/app/file/file.cpp:349-509](), [src/app/file/file.cpp:782-906]()
</old_str>
<new_str>
## Core Components

### FileOp - Operation Orchestration

`FileOp` coordinates file operations from start to finish. It manages format detection, progress reporting, error handling, and threading. Factory methods create operations for loading or saving:

```cpp
// Factory methods in FileOp class
static FileOp* createLoadDocumentOperation(
    Context* context,
    const std::string& filename,
    const int flags,
    const FileOpConfig* config = nullptr);

static FileOp* createSaveDocumentOperation(
    const Context* context,
    const FileOpROI& roi,
    const std::string& filename,
    const std::string& filenameFormat,
    const bool ignoreEmptyFrames);
```

The operation workflow:
1. **Creation**: Static factory method creates `FileOp` instance
2. **Execution**: `operate()` method delegates to format-specific implementation
3. **Completion**: `done()` method marks operation complete
4. **Post-processing**: `postLoad()` handles color profiles, user prompts

For detailed information about `FileOp` and its components, see [File Operations](#6.1).

Sources: [src/app/file/file.h:149-186](), [src/app/file/file.cpp:349-509](), [src/app/file/file.cpp:511-761]()

### FileFormat - Format Interface

`FileFormat` is the abstract base class for all format implementations. Each format registers capabilities through flags and implements load/save methods:

| Flag | Description |
|------|-------------|
| `FILE_SUPPORT_LOAD` | Format can load files |
| `FILE_SUPPORT_SAVE` | Format can save files |
| `FILE_SUPPORT_RGB` / `RGBA` | RGB/RGBA color modes |
| `FILE_SUPPORT_INDEXED` | Indexed color mode |
| `FILE_SUPPORT_FRAMES` | Multiple frames/animation |
| `FILE_SUPPORT_LAYERS` | Layer support |
| `FILE_SUPPORT_SEQUENCES` | File sequences (e.g., frame001.png, frame002.png) |
| `FILE_ENCODE_ABSTRACT_IMAGE` | Supports on-the-fly transformations |

Format implementations override virtual methods to provide format-specific behavior. See [File Format System](#6.2) for details.

Sources: [src/app/file/file_format.h:18-89](), [src/app/file/png_format.cpp:34-54](), [src/app/file/gif_format.cpp:71-84]()

### FileOpROI - Region of Interest

`FileOpROI` defines what portion of a document to export:
- Frame range (via `FramesSequence`)
- Specific bounds rectangle
- Slice selection
- Tag-based frame ranges
- Adjust by tag (relative frame numbering)

This allows exporting subsets of a document without modifying the original. See [Export System and Options](#6.3) for how users configure these options.

Sources: [src/app/file/file.h:69-103](), [src/app/file/file.cpp:278-346]()

### FileAbstractImage - On-the-Fly Transformations

`FileAbstractImage` provides an abstraction layer that allows formats to encode images with transformations applied dynamically (e.g., scaling) without creating intermediate images. Formats opt-in by setting the `FILE_ENCODE_ABSTRACT_IMAGE` flag.

Key methods:
- `getScaledImage()`: Returns the full transformed image
- `getScanline(int y)`: Returns individual scanlines for streaming encoders
- `renderFrame()`: Renders a specific frame with transformations

Sources: [src/app/file/file.h:108-141](), [src/app/file/file.cpp:58-187]()

## Key Components

### FileFormat

`FileFormat` is the base class that all file format handlers must extend. Each derived class implements format-specific loading and saving functionality.

```mermaid
classDiagram
    class FileFormat {
        <<abstract>>
        +onGetName() const* : const char*
        +onGetExtensions()* : void
        +onGetDioFormat()* : dio::FileFormat
        +onGetFlags()* : int
        +onLoad()* : bool
        +onSave()* : bool
        +onPostLoad() : bool
        +onAskUserForFormatOptions() : FormatOptionsPtr
    }
    FileFormat <|-- AseFormat
    FileFormat <|-- PngFormat
    FileFormat <|-- GifFormat
    FileFormat <|-- WebPFormat
    FileFormat <|-- BmpFormat
    FileFormat <|-- JpegFormat
    FileFormat <|-- TgaFormat
    FileFormat <|-- FliFormat
```

Sources: [src/app/file/ase_format.cpp:258-294](), [src/app/file/png_format.cpp:34-54](), [src/app/file/gif_format.cpp:71-91]()

### FileOp

The `FileOp` class manages all file operations. It coordinates between the document, the selected file format, and progress reporting. It's responsible for both loading and saving operations.

```mermaid
graph TD
    subgraph "FileOp Components"
        FileOp["FileOp"]
        createLoad["createLoadDocumentOperation()"]
        createSave["createSaveDocumentOperation()"]
        operate["operate()"]
        postLoad["postLoad()"]
        done["done()"]
    end
    
    FileOp --> createLoad
    FileOp --> createSave
    FileOp --> operate
    FileOp --> postLoad
    FileOp --> done
    
    createLoad --> Format["File Format Detection"]
    createLoad --> FileType["File Type Configuration"]
    createSave --> ROI["Region of Interest"]
    createSave --> FormatOptions["Format Options"]
    
    operate --> FormatLoad["Format::onLoad()"]
    operate --> FormatSave["Format::onSave()"]
```

Sources: [src/app/file/file.cpp:349-507](), [src/app/file/file.cpp:511-760](), [src/app/file/file.cpp:782-1041]()

### FileOpROI

`FileOpROI` (Region of Interest) defines which parts of a document should be processed during save operations. This includes:

- Frame range
- Layer selection 
- Area boundaries
- Tag information
- Slice selection

Sources: [src/app/file/file.cpp:278-315](), [src/app/file/file.h:69-103]()

### Saving Workflow

**File Saving Process Diagram**
```mermaid
flowchart TD
    Start["SaveFileCommand::onExecute()"] --> CreateOp["FileOp::createSaveDocumentOperation()"]
    CreateOp --> CheckRO["Check read-only attribute"]
    CheckRO --> DetectFmt["Format detection from extension"]
    DetectFmt --> Validate["Validate format capabilities<br/>vs sprite properties"]
    Validate --> Warnings{"Compatibility<br/>warnings?"}
    Warnings -- "Yes" --> ShowWarning["Show warning dialog<br/>to user"]
    Warnings -- "No" --> CheckOptions
    ShowWarning --> UserCancel{"User<br/>cancels?"}
    UserCancel -- "Yes" --> End["Return nullptr"]
    UserCancel -- "No" --> CheckOptions
    CheckOptions{"Format<br/>has options?"}
    CheckOptions -- "Yes" --> AskOptions["onAskUserForFormatOptions()"]
    CheckOptions -- "No" --> PrepSeq
    AskOptions --> PrepSeq{"Sequence<br/>output?"}
    PrepSeq -- "Yes" --> GenFilenames["Generate filename_list<br/>with frame numbers"]
    PrepSeq -- "No" --> CreateJob
    GenFilenames --> CreateJob["Create SaveFileJob"]
    CreateJob --> BgThread["Background thread"]
    BgThread --> Operate["FileOp::operate()"]
    Operate --> FormatSave["FileFormat::onSave()"]
    FormatSave --> Done["FileOp::done()"]
    Done --> MarkSaved["Mark document as saved<br/>if MarkAsSaved::On"]
    MarkSaved --> Return["Return to UI thread"]
```

The saving process handles:
- **Format validation**: Warns about unsupported features (e.g., layers, transparency)
- **Format options**: User-configurable settings per format (quality, compression)
- **Sequence generation**: Multiple files with formatted filenames
- **Background execution**: Via `SaveFileJob` to keep UI responsive
- **On-the-fly transformations**: Scaling/cropping via `FileAbstractImage`

Sources: [src/app/file/file.cpp:511-761](), [src/app/file/file.cpp:924-1036](), [src/app/commands/cmd_save_file.cpp:182-257]()

## Supported Formats Overview

Aseprite supports multiple image formats through pluggable `FileFormat` implementations:

| Format | Extensions | Color Modes | Animation | Layers | Special Features |
|--------|-----------|-------------|-----------|--------|------------------|
| **Aseprite** | .ase, .aseprite | All | ✓ | ✓ | Full native support: tags, slices, tilesets, user data |
| **PNG** | .png | RGB/RGBA, Gray/GrayA, Indexed | - | - | ICC color profiles, scanline encoding |
| **GIF** | .gif | RGB/RGBA, Indexed | ✓ | - | Palette optimization, disposal methods |
| **WebP** | .webp | RGB/RGBA | ✓ | - | Lossy/lossless encoding, quality settings |
| **JPEG** | .jpg, .jpeg | RGB, Gray | - | - | Quality setting, EXIF data |
| **BMP** | .bmp | RGB/RGBA, Gray, Indexed | - | - | Multiple BMP header versions |
| **TGA** | .tga | RGB/RGBA, Gray, Indexed | - | - | RLE compression, bit depths |
| **FLI/FLC** | .fli, .flc | Indexed | ✓ | - | Legacy animation format |
| **PCX** | .pcx, .pcc | RGB, Gray, Indexed | - | - | RLE compression |
| **ICO** | .ico | RGB, Indexed | - | - | Multiple icon sizes |

For detailed information about each format's capabilities and options, see [Format Implementations](#6.4).

Sources: [src/app/file/file.cpp:189-208](), [src/app/file/png_format.cpp:34-46](), [src/app/file/gif_format.cpp:71-84](), [src/app/file/webp_format.cpp:42-53]()

## Format-Specific Features

Different formats have different capabilities. When saving, `FileOp::createSaveDocumentOperation()` validates the document against the chosen format's capabilities and displays warnings if features will be lost:

**Format Capability Validation**
```mermaid
graph TD
    Start["createSaveDocumentOperation()"] --> CheckMode["Check sprite color mode<br/>vs format support"]
    CheckMode --> CheckAlpha{"Need alpha<br/>channel?"}
    CheckAlpha -- "Yes" --> SupportsAlpha{"Format supports<br/>alpha?"}
    SupportsAlpha -- "No" --> WarnAlpha["Warning: alpha channel<br/>will be lost"]
    SupportsAlpha -- "Yes" --> CheckFrames
    CheckAlpha -- "No" --> CheckFrames
    WarnAlpha --> CheckFrames
    CheckFrames{"Multiple<br/>frames?"}
    CheckFrames -- "Yes" --> SupportsFrames{"Format supports<br/>frames/sequences?"}
    SupportsFrames -- "No" --> WarnFrames["Warning: only first frame<br/>will be saved"]
    SupportsFrames -- "Yes" --> CheckLayers
    CheckFrames -- "No" --> CheckLayers
    WarnFrames --> CheckLayers
    CheckLayers{"Multiple<br/>layers?"}
    CheckLayers -- "Yes" --> SupportsLayers{"Format supports<br/>layers?"}
    SupportsLayers -- "No" --> WarnLayers["Warning: layers will<br/>be flattened"]
    SupportsLayers -- "Yes" --> ShowDialog
    CheckLayers -- "No" --> ShowDialog
    WarnLayers --> ShowDialog
    ShowDialog{"Show warnings<br/>dialog?"}
    ShowDialog -- "Fatal error" --> ShowFatal["Show error dialog"]
    ShowDialog -- "Warnings" --> ShowOptional["Show optional alert"]
    ShowDialog -- "No warnings" --> Continue["Continue with save"]
    ShowFatal --> Cancel["Return nullptr"]
    ShowOptional --> UserChoice{"User choice?"}
    UserChoice -- "Cancel" --> Cancel
    UserChoice -- "Continue" --> Continue
    Continue --> PrepareOp["Prepare FileOp"]
```

Common validation checks:
- **Color mode support**: RGB, RGBA, Indexed, Grayscale
- **Transparency**: Alpha channel support
- **Animation**: Frame support or sequence generation
- **Layers**: Layer preservation or flattening
- **Palettes**: Multiple palettes, palette animation
- **Tags**: Animation tag metadata
- **Special formats**: GIF duration limitations (≥20ms, 10ms multiples)

Sources: [src/app/file/file.cpp:545-689](), [src/app/file/gif_format.cpp:641-656]()

### On-the-Fly Transformations

Formats with `FILE_ENCODE_ABSTRACT_IMAGE` support can encode images with transformations applied dynamically:

```cpp
// Check if format supports on-the-fly scaling
bool supportsResize = FileOp::checkIfFormatSupportResizeOnTheFly(filename);

// If supported, set scale factor
if (supportsResize) {
  fop->setOnTheFlyScale(gfx::PointF(2.0, 2.0)); // 2x scale
}
```

When encoding, the format accesses transformed data through `FileAbstractImage`:
- `getScaledImage()`: Full transformed image (for formats that need all pixels)
- `getScanline(y)`: Individual scanlines (for streaming encoders like PNG)
- `renderFrame()`: Rendered frame with transformations

This avoids creating intermediate scaled images, saving memory and time.

Sources: [src/app/file/file.h:108-141](), [src/app/file/file.cpp:764-771](), [src/app/file/file.cpp:58-187](), [src/app/commands/cmd_save_file.cpp:444-470]()

## Export Configuration

The export system provides extensive configuration options through `ExportFileWindow`. Users can configure:

**Export Configuration Options**
```mermaid
graph TD
    ExportWin["ExportFileWindow"] --> Output["Output filename"]
    ExportWin --> Resize["Resize scale<br/>25% to 1000%"]
    ExportWin --> Area["Area selection"]
    ExportWin --> Layers["Layer selection"]
    ExportWin --> Frames["Frame selection"]
    ExportWin --> AniDir["Animation direction"]
    ExportWin --> Options["Format-specific options"]
    
    Area --> Canvas["Whole canvas"]
    Area --> Selection["Selection bounds"]
    Area --> Slice["Specific slice"]
    
    Layers --> AllLayers["Visible layers"]
    Layers --> SelectedLayers["Selected layers"]
    Layers --> SingleLayer["Single layer"]
    
    Frames --> AllFrames["All frames"]
    Frames --> SelectedFrames["Selected frames"]
    Frames --> Tag["Specific tag"]
    
    AniDir --> Forward["Forward"]
    AniDir --> Reverse["Reverse"]
    AniDir --> PingPong["Ping-pong"]
    
    Options --> PixelRatio["Apply pixel ratio"]
    Options --> Twitter["Twitter optimization"]
    Options --> PlaySubtags["Play subtags"]
    Options --> IgnoreEmpty["Ignore empty frames"]
```

The window stores preferences per-document so export settings persist across sessions. See [Export System and Options](#6.3) for implementation details.

Sources: [src/app/ui/export_file_window.cpp:32-98](), [src/app/ui/export_file_window.cpp:106-243](), [data/widgets/export_file.xml]()

## Background Job Execution

File operations execute in background threads to keep the UI responsive. `SaveFileJob` extends the `Job` class to provide progress reporting and cancellation:

**Background Job Execution Flow**
```mermaid
sequenceDiagram
    participant UI as UI Thread
    participant Cmd as SaveFileCommand
    participant Job as SaveFileJob
    participant BG as Background Thread
    participant FOP as FileOp
    participant Fmt as FileFormat
    
    UI->>Cmd: User saves file
    Cmd->>FOP: createSaveDocumentOperation()
    Cmd->>Job: Create SaveFileJob(fop)
    Cmd->>Job: showProgressWindow()
    Job->>BG: startJob()
    BG->>FOP: operate(this)
    FOP->>Fmt: onSave()
    
    loop During save
        Fmt->>FOP: setProgress(0.0-1.0)
        FOP->>Job: ackFileOpProgress()
        Job->>UI: Update progress bar
        UI->>Job: Check if canceled
        Job->>FOP: isStop()?
    end
    
    Fmt->>FOP: Return success/failure
    FOP->>FOP: done()
    BG->>Job: onJob() returns
    Job->>UI: waitJob()
    UI->>Cmd: Job complete
    Cmd->>UI: Update status bar
```

Key classes:
- **`SaveFileJob`**: Wraps `FileOp` in a background job with progress reporting
- **`IFileOpProgress`**: Interface for progress callbacks
- **`Job`**: Base class providing threading and UI integration

User can cancel operations, which sets a stop flag that formats check periodically.

Sources: [src/app/commands/cmd_save_file.cpp:47-83](), [src/app/commands/cmd_save_file.cpp:225-226](), [src/app/file/file.h:63-67]()

## Utility Functions

The file system provides high-level utility functions for common operations:

```cpp
// Load document from file
Doc* load_document(Context* context, const std::string& filename);

// Save document to its associated file
int save_document(Context* context, Doc* document);

// Get list of readable/writable extensions
base::paths get_readable_extensions();
base::paths get_writable_extensions(const int requiredFormatFlag = 0);

// Check format capabilities
bool is_static_image_format(const std::string& filename);
bool format_supports_palette(const std::string& filename);
```

These functions handle common operations and provide simplified interfaces for loading and saving.

Sources: [src/app/file/file.cpp:210-235](), [src/app/file/file.cpp:237-258](), [src/app/file/file.cpp:189-208](), [src/app/file/file.cpp:260-276]()

## Related Documentation

For detailed information about specific subsystems, see:
- **[File Operations](#6.1)**: Deep dive into `FileOp`, `FileOpROI`, background jobs
- **[File Format System](#6.2)**: Format interface, registration, capability flags
- **[Export System and Options](#6.3)**: Export dialog, configuration, user preferences
- **[Format Implementations](#6.4)**: Detailed format-specific information (GIF, PNG, etc.)
- **[Sprite Sheet Export](#6.5)**: Sprite sheet generation and packing algorithms

Sources: [src/app/file/file.h](), [src/app/file/file.cpp](), [src/app/file/file_format.h]()

## File Operations Implementation

### Loading Implementation

1. **Format Detection**: Determine file format from extension or file header
2. **Data Reading**: Read file data according to format specifications
3. **Document Creation**: Create Sprite, Layers, Cels, and other objects
4. **Post-processing**: Handle color profiles, grid settings, undo state

Sources: [src/app/file/file.cpp:210-235](), [src/app/file/file.cpp:782-923](), [src/app/file/ase_format.cpp:300-340]()

### Saving Implementation

1. **Format Selection**: Determine output format based on extension
2. **Options Configuration**: Apply user-selected format options
3. **ROI Determination**: Calculate what will be saved (frames, layers, area)
4. **Data Writing**: Write data according to format specifications
5. **Error Handling**: Handle write errors, permissions issues

Sources: [src/app/file/file.cpp:511-760](), [src/app/file/file.cpp:924-1036](), [src/app/file/ase_format.cpp:373-500]()

## Adding a New Format

To add support for a new file format:

1. Create a new class that extends `FileFormat`
2. Implement required methods:
   - `onGetName()`: Return the format name
   - `onGetExtensions()`: Add supported extensions
   - `onGetFlags()`: Specify format capabilities
   - `onLoad()`: Implement loading logic
   - `onSave()`: Implement saving logic
3. Create a factory function that returns a new instance
4. Register the format in the initialization code

Sources: [src/app/file/png_format.cpp:34-54](), [src/app/file/png_format.cpp:56-59](), [src/app/file/gif_format.cpp:71-91](), [src/app/file/gif_format.cpp:93-96]()

## File I/O Threading

File operations can be computationally intensive, so Aseprite uses background threading to keep the UI responsive:

```mermaid
graph TD
    App["UI Thread"] --> CreateOp["Create FileOp"]
    CreateOp --> BGThread["Background Thread\n(SaveFileJob)"]
    BGThread --> Operate["FileOp::operate()"]
    BGThread --> ProgressUpdate["Progress Updates"]
    ProgressUpdate --> ProgressBar["Update UI Progress Bar"]
    Operate --> FormatIO["Format-specific I/O"]
    FormatIO --> Done["FileOp::done()"]
    Done --> Notify["Notify UI Thread"]
    Notify --> UIUpdate["Update UI"]
```

Sources: [src/app/commands/cmd_save_file.cpp:49-85](), [src/app/commands/cmd_save_file.cpp:185-259]()

## Error Handling

The file I/O system provides several error handling mechanisms:

1. **Error Messages**: Detailed format-specific error messages
2. **Compatibility Warnings**: Warnings about format limitations
3. **User Confirmation**: Prompts for user confirmation when issues may arise
4. **Recovery**: Document recovery support for crashed operations

Sources: [src/app/file/file.cpp:255-267](), [src/app/file/file.cpp:545-682](), [src/app/crash/read_document.cpp:132-185](), [src/app/crash/write_document.cpp:64-124]()

---

# Page: File Operations

# File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/widgets/export_file.xml
- data/widgets/webp_options.xml
- src/app/commands/cmd_save_file.cpp
- src/app/commands/cmd_save_file.h
- src/app/file/bmp_format.cpp
- src/app/file/file.cpp
- src/app/file/file.h
- src/app/file/file_format.cpp
- src/app/file/file_format.h
- src/app/file/fli_format.cpp
- src/app/file/gif_format.cpp
- src/app/file/ico_format.cpp
- src/app/file/jpeg_format.cpp
- src/app/file/pcx_format.cpp
- src/app/file/png_format.cpp
- src/app/file/tga_format.cpp
- src/app/file/webp_format.cpp
- src/app/file/webp_options.h
- src/app/ui/export_file_window.cpp
- src/app/ui/export_file_window.h
- src/app/ui/layer_frame_comboboxes.cpp
- src/app/ui/layer_frame_comboboxes.h
- src/doc/frames_sequence.cpp
- src/doc/frames_sequence_tests.cpp

</details>



This page documents the file operation system in Aseprite, which provides the core infrastructure for loading and saving files in various formats. The system handles both single files and sequences, supports different color modes, and manages format-specific export options. For information about specific file format implementations, see [File Format and I/O](#5).

## Core Architecture

The file operations system centers around several key classes that work together to handle loading and saving of sprite files in various formats.

```mermaid
classDiagram
    class FileOp {
        -FileOpType m_type
        -Doc* m_document
        -FileFormat* m_format
        -std::string m_filename
        -FileOpROI m_roi
        +static FileOp* createLoadDocumentOperation()
        +static FileOp* createSaveDocumentOperation()
        +void operate()
        +void done()
        +bool hasError()
    }
    
    class FileFormat {
        +bool load(FileOp*)
        +bool save(FileOp*)
        +bool support(int flag)
        +FormatOptionsPtr askUserForFormatOptions()
    }
    
    class FileOpROI {
        -Doc* m_document
        -gfx::Rect m_bounds
        -Slice* m_slice
        -Tag* m_tag
        -FramesSequence m_framesSeq
        +gfx::Rect frameBounds(frame_t)
        +gfx::Size fileCanvasSize()
    }
    
    class FileAbstractImage {
        +const ImageSpec& spec()
        +bool needAlpha()
        +int frames()
        +void renderFrame()
        +const ImageRef getScaledImage()
    }
    
    FileOp *-- FileFormat : uses
    FileOp *-- FileOpROI : contains
    FileOp *-- FileAbstractImage : may use
    
    FileFormat <|-- GifFormat
    FileFormat <|-- PngFormat
    FileFormat <|-- JpegFormat
    FileFormat <|-- TgaFormat
    FileFormat <|-- WebPFormat
    FileFormat <|-- BmpFormat
```

Sources: [src/app/file/file.h:60-344](), [src/app/file/file.cpp:56-346](), [src/app/file/file_format.h:42-89]()

### Key Components

1. **FileOp**: Central class that manages file operations. It handles both loading and saving, maintains state about the operation, and reports progress and errors.

2. **FileFormat**: Abstract base class that defines the interface for specific file format implementations. Each format (PNG, GIF, etc.) implements this interface to provide format-specific loading and saving functionality.

3. **FileOpROI** (Region of Interest): Specifies which part of a document to export, including frame range, slices, and tags.

4. **FileAbstractImage**: Interface used by file formats to encode sprites with transformations like resizing.

Sources: [src/app/file/file.h:60-344](), [src/app/file/file_format.h:42-89]()

## File Operation Workflow

The following diagram illustrates the typical workflow for both loading and saving operations:

```mermaid
sequenceDiagram
    participant Command as "SaveFileCommand"
    participant FileOp as "FileOp"
    participant Format as "FileFormat"
    participant UI as "FormatOptions UI"
    participant Job as "SaveFileJob"
    
    Command->>FileOp: createSaveDocumentOperation()
    FileOp->>FileOp: Detect format from extension
    FileOp->>Format: Check format compatibility
    
    alt Format has options
        FileOp->>Format: askUserForFormatOptions()
        Format->>UI: Show format-specific dialog
        UI-->>Format: User options
        Format-->>FileOp: FormatOptions
    end
    
    Command->>Job: Create background job
    Job->>FileOp: operate()
    FileOp->>Format: save()
    Format-->>FileOp: Success/Error
    Job-->>Command: done() & report results
```

Sources: [src/app/file/file.cpp:773-1041](), [src/app/commands/cmd_save_file.cpp:185-254]()

## Loading Files

The file loading process converts a file on disk into an Aseprite `Doc` object (which contains a `Sprite`). The system automatically detects the file format and delegates to the appropriate `FileFormat` implementation.

### Loading Process

1. Create a `FileOp` instance using `FileOp::createLoadDocumentOperation()`
2. The appropriate `FileFormat` is detected based on file extension
3. The `FileFormat::load()` method reads the file data and populates a `Doc`/`Sprite`
4. Any format-specific post-processing is performed
5. The operation completes with `done()` and `postLoad()`

For sequence files (animations), the system can detect and load multiple files as frames.

```mermaid
flowchart TD
    Start["load_document()"] --> CreateOp["FileOp::createLoadDocumentOperation()"]
    CreateOp --> DetectFormat["Detect format from filename"]
    DetectFormat --> IsSequence{"Is sequence?"}
    
    IsSequence -- Yes --> PrepSequence["Prepare for sequence loading"]
    IsSequence -- No --> SingleFile["Load single file"]
    
    PrepSequence --> CheckSequence{"Check for sequence files?"}
    CheckSequence -- Yes --> FindSequence["Find all files in sequence"]
    CheckSequence -- No --> SingleFrame["Load just specified file"]
    
    FindSequence --> AskUser{"Ask user which\nfiles to load?"}
    AskUser -- Yes --> ShowDialog["Show sequence dialog"]
    AskUser -- No --> OperateSeq["Load sequence files"]
    ShowDialog --> OperateSeq
    
    SingleFile --> Operate["FileOp::operate()"]
    SingleFrame --> Operate
    OperateSeq --> Operate
    
    Operate --> FormatLoad["FileFormat::load()"]
    FormatLoad --> PostLoad["FileOp::postLoad()"]
    PostLoad --> End["Return Doc object"]
```

Sources: [src/app/file/file.cpp:210-235](), [src/app/file/file.cpp:348-508](), [src/app/file/file.cpp:788-924]()

### Sequence Detection and Loading

The system can detect frame sequences from filenames (like `sprite001.png`, `sprite002.png`) and load them as a single animation. This process involves:

1. Parsing the filename to identify numbering pattern
2. Searching for files with the same pattern
3. Optionally prompting the user about which frames to load
4. Loading each file as a separate frame

Sources: [src/app/file/file.cpp:374-483]()

## Saving Files

The save/export system converts a `Doc`/`Sprite` to a file format, with support for various options depending on the format.

### Save Process

1. Create a `FileOp` using `FileOp::createSaveDocumentOperation()`
2. Detect the appropriate `FileFormat` based on file extension
3. Check format compatibility with the sprite's properties (color mode, etc.)
4. Present format-specific options if needed
5. Execute the save operation, often in a background thread
6. Report completion or errors

```mermaid
flowchart TD
    Start["SaveFileCommand::onExecute()"] --> HasFile{"Document has\nassociated file?"}
    
    HasFile -- Yes --> SaveDirect["saveDocumentInBackground()"]
    HasFile -- No --> SaveAs["saveAsDialog()"]
    
    SaveAs --> UserCancel{"User cancelled?"}
    UserCancel -- Yes --> End
    UserCancel -- No --> SaveDirect
    
    SaveDirect --> CreateOp["FileOp::createSaveDocumentOperation()"]
    CreateOp --> DetectFormat["Detect format from extension"]
    DetectFormat --> CheckCompat["Check format compatibility"]
    
    CheckCompat --> HasOptions{"Format has options?"}
    HasOptions -- Yes --> ShowOptions["Show format options dialog"]
    HasOptions -- No --> CreateJob["Create SaveFileJob"]
    ShowOptions --> UserCancelOpt{"User cancelled?"}
    UserCancelOpt -- Yes --> End
    UserCancelOpt -- No --> CreateJob
    
    CreateJob --> RunJob["Run job (operate())"]
    RunJob --> FormatSave["FileFormat::save()"]
    FormatSave --> Complete["Job complete"]
    Complete --> UpdateDoc["Update document state\n(marked as saved)"]
    UpdateDoc --> End["End"]
```

Sources: [src/app/commands/cmd_save_file.cpp:264-303](), [src/app/commands/cmd_save_file.cpp:185-260](), [src/app/file/file.cpp:510-761]()

### Save File Commands

Aseprite provides three main commands for saving files:

1. **SaveFile**: Saves to the current filename if the document is associated with a file, otherwise behaves like SaveFileAs
2. **SaveFileAs**: Prompts for a new filename and saves the document
3. **SaveFileCopyAs**: Creates a copy of the document with different export options without changing the original document

Sources: [src/app/commands/cmd_save_file.cpp:264-326](), [src/app/commands/cmd_save_file.cpp:327-545]()

## File Export Options

Many file formats provide format-specific export options. The system provides a framework for formats to present custom UI for configuring these options.

### Format Options Framework

```mermaid
classDiagram
    class FormatOptions {
        <<interface>>
    }
    
    class GifOptions {
        -bool m_loop
        -bool m_preservePaletteOrder
        -int m_quality
        +setLoop(bool)
        +setPreservePaletteOrder(bool)
    }
    
    class PngOptions {
        -int m_compressionLevel
        -bool m_interlaced
        +setCompressionLevel(int)
        +setInterlaced(bool)
    }
    
    class WebPOptions {
        -Type m_type
        -float m_quality
        -int m_compression
        +setType(Type)
        +setQuality(float)
    }
    
    class TgaOptions {
        -int m_bitsPerPixel
        -bool m_compress
        +setBitsPerPixel(int)
        +setCompress(bool)
    }
    
    FormatOptions <|-- GifOptions
    FormatOptions <|-- PngOptions
    FormatOptions <|-- WebPOptions
    FormatOptions <|-- TgaOptions
    
    class FileFormat {
        +FormatOptionsPtr askUserForFormatOptions()
    }
    
    FileFormat --> FormatOptions : creates
```

Sources: [src/app/file/format_options.h](), [src/app/file/gif_format.cpp:865-896](), [src/app/file/png_format.cpp:500-536](), [src/app/file/webp_format.cpp:355-446](), [src/app/file/tga_format.cpp:305-341]()

### Export UI

The `ExportFileWindow` class provides a UI for configuring export options common to all formats, such as:

- Output filename and path
- Resize scale
- Area to export (whole canvas, selection, specific slice)
- Layers to include
- Frame range to export
- Animation direction
- Special optimizations (e.g., for Twitter)

After configuring common options, format-specific options may be presented through custom dialogs.

Sources: [src/app/ui/export_file_window.cpp:32-266](), [data/widgets/export_file.xml:1-57]()

## File Format Handler System

Aseprite implements a plugin-like system for file formats using the `FileFormat` base class. Each format registers itself with the system and declares what capabilities it supports.

### Format Registration

```mermaid
classDiagram
    class FileFormatsManager {
        -std::vector<FileFormat*> m_formats
        +registerFormat(FileFormat*)
        +getFileFormat(const std::string&)
    }
    
    class FileFormat {
        <<abstract>>
        +const char* name()
        +void getExtensions(base::paths&)
        +bool support(int flag)
        +bool load(FileOp*)
        +bool save(FileOp*)
    }
    
    FileFormatsManager o-- FileFormat : contains
    
    class GifFormat {
        +onGetName()
        +onGetExtensions()
        +onGetFlags()
        +onLoad()
        +onSave()
    }
    
    class PngFormat {
        +onGetName()
        +onGetExtensions()
        +onGetFlags()
        +onLoad()
        +onSave()
    }
    
    class JpegFormat {
        +onGetName()
        +onGetExtensions()
        +onGetFlags()
        +onLoad()
        +onSave()
    }
    
    FileFormat <|-- GifFormat
    FileFormat <|-- PngFormat
    FileFormat <|-- JpegFormat
```

Sources: [src/app/file/file_format.h:42-89](), [src/app/file/gif_format.cpp:71-91](), [src/app/file/png_format.cpp:34-53](), [src/app/file/webp_format.cpp:42-60]()

### Format Capabilities

Each format declares its capabilities through the `onGetFlags()` method, which returns a combination of the following flags:

| Flag | Description |
|------|-------------|
| FILE_SUPPORT_LOAD | Can load files |
| FILE_SUPPORT_SAVE | Can save files |
| FILE_SUPPORT_RGB | Supports RGB color mode |
| FILE_SUPPORT_RGBA | Supports RGB with alpha |
| FILE_SUPPORT_GRAY | Supports grayscale mode |
| FILE_SUPPORT_GRAYA | Supports grayscale with alpha |
| FILE_SUPPORT_INDEXED | Supports indexed color mode |
| FILE_SUPPORT_LAYERS | Supports multiple layers |
| FILE_SUPPORT_FRAMES | Supports animation frames |
| FILE_SUPPORT_PALETTES | Supports palettes |
| FILE_SUPPORT_SEQUENCES | Supports frame sequences as separate files |
| FILE_SUPPORT_GET_FORMAT_OPTIONS | Has format-specific options |
| FILE_ENCODE_ABSTRACT_IMAGE | Supports encoding via `FileAbstractImage` |

Sources: [src/app/file/file_format.h:18-34](), [src/app/file/gif_format.cpp:78-84](), [src/app/file/png_format.cpp:41-45](), [src/app/file/webp_format.cpp:49-52]()

## Format Options and Configuration

Most file formats provide format-specific export options. The system includes a framework for presenting these options through custom dialogs and preserving them in preferences.

### Common Format Options

```mermaid
flowchart TD
    Start["Save/Export command"] --> CreateOp["Create FileOp"]
    CreateOp --> DetectFormat["Detect file format"]
    DetectFormat --> HasOptions{"Format supports\noptions?"}
    
    HasOptions -- Yes --> AskForOptions["FileFormat::askUserForFormatOptions()"]
    AskForOptions --> ShowUI["Show format-specific UI"]
    ShowUI --> UserAccepts{"User accepts?"}
    
    UserAccepts -- Yes --> SaveOptions["Save options in preferences"]
    UserAccepts -- No --> Cancel["Cancel operation"]
    
    HasOptions -- No --> UseDefaults["Use default options"]
    SaveOptions --> Continue["Continue with save operation"]
    UseDefaults --> Continue
    
    Continue --> FormatSave["Format-specific save with options"]
    FormatSave --> End["Operation complete"]
    Cancel --> EndCancel["Operation cancelled"]
```

Sources: [src/app/file/gif_format.cpp:865-896](), [src/app/file/png_format.cpp:500-536](), [src/app/file/webp_format.cpp:355-446](), [src/app/file/tga_format.cpp:305-341]()

### Format-Specific Export Options

Here are examples of format-specific options available:

| Format | Options |
|--------|---------|
| GIF | Loop, quality, preserve palette order, dithering |
| PNG | Compression level, interlaced, optimize palette |
| WebP | Type (lossy/lossless), quality, compression |
| JPEG | Quality |
| TGA | Bits per pixel, compression |

Each format provides a custom dialog for configuring these options, and the settings are stored in preferences for reuse.

Sources: [src/app/file/webp_format.cpp:355-446](), [data/widgets/webp_options.xml:1-61]()

## Background Processing

File operations, especially saving large files, happen in background threads to keep the UI responsive.

### SaveFileJob

The `SaveFileJob` class extends the `Job` class to run file save operations in the background. It provides:

1. Progress reporting through the job system UI
2. Cancellation handling
3. Error reporting back to the main thread

```mermaid
classDiagram
    class Job {
        +startJob()
        +waitJob()
        +onJob()
        +jobProgress(double)
        +isCanceled()
    }
    
    class SaveFileJob {
        -FileOp* m_fop
        +showProgressWindow()
        +onJob()
        +ackFileOpProgress()
    }
    
    Job <|-- SaveFileJob
    
    class FileOp {
        +operate()
        +done()
        +setProgress()
        +hasError()
    }
    
    SaveFileJob --> FileOp : contains
```

Sources: [src/app/commands/cmd_save_file.cpp:49-85](), [src/app/commands/cmd_save_file.cpp:228-259]()

## Summary

The file operations system in Aseprite provides a flexible and extensible framework for loading and saving sprites in various formats. Its key strengths include:

1. **Extensibility**: New formats can be added by implementing the `FileFormat` interface
2. **Format-specific options**: Each format can provide custom export options
3. **Background processing**: Operations run in background threads to maintain UI responsiveness
4. **Sequence support**: Automatic handling of frame sequences for animations
5. **Export flexibility**: Support for exporting subsets of frames, layers, and regions

This system is central to Aseprite's functionality, enabling support for a wide range of file formats with format-specific optimizations and options.

Sources: [src/app/file/file.h:60-344](), [src/app/file/file.cpp:56-346](), [src/app/file/file_format.h:42-89]()

---

# Page: File Format System

# File Format System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/widgets/export_file.xml
- data/widgets/webp_options.xml
- src/app/commands/cmd_save_file.cpp
- src/app/commands/cmd_save_file.h
- src/app/file/bmp_format.cpp
- src/app/file/file.cpp
- src/app/file/file.h
- src/app/file/file_format.cpp
- src/app/file/file_format.h
- src/app/file/fli_format.cpp
- src/app/file/gif_format.cpp
- src/app/file/ico_format.cpp
- src/app/file/jpeg_format.cpp
- src/app/file/pcx_format.cpp
- src/app/file/png_format.cpp
- src/app/file/tga_format.cpp
- src/app/file/webp_format.cpp
- src/app/file/webp_options.h
- src/app/ui/export_file_window.cpp
- src/app/ui/export_file_window.h
- src/app/ui/layer_frame_comboboxes.cpp
- src/app/ui/layer_frame_comboboxes.h
- src/doc/frames_sequence.cpp
- src/doc/frames_sequence_tests.cpp

</details>



The File Format System provides a plugin-based architecture for loading and saving files in various image and animation formats. Each format (GIF, PNG, WebP, etc.) implements a common interface and registers capabilities, allowing the application to automatically detect and use the appropriate format for any file.

For information about the file operation lifecycle and background jobs, see [File Operations](#6.1). For export configuration and user interface, see [Export System and Options](#6.3). For details on specific format implementations, see [Format Implementations](#6.4).

## Architecture Overview

The file format system is built around three core components: the `FileFormat` interface that defines the contract for format implementations, the `FileFormatsManager` singleton that maintains a registry of available formats, and the `FileOp` class that orchestrates load/save operations using the appropriate format.

```mermaid
graph TB
    subgraph "Format Registry"
        FFM[FileFormatsManager<br/>Singleton Registry]
        GifFmt[GifFormat]
        PngFmt[PngFormat]
        WebPFmt[WebPFormat]
        JpegFmt[JpegFormat]
        BmpFmt[BmpFormat]
        TgaFmt[TgaFormat]
        OtherFmts[FliFormat, PcxFormat<br/>IcoFormat, etc.]
        
        FFM -->|manages| GifFmt
        FFM -->|manages| PngFmt
        FFM -->|manages| WebPFmt
        FFM -->|manages| JpegFmt
        FFM -->|manages| BmpFmt
        FFM -->|manages| TgaFmt
        FFM -->|manages| OtherFmts
    end
    
    subgraph "Core Interface"
        FileFormat["FileFormat<br/>Abstract Base Class"]
        
        FileFormat -->|"onGetName()"| Name["Returns format name"]
        FileFormat -->|"onGetExtensions()"| Exts["Returns file extensions"]
        FileFormat -->|"onGetFlags()"| Flags["Returns capability flags"]
        FileFormat -->|"onLoad(FileOp*)"| Load["Loads document"]
        FileFormat -->|"onSave(FileOp*)"| Save["Saves document"]
        FileFormat -->|"onAskUserForFormatOptions()"| Options["Shows format options dialog"]
    end
    
    subgraph "File Operations"
        FileOp["FileOp<br/>Operation Manager"]
        DetectFormat["dio::detect_format()<br/>dio::detect_format_by_file_extension()"]
        
        FileOp -->|"uses"| DetectFormat
        DetectFormat -->|"queries"| FFM
        FFM -->|"returns"| FileFormat
        FileOp -->|"calls load() or save()"| FileFormat
    end
    
    GifFmt -.implements.-> FileFormat
    PngFmt -.implements.-> FileFormat
    WebPFmt -.implements.-> FileFormat
    JpegFmt -.implements.-> FileFormat
    BmpFmt -.implements.-> FileFormat
    TgaFmt -.implements.-> FileFormat
    OtherFmts -.implements.-> FileFormat
```

Sources: [src/app/file/file_format.h:45-89](), [src/app/file/file.cpp:367-374](), [src/app/file/file.cpp:535-543]()

## FileFormat Interface

The `FileFormat` class is an abstract base that all format implementations must inherit from. It defines the contract for format capabilities, loading, saving, and user interaction.

### Core Virtual Methods

| Method | Purpose | Required |
|--------|---------|----------|
| `onGetName()` | Returns the format identifier (e.g., "gif", "png") | Yes |
| `onGetExtensions()` | Populates a list of supported file extensions | Yes |
| `onGetDioFormat()` | Returns the dio::FileFormat enum value | Yes |
| `onGetFlags()` | Returns bitwise-OR of capability flags | Yes |
| `onLoad()` | Loads a document from a file | If FILE_SUPPORT_LOAD |
| `onSave()` | Saves a document to a file | If FILE_SUPPORT_SAVE |
| `onPostLoad()` | Post-load processing (e.g., color space dialogs) | Optional |
| `onAskUserForFormatOptions()` | Shows format-specific options dialog | If FILE_SUPPORT_GET_FORMAT_OPTIONS |

### Example Format Implementation Structure

```mermaid
classDiagram
    class FileFormat {
        <<abstract>>
        +name() string
        +getExtensions() paths
        +dioFormat() dio::FileFormat
        +load(FileOp*) bool
        +save(FileOp*) bool
        +postLoad(FileOp*) bool
        +askUserForFormatOptions(FileOp*) FormatOptionsPtr
        +support(int flags) bool
        #onGetName()* string
        #onGetExtensions(paths&)* void
        #onGetDioFormat()* dio::FileFormat
        #onGetFlags()* int
        #onLoad(FileOp*)* bool
        #onSave(FileOp*) bool
        #onPostLoad(FileOp*) bool
        #onAskUserForFormatOptions(FileOp*) FormatOptionsPtr
    }
    
    class GifFormat {
        +onGetName() "gif"
        +onGetExtensions() ["gif"]
        +onGetDioFormat() GIF_ANIMATION
        +onGetFlags() LOAD|SAVE|RGB|RGBA|GRAY|GRAYA|INDEXED|FRAMES|PALETTES|GET_FORMAT_OPTIONS|ENCODE_ABSTRACT_IMAGE|GIF_ANI_LIMITATIONS
        +onLoad(FileOp*) bool
        +onSave(FileOp*) bool
        +onAskUserForFormatOptions(FileOp*) FormatOptionsPtr
    }
    
    class PngFormat {
        +onGetName() "png"
        +onGetExtensions() ["png"]
        +onGetDioFormat() PNG_IMAGE
        +onGetFlags() LOAD|SAVE|RGB|RGBA|GRAY|GRAYA|INDEXED|SEQUENCES|PALETTE_WITH_ALPHA|ENCODE_ABSTRACT_IMAGE
        +onLoad(FileOp*) bool
        +onSave(FileOp*) bool
        +loadColorSpace() ColorSpaceRef
        +saveColorSpace() void
    }
    
    class WebPFormat {
        +onGetName() "webp"
        +onGetExtensions() ["webp"]
        +onGetDioFormat() WEBP_ANIMATION
        +onGetFlags() LOAD|SAVE|RGB|RGBA|FRAMES|GET_FORMAT_OPTIONS|ENCODE_ABSTRACT_IMAGE
        +onLoad(FileOp*) bool
        +onSave(FileOp*) bool
        +onAskUserForFormatOptions(FileOp*) FormatOptionsPtr
    }
    
    FileFormat <|-- GifFormat
    FileFormat <|-- PngFormat
    FileFormat <|-- WebPFormat
```

Sources: [src/app/file/file_format.h:45-94](), [src/app/file/gif_format.cpp:71-91](), [src/app/file/png_format.cpp:34-54](), [src/app/file/webp_format.cpp:42-60]()

## Capability Flags System

Formats advertise their capabilities through bitwise flags returned from `onGetFlags()`. This allows `FileOp` and other components to validate operations before attempting them.

### Capability Flag Reference

```mermaid
graph LR
    subgraph "Operation Support"
        LOAD["FILE_SUPPORT_LOAD<br/>0x00000001"]
        SAVE["FILE_SUPPORT_SAVE<br/>0x00000002"]
    end
    
    subgraph "Color Mode Support"
        RGB["FILE_SUPPORT_RGB<br/>0x00000004"]
        RGBA["FILE_SUPPORT_RGBA<br/>0x00000008"]
        GRAY["FILE_SUPPORT_GRAY<br/>0x00000010"]
        GRAYA["FILE_SUPPORT_GRAYA<br/>0x00000020"]
        INDEXED["FILE_SUPPORT_INDEXED<br/>0x00000040"]
    end
    
    subgraph "Feature Support"
        LAYERS["FILE_SUPPORT_LAYERS<br/>0x00000080"]
        FRAMES["FILE_SUPPORT_FRAMES<br/>0x00000100"]
        PALETTES["FILE_SUPPORT_PALETTES<br/>0x00000200"]
        SEQUENCES["FILE_SUPPORT_SEQUENCES<br/>0x00000400"]
        TAGS["FILE_SUPPORT_TAGS<br/>0x00001000"]
        BIG_PAL["FILE_SUPPORT_BIG_PALETTES<br/>0x00002000"]
        PAL_ALPHA["FILE_SUPPORT_PALETTE_WITH_ALPHA<br/>0x00004000"]
    end
    
    subgraph "Special Capabilities"
        GET_OPTS["FILE_SUPPORT_GET_FORMAT_OPTIONS<br/>0x00000800"]
        ABSTRACT["FILE_ENCODE_ABSTRACT_IMAGE<br/>0x00008000"]
        GIF_LIMIT["FILE_GIF_ANI_LIMITATIONS<br/>0x00010000"]
    end
```

| Flag | Hex Value | Meaning |
|------|-----------|---------|
| `FILE_SUPPORT_LOAD` | 0x00000001 | Can load files |
| `FILE_SUPPORT_SAVE` | 0x00000002 | Can save files |
| `FILE_SUPPORT_RGB` | 0x00000004 | Supports RGB color mode |
| `FILE_SUPPORT_RGBA` | 0x00000008 | Supports RGBA (with alpha channel) |
| `FILE_SUPPORT_GRAY` | 0x00000010 | Supports grayscale mode |
| `FILE_SUPPORT_GRAYA` | 0x00000020 | Supports grayscale with alpha |
| `FILE_SUPPORT_INDEXED` | 0x00000040 | Supports indexed/palette mode |
| `FILE_SUPPORT_LAYERS` | 0x00000080 | Supports multiple layers |
| `FILE_SUPPORT_FRAMES` | 0x00000100 | Supports animation frames |
| `FILE_SUPPORT_PALETTES` | 0x00000200 | Supports multiple palettes |
| `FILE_SUPPORT_SEQUENCES` | 0x00000400 | Saves animation as file sequence |
| `FILE_SUPPORT_GET_FORMAT_OPTIONS` | 0x00000800 | Has format-specific save options |
| `FILE_SUPPORT_TAGS` | 0x00001000 | Supports frame tags/markers |
| `FILE_SUPPORT_BIG_PALETTES` | 0x00002000 | Supports palettes with >256 colors |
| `FILE_SUPPORT_PALETTE_WITH_ALPHA` | 0x00004000 | Supports alpha in palette entries |
| `FILE_ENCODE_ABSTRACT_IMAGE` | 0x00008000 | Supports FileAbstractImage encoding |
| `FILE_GIF_ANI_LIMITATIONS` | 0x00010000 | Has GIF-style animation limitations |

The `support()` method checks if specific flags are set: [src/app/file/file_format.h:71]()

Sources: [src/app/file/file_format.h:18-34](), [src/app/file/gif_format.cpp:78-84](), [src/app/file/png_format.cpp:41-46]()

## Format Detection and Selection

When loading or saving a file, `FileOp` must determine which format to use. This process uses the `dio::detect_format()` functions and queries the `FileFormatsManager`.

### Format Detection Flow

```mermaid
sequenceDiagram
    participant FileOp
    participant DetectFormat as dio::detect_format()
    participant FFM as FileFormatsManager
    participant Format as FileFormat
    
    Note over FileOp: Load Operation
    FileOp->>DetectFormat: detect_format(filename)
    DetectFormat->>DetectFormat: Read file header bytes
    DetectFormat-->>FileOp: Return dio::FileFormat enum
    FileOp->>FFM: getFileFormat(dioFormat)
    FFM-->>FileOp: Return FileFormat*
    FileOp->>Format: Check support(FILE_SUPPORT_LOAD)
    Format-->>FileOp: Return true/false
    
    Note over FileOp: Save Operation
    FileOp->>DetectFormat: detect_format_by_file_extension(filename)
    DetectFormat->>DetectFormat: Parse file extension
    DetectFormat-->>FileOp: Return dio::FileFormat enum
    FileOp->>FFM: getFileFormat(dioFormat)
    FFM-->>FileOp: Return FileFormat*
    FileOp->>Format: Check support(FILE_SUPPORT_SAVE)
    Format-->>FileOp: Return true/false
```

### Extension Retrieval for File Dialogs

The functions `get_readable_extensions()` and `get_writable_extensions()` iterate through all registered formats to build extension lists for file selection dialogs:

```mermaid
graph TD
    GetExts["get_readable_extensions()<br/>get_writable_extensions()"]
    FFM["FileFormatsManager::instance()"]
    Iterate["Iterate all FileFormat*"]
    CheckFlags{"Check support()<br/>flags"}
    GetFormatExts["format->getExtensions(paths)"]
    Accumulate["Accumulate to result list"]
    
    GetExts --> FFM
    FFM --> Iterate
    Iterate --> CheckFlags
    CheckFlags -->|"Supports operation"| GetFormatExts
    CheckFlags -->|"Does not support"| Iterate
    GetFormatExts --> Accumulate
    Accumulate --> Iterate
```

Sources: [src/app/file/file.cpp:189-208](), [src/app/file/file.cpp:367-374](), [src/app/file/file.cpp:535-543]()

## Format-Specific Options

Many formats support configurable options (compression level, quality, loop settings, etc.). The format options system allows formats to store and retrieve these preferences.

### FormatOptions Hierarchy

```mermaid
classDiagram
    class FormatOptions {
        <<abstract>>
        +~FormatOptions()
    }
    
    class GifOptions {
        +quantizer: render::Dithering::Algorithm
        +dither: render::Dithering
        +interlaced: bool
        +preservePaletteOrder: bool
    }
    
    class WebPOptions {
        <<enum>> Type
        +loop: bool
        +type: Type
        +compression: int
        +imageHint: WebPImageHint
        +quality: double
        +imagePreset: WebPPreset
    }
    
    class PngOptions {
        +chunks: vector~Chunk~
        +isEmpty() bool
        +addChunk(Chunk) void
    }
    
    class TgaOptions {
        +bitsPerPixel: int
        +compress: bool
    }
    
    class JpegOptions {
        +quality: float
    }
    
    FormatOptions <|-- GifOptions
    FormatOptions <|-- WebPOptions
    FormatOptions <|-- PngOptions
    FormatOptions <|-- TgaOptions
    FormatOptions <|-- JpegOptions
```

### Options Lifecycle

When a format supports `FILE_SUPPORT_GET_FORMAT_OPTIONS`, the following flow occurs:

```mermaid
sequenceDiagram
    participant FileOp
    participant Format
    participant Dialog as Format Options Dialog
    participant Prefs as Preferences
    participant Doc
    
    Note over FileOp: During Save Operation Creation
    FileOp->>Format: support(FILE_SUPPORT_GET_FORMAT_OPTIONS)
    Format-->>FileOp: true
    FileOp->>Format: askUserForFormatOptions(fop)
    
    Note over Format: If UI available
    Format->>Prefs: Load saved preferences
    Format->>Doc: Get document's format options
    Format->>Dialog: Show options dialog
    Dialog-->>Format: User selections
    Format->>Prefs: Save user selections
    Format-->>FileOp: Return FormatOptionsPtr
    
    Note over FileOp: Store in FileOp
    FileOp->>FileOp: m_formatOptions = opts
    FileOp->>Doc: setFormatOptions(opts)
    
    Note over FileOp: During Encoding
    FileOp->>FileOp: formatOptionsForSaving<T>()
    FileOp->>Format: onSave(fop)
    Format->>FileOp: Get format options
    Format->>Format: Apply options during encoding
```

The `FileOp` provides helper methods to retrieve format options:
- `formatOptions()`: Returns current format options
- `formatOptionsForSaving<T>()`: Returns options for saving, creating defaults if needed
- `formatOptionsOfDocument<T>()`: Returns options from document when it was loaded

Sources: [src/app/file/file.cpp:744-753](), [src/app/file/file.h:196-229](), [src/app/file/webp_format.cpp:355-446](), [src/app/file/gif_format.cpp:1440-1630]()

## Abstract Image Encoding

Formats with the `FILE_ENCODE_ABSTRACT_IMAGE` flag can encode images with on-the-fly transformations without modifying the source document. This is essential for resize-on-export functionality.

### FileAbstractImage Interface

```mermaid
classDiagram
    class FileAbstractImage {
        <<interface>>
        +width() int
        +height() int
        +spec() ImageSpec
        +osColorSpace() ColorSpaceRef
        +needAlpha() bool
        +isOpaque() bool
        +frames() int
        +frameDuration(frame) int
        +palette(frame) Palette*
        +palettes() PalettesList
        +getScaledImage() ImageRef
        +getScanline(y) uint8_t*
        +renderFrame(frame, bounds, dst) void
    }
    
    class FileAbstractImageImpl {
        -m_doc: Doc*
        -m_sprite: Sprite*
        -m_spec: ImageSpec
        -m_scale: PointF
        -m_tmpScaledImage: ImageRef
        -m_tmpUnscaledRender: ImageRef
        +setSpecSize(fullCanvasSize, frameSize) void
        +setUnscaledImageToSave(frame, image) void
        +setScale(scale) void
        -needResize() bool
    }
    
    class FileOp {
        -m_abstractImage: FileAbstractImageImpl*
        +abstractImageToSave() FileAbstractImage*
        +setOnTheFlyScale(scale) void
        -makeAbstractImage() void
    }
    
    FileAbstractImage <|.. FileAbstractImageImpl
    FileOp *-- FileAbstractImageImpl
```

### Abstract Image Usage Flow

When saving with on-the-fly scaling:

```mermaid
sequenceDiagram
    participant SaveCmd as SaveFileCopyAsCommand
    participant FileOp
    participant AbstractImg as FileAbstractImageImpl
    participant Format as FileFormat
    participant Encoder as Format Encoder
    
    SaveCmd->>FileOp: checkIfFormatSupportResizeOnTheFly(filename)
    FileOp->>Format: support(FILE_ENCODE_ABSTRACT_IMAGE)
    Format-->>FileOp: true
    
    SaveCmd->>FileOp: setOnTheFlyScale(scale)
    FileOp->>FileOp: makeAbstractImage()
    FileOp->>AbstractImg: Create FileAbstractImageImpl
    AbstractImg->>AbstractImg: setScale(scale)
    
    SaveCmd->>FileOp: operate()
    FileOp->>Format: save(fop)
    Format->>FileOp: abstractImageToSave()
    FileOp-->>Format: Return FileAbstractImage*
    
    loop For each frame or scanline
        Format->>AbstractImg: getScanline(y) or renderFrame()
        AbstractImg->>AbstractImg: Resize on-the-fly if needed
        AbstractImg-->>Format: Return scaled data
        Format->>Encoder: Write to file
    end
```

The implementation automatically handles:
- Scaling images to specified dimensions
- Rendering composite frames from layers
- Avoiding memory-intensive full image copies when possible
- Providing scanline-by-scanline access for efficient encoding

Sources: [src/app/file/file.cpp:58-187](), [src/app/file/file.cpp:764-771](), [src/app/commands/cmd_save_file.cpp:444-445](), [src/app/file/webp_format.cpp:244-350](), [src/app/file/png_format.cpp:487-608]()

## Validation and Compatibility Checking

Before saving, `FileOp::createSaveDocumentOperation()` validates that the format supports the document's characteristics, generating warnings for incompatible features.

### Validation Process

```mermaid
graph TD
    CreateSave["FileOp::createSaveDocumentOperation()"]
    GetFormat["Get format by extension"]
    CheckColor{"Check color mode<br/>support"}
    CheckFrames{"Check frame<br/>support"}
    CheckLayers{"Check layer<br/>support"}
    CheckPalettes{"Check palette<br/>support"}
    CheckTags{"Check tag<br/>support"}
    CheckBigPal{"Check big palette<br/>support"}
    CheckPalAlpha{"Check palette alpha<br/>support"}
    CheckGifLimits{"Check GIF<br/>limitations"}
    ShowWarnings["Show warning dialog<br/>if any issues"]
    AllowSave{"User confirms<br/>or non-fatal"}
    CreateFileOp["Create FileOp"]
    ReturnNull["Return nullptr"]
    
    CreateSave --> GetFormat
    GetFormat --> CheckColor
    CheckColor -->|"Not supported"| ShowWarnings
    CheckColor -->|"Supported"| CheckFrames
    CheckFrames -->|"Issue"| ShowWarnings
    CheckFrames -->|"OK"| CheckLayers
    CheckLayers -->|"Issue"| ShowWarnings
    CheckLayers -->|"OK"| CheckPalettes
    CheckPalettes -->|"Issue"| ShowWarnings
    CheckPalettes -->|"OK"| CheckTags
    CheckTags -->|"Issue"| ShowWarnings
    CheckTags -->|"OK"| CheckBigPal
    CheckBigPal -->|"Issue"| ShowWarnings
    CheckBigPal -->|"OK"| CheckPalAlpha
    CheckPalAlpha -->|"Issue"| ShowWarnings
    CheckPalAlpha -->|"OK"| CheckGifLimits
    CheckGifLimits -->|"Issue"| ShowWarnings
    CheckGifLimits -->|"OK"| AllowSave
    ShowWarnings --> AllowSave
    AllowSave -->|"Yes"| CreateFileOp
    AllowSave -->|"No"| ReturnNull
```

### Example Compatibility Checks

From `FileOp::createSaveDocumentOperation()`:

| Check | Format Flag | Action |
|-------|-------------|--------|
| RGB mode support | `FILE_SUPPORT_RGB` | Fatal error if not supported |
| Alpha channel | `FILE_SUPPORT_RGBA` or `FILE_SUPPORT_GRAYA` | Warning if needed but not supported |
| Grayscale mode | `FILE_SUPPORT_GRAY` | Fatal error if not supported |
| Indexed mode | `FILE_SUPPORT_INDEXED` | Fatal error if not supported |
| Multiple frames | `FILE_SUPPORT_FRAMES` or `FILE_SUPPORT_SEQUENCES` | Warning if >1 frame |
| Multiple layers | `FILE_SUPPORT_LAYERS` | Warning if >1 layer |
| Palette changes | `FILE_SUPPORT_PALETTES` or `FILE_SUPPORT_SEQUENCES` | Warning if multiple palettes |
| Frame tags | `FILE_SUPPORT_TAGS` | Warning if tags exist |
| Palettes >256 colors | `FILE_SUPPORT_BIG_PALETTES` | Warning if palette exceeds 256 |
| Palette alpha | `FILE_SUPPORT_PALETTE_WITH_ALPHA` | Warning if palette has alpha |
| GIF frame duration | `FILE_GIF_ANI_LIMITATIONS` | Warning for <20ms or non-10ms multiples |

Sources: [src/app/file/file.cpp:545-689]()

## Implementing a New Format

To add support for a new file format:

### 1. Create Format Class

Inherit from `FileFormat` and implement required methods:

```
class MyFormat : public FileFormat {
  const char* onGetName() const override { return "myformat"; }
  
  void onGetExtensions(base::paths& exts) const override {
    exts.push_back("myext");
  }
  
  dio::FileFormat onGetDioFormat() const override {
    return dio::FileFormat::MY_FORMAT;
  }
  
  int onGetFlags() const override {
    return FILE_SUPPORT_LOAD | FILE_SUPPORT_SAVE |
           FILE_SUPPORT_RGB | FILE_SUPPORT_RGBA |
           FILE_SUPPORT_FRAMES | FILE_ENCODE_ABSTRACT_IMAGE;
  }
  
  bool onLoad(FileOp* fop) override;
  bool onSave(FileOp* fop) override;
};
```

### 2. Implement Loading

```
bool MyFormat::onLoad(FileOp* fop) {
  // Open file
  FileHandle handle(open_file_with_exception(fop->filename(), "rb"));
  FILE* fp = handle.get();
  
  // Read header and validate
  MyFormatHeader header;
  if (!readHeader(fp, &header)) {
    fop->setError("Invalid header\n");
    return false;
  }
  
  // Create sprite
  Sprite* sprite = new Sprite(ImageSpec(ColorMode::RGB, width, height), 256);
  
  // Read palette if applicable
  for (int i = 0; i < numColors; i++) {
    fop->sequenceSetColor(i, r, g, b);
  }
  
  // Read frames
  for (frame_t f = 0; f < numFrames; f++) {
    ImageRef image = fop->sequenceImageToLoad(pixelFormat, width, height);
    // Read image data...
    fop->setProgress((double)f / numFrames);
    if (fop->isStop()) break;
  }
  
  fop->createDocument(sprite);
  return true;
}
```

### 3. Implement Saving

For formats with `FILE_ENCODE_ABSTRACT_IMAGE`:

```
bool MyFormat::onSave(FileOp* fop) {
  FileHandle handle(open_file_with_exception_sync_on_close(fop->filename(), "wb"));
  const FileAbstractImage* img = fop->abstractImageToSave();
  
  // Write header
  writeHeader(handle.get(), img->width(), img->height(), img->frames());
  
  // Write palette if needed
  const Palette* pal = img->palette(0);
  // ...
  
  // For scanline-based encoding:
  for (int y = 0; y < img->height(); y++) {
    const uint8_t* scanline = img->getScanline(y);
    fwrite(scanline, 1, bytesPerLine, handle.get());
  }
  
  // Or for frame-based encoding:
  for (frame_t f = 0; f < img->frames(); f++) {
    img->renderFrame(f, bounds, dstImage.get());
    // Encode frame...
    fop->setProgress((double)f / img->frames());
  }
  
  return true;
}
```

### 4. Register Format

Add factory function and register in `FileFormatsManager`:

```
FileFormat* CreateMyFormat() {
  return new MyFormat;
}
```

Sources: [src/app/file/gif_format.cpp:71-96](), [src/app/file/webp_format.cpp:42-65](), [src/app/file/png_format.cpp:34-59](), [src/app/file/tga_format.cpp:33-54]()

---

# Page: Export System and Options

# Import/Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/widgets/export_file.xml
- data/widgets/webp_options.xml
- src/app/commands/cmd_save_file.cpp
- src/app/commands/cmd_save_file.h
- src/app/file/bmp_format.cpp
- src/app/file/file.cpp
- src/app/file/file.h
- src/app/file/file_format.cpp
- src/app/file/file_format.h
- src/app/file/fli_format.cpp
- src/app/file/gif_format.cpp
- src/app/file/ico_format.cpp
- src/app/file/jpeg_format.cpp
- src/app/file/pcx_format.cpp
- src/app/file/png_format.cpp
- src/app/file/tga_format.cpp
- src/app/file/webp_format.cpp
- src/app/file/webp_options.h
- src/app/ui/export_file_window.cpp
- src/app/ui/export_file_window.h
- src/app/ui/layer_frame_comboboxes.cpp
- src/app/ui/layer_frame_comboboxes.h
- src/doc/frames_sequence.cpp
- src/doc/frames_sequence_tests.cpp

</details>



This document explains Aseprite's system for importing files into the application and exporting documents to various formats. The Import/Export system handles loading and saving files in different file formats, converting between formats, and specialized export features like sprite sheets. For details about specific file formats like the Aseprite (.ase/.aseprite) format, see [Aseprite Format](#5.2).

## Overview

The Import/Export subsystem in Aseprite provides functionality for loading various image formats into the application and saving or exporting documents in different formats. It includes support for:

1. Loading individual files and image sequences
2. Saving documents in various formats
3. Exporting sprite sheets
4. Format-specific options for exports
5. Export region selection (frames, layers, areas)

```mermaid
graph TD
    subgraph "User Interface"
        Commands["Commands\n(SaveFileCommand, ExportCommand)"]
        ExportDialog["Export Dialog\n(ExportFileWindow)"]
        SpriteSheetDialog["Sprite Sheet Dialog\n(ExportSpriteSheetWindow)"]
        FormatOptions["Format-specific Options\n(GIF Options, WebP Options, etc.)"]
    end

    subgraph "Core Export System"
        FileOp["FileOp\nFile Operation Manager"]
        DocExporter["DocExporter\nSprite Sheet Generation"]
        FileFormat["FileFormat\nAbstract Base Class"]
        FileFormatsManager["FileFormatsManager\nFormat Registry"]
    end

    subgraph "Format Implementations"
        PngFormat["PngFormat"]
        GifFormat["GifFormat"]
        WebPFormat["WebPFormat"]
        JpegFormat["JpegFormat"]
        BmpFormat["BmpFormat"]
        TgaFormat["TgaFormat"]
        OtherFormats["Other Formats..."]
    end

    Commands --> ExportDialog
    Commands --> SpriteSheetDialog
    Commands --> FileOp
    
    ExportDialog --> FileOp
    SpriteSheetDialog --> DocExporter
    FormatOptions --> FileOp
    
    FileOp --> FileFormatsManager
    FileFormatsManager --> FileFormat
    
    FileFormat --> PngFormat
    FileFormat --> GifFormat
    FileFormat --> WebPFormat
    FileFormat --> JpegFormat
    FileFormat --> BmpFormat
    FileFormat --> TgaFormat
    FileFormat --> OtherFormats
    
    DocExporter --> FileOp
```

Sources:
- [src/app/file/file.h:148-229](). Core file operation classes
- [src/app/file/file.cpp:189-268](). File format detection and utility functions
- [src/app/file/file_format.h](). FileFormat abstract base class 
- [src/app/commands/cmd_save_file.cpp](). Save file command implementation
- [src/app/commands/cmd_export_sprite_sheet.cpp:313-545](). Export sprite sheet command implementation

## Supported Formats

Aseprite supports various file formats for import and export, each with different capabilities.

| Format | Extension | Import | Export | Animation | Features |
|--------|-----------|:------:|:------:|:---------:|----------|
| Aseprite | .ase, .aseprite | ✓ | ✓ | ✓ | Full support for all Aseprite features |
| PNG | .png | ✓ | ✓ | - | RGB, RGBA, Indexed, Grayscale |
| GIF | .gif | ✓ | ✓ | ✓ | Animation, transparency |
| WebP | .webp | ✓ | ✓ | ✓ | Animation, lossy/lossless compression |
| JPEG | .jpg, .jpeg | ✓ | ✓ | - | RGB, quality settings |
| BMP | .bmp | ✓ | ✓ | - | RGB, compression options |
| TGA | .tga | ✓ | ✓ | - | RGB, RGBA, compression options |
| FLI/FLC | .fli, .flc | ✓ | ✓ | ✓ | Animation |
| Sprite Sheet | (various) | ✓ | ✓ | ✓ | Multi-format export, JSON data |

Sources:
- [src/app/file/png_format.cpp:41-46](). PNG format flags
- [src/app/file/gif_format.cpp:79-84](). GIF format flags
- [src/app/file/webp_format.cpp:49-52](). WebP format flags 
- [src/app/file/jpeg_format.cpp](). JPEG format flags
- [src/app/file/bmp_format.cpp:62-66](). BMP format flags
- [src/app/file/tga_format.cpp:40-45](). TGA format flags
- [src/app/file/fli_format.cpp](). FLI format flags

## File Format System

The file format system is based on an abstract `FileFormat` class that each specific format implements.

```mermaid
classDiagram
    class FileFormat {
        <<abstract>>
        +onGetName() : const char*
        +onGetExtensions(paths) : void
        +onGetDioFormat() : dio::FileFormat
        +onGetFlags() : int
        +onLoad(FileOp*) : bool
        +onSave(FileOp*) : bool
        +onAskUserForFormatOptions(FileOp*) : FormatOptionsPtr
    }
    
    class PngFormat {
        +onLoad(FileOp*) : bool
        +onSave(FileOp*) : bool
        -loadColorSpace(png_structp, png_infop) : gfx::ColorSpaceRef
        -saveColorSpace(png_structp, png_infop, gfx::ColorSpace*)
    }
    
    class GifFormat {
        +onLoad(FileOp*) : bool
        +onSave(FileOp*) : bool
        +onAskUserForFormatOptions(FileOp*) : FormatOptionsPtr
    }
    
    class WebPFormat {
        +onLoad(FileOp*) : bool
        +onSave(FileOp*) : bool
        +onAskUserForFormatOptions(FileOp*) : FormatOptionsPtr
    }
    
    class FileFormatsManager {
        -formats : std::vector<FileFormat*>
        +instance() : FileFormatsManager*
        +registerFormat(FileFormat*) : void
        +getFileFormat(dio::FileFormat) : FileFormat*
    }
    
    FileFormat <|-- PngFormat
    FileFormat <|-- GifFormat
    FileFormat <|-- WebPFormat
    FileFormatsManager o-- FileFormat
```

### Format Registration and Selection

All file formats are registered with the `FileFormatsManager`, which maintains a list of available formats. When loading or saving a file, the appropriate format is selected based on the file extension.

Sources:
- [src/app/file/file_format.h](). FileFormat base class
- [src/app/file/file.cpp:189-199](). File format detection methods

### Format Flags

Each format implementation provides flags to indicate its capabilities:

```
FILE_SUPPORT_LOAD           - Can load files
FILE_SUPPORT_SAVE           - Can save files
FILE_SUPPORT_RGB            - Supports RGB color mode
FILE_SUPPORT_RGBA           - Supports RGBA (with alpha)
FILE_SUPPORT_GRAY           - Supports grayscale
FILE_SUPPORT_GRAYA          - Supports grayscale with alpha
FILE_SUPPORT_INDEXED        - Supports indexed color
FILE_SUPPORT_FRAMES         - Supports animation frames
FILE_SUPPORT_PALETTES       - Supports palettes
FILE_SUPPORT_SEQUENCES      - Supports loading image sequences
FILE_SUPPORT_GET_FORMAT_OPTIONS - Has format-specific options
FILE_ENCODE_ABSTRACT_IMAGE  - Can use abstract image encoding
```

Sources:
- [src/app/file/file_format.h](). Format capability flags
- [src/app/file/png_format.cpp:41-46](). PNG format flags example

## Import Process

The import (loading) process uses the `FileOp` class, which manages the loading of documents and provides an abstraction for different file formats.

```mermaid
sequenceDiagram
    participant User
    participant App
    participant FileOp
    participant FileFormat
    participant FormatImpl
    
    User->>App: Open File
    App->>FileOp: createLoadDocumentOperation()
    FileOp->>FileOp: Detect file format
    FileOp->>FormatImpl: onLoad()
    FormatImpl->>FileOp: Create document
    FormatImpl->>FileOp: Add frames/layers
    FileOp->>App: Return document
    App->>User: Display loaded document
```

### Loading Sequences

Aseprite can detect and load image sequences based on file naming patterns. When loading a file with a numeric pattern in its name (e.g., `animation001.png`), Aseprite can detect and load the entire sequence as frames.

Sources:
- [src/app/file/file.cpp:348-407](). Sequence detection and loading logic

### Format-Specific Loading

Each format has its own loading implementation in the `onLoad()` method, which handles format-specific details like color modes, transparency, and animation.

For example, the GIF format loads animation frames, handling transparency and delays between frames, while the PNG format handles color profiles and various pixel formats.

Sources:
- [src/app/file/file.cpp:209-245](). Core document loading function
- [src/app/file/gif_format.cpp:188-367](). GIF format loading implementation

## Export Process

The export process allows saving documents in various formats, with options specific to each format.

```mermaid
sequenceDiagram
    participant User
    participant SaveCommand
    participant ExportWindow
    participant FileOp
    participant FormatOptions
    participant FormatImpl
    
    User->>SaveCommand: Execute Save/Export
    alt Direct Save
        SaveCommand->>FileOp: createSaveDocumentOperation()
    else With UI
        SaveCommand->>ExportWindow: Show dialog
        ExportWindow->>User: Configure export
        User->>ExportWindow: Set options
        ExportWindow->>SaveCommand: Return options
        SaveCommand->>FileOp: createSaveDocumentOperation()
    end
    
    opt Format has options
        FileOp->>FormatOptions: Ask for format options
        FormatOptions->>User: Show options dialog
        User->>FormatOptions: Configure format
        FormatOptions->>FileOp: Return format options
    end
    
    FileOp->>FormatImpl: onSave()
    FormatImpl->>FileOp: Process and save file
    FileOp->>SaveCommand: Save complete
    SaveCommand->>User: Show result
```

### Export Window

The export window (`ExportFileWindow`) provides options for exporting documents, including:

- Output file name and format
- Resize scale
- Area to export (entire sprite, selection, etc.)
- Layers to export
- Frames to export
- Animation direction
- Special options (pixel ratio, Twitter optimization)

Sources:
- [src/app/ui/export_file_window.cpp:32-97](). Export window initialization
- [src/app/ui/export_file_window.cpp:164-172](). Export window resize options
- [data/widgets/export_file.xml](). Export window UI definition

### Region of Interest (ROI)

The `FileOpROI` class defines what part of the document to export, including:

- Document bounds
- Specific slice
- Frame tag
- Frame sequence

This allows exporting only selected frames, layers, or regions of the sprite.

Sources:
- [src/app/file/file.h:69-103](). FileOpROI class definition
- [src/app/file/file.cpp:278-332](). FileOpROI implementation

## Sprite Sheet Export

Sprite sheet export is a specialized export feature that allows exporting all frames of an animation into a single image file, with options for arrangement and metadata.

```mermaid
graph TD
    Start["Export Sprite Sheet Command"]
    Window["ExportSpriteSheetWindow"]
    Configure["Configure Options"]
    Create["DocExporter::exportSheet()"]
    Generate["Generate Sprite Sheet"]
    SaveImage["Save Image File"]
    SaveData["Save JSON Data"]
    
    Start --> Window
    Window --> Configure
    Configure --> Create
    Create --> Generate
    Generate --> SaveImage
    Generate --> SaveData
    
    subgraph "Sprite Sheet Options"
        Layout["Sheet Type\n(Horizontal, Vertical, Rows, Columns, Packed)"]
        Constraints["Constraints\n(Fixed Width, Height, Columns, Rows)"]
        Borders["Border Padding, Shape Padding, Inner Padding"]
        Source["Source\n(Sprite, Sprite Grid, Tilesets)"]
        Trim["Trim Options\n(Trim Sprite, Trim Cels, By Grid)"]
    end
    
    Configure --> Layout
    Configure --> Constraints
    Configure --> Borders
    Configure --> Source
    Configure --> Trim
```

### Sprite Sheet Types

The sprite sheet export supports several layout types:

- **Horizontal**: Frames arranged in a single row
- **Vertical**: Frames arranged in a single column
- **Rows**: Frames arranged in rows with a specified number of columns
- **Columns**: Frames arranged in columns with a specified number of rows
- **Packed**: Frames arranged optimally to minimize empty space

### Sprite Sheet Options

The sprite sheet export provides numerous options:

- Sheet layout (type, constraints)
- Border padding, spacing, inner padding
- Source (sprite, sprite grid, tilesets)
- Layer and frame selection
- Trim options (trim sprite, trim cels, by grid)
- Merge duplicate frames
- Ignore empty frames
- JSON metadata export

Sources:
- [src/app/commands/cmd_export_sprite_sheet.cpp:313-545](). Sprite sheet export window
- [data/widgets/export_sprite_sheet.xml:1-31](). Sprite sheet UI definition

## Format-Specific Options

Many formats have specific export options that can be configured.

### GIF Options

- Interlaced
- Animation loop
- Preserve palette order

Sources:
- [src/app/file/gif_format.cpp:79-115](). GIF format implementation

### WebP Options

- Animation loop
- Compression type (lossy/lossless)
- Quality settings
- Compression level
- Image hint
- Image preset

Sources:
- [src/app/file/webp_format.cpp:49-64](). WebP format implementation
- [data/widgets/webp_options.xml](). WebP options UI

### JPEG Options

- Quality setting (1-100)

Sources:
- [src/app/file/jpeg_format.cpp](). JPEG format implementation

### PNG Options

- Compression level
- Interlaced
- Color profile embedding

Sources:
- [src/app/file/png_format.cpp:41-54](). PNG format implementation

## Implementation Details

### FileOp Class

The `FileOp` class is the core of the import/export system, handling:

- Creating load and save operations
- Managing file format selection
- Progress reporting
- Error handling

It provides static methods to create operations:
- `createLoadDocumentOperation()` for loading
- `createSaveDocumentOperation()` for saving

Sources:
- [src/app/file/file.h:148-229](). FileOp class definition
- [src/app/file/file.cpp:348-468](). FileOp load implementation
- [src/app/file/file.cpp:625-733](). FileOp save implementation

### FileAbstractImage

The `FileAbstractImage` class provides an abstraction for encoding images with transformations applied on-the-fly (like resizing). This allows formats to encode images without creating temporary copies.

Sources:
- [src/app/file/file.h:108-141](). FileAbstractImage class definition
- [src/app/file/file.cpp:58-187](). FileAbstractImage implementation

### Format-Specific Implementation Pattern

Each file format follows a similar pattern:
1. Create a class deriving from `FileFormat`
2. Implement `onGetName()`, `onGetExtensions()`, `onGetFlags()`
3. Implement `onLoad()` and `onSave()` methods
4. Optionally implement `onAskUserForFormatOptions()`

Sources:
- [src/app/file/png_format.cpp:34-54](). PNG format class definition
- [src/app/file/gif_format.cpp:71-90](). GIF format class definition

## Preferences and Default Settings

The import/export system stores user preferences for:

- Default file formats for different export types
- Format-specific options
- Last used export settings

These preferences are saved per-document and globally.

Sources:
- [data/pref.xml:383-401](). Export file preferences
- [src/app/ui/export_file_window.cpp:104-117](). Saving export preferences

## Command Integration

The import/export functionality is integrated into Aseprite's command system, which allows it to be accessed from the UI, keyboard shortcuts, and scripts.

Sources:
- [src/app/commands/cmd_save_file.h:24-96](). Save file command parameters
- [src/app/commands/cmd_save_file.cpp:89-183](). Save file command implementation
- [src/app/commands/cmd_export_sprite_sheet.cpp:286-313](). Export sprite sheet command

---

# Page: Format Implementations

# Format Implementations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/widgets/export_file.xml
- data/widgets/webp_options.xml
- src/app/commands/cmd_save_file.cpp
- src/app/commands/cmd_save_file.h
- src/app/file/bmp_format.cpp
- src/app/file/file.cpp
- src/app/file/file.h
- src/app/file/file_format.cpp
- src/app/file/file_format.h
- src/app/file/fli_format.cpp
- src/app/file/gif_format.cpp
- src/app/file/ico_format.cpp
- src/app/file/jpeg_format.cpp
- src/app/file/pcx_format.cpp
- src/app/file/png_format.cpp
- src/app/file/psd_format.cpp
- src/app/file/tga_format.cpp
- src/app/file/webp_format.cpp
- src/app/file/webp_options.h
- src/app/ui/export_file_window.cpp
- src/app/ui/export_file_window.h
- src/app/ui/layer_frame_comboboxes.cpp
- src/app/ui/layer_frame_comboboxes.h
- src/doc/frames_sequence.cpp
- src/doc/frames_sequence_tests.cpp
- src/ui/graphics.cpp
- src/ui/graphics.h

</details>



This page documents the individual file format implementations in Aseprite, including their capabilities, encoding strategies, and format-specific options. For information about the file operation system that orchestrates format usage, see [File Operations](#6.1). For the format registry system, see [File Format System](#6.2).

## Overview

Aseprite supports multiple image file formats through a plugin architecture where each format is implemented as a subclass of `FileFormat`. Each implementation declares its capabilities (supported color modes, animation support, etc.) and provides encode/decode methods.

Format Implementations Class Hierarchy
```mermaid
graph TD
    FileFormat["FileFormat\n(base class)"]
    
    GifFormat["GifFormat\n.gif files"]
    PngFormat["PngFormat\n.png files"]
    WebPFormat["WebPFormat\n.webp files"]
    JpegFormat["JpegFormat\n.jpeg/.jpg files"]
    BmpFormat["BmpFormat\n.bmp files"]
    TgaFormat["TgaFormat\n.tga files"]
    FliFormat["FliFormat\n.flc/.fli files"]
    PcxFormat["PcxFormat\n.pcx files"]
    IcoFormat["IcoFormat\n.ico files"]
    PsdFormat["PsdFormat\n.psd files"]
    
    FileFormat --> GifFormat
    FileFormat --> PngFormat
    FileFormat --> WebPFormat
    FileFormat --> JpegFormat
    FileFormat --> BmpFormat
    FileFormat --> TgaFormat
    FileFormat --> FliFormat
    FileFormat --> PcxFormat
    FileFormat --> IcoFormat
    FileFormat --> PsdFormat
```

Sources: [src/app/file/file_format.h:38-66](), [src/app/file/gif_format.cpp:71-91](), [src/app/file/png_format.cpp:34-54](), [src/app/file/webp_format.cpp:42-60]()

## FileFormat Base Class
</thinking>

<old_str>
### File Header

The file begins with a 128-byte header containing:

| Field | Size | Description |
|-------|------|-------------|
| File size | DWORD (4 bytes) | Total file size |
| Magic number | WORD (2 bytes) | Always 0xA5E0 to identify ASE format |
| Frames | WORD (2 bytes) | Number of frames |
| Width | WORD (2 bytes) | Sprite width in pixels |
| Height | WORD (2 bytes) | Sprite height in pixels |
| Color depth | WORD (2 bytes) | 8=Indexed, 16=Grayscale, 32=RGBA |
| Flags | DWORD (4 bytes) | 1=Layer opacity has valid value<br>2=Layer blend mode/opacity valid for groups<br>4=Layers have UUID |
| Speed | WORD (2 bytes) | Deprecated frame duration |
| Transparent index | BYTE (1 byte) | Index of transparent color for indexed sprites |
| Number of colors | WORD (2 bytes) | Number of colors (0 means 256 for old sprites) |
| Pixel ratio | 2 BYTES | Pixel width/height ratio |
| Grid bounds | 4 WORDS | Position and size of grid |
| Future data | 84 BYTES | Reserved for future use |

Sources: [docs/ase-file-specs.md:65-100](), [src/app/file/ase_format.cpp:527-562]()

### Frame Structure

Each frame contains:

1. **Frame Header** (16 bytes):
   - Bytes in frame (DWORD)
   - Magic number 0xF1FA (WORD)
   - Number of chunks (WORD/DWORD)
   - Frame duration in milliseconds (WORD)
   - Reserved bytes (2)

2. **Chunks** - Variable number of data chunks, each with:
   - Chunk size (DWORD) - Includes size field and type
   - Chunk type (WORD) - Identifies chunk content
   - Chunk data (variable size)

Sources: [docs/ase-file-specs.md:102-126](), [src/app/file/ase_format.cpp:603-632]()

## Chunk Types

```mermaid
graph LR
    subgraph "Main Chunk Types"
        palette["Palette (0x2019)"]
        layer["Layer (0x2004)"]
        cel["Cel (0x2005)"]
        tag["Tags (0x2018)"]
        userData["User Data (0x2020)"]
        slice["Slice (0x2022)"]
        tileset["Tileset (0x2023)"]
        extFile["External Files (0x2008)"]
        colorProfile["Color Profile (0x2007)"]
    end
```

### Palette Chunks

Palette chunks store color information:

- **Old Palette Chunk** (0x0004): Up to 256 colors without alpha (legacy)
- **Old Color Chunk** (0x0011): Up to 256 colors with RGB values 0-63 (legacy)
- **New Palette Chunk** (0x2019): Extended palette with alpha support and color names

Sources: [docs/ase-file-specs.md:129-151](), [src/app/file/ase_format.cpp:747-789]()

### Layer Chunk (0x2004)

Defines a layer in the sprite hierarchy:

| Field | Size | Description |
|-------|------|-------------|
| Flags | WORD | 1=Visible, 2=Editable, 4=Lock movement, 8=Background, etc. |
| Layer type | WORD | 0=Normal image, 1=Group, 2=Tilemap |
| Child level | WORD | Hierarchy depth level |
| Default width/height | 2 WORDS | Ignored fields |
| Blend mode | WORD | Normal, Multiply, Screen, etc. (0-18) |
| Opacity | BYTE | 0-255 (only valid if flag 1 is set) |
| Name | STRING | Layer name |
| Tileset index | DWORD | Only for tilemap layers |
| UUID | UUID | 16 bytes, only if header flag 4 is set |

Sources: [docs/ase-file-specs.md:161-208](), [src/app/file/ase_format.cpp:798-850]()

### Cel Chunk (0x2005)

Contains image data for a specific layer at a specific frame:

| Field | Size | Description |
|-------|------|-------------|
| Layer index | WORD | Index of the layer containing this cel |
| X position | SHORT | Horizontal position |
| Y position | SHORT | Vertical position |
| Opacity | BYTE | Cel opacity (0-255) |
| Cel type | WORD | 0=Raw, 1=Linked, 2=Compressed, 3=Compressed Tilemap |
| Z-index | SHORT | Z-order within the same layer |
| Width/Height | 2 WORDS | For raw/compressed cels |
| Data | Variable | Format depends on cel type |

For compressed image data (type 2), the pixel data is compressed using ZLIB.
For linked cels (type 1), the data is just a WORD with the frame to link to.

Sources: [docs/ase-file-specs.md:209-249](), [src/app/file/ase_format.cpp:1050-1099]()

### Tags Chunk (0x2018)

Defines animation tags (frame ranges with properties):

| Field | Size | Description |
|-------|------|-------------|
| Number of tags | WORD | Count of tags |
| Reserved | 8 BYTES | For future use |
| For each tag: | | |
| From frame | WORD | First frame of the tag |
| To frame | WORD | Last frame of the tag |
| Loop direction | BYTE | 0=Forward, 1=Reverse, 2=Ping-pong, 3=Ping-pong Reverse |
| Repeat count | WORD | How many times to play (0=Default) |
| Name | STRING | Tag name |

Sources: [docs/ase-file-specs.md:315-345](), [src/app/file/ase_format.cpp:198-215]()

### User Data Chunk (0x2020)

Associates custom data with the last read object (layer, cel, tag, slice, etc.):

| Field | Size | Description |
|-------|------|-------------|
| Flags | DWORD | 1=Has text, 2=Has color, 4=Has properties |
| Text | STRING | If flag 1 is set |
| Color | 4 BYTES | RGBA values if flag 2 is set |
| Properties | Variable | Custom properties if flag 4 is set |

Custom properties can include various types: boolean, integer, float, string, point, size, rect, vector, uuid, etc.

Sources: [docs/ase-file-specs.md:362-459](), [src/doc/user_data_io.cpp:106-112]()

### Tileset Chunk (0x2023)

Defines a tileset (collection of tiles for tilemaps):

| Field | Size | Description |
|-------|------|-------------|
| Tileset ID | DWORD | Unique identifier |
| Flags | DWORD | 1=External file, 2=Embedded tiles, 4=Empty tile is 0, etc. |
| Number of tiles | DWORD | Count of tiles |
| Tile width/height | 2 WORDS | Dimensions of each tile |
| Base index | SHORT | Display value for first tile |
| Name | STRING | Tileset name |
| External file data | Variable | If flag 1 is set |
| Compressed image | Variable | If flag 2 is set |

Sources: [docs/ase-file-specs.md:485-519](), [src/app/file/ase_format.cpp:220-235]()

## Data Representation

### Layer Hierarchy

```mermaid
graph TD
    subgraph "Layer Structure"
        sprite["Sprite"]
        root["Root LayerGroup"]
        bg["Background Layer\n(LayerImage)"]
        group["Group Layer\n(LayerGroup)"]
        normal["Normal Layer\n(LayerImage)"]
        tilemap["Tilemap Layer\n(LayerTilemap)"]
        
        sprite --> root
        root --> bg
        root --> group
        group --> normal
        group --> tilemap
        
        tilemap --> tilesetRef["References\nTileset"]
    end
```

Sources: [src/doc/layer_io.cpp:34-110](), [src/dio/aseprite_decoder.cpp:562-630]()

### Image Storage

Images can be stored in two formats:

1. **Raw Image**: Uncompressed pixel data stored row by row (rarely used)
2. **Compressed Image**: ZLIB compressed pixel data, the most common format

The pixel format depends on the color mode:
- RGBA: 4 bytes per pixel (red, green, blue, alpha)
- Grayscale: 2 bytes per pixel (value, alpha)
- Indexed: 1 byte per pixel (palette index)

Sources: [docs/ase-file-specs.md:550-573](), [src/app/file/ase_format.cpp:946-1044]()

### Cel Types

```mermaid
graph TD
    subgraph "Cel Types"
        cel["Cel"]
        raw["Raw Image Cel\n(Type 0)"]
        linked["Linked Cel\n(Type 1)"]
        compressed["Compressed Image Cel\n(Type 2)"]
        tilemap["Compressed Tilemap Cel\n(Type 3)"]
        
        cel --> raw
        cel --> linked
        cel --> compressed
        cel --> tilemap
        
        linked --> otherCel["References\nanother cel"]
        tilemap --> tilesetRef["References\nTileset"]
    end
```

Sources: [src/dio/aseprite_decoder.cpp:860-919](), [docs/ase-file-specs.md:226-248]()

## Reading and Writing

### Reading Process

The decoder (`AsepriteDecoder`) reads an ASE file in this order:

1. Read the file header and validate magic number
2. Create the sprite with the specified dimensions and color mode
3. For each frame:
   - Read frame header and duration
   - Read and process each chunk based on its type:
     - Palette chunks: Update the sprite's palette
     - Layer chunks: Create layer structure
     - Cel chunks: Create cels with image data
     - Tags/slices/etc.: Add metadata to the sprite
4. Return the constructed sprite

Sources: [src/dio/aseprite_decoder.cpp:35-308]()

### Writing Process

The encoder (in `AseFormat`) writes an ASE file in this order:

1. Write the file header (with placeholder size)
2. For each frame:
   - Write frame header (with placeholder size)
   - Write chunks:
     - Palette chunks if palette changed
     - Layer chunks (in first frame only)
     - Tag chunks (in first frame only)
     - Slice chunks (in first frame only)
     - Cel chunks for the current frame
   - Update frame header with final size
3. Update file header with final file size

Sources: [src/app/file/ase_format.cpp:370-500]()

## Format Evolution

The ASE format has evolved over time:

1. Original format with basic sprite support
2. Addition of frame durations for variable timing
3. Extended palette support (more colors, alpha channel)
4. Layer groups and blend modes
5. Tilemap and tileset support
6. User data with custom properties
7. UUIDs for layers

For backwards compatibility, both old and new chunk formats may be included. For example, both old color chunk (0x0004) and new palette chunk (0x2019) can coexist in a file.

Sources: [docs/ase-file-specs.md:624-634](), [src/doc/serial_format.h:12-24]()

## File Format Constants

Key constants used when working with ASE files:

| Constant | Value | Description |
|----------|-------|-------------|
| ASE_FILE_MAGIC | 0xA5E0 | File header magic number |
| ASE_FILE_FRAME_MAGIC | 0xF1FA | Frame header magic number |
| ASE_FILE_CHUNK_LAYER | 0x2004 | Layer chunk identifier |
| ASE_FILE_CHUNK_CEL | 0x2005 | Cel chunk identifier |
| ASE_FILE_CHUNK_PALETTE | 0x2019 | Palette chunk identifier |
| ASE_FILE_CHUNK_USER_DATA | 0x2020 | User data chunk identifier |
| ASE_FILE_CHUNK_TILESET | 0x2023 | Tileset chunk identifier |

Sources: [src/dio/aseprite_common.h:17-72]()

## Implementation References

The main classes handling ASE files:

- `AseFormat`: Handles saving and loading of ASE files [src/app/file/ase_format.cpp:258-298]()
- `AsepriteDecoder`: Decodes ASE files into sprite data [src/dio/aseprite_decoder.cpp:35-308]()

Key helper functions:
- `ase_file_write_header`: Write the file header [src/app/file/ase_format.cpp:564-591]()
- `ase_file_write_frame_header`: Write a frame header [src/app/file/ase_format.cpp:614-632]()
- `ase_file_write_layer_chunk`: Write a layer chunk [src/app/file/ase_format.cpp:798-850]()
- `ase_file_write_cel_chunk`: Write a cel chunk [src/app/file/ase_format.cpp:1050-1099]()
- `read_compressed_image`: Read compressed image data [src/dio/aseprite_decoder.cpp:783-815]()

Sources: [src/app/file/ase_format.cpp](), [src/dio/aseprite_decoder.cpp]()
</str>
<new_str>
The `FileFormat` base class defines the interface that all format implementations must implement. Each format declares:

- **Name and extensions**: Identifying information returned by `onGetName()` and `onGetExtensions()`
- **Capability flags**: What features the format supports (color modes, layers, frames, etc.)
- **Load/save methods**: `onLoad()` and `onSave()` to read and write files
- **Options dialog**: Optional `onAskUserForFormatOptions()` to present format-specific settings

FileFormat Interface
```mermaid
graph TD
    FileFormat["FileFormat"]
    
    onGetName["onGetName()\nReturns format identifier"]
    onGetExtensions["onGetExtensions()\nReturns file extensions"]
    onGetFlags["onGetFlags()\nReturns capability flags"]
    onLoad["onLoad(FileOp*)\nDecodes file to sprite"]
    onSave["onSave(FileOp*)\nEncodes sprite to file"]
    onAskUser["onAskUserForFormatOptions()\nShows options dialog"]
    
    FileFormat --> onGetName
    FileFormat --> onGetExtensions
    FileFormat --> onGetFlags
    FileFormat --> onLoad
    FileFormat --> onSave
    FileFormat --> onAskUser
```

Sources: [src/app/file/file_format.h:38-66]()

## Format Capability Flags

Each format declares its capabilities using bitflags defined in `file_format.h`. These flags determine what operations are valid for each format:

| Flag | Value | Description |
|------|-------|-------------|
| `FILE_SUPPORT_LOAD` | 0x00000001 | Format can load files |
| `FILE_SUPPORT_SAVE` | 0x00000002 | Format can save files |
| `FILE_SUPPORT_RGB` | 0x00000004 | Supports RGB color mode |
| `FILE_SUPPORT_RGBA` | 0x00000008 | Supports RGBA with alpha channel |
| `FILE_SUPPORT_GRAY` | 0x00000010 | Supports grayscale mode |
| `FILE_SUPPORT_GRAYA` | 0x00000020 | Supports grayscale with alpha |
| `FILE_SUPPORT_INDEXED` | 0x00000040 | Supports indexed color/palette mode |
| `FILE_SUPPORT_LAYERS` | 0x00000080 | Can preserve layer structure |
| `FILE_SUPPORT_FRAMES` | 0x00000100 | Supports animation frames |
| `FILE_SUPPORT_PALETTES` | 0x00000200 | Can store multiple palettes |
| `FILE_SUPPORT_SEQUENCES` | 0x00000400 | Saves animations as file sequences |
| `FILE_SUPPORT_GET_FORMAT_OPTIONS` | 0x00000800 | Has format-specific options dialog |
| `FILE_SUPPORT_TAGS` | 0x00001000 | Can store animation tags |
| `FILE_SUPPORT_BIG_PALETTES` | 0x00002000 | Supports palettes with >256 colors |
| `FILE_SUPPORT_PALETTE_WITH_ALPHA` | 0x00004000 | Palette entries can have alpha |
| `FILE_ENCODE_ABSTRACT_IMAGE` | 0x00008000 | Supports on-the-fly resize during save |
| `FILE_GIF_ANI_LIMITATIONS` | 0x00010000 | Has GIF-specific limitations |

Sources: [src/app/file/file_format.h:18-35]()

Format Capabilities Matrix
```mermaid
graph TB
    subgraph "Color Mode Support"
        RGB["RGB/RGBA"]
        Gray["Grayscale"]
        Indexed["Indexed/Palette"]
    end
    
    subgraph "Feature Support"
        Frames["Animation Frames"]
        Layers["Layer Structure"]
        Tags["Animation Tags"]
        Palettes["Multiple Palettes"]
    end
    
    subgraph "Encoding Features"
        Sequences["File Sequences"]
        AbstractImage["On-the-fly Resize"]
        Options["Format Options"]
    end
    
    GIF["GIF"] --> RGB
    GIF --> Gray
    GIF --> Indexed
    GIF --> Frames
    GIF --> Palettes
    GIF --> AbstractImage
    
    PNG["PNG"] --> RGB
    PNG --> Gray
    PNG --> Indexed
    PNG --> Sequences
    PNG --> AbstractImage
    
    WebP["WebP"] --> RGB
    WebP --> Frames
    WebP --> Options
    WebP --> AbstractImage
    
    JPEG["JPEG"] --> RGB
    JPEG --> Gray
    JPEG --> Sequences
    JPEG --> Options
    JPEG --> AbstractImage
```

Sources: [src/app/file/gif_format.cpp:78-84](), [src/app/file/png_format.cpp:41-46](), [src/app/file/webp_format.cpp:49-53](), [src/app/file/jpeg_format.cpp:59-63]()

## GIF Format Implementation

The `GifFormat` class handles GIF files using the giflib library. GIF is optimized for indexed color animations with a global colormap.

**Capabilities**: Supports RGB/RGBA/Grayscale/Indexed modes, animation frames, multiple palettes, and on-the-fly resizing. Has special limitations flag for frame duration constraints (minimum 20ms, rounded to 10ms multiples).

**Loading Strategy**: 
- Uses `GifDecoder` class to read GIF files [src/app/file/gif_format.cpp:188-279]()
- Attempts to keep images in Indexed format when possible
- Converts to RGB if more than 256 colors are needed across all frames
- Handles disposal methods (none, do not dispose, restore bgcolor, restore previous)
- Merges local colormaps into a unified palette

**Saving Strategy**:
- Uses `GifEncoder` class to write GIF files [src/app/file/gif_format.cpp:900-1431]()
- For indexed sprites, preserves original palette order when possible
- For RGB sprites, generates optimal palettes per frame or globally
- Optimizes file size by detecting frame differences and using disposal methods
- Supports optional "Twitter mode" that ensures frame durations ≥20ms and adjusts last frame

GIF Encoder Flow
```mermaid
graph TD
    Start["FileOp::onSave()"]
    CheckMode["Check sprite\ncolor mode"]
    
    IndexedPath["Indexed Sprite"]
    RGBPath["RGB Sprite"]
    
    PreservePalette["Try to preserve\noriginal palette"]
    GeneratePalette["Generate palette\nper frame/global"]
    
    OptimizeFrames["Detect differences\nbetween frames"]
    SetDisposal["Set disposal\nmethods"]
    
    EncodeFrames["Encode frames\nwith giflib"]
    WriteFile["Write to file"]
    
    Start --> CheckMode
    CheckMode --> IndexedPath
    CheckMode --> RGBPath
    
    IndexedPath --> PreservePalette
    RGBPath --> GeneratePalette
    
    PreservePalette --> OptimizeFrames
    GeneratePalette --> OptimizeFrames
    
    OptimizeFrames --> SetDisposal
    SetDisposal --> EncodeFrames
    EncodeFrames --> WriteFile
```

Sources: [src/app/file/gif_format.cpp:71-96](), [src/app/file/gif_format.cpp:867-1431]()

## PNG Format Implementation

The `PngFormat` class handles PNG files using libpng. PNG is a lossless format that supports RGB, grayscale, and indexed modes with full alpha channel support.

**Capabilities**: Supports RGB/RGBA/Gray/Indexed modes, sequences (saves frames as separate files), palette with alpha, and on-the-fly resizing.

**Loading Strategy**:
- Reads PNG file using libpng [src/app/file/png_format.cpp:140-362]()
- Supports interlaced PNG files with multiple passes
- Reads embedded color profiles using ICC chunks
- Extracts palette with alpha values for indexed images
- Can store custom chunks via `PngOptions` for round-trip preservation

**Saving Strategy**:
- Writes PNG using libpng [src/app/file/png_format.cpp:364-514]()
- Uses ZLIB compression (configurable level)
- Embeds ICC color profiles when present
- Can preserve custom chunks from original file
- Special "Twitter mode" ensures at least one alpha pixel for animation support

PNG Encoding Pipeline
```mermaid
graph LR
    FileAbstractImage["FileAbstractImage\nProvides scaled image"]
    
    SetupLibPng["Setup libpng\nstructures"]
    WriteIHDR["Write IHDR\nheader chunk"]
    WriteColorProfile["Write ICC\ncolor profile"]
    WritePalette["Write PLTE\npalette chunk"]
    WriteCustomChunks["Write custom\nchunks"]
    WriteImageData["Write compressed\nimage scanlines"]
    WriteIEND["Write IEND\nend chunk"]
    
    FileAbstractImage --> SetupLibPng
    SetupLibPng --> WriteIHDR
    WriteIHDR --> WriteColorProfile
    WriteColorProfile --> WritePalette
    WritePalette --> WriteCustomChunks
    WriteCustomChunks --> WriteImageData
    WriteImageData --> WriteIEND
```

Sources: [src/app/file/png_format.cpp:34-78](), [src/app/file/png_format.cpp:140-514]()

## WebP Format Implementation

The `WebPFormat` class handles WebP files using libwebp. WebP supports both lossy and lossless compression with animation support.

**Capabilities**: Supports RGB/RGBA modes, animation frames, format options dialog, and on-the-fly resizing.

**Loading Strategy**:
- Uses `WebPAnimDecoder` for animated WebP files [src/app/file/webp_format.cpp:82-214]()
- Extracts animation info (frame count, canvas size)
- Decodes frames sequentially into RGBA format
- Detects if image has transparency by scanning pixels

**Saving Strategy**:
- Uses `WebPAnimEncoder` for animations [src/app/file/webp_format.cpp:216-350]()
- Supports three modes: Simple (default), Lossless, and Lossy
- Lossless mode uses compression level 0-9 with image hint (picture, photo, graph)
- Lossy mode uses quality setting 0-100 with preset (default, picture, photo, drawing, icon, text)
- Renders each frame using `FileAbstractImage` interface
- Switches R↔B channels for WebP's MODE_BGRA expectation

WebP Options Dialog
```mermaid
graph TD
    ShowDialog["WebpOptions\nDialog Window"]
    
    TypeSelect["Type Selection:\nSimple/Lossless/Lossy"]
    
    LosslessPanel["Lossless Options:\nCompression 0-9\nImage Hint"]
    LossyPanel["Lossy Options:\nQuality 0-100\nImage Preset"]
    
    LoopCheck["Loop Animation\nCheckbox"]
    
    SavePrefs["Save preferences\nfor next export"]
    
    ShowDialog --> TypeSelect
    TypeSelect --> LosslessPanel
    TypeSelect --> LossyPanel
    ShowDialog --> LoopCheck
    ShowDialog --> SavePrefs
```

Sources: [src/app/file/webp_format.cpp:42-64](), [src/app/file/webp_format.cpp:82-350](), [src/app/file/webp_format.cpp:355-437]()

## JPEG Format Implementation

The `JpegFormat` class handles JPEG/JPG files using libjpeg. JPEG is a lossy format optimized for photographs that does not support transparency or animation.

**Capabilities**: Supports RGB and grayscale modes only (no alpha), sequences, format options, and on-the-fly resizing.

**Loading Strategy**:
- Uses libjpeg's decompression interface [src/app/file/jpeg_format.cpp:123-259]()
- Reads EXIF metadata using TinyEXIF library for orientation
- Can read embedded ICC color profiles from APP2 markers
- Applies image transformations (rotation/flip) based on EXIF orientation

**Saving Strategy**:
- Uses libjpeg's compression interface [src/app/file/jpeg_format.cpp:261-393]()
- Quality setting from 0-100 (default ~90)
- Embeds ICC color profile when present
- Renders frames using `FileAbstractImage` interface
- No transparency support - alpha channel is discarded

JPEG Quality Options
```mermaid
graph LR
    Options["JpegOptions"]
    
    Quality["quality\nfloat 0.0-1.0"]
    
    Dialog["User Dialog\nQuality slider 0-100"]
    
    Encoder["jpeg_set_quality()\nto libjpeg"]
    
    Options --> Quality
    Quality --> Dialog
    Dialog --> Encoder
```

Sources: [src/app/file/jpeg_format.cpp:41-77](), [src/app/file/jpeg_format.cpp:123-393]()

## BMP Format Implementation

The `BmpFormat` class handles Windows Bitmap files. BMP is an uncompressed or RLE-compressed format primarily used on Windows.

**Capabilities**: Supports RGB/RGBA/Grayscale/Indexed modes, sequences, and on-the-fly resizing. Can read multiple BMP header formats (Windows, OS/2).

**Loading Strategy**:
- Reads various BMP info header sizes (12-124 bytes) [src/app/file/bmp_format.cpp:232-313]()
- Supports uncompressed (BI_RGB) and RLE compression (BI_RLE8, BI_RLE4)
- Can handle bitfield color masks for custom RGB layouts
- Detects transparency by scanning for alpha values < 255

**Saving Strategy**:
- Writes Windows V5 format with full RGBA support [src/app/file/bmp_format.cpp:528-729]()
- Uses BI_BITFIELDS compression for RGB data
- Saves indexed images with up to 256-color palette
- Image data stored bottom-to-top (negative height) for proper orientation
- Uses `FileAbstractImage` for on-the-fly scaling

BMP Header Variants
```mermaid
graph TD
    FileHeader["BITMAPFILEHEADER\n14 bytes"]
    
    InfoHeader["Info Header\nvariable size"]
    
    OS2Header["OS/2 Header\n12 bytes"]
    WinHeader["Windows Header\n40 bytes"]
    V4Header["V4 Header\n108 bytes"]
    V5Header["V5 Header\n124 bytes"]
    
    ColorMasks["Color Masks\nfor bitfields"]
    Palette["Color Palette\nfor indexed"]
    PixelData["Pixel Data\ncompressed or raw"]
    
    FileHeader --> InfoHeader
    InfoHeader --> OS2Header
    InfoHeader --> WinHeader
    InfoHeader --> V4Header
    InfoHeader --> V5Header
    
    WinHeader --> ColorMasks
    WinHeader --> Palette
    ColorMasks --> PixelData
    Palette --> PixelData
```

Sources: [src/app/file/bmp_format.cpp:34-78](), [src/app/file/bmp_format.cpp:232-729]()

## TGA Format Implementation

The `TgaFormat` class handles Targa (TGA/TARGA) files using the tga library. TGA is commonly used in game development and supports various color depths.

**Capabilities**: Supports RGB/RGBA/Grayscale/Indexed modes, sequences, format options, palette with alpha, and on-the-fly resizing.

**Loading Strategy**:
- Uses tga library's decoder [src/app/file/tga_format.cpp:106-191]()
- Supports uncompressed and RLE-compressed variants
- Reads palette with alpha for indexed images
- Can handle grayscale images with alpha channel
- Post-processes RGB images to fix alpha values

**Saving Strategy**:
- Uses tga library's encoder [src/app/file/tga_format.cpp:196-295]()
- Options dialog allows choosing bits per pixel (15/16/24/32 for RGB)
- Can enable/disable RLE compression
- Top-to-bottom orientation in image descriptor
- Uses `FileAbstractImage` interface for scaled output

TGA Format Options
```mermaid
graph TD
    TgaOptions["TgaOptions\nDialog"]
    
    BitsPerPixel["Bits Per Pixel\n15/16/24/32 for RGB\n8 for Indexed/Gray"]
    
    Compress["RLE Compression\nCheckbox"]
    
    Saved["Saved in\nDocument Prefs"]
    
    TgaOptions --> BitsPerPixel
    TgaOptions --> Compress
    BitsPerPixel --> Saved
    Compress --> Saved
```

Sources: [src/app/file/tga_format.cpp:33-58](), [src/app/file/tga_format.cpp:106-295]()

## FLI/FLC Format Implementation

The `FliFormat` class handles Autodesk Animator FLI/FLC files using the flic library. These are legacy animation formats with indexed color only.

**Capabilities**: Supports indexed mode only, animation frames, palettes, and on-the-fly resizing.

**Loading Strategy**:
- Uses flic decoder to read FLI/FLC files [src/app/file/fli_format.cpp:58-155]()
- Reads frame-by-frame with palette changes
- Creates linked cels when frames are identical (optimization)
- Configures background layer for opaque animations

**Saving Strategy**:
- Uses flic encoder to write FLI/FLC files [src/app/file/fli_format.cpp:157-240]()
- Renders frames using `FileAbstractImage`
- Writes palette for each frame
- Sets frame speed based on sprite frame durations
- Only supports indexed color mode

Sources: [src/app/file/fli_format.cpp:30-52](), [src/app/file/fli_format.cpp:58-240]()

## Additional Formats

**PCX Format**: DOS-era format supporting indexed/RGB/grayscale with RLE compression [src/app/file/pcx_format.cpp:25-45]()

**ICO Format**: Windows icon format, can contain multiple sizes, supports transparency [src/app/file/ico_format.cpp:19-55]()

**PSD Format**: Adobe Photoshop format (read-only), preserves layers and blend modes [src/app/file/psd_format.cpp:18-168]()

## Format-Specific Options

Many formats implement `onAskUserForFormatOptions()` to present a dialog with format-specific settings. Options are stored as `FormatOptions` subclasses:

Format Options Classes
```mermaid
graph TD
    FormatOptions["FormatOptions\nbase class"]
    
    GifOptions["GifOptions\nInterlaced, loop, preserve palette"]
    WebPOptions["WebPOptions\nType, quality, compression, loop"]
    JpegOptions["JpegOptions\nQuality 0.0-1.0"]
    TgaOptions["TgaOptions\nBits per pixel, compress"]
    PngOptions["PngOptions\nCustom chunks for round-trip"]
    
    FormatOptions --> GifOptions
    FormatOptions --> WebPOptions
    FormatOptions --> JpegOptions
    FormatOptions --> TgaOptions
    FormatOptions --> PngOptions
```

Options are:
1. Loaded from document preferences if previously saved
2. Shown in UI dialog if `context->isUIAvailable()`
3. Saved back to preferences after user confirmation
4. Stored in `Doc::formatOptions()` for subsequent exports
5. Used during encoding to configure format-specific parameters

Sources: [src/app/file/format_options.h:1-30](), [src/app/file/gif_format.cpp:1433-1567](), [src/app/file/webp_format.cpp:355-437]()

## Encoding Strategies

Formats use one of two strategies for encoding:

**Direct Encoding**: Format reads sprite data directly via `FileOp` methods:
- `fop->document()->sprite()` - Access sprite
- `fop->roi()` - Get region of interest
- Render frames using `render::Render`
- Used by: GIF (for indexed sprites)

**Abstract Image Encoding**: Format uses `FILE_ENCODE_ABSTRACT_IMAGE` flag and accesses `FileAbstractImage`:
- `fop->abstractImageToSave()` - Get abstract image interface
- `FileAbstractImage::renderFrame()` - Render scaled frames on-the-fly
- `FileAbstractImage::getScanline()` - Get individual scanlines
- `FileAbstractImage::getScaledImage()` - Get full scaled image
- Enables on-the-fly resizing without intermediate images
- Used by: PNG, WebP, JPEG, BMP, TGA, FLI

Abstract Image Encoding Flow
```mermaid
graph LR
    FileOp["FileOp"]
    AbstractImage["FileAbstractImage"]
    Implementation["FileAbstractImageImpl"]
    
    GetAbstract["abstractImageToSave()"]
    SetScale["setOnTheFlyScale()"]
    
    RenderFrame["renderFrame()"]
    GetScanline["getScanline()"]
    
    Encoder["Format Encoder\nPNG/WebP/etc"]
    
    FileOp --> GetAbstract
    GetAbstract --> AbstractImage
    AbstractImage --> Implementation
    
    FileOp --> SetScale
    SetScale --> Implementation
    
    Implementation --> RenderFrame
    Implementation --> GetScanline
    
    RenderFrame --> Encoder
    GetScanline --> Encoder
```

Sources: [src/app/file/file.h:105-141](), [src/app/file/file.cpp:58-187](), [src/app/file/png_format.cpp:364-514]()

## Format Registration

All format implementations are registered in `FileFormatsManager` via factory functions:

```
CreateGifFormat()
CreatePngFormat()
CreateWebPFormat()
CreateJpegFormat()
CreateBmpFormat()
CreateTgaFormat()
CreateFliFormat()
CreatePcxFormat()
CreateIcoFormat()
CreatePsdFormat()
```

The manager maintains a list of formats and provides format lookup by:
- File extension via `FileFormatsManager::getFileFormat()`
- Format capabilities via `get_writable_extensions()` and `get_readable_extensions()`

Sources: [src/app/file/file_formats_manager.cpp:1-50](), [src/app/file/file.cpp:189-208]()

### File Header

The file begins with a 128-byte header containing:

| Field | Size | Description |
|-------|------|-------------|
| File size | DWORD (4 bytes) | Total file size |
| Magic number | WORD (2 bytes) | Always 0xA5E0 to identify ASE format |
| Frames | WORD (2 bytes) | Number of frames |
| Width | WORD (2 bytes) | Sprite width in pixels |
| Height | WORD (2 bytes) | Sprite height in pixels |
| Color depth | WORD (2 bytes) | 8=Indexed, 16=Grayscale, 32=RGBA |
| Flags | DWORD (4 bytes) | 1=Layer opacity has valid value<br>2=Layer blend mode/opacity valid for groups<br>4=Layers have UUID |
| Speed | WORD (2 bytes) | Deprecated frame duration |
| Transparent index | BYTE (1 byte) | Index of transparent color for indexed sprites |
| Number of colors | WORD (2 bytes) | Number of colors (0 means 256 for old sprites) |
| Pixel ratio | 2 BYTES | Pixel width/height ratio |
| Grid bounds | 4 WORDS | Position and size of grid |
| Future data | 84 BYTES | Reserved for future use |

Sources: [docs/ase-file-specs.md:65-100](), [src/app/file/ase_format.cpp:527-562]()

### Frame Structure

Each frame contains:

1. **Frame Header** (16 bytes):
   - Bytes in frame (DWORD)
   - Magic number 0xF1FA (WORD)
   - Number of chunks (WORD/DWORD)
   - Frame duration in milliseconds (WORD)
   - Reserved bytes (2)

2. **Chunks** - Variable number of data chunks, each with:
   - Chunk size (DWORD) - Includes size field and type
   - Chunk type (WORD) - Identifies chunk content
   - Chunk data (variable size)

Sources: [docs/ase-file-specs.md:102-126](), [src/app/file/ase_format.cpp:603-632]()

## Chunk Types

```mermaid
graph LR
    subgraph "Main Chunk Types"
        palette["Palette (0x2019)"]
        layer["Layer (0x2004)"]
        cel["Cel (0x2005)"]
        tag["Tags (0x2018)"]
        userData["User Data (0x2020)"]
        slice["Slice (0x2022)"]
        tileset["Tileset (0x2023)"]
        extFile["External Files (0x2008)"]
        colorProfile["Color Profile (0x2007)"]
    end
```

### Palette Chunks

Palette chunks store color information:

- **Old Palette Chunk** (0x0004): Up to 256 colors without alpha (legacy)
- **Old Color Chunk** (0x0011): Up to 256 colors with RGB values 0-63 (legacy)
- **New Palette Chunk** (0x2019): Extended palette with alpha support and color names

Sources: [docs/ase-file-specs.md:129-151](), [src/app/file/ase_format.cpp:747-789]()

### Layer Chunk (0x2004)

Defines a layer in the sprite hierarchy:

| Field | Size | Description |
|-------|------|-------------|
| Flags | WORD | 1=Visible, 2=Editable, 4=Lock movement, 8=Background, etc. |
| Layer type | WORD | 0=Normal image, 1=Group, 2=Tilemap |
| Child level | WORD | Hierarchy depth level |
| Default width/height | 2 WORDS | Ignored fields |
| Blend mode | WORD | Normal, Multiply, Screen, etc. (0-18) |
| Opacity | BYTE | 0-255 (only valid if flag 1 is set) |
| Name | STRING | Layer name |
| Tileset index | DWORD | Only for tilemap layers |
| UUID | UUID | 16 bytes, only if header flag 4 is set |

Sources: [docs/ase-file-specs.md:161-208](), [src/app/file/ase_format.cpp:798-850]()

### Cel Chunk (0x2005)

Contains image data for a specific layer at a specific frame:

| Field | Size | Description |
|-------|------|-------------|
| Layer index | WORD | Index of the layer containing this cel |
| X position | SHORT | Horizontal position |
| Y position | SHORT | Vertical position |
| Opacity | BYTE | Cel opacity (0-255) |
| Cel type | WORD | 0=Raw, 1=Linked, 2=Compressed, 3=Compressed Tilemap |
| Z-index | SHORT | Z-order within the same layer |
| Width/Height | 2 WORDS | For raw/compressed cels |
| Data | Variable | Format depends on cel type |

For compressed image data (type 2), the pixel data is compressed using ZLIB.
For linked cels (type 1), the data is just a WORD with the frame to link to.

Sources: [docs/ase-file-specs.md:209-249](), [src/app/file/ase_format.cpp:1050-1099]()

### Tags Chunk (0x2018)

Defines animation tags (frame ranges with properties):

| Field | Size | Description |
|-------|------|-------------|
| Number of tags | WORD | Count of tags |
| Reserved | 8 BYTES | For future use |
| For each tag: | | |
| From frame | WORD | First frame of the tag |
| To frame | WORD | Last frame of the tag |
| Loop direction | BYTE | 0=Forward, 1=Reverse, 2=Ping-pong, 3=Ping-pong Reverse |
| Repeat count | WORD | How many times to play (0=Default) |
| Name | STRING | Tag name |

Sources: [docs/ase-file-specs.md:315-345](), [src/app/file/ase_format.cpp:198-215]()

### User Data Chunk (0x2020)

Associates custom data with the last read object (layer, cel, tag, slice, etc.):

| Field | Size | Description |
|-------|------|-------------|
| Flags | DWORD | 1=Has text, 2=Has color, 4=Has properties |
| Text | STRING | If flag 1 is set |
| Color | 4 BYTES | RGBA values if flag 2 is set |
| Properties | Variable | Custom properties if flag 4 is set |

Custom properties can include various types: boolean, integer, float, string, point, size, rect, vector, uuid, etc.

Sources: [docs/ase-file-specs.md:362-459](), [src/doc/user_data_io.cpp:106-112]()

### Tileset Chunk (0x2023)

Defines a tileset (collection of tiles for tilemaps):

| Field | Size | Description |
|-------|------|-------------|
| Tileset ID | DWORD | Unique identifier |
| Flags | DWORD | 1=External file, 2=Embedded tiles, 4=Empty tile is 0, etc. |
| Number of tiles | DWORD | Count of tiles |
| Tile width/height | 2 WORDS | Dimensions of each tile |
| Base index | SHORT | Display value for first tile |
| Name | STRING | Tileset name |
| External file data | Variable | If flag 1 is set |
| Compressed image | Variable | If flag 2 is set |

Sources: [docs/ase-file-specs.md:485-519](), [src/app/file/ase_format.cpp:220-235]()

## Data Representation

### Layer Hierarchy

```mermaid
graph TD
    subgraph "Layer Structure"
        sprite["Sprite"]
        root["Root LayerGroup"]
        bg["Background Layer\n(LayerImage)"]
        group["Group Layer\n(LayerGroup)"]
        normal["Normal Layer\n(LayerImage)"]
        tilemap["Tilemap Layer\n(LayerTilemap)"]
        
        sprite --> root
        root --> bg
        root --> group
        group --> normal
        group --> tilemap
        
        tilemap --> tilesetRef["References\nTileset"]
    end
```

Sources: [src/doc/layer_io.cpp:34-110](), [src/dio/aseprite_decoder.cpp:562-630]()

### Image Storage

Images can be stored in two formats:

1. **Raw Image**: Uncompressed pixel data stored row by row (rarely used)
2. **Compressed Image**: ZLIB compressed pixel data, the most common format

The pixel format depends on the color mode:
- RGBA: 4 bytes per pixel (red, green, blue, alpha)
- Grayscale: 2 bytes per pixel (value, alpha)
- Indexed: 1 byte per pixel (palette index)

Sources: [docs/ase-file-specs.md:550-573](), [src/app/file/ase_format.cpp:946-1044]()

### Cel Types

```mermaid
graph TD
    subgraph "Cel Types"
        cel["Cel"]
        raw["Raw Image Cel\n(Type 0)"]
        linked["Linked Cel\n(Type 1)"]
        compressed["Compressed Image Cel\n(Type 2)"]
        tilemap["Compressed Tilemap Cel\n(Type 3)"]
        
        cel --> raw
        cel --> linked
        cel --> compressed
        cel --> tilemap
        
        linked --> otherCel["References\nanother cel"]
        tilemap --> tilesetRef["References\nTileset"]
    end
```

Sources: [src/dio/aseprite_decoder.cpp:860-919](), [docs/ase-file-specs.md:226-248]()

## Reading and Writing

### Reading Process

The decoder (`AsepriteDecoder`) reads an ASE file in this order:

1. Read the file header and validate magic number
2. Create the sprite with the specified dimensions and color mode
3. For each frame:
   - Read frame header and duration
   - Read and process each chunk based on its type:
     - Palette chunks: Update the sprite's palette
     - Layer chunks: Create layer structure
     - Cel chunks: Create cels with image data
     - Tags/slices/etc.: Add metadata to the sprite
4. Return the constructed sprite

Sources: [src/dio/aseprite_decoder.cpp:35-308]()

### Writing Process

The encoder (in `AseFormat`) writes an ASE file in this order:

1. Write the file header (with placeholder size)
2. For each frame:
   - Write frame header (with placeholder size)
   - Write chunks:
     - Palette chunks if palette changed
     - Layer chunks (in first frame only)
     - Tag chunks (in first frame only)
     - Slice chunks (in first frame only)
     - Cel chunks for the current frame
   - Update frame header with final size
3. Update file header with final file size

Sources: [src/app/file/ase_format.cpp:370-500]()

## Format Evolution

The ASE format has evolved over time:

1. Original format with basic sprite support
2. Addition of frame durations for variable timing
3. Extended palette support (more colors, alpha channel)
4. Layer groups and blend modes
5. Tilemap and tileset support
6. User data with custom properties
7. UUIDs for layers

For backwards compatibility, both old and new chunk formats may be included. For example, both old color chunk (0x0004) and new palette chunk (0x2019) can coexist in a file.

Sources: [docs/ase-file-specs.md:624-634](), [src/doc/serial_format.h:12-24]()

## File Format Constants

Key constants used when working with ASE files:

| Constant | Value | Description |
|----------|-------|-------------|
| ASE_FILE_MAGIC | 0xA5E0 | File header magic number |
| ASE_FILE_FRAME_MAGIC | 0xF1FA | Frame header magic number |
| ASE_FILE_CHUNK_LAYER | 0x2004 | Layer chunk identifier |
| ASE_FILE_CHUNK_CEL | 0x2005 | Cel chunk identifier |
| ASE_FILE_CHUNK_PALETTE | 0x2019 | Palette chunk identifier |
| ASE_FILE_CHUNK_USER_DATA | 0x2020 | User data chunk identifier |
| ASE_FILE_CHUNK_TILESET | 0x2023 | Tileset chunk identifier |

Sources: [src/dio/aseprite_common.h:17-72]()

## Implementation References

The main classes handling ASE files:

- `AseFormat`: Handles saving and loading of ASE files [src/app/file/ase_format.cpp:258-298]()
- `AsepriteDecoder`: Decodes ASE files into sprite data [src/dio/aseprite_decoder.cpp:35-308]()

Key helper functions:
- `ase_file_write_header`: Write the file header [src/app/file/ase_format.cpp:564-591]()
- `ase_file_write_frame_header`: Write a frame header [src/app/file/ase_format.cpp:614-632]()
- `ase_file_write_layer_chunk`: Write a layer chunk [src/app/file/ase_format.cpp:798-850]()
- `ase_file_write_cel_chunk`: Write a cel chunk [src/app/file/ase_format.cpp:1050-1099]()
- `read_compressed_image`: Read compressed image data [src/dio/aseprite_decoder.cpp:783-815]()

Sources: [src/app/file/ase_format.cpp](), [src/dio/aseprite_decoder.cpp]()

---

# Page: Sprite Sheet Export

# Sprite Sheet Support

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- data/widgets/export_file.xml
- data/widgets/webp_options.xml
- src/app/commands/cmd_save_file.cpp
- src/app/commands/cmd_save_file.h
- src/app/file/bmp_format.cpp
- src/app/file/file.cpp
- src/app/file/file.h
- src/app/file/file_format.cpp
- src/app/file/file_format.h
- src/app/file/fli_format.cpp
- src/app/file/gif_format.cpp
- src/app/file/ico_format.cpp
- src/app/file/jpeg_format.cpp
- src/app/file/pcx_format.cpp
- src/app/file/png_format.cpp
- src/app/file/tga_format.cpp
- src/app/file/webp_format.cpp
- src/app/file/webp_options.h
- src/app/ui/export_file_window.cpp
- src/app/ui/export_file_window.h
- src/app/ui/layer_frame_comboboxes.cpp
- src/app/ui/layer_frame_comboboxes.h
- src/doc/frames_sequence.cpp
- src/doc/frames_sequence_tests.cpp

</details>



Aseprite provides comprehensive functionality for both importing and exporting sprite sheets, a critical asset format for game development and animation. Sprite sheets (also known as texture atlases) combine multiple sprites or animation frames into a single image file, optimizing rendering performance, reducing memory usage, and simplifying asset management.

This page describes the built-in tools for generating and parsing sprite sheets. For information about the command-line interface for batch processing, see [Advanced Command Line Interface](#7.1).

## Overview of Sprite Sheet Features

```mermaid
flowchart TD
    subgraph "Sprite Sheet Support"
        Import["Import Sprite Sheet"]
        Export["Export Sprite Sheet"]
        
        subgraph "Import Options"
            ImportLayout["Layout Type"]
            ImportBounds["Sheet Bounds"]
            ImportPadding["Frame Padding"]
            ImportPartial["Partial Tiles"]
        end
        
        subgraph "Export Options"
            ExportLayout["Layout Options"]
            ExportContent["Content Selection"]
            ExportBorders["Border Options"]
            ExportOutput["Output Options"]
        end
        
        Import --> ImportLayout
        Import --> ImportBounds
        Import --> ImportPadding
        Import --> ImportPartial
        
        Export --> ExportLayout
        Export --> ExportContent
        Export --> ExportBorders
        Export --> ExportOutput
    end
```

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp](), [data/widgets/export_sprite_sheet.xml]()

## Importing Sprite Sheets

The Import Sprite Sheet command allows you to import an existing sprite sheet by dividing it into individual frames based on specified parameters.

### Import Dialog

```mermaid
flowchart LR
    subgraph "Import Sprite Sheet Dialog"
        direction LR
        Type["Type Selection\n- Horizontal Strip\n- Vertical Strip\n- By Rows\n- By Columns"]
        Frames["Frame Definition\n- X/Y position\n- Width/Height\n- Columns/Rows count"]
        Padding["Padding Settings\n- Horizontal\n- Vertical"]
        Options["Additional Options\n- Include partial tiles"]
        Import["Import Button"]
    end
    
    Type --> Frames --> Padding --> Options --> Import
```

Sources: [src/app/file/file.cpp:305-315]()

### Import Process

When importing a sprite sheet:

1. Select the sprite sheet image file to import
2. Choose the layout type (horizontal strip, vertical strip, by rows, or by columns)
3. Define frame dimensions and positions
4. Set padding between frames (if any)
5. Choose whether to include partial tiles at the edges
6. Import to create a new sprite with individual frames

The imported sprite will have each frame from the sprite sheet as a separate animation frame.

Sources: [src/app/commands/cmd_import_sprite_sheet.cpp](), [data/pref.xml:609-615]()

## Exporting Sprite Sheets

The Export Sprite Sheet feature allows converting individual sprites or animations into a single sprite sheet image with various layout options.

### Export Dialog

The Export Sprite Sheet dialog is organized into four main sections:

```mermaid
flowchart TD
    subgraph "Export Sprite Sheet Dialog"
        Layout["Layout\n- Sheet type\n- Constraints"]
        Sprite["Sprite\n- Source selection\n- Layers\n- Frames"]
        Borders["Borders\n- Padding options\n- Trim options"]
        Output["Output\n- Filenames\n- Data format"]
    end
    
    Layout --- Sprite
    Sprite --- Borders
    Borders --- Output
```

Sources: [data/widgets/export_sprite_sheet.xml:10-21]()

### Layout Options

The layout section controls how frames are arranged in the sprite sheet:

| Sheet Type | Description | Constraints |
|------------|-------------|------------|
| Horizontal Strip | Frames arranged in a single row | Fixed width |
| Vertical Strip | Frames arranged in a single column | Fixed height |
| By Rows | Multiple rows, filled left to right, top to bottom | Fixed columns, width |
| By Columns | Multiple columns, filled top to bottom, left to right | Fixed rows, height |
| Packed | Optimized arrangement to minimize space | Fixed width, height, or size |

Additional layout options include:
- Merge duplicates: Reuse identical frames to save space
- Ignore empty: Skip fully transparent frames

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp:113-136](), [data/widgets/export_sprite_sheet.xml:27-44]()

### Content Selection

The sprite section determines what content is included in the sprite sheet:

| Option | Description |
|--------|-------------|
| Source | Choose sprite, sprite grid, or tilesets |
| Layers | Select specific layers or use all layers |
| Split Layers | Generate a separate sprite for each layer |
| Frames | Choose all frames, selected frames, or frames from a tag |
| Split Tags | Generate a separate sprite for each animation tag |

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp:227-244](), [data/widgets/export_sprite_sheet.xml:52-64]()

### Border Options

The borders section configures padding and trimming:

| Option | Description |
|--------|-------------|
| Border Padding | Space between sheet edge and frames |
| Shape Padding | Space between frames |
| Inner Padding | Padding inside each frame |
| Trim Sprite | Remove transparent pixels from the entire sprite |
| Trim Cels | Trim each cel individually |
| By Grid | Trim by grid boundaries instead of pixel-by-pixel |
| Extrude | Duplicate edge pixels for each frame |

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp:267-281](), [data/widgets/export_sprite_sheet.xml:71-91]()

### Output Options

The output section controls file generation:

| Option | Description |
|--------|-------------|
| Output File | Filename for the sprite sheet image |
| JSON Data | Export metadata in JSON format |
| Data Format | Choose Array or Hash format |
| Meta Information | Include layers, tags, slices metadata |
| Filename Format | Format for frame filename in JSON data |
| Preview | Display preview of the sprite sheet |
| Open Generated | Open the resulting sprite sheet after export |

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp:245-259](), [data/widgets/export_sprite_sheet.xml:98-149]()

## JSON Metadata

When exporting a sprite sheet with JSON data, Aseprite generates a metadata file with information about the frames, animations, and other properties. This is particularly useful for game engines and animation systems.

Example JSON structure:

```json
{
  "frames": {
    "walk001.png": {
      "frame": { "x": 0, "y": 0, "w": 32, "h": 32 },
      "rotated": false,
      "trimmed": false,
      "spriteSourceSize": { "x": 0, "y": 0, "w": 32, "h": 32 },
      "sourceSize": { "w": 32, "h": 32 },
      "duration": 100
    },
    /* more frames... */
  },
  "meta": {
    "app": "https://www.aseprite.org/",
    "version": "1.2.40",
    "image": "sheet.png",
    "format": "RGBA8888",
    "size": { "w": 256, "h": 256 },
    "scale": "1",
    "frameTags": [
      { "name": "Walk", "from": 0, "to": 7, "direction": "forward" }
    ],
    "layers": [
      { "name": "Body", "opacity": 255, "blendMode": "normal" }
    ]
  }
}
```

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp:736-742]()

## Supported File Formats

Aseprite can export sprite sheets in various file formats, each with specific options:

| Format | Properties | Special Features |
|--------|------------|-----------------|
| PNG | Lossless, transparency | Good for pixel art, supports indexed color |
| GIF | Limited colors, simple animation | Supports animation; Twitter optimization |
| JPEG | Lossy compression, no transparency | Better for photos than pixel art |
| WebP | Modern format, both lossy/lossless | Good compression, supports animation |
| BMP | Uncompressed, simple format | Wide compatibility |
| TGA | Lossless, transparency | Popular in game development |

Sources: [src/app/file/png_format.cpp:41-46](), [src/app/file/gif_format.cpp:79-84](), [src/app/file/webp_format.cpp:49-53](), [src/app/file/tga_format.cpp:40-46](), [src/app/file/bmp_format.cpp:61-67](), [src/app/file/jpeg_format.cpp]()

## Architecture 

The sprite sheet functionality is built upon several key components:

```mermaid
classDiagram
    class ExportSpriteSheetCommand {
        +execute()
    }
    
    class ImportSpriteSheetCommand {
        +execute()
    }
    
    class DocExporter {
        +addDocumentSamples()
        +addTilesetsSamples()
        +setTextureFilename()
        +setDataFilename()
        +setSpriteSheetType()
        +setBorderPadding()
        +setShapePadding()
        +setInnerPadding()
        +exportSheet()
    }
    
    class ExportSpriteSheetWindow {
        -updatePreview()
        -generatePreview()
        -onExport()
    }
    
    class ExportSpriteSheetParams {
        +type()
        +columns()
        +rows()
        +width()
        +height()
        +textureFilename()
        +dataFilename()
        +filenameFormat()
    }
    
    class FileFormat {
        +onSave()
        +onAskUserForFormatOptions()
    }
    
    ExportSpriteSheetCommand --> ExportSpriteSheetWindow
    ExportSpriteSheetWindow --> ExportSpriteSheetParams
    ExportSpriteSheetWindow --> DocExporter
    DocExporter --> FileFormat
    ImportSpriteSheetCommand --> "Import UI"
```

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp:59-287](), [src/app/commands/cmd_export_sprite_sheet.cpp:314-358]()

## Common Use Cases

### Game Development

In game development, sprite sheets optimize rendering by:
1. Reducing texture switches
2. Allowing animation and state management through UV coordinates
3. Minimizing draw calls for improved performance

### Animation Export

For animation workflows:
1. Export animation frames with proper frame order
2. Include animation metadata (tags, durations)
3. Use appropriate formats based on target platform needs

### Website and UI Assets

For web development:
1. Export multiple UI states in a single image
2. Reduce HTTP requests by combining images
3. Use formats with appropriate compression (PNG for transparency, WebP for best compression)

## Special Features

### Twitter Animation Optimization

When exporting for Twitter, Aseprite can automatically adjust the animation to optimize for Twitter's GIF handling, which plays the last frame at 1/4 of its duration.

```
Options: Enable "For Twitter" in the export dialog
```

Sources: [src/app/file/gif_format.cpp:104-110]()

### Texture Packing Optimization

The "Packed" layout type uses optimization algorithms to fit frames in the most efficient way, reducing wasted space. This is particularly useful for game development where texture memory is valuable.

### One-Pixel Alpha Fix

Some engines and platforms have issues with fully transparent pixels. Aseprite includes special handling to ensure compatibility with these systems.

Sources: [src/app/file/png_format.cpp:67-76]()

## Implementation Details

The sprite sheet export process follows these steps:

1. Collect frames from document based on user selection
2. Apply transformations (trimming, padding, etc.)
3. Arrange frames according to layout settings
4. Generate the output image
5. Create JSON metadata if requested
6. Save to the selected file format

The core implementation is in the `DocExporter` class, which handles the collection and arrangement of frames, with the actual rendering and saving handled by the selected file format's implementation.

Sources: [src/app/commands/cmd_export_sprite_sheet.cpp:159-287]()

---

# Page: Scripting System

# Scripting System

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
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



Aseprite provides a Lua-based scripting system that allows users to automate tasks, extend functionality, and create custom tools. Scripts can manipulate documents, create custom UI dialogs, execute commands, and integrate deeply with Aseprite's core features.

This page provides a high-level overview of the scripting system architecture. For detailed information on specific components, see:
- **[Scripting Engine and Architecture](#7.1)**: Lua state management, class registration, and execution
- **[Document Manipulation API](#7.2)**: Sprite, Layer, Cel, Image, and other document classes
- **[Dialog and UI API](#7.3)**: Creating custom dialogs, widgets, and canvas drawing
- **[App Object and Commands](#7.4)**: The global `app` object, transactions, and command execution
- **[Scripting Examples and Patterns](#7.5)**: Common patterns and usage examples

## Architecture Overview

The scripting system consists of three main layers: the Lua execution engine, the API surface exposed to scripts, and the integration with Aseprite's document and UI systems.

**Diagram: Scripting System Architecture**

```mermaid
graph TB
    subgraph "Script Execution Layer"
        LuaScript["Lua Scripts<br/>.lua files"]
        Engine["app::script::Engine<br/>Lua State Manager"]
        RunScriptCommand["RunScriptCommand<br/>Menu Integration"]
    end
    
    subgraph "API Surface"
        AppGlobal["app (global object)<br/>app_object.cpp"]
        DocClasses["Document Classes<br/>Sprite, Layer, Cel, Image, etc."]
        UIClasses["UI Classes<br/>Dialog, Canvas, GraphicsContext"]
        UtilClasses["Utility Classes<br/>Point, Rect, Color, Brush, etc."]
    end
    
    subgraph "Aseprite Core"
        Tx["Tx / Transaction<br/>Undo/Redo Support"]
        DocAPI["DocApi<br/>Document Operations"]
        UISystem["UI System<br/>Widgets, Windows"]
        CommandSystem["Command System<br/>Commands::execute()"]
    end
    
    LuaScript --> Engine
    RunScriptCommand --> Engine
    Engine --> AppGlobal
    Engine --> DocClasses
    Engine --> UIClasses
    Engine --> UtilClasses
    
    AppGlobal --> Tx
    AppGlobal --> CommandSystem
    DocClasses --> Tx
    DocClasses --> DocAPI
    UIClasses --> UISystem
    
    Tx --> DocAPI
```

Sources: [src/app/script/engine.cpp:216-520](), [src/app/script/engine.h:88-125](), [src/app/script/app_object.cpp:112-862]()

### Core Components

| Component | Location | Purpose |
|-----------|----------|---------|
| **Engine** | [src/app/script/engine.cpp](), [src/app/script/engine.h]() | Manages Lua state, registers classes, executes scripts |
| **app object** | [src/app/script/app_object.cpp]() | Global entry point exposing active document, commands, transactions |
| **Document Classes** | [src/app/script/sprite_class.cpp](), [src/app/script/layer_class.cpp](), etc. | Wrappers for Sprite, Layer, Cel, Image, and related objects |
| **Dialog Classes** | [src/app/script/dialog_class.cpp](), [src/app/script/canvas_widget.cpp]() | UI creation and custom drawing capabilities |
| **Security Layer** | [src/app/script/security.cpp]() | Controls file access and resource permissions |

The scripting system provides controlled access to Aseprite's features while maintaining stability through transactions and security checks.

## API Structure

The Lua API is organized around the global `app` object and registered classes. Scripts access Aseprite functionality through these interfaces:

**Diagram: API Entry Points and Key Classes**

```mermaid
graph LR
    subgraph "Global Access"
        app["app (global)"]
    end
    
    subgraph "Active Context"
        app --> sprite["app.sprite"]
        app --> layer["app.layer"]
        app --> frame["app.frame"]
        app --> cel["app.cel"]
        app --> image["app.image"]
    end
    
    subgraph "Operations"
        app --> transaction["app.transaction()"]
        app --> command["app.command"]
        app --> useTool["app.useTool()"]
        app --> open["app.open()"]
    end
    
    subgraph "Document Model"
        Sprite["Sprite"] --> Layer["Layer"]
        Layer --> Cel["Cel"]
        Cel --> Image["Image"]
        Sprite --> Tag["Tag"]
        Sprite --> Palette["Palette"]
        Sprite --> Tileset["Tileset"]
    end
    
    subgraph "UI Creation"
        Dialog["Dialog"] --> Widgets["Widget Methods<br/>button(), entry(), etc."]
        Dialog --> Canvas["Canvas"]
        Canvas --> GraphicsContext["GraphicsContext"]
    end
```

Sources: [src/app/script/app_object.cpp:852-876](), [src/app/script/engine.cpp:469-516]()

### Class Categories

| Category | Classes | Purpose |
|----------|---------|---------|
| **Document Objects** | `Sprite`, `Layer`, `Cel`, `Image`, `Frame`, `Tag`, `Slice`, `Palette`, `Tileset` | Represent and manipulate document structure and content |
| **UI Components** | `Dialog`, `Canvas`, `GraphicsContext` | Create custom user interfaces and draw graphics |
| **Geometry & Color** | `Point`, `Size`, `Rectangle`, `Color` | Basic data types for coordinates, dimensions, and colors |
| **Tools & Drawing** | `Brush`, `Tool`, `Selection` | Drawing and selection functionality |
| **Metadata** | `Properties`, `UserData` | Attach custom data to document objects |

See [Document Manipulation API](#7.2) for document classes and [Dialog and UI API](#7.3) for UI classes.

### API Versioning

The scripting API has its own version number independent of Aseprite's version. The current API version is defined in [src/app/script/api_version.h:13]() (`API_VERSION`). This allows backward compatibility while the API evolves.

## Script Execution

Scripts can be executed in several ways:

1. **Manual Execution**: Via the File → Scripts menu or by running scripts from the command line
2. **Extensions**: Scripts packaged as extensions that integrate with Aseprite's UI
3. **Command Scripts**: Scripts that are executed when custom commands are triggered

The `Engine` class ([src/app/script/engine.cpp:216-532](), [src/app/script/engine.h:88-125]()) manages script execution:

- `evalCode()`: Executes Lua code from a string
- `evalFile()`: Loads and executes a Lua file
- `evalUserFile()`: Executes a script with security checks

**Script Execution Flow**

```mermaid
sequenceDiagram
    participant User
    participant RunScriptCommand
    participant Engine
    participant LuaVM
    participant AppAPI
    participant Document
    
    User->>RunScriptCommand: Select script from menu
    RunScriptCommand->>Engine: evalFile(filename)
    Engine->>LuaVM: lua_loadfile()
    Engine->>LuaVM: lua_pcall()
    LuaVM->>AppAPI: Call app.transaction()
    AppAPI->>Document: Begin Tx
    LuaVM->>AppAPI: Modify sprite
    AppAPI->>Document: Execute cmd::*
    LuaVM->>AppAPI: End transaction
    AppAPI->>Document: Commit Tx
    Engine->>User: Return result
```

Sources: [src/app/script/engine.cpp:557-626](), [src/app/commands/cmd_run_script.cpp]()

## Transactions and Undo/Redo

All document modifications in scripts are wrapped in transactions to support undo/redo. The `app.transaction()` function ([src/app/script/app_object.cpp:129-173]()) creates a transaction context:

```lua
app.transaction(function()
  -- All modifications here become a single undo operation
  sprite.layers[1].name = "New Name"
  sprite:newFrame()
end)
```

Alternatively, the `Tx` class ([src/app/tx.h]()) is used internally when scripts call methods that modify documents. Most modification methods in document classes automatically create transactions:

```lua
-- This automatically creates a transaction
sprite:resize(64, 64)
```

**Transaction Flow**

```mermaid
sequenceDiagram
    participant Script
    participant app
    participant Tx
    participant cmd
    participant DocUndo
    
    Script->>app: app.transaction(fn)
    app->>Tx: Begin transaction
    Script->>Sprite: sprite:newLayer()
    Sprite->>cmd: new cmd::AddLayer()
    cmd->>Tx: Execute command
    Script->>Sprite: sprite:resize()
    Sprite->>cmd: new cmd::SetSpriteSize()
    cmd->>Tx: Execute command
    app->>Tx: Commit transaction
    Tx->>DocUndo: Add undo state
```

Sources: [src/app/script/app_object.cpp:129-173](), [src/app/tx.h](), [src/app/tx.cpp]()

## Security and File Access

The scripting system implements security measures to control file access and prevent potentially dangerous operations. The security layer ([src/app/script/security.cpp]()) provides:

- File access control via `ask_access()` function
- Sandboxing of certain Lua standard library functions
- Restrictions on file I/O operations

Scripts running from trusted locations (e.g., extensions directory) have broader permissions than scripts run from arbitrary locations. User consent may be required for file access depending on the script's origin.

Sources: [src/app/script/security.cpp](), [src/app/script/engine.cpp:222-246]()

## Key Implementation Files

The scripting system is implemented across multiple files in the `src/app/script/` directory:

| File | Purpose |
|------|---------|
| [engine.cpp](), [engine.h]() | Core scripting engine, Lua state management, class registration |
| [app_object.cpp]() | Global `app` object implementation |
| [sprite_class.cpp]() | `Sprite` class wrapper |
| [layer_class.cpp]() | `Layer` class wrapper |
| [cel_class.cpp]() | `Cel` class wrapper |
| [image_class.cpp]() | `Image` class wrapper |
| [dialog_class.cpp]() | `Dialog` class for custom UIs |
| [canvas_widget.cpp](), [canvas_widget.h]() | `Canvas` widget for custom drawing |
| [graphics_context.cpp](), [graphics_context.h]() | Drawing API for canvas |
| [security.cpp]() | File access control and security |
| [luacpp.h]() | C++/Lua binding utilities |
| [docobj.h]() | Document object wrapper management |

### Class Registration Process

When the `Engine` initializes ([src/app/script/engine.cpp:216-520]()), it:

1. Opens standard Lua libraries
2. Overwrites unsafe functions for security
3. Registers the global `app` object
4. Registers all document, UI, and utility classes
5. Defines constants (ColorMode, BlendMode, etc.)

The registration uses a pattern where each class has a `register_*_class()` function that creates metatables and binds methods:

```cpp
// From engine.cpp
register_app_object(L);
register_sprite_class(L);
register_layer_class(L);
register_image_class(L);
register_dialog_class(L);
// ... many more
```

Each class registration function (e.g., in [src/app/script/sprite_class.cpp:1075-1092]()) defines methods, properties, and metamethods for the Lua type.

Sources: [src/app/script/engine.cpp:216-520]()

## Code-Level Overview

The scripting system is implemented primarily in the `app/script` directory, with key files including:

- `engine.cpp`/`engine.h`: Core scripting engine that initializes Lua and exposes the API
- `app_object.cpp`: Implements the global `app` object
- `sprite_class.cpp`: Implements the Sprite class
- `image_class.cpp`: Implements the Image class
- `dialog_class.cpp`: Implements the Dialog class
- `graphics_context.cpp`/`h`: Implements graphics drawing for Canvas widgets
- `canvas_widget.cpp`/`h`: Implements the Canvas widget

### API Registration Process

When the scripting engine initializes, it registers all classes and constants with the Lua environment. This is done in `engine.cpp`, which calls specialized registration functions for each class:

```cpp
// Register global objects (app, json)
register_app_object(L);
register_app_pixel_color_object(L);
register_app_fs_object(L);
register_app_os_object(L);
register_app_command_object(L);
register_app_preferences_object(L);
register_json_object(L);

// Register classes/prototypes
register_brush_class(L);
register_cel_class(L);
// ... many more register calls
```

Sources: [src/app/script/engine.cpp:250-515]().

## Conclusion

Aseprite's scripting system offers a powerful way to extend the application's functionality through Lua scripts. By providing access to sprites, images, dialogs, and drawing capabilities, the system enables automation, custom tools, and deep integration with Aseprite's core features.

The API is designed to be accessible to users with basic programming knowledge while still offering the depth needed for complex extensions. The transaction system ensures that script operations integrate properly with Aseprite's undo/redo system, maintaining a consistent user experience.

---

# Page: Scripting Engine and Architecture

# Scripting Engine and Architecture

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
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



The scripting engine provides the infrastructure to execute Lua scripts within Aseprite, managing the Lua state, registering C++ classes, and bridging between the Lua and C++ worlds. This page documents the internal architecture of the scripting system.

## Engine Class Overview

The `Engine` class ([src/app/script/engine.h:88-125]()) is the central component that manages the entire scripting subsystem. It encapsulates a Lua state, handles script evaluation, manages delegates for console output, and coordinates the registration of all scriptable classes.

**Engine Class Architecture Diagram**

```mermaid
classDiagram
    class Engine {
        -lua_State* L
        -EngineDelegate* m_delegate
        -bool m_printLastResult
        -int m_returnCode
        +Engine()
        +~Engine()
        +destroy()
        +evalCode(code, filename) bool
        +evalFile(filename, params) bool
        +evalUserFile(filename, params) bool
        +printLastResult()
        +setDelegate(delegate)
        +notifyRunningGui()
        +handleException(ex)
        +luaState() lua_State*
    }
    
    class EngineDelegate {
        <<interface>>
        +onConsoleError(text)*
        +onConsolePrint(text)*
    }
    
    class DebuggerDelegate {
        <<interface>>
        +hook(L, ar)*
        +startFile(file, content)*
        +endFile(file)*
    }
    
    Engine --> EngineDelegate
    Engine --> DebuggerDelegate
    Engine --> "1" lua_State
```

Sources: [src/app/script/engine.h:73-125](), [src/app/script/engine.cpp:216-225]()

## Lua State Initialization

When an `Engine` is constructed, it creates and initializes a Lua state with Aseprite-specific functionality. The initialization sequence ([src/app/script/engine.cpp:216-520]()) involves:

1. **Standard Library Loading**: All standard Lua libraries are loaded via `luaL_openlibs()`
2. **Security Measures**: Unsecure functions are overwritten to prevent unauthorized file system access
3. **Custom Function Registration**: Functions like `print`, `dofile`, and `loadfile` are replaced with custom implementations
4. **Require Enhancement**: The `require()` function is enhanced to support plugin loading
5. **Global Object Registration**: Global objects (`app`, `json`, pixel color utilities, etc.) are registered
6. **Constant Registration**: Enums and constants are registered as Lua tables
7. **Class Registration**: All scriptable classes are registered with their metatables

**Lua State Initialization Flow**

```mermaid
sequenceDiagram
    participant Ctor as "Engine Constructor"
    participant Lua as "lua_State"
    participant Sec as "Security Layer"
    participant Reg as "Registration"
    
    Ctor->>Lua: luaL_newstate()
    Ctor->>Lua: luaL_openlibs()
    Ctor->>Sec: overwrite_unsecure_functions()
    Ctor->>Lua: lua_register("print", print)
    Ctor->>Lua: lua_register("dofile", dofile)
    Ctor->>Lua: lua_register("loadfile", loadfile)
    Ctor->>Lua: custom_require_function()
    Ctor->>Reg: register_app_object()
    Ctor->>Reg: register_app_pixel_color_object()
    Ctor->>Reg: register_json_object()
    Ctor->>Reg: Register constants (ColorMode, BlendMode, etc.)
    Ctor->>Reg: register_*_class() for all classes
    Note over Reg: 40+ class registrations
```

Sources: [src/app/script/engine.cpp:216-520](), [src/app/script/security.h:20-46]()

## Class Registration System

Every scriptable class in Aseprite is registered through a consistent pattern. Each class has a dedicated `*_class.cpp` file that contains:

1. Lua C functions for constructors, methods, and property accessors
2. Method and property tables
3. A registration function that creates the metatable

**Class Registration Pattern**

```mermaid
graph TB
    RegFunc["register_sprite_class(L)"]
    NewMT["Create Metatable"]
    RegMethods["Register Methods"]
    RegProps["Register Properties"]
    RegGC["Register __gc"]
    RegIndex["Register __index/__newindex"]
    
    RegFunc --> NewMT
    NewMT --> RegMethods
    RegMethods --> RegProps
    RegProps --> RegGC
    RegGC --> RegIndex
    
    subgraph "Sprite_methods Table"
        Methods["__eq, resize, crop, saveAs, etc."]
    end
    
    subgraph "Sprite_properties Table"
        Props["width, height, colorMode, layers, etc."]
    end
    
    RegMethods --> Methods
    RegProps --> Props
```

Each class registration follows this template ([src/app/script/sprite_class.cpp:1075-1095]()):

```
DEF_MTNAME(Sprite);                    // Define metatable name

void register_sprite_class(lua_State* L)
{
  REG_CLASS(L, Sprite);                // Create metatable
  REG_CLASS_NEW(L, Sprite);            // Register constructor
  REG_CLASS_PROPERTIES(L, Sprite);     // Register properties
}
```

Sources: [src/app/script/luacpp.h:155-293](), [src/app/script/sprite_class.cpp:1075-1095](), [src/app/script/engine.cpp:469-516]()

## Script Execution Flow

The `Engine` class provides three methods for executing scripts:

1. **`evalCode(code, filename)`**: Evaluates a code string directly
2. **`evalFile(filename, params)`**: Loads and executes a script file
3. **`evalUserFile(filename, params)`**: Like `evalFile` but tracks the script directory for relative imports

**Script Execution Sequence**

```mermaid
sequenceDiagram
    participant Client
    participant Engine
    participant Lua as "lua_State"
    participant Security
    participant Console
    
    Client->>Engine: evalFile(filename, params)
    Engine->>Security: ask_access(filename, Read)
    alt Access Denied
        Security-->>Engine: return error
        Engine-->>Client: return false
    end
    Engine->>Lua: luaL_loadfile(filename)
    alt Load Error
        Lua-->>Engine: error message
        Engine->>Console: onConsoleError(error)
        Engine-->>Client: return false
    end
    Engine->>Lua: set_app_params(params)
    Note over Engine: Push script directory to stack
    Engine->>Lua: lua_pcall(0, LUA_MULTRET, 0)
    alt Runtime Error
        Lua-->>Engine: error message
        Engine->>Console: onConsoleError(error)
    end
    Note over Engine: Pop script directory from stack
    alt m_printLastResult
        Engine->>Console: Print return values
    end
    Engine-->>Client: return success
```

Sources: [src/app/script/engine.cpp:557-639](), [src/app/script/engine.cpp:114-134]()

## Lua-C++ Bridge and Object Wrapping

The scripting system uses a sophisticated wrapping mechanism to expose C++ objects to Lua. This is handled primarily through templates and macros defined in `luacpp.h`.

### Userdata Wrapping

C++ objects are wrapped in Lua userdata with the following structure:

**Object Wrapping Architecture**

```mermaid
graph LR
    subgraph "Lua Space"
        UD["Userdata<br/>(Lua)"]
        MT["Metatable<br/>(__index, __gc, etc.)"]
    end
    
    subgraph "C++ Space"
        WrapperObj["Wrapper Object<br/>(ImageObj, Dialog, etc.)"]
        NativeObj["Native C++ Object<br/>(doc::Image, doc::Sprite, etc.)"]
    end
    
    UD -->|"contains pointer to"| WrapperObj
    UD -->|"has metatable"| MT
    WrapperObj -->|"holds ID or pointer to"| NativeObj
    MT -->|"maps to C functions"| WrapperObj
```

Three main patterns are used:

1. **Direct Wrapping**: For simple objects, the C++ object is stored directly in userdata
2. **ID-based Wrapping**: For document objects, only an `ObjectId` is stored, and the object is retrieved via `doc::get<T>(id)`
3. **Wrapper Objects**: Complex objects use a wrapper struct (e.g., `ImageObj`, `DialogWindow`) that contains the object ID and additional state

**Example: ImageObj Wrapper Structure**

```
struct ImageObj {
  doc::ObjectId imageId = 0;
  doc::ObjectId celId = 0;        // If image belongs to a cel
  doc::ObjectId tilesetId = 0;     // If image belongs to a tileset
  doc::tile_index ti = 0;
  
  doc::Image* image(lua_State* L) {
    return check_docobj(L, doc::get<doc::Image>(imageId));
  }
  
  void gc(lua_State* L) {
    // Cleanup logic
  }
};
```

Sources: [src/app/script/image_class.cpp:55-102](), [src/app/script/luacpp.h:51-153](), [src/app/script/docobj.h:19-99]()

### Metatable Infrastructure

Each class has a metatable with the following metamethods:

- **`__gc`**: Garbage collection handler
- **`__index`**: Property getter (routes to property table or fallback)
- **`__newindex`**: Property setter
- **`__eq`**: Equality comparison
- **Additional metamethods**: `__len`, `__tostring`, etc. as needed

The `__index` metamethod uses a two-level lookup ([src/app/script/luacpp.h:194-231]()):

1. Check if the key exists in the properties table
2. If not, check the methods table
3. If not, call a custom `__index` function if provided

**Metatable Property/Method Dispatch**

```mermaid
graph TD
    Start["Lua: obj.property or obj:method()"]
    Index["__index metamethod"]
    PropTable["Properties Table"]
    MethodTable["Methods Table"]
    CustomIndex["Custom __index function"]
    GetProp["Call getter function"]
    GetMethod["Return method function"]
    CustomLogic["Custom logic"]
    Return["Return value"]
    
    Start --> Index
    Index --> PropTable
    PropTable -->|"found"| GetProp
    PropTable -->|"not found"| MethodTable
    MethodTable -->|"found"| GetMethod
    MethodTable -->|"not found"| CustomIndex
    CustomIndex -->|"exists"| CustomLogic
    CustomIndex -->|"doesn't exist"| Return
    GetProp --> Return
    GetMethod --> Return
    CustomLogic --> Return
```

Sources: [src/app/script/luacpp.h:194-293]()

## Memory Management and Garbage Collection

The scripting system uses Lua's garbage collector to manage the lifetime of wrapped objects. The key considerations are:

1. **Reference Counting**: Document objects (Sprite, Layer, Cel, etc.) are reference-counted via `doc::Object`
2. **Userdata Lifetime**: When Lua garbage collects a userdata, the `__gc` metamethod is called
3. **Ownership**: Some objects own their underlying data (standalone images), while others reference shared data (cel images)
4. **Dialog Lifecycle**: Dialogs use a special reference mechanism to stay alive while visible

**Dialog Reference Management**

The `Dialog` struct maintains a `showRef` ([src/app/script/dialog_class.cpp:148-197]()) that keeps the dialog alive in Lua's registry while it's visible:

```mermaid
sequenceDiagram
    participant Script
    participant Dialog
    participant Registry as "Lua Registry"
    participant GC as "Garbage Collector"
    
    Script->>Dialog: show()
    Dialog->>Registry: luaL_ref(dialog)
    Note over Dialog: showRef != LUA_REFNIL
    Dialog->>Dialog: openWindow()
    Note over Dialog: Dialog stays alive
    
    Script->>Dialog: User closes window
    Dialog->>Registry: luaL_unref(showRef)
    Note over Dialog: showRef = LUA_REFNIL
    
    alt No other references
        GC->>Dialog: __gc()
        Dialog->>Dialog: ~Dialog()
    end
```

Sources: [src/app/script/dialog_class.cpp:148-197](), [src/app/script/dialog_class.cpp:419-424]()

### Document Object Garbage Collection

Document objects use a validation mechanism ([src/app/script/docobj.h:40-62]()) to ensure they're still valid when accessed:

```cpp
template<typename T>
T* check_docobj(lua_State* L, T* obj) {
  if (!obj)
    luaL_error(L, "the object with this ID doesn't exist anymore");
  return obj;
}
```

This pattern allows scripts to hold references to document objects even after they're deleted, with proper error reporting on access.

Sources: [src/app/script/docobj.h:40-99](), [src/app/script/image_class.cpp:211-217]()

## Security Layer

The scripting engine includes a security layer ([src/app/script/security.h:20-46]()) that controls file system access. Scripts must request permission to:

- Read files (`FileAccessMode::Read`)
- Write files (`FileAccessMode::Write`)
- Execute files (`FileAccessMode::Execute`)

The security system distinguishes between different resource types and maintains lists of allowed paths. This is enforced through the `ask_access()` function called before file operations.

**Security Check Flow**

```mermaid
graph TD
    ScriptOp["Script File Operation"]
    AskAccess["ask_access(path, mode, type)"]
    CheckList["Check Allow List"]
    CheckPref["Check User Preferences"]
    ShowDialog["Show Permission Dialog"]
    Allow["Allow Operation"]
    Deny["Deny Operation"]
    
    ScriptOp --> AskAccess
    AskAccess --> CheckList
    CheckList -->|"in list"| Allow
    CheckList -->|"not in list"| CheckPref
    CheckPref -->|"always allow"| Allow
    CheckPref -->|"always deny"| Deny
    CheckPref -->|"ask"| ShowDialog
    ShowDialog -->|"user allows"| Allow
    ShowDialog -->|"user denies"| Deny
```

Sources: [src/app/script/security.h:20-46](), [src/app/script/security.cpp:1-200]()

## Push/Get Functions and Type Conversions

The engine provides a comprehensive set of functions for converting between Lua and C++ types ([src/app/script/engine.h:142-205]()):

**Type Conversion Functions**

| Category | Push to Lua | Get from Lua |
|----------|-------------|--------------|
| **Document Objects** | `push_docobj<T>()` | `get_docobj<T>()`, `may_get_docobj<T>()` |
| **Simple Types** | `push_obj<T>()` | `get_obj<T>()`, `may_get_obj<T>()` |
| **Specialized** | `push_sprite_frame()`, `push_cel_image()` | `convert_args_into_point()`, `convert_args_into_rect()` |
| **Collections** | `push_sprite_layers()`, `push_cels()` | N/A (iterator-based) |

The `push_*` and `get_*` function families handle:
- Creating userdata with proper metatables
- Storing object IDs or direct pointers
- Type checking and error reporting
- Converting between Lua tables and C++ structures

**Example: Point Conversion**

The `convert_args_into_point()` function ([src/app/script/luacpp.h:50-90]()) handles multiple input formats:

```lua
-- All of these are valid ways to specify a point
point = Point(10, 20)
point = Point{x=10, y=20}
point = {10, 20}
point = {x=10, y=20}
```

Sources: [src/app/script/engine.h:142-205](), [src/app/script/luacpp.h:50-153]()

## Signal Connection for Callbacks

Many scriptable objects support callback functions through the observer pattern. The `Dialog_connect_signal` template ([src/app/script/dialog_class.cpp:286-342]()) demonstrates how Lua functions are connected to C++ signals:

**Signal Connection Mechanism**

```mermaid
sequenceDiagram
    participant Script as "Lua Script"
    participant ConnectFunc as "Dialog_connect_signal()"
    participant Uservalue as "Dialog Uservalue Table"
    participant Signal as "obs::signal"
    participant Callback as "C++ Lambda"
    
    Script->>ConnectFunc: Pass callback function
    ConnectFunc->>Uservalue: Store function at index n
    ConnectFunc->>Signal: signal.connect(lambda)
    Note over Callback: Lambda captures n and L
    
    Note over Signal: Event occurs
    Signal->>Callback: Invoke lambda
    Callback->>Uservalue: Retrieve function at index n
    Callback->>Script: lua_pcall(function)
    Script-->>Callback: Return
```

Key aspects:
1. Callbacks are stored in the uservalue table of the dialog/object
2. The signal connection captures the Lua state and function index
3. When the event occurs, the stored function is retrieved and called
4. Exceptions are caught and reported through the console

Sources: [src/app/script/dialog_class.cpp:286-342]()

## Event System

Aseprite's Lua API includes an event system that allows scripts to respond to various application events.

Events available:
- Sprite events (changes to sprites, layers, frames)
- Site events (changes to the active site)
- UI events (through Dialog and Canvas)

```mermaid
graph TD
    subgraph "Event Sources"
        SpriteEvents["Sprite Events"]
        AppEvents["App Events"]
        UIEvents["UI Events"]
    end

    subgraph "Event Handlers"
        SpriteHandlers["Sprite Event Handlers"]
        AppHandlers["App Event Handlers"]
        DialogHandlers["Dialog Event Handlers"]
        CanvasHandlers["Canvas Event Handlers"]
    end

    SpriteEvents --> SpriteHandlers
    AppEvents --> AppHandlers
    UIEvents --> DialogHandlers
    UIEvents --> CanvasHandlers
```

Events in the dialog system include:
- Button click events
- Change events for entries, sliders, and other input widgets
- Canvas events (paint, mouse, keyboard)

Sources: [src/app/script/dialog_class.cpp:301-356](), [src/app/script/canvas_widget.cpp:36-108](), [src/app/script/canvas_widget.cpp:109-174]()

## Table of Constants

Aseprite's Lua API provides numerous constants for use in scripts:

| Constant Category | Examples | Description |
|-------------------|----------|-------------|
| ColorMode | RGB, GRAYSCALE, INDEXED, TILEMAP | Color modes for sprites and images |
| AniDir | FORWARD, REVERSE, PING_PONG | Animation directions |
| BlendMode | NORMAL, MULTIPLY, SCREEN, OVERLAY | Blending modes for compositing |
| BrushType | CIRCLE, SQUARE, LINE, IMAGE | Types of brushes |
| Ink | SIMPLE, ALPHA_COMPOSITING, COPY_COLOR | Ink types for drawing tools |
| MouseButton | LEFT, RIGHT, MIDDLE | Mouse button identifiers |
| TilemapMode | PIXELS, TILES | Modes for interacting with tilemaps |

Sources: [src/app/script/engine.cpp:259-455]()

## Common Scripting Patterns

### Working with Transactions

Transactions are used to group operations that should be undoable as a single unit:

```lua
app.transaction(function()
  -- Operations here will be grouped as one undoable operation
  sprite:newLayer()
  sprite:newFrame()
end)
```

Sources: [src/app/script/app_object.cpp:129-173]()

### Creating and Manipulating Images

```lua
local image = Image(32, 32, ColorMode.RGB)
image:clear(Color(255, 0, 0)) -- Red
image:drawPixel(10, 10, Color(0, 255, 0)) -- Green pixel
```

Sources: [src/app/script/image_class.cpp:114-265]()

### Creating Dialogs

```lua
local dlg = Dialog("My Dialog")
dlg:label{ text="Hello World" }
dlg:button{ text="OK", onclick=function() dlg:close() end }
dlg:show()
```

Sources: [src/app/script/dialog_class.cpp:359-417](), [src/app/script/dialog_class.cpp:719-782]()

## Integration with Canvas and Graphics

For advanced graphics operations, scripts can use the Canvas widget in dialogs together with the GraphicsContext API.

Key capabilities:
- Custom drawing and UI elements
- Image manipulation and compositing
- Responding to user input
- Access to theme elements and styles

Sources: [src/app/script/canvas_widget.h:25-66](), [src/app/script/graphics_context.h:26-162](), [src/app/util/shader_helpers.h:30-104]() (for advanced rendering)

---

# Page: Document Manipulation API

# Document Manipulation API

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
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



## Purpose and Scope

This page documents the Lua scripting API for manipulating document data structures in Aseprite. This includes creating and modifying sprites, layers, cels, images, palettes, tags, and slices. These APIs expose the core document model (documented in [4](#4)) through Lua bindings, allowing scripts to automate sprite editing tasks.

For information about creating custom UI dialogs and widgets, see [Dialog and UI API](#7.3). For app-level functionality like executing commands or managing the active context, see [App Object and Commands](#7.4). For the overall scripting architecture, see [Scripting Engine and Architecture](#7.1).

## Document Object Hierarchy

The document model is organized hierarchically with `Sprite` at the root:

```mermaid
graph TB
    Sprite["Sprite<br/>(doc::Sprite)"]
    LayerGroup["LayerGroup<br/>(doc::LayerGroup)"]
    LayerImage["LayerImage<br/>(doc::LayerImage)"]
    LayerTilemap["LayerTilemap<br/>(doc::LayerTilemap)"]
    Cel["Cel<br/>(doc::Cel)"]
    Image["Image<br/>(doc::Image)"]
    Palette["Palette<br/>(doc::Palette)"]
    Tag["Tag<br/>(doc::Tag)"]
    Slice["Slice<br/>(doc::Slice)"]
    Frame["Frame"]
    Tileset["Tileset<br/>(doc::Tileset)"]
    
    Sprite -->|"contains"| LayerGroup
    Sprite -->|"has frames"| Frame
    Sprite -->|"has palettes"| Palette
    Sprite -->|"has tags"| Tag
    Sprite -->|"has slices"| Slice
    Sprite -->|"has tilesets"| Tileset
    
    LayerGroup -->|"contains"| LayerImage
    LayerGroup -->|"contains"| LayerGroup
    LayerGroup -->|"contains"| LayerTilemap
    
    LayerImage -->|"has at frame"| Cel
    LayerTilemap -->|"has at frame"| Cel
    LayerTilemap -->|"uses"| Tileset
    
    Cel -->|"references"| Image
    Tileset -->|"contains"| Image
```

**Sources:** [src/app/script/sprite_class.cpp:75-150](), [src/app/script/layer_class.cpp:90-116](), [src/app/script/cel_class.cpp:39-75]()

## Lua-to-Native Object Wrapping

Script classes wrap native document objects and manage their lifecycle:

```mermaid
graph LR
    subgraph "Lua Space"
        LuaSprite["Sprite userdata"]
        LuaLayer["Layer userdata"]
        LuaCel["Cel userdata"]
        LuaImage["ImageObj"]
    end
    
    subgraph "Wrapper Layer"
        DocObj["docobj.h<br/>push_docobj()"]
        ImageObj["ImageObj struct<br/>imageId, celId"]
    end
    
    subgraph "Native Document"
        NativeSprite["doc::Sprite"]
        NativeLayer["doc::Layer"]
        NativeCel["doc::Cel"]
        NativeImage["doc::Image"]
        ObjectIds["doc::ObjectId<br/>lookup"]
    end
    
    LuaSprite -->|"references via ObjectId"| DocObj
    LuaLayer -->|"references via ObjectId"| DocObj
    LuaCel -->|"references via ObjectId"| DocObj
    LuaImage -->|"stores imageId"| ImageObj
    
    DocObj -->|"doc::get<T>(id)"| ObjectIds
    ImageObj -->|"image(L)"| ObjectIds
    
    ObjectIds -->|"resolves to"| NativeSprite
    ObjectIds -->|"resolves to"| NativeLayer
    ObjectIds -->|"resolves to"| NativeCel
    ObjectIds -->|"resolves to"| NativeImage
```

**Sources:** [src/app/script/sprite_class.cpp:152-158](), [src/app/script/image_class.cpp:55-102](), [src/app/script/docobj.h]()

Objects are referenced by `doc::ObjectId` rather than pointers to support undo/redo and garbage collection. When a Lua object is accessed, its ID is resolved to the current native object instance.

## Sprite Class

### Creating Sprites

The `Sprite` constructor supports multiple creation patterns:

```lua
-- Create from dimensions and color mode
local spr = Sprite(width, height [, colorMode])
local spr = Sprite{width=32, height=64, colorMode=ColorMode.RGB}

-- Clone existing sprite
local copy = Sprite(existingSprite)

-- Load from file
local spr = Sprite{fromFile="path/to/file.aseprite"}

-- Create from ImageSpec
local spec = ImageSpec{width=32, height=32, colorMode=ColorMode.RGB}
local spr = Sprite(spec)
```

**Sources:** [src/app/script/sprite_class.cpp:75-150](), [tests/scripts/sprite.lua:7-52]()

### Sprite Properties

| Property | Type | Read/Write | Description |
|----------|------|------------|-------------|
| `width` | `integer` | R/W | Canvas width (setting only changes canvas, not content) |
| `height` | `integer` | R/W | Canvas height |
| `colorMode` | `ColorMode` | R | Color mode (RGB, GRAYSCALE, INDEXED, TILEMAP) |
| `spec` | `ImageSpec` | R | Complete image specification |
| `filename` | `string` | R/W | Associated file path |
| `isModified` | `boolean` | R | Whether sprite has unsaved changes |
| `bounds` | `Rectangle` | R | Sprite bounds (0,0,width,height) |
| `gridBounds` | `Rectangle` | R/W | Grid configuration |
| `pixelRatio` | `Size` | R/W | Pixel aspect ratio |
| `selection` | `Selection` | R/W | Active selection mask |
| `layers` | `Layers` | R | Layer collection |
| `frames` | `Frames` | R | Frame collection |
| `cels` | `Cels` | R | All cels in sprite |
| `tags` | `Tags` | R | Animation tags |
| `slices` | `Slices` | R | Slices collection |
| `palettes` | `Palettes` | R | Palette per frame |
| `tilesets` | `Tilesets` | R | Tileset collection |
| `backgroundLayer` | `Layer` | R | Background layer (if any) |
| `transparentColor` | `integer` | R/W | Transparent color index (indexed mode) |

**Sources:** [src/app/script/sprite_class.cpp:760-1031](), [src/app/script/sprite_class.cpp:1075-1096]()

### Sprite Methods

#### Manipulation Methods

```lua
-- Resize sprite (scales all content)
sprite:resize(newWidth, newHeight)
sprite:resize{width=100, height=200}

-- Crop sprite (to selection or explicit bounds)
sprite:crop()  -- Uses current selection
sprite:crop(x, y, width, height)
sprite:crop{x=10, y=10, width=50, height=50}

-- Flatten all layers
sprite:flatten()
```

**Sources:** [src/app/script/sprite_class.cpp:160-184](), [src/app/script/sprite_class.cpp:186-209](), [src/app/script/sprite_class.cpp:328-342]()

#### Save Operations

```lua
-- Save and update filename
sprite:saveAs("output.aseprite")

-- Save copy without updating filename
sprite:saveCopyAs("backup.png")

-- Close sprite
sprite:close()
```

**Sources:** [src/app/script/sprite_class.cpp:238-251](), [src/app/script/sprite_class.cpp:253-257](), [src/app/script/sprite_class.cpp:259-271]()

#### Layer Management

```lua
-- Create new layer
local layer = sprite:newLayer()
local group = sprite:newGroup()

-- Delete layer (by reference or name)
sprite:deleteLayer(layer)
sprite:deleteLayer("LayerName")
```

**Sources:** [src/app/script/sprite_class.cpp:344-368](), [src/app/script/sprite_class.cpp:370-396]()

#### Frame Management

```lua
-- Add new frame (copies previous frame content)
local frame = sprite:newFrame(frameNumber)

-- Add empty frame
local frame = sprite:newEmptyFrame(frameNumber)

-- Delete frame
sprite:deleteFrame(frameNumber)
```

**Sources:** [src/app/script/sprite_class.cpp:398-418](), [src/app/script/sprite_class.cpp:420-438](), [src/app/script/sprite_class.cpp:440-453]()

#### Cel Operations

```lua
-- Create cel with optional image and position
local cel = sprite:newCel(layer, frame)
local cel = sprite:newCel(layer, frame, image)
local cel = sprite:newCel(layer, frame, image, position)

-- Delete cel
sprite:deleteCel(cel)
sprite:deleteCel(layer, frame)
```

**Sources:** [src/app/script/sprite_class.cpp:455-507](), [src/app/script/sprite_class.cpp:509-532]()

#### Tags and Slices

```lua
-- Create animation tag
local tag = sprite:newTag(fromFrame, toFrame)

-- Delete tag (by reference or name)
sprite:deleteTag(tag)
sprite:deleteTag("TagName")

-- Create slice
local slice = sprite:newSlice()
local slice = sprite:newSlice(Rectangle{x=0, y=0, width=32, height=32})

-- Delete slice (by reference or name)
sprite:deleteSlice(slice)
sprite:deleteSlice("SliceName")
```

**Sources:** [src/app/script/sprite_class.cpp:534-569](), [src/app/script/sprite_class.cpp:571-608]()

#### Tileset Operations

```lua
-- Create tileset
local tileset = sprite:newTileset()
local tileset = sprite:newTileset(grid)
local tileset = sprite:newTileset(grid, numTiles)
local tileset = sprite:newTileset(existingTileset)  -- Clone

-- Delete tileset
sprite:deleteTileset(tileset)
sprite:deleteTileset(tilesetIndex)

-- Tile management
local tile = sprite:newTile(tileset, [tileIndex])
sprite:deleteTile(tileset, tileIndex)
sprite:deleteTile(tile)
```

**Sources:** [src/app/script/sprite_class.cpp:610-666](), [src/app/script/sprite_class.cpp:668-705](), [src/app/script/sprite_class.cpp:707-751]()

#### Color Space and Palette

```lua
-- Assign color space (no conversion)
sprite:assignColorSpace(colorSpace)

-- Convert to color space (transforms pixel values)
sprite:convertColorSpace(colorSpace)

-- Load palette from file
sprite:loadPalette("palette.gpl")

-- Set palette
sprite:setPalette(paletteObject)
```

**Sources:** [src/app/script/sprite_class.cpp:308-326](), [src/app/script/sprite_class.cpp:273-306]()

## Layer Class

### Layer Types

Layers are polymorphic with three main types:
- **LayerImage**: Regular raster layer
- **LayerGroup**: Container for other layers
- **LayerTilemap**: Tilemap layer with associated tileset

**Sources:** [src/app/script/layer_class.cpp:184-203]()

### Layer Properties

| Property | Type | Read/Write | Description |
|----------|------|------------|-------------|
| `sprite` | `Sprite` | R | Parent sprite |
| `parent` | `Layer` or `Sprite` | R | Parent layer/sprite |
| `layers` | `Layers` | R | Child layers (groups only) |
| `stackIndex` | `integer` | R/W | Position in parent's layer list (1-based) |
| `previous` | `Layer` | R | Previous sibling layer |
| `next` | `Layer` | R | Next sibling layer |
| `name` | `string` | R/W | Layer name |
| `opacity` | `integer` | R/W | Opacity (0-255, image/group layers) |
| `blendMode` | `BlendMode` | R/W | Blend mode (image/group layers) |
| `isImage` | `boolean` | R | True if LayerImage |
| `isGroup` | `boolean` | R | True if LayerGroup |
| `isTilemap` | `boolean` | R | True if LayerTilemap |
| `isTransparent` | `boolean` | R | True if not background |
| `isBackground` | `boolean` | R | True if background layer |
| `isEditable` | `boolean` | R/W | Lock state |
| `isVisible` | `boolean` | R/W | Visibility |
| `isContinuous` | `boolean` | R/W | Continuous frames flag |
| `isCollapsed` | `boolean` | R/W | Collapsed state in timeline |
| `isExpanded` | `boolean` | R/W | Expanded state (inverse of collapsed) |
| `isReference` | `boolean` | R | True if reference layer |
| `cels` | `Cels` | R | All cels in layer |
| `tileset` | `Tileset` | R/W | Associated tileset (tilemap layers) |

**Sources:** [src/app/script/layer_class.cpp:84-283](), [src/app/script/layer_class.cpp:286-437]()

### Layer Methods

```lua
-- Get cel at specific frame
local cel = layer:cel(frameNumber)
```

**Sources:** [src/app/script/layer_class.cpp:73-82]()

### Layer Hierarchy Operations

```lua
-- Change stack position (reorder in parent)
layer.stackIndex = 3

-- Change parent
layer.parent = newParentGroup
layer.parent = sprite  -- Move to root
```

**Sources:** [src/app/script/layer_class.cpp:322-357](), [src/app/script/layer_class.cpp:424-449]()

## Cel Class

Cels link layers and frames to images. Each cel represents a layer's content at a specific frame.

### Cel Properties

| Property | Type | Read/Write | Description |
|----------|------|------------|-------------|
| `sprite` | `Sprite` | R | Parent sprite |
| `layer` | `Layer` | R | Parent layer |
| `frame` | `Frame` | R/W | Frame object (can move cel to different frame) |
| `frameNumber` | `integer` | R/W | Frame number (1-based) |
| `image` | `Image` | R/W | Image data (can replace or clear with nil) |
| `bounds` | `Rectangle` | R | Cel bounds (position + image size) |
| `position` | `Point` | R/W | Cel position in sprite |
| `opacity` | `integer` | R/W | Cel opacity (0-255) |
| `zIndex` | `integer` | R/W | Z-order for overlapping cels |
| `color` | `Color` | R/W | User data color |
| `data` | `string` | R/W | User data text |

**Sources:** [src/app/script/cel_class.cpp:39-89](), [src/app/script/cel_class.cpp:107-162]()

### Cel Operations

```lua
-- Move cel to different frame
cel.frame = 5
cel.frameNumber = 5

-- Replace cel image
cel.image = newImage

-- Clear cel (delete it)
cel.image = nil

-- Reposition cel
cel.position = Point(10, 20)
```

**Sources:** [src/app/script/cel_class.cpp:107-144]()

## Image Class

### Creating Images

```lua
-- Create from dimensions
local img = Image(width, height [, colorMode])
local img = Image{width=32, height=32, colorMode=ColorMode.RGB}

-- Create from ImageSpec
local img = Image(imageSpec)

-- Clone existing image
local copy = Image(existingImage)

-- Crop region from image
local region = Image(sourceImage, rectangle)

-- Create from sprite (renders sprite)
local img = Image(sprite)

-- Load from file
local img = Image{fromFile="path/to/file.png"}
```

**Sources:** [src/app/script/image_class.cpp:114-201](), [tests/scripts/save_file_command.lua:6-39]()

### Image Properties

| Property | Type | Read/Write | Description |
|----------|------|------------|-------------|
| `width` | `integer` | R | Image width |
| `height` | `integer` | R | Image height |
| `colorMode` | `ColorMode` | R | Pixel format |
| `spec` | `ImageSpec` | R | Complete image specification |
| `cel` | `Cel` | R | Associated cel (if any) |
| `bytes` | `string` | R | Raw pixel data |

**Sources:** [src/app/script/image_class.cpp:618-705]()

### Pixel Access Methods

```lua
-- Get pixel color
local color = image:getPixel(x, y)

-- Draw single pixel
image:drawPixel(x, y, color)

-- Iterate all pixels
for pixel in image:pixels() do
  local x, y = pixel()  -- Get position
  local value = pixel() -- Get color value
  pixel(newValue)       -- Set color value
end
```

**Sources:** [src/app/script/image_class.cpp:394-402](), [src/app/script/image_class.cpp:262-283](), [src/app/script/image_class.cpp:387-392]()

### Drawing Methods

```lua
-- Clear image
image:clear()           -- Clear with mask color
image:clear(color)      -- Clear with specific color
image:clear(rect, color) -- Clear region

-- Draw another image
image:drawImage(srcImage, x, y [, opacity, blendMode])
image:drawImage(srcImage, Point(x, y), opacity, blendMode)

-- Render sprite onto image
image:drawSprite(sprite, frameNumber, x, y)
image:drawSprite(sprite, frameNumber, Point(x, y))
```

**Sources:** [src/app/script/image_class.cpp:227-260](), [src/app/script/image_class.cpp:285-353](), [src/app/script/image_class.cpp:355-385]()

### Image Comparison and Analysis

```lua
-- Compare images
local same = image:isEqual(otherImage)

-- Check if empty (all mask color)
local empty = image:isEmpty()

-- Check if plain (all same color)
local plain = image:isPlain()
local plain = image:isPlain(color)
```

**Sources:** [src/app/script/image_class.cpp:404-437]()

### Image Transformations

```lua
-- Resize image
image:resize(width, height)
image:resize{width=64, height=64, method="bilinear"}

-- Flip image
image:flip{horizontal=true}
image:flip{vertical=true}
image:flip(FlipType.HORIZONTAL)

-- Clone image
local copy = image:clone()
```

**Sources:** [src/app/script/image_class.cpp:517-607](), [src/app/script/image_class.cpp:203-209]()

### Saving Images

```lua
-- Save image to file
image:saveAs("output.png")
image:saveAs{filename="output.png", palette=customPalette}
```

**Sources:** [src/app/script/image_class.cpp:439-515]()

## Palette Class

### Creating Palettes

```lua
-- Create with number of colors
local pal = Palette(256)

-- Clone existing palette
local copy = Palette(existingPalette)

-- Load from file
local pal = Palette{fromFile="palette.gpl"}

-- Load from resources
local pal = Palette{fromResource="DB32"}
```

**Sources:** [src/app/script/palette_class.cpp:64-127]()

### Palette Operations

```lua
-- Resize palette
palette:resize(newSize)

-- Get/set colors
local color = palette:getColor(index)
palette:setColor(index, color)

-- Get number of colors
local count = #palette
```

**Sources:** [src/app/script/palette_class.cpp:154-224]()

## Tag Class

Animation tags mark frame ranges with names and playback properties.

### Tag Properties

| Property | Type | Read/Write | Description |
|----------|------|------------|-------------|
| `sprite` | `Sprite` | R | Parent sprite |
| `fromFrame` | `Frame` | R/W | Start frame |
| `toFrame` | `Frame` | R/W | End frame |
| `frames` | `integer` | R | Number of frames in tag |
| `name` | `string` | R/W | Tag name |
| `aniDir` | `AniDir` | R/W | Animation direction (FORWARD, REVERSE, etc.) |
| `repeats` | `integer` | R/W | Number of times to repeat |
| `color` | `Color` | R/W | User data color |
| `data` | `string` | R/W | User data text |

**Sources:** [src/app/script/tag_class.cpp:39-156]()

## Slice Class

Slices define named regions of the sprite, often used for 9-slice scaling or exporting regions.

### Slice Properties

| Property | Type | Read/Write | Description |
|----------|------|------------|-------------|
| `sprite` | `Sprite` | R | Parent sprite |
| `name` | `string` | R/W | Slice name |
| `bounds` | `Rectangle` | R/W | Slice bounds |
| `center` | `Rectangle` | R/W | Center rectangle (9-slice) |
| `pivot` | `Point` | R/W | Pivot point |
| `color` | `Color` | R/W | User data color |
| `data` | `string` | R/W | User data text |

**Sources:** [src/app/script/slice_class.cpp:36-129]()

## Transaction System

All document modifications must occur within transactions for undo/redo support. Transactions group commands that can be undone as a unit.

```mermaid
graph TB
    Script["Lua Script"]
    AppTransaction["app.transaction()"]
    TxClass["Tx class<br/>(app/tx.h)"]
    Commands["cmd::* Commands<br/>(app/cmd/)"]
    DocUndo["DocUndo<br/>(app/doc_undo.h)"]
    NativeDoc["doc::Sprite<br/>doc::Layer<br/>doc::Cel"]
    
    Script -->|"app.transaction(label, fn)"| AppTransaction
    Script -->|"Direct: Tx(sprite)"| TxClass
    
    AppTransaction -->|"Creates"| TxClass
    
    TxClass -->|"tx(cmd)"| Commands
    TxClass -->|"commit()"| DocUndo
    
    Commands -->|"execute/undo"| NativeDoc
    DocUndo -->|"stores"| Commands
    
    Script -->|"app.undo()"| DocUndo
    Script -->|"app.redo()"| DocUndo
```

**Sources:** [src/app/script/app_object.cpp:129-173](), [src/app/tx.h]()

### Using Transactions

```lua
-- Automatic transaction wrapper
app.transaction(function()
  sprite:newLayer()
  sprite:newFrame()
end)

-- Named transaction (appears in undo history)
app.transaction("Create Layers", function()
  sprite:newLayer()
  sprite:newLayer()
end)

-- Manual undo/redo
app.undo()
app.redo()
```

**Sources:** [src/app/script/app_object.cpp:129-193]()

### Transaction Behavior

When modifying sprite properties within a transaction, the Lua bindings automatically create appropriate commands:

```lua
-- These operations automatically create commands if inside a transaction
sprite.width = 100              -- cmd::SetSpriteSize
layer.opacity = 128             -- cmd::SetLayerOpacity
cel.position = Point(10, 20)    -- cmd::SetCelPosition
```

If no transaction is active, some operations modify state directly without undo support. Image pixel operations always require manual transaction management for cel-bound images.

**Sources:** [src/app/script/sprite_class.cpp:913-930](), [src/app/script/layer_class.cpp:297-306](), [src/app/script/cel_class.cpp:136-144]()

### Transaction Internals

```mermaid
sequenceDiagram
    participant Script as Lua Script
    participant Tx as Tx Instance
    participant Cmd as Command
    participant Doc as Native Doc
    participant Undo as DocUndo
    
    Script->>Tx: Tx(sprite)
    Script->>Tx: tx(new cmd::SetLayerName(...))
    Tx->>Cmd: execute()
    Cmd->>Doc: Modify layer name
    
    Script->>Tx: tx(new cmd::AddFrame(...))
    Tx->>Cmd: execute()
    Cmd->>Doc: Add frame
    
    Script->>Tx: commit()
    Tx->>Undo: pushUndoer(cmds)
    
    Note over Undo: Commands stored for undo
    
    Script->>Undo: app.undo()
    Undo->>Cmd: undo()
    Cmd->>Doc: Restore previous state
```

**Sources:** [src/app/tx.h](), [src/app/doc_undo.h]()

## Drawing with Tools

The `app.useTool()` function provides programmatic access to Aseprite's drawing tools:

```lua
app.useTool{
  tool="pencil",           -- Tool name or Tool object
  color=Color(255, 0, 0),  -- Drawing color
  brush=Brush(1),          -- Brush to use
  points={Point(0, 0), Point(10, 10)}, -- Stroke points
  
  -- Optional parameters
  layer=targetLayer,       -- Specific layer
  frame=5,                 -- Specific frame
  cel=targetCel,          -- Specific cel
  
  -- Tool parameters
  ink=Ink.SIMPLE,          -- Ink type
  opacity=255,             -- Opacity (0-255)
  button=MouseButton.LEFT, -- Left or right button
  
  -- Tilemap mode
  tilemapMode=TilemapMode.TILES,
  tilesetMode=TilesetMode.MANUAL,
  
  -- Selection ink parameters
  selection=SelectionMode.REPLACE,
  
  -- Flood fill parameters
  tolerance=0,
  contiguous=true,
  
  -- Freehand algorithm
  freehandAlgorithm=FreehandAlgorithm.DEFAULT
}
```

**Sources:** [src/app/script/app_object.cpp:268-499]()

## Object Lifecycle and Memory Management

### Reference Counting

Lua wrapper objects use `doc::ObjectId` for indirection. Native objects are owned by the document and managed through the command system.

```mermaid
graph LR
    subgraph "Lua Userdata"
        SpriteUD["Sprite userdata<br/>spriteId: ObjectId"]
        LayerUD["Layer userdata<br/>layerId: ObjectId"]
        CelUD["Cel userdata<br/>celId: ObjectId"]
    end
    
    subgraph "Object Registry"
        Registry["doc::ObjectId -> Object*<br/>Global lookup table"]
    end
    
    subgraph "Native Objects"
        NativeSprite["doc::Sprite<br/>(owned by Doc)"]
        NativeLayer["doc::Layer<br/>(owned by Sprite)"]
        NativeCel["doc::Cel<br/>(owned by Layer)"]
    end
    
    SpriteUD -->|"spriteId"| Registry
    LayerUD -->|"layerId"| Registry
    CelUD -->|"celId"| Registry
    
    Registry -->|"lookup"| NativeSprite
    Registry -->|"lookup"| NativeLayer
    Registry -->|"lookup"| NativeCel
    
    NativeSprite -->|"owns"| NativeLayer
    NativeLayer -->|"owns"| NativeCel
```

**Sources:** [src/app/script/docobj.h](), [src/app/script/image_class.cpp:55-102]()

### Image Ownership

Images have special ownership rules:
- **Cel-owned images**: Referenced by `celId`, owned by cel
- **Standalone images**: Created without cel, owned by Lua (deleted on GC)
- **Tileset images**: Referenced by `tilesetId + tileIndex`

```lua
-- Standalone image (Lua owns it)
local img = Image(32, 32)

-- Cel-owned image (cel owns it)
local cel = sprite:newCel(layer, 1)
local img = cel.image  -- References cel's image

-- After GC of standalone image wrapper, native image is deleted
img = nil
collectgarbage()
```

**Sources:** [src/app/script/image_class.cpp:55-102](), [src/app/script/image_class.cpp:211-217]()

## Error Handling

Document manipulation functions validate inputs and throw Lua errors on invalid operations:

```lua
-- Out of bounds frame
local success, err = pcall(function()
  sprite:newFrame(999999)  -- Frame out of bounds
end)

-- Invalid operations
if not success then
  print("Error:", err)  -- "frame index out of bounds"
end
```

The `check_docobj()` function validates that object IDs still resolve to valid objects:

**Sources:** [src/app/script/sprite_class.cpp:405-407](), [src/app/script/docobj.h]()

---

# Page: Dialog and UI API

# Dialog and UI API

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
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



This page documents the Lua scripting API for creating custom user interfaces in Aseprite through the `Dialog` class and associated widget types. Scripts can build interactive dialogs with standard UI controls (buttons, entries, sliders, etc.) and custom drawing areas.

For information about the underlying UI framework that powers these script-exposed dialogs, see [UI Framework](#2). For the broader scripting engine architecture, see [Scripting System Architecture](#7.1).

## Dialog Class Architecture

The `Dialog` class provides a declarative API for building custom UI windows. Each dialog is backed by a native `DialogWindow` (a subclass of `WindowWithHand`) containing a grid layout system.

```mermaid
graph TB
    LuaScript["Lua Script<br/>Dialog:new()"]
    DialogUD["Dialog userdata<br/>(Lua-side object)"]
    DialogStruct["Dialog struct<br/>(C++ data)"]
    DialogWindow["DialogWindow<br/>(ui::WindowWithHand)"]
    Grid["ui::Grid<br/>(2 columns)"]
    Widgets["UI Widgets<br/>(Button, Entry, etc.)"]
    
    LuaScript -->|creates| DialogUD
    DialogUD -->|wraps| DialogStruct
    DialogStruct -->|owns| DialogWindow
    DialogWindow -->|contains| Grid
    Grid -->|arranges| Widgets
    
    DialogStruct -->|maintains| DataWidgets["dataWidgets map<br/>(id -> widget)"]
    DialogStruct -->|maintains| LabelWidgets["labelWidgets map<br/>(id -> label)"]
    
    style DialogStruct fill:#ffcc99
    style DialogWindow fill:#99ccff
```

**Sources:** [src/app/script/dialog_class.cpp:122-284]()

### Dialog Lifecycle

```mermaid
sequenceDiagram
    participant Script as Lua Script
    participant Engine as Script Engine
    participant Dialog as Dialog struct
    participant Window as DialogWindow
    participant Registry as LUA_REGISTRYINDEX
    
    Script->>Engine: Dialog{ title="..." }
    Engine->>Dialog: Dialog_new()
    Dialog->>Window: create DialogWindow
    Dialog->>Dialog: Initialize grid, maps
    
    Script->>Dialog: dialog:button{...}
    Dialog->>Window: Add widget to grid
    
    Script->>Dialog: dialog:show{wait=false}
    Dialog->>Registry: lua_ref (showRef)
    Note over Dialog,Registry: Keep dialog alive while shown
    Dialog->>Window: openWindow()
    Window-->>Script: Return immediately (wait=false)
    
    Window->>Window: User interaction
    Window->>Dialog: Close signal
    Dialog->>Registry: luaL_unref (showRef)
    Note over Dialog,Registry: Dialog can now be GC'd
```

**Sources:** [src/app/script/dialog_class.cpp:344-417](), [src/app/script/dialog_class.cpp:427-504](), [src/app/script/dialog_class.cpp:168-197]()

### Dialog Creation and Configuration

Dialogs are created with optional configuration parameters:

| Parameter | Type | Description |
|-----------|------|-------------|
| `title` | string | Window title text |
| `notitlebar` | boolean | Create borderless window |
| `resizeable` | boolean | Allow window resize (default: true) |
| `autofit` | integer | Auto-fit alignment flags (default: LEFT \| TOP) |
| `parent` | Dialog | Parent dialog for display context |
| `onclose` | function | Callback when dialog closes |

**Sources:** [src/app/script/dialog_class.cpp:344-417]()

## Widget Types and Properties

All widgets are added through methods like `dialog:button{...}` or `dialog:entry{...}`. Common properties across widget types:

| Property | Type | Purpose |
|----------|------|---------|
| `id` | string | Identifier for data retrieval |
| `label` | string | Label text displayed before widget |
| `visible` | boolean | Initial visibility state |
| `enabled` | boolean | Whether widget accepts input |
| `focus` | boolean | Request focus on dialog open |
| `hexpand` | boolean | Expand horizontally (default varies) |
| `vexpand` | boolean | Expand vertically (default varies) |

**Sources:** [src/app/script/dialog_class.cpp:561-682]()

### Standard Widget Types

```mermaid
graph LR
    subgraph "Interactive Widgets"
        Button["button<br/>{text, onclick}"]
        Check["check<br/>{text, selected, onclick}"]
        Radio["radio<br/>{text, selected, onclick}"]
        Entry["entry<br/>{text, onchange}"]
        Number["number<br/>{text, decimals, onchange}"]
        Slider["slider<br/>{min, max, value, onchange/onrelease}"]
    end
    
    subgraph "Selection Widgets"
        Combobox["combobox<br/>{options, option, onchange}"]
        Color["color<br/>{color, onchange}"]
        Shades["shades<br/>{colors, mode, onclick}"]
        File["file<br/>{filename, save, filetypes}"]
    end
    
    subgraph "Display Widgets"
        Label["label<br/>{text}"]
        Separator["separator<br/>{text}"]
    end
    
    subgraph "Custom Widgets"
        Canvas["canvas<br/>{width, height, onpaint}"]
    end
```

**Sources:** [src/app/script/dialog_class.cpp:701-1156]()

### Widget-Specific Details

#### Button, Check, and Radio

- **Button**: Closes dialog by default unless `onclick` provided
- **Check**: Checkbox with boolean state
- **Radio**: Radio buttons automatically grouped by label changes

```
dialog:button{
  id = "ok",
  text = "&OK",     -- & creates mnemonic
  onclick = function() ... end
}

dialog:radio{
  id = "mode",
  text = "Option A",
  selected = true
}
```

**Sources:** [src/app/script/dialog_class.cpp:752-833]()

#### Entry and Number

- **Entry**: Text input with change events
- **Number**: Numeric input with expression evaluation (via `ExprEntry`)

```
dialog:entry{
  id = "name",
  text = "default",
  onchange = function() ... end
}

dialog:number{
  id = "value",
  text = "10",
  decimals = 2,  -- Decimal places
  onchange = function() ... end
}
```

**Sources:** [src/app/script/dialog_class.cpp:840-895]()

#### Slider

Provides continuous value selection with optional release event:

```
dialog:slider{
  id = "opacity",
  min = 0,
  max = 255,
  value = 128,
  onchange = function() ... end,  -- During drag
  onrelease = function() ... end  -- On release
}
```

**Sources:** [src/app/script/dialog_class.cpp:897-944]()

#### Color and Shades

- **Color**: Color picker button
- **Shades**: Color palette with pick or sort modes

```
dialog:color{
  id = "fg",
  color = Color(255, 0, 0),
  onchange = function(ev) 
    print(ev.color)
  end
}

dialog:shades{
  id = "palette",
  colors = {Color(255,0,0), Color(0,255,0)},
  mode = "pick",  -- or "sort"
  onclick = function(ev)
    print(ev.button, ev.color)
  end
}
```

**Sources:** [src/app/script/dialog_class.cpp:984-1062]()

#### File Selection

File picker with entry field and browse button:

```
dialog:file{
  id = "path",
  filename = "image.png",
  save = true,  -- Save vs Open dialog
  filetypes = {"png", "jpg"},
  entry = true  -- Show text entry
}
```

**Sources:** [src/app/script/dialog_class.cpp:1064-1156]()

## Canvas Widget and Custom Drawing

The `Canvas` widget enables custom graphics and full event handling for interactive drawing areas.

```mermaid
graph TB
    Canvas["Canvas<br/>(ui::Widget subclass)"]
    Surface["os::SurfaceRef<br/>(backing buffer)"]
    GraphicsContext["GraphicsContext<br/>(drawing API)"]
    Events["Event Signals"]
    
    Canvas -->|owns| Surface
    Canvas -->|creates on paint| GraphicsContext
    GraphicsContext -->|draws to| Surface
    Canvas -->|emits| Events
    
    subgraph "Event Types"
        Paint["Paint<br/>(GraphicsContext)"]
        KeyDown["KeyDown<br/>(KeyMessage)"]
        KeyUp["KeyUp<br/>(KeyMessage)"]
        MouseMove["MouseMove<br/>(MouseMessage)"]
        MouseDown["MouseDown<br/>(MouseMessage)"]
        MouseUp["MouseUp<br/>(MouseMessage)"]
        DoubleClick["DoubleClick<br/>(MouseMessage)"]
        Wheel["Wheel<br/>(MouseMessage)"]
        TouchMagnify["TouchMagnify<br/>(TouchMessage)"]
    end
    
    style Canvas fill:#99ff99
    style GraphicsContext fill:#ffcc99
```

**Sources:** [src/app/script/canvas_widget.h:23-70](), [src/app/script/canvas_widget.cpp:39-218]()

### Canvas Creation and Properties

```
dialog:canvas{
  id = "viewport",
  width = 256,
  height = 256,
  autoscaling = true,  -- Auto-scale for UI scale
  hexpand = false,     -- Canvas default: not expansive
  vexpand = false,
  onpaint = function(ev) ... end,
  onmousemove = function(ev) ... end,
  onmousedown = function(ev) ... end,
  onmouseup = function(ev) ... end,
  onkeydown = function(ev) ... end,
  -- ... other event handlers
}
```

**Sources:** [src/app/script/dialog_class.cpp:1255-1398]()

### Canvas Event Properties

All mouse and key events receive event objects with standardized properties:

| Property | Type | Events | Description |
|----------|------|--------|-------------|
| `x`, `y` | integer | Mouse, Touch | Coordinates relative to canvas |
| `button` | integer | Mouse | Mouse button (see MouseButton enum) |
| `altKey` | boolean | All | Alt modifier pressed |
| `ctrlKey` | boolean | All | Ctrl modifier pressed |
| `shiftKey` | boolean | All | Shift modifier pressed |
| `spaceKey` | boolean | All | Space modifier pressed |
| `metaKey` | boolean | All | Cmd/Win modifier pressed |
| `pressure` | number | Mouse | Pen pressure (0.0-1.0) |
| `key` | string | Key | Unicode character |
| `code` | string | Key | Virtual key code |
| `repeat` | integer | Key | Repeat count |
| `deltaX`, `deltaY` | number | Wheel | Scroll delta |
| `magnification` | number | Touch | Pinch zoom factor |

**Sources:** [src/app/script/dialog_class.cpp:1159-1254]()

### GraphicsContext Drawing API

The `GraphicsContext` object passed to `onpaint` provides drawing operations:

```lua
canvas:onpaint = function(ev)
  local gc = ev.context
  
  -- Properties
  gc.width, gc.height
  gc.antialias = true
  gc.color = Color(255, 0, 0)
  gc.strokeWidth = 2
  gc.blendMode = BlendMode.NORMAL
  
  -- Drawing operations
  gc:fillRect(Rectangle(0, 0, 100, 100))
  gc:strokeRect(Rectangle(10, 10, 80, 80))
  gc:fillText("Hello", 50, 50)
  gc:drawImage(image, x, y)
  gc:drawThemeRect("button", Rectangle(...))
  
  -- Transformations
  gc:save()
  gc:translate(dx, dy)
  gc:scale(sx, sy)
  gc:rotate(angle)
  gc:restore()
end
```

**Sources:** [src/app/script/graphics_context.h](), referenced in [src/app/script/dialog_class.cpp:1297-1302]()

### Auto-Scaling Behavior

When `autoscaling = true` (default), the canvas automatically scales all drawing and input coordinates by the UI scale factor. This simplifies script writing:

- Drawing operations are scaled up for high-DPI displays
- Mouse/touch coordinates are scaled down to logical pixels
- Scripts work with consistent logical coordinates

**Sources:** [src/app/script/canvas_widget.cpp:53-62](), [src/app/script/canvas_widget.cpp:76-85](), [src/app/script/canvas_widget.cpp:187-202]()

## Event Handling and Signal Connections

Widget events are connected using the `Dialog_connect_signal` template function, which stores callbacks in the dialog's uservalue table to prevent garbage collection while the dialog is visible.

```mermaid
sequenceDiagram
    participant Script as Lua Script
    participant Dialog as Dialog struct
    participant Uservalue as Dialog Uservalue Table
    participant Widget as UI Widget
    participant Signal as obs::signal
    
    Script->>Dialog: button{onclick=func}
    Dialog->>Uservalue: Store function copy
    Dialog->>Signal: Connect lambda
    Note over Dialog,Signal: Lambda captures function index
    
    Widget->>Signal: User clicks button
    Signal->>Dialog: Invoke lambda
    Dialog->>Uservalue: Retrieve function by index
    Dialog->>Script: lua_pcall(function, event_data)
    
    Note over Dialog,Script: Event data table contains<br/>button, color, etc.
```

**Sources:** [src/app/script/dialog_class.cpp:286-342]()

### Event Callback Pattern

All event callbacks receive a single table parameter with event-specific data:

```lua
dialog:button{
  onclick = function()
    -- Button events have no extra data
  end
}

dialog:slider{
  onchange = function()
    -- Access current value via dialog.data.id
  end
}

dialog:shades{
  onclick = function(ev)
    print(ev.button)  -- Mouse button
    print(ev.color)   -- Clicked color
  end
}

dialog:canvas{
  onmousedown = function(ev)
    print(ev.x, ev.y)
    print(ev.button)
    print(ev.ctrlKey, ev.shiftKey)
  end
}
```

**Sources:** [src/app/script/dialog_class.cpp:782-789](), [src/app/script/dialog_class.cpp:1041-1056](), [src/app/script/dialog_class.cpp:1208-1236]()

### Key Event Propagation Control

Canvas key events can stop propagation to prevent the dialog from handling the key:

```lua
dialog:canvas{
  onkeydown = function(ev)
    if ev.code == "Space" then
      ev.stopPropagation()  -- Prevent default handling
      -- Handle space key
    end
  end
}
```

**Sources:** [src/app/script/canvas_widget.cpp:31-37](), [src/app/script/dialog_class.cpp:1194-1198]()

## Dialog Display and Lifecycle Management

### Showing Dialogs

The `show()` method displays the dialog with optional parameters:

```lua
-- Modal dialog (blocks until closed)
dialog:show()

-- Non-blocking dialog
dialog:show{wait=false}

-- With hand tool enabled
dialog:show{hand=true}

-- Set initial bounds
dialog:show{
  bounds=Rectangle(100, 100, 400, 300)
}

-- Auto-add scrollbars if needed
dialog:show{
  autoscrollbars=true
}
```

**Sources:** [src/app/script/dialog_class.cpp:427-504]()

### Reference Counting for GC Prevention

When `show{wait=false}` is called, the dialog stores a reference in `LUA_REGISTRYINDEX` to prevent garbage collection:

1. **On show**: `refShow()` creates registry reference
2. **While visible**: Dialog callbacks can access dialog
3. **On close**: `unrefShow()` removes reference, enabling GC

This allows local dialog variables to work correctly:

```lua
local function showDialog()
  local dlg = Dialog()
  dlg:button{text="Close", onclick=function() dlg:close() end}
  dlg:show{wait=false}
  -- dlg goes out of scope but stays alive due to registry ref
end
```

**Sources:** [src/app/script/dialog_class.cpp:168-197](), [src/app/script/dialog_class.cpp:410-414]()

### Context Menu Mode

Dialogs can be shown as popup menus at specific positions:

```lua
dialog:showMenu{
  position=Point(x, y)  -- Default: mouse position
}
```

This moves dialog widgets into a `Menu` temporarily using the `MoveChildren` helper class.

**Sources:** [src/app/script/dialog_class.cpp:529-551](), [src/app/script/dialog_class.cpp:507-527]()

## Data Retrieval and Widget Access

### Dialog Data Table

The `dialog.data` property returns a table with all widget values by ID:

```lua
local dlg = Dialog()
dlg:entry{id="name", text="default"}
dlg:slider{id="opacity", value=128}
dlg:check{id="enabled", selected=true}
dlg:show()

print(dlg.data.name)      -- "default" (or user input)
print(dlg.data.opacity)   -- 128 (or slider value)
print(dlg.data.enabled)   -- true (or checkbox state)
```

**Sources:** [src/app/script/dialog_class.cpp:1413-1576]()

### Data Retrieval by Widget Type

| Widget Type | Data Value |
|-------------|------------|
| `button` | `true` if this button closed the dialog |
| `check` | `boolean` (selected state) |
| `radio` | `string` (selected radio's text) |
| `entry` | `string` (text content) |
| `number` | `number` (evaluated expression) |
| `slider` | `integer` (current value) |
| `combobox` | `string` (selected option) |
| `color` | `Color` object |
| `shades` | `table` of `Color` objects |
| `file` | `string` (file path) |

**Sources:** [src/app/script/dialog_class.cpp:1413-1576]()

### Modifying Widgets After Creation

Widget properties can be modified through `dialog.data`:

```lua
-- Change widget values
dlg.data.opacity = 200

-- Change bounds
dlg.bounds = Rectangle(x, y, w, h)

-- Modify label visibility/text
dlg:modify{
  id = "myWidget",
  visible = false,
  label = "New Label"
}
```

**Sources:** [src/app/script/dialog_class.cpp:1578-1663](), [src/app/script/dialog_class.cpp:207-220]()

## Layout and Grid System

Dialogs use a two-column grid layout system:

```
| Label Column | Widget Column |
|--------------|---------------|
| "Name:"      | [entry field] |
| "Opacity:"   | [slider]      |
| (empty)      | [button]      |
```

**Sources:** [src/app/script/dialog_class.cpp:73-84]()

### Row Management

- **Auto row**: Different widget types create new rows automatically
- **Manual row**: `dialog:newrow()` forces a new row
- **Always row**: `dialog:newrow{always=true}` creates new row for every subsequent widget

```lua
dialog:entry{id="a"}
dialog:entry{id="b"}  -- Same row (same widget type)

dialog:newrow()
dialog:slider{id="c"} -- New row

dialog:newrow{always=true}
dialog:button{text="OK"}    -- New row
dialog:button{text="Cancel"} -- New row (always mode)
```

**Sources:** [src/app/script/dialog_class.cpp:684-699](), [src/app/script/dialog_class.cpp:594-601]()

### Spanning and Expansion

Widgets can control their layout behavior:

- **Column spanning**: Separators and tabs span both columns when unlabeled
- **Horizontal expansion**: Most widgets expand horizontally by default
- **Vertical expansion**: Canvas widgets expand vertically by default

**Sources:** [src/app/script/dialog_class.cpp:664-674](), [src/app/script/dialog_class.cpp:590-638]()

## Window Bounds and Display Management

### Multi-Display Support

Dialogs can be parented to other dialogs for display context:

```lua
local dlg2 = Dialog{
  parent = dlg1  -- Use dlg1's display
}
```

When a dialog has its own display (separate window), bounds are relative to the parent display's coordinate system.

**Sources:** [src/app/script/dialog_class.cpp:229-283](), [src/app/script/dialog_class.cpp:393-399]()

### Bounds Coordinate System

Dialog bounds are reported in parent-relative coordinates:

```lua
-- Get bounds relative to parent window
local bounds = dlg.bounds  -- Rectangle

-- Set bounds (also relative to parent)
dlg.bounds = Rectangle(100, 100, 400, 300)
```

For dialogs with their own display, the origin is calculated relative to the main window's content rectangle.

**Sources:** [src/app/script/dialog_class.cpp:240-256](), [src/app/script/dialog_class.cpp:258-283]()

---

# Page: App Object and Commands

# App Object and Commands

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
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



This page documents the `app` global object in Aseprite's Lua scripting API and the command execution system. The `app` object serves as the primary interface for scripts to interact with the application, providing access to the active document state, transaction management, command execution, and UI interactions.

For information about the scripting engine initialization and class registration, see [7.1](#7.1). For document manipulation through sprite, layer, and image objects, see [7.2](#7.2). For creating custom UI dialogs, see [7.3](#7.3).

## Overview of the App Object

The `app` global object is the main entry point for Lua scripts to interact with Aseprite. It exposes application-level functionality including:

- **Document State Access**: Properties for the active sprite, layer, frame, cel, image, and tag
- **Transaction Management**: Methods for grouping operations with undo/redo support
- **Command Execution**: Interface to execute built-in Aseprite commands
- **Tool Control**: Programmatic tool usage via `app.useTool()`
- **UI Interactions**: Alert dialogs, status bar tips, and screen refresh
- **Color Management**: Access to foreground/background colors and tiles
- **Application Metadata**: Version information and UI availability checking

Sources: [src/app/script/app_object.cpp:1-870]()

## App Object Structure

```mermaid
graph TB
    subgraph "App Global Object"
        app[app]
        
        subgraph "Document State Properties"
            sprite["sprite<br/>(active Sprite)"]
            layer["layer<br/>(active Layer)"]
            frame["frame<br/>(active Frame)"]
            cel["cel<br/>(active Cel)"]
            image["image<br/>(active Image)"]
            tag["tag<br/>(active Tag)"]
        end
        
        subgraph "Document Collections"
            sprites["sprites<br/>(all open sprites)"]
            range["range<br/>(DocRange)"]
            site["site<br/>(Site)"]
        end
        
        subgraph "State Methods"
            transaction["transaction(fn)<br/>transaction(label, fn)"]
            undo["undo()"]
            redo["redo()"]
            refresh["refresh()"]
        end
        
        subgraph "Command & Tool"
            command["command"]
            useTool["useTool(params)"]
        end
        
        subgraph "UI Methods"
            alert["alert(text)<br/>alert({...})"]
            tip["tip(text, duration)"]
            open["open(filename)"]
            exit["exit()"]
        end
        
        subgraph "Color & Tool Properties"
            fgColor["fgColor / bgColor"]
            fgTile["fgTile / bgTile"]
            tool["tool (active Tool)"]
            brush["brush (active Brush)"]
        end
        
        subgraph "UI Access"
            editor["editor (Editor)"]
            window["window (Window)"]
            isUIAvailable["isUIAvailable"]
            uiScale["uiScale"]
        end
        
        subgraph "Other Objects"
            events["events"]
            theme["theme"]
            clipboard["clipboard"]
            defaultPalette["defaultPalette"]
        end
        
        app --> sprite
        app --> layer
        app --> frame
        app --> cel
        app --> image
        app --> tag
        app --> sprites
        app --> range
        app --> site
        app --> transaction
        app --> undo
        app --> redo
        app --> refresh
        app --> command
        app --> useTool
        app --> alert
        app --> tip
        app --> open
        app --> exit
        app --> fgColor
        app --> fgTile
        app --> tool
        app --> brush
        app --> editor
        app --> window
        app --> isUIAvailable
        app --> uiScale
        app --> events
        app --> theme
        app --> clipboard
        app --> defaultPalette
    end
```

Sources: [src/app/script/app_object.cpp:852-897]()

## Transaction System

The transaction system provides undo/redo functionality by grouping document modifications into atomic units. All document changes must occur within a transaction to be undoable.

### Transaction Flow

```mermaid
sequenceDiagram
    participant Script as Lua Script
    participant AppObj as app.transaction()
    participant Context as app::Context
    participant Writer as ContextWriter
    participant Tx as Transaction
    participant Cmd as Command/API
    participant Doc as Doc/DocUndo
    
    Script->>AppObj: app.transaction("Label", function)
    AppObj->>Context: Get active context
    AppObj->>Writer: ContextWriter(ctx, "Label")
    Note over Writer: Acquires write lock on document
    
    AppObj->>Tx: Create Tx(writer, label)
    AppObj->>Script: Execute function
    
    loop Document Operations
        Script->>Cmd: Modify sprite/layer/cel
        Cmd->>Tx: Add command to transaction
        Tx->>Doc: Apply changes
    end
    
    alt Function succeeds
        Script->>AppObj: Return normally
        AppObj->>Tx: commit()
        Tx->>Doc: Add transaction to undo history
    else Function throws error
        Script->>AppObj: Throw exception
        AppObj->>Tx: Automatic rollback (no commit)
        Tx->>Doc: Discard changes
    end
    
    AppObj->>Writer: Release lock
    AppObj->>Script: Return results
```

Sources: [src/app/script/app_object.cpp:129-173]()

### Transaction Usage

The `app.transaction()` function wraps a series of operations in an undoable transaction:

```lua
-- Basic transaction
app.transaction(function()
  sprite:newLayer()
  sprite:newFrame()
end)

-- Transaction with custom label
app.transaction("My Custom Action", function()
  layer.opacity = 128
  layer.name = "Modified"
end)
```

**Key Implementation Details:**

- **Locking**: `ContextWriter` acquires a write lock on the document for the entire transaction [src/app/script/app_object.cpp:158]()
- **Re-entrant**: The `RWLock` is re-entrant, allowing commands inside transactions to create inner `ContextWriter` instances [src/app/script/app_object.cpp:156-157]()
- **Commit Requirement**: Transaction only commits if the function completes successfully without errors [src/app/script/app_object.cpp:163]()
- **Error Handling**: If the function throws an error, changes are automatically rolled back [src/app/script/app_object.cpp:165]()

The transaction infrastructure is built on the `Tx` class which uses the command pattern to record all modifications:

| Component | Purpose |
|-----------|---------|
| `Tx` | Transaction wrapper that manages command execution and commit |
| `ContextWriter` | Acquires write lock on document, prevents concurrent modifications |
| `cmd::*` classes | Individual commands that can be executed, undone, and redone |
| `DocUndo` | Manages undo/redo history for a document |

Sources: [src/app/script/app_object.cpp:129-173](), [src/app/tx.h]()

### Undo and Redo

The `app.undo()` and `app.redo()` functions execute undo/redo operations on the active document:

```lua
app.undo()  -- Undo last transaction
app.redo()  -- Redo last undone transaction
```

These functions internally execute the built-in `Undo` and `Redo` commands through the command system.

Sources: [src/app/script/app_object.cpp:175-193]()

## Command Execution System

The command system allows scripts to execute any built-in Aseprite command with parameters. Commands are accessed through the `app.command` object, which is registered separately.

### Command Execution Pattern

Commands are executed using string identifiers and parameter tables:

```lua
-- Execute command by name
app.command.OpenFile()

-- Execute with parameters
app.command.SaveFileCopyAs{
  filename = "output.png",
  useUI = false
}

-- Execute through Commands instance
local cmd = Commands.instance():byId(CommandId.SpriteSize())
ctx:executeCommand(cmd, params)
```

**Command Infrastructure:**

- **Command Registry**: `Commands::instance()` maintains a registry of all available commands [src/app/commands/commands.h]()
- **Command IDs**: Each command has a unique `CommandId` enum value [src/app/commands/command_ids.h]()
- **Params**: Commands receive parameters through the `Params` class, which stores key-value pairs [src/app/commands/params.h]()
- **Context**: Commands execute in the context of the active application state [src/app/context.h]()

Sources: [src/app/script/app_object.cpp:14-15](), [src/app/commands/commands.h]()

## Active Document State

The `app` object provides both getters and setters for the active document state. These properties automatically track the currently active sprite, layer, frame, cel, image, and tag.

### State Property Table

| Property | Type | Get | Set | Description |
|----------|------|-----|-----|-------------|
| `sprite` | `Sprite` | ✓ | ✓ | Active sprite (document) |
| `layer` | `Layer` | ✓ | ✓ | Active layer in the sprite |
| `frame` | `Frame` | ✓ | ✓ | Active frame number |
| `cel` | `Cel` | ✓ | ✓ | Active cel (layer + frame) |
| `image` | `Image` | ✓ | ✓ | Image of the active cel |
| `tag` | `Tag` | ✓ | - | Tag containing the active frame |
| `site` | `Site` | ✓ | - | Complete site information |
| `range` | `DocRange` | ✓ | - | Selected range in timeline |
| `sprites` | `Array` | ✓ | - | All open sprites |

### State Management Implementation

```mermaid
graph LR
    subgraph "Getters"
        GetSprite["App_get_sprite()"]
        GetLayer["App_get_layer()"]
        GetFrame["App_get_frame()"]
        GetCel["App_get_cel()"]
        GetImage["App_get_image()"]
        GetTag["App_get_tag()"]
    end
    
    subgraph "App Context"
        Context["App::instance()->context()"]
        ActiveSite["context->activeSite()"]
        ActiveDoc["context->activeDocument()"]
    end
    
    subgraph "Setters"
        SetSprite["App_set_sprite()"]
        SetLayer["App_set_layer()"]
        SetFrame["App_set_frame()"]
        SetCel["App_set_cel()"]
        SetImage["App_set_image()"]
    end
    
    subgraph "Context Modifications"
        SetActiveDoc["setActiveDocument()"]
        SetActiveLayer["setActiveLayer()"]
        SetActiveFrame["setActiveFrame()"]
    end
    
    GetSprite --> Context
    GetLayer --> Context
    GetFrame --> Context
    GetCel --> Context
    GetImage --> Context
    GetTag --> Context
    
    Context --> ActiveSite
    Context --> ActiveDoc
    
    SetSprite --> SetActiveDoc
    SetLayer --> SetActiveLayer
    SetFrame --> SetActiveFrame
    SetCel --> SetActiveLayer
    SetCel --> SetActiveFrame
    SetImage --> SetActiveLayer
    SetImage --> SetActiveFrame
```

Sources: [src/app/script/app_object.cpp:573-826]()

**Implementation Details:**

- **Getters**: Read from `App::instance()->context()->activeSite()` [src/app/script/app_object.cpp:573-648]()
- **Setters**: Modify context through methods like `setActiveDocument()`, `setActiveLayer()`, `setActiveFrame()` [src/app/script/app_object.cpp:782-826]()
- **Tag Resolution**: The active tag is resolved either from the Timeline UI if available, or from the sprite's tag collection [src/app/script/app_object.cpp:628-647]()
- **Site Object**: The `site` property provides a complete snapshot of the active state (sprite, layer, frame, cel, tilemap mode) [src/app/script/app_object.cpp:704-710]()

Sources: [src/app/script/app_object.cpp:573-826]()

## Tool Usage from Scripts

The `app.useTool()` function allows scripts to programmatically use drawing tools with full control over parameters.

### Tool Usage Parameters

```mermaid
graph TB
    subgraph "app.useTool Parameters"
        params["useTool(params)"]
        
        subgraph "Target Selection"
            layer["layer (Layer)"]
            frame["frame (number)"]
            cel["cel (Cel)"]
        end
        
        subgraph "Tool Configuration"
            tool["tool (string/Tool)"]
            button["button (MouseButton)"]
            ink["ink (InkType)"]
        end
        
        subgraph "Drawing Settings"
            color["color (Color)"]
            bgColor["bgColor (Color)"]
            brush["brush (Brush)"]
            opacity["opacity (0-255)"]
            tolerance["tolerance (0-255)"]
            contiguous["contiguous (boolean)"]
        end
        
        subgraph "Tilemap Support"
            tilemapMode["tilemapMode (TilemapMode)"]
            tilesetMode["tilesetMode (TilesetMode)"]
        end
        
        subgraph "Selection Options"
            selection["selection (SelectionMode)"]
        end
        
        subgraph "Points"
            points["points (array of Points)"]
        end
        
        params --> layer
        params --> frame
        params --> cel
        params --> tool
        params --> button
        params --> ink
        params --> color
        params --> bgColor
        params --> brush
        params --> opacity
        params --> tolerance
        params --> contiguous
        params --> tilemapMode
        params --> tilesetMode
        params --> selection
        params --> points
    end
```

Sources: [src/app/script/app_object.cpp:268-498]()

### Tool Loop Execution Flow

```mermaid
sequenceDiagram
    participant Script as Lua Script
    participant UseTool as app.useTool()
    participant ToolLoop as tools::ToolLoop
    participant Manager as ToolLoopManager
    participant Cmd as Commands
    participant Site as Site/Document
    
    Script->>UseTool: useTool({params})
    UseTool->>UseTool: Parse parameters (tool, color, brush, etc.)
    UseTool->>Site: Determine target (layer, frame, cel)
    
    UseTool->>ToolLoop: create_tool_loop_for_script(ctx, site, params)
    Note over ToolLoop: Creates ToolLoop with:<br/>- Tool & Controller<br/>- Ink & Intertwine<br/>- Brush & PointShape<br/>- Colors & Opacity
    
    UseTool->>Manager: ToolLoopManager(loop)
    
    loop For each point in params.points
        UseTool->>Manager: prepareLoop(pointer) [first point]
        UseTool->>Manager: pressButton(pointer) [first point]
        UseTool->>Manager: movement(pointer) [subsequent points]
        Manager->>ToolLoop: Execute drawing operations
        ToolLoop->>Cmd: Apply commands to document
        Cmd->>Site: Modify image/cel data
    end
    
    UseTool->>Manager: releaseButton(lastPointer)
    UseTool->>Manager: end()
    Manager->>ToolLoop: Finalize tool loop
    ToolLoop->>Site: Commit changes
```

Sources: [src/app/script/app_object.cpp:452-498]()

**Tool Parameter Resolution:**

1. **Tool Selection**: Defaults to active tool, can be overridden by name or Tool object [src/app/script/app_object.cpp:322-337]()
2. **Ink Selection**: Defaults to tool's default ink for the button, can be overridden by `InkType` [src/app/script/app_object.cpp:339-343]()
3. **Brush**: Defaults to active brush from context bar, falls back to 1-pixel circle brush [src/app/script/app_object.cpp:386-400]()
4. **Colors**: Default to foreground/background colors or tiles depending on tilemap mode [src/app/script/app_object.cpp:360-376]()
5. **Opacity/Tolerance**: Optional parameters with sensible defaults [src/app/script/app_object.cpp:403-415]()

Sources: [src/app/script/app_object.cpp:268-498]()

## UI Interactions

The `app` object provides functions for interacting with the user interface, including alerts, tooltips, and screen refresh.

### Alert Dialogs

The `app.alert()` function displays modal alert dialogs:

```lua
-- Simple alert
app.alert("Error occurred!")

-- Structured alert with buttons
local result = app.alert{
  title = "Confirm Action",
  text = {"Are you sure?", "This cannot be undone."},
  buttons = {"OK", "Cancel"}
}
```

**Alert Implementation:**

- **Simple Form**: Single string parameter creates a basic alert with an OK button [src/app/script/app_object.cpp:201-207]()
- **Structured Form**: Table parameter allows customization of title, text lines, and buttons [src/app/script/app_object.cpp:209-256]()
- **Return Value**: Returns the index (1-based) of the button pressed [src/app/script/app_object.cpp:254]()
- **UI Requirement**: Alerts only work when `ctx->isUIAvailable()` is true [src/app/script/app_object.cpp:198-199]()

Sources: [src/app/script/app_object.cpp:195-258]()

### Status Bar Tips

The `app.tip()` function displays temporary messages in the status bar:

```lua
-- Show tip for 2 seconds (default)
app.tip("Processing complete")

-- Show tip for custom duration
app.tip("Custom message", 5.0)  -- 5 seconds

-- Structured form
app.tip{
  text = "Status update",
  duration = 3.0
}
```

The duration is clamped between 0.5 and 30 seconds and converted to milliseconds.

Sources: [src/app/script/app_object.cpp:501-537]()

### Screen Refresh

The `app.refresh()` function forces a screen update, useful after making changes that need immediate visual feedback:

```lua
app.refresh()  -- Update the display
```

This internally calls `app_refresh_screen()` which triggers a redraw of the UI.

Sources: [src/app/script/app_object.cpp:260-266]()

## Color Management

The `app` object provides access to the foreground and background colors and tiles used for drawing operations.

### Color Properties

| Property | Type | Get | Set | Description |
|----------|------|-----|-----|-------------|
| `fgColor` | `Color` | ✓ | ✓ | Foreground drawing color |
| `bgColor` | `Color` | ✓ | ✓ | Background drawing color |
| `fgTile` | `number` | ✓ | ✓ | Foreground tile index (tilemap mode) |
| `bgTile` | `number` | ✓ | ✓ | Background tile index (tilemap mode) |

These properties read from and write to `Preferences::instance().colorBar`, which maintains the application's global color state.

Sources: [src/app/script/app_object.cpp:656-702]()

## Application Metadata

The `app` object provides metadata about the application and its current state.

### Metadata Properties

| Property | Type | Description |
|----------|------|-------------|
| `version` | `Version` | Aseprite version (e.g., "1.2.34") with "-x64" suffix removed |
| `apiVersion` | `number` | Script API version number for compatibility checking |
| `isUIAvailable` | `boolean` | Whether GUI is available (false in CLI mode) |
| `uiScale` | `number` | Current UI scale factor (from `ui::guiscale()`) |

**Version Object:**

The `version` property returns a Version object with components:
- `major`, `minor`, `patch` numbers
- Comparison operators for version checking

Sources: [src/app/script/app_object.cpp:720-739]()

## Additional Objects

The `app` object provides access to several auxiliary objects:

| Property | Type | Purpose | Reference |
|----------|------|---------|-----------|
| `events` | `Events` | Application-level event system | [7.3](#7.3) |
| `theme` | `Theme` | Access to UI theme colors and dimensions | See theme API |
| `clipboard` | `Clipboard` | System clipboard access | See clipboard API |
| `editor` | `Editor` | Active editor widget | [3.1](#3.1) |
| `window` | `Window` | Main window reference | UI objects |
| `tool` | `Tool` | Active tool | Can be set to change tool |
| `brush` | `Brush` | Active brush | Can be set to change brush |
| `defaultPalette` | `Palette` | Application default palette | Can be set |

Sources: [src/app/script/app_object.cpp:539-850]()

## File Operations

The `app.open()` function loads a sprite from a file:

```lua
local sprite = app.open("path/to/file.aseprite")
```

This executes the `OpenFile` command internally, automatically handling file format detection and loading. The function requires file access permissions through the security system.

The `app.exit()` function closes the application:

```lua
app.exit()  -- Triggers application shutdown
```

This executes the `Exit` command if the UI is available.

Sources: [src/app/script/app_object.cpp:114-127]()

---

# Page: Scripting Examples and Patterns

# Scripting Examples and Patterns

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
- tests/scripts/math.lua
- tests/scripts/save_file_command.lua
- tests/scripts/sprite.lua

</details>



This page documents common patterns and practical examples for writing Aseprite Lua scripts. For details on the scripting engine architecture, see [Scripting Engine and Architecture](#7.1). For information about specific API classes and methods, see [Document Manipulation API](#7.2), [Dialog and UI API](#7.3), and [App Object and Commands](#7.4).

## Purpose and Scope

This page focuses on real-world scripting patterns extracted from the codebase and test suite. It demonstrates how different API components work together to accomplish common tasks, proper error handling, transaction management, and best practices for script organization.

---

## Transaction Pattern

All document modifications in Aseprite must occur within transactions to support undo/redo functionality. The transaction pattern wraps document changes in `app.transaction()` calls.

```mermaid
sequenceDiagram
    participant S as Script
    participant E as Engine
    participant T as Transaction/Tx
    participant D as Document
    participant U as Undo System

    S->>E: app.transaction(function)
    E->>T: Create ContextWriter + Tx
    T->>D: Lock document
    S->>D: Modify sprite/layer/cel
    D->>T: Record changes as Commands
    S->>E: Return from function
    E->>T: tx.commit()
    T->>U: Save undo state
    T->>D: Unlock document
    E->>S: Return results
```

**Transaction Pattern Structure**

The `app.transaction()` function accepts either one or two arguments:

| Pattern | Description | Example Use Case |
|---------|-------------|------------------|
| `app.transaction(function)` | Anonymous transaction | Simple modifications |
| `app.transaction(label, function)` | Named transaction | Custom undo label |

The function implementation creates a `ContextWriter` to lock the document and a `Tx` object to record changes. When the function completes successfully, `tx.commit()` is called automatically. If an error occurs, changes are rolled back.

**Sources:**
- [src/app/script/app_object.cpp:129-173]()
- [src/app/tx.h]()

---

## Sprite Creation and Modification Patterns

### Creating Sprites

The `Sprite` constructor supports multiple creation patterns:

```mermaid
graph TB
    subgraph "Sprite Creation Patterns"
        A["Sprite(width, height)"] -->|creates| S[New RGB Sprite]
        B["Sprite(width, height, colorMode)"] -->|creates| S2[Sprite with Mode]
        C["Sprite{width=w, height=h, colorMode=cm}"] -->|creates| S3[Sprite from Table]
        D["Sprite{fromFile='path'}"] -->|loads| S4[Sprite from File]
        E["Sprite(existingSprite)"] -->|duplicates| S5[Cloned Sprite]
    end
    
    S --> Doc[Document Added to Context]
    S2 --> Doc
    S3 --> Doc
    S4 --> Doc
    S5 --> Doc
```

**Sources:**
- [src/app/script/sprite_class.cpp:75-150]()
- [tests/scripts/sprite.lua:7-52]()

### Modifying Sprite Properties

Sprite modifications follow a transaction-based pattern:

| Operation | Transaction Required | Pattern |
|-----------|---------------------|---------|
| Resize canvas | No (uses Command) | `sprite:resize(width, height)` |
| Crop sprite | Yes (via DocApi) | `sprite:crop()` or `sprite:crop{x, y, width, height}` |
| Set palette | Yes (via Command) | `sprite:setPalette(palette)` |
| Add/remove layers | Yes (via Tx) | `sprite:newLayer()`, `sprite:deleteLayer(layer)` |
| Add/remove frames | Yes (via DocApi) | `sprite:newFrame()`, `sprite:deleteFrame(frame)` |

**Sources:**
- [src/app/script/sprite_class.cpp:160-453]()
- [tests/scripts/sprite.lua:98-124]()

---

## Dialog and Custom UI Pattern

### Dialog Construction Pattern

Dialogs are built using a fluent API pattern where each widget addition returns the dialog object:

```mermaid
graph LR
    D["Dialog()"] --> L["add label"]
    L --> B["add button"]
    B --> E["add entry"]
    E --> S["show()"]
    S --> R["read .data"]
    
    subgraph "Widget Types"
        WT1["label"]
        WT2["button/check/radio"]
        WT3["entry/number"]
        WT4["slider/combobox"]
        WT5["color/shades"]
        WT6["file/canvas"]
    end
```

**Dialog Lifecycle**

1. **Creation**: `Dialog` constructor creates `DialogWindow` and main grid
2. **Widget Addition**: Each widget is added to `dataWidgets` map by ID
3. **Display**: `show()` references dialog in registry (prevents GC)
4. **Interaction**: Callbacks fire as signals, executing Lua functions
5. **Data Retrieval**: `.data` table provides widget values
6. **Cleanup**: Close unreferences dialog from registry

**Sources:**
- [src/app/script/dialog_class.cpp:344-417]()
- [src/app/script/dialog_class.cpp:427-504]()

### Canvas Widget Pattern

Custom drawing widgets use the `Canvas` pattern with event handlers:

```mermaid
sequenceDiagram
    participant S as Script
    participant D as Dialog
    participant C as Canvas Widget
    participant GC as GraphicsContext
    participant UI as UI System

    S->>D: dialog:canvas{onpaint=fn}
    D->>C: Create Canvas widget
    S->>D: dialog:show()
    UI->>C: Resize event
    C->>C: Create surface
    C->>GC: Create GraphicsContext
    C->>S: Fire Paint signal
    S->>GC: Draw operations
    GC->>C: Render to surface
    UI->>C: Paint event
    C->>UI: Blit surface
```

The Canvas widget maintains an `os::Surface` for double-buffering and fires events for:
- `onpaint` - Redraw content
- `onkeydown/onkeyup` - Keyboard input
- `onmousedown/onmouseup/onmousemove` - Mouse input
- `ondoubleclick` - Double-click
- `onwheel` - Mouse wheel
- `ontouchmagnify` - Touch gestures

**Sources:**
- [src/app/script/dialog_class.cpp:1255-1361]()
- [src/app/script/canvas_widget.cpp:39-217]()

---

## Image Manipulation Pattern

### Image Access Patterns

Images can be accessed through multiple pathways:

```mermaid
graph TB
    subgraph "Image Access"
        Cel[Cel Object] -->|cel.image| CelImg[Cel Image]
        Sprite[Sprite Object] -->|sprite.cels| CelList[Cel Collection]
        CelList --> Cel
        Layer[Layer Object] -->|layer:cel(frame)| Cel
        Tileset[Tileset Object] -->|tileset:getTile(index)| TileImg[Tile Image]
        Image[Image Constructor] -->|new| StandaloneImg[Standalone Image]
    end
    
    CelImg --> Ops[Image Operations]
    TileImg --> Ops
    StandaloneImg --> Ops
    
    subgraph "Image Operations"
        Ops --> Draw[drawPixel/drawImage]
        Ops --> Read[getPixel/pixels iterator]
        Ops --> Modify[clear/resize]
        Ops --> Save[saveAs]
    end
```

### Pixel Iteration Pattern

The pixel iterator provides efficient access to image data:

| Pattern | Use Case | Performance |
|---------|----------|-------------|
| `for pixel in image:pixels() do` | Sequential access | Optimal |
| `image:getPixel(x, y)` | Random access | Per-pixel overhead |
| `image:drawPixel(x, y, color)` | Single pixel write | Direct write |
| `image:drawImage(source, pos)` | Bulk copy with blending | Optimized blending |

**Sources:**
- [src/app/script/image_class.cpp:387-420]()
- [tests/scripts/save_file_command.lua:6-39]()

### Transaction Handling for Images

Images linked to cels require transactions for modifications:

```mermaid
flowchart TD
    Start[Modify Image] --> Check{Image has<br/>cel association?}
    Check -->|Yes| GetCel[Get cel from ImageObj]
    GetCel --> CreateTx[Create Tx with sprite]
    CreateTx --> RecordCmd[Create cmd::CopyRect/<br/>cmd::ClearRect]
    RecordCmd --> ExecuteCmd[Execute command]
    ExecuteCmd --> Commit[tx.commit]
    
    Check -->|No| DirectModify[Direct image<br/>modification]
    DirectModify --> Done[Complete]
    Commit --> Done
```

**Sources:**
- [src/app/script/image_class.cpp:227-260]()
- [src/app/script/image_class.cpp:286-353]()

---

## Tool Usage Pattern

The `app.useTool()` function programmatically executes tool operations with a table of parameters:

### Tool Parameter Structure

```mermaid
graph TB
    subgraph "Tool Configuration"
        Params["app.useTool{...}"]
        
        Params --> Tool["tool = Tool object"]
        Params --> Ink["ink = InkType"]
        Params --> Color["color = Color"]
        Params --> Brush["brush = Brush"]
        Params --> Points["points = {Point array}"]
        
        Params --> Optional["Optional Parameters"]
        Optional --> Layer["layer = Layer"]
        Optional --> Frame["frame = frame_t"]
        Optional --> Cel["cel = Cel"]
        Optional --> Button["button = MouseButton"]
        Optional --> Opacity["opacity = 0-255"]
        Optional --> Tolerance["tolerance = 0-255"]
    end
    
    subgraph "Tool Execution"
        Tool --> CreateLoop["create_tool_loop_for_script"]
        CreateLoop --> ToolLoop["ToolLoop object"]
        ToolLoop --> Manager["ToolLoopManager"]
        Manager --> Apply["Apply strokes to image"]
    end
```

### Tool Loop Execution Flow

The tool usage follows the standard tool loop pattern:

1. **Parameter Validation**: Extract and validate tool parameters from Lua table
2. **Site Determination**: Resolve target layer/frame/cel from parameters or active site
3. **Tool Loop Creation**: Create `ToolLoop` with `ToolLoopParams`
4. **Point Processing**: Iterate through points array, creating `Pointer` objects
5. **Tool Application**: Use `ToolLoopManager` to execute tool strokes
6. **Transaction**: Changes are automatically wrapped in transaction

**Sources:**
- [src/app/script/app_object.cpp:268-498]()
- [src/app/ui/editor/tool_loop_impl.h]()

---

## Iteration Patterns

### Document Structure Iteration

Common patterns for traversing document hierarchy:

| Collection | Access Pattern | Return Type |
|------------|----------------|-------------|
| Layers | `for i,layer in ipairs(sprite.layers)` | Top-level layers |
| All Layers | `for i,layer in ipairs(sprite.allLayers)` | Flattened hierarchy |
| Frames | `for i,frame in ipairs(sprite.frames)` | Frame objects |
| Cels | `for i,cel in ipairs(layer.cels)` | Layer's cels |
| All Cels | `for i,cel in ipairs(sprite.cels)` | All sprite cels |
| Tags | `for i,tag in ipairs(sprite.tags)` | Animation tags |
| Slices | `for i,slice in ipairs(sprite.slices)` | Slice objects |
| Palette Colors | `for i=0,#palette-1 do color=palette:getColor(i)` | Color entries |

### Cel Iteration with Site Context

```mermaid
sequenceDiagram
    participant S as Script
    participant Spr as Sprite
    participant L as Layer
    participant C as Cel
    participant F as Frame

    S->>Spr: for layer in sprite.layers
    Spr->>L: Return layer
    S->>L: for frame in sprite.frames
    L->>C: layer:cel(frame.frameNumber)
    C->>S: Return cel or nil
    S->>C: if cel then process
```

**Sources:**
- [src/app/script/sprite_class.cpp:828-875]()
- [src/app/script/layer_class.cpp:262-266]()

---

## Property Access and UserData Pattern

Objects that support custom properties use the UserData pattern:

### Supported UserData Objects

| Object Type | Properties | Color | Text/Data |
|-------------|-----------|-------|-----------|
| Sprite | ✓ | ✓ | ✓ |
| Layer | ✓ | ✓ | ✓ |
| Cel | ✓ | ✓ | ✓ |
| Tag | ✓ | ✓ | ✓ |
| Slice | ✓ | ✓ | ✓ |
| Tile | ✓ | - | - |

### Property Storage Pattern

```mermaid
graph LR
    subgraph "UserData Access"
        Obj[Document Object] --> UD[WithUserData]
        UD --> Props[.properties table]
        UD --> Color[.color property]
        UD --> Text[.data property]
    end
    
    subgraph "Extension-Specific Properties"
        Props --> ExtID[Extension ID as key]
        ExtID --> Values[Property key-value pairs]
    end
    
    subgraph "Property Operations"
        Values --> Get["obj.properties(extID)"]
        Values --> Set["obj.properties(extID) = table"]
        Get --> PropTable[Returns property table]
        Set --> Update[Updates properties]
    end
```

Properties are stored per-extension to avoid naming conflicts between scripts.

**Sources:**
- [src/app/script/userdata.h]()
- [src/app/script/cel_class.cpp:179-181]()
- [src/app/script/layer_class.cpp:428-430]()

---

## Error Handling Patterns

### Protected Calls and Error Propagation

Aseprite's scripting engine uses Lua's error handling mechanism:

```mermaid
flowchart TD
    Start[Script Execution] --> PCalls{lua_pcall result?}
    PCalls -->|LUA_OK| Success[Return results]
    PCalls -->|Error| GetError[lua_tostring error]
    GetError --> CheckEx{C++ exception<br/>caught?}
    CheckEx -->|Yes| HandleEx[Engine::handleException]
    CheckEx -->|No| HandleLua[Engine::onConsoleError]
    HandleEx --> LogEx[Log to console]
    HandleLua --> LogLua[Print error message]
    LogEx --> Cleanup[Pop stack]
    LogLua --> Cleanup
    Cleanup --> Exit[Return error code]
```

### Common Error Scenarios

| Error Type | Detection | Handling |
|------------|-----------|----------|
| Invalid document reference | `check_docobj()` | luaL_error with message |
| Missing required parameter | `lua_isnone()` | Return default or error |
| Type mismatch | `lua_is*()` checks | Type conversion or error |
| File access denied | `ask_access()` | luaL_error with permission message |
| Transaction conflict | try-catch LockedDocException | Error message, no undo |
| Runtime exception | C++ exception | handleException logs to console |

**Sources:**
- [src/app/script/engine.cpp:557-585]()
- [src/app/script/docobj.h]()
- [src/app/script/security.h]()

---

## File I/O Patterns

### Loading and Saving Sprites

```mermaid
graph TB
    subgraph "Load Patterns"
        LoadFile["app.open(filename)"] --> OpenCmd[OpenFile Command]
        LoadFromFile["Sprite{fromFile=path}"] --> OpenCmd
        LoadImage["Image{fromFile=path}"] --> LoadAsImage[Load as single image]
        OpenCmd --> Doc[Return Doc/Sprite]
        LoadAsImage --> Render[Render to Image]
    end
    
    subgraph "Save Patterns"
        SaveAs["sprite:saveAs(filename)"] --> SaveCmd[SaveFileCopyAs Command]
        SaveCopy["sprite:saveCopyAs(filename)"] --> SaveCmd
        ImgSave["image:saveAs{filename=f}"] --> CreateTmp[Create temp sprite]
        SaveCmd --> UpdateDoc[Update filename + mark saved]
        CreateTmp --> SaveDoc[save_document]
    end
    
    subgraph "Security Check"
        OpenCmd --> Check1[ask_access READ]
        SaveCmd --> Check2[ask_access WRITE]
        ImgSave --> Check2
        Check1 --> Verify{Permission?}
        Check2 --> Verify
        Verify -->|Denied| Error[luaL_error]
        Verify -->|Granted| Proceed[Continue]
    end
```

### File Format Handling

The file I/O system automatically selects the appropriate `FileFormat` implementation based on file extension. Special considerations:

- **GIF/BMP**: Loaded as indexed, may require color mode conversion
- **TGA**: Does not support alpha channel in grayscale mode
- **FLI**: Only supports indexed color mode
- **WebP**: Only supports RGB color mode

**Sources:**
- [src/app/script/app_object.cpp:59-110]()
- [src/app/script/sprite_class.cpp:211-257]()
- [src/app/script/image_class.cpp:439-515]()
- [tests/scripts/save_file_command.lua:6-39]()

---

## Layer and Cel Management Patterns

### Layer Creation Hierarchy

```mermaid
graph TB
    subgraph "Layer Creation"
        NewLayer["sprite:newLayer()"] --> AddLayer[cmd::AddLayer]
        NewGroup["sprite:newGroup()"] --> AddLayer
        AddLayer --> LayerImage[LayerImage Object]
        AddLayer --> LayerGroup[LayerGroup Object]
    end
    
    subgraph "Layer Properties"
        LayerImage --> SetName[Set name via cmd::SetLayerName]
        LayerImage --> SetOpacity[Set opacity via cmd::SetLayerOpacity]
        LayerImage --> SetBlend[Set blend via cmd::SetLayerBlendMode]
        LayerImage --> SetFlags[Set flags via cmd::SetLayerFlags]
    end
    
    subgraph "Layer Deletion"
        DelLayer["sprite:deleteLayer(layer)"] --> RemoveLayer[cmd::RemoveLayer]
        RemoveLayer --> CleanupCels[Remove all cels]
    end
    
    subgraph "Cel Operations"
        NewCel["sprite:newCel(layer, frame)"] --> CheckBg{Background<br/>layer?}
        CheckBg -->|Yes| ClearExisting[cmd::ClearCel]
        CheckBg -->|No| CreateCel[Create new Cel]
        CreateCel --> AddCel[DocApi::addCel]
        ClearExisting --> CopyImage[cmd::CopyRegion]
    end
```

### Layer Flag Management

Layer flags can be modified with or without undo tracking:

- **With Transaction**: Uses `cmd::SetLayerFlags` when inside transaction
- **Without Transaction**: Direct flag modification (no undo)

Common flags: `Visible`, `Editable`, `Continuous`, `Collapsed`

**Sources:**
- [src/app/script/sprite_class.cpp:344-396]()
- [src/app/script/sprite_class.cpp:455-507]()
- [src/app/script/layer_class.cpp:359-422]()

---

## Frame and Animation Patterns

### Frame Management

```mermaid
sequenceDiagram
    participant S as Script
    participant Spr as Sprite
    participant API as DocApi
    participant Undo as Undo System

    S->>Spr: newFrame(frameNumber)
    Spr->>API: addFrame(sprite, frame)
    API->>API: Copy previous frame's cels
    API->>Undo: Record commands
    S->>Spr: newEmptyFrame(frameNumber)
    Spr->>API: addEmptyFrame(sprite, frame)
    API->>Undo: Record commands
    S->>Spr: deleteFrame(frameNumber)
    Spr->>API: removeFrame(sprite, frame)
    API->>Undo: Record commands
```

### Tag (Animation) Management

Tags define animation ranges within the sprite:

| Property | Type | Description |
|----------|------|-------------|
| `fromFrame` | Frame | Start frame of tag |
| `toFrame` | Frame | End frame of tag |
| `name` | string | Tag name |
| `aniDir` | AniDir | Animation direction (FORWARD/REVERSE/PING_PONG) |
| `repeats` | integer | Number of times to repeat |
| `color` | Color | Tag color in timeline |

**Sources:**
- [src/app/script/sprite_class.cpp:398-453]()
- [src/app/script/tag_class.cpp:29-157]()

---

## Advanced Patterns

### Multi-Document Scripts

Scripts can work with multiple documents simultaneously:

```mermaid
graph LR
    subgraph "Document Management"
        Active[app.activeSprite] --> SpriteA[Sprite A]
        Sprites[app.sprites] --> SpriteList[Array of all sprites]
        SpriteList --> SpriteA
        SpriteList --> SpriteB[Sprite B]
        SpriteList --> SpriteC[Sprite C]
    end
    
    subgraph "Context Switching"
        SetActive["app.activeSprite = sprite"] --> UpdateCtx[Update Context]
        UpdateCtx --> RefreshUI[Refresh UI state]
    end
    
    subgraph "Transaction Isolation"
        Tx1[Transaction on Sprite A] -.independent.-> Tx2[Transaction on Sprite B]
    end
```

Each sprite maintains its own transaction history and can be modified independently.

**Sources:**
- [src/app/script/app_object.cpp:782-788]()
- [tests/scripts/sprite.lua:98-119]()

### Site-Based Operations

The `Site` object encapsulates document context (sprite, layer, frame, cel):

```lua
-- Access current site
local site = app.site

-- Site provides active document context
local sprite = site.sprite
local layer = site.layer
local frame = site.frame
local cel = site.cel

-- Modify active site
app.layer = targetLayer
app.frame = targetFrame
```

Site context is used by tools and commands to determine their operating context.

**Sources:**
- [src/app/script/site_class.cpp:28-133]()
- [src/app/script/app_object.cpp:791-826]()

### Palette Management

```mermaid
graph TB
    subgraph "Palette Creation"
        New["Palette(ncolors)"] --> NewPal[Create empty palette]
        FromFile["Palette{fromFile=path}"] --> LoadPal[Load from file]
        FromRes["Palette{fromResource=id}"] --> LoadRes[Load from resources]
        Clone["Palette(existingPalette)"] --> ClonePal[Copy palette]
    end
    
    subgraph "Palette Modification"
        Resize["palette:resize(n)"] --> ResizeCmd[Update size]
        SetColor["palette:setColor(i, color)"] --> SetEntry[Update entry]
    end
    
    subgraph "Sprite Integration"
        SetPalette["sprite:setPalette(palette)"] --> Tx[Create transaction]
        Tx --> CmdSet[cmd::SetPalette]
        CmdSet --> UpdateFrame[Apply to frame 0]
    end
```

Palettes can exist independently or be attached to sprites. Sprite palette modifications require transactions.

**Sources:**
- [src/app/script/palette_class.cpp:64-127]()
- [src/app/script/sprite_class.cpp:294-306]()

---

## Best Practices Summary

| Practice | Rationale | Example |
|----------|-----------|---------|
| Use transactions for all document modifications | Ensures undo/redo works correctly | `app.transaction(function() ... end)` |
| Name transactions for clarity | Provides meaningful undo labels | `app.transaction("Custom Operation", fn)` |
| Check for nil before accessing objects | Prevents errors with missing cels/layers | `if cel then ... end` |
| Use `ipairs` for ordered collections | Maintains correct iteration order | `for i,layer in ipairs(sprite.layers)` |
| Access pixels via iterator when possible | More efficient than getPixel | `for pixel in image:pixels() do` |
| Close created sprites when done | Prevents memory leaks | `sprite:close()` |
| Use `app.refresh()` after batch operations | Updates UI to show changes | After loop of modifications |
| Store extension-specific properties separately | Avoids naming conflicts | `obj.properties(extensionId)` |

**Sources:**
- [src/app/script/app_object.cpp:129-173]()
- [tests/scripts/sprite.lua]()
- [tests/scripts/save_file_command.lua]()

---

# Page: Preferences and Configuration

# Preferences and Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- third_party/CMakeLists.txt

</details>



Aseprite's preferences system manages application settings, tool configurations, and document-specific options. The system is defined declaratively in XML, generates type-safe C++ code, and persists to INI files. Users modify preferences through the Options dialog or programmatically via the `app::Preferences` singleton.

## System Architecture

The preferences system consists of a declarative schema, generated C++ types, runtime storage, and a UI for user interaction.

**Preferences System Components**

```mermaid
graph TB
    subgraph "Schema Definition"
        PrefXML["data/pref.xml<br/>Declarative Schema"]
    end
    
    subgraph "Code Generation"
        GenTool["gen executable<br/>Code Generator"]
        PrefH["pref.xml.h<br/>Generated Types"]
        PrefCpp["pref.xml.cpp<br/>Serialization"]
    end
    
    subgraph "Runtime Components"
        Preferences["app::Preferences<br/>Singleton"]
        GlobalPrefs["Global Settings<br/>(section general, editor, etc.)"]
        DocPrefs["app::DocumentPreferences<br/>Per-Document Settings"]
        ToolPrefs["Tool Settings<br/>(section tool.*)"]
    end
    
    subgraph "Persistence"
        IniFile["aseprite.ini<br/>INI Storage"]
        IniModule["app::ini_file<br/>Read/Write"]
    end
    
    subgraph "User Interface"
        OptionsDialog["app::gen::Options<br/>Preferences Dialog"]
        PrefWidget["app::PrefWidget<br/>Binding Helper"]
    end
    
    PrefXML -->|input| GenTool
    GenTool -->|generates| PrefH
    GenTool -->|generates| PrefCpp
    
    PrefH --> Preferences
    PrefCpp --> Preferences
    
    Preferences --> GlobalPrefs
    Preferences --> DocPrefs
    Preferences --> ToolPrefs
    
    Preferences <-->|reads/writes| IniModule
    IniModule <--> IniFile
    
    OptionsDialog -->|displays/edits| Preferences
    PrefWidget -->|binds UI to| Preferences
```

Sources: [data/pref.xml:1-6](), [src/app/CMakeLists.txt:22-43](), [src/app/pref/preferences.cpp:1-50](), [data/widgets/options.xml:1-6]()

The `gen` tool processes `data/pref.xml` at build time to produce type-safe C++ classes. The runtime `app::Preferences` singleton provides access to all settings, which are persisted to `aseprite.ini` via the `app::ini_file` module.

## Preference Categories

Aseprite organizes preferences into three hierarchical levels, each serving different scopes of configuration.

**Preference Hierarchy**

```mermaid
graph TD
    Prefs["app::Preferences"]
    
    subgraph "Global Preferences"
        General["section general<br/>language, scaling, UI"]
        Editor["section editor<br/>zoom, scrolling, input"]
        Theme["section theme<br/>selected, font, mini_font"]
        ColorBar["section color_bar<br/>fg_color, bg_color, selector"]
        Experimental["section experimental<br/>feature flags"]
    end
    
    subgraph "Document Preferences"
        DocBg["Background settings<br/>per document or global"]
        DocGrid["Grid settings<br/>per document or global"]
        DocShow["Show flags<br/>(grid, slices, edges)"]
        DocOnion["Onion skin<br/>settings"]
    end
    
    subgraph "Tool Preferences"
        ToolSections["section tool.*<br/>per-tool settings"]
        SharedTool["section shared<br/>share_dynamics, share_ink"]
        BrushPrefs["section brush<br/>pattern"]
        EyedropperPrefs["section eyedropper<br/>channel, sample"]
    end
    
    Prefs --> General
    Prefs --> Editor
    Prefs --> Theme
    Prefs --> ColorBar
    Prefs --> Experimental
    
    Prefs -->|document(Doc*)| DocBg
    Prefs -->|document(Doc*)| DocGrid
    Prefs -->|document(Doc*)| DocShow
    Prefs -->|document(Doc*)| DocOnion
    
    Prefs --> ToolSections
    Prefs --> SharedTool
    Prefs --> BrushPrefs
    Prefs --> EyedropperPrefs
```

Sources: [data/pref.xml:151-177](), [data/pref.xml:473-510](), [src/app/commands/cmd_options.cpp:270-275]()

1. **Global Preferences**: Application-wide settings (screen scale, language, GPU acceleration). Accessed via `Preferences::instance().general`, `.editor`, etc.

2. **Document Preferences**: Settings that can differ per document (background, grid, onion skin). Accessed via `Preferences::instance().document(doc)`. When `doc` is `nullptr`, returns global defaults.

3. **Tool Preferences**: Settings for individual tools (brush size, ink type, opacity). Organized under `tool.*` sections in the schema.

Each preference is defined in [data/pref.xml:1-510]() with a type, ID, and default value.

## Storage and Persistence

Preferences persist to `aseprite.ini` files using a simple INI format. The storage location varies based on the application mode.

**Configuration File Location**

```mermaid
flowchart TD
    AppInit["app::App::initialize()"]
    
    CheckPortable["Check for aseprite.ini<br/>in app directory"]
    
    PortableMode["Portable Mode<br/>Use app directory"]
    StandardMode["Standard Mode<br/>Use user config directory"]
    
    LoadIni["app::load_gui_config()<br/>Reads aseprite.ini"]
    
    PrefsSingleton["app::Preferences::instance()<br/>Populated from INI"]
    
    Runtime["Application Runtime<br/>Preferences accessed via singleton"]
    
    SaveCheck{{"GUI Mode?"}}
    SaveIni["app::save_gui_config()<br/>Writes aseprite.ini"]
    SkipSave["Skip save<br/>(batch mode)"]
    
    AppInit --> CheckPortable
    CheckPortable -->|"aseprite.ini exists"| PortableMode
    CheckPortable -->|"not found"| StandardMode
    
    PortableMode --> LoadIni
    StandardMode --> LoadIni
    
    LoadIni --> PrefsSingleton
    PrefsSingleton --> Runtime
    
    Runtime --> SaveCheck
    SaveCheck -->|"Yes"| SaveIni
    SaveCheck -->|"No"| SkipSave
```

Sources: [src/app/app.cpp:682-690](), [src/app/modules/gui.cpp:280-354](), [src/app/app.cpp:647-654]()

- **Portable Mode**: If `aseprite.ini` exists in the application directory, all configuration is stored there. Useful for USB drives or shared installations.

- **Standard Mode**: Configuration stored in platform-specific user directories (`~/.config/aseprite` on Linux, `%APPDATA%\Aseprite` on Windows, etc.).

- **Batch Mode Behavior**: When running in batch/command-line mode, preferences are loaded but modifications are not saved, ensuring reproducible script behavior.

The INI file uses section names matching the XML schema (e.g., `[general]`, `[editor]`, `[tool.pencil]`).

## Programmatic Access

Application code accesses preferences through the `app::Preferences` singleton, which provides type-safe access to all settings.

**Preference Access Patterns**

```mermaid
graph TB
    subgraph "Code Usage"
        UserCode["Application Code"]
        GetInstance["Preferences::instance()"]
        GlobalAccess["Access Global Settings<br/>.general.screenScale()<br/>.editor.zoomWithWheel()"]
        DocAccess["Access Document Settings<br/>.document(doc).bg.type()"]
        ToolAccess["Access Tool Settings<br/>.tool(tool).brush.size()"]
    end
    
    subgraph "Preferences Singleton"
        PrefInstance["app::Preferences"]
        GlobalSections["Global Sections"]
        DocPrefs["DocumentPreferences Map<br/>per-document overrides"]
        ToolMap["Tool Settings Map"]
    end
    
    UserCode --> GetInstance
    GetInstance --> PrefInstance
    
    PrefInstance --> GlobalAccess
    PrefInstance --> DocAccess
    PrefInstance --> ToolAccess
    
    GlobalAccess --> GlobalSections
    DocAccess --> DocPrefs
    ToolAccess --> ToolMap
```

Sources: [src/app/pref/preferences.cpp:50-100](), [src/app/commands/cmd_show.cpp:24-28]()

**Example: Accessing Global Preferences**

```cpp
// Get the singleton instance
Preferences& pref = Preferences::instance();

// Access global settings
int screenScale = pref.general.screenScale();
std::string language = pref.general.language();
bool gpuAccel = pref.general.gpuAcceleration();
```

**Example: Accessing Document Preferences**

```cpp
// Get preferences for the active document
Doc* activeDoc = context->activeDocument();
DocumentPreferences& docPref = pref.document(activeDoc);

// Check document-specific settings
bool showGrid = docPref.show.grid();
app::Color bgColor = docPref.bg.color1();

// Pass nullptr to get global defaults
DocumentPreferences& globalDefaults = pref.document(nullptr);
```

**Example: Modifying Preferences**

```cpp
// Toggle a setting
DocumentPreferences& docPref = pref.document(doc);
docPref.show.grid(!docPref.show.grid());

// The change is immediate and will be persisted on app exit (GUI mode)
```

Sources: [src/app/commands/cmd_show.cpp:70-84](), [src/app/commands/cmd_options.cpp:270-275]()

## Preferences Dialog

The Options dialog (`app::gen::Options`) provides a UI for editing preferences. It's invoked by the `OptionsCommand` and organized into sections via a sidebar listbox.

**Options Dialog Structure**

```mermaid
graph TB
    OptionsCmd["OptionsCommand<br/>Cmd+K / Preferences menu"]
    
    OptionsWin["app::gen::Options<br/>Main dialog window"]
    
    Sidebar["section_listbox<br/>Section navigation"]
    ContentPanel["panel<br/>Dynamic content area"]
    
    SectionGeneral["section_general<br/>vbox container"]
    SectionFiles["section_files<br/>vbox container"]
    SectionEditor["section_editor<br/>vbox container"]
    SectionTheme["section_theme<br/>vbox container"]
    SectionOther["Other sections...<br/>(bg, grid, undo, etc.)"]
    
    PrefWidgets["app::PrefWidget<br/>Binds UI controls to preferences"]
    
    OptionsCmd -->|shows| OptionsWin
    OptionsWin --> Sidebar
    OptionsWin --> ContentPanel
    
    Sidebar -->|selects| SectionGeneral
    Sidebar -->|selects| SectionFiles
    Sidebar -->|selects| SectionEditor
    Sidebar -->|selects| SectionTheme
    Sidebar -->|selects| SectionOther
    
    ContentPanel --> SectionGeneral
    ContentPanel --> SectionFiles
    ContentPanel --> SectionEditor
    ContentPanel --> SectionTheme
    ContentPanel --> SectionOther
    
    SectionGeneral --> PrefWidgets
    SectionFiles --> PrefWidgets
    SectionEditor --> PrefWidgets
```

Sources: [data/widgets/options.xml:6-33](), [src/app/commands/cmd_options.cpp:111-279](), [src/app/ui/pref_widget.cpp:1-50]()

The sidebar lists all preference sections. Selecting a section displays its corresponding container in the content panel. The `app::PrefWidget` helper class binds UI controls (checkboxes, sliders, comboboxes) to preference values, automatically syncing changes.

**Major Preference Sections**

| Section | Contents | Key Settings |
|---------|----------|--------------|
| General | UI fundamentals | Screen scale, language, GPU acceleration |
| Files | File handling | Default extensions, data recovery, recent files |
| Color | Color management | Color profiles, working RGB space |
| Editor | Editing behavior | Zoom settings, scrolling, right-click mode |
| Selection | Selection tools | Transform behavior, rotation algorithm |
| Timeline | Timeline UI | Selection behavior, drag-and-drop |
| Cursors | Cursor appearance | Native cursor, brush preview |
| Background | Canvas background | Checkerboard pattern, colors |
| Grid | Grid settings | Size, visibility, snap behavior |
| Theme | Visual appearance | Theme selection, fonts, variants |
| Extensions | Extension management | Enable/disable, install/uninstall |
| Experimental | Feature flags | Multiple windows, new rendering |

Sources: [data/widgets/options.xml:10-29](), [data/pref.xml:151-262]()

## Preference Types and Schema

The XML schema in `data/pref.xml` defines custom types and preference options using a structured format.

**Type Definitions**

```mermaid
graph LR
    subgraph "Type System"
        TypesSection["types section<br/>in pref.xml"]
        EnumTypes["enum types<br/>(e.g., RightClickMode)"]
        BuiltinTypes["Built-in types<br/>(bool, int, string, Color)"]
        CustomTypes["Custom types<br/>(e.g., app::Color, tools::InkType)"]
    end
    
    subgraph "Generated Code"
        GenEnum["Generated enum classes<br/>app::gen::RightClickMode"]
        GenGetter["Getter methods<br/>.rightClickMode()"]
        GenSetter["Setter methods<br/>.rightClickMode(value)"]
    end
    
    TypesSection --> EnumTypes
    TypesSection --> BuiltinTypes
    TypesSection --> CustomTypes
    
    EnumTypes -->|generates| GenEnum
    BuiltinTypes -->|generates| GenGetter
    CustomTypes -->|generates| GenGetter
    
    GenEnum --> GenGetter
    GenGetter --> GenSetter
```

Sources: [data/pref.xml:8-149](), [src/app/CMakeLists.txt:22-43]()

**Example Type Definition**

```xml
<enum id="RightClickMode">
  <value id="PAINT_BGCOLOR" value="0" />
  <value id="PICK_FGCOLOR" value="1" />
  <value id="ERASE" value="2" />
  <value id="SCROLL" value="3" />
  ...
</enum>
```

This generates `app::gen::RightClickMode` enum and corresponding preference accessors.

**Common Preference Types**

| XML Type | C++ Type | Example Usage |
|----------|----------|---------------|
| `bool` | `bool` | `gpu_acceleration` |
| `int` | `int` | `screen_scale`, `recent_items` |
| `double` | `double` | `data_recovery_period` |
| `std::string` | `std::string` | `language`, `theme.selected` |
| `app::Color` | `app::Color` | `cursor_color`, `bg_color` |
| Custom enum | Generated enum | `RightClickMode`, `BrushPreview` |

Sources: [data/pref.xml:8-149](), [data/pref.xml:151-262]()

## Child Pages

This section provides an overview of preferences and configuration. For detailed information on specific aspects:

- **8.1 Preferences System**: Deep dive into `data/pref.xml` schema, code generation by the `gen` tool, preference type definitions, and INI file serialization.

- **8.2 Tool and Editor Preferences**: Tool-specific settings (brush size, ink, opacity), per-tool persistence, `ContextBar` synchronization, and how preferences affect tool behavior.

- **8.3 UI and Workspace Configuration**: Keyboard shortcuts defined in `data/gui.xml`, window layout persistence, theme selection and customization, and UI-specific settings.

Sources: [data/pref.xml:1-510](), [data/gui.xml:1-1000](), [data/widgets/options.xml:1-1200]()

## Configuration Files

The actual preferences are stored in `.ini` files. When operating in portable mode (detected by the presence of `aseprite.ini` in the application directory), all configuration is stored with the application, making it easy to transfer settings between computers.

Sources: [src/app/app.cpp:682-690](), [src/app/modules/gui.cpp:280-354]()

## Reset Preferences

Users can reset various categories of preferences to their default values:

- Default values
- Recent files
- Window layout
- Tools and brushes

After resetting, the application may need to be restarted for some changes to take effect.

Sources: [data/widgets/options.xml:1064-1089](), [src/app/commands/cmd_options.cpp:506-524]()

## Command-Line Access

Some preferences and configuration options can be accessed or overridden through command-line parameters when launching Aseprite, particularly useful for automation and scripting scenarios.

Sources: [src/app/app.cpp:250-276]()

## Special Considerations

### Preferences and Batch Mode

When Aseprite runs in batch mode (non-GUI), preferences modifications are not saved. This ensures that scripts and automation have consistent behavior without permanently changing user preferences.

```
// Save preferences only if we are running in GUI mode. When we
// run in batch mode we might want to reset some preferences so
// the scripts have a reproducible behavior. Those reset
// preferences must not be saved.
```

Sources: [src/app/app.cpp:647-654]()

### Telemetry and Crash Reporting

Aseprite includes optional crash reporting capabilities that users can enable or disable:

```
<check id="share_crashdb"
       text="@home_view.share_crashdb"
       tooltip="@home_view.share_crashdb_tooltip" />
```

Sources: [data/widgets/options.xml:89-91](), [src/app/sentry_wrapper.cpp:47-51]()

### Experimental Features

Aseprite includes an experimental section for features that are still in development:

- Multiple windows
- New rendering engine
- Shaders for color selectors
- Native clipboard/file dialog usage

Sources: [data/pref.xml:246-259](), [data/widgets/options.xml:1090-1136]()

## Extension Preferences

Extensions can define their own preferences, which are then integrated into the preferences system. These are loaded and managed alongside built-in preferences.

Sources: [src/app/commands/cmd_options.cpp:482-486](), [src/app/commands/cmd_options.cpp:532-537]()

---

# Page: Preferences System

# Preferences System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- third_party/CMakeLists.txt

</details>



## Purpose and Scope

The Preferences System manages application settings and user preferences in Aseprite. This document covers:

- Declarative preference definitions in XML format
- Code generation that converts XML to type-safe C++ classes
- Runtime preference access and modification
- INI file persistence
- Integration with the preferences UI dialog

For information about keyboard shortcuts and menu configuration, see [Configuration System](#1.3). For details about the preferences UI dialog implementation, see [UI and Workspace Configuration](#8.3).

## System Architecture

```mermaid
graph TB
    subgraph "Definition Layer"
        PrefXML["data/pref.xml<br/>Declarative Preferences"]
        TypeDef["Type Definitions<br/>(enums, defaults)"]
        GlobalSec["Global Sections<br/>(general, editor, etc)"]
        DocSec["Document Sections<br/>(bg, grid, show, etc)"]
        
        PrefXML --> TypeDef
        PrefXML --> GlobalSec
        PrefXML --> DocSec
    end
    
    subgraph "Build Time"
        GenTool["gen executable<br/>Code Generator"]
        CMakeBuild["CMakeLists.txt<br/>Build System"]
        
        CMakeBuild -->|invokes| GenTool
    end
    
    subgraph "Generated Code"
        PrefHeader["pref.xml.h<br/>C++ Type Declarations"]
        PrefImpl["pref.xml.cpp<br/>Serialization Logic"]
        
        GenTool -->|generates| PrefHeader
        GenTool -->|generates| PrefImpl
    end
    
    subgraph "Runtime Layer"
        PrefSingleton["Preferences<br/>singleton instance"]
        GlobalPref["GlobalPreferences<br/>app-wide settings"]
        DocPref["DocumentPreferences<br/>per-document settings"]
        
        PrefSingleton --> GlobalPref
        PrefSingleton --> DocPref
    end
    
    subgraph "Storage"
        IniFile["aseprite.ini<br/>User Config File"]
        
        PrefSingleton <-->|load/save| IniFile
    end
    
    subgraph "UI Layer"
        OptionsCmd["OptionsCommand<br/>Preferences Dialog"]
        PrefWidget["PrefWidget<br/>Binding Helper"]
        
        OptionsCmd --> PrefWidget
        PrefWidget -->|reads/writes| PrefSingleton
    end
    
    PrefXML -->|input to| GenTool
    PrefHeader -.compiles into.-> PrefSingleton
    PrefImpl -.compiles into.-> PrefSingleton
    
    style PrefXML fill:#f9f9f9
    style GenTool fill:#e8f4f8
    style PrefSingleton fill:#fff4e6
```

**Purpose**: This diagram shows how preferences flow from XML definition through code generation to runtime usage and persistence.

**Sources**: [src/app/CMakeLists.txt:22-43](), [data/pref.xml:1-150]()

## Preference Definition File

Preferences are defined declaratively in [data/pref.xml](). This XML file serves as the single source of truth for all application settings.

### XML Structure

The `pref.xml` file has three main sections:

| Section | Purpose | Scope |
|---------|---------|-------|
| `<types>` | Define enumeration types used by preferences | Build-time only |
| `<global>` | Application-wide preferences | Single instance |
| `<document>` | Per-document preferences | One instance per document |

### Type Definitions

Enum types are defined in the `<types>` section:

```xml
<types>
  <enum id="BrushPreview">
    <value id="NONE" value="0" />
    <value id="EDGES" value="1" />
    <value id="FULL" value="2" />
    <value id="FULLALL" value="3" />
    <value id="FULLNEDGES" value="4" />
  </enum>
  <enum id="RightClickMode">
    <value id="DEFAULT" value="0" />
    <value id="PAINT_BGCOLOR" value="0" />
    <value id="PICK_FGCOLOR" value="1" />
    <value id="ERASE" value="2" />
    <value id="SCROLL" value="3" />
  </enum>
</types>
```

These become C++ enums in the `app::gen` namespace.

**Sources**: [data/pref.xml:7-149]()

### Option Declarations

Individual preferences are declared as `<option>` elements:

```xml
<section id="general">
  <option id="language" type="std::string" default="&quot;en&quot;" />
  <option id="screen_scale" type="int" default="0" />
  <option id="ui_scale" type="int" default="1" />
  <option id="gpu_acceleration" type="bool" default="false" />
  <option id="show_home" type="bool" default="true" />
</section>
```

Each option specifies:
- `id`: Identifier used in generated C++ code
- `type`: C++ type (primitives, enums, or complex types like `app::Color`)
- `default`: Default value expression (must be valid C++)
- `text` (optional): Human-readable label for UI

**Sources**: [data/pref.xml:151-177]()

### Global vs Document Preferences

```mermaid
graph LR
    subgraph "Global Preferences"
        G1["general section<br/>language, scaling, ui"]
        G2["editor section<br/>zoom, scrolling"]
        G3["cursor section<br/>cursor appearance"]
        G4["theme section<br/>selected theme, fonts"]
    end
    
    subgraph "Document Preferences"
        D1["bg section<br/>background settings"]
        D2["grid section<br/>grid configuration"]
        D3["show section<br/>visibility flags"]
        D4["onionskin section<br/>onion skin settings"]
    end
    
    AppWide["Application Instance<br/>Preferences::instance()"]
    Doc1["Document #1<br/>pref.document(doc1)"]
    Doc2["Document #2<br/>pref.document(doc2)"]
    
    AppWide --> G1
    AppWide --> G2
    AppWide --> G3
    AppWide --> G4
    
    Doc1 --> D1
    Doc1 --> D2
    Doc1 --> D3
    Doc1 --> D4
    
    Doc2 --> D1
    Doc2 --> D2
    Doc2 --> D3
    Doc2 --> D4
    
    style AppWide fill:#fff4e6
    style Doc1 fill:#e8f4f8
    style Doc2 fill:#e8f4f8
```

**Global preferences** apply to the entire application (single instance). **Document preferences** are stored per-document, allowing different settings for each open sprite.

**Sources**: [data/pref.xml:151-399](), [data/pref.xml:401-820]()

## Code Generation

### Build System Integration

The CMake build system orchestrates preference code generation:

```mermaid
graph TB
    PrefXML["data/pref.xml"]
    GenExe["gen executable<br/>(tools/gen)"]
    PrefH["build/src/app/pref.xml.h"]
    PrefCpp["build/src/app/pref.xml.cpp"]
    AppLib["app-lib target"]
    
    PrefXML -->|MAIN_DEPENDENCY| GenCmd1["CMake Custom Command<br/>--pref-h flag"]
    PrefXML -->|MAIN_DEPENDENCY| GenCmd2["CMake Custom Command<br/>--pref-cpp flag"]
    
    GenExe -->|DEPENDS| GenCmd1
    GenExe -->|DEPENDS| GenCmd2
    
    GenCmd1 -->|OUTPUT| PrefH
    GenCmd2 -->|OUTPUT| PrefCpp
    
    PrefH -->|compiled into| AppLib
    PrefCpp -->|compiled into| AppLib
    
    style PrefXML fill:#f9f9f9
    style GenExe fill:#e8f4f8
    style AppLib fill:#fff4e6
```

**Sources**: [src/app/CMakeLists.txt:22-43]()

The build commands are:

```cmake
# Generate pref.xml.h
add_custom_command(
  OUTPUT ${output_fn}
  COMMAND ${GEN_EXE} --input ${pref_xml} --pref-h > ${output_fn}.tmp
  COMMAND ${CMAKE_COMMAND} -E copy_if_different ${output_fn}.tmp ${output_fn}
  WORKING_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}
  MAIN_DEPENDENCY ${pref_xml}
  DEPENDS ${GEN_DEP})

# Generate pref.xml.cpp
add_custom_command(
  OUTPUT ${output_fn}
  COMMAND ${GEN_EXE} --input ${pref_xml} --pref-cpp > ${output_fn}.tmp
  COMMAND ${CMAKE_COMMAND} -E copy_if_different ${output_fn}.tmp ${output_fn}
  WORKING_DIRECTORY ${CMAKE_CURRENT_BINARY_DIR}
  MAIN_DEPENDENCY ${pref_xml}
  DEPENDS ${GEN_DEP})
```

**Sources**: [src/app/CMakeLists.txt:26-32](), [src/app/CMakeLists.txt:35-43]()

### Generated Type Structure

The `gen` tool creates a hierarchy of nested C++ classes:

```mermaid
classDiagram
    class Preferences {
        +static instance() Preferences&
        +general() GeneralPreferences&
        +editor() EditorPreferences&
        +cursor() CursorPreferences&
        +document(Doc*) DocumentPreferences&
        +load()
        +save()
    }
    
    class GeneralPreferences {
        +language() std::string
        +screenScale() int
        +uiScale() int
        +gpuAcceleration() bool
        +showHome() bool
    }
    
    class EditorPreferences {
        +zoomWithWheel() bool
        +autoScroll() bool
        +rightClickMode() RightClickMode
        +downsampling() Downsampling
    }
    
    class DocumentPreferences {
        +bg() BgPreferences&
        +grid() GridPreferences&
        +show() ShowPreferences&
        +onionskin() OnionskinPreferences&
    }
    
    class BgPreferences {
        +type() BgType
        +zoom() bool
        +color1() app::Color
        +color2() app::Color
    }
    
    class ShowPreferences {
        +grid() bool
        +pixelGrid() bool
        +selectionEdges() bool
        +layerEdges() bool
        +brushPreview() bool
    }
    
    Preferences --> GeneralPreferences
    Preferences --> EditorPreferences
    Preferences --> DocumentPreferences
    DocumentPreferences --> BgPreferences
    DocumentPreferences --> ShowPreferences
```

Each preference option generates:
- A getter method returning the current value
- A setter method (implicitly via assignment operator overload)
- Automatic persistence to INI file

**Sources**: [data/pref.xml:151-399]() (global structure), [data/pref.xml:401-820]() (document structure)

## Runtime Access Patterns

### Singleton Access

The `Preferences` class is a singleton accessed via `Preferences::instance()`:

```cpp
// Get global preferences
Preferences& pref = Preferences::instance();
int scale = pref.general.uiScale();
pref.general.uiScale(2);  // Set value
```

**Sources**: [src/app/commands/cmd_options.cpp:271-278]()

### Document-Specific Preferences

Document preferences are accessed through `Preferences::document(Doc*)`:

```cpp
Context* ctx = /* ... */;
Preferences& pref = Preferences::instance();

// Get preferences for active document
DocumentPreferences& docPref = pref.document(ctx->activeDocument());
bool showGrid = docPref.show.grid();
docPref.show.grid(true);

// Get global default (pass nullptr)
DocumentPreferences& globPref = pref.document(nullptr);
```

**Sources**: [src/app/commands/cmd_show.cpp:24-47]()

### Observable Pattern

Preference values are observable. The generated code integrates with the observable system:

```cpp
// Preferences automatically notify observers when values change
DocumentPreferences& docPref = pref.document(ctx->activeDocument());
docPref.show.grid(!docPref.show.grid());  // Observers notified
```

Changes trigger UI updates automatically through the observer pattern.

**Sources**: [src/app/commands/cmd_show.cpp:70-84]()

### Common Access Patterns

```mermaid
graph LR
    subgraph "Command Execution"
        Cmd["Command::onExecute()"]
        GetPref["Preferences::instance()"]
        GetDocPref["document(activeDoc)"]
        Toggle["Toggle boolean value"]
        
        Cmd --> GetPref
        GetPref --> GetDocPref
        GetDocPref --> Toggle
    end
    
    subgraph "UI Widget Binding"
        Widget["UI Widget"]
        PrefWidget["PrefWidget helper"]
        ReadPref["Read initial value"]
        WritePref["Write on change"]
        
        Widget --> PrefWidget
        PrefWidget --> ReadPref
        PrefWidget --> WritePref
    end
    
    subgraph "Initialization"
        AppStart["App startup"]
        LoadIni["Load from aseprite.ini"]
        ApplyDefaults["Apply default values"]
        
        AppStart --> LoadIni
        LoadIni --> ApplyDefaults
    end
    
    style Cmd fill:#e8f4f8
    style Widget fill:#e8f4f8
    style AppStart fill:#e8f4f8
```

**Sources**: [src/app/commands/cmd_show.cpp:1-270](), [src/app/commands/cmd_options.cpp:1-1000]()

## Persistence Layer

### INI File Format

Preferences are persisted to `aseprite.ini` in the user's configuration directory:

```ini
[general]
language = en
screen_scale = 2
ui_scale = 1
gpu_acceleration = false
show_home = true

[editor]
zoom_with_wheel = true
auto_scroll = true
right_click_mode = 0

[cursor]
use_native_cursor = false
cursor_scale = 1
brush_preview = 2
```

Section names correspond to preference sections. Option IDs become INI keys.

**Sources**: [src/app/ini_file.cpp:1-100]() (INI file handling), [data/pref.xml:151-399]()

### Load and Save

```mermaid
sequenceDiagram
    participant App as Application
    participant Pref as Preferences
    participant Ini as IniFile
    participant Gen as Generated Code
    
    Note over App,Gen: Application Startup
    App->>Pref: instance()
    Pref->>Ini: open("aseprite.ini")
    Pref->>Gen: deserialize(ini)
    Gen->>Ini: getString(section, key)
    Gen->>Gen: parse and set values
    
    Note over App,Gen: User Changes Setting
    App->>Pref: general.uiScale(2)
    Pref->>Pref: mark dirty
    
    Note over App,Gen: Application Exit
    App->>Pref: save()
    Pref->>Gen: serialize(ini)
    Gen->>Ini: setString(section, key, value)
    Ini->>Ini: write to disk
```

The generated code handles serialization automatically. Complex types (like `app::Color`) have custom serialization logic.

**Sources**: [src/app/ini_file.cpp:1-100](), [src/app/pref/preferences.cpp:1-100]()

## Type System

### Built-in Types

The preference system supports these C++ types:

| Type | Example | Notes |
|------|---------|-------|
| `bool` | `true`, `false` | Boolean flags |
| `int` | `0`, `255`, `-1` | Integer values |
| `double` | `1.0`, `2.5` | Floating point |
| `std::string` | `"en"`, `"default"` | Text strings |
| Enum types | `BrushPreview::FULL` | Custom enums from `<types>` |
| `app::Color` | `app::Color::fromRgb(...)` | Color values |
| `doc::tile_t` | `doc::notile` | Tile indices |

**Sources**: [data/pref.xml:7-149]() (enums), [data/pref.xml:227]() (app::Color), [data/pref.xml:274-275]() (doc::tile_t)

### Enum Type Generation

For each `<enum>` in `<types>`, the generator creates:

```cpp
namespace app {
namespace gen {
  enum class BrushPreview {
    NONE = 0,
    EDGES = 1,
    FULL = 2,
    FULLALL = 3,
    FULLNEDGES = 4
  };
}
}
```

**Sources**: [data/pref.xml:27-33]()

## Preferences UI Integration

### Options Dialog

The preferences dialog (`OptionsCommand`) displays all settings organized into sections:

```mermaid
graph TB
    subgraph "Options Dialog Structure"
        Window["OptionsWindow<br/>gen::Options"]
        SectionList["Section Listbox<br/>Left sidebar"]
        Panel["Panel<br/>Right content area"]
        
        Window --> SectionList
        Window --> Panel
    end
    
    subgraph "Sections"
        S1["section_general"]
        S2["section_files"]
        S3["section_editor"]
        S4["section_theme"]
        S5["section_experimental"]
        
        SectionList --> S1
        SectionList --> S2
        SectionList --> S3
        SectionList --> S4
        SectionList --> S5
    end
    
    subgraph "Widget Binding"
        Widgets["UI Widgets<br/>(checkbox, slider, combobox)"]
        PrefW["PrefWidget Helper"]
        PrefVal["Preference Values"]
        
        Widgets <--> PrefW
        PrefW <--> PrefVal
    end
    
    Panel --> Widgets
    
    style Window fill:#fff4e6
    style PrefW fill:#e8f4f8
```

**Sources**: [src/app/commands/cmd_options.cpp:111-282](), [data/widgets/options.xml:1-50]()

### PrefWidget Helper

The `PrefWidget` helper class binds UI widgets to preference values:

```cpp
// Bind a checkbox to a boolean preference
check->setPref("editor.zoom_with_wheel");

// Bind a slider to an integer preference  
slider->setPref("color_bar.box_size");

// Changes to the widget automatically update the preference
// Changes to the preference automatically update the widget
```

The `pref` attribute in XML widgets enables automatic binding:

```xml
<check id="zoom_with_wheel"
       text="@.zoom_with_wheel"
       pref="editor.zoom_with_wheel" />
```

**Sources**: [src/app/ui/pref_widget.cpp:1-200](), [data/widgets/options.xml:235-236]()

### Section Organization

Preference sections in the UI correspond to XML `<section>` elements:

| Section ID | UI Label | Contains |
|------------|----------|----------|
| `section_general` | General | Language, scaling, UI settings |
| `section_files` | Files | File operations, recovery settings |
| `section_editor` | Editor | Zoom, scrolling, right-click behavior |
| `section_color` | Color | Color management, profiles |
| `section_theme` | Theme | Theme selection, fonts |
| `section_experimental` | Experimental | Experimental features |

**Sources**: [data/widgets/options.xml:11-26](), [src/app/commands/cmd_options.cpp:66-73]()

## Example: Adding a New Preference

To add a new preference:

1. **Define in pref.xml**:
```xml
<section id="general">
  <option id="my_new_setting" type="bool" default="true" />
</section>
```

2. **Rebuild** to regenerate `pref.xml.h` and `pref.xml.cpp`

3. **Access in code**:
```cpp
Preferences& pref = Preferences::instance();
bool value = pref.general.myNewSetting();
pref.general.myNewSetting(false);
```

4. **Add to UI** (optional) in `options.xml`:
```xml
<check id="my_new_setting"
       text="@.my_new_setting"
       pref="general.my_new_setting" />
```

5. **Add string** to `data/strings/en.ini`:
```ini
[options]
my_new_setting = My New Setting
```

The preference will automatically persist to INI file and appear in the preferences dialog.

**Sources**: [src/app/CMakeLists.txt:22-43]() (build), [data/pref.xml:151-177]() (definition), [src/app/commands/cmd_options.cpp:268-448]() (usage)

---

# Page: Tool and Editor Preferences

# Tool and Editor Preferences

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/app_brushes.cpp
- src/app/app_brushes.h
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- src/app/commands/filters/cels_target.h
- src/app/commands/filters/filter_target_buttons.cpp
- src/app/commands/filters/filter_target_buttons.h
- src/app/ui/brush_popup.cpp
- src/app/ui/brush_popup.h
- src/app/ui/button_set.cpp
- src/app/ui/button_set.h
- src/app/ui/context_bar.cpp
- src/app/ui/context_bar.h
- src/app/ui/timeline/ani_controls.cpp
- src/app/xml_document.cpp
- src/app/xml_document.h
- third_party/CMakeLists.txt

</details>



This page documents the tool-specific preferences system in Aseprite, including brush settings, tool parameters, editor behaviors, and the synchronization mechanism between the ContextBar UI and the Preferences system. For information about the underlying preferences architecture and INI file persistence, see [Preferences System](#8.1). For UI-level configuration such as keyboard shortcuts and theme selection, see [UI and Workspace Configuration](#8.3).

## Overview

Aseprite maintains a comprehensive preference system for tool-specific settings and editor behaviors. Each tool can have its own set of preferences (brush size, opacity, tolerance, etc.), and these are exposed through the ContextBar UI, which dynamically updates based on the active tool. Preferences are organized hierarchically, with global defaults and per-tool overrides, and persist to an INI file between sessions.

The system consists of three main components:
- **Preference Definitions** in `data/pref.xml` that define the structure and types of all preferences
- **ContextBar UI** that displays and edits tool-specific settings in real-time
- **Preferences Singleton** that manages preference values and persistence

Sources: [data/pref.xml:1-1000](), [src/app/ui/context_bar.h:1-200](), [src/app/ui/context_bar.cpp:1-100]()

## Preference Definition Architecture

```mermaid
graph TB
    subgraph "Declarative Definition"
        PrefXML["pref.xml<br/>(XML Declaration)"]
        GenTool["gen Executable<br/>(Code Generator)"]
        PrefH["pref.xml.h<br/>(Generated C++ Types)"]
        PrefCPP["pref.xml.cpp<br/>(Generated Implementation)"]
    end
    
    subgraph "Runtime System"
        PrefSingleton["Preferences Singleton<br/>app::Preferences"]
        ToolPref["ToolPreferences<br/>(Per-tool settings)"]
        DocPref["DocumentPreferences<br/>(Per-document settings)"]
        GlobalPref["GlobalPreferences<br/>(Application-wide)"]
    end
    
    subgraph "UI Layer"
        ContextBar["ContextBar<br/>(Tool settings UI)"]
        OptionsDialog["OptionsWindow<br/>(Preferences dialog)"]
    end
    
    subgraph "Persistence"
        IniFile["aseprite.ini<br/>(Configuration file)"]
    end
    
    PrefXML -->|generates| GenTool
    GenTool -->|produces| PrefH
    GenTool -->|produces| PrefCPP
    
    PrefH -->|defines types for| PrefSingleton
    PrefCPP -->|implements| PrefSingleton
    
    PrefSingleton -->|contains| ToolPref
    PrefSingleton -->|contains| DocPref
    PrefSingleton -->|contains| GlobalPref
    
    ContextBar -->|reads/writes| ToolPref
    OptionsDialog -->|configures| GlobalPref
    OptionsDialog -->|configures| DocPref
    
    PrefSingleton <-->|persists| IniFile
```

Sources: [data/pref.xml:1-50](), [src/app/CMakeLists.txt:22-43](), [CMakeLists.txt:1-50]()

## Tool-Specific Preference Categories

Tool preferences are defined in `pref.xml` and organized into several categories. The `<tool>` section template defines which settings are available per tool:

### Brush Preferences

Brush-related settings that apply to painting tools (pencil, eraser, brush, etc.):

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `brush.type` | `BrushType` | `CIRCLE` | Shape: circle, square, or line |
| `brush.size` | `int` | `1-64` | Brush diameter in pixels |
| `brush.angle` | `int` | `0` | Rotation angle in degrees |
| `brush.pattern` | `BrushPattern` | `DEFAULT` | Pattern alignment mode |

The brush pattern setting controls how custom brush images are stamped:
- `ALIGNED_TO_SRC`: Pattern aligned to source canvas
- `ALIGNED_TO_DST`: Pattern aligned to destination  
- `PAINT_BRUSH`: Brush behavior (no pattern)

Sources: [data/pref.xml:296-310](), [src/app/ui/context_bar.cpp:299-350]()

### Ink and Opacity Preferences

Settings that control how pixels are blended:

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `ink.type` | `InkType` | Tool-dependent | Compositing mode |
| `opacity` | `int` | `255` | Paint intensity (0-255) |

Ink types available:
- `SIMPLE`: Basic alpha compositing
- `ALPHA_COMPOSITING`: Full Porter-Duff alpha blend
- `COPY_COLOR`: Copy mode (replaces pixels)
- `LOCK_ALPHA`: Preserve alpha channel
- `SHADING`: Shade color mode

The `shared.share_ink` preference determines whether ink settings are shared across all tools or per-tool.

Sources: [data/pref.xml:345-349](), [src/app/ui/context_bar.cpp:467-521]()

### Selection Tool Preferences

Settings specific to selection tools (marquee, lasso, magic wand):

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `tolerance` | `int` | `0` | Color similarity threshold (0-255) |
| `contiguous` | `bool` | `true` | Fill only contiguous regions |
| `floodfill.pixel_connectivity` | `PixelConnectivity` | `FOUR_CONNECTED` | 4-way or 8-way fill |
| `floodfill.stop_at_grid` | `StopAtGrid` | `NEVER` | Stop fill at grid boundaries |
| `floodfill.refer_to` | `FillReferTo` | `ACTIVE_LAYER` | Sample from active or all layers |

Sources: [data/pref.xml:42-72](), [src/app/ui/context_bar.cpp:352-465]()

### Eyedropper Preferences

Settings for the eyedropper/color picker tool:

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `eyedropper.channel` | `EyedropperChannel` | `COLOR_ALPHA` | Which channels to pick |
| `eyedropper.sample` | `EyedropperSample` | `ALL_LAYERS` | Sample from all or current layer |
| `eyedropper.discard_brush` | `bool` | `false` | Discard custom brush after picking |

Channel options include: `COLOR_ALPHA`, `COLOR`, `ALPHA`, `RGB`, `RGBA`, `HSV`, `HSVA`, `HSL`, `HSLA`, `GRAY`, `GRAYA`, `INDEX`.

Sources: [data/pref.xml:55-67](), [data/pref.xml:340-344]()

### Symmetry and Transformation Preferences

Settings for symmetry mode and transformation tools:

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `symmetry_mode.enabled` | `bool` | `false` | Enable symmetry mode |
| `selection.rotation_algorithm` | `RotationAlgorithm` | `DEFAULT` | Rotation algorithm (fast or RotSprite) |
| `selection.pivot_position` | `PivotPosition` | `CENTER` | Default pivot location |
| `selection.pivot_visibility` | `bool` | `false` | Show pivot by default |

Sources: [data/pref.xml:369-371](), [data/pref.xml:311-330]()

## ContextBar: The Tool Settings UI

The `ContextBar` class [src/app/ui/context_bar.h:62-180]() provides the dynamic UI that displays tool-specific settings. It observes the active tool and updates its visible fields accordingly.

```mermaid
graph TB
    subgraph "ContextBar Components"
        ContextBar["ContextBar<br/>(Main container)"]
        
        subgraph "Input Fields"
            BrushTypeField["BrushTypeField<br/>(Brush icon button)"]
            BrushSizeField["BrushSizeField<br/>(Size slider)"]
            BrushAngleField["BrushAngleField<br/>(Angle input)"]
            ToleranceField["ToleranceField<br/>(Tolerance input)"]
            InkTypeField["InkTypeField<br/>(Ink selector)"]
            OpacityField["OpacitySlider<br/>(Opacity slider)"]
        end
        
        subgraph "Tool Context"
            ActiveTool["tools::Tool<br/>(Current tool)"]
            ToolPref["ToolPreferences<br/>(Tool-specific prefs)"]
        end
        
        BrushPopup["BrushPopup<br/>(Brush selection)"]
        DynamicsPopup["DynamicsPopup<br/>(Pen dynamics)"]
    end
    
    subgraph "Preference Storage"
        Preferences["Preferences::instance()"]
        ToolPrefs["tool(Tool*) accessor"]
        BrushPrefs["brush settings"]
    end
    
    ActiveTool -->|notifies| ContextBar
    ContextBar -->|shows/hides| BrushTypeField
    ContextBar -->|shows/hides| BrushSizeField
    ContextBar -->|shows/hides| ToleranceField
    ContextBar -->|shows/hides| InkTypeField
    
    BrushTypeField -->|opens| BrushPopup
    BrushSizeField -->|modifies| ToolPrefs
    BrushAngleField -->|modifies| ToolPrefs
    ToleranceField -->|modifies| ToolPrefs
    InkTypeField -->|modifies| ToolPrefs
    OpacityField -->|modifies| ToolPrefs
    
    ToolPrefs -->|reads from| Preferences
    ToolPrefs -->|writes to| Preferences
    Preferences -->|contains| BrushPrefs
```

Sources: [src/app/ui/context_bar.h:62-180](), [src/app/ui/context_bar.cpp:89-250]()

### ContextBar Field Classes

The ContextBar contains specialized field classes that provide UI widgets for each preference type. Each field class:
1. Extends a UI widget (IntEntry, CheckBox, ButtonSet, etc.)
2. Reads initial value from Preferences on creation
3. Writes changes back to Preferences in response to user input
4. Uses `g_updatingFromCode` flag to prevent infinite update loops

Key field implementations:

**BrushSizeField** [src/app/ui/context_bar.cpp:255-271]()
- Extends `IntEntry` with range `Brush::kMinBrushSize` to `Brush::kMaxBrushSize`
- Writes to `Preferences::instance().tool(tool).brush.size()`
- Displays "px" suffix

**BrushAngleField** [src/app/ui/context_bar.cpp:273-297]()
- Extends `IntEntry` with range -180 to 180 degrees
- Writes to `Preferences::instance().tool(tool).brush.angle()`
- Updates `BrushTypeField` icon when angle changes

**ToleranceField** [src/app/ui/context_bar.cpp:352-367]()
- Extends `IntEntry` with range 0-255
- Writes to `Preferences::instance().tool(tool).tolerance()`
- Used by magic wand and paint bucket tools

**InkTypeField** [src/app/ui/context_bar.cpp:467-521]()
- Extends `ButtonSet` to display ink icon
- Opens popup menu on click
- Can apply to single tool or all tools via `shared.share_ink` preference

Sources: [src/app/ui/context_bar.cpp:255-521]()

### Dynamic Field Visibility

The `ContextBar::updateForActiveTool()` method [src/app/ui/context_bar.cpp:800-1100]() determines which fields to display based on the active tool's properties:

```mermaid
graph LR
    UpdateForActiveTool["updateForActiveTool()"]
    
    subgraph "Tool Inspection"
        GetToolProperties["tool->getInk()?<br/>tool->getController()?<br/>tool->getPointShape()?"]
    end
    
    subgraph "Field Visibility Logic"
        ShowBrush["Show brush fields?<br/>(size, angle, type)"]
        ShowInk["Show ink field?"]
        ShowOpacity["Show opacity?"]
        ShowTolerance["Show tolerance?"]
        ShowSpray["Show spray settings?"]
    end
    
    subgraph "UI Updates"
        SetVisible["widget->setVisible(bool)"]
        Layout["parent()->layout()"]
    end
    
    UpdateForActiveTool -->|queries| GetToolProperties
    GetToolProperties -->|determines| ShowBrush
    GetToolProperties -->|determines| ShowInk
    GetToolProperties -->|determines| ShowOpacity
    GetToolProperties -->|determines| ShowTolerance
    
    ShowBrush -->|calls| SetVisible
    ShowInk -->|calls| SetVisible
    ShowOpacity -->|calls| SetVisible
    ShowTolerance -->|calls| SetVisible
    
    SetVisible -->|triggers| Layout
```

For example, the spray tool shows spray-specific settings (width, speed), while the magic wand shows tolerance and contiguous settings but hides brush settings.

Sources: [src/app/ui/context_bar.cpp:800-1100]()

## Editor Preferences

Editor preferences control the behavior and appearance of the sprite editor (the canvas where you draw). These are defined in the `<section id="editor">` of `pref.xml`:

### Zoom and Pan Preferences

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `editor.zoom_with_wheel` | `bool` | `true` | Use mouse wheel to zoom |
| `editor.zoom_with_slide` | `bool` | `false` | Use trackpad slide to zoom |
| `editor.zoom_from_center_with_wheel` | `bool` | `false` | Zoom centered on cursor |
| `editor.zoom_from_center_with_keys` | `bool` | `false` | Zoom centered on canvas |
| `editor.invert_brush_size_wheel` | `bool` | `false` | Reverse wheel direction for brush size |
| `editor.auto_scroll` | `bool` | `true` | Auto-scroll when drawing near edge |

Sources: [data/pref.xml:184-204]()

### Right-Click Behavior

The `editor.right_click_mode` preference [data/pref.xml:192]() controls what happens on right-click:

| Mode | Value | Description |
|------|-------|-------------|
| `PAINT_BGCOLOR` | 0 | Paint with background color |
| `PICK_FGCOLOR` | 1 | Pick foreground color (eyedropper) |
| `ERASE` | 2 | Erase pixels |
| `SCROLL` | 3 | Pan the canvas |
| `RECTANGULAR_MARQUEE` | 4 | Start rectangular selection |
| `LASSO` | 5 | Start lasso selection |
| `SELECT_LAYER_AND_MOVE` | 6 | Auto-select layer and move |

This is configured in the Options dialog under Editor preferences.

Sources: [data/pref.xml:8-17](), [data/pref.xml:192](), [src/app/commands/cmd_options.cpp:398-408]()

### Animation Playback Preferences

Settings that control how animations play in the editor:

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `editor.play_once` | `bool` | `false` | Play animation once then stop |
| `editor.play_all` | `bool` | `false` | Play all frames (ignore tags) |
| `editor.play_subtags` | `bool` | `true` | Play nested tags and repetitions |
| `general.rewind_on_stop` | `bool` | `false` | Return to first frame on stop |

Sources: [data/pref.xml:196-198](), [data/pref.xml:160]()

### Layer and Selection Behavior

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `editor.auto_select_layer` | `bool` | `false` | Auto-select layer under cursor |
| `editor.auto_select_layer_quick` | `bool` | `true` | Enable quick auto-select with Ctrl |
| `editor.straight_line_preview` | `bool` | `true` | Show line preview when drawing |

The auto-select layer feature is also exposed as a button in the ContextBar when applicable.

Sources: [data/pref.xml:193-195]()

### Rendering Quality

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `editor.downsampling` | `Downsampling` | `BILINEAR_MIPMAP` | Zoom-out quality |

Downsampling options:
- `NEAREST`: Nearest-neighbor (pixelated)
- `BILINEAR`: Bilinear filtering
- `BILINEAR_MIPMAP`: Bilinear with mipmaps
- `TRILINEAR_MIPMAP`: Trilinear filtering

Sources: [data/pref.xml:134-139](), [data/pref.xml:203]()

## Cursor and Brush Preview Preferences

The cursor section controls how the painting cursor appears:

| Preference | Type | Default | Description |
|------------|------|---------|-------------|
| `cursor.use_native_cursor` | `bool` | `false` | Use OS cursor instead of custom |
| `cursor.cursor_scale` | `int` | `1` | Custom cursor scale multiplier |
| `cursor.cursor_color` | `app::Color` | `fromMask()` | Cursor overlay color |
| `cursor.painting_cursor_type` | `PaintingCursorType` | `CROSSHAIR_ON_SPRITE` | Cursor style |
| `cursor.brush_preview` | `BrushPreview` | `FULL` | How to show brush preview |
| `cursor.brush_preview_in_preview` | `bool` | `false` | Show brush in preview window |
| `cursor.snap_to_grid` | `bool` | `false` | Snap cursor to grid |

Brush preview modes [data/pref.xml:28-33]():
- `NONE`: No preview
- `EDGES`: Show outline only
- `FULL`: Show full brush with alpha
- `FULLALL`: Full preview in all states
- `FULLNEDGES`: Full but no edges on hover

Sources: [data/pref.xml:224-232]()

## Preference Synchronization Mechanism

The synchronization between UI, preferences, and active state follows this pattern:

```mermaid
sequenceDiagram
    participant User
    participant ContextBar
    participant Field as "BrushSizeField"
    participant Prefs as "Preferences"
    participant Tool as "ActiveTool"
    participant IniFile
    
    Note over User,IniFile: User Changes Tool
    User->>Tool: Select pencil tool
    Tool->>ContextBar: onActiveToolChange(tool)
    ContextBar->>Field: updateFromPreferences()
    Field->>Prefs: tool(pencil).brush.size()
    Prefs-->>Field: 16
    Field->>Field: setValue(16)
    Field->>User: Display "16px"
    
    Note over User,IniFile: User Adjusts Setting
    User->>Field: Change to "24"
    Field->>Field: onValueChange()
    Field->>Field: Check !g_updatingFromCode
    Field->>Prefs: tool(pencil).brush.size(24)
    Prefs->>Prefs: Mark dirty
    Prefs->>IniFile: Write to INI (async)
    Field->>ContextBar: notify observers
    ContextBar->>ContextBar: BrushChange.emit()
```

Sources: [src/app/ui/context_bar.cpp:255-271](), [src/app/ui/context_bar.cpp:800-850]()

### The `g_updatingFromCode` Guard

To prevent infinite update loops when preferences change, a static `g_updatingFromCode` flag [src/app/ui/context_bar.cpp:95]() is used:

1. When a field updates from preferences, it sets `g_updatingFromCode = true`
2. The field's `onValueChange()` handler checks this flag and returns early if true
3. When user input triggers a change, the flag is false, so the preference is updated

This pattern appears throughout the ContextBar field classes:

```cpp
void BrushSizeField::onValueChange() {
  if (g_updatingFromCode)
    return;  // Ignore programmatic changes
    
  base::ScopedValue lockFlag(g_updatingFromCode, true);
  Tool* tool = App::instance()->activeTool();
  Preferences::instance().tool(tool).brush.size(getValue());
}
```

Sources: [src/app/ui/context_bar.cpp:95](), [src/app/ui/context_bar.cpp:260-271]()

## Advanced Preference Features

### Shared vs Per-Tool Settings

Some preferences can be shared across all tools or per-tool:

**Dynamics Sharing** [data/pref.xml:346]():
- `shared.share_dynamics`: When true, pen pressure/velocity settings apply to all tools

**Ink Sharing** [data/pref.xml:347-348]():
- `shared.share_ink`: When true, ink type and opacity are shared
- Implementation in `InkTypeField::setInkType()` [src/app/ui/context_bar.cpp:476-489]()

### Brush Slot System

The `save_brush` section [data/pref.xml:299-310]() defines which brush parameters to save in brush slots:

| Flag | Description |
|------|-------------|
| `brush_type` | Save brush shape |
| `brush_size` | Save brush diameter |
| `brush_angle` | Save brush rotation |
| `fg_color` | Save foreground color |
| `bg_color` | Save background color |
| `image_color` | Save custom brush colors |
| `ink_type` | Save ink/blend mode |
| `ink_opacity` | Save opacity value |
| `shade` | Save shade settings |
| `pixel_perfect` | Save pixel-perfect mode |

These flags are checked when creating brush slots via `ContextBar::createBrushSlotFromPreferences()` [src/app/ui/context_bar.cpp:1800-1900]().

Sources: [data/pref.xml:299-310](), [src/app/ui/context_bar.cpp:1800-1900]()

### Tool-Specific XML Files

Some complex tools store their settings in separate XML files managed by the preferences system:

- Custom brushes in `brushes/` directory with `.aseprite-brush` extension
- Loaded/saved via `AppBrushes` class [src/app/app_brushes.cpp:1-100]()

Sources: [src/app/app_brushes.cpp:1-300](), [src/app/app_brushes.h:1-50]()

## Options Dialog Integration

The `OptionsWindow` class [src/app/commands/cmd_options.cpp:111-500]() provides the comprehensive preferences UI dialog. It includes dedicated sections for:

- **General**: UI scale, language, GPU acceleration
- **Editor**: Right-click behavior, zoom settings, auto-scroll
- **Cursors**: Cursor type, brush preview mode, snap to grid
- **Selection**: Rotation algorithm, pivot position
- **Timeline**: Animation playback, thumbnail settings

The dialog uses `PrefWidget` helper class to automatically bind UI controls to preference values, reducing boilerplate synchronization code.

Sources: [src/app/commands/cmd_options.cpp:111-800](), [data/widgets/options.xml:1-300]()

### Preference Widget Binding

The options dialog uses declarative XML with `pref="..."` attributes:

```xml
<check id="color_bar_entries_separator"
       text="@.color_bar_entries_separator"
       pref="color_bar.entries_separator" />
```

This automatically binds the checkbox to `Preferences::instance().colorBar.entriesSeparator()`, eliminating manual synchronization code.

Sources: [data/widgets/options.xml:87-90](), [src/app/ui/pref_widget.cpp:1-100]()

---

# Page: UI and Workspace Configuration

# UI Configuration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .gitmodules
- CMakeLists.txt
- data/gui.xml
- data/pref.xml
- data/strings/en.ini
- data/widgets/options.xml
- docs/LICENSES.md
- src/CMakeLists.txt
- src/app/CMakeLists.txt
- src/app/commands/cmd_keyboard_shortcuts.cpp
- src/app/commands/cmd_options.cpp
- src/app/commands/cmd_show.cpp
- src/app/commands/commands_list.h
- src/app/modules/gui.cpp
- src/app/modules/gui.h
- src/app/ui/key.cpp
- src/app/ui/key.h
- src/app/ui/key_context.h
- src/app/ui/keyboard_shortcuts.cpp
- src/app/ui/keyboard_shortcuts.h
- src/app/ui/keyboard_shortcuts_tests.cpp
- src/ui/shortcut.cpp
- src/ui/shortcut.h
- third_party/CMakeLists.txt

</details>



This page explains how to configure the appearance and behavior of Aseprite's user interface. It covers themes, scaling, fonts, cursors, window options, and visual settings that affect how the application looks and feels during use.

For information about how preferences are stored, see [Preferences System](#7.1). For document-specific settings, see [Document Preferences](#7.2).

## Theme System

Aseprite uses a theming system that controls all visual aspects of the interface. Themes define colors, dimensions, UI parts, and fonts used throughout the application.

### Theme Structure

```mermaid
graph TD
    ThemeFile["Theme XML File"] --> LoadTheme["Load Theme"]
    SheetFile["Sprite Sheet PNG"] --> LoadSheet["Load Sheet Images"]
    FontsFile["Fonts XML File"] --> LoadFonts["Load Fonts"]
    
    LoadTheme --> ThemeClass["SkinTheme Class"]
    LoadSheet --> SheetClass["Sheet Images"]
    LoadFonts --> FontClass["Font Objects"]
    
    ThemeClass --> Parts["UI Parts"]
    ThemeClass --> Colors["UI Colors"]
    ThemeClass --> Dimensions["UI Dimensions"]
    
    SheetClass --> Parts
    FontClass --> ThemeClass
    
    Parts --> UIRender["UI Rendering"]
    Colors --> UIRender
    Dimensions --> UIRender
```

Sources: [src/app/ui/skin/skin_theme.cpp:448-461](), [src/app/ui/skin/skin_theme.cpp:462-484](), [src/app/ui/skin/skin_theme.cpp:496-603]()

### Theme Components

Each theme consists of several key components:

1. **Colors** - Define colors for UI elements (text, buttons, backgrounds)
2. **Dimensions** - Define sizes for UI elements (scrollbars, tabs, buttons)
3. **Parts** - UI elements from the sprite sheet (icons, controls, decorations)
4. **Fonts** - Text fonts used throughout the application

These components are defined in the theme's XML file and stored in the `SkinTheme` class for use during UI rendering.

```mermaid
graph LR
    Widget["UI Widget"] --> PaintEvent["Paint Event"]
    PaintEvent --> ThemeRender["Theme.paintWidget()"]
    ThemeRender --> GetStyle["Get Widget Style"]
    GetStyle --> FindLayers["Find Matching Style Layers"]
    FindLayers --> RenderLayers["Render Layers in Order"]
    RenderLayers --> BG["Background"]
    RenderLayers --> Border["Border"]
    RenderLayers --> Icon["Icon"]
    RenderLayers --> Text["Text"]
```

Sources: [src/ui/theme.cpp:73-85](), [src/app/ui/skin/skin_theme.cpp:884-950]()

### Default Themes

Aseprite includes two built-in themes:
- **Default theme (light)** - Located in `data/extensions/aseprite-theme/`
- **Dark theme** - Located in `data/extensions/aseprite-theme/dark/`

Both themes share the same structure but use different color schemes and sprite sheets.

Sources: [data/extensions/aseprite-theme/theme.xml](), [data/extensions/aseprite-theme/dark/theme.xml]()

### Theme Selection

Themes are selected in the Preferences dialog under the Theme section. The current theme is stored in the `theme.selected` preference.

```
Preferences → Theme → Theme Name
```

Sources: [src/app/commands/cmd_options.cpp:475-479](), [data/widgets/options.xml:1030-1056]()

## UI Scaling

Aseprite provides two types of scaling to adapt to different display resolutions and user preferences.

```mermaid
graph TD
    ScreenScale["Screen Scaling"] --> |"Affects"| WindowSize["Window Size"]
    ScreenScale --> |"Affects"| ContentScale["Content Scaling"]
    
    UIScale["UI Scaling"] --> |"Affects"| WidgetSize["Widget Size"]
    UIScale --> |"Affects"| FontSize["Font Size"]
    UIScale --> |"Affects"| IconSize["Icon Size"]
    
    ThemeFile["Theme XML"] --> |"Can suggest"| PreferredScaling["Preferred Scaling"]
    PreferredScaling --> |"Influences"| ScreenScale
    PreferredScaling --> |"Influences"| UIScale
    
    ScreenScale --> RenderResult["Final Rendering"]
    UIScale --> RenderResult
```

Sources: [src/app/ui/skin/skin_theme.cpp:511-520](), [src/app/modules/gui.cpp:129-161]()

### Screen Scaling

Screen scaling affects the overall size of the application window. It's useful for high-DPI displays to ensure the window isn't too small.

Options:
- 100% (1×)
- 200% (2×)
- 300% (3×)
- 400% (4×)

This scaling is managed by the `general.screen_scale` preference.

Sources: [data/pref.xml:154](), [data/widgets/options.xml:50-56](), [src/app/modules/gui.cpp:160-161]()

### UI Scaling

UI scaling affects the size of interface elements like buttons, icons, and text within the application window.

Options:
- 100% (1×)
- 200% (2×)
- 300% (3×)
- 400% (4×)

This scaling is managed by the `general.ui_scale` preference and accessed through the `ui::guiscale()` function.

Sources: [data/pref.xml:155](), [data/widgets/options.xml:58-64](), [src/ui/theme.cpp:43-44]()

### Theme-Provided Scaling

Themes can suggest preferred scaling values using the `screenscaling` and `uiscaling` attributes in their theme XML files. When a new theme is selected, Aseprite may offer to adjust scaling to match the theme's recommendations.

Sources: [data/extensions/aseprite-theme/theme.xml:2](), [data/extensions/aseprite-theme/dark/theme.xml:2](), [src/app/commands/cmd_options.cpp:253-258]()

## Language Configuration

Aseprite supports multiple interface languages through its internationalization system.

Language selection is available in the General section of the Preferences dialog. The selected language is stored in the `general.language` preference.

Base language strings are stored in `data/strings/en.ini` for English, and additional languages can be provided through extensions.

Sources: [data/pref.xml:153](), [data/strings/en.ini:12-14](), [src/app/commands/cmd_options.cpp:533-537]()

## Font Configuration

The theme system uses two main fonts throughout the interface:

1. **Default font** - Used for most UI text (button labels, menu items, etc.)
2. **Mini font** - Used for smaller text elements (timeline, status bar, etc.)

### Default Theme Fonts

The built-in themes define their default fonts in their theme XML files:

```xml
<fonts>
    <font id="default" font="Aseprite" />
    <font id="mini" font="Aseprite Mini" mnemonics="off" />
</fonts>
```

Sources: [data/extensions/aseprite-theme/theme.xml:8-10](), [data/extensions/aseprite-theme/dark/theme.xml:8-11]()

### Custom Fonts

Users can override the default fonts in the Theme section of the Preferences dialog:

```
Preferences → Theme → Default Font / Mini Font
```

Custom fonts can be:
- System fonts installed on the user's computer
- Fonts loaded from files
- Fonts provided by extensions

Font preferences are stored in `theme.font` and `theme.mini_font`.

Sources: [src/app/commands/cmd_options.cpp:463-471](), [src/app/ui/skin/skin_theme.cpp:535-600]()

## Cursor Configuration

Aseprite provides various cursor options to customize the mouse pointer appearance.

### Cursor Types

The application defines multiple cursor types for different tools and actions:

- Standard cursor
- Painting cursors (crosshair, paint brush)
- Selection cursors
- Move/resize cursors

Cursor images are stored in the theme's sprite sheet and loaded by the `SkinTheme` class.

Sources: [src/app/ui/skin/skin_theme.cpp:141-160](), [src/ui/theme.h:40-79]()

### Cursor Settings

Cursor settings are available in the Cursors section of the Preferences dialog:

1. **Native cursor** - Use system cursors instead of theme-defined ones
2. **Cursor scale** - Size scaling factor for cursors
3. **Cursor color** - Color tint for cursors (default or custom)
4. **Painting cursor type** - Simple crosshair or crosshair on sprite
5. **Brush preview** - Style of brush preview (none, edges, full)

These settings are stored in the `cursor` preferences section.

Sources: [data/pref.xml:224-230](), [data/widgets/options.xml:1353-1377](), [src/app/commands/cmd_options.cpp:624-639]()

## Window and Interface Options

Aseprite offers various options for configuring the application window and interface layout.

```mermaid
graph TD
    WindowOptions["Window Options"] --> SingleWindow["Single Window Mode"]
    WindowOptions --> MultiWindow["Multiple Windows Mode"]
    
    InterfaceOptions["Interface Options"] --> MenuBar["Show Menu Bar"]
    InterfaceOptions --> ExpandMenu["Expand Menu on Mouseover"]
    InterfaceOptions --> FileDialog["File Dialog Type"]
    InterfaceOptions --> TimelinePos["Timeline Position"]
    
    TimelinePos --> Bottom["Bottom Position"]
    TimelinePos --> Left["Left Position"]
    TimelinePos --> Right["Right Position"]
```

Sources: [data/pref.xml:170](), [data/widgets/options.xml:40-48](), [src/app/commands/cmd_options.cpp:383-386]()

### Window Modes

Aseprite supports two window modes:
- **Single window** (default) - All documents in tabs within one window
- **Multiple windows** - Each document in a separate window

This option is available under `Preferences → General → UI Windows` and stored in the `experimental.multiple_windows` preference.

Sources: [data/pref.xml:247](), [data/widgets/options.xml:40-48](), [src/app/commands/cmd_options.cpp:383-386]()

### Interface Elements

Various interface elements can be configured:

- **Show menu bar** - Toggle the visibility of the main menu bar
- **Expand menu bar items on mouseover** - Open menu items when the mouse hovers over them
- **Show home screen** - Display the home screen when no documents are open
- **Timeline position** - Position of the timeline panel (bottom, left, right)
- **Color bar entries separator** - Show separator lines between color palette entries

These settings are available in the General section of the Preferences dialog.

Sources: [data/pref.xml:158-172](), [data/widgets/options.xml:75-92](), [src/app/commands/cmd_options.cpp:594-607]()

## Visual Settings

Aseprite provides additional settings that affect the visual appearance and performance of the interface.

### GPU Acceleration

GPU acceleration can improve performance by using hardware graphics acceleration for UI rendering. This option is available under `Preferences → General → GPU Acceleration`.

*Note: This is an experimental feature and may be disabled on systems without suitable graphics capabilities.*

Sources: [data/pref.xml:156](), [data/widgets/options.xml:73-75](), [src/app/modules/gui.cpp:179-190]()

### Color Management

Color management settings affect how colors are displayed:

- **Color management** - Enable/disable color management
- **Window color profile** - Choose between monitor profile, sRGB, or a specific profile
- **Working RGB color space** - Set the working color space for RGB operations
- **Color profile behavior** - Control how to handle color profiles in files

These settings are available in the Color section of the Preferences dialog and stored in the `color` preferences section.

Sources: [data/pref.xml:445-452](), [data/widgets/options.xml:202-233](), [src/app/modules/gui.cpp:231-278]()

### Layer Display Options

Layer display settings affect how layers are visualized:

- **Flash layer** - Flash the active layer briefly when it changes
- **Non-active layers opacity** - Set the opacity level for non-active layers
- **Non-active layers opacity in preview** - Opacity for non-active layers in the preview

These settings are in the Experimental section of the Preferences dialog.

Sources: [data/pref.xml:257-260](), [data/widgets/options.xml:658-659](), [src/app/commands/cmd_options.cpp:658-659]()

## Advanced Theming

For users who want to create custom themes, Aseprite's theme system provides a comprehensive framework.

### Theme File Structure

A complete theme consists of:
1. A theme XML file (`theme.xml`) defining colors, dimensions, and UI parts
2. A sprite sheet (`sheet.png`) containing all UI graphics
3. Optional font definitions and files

The theme XML file has the following main sections:
- `<fonts>` - Font definitions
- `<dimensions>` - Size definitions for UI elements
- `<colors>` - Color definitions for UI elements
- `<parts>` - Regions of the sprite sheet for UI elements
- `<styles>` - Style definitions for different widget types

Sources: [data/extensions/aseprite-theme/theme.xml](), [src/app/ui/skin/skin_theme.cpp:496-600]()

### Creating Custom Themes

Custom themes can be created as extensions and installed in Aseprite:
1. Create a directory structure for your theme extension
2. Create the necessary theme files (theme.xml, sheet.png)
3. Package as an extension (.aseprite-extension)
4. Install through Edit → Preferences → Extensions → Add Extension

The theme will then appear in the Theme selector in the Preferences dialog.

Sources: [src/app/commands/cmd_options.cpp:477-487](), [src/app/ui/skin/skin_theme.cpp:448-461]()

## Conclusion

Aseprite's UI configuration system provides extensive customization options through themes, scaling, fonts, cursors, and window settings. These options allow users to tailor the interface to their preferences, display requirements, and workflow needs.

Most UI configuration options are accessible through the Preferences dialog, while advanced customization is possible through the theme system and extensions.