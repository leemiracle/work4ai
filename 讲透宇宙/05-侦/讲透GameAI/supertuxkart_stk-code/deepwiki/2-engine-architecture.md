<!-- source: DeepWiki mcp.deepwiki.com · repo supertuxkart/stk-code · page 2 Engine Architecture · fetched 2026-11-12 -->

# Engine Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- CMakeLists.txt
- lib/irrlicht/CMakeLists.txt
- lib/irrlicht/include/EDeviceTypes.h
- lib/irrlicht/include/IOSOperator.h
- lib/irrlicht/include/ISceneManager.h
- lib/irrlicht/include/IrrCompileConfig.h
- lib/irrlicht/include/IrrlichtDevice.h
- lib/irrlicht/source/Irrlicht/CContextEGL.cpp
- lib/irrlicht/source/Irrlicht/CContextEGL.h
- lib/irrlicht/source/Irrlicht/CDefaultSceneNodeFactory.cpp
- lib/irrlicht/source/Irrlicht/CGUIContextMenu.cpp
- lib/irrlicht/source/Irrlicht/CIrrDeviceSDL.cpp
- lib/irrlicht/source/Irrlicht/CIrrDeviceSDL.h
- lib/irrlicht/source/Irrlicht/CIrrDeviceServer.cpp
- lib/irrlicht/source/Irrlicht/CIrrDeviceServer.h
- lib/irrlicht/source/Irrlicht/CIrrDeviceWayland.cpp
- lib/irrlicht/source/Irrlicht/CIrrDeviceWayland.h
- lib/irrlicht/source/Irrlicht/CMeshManipulator.cpp
- lib/irrlicht/source/Irrlicht/COGLES2Driver.cpp
- lib/irrlicht/source/Irrlicht/COGLES2Driver.h
- lib/irrlicht/source/Irrlicht/COSOperator.cpp
- lib/irrlicht/source/Irrlicht/COSOperator.h
- lib/irrlicht/source/Irrlicht/COpenGLDriver.cpp
- lib/irrlicht/source/Irrlicht/CSceneManager.cpp
- lib/irrlicht/source/Irrlicht/CSceneManager.h
- lib/irrlicht/source/Irrlicht/Irrlicht.cpp
- lib/irrlicht/source/Irrlicht/os.cpp
- sources.cmake
- src/config/user_config.cpp
- src/config/user_config.hpp
- src/io/xml_node.cpp
- src/io/xml_node.hpp
- src/main.cpp
- src/main_loop.cpp
- src/main_loop.hpp

</details>



This page provides an overview of the SuperTuxKart engine architecture, explaining how the core engine components are designed and how they interact with each other. It describes the fundamental systems that power the game, including the main loop, graphics system integration, configuration management, and platform abstraction.

