<!-- source: DeepWiki mcp.deepwiki.com · repo aseprite/aseprite · page 7 Scripting System · fetched 2026-11-12 -->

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

