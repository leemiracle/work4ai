<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 1 Overview · fetched 2026-11-12 -->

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

