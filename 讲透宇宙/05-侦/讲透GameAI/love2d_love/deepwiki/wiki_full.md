# Page: Overview

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changes.txt
- src/common/config.h
- src/common/runtime.cpp
- src/common/runtime.h
- src/common/types.cpp
- src/common/types.h
- src/love.cpp
- src/modules/event/sdl/Event.cpp
- src/modules/love/boot.lua
- src/modules/love/callbacks.lua
- src/modules/love/love.cpp
- src/modules/physics/box2d/Physics.cpp
- src/modules/physics/box2d/Physics.h
- src/modules/physics/box2d/wrap_Physics.cpp
- src/modules/physics/box2d/wrap_Physics.h
- src/modules/window/Window.cpp
- src/modules/window/Window.h
- src/modules/window/sdl/Window.cpp
- src/modules/window/sdl/Window.h
- src/modules/window/wrap_Window.cpp
- src/modules/window/wrap_Window.h

</details>



LÖVE (Love2D) is a free, open-source game framework that allows developers to create 2D games in Lua. This document provides a comprehensive overview of the LÖVE architecture, its core systems, and how they interact with each other. It serves as an entry point for understanding the framework before diving into specific modules.

## Framework Structure

LÖVE is designed as a modular framework with clear separation of concerns. At its core, it consists of a C++ backend that provides low-level functionality, with Lua bindings that expose these functionalities to game developers.

### Core Components

```mermaid
flowchart TD
    subgraph "Lua API Layer"
        LuaAPI["Lua API"]
        Callbacks["Callbacks System"]
        BootProcess["Boot Process"]
    end
    
    subgraph "Module System"
        ModuleRegistry["Module Registry"]
        TypeSystem["Type System"]
        subgraph "Modules"
            Graphics["Graphics"]
            Physics["Physics"]
            Audio["Audio"]
            Window["Window"]
            FileSystem["FileSystem"]
            Event["Event"]
            OtherModules["Other Modules..."]
        end
    end
    
    subgraph "Platform Layer"
        SDL["SDL3"]
        OpenGL["OpenGL/OpenGL ES"]
        Vulkan["Vulkan"]
        Metal["Metal"]
        Box2D["Box2D"]
        OpenAL["OpenAL"]
    end
    
    LuaAPI --> Callbacks
    LuaAPI --> BootProcess
    BootProcess --> ModuleRegistry
    
    ModuleRegistry --> Modules
    TypeSystem <--> Modules
    
    Modules --> Platform Layer
```

Sources: [src/love.cpp:305-335](), [src/modules/love/love.cpp:535-567](), [src/common/runtime.cpp:434-477]()

### Key Subsystems

- **Module System**: Organizes functionality into discrete modules (graphics, audio, physics, etc.)
- **Type System**: Manages C++ object types and their exposure to Lua
- **Runtime Environment**: Handles Lua state management and object lifetime
- **Event System**: Processes input events and callbacks
- **Rendering Pipeline**: Manages graphics rendering through multiple backends
- **Cross-Platform Abstraction**: Provides consistent APIs across different platforms

## Bootup Process

The LÖVE bootup sequence initializes the framework, loads the game code, and sets up the event loop.

```mermaid
sequenceDiagram
    participant Main as "main()"
    participant RunLove as "runlove()"
    participant LuaVM as "Lua VM"
    participant Boot as "love.boot()"
    participant Filesystem as "love.filesystem"
    participant Game as "Game Code"
    
    Main->>RunLove: Start LÖVE with args
    RunLove->>LuaVM: Create Lua state
    RunLove->>LuaVM: Load LÖVE modules
    RunLove->>Boot: Call love.boot()
    Boot->>Filesystem: Initialize
    
    alt Fused game
        Boot->>Filesystem: Set source to executable
    else External game
        Boot->>Filesystem: Set source to game path
    end
    
    Boot->>Game: Load main.lua
    Boot->>Game: Call love.load()
    Boot->>Game: Enter event loop
    
    loop Event Loop
        Game->>Game: Update/Draw cycle
    end
```

Sources: [src/love.cpp:168-303](), [src/modules/love/boot.lua:42-135]()

## Module System

The module system is the foundation of LÖVE's architecture. Each module provides a specific functionality and can be accessed through the Lua API.

```mermaid
classDiagram
    class Module {
        +Type* type
        +const char* name
        +Module(ModuleType, const char* name)
        +virtual ~Module()
        +static Module* getInstance(ModuleType)
    }
    
    class Type {
        +init()
        +getId()
        +getName()
        +isa(Type& other)
    }
    
    class Graphics {
        +setMode()
        +draw()
        +present()
    }
    
    class Window {
        +setMode()
        +getMode()
        +setFullscreen()
    }
    
    class Physics {
        +newWorld()
        +newBody()
        +setMeter()
    }
    
    class Event {
        +pump()
        +wait()
        +push()
    }
    
    Module <|-- Graphics
    Module <|-- Window
    Module <|-- Physics
    Module <|-- Event
    Module --> Type
```

Sources: [src/common/runtime.cpp:434-477](), [src/common/types.h:32-53](), [src/modules/physics/box2d/Physics.h:56-160]()

## Lua Integration

LÖVE uses a sophisticated system to bridge between C++ and Lua, allowing game developers to interact with the C++ backend through Lua.

```mermaid
flowchart TD
    subgraph "Lua Code"
        GameCode["Game Code"]
        LoveAPI["love API"]
    end
    
    subgraph "C++ Bindings"
        Wrappers["Module Wrappers"]
        LuaCallback["Lua Callbacks"]
        TypeRegistry["Type Registry"]
        ObjectRegistry["Object Registry"]
    end
    
    subgraph "C++ Implementation"
        ModuleImpl["Module Implementations"]
        TypeSystem["Type System"]
        ObjectSystem["Object System"]
    end
    
    GameCode --> LoveAPI
    LoveAPI --> Wrappers
    Wrappers --> ModuleImpl
    LuaCallback --> GameCode
    
    ModuleImpl --> TypeSystem
    TypeSystem --> TypeRegistry
    ObjectSystem --> ObjectRegistry
```

Sources: [src/common/runtime.cpp:489-692](), [src/modules/love/love.cpp:100-249]()

## Event System

The event system handles input events, window events, and custom events, routing them to the appropriate Lua callbacks.

```mermaid
flowchart TD
    SDL["SDL Events"] --> EventModule["Event Module"]
    
    EventModule --> EventPump["Event Pump"]
    EventPump --> EventConversion["Event Conversion"]
    EventConversion --> EventQueue["Event Queue"]
    
    EventQueue --> Handlers["love.handlers"]
    Handlers --> Callbacks["User Callbacks"]
    
    subgraph "Event Types"
        Keyboard["Keyboard Events"]
        Mouse["Mouse Events"]
        Touch["Touch Events"]
        Window["Window Events"]
        Joystick["Joystick Events"]
        Custom["Custom Events"]
    end
    
    SDL --> Event Types
    Event Types --> EventConversion
```

Sources: [src/modules/event/sdl/Event.cpp:111-809](), [src/modules/love/callbacks.lua:27-203]()

## Window Management

The window module manages the game window, handling creation, resizing, fullscreen mode, and other window-related operations.

```mermaid
flowchart TD
    subgraph "Window Management"
        WindowModule["Window Module"]
        WindowSettings["Window Settings"]
        DisplayManagement["Display Management"]
        WindowEvents["Window Events"]
    end
    
    subgraph "SDL Integration"
        SDLWindow["SDL_Window"]
        SDLRenderer["SDL Renderer"]
        GLContext["OpenGL Context"]
        MetalView["Metal View"]
        VulkanSurface["Vulkan Surface"]
    end
    
    WindowModule --> WindowSettings
    WindowModule --> DisplayManagement
    WindowModule --> WindowEvents
    
    WindowModule --> SDLWindow
    SDLWindow --> SDLRenderer
    SDLWindow --> GLContext
    SDLWindow --> MetalView
    SDLWindow --> VulkanSurface
    
    WindowEvents --> EventSystem["Event System"]
```

Sources: [src/modules/window/sdl/Window.cpp:78-1182](), [src/modules/window/Window.h:54-396]()

## Graphics System

The graphics system handles rendering, supporting multiple backends (OpenGL, Vulkan, Metal) depending on the platform.

```mermaid
flowchart TD
    subgraph "Graphics Module"
        GraphicsAPI["Graphics API"]
        RenderQueue["Render Queue"]
        ResourceManagement["Resource Management"]
    end
    
    subgraph "Graphics Resources"
        Textures["Textures"]
        Shaders["Shaders"]
        Buffers["Buffers"]
        Canvases["Canvases"]
        Batches["Sprite Batches"]
    end
    
    subgraph "Rendering Backends"
        OpenGL["OpenGL/OpenGL ES"]
        Vulkan["Vulkan"]
        Metal["Metal"]
    end
    
    GraphicsAPI --> RenderQueue
    GraphicsAPI --> ResourceManagement
    
    ResourceManagement --> Graphics Resources
    
    RenderQueue --> Rendering Backends
```

Sources: [src/modules/window/sdl/Window.cpp:287-419](), [src/modules/love/love.cpp:362-445]()

## Physics System

LÖVE uses Box2D for physics simulation, providing a comprehensive 2D physics engine.

```mermaid
flowchart TD
    subgraph "Physics Module"
        PhysicsModule["Physics Module"]
        WorldManagement["World Management"]
        BodyManagement["Body Management"]
        JointManagement["Joint Management"]
    end
    
    subgraph "Box2D Integration"
        Box2DWorld["b2World"]
        Box2DBody["b2Body"]
        Box2DJoint["b2Joint"]
        Box2DShape["b2Shape"]
    end
    
    PhysicsModule --> WorldManagement
    PhysicsModule --> BodyManagement
    PhysicsModule --> JointManagement
    
    WorldManagement --> Box2DWorld
    BodyManagement --> Box2DBody
    JointManagement --> Box2DJoint
    BodyManagement --> Box2DShape
```

Sources: [src/modules/physics/box2d/Physics.cpp:37-531](), [src/modules/physics/box2d/Physics.h:56-311]()

## Cross-Platform Support

LÖVE supports multiple platforms, with platform-specific code and adaptations.

| Platform | Graphics Backends | Window System | Audio | File System |
|----------|------------------|---------------|-------|-------------|
| Windows  | OpenGL, Vulkan   | SDL           | OpenAL| PhysFS      |
| macOS    | OpenGL, Metal    | SDL           | OpenAL| PhysFS      |
| Linux    | OpenGL, Vulkan   | SDL           | OpenAL| PhysFS      |
| Android  | OpenGL ES, Vulkan| SDL           | OpenAL| PhysFS/Android |
| iOS      | OpenGL ES, Metal | SDL           | OpenAL| PhysFS/iOS  |

Sources: [src/common/config.h:20-182](), [src/modules/window/sdl/Window.cpp:217-285]()

## Game Loop

The core game loop in LÖVE handles update and draw cycles, event processing, and frame timing.

```mermaid
flowchart TD
    subgraph "Game Loop"
        Run["love.run()"]
        EventPump["love.event.pump()"]
        Update["love.update(dt)"]
        Draw["love.draw()"]
        Present["love.graphics.present()"]
        Sleep["love.timer.sleep()"]
    end
    
    Run --> EventPump
    EventPump --> Events["Process Events"]
    Events --> Update
    Update --> Draw
    Draw --> Present
    Present --> Sleep
    Sleep --> Run
```

Sources: [src/modules/love/callbacks.lua:234-297]()

## Development Workflow

When developing with LÖVE, the typical workflow involves creating Lua scripts that interact with the LÖVE API. The main entry point is the `main.lua` file in the game directory.

```mermaid
flowchart LR
    subgraph "Game Development"
        MainLua["main.lua"]
        LoveCallbacks["LÖVE Callbacks"]
        GameAssets["Game Assets"]
        GameLogic["Game Logic"]
    end
    
    subgraph "LÖVE Framework"
        LoveModules["LÖVE Modules"]
        LoveRuntime["Runtime"]
    end
    
    MainLua --> LoveCallbacks
    LoveCallbacks --> LoveRuntime
    GameLogic --> LoveModules
    GameAssets --> LoveModules
```

Sources: [src/modules/love/boot.lua:137-244]()

## Conclusion

LÖVE provides a comprehensive, cross-platform framework for 2D game development, with a clean Lua API backed by robust C++ modules. Its modular architecture makes it both accessible to beginners and powerful enough for experienced developers.

The framework's design emphasizes simplicity and flexibility, allowing developers to focus on game logic while the underlying systems handle the complexities of graphics rendering, physics simulation, audio playback, and platform-specific details.

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/config.h
- src/common/runtime.cpp
- src/common/runtime.h
- src/common/types.cpp
- src/common/types.h
- src/love.cpp
- src/modules/event/sdl/Event.cpp
- src/modules/love/boot.lua
- src/modules/love/callbacks.lua
- src/modules/love/love.cpp
- src/modules/window/Window.cpp
- src/modules/window/Window.h
- src/modules/window/sdl/Window.cpp
- src/modules/window/sdl/Window.h
- src/modules/window/wrap_Window.cpp
- src/modules/window/wrap_Window.h
- src/scripts/auto.lua

</details>



This document provides an overview of LÖVE's core architecture, including its module system, initialization flow, and how components interact. For detailed information about specific subsystems, please refer to their respective pages such as [Graphics System](#2) or [Physics System](#3).

## Overall Design

LÖVE is designed as a modular game framework built around a core that exposes functionality to Lua. The framework follows a module-based architecture where different subsystems handle specific aspects of game development such as graphics, audio, and input. These modules can be loaded independently and communicate through well-defined interfaces.

```mermaid
graph TD
    subgraph "Core Architecture"
        LuaVM["Lua Virtual Machine"]
        LoveCore["LÖVE Core"]
        LoveModules["LÖVE Modules"]
        TypeSystem["Type System"]
        ObjRegistry["Object Registry"]
        EventLoop["Event Loop"]
    end

    Game["Lua Game Code"] --> LuaVM
    LuaVM <--> LoveCore
    LoveCore <--> LoveModules
    LoveCore <--> TypeSystem
    TypeSystem <--> ObjRegistry
    LoveCore <--> EventLoop
    
    subgraph "Platform Layer"
        SDL["SDL"]
        OpenGL["OpenGL/Metal/Vulkan"]
        OpenAL["OpenAL"]
        PhysFS["PhysFS"]
    end
    
    LoveModules --> SDL
    LoveModules --> OpenGL
    LoveModules --> OpenAL
    LoveModules --> PhysFS
```

Sources: [src/love.cpp:304-336](), [src/modules/love/love.cpp:535-574](), [src/common/runtime.cpp:46-87]()

## Core Components

LÖVE's architecture is composed of several core components:

1. **Entry Point**: The main function initializes systems and starts the boot process
2. **Lua VM**: The Lua virtual machine that executes game code
3. **Module System**: Provides functionality through distinct modules (graphics, audio, etc.)
4. **Type System**: Manages types and type information for objects
5. **Event Loop**: Processes events and maintains the game loop

### Entry Point and Boot Process

The LÖVE boot process is handled in several stages:

```mermaid
sequenceDiagram
    participant main as "main()"
    participant runlove as "runlove()"
    participant lua as "Lua State"
    participant boot as "love.boot()"
    participant init as "love.init()"
    participant run as "love.run()"
    participant game as "Game Code"

    main->>runlove: Start application
    runlove->>lua: Create Lua state
    runlove->>lua: Load core modules
    lua->>boot: Execute boot.lua
    boot->>init: Initialize framework
    init->>lua: Load conf.lua (if present)
    init->>lua: Configure modules
    init->>lua: Load main.lua
    init->>run: Start game loop
    run->>game: Call love.load()
    loop Game Loop
        run->>game: Call love.update(dt)
        run->>game: Call love.draw()
    end
```

Sources: [src/love.cpp:168-303](), [src/modules/love/boot.lua:43-157](), [src/modules/love/boot.lua:159-475]()

## Module System

LÖVE's functionality is distributed across multiple specialized modules. Each module consists of a C++ implementation with Lua bindings.

### Module Registration

Modules are registered during initialization and made available to the Lua environment:

```mermaid
graph TD
    subgraph "Module Registration"
        luaopen_love["luaopen_love()"]
        luax_register_module["luax_register_module()"]
        lua_registry["Lua Registry"]
    end

    luaopen_love --> |"Register each module"| luax_register_module
    luax_register_module --> |"Store module pointers"| lua_registry
    lua_registry --> |"Make available as"| love_table["love.{module}"]
    
    subgraph "Core Modules"
        graphics["love.graphics"]
        audio["love.audio"]
        physics["love.physics"]
        window["love.window"]
        filesystem["love.filesystem"]
        event["love.event"]
        other["..."]
    end
    
    love_table --> graphics
    love_table --> audio
    love_table --> physics
    love_table --> window
    love_table --> filesystem
    love_table --> event
    love_table --> other
```

Sources: [src/modules/love/love.cpp:182-249](), [src/common/runtime.cpp:434-476]()

### Module Interaction Example

Here's how modules typically interact during a game's execution:

```mermaid
sequenceDiagram
    participant game as "Game Code"
    participant event as "love.event"
    participant window as "love.window"
    participant graphics as "love.graphics"
    participant audio as "love.audio"
    
    game->>window: setMode(800, 600)
    window->>window: setWindow()
    window-->>game: Success response
    
    game->>graphics: newImage("image.png")
    graphics->>filesystem: Read file
    filesystem-->>graphics: File data
    graphics-->>game: Image object
    
    loop Event Loop
        event->>event: pump()
        event-->>game: Events (keyboard, mouse, etc.)
        game->>audio: play(sound)
        game->>graphics: draw(image, x, y)
        graphics->>window: swapBuffers()
    end
```

Sources: [src/modules/window/wrap_Window.cpp:130-151](), [src/modules/event/sdl/Event.cpp:126-183]()

## Type System and Object Management

LÖVE uses a custom type system to manage C++ objects exposed to Lua and ensure proper memory management.

### Type System

The type system provides runtime type information and inheritance relationships:

```mermaid
classDiagram
    class Type {
        +const char* name
        +Type* parent
        +uint32 id
        +bool inited
        +bitset<MAX_TYPES> bits
        +init()
        +getId()
        +getName()
        +isa(Type)
    }
    
    class Object {
        +int retain()
        +int release()
        +int getReferenceCount()
    }
    
    class Proxy {
        +Object* object
        +Type* type
    }
    
    Type -- Proxy : references
    Object <|-- Module : inherits
    Module <|-- Graphics : inherits
    Module <|-- Audio : inherits
    Module <|-- Physics : inherits
    Proxy o-- Object : contains reference
```

Sources: [src/common/types.h:32-69](), [src/common/types.cpp:31-78](), [src/common/runtime.cpp:46-88]()

### Object Lifecycle

Objects are managed using reference counting and a registry system:

```mermaid
flowchart TD
    create["Create C++ Object"]
    push["Push to Lua (luax_pushtype)"]
    registry["Registry _loveobjects[object]"]
    use["Lua uses object"]
    release["Lua releases object (GC)"]
    destroy["Delete C++ object"]
    
    create --> push
    push --> |"Store reference"| registry
    push --> use
    use --> release
    release --> |"If refcount = 0"| destroy
    registry -.-> |"Weak reference"| push
```

Sources: [src/common/runtime.cpp:634-692](), [src/common/runtime.cpp:46-55](), [src/common/runtime.cpp:170-197]()

## Lua Integration

LÖVE extensively integrates with Lua to provide a user-friendly API for game development.

### C++ to Lua Binding

The framework uses a custom system to expose C++ functionality to Lua:

```mermaid
graph TD
    subgraph "C++ to Lua Binding"
        register["luax_register_module()"]
        preload["luax_preload()"]
        wrapper["Wrapper Functions (w_*)"]
        method["C++ Method"]
    end
    
    register --> |"Register module"| love_table["love.{module}"]
    preload --> |"Make available via require"| lua_require["require()"]
    love_table --> |"Contains"| wrapper
    wrapper --> |"Converts arguments"| method
    wrapper --> |"Converts return values"| lua_return["Lua return values"]
    
    subgraph "Example"
        w_set_mode["w_setMode()"]
        setWindow["Window::setWindow()"]
    end
    
    w_set_mode --> |"Parse arguments"| setWindow
    setWindow --> |"Convert to Lua boolean"| success["true/false"]
```

Sources: [src/modules/window/wrap_Window.cpp:130-151](), [src/common/runtime.cpp:434-476](), [src/common/runtime.cpp:634-692]()

## Event System and Game Loop

The event system is central to LÖVE's architecture, handling all user input and system events.

### Event Processing

Events flow from SDL through LÖVE's event system to Lua callbacks:

```mermaid
flowchart TD
    SDL["SDL Events"] --> pump["event:pump()"]
    pump --> convert["convert(SDL_Event)"]
    convert --> message["Event Message"]
    message --> push["push(message)"]
    push --> queue["Event Queue"]
    queue --> dispatch["callbacks.dispatch()"]
    dispatch --> handler["love.handlers[type]"]
    handler --> callback["love.{eventname}()"]
    
    subgraph "Example Flow"
        sdl_key["SDL_EVENT_KEY_DOWN"] --> key_convert["Convert to 'keypressed'"]
        key_convert --> key_msg["keypressed message"]
        key_msg --> key_handler["love.keypressed handler"]
        key_handler --> user_fn["User keypressed function"]
    end
```

Sources: [src/modules/event/sdl/Event.cpp:126-183](), [src/modules/event/sdl/Event.cpp:222-582](), [src/modules/love/callbacks.lua:27-212]()

### Main Loop

The main game loop coordinates updates and rendering:

```mermaid
flowchart TD
    run["love.run()"] --> load["love.load()"]
    load --> loop["Main Loop"]
    
    subgraph "Main Loop"
        event_poll["love.event.poll()"]
        update["love.update(dt)"]
        draw_setup["Graphics Setup"]
        draw["love.draw()"]
        swap["love.graphics.present()"]
        sleep["love.timer.sleep()"]
    end
    
    loop --> event_poll
    event_poll --> update
    update --> draw_setup
    draw_setup --> draw
    draw --> swap
    swap --> sleep
    sleep --> |"Next frame"| event_poll
    
    quit["love.quit()"] -.-> |"Exit requested"| return["Return from love.run()"]
```

Sources: [src/modules/love/boot.lua:475-612](), [src/modules/love/callbacks.lua:124-131]()

## Window Management and Rendering

LÖVE's window management system is responsible for creating and managing the game window, while the graphics system handles rendering.

### Window Creation and Management

```mermaid
flowchart TD
    setMode["window.setMode()"] --> setWindow["Window::setWindow()"]
    setWindow --> createWindow["SDL_CreateWindow()"]
    setWindow --> createContext["Create Graphics Context"]
    createContext --> gl["SDL_GL_CreateContext()"]
    createContext --> metal["SDL_Metal_CreateView()"]
    createContext --> vulkan["Vulkan Setup"]
    setWindow --> apply["Apply Window Settings"]
    apply --> setupGraphics["graphics:setMode()"]
    
    subgraph "Window Settings"
        fullscreen["Fullscreen"]
        vsync["VSync"]
        resizable["Resizable"]
        borderless["Borderless"]
        msaa["MSAA"]
    end
    
    apply --> fullscreen & vsync & resizable & borderless & msaa
```

Sources: [src/modules/window/sdl/Window.cpp:480-691](), [src/modules/window/sdl/Window.cpp:287-453]()

### Graphics Backends

LÖVE supports multiple graphics backends, selected based on platform and configuration:

```mermaid
flowchart TD
    graphics["love.graphics"] --> backend["Graphics Backend"]
    backend --> opengl["OpenGL"]
    backend --> vulkan["Vulkan"]
    backend --> metal["Metal (Apple)"]
    
    subgraph "Platform Support"
        opengl --> |"All platforms"| all["Windows/macOS/Linux/iOS/Android"]
        vulkan --> |"Where supported"| vulkan_plat["Windows/Linux/Android"]
        metal --> |"Apple only"| apple["macOS/iOS"]
    end
```

Sources: [src/common/config.h:126-132](), [src/modules/window/sdl/Window.cpp:287-311]()

## Cross-Platform Architecture

LÖVE is designed to work across multiple platforms through abstraction layers:

```mermaid
graph TD
    subgraph "Platform-Independent Layer"
        api["LÖVE API"]
        modules["Module Interfaces"]
    end
    
    subgraph "Platform Adapters"
        sdl["SDL Adapter"]
        fs["Filesystem Adapter"]
        gl["Graphics Adapter"]
    end
    
    subgraph "Platform Libraries"
        sdl_lib["SDL Library"]
        opengl["OpenGL/OpenGL ES"]
        metal["Metal"]
        vulkan["Vulkan"]
        physfs["PhysFS"]
    end
    
    subgraph "Platforms"
        windows["Windows"]
        macos["macOS"]
        linux["Linux"]
        ios["iOS"]
        android["Android"]
    end
    
    api --> modules
    modules --> sdl & fs & gl
    
    sdl --> sdl_lib
    gl --> opengl & metal & vulkan
    fs --> physfs
    
    sdl_lib & opengl & physfs --> windows & macos & linux & ios & android
    metal --> macos & ios
    vulkan --> windows & linux & android
```

Sources: [src/common/config.h:24-53](), [src/common/config.h:126-132]()

## Boot and Initialization Flow

LÖVE's initialization process follows a specific sequence:

### Initialization Sequence

```mermaid
sequenceDiagram
    participant main as "main()"
    participant lua as "Lua VM"
    participant boot as "love.boot()"
    participant init as "love.init()"
    participant conf as "conf.lua"
    participant modules as "Modules"
    participant game as "main.lua"
    
    main->>lua: Initialize Lua VM
    main->>lua: Load core libraries
    lua->>boot: Call love.boot()
    boot->>boot: Parse arguments
    boot->>boot: Set up filesystem
    boot->>boot: Find game source
    boot->>init: Call love.init()
    init->>conf: Load if exists
    conf-->>init: Configuration
    init->>modules: Initialize modules
    init->>game: Load main.lua
    game-->>init: Game functions registered
    init->>lua: Start love.run()
```

Sources: [src/love.cpp:168-303](), [src/modules/love/boot.lua:43-157](), [src/modules/love/boot.lua:159-475]()

## Summary

LÖVE's architecture is designed around modularity, flexibility, and ease of use. The engine's core provides a solid foundation for module interaction, while platform-specific implementations handle the details of different operating systems. The Lua integration allows for rapid game development with a clean API, while the C++ backend ensures performance and broad platform support.

This multi-layered design enables LÖVE to maintain simplicity at the API level while handling complex cross-platform considerations under the hood. The modular nature also allows the framework to evolve and add new features without disrupting existing functionality.

---

# Page: Module System

# Module System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- extra/windows/love.rc
- platform/unix/love.6
- platform/xcode/ios/love-ios.plist
- platform/xcode/liblove.xcodeproj/project.pbxproj
- platform/xcode/love.xcodeproj/project.pbxproj
- platform/xcode/macosx/liblove-macosx.plist
- platform/xcode/macosx/love-macosx.plist
- readme-iOS.rtf
- readme.md
- src/common/config.h
- src/common/runtime.cpp
- src/common/runtime.h
- src/common/types.cpp
- src/common/types.h
- src/common/version.h
- src/love.cpp
- src/modules/event/sdl/Event.cpp
- src/modules/love/boot.lua
- src/modules/love/callbacks.lua
- src/modules/love/love.cpp
- src/modules/window/Window.cpp
- src/modules/window/Window.h
- src/modules/window/sdl/Window.cpp
- src/modules/window/sdl/Window.h
- src/modules/window/wrap_Window.cpp
- src/modules/window/wrap_Window.h

</details>



The LÖVE module system provides the architectural foundation for organizing and accessing the engine's various subsystems. This page explains how modules are structured, loaded, and interact with each other within the LÖVE framework.

For information about specific modules' functionality, please see their respective documentation pages.

## Overview

The module system in LÖVE follows a clean separation between abstract interfaces and concrete implementations. It provides a consistent way to access functionality across different platforms while allowing platform-specific implementations.

Each module in LÖVE (such as graphics, audio, window) is implemented as a C++ class that inherits from a common base Module class. These modules are then exposed to Lua, allowing game developers to interact with them through a simple API.

```mermaid
graph TD
    subgraph "LÖVE Module System"
        Module["Base Module Class"] --> WindowModule["love.window Module"]
        Module --> GraphicsModule["love.graphics Module"]
        Module --> AudioModule["love.audio Module"] 
        Module --> PhysicsModule["love.physics Module"]
        Module --> FileSystemModule["love.filesystem Module"]
        Module --> EventModule["love.event Module"]
        Module --> OtherModules["Other Modules..."]
    end

    subgraph "Lua Game Code"
        LuaCode["Game Logic"] --> |"Uses"| LoveFunctions["love.x functions"]
    end

    LoveFunctions --> |"Calls"| WindowModule & GraphicsModule & AudioModule & PhysicsModule & FileSystemModule & EventModule & OtherModules
```

Sources: [src/common/runtime.cpp:433-477](). [CMakeLists.txt:243-772](). [src/modules/love/love.cpp:182-249]()

## Module Architecture

### Base Module Class

All LÖVE modules inherit from the `Module` base class, which defines common functionality and provides the foundation for module registration and retrieval.

### Module Registration

Modules are registered with the system during initialization. This registration process makes the modules available to both the C++ core and to Lua code. The registration happens in two parts:

1. C++ registration: The module instance is stored in an internal registry
2. Lua registration: The module's functions are exposed to Lua

```mermaid
sequenceDiagram
    participant LoveEngine as "LÖVE Engine"
    participant Registry as "Module Registry"
    participant LuaState as "Lua State"
    participant ModuleInstance as "Module Instance"
    
    LoveEngine->>ModuleInstance: Create module
    LoveEngine->>Registry: Register module (Module::M_TYPE)
    LoveEngine->>LuaState: Create module table (love.modulename)
    LoveEngine->>ModuleInstance: Get functions
    ModuleInstance-->>LoveEngine: Return function list
    LoveEngine->>LuaState: Register functions in module table
    LoveEngine->>ModuleInstance: Get types
    ModuleInstance-->>LoveEngine: Return type list
    LoveEngine->>LuaState: Register types in module table
```

Sources: [src/common/runtime.cpp:434-476](). [src/modules/love/love.cpp:182-249]()

### Module Retrieval

Modules can be retrieved by other parts of the engine using the `Module::getInstance<T>` template function, which returns a reference to the module of the specified type. This is how modules interact with each other and share functionality.

For example, the Window module needs access to the Graphics module to set the graphics context, and it does this by retrieving the Graphics module instance.

```cpp
// Example of how modules are retrieved
graphics.set(Module::getInstance<graphics::Graphics>(Module::M_GRAPHICS));
```

Sources: [src/modules/window/sdl/Window.cpp:481-483]()

## Module Structure

LÖVE modules follow a consistent structure that separates abstract interfaces from concrete implementations:

```mermaid
graph TD
    subgraph "Module Structure"
        Interface["Abstract Interface"]
        Implementations["Platform-Specific Implementations"]
        Interface --> Implementations
        Implementations --> SDL["SDL Implementation"]
        Implementations --> OpenGL["OpenGL Implementation"]
        Implementations --> Metal["Metal Implementation"] 
        Implementations --> Null["Null Implementation"]
        
        WrapperFunctions["Lua Wrapper Functions"]
        Interface --> WrapperFunctions
    end
```

Sources: [CMakeLists.txt:326-382](). [CMakeLists.txt:647-709]()

### Root Module

The root module defines the abstract interface and common functionality shared by all implementations. It includes:

- Public API that game developers interact with
- Abstract methods that must be implemented by platform-specific modules
- Common utility functions and shared resources

### Platform-Specific Implementations

Each module typically has one or more platform-specific implementations:

- **SDL implementations**: For cross-platform functionality
- **OpenGL/Vulkan/Metal implementations**: For graphics-related modules
- **OpenAL implementations**: For audio-related modules
- **Null implementations**: Fallback implementations for platforms that don't support certain features

For example, the audio module has both an OpenAL implementation for platforms that support OpenAL and a null implementation for platforms that don't support audio playback.

```mermaid
classDiagram
    class Module {
        +getName()
        +getType()
        +static getInstance<T>()
    }
    
    class WindowModule {
        +setWindow()
        +getWindow()
        +setFullscreen()
        +abstract setGraphics()
    }
    
    class SDLWindowImpl {
        +setWindow()
        +getWindow()
        +setFullscreen()
        +setGraphics()
    }
    
    Module <|-- WindowModule
    WindowModule <|-- SDLWindowImpl
```

Sources: [src/modules/window/Window.h:54-178](). [src/modules/window/sdl/Window.h:39-194]()

## Lua Integration

One of the key aspects of the LÖVE module system is how it exposes C++ functionality to Lua. This happens through a wrapper system that:

1. Registers module functions with Lua
2. Handles conversion between Lua and C++ data types
3. Manages object lifetimes between Lua and C++

### Module Registration with Lua

When a module is registered, its functions and types are exposed to Lua through wrapper functions:

```mermaid
graph TD
    subgraph "C++ Module"
        ModuleClass["Module Class"] --> NativeFunctions["Native Functions"]
    end
    
    subgraph "Lua Wrapper"
        WrapFunctions["wrap_ModuleName.cpp"] --> WrapperFunctions["w_functionName()"]
    end
    
    subgraph "Lua Environment"
        LoveTable["love Table"] --> ModuleTable["love.modulename Table"]
        ModuleTable --> ExposedFunctions["Lua Functions"]
    end
    
    NativeFunctions --> |"Wrapped by"| WrapperFunctions
    WrapperFunctions --> |"Exposed as"| ExposedFunctions
```

Sources: [src/modules/window/wrap_Window.cpp:32-53](). [src/modules/window/wrap_Window.cpp:129-382](). [src/common/runtime.cpp:434-476]()

### Object Wrapping

C++ objects are wrapped and exposed to Lua using a proxy system. This allows Lua code to interact with C++ objects while providing proper memory management:

```mermaid
graph TD
    subgraph "C++ Object System"
        CppObject["C++ Object"] --> Type["Type Information"]
    end
    
    subgraph "Lua Proxy System"
        Proxy["Proxy Userdata"] --> |"References"| CppObject
        Proxy --> |"References"| Type
        Proxy --> Methods["Methods"]
        Methods --> TypeMethod["type()"]
        Methods --> TypeOfMethod["typeOf()"]
        Methods --> ReleaseMethod["release()"]
    end
    
    subgraph "Lua Game Code"
        LuaCode["Game Code"] --> |"Uses"| Proxy
    end
```

Sources: [src/common/runtime.cpp:519-558](). [src/common/runtime.cpp:46-87]()

## Module Initialization

The LÖVE module system follows a specific initialization process during startup:

1. **LÖVE Engine Startup**: The engine begins initialization
2. **Module Registration**: Core modules are registered with the system
3. **Dependency Resolution**: Module dependencies are resolved
4. **Lua Registration**: Modules are exposed to Lua
5. **Game Code Execution**: Game code begins executing and can access modules

```mermaid
sequenceDiagram
    participant Engine as "LÖVE Engine"
    participant Lua as "Lua State"
    participant Registry as "Module Registry"
    participant Modules as "LÖVE Modules"
    participant Game as "Game Code"
    
    Engine->>Lua: Initialize Lua state
    Engine->>Modules: Initialize modules
    Modules->>Registry: Register with registry
    Modules->>Lua: Register with Lua state
    Lua->>Game: Execute game code
    Game->>Modules: Access module functionality
```

Sources: [src/love.cpp:167-303](). [src/modules/love/love.cpp:109-173](). [src/modules/love/boot.lua:43-100]()

## Available Modules

LÖVE provides a wide range of modules for different functionality:

| Module | Purpose | Key Dependencies |
|--------|---------|------------------|
| **love.window** | Window management | SDL |
| **love.graphics** | Rendering graphics | Window, OpenGL/Metal/Vulkan |
| **love.audio** | Audio playback | OpenAL |
| **love.physics** | Physics simulation | Box2D |
| **love.filesystem** | File I/O operations | PhysFS |
| **love.event** | Event handling | SDL |
| **love.keyboard** | Keyboard input | SDL |
| **love.mouse** | Mouse input | SDL |
| **love.joystick** | Joystick/gamepad input | SDL |
| **love.touch** | Touch input | SDL |
| **love.timer** | Time-related functions | SDL |
| **love.math** | Mathematical operations | - |
| **love.image** | Image loading/manipulation | - |
| **love.font** | Font loading/rendering | FreeType, Harfbuzz |
| **love.video** | Video playback | Theora |
| **love.sound** | Sound loading | - |
| **love.system** | System information | - |
| **love.thread** | Threading | - |
| **love.data** | Data manipulation | - |

Sources: [CMakeLists.txt:326-770](). [src/modules/love/love.cpp:182-249]()

## Module Dependencies

Modules often depend on each other for functionality. For example:

- Graphics depends on Window for the rendering context
- Physics depends on Graphics for debug drawing
- Many modules depend on Filesystem for resource loading

```mermaid
graph TD
    Window["love.window"] --> |"GL Context"| Graphics["love.graphics"]
    
    Graphics --> |"Drawing"| Physics["love.physics"]
    
    Filesystem["love.filesystem"] --> |"Resources"| Graphics
    Filesystem --> |"Resources"| Audio["love.audio"]
    Filesystem --> |"Resources"| Font["love.font"]
    
    Event["love.event"] --> |"Input"| Keyboard["love.keyboard"]
    Event --> |"Input"| Mouse["love.mouse"]
    Event --> |"Input"| Joystick["love.joystick"]
    
    Timer["love.timer"] --> |"Timing"| Graphics
    
    Graphics --> |"Rendering"| Font
    Graphics --> |"Rendering"| Image["love.image"]
```

Sources: [src/modules/window/sdl/Window.cpp:481-483](). [src/modules/window/sdl/Window.cpp:112-115]()

## Module Access in Lua

Game developers access LÖVE modules through the global `love` table in Lua:

```lua
-- Example of using LÖVE modules in Lua
love.graphics.setColor(1, 1, 1)
love.graphics.rectangle("fill", 100, 100, 200, 200)

love.audio.newSource("sound.wav", "static"):play()

if love.keyboard.isDown("escape") then
    love.event.quit()
end
```

Internally, when a function like `love.graphics.rectangle` is called, the following happens:

1. Lua looks up the function in the `love.graphics` table
2. The wrapper function `w_rectangle` is called
3. `w_rectangle` retrieves the Graphics module using `Module::getInstance<Graphics>`
4. The wrapper function converts Lua arguments to C++ types
5. The wrapper calls the C++ implementation of `rectangle`
6. Any return values are converted back to Lua types

Sources: [src/modules/window/wrap_Window.cpp:32-53](). [src/modules/window/wrap_Window.cpp:129-382]()

## Module Implementation Flow

When implementing a new module or extending an existing one, the following flow is typically followed:

```mermaid
flowchart TD
    A["Create abstract module interface"] --> B["Implement platform-specific versions"]
    B --> C["Create Lua wrapper functions"]
    C --> D["Register module with LÖVE"]
    D --> E["Register module's types"]
    E --> F["Test module functionality"]
```

Sources: [CMakeLists.txt:326-382](). [src/modules/window/wrap_Window.cpp:32-53]()

## Conclusion

The LÖVE module system provides a flexible and extensible architecture that allows the engine to run on multiple platforms while presenting a consistent API to game developers. By understanding how modules are structured and interact, developers can better utilize the full potential of the LÖVE framework and potentially extend it with custom functionality.

---

# Page: Graphics System

# Graphics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/Graphics.cpp
- src/modules/graphics/Graphics.h
- src/modules/graphics/Texture.cpp
- src/modules/graphics/Texture.h
- src/modules/graphics/metal/Buffer.h
- src/modules/graphics/metal/Buffer.mm
- src/modules/graphics/metal/Graphics.h
- src/modules/graphics/metal/Graphics.mm
- src/modules/graphics/metal/Metal.h
- src/modules/graphics/metal/Metal.mm
- src/modules/graphics/metal/Shader.h
- src/modules/graphics/metal/Shader.mm
- src/modules/graphics/metal/ShaderStage.h
- src/modules/graphics/metal/ShaderStage.mm
- src/modules/graphics/metal/Texture.h
- src/modules/graphics/metal/Texture.mm
- src/modules/graphics/opengl/Graphics.cpp
- src/modules/graphics/opengl/Graphics.h
- src/modules/graphics/opengl/OpenGL.cpp
- src/modules/graphics/opengl/OpenGL.h
- src/modules/graphics/opengl/Texture.cpp
- src/modules/graphics/opengl/Texture.h
- src/modules/graphics/vulkan/Buffer.cpp
- src/modules/graphics/vulkan/Buffer.h
- src/modules/graphics/vulkan/Graphics.cpp
- src/modules/graphics/vulkan/Graphics.h
- src/modules/graphics/vulkan/Shader.cpp
- src/modules/graphics/vulkan/Shader.h
- src/modules/graphics/vulkan/ShaderStage.cpp
- src/modules/graphics/vulkan/ShaderStage.h
- src/modules/graphics/vulkan/StreamBuffer.cpp
- src/modules/graphics/vulkan/StreamBuffer.h
- src/modules/graphics/vulkan/Texture.cpp
- src/modules/graphics/vulkan/Texture.h
- src/modules/graphics/vulkan/Vulkan.cpp
- src/modules/graphics/vulkan/Vulkan.h
- src/modules/graphics/wrap_Graphics.cpp

</details>



The LÖVE Graphics System is a modular, cross-platform rendering architecture that provides a unified interface for 2D graphics rendering across multiple hardware backends. This document describes the architecture, components, and rendering pipeline of the graphics system.

For information about specific graphics functions and Lua API, see [Graphics API](#1). For information about specific rendering features like shaders, see [Shader System](#2.5).

## Architecture Overview

The Graphics System is designed using an abstraction layer pattern that allows multiple rendering backends to be used without changing the API exposed to game developers. The system provides hardware-accelerated 2D rendering with advanced features like custom shaders, framebuffer objects, instanced rendering, and compute capabilities.

```mermaid
graph TD
    subgraph "Game Code"
        LuaGame["Lua Game Code"]
    end

    subgraph "Graphics Module Interface"
        GraphicsModule["love.graphics Module"]
        AbstractGraphics["Graphics Abstract Class"]
    end

    subgraph "Graphics Backend Implementations"
        OpenGLBackend["OpenGL Graphics"]
        VulkanBackend["Vulkan Graphics"]
        MetalBackend["Metal Graphics"]
    end

    subgraph "GPU Hardware"
        GPUHardware["GPU"]
    end

    LuaGame --> GraphicsModule
    GraphicsModule --> AbstractGraphics
    AbstractGraphics --> OpenGLBackend & VulkanBackend & MetalBackend
    OpenGLBackend & VulkanBackend & MetalBackend --> GPUHardware
```

Sources:
- src/modules/graphics/Graphics.h:115-448
- src/modules/graphics/Graphics.cpp:109-195
- src/modules/graphics/opengl/Graphics.h:52-177
- src/modules/graphics/vulkan/Graphics.h:227-415
- src/modules/graphics/metal/Graphics.h:39-48

### Backend Selection System

The Graphics module attempts to initialize rendering backends in order of preference. The system includes a configurable priority list, with sensible defaults for each platform.

```mermaid
flowchart TD
    Start["Graphics Initialization"]
    CheckExisting["Check for Existing Instance"]
    TryBackends["Try Backends in Priority Order"]
    BackendSuccess["Backend Successfully Initialized"]
    BackendFail["Backend Initialization Failed"]
    Return["Return Graphics Instance"]
    
    Start --> CheckExisting
    CheckExisting -->|"Instance exists"| Return
    CheckExisting -->|"No instance"| TryBackends
    TryBackends -->|"Try Metal"| BackendResult
    TryBackends -->|"Try Vulkan"| BackendResult
    TryBackends -->|"Try OpenGL"| BackendResult
    
    subgraph BackendResult["Backend Results"]
        BackendSuccess
        BackendFail
    end
    
    BackendSuccess --> Return
    BackendFail -->|"Try next"| TryBackends
```

Sources:
- src/modules/graphics/Graphics.cpp:116-142
- src/modules/graphics/Graphics.cpp:163-193

## Core Graphics Abstractions

The Graphics system is built around several key abstractions that handle various aspects of rendering:

### Graphics Resources and State Management

```mermaid
classDiagram
    class Graphics {
        +DisplayState currentState
        +std::vector~DisplayState~ states
        +capabilities: Capabilities
        +Matrix4 transformStack[]
        +reset()
        +push(StackType)
        +pop(StackType)
        +setRenderTarget(RenderTargets)
        +setShader(Shader*)
        +clear()
        +present()
        +draw(DrawCommand)
    }
    
    class DisplayState {
        +BlendState blend
        +ColorMask colorMask
        +Colorf color
        +StencilState stencil
        +bool depthWrite
        +CompareMode depthTest
        +float lineWidth
        +float pointSize
        +LineStyle lineStyle
        +bool wireframe
        +Winding winding
        +RenderTargetsStrongRef renderTargets
    }
    
    class Resource {
        #Graphics* graphics
        +setDebugName(string)
        +getHandle()
    }
    
    Graphics "1" *-- "n" DisplayState : manages
    Resource "n" --o "1" Graphics : created by
    
    Resource <|-- Texture
    Resource <|-- Buffer
    Resource <|-- Shader
```

Sources:
- src/modules/graphics/Graphics.h:195-223
- src/modules/graphics/Graphics.h:433-450
- src/modules/graphics/Graphics.cpp:195-223

## Rendering Pipeline

The Graphics system's rendering pipeline transforms drawing commands from Lua into GPU operations. The system supports both immediate drawing and batched operations for efficiency.

```mermaid
flowchart TD
    subgraph "Drawing Command Flow"
        LuaCode["Lua Game Code \n(love.graphics.draw)"]
        GraphicsModule["Graphics Module"]
        DrawCommands["Draw Commands \n(vertices, indices, textures)"]
        BatchSystem["Batching System \n(combines compatible draws)"]
        Backend["Backend Specific Code \n(OpenGL/Vulkan/Metal)"]
        GPUSubmission["GPU Command Submission"]
        
        LuaCode --> GraphicsModule
        GraphicsModule --> DrawCommands
        DrawCommands --> BatchCheck{"Can be batched?"}
        BatchCheck -->|"Yes"| BatchSystem
        BatchCheck -->|"No"| Backend
        BatchSystem -->|"Batch full or flush"| Backend
        Backend --> GPUSubmission
    end
```

Sources:
- src/modules/graphics/Graphics.h:235-309
- src/modules/graphics/opengl/Graphics.cpp:568-696
- src/modules/graphics/vulkan/Graphics.cpp:902-979

### Render Target Management

The graphics system treats both the screen and offscreen textures (canvases) as render targets. Switching between render targets is handled through a unified pipeline:

```mermaid
flowchart TD
    GameCode["Game Code"]
    SetCanvas["setCanvas(texture)"]
    Clear["clear()"]
    Draw["draw() commands"]
    Present["present()"]
    
    GameCode --> SetCanvas
    SetCanvas --> Clear
    Clear --> Draw
    Draw --> Present
    
    subgraph "Backend Implementation"
        SetRenderTargets["setRenderTargetsInternal()"]
        ConfigurePipeline["Configure Render Pipeline"]
        BeginRenderPass["Begin Render Pass"]
        EndRenderPass["End Render Pass"]
        SubmitCommands["Submit GPU Commands"]
    end
    
    SetCanvas --> SetRenderTargets
    SetRenderTargets --> ConfigurePipeline
    ConfigurePipeline --> BeginRenderPass
    Clear --> BeginRenderPass
    Present --> EndRenderPass --> SubmitCommands
```

Sources:
- src/modules/graphics/Graphics.h:398-448
- src/modules/graphics/opengl/Graphics.cpp:760-799
- src/modules/graphics/vulkan/Graphics.cpp:353-356
- src/modules/graphics/vulkan/Graphics.cpp:554-602

## Texture System

Textures are one of the core resources in the graphics system. They represent 2D images, texture arrays, cubemaps, and render targets (canvas objects).

```mermaid
classDiagram
    class Texture {
        +TextureType type
        +PixelFormat format
        +int width, height
        +int mipmapCount
        +bool renderTarget
        +bool readable
        +SamplerState samplerState
        +setSamplerState(SamplerState)
        +replacePixels(void*, size_t, int, int, Rect)
        +generateMipmaps()
        +getPixelWidth(), getPixelHeight()
    }
    
    class SamplerState {
        +FilterMode minFilter
        +FilterMode magFilter
        +MipmapFilterMode mipmapFilter
        +WrapMode wrapU, wrapV, wrapW
        +int maxAnisotropy
        +float minLod, maxLod, lodBias
        +Optional~CompareMode~ depthSampleMode
    }
    
    class TextureBackend {
        #handleInitialization()
        #memoryUsage()
        #getHandle()
        #getRenderTargetHandle()
    }
    
    Texture --> SamplerState : uses
    Texture <|-- TextureBackend : implemented by
    TextureBackend <|-- OpenGLTexture
    TextureBackend <|-- VulkanTexture
    TextureBackend <|-- MetalTexture
```

Sources:
- src/modules/graphics/Texture.h:96-242
- src/modules/graphics/Texture.cpp:36-62
- src/modules/graphics/opengl/Texture.cpp:70-145
- src/modules/graphics/vulkan/Texture.cpp:36-136

## Shader System

The shader system provides a unified interface for hardware-accelerated programmable rendering. Shaders consist of multiple shader stages (vertex, pixel, compute) that are compiled and linked together.

```mermaid
flowchart TD
    ShaderSource["Shader Source Code"]
    
    subgraph "Shader Compilation"
        Parse["Parse Source Info"]
        ExtractCode["Extract Shader Stage Code"]
        Preprocess["Preprocess Code"]
        Compile["Compile to Backend Format"]
    end
    
    subgraph "Backend Implementations"
        GLSLtoSPIRV["GLSL → SPIRV"]
        SPIRVtoBackend["SPIRV → Backend Format"]
        GLSLtoGLSL["GLSL → GLSL (OpenGL)"]
        SPIRVtoMSL["SPIRV → MSL (Metal)"]
    end
    
    ShaderSource --> Parse
    Parse --> ExtractCode
    ExtractCode --> Preprocess
    Preprocess --> Compile
    
    Compile --> GLSLtoGLSL
    Compile --> GLSLtoSPIRV
    GLSLtoSPIRV --> SPIRVtoBackend
    SPIRVtoBackend --> SPIRVtoMSL
```

Sources:
- src/modules/graphics/Shader.h
- src/modules/graphics/ShaderStage.h
- src/modules/graphics/vulkan/Shader.cpp:41-165
- src/modules/graphics/metal/Shader.mm:44-135

## Buffer System

Buffers are used to store vertex data, index data, uniform data, and other GPU-accessible memory.

```mermaid
classDiagram
    class Buffer {
        +Settings settings
        +size_t size
        +map() : void*
        +unmap()
        +fill(void*, size_t, size_t)
        +copyFrom(Buffer*, size_t, size_t, size_t)
        +setIndexBuffer(bool)
    }
    
    class BufferSettings {
        +BufferUsageFlags usage
        +BufferDataUsage dataUsage
        +bool zeroInitialize
    }
    
    class StreamBuffer {
        -Buffer* buffer
        -size_t size
        -size_t mappedOffset
        -size_t frameIndex
        +map(size_t) : void*
        +unmap(size_t)
        +nextFrame()
    }
    
    Buffer --> BufferSettings : configured by
    StreamBuffer --> Buffer : uses
```

Sources:
- src/modules/graphics/Buffer.h
- src/modules/graphics/opengl/Buffer.h
- src/modules/graphics/vulkan/Buffer.h:19-63
- src/modules/graphics/vulkan/StreamBuffer.h:19-39

## Graphics Pipeline Construction

Each backend implements its own graphics pipeline construction system to manage rendering state.

### OpenGL Pipeline

The OpenGL backend maintains state through global OpenGL context states:

```mermaid
flowchart LR
    State["Graphics State"] --> StateSync["State Synchronization"]
    StateSync --> GLState["OpenGL Context State"]
    GLState --> DrawCommand["Issue Draw Command"]
    
    subgraph "OpenGL State Components"
        Blend["Blend State"]
        Depth["Depth/Stencil State"]
        Viewport["Viewport/Scissor"]
        CullFace["Face Culling"]
        Shaders["Active Shader"]
        Textures["Bound Textures"]
        Buffers["Vertex/Index Buffers"]
    end
    
    StateSync --> Blend & Depth & Viewport & CullFace & Shaders & Textures & Buffers
```

Sources:
- src/modules/graphics/opengl/OpenGL.h:62-1013
- src/modules/graphics/opengl/OpenGL.cpp:129-347

### Vulkan Pipeline

The Vulkan backend creates explicit pipeline objects that encapsulate rendering state:

```mermaid
flowchart TD
    subgraph "Vulkan Pipeline Components"
        PipelineConfig["Pipeline Configuration"]
        VertexInput["Vertex Input State"]
        InputAssembly["Input Assembly State"]
        Viewport["Viewport State"]
        Rasterization["Rasterization State"]
        Multisample["Multisample State"]
        DepthStencil["Depth/Stencil State"]
        ColorBlend["Color Blend State"]
        DynamicState["Dynamic State"]
        PipelineLayout["Pipeline Layout"]
        RenderPass["Render Pass"]
    end
    
    PipelineConfig --> VkPipeline["VkPipeline Object"]
    VertexInput & InputAssembly & Viewport & Rasterization & Multisample & DepthStencil & ColorBlend & DynamicState & PipelineLayout & RenderPass --> PipelineConfig
    
    VkPipeline --> CmdBindPipeline["vkCmdBindPipeline()"]
    CmdBindPipeline --> DrawCall["vkCmdDraw/vkCmdDrawIndexed"]
```

Sources:
- src/modules/graphics/vulkan/Graphics.cpp:288-348
- src/modules/graphics/vulkan/Shader.h:49-173

## Advanced Features

### Compute Shaders

The graphics system supports compute shaders for general-purpose GPU computation:

```mermaid
flowchart TD
    ComputeShader["Compute Shader Creation"]
    DispatchCommand["dispatch(shader, x, y, z)"]
    IndirectDispatch["dispatch(shader, indirectBuffer)"]
    
    subgraph "Implementation"
        BindPipeline["Bind Compute Pipeline"]
        BindResources["Bind Resources"]
        IssueDispatch["Issue Dispatch Command"]
        MemoryBarriers["Set Memory Barriers"]
    end
    
    ComputeShader --> DispatchCommand
    ComputeShader --> IndirectDispatch
    DispatchCommand & IndirectDispatch --> BindPipeline --> BindResources --> IssueDispatch --> MemoryBarriers
```

Sources:
- src/modules/graphics/Graphics.cpp:432-444
- src/modules/graphics/opengl/Graphics.cpp:458-565
- src/modules/graphics/vulkan/Graphics.cpp:298-302

### Graphics Readback

The system provides functionality to read data back from the GPU:

```mermaid
flowchart LR
    ReadbackBuffer["readbackBuffer()"]
    ReadbackTexture["readbackTexture()"]
    
    subgraph "Methods"
        Immediate["Immediate Readback"]
        Async["Asynchronous Readback"]
    end
    
    ReadbackBuffer & ReadbackTexture --> Immediate & Async
    
    Immediate --> WaitForCompletion["Wait for GPU Completion"]
    Async --> QueueReadback["Queue Readback Request"]
    QueueReadback --> CallbackLater["Process in Future Frame"]
```

Sources:
- src/modules/graphics/Graphics.cpp:474-512
- src/modules/graphics/GraphicsReadback.h

## Multi-Backend Design

The graphics system's multi-backend design allows LÖVE to work across different platforms and APIs while maintaining a consistent interface for games.

```mermaid
classDiagram
    class Graphics {
        <<abstract>>
        +createInstance()
        +newTexture()
        +newShader()
        +newBuffer()
        +draw()
        +present()
    }
    
    class OpenGLGraphics {
        -OpenGL gl
        -GLuint mainVAO
        +draw()
        +present()
    }
    
    class VulkanGraphics {
        -VkDevice device
        -VkPhysicalDevice physicalDevice
        -VkSwapchainKHR swapChain
        +draw()
        +present()
    }
    
    class MetalGraphics {
        -id<MTLDevice> device
        -id<MTLCommandQueue> commandQueue
        +draw()
        +present()
    }
    
    Graphics <|-- OpenGLGraphics
    Graphics <|-- VulkanGraphics
    Graphics <|-- MetalGraphics
```

Sources:
- src/modules/graphics/Graphics.cpp:109-193
- src/modules/graphics/opengl/Graphics.h:52-82
- src/modules/graphics/vulkan/Graphics.h:227-304
- src/modules/graphics/metal/Graphics.h:39-48

## Capabilities System

The graphics system provides a capabilities detection and reporting system that informs the game about hardware support for various features:

```mermaid
flowchart TD
    subgraph "Capabilities Structure"
        Features["Features Support \n(NPOT textures, shader features, etc.)"]
        Limits["System Limits \n(texture size, MSAA samples, etc.)"]
        TextureTypes["Supported Texture Types"]
    end
    
    Initialization["Backend Initialization"] --> DetectCapabilities["Detect Capabilities"]
    DetectCapabilities --> Features & Limits & TextureTypes
    Features & Limits & TextureTypes --> QueryAPI["Exposed via API"]
```

Sources:
- src/modules/graphics/Graphics.h:151-185
- src/modules/graphics/Graphics.h:207-212
- src/modules/graphics/opengl/OpenGL.cpp:383-450
- src/modules/graphics/vulkan/Graphics.cpp:764-799

## System Integration

The graphics system integrates with other LÖVE modules for complete functionality:

```mermaid
graph TD
    subgraph "LÖVE Modules"
        Graphics["Graphics Module"]
        Window["Window Module"]
        Image["Image Module"]
        Font["Font Module"]
        Filesystem["Filesystem Module"]
    end
    
    Window --"Window Creation\nInput Events"--> Graphics
    Image --"Image Loading\nData Conversion"--> Graphics
    Font --"Font Rendering"--> Graphics
    Filesystem --"Asset Loading"--> Graphics
    
    subgraph "External Libraries"
        SDL["SDL"]
        GLLib["OpenGL/GLAD"]
        Vulkan["Vulkan/VOLK"]
        Metal["Metal"]
    end
    
    Window --> SDL
    Graphics --> GLLib & Vulkan & Metal
    SDL --> GLLib & Vulkan & Metal
```

Sources:
- src/modules/graphics/Graphics.cpp:126-147
- src/modules/graphics/opengl/Graphics.cpp:135-146
- src/modules/graphics/vulkan/Graphics.cpp:95-146

## Conclusion

The LÖVE Graphics System provides a powerful abstraction layer over multiple graphics APIs (OpenGL, Vulkan, and Metal) with a consistent interface. This design allows games to run across different platforms while developers can work with a single, unified API. The system supports modern graphics features while maintaining backward compatibility with older hardware through its fallback pipeline.

---

# Page: Graphics Core Architecture

# Graphics Core Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/Buffer.cpp
- src/modules/graphics/Buffer.h
- src/modules/graphics/Graphics.cpp
- src/modules/graphics/Graphics.h
- src/modules/graphics/Texture.cpp
- src/modules/graphics/Texture.h
- src/modules/graphics/opengl/Buffer.cpp
- src/modules/graphics/opengl/Buffer.h
- src/modules/graphics/opengl/Graphics.cpp
- src/modules/graphics/opengl/Graphics.h
- src/modules/graphics/opengl/OpenGL.cpp
- src/modules/graphics/opengl/OpenGL.h
- src/modules/graphics/opengl/Texture.cpp
- src/modules/graphics/opengl/Texture.h
- src/modules/graphics/vertex.cpp
- src/modules/graphics/vertex.h
- src/modules/graphics/wrap_Graphics.cpp
- src/modules/graphics/wrap_Texture.cpp

</details>



This document explains the core architecture of the LÖVE graphics system, including its modular backend design, rendering pipeline, resource management, and state tracking system. For implementation details of specific backends, see [OpenGL Backend](#2.2), [Vulkan Backend](#2.3), or [Metal Backend](#2.4).

## Overview

The LÖVE graphics module provides a hardware-accelerated 2D rendering system with support for multiple graphics APIs (OpenGL, Vulkan, Metal) through a unified interface. The system handles resource management, state tracking, and efficient rendering while isolating Lua code from backend-specific details.

**Core Graphics Architecture**

```mermaid
graph TD
    subgraph "Graphics Interface"
        Graphics["love::graphics::Graphics"]
    end
    
    subgraph "Backend Implementations"
        OpenGLGraphics["love::graphics::opengl::Graphics"]
        VulkanGraphics["love::graphics::vulkan::Graphics"]
        MetalGraphics["love::graphics::metal::Graphics"]
    end
    
    subgraph "Graphics Resources"
        Texture["Texture"]
        Buffer["Buffer"]
        Shader["Shader"]
        Mesh["Mesh"]
        Canvas["Canvas/RenderTarget"]
    end
    
    subgraph "Graphics State"
        BlendMode["Blend State"]
        Transform["Transform Stack"]
        Color["Color State"]
        Scissor["Scissor State"]
    end
    
    Graphics --> OpenGLGraphics
    Graphics --> VulkanGraphics
    Graphics --> MetalGraphics
    
    Graphics --> Texture
    Graphics --> Buffer
    Graphics --> Shader
    Graphics --> Mesh
    Graphics --> Canvas
    
    Graphics --> BlendMode
    Graphics --> Transform
    Graphics --> Color
    Graphics --> Scissor
```

Sources: [src/modules/graphics/Graphics.h:115-181](), [src/modules/graphics/Graphics.cpp:163-193](), [src/modules/graphics/opengl/Graphics.h:52-176]()

## Backend Selection

LÖVE dynamically selects the appropriate graphics backend based on platform support and user preferences.

```mermaid
flowchart LR
    Start["Graphics::createInstance()"] --> CheckInstance["Check for existing instance"]
    CheckInstance --> |"Instance exists"| ReturnInstance["Return existing instance"]
    CheckInstance --> |"No instance"| TryBackends["Try backends in order"]
    
    subgraph "Try each renderer"
        Metal["Try Metal backend"]
        Vulkan["Try Vulkan backend"]
        OpenGL["Try OpenGL backend"]
    end
    
    TryBackends --> Metal
    Metal --> |"Failed"| Vulkan
    Vulkan --> |"Failed"| OpenGL
    
    Metal --> |"Success"| ReturnNew["Return new instance"]
    Vulkan --> |"Success"| ReturnNew
    OpenGL --> |"Success"| ReturnNew
    OpenGL --> |"Failed"| ReturnNull["Return null/error"]
```

Sources: [src/modules/graphics/Graphics.cpp:163-193]()

## Graphics Class Hierarchy

The core of the system is the abstract `Graphics` class, which defines the interface, with backend-specific implementations.

```mermaid
classDiagram
    class Graphics {
        +static createInstance()
        +newTexture()
        +newBuffer()
        +newShader()
        +draw()
        +present()
        +setRenderTargets()
        +setShader()
        #DisplayState state
    }
    
    class OpenGLGraphics {
        -initContext()
        -setupContext()
        -bindCachedFBO()
        -prepareDraw()
    }
    
    class VulkanGraphics {
        -createSwapchain()
        -createPipeline()
    }
    
    class MetalGraphics {
        -createCommandQueue()
        -encodeRenderCommands()
    }
    
    Graphics <|-- OpenGLGraphics
    Graphics <|-- VulkanGraphics
    Graphics <|-- MetalGraphics
```

Sources: [src/modules/graphics/Graphics.h:115-448](), [src/modules/graphics/opengl/Graphics.h:52-176](), [src/modules/graphics/Graphics.cpp:200-278]()

## Rendering Pipeline

The rendering pipeline in LÖVE follows these steps for each frame:

```mermaid
flowchart TB
    SetState["Set Rendering State\n(color, blend mode, etc.)"] --> SetResources["Set Resources\n(texture, shader, etc.)"]
    SetResources --> ConfigTarget["Configure Render Target\n(screen or canvas)"]
    ConfigTarget --> BatchedDraw["Batched Drawing\n(if possible)"]
    BatchedDraw --> DirectDraw["Direct Drawing\n(if needed)"]
    DirectDraw --> Present["Present\n(swap buffers)"]
    
    subgraph "State Management"
        PushState["Push State"] --> ModifyState["Modify State"]
        ModifyState --> PopState["Pop State"]
    end
    
    subgraph "Batch Processing"
        CheckBatch["Check batch compatibility"] --> AddBatch["Add to batch"]
        AddBatch --> CheckFull["Check if batch full"]
        CheckFull -->|"Yes"| FlushBatch["Flush batch"]
        CheckFull -->|"No"| Continue["Continue"]
    end
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:568-696](), [src/modules/graphics/Graphics.cpp:1119-1231]()

## State Management

The graphics system maintains a stack of rendering states to support nested state changes.

```mermaid
classDiagram
    class DisplayState {
        +Colorf color
        +Colorf backgroundColor
        +BlendState blend
        +float lineWidth
        +LineStyle lineStyle
        +LineJoin lineJoin
        +float pointSize
        +bool scissor
        +Rect scissorRect
        +CullMode meshCullMode
        +Winding winding
        +StrongRef~Font~ font
        +StrongRef~Shader~ shader
        +RenderTargets renderTargets
        +StencilState stencil
        +bool depthTest
        +bool depthWrite
        +ColorMask colorMask
        +bool wireframe
        +SamplerState defaultSamplerState
        +bool useCustomProjection
        +Matrix4 customProjection
    }
```

States are managed using a stack system, allowing for temporary state changes and automatic restoration:

```mermaid
flowchart TD
    Defaults["Default State"] --> Push["Push State"]
    Push --> ModifyState["Modify State\n(color, blend, etc.)"]
    ModifyState --> Drawing["Drawing with modified state"]
    Drawing --> Pop["Pop State"]
    Pop --> RestoreState["Restored State"]
```

Sources: [src/modules/graphics/Graphics.h:195-448](), [src/modules/graphics/Graphics.cpp:820-939]()

## Draw Command Processing

LÖVE processes draw commands through several pathways depending on the type of drawing being performed.

```mermaid
flowchart TB
    Draw["draw() call"] --> Batched{"Can be batched?"}
    Batched -->|"Yes"| AddBatch["Add to current batch"]
    Batched -->|"No"| FlushBatch["Flush current batch"]
    
    AddBatch --> BatchFull{"Batch full?"}
    BatchFull -->|"Yes"| FlushBatch
    BatchFull -->|"No"| Continue["Continue"]
    
    FlushBatch --> DrawCommand["Create Draw Command"]
    DrawCommand --> SetVertexAttrs["Set Vertex Attributes"]
    SetVertexAttrs --> BindTexture["Bind Texture"]
    BindTexture --> SetCullMode["Set Cull Mode"]
    SetCullMode --> DrawPrimitives["Draw Primitives"]
    
    subgraph "Draw Methods"
        direction LR
        DrawArrays["glDrawArrays\n(direct vertices)"]
        DrawElements["glDrawElements\n(indexed)"]
        DrawInstanced["glDrawArraysInstanced\n(instanced)"]
        DrawIndexedInstanced["glDrawElementsInstanced\n(indexed instanced)"]
    end
    
    DrawPrimitives --> DrawArrays
    DrawPrimitives --> DrawElements
    DrawPrimitives --> DrawInstanced
    DrawPrimitives --> DrawIndexedInstanced
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:568-696]()

## Render Target Management

Render targets (canvases) allow rendering to textures instead of the screen.

```mermaid
flowchart TD
    SetRenderTarget["setRenderTargets()\nsetCanvas()"] --> CheckRT{"Is render target?"}
    
    CheckRT -->|"Yes"| BindFBO["Bind Framebuffer Object"]
    CheckRT -->|"No"| BindDefaultFBO["Bind Default Framebuffer"]
    
    BindFBO --> ConfigRenderTarget["Configure Render Target\n(viewport, scissor)"]
    BindDefaultFBO --> ConfigScreen["Configure Screen\n(viewport, scissor)"]
    
    ConfigRenderTarget --> FlipCoordinates["Flip Coordinate System\n(for render targets)"]
    
    subgraph "RenderTargets Structure"
        direction LR
        RenderTargets["RenderTargets"] --> ColorAttachments["Multiple Color Attachments"]
        RenderTargets --> DepthStencil["Optional Depth/Stencil"]
    end
```

Sources: [src/modules/graphics/Graphics.h:397-436](), [src/modules/graphics/opengl/Graphics.cpp:760-800](), [src/modules/graphics/opengl/Graphics.cpp:1100-1180]()

## Resource Management

LÖVE creates and manages various graphics resources including textures, buffers, shaders, and more.

```mermaid
classDiagram
    class Resource {
        +getHandle() : ptrdiff_t
    }
    
    class Texture {
        +TextureType texType
        +PixelFormat format
        +bool renderTarget
        +int width, height, depth
        +int mipmapCount
        +int pixelWidth, pixelHeight
        +SamplerState samplerState
        +setSamplerState()
        +getRenderTargetHandle() : ptrdiff_t
        +getSamplerHandle() : ptrdiff_t
    }
    
    class Buffer {
        +BufferUsageFlags usageFlags
        +BufferDataUsage dataUsage
        +size_t size
        +map(MapType, offset, size) : void*
        +unmap()
        +fill(offset, size, data)
        +getHandle() : ptrdiff_t
    }
    
    class Shader {
        +attach()
        +detach()
        +sendUniform()
        +getHandle() : ptrdiff_t
    }
    
    Resource <|-- Texture
    Resource <|-- Buffer
    Resource <|-- Shader
```

Sources: [src/modules/graphics/Texture.h:149-420](), [src/modules/graphics/Buffer.h:46-168](), [src/modules/graphics/vertex.h:38-94]()

## Graphics API Abstraction

The graphics system defines common concepts that are mapped to backend-specific implementations:

| Concept | OpenGL | Vulkan | Metal |
|---------|--------|--------|-------|
| Texture | GL Texture Object | VkImage | MTLTexture |
| Buffer | GL Buffer Object | VkBuffer | MTLBuffer |
| Shader | GL Program | VkPipeline | MTLRenderPipelineState |
| Render Target | GL Framebuffer | VkFramebuffer | MTLRenderPassDescriptor |
| Blend Mode | glBlendFunc | VkPipelineColorBlendStateCreateInfo | MTLRenderPipelineColorAttachmentDescriptor |
| Vertex Format | Vertex Attributes | VkVertexInputAttributeDescription | MTLVertexDescriptor |

Sources: [src/modules/graphics/opengl/Graphics.cpp:92-106](), [src/modules/graphics/Graphics.h:49-97]()

## Volatile Resources

LÖVE implements a "volatile" resource system for handling graphics context loss and restoration:

```mermaid
flowchart TB
    CreateResource["Create Resource"] --> UseResource["Use Resource"]
    
    subgraph "Context Loss Handling"
        ContextLost["Graphics Context Lost"] --> UnloadVolatile["Unload Volatile Resources"]
        UnloadVolatile --> ContextRestored["Graphics Context Restored"]
        ContextRestored --> ReloadVolatile["Reload Volatile Resources"]
    end
    
    UseResource --> ContextLost
    ReloadVolatile --> UseResource
```

Sources: [src/modules/graphics/opengl/Texture.h:38-73](), [src/modules/graphics/opengl/Buffer.h:42-75]()

## Backend Initialization

When a graphics backend is initialized, it follows this process:

```mermaid
flowchart TD
    CreateInstance["Graphics::createInstance()"] --> SetMode["setMode()"]
    SetMode --> InitContext["initContext()"]
    InitContext --> SetupContext["setupContext()"]
    SetupContext --> LoadDefaults["Load default resources"]
    LoadDefaults --> Ready["Graphics system ready"]
    
    subgraph "Context Setup"
        SetVersion["Detect GL version"] --> DetectFeatures["Detect features/limits"]
        DetectFeatures --> IdentifyQuirks["Identify driver bugs/quirks"]
        IdentifyQuirks --> SetDefaultState["Set default state"]
    end
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:296-412](), [src/modules/graphics/opengl/OpenGL.cpp:156-303]()

## Conclusion

The Graphics Core Architecture in LÖVE provides a flexible, multi-backend rendering system that abstracts away the complexities of different graphics APIs while providing powerful rendering capabilities. The system's modular design allows for:

1. Supporting multiple graphics APIs through a unified interface
2. Efficient resource management and rendering
3. Comprehensive state tracking and restoration
4. Simplified access to graphics capabilities from Lua code

This architecture enables LÖVE to deliver high-performance 2D graphics across a wide range of platforms while presenting a clean, consistent API to game developers.

Sources: [src/modules/graphics/Graphics.h:115-181](), [src/modules/graphics/opengl/Graphics.cpp:296-412]()

---

# Page: OpenGL Backend

# OpenGL Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/Graphics.cpp
- src/modules/graphics/Graphics.h
- src/modules/graphics/Shader.cpp
- src/modules/graphics/Shader.h
- src/modules/graphics/Texture.cpp
- src/modules/graphics/Texture.h
- src/modules/graphics/opengl/Graphics.cpp
- src/modules/graphics/opengl/Graphics.h
- src/modules/graphics/opengl/OpenGL.cpp
- src/modules/graphics/opengl/OpenGL.h
- src/modules/graphics/opengl/Shader.cpp
- src/modules/graphics/opengl/Shader.h
- src/modules/graphics/opengl/Texture.cpp
- src/modules/graphics/opengl/Texture.h
- src/modules/graphics/wrap_Graphics.cpp
- src/modules/graphics/wrap_Shader.cpp
- src/modules/graphics/wrap_Texture.cpp

</details>



This document details the OpenGL rendering backend implementation in LÖVE. The OpenGL backend is one of several rendering backends available in the engine (alongside Metal and Vulkan). It handles the translation of LÖVE's graphics API calls into OpenGL commands for rendering.

For information about the high-level graphics system, see [Graphics System](#2). For other backend implementations, see [Vulkan Backend](#2.3) and [Metal Backend](#2.4).

## Architecture Overview

The OpenGL backend provides a complete implementation of LÖVE's graphics abstraction layer using OpenGL as the underlying rendering API. It supports multiple OpenGL versions including desktop OpenGL and OpenGL ES, with appropriate feature detection and fallbacks.

```mermaid
classDiagram
    class "love::graphics::Graphics" {
        <<Abstract>>
        +newTexture()
        +draw()
        +clear()
        +present()
        ...
    }
    
    class "love::graphics::opengl::Graphics" {
        -OpenGL gl
        -GLuint mainVAO
        -GLuint internalBackbufferFBO
        +draw()
        +setRenderTargetsInternal()
        +bindCachedFBO()
        ...
    }
    
    class "OpenGL" {
        -GLStats stats
        -GLBugs bugs
        -bool contextInitialized
        +initContext()
        +setupContext()
        +bindFramebuffer()
        +useProgram()
        ...
    }
    
    class "Texture" {
        -GLuint texture
        -GLuint fbo
        -GLuint renderbuffer
        +loadVolatile()
        +unloadVolatile()
        ...
    }
    
    class "Shader" {
        -GLuint program
        -std::vector~TextureUnit~ textureUnits
        +loadVolatile()
        +unloadVolatile()
        +attach()
        ...
    }
    
    class "Buffer" {
        -GLuint buffer
        -BufferUsage usage
        +loadVolatile()
        +unloadVolatile()
        ...
    }
    
    "love::graphics::Graphics" <|-- "love::graphics::opengl::Graphics"
    "love::graphics::opengl::Graphics" *-- "OpenGL" : contains
    "love::graphics::opengl::Graphics" --> "Texture" : creates/manages
    "love::graphics::opengl::Graphics" --> "Shader" : creates/manages
    "love::graphics::opengl::Graphics" --> "Buffer" : creates/manages
```

Sources: [src/modules/graphics/opengl/Graphics.h:52-177](), [src/modules/graphics/opengl/OpenGL.h:67-1140](), [src/modules/graphics/opengl/Shader.h:42-124](), [src/modules/graphics/opengl/Texture.h:37-84]()

## Initialization Flow

OpenGL context initialization in LÖVE follows a specific sequence to properly set up all required state and resources.

```mermaid
sequenceDiagram
    participant Window as "Window Module"
    participant Graphics as "Graphics Module"
    participant OGL as "OpenGL Context"
    participant Resources as "Graphics Resources"
    
    Window->>Graphics: setGraphics(graphics)
    Graphics->>Graphics: createInstance()
    Note over Graphics: Instance creation selects the<br>appropriate backend (OpenGL/Metal/Vulkan)
    Graphics->>OGL: gl.initContext()
    OGL-->>Graphics: Context initialized
    Graphics->>OGL: gl.setupContext()
    Graphics->>OGL: setMode(context, width, height, ...)
    OGL->>OGL: initMaxValues()
    OGL->>OGL: initVendor()
    Graphics->>Resources: Create default resources
    Graphics->>Graphics: Create quad index buffer
    Graphics->>Graphics: Create standard shaders
    Note over Graphics: Default shader is now active
    Graphics-->>Window: Graphics ready
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:108-144](), [src/modules/graphics/opengl/Graphics.cpp:296-412](), [src/modules/graphics/opengl/OpenGL.cpp:156-221](), [src/modules/graphics/opengl/OpenGL.cpp:225-306]()

## OpenGL State Management

The OpenGL backend employs a state caching system to minimize redundant state changes, which can be expensive in OpenGL.

```mermaid
flowchart TD
    subgraph "OpenGL State Container"
        enableState["Enable States<br>(blend, depth test, etc.)"]
        viewport["Viewport"]
        scissor["Scissor"]
        buffers["Bound Buffers"]
        textures["Bound Textures"]
        program["Current Program"]
        framebuffers["Framebuffers"]
        vattribs["Vertex Attributes"]
    end
    
    subgraph "State Change APIs"
        setEnableState["setEnableState()"]
        setViewport["setViewport()"]
        setScissor["setScissor()"]
        bindBuffer["bindBuffer()"]
        bindTexture["bindTextureToUnit()"]
        useProgram["useProgram()"]
        bindFramebuffer["bindFramebuffer()"]
        setVertexAttributes["setVertexAttributes()"]
    end
    
    subgraph "External Calls"
        love_draw["love.graphics.draw()"]
        love_setShader["love.graphics.setShader()"]
        love_setCanvas["love.graphics.setCanvas()"]
        love_setBlendMode["love.graphics.setBlendMode()"]
    end
    
    love_draw --> Graphics_draw["Graphics::draw()"]
    love_setShader --> Shader_attach["Shader::attach()"]
    love_setCanvas --> setRenderTargets["setRenderTargets()"]
    love_setBlendMode --> setBlendState["setBlendState()"]
    
    Graphics_draw --> setVertexAttributes
    Graphics_draw --> bindBuffer
    Graphics_draw --> bindTexture
    
    Shader_attach --> useProgram
    
    setRenderTargets --> bindFramebuffer
    
    setBlendState --> setEnableState
    
    setEnableState --> enableState
    setViewport --> viewport
    setScissor --> scissor
    bindBuffer --> buffers
    bindTexture --> textures
    useProgram --> program
    bindFramebuffer --> framebuffers
    setVertexAttributes --> vattribs
```

Sources: [src/modules/graphics/opengl/OpenGL.cpp:252-300](), [src/modules/graphics/opengl/OpenGL.cpp:669-677](), [src/modules/graphics/opengl/OpenGL.cpp:809-896](), [src/modules/graphics/opengl/OpenGL.cpp:931-980]()

## Rendering Pipeline

The OpenGL backend implements several rendering paths to handle different types of draw operations efficiently.

```mermaid
flowchart TD
    subgraph "Draw Call Types"
        direct["Direct Draws<br>(draw)"]
        indexed["Indexed Draws<br>(drawIndexed)"]
        quads["Quad Draws<br>(drawQuads)"]
        batched["Batched Draws<br>(flushBatchedDraws)"]
    end
    
    subgraph "OpenGL Commands"
        glDrawArrays["glDrawArrays"]
        glDrawElements["glDrawElements"]
        glDrawElementsBaseVertex["glDrawElementsBaseVertex"]
        glDrawArraysInstanced["glDrawArraysInstanced"]
        glDrawElementsInstanced["glDrawElementsInstanced"]
    end
    
    direct --> |"Non-instanced"| glDrawArrays
    direct --> |"Instanced"| glDrawArraysInstanced
    
    indexed --> |"Non-instanced"| glDrawElements
    indexed --> |"Instanced"| glDrawElementsInstanced
    
    quads --> |"Base vertex supported"| glDrawElementsBaseVertex
    quads --> |"Base vertex not supported"| glDrawElements
    
    batched --> direct
    batched --> indexed
    
    prepareDraw["prepareDraw()"] --> setVertexAttributes["setVertexAttributes()"]
    prepareDraw --> bindTextureToUnit["bindTextureToUnit()"]
    prepareDraw --> setCullMode["setCullMode()"]
    
    direct --> prepareDraw
    indexed --> prepareDraw
    quads --> prepareDraw
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:568-696]()

## Framebuffer and Render Target Management

The OpenGL backend uses framebuffer objects (FBOs) to implement LÖVE's Canvas rendering functionality.

```mermaid
flowchart TD
    subgraph "Render Target Handling"
        setCanvas["love.graphics.setCanvas()"]
        setRenderTargets["setRenderTargets()"]
        setRenderTargetsInternal["setRenderTargetsInternal()"]
        bindCachedFBO["bindCachedFBO()"]
    end
    
    subgraph "FBO Management"
        fboCache["FBO Cache Map"]
        createFBO["Create new FBO"]
        attachTextures["Attach Textures"]
        setDrawBuffers["Set draw buffers"]
    end
    
    subgraph "Presentation"
        present["present()"]
        endPass["endPass()"]
        resolveMultisample["Resolve MSAA"]
        swapBuffers["System swap buffers"]
    end
    
    setCanvas --> setRenderTargets
    setRenderTargets --> setRenderTargetsInternal
    setRenderTargetsInternal --> bindCachedFBO
    
    bindCachedFBO --> fboCache
    fboCache -- "FBO not found" --> createFBO
    createFBO --> attachTextures
    attachTextures --> setDrawBuffers
    
    present --> endPass
    endPass --> resolveMultisample
    resolveMultisample --> swapBuffers
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:760-1180]()

## Resource Volatility

LÖVE's OpenGL backend handles device context loss and resource recreation through the Volatile interface.

```mermaid
classDiagram
    class "Volatile" {
        <<Interface>>
        +loadVolatile() bool
        +unloadVolatile() void
    }
    
    class "Texture" {
        -GLuint texture
        -GLuint fbo
        +loadVolatile() bool
        +unloadVolatile() void
    }
    
    class "Shader" {
        -GLuint program
        +loadVolatile() bool
        +unloadVolatile() void
    }
    
    class "Buffer" {
        -GLuint buffer
        +loadVolatile() bool
        +unloadVolatile() void
    }
    
    "Volatile" <|-- "Texture"
    "Volatile" <|-- "Shader"
    "Volatile" <|-- "Buffer"
    
    class "Graphics" {
        +unSetMode()
        +setMode()
        +Volatile::loadAll()
    }
    
    "Graphics" --> "Volatile" : manages
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:414-444](), [src/modules/graphics/opengl/Shader.cpp:281-359](), [src/modules/graphics/opengl/Texture.cpp:47-82]()

## OpenGL Feature Detection and Compatibility

The OpenGL backend includes extensive feature detection and fallback mechanisms to support various OpenGL versions and vendor-specific implementations.

| Feature Category | Detection Mechanism | Fallback Approach |
|------------------|---------------------|-------------------|
| OpenGL Version   | GLAD loader functions | Feature-based detection |
| Extensions       | GLAD extension flags | Alternative implementations |
| GPU Vendors      | `glGetString(GL_VENDOR)` | Generic paths |
| Core vs. Compatibility | Context profile mask | Compatibility mode workarounds |
| Advanced Features | Capability queries | Simplified implementations |
| Bug Workarounds  | Vendor+device detection | Documented in `OpenGL::Bugs` struct |

Sources: [src/modules/graphics/opengl/OpenGL.cpp:156-221](), [src/modules/graphics/opengl/OpenGL.cpp:316-352](), [src/modules/graphics/opengl/OpenGL.cpp:383-450]()

## Buffer Management and Drawing

The OpenGL backend provides several ways to manage vertex data and issue draw calls.

```mermaid
flowchart TD
    subgraph "Buffer Types"
        vertexBuffers["Vertex Buffers"]
        indexBuffers["Index Buffers"]
        texelBuffers["Texel Buffers"]
        uniformBuffers["Uniform Buffers"]
        storageBuffers["Storage Buffers"]
    end
    
    subgraph "Buffer Usage"
        static["Static"]
        dynamic["Dynamic"]
        stream["Stream"]
        streamBuffer["StreamBuffer"]
    end
    
    subgraph "Draw Methods"
        directDraw["Direct Draw<br>(No index buffer)"]
        indexedDraw["Indexed Draw"]
        instancing["Instanced Draw"]
        indirectDraw["Indirect Draw"]
    end
    
    draw["Graphics::draw()"] --> prepareDraw["gl.prepareDraw()"]
    prepareDraw --> setVertexAttributes["gl.setVertexAttributes()"]
    setVertexAttributes --> bindBuffer["gl.bindBuffer()"]
    
    bindBuffer --> vertexBuffers
    bindBuffer --> indexBuffers
    
    drawQuads["Graphics::drawQuads()"] --> quadIndexBuffer["Shared Quad Index Buffer"]
    
    vertexBuffers --> static
    vertexBuffers --> dynamic
    vertexBuffers --> stream
    vertexBuffers --> streamBuffer
    
    draw --> directDraw
    draw --> indexedDraw
    draw --> instancing
    draw --> indirectDraw
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:568-696](), [src/modules/graphics/opengl/OpenGL.cpp:669-677]()

## Key Implementation Details

### Shader and Program Management

The OpenGL backend handles shader compilation, linking, and uniform management. The `Shader` class compiles and links GLSL code and manages the mapping between LÖVE's uniform variables and OpenGL shader uniforms.

```mermaid
flowchart TD
    newShader["newShader()"] --> |"For each stage"| newShaderStage["newShaderStage()"]
    newShaderStage --> createShaderStageCode["createShaderStageCode()"]
    createShaderStageCode --> newShaderStageInternal["newShaderStageInternal()"]
    newShaderStageInternal --> ShaderStage["Create ShaderStage"]
    
    newShader --> newShaderInternal["newShaderInternal()"]
    newShaderInternal --> Shader["Create Shader"]
    
    Shader --> loadVolatile["loadVolatile()"]
    loadVolatile --> |"For each stage"| attachShader["glAttachShader()"]
    loadVolatile --> glLinkProgram["glLinkProgram()"]
    loadVolatile --> mapActiveUniforms["mapActiveUniforms()"]
    
    mapActiveUniforms --> |"For each uniform"| glGetActiveUniform["glGetActiveUniform()"]
    mapActiveUniforms --> |"For storage buffers"| glGetProgramResourceName["glGetProgramResourceName()"]
```

Sources: [src/modules/graphics/opengl/Shader.cpp:92-276](), [src/modules/graphics/opengl/ShaderStage.cpp:29-120]()

### Texture and Framebuffer Management

The OpenGL backend handles texture creation, updates, and framebuffer attachment. It supports various texture types (2D, 3D, Cube, Array) and pixel formats.

```mermaid
flowchart TD
    newTexture["newTexture()"] --> Texture["Create Texture"]
    Texture --> loadVolatile["loadVolatile()"]
    
    loadVolatile --> createTexture["createTexture()"]
    createTexture --> glGenTextures["glGenTextures()"]
    createTexture --> glBindTexture["glBindTexture()"]
    createTexture --> |"If render target"| glGenFramebuffers["glGenFramebuffers()"]
    
    Texture --> setSamplerState["setSamplerState()"]
    setSamplerState --> glTexParameteri["glTexParameteri()"]
    
    setCanvas["setCanvas()"] --> setRenderTargets["setRenderTargets()"]
    setRenderTargets --> bindCachedFBO["bindCachedFBO()"]
    bindCachedFBO --> |"FBO not in cache"| createFBO["Create and setup new FBO"]
    createFBO --> glGenFramebuffers2["glGenFramebuffers()"]
    createFBO --> |"For each render target"| glFramebufferTexture["glFramebufferTexture()"]
```

Sources: [src/modules/graphics/opengl/Texture.cpp:37-82](), [src/modules/graphics/opengl/Graphics.cpp:1100-1180]()

## Performance Considerations

### Batched Rendering

LÖVE's OpenGL backend implements a batching system to reduce the number of draw calls, improving performance especially for sprite rendering.

| Batching Feature | Implementation | Benefit |
|------------------|----------------|---------|
| Sprite Batching | SpriteBatch uses a single VBO for multiple sprites | Reduces draw calls |
| Quad Index Buffer | Shared index buffer for all quad drawing | Avoids recreation |
| StreamBuffer | Efficient buffer updating with triple buffering | Reduces stalls |
| Auto-batching | Similar consecutive draws are batched automatically | Transparent optimization |

Sources: [src/modules/graphics/opengl/Graphics.cpp:355-362](), [src/modules/graphics/opengl/Graphics.cpp:279-311]()

### State Caching

The OpenGL backend caches OpenGL state to minimize redundant state changes:

```mermaid
flowchart TD
    subgraph "State Caching System"
        currentState["Current OpenGL State Cache"]
        stateChange["State Change Request"]
        compare["Compare with Current State"]
        skip["Skip Redundant Change"]
        apply["Apply State Change"]
        update["Update State Cache"]
    end
    
    stateChange --> compare
    compare -- "Different" --> apply --> update
    compare -- "Same" --> skip
    
    subgraph "Cached States"
        boundBuffers["Bound Buffers"]
        boundTextures["Bound Textures"]
        enabledState["Enabled States"]
        boundFramebuffers["Framebuffers"]
        vertexAttribs["Vertex Attributes"]
        currentProgram["Current Program"]
    end
    
    update --> boundBuffers
    update --> boundTextures
    update --> enabledState
    update --> boundFramebuffers
    update --> vertexAttribs
    update --> currentProgram
```

Sources: [src/modules/graphics/opengl/OpenGL.cpp:669-677](), [src/modules/graphics/opengl/OpenGL.cpp:809-896](), [src/modules/graphics/opengl/OpenGL.cpp:931-980]()

## Platform-Specific Considerations

The OpenGL backend includes platform-specific workarounds and optimizations:

| Platform | Consideration | Implementation |
|----------|---------------|----------------|
| Windows  | Vendor-specific bugs | Special cases for AMD, Intel, NVIDIA |
| macOS    | Framebuffer handling | iOS/macOS-specific framebuffer resolution |
| Android  | OpenGL ES differences | Alternative extension loading |
| iOS      | Framebuffer handling | Custom resolve framebuffer handling |
| All      | Context loss | Volatile interface for resource recreation |

Sources: [src/modules/graphics/opengl/OpenGL.cpp:179-220](), [src/modules/graphics/opengl/Graphics.cpp:272-294]()

## Debug Features

The OpenGL backend includes extensive debugging facilities:

```mermaid
flowchart TD
    debugEnabled["Debug Enabled?<br>LOVE_GRAPHICS_DEBUG=1"]
    
    debugEnabled -- Yes --> setupDebug["SetDebug(true)"]
    setupDebug --> enableDebugOutput["glEnable(GL_DEBUG_OUTPUT)"]
    setupDebug --> setDebugCallback["glDebugMessageCallback()"]
    
    subgraph "Debug Messages"
        sourceAPI["API"]
        sourceShader["Shader Compiler"]
        sourceApplication["Application"]
        typePerfWarning["Performance Warning"]
        typeError["Error"]
        typeDeprecated["Deprecated Behavior"]
    end
    
    setDebugCallback --> debugCallback["debugCB()"]
    debugCallback --> filterMessage["Filter by severity"]
    filterMessage --> printMessage["Print to console"]
    
    subgraph "Debug Groups"
        TempDebugGroup["TempDebugGroup class"]
        pushDebugGroup["glPushDebugGroup()"]
        popDebugGroup["glPopDebugGroup()"]
    end
    
    TempDebugGroup --> pushDebugGroup
    TempDebugGroup -- "Scope ends" --> popDebugGroup
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:698-758](), [src/modules/graphics/opengl/OpenGL.cpp:68-92]()

---

# Page: Vulkan Backend

# Vulkan Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/vulkan/Buffer.cpp
- src/modules/graphics/vulkan/Buffer.h
- src/modules/graphics/vulkan/Graphics.cpp
- src/modules/graphics/vulkan/Graphics.h
- src/modules/graphics/vulkan/Shader.cpp
- src/modules/graphics/vulkan/Shader.h
- src/modules/graphics/vulkan/ShaderStage.cpp
- src/modules/graphics/vulkan/ShaderStage.h
- src/modules/graphics/vulkan/StreamBuffer.cpp
- src/modules/graphics/vulkan/StreamBuffer.h
- src/modules/graphics/vulkan/Texture.cpp
- src/modules/graphics/vulkan/Texture.h
- src/modules/graphics/vulkan/Vulkan.cpp
- src/modules/graphics/vulkan/Vulkan.h

</details>



The Vulkan backend provides a modern implementation of LÖVE's graphics module using the Vulkan graphics API. This backend enables LÖVE to utilize the performance benefits and advanced features of Vulkan while maintaining the same user-friendly API that LÖVE provides to game developers.

For information about the general graphics system architecture, see [Graphics System](#2). For details about other rendering backends, see [OpenGL Backend](#2.2) and [Metal Backend](#2.4).

## Architecture Overview

The Vulkan backend is structured as a set of interconnected components that work together to implement the graphics functionality needed by LÖVE.

```mermaid
graph TD
    subgraph "LÖVE Graphics API Layer"
        API["love.graphics API"]
    end
    
    subgraph "Vulkan Implementation"
        VkGraphics["Graphics Class"]
        VkShader["Shader System"]
        VkTexture["Texture System"]
        VkBuffer["Buffer System"]
        VkStream["StreamBuffer System"]
        VkUtil["Vulkan Utilities"]
    end
    
    subgraph "Vulkan Resources"
        Instance["VkInstance"]
        Device["VkDevice"]
        SwapChain["VkSwapchainKHR"]
        CommandBuffers["VkCommandBuffers"]
        RenderPasses["VkRenderPass"]
        Pipelines["VkPipeline"]
        DescriptorSets["VkDescriptorSet"]
        VMA["Vulkan Memory Allocator"]
    end
    
    API --> VkGraphics
    
    VkGraphics --> Instance
    VkGraphics --> Device
    VkGraphics --> SwapChain
    VkGraphics --> CommandBuffers
    VkGraphics --> RenderPasses
    VkGraphics --> VMA
    
    VkGraphics --> VkShader
    VkGraphics --> VkTexture
    VkGraphics --> VkBuffer
    VkGraphics --> VkStream
    
    VkShader --> Pipelines
    VkShader --> DescriptorSets
    
    VkTexture --> VMA
    VkBuffer --> VMA
    VkStream --> VMA
```

Sources:
- [src/modules/graphics/vulkan/Graphics.h:227-420]()
- [src/modules/graphics/vulkan/Vulkan.h:54-90]()

The core components of the Vulkan backend include:

1. **Graphics Class**: Central coordination system that manages Vulkan initialization, device selection, command submission, and render state management.
2. **Shader System**: Handles shader compilation, pipeline creation, and descriptor management.
3. **Texture System**: Manages texture creation, image view setup, and sampler state.
4. **Buffer System**: Provides creation and management of various buffer types (vertex, index, uniform, etc.).
5. **StreamBuffer System**: Specialized buffer system for efficient streaming of dynamic data to the GPU.
6. **Vulkan Utilities**: Helper functions for common Vulkan operations and conversions.

## Initialization

The Vulkan backend initialization process prepares all necessary components for rendering with Vulkan.

```mermaid
flowchart TD
    Start["Initialize Graphics"]
    LoadVulkan["Load Vulkan Library"]
    CreateInstance["Create Vulkan Instance"]
    CheckValidation["Check Validation Support"]
    CreateSurface["Create Surface"]
    PickDevice["Pick Physical Device"]
    LogicalDevice["Create Logical Device"]
    PipelineCache["Create Pipeline Cache"]
    InitVMA["Initialize VMA Allocator"]
    SwapChain["Create Swap Chain"]
    ImageViews["Create Image Views"]
    ColorResources["Create Color Resources"]
    DepthResources["Create Depth Resources"]
    CommandPool["Create Command Pool"]
    CmdBuffers["Create Command Buffers"]
    SyncObjects["Create Sync Objects"]
    DefaultResources["Create Default Resources"]
    
    Start --> LoadVulkan --> CreateInstance --> CheckValidation --> CreateSurface --> PickDevice --> LogicalDevice --> PipelineCache --> InitVMA
    InitVMA --> SwapChain --> ImageViews --> ColorResources --> DepthResources --> CommandPool --> CmdBuffers --> SyncObjects --> DefaultResources
```

Sources:
- [src/modules/graphics/vulkan/Graphics.cpp:94-183]()
- [src/modules/graphics/vulkan/Graphics.cpp:653-762]()

The initialization process follows these key steps:

1. **Vulkan Library Loading**:
   - Uses SDL's Vulkan integration to load the Vulkan library
   - Initializes function pointers via the Volk library
   
2. **Instance Creation**:
   - Creates a Vulkan instance with necessary extensions
   - Sets up validation layers for debugging if enabled
   - Enables optional features like debug utilities when available

3. **Device Selection**:
   - Evaluates available physical devices
   - Ranks devices based on features, performance, and compatibility
   - Selects the most suitable device for rendering

4. **Logical Device Creation**:
   - Creates a logical device with required extensions
   - Sets up queues for graphics and presentation
   - Enables device features needed by LÖVE

5. **Memory Management**:
   - Initializes the Vulkan Memory Allocator (VMA)
   - Creates a pipeline cache for improved performance
   - Sets up command pools and initial buffers

6. **Swap Chain Setup**:
   - Creates the swap chain for presenting to the window
   - Sets up image views, color resources, and depth buffers
   - Configures for the requested MSAA level

7. **Resource Creation**:
   - Creates default resources like vertex buffers and shaders
   - Sets up synchronization primitives for multiple frames in flight
   - Prepares the first frame for rendering

## Rendering Pipeline

The Vulkan backend implements a rendering pipeline that efficiently translates LÖVE's drawing operations to Vulkan commands.

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant Graphics as Graphics Class
    participant CB as Command Buffer
    participant RenderPass as Render Pass
    participant Pipeline as Pipeline
    participant Queue as Graphics Queue
    
    Game->>Graphics: draw() call
    Graphics->>Graphics: Prepare batched draws
    Graphics->>CB: Record drawing commands
    
    Game->>Graphics: present()
    Graphics->>Graphics: Flush batched draws
    Graphics->>RenderPass: End render pass
    Graphics->>CB: End command buffer
    Graphics->>Queue: Submit commands
    Graphics->>Queue: Present swap chain
    Graphics->>Graphics: Move to next frame
    
    Note over Graphics,Queue: Multiple frames in flight (2)
```

Sources:
- [src/modules/graphics/vulkan/Graphics.cpp:553-618]()
- [src/modules/graphics/vulkan/Graphics.cpp:902-991]()

The rendering process includes:

1. **Command Recording**:
   - Draw commands are recorded into command buffers
   - State changes (blending, stencil, etc.) are translated to Vulkan state
   - Batched drawing is used when possible for efficiency

2. **Render Pass Management**:
   - Render passes configure how rendering targets are handled
   - Clear operations are handled through render pass load ops
   - Multiple render targets are supported

3. **Pipeline State**:
   - Dynamic state is used where possible for efficient state changes
   - Pipelines are cached to improve performance
   - Complex state is encapsulated in pipeline objects

4. **Command Submission**:
   - Commands are submitted to the graphics queue
   - Appropriate synchronization is managed with semaphores and fences
   - Screenshot operations are handled during command submission

5. **Multiple Frames in Flight**:
   - Two frames are processed in parallel by default
   - Synchronization ensures proper resource access
   - Per-frame resources are tracked and managed

## Shader System

The shader system translates LÖVE shader code to Vulkan-compatible pipelines, handling compilation, reflection, and resource binding.

```mermaid
flowchart TD
    subgraph "Shader Compilation"
        GLSL["GLSL Source"]
        GLSLang["glslang Compiler"]
        SPIRV["SPIR-V Binary"]
        Module["VkShaderModule"]
    end
    
    subgraph "Shader Reflection"
        SPIRVCross["SPIRV-Cross"]
        Uniforms["Uniform Information"]
        Attributes["Vertex Attributes"]
        Bindings["Resource Bindings"]
    end
    
    subgraph "Pipeline Creation"
        Layout["Pipeline Layout"]
        DescriptorLayout["Descriptor Set Layout"]
        DescriptorSets["Descriptor Sets"]
        Pipeline["Graphics Pipeline"]
    end
    
    GLSL --> GLSLang
    GLSLang --> SPIRV
    SPIRV --> Module
    SPIRV --> SPIRVCross
    
    SPIRVCross --> Uniforms
    SPIRVCross --> Attributes
    SPIRVCross --> Bindings
    
    Uniforms --> Layout
    Bindings --> DescriptorLayout
    Module --> Pipeline
    Layout --> Pipeline
    DescriptorLayout --> DescriptorSets
    DescriptorSets --> |"Bind to"| Pipeline
```

Sources:
- [src/modules/graphics/vulkan/Shader.cpp:291-375]()
- [src/modules/graphics/vulkan/Shader.cpp:577-609]()
- [src/modules/graphics/vulkan/Shader.h:145-256]()

Key aspects of the shader system include:

1. **Shader Compilation**:
   - GLSL source code is compiled to SPIR-V using glslang
   - SPIR-V binaries are used to create Vulkan shader modules
   - Shader stages are combined into pipelines

2. **Shader Reflection**:
   - SPIRV-Cross is used to extract information from compiled shaders
   - Uniform locations, types, and sizes are determined
   - Vertex attributes and resource bindings are identified

3. **Descriptor Management**:
   - Descriptor set layouts are created based on shader resources
   - Shared descriptor pools manage descriptor allocation
   - Descriptor sets are updated when resource bindings change

4. **Pipeline Management**:
   - Pipeline layouts define the shader interface
   - Graphics pipelines encapsulate rendering state
   - Pipelines are cached for improved performance

5. **Resource Binding**:
   - Textures, buffers, and uniforms are bound through descriptors
   - Push constants are used for efficient small uniform updates
   - Dynamic uniform buffers handle larger uniform data

## Memory Management

The Vulkan backend uses sophisticated memory management techniques to efficiently allocate and use GPU memory.

```mermaid
graph TD
    subgraph "Memory Management"
        VMA["Vulkan Memory Allocator"]
        MemoryTypes["Memory Type Selection"]
        MemoryHeaps["Memory Heap Usage"]
    end
    
    subgraph "Buffer Memory"
        Vertex["Vertex Buffer Memory"]
        Index["Index Buffer Memory"]
        Uniform["Uniform Buffer Memory"]
        Storage["Storage Buffer Memory"]
        Stream["Stream Buffer Memory"]
        Staging["Staging Buffer Memory"]
    end
    
    subgraph "Image Memory"
        Texture["Texture Memory"]
        RenderTarget["Render Target Memory"]
        MSAA["MSAA Buffer Memory"]
        Depth["Depth Buffer Memory"]
    end
    
    VMA --> MemoryTypes
    VMA --> MemoryHeaps
    
    MemoryTypes --> Vertex
    MemoryTypes --> Index
    MemoryTypes --> Uniform
    MemoryTypes --> Storage
    MemoryTypes --> Stream
    MemoryTypes --> Staging
    
    MemoryTypes --> Texture
    MemoryTypes --> RenderTarget
    MemoryTypes --> MSAA
    MemoryTypes --> Depth
    
    MemoryHeaps --> |"Track Usage"| VMA
```

Sources:
- [src/modules/graphics/vulkan/Graphics.cpp:45-46]()
- [src/modules/graphics/vulkan/Graphics.cpp:673-674]()
- [src/modules/graphics/vulkan/Buffer.cpp:97-145]()
- [src/modules/graphics/vulkan/Texture.cpp:137-163]()

Key aspects of memory management include:

1. **Vulkan Memory Allocator (VMA)**:
   - Third-party library that optimizes memory allocation
   - Handles suballocation of memory for better efficiency
   - Tracks memory usage and helps prevent fragmentation

2. **Memory Type Selection**:
   - Selects appropriate memory types based on resource needs
   - Balances performance (device-local) vs accessibility (host-visible)
   - Handles coherent vs non-coherent memory appropriately

3. **Buffer Management**:
   - Stream buffers efficiently handle frequently changing data
   - Staging buffers handle transfers from CPU to GPU memory
   - Multiple frames in flight are managed through versioning

4. **Texture Management**:
   - Optimal texture memory placement based on usage
   - Dedicated allocations for large render targets
   - Efficient memory reuse for temporary resources

## Texture System

The texture system manages all aspects of texture creation, manipulation, and sampling in Vulkan.

```mermaid
flowchart TD
    subgraph "Texture Creation"
        Settings["Texture Settings"]
        Image["VkImage"]
        ImageMemory["VMA Allocation"]
        Layout["Image Layout"]
    end
    
    subgraph "Image Views"
        View["VkImageView"]
        RTView["Render Target Views"]
        SliceView["Array Slice Views"]
        MipView["Mipmap Level Views"]
    end
    
    subgraph "Texture Operations"
        Upload["Data Upload"]
        Mipmap["Mipmap Generation"]
        MSAA["MSAA Handling"]
        Transition["Layout Transitions"]
    end
    
    subgraph "Sampling"
        Sampler["VkSampler"]
        Filter["Filter Modes"]
        Wrap["Wrap Modes"]
        Compare["Compare Modes"]
        Anisotropy["Anisotropy"]
    end
    
    Settings --> Image
    Image --> ImageMemory
    Image --> Layout
    
    Image --> View
    Image --> RTView
    Image --> SliceView
    Image --> MipView
    
    Image --> Upload
    Image --> Mipmap
    Image --> MSAA
    Image --> Transition
    
    Settings --> Sampler
    Sampler --> Filter
    Sampler --> Wrap
    Sampler --> Compare
    Sampler --> Anisotropy
```

Sources:
- [src/modules/graphics/vulkan/Texture.cpp:36-293]()
- [src/modules/graphics/vulkan/Texture.h:38-100]()

Key aspects of the texture system include:

1. **Texture Creation**:
   - Supports 2D, array, cube, and volume textures
   - Handles various pixel formats through format conversion
   - Manages MSAA texture creation for anti-aliasing

2. **Image Views**:
   - Creates appropriate image views based on texture type
   - Handles specialized views for render targets
   - Supports views into specific slices or mipmap levels

3. **Memory Management**:
   - Efficiently allocates and manages texture memory
   - Handles transitions between different image layouts
   - Provides staging resources for texture uploads

4. **Sampler State**:
   - Manages sampler creation with various filter and wrap modes
   - Caches samplers to avoid redundant creation
   - Supports anisotropic filtering and comparison sampling

5. **Texture Operations**:
   - Uploads texture data from CPU to GPU
   - Generates mipmaps for appropriate texture types
   - Handles format conversions and swizzling

## Buffer System

The buffer system manages GPU buffers for vertex data, indices, uniforms, and other purposes.

```mermaid
flowchart TD
    subgraph "Buffer Types"
        Vertex["Vertex Buffer"]
        Index["Index Buffer"]
        Uniform["Uniform Buffer"]
        Storage["Storage Buffer"]
        Indirect["Indirect Buffer"]
        Texel["Texel Buffer"]
    end
    
    subgraph "Buffer Creation"
        Settings["Buffer Settings"]
        VkBuffer["VkBuffer"]
        Memory["VMA Allocation"]
        Usage["Buffer Usage"]
    end
    
    subgraph "Buffer Operations"
        Map["Map/Unmap"]
        Fill["Fill Data"]
        Copy["Copy Between Buffers"]
        Clear["Clear Buffer"]
    end
    
    subgraph "Stream Buffers"
        Stream["StreamBuffer"]
        Ring["Ring Buffer Strategy"]
        Frame["Per-Frame Offset"]
    end
    
    Settings --> VkBuffer
    VkBuffer --> Memory
    Settings --> Usage
    
    Vertex & Index & Uniform & Storage & Indirect & Texel --> Usage
    
    VkBuffer --> Map
    VkBuffer --> Fill
    VkBuffer --> Copy
    VkBuffer --> Clear
    
    Stream --> Ring
    Stream --> Frame
    Stream --> Map
```

Sources:
- [src/modules/graphics/vulkan/Buffer.cpp:31-341]()
- [src/modules/graphics/vulkan/Buffer.h:40-87]()
- [src/modules/graphics/vulkan/StreamBuffer.cpp:32-138]()
- [src/modules/graphics/vulkan/StreamBuffer.h:38-72]()

Key aspects of the buffer system include:

1. **Buffer Types and Usage**:
   - Supports various buffer types (vertex, index, uniform, etc.)
   - Configures memory based on buffer usage patterns
   - Handles usage flags for binding and access

2. **Memory Allocation**:
   - Uses VMA for efficient memory allocation
   - Selects appropriate memory types based on usage
   - Manages coherent vs non-coherent memory access

3. **Buffer Operations**:
   - Map/unmap for CPU-side data access
   - Fill operations for updating buffer contents
   - Copy operations between buffers
   - Clear operations for zeroing buffer contents

4. **Stream Buffers**:
   - Specialized buffers for frequently updated data
   - Ring buffer strategy for efficient updates
   - Per-frame versioning for multiple frames in flight

5. **Barriers and Synchronization**:
   - Memory barriers for proper synchronization
   - Access flags for correct pipeline ordering
   - Queue ownership transfers when needed

## Advanced Features

The Vulkan backend supports several advanced features that take advantage of Vulkan's capabilities.

| Feature | Description | Implementation |
|---------|-------------|----------------|
| MSAA | Multi-sample anti-aliasing | [src/modules/graphics/vulkan/Graphics.cpp:677-640]() |
| Multiple Render Targets | Rendering to multiple targets simultaneously | [src/modules/graphics/vulkan/Graphics.cpp:214-348]() |
| Compute Shaders | General-purpose GPU computing | [src/modules/graphics/vulkan/Shader.cpp:584-592]() |
| Indirect Drawing | GPU-driven draw commands | [src/modules/graphics/vulkan/Graphics.cpp:938-956]() |
| Pipeline Caching | Performance optimization via pipeline caching | [src/modules/graphics/vulkan/Graphics.cpp:672-672]() |
| Debug Utils | Object naming and validation | [src/modules/graphics/vulkan/Graphics.cpp:103-106]() |
| Memory Budgeting | Advanced memory management | [src/modules/graphics/vulkan/Graphics.cpp:172-175]() |
| Dynamic State | Optimized state management | [src/modules/graphics/vulkan/Graphics.cpp:854-857]() |

The capabilities exposed by the Vulkan backend are configured during initialization:

```mermaid
graph TD
    subgraph "Vulkan Capabilities"
        MRT["Multi Render Target Formats"]
        ClampModes["Clamp Zero/One"]
        Lighten["Lighten Blend Mode"]
        NPOT["Full NPOT Support"]
        HighP["High Precision Shaders"]
        Derivatives["Shader Derivatives"]
        GLSL["GLSL 3.0/4.0 Support"]
        Instancing["Instancing Support"]
        TexelBuffer["Texel Buffer Support"]
        BufferCopy["Texture/Buffer Copy"]
        IndirectDraw["Indirect Drawing"]
    end
    
    VkDevice["Vulkan Device"]
    VkProps["Device Properties"]
    
    VkDevice --> VkProps
    VkProps --> MRT & ClampModes & Lighten & NPOT & HighP & Derivatives & GLSL & Instancing & TexelBuffer & BufferCopy & IndirectDraw
```

Sources:
- [src/modules/graphics/vulkan/Graphics.cpp:765-799]()

## Synchronization and Multiple Frames in Flight

The Vulkan backend uses sophisticated synchronization to manage multiple frames in flight.

```mermaid
sequenceDiagram
    participant CPU as CPU
    participant Frame0 as Frame 0 Resources
    participant Frame1 as Frame 1 Resources
    participant GPU as GPU
    
    Note over CPU,GPU: Two frames in flight
    
    CPU->>Frame0: Begin recording
    CPU->>Frame0: Record commands
    CPU->>GPU: Submit Frame 0
    
    CPU->>Frame1: Begin recording (while Frame 0 executes)
    GPU->>Frame0: Execute commands
    CPU->>Frame1: Record commands
    GPU->>Frame0: Complete execution
    
    CPU->>GPU: Submit Frame 1
    Frame0->>CPU: Available for reuse
    GPU->>Frame1: Execute commands
    
    CPU->>Frame0: Begin recording again
    GPU->>Frame1: Complete execution
    Frame1->>CPU: Available for reuse
```

Sources:
- [src/modules/graphics/vulkan/Graphics.cpp:433-481]()
- [src/modules/graphics/vulkan/Graphics.cpp:553-618]()
- [src/modules/graphics/vulkan/Vulkan.h:52-52]()

Key synchronization aspects include:

1. **Multiple Frames in Flight**:
   - Two frames processed in parallel by default
   - Separate command buffers for each frame
   - Fences track frame completion

2. **Synchronization Primitives**:
   - Semaphores for GPU-GPU synchronization
   - Fences for CPU-GPU synchronization
   - Memory barriers for resource access ordering

3. **Resource Management**:
   - Resources versioned for multiple frames
   - Tracking of in-use resources
   - Proper cleanup of retired resources

4. **Command Management**:
   - Command buffers recorded for each frame
   - Efficient reuse of command buffers
   - Proper sequencing of operations

Sources:
- [src/modules/graphics/vulkan/Graphics.cpp:350-432]()
- [src/modules/graphics/vulkan/Graphics.cpp:553-618]()

## Conclusion

The Vulkan backend provides LÖVE with a modern, efficient rendering system that takes advantage of Vulkan's explicit design while maintaining LÖVE's user-friendly API. The implementation balances performance with flexibility, supporting a wide range of features from basic 2D rendering to advanced capabilities like compute shaders and multiple render targets.

The backend is carefully designed with proper synchronization, memory management, and resource tracking to ensure reliable operation across different hardware and platforms. This enables LÖVE games to leverage the power of modern GPUs while preserving the simplicity of LÖVE's API.

---

# Page: Metal Backend

# Metal Backend

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/metal/Buffer.h
- src/modules/graphics/metal/Buffer.mm
- src/modules/graphics/metal/Graphics.h
- src/modules/graphics/metal/Graphics.mm
- src/modules/graphics/metal/Metal.h
- src/modules/graphics/metal/Metal.mm
- src/modules/graphics/metal/Shader.h
- src/modules/graphics/metal/Shader.mm
- src/modules/graphics/metal/ShaderStage.h
- src/modules/graphics/metal/ShaderStage.mm
- src/modules/graphics/metal/Texture.h
- src/modules/graphics/metal/Texture.mm

</details>



## Purpose and Scope

This document describes the Metal backend implementation in LÖVE, which enables the graphics system to run on Apple platforms (macOS and iOS) using Apple's Metal graphics API. The Metal backend provides a high-performance alternative to OpenGL for Apple devices, as Apple has deprecated OpenGL on their platforms.

For information about other backends, see [OpenGL Backend](#2.2) and [Vulkan Backend](#2.3). For a broader overview of the graphics system, see [Graphics Core Architecture](#2.1).

The Metal backend requires macOS 10.15+ or iOS 13+ to function. It implements all the same features as the other backends when hardware supports them.

## Metal Backend Architecture

The Metal backend follows the same overall structure as other graphics backends in LÖVE but adapts to Metal's programming model. Metal uses a command buffer based approach with explicit encoding of commands.

```mermaid
flowchart TD
    subgraph "Metal Graphics Architecture"
        graphics["Graphics (Metal)"]
        device["MTLDevice"]
        commandQueue["MTLCommandQueue"]
        commandBuffers["MTLCommandBuffer"]
        
        subgraph "Encoders"
            renderEncoder["MTLRenderCommandEncoder"]
            blitEncoder["MTLBlitCommandEncoder"]
            computeEncoder["MTLComputeCommandEncoder"]
        end
        
        subgraph "Resources"
            textures["Texture"]
            buffers["Buffer"]
            shaders["Shader"]
            streamBuffers["StreamBuffer"]
        end
        
        subgraph "Pipeline State"
            renderPipelines["MTLRenderPipelineState"]
            depthStencilStates["MTLDepthStencilState"]
            samplerStates["MTLSamplerState"]
        end
    end
    
    graphics --> device
    device --> commandQueue
    commandQueue --> commandBuffers
    
    commandBuffers --> renderEncoder
    commandBuffers --> blitEncoder
    commandBuffers --> computeEncoder
    
    graphics --> textures
    graphics --> buffers
    graphics --> shaders
    graphics --> streamBuffers
    
    textures --> samplerStates
    
    shaders --> renderPipelines
    graphics --> depthStencilStates
    graphics --> samplerStates
```

Sources: [src/modules/graphics/metal/Graphics.h:39-256](), [src/modules/graphics/metal/Graphics.mm:267-417]()

## Core Components

### Graphics Class

The `Graphics` class is the central component of the Metal backend, implementing the abstract graphics API defined by LÖVE:

```mermaid
classDiagram
    class Graphics {
        +device: id~MTLDevice~
        +commandQueue: id~MTLCommandQueue~
        +commandBuffer: id~MTLCommandBuffer~
        +renderEncoder: id~MTLRenderCommandEncoder~
        +blitEncoder: id~MTLBlitCommandEncoder~
        +computeEncoder: id~MTLComputeCommandEncoder~
        +submit(type: SubmitType)
        +useRenderEncoder()
        +useBlitEncoder()
        +useComputeEncoder()
        +applyRenderState()
        +applyShaderUniforms()
    }
```

The Graphics class manages:
- Metal device selection and initialization
- Command buffer creation and submission
- Render state management
- Resource creation and caching

Sources: [src/modules/graphics/metal/Graphics.h:39-256](), [src/modules/graphics/metal/Graphics.mm:267-447]()

### Command Encoding Process

The Metal backend uses a command buffer based approach with specialized encoders for different operations:

```mermaid
flowchart TD
    useCommandBuffer["useCommandBuffer()"]
    submitCommandBuffer["submitCommandBuffer()"]
    
    subgraph "Command Encoders"
        useRenderEncoder["useRenderEncoder()"]
        useBlitEncoder["useBlitEncoder()"]
        useComputeEncoder["useComputeEncoder()"]
        
        submitRenderEncoder["submitRenderEncoder()"]
        submitBlitEncoder["submitBlitEncoder()"]
        submitComputeEncoder["submitComputeEncoder()"]
    end
    
    draw["draw()"] --> useRenderEncoder
    clear["clear()"] --> useRenderEncoder
    copyTexture["copyTo/From()"] --> useBlitEncoder
    computeDispatch["dispatch()"] --> useComputeEncoder
    
    useRenderEncoder --> |"creates if needed"| useCommandBuffer
    useBlitEncoder --> |"creates if needed"| useCommandBuffer
    useComputeEncoder --> |"creates if needed"| useCommandBuffer
    
    present["present()"] --> submitCommandBuffer
    submitCommandBuffer --> submitRenderEncoder
    submitCommandBuffer --> submitBlitEncoder
    submitCommandBuffer --> submitComputeEncoder
```

Sources: [src/modules/graphics/metal/Graphics.mm:601-828](), [src/modules/graphics/metal/Graphics.mm:85-140]()

## Resource Management

### Texture Management

The `Texture` class handles image data on the GPU, implementing:
- Texture creation with various pixel formats and dimensions
- MSAA support
- Mipmap generation
- Data uploading and copying
- View creation

Metal textures are created with specific descriptors that define their format, dimensions, and usage flags.

Sources: [src/modules/graphics/metal/Texture.h:36-68](), [src/modules/graphics/metal/Texture.mm:44-255]()

### Buffer Management

The `Buffer` class handles vertex, index, uniform, and storage data:
- Buffer creation with different usage flags
- Memory mapping for data transfer
- Texel buffer views for shader access

Metal buffers can be used for various purposes including vertex data, index data, uniform data, and storage buffers.

Sources: [src/modules/graphics/metal/Buffer.h:34-64](), [src/modules/graphics/metal/Buffer.mm:61-243]()

### Resource Lifecycle

```mermaid
flowchart TD
    subgraph "Creation"
        newTexture["newTexture()"]
        newBuffer["newBuffer()"]
        newShader["newShader()"]
    end
    
    subgraph "Usage"
        draw["draw()"]
        compute["dispatch()"]
        map["map()"]
        unmap["unmap()"]
        uploadData["uploadImageData()"]
    end
    
    subgraph "Destruction"
        release["release()"]
        autorelease["@autoreleasepool"]
    end
    
    newTexture --> |"creates"| texture["id<MTLTexture>"]
    newBuffer --> |"creates"| buffer["id<MTLBuffer>"]
    newShader --> |"creates"| shader["id<MTLLibrary>/id<MTLFunction>"]
    
    draw --> texture
    draw --> buffer
    draw --> shader
    
    compute --> buffer
    compute --> texture
    
    map --> buffer
    unmap --> buffer
    
    uploadData --> texture
    
    texture --> release
    buffer --> release
    shader --> release
    
    release --> autorelease
```

Sources: [src/modules/graphics/metal/Graphics.mm:449-487](), [src/modules/graphics/metal/Texture.mm:44-255](), [src/modules/graphics/metal/Buffer.mm:61-243]()

## Shader System

### Shader Compilation Pipeline

The Metal backend converts GLSL shaders to Metal Shading Language (MSL) through a multi-step process:

```mermaid
flowchart LR
    input["GLSL Source"] --> glslang["glslang"]
    glslang --> |"SPIR-V"| spirvCross["SPIRV-Cross"]
    spirvCross --> |"MSL Source"| metalCompiler["Metal Compiler"]
    metalCompiler --> |"MTLLibrary"| library["id<MTLLibrary>"]
    library --> |"MTLFunction"| function["id<MTLFunction>"]
    
    shader["Shader"] --> |"creates"| renderPipeline["MTLRenderPipelineState"]
    shader --> |"creates"| computePipeline["MTLComputePipelineState"]
    
    function --> renderPipeline
    function --> computePipeline
```

The shader compilation process involves:
1. Parsing GLSL source with glslang to generate SPIR-V intermediate representation
2. Using SPIRV-Cross to convert SPIR-V to Metal Shading Language
3. Compiling MSL source to Metal library objects

Sources: [src/modules/graphics/metal/Shader.mm:146-705](), [src/modules/graphics/metal/Shader.h:58-168]()

### Shader Resource Binding

```mermaid
flowchart TD
    subgraph "Shader Resource Binding"
        textures["Texture Bindings"]
        samplers["Sampler Bindings"]
        uniforms["Uniform Buffer"]
        buffers["Buffer Bindings"]
    end
    
    shaderVariables["Shader Variables"] --> uniformBuffer["Local Uniform Buffer"]
    uniformBuffer --> |"copied to"| stageBuffer["Stream Buffer"]
    
    shaderVariables --> textures
    shaderVariables --> samplers
    shaderVariables --> buffers
    
    applyShaderUniforms["applyShaderUniforms()"] --> |"sets"| renderEncoder["MTLRenderCommandEncoder"]
    
    renderEncoder --> |"setVertexBuffer"| stageBuffer
    renderEncoder --> |"setFragmentBuffer"| stageBuffer
    renderEncoder --> |"setVertexTexture"| textures
    renderEncoder --> |"setFragmentTexture"| textures
    renderEncoder --> |"setVertexSamplerState"| samplers
    renderEncoder --> |"setFragmentSamplerState"| samplers
```

Resources in Metal shaders are bound through indexed binding slots for:
- Buffers (including uniform buffers)
- Textures
- Samplers

The Metal backend tracks these bindings to avoid redundant state changes.

Sources: [src/modules/graphics/metal/Shader.mm:759-799](), [src/modules/graphics/metal/Graphics.mm:1047-1171]()

## Pipeline State Management

Metal requires explicit pipeline state objects for rendering. The backend caches these to improve performance:

```mermaid
flowchart TD
    subgraph "Pipeline State Caching"
        shader["Shader"]
        vertexAttributes["Vertex Attributes"]
        blendState["Blend State"]
        colorMask["Color Mask"]
        targetFormats["Render Target Formats"]
        msaa["MSAA Setting"]
    end
    
    subgraph "Pipeline Key"
        rpKey["RenderPipelineKey"]
        rpKey --> blendStateKey["blendStateKey"]
        rpKey --> vertexAttributesID["vertexAttributesID"]
        rpKey --> colorRenderTargetFormats["colorRenderTargetFormats"]
        rpKey --> depthStencilFormat["depthStencilFormat"]
        rpKey --> colorChannelMask["colorChannelMask"]
        rpKey --> msaaLevel["msaa"]
    end
    
    shader --> |"getCachedRenderPipeline()"| cachedPipelines["Pipeline Cache"]
    vertexAttributes --> rpKey
    blendState --> rpKey
    colorMask --> rpKey
    targetFormats --> rpKey
    msaa --> rpKey
    
    rpKey --> cachedPipelines
    cachedPipelines --> |"cached"| pipelineState["MTLRenderPipelineState"]
    cachedPipelines --> |"new"| createPipeline["Create Pipeline"]
    createPipeline --> pipelineState
```

The Metal backend caches pipeline states by creating a unique key from:
- Vertex attributes
- Blend state
- Color mask
- Render target formats
- MSAA sample count

Sources: [src/modules/graphics/metal/Shader.mm:801-942](), [src/modules/graphics/metal/Shader.h:61-80]()

## State Management

The Metal backend tracks render state to minimize state changes:

```mermaid
flowchart TD
    subgraph "Render State Bits"
        STATEBIT_BLEND["STATEBIT_BLEND"]
        STATEBIT_VIEWPORT["STATEBIT_VIEWPORT"]
        STATEBIT_SCISSOR["STATEBIT_SCISSOR"]
        STATEBIT_STENCIL["STATEBIT_STENCIL"]
        STATEBIT_DEPTH["STATEBIT_DEPTH"]
        STATEBIT_SHADER["STATEBIT_SHADER"]
        STATEBIT_COLORMASK["STATEBIT_COLORMASK"]
        STATEBIT_CULLMODE["STATEBIT_CULLMODE"]
        STATEBIT_FACEWINDING["STATEBIT_FACEWINDING"]
        STATEBIT_WIREFRAME["STATEBIT_WIREFRAME"]
    end
    
    dirtyRenderState["dirtyRenderState"] --> |"mask"| renderStateBits["State Bits"]
    renderStateBits --> applyRenderState["applyRenderState()"]
    
    applyRenderState --> |"if needed"| setViewport["setViewport"]
    applyRenderState --> |"if needed"| setScissor["setScissorRect"]
    applyRenderState --> |"if needed"| setFrontFace["setFrontFacingWinding"]
    applyRenderState --> |"if needed"| setTriangleFillMode["setTriangleFillMode"]
    applyRenderState --> |"if needed"| setCullMode["setCullMode"]
    applyRenderState --> |"if needed"| setRenderPipeline["setRenderPipelineState"]
    applyRenderState --> |"if needed"| setDepthStencil["setDepthStencilState"]
```

The backend uses a bit field to track which states have changed and need to be reapplied to the render encoder.

Sources: [src/modules/graphics/metal/Graphics.h:147-178](), [src/modules/graphics/metal/Graphics.mm:933-1045]()

## Platform-Specific Considerations

### Device Selection and GPU Switching

On macOS systems with multiple GPUs, the Metal backend can choose between integrated and discrete GPUs:

```mermaid
flowchart TD
    init["Graphics Constructor"] --> isLowPowerPreferred["isLowPowerPreferred()"]
    isLowPowerPreferred --> |"Yes"| findLowPowerGPU["Find Low-Power GPU"]
    isLowPowerPreferred --> |"No"| systemDefault["MTLCreateSystemDefaultDevice()"]
    
    findLowPowerGPU --> |"Found"| lowPowerDevice["Low-Power Device"]
    findLowPowerGPU --> |"Not Found"| systemDefault
    
    systemDefault --> |"Multi-GPU System"| gpuHack["GPU Switching Hack"]
    systemDefault --> device["Metal Device"]
    lowPowerDevice --> device
    gpuHack --> device
```

The backend includes a workaround for macOS systems with multiple GPUs to ensure the high-performance GPU is activated when needed.

Sources: [src/modules/graphics/metal/Graphics.mm:294-343]()

### Metal Feature Support Detection

The Metal backend detects supported features based on device capabilities:

| Feature | Detection Method |
|---------|-----------------|
| Depth comparison sampling | Device family detection |
| Storage textures | Device capabilities |
| Texture buffer format support | Check device support |
| Texture swizzling | API version check |

Sources: [src/modules/graphics/metal/Graphics.mm:884-887](), [src/modules/graphics/metal/Metal.mm:31-471]()

## Related Topics

- [Graphics Core Architecture](#2.1): Overview of the graphics system architecture
- [OpenGL Backend](#2.2): The OpenGL backend implementation
- [Vulkan Backend](#2.3): The Vulkan backend implementation
- [Shader System](#2.5): Details about the shader compilation and uniform handling system
- [Textures and Canvas](#2.6): Information about texture and render target handling

---

# Page: Shader System

# Shader System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/Shader.cpp
- src/modules/graphics/Shader.h
- src/modules/graphics/metal/Buffer.h
- src/modules/graphics/metal/Buffer.mm
- src/modules/graphics/metal/Graphics.h
- src/modules/graphics/metal/Graphics.mm
- src/modules/graphics/metal/Metal.h
- src/modules/graphics/metal/Metal.mm
- src/modules/graphics/metal/Shader.h
- src/modules/graphics/metal/Shader.mm
- src/modules/graphics/metal/ShaderStage.h
- src/modules/graphics/metal/ShaderStage.mm
- src/modules/graphics/metal/Texture.h
- src/modules/graphics/metal/Texture.mm
- src/modules/graphics/opengl/Shader.cpp
- src/modules/graphics/opengl/Shader.h
- src/modules/graphics/vulkan/Buffer.cpp
- src/modules/graphics/vulkan/Buffer.h
- src/modules/graphics/vulkan/Graphics.cpp
- src/modules/graphics/vulkan/Graphics.h
- src/modules/graphics/vulkan/Shader.cpp
- src/modules/graphics/vulkan/Shader.h
- src/modules/graphics/vulkan/ShaderStage.cpp
- src/modules/graphics/vulkan/ShaderStage.h
- src/modules/graphics/vulkan/StreamBuffer.cpp
- src/modules/graphics/vulkan/StreamBuffer.h
- src/modules/graphics/vulkan/Texture.cpp
- src/modules/graphics/vulkan/Texture.h
- src/modules/graphics/vulkan/Vulkan.cpp
- src/modules/graphics/vulkan/Vulkan.h
- src/modules/graphics/wrap_Shader.cpp

</details>



The LÖVE Shader System provides a unified interface for working with GLSL shader programs across multiple graphics backends (Vulkan, OpenGL, and Metal). It handles shader compilation, uniform management, resource binding, and provides standard shaders for common rendering tasks.

For information about individual shader objects, see [Shader Object](#8.1).

## Architecture Overview

The shader system consists of these core components:

- **Shader**: Main class that represents a complete shader program
- **ShaderStage**: Individual compilation units for vertex, pixel, and compute shaders
- **Backend Implementations**: Specialized versions for each graphics API (Vulkan, OpenGL, Metal)

```mermaid
classDiagram
    class Shader {
        +StrongRef<ShaderStage> stages[SHADERSTAGE_MAX_ENUM]
        +UniformInfo* uniforms
        +attach()
        +sendTextures()
        +sendBuffers()
        +getVertexAttributeIndex()
    }
    
    class ShaderStage {
        +ShaderStageType stageType
        +std::string source
        +getSource()
        +getStageType()
    }
    
    class VulkanShader {
        -VkPipeline pipeline
        -VkShaderModule shaderModules[]
        -descriptorSets
    }
    
    class OpenGLShader {
        -GLuint program
        -GLint locations[]
        -textureUnits[]
    }
    
    class MetalShader {
        -id<MTLFunction> functions[]
        -id<MTLRenderPipelineState> pipelines
        -id<MTLComputePipelineState> computePipeline
    }
    
    Shader <|-- VulkanShader
    Shader <|-- OpenGLShader
    Shader <|-- MetalShader
    
    Shader o-- ShaderStage : contains
```

Sources:
- src/modules/graphics/Shader.h
- src/modules/graphics/vulkan/Shader.h:145-268
- src/modules/graphics/opengl/Shader.h:42-122
- src/modules/graphics/metal/Shader.h

## Shader Compilation Process

When a shader is created, it goes through several stages of compilation, specific to each backend:

```mermaid
flowchart TD
    UserGLSL["User GLSL Code"] --> ShaderStage["ShaderStage Creation"]
    ShaderStage --> Shader["Shader Object Creation"]
    Shader --> ValidationGLSL["GLSL Validation (glslang)"]
    
    ValidationGLSL --> BackendCompilation["Backend-specific Compilation"]
    
    BackendCompilation --> VulkanPath["Vulkan Path"]
    BackendCompilation --> OpenGLPath["OpenGL Path"]
    BackendCompilation --> MetalPath["Metal Path"]
    
    VulkanPath --> SPIRV["SPIR-V Generation"]
    SPIRV --> VulkanShaderModule["Vulkan Shader Module"]
    VulkanShaderModule --> VulkanPipeline["Vulkan Pipeline Creation"]
    
    OpenGLPath --> GLCompile["OpenGL Shader Compilation"]
    GLCompile --> GLLinking["Program Linking"]
    
    MetalPath --> SPIRV2["SPIR-V Generation"]
    SPIRV2 --> MSL["Metal Shading Language (SPIRV-Cross)"]
    MSL --> MetalFunction["Metal Shader Function"]
    MetalFunction --> MetalPipeline["Metal Pipeline State"]
    
    Shader --> UniformMapping["Uniform Mapping"]
    Shader --> AttributeMapping["Attribute Mapping"]
    Shader --> ResourceBinding["Resource Binding"]
```

Sources:
- src/modules/graphics/vulkan/Shader.cpp:291-464
- src/modules/graphics/opengl/Shader.cpp:281-347
- src/modules/graphics/metal/Shader.mm:146-271

### Shader Creation Flow

1. **Create Shader Stages**: Each stage (vertex, pixel, compute) is created separately
2. **Validation**: GLSL code is validated using glslang
3. **Backend-Specific Compilation**:
   - **Vulkan**: Compiles to SPIR-V for direct use
   - **OpenGL**: Uses GLSL directly
   - **Metal**: Converts SPIR-V to Metal Shading Language (MSL) using SPIRV-Cross
4. **Reflection**: Extract uniform and attribute information
5. **Resource Allocation**: Allocate descriptor sets, binding points, etc.

Sources:
- src/modules/graphics/vulkan/Shader.cpp:583-631
- src/modules/graphics/opengl/Shader.cpp:63-212
- src/modules/graphics/metal/Shader.mm:274-347

## Uniform System

Uniforms enable communication between CPU and shader code. LÖVE's shader system supports various uniform types:

```mermaid
classDiagram
    class UniformInfo {
        +UniformType baseType
        +uint32 stageMask
        +bool active
        +int location
        +int count
        +int components
        +std::string name
        +void* data
    }
    
    class UniformType {
        <<enumeration>>
        UNIFORM_FLOAT
        UNIFORM_MATRIX
        UNIFORM_INT
        UNIFORM_UINT
        UNIFORM_BOOL
        UNIFORM_SAMPLER
        UNIFORM_STORAGETEXTURE
        UNIFORM_TEXELBUFFER
        UNIFORM_STORAGEBUFFER
    }
    
    UniformInfo --> UniformType : has type
```

Sources:
- src/modules/graphics/Shader.h:136-173
- src/modules/graphics/Shader.h:70-83

### Built-in Uniforms

LÖVE provides several built-in uniforms that are automatically updated:

- **TransformMatrix**: Current transform matrix
- **ProjectionMatrix**: Projection matrix
- **TransformProjectionMatrix**: Combined transform and projection
- **CurrentDPIScale**: Current DPI scale factor
- **ConstantColor**: Current global color
- **ConstantPointSize**: Point size for rendering

The most important built-in uniform is `love_UniformsPerDraw`, which contains transformation matrices and rendering parameters.

Sources:
- src/modules/graphics/Shader.cpp:65-82
- src/modules/graphics/Shader.h:59-67
- src/modules/graphics/Shader.h:183-191

## Backend-Specific Implementation Details

Each graphics backend requires specific handling:

### Vulkan Implementation

The Vulkan implementation uses descriptor sets and pipelines for resource binding:

1. Creates shader modules from SPIR-V
2. Creates descriptor set layouts for uniforms and textures
3. Creates pipeline layouts
4. Creates graphics/compute pipelines on demand

```cpp
// Descriptor set binding for uniforms and textures
void Shader::cmdPushDescriptorSets(VkCommandBuffer commandBuffer, VkPipelineBindPoint bindPoint)
{
    // Bind uniform buffer with dynamic offset
    if (!localUniformData.empty())
    {
        VkDescriptorBufferInfo info = {};
        vgfx->mapLocalUniformData(localUniformData.data(), localUniformData.size(), info);
        
        descriptorBuffers[0].buffer = info.buffer;
        descriptorBuffers[0].range = info.range;
        // ...
    }
    
    // Update descriptor set and bind it
    vkUpdateDescriptorSets(device, descriptorWrites.size(), descriptorWrites.data(), 0, nullptr);
    vkCmdBindDescriptorSets(commandBuffer, bindPoint, pipelineLayout, 0, 1, &currentDescriptorSet, 
                           useLocalUniformOffset ? 1 : 0, &localUniformOffset);
}
```

Sources:
- src/modules/graphics/vulkan/Shader.cpp:369-436
- src/modules/graphics/vulkan/Shader.cpp:170-254

### OpenGL Implementation

OpenGL handles uniforms through direct location-based access:

1. Compiles and links shader program
2. Maps active uniforms to locations
3. Updates uniforms using direct function calls

```cpp
// OpenGL uniform updating
void Shader::updateUniform(const UniformInfo *info, int count, bool internalupdate)
{
    if (current != this && !internalupdate)
    {
        pendingUniformUpdates.push_back(std::make_pair(info, count));
        return;
    }
    
    int location = info->location;
    UniformType type = info->baseType;
    
    if (type == UNIFORM_FLOAT)
    {
        switch (info->components)
        {
        case 1:
            glUniform1fv(location, count, info->floats);
            break;
        case 2:
            glUniform2fv(location, count, info->floats);
            break;
        // ...
    }
    // ...
}
```

Sources:
- src/modules/graphics/opengl/Shader.cpp:63-212
- src/modules/graphics/opengl/Shader.cpp:462-553

### Metal Implementation

Metal uses function constants and buffers:

1. Converts SPIR-V to MSL
2. Creates Metal shader functions
3. Creates render/compute pipeline state objects
4. Binds resources directly to encoder

```cpp
// Metal resource binding
for (const UniformInfo &uniform : activeUniforms)
{
    if (uniform.baseType == UNIFORM_SAMPLER)
    {
        for (int i = 0; i < uniform.count; i++)
        {
            int textureIndex = uniform.location + i;
            int samplerIndex = textureIndex;
            
            id<MTLTexture> texture = getMTLTexture(activeTextures[uniform.resourceIndex + i]);
            
            setTexture(encoder, renderBindings, stage, textureIndex, texture);
            setSampler(encoder, renderBindings, stage, samplerIndex, activeTextures[uniform.resourceIndex + i]);
        }
    }
    // ...
}
```

Sources:
- src/modules/graphics/metal/Shader.mm:1026-1077
- src/modules/graphics/metal/Shader.mm:146-271

## Resource Binding

Shaders bind to several resource types:

```mermaid
flowchart TD
    Shader["Shader"] -->|"binds to"| Resources["Resources"]
    
    Resources --> VertexAttributes["Vertex Attributes"]
    Resources --> Uniforms["Uniform Variables"]
    Resources --> Textures["Texture Samplers"]
    Resources --> StorageTextures["Storage Textures"]
    Resources --> Buffers["Buffers"]
    
    VertexAttributes --> |"position\ntexcoord\ncolor"| VertexData["Vertex Data"]
    Uniforms --> |"transform\ncolor\nparams"| UniformData["Uniform Data"]
    Textures --> |"sample"| TextureData["Texture Data"]
    StorageTextures --> |"read/write"| ImageData["Image Data"]
    Buffers --> |"read/write"| BufferData["Buffer Data"]
```

### Texture Binding

Textures are bound to sampling units for shader use:

```cpp
void Shader::sendTextures(UniformInfo *info, love::graphics::Texture **textures, int count, bool internalupdate)
{
    for (int i = 0; i < count; i++)
    {
        love::graphics::Texture *texture = textures[i];
        applyTexture(info, i, texture, info->baseType, false);
    }
}
```

Sources:
- src/modules/graphics/vulkan/Shader.cpp:418-435
- src/modules/graphics/opengl/Shader.cpp:556-593
- src/modules/graphics/metal/Shader.mm:1169-1203

### Buffer Binding

Buffers can be used in different ways:

1. **Uniform Buffers**: Read-only structured data
2. **Storage Buffers**: Read-write structured data
3. **Texel Buffers**: Buffers accessed like textures

Sources:
- src/modules/graphics/vulkan/Shader.cpp:595-631
- src/modules/graphics/opengl/Shader.cpp:595-626
- src/modules/graphics/metal/Shader.mm:1205-1235

## Standard Shaders

LÖVE provides standard shaders for common rendering tasks:

| Shader Type | Purpose |
|-------------|---------|
| Default | Basic rendering with colors and textures |
| Video | YUV to RGB conversion for video playback |
| Array | Texture array rendering |
| Points | Point primitive rendering |

The default shader provides the `position` and `effect` entry points:

```glsl
// Default vertex shader
vec4 position(mat4 clipSpaceFromLocal, vec4 localPosition) {
    return clipSpaceFromLocal * localPosition;
}

// Default pixel shader
vec4 effect(vec4 color, Image tex, vec2 texcoord, vec2 pixcoord) {
    return color * Texel(tex, texcoord);
}
```

Sources:
- src/modules/graphics/Shader.cpp:1288-1507
- src/modules/graphics/Shader.cpp:217-251
- src/modules/graphics/Shader.cpp:297-311

## Shader Types and Features

LÖVE supports different types of shaders:

1. **Rendering Shaders**: Vertex + Pixel stages for rendering
2. **Compute Shaders**: General purpose GPU computation

Features supported by shaders include:

- Multiple render targets
- Image load/store operations
- Atomic operations
- Buffer storage
- Texture sampling

Sources:
- src/modules/graphics/Shader.h:97-101
- src/modules/graphics/Shader.h:52-57

## Implementation Details

### Uniform Management

Uniform data is handled differently across backends:

- **Vulkan**: Uses descriptor sets and uniform buffers
- **OpenGL**: Uses direct uniform locations
- **Metal**: Uses buffer binding and function constants

```mermaid
flowchart TD
    UserCode["User Code"] -->|"set values"| ShaderAPI["Shader API"]
    ShaderAPI -->|"update"| Backend["Backend-Specific Implementation"]
    
    Backend --> VulkanImpl["Vulkan Implementation"]
    Backend --> OpenGLImpl["OpenGL Implementation"]
    Backend --> MetalImpl["Metal Implementation"]
    
    VulkanImpl -->|"map to buffer"| UBO["Uniform Buffer"]
    UBO -->|"bind"| DescriptorSet["Descriptor Set"]
    
    OpenGLImpl -->|"direct update"| UniformLocations["Uniform Locations"]
    
    MetalImpl -->|"copy to"| MTLBuffer["Metal Buffer"]
    MetalImpl -->|"set constants"| FunctionConstants["Function Constants"]
```

Sources:
- src/modules/graphics/vulkan/Shader.cpp:466-480
- src/modules/graphics/opengl/Shader.cpp:462-553
- src/modules/graphics/metal/Shader.mm:916-988

### Pipeline Caching

The Vulkan and Metal backends use pipeline caching to optimize performance. Pipelines are created for specific combinations of shader and render state, then cached for reuse.

Sources:
- src/modules/graphics/vulkan/Shader.h:200-201
- src/modules/graphics/metal/Shader.h:94-106

## Conclusion

The LÖVE Shader System provides a powerful and flexible way to use custom shaders in games. It abstracts the complexities of different graphics APIs and provides a unified interface for shader management.

By understanding the shader system architecture and components, developers can create custom shaders that work across all supported platforms without worrying about the underlying graphics API details.

Sources:
- src/modules/graphics/Shader.cpp
- src/modules/graphics/Shader.h
- src/modules/graphics/vulkan/Shader.cpp
- src/modules/graphics/opengl/Shader.cpp
- src/modules/graphics/metal/Shader.mm

---

# Page: Textures and Canvas

# Textures and Canvas

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/wrap_Graphics.lua
- src/modules/graphics/wrap_Texture.cpp
- src/modules/image/ImageData.cpp
- src/modules/image/ImageData.h
- src/modules/image/wrap_ImageData.cpp
- src/modules/image/wrap_ImageData.lua
- src/modules/sound/wrap_SoundData.lua

</details>



This page documents the texture and canvas rendering system in LÖVE. It covers the core components that handle image loading, texture management, pixel data manipulation, and off-screen rendering through canvas objects. For shader system information, see [Shader System](#2.5), and for mesh and primitive rendering, see [Mesh and Primitive Rendering](#2.7).

## Overview

The texture and canvas system forms the foundation of LÖVE's graphics capabilities, providing abstractions for GPU-resident image data and off-screen rendering targets. This system enables loading images from files, manipulating pixel data, and creating dynamic content through render-to-texture operations.

```mermaid
flowchart TB
    subgraph "Resource Management"
        ImageData["ImageData (CPU data)"]
        Texture["Texture (GPU data)"]
        Canvas["Canvas (Render Target)"]
    end

    subgraph "Data Flow"
        Load["Image Loading"]
        Render["Rendering"]
        Readback["Pixel Readback"]
    end

    ImageData --> |"upload"| Texture
    Texture <-- |"readback"| ImageData
    Canvas ---|"is a"| Texture
    
    Load --> ImageData
    Render --> Canvas
    Canvas --> Readback
```

Sources: [src/modules/image/ImageData.h:45-153](), [src/modules/graphics/wrap_Texture.cpp:29-457]()

## Texture System

Textures are GPU-resident images that efficiently store pixel data for rendering. LÖVE supports multiple texture types, pixel formats, and filtering modes to accommodate different rendering needs.

### Texture Types

LÖVE supports several texture types that are exposed through the API:

- 2D textures (standard images)
- Array textures (multiple layers)
- Volume textures (3D)
- Cube textures (for skyboxes, reflections)

Each texture type has specific use cases and limitations regarding how they can be created and used.

### Texture Properties

Textures have several key properties:

| Property | Description |
|----------|-------------|
| Dimensions | Width, height, and depth (for 3D textures) |
| Pixel Format | How color data is stored (RGBA8, RGB565, etc.) |
| Mipmaps | Smaller versions of the texture for different viewing distances |
| Filter Modes | How the texture is sampled when scaled (linear, nearest) |
| Wrap Modes | How texture coordinates outside [0,1] are handled |
| DPI Scale | Resolution scaling for high-DPI displays |

Sources: [src/modules/graphics/wrap_Texture.cpp:59-130](), [src/modules/graphics/wrap_Texture.cpp:270-280]()

### Filtering and Wrap Modes

Textures support various filtering and wrap modes to control how they appear when rendered:

```mermaid
flowchart TB
    subgraph "Texture Filtering"
        N["nearest"]
        L["linear"]
        A["anisotropic"]
    end

    subgraph "Mipmapping"
        None["none"]
        NM["nearest (mipmap)"]
        LM["linear (mipmap)"]
    end

    subgraph "Wrap Modes"
        C["clamp"]
        R["repeat"]
        M["mirroredrepeat"]
        CR["clampzero"]
    end

    T["Texture"] --> |"minFilter/magFilter"| N
    T --> |"minFilter/magFilter"| L
    T --> |"anisotropy"| A
    
    T --> |"mipmapFilter"| None
    T --> |"mipmapFilter"| NM
    T --> |"mipmapFilter"| LM
    
    T --> |"wrapU/wrapV/wrapW"| C
    T --> |"wrapU/wrapV/wrapW"| R
    T --> |"wrapU/wrapV/wrapW"| M
    T --> |"wrapU/wrapV/wrapW"| CR
```

Sources: [src/modules/graphics/wrap_Texture.cpp:154-226](), [src/modules/graphics/wrap_Texture.cpp:228-268]()

### Texture Creation and Management

Textures can be created from:
- Image files (PNG, JPEG, etc.)
- ImageData objects (raw pixel data)
- Empty (for later pixel updates)

The texture system manages GPU memory and handles operations like:
- Setting and retrieving filter modes
- Setting and retrieving wrap modes
- Generating mipmaps
- Replacing pixel data

Sources: [src/modules/graphics/wrap_Texture.cpp:375-424](), [src/modules/graphics/wrap_Texture.cpp:366-372]()

## Canvas System

Canvas objects are special textures that can be used as render targets. They allow rendering directly to a texture instead of the screen, enabling techniques like post-processing effects, dynamic textures, and multi-pass rendering.

### Canvas as Render Target

When a canvas is set as the render target, all subsequent drawing operations will render to the canvas instead of the screen.

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant Graphics as "love.graphics"
    participant Canvas as "Canvas"
    participant GPU as "GPU"
    
    Game->>Graphics: "create canvas"
    Graphics->>Canvas: "new(width, height, format)"
    Game->>Graphics: "setCanvas(canvas)"
    Graphics->>GPU: "bind framebuffer"
    Game->>Graphics: "draw()"
    Graphics->>Canvas: "render content"
    Game->>Graphics: "setCanvas()" 
    Graphics->>GPU: "restore default framebuffer"
    Game->>Graphics: "draw(canvas)"
    Graphics->>GPU: "bind canvas as texture"
    Graphics->>GPU: "draw quad"
```

Sources: [src/modules/graphics/wrap_Texture.cpp:459-514]()

### Canvas Pixel Formats

Canvas objects can use various pixel formats for special rendering techniques:

| Format | Description | Use Case |
|--------|-------------|----------|
| RGBA8 | Standard 8-bit per channel | General purpose |
| RGBA16F | 16-bit floating point | HDR rendering |
| RGBA32F | 32-bit floating point | High precision calculations |
| R8 | Single 8-bit channel | Grayscale, masks |
| RG8 | Two 8-bit channels | Special effects |
| Depth | Depth buffer only | Shadow maps |

Sources: [src/modules/graphics/wrap_Texture.cpp:270-319]()

## ImageData System

ImageData represents raw pixel data in CPU memory, allowing direct manipulation of individual pixels. It serves as an intermediary between file formats and GPU textures.

### Pixel Format Support

ImageData supports a wide range of pixel formats:

```mermaid
flowchart TB
    subgraph "RGBA Formats"
        RGBA8["RGBA8_UNORM"]
        RGBA16["RGBA16_UNORM"]
        RGBA16F["RGBA16_FLOAT"]
        RGBA32F["RGBA32_FLOAT"]
    end

    subgraph "Partial Channel Formats"
        R8["R8_UNORM"]
        RG8["RG8_UNORM"]
        R16["R16_UNORM"]
        RG16["RG16_UNORM"]
        R16F["R16_FLOAT"]
        RG16F["RG16_FLOAT"]
        R32F["R32_FLOAT"]
        RG32F["RG32_FLOAT"]
    end

    subgraph "Packed Formats"
        RGBA4["RGBA4_UNORM"]
        RGB5A1["RGB5A1_UNORM"]
        RGB565["RGB565_UNORM"]
        RGB10A2["RGB10A2_UNORM"]
        RG11B10F["RG11B10_FLOAT"]
    end

    ImageData["ImageData"] --> RGBA8
    ImageData --> RGBA16
    ImageData --> RGBA16F
    ImageData --> RGBA32F
    
    ImageData --> R8
    ImageData --> RG8
    ImageData --> R16
    ImageData --> RG16
    ImageData --> R16F
    ImageData --> RG16F
    ImageData --> R32F
    ImageData --> RG32F
    
    ImageData --> RGBA4
    ImageData --> RGB5A1
    ImageData --> RGB565
    ImageData --> RGB10A2
    ImageData --> RG11B10F
```

Sources: [src/modules/image/ImageData.cpp:773-825](), [src/modules/image/ImageData.h:49-57]()

### Pixel Manipulation

ImageData provides methods to read, write, and manipulate pixel data:

- Getting individual pixels
- Setting individual pixels
- Mapping a function over all pixels
- Copying regions between ImageData objects

The system handles pixel format conversions automatically when necessary.

Sources: [src/modules/image/ImageData.cpp:526-559](), [src/modules/image/wrap_ImageData.lua:394-456]()

### ImageData Creation and Management

ImageData can be created from:
- Image files (PNG, JPEG, etc.)
- Raw pixel data
- Empty (for later pixel manipulation)
- From textures (readback)

ImageData objects manage their own memory and provide operations for:
- Encoding to file formats
- Decoding from file formats
- Cloning
- Pixel manipulation

Sources: [src/modules/image/ImageData.cpp:36-84](), [src/modules/image/ImageData.cpp:170-239](), [src/modules/graphics/wrap_Texture.cpp:426-457]()

## Data Flow Between Components

The texture and canvas system components interact in a well-defined flow:

```mermaid
flowchart LR
    subgraph "CPU Memory"
        Files["Image Files"]
        ImgData["ImageData"]
    end
    
    subgraph "GPU Memory"
        Tex["Texture"]
        Can["Canvas"]
    end
    
    Files -->|"decode"| ImgData
    ImgData -->|"encode"| Files
    
    ImgData -->|"upload"| Tex
    Tex -->|"readback"| ImgData
    
    Tex --- |"is a"| Can
    Can -->|"render to"| Can
```

Sources: [src/modules/image/ImageData.cpp:108-168](), [src/modules/graphics/wrap_Texture.cpp:426-457](), [src/modules/graphics/wrap_Texture.cpp:459-514]()

## Common Operations

### Texture Sampling Configuration

Textures (including Canvas objects) can be configured for optimal rendering quality:

```mermaid
flowchart TB
    subgraph "Texture"
        T["texture:setFilter(min, mag, anisotropy)"]
        M["texture:setMipmapFilter(filter, sharpness)"]
        W["texture:setWrap(u, v, w)"]
    end

    T --> |"controls"| Sampling["Texture Sampling Quality"]
    M --> |"controls"| Sampling
    W --> |"controls"| Sampling
```

Sources: [src/modules/graphics/wrap_Texture.cpp:154-268]()

### Rendering to Canvas

The canvas system enables multi-pass rendering and dynamic texture creation:

```mermaid
flowchart LR
    subgraph "Canvas Usage"
        direction TB
        C1["Create Canvas"]
        C2["Set as Target"]
        C3["Draw to Canvas"]
        C4["Restore Default Target"]
        C5["Use Canvas as Texture"]
        
        C1 --> C2 --> C3 --> C4 --> C5
    end
    
    subgraph "Implementation Methods"
        M1["love.graphics.newCanvas()"]
        M2["love.graphics.setCanvas(canvas)"]
        M3["love.graphics.draw(), etc."]
        M4["love.graphics.setCanvas()"]
        M5["love.graphics.draw(canvas)"]
        
        M1 -.-> C1
        M2 -.-> C2
        M3 -.-> C3
        M4 -.-> C4
        M5 -.-> C5
    end
```

Sources: [src/modules/graphics/wrap_Texture.cpp:459-514]()

### Texture Pixel Replacement

Textures can have their pixel data updated dynamically:

```mermaid
sequenceDiagram
    participant G as "Game Code"
    participant ID as "ImageData"
    participant T as "Texture"
    
    G->>ID: "Create/modify"
    G->>T: "texture:replacePixels(imageData)"
    T->>T: "Update GPU texture data"
    
    Note over G,T: For dynamic textures
```

Sources: [src/modules/graphics/wrap_Texture.cpp:375-424]()

## Integration with Graphics Pipeline

The texture and canvas system integrates with the rest of the graphics pipeline:

```mermaid
flowchart TB
    subgraph "Resource Creation"
        ImgData["ImageData"]
        Tex["Texture"]
        Can["Canvas"]
        Sha["Shader"]
    end
    
    subgraph "Rendering Pipeline"
        Bind["Bind Resources"]
        Draw["Issue Draw Calls"]
        Present["Present Frame"]
    end
    
    ImgData -->|"create from"| Tex
    Tex -->|"use as"| Can
    
    Tex -->|"bind"| Bind
    Can -->|"bind as target"| Bind
    Sha -->|"bind"| Bind
    
    Bind --> Draw --> Present
```

Sources: [src/modules/graphics/wrap_Texture.cpp](), [src/modules/graphics/wrap_Graphics.lua]()

---

# Page: Mesh and Primitive Rendering

# Mesh and Primitive Rendering

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/Buffer.cpp
- src/modules/graphics/Buffer.h
- src/modules/graphics/Mesh.cpp
- src/modules/graphics/Mesh.h
- src/modules/graphics/ParticleSystem.cpp
- src/modules/graphics/ParticleSystem.h
- src/modules/graphics/SpriteBatch.cpp
- src/modules/graphics/SpriteBatch.h
- src/modules/graphics/opengl/Buffer.cpp
- src/modules/graphics/opengl/Buffer.h
- src/modules/graphics/vertex.cpp
- src/modules/graphics/vertex.h
- src/modules/graphics/wrap_Mesh.cpp
- src/modules/graphics/wrap_ParticleSystem.cpp
- src/modules/graphics/wrap_SpriteBatch.cpp
- src/modules/graphics/wrap_SpriteBatch.h

</details>



This document explains the mesh and primitive rendering system in LÖVE, focusing on how geometry is defined, stored, and rendered to the screen. For information about textures used in rendering these primitives, see [Textures and Canvas](#2.6).

## Overview

LÖVE's mesh and primitive rendering system provides methods to create, manipulate, and draw arbitrary vertex geometry. Three primary classes provide geometry rendering capabilities:

1. **Mesh** - For rendering arbitrary vertex geometry with full control
2. **SpriteBatch** - For efficiently rendering many instances of the same texture
3. **ParticleSystem** - For rendering particle effects

All three use a common underlying architecture for vertex storage, attribute management, and drawing commands.

Sources: [src/modules/graphics/Mesh.h:46-51](), [src/modules/graphics/SpriteBatch.h:49-55](), [src/modules/graphics/ParticleSystem.h:48-53]()

## Core Components

### Primitive Types

LÖVE supports several fundamental rendering primitives that determine how vertices are interpreted and drawn:

```mermaid
graph LR
    subgraph "Primitive Types"
        T["PRIMITIVE_TRIANGLES"] --- TS["PRIMITIVE_TRIANGLE_STRIP"]
        TS --- TF["PRIMITIVE_TRIANGLE_FAN"]
        TF --- P["PRIMITIVE_POINTS"]
    end
```

| Primitive Type | Description |
|----------------|-------------|
| `PRIMITIVE_TRIANGLES` | Each group of 3 vertices forms a separate triangle |
| `PRIMITIVE_TRIANGLE_STRIP` | After the first triangle, each new vertex forms a triangle with the previous two vertices |
| `PRIMITIVE_TRIANGLE_FAN` | After the first triangle, each new vertex forms a triangle with the first vertex and the previous vertex |
| `PRIMITIVE_POINTS` | Each vertex is rendered as a separate point |

Sources: [src/modules/graphics/vertex.h:87-94](), [src/modules/graphics/vertex.cpp:403-410]()

### Vertex Attributes

Vertices in LÖVE meshes can have various attributes such as position, texture coordinates, and color:

```mermaid
classDiagram
    class VertexAttributes {
        +enableBits: uint32
        +instanceBits: uint32
        +attribs[MAX]: VertexAttributeInfo
        +bufferLayouts[MAX]: VertexBufferLayout
        +set(index, format, offset, bufferIndex)
        +disable(index)
    }

    class BuiltinVertexAttribute {
        ATTRIB_POS = 0
        ATTRIB_TEXCOORD = 1
        ATTRIB_COLOR = 2
    }
    
    class DataFormat {
        FLOAT
        FLOAT_VEC2
        FLOAT_VEC3
        FLOAT_VEC4
        UNORM8_VEC4
        etc...
    }

    VertexAttributes "1" -- "*" BuiltinVertexAttribute: configures
    VertexAttributes "1" -- "*" DataFormat: uses
```

The most common vertex format is `XYf_STf_RGBAub` which includes:
- Position (x, y) as floats
- Texture coordinates (s, t) as floats
- Color (r, g, b, a) as normalized bytes

Sources: [src/modules/graphics/vertex.h:42-49](), [src/modules/graphics/vertex.h:254-262](), [src/modules/graphics/Buffer.cpp:298-334]()

## Buffer System

The Buffer class provides memory management for vertex data and other GPU resources.

```mermaid
classDiagram
    class Buffer {
        +getSize(): size_t
        +getArrayLength(): size_t
        +getArrayStride(): size_t
        +map(MapType, offset, size): void*
        +unmap(usedOffset, usedSize)
        +fill(offset, size, data): bool
    }
    
    class DataMember {
        +decl: DataDeclaration
        +info: DataFormatInfo
        +offset: size_t
        +size: size_t
    }
    
    class DataDeclaration {
        +name: string
        +format: DataFormat
        +arrayLength: int
        +bindingLocation: int
    }
    
    Buffer "1" *-- "*" DataMember: contains
    DataMember "1" *-- "1" DataDeclaration: uses
```

Buffers provide a uniform interface for managing GPU memory across different backend implementations and usage patterns.

Sources: [src/modules/graphics/Buffer.h:46-56](), [src/modules/graphics/Buffer.h:76-91](), [src/modules/graphics/Buffer.cpp:35-246]()

## Mesh System

The Mesh class is the central component for rendering arbitrary vertex geometry:

```mermaid
classDiagram
    class Mesh {
        +getVertexCount(): size_t
        +getVertexStride(): size_t
        +getVertexBuffer(): Buffer*
        +setAttributeEnabled(name, enable)
        +attachAttribute(name, buffer, mesh, attachName)
        +detachAttribute(name)
        +setVertexMap(map)
        +setDrawMode(mode)
        +draw(gfx, matrix)
    }
    
    class BufferAttribute {
        +name: string
        +buffer: StrongRef<Buffer>
        +mesh: StrongRef<Mesh>
        +nameInBuffer: string
        +indexInBuffer: int
        +step: AttributeStep
        +bindingLocation: int
        +enabled: bool
    }
    
    class Drawable {
        +draw(gfx, matrix)
    }
    
    Drawable <|-- Mesh
    Mesh "1" *-- "*" BufferAttribute: contains
    Mesh "1" --> "1" Buffer: vertexBuffer
    Mesh "1" --> "0..1" Buffer: indexBuffer
    Mesh "1" --> "0..1" Texture: texture
```

### Creating and Using Meshes

A mesh can be created in several ways:
1. With pre-defined vertex data
2. With a specified number of vertices
3. With custom buffer attributes

The vertex data is stored in the vertex buffer and organized according to the vertex format. Optionally, an index buffer can be used to specify the rendering order of vertices.

Sources: [src/modules/graphics/Mesh.h:50-82](), [src/modules/graphics/Mesh.cpp:48-136]()

### Drawing Process

When a mesh is drawn, it goes through several stages:

```mermaid
flowchart TD
    A["mesh:draw()"] --> B["Prepare State"]
    B --> C["Update Attributes"]
    C --> D["Flush Data to GPU"]
    D --> E["Configure Transform"]
    E --> F1["Draw Indexed?"]
    F1 -->|"Yes"| G1["Create DrawIndexedCommand"]
    F1 -->|"No"| G2["Create DrawCommand"]
    G1 --> H1["gfx->draw(cmd)"]
    G2 --> H2["gfx->draw(cmd)"]
```

The draw process involves:
1. Preparing the rendering state (shaders, vertex attributes)
2. Flushing any modified vertex data to the GPU
3. Setting up transformation matrices
4. Creating and submitting draw commands to the graphics backend

Sources: [src/modules/graphics/Mesh.cpp:715-843]()

## SpriteBatch

SpriteBatch is a specialized class for efficiently rendering multiple sprites that share the same texture:

```mermaid
classDiagram
    class SpriteBatch {
        +add(matrix, index): int
        +add(quad, matrix, index): int
        +clear()
        +flush()
        +setTexture(texture)
        +setColor(color)
        +draw(gfx, matrix)
    }
    
    class Drawable {
        +draw(gfx, matrix)
    }
    
    Drawable <|-- SpriteBatch
    SpriteBatch "1" --> "1" Texture: texture
    SpriteBatch "1" --> "1" Buffer: array_buf
```

SpriteBatch works by creating a single mesh internally that contains all sprite vertices. When sprites are added, modified, or removed, the internal vertex buffer is updated accordingly. When drawn, the entire batch is rendered with a single draw call, making it highly efficient for rendering many sprites.

Sources: [src/modules/graphics/SpriteBatch.h:49-55](), [src/modules/graphics/SpriteBatch.cpp:41-438]()

## ParticleSystem

ParticleSystem is used for particle effects and uses mesh rendering internally:

```mermaid
classDiagram
    class ParticleSystem {
        +update(dt)
        +emit(count)
        +setEmissionRate(rate)
        +setParticleLifetime(min, max)
        +setDirection(direction)
        +setSpeed(min, max)
        +draw(gfx, matrix)
    }
    
    class Particle {
        +position: Vector2
        +velocity: Vector2
        +lifetime: float
        +rotation: float
        +color: Colorf
    }
    
    class Drawable {
        +draw(gfx, matrix)
    }
    
    Drawable <|-- ParticleSystem
    ParticleSystem "1" *-- "*" Particle: manages
    ParticleSystem "1" --> "1" Texture: texture
    ParticleSystem "1" --> "1" Buffer: buffer
```

The ParticleSystem creates and manages a pool of particles, each with properties like position, velocity, and color. When updated, particles are moved according to their properties and physics. When drawn, the system creates a mesh from the active particles and renders it.

Sources: [src/modules/graphics/ParticleSystem.h:48-53](), [src/modules/graphics/ParticleSystem.cpp:56-1186]()

## Vertex Data Storage

All three primitive rendering classes (Mesh, SpriteBatch, and ParticleSystem) use a common pattern for vertex data storage:

```mermaid
flowchart TD
    subgraph "Common Vertex Storage Pattern"
        A["Create/Allocate CPU Memory"] --> B["Modify Vertex Data in CPU Memory"]
        B --> C["Track Modified Regions"]
        C --> D["Flush Modified Data to GPU"]
        D --> E["Draw Using GPU Buffer"]
    end
```

This pattern allows for efficient updates by only transferring modified data to the GPU, while maintaining a CPU-side copy for modifications.

Sources: [src/modules/graphics/Mesh.cpp:402-435](), [src/modules/graphics/SpriteBatch.cpp:182-195](), [src/modules/graphics/ParticleSystem.cpp:911-1186]()

## Buffer Usage and Data Flow

When rendering primitives, data flows through several layers before reaching the GPU:

```mermaid
flowchart TD
    subgraph "User Code"
        A1["Create Mesh/SpriteBatch/ParticleSystem"]
        A2["Modify Vertex Data"]
        A3["Set Attributes"]
        A4["Draw"]
    end
    
    subgraph "LÖVE Graphics Layer"
        B1["CPU Memory Management"]
        B2["Buffer Management"]
        B3["Attribute Configuration"]
        B4["Draw Command Creation"]
    end
    
    subgraph "Graphics Backend"
        C1["OpenGL/Vulkan/Metal Implementation"]
        C2["Buffer Objects"]
        C3["Vertex Attributes"]
        C4["Draw Calls"]
    end
    
    A1 --> B1
    A2 --> B1
    A3 --> B3
    A4 --> B4
    
    B1 --> B2
    B2 --> C2
    B3 --> C3
    B4 --> C4
```

This layered approach provides flexibility and cross-platform compatibility while allowing for efficient rendering.

Sources: [src/modules/graphics/Mesh.cpp:715-843](), [src/modules/graphics/opengl/Buffer.cpp:69-326]()

## Advanced Features

### Vertex Attribute Management

Meshes support attaching attributes from external buffers, allowing for complex rendering techniques:

```mermaid
flowchart LR
    subgraph "Mesh A"
        A1["Vertex Buffer"]
        A2["Attribute: position"]
        A3["Attribute: texcoord"]
    end
    
    subgraph "Mesh B"
        B1["Vertex Buffer"]
        B2["Attribute: position"]
        B3["Attribute: color"]
    end
    
    subgraph "External Buffer"
        C1["Custom Attribute Data"]
    end
    
    A1 --> A2
    A1 --> A3
    B1 --> B2
    B1 --> B3
    
    C1 -->|"attachAttribute()"| A2
    C1 -->|"attachAttribute()"| B3
```

This allows for sharing attribute data between meshes or using specialized buffers for specific attributes.

Sources: [src/modules/graphics/Mesh.cpp:307-365](), [src/modules/graphics/Mesh.cpp:664-780]()

### Instanced Rendering

LÖVE supports instanced rendering, where a single mesh is drawn multiple times with different attributes:

```mermaid
flowchart LR
    subgraph "Mesh"
        A1["Vertex Buffer"]
        A2["Per-Vertex Attributes"]
    end
    
    subgraph "Instance Attributes"
        B1["Per-Instance Buffer"]
        B2["Per-Instance Attributes"]
    end
    
    A1 --> A2
    B1 --> B2
    
    A2 --> C["drawInstanced()"]
    B2 --> C
    
    C --> D["Multiple Rendered Instances"]
```

This is accomplished by setting certain attributes to use `STEP_PER_INSTANCE` instead of `STEP_PER_VERTEX`.

Sources: [src/modules/graphics/Mesh.cpp:720-728](), [src/modules/graphics/vertex.h:96-100]()

## Conclusion

The mesh and primitive rendering system in LÖVE provides a flexible and efficient way to create and render 2D graphics. It supports a wide range of features, from simple triangle rendering to complex particle systems and instanced rendering.

By understanding how Mesh, SpriteBatch, and ParticleSystem work and interact with the buffer system, developers can create optimized and visually rich 2D games using LÖVE.

Sources: [src/modules/graphics/Mesh.cpp:36-847](), [src/modules/graphics/SpriteBatch.cpp:41-438](), [src/modules/graphics/ParticleSystem.cpp:56-1186]()

---

# Page: Vertex and Buffer System

# Vertex and Buffer System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/graphics/Buffer.cpp
- src/modules/graphics/Buffer.h
- src/modules/graphics/Graphics.cpp
- src/modules/graphics/Graphics.h
- src/modules/graphics/Texture.cpp
- src/modules/graphics/Texture.h
- src/modules/graphics/opengl/Buffer.cpp
- src/modules/graphics/opengl/Buffer.h
- src/modules/graphics/opengl/Graphics.cpp
- src/modules/graphics/opengl/Graphics.h
- src/modules/graphics/opengl/OpenGL.cpp
- src/modules/graphics/opengl/OpenGL.h
- src/modules/graphics/opengl/Texture.cpp
- src/modules/graphics/opengl/Texture.h
- src/modules/graphics/vertex.cpp
- src/modules/graphics/vertex.h
- src/modules/graphics/wrap_Graphics.cpp

</details>



The Vertex and Buffer System in LÖVE provides a comprehensive framework for managing GPU memory and handling vertex data for rendering graphics. It abstracts the complexities of interacting with graphics hardware while offering powerful features for efficient rendering.

This page covers the Buffer and Vertex components of LÖVE's graphics system. For information about higher-level mesh rendering, see [Mesh and Primitive Rendering](#2.7), and for shader details, refer to the [Shader System](#2.5).

## Core Components

```mermaid
graph TD
    subgraph "Vertex and Buffer System"
        Buffer["Buffer"]
        VA["Vertex Attributes"]
        BD["Buffer Data"]
        VF["Vertex Formats"]
        BB["Buffer Bindings"]
    end
    
    Buffer -->|"defines"| BD
    VA -->|"interprets"| BD
    VF -->|"structures"| VA
    Buffer -->|"used with"| BB
    VA -->|"referenced by"| BB
    
    subgraph "Graphics Pipeline"
        DC["Draw Commands"]
        DR["Drawing API"]
    end
    
    BB -->|"used in"| DC
    DC -->|"executed via"| DR
```

Sources: [src/modules/graphics/Buffer.h:45-147](), [src/modules/graphics/vertex.h:19-298](), [src/modules/graphics/Graphics.h:248-287]()

### Buffer Class

The `Buffer` class represents a block of GPU-owned memory. It serves as a central component for efficiently transferring and storing data on the GPU.

```mermaid
classDiagram
    class Buffer {
        +size_t size
        +uint32 usageFlags
        +BufferDataUsage dataUsage
        +size_t arrayLength
        +size_t arrayStride
        +bool mapped
        +void* map(MapType, size_t, size_t)
        +void unmap(size_t, size_t)
        +bool fill(size_t, size_t, void*)
        +void copyTo(Buffer*, size_t, size_t, size_t)
    }
    
    class OpenGLBuffer {
        -GLuint buffer
        -GLuint texture
        -GLenum target
        -BufferUsage mapUsage
        +void* map(MapType, size_t, size_t)
        +void unmap(size_t, size_t)
        +bool fill(size_t, size_t, void*)
    }
    
    Buffer <|-- OpenGLBuffer
```

Sources: [src/modules/graphics/Buffer.h:45-147](), [src/modules/graphics/opengl/Buffer.h:42-86](), [src/modules/graphics/Buffer.cpp:35-46]()

## Buffer Types and Usage

Buffers can be created with different usage flags to indicate how they will be used in the rendering pipeline.

| Buffer Type | Usage Flag | Description |
|-------------|------------|-------------|
| Vertex Buffer | BUFFERUSAGEFLAG_VERTEX | Stores vertex data for rendering |
| Index Buffer | BUFFERUSAGEFLAG_INDEX | Stores vertex indices for indexed rendering |
| Texel Buffer | BUFFERUSAGEFLAG_TEXEL | Stores texture data accessible in shaders |
| Shader Storage Buffer | BUFFERUSAGEFLAG_SHADER_STORAGE | General-purpose storage for compute shaders |
| Indirect Arguments | BUFFERUSAGEFLAG_INDIRECT_ARGUMENTS | Stores parameters for indirect draw calls |

Sources: [src/modules/graphics/vertex.h:68-77](), [src/modules/graphics/Buffer.cpp:47-73]()

### Buffer Data Usage

Buffers also have a data usage parameter that hints at the expected update frequency:

| Data Usage | Description |
|------------|-------------|
| BUFFERDATAUSAGE_STATIC | Data that rarely changes (initialized once, used many times) |
| BUFFERDATAUSAGE_DYNAMIC | Data that changes occasionally (modified sometimes, used many times) |
| BUFFERDATAUSAGE_STREAM | Data that changes frequently (modified often, used a few times) |
| BUFFERDATAUSAGE_READBACK | Buffer designed for reading data back from the GPU |

Sources: [src/modules/graphics/vertex.h:112-119](), [src/modules/graphics/Buffer.cpp:40-41]()

## Vertex System

The Vertex System defines how vertex data is structured and interpreted by the GPU.

### Vertex Attributes

Vertex attributes define the components of vertex data:

```mermaid
graph TD
    subgraph "Vertex Attributes"
        ATTRIB_POS["ATTRIB_POS (0)"]
        ATTRIB_TEXCOORD["ATTRIB_TEXCOORD (1)"]
        ATTRIB_COLOR["ATTRIB_COLOR (2)"]
    end
    
    subgraph "Vertex Data"
        XY["Position (x,y)"]
        ST["TexCoord (s,t)"]
        RGBA["Color (r,g,b,a)"]
    end
    
    ATTRIB_POS -->|"maps to"| XY
    ATTRIB_TEXCOORD -->|"maps to"| ST
    ATTRIB_COLOR -->|"maps to"| RGBA
```

Sources: [src/modules/graphics/vertex.h:43-49](), [src/modules/graphics/vertex.h:51-56](), [src/modules/graphics/opengl/OpenGL.cpp:575-602]()

### Vertex Formats

LÖVE provides predefined vertex formats for common use cases:

| Format | Components | Description |
|--------|------------|-------------|
| XYf | x, y (float) | 2D position |
| XYZf | x, y, z (float) | 3D position |
| RGBAub | r, g, b, a (uint8) | Color |
| STf_RGBAub | s, t (float), color | Texture coordinates + color |
| XYf_STf | x, y, s, t (float) | Position + texture coordinates |
| XYf_STf_RGBAub | x, y, s, t, color | Position + texture coordinates + color |

Sources: [src/modules/graphics/vertex.h:204-217](), [src/modules/graphics/vertex.h:231-276](), [src/modules/graphics/vertex.cpp:40-58]()

## Data Flow

The following diagram illustrates the data flow during rendering:

```mermaid
flowchart TD
    subgraph "CPU Memory"
        VD["Vertex Data"]
        ID["Index Data"]
    end
    
    subgraph "Buffer Creation"
        NB["newBuffer()"]
        BI["Buffer Instance"]
    end
    
    subgraph "Buffer Operations"
        MAP["map()"]
        FILL["fill()"]
        UNMAP["unmap()"]
    end
    
    subgraph "Rendering Pipeline"
        VA["setVertexAttributes()"]
        BB["Buffer Bindings"]
        DC["Draw Command"]
        D["draw()/drawIndexed()"]
    end
    
    subgraph "GPU Processing"
        VBO["Vertex Buffer"]
        IBO["Index Buffer"]
        DRAW["GPU Draw"]
    end
    
    VD -->|"initial data"| NB
    ID -->|"initial data"| NB
    NB --> BI
    
    BI -->|"modify"| MAP
    MAP -->|"write data"| UNMAP
    VD -->|"update data"| FILL
    ID -->|"update data"| FILL
    FILL -->|"modifies"| BI
    
    BI -->|"reference"| BB
    VA -->|"interprets"| BB
    BB -->|"used in"| DC
    DC -->|"executed via"| D
    
    BI -->|"becomes"| VBO & IBO
    D -->|"uses"| VBO & IBO
    VBO & IBO -->|"used by"| DRAW
```

Sources: [src/modules/graphics/opengl/Graphics.cpp:568-596](), [src/modules/graphics/opengl/Graphics.cpp:624-645](), [src/modules/graphics/Buffer.cpp:53-82]()

## Buffer Operations

### Creating Buffers

Buffers are created using the `newBuffer` method in the Graphics class:

```lua
-- In Lua
buffer = love.graphics.newBuffer(format, size, data, usage)
```

Which maps to C++ code:

Sources: [src/modules/graphics/Graphics.h:454-469](), [src/modules/graphics/Graphics.cpp:447-452](), [src/modules/graphics/opengl/Graphics.cpp:176-179]()

### Buffer Manipulation

| Operation | Description |
|-----------|-------------|
| map | Maps buffer memory for CPU access |
| unmap | Unmaps previously mapped buffer memory |
| fill | Fills a portion of the buffer with data |
| copyTo | Copies data from one buffer to another |

Sources: [src/modules/graphics/Buffer.h:107-118](), [src/modules/graphics/opengl/Buffer.cpp:53-56]()

### Buffer Mapping

Buffer mapping allows direct CPU access to GPU memory. There are two mapping types:

| Map Type | Description |
|----------|-------------|
| MAP_WRITE_INVALIDATE | Maps for writing, previous contents discarded |
| MAP_READ_ONLY | Maps for reading data from the GPU |

Sources: [src/modules/graphics/Buffer.h:57-61](), [src/modules/graphics/Buffer.cpp:43-44]()

## Drawing with Buffers

### Vertex Attributes

The vertex attributes system describes the structure of vertex data:

```mermaid
classDiagram
    class VertexAttributes {
        +uint32 enableBits
        +uint32 instanceBits
        +VertexAttributeInfo attribs[MAX]
        +BufferLayout bufferLayouts[MAX]
        +bool isEnabled(int)
    }
    
    class VertexAttributeInfo {
        +uint16 offsetFromVertex
        +uint8 bufferIndex
        +uint8 format
        +DataFormat getFormat()
    }
    
    class BufferLayout {
        +size_t stride
        +AttributeStep step
    }
    
    VertexAttributes --> VertexAttributeInfo
    VertexAttributes --> BufferLayout
```

Sources: [src/modules/graphics/vertex.h:306-392](), [src/modules/graphics/vertex.h:300-301]()

### Buffer Bindings

Buffer bindings associate buffers with specific attribute locations:

```cpp
struct BufferBindings
{
    static const uint32 MAX = 32;
    uint32 useBits = 0;
    
    struct
    {
        Resource *buffer;
        size_t offset;
    } info[MAX];
    
    // Methods...
};
```

Sources: [src/modules/graphics/vertex.h:278-297]()

### Draw Commands

The Graphics class provides methods to draw using buffers:

```cpp
// Non-indexed drawing
void Graphics::draw(const DrawCommand &cmd);

// Indexed drawing
void Graphics::draw(const DrawIndexedCommand &cmd);

// Drawing quads
void Graphics::drawQuads(int start, int count, VertexAttributesID attributesID,
                        const BufferBindings &buffers, love::graphics::Texture *texture);
```

Sources: [src/modules/graphics/Graphics.h:248-287](), [src/modules/graphics/opengl/Graphics.cpp:568-622](), [src/modules/graphics/opengl/Graphics.cpp:647-696]()

## Implementation Details

### OpenGL Buffer Implementation

In the OpenGL backend, buffers are implemented using OpenGL buffer objects:

```cpp
// Creating a buffer
GLuint buffer = 0;
glGenBuffers(1, &buffer);
glBindBuffer(target, buffer);
glBufferData(target, size, data, glUsage);
```

Sources: [src/modules/graphics/opengl/Buffer.cpp:69-88](), [src/modules/graphics/opengl/Buffer.cpp:147-166]()

### Vertex Attribute Processing

The OpenGL backend processes vertex attributes by setting up vertex attribute pointers:

```cpp
void OpenGL::setVertexAttributes(const VertexAttributes &attributes, const BufferBindings &buffers) {
    // Sets up vertex attributes using:
    // - glEnableVertexAttribArray
    // - glVertexAttribPointer/glVertexAttribIPointer
    // - glVertexAttribDivisor
}
```

Sources: [src/modules/graphics/opengl/OpenGL.cpp:695-756]()

### Buffer Mapping Implementation

Buffer mapping implementation differs based on the backend:

```cpp
void *OpenGLBuffer::map(MapType maptype, size_t offset, size_t size) {
    // OpenGL implementation using:
    // - glMapBufferRange or glMapBuffer
    // - GL_MAP_READ_BIT, GL_MAP_WRITE_BIT, GL_MAP_INVALIDATE_RANGE_BIT, etc.
}
```

Sources: [src/modules/graphics/opengl/Buffer.cpp:246-299]()

## Performance Considerations

- Use the appropriate buffer data usage pattern (STATIC, DYNAMIC, STREAM)
- Minimize buffer updates during rendering
- Use vertex indexing for geometry with shared vertices
- Batch similar draw calls when possible
- Consider memory alignment requirements for optimal performance
- Use instanced rendering for repeated geometry with variations

## Common Issues and Solutions

- Ensure buffers are unmapped before rendering
- Check that vertex formats match shader expectations
- Verify buffer sizes are adequate for your data
- Be aware of alignment requirements for structured data
- Handle buffer mapping errors appropriately
- Ensure index data uses supported formats (uint16 or uint32)

## Related Systems

- [Mesh and Primitive Rendering](#2.7) - Higher-level rendering abstractions
- [Shader System](#2.5) - Programmable shader pipeline
- [Graphics Core Architecture](#2.1) - Overall graphics system design

---

# Page: Physics System

# Physics System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changes.txt
- src/modules/physics/box2d/Body.cpp
- src/modules/physics/box2d/Body.h
- src/modules/physics/box2d/Physics.cpp
- src/modules/physics/box2d/Physics.h
- src/modules/physics/box2d/World.cpp
- src/modules/physics/box2d/World.h
- src/modules/physics/box2d/wrap_Body.cpp
- src/modules/physics/box2d/wrap_Body.h
- src/modules/physics/box2d/wrap_Physics.cpp
- src/modules/physics/box2d/wrap_Physics.h
- src/modules/physics/box2d/wrap_World.cpp
- src/modules/physics/box2d/wrap_World.h

</details>



The Physics System in LÖVE provides a 2D rigid body physics simulation through integration with Box2D. This module allows for realistic physics behavior including collisions, joints, forces, impulses, and various physical constraints. The physics system is separate from but works alongside the [Graphics System](#2) to provide a complete game development environment.

## Core Architecture

The LÖVE physics system is a wrapper around the Box2D library, translating C++ Box2D functionality into Lua-accessible components. The system manages physical simulations in a separate space from rendering, with built-in unit scaling to handle the conversion between pixel coordinates and physics simulation units (meters).

```mermaid
classDiagram
    class Physics["Physics Module (love.physics)"] {
        +newWorld()
        +newBody()
        +newShapes()
        +newJoints()
        +setMeter()
        +getMeter()
    }
    
    class World {
        +update(dt)
        +setGravity()
        +getContacts()
        +rayCast()
        +queryShapesInArea()
        +setCallbacks()
    }
    
    class Body {
        +getPosition()
        +setPosition()
        +applyForce()
        +applyImpulse()
        +getType()
        +setType()
    }
    
    class Shape {
        <<abstract>>
        +getType()
        +setDensity()
        +setFriction()
        +setRestitution()
    }
    
    class Contact {
        +isTouching()
        +getNormal()
        +getPositions()
        +getFriction()
        +getRestitution()
    }
    
    World "1" o-- "*" Body : contains
    Body "1" o-- "*" Shape : has
    World "1" o-- "*" Joint : contains
    World "1" o-- "*" Contact : manages
    
    Shape <|-- CircleShape
    Shape <|-- PolygonShape
    Shape <|-- EdgeShape
    Shape <|-- ChainShape
    
    Physics ..> World : creates
    Physics ..> Body : creates
    Physics ..> Shape : creates
    Physics ..> Joint : creates
```

Sources: src/modules/physics/box2d/Physics.h:56-473, src/modules/physics/box2d/World.h:59-348, src/modules/physics/box2d/Body.h:49-432

## Core Components and Relationships

### Physics Module

The Physics module (`love.physics`) is the entry point to the physics system. It provides factory methods to create worlds, bodies, and joints, and handles global settings like the meter scale. This module is implemented in `Physics.cpp` and exposed to Lua through `wrap_Physics.cpp`.

### World

The World is the container for all physics objects and is responsible for the simulation. It holds and manages:

- Bodies (physical entities with position and movement properties)
- Joints (constraints between bodies)
- Contacts (information about collisions between shapes)

The World handles collision detection, forces, and runs the simulation steps that update the physics state.

### Bodies

Bodies represent physical objects in the simulation. Each Body has:

- A position and orientation
- Linear and angular velocity
- Mass properties
- Type (static, dynamic, or kinematic)

Bodies themselves don't have collision geometry - this is provided by attaching one or more Shapes to them.

### Shapes

Shapes define the collision geometry for Bodies. Types include:

- CircleShape
- PolygonShape (including rectangles)
- EdgeShape
- ChainShape

Shapes have properties like density, friction, and restitution (bounciness).

### Joints

Joints constrain the movement of bodies relative to each other. LÖVE supports various joint types:

- DistanceJoint
- RevoluteJoint
- PrismaticJoint
- MouseJoint
- PulleyJoint
- GearJoint
- WeldJoint
- WheelJoint
- RopeJoint
- MotorJoint

Each type of joint provides different constraints and behaviors.

### Contacts

Contacts represent collision points between shapes. They provide information about the collision like contact points, normal vectors, and friction.

Sources: src/modules/physics/box2d/Physics.cpp:37-474, src/modules/physics/box2d/World.cpp:39-759, src/modules/physics/box2d/Body.cpp:40-596

## Key Concepts

### Physics Space vs. Pixel Space

Box2D operates in meters for optimal simulation, while LÖVE games typically use pixels. The physics system automatically handles this conversion with a scale factor:

```mermaid
graph LR
    pixelSpace["Pixel Space (LÖVE)"] <--> |"scaleDown()/scaleUp()"| meterSpace["Meter Space (Box2D)"]
    
    subgraph "Physics Module"
        direction TB
        scaleDown["Physics.scaleDown()"]
        scaleUp["Physics.scaleUp()"]
    end
    
    pixelSpace --- |"Default: 30 pixels = 1 meter"| meterSpace
    scaleDown --> meterSpace
    scaleUp --> pixelSpace
```

The default scale is 30 pixels = 1 meter, but this can be customized with `love.physics.setMeter()`.

Sources: src/modules/physics/box2d/Physics.cpp:353-403

### Body Types

Bodies can be one of three types, affecting how they behave in the simulation:

| Type | Description | Use Cases |
|------|-------------|-----------|
| Static | Zero mass, zero velocity, can't move | Ground, walls, fixed obstacles |
| Dynamic | Positive mass, moves according to forces | Players, moving objects, projectiles |
| Kinematic | Zero mass, can move with velocity but not affected by forces | Moving platforms, conveyor belts |

Sources: src/modules/physics/box2d/Body.cpp:152-169, src/modules/physics/box2d/Body.cpp:290-306

### Simulation and Update Loop

The physics world is updated by calling `World:update(dt)` in the game's update loop. This advances the simulation by the specified time step, and is typically called once per frame:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant World as "Physics World"
    participant Bodies as "Bodies"
    participant Joints as "Joints"
    participant Contacts as "Contacts"
    
    Game->>World: update(dt)
    World->>World: Step simulation
    World->>Bodies: Update positions and velocities
    World->>Joints: Apply constraints
    World->>Contacts: Detect and resolve collisions
    
    World-->>Game: Return control
    Game->>World: Query updated state
    World-->>Game: Return positions, velocities, etc.
```

Sources: src/modules/physics/box2d/World.cpp:305-339

### Collision Callbacks

The physics world can trigger Lua callbacks on collision events:

1. **beginContact** - Called when two fixtures start touching
2. **endContact** - Called when two fixtures stop touching
3. **preSolve** - Called before collision resolution
4. **postSolve** - Called after collision resolution

These callbacks enable custom game logic in response to physics events.

Sources: src/modules/physics/box2d/World.cpp:341-365, src/modules/physics/box2d/World.cpp:395-446

## Practical Usage

### Creating a Physics World

```lua
-- Create a world with gravity of 0,9.81 (earth gravity pointing down) 
-- and allow bodies to sleep when inactive
local world = love.physics.newWorld(0, 9.81, true)
```

### Creating Bodies and Shapes

```lua
-- Create a dynamic body at position 100,100
local body = love.physics.newBody(world, 100, 100, "dynamic")

-- Create a circle shape with radius 20 pixels
local shape = love.physics.newCircleShape(20)

-- Attach the shape to the body with a density of 1
local fixture = love.physics.newFixture(body, shape, 1)

-- Set physical properties
fixture:setRestitution(0.6)  -- Bounciness
fixture:setFriction(0.5)     -- Surface friction
```

### The Update Loop

```lua
function love.update(dt)
    -- Update the physics world
    world:update(dt)
    
    -- Get the position of a body for rendering
    x, y = body:getPosition()
    angle = body:getAngle()
end

function love.draw()
    -- Draw a representation of the physical body
    love.graphics.circle("fill", x, y, 20)
end
```

### Applying Forces

```lua
-- Apply force at the center of the body
body:applyForce(100, 0)  -- Push right with 100N

-- Apply impulse (immediate change in momentum)
body:applyLinearImpulse(0, -100)  -- Jump upward
```

### Querying the World

```lua
-- Find all shapes in a rectangular area
local shapes = world:getShapesInArea(x1, y1, x2, y2)

-- Cast a ray and find the first object hit
local shape, x, y, nx, ny, fraction = world:rayCastClosest(x1, y1, x2, y2)
```

Sources: src/modules/physics/box2d/wrap_Physics.cpp:53-783, src/modules/physics/box2d/wrap_World.cpp:38-281, src/modules/physics/box2d/wrap_Body.cpp:40-789

## Advanced Features

### Collision Filtering

Bodies and fixtures can be assigned to collision categories and given masks to control which objects can collide with each other.

### Raycasting

The physics world supports different raycasting modes:
- `rayCast` - Call a function for each fixture hit by a ray
- `rayCastAny` - Find if a ray hits any fixture
- `rayCastClosest` - Find the closest fixture hit by a ray

Sources: src/modules/physics/box2d/World.cpp:595-695

### Shape Queries

Find shapes in a given area:
- `queryShapesInArea` - Call a function for each shape in an area
- `getShapesInArea` - Return all shapes in an area

Sources: src/modules/physics/box2d/World.cpp:595-623

### Complex Joints

LÖVE supports a wide variety of joints for connecting bodies, each with unique properties:

```mermaid
graph TD
    Joint["Joint (Base Class)"] --> RevoluteJoint["RevoluteJoint (Rotation)"]
    Joint --> PrismaticJoint["PrismaticJoint (Linear)"]
    Joint --> DistanceJoint["DistanceJoint (Fixed Length)"]
    Joint --> PulleyJoint["PulleyJoint (Pulley System)"]
    Joint --> MouseJoint["MouseJoint (Mouse Control)"]
    Joint --> GearJoint["GearJoint (Gears)"]
    Joint --> WheelJoint["WheelJoint (Car Wheel)"]
    Joint --> WeldJoint["WeldJoint (Fixed Connection)"]
    Joint --> RopeJoint["RopeJoint (Max Distance)"]
    Joint --> MotorJoint["MotorJoint (Position Control)"]
    Joint --> FrictionJoint["FrictionJoint (Friction)"]
    
    Body1["Body 1"] --- RevoluteJoint
    Body2["Body 2"] --- RevoluteJoint
    
    Body1 --- PrismaticJoint
    Body2 --- PrismaticJoint
```

Sources: src/modules/physics/box2d/Physics.cpp:235-308, src/modules/physics/box2d/wrap_Physics.cpp:479-759

## Implementation Details

### Box2D Integration

LÖVE's physics system is a thin wrapper around Box2D, translating between Lua and C++ and handling memory management. Key integration points include:

1. **Object Management**: LÖVE tracks Box2D objects to manage their lifecycle and prevent memory leaks.
2. **Lua Callbacks**: C++ code invokes Lua callbacks for collision events and other physics interactions.
3. **Unit Scaling**: Automatic conversion between Box2D's meter units and LÖVE's pixel units.

### Component Lifecycle

1. **World** - Container for all physics objects; manages simulation and Box2D callbacks
2. **Body** - Physical entity with position and velocity; persists across frames
3. **Shape/Fixture** - Collision geometry attached to bodies
4. **Joint** - Constraints between bodies
5. **Contact** - Temporary objects created during collision detection

### Memory Management

The physics system uses reference counting to manage memory. When objects are created in Lua, they're also tracked in C++. Destruction happens when either:

1. Objects are explicitly destroyed (`world:destroy()`, `body:destroy()`)
2. Objects are garbage collected in Lua and their reference count drops to zero

Sources: src/modules/physics/box2d/World.cpp:740-755, src/modules/physics/box2d/Body.cpp:551-570

## Common Pitfalls and Best Practices

1. **Scale Awareness**: Always remember the conversion between pixels and meters. Values like density, force, and impulse work in the physics system's meter scale.

2. **Performance Considerations**:
   - Keep the number of dynamic bodies to a minimum
   - Use simple collision shapes where possible
   - Consider using sleep settings for inactive bodies

3. **Stability Issues**:
   - Avoid very small or very large bodies
   - Don't use extremely high velocities
   - Consider splitting the simulation step if physics is unstable

4. **Best Practices**:
   - Update the physics world with a fixed time step for consistent simulation
   - Use Box2D debugging to visualize physics objects during development
   - Group objects with collision filtering to improve performance

---

# Page: World and Body

# World and Body

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changes.txt
- src/modules/physics/box2d/Body.cpp
- src/modules/physics/box2d/Body.h
- src/modules/physics/box2d/Physics.cpp
- src/modules/physics/box2d/Physics.h
- src/modules/physics/box2d/World.cpp
- src/modules/physics/box2d/World.h
- src/modules/physics/box2d/wrap_Body.cpp
- src/modules/physics/box2d/wrap_Body.h
- src/modules/physics/box2d/wrap_Physics.cpp
- src/modules/physics/box2d/wrap_Physics.h
- src/modules/physics/box2d/wrap_World.cpp
- src/modules/physics/box2d/wrap_World.h

</details>



This document covers the World and Body components in LÖVE's physics module, which are the core building blocks for implementing 2D physics simulations. The physics module in LÖVE is built on top of Box2D, a powerful 2D physics engine. For information about other physics components like Joints and Shapes, see [Joints and Shapes](#3.2).

## Overview

The World represents a physical environment where all physics objects exist. It's responsible for simulating physics, detecting collisions, and managing all bodies within it. A Body is a physical object with position and orientation that can interact with other bodies within the same World.

```mermaid
classDiagram
    class World {
        +b2World* world
        +update(dt)
        +setGravity(x, y)
        +setSleepingAllowed(bool)
        +getBodyCount()
        +getBodies()
        +getContacts()
        +rayCast()
        +queryShapesInArea()
    }

    class Body {
        +b2Body* body
        +setPosition(x, y)
        +setLinearVelocity(x, y)
        +applyForce(fx, fy)
        +applyLinearImpulse(jx, jy)
        +getType()
        +setType(type)
        +getMass()
        +setMass(m)
    }

    class Shape {
        +b2Fixture* fixture
        +setDensity(d)
        +setFriction(f)
        +setRestitution(r)
    }

    World "1" --o "*" Body : contains
    Body "1" --o "*" Shape : has
```

Sources: [src/modules/physics/box2d/World.h:59-349](). [src/modules/physics/box2d/Body.h:49-493](). [src/modules/physics/box2d/World.cpp:21-760]().

## Physics World

The World class is the core container for all physics objects. It handles physics simulation, collision detection, and manages collections of bodies, joints, and contacts.

### Creating a World

A World is created with an initial gravity vector and whether bodies are allowed to sleep:

```lua
-- Create a world with downward gravity of 9.81 m/s²
world = love.physics.newWorld(0, 9.81, true)
```

The underlying implementation creates a Box2D world with the specified parameters:

```mermaid
sequenceDiagram
    participant L as "Lua Code"
    participant P as "Physics Module"
    participant W as "World Object"
    participant B as "Box2D World"
    
    L->>P: love.physics.newWorld(0, 9.81, true)
    P->>W: new World(b2Vec2(0, 9.81), true)
    W->>B: new b2World(b2Vec2(0, 9.81))
    W->>B: SetAllowSleeping(true)
    W->>B: SetContactListener(this)
    W->>B: SetContactFilter(this)
    W->>B: SetDestructionListener(this)
    P->>L: Return World object
```

Sources: [src/modules/physics/box2d/Physics.cpp:48-51](). [src/modules/physics/box2d/World.cpp:282-298](). [src/modules/physics/box2d/wrap_Physics.cpp:53-65]().

### Updating the World

The world must be updated every frame with a time delta to advance the physics simulation:

```lua
function love.update(dt)
    world:update(dt)
end
```

The `update` method runs the Box2D simulation step and processes any objects that were marked for destruction during the time step:

```mermaid
flowchart TD
    A["world:update(dt)"] --> B["Run Box2D step simulation"]
    B --> C["Process objects marked for destruction"]
    C --> D1["Destroy marked bodies"]
    C --> D2["Destroy marked shapes"]
    C --> D3["Destroy marked joints"]
    D1 --> E["Clear destruction lists"]
    D2 --> E
    D3 --> E
```

Sources: [src/modules/physics/box2d/World.cpp:305-338](). [src/modules/physics/box2d/wrap_World.cpp:38-56]().

### Gravity and Sleep Settings

The world's gravity can be set at creation time or modified later:

```lua
world:setGravity(0, 9.81)  -- Set gravity to 9.81 m/s² downward
```

Bodies can be allowed to "sleep" when they become inactive to save computational resources:

```lua
world:setSleepingAllowed(true)  -- Allow bodies to sleep
```

Sources: [src/modules/physics/box2d/World.cpp:480-491](). [src/modules/physics/box2d/World.cpp:498-508]().

### Collision Callbacks

One of the most powerful features of the World is its ability to handle collision events through Lua callbacks:

```lua
function beginContact(a, b, contact)
    -- Called when two shapes start touching
end

function endContact(a, b, contact)
    -- Called when two shapes stop touching
end

function preSolve(a, b, contact)
    -- Called before contact is resolved
end

function postSolve(a, b, contact, normalImpulse, tangentImpulse)
    -- Called after contact is resolved
end

world:setCallbacks(beginContact, endContact, preSolve, postSolve)
```

These callbacks are stored in the World and invoked when Box2D reports collision events:

```mermaid
flowchart TD
    A["Box2D collision event"] --> B["World contact listener"]
    B --> C["Call appropriate Lua callback"]
    C -->|"BeginContact"| D1["Call beginContact(a, b, contact)"]
    C -->|"EndContact"| D2["Call endContact(a, b, contact)"]
    C -->|"PreSolve"| D3["Call preSolve(a, b, contact)"]
    C -->|"PostSolve"| D4["Call postSolve(a, b, contact, impulses...)"]
```

Sources: [src/modules/physics/box2d/World.cpp:395-446](). [src/modules/physics/box2d/World.cpp:341-365]().

### Querying and Raycasting

The World provides functions to find shapes in an area or along a ray:

```lua
-- Find all shapes in a rectangular area
world:getShapesInArea(x1, y1, x2, y2)

-- Cast a ray from (x1,y1) to (x2,y2) and get first hit
world:rayCast(x1, y1, x2, y2, function(fixture, x, y, xn, yn, fraction)
    -- Process the hit
    return fraction -- Return value controls further processing
end)
```

These functions utilize Box2D's query and raycast capabilities:

```mermaid
flowchart LR
    A["world:queryShapesInArea()"] --> B["Create AABB"]
    B --> C["Create QueryCallback"]
    C --> D["Box2D QueryAABB"]
    D --> E["Process each fixture"]
    
    F["world:rayCast()"] --> G["Create ray points"]
    G --> H["Create RayCastCallback"]
    H --> I["Box2D RayCast"]
    I --> J["Process fixture hits"]
```

Sources: [src/modules/physics/box2d/World.cpp:595-623](). [src/modules/physics/box2d/World.cpp:625-695]().

## Physics Body

A Body represents a physical entity in the simulation with position, orientation, and velocity. Bodies can be static (immovable), dynamic (affected by forces), or kinematic (moved programmatically).

### Body Types

The Body has three types that define its behavior:

```mermaid
classDiagram
    class BodyType {
        <<enumeration>>
        BODY_STATIC
        BODY_DYNAMIC
        BODY_KINEMATIC
    }
    
    class StaticBody {
        "Immovable"
        "Zero mass"
        "Zero velocity"
        "Used for terrain/walls"
    }
    
    class DynamicBody {
        "Moves freely"
        "Affected by forces"
        "Has mass, velocity"
        "Used for most game objects"
    }
    
    class KinematicBody {
        "Moves manually"
        "Not affected by forces"
        "Has velocity but infinite mass"
        "Used for platforms, moving objects"
    }
    
    BodyType --> StaticBody
    BodyType --> DynamicBody
    BodyType --> KinematicBody
```

Sources: [src/modules/physics/box2d/Body.h:152-160](). [src/modules/physics/box2d/Body.cpp:152-169]().

### Creating a Body

Bodies are created within a world:

```lua
-- Create a dynamic body at position (100, 100)
body = love.physics.newBody(world, 100, 100, "dynamic")
```

The Body constructor initializes a Box2D body and associates it with the LÖVE Body wrapper:

```mermaid
sequenceDiagram
    participant L as "Lua Code"
    participant P as "Physics Module"
    participant B as "Body Object"
    participant b2 as "b2Body"
    participant W as "World"
    
    L->>P: love.physics.newBody(world, x, y, "dynamic")
    P->>B: new Body(world, b2Vec2(x, y), BODY_DYNAMIC)
    B->>W: Access world->world
    B->>b2: world->CreateBody(def)
    B->>B: setType(BODY_DYNAMIC)
    P->>L: Return Body object
```

Sources: [src/modules/physics/box2d/Physics.cpp:53-61](). [src/modules/physics/box2d/Body.cpp:40-51](). [src/modules/physics/box2d/wrap_Physics.cpp:67-83]().

### Position and Velocity

A Body's position, orientation, and velocity can be controlled:

```lua
-- Get position
x, y = body:getPosition()

-- Set position
body:setPosition(200, 200)

-- Get and set angle (in radians)
angle = body:getAngle()
body:setAngle(math.pi/4)  -- 45 degrees

-- Get and set linear velocity
vx, vy = body:getLinearVelocity()
body:setLinearVelocity(10, 0)  -- 10 pixels/s to the right
```

These operations directly modify the underlying Box2D body properties:

```mermaid
flowchart TD
    A1["body:setPosition(x, y)"] --> B1["Scale down to Box2D units"]
    B1 --> C1["body->SetTransform()"]
    
    A2["body:getPosition()"] --> B2["body->GetPosition()"]
    B2 --> C2["Scale up to pixel units"]
    C2 --> D2["Return x, y"]
    
    A3["body:setLinearVelocity(vx, vy)"] --> B3["Scale down to Box2D units"]
    B3 --> C3["body->SetLinearVelocity()"]
    
    A4["body:getLinearVelocity()"] --> B4["body->GetLinearVelocity()"]
    B4 --> C4["Scale up to pixel units"]
    C4 --> D4["Return vx, vy"]
```

Sources: [src/modules/physics/box2d/Body.cpp:59-94](). [src/modules/physics/box2d/Body.cpp:203-225]().

### Forces and Impulses

Dynamic bodies can be moved by applying forces and impulses:

```lua
-- Apply continuous force
body:applyForce(100, 0)  -- 100N force to the right

-- Apply force at a specific point
body:applyForce(100, 0, x, y)

-- Apply instantaneous impulse
body:applyLinearImpulse(10, 0)  -- 10 kg·m/s impulse to the right

-- Apply angular impulse (rotational)
body:applyAngularImpulse(10)  -- Rotational impulse
```

Forces are applied continuously and accumulate over time, while impulses cause immediate changes in velocity:

```mermaid
flowchart LR
    A1["body:applyForce(fx, fy)"] --> B1["Scale to Box2D units"]
    B1 --> C1["body->ApplyForceToCenter()"]
    
    A2["body:applyLinearImpulse(jx, jy)"] --> B2["Scale to Box2D units"]
    B2 --> C2["body->ApplyLinearImpulse()"]
    
    A3["body:applyTorque(t)"] --> B3["Scale to Box2D units"]
    B3 --> C3["body->ApplyTorque()"]
    
    A4["body:applyAngularImpulse(i)"] --> B4["Scale to Box2D units"]
    B4 --> C4["body->ApplyAngularImpulse()"]
```

Sources: [src/modules/physics/box2d/Body.cpp:171-201](). [src/modules/physics/box2d/wrap_Body.cpp:202-273]().

### Mass Properties

A Body's mass properties define how it reacts to forces:

```lua
-- Get mass
mass = body:getMass()

-- Set mass
body:setMass(5)  -- 5kg

-- Get and set inertia (resistance to rotation)
inertia = body:getInertia()
body:setInertia(10)

-- Reset mass data to be calculated from attached shapes
body:resetMassData()
```

Mass properties are managed by Box2D and can be explicitly set or automatically calculated from the shapes attached to the body:

```mermaid
flowchart TD
    A1["body:setMass(m)"] --> B1["Get current mass data"]
    B1 --> C1["Update mass value"]
    C1 --> D1["body->SetMassData()"]
    
    A2["body:resetMassData()"] --> B2["body->ResetMassData()"]
    B2 --> C2["hasCustomMass = false"]
    
    A3["body:getMass()"] --> B3["body->GetMass()"]
    B3 --> C3["Return mass"]
```

Sources: [src/modules/physics/box2d/Body.cpp:116-134](). [src/modules/physics/box2d/Body.cpp:250-283]().

## World and Body Interaction

The World and Body classes work together in many ways. The World contains and manages all Bodies, while Bodies rely on the World for simulation and interaction.

### Body Management in World

When Bodies are created, they're registered with the World for tracking and simulation:

```mermaid
flowchart TD
    A["Create Body"] --> B["Register with World"]
    B --> C["Add to World's object map"]
    
    D["Destroy Body"] --> E["If World is locked"]
    E -->|"Yes"| F["Add to destruction queue"]
    E -->|"No"| G["Immediately destroy from World"]
    F --> H["Process in next update"]
    G --> I["Remove from object map"]
```

The World maintains a map of all Box2D objects to their LÖVE wrappers, allowing it to find the appropriate LÖVE object when Box2D reports interactions:

```cpp
// World keeps a map of Box2D objects to LÖVE objects
std::unordered_map<void *, love::Object *> box2dObjectMap;
```

Sources: [src/modules/physics/box2d/World.h:346](). [src/modules/physics/box2d/World.cpp:739-755](). [src/modules/physics/box2d/Body.cpp:551-569]().

### Body Creation and Destruction

Bodies must be created within a World and are destroyed either explicitly or when the World is destroyed:

```lua
-- Create a body
body = love.physics.newBody(world, 100, 100, "dynamic")

-- Destroy a body
body:destroy()
```

When a Body is destroyed, any attached Shapes and Joints are also destroyed:

```mermaid
sequenceDiagram
    participant L as "Lua Code"
    participant B as "Body"
    participant W as "World"
    participant b2 as "Box2D World"
    
    L->>B: body:destroy()
    B->>W: Check if world->isLocked()
    
    alt World is locked
        B->>W: Add to destructBodies queue
        W->>B: Process in next update()
    else World is not locked
        B->>b2: world->DestroyBody(body)
        B->>B: body = nullptr
        B->>B: Release reference
    end
```

Sources: [src/modules/physics/box2d/Body.cpp:551-569](). [src/modules/physics/box2d/World.cpp:305-338]().

## Physics Scaling

LÖVE's physics module includes a scaling system to convert between Box2D's meter units and LÖVE's pixel units:

```mermaid
flowchart LR
    subgraph "LÖVE Space (Pixels)"
        A["Graphics Coordinates (pixels)"]
    end
    
    subgraph "Box2D Space (Meters)"
        B["Physics Coordinates (meters)"]
    end
    
    A -->|"scaleDown() divides by meter"| B
    B -->|"scaleUp() multiplies by meter"| A
    
    C["Physics.meter = 30 pixels/meter by default"]
```

By default, LÖVE uses a scale of 30 pixels per meter. All coordinates, velocities, and forces are automatically scaled between these two coordinate systems:

```lua
-- Set the scale to 64 pixels per meter
love.physics.setMeter(64)
```

This scaling system exists because Box2D works best with objects around 1 meter in size, while games typically use pixel coordinates that can be much larger.

Sources: [src/modules/physics/box2d/Physics.cpp:35](). [src/modules/physics/box2d/Physics.cpp:342-403]().

## Common Patterns

### Setting up a Basic Physics Simulation

Here's a common pattern for setting up a basic physics simulation in LÖVE:

```lua
function love.load()
    -- Create world with 9.81 m/s² gravity
    world = love.physics.newWorld(0, 9.81, true)
    
    -- Set up collision callbacks
    world:setCallbacks(beginContact, endContact, preSolve, postSolve)
    
    -- Create ground
    ground = love.physics.newBody(world, 400, 500, "static")
    groundShape = love.physics.newRectangleShape(800, 20)
    groundFixture = love.physics.newFixture(ground, groundShape)
    
    -- Create dynamic body
    body = love.physics.newBody(world, 400, 200, "dynamic")
    shape = love.physics.newCircleShape(20)
    fixture = love.physics.newFixture(body, shape, 1) -- density of 1
    fixture:setRestitution(0.8) -- make it bouncy
end

function love.update(dt)
    world:update(dt)
end

function love.draw()
    -- Draw ground
    love.graphics.polygon("fill", ground:getWorldPoints(groundShape:getPoints()))
    
    -- Draw circle
    love.graphics.circle("fill", body:getX(), body:getY(), shape:getRadius())
end
```

### Integration with Game Objects

A common approach is to create a wrapper class that combines physics bodies with game logic:

```lua
Player = {}
Player.__index = Player

function Player.new(world, x, y)
    local self = setmetatable({}, Player)
    
    -- Create physics body
    self.body = love.physics.newBody(world, x, y, "dynamic")
    self.shape = love.physics.newRectangleShape(32, 64)
    self.fixture = love.physics.newFixture(self.body, self.shape, 1)
    self.fixture:setUserData(self)
    
    -- Game properties
    self.health = 100
    self.jumping = false
    
    return self
end

function Player:update(dt)
    -- Handle player movement
    if love.keyboard.isDown("left") then
        self.body:applyForce(-200, 0)
    elseif love.keyboard.isDown("right") then
        self.body:applyForce(200, 0)
    end
end

function Player:draw()
    -- Draw player at physics body position
    love.graphics.rectangle("fill", self.body:getX() - 16, self.body:getY() - 32, 32, 64)
end
```

This pattern allows you to keep your game logic and physics properties organized together.

Sources: Based on common LÖVE game development patterns.

## Best Practices

1. **Mind the Scale**: Be aware of the physics scale (default 30 pixels/meter) when designing your game. Too large or too small objects can cause simulation instability.

2. **Avoid Tiny Time Steps**: Very small time steps can cause instability. Aim for consistent time steps between 1/60 and 1/30 seconds.

3. **Handle Time Properly**: If your game has varying frame rates, cap the physics time step:
   ```lua
   function love.update(dt)
       local fixedTimeStep = 1/60
       world:update(math.min(dt, fixedTimeStep))
   end
   ```

4. **Use a Mix of Body Types**: Static bodies for terrain, dynamic bodies for interactive objects, and kinematic bodies for objects you want to control directly.

5. **Destroy Unneeded Bodies**: Always destroy bodies when they're no longer needed to free resources:
   ```lua
   if entity.removeMe then
       entity.body:destroy()
   end
   ```

6. **Use User Data**: Set user data on fixtures to easily reference your game objects in collision callbacks:
   ```lua
   fixture:setUserData(self)
   ```

7. **Be Careful with Scaling Forces**: Remember that forces are also scaled. 1 Newton in Box2D might translate to a very small or large force in your game, depending on your scale.

Sources: Based on Box2D and LÖVE physics best practices.

---

# Page: Joints and Shapes

# Joints and Shapes

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- changes.txt
- src/modules/physics/box2d/Body.cpp
- src/modules/physics/box2d/Body.h
- src/modules/physics/box2d/Physics.cpp
- src/modules/physics/box2d/Physics.h
- src/modules/physics/box2d/World.cpp
- src/modules/physics/box2d/World.h
- src/modules/physics/box2d/wrap_Body.cpp
- src/modules/physics/box2d/wrap_Body.h
- src/modules/physics/box2d/wrap_Physics.cpp
- src/modules/physics/box2d/wrap_Physics.h
- src/modules/physics/box2d/wrap_World.cpp
- src/modules/physics/box2d/wrap_World.h

</details>



This document provides a detailed overview of the Joints and Shapes components within LÖVE's physics system. These components are crucial for creating realistic physics simulations in 2D games. For information about the overall physics world management, see [World and Body](#3.1).

## Overview

LÖVE's physics module is built on top of Box2D (version 2.4.1 as of the current implementation). Within this physics system, Shapes define collision geometry for Bodies, while Joints establish constraints between Bodies to control their relative motion.

```mermaid
classDiagram
    class World {
        +update(dt)
        +setGravity(x, y)
        +getContacts()
        +rayCast()
    }
    
    class Body {
        +setPosition(x, y)
        +applyForce(fx, fy)
        +setType(type)
        +getWorldPoint(x, y)
    }
    
    class Shape {
        +getType()
        +getRadius()
        +getPoints()
    }
    
    class Joint {
        +getType()
        +getAnchors()
    }
    
    class CircleShape {
        +setRadius(r)
    }
    
    class PolygonShape {
        +setPoints(points)
    }
    
    class EdgeShape {
        +setNextVertex(x, y)
    }
    
    class RevoluteJoint {
        +setMotorSpeed(speed)
    }
    
    class PrismaticJoint {
        +setLimits(lower, upper)
    }
    
    World "1" o-- "*" Body : "contains"
    Body "1" o-- "*" Shape : "has"
    World "1" o-- "*" Joint : "contains"
    Joint "1" -- "2" Body : "connects"
    
    Shape <|-- CircleShape
    Shape <|-- PolygonShape
    Shape <|-- EdgeShape
    
    Joint <|-- RevoluteJoint
    Joint <|-- PrismaticJoint
```

Sources: [src/modules/physics/box2d/World.h]()), [src/modules/physics/box2d/Body.h]()), [src/modules/physics/box2d/Physics.h]()

## Shapes

Shapes define the collision geometry for Bodies in the physics simulation. Each Body can have multiple Shapes attached to it, allowing for complex collision geometry.

### Shape Types

```mermaid
classDiagram
    class Shape {
        +getType()
        +getPoints()
        +isValid()
        +destroy()
    }
    
    class CircleShape {
        +setRadius(r)
        +getRadius()
        +getCenter()
    }
    
    class PolygonShape {
        +setPoints(points)
        +getPoints()
        +getVertexCount()
    }
    
    class EdgeShape {
        +setNextVertex(x, y)
        +setPrevVertex(x, y)
        +getVertices()
    }
    
    class ChainShape {
        +getVertexCount()
        +getPoint(i)
        +getNextVertex()
        +getPrevVertex()
    }
    
    Shape <|-- CircleShape
    Shape <|-- PolygonShape
    Shape <|-- EdgeShape
    Shape <|-- ChainShape
```

LÖVE's physics module supports four types of shapes:

1. **CircleShape**: A circular shape defined by a radius and position offset.
2. **PolygonShape**: A convex polygon with up to 8 vertices. Rectangles are a common special case.
3. **EdgeShape**: A line segment between two points, useful for static boundaries.
4. **ChainShape**: A sequence of connected line segments for complex static boundaries.

Sources: [src/modules/physics/box2d/CircleShape.h](), [src/modules/physics/box2d/PolygonShape.h](), [src/modules/physics/box2d/EdgeShape.h](), [src/modules/physics/box2d/ChainShape.h]()

### Creating Shapes

Shapes can be created using the following functions in the LÖVE API:

```lua
-- Creating a circle shape
circleShape = love.physics.newCircleShape(radius)
circleShape = love.physics.newCircleShape(x, y, radius) -- with offset

-- Creating a rectangle shape (polygon)
rectShape = love.physics.newRectangleShape(width, height)
rectShape = love.physics.newRectangleShape(x, y, width, height, angle)

-- Creating a polygon shape
polygonShape = love.physics.newPolygonShape(x1, y1, x2, y2, x3, y3, ...)

-- Creating an edge shape
edgeShape = love.physics.newEdgeShape(x1, y1, x2, y2)

-- Creating a chain shape
chainShape = love.physics.newChainShape(loop, x1, y1, x2, y2, ...)
```

Under the hood, these functions are implemented in the C++ code:

```cpp
// Example of CircleShape creation implementation
CircleShape *Physics::newCircleShape(Body *body, float x, float y, float radius)
{
    b2CircleShape s;
    s.m_p = Physics::scaleDown(b2Vec2(x, y));
    s.m_radius = Physics::scaleDown(radius);
    return new CircleShape(body, s);
}
```

Sources: [src/modules/physics/box2d/Physics.cpp:165-171](), [src/modules/physics/box2d/wrap_Physics.cpp:303-321]()

### Attaching Shapes to Bodies

Shapes must be attached to Bodies to be used in the physics simulation:

```lua
-- Create a shape
shape = love.physics.newCircleShape(radius)

-- Attach the shape to a body
fixture = love.physics.newFixture(body, shape, density)
```

The `density` parameter determines the mass properties of the shape when attached to a dynamic body.

Sources: [src/modules/physics/box2d/wrap_Physics.cpp:267-281]()

## Joints

Joints connect Bodies together to create constraints that limit their relative movement. These are essential for creating mechanical systems, character joints, and other physics-based mechanisms.

### Joint Types

```mermaid
flowchart TD
    Joint["Joint Base Class"] --> DistanceJoint["DistanceJoint
    (Fixed distance between points)"]
    
    Joint --> RevoluteJoint["RevoluteJoint
    (Hinge/rotation around a point)"]
    
    Joint --> PrismaticJoint["PrismaticJoint
    (Linear movement along an axis)"]
    
    Joint --> MouseJoint["MouseJoint
    (Point-to-point spring)"]
    
    Joint --> PulleyJoint["PulleyJoint
    (Pulley system)"]
    
    Joint --> GearJoint["GearJoint
    (Geared connection)"]
    
    Joint --> FrictionJoint["FrictionJoint
    (Friction between bodies)"]
    
    Joint --> WeldJoint["WeldJoint
    (Rigid connection)"]
    
    Joint --> WheelJoint["WheelJoint
    (Suspension system)"]
    
    Joint --> RopeJoint["RopeJoint
    (Maximum distance constraint)"]
    
    Joint --> MotorJoint["MotorJoint
    (Controls relative motion)"]
```

LÖVE supports many joint types, each with specific use cases:

1. **DistanceJoint**: Maintains a fixed distance between two points on two bodies.
2. **RevoluteJoint**: Creates a rotational joint (hinge) between two bodies.
3. **PrismaticJoint**: Allows bodies to move along a specified axis relative to each other.
4. **MouseJoint**: Connects a body to a point, useful for dragging objects.
5. **PulleyJoint**: Creates a pulley system between two bodies.
6. **GearJoint**: Links two joints together to create a geared relationship.
7. **FrictionJoint**: Applies friction between two bodies.
8. **WeldJoint**: Rigidly connects two bodies to prevent relative movement.
9. **WheelJoint**: Creates a suspension-like joint with spring properties.
10. **RopeJoint**: Restricts the maximum distance between two bodies.
11. **MotorJoint**: Controls the relative linear and angular motion between bodies.

Sources: [src/modules/physics/box2d/Joint.h](), [src/modules/physics/box2d/DistanceJoint.h](), [src/modules/physics/box2d/RevoluteJoint.h](), [src/modules/physics/box2d/PrismaticJoint.h]()

### Creating Joints

Joints can be created using the following functions:

```lua
-- Creating a distance joint
distanceJoint = love.physics.newDistanceJoint(body1, body2, x1, y1, x2, y2, collideConnected)

-- Creating a revolute joint (hinge)
revoluteJoint = love.physics.newRevoluteJoint(body1, body2, x, y, collideConnected)

-- Creating a prismatic joint (slider)
prismaticJoint = love.physics.newPrismaticJoint(body1, body2, x, y, ax, ay, collideConnected)

-- Creating a weld joint (rigid connection)
weldJoint = love.physics.newWeldJoint(body1, body2, x, y, collideConnected)
```

These functions are implemented in the Physics class:

```cpp
// Example of DistanceJoint creation implementation
DistanceJoint *Physics::newDistanceJoint(Body *body1, Body *body2, float x1, float y1, float x2, float y2, bool collideConnected)
{
    return new DistanceJoint(body1, body2, x1, y1, x2, y2, collideConnected);
}
```

The `collideConnected` parameter determines whether the connected bodies should still collide with each other.

Sources: [src/modules/physics/box2d/Physics.cpp:235-248](), [src/modules/physics/box2d/wrap_Physics.cpp:479-495]()

### Joint Properties and Behavior

Each joint type provides methods to configure its behavior:

| Joint Type | Common Properties | Description |
|------------|-------------------|-------------|
| DistanceJoint | length, frequency, dampingRatio | Controls the distance and spring-like behavior |
| RevoluteJoint | limits, motors, referenceAngle | Controls rotation, can include motors and angle limits |
| PrismaticJoint | limits, motors, referenceAngle | Controls linear movement along an axis |
| MouseJoint | target, maxForce, frequency | Controls the point to follow and spring behavior |
| WeldJoint | frequency, dampingRatio, referenceAngle | Controls the rigidity of the connection |
| WheelJoint | suspension, motor | Controls wheel-like behavior with suspension |
| RopeJoint | maxLength | Controls the maximum distance between bodies |

Sources: [src/modules/physics/box2d/wrap_Physics.cpp:479-754]()

## Integration with World and Bodies

Shapes and Joints integrate with the World and Body objects in the LÖVE physics system:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant World as "World"
    participant Body1 as "Body 1"
    participant Body2 as "Body 2"
    participant Shape as "Shape"
    participant Joint as "Joint"
    
    Game->>World: "love.physics.newWorld(gravity_x, gravity_y)"
    Game->>Body1: "love.physics.newBody(world, x1, y1, type)"
    Game->>Body2: "love.physics.newBody(world, x2, y2, type)"
    Game->>Shape: "love.physics.newCircleShape(radius)"
    Game->>Body1: "love.physics.newFixture(body1, shape, density)"
    Game->>Joint: "love.physics.newRevoluteJoint(body1, body2, x, y)"
    
    loop "Each Frame"
        Game->>World: "world:update(dt)"
        World->>Body1: "Update position/velocity"
        World->>Body2: "Update position/velocity"
        World->>Joint: "Apply constraints"
        World->>World: "Resolve collisions"
    end
    
    Game->>World: "world:getJoints()"
    World-->>Game: "Return all joints"
    Game->>Body1: "body:getShapes()"
    Body1-->>Game: "Return all shapes"
```

The World manages all Bodies, Joints, and handles collision detection between Shapes. During the update cycle:

1. The World updates the positions and velocities of all Bodies
2. Joints apply their constraints to connected Bodies
3. The World detects and resolves collisions between Shapes
4. Contact callbacks are triggered for collision responses

Sources: [src/modules/physics/box2d/World.cpp:304-338](), [src/modules/physics/box2d/wrap_World.cpp:38-56]()

### Getting Joints and Shapes

The World and Body classes provide methods to retrieve all Joints and Shapes:

```lua
-- Get all joints in the world
joints = world:getJoints()

-- Get all shapes attached to a body
shapes = body:getShapes()
```

These functions are implemented in the C++ code:

```cpp
// Get all joints in the world
int World::getJoints(lua_State *L) const
{
    lua_newtable(L);
    b2Joint *j = world->GetJointList();
    int i = 1;
    do
    {
        if (!j) break;
        Joint *joint = (Joint *)(j->GetUserData().pointer);
        if (!joint) throw love::Exception("A joint has escaped Memoizer!");
        luax_pushjoint(L, joint);
        lua_rawseti(L, -2, i);
        i++;
    }
    while ((j = j->GetNext()));
    return 1;
}
```

Sources: [src/modules/physics/box2d/World.cpp:550-565](), [src/modules/physics/box2d/Body.cpp:482-500]()

## Advanced Shape and Joint Operations

### Raycasting

The World provides methods to raycast against shapes:

```lua
-- Cast a ray from (x1, y1) to (x2, y2)
world:rayCast(x1, y1, x2, y2, function(fixture, x, y, xn, yn, fraction)
    -- Handle collision with a shape
    return fraction -- Return value affects continued ray traversal
end)

-- Simplified versions that return the first hit
fixture, x, y, xn, yn, fraction = world:rayCastAny(x1, y1, x2, y2)
fixture, x, y, xn, yn, fraction = world:rayCastClosest(x1, y1, x2, y2)
```

Sources: [src/modules/physics/box2d/World.cpp:625-694](), [src/modules/physics/box2d/wrap_World.cpp:203-228]()

### Shape Queries

The World also provides methods to query shapes in an area:

```lua
-- Query all shapes in a rectangle
world:queryShapesInArea(lx, ly, ux, uy, function(fixture)
    -- Handle shape found in area
    return true -- Continue querying
end)

-- Get all shapes in an area
shapes = world:getShapesInArea(lx, ly, ux, uy)
```

Sources: [src/modules/physics/box2d/World.cpp:595-623](), [src/modules/physics/box2d/wrap_World.cpp:181-201]()

### Joint Destruction

Joints can be destroyed to remove the constraints between bodies:

```lua
-- Destroy a joint
joint:destroy()

-- Check if a joint is valid
if joint:isValid() then
    -- Use the joint
end
```

Sources: [src/modules/physics/box2d/Joint.h]()

## Scaling and Units

LÖVE's physics system uses a scaling factor (default: 30) to convert between pixel coordinates (for rendering) and meters (for physics):

```cpp
// Scale down from pixels to meters
float Physics::scaleDown(float f)
{
    return f/meter;
}

// Scale up from meters to pixels
float Physics::scaleUp(float f)
{
    return f*meter;
}
```

This scaling is handled automatically for all physics objects, but it's important to understand when analyzing physics behavior.

Sources: [src/modules/physics/box2d/Physics.cpp:353-373]()

## Example Usage

Here's a basic example demonstrating shapes and joints:

```lua
function love.load()
    -- Create physics world
    world = love.physics.newWorld(0, 9.81, true)
    
    -- Create static ground body
    ground = love.physics.newBody(world, 400, 500, "static")
    groundShape = love.physics.newRectangleShape(800, 20)
    love.physics.newFixture(ground, groundShape)
    
    -- Create dynamic box body
    box = love.physics.newBody(world, 400, 300, "dynamic")
    boxShape = love.physics.newRectangleShape(50, 50)
    love.physics.newFixture(box, boxShape, 1)
    
    -- Connect box to ground with revolute joint
    revoluteJoint = love.physics.newRevoluteJoint(box, ground, 400, 300, false)
    revoluteJoint:setMotorEnabled(true)
    revoluteJoint:setMotorSpeed(1)
    revoluteJoint:setMaxMotorTorque(1000)
end

function love.update(dt)
    world:update(dt)
end

function love.draw()
    -- Draw ground
    love.graphics.setColor(0.5, 0.5, 0.5)
    love.graphics.polygon("fill", ground:getWorldPoints(groundShape:getPoints()))
    
    -- Draw box
    love.graphics.setColor(1, 0, 0)
    love.graphics.polygon("fill", box:getWorldPoints(boxShape:getPoints()))
    
    -- Draw joint
    love.graphics.setColor(0, 0, 1)
    love.graphics.circle("fill", 400, 300, 5)
end
```

Sources: [src/modules/physics/box2d/Physics.h:56-105](), [src/modules/physics/box2d/wrap_Physics.cpp:53-265]()

---

# Page: Audio System

# Audio System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/audio/Audio.h
- src/modules/audio/Source.cpp
- src/modules/audio/Source.h
- src/modules/audio/null/Audio.cpp
- src/modules/audio/null/Audio.h
- src/modules/audio/null/Source.cpp
- src/modules/audio/null/Source.h
- src/modules/audio/openal/Audio.cpp
- src/modules/audio/openal/Audio.h
- src/modules/audio/openal/Pool.cpp
- src/modules/audio/openal/Pool.h
- src/modules/audio/openal/Source.cpp
- src/modules/audio/openal/Source.h
- src/modules/audio/wrap_Audio.cpp
- src/modules/audio/wrap_Source.cpp
- src/modules/audio/wrap_Source.h

</details>



The Audio System in LÖVE provides functionality for playing sounds, managing audio sources, applying effects, and controlling spatial audio characteristics. This system is built upon OpenAL, a cross-platform 3D audio API, which enables advanced features like positional audio and real-time effects processing.

## Architecture Overview

The Audio System is organized around a few key components that work together to provide audio capabilities.

```mermaid
graph TD
    subgraph "Audio Core Components"
        AM["Audio Module"] --> SRC["Source Management"]
        AM --> GLOB["Global Audio Settings"]
        AM --> EFX["Effects System"]
        AM --> REC["Recording Devices"]
        
        SRC --> STATIC["Static Sources"]
        SRC --> STREAM["Stream Sources"]
        SRC --> QUEUE["Queue Sources"]
        
        POOL["Source Pool"] <--> SRC
    end
    
    subgraph "Backend"
        OPENAL["OpenAL"]
    end
    
    subgraph "Hardware"
        AUDIO_OUT["Audio Output"]
        AUDIO_IN["Audio Input"]
    end
    
    AM <--> OPENAL
    OPENAL --> AUDIO_OUT
    AUDIO_IN --> REC
```

Sources: [src/modules/audio/openal/Audio.h](), [src/modules/audio/Audio.h]()

## Audio Module

The Audio module (`love.audio`) serves as the main interface for audio functionality. It provides methods for creating sound sources, controlling global audio properties, managing playback, and configuring spatial audio.

Key responsibilities:
- Creating audio sources from sound data or decoders
- Playing, pausing, and stopping sources
- Setting global volume
- Configuring the listener's position, orientation, and velocity
- Managing audio effects
- Accessing recording devices

```mermaid
classDiagram
    class Audio {
        +newSource(decoder|soundData) Source
        +newQueueableSource(sampleRate, bitDepth, channels, buffers) Source
        +play(source|sources) bool
        +stop(source|sources)
        +pause(source|sources)
        +setVolume(volume)
        +getVolume() float
        +setPosition(x, y, z)
        +getPosition() (x, y, z)
        +setOrientation(forwardX, forwardY, forwardZ, upX, upY, upZ)
        +getOrientation() (forward, up)
        +setVelocity(x, y, z)
        +getVelocity() (x, y, z)
        +setDistanceModel(model)
        +getDistanceModel() string
        +getRecordingDevices() table
        +setEffect(name, parameters) bool
        +getEffect(name) table
        +getActiveEffects() table
        +getMaxSceneEffects() int
        +getMaxSourceEffects() int
        +isEffectsSupported() bool
    }
```

Sources: [src/modules/audio/openal/Audio.cpp](), [src/modules/audio/wrap_Audio.cpp]()

## Audio Sources

Sources are objects that represent a playable sound. LÖVE provides three types of sources:

1. **Static Sources**: The entire sound is loaded into memory at once. Ideal for short sounds like effects.
2. **Stream Sources**: Sound data is loaded in chunks as needed. Ideal for longer sounds like music.
3. **Queue Sources**: Custom audio data can be dynamically queued. Useful for procedural audio.

### Source Properties and Methods

```mermaid
classDiagram
    class Source {
        +clone() Source
        +play() bool
        +stop()
        +pause()
        +isPlaying() bool
        +isFinished() bool
        +setPitch(pitch)
        +getPitch() float
        +setVolume(volume)
        +getVolume() float
        +seek(offset, unit)
        +tell(unit) float
        +getDuration(unit) float
        +setPosition(x, y, z)
        +getPosition() (x, y, z)
        +setVelocity(x, y, z)
        +getVelocity() (x, y, z)
        +setDirection(x, y, z)
        +getDirection() (x, y, z)
        +setCone(innerAngle, outerAngle, outerVolume, outerHighGain)
        +getCone() (innerAngle, outerAngle, outerVolume, outerHighGain)
        +setRelative(enable)
        +isRelative() bool
        +setLooping(enable)
        +isLooping() bool
        +setFilter(parameters) bool
        +getFilter() table
        +setEffect(name, parameters) bool
        +getEffect(name) (bool, table)
        +getActiveEffects() table
        +getFreeBufferCount() int
        +queue(data, length, sampleRate, bitDepth, channels) bool
        +getType() string
    }
```

Sources: [src/modules/audio/Source.h](), [src/modules/audio/openal/Source.h](), [src/modules/audio/wrap_Source.cpp]()

### Source Implementation

Each Source is implemented with the following internal structure:

```mermaid
classDiagram
    class Source {
        -sourceType: Type
        -pool: Pool
        -valid: bool
        -staticBuffer: StaticDataBuffer
        -pitch: float
        -volume: float
        -position: float[3]
        -velocity: float[3]
        -direction: float[3]
        -relative: bool
        -looping: bool
        -sampleRate: int
        -channels: int
        -bitDepth: int
        -decoder: Decoder
        -effectmap: Map
        -slotlist: Stack
        
        +prepareAtomic()
        +teardownAtomic()
        +playAtomic()
        +stopAtomic()
        +pauseAtomic()
        +resumeAtomic()
        +streamAtomic()
    }
    
    class StaticDataBuffer {
        -buffer: ALuint
        -size: ALsizei
    }
    
    Source --> StaticDataBuffer : uses
```

Sources: [src/modules/audio/openal/Source.cpp]()

## Source Pool Management

The Source Pool manages a limited set of OpenAL hardware audio sources. When a LÖVE Source is played, it requests an OpenAL source from the Pool. This system allows more LÖVE Sources to exist than the hardware can simultaneously play.

```mermaid
classDiagram
    class Pool {
        -sources: ALuint[MAX_SOURCES]
        -available: Queue~ALuint~
        -playing: Map~Source*, ALuint~
        -mutex: MutexRef
        -totalSources: int
        
        +isAvailable() bool
        +isPlaying(Source*) bool
        +update()
        +getActiveSourceCount() int
        +getMaxSources() int
        +assignSource(Source*, ALuint&, char&) bool
        +releaseSource(Source*, bool) bool
        +findSource(Source*, ALuint&) bool
        +getPlayingSources() Vector~Source*~
    }
    
    class PoolThread {
        -pool: Pool*
        -finish: bool
        -mutex: MutexRef
        
        +threadFunction()
        +setFinish()
    }
    
    class Audio {
        -pool: Pool*
        -poolThread: PoolThread*
    }
    
    Audio --> Pool : owns
    Audio --> PoolThread : owns
    PoolThread --> Pool : updates
```

Sources: [src/modules/audio/openal/Pool.cpp](), [src/modules/audio/openal/Audio.cpp]()

## Audio Playback Flow

The sequence for playing an audio source involves several components working together:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant AudioModule as "Audio Module"
    participant SourceObj as "Source"
    participant PoolObj as "Pool"
    participant OpenAL as "OpenAL"
    
    Game->>AudioModule: play(source)
    AudioModule->>SourceObj: play()
    SourceObj->>PoolObj: assignSource()
    alt Source Available
        PoolObj-->>SourceObj: AlSource ID
        SourceObj->>SourceObj: prepareAtomic()
        SourceObj->>OpenAL: alSourcePlay()
        OpenAL-->>SourceObj: Success
        SourceObj-->>AudioModule: Success
        AudioModule-->>Game: true
    else No Source Available
        PoolObj-->>SourceObj: Failure
        SourceObj-->>AudioModule: Failure
        AudioModule-->>Game: false
    end
```

Sources: [src/modules/audio/openal/Source.cpp:326-353](), [src/modules/audio/wrap_Audio.cpp:153-166]()

## Spatial Audio

The Audio System supports 3D spatial audio through OpenAL. This allows you to position sounds in a virtual 3D space and have them attenuate and shift based on the listener's position.

### Components of Spatial Audio

```mermaid
graph TD
    subgraph "Listener Properties"
        LP["Listener Position"] -- "AL_POSITION" --> OPENAL
        LO["Listener Orientation"] -- "AL_ORIENTATION" --> OPENAL
        LV["Listener Velocity"] -- "AL_VELOCITY" --> OPENAL
    end
    
    subgraph "Source Properties"
        SP["Source Position"] -- "AL_POSITION" --> OPENAL
        SV["Source Velocity"] -- "AL_VELOCITY" --> OPENAL
        SD["Source Direction"] -- "AL_DIRECTION" --> OPENAL
        SC["Source Cone"] -- "AL_CONE_*" --> OPENAL
        SRD["Reference Distance"] -- "AL_REFERENCE_DISTANCE" --> OPENAL
        SRF["Rolloff Factor"] -- "AL_ROLLOFF_FACTOR" --> OPENAL
        SMD["Max Distance"] -- "AL_MAX_DISTANCE" --> OPENAL
    end
    
    subgraph "Distance Models"
        DM["Distance Model"] -- "alDistanceModel()" --> OPENAL
        DM_NONE["None"]
        DM_INV["Inverse"]
        DM_INV_CLAMP["Inverse Clamped"]
        DM_LIN["Linear"]
        DM_LIN_CLAMP["Linear Clamped"]
        DM_EXP["Exponent"]
        DM_EXP_CLAMP["Exponent Clamped"]
        
        DM --> DM_NONE
        DM --> DM_INV
        DM --> DM_INV_CLAMP
        DM --> DM_LIN
        DM --> DM_LIN_CLAMP
        DM --> DM_EXP
        DM --> DM_EXP_CLAMP
    end
    
    OPENAL["OpenAL Spatial Processing"]
```

Sources: [src/modules/audio/openal/Audio.cpp:411-522](), [src/modules/audio/openal/Source.cpp:649-746]()

## Effects System

LÖVE's Audio System supports effects through OpenAL's EFX extension. These effects can transform sounds in various ways (reverb, echo, filters, etc.).

```mermaid
graph TD
    subgraph "Global Effects"
        GE["Audio:setEffect()"] --> EFX
    end
    
    subgraph "Source Effects"
        SE["Source:setEffect()"] --> EFX
    end
    
    subgraph "Filters"
        SF["Source:setFilter()"] --> EFX
    end
    
    EFX["OpenAL EFX Processing"]
    
    subgraph "Effect Types"
        REVERB["Reverb"]
        ECHO["Echo"]
        DISTORT["Distortion"]
        FILTER_LP["Lowpass Filter"]
        FILTER_HP["Highpass Filter"]
        FILTER_BP["Bandpass Filter"]
    end
    
    EFX --> REVERB
    EFX --> ECHO
    EFX --> DISTORT
    EFX --> FILTER_LP
    EFX --> FILTER_HP
    EFX --> FILTER_BP
```

Sources: [src/modules/audio/openal/Audio.cpp:602-646](), [src/modules/audio/openal/Source.cpp:1344-1521]()

## Recording System

The Audio System provides the ability to capture audio from recording devices like microphones.

```mermaid
graph TD
    ARD["Audio:getRecordingDevices()"] --> RD["RecordingDevice[]"]
    
    RD --> RStart["RecordingDevice:start()"]
    RD --> RStop["RecordingDevice:stop()"]
    RD --> RData["RecordingDevice:getData()"]
    
    RData --> SD["SoundData"]
    SD --> NS["Audio:newSource()"]
```

Sources: [src/modules/audio/openal/Audio.cpp:524-601]()

## Implementation Details

### Audio Module Initialization

When the Audio module is initialized, it:
1. Opens an OpenAL device
2. Creates an OpenAL context
3. Initializes EFX if supported
4. Creates a source pool
5. Starts a pool update thread

Sources: [src/modules/audio/openal/Audio.cpp:108-222]()

### Source Creation

Sources can be created in three ways:
1. From a SoundData object (static source)
2. From a Decoder object (stream source)
3. With explicit parameters (queue source)

Sources: [src/modules/audio/openal/Source.cpp:121-217]()

### Source Playback

When a source is played:
1. It requests an OpenAL source from the pool
2. It prepares the source (setting properties, queueing buffers)
3. It calls `alSourcePlay` to start playback
4. For streaming sources, it continuously updates buffers as needed

Sources: [src/modules/audio/openal/Source.cpp:326-353](), [src/modules/audio/openal/Source.cpp:382-465]()

## Platform Support

The Audio System is designed to work across multiple platforms. It includes fallback mechanisms, such as the Null Audio implementation, which is used when OpenAL is not available or audio is disabled.

Sources: [src/modules/audio/null/Audio.cpp](), [src/modules/audio/null/Source.cpp](), [src/modules/audio/wrap_Audio.cpp:640-674]()

---

# Page: Audio Sources and Playback

# Audio Sources and Playback

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/audio/Audio.h
- src/modules/audio/Source.cpp
- src/modules/audio/Source.h
- src/modules/audio/null/Audio.cpp
- src/modules/audio/null/Audio.h
- src/modules/audio/null/Source.cpp
- src/modules/audio/null/Source.h
- src/modules/audio/openal/Audio.cpp
- src/modules/audio/openal/Audio.h
- src/modules/audio/openal/Pool.cpp
- src/modules/audio/openal/Pool.h
- src/modules/audio/openal/Source.cpp
- src/modules/audio/openal/Source.h
- src/modules/audio/wrap_Audio.cpp
- src/modules/audio/wrap_Source.cpp
- src/modules/audio/wrap_Source.h

</details>



This page documents the Audio Source system in LÖVE, which is responsible for playing, controlling, and manipulating audio. Audio Sources are objects that represent a specific sound that can be played, paused, stopped, and modified in various ways. For information about the overall audio system architecture, see [Audio System](#4).

## Overview

The Audio Source system provides a flexible API for sound playback with three distinct source types to accommodate different audio needs. It handles resource management, spatial audio positioning, and playback control through its integration with OpenAL.

```mermaid
flowchart TD
    subgraph "Audio Source Types"
        Static["Static Source\n(Complete sound in memory)"]
        Stream["Stream Source\n(Streamed from file)"]
        Queue["Queueable Source\n(Programmatically filled)"]
    end

    subgraph "Source Creation"
        SoundData["SoundData"]
        Decoder["Decoder"]
        Raw["Raw Parameters\n(sampleRate, bitDepth, channels)"]
    end

    subgraph "Source Operations"
        Play["play()"]
        Pause["pause()"]
        Stop["stop()"]
        Seek["seek()"]
        Properties["Set Properties\n(volume, pitch, position, etc.)"]
    end

    SoundData --> Static
    Decoder --> Stream
    Raw --> Queue
    
    Static --> Play & Pause & Stop & Seek & Properties
    Stream --> Play & Pause & Stop & Seek & Properties
    Queue --> Play & Pause & Stop & Seek & Properties
```

Sources: [src/modules/audio/Source.h:42-55](), [src/modules/audio/wrap_Audio.cpp:47-116]()

## Source Types

LÖVE provides three distinct types of audio sources, each optimized for different use cases:

| Source Type | Description | Best Used For | Creation Method |
|-------------|-------------|---------------|-----------------|
| Static      | Loads the entire sound into memory at once | Short sound effects | `love.audio.newSource(data, "static")` |
| Stream      | Streams audio data from a file/decoder | Music, long sounds | `love.audio.newSource(data, "stream")` |
| Queue       | Programmatically filled with audio data | Procedural audio, voice chat | `love.audio.newQueueableSource()` |

### Static Sources

Static sources load the entire sound into memory at creation time. This provides immediate access to any part of the sound but uses more memory.

```lua
-- Creating a static source from a file
staticSource = love.audio.newSource("sound.wav", "static") 

-- Creating a static source from SoundData
staticSource = love.audio.newSource(soundData)
```

Internally, static sources use an OpenAL buffer that's filled once with all the sound data.

Sources: [src/modules/audio/openal/Source.cpp:121-142](), [src/modules/audio/wrap_Audio.cpp:47-102]()

### Stream Sources

Stream sources load audio data incrementally during playback. This uses less memory but has a small performance overhead.

```lua
-- Creating a streaming source (default)
streamSource = love.audio.newSource("music.mp3") 

-- Explicitly creating a streaming source
streamSource = love.audio.newSource("music.ogg", "stream") 
```

Internally, stream sources use multiple OpenAL buffers in a queue to enable continuous playback while loading new data.

Sources: [src/modules/audio/openal/Source.cpp:144-177](), [src/modules/audio/wrap_Audio.cpp:47-102]()

### Queueable Sources

Queueable sources allow you to manually feed audio data to the source. This is useful for procedurally generated audio or when streaming from a custom source.

```lua
-- Creating a queueable source (44.1kHz, 16-bit, stereo)
queueSource = love.audio.newQueueableSource(44100, 16, 2)

-- Queuing SoundData
queueSource:queue(soundData)
```

Queueable sources use a similar internal mechanism to stream sources but rely on user code to provide the audio data.

Sources: [src/modules/audio/openal/Source.cpp:179-217](), [src/modules/audio/wrap_Audio.cpp:104-116](), [src/modules/audio/wrap_Source.cpp:534-589]()

## Source Lifecycle

```mermaid
stateDiagram-v2
    [*] --> Created: newSource() or newQueueableSource()
    Created --> Playing: play()
    Playing --> Paused: pause()
    Paused --> Playing: play()
    Playing --> Stopped: stop() or finished
    Paused --> Stopped: stop()
    Stopped --> Playing: play()
    Stopped --> [*]: garbage collection
    
    note right of Created
        Properties can be set at any state
        (volume, pitch, position, etc.)
    end note
```

Sources: [src/modules/audio/openal/Source.cpp:326-378]()

## Source Pool System

LÖVE uses a Pool system to manage OpenAL sources efficiently. The Pool is responsible for:

1. Managing a fixed number of hardware audio channels (OpenAL sources)
2. Assigning sources to LÖVE Source objects when they're played
3. Releasing sources when they're stopped or finished playing

```mermaid
flowchart TD
    subgraph "Pool Management"
        Pool["Audio Pool"]
        ALSources["OpenAL Sources (limited by hardware)"]
        Available["Available Sources Queue"]
        Playing["Playing Sources Map"]
    end
    
    subgraph "Source Objects"
        Source1["Source Object 1"]
        Source2["Source Object 2"]
        Source3["Source Object 3 (waiting)"]
    end
    
    Pool --> ALSources
    Pool --> Available
    Pool --> Playing
    
    Source1 <-->|"assigned to"| ALSources
    Source2 <-->|"assigned to"| ALSources
    Source3 <-.->|"waiting for available source"| Available
    
    Playing ---|"tracks"| Source1
    Playing ---|"tracks"| Source2
```

The Pool imposes a hardware-dependent limit on the number of simultaneously playing sources (typically up to 64). When this limit is reached, attempting to play additional sources may fail unless other sources are stopped first.

Sources: [src/modules/audio/openal/Pool.cpp:33-106](), [src/modules/audio/openal/Audio.cpp:35-74]()

## Playback Control

### Individual Source Control

Each Source object provides methods to control its playback:

```lua
source = love.audio.newSource("sound.wav")
source:play()    -- Start playback
source:pause()   -- Pause playback
source:stop()    -- Stop playback completely
source:isPlaying() -- Check if source is playing
```

Sources: [src/modules/audio/openal/Source.cpp:326-366](), [src/modules/audio/wrap_Source.cpp:40-62]()

### Batch Operations

LÖVE also provides functions to control multiple sources at once:

```lua
-- Play multiple sources simultaneously
love.audio.play(sourceA, sourceB, sourceC)

-- Stop all playing sounds
love.audio.stop()

-- Pause all playing sounds and get a list of them
pausedSources = love.audio.pause()
```

Sources: [src/modules/audio/openal/Source.cpp:981-1106](), [src/modules/audio/wrap_Audio.cpp:153-208]()

## Source Properties

Sources have numerous properties that can be modified before or during playback:

### Basic Properties

```lua
-- Volume (0.0 to 1.0)
source:setVolume(0.5)

-- Pitch (1.0 is normal speed)
source:setPitch(2.0)  -- Play at double speed

-- Looping
source:setLooping(true)
```

Sources: [src/modules/audio/openal/Source.cpp:467-506](), [src/modules/audio/openal/Source.cpp:768-782]()

### Playback Position

```lua
-- Seek to 10 seconds from the start
source:seek(10, "seconds")

-- Get current playback position in seconds
time = source:tell("seconds")

-- Get total duration
duration = source:getDuration("seconds")
```

Sources: [src/modules/audio/openal/Source.cpp:509-649](), [src/modules/audio/wrap_Source.cpp:105-145]()

### Spatial Audio Properties

For positional/3D audio (most effective with mono sources):

```lua
-- Position in 3D space
source:setPosition(1, 0, 0)  -- 1 unit to the right

-- Velocity for Doppler effect
source:setVelocity(10, 0, 0)  -- Moving right at 10 units/second

-- Direction for directional sources
source:setDirection(1, 0, 0)  -- Pointing right

-- Cone for directional audio
source:setCone(innerAngle, outerAngle, outerVolume, outerHighGain)
```

Sources: [src/modules/audio/openal/Source.cpp:651-747](), [src/modules/audio/wrap_Source.cpp:147-234]()

### Attenuation Properties

These control how volume decreases with distance:

```lua
-- Set distance at which volume begins to decrease
source:setAttenuationDistances(reference, maximum)

-- Set rate of volume decrease
source:setRolloff(rolloff)

-- Set high-frequency air absorption
source:setAirAbsorption(factor)
```

Sources: [src/modules/audio/openal/Source.cpp:1191-1336](), [src/modules/audio/wrap_Source.cpp:291-347]()

## Streaming Implementation

For stream sources, LÖVE uses a buffer queue system to continuously feed data to OpenAL:

```mermaid
sequenceDiagram
    participant Game as "Game Loop"
    participant Source as "Stream Source"
    participant Decoder as "Sound Decoder"
    participant OpenAL as "OpenAL"
    
    Game->>Source: play()
    Source->>OpenAL: Create initial buffers
    loop While playing
        Source->>Decoder: Request chunk of audio data
        Decoder->>Source: Return decoded audio data
        Source->>OpenAL: Queue buffer with new data
        OpenAL-->>Source: Report processed buffers
        Source->>OpenAL: Unqueue processed buffers
    end
    Game->>Source: stop()
    Source->>OpenAL: Stop playback and clear buffers
```

Stream sources require periodic updates to keep their buffer queue filled. LÖVE handles this automatically in its update loop.

Sources: [src/modules/audio/openal/Source.cpp:381-465](), [src/modules/audio/openal/Source.cpp:1147-1189]()

## Queueable Source Usage

Queueable sources allow for manual feeding of audio data:

```lua
-- Create a queueable source (44.1kHz, 16-bit, stereo)
source = love.audio.newQueueableSource(44100, 16, 2)

-- Queue SoundData objects
source:queue(soundData1)
source:queue(soundData2)

-- Check how many buffers are available for queueing
freeBuffers = source:getFreeBufferCount()

-- Play the queued data
source:play()
```

You must ensure you queue data fast enough to prevent buffer underruns, which would cause playback interruptions.

Sources: [src/modules/audio/openal/Source.cpp:784-814](), [src/modules/audio/wrap_Source.cpp:534-589]()

## Filters and Effects

Sources can have filters and effects applied for audio processing:

```lua
-- Apply a low-pass filter
source:setFilter({type = "lowpass", volume = 1.0, highgain = 0.5})

-- Remove the filter
source:setFilter()

-- Apply a reverb effect
source:setEffect("reverb", {type = "reverb", decaytime = 3.0})

-- Remove the effect
source:setEffect("reverb", false)
```

These require OpenAL EFX extension support, which varies by platform.

Sources: [src/modules/audio/openal/Source.cpp:1344-1520](), [src/modules/audio/wrap_Source.cpp:356-532]()

## Resource Management

Sources should be properly managed to avoid resource leaks:

1. Call `source:stop()` when you're done with a source
2. Remove references to allow garbage collection
3. Be mindful of the source limit (~64 concurrent sources)

Internally, sources are managed through LÖVE's reference counting system.

Sources: [src/modules/audio/openal/Source.cpp:292-319]()

## Implementation Notes

- Sources are implemented using OpenAL for actual audio playback
- A null implementation is provided as a fallback when audio is unavailable
- Mobile platforms may have additional constraints (e.g., audio session interruptions)

Sources: [src/modules/audio/openal/Audio.cpp:208-222]()

---

# Page: Filesystem

# Filesystem

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/filesystem/File.cpp
- src/modules/filesystem/File.h
- src/modules/filesystem/Filesystem.cpp
- src/modules/filesystem/Filesystem.h
- src/modules/filesystem/NativeFile.cpp
- src/modules/filesystem/NativeFile.h
- src/modules/filesystem/physfs/File.cpp
- src/modules/filesystem/physfs/File.h
- src/modules/filesystem/physfs/Filesystem.cpp
- src/modules/filesystem/physfs/Filesystem.h
- src/modules/filesystem/wrap_File.cpp
- src/modules/filesystem/wrap_Filesystem.cpp
- src/modules/filesystem/wrap_Filesystem.h

</details>



The Filesystem module in LÖVE provides an interface for accessing, reading, and writing files within LÖVE games. It abstracts the underlying operating system's file operations and provides a secure sandbox for file access. The module uses the PhysicsFS (PhysFS) library to create a virtual file system that can mount various sources including directories, zip archives, and the game's own .love file.

For information about file-specific operations like reading, writing, and seeking within files, see the File API documentation.

## Architecture

The Filesystem module is a core part of LÖVE's architecture that bridges between the Lua game code and the underlying platform's file system capabilities.

```mermaid
classDiagram
    class Filesystem {
        <<Interface>>
        +init(arg0)
        +setIdentity(ident, appendToPath)
        +mount(archive, mountpoint, appendToPath)
        +read(filename, size)
        +write(filename, data, size)
        +getInfo(filepath)
        +getDirectoryItems(dir)
    }
    
    class PhysFSFilesystem {
        -saveIdentity: string
        -gameSource: string
        -fused: bool
        -requirePath: vector~string~
        +init(arg0)
        +setIdentity(ident, appendToPath)
        +setupWriteDirectory()
        +getFullCommonPath(path)
    }
    
    class File {
        <<Interface>>
        +open(mode)
        +close()
        +read(size)
        +write(data, size)
        +flush()
        +getMode()
    }
    
    class PhysFSFile {
        -filename: string
        -file: PHYSFS_File*
        -mode: Mode
        -bufferMode: BufferMode
        +open(mode)
        +read(size)
        +write(data, size)
    }
    
    class NativeFile {
        -filename: string
        -file: SDL_IOStream*
        -buffer: int8*
        +open(mode)
        +read(size)
        +write(data, size)
    }
    
    Filesystem <|-- PhysFSFilesystem
    File <|-- PhysFSFile
    File <|-- NativeFile
    Filesystem ..> File : creates
```

Sources: [src/modules/filesystem/Filesystem.h:60-338](), [src/modules/filesystem/physfs/Filesystem.h:39-143](), [src/modules/filesystem/File.h:44-160](), [src/modules/filesystem/physfs/File.h:41-91](), [src/modules/filesystem/NativeFile.h:38-89]()

## Virtual File System

The Filesystem module creates a virtual file system that abstracts the real file system. This allows games to:

1. Access files inside their .love package
2. Read/write files in the save directory
3. Mount additional archives or directories
4. Access various system directories in a platform-independent way

```mermaid
flowchart TD
    subgraph "Virtual File System"
        VFS["PhysFS Virtual File System"]
        MountPoints["Mount Points"]
        GameSource["Game Source (.love)"]
        SaveDir["Save Directory"]
        ExtraArchives["Extra Archives"]
    end
    
    subgraph "Physical Storage"
        LoveFile[".love File / Game Directory"]
        UserAppdata["User Appdata Directory"]
        ArchiveFiles["Zip/Archive Files"]
        ExternalDirs["External Directories"]
    end
    
    Game["Lua Game Code"] --> VFS
    VFS --> GameSource
    VFS --> SaveDir
    VFS --> ExtraArchives
    
    GameSource --> LoveFile
    SaveDir --> UserAppdata
    ExtraArchives --> ArchiveFiles
    ExtraArchives --> ExternalDirs
    
    MountPoints -.-> GameSource
    MountPoints -.-> SaveDir
    MountPoints -.-> ExtraArchives
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:109-128](), [src/modules/filesystem/physfs/Filesystem.cpp:377-418]()

## Key Concepts

### Identity

The identity is a string used to identify the game. It is used to create a subdirectory in the appropriate application data folder where the game can write files safely.

```mermaid
flowchart LR
    setIdentity["setIdentity(ident, appendToPath)"] --> SaveDir["Save Directory Creation"]
    SaveDir --> AppDataDir["System Appdata Directory"]
    
    subgraph "Common Paths"
        AppDataDir --> |"identity subfolder"| FinalSaveDir["Game's Save Directory"]
        AppDataDir --> |"if fused is true"| FusedDir["identity directly under AppData"]
        AppDataDir --> |"if not fused"| NonFusedDir["LOVE_APPDATA_FOLDER/identity"]
    end
    
    FinalSaveDir --> WriteDir["Write Directory for File Operations"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:181-214](), [src/modules/filesystem/physfs/Filesystem.cpp:581-618]()

### Source

The source is the location of the game's files. It can be a directory or a .love file. The source is mounted at the root of the virtual file system.

```mermaid
flowchart LR
    setSource["setSource(source)"] --> MountSource["Mount Source at Root"]
    MountSource --> |"Directory"| SourceDir["Directory Path"]
    MountSource --> |".love file"| LoveFile[".love Archive"]
    MountSource --> |"Fused executable"| FusedExe["Executable with Appended .love"]
    
    SourceDir & LoveFile & FusedExe --> FileAccess["File Access via Virtual FS"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:259-349]()

### Mounting

Mounting allows you to add directories or archives to the virtual file system.

```mermaid
flowchart TD
    subgraph "Mounting Methods"
        mount["mount(archive, mountpoint, appendToPath)"]
        mountFullPath["mountFullPath(archive, mountpoint, permissions, appendToPath)"]
        mountCommonPath["mountCommonPath(path, mountpoint, permissions, appendToPath)"]
    end
    
    mount & mountFullPath & mountCommonPath --> PhysFS["PHYSFS_mount()"]
    
    PhysFS --> VirtualFS["Virtual File System"]
    
    VirtualFS --> |"mountpoint/"| MountedLocation["Mounted Files and Directories"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:377-480]()

## Common Paths

The Filesystem module provides access to several common paths that are useful for games:

| Common Path Constant | Description | Platform Example |
|----------------------|-------------|-----------------|
| `COMMONPATH_APP_SAVEDIR` | The directory where the game can save files | `C:/Users/Username/AppData/Roaming/LOVE/GameName` (Windows) |
| `COMMONPATH_APP_DOCUMENTS` | Application-specific documents directory | `~/Documents/LOVE/GameName` (macOS) |
| `COMMONPATH_USER_HOME` | User's home directory | `C:/Users/Username` (Windows) |
| `COMMONPATH_USER_APPDATA` | User's application data directory | `C:/Users/Username/AppData/Roaming` (Windows) |
| `COMMONPATH_USER_DESKTOP` | User's desktop directory | `~/Desktop` (macOS) |
| `COMMONPATH_USER_DOCUMENTS` | User's documents directory | `~/Documents` (Linux) |

Sources: [src/modules/filesystem/Filesystem.h:74-83](), [src/modules/filesystem/Filesystem.cpp:243-251](), [src/modules/filesystem/physfs/Filesystem.cpp:581-744]()

## File Operations

### Reading and Writing Files

The Filesystem module provides high-level functions for reading from and writing to files:

```mermaid
flowchart TD
    subgraph "High-Level Operations"
        read["read(filename, size)"]
        write["write(filename, data, size)"]
        append["append(filename, data, size)"]
    end
    
    subgraph "File Object Operations"
        openFile["openFile(filename, mode)"]
        fileRead["file:read(size)"]
        fileWrite["file:write(data, size)"]
        fileClose["file:close()"]
    end
    
    read --> |"Creates temporary File"| tempFile1["File(filename, MODE_READ)"]
    write --> |"Creates temporary File"| tempFile2["File(filename, MODE_WRITE)"]
    append --> |"Creates temporary File"| tempFile3["File(filename, MODE_APPEND)"]
    
    openFile --> |"Returns"| File
    
    tempFile1 & File --> fileRead
    tempFile2 & tempFile3 & File --> fileWrite
    tempFile1 & tempFile2 & tempFile3 & File --> fileClose
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:892-924](), [src/modules/filesystem/physfs/File.cpp:189-223]()

### File Information

```mermaid
flowchart LR
    getInfo["getInfo(filepath)"] --> PHYSFS_stat["PHYSFS_stat()"]
    
    PHYSFS_stat --> |"Returns"| Info["Info Structure"]
    
    Info --> size["size: int64"]
    Info --> modtime["modtime: int64"]
    Info --> readonly["readonly: bool"]
    Info --> type["type: FileType"]
    
    type --> |"Can be"| FileTypes["FILETYPE_FILE, FILETYPE_DIRECTORY, FILETYPE_SYMLINK, FILETYPE_OTHER"]
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:829-852](), [src/modules/filesystem/Filesystem.h:100-107]()

## Initialization and Setup

The Filesystem module must be initialized before use, and typically the game's identity and source need to be set:

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant FS as "Filesystem Module"
    participant PhysFS as "PhysFS Library"
    participant OS as "Operating System"
    
    Game->>FS: init(arg0)
    FS->>PhysFS: PHYSFS_init(arg0)
    PhysFS->>OS: Initialize file system access
    
    Game->>FS: setIdentity("mygame")
    FS->>FS: Determine save directory path
    
    Game->>FS: setSource("path/to/game.love")
    FS->>PhysFS: PHYSFS_mount(source, NULL, 1)
    
    Note over Game,OS: Game can now read files from source and write to save directory
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:153-164](), [src/modules/filesystem/physfs/Filesystem.cpp:181-214](), [src/modules/filesystem/physfs/Filesystem.cpp:259-349]()

## Platform-Specific Behaviors

The Filesystem module handles platform-specific differences, providing a consistent API across all supported platforms:

| Platform | Save Directory Location | User Directory | Application Data |
|----------|-------------------------|----------------|------------------|
| Windows | `%APPDATA%\LOVE\Identity` | `C:/Users/Username` | `%APPDATA%` |
| macOS | `~/Library/Application Support/LOVE/Identity` | `~` | `~/Library/Application Support` |
| Linux | `~/.local/share/love/Identity` | `~` | `~/.local/share` |
| Android | External or internal storage path | `/sdcard` | App-specific storage |
| iOS | App sandbox | App sandbox | App sandbox |

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:620-742]()

## Lua Integration

The Filesystem module provides special functionality for Lua integration, including custom loaders for the `require` function:

```mermaid
flowchart TD
    require["require('module')"] --> loveLoader["love.filesystem custom loader"]
    
    loveLoader --> searchPath["Search in require path"]
    searchPath --> |"Found module"| load["Load module"]
    searchPath --> |"Not found"| nextLoader["Try next loader"]
    
    load --> executeModule["Execute module code"]
    
    subgraph "Require Path"
        defaultPaths["?.lua;?/init.lua"]
        customPaths["Custom paths set with setRequirePath()"]
    end
    
    searchPath -.-> defaultPaths
    searchPath -.-> customPaths
```

Sources: [src/modules/filesystem/wrap_Filesystem.cpp:897-929](), [src/modules/filesystem/physfs/Filesystem.cpp:962-967]()

## Best Practices

### Security Considerations

- Always use relative paths within the virtual filesystem
- Use the `write` directory for saving user data
- Don't allow arbitrary mounting of external directories
- Remember that the save directory is typically per-user, not per-machine

### Performance Tips

- Use buffered file operations for better performance
- Consider using `FileData` for small files that are read frequently
- Mount archives instead of individual files when possible
- Be careful with large directory listings as they can be slow

## Conclusion

The Filesystem module in LÖVE provides a powerful, cross-platform interface for file operations. It abstracts away platform-specific details while providing robust features like virtual file system mounting, sandboxed file access, and integration with Lua's module system. Understanding the concepts of identity, source, and mounting is key to effectively using the filesystem in LÖVE games.

---

# Page: File Operations

# File Operations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/modules/filesystem/File.cpp
- src/modules/filesystem/File.h
- src/modules/filesystem/Filesystem.cpp
- src/modules/filesystem/Filesystem.h
- src/modules/filesystem/NativeFile.cpp
- src/modules/filesystem/NativeFile.h
- src/modules/filesystem/physfs/File.cpp
- src/modules/filesystem/physfs/File.h
- src/modules/filesystem/physfs/Filesystem.cpp
- src/modules/filesystem/physfs/Filesystem.h
- src/modules/filesystem/wrap_File.cpp
- src/modules/filesystem/wrap_Filesystem.cpp
- src/modules/filesystem/wrap_Filesystem.h

</details>



This page documents the file operations system in the LÖVE game engine, which provides capabilities for reading and writing files, managing directories, and creating a virtual file system. The file operations are built on top of PhysFS (Physical File System), providing a portable, abstract file system that works across different platforms.

For information about the overall filesystem module, see [Filesystem](#5).

Sources: [src/modules/filesystem/Filesystem.h:60-339]()

## File System Architecture

LÖVE's file system implementation consists of two main components:

1. **PhysFS-based virtual file system** - Handles game assets, save files, and mounted archives
2. **Native file system access** - Provides direct access to OS files when needed

```mermaid
graph TD
    subgraph "Lua API Layer"
        LoveFS["love.filesystem API"]
    end
    
    subgraph "Implementation Layer"
        Filesystem["filesystem::Filesystem<interface>"]
        PhysfsFS["physfs::Filesystem"]
        File["filesystem::File<interface>"]
        PhysfsFile["physfs::File"]
        NativeFile["NativeFile"]
        FileData["FileData"]
    end
    
    subgraph "External Libraries"
        PhysFS["PhysFS Library"]
        SDL_IO["SDL I/O"]
    end
    
    LoveFS --> Filesystem
    Filesystem --> PhysfsFS
    PhysfsFS --> PhysFS
    PhysfsFS --> PhysfsFile
    PhysfsFile --> PhysFS
    NativeFile --> SDL_IO
    
    File <|-- PhysfsFile
    File <|-- NativeFile
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:20-75](), [src/modules/filesystem/NativeFile.cpp:20-38](), [src/modules/filesystem/Filesystem.h:61-63]()

## File Objects and Operations

### File Classes

The file system provides two main file implementations:

```mermaid
classDiagram
    class Stream {
        <<interface>>
        +read(dst, size): int64
        +write(data, size): bool
        +isReadable(): bool
        +isWritable(): bool
        +isSeekable(): bool
    }
    
    class File {
        <<interface>>
        +open(mode): bool
        +close(): bool
        +isOpen(): bool
        +read(): FileData*
        +isEOF(): bool
        +setBuffer(bufmode, size): bool
        +getBuffer(): BufferMode
        +getMode(): Mode
        +getFilename(): string
        +enum Mode
        +enum BufferMode
    }
    
    class PhysfsFile {
        -PHYSFS_File* file
        -std::string filename
        -Mode mode
        -BufferMode bufferMode
    }
    
    class NativeFile {
        -SDL_IOStream* file
        -std::string filename
        -Mode mode
        -int8* buffer
        -BufferMode bufferMode
    }
    
    Stream <|-- File
    File <|-- PhysfsFile
    File <|-- NativeFile
```

Sources: [src/modules/filesystem/File.h:44-160](), [src/modules/filesystem/physfs/File.h:41-90](), [src/modules/filesystem/NativeFile.h:38-86]()

### File Modes

When opening files, four modes are available:

| Mode | Description | Constant |
|------|-------------|----------|
| Read | Opens file for reading | `MODE_READ` |
| Write | Opens file for writing (creates or overwrites) | `MODE_WRITE` |
| Append | Opens file for appending data | `MODE_APPEND` |
| Closed | Represents a closed file | `MODE_CLOSED` |

Sources: [src/modules/filesystem/File.h:55-62](), [src/modules/filesystem/File.cpp:97-103]()

### Buffer Modes

File operations can be buffered for improved performance:

| Buffer Mode | Description | Constant |
|-------------|-------------|----------|
| None | No buffering | `BUFFER_NONE` |
| Line | Line buffering (flushes on newlines) | `BUFFER_LINE` |
| Full | Full buffering (flushes when buffer is full) | `BUFFER_FULL` |

Sources: [src/modules/filesystem/File.h:64-70](), [src/modules/filesystem/File.cpp:106-111]()

## Reading and Writing Files

### Reading Files

The filesystem provides multiple methods for reading files:

1. **Direct reading**: 
   ```lua
   local content = love.filesystem.read("filename.txt")
   ```

2. **File object reading**:
   ```lua
   local file = love.filesystem.openFile("filename.txt", "r")
   local content = file:read()
   file:close()
   ```

Internally, the `read` operation is implemented in:

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:892-906](), [src/modules/filesystem/physfs/File.cpp:189-198]()

### Writing Files

Similarly, writing can be done in two ways:

1. **Direct writing**:
   ```lua
   love.filesystem.write("filename.txt", "content")
   ```

2. **File object writing**:
   ```lua
   local file = love.filesystem.openFile("filename.txt", "w")
   file:write("content")
   file:close()
   ```

Internally, writing is implemented in:

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:908-924](), [src/modules/filesystem/physfs/File.cpp:200-223]()

### File Information

To get information about files, use:

```lua
local info = love.filesystem.getInfo("filename.txt")
```

This returns information including:
- File type (file, directory, symlink)
- File size
- Modification time
- Read-only status

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:829-852](), [src/modules/filesystem/wrap_Filesystem.cpp:537-602]()

## Directory Operations

### Creating Directories

```lua
love.filesystem.createDirectory("mydir")
```

Creates a new directory in the save directory.

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:854-876]()

### Listing Directory Contents

```lua
local items = love.filesystem.getDirectoryItems("mydir")
```

Returns a table of all files and directories in the specified directory.

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:926-941]()

### Removing Files and Directories

```lua
love.filesystem.remove("path/to/file.txt")
```

Removes a file or directory.

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:878-890]()

## Virtual File System

### Mounting Directories and Archives

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant LoveFS as "love.filesystem"
    participant FSImpl as "physfs::Filesystem"
    participant PhysFS as "PhysFS Library"
    
    Game->>LoveFS: mount("assets.zip", "assets")
    LoveFS->>FSImpl: mount("assets.zip", "assets")
    FSImpl->>PhysFS: PHYSFS_mount("assets.zip", "assets", appendToPath)
    PhysFS-->>FSImpl: success/failure
    FSImpl-->>LoveFS: boolean result
    LoveFS-->>Game: boolean result
```

The mount function allows adding new directories or archives to the virtual file system:

```lua
love.filesystem.mount("assets.zip", "assets")
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:377-417](), [src/modules/filesystem/wrap_Filesystem.cpp:113-153]()

### Identity and Save Directory

Setting an identity creates a dedicated save directory for your game:

```lua
love.filesystem.setIdentity("mygame")
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:181-252](), [src/modules/filesystem/wrap_Filesystem.cpp:80-89]()

### Initialization Sequence

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant LoveFS as "love.filesystem"
    participant FSImpl as "physfs::Filesystem"
    participant PhysFS as "PhysFS Library"
    
    Game->>LoveFS: init(arg0)
    LoveFS->>FSImpl: init(arg0)
    FSImpl->>PhysFS: PHYSFS_init(arg0)
    FSImpl->>FSImpl: setSymlinksEnabled(true)
    
    Game->>LoveFS: setIdentity("mygame")
    LoveFS->>FSImpl: setIdentity("mygame")
    FSImpl->>FSImpl: setupWriteDirectory()
    
    Game->>LoveFS: setSource("game.love")
    LoveFS->>FSImpl: setSource("game.love")
    FSImpl->>PhysFS: PHYSFS_mount(source, NULL, 1)
```

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:153-164](), [src/modules/filesystem/physfs/Filesystem.cpp:181-252](), [src/modules/filesystem/physfs/Filesystem.cpp:259-349]()

## Common Paths

The file system provides access to standard directories through the `CommonPath` enum:

| Common Path | Description | Constant |
|-------------|-------------|----------|
| Save Directory | Game-specific save location | `COMMONPATH_APP_SAVEDIR` |
| App Documents | Application documents directory | `COMMONPATH_APP_DOCUMENTS` |
| User Home | User's home directory | `COMMONPATH_USER_HOME` |
| User AppData | User's app data folder | `COMMONPATH_USER_APPDATA` |
| User Desktop | User's desktop | `COMMONPATH_USER_DESKTOP` |
| User Documents | User's documents folder | `COMMONPATH_USER_DOCUMENTS` |

These paths are accessed using:

```lua
love.filesystem.getFullCommonPath("userhome")
```

The implementation differs by platform:

```mermaid
graph TD
    subgraph "Common Paths API"
        getFullCommonPath["getFullCommonPath()"]
    end
    
    subgraph "Platform Implementations"
        Windows["Windows Implementation<br>SHGetKnownFolderPath()"]
        macOS["macOS/iOS Implementation<br>apple::getUserDirectory()"]
        Linux["Linux Implementation<br>PHYSFS_getUserDir + XDG"]
        Android["Android Implementation<br>SDL_GetAndroidStoragePath()"]
    end
    
    getFullCommonPath --> Windows
    getFullCommonPath --> macOS
    getFullCommonPath --> Linux
    getFullCommonPath --> Android
```

Sources: [src/modules/filesystem/Filesystem.h:74-83](), [src/modules/filesystem/physfs/Filesystem.cpp:581-744](), [src/modules/filesystem/wrap_Filesystem.cpp:465-474]()

## Error Handling

File operations use several error handling mechanisms:

1. **Boolean return values** - Most operations return `true` or `false` to indicate success
2. **Exceptions** - Critical errors throw exceptions with descriptive messages
3. **Lua error object** - File errors in the Lua API return `nil, error_message`

```mermaid
sequenceDiagram
    participant Game as "Game Code"
    participant LoveFS as "love.filesystem"
    participant FSImpl as "Filesystem Implementation"
    
    Game->>LoveFS: read("nonexistent.txt")
    LoveFS->>FSImpl: read("nonexistent.txt")
    FSImpl--xLoveFS: throw Exception("Could not open file")
    LoveFS-->>Game: nil, "Could not open file"
```

Sources: [src/modules/filesystem/wrap_Filesystem.cpp:632-658](), [src/modules/filesystem/physfs/File.cpp:100-109]()

## Lua Integration

The filesystem is exposed to Lua through a wrapper that translates between Lua calls and C++ implementation:

```mermaid
graph TD
    subgraph "Lua API"
        read["love.filesystem.read()"]
        write["love.filesystem.write()"]
        openFile["love.filesystem.openFile()"]
        getInfo["love.filesystem.getInfo()"]
        mount["love.filesystem.mount()"]
    end
    
    subgraph "C++ Wrapper Functions"
        w_read["w_read()"]
        w_write["w_write()"]
        w_openFile["w_openFile()"]
        w_getInfo["w_getInfo()"]
        w_mount["w_mount()"]
    end
    
    subgraph "C++ Implementation"
        Filesystem["physfs::Filesystem"]
        PhysfsFile["physfs::File"]
    end
    
    read --> w_read
    write --> w_write
    openFile --> w_openFile
    getInfo --> w_getInfo
    mount --> w_mount
    
    w_read --> Filesystem
    w_write --> Filesystem
    w_openFile --> Filesystem
    w_getInfo --> Filesystem
    w_mount --> Filesystem
```

The Lua wrapper handles type conversion, error handling, and multiple call signatures:

Sources: [src/modules/filesystem/wrap_Filesystem.cpp:617-698](), [src/modules/filesystem/wrap_File.cpp:129-146]()

## Custom Lua Module Loading

LÖVE implements custom `require` functionality through the filesystem:

1. **Lua module loader** - Searches for `.lua` files in the virtual filesystem
2. **C module loader** - Loads dynamic libraries with platform-specific extensions

```mermaid
graph TD
    subgraph "Lua Require System"
        require["require('module')"]
        loader["filesystem.loader()"]
        extloader["filesystem.extloader()"]
    end
    
    subgraph "Module Search Paths"
        luaPath["requirePath: {'?.lua', '?/init.lua'}"]
        cPath["cRequirePath: {'??'}"]
    end
    
    subgraph "Implementation"
        searchFiles["Search for module in virtual filesystem"]
        loadLua["Load Lua file with PhysFS"]
        searchLibs["Search for library with platform extension"]
        loadLib["Load dynamic library"]
    end
    
    require --> loader
    require --> extloader
    loader --> luaPath
    extloader --> cPath
    
    luaPath --> searchFiles
    searchFiles --> loadLua
    
    cPath --> searchLibs
    searchLibs --> loadLib
```

Sources: [src/modules/filesystem/wrap_Filesystem.cpp:897-1039](), [src/modules/filesystem/physfs/Filesystem.cpp:139-141]()

## Implementation Details

### PhysFS vs. Native Files

The system contains two file implementations:

1. **PhysFS Files** - Used for the virtual filesystem:
   - Game assets from mounted archives
   - Save files in the game's save directory
   - Files within mounted directories

2. **Native Files** - Used for direct OS access:
   - Files outside the virtual filesystem
   - Files that need OS-specific functionality

Sources: [src/modules/filesystem/physfs/File.cpp:41-90](), [src/modules/filesystem/NativeFile.cpp:38-87]()

### File Buffering Implementation

Buffering improves performance by reducing system calls:

- **PhysFS implementation**: Uses `PHYSFS_setBuffer()` 
- **Native implementation**: Implements custom buffering with memory management

Sources: [src/modules/filesystem/physfs/File.cpp:262-304](), [src/modules/filesystem/NativeFile.cpp:336-443]()

## Platform-Specific Considerations

LÖVE's file operations handle platform differences transparently:

- **Windows**: Uses SHGetKnownFolderPath for common paths
- **macOS/iOS**: Uses apple::getUserDirectory
- **Linux**: Uses XDG directories and environment variables
- **Android**: Uses special handling for internal/external storage

Sources: [src/modules/filesystem/physfs/Filesystem.cpp:620-706]()

This unified interface ensures your game's file operations work consistently across all supported platforms.

Sources: [src/modules/filesystem/Filesystem.cpp:195-231]()

---

# Page: Platform Integration

# Platform Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- extra/windows/love.rc
- platform/unix/love.6
- platform/xcode/ios/love-ios.plist
- platform/xcode/liblove.xcodeproj/project.pbxproj
- platform/xcode/love.xcodeproj/project.pbxproj
- platform/xcode/macosx/liblove-macosx.plist
- platform/xcode/macosx/love-macosx.plist
- readme-iOS.rtf
- readme.md
- src/common/config.h
- src/common/version.h
- src/love.cpp
- src/modules/event/sdl/Event.cpp
- src/modules/love/boot.lua
- src/modules/love/callbacks.lua
- src/modules/love/love.cpp
- src/modules/window/Window.cpp
- src/modules/window/Window.h
- src/modules/window/sdl/Window.cpp
- src/modules/window/sdl/Window.h
- src/modules/window/wrap_Window.cpp
- src/modules/window/wrap_Window.h

</details>



Platform integration in LÖVE refers to how the game engine interfaces with different operating systems (Windows, macOS, Linux, Android, iOS). This includes window management, event handling, file system access, graphics backend selection, and platform-specific features. For information about specific subsystems like window management or event handling, see [Window and Event System](#6.1).

## Architecture Overview

LÖVE achieves cross-platform functionality primarily through SDL3 (Simple DirectMedia Layer), which provides abstraction for window management, input handling, and other platform-specific interactions.

### Platform Integration Architecture

```mermaid
graph TD
    subgraph "User Code"
        Game["Game Code (Lua)"]
    end
    
    subgraph "LÖVE API Layer"
        LuaAPI["LÖVE Lua API"]
        Game --> LuaAPI
        LuaAPI --> WindowAPI["love.window"]
        LuaAPI --> EventAPI["love.event"]
        LuaAPI --> GraphicsAPI["love.graphics"]
        LuaAPI --> FilesystemAPI["love.filesystem"]
    end
    
    subgraph "LÖVE Module Layer"
        WindowAPI --> WindowModule["Window Module"]
        EventAPI --> EventModule["Event Module"]
        GraphicsAPI --> GraphicsModule["Graphics Module"]
        FilesystemAPI --> FilesystemModule["Filesystem Module"]
    end
    
    subgraph "Platform Abstraction Layer"
        WindowModule --> SDLWindow["SDLWindow"]
        EventModule --> SDLEvent["SDLEvent"]
        GraphicsModule --> GraphicsBackends["Graphics Backends"]
        FilesystemModule --> PhysFS["PhysFS"]
        
        SDLWindow --> SDL["SDL3"]
        SDLEvent --> SDL
        GraphicsBackends --> OpenGL["OpenGL Backend"]
        GraphicsBackends --> Vulkan["Vulkan Backend"]
        GraphicsBackends --> Metal["Metal Backend"]
    end
    
    subgraph "Operating System Layer"
        SDL --> PlatformCode["Platform APIs"]
        OpenGL --> PlatformCode
        Vulkan --> PlatformCode
        Metal --> PlatformCode
        PhysFS --> PlatformCode
        
        PlatformCode --> Windows["Windows"]
        PlatformCode --> MacOS["macOS"]
        PlatformCode --> Linux["Linux"]
        PlatformCode --> Android["Android"]
        PlatformCode --> iOS["iOS"]
    end
```

Sources: [src/common/config.h:23-133](), [src/modules/window/sdl/Window.h:39-194](), [CMakeLists.txt:31-223]()

## Platform Detection

LÖVE detects the platform at compile time using preprocessor macros defined in `config.h`:

```mermaid
graph TD
    subgraph "Platform Detection in config.h"
        PlatformCheck["Platform Check"]
        PlatformCheck --> WindowsCheck["#if defined(WIN32) || defined(_WIN32)"]
        PlatformCheck --> LinuxCheck["#if defined(linux) || defined(__linux)"]
        PlatformCheck --> AndroidCheck["#if defined(__ANDROID__)"]
        PlatformCheck --> AppleCheck["#if defined(__APPLE__)"]

        WindowsCheck --> LOVE_WINDOWS["LOVE_WINDOWS"]
        LinuxCheck --> LOVE_LINUX["LOVE_LINUX"]
        AndroidCheck --> LOVE_ANDROID["LOVE_ANDROID"]

        AppleCheck --> TargetCheck["#include <TargetConditionals.h>"]
        TargetCheck --> iOSCheck["#if TARGET_OS_IPHONE"]
        TargetCheck --> MacOSCheck["#elif TARGET_OS_MAC"]

        iOSCheck --> LOVE_IOS["LOVE_IOS"]
        MacOSCheck --> LOVE_MACOS["LOVE_MACOS"]
    end
    
    subgraph "Graphics Backend Selection"
        LOVE_WINDOWS & LOVE_LINUX & LOVE_ANDROID --> LOVE_GRAPHICS_VULKAN
        LOVE_MACOS & LOVE_IOS --> LOVE_GRAPHICS_METAL
    end
```

Sources: [src/common/config.h:24-59](), [src/common/config.h:126-132]()

## Window Management

The Window module handles creating and managing the game window across different platforms. It's implemented as an abstract `Window` class with an SDL-specific implementation (`SDLWindow`).

### Window Class Hierarchy

```mermaid
classDiagram
    class Window {
        <<abstract>>
        +setWindow(width, height, settings)
        +getWindow(width, height, settings)
        +setFullscreen(fullscreen, fstype)
        +getDisplayCount()
        +showMessageBox(title, message, type)
        +setVSync(vsync)
        +getVSync()
        +setDisplaySleepEnabled(enable)
        +toPixels(x)
        +fromPixels(x)
    }
    
    class SDLWindow {
        -SDL_Window* window
        -SDL_GLContext glcontext
        -metalView
        -createWindowAndContext()
        -updateSettings()
        +setWindow(width, height, settings)
        +getWindow(width, height, settings)
        +setFullscreen(fullscreen, fstype)
        +getDisplayCount()
        +showMessageBox(title, message, type)
    }
    
    Window <|-- SDLWindow
    
    class WindowSettings {
        +fullscreen: bool
        +fstype: FullscreenType
        +vsync: int
        +msaa: int
        +stencil: bool
        +depth: bool
        +resizable: bool
        +minwidth: int
        +minheight: int
        +borderless: bool
        +centered: bool
        +displayindex: int
        +usedpiscale: bool
        +refreshrate: int
        +x: int
        +y: int
    }
    
    SDLWindow --> WindowSettings: uses
```

Sources: [src/modules/window/Window.h:54-262](), [src/modules/window/sdl/Window.h:39-194](), [src/modules/window/sdl/Window.cpp:77-459]()

### Window Creation Process

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant API as love.window API
    participant SDLWindow as SDLWindow class
    participant SDL as SDL3
    participant OS as OS Window System
    
    Game->>API: love.window.setMode(width, height, settings)
    API->>SDLWindow: setWindow(width, height, settings)
    
    SDLWindow->>SDLWindow: Process settings
    SDLWindow->>SDL: Create window flags
    
    alt New window needed
        SDLWindow->>SDLWindow: createWindowAndContext()
        SDLWindow->>SDL: SDL_CreateWindow()
        SDL->>OS: Create OS window
        
        alt OpenGL renderer
            SDLWindow->>SDL: SDL_GL_CreateContext()
            SDL->>OS: Create OpenGL context
        else Metal renderer
            SDLWindow->>SDL: SDL_Metal_CreateView()
        else Vulkan renderer
            SDLWindow->>SDL: Set Vulkan window flag
        end
    else Update existing window
        SDLWindow->>SDL: SDL_SetWindowSize()
        SDLWindow->>SDL: SDL_SetWindowFullscreen()
        SDLWindow->>SDL: Update window properties
    end
    
    SDLWindow->>SDLWindow: updateSettings()
    SDLWindow->>API: Return result
    API->>Game: Return success/failure
```

Sources: [src/modules/window/sdl/Window.cpp:480-691](), [src/modules/window/sdl/Window.cpp:286-453]()

## Event Handling

The Event module processes system events (keyboard, mouse, touch, etc.) and makes them available to Lua code.

### Event Handling Flow

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant SDL as SDL3
    participant SDLEvent as SDLEvent class
    participant EventQueue as Event Queue
    participant Game as Game Code
    
    OS->>SDL: Generate OS event
    
    alt With pump()
        Game->>SDLEvent: love.event.pump()
        SDLEvent->>SDL: SDL_WaitEventTimeout() / SDL_PollEvent()
    end
    
    SDL->>SDLEvent: Return SDL_Event
    SDLEvent->>SDLEvent: convert(SDL_Event)
    SDLEvent->>EventQueue: Push converted Message
    
    Game->>EventQueue: love.event.poll()
    EventQueue->>Game: Return event messages
    
    opt Handle events
        Game->>Game: Call event callbacks (love.keypressed, etc.)
    end
```

Sources: [src/modules/event/sdl/Event.cpp:112-209](), [src/modules/event/sdl/Event.cpp:222-582]()

### Event Conversion

The SDL implementation of the Event module converts SDL events to LÖVE event messages. The conversion process handles various event types:

- Keyboard events
- Mouse events
- Touch events
- Joystick/gamepad events
- Window events
- System events

```mermaid
flowchart TD
    SDLEvent["SDL_Event"] --> Convert["convert() method"]
    
    Convert --> KeyboardEvents["Keyboard Events:
    - keypressed
    - keyreleased
    - textinput
    - textedited"]
    
    Convert --> MouseEvents["Mouse Events:
    - mousemoved
    - mousepressed
    - mousereleased
    - wheelmoved"]
    
    Convert --> TouchEvents["Touch Events:
    - touchpressed
    - touchreleased
    - touchmoved"]
    
    Convert --> WindowEvents["Window Events:
    - focus gained/lost
    - visible/hidden
    - resize
    - minimize/maximize"]
    
    Convert --> SystemEvents["System Events:
    - quit
    - lowmemory
    - displayrotated"]
    
    Convert --> OtherEvents["Other Events:
    - joystick/gamepad
    - dropfile
    - directory dropped"]
    
    KeyboardEvents & MouseEvents & TouchEvents & WindowEvents & SystemEvents & OtherEvents --> Message["LÖVE Message Object"]
```

Sources: [src/modules/event/sdl/Event.cpp:222-582](), [src/modules/event/sdl/Event.cpp:584-713]()

## Graphics Backend Selection

LÖVE selects the appropriate graphics backend based on the platform:

```mermaid
flowchart TD
    Platform["Platform Detection"] --> Backend["Graphics Backend Selection"]
    
    Backend --> OpenGL["OpenGL Backend
    (All platforms)"]
    
    Backend -->|"if LOVE_GRAPHICS_VULKAN defined"| Vulkan["Vulkan Backend
    (Windows, Linux, Android)"]
    
    Backend -->|"if LOVE_GRAPHICS_METAL defined"| Metal["Metal Backend
    (macOS, iOS)"]
    
    OpenGL & Vulkan & Metal --> Graphics["LÖVE Graphics Module"]
```

Sources: [src/common/config.h:126-132](), [src/modules/window/sdl/Window.cpp:366-424](), [CMakeLists.txt:626-709]()

## Multi-Platform Build System

LÖVE's build system is designed to support multiple platforms:

```mermaid
flowchart TD
    BuildSystem["LÖVE Build System"] --> CMake["CMake Configuration"]
    BuildSystem --> XcodeProj["Xcode Projects"]
    
    CMake --> LinuxBuild["Linux/Unix Build"]
    CMake --> WindowsBuild["Windows Build (with Megasource)"]
    
    XcodeProj --> MacOSBuild["macOS Build"]
    XcodeProj --> iOSBuild["iOS Build"]
    
    LinuxBuild & WindowsBuild & MacOSBuild & iOSBuild --> Deps["Platform Dependencies"]
    
    Deps --> SDL3["SDL3"]
    Deps --> Graphics["Graphics APIs:
    - OpenGL
    - Vulkan
    - Metal"]
    Deps --> Audio["Audio:
    - OpenAL"]
    Deps --> Others["Other Dependencies:
    - Lua/LuaJIT
    - FreeType
    - etc."]
```

Sources: [CMakeLists.txt:21-223](), [platform/xcode/love.xcodeproj/project.pbxproj:1-68]()

## Mobile Platform Support

LÖVE provides special handling for mobile platforms (Android and iOS):

### Mobile-Specific Features

1. **Touch Input**: Handles touch events differently from mouse events
2. **Screen Orientation**: Manages orientation changes
3. **App Lifecycle**: Handles app going into background/foreground
4. **Safe Area**: Accounts for notches, system UI bars
5. **Platform-Specific Filesystem**: Different filesystem access rules

```mermaid
flowchart TD
    MobilePlatform["Mobile Platform Integration"] --> TouchInput["Touch Input Handling"]
    MobilePlatform --> AppLifecycle["App Lifecycle Management"]
    MobilePlatform --> OrientationChanges["Screen Orientation Changes"]
    MobilePlatform --> SafeArea["Safe Area Handling"]
    MobilePlatform --> FileAccess["Platform-Specific File Access"]
    
    AppLifecycle --> Background["Background Events"]
    AppLifecycle --> Foreground["Foreground Events"]
    
    OrientationChanges --> Portrait["Portrait Mode"]
    OrientationChanges --> Landscape["Landscape Mode"]
    
    SafeArea --> Notch["Notch Detection"]
    SafeArea --> SystemUI["System UI Avoidance"]
    
    FileAccess --> AndroidFiles["Android Storage Access"]
    FileAccess --> iOSFiles["iOS File Providers"]
```

Sources: [src/modules/window/sdl/Window.cpp:84-105](), [src/modules/event/sdl/Event.cpp:84-109](), [src/modules/event/sdl/Event.cpp:364-410](), [src/modules/window/sdl/Window.cpp:1017-1041]()

## Platform-Specific Entry Points

LÖVE has different entry points for each platform:

```mermaid
flowchart TD
    MainEntry["Platform-Specific Entry"] --> Run["love.run() in Lua"]
    
    MainEntry --> Windows["Windows Entry
    (main.cpp)"]
    MainEntry --> MacOS["macOS Entry
    (SDLMain.m)"]
    MainEntry --> Linux["Linux Entry
    (main.cpp)"]
    MainEntry --> Android["Android Entry
    (Android specific)"]
    MainEntry --> iOS["iOS Entry
    (iOS specific)"]
    
    Windows & MacOS & Linux & Android & iOS --> Boot["love.boot()"]
    Boot --> Run
```

Sources: [src/love.cpp:305-335](), [src/modules/love/boot.lua:43-435]()

## Conclusion

LÖVE's platform integration is primarily built on SDL3, which provides a consistent API across different operating systems. The modular design with abstract interfaces (like the Window and Event modules) allows for platform-specific implementations while maintaining a consistent API for Lua game code.

The platform-specific differences are handled through:
1. Conditional compilation with platform detection macros
2. Platform-specific implementations of modules
3. Dedicated platform directories in the source tree
4. Graphics backend selection based on the platform

This architecture allows LÖVE to run on multiple platforms while presenting a consistent API to game developers.

---

# Page: Window and Event System

# Window and Event System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/config.h
- src/love.cpp
- src/modules/event/sdl/Event.cpp
- src/modules/love/boot.lua
- src/modules/love/callbacks.lua
- src/modules/love/love.cpp
- src/modules/window/Window.cpp
- src/modules/window/Window.h
- src/modules/window/sdl/Window.cpp
- src/modules/window/sdl/Window.h
- src/modules/window/wrap_Window.cpp
- src/modules/window/wrap_Window.h

</details>



The Window and Event System in LÖVE is responsible for creating and managing the game window and handling input events from the user. This document explains the architecture and functionality of these core components, which serve as the primary interface between the player and your game.

For information about graphics rendering, see [Graphics System](#2).

## Overview

The Window system handles window creation, fullscreen modes, display properties, and provides methods to manipulate the window during runtime. The Event system processes inputs (keyboard, mouse, touch), window-related events (resize, focus changes), and delivers them to appropriate callback functions in your game code.

```mermaid
flowchart TD
    subgraph "User Input & Display"
        Input["User Input"]
        Display["Display Output"]
    end

    subgraph "SDL Layer"
        SDLEvents["SDL Events"]
        SDLWindow["SDL Window"]
    end

    subgraph "LÖVE Core"
        EventSystem["Event System\n(love.event)"]
        WindowSystem["Window System\n(love.window)"]
        GameLoop["Main Game Loop"]
        LuaCallbacks["Lua Callbacks"]
    end

    Input --> SDLEvents
    SDLEvents --> EventSystem
    EventSystem --> GameLoop
    GameLoop --> LuaCallbacks
    LuaCallbacks --> GameLoop
    
    WindowSystem --> SDLWindow
    SDLWindow --> Display
    WindowSystem --- GameLoop
```

Sources:
- src/modules/window/sdl/Window.cpp:77-102
- src/modules/event/sdl/Event.cpp:111-124
- src/modules/love/callbacks.lua:165-203

## Window System Architecture

The Window system is built on SDL (Simple DirectMedia Layer) and provides a cross-platform interface for window management.

```mermaid
classDiagram
    class Window {
        <<Abstract>>
        +setWindow(width, height, settings)
        +getWindow(width, height, settings)
        +setFullscreen(fullscreen, fstype)
        +onSizeChanged(width, height)
        +getDisplayCount()
        +getDisplayName(displayindex)
        +isOpen()
        +setWindowTitle(title)
        +getWindowTitle()
        +setVSync(vsync)
        +getDPIScale()
        +toPixels(wx, wy)
        +fromPixels(px, py)
    }
    
    class SDLWindow {
        -window: SDL_Window*
        -glcontext: SDL_GLContext
        -title: string
        -windowWidth: int
        -windowHeight: int
        -pixelWidth: int
        -pixelHeight: int
        -settings: WindowSettings
        -icon: ImageData*
        -open: bool
        +createWindowAndContext()
        +updateSettings()
        +handleSDLEvent()
    }
    
    class WindowSettings {
        +fullscreen: bool
        +fstype: FullscreenType
        +vsync: int
        +msaa: int
        +stencil: bool
        +depth: bool
        +resizable: bool
        +minwidth: int
        +minheight: int
        +borderless: bool
        +centered: bool
        +displayindex: int
        +usedpiscale: bool
        +refreshrate: double
        +x: int
        +y: int
    }
    
    Window <|-- SDLWindow
    SDLWindow -- WindowSettings
```

Sources:
- src/modules/window/Window.h:54-264
- src/modules/window/sdl/Window.h:39-194
- src/modules/window/Window.h:267-286

### Window Creation Process

When creating a window in LÖVE, the following process occurs:

1. Application checks for configuration in `love.conf`
2. The `Window::setWindow()` method is called with dimensions and settings
3. SDL window is created with appropriate flags
4. Graphics context (OpenGL/Vulkan/Metal) is initialized
5. Window properties are applied (fullscreen, vsync, etc.)
6. The Graphics module is notified of the window creation

```mermaid
sequenceDiagram
    participant Game as Game Code
    participant Boot as love.boot
    participant Window as Window System
    participant SDL as SDL
    participant Graphics as Graphics System
    
    Game->>Boot: Configure window in love.conf
    Boot->>Window: setWindow(width, height, settings)
    Window->>SDL: SDL_CreateWindow()
    Window->>SDL: Set window properties
    
    alt OpenGL renderer
        Window->>SDL: SDL_GL_CreateContext()
        Window->>Window: Set OpenGL attributes
    else Vulkan renderer
        Window->>SDL: Set Vulkan flags
    else Metal renderer
        Window->>SDL: SDL_Metal_CreateView()
    end
    
    Window->>Window: Update internal state
    Window->>Graphics: Notify about new window
    Graphics->>Graphics: Initialize renderer for window
```

Sources:
- src/modules/window/sdl/Window.cpp:287-452
- src/modules/love/boot.lua:382-411

### Window Settings

Window settings are configured through a structure that defines various properties:

| Setting | Type | Default | Description |
|---------|------|---------|-------------|
| fullscreen | boolean | false | Whether the window is fullscreen |
| fullscreentype | enum | "desktop" | "exclusive" or "desktop" fullscreen mode |
| vsync | integer | 1 | Vertical sync (1=on, 0=off, -1=adaptive) |
| msaa | integer | 0 | Multisample anti-aliasing samples |
| stencil | boolean | true | Whether to enable stencil buffer |
| depth | boolean/number | false | Whether to enable depth buffer |
| resizable | boolean | false | Whether window can be resized |
| minwidth | integer | 1 | Minimum window width when resizable |
| minheight | integer | 1 | Minimum window height when resizable |
| borderless | boolean | false | Whether window has no border |
| centered | boolean | true | Whether window is centered on creation |
| displayindex | integer | 1 | Which display to use (1-based in Lua) |
| usedpiscale | boolean | true | Whether to use DPI scaling |
| x, y | integer | nil | Window position |

Sources:
- src/modules/window/Window.h:267-286
- src/modules/window/wrap_Window.cpp:46-127

### DPI Scaling

The Window system handles high-DPI displays by providing methods to convert between "pixel" and "DPI-scaled" coordinates:

```mermaid
flowchart LR
    subgraph "Window Coordinates"
        WinCoords["Window Space\n(CSS pixels)"]
    end
    
    subgraph "Pixel Coordinates"
        PixelCoords["Pixel Space\n(Physical pixels)"]
    end
    
    subgraph "DPI-Scaled Coordinates"
        DPICoords["DPI-Scaled Space\n(LÖVE units)"]
    end
    
    WinCoords -- "windowToPixelCoords()" --> PixelCoords
    PixelCoords -- "pixelToWindowCoords()" --> WinCoords
    
    PixelCoords -- "fromPixels()" --> DPICoords
    DPICoords -- "toPixels()" --> PixelCoords
    
    WinCoords -- "windowToDPICoords()" --> DPICoords
    DPICoords -- "DPIToWindowCoords()" --> WinCoords
```

The DPI scale factor is determined by:
- System DPI settings
- The `usedpiscale` window setting
- High DPI support controlled by `t.highdpi` in love.conf

Sources:
- src/modules/window/sdl/Window.cpp:1334-1396
- src/modules/window/Window.h:222-243

## Event System Architecture

The Event system processes SDL events and converts them into LÖVE events that can be handled by Lua callbacks.

```mermaid
classDiagram
    class Event {
        <<Abstract>>
        +pump(waitTimeout)
        +wait()
        +clear()
        +push(message)
    }
    
    class SDLEvent {
        -insideEventPump: bool
        +pump(waitTimeout)
        +wait()
        +clear()
        -convert(SDL_Event): Message*
        -convertJoystickEvent(SDL_Event): Message*
        -convertWindowEvent(SDL_Event): Message*
    }
    
    class Message {
        +name: string
        +args: Variant[]
    }
    
    Event <|-- SDLEvent
    SDLEvent --> Message: creates
```

Sources:
- src/modules/event/sdl/Event.cpp:111-124
- src/modules/event/sdl/Event.cpp:222-582

### Event Processing Flow

Events in LÖVE follow this processing path:

1. SDL receives hardware events from the operating system
2. The `Event::pump()` method polls SDL for events
3. Each SDL event is converted to a LÖVE Message
4. Messages are queued in the event system
5. The game loop polls events from the queue 
6. Events are dispatched to the appropriate Lua callbacks

```mermaid
flowchart TD
    OS["Operating System"]
    SDL["SDL Event System"]
    Pump["Event::pump()"]
    Convert["Event::convert()"]
    Queue["Event Queue"]
    Poll["love.event.poll()"]
    Handler["love.handlers[name]"]
    Callback["User Callback\ne.g. love.keypressed"]
    
    OS -->|"Hardware Events"| SDL
    SDL -->|"SDL_Event"| Pump
    Pump -->|"SDL_Event"| Convert
    Convert -->|"Message"| Queue
    Queue -->|"name, a, b, c, ..."| Poll
    Poll -->|"name, a, b, c, ..."| Handler
    Handler -->|"args..."| Callback
```

Sources:
- src/modules/event/sdl/Event.cpp:126-183
- src/modules/love/callbacks.lua:165-184

### Event Type Conversion

The Event system converts SDL event types to LÖVE event names:

| SDL Event | LÖVE Event Name | Description |
|-----------|-----------------|-------------|
| SDL_EVENT_KEY_DOWN | keypressed | Key pressed |
| SDL_EVENT_KEY_UP | keyreleased | Key released |
| SDL_EVENT_TEXT_INPUT | textinput | Text input |
| SDL_EVENT_MOUSE_MOTION | mousemoved | Mouse moved |
| SDL_EVENT_MOUSE_BUTTON_DOWN | mousepressed | Mouse button pressed |
| SDL_EVENT_MOUSE_BUTTON_UP | mousereleased | Mouse button released |
| SDL_EVENT_MOUSE_WHEEL | wheelmoved | Mouse wheel moved |
| SDL_EVENT_FINGER_* | touch* | Touch events |
| SDL_EVENT_JOYSTICK_* | joystick* | Joystick events |
| SDL_EVENT_GAMEPAD_* | gamepad* | Gamepad events |
| SDL_EVENT_WINDOW_* | Various | Window events |
| SDL_EVENT_DROP_* | drop* | File drop events |
| SDL_EVENT_QUIT | quit | Application quit |

Sources:
- src/modules/event/sdl/Event.cpp:222-582
- src/modules/love/callbacks.lua:30-152

### Window Events

Window events are a special category handled by both the Window and Event systems:

```mermaid
sequenceDiagram
    participant OS as Operating System
    participant SDL as SDL
    participant Window as Window System
    participant Event as Event System
    participant Game as Game Loop
    
    OS->>SDL: Window event (resize, focus, etc.)
    SDL->>Window: SDL_Event via watchAppEvents
    Window->>Window: handleSDLEvent()
    Window->>Window: Update internal state
    SDL->>Event: SDL_Event
    Event->>Event: convertWindowEvent()
    Event->>Event: Create Message
    Event->>Game: Dispatch event
    Game->>Game: Call love.handlers
```

The Window system handles these events to update its internal state, while the Event system converts them to LÖVE messages for dispatching to Lua callbacks.

Sources:
- src/modules/event/sdl/Event.cpp:83-109
- src/modules/event/sdl/Event.cpp:730-807
- src/modules/window/sdl/Window.cpp:247-249

## Game Loop Integration

The Window and Event systems integrate with the game loop, which is defined in Lua:

```mermaid
flowchart TD
    Start["love.load()"] --> Timer["love.timer.step()"]
    Timer --> EventLoop["Main Loop"]
    
    EventLoop --> Pump["love.event.pump()"]
    Pump --> Poll["love.event.poll()"]
    Poll --> Quit{Event == quit?}
    
    Quit -->|"Yes"| QuitHandler["love.quit()"]
    QuitHandler -->|"Returns true"| EventLoop
    QuitHandler -->|"Returns false\nor nil"| Exit["Return/Exit"]
    
    Quit -->|"No"| Handler["love.handlers[name]"]
    Handler --> Step["love.timer.step()"]
    Step --> Update["love.update(dt)"]
    Update --> Draw["love.draw()"]
    Draw --> Sleep["love.timer.sleep()"]
    Sleep --> EventLoop
```

Key points about the game loop:
1. The Event system's `pump()` and `poll()` methods process events
2. Window events affect the Window system's state
3. Input events are dispatched to registered callbacks
4. The game loop continues until a quit event is received and not handled

Sources:
- src/modules/love/callbacks.lua:165-203
- src/modules/love/boot.lua:443-468

## Lua API Usage

Game developers interact with the Window and Event systems primarily through Lua APIs:

### Window Configuration

The window can be configured in `love.conf`:

```lua
function love.conf(t)
    t.window.width = 800
    t.window.height = 600
    t.window.title = "My Game"
    t.window.fullscreen = false
    t.window.resizable = true
    t.window.minwidth = 400
    t.window.minheight = 300
    t.window.vsync = 1
    t.window.msaa = 4
    t.window.displayindex = 1
    t.window.highdpi = true -- This controls setHighDPIAllowed
end
```

Sources:
- src/modules/love/boot.lua:162-224
- src/modules/love/boot.lua:382-412

### Window Manipulation

The window can be manipulated at runtime:

```lua
-- Set window mode with options
love.window.setMode(800, 600, {
    fullscreen = false,
    vsync = true,
    resizable = true
})

-- Toggle fullscreen
love.window.setFullscreen(true, "desktop")

-- Set window title
love.window.setTitle("New Title")

-- Get window dimensions
width, height = love.window.getMode()

-- Set window position
love.window.setPosition(100, 100, 1) -- x, y, display index
```

Sources:
- src/modules/window/wrap_Window.cpp:130-151
- src/modules/window/wrap_Window.cpp:308-327
- src/modules/window/wrap_Window.cpp:459-464

### Event Callbacks

Events are handled by defining callback functions:

```lua
function love.keypressed(key, scancode, isrepeat)
    if key == "escape" then
        love.event.quit()
    end
end

function love.mousepressed(x, y, button, istouch, presses)
    -- Handle mouse click
end

function love.resize(width, height)
    -- Handle window resize
end

function love.focus(focused)
    -- Handle window focus change
end

function love.visible(visible)
    -- Handle window visibility change
end
```

These callbacks are automatically called by the event system when the corresponding events occur.

Sources:
- src/modules/love/callbacks.lua:30-152

## Summary

The Window and Event System in LÖVE provides a robust foundation for game development by:

1. Managing the game window through SDL
2. Supporting various window modes and settings
3. Handling DPI scaling for high-resolution displays
4. Processing input from various sources (keyboard, mouse, touch, etc.)
5. Converting SDL events to LÖVE events
6. Dispatching events to appropriate Lua callbacks
7. Integrating with the game loop

This architecture allows game developers to focus on their game logic rather than platform-specific window and event handling.

---

# Page: Build System

# Build System

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- extra/windows/love.rc
- platform/unix/love.6
- platform/xcode/ios/love-ios.plist
- platform/xcode/liblove.xcodeproj/project.pbxproj
- platform/xcode/love.xcodeproj/project.pbxproj
- platform/xcode/macosx/liblove-macosx.plist
- platform/xcode/macosx/love-macosx.plist
- readme-iOS.rtf
- readme.md
- src/common/version.h

</details>



The LÖVE build system is responsible for compiling the LÖVE game framework for multiple platforms: Windows, macOS, Linux, iOS, and Android. This document explains the architecture of the build system, module structure, platform-specific build procedures, and configuration options.

For information about cross-platform building specifics, see [Cross-Platform Building](#7.1).

## Build System Architecture

LÖVE uses different build systems depending on the target platform:

```mermaid
graph TD
    subgraph "Build Configuration"
        CMake["CMakeLists.txt (Linux/Unix)"]
        XcodeProj["platform/xcode/*.xcodeproj (macOS/iOS)"]
        Megasource["megasource repository (Windows)"]
        AndroidRepo["love-android repository (Android)"]
    end
    
    subgraph "Platform Targets"
        Windows["Windows (love.exe + DLLs)"]
        Linux["Linux/Unix (love executable)"]
        macOS["macOS (love.app)"]
        iOS["iOS (love.app)"]
        Android["Android (APK)"]
    end
    
    CMake --> Linux
    XcodeProj --> macOS
    XcodeProj --> iOS
    Megasource --> Windows
    AndroidRepo --> Android
    
    subgraph "Module Organization"
        CommonCode["Common Code"]
        PlatformCode["Platform-specific Implementations"]
        ModuleInterfaces["Module Interface Libraries"]
    end
    
    CommonCode --> ModuleInterfaces
    PlatformCode --> ModuleInterfaces
    ModuleInterfaces --> Windows
    ModuleInterfaces --> Linux
    ModuleInterfaces --> macOS
    ModuleInterfaces --> iOS
    ModuleInterfaces --> Android
```

Sources: [CMakeLists.txt:21-44](), [readme.md:50-83]()

## Version Information

The build system extracts version information from the source code to ensure consistency across all platforms. This is handled by CMake for Linux/Unix builds and by the project configuration for other platforms.

```mermaid
flowchart TD
    VersionHeader["src/common/version.h"]
    
    subgraph "CMake Build Process"
        CMakeExtract["Extract version from header
        VERSION_MAJOR = 12
        VERSION_MINOR = 0
        VERSION_REV = 0"]
        
        VersionVariables["Set CMake variables
        LOVE_VERSION_STR = 12.0"]
    end
    
    subgraph "Other Platform Builds"
        WindowsRC["Windows Resource File
        (extra/windows/love.rc)"]
        
        MacPlist["macOS Info.plist
        (platform/xcode/macosx/love-macosx.plist)"]
        
        iOSPlist["iOS Info.plist
        (platform/xcode/ios/love-ios.plist)"]
    end
    
    VersionHeader --> CMakeExtract
    CMakeExtract --> VersionVariables
    VersionHeader --> WindowsRC
    VersionHeader --> MacPlist
    VersionHeader --> iOSPlist
```

Sources: [CMakeLists.txt:48-62](), [src/common/version.h:27-34](), [extra/windows/love.rc:37-43](), [platform/xcode/macosx/love-macosx.plist:64-65](), [platform/xcode/ios/love-ios.plist:38-39]()

## Module Structure

LÖVE is organized into multiple modules, each built as a separate library. The module structure in the CMake build system looks like this:

```mermaid
flowchart TD
    subgraph "Module Example: Graphics"
        Root["love_graphics_root
        (Common Interface)"]
        
        subgraph "Backend Implementations"
            OpenGL["love_graphics_opengl"]
            Vulkan["love_graphics_vulkan"]
            Metal["love_graphics_metal"]
        end
        
        Interface["love_graphics
        (Interface Library)"]
        
        Root --> Interface
        OpenGL --> Interface
        Vulkan --> Interface
        Metal --> Interface
    end
    
    subgraph "Final Executable"
        LoveExe["love executable"]
    end
    
    Interface --> LoveExe
    OtherModules["Other LÖVE Modules"] --> LoveExe
```

Each module generally follows this pattern:
1. A root component with common code and interfaces
2. One or more backend implementations for different platforms
3. An interface library that combines them

For example, in CMakeLists.txt, the graphics module is defined with:

```
add_library(love_graphics_root STATIC
    src/modules/graphics/*.cpp
    src/modules/graphics/*.h
)

add_library(love_graphics_opengl STATIC
    src/modules/graphics/opengl/*.cpp
    src/modules/graphics/opengl/*.h
)

add_library(love_graphics INTERFACE)
target_link_libraries(love_graphics INTERFACE
    love_graphics_root
    love_graphics_opengl
)
```

The main modules defined in the build system are:

| Module | Description | Backend Implementations |
|--------|-------------|------------------------|
| love_common | Core utilities and base classes | - |
| love_audio | Audio playback system | null, openal |
| love_data | Data handling and compression | - |
| love_event | Event handling | sdl |
| love_filesystem | File I/O | physfs |
| love_font | Font rendering | freetype |
| love_graphics | Graphics rendering | opengl, vulkan, metal |
| love_image | Image loading | magpie |
| love_joystick | Joystick input | sdl |
| love_keyboard | Keyboard input | sdl |
| love_math | Math utilities | - |
| love_mouse | Mouse input | sdl |
| love_physics | Physics simulation | box2d |
| love_sensor | Device sensors | sdl |
| love_sound | Sound loading | lullaby |
| love_system | System information | sdl |
| love_thread | Threading | sdl |
| love_timer | Timing | - |
| love_touch | Touch input | sdl |
| love_video | Video playback | theora |
| love_window | Window management | sdl |

Sources: [CMakeLists.txt:243-1227]()

## Platform-specific Build Procedures

### Windows (Megasource)

Windows builds use the Megasource repository, which bundles LÖVE with all its dependencies:

1. Clone the Megasource repository: https://github.com/love2d/megasource
2. Follow the instructions in the repository to build the dependencies
3. Build LÖVE using Visual Studio

The CMakeLists.txt has special handling for Megasource builds, with a `MEGA` conditional section that handles dependencies differently.

Sources: [CMakeLists.txt:115-166](), [readme.md:53-55]()

### Linux/Unix (CMake)

Linux builds use CMake with an out-of-tree build:

1. Install the required dependencies using your package manager
2. Run:
   ```bash
   cmake -B build -S. --install-prefix $PWD/prefix
   cmake --build build --target install -j$(nproc)
   ```
3. The built files will be in the `prefix/` directory

The CMake build system finds system-installed dependencies and builds each module as a separate library.

Sources: [CMakeLists.txt:174-223](), [readme.md:56-63]()

### macOS (Xcode)

macOS builds use Xcode:

1. Download the dependencies repository
2. Place the Frameworks and shared folders in the correct locations
3. Open the Xcode project at `platform/xcode/love.xcodeproj`
4. Select the "love-macosx" target and build

The Xcode project references the required frameworks and builds both the LÖVE framework and the application bundle.

Sources: [platform/xcode/love.xcodeproj](), [readme.md:65-69]()

### iOS (Xcode)

iOS builds also use Xcode:

1. Download the dependencies repository
2. Place the libraries and shared folders in the correct locations
3. Open the Xcode project at `platform/xcode/love.xcodeproj`
4. Select the "love-ios" target and build
5. Deploy to a simulator or device

The iOS build includes special handling for touch input, app lifecycle, and game distribution.

Sources: [platform/xcode/love.xcodeproj](), [readme.md:70-78](), [readme-iOS.rtf]()

### Android

Android builds use a separate repository:

1. Visit https://github.com/love2d/love-android for build instructions

Sources: [readme.md:82-83]()

## Build Configuration Options

The build system supports several configuration options:

| Option | Description | Default Value | Defined In |
|--------|-------------|---------------|------------|
| `LOVE_JIT` | Use LuaJIT instead of standard Lua | True (False on Apple platforms) | CMakeLists.txt:91 |
| `LOVE_EXE_NAME` | The name of the executable | love | CMakeLists.txt:66 |
| `LOVE_LIB_NAME` | The name of the library | liblove (or love-X.Y on Linux) | CMakeLists.txt:73 |

These options can be set when configuring the build. For example, with CMake:

```bash
cmake -B build -S. -DLOVE_JIT=OFF -DLOVE_EXE_NAME=mylove
```

Sources: [CMakeLists.txt:66-100]()

## Dependencies

LÖVE depends on several third-party libraries:

```mermaid
graph TD
    LOVE["LÖVE Framework"]
    
    LOVE --> SDL["SDL3
    (Window/Input)"]
    LOVE --> Lua["Lua/LuaJIT
    (Scripting)"]
    LOVE --> Graphics["Graphics API"]
    LOVE --> OpenAL["OpenAL
    (Audio)"]
    LOVE --> FreeType["FreeType
    (Font Rendering)"]
    LOVE --> Harfbuzz["Harfbuzz
    (Text Shaping)"]
    LOVE --> Audio["Audio Libraries"]
    LOVE --> PhysFS["PhysFS
    (File System)"]
    LOVE --> Box2D["Box2D
    (Physics)"]
    LOVE --> Zlib["Zlib
    (Compression)"]
    
    Graphics --> OpenGL["OpenGL 3.3+"]
    Graphics --> GLES["OpenGL ES 3.0+"]
    Graphics --> Vulkan["Vulkan"]
    Graphics --> Metal["Metal (Apple)"]
    
    Audio --> ModPlug["ModPlug"]
    Audio --> Vorbis["Vorbisfile"]
    Audio --> Ogg["Ogg"]
    Audio --> Theora["Theora"]
```

The dependencies are handled differently based on the platform:
- On Windows (Megasource), they are built as part of the Megasource repository
- On Linux/Unix, they are found using CMake's `find_package` system
- On macOS and iOS, they are provided by the love-apple-dependencies repository

Sources: [CMakeLists.txt:104-223](), [readme.md:85-97]()

## Troubleshooting

### Common Issues

- **In-tree build error**: The CMake build system requires an out-of-tree build. Use `-B build` to create a separate build directory.
- **Missing dependencies**: Make sure all required dependencies are installed.
- **LuaJIT issues on Apple platforms**: LuaJIT is not fully supported on Apple platforms. Use `-DLOVE_JIT=OFF`.

Sources: [CMakeLists.txt:21-23](), [CMakeLists.txt:85-100]()

### Platform-specific Issues

#### Windows
- Make sure to use Megasource with Visual Studio, not MinGW.
- Check that all DLLs are properly copied to the output directory.

Sources: [CMakeLists.txt:40-44](), [readme.md:53-55]()

#### macOS/iOS
- Ensure the dependencies are correctly installed in the Xcode project folders.
- For iOS, use the appropriate build scheme for simulator or device.

Sources: [readme.md:65-78](), [readme-iOS.rtf]()

#### Linux
- Check that all development libraries are installed.
- Use the correct CMake command with out-of-tree build.

Sources: [CMakeLists.txt:174-223](), [readme.md:56-63]()

## Continuous Integration

LÖVE uses GitHub Actions for continuous integration, which builds the framework on multiple platforms and runs the test suite.

Sources: [readme.md:25-32]()

## Related Resources

- For testing LÖVE, see the [Testing and CI](#9) page.
- For platform-specific integration details, see [Platform Integration](#6).
- For cross-platform building details, see [Cross-Platform Building](#7.1).

---

# Page: Cross-Platform Building

# Cross-Platform Building

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- extra/windows/love.rc
- platform/unix/love.6
- platform/xcode/ios/love-ios.plist
- platform/xcode/liblove.xcodeproj/project.pbxproj
- platform/xcode/love.xcodeproj/project.pbxproj
- platform/xcode/macosx/liblove-macosx.plist
- platform/xcode/macosx/love-macosx.plist
- readme-iOS.rtf
- readme.md
- src/common/version.h

</details>



This page documents how to build LÖVE from source code for different platforms. LÖVE supports Windows, macOS, Linux, Android, and iOS, each with its own build process and requirements. Building from source allows developers to customize the engine, contribute to development, or create distributions for specific platforms.

For information about using the built engine to create games, see other sections of the wiki.

## Build System Architecture Overview

LÖVE uses different build systems optimized for each supported platform:

```mermaid
flowchart TD
    subgraph "Source Code"
        src["LÖVE Source Repository"]
    end
    
    subgraph "Build Systems"
        cmake["CMakeLists.txt (Linux/General)"]
        megasource["Megasource + Visual Studio (Windows)"]
        xcode["Xcode Projects (macOS/iOS)"]
        android["Gradle (Android)"]
    end
    
    subgraph "Dependencies"
        sdl["SDL3"]
        graphics["OpenGL/Vulkan/Metal"]
        openal["OpenAL"]
        lua["Lua/LuaJIT"]
        physfs["PhysFS"]
        other["Other Libraries"]
    end
    
    subgraph "Output Binaries"
        win["Windows (.exe/.dll)"]
        linux["Linux (binary/shared lib)"]
        mac["macOS (.app)"]
        ios["iOS (.app)"]
        apk["Android (.apk)"]
    end
    
    src --> cmake
    src --> megasource
    src --> xcode
    src --> android
    
    cmake --> linux
    megasource --> win
    xcode --> mac & ios
    android --> apk
    
    sdl & graphics & openal & lua & physfs & other --> win & linux & mac & ios & apk
```

Sources: [CMakeLists.txt:1-44](), [readme.md:50-84]()

## Building for Different Platforms

### Windows

For Windows, LÖVE uses the Megasource repository which bundles all dependencies:

1. Follow the instructions at the [megasource](https://github.com/love2d/megasource) repository
2. This approach simplifies dependency management by including all required libraries
3. The build produces both the executable (`love.exe`) and the library (`love.dll`)

**Note**: MinGW is not officially supported. The recommended approach is using Visual Studio with Megasource.

Sources: [CMakeLists.txt:40-43](), [readme.md:52-54]()

### Linux/Unix

Linux builds use CMake. Since in-tree builds are not allowed, you must create a separate build directory:

```bash
# Create and configure build directory
$ cmake -B build -S. --install-prefix $PWD/prefix 
# Build with all CPU cores and install to prefix/
$ cmake --build build --target install -j$(nproc)
```

For CMake 3.15 and earlier, use `-DCMAKE_INSTALL_PREFIX=` instead of `--install-prefix`.

Sources: [CMakeLists.txt:21-24](), [readme.md:56-63]()

### macOS

Building for macOS requires Xcode and dependency frameworks:

1. Download or clone the [love-apple-dependencies](https://github.com/love2d/love-apple-dependencies) repository
2. Copy, move, or symlink the `macOS/Frameworks` subfolder into LÖVE's `platform/xcode/macosx` folder
3. Copy, move, or symlink the `shared` subfolder into LÖVE's `platform/xcode` folder
4. Open the Xcode project at `platform/xcode/love.xcodeproj`
5. Select the `love-macosx` target and build

**Note**: CMake is not officially supported for Apple platforms. Use the Xcode project instead.

Sources: [CMakeLists.txt:35-38](), [readme.md:65-69]()

### iOS

Building for iOS requires macOS and Xcode:

1. Download the `love-apple-dependencies` zip file from the releases page or clone the [dependencies repository](https://github.com/love2d/love-apple-dependencies)
2. Copy, move, or symlink the `iOS/libraries` subfolder into LÖVE's `platform/xcode/ios` folder
3. Copy, move, or symlink the `shared` subfolder into LÖVE's `platform/xcode` folder
4. Open the Xcode project at `platform/xcode/love.xcodeproj`
5. Select the `love-ios` target and build

For more details on running and distributing games on iOS, see `readme-iOS.rtf`.

Sources: [readme.md:70-80](), [readme-iOS.rtf:16-47]()

### Android

For Android builds, visit the [love-android](https://github.com/love2d/love-android) repository for detailed build instructions.

Sources: [readme.md:82-83]()

## Module Architecture

LÖVE's source code is organized into modules, each following a standard pattern that enables cross-platform functionality:

```mermaid
flowchart TD
    subgraph "Module Organization"
        Interface["Interface Library (love_module)"]
        Root["Root Implementation (love_module_root)"]
        PlatformImpl["Platform-Specific Implementations"]
        
        PlatformImpl --> OpenGL["OpenGL Implementation"]
        PlatformImpl --> Metal["Metal Implementation (Apple)"]
        PlatformImpl --> Vulkan["Vulkan Implementation"]
        PlatformImpl --> SDL["SDL Implementation"]
    end
    
    Interface --> Root
    Interface --> PlatformImpl
```

For example, the graphics module in CMakeLists.txt is structured as:
- `love_graphics` (interface library)
- `love_graphics_root` (common implementation)
- `love_graphics_opengl` (OpenGL implementation) 
- `love_graphics_metal` (Metal implementation on Apple platforms)
- `love_graphics_vulkan` (Vulkan implementation on non-Apple platforms)

This modular architecture allows LÖVE to maintain a consistent API while using platform-specific graphics technologies.

Sources: [CMakeLists.txt:550-709]()

## Dependencies Management

LÖVE depends on several third-party libraries, with different management approaches per platform:

| Library | Purpose | Management Approach |
|---------|---------|---------------------|
| SDL3 | Window management, input | Package manager on Linux, Megasource on Windows, Frameworks on Apple |
| OpenGL/Vulkan/Metal | Graphics rendering | System libraries on all platforms |
| OpenAL | Audio playback | Package manager on Linux, Megasource on Windows, Frameworks on Apple |
| Lua/LuaJIT | Scripting language | Package manager on Linux, Megasource on Windows, Frameworks on Apple |
| FreeType | Font rendering | Package manager on Linux, Megasource on Windows, Frameworks on Apple |
| Harfbuzz | Text shaping | Package manager on Linux, Megasource on Windows, Frameworks on Apple |
| ModPlug | Module audio support | Package manager on Linux, Megasource on Windows, Frameworks on Apple |
| Vorbisfile | Ogg Vorbis support | Package manager on Linux, Megasource on Windows, Frameworks on Apple |
| Theora | Video playback | Package manager on Linux, Megasource on Windows, Frameworks on Apple |

In the CMake build system, dependencies are handled through interface imported libraries:

```cmake
add_library(lovedep::SDL INTERFACE IMPORTED)
add_library(lovedep::Freetype INTERFACE IMPORTED)
add_library(lovedep::Harfbuzz INTERFACE IMPORTED)
# ... more dependencies ...
```

These are then linked to either Megasource-provided libraries or system-installed libraries.

Sources: [CMakeLists.txt:104-223](), [readme.md:85-97]()

## Version Information and Configuration Options

LÖVE's version information is extracted from `src/common/version.h` during the build process:

```cmake
# Extract version.h contents.
file(READ ${CMAKE_CURRENT_SOURCE_DIR}/src/common/version.h LOVE_VERSION_FILE_CONTENTS)

# Extract version components
match_version("MAJOR" LOVE_VERSION_MAJOR)
match_version("MINOR" LOVE_VERSION_MINOR)
match_version("REV" LOVE_VERSION_REV)

set(LOVE_VERSION_STR "${LOVE_VERSION_MAJOR}.${LOVE_VERSION_MINOR}")
```

The current version is 12.0.0 as defined in `src/common/version.h`.

The CMake build system offers several configuration options:

| Option | Description | Default |
|--------|-------------|---------|
| LOVE_JIT | Use LuaJIT instead of standard Lua | True (except on macOS) |
| LOVE_EXE_NAME | The name of the executable | "love" |
| LOVE_LIB_NAME | The name of the library | "liblove" or "love-[version]" on Linux |

Example:
```bash
$ cmake -B build -S. -DLOVE_JIT=OFF -DLOVE_EXE_NAME=mygame
```

Sources: [CMakeLists.txt:48-63](), [CMakeLists.txt:85-101](), [src/common/version.h:28-34]()

## Platform-Specific Considerations

### Windows
- Uses Megasource for dependencies management
- Visual Studio is the supported build environment
- Supports both 32-bit and 64-bit builds
- Produces both executable (.exe) and library (.dll) files

### Linux/Unix
- Dependencies are installed through system package managers
- No in-tree builds allowed (separate build directory required)
- Configuration through CMake options
- Uses dynamic linking by default

### macOS
- Xcode project is the supported build method (not CMake)
- Dependencies provided as macOS frameworks
- Supports both Intel and Apple Silicon architectures
- Metal graphics backend on newer macOS versions

### iOS
- Requires macOS and Xcode for building
- Supports both device and simulator targets
- Metal is the only supported graphics backend
- Special considerations for App Store distribution

### Android
- Built using separate repository and toolchain
- Supports multiple ABIs (arm, arm64, x86, x86_64)
- Uses Gradle build system

Sources: [readme.md:85-97](), [CMakeLists.txt:35-38](), [platform/xcode/love.xcodeproj/project.pbxproj:1-305]()

## Build Output and Binary Distribution

When building LÖVE, the output varies by platform:

```mermaid
flowchart LR
    subgraph "Build Output by Platform"
        Win["Windows"] --> WinExe["love.exe (executable)\nlove.dll (library)"]
        Linux["Linux"] --> LinuxBin["love (executable)\nliblovXX.so (library)"]
        macOS["macOS"] --> macApp["love.app (application bundle)"]
        iOS["iOS"] --> iOSApp["love.app (iOS application)"]
        Android["Android"] --> APK["love.apk (Android package)"]
    end
```

For distribution, each platform has specific requirements:
- Windows: Include the appropriate DLLs with the executable
- Linux: Package according to distribution guidelines (deb, rpm, etc.)
- macOS: Create a properly signed .app bundle
- iOS: Sign and provision for App Store or ad-hoc distribution
- Android: Sign the APK for Google Play or direct distribution

Sources: [CMakeLists.txt:64-73](), [platform/xcode/macosx/love-macosx.plist:1-108](), [platform/xcode/ios/love-ios.plist:1-100]()

## Conclusion

Building LÖVE from source provides flexibility for customization and platform-specific optimization. The process varies by platform but follows the same general approach of compiling the source code with the necessary dependencies.

For platform-specific issues, consult the relevant documentation for your build system (CMake, Visual Studio, Xcode, or Gradle). If you encounter problems with LÖVE specifically, the community forums and issue tracker can provide assistance.

Sources: [readme.md:8-10]()

---

# Page: Lua Integration

# Lua Integration

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/runtime.cpp
- src/common/runtime.h
- src/common/types.cpp
- src/common/types.h
- src/scripts/auto.lua

</details>



This page explains how LÖVE integrates Lua with C++ code, allowing game developers to interact with the engine's core functionality through Lua scripts. It covers the mechanisms for exposing C++ objects to Lua, type checking, memory management, and module registration.

## Overview

LÖVE uses a robust system to expose its C++ functionality to Lua. This integration allows developers to use simple Lua code to interact with complex subsystems like graphics, audio, and physics.

```mermaid
flowchart TD
    subgraph "Game Code"
        LuaGame["Lua Game Code"]
    end
    
    subgraph "LÖVE Integration Layer"
        TypeSystem["Type System"]
        Registry["Registry Tables"]
        Proxying["Object Proxying"]
        MemoryMgmt["Memory Management"]
    end
    
    subgraph "C++ Code"
        Modules["C++ Modules"]
        Objects["C++ Objects"]
    end
    
    LuaGame -->|"Uses"| Modules
    Modules -->|"Exposed via"| TypeSystem
    Objects -->|"Wrapped by"| Proxying
    Proxying -->|"Uses"| Registry
    Proxying -->|"Manages lifecycle"| MemoryMgmt
    TypeSystem -->|"Enforces type safety"| Proxying
```

Sources: [src/common/runtime.h:45-677](), [src/common/types.h:22-69]()

## Type System

LÖVE uses a custom type system to represent and check C++ types in Lua. This system allows for type inheritance and type checking when passing objects between Lua and C++.

### Type Class

The `Type` class handles type identification, inheritance, and type checking. Each C++ class exposed to Lua has an associated `Type` object.

```mermaid
classDiagram
    class Type {
        -name: const char*
        -parent: Type*
        -id: uint32
        -inited: bool
        -bits: bitset<MAX_TYPES>
        +init()
        +getId(): uint32
        +getName(): const char*
        +isa(Type): bool
        +isa(uint32): bool
    }
    
    class Object {
        +retain()
        +release()
    }
    
    Object --> Type : has type
```

Sources: [src/common/types.h:32-69](), [src/common/types.cpp:31-78]()

Key features of the type system:
- Each type has a unique ID and name
- Types can inherit from other types
- The `isa()` method checks if a type is a subtype of another
- Type information is used for runtime type checking

## Object Proxying

C++ objects are exposed to Lua via a proxying mechanism that wraps them in Lua userdata.

### Proxy Structure

The `Proxy` structure connects Lua userdata to C++ objects:

```
struct Proxy {
    Object* object;
    Type* type;
};
```

When a C++ object is pushed to Lua, a `Proxy` userdata is created containing a pointer to the object and its type information.

```mermaid
flowchart LR
    subgraph "Lua"
        LuaUserdata["Userdata (Proxy)"]
    end
    
    subgraph "C++"
        CppObject["C++ Object"]
        TypeInfo["Type Information"]
    end
    
    LuaUserdata -->|"object pointer"| CppObject
    LuaUserdata -->|"type information"| TypeInfo
```

Sources: [src/common/runtime.h:53-62](), [src/common/runtime.cpp:46-197]()

## Memory Management

LÖVE uses reference counting to manage the lifecycle of C++ objects exposed to Lua.

### Object Lifecycle

1. When an object is pushed to Lua, its reference count is incremented
2. When the Lua userdata is garbage collected, the reference count is decremented
3. When the reference count reaches zero, the object is deleted

```mermaid
sequenceDiagram
    participant L as Lua
    participant P as Proxy
    participant O as C++ Object
    
    L->>P: Create userdata
    P->>O: retain()
    Note over P,O: Reference count increased
    
    L->>P: GC collects userdata
    P->>O: release()
    Note over P,O: Reference count decreased
    
    O->>O: Check if count = 0
    Note over O: If zero, object is deleted
```

Sources: [src/common/runtime.cpp:46-55](), [src/common/runtime.cpp:170-197]()

### Registry for Objects

To ensure consistent access to objects, LÖVE maintains a registry of all exposed objects:

```mermaid
flowchart TD
    subgraph "Lua Registry"
        Registry["_loveobjects table"]
    end
    
    subgraph "Object Instances"
        Obj1["Object 1"]
        Obj2["Object 2"]
        Obj3["Object 3"]
    end
    
    Registry -->|"key1"| Obj1
    Registry -->|"key2"| Obj2
    Registry -->|"key3"| Obj3
```

This registry ensures:
- Each C++ object has at most one corresponding Lua userdata
- Objects can be used as keys in Lua tables
- Consistent identity for objects across Lua/C++ boundaries

Sources: [src/common/runtime.cpp:624-692](), [src/common/runtime.h:457-476]()

## Module Registration and Function Exposure

LÖVE exposes its C++ modules to Lua through a structured registration process.

### Module Registration

Modules are registered using the `luax_register_module` function, which:
1. Creates a Lua table for the module
2. Registers all module functions
3. Registers all module types
4. Adds the module to the global `love` table

```mermaid
flowchart TD
    subgraph "C++ Module"
        ModuleObj["Module Object"]
        ModuleFuncs["Module Functions"]
        ModuleTypes["Module Types"]
    end
    
    subgraph "Lua Environment"
        LoveTable["love table"]
        ModuleTable["Module Table"]
        Registry["modules registry"]
    end
    
    ModuleObj -->|"register"| Registry
    ModuleFuncs -->|"expose"| ModuleTable
    ModuleTypes -->|"register"| ModuleTable
    ModuleTable -->|"add to"| LoveTable
```

Sources: [src/common/runtime.cpp:434-477](), [src/common/runtime.h:293-294]()

### Type Registration

Types are registered using `luax_register_type`, which sets up the metatable for the type with:
- Garbage collection (`__gc`)
- Type checking (`type` and `typeOf` methods)
- Object identity comparison (`__eq`)
- String representation (`__tostring`)
- Object release method (`release`)

Sources: [src/common/runtime.cpp:489-562](), [src/common/runtime.h:309-310]()

## Object Handling Functions

LÖVE provides numerous utility functions for handling objects between Lua and C++:

| Function | Purpose |
|----------|---------|
| `luax_pushtype` | Pushes a C++ object to Lua, creating or reusing the userdata |
| `luax_checktype` | Retrieves and type-checks a C++ object from Lua |
| `luax_istype` | Checks if a Lua value is a C++ object of a specific type |
| `luax_totype` | Converts a Lua value to a C++ object if possible |
| `luax_getmodule` | Gets a module object from the registry |

Sources: [src/common/runtime.h:342-676](), [src/common/runtime.cpp:624-705]()

## Lua Compiled Scripts

LÖVE can compile Lua scripts to C++ headers using an automated process. This allows core Lua scripts to be embedded in the executable.

```mermaid
flowchart LR
    LuaScript["Lua Script (.lua)"]
    BuildScript["auto.lua"]
    CppHeader["C++ Header (.lua.h)"]
    Executable["LÖVE Executable"]
    
    LuaScript -->|"processed by"| BuildScript
    BuildScript -->|"generates"| CppHeader
    CppHeader -->|"compiled into"| Executable
```

The build system uses `auto.lua` to convert Lua scripts into C++ headers containing byte arrays representing the script content.

Sources: [src/scripts/auto.lua:1-127]()

## Variant System for Lua-C++ Data Exchange

LÖVE includes a `Variant` class that can represent values from both Lua and C++, facilitating data exchange between the two languages.

```mermaid
flowchart TD
    subgraph "Lua Values"
        LuaBool["boolean"]
        LuaNum["number"]
        LuaStr["string"]
        LuaTable["table"]
        LuaUserdata["userdata"]
    end
    
    subgraph "Variant"
        VData["Variant Data Storage"]
    end
    
    subgraph "C++ Values"
        CppBool["bool"]
        CppNum["double"]
        CppStr["std::string"]
        CppObj["Object*"]
    end
    
    LuaBool & LuaNum & LuaStr & LuaTable & LuaUserdata -->|"convert to"| VData
    VData -->|"convert to"| CppBool & CppNum & CppStr & CppObj
```

The `luax_checkvariant` and `luax_pushvariant` functions convert between Lua values and `Variant` objects.

Sources: [src/common/runtime.cpp:722-859](), [src/common/runtime.h:372-378]()

## Error Handling

LÖVE provides functions for consistent error handling between Lua and C++:

- `luax_traceback` for generating stack traces
- `luax_typerror` for type errors
- `luax_enumerror` for enumeration errors
- `luax_catchexcept` for catching C++ exceptions and converting them to Lua errors

Sources: [src/common/runtime.cpp:212-241](), [src/common/runtime.h:686-728]()

## Platform Compatibility

LÖVE ensures compatibility with different versions of Lua (5.1, 5.2, 5.3, and 5.4) and platforms through:

- Compatibility macros
- Pointer size detection for 32-bit and 64-bit systems
- Special handling for LuaJIT limitations on 64-bit pointers

Sources: [src/common/runtime.cpp:92-169](), [src/common/runtime.h:1193-1192]()

---

# Page: Type System and Object Management

# Type System and Object Management

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- src/common/runtime.cpp
- src/common/runtime.h
- src/common/types.cpp
- src/common/types.h

</details>



## Purpose and Scope

The Type System and Object Management components of LÖVE provide the foundation for exposing C++ classes to Lua and managing their lifecycle. This system handles type checking, inheritance relationships, and memory management for all C++ objects that are exposed to the Lua environment. It ensures type safety and proper garbage collection while maintaining a clean API for Lua game developers.

This page explains how the LÖVE engine implements its type system, how C++ objects are represented in Lua, and how object lifecycles are managed across the language boundary. For information about Lua integration in general, see [Lua Integration](#8).

Sources: [src/common/types.h:1-74](), [src/common/runtime.h:1-739]()

## Type System Architecture

```mermaid
classDiagram
    class Type {
        -const char* name
        -Type* parent
        -uint32 id
        -bool inited
        -std::bitset<MAX_TYPES> bits
        +Type(name, parent)
        +void init()
        +uint32 getId()
        +const char* getName()
        +bool isa(uint32)
        +bool isa(Type&)
        +static Type* byName(const char*)
    }

    class Object {
        +retain()
        +release()
        +int getReferenceCount()
    }

    class Proxy {
        +Object* object
        +Type* type
    }

    Object <|-- "LÖVE Module Classes"
    Proxy -- Object : references
    Proxy -- Type : has type
```

The Type System in LÖVE provides a hierarchical class identification system with inheritance support. Each C++ class that's exposed to Lua has a corresponding `Type` object that identifies it and defines its inheritance relationships.

### Type Class

The `Type` class defines the type information for C++ classes. It implements:

- A unique name identifier
- Parent-child inheritance relationships
- A bitset-based implementation of the "is-a" relationship
- Runtime type checking capabilities

Key methods:
- `isa()`: Checks if a type is the same as or inherits from another type
- `init()`: Initializes the type, setting up its inheritance relationships
- `byName()`: Looks up a Type by its string name

Types are registered in a global unordered map for name-based lookups.

Sources: [src/common/types.h:32-69](), [src/common/types.cpp:27-80]()

### Type Hierarchies

```mermaid
graph TD
    Object["Object"]
    
    Object --> Image["Image"]
    Object --> Graphics["Graphics"]
    Object --> Audio["Audio"]
    Object --> Physics["Physics"]
    
    Image --> Canvas["Canvas"]
    Image --> Texture["Texture"]
    
    Physics --> World["World"]
    World --> Body["Body"]
    Body --> Joint["Joint"]
    
    Joint --> RevoluteJoint["RevoluteJoint"]
    Joint --> PrismaticJoint["PrismaticJoint"]
```

When a new Type is initialized, it sets a bit in its bitset corresponding to its own ID and also copies the bitset from its parent. This creates an efficient representation of the inheritance hierarchy where checking if a type inherits from another is just a simple bitset check.

The `isa()` method checks if a type inherits from another by testing if the bit corresponding to the other type's ID is set in this type's bitset.

Sources: [src/common/types.cpp:39-58](), [src/common/types.h:46-61]()

## Object Management

### Proxy System

```mermaid
flowchart LR
    subgraph "Lua Side"
        LuaUserdata["Lua Userdata\n(Proxy)"]
        Metatable["Metatable"]
    end
    
    subgraph "C++ Side"
        CPPObject["C++ Object"]
        TypeInfo["Type Information"]
    end
    
    LuaUserdata -- "object pointer" --> CPPObject
    LuaUserdata -- "type pointer" --> TypeInfo
    Metatable -- "__index\n__gc\n__eq\n__tostring\ntypeOf" --> LuaUserdata
```

The bridge between Lua and C++ objects is implemented through a `Proxy` structure. When a C++ object is exposed to Lua:

1. A Lua userdata (Proxy) is created
2. The Proxy contains a pointer to the C++ object and its Type information
3. A metatable is attached with methods for garbage collection, equality testing, etc.

This Proxy system allows Lua code to safely manipulate C++ objects while maintaining type safety and proper memory management.

Sources: [src/common/runtime.cpp:46-88](), [src/common/runtime.h:343-368]()

### Object Lifecycle

```mermaid
sequenceDiagram
    participant Lua
    participant Registry as Object Registry
    participant Proxy
    participant CppObj as C++ Object
    
    Lua->>+CppObj: Create new object
    CppObj-->>-Lua: Return object pointer
    
    Lua->>+Proxy: luax_pushtype(object)
    Proxy->>Registry: Check if object exists
    alt Object not yet in registry
        Proxy->>CppObj: object->retain()
        Proxy->>Registry: Store proxy in registry
    end
    Proxy-->>-Lua: Return userdata
    
    Note over Lua,CppObj: ... Time passes ...
    
    Lua->>+Proxy: Garbage collection triggers __gc
    Proxy->>CppObj: object->release()
    Proxy->>Registry: Remove from registry
    Proxy-->>-Lua: Object freed
```

The object lifecycle is carefully managed to ensure proper cleanup of resources:

1. When a C++ object is pushed to Lua via `luax_pushtype()`, it is retained (reference count incremented)
2. The object is stored in a registry to ensure the same C++ object always maps to the same Lua userdata
3. When the Lua userdata is garbage collected, the `__gc` metamethod is called
4. This metamethod releases the C++ object (decrements reference count)
5. If the reference count reaches zero, the C++ object is destroyed

This system ensures that C++ objects remain alive as long as they're referenced from Lua.

Sources: [src/common/runtime.cpp:42-196](), [src/common/runtime.h:343-356]()

### Object Registry

To maintain consistency, LÖVE keeps a registry of all C++ objects that have been pushed to Lua. This ensures that the same C++ object always maps to the same Lua userdata, which is important for equality comparisons and table keys.

The registry is implemented as a weak table in Lua, allowing the garbage collector to collect userdata that is no longer referenced.

```mermaid
flowchart TD
    subgraph "Registry System"
        Registry["Registry._loveobjects\n(Weak Table)"]
        ObjectKey["ObjectKey Computation"]
        Proxy["Proxy Userdata"]
    end
    
    subgraph "Object Lifecycle"
        Push["luax_pushtype()"]
        Check["luax_checktype()"]
        GC["Garbage Collection\n(w__gc)"]
    end
    
    Push --> ObjectKey
    ObjectKey --> Registry
    Registry --> Proxy
    Check --> Proxy
    Proxy --> GC
    GC --> Registry
```

Sources: [src/common/runtime.cpp:90-195](), [src/common/runtime.h:58-62](), [src/common/runtime.h:467-476]()

## Type System Implementation Details

### Type Registration

To make a C++ class available to Lua, it must be registered with the type system using `luax_register_type()`. This function:

1. Initializes the Type object
2. Creates a metatable for the class
3. Sets up metamethods (__gc, __eq, __tostring, etc.)
4. Registers any member functions provided

```mermaid
flowchart TD
    RegisterType["luax_register_type()"]
    
    subgraph "Registration Process"
        InitType["Initialize Type"]
        CreateMeta["Create Metatable"]
        SetupMeta["Setup Metamethods"]
        AddFuncs["Add Member Functions"]
    end
    
    RegisterType --> InitType
    InitType --> CreateMeta
    CreateMeta --> SetupMeta
    SetupMeta --> AddFuncs
```

The most important metamethods registered are:

| Metamethod | Function | Purpose |
|------------|----------|---------|
| __gc | w__gc | Releases the C++ object when userdata is collected |
| __eq | w__eq | Compares if two userdata refer to the same C++ object |
| __tostring | w__tostring | Provides string representation |
| type | w__type | Returns the type name |
| typeOf | w__typeOf | Checks if object is of a specific type |
| release | w__release | Explicitly releases the C++ object |

Sources: [src/common/runtime.cpp:489-562](), [src/common/runtime.h:310-310]()

### Type Checking Functions

LÖVE provides several functions for type checking and conversion:

| Function | Purpose |
|----------|---------|
| luax_istype | Checks if a value is a specific type |
| luax_checktype | Gets an object and verifies its type (errors if wrong) |
| luax_totype | Tries to convert to a type (returns nullptr if wrong) |
| luax_pushtype | Pushes an object to Lua, creating a Proxy |

These functions are templated for type safety in C++ while maintaining dynamic type checking for Lua.

Sources: [src/common/runtime.h:387-676](), [src/common/runtime.cpp:694-705]()

## Object Management Internals

### Proxy Structure

The `Proxy` is a simple structure containing:

```cpp
struct Proxy {
    Object* object;  // Pointer to C++ object
    Type* type;      // Pointer to Type information
};
```

When a C++ object is pushed to Lua, a new Proxy userdata is created or retrieved from the registry. This userdata serves as the Lua representation of the C++ object.

Sources: [src/common/runtime.h:55-55]()

### Object Pointer Key Calculation

To store C++ objects in the Lua registry, their pointers need to be used as keys. However, LuaJIT has limitations regarding the size of pointer values it can handle as lightuserdata. LÖVE implements a key computation system to handle this:

```mermaid
flowchart LR
    Object["C++ Object Pointer"] --> ComputeKey["luax_computeloveobjectkey()"]
    ComputeKey --> CheckAlignment["Check Pointer Alignment"]
    CheckAlignment --> ShiftRight["Shift Bits Right"]
    ShiftRight --> ObjectKey["ObjectKey"]
    
    ObjectKey --> PushKey["luax_pushloveobjectkey()"]
    PushKey --> CheckSupport["Check LuaJIT Support"]
    
    CheckSupport -->|"Full Support"| Lightuserdata["Push as Lightuserdata"]
    CheckSupport -->|"Limited Support"| Number["Push as Number"]
```

This system ensures that object pointers can be correctly stored and retrieved regardless of platform pointer size limitations.

Sources: [src/common/runtime.cpp:92-168]()

## Usage in LÖVE

### Module Registration

Modules in LÖVE use the type system to register themselves and their components. For example, the Graphics module registers itself and its types (Shader, Canvas, etc.) using:

```cpp
luax_register_module(L, WrappedModule{
    .module = instance,
    .name = "graphics",
    .type = &Graphics::type,
    .functions = functions,
    .types = types
});
```

This makes the module and its components available in the `love.graphics` table.

Sources: [src/common/runtime.cpp:434-477](), [src/common/runtime.h:66-83]()

### Exposing C++ Objects in Lua

When a C++ function needs to return an object to Lua, it uses `luax_pushtype`:

```cpp
// Example: Creating and returning a Canvas object
Canvas *canvas = new Canvas(width, height);
luax_pushtype(L, Canvas::type, canvas);
canvas->release(); // Release our reference, Lua now owns it
```

When Lua calls this function, it receives a userdata with the appropriate metatable, allowing methods like `canvas:renderTo()` to be called.

Sources: [src/common/runtime.cpp:650-692](), [src/common/runtime.h:343-356]()

## Summary

The Type System and Object Management in LÖVE create a robust bridge between C++ and Lua, allowing game developers to use the engine's features through a clean, object-oriented API in Lua. Key features include:

1. Hierarchical type system with inheritance support
2. Reference counting for proper memory management
3. Object registry to ensure identity consistency
4. Type checking to prevent invalid operations
5. Automatic garbage collection through metamethods

This system forms the foundation of LÖVE's API, enabling all modules to expose their functionality to Lua in a type-safe and memory-efficient manner.

Sources: [src/common/runtime.h:1-739](), [src/common/types.h:1-74]()

---

# Page: Testing and CI

# Testing and CI

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- testing/classes/TestMethod.lua
- testing/classes/TestModule.lua
- testing/classes/TestSuite.lua
- testing/conf.lua
- testing/examples/lovetest_runAllTests.html
- testing/examples/lovetest_runAllTests.md
- testing/examples/lovetest_runAllTests.xml
- testing/main.lua
- testing/readme.md
- testing/tests/audio.lua
- testing/tests/data.lua
- testing/tests/filesystem.lua
- testing/tests/graphics.lua
- testing/tests/image.lua
- testing/tests/physics.lua
- testing/tests/sound.lua
- testing/tests/system.lua
- testing/tests/timer.lua
- testing/tests/window.lua
- testing/todo.md

</details>



This document outlines the testing and continuous integration (CI) frameworks used in the LÖVE engine. It explains how tests are structured, how they can be run locally, and how automated testing is implemented across different platforms through GitHub Actions.

## Overview

LÖVE includes a comprehensive testing suite that validates functionality across all engine modules. The tests are written in Lua and run within the LÖVE engine itself. Continuous integration automatically runs these tests on multiple platforms whenever changes are pushed to the repository.

## Testing Framework Architecture

The LÖVE testing system consists of three main components:

1. **TestSuite** - The top-level container that manages all test modules and overall execution
2. **TestModule** - Represents a LÖVE module (like `graphics`, `audio`, etc.) to be tested
3. **TestMethod** - Individual test for a specific function/object within a module

```mermaid
classDiagram
    class TestSuite {
        +modules[]
        +totals[]
        +time
        +runSuite()
        +printResult()
    }
    
    class TestModule {
        +module
        +time
        +passed
        +failed
        +skipped
        +runTests()
        +printResult()
    }
    
    class TestMethod {
        +testmodule
        +method
        +asserts[]
        +waitFrames()
        +waitSeconds()
        +evaluateTest()
        +printResult()
    }
    
    TestSuite "1" o-- "*" TestModule : contains
    TestModule "1" o-- "*" TestMethod : runs
```

Sources: [testing/classes/TestSuite.lua](), [testing/classes/TestModule.lua](), [testing/classes/TestMethod.lua]()

Tests are organized in a hierarchical structure mirroring the LÖVE API itself. Each LÖVE module (e.g., `love.graphics`, `love.audio`) has a corresponding test module that contains tests for all its functions and objects.

### Test Flow Execution

```mermaid
flowchart TD
    A["Test Initialization
    love.test = TestSuite:new()"]
    --> B["Load Modules
    require('tests.module')"]
    --> C["Parse Arguments
    --all, --modules, --method"]
    --> D["Create TestModule objects"]
    --> E["Start TestModule:runTests()"]
    --> F["Create TestMethod
    for each method"]
    --> G["Run test method
    in coroutine"]
    --> H["Evaluate test results
    evaluateTest()"]
    --> I["Update counters
    passed/failed/skipped"]
    --> J["Print results
    to console"]
    --> K["Generate reports
    XML, HTML, Markdown"]
```

Sources: [testing/main.lua](), [testing/classes/TestSuite.lua:61-145]()

## Running Tests Locally

The test suite can be run directly using the LÖVE executable:

- Windows: `& 'c:\Program Files\LOVE\love.exe' PATH_TO_TESTING_FOLDER/main.lua --console`
- macOS: `/Applications/love.app/Contents/MacOS/love PATH_TO_TESTING_FOLDER/main.lua`
- Linux: `./love.AppImage PATH_TO_TESTING_FOLDER/main.lua`

By default, all tests are run for all modules. Specific tests can be targeted using command-line arguments:

- `--modules filesystem,audio` - Run tests for specific modules
- `--method filesystem write` - Run a specific test method

Sources: [testing/readme.md:45-59]()

## Test Assertion Methods

The TestMethod class provides several assertion methods for validating expected behavior:

| Method | Purpose |
| --- | --- |
| `assertEquals(expected, actual, label)` | Verify two values are equal |
| `assertTrue(value, label)` | Verify a value is true |
| `assertFalse(value, label)` | Verify a value is false |
| `assertNotEquals(expected, actual, label)` | Verify two values are not equal |
| `assertRange(actual, min, max, label)` | Verify a value is within a range |
| `assertMatch(list, actual, label)` | Verify a value matches one in a list |
| `assertGreaterEqual(target, actual, label)` | Verify actual ≥ target |
| `assertLessEqual(target, actual, label)` | Verify actual ≤ target |
| `assertObject(obj)` | Verify an object is valid |
| `compareImg(imgdata)` | Compare image output to expected result |

Sources: [testing/classes/TestMethod.lua:56-354]()

## Writing Tests

Each test is a Lua function under the `love.test.[module].[method]` namespace. Tests receive a `test` object for making assertions:

```lua
-- Example test for love.filesystem.read
love.test.filesystem.read = function(test)
  local content, size = love.filesystem.read('resources/test.txt')
  test:assertNotNil(content)
  test:assertEquals('helloworld', content, 'check content match')
  test:assertEquals(10, size, 'check size match')
end
```

Sources: [testing/readme.md:87-102]()

## Graphics Testing

The framework includes special support for testing graphical output by comparing rendered images against expected results:

```mermaid
flowchart TD
    A["Render to canvas"] --> B["Read pixels
    with readbackTexture()"]
    B --> C["Compare with expected image
    compareImg()"]
    C --> D{Match?}
    D -->|Yes| E["Test passes"]
    D -->|No| F["Generate difference image"]
    F --> G["Report failure"]
```

Sources: [testing/classes/TestMethod.lua:266-354](), [testing/tests/graphics.lua]()

## Continuous Integration

LÖVE uses GitHub Actions for continuous integration to automatically build and test the engine on multiple platforms. The workflow is defined in `.github/workflows/main.yml`.

### CI Workflow Overview

```mermaid
flowchart TD
    subgraph "CI Process"
        A["Push to GitHub"] --> B["GitHub Actions triggered"]
        B --> C["Parallel Jobs"]
        C --> D["Linux Build & Test"]
        C --> E["Windows Build & Test"]
        C --> F["macOS Build & Test"]
        C --> G["iOS Simulator Build"]
        C --> H["Android Build"]
        
        D --> I["Generate Test Reports"]
        E --> I
        F --> I
        
        D --> J["Artifact Upload"]
        E --> J
        F --> J
        H --> J
    end
```

Sources: [.github/workflows/main.yml:1-31]()

### Platform-Specific Testing

The CI workflow runs tests on three main platforms with multiple configurations:

| Platform | Configurations | Renderers Tested |
| --- | --- | --- |
| Linux | Ubuntu 22.04, ARM64 | OpenGL, OpenGL ES, Vulkan |
| Windows | x64, ARM64 | OpenGL, OpenGL ES |
| macOS | x64 | OpenGL, Metal |

Each platform job:
1. Sets up the environment
2. Installs dependencies
3. Builds LÖVE
4. Runs tests with each supported renderer
5. Generates test reports
6. Uploads artifacts (binaries, test results)

Sources: [.github/workflows/main.yml:5-154](), [.github/workflows/main.yml:162-384](), [.github/workflows/main.yml:424-513]()

### Test Reporting

For each test run, the framework generates several outputs:

1. Console output with pass/fail status for each test
2. XML report in JUnit format
3. HTML report with visual results for graphics tests
4. Markdown report compatible with GitHub Actions

The CI system uses the `ellraiser/love-test-report` action to publish test results as checks on pull requests.

```mermaid
flowchart TD
    A["Test completion"] --> B["generate XML report"]
    A --> C["generate HTML report"]
    A --> D["generate Markdown report"]
    
    B --> E["Upload as artifact"]
    C --> E
    D --> F["Post to Pull Request"]
    
    subgraph "HTML Report"
        G["Summary statistics"]
        H["Module-level results"]
        I["Method-level results"]
        J["Visual comparisons for graphics tests"]
    end
```

Sources: [testing/classes/TestSuite.lua:142-246](), [.github/workflows/main.yml:77-84]()

## Test Coverage

The test suite covers all LÖVE modules:

| Module | Tests | | Module | Tests |
| --- | --- | --- | --- | --- |
| audio | 31 | | mouse | 18 |
| data | 12 | | physics | 26 |
| event | 4 | | sensor | 1 |
| filesystem | 33 | | sound | 4 |
| font | 7 | | system | 7 |
| graphics | 105 | | thread | 5 |
| image | 5 | | timer | 6 |
| joystick | 6 | | touch | 3 |
| keyboard | 10 | | video | 2 |
| love | 6 | | window | 34 |
| math | 20 | | | |

Some hardware-dependent tests (like joystick input or audio recording) are automatically skipped when run in CI environments.

Sources: [testing/readme.md:24-42](), [testing/tests/audio.lua:13-17]()

## Adding New Tests

To add a new test:

1. Locate the appropriate module file in `testing/tests/`
2. Add a new function under the `love.test.[module].[method]` namespace
3. Use the test object to make assertions
4. For graphics tests, use `compareImg()` to validate visual output

The test will be automatically discovered and run when the test suite is executed.

Sources: [testing/todo.md](), [testing/readme.md:113-114]()

---

# Page: Test Suite

# Test Suite

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- .github/workflows/main.yml
- testing/classes/TestMethod.lua
- testing/classes/TestModule.lua
- testing/classes/TestSuite.lua
- testing/conf.lua
- testing/examples/lovetest_runAllTests.html
- testing/examples/lovetest_runAllTests.md
- testing/examples/lovetest_runAllTests.xml
- testing/main.lua
- testing/readme.md
- testing/tests/audio.lua
- testing/tests/data.lua
- testing/tests/filesystem.lua
- testing/tests/graphics.lua
- testing/tests/image.lua
- testing/tests/physics.lua
- testing/tests/sound.lua
- testing/tests/system.lua
- testing/tests/timer.lua
- testing/tests/window.lua
- testing/todo.md

</details>



The LÖVE Test Suite is a comprehensive testing framework designed to validate the functionality of the LÖVE game engine. It automates testing across all modules and methods, ensuring consistent behavior across different platforms, renderers, and configurations.

## Architecture

The test suite is built around three main classes that collaborate to execute tests and report results:

```mermaid
classDiagram
    class TestSuite {
        +modules: array
        +module: TestModule
        +test: TestMethod
        +totals: array
        +runSuite(delta)
        +printResult()
    }
    
    class TestModule {
        +module: string
        +passed: number
        +failed: number
        +skipped: number
        +runTests()
        +printResult()
        +log(color, line, result)
    }
    
    class TestMethod {
        +asserts: array
        +passed: boolean
        +skipped: boolean
        +assertEquals(expected, actual, label)
        +assertTrue(value, label)
        +assertFalse(value, label)
        +compareImg(imgdata)
        +evaluateTest()
        +printResult()
    }
    
    TestSuite "1" -- "*" TestModule : contains
    TestModule "1" -- "*" TestMethod : runs
```

Sources: [testing/classes/TestSuite.lua](), [testing/classes/TestModule.lua](), [testing/classes/TestMethod.lua]()

### TestSuite

The `TestSuite` class serves as the main controller that manages the execution of all tests. It creates and maintains a list of modules to test and handles the overall test execution flow.

Key responsibilities:
- Loading test modules based on command line arguments
- Running tests in sequence
- Collecting test results
- Generating test reports in XML, HTML, and Markdown formats

Sources: [testing/classes/TestSuite.lua:1-246]()

### TestModule

The `TestModule` class represents a module in the LÖVE engine, such as `love.graphics` or `love.audio`. It manages the execution of all test methods for that module.

Key responsibilities:
- Maintaining a list of test methods for a specific module
- Running each test method in sequence
- Tracking pass/fail/skip counts for the module
- Generating module-level reports

Sources: [testing/classes/TestModule.lua:1-155]()

### TestMethod

The `TestMethod` class represents a single test for a specific method in the LÖVE API. It provides assertion methods and tracks test results.

Key responsibilities:
- Providing assertion methods for test validation
- Tracking assertion results
- Comparing graphics output using the `compareImg` method
- Generating test-level reports

Sources: [testing/classes/TestMethod.lua:1-629]()

## Test Execution Flow

The test suite follows a structured execution flow:

```mermaid
flowchart TD
    A["love.load()"] --> B["Parse command line arguments"]
    B --> C["Create TestSuite object"]
    C --> D["Create TestModule objects"]
    D --> E["Start first module"]
    E --> F["love.update() loop"]
    F --> G["TestSuite:runSuite()"]
    G --> H["Run current test method"]
    H --> I{"More tests?"}
    I -- "Yes" --> H
    I -- "No" --> J["TestModule:printResult()"]
    J --> K{"More modules?"}
    K -- "Yes" --> L["Run next module"]
    L --> G
    K -- "No" --> M["TestSuite:printResult()"]
    M --> N["Generate reports"]
    N --> O["love.event.quit()"]
```

Sources: [testing/main.lua:1-219](), [testing/classes/TestSuite.lua:60-138]()

The execution begins in `main.lua` where:
1. Command line arguments determine which modules and methods to test
2. A `TestSuite` object is created with the appropriate modules
3. Each `TestModule` runs its test methods in sequence using coroutines
4. Results are collected and reports are generated after all tests complete

## Assertion System

The test suite provides a comprehensive set of assertion methods:

| Method | Description |
|--------|-------------|
| `assertEquals(expected, actual, label)` | Checks if two values are equal |
| `assertTrue(value, label)` | Checks if a value is true |
| `assertFalse(value, label)` | Checks if a value is false |
| `assertNotEquals(expected, actual, label)` | Checks if two values are not equal |
| `assertRange(actual, min, max, label)` | Checks if a value is within a range |
| `assertMatch(list, actual, label)` | Checks if a value is in a list |
| `assertGreaterEqual(expected, actual, label)` | Checks if a value is greater than or equal to another |
| `assertLessEqual(expected, actual, label)` | Checks if a value is less than or equal to another |
| `assertObject(obj)` | Checks if an object is a valid LÖVE object |
| `assertCoords(expected, actual, label)` | Checks if two coordinate pairs are equal |
| `assertNotNil(value)` | Checks if a value is not nil |
| `compareImg(imgdata)` | Compares an image with an expected result |

Sources: [testing/classes/TestMethod.lua:56-355]()

## Running Tests

The test suite runs like any other LÖVE application:

```
love path/to/testing/folder [options]
```

### Command Line Options

| Option | Description |
|--------|-------------|
| `--all` | Run all tests (default) |
| `--modules MODULE1,MODULE2,...` | Run tests for specific modules |
| `--method MODULE METHOD` | Run a specific test method |
| `--isRunner` | Indicate tests are running in CI environment |
| `--renderers RENDERER1,RENDERER2,...` | Specify renderers to test (for graphics tests) |

Sources: [testing/main.lua:33-170]()

### Test Output

After execution, the test suite generates:

1. Console output showing test progress and results
2. XML report in JUnit format for CI integration
3. HTML report with visual test results
4. Markdown report for GitHub integration

These files are written to the `/output` directory.

Sources: [testing/classes/TestSuite.lua:142-245](), [testing/classes/TestMethod.lua:524-626]()

## CI Integration

The test suite is integrated with GitHub Actions to automatically run tests on different platforms:

```mermaid
flowchart TD
    PR["Pull Request/Push"] --> CI["GitHub Actions Workflow"]
    
    CI --> LinuxJob["Linux Job"]
    CI --> WindowsJob["Windows Job"]
    CI --> macOSJob["macOS Job"]
    CI --> iOSJob["iOS Simulator Job"]
    CI --> AndroidJob["Android Job"]
    
    LinuxJob --> BuildLinux["Build AppImage"]
    BuildLinux --> RunOpenGL["Run Tests with OpenGL"]
    BuildLinux --> RunOpenGLES["Run Tests with OpenGLES"]
    BuildLinux --> RunVulkan["Run Tests with Vulkan"]
    
    WindowsJob --> BuildWindows["Build using Megasource"]
    BuildWindows --> RunWinOpenGL["Run Tests with OpenGL"]
    BuildWindows --> RunWinOpenGLES["Run Tests with OpenGLES"]
    
    macOSJob --> BuildMacOS["Build macOS app"]
    BuildMacOS --> RunMacOpenGL["Run Tests with OpenGL"]
    BuildMacOS --> RunMacMetal["Run Tests with Metal"]
    
    RunOpenGL & RunOpenGLES & RunVulkan & RunWinOpenGL & RunWinOpenGLES & RunMacOpenGL & RunMacMetal --> GenerateReport["Generate Test Reports"]
    
    GenerateReport --> UploadArtifacts["Upload Test Artifacts"]
    GenerateReport --> CheckResults["Check Test Results"]
    CheckResults --> |"Success"| Success["Success"]
    CheckResults --> |"Failure"| Failure["Failure"]
```

Sources: [.github/workflows/main.yml:1-601]()

The GitHub Actions workflow:
1. Builds LÖVE for the target platform
2. Runs the test suite with various renderer configurations
3. Generates test reports
4. Uploads test artifacts
5. Fails the workflow if any tests fail

## Writing Tests

Tests are written as functions under the `love.test.MODULE.METHOD` namespace. Example:

```lua
love.test.filesystem.read = function(test)
  -- Setup
  local content, size = love.filesystem.read('resources/test.txt')
  
  -- Assertions
  test:assertNotNil(content)
  test:assertEquals('helloworld', content, 'check content match')
  test:assertEquals(10, size, 'check size match')
  
  -- Test with limit parameter
  content, size = love.filesystem.read('resources/test.txt', 5)
  test:assertNotNil(content)
  test:assertEquals('hello', content, 'check content match')
  test:assertEquals(5, size, 'check size match')
end
```

Sources: [testing/readme.md:87-102]()

### Graphics Testing

The test suite provides special support for testing graphics functionality:

```lua
love.test.graphics.Canvas = function(test)
  -- Create canvas
  local canvas = love.graphics.newCanvas(100, 100)
  test:assertObject(canvas)
  
  -- Test rendering
  canvas:renderTo(function()
    love.graphics.setColor(1, 0, 0)
    love.graphics.rectangle('fill', 0, 0, 200, 200)
    love.graphics.setColor(1, 1, 1, 1)
  end)
  
  -- Compare with expected result
  local imgdata = love.graphics.readbackTexture(canvas)
  test:compareImg(imgdata)
end
```

The `compareImg` method compares the rendered output with reference images stored in `testing/output/expected/`. Differences are highlighted in the test report.

Sources: [testing/classes/TestMethod.lua:266-355](), [testing/tests/graphics.lua:102-238]()

### Special Test Features

The test suite includes several special features for complex testing scenarios:

| Feature | Description |
|---------|-------------|
| `waitFrames(frames)` | Pauses the test for a number of frames |
| `waitSeconds(seconds)` | Pauses the test for a number of seconds |
| `isOS(...)` | Checks if the current OS matches any of the provided options |
| `isAtLeastLuaVersion(version)` | Checks if the Lua version is at least the specified version |
| `isLuaJITEnabled()` | Checks if LuaJIT is enabled |
| `skipTest(reason)` | Skips the current test with the given reason |

Example of platform-specific testing:

```lua
love.test.window.isMaximized = function(test)
  if GITHUB_RUNNER and test:isOS('Linux') then
    return test:skipTest("xvfb on Linux doesn't support window maximization")
  end

  test:assertFalse(love.window.isMaximized(), 'check window not maximized')
  love.window.maximize()
  test:waitFrames(10) -- Wait for window system to respond
  test:assertTrue(love.window.isMaximized(), 'check window now maximized')
  love.window.restore()
end
```

Sources: [testing/classes/TestMethod.lua:375-431](), [testing/tests/window.lua:169-181]()

## Test Coverage

The test suite covers all modules in the LÖVE API:

| Module | Tests | Description |
|--------|-------|-------------|
| `love.audio` | 31 | Audio playback and recording |
| `love.data` | 12 | Data manipulation and encoding |
| `love.event` | 4 | Event handling |
| `love.filesystem` | 33 | File operations |
| `love.font` | 7 | Font loading and rendering |
| `love.graphics` | 105 | 2D graphics rendering |
| `love.image` | 5 | Image loading and manipulation |
| `love.joystick` | 6 | Joystick input |
| `love.keyboard` | 10 | Keyboard input |
| `love.math` | 20 | Mathematical functions |
| `love.mouse` | 18 | Mouse input |
| `love.physics` | 26 | 2D physics simulation |
| `love.sensor` | 1 | Hardware sensor input |
| `love.sound` | 4 | Sound loading and manipulation |
| `love.system` | 7 | System information and utilities |
| `love.thread` | 5 | Threading capabilities |
| `love.timer` | 6 | Timing functions |
| `love.touch` | 3 | Touch input |
| `love.video` | 2 | Video playback |
| `love.window` | 34 | Window management |

Sources: [testing/readme.md:26-39]()

Some hardware-dependent modules (joystick, keyboard, mouse, sensor, touch) have limited testing since they can't be fully automated in CI environments.

## Adding New Tests

To add a new test:

1. Create a test function in the appropriate module file in `testing/tests/`
2. Follow the naming convention `love.test.module.method`
3. Use assertion methods to validate behavior
4. For graphics tests, use `compareImg` to compare with expected outputs
5. Use `skipTest` for features that can't be tested in certain environments

Sources: [testing/readme.md:112-118](), [testing/todo.md:1-29]()