For details about specific game mechanics like karts, tracks, or items, please refer to the corresponding [Game Mechanics](#3) sections.

## Core Architecture Overview

SuperTuxKart is built on a modular architecture centered around a main loop that coordinates updates between various subsystems. The engine extends the Irrlicht rendering engine with custom implementations for graphics, physics (via Bullet), input handling, and game-specific features.

```mermaid
graph TD
    subgraph "Core Engine Systems"
        MainLoop["MainLoop"]
        IrrDriver["IrrDriver"]
        InputManager["InputManager"]
        FileManager["FileManager"]
        UserConfig["UserConfig"]
    end
    
    subgraph "Game Logic"
        World["World"]
        RaceManager["RaceManager"]
        Kart["Kart System"]
        Track["Track System"]
        Items["Item System"]
    end
    
    subgraph "Rendering"
        SceneManager["SceneManager"]
        VideoDriver["IVideoDriver"]
        MaterialManager["MaterialManager"]
        GUIEngine["GUIEngine"]
    end
    
    subgraph "Physics"
        BulletPhysics["Bullet Physics"]
        PhysicsWorld["Physics Integration"]
    end
    
    MainLoop --> IrrDriver
    MainLoop --> World
    MainLoop --> InputManager
    MainLoop --> GUIEngine
    
    IrrDriver --> SceneManager
    IrrDriver --> VideoDriver
    IrrDriver --> MaterialManager
    
    World --> Kart
    World --> Track
    World --> Items
    World --> PhysicsWorld
    
    PhysicsWorld --> BulletPhysics
    
    RaceManager --> World
    
    Kart --> PhysicsWorld
    Track --> PhysicsWorld
    Items --> PhysicsWorld
```

Sources: [src/main.cpp:22-86](), [src/main_loop.cpp:332-399](), [CMakeLists.txt:1-110]()

## Main Loop Mechanism

The `MainLoop` class is the heart of the engine, controlling the game's timing and orchestrating updates to all systems. It implements a fixed time step model for physics and logic updates while allowing for smooth rendering.

```mermaid
flowchart TD
    Start["MainLoop::run()"] --> GetDt["Calculate time step\ngetLimitedDt()"]
    GetDt --> TimeAccumulation["Accumulate time & determine\nnumber of physics steps"]
    TimeAccumulation --> UpdateLoop["For each physics step"]
    UpdateLoop --> UpdateRace["UpdateRace()\nWorld::updateWorld()"]
    UpdateRace --> UpdatePhysics["Physics update"]
    UpdatePhysics --> UpdateKarts["Update karts & controllers"]
    UpdateKarts --> UpdateCamera["Update cameras"]
    UpdateKarts --> UpdateItems["Update items & projectiles"]
    UpdateItems --> RewindManager["Update RewindManager"]
    RewindManager --> EndUpdate["End physics step loop"]
    EndUpdate --> UpdateMusic["Update music manager"]
    UpdateMusic --> UpdateInput["Update input manager"]
    UpdateInput --> UpdateGUI["Update GUI engine"]
    UpdateGUI --> RenderScene["Render frame\nIrrDriver::update()"]
    RenderScene --> EndFrame["Wait for next frame"]
    EndFrame --> GetDt
```

### Key Main Loop Components

| Component | Description | Source File |
|-----------|-------------|-------------|
| `getLimitedDt()` | Calculates time delta between frames, throttles FPS | [src/main_loop.cpp:196-312]() |
| `updateRace()` | Updates all race-related objects | [src/main_loop.cpp:320-329]() |
| `run()` | Main loop function that drives the game | [src/main_loop.cpp:400-626]() |

The main loop performs the following sequence of operations for each frame:

1. Calculate time delta since last frame with `getLimitedDt()`
2. Accumulate time and determine number of physics steps needed
3. For each physics step:
   - Update the race via `World::updateWorld()`
   - Update physics, karts, cameras, items, etc.
4. Update non-physics systems (music, input, GUI)
5. Render the frame via `IrrDriver::update()`
6. Wait for next frame or process events

Sources: [src/main_loop.cpp:332-399](), [src/main_loop.hpp:30-66]()

## Irrlicht Integration

SuperTuxKart extends the Irrlicht engine for rendering, providing custom implementations for different platforms and graphics APIs. The integration is designed to abstract platform-specific details and provide a consistent interface for the game.

```mermaid
graph TD
    subgraph "SuperTuxKart Graphics Interface"
        IrrDriver["IrrDriver"]
    end
    
    subgraph "Irrlicht Base Classes"
        IrrlichtDevice["IrrlichtDevice"]
        IVideoDriver["IVideoDriver"]
        ISceneManager["ISceneManager"]
    end
    
    subgraph "Platform-Specific Implementations"
        CIrrDeviceSDL["CIrrDeviceSDL"]
        CIrrDeviceWayland["CIrrDeviceWayland"]
        COpenGLDriver["COpenGLDriver"]
        COGLES2Driver["COGLES2Driver"]
    end
    
    IrrDriver --> IrrlichtDevice
    IrrDriver --> IVideoDriver
    IrrDriver --> ISceneManager
    
    IrrlichtDevice --> CIrrDeviceSDL
    IrrlichtDevice --> CIrrDeviceWayland
    
    IVideoDriver --> COpenGLDriver
    IVideoDriver --> COGLES2Driver
```

### Device and Driver Implementation

SuperTuxKart supports multiple platforms through specialized device implementations:

| Component | Description | Source Files |
|-----------|-------------|--------------|
| `CIrrDeviceSDL` | SDL-based implementation for cross-platform support | [lib/irrlicht/source/Irrlicht/CIrrDeviceSDL.cpp]() |
| `CIrrDeviceWayland` | Wayland implementation for Linux | [lib/irrlicht/source/Irrlicht/CIrrDeviceWayland.cpp]() |
| `COpenGLDriver` | OpenGL rendering implementation | [lib/irrlicht/source/Irrlicht/COpenGLDriver.cpp]() |
| `COGLES2Driver` | OpenGL ES 2.0 implementation for mobile devices | [lib/irrlicht/source/Irrlicht/COGLES2Driver.cpp]() |

The `IrrCompileConfig.h` file controls which device and driver implementations are included in the build through preprocessor definitions like `_IRR_COMPILE_WITH_SDL_DEVICE_` or `_IRR_COMPILE_WITH_OPENGL_`.

Sources: [lib/irrlicht/include/IrrCompileConfig.h:40-120](), [lib/irrlicht/CMakeLists.txt:1-31]()

## Configuration System

SuperTuxKart's configuration system provides a flexible way to manage both user preferences and game parameters. It's built around the concept of configuration parameters with type-safe access.

```mermaid
classDiagram
    class UserConfigParam {
        <<abstract>>
        +write()
        +findYourDataInAChildOf()
        +findYourDataInAnAttributeOf()
        +toString()
    }
    
    class IntUserConfigParam {
        -m_value: int
        -m_default_value: int
        +operator int()
        +operator=()
    }
    
    class BoolUserConfigParam {
        -m_value: bool
        -m_default_value: bool
        +operator bool()
        +operator=()
    }
    
    class FloatUserConfigParam {
        -m_value: float
        -m_default_value: float
        +operator float()
        +operator=()
    }
    
    class StringUserConfigParam {
        -m_value: std::string
        -m_default_value: std::string
        +operator std::string()
        +operator=()
    }
    
    class GroupUserConfigParam {
        -m_attributes: vector<UserConfigParam*>
        -m_children: vector<GroupUserConfigParam*>
        +addChild()
    }
    
    UserConfigParam <|-- IntUserConfigParam
    UserConfigParam <|-- BoolUserConfigParam
    UserConfigParam <|-- FloatUserConfigParam
    UserConfigParam <|-- StringUserConfigParam
    UserConfigParam <|-- GroupUserConfigParam
```

### Configuration Parameters

The configuration system has these key components:

| Component | Description | Source Files |
|-----------|-------------|--------------|
| `UserConfigParam` | Abstract base class for all parameters | [src/config/user_config.hpp:67-81]() |
| `GroupUserConfigParam` | Organizes parameters in hierarchical groups | [src/config/user_config.hpp:84-103]() |
| `IntUserConfigParam`, `BoolUserConfigParam`, etc. | Type-specific parameter implementations | [src/config/user_config.hpp:193-359]() |
| `UserConfigParams` namespace | Contains all user-configurable parameters | [src/config/user_config.hpp:403-1100]() |

Parameters are defined with default values and loaded from/saved to XML files. The type-safe implementation allows for easy access to configuration values throughout the codebase.

Example configuration usage:
```
// Accessing a boolean config option
if (UserConfigParams::m_fullscreen) {
    // Do something for fullscreen mode
}

// Changing a configuration value
UserConfigParams::m_music_volume = 0.5f;
```

Sources: [src/config/user_config.hpp:67-1100](), [src/config/user_config.cpp:52-200]()

## Device Abstraction

SuperTuxKart uses a layered approach to abstract platform differences, particularly for rendering context creation, input handling, and window management.

```mermaid
graph TD
    subgraph "Device Abstraction"
        IrrlichtDevice["IrrlichtDevice"]
        CIrrDeviceStub["CIrrDeviceStub"]
    end
    
    subgraph "Platform Implementations"
        CIrrDeviceSDL["CIrrDeviceSDL"]
        CIrrDeviceWayland["CIrrDeviceWayland"]
    end
    
    subgraph "Context Management"
        ContextManagerEGL["ContextManagerEGL"]
    end
    
    subgraph "OS Integration"
        COSOperator["COSOperator"]
    end
    
    IrrlichtDevice --> CIrrDeviceStub
    CIrrDeviceStub --> CIrrDeviceSDL
    CIrrDeviceStub --> CIrrDeviceWayland
    
    CIrrDeviceSDL --> COSOperator
    CIrrDeviceWayland --> COSOperator
    
    CIrrDeviceSDL -.-> ContextManagerEGL
    CIrrDeviceWayland -.-> ContextManagerEGL
```

### Key Components

| Component | Description | Source Files |
|-----------|-------------|--------------|
| `IrrlichtDevice` | Interface for device functionality | [lib/irrlicht/include/IrrlichtDevice.h]() |
| `CIrrDeviceStub` | Base implementation for platform-specific devices | [lib/irrlicht/source/Irrlicht/CIrrDeviceStub.h]() |
| `CIrrDeviceSDL` | SDL-based implementation | [lib/irrlicht/source/Irrlicht/CIrrDeviceSDL.h]() |
| `ContextManagerEGL` | Helper for OpenGL context management | [lib/irrlicht/source/Irrlicht/CContextEGL.h]() |
| `COSOperator` | OS-specific operations (clipboard, system info) | [lib/irrlicht/source/Irrlicht/COSOperator.h]() |

The device abstraction layer handles:
- Window creation and management
- OpenGL/GLES context creation and management
- Event handling (input, window events)
- Platform-specific features (like mobile device sensors)

Sources: [lib/irrlicht/source/Irrlicht/CIrrDeviceSDL.cpp:64-213](), [lib/irrlicht/source/Irrlicht/CContextEGL.cpp:1-100]()

## Engine Initialization Flow

The engine follows a specific initialization sequence when starting up:

```mermaid
flowchart TD
    Start["main()"] --> ParseArgs["Parse command line arguments"]
    ParseArgs --> LoadConfig["Load UserConfig"]
    LoadConfig --> CreateDevice["Create IrrlichtDevice"]
    CreateDevice --> CreateDriver["Create VideoDriver"]
    CreateDriver --> InitMainLoop["Initialize MainLoop"]
    InitMainLoop --> InitManagers["Initialize managers\n(FileManager, InputManager, etc.)"]
    InitManagers --> InitGameComponents["Initialize game components\n(RaceManager, TrackManager, etc.)"]
    InitGameComponents --> ShowMainMenu["Show main menu or start race"]
    ShowMainMenu --> EnterMainLoop["Enter main loop"]
```

The initialization process involves:
1. Command line parsing
2. Loading configuration
3. Creating platform-specific device
4. Initializing graphics, input, and audio systems
5. Setting up game components
6. Entering the main game loop

Sources: [src/main.cpp:400-550](), [src/main_loop.cpp:102-129]()

## Summary

SuperTuxKart's engine architecture combines the Irrlicht rendering engine with custom extensions for physics, input, and game logic. The main loop orchestrates updates across all systems, while the configuration system provides flexible parameter management. Platform abstraction is achieved through specialized device implementations, allowing the game to run on various platforms with consistent behavior.

The modular design facilitates maintenance and extension of the engine, with clear separation of responsibilities between components. This architecture has enabled SuperTuxKart to evolve while maintaining compatibility across desktop and mobile platforms.

Sources: [src/main.cpp:22-86](), [src/main_loop.cpp:20-66](), [lib/irrlicht/CMakeLists.txt:1-60]()

---

