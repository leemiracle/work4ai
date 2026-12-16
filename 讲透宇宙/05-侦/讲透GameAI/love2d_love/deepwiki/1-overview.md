<!-- source: DeepWiki mcp.deepwiki.com · repo love2d/love · page 1 Overview · fetched 2026-11-12 -->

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

